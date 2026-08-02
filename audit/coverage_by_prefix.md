# Reference-check coverage by identifier prefix

DisMech commit `539b85edecb88e502c2cb9a4a7a60258b2e3a14d`  
Files audited: 1730/1730  
Reference/snippet pairs: **87052**

Computed with DisMech's own `CachedReferenceIndex` and `check_pair`,
so VERIFIED means what it means in their CI.

## Headline

- Verified against cached text: **81907/87052** (94.1%)
- Skipped by prefix: **5140** (5.9%)
- Not cached locally: **5** (0.0%)
- Snippet not found in cached text: **0** (0.0%)

**Never substring-checked (skipped + not cached): 5145/87052 = 5.9%, 95% CI 5.8%-6.1%**

## By prefix

| prefix | total | verified | skipped by prefix | not cached | mismatch | never checked | in skip_prefixes |
|---|---:|---:|---:|---:|---:|---:|:---:|
| `pmid` | 72510 | 72510 | 0 | 0 | 0 | 0 (0.0%) | no |
| `orpha` | 7192 | 7192 | 0 | 0 | 0 | 0 (0.0%) | no |
| `doi` | 5047 | 0 | 5047 | 0 | 0 | 5047 (100.0%) | yes |
| `clinicaltrials` | 984 | 984 | 0 | 0 | 0 | 0 (0.0%) | no |
| `url` | 587 | 582 | 0 | 5 | 0 | 5 (0.9%) | no |
| `cggv` | 523 | 523 | 0 | 0 | 0 | 0 (0.0%) | no |
| `geo` | 87 | 0 | 87 | 0 | 0 | 87 (100.0%) | yes |
| `ncit` | 29 | 29 | 0 | 0 | 0 | 0 (0.0%) | no |
| `civic_assertion` | 26 | 26 | 0 | 0 | 0 | 0 (0.0%) | no |
| `ppr` | 24 | 24 | 0 | 0 | 0 | 0 (0.0%) | no |
| `https` | 18 | 18 | 0 | 0 | 0 | 0 (0.0%) | no |
| `civic_eid` | 13 | 13 | 0 | 0 | 0 | 0 (0.0%) | no |
| `metabolights` | 6 | 0 | 6 | 0 | 0 | 6 (100.0%) | yes |
| `cgds` | 5 | 5 | 0 | 0 | 0 | 0 (0.0%) | no |
| `(none)` | 1 | 1 | 0 | 0 | 0 | 0 (0.0%) | no |

## Reading this table

Two distinct mechanisms remove a pair from checking:

1. `SKIPPED_PREFIX` — the prefix is listed in `conf/reference_validator_config.yaml`.
   Deliberate, documented, and applies to dataset accessions plus DOI.
2. `NOT_CACHED` — the prefix is *not* skipped, so a check is attempted, but no
   body exists in `references_cache/`. With `unknown_prefix_severity: WARNING`
   this does not fail CI. Any prefix with a high `not cached` count and
   `in skip_prefixes: no` is escaping validation by this second route.

A mismatch is not an error verdict about the science: it means the snippet text
was not found as a substring of the cached body, which can also indicate a stale
or wrong cache entry.
