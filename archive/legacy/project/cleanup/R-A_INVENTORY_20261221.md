# R-A Repository cleanup inventory (2026-12-21 KST)

## Scope
Read-only baseline inventory prior to creating the cleanup branch; no existing ref, asset, workflow, history, or source deleted or modified. The cleanup is for the transition from research to encyclopedia and production knowledge. This public repository must not receive private packages or private asset payloads.

## Fixed observations
- Main: `176f7f34de2336eb7984c4734e97b6eb156c19f4`.
- PR #140 (open, draft, not merged): `work/enc-encyclopedia-20261206` at `91eb3223c0f6caae359b10de28374e96087c9372`. 376 commits; 1,435 changed paths enumerated via all file-list pages: 931 under project/encyclopedia, 495 under project/research_master, 9 under .github/workflows.
- PR #139 remains open draft at `b1fdd65483eb23b2b881a800eb1466529d427c63`; preserve.
- 149 pre-cleanup branches enumerated: 138 work, 4 research, 2 docs, 1 main, 1 archive, 1 backup, 2 other.
- Compared names to `project/encyclopedia/SOURCE_LOCK.json` at PR #140 HEAD: all 147 pinned names present, none missing; 2 additional refs are the encyclopedia work branch and the pre-migration archive. The pinned SHAs below are historical values, not a fresh resolution of each current branch tip. This is not proof of current ancestry or byte-level recovery.
- No deletions approved by this audit: 0/149. The new cleanup branch is outside the original census.

## Preservation / retirement decisions
| Scope | Initial decision |
| --- | --- |
| Main, active encyclopedia, pre-migration archive, backup, legacy PR | Preserve |
| 147 locked branch names | Retain until pinned commits, referenced blobs and restore reachability are independently secured |
| Encyclopedia and research master | Keep canonical data, indexes, evidence, final audits and residual ledgers |
| 3-H final combined DB | Published verification specifies 3-F seventh full compressed SQLite + final 3-F delta + 3-G four deltas; preserve packages and verify availability before removing preceding copies |
| 3-I integrated review | Preserve separately; documented 163,773 addresses with different evidence statuses; not merged into canonical DB |
| 4/5 later encyclopedia and production knowledge | Verify current packaged deliverables, source dependencies and authorized visibility separately; public PR file inventory alone does not demonstrate complete migration |
| harness/ and src/mcfr/ | Retire active research usage only after classifying dependencies; preserve history/verification scripts |
| .github/workflows/harness-upstream-watch.yml | Candidate for stopping schedule (09:17 KST); do not change until retirement PR |
| harness CI, legacy workflows, encyclopedia workflows | Review triggers and dependencies; retain any final restoration/verification functions |
| README.md, AGENTS.md, project/STATUS.md | Update in a later approved retirement PR with encyclopedia-first entrypoint |
| Git history | No rewrite/force push; preserve fixed SHA and evidence paths |

## Branch inventory and historical locks
| Branch | Historical lock SHA | Initial disposition |
| --- | --- | --- |
| `archive/encyclopedia-pre-migration-cleanup-20261212` | — | Existing archive: preserve |
| `backup/english-commit-history-2026-11-12` | `b64064ef80419b38633e6c085902fe85e5a51ac6` | SOURCE_LOCK: preserve until pin reachability verified |
| `docs/readme-new-chat-harness-prompt-20261120` | `b7dffee33ffa500cf41dbdc723640e1056988115` | SOURCE_LOCK: preserve until pin reachability verified |
| `docs/tex03-exclude-official-jar-attestation-20261113` | `03917a6ae02b44b0ef57f52ab87443470eeabff9` | SOURCE_LOCK: preserve until pin reachability verified |
| `main` | `176f7f34de2336eb7984c4734e97b6eb156c19f4` | SOURCE_LOCK: preserve until pin reachability verified |
| `research/tex03-r001-metal-20261113` | `6ec8030c9bd4a7affb0025e2682bbaeff0772ee0` | SOURCE_LOCK: preserve until pin reachability verified |
| `research/tex03-r002-static-uv-20261113` | `cd6ab5cc4e254916a433b8eef32288f00a1d3fed` | SOURCE_LOCK: preserve until pin reachability verified |
| `research/tex03-r003-user-assets-20261113` | `64e6711e548b897074d41b5baec84f948a51c6c0` | SOURCE_LOCK: preserve until pin reachability verified |
| `research/tex03-r004-63-static-state-face-mapping-20261113` | `e4d487847875a7b29345362b340a5b27e5a46b97` | SOURCE_LOCK: preserve until pin reachability verified |
| `tex05-policy-no-official-auth-20261113` | `df642c9271b73daea310a5d8a89daa712bd9f4d3` | SOURCE_LOCK: preserve until pin reachability verified |
| `tex05-r004-static-resources-20261113` | `fe8f2e9b79b130be7200e7578bcf70c42e146bf5` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/enc-encyclopedia-20261206` | — | Active encyclopedia PR: preserve |
| `work/harness-audit-fixes-234-20261120` | `5def7b099d12264af0adcd5cf1ff5a2694f994a5` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/harness-h0-h1-foundation-20261119` | `61aa2c3a9cb2029b453999935d10672cc14c1c06` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int3-af-402-vs-403-audit-20261121` | `6da5279152e12de71016c1be73f7ba032db9f91e` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int3-chair-blockstate-orientation-20261121` | `f4ba6019a26c47f65ca2bfdff2417da61c425c47` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int3-client-chair-runtime-fixture-20261121` | `27c78310c9e8712a5d618473c09d484f7fc826e2` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int3-geometry-visual-evidence-20261121` | `a0ad28019b4926be7f02890f4a6d43936b0dec2a` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int3-geometry-visual-review-20261121` | `a92d09256528a1a1ff8b8177f738a247f70cbdd5` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int3-knowledge-db-foundation-20261121` | `974f88d0a3825ec58843aa5bca3a9b4b1a9c74de` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int3-runtime-isolated-visual-20261121` | `b9e2772105183bed33c12d495d140b6e309f6f3b` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int3-semantic-evidence-20261121` | `5499714a1067d6cbe1fd41eab6da0d2bb78cec9f` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int3-textured-chair-source-audit-20261121` | `c67324b4e678b5cf2afcecd5f9d610485c3ed9b5` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-a-112-exception-disposition-20261122` | `486e67848448cb5fd18d08d0690a75a305e1621f` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-a-model-parent-ledger-20261122` | `74d97e3346e357895169a77d3dd7d094abb1fc10` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-af-variant3-actual-texture-audit-20261121` | `d3a940044993b1753ea3edce5516862960dcf8a6` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-af-variant3-real-client-20261121` | `f30d8bac30cd8e4361582d4d9c4b53d7ce0d11a7` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-b-element-face-provenance-20261122` | `9c9d1b8295f1aae8aa8c5cf3bd6b21b03ba68579` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-bed-uv-face-expansion-20261122` | `b72c6f6685f72fd385789153df6bbc8de3cc1a3f` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-c-png-slot-exceptions-20261122` | `ca16080e352c7ba898adf50b4482776eb0481dc5` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-chair-45-to-f2-provenance-20261121` | `7c386b9686b0c8f37628c73759b5779c89b4229e` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-d-state-option-source-20261122` | `936edf8d44bb7c9bc9ee6c04dea771fd265666f8` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-e-62cases-74apps-21findings-20261122` | `ad82d1050008cd91f2f5036a766e0281bf19f5de` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f2-four-missing-case-native-f2-20261122` | `b09f45526e27dc8037bb6bb6ecdb0dd3676785ce` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f3-seven-mod-states-real-f2-20261122` | `385b5e9aed7226149a530bd02564163ac2d8667f` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f4-chair-bench-couch-pot-native-f2-20261122` | `d6e3a03f2970a5702e10ab6ef9f5a7672f868cb0` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f5-two-property-state-diagnostics-20261122` | `5801a3b0532dd53ce028407f1d7e59ae856f1ef4` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f6-source-conditions-chair-couch-20261122` | `baea56af141f8473f71d3ed8dc4727212225cbd7` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f7-af-variant3-bench-hc-vanilla-parent-20261122` | `94393cb25e7fb7390092bf940f3ea01cbdd18ed9` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f8-s22-official-vanilla-cube-parent-20261122` | `a0c64525f7045d842cfe4593d1b0c484c8e23f79` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f9-macaw-five-native-f2-20261122` | `a2c9962e7c2be1ec8290ae37c08019de68f0cb9d` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f10-macaw-five-connected-source-f2-20261123` | `94aeeb9030b568fb8df7e09bb008b0f4f0ccd3df` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f11-vanilla-five-native-f2-20261123` | `4f7c082974f96deb1470d00bc452fca50fd2bc16` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f11b-vanilla-multipart-five-f2-20261123` | `f65ae2bcd380b14afacd097b28a8605647f26024` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f11c-vanilla-cauldron-lantern-pot-f2-20261123` | `384f71074353c06418c57aa984a88b825bfa08db` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f11d-vanilla-white-bed-special-f2-20261123` | `7cf6b8155225a0c643970c303c9e711438a59a8f` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f11e-r06-macaw-sink-temporal-f2-20261123` | `17281a746f6669984cc17abae423b723f755f65d` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f11f-ci-environment-five-regressions-20261123` | `80a91857cd2bd2447930a71e463691de7f184bcf` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f11f-r08-af-fabric-source-build-pair-20261123` | `ef4f6729698b29d7bab473b07efe9294afc0018e` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f70-modeling-contract-review-20261124` | `6def8c07e1cda031286f73a9fcec26b4e848679d` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-f-70-real-f2-artifact-audit-20261122` | `c5c490544b78ad3f7eafb025abe8516655b869e2` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-g1-cross-layer-source-scope-gates-20261123` | `2c04bd7bf4fce939d0a95f7cadd954d451735df8` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-g2-exception-dispositions-crossjoins-20261123` | `1ac1c4c1becd30d2ba07a63d159cd0f44a0f66f1` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-g3-source-exception-reachability-20261123` | `fb6185d2b5374245d89fc7d0af74d1bafb5837d9` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-g4-hc-six-base-parent-chain-audit-20261123` | `13e1b8bc3af28bb2d3d353cfec3786e1707673f8` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-g5-four-populations-final-scoped-dispositions-20261123` | `53cd969e002794542cce2d3400d1f1e3bba62e53` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h1-independent-eight-exit-gates-20261123` | `07f54b5995d4d7615d17781acf720c7b5d1e93cc` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h2-ci-five-workflow-integration-20261123` | `6883387f24d24f4e8e7215dcc9e95878e9da8991` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h3-f70-original-20-archives-91-png-audit-20261123` | `a982c62393052add9ad8e0e7e3ba10fd7121eb2c` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h03-h05-f70-case-triage-20261124` | `5f0eee2561745c5b9399bb36b07336025013db72` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h03-h05-p0p1p2-f70-reopen-selective-20261124` | `cd6ef6fe2d5ffe66517685c75cf88fa3e4e14c2f` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h4-h06-ci-full-suite-independent-20261123` | `2f514002d97b755a6fd5795d90a45737426ba140` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h5-independent-8gate-reassessment-20261123` | `cd7866c1972042679390e885cbcdea21d5da457f` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h6-original-case-log-and-capture-provenance-20261123` | `4e38364ed6bb8aeb6102f30b8139513699c0d98f` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h7-six-risk-stage-source-replay-20261123` | `555c3bfee0440c6f7b01091d5e02b8ee7cd58130` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h8-r03-player-item-neighbor-fabric-20261123` | `d0c46f40ba5156cedecef3808fc32d9fa14ee22a` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h9-hc-bed-occupied-model-uv-delta-20261123` | `f7949cad49bf777cbebfcf93a7b225b812e2b216` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h10-hc-bed-occupied-real-f2-20261123` | `b79bf054c22f1c796666853d72ff76d75d6a7252` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h11-af-chair-variant3-uv-texel-source-20261123` | `afd94e01b58708371da60b1c7b89a54343af5601` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h12-af-north-variant1-v3-same-camera-f2-20261123` | `9bf339adb1d67f210f5759dfd95a281e717ac42a` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h12-af-variant-samepose-native-f2-20261123` | `811d7c48d981cc2e88af71fabf859d8b957014d9` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h13-int3-chair-camera-input-recovery-20261123` | `052d5dbabe91704c6fe65ca32da31e7333f6fa7e` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h14-af-backrest-camera-facing-uv-source-f2-20261124` | `fdadfd765cfd3262270a3ef764e9fd6085114158` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h15-af-opposing-camera-native-f2-20261124` | `ddb368f38bfed18f51e43554362ae1b9e7e10c4a` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h16-af-one-texel-intervention-f2-20261124` | `8e9ef8f678f2fe01b02e4f2cb323d1fc8b2909e2` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h17-af-drawer-parent-face-uv-texel-source-20261124` | `2552cb59ea04763f3b9a7e369ec7c97d4555027a` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h18-v11-vanilla-bed-renderer-bytecode-20261124` | `995b508f7f0b76cf1be791de0d47e77f01f70648` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h19-v11-bed-blockentitytype-registry-opcode-20261124` | `60837ead604fb605d7cba32968b77de10249acd7` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h20-v11-bed-model-mesh-uv-20261124` | `015a839577b6d36b37f1750be5a44b8ab8bc9590` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h21-af16-release-source-uv-20261124` | `08472c8a149edee0cfbee6fe9cdff7f1b4e33e63` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h22-hc-macaw12-original-source-20261124` | `6faf00547f05f0d8a22abe8265920f0dd468318c` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h23-r06-water-animation-control-20261124` | `07925fbee8758e64bbbfc532587eb035821c6c3a` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h24-crossmod-oak-table-source-20261124` | `a6e7b82399c2d412d155f8f29db94c177e01e1b9` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h25-adorn-761-source-audit-20261124` | `388e45b95c8f1f08710fad7b68c7b848ed64b916` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h26-adorn-vanilla-uv-source-20261124` | `d28e9c198b9e636b6fcb4922a8d3f9220e2be39a` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-h27-adorn-original-rotation-quad-preflight-20261124` | `50ca85307cdd372d28652ce3b3341266ca85279e` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-handcrafted-bed-foot-head-real-f2-20261122` | `d6c9d768e82610840448e5a49db8688d7ff7d528` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-macaw-kitchen-real-f2-20261122` | `90bd27117a6555255ec0ba51a63066fc02d41df1` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-macaw-linked-table-shelf-f2-20261122` | `c8d5e7de99b6c377f0e084a229e29fc75e1007be` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-macaw-table-neighbor-transitions-20261122` | `655a29154a5ae097a02cb9f059f3e293a5ce341c` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-modeling-h03-h05-scoped-exit-20261125` | `83e310f58f55eb8bae91c1820a83635c800a8177` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-nonchair-source-crosscheck-20261121` | `f5c983dffb534e4225beaf6e04a1cd9bddacd75b` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-occupied-bed-exterior-uv-20261122` | `6337db9cf1278bf1e93bec2235029c0a317963cf` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-official-scope-execution-plan-20261122` | `10d205c6fba019c15fed30fde6f4015ca99fb69c` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-original-48-parent-gap-audit-20261121` | `5bd4f9c931780dadc62300f555157d407608e2da` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-original-d-f-gate-closure-audit-20261124` | `7d0f7592520fa1a1f35b196391edda25de3e8499` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-parent-48-blockstate-reachability-20261121` | `02a67e9e62f770dbb24b0f5d097996ea201cfe5f` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-player-shelf-and-bed-sleep-20261122` | `a71a505c5214d5371c37b40735dbe381f8d71a5c` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int4-remaining-f2-shelf-bed-20261122` | `1073775b77abf63ef932256688955567b9203c45` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-a-chair-part-geometry-semantic-audit-20261125` | `449558482330f016f2c1c9637eba1a58179b5150` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b2-direct-original-f2-human-scene-review-20261125` | `25a959e17eb7a04244bbd82391cda98aac3af4aa` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b2-original-f2-image-reopen-20261125` | `957b2b3a6f3db2b1087cc72b5458cf09b819d2d8` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b3-element-texture-semantic-triage-20261125` | `51f1fa18d218bb076af93eaa457c65f5927de272` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b4-af-tucked-slab-control-20261125` | `d055d1dcacab751330cfe49d8b33224759484d76` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b5-af-element4-ephemeral-removal-f2-20261125` | `798071fbba77f5e4c7ad503335afbe72463eea5e` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b6-45-element-causal-evidence-ledger-20261125` | `83d48db20b5da3626944adabcd77d62aa912b403` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b7-af121-element4-isolated-child-native-f2-20261125` | `26784200843b9ad50b7cc105a0df2bff0ec14608` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b8-hc11210-cushion-element12-f2-20261125` | `d97281f43a60a6fd29715dd160969ceb3ac6d635` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b9-af121-backrest-element7-native-f2-20261125` | `576f3d76690a014421384ab001485976922a2979` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b10-af121-backrest-element8-native-f2-20261125` | `e839ac43abcdf6dce6607f512bbd0d4e7c7adc3e` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b11-af121-backrest-element9-native-f2-20261125` | `bd9e389617497193d9cc5d907a83f078e930c056` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b12-af123-backrest-element7-native-f2-20261125` | `7165a3d6934276947ec0154b886477466e9b6f94` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b13-af123-backrest-element8-native-f2-20261125` | `aa2f71fc82b08d051c00ce35e6b7aecedef722c9` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b14-af123-backrest-element9-native-f2-20261125` | `b026233f61b5d9231aa9bdf988dd3d5f526bf673` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b15-af123-six-original-elements-batch-f2-20261125` | `886dceab0a9b56f066605df3d413ff9cdb246d04` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b16-af121-six-original-elements-batch-f2-20261125` | `646c26c4e9d115556eb0c3db295eb69147ee683c` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b17-hc11210-twelve-elements-batch-f2-20261125` | `e10e59f23443ace1d9ab2448a61067d81cb1de44` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b18-macaw12-source-elements-batch-f2-20261125` | `d1bf76be3178e9968c9b8b5362d0dfc4994e2d84` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b19-four-unresolved-sources-four-view-real-f2-20261126` | `bfa45e758db7c814cf76d99fd1f6b576f8563dc2` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b20-af-reversed-x-source5-3session-f2-20261126` | `ddd22cb579ceb7fc5b6219896d97c21e56c7daa4` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b21-af-source5-isolation-positive6-four-view-f2-20261126` | `9939eb47419491194d6dcd56eb20f0196beee5ca` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b22-af-source5-source6-pair-overlap-f2-20261126` | `9ca2e9c7719a84f9f71c63b720cc41b01d4d4021` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b23-b24-multigroup-full45-role-batch-f2-20261126` | `f15e192cb5161036a071ccc0da23f5610c244964` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b25-eight-leg-dropout-context-source5-batch-f2-20261126` | `360a1603747aa17367ab6124a8109ed647a06931` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b28-b29-b25-artifact-full45-cross-audit-20261126` | `03447d5769cd04e3214abbab0914f360d811a8c7` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b31-b32-b33-original21-texture-conditional-audit-20261126` | `492a146bd2b70b9e6c0c7346088570f4a0378c29` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/int5-b-chair-visual-evidence-bridge-20261125` | `25a959e17eb7a04244bbd82391cda98aac3af4aa` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/integration-int0-int1-20261121` | `a3bb8b5a656972aa315c1a7c3bcf25753313ac6c` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/integration-int2-blockstate-enumeration-20261121` | `d47b8dceb63a07e799b11835c6cf14066b5ae817` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/integration-int2-comparison-recheck-20261121` | `3534eb71091a462d90876a026424a46c3d2cf2ce` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/integration-int2-full-face-links-20261121` | `98c29aa824d5192c786adc8255f9287958163db3` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/integration-int2-mod-geometry-20261121` | `865cec218f482a79628f2c4398f1479638b46e4b` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/integration-int2-mod-texture-uv-20261121` | `de214b01e5712a6242abc3bcbe6df210294a6aa2` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/integration-int2-model-structure-20261121` | `9719e4e660177a2273334b51599defe6371a198a` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/integration-int2-rotation-aabb-20261121` | `c2aef633fd74214e8e9d729fd7ab4f6ffcd44e85` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/integration-int2-source-audit-20261121` | `dfb8bc4d86fafaf188f250906135cbf292f819aa` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/readme-folder-map-20261120` | `f26b210d05794ea46f4107f06d11a355a86b0339` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/readme-folder-tree-20261120` | `c93c2bb4ec8fc113ef598de094bc5d5ac9606386` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/readme-refresh-20261120` | `e2188f1c621974145f21ebb74ed56f1cb2e02224` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/tex10-exclude-official-auth-20261113` | `34e23ab7ea880044200fd59ed4ef5e0f5317b646` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/tex10-r002-static-foliage-20261113` | `87317f0d2bb6c52b44e9ee1fe8a7af44610ddbc7` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/tex10-r003-source-provenance-20261113` | `4c24072fb60cfb7db02494686808e1f504eafa54` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/tex10-r004-colormap-20261113` | `57e7bd4b4fbc7a02f54d556e893be81ed83cd185` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/tv001-offline-render-pilot-20261127` | `b1fdd65483eb23b2b881a800eb1466529d427c63` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/v52-1-2-A-source-20261114` | `fa4437dfb04b17dd36623944c198d53eecbcba7a` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/v53-1-2-A-full-P1-20261114` | `5923f25b259f1dfe72ba2d0927b527b2976059d7` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/v54-1-2-A-blockstate-source-audit-20261114` | `a245d8aa9b0b4f0261c08c91256b86964842e1a8` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/v55-1-2-A-sourceUV-20261114` | `20900eef89999c97c7e24b547e6f8a2cddb79f69` | SOURCE_LOCK: preserve until pin reachability verified |
| `work/v56-1-2-A-remaining-texture-sources-20261114` | `72ddc53248311a8bae3c86657b3e9d219f0234fb` | SOURCE_LOCK: preserve until pin reachability verified |

## Next gate R-B
1. Confirm actual recoverable source packages and current 4/5 output dependencies; do not publish private data.
2. Compare current ref heads to historical lock SHAs and determine a stable preservation mechanism before any ref deletion.
3. Determine active workflow dependencies and separate new research automation from read-only DB recovery and verification.
4. Stage proposed changes through separate branch/PR. No direct main mutation.

## Limitations
Branch names, PR changed file paths, and existing source documents were actually read through GitHub. No full repository tree or every historical file byte was downloaded. Direct Git access returned a certificate verification error; no TLS bypass was used. No fresh SQLite restore or branch ancestry audit performed. The prior 3-H restore is a documented result, not rerun in R-A. The repository's V2 STATUS.json is an older active research workflow and does not alone measure current 4/5 completion.
