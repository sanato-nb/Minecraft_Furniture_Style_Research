# P04-D4A 공식 셰이더 제한 시험

기존 보간 982면/2946 표본의 실제 mesh UV 재생성. 23개 원본 보간 PNG 전수 adjacent frame pair/metadata 후보 quantized tick, 5 고정 progress 원본 표본 대조. 공식 원본 GLSL import만 확장, EGL software GL, RGBA8 mip0 nearest zero padding, half tie 1 LSB 허용 그 외 exact. 실제 게임 Tick producer/UBO/atlas packing/mip/driver는 별도 진단. source/renderer byte 재배포 없이 메타/해시만. P04 PARTIAL 유지.
