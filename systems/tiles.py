# 구역 타일 (T19, docs/프롬프트_범용AI.md 2장): 발판 사각형을 타일로 반복해 채운다
# assets/images/tile/<구역>/solid.png · solid_top.png · oneway.png. 그림이 없으면 False → 발판이 도형으로 그린다
# 배경과 같은 픽셀 크기가 되도록 TILE_SCALE배로 그린다 (32px 그림 → 화면 64px)
import math

import config
from objects.sprite import sprite_image
from systems import camera

region = None   # 지금 방의 구역 (play_mode.enter_room이 정한다)


def image(name):
    return sprite_image(f'{config.TILE_DIR}/{region}/{name}.png') if region else None


def fill(img, l, b, r, t, scale=None, from_left=False, frames=1, frame=0):
    # 월드 사각형 (l, b, r, t)를 img로 채운다. 가로는 월드 격자에 맞춰 옆 발판과 이어지고
    # (from_left면 사각형 왼쪽 끝부터), 세로는 위쪽 t에서 아래로 쌓는다. 화면 밖 칸은 건너뛴다
    # 문·물 같은 기믹 텍스처도 이 함수로 채운다 (scale = 그림 확대 배율, 기본 TILE_SCALE)
    # frames > 1이면 img는 가로 시트이고 frame번 칸만 쓴다
    k = config.TILE_SCALE if scale is None else scale
    cell_w = img.w // frames
    tw, th = cell_w * k, img.h * k
    view_l, view_b = camera.offset_x, camera.offset_y
    l2, r2 = max(l, view_l), min(r, view_l + config.SCREEN_W)
    b2, t2 = max(b, view_b), min(t, view_b + config.SCREEN_H)
    if l2 >= r2 or b2 >= t2:
        return
    x0 = l + math.floor((l2 - l) / tw) * tw if from_left else math.floor(l2 / tw) * tw
    y = t - math.floor((t - t2) / th) * th   # t2를 덮는 첫 칸의 위쪽
    while y > b2:
        cb, ct = max(y - th, b2), min(y, t2)
        x = x0
        while x < r2:
            cl, cr = max(x, l2), min(x + tw, r2)
            # 그림 안 잘라낼 영역 (그림 좌표는 왼쪽 아래가 원점, 화면 px ÷ k)
            sl, sb = frame * cell_w + (cl - x) / k, (cb - (y - th)) / k
            img.clip_draw_to_origin(int(sl), int(sb), max(1, round((cr - cl) / k)), max(1, round((ct - cb) / k)),
                                    int(cl - view_l), int(cb - view_b), int(cr - cl), int(ct - cb))
            x += tw
        y -= th


def draw(platform):
    l, b, r, t = platform.get_bb()
    if platform.kind == 'oneway':
        img = image('oneway')
        if img is None:
            return False
        fill(img, l, t - img.h * config.TILE_SCALE, r, t)   # 얇은 발판은 충돌 높이와 상관없이 그림 한 줄
        return True
    body, top = image('solid'), image('solid_top')
    if body is None:
        return False
    fill(body, l, b, r, t)
    # 윗면 장식은 위가 트인 발판에만 (방 천장에 붙은 벽은 몸통만)
    if top is not None and t < camera.bounds[3]:
        fill(top, l, max(b, t - top.h * config.TILE_SCALE), r, t)
    return True
