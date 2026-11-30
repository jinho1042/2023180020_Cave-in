import math
import random

from pico2d import *

import config
import game_framework
import game_world
from objects import effect, projectile
from objects.bosses.boss_base import DYING, GROGGY, INTRO, PHASE_TRANSITION, BossBase
from objects.breath_zone import BreathZone
from objects.enemy_base import ACTIVE, CHASE, RECOVER, TELEGRAPH, WINDUP, Attack
from objects.platform import Platform
from objects.sprite import draw_frame, sprite_frame, sprite_image
from systems import camera, sound, terrain

STATS = config.BOSS_KING
FALLEN = 'Fallen'   # P3 바닥 붕괴 뒤 구덩이 방으로 넘어가기를 기다림 (보이지 않고 무적, 완전판)
SLASH_POSE = ('slash', 'feint')   # 검을 비스듬히 드는 자세 (페이크는 3연베기 자세만 하고 멈춘다)
# 시트 (config.ENEMY_SPRITES['king']): 공격마다 시트가 따로 있고 상태마다 한 장씩 보여 준다.
#   예고 자세가 공격마다 달라서 그림만 보고도 무슨 공격인지 알 수 있게 한다 (흰/빨강 번쩍임은 코드가 덧그림)
STATE_FRAME = {TELEGRAPH: 0, WINDUP: 1, ACTIVE: 2, RECOVER: 3}
ATTACK_SHEET = dict(slash='slash', feint='slash', leap='leap', spear='spear', sweep='sweep',
                    reap='inhale', rain='raise_hand', clones='salute')
# P3 바닥 붕괴 → 구덩이 방(pit_room)의 왕이 이어받는 값: dict(hp, meters, meter_void). 그 밖의 방에서 만들면 비운다
carry = None


def play_room():
    from modes import play_mode   # 순환 import 방지 (room → bosses → play_mode → room)
    return play_mode.room


class ShadowClone(projectile.Projectile):
    # 분신 돌진의 그림자 분신 (빨강, 패링 불가): 발 높이에서 수평으로 돌진하는 큰 투사체. 벽에 닿으면 사라진다
    def __init__(self, x, y, direction, damage, platforms, owner):
        spec = config.KING_CLONE
        super().__init__(x, y + spec['h'] / 2, direction, 0, STATS['clones']['speed'], damage, False, platforms,
                         dict(size=spec['h'], length=0, color=spec['color']), owner)
        self.w, self.h = spec['w'], spec['h']

    def get_bb(self):
        # 아래를 1px 띄운다: game_world.overlap은 맞닿음도 겹침으로 쳐서, 발이 바닥 윗면에 닿으면
        # 생기자마자 지형에 부딪혀 사라졌다 (벽에 닿으면 사라지는 것은 그대로)
        return self.x - self.w / 2, self.y - self.h / 2 + 1, self.x + self.w / 2, self.y + self.h / 2

    def draw(self):
        draw_silhouette(self.x, self.y - self.h / 2, config.KING_CLONE['alpha'], self.dir_x)
        if game_world.show_hitbox:
            camera.draw_rect(*self.get_bb(), *config.COLOR_DEBUG_ATTACK)


def draw_silhouette(x, y, alpha, face_dir=1):
    # 그림자 분신 모양 (발 중심 x, y). 왕 walk 시트가 있으면 그 그림을 분신 색으로 칠해 걷는 모습으로
    spec = config.KING_CLONE
    walk = config.ENEMY_SPRITES['king'].get('walk')
    image = sprite_image(walk['path']) if walk else None
    if image is not None:
        frame = sprite_frame(walk['durations'], get_time(), loop=True)
        cell = config.ENEMY_SPRITES['king']['cell']
        SDL_SetTextureColorMod(image.texture, *spec['color'])
        SDL_SetTextureAlphaMod(image.texture, int(alpha))
        draw_frame(image, frame, cell, x, y, face_dir)
        # 어두운 방에서도 보이게 보랏빛을 더해 한 번 더 (패링 불가 공격이라 꼭 보여야 한다)
        SDL_SetTextureBlendMode(image.texture, SDL_BLENDMODE_ADD)
        SDL_SetTextureColorMod(image.texture, *spec['glow'])
        draw_frame(image, frame, cell, x, y, face_dir)
        SDL_SetTextureBlendMode(image.texture, SDL_BLENDMODE_BLEND)
        SDL_SetTextureAlphaMod(image.texture, 255)
        SDL_SetTextureColorMod(image.texture, 255, 255, 255)
        return
    half = spec['w'] / 2
    effect.draw_alpha_rect(x - half, y, x + half, y + spec['h'], spec['color'], alpha)
    crown = STATS['crown']
    effect.draw_alpha_rect(x - crown['w'] / 2, y + spec['h'], x + crown['w'] / 2, y + spec['h'] + crown['h'],
                           spec['color'], alpha)


class FallenKing(BossBase):
    # B6 타락한 왕 에르딘 — 마지막 숨을 삼킨 자 (11.4)
    # P1 지상: 3연베기(흰) · 도약 찌르기(흰) · 룬 창(흰, 반사) · 낮은 휩쓸기(빨강, 2칸)
    # P2(66%) 공중 부유 + 발판 3개: 룬 창 3연속 · 숨 거두기(빨강) · 룬 화살비(빨강) · 분신 돌진(빨강)
    # P3(33%): 완전판은 바닥이 무너져 구덩이 방(R6_B6b)에서 지하수가 차오르는 가운데 전부 + 페이크,
    #   목표판은 같은 방에서 P1·P2 패턴 혼합. 둘 다 속도 × p3_speed_mult
    # 페이즈 전환마다 숨 + phase_breath_refill, 대사 한 줄 (11.4)
    boss_key = 'king'
    sprite_key = 'king'   # config.ENEMY_SPRITES['king'] (docs/프롬프트_픽셀아트.md 4.6)
    PROJECTILE_ATTACKS = ('spear',)

    def __init__(self, x, y, player, platforms):
        global carry
        super().__init__(x, y, STATS, player, platforms)
        self.floor_y = y            # 아레나 바닥 높이 (부유 높이·지하수의 기준)
        self.floating = False       # P2 공중 부유
        self.since_feint = STATS['feint_cycle']
        self.force_white = False
        self.collapse_pending = False
        self.p2_platforms = []
        self.columns = []           # 룬 화살비 빛 기둥 x (예고 때 정한다)
        self.rain_top = 0
        self.clone_y = y            # 분신이 나타날 발 높이
        self.leap_air = 0.0         # 도약한 뒤 공중에 있던 시간
        self.water = None           # P3 차오르는 지하수 (BreathZone 'water')
        room = play_room()
        self.in_pit = room is not None and room.id == STATS['pit_room']
        self.mult = 1.0
        if self.in_pit:
            # 위 방에서 떨어져 내려옴: P3로 시작, 체력·숨 기록을 이어받는다 (F4로 바로 오면 체력 33%)
            c = carry or {}
            self.phase = len(self.phase_hp) + 1
            self.hp = c.get('hp', self.max_hp * self.phase_hp[-1])
            self.meters = c.get('meters', {})
            self.meter_void = c.get('meter_void', False)
            self.setup_p3()
        else:
            self.build_patterns()
        carry = None

    # ---------- 패턴 ----------

    def build_patterns(self):
        # 패턴 이름 → 이어서 쓸 Attack 목록. 예고·동작 시간 ÷ mult (예고는 Attack이 TELEGRAPH_MIN 이상으로 맞춘다)
        # 패턴 끝 반격 틈(마지막 recover)은 페이즈와 상관없이 그대로 (원칙 3)
        mult = self.mult
        dmg, heavy = STATS['damage'], STATS['heavy_damage']

        def timed(name, parryable, spec, telegraph, recover, damage, hitbox, active=None):
            return Attack(name, parryable, telegraph / mult, spec['windup'] / mult,
                          spec['active'] / mult if active is None else active, recover, damage, hitbox)

        sl, lp, sp, sw = STATS['slash'], STATS['leap'], STATS['spear'], STATS['sweep']
        rp, rn, cl = STATS['reap'], STATS['rain'], STATS['clones']
        slash = []
        for i in range(sl['count']):
            last = i == sl['count'] - 1
            telegraph = sl['telegraph'] if i == 0 else sl['next_telegraph']
            recover = sl['last_recover'] if last else sl['recover'] / mult
            slash.append(timed('slash', True, sl, telegraph, recover, dmg, sl['hitbox']))
        spear = []
        count = sp['count'][self.phase - 1]
        for i in range(count):
            last = i == count - 1
            telegraph = sp['telegraph'] if i == 0 else sp['next_telegraph']
            recover = sp['last_recover'] if last else sp['recover'] / mult
            spear.append(timed('spear', True, sp, telegraph, recover, dmg, None))
        self.patterns = dict(
            slash=slash,
            # 도약 찌르기·숨 거두기의 active는 상한·지속 시간이라 나누지 않는다
            leap=[timed('leap', True, lp, lp['telegraph'], lp['recover'], dmg, lp['hitbox'], active=lp['active'])],
            spear=spear,
            sweep=[timed('sweep', False, sw, sw['telegraph'], sw['recover'], heavy, sw['hitbox'])],
            reap=[timed('reap', False, rp, rp['telegraph'], rp['recover'], 0, None, active=rp['active'])],
            rain=[timed('rain', False, rn, rn['telegraph'], rn['recover'], dmg, None)],
            clones=[timed('clones', False, cl, cl['telegraph'], cl['recover'], dmg, None)],
            feint=[Attack('feint', True, sl['telegraph'] / mult, 0, 0, STATS['feint_recover'], dmg, None)])

    def pattern_table(self, near):
        if self.phase == 1:
            table = STATS['p1_near'] if near else STATS['p1_far']
        elif self.phase == 2:
            table = STATS['p2']
        else:
            table = STATS['p3_near'] if near else STATS['p3_far']
        if self.force_white:
            # 페이크 다음은 흰 패턴만 (원칙 14)
            table = {n: max(table.get(n, 0), 1) for n in STATS['feint_next']}
        return table

    def chase(self):
        self.vx = 0
        if self.player.dead:
            return
        self.face_player()
        dist = abs(self.player.x - self.x)
        if self.attack_cooldown <= 0:
            name = self.pick_pattern(self.pattern_table(dist <= STATS['near_range']))
            if name:
                self.start_pattern(name)
                return
        if not self.floating and dist > STATS['near_range'] / 2:
            self.vx = self.face_dir * self.speed

    def can_feint(self):
        # 마지막 페이즈에서만, 패턴 feint_cycle개에 최대 1회, 페이크 바로 다음은 안 됨 (원칙 14)
        return self.phase == 3 and not self.force_white and self.since_feint >= STATS['feint_cycle']

    def start_pattern(self, name):
        if name == 'slash' and self.can_feint() and random.random() < STATS['feint_chance']:
            name = 'feint'
        self.remember_pattern(name, STATS.get(name + '_cooldown', 0))
        if name == 'feint':
            self.since_feint = 0
            self.force_white = True
        else:
            self.since_feint += 1
            self.force_white = False
        self.attack_queue = list(self.patterns[name])
        self.start_next_attack()

    def start_next_attack(self):
        super().start_next_attack()
        name = self.attack.name
        if name == 'rain':
            self.plan_rain()
        elif name == 'clones':
            self.clone_y = self.player.y
            sound.play('telegraph_red')
        elif name == 'reap':
            sound.play('telegraph_red')

    def next_phase(self):
        if self.state == TELEGRAPH and self.attack is not None and self.attack.name == 'feint':
            self.set_state(RECOVER, self.attack.recover)   # 페이크: 예고만 하고 공격 없이 멈춘다
            return
        if self.state == PHASE_TRANSITION and self.collapse_pending:
            self.collapse()
            return
        super().next_phase()
        if self.attack is None or self.state != ACTIVE:
            return
        name = self.attack.name
        if name == 'slash':
            self.step_forward()
        elif name == 'leap':
            self.start_leap()
        elif name == 'spear':
            self.throw_spear()
        elif name == 'rain':
            self.fire_rain()
        elif name == 'clones':
            self.release_clones()

    def count_attack(self, attack):
        # 숨 거두기는 피해가 없지만 빨간 공격 1회로 센다 (docs/숨예산.md 5.3)
        if attack is not None and attack.name == 'reap':
            self.meter()['attacks'] += 1
            return
        super().count_attack(attack)

    # ---------- 3연베기 · 도약 찌르기 · 낮은 휩쓸기 ----------

    def fit_x(self, x, y):
        half_w = self.w / 2
        x = terrain.resolve_x(x, y, self.w, self.h, self.platforms)
        return clamp(half_w, x, game_world.room_w - half_w)

    def step_forward(self):
        self.x = self.fit_x(self.x + self.face_dir * STATS['slash']['step'], self.y)

    def recoil(self):
        # 3연베기·연속 창 도중엔 패링당해도 멈추지 않고 다음 타로 이어간다 (자세만 쌓인다)
        if self.attack_queue:
            return
        super().recoil()

    def start_leap(self):
        # 플레이어 자리(가로 max_dx까지)로 leap_time초에 닿는 포물선
        lp = STATS['leap']
        t = lp['leap_time']
        dx = max(-lp['max_dx'], min(lp['max_dx'], self.player.x - self.x))
        dy = self.player.y - self.y
        self.vx = dx / t
        self.vy = dy / t - config.GRAVITY * t / 2
        self.leap_air = 0.0
        self.on_ground = False
        sound.play('dash')

    def is_attack(self, name, *states):
        return self.attack is not None and self.attack.name == name and self.state in states

    def land(self):
        effect.burst(self.x, self.y, STATS['dust'], config.COLOR_ROCK)
        camera.shake(*STATS['land_shake'])
        sound.play('door')
        self.vx, self.vy = 0, 0
        self.set_state(RECOVER, self.attack.recover)

    # ---------- 룬 창 · 화살비 · 분신 ----------

    def throw_spear(self):
        # 손에서 플레이어 몸 중심으로 직선 (패링·반사 가능)
        x = self.x + self.face_dir * self.w / 2
        y = self.y + self.h * 0.7
        tx, ty = self.player.x, self.player.y + config.PLAYER_H / 2
        length = math.hypot(tx - x, ty - y) or 1
        projectile.fire(x, y, (tx - x) / length, (ty - y) / length, STATS['spear']['speed'], self.attack_damage(),
                        True, self.platforms, config.KING_SPEAR, owner=self)

    def plan_rain(self):
        # 플레이어 x를 가운데로 gap 간격 count개 기둥 (방 안으로 밀어 넣는다). 화살은 플레이어 위 height px에서
        rn = STATS['rain']
        offset = (rn['count'] - 1) / 2
        xs = [self.player.x + (i - offset) * rn['gap'] for i in range(rn['count'])]
        margin = rn['column_w']
        shift = max(0, margin - xs[0]) - max(0, xs[-1] - (game_world.room_w - margin))
        self.columns = [x + shift for x in xs]
        self.rain_top = min(game_world.room_h - margin, self.player.y + rn['height'])
        sound.play('telegraph_red')

    def fire_rain(self):
        for x in self.columns:
            projectile.fire(x, self.rain_top, 0, -1, STATS['rain']['speed'], self.attack_damage(), False,
                            self.platforms, config.KING_ARROW, owner=self)

    def clone_spots(self):
        inset = STATS['clones']['inset']
        return (inset, 1), (game_world.room_w - inset, -1)

    def release_clones(self):
        for x, direction in self.clone_spots():
            c = ShadowClone(x, self.clone_y, direction, self.attack_damage(), self.platforms, self)
            game_world.add_object(c, config.DEPTH_ENEMY)
            game_world.add_collision_pair(projectile.GROUP_PLAYER, None, c)
        sound.play('dash')

    # ---------- 숨 거두기 ----------

    def player_in_front(self):
        return (self.player.x - self.x) * self.face_dir > 0

    def reap(self, dt):
        # 왕 앞쪽에 있으면 숨 소모 × drain_mult + 왕 쪽으로 끌려간다. 몸 뒤쪽은 안전 (11.4)
        if self.player.dead or not self.player_in_front():
            return
        from systems import breath   # 순환 import 방지
        breath.time_mult = max(breath.time_mult, STATS['reap']['drain_mult'])
        p = self.player
        if abs(p.x - self.x) > self.w:
            x = p.x - self.face_dir * STATS['reap']['pull_speed'] * dt
            p.x = terrain.resolve_x(x, p.y, config.PLAYER_W, config.PLAYER_H, p.platforms)

    # ---------- 페이즈 ----------

    def on_phase(self, phase):
        from systems import breath
        from ui import hud
        breath.add(STATS['phase_breath_refill'])   # 왕이 숨을 내뱉는다 (11.4)
        hud.show_message(STATS['phase_lines'][phase - 2])
        if phase == 2:
            # 공중 부유 + 발판 3개 (원칙 9 예외)
            self.floating = True
            self.color = STATS['color_p2']
            self.build_patterns()
            self.p2_platforms = [Platform(*rect, 'oneway') for rect in STATS['p2_platforms']]
            self.platforms.extend(self.p2_platforms)
            game_world.add_objects(self.p2_platforms, config.DEPTH_MAP)
            for p in self.p2_platforms:
                effect.burst(p.x + p.w / 2, p.y + p.h, STATS['dust'], config.COLOR_ROCK)
            return
        room = play_room()
        if config.SCOPE == 'full' and room is not None and room.collapse_platform is not None:
            self.collapse_pending = True   # 포효가 끝나면 바닥이 무너진다
        else:
            self.setup_p3()

    def setup_p3(self):
        # P3: 지상으로 내려와 모든 패턴 + 페이크, 속도 × p3_speed_mult
        self.floating = False
        self.mult = STATS['p3_speed_mult']
        self.speed = STATS['speed'] * self.mult
        self.color = STATS['color_p3']
        self.build_patterns()

    def collapse(self):
        # 바닥 붕괴 (완전판): 발판·바닥이 사라지고 왕과 플레이어가 아래 구덩이 방으로 떨어진다
        # 체력·숨 기록은 carry로 넘기고 이 왕은 보이지 않게 기다린다 (방이 바뀌면 사라진다)
        global carry
        self.collapse_pending = False
        room = play_room()
        for p in self.p2_platforms + [room.collapse_platform]:
            if p in self.platforms:
                self.platforms.remove(p)
            game_world.remove_object(p)
            effect.burst(p.x + p.w / 2, p.y + p.h, STATS['dust'], config.COLOR_ROCK)
        self.p2_platforms = []
        room.collapse_platform = None
        camera.shake(*STATS['land_shake'])
        sound.play('door')
        carry = dict(hp=self.hp, meters=self.meters, meter_void=self.meter_void)
        self.meters = {}
        self.set_state(FALLEN)
        print('[보스] king 바닥 붕괴 → 구덩이')

    # ---------- P3 지하수 ----------

    def update_water(self, dt):
        # 싸우는 동안 바닥에서 rising_speed로 water_max까지 (물 안 = water 배율, 환경 피해 없음)
        if not self.in_pit or not self.fighting():
            return
        room = play_room()
        if self.water is None:
            self.water = BreathZone(0, self.floor_y, game_world.room_w, 0, 'water')
            room.breath_zone_objects.append(self.water)
            game_world.add_object(self.water, config.DEPTH_BG)
        self.water.h = min(STATS['water_max'], self.water.h + STATS['rising_speed'] * dt)
        self.player.water = [(self.water.x, self.water.y, self.water.w, self.water.h)]

    def drain_water(self):
        if self.water is None:
            return
        room = play_room()
        if self.water in room.breath_zone_objects:
            room.breath_zone_objects.remove(self.water)
        game_world.remove_object(self.water)
        self.water = None
        self.player.water = [tuple(w[:4]) for w in room.water]

    # ---------- 상태 진행 · 이동 ----------

    def update(self):
        super().update()
        self.update_water(game_framework.frame_time)

    def update_ai(self):
        if self.state == FALLEN:
            self.vx = 0
            return
        if self.is_attack('leap', ACTIVE):
            if self.state_timer <= 0:
                self.vx = 0
                self.set_state(RECOVER, self.attack.recover)   # 상한까지 착지하지 못함
            return
        if self.is_attack('reap', ACTIVE):
            self.reap(game_framework.frame_time)
        super().update_ai()

    def move(self, dt):
        if self.state == FALLEN:
            return
        if self.is_attack('leap', ACTIVE):
            self.move_x(dt)
            self.vy += config.GRAVITY * dt
            prev_y = self.y
            self.y += self.vy * dt
            self.y, self.vy, self.on_ground = terrain.resolve_y(
                self.x, prev_y, self.y, self.vy, self.w, self.h, self.platforms)
            self.leap_air += dt
            if self.on_ground and self.leap_air > dt:
                self.land()
            return
        if self.floating and self.state != GROGGY:
            self.hover(dt)
            return
        super().move(dt)

    def hover(self, dt):
        # 부유: 중력 없이 바닥 위 hover 높이로, 싸우는 중(Chase)에는 플레이어 위쪽 옆(float_offset)을 따라간다
        tx = self.x
        if self.state == CHASE and not self.player.dead:
            side = 1 if self.x >= self.player.x else -1
            tx = clamp(self.w, self.player.x + side * STATS['float_offset'], game_world.room_w - self.w)
        ty = self.floor_y + STATS['hover']
        step = STATS['float_speed'] * dt
        self.x += max(-step, min(step, tx - self.x))
        self.y += max(-step, min(step, ty - self.y))
        self.vx, self.vy = 0, 0
        self.on_ground = False

    # ---------- 무적 · HUD · 처치 ----------

    def invulnerable(self):
        return self.state == FALLEN or super().invulnerable()

    def deals_contact(self):
        return self.state != FALLEN and super().deals_contact()

    def show_hud(self):
        return self.state != FALLEN and super().show_hud()

    def fighting(self):
        return self.state != FALLEN and super().fighting()

    def add_posture(self, amount):
        if self.state == FALLEN:
            return False
        groggy = super().add_posture(amount)
        if groggy and self.floating:
            self.floating = False   # 그로기: 공중에서 떨어져 쓰러진다 (일어나면 다시 떠오른다)
        return groggy

    def to_fight(self):
        if self.phase == 2:
            self.floating = True
        super().to_fight()

    def die(self):
        # 체력 0: 왕이 무릎을 꿇고 품었던 숨을 토해낸다 → 지하수가 빠지고 아레나 전체 안전지대 (11.4)
        self.floating = False
        super().die()
        self.drain_water()

    # ---------- 판정 ----------

    def get_attack_bb(self):
        if self.state != ACTIVE or self.attack is None or self.attack.hitbox is None:
            return None
        if self.attack.name == 'sweep':
            # 발 높이 넓은 검기
            w, h = self.attack.hitbox
            l = self.x + self.w / 2 if self.face_dir > 0 else self.x - self.w / 2 - w
            return l, self.y, l + w, self.y + h
        if self.attack.name == 'leap':
            # 날아오는 동안 몸 앞쪽 검끝
            w, h = self.attack.hitbox
            l = self.x if self.face_dir > 0 else self.x - w
            cy = self.y + self.h / 2
            return l, cy - h / 2, l + w, cy + h / 2
        return super().get_attack_bb()

    # ---------- 그리기 (도형) ----------

    def draw(self):
        if self.state == FALLEN:
            return
        self.draw_warnings()
        super().draw()

    def draw_warnings(self):
        # 몸이 아닌 곳의 예고 (9.1): 화살비 빛 기둥, 분신 자리, 숨 거두기 범위
        alpha = config.MAGIC_CIRCLE['warn_alpha']
        if self.is_attack('rain', TELEGRAPH, WINDUP):
            half = STATS['rain']['column_w'] / 2
            for x in self.columns:
                effect.draw_alpha_rect(x - half, 0, x + half, self.rain_top, config.COLOR_KING_COLUMN, alpha)
        elif self.is_attack('clones', TELEGRAPH, WINDUP):
            for x, direction in self.clone_spots():
                draw_silhouette(x, self.clone_y, config.KING_CLONE['alpha'] / 2, direction)
        elif self.is_attack('reap', TELEGRAPH, WINDUP, ACTIVE):
            self.draw_reap_dust()
            if self.state == ACTIVE:
                l, r = (self.x, game_world.room_w) if self.face_dir > 0 else (0, self.x)
                effect.draw_alpha_rect(l, 0, r, game_world.room_h, config.COLOR_UNPARRYABLE, alpha / 3)

    def draw_reap_dust(self):
        # 앞쪽에서 입으로 빨려 드는 먼지 (시간에 따라 안쪽으로 움직이는 점)
        d = STATS['reap']['dust']
        mouth_x, mouth_y = self.x + self.face_dir * self.w / 2, self.y + self.h * 0.8
        near, far = d['dist']
        for i in range(8):
            k = (self.state_timer / d['life'] + i / 8) % 1.0
            dist = near + (far - near) * k
            ang = (i - 3.5) * 0.18
            x = mouth_x + self.face_dir * dist * math.cos(ang)
            y = mouth_y + dist * math.sin(ang)
            camera.draw_rect(x - d['size'] / 2, y - d['size'] / 2, x + d['size'] / 2, y + d['size'] / 2,
                             *config.COLOR_ROCK, filled=True)

    def sprite_anim(self):
        # (시트, 프레임). 아직 없는 시트는 idle 첫 장으로 대신한다 (idle도 없으면 도형)
        name, frame = self.king_anim()
        if self.sprite_spec(name) is None:
            if self.sprite_spec('idle') is None:
                return None
            return 'idle', 0
        return name, frame

    def king_anim(self):
        def loop(sheet, t):
            spec = self.sprite_spec(sheet)
            return sheet, sprite_frame(spec['durations'], t, loop=True) if spec else 0

        def once(sheet, total):
            spec = self.sprite_spec(sheet)
            return sheet, sprite_frame(spec['durations'], total - self.state_timer, loop=False) if spec else 0

        if self.state == DYING:
            return once('dead', config.BOSS_DEATH_FALL)
        if self.state == GROGGY:
            return loop('groggy', self.anim_t)
        if self.state == PHASE_TRANSITION:
            return loop('summon', self.anim_t)   # 포효: 두 팔을 양옆으로 벌림 (공격이 아니라서 숨 거두기와 비슷해도 된다)
        attack = self.attack.name if self.attack is not None else None
        if attack and self.state in STATE_FRAME:
            sheet = ATTACK_SHEET[attack]
            if attack == 'reap':
                # 숨 거두기: 들이켜는 동안 inhale 반복, 지친 동안 tired 반복
                return loop('tired' if self.state == RECOVER else 'inhale', self.anim_t)
            if attack == 'leap' and self.state in (ACTIVE, RECOVER):
                # 도약 찌르기: 날아가는 동안 2·3번 반복, 착지 후 4번
                if self.state == RECOVER:
                    return 'leap', 4
                return 'leap', 2 + int(self.anim_t / 0.1) % 2
            if attack in ('rain', 'clones') and self.state == RECOVER:
                pass   # 손을 내리고 평소 자세로
            else:
                return sheet, STATE_FRAME[self.state]
        if self.floating:
            return loop('float', self.anim_t)
        if self.vx and self.state != INTRO:
            return loop('walk', self.walk_t)
        return loop('idle', self.anim_t)

    def draw_sprite_overlay(self):
        super().draw_sprite_overlay()
        # 룬 창 예고: 젖힌 손 위에 생기는 빛의 창 (투사체 그림, 없으면 막대)
        if self.pose(('spear',), TELEGRAPH, WINDUP):
            s = STATS['sword']
            l, b, r, t = self.get_bb()
            front = r if self.face_dir > 0 else l
            angle = math.radians(10) if self.face_dir > 0 else math.pi - math.radians(10)
            image = sprite_image(config.KING_SPEAR['image'])
            if image is None:
                self.draw_line(front - self.face_dir * s['length'] / 2, t + s['thick'], angle, s['length'],
                               config.KING_SPEAR['color'], s['thick'])
                return
            hx, hy = camera.to_screen(self.x - self.face_dir * self.w * 0.2, t + s['thick'])
            image.composite_draw(angle, '', round(hx), round(hy))

    def pose(self, names, *states):
        return self.attack is not None and self.attack.name in names and self.state in states

    def draw_body(self):
        if self.state == GROGGY:
            super().draw_body()
            return
        l, b, r, t = self.get_bb()
        camera.draw_rect(l, b, r, t, *self.body_color(), filled=True)
        self.draw_cracks()
        self.draw_crown(t)
        if self.state == TELEGRAPH and not self.attack.parryable:
            # 패링 불가 '!' (enemy_base와 같은 모양)
            u = self.w / 8
            camera.draw_rect(self.x - u / 2, t + u * 4, self.x + u / 2, t + u * 7, *config.COLOR_UNPARRYABLE, filled=True)
            camera.draw_rect(self.x - u / 2, t + u * 2.5, self.x + u / 2, t + u * 3.5,
                             *config.COLOR_UNPARRYABLE, filled=True)
        self.draw_weapon(l, b, r, t)

    def draw_crown(self, t):
        c = STATS['crown']
        half = c['w'] / 2
        camera.draw_rect(self.x - half, t, self.x + half, t + c['h'] / 2, *config.COLOR_KING_CROWN, filled=True)
        spike = c['w'] / (c['spikes'] * 2 - 1)
        for i in range(c['spikes']):
            x = self.x - half + i * spike * 2
            camera.draw_rect(x, t, x + spike, t + c['h'], *config.COLOR_KING_CROWN, filled=True)

    def draw_line(self, x0, y0, angle, length, color, thick):
        # 각도(rad) 방향으로 작은 사각형을 이어 그린 막대 (검·창)
        half = thick / 2
        steps = max(1, int(length / thick))
        for i in range(steps + 1):
            x = x0 + math.cos(angle) * length * i / steps
            y = y0 + math.sin(angle) * length * i / steps
            camera.draw_rect(x - half, y - half, x + half, y + half, *color, filled=True)

    def draw_weapon(self, l, b, r, t):
        s = STATS['sword']
        f = self.face_dir
        front = r if f > 0 else l
        hand_y = b + self.h * 0.55

        def ang(deg):   # 앞쪽 기준 각도 → 실제 각도 (왼쪽을 보면 좌우 반전)
            rad = math.radians(deg)
            return rad if f > 0 else math.pi - rad

        sword = config.COLOR_KING_SWORD
        if self.pose(SLASH_POSE, TELEGRAPH):
            self.draw_line(front, hand_y, ang(135), s['length'], sword, s['thick'])   # 비스듬히 뒤로 듦
        elif self.pose(('slash',), WINDUP, ACTIVE, RECOVER):
            self.draw_line(front, hand_y, ang(-20), s['length'], sword, s['thick'])
        elif self.pose(('leap',), TELEGRAPH, WINDUP):
            back = l if f > 0 else r
            self.draw_line(back, hand_y, ang(180), s['length'], sword, s['thick'])   # 검을 뒤로 당김
        elif self.pose(('leap',), ACTIVE):
            self.draw_line(front, b + self.h / 2, ang(0), s['length'] * 1.2, sword, s['thick'])
        elif self.pose(('sweep',), TELEGRAPH, WINDUP, ACTIVE):
            self.draw_line(front, b + s['thick'], ang(0), s['length'] * 1.3, sword, s['thick'])   # 바닥에 끈다
        elif self.pose(('spear',), TELEGRAPH, WINDUP):
            self.draw_line(front - f * s['length'] / 2, t + s['thick'], ang(10), s['length'],
                           config.KING_SPEAR['color'], s['thick'])   # 손에 생긴 룬 창
        elif self.pose(('rain',), TELEGRAPH, WINDUP):
            self.draw_line(front, hand_y, ang(80), s['length'], config.COLOR_KING_COLUMN, s['thick'])   # 손을 듦
        else:
            self.draw_line(front, b + s['thick'], ang(80), s['length'], sword, s['thick'])   # 평소: 검을 세워 짚음
