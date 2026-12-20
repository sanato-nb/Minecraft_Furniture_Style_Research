# 3-I 연구값 식별 방식 적용 시험
2차에서 캐시 부재 또는 충돌로 보류한 710개 주소를 검토했다. 고정된 모델·기하 제공자 경로와 Git blob 조합 456개로 묶었다. 정확히 같은 조합의 캐시 관찰은 710개 주소 모두에 부재했다. 고정 모델 원장의 상속 경로, 요소 수, 원본 행 값과 기존 증거를 교차 확인했다. 면의 상속 상태에는 별도 모델 원장과 동일 면의 기존 좌표 기록을 함께 확인했다.

710개 주소 식별. 대조 범위의 기존 대표값 또는 이전 증분에 연결할 수 있는 주소 205개, 같은 조건의 대표값을 찾지 못한 주소 505개(모델 233, 면 272). 505개는 이 시험의 대조 범위에서 얻은 후보이며 통합 DB 전체의 신규 고유 연구값 수는 미확정이다. UV·텍스처·런타임 결과에 상속 판정을 전파하지 않는다.

SQLite accepted 뷰는 기존 체크포인트의 정확한 주소 키를 사용한다. 이전 두 증분과 함께 사용할 수 있으며 정본 적용 전 별도 보관한다. 3-I 누적 식별 1,147곳, 잔여 162,626곳. review.py는 기존 3-H, Bulk19, 3-I 1차, 2차 고정 SQLite에 읽기 전용으로 접근한다.
{
  "reviewed": 710,
  "distinct_model_provider_groups": 456,
  "cache_states": {
    "absent": 710
  },
  "decisions": {
    "identified": 710
  },
  "linked_existing_addresses": 205,
  "unmatched_identified_addresses": 505,
  "unmatched_distinct_subjects_by_scope": {
    "face": 272,
    "model": 233
  },
  "identified_by_field": {
    "source_geometry_status": 438,
    "parent_or_self": 3,
    "geometry_is_inherited": 269
  },
  "cumulative_3i": 1147,
  "remaining": 162626,
  "delta_sha256": "db3063005cec2495e91cd44c4bbf08dfbe816fea9a8103998e3a2fca857d1fb2"
}

Library: libfile_cc78dd524c908191bdcea0a12f08c757
ZIP SHA256: b307862ed4723909708452651ef28077dbf753471d0d6e2fb23fd45e52871b44
