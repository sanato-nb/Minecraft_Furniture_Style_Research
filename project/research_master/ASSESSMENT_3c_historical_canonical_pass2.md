# 3-C historical exact-repeat scan and canonical address map

## Scope and result

Bulk19 identification remains frozen at 3,651,774 identified and 163,773 deferred, out of 3,815,547 positions. No new identification or modification of original research.

This pass reads the exact Bulk11 original extraction database (SHA-256 f3e8eb0a90dc54b7c23dbe06273e8d49e50b5b2343ef478534793c70a9ede2e9). The historic relation assignment expansion included non-provisional roles; only V/C/R/K addresses were used. Checked 3,051,596 tabular and 175,410 JSON positions: 3,227,006 total, matching the Bulk11 audited identified population. Intersection with all 276,486 verified Bulk13–19 delta positions and 163,773 deferred positions was zero. Together with the previous 3-C pass, within-cohort address coverage is 3,503,492 / 3,651,774 (95.9395%, rounded). Bulk12's 148,282 positions and comparisons across the two cohorts remain open. This is not full 3-C completion or a complete Bulk19 reconstruction.

Historic literal groups require identical contract-local subject key, status, field/pointer, role, data type, source format, stage, original typed value and retained evidence. Where no per-cell evidence JSON is stored, require the same source/section/blob and byte-identical entire original record plus exact column or pointer. The actual JSON scan cached original record digests; all candidate members were independently compared directly to their representative, including full original records when required. Distinct evidence is preserved; conflicting literal scopes and ambiguous assignments are excluded. No semantic merging.

| Cohort | Positions checked | Repeat groups | Members | Redundant stored relations |
|---|---:|---:|---:|---:|
| 1–11 | 3,227,006 | 17,750 | 41,356 | 23,606 |
| 13–19 | 276,486 | 3,301 | 10,318 | 7,017 |
| Total | 3,503,492 | 21,051 | 51,674 | 30,623 |

The canonical address map represents one logical relation per strict group while retaining every original address, source and evidence in the existing source database/increments. It is a reversible sidecar map, not a destructive deduplication or replacement master database. Full-field/value/evidence equality was checked for every 51,674 member positions. SQLite integrity ok; FK violations, duplicate member addresses, held overlap, representative membership errors, original addresses deleted all zero. No cross-contract or cross-cohort equivalence claimed.

## Private checkpoint

MC_3C_Historical_Canonical_Pass2.zip (12,461,990 bytes), SHA-256 3b6c42293e21577fbad4f39448ab440e1b8ff497a046ae91b5d34d56204b170e. ZIP and internal checksums verified.

- historical_3c_candidates.sqlite SHA-256 1d070200dd9805173b26ae98984b891747f6281199fc568f977d39ddbe4361c1
- 3c_canonical_address_map.sqlite SHA-256 d411cc676c7abe2f53bde095c56d7506b6257ddab22ccb0c510c08b3a53648bb
- aggregate audits, scan/verification scripts, execution logs, reproduction instructions and checksums.
- Unified script syntax checked; actual scan resumed using per-record JSON hash cache after interrupting the repeated full-record hash query. Full unified replay not claimed.
- Original extraction DB and first-pass private package must be retained. Runtime SQLite 3.46.1; exact Bulk19 requires 3.55.0 and remaining Bulk12 replay. No full master integrity check claimed.

3-C remains partial. No 3-D or later stage started. Original research, official encyclopedia and main unchanged.
