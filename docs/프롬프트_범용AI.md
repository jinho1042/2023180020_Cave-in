# 배경 · 타일 · 기믹 · 아이템 · 아이콘 · UI 프롬프트 (PixelLab)

> 대상: **PixelLab MCP** (`create_image_pixen` 등). 예전 판은 ChatGPT·Gemini용이었고, 2026-11-30에 PixelLab용으로 다시 썼다.
> 기준: `개발문서v3.5.md` (12.2 구역 표, 12.6 기믹 목록, 8.2 룬, 8.4 각인, 14.1 HUD, 14.5 아트) · `config.py`의 `REGIONS` 색.
> 플레이어·적·보스·NPC·투사체는 [프롬프트_픽셀아트.md](프롬프트_픽셀아트.md).
> 상태 표시: ✅ 완료 · 🔶 진행 중 · ⬜ 아직. **작업 전에 0.5부터 본다.**

## 0. 공통 규칙

### 0.1 색 규칙 (14.5)

- **흰색과 빨간색은 적 공격 예고 전용이다.** 배경·타일·기믹에 순백색이나 선명한 빨강을 넓게 쓰지 않는다. `tools/bg_layer.py`가 흰빛·붉은빛이 1%를 넘으면 경고한다.
- 하늘색(`RGB 120,200,240`)은 **숨·공기** 표시 색이다. 안전지대·숨구멍·결정 숨주머니에만 쓰고, 배경에는 넓게 쓰지 않는다.
- 금색(`RGB 240,190,90`)은 **광석** 색이다. 광석·광맥 말고는 아껴 쓴다.
- 배경은 플레이어·발판보다 **어둡게** 한다. 구역 배경 `back`은 평균 밝기(최댓값 채널) 30 안팎이 기준 (R0 광산 26).

### 0.2 공통 스타일 (프롬프트 앞에 붙이기)

```
2D pixel art for a side-scrolling platformer, flat orthographic side view with no perspective,
underground buried ancient kingdom ruins, muted low-saturation colors, no text, no characters.
```

- 다른 게임 이름을 넣지 않는다 ("in the style of ..." 금지). 이 게임의 그림은 오리지널이어야 한다.
- 배경에 `seen from the side`만 쓰면 레일이 화면 안쪽으로 뻗는 원근 구도가 나온다. **`flat orthographic side view with no perspective, no vanishing point`** 를 꼭 넣는다.

### 0.3 구역 표

| 구역 | 폴더 | 대표 색 (`REGIONS.color`) | 구역 문구 (`[구역 문구]` 자리) |
|---|---|---|---|
| R0 광산 | `mine` | 120,85,55 갈색 | `a working mine tunnel with wooden support beams, hanging oil lanterns, warm brown earth` |
| R1 잊힌 회랑 | `corridor` | 90,100,125 청회색 | `a collapsed ancient stone corridor, broken arches and fallen pillars, blue-gray stone, faint rune carvings` |
| R2 이끼 동굴 | `moss` | 60,120,70 녹색 | `a damp cave overgrown with moss and giant mushrooms, dripping water, deep green tones` |
| R3 수정 광맥 | `crystal` | 130,90,200 보라 | `a cave vein full of violet crystal pillars, soft reflected light, abandoned scholar desks turned to crystal` |
| R4 침수 신전 | `temple` | 40,120,130 청록 | `a half-flooded ancient temple, carved teal stone, still water, sunken statues and waterweed` |
| R5 그림자 둥지 | `nest` | 40,50,90 남색 | `a dark nest of black cocoons and thick silk threads, deep navy shadows, very dim` |
| R6 왕의 묘실 | `tomb` | 170,130,60 황토 | `a royal tomb of golden-ochre stone, tall carved walls, ancient banners, dusty and silent` |

### 0.4 PixelLab 도구와 크기

| 종류 | 도구 | 뽑는 크기 | 메모 |
|---|---|---|---|
| 구역 배경 `back` · UI 화면 | `create_image_pixen` (`no_background` 끔, view `side`) | 640×360 | 2배 확대해 1280×720. 1회 |
| 패럴랙스 층 (`far` · `near_*`) | `create_image_pixen` (`no_background=true`) | 512×128 | 투명은 넓이 65,536px까지라 이 크기가 최대. 2배 확대해 1024×256 |
| 타일 | `create_sidescroller_tileset` (32px) 후보 | 32×32 | 첫 타일 묶음(T1)에서 정하고 여기 고친다 |
| 환경 · 기믹 · 아이템 | `create_image_pixen` (`no_background=true`) | 표의 크기 | 한 변은 4의 배수, 32 미만이면 정사각형(16·20·24·28)만 된다. 안 맞는 크기는 **4의 배수로 올려 뽑고 자른다** (예: 52×38 → 52×40) |
| 여러 프레임 (숨구멍 등) | 1프레임 `create_image_pixen` → `animate_image_pixminimax` | 표의 크기 | 적 작업 방법과 같다 ([프롬프트_픽셀아트.md](프롬프트_픽셀아트.md) 0.6 '적 작업 방법') |
| 아이콘 | `create_image_pixen` 또는 `create_image_pro` | 32×32 · 16×16 · 24×24 | 첫 아이콘 묶음(K1)에서 정하고 여기 고친다 |

- 결과 받기: `https://api.pixellab.ai/mcp/images/<job_id>/download` → **임시 폴더**(스크래치패드)에 받는다. 작업 폴더에는 다듬은 최종 파일만 둔다.
- 한 번에 작업 하나씩 요청하고 `wait_for_jobs`로 기다린다.

### 0.5 진행 상황 (작업 전에 여기부터 본다)

> **한 세션 = 한 묶음.** 다음 작업 = 아래 '묶음' 표에서 ⬜인 가장 앞 묶음. 묶음 안의 파일을 모두 끝내고 멈춘다.
> 파일을 하나 끝내면 그 장 표의 상태 칸을 ⬜ → ✅로, 묶음을 다 끝내면 묶음 표도 ✅로, 아래 요약 표의 개수를 고친다.
> 순서: **배경 → 타일 → 환경 → 기믹 → 아이템 → 아이콘 → UI** (배경·타일이 화면을 가장 많이 차지한다).
> 브랜치: `feat/bg-art`에서 이어서 한다. push는 한 장(배경 7구역 등)을 다 끝낸 뒤, 또는 세션을 끝낼 때.

| 상태 | 장 | 완료 | 비고 |
|---|---|---|---|
| ✅ | 1. 구역 배경 | 28 / 28 | 7구역 모두 완료 (최종 보스방 때문에 R6을 먼저 함) |
| ✅ | 2. 구역 타일 | 21 / 21 | 타일 그리기 코드(`systems/tiles.py`)와 7구역 모두 완료 (R6을 최종 보스방 때문에 먼저 함) |
| ✅ | 3. 환경 · 숨 | 12 / 12 (+ 안전지대 `safe_moss` `safe_glow`) | 최종 보스방용으로 `water` `water_top` `spring`(숨샘, 새로 추가) 먼저 함. `seat`(+`seat_lit`) `tablet`은 사용자 요청으로 먼저 함. NPC 소품까지 완료 |
| 🔶 진행 중 | 4. 기믹 | 12 / 16 | 최종 보스방용으로 `lever_gate`(아레나 문 겸용) 먼저 함. G1 부서지는 벽·G2 부서지는 것·G3 문 완료 (브랜치 `feat/bg-art-gimmick`). 다음: G4 스위치 · 상자 |
| ⬜ | 5. 아이템 | 0 / 7 | |
| ⬜ | 6. 아이콘 | 0 / 34 | |
| ⬜ | 7. UI 화면 | 0 / 3 | |

> **2026-12-13 최소판 빠른 에셋 (사용자 요청 '첫 라운드 에셋을 어색해도 최대한 빠르게', 브랜치 `feat/min-quick-assets`)**: 아래 표의 순서와 별개로 최소판(R0~R2)에 보이는 것만 한 장씩 뽑아 넣었다 (pixen 1회, 다시 뽑기 없음). 표의 ⬜는 그대로 두고, 제대로 만들 때 덮어쓴다.
> `gimmick/bolt_trap.png` · `item/` `ore` `rare_ore` `engraving` `map_stone` · `icon/` `hp_full` `hp_empty` · 룬 `rune_breath` `rune_burrow` `rune_brace` · 각인 12개(`parry_breath` `third_strike` `wind_step` `sharp_counter` `thorn_shell` `counter_wave` `breath_echo` `compass` `ore_magnet` `deep_lung` `long_handle` `stone_skin`) · `ui/title_bg.png`. 최소판에 안 나오는 `lever` `crystal_switch` `chest`, 핵·숫돌, 지도 아이콘, 엔딩(T20 전)은 안 함. 알려진 문제: 룬 아이콘 3개의 배경판이 제각각, `rune_brace`는 풀 덮인 흙 블록, 나침반 아이콘에 빨간 선

**묶음 (세션 단위)**

| 상태 | 묶음 | 파일 |
|---|---|---|
| ✅ | B0. R0 광산 배경 | `bg/mine/` back · far · near_top · near_bottom |
| ✅ | B1. R1 잊힌 회랑 배경 | `bg/corridor/` 4장 |
| ✅ | B2. R2 이끼 동굴 배경 | `bg/moss/` 4장 |
| ✅ | B3. R3 수정 광맥 배경 | `bg/crystal/` 4장 |
| ✅ | B4. R4 침수 신전 배경 | `bg/temple/` 4장 |
| ✅ | B5. R5 그림자 둥지 배경 | `bg/nest/` 4장 |
| ✅ | B6. R6 왕의 묘실 배경 | `bg/tomb/` 4장 |
| ✅ | X1. 최종 보스방 기믹 (사용자 요청) | `lever_gate`(+눕힌 `lever_gate_h`) `water` `water_top` `spring` + 그리기 코드 |
| ✅ | T1. 타일 R0·R1 (그리기 코드는 T4 때 만듦) | `tile/mine/` `tile/corridor/` 각 3장 |
| ✅ | T2. 타일 R2·R3 | `tile/moss/` `tile/crystal/` 각 3장 |
| ✅ | T3. 타일 R4·R5 | `tile/temple/` `tile/nest/` 각 3장 |
| ✅ | T4. 타일 R6 + 타일 그리기 코드 | `tile/tomb/` 3장 |
| ✅ | E1. 숨 · 물 | `seat` `air_vent` `air_vent_moss` `water` `water_top` (`seat` `water` `water_top`은 보스방 묶음·사용자 요청으로 먼저 끝냄) |
| ✅ | E2. 위험 · 석판 | `spike` `acid` `tablet` (`tablet`은 사용자 요청으로 먼저 끝냄) |
| ✅ | E3. NPC 소품 | `carver_altar` `camp` `forge` |
| ✅ | G1. 부서지는 벽 | `crack_wall` `soil_wall` `hard_soil_wall` `ore_vein_wall` |
| ✅ | G2. 부서지는 것 (나머지) | `ore_chunk` `break_floor` `air_crystal` `thorn_vine_wall` |
| ✅ | G3. 문 | ~~`lever_gate`~~ (보스방 묶음에서 끝냄) `one_way` `shadow_curtain` `seal_door` |
| ⬜ | G4. 스위치 · 상자 | `lever` `crystal_switch` `bolt_trap` `chest` |
| ⬜ | I1. 광석 · 숫돌 | `ore` `rare_ore` `engraving` `whetstone` |
| ⬜ | I2. 핵 | `core_crystal` `core_temple` `core_nest` |
| ⬜ | K1. 룬 아이콘 | 룬 6개 |
| ⬜ | K2. 각인 아이콘 (곡괭이) | `third_strike` `quick_hands` `long_handle` `miners_grit` `last_stand` |
| ⬜ | K3. 각인 아이콘 (숨) | `deep_lung` `parry_breath` `steady_breath` `thrifty_breath` `first_breath` |
| ⬜ | K4. 각인 아이콘 (굴착 · 결정) | `wind_step` `long_dash` `dash_strike` `mirror_crystal` |
| ⬜ | K5. 각인 아이콘 (공용 1) | `counter_wave` `sharp_counter` `stone_skin` `thorn_shell` |
| ⬜ | K6. 각인 아이콘 (공용 2) | `compass` `ore_magnet` `breath_echo` |
| ⬜ | K7. HUD · 지도 아이콘 | 7개 |
| ⬜ | U1. 타이틀 | `title_bg` |
| ⬜ | U2. 엔딩 (선택) | `ending_seal` `ending_open` |

**한 묶음 진행 순서 (새 세션에서 이것만 보고 이어 할 수 있게)**
1. CLAUDE.md 2장대로 git 확인 → 브랜치 `feat/bg-art`. `get_balance`로 생성 횟수 확인.
2. 묶음의 파일을 하나씩 요청 → `wait_for_jobs` → 임시 폴더에 받아 눈으로 확인. 마음에 안 들면 **다시 뽑기 전에 스크립트로 고칠 수 있는지** 먼저 본다 (지우기·자르기·덩어리 남기기, 1.2 참고).
3. 다듬어서 `assets/images/...`에 저장 (배경은 `tools/bg_layer.py`).
4. 게임 화면으로 확인한다. 배경이면 그 구역 방에서 플레이어·발판이 배경보다 잘 보이는지, 카메라를 움직였을 때 이음새가 없는지.
5. 이 문서의 ⬜/✅·개수·'알려진 문제'를 고치고 커밋 (`feat: R1 회랑 배경 4층 추가·적용 — ...`). 묶음 표를 ✅로, 요약 표의 '다음'을 다음 묶음으로 고치고 멈춘다.

---

## 1. 구역 배경 — `assets/images/bg/<폴더>/`

구역마다 **4장**. 코드(`systems/background.py`, `config.BG_LAYERS`)가 먼 층부터 겹쳐 그린다. 그림이 하나도 없는 구역은 예전처럼 구역 색으로 칠한다.

| 파일 | 최종 크기 | 그리는 법 | 내용 |
|---|---|---|---|
| `back.png` | 1280×720 | 화면 고정 | 가장 먼 벽. 투명 없음 |
| `far.png` | 가로 자유 × 256 | 카메라 x의 0.3배로 움직이며 가로로 반복. 그림 아래쪽이 화면 y=200 | 먼 실루엣 (구조물·바위) |
| `near_bottom.png` | 가로 자유 × 256 이하 | 0.6배, 화면 맨 아래에 붙임 | 바닥에서 솟은 실루엣 (대부분 발판에 가려짐) |
| `near_top.png` | 가로 자유 × 256 이하 | 0.6배, 화면 맨 위에 붙임 | 천장에 매달린 실루엣 |

세로는 화면에 고정이다 (방이 높아도 층이 따라 내려오지 않는다). 위치·배율을 바꾸려면 `config.BG_LAYERS`.

### 1.1 프롬프트

**`back`** — `create_image_pixen` 640×360, view `side`, detail `medium detail`
```
2D pixel art background for a side-scrolling platformer, flat orthographic side view with no perspective,
no vanishing point. The back wall of [구역 문구] seen straight on: [벽에 보일 것].
Muted low-saturation dark [대표 색 이름] colors, very dark overall, low contrast,
no floor, no text, no characters.
```

**`far`** — `create_image_pixen` 512×128, `no_background=true`, view `side`, detail `low detail`
```
Pixel art parallax silhouette strip for a side-scrolling [구역 이름] level, flat side view.
Distant dark silhouettes of [구조물들], separate groups standing on the bottom edge
with wide empty transparent gaps between them. No people, no figures, no animals.
Very dark muted [색], almost black, flat shading, no light sources, no text.
```

**`near_top`** — 같은 설정
```
Pixel art parallax foreground strip for a side-scrolling [구역 이름] level, flat side view,
hanging down from the top edge: dark silhouettes of [매달린 것들]. Separate groups attached
to the top edge, the lower half completely empty. No loops, no nooses, no people.
Very dark muted [색], almost black, flat shading, no light, no text.
```

**`near_bottom`** — 같은 설정
```
Pixel art parallax foreground strip for a side-scrolling [구역 이름] level, flat side view,
rising up from the bottom edge: large dark silhouettes of [솟은 것들]. Every object rests directly
on the bottom edge, separate groups with empty transparent gaps between them. No floating pieces,
no people. Very dark muted [색], almost black, flat shading, no light, no text.
```

> 예고 번쩍임이 흰색·빨간색이므로 밝은 흰빛·붉은빛이 넓게 들어간 결과는 버린다. 등불은 **작은 주황 점** 정도만.

### 1.2 다듬기 (`tools/bg_layer.py`)

```
python tools/bg_layer.py <출력.png> <원본.png> [--dim 0.35] [--desat 0.3] [--haze r,g,b,k]
                         [--keep-edge top|bottom] [--crop-y y0,y1] [--erase x,y,w,h ...] [--seamless]
                         [--max-bright n]
```

- Pixen은 투명 띠를 **스프라이트 시트처럼 꽉 채우는** 경향이 있다 ("아래쪽 절반 비우기"를 잘 안 지킴). 다시 뽑기보다:
  - `--keep-edge top|bottom`: 그 가장자리에 닿은 덩어리만 남긴다 (허공에 뜬 조각 제거).
  - `--crop-y`: 쓸 세로 범위만 자른다 (위 띠 아래쪽에 바닥 돌기가 딸려 올 때).
  - `--erase`: 원본 좌표 사각형을 지운다 (사람 실루엣 등).
  - `--max-bright n`: 최댓값 채널이 n 이상인 칸을 지운다. 투명 띠인데 뒤를 **옅은 벽·천장·바닥으로 꽉 채운** 장면이 나왔을 때 어두운 실루엣만 남긴다 (R2 `far`: 실루엣 ≈10~40, 옅은 벽 ≈85~125 → `--max-bright 45`). 그다음 테두리를 `--erase`로 지우고 `--keep-edge`.
- `--seamless`: 전부 투명한 세로줄이 있으면 그 가운데서 돌려 붙이고(그림 그대로), 없으면 좌우 반전본을 붙인다(가로 2배).
- `--haze`: 먼 층을 `back`의 평균 색 쪽으로 섞어 발판처럼 안 보이게 한다. 먼 층의 까만 사각 덩어리는 진짜 발판과 헷갈린다.
- 기본 값 (R0에서 정함): `back` `--dim 0.35 --desat 0.3` · `far` `--haze <back 평균색>,0.75` · `near_top` `--dim 0.5 --desat 0.4` · `near_bottom` `--dim 0.6 --desat 0.85`.

### 1.3 구역별 상태

| 상태 | 구역 | 파일 | PixelLab job / 처리 |
|---|---|---|---|
| ✅ | R0 광산 | `back` | `9942ac1f-786a-498d-af14-7a2e4d174acf` (벽: 나무 지지대·가로보·등불). `--dim 0.35 --desat 0.3`. 1차 `a0daf4da…`는 원근 구도라 버림 |
| ✅ | R0 광산 | `far` | `37ee57f9-a9cc-4283-a629-d052de00e063` (비계·도르래 탑·광차). 사람 실루엣 3개 `--erase 0,57,15,27 213,59,17,25 420,57,17,21`, `--seamless --haze 22,15,11,0.75` |
| ✅ | R0 광산 | `near_top` | `563fb1a6-b408-42c7-8921-1e48169ca878` (밧줄·사슬·부러진 보). `--crop-y 0,92 --keep-edge top --seamless --dim 0.5 --desat 0.4` |
| ✅ | R0 광산 | `near_bottom` | `8c36b1fa-2aba-4241-bd0a-857683d8f6b6` (돌무더기·광차·곡괭이). `--keep-edge bottom --seamless --dim 0.6 --desat 0.85` |
| ✅ | R1 잊힌 회랑 | `back` | `dfacffa8-1f89-46cc-afec-c42f8f365da5` (벽: 무너진 아치·기울어진 기둥·돌무더기). 원본이 무채색 회색이라 `--dim 0.38 --haze 18,23,36,0.35`로 청회색을 입힘 (밝기 27) |
| ✅ | R1 잊힌 회랑 | `far` | `cd7ae3e9-ec74-4281-8536-964afe2242ca` (위: 무너진 벽 띠 / 아래: 들보 밑 기둥·쓰러진 기둥 두 줄로 나옴). 아래 줄만 `--crop-y 70,121 --keep-edge bottom --seamless --haze 13,15,21,0.8` (기본 haze 색 = back 평균이면 벽보다 밝아 떠 보여서 더 어두운 색으로). 1차 `9878486d…`는 위 가장자리까지 꽉 차 화면 중간에 잘린 선이 생겨 버림 |
| ✅ | R1 잊힌 회랑 | `near_top` | `a0b17e3d-4cb0-45b1-aea0-355dbe9dce6b` (천장 띠·매달린 돌·뿌리, 아래쪽에 바닥 줄이 딸려 옴). `--crop-y 0,64 --keep-edge top --seamless --dim 0.5 --desat 0.4`. 1차 `f6a14c53…`는 둥근 창 같은 원이 줄지어 버림 |
| ✅ | R1 잊힌 회랑 | `near_bottom` | `0deb3f6f-59bb-4769-8cc3-458b6fae4a44` (무너진 돌·돌무더기·기둥 그루터기, 붉은 테두리 있음 → `--desat 0.85`로 사라짐). 발판처럼 보이는 네모 블록 `--erase 417,36,37,36 103,44,35,26`, `--keep-edge bottom --seamless --dim 0.6 --desat 0.85` |
| ✅ | R2 이끼 동굴 | `back` | `e60b6ef5-117e-42e6-a4d0-c67c993bcb09` (벽: 거대 버섯·이끼 커튼·덩굴, 아래에 바닥 줄). `--dim 0.5 --desat 0.3 --haze 14,30,18,0.35` (밝기 26, 평균색 19,26,16). 버섯 줄기가 밝아 haze로 대비를 낮춤. 1차 `77231b70…`는 화면 가운데를 가로지르는 이끼 선반이 발판처럼 보여 버림 → 프롬프트에 `No ledges, no shelves, no platforms, no horizontal lines` 추가 |
| ✅ | R2 이끼 동굴 | `far` | `4b1655ee-d253-4e9d-affa-b55ad531d586` (거대 버섯·석순). 투명 띠 대신 천장·바닥·옅은 동굴 벽까지 꽉 찬 장면으로 나옴 → `--max-bright 45 --erase 0,0,14,128 498,0,14,128 0,0,512,12 350,12,52,34 14,12,16,14 --crop-y 0,113 --keep-edge bottom --seamless --haze 12,17,11,0.8` (테두리·종유석 지우고 바닥 줄 위까지만) |
| ✅ | R2 이끼 동굴 | `near_top` | `279958ec-3f6b-421d-a25c-3d7c0cdac907` (매달린 뿌리·덩굴·거꾸로 난 버섯). `--keep-edge top --seamless --dim 0.5 --desat 0.4`. 원본이 아래 끝(y≈120)까지 내려와 세로 256으로 둠 |
| ✅ | R2 이끼 동굴 | `near_bottom` | `ddff2c2f-8463-47ac-a690-73b0e2eaae39` (이끼 바위·버섯·고사리·뿌리 그루터기, 시트처럼 여러 줄). `--keep-edge bottom --seamless --dim 0.6 --desat 0.85`로 아래 줄만 남음 |
| ✅ | R3 수정 광맥 | `back` | `f2afda47-eedf-447d-9edb-7f07a686019f` (벽: 수정 기둥·매달린 수정·수정에 먹힌 책장·책상·창, 아래에 돌바닥 줄). 프롬프트에 R2의 `No ledges, no shelves across the wall, no platforms, no horizontal lines` 넣음. 원본이 연보라·회색이라 `--dim 0.45 --haze 30,16,48,0.3`으로 보랏빛을 살림 (밝기 31, 평균색 24,17,31). desat을 넣으면 게임에서 청회색으로 보였음 |
| ✅ | R3 수정 광맥 | `far` | `4caefdf9-d0d6-4709-8e1c-2ce35f927cdf` (바닥에서 솟은 수정 첨탑·기운 수정·돌무더기, 위에 매달린 수정은 `--keep-edge bottom`으로 사라짐). `--keep-edge bottom --seamless --haze 16,12,20,0.75`. 1차 `0e30cec8…`는 열주·천장이 위 가장자리까지 꽉 차 버림, 2차 `ecd9f7a2…`는 어두운 동굴 벽이 꽉 찬 장면이라 버림 → `far`도 `near_bottom`처럼 **"rising up from the bottom edge … Every object rests directly on the bottom edge"** 문구로 쓰니 됨 |
| ✅ | R3 수정 광맥 | `near_top` | `fe24d13d-2cc8-4714-b502-ee73f18c03d4` (돌 천장 띠·회백색 종유석, 아래에 바닥 줄·오른쪽 끝에 벽이 딸려 옴). 오른쪽 벽을 `--erase`로 지우면 천장 띠에 구멍이 나서 **원본을 x 0~478로 미리 자른 뒤** `--crop-y 0,82 --keep-edge top --seamless --dim 0.45 --desat 0.3 --haze 30,20,42,0.35` (세로 164, 가로 1912) |
| ✅ | R3 수정 광맥 | `near_bottom` | `5c88dd46-8503-4fb4-852d-d9e8ae74f6a8` (돌무더기·책 더미·큰 수정 무리·책상·책장, 위에 떠 있는 수정 꽃은 `--keep-edge bottom`으로 사라짐). `--keep-edge bottom --seamless --dim 0.35 --desat 0.5` (밝기 24) |
| ✅ | R4 침수 신전 | `back` | `be5fe188-c39d-4188-aa7f-1c571a03b944` (벽: 청록 돌기둥·물결·물고기 부조·벽감의 여신상·늘어진 수초, 아래에 돌바닥 줄). R2의 `No ledges, no shelves across the wall, no platforms, no horizontal lines` 넣음. `--dim 0.45 --desat 0.2 --haze 12,32,34,0.3` (밝기 30). 한 번에 됨 |
| ✅ | R4 침수 신전 | `far` | `8b9d3a21-5eb8-406a-ac9d-31d022fe3f54` (R3처럼 '바닥에서 솟은' 문구: 부러진 기둥·작은 사당 지붕 2개·수초 줄기, 뒤에 옅은 회색 아치 띠·아래에 벽돌 바닥 띠·위에 매달린 수초가 딸려 옴). 회색 아치는 `--max-bright`로는 기둥 밝은 칸(≈25~58)과 안 갈려서 **무채색 칸(최댓값 ≥28, 채널 차 ≤8)을 미리 지운 뒤** `--erase 466,0,30,18 496,0,16,99 245,0,104,99 --crop-y 0,99 --keep-edge bottom --seamless --haze 9,20,21,0.78` (세로 198). 245,0,104,99는 '기운 거대 석상'이 엎드려 기는 사람처럼 보여 지운 것 |
| ✅ | R4 침수 신전 | `near_top` | `b29cd73c-8788-4631-a481-42369a41c253` (돌 천장 띠·종유석·수초·뿌리 줄기, 프롬프트에 `No walls, no pillars, no floor, no lamps` 넣음). `--keep-edge top --seamless --dim 0.5 --desat 0.4 --haze 10,24,26,0.4` (원본이 갈색 기운 검정이라 청록 haze, 밝기 17). 뿌리가 아래 끝까지 내려와 세로 256 |
| ✅ | R4 침수 신전 | `near_bottom` | `fea5047d-f46d-4610-8a84-90e306d316f6` (돌무더기·기둥 그루터기·갈대, 낮게 깔림). `--crop-y 72,128 --keep-edge bottom --seamless --dim 0.4 --desat 0.5` (세로 112, 밝기 20). 1차 `2f7145f1…`는 기둥·벽돌 벽이 띠 전체를 꽉 채워 버림 → 물건 수를 줄이고 `the upper half completely empty and transparent. No walls, no background` 넣으니 됨 |
| ✅ | R5 그림자 둥지 | `back` | `746e74d2-25e7-4aff-83ce-273148cfcdc4` (벽 전체에 크고 작은 검은 고치·그 사이로 얽힌 청회색 실·늘어진 실 가닥). `--dim 0.4 --desat 0.35 --haze 12,15,34,0.35` (밝기 26, 평균색 16,18,26). 실이 하늘색(숨 색)에 가까워 desat·haze로 낮춤. 1차 `76b5a577…`는 벽돌 선반이 가로로 지나가고 흰 뼈가 있어, 2차 `78ee3fc1…`는 계단식 벽돌 구조물이 발판처럼 보여 버림 → `Only rock, cocoons and silk, no bricks, no stone blocks, no stairs` 넣으니 됨 |
| ✅ | R5 그림자 둥지 | `far` | `319a73f2-5462-49a6-b86b-d477b3ab46fc` (R3처럼 '바닥에서 솟은' 문구 + `the upper part completely empty and transparent. No walls, no background`: 고치 더미·실 감긴 부러진 기둥·실 첨탑·실 천막). 양 끝에서 잘린 고치 더미·천막이 이음새에서 맞지 않아 `--erase 0,0,41,128 474,0,38,128 --keep-edge bottom --seamless --haze 11,12,19,0.75` (back 평균색보다 어둡게). 한 번에 됨 |
| ✅ | R5 그림자 둥지 | `near_top` | `733c0080-b660-41e8-a804-149213d1622c` (바위 천장 띠·처진 실 휘장·실에 매달린 고치). `--crop-y 0,112 --keep-edge top --seamless --dim 0.5 --desat 0.4 --haze 10,12,24,0.3` (세로 224, 밝기 14). 한 번에 됨 |
| ✅ | R5 그림자 둥지 | `near_bottom` | `3c14a820-83f9-429a-b45d-76306243f043` (실 덮인 바위 더미·실 감긴 기둥·고치, 아래 바닥 띠로 모두 이어짐). 원본이 초록빛이라 `--keep-edge bottom --seamless --dim 0.4 --desat 0.85 --haze 10,12,24,0.3` (밝기 24). 1차 `34fa51e4…`는 작은 고치 더미가 웅크린 사람처럼 보여, 3차 `081b8690…`는 휘장 덩어리가 허공에 떠서 버림 |
| ✅ | R6 왕의 묘실 | `back` | `5c6c3372-1d1f-4c92-80ff-1fc1ff5acdff` (벽: 왕 부조·기둥·늘어진 깃발·석관 벽감, 비스듬한 빛줄기). 원본이 회갈색 쪽이라 `--dim 0.42 --desat 0.1 --haze 34,24,10,0.25`로 황토빛을 살림 (밝기 28, 평균색 28,21,13). 가로 처마 줄이 하나 있지만 어두워서 발판처럼 안 보임 |
| ✅ | R6 왕의 묘실 | `far` | `3101529c-1e7d-4aa0-871b-7126e5a0f306` (오벨리스크·왕 좌상·열주·작은 신전, 아래에 계단 있는 바닥 띠). 작은 항아리 3개가 사람처럼 보여 `--erase 175,86,24,15 350,86,16,15 395,86,28,15`, 바닥 띠 위까지 `--crop-y 0,101 --keep-edge bottom --seamless --haze 16,12,7,0.8` (세로 202) |
| ✅ | R6 왕의 묘실 | `near_top` | `8f4b4b01-5697-43f7-8fb8-7269157f440f` (천장 띠·찢긴 깃발·사슬·종유석). 흰 네모 선 `--max-bright 243`, 바닥까지 내려온 기둥 2개·올가미 묶음·고리 달린 밧줄 `--erase 172,13,34,115 476,13,36,115 252,13,60,95 196,13,34,95`, `--crop-y 0,108 --keep-edge top --seamless --dim 0.5 --desat 0.4`. 1차 `7f238530…`는 벽·기둥이 아래까지 꽉 차고 흰 거미줄·밝은 등불이 있어 버림 → 프롬프트에 `No walls, no pillars, no lamps, no cobwebs` 추가 |
| ✅ | R6 왕의 묘실 | `near_bottom` | `55d26f83-fe26-46f9-9979-b1e4e64d2f28` (석관·기둥 그루터기·항아리·돌무더기, 떠 있는 석상 머리는 `--keep-edge bottom`으로 사라짐). 기본 값은 밝고(32) 회색이라 `--keep-edge bottom --seamless --dim 0.3 --desat 0.6` (밝기 16) |

**알려진 문제**
- R0 `near_top`·`near_bottom`은 빈 세로줄이 없어 좌우 반전으로 이었다 (2048px마다 대칭이 반복됨).
- R0 `back`은 가로로 같은 칸이 반복되는 벽이라 좀 단조롭다. 화면 고정이라 움직여도 그대로다.
- R1 `near_top`·`near_bottom`도 좌우 반전으로 이었다. R1 `far`는 세로 102px로 낮고 기둥이 비슷하게 반복된다.
- R2 `near_top`은 좌우 반전으로 이었고 세로 256 전부를 써서 화면 위쪽 1/3을 덮는다 (어둡게 해 둠). R2 `far`는 왼쪽 큰 버섯 갓이 원본 왼쪽 끝에서 잘려 이음새 근처에 세로로 곧은 면이 있다.
- R3 `near_top`은 좌우 반전으로 이었다 (1912px마다 대칭). R3 `back`의 매달린 수정·책장이 가로로 비슷하게 반복된다. `near_bottom` 책장 위의 회백색 얼룩(원본의 수정 조각)은 어둡게 해 눈에 띄지 않는다.
- 게임 화면 확인: 안전지대가 있는 방(R3_01 등)은 초록 빛이 덮여 배경이 밝고 푸르게 보인다. 구역 색은 안전지대가 없는 방(R3_02)에서 본다.
- R4 `near_top`·`near_bottom`은 좌우 반전으로 이었다. `near_bottom`은 낮은 돌무더기·그루터기가 비슷하게 반복되지만 대부분 발판에 가려진다. `far`는 석상을 지워 기둥 2개·사당 2개·갈대만 남아 조금 단출하다.
- R5 `near_top`·`near_bottom`은 좌우 반전으로 이었다. `near_bottom` 기둥 사이에 가로 실이 걸려 있지만 어둡고 대부분 발판에 가려진다. `back`의 실 줄이 조금 촘촘해 화면이 바쁘게 보일 수 있다 (밝기는 26으로 낮음).
- R6 `near_top`·`near_bottom`은 좌우 반전으로 이었다. R6 `far`의 열주 들보가 화면 가운데쯤 가로로 있지만 haze로 어두워 발판처럼 보이진 않는다. `near_bottom`의 네모난 기둥 그루터기는 대부분 바닥 발판에 가려진다.
- Pixen 투명 띠는 **위아래 두 줄로 나뉜 그림**이 자주 나온다 (R1 `far`·`near_top`). 다시 뽑기 전에 `--crop-y`로 한 줄만 쓸 수 있는지 본다. **뒤가 꽉 찬 장면**(R2 `far`)이면 `--max-bright`.

---

## 2. 구역 타일 — `assets/images/tile/<폴더>/`

발판은 크기가 제각각인 사각형이라 코드(`systems/tiles.py`)가 타일을 **반복해서 채운다.** 가로는 월드 격자에 맞춰 옆 발판과 이어지고, 세로는 발판 윗면에서 아래로 쌓는다. 배경과 같은 픽셀 크기가 되게 **2배로 그린다** (`config.TILE_SCALE`, 32px 그림 = 화면 64px). 그림이 없는 구역은 예전처럼 도형(`COLOR_SOLID`·`COLOR_ONEWAY`)으로 그린다.

| 파일 | 크기 | 내용 |
|---|---|---|
| `solid.png` | 32×32 | 바닥·벽 안쪽 채움. 위아래·좌우로 이어져야 한다 |
| `solid_top.png` | 32×32 | 발판 맨 위 한 칸 (위쪽에 구역 장식, 아래 끝이 `solid` 위 끝과 이어짐). 천장에 붙은 벽(윗면이 방 꼭대기)에는 안 그린다 |
| `oneway.png` | 32×(그림 높이) | 아래에서 뚫고 올라갈 수 있는 얇은 발판. 충돌 높이(16)와 상관없이 그림 높이만큼 그린다 (R6은 32×11) |

**만드는 법 (R6에서 정함)**
- `create_sidescroller_tileset` (standard, `tile_size` 32, `transition_size` 0.25, `lower_description` = 몸통 재료, `transition_description` = 윗면 장식). 그림 주소는 `.../sidescroller-tilesets/<id>/image` (리다이렉트라 `curl -L`), 칸 위치는 `/metadata`의 `bounding_box`.
- 결과는 **모서리 기준(wang) 4×4**다. 네 모서리가 모두 `lower`인 칸(`wang_0`) = 몸통, 위 두 모서리가 `upper`인 칸(`wang_12`) = 윗면인데 **윗면 칸의 위쪽 절반이 비어 있다.** 그래서
  - `solid` = `wang_0`을 세로로 16px 돌린 것 (아래 절반 + 위 절반),
  - `solid_top` = `wang_12`의 아래 절반(장식 + 돌) + `wang_0`의 위 절반. 이렇게 하면 `solid_top` 아래 끝 → `solid` 위 끝이 원본 그대로 이어진다.
- 색: 원본 금색이 광석 색(0.1)과 겹칠 만큼 밝아서 HLS로 밝기 ×0.75, 채도 ×0.65.
- `oneway`는 `create_image_pixen` 32×32 (투명)로 뽑아 그림이 있는 줄만 잘라 쓴다. 색은 같은 방법으로 맞춘다.

| 구역 | 몸통 재료 (`solid`) | 윗면 장식 (`solid_top`) | 발판 재료 (`oneway`) | 상태 |
|---|---|---|---|---|
| R0 광산 | `dark packed brown earth and rock` | `packed dirt and small pebbles` | `wooden plank with iron nails` | ✅ ✅ ✅ |
| R1 잊힌 회랑 | `dark blue-gray stone bricks` | `worn flagstone edge` | `broken stone ledge` | ✅ ✅ ✅ |
| R2 이끼 동굴 | `dark damp green-gray rock` | `a thin layer of green moss` | ~~`a giant mushroom cap shelf`~~ 윗면 띠를 잘라 씀 | ✅ ✅ ✅ |
| R3 수정 광맥 | `dark violet-gray rock` | `small violet crystal sprouts` | ~~`a flat crystal slab`~~ 윗면 띠를 잘라 씀 | ✅ ✅ ✅ |
| R4 침수 신전 | `dark carved teal stone` | `wet stone with a thin waterline` | ~~`a carved temple ledge`~~ 윗면 띠를 잘라 씀 | ✅ ✅ ✅ |
| R5 그림자 둥지 | `dark navy rock` | `sticky black silk strands` | `a taut bundle of silk threads` | ✅ ✅ ✅ |
| R6 왕의 묘실 | `dark golden-ochre stone blocks` | `a carved golden trim` | `a gilded stone beam` | ✅ ✅ ✅ |

(상태 칸 순서: `solid` `solid_top` `oneway`)

| 구역 | PixelLab job / 처리 |
|---|---|
| R0 광산 | 타일셋 `bb9eace5-62d3-4fae-89b7-afb0e3ec386c` (몸통 문구에 `, muted, low saturation`) → R6 방법으로 `solid`·`solid_top`. 몸통이 어두워(밝기 41, back 26) RGB ×1.3, 윗면 흙 띠(y 0~9)는 광석 금색에 가까워 HLS 밝기 ×0.75·채도 ×0.65. `oneway` = pixen `3cf6e247-b83b-4e4f-abbc-a2a4a7043fc2` (판자 두 장이 나옴) → 위 판자 한 장 x 1~30, y 1~12만 잘라 **30×12** (양 끝 보라 못 자국이 30px마다 판자 이음매처럼 보임), 밝기 ×0.8·채도 ×1.15 (그대로면 분홍빛 회색이라 떠 보임) |
| R1 잊힌 회랑 | 타일셋 `d532a883-185c-462d-ba64-efec2515dc80` (몸통 문구에 `, muted, low saturation`) → R6 방법으로 `solid`·`solid_top`, 색 보정 없음 (몸통 밝기 63, back 27). `oneway`는 pixen `22fe2504…`가 둥근 돌덩이 하나라 반복하면 끊겨 버리고, **`solid_top`의 위 13줄(판석 띠 + 아래 어두운 그림자 줄)을 잘라 32×13**으로 씀 (타일셋에서 나와 좌우로 이어짐) |
| R2 이끼 동굴 | 타일셋 `2cdf9909-5c8d-4e04-8b07-32acb4e2977d` (몸통 문구에 `, muted, low saturation`) → R6 방법으로 `solid`·`solid_top` (몸통 밝기 61, back 26). 윗면 이끼가 형광 연두(103,177,27)라 `solid_top` 위 12줄만 HLS 밝기 ×0.75·채도 ×0.6 (안전지대 초록과도 덜 겹침). `oneway`는 pixen `abe21e15…`(회색 알약 모양, 끝이 둥글어 안 이어짐)·`e59e125e…`(버섯 갓 일부를 크게 그림) 둘 다 못 써서 R1처럼 **`solid_top` 위 13줄(이끼 띠 + 어두운 그림자 줄)을 잘라 32×13** |
| R3 수정 광맥 | 타일셋 `627dcaaa-4694-4a8f-9e94-012b41cc1c9e` (몸통 문구에 `, muted, low saturation`) → R6 방법으로 `solid`·`solid_top`. 윗면에 수정 싹은 안 나오고 보라 돌 테두리로 나옴 (그대로 씀). 몸통(밝기 63)이 배경의 회보라 수정 기둥과 섞여 보여 `solid` 전체와 `solid_top` 13줄 아래를 RGB ×1.2. `oneway`는 pixen `77235aa2…`가 4px 두께 줄이라 너무 얇아 **`solid_top` 위 13줄을 잘라 32×13** (밝히기 전) |
| R4 침수 신전 | 타일셋 `d40a38b8-e7cd-4f4f-a90b-0d30240fa819` (몸통 문구에 `, muted, low saturation`) → R6 방법으로 `solid`·`solid_top`, 색 보정 없음 (몸통 밝기 73, back 30). 윗면은 밝은 청록 판석 테두리로 나옴. `oneway`는 pixen `8ed0bce5…`가 양 끝이 둥근 선반 + 밑에 갈색 벽돌이라 안 이어져 **`solid_top` 위 13줄을 잘라 32×13** |
| R5 그림자 둥지 | 타일셋 `40c141f9-cd60-45b3-b609-eed525a129eb` (몸통 문구에 `, muted, low saturation`) → R6 방법으로 `solid`·`solid_top`. 윗면에 실은 안 나오고 짙은 남색 돌 테두리로 나옴 (그대로 씀). 몸통이 어두워(밝기 49, back 26) 둘 다 RGB ×1.25 (→ 61). `oneway` = pixen `a76ec5d6-b504-47f7-a169-1ea02dfe6347` (`thin horizontal taut bundle of thick dark gray-navy silk threads ... seamless tileable left and right`) → 6px 꼰 실 한 가닥 (y 13~18, 좌우로 이어짐). 다른 구역 발판만큼 두껍게 하려고 **가닥 두 줄을 쌓아 32×12** (아래 줄은 16px 밀고 밝기 ×0.8) |
| R6 왕의 묘실 | 타일셋 `26c40b9c-917e-4d0e-bf2b-efc5bb9babe0` (base tile `0a76ddf0-fabc-4ce3-8125-f24082b0aa3f`, 몸통 문구에 `, muted, low saturation` 덧붙임) → 위 방법으로 `solid`·`solid_top`. `oneway` = pixen `f5f0d622-679b-45d4-b943-88b30a0b53f9` (`horizontal gilded stone beam ... seamless tileable left and right`), y 11~22만 잘라 32×11. 게임에서 몸통 밝기 ≈75로 배경(28)보다 확실히 밝고, 벽돌 크기가 배경과 맞음 |

---

## 3. 환경 · 숨 — `assets/images/env/`

모두 `no_background=true`. 프롬프트는 0.2 공통 스타일 뒤에 붙인다.

| 상태 | 파일 | 크기 | 프롬프트 |
|---|---|---|---|
| ✅ | `seat.png` · `seat_lit.png` | 34×27 (화면 68×54) | 안전지대 앉는 자리 (TILE_SCALE배, `config.SEAT_IMAGE`). pixen 48×32 job `d491d9c3-70d0-4312-92a2-5f9a9d8a2525` (direction south, `single isolated object on transparent background ... perfectly flat orthographic front view, no perspective, no angle, symmetrical. A low wide gray stone bench ... small upright rectangular stone backrest slab standing straight in the center ... One simple upright vertical rune glyph carved straight in the center of the backrest, glowing faint pale green. Nothing else, no ground, no walls.`). 비스듬한 3/4 구도로 나온 앞 판(`65b83b1e`)은 룬이 기울어 보여 바꿈. 흰빛에 가까운 룬을 꺼짐(66,100,76)/켜짐(165,250,185, 마지막으로 앉은 자리)으로 칠해 두 장 |
| ✅ | `safe_moss.png` | 32×10 | 안전지대 바닥 이끼 띠 (TILE_SCALE배, 가로 반복, `config.SAFE_ZONE_IMAGE`). pixen 32×32 job `9757d224-b082-425a-893b-12c405f92a49` (`A seamless horizontal strip of thick soft green moss ... tiles left and right seamlessly`, lineless)의 y 16~25만 잘라 밝기 ×0.72·채도 ×0.7 |
| ✅ | `safe_glow.png` | 64×32 | 안전지대 영역 전체에 늘려 그리는 초록 공기 빛. **직접 그림** (색 `COLOR_SAFE_ZONE`, 아래 알파 64 → 위 0, 좌우 끝 10px 흐림, 알파 6단계로 끊음) |
| ✅ | `air_vent.png` | 26×35 × 4칸 (화면 52×70) | 숨구멍 (TILE_SCALE배, `config.AIR_VENT_IMAGE`). pixen 48×48 job `99c2110f-52f4-45bc-90e4-99bddaa32fd0` (`Single isolated small irregular round rock outcrop on transparent background (not a square, no frame), dark gray-brown stone with a dark jagged crack hole in the middle. Soft puffy pale sky-blue air mist clouds (RGB 120,200,240) gently drifting up out of the crack hole.`, selective outline). 처음 문구(`A small crack in the rock wall ...`, `4547c134…`)는 네모난 벽돌 덩어리 + 번개 같은 공기라 버림. 공기 픽셀(파랑 ≥ 빨강+25)만 떼어 **스크립트로 4칸**: 0·1·2 = 바위 윗끝 위 공기를 위로 갈수록 좌우 ±2px 흔듦 (코드가 0,1,0,2 순서로 0.2초씩), 3 = 쿨다운 중 (공기를 지우고 바위 안쪽 빈칸은 틈 색 22,29,45로 메움). 바위 가운데 = 숨구멍 중심 (`rock_cy` 12). 그림이 있으면 예전 공기 점은 안 그림 |
| ✅ | `air_vent_moss.png` | 35×33 × 4칸 | R2 이끼 숨구멍. pixen 48×48 job `a63d6c1f-aaaa-4cb2-975d-379730b08361` (위 문장에 `, surrounded by small clumps of soft green moss growing on the rock`). 공기가 거의 흰색(224,252,254)이라 밝기 순서대로 `air_vent`의 하늘색 5단계(75,124,149 ~ 187,233,253)로 다시 칠하고, 형광 연두 이끼는 R2 타일처럼 HLS 밝기 ×0.75·채도 ×0.6. 4칸 만드는 법은 위와 같음 (틈 색 18,16,40). 그림이 있으면 예전 이끼 덩이 원은 안 그림 |
| ✅ | `water.png` | 32×32 | 반투명 청록(40,160,170, 알파 70) + 잔물결. 단순한 반복 무늬라 **직접 그림** (임시 스크립트, 2배로 그림). `BreathZone`의 물 (`config.WATER_TEXTURE`) |
| ✅ | `water_top.png` | 32×8 | 밝은 청록(120,220,225) 수면 선 + 물결 마루. 직접 그림 |
| ✅ | `spring.png` | 61×18 | 숨샘 수반 (B6 처치 뒤 나옴, 2배로 그림, 공기 줄은 코드). pixen `fe2dbd18-2e53-432e-94f2-dc73cc689b8f` 160×40 (`a low wide ancient royal spring basin of golden-ochre carved stone ... pale sky-blue air water`)이 기둥·벽까지 꽉 찬 장면으로 나와 오른쪽 수반만 잘라 냄 (x 76~146, y 17~35, 좌우 끝 지움), 금 테두리 밝기 ×0.85·채도 ×0.8 |
| ✅ | `spike.png` | 32×12 (화면 높이 = 가시 영역 높이, 24면 TILE_SCALE배) | 가시 (`config.HAZARD_IMAGE`, 영역 높이에 맞춰 늘려 왼쪽 끝부터 가로 반복). pixen 32×32 job `82a126be-64f9-424e-99d6-45853c2524a6` (`A seamless horizontal row of short wide triangular dark gray stone spikes pointing straight up, solid chunky cone shapes with light edge on the left and shadow on the right, sitting on a flat bottom edge, tiles left and right seamlessly.`, single color outline). 첫 판(`5ac47111…`, `four sharp dark gray stone spikes ... thin rocky base strip`)은 가시가 가늘고 지저분해 버림. 가시 줄(y 15~24) + 받침 밝은 띠(25) + 받침 외곽선(30)만 남겨 12줄. 가시 몸통은 어두운 배경에서 보이게 ×1.3, 흰빛에 가까운 받침 띠는 ×0.72 |
| ✅ | `acid.png` | 32×12 | 산성 (`config.HAZARD_IMAGE`, 가시와 같은 방식으로 그림). pixen 32×32 job `d2b2845b-bf20-4f93-9b00-6d8887b410b8` (`A seamless horizontal strip of bubbling murky yellow-green acid pool, a bright wavy surface line with small bubbles on top and darker murky liquid below ...`, lineless)이 위아래에 돌 띠가 낀 형광 노랑으로 나와 수면 선~액체(y 7~18)만 자르고, 밝기 순서대로 초록 6단계(34,50,22 ~ 180,212,108)로 다시 칠함 (흰 거품도 연두로). 지금 산성을 쓰는 방은 없음 |
| ✅ | `tablet.png` | 28×40 (화면 56×80 = `TABLET_W×H`) | 석판·경고 석판 (TILE_SCALE배, `config.TABLET_IMAGE`). pixen 32×48 job `83d19715-2da5-4729-8bbc-4be634f4c13d` (`An ancient gray-blue stone tablet standing upright on a small base, rounded top, covered in carved rune symbols (unreadable glyphs, not letters) faintly glowing pale blue, slightly cracked with a chipped corner, front view.`), 여백 자름. 흰빛에 가까운 룬 빛(68픽셀)을 `COLOR_TABLET_RUNE` 쪽 하늘색(150,190,225 등)으로 바꿈 |
| ✅ | `carver_altar.png` | 37×35 (화면 74×70) | 숨은 새김터 작업대 (TILE_SCALE배, `config.NPC_PROP`의 `oram`, 오람 왼쪽 110px). pixen 64×48 job `310f0f33-154f-48ce-87e7-cda2c3a73b01` (direction south, `Single isolated object on transparent background, perfectly flat orthographic front view, no perspective, no angle, no top surface visible ... A small carving workshop: a low flat rectangular gray-blue stone workbench seen straight from the front, two chisels and a small hammer lying on its top edge, two upright carved stone rune tablets standing behind it with faint pale-blue glowing rune glyphs ...`), 여백 자름. 첫 판(`e4253075…`, 0.2 공통 스타일 문구)은 아이소메트릭 구도라 버림 (이번 것도 살짝 비스듬하지만 읽힘). 흰빛에 가까운 룬 빛(31픽셀)을 석판 룬 하늘색(150,190,225 / 159,204,238)으로 바꿈 |
| ✅ | `camp.png` | 68×30 (화면 136×60) | 보름 캠프 (TILE_SCALE배, `NPC_PROP`의 `borum`, 보름 왼쪽 150px. R0의 `borum_mine`에는 없음). pixen 80×48 job `022edc43-4c8b-43fb-ac00-752119242e10` (direction south, `... perfectly flat orthographic front view ... A small miners' camp set on the ground in a row: a rolled-up brown bedroll, a worn leather backpack, a small lit oil lantern with a warm dim glow standing on a flat rock, and a pickaxe leaning against the rock. ... no people.`), 여백 자름. 랜턴 불 흰 심(5픽셀)은 연노랑(240,214,140), 붉은 랜턴 테는 G를 R−76까지 올려 주황으로 |
| ✅ | `forge.png` | 62×60 (화면 124×120) | 하르 대장간 (TILE_SCALE배, `NPC_PROP`의 `har`, 하르 오른쪽 80px — 하르가 화로 앞에 섬). pixen 80×64 job `eef7fff8-0a2b-4ff4-bb38-611fae1a3b6b` (direction south, `... perfectly flat orthographic front view ... A small cave forge: a squat furnace built of stacked rough gray stones with a short chimney, a glowing orange furnace mouth with dim embers, beside it a dark iron anvil on a wooden stump, a pair of tongs leaning on the stump. ... no people.`), 여백 자름. 화구 테두리 빨강(4.8%)을 G를 R−76까지 올려 주황으로 (붉은빛 0%) |

> 포자 지대·탁한 공기·숨 게이트 빗금은 코드가 그린다 (만들지 않는다).

---

## 4. 기믹 — `assets/images/gimmick/`

> 벽·문은 방마다 높이가 달라서 **세로로 이어 붙이는 텍스처**로 만든다. 표의 크기가 한 칸이다.
> 부서지는 벽 4종(G1에서 정함)은 방의 벽이 40~48px 폭·최대 240px 높이이고 천장 균열(160×40)·광맥벽(100×120)도 있어서, **32×32 위아래·좌우 모두 이어지는 텍스처**를 타일처럼 `TILE_SCALE`배로 벽 왼쪽 위부터 채운다 (`config.BREAKABLE_TEXTURE`, `objects/breakable.py`의 `draw_texture`). pixen 32×32 (`no_background` 끔, view `side`, lineless), 문구는 `Seamless tileable square texture filling the whole canvas, flat front view of a wall surface, no perspective: ... tiles seamlessly top, bottom, left and right, no border`. 그림이 없으면 예전처럼 도형
> 벽·문 프롬프트 끝에는 `Must tile seamlessly top and bottom.`을 붙인다. 모두 `no_background=true`.

### 4.1 부서지는 것 (12.6)

| 상태 | 파일 | 크기 | 프롬프트 |
|---|---|---|---|
| ✅ | `crack_wall.png` | 32×32 (화면 64×64 반복) | 균열벽. pixen job `70be43b9-b9c4-466c-ba09-fcdf9b28b3f6` (`rough gray-brown stone blocks with one large jagged dark crack running vertically through the middle from top edge to bottom edge, small chips and fissures branching off the crack, muted low-saturation colors`), 첫 판 그대로. 일반 타일보다 밝은 회갈색(밝기 100)이라 부술 수 있는 벽으로 읽힘. 그림에 금이 있어서 코드 금(`draw_crack`)은 한 번 친 뒤부터 더하고, 바람 단서는 그대로 |
| ✅ | `soil_wall.png` | 32×32 | 무른 흙벽. pixen job `e512ef39-40ba-4f0e-92e1-232d0423b9d2` (`a wall of soft loose crumbly brown soil, irregular scattered lumps and clods of dirt of different sizes with soft dark gaps between them, a few small gray pebbles, random organic placement with no stripes and no rows, muted low-saturation brown colors`), 붉은 기를 HLS 채도 ×0.75. 첫 판(`a08fe8b0…`)은 가로 줄무늬가 뚜렷하고 빨간 점이 섞여 버림 |
| ✅ | `hard_soil_wall.png` | 32×32 | 단단한 흙벽. pixen job `098e5d02-63c9-48a5-8f44-1732e791f440` (`dense hard dark packed earth, compressed dark brown-gray clay with many embedded angular gray stones and rocks pressed into it, solid and tough looking, random placement, muted low-saturation dark colors`), 무른 흙벽과 같은 흙 계열로 보이게 R ×1.06·B ×0.9 (밝기 74, 무른 흙벽보다 어두움) |
| ✅ | `ore_vein_wall.png` | 32×32 | 광맥벽. 희귀 광석 색(5장 `rare_ore` = 청록+금, 코드 `COLOR_ORE_VEIN_STREAK`)에 맞춰 금 대신 청록 결. pixen job `0dcf32c3-f4d7-47a3-a3f4-b00ec4179168` (`dark purple-gray rock wall with diagonal veins of glittering deep-teal crystal ore (RGB 120,230,210) running through it, small gold flecks (RGB 240,190,90) along the veins, faint sparkle, muted dark rock`). 청록 결(72,189,216)이 숨 하늘색에 가까워 파랑 우세 픽셀만 색상 −22° (→ 72,216,190), 흰 반짝임 2픽셀은 연한 금(240,214,140) |
| ✅ | `ore_chunk.png` | 32×32 (화면 64×64 반복) | 광석 덩어리. 방마다 56×56·56×140·64×72로 크기가 달라서 G1 벽처럼 **이어지는 텍스처**로 채움 (`BREAKABLE_TEXTURE`). pixen job `93065603-0013-4bb6-9898-52673a4a6305` (G1 텍스처 문구 + `rough gray-brown rock studded with several shiny gold ore nuggets (RGB 240,190,90), nuggets embedded in the stone at random spots, muted low-saturation dark rock`), 첫 판. 진한 주황 그림자(181,93,0)는 금빛 갈색으로(G = R×0.62), 흰 반짝임 7픽셀은 연한 금(240,214,140). 남은 횟수 점 대신 친 뒤부터 코드 금(`draw_crack`)을 더함 — 어두운 틈과 섞여 잘 안 보이지만 칠 때마다 광석·효과가 나와서 둠 |
| ✅ | `break_floor.png` | 32×12 (화면 높이 24) | 깨지는 바닥. 방의 바닥이 200·220×24라 32×12로 자르고 `BREAKABLE_TEXTURE`로 가로 반복. pixen job `791a7e19-877e-4227-9fed-42dafb53f912` 32×32 (`thin cracked gray-brown stone floor slab seen from the side, a light flat top edge, many jagged dark cracks and fissures running down through it, looks like it could cave in`), 첫 판의 위 12줄. 밝은 윗면 띠(190,183,166)는 ×0.86 |
| ✅ | `air_crystal.png` | 40×56 × 1프레임 | 결정 숨주머니. 방의 크기(40×56) 그대로 뽑아 **1배**로 아래 가운데 맞춤 (`AIR_CRYSTAL_IMAGE`), 공기 방울은 코드가 위에 그림. 깨지면 바로 사라지고 공기 분출 효과가 나와서 '깨짐' 프레임은 뺌. pixen job `678c4211-f70d-4d77-b6e6-8556b0769472` (`A tall upright cluster of pale translucent crystal pillars with pale sky-blue air (RGB 120,200,240) trapped inside, sitting on the ground, flat side view, muted cave colors, no white`, selective outline), 첫 판. 흰빛 58픽셀은 (170,222,238)로, 밝은 하늘색은 HLS 밝기 0.45 위를 ×0.55 |
| ✅ | `thorn_vine_wall.png` | 24×64 (화면 폭 48) | 가시 덩굴벽. 방의 벽이 24×496이라 가운데 24칸만 잘라 `TILE_SCALE`배로 벽 가운데에 맞춰 위에서부터 세로 반복 (`THORN_VINE_IMAGE`, 가시는 벽 양옆으로 12px씩 내밂). pixen job `a5ed77ed-b688-47ea-a3ae-e62a88b7ecf0` 32×64 (`A vertical strip of thick twisted dark green thorny vines climbing straight up the center of the canvas, sharp brown thorns sticking out to the left and right ... Must tile seamlessly top and bottom.`), 첫 판 그대로 |

### 4.2 문 · 스위치

| 상태 | 파일 | 크기 | 프롬프트 |
|---|---|---|---|
| ✅ | `lever_gate.png` | 32×64 | 녹슨 철창 (막대 4개 + 가로 띠 2개 + 리벳). 레버문·아레나 문 겸용, **1배**로 그림(플레이어와 같은 픽셀 크기), 문 왼쪽 위부터 반복. 가로 문(구덩이 뚜껑)은 90° 돌린 `lever_gate_h.png`. pixen `cd6dc40a…`는 돌 테두리·풀이 붙은 문 한 짝이라 세로로 안 이어져서 **직접 그림** |
| ✅ | `one_way.png` | 48×64 (+ 좌우 뒤집은 `one_way_l.png`) | 한쪽 문 · 숏컷. 방의 문이 48×200·48×300이라 철창처럼 **1배**로 위에서부터 세로 반복 (`config.ONE_WAY_TEXTURE`), 빗장이 `open_from` 쪽에 오게 `open_from: left`면 `_l`. 열리는 쪽 밝은 띠(코드)는 그대로. pixen job `a9881e90-1293-46d3-8eed-cbb78767223b` (`A vertical section of an old wooden plank door filling the whole canvas edge to edge: warm medium brown wooden planks (RGB 130,90,55) ... two horizontal dark gray iron bands with round rivets, a heavy iron bolt latch on the right side only ... Must tile seamlessly top and bottom.`, lineless). 첫 판(`d6a5ef69…`)은 나무가 거의 검은 남색이라 버림. 위아래 끝의 짧은 판자 조각이 이어지지 않아서 줄을 다시 붙임: 띠 → 빗장 판자 → 띠 → 민 판자(오른쪽 판자는 빗장 없는 줄로) = 64줄 |
| ✅ | `shadow_curtain.png` | 48×36 × 3프레임 (가로 시트 144×36) | 그림자 장막. 방의 장막이 폭 32·40·48이라 **1배**로 왼쪽 위부터 반복 (`config.SHADOW_CURTAIN_IMAGE`, `tiles.fill`의 `frames`·`frame`), `SHADOW_CURTAIN.frame` 0.35초마다 다음 칸. pixen job `c53d1a2b-a306-4448-84a3-b9a71364d471` 48×64 (`A vertical section of a hanging curtain of drifting black shadow mist filling the whole canvas edge to edge: wispy vertical strands and tendrils of very dark navy and deep violet smoke (RGB 25,20,45 and 90,70,140) ...`, lineless). 아래쪽에 밑단이 있어 위 46줄만 쓰고, 위 10줄을 크로스페이드해 36줄 세로 반복, 밝기 ×0.7, 불투명도 225. 프레임은 스크립트로 12줄씩 아래로 굴림 (흘러내림) |
| ✅ | `seal_door.png` | 200×64 | 봉인문. 하나뿐인 봉인문(R1_08 → R6 묘실)이 200×64 **가로 바닥 문**이라 그 크기로 뽑아 **1배**로 문에 맞춰 그림 (`config.SEAL_IMAGE`). pixen job `802efb0c-f3e2-433e-b8cd-c605d25503b1` (`A massive horizontal sealed ancient royal stone gate slab filling the whole canvas edge to edge, golden-ochre carved stone (RGB 150,115,55) with a raised darker carved border frame, a long engraved band of ancient rune carvings running along the middle, three evenly spaced round carved ring frames in the center row ...`, single color outline, medium detail), 첫 판 그대로 (흰빛·빨강 0). 링 중심 x 56·100·143에 맞춰 `SEAL` slot_gap 64→44, slot_r 18→13. 그림이 있으면 빈 홈은 그림의 링이고, 끼운 핵만 코드가 링 안에 그림 |
| ⬜ | `lever.png` | 48×64 × 2프레임 | `A simple iron wall lever on a stone base.` 1프레임 손잡이 왼쪽, 2프레임 오른쪽 |
| ⬜ | `crystal_switch.png` | 40×180 × 2프레임 | `A tall violet crystal pillar switch with facets.` 1프레임 어둡게, 2프레임 안에서 빛남 (수정 스위치, 40×180으로 뽑음) |
| ⬜ | `bolt_trap.png` | 56×96 | `A wall-mounted ancient crossbow trap in a stone housing, the bolt slot facing right.` (쇠뇌 함정) |
| ⬜ | `chest.png` | 52×38 × 2프레임 | `A small old iron-banded wooden chest.` 1프레임 닫힘, 2프레임 열림 (52×40으로 뽑아 자름) |

---

## 5. 아이템 — `assets/images/item/` · 투명 배경

| 상태 | 파일 | 크기 | 프롬프트 |
|---|---|---|---|
| ⬜ | `ore.png` | 16×16 | `A tiny glittering gold ore nugget (RGB 240,190,90), centered.` |
| ⬜ | `rare_ore.png` | 32×32 | `A rare deep-teal and gold gemstone ore, faceted, faint inner sparkle, centered.` |
| ⬜ | `engraving.png` | 32×32 | `A small round stone token with a glowing carved rune pattern, pale blue light, centered.` (바닥에 떨어진 각인) |
| ⬜ | `whetstone.png` | 48×48 | `A sharpening whetstone made of violet crystal, rectangular, centered.` (수정 숫돌) |
| ⬜ | `core_crystal.png` | 48×48 | `A round violet crystal core orb with a carved rune ring, centered.` (수정 핵) |
| ⬜ | `core_temple.png` | 48×48 | `A round teal stone core orb with a carved rune ring, faint water shimmer, centered.` (신전 핵) |
| ⬜ | `core_nest.png` | 48×48 | `A round dark navy core orb wrapped in black silk threads with a carved rune ring, centered.` (둥지 핵) |

---

## 6. 아이콘 — `assets/images/icon/`

크기는 표에 없으면 32×32. 받은 그림은 `<id>.png`로 저장한다. 같은 묶음은 같은 배경판·외곽선으로 맞춘다 (첫 아이콘을 다음 아이콘의 스타일 참고로 넣는다).

**아이콘 공통 문구** (공통 스타일 대신 이것만 쓴다)
```
Pixel art game icon, a single centered symbol, simple and readable at 32x32, thick dark outline,
dark rounded-square backplate tinted [배경 색]. No text. Icon: [설명]
```

### 6.1 룬 6개 (8.2) — 배경 색 `deep slate blue`

| 상태 | id | 룬 | 아이콘 설명 |
|---|---|---|---|
| ⬜ | `rune_breath` | 숨의 룬 | `a carved rune of a curling breath of air, pale sky-blue` |
| ⬜ | `rune_burrow` | 굴착의 룬 | `a carved rune of a drill-like arrow piercing through soil, earthy brown` |
| ⬜ | `rune_brace` | 버팀의 룬 | `a carved rune of a pickaxe driven into a wall, moss green` |
| ⬜ | `rune_crystal` | 결정의 룬 | `a carved rune of a floating crystal platform, violet` |
| ⬜ | `rune_breakthrough` | 돌파의 룬 | `a carved rune of a fist bursting through a stone wall, teal` |
| ⬜ | `rune_shadow` | 그림자의 룬 | `a carved rune of a figure dashing through a shadow veil, dark navy` |

### 6.2 각인 21개 (8.4) — 배경 색은 대상별

대상별 배경 색: 곡괭이 = `warm orange`, 숨 = `pale sky blue`, 굴착 = `earthy brown`, 결정 = `soft violet`, 공용 = `cool gray`

| 상태 | id | 각인 | 대상 | 아이콘 설명 |
|---|---|---|---|---|
| ⬜ | `third_strike` | 세 번째 일격 | 곡괭이 | `a pickaxe with three impact marks` |
| ⬜ | `quick_hands` | 빠른 손놀림 | 곡괭이 | `a pickaxe with speed lines` |
| ⬜ | `long_handle` | 긴 자루 | 곡괭이 | `a pickaxe with an extra-long handle` |
| ⬜ | `miners_grit` | 광부의 근성 | 곡괭이 | `a clenched fist gripping a pickaxe` |
| ⬜ | `last_stand` | 벼랑 끝 | 곡괭이 | `a pickaxe on the edge of a cliff with one small crystal heart` |
| ⬜ | `deep_lung` | 깊은 폐 | 숨 | `a pair of large lungs with an air swirl` |
| ⬜ | `parry_breath` | 받아친 숨 | 숨 | `a pickaxe handle blocking, with a breath of air rising from the impact` |
| ⬜ | `steady_breath` | 고른 숨 | 숨 | `a calm even wave line of air` |
| ⬜ | `thrifty_breath` | 아끼는 숨 | 숨 | `a small closed pouch with a breath of air inside` |
| ⬜ | `first_breath` | 먼저 간 이의 숨 | 숨 | `a broken old mining helmet with a faint breath of air` |
| ⬜ | `wind_step` | 바람걸음 | 굴착 | `a boot with a gust of wind` |
| ⬜ | `long_dash` | 긴 질주 | 굴착 | `a long arrow with a trail of dirt` |
| ⬜ | `dash_strike` | 질풍 일격 | 굴착 | `a pickaxe striking out of a speed blur` |
| ⬜ | `mirror_crystal` | 거울 결정 | 결정 | `a crystal shard reflecting a bouncing projectile` |
| ⬜ | `counter_wave` | 반격 파동 | 공용 | `a crescent air wave flying from a raised pickaxe` |
| ⬜ | `sharp_counter` | 날카로운 반격 | 공용 | `an eye inside a pickaxe-handle outline` |
| ⬜ | `stone_skin` | 단단한 껍질 | 공용 | `a stone shell plate with a small clock` |
| ⬜ | `thorn_shell` | 가시 갑각 | 공용 | `a shell plate with sharp thorns sticking out` |
| ⬜ | `compass` | 광부의 나침반 | 공용 | `an old brass compass` |
| ⬜ | `ore_magnet` | 광석 자석 | 공용 | `a horseshoe magnet pulling gold nuggets` |
| ⬜ | `breath_echo` | 되받은 숨 | 공용 | `two breath swirls echoing each other` |

### 6.3 HUD · 지도 — 배경판 없음 (투명)

| 상태 | id | 크기 | 아이콘 설명 |
|---|---|---|---|
| ⬜ | `hp_full` | 24×24 | `a small faceted pale blue-white crystal, full` (체력 1칸) |
| ⬜ | `hp_empty` | 24×24 | 같은 결정 `but empty, dark hollow outline only` |
| ⬜ | `breath_zone_spore` | 16×16 | `a small yellow spore dot cluster` (숨 막대 옆 배율 표시) |
| ⬜ | `breath_zone_water` | 16×16 | `a small teal water drop` |
| ⬜ | `map_safe` | 16×16 | `a tiny bench with an air swirl` (지도: 안전지대) |
| ⬜ | `map_carver` | 16×16 | `a tiny chisel with a rune` (지도: 새김터) |
| ⬜ | `map_player` | 16×16 | `a tiny miner helmet with a lamp` (지도: 현재 위치) |

> HUD 아이콘은 `readable at 16x16`을 붙인다. 16·24는 `create_image_pixen`의 정사각형 작은 크기로 바로 뽑힌다.

---

## 7. UI 화면 — `assets/images/ui/` · 1280×720

`create_image_pixen` 640×360으로 뽑아 `tools/bg_layer.py --dim 1.0`으로 2배 확대한다 (UI는 어둡게 하지 않는다).

| 상태 | 파일 | 프롬프트 |
|---|---|---|
| ⬜ | `title_bg.png` | `A lone young miner with a helmet lamp standing at the edge of a huge dark underground chasm, far below the faint outline of a buried ancient kingdom, a thin beam of light from the lamp. Leave the center-top area calm and empty for the game title text. No text.` (타이틀) |
| ⬜ | `ending_seal.png` | `A group of miners climbing out of a mine entrance into a quiet dawn on a mountainside, behind them the mine slowly falling dark and still. Peaceful, bittersweet. No text.` (엔딩 · 봉인, 선택) |
| ⬜ | `ending_open.png` | `Wind rushing up through a collapsing underground kingdom, pale sky-blue air streaming upward, a small miner silhouette running up toward daylight above. Hopeful and dramatic. No text.` (엔딩 · 개방, 선택) |

> 문자가 그림에 들어가면 버린다. 제목·메뉴 글자는 코드가 폰트로 쓴다. UI 화면은 캐릭터가 들어가므로 0.2의 `no characters`를 뺀다.
