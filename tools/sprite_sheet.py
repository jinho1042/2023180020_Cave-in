# 픽셀아트 프레임 PNG 여러 장 → 가로 한 줄 시트 (docs/프롬프트_픽셀아트.md 0.1 규칙)
# 사용: python tools/sprite_sheet.py <출력.png> <프레임1.png> <프레임2.png> ... [--foot 41,72] [--cell 128] [--no-trail]
#   --foot: 원본 캔버스 안 발바닥 위치(x, 맨 아래 y). 같은 캐릭터의 모든 동작에 같은 값을 써야 그림이 튀지 않는다
#           (플레이어 PixelLab 84×84 캔버스 = 41,72)
#   흰 휘두름 궤적(RGB 모두 235 이상, 진한 하늘색 테두리)은 몸 시트에서 빼서 <출력>_trail.png로 따로 저장한다.
#   게임은 궤적 시트에 곡괭이 레벨 색을 곱해 그린다 (흰색은 예고 전용, 14.5)
#   --no-trail: 궤적 분리 없이 원본 그대로 붙인다 (적의 흰 이빨·발톱처럼 궤적이 아닌 흰 점이 있을 때)
import argparse
import os

from PIL import Image


def is_trail(p):
    r, g, b, a = p
    return a and (min(r, g, b) >= 235 or (b >= 200 and b - r >= 60))


def split(path):
    im = Image.open(path).convert('RGBA')
    w, h = im.size
    body, trail = im.copy(), Image.new('RGBA', im.size, (0, 0, 0, 0))
    bp, tp = body.load(), trail.load()
    if not any(p[3] and min(p[:3]) >= 235 for p in im.getdata()):
        return body, trail   # 흰 궤적이 없는 프레임은 그대로 (몸의 하늘색을 궤적으로 잘못 잡지 않게)
    for y in range(h):
        for x in range(w):
            if is_trail(bp[x, y]):
                v = max(bp[x, y][:3])
                tp[x, y] = (v, v, v, bp[x, y][3])
                bp[x, y] = (0, 0, 0, 0)
    # 궤적을 뺀 뒤 몸에 남은 외딴 점(이웃 8칸 중 불투명 1칸 이하)은 궤적 쪽으로 옮긴다 (궤적이 있던 프레임만)
    for _ in range(2 if trail.getbbox() else 0):
        lonely = [(x, y) for y in range(h) for x in range(w) if bp[x, y][3] and sum(
            1 for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            if (dx or dy) and 0 <= x + dx < w and 0 <= y + dy < h and bp[x + dx, y + dy][3]) <= 1]
        for x, y in lonely:
            tp[x, y] = (200, 200, 200, bp[x, y][3])
            bp[x, y] = (0, 0, 0, 0)
    return body, trail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('frames', nargs='+')
    ap.add_argument('--foot', default='41,72')
    ap.add_argument('--cell', type=int, default=128)
    ap.add_argument('--no-trail', action='store_true')
    a = ap.parse_args()
    foot_x, bottom = map(int, a.foot.split(','))
    cell = a.cell
    body_sheet = Image.new('RGBA', (cell * len(a.frames), cell), (0, 0, 0, 0))
    trail_sheet = body_sheet.copy()
    has_trail = False
    for i, f in enumerate(a.frames):
        if a.no_trail:
            body = Image.open(f).convert('RGBA')
            trail = Image.new('RGBA', body.size, (0, 0, 0, 0))
        else:
            body, trail = split(f)
        pos = (i * cell + cell // 2 - foot_x, cell - bottom)
        body_sheet.alpha_composite(body, pos)
        trail_sheet.alpha_composite(trail, pos)
        has_trail |= trail.getbbox() is not None
    body_sheet.save(a.out)
    trail_path = os.path.splitext(a.out)[0] + '_trail.png'
    if has_trail:
        trail_sheet.save(trail_path)
    print(a.out, body_sheet.size, '+ trail' if has_trail else '')


if __name__ == '__main__':
    main()
