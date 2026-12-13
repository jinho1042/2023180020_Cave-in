import math
import random

import config
import game_framework
import game_world
from objects.sprite import sprite_image
from systems import camera


class ItemPickup:
    # 방에 놓인 아이템 (12.5 objects ["item", x, y, 아이템 id], T61): 희귀 광석·각인·지도석
    # 몸에 닿으면 play_mode.check_items가 줍는다 (collected에 아이템 id, 종류별 효과, 저장). 주운 것은 room.build가 만들지 않는다
    # 지형이 아니라 곡괭이·투사체에 맞지 않는다. (x, y) = 아래쪽 중심, ITEM_HOVER만큼 떠서 위아래로 흔들린다
    def __init__(self, x, y, item_id, kind):
        self.x, self.y = x, y
        self.id = item_id
        self.kind = kind          # items.json kind: 'rare_ore' | 'engraving' | 'map_stone'
        self.timer = random.uniform(0, config.ITEM_BOB[1])   # 여러 개가 같이 흔들리지 않게

    def update(self):
        self.timer += game_framework.frame_time

    def bob(self):
        amp, period = config.ITEM_BOB
        return amp * math.sin(2 * math.pi * self.timer / period)

    def draw(self):
        l, b, r, t = self.get_bb()
        dy = self.bob()
        b, t = b + dy, t + dy
        g = config.ITEM_GLOW * (0.75 + 0.25 * math.sin(4 * math.pi * self.timer / config.ITEM_BOB[1]))
        color = config.COLOR_ITEM.get(self.kind, config.COLOR_ITEM['rare_ore'])
        camera.draw_rect(l - g, b - g, r + g, t + g, *config.COLOR_ITEM_GLOW)
        cx, cy = (l + r) / 2, (b + t) / 2
        image = sprite_image(config.ITEM_IMAGE[self.kind]) if self.kind in config.ITEM_IMAGE else None
        if image is not None:
            sx, sy = camera.to_screen(cx, cy)
            image.draw(round(sx), round(sy))
        elif self.kind == 'map_stone':
            # 납작한 돌판 + 가운데 지도 줄
            camera.draw_rect(l, b + 4, r, t - 4, *color, filled=True)
            camera.draw_rect(l + 5, cy - 2, r - 5, cy + 2, *config.COLOR_ITEM_GLOW, filled=True)
        elif self.kind == 'engraving':
            # 각인: 겹친 두 사각형(마름모 느낌) + 가운데 문양
            inset = self.w() / 5
            camera.draw_rect(l + inset, b, r - inset, t, *color, filled=True)
            camera.draw_rect(l, b + inset, r, t - inset, *color, filled=True)
            camera.draw_rect(cx - 3, cy - 3, cx + 3, cy + 3, *config.COLOR_ITEM_GLOW, filled=True)
        else:
            # 희귀 광석: 결정 덩어리 (큰 사각형 + 위 작은 조각)
            camera.draw_rect(l + 3, b, r - 3, t - 8, *color, filled=True)
            camera.draw_rect(cx - 5, t - 8, cx + 5, t, *color, filled=True)
            camera.draw_rect(cx - 2, b + 4, cx + 2, t - 12, *config.COLOR_ITEM_GLOW, filled=True)
        if game_world.show_hitbox:
            camera.draw_rect(*self.get_bb(), *config.COLOR_DEBUG_BODY)

    def w(self):
        return config.ITEM_W

    def get_bb(self):
        half = config.ITEM_W / 2
        b = self.y + config.ITEM_HOVER
        return self.x - half, b, self.x + half, b + config.ITEM_H

    def handle_collision(self, group, other):
        pass
