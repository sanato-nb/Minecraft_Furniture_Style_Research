# P02-B01 모델 로컬 미확정 텍스처 연결 220개 원인 감사

[writer 회귀 #46341104218](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46341104218) 3/3 SUCCESS, 시험 commit a6ff781f5431c0ee928771faec70d0e44553dfe6. [인벤토리 후속 감사 #46341509242](https://github.com/sanato-nb/Minecraft_Furniture_Style_Research/actions/runs/46341509242) 1/1 SUCCESS, 시험 commit a362e4aaa870901a168626f0d03a501eed99e75a. 범위 및 계획 pin 불변.

| 분류 | 면 occurrence |
|---|---:|
| 첫 슬롯 미정의 | 154 |
| 별칭 1회 후 슬롯 미정의 | 66 |
| 실제 블록상태의 하위 모델 PNG 연결 근거 | 180 |
| 실제 아이템 정의의 하위 모델 PNG 연결 근거 | 40 |
| PNG 경로 부재 / alias cycle | 0 / 0 |

기존 MODEL-0010 64개 모델의 적용 면 630개 중 410 PNG_PRESENT / 220 SLOT_UNDECLARED. 26개 root 모델. 220/220 원인 분류 및 정적 하위 문맥 근거 확보. **템플릿 자체의 UV HOLD 220개 유지, PASS 승격 0.** 실제 월드/인벤토리 렌더 또는 모든 하위 모델의 정확성 인증 아님.

- 새 writer는 기존 reference_edge에 면별 슬롯 추적 hops, terminal, 대상 경로 및 판정 저장. 기존 resolver 의미 불변. 직접/상속/별칭/누락/순환/잘못된 입력 fixture 8/8. 기존 630면 identity 및 UV 판정 보존.
- 기존 geometry ZIP 15340139918 및 새 geometry ZIP 15342521157 실제 다운로드. 새 ZIP CRC/SHA256, DB/manifest hash, integrity ok, FK 0, evidence 9개 hash/size/권리 UNKNOWN 확인. 별도 SQL 모델 슬롯 재구성 630/630, HOLD 원장 220개 identity/trace 및 180개 witness asset pin 대조. baseline/state는 CI 성공 로그 확인만, 해당 새 ZIP의 직접 내부 재검사 없음.
- 작물 사례: crop.json → beetroots_stage0.json(텍스처 crop 지정) → beetroots_stage0.png. 블록상태 원본 1,168개, 선언 옵션 7,592개 정적 문맥에서 180개 면의 실제 하위 연결 확인.
- 나머지 custom_fence_inventory.json의 40면은 #texture 미지정, particle=#texture. 인벤토리 문맥 별도 검사에서 block model 2390 / item model 1283 / item definition 1505 / blockstate 1168 = 6346개 원본 바이트와 pin 확인, 정적 parent/model/base 참조 13,113개 검사. bamboo_fence_inventory.json(부모 custom_fence_inventory, texture=minecraft:block/bamboo_fence), items/bamboo_fence.json(/model/model) 및 실제 bamboo_fence.png 연결 확인. 후속 ZIP 15342059129 CRC/SHA256 및 두 실제 원본 JSON blob 직접 대조.
- 문맥 근거는 별도 감사 원장, DB 자체는 템플릿 문맥 UNKNOWN/HOLD로 유지. 원본·운영 DB·main 변경 없음. 권리 UNKNOWN, 임시 전달 30일. 범위 확장 및 실제 본 연구 실행 없음.

P02/P03 PARTIAL, P01/P04 PASS(사전검증), P05/P06 NOT_EXECUTED, 11-B BLOCKED. 다음: 텍스처 PNG·애니메이션 프레임 전용 writer.

[기계 판독 증거](PREFLIGHT_P02_TEXTURE_TRACE_AUDIT.json).
