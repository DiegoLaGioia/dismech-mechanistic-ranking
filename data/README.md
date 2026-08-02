# `adjudication.csv`

150 hard negative pairs, adjudicated by hand and then classified. One row per
pair. The reasoning is in `../ADJUDICATION.md`, the classification and its
contested boundary calls in `../CATEGORIES.md`. Where the CSV and the markdown
disagree, the markdown is the record.

Disease names, pool ranks and shared-term counts come from
`experiments/dump_samples.py` at the pinned commit with fixed seeds. Mechanism
strings and verdicts are parsed out of `ADJUDICATION.md` by
`experiments/make_adjudication_csv.py`, which asserts the published counts and
fails if they do not reproduce.

| column | meaning |
|---|---|
| `sample` | `A` top 50 under the walk, `B` 50 drawn uniformly from the same 600, `C` top 50 under the raw shared-GO count |
| `listing_position` | 1–50 in the order the sample appears in `ADJUDICATION.md`; empty for B, which is listed by pool rank |
| `pool_rank_walk` | rank among the 600 hard negatives under the walk; empty for C, which is ranked by the count |
| `disease_a`, `disease_b` | names as they appear in DisMech |
| `shared_go_count` | GO terms the two diseases share, which is the baseline score |
| `shared_mechanism` | the mechanism named at adjudication; empty for the 21 `NO` verdicts in sample B, which were not itemised |
| `verdict` | `YES` a shared mechanism at the level of a complex, a pathway step or a shared regulator; `BORDERLINE` related at the level of an organ system or broad process class; `NO` |
| `category` | `1` one clinical entity split across Mondo entries by gene, inheritance or subtype; `2` distinct diseases inside a family nosology already names; `3` distinct diseases with no standard group containing both. Empty where the verdict is `NO` |
| `category_label` | the same, spelled out |
| `pair_as_written` | the shorthand used in the markdown, for matching rows by eye |

| sample | YES | cat 1 | cat 2 | cat 3 | BORDERLINE | NO |
|---|---:|---:|---:|---:|---:|---:|
| A — walk | 47 | 18 | 24 | 5 | 3 | 0 |
| C — count | 41 | 21 | 18 | 2 | 6 | 3 |
| B — random | 13 | 4 | 7 | 2 | 16 | 21 |

Two things to know before using it. Every pair here was drawn from a set built as
negatives, and the verdicts say that between a quarter and a half of that set is
mislabelled, so the `verdict` column is not a ground-truth positive set without
reading §5.5h of the proposal first. And the adjudication was unblinded with a
single adjudicator who had an interest in the answer, so precision computed from
this table is an upper bound.
