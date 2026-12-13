# 한 장짜리 그림 → 1프레임 시트 (최소판 빠른 에셋용, 움직임 없음)
# 사용: python tools/static_sprite.py <출력.png> <원본.png> --cell 96 (--height 64 | --width 200 | --scale 1)
#                                   [--flip] [--erase x,y,w,h ...]
#   원본 아래쪽에 딸려 온 바닥 줄(불투명 칸이 가로 90% 이상인 줄)은 자동으로 잘라 낸다.
#   여백을 자르고 가장 가까운 픽셀로 늘린 뒤, 발(그림 맨 아래 가운데)을 셀 맨 아래 가운데에 놓는다 (objects/sprite.py 규칙).
#   --flip: 왼쪽을 보는 그림을 오른쪽을 보게 뒤집는다 (시트는 오른쪽 기준).
import argparse

from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('src')
    ap.add_argument('--cell', type=int, required=True)
    ap.add_argument('--height', type=int)
    ap.add_argument('--width', type=int)
    ap.add_argument('--scale', type=float)
    ap.add_argument('--flip', action='store_true')
    ap.add_argument('--erase', nargs='*', default=[])
    a = ap.parse_args()
    im = Image.open(a.src).convert('RGBA')
    for rect in a.erase:
        x, y, w, h = map(int, rect.split(','))
        im.paste((0, 0, 0, 0), (x, y, x + w, y + h))
    w, h = im.size
    alpha = im.getchannel('A').load()
    bottom = h
    while bottom > 0 and sum(1 for x in range(w) if alpha[x, bottom - 1]) >= w * 0.9:
        bottom -= 1
    im = im.crop((0, 0, w, bottom))
    im = im.crop(im.getbbox())
    if a.flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if a.height:
        k = a.height / im.height
    elif a.width:
        k = a.width / im.width
    else:
        k = a.scale or 1
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.NEAREST)
    if im.width > a.cell or im.height > a.cell:
        raise SystemExit(f'{im.size}가 셀 {a.cell}보다 큼')
    sheet = Image.new('RGBA', (a.cell, a.cell), (0, 0, 0, 0))
    sheet.alpha_composite(im, ((a.cell - im.width) // 2, a.cell - im.height))
    sheet.save(a.out)
    print(a.out, im.size)


if __name__ == '__main__':
    main()
