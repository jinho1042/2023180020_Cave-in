# 구역 배경 그림 (T19, docs/프롬프트_범용AI.md 1장): 화면 고정 back + 가로로 이어 붙이는 패럴랙스 층
# 그림이 하나도 없는 구역은 False를 돌려주고, play_mode가 구역 색으로 칠한다
import math

import config
from objects.sprite import sprite_image
from systems import camera


def draw(region):
    # 월드보다 먼저 그린다 (카메라보다 느리게 움직이는 층은 모두 플레이 공간 뒤)
    drawn = False
    for layer in config.BG_LAYERS:
        image = sprite_image(f"{config.BG_DIR}/{region}/{layer['file']}")   # 없으면 None
        if image is None:
            continue
        drawn = True
        if 'parallax' not in layer:
            image.draw_to_origin(0, 0, config.SCREEN_W, config.SCREEN_H)
            continue
        y = config.SCREEN_H - image.h if layer.get('top') else layer['y']
        x = -math.floor(camera.x * layer['parallax']) % image.w - image.w
        while x < config.SCREEN_W:
            image.draw_to_origin(x, y)
            x += image.w
    return drawn
