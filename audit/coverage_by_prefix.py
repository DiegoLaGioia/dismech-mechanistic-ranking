#!/usr/bin/env python3
r"""Reference-check coverage, broken down by identifier prefix.

Runs DisMech's own reference_snippet_audit machinery over the whole knowledge
base and reports the verified / skipped-by-prefix / not-cached / mismatched
split PER PREFIX. Their tool computes the same four outcomes but aggregates
them, so which identifier families actually escape checking is not visible.

Nothing here reimplements their matching. It imports their CachedReferenceIndex
and check_pair, so "verified" means exactly what it means in their CI.

Usage, from C:\Users\diego\dismech-audit :

    python coverage_by_prefix.py --repo .\dismech --out audit\

Writes audit/coverage_by_prefix.md and audit/coverage_by_prefix.csv, plus
audit/mismatch_examples.md when a snippet is not found in its cached text.
"""

import argparse
import csv
import subprocess
import sys
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path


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


def main():
    """Check every reference/snippet pair and write the coverage report and table.

    Exits with a message if the DisMech modules cannot be imported from ``--repo``.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="dismech")
    ap.add_argument("--out", default="audit/")
    ap.add_argument("--limit", type=int, default=0, help="stop after N files (0 = all)")
    a = ap.parse_args()

    repo = Path(a.repo).resolve()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(repo / "src"))

    try:
        from dismech.reference_snippet_audit import (
            CachedReferenceIndex, PairOutcome, Unverified, check_pair,
            discover_field_names, iter_snippet_pairs, load_cache_dir,
            load_literal_bracket_patterns, load_skip_prefixes, _load_yaml,
        )
    except Exception as e:
        sys.exit(f"could not import dismech modules from {repo/'src'}: {e}\n"
                 f"try: pip install pyyaml  (and check the repo path)")

    schema = repo / "src" / "dismech" / "schema" / "dismech.yaml"
    config = repo / "conf" / "reference_validator_config.yaml"
    cache = repo / load_cache_dir(config)
    if not cache.is_dir():
        cache = repo / "references_cache"

    skip = load_skip_prefixes(config)
    print(f"cache dir      : {cache}  ({len(list(cache.glob('*.md')))} files)")
    print(f"skip_prefixes  : {sorted(skip)}")

    excerpt_fields, reference_fields = discover_field_names(schema)
    print(f"excerpt fields : {sorted(excerpt_fields)}")
    print(f"reference flds : {sorted(reference_fields)}\n")

    index = CachedReferenceIndex(cache, skip, load_literal_bracket_patterns(config))

    files = sorted((repo / "kb" / "disorders").glob("*.yaml"))
    if a.limit:
        files = files[:a.limit]

    tally = defaultdict(Counter)
    unreadable = []
    examples = defaultdict(list)

    for i, f in enumerate(files, 1):
        try:
            data = _load_yaml(f)
        except Exception as e:
            unreadable.append(f"{f.name}: {e.__class__.__name__}")
            continue
        for pair in iter_snippet_pairs(f, data, excerpt_fields, reference_fields):
            rid = pair.reference_id
            prefix = rid.split(":", 1)[0].lower() if ":" in rid else "(none)"
            res = check_pair(index, pair)
            if isinstance(res, Unverified):
                key = "MISMATCH"
                if len(examples[prefix]) < 3:
                    examples[prefix].append((f.name, pair.location, rid, res.reason[:160]))
            elif res is PairOutcome.VERIFIED:
                key = "VERIFIED"
            elif res is PairOutcome.SKIPPED_PREFIX:
                key = "SKIPPED_PREFIX"
            else:
                key = "NOT_CACHED"
            tally[prefix][key] += 1
        if i % 200 == 0:
            print(f"  {i}/{len(files)} files")

    cols = ["VERIFIED", "SKIPPED_PREFIX", "NOT_CACHED", "MISMATCH"]
    rows = []
    for prefix, c in sorted(tally.items(), key=lambda kv: -sum(kv[1].values())):
        n = sum(c.values())
        rows.append({"prefix": prefix, "total": n,
                     **{k: c[k] for k in cols},
                     "unchecked": c["SKIPPED_PREFIX"] + c["NOT_CACHED"],
                     "unchecked_pct": f"{(c['SKIPPED_PREFIX']+c['NOT_CACHED'])/n:.1%}",
                     "in_skip_prefixes": prefix.upper() in {s.upper() for s in skip}})

    with (out / "coverage_by_prefix.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    tot = Counter()
    for c in tally.values():
        tot.update(c)
    N = sum(tot.values())
    unchecked = tot["SKIPPED_PREFIX"] + tot["NOT_CACHED"]
    p, lo, hi = wilson(unchecked, N)

    try:
        commit = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        commit = "UNKNOWN"

    L = ["# Reference-check coverage by identifier prefix", "",
         f"DisMech commit `{commit}`  ",
         f"Files audited: {len(files) - len(unreadable)}/{len(files)}"
         + (f" ({len(unreadable)} unreadable)" if unreadable else "") + "  ",
         f"Reference/snippet pairs: **{N}**", "",
         "Computed with DisMech's own `CachedReferenceIndex` and `check_pair`,",
         "so VERIFIED means what it means in their CI.", "",
         "## Headline", "",
         f"- Verified against cached text: **{tot['VERIFIED']}/{N}** ({tot['VERIFIED']/N:.1%})",
         f"- Skipped by prefix: **{tot['SKIPPED_PREFIX']}** ({tot['SKIPPED_PREFIX']/N:.1%})",
         f"- Not cached locally: **{tot['NOT_CACHED']}** ({tot['NOT_CACHED']/N:.1%})",
         f"- Snippet not found in cached text: **{tot['MISMATCH']}** ({tot['MISMATCH']/N:.1%})",
         "",
         f"**Never substring-checked (skipped + not cached): {unchecked}/{N} = "
         f"{p:.1%}, 95% CI {lo:.1%}-{hi:.1%}**", "",
         "## By prefix", "",
         "| prefix | total | verified | skipped by prefix | not cached | mismatch | never checked | in skip_prefixes |",
         "|---|---:|---:|---:|---:|---:|---:|:---:|"]
    for r in rows:
        L.append(f"| `{r['prefix']}` | {r['total']} | {r['VERIFIED']} | {r['SKIPPED_PREFIX']} | "
                 f"{r['NOT_CACHED']} | {r['MISMATCH']} | {r['unchecked']} ({r['unchecked_pct']}) | "
                 f"{'yes' if r['in_skip_prefixes'] else 'no'} |")

    L += ["", "## Reading this table", "",
          "Two distinct mechanisms remove a pair from checking:", "",
          "1. `SKIPPED_PREFIX` — the prefix is listed in `conf/reference_validator_config.yaml`.",
          "   Deliberate, documented, and applies to dataset accessions plus DOI.",
          "2. `NOT_CACHED` — the prefix is *not* skipped, so a check is attempted, but no",
          "   body exists in `references_cache/`. With `unknown_prefix_severity: WARNING`",
          "   this does not fail CI. Any prefix with a high `not cached` count and",
          "   `in skip_prefixes: no` is escaping validation by this second route.", "",
          "A mismatch is not an error verdict about the science: it means the snippet text",
          "was not found as a substring of the cached body, which can also indicate a stale",
          "or wrong cache entry.", ""]
    if unreadable:
        L += ["## Unreadable files", ""] + [f"- {u}" for u in unreadable] + [""]

    (out / "coverage_by_prefix.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:40]))
    print(f"\nwrote {out/'coverage_by_prefix.md'} and {out/'coverage_by_prefix.csv'}")

    if any(examples.values()):
        ex = ["# Mismatch examples (first 3 per prefix)", ""]
        for prefix, items in sorted(examples.items()):
            ex.append(f"## `{prefix}`")
            for fn, loc, rid, reason in items:
                ex += [f"- **{fn}** `{loc}`", f"  - reference: `{rid}`", f"  - {reason}"]
            ex.append("")
        (out / "mismatch_examples.md").write_text("\n".join(ex), encoding="utf-8")
        print(f"wrote {out/'mismatch_examples.md'}")


if __name__ == "__main__":
    main()
