# Ranking mechanistic relationships between rare diseases, and fixing the evaluation that hid the result

**Anthropic AI for Science — Rare Disease Research Grants, Track 1**
Diego La Gioia · University of Pisa · diego.lagioia@gmail.com
All measurements at DisMech commit `539b85edecb88e502c2cb9a4a7a60258b2e3a14d`, 1–2 August 2026. Every current figure is reproduced by `bench.py` in one command. Code, outputs, the full measurement record and the 150 adjudicated pairs: https://github.com/DiegoLaGioia/dismech-mechanistic-ranking

---

## 1. In one paragraph

Track 1's first named example asks for candidate mechanistic links between distinct rare diseases that share a gene or pathway, ranked, with evidence an expert can validate in DisMech. I built it, and then spent most of the available time trying to break it. The last measurement broke the evaluation instead of the method, and it is the reason this document is shaped the way it is.

**The headline is not an AUC.** I built an adversarial negative set — pairs of diseases from the same Mondo parent class, annotation counts matched, no shared causative gene — on the argument that separating a genuine pair from two arbitrary rare diseases is a low bar. Against that set the best method reaches 0.699 AUC and the trivial baseline of counting shared GO terms reaches 0.571. Then I adjudicated the top 50 pairs the method ranked as most related, all of which are formally negatives, and **47 of 50 turned out to be genuine mechanistic relationships.** Urea cycle disorders paired with each other. Three separate pairs of congenital disorders of glycosylation from the same dolichol pathway. Neuronal ceroid lipofuscinoses. COG-complex and GARP-complex tethering defects. PNPLA2 paired with its own coactivator ABHD5. Against a base rate of 13 of 50 in a uniformly drawn sample from the same pool, **precision at the head is 0.94 [0.84, 0.98] against 0.26 [0.16, 0.40], enrichment 3.62×, Fisher exact p = 5.2 × 10⁻¹³** (§5.5h, all 150 verdicts in `ADJUDICATION.md`).

**Most of that head is not the product, and the second pass over the verdicts is what says so.** The adjudication question — *could an intervention aimed at the shared mechanism be tested in both?* — does not distinguish two distinct diseases that share a mechanism from one disease that Mondo has split into separate entries, and the head is mostly the second. Classifying all 150 adjudicated pairs (`CATEGORIES.md`): of the walk's 47, **18 are one clinical entity split by causative gene** — four CLN pairs, five meiotic gametogenic-failure pairs, three tubulinopathies — **24 are distinct diseases inside a family nosology already groups**, MPS with MPS, CDG with CDG, and **5 are distinct diseases not already grouped**, which is the object §6b promises. Against 2 of 50 in the random sample that ratio is **2.50×, 95% CI [0.51, 12.29], p = 0.218**, and under the permissive reading of borderline cases it inverts to 0.67×. **So the contamination finding stands and the enrichment claim on the deliverable category does not, at n = 50.** Both readings are reported in §5.5h. This is the single most damaging thing in the document and it was found by re-reading my own verdicts rather than by a reviewer.

**A third sample was run as a deflationary control, and it deflated.** A reviewer could say the walk is rediscovering ontology co-membership rather than mechanism, so I adjudicated the top 50 under the raw shared-GO count as well, which *is* pure ontology co-membership. **The two lists share only 19 of 50 pairs, cover 78 and 80 distinct diseases, and score 0.94 and 0.82 — not distinguishable, p = 0.121.** The result I would rather not have found is the one to take from it: **precision at the top 50 does not separate the two methods**, the head is where both are easy, and a gate written on precision-at-50 is a gate the trivial baseline clears. The count's head is even more concentrated on one-disease-split-by-gene than the walk's — seven cytochrome c oxidase assembly pairs, five oncogene-driven lung cancers — and it reaches 2 of 50 in the category that matters against the walk's 5, which at these counts is a direction and not a result.

So the AUC figures in this document measure the contamination of the negative set as much as the method, and I am not going to present them as discrimination rates. **The construction this literature uses — treat unlabelled pairs as negatives, then sample them for difficulty by ontology proximity — produces a set in which a quarter to a half of the negatives are unlabelled positives**, measured here rather than asserted. The reason is specific and it is what makes the finding usable elsewhere: **the hardness criterion is co-membership of an ontology class, and in Mondo those siblings are frequently subtypes of one disease**, so the sampling step that is supposed to make negatives hard is also what fills them with positives. An explicit depth-aware exclusion is the fix, no published construction in this literature applies one, and that is the most transferable thing I have. The broader claim — that ontology-proximate negatives are contaminated in general — is not supported by this experiment, because this experiment partly measures its own construction.

**What survives as a method result.** The panel is in §5.5d and §5.5g. Eleven ways of comparing two disease term-vectors — raw count, Jaccard, TF-IDF cosine, information content, PMI, latent factors at three ranks, ontology-aware similarity, module co-membership, SimRank — all land between 0.50 and 0.63 against hard negatives. Adding one relation type to a random walk buys more than all of that refinement: **a heterogeneous walk over the disease–term graph plus a disease–gene layer reaches 0.699 against 0.571 for the count, paired DeLong +0.129, 95% CI [+0.039, +0.219], p = 0.0049.** The layer weight sweep is the informative part. Performance rises monotonically as the gene layer is weighted up, peaks at 0.90, and then **collapses to 0.626 at weight 1.00 where the term layer is removed entirely.** Neither layer alone exceeds 0.63. The result is genuine integration of two relations, not multi-hop gene structure with the pathographs along for the ride, and that ablation was run specifically because a reviewer pointed out that the alternative would mean DisMech was an elaborate way of arriving at a disease–gene graph obtainable from Orphanet in an hour.

**Three further layers were tested and three failed, which is reported here rather than in a footnote.** Direction-discordant shared terms, the hypothesis that Menkes-and-Wilson-style opposite-polarity pairs are signal: **zero of 17 positives have one**, and adding the feature costs 0.005. A disease-by-reference co-citation layer built from DisMech's own evidence: 24,993 of 26,051 references are cited by exactly one disease, and **only 1 of 17 positives shares a reference with its partner**, so the layer is abandoned on coverage before it is scored. Area-conditioned information content: 0.609 against 0.612, and the diagnosis is that only 9 of the positives even have a shared Mondo area to condition on.

**A second measurement bounds what any method can extract here.** Hiding a disease's annotations and reconstructing them from gene-sharing neighbours gives a recall lift of 2.63× [2.34, 3.02] at one hop and 1.27× [1.20, 1.35] at two, against random sets matched on annotation budget; removing gene-sharing neighbours entirely from the two-hop set still leaves 1.19× [1.12, 1.27]. Mechanism knowledge in this substrate is short-ranged, and that is the ceiling the ranking operates under.

**What the six months are for, and it is not method tuning.** The binding constraint is that there is no usable labelled set of mechanistically related rare disease pairs. The largest gold standards in this literature are 40 and 70 pairs; the benchmark used by the current graph-neural-network work is assembled partly from UK Biobank multimorbidity among *common* diseases. My 17 pairs are not an anomalous failure, they are the normal condition of the field. The project is therefore to **build the labels and the adjudication protocol first**, and to treat the ranking as the thing they make measurable: orphan-drug co-designations parsed into same-area positive pairs, assertion-level extraction from mechanism reviews at scale, and blinded adjudication in which disease names, genes and phenotypes are redacted so that a model is scored on reading the evidence rather than on recognising the disease. §12 prices this. It is the part that needs inference at volume, and it is the only part that does.

---

## 2. Why this is possible now

Grouping diseases by shared pathway is old. What has been missing for rare disease is a substrate: a curated, ontology-bound, evidence-backed statement of what each disease's mechanism is, disease by disease, at a scale where comparison is meaningful.

Adjacent resources do adjacent things. The Monarch Knowledge Graph integrates genotype–phenotype across species. PrimeKG and Hetionet encode biomedical relations at scale. DrugMechDB curates drug-to-disease mechanistic paths. Every Cure works on repurposing. None holds a per-rare-disease causal pathograph with GO-bound nodes, directional modifiers, and per-claim literature evidence.

DisMech does, and it is roughly five months old. That is why this is timely rather than late.

---

## 3. What is already built and measured

Two days of measurement preceded this proposal, because a project built on a substrate of unknown reliability is not a project. The full record — including six hypotheses I formed and then falsified, and the two errors in an earlier draft of this document that external review caught — is in `GROUND_TRUTH.md`.

**The substrate is internally consistent and citation-checkable.** Of 87,052 reference/snippet pairs, 81,907 pass DisMech's own reference validator with zero mismatches knowledge-base-wide. This is a substring check against cached source text, not a semantic or biological one, and it should not be read as more than it is. 5,145 pairs are never substring-checked at all: 5,047 DOI references plus 87 `geo` and 6 `metabolights`, which are skipped by configuration, and 5 uncached `url` references. My independent DOI count of 5,047 matches the figure in Monarch's open issue #7514; the 5.9% unchecked share matches issue #7450.

**The structure is characterised.** 1,730 disorder files, 18,805 `downstream` edges of which 47.3% carry evidence, 10,500 GO annotations on pathophysiology nodes of which 74.0% carry a direction modifier, 2,203 distinct GO terms of which 1,082 appear in two or more diseases.

**The target task has been run, with a null model.** See §5.

---

## 4. Method

### 4.1 Generation and scoring

For each pair of diseases, collect GO terms appearing in both pathographs. Exclude terms appearing in more than 12 diseases. Exclude pairs sharing a causative gene, and pairs where one disease name contains the other. Score by summed information content, `−log(diseases containing the term / total diseases)` — standard ontology information-content weighting, used in CAFA and the semantic-similarity literature, adopted here rather than invented.

Yield: **7,414 candidate pairs; 386 sharing two or more terms; 61 sharing three or more.**

Two disclosures about how these numbers were produced.

**The 12-disease ceiling was chosen after inspecting its effect on the data**, including on pairs I recognised. It is therefore a tuned parameter and not a held-out one. Sensitivity analysis across the range is a month-1 task, and until it is done the precision figures derived from this threshold are optimistically biased.

**The gene-exclusion filter had a bug, found during external review of an earlier draft.** DisMech records causative genes sometimes as bare symbols and sometimes as descriptive strings — `"CTNNB1"` in one file, `"CTNNB1 beta-catenin defect"` in another. Exact string comparison missed the second form, so allelic pairs were leaking through. Correcting it removed 694 pairs, and removed the CTNNB1 / familial exudative vitreoretinopathy pair that an earlier draft cited as a non-obvious result. It was an allelic pair.

### 4.2 Four failure modes, each observed

**Hub vacuity.** `inflammatory response` appears in 255 diseases, `cell population proliferation` in 187, `apoptotic process` in 139. Paths through these connect anything to anything, and unfiltered they produce a ranking topped by corticosteroids and stem cell transplantation. The information-content weighting and the breadth ceiling substantially reduce this; whether they remove it is a question for the sensitivity analysis, not an assertion.

**Containment and allelic tautology.** *Peutz-Jeghers polyp* and *Peutz-Jeghers syndrome* are one disease in two entries. Handled by name containment and gene exclusion, both crude. Mondo's hierarchy is the correct instrument and integrating it is a month-1 task.

**Phenocopy and adverse-event confusion.** The bridge *antipsychotics → dopamine secretion → Parkinson's disease* is biologically correct — antipsychotics cause drug-induced parkinsonism by that mechanism — and therapeutically inverted. DisMech has no `ADVERSE_EVENT` or `PHENOCOPY` relation, so an iatrogenic mechanism can only surface as an apparent therapeutic one. The `treatment_effect` × GO `modifier` pair may separate them; this is untested and requires a labelled set of known adverse-event mechanisms to test against.

**Curation vocabulary convergence.** Two diseases may share a term because one agent phrased both the same way. §6 is largely about this.

### 4.3 What the method does not yet do

Stated so it is not mistaken for done. **This describes the exact-matching version measured in §5.1 and §5.4.** That version applied no normalisation for pathograph size: a disease annotated with forty GO terms has more opportunity for chance overlap than one with five, and summed information content does not correct for it. The revised version in §5.5 does normalise, by dividing the accumulated match score by the total information content of both diseases' annotation sets.

What remains undone in the revised version: term relatedness is a lexical proxy rather than similarity computed over the GO graph. Resnik similarity is defined on the information content of the most informative common ancestor of two terms, and aggregating it across two annotation sets requires an explicit set-level measure such as best-match average; adopting that properly is a month-1 task and will change the ranking.

---

## 5. The measurement that bounds the claim

> **How to read this section.** §5.1 through §5.5f are the record of how the work developed, and they were produced by a pipeline whose disease-name matching was ad hoc. §5.5g rebuilds everything on a single reproducible script with an explicit alias table, which resolves 22 of the 36 written pairs rather than 25 and leaves **17 held-out positives rather than 19**. Figures in §5.5g and §5.5h are the current ones and differ from the earlier ones by roughly ±0.02 without changing any ordering. §5.5h then shows that the negative set those AUCs are computed against is a quarter to a half unlabelled positives, so **no absolute AUC in this section should be read as an error rate.** The comparisons between methods survive; the absolute values do not. Sections are left in place rather than deleted because the sequence of wrong turns is part of what is being reported.

Four independent reviewers of an earlier draft made the same objection: recovering Menkes/Wilson from shared copper-transport terms shows that curators encoded textbook biology, not that a ranker discovered anything. They were right. This section is what replaced that argument.

### 5.1 Degree-preserving permutation null

Shuffle GO terms across diseases, preserving each disease's annotation count and each term's overall frequency. Rebuild the ranking. Repeat twenty times.

| rank | observed score | permuted null |
|---:|---:|---:|
| 50 | 15.7 | 6.8 |
| 200 | 11.4 | 6.8 |
| 1000 | 6.1 | 6.1 |

**Signal is real at the head and gone by rank 1000.** At rank 50 the observed score is 2.3× the null. At rank 200 it is 1.7×. At rank 1000 the two are identical, and the number of pairs clearing that threshold is actually higher in the null (1,568) than in the observed data (1,441).

The honest reading: **the 7,414 candidate pairs are not 7,414 candidates.** There is a head of a few hundred pairs carrying genuine structure and a long tail that a random model reproduces. Any deliverable is the head, with the crossover stated.

This is the single most useful number produced so far and it cost nothing but the discipline to compute it.

### 5.2 What known pairs do and do not show

Menkes/Wilson, methylmalonic/propionic acidemia, alpha/beta thalassemia, phenylketonuria/tetrahydrobiopterin deficiency, rhizomelic chondrodysplasia punctata/Zellweger, Chediak-Higashi/hemophagocytic lymphohistiocytosis, and the dopa-responsive dystonia cluster all appear high in the ranking without the method being given them.

**This is a system-readiness check, not evidence of discovery.** A ranker that failed to recover them would be broken; one that recovers them has demonstrated that it correctly parses the schema and retrieves what curators encoded. It has not demonstrated that the unlabelled head contains anything real. Necessary, not sufficient, and the earlier draft of this proposal claimed otherwise.

### 5.3 What the head contained under the exact-matching version

These came from the **exact-matching version**, before the §5.5 revision, and have not been re-ranked. They are listed because they are the examples a reader remembers, and the version they came from should therefore be stated. Below the textbook pairs, at ranks where the null indicated signal:

- **Congenital Zika syndrome ↔ NDE1-related microcephaly-lissencephaly**, through centrosome cycle and mitotic spindle organisation — an acquired and a genetic disorder converging on one cell-biological lesion.
- **SYNE1-related recessive ataxia ↔ Emery-Dreifuss muscular dystrophy**, through nuclear envelope and inner nuclear membrane.
- **STXBP1, SYT1 and VAMP2 neurodevelopmental disorders** as a synaptic vesicle exocytosis cluster — three genes, one mechanism, recovered unsupervised.
- **Achondroplasia ↔ acromesomelic dysplasia Maroteaux type**, sharing growth plate cartilage development. The two are linked in the literature through CNP–NPR2 antagonism of FGFR3, which is the basis of vosoritide, but **that antagonism is not what the ranking found**: achondroplasia's pathograph carries FGFR3 and MAPK terms, and the guanylyl cyclase terms sit only on the acromesomelic entry. An earlier draft of this document described the shared mechanism inaccurately.

These are candidates for expert adjudication, not findings.

### 5.4 External positives against random negatives: the recall is poor, and I know why

Thirty-six established mechanistic relationships between distinct rare diseases with different causative genes were written from domain knowledge **before consulting DisMech term overlap**, and each was tagged for whether it had already appeared in ranking output I had inspected. Thirty-one resolved to two distinct DisMech entries; twenty-five of those were tagged clean. Four hundred negative pairs were sampled at random, excluding shared genes and name containment. They are random, not matched; matched negatives appear only in §5.5.

| | median | mean | scoring above zero | AUC vs negatives |
|---|---:|---:|---:|---:|
| all positives (n=31) | 0.00 | 6.55 | 14 | 0.724 |
| **clean positives (n=25)** | 0.00 | 2.49 | 8 | **0.658** |
| random negatives (n=400) | 0.00 | 0.03 | 2 | — |

**An AUC of 0.658 on the uncontaminated set is weak: better than chance, far short of usable.** Four of the twenty-five clean pairs are corrupted on my side: three are fuzzy name-matching failures and one is a positive I labelled wrongly. **The method misses about two thirds of textbook mechanistic relationships.**

It recovers Marfan/Loeys-Dietz, Bardet-Biedl/Joubert, Krabbe/metachromatic leukodystrophy, Tay-Sachs/Sandhoff, Hurler/Hunter, Refsum/rhizomelic chondrodysplasia punctata, Wolman/familial hypercholesterolemia and dyskeratosis congenita/idiopathic pulmonary fibrosis. It scores zero on Xeroderma pigmentosum/Cockayne, Noonan/Costello, Fabry/Gaucher, ataxia-telangiectasia/Nijmegen breakage, and Fanconi anemia/Bloom.

**Two causes, both diagnosed and both fixable.**

*The hub ceiling removes real shared mechanisms.* Noonan and Costello both carry `GO:0007265 Ras protein signal transduction` and `GO:0000165 MAPK cascade`. They share the mechanism explicitly. MAPK cascade appears in 86 diseases, so the 12-disease ceiling discards it. The term is common *because* the RASopathies are a real family — the filter is removing the signal it should be finding. A hard ceiling is the wrong instrument; graded specificity weighting is the right one.

*Exact GO identifier matching ignores the ontology.* Xeroderma pigmentosum carries `GO:0006289 nucleotide-excision repair`; Cockayne carries `GO:0006283 transcription-coupled nucleotide-excision repair`. Parent and child. They score zero against each other. Fabry carries `glycolipid catabolic process`, Gaucher carries `sphingolipid catabolic process` — neighbours in the hierarchy, zero under exact matching. This is the reason semantic-similarity measures exist, and not using one was a design error rather than a limitation of the data.

### 5.5 The prediction was made, the fix was built, and it held

The diagnosis in §5.4 implied a prediction: replace exact identifier matching with ontology-aware similarity, replace the hard breadth ceiling with graded information-content weighting, normalise by each disease's own annotation content, and recall should rise while the head keeps its separation from the null. Rather than defer that to month one, I built it.

Term relatedness is currently a **lexical proxy**: inverse-document-frequency-weighted token overlap between GO labels, with a containment bonus, thresholded at 0.34. This is a stand-in for Resnik or Lin similarity over the actual GO graph, which I could not retrieve in the time available. It is a proxy and is labelled as one; substituting the real ontology is the first task of month one and will change these numbers.

**A third defect, found by external review of this section and fixed.** My token stoplist contained `positive` and `negative`, so *negative regulation of angiogenesis* and *positive regulation of angiogenesis* both reduced to `{angiogenesis}` and scored a similarity of 1.00. Polarity is the most semantically loaded token in a GO label and I had discarded it. Nineteen opposing-polarity term pairs were being treated as related; with an explicit polarity guard that number is zero. The held-out AUC point estimate moved from 0.806 to 0.807. That shows the point estimate did not move; on nineteen positives it cannot show that the ranking is unaffected, since nineteen term pairs can reorder a 191,029-pair ranking without shifting an AUC.

**How the positive set narrows.** Every denominator, since the section turns on them.

| stage | n |
|---|---:|
| relationships written from domain knowledge before consulting DisMech | 36 |
| both diseases resolved to distinct DisMech entries | 31 |
| tagged clean, i.e. not seen in ranking output already inspected | 25 |
| minus **every pair containing a disease that appears in the diagnosis set** — the five diagnostic pairs, plus cardiofaciocutaneous syndrome / Noonan, excluded because Noonan appears in one of them | −6 |
| **held out** | **19** |
| usable — held out, minus four corrupted pairs of my own (three name-matching failures, one mislabelled positive) | 15 |

The exclusion rule is deliberately stricter than removing the five diagnostic pairs would be: any pair sharing a *disease* with the diagnosis set is dropped, not merely the pairs themselves. An earlier draft of this table described it as "minus the five pairs", which does not reconcile with 25 to 19 and was caught in review.

The four failures were the matcher pairing adrenoleukodystrophy with Sengers syndrome, Chediak-Higashi with Frias syndrome, and Brugada with Lowe syndrome, plus one positive I labelled wrongly (ornithine aminotransferase deficiency is not a urea cycle disorder). They are my errors, not the method's, and Mondo identifier resolution replaces fuzzy matching in month 1.

**Discrimination of external positives from negatives.** These are AUC values, not recall. Confidence intervals are Hanley–McNeil.

**Like for like, on the same nineteen held-out positives and the same 600 random negatives:**

| method | AUC | 95% CI | above the negatives' 95th percentile |
|---|---:|---|---:|
| exact matching + hard ceiling | 0.709 | [0.58, 0.84] | 8/19 |
| **ontology proxy + graded weighting** | **0.807** | [0.69, 0.93] | **11/19** |

An earlier version of this section compared 0.658 to 0.807. That comparison was invalid and was caught in review: 0.658 was measured on the larger clean set of 25 against 400 negatives, so positive set, contamination status and negative pool all moved at once. **The like-for-like gain is 0.709 to 0.807, and the confidence intervals overlap substantially.**

Supplementary figures, same 19 positives: 0.811 against 300 negatives **matched on the number of annotations per disease** (not on ontology depth — the earlier draft used "depth" for both and they are different quantities). Matching on count did not detectably lower the AUC, but the interval is far too wide to exclude a real effect, and the deflationary channel that matters most operates through term *specificity* rather than term count, which count-matching leaves open. Recall at score > 0 is 13/19, Wilson 95% [46%, 85%].

**What the fix did and did not do for the five diagnosed cases.** They all move above zero, but zero is not an operating point: the negatives' 95th percentile is 0.122, and at that threshold only Noonan/Costello clears, by 0.0004.

| pair | score | vs 5% FPR threshold (0.122) |
|---|---:|---|
| Noonan / Costello | 0.1224 | nominally above, by 0.0004 |
| Xeroderma pigmentosum / Cockayne | 0.1047 | below |
| Fanconi / Bloom | 0.0997 | below |
| Fabry / Gaucher | 0.0756 | below |
| ataxia-telangiectasia / Nijmegen | 0.0597 | below |

The threshold is 0.122 on the 600-negative set used for this table; an earlier paragraph quotes 0.124 from the 300-negative matched set, and neither margin should be read as separating Noonan/Costello from the negatives, since 0.0004 is far below the resolution of either estimate. An earlier draft said "all five now score above zero" and printed the threshold in the same sentence, which a reviewer noticed before I did. **The correct statement is that the fix moved these pairs from exactly zero to non-zero but mostly sub-threshold, and that the population-level gain is the 8/19 to 11/19 improvement in the table above, not the rescue of the diagnostic cases.** The diagnosis was right about the mechanism and overstated about the remedy.

**Separation from the degree-preserving permutation null.** The values below are the normalised pair score at each rank, not precision. **Two permutations only**, because each takes several minutes; the twenty-permutation figure in §5.1 applies to the earlier exact-matching version.

| rank | observed score | null mean | ratio |
|---:|---:|---:|---:|
| 50 | 1.000 | 0.628 | 1.59 |
| 200 | 0.813 | 0.490 | 1.66 |
| 1000 | 0.546 | 0.365 | **1.50** |
| 5000 | 0.347 | 0.261 | 1.33 |
| 20000 | 0.214 | 0.184 | 1.16 |
| 50000 | 0.135 | 0.131 | 1.03 |

Under exact matching the signal vanished by rank 1000. Here the ratio at rank 1000 is 1.50. **The 1.16 at rank 20,000 should not be leaned on**: with two permutations it carries no usable uncertainty estimate, and the defensible statement is that separation is clear through rank 1000 and unquantified beyond it. Two hundred permutations with confidence bounds is a week-1 task.

The observed data also generates fewer candidate pairs than the permuted data, 191,029 against a null mean of 249,158, where a candidate pair is any pair sharing at least one term or related term above threshold. That is consistent with the real annotations being clustered rather than dispersed; it is not independent evidence of biological signal.

### 5.5b The obvious extension was tested and did not work, and the reason is measurable

The scoring above compares two *sets* of GO terms. DisMech encodes something richer: a directed causal graph, with `downstream` edges, `causal_link_type`, and a direction `modifier` on 74.0% of GO annotations. Comparing sets discards all of it. If the pathograph structure carries information beyond its node contents, using it should improve discrimination, and if it does not, then the substrate's distinguishing feature is not doing work.

Four variants, same nineteen held-out positives, same 600 negatives:

| scoring | AUC | 95% CI | above 5% FPR threshold |
|---|---:|---|---:|
| term sets, IC-weighted (baseline) | 0.807 | [0.69, 0.93] | 11/19 |
| + direction compatibility from `modifier` | 0.809 | [0.69, 0.93] | 12/19 |
| + weighting by causal depth instead of frequency | 0.805 | [0.69, 0.93] | 12/19 |
| + both | 0.808 | [0.69, 0.93] | 12/19 |
| **directed causal steps only** | **0.656** | [0.52, 0.79] | 6/19 |

**Structure produces no detectable improvement here, and using it alone is substantially worse.** The bound that carries is on effect size rather than on the idea: the standard error of a paired AUC difference on this set is 0.053, so at eighty per cent power the smallest detectable gain is about 0.15 AUC. What is excluded is a large improvement, not a modest one. Direction compatibility moves one pair across the operating threshold in both variants containing it, and causal-depth weighting moves the same single pair, so all three modifications shift the operating-point count from 11 to 12 and none shifts the AUC. Depth and corpus frequency are plausibly collinear — hub terms are terminal in the chain, so information content already captures most of what depth would.

**Why, measured rather than assumed.** Of 18,805 `downstream` edges, 7,434 connect one pathophysiology node to another — a mean of 4.30 per disease — while the rest terminate on phenotypes and belong to the manifestation layer rather than the causal chain. Edge matching additionally requires both endpoints to carry a GO term, and **26.3% of pathophysiology nodes carry none**, which leaves a **measured 4,631 usable mechanism edges, a mean of 2.68 per disease and a median of 2** (an edge count, not a path depth). The 4,631 is counted directly rather than derived from the 26.3% figure, since unannotated nodes are not uniformly distributed across edges. 287 diseases have five or more usable edges and 373 have none. An earlier draft quoted 7,434 alongside the mean of 2.7, which are two different filters; the reconciliation is stated here because a reviewer caught the conflation.

At a median of two usable edges per disease, a causal path and a term bag are nearly the same object, and path matching pays the cost of requiring both endpoints to correspond without gaining structure in return.

**A stratified check, on the depth hypothesis itself.** Among the 287 deepest diseases, structural matching returns a non-zero score for 3.1% of randomly drawn pairs; among shallow ones, 0.75%. Four times as often, which is directionally consistent with depth being the binding constraint. But 3.1% means that even in the best-curated stratum, 97% of disease pairs share no machine-comparable causal step, and this measures *opportunity* rather than accuracy — it counts how often the method finds something, not whether what it finds is right.

**Stated as a property of the resource rather than a complaint about it,** and I have not found a previous measurement of it: the answer at this commit is that the mechanism layer is broad and shallow, and cross-disease structural inference is not yet supported by it at any useful rate. Whether that changes as curation deepens is an empirical question about the graph, not a prediction about this method, and I make no claim that these results would improve if it did — that claim would require deep pathographs *and* known positives within them, and neither exists yet.

### 5.5c How far mechanism knowledge travels, measured

The premise underneath every proposal of this kind is that a disease with almost no literature can be informed by mechanistically related diseases that have more. That premise is normally asserted. It is measurable, and it bounds methods that infer disease mechanism from these annotations over gene-sharing neighbourhoods — which bounds neighbourhood-borrowing extensions of the method in §5.5 rather than its pairwise scoring directly, and does not include methods working from primary literature, phenotype profiles, protein interactions or pathway databases.

**Design.** Neighbourhoods are defined by shared causative genes. This is independent of the *target's GO terms*, but not independent of the process that produced them: if curators annotate two diseases from the same gene's known function, overlap at one hop may reflect gene-derived annotation propagation rather than transfer between distinct disease mechanisms. That distinction is not resolved here and is the first month-1 test. For a target disease, hide its GO annotations entirely, take its neighbours at *k* hops in the gene-sharing graph, and ask how much of the hidden annotation set their union contains. Compare against a random set of diseases **of the same size** at each hop, so that the decay is not simply the arithmetic of larger neighbourhoods. 300 target diseases with at least six GO terms and at least one gene-neighbour.

Recall is the fraction of the hidden annotation set the neighbourhood contains; precision is the fraction of the neighbourhood's terms that were in it. Random sets are matched on the neighbourhood's **total GO-term budget**, not merely on the number of diseases — an earlier version matched only on disease count, which a reviewer correctly identified as too weak, since a large neighbourhood carries more terms and would beat a term-poor control for arithmetic reasons alone.

Definitions, since the section turns on them. Neighbourhoods are **exact k-shells**: a disease at hop 1 is not counted again at hop 2 or 3. Genes are normalised with the same symbol extraction that fixed the §4.1 filter bug. Recall is the fraction of the target's hidden annotation set contained in the neighbourhood union; precision is the fraction of the union that was in the hidden set. **Lift is a ratio of means, not a mean of ratios**, which is why precision lift exceeds recall lift: the denominators differ across targets. Intervals are 2,000-sample bootstraps resampling **diseases**, not annotations. Target counts fall from 300 to 260 to 249 because 40 and 51 targets respectively have no neighbour at that exact shell; the curve is therefore conditional on having one.

| hops | n targets | recall lift, all neighbours | recall lift, **gene-sharers removed** | share of recovered terms coming only from gene-sharers |
|---:|---:|---|---|---:|
| 1 | 300 | 2.63 [2.34, 3.02] | not defined — every 1-hop neighbour shares a gene | 100.0% |
| 2 | 260 | 1.27 [1.20, 1.35] | **1.19 [1.12, 1.27]** | 2.4% |
| 3 | 249 | 0.95 [0.91, 0.99] | 0.98 [0.94, 1.01] | 0.6% |

**The one-hop row does not bound this proposal's task, and an earlier draft implied that it did.** §4.1 excludes candidate pairs that share a causative gene; the one-hop neighbourhood is one hundred per cent such pairs. That row measures annotation transfer among allelic and same-gene conditions, which is a real and useful quantity about the resource, and a different population from the one the ranking targets.

**The two-hop row is the one that speaks to the ranking**, since only 9.9% of those neighbours share a gene with the target. There, transfer is real but modest: recall lift 1.27, interval [1.20, 1.35], excluding one.

**The ablation three reviewers asked for is the third column.** Knowing that 9.9% of two-hop neighbour *diseases* share a gene does not bound how much of the *recovered signal* they contribute, so the row was recomputed with every gene-sharing neighbour removed. **Recall lift falls only from 1.27 to 1.19, interval [1.12, 1.27], still excluding one, and just 2.4% of the terms recovered at two hops come exclusively from gene-sharing neighbours.** The two-hop result is not carried by the population §4.1 excludes, which was the strongest remaining objection to this section.

**The three-hop row cannot support a conclusion and is reported as uninterpretable.** At that shell the neighbourhood union is 433 terms, 19.7% of the 2,203-term vocabulary, against a hidden set averaging 8.4 terms; the matched random control predicts the same fifth of the vocabulary. A lift near one there is what a saturated comparison returns, not what an uninformative neighbourhood returns, and the two cannot be distinguished by this design. The one- and two-hop unions are 2.2% and 9.5% of the vocabulary and are not subject to that compression.

**Annotation recoverability is strong among gene-sharing diseases and modest among diseases two gene-steps away; beyond that this design cannot tell attenuation from saturation.** For the population this proposal ranks, diseases with different causative genes, the usable figure is the two-hop row with gene-sharers removed: a recall advantage of about 1.2-fold, interval [1.12, 1.27]. That decay-with-network-distance shape is not itself novel — it is the guilt-by-association behaviour established in network medicine, Menche and colleagues on interactome disease modules being the standard reference. What is new here is its calibration on a curated mechanism substrate with a different distance metric and a different predicted quantity, not the shape of the curve.

Two consequences.

**For rare disease specifically**, the transferable neighbourhood of an ultra-rare disorder appears to be small and close: allelic and same-gene conditions carry most of the recoverable signal, and diseases two gene-steps away carry considerably less. The intuition that a data-poor disorder can be informed by mechanistically analogous conditions with larger literatures is supported at short range and weakly at best beyond it. Whether a specific pair such as inherited prion disease and the tauopathies falls inside or outside that radius is not measured here and is offered as illustration rather than result.

**For method development**, this is a ceiling on methods that infer disease mechanism from DisMech-style GO annotations over gene-sharing neighbourhoods, which includes the one in §5.5 but not methods working from primary literature, phenotype profiles, protein interactions or pathway databases. Within that scope, inference is working inside a radius of about two hops and the §5.5 results should be read against that bound rather than against perfection.

**Limits.** Gene sharing is a crude proxy for mechanistic distance, and at one hop it may measure gene-derived annotation propagation rather than disease-to-disease transfer. Recall of a hidden annotation set measures whether the neighbourhood *contains* the terms, not whether any procedure would *select* them: these are oracle containment figures and an upper bound on extractable information, not achieved performance, which is why absolute precision is 0.161 even at the strongest hop. Targets were restricted to diseases with at least six GO terms and at least one gene-neighbour, which excludes the sparse ultra-rare disorders for whom transfer would matter most, so the radius for those is unmeasured. The measurement is internal to DisMech at one commit.

### 5.5d Baselines, including the one that nearly matches the method

A reviewer asked whether the ranking recovers taxonomic proximity rather than mechanism: if two diseases sit close in Mondo, they may share GO terms because they are similar diseases, not because a non-obvious mechanism links them. The question required a baseline panel that the document did not have. Same nineteen held-out positives, same 600 negatives.

| what it uses | AUC | 95% CI |
|---|---:|---|
| shares a Mondo parent | 0.626 | [0.49, 0.76] |
| Jaccard of Mondo parents | 0.627 | [0.49, 0.76] |
| same DisMech `category` | 0.575 | [0.44, 0.71] |
| count of shared HPO phenotype terms | 0.777 | [0.65, 0.90] |
| Jaccard of HPO terms | 0.769 | [0.64, 0.90] |
| **count of shared GO terms, unweighted, unfiltered** | **0.786** | [0.66, 0.91] |
| full method: ontology proxy, IC weighting, normalisation | 0.807 | [0.69, 0.93] |

**The reviewer's hypothesis is refuted and something worse is found in its place.** Taxonomic proximity performs poorly, 0.63, so the ranking is not recovering Mondo structure. But the simplest imaginable score — how many GO terms do these two diseases have in common — reaches 0.786. **The full method exceeds it by +0.021, paired DeLong p = 0.385.** Every component described in §4.1 and §5.5, the information-content weighting, the lexical similarity, the graded breadth handling and the normalisation, is not demonstrably better than counting.

Three things follow and all three are reported rather than reconciled.

**The task carries signal and the substrate is usable.** A count of shared annotations separates established mechanistic relationships from random pairs at 0.786. That is the finding that survives, and it is not nothing: it means DisMech's annotation layer encodes cross-disease mechanistic structure recoverable without any method at all.

**The method's added value is unproven, not disproven.** At n=19 the study cannot resolve a 0.02 difference; the smallest detectable paired gain here is about 0.15 AUC. The machinery may well help and this design cannot say.

**One earlier conclusion needs revising.** The raw count at 0.786 beats the §5.4 exact-matching-with-hard-ceiling score at 0.709. The ceiling was destroying signal, which §5.4 diagnosed correctly — but the right remedy indicated by this panel was to remove the ceiling, not to build a similarity measure. The similarity measure came with the removal and the two were never separated. Disentangling them is a month-1 task.

**HPO overlap at 0.777 comes from a different data layer entirely** and performs comparably. Two independent layers finding the same signal is corroboration that the relationships are real, and it suggests a combined score rather than a competition between them.

**This changes the month-2 gate**, and §7 reflects it. Asking whether AUC stays above a threshold I chose is a weak question. Asking whether the method beats a baseline I do not control is the right one.

### 5.5e A method that does beat the baseline, found by asking two models what to try

§5.5d left the project with a competitive trivial baseline and no demonstrated added value. Rather than defend the existing scorer, I described the problem to two frontier models and asked for approaches, explicitly inviting the answer that a raw count is near the ceiling. Both independently gave the same diagnosis of why information-content weighting fails here — in a five-month-old agent-curated resource, term rarity reflects curator idiosyncrasy rather than biological specificity, so IC amplifies curation noise while a count is robust to it — and both put latent decomposition and rank fusion at the top of their lists.

Two of the suggestions were testable immediately.

| method | AUC | vs count |
|---|---:|---|
| raw shared-GO count (baseline) | 0.786 | — |
| raw shared-HPO count | 0.777 | −0.009 |
| reciprocal rank fusion of GO and HPO | 0.837 | +0.051 |
| **truncated SVD of the TF-IDF Disease×GO matrix, k=32, cosine** | **0.899** | **+0.113** |

**Against the count, the latent embedding gives a paired DeLong difference of +0.113, 95% CI [+0.016, +0.210], p = 0.022.** The difference is stable across five independent negative draws, ranging +0.115 to +0.124.

**Why it works, most likely.** A count scores zero when two diseases are annotated with different terms for related biology. A rank-32 decomposition of the disease-by-term matrix places diseases in a latent space where sharing terms *with the same third diseases* produces proximity even when no term is shared directly. It recovers second-order structure that neither exact matching nor the ontology proxy could reach, and it does so without any ontology at all.

**The caveat, which is the same trap as the 0.34 threshold.** The dimensionality sweep is noisy — 0.829, 0.844, 0.842, **0.899**, 0.841, 0.874, 0.820 at k = 8, 16, 24, 32, 48, 64, 96 — and k = 32 was chosen after seeing those numbers. The mean across the sweep is 0.850, so a k-agnostic estimate of the gain is about +0.064 rather than +0.113. **The honest claim is that latent decomposition beats the count by somewhere between 0.05 and 0.11, with the upper end resting on a post-hoc choice of k.** Selecting k on a held-out split is a week-1 task.

**Consequence for the gate, revised by §5.5f.** This result is measured against random negatives, and §5.5f shows the advantage largely disappears against hard ones: +0.113 becomes +0.010, and the method drops from first to fourth. The gate in §7 is therefore evaluated against hard negatives, not random ones, and on that criterion **no method here passes it with an interval excluding zero.** §5.5e is retained as measured, and as an example of how a result selected on the wrong evaluation set looks convincing right up until the right one is run.

**One methodological note that belongs here.** A first version of the rank fusion returned an AUC of 0.971. It was wrong: 549 of 600 negatives have a shared-GO count of zero, so the ranking was one enormous tie, and ties were broken by array position with the positives placed first. Recomputing with average ranks gives 0.837. The artefact was caught before it reached this document, and it is recorded because the same failure would inflate any rank-based fusion on a sparse count.

### 5.5f Hard negatives, and the collapse that reframes the project

Every AUC above is measured against random pairs of rare diseases. A reviewer pointed out that this is the easy version: two randomly drawn rare diseases share no organ, no phenotype vocabulary and no biology, so separating them from a genuine mechanistic pair is a low bar. The test that matters uses negatives that *look* related.

Three negative sets, 600 each, same nineteen positives. **Hard** means both diseases drawn from within one Mondo parent class or one DisMech category, no shared causative gene, GO-term counts within four of each other.

| method | random | annotation-matched | **hard** |
|---|---:|---:|---:|
| random walk with restart, bipartite disease–term, 6 steps | 0.832 | — | **0.676** |
| sum of information content over shared terms | 0.798 | — | 0.635 |
| reciprocal rank fusion of count, HPO and SVD | 0.916 | — | 0.618 |
| SVD-32 latent cosine (§5.5e) | 0.907 | 0.885 | 0.614 |
| cosine of TF-IDF vectors, unreduced | 0.796 | — | 0.606 |
| **raw shared-GO count** | **0.788** | **0.779** | **0.604** |
| ontology proxy (§5.5) | 0.807 | 0.801 | 0.593 |
| PMI best-match sum | 0.791 | — | 0.589 |
| Jaccard of GO sets | 0.790 | — | 0.574 |
| NMF, 24 components | 0.815 | — | 0.547 |
| shared (term, direction) pairs | 0.697 | — | 0.541 |
| SVD of joint GO+HPO matrix | 0.845 | — | 0.461 |

**Everything collapses, and the ranking of methods inverts.** The SVD embedding that §5.5e reports as beating the baseline by +0.113 against random negatives beats it by +0.010 against hard ones and falls from first place to fourth. Any method chosen on the easy set is chosen on the wrong criterion, and §5.5e was.

Three readings, all of which survive.

**The methods are largely detecting shared biological area rather than shared mechanism.** Against arbitrary pairs that distinction does not arise and the scores look respectable. Against same-area pairs it nearly vanishes. The hard task — separating genuine mechanistic sharing from mere co-location in the same biology — sits at 0.60 to 0.68 and nothing tried here solves it.

**Information content helps only in the regime where it should.** It buys +0.010 against random negatives, which is nothing, and +0.030 against hard ones, which is small but significant at p = 0.0033 on a paired test. My earlier conclusion that IC weighting is useless on this substrate was drawn from the wrong evaluation.

**Phenotype overlap is anti-informative on the hard set**, 0.461, below chance. HPO similarity is a proxy for same clinical area, which the hard negatives control for by construction, so it reverses.

**The best method and its honest status.** A random walk on the bipartite disease–term graph reaches 0.676 at six steps with restart 0.15, and the sweep is still climbing at six steps, so this is not the ceiling of that family. Against the count it gains +0.072, 95% CI [−0.027, +0.171], **p = 0.153 — not established**. The advantage is nevertheless reproducible across three independently drawn hard sets, with the count at 0.614–0.620 and the walk at 0.661–0.672. Step count was selected on this set and is a tuned parameter like the others. Combining the walk with information content by average rank gives 0.655, worse than the walk alone.

**One caveat that inflates the pessimism, and it turned out to be the whole story.** The hard negatives were constructed by ontology proximity, not by verified absence of a relationship, so an unknown fraction of that column is unlabelled positives. This paragraph originally ended by calling the fraction unestimable. A reviewer pointed out that an unquantified caveat is worth nothing when the measurement costs two hours, which is correct, and **§5.5h reports it: 47 of the top 50 and 13 of 50 drawn at random are genuine relationships.** Everything in this subsection about the hard task being "nearly unsolved" was an artefact of scoring against a contaminated pool, and it is left standing above as the wrong conclusion it was.

### 5.5g The method that works, rebuilt on a reproducible harness

Every scorer in §5.5f compares two vectors: counts, weighted counts, latent cosines, term-level similarity. A reviewer observed that even the random walk was doing this, and that the untried family was **structural** — whether two diseases occupy the same position in the graph rather than whether they carry the same labels. Hard negatives share vocabulary by construction, so if anything separates them it is organisation.

**First, a correction to how the numbers below were produced.** Every figure in §5.5a–f came from a pipeline whose disease-name matching step was ad hoc and unrecorded. That step is now an explicit alias table inside a single script, `bench.py`, which rebuilds the positive set, all three negative sets, every scorer and the DeLong test from the parsed dump with fixed seeds. The stricter matching resolves 22 of the 36 written pairs rather than 25, and the per-disease contamination exclusion leaves **17 held-out positives rather than 19**. All figures in this section and in §5.5h are the rebuilt ones. They differ from the earlier ones by roughly ±0.02 and the ordering is unchanged, but they are the reproducible values and the earlier ones should not be cited.

| method | vs random | vs hard |
|---|---:|---:|
| **heterogeneous walk, disease–term 0.1 + disease–gene 0.9** | 0.932 | **0.699** |
| heterogeneous walk, weights 0.3 / 0.7 | 0.945 | 0.687 |
| walk on the disease–term graph alone | 0.909 | 0.628 |
| **walk on the disease–gene graph alone** | 0.634 | **0.626** |
| walk on the HPO graph alone | 0.949 | 0.621 |
| information content over shared terms | 0.800 | 0.581 |
| **raw shared-GO count (baseline)** | **0.795** | **0.571** |
| Jaccard of term sets | 0.792 | 0.517 |

**Against the count, the heterogeneous walk gains +0.129, 95% CI [+0.039, +0.219], p = 0.0049** on a paired DeLong test.

**The ablation that mattered most is the one a reviewer demanded.** The earlier draft reported the gene-layer weight sweep as monotone and stopped it at 0.7, and a reviewer pointed out that if the curve kept rising to 1.0 then the term layer was contributing nothing and DisMech was an elaborate route to a disease–gene graph obtainable from Orphanet in an hour. Run to completion:

| gene-layer weight | 0.0 | 0.3 | 0.5 | 0.7 | 0.9 | 0.95 | **1.0** |
|---|---:|---:|---:|---:|---:|---:|---:|
| AUC vs hard | 0.628 | 0.658 | 0.672 | 0.687 | **0.699** | 0.700 | **0.626** |

**It is not monotone. It peaks near 0.9 and collapses at 1.0, where the term layer is removed entirely.** Neither layer alone exceeds 0.63; mixed they reach 0.699. The gene layer carries most of the weight and the term layer, at a tenth of it, is what makes the gene layer usable — partly as a connectivity backbone, since diseases without a curated causative gene are unreachable in a pure gene walk. The result is genuine integration of two relations. That is now measured rather than assumed.

Step count is the remaining soft parameter: at weight 0.7 the walk scores 0.636, 0.659, 0.672, 0.687, 0.695 and 0.700 at 2, 3, 4, 6, 8 and 12 steps, still rising slowly.

**Why the gene layer helps when shared genes are excluded.** The hard negatives have no causative gene in common by construction, so a gene layer should be inert. It is not, because the walk is multi-step: two diseases become close when their genes are used by *overlapping sets of other diseases*, a path of length four or more. That is structural proximity, not shared vocabulary.

**A screening test for future layers, which costs nothing in positives.** Two diagnostics, run on 50,000 random disease pairs, predict in advance whether a candidate layer will help: its Spearman correlation with the raw shared-term count (high means it is a smoothing of the term matrix and carries nothing new), and its AUC at separating same-area from different-area pairs (high means it behaves like HPO).

| layer | redundancy ρ | area-proxy AUC |
|---|---:|---:|
| raw shared-GO count | +1.000 | 0.546 |
| walk on the term layer | +0.445 | 0.584 |
| **walk on the gene layer** | **+0.125** | **0.477** |
| walk on the HPO layer | +0.110 | 0.762 |
| shared HPO count | +0.078 | 0.677 |

The gene layer is the only one that is both independent of the term matrix and area-blind, and it is the only one that helped. HPO passes the redundancy test at +0.110 and **fails the area test at 0.762**, and it is the layer that scored below chance on the hard set. The diagnostics reproduce the observed outcomes, so they are used as a pre-registered filter in §7 rather than testing layers by trying them.

**Three further layers were tested against that filter and abandoned.**

*Direction-discordant shared terms.* DisMech records a direction modifier on 74% of GO annotations, and the hypothesis was that a term marked INCREASED in one disease and DECREASED in the other is positive evidence — the Menkes-and-Wilson case, deficiency and accumulation in one transport pathway. **Zero of 17 positives have such a term**; 12 of 600 hard negatives do. Adding the feature to the walk costs 0.005. The direction modifier is curation detail, not a relation.

*Co-citation within DisMech's own evidence.* Every mechanistic claim carries a reference, which makes a disease-by-reference bipartite graph available with the area noise already removed by a human. **24,993 of 26,051 references are cited by exactly one disease, and only 1 of the 17 positives shares a reference with its partner.** Abandoned on coverage before scoring.

*Area-conditioned information content.* Weighting shared terms by rarity within the pair's shared Mondo area attacks the failure mode directly. It scores 0.609 against 0.612 for the count, because only 9 of the positives have a shared Mondo area of at least twenty diseases against 447 of 600 hard negatives. The positives are largely cross-area pairs, so the correction has nothing to act on for half of them.

*Not tested: a gene–gene layer from physical protein interactions.* On the reasoning above this is the highest-value untried layer — protein interaction geometry has no clinical-area structure, which is exactly the axis the hard set controls. The STRING download is not reachable from the environment these measurements were run in, so it is a month-1 item rather than a result. Its predicted diagnostics are low redundancy and an area-proxy AUC near 0.5.

### 5.5h The result that reframes the evaluation: adjudicating the false positives

Reporting an unquantified caveat that "some hard negatives are probably unlabelled positives" is cheap, and a reviewer said so. The measurement costs two hours. I took the 50 highest-scoring hard negatives under the walk, and 50 drawn uniformly at random from the same 600, and adjudicated both against one question: **do these two diseases share a mechanism specific enough that an intervention aimed at it could plausibly be tested in both?**

| sample | related | borderline | unrelated | precision | 95% Wilson |
|---|---:|---:|---:|---:|---|
| **top 50, heterogeneous walk** | **47** | 3 | 0 | **0.94** | [0.84, 0.98] |
| **top 50, raw shared-GO count** | **41** | 6 | 3 | **0.82** | [0.69, 0.90] |
| **50 at random** | **13** | 16 | 21 | **0.26** | [0.16, 0.40] |

Walk against the base rate: **enrichment 3.62×, Fisher exact p = 5.2 × 10⁻¹³**. Count against the base rate: 3.15×, p = 1.3 × 10⁻⁸. **Walk against count: p = 0.121.** Full verdicts, with the shared mechanism named for each of the 150 pairs, are in `ADJUDICATION.md`, and as a table in `data/adjudication.csv`.

*A correction that moves the headline up, stated rather than applied silently.* An earlier draft summarised sample A as 46 / 3 / 1. Counting the verdict column of its own itemised table row by row gives **47 / 3 / 0**: the three borderline pairs are #6, #22 and #47, and no pair in the top 50 was judged unrelated. The table was right and the summary line was wrong. Nothing downstream changes: walk against count moves from p = 0.234 to p = 0.121 and is still not a separation. Under a strict reading of the two weakest borderlines, #6 UGGT1-CDG / UGP2-DEE83 and #22 chylomicronemia / hypercholesterolemia, sample A is 47 / 1 / 2 and precision is unchanged at 0.94.

The top of the ranking is not a list of near-misses. Under the walk it is urea cycle disorders paired with each other three times over, four pairs of congenital disorders of glycosylation from the dolichol pathway, three neuronal ceroid lipofuscinoses, two peroxisome biogenesis pairs, COG-complex against GARP-complex tethering defects, PNPLA2 paired with its own coactivator ABHD5, PAX3 paired with the MITF it transactivates, HROB paired with both subunits of the MCM8–MCM9 helicase it recruits. Under the count it is a different list: seven cytochrome c oxidase assembly pairs, five oncogene-driven lung cancers, the KAT6A histone acetyltransferase paired with the BRPF1 scaffold subunit of its own complex. The random sample contains genuine pairs too, at a quarter of the rate, and they sit high in the ranking when they occur: the 13 related pairs there have a median rank of 171 out of 600, the 21 unrelated ones a median of 401.

**The third sample was run as a deflationary control.** A reviewer could say the walk is rediscovering ontology co-membership rather than mechanism — that four ALG-genes look related because they are all annotated to N-glycan assembly. The raw shared-GO count *is* pure ontology co-membership, so adjudicating its head tests the objection directly. **The two top-50 lists share only 19 pairs and cover 78 and 80 distinct diseases, and both return more than four-fifths genuine relationships.**

That disjointness is *not* evidence that the contamination is method-independent, and an earlier draft said it was. The common cause is not the scorer, it is the pool: any scoring rule applied to a set of Mondo siblings will pull up Mondo siblings, and two disjoint lists mean only that they pulled up different ones. **Sample B carries the contamination claim on its own** — a uniform draw from the pool, which is the correct design, returning 13 of 50 related and 29 of 50 related-or-borderline. Sample C is retained for the two things it does establish, both deflationary: **precision at the top 50 does not separate the two methods**, 0.94 against 0.82 at p = 0.121, and 50 against 47 of 50 when borderline counts as related; and the head of the trivial baseline is, if anything, more concentrated on subtype pairs than the walk's. An earlier draft of §7 made precision-at-50 the gate; the trivial baseline would have passed it, and §7 is corrected below.

**The second pass over the verdicts, and the objection it answers before a reviewer raises it.** The adjudication question does not separate *two distinct diseases sharing a mechanism* from *one disease Mondo has split*. Every pair judged related in all three samples was therefore classified again (`CATEGORIES.md`): **1** — one clinical entity split by causative gene, inheritance mode or subtype label; **2** — distinct diseases inside a family standard nosology already names; **3** — distinct diseases with separate names, separate literatures and no standard group containing both.

| sample | related | cat 1 | cat 2 | **cat 3** | cat 3 rate |
|---|---:|---:|---:|---:|---:|
| **top 50, walk** | 47 | 18 | 24 | **5** | **0.10** |
| **top 50, count** | 41 | 21 | 18 | **2** | **0.04** |
| **50 at random** | 13 | 4 | 7 | **2** | **0.04** |

**Walk against base rate on category 3: 2.50×, 95% Katz [0.51, 12.29], Fisher one-sided p = 0.218.** Under the permissive boundary, counting borderline pairs as related and classifying them too, the head has 8 of 50 in category 3 and the random sample has 12, a ratio of **0.67× [0.30, 1.49]** — the head is if anything *depleted* of the category that matters, because the walk ranks on shared annotation, near-identical diseases share the most annotation, and the related pairs found by uniform sampling are disproportionately the distant ones.

Three things follow, and only the first is comfortable. **The contamination result is untouched**: CLN1 paired with CLN2 sitting in a negative set is a mislabelled pair whatever category it is in, and 47 of 50 and 13 of 50 are both far from zero. **Precision 0.94 is not a statement about the deliverable** — it answers the adjudication question, which is broader than the product, and §6b, §7 and §8 previously used it as though it were the narrower thing. **The generality narrows**: the hardness criterion is co-membership of a Mondo parent class and Mondo siblings are frequently subtypes, so the transferable claim is not "ontology-proximate negatives are contaminated" in general but the sharper and more useful one — **building hard negatives by ontological co-membership admits subtype pairs as negatives at high rate and requires an explicit depth-aware exclusion**, which no published construction in this literature applies.

The five category-3 pairs under the walk are alkaptonuria with tyrosinemia II, COG1-CDG with VPS53-related pontocerebellar hypoplasia, 5α-reductase 2 deficiency with complete and with partial androgen insensitivity, and CHRNG multiple pterygium with CHRNA1 fetal akinesia — four distinct findings, since the two AIS pairs are one observation. The baseline finds two, one of which the walk also finds. That is the entire current evidence that the method produces the object §6b promises, and it is not enough to support the claim; §7's gate is what is supposed to settle it.

**Three consequences, and they are not small.**

**One: the AUC figures in this document are not discrimination rates.** With a quarter to a half of the negative pool actually positive, AUC against that pool measures contamination as much as method. Every number in §5.5d through §5.5g is retained because the *comparison between methods* remains valid — all methods face the same contaminated pool — but the absolute values should not be read as error rates and are not presented as such anywhere in §7.

**Two: the negative construction had a specific defect beyond the general one, and it is now fixed and re-measured.** Citrullinemia I paired with OTC deficiency was a positive; citrullinemia I paired with CPS1 deficiency was admitted as a negative, because the exclusion rule removed the exact positive pairs and nothing else. Alpha and beta thalassemia appeared as a top-ranked negative despite being on the positive list, excluded from it only by the contamination filter. The repair is to exclude every pair with **both** endpoints among the 44 diseases that appear anywhere in the matched positive set, not merely the positive pairs themselves.

Rebuilt on that rule, the pool loses three pairs and the seeds refill it to 600, 597 of which are shared with the old pool. Two of the three sat in the adjudicated top 50. **Every headline number survives the repair**: walk 0.699 → **0.703**, count 0.571 → **0.574**, paired DeLong **+0.129, 95% CI [+0.039, +0.218], p = 0.0048** against +0.129, [+0.039, +0.219], p = 0.0049 before. The two pairs that leave the top 50 are replaced by Cori-Forbes with Pompe and Fanconi-Bickel with glycogen storage disease type IV — two more category-1 pairs, which is the finding above arriving again from a different direction. Reproduced by `exp_t4.py`; the numbers in this document are otherwise reported on the original pool so that they remain comparable with every earlier draft, and the gate in §7 is judged on the repaired one.

**Three: the primary metric changes.** Precision at the head under adjudication, reported next to the pool base rate, is the honest measure. AUC against unverified negatives is not. This is what §7's gate now tests.

**What this does not license.** The adjudication was not blinded: disease names were visible, so recognition contributed and the figures are an upper bound on what a blinded protocol would give. There is a distinction here that an earlier draft collapsed, and it matters for which control belongs where. **For the contamination claim, blinding is the wrong control** — the question is whether real relationships are sitting in the negative pool, and the most informed possible judge is what that measurement wants; blinding would *reduce* sensitivity to the thing being measured. **For the precision claim, blinding is the right control**, because there the question is whether a reader is reading the evidence or recognising the disease. §7(b) schedules it as a calibration for exactly that reason.

All three samples were adjudicated by one person, me. The strict-versus-permissive boundary on borderline cases moves the base rate from 0.26 to 0.58 and the enrichment from 3.62× to **1.72×, 95% Katz [1.36, 2.18]**; the strict reading gives [2.25, 5.80]. Under the permissive reading 29 of 50 pairs drawn uniformly from a set constructed as negatives are at least borderline related, which is a worse fact about the benchmark than 1.72× is about the method. The redacted protocol — mechanism node names and evidence snippets only, disease names, genes and phenotypes removed — is specified in §7 as the version that separates reading from remembering, and running it is a month-1 task, not a claim.

### 5.6 Why these numbers might not hold

Stated here rather than left for a reviewer.

**The positive set may be favourable.** Thirty-six relationships recalled by one person are the classically taught ones, which are also the best-curated and most heavily annotated. At n=100 sourced by explicit criteria rather than recall, AUC could settle at 0.70–0.78.

**The lexical proxy may be measuring naming convention.** GO labels are compositional, so token overlap often tracks real relatedness — but it may also track the ontology's naming style. The discriminating test is the correlation between proxy similarity and Resnik or Lin similarity over the real graph on term pairs actually present in DisMech, and it is the first week-1 measurement.

**The 0.34 threshold is tuned.** Sensitivity analysis is pending and the current figures are optimistic to that extent.

**Domain knowledge is not a firewall against ontology knowledge.** I did not open DisMech before writing the positives, but I know that Noonan involves RAS/MAPK and that GO has RAS/MAPK terms. That prior can leak into which pairs came to mind.

**The diagnosis assumes the terms are present.** If an entry simply lacks the relevant annotation, no similarity measure will rescue it, and some of the remaining zeros may be curation gaps rather than method failures. A per-miss reason table is a month-1 deliverable.

---

## 6. The confound that decides the project

If two diseases share a term because one curating agent used the same phrasing for both, the ranking measures curation style. The measurement in §5.1 does not settle this: a permutation null shows the observed structure is non-random, not that the structure is biological.

The proposal is to test it, with the tests and their thresholds fixed in the public repository before each is run.

| test | what it does | if it fails |
|---|---|---|
| **Curation-batch effect** | regress pair score on same-batch status (`creation_date` window), adjusting for annotation count and node count; Mondo distance is added as a covariate only once Mondo integration is complete, which is scheduled ahead of this test | if batch status dominates, the ranking is curation style; report and stop |
| **External positive set** | expansion from the current 36 to **at least 100** established mechanistic relationships sourced from Orphanet, OMIM, GeneReviews and reviews by explicit criteria fixed in advance, not by recall, and ideally with a second person proposing pairs | if the ranker does not separate them from matched negatives, the head is not biological |
| **Harder negatives** | beyond the annotation-count matching already applied, negatives drawn from the same organ system or Mondo superclass but not believed mechanistically related | random negatives are easy; this is where the false positive rate is really tested |
| **Size normalisation** | Resnik or Lin similarity against summed IC | if the ranking changes substantially, summed IC was measuring annotation volume |
| **Uncertainty weighting** | does discounting by curator-declared uncertainty improve precision on the external set | drop it; report the null |

**Limits of the batch test, stated in advance.** `creation_date` is file-level, not term-level. Diseases in one biological area may be curated together for biological reasons, so batch and biology are entangled. If curator, agent-run or prompt-version identifiers are not present in the repository, the test detects coarse batch effects and cannot rule out persistent curation style. I will say so rather than imply the confound was eliminated.

---

## 6b. Who uses the output, and for what

Nothing above answers the question a rare disease reviewer will ask first, and its absence in earlier drafts was the most conspicuous thing about them.

**The output is an eligibility argument, not a treatment.** A ranked mechanistic relationship between two rare diseases is the object that a basket trial needs in order to exist. Anthropic's call names basket trials directly: therapies approved on shared mechanism rather than disease by disease. The obstacle to running one for an ultra-rare disorder is not usually the drug and not usually the regulator — it is that nobody can produce a defensible argument that this disease belongs in a group with those diseases. For a condition with forty diagnosed patients worldwide, being placed in a mechanistically defined group is the difference between being un-studiable and being eligible for something.

**What this project delivers to that person is a starting point and its error bars.** A clinician or trialist evaluating a candidate grouping today has a literature search and a hunch. What they would have instead is a ranked list of candidate partners for their disease, the specific mechanism proposed for each, the literature evidence for that mechanism in both diseases inspectable in DisMech, and — this is the part that does not currently exist anywhere — a stated measure of how far mechanistic inference over this substrate can be trusted before it decays into noise. §5.5c exists so that the list arrives with its own reliability attached rather than as an unqualified suggestion.

**What the head of the ranking looks like today, which is not yet that object.** Of the 47 related pairs at the top of the current ranking, 18 are one disease split across Mondo entries by causative gene and 24 are distinct diseases inside a family that nosology already groups (§5.5h). Putting CLN1 with CLN2, or Hurler with Sly, in one basket is not a discovery; it is how those trials are already designed. Five are groupings a clinician who knows both diseases would not already have, and against the pool base rate that rate is not distinguishable from chance at n = 50. **The product described in this section is therefore a target, not a current capability**, and months 1–2 are spent on the labels and the depth-aware exclusion that would let anyone tell the difference. Saying so here rather than at the end of §10 is deliberate: it is the claim a reviewer should test first.

**What it does not deliver, stated so the gap is not mistaken for modesty.** No shared drug target is validated here. No biomarker is proposed. No patient cohort is assembled and no clinical decision is made. Every candidate on the list requires expert adjudication before it means anything, which is why adjudication is the budget in §12 rather than an afterthought, and why the deliverable is described throughout as candidates rather than findings. The honest claim is that this shortens the distance between a rare disease and a defensible mechanistic grouping, for a person who then has to do the rest.

---

## 7. Six months

**Months 1–2 — fix the evaluation, then re-measure the method against it.** §5.5h reorders this phase completely: there is no point tuning a ranker against labels that are 26% wrong. The order is (a) exclude the transitive closure of the positive set from the negative pool, the defect found in §5.5h; (b) build the blinded adjudication protocol — mechanism node names and evidence snippets only, disease names, genes and phenotypes redacted — and calibrate it against the 100 pairs already adjudicated openly, so that the gap between blinded and open adjudication is a measured quantity rather than an admission; (c) parse FDA orphan-drug co-designations into positive pairs, which is the one source that yields *same-area* positives and therefore breaks the construction bias in which same-area membership predicts being a negative; (d) apply a **depth-aware exclusion** to the negative construction — no pair whose two diseases are subtypes of one Mondo entity, which §5.5h shows is the defect that makes the pool 26% to 58% contaminated — and re-adjudicate the head under it. Then, and only then: substitute Resnik and Lin similarity over the real GO graph for the lexical proxy, freeze the walk's three hyperparameters, build the STRING physical-interaction layer that §5.5g predicts is the best untried one, and screen it through the §5.5g diagnostics before scoring it.

**Moved out of this phase, because one person cannot do it in two months.** Assertion-level extraction from mechanism reviews at full scale (item B2) and the curation-batch confound test of §6 are months 3–4 work. Both are batch computation with low active bandwidth, which is what the relocation in October allows. Moving B2 also removes a circularity a reviewer would find: the gate cannot be judged on a set that §12 funds only after the gate passes.

**Gate at month 2, three conditions, all of which must hold**, evaluated on the frozen month-2 set — the orphan-drug positives of (c) plus the pilot extraction in B3 — and not on the current 17.

1. **The system must find real biology: precision at the head under blinded adjudication, against the pool base rate.** Precision in the top 50 must exceed the base rate in a uniformly drawn sample from the same pool with a **95% interval excluding 1.5× enrichment**. Open adjudication currently gives 0.94 against 0.26, enrichment 3.62× [2.25, 5.80], and that is an upper bound because names were visible. *The threshold is 1.5× rather than the observed 3.62× because blinding is expected to cost something and the size of that cost is unknown.* **This condition is necessary and demonstrably not sufficient: §5.5h shows the trivial baseline also passes it, at 0.82 and 3.15×.** It is retained as a floor, not as the discriminating test.

   **The threshold was not set where the present data clear it, and here is the check.** Under the permissive boundary on borderline verdicts the enrichment is 1.72× with a 95% interval of **[1.36, 2.18]**, which **includes 1.5 — the data in hand would fail this condition on that reading.** The strict reading passes it comfortably at [2.25, 5.80]. A gate whose outcome is already known is decoration, and since this document changed the gate metric after seeing the data, the only thing that makes that change legitimate is that the new metric can still fail. On one of the two boundaries it currently does.

   **What this condition no longer claims.** Precision at the head answers the adjudication question, not the deliverable question. §5.5h reports 5 of 50 in category 3 against a base rate of 2 of 50, which is 2.50× [0.51, 12.29] and does not exclude 1. The gate above is therefore a floor on *finding real biology*, and the discriminating test of whether the method finds the object §6b promises is condition 2 plus the category-3 rate reported alongside it, on the frozen expanded set, with the same three-way classification applied by a second reader.

2. **The method must beat the trivial baseline, and precision at 50 cannot show that.** Two tests, both required. **(a)** Paired DeLong against the unweighted shared-term count over the **repaired** negative pool — pairs with both endpoints in the positive set excluded, and every pair adjudicated in §5.5h relabelled — with a 95% interval excluding zero. The transitive-closure repair is already done: +0.129, 95% CI [+0.039, +0.218], p = 0.0048, against +0.129 [+0.039, +0.219] before. What is *not* done is the relabelling, which moves 47 of the 600 from negative to positive and will move the estimate in a direction I cannot predict, which is why it is re-run rather than carried over. **(b)** Precision at rank 200 rather than 50, with the walk's 95% interval excluding the count's point estimate — **and this is a hypothesis the gate tests, not a result the document reports.** §5.5h measures saturation at rank 50 and says nothing about rank 200; the assumption that the methods separate deeper in the ordering is exactly what could be false. If the first adjudication at ranks 150–200 shows they do not separate there either, condition 2(b) is not a test the method failed, it is a test that does not exist, and it comes out of the gate with that stated. *This condition was rewritten after sample C. The earlier version made precision-at-50 the gate and the baseline would have cleared it; discovering that a gate is decoration and leaving it in place is worse than not having written it.*

3. **Curation confound.** Partial R² of same-batch status on pair score, after adjustment for annotation count and node count, must be **below 0.10**; and both conditions above must still hold when restricted to different-batch pairs. *"Not the majority of variance" was an earlier wording and it was too weak: batch could have explained forty per cent and passed.*

**Separation from a permutation null**, previously condition 2, is demoted to a reported diagnostic rather than a gate. §5.5h makes clear that beating a degree-preserving null is a much weaker statement than beating adjudicated same-area confusables, and a gate should test the harder thing.

**Any one failing stops the project, and the result is published either way.** Thresholds are fixed now, against numbers already measured, so that they cannot be moved later.

**Months 3–4 — extend the labels, then rank and quantify failure.** Assertion-level extraction from mechanism reviews to carry the positive set past 200 pairs, and the curation-batch confound test of §6, both moved here from months 1–2. Ranking over the head with the noise floor marked. Failure taxonomy with measured rates: hub residue, containment, phenocopy/adverse-event, vocabulary convergence, and **subtype-pair rate, which §5.5h makes the largest of them.** Test of the uncertainty weighting.

**Months 5–6 — deliver.** Structured adjudication of the top candidates against a published rubric, by independent reviewers if available and by documented solo review with public release as unadjudicated candidates if not. Public release of the ranked set with per-pair evidence chains and CX2 export for NDEx. Upstream contribution to Monarch.

**Relocation.** Erasmus at Akdeniz University from October, months 3–6. Construction and calibration are front-loaded into months 1–2; the later phases are batch computation, review and writing, which run at low active bandwidth.

---

## 8. Deliverables

1. **A labelled set of mechanistically related rare disease pairs, at 200 or more pairs with provenance for each**, built from orphan-drug co-designations and assertion-level extraction from reviews. The largest comparable gold standards in this literature are 40 and 70 pairs, and none is rare-disease-specific. This is listed first because §5.5h makes it the thing everything else depends on.
2. **600 hard candidate pairs of which 150 are adjudicated one by one, with the shared mechanism named and a three-way classification of what kind of relationship each is**, plus the contamination rate of the pool measured on a uniformly drawn subsample. This is a *partially labelled set*, and it is the most expensive object in this document. It exists now, not at month 6: `data/adjudication.csv` in the repository, 150 rows, regenerated from the harness and the prose record by a script that fails if the published counts do not reproduce. A reviewer told me the benchmark was the most valuable artefact here; I disagree that the negative set is shippable as a benchmark, because it is contaminated, and I accept that what it becomes instead is this — an object, not a demonstration. It ships as what it is rather than as what it was going to be. The transferable methodological finding travels with it: **hard negatives built by ontological co-membership admit subtype pairs at high rate and need an explicit depth-aware exclusion**, which is a narrower claim than the one an earlier draft made and is supported by the categorisation in `CATEGORIES.md`.
3. **The blinded adjudication protocol** — evidence with disease names, genes and phenotypes redacted — with its measured gap against open adjudication, so that anyone can tell how much of a reported precision is reading and how much is recognition.
4. Ranked candidate mechanistic relationships, each with the shared mechanism named, the contributing pathophysiology nodes in both diseases, and the literature evidence inspectable in DisMech, which is the call's requirement.
5. Precision at the head against the pool base rate, a failure taxonomy with rates, and the transfer-distance curve that bounds them.
6. The result of the curation-confound test, whichever way it goes.
7. Code, prompts, pinned commits, MIT. `bench.py` already reproduces every current figure from the parsed dump in one command.
8. CX2 exports and an upstream contribution to Monarch.

Track 1 requires outputs to be publicly available. Upstream merge depends on maintainer time and cannot be guaranteed on a schedule, so the primary public release is to a public repository, Zenodo and NDEx in Monarch-compatible formats, with upstream contribution offered in parallel.

---

## 9. Why me

Two peer-reviewed publications in laboratory medicine. A public MIT repository implementing deterministic claim-to-citation extraction from JATS XML with identifier resolution across the two DOI encodings publishers use, 1,065 claim-citation pairs at 100% resolution. Clinical training, which helps in judging whether a proposed mechanistic pair is plausible, though it is not sufficient on its own — the relevant skill also includes recognising algorithmic artifacts, which is learned rather than conferred.

The specific credential for this project: I measured the substrate before proposing to build on it, reproduced two of the maintainers' own open issues exactly, published six of my own hypotheses that turned out to be wrong, and then, when four external reviewers said my validation argument was circular, replaced it with a permutation null that bounded my own claim to a few hundred pairs. That is a short record, not a habit, and I would not claim more from it than that the reflex exists and is being practised.

---

## 10. Limitations

- **The negative set is a quarter to a half unlabelled positives** (§5.5h). This is measured, not suspected, and it means no absolute AUC anywhere in this document is an error rate. It is the largest single defect and repairing it is the first month-1 task.
- **The adjudication in §5.5h was not blinded and was done by one person.** Disease names were visible, so recognition contributed and 0.94 is an upper bound. The strict-versus-permissive boundary on borderline cases moves the base rate from 0.26 to 0.58 and the enrichment from 3.62× to 1.72×.
- **The head of the ranking is mostly subtype pairs, and the enrichment on the category that matters is not established.** 18 of 47 are one disease split by gene and 24 are members of an already-named family; 5 are distinct diseases not already grouped, against 2 of 50 at base rate, ratio 2.50× with an interval from 0.51 to 12.29. The permissive reading inverts the direction. This is the weakest point in the document and it bounds what §6b can promise.
- **The three-way classification behind that number is mine, made in one pass, and several boundary calls are arguable.** The four I expect to be contested are named at the end of `CATEGORIES.md`. A second reader applying the same scheme is the first thing the gate needs and it is not something I can do alone.
- **The positive set is 17 held-out pairs.** The smallest paired AUC difference detectable at 80% power is about 0.15. Every conclusion in this document is anecdote-scale, rigorously computed.
- **Three hyperparameters in the winning method were tuned on the evaluation set**: layer weight, step count, restart probability. The weight sweep is smooth and the peak is broad, which is weak reassurance and not a substitute for freezing them before an independent set.
- **DisMech is five months old and agent-curated.** Its coverage biases become the ranking's biases.
- **Term relatedness in §5.1–5.5f is a lexical proxy**, not similarity over the GO graph. Substituting Resnik and Lin is a month-1 task and will change those figures.
- **The highest-value untried layer, STRING physical interactions, is untried because the download was unreachable from the environment**, not because it was judged unpromising.
- **Vocabulary convergence may dominate**, and the available metadata may not be sufficient to rule it out.
- **GO annotation granularity varies between entries**, producing invisible false negatives where the biology is shared but one entry is annotated with general terms and the other with specific ones.
- **Expert adjudication depends on finding reviewers**, which is not guaranteed; the fallback is documented solo review with candidates released as unadjudicated.
- **I am not a rare disease specialist.**
- **A prior application** was submitted to the broader AI for Science programme on 14–15 July 2026, outcome unknown to me. This one is distinct in subject and method.

---

## 11. Prior art

Shared-pathway disease grouping is not new; disease–disease similarity from ontology annotations has been computed from OMIM, Orphanet and elsewhere. Information-content weighting is standard and adopted, not claimed. Mechanism-mediated repurposing is occupied by DrugMechDB, Hetionet/Rephetio, PrimeKG, DRKG and Every Cure, and this proposal deliberately stays out of it: the output is upstream of repurposing questions and is not evaluated as repurposing claims. Rare disease diagnosis and phenotype-to-disease matching are covered, including by Monarch's own `pheval.llm` and by RareBench.

**No priority claim is made.** Earlier drafts asserted one, narrowed it under review, and it was still the sentence reviewers stopped on, so it is gone rather than narrowed again. Whether some version of this has been done before is not something I can establish, and the proposal does not depend on it.

**One thing in the prior art is worth stating precisely, because it changes what is worth building.** The published work on disease similarity — CoGO, PhenoGnet and the graph-neural-network line generally — evaluates against *randomly sampled unrelated pairs*. Reported AUROCs run from 0.74 to 0.88 with specificities from 0.34 to 0.66, obtained with contrastive learning across gene and phenotype views and hyperparameter search over dozens of trials. My untrained random walk reaches 0.93 against random negatives, which says nothing about my method and a great deal about the evaluation: **random negatives make this task easy, and nobody in that line has built same-area negatives.** A method producing a third to two-thirds false positives at operating threshold against *random* negatives would not survive same-area ones. That is the gap this proposal sits in.

What the proposal claims is about the deliverable, not about precedence: **a labelled set of mechanistically related rare disease pairs, an adversarial negative set with its contamination rate measured rather than assumed, a blinded adjudication protocol with its cost against open adjudication measured, and a ranked candidate set evaluated on all three.** The first three do not exist and are what make the fourth interpretable. The grant is to build them and publish them whether the ranking holds up or not.

---

## 11b. What this enables, if the month-2 gate is passed

Not requested in this budget and not a second aim. If the ranking becomes trustworthy, the immediate next question is not *which diseases share a mechanism* but *what kind of evidence the shared mechanism rests on*. DisMech already answers part of that: it carries 823 curator-written discussion items across 365 diseases, of which **150 are typed `HUMAN_MODEL_MISMATCH`** — explicit records of where an animal or cellular model diverges from the human disease, in 145 diseases, 120 with a proposed experiment attached. The dominant divergence axis recorded there is genotype construct rather than species: 84 mentions of knockout or null against 43 of heterozygosity or dosage.

A proposed relationship whose supporting mechanism is flagged as model-divergent in either disease is a different object from one that is not. Cross-species phenotype resources such as IMPC, MGI and ZFIN, and gene-level curation such as ClinGen's, record adjacent information; what I have not found elsewhere is a structured, per-mechanism divergence flag attached to a disease pathograph with a proposed resolving experiment. That claim is limited to what I have looked for and would be worth a reviewer's correction.

It is deliberately not proposed here, for a reason that should be stated: **the per-mechanism uncertainty rate derivable from that register is confounded by curation intensity** — diseases carrying high-uncertainty terms average 1.47 discussion items against 0.27 for low-uncertainty ones. That is the same class of confound as §6's, and until §6 is resolved the second question inherits an unresolved problem from the first. The order matters and this proposal is the first half of it.

## 12. Budget

**Request: $41,300 in credits over six months, of which $8,300 is released before the month-2 gate and $33,000 only if it passes.**

The reason the figure is not smaller needs stating, because the best-performing method in this document is a random walk that costs nothing to run and a reviewer would be right to ask what the inference is for. **The answer is that the graph is the recall filter and the inference is the evaluation.** §5.5h is the argument: the ranking was already producing correct biology at the top and the AUC could not see it, because the labels were wrong. Nothing in the graph layer can fix that. The label supply and the adjudication are the binding constraint, they are exactly what reading text at volume produces, and the arithmetic below shows they are affordable at this corpus size.

Costed at published Batch API rates — Haiku 4.5 at \$0.50/\$2.50 per million input/output tokens, Claude Sonnet 5 at \$1.50/\$7.50 from 1 September 2026, Claude Opus 5 at \$2.50/\$12.50 — all work here being asynchronous. Volumes are stated so every line can be recomputed.

| | item | volume | model | cost |
|---|---|---|---|---:|
| **A** | Blinded adjudication protocol: build and calibrate. 617 benchmark pairs, evidence redacted of disease names, genes and phenotypes, across 3 model tiers and 5 protocol revisions | 9,255 calls, 6k in / 500 out | Opus 5 | \$200 |
| **B1** | Parse FDA orphan-drug designations into same-area positive pairs | 7,000 records | Sonnet 5 | \$50 |
| **B2** | Assertion-level extraction from mechanism reviews: which disease pairs are asserted related, by what mechanism, in which sentence | 40,000 full texts, 70k in / 3k out | Sonnet 5 | \$5,100 |
| **B3** | Adjudicate the extracted candidates, in duplicate for agreement | 30,000 × 2, 8k in / 800 out | Opus 5 | \$1,800 |
| **C1** | Substrate growth: read the full text behind DisMech's 26,051 references and extract mechanism relations never curated | 40,000 full texts, 70k in / 4k out | Sonnet 5 | \$5,400 |
| **C2** | Verify each extracted relation against its source span | 200,000 relations | Opus 5 | \$2,500 |
| **D** | Exhaustive scoring of the corpus: Haiku over all 1,495,585 pairs as recall filter, Sonnet re-rank of the top 1%, Opus adjudication of the top 5,000. Run **twice** — once after label expansion, once after the parameter freeze | 3.0M + 30k + 10k calls | all three | \$10,900 |
| **E** | Full-text escalation on contested verdicts, in duplicate | 6,000 × 2, 200k in | Opus 5 | \$6,450 |
| **F** | Failure taxonomy and a seeded-corruption benchmark: 5,000 deliberately corrupted pathographs, generated and adjudicated | 25,000 calls | Opus 5 | \$2,050 |
| | **subtotal** | | | **\$34,450** |
| | reserve, 20%, named risks below | | | \$6,850 |
| | **total** | | | **\$41,300** |

**What is deliberately not in the table.** Permutation nulls, the layer diagnostics of §5.5g, the transfer measurement, every graph method and every ablation are ordinary computation costing nothing. They are the work that produced this document and they did not need a grant. Cross-family replication, which §6 argues is necessary because a Claude model scoring well on a substrate curated with Claude Code is uninterpretable in isolation, cannot be paid for out of Claude credits and is a separate arrangement.

**The reserve, and the two risks it is sized against.** 20% rather than a token percentage, because two re-runs are foreseeable rather than hypothetical and both are consequences of things this document reports. **One:** §5.5h relabels 47 of the 600 hard negatives as positives, and every scored quantity downstream of the pool has to be recomputed once the depth-aware exclusion is applied, which is item D's second pass plus a re-adjudication of the head. **Two:** item A calibrates the blinded protocol across five revisions, and the measured blind-to-open gap decides whether adjudication verdicts collected under an earlier revision are still usable; if they are not, B3 is re-run. Sized at those two, the reserve is \$6,850. It is drawn only if one of them happens, and if neither does the credits are not used.

**The gated split.** Items A, B1, B3 at pilot scale, and one pass of D's Haiku sweep come to **\$8,300** and are what the month-2 gate is judged on. **B2, C1, C2, E, F, the second pass of D and the reserve — \$33,000 — are released only if the gate passes.** If it fails, that portion is not drawn and the negative result is published with the credits unused.

**Why exhaustive pairwise scoring is here at all, and why it is two passes rather than three.** A Haiku pass over all 1,495,585 pairs costs \$4,100, and the value is not the score: it is that every claim about precision at the head is then made over the whole corpus rather than over a subset chosen by a cheaper method, which is the failure mode §5.5h is about. **An earlier version of this table ran the sweep three times and justified the third by saying it cost less than arguing about whether to sample.** That is the one line in this document that was priced by convenience rather than by what it buys, and passes two and three differed only through changes upstream of them. Two passes — one after label expansion, one after the parameter freeze — make the effect of those two changes visible, which is what the third was supposed to do. The cut is \$5,500.
