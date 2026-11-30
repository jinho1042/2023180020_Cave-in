import json
import os
import random

import config
from objects.air_vent import AirVent
from objects.bosses.crystal_archsage import CrystalArchsage
from objects.bosses.fallen_king import FallenKing
from objects.bosses.first_miner import FirstMiner
from objects.bosses.moss_warden import MossWarden
from objects.bosses.rockshell_borer import RockshellBorer
from objects.bosses.scythe_sovereign import ScytheSovereign
from objects.bosses.temple_colossus import TempleColossus
from objects.breath_zone import BreathGate, BreathZone
from objects import enemy_base
from objects.breakable import Breakable
from objects.enemies.bat import Bat
from objects.enemies.crawler import Crawler
from objects.enemies.elites import ShellCaptain, TempleGolem
from objects.enemies.crystal_sage import CrystalSage
from objects.enemies.crystal_sprite import CrystalSprite
from objects.enemies.leech import Leech
from objects.enemies.ruin_golem import RuinGolem
from objects.enemies.scythe_mantis import ScytheMantis
from objects.enemies.shadow_stalker import ShadowStalker
from objects.enemies.shell_warrior import ShellWarrior
from objects.enemies.spore_shroom import SporeShroom
from objects.enemies.thorn_flower import ThornFlower
from objects.enemies.vine_lurker import VineLurker
from objects.exit_zone import ExitZone
from objects.gate import Gate
from objects.hazard import BoltTarget, BoltTrap, Hazard, Rockfall, ThornVine
from objects.npc import Npc
from objects.item import ItemPickup
from objects.platform import Platform
from objects.safe_zone import SafeZone
from objects.switch import Switch
from objects.training_statue import TrainingStatue

# spawns의 이름 → 적 클래스 (10.2)
ENEMY_TYPES = {'crawler': Crawler, 'bat': Bat, 'shell_warrior': ShellWarrior, 'thorn_flower': ThornFlower,
               'spore_shroom': SporeShroom, 'vine_lurker': VineLurker,
               'crystal_sprite': CrystalSprite, 'crystal_sage': CrystalSage,
               'leech': Leech, 'ruin_golem': RuinGolem,
               'scythe_mantis': ScytheMantis, 'shadow_stalker': ShadowStalker}
# 보스 (11.4): 방 JSON boss 값 = 키. 보스 자리는 spawns에 같은 이름으로 둔다 ([종류, x, y])
BOSS_TYPES = {'borer': RockshellBorer, 'moss_warden': MossWarden, 'archsage': CrystalArchsage,
              'colossus': TempleColossus, 'scythe': ScytheSovereign, 'king': FallenKing,
              'first_miner': FirstMiner}
# 정예 (10.4): objects ["elite", x, y, 종류, id]
ELITE_TYPES = {'shell_captain': ShellCaptain, 'temple_golem': TempleGolem}
ITEMS_PATH = os.path.join(os.path.dirname(__file__), '..', config.ITEMS_PATH)
with open(ITEMS_PATH, encoding='utf-8') as _f:
    ITEM_KINDS = {k: v['kind'] for k, v in json.load(_f).items()}   # 아이템 id → kind (방 item 객체, T61)
ARENA_ZONE_ID = 'arena'   # 처치 후 아레나 전체를 덮는 안전지대 id (앉는 자리 없음, 11.2)


def apply_rune_variant(data):
    # rune_variants: {룬 이름: {필드: [항목, ...]}}. config.R6_GATE_RUNE과 같은 룬의 항목을 같은 필드에 덧붙인다
    # R6 통로 앞 방(R6_01)의 장애물이 범위에 따라 다르다 (T57: 완전판 그림자 장막 / 목표판 돌파 구덩이)
    # tools/validate_rooms.py도 같은 규칙으로 읽는다
    # dict 필드(lockdown 등)는 덧붙이지 않고 그 값으로 둔다 (T66: R6_01 잠금 전투방은 완전판 돌다리 위에만)
    for field, items in data.get('rune_variants', {}).get(config.R6_GATE_RUNE, {}).items():
        data[field] = items if isinstance(items, dict) else data.get(field, []) + items
    return data


class Room:
    # 방 JSON v3 (12.5) 하나를 읽어 지형·출구 객체와 배치 정보를 보관한다. 방 파일 찾기는 systems/world.py
    # [v2] 템플릿(id 대신 name, exits 없음)도 읽는다. 보스방을 F4로 시험하는 용도 (T45에서 v3로 옮김)
    def __init__(self, path):
        with open(path, encoding='utf-8') as f:
            data = apply_rune_variant(json.load(f))
        self.id = data.get('id') or data['name']
        self.region = data.get('region')
        # size: [가로, 세로] 화면 수. 방 크기 = size × (SCREEN_W, SCREEN_H), 월드 좌표는 방 좌하단 = (0, 0)
        self.size = tuple(data.get('size', (1, 1)))
        self.width = self.size[0] * config.SCREEN_W
        self.height = self.size[1] * config.SCREEN_H
        self.platforms = [Platform(*p) for p in data['platforms']]
        self.exits = [ExitZone(e, self.width, self.height) for e in data.get('exits', [])]
        # 일반 적은 저장하지 않고 방을 불러올 때마다 spawns대로 다시 만든다 (5.6). [v2] spawn_sets면 하나를 고른다
        spawn_sets = data.get('spawn_sets') or [data.get('spawns', [])]
        self.spawns = random.choice(spawn_sets)
        # safe_points: 환경 피해 뒤 돌아올 지점 [x, y] (6.8, 12.5). 없으면 플레이어가 오래 서 있던 바닥
        self.safe_points = [tuple(p) for p in data.get('safe_points', [])]
        # [v2] player_start. v3 방은 출구로 들어오고, 워프는 safe_points[0] → 첫 출구 순으로 자리를 고른다
        self.player_start = tuple(data['player_start']) if 'player_start' in data else None
        # 나머지 12.5 필드. 기믹 객체는 build()가 만든다 (T35~). 아직 객체가 없는 필드는 배치 정보만 보관한다
        self.map_cell = tuple(data.get('map_cell', (0, 0)))
        self.music = data.get('music')
        self.air = data.get('air')
        self.hub = data.get('hub', False)
        self.boss = data.get('boss')
        # breath_gates: (x, y, w, h, 게이트 id, 요구 숨 Lv). 방 전체를 덮는다 (7.3)
        self.breath_gates = [tuple(g) for g in data.get('breath_gates', [])]
        # gates: (x, y, w, h, 종류, id, 속성 dict). 속성(open_from, to_hub)은 선택이라 없으면 빈 dict
        self.gates = [tuple(g[:6]) + (dict(g[6]) if len(g) > 6 else {},) for g in data.get('gates', [])]
        # lockdown: 잠금 전투방 {id, waves: [[[종류, x, y], ...], ...], reward_ore?} (T66, systems/script.py Lockdown)
        self.lockdown = data.get('lockdown')
        # B6 아레나 (T59, 11.4): collapse_floor [x, y, w, h] = P3에서 무너지는 바닥 (완전판은 처치 뒤에도 없음),
        # after_boss_platforms [[x, y, w, h, 종류], ...] = 보스를 처치한 뒤에만 있는 발판 (구덩이에서 올라오는 길)
        self.collapse_floor = data.get('collapse_floor')
        self.after_boss_platforms = data.get('after_boss_platforms', [])
        for field in ('hazards', 'water', 'breath_zones', 'safe_zones', 'air_vents', 'breakables',
                      'switches', 'objects', 'triggers'):
            setattr(self, field, [tuple(item) for item in data.get(field, [])])

    def build(self, state):
        # 기믹 객체를 만든다 (12.6). 부서진 벽·열린 문은 만들지 않는다 (5.6)
        defeated = self.boss_defeated(state)
        self.collapse_platform = None
        if self.collapse_floor and not (defeated and config.SCOPE == 'full'):
            self.collapse_platform = Platform(*self.collapse_floor, 'solid')
            self.platforms.append(self.collapse_platform)
        if defeated:
            self.platforms += [Platform(*p) for p in self.after_boss_platforms]
        # 닫힌 문·부서지기 전 벽은 terrain에 넣어 플레이어·적·투사체가 지형처럼 부딪힌다
        bolt_traps = [BoltTrap(*h, self.platforms, self.width) for h in self.hazards if h[4] in BoltTrap.KINDS]
        # 가시 덩굴벽은 함정이면서 지형 (아래 terrain에도 넣는다, T65)
        thorn_vines = [ThornVine(*h) for h in self.hazards if h[4] in ThornVine.KINDS]
        self.hazard_objects = ([Hazard(*h) for h in self.hazards if h[4] in Hazard.KINDS]
                               + [Rockfall(*h) for h in self.hazards if h[4] in Rockfall.KINDS] + bolt_traps
                               + thorn_vines)
        breakables = [Breakable(self.id, *b, state) for b in self.breakables
                      if b[4] in Breakable.KINDS and f'{self.id}:{b[5]}' not in state.broken
                      and not (b[4] == 'ore_vein' and config.SCOPE == 'minimum')]   # 최소판은 곡괭이 Lv1 고정 (12.7)
        gates = {g[5]: Gate(self.id, *g, state) for g in self.gates
                 if g[4] in Gate.KINDS and f'{self.id}:{g[5]}' not in state.opened}
        switches = [Switch(self.id, *s, gates.get(s[4]), state) for s in self.switches if s[2] in Switch.KINDS]
        # 수정 스위치는 몸을 막는 지형이고 반사탄을 받는다 (play_mode가 투사체 충돌 그룹에 넣는다, T50)
        self.crystal_switches = [s for s in switches if s.type == 'crystal']
        # 보스를 처치한 아레나는 전체가 영구 안전지대 (11.2). 앉는 자리는 없어 저장·부활 지점은 아니다
        if self.boss_defeated(state) and not self.zone_floor(ARENA_ZONE_ID):
            self.safe_zones.append(self.arena_zone())
        self.safe_zone_objects = [SafeZone(self.id, *z, self.seat_of(z[4]), state) for z in self.safe_zones]
        # 숨 (7.2): 배율 영역 + water(자동으로 water 배율), 숨 게이트, 숨구멍
        self.breath_zone_objects = ([BreathZone(*z) for z in self.breath_zones]
                                    + [BreathZone(*w[:4], 'water') for w in self.water])
        self.breath_gate_objects = [BreathGate(*g) for g in self.breath_gates]
        self.air_vent_objects = [AirVent(self.id, *v, self.region) for v in self.air_vents]
        # NPC·석판·룬지기 (2.5): ↑로 말 걸기. 지형이 아니라 곡괭이에도 맞지 않는다
        self.npc_objects = [Npc(*o[:4]) for o in self.objects if o[0] in ('npc', 'tablet', 'warning_tablet', 'carver')]
        # 실종 광부 (T61): 구출 전에만 그 자리에. 구출한 광부는 보름 캠프(MINER_CAMP.room)에 차례로 선다
        self.npc_objects += [Npc(*o[:4]) for o in self.objects
                             if o[0] == 'miner' and o[3] not in state.miners_rescued]
        if self.id == config.MINER_CAMP['room']:
            self.npc_objects += self.camp_miners(state)
        # 방 아이템 (T61, 12.5): 주운 것(collected)은 만들지 않는다. items.json에 없는 id는 검증 스크립트가 잡는다
        self.item_objects = [ItemPickup(o[1], o[2], o[3], ITEM_KINDS.get(o[3])) for o in self.objects
                             if o[0] == 'item' and o[3] not in state.collected]
        # 숨샘 (2.4, T59): 보스를 처치한 뒤에만 (처치 순간에는 reveal_springs)
        if defeated:
            self.npc_objects += self.spring_objects()
        # 연습 석상 (9.5): 부서진 것은 만들지 않는다. 적 목록에 넣어 패링 판정을 쓴다 (spawn_enemies)
        self.statues = [(o[1], o[2], o[3]) for o in self.objects
                        if o[0] == 'statue' and f'{self.id}:{o[3]}' not in state.broken]
        self.state = state
        self.arena_gates = [g for g in gates.values() if g.type == 'arena']
        self.seal_gates = [g for g in gates.values() if g.type == 'seal']   # 봉인문 (T57, play_mode.check_seals)
        self.terrain = self.platforms + breakables + list(gates.values()) + thorn_vines + self.crystal_switches
        for trap in bolt_traps:
            trap.platforms = self.terrain   # 쇠뇌 화살은 닫힌 문·벽에도 부딪힌다
        # 곡괭이에 맞는 기믹 전부 (combat.hit_gimmicks)
        self.gimmicks = self.hazard_objects + breakables + list(gates.values()) + switches

    def boss_defeated(self, state):
        return bool(self.boss) and self.boss in state.bosses_defeated

    def arena_zone(self):
        return 0, 0, self.width, self.height, ARENA_ZONE_ID

    def release_air(self, state):
        # 보스를 처치한 순간: 아레나가 공기가 있는 곳이 된다. 새 안전지대 객체를 돌려준다 (play_mode가 월드에 넣음)
        self.safe_zones.append(self.arena_zone())
        zone = SafeZone(self.id, *self.arena_zone(), None, state)
        self.safe_zone_objects.append(zone)
        enemy_base.set_safe_zones(z.get_bb() for z in self.safe_zone_objects)
        return zone

    def camp_miners(self, state):
        camp = config.MINER_CAMP
        return [Npc('camp_miner', camp['x'] + i * camp['gap'], camp['y'], mid)
                for i, mid in enumerate(sorted(state.miners_rescued))]

    def spring_objects(self):
        return [Npc(*o[:4]) for o in self.objects if o[0] == 'spring']

    def reveal_springs(self):
        # 보스를 처치한 순간 숨샘이 드러난다. 새 객체를 돌려준다 (play_mode가 월드에 넣음)
        springs = self.spring_objects()
        self.npc_objects += springs
        return springs

    def seat_of(self, zone_id):
        # objects의 ["seat", x, y, 안전지대 id] → (x, y). 없으면 None
        return next(((o[1], o[2]) for o in self.objects if o[0] == 'seat' and o[3] == zone_id), None)

    def zone_floor(self, zone_id):
        # 안전지대 영역 바닥 가운데 (기절 복귀, 7.3). 없는 id면 None
        zone = next((z for z in self.safe_zones if z[4] == zone_id), None)
        return (zone[0] + zone[2] / 2, zone[1]) if zone else None

    def seat_spot(self, zone_id):
        # 이어하기·부활 자리: 앉는 자리, 없으면 안전지대 바닥 가운데. zone_id가 None이거나 없는 id면 None
        zone = next((z for z in self.safe_zones if z[4] == zone_id), None)
        if zone is None:
            return None
        x, y, w, h = zone[:4]
        return self.seat_of(zone_id) or (x + w / 2, y)

    def exit(self, exit_id):
        return next(e for e in self.exits if e.id == exit_id)

    def spawn_enemies(self, player):
        # 일반 적은 안전지대 영역에 들어오지 않는다 (10.1)
        enemy_base.set_safe_zones(z.get_bb() for z in self.safe_zone_objects)
        enemies = self.make_enemies(self.spawns, player)
        if not self.boss_defeated(self.state):
            enemies += [BOSS_TYPES[kind](x, y, player, self.terrain) for kind, x, y in self.spawns
                        if kind in BOSS_TYPES]
        statues = [TrainingStatue(self.id, x, y, sid, player, self.terrain, self.state) for x, y, sid in self.statues]
        return enemies + self.spawn_elites(player) + statues + self.spawn_targets(player)

    def make_enemies(self, spawns, player):
        # [종류, x, y] 목록 → 일반 적 (spawns, 잠금 전투방 웨이브)
        enemies = [ENEMY_TYPES[kind](x, y, player, self.terrain) for kind, x, y in spawns if kind in ENEMY_TYPES]
        for e in enemies:
            if hasattr(e, 'set_water'):
                e.set_water(self.water)   # 독 거머리는 자기 물 영역 안에서만 (10.3)
        return enemies

    def spawn_elites(self, player):
        # 정예는 한 번 처치하면 다시 나오지 않는다 (10.4, elites_defeated에 '방 id:정예 id')
        result = []
        for o in self.objects:
            if o[0] != 'elite' or o[3] not in ELITE_TYPES:
                continue
            gid = f'{self.id}:{o[4]}'
            if gid not in self.state.elites_defeated:
                result.append(ELITE_TYPES[o[3]](o[1], o[2], player, self.terrain, gid))
        return result

    def spawn_targets(self, player):
        # 쇠뇌 과녁 (9.5): 반사 해금 뒤, 부서지지 않은 것만. 해금 순간에는 play_mode가 다시 불러 넣는다
        if config.REFLECT_UNLOCK_FLAG not in self.state.flags:
            return []
        return [BoltTarget(self.id, o[1], o[2], o[3], player, self.terrain, self.state) for o in self.objects
                if o[0] == 'target' and f'{self.id}:{o[3]}' not in self.state.broken]
