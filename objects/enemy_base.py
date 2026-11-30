import random

from pico2d import *

import config
import game_framework
import game_world
from objects import effect, pickup
from objects.sprite import draw_frame, sprite_frame, sprite_image
from systems import camera, terrain

# 공통 AI 상태: Idle → Chase → Telegraph → Windup → Active → Recover → (Chase)
# 어느 상태든 패링당하면 Stagger → (Chase)
# [v2] Idle/Chase 중에 맞으면 잠깐 Flinch → (Chase). 예고~회복 중에는 경직되지 않는다
IDLE, CHASE, TELEGRAPH, WINDUP, ACTIVE, RECOVER, STAGGER, FLINCH, DEAD = (
    'Idle', 'Chase', 'Telegraph', 'Windup', 'Active', 'Recover', 'Stagger', 'Flinch', 'Dead')

# 지금 방의 안전지대 영역 (l, b, r, t). 일반 적은 이 안으로 들어오지 않는다 (10.1). play_mode.enter_room이 정한다
safe_zones = []


class EnemyCorpse:
    # 적 사망 그림 (config.ENEMY_SPRITES의 dead): 죽은 자리에서 한 번 재생하고 마지막 프레임을 hold초 보인 뒤 사라진다
    # 판정·충돌 없음 (그림만). 방을 나가면 game_world.clear()로 같이 지워진다
    # spec의 fall이 True면 (공중 적) 중력으로 떨어져 바닥에 멈춘다. draw_dy = 몸 아래 → 그림 기준점 (EnemyBase.sprite_dy)
    def __init__(self, enemy, spec, cell):
        self.x, self.y, self.face_dir = enemy.x, enemy.y, enemy.face_dir
        self.w, self.h, self.platforms = enemy.w, enemy.h, enemy.platforms
        self.draw_dy = enemy.sprite_dy()
        self.spec, self.cell = spec, cell
        self.t = 0.0
        self.vy = 0.0

    def update(self):
        dt = game_framework.frame_time
        self.t += dt
        if self.spec.get('fall'):
            self.vy = max(self.vy + config.GRAVITY * dt, config.MAX_FALL_SPEED)
            prev_y = self.y
            self.y += self.vy * dt
            self.y, self.vy, _ = terrain.resolve_y(self.x, prev_y, self.y, self.vy, self.w, self.h, self.platforms)
            self.y = max(0, self.y)
        if self.t >= sum(self.spec['durations']) + self.spec['hold']:
            game_world.remove_object(self)

    def draw(self):
        image = sprite_image(self.spec['path'])
        if image:
            frame = sprite_frame(self.spec['durations'], self.t, loop=False)
            draw_frame(image, frame, self.cell, self.x, self.y + self.draw_dy, self.face_dir)


def set_safe_zones(bbs):
    global safe_zones
    safe_zones = list(bbs)


class Attack:
    # 공격 하나를 데이터로 정의한다. hitbox는 (가로, 세로)이고 몸 앞쪽에 붙는다
    def __init__(self, name, parryable, telegraph, windup, active, recover, damage, hitbox):
        self.name = name
        self.parryable = parryable
        self.telegraph = max(telegraph, config.TELEGRAPH_MIN)
        self.windup = windup
        self.active = active
        self.recover = recover
        self.damage = damage
        self.hitbox = hitbox


class EnemyBase:
    is_boss = False  # True면 하단 보스 HUD에 표시
    kind = 'enemy'   # 패링 숨 판정 (8.4): 'enemy' 일반 적 | 'elite' 정예 | 'boss' 보스
    sprite_key = None   # config.ENEMY_SPRITES의 키. None이거나 시트 파일이 없으면 도형으로 그린다

    def __init__(self, x, y, stats, player, platforms):
        # x, y는 발 중심 좌표
        self.x, self.y = x, y
        self.vx, self.vy = 0.0, 0.0
        self.w, self.h = stats['w'], stats['h']
        self.color = stats['color']
        self.hp = stats['hp']
        self.speed = stats['speed']
        self.detect_range = stats['detect_range']
        self.attack_range = stats['attack_range']
        self.attack_cooldown_time = stats['attack_cooldown']
        self.face_dir = -1
        self.on_ground = False
        self.player = player
        self.platforms = platforms
        self.parry_breath_count = 0  # 이 적에게서 패링 숨을 얻은 횟수 (일반 적만 센다, 8.4)
        self.ore = stats.get('ore', 0)  # 처치 시 뿌리는 광석 (10.1)

        self.state = IDLE
        self.state_timer = 0.0
        # 이번에 이어서 쓸 공격들(연타면 여러 개)과 현재 공격
        self.attack_queue = []
        self.attack = None
        # 이번 Active 구간에 이미 플레이어를 맞혔는지 (한 번만 피해)
        self.attack_hit = False
        self.attack_cooldown = 0.0
        self.knock_timer = 0.0
        self.knock_vx = 0.0
        self.shake_timer = 0.0  # 맞은 뒤 몸을 좌우로 떨며 그리는 시간
        self.dmg_mult = 1.0     # [v2] 루트 난이도 피해 배율 (apply_difficulty)
        self.zone_blocked = False  # 이번 프레임에 안전지대 경계에 막혔는가
        self.walk_t = 0.0          # walk 시트를 돌린 시간 (움직이는 동안만 흐른다)
        self.anim_t = 0.0          # 계속 흐르는 시간 (박쥐 날갯짓처럼 멈춰 있어도 도는 시트)

    def choose_attacks(self):
        # 서브클래스가 이번에 쓸 Attack 목록을 돌려준다
        return []

    def pop_summons(self):
        # [v2] 이번 프레임에 새로 소환한 적 목록. play_mode가 가져가 월드·충돌에 등록한다
        return []

    def is_alive(self):
        return self.state != DEAD

    def set_state(self, state, duration=0.0):
        self.state = state
        self.state_timer = duration

    def face_player(self):
        self.face_dir = 1 if self.player.x >= self.x else -1

    def in_attack_range(self):
        return (abs(self.player.x - self.x) <= self.attack_range
                and abs(self.player.y - self.y) < self.h)

    def start_next_attack(self):
        self.attack = self.attack_queue.pop(0)
        self.face_player()
        self.set_state(TELEGRAPH, self.attack.telegraph)
        effect.telegraph(self.attack.parryable)

    def next_phase(self):
        if self.state == TELEGRAPH:
            self.set_state(WINDUP, self.attack.windup)
        elif self.state == WINDUP:
            self.attack_hit = False
            self.set_state(ACTIVE, self.attack.active)
        elif self.state == ACTIVE:
            self.set_state(RECOVER, self.attack.recover)
        elif self.state == RECOVER:
            if self.attack_queue:
                self.start_next_attack()
            else:
                self.attack = None
                self.attack_cooldown = self.attack_cooldown_time
                self.set_state(CHASE)
        elif self.state in (STAGGER, FLINCH):
            self.set_state(CHASE)

    def on_parried(self):
        # 남은 연타를 취소하고 비틀거린다. 회복 후 바로 다시 공격하지 않게 쿨타임을 건다
        self.attack_queue = []
        self.attack = None
        self.attack_cooldown = self.attack_cooldown_time
        self.set_state(STAGGER, config.ENEMY_STAGGER_TIME)

    def chase(self):
        if self.player.dead:
            self.vx = 0
            return
        self.face_player()
        if self.in_attack_range() and self.attack_cooldown <= 0:
            self.vx = 0
            self.attack_queue = self.choose_attacks()
            if self.attack_queue:
                self.start_next_attack()
        elif abs(self.player.x - self.x) > self.attack_range:
            self.vx = self.face_dir * self.speed
        else:
            self.vx = 0

    def apply_difficulty(self, hp_mult, dmg_mult):
        # [v2] 스폰 직후 현재 루트의 ROUTE_DIFFICULTY 배율을 HP·피해에 곱한다
        self.hp *= hp_mult
        self.dmg_mult = dmg_mult

    def attack_damage(self):
        # 현재 공격이 플레이어에게 주는 피해 (칸, 근접 판정·투사체·마법진 모두 이 값을 쓴다)
        return round(self.attack.damage * self.dmg_mult)

    def invulnerable(self):
        # 맞아도 피해가 없는 동안 (보스 등장·페이즈 전환 등, objects/bosses/boss_base.py)
        return False

    def deals_contact(self):
        # 몸에 닿으면 CONTACT_DAMAGE (6.8). 패링당해 비틀거리는 동안은 닿아도 피해 없음
        return self.state not in (STAGGER, DEAD)

    def take_damage(self, damage, knockback=0):
        # knockback은 부호 있는 px (오른쪽이 +)
        if self.state == STAGGER:
            damage *= config.STAGGER_DAMAGE_MULT
        self.hp -= damage
        # 몸 색은 바꾸지 않는다 (흰/빨강 번쩍임은 예고 전용). 떨림·스파크로만 표현
        self.shake_timer = config.ENEMY_HIT_SHAKE_TIME
        if knockback:
            self.knock_timer = config.KNOCKBACK_TIME
            self.knock_vx = knockback / config.KNOCKBACK_TIME
        if self.hp <= 0:
            self.die()
        elif not self.is_boss and self.state in (IDLE, CHASE):
            self.vx = 0
            self.set_state(FLINCH, config.ENEMY_FLINCH_TIME)

    def die(self):
        self.hp = 0
        self.set_state(DEAD)
        game_world.remove_object(self)
        effect.enemy_killed(self.x, self.y + self.h / 2, self.color)
        dead = self.sprite_spec('dead')
        if dead and sprite_image(dead['path']):
            cell = config.ENEMY_SPRITES[self.sprite_key]['cell']
            game_world.add_object(EnemyCorpse(self, dead, cell), config.DEPTH_ENEMY)
        pickup.spill(self.x, self.y + self.h / 2, self.ore, self.player)

    def update(self):
        if not self.is_alive():
            return
        dt = game_framework.frame_time
        self.attack_cooldown = max(0, self.attack_cooldown - dt)
        self.shake_timer = max(0, self.shake_timer - dt)
        self.state_timer -= dt
        self.update_ai()
        self.move(dt)
        self.anim_t += dt
        if self.vx:
            self.walk_t += dt

    def update_ai(self):
        if self.state == IDLE:
            self.vx = 0
            if abs(self.player.x - self.x) <= self.detect_range:
                self.set_state(CHASE)
        elif self.state == CHASE:
            self.chase()
        else:
            self.vx = 0
            if self.state_timer <= 0:
                self.next_phase()

    def in_safe_zone(self, x):
        # 몸을 x에 두면 안전지대 영역과 겹치는가 (보스는 보지 않는다)
        if self.is_boss:
            return False
        l, b, r, t = x - self.w / 2, self.y, x + self.w / 2, self.y + self.h
        return any(l < zr and r > zl and b < zt and t > zb for zl, zb, zr, zt in safe_zones)

    def move_x(self, dt):
        # 넉백은 AI 이동보다 우선한다
        prev_x = self.x
        if self.knock_timer > 0:
            # 마지막 프레임은 남은 시간만큼만 밀어서 넉백 거리를 맞춘다
            step = min(dt, self.knock_timer)
            self.knock_timer -= step
            self.x += self.knock_vx * step
        else:
            self.x += self.vx * dt
        self.x = terrain.resolve_x(self.x, self.y, self.w, self.h, self.platforms)
        half_w = self.w / 2
        self.x = clamp(half_w, self.x, game_world.room_w - half_w)
        # 안전지대 경계에서 멈춘다 (넉백으로도 밀려 들어가지 않음). zone_blocked는 기어 다니는 적이 돌아설 때 본다
        self.zone_blocked = self.in_safe_zone(self.x) and not self.in_safe_zone(prev_x)
        if self.zone_blocked:
            self.x = prev_x
            self.knock_timer = 0

    def move(self, dt):
        # 지상 유닛: X 이동 → X 해결 → 중력·Y 이동 → Y 해결
        self.move_x(dt)
        self.vy += config.GRAVITY * dt
        prev_y = self.y
        self.y += self.vy * dt
        self.y, self.vy, self.on_ground = terrain.resolve_y(
            self.x, prev_y, self.y, self.vy, self.w, self.h, self.platforms)

    def get_attack_bb(self):
        # Active 구간에서만 몸 앞쪽에 공격 hitbox를 만든다. 아니면 None (hitbox 없는 공격도 None)
        if self.state != ACTIVE or self.attack.hitbox is None:
            return None
        w, h = self.attack.hitbox
        half_w = self.w / 2
        if self.face_dir > 0:
            l = self.x + half_w
        else:
            l = self.x - half_w - w
        b = self.y + (self.h - h) / 2
        return l, b, l + w, b + h

    def telegraph_color(self):
        return config.COLOR_PARRYABLE if self.attack.parryable else config.COLOR_UNPARRYABLE

    def body_color(self):
        if self.state == STAGGER:
            return config.COLOR_ENEMY_STAGGER
        if self.telegraph_flash_on():
            return self.telegraph_color()
        return self.color

    def shake_offset(self):
        # 맞은 직후 좌우 떨림 (점점 약해짐). 그리는 위치만 옮기고 실제 좌표·hitbox는 그대로
        if self.shake_timer <= 0:
            return 0
        amp = config.ENEMY_HIT_SHAKE * self.shake_timer / config.ENEMY_HIT_SHAKE_TIME
        return random.uniform(-amp, amp)

    def sprite_spec(self, name):
        # config.ENEMY_SPRITES[sprite_key][name] 또는 None
        return config.ENEMY_SPRITES.get(self.sprite_key, {}).get(name)

    def sprite_anim(self):
        # (시트 이름, 프레임) 또는 None(도형으로 그림). 시트가 더 있는 적은 상태별로 바꾼다
        walk = self.sprite_spec('walk')
        if walk:
            return 'walk', sprite_frame(walk['durations'], self.walk_t, loop=True)
        return None

    def draw_sprite(self):
        # 성공하면 True. 이미지는 처음 그릴 때 한 번만 불러온다
        anim = self.sprite_anim()
        if anim is None:
            return False
        name, frame = anim
        image = sprite_image(self.sprite_spec(name)['path'])
        if image is None:
            return False
        cell = config.ENEMY_SPRITES[self.sprite_key]['cell']
        y = self.y + self.sprite_dy()
        tint = self.sprite_tint()
        if tint:
            SDL_SetTextureColorMod(image.texture, *tint)
        draw_frame(image, frame, cell, self.x, y, self.face_dir)
        if tint:
            SDL_SetTextureColorMod(image.texture, 255, 255, 255)
        if self.telegraph_flash_on():
            # 예고 번쩍임: 같은 그림을 예고 색으로 더해 한 번 더 그린다 (흰/빨강, 14.5)
            SDL_SetTextureBlendMode(image.texture, SDL_BLENDMODE_ADD)
            SDL_SetTextureColorMod(image.texture, *self.telegraph_color())
            draw_frame(image, frame, cell, self.x, y, self.face_dir)
            SDL_SetTextureColorMod(image.texture, 255, 255, 255)
            SDL_SetTextureBlendMode(image.texture, SDL_BLENDMODE_BLEND)
        if self.state == TELEGRAPH and not self.attack.parryable:
            self.draw_alert(self.get_bb()[3])
        self.draw_sprite_overlay()
        return True

    def sprite_tint(self):
        # 시트에 곱할 색 (r, g, b) 또는 None. 보스는 체력 단계마다 어두워진다
        return None

    def draw_sprite_overlay(self):
        # 시트 위에 덧그릴 것 (보스 균열·그로기 약점 등)
        pass

    def sprite_dy(self):
        # 몸 아래(self.y) → 시트 기준점(셀 맨 아래 가운데) 높이 차. 공중 적(anchor 'center')은 몸 중심이 셀 가운데 (0.1)
        sheets = config.ENEMY_SPRITES.get(self.sprite_key, {})
        if sheets.get('anchor') == 'center':
            return self.h / 2 - sheets['cell'] / 2
        return 0

    def telegraph_flash_on(self):
        # 예고 중 번쩍임이 켜진 순간인가 (도형은 몸 색, 시트는 덧칠로 보여 준다)
        return self.state == TELEGRAPH and int(self.state_timer / config.TELEGRAPH_BLINK) % 2 == 0

    def draw(self):
        real_x = self.x
        self.x += self.shake_offset()
        drawn_sprite = self.draw_sprite()
        if not drawn_sprite:
            self.draw_body()
        self.x = real_x

        attack_bb = self.get_attack_bb()
        if attack_bb and not drawn_sprite:
            # 도형일 때만 공격 판정 칸을 칠한다 (시트는 공격 그림으로 보여 준다)
            camera.draw_rect(*attack_bb, *config.COLOR_ENEMY_SLASH, filled=True)
        if game_world.show_hitbox:
            camera.draw_rect(*self.get_bb(), *config.COLOR_DEBUG_BODY)
            if attack_bb:
                camera.draw_rect(*attack_bb, *config.COLOR_DEBUG_ATTACK)

    def draw_body(self):
        l, b, r, t = self.get_bb()
        camera.draw_rect(l, b, r, t, *self.body_color(), filled=True)
        # 바라보는 방향 표시
        eye_x = self.x + self.face_dir * self.w / 4
        eye = self.w / 8
        camera.draw_rect(eye_x - eye / 2, t - eye * 3, eye_x + eye / 2, t - eye * 2, *config.COLOR_TEXT, filled=True)

        if self.state == TELEGRAPH and not self.attack.parryable:
            self.draw_alert(t)
        self.draw_weapon(l, b, r, t)

    def draw_alert(self, t):
        # 패링 불가 공격은 머리(t) 위 '!' 표시
        eye = self.w / 8
        camera.draw_rect(self.x - eye / 2, t + eye * 2, self.x + eye / 2, t + eye * 5,
                         *config.COLOR_UNPARRYABLE, filled=True)
        camera.draw_rect(self.x - eye / 2, t + eye / 2, self.x + eye / 2, t + eye * 1.5,
                         *config.COLOR_UNPARRYABLE, filled=True)

    def draw_weapon(self, l, b, r, t):
        if self.state == WINDUP:
            # 무기를 들어 올린 모션 (몸 뒤쪽 위)
            eye = self.w / 8
            wx = self.x - self.face_dir * self.w / 2
            camera.draw_rect(wx - eye / 2, t, wx + eye / 2, t + self.h / 2, *config.COLOR_ENEMY_WINDUP, filled=True)

    def get_bb(self):
        half_w = self.w / 2
        return self.x - half_w, self.y, self.x + half_w, self.y + self.h

    # 부위 판정 (systems/combat.struck_part). 보통 적은 몸 전체가 피해 부위이고 몸에 닿으면 접촉 피해
    # 신전 골렘 거상(11.4 B4)처럼 일부만 피해를 받는 적은 이 셋을 바꾸고, get_bb()는 모든 부위를 감싸게 한다
    def hurt_bbs(self):
        # 맞으면 피해·자세가 들어가는 부위
        return [self.get_bb()]

    def armor_bbs(self):
        # 맞아도 회색 스파크만 나는 부위 (피해 0, 자세 0)
        return []

    def contact_bbs(self):
        # 닿으면 몸 접촉 피해를 주는 부위
        return [self.get_bb()]

    def handle_collision(self, group, other):
        pass
