# Mechanistic relationships between rare diseases on DisMech

> **Evaluation caveat.** The 150 adjudication rows contain 126 unique
> unordered disease pairs because the three samples overlap. One adjudicator,
> who also built the positive set, reviewed them with disease names visible.
> The ranker is a historical system under falsification, not a validated
> benchmark or deployable disease-pair recommender.

Code and data behind a Track 1 application to Anthropic's AI for Science rare
disease research grants. All measurements are at DisMech commit
[`539b85e`](https://github.com/monarch-initiative/dismech/commit/539b85edecb88e502c2cb9a4a7a60258b2e3a14d).

A heterogeneous random walk over a disease–GO-term graph plus a disease–gene
layer reaches 0.699 AUC against adversarial negatives, where the trivial
baseline of counting shared GO terms reaches 0.571. Adjudicating the 50
top-ranked negatives by hand returned 47 real mechanistic relationships, against
13 of 50 drawn uniformly from the same pool: the evaluation was measuring the
contamination of its own negative set. Classifying those verdicts a second time
showed that most of the head is one disease split across Mondo entries rather
than two distinct diseases sharing a mechanism, which is what bounds the result.

## Contents

- `PROPOSAL.md` — the full argument, with every figure cross-referenced to the script that produces it
- `data/adjudication.csv` — 150 adjudicated pairs, one per row ([columns](data/README.md))
- `ADJUDICATION.md` — the same verdicts with the reasoning
- `CATEGORIES.md` — what kind of relationship each one is, and why it changes the claim
- `GROUND_TRUTH.md` — the positive set and how it was built
- `harness/` — `bench.py`, the positive set, the DisMech YAML parser
- `experiments/` — one script per experiment
- `audit/` — substrate integrity audit, scripts and outputs

## Reproducing

Python 3.11+, `numpy`, `pyyaml`. From the repository root:

```bash
git clone https://github.com/monarch-initiative/dismech
cd dismech && git checkout 539b85edecb88e502c2cb9a4a7a60258b2e3a14d && cd ..

mkdir -p /tmp/dm
python3 harness/rebuild_dump.py 0 1730        # parse the YAML into JSON
python3 harness/rebuild_dump.py merge         # join the slices for bench.py
python3 experiments/extract_refs.py 0 1730    # references per disease
cp harness/pos.py harness/bench.py /tmp/dm/
python3 harness/bench.py                      # substrate counts, set sizes

python3 experiments/exp_0a.py                 # weight sweep and baseline panel
python3 experiments/exp_0b_L3.py              # layer diagnostics
python3 experiments/exp_L2.py                 # co-citation layer
python3 experiments/exp_fp.py                 # top 50 under the walk
python3 experiments/exp_fp_count.py           # top 50 under the shared-GO count
python3 experiments/exp_baserate.py           # 50 drawn uniformly
python3 experiments/exp_t4.py                 # pool with the positive-set closure excluded
python3 experiments/dump_samples.py           # the three adjudicated samples
python3 experiments/make_adjudication_csv.py  # rebuild the CSV and check the counts
```

`DISMECH_DIR` overrides the path to `dismech/kb/disorders`, `DM_DIR` the parsed
dump location. The parser takes a slice, so it can run in chunks
(`0 600`, `600 1200`, `1200 1730`) before `merge`; `extract_refs.py` needs the
whole range in one run.

## Where each figure comes from

| | |
|---|---|
| 1,730 diseases, 10,500 GO annotations over 2,203 terms, 18,805 downstream edges | `harness/rebuild_dump.py` |
| 17 held-out positive pairs after name matching and gene exclusion | `harness/bench.py` |
| walk 0.699, count 0.571, paired DeLong +0.129 [+0.039, +0.219], p = 0.0049 | `experiments/exp_0a.py` |
| weight sweep non-monotone, 0.699 at 0.9, 0.626 with the term layer removed | `experiments/exp_0a.py` |
| gene layer the only candidate both independent of the term matrix and area-blind | `experiments/exp_0b_L3.py` |
| 47 of 50 at the head are real, against 13 of 50 at base rate | `data/adjudication.csv` |
| five of those 47 are distinct diseases not already grouped: 2.50×, CI [0.51, 12.29] | `CATEGORIES.md` |
| repaired pool: walk 0.703, count 0.574, DeLong +0.129, p = 0.0048 | `experiments/exp_t4.py` |
| 81,907 of 87,052 reference/snippet pairs verify with zero mismatches | `audit/` |

## Limits

The negative set is not a benchmark: a quarter to a half of it is unlabelled
positives, measured on a uniform subsample, and it is published as a partially
labelled set with that rate attached rather than as a scoring target.

The adjudication was not blinded and had one adjudicator, who also wrote the
positive set, so every precision figure is an upper bound. n = 17 positives,
every winning hyperparameter was tuned on the same evaluation, and precision at
the head does not separate the walk from the baseline. §10 of the proposal has
the rest.

Original code and analysis are MIT-licensed. Selected DisMech-derived audit
rows, including `audit/snippet_shape_hits.csv`, redistribute upstream content
under DisMech's CC BY 4.0 content license; see `THIRD_PARTY_NOTICES.md`.
