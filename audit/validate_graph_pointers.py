#!/usr/bin/env python3
r"""Graph foreign-key validator for DisMech.

Several fields point at pathophysiology nodes by name, within the same file:

  discussions[].attaches_to[]              e.g. "pathophysiology#Node Name"
  treatments[].target_mechanisms[].target
  treatments[].target_phenotypes[]         -> phenotypes[].name
  experimental_models[].modeled_mechanisms[].target
  pathophysiology[].downstream[].target    -> another pathophysiology node

Nothing currently checks that these resolve. This script does, reports every
dangling pointer with file and line number, and proposes the closest existing
name so a curator can accept or reject a fix rather than hunt for one.

Advisory and read-only. It writes a report and a repair table; it never edits
a knowledge base file.

Usage
    python validate_graph_pointers.py --repo .\dismech --out audit\
    python validate_graph_pointers.py --repo .\dismech --strict     # exit 1 on any dangling pointer

Outputs
    audit/dangling_pointers.csv   one row per unresolved pointer, with a suggestion
    audit/dangling_pointers.md    summary by field and by disease
"""

import argparse
import csv
import difflib
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

SUGGEST_CUTOFF = 0.72


def line_index(text: str, needle: str, used: set) -> int:
    """First line number containing `needle` that has not been claimed yet.

    The line is added to ``used``, so repeated targets get successive lines. 0 if not found.
    """
    for i, line in enumerate(text.split("\n"), 1):
        if i in used:
            continue
        if needle and needle in line:
            used.add(i)
            return i
    return 0


def node_of(pointer: str) -> str:
    """Node name in an `attaches_to` value, given bare or as 'section#Name'."""
    return pointer.split("#", 1)[1].strip() if "#" in pointer else pointer.strip()


def check_file(path: Path):
    """List the unresolved pointers of one disorder file, each with the closest existing name.

    Returns:
        The rows and None, or no rows and an error record if the YAML does not parse.
    """
    raw = path.read_text(encoding="utf-8")
    try:
        doc = yaml.safe_load(raw)
    except Exception as e:
        return [], {"file": path.name, "error": f"{e.__class__.__name__}"}
    if not isinstance(doc, dict):
        return [], None

    disease = doc.get("name") or path.stem
    mondo = ((doc.get("disease_term") or {}).get("term") or {}).get("id")
    nodes = [n.get("name") for n in (doc.get("pathophysiology") or [])
             if isinstance(n, dict) and n.get("name")]
    phenos = [p.get("name") for p in (doc.get("phenotypes") or [])
              if isinstance(p, dict) and p.get("name")]
    nodeset, phenoset = set(nodes), set(phenos)
    used_lines: set = set()
    out = []

    def flag(field, pointer, target, universe, names, ctx):
        if not target or target in universe:
            return
        sugg = difflib.get_close_matches(target, names, n=1, cutoff=SUGGEST_CUTOFF)
        out.append({
            "file": path.name, "disease": disease, "mondo_id": mondo,
            "field": field, "context": ctx,
            "pointer": pointer, "unresolved_target": target,
            "line": line_index(raw, target, used_lines),
            "suggestion": sugg[0] if sugg else "",
            "similarity": round(difflib.SequenceMatcher(None, target, sugg[0]).ratio(), 3) if sugg else "",
            "n_candidates": len(names),
        })

    for d in doc.get("discussions") or []:
        if not isinstance(d, dict):
            continue
        for a in d.get("attaches_to") or []:
            if isinstance(a, str):
                flag("discussions.attaches_to", a, node_of(a), nodeset, nodes,
                     d.get("discussion_id") or "")

    for t in doc.get("treatments") or []:
        if not isinstance(t, dict):
            continue
        for m in t.get("target_mechanisms") or []:
            if isinstance(m, dict):
                flag("treatments.target_mechanisms.target", m.get("target"),
                     (m.get("target") or "").strip(), nodeset, nodes, t.get("name") or "")
        for p in t.get("target_phenotypes") or []:
            nm = p.get("name") if isinstance(p, dict) else p
            if isinstance(nm, str):
                flag("treatments.target_phenotypes", nm, nm.strip(), phenoset, phenos,
                     t.get("name") or "")

    for m in doc.get("experimental_models") or []:
        if not isinstance(m, dict):
            continue
        for mm in m.get("modeled_mechanisms") or []:
            if isinstance(mm, dict):
                flag("experimental_models.modeled_mechanisms.target", mm.get("target"),
                     (mm.get("target") or "").strip(), nodeset, nodes, m.get("name") or "")

    for n in doc.get("pathophysiology") or []:
        if not isinstance(n, dict):
            continue
        for e in n.get("downstream") or []:
            if isinstance(e, dict):
                flag("pathophysiology.downstream.target", e.get("target"),
                     (e.get("target") or "").strip(), nodeset, nodes, n.get("name") or "")
    return out, None


def main():
    """Check every disorder file, write the report and return the exit code."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="dismech")
    ap.add_argument("--out", default="audit/")
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 if any pointer is unresolved (for CI)")
    a = ap.parse_args()

    repo, out = Path(a.repo), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    files = sorted((repo / "kb" / "disorders").glob("*.yaml"))
    if not files:
        sys.exit(f"no YAML under {repo/'kb'/'disorders'}")

    rows, errors = [], []
    for f in files:
        r, err = check_file(f)
        rows.extend(r)
        if err:
            errors.append(err)

    if rows:
        with (out / "dangling_pointers.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    try:
        commit = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                         text=True).strip()
    except Exception:
        commit = "UNKNOWN"

    by_field = Counter(r["field"] for r in rows)
    by_disease = Counter(r["disease"] for r in rows)
    with_sugg = sum(1 for r in rows if r["suggestion"])

    L = ["# Dangling graph pointers in DisMech", "",
         f"Commit `{commit}` · {len(files)} disorder files"
         + (f" · {len(errors)} unparseable" if errors else ""), "",
         f"**{len(rows)} pointers do not resolve to an entity in their own file.**",
         f"{with_sugg} have a close-name suggestion at similarity ≥ {SUGGEST_CUTOFF}.", "",
         "## By field", "", "| field | unresolved |", "|---|---:|"]
    for k, v in by_field.most_common():
        L.append(f"| `{k}` | {v} |")
    L += ["", "## Most affected entries", "", "| disease | unresolved |", "|---|---:|"]
    for k, v in by_disease.most_common(15):
        L.append(f"| {k} | {v} |")
    L += ["", "## Examples with a proposed fix", "",
          "| file | field | unresolved target | suggestion | sim |",
          "|---|---|---|---|---:|"]
    for r in [x for x in rows if x["suggestion"]][:20]:
        L.append(f"| {r['file']} | `{r['field'].split('.')[-1]}` | {r['unresolved_target'][:44]} "
                 f"| {r['suggestion'][:44]} | {r['similarity']} |")
    L += ["", "## Notes", "",
          "- A suggestion is a string-similarity guess, not a curatorial decision.",
          "  Every one needs a human to accept or reject it.",
          "- `attaches_to` values may be bare names or `section#Name`; both forms are",
          "  resolved against `pathophysiology[].name` in the same file.",
          "- This is advisory. It reports; it does not edit.", ""]
    (out / "dangling_pointers.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:32]))
    print(f"\nwrote {out/'dangling_pointers.csv'} and {out/'dangling_pointers.md'}")

    if a.strict and rows:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
