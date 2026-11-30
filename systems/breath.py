# 숨 게이지 (7.2, 7.3, 13.5): 소모·회복·질식·게이트 기절(레벨 확인)·디버그 구간 측정
# 숨의 단위는 '초' (배율 1.0에서 1초에 1씩 준다)
# play_mode가 월드가 움직이는 프레임에만 update()를 부른다. 메뉴·일시정지·히트스톱·방 전환 페이드 중에는
# 부르지 않으므로 그동안 숨이 멈춘다 (7.2 소모가 멈추는 경우)

import json
import os

import config
from objects import effect
from systems import engravings, runes, world

value = 0.0
infinite = False          # F5 숨 무한
has_gauge = True          # 지금 방에 숨 게이지가 있는가 (공기 배율 None = 광산, 14.1 HUD 숨김)
mult = 0.0                # 지금 소모 배율 (HUD·디버그). 안전지대 안이면 0
air = None                # 지금 배율을 정한 공기 이름 (HUD 표시용)
in_safe = False           # 몸이 안전지대 영역 안인가
grace = 0.0               # 안전지대를 나선 뒤 남은 소모 유예
gate = None               # 몸 중심이 들어 있는 숨 게이트 (objects.breath_zone.BreathGate)
locked_rate = None        # 요구 레벨 미달 게이트에서 초당 줄어드는 양 (들어온 순간의 숨 ÷ LOCKED_TIME)
suffocating = False
suffocate_timer = 0.0
last_safe_zone = None     # 마지막으로 들어간 안전지대 전역 id (7.3 기절 복귀 지점). 저장 안 함, 로드 시 rest_seat
blackout = None           # None | 'fade'(어두워지는 중) | 'warp'(복귀 방 전환 중)
blackout_timer = 0.0
flash_timer = 0.0         # 패링 숨을 얻었을 때 게이지 반짝
# 디버그 구간 측정 (13.5): 마지막 숨 회복 지점(안전지대·숨구멍)을 떠난 뒤 경과 시간·쓴 숨
segment = None            # 진행 중인 구간 dict(start, time, used, gate). 안전지대 안이면 None
finished = None           # 마지막으로 끝난 구간 (F6가 기록하면 None)
clouds = []               # 지금 방의 포자 구름 (objects/spore_cloud.py가 넣고 뺀다). 방에 들어올 때 비운다
# 숨구멍 쿨다운 (docs/숨예산.md 4장): play_mode가 갱신될 때만 흐르는 시계. 다른 mode가 위에 있으면 멈추고
# 다른 방에 가 있거나 방 전환 페이드 중에는 흐른다. 표는 저장하지 않는다 (불러오면 모든 숨구멍 준비)
play_clock = 0.0
vent_ready_at = {}        # 숨구멍 전역 id(방id:숨구멍id) → 다시 쓸 수 있게 되는 play_clock
# 숨 예산 측정 (docs/숨예산.md 8장)
drained_total = 0.0       # 공기 배율로 나간 숨 누계 (숨 고르기·룬 기술 제외). 보스 기록이 차이를 읽는다
no_refill = False         # F8 회복 끄기: 숨구멍·숨주머니·패링·그로기 숨 0, 안전지대도 채우지 않고 소모 계속
explore = None            # F8 '한 숨 탐험' 진행 중: dict(region, rooms, time, used, void)
explore_done = None       # 방금 끝난 탐험 기록 (play_mode가 알림을 띄우고 비운다)
# 시간 효과 배율 (11.4 B6 숨 거두기): 배율 영역이 아니라 7.2 결과에 한 번 곱한다. 효과를 거는 쪽이 매 프레임
# 정하고 update()가 쓰고 나면 1로 돌린다 (효과가 끝나거나 보스가 사라지면 저절로 풀린다)
time_mult = 1.0


def init(state):
    # 새 게임·이어하기: 숨 가득, 기절 복귀 지점은 rest_seat의 안전지대 (13.6)
    global infinite, finished, play_clock, no_refill, explore, explore_done
    infinite = False
    finished = None
    play_clock = 0.0
    no_refill, explore, explore_done = False, None, None
    vent_ready_at.clear()
    refill(state)


def refill(state):
    # 숨 가득, 기절 복귀 지점은 rest_seat의 안전지대. 사망 부활도 이것을 부른다 (13.2). F5 숨 무한은 그대로 둔다
    global value, in_safe, grace, gate, locked_rate, suffocating, suffocate_timer
    global last_safe_zone, blackout, blackout_timer, flash_timer, segment, no_refill, explore
    no_refill, explore = False, None   # 사망 부활이면 F8 한 숨 탐험은 무효
    value = capacity()
    in_safe, grace, gate, locked_rate = False, 0.0, None, None
    suffocating, suffocate_timer = False, 0.0
    last_safe_zone = state.rest_seat
    blackout, blackout_timer, flash_timer = None, 0.0, 0.0
    segment = None


def breath_lv():
    return runes.rune_lv(world.state, 'breath')


def base_capacity():
    # 숨의 룬 레벨의 기본 용량 (7.6 비율 계산은 각인 보정 없이 이것으로)
    return config.BREATH_CAPACITY[breath_lv()]


def capacity():
    # 매번 기본값 × 장착 각인 배율로 계산한다 (8.4 누적 대입 금지)
    cap = base_capacity()
    if engravings.is_set('deep_lung'):
        cap *= config.ENGRAVING['deep_lung']
    return cap


def ratio():
    cap = capacity()
    return value / cap if cap > 0 else 0


def is_low():
    return has_gauge and ratio() < config.BREATH_LOW_RATIO


def heal_cost():
    cost = config.HEAL_BREATH_COST
    if engravings.is_set('thrifty_breath'):
        cost *= config.ENGRAVING['thrifty_breath']
    return cost


def heal_time():
    t = config.HEAL_TIME
    if engravings.is_set('steady_breath'):
        t *= config.ENGRAVING['steady_breath']
    return t


def suffocate_interval():
    interval = config.SUFFOCATE_INTERVAL
    if engravings.is_set('first_breath'):
        interval *= config.ENGRAVING['first_breath']
    return interval


def add(amount):
    # 숨구멍·패링 등으로 얻는 숨. 0 이하면 아무것도 안 한다
    global value, flash_timer, suffocating
    if amount <= 0 or no_refill:
        return
    value = min(capacity(), value + amount)
    flash_timer = config.BREATH_FLASH_TIME
    suffocating = False


def spend(amount):
    # 숨 고르기·룬 기술. 모자라면 쓰지 않고 False (7.2)
    global value
    if infinite:
        return True
    if value < amount:
        return False
    use(amount)
    return True


def use(amount):
    # 숨을 줄이고 구간 측정에 더한다
    global value
    value = max(0.0, value - amount)
    if segment is not None:
        segment['used'] += amount
    if explore is not None:
        explore['used'] += amount


# ---------- 배율 · 영역 ----------

def body_center(player):
    return player.x, player.y + config.PLAYER_H / 2


def contains(obj, x, y):
    l, b, r, t = obj.get_bb()
    return l <= x <= r and b <= y <= t


def base_air(room):
    # 7.2 순서 1: 방 air가 있으면 그것, 없으면 구역 기본. None이면 숨 게이지 없음
    if room.air:
        return room.air
    region = config.REGIONS.get(room.region)
    return region['air'] if region else None


def drain_multiplier(room, player):
    # 7.2 순서 2: 몸 중심이 들어 있는 영역(포자 구름 포함) 배율과 기본 배율 중 가장 큰 값 하나 (곱하지 않는다)
    # 반환: (배율, 공기 이름). 순서 3(안전지대)은 update가 (안전지대면 소모 0이라 순서 4와 겹치지 않는다)
    name = base_air(room)
    if name is None:
        return None, None
    m = config.BREATH_DRAIN_MULT[name]
    x, y = body_center(player)
    for zone in room.breath_zone_objects + clouds:
        zone_m = config.BREATH_DRAIN_MULT[zone.air]
        if zone_m > m and contains(zone, x, y):
            m, name = zone_m, zone.air
    # 순서 4: 버팀의 룬 Lv3로 벽에 매달린 동안은 결과 × brace_lv3_drain_mult (T65)
    if player.is_wall_sliding() and player.can('brace_breath'):
        m *= config.RUNE_LV_EFFECT['brace_lv3_drain_mult']
    # 시간 효과 (B6 숨 거두기): 결과 × time_mult
    m *= time_mult
    return m, name


def gate_at(room, player):
    x, y = body_center(player)
    return next((g for g in room.breath_gate_objects if contains(g, x, y)), None)


# ---------- 갱신 ----------

def update(dt, player, room, safe_zone):
    # safe_zone = 몸이 들어 있는 안전지대 (없으면 None, play_mode.check_safe_zones가 찾는다)
    global flash_timer, time_mult
    flash_timer = max(0, flash_timer - dt)
    update_body(dt, player, room, safe_zone)
    time_mult = 1.0


def update_body(dt, player, room, safe_zone):
    global value, has_gauge, mult, air, gate, locked_rate
    if blackout:
        update_blackout(dt, player)
        return
    if player.dead:
        return
    if no_refill:
        safe_zone = None   # F8: 안전지대도 숨을 채우지 않고 소모를 멈추지 않는다 (숨예산 3.2)
    cap = capacity()
    value = min(value, cap)
    m, air = drain_multiplier(room, player)
    has_gauge = m is not None
    if not has_gauge:
        # 광산(R0): 숨 게이지 없음. 숨은 가득인 채로 둔다
        value, mult, gate = cap, 0.0, None
        return
    if safe_zone:
        update_safe(dt, safe_zone, cap)
        return
    leave_safe()
    gate = gate_at(room, player)
    if segment is not None:
        segment['time'] += dt
        if gate and segment['gate'] is None:
            segment['gate'] = gate.gate_id
    mult = m
    if infinite:
        value = cap
        if explore is not None:
            explore['void'] = True
        return
    drain(dt, m)
    if explore is not None:
        track_explore(dt, room, cap)
        if explore is None:
            return   # 숨이 0이 되어 기록하고 다시 채웠다
    if value > 0:
        stop_suffocating()
    elif gate:
        start_blackout(player)   # 게이트 방 안에서 숨 0 = 기절 (질식하지 않는다)
    else:
        suffocate(dt, player)


def drain(dt, m):
    global grace, locked_rate, drained_total
    if gate and runes.rune_lv(world.state, 'breath') < gate.need_lv:
        # 요구 레벨 미달: 들어온 순간의 숨이 BREATH_GATE_LOCKED_TIME에 걸쳐 0이 된다 (7.3)
        if locked_rate is None:
            locked_rate = value / config.BREATH_GATE_LOCKED_TIME
        use(locked_rate * dt)
        return
    locked_rate = None
    if grace > 0:
        grace = max(0, grace - dt)
        return
    amount = min(value, config.BREATH_DRAIN * m * dt)
    drained_total += amount
    use(amount)


def update_safe(dt, zone, cap):
    # 안전지대 안 (7.2 순서 3, 13.1): 소모 0, BREATH_REFILL_RATE로 회복, 기절 복귀 지점 갱신
    global value, in_safe, grace, mult, gate, locked_rate, last_safe_zone, segment, finished
    if not in_safe:
        in_safe = True
        effect.safe_zone_entered()
        if segment is not None:
            finished = dict(segment, to=zone.gid)
            segment = None
    last_safe_zone = zone.gid
    grace = config.BREATH_EXIT_GRACE
    mult, gate, locked_rate = 0.0, None, None
    stop_suffocating()
    value = min(cap, value + config.BREATH_REFILL_RATE * dt)


def leave_safe():
    global in_safe, segment
    if in_safe:
        in_safe = False
        segment = new_segment(last_safe_zone)
    elif segment is None:
        segment = new_segment(world.state.rest_seat)   # 안전지대 밖에서 시작함 (워프 등)


def new_segment(start):
    return dict(start=start, time=0.0, used=0.0, gate=None)


def tick_clock(dt):
    global play_clock
    play_clock += dt


def vent_ready(gid):
    return play_clock >= vent_ready_at.get(gid, 0.0)


def use_vent(gid):
    vent_ready_at[gid] = play_clock + config.AIR_VENT_COOLDOWN


def touch_air_vent(vent):
    # 숨구멍에 닿음 (play_mode가 쿨다운이 끝난 숨구멍만 넘긴다)
    refill_point(config.AIR_VENT_REFILL, vent.gid)


def touch_air_crystal(gid):
    # 결정 숨주머니를 깸 (R3, 7.2). 한 번뿐이지만 숨구멍과 같은 회복 지점
    refill_point(config.CRYSTAL_POCKET_REFILL, gid)


def refill_point(amount, gid):
    # 숨 회복 지점: 숨을 채우고 구간을 끊어 새로 잰다 (13.5)
    global segment, finished
    add(amount)
    stop_suffocating()
    if segment is not None:
        finished = dict(segment, to=gid)
    segment = new_segment(gid)


# ---------- 질식 · 기절 ----------

def stop_suffocating():
    global suffocating
    suffocating = False


def suffocate(dt, player):
    # 숨 0 (게이트 방 밖): suffocate_interval()마다 체력 1칸. 히트스톱·무적 없이 (7.3)
    global suffocating, suffocate_timer
    if not suffocating:
        suffocating = True
        suffocate_timer = 0.0
        world.state.stats['suffocations'] += 1
    suffocate_timer += dt
    interval = suffocate_interval()
    if suffocate_timer >= interval:
        suffocate_timer -= interval
        player.suffocate_hit()
        effect.suffocated()


def start_blackout(player):
    # 게이트 기절 (7.3): 입력 잠금 → 어두워짐 → 마지막 안전지대. 체력·광석 손실 없음
    global blackout, blackout_timer, segment
    blackout = 'fade'
    blackout_timer = config.BREATH_GATE_BLACKOUT_FADE
    segment = None
    player.start_blackout()
    world.state.stats['blackouts'] += 1
    if gate.gate_id == 'choke':
        world.state.hint_fail_count += 1   # 숨막이 갱 (7.5 보름 힌트)
    print(f'[숨] 게이트 {gate.gate_id} 기절 → {last_safe_zone}')


def update_blackout(dt, player):
    global blackout, blackout_timer
    if blackout == 'fade':
        blackout_timer -= dt
        if blackout_timer <= 0:
            blackout = 'warp'
            warp_to_safe_zone()
    elif world.phase is None:
        # 복귀 방에 도착해 밝아지기까지 끝남 (update는 방 전환 페이드 중에는 불리지 않는다)
        blackout = None
        player.end_blackout()


def warp_to_safe_zone():
    # 마지막으로 들어간 안전지대 → rest_seat → 새 게임 첫 방 순으로. 앉지 않은 상태로 영역 바닥에 선다
    for gid in (last_safe_zone, world.state.rest_seat):
        if gid and gid.split(':')[0] in world.room_paths:
            room_id, zone_id = gid.split(':')
            world.warp(room_id, zone=zone_id)
            return
    world.warp(config.START_ROOM)


def blackout_alpha():
    # 화면을 덮는 어둠 (0~255). 복귀 방으로 바뀌는 동안은 world.fade_alpha와 이어지도록 끝까지 검게
    if blackout == 'fade':
        return 255 * (1 - blackout_timer / config.BREATH_GATE_BLACKOUT_FADE)
    if blackout == 'warp' and world.phase == 'out':
        return 255
    return 0


# ---------- 디버그 (F5, F6, F8) ----------

def toggle_infinite():
    global infinite
    infinite = not infinite
    return infinite


def toggle_no_refill(room):
    # F8 회복 끄기 (숨예산 3.2, 8.2). 켜면 숨을 가득 채우고 '한 숨 탐험'을 시작한다. 이후 저장은 save_debug.json
    global no_refill, explore, value
    no_refill = not no_refill
    explore = None
    if no_refill:
        world.state.debug_unlocked = True
        value = capacity()
        explore = dict(region=room.region, rooms=[room.id], time=0.0, used=0.0, void=infinite)
    return no_refill


def track_explore(dt, room, cap):
    # 한 숨 탐험: 다녀간 방을 모으고, 숨이 0이 되면 기록 → 숨을 다시 채우고 F8을 끈다 (질식하지 않는다)
    global value, no_refill, explore, explore_done
    explore['time'] += dt
    if room.id not in explore['rooms']:
        explore['rooms'].append(room.id)
    if value > 0:
        return
    run, explore, no_refill = explore, None, False
    value = cap
    if run['void']:
        explore_done = dict(type='explore', void=True)
        return
    targets = explore_rooms(run['region'])
    rooms = [r for r in run['rooms'] if r in targets]
    screens = sum(targets[r] for r in rooms)
    total = sum(targets.values())
    explore_done = dict(type='explore', region=run['region'], breath_lv=breath_lv(), rooms=rooms,
                        screens=screens, screens_total=total, ratio=round(screens / total, 2) if total else 0,
                        time=round(run['time'], 1), used=round(run['used'], 1))
    append_record(explore_done)


def explore_rooms(region):
    # 탐험 대상 방 (숨예산 2.2): 그 구역에서 보스 아레나·숨 게이트 방을 뺀 것 → {방 id: 화면 수}
    rooms = {}
    for room_id, path in world.room_paths.items():
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        if data.get('region') != region or data.get('boss') or data.get('breath_gates'):
            continue
        w, h = data.get('size', [1, 1])
        rooms[room_id] = w * h
    return rooms


def append_record(line):
    # BREATH_BUDGET_PATH에 JSON 한 줄 (13.5, 숨예산 8.1)
    path = os.path.join(os.path.dirname(__file__), '..', config.BREATH_BUDGET_PATH)
    with open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(line, ensure_ascii=False) + '\n')
    print(f'[숨 기록] {line}')


def current_segment():
    # HUD 구간 타이머에 보일 구간 (진행 중이면 그것, 안전지대 안이면 마지막으로 끝난 구간)
    return segment or finished


def record(room_id):
    # F6: 측정값을 BREATH_BUDGET_PATH에 한 줄 추가 (13.5, 7.6 기록 형식). 반환: 기록한 dict, 없으면 None
    # 끝난 구간이 있으면 그것을, 없으면 진행 중인 구간을 지금 방까지로 기록한다
    global finished
    seg = finished or (dict(segment, to=room_id) if segment else None)
    if seg is None or seg['time'] <= 0:
        return None
    lv = breath_lv()
    line = {'type': 'segment', 'from': seg['start'], 'to': seg['to'], 'gate': seg['gate'], 'breath_lv': lv,
            'time': round(seg['time'], 1), 'used': round(seg['used'], 1),
            'ratio': round(seg['used'] / config.BREATH_CAPACITY[lv], 2)}
    append_record(line)
    finished = None
    return line
