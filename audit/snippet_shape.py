#!/usr/bin/env python3
r"""Snippet-shape filter: mechanistic claims backed by structured-record fields, not prose.

It finds which evidence supporting *mechanistic* claims is drawn from
structured-record fields rather than from prose about mechanism.

Motivation. In Canavan_Disease.yaml a causal edge to `EEG abnormality` is
supported by the snippet "HP:0002353 | EEG abnormality | Very frequent" quoted
from ORPHA:141. The snippet is verbatim-correct and passes CI. It is a
phenotype-frequency table row, which carries no causal information. The question
this script answers is whether that is three anecdotes or a systematic pattern.

The classification is purely by SHAPE and needs no judgment: a pipe-delimited
row, an HPO identifier, a frequency vocabulary term, or management language is
detectable by regex. The script does not decide whether any claim is wrong. It
counts how often mechanistic claims are backed by non-mechanistic source shapes,
and writes every instance out so a human can look.

Two claim populations are examined, both of which assert mechanism:
  EDGE  evidence attached to a `pathophysiology[].downstream[]` causal edge
  NODE  evidence attached to a `pathophysiology[]` node itself

Everything else (phenotypes, prevalence, diagnosis, treatments) is EXCLUDED,
because a frequency table row is a perfectly good source for a frequency claim.
That exclusion is the whole point: it is what makes a hit meaningful.

Usage, from C:\Users\diego\dismech-audit :

    python snippet_shape.py --repo .\dismech --out audit\

Writes audit/snippet_shape.md and audit/snippet_shape_hits.csv
"""

import argparse
import csv
import re
import subprocess
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path

import yaml

# --- shape detectors, ordered; first match wins -----------------------------

FREQ_WORDS = r"(?:obligate|very frequent|frequent|occasional|very rare|excluded)"

SHAPES = [
    ("TABLE_ROW_HPO", re.compile(r"HP:\d{5,7}\s*\|")),
    ("TABLE_ROW", re.compile(r"\S\s*\|\s*\S.*\|")),
    ("HPO_ID", re.compile(r"\bHP:\d{5,7}\b")),
    ("FREQUENCY_TERM", re.compile(rf"\b{FREQ_WORDS}\b", re.I)),
    ("PREVALENCE_FIGURE", re.compile(
        r"\b(?:prevalence|incidence)\b.{0,40}?\b\d|\b1\s*[/:]\s*\d[\d,\.]{2,}", re.I)),
    ("MANAGEMENT_LANGUAGE", re.compile(
        r"\b(?:to minimi[sz]e|recommend(?:ed|s|ation)?|surveillance|"
        r"should be (?:offered|considered|monitored)|management (?:of|includes)|"
        r"supportive care|physical therapy|seating posture|screening (?:for|is))\b", re.I)),
    ("INHERITANCE_BOILERPLATE", re.compile(
        r"\b(?:autosomal (?:dominant|recessive)|x-linked)\b.{0,30}\binheritance\b", re.I)),
    ("DIAGNOSTIC_CRITERION", re.compile(
        r"\bdiagnosis (?:is|of) .{0,40}\bestablished\b|\bdiagnostic criteria\b", re.I)),
]

# Non-literature identifier prefixes: structured database records rather than
# papers. Not an error in itself, but relevant when the claim is mechanistic.
STRUCTURED_PREFIXES = {"orpha", "mondo", "ncit", "cggv", "clinicaltrials",
                       "geo", "url", "https", "cgds", "civic_assertion", "civic_eid"}


def shape_of(snippet: str) -> str:
    """Name of the first shape in ``SHAPES`` that the snippet matches, or ``PROSE``."""
    s = snippet or ""
    for name, rx in SHAPES:
        if rx.search(s):
            return name
    return "PROSE"


def wilson(k, n):
    """Proportion ``k / n`` with its 95% Wilson interval, as ``(p, low, high)``.

    Better than the normal approximation at small n. All zeros when ``n`` is 0.
    """
    if n == 0:
        return 0.0, 0.0, 0.0
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def prefix_of(ref: str) -> str:
    """Lowercase prefix of a reference identifier, or ``(none)`` without a colon."""
    r = (ref or "").strip()
    return r.split(":", 1)[0].lower() if ":" in r else "(none)"


def main():
    """Classify the evidence on mechanistic claims and write the report and the hits.

    A hit is a snippet that is not prose, or any snippet cited to a structured record. Files
    that do not parse are skipped silently but still counted in the report header.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="dismech")
    ap.add_argument("--out", default="audit/")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    repo, out = Path(a.repo), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    files = sorted((repo / "kb" / "disorders").glob("*.yaml"))
    if a.limit:
        files = files[:a.limit]

    rows = []
    counts = defaultdict(Counter)      # population -> shape
    by_prefix = defaultdict(Counter)   # population -> prefix
    struct_shape = defaultdict(Counter)

    for i, f in enumerate(files, 1):
        try:
            doc = yaml.safe_load(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(doc, dict):
            continue
        disorder = doc.get("name") or f.stem
        for node in doc.get("pathophysiology") or []:
            if not isinstance(node, dict):
                continue
            src = node.get("name")

            def emit(pop, ev_list, target=None, link=None, claim_desc=None):
                for e in ev_list or []:
                    if not isinstance(e, dict):
                        continue
                    snip = e.get("snippet") or ""
                    if not snip.strip():
                        continue
                    sh = shape_of(snip)
                    pf = prefix_of(e.get("reference"))
                    counts[pop][sh] += 1
                    by_prefix[pop][pf] += 1
                    if pf in STRUCTURED_PREFIXES:
                        struct_shape[pop][sh] += 1
                    if sh != "PROSE" or pf in STRUCTURED_PREFIXES:
                        rows.append({
                            "population": pop, "disorder": disorder, "file": f.name,
                            "source_node": src, "target_node": target or "",
                            "causal_link_type": link or "",
                            "claim_description": (claim_desc or "")[:300],
                            "reference": e.get("reference"), "prefix": pf,
                            "reference_title": e.get("reference_title"),
                            "supports_curated": e.get("supports"),
                            "evidence_source": e.get("evidence_source"),
                            "snippet_shape": sh, "snippet": snip[:400],
                            "explanation": (e.get("explanation") or "")[:300],
                        })

            emit("NODE", node.get("evidence"), claim_desc=node.get("description"))
            for edge in node.get("downstream") or []:
                if isinstance(edge, dict):
                    emit("EDGE", edge.get("evidence"),
                         target=edge.get("target"),
                         link=edge.get("causal_link_type"),
                         claim_desc=edge.get("description"))
        if i % 400 == 0:
            print(f"  {i}/{len(files)}")

    if rows:
        with (out / "snippet_shape_hits.csv").open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)

    try:
        commit = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        commit = "UNKNOWN"

    L = ["# Snippet shape on mechanistic claims", "",
         f"DisMech commit `{commit}`  ",
         f"Files: {len(files)}", "",
         "Only evidence attached to `pathophysiology` nodes (NODE) and to their",
         "`downstream` causal edges (EDGE) is counted. Phenotype, prevalence,",
         "diagnosis and treatment evidence is excluded by design: a frequency table",
         "row is a fine source for a frequency claim. Shape is detected by regex,",
         "no judgment is involved.", ""]

    for pop in ("EDGE", "NODE"):
        c = counts[pop]
        n = sum(c.values())
        if not n:
            continue
        nonprose = n - c["PROSE"]
        p, lo, hi = wilson(nonprose, n)
        L += [f"## {pop} — {n} evidence items on mechanistic claims", "",
              f"**Non-prose source shape: {nonprose}/{n} = {p:.1%} "
              f"(95% CI {lo:.1%}-{hi:.1%})**", "",
              "| shape | n | share |", "|---|---:|---:|"]
        for k, v in c.most_common():
            L.append(f"| {k} | {v} | {v/n:.1%} |")
        sp = sum(v for k, v in by_prefix[pop].items() if k in STRUCTURED_PREFIXES)
        pp, plo, phi = wilson(sp, n)
        L += ["", f"Cited to a structured-record identifier rather than a paper: "
                  f"{sp}/{n} = {pp:.1%} (95% CI {plo:.1%}-{phi:.1%})", "",
              "| prefix | n |", "|---|---:|"]
        for k, v in by_prefix[pop].most_common(12):
            L.append(f"| `{k}` | {v} |")
        if struct_shape[pop]:
            L += ["", "Shape *within* structured-record citations:", "",
                  "| shape | n |", "|---|---:|"]
            for k, v in struct_shape[pop].most_common():
                L.append(f"| {k} | {v} |")
        L.append("")

    L += ["## How to read a hit", "",
          "A row in `snippet_shape_hits.csv` is not an error. It is a place where a",
          "mechanistic claim is supported by material whose shape suggests it may not",
          "be about mechanism. `TABLE_ROW_HPO` and `FREQUENCY_TERM` on an EDGE are the",
          "strongest candidates, because a frequency annotation cannot establish a",
          "causal relation. `PROSE` cited to `orpha:` is weaker evidence of a problem",
          "and may be perfectly fine.", "",
          "Sort the CSV by `population` then `snippet_shape` and read the top of the",
          "EDGE / TABLE_ROW_HPO block first. If that block is small, the pattern is",
          "anecdotal and this line of work should stop.", ""]

    (out / "snippet_shape.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))
    print(f"\n{len(rows)} rows written to {out/'snippet_shape_hits.csv'}")


if __name__ == "__main__":
    main()
