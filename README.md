# Ranking mechanistic relationships between rare diseases on DisMech

Measurement code, benchmark harness and 150 adjudicated disease pairs, for a
Track 1 submission to Anthropic's AI for Science rare disease research grants.

All measurements are at DisMech commit
[`539b85e`](https://github.com/monarch-initiative/dismech/commit/539b85edecb88e502c2cb9a4a7a60258b2e3a14d),
1–2 August 2026.

**Short version.** A heterogeneous random walk over a disease–GO-term graph plus a
disease–gene layer separates known mechanistic pairs from adversarial negatives
at 0.699 AUC against 0.571 for the trivial baseline. Then the top 50 "false
positives" were adjudicated by hand and 47 of 50 turned out to be real
relationships, against 13 of 50 drawn uniformly from the same pool. **The
evaluation was measuring the contamination of its own negative set.** A second
pass over those verdicts showed that most of that head is one disease split
across Mondo entries rather than two distinct diseases sharing a mechanism, which
is what bounds the claim.

## Start here

| if you want | read |
|---|---|
| the argument, end to end | [`PROPOSAL.md`](PROPOSAL.md) |
| the measurements without the framing | [`STATE.md`](STATE.md) |
| the 150 verdicts as data | [`data/adjudication.csv`](data/adjudication.csv) and its [data dictionary](data/README.md) |
| the 150 verdicts with the reasoning | [`ADJUDICATION.md`](ADJUDICATION.md) |
| what kind of relationship each one is, and why it matters | [`CATEGORIES.md`](CATEGORIES.md) |
| the positive set and how it was built | [`GROUND_TRUTH.md`](GROUND_TRUTH.md) |
| what two rounds of external review changed, including what was withdrawn | [`CHANGES.md`](CHANGES.md) |

## Layout

```
harness/        bench.py, the positive set, and the DisMech YAML parser
experiments/    one script per experiment, each importing the harness
data/           the adjudicated pairs as a table
audit/          substrate integrity audit, scripts and outputs
```

## Reproducing the figures

Python 3.11+, `numpy`, `pyyaml`. From the repository root:

```bash
git clone https://github.com/monarch-initiative/dismech
cd dismech && git checkout 539b85edecb88e502c2cb9a4a7a60258b2e3a14d && cd ..

mkdir -p /tmp/dm
python3 harness/rebuild_dump.py 0 1730        # parse the YAML into JSON
cp harness/pos.py harness/bench.py /tmp/dm/
python3 harness/bench.py                      # substrate counts, set sizes

python3 experiments/exp_0a.py                 # gene-layer weight sweep, baseline panel
python3 experiments/exp_0b_L3.py              # layer diagnostics; direction-discordant layer
python3 experiments/exp_L2.py                 # co-citation layer
python3 experiments/exp_fp.py                 # top 50 under the walk
python3 experiments/exp_fp_count.py           # top 50 under the raw shared-GO count
python3 experiments/exp_baserate.py           # 50 drawn uniformly, for the base rate
python3 experiments/exp_t4.py                 # repaired pool: closure of the positive set excluded
python3 experiments/dump_samples.py           # the three samples with ranks
python3 experiments/make_adjudication_csv.py  # rebuild data/adjudication.csv and check the counts
```

`DISMECH_DIR` overrides the path to `dismech/kb/disorders`, `DM_DIR` the parsed
dump location, default `/tmp/dm`. The parser takes a slice of the disorder list
so it can be run in chunks: `python3 harness/rebuild_dump.py 0 600`.

## Headline numbers and where each one comes from

| number | source |
|---|---|
| 1,730 diseases, 10,500 GO annotations over 2,203 terms, 18,805 downstream edges | `harness/rebuild_dump.py` |
| 17 held-out positive pairs after strict name matching and gene exclusion | `harness/bench.py` |
| walk 0.699, raw shared-GO count 0.571, paired DeLong +0.129 [+0.039, +0.219], p = 0.0049 | `experiments/exp_0a.py` |
| weight sweep non-monotone: 0.699 at 0.9, collapsing to 0.626 where the term layer is removed | `experiments/exp_0a.py` |
| gene layer is the only candidate both independent of the term matrix and area-blind | `experiments/exp_0b_L3.py` |
| 47 of 50 at the head are real relationships, against 13 of 50 at base rate | `data/adjudication.csv` |
| of those 47, five are distinct diseases not already grouped: 2.50×, 95% CI [0.51, 12.29] | `CATEGORIES.md` |
| repaired pool: walk 0.703, count 0.574, DeLong +0.129 [+0.039, +0.218], p = 0.0048 | `experiments/exp_t4.py` |
| 81,907 of 87,052 reference/snippet pairs verify with zero mismatches | `audit/` |

## What this is not

**The negative set is not a benchmark.** Between a quarter and a half of it is
unlabelled positives, measured on a uniform subsample. It is published as a
partially labelled set with the contamination rate attached, not as a scoring
target.

**The adjudication was not blinded and had one adjudicator**, who also wrote the
positive set. Every precision figure here is an upper bound.

**The method result is thin.** n = 17 positives, every winning hyperparameter was
tuned on the same evaluation, and precision at the head does not separate the
walk from the trivial baseline. §10 of the proposal lists the rest.

## Licence

Code and data in this repository: MIT, see [`LICENSE`](LICENSE). DisMech itself is
a Monarch Initiative resource and is not redistributed here.
