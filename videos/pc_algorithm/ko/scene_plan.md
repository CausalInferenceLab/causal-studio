# PC 알고리즘

[강의 노트북](../../../book/causal_discovery/02_pc_algorithm_ko.ipynb)

- 대상: 인과추론 채널 시청자(비전공자 포함). 길이 목표 8~10분, 나레이션 약 3,500자.
- 예시: 책과 같은 광고 예제(C 연말, T 광고, D 자연 수요, V 방문자, Y 매출). 노드 위치는 책의 `POS`와 같게 고정.
- 스타일: rdd 영상과 같은 화면 스타일. 노드 색은 C, T, D, V, Y마다 하나로 고정해 모든 장면에서 유지.
- 음성: ElevenLabs, rdd 목소리(`.env`의 `ELEVENLABS_VOICE_ID`).
- 숫자: p값은 3장면의 규칙(p > 0.05 → 독립)으로만 보여 주고, 개별 검정은 ✓/✗로만 표시.

- 유튜브 제목: Causal Discovery (1) 데이터만으로 인과 그래프를 찾는 법 | PC 알고리즘
- 썸네일: `../tools/thumbnail.py` (`ThumbnailPCKorean`) → `build/thumbnail.png` (Pretendard, 검정 배경, collider 노란 화살표)

## 장면 순서

1. [Hook](scenes/scene_01_hook.py) · [대본](narration/01_hook.txt)
   - 목표: 효과 추정은 그래프를 받는다, discovery는 그래프를 찾는다.
   - 화면: 인과 그래프가 지워지고 데이터 표만 남음 → 정답 그래프 소개 후 "?"로 가려짐.
2. [Three structures](scenes/scene_02_three_structures.py) · [대본](narration/02_three_structures.txt)
   - 목표: 사슬·갈림은 가운데를 고정하면 끊기고, 충돌은 이어진다.
   - 도입: "함께 움직인다 = 한쪽이 클 때 다른 쪽도 크거나 작은 경향" 정의.
   - 화면: 세 구조를 나란히, 가운데 고정 시 연결선이 끊김/생김.
   - 출처: 기초장 1절.
3. [Skeleton](scenes/scene_03_skeleton.py) · [대본](narration/03_skeleton.txt)
   - 목표: 모두 잇고 하나씩 지우기, sepset 기록. 독립 검정 장면을 따로 두지 않고, 독립의 뜻(광고·자연 수요, 연말끼리 비교)과 p > 0.05 규칙을 2단계 앞에서 짧게 설명.
   - 화면: 선 10개 → C–Y, T–D, T–Y, D–Y, C–V 순서로 지움(빨간 점선, 고정 변수 색칠), 옆에 sepset 장부가 쌓임.
   - 출처: 노트북 셀 13~14, `assets/pc_step*.svg`.
4. [Collider direction](scenes/scene_04_collider_direction.py) · [대본](narration/04_collider_direction.txt)
   - 목표: sepset에 가운데가 없으면 collider → T → V ← D.
   - 화면: T – V – D 강조, sepset 장부의 {C}에 V가 없음 표시 → 화살표.
   - 출처: 노트북 셀 17~19, 셀 10(T, D | C, V의 r = −0.32).
5. [Meek and CPDAG](scenes/scene_05_meek_cpdag.py) · [대본](narration/05_meek_cpdag.txt)
   - 목표: Meek 규칙 1로 V → Y, C – T와 C – D는 남음 → CPDAG.
   - 화면: Y → V 가정 시 모순 표시 → V → Y. C 주변 후보 세 그래프가 같은 흔적, T → C ← D는 탈락.
   - 출처: 노트북 셀 19, 21.
6. [Hidden confounder](scenes/scene_06_hidden_confounder.py) · [대본](narration/06_hidden_confounder.txt)
   - 목표: 숨은 교란 → 가짜 T – D, 방향 소실. 정리 후 책 안내.
   - 화면: C가 흐린 점선(기록 안 됨)으로 바뀜 → 결과 그래프. 마지막에 네 단계 요약.
   - 출처: 노트북 셀 29~31.
