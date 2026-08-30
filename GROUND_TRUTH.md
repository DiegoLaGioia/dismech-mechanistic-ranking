# Ground truth — verified facts only

> **Read before reuse.** The evaluation discussed here contains 150
> adjudication rows but only 126 unique unordered disease pairs because the
> samples overlap. It was performed once by a single, non-blinded adjudicator
> who also authored the positive set. The historical ranker was being tested
> and falsified; these files are not a validated benchmark or clinical ground
> truth.

**Compiled:** 1 August 2026
**Scope:** everything established by direct observation during this session. No proposals, no plans, no ideas considered and discarded. Where something is uncertain it is marked `[unverified]`.

**Selection bias, stated up front.** The investigation was aimed at one narrow question — whether cited evidence supports the claims it is attached to. That focus determined what got measured and what did not. Large parts of DisMech, of the Monarch resource family, and of the grant's own stated scope were never examined. §10 lists them, and a reader looking for open ground should start there rather than here.
**Reproducibility anchor:** all DisMech measurements were taken at commit `539b85edecb88e502c2cb9a4a7a60258b2e3a14d`.

---

# 1. The grant

Source: `https://www.anthropic.com/news/rare-disease-research-grants`, published 20 July 2026, fetched 1 August 2026.

## 1.1 Terms

- **Up to $50,000 in Claude credits over six months.** Credits, not cash.
- **Deadline: 2 August 2026, 11:59 PM PST.** (= 3 August ~08:59 CEST.)
- Applications via a Google Form linked from the announcement.
- First thematic call within the broader **AI for Science** programme, which launched spring 2025.
- Accepted applicants can use credits for **Claude Opus or other generally available models approved for use in biology**. Projects that may run against Anthropic's bio classifiers may be eligible for exemptions.
- Two tracks: basic science, and early-stage biotech.

## 1.2 Track 1 — basic science

Stated aim: foster collaboration between clinical researchers, patient organisations and data scientists to increase the pace of basic science and mechanism discovery.

Named example projects, verbatim in substance:

1. Propose and rank **mechanistic links between distinct rare diseases that share a gene or pathway**, suggesting candidate disease relationships **with evidence an expert can validate in Monarch's DisMech**.
2. Curate and summarise **patient organisation data** to conduct or improve natural history studies.
3. **Build evaluations that measure how well models handle rare disease tasks** — such as revealing candidate mechanisms for variants of unknown significance, phenotype-to-disease matching, and mechanism prediction — **including an honest accounting of where they fail**.

**Outputs from Track 1 will be made publicly available at monarchinitiative.org.** The programme will be augmented by community efforts including future rare disease hackathons.

## 1.3 Track 2 — biotech

Named example projects:

1. Justify starting doses from sparse data: PK/PD modelling, allometric scaling, precedent from related modalities, to build first-in-human dose rationales for bespoke therapies.
2. Mine natural history data and case reports for measurable biomarkers and functional endpoints sensitive enough for N-of-1 or ultra-rare programmes.
3. Draft, cross-check and precedent-mine regulatory documentation (IND sections, investigator brochures, CMC modules).

Context given: it takes **one to two years** to move from confirmed genetic diagnosis to available treatment. Anthropic names **basket trials** explicitly, as a route to approving therapies on shared mechanism instead of disease by disease.

## 1.4 Partners and existing grantees named

- **Monarch Initiative** — announced partner. Resources: Mondo Disease Ontology, Monarch Knowledge Graph, and DisMech. Monarch is "inviting our AI for Science grantees to use and contribute to its resources".
- **Every Cure** — drug repurposing across millions of candidates.
- **Centre for Population Genomics** (Garvan Institute + Murdoch Children's Research Institute) — Claude-based system drafting variant classifications for expert review.
- **Violet Research Institute** — nonprofit, ultra-rare genetic disease (defined there as fewer than 1 in 50,000 births); uses Claude for FDA guidance navigation, bioinformatics pipelines, data analysis, regulatory filings.

## 1.5 Framing statistics quoted in the call

- ~400 million people live with one of more than 7,000 rare diseases. A footnote notes other sources place the count as high as 10,000, and that there is no agreed definition of "rare disease".
- Anthropic states limits explicitly: Claude "cannot help in areas where the data is too paltry or too poorly organized for agents to reach", and may not address insurance authorisation or diagnostic infrastructure access.

---

# 2. DisMech — what it is

Repository: `github.com/monarch-initiative/dismech`, "Disorder Mechanisms Knowledge Base". Public.

## 2.1 Scale, observed 1 August 2026

| | |
|---|---|
| commit audited | `539b85edecb88e502c2cb9a4a7a60258b2e3a14d` |
| disorder files in `kb/disorders/` | **1,730** |
| cached reference bodies in `references_cache/` | **33,107** `.md` files |
| repo objects / files at clone | 56,194 objects, 52,555 files, ~365 MB |
| open issues | 789 |
| open pull requests | 154 |
| stars / forks | 46 / 8 |

The public QC dashboard (`dismech.monarchinitiative.org/dashboard/`) reported, when checked the same day: **1,632 files analyzed, 88.9% average compliance, 198,891/223,686 total checks, 501 total violations.** The 1,632 there is lower than the 1,730 we counted in the repository; the dashboard presumably lags the commit. `[unverified: cause of the difference]`

## 2.2 How it is built

- The knowledge base is **curated by Claude Code**. The README documents two routes: cloning the repo and running `claude` locally with a `/curate <disease>` command, or using Claude Code on the web at claude.ai/code with a "Create pull request" button.
- The `/curate` workflow is: research → draft YAML → validate → open a PR for human review.
- Optional deep-research providers are supported: **Edison Scientific** (`EDISON_API_KEY`) for narrative reports, and **Allen AI Asta** (`ASTA_API_KEY`) for literature-packet retrieval.
- Task runner is `just`. Targets observed in the README include `just qc`, `just validate <file>`, `just validate-references <file>`, `just compliance-all`, `just compliance-weighted`, `just gen-dashboard`, `just gen-priority-dashboard`, `just export-cx2`.
- Disorder pathographs can be exported as **CX2 networks for NDEx** (`dismech-cx2`).

## 2.3 Ontology bindings

Entities are bound to: **HP** (Human Phenotype Ontology), **CL** (Cell Ontology), **GO** (Gene Ontology), **MONDO** (Mondo Disease Ontology), **MAXO** (Medical Action Ontology), **UBERON** (anatomy). Also observed in files: **NCIT**, **hgnc**, **CHEBI**, and prefixes declared in the schema for OBI, GENO, ECTO, ExO, ENVO, XCO, FOODON, NCBITaxon, LOINC.

## 2.4 File structure

Each disorder is one LinkML-validated YAML file. Top-level sections observed across files: `name`, `category`, `creation_date`, `updated_date`, `synonyms`, `description`, `disease_term`, `parents`, `mappings`, `external_assertions`, `references`, `inheritance`, `has_subtypes`, `genetic`, `pathophysiology`, `biochemical`, `phenotypes`, `prevalence`, `diagnosis`, `progression`, `treatments`, `clinical_trials`, `mechanistic_hypotheses`, `differential_diagnoses`, `discussions`.

### The pathograph

`pathophysiology` is a list of mechanism nodes. Each node may carry:

`name`, `description`, `biological_processes` (GO terms with a `modifier`), `molecular_functions`, `cellular_components`, `cell_types` (CL), `chemical_entities`, `genes`, `locations` (UBERON), `downstream` (the causal edges), `evidence`.

Each entry in `downstream` is a **CausalEdge** and may carry: `target` (foreign key to another node's `name`), `description`, `causal_link_type`, `hypothesis_groups`, `intermediate_mechanisms`, and its own `evidence`.

`CausalLinkTypeEnum`, from the schema:

| value | schema description |
|---|---|
| `DIRECT` | direct causal influence at the current graph granularity |
| `INDIRECT_KNOWN_INTERMEDIATES` | indirect, intermediates known but omitted from the graph |
| `INDIRECT_UNKNOWN_INTERMEDIATES` | indirect, at least one required intermediate currently unknown |
| `UNKNOWN` | directness not yet determined |

`intermediate_mechanisms` is described in the schema as "known or suspected intermediate mechanisms omitted from this edge for graph compression".

### Evidence items

An `EvidenceItem` carries: `reference`, `reference_title`, `supports`, `evidence_source`, `snippet`, `explanation`.

Observed values: `supports` ∈ {`SUPPORT`, `PARTIAL`}; `evidence_source` ∈ {`HUMAN_CLINICAL`, `MODEL_ORGANISM`, `OTHER`}.

Evidence can be attached at **both** node level and edge level. Edge-level evidence is permitted by the schema and used in practice, but is far less common than node-level (see §4).

Field discovery is driven by LinkML `implements:` annotations, not hardcoded names: `linkml:excerpt` marks the snippet field, `linkml:authoritative_reference` marks the reference field. At this commit those resolve to excerpt field `snippet` and reference fields `accession` and `reference`.

---

# 3. How validation actually works

This is the part most often assumed wrong from outside, so it is stated precisely.

## 3.1 The four layers, per the README

1. **Schema validation** — YAML structure against the LinkML schema.
2. **Ontology term validation** — term IDs exist and labels match the authoritative source.
3. **Reference validation** — quoted snippets actually appear in cited PubMed abstracts.
4. **Compliance analysis** — coverage of recommended fields.

## 3.2 Reference validation, precisely

`linkml-reference-validator` is the **sole authority on pass/fail**. `src/dismech/reference_snippet_audit.py` is a second, **advisory and read-only** module that walks the same pairs and reports an affirmative count. Its docstring states it exists because of **issue #7252**: the validator printed `Total checks: 0` on every clean run, because the counter it echoed held the number of *issues found*, not checks *performed*, making a passing run indistinguishable from a silent no-op.

The advisory module never touches the network and never changes exit codes. It checks a snippet only against the body already cached in `references_cache/`.

**Matching semantics**, shared with `SupportingTextValidator`: editorial `[...]` stripped, `...` splits the snippet into independently matched parts, Greek letters spelled out, punctuation and case folded, whitespace collapsed. Then substring match.

Every pair resolves to one of four outcomes: `VERIFIED`, `SKIPPED_PREFIX`, `NOT_CACHED`, or a mismatch.

## 3.3 The configuration

`conf/reference_validator_config.yaml`:

```yaml
unknown_prefix_severity: WARNING

skip_prefixes:
  - nasa_osdr, cellxgene, geo, genelab, bioproject, dbgap, gtex,
    metabolights, mgnify, morphic, sra, proteomexchange,
    MONDO, DOI, osdr, pride, massive
```

Two facts follow, both verified:

- **DOI is skipped.** The config comment says skip_prefixes are "reference prefixes the validator cannot fetch", described as dataset accession identifiers. DOI sits in that list alongside them.
- **`orpha`, `clinicaltrials`, `url`, `https`, `cggv`, `ncit`, `civic_*`, `ppr`, `cgds` are NOT skipped.** They are attempted, and at this commit they are all cached and all verify.

`unknown_prefix_severity: WARNING` means an unfetchable reference is a warning, not an error, so it does not fail CI.

## 3.4 The reference cache

`references_cache/*.md`, 33,107 files. Each has YAML frontmatter (`reference_id`, `title`, `authors`, `journal`, `year`, `doi`, `keywords`, `content_type`, `full_text_attempted`) followed by a `## Content` section holding the retrieved text.

`content_type: abstract_only` was observed on the files inspected, with `full_text_attempted: true`. **The evidence layer is abstract-level, not full-text.** `[unverified: whether any cache entries carry full text]`

---

# 4. Measurements taken at commit `539b85e`

All produced by scripts in this directory. Reproduction instructions in §7.

## 4.1 Structure of the causal graph

Source: `audit/structure.md`, `audit/per_file.csv`. 1,730/1,730 files parsed, zero parse failures.

| | count | share |
|---|---:|---:|
| **unique causal edges** | **18,803** | |
| carrying `evidence` | 8,902 | 47.3% (95% CI 46.6–48.1) |
| **carrying no evidence at all** | **9,901** | **52.7%** |
| carrying `description` | 14,601 | 77.7% |
| carrying `causal_link_type` | 12,856 | 68.4% |

`causal_link_type` where present: DIRECT 6,059 · INDIRECT_KNOWN_INTERMEDIATES 3,315 · INDIRECT_UNKNOWN_INTERMEDIATES 3,160 · UNKNOWN 322.

Total evidence items across the whole KB, all sections: **87,104**.

Reference type distribution:

| prefix | edge-level | node-level |
|---|---:|---:|
| pmid | 7,450 | 72,558 |
| orpha | 1,281 | 7,192 |
| doi | 396 | 5,051 |
| url | 75 | 587 |
| cggv | 0 | 523 |
| clinicaltrials | 4 | 984 |
| geo | 7 | 87 |
| ncit | 0 | 29 |
| civic_assertion | 1 | 26 |
| ppr | 0 | 24 |
| https | 4 | 18 |
| civic_eid | 0 | 13 |
| metabolights | 0 | 6 |
| cgds | 0 | 5 |

## 4.2 Verification coverage — run with DisMech's own code

Source: `audit/coverage_by_prefix.md`. Computed by importing their `CachedReferenceIndex` and `check_pair`, with `linkml-reference-validator` installed, so "verified" means what it means in their CI.

| | pairs | share |
|---|---:|---:|
| reference/snippet pairs | 87,052 | |
| **verified against cached text** | **81,907** | 94.1% |
| skipped by prefix | 5,140 | 5.9% (95% CI 5.8–6.1) |
| not cached locally | 5 | 0.0% |
| **snippet not found in cached text** | **0** | **0.0%** |

The 5,140 skipped are **doi 5,047 + geo 87 + metabolights 6**.

**Of the 81,912 pairs that are checkable, 81,907 verify and 5 are uncached. There are zero mismatches KB-wide.** PMID alone is 72,510/72,510. All 7,192 `orpha:` and all 984 `clinicaltrials:` pairs are cached and verify.

The 5 uncached are all `url:` references.

### This reproduces their own open issues exactly

- **#7514** is titled "DOI-referenced evidence bypasses snippet validation entirely — 5,047 snippets unchecked by CI". Our independent count of `doi:` node-level references: **5,047**.
- **#7450** is titled "skip_prefixes hides DOI: ~6% of KB snippets are never substring-checked". Our figure: **5.9%** (95% CI 5.8–6.1).

## 4.3 Shape of evidence supporting mechanistic claims

Source: `audit/snippet_shape.md`, `audit/snippet_shape_hits.csv`. Only evidence attached to `pathophysiology` nodes and their `downstream` edges is counted; phenotype, prevalence, diagnosis and treatment evidence is excluded. Classification is by regex on snippet shape; no judgment involved.

**EDGE population — 9,218 evidence items on causal edges**

| shape | n | share |
|---|---:|---:|
| PROSE | 7,953 | 86.3% |
| **TABLE_ROW_HPO** | **1,121** | **12.2%** |
| FREQUENCY_TERM | 84 | 0.9% |
| MANAGEMENT_LANGUAGE | 26 | 0.3% |
| PREVALENCE_FIGURE | 12 | 0.1% |
| HPO_ID | 12 | 0.1% |
| DIAGNOSTIC_CRITERION | 7 | 0.1% |
| TABLE_ROW | 2 | — |
| INHERITANCE_BOILERPLATE | 1 | — |

Non-prose overall: 1,265/9,218 = 13.7%. Cited to a structured-record identifier rather than a paper: 1,372/9,218 = 14.9%.

**NODE population — 15,644 evidence items on mechanism nodes**

Non-prose: 299/15,644 = **1.9%**. TABLE_ROW_HPO specifically: 35 = 0.2%.

**The contrast is the observation.** Phenotype-frequency table rows support 12.2% of cited causal edges and 0.2% of cited mechanism nodes.

### Characterisation of the 1,121

Across 110 disorders. `causal_link_type`: DIRECT 330, INDIRECT_UNKNOWN_INTERMEDIATES 367, INDIRECT_KNOWN_INTERMEDIATES 290, UNKNOWN 111, absent 23. Curated `supports`: SUPPORT 1,021, PARTIAL 100. `evidence_source`: OTHER 1,059.

Essentially all come from ORPHA: 1,121 of the 1,281 edge-level `orpha:` citations, i.e. **87.5% of edge-level ORPHA citations are phenotype-frequency table rows**.

**Manual inspection of a sample, including the DIRECT subset, found these predominantly encode manifestation-of relations rather than mechanistic causation.** Typical shape: an aggregate or mechanism node points to a specific clinical phenotype, and the Orphanet row anchors that the phenotype occurs and at what frequency, while the causal content sits in the node description or is standard domain biology. Example, from Senior-Loken Syndrome: `Photoreceptor Connecting Cilium Degeneration → Retinal Dystrophy`, `causal_link_type: DIRECT`, evidence `HP:0000556 | Retinal dystrophy | Very frequent (99-80%)` from ORPHA.

**This is therefore not an error rate.** The defensible statement is narrower: the `downstream` relation is used for two different kinds of link — mechanistic causation and phenotype manifestation — and the schema does not distinguish them, so a tool consuming the pathograph as a causal graph reads both as mechanism. All 1,121 pass CI as verified.

---

# 5. What Monarch already knows and is working on

Verified from the issue tracker on 1 August 2026.

- The label **`reference-verification`** carries **265 issues** and is described as a **"Reference-title backfill + evidence re-verification campaign"**. This is an active workstream, not a gap.
- **#7536** (kevinschaper, 1 Aug 2026), "Two cheap validator checks that would catch defect classes the current stack provably cannot". Origin: an **adversarial fresh-context audit of four freshly-curated PRs** (#7487, #7492, #7504, #7513) which had each already passed all four validators and their author's self-review. Findings: (a) `reference_title` fields belonging to a different paper, invisible to snippet validation by construction; (b) declared `mechanistic_hypotheses` groups with zero edges opting in, and pathographs silently encoding a contested model as settled while the prose says otherwise. Also records, for contrast: **"across 432 snippets in four entries, zero character substitutions were required"**, and concludes "the snippet-fidelity layer is doing its job; the gaps are in the metadata and graph-semantics layers around it."
- **#7026** (closed): "32 phenotype `frequency:` bands rest on evidence containing no frequency information". This is a claim-support failure class, already found and handled.
- **#7598**: "Ferguson-Bonni entry: 16 clinical-phenotype snippets absent from the cached text of the reference they cite".
- **#7252**: the `Total checks: 0` bug that motivated the advisory audit module.
- **#7393** validator cache churn; **#7525** claim-disease coverage detection.
- Multiple issues of the form "Reconcile *X* hypothesis notes with independent assessment" — independent assessment against curated entries is already part of the workflow.

---

# 6. Prior art verified today

## 6.1 Claim-citation verification

- **DeepSciVerify** — arXiv:2605.27710, FirstPrinciples + Simon Fraser University. Two-stage claim-citation alignment: verify against the abstract, early-exit if the verdict is SUPPORTS or CONTRADICTS, escalate to full-text passage retrieval via RAG only when the abstract verdict is NEI. **86.7 Micro-F1, 81.5 Macro-F1 on SCITANCE**; resolves **67.0%** of instances without full-text retrieval. Reports that **Claude Sonnet 4.6 is overconfident under incomplete evidence** while GPT-5.4 over-defaults to NEI. Retrieval cascade: arXiv ID → DOI → title → LLM-assisted fallback. **Code available on request only; no public repository.**
- **SCITANCE** — public at `github.com/larchlab/scitance`, "zero-shot scientific fact-checking with citances".
- **scite.ai** — classifies citation statements as supporting / contrasting / mentioning with a deep learning model over the **citing sentence context**. 1.4 billion citation statements from 38M+ papers. It classifies the stance asserted by the citing sentence, not whether the cited source's content bears it out.
- Related benchmarks: SciFact, SciVer (3,000 expert-annotated examples over 1,113 papers).

## 6.2 Rare disease and LLMs

- **RareBench** — KDD 2024, arXiv:2402.06341, public dataset. Best standalone LLMs reach R@1 of 32.3–46%.
- **Monarch's own `pheval.llm`** — `github.com/monarch-initiative/pheval.llm`. GPT-4 evaluated on ~5,000 rare disease phenopacket cases; a multilingual extension covers **4,917 phenopackets in 10 languages** (GPT-4o, Meditron3-70B), 44,198 differential diagnoses.
- **2026 systematic review and meta-analysis** of LLM diagnostic accuracy in rare disease (medRxiv): approximately **5.8 percentage points of R@1 lost per 10% increase in ultra-rare disease proportion**; roughly **7% accuracy on diseases absent from training data, 13.8% with retrieval augmentation**. Recommends studies stratify by prevalence.

## 6.3 Adjacent evaluation machinery

- **CAFA** (Critical Assessment of Function Annotation) — biennial community benchmark for ontology-based function prediction. Uses semantic similarity measures (**Resnik**, **Lin**) and **information-content weighting so that rarer, more specific terms count for more**. Metrics: Fmax, Smin, AUPR. Information-content weighting of ontology terms is long-established practice there.
- **PrimeKG-CL** — arXiv:2605.10529, continual graph learning benchmark over evolving biomedical knowledge graphs; 129K+ nodes, 8.1M+ edges, 10 node types, 30 relation types, two temporal snapshots.
- **BioMedHop** — arXiv:2606.16211, multi-source multi-hop biomedical reasoning benchmark.
- **HealthBench** — 48,562 rubric criteria written by 262 physicians across 26 specialties and 60 countries.
- **MedRisk** — risk prediction benchmark, 154 diseases, 86 symptoms, 50 specialties, 24 organ systems, 12,352 cases; reported LLM accuracy 15.83%–58.77%.
- **oMeBench** — organic reaction mechanism benchmark, not disease pathophysiology.

---

# 7. Hypotheses tested and falsified today

Recorded because they cost time and would have caused damage if published.

**"A second silent hole exists beyond DOI: ORPHA, clinicaltrials and url references are attempted but uncached, so the real unchecked share is ~16.7%, roughly triple the reported 6%."**
**False.** Measured: 5 uncached pairs out of 87,052. All non-skipped prefixes are at essentially 100% cache coverage. The 5.9% skipped-by-prefix figure is the whole story, exactly as #7450 states.

**"Three snippets in Gerstmann-Sträussler-Scheinker are verbatim-true but do not support their claims."**
**Two of three false.** Checked against the cached bodies of PMID:9653185 (Parchi 1998) and PMID:2564168 (Hsiao 1989). The truncated `"correlated with the presence of spongiform degeneration and"` is supported: the source sentence continues exactly as the curator's explanation states. `"PrP is implicated in the pathogenesis"` backing `relationship_type: CAUSATIVE` is supported: the same abstract reports the codon 102 linkage and proposes causation; the curator picked a weak sentence from a strong paper. Of ten evidence items adjudicated across those two sources: **nine SUPPORT, one PARTIAL, zero UNSUPPORTED.** The one PARTIAL: transmission to primates and rodents cited for a node asserting template-directed PrP-C → PrP-Sc conversion; the source establishes transmissibility, not the templating mechanism.

**"The 1,121 phenotype-frequency rows cited on causal edges are category errors."**
**Overstated.** Inspection of the sample, including the `DIRECT` subset, shows they predominantly support manifestation-of relations, for which a frequency annotation is an appropriate source. What survives is the schema observation in §4.3.

**"390 of 1,557 `attaches_to` pointers are dangling."**
**Wrong by an order of magnitude.** They were resolved against `pathophysiology` node names only; `attaches_to` points into many sections. Against the correct universe the figure is 45 (2.9%), of which roughly twenty look like genuine errors. See §11.4. This one was circulated to four external reviewers before it was checked, and three of them built a recommendation on it.

**The pattern across all six.** Every hypothesis that framed the resource as defective shrank or collapsed on verification: the hidden unchecked population, the unsupported GSS snippets, the frequency-row category errors, the repurposing direction "failures", the dangling pointers. The one line of work that did not shrink — the description of what the `discussions` register contains — was framed as *what exists*, not as *what is broken*. **The measured conclusion of this audit is that DisMech is a well-built and actively maintained resource.** That is a real result and it is the opposite of what was repeatedly expected.

**Note on the first run of `coverage_by_prefix.py`:** it reported 80 PMID mismatches. Those were artefacts of running without `linkml-reference-validator` installed, which silently falls back to a weaker normalisation that does not spell out Greek letters or handle punctuation the same way. With the package installed the count is 0. **Any run of that tooling without the validator package installed produces false mismatches.**

---

# 8. Reproduction

## 8.1 Environment

Windows 11, Python 3.13.2, PowerShell. Two environment facts that cost time:

- `git clone` of this repo **fails on Windows** during checkout: `references_cache/` contains filenames exceeding the 260-character `MAX_PATH` limit. Fix: `git config --global core.longpaths true`, then `git -C .\dismech restore --source=HEAD :/`. The clone itself succeeds; only the checkout fails, and the commit hash is available even before the fix.
- `pip install linkml-reference-validator` is **required**, not optional, for any snippet-verification measurement. See §7.

## 8.2 Commands

```powershell
git clone --depth 1 https://github.com/monarch-initiative/dismech.git
git -C .\dismech rev-parse HEAD
pip install pyyaml requests linkml-reference-validator

python dismech_audit.py structure --repo .\dismech --out audit\
python coverage_by_prefix.py --repo .\dismech --out audit\
python snippet_shape.py --repo .\dismech --out audit\
```

## 8.3 Scripts in this directory

| file | what it does |
|---|---|
| `dismech_audit.py` | structural counts over the pathograph; seeded sampling; audit sheet generation with verdict columns left blank; PubMed abstract retrieval; summarisation; intra-rater reliability |
| `coverage_by_prefix.py` | imports DisMech's own `CachedReferenceIndex` and `check_pair`, reports verified / skipped / not-cached / mismatch **per identifier prefix** |
| `snippet_shape.py` | classifies evidence snippets on mechanistic claims by shape (table row, HPO id, frequency term, management language, prose) |
| `audit_protocol.md` | pre-registered judgment criteria for a human hand-audit, written before data inspection |

## 8.4 Outputs in `audit/`

`structure.md`, `per_file.csv`, `coverage_by_prefix.md`, `coverage_by_prefix.csv`, `snippet_shape.md`, `snippet_shape_hits.csv` (1,914 rows).

---

# 9. Established findings, stated with their limits

1. **DisMech's snippet verification is complete and clean at KB scale: 81,907 of 81,907 checkable pairs verify, zero mismatches.** Extends #7536's observation on 432 snippets to the whole knowledge base.
2. **5,140 pairs (5.9%) are never substring-checked, of which 5,047 are DOI.** Reproduces #7514 and #7450 exactly at commit `539b85e`.
3. **9,901 of 18,803 causal edges (52.7%) carry no evidence at all.** A coverage statistic, not an error rate; whether edge-level evidence is meant to be the norm is not established.
4. **1,121 cited causal edges (12.2%) are supported by phenotype-frequency table rows**, against 0.2% of mechanism nodes. Inspection indicates these largely encode manifestation-of rather than mechanistic relations, which the schema does not distinguish.
5. **Five `url:` references have no cache entry** and are therefore silently uncounted rather than failing.

None of these five is known to be a problem Monarch wants solved. Three of them (1, 2, 5) confirm or refine things the maintainers already track. Whether 3 and 4 matter is an open question that has not been put to them.

---

# 10. Areas not investigated

Everything in this section is a gap in *our* knowledge, not a gap in the world. It is listed because the investigation above was narrow and its narrowness is not evidence that the rest is uninteresting.

## 10.1 DisMech structures never examined

Each of these is a populated part of the schema that was extracted but never analysed:

- **`discussions`** — carries `discussion_id`, a `prompt` stating an open question, `kind` ∈ {`KNOWLEDGE_GAP`, `EMERGING_HYPOTHESIS`}, `status`, `attaches_to` (foreign keys into the pathograph), `rationale`, and **`proposed_experiments`** with `experiment_id`, `name`, `description`. This is a machine-readable register of what the curators believe is unknown, and of experiments they think would settle it. Never counted, never characterised.
- **`mechanistic_hypotheses`** and **`hypothesis_groups`** — competing mechanistic models, with edges able to opt into a group. #7536 documents that declared groups with zero opted-in edges exist. Never counted.
- **`has_subtypes`** and the `subtype` / `subtypes` slots — within-disease heterogeneity.
- **`differential_diagnoses`** — #7536 records that 13 of 17 entries in one batch had unbound `disease_term`s.
- **`treatments`** with MAXO bindings, `therapeutic_modality`, and `TreatmentEffectEnum` (INHIBITS / ACTIVATES / MODULATES) linking treatments to pathophysiology nodes.
- **`clinical_trials`** with `clinicaltrials:NCT…` references, phase and status.
- **`biochemical`**, **`diagnosis`**, **`progression`**, **`prevalence`** as claim populations.
- **`external_assertions`** and **`mappings`** — cross-references to Orphanet, OMIM, ClinGen, with `mapping_predicate` and `mapping_justification`.
- **`intermediate_mechanisms`** — mechanisms the curators state were omitted for graph compression.
- **`role`** and **`biological_scale`** on pathophysiology nodes, flagged as commonly missing in #7536.
- The **CX2 / NDEx export** and the pathograph as a graph object: no topology was computed. No degree distributions, no path lengths, no shared-node analysis across diseases, no connected-component structure.
- **Cross-disease structure of any kind.** Shared GO terms, shared genes, shared HPO terms across the 1,730 disorders were never computed, despite this being the substrate for Track 1's first named example.

## 10.2 Monarch resources never touched

- **Mondo Disease Ontology** — the disease hierarchy itself, its grouping classes, and its mappings across OMIM, Orphanet, ICD and others.
- **Monarch Knowledge Graph** — genotype-phenotype integration across species.
- **HPO** beyond term identifiers appearing in DisMech.
- **MAXO** beyond term identifiers appearing in DisMech.
- **Phenopackets** and **`pheval` / `pheval.llm`**, Monarch's own LLM evaluation harness.
- The **`not_yet_curated.html`** and **`priority.html`** dashboards, which rank MONDO diseases lacking DisMech pages. The curation frontier itself was never looked at.

## 10.3 Grant scope never explored

Of the six named example projects in the call, the work above touches only the third of Track 1, and only partially. Untouched:

- **Track 1 example 1** — proposing and ranking mechanistic links between distinct rare diseases sharing a gene or pathway.
- **Track 1 example 2** — curating and summarising **patient organisation data** for natural history studies. No patient organisation data was located or examined.
- **Track 1 example 3, other halves** — candidate mechanisms for **variants of unknown significance**, and **phenotype-to-disease matching**. Only "mechanism prediction" was considered.
- **All of Track 2** — dose justification from sparse data (PK/PD, allometric scaling); biomarker and functional endpoint discovery for N-of-1 and ultra-rare programmes; regulatory documentation drafting and precedent mining.
- **Basket trials**, named explicitly in the call, were discussed but nothing about them was investigated.

## 10.4 Methodological limits of what was done

- Every measurement is **structural**: counts of fields, shapes and identifiers. No claim about biological correctness was established by any automated step.
- The only adjudication performed was **ten evidence items across two sources in one disorder**, by a non-specialist, unblinded, single pass, with no reliability check.
- Everything is at **one commit** on **one day**. No temporal analysis, no comparison against earlier states of the KB, despite `creation_date` and `updated_date` being present on every file.
- **No contact with Monarch.** No issue opened, no maintainer asked whether any of this is wanted.

---

# 11. Second extraction — the parts §10 said were unexamined

Added after §10 was written. Same commit `539b85e`, all 1,730 files parsed. This section closes two of the gaps listed above and opens others.

## 11.1 Treatments anchored to the causal graph

The schema has `target_mechanisms` (range `TreatmentMechanismTarget`) linking a treatment to named pathophysiology nodes, with `treatment_effect` ∈ `TreatmentEffectEnum` {INHIBITS, ACTIVATES, MODULATES, BYPASSES, RESTORES}. Schema comment, verbatim: *"Analogous to DrugMechDB paths but anchored to dismech pathophysiology nodes."*

| | count |
|---|---:|
| treatments total | 6,908 |
| with `target_mechanisms` | 1,650 (23.9%) |
| drug → mechanism-node links | 1,887, across **618 diseases** |
| links landing on a node carrying GO terms | 1,531 |
| `target` naming a node that does not exist in the file | 32 |

`treatment_effect`: INHIBITS 944 · MODULATES 468 · RESTORES 222 · BYPASSES 115 · ACTIVATES 16 · absent 122.
Modality where present: SMALL_MOLECULE 279 · BEHAVIORAL 96 · SURGERY 70 · GENE_THERAPY 52 · MONOCLONAL_ANTIBODY 49 · CELL_THERAPY 44 · PROTEIN_REPLACEMENT 20 · ANTISENSE_OLIGONUCLEOTIDE 19; absent on 952.

## 11.2 GO structure across diseases

10,500 GO annotations on pathophysiology nodes. **74.0% carry a `modifier`**: DECREASED 2,743 · INCREASED 2,591 · ABNORMAL 1,883 · DYSREGULATED 540 · ABSENT 12.

2,203 distinct GO terms. **1,121 appear in exactly one disease; 1,082 in two or more; 428 in five or more.**

Most shared, i.e. the hub terms: `GO:0006954` inflammatory response (255 diseases) · `GO:0008283` cell population proliferation (187) · `GO:0006915` apoptotic process (139) · `GO:0030198` extracellular matrix organization (129) · `GO:0006979` response to oxidative stress (112) · `GO:0000165` MAPK cascade (86) · `GO:0006914` autophagy (61) · `GO:0007268` chemical synaptic transmission (58).

Of drug→GO annotations: 769 land on hub terms (≥20 diseases), 906 on specific shared terms (2–8 diseases).

**1,059 of 1,855 drug→node links (57.1%) carry direction information on both sides**, i.e. a `treatment_effect` and a GO `modifier`.

## 11.3 What naive cross-disease bridging produces

Method: for each treatment T targeting a node in disease A carrying GO term g, propose T for every other disease B whose pathograph contains g, excluding diseases where T is already listed.

- **Naive: 66,624 candidate (drug, disease) pairs**, 1,043 drugs, 1,548 target diseases.
- Top bridging drugs are Corticosteroids (823), Steroid-Sparing Immunosuppression (685), Hematopoietic Stem Cell Transplantation (664), Adalimumab (606) — i.e. the output is dominated by broadly immunomodulatory agents bridging through hub terms.
- After filters (GO shared by 2–8 diseases; disease names not containing one another; no shared causative gene): **2,979 candidates**, 565 drugs, 738 target diseases. 1,980 of these have direction recorded on both sides. 324 have a target disease carrying a `HUMAN_MODEL_MISMATCH` discussion.

**Ranking the 2,979 by GO information content does not fix it.** Observed at the top of that ranking:

- *Antipsychotic Medications, INHIBITS dopamine secretion, Schizophrenia → Parkinson's Disease.* Direction inverted; antipsychotics cause parkinsonism.
- *Asfotase Alfa, RESTORES alkaline phosphatase activity, Hypophosphatasia → Mabry Syndrome.* Direction inverted; Mabry syndrome features elevated alkaline phosphatase.
- *Autologous HSCT, Peripheral T-Cell Lymphoma → Leptospirosis.* Not plausible.
- *Acute crisis management, Citrullinemia Type I → Carbamoyl Phosphate Synthetase deficiency.* True but near-tautological: both are urea cycle disorders.
- *Triheptanoin, BYPASSES ketone body metabolism, CACT deficiency → Beta-Ketothiolase Deficiency* and *Riboflavin, MADD → Glutaryl-CoA Dehydrogenase Deficiency* are the more plausible end of the same list.

**Conclusion, revised after external review, because the first version of it was wrong.**

The original conclusion read: naive bridging ranks badly, the dominant failure mode is direction inversion, and the signals to fix it are present and unused. Two corrections.

**First, the headline "failures" are not all failures.** *Antipsychotics, INHIBITS dopamine secretion, Schizophrenia → Parkinson's Disease* is a biologically correct mechanistic intersection: antipsychotics do cause drug-induced parkinsonism by that exact mechanism. The bridge found a real relation. What is missing is not a ranking signal but a **relation type**: the schema has no `ADVERSE_EVENT` or `PHENOCOPY` edge, so a known iatrogenic effect can only surface as an apparent therapeutic bridge. The same reading applies to *Asfotase Alfa, Hypophosphatasia → Mabry Syndrome*, where the shared alkaline-phosphatase biology is real and only the therapeutic direction is inverted. This is the fifth instance of the error pattern recorded in §7: structure read as defect before checking.

**Second, the "unused signals" are unused in this extraction, not in the field.** Directionality, information-content weighting, ontology hierarchy and indication constraints are standard components of computational repurposing (DrugMechDB, Hetionet/Rephetio, PrimeKG, DRKG). That naive bridging without them produces hub-driven noise is the starting point of that literature, not a finding.

**What survives:** a characterisation of what DisMech's `target_mechanisms` layer currently supports, and a demonstration that the resource is not yet a repurposing substrate. Four independent reviewers judged this line not fundable as research. It is retained here as measurement, not as a proposal.

**Numeric reconciliation.** §11.1 reports 1,887 drug→node links; §11.3 uses 1,855 as the denominator. The difference is the 32 links whose `target` names a node that does not exist. §11.2 reports 1,531 links landing on GO-bearing nodes and then 769 + 906 = 1,675 in the hub/specific bins; the first counts **links**, the second counts **link-GO annotations**, and a node carrying several GO terms produces several annotations.

`[unverified: one reviewer stated that target_mechanisms was added roughly three months ago and remains sparsely populated with placeholder entries. Not checked against repository history.]`

## 11.4 `discussions` — the declared-unknowns register

**823 discussion items across 365 diseases** (21.1% of the KB). 792 OPEN, 10 RESOLVED, 2 UNDER_DISCUSSION.

| kind | n |
|---|---:|
| KNOWLEDGE_GAP | 542 |
| **HUMAN_MODEL_MISMATCH** | **150** |
| INTERPRETATION | 43 |
| CONTROVERSY | 42 |
| OPEN_QUESTION | 29 |
| EMERGING_HYPOTHESIS | 14 |
| CURATION_TODO | 3 |

**618 proposed experiments** across 454 discussions. 799 items carry `attaches_to` pointers into the pathograph; 669 carry their own evidence.

`HUMAN_MODEL_MISMATCH` is a curator-declared record of where an animal or cellular model diverges from the human disease. Verbatim examples:

> *"Why do maternal-duplication mice reproduce the human beta EEG signature but not the abnormal human NREM-sleep phenotype, and which part of the model is appropriate for preclinical target-engagement studies?"* — 15q11q13 Microduplication Syndrome, with proposed experiment "Harmonized longitudinal human-mouse sleep EEG perturbation study"

> *"Which mechanisms observed after homozygous Tbx1 or Ranbp1 loss remain valid in human cells carrying a heterozygous multigene 22q11.2 deletion?"* — 22q11.2 Deletion Syndrome

`CONTROVERSY` and `INTERPRETATION` items are similarly specific, e.g. whether newborn screening for 3-MCC deficiency prevents enough morbidity to justify its harms, or whether MCCC1 p.Arg385Ser should be treated as a dominant-negative biotin-responsive exception.

### Is the register templated or real content?

**Real content.** 618 proposed experiments carry **616 distinct names** (99.7% unique); the only two repeats occur twice each. All 823 `discussion_id` values are distinct. This is individually written material, not boilerplate emitted per disease.

### Where the gaps attach

1,557 `attaches_to` pointers.

**A first pass resolved them only against `pathophysiology[].name` and reported 390 (25.0%) as dangling. That figure was wrong and is retracted.** `attaches_to` values carry a section prefix and point into many sections, not only the pathograph: among the pointers first flagged, the section tokens were `treatments` 61, `treatment` 48, `genetic` 46, `phenotype`/`phenotypes` 56, `diagnosis` 27, `mechanistic_hypothesis` 25, `biochemical` 20. A pointer such as `genetic#PRNP` is valid and was being resolved against the wrong universe. The tell was visible in the first pass and was not read: fuzzy matching proposed a near-name for only 4 of 422 flagged pointers, which is what happens when the targets are not typos.

**Resolved against every named entity in the same file, 45 of 1,557 pointers (2.9%) do not resolve**, across 33 diseases. Of those 45, most use a section token not present as a top-level list in the file (`progression` 9, `definitions` 6, `animal_models`/`animal_model` 8, `imaging_findings` 2, `epidemiology` 2, `dataset` 2) or address the disease itself via `disease#` (7). Only about five have a close-name match suggesting an actual typo. **The genuine dangling-pointer count is on the order of twenty, not four hundred.**

This is the sixth instance of the error pattern in §7, and the most consequential: four independent reviewers were shown the 390 figure and three of them made it the basis of a recommendation. Any use of that number elsewhere must be corrected.

The 32 dangling `treatments.target_mechanisms.target` names in §11.1 stand: those resolve against `pathophysiology[].name` by schema definition, and the comparison universe was correct.

Of the resolved pointers, gaps land on **574 distinct GO terms**, of which **90 carry gaps in three or more different diseases**.

### A per-term uncertainty rate, and the confound that qualifies it

For GO terms appearing in ≥10 diseases, the share of those diseases where the term also carries a declared gap. Baseline across all such terms: **19.3%**.

| highest | gap/total | rate | | lowest | gap/total | rate |
|---|---:|---:|---|---|---:|---:|
| mitotic spindle organization | 7/10 | 70% | | translation | 1/23 | 4% |
| synaptic vesicle exocytosis | 8/12 | 67% | | Ras protein signal transduction | 1/24 | 4% |
| cerebral cortex development | 14/28 | 50% | | mitochondrial ATP synthesis | 1/27 | 4% |
| neuron migration | 15/31 | 48% | | MAPK cascade | 3/86 | 3% |
| synaptic vesicle cycle | 5/11 | 45% | | Wnt signaling pathway | 1/38 | 3% |
| regulation of membrane potential | 10/23 | 43% | | ossification | 1/38 | 3% |

The pattern is coherent on its face: neurodevelopmental and synaptic processes carry declared uncertainty far more often than metabolic, structural and canonical-signalling processes.

**But it is heavily confounded by curation intensity, and this must not be reported without the confound.** Diseases carrying the high-rate terms have a mean of **1.47** discussions and 65% have at least one, against **0.27** and 11% for the low-rate terms, and a KB-wide baseline of 0.48 and 21%. Mean node count is nearly identical (6.1 vs 5.9), so these are not simply bigger entries — they are entries that attracted more declared uncertainty.

Restricting to the 365 diseases that have any discussion at all, a gradient persists — synaptic vesicle exocytosis 8/8, neuron migration 15/20, cerebral cortex development 14/22, against Wnt 1/5 and MAPK 3/8 — but on small denominators.

**Two readings are compatible with the data and cannot be separated from it.** Either neurodevelopmental rare diseases genuinely carry more unresolved mechanism and the curators recorded that faithfully, or a curation batch covering those diseases was more diligent about writing discussions and the GO term is a proxy for curation attention. Distinguishing them requires an external measure — literature volume per disease, replication density, or time since first description — and has not been attempted.

### `HUMAN_MODEL_MISMATCH` characterised

150 items across **145 diseases**; **120 carry a proposed experiment**.

Model systems named in the prompts and rationales, by mention count: mouse/murine 255 · iPSC or organoid 63 · zebrafish 16 · rat 14 · cell line 13 · Drosophila 5 · C. elegans 2.

Divergence vocabulary: **knockout or null 84 · heterozygosity or gene dosage 43** · explicit species difference 10. The dominant axis is therefore genotype construct rather than species: the model is a homozygous null, the patient is a heterozygote or carries a multigene dosage change.

Verbatim instances:

> *"Which mechanisms observed after homozygous Tbx1 or Ranbp1 loss remain valid in human cells carrying a heterozygous multigene 22q11.2 deletion?"* — 22q11.2 Deletion Syndrome

> *"Do the mitochondrial and oxidative-stress effects observed in two affected fibroblast lines and metabolite-exposed rat cortex preparations operate in..."* — 3-Methylcrotonyl-CoA Carboxylase Deficiency

### Where §11.4 meets §11.3

The failure of naive bridging in §11.3 is that it treats every mechanism term as equally well understood. §11.4 contains the curators' own statement of which terms are not. A bridge running through synaptic vesicle exocytosis and one running through mitochondrial ATP synthesis are not equally trustworthy, and no existing repurposing resource records that difference, because no other resource asks curators to write down what they do not know.

Whether that weighting improves a ranking is **untested**, and its value depends entirely on resolving the confound above.

## 11.5 Prior art that bears directly on 11.1–11.3

**DrugMechDB** — Nature Scientific Data 2023, Su Lab, `sulab.github.io/DrugMechDB`. A manually curated database of drug mechanisms as paths through a knowledge graph: **5,666 mechanistic paths explaining 4,583 indications, 32,249 relationships, 14 biological scales, Biolink Model.** Stated purpose includes serving as *"a benchmark dataset for assessing computational drug repurposing models or a valuable resource for training such models."*

This is the named analog in DisMech's own schema. Any claim of novelty for drug→mechanism→disease path structure must be made against it. What DisMech adds is a per-disease causal graph with GO-bound nodes and directional modifiers, and a rare-disease focus; DrugMechDB is drug-indication-centric and not rare-disease specific. `[unverified: DrugMechDB's rare disease coverage, and whether disease-to-disease bridging over it has been published]`

Also relevant and unexamined: Hetionet/Rephetio, PrimeKG, DRKG, and Every Cure's approach, all of which do mechanism-mediated repurposing at scale.
