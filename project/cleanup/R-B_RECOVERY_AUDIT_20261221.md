# R-B Recovery-dependency and preservation audit (2026-12-21 KST)

## Decision
Preservation dependencies are identified. This is not deletion approval. R-C may prepare retirement of active research automation without deleting research evidence, recovery code, or refs. R-E must separately establish durable reachability for all locked commit SHAs before branch removal; R-G must run final independent DB restoration.

## Executed checks
- GitHub commit comparison of all 147 historical SOURCE_LOCK branch names against their pinned SHAs: 147 identical, 0 changed, 0 failed. No branch deletion; this does not establish redundancy against main.
- 21 outer ZIP archives acquired as local read-only inputs, CRC checked; 8 nested archives in final integration archive also CRC checked. 896 listed ZIP member checksums directly matched, zero mismatch. Two decoded SQLite checksums additionally matched (3-F seventh and 4-C). Two entries for 3-F completed output SQLite and its compressed form are generated artifacts absent from the delta package; not treated as failed member hashes and not yet reproduced in this audit.
- Final 3-H recovery dependencies: 3-F seventh full compressed SQLite checksum verified after decoding, 3-H final audit archive checksum/list verified, self-contained nested 3-F final delta and 3-G four deltas present; prior documented full restoration 6/6. Full new restoration deferred to R-G.
- 3-I separately restored SQLite: integrity ok, FK errors 0, 163,773 address rows. Keep combined query code as well as the independent review archive.
- 3-0: 148,183 deferred addresses documented in existing audit. The separate export folder returned not found. An independent organization DB backup folder remained accessible; all four remote backup ZIP metadata SHA-256 values matched its historical manifest; restoration code and manifest listed. No raw backup download or new DB reconstruction performed. Preserve this backup and audit; do not assume the unavailable export folder can be deleted or restored directly.
- 4-J encyclopedia: baseline plus seven referenced modules actually assembled; baseline 294 checksums and new output 312 checksums matched, with zero mismatch. No new browser-render test or game runtime test performed.
- 5-G production guide: six source modules verified and actually rebuilt; all six SQLite inputs passed integrity/FK checks; 9 dependency hashes matched. Rebuilt 5-G physical SQLite hash differs from original, but SQL schema and full row multisets for all 19 tables / 3,269 rows are identical; verification JSON identical. 9 types, 22 methods, 45 rules, 474 method-rule links; no actual in-game validation.

## Required preservation groups (private locators omitted)
| Group | Required recovery set | Disposition |
| --- | --- | --- |
| 3-H final integration | full 3-F seventh DB + final 3-H audit archive with included delta chain | retain both |
| 3-I review | integrated review archive + combined query archive | retain both |
| 3-0 deferred | organization audit and four-piece independent DB backup, restore code, manifest | retain; separate exports currently not accessible |
| 4-J | 10-D base + complete 4-C through 4-I modules + 4-J patch | retain all nine |
| 5-G | 5-A through 5-F source modules + 5-G integration guide | retain all seven |
| Source evidence | locked refs and blobs, PR #139 and #140, archive and backup | retain until independent reachability proof |
| 3-D historical intermediate checkpoints | not required inputs to the identified final DB restore chain | candidates only; unique provenance and backup comparison pending |

## Scope restrictions
Public repository contains audit counts but no private bytes or private storage locators. No workflows disabled, no history changed, no existing paths or branches deleted. Do not infer complete source evidence redundancy from recovery of final DB alone. Continue with R-C proposed retirement changes in the cleanup PR; do not remove the read-only restore/verification capability.
