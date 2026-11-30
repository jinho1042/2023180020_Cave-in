import json
import os

from pico2d import *

import config
import game_framework
from systems import sound, world
from ui import font

# 엔딩 · 크레딧 · 통계 (T60, 2.4). 게임오버 화면은 없다 (사망은 안전지대 부활)
# script.finish_ending이 set_ending()으로 채운 뒤 change_mode한다
# 'story'(엔딩 그림 + 글, 페이지 넘김) → 'credits'(위로 올라감) → 'stats'(통계) → 타이틀
# 엔딩 글: data/dialog/ending_<seal|open>.json {title, pages, miners_pages}. 실종 광부를 모두 구했으면 miners_pages를 덧붙이고
#   엔딩 그림에 광부들이 함께 선다. 크레딧 글: data/dialog/credits.json {lines}
# 통계: 플레이 시간, 사망, 질식, 기절, 패링, 잃은 광석, 수집률 % (분모 config.COLLECTION_TOTALS)

DIALOG_PATH = os.path.join(os.path.dirname(__file__), '..', config.DIALOG_DIR)
NEXT_KEYS = (SDLK_z, SDLK_x, SDLK_UP, SDLK_RETURN, SDLK_SPACE)
WIDE_CHAR = 0x2FFF   # 이 코드값보다 큰 글자(한글 등)는 글자 크기만큼, 나머지는 SIGN narrow 비율로 폭을 어림한다

ending = 'seal'      # 'seal' | 'open'
stats = {}           # 13.6 stats 복사
play_time = 0.0
rate = 0             # 수집률 (%)
miners = 0           # 구한 실종 광부 수
all_miners = False   # 실종 광부를 모두 구했는가 (2.4 함께 나오는 장면)

phase = 'story'      # 'story' | 'credits' | 'stats'
page = 0
scroll = 0.0         # 크레딧이 올라간 거리 (px)
fast = False         # 키를 누르고 있으면 크레딧이 빨라진다
story = None         # 엔딩 글 데이터
credits = None


def load(name):
    path = os.path.join(DIALOG_PATH, f'{name}.json')
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def localized(data, key):
    # 한글 폰트가 없으면 <key>_en
    if not font.has_korean() and f'{key}_en' in data:
        return data[f'{key}_en']
    return data.get(key, [])


def ore_vein_gids():
    # 모든 방 JSON의 광맥벽 영구 id (희귀 광석 1개씩, 12.7)
    gids = set()
    for room_id, path in world.room_paths.items():
        with open(path, encoding='utf-8') as f:
            data = json.load(f)
        gids.update(f'{room_id}:{b[5]}' for b in data.get('breakables', []) if b[4] == 'ore_vein')
    return gids


def collection_rate(state):
    # 수집률 (%): 종류별로 모은 수(분모를 넘지 않게)를 더해 12.7 '총' 표 합으로 나눈다
    # 희귀 광석 = 방에서 주운 것(collected 'rare_ore*') + 상점(collected 'shop_rare_ore*') + 부순 광맥벽
    totals = config.COLLECTION_TOTALS[config.SCOPE]
    rare = sum(1 for c in state.collected if c.startswith('rare_ore') or c.startswith('shop_rare_ore'))
    rare += len(state.broken & ore_vein_gids())
    got = dict(rare_ore=rare, engraving=len(state.player.engravings_owned), miner=len(state.miners_rescued),
               map_stone=len(state.map_stones),
               tablet=sum(1 for c in state.collected if c.startswith(config.TABLET_READ_PREFIX)))
    have = sum(min(got[k], totals[k]) for k in totals)
    return int(100 * have / sum(totals.values()))


def set_ending(kind, state, time):
    global ending, stats, play_time, rate, miners, all_miners
    ending = kind
    stats = dict(state.stats)
    play_time = time
    rate = collection_rate(state)
    miners = len(state.miners_rescued)
    all_miners = miners >= config.COLLECTION_TOTALS[config.SCOPE]['miner']


def init():
    global phase, page, scroll, fast, story, credits
    phase, page, scroll, fast = 'story', 0, 0.0, False
    story = load(f'ending_{ending}')
    credits = load('credits')
    sound.stop_music()


def finish():
    global story, credits
    story = None
    credits = None


def pages():
    result = list(localized(story, 'pages'))
    if all_miners:
        result += localized(story, 'miners_pages')
    return result


def credit_lines():
    return localized(credits, 'lines')


def advance():
    global phase, page
    if phase == 'story':
        if page + 1 < len(pages()):
            page += 1
            sound.play('cursor')
        else:
            phase = 'credits'
            sound.play('select')
    elif phase == 'credits':
        phase = 'stats'
        sound.play('select')
    else:
        sound.play('select')
        from modes import title_mode
        game_framework.change_mode(title_mode)


def handle_events():
    global fast
    for e in get_events():
        if e.type == SDL_QUIT:
            game_framework.quit()
        elif e.type == SDL_KEYUP:
            fast = False
        elif e.type != SDL_KEYDOWN:
            continue
        elif phase == 'credits' and e.key not in (SDLK_ESCAPE, SDLK_RETURN):
            fast = True   # 크레딧은 누르고 있으면 빨리, Enter·Esc는 건너뛰기
        elif e.key in NEXT_KEYS or e.key == SDLK_ESCAPE:
            advance()


def update():
    global scroll, phase
    if phase != 'credits':
        return
    spec = config.RESULT
    scroll += spec['credits_speed'] * (spec['credits_fast'] if fast else 1) * game_framework.frame_time
    if scroll > config.SCREEN_H + len(credit_lines()) * spec['credits_gap']:
        phase = 'stats'


# ---------- 그리기 ----------

def text_width(label, size):
    narrow = config.SIGN['narrow']
    return sum(size if ord(c) > WIDE_CHAR else size * narrow for c in label)


def draw_centered(f, size, y, label, color):
    f.draw(config.SCREEN_W / 2 - text_width(label, size) / 2, y, label, color)


def draw_figure(x, color):
    # 광부 도형 (14.5): 몸 사각형 + 헬멧 랜턴
    spec = config.RESULT
    w, h, ground = spec['figure_w'], spec['figure_h'], spec['ground_y']
    draw_rectangle(x - w / 2, ground, x + w / 2, ground + h, *color, filled=True)
    draw_rectangle(x - w / 6, ground + h, x + w / 6, ground + h + w / 3, *config.COLOR_NPC_LAMP, filled=True)


def draw_picture():
    # 지상: 하늘(봉인 = 밤, 개방 = 낮) + 땅 + 주인공. 봉인은 보름과 구한 광부들, 개방은 모두 구했을 때만 광부들
    spec = config.RESULT
    draw_rectangle(0, 0, config.SCREEN_W, config.SCREEN_H, *config.COLOR_ENDING_SKY[ending], filled=True)
    draw_rectangle(0, 0, config.SCREEN_W, spec['ground_y'], *config.COLOR_ENDING_GROUND, filled=True)
    cx = config.SCREEN_W / 2
    draw_figure(cx, config.COLOR_ENDING_PLAYER)
    others = 0
    if ending == 'seal':
        others = 1 + miners
    elif all_miners:
        others = miners
    for i in range(others):
        side = 1 if i % 2 == 0 else -1
        x = cx + side * spec['figure_gap'] * (i // 2 + 1)
        color = config.COLOR_NPC.get('borum') if ending == 'seal' and i == 0 else config.COLOR_ENDING_MINER
        draw_figure(x, color)


def draw_story():
    draw_picture()
    title_font, text_font = font.get(config.FONT_SIZE_TITLE), font.get(config.FONT_SIZE_TEXT)
    if not text_font:
        return
    spec = config.RESULT
    title = font.text(story.get('title', ''), story.get('title_en', story.get('title', '')))
    if title_font:
        draw_centered(title_font, config.FONT_SIZE_TITLE, config.SCREEN_H - spec['line_h'] * 2, title,
                      config.COLOR_ENDING_TITLE)
    lines = pages()[page] if pages() else []
    for i, line in enumerate(lines):
        draw_centered(text_font, config.FONT_SIZE_TEXT, spec['story_y'] - i * spec['line_h'], line, config.COLOR_TEXT)
    hint = f'{page + 1}/{len(pages())}   ' + font.text('X : 다음', 'X : Next')
    text_font.draw(config.SCREEN_W - text_width(hint, config.FONT_SIZE_TEXT) - spec['line_h'],
                   spec['ground_y'] / 2, hint, config.COLOR_TEXT_DIM)


def draw_credits():
    text_font = font.get(config.FONT_SIZE_TEXT)
    if not text_font:
        return
    gap = config.RESULT['credits_gap']
    for i, line in enumerate(credit_lines()):
        y = scroll - i * gap
        if 0 <= y <= config.SCREEN_H and line:
            color = config.COLOR_ENDING_TITLE if i == 0 else config.COLOR_TEXT
            draw_centered(text_font, config.FONT_SIZE_TEXT, y, line, color)


def stat_lines():
    hours, rest = divmod(int(play_time), 3600)
    minutes, seconds = divmod(rest, 60)
    return [
        (font.text('플레이 시간', 'Play time'), f'{hours}:{minutes:02d}:{seconds:02d}'),
        (font.text('사망', 'Deaths'), str(stats.get('deaths', 0))),
        (font.text('질식', 'Suffocations'), str(stats.get('suffocations', 0))),
        (font.text('기절', 'Blackouts'), str(stats.get('blackouts', 0))),
        (font.text('패링', 'Parries'), str(stats.get('parries', 0))),
        (font.text('잃은 광석', 'Ore lost'), str(stats.get('ore_lost', 0))),
        (font.text('수집률', 'Collected'), f'{rate}%'),
    ]


def draw_stats():
    title_font, text_font = font.get(config.FONT_SIZE_TITLE), font.get(config.FONT_SIZE_TEXT)
    if not text_font:
        return
    spec = config.RESULT
    title = font.text(story.get('title', ''), story.get('title_en', story.get('title', '')))
    if title_font:
        draw_centered(title_font, config.FONT_SIZE_TITLE, config.SCREEN_H - spec['line_h'] * 2, title,
                      config.COLOR_ENDING_TITLE)
    x, y = spec['stats_x'], spec['stats_y']
    for label, value in stat_lines():
        text_font.draw(x, y, label, config.COLOR_TEXT_DIM)
        text_font.draw(config.SCREEN_W - x - text_width(value, config.FONT_SIZE_TEXT), y, value, config.COLOR_TEXT)
        y -= spec['line_h']
    draw_centered(text_font, config.FONT_SIZE_TEXT, y - spec['line_h'], font.text('X : 타이틀로', 'X : To title'),
                  config.COLOR_TEXT_DIM)


def draw():
    clear_canvas()
    if phase == 'story':
        draw_story()
    elif phase == 'credits':
        draw_credits()
    else:
        draw_stats()
    update_canvas()


def pause():
    pass


def resume():
    pass
