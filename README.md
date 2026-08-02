# Ranking mechanistic relationships between rare diseases on DisMech

Measurement code, benchmark harness and adjudicated data for a Track 1 submission
to Anthropic's AI for Science rare disease research grants.

All measurements are at DisMech commit `539b85edecb88e502c2cb9a4a7a60258b2e3a14d`,
1–2 August 2026.

## What is here

| file | what it is |
|---|---|
| `PROPOSAL.md` | the submitted document, with every figure cross-referenced to the script that produces it |
| `STATE.md` | the same measurements without the proposal framing, self-contained |
| `GROUND_TRUTH.md` | the hand-written positive set and how it was built |
| `ADJUDICATION.md` | 150 hard negatives adjudicated one by one, with the shared mechanism named for each |
| `CATEGORIES.md` | the same 150 classified as same-disease / already-grouped family / distinct-not-grouped, and what that does to the headline |
| `CHANGES.md` | point-by-point response to two rounds of external review, including what was withdrawn |
| `bench.py` | rebuilds the positive set, the three negative sets, every scorer and the paired DeLong test, fixed seeds |
| `rebuild_dump.py` | parses the DisMech YAML into the JSON dump the harness reads |
| `pos.py` | the positive set as code |
| `exp_*.py` | the individual experiments, each one importing the harness |
| `dismech_audit.py`, `coverage_by_prefix.py`, `snippet_shape.py`, `validate_graph_pointers.py` | the substrate integrity audit, including the two Monarch issues it reproduces |
| `audit/` | audit outputs |

## Reproducing the figures

Requires Python 3.11+, `numpy` and `pyyaml`, and a clone of
[monarch-initiative/dismech](https://github.com/monarch-initiative/dismech) at the
commit above.

```bash
git clone https://github.com/monarch-initiative/dismech
python3 rebuild_dump.py 0 1730          # writes /tmp/dm/{all,graphs,m0,m900}.json
cp pos.py bench.py /tmp/dm/
python3 bench.py                        # substrate counts and set sizes
python3 exp_0a.py                       # gene-layer weight sweep, baselines
python3 exp_0b_L3.py                    # layer diagnostics, direction-discordant layer
python3 exp_L2.py                       # co-citation layer
python3 exp_fp.py                       # top 50 under the walk, for adjudication
python3 exp_fp_count.py                 # top 50 under the raw shared-GO count
python3 exp_baserate.py                 # 50 drawn uniformly, for the base rate
python3 exp_t4.py                       # repaired pool: closure of the positive set excluded
```

Edit the `D = ` path at the top of `rebuild_dump.py` to point at
`dismech/kb/disorders`.

## Headline numbers, and where they come from

- 1,730 diseases, 10,500 GO annotations over 2,203 terms, 18,805 downstream edges — `rebuild_dump.py`
- 17 held-out positive pairs after strict name matching and gene exclusion — `bench.py`
- heterogeneous walk 0.699 against hard negatives, raw shared-GO count 0.571, paired DeLong +0.129 [+0.039, +0.219], p = 0.0049 — `exp_0a.py`
- gene-layer weight sweep non-monotone, peaking at 0.699 and collapsing to 0.626 where the term layer is removed — `exp_0a.py`
- top 50 under the walk: 47 of 50 are genuine mechanistic relationships, against 13 of 50 drawn uniformly — `ADJUDICATION.md`
- of those 47, five are distinct diseases not already grouped: 2.50× the base rate, 95% CI [0.51, 12.29] — `CATEGORIES.md`
- repaired pool: walk 0.703, count 0.574, DeLong +0.129 [+0.039, +0.218], p = 0.0048 — `exp_t4.py`

## What this is not

The negative set is not a benchmark. Between a quarter and a half of it is
unlabelled positives, measured on a uniform subsample, and publishing it as a
benchmark would propagate that defect. It is published as a partially labelled
set with the contamination rate attached.

The adjudication was not blinded and was done by one person. Every precision
figure above is an upper bound.

## Licence

MIT, see `LICENSE`. DisMech itself is licensed by the Monarch Initiative and is
not redistributed here.
