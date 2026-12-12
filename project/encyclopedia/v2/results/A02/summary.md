# A02 — 기존 연구 보존 원장 재사용
판정 PASS (보존 및 재사용 범위). 입력 V1 a5b1827b5e6779c066f714c595877a8d390fc17d, V2 e0bcca8a326489e05ce29366353ead8494d83873.

기존 고정 원장은 그대로 참조한다. 147개 브랜치 핀은 SOURCE_LOCK와 W01 기록이 일치하고, 140 PR 및 12,187 Actions 행은 W01 역사 집계다. 16개 shard의 실제 GitHub 디렉터리 blob SHA가 원장과 일치했다. 전체 행이나 Actions 로그를 다시 수집하지 않았다. 현재 main과 PR139 head를 별도로 확인했고 변경 없음. PR140 개편 브랜치 변경은 역사 분모에 추가하지 않는다.

## 연구 성과의 재사용 범위
- **1-1** — PNG 150/150, materials 11; 25 animation follow-up. 역사 판정: PASS fixed sample. 제한: Independent re-audit did not re-decode every PNG; no new official JAR/runtime certification under that scope.
- **1-2** — 2390 models,1168 blockstates,1111 PNG,99 sidecars=4768; 84/84 representative states, 2 templates. 역사 판정: PASS A-G fixed scope. 제한: not all variants, resource packs, animation playback or interpolation.
- **1-3** — Another/Handcrafted/Macaw 16572 models,1158 blockstates; 115986 registered states and 263886 default-context collision boxes per phase summary. 역사 판정: PASS M1-M6 6/6. 제한: 48 missing parents,108 no/resolution geometry,4 unresolved selections,2 chair exceptions; placement/transitions/dynamic collision representative.
- **1-4** — 592312 faces dispositioned; 585969 source pixel evidence. 역사 판정: PASS A-F 6/6. 제한: 6343 without direct source pixels: 6202 unbound,139 missing PNG,2 outside UV.
- **1-5** — 9 types,47 mod+15 vanilla states,21 findings,10/10 runtime,77/77 R10 displays. 역사 판정: PASS fixed comparison. 제한: 14 technique candidates and 7 limitations/counterexamples not universal rules; older report 4/5 superseded by phase summary 5/5.
- **INT-0/1** — 3167 paths excluding extracted 1.21.11 source tree,39 evidence pins,23 dependencies. 역사 판정: inventory scope complete. 제한: 9 findings then NOT_REVALIDATED; no content approval by inventory.
- **INT-2** — 16572 model,81641 slots,592312 face links zero mismatch. 역사 판정: PASS_ALL_592312_FACE_LINKS_RECONSTRUCTED_FROM_ORIGINALS. 제한: static source only; bake/atlas/uvlock/tint and rights not approved.
- **INT-3** — 45 role hypotheses,180 element-direction links,16 F2 anchors; model/face relationships. 역사 판정: PASS structural fixed scope. 제한: INT4 whole visual validation not completed; role/material/training approval zero.
- **INT-4** — 62 historic+8 risk; legacy ZIP20/PNG91/log21 evidence. 역사 판정: MODELING_H03/H05 fixed 70/70 scope complete; original strict H03 HOLD/H05 CONDITIONAL. 제한: strict F70 0/70 unconditional, conditional 70/70; no new game/capture/manual review in scoped exit.
- **INT-5** — B26+B31 45 elements,560 native F2,70 logs; B27 response43/45; B32 cues10/45; B33 conditional 7/8. 역사 판정: partial semantic approval. 제한: strict role/material/style 0/45, GPU exclusive ownership 0; version caveats20+25.
- **INT-6/7** — not approved by INT4/5. 역사 판정: rights approval 0; final audit not established. 제한: do not infer learning/republication permission or final closure.
- **H0-H7** — H0 tree32148/files31242; H2 25387 asset records; H3 engine; H4 resume/approval mock API; H5 extensions; H6-H7 Adorn 7.6.0/7.6.1, BWG checks. 역사 판정: historical implementation and bounded tests. 제한: not newly regression-tested; no actual paid API; bounded historical runs only.
- **RQ-001** — 3167 hashes; format3165 pass/2 fail; 11 limited reuse,2268 revalidation,874 historical,14 duplicate candidates. 역사 판정: audit procedure9/9; quality FAIL. 제한: historical 5/5 is not superseded; 2 malformed files excluded from automatic import; review ENC05/06.
- **TV-001** — 12 cases 25 PNG; geometry projection25/25; P06 orientation; same-job resume. 역사 판정: CLOSED_PARTIAL. 제한: uvlock defect, full texel UV and cross-job restore not established in TV.
- **VAN-001** — 11-A limited preflight, production0/275. 역사 판정: V1 3/6; V1.2 COMPLETE_WITH_LIMITATIONS. 제한: separate 11-B approval; restricted data transfer, supported rendering only.

## 반드시 유지할 기술 한계
- **TV-UVLOCK** — TV001 R03-inner x=180 uvlock=true not applied in historical Blender implementation. retain T4 PARTIAL; independently verify UV behavior before equivalent accuracy claim.
- **TV-TEXEL** — all 25 renders full-face texel UV. independent per-face texel expected values before claim.
- **TV-RESTORE** — 12->13->0 process resume; not cross-job. do not promote historical TV; VAN later bounded restore separate.
- **VAN-MIXED-RESTORE** — whole mixed original checkpoint exact cross-job bytes not restored; v1.2 2 metadata rows checkpoint only. production-scale source DB restore in 11-B after authorization; preserve old state.
- **VAN-RENDER** — Blender 13138/15284, BMR14589/15284, union14592/15284 input support only; no production slot accuracy. 11-E independent oracle; tint, translucency, degenerate faces, reversed coordinates, special models, unsupported HOLD/FAIL; no auto fallback.
- **VAN-RIGHTS** — unverified rights and current full collaborator roster; official JAR/original declarations/mixed DB/restricted PNG not transferred. owner-confirmed access and item-specific rights before any transfer.
- **RQ-FORMAT** — TEX05-R004/SOURCE_LEDGER.csv and TEX05-R007/BLOCK_VS_TERRAIN_SHADER.csv format failures; original preserved. exclude unattended import; classify ENC05/06.

원본과 상세 출처, 11개 계약의 권위·범위, 고정 SHA는 preservation.json에 연결했다. 자료 보존과 지식 확정은 별개다. 다음 A03에서 실제 접근·권리·복원 구분, A04에서 VAN 최신 중단점 확인. D단계에서 필요한 원문을 읽고 지식으로 종합한다.
