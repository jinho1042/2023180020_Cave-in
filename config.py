# 화면
SCREEN_W, SCREEN_H = 1280, 720
PX_PER_UNIT = 43           # 1유닛 ≈ 43px (주석의 'u')
MAX_FRAME_TIME = 0.05      # s, 첫 프레임 등 큰 frame_time 제한
DEBUG = True               # F1 hitbox, F3 전체 해금, F4 방 이동, F5 숨 무한, F6 숨 구간 기록, F7 개별 지급. 최종 빌드에서 False

# ===== 범위 (T34, 15.1) =====
SCOPE = 'full'             # 'minimum' | 'target' | 'full'
SEAL_CORES_REQUIRED = 3 if SCOPE == 'full' else 2
R6_GATE_RUNE = 'shadow' if SCOPE == 'full' else 'breakthrough'   # R6 통로를 여는 룬 (목표판은 장막 대신 돌파 구덩이)
SCOPE_REGIONS = dict(      # 범위별로 만드는 구역 (15.1). validate_rooms.py가 구역 검사에 쓴다
    minimum=['mine', 'corridor', 'moss'],
    target=['mine', 'corridor', 'moss', 'crystal', 'temple', 'tomb'],
    full=['mine', 'corridor', 'moss', 'crystal', 'temple', 'nest', 'tomb'],
)

# ===== 키 (T29) =====
# pico2d 상수 이름 문자열. systems/input.py에서 getattr(pico2d, name)으로 변환
KEYS = dict(
    left='SDLK_LEFT', right='SDLK_RIGHT', up='SDLK_UP', down='SDLK_DOWN',
    jump='SDLK_z', attack='SDLK_x', dash='SDLK_c', parry='SDLK_s',
    rune='SDLK_a',           # 짧게: 룬 기술 / 길게: 숨 고르기(회복)
    breakthrough='SDLK_d', map='SDLK_TAB', inventory='SDLK_i', pause='SDLK_ESCAPE',
)
DEBUG_KEYS = dict(hitbox='SDLK_F1', unlock_all='SDLK_F3', warp='SDLK_F4',
                  infinite_breath='SDLK_F5', record_breath='SDLK_F6', give='SDLK_F7',
                  no_refill='SDLK_F8')   # F8 회복 끄기 = 한 숨 탐험 측정 (docs/숨예산.md 8.2)
RUNE_HOLD_THRESHOLD = 0.25 # s, A를 이보다 오래 누르면 룬 기술 대신 숨 고르기

# ===== 물리 · 이동 (T29) =====
GRAVITY = -2400            # px/s^2 (pico2d는 y가 위로 증가)
MAX_FALL_SPEED = -860      # px/s
PLAYER_SPEED = 357         # px/s, 가속·감속 없음
JUMP_SPEED = 716           # px/s, 누르고 있는 동안 이 속도 유지
JUMP_HOLD_MAX = 0.15       # s → 꾹 누르면 약 210px (5u)
JUMP_HOLD_MIN = 0.06       # s → 톡 치면 약 43px (1u)
JUMP_CUT = 0.0             # 떼는 순간 상승 속도에 곱함 (0 = 즉시 정지, v2는 0.5)
COYOTE_TIME = 0.1
DROP_THROUGH_TIME = 0.15   # s, ↓+Z로 one-way 발판 아래로 내려갈 때 그 발판에 다시 서지 않는 시간 (명세 밖 조작, 18장)
JUMP_BUFFER = 0.1
CORNER_CORRECTION = 8      # px
HARD_LAND_FALL_TIME = 1.1  # s
HARD_LAND_LOCK = 0.25      # s
# 벽 매달리기 · 벽점프 (버팀의 룬, 6.4. T49). 공중에서 벽 쪽 방향키 → 미끄러짐, Z → 벽 반대쪽으로 도약
WALL_SLIDE_SPEED = -300    # px/s, 매달린 동안 최대 낙하 속도
WALL_JUMP_SPEED_X = 357    # px/s, 벽점프 가로 속도 (WALL_JUMP_LOCK 동안 수평 입력 무시)
WALL_JUMP_LOCK = 0.12      # s
WALL_SLIDE_SPARK = dict(interval=0.06, count=2, speed=(60, 180), life=0.25, size=4, color=(255, 210, 120))   # 곡괭이 불꽃
WALL_PICK = dict(w=18, h=8, y=0.75)   # 벽에 박은 곡괭이 그림 (h = 두께, y = 몸 높이 비율)
DASH_DIST = 215            # px
DASH_TIME = 0.25
DASH_COOLDOWN = 0.6
DASH_INVINCIBLE = False    # 일반 대시는 무적 아님
SHADOW_DASH_COOLDOWN = 1.5 # 그림자 질풍 (무적). C를 눌렀을 때 이 쿨이 차 있으면 굴착 대시 대신 질풍 (6.4)
# 돌파 (돌파의 룬, 6.4, T54): 바닥이나 벽(Lv3는 공중도)에서 D를 누르고 있으면 BREAK_CHARGE_TIME 충전(BreakCharge, 제자리)
# → 떼면 BREAK_SPEED 수평 직선 돌진(BreakDash, 중력 무시). 벽에 닿거나 D를 다시 누르거나 피격되면 정지
# 충전이 덜 찼을 때 떼면 취소. 쿨다운은 돌진이 끝난 뒤부터. 물 안에서는 충전할 수 없다
BREAK_CHARGE_TIME = 0.8    # 돌파 충전
BREAK_SPEED = 1290         # px/s
BREAK_COOLDOWN = 1.0       # s, 돌진이 끝난 뒤 다음 충전까지
BREAK_TRAIL = dict(interval=0.03, count=2, speed=(40, 140), life=0.3, size=6, color=(120, 220, 210))   # 돌진 잔상
BREAK_CHARGE_RING = dict(radius=(44, 20), dots=12, size=5)   # 충전 중 몸 둘레 점 고리 (다 차면 조여듦)
EXIT_UP_BOOST = 900        # px/s, 위쪽 출구로 들어왔을 때 밀어올림
# 물 안 (6.4, T53): 몸 중심이 water 영역 안일 때만. 점프·대시·벽 매달리기는 그대로, 헤엄 없음
WATER_SPEED_MULT = 0.75    # 물 안 좌우 속도·대시 거리 배율
WATER_GRAVITY_MULT = 0.5   # 물 안 중력 배율 (점프는 그대로 가능)
WATER_MAX_FALL_SPEED = -350  # px/s, 물 안 최대 낙하 속도
WATER_SURFACE_H = 4        # px, 물 영역 윗면에 긋는 수면 선 (그림)
COLOR_WATER_SURFACE = (120, 220, 225)

# ===== 곡괭이 공격 (T29) =====
ATTACK_COOLDOWN = 0.41
ATTACK_COOLDOWN_QUICK = 0.25   # 각인 '빠른 손놀림'
ATTACK_ACTIVE = 0.1
ATTACK_HITBOX = dict(side=(80, 50), up=(60, 85), down=(60, 100))  # (w, h) px
# 아래 공격 hitbox 위치: 가운데를 바라보는 쪽으로 x, 위쪽을 발보다 y만큼 높게 (곡괭이가 앞쪽 아래로 내리찍는 그림에 맞춤)
ATTACK_DOWN_OFFSET = (10, 30)   # px. 발 아래로는 h - y = 70px
ATTACK_RANGE_LONG = 1.25   # 각인 '긴 자루' (닿는 길이: 옆 공격 w, 위·아래 공격 h)
PICKAXE_DAMAGE = [5, 9, 13, 17, 21]   # 곡괭이 Lv1~5
ATTACK_RECOIL = 60         # px, 옆 공격 적중 시 플레이어가 밀리는 거리
ATTACK_RECOIL_TIME = 0.08  # s, 반동 거리를 이 시간 동안 나눠 민다
POGO_SPEED = 700
ENEMY_KNOCKBACK = 60
CRACK_WALL_HITS = 3
ORE_VEIN_HITS = 5
ORE_VEIN_LEVEL = 3         # 광맥벽은 곡괭이 Lv3 이상
ORE_VEIN_RARE_ORE = 1      # 광맥벽 하나를 깨면 얻는 희귀 광석 (12.6, T64. 아이템 줍기 전이라 바로 희귀 광석에 더한다)
ORE_CHUNK_HITS = 5
ORE_PER_CHUNK_HIT = 2
INPUT_BUFFER = 0.1         # s, 공격·패링·대시 선입력
THIRD_STRIKE = dict(interval=0.6, damage_mult=2.0, knockback=150, shake=dict(amp=5, time=0.12))  # interval = 적중과 적중 사이 최대 간격

# 레이어 (depth)
DEPTH_BG, DEPTH_MAP, DEPTH_ENEMY, DEPTH_PLAYER, DEPTH_EFFECT, DEPTH_UI = range(6)
LAYER_COUNT = 6

# 폰트 (없으면 텍스트 생략)
FONT_PATH = 'C:/Windows/Fonts/malgun.ttf'
FONT_SIZE_TITLE = 72
FONT_SIZE_TEXT = 24
FONT_FALLBACK_PATH = 'C:/Windows/Fonts/arial.ttf'   # FONT_PATH(한글)가 없을 때. 문구는 영어 대체 (ui/font.py)

# 색
COLOR_TEXT = (255, 255, 255)
COLOR_TEXT_DIM = (160, 160, 160)
COLOR_PLAY_BG = (30, 30, 40)

# ===== 체력 (T31, 6.7 · 6.8) =====
HP_START = 5               # 칸
HP_MAX = 9                 # 광부 갑옷 Lv2~5에서 1칸씩
INVINCIBLE_ON_HIT = 1.3    # s
CONTACT_DAMAGE = 1         # 적 몸에 닿았을 때 (칸)
HAZARD_DAMAGE = 1          # 가시·산성·구덩이 (칸)
HAZARD_RESPAWN_FADE = 0.4  # s, 환경 피해 후 어두워지는 시간 (밝아지는 시간도 같음)
DAMAGE_CAP = 2             # 플레이어가 한 번에 받는 최대 피해 (칸)
SAFE_GROUND_TIME = 2.0     # s, 방에 safe_points가 없을 때 이만큼 연속으로 서 있던 바닥을 안전 지점으로
SAFE_POINT_RADIUS = 40     # px, safe_points의 이 거리 안에 서면 '밟은' 것
COLOR_FADE = (0, 0, 0)

# ===== 숨 (T37, 7.2 · 7.3. T58에서 확정, docs/숨예산.md) =====
# 숨의 단위는 '초': 소모 배율 1.0에서 1초에 1씩 준다
BREATH_CAPACITY = [25, 50, 75, 105, 125, 145]  # 인덱스 = 숨의 룬 레벨 (0 = 룬 없음). T58: Lv4·5는 탐험 어림 + 1.15배 하한 (숨예산 3.3)
BREATH_DRAIN = 1.0                              # 초당 기본 소모
BREATH_DRAIN_MULT = dict(normal=1.0, spore=2.0, water=3.0, foul=1.3, thin=1.5, void=2.5)  # void = R6 통로
BREATH_REFILL_RATE = 40.0  # 안전지대 안에서 초당 회복
AIR_VENT_REFILL = 12.0     # 숨구멍 1회 회복량
AIR_VENT_COOLDOWN = 30.0   # 같은 숨구멍 재사용 대기. 방을 나가도 유지 (docs/숨예산.md 4장, 확정)
CRYSTAL_POCKET_REFILL = 6.0  # R3 결정 숨주머니를 깼을 때
BREATH_PER_PARRY = 3.0     # 일반 적·정예 패링. 각인 '받아친 숨'(parry_breath) 장착 시에만 (보스는 BOSS_PARRY_BREATH)
PARRY_BREATH_PER_ENEMY_MAX = 3   # 일반 적 한 마리에게서 패링 숨을 얻는 최대 횟수 (보스·정예는 제한 없음)
PARRY_BREATH_ENGRAVING_LOCKED = False  # True면 '받아친 숨'을 숨의 룬 1번 홈에서 뺄 수 없음
BREATH_PER_KILL = 0.0      # T58: 0으로 확정. 0이면 처치로는 숨을 얻지 않음
BREATH_GROGGY_BURST = 15.0 # 보스 그로기 때 공기 주머니
HEAL_BREATH_COST = 15.0    # 숨 고르기 1칸 (완료 시 차감, 그때 모자라면 취소)
HEAL_TIME = 0.9            # s
SKILL_BREATH_COST = 8.0    # 룬 기술 1회
SUFFOCATE_INTERVAL = 3.0   # 숨 0일 때 이 간격마다 체력 1칸 (게이트 방 안 제외)
BREATH_GATE_BLACKOUT_FADE = 1.0  # s, 게이트 기절 페이드
BREATH_GATE_LOCKED_TIME = 1.5    # s, 요구 레벨 미달로 게이트 방에 들어가면 이 시간 동안 숨이 0까지 떨어진 뒤 기절
BREATH_LOW_RATIO = 0.25    # 이 비율 아래면 경고 연출
BREATH_EXIT_GRACE = 1.0    # s, 안전지대를 나선 직후 소모 시작까지 유예
BREATH_REF_LEVEL = dict(corridor=1, moss=2, crystal=3, temple=4, nest=5, tomb=5)   # 구역 기준 숨 Lv (docs/숨예산.md 2.1)
BREATH_EXPLORE_RATIO = (0.45, 0.55)   # 기준 Lv 숨 하나로 다니는 탐험 대상 방 화면 비율 (숨예산 3장)
BREATH_LEVEL_MIN_STEP = 1.15          # 용량은 앞 레벨의 이 배 이상 (숨예산 3.3)
BREATH_USE_TARGET = dict(  # 플레이테스트 목표 (7.6): 처음 하는 플레이어가 쓴 숨 ÷ 그 시점 기본 용량
    gate=(0.6, 0.85),      # 게이트 통로 (요구 레벨로 지날 때). 이 범위면 '빠듯하지만 통과'
    segment=0.8,           # 일반 구간 (안전지대·숨구멍 사이) 상한
)
BREATH_BUDGET_PATH = 'data/breath_budget.json'   # F6 측정 기록 (13.5). 한 번 누를 때마다 JSON 한 줄
# 숨 연출 (14.1 · 14.3 · 14.5). 흰색·빨간색은 쓰지 않는다
BREATH_BAR_PX = 2.5        # px, 숨 1당 게이지 길이 (용량이 늘면 막대도 길어진다)
BREATH_BAR_H = 12          # px
BREATH_BAR_GAP = 12        # px, 체력 칸 아래 간격
BREATH_LOW_BLINK = 0.2     # s, 숨 부족 깜빡임 주기
BREATH_FLOW_GAP = 18       # px, 배율 > 1일 때 게이지 안 흐름 무늬 간격
BREATH_FLOW_SPEED = 30     # px/s, 흐름 무늬 속도 (× 배율)
BREATH_FLASH_TIME = 0.3    # s, 패링 숨을 얻었을 때 게이지 반짝
BREATH_GATE_HATCH = 8      # px, 게이트 방 안일 때 게이지 테두리 빗금 간격
COLOR_BREATH = (120, 200, 240)        # 하늘색
COLOR_BREATH_BACK = (30, 50, 70)
COLOR_BREATH_LOW = (60, 100, 140)     # 숨 부족 깜빡임
COLOR_BREATH_REFILL = (170, 230, 255) # 안전지대 안에서 차오를 때
COLOR_BREATH_FLASH = (220, 245, 255)
COLOR_BREATH_FLOW = (70, 140, 190)
COLOR_BREATH_GATE = (40, 40, 60)      # 게이트 방 빗금
BREATH_VIGNETTE_W = 90     # px, 숨 부족 시 화면 가장자리 어둠 두께 (BREATH_VIGNETTE_LAYERS겹)
BREATH_VIGNETTE_LAYERS = 3
BREATH_VIGNETTE_ALPHA = 200   # 0~255, 숨 0일 때 가장 바깥 겹
SUFFOCATE_FLASH = dict(alpha=150, time=0.3)        # 질식 피해 때 화면 어둡게 깜빡
SAFE_ENTER_FLASH = dict(alpha=40, time=0.4)        # 안전지대 진입 때 화면이 살짝 밝아짐. 색은 COLOR_BREATH_REFILL
MEND_RING = dict(dots=16, size=5, radius=(40, 14))  # 숨 고르기 중 몸 둘레 점 고리 (반지름: 시작 → 완료)
COLOR_MEND = (150, 220, 250)
AIR_VENT_RADIUS = 14       # px, 숨구멍 (x, y는 중심). 닿는 판정은 이 반지름의 정사각형
AIR_VENT_WIND = dict(count=3, rise=40, period=1.2, size=4)  # 숨구멍 위로 오르는 공기 점 (rise px를 period초에)
COLOR_AIR_VENT = (120, 200, 240)
COLOR_AIR_VENT_USED = (60, 90, 110)
AIR_VENT_MOSS_TUFTS = [(-1.1, -0.6), (1.1, -0.6), (-0.7, 0.9), (0.8, 0.8), (0, -1.2)]  # 이끼 숨구멍 이끼 덩이 자리 (× 반지름)
AIR_VENT_MOSS_SIZE = 0.6   # 이끼 덩이 반지름 / 숨구멍 반지름
COLOR_AIR_VENT_MOSS = (70, 150, 80)
BREATH_ZONE_ALPHA = 50     # 0~255, 숨 배율 영역 칠
BREATH_ZONE_DOT_GAP = 40   # px, 포자 지대 점 무늬 간격
BREATH_ZONE_DOT = 4        # px
COLOR_BREATH_ZONE = dict(spore=(220, 200, 80), water=(40, 160, 170), foul=(90, 100, 70),
                         thin=(150, 140, 120), void=(50, 40, 70), normal=(120, 120, 120))
BREATH_GATE_LINE_GAP = 120 # px, 게이트 방 빗금 간격
BREATH_GATE_LINE_W = 6     # px
BREATH_GATE_ALPHA = 140    # 0~255
COLOR_BREATH_GATE_LINE = (15, 15, 25)   # 배경보다 어두운 빗금
PLAYER_HIT_STUN = 0.25     # s, 피격 경직 (조작 불가)
PLAYER_HIT_KNOCKBACK = 250 # px/s, 피격 경직 중 밀려나는 속도
BLINK_INTERVAL = 0.08      # s, 피격 무적 깜빡임 주기
# 타격감 (적중했을 때만 적용, 헛스윙은 휘두름음만)
HITSTOP_HIT = 0.03                 # s, 공격 1회당 1번
ENEMY_HIT_SHAKE = 3                # px, 맞은 적 몸 좌우 떨림 폭
ENEMY_HIT_SHAKE_TIME = 0.1         # s
ENEMY_FLINCH_TIME = 0.15           # s, 일반 적 피격 경직 (Idle/Chase에서만)
HIT_SPARK_COUNT = 6                # 세 번째 일격은 HIT_SPARK_MULT_STRONG배
HIT_SPARK_MULT_STRONG = 2
HIT_SPARK_SPEED = 400              # px/s, 최대 속도. 개별 속도는 × (1 - JITTER) ~ 1
HIT_SPARK_SPEED_JITTER = 0.5
HIT_SPARK_SPREAD = 50              # 도, 공격 방향 기준 좌우로 퍼지는 각도
HIT_SPARK_LIFE = 0.15              # s
HIT_SPARK_SIZE = 5                 # px
HIT_SPARK_COLOR = (255, 214, 102)  # 노란 스파크 (흰/빨강은 예고 전용이라 쓰지 않음)
PLAYER_SIZE = (28, 56)     # px, 몸 hitbox
PLAYER_W, PLAYER_H = PLAYER_SIZE
# 플레이어 스프라이트 (docs/프롬프트_픽셀아트.md 1장): 가로 한 줄 시트, 오른쪽을 봄, 발바닥 = 셀 맨 아래 가운데
# 파일이 없거나 시트가 없는 상태는 도형으로 그린다 (0장 5번)
PLAYER_SPRITE_CELL = 128   # px
# durations = 프레임마다 보여 줄 시간(s). 반복 동작은 처음부터 돌고, 히트스톱 중에는 멈춘다 (frame_time 기준)
# 공격: 시작부터 한 번 재생. 준비는 짧게, 2번(내려치는 순간)은 판정 ATTACK_ACTIVE 안에, 3번(마무리)은 길게
#       trail = 휘두름 궤적 시트(흰색 계열). 곡괭이 레벨 색(COLOR_PICKAXE)을 곱해 몸 위에 그린다
PLAYER_ATTACK_DURATIONS = [0.03, 0.07, 0.2]
PLAYER_SPRITES = {'idle': dict(path='assets/images/player/idle.png', durations=[0.15] * 4),
                  'run': dict(path='assets/images/player/run.png', durations=[0.1] * 6),
                  'jump': dict(path='assets/images/player/jump.png', durations=[0, 0]),   # 상승·낙하 프레임 고정
                  # 강착지: 웅크림 → 일어남 → 섬. 합이 HARD_LAND_LOCK(입력 잠금)과 같다
                  'hard_land': dict(path='assets/images/player/hard_land.png', durations=[0.1, 0.08, 0.07]),
                  # 대시·그림자 질풍: 합이 DASH_TIME과 같다. 그림자는 대시 그림을 남색 실루엣으로 바꾼 것
                  'dash': dict(path='assets/images/player/dash.png', durations=[0.08, 0.08, 0.09]),
                  'shadow_dash': dict(path='assets/images/player/shadow_dash.png', durations=[0.08, 0.08, 0.09]),
                  # 돌파 충전·돌진: 길이가 정해지지 않은 상태라 반복한다
                  'break_charge': dict(path='assets/images/player/break_charge.png', durations=[0.12] * 3),
                  'break_dash': dict(path='assets/images/player/break_dash.png', durations=[0.05] * 3),
                  # 벽 매달리기: 곡괭이를 머리 위로 들어 벽에 박은 자세 반복. 벽점프: 합이 WALL_JUMP_LOCK과 같다 (뒤는 jump)
                  'wall_slide': dict(path='assets/images/player/wall_slide.png', durations=[0.2, 0.2]),
                  'wall_jump': dict(path='assets/images/player/wall_jump.png', durations=[0.05, 0.07]),
                  # 룬 시전: 손을 앞으로 내밂. 합이 SKILL_CAST_TIME과 같다
                  'cast': dict(path='assets/images/player/cast.png', durations=[0.04, 0.06, 0.1]),
                  # 낙반 낙하: 곡괭이를 들었다가 아래로 내리꽂고, 착지까지 마지막 프레임 유지
                  'rockfall': dict(path='assets/images/player/rockfall.png', durations=[0.05, 0.05, 0.1]),
                  # 패링: 손잡이를 가슴 앞에 가로로 들어 막음. 판정 시간(각인으로 바뀜) 동안 마지막 프레임 유지
                  'parry': dict(path='assets/images/player/parry.png', durations=[0.04, 0.11]),
                  # 헛패링 경직: 곡괭이를 땅으로 늘어뜨리고 휘청임. 합이 PARRY_FAIL_STUN과 같다
                  'parry_stun': dict(path='assets/images/player/parry_stun.png', durations=[0.1, 0.15, 0.15]),
                  # 피격: 움찔 → 상체가 뒤로 젖혀짐. 합이 PLAYER_HIT_STUN과 같다
                  'hit': dict(path='assets/images/player/hit.png', durations=[0.1, 0.15]),
                  # 숨 고르기: 한쪽 무릎을 꿇고 가슴에 손을 얹은 채 숨쉬기 반복
                  'mend': dict(path='assets/images/player/mend.png', durations=[0.2] * 4),
                  # 의자에 앉아 쉬기: 앉은 자세에서 상체가 오르내림 반복
                  'rest': dict(path='assets/images/player/rest.png', durations=[0.6, 0.6]),
                  # 숨 게이트 기절: 숙임 → 무릎 → 엎어짐. 합이 BREATH_GATE_BLACKOUT_FADE와 같고, 뒤는 마지막 프레임 유지
                  'blackout': dict(path='assets/images/player/blackout.png', durations=[0.2, 0.25, 0.25, 0.3]),
                  # 사망: 무너져 엎드림. 합이 DEATH_DELAY와 같고, 마지막 프레임(엎드림)을 가장 오래 보여 준다
                  'dead': dict(path='assets/images/player/dead.png', durations=[0.1, 0.1, 0.1, 0.15, 0.15, 0.9]),
                  **{name: dict(path=f'assets/images/player/{name}.png', durations=PLAYER_ATTACK_DURATIONS,
                                trail=f'assets/images/player/{name}_trail.png')
                     for name in ('attack_a', 'attack_b', 'attack_up', 'attack_down')}}
# 강착지 큰 먼지: 발밑에서 좌우로 퍼진다
HARD_LAND_DUST = dict(count=16, speed=(120, 320), life=0.35, size=7, color=(150, 140, 120),
                      spread=30)   # 도, 바닥에서 위로 퍼지는 최대 각도
HARD_LAND_SHAKE = dict(amp=4, time=0.1)
SLASH_BAND_RATIO = 0.6     # 옆 공격 베기 그림: hitbox 높이 중 위/아래 이 비율만 번갈아 칠한다
COLOR_PLAYER = (80, 160, 255)
COLOR_PLAYER_HARD_LAND = (60, 120, 200)  # 강착지 입력 잠금 중 색
COLOR_PLAYER_DASH = (180, 220, 255)  # 대시(무적) 중 색
COLOR_PLAYER_SHADOW = (70, 60, 120)  # 그림자 질풍 중 색 (무적, 장막 통과)
SHADOW_TRAIL = dict(gap=0.03, life=0.18, alpha=120)   # 그림자 질풍 잔상: gap초마다 몸 자리에 life초 남는 반투명 상자
COLOR_PLAYER_SLASH = (220, 240, 255)  # 공격 판정 중 베기 표시 (곡괭이 Lv1 색)
# 곡괭이 Lv1~5 색 (13.3 '색이 바뀐다', T64): 베기 표시·벽에 박은 곡괭이. 무쇠 → 강철 → 수정 → 청록 → 금
COLOR_PICKAXE = [COLOR_PLAYER_SLASH, (170, 200, 230), (200, 150, 255), (110, 240, 210), (255, 215, 90)]
COLOR_PLAYER_DEAD = (70, 70, 80)
COLOR_PLAYER_PARRY = (120, 255, 255)  # 패링 판정 중 몸 앞 방패 표시
COLOR_PLAYER_STUN = (110, 110, 150)   # 헛입력 경직 중 색
COLOR_PLAYER_ROCKFALL = (150, 120, 90)  # 낙반 시전·낙하 중 색 (T51)
COLOR_PLAYER_CAST_ARROW = (170, 150, 230)   # 결정 화살 시전 중 색 (T52)
COLOR_PLAYER_BREAK = (120, 220, 210)        # 돌파 충전·돌진 중 색 (T54)
COLOR_BREAK_READY = (230, 250, 240)         # 충전이 다 찬 고리 색
# 결정 디딤 (T52, 6.4): 공중 점프 때 발밑에 잠깐 생겼다 부서지는 결정 발판 (그림만, 판정 없음)
CRYSTAL_STEP = dict(w=56, h=10, life=0.18, shatter=dict(count=8, speed=(80, 240), life=0.3, size=6))
COLOR_CRYSTAL_STEP = (190, 170, 250)
COLOR_CRYSTAL_ARROW = (200, 185, 255)   # 결정 화살 (SKILLS.crystal_arrow)
PARRY_SHIELD_W = 10        # px, 패링 방패 표시 두께

# 디버그
COLOR_DEBUG_BODY = (0, 255, 0)
COLOR_DEBUG_ATTACK = (255, 0, 0)
COLOR_DEBUG_EXIT = (255, 255, 0)  # 방 출구

# 지형
COLOR_SOLID = (90, 90, 100)
COLOR_ONEWAY = (150, 130, 90)

# 환경 기믹 (T35, 12.6). 크기가 방 JSON에 없는 레버만 여기서 정한다
COLOR_SPIKE = (200, 200, 215)
COLOR_ACID = (120, 200, 60)
SPIKE_W = 16               # px, 가시 한 개의 밑변
SPIKE_STEP = 4             # px, 가시 삼각형을 쌓아 그리는 가로줄 두께
COLOR_CRACK_WALL = (110, 100, 95)
COLOR_SOIL = (125, 95, 65)         # 무른 흙벽 (굴착 대시로 통과, T46)
COLOR_SOIL_DOT = (90, 65, 45)      # 흙벽 표면 흙덩이 점
SOIL_DOTS = dict(step=24, size=6)  # px, 흙덩이 점 간격·크기
COLOR_HARD_SOIL = (95, 75, 60)     # 단단한 흙벽 (굴착 Lv3 대시로 통과, T51)
COLOR_HARD_SOIL_DOT = (60, 45, 35)
HARD_SOIL_DOTS = dict(step=14, size=8)   # px, 무른 흙벽보다 촘촘하고 굵은 점
COLOR_FRAGILE_FLOOR = (120, 110, 100)    # 깨지는 바닥 (낙반으로 파괴, T51)
COLOR_FRAGILE_LINE = (55, 50, 45)        # 깨지는 바닥 금
FRAGILE_CRACK_STEP = 32                  # px, 깨지는 바닥 금 간격
COLOR_THORN_VINE = (70, 95, 55)          # 가시 덩굴벽 (버팀 Lv2부터 매달림, Lv1 이하는 닿으면 환경 피해, T65)
COLOR_THORN_VINE_SPIKE = (205, 190, 140)
THORN_VINE = dict(touch=4, step=22, spike=6)   # px, 몸이 이만큼 가까우면 '닿음' · 양옆 가시 간격 · 가시 길이
COLOR_CRACK_LINE = (40, 35, 35)
CRACK_WIND = dict(count=6, dist=70, period=1.6, size=3)   # 균열벽(숨은 벽) 바람 단서: 양옆 dist px에서 균열로 빨려 드는 먼지 (7.5)
COLOR_CRACK_WIND = (175, 165, 150)
COLOR_ORE_CHUNK = (95, 85, 80)
COLOR_ORE = (240, 190, 90)
ORE_CHUNK_DOTS = 4         # 광석 덩어리 표면의 광석 점 개수
# 광맥벽 (T50 위치 표시, T64 곡괭이 Lv ORE_VEIN_LEVEL부터 깸. 최소판은 곡괭이 Lv1 고정이라 방에 만들지 않음): 어두운 바위에 희귀 광석 결
COLOR_ORE_VEIN = (70, 60, 75)
COLOR_ORE_VEIN_STREAK = (120, 230, 210)
ORE_VEIN_STREAKS = dict(step=28, size=6)   # px, 광석 결 점 간격·크기 (대각선 줄)
# 결정 숨주머니 (T50, 7.2): 곡괭이 hits번에 깨지고 숨 +CRYSTAL_POCKET_REFILL (영구). 안에 갇힌 공기 점이 위아래로 흔들린다
AIR_CRYSTAL = dict(hits=1, bubbles=3, bubble=5, bob=4, period=1.4)
COLOR_AIR_CRYSTAL = (150, 200, 235)
COLOR_AIR_CRYSTAL_EDGE = (225, 245, 255)
# 수정 스위치 (T50, 12.6): 투사체는 통과시키는 단단한 수정 기둥. 반사탄(결정 화살 포함)이 맞으면 켜지고 연결된 문이 열린다
# switches [x, y, "crystal", id, gate id], (x, y) = 아래쪽 중심. 켜진 뒤에는 반사탄도 통과한다
CRYSTAL_SWITCH = dict(w=40, h=180, facets=4)
COLOR_CRYSTAL_SWITCH = (120, 90, 190)
COLOR_CRYSTAL_SWITCH_ON = (200, 170, 255)
COLOR_CRYSTAL_SWITCH_EDGE = (215, 200, 250)
COLOR_GATE = (110, 60, 50)
COLOR_GATE_BAR = (60, 40, 35)
COLOR_ONE_WAY_MARK = (240, 220, 140)   # 한쪽 문의 열리는 쪽 표시
COLOR_SHADOW_CURTAIN = (25, 20, 45)    # 그림자 장막 (그림자 질풍으로만 통과, 12.6)
COLOR_SHADOW_STRAND = (90, 70, 140)    # 장막 안에서 흔들리는 그림자 실
SHADOW_CURTAIN = dict(alpha=210, strand_gap=12, strand_w=3, sway=5, sway_speed=3.0,
                      frame=0.35)   # s, 그림 프레임 하나 (3프레임이 아래로 흘러내림)
GATE_BAR_GAP = 16          # px, 문 창살 간격
# 봉인문 (T57, 12.6): gates [x, y, w, h, "seal", id]. 위에 서서(또는 옆에서) ↑ → 핵이 SEAL_CORES_REQUIRED개면
# 핵을 하나씩 끼우는 연출(플레이어 정지·숨 정지) 뒤 열려 opened에 남는다. 모자라면 몇 개 있는지 알림
SEAL = dict(reach=24,                 # px, 문 테두리에서 이 거리 안이면 ↑로 상호작용
            insert_each=0.6,          # s, 핵 하나를 끼우는 시간
            open_delay=0.6,           # s, 다 끼운 뒤 열리기까지
            slot_r=13, slot_gap=44,   # px, 핵 홈 반지름·간격 (문 가운데 줄, 봉인문 그림의 링에 맞춤)
            prompt_h=40,              # px, ↑ 표시 높이 (문 위)
            shake=8)                  # px, 열릴 때 화면 흔들림
COLOR_SEAL = (150, 115, 55)             # 금빛 석조 (R6 색)
COLOR_SEAL_EDGE = (215, 180, 100)
COLOR_SEAL_SLOT = (45, 35, 25)          # 빈 핵 홈
COLOR_SEAL_CORE = dict(crystal=(200, 170, 255), temple=(120, 220, 210), nest=(150, 120, 230))   # 끼운 핵 빛 (BOSS_CORE id)
LEVER_W, LEVER_H = 24, 48  # px, (x, y)는 레버 아래쪽 중심
LEVER_STICK = 36           # px, 손잡이 길이
COLOR_LEVER_BASE = (80, 70, 60)
COLOR_LEVER = (200, 170, 90)
COLOR_LEVER_ON = (130, 220, 120)
# 낙석 함정 (T41, 12.6): 방 JSON [x, y, w, h, "rockfall"] = 가로 x~x+w에 떨어져 바닥 y에 닿는다. 돌은 y+h에서 출발
# 몸 가운데가 영역 가운데에서 가로 range 안에 들어오면 빨간 그림자 warn초 → 낙석 → cooldown초 뒤 다시 대기
ROCKFALL_TRAP = dict(range=420, warn=0.6, fall_speed=1300, rock_h=48, cooldown=2.5,
                     shadow_h=10, shadow_alpha=150, shake=(5, 0.15),
                     debris=dict(count=10, speed=(120, 380), life=0.35, size=6))
COLOR_ROCK = (115, 95, 75)
COLOR_ROCK_SHADOW = (220, 40, 40)   # 빨간 예고 (14.5)

# 안전지대 (T36, 13.1). 흰색·빨간색은 쓰지 않는다. 의자 (x, y)는 아래쪽 중심
COLOR_SAFE_ZONE = (70, 150, 90)       # 초록빛 이끼
SAFE_ZONE_ALPHA = 45       # 0~255, 영역 칠
SAFE_ZONE_MOSS_H = 10      # px, 영역 바닥의 이끼 띠
SEAT_W, SEAT_H = 72, 28    # px
SEAT_BACK_H = 36           # px, 등받이 돌 높이 (몸 판정에는 넣지 않음)
COLOR_SEAT = (95, 110, 95)
COLOR_SEAT_RUNE = (140, 230, 160)     # 의자에 새긴 룬 문양 (앉으면 밝아짐)
COLOR_SEAT_RUNE_OFF = (80, 130, 95)
SIT_PROMPT_GAP = 16        # px, 앉을 수 있을 때 머리 위 ↑ 표시까지
SIT_BODY_RATIO = 0.7       # 앉아 있는 동안 몸을 이 비율 높이로 그린다 (판정은 그대로)

# 방 · 문
DOOR_W, DOOR_H = 60, 100   # px
DOOR_FRAME = 6             # px, 문틀 두께
COLOR_DOOR_FRAME = (60, 50, 40)
COLOR_DOOR_LOCKED = (110, 60, 50)
COLOR_DOOR_OPEN = (240, 220, 140)

# [v2] 보물상자 (x, y는 상자 아래쪽 중심, 템플릿의 chest_spot)
CHEST_W, CHEST_H = 52, 38  # px
CHEST_LID_H = 12           # px, 뚜껑 높이 (열리면 뚜껑이 위로 들린다)
CHEST_LID_LIFT = 14        # px
CHEST_BAND = 6             # px, 가운데 잠금쇠 폭
COLOR_CHEST = (170, 110, 50)
COLOR_CHEST_LOCKED = (95, 75, 60)   # 적이 남아 있을 때
COLOR_CHEST_OPENED = (110, 80, 50)
COLOR_CHEST_BAND = (255, 210, 90)
CHEST_PILLAR_TIME = 0.3    # s, 빛 기둥을 보여준 뒤 강화 화면
CHEST_PILLAR_W = 40        # px
CHEST_PILLAR_ALPHA = 200   # 0~255
COLOR_CHEST_PILLAR = (255, 240, 170)

# 패링
PARRY_WINDOW = 0.15        # s
PARRY_COOLDOWN = 0.5       # s, 성공 시 즉시 0으로
PARRY_FAIL_STUN = 0.4      # s
STUN_DAMAGE_BONUS = 1      # 패링 실패 경직 중 피격 시 +칸 (DAMAGE_CAP까지)
HITSTOP_PARRY = 0.08       # s
HITSTOP_KILL = 0.05        # s
ENEMY_STAGGER_TIME = 1.0   # s
STAGGER_DAMAGE_MULT = 1.5  # 비틀거리는 적이 받는 피해 배율
REFLECT_DAMAGE = 15        # 반사 투사체가 적·보스에 주는 피해 (적 체력 단위). × 투사체 reflect_mult × 각인 '거울 결정'
REFLECT_UNLOCK_FLAG = 'reflect'   # 이 플래그가 있어야 반사. 정예 갑각 대장 처치 시 추가
PROJECTILE_SHARD = dict(count=8, speed=(80, 260), life=0.2, size=4)  # 반사 해금 전 패링한 투사체가 튕겨 사라지는 파편. 색은 투사체 색

# ===== 월드 · 진행 (T33, 5.6 · 12.5) =====
START_ROOM = 'R0_01'       # 새 게임 첫 방 (도입부 광산)
TRANSITION_FADE = 0.25     # s, 방 전환 어두워짐·밝아짐 각각
TRANSITION_LOCK = 0.2      # s, 도착 후 출구를 무시하는 시간
EXIT_SPAWN_INSET = 48      # px, 도착 출구 안쪽으로 이만큼 들어온 자리
REGIONS = dict(            # 구역 이름·대표 색·기본 공기
    # rooms = 12.2 표의 방 수. 다 차기 전에는 구역에 걸린 검사가 경고만 낸다 (12.5 미작성 처리)
    mine=dict(name='광산', color=(120, 85, 55), air=None, rooms=4),       # None = 숨 게이지 없음
    corridor=dict(name='잊힌 회랑', color=(90, 100, 125), air='normal', rooms=12),
    moss=dict(name='이끼 동굴', color=(60, 120, 70), air='normal', rooms=12),
    crystal=dict(name='수정 광맥', color=(130, 90, 200), air='normal', rooms=12),
    temple=dict(name='침수 신전', color=(40, 120, 130), air='normal', rooms=10),
    nest=dict(name='그림자 둥지', color=(40, 50, 90), air='foul', rooms=10),
    # R6: 12.2 표 8방(목표판 7방)에 B6 아레나 2개(목표판 1개)가 들어 있어(11.4 B6) 보스방을 뺀 수는 범위와 상관없이 6 (18장)
    tomb=dict(name='왕의 묘실', color=(170, 130, 60), air='thin', rooms=6),
    test=dict(name='테스트', color=(110, 110, 120), air=None, rooms=0),   # data/rooms/test (개발용, 구역 검사 제외)
)
HUB_SHORTCUT_REGIONS = ['moss', 'crystal', 'temple', 'nest']   # R1 허브행 숏컷이 필요한 구역 (R2~R5, 12.5)
SAFE_ZONE_MAX_ROOMS = 4    # 어느 방에서든 가장 가까운 안전지대까지 최대 방 수 (게이트 방 제외)
CARVER_FROM_HUB_MAX = 10.0 # s, R1 허브 안전지대 → 새김터 이동 시간 상한
LOCKDOWN = dict(            # 잠금 전투방 (T66, docs/맵디테일.md 9). 웨이브를 다 잡아야 아레나 문이 열린다
    warn=0.6,              # s, 웨이브 적이 나타나기 전 바닥 먼지·그림자 예고
    min_dist=200,          # px, 플레이어에게서 이만큼 떨어져야 예고 자리에 적이 나타난다 (가까우면 멀어질 때까지 기다림)
    wave_gap=1.0,          # s, 웨이브를 다 잡은 뒤 다음 웨이브까지
    reward_ore=30,         # 임시. 처음 깰 때 광석 (방 JSON lockdown.reward_ore가 있으면 그 값). T20 광석 경제에서 정함
    shake=(8, 0.3),        # 문이 닫힐 때 흔들림 (세기 px, 시간 s)
    marker_w=24, marker_h=10,   # 예고 그림자 반폭·높이 (px)
)
R1_SEGMENT_MAX = 15.0      # s, 숨의 룬 전 R1에서 숨 회복 지점 사이 최단 이동 시간 상한 (용량 25 기준)
COLLECTIBLE_COUNTS = dict(  # 임시. 12.7 구역별 수집품 수 (상점·NPC·보스 몫 제외). validate_rooms.py 개수 검사 기준
    full=dict(rare_ore=dict(corridor=3, moss=3, crystal=3, temple=3, nest=3, tomb=1),
              engraving=dict(corridor=1, moss=5, crystal=3, temple=3, nest=2, tomb=0),
              miner=dict(corridor=1, moss=2, crystal=2, temple=1, nest=1, tomb=1),
              map_stone=dict(corridor=1, moss=1, crystal=1, temple=1, nest=1, tomb=1),
              tablet=dict(corridor=3, moss=3, crystal=3, temple=2, nest=2, tomb=2)),
    target=dict(rare_ore=dict(corridor=3, moss=3, crystal=4, temple=5, tomb=1),
                engraving=dict(corridor=1, moss=5, crystal=3, temple=5, tomb=0),
                miner=dict(corridor=1, moss=2, crystal=2, temple=2, tomb=1),
                map_stone=dict(corridor=1, moss=1, crystal=1, temple=1, tomb=1),
                tablet=dict(corridor=3, moss=3, crystal=3, temple=2, tomb=2)),
    minimum=dict(rare_ore=dict(corridor=4, moss=4), engraving=dict(corridor=1, moss=5),
                 miner=dict(corridor=1, moss=2), map_stone=dict(corridor=1, moss=1),
                 tablet=dict(corridor=3, moss=3)),
)
REGION_BG_TINT = 0.2       # 0~1, 배경색을 구역 색 쪽으로 섞는 비율 (구역 배경 그림이 없을 때)
# 구역 배경 그림 (T19, docs/프롬프트_범용AI.md 1장): assets/images/bg/<구역>/<파일>. 없는 층은 건너뛴다
# back = 화면 고정 1280×720. 나머지는 가로로 이어 붙이며 카메라 x의 parallax배로 움직인다 (세로는 화면 고정)
# y = 그림 아래쪽의 화면 y. top=True면 그림 위쪽을 화면 맨 위에 붙인다. 먼 층부터 그린다
BG_DIR = 'assets/images/bg'
BG_LAYERS = [
    dict(file='back.png'),
    dict(file='far.png', parallax=0.3, y=200),
    dict(file='near_bottom.png', parallax=0.6, y=0),
    dict(file='near_top.png', parallax=0.6, top=True),
]
# 구역 타일 그림 (T19, docs/프롬프트_범용AI.md 2장): assets/images/tile/<구역>/solid·solid_top·oneway.png
# 없는 구역은 발판을 COLOR_SOLID·COLOR_ONEWAY 도형으로 그린다 (systems/tiles.py)
TILE_DIR = 'assets/images/tile'
TILE_SCALE = 2             # 타일 그림 확대 배율 (배경 back과 같은 픽셀 크기. 32px 그림 = 화면 64px)

# ===== 도입부 (T41, 2.2) =====
# 광산(R0) 방 + 방 JSON triggers [x, y, w, h, 스크립트 이름, id] (systems/script.py). 처음 한 번만 (flags 'intro_done')
INTRO_WAKE_ZONE = 'R1_01:safe_a'   # 깨어나는 안전지대 = 자동 저장되는 rest_seat (13.6)
INTRO = dict(
    omen_shake=(6, 0.9),            # 이상 징후: 멀리서 울림 (세기 px, 시간 s)
    bats=dict(count=9, speed=(380, 560), w=14, h=8, flap=0.12, spread=260, delay=0.4,    # 반대쪽으로 날아가는 박쥐 떼
              height=(0.45, 0.9), bob=40, bob_speed=8),   # height = 화면 높이 비율, bob = 위아래 흔들림 px/s
    collapse_speed=250,             # px/s, 무너짐이 오른쪽으로 쫓아오는 속도 (PLAYER_SPEED보다 느리게)
    collapse_lead=420,              # px, 붕괴 시작 때 플레이어 뒤로 떨어진 거리
    collapse_shake=(7, 0.2),        # 붕괴 중 매 프레임 다시 거는 흔들림
    collapse_rubble=dict(rate=14, w=(16, 40), speed=(500, 900), life=1.0, spread=120),   # 무너짐 앞 spread px 안에 떨어지는 흙덩이 (개/s)
    fall_shake=(14, 0.6),           # 바닥이 꺼질 때
    black_fade=0.8,                 # s, 추락 끝 암전
    black_hold=1.4,                 # s, 깨어나기 전 검은 화면
    wake_fade=1.2,                  # s, 깨어나며 밝아짐
    hint_time=4.0,                  # s, 안내 문구가 HUD에 떠 있는 시간
    shaft_alpha=26,                 # 깨어나는 방 위 구멍으로 드는 바깥 공기 줄기
)
INTRO_SHAFT_COLORS = [(120, 85, 55), (70, 68, 66), (90, 100, 125)]   # 추락 갱 배경: 흙 → 암반 → 고대 석벽 (위 → 아래)
COLOR_COLLAPSE = (45, 35, 28)
COLOR_BAT_SWARM = (35, 30, 40)
SIGN = dict(y=170, pad=10, line_h=30, post_w=8, narrow=0.55)   # 벽 간판: y = 바닥에서 간판 아래까지, narrow = 영문·기호 글자 폭 비율
COLOR_SIGN = (105, 75, 45)
COLOR_SIGN_TEXT = (240, 220, 170)
INTRO_TEXT = dict(         # 간판(sign)·안내(hint) 트리거 id → (한글, 영어 대체)
    sign_move=('← →  이동     X  곡괭이', '← →  Move     X  Pickaxe'),
    sign_talk=('↑  말 걸기 · 읽기', '↑  Talk · Read'),
    sign_jump=('Z  누르는 만큼 높이 점프', 'Hold Z to jump higher'),
    sign_pogo=('공중에서 ↓ + X  아래 찍기', 'In the air  ↓ + X  Down strike'),
    sign_run=('무너진다! 오른쪽으로 달려라', 'Cave-in! Run right!'),
    hint_safe=('바람이 드는 곳 — 여기서는 숨을 쉴 수 있다', 'Air flows here - you can breathe'),
    hint_breath=('숨이 줄어든다. 안전지대에서 다시 찬다', 'Breath runs out. Safe zones refill it'),
)

# ===== 카메라 (T32, 14.2) =====
CAMERA_LERP = 8.0
CAMERA_LOOKAHEAD_X = 120
CAMERA_LOOK_VERTICAL = 180
CAMERA_LOOK_HOLD = 0.5
CAMERA_FALL_LOOKAHEAD = 120
CAMERA_CULL_MARGIN = 100   # px, 화면 밖 이만큼까지는 그린다 (5.3)

# ===== 룬 (T30. 레벨별 효과는 8장) =====
RUNE_ICON = {r: f'assets/images/icon/rune_{r}.png' for r in ('breath', 'burrow', 'brace')}   # 룬 획득 연출 문양 (없으면 도형)
TITLE_BG = 'assets/images/ui/title_bg.png'   # 타이틀 배경 1280×720
RUNE_MAX_LEVEL = dict(breath=5, burrow=3, brace=3, crystal=3, breakthrough=3, shadow=3)
ABILITY_RUNE = dict(      # 능력 → (룬, 필요 레벨). player.can(능력)이 본다 (6.2, 8.2 표)
    dash=('burrow', 1), rockfall=('burrow', 2), hard_soil=('burrow', 3),
    wall_cling=('brace', 1), thorn_cling=('brace', 2), brace_breath=('brace', 3),
    crystal_step=('crystal', 1), crystal_arrow=('crystal', 2), crystal_step2=('crystal', 3),
    breakthrough=('breakthrough', 1), breakthrough_pierce=('breakthrough', 2), air_breakthrough=('breakthrough', 3),
    shadow_dash=('shadow', 1), shadow_quick=('shadow', 2), shadow_far=('shadow', 3),
)
RUNE_UPGRADE_COST = dict(  # 임시. 레벨 n→n+1 비용 (광석, 희귀 광석). 인덱스 0 = Lv1→2 (8.3)
    breath=[(60, 0), (400, 1), (900, 1), (1600, 2)],   # 첫 강화 150 → 60 (R1에서 확실히 모을 수 있는 양)
    burrow=[(300, 1), (900, 1)],
    brace=[(400, 1), (1000, 1)],
    crystal=[(500, 1), (1200, 2)],
    breakthrough=[(700, 1), (1500, 2)],
    shadow=[(900, 1), (1800, 2)],
)
RUNE_ORDER = ['breath', 'burrow', 'brace', 'crystal', 'breakthrough', 'shadow']   # 강화 목록 순서 (8.2 표)
SKILLS = dict(            # 룬 기술 (8.2). 피해는 적 체력 단위
    rockfall=dict(damage=15, shockwave_damage=20, fall_speed=1500, shockwave_w=300,   # 굴착 Lv2 (4장 값)
                  shockwave_h=60),   # px, 충격파 높이 (발밑부터, T51)
    crystal_arrow=dict(damage=15, speed=900, size=(60, 30)),                         # 결정 Lv2 (T52)
)
SKILL_CAST_TIME = 0.2     # s, 룬 기술 시전(Cast). 이 동안 공중에 멈추고 피격 시 취소 (8.2)
RUNE_LV_EFFECT = dict(    # 룬 레벨 효과 수치 (8.2). 매번 기본값에서 다시 계산
    burrow_lv3_dash_mult=1.3,       # 굴착 Lv3 대시 거리
    brace_lv3_drain_mult=0.5,       # 버팀 Lv3 매달린 동안 숨 소모
    crystal_lv3_steps=2,            # 결정 Lv3 디딤 횟수
    breakthrough_lv2_damage=20,     # 돌파 Lv2 돌진 중 적 관통 피해 (적 체력 단위)
    shadow_lv2_cooldown_mult=0.7,   # 그림자 Lv2 질풍 쿨
    shadow_lv3_dist_mult=1.4,       # 그림자 Lv3 질풍 거리
)
ROCKFALL_WAVE = dict(count=24, speed=(200, 520), life=0.4, size=8, color=(160, 140, 110))   # 낙반 착지 충격파 먼지
ROCKFALL_SHAKE = dict(amp=7, time=0.15)
HINT_FAIL_COUNT = 2        # 숨막이 갱에서 기절한 횟수 → 보름 힌트, 한 번 더 기절하면 지도 물음표 (7.5)

# 룬 획득 연출 (T43, 8.5). rune_get_mode. 흰색·빨간색은 쓰지 않는다
RUNE_GET = dict(
    hitstop=0.1,           # s, 처음 멈춤
    dim=0.3,               # s, 화면이 어두워짐
    absorb=0.8,            # s, 룬 문양이 플레이어에게 흡수
    flash=0.3,             # s, 섬광 (구역색)
    short=0.5,             # s, 강화 때 짧은 연출 (8.3). 문양 흡수 + 섬광을 이 시간에 몰아서
    dim_alpha=170,         # 0~255
    glyph_size=56,         # px, 룬 문양 한 변
    glyph_rise=220,        # px, 문양이 처음 떠 있는 높이 (플레이어 머리 위)
    flash_alpha=150,       # 0~255
)
RUNE_HINT_MAX_RUNES = 3    # 보유 룬이 이 수 이하일 때만 카드에 '룬지기' 안내 줄 (8.3 '처음 3번만')
COLOR_RUNE_GLYPH = (140, 180, 220)
RUNE_CARD = dict(w=560, h=300, pad=28, line_h=34)   # px, 설명 카드
CARVER_CARD = dict(w=300, h=230, gap=24, top=560, visible=3)   # px, 강화 목록 카드 (top = 카드 위쪽 화면 y, visible장씩 ←→로 넘김)
COLOR_MAP_QUESTION = (240, 200, 120)     # 지도 새김터 물음표 (7.5)

ENGRAVE_SLOTS = dict(      # 룬 레벨별 각인 홈 수 (인덱스 = 룬 레벨)
    breath=[0, 2, 2, 3, 3, 4], burrow=[0, 1, 1, 2], brace=[0, 1, 1, 2],   # breath는 '받아친 숨' 몫으로 +1
    crystal=[0, 1, 1, 2], breakthrough=[0, 1, 1, 2], shadow=[0, 1, 1, 2],
)
PICKAXE_ENGRAVE_SLOTS = [1, 1, 2, 2, 3]   # 곡괭이 Lv1~5
ITEMS_PATH = 'data/items.json'   # 각인·수집품 이름·설명·대상 (각인 id 목록 = kind가 engraving인 항목, 8.4 표 순서)

# ===== 각인 효과 수치 (키 = 8.4 표의 id) =====
ENGRAVING = dict(
    miners_grit=1.2,                       # 곡괭이 피해 배율
    last_stand=1.75,                       # 체력 1칸일 때 피해 배율
    deep_lung=1.15,                        # 숨 용량 배율 (7.6 게이트 판정에 포함)
    steady_breath=0.5,                     # 숨 고르기 시간 배율
    thrifty_breath=0.7,                    # 숨 고르기 비용 배율
    wind_step=0.7,                         # 대시 쿨 배율
    long_dash=1.5,                         # 대시 거리 배율
    dash_strike=dict(window=0.5, mult=2.0),
    mirror_crystal=2.0,                    # 반사 피해 배율
    counter_wave=dict(damage=10, speed=700, size=(120, 40)),
    sharp_counter=0.05,                    # 패링 판정 +s
    stone_skin=0.4,                        # 피격 무적 +s
    thorn_shell=dict(damage=15, radius=100),
    first_breath=2.0,                      # 질식 간격 배율
    breath_echo=2.0,                       # '되받은 숨': 패링 숨 배율
)
# third_strike → THIRD_STRIKE, quick_hands → ATTACK_COOLDOWN_QUICK, long_handle → ATTACK_RANGE_LONG,
# ore_magnet → ORE_MAGNET_RADIUS, parry_breath → BREATH_PER_PARRY, compass → 수치 없음
COLOR_COUNTER_WAVE = (150, 230, 255)       # 「반격 파동」 (v2 검기 색)
THORN_STREAK = dict(count=10, length=(60, 100), life=0.2, width=3, color=(190, 170, 120))   # 「가시 갑각」

# 각인 화면 (T44, engrave_mode). 왼쪽 = 곡괭이·룬과 홈, 오른쪽 = 보유 각인. 좌표는 화면 px
ENGRAVE_UI = dict(
    title_y=680, top=620, left_x=40, row_h=62, name_w=160, slot_w=148, slot_h=40, slot_gap=8, slot_pad=6,
    right_x=840, right_w=400, list_row_h=32, list_rows=13, desc_y=150, help_y=30, border=3,
)
COLOR_ENGRAVE_PANEL = (30, 30, 42)
ENGRAVE_DIM_ALPHA = 230     # 0~255, 각인 화면·인벤토리 뒤 화면을 어둡게 (HUD가 비치지 않게)
COLOR_ENGRAVE_SLOT = (55, 55, 70)
COLOR_ENGRAVE_SET = (140, 180, 220)      # 다른 홈에 끼워진 각인 표시
COLOR_ENGRAVE_LOCKED = (110, 110, 125)
# 인벤토리 (T44, inventory_mode, I). 왼쪽 = 룬·장비·수집품, 오른쪽 = 보유 각인
ENGRAVING_ICON = 'assets/images/icon/{}.png'   # 각인 아이콘 (각인 id). 없으면 이름만
ENGRAVING_ICON_SIZE = 24   # px, 목록에 그리는 크기
INVENTORY_UI = dict(title_y=680, top=620, left_x=60, right_x=640, set_x=260, line_h=30, list_rows=12, desc_y=150, help_y=30)

# ===== 디버그 메뉴 (T34, F4 방 이동 · F7 개별 지급) =====
DEBUG_GIVE_FLAGS = ['reflect', 'whetstone', 'met_oram', 'intro_done']   # F7에서 켜고 끄는 플래그 (13.6)
DEBUG_MENU_W = 560         # px
DEBUG_MENU_ROWS = 16       # 한 화면에 보이는 줄 수 (넘치면 스크롤)
DEBUG_MENU_ROW_H = 30      # px
DEBUG_MENU_PAD = 20        # px
COLOR_DEBUG_MENU = (30, 30, 40)
COLOR_DEBUG_MENU_SELECTED = (255, 220, 120)
COLOR_DEBUG_MENU_ON = (130, 220, 120)

# 연출 (흔들림 세기는 px, 시간은 s)
SHAKE_PARRY, SHAKE_PARRY_TIME = 8, 0.15
SHAKE_HIT, SHAKE_HIT_TIME = 5, 0.12
SHAKE_KILL, SHAKE_KILL_TIME = 3, 0.08
COLOR_FLASH_PARRY = (255, 255, 255)
FLASH_PARRY_ALPHA = 170    # 0~255
FLASH_PARRY_TIME = 0.12    # s
COLOR_HIT_FLASH = (230, 30, 30)
HIT_FLASH_ALPHA = 150      # 0~255, 피격 시 화면 테두리 플래시
HIT_FLASH_TIME = 0.3       # s
HIT_FLASH_BORDER = 28      # px
PARTICLE_GRAVITY = -1200   # px/s^2
# speed는 (최소, 최대) px/s, life는 s, size는 px
PARRY_SPARK = dict(count=14, speed=(250, 600), life=0.25, size=6, color=(255, 250, 200))
KILL_PARTICLE = dict(count=18, speed=(150, 450), life=0.5, size=8)  # 색은 적 몸 색
HIT_PARTICLE = dict(count=10, speed=(150, 350), life=0.3, size=6)   # 색은 COLOR_HIT_FLASH
PARRY_MISS_PUFF = dict(count=6, speed=(40, 120), life=0.3, size=6, color=(140, 140, 170))
DOOR_SPARK = dict(count=24, speed=(80, 300), life=0.6, size=6)      # 색은 COLOR_DOOR_OPEN
WALL_DEBRIS = dict(count=20, speed=(100, 380), life=0.5, size=8)    # 벽·덩어리가 부서질 때. 색은 벽 색
ORE_SPARK = dict(count=6, speed=(120, 300), life=0.4, size=5)       # 광석 덩어리를 칠 때. 색은 COLOR_ORE
# 빛줄기: length는 (최소, 최대) 뻗는 길이 px, width는 굵기 px
PARRY_STREAK = dict(count=8, length=(70, 130), life=0.18, width=3, color=(255, 255, 230))
KILL_STREAK = dict(count=6, length=(40, 80), life=0.15, width=2, color=(255, 255, 255))
GROGGY_STREAK = dict(count=14, length=(140, 260), life=0.45, width=4, color=(255, 220, 120))
SHAKE_GROGGY, SHAKE_GROGGY_TIME = 12, 0.3
COLOR_FLASH_GROGGY = (255, 220, 120)
FLASH_GROGGY_ALPHA = 120   # 0~255
FLASH_GROGGY_TIME = 0.3    # s

# 예고
TELEGRAPH_MIN = 0.3        # s, 모든 공격 예고 최소 시간
COLOR_PARRYABLE = (255, 255, 255)
COLOR_UNPARRYABLE = (239, 68, 68)

# 적
KNOCKBACK_TIME = 0.15      # s, 넉백 거리를 이 시간 동안 나눠 밀어낸다
TELEGRAPH_BLINK = 0.06     # s, 예고 번쩍임 주기
COLOR_ENEMY_WINDUP = (255, 240, 180)   # 공격 모션 중 무기 표시
COLOR_ENEMY_SLASH = (255, 150, 60)     # 공격 판정 중 베기 표시
COLOR_ENEMY_STAGGER = (220, 210, 90)   # 패링당해 비틀거리는 중 색
# ===== 적 (T42, 10.2. 피해는 칸 단위, hp는 적 체력 단위, ore = 처치 시 광석) =====
# 앞줄은 4장 값 그대로, 둘째 줄부터는 v2에서 이어받은 행동·그림 값. 색은 구역 색(REGIONS)에 맞춘다
# 갱도 벌레: 바닥을 일정 속도로 기어 다니다 앞이 벽이거나 발판 끝이면 돌아선다. 공격 없음 (접촉만)
CRAWLER = dict(hp=8, speed=60, damage=1, ore=2,
               w=46, h=22, color=(150, 130, 105), detect_range=0, attack_range=0, attack_cooldown=0,
               edge_probe=4)   # px, 발 앞 이만큼 아래에 바닥이 없으면 발판 끝
# 적 스프라이트 (docs/프롬프트_픽셀아트.md 2장): 키 = 적 클래스의 sprite_key. 시트 규칙은 PLAYER_SPRITES와 같다
# walk = 움직이는 동안 반복 (멈추면 그 프레임에서 멈춤)
# dead = 죽은 자리에서 한 번 재생하고 마지막 프레임을 hold초 보인 뒤 사라진다 (판정 없음, EnemyCorpse)
ENEMY_SPRITES = {
    'crawler': dict(cell=64,
                    walk=dict(path='assets/images/crawler/walk.png', durations=[0.12] * 4),
                    # 들썩 → 뒤집힘 → 다리 버둥 → 멈춤
                    dead=dict(path='assets/images/crawler/dead.png', durations=[0.08, 0.1, 0.12, 0.2], hold=0.5)),
    # 공중 적: anchor 'center' = 몸 중심이 셀 가운데. fly = 늘 반복(멈춰 있어도 날갯짓), dive = 0번 예고·공격 모션, 1번 돌진
    # stagger = 맞아서 움찔하는 동안(ENEMY_FLINCH_TIME) 한 번. dead의 fall = 날개를 접으며 바닥까지 떨어진다
    'bat': dict(cell=96, anchor='center',
                fly=dict(path='assets/images/bat/fly.png', durations=[0.09] * 4),
                dive=dict(path='assets/images/bat/dive.png', durations=[0.1, 0.1]),
                stagger=dict(path='assets/images/bat/stagger.png', durations=[0.05] * 3),
                dead=dict(path='assets/images/bat/dead.png', durations=[0.08, 0.1, 0.12, 0.2], hold=0.5, fall=True)),
    # idle = 서 있는 동안 반복(방패를 앞에 든 숨쉬기), walk = 움직이는 동안 반복
    # slash = 상태별 한 장: 0 예고(칼을 높이 듦) · 1 공격 모션(내려옴) · 2 베기(Active, 앞으로 뻗음) · 3 후딜레이 (2연타면 두 번)
    # rush = 0 예고(방패 뒤로 웅크림) · 1 공격 모션 · 돌진(Active) 동안 2·3번 반복(발 구름). 후딜레이는 idle
    # stagger = 비틀거림(ENEMY_STAGGER_TIME)·움찔(ENEMY_FLINCH_TIME) 동안 한 번, 마지막 유지. dead = 무릎 꺾여 엎드림
    'shell_warrior': dict(cell=128,
                          idle=dict(path='assets/images/shell_warrior/idle.png', durations=[0.2] * 4),
                          walk=dict(path='assets/images/shell_warrior/walk.png', durations=[0.1] * 6),
                          slash=dict(path='assets/images/shell_warrior/slash.png', durations=[0.1] * 4),
                          rush=dict(path='assets/images/shell_warrior/rush.png', durations=[0.6, 0.2, 0.1, 0.1]),
                          stagger=dict(path='assets/images/shell_warrior/stagger.png', durations=[0.05, 0.08, 0.12]),
                          dead=dict(path='assets/images/shell_warrior/dead.png',
                                    durations=[0.08, 0.1, 0.1, 0.12, 0.2], hold=0.5)),
    # B6 타락한 왕 에르딘 (docs/프롬프트_픽셀아트.md 4.6). 셀 256, 발 = 셀 맨 아래 가운데
    # 공격 시트는 상태마다 한 장: 0 예고 · 1 공격 모션 · 2 공격(Active) · 3 후딜레이 (objects/bosses/fallen_king.py STATE_FRAME)
    #   slash = 검을 머리 위로 높이 듦 → 내려침 → 앞으로 낮게 뻗음 → 회수 (3연베기는 세 번, 페이크는 0번에서 멈춤)
    # 아직 없는 시트는 idle 첫 장으로 대신한다
    'king': dict(cell=256,
                 idle=dict(path='assets/images/king/idle.png', durations=[0.25] * 4),
                 walk=dict(path='assets/images/king/walk.png', durations=[0.15] * 4),
                 slash=dict(path='assets/images/king/slash.png', durations=[0.1] * 4),
                 # leap = 검을 몸 뒤로 당기고 반대 팔을 앞으로 → 숙이며 내밂 → 찌르며 날아감(2·3) → 깊이 숙인 착지(4)
                 leap=dict(path='assets/images/king/leap.png', durations=[0.1] * 5),
                 # spear = 왼팔을 어깨 뒤로 젖힘(손 위 빛 창은 코드) → 머리 위로 휘두름 → 팔을 앞으로 뻗음(후딜레이도 유지)
                 spear=dict(path='assets/images/king/spear.png', durations=[0.1] * 4),
                 # sweep = 깊이 웅크려 검끝을 바닥에 댐 → 끌어당김 → 발목 높이로 뻗음 → 일어섬
                 sweep=dict(path='assets/images/king/sweep.png', durations=[0.1] * 4),
                 # inhale = 숨 거두기 예고·지속 동안 반복 (두 팔을 벌리고 고개를 젖혀 들이켬), tired = 그 뒤 지침 반복
                 inhale=dict(path='assets/images/king/inhale.png', durations=[0.15] * 4),
                 tired=dict(path='assets/images/king/tired.png', durations=[0.3] * 2),
                 # raise_hand = 룬 화살비: 왼팔을 높이 들고 손에 금빛 (0 예고 · 1·2 유지, 후딜레이는 평소 자세)
                 raise_hand=dict(path='assets/images/king/raise.png', durations=[0.1] * 4),
                 # salute = 분신 돌진: 검을 얼굴 앞에 세로로 세움 (칼끝 보랏빛), summon = 페이즈 전환 포효 반복
                 salute=dict(path='assets/images/king/salute.png', durations=[0.1] * 4),
                 summon=dict(path='assets/images/king/summon.png', durations=[0.15] * 4),
                 # float = 2페이즈 부유 (다리를 늘어뜨린 한 장 + 2px 내린 복사본으로 둥실거림)
                 float=dict(path='assets/images/king/float.png', durations=[0.4] * 2),
                 # groggy = 한쪽 무릎을 꿇음 (반복), dead = 무릎 꿇고 고개 젖혀 숨을 내뱉고 엎어짐 (합 = BOSS_DEATH_FALL)
                 #   쓰러진 뒤 마지막 장면을 hold초 남긴다 (boss_base.fall)
                 groggy=dict(path='assets/images/king/groggy.png', durations=[0.2] * 4),
                 dead=dict(path='assets/images/king/dead.png', durations=[0.2, 0.25, 0.25, 0.3, 0.3, 0.2], hold=3.0)),
    # 최소판 빠른 에셋 (2026-12-13, 사용자 요청 '어색해도 빠르게'): 움직임 없는 한 장(tools/static_sprite.py).
    # walk 한 장을 모든 상태에 쓴다 (예고 번쩍임·'!'는 draw_sprite가 덧그림). 동작 시트를 만들면 바꾼다
    **{key: dict(cell=cell, walk=dict(path=f'assets/images/{key}/idle.png', durations=[1.0]))
       for key, cell in (('thorn_flower', 96), ('spore_shroom', 96), ('vine_lurker', 96), ('shell_captain', 192),
                         ('borer', 256), ('moss_warden', 256), ('statue', 128))},
}
# 동굴 박쥐 (← v2 플라잉 몹): 플레이어 머리 위 hover_height에 떠 있다가 급강하. dive_time 동안(착지하면 즉시) 몸 전체가 공격 판정
BAT = dict(hp=10, speed=150, dive_speed=600, damage=1, telegraph=0.5, ore=3,
           w=40, h=28, color=(105, 80, 120), detect_range=800, hover_height=220,
           attack_range=60, hover_tolerance=40, ceiling_margin=40,
           windup=0.15, dive_time=0.5, recover=0.6, attack_cooldown=1.2)
# 갑각 전사 (← v2 근거리 병사): 베기 2연타. 2타째는 combo_telegraph만큼 짧게 예고한다
# 방패 돌진(빨간 예고, 패링 불가): shield_rush_chance 확률로 베기 대신 rush_time 동안 rush_speed로 앞으로 돌진
SHELL_WARRIOR = dict(hp=22, speed=180, damage=1, telegraph=0.5, shield_rush_chance=0.25, ore=6,
                     w=44, h=68, color=(95, 115, 140), detect_range=700, attack_range=80,
                     windup=0.15, active=0.1, recover=0.25, combo_telegraph=0.3, combo_recover=0.6,
                     attack_cooldown=0.8, hitbox=(70, 48),
                     rush_telegraph=0.6, rush_windup=0.2, rush_time=0.4, rush_speed=650, rush_recover=0.7,
                     rush_damage=1, rush_hitbox=(24, 64))
COLOR_SHIELD = (150, 150, 170)
# 가시꽃 (← v2 궁수): 제자리 고정. shoot_range 안이면 플레이어를 조준해 가시 (cooldown마다)
THORN_FLOWER = dict(hp=15, thorn_speed=500, damage=1, telegraph=0.6, cooldown=2.0, ore=4,
                    w=40, h=56, color=(70, 140, 90), detect_range=1280, speed=0, shoot_range=900,
                    windup=0.2, active=0.05, recover=0.4)
COLOR_THORN_BUD = (200, 90, 130)
# 투사체 (가시 등). size는 정사각 hitbox 한 변, length는 그림 길이
ARROW = dict(size=14, length=36, color=(240, 230, 200), image='assets/images/projectile/thorn.png')
COLOR_REFLECTED = (120, 255, 255)  # 반사되어 플레이어 소유가 된 투사체
DISC_STEP = 3              # px, 원형 투사체를 가로 띠로 나눠 그리는 간격
# 포자 버섯 (T47, 10.3): 제자리 고정. 플레이어가 trigger_dist 안이면 부풂(빨간 예고) → 자기 자리에 포자 구름
#   구름 = 반지름 cloud_radius, cloud_time초 동안 남는 장판. 닿으면 한 번 피해 + 안에 있으면 숨 spore 배율. 죽을 때도 구름
SPORE_SHROOM = dict(hp=12, trigger_dist=120, damage=1, telegraph=0.6, cloud_radius=80, cloud_time=2.0, ore=3,
                    w=48, h=44, color=(150, 120, 80), speed=0, detect_range=0, attack_range=0,
                    windup=0.15, recover=1.2, attack_cooldown=1.5,
                    swell=0.35)       # 예고 중 몸이 이 비율만큼 커진다 (그림만)
COLOR_SHROOM_CAP = (200, 170, 70)
SPORE_CLOUD = dict(alpha=110, fade=0.4, dots=14, dot=5, drift=18, hit_h=1.6)   # hit_h = 판정 높이 / 반지름
COLOR_SPORE_CLOUD = (220, 200, 80)
# 덩굴 매복충 (T47, 10.3): 땅속(바닥에 둔 경우) 또는 천장(spawn y가 공중)에 숨어 hitbox 없음, 흙 무더기·늘어진 덩굴로 위치 힌트
#   몸 중심에서 가로 ambush_dist 안에 오면 빨간 예고(telegraph) → 튀어나와 물기(패링 불가). 천장이면 떨어지며 문다
#   그 뒤로는 근접 적: 접근해 할퀴기 (흰 예고 claw_telegraph, 패링 가능)
VINE_LURKER = dict(hp=18, ambush_dist=150, damage=1, telegraph=0.4, claw_telegraph=0.5, ore=5,
                   w=46, h=40, color=(80, 110, 60), speed=150, detect_range=700, attack_range=70,
                   bite_windup=0.1, bite_active=0.25, bite_recover=0.6, bite_rise=520, bite_hitbox=(60, 50),
                   bite_lunge=500,   # px/s, 물기 중 플레이어 쪽으로 튀어나가는 속도 (천장이면 떨어지는 동안 가로 속도 상한)
                   claw_windup=0.12, claw_active=0.1, claw_recover=0.45, claw_hitbox=(60, 40),
                   attack_cooldown=1.0, ceiling_probe=8)   # px, spawn 바로 아래 이만큼 안에 바닥이 없으면 천장 매복
COLOR_LURKER_MOUND = (95, 75, 50)
COLOR_LURKER_VINE = (70, 120, 55)
# 독 거머리 (T53, 10.3): spawn이 들어 있는 water 영역 안에서만, 수면 아래 depth px에서 헤엄친다 (가로 swim_speed)
#   플레이어 발이 수면 위에 있고 가로 trigger_dist 안이면 흰 예고 → 포물선 도약 (위로 leap_speed, 가로는 플레이어 x 쪽,
#   leap_vx_max까지). 도약 중에는 몸 전체가 공격 판정. 물로 돌아오면 recover 뒤 다시 헤엄 (active = 도약 시간 상한)
#   물 밖 땅에 떨어지면 stranded초 동안 퍼덕이다 죽는다 (광석은 그대로 뿌림)
LEECH = dict(hp=10, swim_speed=180, leap_speed=700, trigger_dist=200,
             damage=1, telegraph=0.4, ore=3,
             w=40, h=18, color=(110, 140, 60), speed=180, detect_range=600, attack_range=0,
             windup=0.1, active=3.0, recover=0.5, attack_cooldown=1.2,
             leap_vx_max=350, depth=6, stranded=1.0, flop=0.08,   # flop = 퍼덕임 좌우 뒤집기 간격 (그림)
             splash=dict(count=8, speed=(80, 220), life=0.3, size=5))
COLOR_LEECH_SPOT = (200, 190, 80)
# 유적 골렘 (T53, 10.3): 느린 접근, 넉백·경직 없음 (패링 비틀거림은 있음)
#   ① 주먹 (흰): attack_range 안에서 앞으로 내지름
#   ② 충격파 (빨강, 패링 불가): 바닥을 내려쳐 양쪽으로 바닥을 따라 가는 낮은 파동 (shockwave_speed, 벽·발판 끝에서 사라짐, 점프로 넘김)
#   attack_range 안이면 shockwave_chance로 충격파, 아니면 주먹. wave_range 안 · attack_range 밖이면
#   공격 쿨이 끝날 때마다 shockwave_chance로 충격파, 아니면 reroll초 동안 걸어서 다가간다
RUIN_GOLEM = dict(hp=45, speed=90, damage=2, telegraph=0.7, shockwave_chance=0.4,
                  shockwave_speed=450, ore=12,
                  w=80, h=110, color=(95, 125, 120), detect_range=900, attack_range=110,
                  wave_range=600, reroll=0.8, attack_cooldown=1.0,
                  fist=dict(windup=0.25, active=0.12, recover=0.6, hitbox=(90, 60)),
                  wave=dict(telegraph=0.8, windup=0.3, active=0.1, recover=0.9),
                  wave_w=40, wave_h=36,   # 충격파 한 줄 크기 (px)
                  dust=dict(count=8, speed=(80, 240), life=0.35, size=6), shake=(4, 0.12))
COLOR_GOLEM_RUNE = (120, 220, 210)   # 골렘 몸의 룬 무늬 (가슴·눈)

# 수정 유생 (← v2 견습 마법사): keep_distance ± distance_tolerance 유지, shoot_range 안이면 조준해 수정탄 1발 (흰색)
CRYSTAL_SPRITE = dict(hp=13, speed=120, keep_distance=450, bolt_speed=350,
                      damage=1, telegraph=0.7, cast_cooldown=2.0, ore=4,
                      w=38, h=60, color=(150, 110, 210), detect_range=1280,
                      distance_tolerance=60, shoot_range=900,
                      windup=0.2, active=0.05, recover=0.5)
# 수정 술사 (← v2 숙련 마법사): 수정탄 bolt_count발 부채꼴(사이각 bolt_spread도, 흰색) 또는
#   circle_chance 확률로 플레이어 발밑 결정 장판(빨간색, 패링 불가)
#   blink_trigger_dist 안으로 들어오면 blink_dist만큼 순간 후퇴 (예고 없음, blink_cooldown)
CRYSTAL_SAGE = dict(hp=25, speed=120, keep_distance=400, bolt_speed=450, bolt_count=3,
                    bolt_spread=15, damage=1, telegraph=0.6, cast_cooldown=2.5,
                    circle_chance=0.35, circle_radius=90, circle_delay=0.8,
                    blink_trigger_dist=150, blink_dist=250, blink_cooldown=4.0, ore=8,
                    w=42, h=66, color=(110, 70, 170), detect_range=1280,
                    distance_tolerance=60, shoot_range=900,
                    windup=0.25, active=0.05, recover=0.6,
                    circle_telegraph=0.5, circle_windup=0.2, circle_recover=0.6, circle_damage=1)
COLOR_STAFF = (150, 110, 80)
COLOR_STAFF_ORB = (190, 140, 255)
# 마력탄: 화살과 같은 반사 처리, 원형. 반사하면 reflect_mult배 (견습 마법사를 반사탄 한 방에 처치하는 수준)
MAGIC_BOLT = dict(size=18, length=0, color=(190, 140, 255), reflect_mult=3.0, round=True)
# 바닥 마법진 (패링 불가): 빨간 테두리 예고 → delay 후 active 동안 빛 기둥 폭발, 기둥 안에 있으면 피해
# 테두리는 바닥에 눕힌 타원(세로 = 반지름 × ring_flat)을 점 ring_dots개로 그린다
MAGIC_CIRCLE = dict(active=0.12, pillar_h=150, ring_flat=0.3, ring_dots=24, dot=6,
                    warn_alpha=70, pillar_alpha=200, pillar_color=(255, 150, 60))

# 쌍낫 사마귀 (← v2 쌍단검 병사): 빠르게 접근해 combo연속 베기 (흰색). 첫 타 예고 telegraph, 이후 각 타는 combo_interval 예고
#   패링해도 연타가 끊기지 않고 다음 타로 이어간다 (연속 패링 연습). 마지막 타를 패링하면 비틀거린다
SCYTHE_MANTIS = dict(hp=20, speed=260, damage=1, telegraph=0.35,
                     combo=3, combo_interval=0.3, ore=7,      # combo_interval >= TELEGRAPH_MIN
                     w=40, h=62, color=(70, 90, 140), detect_range=900, attack_range=70,
                     windup=0.08, active=0.08, recover=0.12, last_recover=0.7,
                     attack_cooldown=1.0, hitbox=(64, 44))
# 그림자 사냥꾼 (← v2 그림자 암살자): keep_distance ± distance_tolerance를 두고 배회. 공격 쿨타임이 끝나면
#   ① 순간이동 기습 (빨간색): 예고 → fade_time 동안 흐려짐 → 플레이어 등 뒤 offset px에 나타나 appear_windup 후 베기
#      (teleport_cooldown. 등 뒤가 벽·화면 밖이면 앞쪽에 나타난다)
#   ② stab_chance 확률로(또는 기습 쿨타임 중이면) 걸어서 접근해 정면 찌르기 (흰색)
#   흐려지는 동안 몸 알파값은 fade_alpha[0] → fade_alpha[1]
SHADOW_STALKER = dict(hp=18, speed=200, damage=1, telegraph=0.5,
                      teleport_cooldown=4.0, fade_time=0.4, stab_chance=0.5, ore=7,
                      w=38, h=64, color=(60, 55, 100), detect_range=1280, attack_range=80,
                      keep_distance=320, distance_tolerance=60, attack_cooldown=1.2,
                      stab_windup=0.2, stab_active=0.1, stab_recover=0.5, stab_hitbox=(80, 26),
                      appear_windup=0.3, slash_active=0.12, slash_recover=0.7, slash_hitbox=(80, 60),
                      offset=80, fade_alpha=(220, 0))
COLOR_DAGGER = (200, 210, 225)
# 연습 석상 (9.5): 플레이어가 near_range 안에 있으면 interval마다 흰 내려치기 (피해 0, 패링 숨 0)
#   hits_to_break번 패링하면 부서지며 광석 ore (영구). 곡괭이로 치면 회색 스파크만
TRAINING_STATUE = dict(interval=3.0, telegraph=0.5, hits_to_break=3, ore=20,   # 피해 0, 패링 숨 0
                       w=60, h=110, color=(120, 120, 125), near_range=360,
                       windup=0.15, active=0.1, recover=0.5, hitbox=(80, 90), recoil=0.4)
COLOR_STATUE_CRACK = (60, 60, 65)
STATUE_SPARK = dict(count=5, color=(150, 150, 155))   # 곡괭이로 쳤을 때 회색 스파크

# 쇠뇌 함정 (T48, 12.6): hazards [x, y, w, h, "bolt_trap"] = 벽면에 박힌 쇠뇌 몸통. 방 가운데 쪽으로 수평 발사
#   플레이어가 쏘는 쪽 앞 range px 안 + 몸이 쇠뇌 높이 ± band px 안이면 interval마다 흰 예고(telegraph) → 화살 1발
#   화살은 흰색(패링 가능). 반사 해금 전 패링 = 튕겨 사라짐, 해금 후 = 반사. 패링 숨 0 (owner = 함정, kind 'hazard')
TRAP_BOLT = dict(speed=600, interval=1.5, damage=1, telegraph=0.4,   # 함정: 패링 숨 0
                 range=700, band=160,
                 size=14, length=40, color=(230, 225, 205),   # 화살 (projectile spec)
                 image='assets/images/projectile/trap_bolt.png')
COLOR_BOLT_TRAP = (110, 95, 80)
BOLT_TRAP_IMAGE = 'assets/images/gimmick/bolt_trap.png'   # 쇠뇌 몸통 (몸 높이에 맞춰 줄여 가운데. 쏘는 쪽 = 그림 오른쪽)
COLOR_BOLT_TRAP_BOW = (160, 140, 110)
# 쇠뇌 과녁 (T48, 9.5): objects ["target", x, y, id] (x, y = 아래쪽 중심). 반사 해금 뒤에만 나타나는 연습용 쇠뇌
#   face 쪽(플레이어 쪽)으로 interval마다 흰 예고 → 화살. 반사한 화살이 과녁에 hits_to_break번 맞으면 부서지며 광석 (영구)
#   곡괭이로 치면 회색 스파크만, 패링 숨 0 (kind 'statue')
BOLT_TARGET = dict(interval=2.0, telegraph=0.5, hits_to_break=3, ore=20, range=1100,
                   w=56, h=96, color=(120, 105, 85), muzzle_h=40,   # muzzle_h = 발 위 화살이 나가는 높이
                   ring_r=22, ring_y=0.7, ring_colors=((230, 80, 70), (240, 235, 220)),   # 과녁판 (ring_y = 높이 비율)
                   bow=(8, 48))   # 쇠뇌 활 그림 (가로, 세로)

# 정예 갑각 대장 (T48, 10.4): R2 반격의 시련. objects ["elite", x, y, "shell_captain", id]
#   보스 공통 구조(11.2)의 아레나 잠금·자세 게이지만 쓴다 (타이틀 카드·페이즈·처치 후 안전지대 없음). 투사체 없음
#   ① 3연베기 (흰): slash.telegraph → 2·3타는 combo_telegraph (TELEGRAPH_MIN 이상)
#   ② 도약 내려찍기 (흰): 웅크림 → 플레이어 발밑으로 포물선 도약(air_time초) → 착지까지 몸 아래 hitbox
#   ③ 방패 돌진 (빨강): 갑각 전사와 같음, 더 빠르고 길다
#   패턴 고르기: 거리 near_range 이하면 near 가중치, 아니면 far 가중치. 패턴 사이 BOSS_IDLE_GAP
ELITE_SHELL_CAPTAIN = dict(hp=80, speed=200, damage=1, telegraph=0.5, ore=60,
                           w=60, h=92, color=(80, 100, 130), detect_range=1280, near_range=130,
                           near=dict(slash3=3, leap=1, rush=1), far=dict(slash3=0, leap=2, rush=2),
                           slash=dict(windup=0.15, active=0.1, recover=0.2, hitbox=(80, 60)),
                           combo_telegraph=0.3, last_recover=0.7,
                           leap=dict(windup=0.2, air_time=0.7, recover=0.8, hitbox=(110, 50), max_dist=520,
                                     dust=dict(count=10, speed=(80, 260), life=0.4, size=7)),
                           rush=dict(telegraph=0.6, windup=0.2, active=0.55, recover=0.9, speed=720,
                                     hitbox=(28, 84)))
# 정예 신전 골렘 (T53, 10.4): R4 신전 중층. objects ["elite", x, y, "temple_golem", id]. 유적 골렘 확장, 넉백·경직 없음
#   ① 주먹 2연타 (흰): fist.telegraph → 2타는 combo_telegraph
#   ② 충격파 (빨강): 유적 골렘과 같음 (양쪽 바닥 파동, 점프로 넘김)
#   ③ 돌진 (빨강): 예고 때 바라본 방향으로 rush.speed, 벽에 닿거나 active가 끝나면 멈춤
#   패턴 고르기: 거리 near_range 이하면 near 가중치, 아니면 far 가중치. 패턴 사이 BOSS_IDLE_GAP
ELITE_TEMPLE_GOLEM = dict(hp=150, speed=90, damage=2, telegraph=0.7, ore=120,
                          w=110, h=150, color=(70, 125, 130), detect_range=2560, near_range=170,
                          near=dict(fist2=3, wave=1, rush=1), far=dict(fist2=0, wave=2, rush=2),
                          fist=dict(windup=0.25, active=0.12, recover=0.3, hitbox=(110, 80)),
                          combo_telegraph=0.4, last_recover=0.8,
                          wave=dict(telegraph=0.8, windup=0.3, active=0.1, recover=1.0),
                          rush=dict(telegraph=0.8, windup=0.3, active=1.2, recover=1.0, speed=520,
                                    hitbox=(30, 130)),
                          shockwave_speed=450, wave_w=48, wave_h=40,
                          dust=dict(count=12, speed=(80, 280), life=0.4, size=7), shake=(6, 0.15))
ELITE_NAME = dict(shell_captain='갑각 대장', temple_golem='신전 골렘')   # 하단 이름 (보스 HUD를 같이 쓴다)
ELITE_NAME_EN = dict(shell_captain='Shell Captain', temple_golem='Temple Golem')
ELITE_REWARD_ENGRAVINGS = dict(shell_captain=['counter_wave', 'breath_echo'])   # 처치 보상 각인 (10.4)
ELITE_REWARD_RARE_ORE = dict(temple_golem=2)   # 처치 보상 희귀 광석 (10.4, 아이템 줍기 전이라 바로 더한다)
ELITE_REWARD_GATE = dict(temple_golem='short_elite')   # 처치하면 같은 방의 이 문이 열린다 (구역 안 숏컷, 10.4)

# ===== 자세 · 보스 공통 (9.4, 11.2) =====
POSTURE_MAX = 100
POSTURE_PARRY = 34         # 근접 공격 패링
POSTURE_PER_HIT = 4        # 곡괭이 적중
POSTURE_PER_SKILL = 8      # 룬 기술 적중 (T51)
POSTURE_REFLECT = 34       # 반사탄 적중
GROGGY_TIME = 3.0          # s
GROGGY_SLOWMO = 0.3        # s
SLOWMO_SCALE = 0.3         # 슬로모션 중 월드에 전달하는 frame_time 배율
GROGGY_DAMAGE_MULT = 1.5   # 그로기 중 받는 피해 배율
GROGGY_RISE_INVULN = 0.3   # s, 그로기에서 일어난 직후 무적 (11.2)
BOSS_HP_BAR = False        # 체력바 대신 몸으로 알린다 (원칙 12)
BOSS_INTRO_CARD_TIME = 2.0 # s, 첫 만남 등장 연출 + 타이틀 카드 (입력 잠금, 숨 정지)
BOSS_INTRO_SHORT = 0.6     # s, 재도전 짧은 등장
PHASE_TRANSITION_TIME = 1.5  # s, 무적 + 포효
BOSS_IDLE_GAP = (0.3, 0.8)   # s, 패턴 사이 대기 (이 범위에서 무작위)
BOSS_MAX_REPEAT = 2        # 같은 패턴 연속 최대 횟수
BOSS_DEATH_SLOWMO = 0.8    # s
BOSS_DEATH_FALL = 1.5      # s, 처치 슬로모션·섬광 뒤 쓰러지기까지 (11.2 '1.5초 뒤 쓰러짐')
BOSS_RUNBACK_MAX = 15.0    # s, 앉는 자리 → 보스방 아레나 트리거
BOSS_RUNBACK_AIRLESS_MAX = 3.0   # s, 그중 안전지대 영역 밖(숨을 쓰는) 이동 시간 상한
BOSS_DAMAGE_STAGE_HP = (0.66, 0.33)   # 체력 비율이 이 아래로 내려가면 damage_stage 1, 2 (원칙 12)
BOSS_STAGE_DARKEN = 0.82   # damage_stage 한 단계마다 몸 색에 곱한다
BOSS_CRACK = dict(width=4, step=6, color=(30, 25, 25))   # 외형 단계 균열 선 (도형)
GROGGY_SQUASH = 0.55       # 그로기 중 쓰러진 몸 높이 비율 (그림만, 판정은 그대로)
BOSS_WEAK_POINT = dict(radius=14, color=(255, 240, 160), blink=0.15)   # 그로기 약점 (깜빡임 간격 s)
BOSS_AIR_BURST = dict(count=18, speed=(150, 420), life=0.6, size=8)    # 그로기·처치 공기 분출 (색 COLOR_BREATH)
BOSS_INTRO_ROAR = dict(shake=10, shake_time=0.5)   # 등장 포효
BOSS_DEATH_FLASH = dict(color=(255, 255, 255), alpha=200, time=0.4)
COLOR_ARENA_GATE = (90, 85, 80)        # 아레나 돌문
# 기믹 그림 (T19, docs/프롬프트_범용AI.md 3·4장). 없으면 도형으로 그린다
BREAKABLE_TEXTURE = dict(crack='assets/images/gimmick/crack_wall.png',   # 부서지는 벽 (32×32, TILE_SCALE배, 벽 왼쪽 위부터
                         soil='assets/images/gimmick/soil_wall.png',     # 위아래·좌우 반복). 균열벽은 친 만큼 코드 금이 더해진다
                         hard_soil='assets/images/gimmick/hard_soil_wall.png',
                         ore_vein='assets/images/gimmick/ore_vein_wall.png',
                         ore_chunk='assets/images/gimmick/ore_chunk.png',   # 광석 덩어리 (32×32, 친 뒤부터 코드 금)
                         floor='assets/images/gimmick/break_floor.png')     # 깨지는 바닥 (32×12, 가로 반복. 2배 = 높이 24)
AIR_CRYSTAL_IMAGE = 'assets/images/gimmick/air_crystal.png'   # 결정 숨주머니 (40×56, 1배, 아래 가운데 맞춤. 공기 방울은 코드가 위에 그린다)
THORN_VINE_IMAGE = 'assets/images/gimmick/thorn_vine_wall.png'   # 가시 덩굴벽 (24×64, TILE_SCALE배 = 폭 48, 벽 가운데 맞춰 세로 반복)
GATE_TEXTURE = dict(v='assets/images/gimmick/lever_gate.png', h='assets/images/gimmick/lever_gate_h.png')   # 레버문·아레나 문 철창 (1배, 세로/가로 반복)
ONE_WAY_TEXTURE = dict(right='assets/images/gimmick/one_way.png', left='assets/images/gimmick/one_way_l.png')   # 한쪽 문 판자문 (48×64, 1배, 위에서부터 세로 반복). 빗장이 open_from 쪽
SHADOW_CURTAIN_IMAGE = 'assets/images/gimmick/shadow_curtain.png'   # 그림자 장막 (48×36 × 3프레임 가로 시트, 1배, 왼쪽 위부터 반복)
SEAL_IMAGE = 'assets/images/gimmick/seal_door.png'   # 봉인문 석판 (200×64, 1배로 문 크기에 맞춤. 링 3개 = SEAL slot 위치, 끼운 핵은 코드가 그림)
WATER_TEXTURE = dict(body='assets/images/env/water.png', top='assets/images/env/water_top.png')   # 물 (TILE_SCALE배)
SPRING_IMAGE = 'assets/images/env/spring.png'   # 숨샘 수반 (TILE_SCALE배, 공기 줄은 코드가 위에 그린다)
TABLET_IMAGE = 'assets/images/env/tablet.png'   # 석판·경고 석판 (TILE_SCALE배 = TABLET_W×TABLET_H)
NPC_PROP = dict(oram=('assets/images/env/carver_altar.png', -110),   # NPC id → (소품 그림, 가운데 x 오프셋 px). TILE_SCALE배,
                borum=('assets/images/env/camp.png', -150),          # 바닥 = NPC 발. 새김터 작업대·보름 캠프·하르 대장간 (보름 R0는 없음)
                har=('assets/images/env/forge.png', 80))
# NPC·실종 광부 한 장 그림 (셀 128, 발 = 셀 맨 아래 가운데, 1배. 최소판 빠른 에셋). 키 = NPC id, 'miner' = 실종 광부·캠프 광부
NPC_IMAGE = dict(borum='assets/images/npc/borum.png', borum_mine='assets/images/npc/borum.png',
                 har='assets/images/npc/har.png', oram='assets/images/npc/oram.png', miner='assets/images/npc/miner.png')
NPC_IMAGE_CELL = 128
SEAT_IMAGE = dict(off='assets/images/env/seat.png', lit='assets/images/env/seat_lit.png')   # 안전지대 앉는 자리 (TILE_SCALE배, lit = 마지막으로 앉은 자리)
HAZARD_IMAGE = dict(spike='assets/images/env/spike.png', acid='assets/images/env/acid.png')   # 가시·산성 (32×12, 영역 높이에 맞춰 늘려 가로 반복)
SAFE_ZONE_IMAGE = dict(glow='assets/images/env/safe_glow.png',   # 영역 전체에 늘려 그리는 초록 공기 빛
                       moss='assets/images/env/safe_moss.png')   # 영역 바닥 이끼 띠 (TILE_SCALE배, 가로 반복)
AIR_VENT_IMAGE = dict(normal='assets/images/env/air_vent.png',     # 숨구멍 (TILE_SCALE배). 가로 4칸 = 공기 흔들림 3프레임 + 쿨다운 중(공기 없음)
                      moss='assets/images/env/air_vent_moss.png',  # 이끼 동굴 숨구멍
                      cells=4, used=3, order=(0, 1, 0, 2), frame_time=0.2,   # 흔들림은 order 순서로 frame_time초씩
                      rock_cy=12)   # 칸 아래 끝에서 바위 가운데까지 (그림 px). 바위 가운데 = 숨구멍 중심
COLOR_LOCKDOWN_MARK = (40, 30, 25)     # 잠금 전투방 웨이브 예고 그림자 (T66)
BOSS_PARRY_RECOIL = 0.5    # s, 보스는 패링당해도 길게 비틀거리지 않고 이만큼만 멈칫한다
COLOR_BOSS_GROGGY = (230, 200, 60)
# ===== 보스 (11.4). 체력은 T58 숨 예산에 맞춰 다시 조정할 수 있음 =====
# B1 바위껍질 굴착충 (T46). 첫 줄은 4장 값 그대로, 둘째 줄부터 행동·그림 값
# 패턴 선택: base 가중치에서 거리 > far_dist면 charge = far_weight, 거리 < near_range면 tail = near_weight (11.4 선택 규칙)
#   잠행(burrow)은 연속 금지, 낙석(rockfall)은 쿨 rockfall_cooldown, 연속 돌진(double_charge)은 2페이즈부터
# 2페이즈: 걷기·돌진 속도 × p2_speed_mult (예고·반격 틈 시간은 그대로), 낙석 rock_count[1]개
BOSS_BORER = dict(hp=200, damage=1, phase_hp=[0.5], p2_speed_mult=1.2,
                  rock_count=[4, 6], charge_speed=700, ore=200,
                  w=170, h=84, color=(125, 105, 85), color_phase2=(150, 95, 70), speed=90, detect_range=1280,
                  near_range=150, far_dist=400, far_weight=3, near_weight=3,
                  base=dict(charge=1, tail=1, burrow=1, rockfall=1, double_charge=0),
                  phase2_base=dict(charge=1, tail=1, burrow=1, rockfall=1, double_charge=2),
                  rockfall_cooldown=8.0,
                  # 돌진 (흰): 몸을 뒤로 웅크림 telegraph → 벽에 닿을 때까지 직진 (active는 상한) → 벽에 부딪혀 recover초 멈춤
                  charge=dict(telegraph=0.6, windup=0.1, active=3.0, recover=1.0, hitbox=(40, 70)),
                  # 연속 돌진 (흰, 2페이즈): 돌진 2회 왕복. 첫 충돌 뒤 turn_recover초에 돌아서 next_telegraph 예고 후 다시 돌진
                  double_charge=dict(turn_recover=0.3, next_telegraph=0.3),
                  # 꼬리 휘두르기 (흰): 플레이어에게 등을 돌려 꼬리를 듦 → 몸 뒤쪽(플레이어 쪽) 반원
                  tail=dict(telegraph=0.5, windup=0.1, active=0.15, recover=0.6, hitbox=(170, 150)),
                  # 잠행 돌격 (빨강): 예고 시작 때 플레이어 발밑 x를 정함. dig초 동안 땅으로 파고들고, 예고 내내 그 자리에 균열·먼지
                  #   → 그 자리에서 솟구침 (몸 위로 hitbox) → 착지 recover초
                  burrow=dict(telegraph=0.8, windup=0.1, active=0.3, recover=0.8, hitbox=(150, 220), dig=0.3,
                              crack_w=150, crack_h=14),
                  # 낙석 (빨강): 천장 박치기 telegraph → 그림자 shadow초 → 낙석. 보스는 recover초 정지 (active는 박치기 순간)
                  #   낙석 자리: 하나는 플레이어 발밑, 하나는 숨구멍 위(있으면), 나머지는 아레나 안에 고르게
                  rockfall=dict(telegraph=0.6, windup=0.1, active=0.1, recover=1.2, shadow=0.7,
                                rock_w=70, rock_h=60, hit_h=110, fall_time=0.25, hit_time=0.12, margin=120),
                  # 그림 (도형): 껍질 마디 수, 머리·꼬리 크기
                  segments=4, head_w=36, head_h=50, tail_len=60, tail_h=22, dig_dust=dict(count=8, speed=(60, 200), life=0.4, size=6),
                  wall_shake=(8, 0.2), shell_burst=dict(count=26, speed=(150, 480), life=0.7, size=10))
COLOR_BORER_SHELL = (150, 135, 115)    # 등껍질 마디
COLOR_BORER_BELLY = (200, 150, 120)    # 그로기·2페이즈에 드러나는 몸통
COLOR_BORER_CRACK = (90, 70, 55)       # 잠행 균열
BOSS_FIGHT_TARGET = dict(  # 임시. 보스전 예상 시간(초). BOSS_PARRY_BREATH 초기값 어림에 참고 (숨예산 5.6)
    borer=50, moss_warden=80, archsage=90, colossus=100, scythe=110, king=180, first_miner=90,
)
# 보스 패링 숨 (docs/숨예산.md 5장): 「받아친 숨」 장착 시 보스(몸·투사체) 패링 1회당 숨. 「되받은 숨」 배율 없음
# 보스 Bn의 공격 n/8을 패링하면 숨이 유지되게: 8 × d ÷ (n × a). a = 공격/초, d = 소모/초 (tools/breath_budget.py가 계산)
BOSS_REGION_N = dict(borer=1, moss_warden=2, archsage=3, colossus=4, scythe=5, first_miner=5, king=6)  # 패링 비율 n/8의 n
BOSS_PARRY_SHARE_DIV = 8
BOSS_PARRY_MARGIN = 0.15              # 흰 공격 비율 여유 (숨예산 5.5)
BOSS_PARRY_BREATH = dict(             # T58: B1~B5는 헤드리스 측정(페이즈별 a·d, 가장 큰 값)으로 확정 (18장 187번)
    borer=19.8, moss_warden=10.3, archsage=3.7, colossus=9.3, scythe=3.1,
    king=6.9,                         # T59: 헤드리스 측정 (P2 흰 공격 부족 보정, 18장)
    first_miner=3.5,                  # T63: 헤드리스 측정 (a 0.59·흰 100%·d 1.3 foul, 18장)
)
BOSS_RUNE = dict(borer='burrow', moss_warden='brace', archsage='crystal', colossus='breakthrough', scythe='shadow')   # 처치 보상 룬 (11.4 보상)
BOSS_ENGRAVING = dict(first_miner='first_breath')   # 처치 보상 각인 (11.4 숨은 보스). 룬이 없는 보스는 각인 안내 문구만
BOSS_CORE = dict(archsage='crystal', colossus='temple', scythe='nest')   # 처치 보상 봉인 핵 id (world_state.cores, 11.4 보상)
BOSS_CORE_CARD = dict(colossus='temple_core', scythe='nest_core')   # 아이템이 없는 보스의 핵 카드 (룬 카드 뒤, rune_get_mode). B3은 숫돌 카드에 함께
# B2 이끼 수문장 (T49, ← v2 대검 기사). 첫 줄은 4장 값 그대로, 둘째 줄부터 행동·그림 값. 넉백을 받지 않는다
# 패턴 선택: 거리 < near_range → near 표(내려찍기·회전), 아니면 far 표(돌진·도약) (11.4 선택 규칙). 회전 쿨 spin_cooldown
# 2페이즈(체력 phase_hp 아래): 이끼 갑옷이 벗겨짐(color_phase2, 균열) + 내려찍기+충격파·도약 내려찍기 추가 (phase2_near·far)
BOSS_MOSS_WARDEN = dict(hp=320, damage=1, heavy_damage=2, phase_hp=[0.5],
                        spin_radius=180, shockwave_speed=500, ore=300,
                        w=80, h=120, color=(95, 125, 90), color_phase2=(135, 130, 115), speed=110, detect_range=1280,
                        near_range=200, spin_cooldown=5.0,
                        near=dict(slam=3, spin=2), far=dict(thrust=1),
                        phase2_near=dict(slam=2, spin=2, slam_wave=2), phase2_far=dict(thrust=1, leap=2),
                        # 내려찍기 (흰): 대검을 머리 위로 → 정직한 단발
                        slam=dict(telegraph=0.6, windup=0.2, active=0.12, recover=0.8, hitbox=(140, 130)),
                        # 회전 베기 (빨강, heavy_damage): 몸을 비틂 + '!' → 몸 중심 반경 spin_radius. 끝나면 어지러움 recover초
                        spin=dict(telegraph=0.7, windup=0.2, active=0.45, recover=1.0, hitbox_h=90),
                        # 돌진 찌르기 (흰): 대검을 수평으로 → speed로 직진. 예고 시작 때 플레이어까지 거리 + overshoot만큼
                        #   (최소 min_dist, active는 상한). 벽에 막히면 끝
                        thrust=dict(telegraph=0.5, windup=0.15, active=0.9, recover=0.6, hitbox=(70, 40),
                                    speed=900, overshoot=60, min_dist=200),
                        # 내려찍기 + 충격파 (2페이즈): 내려찍기(흰) → 바닥이 빛남 glow초(빨강 예고) → 양쪽으로 충격파
                        #   (shockwave_speed, 벽까지, 점프로 넘기). 반격 틈은 충격파 뒤 recover초
                        slam_wave=dict(glow=0.3, recover=0.8, wave_w=40, wave_h=40),
                        # 도약 내려찍기 (흰, 2페이즈): 무릎을 굽힘 → 플레이어 발밑(최대 max_dist)으로 air_time초 포물선,
                        #   떨어질 자리에 그림자. 내려오는 동안만 몸 아래 판정 → 착지 후 recover초
                        leap=dict(telegraph=0.5, windup=0.1, air_time=0.8, recover=1.0, hitbox=(120, 60), max_dist=700,
                                  shadow_w=120, shadow_h=10),
                        # 그림 (도형): 이끼 조각 수·크기, 어지러움 별, 착지·충격파 먼지
                        moss_tufts=5, moss_size=14, dizzy=dict(dots=3, radius=26, speed=6.0, size=6),
                        dust=dict(count=10, speed=(80, 260), life=0.4, size=7), land_shake=(8, 0.2),
                        peel=dict(count=24, speed=(150, 420), life=0.7, size=9))
COLOR_GREATSWORD = (200, 200, 220)
COLOR_MOSS_ARMOR = (70, 140, 70)        # 1페이즈 이끼 갑옷 조각
COLOR_SHOCKWAVE = (239, 68, 68)         # 충격파 (빨강 = 패링 불가)
COLOR_LEAP_SHADOW = (20, 20, 20)        # 도약 내려찍기 떨어질 자리
# B5 쌍낫 군주 (T56, ← v2 쌍검 기사). 첫 두 줄은 4장 값 그대로, 그다음부터 행동·그림 값. 넉백을 받지 않는다
# 패턴 선택: 거리 near_range 이하면 near, 그보다 멀면 far 가중치 (11.2). 순간이동 기습 쿨 teleport_cooldown, 소용돌이 쿨 vortex_cooldown
# 2페이즈(체력 phase_hp 아래): 이동 속도 × phase2_speed_mult, 예고·동작 시간 ÷ phase2_speed_mult (예고는 TELEGRAPH_MIN 이상,
#   패턴 끝 반격 틈은 그대로), phase2_near/far 가중치(빨강 비율 증가 + 소용돌이), 페이크
# 페이크 (원칙 14, 2페이즈만): 4연속 베기를 고를 때 feint_chance로 예고(흰)만 하고 feint_recover 동안 멈춘다.
#   패턴 feint_cycle개에 최대 1회, 페이크 다음 패턴은 반드시 흰 패턴(feint_next)
# 패턴별 피해는 11.4 표: 4연속 베기·낫날 1, 순간이동 기습 2(heavy_damage), 소용돌이 1
BOSS_SCYTHE = dict(hp=560, damage=1, heavy_damage=2, phase_hp=[0.5],
                   phase2_speed_mult=1.2, ore=500,
                   w=60, h=110, color=(55, 60, 105), color_phase2=(95, 45, 110),
                   speed=230, detect_range=1280, near_range=180,
                   teleport_cooldown=3.0, vortex_cooldown=4.0,
                   near=dict(combo=3, teleport=1, throw=1), far=dict(teleport=2, throw=3),
                   phase2_near=dict(combo=3, teleport=2, throw=1, vortex=2),
                   phase2_far=dict(teleport=3, throw=2, vortex=2),
                   feint_chance=0.35, feint_cycle=4, feint_recover=0.6, feint_next=('combo', 'throw'),
                   # 4연속 베기 (흰): 두 낫을 교차 telegraph → 각 타 next_telegraph 번쩍임 (리듬 연속 패링).
                   #   패링해도 연타가 끊기지 않고 자세만 쌓인다. 타마다 step px 앞으로. 마지막 타 뒤에만 last_recover
                   combo=dict(count=4, telegraph=0.5, next_telegraph=0.3, windup=0.1, active=0.1,
                              recover=0.1, last_recover=0.8, hitbox=(90, 60), step=24),
                   # 순간이동 기습 (빨강): 그림자로 녹아듦 telegraph → 플레이어 등 뒤 offset px에 나타나 windup
                   #   → 플레이어 쪽으로 lunge_speed 대시 베기(active) → recover
                   teleport=dict(telegraph=0.5, windup=0.3, active=0.25, recover=0.7, hitbox=(90, 70),
                                 offset=120, lunge_speed=900),
                   # 낫날 투척 (흰): 한 팔을 뒤로 telegraph → 회전 낫날 수평 발사 (패링·반사 가능)
                   throw=dict(telegraph=0.6, windup=0.15, active=0.05, recover=0.8, speed=600),
                   # 그림자 낫 소용돌이 (빨강, 2페이즈): 공중으로 rise px 떠올라 회전 telegraph (rise_time 동안 상승)
                   #   → 예고가 끝날 때 플레이어 발밑(가로 max_dx px까지)을 정하고 그 바닥에 빨간 표시, windup 동안 멈칫
                   #   → dive_speed로 그 자리까지 대각선 내리꽂기 (착지까지 active, active는 상한) → 착지 후 recover.
                   #   내리꽂는 동안 몸 둘레 hitbox. 표시 크기 mark_w × mark_h
                   vortex=dict(telegraph=0.6, windup=0.25, active=1.5, recover=1.0, hitbox=(130, 130),
                               rise=260, rise_time=0.3, dive_speed=1100, max_dx=520, mark_w=130, mark_h=10),
                   # 그림 (도형): 낫 자루·날 크기, 소용돌이 회전, 녹아듦 투명도, 착지 먼지
                   scythe=dict(handle=70, thick=7, blade=46, blade_h=10),
                   spin=dict(speed=14.0, radius=62, blades=2),
                   fade_alpha=70, dust=dict(count=10, speed=(80, 260), life=0.4, size=7), land_shake=(7, 0.18))
# 회전 낫날 (11.4 B5). 반사하면 reflect_mult배 피해 (반사 강화 배율과 곱해진다)
SCYTHE_BLADE = dict(size=40, length=0, color=(170, 150, 230), round=True, reflect_mult=3.0)
# 숨은 보스 먼저 떨어진 광부 (T63, 11.4). 첫 줄은 4장 값 그대로, 둘째 줄부터 행동·그림 값. 1페이즈, 넉백을 받지 않는다
# 패턴은 모두 흰색(피해 damage). 거리 near_range 이하면 near, 그보다 멀면 far 가중치 (11.2). 쿨 *_cooldown
# 받아치기 자세 (공격 아님): 곡괭이를 가로로 들고 guard_time초 정지. 이때 곡괭이로 때리면 받아쳐 플레이어 패링 실패 경직
#   (PARRY_FAIL_STUN, 피해 없음) → 자세를 풀고 곧바로 다음 패턴. 기다리면 guard_gap초 빈틈
BOSS_FIRST_MINER = dict(hp=450, damage=1, guard_time=1.0, throw_speed=700, ore=300,
                        w=44, h=88, color=(120, 108, 96), color_shell=(70, 64, 90),
                        speed=210, detect_range=1280, near_range=200,
                        near=dict(combo=3, dash=1, guard=2), far=dict(dash=3, throw=2, guard=1),
                        dash_cooldown=2.0, throw_cooldown=3.0, guard_cooldown=4.0, guard_gap=1.0,
                        # 곡괭이 3연타 (흰): 곡괭이를 어깨 위로 telegraph → 각 타 next_telegraph 번쩍임 (연속 패링).
                        #   패링해도 연타가 끊기지 않고 자세만 쌓인다. 타마다 step px 앞으로. 마지막 타 뒤에만 last_recover
                        combo=dict(count=3, telegraph=0.5, next_telegraph=0.3, windup=0.1, active=0.1,
                                   recover=0.1, last_recover=0.8, hitbox=(80, 60), step=20),
                        # 대시 베기 (흰): 몸을 낮춤 telegraph → speed로 active초 가로지르며 베기 → recover
                        dash=dict(telegraph=0.4, windup=0.05, active=0.4, recover=0.6, speed=950, hitbox=(70, 60)),
                        # 곡괭이 투척 (흰): 팔을 크게 젖힘 telegraph → 회전 곡괭이가 range px 날아갔다(벽에 닿아도) 돌아옴.
                        #   가는 길·오는 길 각각 패링·반사 가능 (반사하면 광부에게 날아감). 곡괭이가 없는 동안과
                        #   돌아온 뒤 recover초는 맨손 (반격 틈)
                        throw=dict(telegraph=0.6, windup=0.15, active=0.05, recover=1.2, range=640),
                        # 그림 (도형): 곡괭이 자루·머리, 머리 등불, 갑각 조각
                        pickaxe=dict(handle=56, thick=6, head=34, head_h=8), lamp=6,
                        shell=dict(w=0.6, h=0.35), crouch=0.75, dash_dust=dict(count=6, speed=(60, 180), life=0.3, size=5))
# 회전 곡괭이 (11.4 숨은 보스). 반사하면 reflect_mult배 피해 (반사 강화 배율과 곱해진다)
MINER_PICKAXE = dict(size=36, length=0, color=(190, 175, 150), round=True, reflect_mult=2.0, spin=16.0)
COLOR_MINER_GUARD = (150, 150, 165)     # 받아치기 자세 번쩍임 (공격이 아니라 흰·빨강이 아님)
COLOR_MINER_LAMP = (255, 210, 120)      # 안전모 등불
# B6 타락한 왕 에르딘 (T59, 11.4). 첫 줄은 11.4 값, 둘째 줄부터 행동·그림 값. 넉백을 받지 않는다
# 3페이즈 (페이즈당 300): P1 지상 — 3연베기·도약 찌르기·룬 창·낮은 휩쓸기
#   P2(66%) 공중 부유(hover px 위, float_speed로 플레이어 위쪽을 따라감) + 아레나에 발판 3개(p2_platforms, oneway)
#     — 룬 창 3연속·숨 거두기·룬 화살비·분신 돌진
#   P3(33%) 완전판: 바닥(방 JSON collapse_floor)이 무너져 아래 pit_room으로 떨어진다 → 지하수가 rising_speed px/s로
#     water_max px까지 차오름(물 영역 = water 배율). 지상 패턴 + P2 패턴 + 페이크, 속도 × p3_speed_mult
#     목표판(SCOPE == 'target'): 같은 방에서 P1·P2 패턴 혼합 + 속도 × p3_speed_mult (11.4 축소안)
# 페이즈 전환마다 숨 + phase_breath_refill, 대사 한 줄(phase_lines), PHASE_TRANSITION_TIME, 투사체 제거
# 패턴 선택: 거리 near_range 이하면 *_near, 아니면 *_far 가중치 (P2는 거리 무관 p2). 쿨다운은 <이름>_cooldown
# 페이크 (원칙 14, P3만): 3연베기를 고를 때 feint_chance로 예고(흰)만 하고 feint_recover 멈춤. feint_cycle개에 최대 1회,
#   다음 패턴은 반드시 흰(feint_next)
# 패턴별 피해는 11.4 표: 낮은 휩쓸기만 2(heavy_damage), 나머지 1. 숨 거두기는 피해 없음(빨간 공격 1회로 센다)
BOSS_KING = dict(hp=900, damage=1, heavy_damage=2, phase_hp=[2 / 3, 1 / 3], ore=0,
                 phase_breath_refill=30.0, p3_speed_mult=1.2, rising_speed=10.0, water_max=700,
                 pit_room='R6_B6b',
                 w=70, h=130, color=(170, 130, 60), color_p2=(150, 105, 50), color_p3=(120, 80, 45),
                 speed=170, detect_range=1280, near_range=220,
                 hover=300, float_speed=170, float_offset=160,
                 p2_platforms=[(200, 220, 200, 16), (540, 340, 200, 16), (880, 220, 200, 16)],
                 sweep_cooldown=3.0, reap_cooldown=9.0, rain_cooldown=5.0, clones_cooldown=5.0,
                 p1_near=dict(slash=3, sweep=2, leap=1, spear=1), p1_far=dict(leap=3, spear=3),
                 p2=dict(spear=3, reap=2, rain=2, clones=2),
                 p3_near=dict(slash=3, sweep=2, leap=1, spear=1, reap=1, rain=1, clones=1),
                 p3_far=dict(leap=2, spear=2, rain=2, clones=2, reap=1),
                 feint_chance=0.35, feint_cycle=4, feint_recover=0.6, feint_next=('slash', 'spear'),
                 phase_lines=['……숨이 모자라는가. 나도 그랬다.', '이 숨만은… 내어줄 수 없다!'],
                 # 왕의 3연베기 (흰): 검을 비스듬히 telegraph → 각 타 next_telegraph 번쩍임. 패링해도 연타는 이어진다
                 slash=dict(count=3, telegraph=0.5, next_telegraph=0.3, windup=0.1, active=0.12,
                            recover=0.1, last_recover=0.8, hitbox=(100, 70), step=20),
                 # 도약 찌르기 (흰): 검을 뒤로 당김 telegraph → 플레이어 자리로 leap_time초 포물선 도약(착지까지 active,
                 #   active는 상한) → 착지 후 recover. 가로 max_dx px까지
                 leap=dict(telegraph=0.6, windup=0.15, active=1.5, recover=0.8, hitbox=(80, 90),
                           leap_time=0.6, max_dx=700),
                 # 룬 창 투척 (흰, 반사): 창이 손에 생김 telegraph → 플레이어 몸 중심으로 직선. P2는 count[1]연속
                 spear=dict(telegraph=0.6, next_telegraph=0.35, windup=0.15, active=0.05, recover=0.25,
                            last_recover=0.8, speed=650, count=[1, 3, 1]),
                 # 낮은 휩쓸기 (빨강, 2칸): 검을 바닥에 끌며 '!' telegraph → 발 높이 넓은 검기. 점프로 피한다
                 sweep=dict(telegraph=0.6, windup=0.15, active=0.2, recover=0.8, hitbox=(440, 44)),
                 # 숨 거두기 (빨강, 피해 없음): 크게 들이켬 telegraph → active초 동안 왕 앞쪽에 있으면
                 #   숨 소모 × drain_mult(7.2 결과에 한 번) + 왕 쪽으로 pull_speed px/s. 왕 몸 뒤쪽은 안전 → recover(지침)
                 reap=dict(telegraph=0.8, windup=0.0, active=3.0, recover=1.0, drain_mult=2.0, pull_speed=140,
                           dust=dict(count=2, dist=(180, 420), life=0.5, size=6)),
                 # 룬 화살비 (빨강): 손을 듦 + 빛 기둥 표시 telegraph(+windup) → 기둥마다 화살 하나가 위에서
                 #   count개, 플레이어 x 중심 gap px 간격 (방 안으로 밀어 넣음). 화살은 플레이어 위 height px에서
                 rain=dict(telegraph=0.8, windup=0.15, active=0.05, recover=1.0, count=7, gap=170,
                           speed=900, height=640, column_w=36),
                 # 분신 돌진 (빨강): 그림자 분신 2체가 방 양 끝(플레이어 발 높이)에 나타남 telegraph
                 #   → 서로 반대쪽으로 speed px/s 돌진. 그림자 질풍으로 뚫거나 디딤으로 넘는다
                 clones=dict(telegraph=0.7, windup=0.1, active=0.05, recover=1.0, speed=700, inset=90),
                 # 그림 (도형): 검·왕관·창
                 sword=dict(length=90, thick=8), crown=dict(w=44, h=14, spikes=3),
                 dust=dict(count=10, speed=(80, 260), life=0.4, size=7), land_shake=(7, 0.18))
KING_SPEAR = dict(size=22, length=90, color=(240, 200, 90), reflect_mult=3.0,   # 룬 창 (반사 시 × reflect_mult)
                  image='assets/images/projectile/rune_spear.png')
KING_ARROW = dict(size=20, length=48, color=(250, 215, 110),                   # 룬 화살비 (그림은 오른쪽을 봄)
                  image='assets/images/projectile/rune_arrow.png')
KING_CLONE = dict(w=70, h=120, color=(40, 30, 50), alpha=170,                  # 그림자 분신 (투사체)
                  glow=(120, 70, 170))   # 시트로 그릴 때 더하는 보랏빛 (어두운 방에서도 보이게)
COLOR_KING_SWORD = (220, 210, 170)
COLOR_KING_CROWN = (240, 200, 80)
COLOR_KING_COLUMN = (255, 220, 120)    # 화살비 빛 기둥 (알파는 MAGIC_CIRCLE warn_alpha)
SPRING_W, SPRING_H = 160, 40           # 숨샘 (상호작용 영역 = NPC_TALK_RADIUS)
COLOR_SPRING = (150, 220, 250)
COLOR_SCYTHE = (200, 200, 225)          # 낫 날
COLOR_SCYTHE_HANDLE = (60, 45, 40)      # 낫 자루
# B3 수정 대술사 (T52, ← v2 대마법사). 첫 5줄은 4장 값 그대로, 그다음부터 행동·그림 값. 넉백을 받지 않는다
# 땅에 있을 때는 keep_distance ± distance_tolerance를 유지하며 걷고, 공중 발판(방의 oneway 발판) 위에서는 걷지 않는다
# 패턴 선택: 거리 near_range 이하면 near, 그보다 멀면 far 가중치 (11.2). 유생 소환은 쿨 summon_cooldown, 동시에 최대 summon_max
# 순간이동 (공격 아님, 예고 없음): 패턴 사이에 플레이어가 가로 blink_trigger_dist 안이면 (blink_cooldown마다)
#   플레이어에게서 가로 blink_dist 이상 떨어진 공중 발판 위로 (없으면 가장 먼 발판, 발판이 없는 방이면 blink_dist만큼 뒤로)
#   사라지는 자리·나타나는 자리에 결정 파편 (shards). 2페이즈는 나타나자마자 수정탄 연사
# 2페이즈(체력 phase_hp 아래): 결정 갑옷이 깨짐(color_phase2, 갑옷 조각이 튐) + 연사 volley_count[1]발
BOSS_ARCHSAGE = dict(hp=420, damage=1, phase_hp=[0.5],
                     volley_count=[5, 7], volley_interval=0.3, bolt_speed=450,
                     orb_speed=250, orb_damage=2, orb_reflect_mult=3.0,   # 반사 시 REFLECT_DAMAGE × 3
                     circle_count=3, circle_radius=100, circle_delay=0.8, circle_interval=0.4,
                     blink_trigger_dist=200, blink_dist=400,
                     summon_max=2, summon_cooldown=15.0, ore=350,
                     w=60, h=110, color=(120, 70, 190), color_phase2=(165, 130, 215), speed=110, detect_range=1280,
                     keep_distance=500, distance_tolerance=80, near_range=350,
                     blink_cooldown=3.0, circle_damage=1, summon_offset=120,
                     near=dict(volley=2, orb=1, barrage=3, summon=1),
                     far=dict(volley=3, orb=2, barrage=2, summon=1),
                     # 수정탄 연사 (흰): 지팡이를 앞으로. Active 동안 volley_interval마다 1발씩, 쏠 때마다 플레이어 조준
                     volley=dict(telegraph=0.6, windup=0.2, recover=0.8),
                     # 대형 마력구 (흰, orb_damage): 두 손으로 구체를 키움 → 느린 큰 구체 1발
                     orb=dict(telegraph=0.8, windup=0.35, active=0.05, recover=1.0),
                     # 결정 폭격 (빨강): 지팡이를 땅에 꽂음 → Active 동안 circle_interval마다 플레이어 발밑에 마법진
                     barrage=dict(telegraph=0.6, windup=0.2, recover=0.8),
                     # 유생 소환 (흰 번쩍임, 막을 공격 없음): 지팡이를 들어올림 → 수정 유생 (처치해도 광석 summon_ore)
                     summon=dict(telegraph=0.8, windup=0.3, active=0.05, recover=0.6), summon_ore=0,
                     # 그림 (도형): 1페이즈 결정 갑옷 조각, 순간이동·페이즈 전환 파편
                     armor_plates=3, armor_size=16,
                     shards=dict(count=14, speed=(120, 360), life=0.45, size=7),
                     armor_break=dict(count=26, speed=(150, 450), life=0.7, size=9))
COLOR_ARCHSAGE_ARMOR = (190, 160, 245)   # 1페이즈 결정 갑옷 · 순간이동 파편
# B4 신전 골렘 거상 (T54). 첫 줄~넷째 줄은 4장 값 그대로, 다음 줄부터 행동·그림 값. 넉백·경직 없음
# 피해 부위는 머리 핵·주먹(2페이즈부터 가슴 핵)뿐. 몸통·다리는 회색 스파크 (피해 0, 자세 0)
# 몸(w × h)은 발 위 몸통+다리. 머리는 몸통 위 head 크기. 주먹은 평소 몸 양옆 아래에 내려 둔다
# 패턴 선택: base 가중치, 플레이어가 머리 높이(발이 바닥 + head_height_y 이상)면 beam = head_weight (11.4 선택 규칙)
#   충격파 쿨 wave_cooldown, 잔해 쿨 debris_cooldown, 양주먹 연타는 2페이즈부터
BOSS_COLOSSUS = dict(hp=480, damage=1, heavy_damage=2, phase_hp=[0.5],  # 패턴별 피해는 11.4 표
                     fist_stuck=1.2, fist_stuck_parried=1.6,
                     shockwave_lines=[2, 3], shockwave_gap=0.5, shockwave_speed=500,
                     beam_charge=0.9, debris_count=5, ore=400,
                     w=220, h=380, color=(95, 120, 115), color_phase2=(120, 115, 100), speed=60, detect_range=2560,
                     near_range=0, keep_range=380,   # 플레이어와 가로 거리가 keep_range보다 멀면 천천히 다가간다
                     head=(110, 90), fist_size=(90, 80), fist_rest_y=20,   # 주먹 평소 높이 (발 위)
                     fist_reach=700,                 # 주먹 내려찍기가 닿는 가로 거리 (몸 중심에서)
                     head_height_y=150, head_weight=3, wave_cooldown=6.0, debris_cooldown=10.0,
                     base=dict(fist=3, wave=2, beam=1, debris=1, combo=0),
                     phase2_base=dict(fist=2, wave=2, beam=1, debris=1, combo=2),
                     # 주먹 내려찍기 (흰): 팔을 들고 주먹에 빛 → Windup 끝에 정한 자리(플레이어 x, fist_reach 안)로 내려찍음
                     #   → 주먹이 recover(= fist_stuck, 패링하면 fist_stuck_parried)초 박힘. 박힌 동안 팔이 발판 2단
                     fist=dict(telegraph=0.7, windup=0.15, active=0.12, hitbox=(110, 90)),
                     arm=dict(fore_h=110, upper_h=210, thick=20, gap=10),   # 팔 발판 2단 윗면 높이 (발 위), 두께, 몸과 틈
                     # 양주먹 연타 (흰, 2페이즈): 두 팔을 차례로 (두 번째 예고 combo_gap), 마지막 박힘 combo_recover
                     combo_gap=0.5, combo_stuck=0.5, combo_recover=1.4,
                     # 충격파 (빨강): 양팔을 들고 바닥 떨림 → 양쪽으로 shockwave_lines줄 (shockwave_gap 간격)
                     wave=dict(telegraph=0.8, windup=0.2, recover=0.8), wave_w=48, wave_h=70,
                     # 룬 광선 (빨강, 2칸): 눈 충전 + 그 높이에 가는 선 beam_charge → 바라보는 쪽 벽까지 수평 광선
                     #   높이는 서 있는 높이(low)·점프 높이(high)를 번갈아 (발 위 아랫면, 두께)
                     beam=dict(windup=0.1, active=0.3, recover=1.0, low=(8, 44), high=(150, 44), line_h=4),
                     # 잔해 낙하 (빨강): 천장을 침 → 그림자 → 잔해 debris_count개 (하나는 플레이어 발밑). 보스 정지 recover
                     debris=dict(telegraph=0.6, windup=0.1, active=0.1, recover=1.0, margin=100),
                     dust=dict(count=14, speed=(80, 300), life=0.45, size=8), shake=(7, 0.18),
                     plate_fall=dict(count=24, speed=(120, 400), life=0.7, size=10),   # 2페이즈 가슴판이 떨어짐
                     chest=(70, 60), chest_y=0.62,   # 가슴 핵 크기, 높이 (몸 비율)
                     groggy_head_drop=170)           # 그로기: 무릎을 꿇어 머리 핵이 이만큼 내려온다
COLOR_COLOSSUS_CORE = (120, 220, 210)    # 머리·가슴 핵 (룬 빛)
COLOR_CORE_CARD = dict(temple_core=(120, 220, 210), nest_core=(150, 120, 230))   # 봉인 핵 카드 문양 색 (rune_get_mode)
COLOR_COLOSSUS_FIST = (110, 130, 125)
COLOR_COLOSSUS_PLATE = (80, 100, 95)     # 1페이즈 가슴판
# 대술사 수정탄은 반사해도 1배, 대형 마력구는 반사하면 orb_reflect_mult배 (「거울 결정」 배율과 곱해진다)
BOSS_BOLT = dict(size=20, length=0, color=(200, 150, 255), round=True)
MAGE_ORB = dict(size=56, length=0, color=(170, 100, 255), round=True,
                reflect_mult=BOSS_ARCHSAGE['orb_reflect_mult'])
COLOR_BOSS_STAFF_ORB = (220, 180, 255)
TELEPORT_PUFF = dict(count=10, speed=(100, 300), life=0.3, size=6)  # 색은 보스 몸 색

# 세이브 (T36, 13.6)
SAVE_PATH = 'save.json'
SAVE_DEBUG_PATH = 'save_debug.json'   # F3·F7을 쓴 뒤의 저장
SAVE_VERSION = 5

# 진행
DEATH_DELAY = 1.5          # s, 사망 연출 뒤 암전 → 마지막으로 앉은 안전지대에서 부활 (13.2)

# 광석 · 사망 (T38, 13.2)
ORE_PICKUP_RADIUS = 40
ORE_MAGNET_RADIUS = 200    # 각인 '광석 자석'
DEATH_ORE_LOSS = 1.0       # 임시. 사망 시 소지(미보관) 광석 손실 비율
# 바닥 광석 조각: 처치·채굴 시 1~max_value짜리 조각으로 위로 튄다 (10.1). delay 동안은 흡수되지 않아 튀는 게 보인다
# 흡수 범위 안에 들어오면 absorb_speed로 몸에 빨려 들어간다. 바닥에서는 friction(px/s^2)으로 미끄러짐이 멈춘다
ORE_PIECE = dict(max_value=5, speed=(300, 520), spread=0.6, delay=0.35, absorb_speed=900,
                 friction=1500, size=6, size_per_value=1.5)
ORE_COLLECT_SPARK = dict(count=3, speed=(60, 140), life=0.25, size=4)   # 조각이 몸에 닿을 때. 색은 COLOR_ORE
# HUD 광석 줄 (14.1 '보관 840 (+소지 120)'). 보관 연출: 소지 숫자가 보관 쪽으로 미끄러지며 보관 숫자가 올라간다
ORE_HUD_GAP = 6            # px, 숨 게이지와 광석 줄 사이
ORE_BANK_TIME = 0.6        # s, 보관 연출 길이
ORE_BANK_SLIDE = 120       # px, 소지 숫자가 왼쪽으로 미끄러지는 거리
COLOR_ORE_CARRIED = (255, 230, 170)
HUD_FONT_NARROW = 0.55    # 숫자·영문·공백 글자 폭 ÷ 글자 크기 (글자 폭 어림)

# 카드 (룬지기 강화 목록·상점·각인 화면)
CARD_W, CARD_H = 300, 260  # px
CARD_GAP = 40              # px
CARD_PAD = 20              # px, 카드 안쪽 여백
CARD_BORDER = 4            # px
CARD_STRIPE_H = 16         # px, 카드 위쪽 카테고리 색 띠
CARD_LINE_H = 30           # px, 설명 줄 간격
FONT_SIZE_SMALL = 18
DIM_ALPHA = 170            # 0~255, 강화 선택 중 뒤 화면을 어둡게
COLOR_DIM = (0, 0, 0)
COLOR_CARD = (40, 40, 52)
COLOR_CARD_BORDER = (80, 80, 95)
COLOR_CARD_SELECTED = (255, 220, 120)

# HUD (가장자리에만 배치, 좌표는 화면 가장자리로부터 px)
HUD_MARGIN = 20
HP_ICON = dict(full='assets/images/icon/hp_full.png', empty='assets/images/icon/hp_empty.png')   # 체력 칸 그림 (칸 크기로 늘림)
HP_CELL = 26               # px, 체력 한 칸 (T31: 바 → 칸). 최대 체력만큼 칸 틀을 그린다
HP_CELL_GAP = 8            # px
HP_BAR_BORDER = 3          # px, HUD 틀 두께 (체력 칸·보스 바·아이콘 공통)
COLOR_HUD_FRAME = (20, 20, 25)
COLOR_HP_BACK = (70, 30, 30)
COLOR_HP_FILL = (220, 60, 60)
COLOR_HP_LOW = (255, 150, 60)   # 체력 1칸일 때
DASH_ICON_RADIUS = 22      # px, 대시 쿨타임 원형 반지름
DASH_ICON_DOTS = 24        # 원을 이루는 점 개수
DASH_ICON_DOT = 6          # px, 점 한 변
COLOR_DASH_READY = (180, 220, 255)
COLOR_DASH_COOL = (70, 80, 100)
COLOR_DASH_FILL = (120, 160, 220)
COLOR_SHADOW_READY = (150, 120, 230)   # 그림자 질풍이 준비되면 대시 아이콘 가운데 색

# 보스 HUD (하단 중앙, 14.1): 이름(작게) + 자세 게이지. BOSS_HP_BAR이면 그 위에 체력 바
BOSS_BAR_W, BOSS_BAR_H = 640, 18
BOSS_POSTURE_H = 10        # px
BOSS_POSTURE_GAP = 6       # px, 체력 바와 자세 게이지 사이
BOSS_NAME_GAP = 16         # px, 게이지(또는 체력 바) 위 이름 글자 중심까지
COLOR_BOSS_HP = (200, 50, 50)
COLOR_POSTURE_BACK = (50, 50, 60)
COLOR_POSTURE_FILL = (255, 220, 120)
# 보스 이름·칭호 (11.4). 키 = 방 JSON boss · bosses_met · bosses_defeated 값
BOSS_NAME = dict(borer='바위껍질 굴착충', moss_warden='이끼 수문장', archsage='수정 대술사',
                 colossus='신전 골렘 거상', scythe='쌍낫 군주', king='타락한 왕 에르딘',
                 first_miner='먼저 떨어진 광부')
BOSS_TITLE = dict(borer='공기를 쫓은 것', moss_warden='수문을 버티는 석상', archsage='결정이 된 학자',
                  colossus='가라앉은 수호상', scythe='어둠 속의 사냥꾼', king='마지막 숨을 삼킨 자',
                  first_miner='백 년 전의 추락자')
BOSS_NAME_EN = dict(borer='Rockshell Borer', moss_warden='Moss Warden', archsage='Crystal Archsage',
                    colossus='Temple Colossus', scythe='Scythe Sovereign', king='Fallen King Erdin',
                    first_miner='The First Miner')
# 타이틀 카드 (첫 만남): 화면 아래쪽 1/3에 이름(큰 글자) + 칭호. fade = 나타나고 사라지는 시간
BOSS_CARD = dict(y=230, title_gap=56, fade=0.4, name_size=48, title_size=24, line_w=420, line_h=3,
                 color_name=(240, 235, 220), color_title=(190, 180, 160), color_line=(150, 130, 100))

# 알림 문구 (HUD 하단 중앙. '저장했습니다' 등)
HUD_MESSAGE_TIME = 1.5     # s
HUD_MESSAGE_Y = 120        # px, 화면 아래에서

# 타이틀 · 일시정지 메뉴 (T36, 13.7)
MENU_ROW_H = 44            # px
MENU_TOP_Y = 330           # px, 첫 항목의 화면 y
COLOR_MENU_SELECTED = (255, 220, 120)
CONTROLS_TEXT = [          # 조작법 화면 (config.KEYS와 맞춘다)
    '←  →   이동', 'Z   점프 (누르는 만큼 높이)', 'X   곡괭이 (↑·↓와 함께 위·아래 공격)',
    'C   대시', 'S   패링', 'A   룬 기술 / 길게: 숨 고르기', 'D   돌파',
    '↑   앉기 · 말 걸기', 'Tab   지도      I   인벤토리', 'Esc   일시정지',
]

# 대화 · 석판 · 상점 (T39, 2.5, 13.3). 흰색·빨간색은 쓰지 않는다. NPC·석판 (x, y)는 아래쪽 중심
DIALOG_CHARS_PER_SEC = 40
DIALOG_DIR = 'data/dialog'  # <대화 id>.json (NPC id·석판 id와 같은 이름), 상점 상품 이름은 items.json (ITEMS_PATH)
NPC_TALK_RADIUS = 80       # px, NPC·석판 중심과 플레이어 중심의 가로 거리가 이 안이면 ↑로 말 걸기
NPC_W, NPC_H = 40, 72      # px
COLOR_NPC = dict(borum=(150, 120, 80), borum_mine=(150, 120, 80), har=(105, 100, 95), oram=(90, 120, 160))   # NPC id별 몸 색. 없으면 COLOR_NPC_DEFAULT
COLOR_CARVER_STONE = (115, 115, 120)      # 룬지기 오람의 돌이 된 아래 절반
COLOR_NPC_DEFAULT = (120, 120, 100)
COLOR_NPC_LAMP = (255, 220, 120)         # 헬멧 랜턴 (플레이어와 같은 광부 표시)
NPC_LAMP = 8               # px
TABLET_W, TABLET_H = 56, 80
COLOR_TABLET = (100, 100, 110)
COLOR_TABLET_RUNE = (140, 180, 220)
COLOR_TALK_PROMPT = (255, 220, 120)
TALK_PROMPT_SIZE = 14      # px, 머리 위 ↑ 표시
TALK_PROMPT_GAP = 16       # px
DIALOG_BOX = dict(w=1000, h=170, bottom=30, pad=24, line_h=36, border=4)   # 화면 하단 대화 상자
COLOR_DIALOG_BOX = (25, 25, 35)
COLOR_DIALOG_BORDER = (90, 90, 110)
COLOR_DIALOG_NAME = (255, 220, 120)
DIALOG_NEXT_BLINK = 0.5    # s, 페이지 끝 ▼ 깜빡임 주기
SHOP_VISIBLE = 3           # 상점 상품 카드를 한 번에 보이는 수 (←→로 넘김). 카드 모양은 CARD_*
SHOP_CARD_H = 200          # px
SHOP_TOP_Y = 560           # px, 카드 윗변의 화면 y
SHOP = dict(               # 보름 상점: (가격, 판매 조건). 조건 'region_<구역>' = 그 구역 방문, 'miners_<n>' = 실종 광부 n명 구출
    compass=(120, None), ore_magnet=(150, None), deep_lung=(400, 'region_moss'),
    long_handle=(450, 'miners_2'), rare_ore_a=(600, None), rare_ore_b=(1200, 'miners_6'),
)
SHOP_RARE_ORE = 1          # 각인이 아닌 상품(rare_ore_*) 하나에 든 희귀 광석 수
# 실종 광부 (T61, 2.5·13.3): 구출 n명이 되면 보름에게 말을 걸 때 받는다. ('ore', 보관 광석) / ('engraving', id) / ('rare_ore', 개수)
MINER_REWARDS = {2: ('ore', 300), 4: ('engraving', 'stone_skin'), 6: ('rare_ore', 1), 8: ('rare_ore', 2)}
MINER_REWARD_DIALOG = 'borum_reward'   # 받을 보상이 있을 때 보름의 대사 (상점 목록은 그대로 이어짐)
MINER_DIALOG = 'miner'                 # 실종 광부에게 말을 걸면 이 대사 뒤 구출 (보름 캠프로 이동)
MINER_CAMP = dict(room='R1_04', x=700, gap=32, y=64)   # 구출한 광부가 서 있는 곳 (보름 캠프, 말은 걸지 않음)
COLOR_MINER = (130, 110, 85)           # 실종 광부 몸 (헬멧 랜턴은 꺼진 색)
COLOR_MINER_LAMP = (110, 95, 70)
# 방에 놓인 아이템 (T61, 12.5 objects "item"): 몸에 닿으면 줍는다. (x, y) = 아래쪽 중심, 떠 있는 높이는 ITEM_HOVER
ITEM_W, ITEM_H = 28, 28    # px
ITEM_HOVER = 12            # px, 바닥에서 띄우는 높이
ITEM_BOB = (6, 1.6)        # 위아래 흔들림 (진폭 px, 주기 s)
ITEM_GLOW = 10             # px, 뒤쪽 빛 테두리
COLOR_ITEM = dict(rare_ore=(170, 120, 220), engraving=(120, 200, 230), map_stone=(170, 150, 110))
ITEM_IMAGE = dict(rare_ore='assets/images/item/rare_ore.png', engraving='assets/images/item/engraving.png',   # 1배, 몸 가운데
                  map_stone='assets/images/item/map_stone.png')
ORE_PIECE_IMAGE = 'assets/images/item/ore.png'   # 광석 조각 (조각 크기에 맞춰 늘림)
COLOR_ITEM_GLOW = (255, 220, 120)
ITEM_GET_SPARK = dict(count=10, speed=(80, 220), life=0.4, size=5)   # 주울 때. 색은 COLOR_ITEM
# 대장간 하르 (T62, 13.3). (보관 광석, 희귀 광석). 인덱스 0 = Lv1→2. 목록은 상점과 같은 카드 화면 (data/dialog/har.json의 forge)
FORGE_PICKAXE_COST = [(250, 1), (800, 1), (2000, 1), (4000, 1)]  # 임시. Lv2~5. 피해 PICKAXE_DAMAGE, 각인 홈 PICKAXE_ENGRAVE_SLOTS
FORGE_PICKAXE_UNLOCK_FLAG = 'whetstone'  # B3 처치 보상 '수정 숫돌'. 없으면 곡괭이 강화 목록 숨김
FORGE_WHETSTONE_TALKED_FLAG = 'har_whetstone'   # 숫돌을 가져와 하르의 첫 대사(har_whetstone.json)를 들었다 (T64)
BOSS_ITEM_FLAG = dict(archsage=FORGE_PICKAXE_UNLOCK_FLAG)   # 처치 보상 아이템 플래그 → 룬 카드 뒤에 그 아이템 카드 (rune_get_mode, 11.4 B3)
FORGE_ARMOR_COST = [(300, 1), (900, 1), (1800, 2), (3000, 2)]    # 임시. 체력 6~9칸 (Lv n = HP_START + n - 1칸)

# 지도 (T40, 13.4). Tab을 누르고 있는 동안. 지금 있는 구역만 그린다. 방 1화면 = MAP_CELL_W × MAP_CELL_H px
MAP_CELL_W, MAP_CELL_H = 96, 54
MAP_ROOM_BORDER = 3        # px, 방 테두리
MAP_EXIT_GAP_MIN = 10      # px, 출구 틈 최소 길이 (출구 길이를 줄인 값이 이보다 짧으면)
MAP_SCROLL_SPEED = 600     # px/s, ←→↑↓ 스크롤
MAP_DIM_ALPHA = 245       # 0~255, 지도 뒤 화면을 어둡게
MAP_FILL_DIM = 0.35        # 방문한 방 안쪽 칠 = 구역 색 × 이 값
MAP_SAFE_RADIUS = 9        # px, 안전지대 (큰 원)
MAP_VENT_RADIUS = 4        # px, 숨구멍 (작은 원)
MAP_DOT_GAP = 10           # px, 숨 소모가 큰 곳의 점 무늬 간격
MAP_DOT = 2                # px
MAP_HATCH_GAP = 10         # px, 숨 게이트 방 빗금 간격
MAP_ICON = 12              # px, 보름 캠프·대장간·새김터 사각 아이콘 한 변
MAP_PLAYER_RADIUS = 6      # px, 현재 위치 (각인 '광부의 나침반' 장착 시)
MAP_PLAYER_BLINK = 0.4     # s
MAP_TOP_PAD = 50           # px, 화면 위 구역 이름 줄
MAP_DISC_STEP = 2          # px, 지도 원을 쌓는 가로 띠 두께
MAP_NPC_ICON = dict(borum='camp', har='forge')   # NPC id → 지도 아이콘 (13.4)
COLOR_MAP_BG = (10, 10, 16)
COLOR_MAP_UNVISITED = (110, 110, 120)  # 지도석으로만 아는 방 (회색 윤곽)
COLOR_MAP_SAFE = (70, 150, 90)         # 안전지대 = COLOR_SAFE_ZONE
COLOR_MAP_VENT = (120, 200, 240)       # 숨구멍 = COLOR_AIR_VENT
COLOR_MAP_HATCH = (150, 150, 190)      # 숨 게이트 빗금·요구 레벨 숫자
COLOR_MAP_ICON = dict(camp=(220, 170, 90), forge=(200, 120, 70), carver=(140, 180, 220),
                      boss=(200, 70, 160), boss_done=(110, 80, 100), shortcut=(130, 220, 120))
COLOR_MAP_PLAYER = (255, 220, 120)

# ===== 엔딩 · 크레딧 · 통계 (T60, 2.4) =====
# B6 처치 후 숨샘에서 ↑ → 대사(data/dialog/spring.json) 끝에 선택지 봉인/개방 (dialog_mode choices)
# 봉인: 숨이 샘으로 돌아가는 연출 → 암전 → result_mode. 개방: 바람·흔들림 연출 → 탈출 방에서 제한 시간 안에 수직 상승
#   탈출 방은 광산 구역(공기 있음 = 숨 게이지 없음, 사망 없음). 시간이 다 되면 방 처음부터 (피해 없음, 도입부 붕괴와 같음)
# 엔딩 글·크레딧 글은 data/dialog/ending_*.json, credits.json
ESCAPE_ROOM = 'R0_05'
ENDING = dict(
    release_time=2.5,          # s, 선택 직후 연출 (숨이 샘으로 돌아감 / 숨샘이 깨어남)
    release_shake=(6, 2.5),    # 개방 연출 흔들림 (세기 px, 시간 s)
    release_burst=dict(count=6, speed=(80, 260), life=0.6, size=8),   # 숨샘에서 솟는 공기 조각 (매 burst_every 초)
    burst_every=0.25,
    fade=1.5,                  # s, 엔딩 화면으로 넘어가는 암전
    escape_time=60.0,          # s, 탈출 제한 시간 (2.4)
    escape_warn=10.0,          # s, 남은 시간이 이 아래면 타이머 빨강
    escape_shake=(4, 0.5),     # 탈출 중 흔들림, 매 shake_every 초
    shake_every=1.5,
    rubble=dict(rate=10, spread=1200, speed=(400, 600), life=2.0, w=(6, 16)),   # 탈출 방 위에서 떨어지는 흙덩이 (연출만)
    timer_y=60,                # px, 화면 위에서 탈출 타이머 글자 중심까지
)
RESULT = dict(
    line_h=40,                 # px, 엔딩 글·통계 줄 간격
    story_y=420,               # px, 엔딩 글 첫 줄 높이 (화면 아래 기준)
    credits_speed=60,          # px/s, 크레딧이 올라가는 속도 (키를 누르고 있으면 × credits_fast)
    credits_fast=4,
    credits_gap=40,            # px, 크레딧 줄 간격
    stats_x=420,               # px, 통계 글 왼쪽
    stats_y=520,               # px, 통계 첫 줄 높이
    figure_w=24, figure_h=48, figure_gap=36,   # 엔딩 그림의 광부 도형 (14.5)
    ground_y=120,              # px, 엔딩 그림의 땅 높이
)
# 수집률 (%) 분모: 12.7 '총' 표. 희귀 광석은 방(광맥벽 포함)·상점 몫만 센다 (정예·실종 광부 보상은 다른 수집·처치의 결과)
COLLECTION_TOTALS = dict(
    full=dict(rare_ore=18, engraving=21, miner=8, map_stone=6, tablet=15),
    target=dict(rare_ore=18, engraving=20, miner=8, map_stone=5, tablet=13),
    minimum=dict(rare_ore=9, engraving=11, miner=3, map_stone=2, tablet=6),
)
TABLET_READ_PREFIX = 'tablet:'    # 읽은 석판을 world_state.collected에 '<접두어><석판 id>'로 남긴다 (수집률)
COLOR_ENDING_SKY = dict(seal=(20, 24, 40), open=(120, 170, 220))     # 엔딩 그림 하늘 (봉인 = 밤, 개방 = 낮)
COLOR_ENDING_GROUND = (70, 60, 45)
COLOR_ENDING_PLAYER = (230, 200, 120)
COLOR_ENDING_MINER = (150, 120, 80)
COLOR_ENDING_TITLE = (255, 220, 120)
COLOR_ESCAPE_TIMER = (255, 255, 255)
COLOR_ESCAPE_WARN = (239, 68, 68)

# 사운드 (assets/sounds/, 없거나 오디오 장치가 없으면 소리 없이 진행)
# 효과음 파일은 tools/gen_sounds.py로 합성. 볼륨은 0~128
SOUND_DIR = 'assets/sounds'
SOUND_VOLUME = dict(
    parry=110, parry_miss=60, swing=45, hit=100, enemy_hurt=60, kill=80,
    telegraph_white=55, telegraph_red=70, groggy=110, phase2=110,
    dash=55, jump=35, shoot=55, door=70, death=100, cursor=50, select=60, chest=80, ore=40, bank=80)
SOUND_MIN_INTERVAL = 0.03  # s, 같은 소리가 한 프레임에 겹쳐 커지는 것 방지
# 배경음 (파일을 넣으면 재생, 없으면 생략). ogg/mp3/wav
MUSIC_FILES = dict(battle='bgm_battle.ogg', boss='bgm_boss.ogg')
MUSIC_VOLUME = 48
