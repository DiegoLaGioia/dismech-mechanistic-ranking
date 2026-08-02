# State of play — everything measured, nothing argued

Self-contained. Written to be pasted to someone who has never seen this project. All measurements at DisMech commit `539b85edecb88e502c2cb9a4a7a60258b2e3a14d`, 1–2 August 2026.

---

## 1. The objective

Rare diseases are individually too small to study and collectively enormous. A therapy can sometimes be tested across several diseases at once if they share a mechanism — a basket trial — but the obstacle is producing a defensible argument that disease X belongs in a group with diseases Y and Z. For a condition with forty diagnosed patients, that argument is the difference between being un-studiable and being eligible for something.

**The objective is to produce, for a given rare disease, a ranked and evidence-backed shortlist of other rare diseases with which it plausibly shares a mechanism.**

## 2. The substrate

DisMech (Monarch Initiative), a curated knowledge base roughly five months old. 1,730 rare diseases, each with:

- a pathophysiology graph: named mechanism nodes, GO terms attached with a direction modifier (INCREASED / DECREASED / ABNORMAL), directed `downstream` edges with a `causal_link_type`
- 10,500 GO annotations over 2,203 distinct terms; 74% carry a direction modifier
- 18,805 downstream edges, of which 4,631 join two GO-annotated mechanism nodes; median 2 usable mechanism edges per disease; 26.3% of nodes carry no GO term
- causative genes, HPO phenotype terms, Mondo identifier and parent classes
- per-claim literature evidence: PubMed identifier plus verbatim snippet
- treatments linked to specific mechanism nodes with an effect type
- 823 curator discussion items across 365 diseases, 150 flagging animal-model divergence

Substrate integrity, measured: 81,907 of 87,052 reference/snippet pairs verify against cached source text with zero mismatches; 5,145 are never checked, of which 5,047 are DOI references skipped by configuration. This reproduces Monarch's own open issues #7514 and #7450 exactly.

Public resources available: GO graph, Mondo, HPO, GOA, PubMed/OpenAlex, STRING, Reactome.

## 3. The evaluation

**Positives:** 17 held-out pairs of distinct rare diseases with different causative genes, written from domain knowledge before consulting term overlap, excluding any pair sharing a disease with the five used to diagnose an earlier defect. Examples: Tay-Sachs/Sandhoff, Krabbe/metachromatic leukodystrophy, Xeroderma pigmentosum/Cockayne, Ataxia-telangiectasia/Nijmegen breakage. 36 pairs were written; 10 are dropped because the two diseases share a causative gene in DisMech (Marfan and Loeys-Dietz share four), 4 because one member is absent from DisMech, and 5 more because they involve a disease used in the earlier diagnostic step. Rebuilt in `bench.py` with an explicit alias table; an earlier ad-hoc matching step gave 19.

**Three negative sets, 600 each:**

| set | construction |
|---|---|
| random | any two diseases, no shared gene, no name containment |
| annotation-matched | as above, plus GO-term counts matched |
| **hard** | both diseases within one Mondo parent class or one DisMech category, no shared gene, GO-term counts within 4 |

**The hard set is the real task.** Two randomly drawn rare diseases share no organ, no vocabulary and no biology, so separating them from a genuine pair is a low bar.

## 4. Every method tried, and how it scores

Rows marked ▲ are from the rebuilt `bench.py` harness (n = 17). Unmarked rows are from the earlier pipeline (n = 19) and are retained for the ordering only; they differ by roughly ±0.02.

| method | vs random | vs hard |
|---|---:|---:|
| ▲ **heterogeneous walk: disease–term 0.1 + disease–gene 0.9, 6 steps, restart 0.15** | 0.932 | **0.699** |
| ▲ heterogeneous walk, weights 0.3 / 0.7 | 0.945 | 0.687 |
| ▲ walk on the disease–term graph alone | 0.909 | 0.628 |
| ▲ walk on the disease–gene graph alone | 0.634 | 0.626 |
| ▲ walk on the HPO graph alone | 0.949 | 0.621 |
| ▲ sum of information content over shared terms | 0.800 | 0.581 |
| ▲ **raw count of shared GO terms (baseline)** | **0.795** | **0.571** |
| ▲ Jaccard of GO term sets | 0.792 | 0.517 |
| ▲ direction-discordant shared terms | 0.497 | 0.490 |
| reciprocal rank fusion of count, HPO and SVD | 0.916 | 0.618 |
| truncated SVD of TF-IDF disease×term, k=32, cosine | 0.907 | 0.614 |
| cosine of TF-IDF vectors, unreduced | 0.796 | 0.606 |
| area-conditioned information content | — | 0.609 |
| ontology-proxy similarity (IDF token overlap, polarity guard) | 0.807 | 0.593 |
| pointwise mutual information, best-match sum | 0.791 | 0.589 |
| SimRank on the bipartite graph | — | 0.567 |
| NMF, 24 components | 0.815 | 0.547 |
| hard module co-membership, 40 modules | — | 0.508 |
| SVD of joint GO+HPO matrix | 0.845 | 0.461 |

Paired DeLong against the raw count on the hard set: **heterogeneous walk +0.129, 95% CI [+0.039, +0.219], p = 0.0049**; walk on terms alone +0.057, p = 0.175; walk on genes alone +0.055, p = 0.531; information content +0.010, p = 0.490.

**The gene-layer weight sweep is not monotone, and this is the decisive ablation.** AUC against hard negatives at weights 0.0 / 0.3 / 0.5 / 0.7 / 0.9 / 0.95 / 1.00: 0.628, 0.658, 0.672, 0.687, **0.699**, 0.700, **0.626**. It collapses at 1.00 where the term layer is removed. Neither layer alone exceeds 0.63. An earlier report stopped the sweep at 0.7 and called it monotone; run to completion it shows the two layers are genuinely complementary rather than the gene layer carrying the method alone.

Step count at weight 0.7: 0.636, 0.659, 0.672, 0.687, 0.695, 0.700 at 2, 3, 4, 6, 8, 12 steps.

**Layer screening diagnostics, on 50,000 random pairs, no positives touched.** Spearman correlation with the raw shared-term count, and AUC at separating same-area from different-area pairs:

| layer | redundancy ρ | area-proxy AUC |
|---|---:|---:|
| raw shared-GO count | +1.000 | 0.546 |
| walk on the term layer | +0.445 | 0.584 |
| **walk on the gene layer** | **+0.125** | **0.477** |
| walk on the HPO layer | +0.110 | 0.762 |
| shared HPO count | +0.078 | 0.677 |

The gene layer is the only candidate that is both independent of the term matrix and area-blind, and it is the only one that helped. These two numbers predict the outcome in advance and cost nothing in labels.

**Layers tested and abandoned.** Direction-discordant shared terms: **0 of 17 positives have one**, 12 of 600 hard negatives do, and adding the feature costs 0.005. Disease-by-reference co-citation from DisMech's own evidence: 24,993 of 26,051 references are cited by exactly one disease and **only 1 of 17 positives shares a reference with its partner**. Area-conditioned information content: 0.609 against 0.612, because only 9 positives have a shared Mondo area at all. **Not tested: STRING physical interactions**, predicted to be the best remaining layer on the diagnostics above; the download was unreachable from the environment.

## 4b. The measurement that invalidates the column above

The 50 highest-scoring hard negatives and 50 drawn uniformly from the same pool, adjudicated against one question: do these two diseases share a mechanism specific enough that an intervention aimed at it could be tested in both?

| sample | related | borderline | unrelated | precision | 95% Wilson |
|---|---:|---:|---:|---:|---|
| **top 50, heterogeneous walk** | **47** | 3 | 0 | **0.94** | [0.84, 0.98] |
| **top 50, raw shared-GO count** | **41** | 6 | 3 | **0.82** | [0.69, 0.90] |
| **50 at random** | **13** | 16 | 21 | **0.26** | [0.16, 0.40] |

Walk against base rate: enrichment **3.62×** [2.25, 5.80], Fisher **p = 5.2 × 10⁻¹³**. Count against base rate: 3.15×, p = 1.3 × 10⁻⁸. **Walk against count: p = 0.121.** Counting borderline as related: 50, 47 and 29 of 50, and the walk's enrichment falls to **1.72× [1.36, 2.18]**.

**Every related pair was then classified a second time** (`CATEGORIES.md`): 1 = one disease split across Mondo entries by gene, 2 = distinct diseases in a family nosology already names, 3 = distinct diseases not already grouped. Walk 18 / 24 / **5**, count 21 / 18 / **2**, random 4 / 7 / **2**. **On category 3, which is the deliverable, the head is at 2.50× [0.51, 12.29], p = 0.218 — not established — and under the permissive boundary it inverts to 0.67×.**

Under the walk the head is urea cycle disorders paired with each other three times, four CDG from the dolichol pathway, three neuronal ceroid lipofuscinoses, COG against GARP tethering complexes, PNPLA2 with its own coactivator ABHD5, PAX3 with the MITF it transactivates. Under the count it is a different list: seven cytochrome c oxidase assembly pairs, five oncogene-driven lung cancers, KAT6A with the BRPF1 scaffold subunit of its own complex. Full verdicts in `ADJUDICATION.md`.

**Consequence one: a quarter to a half of the negative pool is unlabelled positives**, established by sample B alone, which is a uniform draw and the correct design for the question. Every AUC in §4 therefore measures contamination as much as method; between-method comparisons survive because all methods face the same pool, absolute values are not error rates. *An earlier version of this file argued the point from the near disjointness of the two top-50 lists — 19 shared of 50, 78 and 80 distinct diseases. That inference is withdrawn: the common cause is the pool, not the scorer, since any rule applied to a set of Mondo siblings returns Mondo siblings.*

**Consequence two: precision at the head does not separate the methods.** 0.94 against 0.82 is p = 0.121, and the trivial baseline clears any threshold the walk clears at this depth. The head is where both methods are easy; their difference lives in the rest of the ordering, which precision at 50 cannot see and AUC over a *repaired* pool can. Any gate written on precision-at-50 alone is decoration.

**A specific construction defect, found by reading the output, and repaired.** Citrullinemia I with CPS1 deficiency was admitted as a negative while citrullinemia I with OTC deficiency was a positive, because the exclusion rule removed exact pairs and not the closure over the positive set; alpha and beta thalassemia appeared as a top-ranked negative despite being on the positive list. Excluding every pair with both endpoints among the 44 diseases in the matched positive set removes three pairs of 600, two of them in the adjudicated top 50. **Rebuilt on the repaired pool: walk 0.703, count 0.574, paired DeLong +0.129 [+0.039, +0.218], p = 0.0048** against 0.699, 0.571, +0.129 [+0.039, +0.219], p = 0.0049 before. The two vacated slots are filled by Cori-Forbes with Pompe and Fanconi-Bickel with GSD IV, both category-1 pairs. `exp_t4.py`.

**What the adjudication does not license.** It was not blinded — disease names were visible, so recognition contributed and 0.94 is an upper bound — and it was done by one person. The distinction that matters: blinding is the right control for the *precision* claim and the wrong one for the *contamination* claim, where the most informed judge is what the measurement wants.

## 5. What the pattern means

**The ranking of methods inverts between the two evaluation sets.** The best method against random negatives is fourth against hard ones. Anything selected on the easy set is selected on the wrong criterion, and one earlier result in this project was.

**Eleven variations on comparing two term vectors bought nothing. Adding one relation type bought 0.105.** Counts, weighted counts, Jaccard, PMI, latent factors, ontology-aware similarity, module membership, SimRank — all cluster between 0.50 and 0.68 on the hard set. The single change that moved the number was giving the walk a second edge type to traverse.

**The gene layer helps despite shared genes being excluded by construction.** The walk is multi-step: two diseases become close when their genes are used by overlapping sets of *other* diseases, a path of length four or more. That is structural proximity, not shared vocabulary.

**Information content helps only where it should.** +0.010 against random negatives, which is nothing; +0.030 against hard ones, small but significant. An earlier conclusion that IC is useless on this substrate came from the wrong evaluation.

**Phenotype overlap is anti-informative on hard negatives**, 0.461, below chance. HPO similarity is a proxy for same clinical area, which the hard set controls for.

**Area conditioning, the most theoretically targeted fix, failed for a structural reason.** Weighting shared terms by rarity within the pair's shared Mondo area scores 0.609 against 0.612 for the count. Only 9 of 19 positives have a shared Mondo area of at least twenty diseases, against 447 of 600 hard negatives: the positives are largely cross-area pairs, so the correction has nothing to act on for half of them.

## 6. Two other measurements

**Noise floor.** Against a degree-preserving permutation null, separation is clear through rank 1000 (ratio 1.50) and unquantified beyond, on two permutations.

**Transfer radius.** Hiding a disease's annotations and rebuilding them from gene-sharing neighbours: recall lift 2.63× [2.34, 3.02] at one gene-hop, 1.27× [1.20, 1.35] at two, 0.95× [0.91, 0.99] at three, against random sets matched on total annotation budget. Removing gene-sharing neighbours entirely from the two-hop set still gives 1.19× [1.12, 1.27]. Mechanism knowledge is short-ranged.

## 7. Known defects in the evaluation

**Hard negatives are 26% to 58% unlabelled positives.** Measured in §4b, no longer a caveat. Every hard-set AUC is a lower bound by a large and now partly known amount.

**The head is mostly subtype pairs, and the enrichment on the category that matters is not established.** 18 of the walk's 47 related pairs are one disease split by gene and 24 are members of an already-named family. Category 3 runs 5 of 50 against a base rate of 2 of 50: 2.50× with an interval from 0.51 to 12.29, inverting to 0.67× under the permissive boundary. Precision at the head answers the adjudication question, which is broader than the product.

**The contamination result is narrower than "ontology-proximate negatives are contaminated".** The hardness criterion is co-membership of a Mondo parent class and Mondo siblings are frequently subtypes, so the experiment partly measures its own construction. The defensible claim is that hard negatives built by ontological co-membership need an explicit depth-aware exclusion.

**Same-area membership is anti-correlated with being a positive in these sets.** Positives are largely cross-area; hard negatives are same-area by construction. This inflates any method sensitive to area and is why area conditioning failed and HPO scored below chance. The only label source that fixes it is one producing *same-area* positives, which is what orphan-drug co-designations give.

**n = 17.** The smallest paired AUC difference detectable at 80% power is about 0.15. For reference, the standard gold standards in this literature are 40 pairs (Suthram et al. 2010) and 70 pairs; the 1,100-pair benchmark used by recent graph-neural-network work is assembled partly from UK Biobank multimorbidity among *common* diseases and its negatives are randomly sampled. There is no public labelled set of mechanistically related rare disease pairs.

**Every winning hyperparameter was tuned on this evaluation set**: the walk's layer weight, step count and restart probability; the SVD dimensionality; the similarity threshold in the ontology proxy.

## 8. Errors made and caught during this work, recorded because they shape what to trust

- A gene-exclusion filter compared raw strings and missed `"CTNNB1 beta-catenin defect"` against `"CTNNB1"`, leaking 694 allelic pairs.
- A token stoplist contained `positive` and `negative`, so opposite-regulation GO terms scored as identical.
- A first rank-fusion result of 0.971 was an artefact: 549 of 600 negatives have a shared-term count of zero, and ties were broken by array position with positives placed first. Correct value 0.837.
- An AUC improvement was reported as 0.658 → 0.807 across different positive and negative sets; measured like for like it is 0.709 → 0.807.
- Marginal confidence-interval overlap was used as a test of a paired difference; DeLong gives p = 0.062 where the overlap reasoning implied much more uncertainty.
