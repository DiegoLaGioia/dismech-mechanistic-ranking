# Adjudication of 150 hard negatives

> **Scope and dependence warning.** These 150 rows represent 126 unique
> unordered disease pairs because samples A, B, and C overlap. A single
> adjudicator reviewed them with disease names visible and also authored the
> positive set. Reported precision is therefore exploratory and optimistic;
> this is an audit of a historical ranker, not a validated benchmark.

Three samples of 50, drawn from the same 600-pair hard negative set, adjudicated
against the same question: **do these two diseases share a mechanism specific
enough that an intervention aimed at it could plausibly be tested in both?**

- **Sample A**: the 50 highest-scoring pairs under the heterogeneous walk.
- **Sample B**: 50 pairs drawn uniformly at random from the same 600 (seed 4242).
- **Sample C**: the 50 highest-scoring pairs under the **raw shared-GO count**,
  the trivial baseline, ties broken alphabetically rather than by the walk.

Verdicts are `YES` (a named shared mechanism, at the level of a complex, a
pathway step, or a shared regulator), `BORDERLINE` (related at the level of an
organ system or a broad process class, not at a level a trial could target), and
`NO`. Adjudicated with the disease names visible, which is the permissive
setting and inflates all three columns equally.

Regenerate the inputs with `exp_fp.py`, `exp_baserate.py` and `exp_fp_count.py`.

---

## Result

**A second pass over these same 150 verdicts, classifying what kind of
relationship each one is, is in `CATEGORIES.md` and materially changes what the
precision figures below can be used to claim. Read it with this file.**

| | YES | BORDERLINE | NO | precision (YES) | 95% Wilson |
|---|---:|---:|---:|---:|---|
| **A — top 50, heterogeneous walk** | **47** | 3 | 0 | **0.94** | [0.84, 0.98] |
| **C — top 50, raw shared-GO count** | **41** | 6 | 3 | **0.82** | [0.69, 0.90] |
| **B — 50 at random** | **13** | 16 | 21 | **0.26** | [0.16, 0.40] |

Walk against base rate: enrichment **3.62×** [2.25, 5.80], Fisher exact
**p = 5.2 × 10⁻¹³**. Count against base rate: **3.15×** [1.94, 5.12], Fisher exact
**p = 1.3 × 10⁻⁸**. **Walk against count: p = 0.121, not distinguishable.**
Counting BORDERLINE as related: A 50/50, C 47/50, B 29/50, and the walk against
the base rate becomes **1.72× [1.36, 2.18]**.

*Row A previously read 46 / 3 / 1, which did not reconcile with the itemised
table below it. Counting the verdict column row by row gives 47 / 3 / 0. The
itemisation is the record and the summary line was wrong.*

**Two findings, and the second is uncomfortable.**

**The contamination is real, and sample B alone establishes it.** A uniform draw
from the pool returns 13 of 50 related and 29 of 50 related-or-borderline, so
roughly a quarter to a half of this negative set consists of unlabelled
positives. *An earlier version of this file argued instead that the near
disjointness of samples A and C — 19 shared pairs of 50, 78 and 80 distinct
diseases — showed the contamination to be method-independent. That inference does
not hold: the common cause is not the scorer but the pool. Any scoring rule
applied to a set of Mondo siblings pulls up Mondo siblings, and two disjoint
lists mean only that they pulled up different ones. The claim is withdrawn and
sample C is retained as a deflationary control, which is what it actually is.*

**Precision at the top 50 does not separate the methods, and saturates.** 0.94
against 0.82 at n = 50 is p = 0.121. The trivial baseline passes any gate the
walk passes at this depth. The head of the ranking is where both methods are
easy; the difference between them lives in the rest of the ordering, which is
exactly what AUC over a *repaired* pool would measure and what precision at 50
cannot. A gate written on precision-at-50 alone is a gate the baseline clears,
which was the defect in an earlier draft of §7 and is now fixed there.

---

## Sample A — top 50 by the heterogeneous walk

| # | pair | shared mechanism | verdict |
|---:|---|---|:--:|
| 1 | SYCE1- / SYCP3-related gametogenic failure | synaptonemal complex | YES |
| 2 | COG1- / COG7-CDG | COG tethering complex, Golgi | YES |
| 3 | CPS1 deficiency / citrullinemia I | urea cycle | YES |
| 4 | epidermolysis bullosa simplex / junctional EB | dermo-epidermal adhesion complex | YES |
| 5 | LIAS / LIPT2 deficiency | lipoic acid synthesis | YES |
| 6 | UGGT1-CDG / UGP2-DEE83 | ER glycoprotein quality control, weakly | BORDERLINE |
| 7 | alkaptonuria / tyrosinemia II | tyrosine catabolism | YES |
| 8 | arginase deficiency / citrullinemia I | urea cycle | YES |
| 9 | EEFSEC / SEPSECS deficiency | selenocysteine incorporation | YES |
| 10 | RCDP type 1 / Zellweger spectrum | peroxisome biogenesis, PEX | YES |
| 11 | d-TGA / double outlet right ventricle | outflow tract septation | YES |
| 12 | arginase / NAGS deficiency | urea cycle | YES |
| 13 | AD / AR dopa-responsive dystonia | dopamine biosynthesis | YES |
| 14 | SECISBP2 / SEPSECS deficiency | selenoprotein synthesis | YES |
| 15 | ALG1- / ALG12-CDG | dolichol-linked N-glycan assembly | YES |
| 16 | alpha / beta thalassemia | globin chain imbalance | YES |
| 17 | NCL1 / NCL3 | neuronal ceroid lipofuscinosis, lysosomal | YES |
| 18 | RCDP type 1 / RCDP plasmalogen-synthesis defect | plasmalogen synthesis | YES |
| 19 | NCL2 / NCL3 | as 17 | YES |
| 20 | HROB / MCM9 gametogenic failure | HROB recruits the MCM8–MCM9 helicase | YES |
| 21 | NCL1 / NCL2 | as 17 | YES |
| 22 | familial chylomicronemia / familial hypercholesterolemia | lipoprotein metabolism, different arms | BORDERLINE |
| 23 | STAG3 / SYCP3 gametogenic failure | meiotic cohesin and synaptonemal complex | YES |
| 24 | COG1-CDG / VPS53 PCH2E | CATCHR-family Golgi tethering | YES |
| 25 | NCL1 / Northern epilepsy (CLN8) | as 17 | YES |
| 26 | PTCH1 / SUFU nevoid BCC | hedgehog signalling | YES |
| 27 | PNPLA2 / ABHD5 triglyceride deposit disease | ABHD5 is the PNPLA2 coactivator | YES |
| 28 | ALG1- / DOLK-CDG | dolichol pathway | YES |
| 29 | ALG1- / ALG9-CDG | as 15 | YES |
| 30 | VPS51 / VPS53 pontocerebellar hypoplasia | GARP complex | YES |
| 31 | delayed sleep phase syndrome / jet lag | circadian entrainment | YES |
| 32 | 5α-reductase 2 deficiency / complete AIS | androgen signalling axis | YES |
| 33 | 5α-reductase 2 deficiency / partial AIS | as 32 | YES |
| 34 | TUBB2A/2B / TUBB3 tubulinopathy | tubulin, neuronal migration | YES |
| 35 | KATNB1 / NDE1 cortical malformation | mitotic spindle, neuronal migration | YES |
| 36 | RARB / STRA6 syndromic microphthalmia | retinoic acid signalling | YES |
| 37 | LIAS / LIPT1 deficiency | protein lipoylation | YES |
| 38 | HROB / MCM8 gametogenic failure | as 20 | YES |
| 39 | EDN3/EDNRB Waardenburg-Shah / SOX10 neurocristopathy | SOX10 regulates EDNRB, neural crest | YES |
| 40 | Hurler / Sly syndrome | GAG catabolism, MPS | YES |
| 41 | ALG12- / ALG9-CDG | as 15 | YES |
| 42 | Maroteaux-Lamy / Sly syndrome | GAG catabolism, MPS | YES |
| 43 | acoustic neuroma / schwannomatosis | merlin axis, schwannoma predisposition | YES |
| 44 | GNAS / GPR101 pituitary adenoma | cAMP/PKA | YES |
| 45 | AGAT deficiency / creatine transporter deficiency | cerebral creatine deficiency | YES |
| 46 | CHRNG multiple pterygium / CHRNA1 fetal akinesia | acetylcholine receptor subunits | YES |
| 47 | GSD I / hereditary fructose intolerance | hepatic glucose output block, different steps | BORDERLINE |
| 48 | HROB / STAG3 gametogenic failure | meiotic recombination | YES |
| 49 | MITF Waardenburg-Tietz / PAX3 Waardenburg | PAX3 transactivates MITF | YES |
| 50 | TUBA1A / TUBB3 tubulinopathy | as 34 | YES |

No pair in the top 50 was judged unrelated. The three borderline verdicts are #6,
#22 and #47; under a strict reading #6 (UGGT1/UGP2, "weakly") and #22
(chylomicronemia/hypercholesterolemia, "different arms") are negatives, giving
47 / 1 / 2, and precision is 0.94 either way.

## Sample B — 50 drawn at random

`YES` (13), with their rank in the 600 under the same score:

| rank | pair | shared mechanism |
|---:|---|---|
| 5 | LIAS / LIPT2 deficiency | lipoic acid synthesis |
| 50 | TUBA1A / TUBB3 tubulinopathy | tubulin |
| 66 | Cornelia de Lange / Mullegama-Klein-Martinez | cohesinopathy |
| 149 | fucosidosis / mucolipidosis III | lysosomal enzyme targeting |
| 150 | ARCI / Netherton syndrome | cornified envelope, barrier |
| 153 | OI type III / OI type XVII | type I collagen matrix |
| 162 | Aicardi-Goutières / PRAAS | type I interferonopathy |
| 171 | LCHAD / SCAD deficiency | fatty acid β-oxidation |
| 182 | BRAF V600E / KRAS G12C NSCLC | MAPK activation |
| 188 | Morquio / Sanfilippo | GAG catabolism, MPS |
| 193 | OI type V / OI type XIV | bone mineralisation |
| 246 | atopic dermatitis / eosinophilic esophagitis | type 2 inflammation, both treated with dupilumab |
| 373 | HAO1 glycolate oxidase / SLC26A1 oxalate transporter | oxalate handling |

`BORDERLINE` (16): autoimmune autonomic ganglionopathy/POTS (573),
acquired TTP/ITP (400), meningioma/neurofibroma (152), BEST1/RCBTB1
retinopathy (490), monomelic amyotrophy/paralytic poliomyelitis (583),
Niemann-Pick C/Sanfilippo (414), cutaneous collagenous vasculopathy/segmental
arterial mediolysis (371), 46,XY gonadal dysgenesis/MCM8 failure (199),
EYS/MERTK retinopathy (219), hereditary spherocytosis/sickle cell (128),
Duane retraction/TUBB2A-2B malformation (401), β-ketothiolase/cobalamin
disorder (570), Mycoplasma pneumonia/pertussis (164), Cogan/Menière (420),
β-ketothiolase/combined malonic and methylmalonic aciduria (552),
DECR deficiency/Pearson syndrome (441).

`NO` (21): the remainder. Their ranks run from 138 to 594, median 401.

## Sample C — top 50 by the raw shared-GO count

`*` marks a pair that also appears in sample A. The count's head is dominated by
two clusters that sample A does not reach: **seven cytochrome c oxidase assembly
pairs** and **five oncogene-driven non-small-cell lung cancer pairs**.

| # | pair | shared mechanism | verdict |
|---:|---|---|:--:|
| 1* | LIAS / LIPT2 deficiency | lipoic acid synthesis | YES |
| 2* | alpha / beta thalassemia | globin chain imbalance | YES |
| 3* | KATNB1 / NDE1 cortical malformation | mitotic spindle, neuronal migration | YES |
| 4 | asbestosis / silicosis | NLRP3 inflammasome, particulate-driven fibrosis | YES |
| 5 | congenital Zika syndrome / NDE1 microlissencephaly | centrosome disruption in neural progenitors, convergent | BORDERLINE |
| 6 | RET- / ROS1-rearranged NSCLC | receptor tyrosine kinase fusion | YES |
| 7* | TUBA1A / TUBB3 tubulinopathy | tubulin | YES |
| 8* | TUBB2A-2B / TUBB3 tubulinopathy | tubulin | YES |
| 9* | ALG1- / ALG12-CDG | dolichol-linked N-glycan assembly | YES |
| 10* | ALG1- / ALG9-CDG | as 9 | YES |
| 11* | ALG12- / ALG9-CDG | as 9 | YES |
| 12 | KAT6A Arboleda-Tham / BRPF1-related ID | BRPF1 is a scaffold subunit of the KAT6A complex | YES |
| 13 | asbestosis / idiopathic pulmonary fibrosis | TGF-β fibrosis, different initiating insult | BORDERLINE |
| 14 | asbestosis / pulmonary hemosiderosis | alveolar macrophage handling, weak | NO |
| 15* | CPS1 deficiency / citrullinemia I | urea cycle | YES |
| 16 | choriocarcinoma / gestational trophoblastic neoplasm | choriocarcinoma is a subtype of GTN | YES |
| 17* | GNAS / GPR101 pituitary adenoma | cAMP/PKA | YES |
| 18* | HROB / MCM8 gametogenic failure | HROB recruits MCM8–MCM9 | YES |
| 19 | idiopathic pulmonary fibrosis / pulmonary hypertension | complication, not shared mechanism | NO |
| 20 | KRAS G12C / ROS1-rearranged NSCLC | MAPK axis | YES |
| 21 | lissencephaly spectrum / TUBB5 microcephaly | microtubule, neuronal migration | YES |
| 22 | MALT / splenic marginal zone lymphoma | marginal zone B cell, NF-κB | YES |
| 23 | Mycoplasma pneumonia / pertussis | bacterial respiratory adhesion | BORDERLINE |
| 24 | OI type IX (PPIB) / OI type XXI (KDELR2) | collagen folding in the ER | YES |
| 25 | psittacosis / Q fever | obligate intracellular bacterial entry, convergent | BORDERLINE |
| 26* | SYCE1 / SYCP3 gametogenic failure | synaptonemal complex | YES |
| 27* | VPS51 / VPS53 pontocerebellar hypoplasia | GARP complex | YES |
| 28 | ADNP-related syndrome / KAT6A Arboleda-Tham | chromatin regulation, different complexes | BORDERLINE |
| 29 | ALK- / RET-rearranged NSCLC | receptor tyrosine kinase fusion | YES |
| 30 | adenoid cystic / mucoepidermoid carcinoma | Notch axis, MAML2 and NOTCH1 | YES |
| 31 | adenovirus / rhinovirus respiratory infection | generic antiviral response | NO |
| 32* | AD / AR dopa-responsive dystonia | dopamine biosynthesis | YES |
| 33 | AR ataxia from ubiquinone deficiency / primary CoQ10 deficiency | CoQ10 biosynthesis | YES |
| 34 | BRAF V600E / KRAS G12C NSCLC | MAPK | YES |
| 35 | COA3 / COX6B1 COX deficiency | complex IV assembly | YES |
| 36 | COA3 / SCO2 | complex IV assembly | YES |
| 37 | COA8 / SURF1 Leigh | complex IV assembly | YES |
| 38* | COG1- / COG7-CDG | COG tethering complex | YES |
| 39* | COG1-CDG / VPS53 PCH2E | CATCHR-family Golgi tethering | YES |
| 40 | COX14 / SCO2 | complex IV assembly | YES |
| 41 | COX18 / COXFA4 | complex IV assembly | YES |
| 42 | COX4I2 / COX6B1 | complex IV assembly | YES |
| 43 | KDM5C / PHF8 X-linked ID | histone demethylases, chromatin | YES |
| 44 | Cornelia de Lange / Mullegama-Klein-Martinez | cohesinopathy | YES |
| 45* | d-TGA / double outlet right ventricle | outflow tract septation | YES |
| 46 | EML1 heterotopia / TUBB5 microcephaly | microtubule, neuronal migration | YES |
| 47 | Ellis-van Creveld / Jeune dystrophy | skeletal ciliopathy, hedgehog | YES |
| 48 | Ellis-van Creveld / short-rib polydactyly | as 47 | YES |
| 49* | GSD I / hereditary fructose intolerance | hepatic glucose output, different steps | BORDERLINE |
| 50* | HROB / STAG3 gametogenic failure | meiotic recombination | YES |

Pair 16 is a containment relation that the name-containment filter missed because
the strings differ; it should be excluded by the same Mondo-hierarchy rule that
month 1 applies. Counting it as a failure of construction rather than a success
of the method gives 40/50 for sample C.

---

## What follows from this

**The negative construction has a specific, nameable defect beyond "ontology
proximity is not absence of relationship", and it is now repaired.** The
exclusion rule removed the exact positive pairs and nothing else, so
*citrullinemia I* paired with *CPS1 deficiency* was admitted as a negative while
*citrullinemia I* paired with *OTC deficiency* was a positive. Excluding every
pair with **both** endpoints among the 44 diseases that appear anywhere in the
matched positive set removes **three pairs from the 600**, two of which are in
sample A: #3 (CPS1 / citrullinemia I) and #16 (alpha / beta thalassemia). Pairs
#8 and #12 have only one endpoint on the positive list and are not removed by
this rule; an earlier version of this paragraph said four pairs were affected and
that was a miscount. Rebuilt on the repaired pool, walk AUC goes 0.699 → 0.703,
count 0.571 → 0.574, and the paired DeLong is +0.129 [+0.039, +0.218], p = 0.0048.
Reproduced by `exp_t4.py`.

**Adjudication was not blinded.** Names were visible, so recognition contributed.
The council's proposed anonymised protocol — mechanism node names and evidence
snippets only, disease names, genes and phenotypes redacted — is the version that
separates reading from remembering, and it is not what was run here. The figures
above are therefore an upper bound on what an anonymised adjudication would give.

**The right primary metric is precision at the head under blinded adjudication,
with the pool base rate reported next to it.** AUC against a negative set with a
26% contamination rate measures the contamination as much as the method.
