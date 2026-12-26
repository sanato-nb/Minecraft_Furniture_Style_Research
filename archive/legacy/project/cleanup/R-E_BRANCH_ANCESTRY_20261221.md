# R-E Historical branch ancestry preservation (2026-12-21 KST)

## Executed work
- Enumerated 150 current branches before creating an archive anchor (149 pre-cleanup + cleanup branch). All 147 SOURCE_LOCK branch names still resolve to their original fixed SHAs. No missing or changed refs.
- Compared all 147 exact SHAs against main: 20 behind, 1 identical (main), 124 ahead, 2 diverged. Thus 126 pins are not contained in main.
- Compared those 126 against the longest historical integration tip (PR #138 head): 117 ancestors, 1 identical, 8 diverged.
- Created dedicated archive branch `archive/research-source-pins-20261221` at `22cba3ae9b599a02751e9f750f5bac0c4ae95bf5`. Its first parent is the pre-migration archive head, with 9 additional parents (the integration tip and 8 independent tips). The tree is byte-identical to the existing archive tree. This is an ancestry-only retention anchor, **not** a content merge or integration approval. No private payload uploaded.
- Independently compared all 147 fixed SHAs against the anchor commit: 147 behind, 0 ahead, exact merge-base SHA equals the corresponding locked SHA in all 147 cases. The remote branch points at the expected anchor and has 10 parents.

## Open PR and deletion gate
Enumerated both pages of open PRs: 124 open, 123 draft. 124 of the 147 pinned branch names are used as head or base, including main. Of the 23 remaining pinned names, 21 have ancestry preservation and no open PR reference (20 in main, 1 in integration tip); 2 independent backup/documentation refs are kept by policy. No current refs have been deleted. After anchor creation repository has 151 branches. Closing a stacked PR or removing a branch can alter GitHub PR state; do not silently close/rebase any PR. Some old restoration code resolves named refs, so name-deletion candidates require consumer path review and the R-G recovery gate. For a future reader, fetch the archive branch and resolve original fixed SHAs directly; the original name and SHA mapping below remains authoritative. Example (not executed locally): `git fetch origin archive/research-source-pins-20261221`, then `git cat-file -e <fixed-sha>^{commit}`.

## Classification
- retain independent backup: 1
- retain independent documentation: 1
- candidate after consumer-path gate: 21
- retain main: 1
- hold open PR: 123

## Full per-ref audit
| Historical ref | Fixed SHA | vs main | vs integration tip | vs anchor | Open PR head/base | Disposition |
| --- | --- | --- | --- | --- | --- | --- |
| `backup/english-commit-history-2026-11-12` | `b64064ef80419b38633e6c085902fe85e5a51ac6` | diverged | diverged | behind | — | retain independent backup |
| `docs/readme-new-chat-harness-prompt-20261120` | `b7dffee33ffa500cf41dbdc723640e1056988115` | diverged | diverged | behind | — | retain independent documentation |
| `docs/tex03-exclude-official-jar-attestation-20261113` | `03917a6ae02b44b0ef57f52ab87443470eeabff9` | behind | — | behind | — | candidate after consumer-path gate |
| `main` | `176f7f34de2336eb7984c4734e97b6eb156c19f4` | identical | — | behind | #141, #140, #139, #18, #17 | retain main |
| `research/tex03-r001-metal-20261113` | `6ec8030c9bd4a7affb0025e2682bbaeff0772ee0` | behind | — | behind | — | candidate after consumer-path gate |
| `research/tex03-r002-static-uv-20261113` | `cd6ab5cc4e254916a433b8eef32288f00a1d3fed` | behind | — | behind | — | candidate after consumer-path gate |
| `research/tex03-r003-user-assets-20261113` | `64e6711e548b897074d41b5baec84f948a51c6c0` | behind | — | behind | — | candidate after consumer-path gate |
| `research/tex03-r004-63-static-state-face-mapping-20261113` | `e4d487847875a7b29345362b340a5b27e5a46b97` | behind | — | behind | — | candidate after consumer-path gate |
| `tex05-policy-no-official-auth-20261113` | `df642c9271b73daea310a5d8a89daa712bd9f4d3` | behind | — | behind | — | candidate after consumer-path gate |
| `tex05-r004-static-resources-20261113` | `fe8f2e9b79b130be7200e7578bcf70c42e146bf5` | behind | — | behind | — | candidate after consumer-path gate |
| `work/harness-audit-fixes-234-20261120` | `5def7b099d12264af0adcd5cf1ff5a2694f994a5` | ahead | diverged | behind | #17 | hold open PR |
| `work/harness-h0-h1-foundation-20261119` | `61aa2c3a9cb2029b453999935d10672cc14c1c06` | behind | — | behind | — | candidate after consumer-path gate |
| `work/int3-af-402-vs-403-audit-20261121` | `6da5279152e12de71016c1be73f7ba032db9f91e` | ahead | behind | behind | #36, #35 | hold open PR |
| `work/int3-chair-blockstate-orientation-20261121` | `f4ba6019a26c47f65ca2bfdff2417da61c425c47` | ahead | behind | behind | #33, #32 | hold open PR |
| `work/int3-client-chair-runtime-fixture-20261121` | `27c78310c9e8712a5d618473c09d484f7fc826e2` | ahead | behind | behind | #33 | hold open PR |
| `work/int3-geometry-visual-evidence-20261121` | `a0ad28019b4926be7f02890f4a6d43936b0dec2a` | ahead | behind | behind | #31, #30 | hold open PR |
| `work/int3-geometry-visual-review-20261121` | `a92d09256528a1a1ff8b8177f738a247f70cbdd5` | ahead | diverged | behind | #30, #29 | hold open PR |
| `work/int3-knowledge-db-foundation-20261121` | `974f88d0a3825ec58843aa5bca3a9b4b1a9c74de` | ahead | behind | behind | #28, #27 | hold open PR |
| `work/int3-runtime-isolated-visual-20261121` | `b9e2772105183bed33c12d495d140b6e309f6f3b` | ahead | behind | behind | #35 | hold open PR |
| `work/int3-semantic-evidence-20261121` | `5499714a1067d6cbe1fd41eab6da0d2bb78cec9f` | ahead | behind | behind | #29, #28 | hold open PR |
| `work/int3-textured-chair-source-audit-20261121` | `c67324b4e678b5cf2afcecd5f9d610485c3ed9b5` | ahead | behind | behind | #32, #31 | hold open PR |
| `work/int4-a-112-exception-disposition-20261122` | `486e67848448cb5fd18d08d0690a75a305e1621f` | ahead | behind | behind | #53, #52 | hold open PR |
| `work/int4-a-model-parent-ledger-20261122` | `74d97e3346e357895169a77d3dd7d094abb1fc10` | ahead | behind | behind | #52, #51 | hold open PR |
| `work/int4-af-variant3-actual-texture-audit-20261121` | `d3a940044993b1753ea3edce5516862960dcf8a6` | ahead | behind | behind | #38, #37 | hold open PR |
| `work/int4-af-variant3-real-client-20261121` | `f30d8bac30cd8e4361582d4d9c4b53d7ce0d11a7` | ahead | behind | behind | #39, #38 | hold open PR |
| `work/int4-b-element-face-provenance-20261122` | `9c9d1b8295f1aae8aa8c5cf3bd6b21b03ba68579` | ahead | behind | behind | #54, #53 | hold open PR |
| `work/int4-bed-uv-face-expansion-20261122` | `b72c6f6685f72fd385789153df6bbc8de3cc1a3f` | ahead | behind | behind | #50, #49 | hold open PR |
| `work/int4-c-png-slot-exceptions-20261122` | `ca16080e352c7ba898adf50b4482776eb0481dc5` | ahead | behind | behind | #55, #54 | hold open PR |
| `work/int4-chair-45-to-f2-provenance-20261121` | `7c386b9686b0c8f37628c73759b5779c89b4229e` | ahead | behind | behind | #37, #36 | hold open PR |
| `work/int4-d-state-option-source-20261122` | `936edf8d44bb7c9bc9ee6c04dea771fd265666f8` | ahead | behind | behind | #56, #55 | hold open PR |
| `work/int4-e-62cases-74apps-21findings-20261122` | `ad82d1050008cd91f2f5036a766e0281bf19f5de` | ahead | behind | behind | #57, #56 | hold open PR |
| `work/int4-f-70-real-f2-artifact-audit-20261122` | `c5c490544b78ad3f7eafb025abe8516655b869e2` | ahead | behind | behind | #58, #57 | hold open PR |
| `work/int4-f10-macaw-five-connected-source-f2-20261123` | `94aeeb9030b568fb8df7e09bb008b0f4f0ccd3df` | ahead | behind | behind | #67, #66 | hold open PR |
| `work/int4-f11-vanilla-five-native-f2-20261123` | `4f7c082974f96deb1470d00bc452fca50fd2bc16` | ahead | behind | behind | #68, #67 | hold open PR |
| `work/int4-f11b-vanilla-multipart-five-f2-20261123` | `f65ae2bcd380b14afacd097b28a8605647f26024` | ahead | behind | behind | #69, #68 | hold open PR |
| `work/int4-f11c-vanilla-cauldron-lantern-pot-f2-20261123` | `384f71074353c06418c57aa984a88b825bfa08db` | ahead | behind | behind | #70, #69 | hold open PR |
| `work/int4-f11d-vanilla-white-bed-special-f2-20261123` | `7cf6b8155225a0c643970c303c9e711438a59a8f` | ahead | behind | behind | #71, #70 | hold open PR |
| `work/int4-f11e-r06-macaw-sink-temporal-f2-20261123` | `17281a746f6669984cc17abae423b723f755f65d` | ahead | behind | behind | #72, #71 | hold open PR |
| `work/int4-f11f-ci-environment-five-regressions-20261123` | `80a91857cd2bd2447930a71e463691de7f184bcf` | ahead | diverged | behind | #73 | hold open PR |
| `work/int4-f11f-r08-af-fabric-source-build-pair-20261123` | `ef4f6729698b29d7bab473b07efe9294afc0018e` | ahead | behind | behind | #74, #73, #72 | hold open PR |
| `work/int4-f2-four-missing-case-native-f2-20261122` | `b09f45526e27dc8037bb6bb6ecdb0dd3676785ce` | ahead | behind | behind | #59, #58 | hold open PR |
| `work/int4-f3-seven-mod-states-real-f2-20261122` | `385b5e9aed7226149a530bd02564163ac2d8667f` | ahead | behind | behind | #60, #59 | hold open PR |
| `work/int4-f4-chair-bench-couch-pot-native-f2-20261122` | `d6e3a03f2970a5702e10ab6ef9f5a7672f868cb0` | ahead | behind | behind | #61, #60 | hold open PR |
| `work/int4-f5-two-property-state-diagnostics-20261122` | `5801a3b0532dd53ce028407f1d7e59ae856f1ef4` | ahead | behind | behind | #62, #61 | hold open PR |
| `work/int4-f6-source-conditions-chair-couch-20261122` | `baea56af141f8473f71d3ed8dc4727212225cbd7` | ahead | behind | behind | #63, #62 | hold open PR |
| `work/int4-f7-af-variant3-bench-hc-vanilla-parent-20261122` | `94393cb25e7fb7390092bf940f3ea01cbdd18ed9` | ahead | behind | behind | #64, #63 | hold open PR |
| `work/int4-f70-modeling-contract-review-20261124` | `6def8c07e1cda031286f73a9fcec26b4e848679d` | ahead | behind | behind | #102, #101 | hold open PR |
| `work/int4-f8-s22-official-vanilla-cube-parent-20261122` | `a0c64525f7045d842cfe4593d1b0c484c8e23f79` | ahead | behind | behind | #65, #64 | hold open PR |
| `work/int4-f9-macaw-five-native-f2-20261122` | `a2c9962e7c2be1ec8290ae37c08019de68f0cb9d` | ahead | behind | behind | #66, #65 | hold open PR |
| `work/int4-g1-cross-layer-source-scope-gates-20261123` | `2c04bd7bf4fce939d0a95f7cadd954d451735df8` | ahead | behind | behind | #75, #74 | hold open PR |
| `work/int4-g2-exception-dispositions-crossjoins-20261123` | `1ac1c4c1becd30d2ba07a63d159cd0f44a0f66f1` | ahead | behind | behind | #76, #75 | hold open PR |
| `work/int4-g3-source-exception-reachability-20261123` | `fb6185d2b5374245d89fc7d0af74d1bafb5837d9` | ahead | behind | behind | #77, #76 | hold open PR |
| `work/int4-g4-hc-six-base-parent-chain-audit-20261123` | `13e1b8bc3af28bb2d3d353cfec3786e1707673f8` | ahead | behind | behind | #78, #77 | hold open PR |
| `work/int4-g5-four-populations-final-scoped-dispositions-20261123` | `53cd969e002794542cce2d3400d1f1e3bba62e53` | ahead | behind | behind | #79, #78 | hold open PR |
| `work/int4-h03-h05-f70-case-triage-20261124` | `5f0eee2561745c5b9399bb36b07336025013db72` | ahead | behind | behind | #97, #96 | hold open PR |
| `work/int4-h03-h05-p0p1p2-f70-reopen-selective-20261124` | `cd6ef6fe2d5ffe66517685c75cf88fa3e4e14c2f` | ahead | behind | behind | #98, #97 | hold open PR |
| `work/int4-h1-independent-eight-exit-gates-20261123` | `07f54b5995d4d7615d17781acf720c7b5d1e93cc` | ahead | behind | behind | #80, #79 | hold open PR |
| `work/int4-h10-hc-bed-occupied-real-f2-20261123` | `b79bf054c22f1c796666853d72ff76d75d6a7252` | ahead | behind | behind | #89, #88 | hold open PR |
| `work/int4-h11-af-chair-variant3-uv-texel-source-20261123` | `afd94e01b58708371da60b1c7b89a54343af5601` | ahead | behind | behind | #91, #90, #89 | hold open PR |
| `work/int4-h12-af-north-variant1-v3-same-camera-f2-20261123` | `9bf339adb1d67f210f5759dfd95a281e717ac42a` | ahead | diverged | behind | #91 | hold open PR |
| `work/int4-h12-af-variant-samepose-native-f2-20261123` | `811d7c48d981cc2e88af71fabf859d8b957014d9` | ahead | behind | behind | #92, #90 | hold open PR |
| `work/int4-h13-int3-chair-camera-input-recovery-20261123` | `052d5dbabe91704c6fe65ca32da31e7333f6fa7e` | ahead | behind | behind | #93, #92 | hold open PR |
| `work/int4-h14-af-backrest-camera-facing-uv-source-f2-20261124` | `fdadfd765cfd3262270a3ef764e9fd6085114158` | ahead | behind | behind | #94, #93 | hold open PR |
| `work/int4-h15-af-opposing-camera-native-f2-20261124` | `ddb368f38bfed18f51e43554362ae1b9e7e10c4a` | ahead | behind | behind | #95, #94 | hold open PR |
| `work/int4-h16-af-one-texel-intervention-f2-20261124` | `8e9ef8f678f2fe01b02e4f2cb323d1fc8b2909e2` | ahead | behind | behind | #96, #95 | hold open PR |
| `work/int4-h17-af-drawer-parent-face-uv-texel-source-20261124` | `2552cb59ea04763f3b9a7e369ec7c97d4555027a` | ahead | behind | behind | #99, #98 | hold open PR |
| `work/int4-h18-v11-vanilla-bed-renderer-bytecode-20261124` | `995b508f7f0b76cf1be791de0d47e77f01f70648` | ahead | behind | behind | #100, #99 | hold open PR |
| `work/int4-h19-v11-bed-blockentitytype-registry-opcode-20261124` | `60837ead604fb605d7cba32968b77de10249acd7` | ahead | behind | behind | #101, #100 | hold open PR |
| `work/int4-h2-ci-five-workflow-integration-20261123` | `6883387f24d24f4e8e7215dcc9e95878e9da8991` | ahead | behind | behind | #81, #80 | hold open PR |
| `work/int4-h20-v11-bed-model-mesh-uv-20261124` | `015a839577b6d36b37f1750be5a44b8ab8bc9590` | ahead | behind | behind | #103, #102 | hold open PR |
| `work/int4-h21-af16-release-source-uv-20261124` | `08472c8a149edee0cfbee6fe9cdff7f1b4e33e63` | ahead | behind | behind | #104, #103 | hold open PR |
| `work/int4-h22-hc-macaw12-original-source-20261124` | `6faf00547f05f0d8a22abe8265920f0dd468318c` | ahead | behind | behind | #105, #104 | hold open PR |
| `work/int4-h23-r06-water-animation-control-20261124` | `07925fbee8758e64bbbfc532587eb035821c6c3a` | ahead | behind | behind | #106, #105 | hold open PR |
| `work/int4-h24-crossmod-oak-table-source-20261124` | `a6e7b82399c2d412d155f8f29db94c177e01e1b9` | ahead | behind | behind | #107, #106 | hold open PR |
| `work/int4-h25-adorn-761-source-audit-20261124` | `388e45b95c8f1f08710fad7b68c7b848ed64b916` | ahead | behind | behind | #108, #107 | hold open PR |
| `work/int4-h26-adorn-vanilla-uv-source-20261124` | `d28e9c198b9e636b6fcb4922a8d3f9220e2be39a` | ahead | behind | behind | #109, #108 | hold open PR |
| `work/int4-h27-adorn-original-rotation-quad-preflight-20261124` | `50ca85307cdd372d28652ce3b3341266ca85279e` | ahead | behind | behind | #110, #109 | hold open PR |
| `work/int4-h3-f70-original-20-archives-91-png-audit-20261123` | `a982c62393052add9ad8e0e7e3ba10fd7121eb2c` | ahead | behind | behind | #82, #81 | hold open PR |
| `work/int4-h4-h06-ci-full-suite-independent-20261123` | `2f514002d97b755a6fd5795d90a45737426ba140` | ahead | behind | behind | #83, #82 | hold open PR |
| `work/int4-h5-independent-8gate-reassessment-20261123` | `cd7866c1972042679390e885cbcdea21d5da457f` | ahead | behind | behind | #84, #83 | hold open PR |
| `work/int4-h6-original-case-log-and-capture-provenance-20261123` | `4e38364ed6bb8aeb6102f30b8139513699c0d98f` | ahead | behind | behind | #85, #84 | hold open PR |
| `work/int4-h7-six-risk-stage-source-replay-20261123` | `555c3bfee0440c6f7b01091d5e02b8ee7cd58130` | ahead | behind | behind | #86, #85 | hold open PR |
| `work/int4-h8-r03-player-item-neighbor-fabric-20261123` | `d0c46f40ba5156cedecef3808fc32d9fa14ee22a` | ahead | behind | behind | #87, #86 | hold open PR |
| `work/int4-h9-hc-bed-occupied-model-uv-delta-20261123` | `f7949cad49bf777cbebfcf93a7b225b812e2b216` | ahead | behind | behind | #88, #87 | hold open PR |
| `work/int4-handcrafted-bed-foot-head-real-f2-20261122` | `d6c9d768e82610840448e5a49db8688d7ff7d528` | ahead | behind | behind | #45, #44 | hold open PR |
| `work/int4-macaw-kitchen-real-f2-20261122` | `90bd27117a6555255ec0ba51a63066fc02d41df1` | ahead | behind | behind | #43, #42 | hold open PR |
| `work/int4-macaw-linked-table-shelf-f2-20261122` | `c8d5e7de99b6c377f0e084a229e29fc75e1007be` | ahead | behind | behind | #44, #43 | hold open PR |
| `work/int4-macaw-table-neighbor-transitions-20261122` | `655a29154a5ae097a02cb9f059f3e293a5ce341c` | ahead | behind | behind | #46, #45 | hold open PR |
| `work/int4-modeling-h03-h05-scoped-exit-20261125` | `83e310f58f55eb8bae91c1820a83635c800a8177` | ahead | behind | behind | #112, #111 | hold open PR |
| `work/int4-nonchair-source-crosscheck-20261121` | `f5c983dffb534e4225beaf6e04a1cd9bddacd75b` | ahead | behind | behind | #42, #41 | hold open PR |
| `work/int4-occupied-bed-exterior-uv-20261122` | `6337db9cf1278bf1e93bec2235029c0a317963cf` | ahead | behind | behind | #49, #48 | hold open PR |
| `work/int4-official-scope-execution-plan-20261122` | `10d205c6fba019c15fed30fde6f4015ca99fb69c` | ahead | behind | behind | #51, #50 | hold open PR |
| `work/int4-original-48-parent-gap-audit-20261121` | `5bd4f9c931780dadc62300f555157d407608e2da` | ahead | behind | behind | #40, #39 | hold open PR |
| `work/int4-original-d-f-gate-closure-audit-20261124` | `7d0f7592520fa1a1f35b196391edda25de3e8499` | ahead | behind | behind | #111, #110 | hold open PR |
| `work/int4-parent-48-blockstate-reachability-20261121` | `02a67e9e62f770dbb24b0f5d097996ea201cfe5f` | ahead | behind | behind | #41, #40 | hold open PR |
| `work/int4-player-shelf-and-bed-sleep-20261122` | `a71a505c5214d5371c37b40735dbe381f8d71a5c` | ahead | behind | behind | #48, #47 | hold open PR |
| `work/int4-remaining-f2-shelf-bed-20261122` | `1073775b77abf63ef932256688955567b9203c45` | ahead | behind | behind | #47, #46 | hold open PR |
| `work/int5-a-chair-part-geometry-semantic-audit-20261125` | `449558482330f016f2c1c9637eba1a58179b5150` | ahead | behind | behind | #113, #112 | hold open PR |
| `work/int5-b-chair-visual-evidence-bridge-20261125` | `25a959e17eb7a04244bbd82391cda98aac3af4aa` | ahead | behind | behind | #114, #113 | hold open PR |
| `work/int5-b10-af121-backrest-element8-native-f2-20261125` | `e839ac43abcdf6dce6607f512bbd0d4e7c7adc3e` | ahead | behind | behind | #123, #122 | hold open PR |
| `work/int5-b11-af121-backrest-element9-native-f2-20261125` | `bd9e389617497193d9cc5d907a83f078e930c056` | ahead | behind | behind | #124, #123 | hold open PR |
| `work/int5-b12-af123-backrest-element7-native-f2-20261125` | `7165a3d6934276947ec0154b886477466e9b6f94` | ahead | behind | behind | #125, #124 | hold open PR |
| `work/int5-b13-af123-backrest-element8-native-f2-20261125` | `aa2f71fc82b08d051c00ce35e6b7aecedef722c9` | ahead | behind | behind | #126, #125 | hold open PR |
| `work/int5-b14-af123-backrest-element9-native-f2-20261125` | `b026233f61b5d9231aa9bdf988dd3d5f526bf673` | ahead | behind | behind | #127, #126 | hold open PR |
| `work/int5-b15-af123-six-original-elements-batch-f2-20261125` | `886dceab0a9b56f066605df3d413ff9cdb246d04` | ahead | behind | behind | #128, #127 | hold open PR |
| `work/int5-b16-af121-six-original-elements-batch-f2-20261125` | `646c26c4e9d115556eb0c3db295eb69147ee683c` | ahead | behind | behind | #129, #128 | hold open PR |
| `work/int5-b17-hc11210-twelve-elements-batch-f2-20261125` | `e10e59f23443ace1d9ab2448a61067d81cb1de44` | ahead | behind | behind | #130, #129 | hold open PR |
| `work/int5-b18-macaw12-source-elements-batch-f2-20261125` | `d1bf76be3178e9968c9b8b5362d0dfc4994e2d84` | ahead | behind | behind | #131, #130 | hold open PR |
| `work/int5-b19-four-unresolved-sources-four-view-real-f2-20261126` | `bfa45e758db7c814cf76d99fd1f6b576f8563dc2` | ahead | behind | behind | #132, #131 | hold open PR |
| `work/int5-b2-direct-original-f2-human-scene-review-20261125` | `25a959e17eb7a04244bbd82391cda98aac3af4aa` | ahead | behind | behind | — | candidate after consumer-path gate |
| `work/int5-b2-original-f2-image-reopen-20261125` | `957b2b3a6f3db2b1087cc72b5458cf09b819d2d8` | ahead | behind | behind | #115, #114 | hold open PR |
| `work/int5-b20-af-reversed-x-source5-3session-f2-20261126` | `ddd22cb579ceb7fc5b6219896d97c21e56c7daa4` | ahead | behind | behind | #133, #132 | hold open PR |
| `work/int5-b21-af-source5-isolation-positive6-four-view-f2-20261126` | `9939eb47419491194d6dcd56eb20f0196beee5ca` | ahead | behind | behind | #134, #133 | hold open PR |
| `work/int5-b22-af-source5-source6-pair-overlap-f2-20261126` | `9ca2e9c7719a84f9f71c63b720cc41b01d4d4021` | ahead | behind | behind | #135, #134 | hold open PR |
| `work/int5-b23-b24-multigroup-full45-role-batch-f2-20261126` | `f15e192cb5161036a071ccc0da23f5610c244964` | ahead | diverged | behind | #136, #135 | hold open PR |
| `work/int5-b25-eight-leg-dropout-context-source5-batch-f2-20261126` | `360a1603747aa17367ab6124a8109ed647a06931` | ahead | behind | behind | #137, #136 | hold open PR |
| `work/int5-b28-b29-b25-artifact-full45-cross-audit-20261126` | `03447d5769cd04e3214abbab0914f360d811a8c7` | ahead | behind | behind | #138, #137 | hold open PR |
| `work/int5-b3-element-texture-semantic-triage-20261125` | `51f1fa18d218bb076af93eaa457c65f5927de272` | ahead | behind | behind | #116, #115 | hold open PR |
| `work/int5-b31-b32-b33-original21-texture-conditional-audit-20261126` | `492a146bd2b70b9e6c0c7346088570f4a0378c29` | ahead | identical | behind | #138 | hold open PR |
| `work/int5-b4-af-tucked-slab-control-20261125` | `d055d1dcacab751330cfe49d8b33224759484d76` | ahead | behind | behind | #117, #116 | hold open PR |
| `work/int5-b5-af-element4-ephemeral-removal-f2-20261125` | `798071fbba77f5e4c7ad503335afbe72463eea5e` | ahead | behind | behind | #118, #117 | hold open PR |
| `work/int5-b6-45-element-causal-evidence-ledger-20261125` | `83d48db20b5da3626944adabcd77d62aa912b403` | ahead | behind | behind | #119, #118 | hold open PR |
| `work/int5-b7-af121-element4-isolated-child-native-f2-20261125` | `26784200843b9ad50b7cc105a0df2bff0ec14608` | ahead | behind | behind | #120, #119 | hold open PR |
| `work/int5-b8-hc11210-cushion-element12-f2-20261125` | `d97281f43a60a6fd29715dd160969ceb3ac6d635` | ahead | behind | behind | #121, #120 | hold open PR |
| `work/int5-b9-af121-backrest-element7-native-f2-20261125` | `576f3d76690a014421384ab001485976922a2979` | ahead | behind | behind | #122, #121 | hold open PR |
| `work/integration-int0-int1-20261121` | `a3bb8b5a656972aa315c1a7c3bcf25753313ac6c` | ahead | behind | behind | #19, #18 | hold open PR |
| `work/integration-int2-blockstate-enumeration-20261121` | `d47b8dceb63a07e799b11835c6cf14066b5ae817` | ahead | behind | behind | #22, #21 | hold open PR |
| `work/integration-int2-comparison-recheck-20261121` | `3534eb71091a462d90876a026424a46c3d2cf2ce` | ahead | behind | behind | #26, #25 | hold open PR |
| `work/integration-int2-full-face-links-20261121` | `98c29aa824d5192c786adc8255f9287958163db3` | ahead | behind | behind | #27, #26 | hold open PR |
| `work/integration-int2-mod-geometry-20261121` | `865cec218f482a79628f2c4398f1479638b46e4b` | ahead | behind | behind | #24, #23 | hold open PR |
| `work/integration-int2-mod-texture-uv-20261121` | `de214b01e5712a6242abc3bcbe6df210294a6aa2` | ahead | behind | behind | #25, #24 | hold open PR |
| `work/integration-int2-model-structure-20261121` | `9719e4e660177a2273334b51599defe6371a198a` | ahead | behind | behind | #21, #20 | hold open PR |
| `work/integration-int2-rotation-aabb-20261121` | `c2aef633fd74214e8e9d729fd7ab4f6ffcd44e85` | ahead | behind | behind | #23, #22 | hold open PR |
| `work/integration-int2-source-audit-20261121` | `dfb8bc4d86fafaf188f250906135cbf292f819aa` | ahead | behind | behind | #20, #19 | hold open PR |
| `work/readme-folder-map-20261120` | `f26b210d05794ea46f4107f06d11a355a86b0339` | behind | — | behind | — | candidate after consumer-path gate |
| `work/readme-folder-tree-20261120` | `c93c2bb4ec8fc113ef598de094bc5d5ac9606386` | behind | — | behind | — | candidate after consumer-path gate |
| `work/readme-refresh-20261120` | `e2188f1c621974145f21ebb74ed56f1cb2e02224` | behind | — | behind | — | candidate after consumer-path gate |
| `work/tex10-exclude-official-auth-20261113` | `34e23ab7ea880044200fd59ed4ef5e0f5317b646` | behind | — | behind | — | candidate after consumer-path gate |
| `work/tex10-r002-static-foliage-20261113` | `87317f0d2bb6c52b44e9ee1fe8a7af44610ddbc7` | behind | — | behind | — | candidate after consumer-path gate |
| `work/tex10-r003-source-provenance-20261113` | `4c24072fb60cfb7db02494686808e1f504eafa54` | behind | — | behind | — | candidate after consumer-path gate |
| `work/tex10-r004-colormap-20261113` | `57e7bd4b4fbc7a02f54d556e893be81ed83cd185` | behind | — | behind | — | candidate after consumer-path gate |
| `work/tv001-offline-render-pilot-20261127` | `b1fdd65483eb23b2b881a800eb1466529d427c63` | ahead | diverged | behind | #139 | hold open PR |
| `work/v52-1-2-A-source-20261114` | `fa4437dfb04b17dd36623944c198d53eecbcba7a` | behind | — | behind | — | candidate after consumer-path gate |
| `work/v53-1-2-A-full-P1-20261114` | `5923f25b259f1dfe72ba2d0927b527b2976059d7` | behind | — | behind | — | candidate after consumer-path gate |
| `work/v54-1-2-A-blockstate-source-audit-20261114` | `a245d8aa9b0b4f0261c08c91256b86964842e1a8` | behind | — | behind | — | candidate after consumer-path gate |
| `work/v55-1-2-A-sourceUV-20261114` | `20900eef89999c97c7e24b547e6f8a2cddb79f69` | behind | — | behind | — | candidate after consumer-path gate |
| `work/v56-1-2-A-remaining-texture-sources-20261114` | `72ddc53248311a8bae3c86657b3e9d219f0234fb` | behind | — | behind | — | candidate after consumer-path gate |

## Next gate
R-F repository entrypoint structure; preserve historical workflow retirement proposal and source anchors. The current default branch remains unchanged. Actual deletion of unneeded named branches is deferred until consumer review and final restore verification, and separate user decision on open legacy PR closure. No history rewriting. 
