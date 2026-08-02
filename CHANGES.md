# Response to the reviewer, point by point

Everything below was executed in the hours after your document arrived. Each item
says what was done, what came out, and where it landed in the proposal. Two of
your recommendations I did not follow, and both are flagged as such.

Every current figure is reproduced by `python3 bench.py` from the parsed DisMech
dump. The harness is new: see item 0c.

---

## §0a — finish the sweep to 1.0

**Done. Your prediction was wrong in the direction that helps.**

You said: if the value at 1.0 is around 0.71, the term layer contributes nothing
and the project is an elaborate route to a disease–gene graph obtainable from
Orphanet in an hour. Run to completion, against hard negatives:

| gene weight | 0.0 | 0.3 | 0.5 | 0.7 | 0.9 | 0.95 | **1.0** |
|---|---:|---:|---:|---:|---:|---:|---:|
| AUC | 0.628 | 0.658 | 0.672 | 0.687 | **0.699** | 0.700 | **0.626** |

**Not monotone. It peaks near 0.9 and collapses at 1.0**, where the term layer is
removed entirely. Term layer alone 0.628, gene layer alone 0.626, mixed 0.699.
Part of the collapse is coverage — diseases without a curated causative gene are
unreachable in a pure gene walk, so the term layer acts as a connectivity
backbone at a tenth of the weight. The integration is real. This is now the
central ablation in §5.5g and it exists because you asked for it.

Step-count sensitivity at weight 0.7: 0.636, 0.659, 0.672, 0.687, 0.695, 0.700
at 2, 3, 4, 6, 8, 12 steps.

## §0b — the two layer diagnostics

**Done, and they work as a predictor.** On 50,000 random pairs, no positives
touched:

| layer | redundancy ρ vs count | area-proxy AUC |
|---|---:|---:|
| raw shared-GO count | +1.000 | 0.546 |
| walk on the term layer | +0.445 | 0.584 |
| **walk on the gene layer** | **+0.125** | **0.477** |
| walk on the HPO layer | +0.110 | 0.762 |
| shared HPO count | +0.078 | 0.677 |

The gene layer is the only candidate that is both independent of the term matrix
and area-blind, and it is the only one that helped. HPO fails the second test at
0.762 and it is the layer that scored 0.461 on the hard set. The diagnostics
retrodict every outcome we already had, so they are written into §7 as a
pre-registered filter: no layer gets scored until it passes them.

Your reframing of my hypothesis is adopted verbatim in §1 and §5.5g. The eleven
flat operators are eleven functions of one incidence matrix, and the selection
criterion for a new layer is conditional independence from that matrix and from
Mondo area, not novelty of edge type.

## §0c — not requested: the harness was rebuilt

While reproducing §0a I found that the disease-name matching step in the original
pipeline was ad hoc and unrecorded. It is now an explicit alias table inside one
script, `bench.py`, which rebuilds the positive set, all three negative sets,
every scorer and the DeLong test with fixed seeds.

**Consequence: 22 of the 36 written pairs resolve rather than 25, and the
held-out positive set is 17 rather than 19.** All figures in this document are
the rebuilt ones. They move by roughly ±0.02 and change no ordering. The gain
over the baseline is larger on the clean harness: **+0.129, 95% CI [+0.039,
+0.219], p = 0.0049**, against 0.571 for the raw count and 0.699 for the walk.

---

## §1 — the layer ranking

**L1, STRING physical channels.** *Not built.* The STRING download is blocked by
the network allowlist of the environment these measurements run in. It is in the
proposal as the highest-value month-1 item, with your degree-cap and coverage
preconditions written in, and with its predicted diagnostics stated in advance:
low redundancy, area-proxy near 0.5. This is the one line of your document I
could not test and it remains the most likely source of further gain.

**L2, disease × PMID from DisMech's own evidence.** *Built, then abandoned on your
own precondition.* 26,051 distinct references; **24,993 cited by exactly one
disease**; 911 by two. Coverage on the benchmark: 64 of 600 hard negatives share
at least one reference, which clears the 5% bar you set, but **only 1 of 17
positives does.** The layer cannot move a positive-side metric. Abandoned before
scoring. Your sparsity worry was the operative one, not the leakage worry.

**L3, direction-discordant shared terms.** *Built and tested. Your reading A is
correct.* **Zero of 17 positives have a shared term with discordant direction**;
12 of 600 hard negatives do. Discordant count alone scores 0.490 against hard
negatives, and adding it to the walk costs 0.005 at the largest weight tried.
Direction-concordant count scores 0.662 against random and 0.497 against hard,
which is the signature of an area proxy. The 74% of annotations carrying a
direction modifier are curation detail, not a relation. Half an hour, clean
answer, thank you.

**L4 Reactome, L5 GOA co-annotation, L7 discussion items, L8 pathograph topology,
L9 OpenAlex.** Skipped as you advised. L7 is repositioned exactly as you suggested,
as a confounding flag on model-divergent evidence rather than a feature.

**L6 treatment → mechanism.** Taken as label, not feature, per your instruction to
choose one. It sits in the six-month label plan.

## §2 — how to weight layers without fitting them

**Adopted as written, into the six-month plan rather than the ten hours.** Masked
mechanism-node recovery is now the fit objective for layer weights, step count and
restart probability, with the 17 positives held out entirely and reported as a
clean holdout. Your two mitigations are in: mask at node level, exclude
gene-sharing donors, which the 1.19× two-hop figure shows survives.

The interim answer you specified is what the proposal reports now: the tuned
values are labelled as tuned, the parameters are frozen before the expanded
evaluation, and your judgement that a defensible 0.68 at zero parameters beats a
fragile 0.75 at seven is quoted in §7.

## §3 — the evaluation, and the thing you said was the real constraint

**This is where your document paid for itself, and the result is larger than
either of us expected.**

You wrote that adjudicating the top 50 false positives is the second-best
information-per-hour experiment in the document and costs two hours. It cost two
hours. I adjudicated the top 50 by score and 50 drawn uniformly from the same
600, against one question: do these two diseases share a mechanism specific
enough that an intervention aimed at it could be tested in both?

| sample | related | borderline | unrelated | precision | 95% Wilson |
|---|---:|---:|---:|---:|---|
| **top 50, heterogeneous walk** | **47** | 3 | 0 | **0.94** | [0.84, 0.98] |
| **top 50, raw shared-GO count** | **41** | 6 | 3 | **0.82** | [0.69, 0.90] |
| **50 at random** | **13** | 16 | 21 | **0.26** | [0.16, 0.40] |

Walk against base rate: **enrichment 3.62×, Fisher exact p = 5.2 × 10⁻¹³**. Count
against base rate: 3.15×, p = 1.3 × 10⁻⁸. Verdicts pair by pair, with the shared
mechanism named for each of the 150, are in `ADJUDICATION.md`; the second pass
classifying what kind of relationship each one is, which changes what these
figures license, is in `CATEGORIES.md` and in the addendum at the end of this
file. Row A read 46 / 3 / 1 in the version you saw; counting the itemised table
row by row gives 47 / 3 / 0.

Under the walk the head is urea cycle disorders paired with each other three
times, four congenital disorders of glycosylation from the dolichol pathway,
three neuronal ceroid lipofuscinoses, two peroxisome biogenesis pairs, COG-complex
against GARP-complex tethering defects, PNPLA2 against its own coactivator ABHD5,
PAX3 against the MITF it transactivates, HROB against both subunits of the
MCM8–MCM9 helicase it recruits.

**Third sample, not in your list, run to pre-empt the obvious objection.** A
reviewer can say the walk is rediscovering ontology co-membership. The raw
shared-GO count *is* pure ontology co-membership, so its head tests that directly.
**The two top-50 lists share only 19 of 50 pairs and cover 78 and 80 distinct
diseases, and both return more than four-fifths genuine relationships.**
*[Withdrawn in the addendum: I argued from this that the contamination finding
does not depend on the method. The common cause is the pool, not the scorer, and
you were right that this was the weak step. Sample B carries the claim alone.]*
The count's head is a
different list — seven cytochrome c oxidase assembly pairs, five oncogene-driven
lung cancers, KAT6A against the BRPF1 scaffold subunit of its own complex.

**And it caught a defect in the gate I had just written.** Walk against count is
**p = 0.121**, and counting borderline cases as related they are 50 and 47 of 50. **Precision at 50 does not separate the methods, and the trivial baseline
passes any threshold the walk passes at that depth.** My revised §7 condition 1
was therefore decoration. It is now split: condition 1 is a necessary floor and
explicitly labelled as one the baseline also clears; condition 2 requires both a
paired DeLong margin over the *repaired* pool and precision at rank 200, where
§5.5h shows the two methods have not yet converged.

**So the AUC column was measuring the contamination.** Between-method comparisons
survive, since every method faces the same pool. Absolute values are not error
rates and are no longer presented as such anywhere.

**A construction defect found by reading the output rather than by reasoning.**
Four pairs in the top 50 recombine diseases taken from the hand-written positive
list. Citrullinemia I with OTC deficiency was a positive; citrullinemia I with
CPS1 deficiency was admitted as a negative, because the exclusion rule removed
the exact positive pairs and nothing else. Alpha and beta thalassemia appear as a
top-ranked negative while being on the positive list. Fix is the transitive
closure. One line, and neither of us predicted it.

**Your P1, orphan-drug co-designation, is adopted as the first month-1 task**, for
the reason you gave and which I had not seen: it is the only source in the list
that produces *same-area* positives, and same-area membership currently predicts
being a negative. **Your P4, shared drug target, is dropped** because it collides
with L1. **Your P5 is used for temporal validation of substrate growth, not as a
positive source.** Your search result on the absence of a public labelled set is
quoted in §11 and in §10 as context for n = 17 rather than as an excuse for it.

## §4 — what the LLM is for

**Your cost model is correct and I re-derived it against published rates.** At
Batch API prices — Haiku 4.5 \$0.50/\$2.50, Claude Sonnet 5 \$1.50/\$7.50 from
1 September 2026, Claude Opus 5 \$2.50/\$12.50 per million input/output tokens —
scoring the whole benchmark is a rounding error and scoring all 1,495,585 corpus
pairs with Haiku is \$4,100. §12 is rebuilt as a line-item table at **\$41,300**,
split \$8,300 before the month-2 gate and \$33,000 after. *[The figure was
\$46,000 in the version you saw; the exhaustive sweep is now run twice rather
than three times. See the addendum.]*

Your ranking of the four formulations is adopted in that order: labels first,
substrate growth second, pairwise adjudication third, hypothesis generation
listed as decoration. Your argument about lossy compression from snippet to GO
term is the load-bearing sentence in §12 and it is yours.

**Your §4.3 was run in the permissive version, not the one you specified.** I
adjudicated with disease names visible, which is what was executable in the time.
The blinded protocol — mechanism node names and evidence snippets only, disease
names, genes and phenotypes redacted — is written into month 1 as the calibration
task, with the gap between blinded and open adjudication as a reported quantity.
The 0.94 above is therefore an upper bound and is labelled as one in three places.

## §5 — reformulation

**Accepted without change: no reformulation now.** Typed retrieval is deferred
past the label expansion for the reason you gave, that 4–6 elements per subgroup
is descriptive rather than inferential. Calibrated FDR is dropped for the reason
you gave, that it requires a null distribution §3 establishes is unobtainable.

## §6 — the ceiling, and what to claim

**Your comparison figures are in §11**, with the point you made about the
specificity column: methods producing a third to two-thirds false positives
against *random* negatives would not survive same-area ones. My untrained walk
reaches 0.93 against random negatives, which says nothing about the method and a
great deal about the evaluation that line of work uses.

**Here I diverge from you, and it is the one substantive disagreement.** You
wrote that the benchmark is the most valuable artefact of the project. After the
adjudication that is only half right: the negative set as constructed is a
quarter to a half unlabelled positives, so it is not a usable benchmark and
shipping it as one would propagate the defect. What is valuable is the
*demonstration* that ontology-proximity negatives fail this way, with the rate
measured, plus the adjudication protocol and the labelled positive set that
month 1 builds. §8 lists those three first and the ranked candidate set fourth.

---

## Summary of what changed in the proposal

| section | change |
|---|---|
| title, §1 | rewritten around the adjudication result; AUC demoted |
| §5 preamble | warning that §5.1–5.5f are the earlier pipeline and no absolute AUC is an error rate |
| §5.5f | the "nearly unsolved" conclusion left standing and labelled as the artefact it was |
| §5.5g | rebuilt on `bench.py`; full weight sweep; the 1.0 collapse; the two diagnostics; L2 and L3 negatives; STRING as untried |
| §5.5h | new: the adjudication, the construction defect, the limits of an unblinded protocol |
| §7 | months 1–2 reordered to fix the evaluation before the method; gate condition 1 replaced with precision at head under blinded adjudication; permutation null demoted from gate to diagnostic |
| §8 | deliverables reordered: labelled set, contamination-measured negative set, blinded protocol, then the ranking |
| §10 | limitations rewritten around the measured contamination and the unblinded adjudication |
| §11 | published comparators added with the specificity argument |
| §12 | line-item budget at \$41,300 against verified Batch rates, gated split |

---

# Addendum — your last read, and what it changed

Everything below was done after your second document arrived, in the hours before
submission. Your opening line was that I am overselling the adjudication, and not
because of the blinding. **You were right, and the measurement you asked for is
now in the document as the thing that bounds the claim.**

## T1 — the second column, and it lands close to your estimate

I classified every related pair in all three samples: **1** one clinical entity
split across Mondo entries by causative gene, **2** distinct diseases inside a
family nosology already names, **3** distinct diseases not already grouped. All
150 are listed in `CATEGORIES.md`, including the four boundary calls I expect a
reader to contest.

| sample | related | cat 1 | cat 2 | **cat 3** |
|---|---:|---:|---:|---:|
| top 50, walk | 47 | 18 | 24 | **5** |
| top 50, count | 41 | 21 | 18 | **2** |
| 50 at random | 13 | 4 | 7 | **2** |

You estimated ~13 same-disease, ~26 family, ~6–8 distinct for the walk. I get
18 / 24 / 5, and the five are the four you named — alkaptonuria with tyrosinemia
II, COG1-CDG with VPS53-PCH2E, 5α-reductase with AIS, CHRNG with CHRNA1 — with
the AIS pair counted twice because complete and partial AIS are separate entries.
The gap on category 1 is that I treat the six meiotic gametogenic-failure genes
as one clinical entity and you appear not to; it does not touch category 3.

**Strict: 5 of 50 against 2 of 50, ratio 2.50×, 95% Katz [0.51, 12.29],
p = 0.218. Permissive: 8 against 12, ratio 0.67× [0.30, 1.49].** Your 1.2–1.6×
estimate is inside the strict interval and the permissive reading is worse than
your estimate, not better: the head is *depleted* of category 3 relative to a
uniform draw, because ten of sixteen borderline pairs in the random sample are
distant pairs sharing a broad process, which is the category the head cannot
reach. Both readings are reported in §5.5h, §6b, §7 and §10. §1 leads with the
strict one and states in the same paragraph that it does not exclude 1.

**What this changed in the document.** §1 has a new second paragraph saying the
head is mostly not the product. §6b — which is where you correctly located the
promise — now says the described object is a target and not a current capability,
before the section makes any claim. §7's condition 1 is explicitly labelled as a
floor on *finding real biology* rather than a test of the deliverable, with the
category-3 rate under a second reader added as the discriminating measurement.
§10 carries it as the weakest point in the document. The transferable claim in §8
is narrowed to the one you say survives: **hard negatives built by ontological
co-membership admit subtype pairs at high rate and need an explicit depth-aware
exclusion.**

## A count error found while doing it, in the direction that flatters

Sample A's summary line read 46 / 3 / 1. Counting its own itemised table row by
row gives **47 / 3 / 0**. Precision goes 0.92 → **0.94**, enrichment 3.54 →
**3.62× [2.25, 5.80]**, and walk against count p = 0.234 → **0.121**, still not a
separation. Stated in §5.5h rather than applied silently, because a correction
that moves the headline up is the kind a reviewer should see me making.

This shifts your T3 interval slightly: with 50 of 50 permissive against 29 of 50,
the enrichment is **1.72× [1.36, 2.18]** rather than the [1.33, 2.15] you
computed off the old row. **It still includes 1.5, so your point stands intact
and is now in §7 condition 1 in those words: on the permissive boundary the data
in hand would fail this condition.**

## T2 — the three textual defects

All three were real. **§7 2(b)** cited a rank-200 result that §5.5h does not
contain; it is now stated as the hypothesis the gate tests, with the explicit
consequence that if the methods do not separate at 200 the condition is removed
rather than failed. **The gate/budget circularity** is fixed by moving item B2
out of months 1–2 into months 3–4 and judging the gate on the orphan-drug
positives plus the B3 pilot, which also makes the phase deliverable by one
person; the §6 curation-batch test moves with it, for the reason you gave.
**"HPO is area-blind on neither count"** is replaced by the correct sentence.

## T4 — the transitive-closure repair, run

Excluding every pair with both endpoints among the 44 diseases in the matched
positive set removes **three pairs of 600**, two of them in the adjudicated top
50. Your expected effect size was right and the direction was the favourable one:
**walk 0.699 → 0.703, count 0.571 → 0.574, paired DeLong +0.129 [+0.039, +0.218],
p = 0.0048.** The DeLong did not move. The two vacated slots fill with
Cori-Forbes/Pompe and Fanconi-Bickel/GSD IV, both category-1, which is T1 arriving
again from a different direction. `exp_t4.py`. Note also that the earlier claim
of "four pairs" recombining positives was itself a miscount: two have only one
endpoint on the positive list. Corrected in `ADJUDICATION.md`.

## The disagreement you resolved

You accept that a contaminated negative set is not shippable as a benchmark and
reject my conclusion that it is therefore not the contribution. **You are right
and §8 point 2 is rewritten as an object rather than a demonstration**: 600 hard
candidate pairs, 150 adjudicated with the shared mechanism named and now
three-way classified, contamination rate measured on a uniform subsample. It is
the most expensive thing in the document and it was listed as though it were a
lesson learned. Under your opening objection it is worth proportionally more, not
less, which is the argument I had backwards.

## Budget

Item D cut from three exhaustive passes to **two** — one after label expansion,
one after the parameter freeze — \$16,400 → \$10,900. **Total \$46,000 →
\$41,300**, pre-gate \$8,300 unchanged, post-gate \$37,700 → \$33,000. I kept two
rather than dropping to one full pass plus two head passes because the second
full pass is what makes the effect of label expansion visible over the whole
corpus rather than over the head, which is the failure mode §5.5h is about. The
sentence you flagged as out of register — that a third pass costs less than
arguing about whether to sample — is gone, and the paragraph now says plainly
that it was priced by convenience.

## What I did not do, on your advice

**Ranks 150–200 not adjudicated.** You were right that it was my first choice and
the wrong one; reformulating 2(b) as a hypothesis costs two minutes and gets the
same protection. **No second random sample** — the Wilson interval already
accounts for sampling. **No partial blinding tonight** — n too small to interpret
and the wrong control for the claim it would be attached to, which is your
distinction and it is now stated in §5.5h in one sentence.

**Not fixed: the document is still archaeological.** You are right that §5.5f
standing at thirty lines labelled as a wrong turn, inside the main reading path,
costs a reviewer's attention at the point where it is most expensive. Restructuring
at this hour is a worse risk than the flaw. §1 now carries the paragraph you said
would pay most per line.
