import config
import game_world
from objects.sprite import sprite_image
from systems import camera


class Npc:
    # NPC·석판 (2.5): objects의 ["npc", x, y, NPC id], ["tablet", x, y, 석판 id]. (x, y) = 아래쪽 중심
    # ["warning_tablet", x, y, 석판 id] = 경고·안내 석판. 모양·대화는 석판과 같고 수집품(12.7)으로 세지 않음 (18장 60번)
    # 가까이 서서 ↑를 누르면 대화 (play_mode.check_npcs → dialog_mode). 대사는 data/dialog/<id>.json
    # ["carver", x, y, id] = 새김터의 룬지기 오람. 말을 걸면 대화 대신 carver_mode.talk() (T43)
    # ["spring", x, y, id] = 숨샘 (2.4, T59). B6를 처치한 뒤에만 있다 (room.spring_objects). 대사 data/dialog/<id>.json
    #   대사 끝 선택지(봉인/개방)를 고르면 script.start_ending (T60, 2.4)
    # T39는 보름(상점)과 석판. 하르(T62)는 대사 har.json의 forge로 대장간 목록 (dialog_mode), 숫돌 첫 대사 har_whetstone(T64)
    # ["miner", x, y, 광부 id] = 실종 광부 (T61). 말을 걸면 대사(MINER_DIALOG) 뒤 구출 → 방에서 사라지고 보름 캠프에 선다
    #   구출한 광부는 room.build가 만들지 않는다. 캠프의 광부는 kind 'camp_miner' (말을 걸 수 없는 장식)
    def __init__(self, kind, x, y, npc_id):
        self.kind = kind          # 'npc' | 'tablet' | 'warning_tablet' | 'carver' | 'spring' | 'miner' | 'camp_miner'
        self.x, self.y = x, y
        self.id = npc_id
        if kind in ('tablet', 'warning_tablet'):
            self.w, self.h = config.TABLET_W, config.TABLET_H
        elif kind == 'spring':
            self.w, self.h = config.SPRING_W, config.SPRING_H
        else:
            self.w, self.h = config.NPC_W, config.NPC_H
        self.prompt = False       # 말 걸 수 있으면 머리 위에 ↑ 표시 (play_mode가 매 프레임 정함)

    def update(self):
        pass

    def dialog_id(self, state):
        if self.kind == 'miner':
            return config.MINER_DIALOG
        # 실종 광부 보상 (13.3, T61): 받을 보상이 있으면 보름이 먼저 보상을 건넨다 (대사 뒤 상점은 그대로)
        if self.id == 'borum':
            from systems import economy
            if economy.miner_rewards_due():
                return config.MINER_REWARD_DIALOG
        # 보름 힌트 (7.5): 숨의 룬 없이 숨막이 갱에서 HINT_FAIL_COUNT번 기절하면 바람 소리 이야기
        if (self.id == 'borum' and state.hint_fail_count >= config.HINT_FAIL_COUNT
                and not state.player.runes.get('breath', 0)):
            return 'borum_hint'
        # 하르 (13.3, T64): 수정 숫돌을 처음 가져가면 짧은 대사 뒤 곡괭이 강화 목록 (대사의 flag로 한 번만)
        if (self.id == 'har' and config.FORGE_PICKAXE_UNLOCK_FLAG in state.flags
                and config.FORGE_WHETSTONE_TALKED_FLAG not in state.flags):
            return 'har_whetstone'
        return self.id

    def can_talk(self, player):
        if self.kind == 'camp_miner' or not player.on_ground or player.is_locked():
            return False
        return abs(player.x - self.x) <= config.NPC_TALK_RADIUS and abs(player.y - self.y) <= self.h

    def draw(self):
        self.draw_prop()
        if self.kind in ('tablet', 'warning_tablet'):
            self.draw_tablet()
        elif self.kind == 'carver':
            self.draw_carver()
        elif self.kind == 'spring':
            self.draw_spring()
        elif self.kind in ('miner', 'camp_miner'):
            self.draw_miner()
        else:
            self.draw_npc()
        if self.prompt:
            self.draw_prompt(self.x, self.y + self.h + config.TALK_PROMPT_GAP)
        if game_world.show_hitbox:
            camera.draw_rect(*self.get_bb(), *config.COLOR_TALK_PROMPT)

    def draw_prop(self):
        # NPC 옆 소품 (새김터 작업대·보름 캠프·하르 대장간). 몸보다 먼저 그려 뒤에 놓는다. 그림이 없으면 안 그림
        prop = config.NPC_PROP.get(self.id) if self.kind in ('npc', 'carver') else None
        image = sprite_image(prop[0]) if prop else None
        if image is None:
            return
        k = config.TILE_SCALE
        sx, sy = camera.to_screen(self.x + prop[1] - image.w * k / 2, self.y)
        image.draw_to_origin(int(sx), int(sy), image.w * k, image.h * k)

    def draw_image(self, key):
        # 한 장 그림 (config.NPC_IMAGE). 있으면 True
        path = config.NPC_IMAGE.get(key)
        image = sprite_image(path) if path else None
        if image is None:
            return False
        cell = config.NPC_IMAGE_CELL
        sx, sy = camera.to_screen(self.x, self.y)
        image.draw(round(sx), round(sy) + cell // 2, cell, cell)
        return True

    def draw_npc(self):
        # 몸 사각형 + 헬멧 랜턴 (14.5 도형 규칙의 광부 모양)
        if self.draw_image(self.id):
            return
        l, b, r, t = self.get_bb()
        camera.draw_rect(l, b, r, t, *config.COLOR_NPC.get(self.id, config.COLOR_NPC_DEFAULT), filled=True)
        lamp = config.NPC_LAMP / 2
        camera.draw_rect(self.x - lamp, t, self.x + lamp, t + config.NPC_LAMP, *config.COLOR_NPC_LAMP, filled=True)

    def draw_miner(self):
        # 실종 광부: 광부 모양이지만 랜턴이 꺼져 있다. 구출 전에는 주저앉아 있다 (키 절반)
        if self.draw_image('miner'):
            return
        l, b, r, t = self.get_bb()
        if self.kind == 'miner':
            t = b + self.h / 2
        camera.draw_rect(l, b, r, t, *config.COLOR_MINER, filled=True)
        lamp = config.NPC_LAMP / 2
        lamp_color = config.COLOR_NPC_LAMP if self.kind == 'camp_miner' else config.COLOR_MINER_LAMP
        camera.draw_rect(self.x - lamp, t, self.x + lamp, t + config.NPC_LAMP, *lamp_color, filled=True)

    def draw_carver(self):
        # 몸 절반이 돌이 된 룬지기 (2.5): 아래 절반은 돌 색, 위는 몸 색
        if self.draw_image(self.id):
            return
        l, b, r, t = self.get_bb()
        mid = (b + t) / 2
        camera.draw_rect(l, b, r, mid, *config.COLOR_CARVER_STONE, filled=True)
        camera.draw_rect(l, mid, r, t, *config.COLOR_NPC.get(self.id, config.COLOR_NPC_DEFAULT), filled=True)

    def draw_spring(self):
        # 숨샘: 바닥의 얕은 샘 + 위로 솟는 공기 줄 세 개
        l, b, r, t = self.get_bb()
        image = sprite_image(config.SPRING_IMAGE)
        if image is None:
            camera.draw_rect(l, b, r, b + self.h / 3, *config.COLOR_SPRING, filled=True)
        else:
            # 수반 그림 (아래쪽 가운데 기준, 배경과 같은 픽셀 크기로 TILE_SCALE배)
            k = config.TILE_SCALE
            sx, sy = camera.to_screen(self.x - image.w * k / 2, b)
            image.draw_to_origin(int(sx), int(sy), image.w * k, image.h * k)
        for i in (1, 2, 3):
            x = l + self.w * i / 4
            camera.draw_rect(x - 2, b + self.h / 3, x + 2, t + self.h * (i % 2), *config.COLOR_BREATH_REFILL, filled=True)

    def draw_tablet(self):
        # 돌판 + 가운데 룬 문양 줄 (그림이 없을 때)
        l, b, r, t = self.get_bb()
        image = sprite_image(config.TABLET_IMAGE)
        if image is not None:
            k = config.TILE_SCALE
            sx, sy = camera.to_screen(self.x - image.w * k / 2, b)
            image.draw_to_origin(int(sx), int(sy), image.w * k, image.h * k)
            return
        camera.draw_rect(l, b, r, t, *config.COLOR_TABLET, filled=True)
        pad = self.w / 4
        for i in range(3):
            y = t - pad - i * pad
            camera.draw_rect(l + pad, y - 2, r - pad, y + 2, *config.COLOR_TABLET_RUNE, filled=True)

    def draw_prompt(self, cx, y):
        # ↑ 화살표 (가로줄 쌓기 삼각형 + 막대)
        size = config.TALK_PROMPT_SIZE
        color = config.COLOR_TALK_PROMPT
        camera.draw_rect(cx - size / 6, y, cx + size / 6, y + size, *color, filled=True)
        for i in range(0, int(size), 3):
            half = size / 2 * (1 - i / size)
            camera.draw_rect(cx - half, y + size + i, cx + half, y + size + i + 3, *color, filled=True)

    def get_bb(self):
        return self.x - self.w / 2, self.y, self.x + self.w / 2, self.y + self.h

    def handle_collision(self, group, other):
        pass
