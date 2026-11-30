import random

from pico2d import *

import config
from objects.enemy_base import ACTIVE, FLINCH, RECOVER, STAGGER, TELEGRAPH, WINDUP, Attack, EnemyBase
from objects.sprite import sprite_frame
from systems import camera

STATS = config.SHELL_WARRIOR
SLASH_FRAMES = {TELEGRAPH: 0, WINDUP: 1, ACTIVE: 2, RECOVER: 3}


class ShellWarrior(EnemyBase):
    # 갑각 전사 (10.2, ← v2 근거리 병사): 접근해서 베기 2연타 (흰색 예고). 확률적으로 방패 돌진 (빨간색 예고, 패링 불가)
    sprite_key = 'shell_warrior'   # idle·walk·slash·rush·stagger·dead 시트 (docs/프롬프트_픽셀아트.md 2.3)

    def __init__(self, x, y, player, platforms):
        super().__init__(x, y, STATS, player, platforms)
        self.slash1 = Attack('slash1', True, STATS['telegraph'], STATS['windup'], STATS['active'],
                             STATS['recover'], STATS['damage'], STATS['hitbox'])
        self.slash2 = Attack('slash2', True, STATS['combo_telegraph'], STATS['windup'], STATS['active'],
                             STATS['combo_recover'], STATS['damage'], STATS['hitbox'])
        self.shield_rush = Attack('shield_rush', False, STATS['rush_telegraph'], STATS['rush_windup'],
                                  STATS['rush_time'], STATS['rush_recover'], STATS['rush_damage'],
                                  STATS['rush_hitbox'])

    def choose_attacks(self):
        if random.random() < STATS['shield_rush_chance']:
            return [self.shield_rush]
        return [self.slash1, self.slash2]

    def is_rushing(self):
        return self.state == ACTIVE and self.attack is self.shield_rush

    def move(self, dt):
        # 돌진 방향은 예고 시작 때 바라본 방향으로 고정 (도중에 플레이어를 따라 꺾지 않는다)
        if self.is_rushing():
            self.vx = self.face_dir * STATS['rush_speed']
        super().move(dt)

    def sprite_anim(self):
        # 베기 = 상태별 slash 한 장, 방패 돌진 = rush (후딜레이는 idle), 비틀거림·움찔 = stagger,
        # 움직이면 walk, 그 밖에는 idle 숨쉬기
        if self.attack is self.shield_rush and self.state in (TELEGRAPH, WINDUP, ACTIVE):
            if self.state != ACTIVE:
                return 'rush', SLASH_FRAMES[self.state]
            charge = self.sprite_spec('rush')['durations'][2:]
            return 'rush', 2 + sprite_frame(charge, self.attack.active - self.state_timer, loop=True)
        if self.attack is not None and self.attack is not self.shield_rush and self.state in SLASH_FRAMES:
            return 'slash', SLASH_FRAMES[self.state]
        if self.state in (STAGGER, FLINCH):
            total = config.ENEMY_STAGGER_TIME if self.state == STAGGER else config.ENEMY_FLINCH_TIME
            return 'stagger', sprite_frame(self.sprite_spec('stagger')['durations'], total - self.state_timer, loop=False)
        if self.vx and self.state not in SLASH_FRAMES:
            return 'walk', sprite_frame(self.sprite_spec('walk')['durations'], self.walk_t, loop=True)
        return 'idle', sprite_frame(self.sprite_spec('idle')['durations'], self.anim_t, loop=True)

    def draw_weapon(self, l, b, r, t):
        if self.attack is not self.shield_rush or self.state == RECOVER:
            super().draw_weapon(l, b, r, t)
            return
        # 예고·모션·돌진 중엔 몸 앞에 방패를 세운다
        shield_w, shield_h = STATS['rush_hitbox']
        sb = b + (self.h - shield_h) / 2
        if self.face_dir > 0:
            camera.draw_rect(r, sb, r + shield_w, sb + shield_h, *config.COLOR_SHIELD, filled=True)
        else:
            camera.draw_rect(l - shield_w, sb, l, sb + shield_h, *config.COLOR_SHIELD, filled=True)
