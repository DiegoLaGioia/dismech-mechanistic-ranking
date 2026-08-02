# DisMech structural audit

Commit: `539b85edecb88e502c2cb9a4a7a60258b2e3a14d`
Files parsed: 1730/1730

## Causal edges (`pathophysiology[].downstream`)

- Unique edges: **18803**
- Carrying `evidence`: 8902/18803 (47.3%, 95% CI 46.6%-48.1%)
- Carrying `description`: 14601/18803 (77.7%, 95% CI 77.1%-78.2%)
- Carrying `causal_link_type`: 12856/18803 (68.4%, 95% CI 67.7%-69.0%)

`causal_link_type` distribution: {'DIRECT': 6059, 'INDIRECT_KNOWN_INTERMEDIATES': 3315, 'INDIRECT_UNKNOWN_INTERMEDIATES': 3160, 'UNKNOWN': 322}

## Reference types

| kind | edge-level | node-level evidence |
|---|---:|---:|
| cgds | 0 | 5 |
| cggv | 0 | 523 |
| civic_assertion | 1 | 26 |
| civic_eid | 0 | 13 |
| clinicaltrials | 4 | 984 |
| doi | 396 | 5051 |
| geo | 7 | 87 |
| https | 4 | 18 |
| metabolights | 0 | 6 |
| ncit | 0 | 29 |
| orpha | 1281 | 7192 |
| other | 0 | 1 |
| pmid | 7450 | 72558 |
| ppr | 0 | 24 |
| url | 75 | 587 |

Total evidence items: **87104**
Non-PMID references (the population implicated in issues #7450 / #7514): 14546/87104 (16.7%, 95% CI 16.5%-16.9%)

## Interpretation notes

- Uncited edges are a coverage fact, not an error. They are never counted
  as unsupported in any headline figure.
- Edge annotation richness varies between files. See `per_file.csv` for
  counts against `creation_date` / `updated_date`.
