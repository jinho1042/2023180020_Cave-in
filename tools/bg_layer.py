# 구역 배경 층 PNG 만들기 (docs/프롬프트_범용AI.md 0.5)
# 사용:
#   python tools/bg_layer.py <출력.png> <원본.png> [--scale 2] [--dim 1.0] [--desat 0.0]
#                            [--keep-edge top|bottom] [--erase x,y,w,h ...] [--crop-y y0,y1] [--seamless]
#                            [--max-bright n]
#   --scale: nearest 확대 배수 (원본 640×360 → 1280×720)
#   --dim: 밝기 배율 (0.5 = 절반). --desat: 채도 빼기 (0~1). 배경은 캐릭터·예고 번쩍임보다 어둡게 (14.5)
#   --keep-edge: 그 가장자리에 닿은 덩어리(투명이 아닌 칸이 이어진 것)만 남긴다. 허공에 뜬 조각 제거용
#   --erase: 원본 좌표로 이 사각형을 투명하게 지운다 (사람 실루엣 등). 여러 개 가능
#   --haze r,g,b,k: 색을 (r,g,b) 쪽으로 k(0~1)만큼 섞는다. 먼 층을 배경 벽 색에 묻어 발판처럼 안 보이게
#   --max-bright: 최댓값 채널이 n 이상인 칸을 지운다 (원본 기준, 다른 처리보다 먼저). Pixen이 투명 띠 뒤를
#               옅은 벽으로 꽉 채웠을 때 어두운 실루엣만 남기는 용도
#   --crop-y: 원본에서 이 세로 범위만 쓴다 (y0 이상 y1 미만)
#   --seamless: 좌우로 이어 붙일 수 있게 만든다. 전부 투명한 세로줄이 있으면 가장 넓은 빈 구간 가운데에서
#               돌려 붙이고(그림 그대로), 없으면 좌우 반전본을 오른쪽에 붙인다(가로 2배)
import argparse
import colorsys
import sys

from PIL import Image


def keep_edge(im, edge):
    w, h = im.size
    px = im.load()
    y0 = 0 if edge == 'top' else h - 1
    seen = set()
    stack = [(x, y0) for x in range(w) if px[x, y0][3]]
    while stack:
        x, y = stack.pop()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h) or not px[x, y][3]:
            continue
        seen.add((x, y))
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    op = out.load()
    for x, y in seen:
        op[x, y] = px[x, y]
    return out


def make_seamless(im):
    w, h = im.size
    a = im.getchannel('A')
    empty = [all(a.getpixel((x, y)) == 0 for y in range(h)) for x in range(w)]
    best, start = (0, 0), None
    for x in range(w + 1):
        if x < w and empty[x]:
            start = x if start is None else start
        elif start is not None:
            best = max(best, (x - start, start))
            start = None
    if best[0] > 0:
        cut = best[1] + best[0] // 2
        out = Image.new('RGBA', im.size)
        out.paste(im.crop((cut, 0, w, h)), (0, 0))
        out.paste(im.crop((0, 0, cut, h)), (w - cut, 0))
        print(f'  이음새: 빈 세로줄 {best[0]}칸 가운데(x={cut})에서 돌려 붙임')
        return out
    out = Image.new('RGBA', (w * 2, h))
    out.paste(im, (0, 0))
    out.paste(im.transpose(Image.FLIP_LEFT_RIGHT), (w, 0))
    print('  이음새: 빈 세로줄이 없어 좌우 반전본을 붙임 (가로 2배)')
    return out


def tone(im, dim, desat, haze=None):
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if not a:
                continue
            hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            r2, g2, b2 = colorsys.hsv_to_rgb(hh, s * (1 - desat), v * dim)
            c = [r2 * 255, g2 * 255, b2 * 255]
            if haze:
                c = [v + (hv - v) * haze[3] for v, hv in zip(c, haze[:3])]
            px[x, y] = (*(round(v) for v in c), a)
    return im


def report(im):
    # 흰빛·붉은빛이 넓게 있으면 경고 (14.5: 흰색·빨간색은 예고 전용)
    data = [p for p in getattr(im, 'get_flattened_data', im.getdata)() if p[3]]
    n = max(1, len(data))
    white = sum(1 for r, g, b, a in data if min(r, g, b) >= 200) / n
    red = sum(1 for r, g, b, a in data if r >= 170 and r - max(g, b) >= 80) / n
    avg = sum(max(p[:3]) for p in data) / n
    print(f'  크기 {im.size}, 평균 밝기(최댓값 채널) {avg:.0f}, 흰빛 {white:.1%}, 붉은빛 {red:.1%}')
    if white > 0.01 or red > 0.01:
        print('  경고: 흰빛/붉은빛이 1%를 넘음 — 다시 뽑거나 --dim/--desat을 올린다')


def main():
    sys.stdout.reconfigure(encoding='utf-8')   # Windows 콘솔에서 한글이 깨지지 않게
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('src')
    ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--dim', type=float, default=1.0)
    ap.add_argument('--desat', type=float, default=0.0)
    ap.add_argument('--haze')
    ap.add_argument('--keep-edge', choices=['top', 'bottom'])
    ap.add_argument('--erase', nargs='*', default=[])
    ap.add_argument('--crop-y')
    ap.add_argument('--seamless', action='store_true')
    ap.add_argument('--max-bright', type=int)
    args = ap.parse_args()

    im = Image.open(args.src).convert('RGBA')
    if args.max_bright is not None:
        im.putdata([p if max(p[:3]) < args.max_bright else (0, 0, 0, 0)
                    for p in getattr(im, 'get_flattened_data', im.getdata)()])
    for box in args.erase:
        x, y, w, h = map(int, box.split(','))
        im.paste((0, 0, 0, 0), (x, y, x + w, y + h))
    if args.crop_y:
        y0, y1 = map(int, args.crop_y.split(','))
        im = im.crop((0, y0, im.width, y1))
    if args.keep_edge:
        im = keep_edge(im, args.keep_edge)
    if args.seamless:
        im = make_seamless(im)
    haze = [float(v) for v in args.haze.split(',')] if args.haze else None
    im = tone(im, args.dim, args.desat, haze)
    im = im.resize((im.width * args.scale, im.height * args.scale), Image.NEAREST)
    im.save(args.out)
    print(args.out)
    report(im)


if __name__ == '__main__':
    main()
