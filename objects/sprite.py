# 픽셀아트 시트 공통 (docs/프롬프트_픽셀아트.md 0.1): 가로 한 줄 시트, 오른쪽을 봄, 발바닥 = 셀 맨 아래 가운데
# 플레이어(objects/player.py)와 적(objects/enemy_base.py)이 같이 쓴다. 파일이 없으면 None → 도형으로 그린다
import os

from pico2d import load_image

from systems import camera

_sprite_images = {}


def sprite_image(rel_path):
    # 시트 이미지 (없으면 None). 실패도 기억해 매 프레임 다시 열지 않는다
    if rel_path not in _sprite_images:
        path = os.path.join(os.path.dirname(__file__), '..', rel_path)
        _sprite_images[rel_path] = load_image(path) if os.path.exists(path) else None
    return _sprite_images[rel_path]


def sprite_frame(durations, t, loop):
    # t초 지났을 때 몇 번 프레임인지. loop가 아니면 마지막 프레임에서 멈춘다
    total = sum(durations)
    if loop and total > 0:
        t %= total
    for i, d in enumerate(durations):
        if t < d:
            return i
        t -= d
    return len(durations) - 1


def draw_frame(image, frame, cell, x, y, face_dir):
    # (x, y) = 발 중심 월드 좌표. 왼쪽을 보면 좌우로 뒤집는다
    sx, sy = camera.to_screen(x, y)
    image.clip_composite_draw(frame * cell, 0, cell, cell, 0, '' if face_dir > 0 else 'h',
                              round(sx), round(sy) + cell // 2, cell, cell)
