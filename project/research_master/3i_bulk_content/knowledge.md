# 보류 자료 대량 내용 분석
이전 상세 분석 383곳을 제외한 162,243곳의 저장값을 읽고 원장·섹션·필드·기록 상태별 6,001개 그룹으로 요약했다. 그룹마다 값의 유형, 상위 빈도, 서로 다른 원문 값의 수, 대상 단서 유무, 주소 예시를 보존한다. 행 또는 JSON 상위 객체 기준 묶음은 60,706개다. 전수 집계와 의미 확정을 구분한다.

## 가구 제작에 반영할 관찰
- Another Furniture 의자 39행에는 자체 요소 0개, 상속 요소 10개, 상속 면 46개, 텍스처 슬롯 재정의 3개가 공통으로 기록됐다. 부모 템플릿은 tucked 20행, 기본형 19행이며, 면 46개는 바닥 29, 좌석 5, 등받이 12로 나뉜다. 의자 변형을 제작할 때 공통 형상과 부위별 텍스처 교체를 분리하는 구조의 참고 사례다.
- Another Furniture 면 재질 원장의 113행 중 88행에 하위 모델 재정의 사용이 기록됐다. 이 비율은 해당 표본에만 적용된다.
- 셔터 174행의 면 방향을 통합 DB의 같은 행에서 대조했다. 재질 연결 체인이 보류되어 있던 170행은 시작 슬롯과 최종 텍스처가 모두 기존 기록과 일치했다. 같은 170행 가운데 원장에 UV 반전이 기록된 면은 64개다. 이 수치는 별도 실행 검증 없이 원장 기록으로 인용한다.
- Handcrafted 120행은 모델 지표를 같은 원장 행과 연결했다. 대표 모델의 이름·버전이 필요한 해석에는 별도 대상 대응이 필요하다.

상세 대상은 4개 원장 446행·2,750주소이며 162,243곳에 포함된다. 통합 DB와 대조한 사항은 같은 원장 해시, 행 키, 셔터 면 방향과 슬롯 양 끝값이다. 다른 원장의 동일 모델과 중복 여부는 전체 판정하지 않았다. 신규 확정 수치를 올리지 않았으며, 원본의 폐기·이동은 전체 작업 이후로 이월했다.
{
  "profiled": 162243,
  "ledgers": 1276,
  "field_groups": 6001,
  "row_or_object_groups": 60706,
  "kind_counts": {
    "recorded_value": 122558,
    "conflicting_record": 4968,
    "group_or_document_scope": 582,
    "historically_unobserved_or_incomplete": 1021,
    "explicitly_undeclared_or_not_applicable": 1604,
    "historical_check_not_repeated": 31299,
    "stored_null_semantics_unconfirmed": 211
  },
  "deep_rows": 446,
  "deep_addresses": 2750,
  "focus": {
    "413": {
      "topic": "의자 형상과 재질 슬롯",
      "path": "research/furniture_mods/v24/chair_remaining_39_original_json_geometry_audit.csv",
      "rows": 39,
      "addresses": 585,
      "rows_with_recorded_subject_context": 39
    },
    "278": {
      "topic": "가구 면 재질 연결",
      "path": "research/furniture_mods/v18/another_face_material_groups_113.csv",
      "rows": 113,
      "addresses": 789,
      "rows_with_recorded_subject_context": 113
    },
    "368": {
      "topic": "셔터 면 UV와 재질 연결",
      "path": "research/furniture_mods/v22/shutter_43_leaf_resolved_source_face_uv.csv",
      "rows": 174,
      "addresses": 684,
      "rows_with_recorded_subject_context": 174
    },
    "235": {
      "topic": "Handcrafted 모델 특성",
      "path": "research/furniture_mods/v12/handcrafted_authored_120_total.csv",
      "rows": 120,
      "addresses": 692,
      "rows_with_recorded_subject_context": 0
    }
  }
}
{
  "same_row_master_235": 120,
  "same_row_master_368": 174,
  "shutter_face_matches": 174,
  "chain_matches_existing_endpoints": 170
}

Library checkpoint: libfile_d4fe1c4265508191b01ce56d2b6b645d
ZIP SHA256: 95063112671fc36e596e756e2fd759473d99c8f6a6989c4c2c7701a5cc5663cb
