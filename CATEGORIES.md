# What kind of relationship each adjudicated pair is

The adjudication in `ADJUDICATION.md` asked one question: *do these two diseases
share a mechanism specific enough that an intervention aimed at it could
plausibly be tested in both?* That question does not distinguish **two distinct
diseases that share a mechanism** from **one disease that Mondo has split into
separate entries**, and the head of the ranking is mostly the second. Every pair
judged related in all three samples is classified here. No new pairs were
adjudicated. Per-pair assignments are in `data/adjudication.csv`.

| code | meaning | test applied |
|---|---|---|
| **1 — same disease** | one clinical entity split across Mondo entries by causative gene, inheritance mode or subtype label | would a nosologist merge these into one entry? |
| **2 — family already recognised** | distinct diseases inside a named family standard nosology already groups | is there a standard name for the group containing both? MPS, CDG, NCL, OI, urea cycle disorders, pneumoconioses, type I interferonopathies |
| **3 — distinct, not already grouped** | separate names, separate clinical literatures, no standard group containing both | would grouping them be news to a clinician who knows both? |

**Category 3 is the deliverable.** §6b of the proposal promises non-obvious
groupings of distinct diseases. Categories 1 and 2 are correct answers to the
adjudication question and are not that product: putting CLN1 and CLN2 in one
basket is how those trials are already designed.

## Result

Denominator 50 in every row. Category counts are of pairs that are both related
and in that category.

| | related (YES) | cat 1 | cat 2 | **cat 3** | cat 3 rate |
|---|---:|---:|---:|---:|---:|
| **A — top 50, heterogeneous walk** | 47 | 18 | 24 | **5** | **0.10** |
| **C — top 50, raw shared-GO count** | 41 | 21 | 18 | **2** | **0.04** |
| **B — 50 at random** | 13 | 4 | 7 | **2** | **0.04** |

**Strict reading, walk against base rate: 5/50 against 2/50, ratio 2.50×, 95%
Katz [0.51, 12.29], Fisher one-sided p = 0.218. Not significant.**

Permissive reading, counting `BORDERLINE` as related and classifying those too:
A has 8 of 50 in category 3, C has 8, B has **12**. **Ratio 0.67×, 95% Katz
[0.30, 1.49], p = 0.895.** Under that boundary the head is *depleted* of
category 3 relative to a uniform draw, and the mechanism is not subtle: the walk
ranks on shared annotation, near-identical diseases share the most annotation, so
the head fills with categories 1 and 2, while the related pairs found by uniform
sampling are disproportionately distant ones.

**What this does and does not touch.**

- **The contamination finding is untouched.** CLN1 paired with CLN2 sitting in a
  negative set is a mislabelled pair whatever category it is in. 47 of 50 and 13
  of 50 are both large, and no AUC computed against this pool is an error rate.
- **Precision 0.94 is not a statement about the deliverable.** It answers the
  adjudication question, which is broader than the product. §1, §7 condition 1
  and §8 point 4 all used it as if it were the narrower thing.
- **The enrichment claim of §6b is not supported at n = 50.** 2.50× with an
  interval from 0.51 to 12.29 is compatible with no enrichment and with tenfold
  enrichment, and the two readings disagree in direction.
- **The generality of the contamination result narrows.** The hardness criterion
  is co-membership of a Mondo parent class, and Mondo siblings are frequently
  subtypes. The defensible transferable claim is not "ontology-proximate
  negatives are contaminated" but **building hard negatives by ontological
  co-membership admits subtype pairs as negatives at high rate, and requires an
  explicit depth-aware exclusion.**

## A count correction, in the direction that flatters

Counting the verdict column of sample A row by row gives **47 `YES`**, three
`BORDERLINE` (#6, #22, #47) and no `NO`. The summary line of an earlier draft
read 46 / 3 / 1, which did not reconcile with its own table. Under the strict
boundary #6 (UGGT1-CDG / UGP2-DEE83, "weakly") and #22 (familial chylomicronemia
/ familial hypercholesterolemia, "different arms") are negatives, giving 47 / 1 / 2.

Corrected: precision **0.94 [0.84, 0.98]**, enrichment **3.62× [2.25, 5.80]**,
Fisher one-sided **p = 5.2 × 10⁻¹³**. The correction moves the headline up rather
than down, which is why it is stated rather than applied silently. Walk against
count becomes p = 0.121 instead of p = 0.234, still not a separation.

## What is in each head

**Sample A, walk.** The eighteen category-1 pairs are dominated by three
clusters: four NCL pairs, five meiotic gametogenic-failure pairs — SYCE1, SYCP3,
STAG3, HROB, MCM8 and MCM9 defects are one clinical entity split by gene — and
three tubulinopathy pairs. **The five category-3 pairs are alkaptonuria with
tyrosinemia II, COG1-CDG with VPS53-related pontocerebellar hypoplasia,
5α-reductase 2 deficiency with complete and with partial androgen insensitivity,
and CHRNG multiple pterygium with CHRNA1 fetal akinesia** — four distinct
findings, since the two AIS pairs are one observation. Adding the three
borderline pairs gives eight.

**Sample C, raw count.** Seven of the twenty-one category-1 pairs are cytochrome
c oxidase assembly deficiencies and five are oncogene-driven NSCLC, so the
baseline's head is even more concentrated on one-disease-split-by-gene than the
walk's. Its two category-3 pairs are **KAT6A Arboleda-Tham with BRPF1-related
intellectual disability**, where BRPF1 is a scaffold subunit of the KAT6A complex
and the two syndromes are not grouped, and COG1-CDG with VPS53-PCH2E, which
sample A also finds. On the category that matters the walk finds five and the
baseline two, which at these counts is a direction and not a result.

**Sample B, random.** Two of the thirteen `YES` are category 3 — atopic
dermatitis with eosinophilic esophagitis, both treated with dupilumab, and HAO1
glycolate oxidase with the SLC26A1 oxalate transporter. But **ten of the sixteen
`BORDERLINE` pairs are category 3**, and that asymmetry is what produces the
permissive result: a related pair drawn at random from this pool is usually two
distant diseases sharing a broad process, which a permissive boundary admits and
a strict one rejects.

## The four calls I would expect a reader to contest

1. **alkaptonuria / tyrosinemia II as category 3.** Both sit in the tyrosine
   catabolism chapter of any inborn-errors textbook, which argues for category 2.
   They are separately named, separately managed and not co-trialled, which
   argues for 3. Moving it costs one pair.
2. **The gametogenic-failure cluster as category 1.** Those defects present as
   premature ovarian insufficiency or non-obstructive azoospermia and are
   gene-defined subtypes of one presentation. Read as six separately curated
   diseases, five pairs move from 1 to 2. Category 3 is unaffected either way.
3. **PNPLA2 / ABHD5 as category 2.** Neutral lipid storage disease with myopathy
   and Chanarin-Dorfman syndrome are distinct named entities and the coactivator
   relationship is a real mechanistic link, which argues for 3. They are grouped
   as neutral lipid storage disease in every review, which is why it is 2.
4. **The permissive classification of sample B's borderlines.** Ten of sixteen in
   category 3 is what drives the 0.67× ratio. A stricter reader would call
   several of them unrelated rather than category 3, which moves the permissive
   ratio back toward 1 without ever reaching the strict reading's 2.50×.

Assignments are mine, made in one pass with disease names visible. A second
reader applying the same scheme is the first thing the month-2 gate needs.
