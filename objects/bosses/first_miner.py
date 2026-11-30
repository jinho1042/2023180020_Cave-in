import math

from pico2d import *

import config
import game_framework
import game_world
from objects import effect, projectile
from objects.bosses.boss_base import GROGGY, BossBase
from objects.enemy_base import ACTIVE, CHASE, RECOVER, TELEGRAPH, WINDUP, Attack
from systems import camera, sound, terrain

STATS = config.BOSS_FIRST_MINER


class ThrownPickaxe(projectile.Projectile):
    # 광부가 던진 회전 곡괭이 (11.4): 가는 길 → range px(또는 벽·방 끝)에서 돌아서 광부 쪽으로 → 광부 몸에 닿으면 잡힘
    # 가는 길·오는 길 각각 패링 가능. 반사하면 어느 쪽이든 광부를 향해 날아간다 (projectile 기본 판정으로 맞음)
    def __init__(self, x, y, direction, boss, platforms):
        super().__init__(x, y, direction, 0, STATS['throw_speed'], boss.attack_damage(), True, platforms,
                         config.MINER_PICKAXE, owner=boss)
        self.boss = boss
        self.returning = False
        self.traveled = 0.0
        self.spin = 0.0

    def on_parried(self, player, damage_mult):
        super().on_parried(player, damage_mult)
        dx = self.boss.x - self.x
        dy = self.boss.y + self.boss.h / 2 - self.y
        length = math.hypot(dx, dy) or 1
        self.dir_x, self.dir_y = dx / length, dy / length

    def update(self):
        if not self.alive:
            return
        dt = game_framework.frame_time
        self.spin += config.MINER_PICKAXE['spin'] * dt
        if self.reflected:
            super().update()
            return
        if not self.boss.is_alive():
            self.destroy()
            return
        if self.returning:
            self.fly_back(dt)
        else:
            self.fly_out(dt)

    def fly_out(self, dt):
        step = self.speed * dt
        self.x += self.dir_x * step
        self.traveled += step
        half = self.size / 2
        hit_wall = any(p.kind == 'solid' and game_world.overlap(self.get_bb(), p.get_bb()) for p in self.platforms)
        if self.traveled >= STATS['throw']['range'] or hit_wall or self.x - half < 0 or self.x + half > game_world.room_w:
            self.turn_back()

    def turn_back(self):
        # 오는 길은 새 공격 하나 (흰): 숨 예산 측정에 한 번 더 센다
        self.returning = True
        self.boss.count_return()
        sound.play('swing')

    def fly_back(self, dt):
        # 광부의 지금 몸 높이로 곧장 (지형을 지나간다: 벽에 끼어 돌아오지 못하는 일이 없게)
        tx, ty = self.boss.x, self.boss.y + self.boss.h / 2
        dx, dy = tx - self.x, ty - self.y
        length = math.hypot(dx, dy) or 1
        self.dir_x, self.dir_y = dx / length, dy / length
        step = min(length, self.speed * dt)
        self.x += self.dir_x * step
        self.y += self.dir_y * step
        if game_world.overlap(self.get_bb(), self.boss.get_bb()):
            self.destroy()   # 광부가 받아 든다

    def draw(self):
        # 회전하는 곡괭이: 가운데 자루 + 양 끝 곡괭이 머리
        color = self.color
        r = self.size / 2
        for k in (0, math.pi):
            a = self.spin + k
            hx, hy = self.x + math.cos(a) * r, self.y + math.sin(a) * r
            effect.draw_disc(hx, hy, r / 3, color)
        effect.draw_disc(self.x, self.y, r / 4, config.COLOR_SCYTHE_HANDLE)
        if game_world.show_hitbox:
            camera.draw_rect(*self.get_bb(), *config.COLOR_DEBUG_ATTACK)


class FirstMiner(BossBase):
    # 숨은 보스 먼저 떨어진 광부 — 백 년 전의 추락자 (11.4). 1페이즈, 패턴 4개 (모두 흰색)
    # 곡괭이 3연타(연속 패링) · 대시 베기 · 곡괭이 투척(돌아옴, 각각 반사) · 받아치기 자세(때리면 패링 실패 경직)
    boss_key = 'first_miner'
    PROJECTILE_ATTACKS = ('throw',)

    def __init__(self, x, y, player, platforms):
        super().__init__(x, y, STATS, player, platforms)
        self.thrown = None   # 날아가는 곡괭이 (있는 동안 맨손)
        self.build_patterns()

    def build_patterns(self):
        dmg = STATS['damage']
        c, d, th = STATS['combo'], STATS['dash'], STATS['throw']
        combo = []
        for i in range(c['count']):
            last = i == c['count'] - 1
            combo.append(Attack('combo', True, c['telegraph'] if i == 0 else c['next_telegraph'], c['windup'],
                                c['active'], c['last_recover'] if last else c['recover'], dmg, c['hitbox']))
        self.patterns = dict(
            combo=combo,
            dash=[Attack('dash', True, d['telegraph'], d['windup'], d['active'], d['recover'], dmg, d['hitbox'])],
            throw=[Attack('throw', True, th['telegraph'], th['windup'], th['active'], th['recover'], dmg, None)],
            # 받아치기 자세: 공격이 아니다 (피해 0, 판정 없음). 예고 = 자세를 유지하는 guard_time, recover = 빈틈
            guard=[Attack('guard', True, STATS['guard_time'], 0, 0, STATS['guard_gap'], 0, None)])

    # ---------- 패턴 선택 ----------

    def chase(self):
        self.vx = 0
        if self.player.dead:
            return
        self.face_player()
        dist = abs(self.player.x - self.x)
        if self.attack_cooldown <= 0:
            near = dist <= STATS['near_range']
            table = dict(STATS['near'] if near else STATS['far'])
            if self.pickaxe_out():
                table = {}   # 곡괭이가 돌아올 때까지 기다린다
            name = self.pick_pattern(table)
            if name:
                self.start_pattern(name)
                return
        if dist > STATS['near_range'] / 2:
            self.vx = self.face_dir * self.speed

    def start_pattern(self, name):
        self.remember_pattern(name, STATS.get(name + '_cooldown', 0))
        self.attack_queue = list(self.patterns[name])
        self.start_next_attack()

    def start_next_attack(self):
        if self.attack_queue and self.attack_queue[0].name == 'guard':
            # 공격이 아니므로 흰·빨강 예고음 대신 자세 소리
            self.attack = self.attack_queue.pop(0)
            self.face_player()
            self.set_state(TELEGRAPH, self.attack.telegraph)
            sound.play('guard')
            return
        super().start_next_attack()

    def next_phase(self):
        if self.state == TELEGRAPH and self.is_guarding():
            # 아무도 때리지 않고 자세가 끝남 → 빈틈
            self.set_state(RECOVER, self.attack.recover)
            return
        super().next_phase()
        if self.attack is None:
            return
        name = self.attack.name
        if self.state == ACTIVE and name == 'throw':
            self.throw_pickaxe()
        elif self.state == ACTIVE and name == 'combo':
            self.step_forward()
        elif self.state == ACTIVE and name == 'dash':
            effect.burst(self.x, self.y, STATS['dash_dust'], config.COLOR_ROCK)
            sound.play('dash')

    def pose(self, names, *states):
        return self.attack is not None and self.attack.name in names and self.state in states

    # ---------- 받아치기 자세 ----------

    def is_guarding(self):
        return self.pose(('guard',), TELEGRAPH)

    def counter(self, player):
        # 자세 중 곡괭이에 맞음 (combat.resolve): 받아쳐 플레이어를 패링 실패 경직에 빠뜨린다 (피해 없음)
        if not self.is_guarding():
            return False
        player.attack_active = 0
        player.parry_timer = 0
        player.parry_stun_timer = config.PARRY_FAIL_STUN
        x = self.x + self.face_dir * self.w / 2
        effect.parry_success(x, self.y + self.h / 2)
        effect.parry_miss(player.x, player.y + config.PLAYER_H / 2)
        # 자세를 풀고 곧바로 다음 패턴 (경직 중에 맞으면 +STUN_DAMAGE_BONUS)
        self.attack_queue = []
        self.attack = None
        self.attack_cooldown = 0
        self.set_state(CHASE)
        print('[보스] first_miner 받아치기')
        return True

    def telegraph_color(self):
        if self.attack is not None and self.attack.name == 'guard':
            return config.COLOR_MINER_GUARD
        return super().telegraph_color()

    # ---------- 곡괭이 3연타 ----------

    def step_forward(self):
        x = self.x + self.face_dir * STATS['combo']['step']
        x = terrain.resolve_x(x, self.y, self.w, self.h, self.platforms)
        self.x = clamp(self.w / 2, x, game_world.room_w - self.w / 2)

    def recoil(self):
        # 3연타 도중엔 패링당해도 멈추지 않고 다음 타로 이어간다 (자세만 쌓인다)
        if self.attack_queue:
            return
        super().recoil()

    # ---------- 곡괭이 투척 ----------

    def pickaxe_out(self):
        return self.thrown is not None and self.thrown.alive

    def throw_pickaxe(self):
        x = self.x + self.face_dir * self.w / 2
        y = self.y + config.PLAYER_H / 2
        self.thrown = ThrownPickaxe(x, y, self.face_dir, self, self.platforms)
        self.count_projectile(True)   # 가는 길 = 흰 공격 1회 (docs/숨예산.md 5.3)
        sound.play('shoot')
        game_world.add_object(self.thrown, config.DEPTH_ENEMY)
        game_world.add_collision_pair(projectile.GROUP_PLAYER, None, self.thrown)
        game_world.add_collision_pair(projectile.GROUP_ENEMY, None, self.thrown)
        game_world.add_collision_pair(projectile.GROUP_SWITCH, None, self.thrown)

    def count_return(self):
        # 돌아오는 곡괭이도 흰 공격 1회
        if self.fighting():
            m = self.meter()
            m['attacks'] += 1
            m['white'] += 1

    # ---------- 상태 진행 · 이동 ----------

    def is_dashing(self):
        return self.pose(('dash',), ACTIVE)

    def update_ai(self):
        if self.is_dashing():
            self.vx = self.face_dir * STATS['dash']['speed']
            if self.state_timer <= 0:
                self.vx = 0
                self.next_phase()
            return
        if self.pose(('throw',), RECOVER) and self.pickaxe_out():
            # 곡괭이가 돌아올 때까지 맨손으로 서 있다 (던진 뒤 최소 recover초는 빈틈)
            self.vx = 0
            self.state_timer = max(self.state_timer, 0.0)
            return
        super().update_ai()

    # ---------- 그리기 (도형) ----------

    def draw_body(self):
        if self.state == GROGGY:
            super().draw_body()
            return
        l, b, r, t = self.get_bb()
        if self.pose(('dash',), TELEGRAPH, WINDUP):
            t = b + self.h * STATS['crouch']   # 몸을 낮춤
        color = self.body_color()
        camera.draw_rect(l, b, r, t, *color, filled=True)
        # 등에 갑각 조각 (반쯤 잠식됨)
        sw, sh = self.w * STATS['shell']['w'], self.h * STATS['shell']['h']
        back = l if self.face_dir > 0 else r - sw
        camera.draw_rect(back, t - sh - self.h * 0.1, back + sw, t - self.h * 0.1, *STATS['color_shell'], filled=True)
        self.draw_cracks()
        # 안전모 등불 (앞쪽 이마)
        effect.draw_disc(self.x + self.face_dir * self.w / 3, t - STATS['lamp'] * 2, STATS['lamp'],
                         config.COLOR_MINER_LAMP)
        self.draw_weapon(l, b, r, t)

    def draw_pickaxe_v(self, x, y0, length, head_dir):
        # 세로 자루 (y0에서 위로 length) + 위 끝에서 head_dir 쪽으로 뻗은 머리, 뒤쪽으로 짧은 끝
        p = STATS['pickaxe']
        half = p['thick'] / 2
        camera.draw_rect(x - half, y0, x + half, y0 + length, *config.COLOR_SCYTHE_HANDLE, filled=True)
        top = y0 + length
        tip = x + head_dir * p['head']
        tail = x - head_dir * p['head'] / 3
        camera.draw_rect(min(tip, tail), top - p['head_h'], max(tip, tail), top, *config.COLOR_SCYTHE, filled=True)

    def draw_pickaxe_h(self, x0, y, direction, length):
        # 가로 자루 (x0에서 direction 쪽으로 length) + 끝에 세로 머리
        p = STATS['pickaxe']
        half = p['thick'] / 2
        x1 = x0 + direction * length
        camera.draw_rect(min(x0, x1), y - half, max(x0, x1), y + half, *config.COLOR_SCYTHE_HANDLE, filled=True)
        camera.draw_rect(x1 - p['head_h'] / 2, y - p['head'] / 2, x1 + p['head_h'] / 2, y + p['head'] / 2,
                         *config.COLOR_SCYTHE, filled=True)

    def draw_weapon(self, l, b, r, t):
        p = STATS['pickaxe']
        f = self.face_dir
        front = r if f > 0 else l
        back = l if f > 0 else r
        if self.pickaxe_out() or self.pose(('throw',), ACTIVE):
            return   # 맨손
        if self.is_guarding():
            # 곡괭이를 가로로 들고 정지: 가슴 앞을 가로막는 자루
            y = b + self.h * 0.6
            x0 = self.x - f * p['handle'] / 3
            self.draw_pickaxe_h(x0, y, f, p['handle'])
            return
        if self.pose(('combo',), TELEGRAPH):
            # 곡괭이를 어깨 위로
            self.draw_pickaxe_v(back, t - p['handle'] / 3, p['handle'], f)
            return
        if self.pose(('combo',), WINDUP, ACTIVE, RECOVER):
            # 앞으로 내리찍음: 자루를 앞으로 눕히고 머리가 아래로
            y = b + self.h * 0.55
            self.draw_pickaxe_h(front, y, f, p['handle'] * 0.8)
            return
        if self.pose(('throw',), TELEGRAPH, WINDUP):
            # 팔을 크게 젖힘: 곡괭이가 몸 뒤쪽 높이
            self.draw_pickaxe_v(back - f * p['thick'] * 3, t - p['handle'] / 4, p['handle'], -f)
            return
        if self.pose(('dash',), TELEGRAPH, WINDUP, ACTIVE):
            # 낮게 앞으로 겨눔
            self.draw_pickaxe_h(front, b + self.h * 0.3, f, p['handle'])
            return
        # 평소: 앞쪽 손에 세워 들고 머리는 앞쪽
        self.draw_pickaxe_v(front, b + self.h / 4, p['handle'], f)
