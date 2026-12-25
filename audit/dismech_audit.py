#!/usr/bin/env python3
"""DisMech causal-edge and evidence audit — extraction and scaffolding.

Produces the artifact the review panels converged on: a pinned-commit, seeded,
pre-registered audit with structural counts computed automatically and every
verdict left blank for the human author to fill in.

This script does NOT assign verdicts. That is deliberate. DisMech is curated by
Claude Code; a verdict from any model measures agreement with its own curation
lineage rather than correctness. Extraction is automated, judgment is not.

Usage
  pip install pyyaml requests
  git clone --depth 1 https://github.com/monarch-initiative/dismech.git
  cd dismech && git rev-parse HEAD && cd ..

  export NCBI_EMAIL=you@example.org
  export NCBI_API_KEY=...        # optional, 3/s -> 10/s

  python dismech_audit.py structure --repo ./dismech --out audit/
  python dismech_audit.py sample    --repo ./dismech --out audit/ --n 20 --seed 42
  python dismech_audit.py sheets    --repo ./dismech --out audit/
  python dismech_audit.py sources   --out audit/
  # ... fill in the verdict columns by hand ...
  python dismech_audit.py summarise --out audit/
  python dismech_audit.py reliability --out audit/   # after the blinded second pass

Outputs
  structure.md        structural counts over the whole KB, no judgment needed
  sample.json         the drawn disorders, seed, commit
  audit_edges.csv     one row per causal edge, verdict column blank
  audit_evidence.csv  one row per evidence item, verdict column blank
  sources/*.txt       cited abstracts, so the source text sits next to the claim
  summary.md          computed once verdicts are filled in
"""

import argparse
import csv
import json
import os
import random
import re
import subprocess
import sys
import time
from collections import Counter
from math import sqrt
from pathlib import Path
from typing import Any, Iterator

import requests
import yaml

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

EDGE_FIELDS = [
    "disorder", "mondo_id", "file", "creation_date", "updated_date",
    "source_node", "target_node", "edge_description", "causal_link_type",
    "hypothesis_groups", "intermediate_mechanisms",
    "n_evidence", "reference", "ref_kind", "reference_title",
    "supports_curated", "evidence_source", "snippet", "explanation",
    # --- filled in by hand ---
    "verdict", "flags", "verification_level", "source_quote", "reason",
]

EV_FIELDS = [
    "disorder", "mondo_id", "file", "path", "claim_name", "claim_description",
    "asserted_slots", "ontology_terms",
    "reference", "ref_kind", "reference_title", "supports_curated",
    "evidence_source", "snippet", "explanation",
    # --- filled in by hand ---
    "verdict", "flags", "verification_level", "source_quote", "reason",
]

MANUAL_FIELDS = ("verdict", "flags", "verification_level", "source_quote", "reason")

SLOT_KEYS = ("relationship_type", "variant_origin", "penetrance", "expressivity",
             "modifier", "frequency", "phase", "status", "measure_type",
             "prevalence_class", "rate_per_100000", "therapeutic_modality",
             "category", "kind", "subtype", "clinical_significance")


# ------------------------------------------------------------------ walking

def ref_kind(ref: str) -> str:
    """Classify a reference: ``pmid``, its lowercase prefix, ``other`` or ``none``.

    ``other`` is text without a prefix, ``none`` an empty reference. A malformed PMID still
    returns ``pmid``, as its prefix.
    """
    r = (ref or "").strip()
    if re.fullmatch(r"PMID:\s*\d+", r, re.I):
        return "pmid"
    if ":" in r:
        return r.split(":", 1)[0].lower()
    return "none" if not r else "other"


def pmid_of(ref: str):
    """PMID digits of a well-formed ``PMID:`` reference, None for anything else."""
    m = re.fullmatch(r"PMID:\s*(\d+)", (ref or "").strip(), re.I)
    return m.group(1) if m else None


def terms_of(node: dict) -> list[str]:
    """Ontology terms attached directly to a node, as ``id label`` strings."""
    out = []
    for v in node.values():
        vals = v if isinstance(v, list) else [v]
        for e in vals:
            if isinstance(e, dict) and isinstance(e.get("term"), dict):
                t = e["term"]
                if t.get("id"):
                    out.append(f'{t["id"]} {t.get("label","")}'.strip())
    return out


def walk_evidence(node: Any, path: list[str]) -> Iterator[dict]:
    """Yield every evidence item with the claim it is attached to."""
    if isinstance(node, dict):
        ev = node.get("evidence")
        if isinstance(ev, list):
            claim = {
                "path": "/".join(path),
                "claim_name": node.get("name") or node.get("display_name"),
                "claim_description": (node.get("description") or node.get("notes")
                                      or node.get("rationale") or node.get("prompt")),
                "asserted_slots": {k: v for k, v in node.items() if k in SLOT_KEYS},
                "ontology_terms": terms_of(node),
            }
            for item in ev:
                if isinstance(item, dict):
                    yield {**claim, **item}
        for k, v in node.items():
            if k != "evidence":
                yield from walk_evidence(v, path + [str(k)])
    elif isinstance(node, list):
        for i, v in enumerate(node):
            lab = v.get("name") if isinstance(v, dict) and v.get("name") else str(i)
            yield from walk_evidence(v, path + [str(lab)])


def walk_edges(doc: dict) -> Iterator[dict]:
    """Yield every downstream causal edge under pathophysiology.

    An edge with k evidence items yields k rows; an uncited edge yields one row with an
    empty reference.
    """
    for node in doc.get("pathophysiology") or []:
        if not isinstance(node, dict):
            continue
        src = node.get("name")
        for edge in node.get("downstream") or []:
            if not isinstance(edge, dict):
                continue
            ev = edge.get("evidence") or []
            base = {
                "source_node": src,
                "target_node": edge.get("target"),
                "edge_description": edge.get("description"),
                "causal_link_type": edge.get("causal_link_type"),
                "hypothesis_groups": ";".join(edge.get("hypothesis_groups") or []),
                "intermediate_mechanisms": ";".join(
                    str(m) for m in (edge.get("intermediate_mechanisms") or [])),
                "n_evidence": len(ev),
            }
            if not ev:
                yield {**base, "reference": "", "ref_kind": "none"}
            for e in ev:
                if isinstance(e, dict):
                    yield {**base,
                           "reference": e.get("reference"),
                           "ref_kind": ref_kind(e.get("reference")),
                           "reference_title": e.get("reference_title"),
                           "supports_curated": e.get("supports"),
                           "evidence_source": e.get("evidence_source"),
                           "snippet": e.get("snippet"),
                           "explanation": e.get("explanation")}


def load_docs(repo: Path):
    """Yield every disorder file of the knowledge base as ``(path, document, error)``.

    The document is None when the file does not parse or is not a mapping; only a parse
    failure also carries the exception. Exits if the folder holds no YAML.
    """
    files = sorted((repo / "kb" / "disorders").glob("*.yaml"))
    if not files:
        sys.exit(f"no YAML under {repo/'kb'/'disorders'}")
    for f in files:
        try:
            doc = yaml.safe_load(f.read_text(encoding="utf-8"))
        except Exception as e:
            yield f, None, e
            continue
        yield f, (doc if isinstance(doc, dict) else None), None


def commit_of(repo: Path) -> str:
    """Commit hash checked out in ``repo``, or ``UNKNOWN`` if git cannot tell."""
    try:
        return subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                       text=True).strip()
    except Exception:
        return "UNKNOWN"


def wilson(k: int, n: int):
    """Proportion ``k / n`` with its 95% Wilson interval, as ``(p, low, high)``.

    Better than the normal approximation at small n. All zeros when ``n`` is 0.
    """
    if n == 0:
        return (0.0, 0.0, 0.0)
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


# --------------------------------------------------------------- structure

def cmd_structure(args):
    """Count edges, evidence and reference types over the whole knowledge base.

    Writes ``structure.md`` and ``per_file.csv``.
    """
    repo, out = Path(args.repo), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    n_files = n_bad = 0
    edges = evs = 0
    e_cited = e_desc = e_link = 0
    edge_refs, ev_refs, link_types = Counter(), Counter(), Counter()
    per_file = []

    for f, doc, err in load_docs(repo):
        n_files += 1
        if err or doc is None:
            n_bad += 1
            continue
        fe = list(walk_edges(doc))
        # collapse to unique edges (an edge with k evidence items yields k rows)
        seen, uniq = set(), []
        for e in fe:
            key = (e["source_node"], e["target_node"])
            if key not in seen:
                seen.add(key)
                uniq.append(e)
        fev = list(walk_evidence(doc, []))
        for e in uniq:
            edges += 1
            if e["n_evidence"]:
                e_cited += 1
            if e.get("edge_description"):
                e_desc += 1
            if e.get("causal_link_type"):
                e_link += 1
                link_types[e["causal_link_type"]] += 1
        for e in fe:
            if e.get("reference"):
                edge_refs[e["ref_kind"]] += 1
        for v in fev:
            evs += 1
            ev_refs[ref_kind(v.get("reference"))] += 1
        per_file.append({"file": f.name, "edges": len(uniq),
                         "cited": sum(1 for e in uniq if e["n_evidence"]),
                         "created": doc.get("creation_date"),
                         "updated": doc.get("updated_date")})

    def pct(k, n):
        p, lo, hi = wilson(k, n)
        return f"{k}/{n} ({p:.1%}, 95% CI {lo:.1%}-{hi:.1%})"

    L = [f"# DisMech structural audit", "",
         f"Commit: `{commit_of(repo)}`", f"Files parsed: {n_files - n_bad}/{n_files}"
         + (f" ({n_bad} parse failures)" if n_bad else ""), "",
         "## Causal edges (`pathophysiology[].downstream`)", "",
         f"- Unique edges: **{edges}**",
         f"- Carrying `evidence`: {pct(e_cited, edges)}",
         f"- Carrying `description`: {pct(e_desc, edges)}",
         f"- Carrying `causal_link_type`: {pct(e_link, edges)}", "",
         "`causal_link_type` distribution: " + str(dict(link_types.most_common())), "",
         "## Reference types", "",
         "| kind | edge-level | node-level evidence |", "|---|---:|---:|"]
    for k in sorted(set(edge_refs) | set(ev_refs)):
        L.append(f"| {k} | {edge_refs.get(k,0)} | {ev_refs.get(k,0)} |")
    non_pmid = sum(v for k, v in ev_refs.items() if k != "pmid")
    L += ["", f"Total evidence items: **{evs}**",
          f"Non-PMID references (the population implicated in issues #7450 / #7514): "
          f"{pct(non_pmid, evs)}", "",
          "## Interpretation notes", "",
          "- Uncited edges are a coverage fact, not an error. They are never counted",
          "  as unsupported in any headline figure.",
          "- Edge annotation richness varies between files. See `per_file.csv` for",
          "  counts against `creation_date` / `updated_date`.", ""]
    (out / "structure.md").write_text("\n".join(L), encoding="utf-8")

    with (out / "per_file.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "edges", "cited", "created", "updated"])
        w.writeheader(); w.writerows(per_file)

    print("\n".join(L))
    print(f"\nwrote {out/'structure.md'} and {out/'per_file.csv'}")


# ------------------------------------------------------------------ sample

def cmd_sample(args):
    """Draw ``--n`` disorders with a fixed seed and record them in ``sample.json``.

    Files that do not parse are skipped and listed, so the sample keeps its size.
    """
    repo, out = Path(args.repo), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    files = sorted((repo / "kb" / "disorders").glob("*.yaml"))
    rng = random.Random(args.seed)
    drawn, failures, pool = [], [], list(files)
    rng.shuffle(pool)
    for f in pool:
        if len(drawn) >= args.n:
            break
        try:
            doc = yaml.safe_load(f.read_text(encoding="utf-8"))
            assert isinstance(doc, dict)
        except Exception as e:
            failures.append({"file": f.name, "error": str(e)[:200]})
            continue
        drawn.append(f.name)
    meta = {"commit": commit_of(repo), "seed": args.seed, "n_requested": args.n,
            "drawn": drawn, "parse_failures": failures,
            "drawn_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (out / "sample.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print(f"drew {len(drawn)} disorders, seed {args.seed}, "
          f"{len(failures)} parse failures skipped")
    print(f"wrote {out/'sample.json'}")


# ------------------------------------------------------------------ sheets

def cmd_sheets(args):
    """Write the edge and evidence sheets for the drawn disorders, verdicts left blank.

    Stops without writing if either sheet already holds an entry made by hand, unless
    ``--force`` is given.
    """
    out = Path(args.out)
    filled = [p.name for p in (out / "audit_edges.csv", out / "audit_evidence.csv")
              if _has_manual_entries(p)]
    if filled and not args.force:
        sys.exit(f"{', '.join(filled)} already filled in by hand: nothing written "
                 "(--force overwrites)")
    meta = json.loads((out / "sample.json").read_text())
    repo = Path(args.repo) if args.repo else Path("dismech")
    d = repo / "kb" / "disorders"
    erows, vrows = [], []
    for name in meta["drawn"]:
        doc = yaml.safe_load((d / name).read_text(encoding="utf-8"))
        disorder = doc.get("name") or name
        mondo = ((doc.get("disease_term") or {}).get("term") or {}).get("id")
        common = {"disorder": disorder, "mondo_id": mondo, "file": name,
                  "creation_date": doc.get("creation_date"),
                  "updated_date": doc.get("updated_date")}
        for e in walk_edges(doc):
            erows.append({**{k: "" for k in EDGE_FIELDS}, **common, **e})
        for v in walk_evidence(doc, []):
            vrows.append({**{k: "" for k in EV_FIELDS},
                          "disorder": disorder, "mondo_id": mondo, "file": name,
                          "path": v.get("path"), "claim_name": v.get("claim_name"),
                          "claim_description": v.get("claim_description"),
                          "asserted_slots": json.dumps(v.get("asserted_slots") or {}),
                          "ontology_terms": ";".join(v.get("ontology_terms") or []),
                          "reference": v.get("reference"),
                          "ref_kind": ref_kind(v.get("reference")),
                          "reference_title": v.get("reference_title"),
                          "supports_curated": v.get("supports"),
                          "evidence_source": v.get("evidence_source"),
                          "snippet": v.get("snippet"),
                          "explanation": v.get("explanation")})

    _csv(out / "audit_edges.csv", EDGE_FIELDS, erows)
    _csv(out / "audit_evidence.csv", EV_FIELDS, vrows)
    print(f"{len(erows)} edge rows, {len(vrows)} evidence rows")
    print("verdict / flags / verification_level / source_quote / reason are blank BY DESIGN.")
    print("Fill them in yourself. Do not have a model fill them in.")
    print(f"wrote {out/'audit_edges.csv'} and {out/'audit_evidence.csv'}")


def _has_manual_entries(p: Path) -> bool:
    """Tell whether a sheet exists and any of its hand-filled columns is not empty."""
    if not p.exists():
        return False
    with p.open(encoding="utf-8", newline="") as fh:
        return any((row.get(k) or "").strip() for row in csv.DictReader(fh)
                   for k in MANUAL_FIELDS)


def _csv(p: Path, fields, rows):
    with p.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


# ----------------------------------------------------------------- sources

def cmd_sources(args):
    """Download from PubMed the abstracts cited in the two audit sheets.

    Reads the sheets written by ``sheets`` and needs ``NCBI_EMAIL``. Abstracts already in
    ``sources/`` are not fetched again; references other than PMIDs are left to the reader.
    """
    out = Path(args.out); sd = out / "sources"; sd.mkdir(parents=True, exist_ok=True)
    pmids = set()
    for fn in ("audit_edges.csv", "audit_evidence.csv"):
        p = out / fn
        if p.exists():
            for r in csv.DictReader(p.open(encoding="utf-8")):
                if pmid_of(r.get("reference", "")):
                    pmids.add(pmid_of(r["reference"]))
    pmids = sorted(pmids - {p.stem for p in sd.glob("*.txt")})
    print(f"{len(pmids)} abstracts to fetch")
    email = os.environ.get("NCBI_EMAIL") or sys.exit("set NCBI_EMAIL")
    key = os.environ.get("NCBI_API_KEY")
    for i in range(0, len(pmids), 100):
        batch = pmids[i:i + 100]
        params = {"db": "pubmed", "id": ",".join(batch), "retmode": "xml",
                  "tool": "dismech-audit", "email": email}
        if key:
            params["api_key"] = key
        r = requests.post(f"{EUTILS}/efetch.fcgi", data=params, timeout=90)
        r.raise_for_status()
        import xml.etree.ElementTree as ET
        root = ET.fromstring(r.text)
        for art in root.iter("PubmedArticle"):
            pm = art.find(".//MedlineCitation/PMID")
            if pm is None:
                continue
            title_el = art.find(".//ArticleTitle")
            title = "".join(title_el.itertext()) if title_el is not None else ""
            parts = []
            for ab in art.iter("AbstractText"):
                lab = ab.get("Label")
                txt = "".join(ab.itertext())
                parts.append(f"{lab}: {txt}" if lab else txt)
            (sd / f"{pm.text.strip()}.txt").write_text(
                f"PMID: {pm.text.strip()}\nTITLE: {title.strip()}\n\n"
                + "\n".join(parts), encoding="utf-8")
        print(f"  {min(i+100, len(pmids))}/{len(pmids)}")
        time.sleep(0.11 if key else 0.34)
    print(f"wrote abstracts to {sd}")
    print("Non-PMID references (DOI, ORPHA, clinicaltrials) are not fetched here.")
    print("Retrieve those by hand and note the source in the reason column.")


# --------------------------------------------------------------- summarise

def cmd_summarise(args):
    """Summarise the verdicts entered by hand, with Wilson intervals, in ``summary.md``.

    Rows without a verdict are ignored; uncited edges are counted apart, never as unsupported.
    """
    out = Path(args.out)
    E = [r for r in csv.DictReader((out / "audit_edges.csv").open(encoding="utf-8"))]
    V = [r for r in csv.DictReader((out / "audit_evidence.csv").open(encoding="utf-8"))]
    meta = json.loads((out / "sample.json").read_text())

    def block(rows, title, cited_only=False):
        adj = [r for r in rows if r.get("verdict")]
        if cited_only:
            adj = [r for r in adj if r["verdict"] != "UNCITED"]
        c = Counter(r["verdict"] for r in adj)
        L = [f"## {title}", "", f"Adjudicated n = **{len(adj)}**", "",
             "| verdict | n | share of adjudicated | 95% CI |", "|---|---:|---:|---|"]
        for k, v in c.most_common():
            p, lo, hi = wilson(v, len(adj))
            L.append(f"| {k} | {v} | {p:.1%} | {lo:.1%}-{hi:.1%} |")
        fl = Counter(f for r in adj for f in (r.get("flags") or "").split(";") if f.strip())
        if fl:
            L += ["", "| flag | n |", "|---|---:|"] + [f"| {k} | {v} |" for k, v in fl.most_common()]
        return L, c, len(adj)

    Le, ce, ne = block(E, "Causal edges (cited only)", cited_only=True)
    Lv, cv, nv = block(V, "Evidence items")

    bad_e = ce["CITED_UNSUPPORTED"] + ce["CITED_CATEGORY_MISMATCH"]
    bad_v = cv["UNSUPPORTED"]
    L = [f"# DisMech audit — summary", "",
         f"DisMech commit: `{meta['commit']}`  ",
         f"Sampling seed: {meta['seed']}  ",
         f"Disorders drawn: {len(meta['drawn'])}  ",
         f"Uncited edges: {sum(1 for r in E if r.get('verdict')=='UNCITED')} "
         f"(coverage fact, NOT counted as unsupported)", ""] + Le + [""] + Lv + ["",
         "## Stopping rules (pre-registered)", ""]
    if ne and bad_e == 0 and bad_v == 0:
        L += ["**Premise falsified on this sample.** Zero unsupported or category-mismatched",
              "items among adjudicated cited claims. Report this and build nothing further on it."]
    else:
        L += [f"Non-supporting cited edges: {bad_e}/{ne}. Unsupported evidence items: {bad_v}/{nv}.",
              "Premise not falsified on this sample."]
    L += ["", "## Limitations, to be carried into any writeup", "",
          "- Single rater, a fourth-year medical student, not a rare disease specialist.",
          "- Intra-rater reliability only. No independent adjudication.",
          "- Abstract-level unless noted per row. UNSUPPORTED means the abstract does not",
          "  support the claim, not that the paper does not.",
          "- Uncited, insufficient and unsupported are reported separately throughout.",
          "- No single 'percent of DisMech is wrong' figure is derivable from this table.", ""]
    (out / "summary.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


def cmd_reliability(args):
    """Compare pass 1 against a blinded second pass and print agreement and Cohen's kappa.

    The second pass is read from audit_edges_pass2.csv / audit_evidence_pass2.csv, matched on
    the same row order. Judgments count as stable from kappa 0.6 upwards.
    """
    out = Path(args.out)
    tot = agree = 0
    cats = Counter(); joint = Counter()
    for base in ("audit_edges", "audit_evidence"):
        p1, p2 = out / f"{base}.csv", out / f"{base}_pass2.csv"
        if not p2.exists():
            continue
        A = list(csv.DictReader(p1.open(encoding="utf-8")))
        B = list(csv.DictReader(p2.open(encoding="utf-8")))
        for a, b in zip(A, B):
            if a.get("verdict") and b.get("verdict"):
                tot += 1
                agree += a["verdict"] == b["verdict"]
                cats[a["verdict"]] += 1
                joint[(a["verdict"], b["verdict"])] += 1
    if not tot:
        sys.exit("no paired verdicts found; create *_pass2.csv first")
    po = agree / tot
    n1 = Counter(a for (a, _) in joint.elements())
    n2 = Counter(b for (_, b) in joint.elements())
    pe = sum(n1[k] * n2[k] for k in set(n1) | set(n2)) / (tot * tot)
    kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
    print(f"paired verdicts: {tot}\npercent agreement: {po:.1%}\nCohen's kappa: {kappa:.3f}")
    print("PASS" if kappa >= 0.6 else
          "BELOW THRESHOLD — judgments are not stable enough to report a rate.")


def main():
    """Parse the command line and run the chosen step of the audit."""
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn, extra in [
        ("structure", cmd_structure, [("--repo", {"required": True})]),
        ("sample", cmd_sample, [("--repo", {"required": True}),
                                ("--n", {"type": int, "default": 20}),
                                ("--seed", {"type": int, "default": 42})]),
        ("sheets", cmd_sheets, [("--repo", {"default": "dismech"}),
                                ("--force", {"action": "store_true"})]),
        ("sources", cmd_sources, []),
        ("summarise", cmd_summarise, []),
        ("reliability", cmd_reliability, []),
    ]:
        p = sub.add_parser(name)
        p.add_argument("--out", default="audit/")
        for flag, kw in extra:
            p.add_argument(flag, **kw)
        p.set_defaults(func=fn)
    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
