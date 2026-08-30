# Snippet shape on mechanistic claims

> **Provenance and license.** The companion CSV `snippet_shape_hits.csv`
> contains selected fields and evidence snippets from Monarch Initiative
> DisMech commit `539b85e`. That upstream-derived content is redistributed
> under CC BY 4.0 with attribution; it is not covered by this repository's MIT
> license. See `../THIRD_PARTY_NOTICES.md`.

DisMech commit `539b85edecb88e502c2cb9a4a7a60258b2e3a14d`  
Files: 1730

Only evidence attached to `pathophysiology` nodes (NODE) and to their
`downstream` causal edges (EDGE) is counted. Phenotype, prevalence,
diagnosis and treatment evidence is excluded by design: a frequency table
row is a fine source for a frequency claim. Shape is detected by regex,
no judgment is involved.

## EDGE — 9218 evidence items on mechanistic claims

**Non-prose source shape: 1265/9218 = 13.7% (95% CI 13.0%-14.4%)**

| shape | n | share |
|---|---:|---:|
| PROSE | 7953 | 86.3% |
| TABLE_ROW_HPO | 1121 | 12.2% |
| FREQUENCY_TERM | 84 | 0.9% |
| MANAGEMENT_LANGUAGE | 26 | 0.3% |
| PREVALENCE_FIGURE | 12 | 0.1% |
| HPO_ID | 12 | 0.1% |
| DIAGNOSTIC_CRITERION | 7 | 0.1% |
| TABLE_ROW | 2 | 0.0% |
| INHERITANCE_BOILERPLATE | 1 | 0.0% |

Cited to a structured-record identifier rather than a paper: 1372/9218 = 14.9% (95% CI 14.2%-15.6%)

| prefix | n |
|---|---:|
| `pmid` | 7450 |
| `orpha` | 1281 |
| `doi` | 396 |
| `url` | 75 |
| `geo` | 7 |
| `clinicaltrials` | 4 |
| `https` | 4 |
| `civic_assertion` | 1 |

Shape *within* structured-record citations:

| shape | n |
|---|---:|
| TABLE_ROW_HPO | 1121 |
| PROSE | 225 |
| HPO_ID | 12 |
| FREQUENCY_TERM | 12 |
| TABLE_ROW | 2 |

## NODE — 15644 evidence items on mechanistic claims

**Non-prose source shape: 299/15644 = 1.9% (95% CI 1.7%-2.1%)**

| shape | n | share |
|---|---:|---:|
| PROSE | 15345 | 98.1% |
| FREQUENCY_TERM | 122 | 0.8% |
| TABLE_ROW | 58 | 0.4% |
| TABLE_ROW_HPO | 35 | 0.2% |
| MANAGEMENT_LANGUAGE | 33 | 0.2% |
| DIAGNOSTIC_CRITERION | 27 | 0.2% |
| PREVALENCE_FIGURE | 20 | 0.1% |
| INHERITANCE_BOILERPLATE | 3 | 0.0% |
| HPO_ID | 1 | 0.0% |

Cited to a structured-record identifier rather than a paper: 222/15644 = 1.4% (95% CI 1.2%-1.6%)

| prefix | n |
|---|---:|
| `pmid` | 14622 |
| `doi` | 784 |
| `orpha` | 161 |
| `url` | 22 |
| `ppr` | 16 |
| `clinicaltrials` | 15 |
| `cggv` | 9 |
| `geo` | 7 |
| `civic_assertion` | 4 |
| `cgds` | 3 |
| `civic_eid` | 1 |

Shape *within* structured-record citations:

| shape | n |
|---|---:|
| PROSE | 125 |
| TABLE_ROW | 58 |
| TABLE_ROW_HPO | 35 |
| FREQUENCY_TERM | 3 |
| HPO_ID | 1 |

## How to read a hit

A row in `snippet_shape_hits.csv` is not an error. It is a place where a
mechanistic claim is supported by material whose shape suggests it may not
be about mechanism. `TABLE_ROW_HPO` and `FREQUENCY_TERM` on an EDGE are the
strongest candidates, because a frequency annotation cannot establish a
causal relation. `PROSE` cited to `orpha:` is weaker evidence of a problem
and may be perfectly fine.

Sort the CSV by `population` then `snippet_shape` and read the top of the
EDGE / TABLE_ROW_HPO block first. If that block is small, the pattern is
anecdotal and this line of work should stop.
