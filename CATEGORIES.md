# Second pass over the 150 verdicts: what kind of relationship each one is

The adjudication in `ADJUDICATION.md` asked one question: *do these two diseases
share a mechanism specific enough that an intervention aimed at it could
plausibly be tested in both?* That question does not distinguish **two distinct
diseases that share a mechanism** from **one disease that Mondo has split into
separate entries**, and the head of the ranking is mostly the second. This file
adds that distinction to every pair already adjudicated. No new pairs were
adjudicated.

**Three categories, assigned to every pair judged `YES` or `BORDERLINE`:**

| code | meaning | test applied |
|---|---|---|
| **1 — same disease** | one clinical entity, split across Mondo entries by causative gene, inheritance mode, or subtype label | would a nosologist merge these into one entry? |
| **2 — family already recognised** | distinct diseases inside a named family that standard nosology already groups | is there a standard name for the group containing both? (MPS, CDG, NCL, OI, urea cycle disorders, pneumoconioses, type I interferonopathies) |
| **3 — distinct, not already grouped** | two diseases with separate names, separate clinical literatures, and no standard group containing both | would grouping them be news to a clinician who knows both? |

**Category 3 is the deliverable.** §6b of the proposal promises non-obvious
groupings of distinct diseases. Categories 1 and 2 are correct answers to the
adjudication question and are not that product: putting CLN1 and CLN2 in one
basket is how those trials are already designed.

Assignments are mine, made in one pass, and several are arguable. The four most
arguable are named at the bottom. A reader who disagrees with a boundary call can
recount from the tables, which is why every pair is listed rather than summarised.

---

## Result

Denominator 50 in every row. Category 3 counts are of pairs that are **both**
related **and** in category 3.

| | related (YES) | of which cat 1 | cat 2 | **cat 3** | cat 3 rate |
|---|---:|---:|---:|---:|---:|
| **A — top 50, heterogeneous walk** | 47 | 18 | 24 | **5** | **0.10** |
| **C — top 50, raw shared-GO count** | 41 | 21 | 18 | **2** | **0.04** |
| **B — 50 at random** | 13 | 4 | 7 | **2** | **0.04** |

**Strict reading, walk against base rate: 5/50 against 2/50, ratio 2.50×,
95% Katz [0.51, 12.29], Fisher one-sided p = 0.218. Not significant.**

Permissive reading, counting `BORDERLINE` as related and classifying those too:
A has 8 of 50 in category 3, C has 8, B has **12**. **Ratio 0.67×, 95% Katz
[0.30, 1.49], p = 0.895.** Under the permissive boundary the head of the ranking
is, if anything, *depleted* of category 3 relative to a uniform draw, and the
mechanism is not subtle: the walk ranks on shared annotation, near-identical
diseases share the most annotation, so the head fills with categories 1 and 2,
while the related pairs found by uniform sampling are disproportionately distant
ones.

**What this does and does not touch.**

- **The contamination finding is untouched.** CLN1 paired with CLN2 sitting in a
  negative set is a mislabelled pair whatever category it is in. 47 of 50 and 13
  of 50 are both large, and no AUC computed against this pool is an error rate.
  This is the claim the proposal should lead with.
- **Precision 0.92 (now 0.94) is not a statement about the deliverable.** It is a
  statement about the adjudication question, which is broader than the product.
  §1, §7 condition 1 and §8 point 4 all used it as if it were the narrower thing.
- **The enrichment claim of §6b is not currently supported at n = 50.** Ratio
  2.50× with an interval from 0.51 to 12.29 is compatible with no enrichment and
  with tenfold enrichment. Both readings are reported above; they disagree in
  direction, which is itself the finding.
- **The generality of the contamination result narrows.** The hardness criterion
  is co-membership of a Mondo parent class, and Mondo siblings are frequently
  subtypes. The defensible transferable claim is narrower than "ontology-proximate
  negatives are contaminated": it is that **building hard negatives by ontological
  co-membership admits subtype pairs as negatives at high rate, and requires an
  explicit depth-aware exclusion.**

---

## A count correction, in the direction that flatters

Counting the verdict column of sample A row by row gives **47 `YES`**, three
`BORDERLINE` (#6, #22, #47) and no `NO`. The summary line of the previous draft
read 46 / 3 / 1, which does not reconcile with its own table. Under the strict
boundary #6 (UGGT1-CDG / UGP2-DEE83, "weakly") and #22 (familial chylomicronemia
/ familial hypercholesterolemia, "different arms") are negatives, giving **47 / 1
/ 2**.

Corrected figures for sample A: precision **0.94 [0.84, 0.98]**, enrichment
**3.62× [2.25, 5.80]**, Fisher one-sided **p = 5.2 × 10⁻¹³**. The correction moves
the headline up rather than down, which is why it is stated here rather than
applied silently. Nothing downstream changes: walk against count is p = 0.121
instead of p = 0.234, still not a separation.

---

## Sample A — top 50 under the heterogeneous walk

| # | pair | verdict | cat |
|---:|---|:--:|:--:|
| 1 | SYCE1- / SYCP3-related gametogenic failure | YES | 1 |
| 2 | COG1- / COG7-CDG | YES | 2 |
| 3 | CPS1 deficiency / citrullinemia I | YES | 2 |
| 4 | epidermolysis bullosa simplex / junctional EB | YES | 2 |
| 5 | LIAS / LIPT2 deficiency | YES | 2 |
| 6 | UGGT1-CDG / UGP2-DEE83 | BORDERLINE | 3 |
| 7 | **alkaptonuria / tyrosinemia II** | YES | **3** |
| 8 | arginase deficiency / citrullinemia I | YES | 2 |
| 9 | EEFSEC / SEPSECS deficiency | YES | 2 |
| 10 | RCDP type 1 / Zellweger spectrum | YES | 2 |
| 11 | d-TGA / double outlet right ventricle | YES | 2 |
| 12 | arginase / NAGS deficiency | YES | 2 |
| 13 | AD / AR dopa-responsive dystonia | YES | 1 |
| 14 | SECISBP2 / SEPSECS deficiency | YES | 2 |
| 15 | ALG1- / ALG12-CDG | YES | 2 |
| 16 | alpha / beta thalassemia | YES | 2 |
| 17 | NCL1 / NCL3 | YES | 1 |
| 18 | RCDP type 1 / RCDP plasmalogen-synthesis defect | YES | 1 |
| 19 | NCL2 / NCL3 | YES | 1 |
| 20 | HROB / MCM9 gametogenic failure | YES | 1 |
| 21 | NCL1 / NCL2 | YES | 1 |
| 22 | familial chylomicronemia / familial hypercholesterolemia | BORDERLINE | 3 |
| 23 | STAG3 / SYCP3 gametogenic failure | YES | 1 |
| 24 | **COG1-CDG / VPS53 PCH2E** | YES | **3** |
| 25 | NCL1 / Northern epilepsy (CLN8) | YES | 1 |
| 26 | PTCH1 / SUFU nevoid BCC | YES | 1 |
| 27 | PNPLA2 / ABHD5 triglyceride deposit disease | YES | 2 |
| 28 | ALG1- / DOLK-CDG | YES | 2 |
| 29 | ALG1- / ALG9-CDG | YES | 2 |
| 30 | VPS51 / VPS53 pontocerebellar hypoplasia | YES | 1 |
| 31 | delayed sleep phase syndrome / jet lag | YES | 2 |
| 32 | **5α-reductase 2 deficiency / complete AIS** | YES | **3** |
| 33 | **5α-reductase 2 deficiency / partial AIS** | YES | **3** |
| 34 | TUBB2A/2B / TUBB3 tubulinopathy | YES | 1 |
| 35 | KATNB1 / NDE1 cortical malformation | YES | 2 |
| 36 | RARB / STRA6 syndromic microphthalmia | YES | 2 |
| 37 | LIAS / LIPT1 deficiency | YES | 2 |
| 38 | HROB / MCM8 gametogenic failure | YES | 1 |
| 39 | EDN3/EDNRB Waardenburg-Shah / SOX10 neurocristopathy | YES | 1 |
| 40 | Hurler / Sly syndrome | YES | 2 |
| 41 | ALG12- / ALG9-CDG | YES | 2 |
| 42 | Maroteaux-Lamy / Sly syndrome | YES | 2 |
| 43 | acoustic neuroma / schwannomatosis | YES | 2 |
| 44 | GNAS / GPR101 pituitary adenoma | YES | 1 |
| 45 | AGAT deficiency / creatine transporter deficiency | YES | 2 |
| 46 | **CHRNG multiple pterygium / CHRNA1 fetal akinesia** | YES | **3** |
| 47 | GSD I / hereditary fructose intolerance | BORDERLINE | 3 |
| 48 | HROB / STAG3 gametogenic failure | YES | 1 |
| 49 | MITF Waardenburg-Tietz / PAX3 Waardenburg | YES | 1 |
| 50 | TUBA1A / TUBB3 tubulinopathy | YES | 1 |

**Category 3, `YES` only: #7, #24, #32, #33, #46 — five pairs, four distinct
findings**, since #32 and #33 are the same androgen-axis observation against two
subtypes of AIS. Adding the three `BORDERLINE` pairs gives eight.

The eighteen category-1 pairs are dominated by three clusters: four NCL pairs,
five meiotic gametogenic-failure pairs (SYCE1, SYCP3, STAG3, HROB, MCM8, MCM9 are
one clinical entity split by gene), and three tubulinopathy pairs.

## Sample B — 50 at random

`YES` (13):

| pair | cat |
|---|:--:|
| LIAS / LIPT2 deficiency | 2 |
| TUBA1A / TUBB3 tubulinopathy | 1 |
| Cornelia de Lange / Mullegama-Klein-Martinez | 2 |
| fucosidosis / mucolipidosis III | 2 |
| ARCI / Netherton syndrome | 2 |
| OI type III / OI type XVII | 1 |
| Aicardi-Goutières / PRAAS | 2 |
| LCHAD / SCAD deficiency | 2 |
| BRAF V600E / KRAS G12C NSCLC | 1 |
| Morquio / Sanfilippo | 2 |
| OI type V / OI type XIV | 1 |
| **atopic dermatitis / eosinophilic esophagitis** | **3** |
| **HAO1 glycolate oxidase / SLC26A1 oxalate transporter** | **3** |

`BORDERLINE` (16), classified for the permissive reading: category 3 —
autoimmune autonomic ganglionopathy/POTS, acquired TTP/ITP, monomelic
amyotrophy/paralytic poliomyelitis, cutaneous collagenous vasculopathy/segmental
arterial mediolysis, 46,XY gonadal dysgenesis/MCM8 failure, hereditary
spherocytosis/sickle cell, Duane retraction/TUBB2A-2B malformation, *Mycoplasma*
pneumonia/pertussis, Cogan/Menière, DECR deficiency/Pearson (**10**); category 2 —
meningioma/neurofibroma, Niemann-Pick C/Sanfilippo, β-ketothiolase/cobalamin
disorder, β-ketothiolase/combined malonic and methylmalonic aciduria (**4**);
category 1 — BEST1/RCBTB1 retinopathy, EYS/MERTK retinopathy (**2**).

`NO` (21): not classified, they are not related under either boundary.

**The asymmetry that produces the permissive result is here.** Two of thirteen
`YES` are category 3, but ten of sixteen `BORDERLINE` are — a related pair drawn
at random from this pool is usually two distant diseases sharing a broad process,
which is exactly what a permissive boundary admits and a strict one rejects.

## Sample C — top 50 under the raw shared-GO count

Same layout; only the categories are new.

Category 1 (**21**): RET/ROS1 NSCLC, TUBA1A/TUBB3, TUBB2A-2B/TUBB3,
choriocarcinoma/GTN, GNAS/GPR101, HROB/MCM8, KRAS/ROS1 NSCLC, OI IX/OI XXI,
SYCE1/SYCP3, VPS51/VPS53, ALK/RET NSCLC, AD/AR DRD, AR ataxia from ubiquinone
deficiency/primary CoQ10 deficiency, BRAF/KRAS NSCLC, COA3/COX6B1, COA3/SCO2,
COA8/SURF1, COX14/SCO2, COX18/COXFA4, COX4I2/COX6B1, HROB/STAG3.

Category 2 (**18**): LIAS/LIPT2, alpha/beta thalassemia, KATNB1/NDE1,
asbestosis/silicosis, ALG1/ALG12, ALG1/ALG9, ALG12/ALG9, CPS1/citrullinemia I,
lissencephaly spectrum/TUBB5, MALT/splenic marginal zone lymphoma, COG1/COG7,
KDM5C/PHF8, Cornelia de Lange/Mullegama-Klein-Martinez, d-TGA/DORV, EML1/TUBB5,
adenoid cystic/mucoepidermoid carcinoma, Ellis-van Creveld/Jeune, Ellis-van
Creveld/short-rib polydactyly.

Category 3 (**2**): **KAT6A Arboleda-Tham / BRPF1-related ID** — BRPF1 is a
scaffold subunit of the KAT6A complex, and the two syndromes are not grouped —
and **COG1-CDG / VPS53 PCH2E**, which sample A also finds.

`BORDERLINE` (6), all category 3: congenital Zika/NDE1 microlissencephaly,
asbestosis/IPF, *Mycoplasma*/pertussis, psittacosis/Q fever, ADNP/KAT6A,
GSD I/HFI. `NO` (3): asbestosis/pulmonary hemosiderosis, IPF/pulmonary
hypertension, adenovirus/rhinovirus.

**Seven of the twenty-one category-1 pairs are cytochrome c oxidase assembly
deficiencies and five are oncogene-driven NSCLC**, so the baseline's head is even
more concentrated on one-disease-split-by-gene than the walk's. On the deliverable
category the walk finds five and the baseline two, which is the one place in this
analysis where the two methods are not interchangeable — and at these counts it is
not a result, it is a direction.

---

## The four calls I would expect a reader to contest

1. **alkaptonuria / tyrosinemia II as category 3.** Both sit in the tyrosine
   catabolism chapter of any inborn-errors textbook, which is an argument for
   category 2. They are separately named, separately managed and not co-trialled,
   which is the argument for 3. Moving it costs one pair.
2. **The gametogenic-failure cluster as category 1.** SYCE1, SYCP3, STAG3, HROB,
   MCM8 and MCM9 defects present as premature ovarian insufficiency or
   non-obstructive azoospermia and are gene-defined subtypes of one presentation.
   Read as six separately curated diseases, five pairs move from 1 to 2. The
   category 3 count is unaffected either way.
3. **PNPLA2 / ABHD5 as category 2.** Neutral lipid storage disease with myopathy
   and Chanarin-Dorfman syndrome are distinct named entities, and the
   coactivator relationship is a real mechanistic link, which argues for 3. They
   are grouped as neutral lipid storage disease in every review, which is why it
   is 2.
4. **The permissive classification of sample B's borderlines.** Ten of sixteen in
   category 3 is the number that drives the 0.67× ratio. Each is a distant pair
   sharing a broad process; a stricter reader would call several of them
   unrelated rather than category 3, which would move the permissive ratio back
   toward 1 without ever reaching the strict reading's 2.50×.
