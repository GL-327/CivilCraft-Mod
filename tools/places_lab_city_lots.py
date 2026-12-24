"""The ten large buildings on the lots of a lab city.

    python tools/places_lab_city_lots.py                  writes all of them to structures/
    python tools/places_lab_city_lots.py office yard      only these

Every lot is 56 wide and 48 deep with its front to the north. The firm that built them called everything a success, so each building shows one
thing that went wrong. In each lies one tool that is found nowhere else. The furniture says why it is there. What all of them are made of
is in places_lab_city.py.
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from craft import BACK, DIRS, check, whole  # noqa: E402
from places_lab_city import BARS, CAST, DARK, FONT, GREEN, LINING, OLIVE, PANES, PATINA, SKIN, City, stamp  # noqa: E402
from places_world import LAMP, ROOT  # noqa: E402

LORE = 'LORE: one of the large buildings of a lab city, a campus MFLUX left in one afternoon. '


class Lot(City):
    """One lot of the city: a building and the ground that goes with it."""

    def __init__(self, name, high, why):
        super().__init__('lab_city_' + name, (56, high, 48), LORE + why)

    def each(self, box, paint):
        """Asks paint(x, y, z) for every cell of a box. None leaves the cell alone."""
        x0, y0, z0, x1, y1, z1 = box
        for x in range(max(0, int(x0)), min(self.size[0] - 1, int(x1)) + 1):
            for y in range(max(0, int(y0)), min(self.size[1] - 1, int(y1)) + 1):
                for z in range(max(0, int(z0)), min(self.size[2] - 1, int(z1)) + 1):
                    block = paint(x, y, z)
                    if block:
                        self.set(x, y, z, block)
        return self

    def plan(self, x0, y, z0, rows, legend, soft=True, where=None):
        """Furniture from a floor plan: rows from north to south with a stroke between them, a letter for each cell. legend maps a letter to the blocks that stand there from the
        floor up, None among them leaves a cell alone. With soft nothing is overwritten, where(x, z) limits it."""
        for j, row in enumerate(rows.split('/')):
            for i, c in enumerate(row):
                for h, block in enumerate((legend.get(c) or ()) if not where or where(x0 + i, z0 + j) else ()):
                    if block and (not soft or self.empty(x0 + i, y + h, z0 + j)):
                        self.set(x0 + i, y + h, z0 + j, block)
        return self

    def guard(self, y, block, where, clear=()):
        """A railing on every edge of the floor whose blocks lie at y where somebody would fall more than two. where(x, z) limits it, clear lists cells that stay free."""
        out = []
        for (x, yy, z), role in self.b.grid.items():
            if yy == y and role != 'air' and where(x, z) and (x, z) not in clear and self.empty(x, y + 1, z) and whole(self.get(x, y, z)):
                if any(self.empty(x + dx, y, z + dz) and self.empty(x + dx, y - 1, z + dz) and self.empty(x + dx, y + 1, z + dz) for dx, dz in DIRS.values()):
                    out.append((x, z))
        for x, z in out:
            self.set(x, y + 1, z, block)
        return self

    def seats(self, wood, colour=None):
        """The letters every plan understands: n s e w a chair whose sitter looks that way, d a desk, D one with paper on it, L one with a candle, m one with a pot, t a small table,
        c a carpet, b and B shelves of books two and three high, k a barrel, K two of them, p a plant in a pot."""
        top = wood + '_slab[type=top]'
        out = {'d': (top,), 'D': (top, 'white_carpet'), 'L': (top, 'candle[candles=3,lit=true]'), 'm': (top, 'flower_pot'), 't': (wood + '_stairs[facing=north,half=top]',), 'b': ('bookshelf',) * 2, 'B': ('bookshelf',) * 3,
               'k': ('barrel[facing=up]',), 'K': ('barrel[facing=up]', 'barrel[facing=south]'), 'p': ('decorated_pot', OLIVE)}
        for c, way in zip('nsew', ('north', 'south', 'east', 'west')):
            out[c] = ('%s_stairs[facing=%s]' % (wood, BACK[way]),)
        if colour:
            out['c'] = (colour + '_carpet',)
        return out

    def wild(self, rim=2.4, soil=None, plants=0.45, front=True, keep=None):
        """The land of the lot, wherever nothing lies yet. It frays at the edges, so that the city's own ground shows there."""
        def lie(x, z):
            if soil:
                return soil
            a, b = self.noise(x, z, 0.33, 11), self.noise(x, z, 0.4, 23)
            return {'coarse_dirt': 3, 'rooted_dirt': 2, 'grass_block': 1} if a > 0.62 else {'moss_block': 5, 'grass_block': 2} if b > 0.45 else {'grass_block': 14, 'moss_block': 1}
        for x in range(56):
            for z in range(48):
                near = min(x, 55 - x, 47 - z, z + (3 if front else 0))
                if self.free(x, 0, z) and near + 2.6 * self.noise(x, z, 0.42, 5) + self.rng.random() * 1.2 > rim and (not keep or keep(x, z)):
                    self.set(x, 0, z, lie(x, z))
                    here = self.get(x, 0, z)
                    if self.free(x, 1, z) and here in ('grass_block', 'moss_block') and self.rng.random() < plants * (0.6 + 0.6 * self.noise(x, z, 0.6, 8)):
                        self.set(x, 1, z, {'short_grass': 9, 'fern': 3, 'bush': 1, 'azalea': 1, 'oxeye_daisy': 1, 'wildflowers': 1})
        # A bare cell with ground all round it would be a hole.
        for x in range(1, 55):
            for z in range(1, 47):
                if self.free(x, 0, z) and sum(not self.free(x + dx, 0, z + dz) for dx, dz in DIRS.values()) > 2:
                    self.set(x, 0, z, lie(x, z))
        return self

    def crumbs(self, most=3, spare=('orange_concrete',)):
        """Takes away small pieces that a hole left hanging in the air."""
        grid = {at: role for at, role in self.b.grid.items() if role != 'air'}
        seen = {at for at in grid if at[1] <= 0}
        todo = list(seen)
        sides = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))

        def flood(todo):
            got = list(todo)
            while todo:
                x, y, z = todo.pop()
                for dx, dy, dz in sides:
                    at = (x + dx, y + dy, z + dz)
                    if at in grid and at not in seen:
                        seen.add(at)
                        todo.append(at)
                        got.append(at)
            return got
        flood(todo)
        for at in sorted(grid):
            if at not in seen:
                seen.add(at)
                part = flood([at])
                if len(part) <= most and self.get(*at) not in spare:
                    for cell in part:
                        self.set(*cell, 'air')
        return self

    def rooted(self):
        """Gives every plant earth to stand in, so that none drops when something next to it changes. What stands on metal or wood goes."""
        soil = ('grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'moss_block', 'pale_moss_block', 'podzol', 'mud')
        plants = ('short_grass', 'fern', 'azalea', 'flowering_azalea', 'bush', 'firefly_bush', 'wildflowers', 'oxeye_daisy', 'allium', 'cornflower', 'azure_bluet', 'lily_of_the_valley', 'large_fern', 'tall_grass')
        for x, y, z in sorted(at for at, role in self.b.grid.items() if role not in (None, 'air') and at[1] > 0):
            here, under = (self.get(x, y, z) or '').split('[')[0], self.get(x, y - 1, z)
            if here in plants and under not in soil and not (under or '').startswith(here):
                if under in ('gravel', 'smooth_stone', 'andesite', 'polished_andesite', 'light_gray_concrete', 'smooth_quartz', 'gray_concrete', 'tuff', 'cobblestone'):
                    self.set(x, y - 1, z, 'coarse_dirt')
                else:
                    self.set(x, y, z, 'air')
                    if self.get(x, y + 1, z) and self.get(x, y + 1, z).split('[')[0] == here:
                        self.set(x, y + 1, z, 'air')
        return self

    def papers(self, cells, block='white_carpet'):
        """Sheets of paper that lie where the wind dropped them."""
        for x, y, z in cells:
            if self.empty(x, y, z) and not self.empty(x, y - 1, z) and (whole(self.get(x, y - 1, z)) or 'leaves' in self.get(x, y - 1, z)):
                self.set(x, y, z, block)
        return self

    def green(self, share=0.2, plants=0.4, on=('light_gray_concrete', 'smooth_stone', 'polished_andesite', 'andesite', 'white_concrete', 'polished_calcite', 'stone_bricks'), y=0):
        """What came up between the stones, over the whole lot."""
        return self.overgrow(0, 0, 55, 47, y, share, on, plants)

    def paved(self, x, z, seed=0):
        """The firm's paving: pale slabs with a course of darker ones every six."""
        return 'polished_andesite' if (x + seed) % 6 == 0 or z % 6 == 0 else self.pick(('pave', x // 2, z // 2, seed), {'light_gray_concrete': 4, 'smooth_stone': 2, 'andesite': 1})


def spun(x, z, cx, cz, deg):
    """The place of a cell in a frame turned to the right by deg round cx, cz: steps to the right and steps back."""
    a = math.radians(deg)
    dx, dz = x - cx, z - cz
    return dx * math.cos(a) + dz * math.sin(a), dz * math.cos(a) - dx * math.sin(a)


def bitmap(text):
    """Columns of a word in the five high letters, each a string of five bits from the top down."""
    out = []
    for c in text:
        rows = FONT[c]
        out += [''.join(r[i] for r in rows) for i in range(len(rows[0]))] + ['00000']
    return out[:-1]


# the office

# The ground floor is the office. The copier made the four floors over it, each one paler and each one a little more crooked.
MX, MZ, TWIST = 27.5, 24.5, 13
SHEETS = (
    {'plate': SKIN, 'edge': PATINA, 'floor': {'smooth_stone': 3, 'polished_andesite': 1}, 'ceil': 'white_concrete', 'fin': 'white_concrete', 'glass': PANES, 'sign': 'orange_concrete', 'rail': BARS, 'wood': 'spruce',
     'soft': 'orange', 'leaf': OLIVE, 'stem': 'stripped_oak_log[axis=y]', 'pot': 'terracotta', 'lamp': LAMP, 'panel': SKIN},
    {'plate': {'gray_concrete': 5, 'polished_deepslate': 1}, 'edge': 'black_concrete', 'floor': {'gray_concrete': 5, 'polished_deepslate': 1}, 'ceil': 'gray_concrete', 'fin': 'black_concrete',
     'glass': {'gray_stained_glass': 5, 'black_stained_glass': 1}, 'sign': 'black_concrete', 'rail': 'gray_stained_glass_pane', 'wood': 'black_concrete', 'soft': 'gray', 'leaf': 'gray_wool', 'stem': 'black_concrete',
     'pot': 'black_concrete', 'lamp': 'sea_lantern', 'panel': {'gray_concrete': 4, 'polished_deepslate': 1}},
    {'plate': {'light_gray_concrete': 4, 'stone': 2}, 'edge': 'andesite', 'floor': {'light_gray_concrete': 4, 'stone': 1}, 'ceil': 'light_gray_concrete', 'fin': 'light_gray_concrete',
     'glass': {'light_gray_stained_glass': 3, 'gray_stained_glass': 1}, 'sign': 'gray_concrete', 'rail': 'light_gray_stained_glass_pane', 'wood': 'light_gray_concrete', 'soft': 'light_gray', 'leaf': 'light_gray_wool',
     'stem': 'light_gray_concrete', 'pot': 'stone', 'lamp': 'sea_lantern', 'panel': {'light_gray_concrete': 3, 'stone': 1}},
    {'plate': {'polished_diorite': 5, 'calcite': 1, 'smooth_stone': 1}, 'edge': 'smooth_stone', 'floor': {'polished_diorite': 5, 'calcite': 1}, 'ceil': 'polished_diorite', 'fin': 'polished_diorite',
     'glass': {'light_gray_stained_glass': 1, 'white_stained_glass': 3}, 'sign': 'light_gray_wool', 'rail': 'white_stained_glass_pane', 'wood': 'polished_diorite', 'soft': 'white', 'leaf': 'pale_oak_leaves[persistent=true]',
     'stem': 'polished_diorite', 'pot': 'calcite', 'lamp': 'sea_lantern', 'panel': {'polished_diorite': 3, 'calcite': 1}},
    {'plate': {'white_wool': 4, 'snow_block': 1, 'white_concrete': 1}, 'edge': 'white_concrete', 'floor': {'white_concrete': 3, 'white_wool': 1}, 'ceil': 'white_wool', 'fin': 'white_wool',
     'glass': {'white_stained_glass': 2, 'glass': 3}, 'sign': 'snow_block', 'rail': 'white_stained_glass_pane', 'wood': 'white_concrete', 'soft': 'white', 'leaf': 'white_wool', 'stem': 'white_concrete', 'pot': 'white_concrete',
     'lamp': 'sea_lantern', 'panel': {'white_wool': 2, 'white_concrete': 1}})
# The last copy: where its middle has got to and how far it has turned.
LAST = (37.8, 17.4, 52)
HOLE = 5.1


def tipped(x, z):
    """How high somebody stands on the last copy. It has tipped over the edge of the pile, half a block every two and a half."""
    s = (x - 30) * 0.814 - (z - 22) * 0.581
    return round((34.6 - 0.2 * s) * 2) / 2


def office():
    k = Lot('office', 46, 'PURPOSE: the office of the campus. READS: a pile of five square floors. The lowest is the real one, white with copper edges and orange letters. The copier made the others from '
            'it. Each is a shade paler than the one below and turned a little further. The last has slid half off the pile. All of them carry the same letters over the front. PLACE: the door is '
            'in the north. A hole goes up through all floors with a tree at the bottom where the rain comes in. One flight of stairs goes from each floor to the next.')
    for i in range(4):
        office_floor(k, i)
    office_last(k)
    office_stairs(k)
    office_real(k)
    office_first(k)
    office_second(k)
    office_third(k)
    office_blank(k)
    office_yard(k)
    k.ways_in((27, 1, 0))
    return k


def office_floor(k, i):
    m = SHEETS[i]
    y = 1 + 8 * i
    a = math.radians(TWIST * i)
    w = math.cos(a) + math.sin(a)
    # What the last copy scraped off when it slid: over how much of a wall is still there.
    def left(x, z):
        if i < 3:
            return 6
        u, v = spun(x, z, *LAST)
        if max(abs(u), abs(v)) <= 12.6:
            return math.floor(tipped(x, z)) - 2 - y
        return max(1, min(6, round(6.4 - 0.5 * max(0, max(abs(u), abs(v)) - 12.5) + 1.6 * k.noise(x, z, 0.7, 3))))
    for x in range(56):
        for z in range(48):
            u, v = spun(x, z, MX, MZ, TWIST * i)
            far = max(abs(u), abs(v))
            if far > 15.5:
                continue
            hole = i and far <= HOLE
            d, side, s = min((13 - abs(u), 'east' if u > 0 else 'west', v), (v + 10.7, 'north', u), (13 - v, 'south', u))
            if not hole:
                k.set(x, y, z, ('smooth_stone' if i == 0 else m['edge']) if far > 14.5 else m['floor'] if d > 0 else m['plate'])
                if i and far <= 14.6:
                    # The edge of the roof below. Round the hole runs a frame of lamps, one for each floor.
                    rim = far <= HOLE + 1
                    lamp = rim and (round(u) + round(v)) % 3 == 0 and k.rng.random() < 0.75
                    k.set(x, y - 1, z, SHEETS[i - 1]['edge'] if far > 13.1 else SHEETS[i - 1]['lamp'] if lamp else SHEETS[i - 1]['ceil'])
            if i == 0:
                k.set(x, 0, z, 'smooth_stone')
            post = abs(s - round(s / 4) * 4) < 0.5 * w
            top = left(x, z)
            if 0 <= d < w:
                solid = k.pick(('bay', i, side, math.floor((s + 2) / 4)), {0: 4, 1: 1}) if side != 'north' else 0
                for j in range(1, top + 1):
                    if i == 0 and side == 'north' and abs(s) < 2.3 and j < 6:
                        continue
                    k.set(x, y + j, z, m['fin'] if post or j == 6 else m['panel'] if solid or j == 1 and side != 'north' else m['glass'] if k.rng.random() > 0.05 else 'air')
            elif (-0.8 if i == 2 else -1.25) < d < 0 and post and far <= 14.4 and side != 'north':
                k.fill(x, y + 1, z, x, y + top, z, m['fin'])
            elif i == 0 and side == 'north' and 13.4 < -v < 14.6 and min(abs(abs(u) - 13.5), abs(abs(u) - 4.5)) < 0.6:
                k.fill(x, 2, z, x, 7, z, 'white_concrete')
    # The letters stand on the edge of the roof. The third set was swept off when the last floor slid.
    if i < 3:
        bits = bitmap('OFFICE')[::-1]
        for x in range(56):
            for z in range(48):
                u, v = spun(x, z, MX, MZ, TWIST * i)
                col = math.floor(u + len(bits) / 2)
                if abs(v + 13.4) < w / 2 and 0 <= col < len(bits):
                    for row, bit in enumerate(bits[col]):
                        if bit == '1':
                            k.set(x, y + 13 - row, z, m['sign'])


def office_last(k):
    """The fourth copy, white on white. It lies on the walls of the third and hangs out over the forecourt."""
    m = SHEETS[4]
    a = math.radians(LAST[2])
    w = math.cos(a) + math.sin(a)
    bits = bitmap('OFFICE')[::-1]
    for x in range(56):
        for z in range(48):
            u, v = spun(x, z, *LAST)
            far = max(abs(u), abs(v))
            if far > 12.5:
                continue
            top = tipped(x, z)
            low = math.floor(top)
            half = top != low
            for j in range(low - 1, low + 7):
                k.set(x, j, z, 'air')
            # Its back edge has crumbled where it went over the hole in the pile.
            torn = v > 9.3 - 1.2 * k.noise(u, 1, 0.9) and -10 < u < 5
            if far > 4.2 and not torn:
                k.set(x, low - 1, z, m['edge'] if far > 11.5 else m['floor'])
                if half:
                    k.set(x, low, z, 'white_concrete_slab[type=bottom]')
            d = 10.6 - far
            s = v if abs(u) > abs(v) else u
            post = abs(s - round(s / 4) * 4) < 0.5 * w
            if 0 <= d < w and not torn:
                for j in range(low, low + 6):
                    k.set(x, j, z, m['fin'] if post or j == low + 5 else m['glass'] if k.rng.random() > 0.08 else 'air')
            # The roof, with a skylight over the hole.
            if not (torn and v > 11):
                lamp = 5 < far < 9 and round(u) % 4 == 0 and round(v) % 4 == 0
                k.set(x, low + 6, z, 'white_stained_glass' if far <= 4.2 and round(u) % 3 else m['edge'] if far > 11.5 else 'sea_lantern' if lamp and k.rng.random() < 0.7 else m['plate'])
                if half and far > 4.2:
                    k.set(x, low + 7, z, 'white_concrete_slab[type=bottom]')
    # Its letters stand straight, each on its own.
    at = -len(bits) / 2
    for c in 'OFFICE'[::-1]:
        cols = bitmap(c)[::-1]
        mid = at + len(cols) / 2
        foot = math.ceil(tipped(LAST[0] + mid * math.cos(a) + 11.4 * math.sin(a), LAST[1] + mid * math.sin(a) - 11.4 * math.cos(a))) + 7
        for x in range(56):
            for z in range(48):
                u, v = spun(x, z, *LAST)
                col = math.floor(u - at)
                if abs(v + 11.4) < w / 2 and 0 <= col < len(cols):
                    for row, bit in enumerate(cols[col]):
                        if bit == '1':
                            k.set(x, foot + 4 - row, z, m['sign'])
                    if cols[col][4] == '1':
                        for y in range(foot - 1, 0, -1):
                            if not k.empty(x, y, z) and 'slab' not in k.get(x, y, z):
                                break
                            k.set(x, y, z, 'white_concrete')
        at += len(cols) + 1


# The first step of each flight: x, z and the way up. They stand in the hole's east and west side by turns.
FLIGHTS = ((34, 20, 'south'), (21, 29, 'north'), (34, 20, 'south'), (21, 29, 'north'))


def office_stairs(k):
    for i, (x, z, way) in enumerate(FLIGHTS):
        k.flight(x, 2 + 8 * i, z, way, 8, 2, SHEETS[i]['wood'] + '_stairs')
    # The landing at the end of the last flight, on a pillar. Somebody has put one plank from there to where the floor has gone.
    k.fill(21, 33, 19, 22, 33, 21, 'polished_diorite').fill(21, 26, 19, 21, 32, 19, 'polished_diorite')
    clear = {(x, z) for x in (33, 34) for z in (18, 19, 28, 29)} | {(x, z) for x in (21, 22) for z in (20, 21, 30, 31)}
    for i in (1, 2, 3):
        k.guard(1 + 8 * i, SHEETS[i]['rail'], lambda x, z: 17 < x < 38 and 15 < z < 34, clear)
    for i, (_, z0, way) in enumerate(FLIGHTS):
        for n in range(8):
            z = z0 + n if way == 'south' else z0 - n
            x = 32 if way == 'south' else 23
            foot = 2 + 8 * i + n
            if k.empty(x, foot, z) and i:
                k.set(x, foot, z, SHEETS[i]['wood'] + '_slab[type=top]')
            if not k.empty(x, foot, z) and k.empty(x, foot + 1, z):
                k.set(x, foot + 1, z, SHEETS[i]['rail'])
    k.set(21, 34, 19, 'white_stained_glass_pane').set(22, 34, 19, 'white_stained_glass_pane')
    k.air(23, 34, 21, 29, 37, 22)
    for x in range(23, 34):
        if x > 23 and (not k.empty(x, 33, 22) or not k.empty(x, 34, 22)):
            break
        k.set(x, 33 if x < 26 else 34, 22, 'spruce_slab[type=%s]' % ('top' if x < 26 else 'bottom'))


def office_desk(k, i):
    """The front desk. It was the one thing the copier got right, so it stands on every floor in the same spot."""
    m = SHEETS[i]
    cx, cz, deg = (MX, MZ, TWIST * i) if i < 4 else LAST
    a = math.radians(deg)

    def stand(x, z):
        if i < 4:
            return 2 + 8 * i
        top = tipped(x, z)
        if top % 1:
            k.set(x, math.floor(top), z, 'white_concrete')
        return math.ceil(top)
    for x in range(56):
        for z in range(48):
            u, v = spun(x, z, cx, cz, deg)
            if abs(v + 7.4) < 0.62 and abs(u) < 2.6:
                y = stand(x, z)
                k.set(x, y, z, 'spruce_planks' if i == 0 else m['wood'])
                k.soft(x, y + 1, z, 'heavy_core' if abs(u + 1.6) < 0.5 else 'candle[candles=2,lit=true]' if abs(u - 1.8) < 0.5 else 'air')
    x, z = (round(cx + 4.6 * math.cos(a) + 7.4 * math.sin(a)), round(cz + 4.6 * math.sin(a) - 7.4 * math.cos(a)))
    y = stand(x, z)
    k.set(x, y, z, m['pot']).fill(x, y + 1, z, x, y + 2, z, m['stem'])
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        k.soft(x + dx, y + 3, z + dz, m['leaf'])
    k.soft(x, y + 4, z, m['leaf'])


PIGEON = 'chiseled_bookshelf[facing=east,slot_%d_occupied=true,slot_%d_occupied=true]'


def office_real(k):
    """The ground floor, in colour, with the copier at the far end of the court."""
    k.rug(25, 14, 30, 15, 2, 'orange', 'gray')
    k.door(26, 2, 14, 'north', 'waxed_weathered_copper_door', opened=True).door(29, 2, 14, 'north', 'waxed_weathered_copper_door', opened=True)
    office_desk(k, 0)
    wall = ('light_gray_concrete', 'light_gray_concrete', 'gray_stained_glass', 'gray_stained_glass', 'gray_stained_glass', 'light_gray_concrete')
    sofa = 'orange_wool_stairs[facing=%s]'
    legend = dict(k.seats('spruce', 'orange'), W=wall, o=(None, None) + wall[2:], f=(sofa % 'north',), g=(sofa % 'west',), C=('spruce_planks', 'white_carpet'), V=('orange_concrete', 'sea_lantern', 'orange_concrete'),
                  H=('spruce_planks', PIGEON % (0, 3), PIGEON % (1, 5)), I=('spruce_planks', PIGEON % (2, 4), PIGEON % (0, 1)), P=('white_wool',) * 3, Q=('white_wool', 'white_wool'), R=('white_wool', 'white_carpet'),
                  O=('quartz_stairs[facing=south]',), v=('water_cauldron[level=2]',), w=('polished_diorite', 'polished_diorite'), T=('spruce_fence', 'spruce_pressure_plate'))
    k.plan(16, 2, 15, 'ffff...............W..../'
                      'g..................W..../'
                      'g.tt..............pW..n./'
                      'g..................o..../'
                      'p..................WWWWW/'
                      'WWWoWW.............pV..p/'
                      'H...C................../'
                      'I...C................T./'
                      'H.k.C................../'
                      'I...C................T./'
                      'H.K.C................../'
                      'I...C................../'
                      'H.k.C.............p..ff/'
                      'WWWWWW................./'
                      '......................./'
                      '...................WWWWW/'
                      '...................o..../'
                      '...................W...v/'
                      'PQ.................W...v/'
                      'PP.Q...............W..../'
                      'QP.P...............W.w../'
                      'PPRPQ..............WOwO.', legend)
    k.console(39, 2, 16, 'south', 4, 'spruce_planks', 'spruce_stairs', ('redstone_lamp[lit=true]', 'black_stained_glass', 'black_stained_glass', 'redstone_lamp'))
    # The guide to the floors, by the stairs: orange, black, grey, pale, white.
    for j, block in enumerate(('orange_concrete', 'black_concrete', 'gray_concrete', 'light_gray_concrete', 'white_concrete')):
        k.set(35, 3 + j, 17, block)
    k.set(28, 2, 18, 'spruce_stairs[facing=south]')
    # The court. Rain falls in, so things grow.
    for x in range(23, 33):
        for z in range(20, 30):
            u, v = x - 27.3, z - 24.4
            n = 1.1 * k.noise(x, z, 0.8, 2)
            if u * u + v * v < 17 + 4 * n and z > 19:
                wet = u * u + v * v < 6 + 2 * n
                k.set(x, 1, z, 'water' if wet else {'moss_block': 4, 'grass_block': 2})
                if wet and k.rng.random() < 0.25:
                    k.set(x, 2, z, 'lily_pad')
                elif not wet and k.rng.random() < 0.5:
                    k.set(x, 2, z, {'short_grass': 3, 'fern': 3, 'moss_carpet': 2, 'azalea': 1})
    k.fill(30, 2, 28, 30, 13, 28, 'oak_log[axis=y]')
    for x, y, z, r in ((30, 14, 28, 2.4), (28, 12, 26, 1.6), (31, 11, 27, 1.3)):
        k.each((x - 3, y - 2, z - 3, x + 3, y + 2, z + 3), lambda a, b, c: 'oak_leaves[persistent=true]' if (a - x) ** 2 + 1.7 * (b - y) ** 2 + (c - z) ** 2 < r * r + k.rng.random() - 0.4 and k.empty(a, b, c) and a < 33 else None)
    k.line((30, 12, 28), (28, 12, 26), 'oak_wood')
    # The copier. On its glass stands a model of the office.
    k.fill(23, 2, 33, 32, 2, 36, 'polished_tuff').fill(23, 3, 33, 32, 3, 36, 'white_concrete').fill(23, 3, 32, 32, 3, 32, 'orange_concrete').fill(23, 2, 32, 32, 2, 32, 'polished_tuff')
    k.fill(25, 3, 33, 30, 3, 35, 'sea_lantern').fill(23, 4, 32, 32, 4, 36, 'white_concrete').fill(25, 4, 33, 30, 4, 35, 'white_stained_glass')
    k.fill(24, 5, 36, 31, 7, 36, 'white_concrete').fill(25, 5, 36, 30, 6, 36, 'white_wool')
    k.fill(26, 5, 34, 29, 5, 35, 'light_gray_stained_glass').set(26, 5, 34, 'white_concrete').set(29, 5, 34, 'white_concrete').fill(26, 6, 34, 29, 6, 35, 'waxed_weathered_cut_copper')
    for x in range(26, 30):
        k.set(x, 7, 34, 'orange_candle[candles=%d]' % (2 + x % 2))
    # Somebody has climbed up on the paper to look.
    k.set(22, 2, 34, 'white_wool').fill(22, 2, 35, 22, 3, 35, 'white_wool')
    k.set(31, 5, 33, 'stone_button[face=floor,facing=north]').set(32, 5, 33, 'lever[face=floor,facing=north,powered=true]').set(24, 5, 33, 'comparator[facing=north,powered=true]')
    # What goes in on the left comes out on the right, a little further off every time.
    k.set(33, 2, 33, 'polished_tuff').set(33, 2, 34, 'polished_tuff').set(33, 3, 33, 'white_carpet').set(33, 3, 34, 'gray_carpet')
    for x, z, block, way in ((17, 30, 'orange_wool', 'south'), (19, 30, 'black_concrete', 'south'), (21, 30, 'gray_concrete', 'west'), (22, 32, 'light_gray_concrete', 'north'), (21, 34, 'white_concrete', 'east')):
        k.set(x, 2, z, '%s_stairs[facing=%s]' % (block, way))
    k.note(24, 2, 31, 'Rules for the copier', 'One. Start small. A cup, then a chair.', 'Two. Whatever lies on the glass gets copied. A model counts.', 'Three. Nobody puts the office on the glass.',
           'It copied the office. We now have five of everything, so it was a success.', facing='north')
    k.note(24, 2, 17, 'Which floor is which', 'Ground floor: the office.\nThe others are copies of it. Please do not mix them up.', 'First: a good copy. The cups are real.\nSecond: no kettle. The doors came out flat. Use the window.',
           'Third: nobody can read it. That is where the directors sit.\nFourth: please do not. It does not lie straight on the pile.', facing='north')
    for x in range(17, 39, 4):
        for z in (16, 35) if x != 29 else (16,):
            k.set(x, 8, z, k.rng.choice([LAMP, LAMP, 'waxed_copper_bulb[lit=false]']))
    for z in (20, 24, 28):
        k.set(18, 8, z, LAMP).set(37, 8, z, LAMP)


def within(i, u0=-11.6, u1=11.6, v0=-9.4, v1=11.6):
    """Whether a cell lies in a room of floor i, in the floor's own turned frame."""
    def where(x, z):
        u, v = spun(x, z, MX, MZ, TWIST * i)
        return u0 < u < u1 and v0 < v < v1
    return where


def office_first(k):
    """The typing pool. The copier knows black and it knows white. The cups were brought up later."""
    office_desk(k, 1)
    chair = 'black_concrete_stairs[facing=%s]'
    top = 'black_concrete_slab[type=top]'
    legend = {'q': (top, 'heavy_core'), 'D': (top, 'white_carpet'), 'u': (top, 'flower_pot'), 'L': (top, 'candle[candles=3,lit=true]'), 'w': (chair % 'east',), 'e': (chair % 'west',), 'x': ('air',), 'l': (chair % 'north',),
              'S': ('black_concrete', 'black_wool', 'gray_wool', 'black_wool'), 'Z': ('black_concrete', 'gray_wool', None, 'gray_concrete'), 'J': ('polished_deepslate', 'polished_deepslate'), 'n': (chair % 'south',),
              's': (chair % 'north',), 'k': ('coal_block',), 'O': ('black_concrete', 'black_concrete', 'black_concrete', 'black_concrete')}
    room = within(1)
    k.plan(15, 10, 14, '........................../'
                       '.........................../'
                       '........................../'
                       '..S.....................qD/'
                       '..S....................qw./'
                       '..Z..S.................D../'
                       '..S..S...................../'
                       '..Z..Z.................uw./'
                       '..S..S.................D../'
                       '..S..Z...................../'
                       '..Z..S.................qw./'
                       '..S..S.................L../'
                       '..S..S...................../'
                       '..Z..Z.................Dw./'
                       '..S......................./'
                       '........................../'
                       '........................../'
                       '...D..qw.qw.qw.qw.qw......./'
                       '..eL..D..D..u..D..D......./'
                       '...q....................../'
                       '......qw.uw.qw.qw.qw.qw..../'
                       '......D..D..D..L..D..D....', legend, where=room)
    # The clock over the pool runs backwards, but it is right once a day.
    k.each((21, 10, 34, 31, 16, 38), lambda x, y, z: (lambda u, v, r: None if not (12 <= v < 13.3) or r > 2.7 else 'black_concrete' if r > 2.1 or (abs(u + 2.4) < 0.6 and y >= 13) or (y == 13 and u + 2.4 < 0) else 'sea_lantern')(
        *spun(x, z, MX, MZ, TWIST), math.hypot(spun(x, z, MX, MZ, TWIST)[0] + 2.4, y - 13)))
    for x, z in ((19, 18), (19, 24), (19, 30), (37, 17), (37, 23), (37, 29), (22, 33), (27, 34), (32, 33), (25, 15), (31, 15)):
        if room(x, z):
            k.set(x, 16, z, k.rng.choice(['sea_lantern', 'sea_lantern', 'black_concrete']))


def office_second(k):
    """The drawing office, a tea corner without a kettle and a room whose doors are only painted on."""
    office_desk(k, 2)
    i, y = 2, 18
    a = math.radians(TWIST * i)
    w = math.cos(a) + math.sin(a)
    # The closed room lies in the floor's back corner.
    for x in range(56):
        for z in range(48):
            u, v = spun(x, z, MX, MZ, TWIST * i)
            if max(u, v) < 12 and ((2 - w < u <= 2 and v > 6.5 - w) or (6.5 - w < v <= 6.5 and u > 2 - w)):
                k.fill(x, y, z, x, y + 5, z, 'light_gray_concrete')
                if u > 2 and any(abs(u - c) < 1.0 for c in (5, 9)):
                    k.fill(x, y, z, x, y + 1, z, 'gray_concrete')
                elif u <= 2 and abs(v - 9.6) < 1.0:
                    k.fill(x, y, z, x, y + 1, z, 'gray_concrete')
            # Two windows are out, so there is a way round by the ledge.
            if 12 <= v < 13.4 and (abs(u + 3) < 1.1 or abs(u - 6) < 1.1) or 12 <= u < 13.4 and abs(v - 9) < 1.1:
                k.air(x, y, z, x, y + 2, z)
    chair, board = 'light_gray_concrete_stairs[facing=%s]', 'andesite_stairs[facing=%s]'
    top = 'light_gray_concrete_slab[type=top]'
    legend = {'b': ('light_gray_concrete', board % 'west'), 'e': (chair % 'west',), 'w': (chair % 'east',), 'D': (top, 'white_carpet'), 'd': (top,), 'P': ('light_gray_concrete', 'light_gray_concrete', 'light_gray_carpet'), 'c': (top, 'flower_pot'),
              'F': ('furnace[facing=south]', 'air', 'andesite_slab[type=top]'), 'v': ('cauldron',), 'S': ('stone', 'light_gray_wool', 'gray_wool', 'light_gray_wool'), 'n': (chair % 'south',), 's': (chair % 'north',), 't': ('andesite_wall', 'smooth_stone_slab[type=bottom]')}
    k.plan(12, y, 10, '............................../'
                      '.............................../'
                      '.................................../'
                      '....................cFvc.........../'
                      '................................/'
                      '....................t..t........../'
                      '............................../'
                      '......................................../'
                      '....bw..b....................../'
                      '....bw..bw................D...../'
                      '........................SD....../'
                      '..bw..bw................S......./'
                      '..bw..b.................S......./'
                      '......................../'
                      '..bw..bw................S....../'
                      '..bw..bw................S......./'
                      '......................../'
                      '....bw..................../'
                      '....bw.PP................../'
                      '.......PP................../'
                      '....................../'
                      '....P......................./'
                      '.....P.S......................./'
                      '......PS.........................', legend, where=within(i, v1=6))
    for x, z in ((17, 22), (18, 28), (24, 13), (31, 14), (38, 20), (37, 25), (20, 17), (31, 34)):
        k.set(x, 24, z, 'sea_lantern')
    # Behind the painted doors: one real desk that was in the way when the copy was made.
    def at(u, v):
        return round(MX + u * math.cos(a) - v * math.sin(a)), round(MZ + u * math.sin(a) + v * math.cos(a))
    for u, v, stack in ((6.6, 7.6, ('bookshelf', 'bookshelf', 'bookshelf')), (7.5, 7.6, ('bookshelf', 'bookshelf')), (10.9, 11, ('spruce_slab[type=top]', 'candle[candles=3,lit=true]')), (10.2, 11.2, ('spruce_slab[type=top]', 'white_carpet')),
                        (9.6, 10.2, ('spruce_stairs[facing=north]',)), (3.1, 11, ('barrel[facing=up]', 'flower_pot')), (11.2, 7.4, ('orange_wool', 'orange_carpet'))):
        x, z = at(u, v)
        for h, block in enumerate(stack):
            k.set(x, y + h, z, block)
    x, z = at(3, 7.6)
    k.loot(x, y, z, 'south')
    x, z = at(6.4, 9.4)
    k.set(x, y + 6, z, 'sea_lantern')


def office_third(k):
    """The directors. The last floor took their walls with it, so they sit in the open."""
    office_desk(k, 3)
    y = 26
    chair = 'polished_diorite_stairs[facing=%s]'
    top = 'polished_diorite_slab[type=top]'
    legend = {'T': (top,), 'D': (top, 'white_carpet'), 'O': (top, 'orange_carpet'), 'c': (top, 'flower_pot'), 'n': (chair % 'south',), 's': (chair % 'north',), 'e': ('polished_diorite_stairs[facing=west]', None), 'g': (chair % 'east',)}
    k.plan(18, y, 31, '....s.s.s.s.s../...DTTDTTcTDT/..eTTDTTTTOTT/....n.n.gn.n.n..', legend, where=within(3))
    room = within(3, -11.2, 11.2, -3, 11.2)
    for x in range(56):
        for z in range(48):
            u, v = spun(x, z, *LAST)
            if room(x, z) and max(abs(u), abs(v)) > 13.5 and k.empty(x, y, z) and whole(k.get(x, y - 1, z)):
                n = k.noise(x, z, 0.5, 9)
                if n > 0.25:
                    k.set(x, y - 1, z, 'moss_block')
                    if k.rng.random() < 0.6:
                        k.set(x, y, z, {'short_grass': 4, 'fern': 2, 'moss_carpet': 3, 'azalea': 1, 'oxeye_daisy': 1})
    k.tree(16, y, 30, 6, 'birch_log', 'birch_leaves', 2.2)


def office_blank(k):
    """The last copy. Everything in it slid down to the front windows, the chest as well."""
    office_desk(k, 4)
    a = math.radians(LAST[2])

    def at(u, v):
        x, z = round(LAST[0] + u * math.cos(a) - v * math.sin(a)), round(LAST[1] + u * math.sin(a) + v * math.cos(a))
        top = tipped(x, z)
        if top % 1:
            k.set(x, math.floor(top), z, 'white_concrete')
        return x, math.ceil(top), z
    for u, v, way in ((-6, -8.2, 'north'), (-4.4, -8.4, 'east'), (-2, -8.6, 'south'), (0.4, -8.5, 'west'), (2.4, -8.4, 'north'), (-3.2, -6.4, 'west'), (4.2, -7.6, 'south')):
        x, y, z = at(u, v)
        k.soft(x, y, z, 'white_concrete_stairs[facing=%s]' % way)
    for u, v, h in ((-7.6, -7.4, 3), (-8.3, -6, 2), (8.4, -5.4, 2)):
        x, y, z = at(u, v)
        k.fill(x, y, z, x, y + h - 1, z, 'white_wool')
    x, y, z = at(6.8, -8.2)
    k.loot(x, y, z, 'south', 'best')
    for _ in range(26):
        u, v = k.rng.uniform(-8, 8), k.rng.uniform(-8.6, 4)
        x, z = round(LAST[0] + u * math.cos(a) - v * math.sin(a)), round(LAST[1] + u * math.sin(a) + v * math.cos(a))
        top = tipped(x, z)
        if not top % 1 and k.empty(x, int(top), z) and whole(k.get(x, int(top) - 1, z) or ''):
            k.set(x, int(top), z, 'white_carpet')


CLIP = ('a#####b', '#.....#', '#.....#', '#.a#b.#', '#.#.#.#', '#.#.#.#', '#.#.#.#', '#.#.#.#', '..#.#.#', '..#...#', '..c###d')


def office_yard(k):
    """Broad steps, a paper clip that won a prize, the letters the last floor swept off and a skip with the first tries."""
    for x in range(56):
        for z in range(10):
            if 18 <= x <= 37 and k.free(x, 0, z):
                k.set(x, 0, z, k.paved(x, z))
    k.fill(18, 1, 8, 37, 1, 8, 'andesite_stairs[facing=south]')
    k.disc(8.5, 0, 5, 4.4, 'smooth_stone').disc(8.5, 1, 5, 4.4, 'white_concrete').disc(8.5, 1, 5, 3.4, 'polished_deepslate')
    bend = {'a': 'waxed_cut_copper_stairs[facing=east]', 'b': 'waxed_cut_copper_stairs[facing=west]', 'c': 'waxed_cut_copper_stairs[facing=east,half=top]', 'd': 'waxed_cut_copper_stairs[facing=west,half=top]', '#': 'waxed_cut_copper'}
    for j, row in enumerate(CLIP):
        for i, c in enumerate(row):
            if c in bend:
                k.set(5 + i, 12 - j, 5, bend[c])
    k.wild()
    # The third set of letters. One stuck in the ground, the others lie where they fell.
    for text, x0, z0 in (('O', 43, 2), ('F', 49, 7), ('E', 41, 9)):
        for i, col in enumerate(bitmap(text)):
            for j, bit in enumerate(col):
                if bit == '1':
                    k.set(x0 + j, 1, z0 + i, 'light_gray_wool')
    for i, col in enumerate(bitmap('C')):
        for j, bit in enumerate(col[:4]):
            if bit == '1':
                k.set(51 - i, 4 - j, 3, 'light_gray_wool')
    # The skip.
    k.fill(6, 1, 39, 12, 1, 43, 'waxed_weathered_cut_copper').ring(6, 2, 39, 12, 3, 43, 'waxed_weathered_cut_copper').fill(7, 2, 40, 11, 2, 42, 'gray_wool')
    for x, z, block, way in ((7, 40, 'black_concrete', 'south'), (8, 42, 'gray_concrete', 'north'), (9, 41, 'black_concrete', 'east'), (10, 40, 'gray_concrete', 'west'), (11, 42, 'black_concrete', 'north'), (11, 41, 'light_gray_concrete', 'south')):
        k.set(x, 3, z, '%s_stairs[facing=%s%s]' % (block, way, ',half=top' if x % 2 else ''))
    k.set(8, 3, 40, 'black_concrete').set(8, 4, 40, 'black_wool').set(10, 3, 42, 'flower_pot')
    k.papers([(k.rng.randrange(14, 54), 1, k.rng.randrange(1, 12)) for _ in range(30)] + [(k.rng.randrange(13, 42), 2, k.rng.choice((9, 10, 11))) for _ in range(8)])
    k.vines(12, 0.2, on=('polished_diorite', 'calcite', 'light_gray_concrete', 'stone', 'andesite', 'smooth_stone'))


# the dormitory

# Two cores with a stair in each and rooms plugged into them from outside. A room comes up at every quarter turn, three blocks over the last one.
TURNS = ('ne', 'se', 'sw', 'nw')


def dormitory():
    k = Lot('dormitory', 52, 'PURPOSE: where the staff slept. READS: two bare concrete cores, one taller than the other, with white rooms plugged into them like drawers. Each room has one round window. '
            'Some sockets are empty. From one of them the room hangs on its hoses over the way to the door. The kitchen is a glass bridge between the cores high up and its light is still on. '
            'PLACE: the door is in the north, in a low hall that joins both cores. The stair in each core passes every room.')
    dorm_hall(k)
    dorm_core(k, 17, 27, 44, 0, 38, 1)
    dorm_core(k, 39, 21, 40, 2, 35, -1)
    for n, (core, corner, h, out, shell, room) in enumerate(ROOMS):
        dorm_room(k, *((17, 27) if core == 'a' else (39, 21)), corner, h, out, shell, room, n)
    for core, corner, h, out in (('a', 'se', 17, 'south'), ('a', 'nw', 23, 'north'), ('b', 'ne', 32, 'north'), ('b', 'nw', 5, 'west')):
        if h > 5:
            dorm_socket(k, *((17, 27) if core == 'a' else (39, 21)), corner, h, out)
    dorm_kitchen(k)
    dorm_walker(k)
    dorm_garden(k)
    k.ways_in((27, 1, 0))
    return k


def dorm_core(k, cx, cz, top, first, last, lean):
    """One core: nine blocks square, a stair round an open well and a roof that slopes one way."""
    for a in range(-4, 5):
        for b in range(-4, 5):
            x, z = cx + a, cz + b
            k.set(x, 0, z, 'smooth_stone').set(x, 1, z, {'smooth_stone': 3, 'polished_andesite': 1})
            roof = top + (4 + lean * a) // 2 + 1
            if max(abs(a), abs(b)) == 4:
                for y in range(1, roof):
                    side = ('x', a) if abs(a) == 4 else ('z', b)
                    seam = y % 6 == 1 or abs(a) == 4 == abs(b)
                    k.set(x, y, z, 'polished_tuff' if seam else k.pick((cx, side, y // 6, (b if abs(a) == 4 else a) // 3), CAST))
                # Slits of glass where the stair needs light.
                if (a == 0 or b == 0) and top > 12:
                    for y in range(9, top - 2, 6):
                        k.fill(x, y, z, x, y + 2, z, 'gray_stained_glass_pane')
            k.set(x, roof, z, PATINA)
            if max(abs(a), abs(b)) == 4 and roof > top + 1:
                k.set(x, roof, z, 'waxed_weathered_cut_copper')
    # Round and round: three steps to a side, then a landing.
    ways = ('south', 'west', 'north', 'east')
    spot = {'ne': (2, -3), 'se': (2, 2), 'sw': (-3, 2), 'nw': (-3, -3)}
    h, i = 2, first
    while True:
        a, b = spot[TURNS[i % 4]]
        k.fill(cx + a, h - 1, cz + b, cx + a + 1, h - 1, cz + b + 1, 'smooth_stone')
        if h > 2:
            k.set(cx + (2 if a > 0 else -2), h - 2, cz + (2 if b > 0 else -2), LAMP if k.rng.random() < 0.7 else 'waxed_copper_bulb[lit=false]')
        if h >= last:
            break
        way = ways[i % 4]
        for n in range(3):
            for side in (2, 3):
                a, b = {'south': (side, n - 1), 'west': (1 - n, side), 'north': (-side, 1 - n), 'east': (n - 1, -side)}[way]
                k.set(cx + a, h + n, cz + b, 'polished_andesite_stairs[facing=%s]' % way)
                if side == 2 and k.rng.random() < 0.85:
                    a, b = (c - (c > 1) + (c < -1) if abs(c) == 2 else c for c in (a, b))
                    k.soft(cx + a, h + n, cz + b, BARS).soft(cx + a, h + n + 1, cz + b, BARS)
        h, i = h + 3, i + 1
    # What fed the rooms: water, air and power, down the middle of the well.
    k.fill(cx, 1, cz, cx, top - 1, cz, 'waxed_weathered_cut_copper').set(cx, top, cz, 'waxed_weathered_cut_copper')
    for y in range(4, top - 2, 5):
        k.set(cx, y, cz, 'waxed_copper_grate')


def turned(block, out, mirror=False):
    """A block written for somebody who looks out of a room ({f} ahead, {b} back, {l} left, {r} right), turned to the way the room looks."""
    if '{' not in block:
        return block
    ring = ['north', 'east', 'south', 'west']
    i = ring.index(out)
    left, right = ring[i - 1], ring[(i + 1) % 4]
    return block.replace('{f}', out).replace('{b}', BACK[out]).replace('{l}', right if mirror else left).replace('{r}', left if mirror else right)


# What a room of the dormitory may hold. {c} is the colour its owner liked.
STUFF = {
    'H': ('{c}_bed[part=head,facing={f}]',), 'F': ('{c}_bed[part=foot,facing={f}]',), 'G': ('{c}_bed[part=head,facing={l}]',), 'J': ('{c}_bed[part=foot,facing={l}]',),
    'd': ('spruce_slab[type=top]',), 'D': ('spruce_slab[type=top]', 'white_carpet'), 'L': ('spruce_slab[type=top]', 'candle[candles=2,lit=true]'), 'f': ('spruce_stairs[facing={b}]',), 'l': ('spruce_stairs[facing={r}]',), 'r': ('spruce_stairs[facing={l}]',),
    'c': ('{c}_carpet',), 'B': ('bookshelf',) * 4, 'b': ('bookshelf',) * 2, 'k': ('barrel[facing=up]',), 'K': ('barrel[facing={b}]', 'barrel[facing=up]'), 'W': ('spruce_planks', 'spruce_planks', 'spruce_planks'), 'N': ('black_wool',) * 5,
    'n': ('note_block', 'bell[attachment=floor,facing={b}]'), 'p': ('decorated_pot', OLIVE), 'm': ('moss_carpet',), 'M': ('composter[level=8]', 'flowering_azalea_leaves[persistent=true]'), 'v': (None, None, None, None, 'spore_blossom'), 'y': ('bell[attachment=floor,facing={b}]',),
    'j': ('jukebox',), 'o': ('note_block',), 'O': ('barrel[facing=up]', 'white_carpet'), 'u': ('flower_pot',), 'U': ('spruce_slab[type=top]', 'flower_pot'), 'Y': ('yellow_carpet',), 'e': ('brewing_stand',), 'C': ('water_cauldron[level=3]',), 'x': ('magma_block',),
    'g': ('light_blue_stained_glass', 'light_blue_stained_glass'), 'w': ('water', 'water'), 'a': ('anvil[facing={l}]',), 'h': ('hay_block[axis=x]',), 'i': ('heavy_core',), 's': ('smoker[facing={b},lit=true]', 'spruce_slab[type=top]'),
    't': ('spruce_fence', 'spruce_fence', 'end_rod[facing={f}]'), 'q': ('sculk',), '1': ('orange_wool', 'red_wool', 'yellow_wool'), '2': ('lime_wool', 'light_blue_wool'), '3': ('loom[facing={b}]',), '4': ('cobweb',), 'P': ('white_wool', 'white_carpet'),
    'z': ('spruce_trapdoor[facing={b},half=bottom,open=true]',), 'R': ('spruce_log[axis=y]', 'brown_carpet'), 'S': ('stripped_spruce_log[axis=y]', 'stripped_spruce_log[axis=y]', 'spruce_slab[type=bottom]'), 'E': ('cartography_table', 'lantern'), 'Z': ('chest_here',),
}
# Core, corner, height, the way it looks, colour of the rim, then who lived there: a colour and six rows from the window to the door, as somebody in the door sees them.
ROOMS = (
    ('a', 'se', 5, 'south', 'light_blue', ('gray', 'kKkKk/K...K/k...k/GJ../k..../k....')),          # never unpacked
    ('a', 'sw', 8, 'west', 'light_blue', ('green', 'M.p.M/m.m.v/pHmmp/mF..M/..m../v...p')),         # grew things
    ('a', 'nw', 11, 'west', 'light_blue', ('black', 'NNNNN/GJ..n/n...y/.ccc./.ccc./n...W')),        # could not wake up
    ('a', 'ne', 14, 'north', 'light_blue', ('red', 'BL.BB/.f..B/BHccB/BFccB/B..../b...B')),         # read
    ('a', 'sw', 20, 'west', 'white', ('yellow', 'ooj.O/..f.O/..cc./GJcc./...../o..o.')),            # played the drums
    ('a', 'se', 29, 'south', 'light_blue', ('purple', 'HYH../FYF../.Y.../LYLdd/fYf../.Y..W')),      # two who did not get on
    ('a', 'sw', 32, 'west', 'light_blue', ('cyan', 'ggggg/wwwww/ggggg/.l..k/.HF../.....')),         # kept fish
    ('a', 'nw', 35, 'north', 'light_blue', ('orange', '12.21/2..12/3f..1/.cc../GJ..2/....1')),      # knitted
    ('a', 'ne', 38, 'north', 'orange', ('blue', 't.t.E/...f./qq.qq/HF.../q...W/...Zq')),            # looked at the stars
    ('b', 'ne', 8, 'north', 'light_blue', ('light_gray', '.HuH./.F.F./...../..d../u.f.u/.....')),   # guests of the firm
    ('b', 'se', 11, 'east', 'light_blue', ('lime', 'eCexd/...x./k..../.HF.k/....C/....k')),         # brought work home
    ('b', 'sw', 14, 'south', 'light_blue', ('brown', 'R.S.u/c...c/.cc../R.u.R/GJ..c/.....')),       # had cats
    ('b', 'nw', 17, 'north', 'light_blue', ('white', 'a.i.a/..i../h...h/.HF../i..../....h')),       # lifted things
    ('b', 'ne', 20, 'north', 'white', ('magenta', 'sUsUs/..r../kkc.P/GJc.P/...../....K')),          # baked, against the rules
    ('b', 'se', 23, 'east', 'light_blue', ('pink', 'UUUUU/U.f.U/ucccu/GJccu/....U/u...U')),         # collected cups
    ('b', 'nw', 29, 'north', 'light_blue', ('white', '4...4/..... /..4../4..../...4./4....')),      # never given to anybody
    ('b', 'se', 35, 'east', 'light_blue', ('light_blue', 'P.P.P/.P.P./...../P.JG./.....//')),       # did everybody's washing
)


def dorm_frame(cx, cz, corner, out):
    """The frame of a place on a core: which side of the way out the room lies on and how its cells map to the world."""
    dx, dz = DIRS[out]
    rx, rz = -dz, dx
    a, b = {'ne': (1, -1), 'se': (1, 1), 'sw': (-1, 1), 'nw': (-1, -1)}[corner]
    side = 1 if a * rx + b * rz > 0 else -1
    return side, lambda p, q: (cx + dx * (5 + q) + rx * side * (p + 1), cz + dz * (5 + q) + rz * side * (p + 1))


def dorm_room(k, cx, cz, corner, h, out, rim, room, n):
    """A room: seven wide and high, eight deep, chamfered, with a round window at the end. p runs away from the core's middle, q outwards."""
    side, at = dorm_frame(cx, cz, corner, out)
    colour, rows = room
    rows = (rows.replace(' ', '') + '/').split('/')
    ahead = {'in': turned('{r}' if side > 0 else '{l}', out), 'off': turned('{l}' if side > 0 else '{r}', out)}
    skin = k.pick(('room', n), {'white_concrete': 5, 'calcite': 1, 'polished_calcite': 2})
    stair = lambda facing, half: '%s_concrete_stairs[facing=%s,half=%s]' % (rim, facing, half)
    lit = k.rng.random() < 0.45
    for p in range(7):
        for q in range(8):
            x, z = at(p, q)
            for r in range(7):
                y = h - 1 + r
                ends = (p in (0, 6)) + (r in (0, 6)) + (q == 7)
                half = 'bottom' if r == 6 else 'top'
                if ends == 0:
                    block = 'air' if q else skin
                elif ends == 3 or (p in (0, 6) and q == 7):
                    continue
                elif ends == 2 and q == 7:
                    block = stair(BACK[out], half)
                elif ends == 2:
                    # A step runs up towards the middle of the roof.
                    block = 'white_concrete_stairs[facing=%s,half=%s]' % (ahead['in'] if p == 0 else ahead['off'], half)
                elif q == 7:
                    far = (p - 3) ** 2 + (r - 3) ** 2
                    block = 'light_blue_stained_glass' if far < 2.6 else 'waxed_weathered_cut_copper' if far < 5.3 else skin
                elif r == 0:
                    block = {'birch_planks': 3, 'stripped_birch_log[axis=x]': 1} if n % 3 else 'smooth_stone'
                else:
                    block = 'light_gray_concrete' if q == 4 else skin
                k.set(x, y, z, block)
    # The door and what the owner left.
    x, z = at(2, 0)
    dx, dz = DIRS[out]
    k.air(x - dx, h, z - dz, x, h + 1, z)
    legend = STUFF
    for j in range(6):
        for i, c in enumerate((rows[j] + '.....')[:5]):
            x, z = at(1 + i, 6 - j)
            for s, block in enumerate(legend.get(c, ())):
                if block == 'chest_here':
                    k.loot(x, h, z, out)
                elif block:
                    k.set(x, h + s, z, turned(block.replace('{c}', colour), out, side < 0))
    x, z = at(3, 3)
    k.set(x, h + 5, z, LAMP if lit else 'waxed_copper_bulb[lit=false]')
    # Vents on the roof, moss on the old ones.
    x, z = at(1 + n % 4, 2)
    k.set(x, h + 6, z, 'waxed_weathered_copper_grate')
    for p in range(1, 6):
        for q in range(7):
            x, z = at(p, q)
            if k.noise(x, z, 0.6, n) > 0.45:
                k.soft(x, h + 6, z, 'moss_carpet')


def dorm_socket(k, cx, cz, corner, h, out):
    """A place without its room: a frame of grates, a way out into nothing and hoses that lead nowhere."""
    _, at = dorm_frame(cx, cz, corner, out)
    for p in range(-1, 6):
        for r in range(7):
            x, z = at(p, -1)
            edge = p in (-1, 5) or r in (0, 6)
            if p <= 3:
                k.set(x, h - 1 + r, z, 'waxed_weathered_cut_copper' if edge else 'waxed_weathered_copper_grate')
    x, z = at(2, -1)
    k.air(x, h, z, x, h + 1, z)
    for p, r, n, block in ((0, 5, 4, 'black_concrete'), (3, 5, 6, 'orange_concrete'), (0, 1, 3, 'light_blue_concrete')):
        x, z = at(p, 0)
        k.fill(x, h - 1 + r - n, z, x, h - 1 + r, z, block)


def dorm_kitchen(k):
    """The bridge between the cores. Its light is on and one place is laid."""
    x0, x1, z0, z1, h = 22, 34, 21, 27, 26
    glass = {'light_gray_stained_glass': 3, 'glass': 2}
    for x in range(x0, x1 + 1):
        rib = (x - x0) % 4 == 0
        for z in range(z0, z1 + 1):
            d = abs(z - 24)
            k.set(x, h - 1, z, 'white_concrete' if d == 3 else 'light_gray_stained_glass' if d == 0 and not rib else {'white_concrete': 2, 'light_gray_concrete': 1} if (x + z) % 2 else 'polished_diorite')
            k.set(x, h - 2, z, 'waxed_weathered_cut_copper' if rib or d == 3 else 'air' if d == 0 else 'ochre_froglight' if d == 2 and (x - x0) % 4 == 2 else 'white_concrete')
            for y in range(h, h + 5):
                k.set(x, y, z, 'air')
            if d == 3:
                k.fill(x, h, z, x, h + 3, z, 'waxed_weathered_cut_copper' if rib else glass)
                if not rib:
                    k.set(x, h, z, 'white_concrete')
            elif d == 2:
                k.set(x, h + 4, z, 'waxed_weathered_cut_copper' if rib else glass)
            else:
                k.set(x, h + 5, z, 'waxed_weathered_cut_copper' if rib else 'white_concrete' if d else 'sea_lantern' if x % 2 else 'white_concrete')
    # The doors into both cores.
    k.air(20, h, 24, 22, h + 1, 25).air(34, h, 23, 36, h + 1, 24)
    legend = dict(k.seats('spruce', 'orange'), S=('smoker[facing=south]',), T=('spruce_slab[type=top]', 'cake[bites=5]'), C=('water_cauldron[level=1]',), q=('smooth_quartz', 'flower_pot'), Q=('smooth_quartz',), F=('white_concrete', 'sea_lantern', 'white_concrete'),
                  U=('spruce_slab[type=top]', 'flower_pot'), x=('white_concrete', None, 'white_concrete'), O=('smooth_quartz', 'spruce_trapdoor[facing=south,half=bottom]'), V=('smooth_quartz', 'decorated_pot'))
    k.plan(23, h, 22, 'QqSSCQV..xF/'
                      '.........../'
                      '..s.s.s..../'
                      '..dUdTL..../'
                      '..n.n..n...', legend)
    # The way he took every night, worn through the carpet.
    for x in range(21, 33):
        k.soft(x, h, 25 if x < 25 else 23, 'light_gray_carpet' if k.rng.random() < 0.8 else 'gray_carpet')
    k.note(33, h, 26, 'Kitchen rules', 'Wash up after yourself.\nThe kitchen closes at ten.', 'Somebody comes here at four every night. We hear the slippers.', 'The carpet is through, then the floor, then the bolts of room 7. Please wear shoes or stay in bed.', facing='north')


def dorm_walker(k):
    """Room 7. Its bolts gave way and it hangs on its hoses under the socket, turned a little. The ladder of the hose duct still leads to its door."""
    cx, cz, deg, h = 14, 16.4, 18, 14
    a = math.radians(deg)
    w = math.cos(a) + math.sin(a)
    for x in range(56):
        for z in range(48):
            u, v = spun(x, z, cx, cz, deg)
            if abs(u) > 3.6 or abs(v) > 4.1:
                continue
            du, dv = 3.6 - abs(u), 4.1 - abs(v)
            edge = du < w * 0.8 or dv < w * 0.8
            corner = du < 0.75 and dv < 0.75
            for y in range(h - 1, h + 6):
                flat = y in (h - 1, h + 5)
                if flat and edge or corner:
                    k.set(x, y, z, 'light_blue_concrete')
                elif flat:
                    k.set(x, y, z, 'white_concrete' if y > h else 'birch_planks')
                elif edge:
                    pane = v < 0 and dv < w * 0.8 and (u * u + (y - h - 2) ** 2)
                    k.set(x, y, z, 'light_blue_stained_glass' if pane is not False and pane < 2.9 else 'waxed_weathered_cut_copper' if pane is not False and pane < 5.6 else 'white_concrete')
                else:
                    k.set(x, y, z, 'air')
    # The duct with its ladder, from the socket down to the door that hangs in front of it.
    for y in range(h, 24):
        k.set(14, y, 22, 'ladder[facing=north]')
    k.air(14, h, 20, 14, h + 1, 21).set(14, h - 1, 21, 'light_blue_concrete').set(14, h - 1, 20, 'birch_planks')
    k.fill(15, h, 22, 15, 22, 22, 'waxed_weathered_copper_grate')
    for points, block in ((((12, 27, 22), (10, 27, 19), (10, 22, 17), (11, 19, 17)), 'black_concrete'), (((17, 28, 22), (18, 27, 19), (17, 22, 17), (17, 19, 17)), 'orange_concrete'),
                          (((13, 28, 22), (13, 30, 18), (13, 25, 14), (13, 19, 14)), 'light_blue_concrete'), (((16, 22, 22), (17, 21, 21), (17, 19, 20)), 'gray_concrete')):
        for p, q in zip(points, points[1:]):
            k.beam(p, q, block)
    # A tidy room. The night light is on, the bed is made and the rug is worn through on one line.
    for x, y, z, block in ((12, 0, 14, 'blue_bed[part=head,facing=north]'), (12, 0, 15, 'blue_bed[part=foot,facing=north]'), (15, 0, 14, 'spruce_slab[type=top]'), (15, 1, 14, 'candle[candles=1,lit=true]'), (11, 0, 16, 'spruce_planks'), (11, 1, 16, 'spruce_planks'),
                           (11, 2, 16, 'lantern'), (13, 0, 17, 'light_gray_carpet'), (14, 0, 18, 'light_gray_carpet'), (14, 0, 19, 'light_gray_carpet'), (13, 0, 18, 'blue_carpet'), (13, 0, 16, 'light_gray_carpet'), (12, 0, 17, 'blue_carpet'), (12, 0, 18, 'blue_carpet'),
                           (15, 0, 18, 'blue_carpet'), (14, 0, 17, 'blue_carpet')):
        if k.get(x, h + y, z) in (None, 'air'):
            k.set(x, h + y, z, block)
    k.loot(14, h, 13, 'south', 'best')


def dorm_hall(k):
    """The low hall between the cores. Its glass roof looks up between them, straight at the kitchen."""
    for x in range(17, 39):
        for z in range(10, 32):
            wide = z <= 17
            if wide or 21 <= x <= 35:
                k.set(x, 0, z, 'smooth_stone').set(x, 1, z, k.paved(x, z, 2))
                edge = z in (10, 31) or x in (17, 38) and wide or z == 17 and not 21 < x < 35 or x in (21, 35) and z > 17
                k.fill(x, 2, z, x, 7, z, 'air')
                if edge:
                    post = (x - 17) % 3 == 0 if z in (10, 31) else z % 4 == 2
                    glass = z in (10, 31) or x in (17, 38)
                    k.fill(x, 2, z, x, 7, z, 'white_concrete' if post or not glass else PANES)
                    if glass and not post:
                        k.set(x, 7, z, 'white_concrete')
                    k.set(x, 8, z, PATINA)
                elif 22 <= x <= 34 and z > 11:
                    k.set(x, 8, z, 'waxed_weathered_cut_copper' if x % 4 == 0 else {'light_gray_stained_glass': 5, 'glass': 3} if k.rng.random() > 0.05 else 'air')
                else:
                    k.set(x, 8, z, SKIN)
    k.fill(16, 8, 9, 39, 8, 9, 'waxed_weathered_cut_copper_stairs[facing=south,half=top]')
    k.air(26, 2, 10, 29, 5, 10).fill(26, 6, 10, 29, 6, 10, 'white_concrete').door(26, 2, 10, 'north', 'waxed_weathered_copper_door', opened=True).door(29, 2, 10, 'north', 'waxed_weathered_copper_door', opened=True)
    k.air(27, 2, 31, 28, 4, 31).door(27, 2, 31, 'south', 'waxed_weathered_copper_door', double=True, opened=True)
    k.letters(36, 9, 10, 'north', 'BEDS')
    # From the hall into the stairs.
    legend = dict(k.seats('spruce', 'light_blue'), P=('white_concrete', 'light_blue_stained_glass', 'white_concrete'), K=('spruce_planks', PIGEON.replace('east', 'south') % (0, 2), PIGEON.replace('east', 'south') % (1, 4)),
                  q=('spruce_planks', 'white_carpet'), Q=('spruce_planks', 'bell[attachment=floor,facing=north]'), h=('spruce_slab[type=bottom]', 'light_blue_carpet'), H=('spruce_slab[type=bottom]',), g=('white_concrete', 'white_wool', None, None), o=('barrel[facing=up]', 'white_carpet'),
                  U=('light_blue_wool_stairs[facing=south]',), V=('light_blue_wool_stairs[facing=north]',), X=('light_blue_wool_stairs[facing=west]',), Y=('light_blue_wool_stairs[facing=east]',), O=('moss_block', 'flowering_azalea'), M=('moss_block', 'azalea'))
    k.plan(18, 2, 11, 'b...p..............p/'
                      'b.................../'
                      '....qqQ............./'
                      'e..............w.t.e/'
                      '.....n............../'
                      '.................../'
                      '..................../'
                      '..................../'
                      '........VVVV......../'
                      '.......YMOMMX......./'
                      '.......YOMMOX......./'
                      '........UUUU......../'
                      '..................../'
                      '..................../'
                      '....h............H../'
                      '....h............h../'
                      '....H............../'
                      '..................../'
                      '....PPPP....oo.g.oo./', legend)
    k.fill(18, 3, 16, 21, 3, 16, 'chiseled_bookshelf[facing=north,slot_1_occupied=true]').fill(18, 4, 16, 21, 4, 16, 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_5_occupied=true]').fill(18, 2, 16, 21, 2, 16, 'spruce_planks')
    k.loot(33, 2, 29, 'north').set(33, 3, 29, 'air')
    for x, z in ((20, 13), (35, 13), (24, 28), (32, 28), (24, 20), (32, 18)):
        k.set(x, 8, z, LAMP)
    # The first room was to go over the drive. It never came.
    k.note(22, 2, 14, 'Night porter', 'Rooms 1 to 19. Room 7 is out at the moment.', 'It went out on Tuesday at four. It has not come down yet, so we count it as a success.', facing='north')


def dorm_garden(k):
    """The way in, washing lines that still have sheets on them and a room that did come down."""
    # The cores open into the hall.
    k.air(20, 2, 24, 21, 3, 25).air(35, 2, 23, 36, 3, 24)
    for x in range(56):
        for z in range(10):
            if 19 <= x <= 36 and k.free(x, 0, z):
                k.set(x, 0, z, k.paved(x, z, 2))
    k.fill(25, 1, 9, 30, 1, 9, 'polished_andesite_stairs[facing=south]')
    for x, z in ((21, 7), (34, 7)):
        k.planter(x - 1, z - 1, x + 1, z + 1, 1, 1)
    for z in range(32, 47):
        for x in range(26, 30):
            if k.free(x, 0, z) and k.rng.random() < 0.85:
                k.set(x, 0, z, {'gravel': 2, 'coarse_dirt': 1, 'moss_block': 1})
    k.fill(31, 0, 35, 40, 0, 45, {'grass_block': 5, 'moss_block': 2, 'coarse_dirt': 1})
    k.wild()
    for z in (36, 40, 44):
        for x in (31, 40):
            k.set(x, 0, z, 'smooth_stone').fill(x, 1, z, x, 4, z, 'spruce_fence').set(x, 5, z, 'spruce_fence')
        k.fill(32, 4, z, 39, 4, z, 'iron_chain[axis=x]')
        for x in range(32, 40):
            if (x + z) % 5 not in (0, 3) or z == 36 and x < 35:
                k.fill(x, 3 if (x * z) % 3 else 2, z, x, 3, z, {'white_wool': 4, 'light_blue_wool': 1} if z != 44 else 'white_wool')
    # Room 12 came down behind the house and broke. Somebody keeps tools in it.
    dorm_room(k, 18, 37, 'sw', 1, 'west', 'light_blue', ('gray', 'kK..W/....p/M..../m..m./k..m./m....'), 12)
    for x, z in ((8, 40), (8, 41), (9, 40), (9, 41), (9, 42), (10, 39), (10, 40), (10, 41), (10, 42), (11, 41), (11, 42), (11, 43), (12, 42)):
        k.air(x, 6, z, x, 7, z)
        k.soft(x, 1, z, {'moss_carpet': 1, 'short_grass': 1})
    k.air(9, 4, 38, 11, 5, 38).air(10, 3, 38, 10, 3, 38).air(6, 3, 40, 6, 4, 41)
    k.rubble(10, 36, 1.6, 'white_concrete', 1, 1)
    k.vines(9, 0.16, on=('light_gray_concrete', 'smooth_stone', 'andesite', 'polished_tuff', 'white_concrete', 'waxed_weathered_cut_copper'))


# the workshop

# Five teeth of seven blocks, each two higher than the one before. The ring comes in from the back, bends upwards and goes out through the first tooth.
RX, RY, RZ, RR = 40, 21, 28, 16


def saw(z):
    """Tooth and place in the tooth of a line, with the height of the roof there."""
    i, j = divmod(z - 10, 7)
    return i, j, 14 + 2 * i - j


def workshop():
    k = Lot('workshop', 43, 'PURPOSE: where the parts of the rings were made. READS: a shed with a roof like a saw, five teeth of green copper with glass on the north side of each. Out of the first tooth '
            'comes half a ring, a hollow beam that was bent on the machine below and never cut off. It stands over the roof like a tail. PLACE: the door is in the north, left of the middle. '
            'Somebody can walk into the beam by the rolls and climb it to its open end.')
    works_shell(k)
    works_ring(k)
    works_rolls(k)
    works_floor(k)
    works_yard(k)
    k.crumbs()
    k.ways_in((22, 1, 0))
    return k


def works_shell(k):
    x0, x1 = 9, 46
    for z in range(10, 45):
        i, j, roof = saw(z)
        for x in range(x0, x1 + 1):
            lane = x in (26, 27) and z > 12 or z in (24, 25) and 13 < x < 36
            k.set(x, 0, z, 'yellow_concrete' if lane else 'polished_andesite' if x % 9 == 0 or j == 0 else {'smooth_stone': 6, 'light_gray_concrete': 3, 'stone': 1})
            k.set(x, roof, z, 'waxed_weathered_cut_copper_stairs[facing=north]' if j else 'waxed_weathered_cut_copper').set(x, roof - 1, z, {'white_concrete': 4, 'light_gray_concrete': 1} if j else 'waxed_weathered_cut_copper')
            # The glass of a tooth stands on the gutter of the one before.
            if j == 0:
                low = 9 if i == 0 else roof - 8
                pale = {'light_gray_stained_glass': 3, 'glass': 3, 'gray_stained_glass': 1}
                for y in range(low, roof - 1):
                    bar = (x - x0) % 4 == 1 or y == low
                    k.set(x, y, z, 'white_concrete' if bar else pale if k.rng.random() > (0.3 if i == 2 else 0.06) else 'air')
                if i:
                    k.set(x, low - 1, z, 'waxed_weathered_cut_copper').set(x, low - 2, z, 'polished_tuff')
        # The sides, with a pier on every line of columns.
        for x, out in ((x0, -1), (x1, 1)):
            for y in range(1, roof):
                glass = j in (2, 3, 4, 5) and 3 <= y <= 7
                k.set(x, y, z, 'polished_tuff' if y == 1 or j == 0 else (PANES if k.rng.random() > 0.07 else 'air') if glass else k.pick((x, z // 7, y // 4), SKIN) if y % 4 or y < 4 else 'light_gray_concrete')
            if j == 0 or z == 44:
                k.fill(x + out, 0, z, x + out, min(roof, 9 + 2 * i), z, 'white_concrete').set(x + out, min(roof, 9 + 2 * i) + 1, z, 'waxed_weathered_cut_copper_slab')
            elif j in (2, 3, 4, 5):
                k.set(x + out, 2, z, 'waxed_weathered_cut_copper_slab[type=top]').set(x + out, 8, z, 'waxed_weathered_cut_copper_stairs[facing=%s]' % ('east' if out < 0 else 'west'))
            if roof > 9 and j < 6:
                k.set(x + out, roof, z, 'waxed_weathered_cut_copper_slab[type=top]' if j % 2 else 'waxed_weathered_cut_copper_slab')
    # Front and back.
    for x in range(x0, x1 + 1):
        for y in range(1, 9):
            pier = (x - x0) % 6 == 0 or x == x1
            glass = 3 <= y <= 6 and not pier
            k.set(x, y, 10, 'polished_tuff' if y == 1 else 'white_concrete' if pier or y == 8 else PANES if glass and k.rng.random() > 0.05 else SKIN if not glass else 'air')
            if pier:
                k.set(x, y, 9, 'white_concrete').set(x, 0, 9, 'smooth_stone')
        for y in range(1, saw(44)[2]):
            pier = (x - x0) % 6 == 0 or x == x1
            k.set(x, y, 44, 'polished_tuff' if y == 1 else 'white_concrete' if pier else k.pick(('back', x // 6, y // 4), SKIN) if y % 4 or y < 4 else 'light_gray_concrete')
            if pier:
                k.set(x, y, 45, 'white_concrete').set(x, 0, 45, 'smooth_stone')
        k.set(x, 9, 9, 'waxed_weathered_cut_copper').set(x, 9, 8, 'waxed_weathered_cut_copper_stairs[facing=south,half=top]')
    k.letters(35, 10, 9, 'north', 'WORKS')
    # The door, a gate of four that stopped half way.
    k.air(20, 1, 9, 25, 5, 10).fill(19, 1, 9, 19, 6, 10, 'white_concrete').fill(26, 1, 9, 26, 6, 10, 'white_concrete').fill(19, 6, 9, 26, 6, 10, 'waxed_weathered_cut_copper')
    k.fill(24, 1, 10, 25, 5, 10, 'waxed_weathered_copper_grate').fill(20, 5, 10, 23, 5, 10, 'waxed_weathered_copper_grate')
    # Columns under the gutters.
    for z in (17, 24, 31, 38):
        i, j, roof = saw(z)
        for x in (18,) if z < 30 else (18, 27, 34):
            k.fill(x, 1, z, x, roof - 11, z, 'polished_tuff').set(x, 1, z, 'yellow_concrete').set(x, 2, z, 'black_concrete').set(x, roof - 10, z, 'waxed_weathered_cut_copper')
            k.set(x - 1, roof - 10, z, 'waxed_weathered_cut_copper_stairs[facing=east,half=top]').set(x + 1, roof - 10, z, 'waxed_weathered_cut_copper_stairs[facing=west,half=top]')
    # The gate the beam comes in through.
    k.air(35, 1, 44, 45, 9, 45).stripes(34, 1, 44, 34, 10, 44).stripes(46, 1, 44, 46, 10, 44).stripes(34, 10, 44, 46, 10, 44)


def works_ring(k):
    """The beam: five blocks square and hollow. It lies along the rollers, then goes round half a circle and a little more."""
    def place(y, z):
        if z >= RZ and y < RY - 5:
            return (RY - RR) - y, 0.0
        a = math.degrees(math.atan2(RZ - z, RY - y))
        return math.hypot(y - RY, z - RZ) - RR, a if a >= -90 else a + 360
    # The roof tore open round it.
    for x in range(RX - 5, RX + 6):
        for y in range(9, 16):
            for z in range(11, 20):
                e, a = place(y, z)
                if 25 < a < 90 and abs(e) < 4.2 + k.noise(x, z, 0.8, 5) and abs(x - RX) < 4.6 + k.noise(y, z, 0.8, 3):
                    k.set(x, y, z, 'air')
    for y in range(1, 43):
        for z in range(7, 48):
            e, a = place(y, z)
            if abs(e) >= 2.9 or a > 199 or a < 0:
                continue
            straight = a == 0
            for x in range(RX - 3, RX + 4):
                dx = abs(x - RX)
                if dx == 3:
                    # What stood where it goes through the roof is gone.
                    if a > 40 and y > 8 and k.rng.random() < 0.6:
                        k.set(x, y, z, 'air')
                    continue
                if abs(e) < 1.5 and dx < 2:
                    k.set(x, y, z, 'air')
                    continue
                gone = (e > 1.4 and dx < 2 and 82 < a < 100) or (x == RX - 2 and abs(e) < 1.5 and 112 < a < 127) or (e > 1.4 and dx < 2 and 150 < a < 176 and k.noise(x, z + y, 0.9, 6) > -0.35) or (e < -1.4 and dx in (1, 2) and 160 < a < 179) or (dx == 2 and abs(e) < 1.5 and 160 < a < 172)
                if gone:
                    k.set(x, y, z, 'air')
                    continue
                joint = (z - RZ) % 5 == 0 if straight else a % 18 < 3.7
                edge = dx == 2 and abs(e) > 1.4
                k.set(x, y, z, DARK if joint else 'waxed_weathered_cut_copper' if edge else k.pick(('ring', (z - RZ) // 5 if straight else int(a // 18) + 50, dx == 2, e > 0), SKIN))
    # Rungs along one side, from where the floor gets too steep to where the inner side becomes the floor.
    last = None
    for y in range(8, 35):
        z = round(RZ - math.sqrt(RR * RR - (y - RY) ** 2))
        for q in {z, last if last is not None else z}:
            if k.empty(RX + 1, y, q):
                k.set(RX + 1, y, q, 'ladder[facing=west]')
                if k.empty(RX + 2, y, q):
                    k.set(RX + 2, y, q, 'white_concrete')
        last = z
    for y, z, x in ((7, 36, 39), (9, 19, 39), (15, 11, 39), (28, 11, 39), (39, 24, 40)):
        if not k.empty(x, y, z):
            k.set(x, y, z, LAMP)
    # The far end.
    k.loot(40, 36, 31, 'north', 'best')
    k.set(39, 36, 31, 'barrel[facing=up]').soft(39, 37, 31, 'lantern')


def works_rolls(k):
    """The machine that bends: one great roll over the beam and two under it, between two frames."""
    for x in range(35, 46):
        for y in range(6, 17):
            for z in range(23, 34):
                d = math.hypot(y - 11, z - 28)
                if x in (36, 37, 43, 44) and d < 4.4 or 38 <= x <= 42 and d < 3.5:
                    k.set(x, y, z, 'waxed_weathered_cut_copper' if d < 1 else 'polished_deepslate' if x in (36, 44) and d > 3.4 else {'iron_block': 1, 'light_gray_concrete': 3} if 38 <= x <= 42 else 'orange_concrete' if (int(math.degrees(math.atan2(y - 11, z - 28))) // 45) % 2 else 'white_concrete')
    for x in (35, 45):
        for z, lean in ((23, 1), (33, -1)):
            for y in range(1, 14):
                q = z + lean * (y // 3)
                k.fill(x, y, q, x, y, q + lean, 'yellow_concrete' if y % 4 < 2 else 'black_concrete')
        k.fill(x, 11, 26, x, 13, 30, 'polished_deepslate').set(x, 11, 28, 'waxed_copper_block')
    k.wheel(34, 11, 28, 4.4, 'x', 'waxed_weathered_cut_copper', 'waxed_weathered_copper_grate', 'waxed_copper_block', teeth=12, tooth='waxed_weathered_cut_copper')
    k.wheel(34, 4, 25, 2.4, 'x', 'orange_concrete', 'orange_concrete', 'waxed_copper_block')
    # Rollers under the straight part.
    for z in range(29, 48):
        for x in (37, 43):
            k.set(x, 1, z, 'polished_tuff' if z % 3 == 0 else 'air').set(x, 2, z, 'yellow_concrete' if z % 6 < 3 else 'black_concrete')
        if z % 2:
            k.fill(38, 2, z, 42, 2, z, 'polished_basalt[axis=x]')
        if z > 44:
            k.fill(37, 0, z, 43, 0, z, 'smooth_stone')
    for z in (24, 26, 28):
        k.fill(37, 1, z, 43, 2, z, 'polished_basalt[axis=x]')
    # A plate is off beside the rolls. Crates lead up to it.
    k.air(38, 4, 34, 38, 6, 36).air(37, 1, 34, 37, 2, 36)
    k.fill(37, 1, 35, 37, 3, 35, 'barrel[facing=up]').fill(36, 1, 35, 36, 2, 35, 'spruce_planks').fill(35, 1, 35, 35, 1, 35, 'barrel[facing=up]').fill(36, 1, 36, 37, 1, 36, 'spruce_planks').fill(37, 1, 34, 37, 3, 34, 'spruce_planks')


def works_floor(k):
    """What was made here and by whom."""
    # The tool counter. Every tool has its painted place on the board. One place is empty.
    k.fill(10, 1, 18, 16, 1, 18, 'light_gray_concrete').fill(10, 2, 18, 16, 4, 18, BARS).fill(17, 1, 11, 17, 1, 17, 'spruce_planks').fill(17, 4, 11, 17, 4, 18, 'waxed_weathered_cut_copper').fill(17, 3, 11, 17, 3, 12, BARS).fill(17, 3, 16, 17, 3, 18, BARS).fill(17, 1, 18, 17, 3, 18, 'light_gray_concrete')
    k.air(12, 1, 18, 12, 2, 18).set(12, 3, 18, 'light_gray_concrete')
    legend = dict(k.seats('spruce'), S=('spruce_planks', 'barrel[facing=south]', 'spruce_slab[type=bottom]'), R=('spruce_planks', 'waxed_copper_block', 'spruce_slab[type=bottom]'), T=('spruce_planks', 'composter', 'spruce_slab[type=bottom]'), g=('grindstone[face=floor,facing=east]',), a=('anvil[facing=north]',))
    k.plan(10, 1, 11, '..STRS./......./......./......./....g../......./.a.....', legend)
    for z in range(11, 18):
        for y in range(1, 6):
            k.set(9, y, z, 'white_concrete')
    for y, z, block in ((4, 11, 'iron_bars'), (3, 12, 'tripwire_hook[facing=east]'), (4, 12, 'tripwire_hook[facing=east]'), (4, 13, 'lever[face=wall,facing=east]'), (3, 13, 'tripwire_hook[facing=east]'), (3, 14, 'lever[face=wall,facing=east]'), (4, 14, 'lever[face=wall,facing=east,powered=true]'),
                        (3, 16, 'tripwire_hook[facing=east]'), (4, 16, 'iron_bars'), (3, 17, 'lever[face=wall,facing=east]'), (4, 17, 'tripwire_hook[facing=east]')):
        k.set(10, y, z, block)
    k.set(9, 3, 15, 'orange_concrete').set(9, 4, 15, 'orange_concrete')
    k.note(17, 2, 14, 'Tool counter', 'The left handed screwdriver is not here.\nAsk at the other end of the ring.', 'I did. They sent me back here.', 'Then it works. New people keep moving, so we call it a success.', facing='east')
    # Three stalls along the wall: one for welding, one for striped paint, one for the glass hammer.
    for z in (19, 23, 27, 31):
        k.fill(10, 1, z, 14, 3, z, 'light_gray_concrete').fill(10, 4, z, 14, 4, z, 'waxed_weathered_cut_copper')
    k.plan(10, 1, 20, 'Fi.../F..c./Fi...', {'F': ('blast_furnace[facing=east,lit=true]', 'blast_furnace[facing=east]', 'polished_tuff'), 'i': ('iron_bars', 'iron_bars'), 'c': ('campfire[lit=false]',)})
    k.fill(14, 1, 20, 14, 3, 20, 'orange_stained_glass_pane').fill(14, 1, 22, 14, 3, 22, 'orange_stained_glass_pane')
    k.fill(10, 1, 24, 10, 1, 26, 'polished_diorite')
    for j, z in enumerate((24, 25, 26)):
        k.fill(10, 2, z, 10, 4, z, ('white_concrete', 'red_concrete', 'white_concrete')[j]).set(11, 1, z, ('red_concrete', 'white_concrete', 'red_concrete')[j])
    k.set(12, 1, 26, 'water_cauldron[level=2]').set(13, 1, 24, 'barrel[facing=up]').set(13, 2, 24, 'red_carpet')
    k.fill(11, 1, 29, 12, 1, 29, 'polished_deepslate').set(12, 2, 29, 'glass').set(11, 2, 29, 'light_blue_stained_glass').set(12, 3, 29, 'glass').set(11, 3, 29, 'glass').set(10, 1, 28, 'barrel[facing=up]').set(10, 1, 30, LAMP)
    k.scatter(11, 28, 14, 30, 1, {'glass_pane': 1}, 0.0)
    # Machines on the open floor, driven from one shaft under the second gutter.
    k.fill(19, 8, 24, 33, 8, 24, 'polished_basalt[axis=x]')
    for x, r in ((21, 1.2), (25, 2.3), (31, 1.2)):
        k.wheel(x, 8, 24, r, 'x', 'waxed_copper_block', 'waxed_copper_block')
        for z in (23, 25):
            k.fill(x, 3, z, x, 8 - int(r), z, 'iron_chain[axis=y]')
    # A lathe with a half turned shaft.
    k.fill(19, 1, 21, 25, 1, 22, 'polished_tuff').fill(19, 2, 21, 19, 3, 22, 'waxed_weathered_cut_copper').set(25, 2, 21, 'waxed_weathered_cut_copper').fill(20, 2, 21, 21, 2, 21, 'waxed_copper_block').fill(22, 2, 21, 24, 2, 21, 'lightning_rod[facing=east]').set(23, 2, 22, 'lever[face=floor,facing=east]')
    # A press.
    k.fill(20, 1, 28, 22, 1, 29, 'polished_deepslate').fill(20, 2, 29, 20, 5, 29, 'orange_concrete').fill(22, 2, 29, 22, 5, 29, 'orange_concrete').fill(20, 5, 28, 22, 5, 29, 'orange_concrete').set(21, 4, 28, 'piston[facing=down,extended=false]').set(21, 2, 28, 'heavy_weighted_pressure_plate').set(21, 2, 29, 'polished_deepslate')
    # Saw bench and drill.
    k.fill(29, 1, 41, 32, 1, 41, 'spruce_slab[type=top]').set(30, 1, 41, 'stonecutter[facing=south]').set(32, 2, 41, 'stripped_spruce_log[axis=x]').set(33, 1, 41, 'stripped_spruce_log[axis=x]')
    k.set(31, 1, 38, 'polished_tuff').fill(31, 1, 39, 31, 5, 39, 'polished_tuff').set(31, 5, 38, 'waxed_weathered_cut_copper').set(31, 4, 38, 'lightning_rod[facing=down]').set(32, 1, 38, 'spruce_slab[type=top]')
    # The foreman's box on its legs, with a view of everybody.
    k.fill(10, 6, 34, 17, 6, 41, 'spruce_planks').ring(10, 7, 34, 17, 9, 41, 'light_gray_stained_glass').fill(10, 10, 34, 17, 10, 41, 'waxed_weathered_cut_copper')
    for x, z in ((10, 34), (17, 34), (17, 41), (10, 41)):
        k.fill(x, 1, z, x, 9, z, 'polished_tuff')
    k.ring(10, 7, 34, 17, 7, 41, 'white_concrete').air(17, 7, 36, 17, 8, 37)
    k.flight(18, 1, 41, 'north', 6, 1, 'spruce_stairs')
    k.plan(11, 7, 35, 'D..bb./L.n.../d...../....../...K.s/.kK..t', k.seats('spruce'))
    k.loot(12, 7, 40, 'north')
    k.fill(11, 1, 35, 16, 1, 40, 'air')
    k.shelving(11, 1, 40, 'north', 5, 4)
    # Under the broken tooth it has rained for years.
    for x in range(20, 32):
        for z in range(31, 43):
            i, j, roof = saw(z)
            d = math.hypot(x - 25.5, (z - 36) * 1.2) + 1.6 * k.noise(x, z, 0.6, 7)
            if d < 4.6 and z > 31:
                for y in range(roof - 1, roof + 1):
                    k.set(x, y, z, 'air')
            if d < 4.9:
                k.set(x, 0, z, 'water' if d < 1.8 else {'moss_block': 4, 'grass_block': 3, 'coarse_dirt': 1})
                if d > 1.9 and k.rng.random() < 0.55:
                    k.soft(x, 1, z, {'short_grass': 4, 'fern': 3, 'moss_carpet': 2, 'azalea': 1})
    k.tree(23, 1, 34, 9, 'birch_log', 'birch_leaves', 2.6)
    for x, y, z, block in ((29, 1, 38, 'waxed_weathered_cut_copper_stairs[facing=south]'), (28, 1, 39, 'white_concrete'), (29, 1, 39, 'waxed_weathered_cut_copper'), (21, 1, 39, 'waxed_weathered_cut_copper_stairs[facing=east]'), (22, 1, 40, 'white_concrete'), (30, 1, 36, 'white_concrete_slab')):
        k.set(x, y, z, block)
    # The curve of the beam at its full size, drawn on the floor to check it by.
    for x in range(18, 37):
        for z in range(11, 31):
            r = math.hypot(x - 35, z - 30)
            if (abs(r - 16) < 0.5 or abs(r - 13) < 0.5 or x == 35 and z % 2 == 0) and k.empty(x, 1, z):
                k.set(x, 0, z, 'orange_concrete' if r > 14 else 'white_concrete')
    k.set(34, 1, 29, 'spruce_slab[type=top]').set(34, 2, 29, 'white_carpet').set(33, 1, 29, 'spruce_stairs[facing=west]')
    # Lamps on long chains, a row to every tooth.
    for i in range(5):
        for x in range(13, 37, 5):
            z = 14 + 7 * i
            roof = saw(z)[2]
            if k.empty(x, roof - 2, z) and k.empty(x, 7, z) and not k.empty(x, roof - 1, z) and not (x < 19 and z > 32):
                k.fill(x, 8, z, x, roof - 2, z, 'iron_chain[axis=y]').set(x, 7, z, LAMP if k.rng.random() < 0.72 else 'waxed_copper_bulb[lit=false]')
    k.lockers(36, 1, 11, 'south', 6)


def works_yard(k):
    for x in range(56):
        for z in range(9):
            if 18 <= x <= 27 and k.free(x, 0, z):
                k.set(x, 0, z, k.paved(x, z, 4))
    for z in (9,):
        for x in range(9, 47):
            k.soft(x, 0, z, 'smooth_stone')
    # A quarter of a ring that was bent the wrong way, laid out on blocks in front of the house.
    for x in range(30, 56):
        for z in range(0, 9):
            r, a = math.hypot(x - 42, z - 14), math.degrees(math.atan2(x - 42, 14 - z))
            if abs(r - 11) < 1.6 and -52 < a < 52:
                k.set(x, 0, z, 'gravel')
                k.set(x, 1, z, DARK if abs(a) % 17 < 5 else 'white_concrete' if abs(r - 11) < 0.8 else 'waxed_weathered_cut_copper')
                if abs(r - 11) < 0.9:
                    k.set(x, 2, z, DARK if abs(a) % 17 < 5 else 'white_concrete' if a < 30 else 'moss_block')
    k.wild()
    # Bars in a rack along the west side.
    k.fill(3, 0, 12, 5, 0, 28, {'gravel': 2, 'coarse_dirt': 1, 'moss_block': 1})
    for z in (15, 20, 25):
        k.set(4, 0, z, 'smooth_stone').fill(4, 1, z, 4, 4, z, 'polished_tuff').set(3, 2, z, 'polished_tuff').set(3, 4, z, 'polished_tuff')
    k.fill(3, 3, 13, 3, 3, 27, 'polished_basalt[axis=z]').fill(3, 5, 14, 3, 5, 26, 'waxed_copper_block').fill(5, 1, 14, 5, 1, 25, 'polished_basalt[axis=z]')
    k.hang(0.05, 'vine', None, 3)
    k.vines(8, 0.12, on=('white_concrete', 'light_gray_concrete', 'polished_calcite', 'polished_tuff'))
    for (x, y, z), role in list(k.b.grid.items()):
        if abs(x - RX) < 2 and role != 'air' and 'vine' in k.get(x, y, z):
            k.set(x, y, z, 'air')


# the generator

# The hall is half a barrel along x and the chimney stands east of it. The shaft lies across the hall, nine high. It carried three wheels side by side.
GZ, GR, STACK, SHAFT = 27, 13, (48, 27), 18


def generator():
    k = Lot('generator', 46, 'PURPOSE: the power house. READS: a long half round hall with a fan of glass at each end and a thin chimney beside it. High up round the chimney hangs a copper flywheel like a '
            'ring somebody threw. There were three wheels in the hall. The middle one rolled the whole length of it, out through the glass at the end and up the coal. PLACE: the door is in the north. A dark passage with '
            'arrows on the floor leads to the far end of the hall. The smoke duct behind the boiler leads into the chimney. Rungs in it lead up to the wheel.')
    power_hall(k)
    power_front(k)
    power_machines(k)
    power_chimney(k)
    power_yard(k)
    k.crumbs()
    k.ways_in((21, 1, 0))
    return k


def flywheel(k, c, n, up, broken=(), mix=None, r=8.0):
    """A copper wheel with six spokes round c. n is its axle and up the direction in its plane where the first spoke points. broken lists spokes that are gone."""
    mix = mix or {'waxed_cut_copper': 4, 'waxed_copper_block': 2, 'waxed_exposed_cut_copper': 1}
    size = math.sqrt(sum(a * a for a in n))
    n = [a / size for a in n]
    d = sum(a * b for a, b in zip(up, n))
    e = [a - d * b for a, b in zip(up, n)]
    size = math.sqrt(sum(a * a for a in e))
    e = [a / size for a in e]
    f = [n[1] * e[2] - n[2] * e[1], n[2] * e[0] - n[0] * e[2], n[0] * e[1] - n[1] * e[0]]

    def paint(x, y, z):
        p = (x - c[0], y - c[1], z - c[2])
        h, u, v = (sum(a * b for a, b in zip(p, q)) for q in (n, e, f))
        far = math.hypot(u, v)
        if far > r + 0.6 or abs(h) > 1.9:
            return None
        if far > r - 2 and abs(h) < 1.45:
            return 'waxed_copper_block' if far < r - 1.1 else 'waxed_weathered_cut_copper' if int(math.degrees(math.atan2(v, u)) % 30) < 4 else mix
        if far < 2.3 and abs(h) < 1.9:
            return 'waxed_copper_block' if far > 1.2 else 'polished_deepslate'
        for i in range(6):
            if i not in broken:
                a = math.radians(60 * i)
                along, off = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
                if along > 0 and abs(off) < 0.72 and abs(h) < 0.85:
                    return 'waxed_exposed_cut_copper'
        return None
    b = r + 2
    k.each((c[0] - b, max(1, c[1] - b), c[2] - b, c[0] + b, c[1] + b, c[2] + b), paint)


def power_hall(k):
    x0, x1 = 5, 37
    for x in range(x0, x1 + 1):
        for z in range(GZ - GR, GZ + GR + 1):
            k.set(x, 0, z, 'polished_andesite' if x % 8 == 1 or z == GZ else {'smooth_stone': 4, 'light_gray_concrete': 3, 'stone': 1})
    hole = lambda x, y, z: (x > 33 or y > 15 and x > 27) and abs(z - GZ) < 3.8 + 1.1 * k.noise(y, z * 0.3 + x, 0.7, 4)
    gone = lambda x, y, z: hole(x, y, z) or z > 33 and y > 6 and math.hypot(x - 17, y - 11, z - 37) < 3.6 + k.noise(x, y + z, 0.8, 2)
    ribs = [x for x in range(x0, x1 + 1, 4)]
    k.barrel(x0, x1, 5, GZ, GR, ribs, {'white_concrete': 6, 'polished_calcite': 2, 'light_gray_concrete': 2}, rib='waxed_weathered_cut_copper', seam='polished_deepslate', glass='light_gray_stained_glass', half=1.6, gone=gone, live=0.72)
    for x in range(x0, x1 + 1):
        for z, out in ((GZ - GR, -1), (GZ + GR, 1)):
            for y in range(1, 5):
                if not gone(x, y, z):
                    k.set(x, y, z, 'polished_tuff' if y == 1 else 'waxed_weathered_cut_copper' if x in ribs else 'polished_deepslate' if y == 4 else SKIN)
            if x in ribs:
                k.fill(x, 0, z + out, x, 6, z + out, 'waxed_weathered_cut_copper')
    # Both ends are fans of glass.
    for x in (x0, x1):
        for z in range(GZ - GR, GZ + GR + 1):
            for y in range(1, 5 + GR):
                r = math.hypot(z - GZ, max(0, y - 5))
                if r > GR - 0.6 or hole(x, y, z):
                    continue
                a = math.degrees(math.atan2(max(0, y - 5), z - GZ))
                ray = min(abs(a - q) for q in (0, 30, 60, 90, 120, 150, 180)) * math.pi / 180 * r < 0.55
                wall = y < 5
                block = 'polished_tuff' if y == 1 else SKIN if wall else 'white_concrete' if ray or abs(r - 4.5) < 0.55 or abs(r - 9) < 0.5 else 'waxed_weathered_cut_copper' if r < 4 else {'orange_stained_glass': 1, 'light_gray_stained_glass': 5, 'glass': 2} if k.rng.random() > 0.06 else 'air'
                k.set(x, y, z, block)
                if block == 'white_concrete' and not wall or wall and (z - GZ) % 4 == 0:
                    k.set(x - 1 if x == x0 else x + 1, y, z, 'white_concrete')
            k.set(x - 1 if x == x0 else x + 1, 0, z, 'smooth_stone')
    k.air(6, 1, GZ - GR + 1, 36, 4, GZ + GR - 1)


def power_front(k):
    """The low front building: a lobby with hooks for torches, a room for the batteries and from the lobby the dark passage."""
    for x in range(4, 28):
        for z in range(8, 14):
            k.set(x, 0, z, k.paved(x, z, 1))
            edge = x in (4, 27) or z == 8
            pier = (x - 4) % 4 == 3 if z == 8 else z in (8, 13)
            for y in range(1, 7):
                k.set(x, y, z, 'air' if not edge else 'polished_tuff' if y == 1 else 'white_concrete' if pier or y == 6 else SKIN if y in (2, 5) else PANES)
            k.set(x, 7, z, SKIN if not edge else 'waxed_weathered_cut_copper')
            if pier and z == 8 and x not in (19, 23):
                k.fill(x, 0, 7, x, 6, 7, 'white_concrete')
    k.fill(3, 7, 7, 28, 7, 7, 'waxed_weathered_cut_copper').fill(3, 7, 6, 28, 7, 6, 'waxed_weathered_cut_copper_stairs[facing=south,half=top]')
    k.letters(27, 8, 7, 'north', 'POWER')
    k.air(20, 1, 8, 22, 4, 8).fill(19, 1, 7, 19, 6, 8, 'white_concrete').fill(23, 1, 7, 23, 6, 8, 'white_concrete').door(20, 1, 8, 'north', 'waxed_weathered_copper_door', opened=True)
    # The lobby. Six hooks for six torches, one of them painted round.
    k.fill(15, 1, 9, 15, 6, 13, LINING).air(15, 1, 11, 15, 2, 11)
    k.fill(16, 1, 13, 26, 6, 13, LINING)
    for i in range(6):
        k.set(16 + i if i < 3 else 20 + i, 3, 12, 'tripwire_hook[facing=north]')
        k.set(16 + i if i < 3 else 20 + i, 4, 13, 'waxed_copper_block')
    k.fill(24, 2, 13, 24, 4, 13, 'orange_concrete')
    k.air(20, 1, 13, 21, 3, 14)
    k.plan(16, 1, 9, 'e......p.../e........t./......../...........', k.seats('spruce'))
    k.note(23, 1, 10, 'If the light goes out', 'One. Take the wind up torch from its hook.\nTwo. Follow the arrows to the generator.', 'Three. Start the generator. It is dark in there, so you need the torch.', 'Wheel three left on Friday and took the torch along. It found the chimney in the dark at once.', facing='west')
    # Batteries.
    for x in range(6, 14, 2):
        k.fill(x, 1, 12, x, 3, 12, 'waxed_oxidized_copper').set(x, 4, 12, 'lightning_rod[facing=up]').fill(x, 1, 9, x, 2, 9, 'waxed_oxidized_copper').set(x, 3, 9, 'lightning_rod[facing=up]')
        k.set(x + 1, 4, 12, 'waxed_copper_bulb[lit=%s]' % ('true' if x == 10 else 'false'))
    k.loot(5, 1, 11, 'east')
    k.set(13, 1, 11, 'water_cauldron[level=1]')
    # The passage: no window, no lamp. Somebody painted arrows. Moss lights glow a little.
    k.fill(6, 1, 18, 22, 4, 18, 'polished_deepslate').fill(22, 1, 15, 22, 4, 18, 'polished_deepslate').fill(6, 5, 15, 22, 5, 18, 'polished_deepslate').fill(6, 1, 14, 22, 4, 14, 'polished_deepslate').air(20, 1, 14, 21, 3, 14)
    k.fill(9, 1, 18, 9, 4, 24, 'polished_deepslate').fill(6, 5, 18, 9, 5, 24, 'polished_deepslate').air(6, 1, 18, 8, 4, 24)
    for y in range(1, 6):
        k.fill(5, y, 15, 5, y, 24, 'polished_deepslate')
    for x in range(6, 22):
        for z in range(15, 25):
            if z < 18 or x < 9:
                k.set(x, 0, z, 'gray_concrete')
    for x in (18, 13):
        for dx, z in ((-1, 16), (0, 15), (0, 16), (0, 17), (1, 16), (2, 16)):
            k.set(x + dx, 0, z, 'yellow_concrete')
        k.set(x, 2, 17, 'glow_lichen[south=true]')
    for dx, dz in ((0, 1), (-1, 0), (0, 0), (1, 0), (0, -1), (0, -2)):
        k.set(7 + dx, 0, 20 + dz, 'yellow_concrete')
    k.set(6, 2, 21, 'glow_lichen[west=true]')
    k.set(21, 1, 17, 'barrel[facing=up]').set(16, 1, 17, 'spruce_stairs[facing=south]').set(12, 1, 15, 'cobweb').set(19, 4, 16, 'waxed_copper_bulb[lit=false]').set(10, 4, 16, 'waxed_copper_bulb[lit=false]').set(8, 1, 23, 'spruce_slab[type=top]').set(8, 2, 23, 'flower_pot')


def power_machines(k):
    """The shaft with two wheels on it and a gap where the third was, the generator, two boilers and a gallery for the man with the levers."""
    y = 9
    for z in (24, 30, 36):
        for x in range(SHAFT - 6, SHAFT + 7):
            for h in range(1, 9):
                if abs(x - SHAFT) <= 5.5 - h / 2:
                    k.set(x, h, z, ('yellow_concrete' if (x + z) % 4 < 2 else 'black_concrete') if h == 1 else 'waxed_weathered_cut_copper' if abs(x - SHAFT) > 4.5 - h / 2 else {'polished_tuff': 4, 'tuff_bricks': 1})
        k.fill(SHAFT - 1, y, z, SHAFT + 1, y + 1, z, 'waxed_copper_block')
    k.fill(SHAFT, y, 18, SHAFT, y, 25, 'polished_deepslate').fill(SHAFT, y, 30, SHAFT, y, 38, 'polished_deepslate').set(SHAFT, y, 29, 'waxed_copper_block')
    flywheel(k, (SHAFT, 9, 21), (0, 0, 1), (0.3, 1, 0), r=7.8)
    flywheel(k, (SHAFT, 9, 33), (0, 0, 1), (-0.2, 1, 0), r=7.8)
    # The generator sits at the south end of the shaft, a drum of windings.
    for x in range(12, 25):
        for h in range(3, 15):
            for z in (37, 38, 39):
                d = math.hypot(h - 9, x - SHAFT)
                if d < 4.6 and math.hypot(z - GZ, h - 5) < 12.4:
                    k.set(x, h, z, 'waxed_copper_block' if 2.4 < d <= 3.7 and int(math.degrees(math.atan2(h - 9, x - SHAFT)) // 20) % 2 else 'polished_deepslate' if d <= 3.7 else 'orange_concrete')
    k.fill(SHAFT - 3, 1, 37, SHAFT + 3, 4, 39, 'polished_tuff')
    # Two boilers. The one in the south never went out. The one in the north was cold, so somebody slept in it.
    for n, cz in enumerate((36, 18)):
        for x in range(26, 36):
            for h in range(1, 9):
                for z in range(cz - 4, cz + 5):
                    d = math.hypot(h - 4, z - cz)
                    if d < 3.5 and k.empty(x, h, z) and z > 14:
                        inside = n and d < 2.6 and x > 26
                        k.set(x, h, z, 'air' if inside else 'waxed_weathered_cut_copper' if x in (26, 35) or x == 31 and d > 2.4 else 'orange_concrete' if h == 4 and not n else {'light_gray_concrete': 3, 'white_concrete': 2})
        k.fill(26, 1, cz - 2, 35, 1, cz + 2, 'tuff_bricks')
    for z in (35, 37):
        k.set(26, 2, z, 'blast_furnace[facing=west,lit=true]').set(26, 3, z, 'waxed_weathered_copper_bars')
    k.fill(30, 7, 36, 30, 13, 36, 'waxed_weathered_cut_copper').scatter(23, 33, 25, 39, 1, {'coal_block': 1, 'black_carpet': 3}, 0.4)
    k.fill(35, 2, 17, 35, 4, 19, 'air').set(36, 1, 18, 'polished_tuff_stairs[facing=west]').set(36, 1, 17, 'polished_tuff').set(36, 1, 19, 'barrel[facing=up]')
    k.set(28, 2, 17, 'red_bed[part=head,facing=west]').set(29, 2, 17, 'red_bed[part=foot,facing=west]').set(28, 2, 19, 'barrel[facing=up]').set(28, 3, 19, 'lantern').set(30, 2, 19, 'bookshelf').set(32, 2, 18, 'orange_carpet').set(31, 2, 18, 'orange_carpet')
    k.loot(27, 2, 18, 'east')
    # The gallery over the passage.
    k.flight(6, 1, 29, 'north', 5, 1, 'spruce_stairs')
    k.guard(5, BARS, lambda x, z: 5 < x < 23 and 14 < z < 25, {(6, 24)})
    for x in range(7, 21):
        k.set(x, 6, 15, 'polished_tuff')
        if x % 3:
            k.set(x, 7, 15, k.rng.choice(['waxed_copper_bulb[lit=true]', 'waxed_copper_bulb[lit=false]', 'black_glazed_terracotta[facing=south]', 'observer[facing=north]', 'black_concrete']))
        k.set(x, 6, 16, 'lever[face=wall,facing=south%s]' % (',powered=true' if x % 4 else ''))
    k.set(12, 6, 17, 'spruce_stairs[facing=south]').set(8, 6, 22, 'spruce_slab[type=top]').set(8, 7, 22, 'candle[candles=3,lit=true]').set(7, 6, 23, 'spruce_stairs[facing=west]')
    # The way the wheel took: a groove down the middle of the floor and out of the end.
    for x in range(12, 38):
        for z in range(24, 31):
            off = abs(z - GZ)
            if off < 1.6:
                k.set(x, 0, z, {'gravel': 3, 'cracked_stone_bricks': 1, 'cobblestone': 2})
            elif off < 2.6 and k.rng.random() < 0.3:
                k.set(x, 0, z, 'cracked_stone_bricks')
            if x > 28 and off > 1.5 and k.noise(x, z, 0.7, 3) > -0.1:
                k.set(x, 0, z, GREEN)
                k.soft(x, 1, z, k.rng.choice(['short_grass', 'fern', 'moss_carpet', 'air', 'air']))
    for x, z, h in ((35, 23, 2), (36, 24, 1), (34, 31, 1), (36, 31, 2), (33, 23, 1)):
        k.fill(x, 1, z, x, h, z, {'white_concrete': 2, 'light_gray_concrete': 1})
    for x, z, on in ((11, 27, 1), (24, 27, 1), (30, 25, 0), (30, 31, 1), (24, 34, 0), (25, 20, 1), (14, 31, 1), (12, 23, 1)):
        k.pendant(x, 8, z, LAMP if on else 'waxed_copper_bulb[lit=false]')


def power_chimney(k):
    """The duct, the chimney and the wheel round it."""
    cx, cz = STACK
    # The duct from behind the boiler, round one corner. Everything in it is black.
    def duct(x, z):
        return 37 <= x <= cx + 2 and 34 <= z <= 38 or cx - 2 <= x <= cx + 2 and cz + 3 <= z <= 38
    for x in range(37, cx + 3):
        for z in range(cz + 3, 39):
            if duct(x, z):
                wall = not all(duct(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) and x > 37
                for y in range(6):
                    k.set(x, y, z, 'blackstone' if y == 0 else ('waxed_weathered_cut_copper' if (x + z) % 4 == 1 else 'tuff_bricks') if wall or y == 5 else 'air')
    k.fill(37, 1, 34, 37, 5, 34, 'tuff_bricks').fill(37, 1, 38, 37, 5, 38, 'tuff_bricks').air(37, 1, 35, 37, 3, 37)
    k.air(cx - 1, 1, cz + 2, cx + 1, 3, cz + 4)
    k.scatter(38, 35, cx + 1, 37, 1, {'black_carpet': 4, 'coal_block': 1}, 0.35)
    k.set(42, 4, 36, LAMP)
    for y in range(0, 46):
        for a in range(-4, 5):
            for b in range(-4, 5):
                far = max(abs(a), abs(b))
                foot = 3 if y < 7 else 2
                if y and b > 1 and abs(a) < 2 and y < 4:
                    continue
                if far > foot or abs(a) == foot == abs(b) or y > 43 + k.noise(a, b, 1.2, 1):
                    continue
                if far < 2 and y:
                    k.set(cx + a, y, cz + b, 'air')
                    continue
                band = y > 33 and (y - 34) // 3 % 2 == 0
                k.set(cx + a, y, cz + b, 'orange_concrete' if band else 'waxed_weathered_cut_copper' if y in (6, 7, 20) else 'polished_tuff' if y < 6 else k.pick((a, b, y // 5), {'white_concrete': 3, 'calcite': 1, 'light_gray_concrete': 1}))
    wheel = (cx - 3.3, 29.0, cz - 3.3)
    flywheel(k, wheel, (0.3, 1, 0.3), (-1, 0, -1), broken=(3,), mix={'waxed_exposed_cut_copper': 4, 'waxed_exposed_copper': 2, 'waxed_weathered_cut_copper': 1}, r=8.6)
    # Where it struck, the wall is open. A grate has caught there and makes a floor.
    top = max(y for y in range(24, 34) if not k.empty(cx - 3, y, cz - 2)) + 1
    k.fill(cx - 1, top - 1, cz - 1, cx + 1, top - 1, cz + 1, 'waxed_weathered_copper_grate')
    k.air(cx - 1, top, cz - 1, cx + 1, top + 4, cz + 1).air(cx - 2, top, cz - 1, cx - 2, top + 2, cz).air(cx - 1, top, cz - 2, cx, top + 2, cz - 2)
    for y in range(1, top + 1):
        k.set(cx + 1, y, cz, 'ladder[facing=west]')
    k.set(cx + 2, top, cz, 'white_concrete')
    for y in (10, 20):
        k.set(cx - 1, y, cz + 2, LAMP)
    # The end of the longest spoke.
    d = 7.4 / math.sqrt(2)
    x, z = round(wheel[0] - d), round(wheel[2] - d)
    y = max(y for y in range(24, 42) if not k.empty(x, y, z)) + 1
    k.loot(x, y, z, 'south', 'best')
    k.set(x + 1, y, z - 1, 'lantern') if not k.empty(x + 1, y - 1, z - 1) else None


def power_yard(k):
    for x in range(56):
        for z in range(8):
            if 17 <= x <= 25 and k.free(x, 0, z):
                k.set(x, 0, z, k.paved(x, z, 1))
    # The coal between the hall and the chimney, with a groove up the middle that ends in the air.
    for x in range(38, 56):
        for z in range(15, 40):
            d = math.hypot((x - 44.5) / 0.95, (z - GZ) / 1.25)
            h = 6.6 - 0.95 * d + 0.9 * k.noise(x, z, 0.6, 8)
            if abs(z - GZ) < 1.7:
                h = min(h, max(0, (x - 38) * 0.75))
            h = int(h)
            if h > 0 and k.free(x, 0, z):
                k.set(x, 0, z, 'blackstone')
                for y in range(1, h + 1):
                    if k.free(x, y, z):
                        k.set(x, y, z, {'coal_block': 5, 'black_concrete': 2, 'blackstone': 2} if y == h else 'coal_block')
                if h < 3 and k.rng.random() < 0.15:
                    k.soft(x, h + 1, z, 'moss_carpet')
    for z in range(25, 30):
        k.fill(38, 0, z, 39, 0, z, {'coarse_dirt': 3, 'gravel': 1})
    k.wild()
    for x, z in ((9, 3), (13, 4)):
        k.planter(x - 1, z - 1, x + 2, z + 1, 1, 1)
    # Transformers behind a fence on the south side.
    for x in (15, 21, 27):
        k.fill(x, 0, 43, x + 2, 0, 45, 'smooth_stone').fill(x, 1, 43, x + 2, 3, 45, 'waxed_oxidized_cut_copper').fill(x, 4, 44, x + 2, 4, 44, 'waxed_weathered_copper_grate')
        for i in (0, 2):
            k.fill(x + i, 5, 44, x + i, 6, 44, 'polished_basalt[axis=y]')
    k.vines(7, 0.14, on=('white_concrete', 'light_gray_concrete', 'polished_calcite', 'waxed_weathered_cut_copper'))


# the greenhouse

# The big dome and the plant that grew out of it. Every leaf stands two blocks over the last and a bit less than fifty degrees further round, so its leaves are a stair.
BX, BZ, BR = 27.5, 27, 15
LEAVES = 21


def stem(y):
    """Where the middle of the stem is at a height. It sways."""
    return BX + 2.4 * math.sin((y - 1) / 9.5), BZ + 2.0 * math.sin((y - 1) / 12.0)


def greenhouse():
    k = Lot('greenhouse', 51, 'PURPOSE: where plants for the copies were raised. READS: three glass domes. A single plant has gone through the top of the largest one and carries a pink flower as high as a tower. '
            'Its leaves stand round the stem like the steps of a stair. PLACE: the door is in the north, between two flower pots as big as a hut. The small dome in the west is a dry house, the one in the east was '
            'kept dark. Whoever goes from leaf to leaf comes out through the roof and ends in the flower.')
    glass_dome(k, 9.5, 34.5, 7.5)
    glass_dome(k, 45.5, 34.5, 7.5)
    glass_dome(k, BX, BZ, BR)
    plants_dry(k)
    plants_dark(k)
    plants_beds(k)
    plants_door(k)
    plants_giant(k)
    plants_yard(k)
    k.crumbs(5)
    k.ways_in((27, 1, 0))
    return k


def glass_dome(k, cx, cz, r):
    """A dome of glass on a low wall. The ribs run up to a ring at the top."""
    big = r > 10
    pane = {'glass': 6, 'light_gray_stained_glass': 2, 'lime_stained_glass': 1} if big else {'glass': 4, 'light_gray_stained_glass': 3}
    ribs = 12 if big else 8
    for x in range(56):
        for z in range(48):
            dx, dz = x - cx, z - cz
            flat = math.hypot(dx, dz)
            if flat > r + 1.8:
                continue
            a = math.degrees(math.atan2(dz, dx)) % (360 / ribs)
            near = min(a, 360 / ribs - a) * math.pi / 180 * max(flat, 1.2)
            if flat <= r + 0.5:
                k.set(x, 0, z, 'smooth_stone')
            for y in range(1, int(r) + 6):
                d = math.hypot(flat, max(0, y - 3))
                lat = math.degrees(math.atan2(max(0, y - 3), max(flat, 0.01)))
                rib = near < 0.6
                if d < r - 0.55:
                    k.set(x, y, z, 'air')
                elif d < r + 0.5:
                    # Two domes that meet leave each other open.
                    if k.empty(x, y, z) and not k.free(x, y, z):
                        continue
                    band = y == 3 or abs(lat - 36) < 34 / r or abs(lat - 64) < 34 / r
                    k.set(x, y, z, 'polished_tuff' if y == 1 else 'waxed_weathered_cut_copper' if rib and y > 2 or band else 'white_concrete' if y == 2 else pane if k.rng.random() > 0.05 else 'air')
                elif d < r + 1.45 and rib and y > 0 and lat < 74:
                    k.set(x, y, z, 'waxed_weathered_cut_copper' if y > 3 else 'white_concrete').set(x, 0, z, 'smooth_stone') if y < 4 or not k.empty(x, y - 1, z) or lat > 30 else None


def leaf(k, c, h, turn, length, half, body, ribs, tilt=0.42, torn=False):
    """One leaf: it starts at the stem c at height h, points to turn degrees and climbs sideways, towards the leaf after it. Clears the air over itself."""
    a = math.radians(turn)
    cells = {}
    for x in range(int(c[0] - length - 2), int(c[0] + length + 3)):
        for z in range(int(c[1] - length - 2), int(c[1] + length + 3)):
            dx, dz = x - c[0], z - c[1]
            t, s = dx * math.cos(a) + dz * math.sin(a), dz * math.cos(a) - dx * math.sin(a)
            if not 0.6 < t < length:
                continue
            q = t / length
            wide = half * min(1.0, 0.62 + 1.3 * q) * math.sqrt(max(0, 1 - max(0, (q - 0.45) / 0.55) ** 2))
            if abs(s) > wide or torn and q > 0.3 and abs(s) > 0.8:
                continue
            top = h + tilt * s - 0.9 * max(0, q - 0.55) ** 2 * 4
            cells[x, z] = (top, s, q)
    for (x, z), (top, s, q) in cells.items():
        if not (0 <= x < 56 and 0 <= z < 48):
            continue
        y = math.floor(top)
        for j in range(y + 1, y + 4):
            here = k.get(x, j, z)
            if here and (here.endswith('glass') or 'copper' in here):
                k.set(x, j, z, 'air')
        k.set(x, y, z, ribs if abs(s) < 0.62 else body)
        if top - y < 0.55:
            k.set(x, y - 1, z, body)
    return cells


def plants_giant(k):
    """The plant itself."""
    skin = {'lime_terracotta': 4, 'green_terracotta': 2, 'moss_block': 1}
    # It broke the crown out of the dome.
    for x in range(14, 42):
        for z in range(13, 42):
            for y in range(12, 22):
                sx, sz = stem(y)
                if math.hypot(x - sx, z - sz) < 6.4 + 1.6 * k.noise(x, z + y, 0.7, 4) and not k.empty(x, y, z):
                    k.set(x, y, z, 'air')
    points = [(*(lambda s: (s[0], y, s[1]))(stem(y)), 2.4 - 0.03 * y) for y in range(0, 44, 2)]
    k.limb(points, skin)
    # Roots that lifted the paths.
    for n, a in enumerate((20, 80, 140, 215, 265, 330)):
        b = math.radians(a)
        far = (9, 7, 10, 8, 11, 7)[n]
        bend = math.radians(a + (25 if n % 2 else -25))
        k.limb([(BX, 1.6, BZ, 1.7), (BX + 0.5 * far * math.cos(b), 1.3, BZ + 0.5 * far * math.sin(b), 1.1), (BX + far * math.cos(bend), 0.2, BZ + far * math.sin(bend), 0.6)], {'muddy_mangrove_roots': 1, 'stripped_jungle_wood': 3})
    way = {}
    for n in range(LEAVES):
        h = 2.2 + 2 * n
        c = stem(h)
        old = n == 13
        high = max(0, n - 7)
        cells = leaf(k, c, h, 100 + 47 * n, 10.4 - 0.2 * high, 3.0 - 0.07 * high, 'brown_wool' if old else {'lime_wool': 4, 'lime_concrete': 1} if n % 2 else {'green_wool': 1, 'lime_wool': 2}, 'yellow_terracotta' if old else 'green_wool', torn=old)
        if n > LEAVES - 3:
            way.update({at: max(math.floor(top), way.get(at, 0)) for at, (top, s, q) in cells.items() if q < 0.6})
        # What drips from it feeds the leaf below.
        if n in (4, 9, 15):
            a = math.radians(100 + 47 * n)
            x, z = round(c[0] + 6 * math.cos(a)), round(c[1] + 6 * math.sin(a))
            for y in range(int(h) + 2, int(h) - 4, -1):
                if not k.empty(x, y, z) and k.empty(x, y - 1, z):
                    k.fill(x, y - 3, z, x, y - 1, z, 'cave_vines_plant[berries=%s]' % ('true' if n == 4 else 'false')) if n != 15 else k.set(x, y - 1, z, 'hanging_roots')
                    break
    # The flower. One petal is missing on the side the stair comes from. It lies on the grass.
    top = 43
    cx, cz = stem(top)
    last = 100 + 47 * (LEAVES - 1)
    for i in range(1, 7):
        a = math.radians(last + i * 360 / 7)
        for x in range(int(cx - 9), int(cx + 10)):
            for z in range(int(cz - 9), int(cz + 10)):
                dx, dz = x - cx, z - cz
                t, s = dx * math.cos(a) + dz * math.sin(a), dz * math.cos(a) - dx * math.sin(a)
                if 1.5 < t < 8 and abs(s) < 2.5 * math.sin(math.pi * min(1, (t + 0.6) / 8.8)) ** 0.7:
                    y = top + 0.075 * t * t
                    k.set(x, round(y), z, 'white_wool' if t > 6.6 else 'magenta_wool' if abs(s) < 0.6 else 'pink_wool')
                    k.set(x, round(y) - 1, z, 'pink_wool' if t > 3 else 'lime_wool')
    # The petals bend away over the last leaves, so that somebody can get in.
    for (x, z), y in way.items():
        k.air(x, y + 1, z, x, y + 3, z)
    k.disc(round(cx), top - 1, round(cz), 2.6, 'lime_terracotta').disc(round(cx), top, round(cz), 2.6, {'yellow_wool': 3, 'orange_wool': 1, 'ochre_froglight': 1})
    x, z = round(cx), round(cz)
    k.air(x - 2, top + 1, z - 2, x + 2, top + 3, z + 2)
    k.loot(x, top + 1, z, 'north', 'best')
    k.set(x + 1, top, z + 1, 'ochre_froglight').set(x - 1, top, z - 1, 'ochre_froglight').set(x + 1, top + 1, z - 1, 'yellow_candle[candles=3]').set(x - 1, top + 1, z + 1, 'yellow_candle[candles=2]')
    # The can has been leaking down there ever since. Whatever was at hand stands under it.
    sx, sz = round(BX), round(BZ)
    for x, z, block in ((22, 23, 'water_cauldron[level=3]'), (33, 22, 'water_cauldron[level=3]'), (24, 21, 'decorated_pot'), (21, 25, 'flower_pot'), (32, 20, 'composter[level=3]'), (23, 32, 'water_cauldron[level=2]')):
        if k.empty(x, 1, z):
            k.set(x, 1, z, block)


def plants_beds(k):
    """The ground of the big dome: a path round the plant, beds in eight sorts and work benches by the wall."""
    sorts = ({'red_tulip': 3, 'orange_tulip': 3, 'white_tulip': 2}, {'melon': 1, 'pumpkin': 2, 'short_grass': 3}, {'fern': 4, 'large': 2}, {'azalea': 2, 'flowering_azalea': 1}, {'allium': 2, 'blue_orchid': 2, 'cornflower': 1},
             {'bamboo': 1}, {'sweet_berry_bush[age=2]': 2, 'short_grass': 2}, {'torchflower': 2, 'dandelion': 2, 'poppy': 1})
    for x in range(11, 45):
        for z in range(11, 43):
            dx, dz = x - BX, z - BZ
            r = math.hypot(dx, dz)
            if r > BR - 0.6 or not k.empty(x, 1, z):
                continue
            n = k.noise(x, z, 0.5, 3)
            a = math.degrees(math.atan2(dz, dx)) % 360
            cross = min(abs(dx), abs(dz)) < 1.6
            if r < 5.4 + n:
                k.set(x, 0, z, {'moss_block': 3, 'rooted_dirt': 2, 'coarse_dirt': 1})
                if k.rng.random() < 0.4:
                    k.set(x, 1, z, {'moss_carpet': 2, 'short_grass': 2, 'fern': 1})
            elif 8.7 < r < 12.6 and not cross:
                i = int(a // 45)
                edge = r < 9.4 or r > 11.9 or min(abs(dx), abs(dz)) < 2.5
                k.set(x, 0, z, 'polished_diorite' if edge else 'grass_block')
                if not edge and k.rng.random() < 0.72 - 0.2 * (i == 1):
                    plant = k.b.pick(sorts[i]) if hasattr(k.b, 'pick') else k.rng.choices(list(sorts[i]), list(sorts[i].values()))[0]
                    if plant == 'large':
                        k.set(x, 1, z, 'large_fern[half=lower]').set(x, 2, z, 'large_fern[half=upper]')
                    elif plant == 'bamboo':
                        for y in range(1, 4 + k.rng.randrange(5)):
                            k.set(x, y, z, 'bamboo')
                    else:
                        k.set(x, 1, z, plant)
            else:
                k.set(x, 0, z, 'moss_block' if n > 0.55 else k.paved(x, z, 3))
    legend = dict(k.seats('spruce'), P=('decorated_pot', OLIVE), v=('water_cauldron[level=3]',), C=('composter[level=6]',), f=('spruce_slab[type=top]', 'flower_pot'), g=('spruce_slab[type=top]', 'potted_fern'), h=('spruce_slab[type=top]', 'potted_cactus'), y=('spruce_slab[type=top]', 'potted_red_tulip'))
    k.plan(17, 1, 37, 'fgy......../.nfC......./..KhgD...../....Lfv...', legend, where=lambda x, z: math.hypot(x - BX, z - BZ) < BR - 1)
    k.loot(33, 1, 39, 'north')
    k.note(31, 1, 15, 'Watering list', 'Monday: a little.\nTuesday: a little.\nWednesday: left the can on a leaf of the big one. It leaks.', 'Thursday: the can is four blocks up and still leaks.\nFriday: ten blocks up.', 'Monday: the plant waters itself now. It has gone out to look for more. A success.', facing='north')
    # Lamps that hung over the beds.
    for a in (22, 112, 158, 202, 292, 338):
        b = math.radians(a)
        x, z = round(BX + 10.5 * math.cos(b)), round(BZ + 10.5 * math.sin(b))
        k.pendant(x, 6, z, LAMP if a % 4 else 'waxed_copper_bulb[lit=false]')


def plants_dry(k):
    """The dry house. Somebody spent his holidays here."""
    cx, cz = 9.5, 34.5
    for x in range(1, 18):
        for z in range(26, 43):
            r = math.hypot(x - cx, z - cz)
            if r < 6.9 and k.empty(x, 1, z):
                if r < 6.2 and (x < 12 or z < 32) and not (8 < x < 12 and z > 33) and x < 15:
                    k.set(x, 0, z, 'smooth_sandstone').set(x, 1, z, {'sand': 5, 'red_sand': 1})
                else:
                    k.set(x, 0, z, {'cut_sandstone': 2, 'smooth_sandstone': 3})
    for x, z, h in ((5, 31, 4), (8, 29, 2), (4, 35, 3), (11, 30, 5), (6, 38, 2), (7, 33, 1)):
        if k.get(x, 1, z) in ('sand', 'red_sand') and all(k.empty(x + dx, 2, z + dz) for dx, dz in DIRS.values()):
            k.fill(x, 2, z, x, 1 + h, z, 'cactus')
    for x, z in ((6, 30), (9, 31), (5, 37), (3, 33)):
        if k.get(x, 1, z) in ('sand', 'red_sand'):
            k.soft(x, 2, z, 'dead_bush')
    # A deck chair, a parasol and something to drink.
    k.set(10, 1, 36, 'orange_wool_stairs[facing=south]').set(10, 1, 35, 'orange_wool').set(11, 1, 37, 'spruce_slab[type=top]').set(11, 2, 37, 'flower_pot')
    k.fill(9, 1, 37, 9, 4, 37, 'spruce_fence')
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            k.set(9 + dx, 5, 37 + dz, 'orange_wool' if not dx or not dz else 'white_wool_slab[type=bottom]')
    k.set(9, 6, 37, 'orange_carpet')


def plants_dark(k):
    """The house that was kept dark. Black cloth hangs under its glass and things in it shine by themselves."""
    cx, cz = 45.5, 34.5
    for x in range(37, 55):
        for z in range(26, 44):
            for y in range(1, 12):
                flat = math.hypot(x - cx, z - cz)
                d = math.hypot(flat, max(0, y - 3))
                if 5.95 <= d < 6.95 and y > 1 and not (x < 41 and y < 5) and k.noise(x, z + 2 * y, 0.6, 12) < 0.62:
                    k.set(x, y, z, 'black_wool')
            r = math.hypot(x - cx, z - cz)
            if r < 6.95 and k.empty(x, 1, z):
                wet = math.hypot(x - 47.5, z - 35.5) < 2.7
                k.set(x, 0, z, 'water' if wet else {'mud': 2, 'moss_block': 2, 'mycelium': 1} if r < 5.9 and not 33 < z < 36 else 'polished_deepslate')
                if wet and k.rng.random() < 0.3:
                    k.set(x, 1, z, 'lily_pad')
                elif not wet and k.get(x, 0, z) not in ('polished_deepslate',) and k.rng.random() < 0.45:
                    k.set(x, 1, z, {'warped_roots': 2, 'crimson_roots': 1, 'brown_mushroom': 1, 'moss_carpet': 1})
    k.set(47, 0, 36, 'verdant_froglight').set(43, 0, 31, 'verdant_froglight')
    for x, z, block in ((42, 38, 'warped_fungus'), (44, 30, 'crimson_fungus')):
        k.set(x, 0, z, 'warped_nylium').set(x, 1, z, block)
    # A mushroom under the cloth that nobody ordered.
    k.fill(49, 1, 31, 49, 4, 31, 'mushroom_stem').disc(49, 5, 31, 2.2, 'red_mushroom_block').set(48, 4, 31, 'shroomlight').set(49, 4, 30, 'shroomlight')
    for x, z, n in ((44, 34, 3), (46, 31, 2), (43, 36, 2), (47, 38, 2)):
        for y in range(10, 3, -1):
            if not k.empty(x, y, z) and k.empty(x, y - 1, z):
                k.fill(x, y - n, z, x, y - 1, z, 'cave_vines_plant[berries=true]').set(x, y - n, z, 'cave_vines[berries=true]')
                break
    k.set(42, 1, 33, 'spruce_stairs[facing=north]').set(41, 1, 33, 'spruce_slab[type=top]').set(41, 2, 33, 'candle[candles=1,lit=true]')


def plants_door(k):
    """Two flower pots as big as huts with a beam across them and the glass porch between."""
    for cx, dead in ((17.5, False), (37.5, True)):
        cz = 7.5
        for x in range(int(cx) - 6, int(cx) + 8):
            for z in range(1, 15):
                r = math.hypot(x - cx, z - cz)
                for y in range(0, 8):
                    wide = 3.3 + 0.2 * y + (0.7 if y > 5 else 0)
                    if r <= wide:
                        k.set(x, y, z, 'terracotta' if r > wide - 1.2 or y == 0 else 'coarse_dirt' if y < 7 else 'air')
        if dead:
            k.tree(38, 7, 9, 9, 'pale_oak_log', 'pale_oak_leaves', 2.6, 'dead')
        else:
            k.limb([(17.5, 6, 9, 1.0), (17.2, 12, 9.6, 0.8), (17.8, 17, 10, 0.6)], 'jungle_wood')
            for i in range(7):
                a = math.radians(i * 51 + 10)
                last = (18, 17, 10)
                for t in range(1, 7):
                    q = (round(17.8 + t * math.cos(a)), round(17.6 + 0.9 * t - 0.27 * t * t), round(10 + t * math.sin(a)))
                    if q[2] >= 0:
                        k.beam(last, q, 'jungle_leaves[persistent=true]')
                        last = q
    # The beam lies on both rims and carries the name.
    k.fill(13, 8, 4, 42, 8, 5, 'waxed_weathered_cut_copper').fill(13, 8, 3, 42, 8, 3, 'waxed_weathered_cut_copper_stairs[facing=south,half=top]')
    k.letters(40, 9, 4, 'north', 'PLANTS')
    # The porch, a glass tunnel to the dome.
    for x in range(23, 33):
        for z in range(5, 15):
            edge = x in (23, 32)
            k.set(x, 0, z, k.paved(x, z, 3))
            for y in range(1, 7):
                rib = z % 3 == 2
                if edge and y < 6:
                    k.set(x, y, z, 'white_concrete' if rib or y == 1 else PANES)
                elif y == 6 or y == 5 and x in (24, 31):
                    k.set(x, y, z, 'waxed_weathered_cut_copper' if rib else {'light_gray_stained_glass': 1, 'glass': 1})
                else:
                    k.set(x, y, z, 'air')
    k.air(25, 1, 12, 30, 4, 16)
    k.fill(24, 5, 5, 31, 5, 5, 'white_concrete').door(26, 1, 5, 'north', 'waxed_weathered_copper_door', opened=True).door(29, 1, 5, 'north', 'waxed_weathered_copper_door', opened=True)
    for x in (24, 25, 30, 31):
        k.fill(x, 1, 5, x, 4, 5, 'white_concrete' if x in (25, 30) else PANES)
    # Boots and tools by the door.
    k.set(24, 1, 8, 'spruce_slab[type=bottom]').set(24, 1, 9, 'spruce_slab[type=bottom]').set(24, 1, 11, 'barrel[facing=up]').set(31, 1, 7, 'composter[level=2]').set(31, 1, 10, 'decorated_pot').set(31, 1, 11, 'spruce_fence').set(31, 2, 11, 'lightning_rod[facing=up]')


def plants_yard(k):
    for x in range(56):
        for z in range(5):
            if 21 <= x <= 34 and k.free(x, 0, z):
                k.set(x, 0, z, k.paved(x, z, 3))
    # The petal that came down.
    for x in range(41, 54):
        for z in range(9, 23):
            t, s = (x - 43) * 0.55 + (z - 11) * 0.83, (z - 11) * 0.55 - (x - 43) * 0.83
            if 0 < t < 10 and abs(s) < 2.8 * math.sin(math.pi * min(1, (t + 0.5) / 10.8)) ** 0.7 and k.free(x, 0, z):
                k.set(x, 0, z, 'moss_block').set(x, 1, z, 'white_wool' if t > 8 else 'magenta_wool' if abs(s) < 0.6 else 'pink_wool')
                if 3 < t < 8 and abs(abs(s) - 2.2) < 0.6:
                    k.set(x, 2, z, 'pink_wool')
    k.wild(plants=0.8)
    # Trays of young plants that were put out for one night.
    for z in (18, 21, 24):
        for x in range(3, 9):
            k.set(x, 0, z, 'smooth_stone').set(x, 1, z, 'spruce_slab[type=top]')
            k.set(x, 2, z, k.rng.choice(['flower_pot', 'potted_fern', 'potted_oak_sapling', 'potted_dead_bush', 'potted_azalea_bush', 'air']))
    k.vines(5, 0.2, on=('waxed_weathered_cut_copper', 'green_wool'))
    # Two gaps between leaf and glass that nobody would get out of.
    k.set(12, 6, 28, 'moss_block').set(24, 5, 17, 'green_wool')


# the store

# Three racks clad like the covers of books, thin from north to south: name, west and east end, north and south face, height, cover, bands.
BOOKS = (('a', 7, 39, 8, 11, 24, {'white_concrete': 6, 'polished_calcite': 2, 'light_gray_concrete': 1}, 'orange_concrete'),
         ('b', 12, 48, 17, 21, 40, {'light_gray_concrete': 5, 'smooth_stone': 3, 'andesite': 1}, 'white_concrete'),
         ('c', 8, 44, 27, 30, 34, {'waxed_weathered_cut_copper': 6, 'waxed_oxidized_cut_copper': 2, 'waxed_weathered_copper': 1}, 'polished_deepslate'))
# The lanes between them: west and east end, north and south side, how high the racks are open.
LANES = ((13, 38, 12, 16, 20), (13, 43, 22, 26, 30))


def store():
    k = Lot('store', 42, 'PURPOSE: the store. READS: books on a shelf. Three racks stand on edge side by side, white, grey and green, each a different height and four blocks thin. A fourth one, orange, has tipped over '
            'and leans on the last. PLACE: the door goes straight through the first book. Behind it are two lanes with glass over them. The racks on both sides are empty from the floor to the top. '
            'One crate is left, at the top of the last rack. A crane stands in the second lane.')
    store_books(k)
    store_lanes(k)
    store_leaning(k)
    store_crane(k)
    store_waiting(k)
    store_yard(k)
    k.crumbs()
    k.ways_in((25, 1, 0))
    return k


def ripped(k, name, x, y):
    """How deep x, y lies in the corner that came off the grey book: over nought it is gone, a little under it the pages show."""
    return min(y - 32.5, (x - 35) * 0.8 + (y - 40) + 2.5 * (k.noise(x, y, 0.8, 27) - 0.5)) if name == 'b' else -9


def store_books(k):
    for name, x0, x1, z0, z1, top, cover, band in BOOKS:
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                end, side = x in (x0 - 1, x1 + 1), z in (z0 - 1, z1 + 1)
                if end and (side or z in (z0, z1)):
                    continue
                # A lane opens the side of a book up to its glass.
                lane = next((l for l in LANES if l[0] <= x <= l[1] and (z in (l[2] - 1, l[2] - 2) or z in (l[3] + 1, l[3] + 2))), None)
                rib = side and (x - x0) % 8 == 0
                if side and (not rib or any(l[0] - 1 <= x <= l[1] + 1 and l[2] <= z <= l[3] for l in LANES)):
                    continue
                k.set(x, 0, z, 'smooth_stone')
                for y in range(1, top + 1):
                    banded = y in (top - 3, top - 4, 5) or y == top - 8
                    if lane and y <= lane[4]:
                        continue
                    rip = ripped(k, name, x, y)
                    if rip > 0:
                        continue
                    if rip > -2.4 and not side:
                        k.set(x, y, z, 'smooth_quartz' if (y + z) % 2 else 'white_concrete')
                        continue
                    if side:
                        block = band if banded else 'white_concrete' if name != 'c' else 'waxed_weathered_cut_copper'
                    elif end or x in (x0, x1):
                        block = band if banded else 'polished_tuff' if y == 1 else 'black_concrete' if end and top - 16 < y < top - 9 and name != 'c' else k.pick((name, 'end', y // 6), cover)
                    elif z in (z0, z1):
                        block = band if banded else 'polished_tuff' if y == 1 else k.pick((name, z, (x - x0) // 4, y // 5), cover) if (x - x0) % 8 else k.pick((name, z), cover)
                    else:
                        block = 'smooth_stone'
                    k.set(x, y, z, block)
                if not side and ripped(k, name, x, top) <= 0:
                    k.set(x, top + 1, z, 'waxed_weathered_cut_copper' if z in (z0, z1) or end else 'waxed_weathered_cut_copper_slab')


def store_lanes(k):
    """The racks and the glass over the lanes. The places are five wide and four high and there is nothing in them."""
    for n, (x0, x1, z0, z1, high) in enumerate(LANES):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                k.set(x, 0, z, 'polished_deepslate' if z == (z0 + z1) // 2 else 'polished_andesite' if x % 5 == 3 else {'smooth_stone': 4, 'light_gray_concrete': 3})
            for z, back in ((z0 - 1, z0 - 2), (z1 + 1, z1 + 2)):
                post = (x - x0) % 5 == 0
                k.set(x, 0, z, 'smooth_stone').set(x, 0, back, 'smooth_stone')
                for y in range(1, high + 1):
                    if post:
                        k.set(x, y, z, 'orange_concrete')
                    elif y % 4 == 0:
                        k.set(x, y, z, 'waxed_weathered_cut_copper')
                    if y % 4 == 0:
                        k.set(x, y, back, 'waxed_weathered_copper_grate')
            # The glass. In the first lane it slopes up to the higher book.
            for z in range(z0, z1 + 1):
                y = high + 1 + (z - z0 if n == 0 else 0)
                rib = (x - x0) % 5 == 0
                wet = k.noise(x, z, 0.35, 5 + n) > 0.62
                if rib or not wet:
                    k.set(x, y, z, 'waxed_weathered_cut_copper' if rib else PANES)
                    if n == 0 and rib and z > z0:
                        k.set(x, y - 1, z, 'waxed_weathered_cut_copper')
                if wet and not rib:
                    k.set(x, 0, z, {'moss_block': 3, 'grass_block': 1})
                    k.soft(x, 1, z, k.rng.choice(['short_grass', 'fern', 'moss_carpet', 'air']))
        # Screens at both ends.
        for x in (x0, x1):
            for z in range(z0, z1 + 1):
                for y in range(1, high + 1 + (z - z0 if n == 0 else 0)):
                    k.set(x, y, z, 'white_concrete' if y % 8 == 1 or z == (z0 + z1) // 2 else PANES if k.rng.random() > 0.05 else 'air')
        # A ladder on the first post of every rack.
        for z in (z0 - 1, z1 + 1):
            for y in range(1, high):
                if n and z > z0 and 7 < y < 22:
                    if k.rng.random() < 0.3 and y % 4:
                        k.set(x0 + 1, y, z, 'ladder[facing=east]')
                    continue
                k.set(x0 + 1, y, z, 'ladder[facing=east]')
    # A ribbon to find the page again. It hangs out of the first book.
    for y in range(9, 26):
        for x in (12, 13):
            if y > 10 or (x + y) % 2:
                k.set(x, y, 6 if y < 24 else 7, 'red_wool' if (y // 2) % 3 else 'red_concrete')
            if y == 23:
                k.set(x, y, 7, 'red_wool')
    k.fill(12, 25, 7, 13, 25, 9, 'red_wool')
    # The way in goes through the first book and a wider way through the second one.
    k.air(24, 1, 7, 27, 5, 11)
    for y in range(1, 7):
        for x in (23, 28):
            k.fill(x, y, 7, x, y, 11, 'white_concrete')
    k.fill(23, 6, 7, 28, 6, 11, 'white_concrete').fill(22, 7, 6, 29, 7, 7, 'waxed_weathered_cut_copper').fill(22, 7, 5, 29, 7, 5, 'waxed_weathered_cut_copper_stairs[facing=south,half=top]')
    k.door(24, 1, 8, 'north', 'waxed_weathered_copper_door', opened=True).door(27, 1, 8, 'north', 'waxed_weathered_copper_door', opened=True).set(25, 6, 9, LAMP).set(26, 5, 11, 'air')
    k.air(29, 1, 17, 33, 7, 21)
    for z in range(17, 22):
        for y in range(1, 9):
            k.set(28, y, z, 'white_concrete').set(34, y, z, 'white_concrete')
        k.fill(28, 8, z, 34, 8, z, 'white_concrete')
        for x in range(29, 34):
            k.set(x, 0, z, 'polished_andesite')
    k.stripes(28, 1, 16, 28, 8, 16).stripes(34, 1, 16, 34, 8, 16).stripes(28, 8, 16, 34, 8, 16)
    k.set(31, 7, 19, LAMP)
    # Sheets of the second cover have come off. The rack shows behind them.
    for x in range(36, 46):
        for y in range(25, 37):
            if math.hypot(x - 41, (y - 31) * 0.8) < 3.6 + 1.2 * k.noise(x, y, 0.8, 3):
                k.set(x, y, 17, 'air')
                k.set(x, y, 18, 'orange_concrete' if x % 4 == 2 else 'waxed_weathered_cut_copper' if y % 4 == 0 else 'gray_concrete')
    # Rollers in the first lane, a belt that brought things in from the lorries.
    for x in range(15, 24):
        k.set(x, 1, 14, 'polished_basalt[axis=z]' if x % 2 else 'polished_tuff').set(x, 1, 15, 'polished_basalt[axis=z]' if x % 2 else 'polished_tuff')
    k.set(16, 2, 14, 'spruce_slab[type=bottom]').set(17, 2, 15, 'cobweb')
    for x in (17, 27, 35):
        k.pendant(x, 14, 14, LAMP if x != 27 else 'waxed_copper_bulb[lit=false]')
    for x in (16, 30, 36):
        k.pendant(x, 19 if x != 30 else 12, 25, LAMP if x != 16 else 'waxed_copper_bulb[lit=false]')


def store_leaning(k):
    """The fourth book. It fell against the third one, so there is a way under it like in a tent."""
    x0, x1, high = 13, 40, 31
    for y in range(0, high + 1):
        mid = 42.5 - 9.6 * y / high
        for z in range(28, 48):
            off = z - mid
            if abs(off) <= 1.9:
                for x in range(x0 - (1 if abs(off) < 1.1 else 0), x1 + (2 if abs(off) < 1.1 else 1)):
                    if not k.empty(x, y, z):
                        continue
                    end = x <= x0 or x >= x1
                    banded = y in (5, high - 3, high - 4, high - 8)
                    k.set(x, y, z, 'white_concrete' if banded else 'black_concrete' if (x < x0 or x > x1) and high - 16 < y < high - 9 else 'waxed_weathered_cut_copper' if y == high else k.pick(('d', off > 0, (x - x0) // 4, y // 5), {'orange_terracotta': 3, 'orange_concrete': 2}) if (x - x0) % 8 or end else 'orange_terracotta')
        # Straps every eight blocks give the cover some depth.
        for x in range(x0, x1 + 1, 9):
            z = math.floor(mid + 2.9)
            if z < 48 and k.empty(x, y, z):
                k.set(x, y, z, 'waxed_weathered_cut_copper')
    # Where it struck the green cover is bent.
    for x in range(18, 36):
        if k.rng.random() < 0.5:
            k.set(x, 31, 31, 'waxed_weathered_cut_copper')
    # What lies in the tent: earth, roots and the lunch box of whoever saw it fall.
    for x in range(10, 44):
        for z in range(31, 42):
            if k.free(x, 0, z):
                k.set(x, 0, z, {'coarse_dirt': 3, 'moss_block': 2, 'gravel': 1})
                if k.rng.random() < 0.2:
                    k.soft(x, 1, z, {'moss_carpet': 3, 'fern': 1, 'brown_mushroom': 1})
    k.loot(33, 1, 38, 'west')
    k.set(33, 1, 37, 'barrel[facing=up]').set(33, 2, 37, 'lantern').set(32, 1, 36, 'orange_carpet').set(31, 1, 36, 'orange_carpet')
    k.fill(30, 1, 39, 30, 1, 39, 'cobweb').set(20, 1, 32, 'cobweb').set(36, 4, 36, 'cobweb')


def store_crane(k):
    """The crane of the second lane. It stands under the top shelf and its counterweight is a very long weight."""
    z, top = 24, 28
    k.fill(13, 30, z - 1, 43, 30, z - 1, 'yellow_concrete')
    for x in range(14, 43, 4):
        k.fill(x, 30, z - 1, x + 1, 30, z - 1, 'black_concrete')
    k.set(19, 30, z, 'yellow_concrete').set(23, 30, z, 'yellow_concrete').set(26, 30, z, 'yellow_concrete')
    k.fill(17, 1, 23, 25, 1, 25, 'polished_deepslate').fill(17, 1, 23, 17, 1, 25, 'yellow_concrete').fill(25, 1, 23, 25, 1, 25, 'yellow_concrete')
    for x in (19, 23):
        for y in range(2, 30):
            k.set(x, y, z, 'yellow_concrete' if y % 6 < 3 else 'black_concrete')
    for y in (8, 14, 20):
        k.fill(21, y, z, 22, y, z, 'waxed_weathered_copper_grate')
    k.fill(20, top, 23, 24, top, 26, 'waxed_weathered_copper_grate').fill(18, top, 23, 18, top, 25, 'yellow_concrete').fill(18, top, 23, 24, top, 23, 'yellow_concrete')
    for x in (20, 21, 22, 24):
        k.set(x, top + 1, 23, BARS)
    k.set(24, top + 1, 24, BARS).set(24, top + 1, 25, BARS).set(24, top + 1, 26, 'air')
    k.set(22, top + 1, 24, 'spruce_stairs[facing=west]').set(22, top + 1, 23, 'polished_tuff').set(22, top + 2, 23, 'lever[face=floor,facing=south]')
    for y in range(2, top + 1):
        k.set(20, y, z, 'ladder[facing=east]')
    # The weight.
    k.wheel(26, 29, z, 1.3, 'z', 'waxed_copper_block', 'waxed_copper_block')
    k.fill(27, 24, z, 27, 29, z, 'iron_chain[axis=y]').fill(27, 4, z, 27, 23, z, 'polished_basalt[axis=y]').set(27, 23, z, 'orange_concrete').set(27, 4, z, 'orange_concrete').set(27, 13, z, 'polished_deepslate')
    k.set(26, 29, z, 'waxed_copper_block')
    # The last crate, twenty steps along the top shelf. Two boards are gone on the way.
    k.air(30, 28, 28, 31, 28, 28).air(35, 28, 28, 36, 28, 28)
    k.fill(40, 29, 27, 42, 31, 28, 'orange_concrete').air(41, 29, 27, 41, 30, 28).air(40, 29, 28, 40, 30, 28)
    k.loot(41, 29, 28, 'west', 'best')
    k.set(42, 30, 28, LAMP).set(41, 29, 27, 'air')
    k.air(38, 29, 27, 40, 31, 27)


def store_waiting(k):
    """The counter and the chair of somebody who was told to ask for a long weight."""
    # The counter at the end of the lane, with the number that is being served.
    k.fill(38, 1, 22, 38, 1, 26, 'spruce_planks').fill(38, 5, 22, 38, 11, 26, 'black_concrete').number(37, 6, 23, 'west', '0', 'orange_concrete')
    k.set(38, 1, 24, 'spruce_planks').air(38, 1, 26, 38, 3, 26).fill(38, 4, 22, 38, 4, 26, 'waxed_weathered_cut_copper').fill(38, 2, 22, 38, 3, 22, BARS)
    k.set(38, 2, 24, 'bell[attachment=floor,facing=west]')
    k.fill(39, 4, 22, 42, 4, 26, 'waxed_weathered_cut_copper').set(40, 4, 24, LAMP)
    k.plan(39, 1, 22, '.dDd/w..k/..../t..k/....', k.seats('spruce'))
    k.loot(42, 1, 26, 'west')
    k.note(38, 2, 23, 'Stock list', 'Places: 4,096.\nIn store: one crate.\nMoves so far: 211,804.', 'The crane moves the crate every night, so that it does not forget how. A full success.', 'Ticket 1: one long weight.\nPlease take a seat. We will call you.', facing='west')
    # The chair looks at the counter. The weight hangs behind it.
    k.set(31, 1, 24, 'spruce_stairs[facing=west]').set(31, 1, 25, 'orange_carpet').set(32, 1, 24, 'brown_carpet').set(32, 1, 25, 'brown_carpet')
    for x, z, block in ((30, 23, 'flower_pot'), (30, 25, 'flower_pot'), (31, 22, 'flower_pot'), (30, 26, 'flower_pot'), (29, 25, 'flower_pot'), (32, 26, 'potted_dead_bush'), (29, 23, 'cobweb'), (33, 26, 'candle[candles=4,lit=false]'), (30, 24, 'cobweb')):
        k.set(x, 1, z, block)
    k.fill(33, 1, 22, 33, 2, 22, 'bookshelf').set(34, 1, 22, 'bookshelf')
    # One stroke in the floor for every week.
    for x in range(28, 37, 2):
        k.fill(x, 0, 25, x, 0, 26, 'white_concrete')
    # He had brought a plant.
    k.set(35, 1, 25, 'decorated_pot').fill(35, 2, 25, 35, 6, 25, 'oak_fence')
    k.each((33, 6, 23, 37, 9, 27), lambda x, y, z: 'oak_leaves[persistent=true]' if (x - 35) ** 2 + 1.5 * (y - 7) ** 2 + (z - 25) ** 2 < 4.4 and k.empty(x, y, z) and z < 27 else None)


def store_yard(k):
    k.letters(36, 9, 6, 'north', 'STORE')
    k.fill(15, 8, 6, 36, 8, 7, 'waxed_weathered_cut_copper').fill(15, 8, 5, 36, 8, 5, 'waxed_weathered_cut_copper_stairs[facing=south,half=top]')
    k.fill(22, 7, 5, 29, 7, 7, 'white_concrete').fill(23, 6, 6, 28, 6, 6, 'white_concrete')
    for x in range(56):
        for z in range(8):
            if 18 <= x <= 33 and k.free(x, 0, z):
                k.set(x, 0, z, k.paved(x, z, 5))
    # A dock for lorries, pallets and a forklift that carries an empty one.
    for x in range(36, 50):
        for z in range(0, 8):
            if k.free(x, 0, z):
                k.set(x, 0, z, {'gray_concrete': 3, 'polished_andesite': 1} if x % 7 else 'yellow_concrete')
    k.air(33, 1, 7, 37, 4, 8).fill(33, 1, 8, 37, 4, 8, 'waxed_weathered_copper_grate').stripes(32, 1, 7, 32, 5, 7).stripes(38, 1, 7, 38, 5, 7).stripes(32, 5, 7, 38, 5, 7)
    for x, z, n in ((43, 5, 3), (46, 5, 2), (46, 2, 4), (42, 1, 1)):
        for i in range(n):
            k.fill(x, 1 + i, z, x + 1, 1 + i, z + 1, 'spruce_slab[type=%s]' % 'bottom' if i == n - 1 else 'spruce_slab[type=double]')
    k.fill(37, 1, 3, 38, 1, 4, 'yellow_concrete').set(39, 1, 3, 'yellow_concrete').set(39, 1, 4, 'yellow_concrete').set(38, 2, 3, 'black_concrete').set(38, 2, 4, 'black_wool').fill(40, 1, 3, 40, 4, 3, BARS).fill(40, 1, 4, 40, 4, 4, BARS).set(41, 1, 3, 'spruce_slab[type=bottom]').set(41, 1, 4, 'spruce_slab[type=bottom]')
    k.set(39, 2, 3, BARS).set(39, 2, 4, BARS).set(39, 3, 3, 'yellow_concrete').set(39, 3, 4, 'yellow_concrete').set(38, 3, 3, 'yellow_concrete').set(38, 3, 4, 'yellow_concrete')
    k.wild(keep=lambda x, z: True)
    k.vines(6, 0.12, on=('white_concrete', 'waxed_weathered_cut_copper', 'orange_terracotta', 'orange_concrete', 'light_gray_concrete'))


# the control building

GLASS = (17, 44, 21, 36)  # west and east end, lowest and highest row of the screen
TRACE = 28  # the row the one line runs in
CORE = (28, 29)  # the stair


def tube(z):
    """Half width, half height, middle and corner of the casing at z. It is full as far as z 22 and then runs down to a neck."""
    f = 1 - max(0.0, min(1.0, (z - 22) / 14)) ** 1.6
    return 5.4 + 14.5 * f, 4.6 + 8.8 * f, 28.4 - 3.4 * f, 4 + f


def cased(x, y, z, grow=0.0):
    if not 8 <= z <= 42:
        return False
    w, h, mid, r = tube(z)
    a, b = abs(x - 27.5) - (w - r), abs(y - mid) - (h - r)
    return math.hypot(max(a, 0), max(b, 0)) + min(max(a, b), 0) <= r + grow


def lens(x, y):
    """Where the glass of the screen stands at x, y. It bulges to the north like that of an old set."""
    u, v = (x - 30.5) / 14.5, (y - 28.5) / 8.5
    return round(9 - 4.2 * max(0.0, 1 - u * u) * max(0.0, 1 - v * v))


def shown(x, y):
    """Whether x, y lies in the opening of the screen, which has round corners."""
    x0, x1, y0, y1 = GLASS
    a, b = max(x0 + 3 - x, x - x1 + 3, 0), max(y0 + 3 - y, y - y1 + 3, 0)
    return x0 <= x <= x1 and y0 <= y <= y1 and math.hypot(a, b) < 3.6


def tier(z):
    """The floor of the hall: a pit in front of the screen, three steps as wide as the hall and the top."""
    return 17 if z < 13 else 19 if z < 16 else 21 if z < 19 else 23 if z < 22 else 25


def control():
    k = Lot('control', 52, 'PURPOSE: the control building. READS: an old television set on four splayed legs with a pair of aerials, its cable hanging out at the back and its plug lying in the grass. PLACE: the way in is a '
            'remote control that lies under it. A stair goes up round a trunk of cables, past the valves, to a hall with every chair turned to the screen. One straight line runs across the glass. It can be walked on. '
            'Where it ends stands the recorder that draws it. The paper has run out of the screen and down to the forecourt.')
    control_case(k)
    control_screen(k)
    control_hall(k)
    control_stand(k)
    control_valves(k)
    control_knobs(k)
    control_line(k)
    control_remote(k)
    control_plug(k)
    k.crumbs()
    k.ways_in((27, 1, 0))
    return k


def control_case(k):
    near = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if abs(a) + abs(b) + abs(c) in (1, 2)]

    def paint(x, y, z):
        if not cased(x, y, z):
            # Hoops of copper every seven blocks.
            return 'waxed_weathered_cut_copper' if z in (15, 22, 29, 36) and cased(x, y, z, 1.0) else None
        if any(not cased(x + a, y + b, z + c) for a, b, c in near):
            if 24 <= z <= 27 and abs(x - 27.5) > 13 and 17 <= y <= 31 and y % 2:
                return 'black_concrete'
            if y > 30 and 24 <= z <= 27 and abs(x - 27.5) < 9 and x % 2:
                return 'black_concrete'
            return k.pick(('case', x // 6, y // 5, z // 7), SKIN)
        if y == 13:
            return 'polished_andesite' if (x + z) % 7 == 0 else 'smooth_stone'
        if not cased(x, y, z, -1.5) and z > 8:
            return 'polished_deepslate' if z % 4 == 1 else 'gray_concrete' if y < 32 else 'polished_tuff'
        return None
    k.each((6, 10, 8, 49, 40, 42), paint)
    # The front: a rim, a bar under the glass for the name and a panel for the knobs.
    for x in range(8, 48):
        for y in range(12, 39):
            if cased(x, y, 8) and not shown(x, y):
                panel = 10 <= x <= 14 and 21 <= y <= 36
                if panel:
                    k.set(x, y, 8, k.pick((x, y), PATINA))
                else:
                    k.set(x, y, 7, 'light_gray_concrete' if y in (14, 20) else k.pick(('front', x // 7, y // 7), SKIN))
    for x in range(16, 46):
        for y in range(20, 38):
            if not shown(x, y):
                k.set(x, y, 9, 'polished_deepslate')
    k.letters(40, 15, 6, 'north', 'CONTROL')
    # Lamps in the belly of the set light the way to the door.
    for x, z in ((14, 12), (20, 12), (36, 12), (42, 12), (14, 19), (41, 19), (19, 25), (37, 25), (28, 12)):
        k.set(x, 12, z, LAMP if (x, z) not in ((20, 12), (41, 19), (19, 25)) else 'waxed_copper_bulb[lit=false]')
    # The aerials. One of them has had enough.
    k.ball(27.5, 40, 14, 2.6, PATINA)
    for tip, bent in (((10, 51, 8), None), ((41, 51, 20), (46, 48, 24))):
        side = -1 if tip[0] < 27 else 1
        k.beam((27.5 + side, 41, 14), tip, 'waxed_weathered_copper')
        k.beam((27.5 + side, 42, 14), (27.5 + side * 7, 46, 14 + side * 2.5), 'waxed_weathered_copper')
        if bent:
            k.beam(tip, bent, 'waxed_weathered_copper')
            tip = bent
        k.set(*tip, 'orange_concrete')
        for d in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
            k.set(tip[0] + d[0], tip[1] + d[1], tip[2] + d[2], 'orange_concrete')


def control_screen(k):
    """The glass and the line across it."""
    x0, x1, y0, y1 = GLASS
    cells = {}
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if shown(x, y):
                k.air(x, y, 7, x, y, 9)
                deep = max([lens(x, y)] + [lens(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if shown(x + a, y + b)])
                for z in range(lens(x, y), deep + 1):
                    cells[x, y, z] = 1
    for x, y, z in cells:
        # The light of a street on the glass, as every set has it in the corner.
        streak = 28 < y < 36 and (x + y in (71, 72, 73) or x + y == 76)
        k.set(x, y, z, 'light_gray_stained_glass' if streak else 'tinted_glass')
    # What is broken: the corner the paper went through and two holes beside the line.
    for x, y, z in cells:
        for cx, cy, r in ((43, 24, 3.6), (24, 31, 2.1), (35, 31, 2.5), (20, 23, 1.6)):
            if y != TRACE and math.hypot(x - cx, (y - cy) * 0.9) < r + 1.1 * k.noise(x, y, 0.9, 4) - 0.3:
                k.set(x, y, z, 'air')
    # The line lies in the glass and stands out a block on the inside.
    last = None
    for x in range(x0, 44):
        for z in range(4, 10):
            if (x, TRACE, z) in cells:
                k.set(x, TRACE, z, 'shroomlight')
        z = max(c[2] for c in cells if c[0] == x and TRACE <= c[1] <= TRACE + 2) + 1
        for zz in range(min(z, last or z), max(z, last or z) + 1):
            k.set(x, TRACE, zz, 'shroomlight')
            k.air(x, TRACE + 1, zz, x, TRACE + 2, zz)
        last = z


def control_hall(k):
    for x in range(17, 47):
        for z in range(9, 42):
            y = tier(z)
            for yy in (y - 1, y):
                if cased(x, yy, z) and k.empty(x, yy, z):
                    edge = z in (13, 16, 19, 22) and yy == y
                    k.set(x, yy, z, 'waxed_weathered_cut_copper' if edge else 'polished_tuff' if yy < y else {'gray_concrete': 6, 'polished_tuff': 1})
    # The wall between the hall and what is behind the knobs.
    for z in range(9, 26):
        for y in range(14, 38):
            if k.empty(16, y, z) and cased(16, y, z):
                k.set(16, y, z, 'polished_deepslate' if z % 4 == 1 else 'gray_concrete' if y < 32 else 'polished_tuff')
    for x, zs in ((17, (14, 18, 22)), (45, (14, 18, 22))):
        for z in zs:
            for y in range(tier(z) + 1, 37):
                if k.empty(x, y, z) and cased(x, y, z):
                    k.set(x, y, z, 'waxed_weathered_cut_copper' if y % 6 == 0 else 'polished_deepslate')
    # Every desk and every chair looks at the screen. What lies on a desk is never the same.
    mine = ['potted_cactus', 'white_carpet', 'cake[bites=4]', 'candle[candles=2,lit=true]', 'flower_pot', 'potted_blue_orchid', 'decorated_pot', 'lantern', 'potted_red_mushroom', 'heavy_weighted_pressure_plate',
            'bell[attachment=floor,facing=north]', 'orange_carpet', 'potted_bamboo', 'brewing_stand', 'potted_dead_bush', 'cobweb', 'skeleton_skull', 'potted_fern', 'red_candle[candles=1]', 'light_blue_carpet']
    glow = {(0, 2), (1, 0), (1, 4), (2, 1), (3, 3), (3, 0)}
    for n, z in enumerate((10, 13, 16, 19)):
        y = tier(z) + 1
        for i, x in enumerate((18, 22, 31, 35, 39)):
            x += n % 2
            lit = 'verdant_froglight' if (n, i) in glow else 'black_concrete'
            k.set(x, y, z, 'polished_deepslate').set(x + 2, y, z, 'polished_deepslate').set(x + 1, y, z, 'polished_deepslate_slab[type=top]')
            k.set(x, y + 1, z, lit if (n + i) % 2 else 'black_concrete').set(x + 2, y + 1, z, lit if (n + i) % 2 == 0 else 'lever[face=floor,facing=north]')
            k.set(x + 1, y + 1, z, mine[n * 5 + i])
            if (n, i) != (3, 4):
                k.set(x + 1, y, z + 1, 'dark_oak_stairs[facing=south]')
    for z in (12, 15, 18, 21):
        for x in (27, 28, 29):
            k.set(x, tier(z) + 1, z, 'polished_deepslate_stairs[facing=south]')
    # The top: the head of the watch, tea on the left and a store of old rolls on the right.
    k.fill(33, 26, 22, 36, 26, 22, 'dark_oak_planks').set(33, 27, 22, 'red_carpet').set(36, 27, 22, 'lantern').set(34, 26, 23, 'dark_oak_stairs[facing=south]')
    k.plan(12, 26, 26, 'FCHW/.../t..', {'F': ('furnace[facing=south]', 'flower_pot'), 'C': ('water_cauldron[level=2]',), 'H': ('spruce_planks', 'cake[bites=1]'), 'W': ('spruce_planks', 'flower_pot'), 't': ('spruce_stairs[facing=north,half=top]', 'flower_pot')})
    for i, (x, z) in enumerate(((40, 26), (40, 27), (40, 28), (42, 26), (42, 27), (39, 29), (41, 29))):
        for j in range((3, 2, 1, 4, 2, 1, 1)[i]):
            k.soft(x, 26 + j, z, 'quartz_pillar[axis=x]').soft(x + 1, 26 + j, z, 'orange_concrete' if (i + j) % 3 == 0 else 'quartz_pillar[axis=x]')
    for x, z, live in ((21, 24, 1), (36, 24, 1), (41, 20, 0), (22, 17, 0)):
        k.pendant(x, 32, z, LAMP if live else 'waxed_copper_bulb[lit=false]')
    # The neck: the gun that lights the glass. Under it the warmest bed of the house.
    k.fill(27, 30, 39, 28, 31, 41, 'waxed_copper_block').fill(27, 30, 38, 28, 31, 38, 'shroomlight')
    for x, y in ((26, 30), (26, 31), (29, 30), (29, 31), (27, 32), (28, 32), (27, 29), (28, 29)):
        k.set(x, y, 39, 'waxed_weathered_cut_copper').set(x, y, 41, 'waxed_weathered_cut_copper')
    k.bed(25, 26, 39, 'south', 'orange').loot(30, 26, 40, 'west').set(29, 26, 40, 'flower_pot').set(30, 26, 39, 'barrel[facing=up]')
    # The roof gave way over the right side and a tree went up through it.
    for x in range(31, 45):
        for z in range(11, 22):
            if math.hypot(x - 38, (z - 16.5) * 1.2) < 3.6 + 1.6 * k.noise(x, z, 0.7, 9):
                for y in range(33, 40):
                    if cased(x, y, z):
                        k.set(x, y, z, 'air')
                y = tier(z)
                k.set(x, y, z, {'moss_block': 4, 'grass_block': 2, 'coarse_dirt': 1})
                if k.empty(x, y + 1, z) and k.rng.random() < 0.55:
                    k.set(x, y + 1, z, {'short_grass': 3, 'fern': 3, 'azalea': 1, 'moss_carpet': 2})
    k.limb([(39, 22, 18, 0.6), (38.4, 30, 17, 0.6), (38, 38, 16.4, 0.6)], 'birch_log')
    for x, y, z, r in ((38, 41, 16, 3.1), (40, 39, 18, 2.0), (36, 39.5, 15, 2.2), (38, 33, 17, 1.6)):
        k.each((x - 4, y - 3, z - 4, x + 4, y + 3, z + 4), lambda a, b, c: 'birch_leaves[persistent=true]' if (a - x) ** 2 + 1.5 * (b - y) ** 2 + (c - z) ** 2 < r * r * (0.75 + 0.5 * k.rng.random()) and k.empty(a, b, c) else None)


def control_stand(k):
    """The legs, the trunk of cables with the stair and the glass round it."""
    cx, cz = CORE
    wood = {'stripped_dark_oak_wood': 3, 'dark_oak_wood': 1}
    for sx, sz, fx, fz in ((11, 11, 6, 4), (44, 11, 49, 4), (12, 25, 6, 33), (43, 25, 49, 33)):
        k.limb([(sx, 12, sz, 2.1), (fx, 0, fz, 1.0)], lambda x, y, z: None if cased(x, y, z) else 'waxed_copper_block' if y < 3 else wood, soft=True)
    for y in range(6, 26):
        for x in range(cx - 6, cx + 7):
            for z in range(cz - 6, cz + 7):
                d = math.hypot(x - cx, z - cz)
                if 4.4 < d <= 5.4 and not cased(x, y, z) and k.empty(x, y, z):
                    post = min(abs(x - cx), abs(z - cz)) == 0 or abs(abs(x - cx) - abs(z - cz)) < 1
                    k.set(x, y, z, 'white_concrete' if post or y in (12, 17) else PANES)
    k.spiral(cx, cz, 1, 25, 'waxed_weathered_cut_copper_slab', 'white_concrete', 4, 0.5)
    for y in range(1, 27):
        for dx, dz, block in ((1, 0, 'orange_concrete'), (-1, 0, 'black_concrete'), (0, 1, 'yellow_concrete'), (0, -1, 'waxed_weathered_copper'), (1, 1, 'black_concrete'), (-1, -1, 'gray_concrete'), (1, -1, 'gray_concrete'), (-1, 1, 'orange_concrete')):
            k.set(cx + dx, y, cz + dz, block)
    k.fill(cx, 27, cz, cx, 29, cz, 'air').set(cx, 27, cz, LAMP)
    for y in range(3, 26, 5):
        k.set(cx + (y % 2 or -1), y, cz + (1 if y % 10 < 5 else -1), LAMP)
    # A railing round the two mouths of the stair.
    for floor, gap in ((13, lambda x, z: z < cz - 2), (25, lambda x, z: z < cz - 2 or x < cx - 3)):
        for x in range(cx - 6, cx + 7):
            for z in range(cz - 6, cz + 7):
                if 4.4 < math.hypot(x - cx, z - cz) <= 5.2 and k.empty(x, floor + 1, z) and not k.empty(x, floor, z) and not gap(x, z):
                    k.set(x, floor + 1, z, BARS)


def control_valves(k):
    """The room under the steps of the hall. The set runs on valves and a third of them are still warm."""
    live = {(20, 21), (24, 17), (33, 21), (37, 25), (37, 17), (41, 21), (20, 14), (33, 14)}
    for x, z in ((20, 14), (24, 14), (33, 14), (37, 14), (41, 14), (20, 17), (24, 17), (33, 17), (37, 17), (41, 17), (20, 21), (24, 21), (33, 21), (37, 21), (41, 21), (20, 25), (37, 25), (41, 25)):
        roof = tier(z + 1) - 2
        high = roof - 14 - (1 if z > 14 else 0)
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            k.set(x + dx, 14, z + dz, 'polished_blackstone')
        if (x, z) == (41, 17):
            continue
        for y in range(15, 14 + high):
            broken = (x, z) == (24, 21) and y > 17
            core = 'waxed_copper_grate' if (y - 15) % 3 else LAMP if (x, z) in live else 'waxed_copper_bulb[lit=false]'
            if (x, z) in live and (y - 15) % 3 == 1:
                core = 'shroomlight'
            if not broken:
                k.set(x, y, z, core)
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if not broken or k.rng.random() < 0.25:
                    k.set(x + dx, y, z + dz, 'orange_stained_glass' if (x, z) in live and y < 17 else 'glass')
        if (x, z) != (24, 21):
            k.set(x, 14 + high, z, 'waxed_weathered_cut_copper')
        else:
            k.set(x, 18, z, 'fern').set(x, 17, z, 'moss_block')


def control_knobs(k):
    """What is behind the panel: a loudspeaker as high as a room and over it the works of the two knobs."""
    for x in range(9, 16):
        for z in range(9, 26):
            y = 25
            if k.empty(x, y, z) and cased(x, y, z):
                k.set(x, y, z, 'waxed_weathered_copper_grate' if (x + z) % 5 == 0 else 'polished_tuff')
    k.each((9, 14, 25, 15, 36, 25), lambda x, y, z: 'gray_concrete' if cased(x, y, z) and k.empty(x, y, z) else None)
    # Up to the row of the line along the wall of the hall.
    k.air(16, 26, 22, 16, 28, 23).set(16, 29, 22, LAMP)
    k.flight(14, 26, 16, 'north', 3, 2, 'polished_deepslate_stairs', 'polished_tuff')
    k.fill(14, 28, 9, 15, 28, 13, 'polished_tuff').fill(14, 26, 9, 15, 27, 13, 'gray_concrete')
    k.air(16, 29, 9, 16, 31, 10).set(16, 28, 9, 'shroomlight').set(16, 28, 10, 'shroomlight').stripes(16, 32, 9, 16, 32, 10)
    for z in range(9, 14):
        k.set(13, 29, z, BARS).set(13, 28, z, 'waxed_weathered_cut_copper')
    k.pendant(12, 33, 20, LAMP)
    for z in (18, 21, 24):
        k.fill(15, 26, z, 15, 36, z, 'polished_basalt[axis=y]').set(15, 30, z, 'waxed_copper_block')
    k.fill(10, 26, 22, 10, 26, 24, 'spruce_planks').set(10, 27, 22, 'grindstone[face=floor,facing=east]').set(10, 27, 24, 'lantern').set(10, 26, 21, 'barrel[facing=up]').set(11, 26, 24, 'crafting_table').set(10, 27, 23, 'lightning_rod[facing=up]')
    # The knobs, outside and in.
    for cy, r, turn in ((33, 2.5, 40), (28, 2.5, 215)):
        for x in range(9, 16):
            for y in range(cy - 3, cy + 4):
                d = math.hypot(x - 12, y - cy)
                if d <= r:
                    k.set(x, y, 7, 'polished_deepslate' if d > 1.6 else 'white_concrete')
                if d <= 1.5:
                    k.set(x, y, 6, 'white_concrete')
        k.set(12 + round(1.2 * math.cos(math.radians(turn))), cy + round(1.2 * math.sin(math.radians(turn))), 6, 'orange_concrete')
        k.wheel(12, cy, 10 if cy > 30 else 11, 2.2, 'z', 'waxed_copper_block', 'waxed_weathered_cut_copper', 'polished_deepslate', 6, 'waxed_copper_block')
        k.set(12, cy, 9, 'polished_basalt[axis=z]').set(12, cy, 10, 'polished_basalt[axis=z]')
    for y in (22, 24):
        k.air(10, y, 8, 14, y, 8)
    for x in range(10, 15):
        k.set(x, 21, 7, 'light_gray_concrete').set(x, 25, 7, 'light_gray_concrete').set(x, 23, 7, 'light_gray_concrete')
    # The loudspeaker that woke the building. Somebody put an armchair in front of it.
    for x in range(9, 17):
        for y in range(14, 25):
            d = math.hypot(x - 12.5, y - 19)
            for z, r0, r1, block in ((13, 3.0, 9, 'dark_oak_planks'), (13, 2.4, 3.0, 'white_concrete'), (12, 1.5, 2.9, 'black_wool'), (11, 0.8, 2.0, 'gray_wool'), (11, 0.0, 0.8, 'black_concrete'), (12, 0.0, 0.8, 'black_concrete')):
                if r0 <= d < r1 and k.empty(x, y, z) and cased(x, y, z):
                    k.set(x, y, z, block)
    k.each((9, 14, 9, 15, 24, 12), lambda x, y, z: 'gray_wool' if k.empty(x, y, z) and cased(x, y, z) else None)
    k.set(11, 14, 19, 'red_wool').set(12, 14, 19, 'mangrove_stairs[facing=south]').set(13, 14, 19, 'mangrove_stairs[facing=south]').set(14, 14, 19, 'red_wool')
    k.set(10, 14, 16, 'jukebox').set(10, 14, 15, 'note_block').set(10, 15, 15, 'flower_pot').loot(10, 14, 22, 'east')
    k.plan(10, 14, 16, '...../.cccc./', {'c': ('brown_carpet',)}).set(10, 14, 23, 'bookshelf').set(10, 15, 23, 'potted_fern')
    k.set(13, 22, 19, LAMP).set(13, 23, 19, 'iron_chain[axis=y]').set(13, 24, 19, 'iron_chain[axis=y]')
    k.air(16, 14, 19, 16, 16, 20).set(16, 17, 19, LAMP)


def control_line(k):
    """The end of the line: the recorder, the chair of the one who stayed and the paper."""
    k.fill(41, 28, 9, 45, 28, 12, 'waxed_weathered_cut_copper').fill(42, 28, 8, 45, 28, 8, 'waxed_weathered_cut_copper')
    k.fill(45, 27, 9, 45, 27, 12, 'waxed_weathered_cut_copper_stairs[facing=east,half=top]')
    k.air(41, 29, 9, 45, 31, 12)
    k.fill(42, 29, 8, 44, 29, 8, 'quartz_pillar[axis=x]').set(43, 29, 8, 'orange_concrete').set(45, 29, 8, 'polished_deepslate').set(45, 30, 8, 'polished_deepslate').set(41, 29, 8, 'air')
    k.fill(42, 29, 9, 45, 29, 9, 'polished_deepslate').set(43, 30, 9, 'lightning_rod[facing=north]').set(44, 30, 9, 'waxed_copper_bulb[lit=true]').set(42, 30, 9, 'stone_button[face=floor]').set(45, 30, 9, 'black_concrete')
    k.loot(45, 29, 11, 'west', 'best').set(45, 29, 10, 'barrel[facing=up]').set(45, 30, 10, 'candle[candles=3,lit=true]').set(43, 29, 11, 'dark_oak_stairs[facing=south]').set(44, 29, 12, 'flower_pot')
    for x in range(42, 46):
        k.set(x, 29, 12, BARS)
    k.note(41, 29, 12, 'Watch log', 'Monday: four alarms.\nTuesday: nine alarms.\nWednesday: everybody goes home at three.', 'Thursday: one straight line.\nFriday: one straight line.', 'No alarm since. The best week we ever had. I am staying to see how it goes on.', facing='north')
    # The paper: down inside the glass, over the bar and down to the ground.
    def sheet(x, y, z):
        k.set(x, y, z, 'orange_concrete' if x == 43 else 'white_concrete')
    for x in (42, 43, 44):
        for y in range(22, 29):
            sheet(x, y, 7)
        for z in (7, 6, 5):
            sheet(x, 21, z)
        last = 5
        for y in range(20, 0, -1):
            z = 5 if y > 14 or y < 5 else 4
            for zz in range(min(z, last), max(z, last) + 1):
                sheet(x, y, zz)
            last = z
    for z in range(4, 0, -1):
        for x in (42, 43, 44):
            k.set(x, 1, z, 'orange_carpet' if x == 43 else 'white_carpet')
    for x in range(41, 37, -1):
        for z in (1, 2, 3):
            k.set(x, 1, z, 'orange_carpet' if z == 2 else 'white_carpet')
    k.set(43, 1, 3, 'white_carpet').set(43, 1, 1, 'white_carpet').set(42, 1, 2, 'orange_carpet')


def control_remote(k):
    """The way in: a remote control on its back, with coloured buttons in the roof."""
    def body(x, z, grow=0.0):
        a, b = abs(x - 28) - 3.4, abs(z - 22) - 10.4
        return math.hypot(max(a, 0), max(b, 0)) + min(max(a, b), 0) <= 4 + grow
    cx, cz = CORE
    for x in range(19, 38):
        for z in range(6, 39):
            if body(x, z):
                k.set(x, 0, z, 'polished_andesite' if (x + 2) % 5 == 0 or z % 5 == 0 else 'smooth_stone')
                wall = any(not body(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1))
                core = math.hypot(x - cx, z - cz) <= 4.4
                if wall:
                    side = x in (21, 35)
                    for y in range(1, 6):
                        k.set(x, y, z, 'polished_deepslate' if y == 1 or y == 5 or not side or z % 4 == 0 else PANES)
                if not core:
                    k.set(x, 6, z, 'waxed_weathered_cut_copper' if wall else 'gray_concrete')
                if 4.4 < math.hypot(x - cx, z - cz) <= 5.4 and not wall and not (z < cz - 2 and abs(x - cx) < 4):
                    for y in range(1, 6):
                        k.set(x, y, z, 'white_concrete' if (x + z) % 3 == 0 or y == 5 else PANES)
            elif body(x, z, 1.0):
                k.soft(x, 6, z, 'waxed_weathered_cut_copper_slab[type=bottom]')
    colours = ('red', 'white', 'lime', 'yellow', 'light_blue', 'white', 'white', 'orange', 'white', 'magenta', 'white', 'blue')
    for i, colour in enumerate(colours):
        x, z = (23, 27, 32)[i % 3], 11 + 3 * (i // 3)
        k.fill(x, 6, z, x + 1, 6, z + 1, colour + '_stained_glass')
    # The big red one stands on its edge over the door and still works.
    k.fill(26, 7, 8, 29, 9, 8, 'gray_concrete').fill(27, 7, 7, 28, 8, 7, 'red_stained_glass').fill(27, 7, 8, 28, 8, 8, LAMP).fill(26, 7, 7, 26, 9, 7, 'waxed_weathered_cut_copper').fill(29, 7, 7, 29, 9, 7, 'waxed_weathered_cut_copper').fill(26, 9, 7, 29, 9, 7, 'waxed_weathered_cut_copper')
    # The door.
    k.air(26, 1, 8, 29, 4, 9).stripes(25, 1, 8, 25, 5, 8).stripes(30, 1, 8, 30, 5, 8).stripes(25, 5, 8, 30, 5, 8)
    k.door(26, 1, 8, 'north', 'waxed_weathered_copper_door', opened=True).door(29, 1, 8, 'north', 'waxed_weathered_copper_door', opened=True)
    for x in range(22, 34):
        for z in range(0, 9):
            if k.free(x, 0, z) and (24 <= x <= 31):
                k.set(x, 0, z, k.paved(x, z, 3))
    # Porter's desk under a wall of small sets that all show the same.
    for z in range(11, 20):
        for y in (2, 3, 4):
            k.set(21, y, z, 'white_concrete' if z % 3 == 2 else 'shroomlight' if y == 3 and z != 16 else 'black_concrete')
        k.set(21, 1, z, 'polished_deepslate')
    k.fill(24, 1, 12, 24, 1, 17, 'spruce_planks').set(23, 1, 12, 'spruce_planks').set(24, 2, 12, 'lantern').set(24, 2, 14, 'white_carpet').set(24, 2, 16, 'flower_pot').set(23, 1, 14, 'spruce_stairs[facing=west]').set(22, 1, 18, 'barrel[facing=up]')
    k.lockers(34, 1, 11, 'west', 5).set(34, 1, 17, 'spruce_stairs[facing=east]').set(34, 1, 18, 'spruce_stairs[facing=east]').set(34, 1, 19, 'decorated_pot').set(34, 2, 19, OLIVE)
    k.note(31, 1, 10, 'Before you go', 'Windows shut.\nKettle off.\nLast one out pulls the plug.', facing='south')
    for x in (24, 25, 31, 32):
        k.set(x, 1, 21, BARS)
    k.set(26, 1, 21, 'waxed_weathered_copper').set(30, 1, 21, 'waxed_weathered_copper')
    k.set(28, 5, 20, LAMP).set(24, 5, 24, LAMP).set(32, 5, 24, LAMP)
    for x, z in ((23, 11), (32, 14), (27, 17), (23, 20)):
        k.fill(x, 5, z, x + 1, 5, z + 1, 'pearlescent_froglight')


def control_plug(k):
    """The cable runs from the neck across the grass. The last one out pulled the plug."""
    rubber = {'black_concrete': 3, 'polished_blackstone': 1}
    k.limb([(27.5, 29, 43, 1.2), (27, 27, 45, 1.0), (26, 14, 45, 0.9), (25, 1, 44, 0.9), (20, 0.8, 42, 0.9), (14, 0.8, 43, 0.9), (13, 0.8, 38, 0.9), (20, 0.8, 38.5, 0.9), (30, 0.8, 41, 0.9), (37, 0.8, 41, 0.9), (39, 1, 34, 1.0), (43.5, 1.8, 29.5, 1.4)], rubber, soft=True)
    k.limb([(43.6, 2.2, 29.5, 1.6), (44, 2.6, 32, 2.4), (44, 2.6, 35, 2.6)], 'black_concrete')
    for x in (42.6, 45.4):
        k.fill(round(x), 3, 37, round(x), 3, 39, 'waxed_copper_block')
    k.fill(37, 0, 45, 51, 0, 46, 'smooth_stone').fill(38, 1, 46, 50, 8, 46, 'white_concrete').fill(38, 1, 45, 50, 1, 45, 'polished_tuff').fill(37, 9, 45, 51, 9, 46, 'waxed_weathered_cut_copper_slab[type=bottom]')
    for x in range(38, 51):
        for y in range(2, 9):
            d = math.hypot(x - 44, y - 5)
            k.set(x, y, 45, 'black_concrete' if (x, y) in ((43, 5), (45, 5), (42, 5), (46, 5)) and x in (42, 46) else 'gray_concrete' if d <= 3.2 else 'light_gray_concrete' if abs(x - 44) <= 4 else k.pick((x // 4, y // 4), SKIN))
    for x in (38, 44, 50):
        k.fill(x, 0, 47, x, 8, 47, 'polished_tuff')
    k.soft(23, 0, 44, 'moss_block')
    # A crocheted mat under the set, as big as the lawn.
    for x in range(3, 53):
        for z in range(1, 44):
            r, a = math.hypot(x - 27.5, z - 20), math.atan2(z - 20, x - 27.5)
            lace = r < 19.5 + 1.8 * abs(math.sin(a * 9)) and (r % 4.5 < 1.3 or abs(math.sin(a * 9)) < 0.22 or 17.5 < r and abs(math.sin(a * 9)) > 0.75)
            if lace and k.free(x, 0, z) and k.rng.random() < 0.86:
                k.set(x, 0, z, {'white_concrete': 4, 'polished_calcite': 2, 'smooth_quartz': 1})
    k.wild()
    k.vines(8, 0.12, on=('white_concrete', 'light_gray_concrete', 'polished_calcite', 'waxed_weathered_cut_copper'))
# the canteen

CAKE = (28, 20)  # the middle of the cake
LAYERS = ((12, 13, 20), (9, 21, 27), (6, 28, 33))  # its three layers: how wide, the first row, the roof
SPONGE = ('orange_concrete', 'smooth_sandstone', 'smooth_sandstone', 'white_concrete', 'smooth_sandstone')
ICING = {'white_concrete': 6, 'snow_block': 3, 'smooth_quartz': 1}
CLOTH = {'white_concrete': 5, 'white_wool': 3}
GLAZE = {'brown_terracotta': 3, 'brown_concrete': 2}
TRAY = 'heavy_weighted_pressure_plate'


def sliced(x, z, more=0.0):
    """Whether x, z lies in the slice that was cut out of the north side."""
    return z < CAKE[1] and abs(x - CAKE[0]) <= (CAKE[1] - z) * 0.45 + more


def slide(x, z):
    """How high the hill is at x, z: icing that slid off the cake, over the edge of the table and out on the grass."""
    mid = 28 + 1.3 * math.sin(z / 4.5)
    if not 24 <= z <= 47:
        return 0
    if z < 34:
        wide = 5.5 + (z - 24) * 0.5
        return round(27 - max(0.0, z - 27.5) * 1.45 - 2.4 * (abs(x - mid) / wide) ** 6) if abs(x - mid) <= wide else 0
    off = max(0.0, abs(x - mid) - 10 - (z - 34) * 0.25)
    return max(0, round(15 - (z - 34) * 1.17 - off * 1.7))


def canteen():
    k = Lot('canteen', 52, 'PURPOSE: the canteen. READS: a laid table for giants. A white cloth hangs down on all sides in folds, two glasses stand on it and in the middle a cake of three layers with candles, one of them still burning. '
            'One slice has been cut and the knife lies across the gap. At the back the icing has slid off the cake down to the grass and made a very good hill. PLACE: under the big table stands one of forty blocks, laid for a farewell nobody came to. '
            'The kitchen is under the hill, the bakery and the baker live in the cake.')
    canteen_hill(k)
    canteen_table(k)
    canteen_cake(k)
    canteen_hall(k)
    canteen_kitchen(k)
    canteen_layers(k)
    canteen_grounds(k)
    k.crumbs()
    k.ways_in((27, 1, 0))
    return k


def canteen_hill(k):
    for x in range(56):
        for z in range(24, 48):
            top = slide(x, z)
            if top < 1:
                continue
            low = 13 if z < 34 else 0
            for y in range(low, top + 1):
                green = z > 34 and k.noise(x, z, 0.3, 14) * 0.9 + (z - 34) / 13 * 0.62 > 0.86
                if y > top - 2:
                    k.set(x, y, z, {'moss_block': 3, 'grass_block': 2} if green and y == top else 'dirt' if green else ICING)
                else:
                    k.set(x, y, z, SPONGE[y % 5] if z < 34 else 'packed_mud')


def canteen_table(k):
    """The slab, the cloth that hangs from it and the glass wall that stands back under the hem."""
    for x in range(5, 51):
        for z in range(7, 34):
            if not (z > 12 and sliced(x, z)):
                k.set(x, 11, z, 'dark_oak_planks' if (z - 7) % 4 else 'stripped_dark_oak_wood').set(x, 12, z, k.pick(('cloth', x // 5, z // 5), CLOTH))
    rim = [(x, 7, 0, -1) for x in range(5, 51)] + [(50, z, 1, 0) for z in range(7, 34)] + [(x, 33, 0, 1) for x in range(50, 4, -1)] + [(5, z, -1, 0) for z in range(33, 6, -1)]
    for i, (x, z, ox, oz) in enumerate(rim):
        hem = 4 + (round(2.6 * max(0.0, 1 - ((x - 27.5) / 8) ** 2)) if oz < 0 else 0)
        for y in range(hem, 13):
            proud = y < 12 and math.cos(math.tau * i / 7) > -0.3 + (y - 4) * 0.15
            row = y - hem
            paint = 'orange_concrete' if row == 0 or row < 3 and (i // 2 + row) % 2 else k.pick((i // 3, y // 3), CLOTH)
            if oz > 0 and slide(x, z) > y and 13 < x < 43:
                continue
            k.set(x, y, z, 'white_stained_glass' if not proud and 5 < y < 11 and row > 2 and i % 7 == 3 or not proud and y in (8, 9) and i % 7 in (3, 4) else paint)
            if proud:
                k.set(x + ox, y, z + oz, paint)
    k.fill(12, 7, 6, 44, 11, 6, 'white_concrete').letters(43, 7, 5, 'north', 'CANTEEN')
    # The spilled glass has left a stain on the cloth.
    for x in range(4, 12):
        for y in range(4, 13):
            for z in (6, 7):
                if not k.empty(x, y, z) and y > (4, 8, 7, 5, 9, 6, 4, 10)[x - 4] and abs(x - 8) < 1.6 + 0.3 * (y - 4):
                    k.set(x, y, z, 'red_terracotta')
    # Glass under the hem.
    k.glazing(6, 8, 49, 8, 1, 4, 'north', 5, 'white_concrete', broken=0.12, blinds=0.1).glazing(6, 8, 6, 30, 1, 4, 'west', 4, 'white_concrete', broken=0.1).glazing(49, 8, 49, 30, 1, 4, 'east', 4, 'white_concrete', broken=0.1)
    k.fill(6, 5, 8, 49, 5, 8, 'white_concrete').fill(6, 5, 8, 6, 5, 33, 'white_concrete').fill(49, 5, 8, 49, 5, 33, 'white_concrete')
    for x in range(6, 50):
        for z in range(8, 34):
            k.set(x, 0, z, 'polished_deepslate' if x in (6, 49) or z == 8 else 'polished_calcite' if (x // 2 + z // 2) % 2 else 'light_gray_concrete')
    # Two glasses. One is full, the other one fell.
    for y, r in ((13, 3.2), (14, 1.0), (15, 0.6), (16, 0.6), (17, 1.0), (18, 2.4), (19, 3.0), (20, 3.4), (21, 3.4), (22, 3.4), (23, 3.2)):
        k.disc(44, y, 14, r, 'light_blue_stained_glass' if 13 < y < 18 else 'glass')
        if 18 < y < 22:
            k.disc(44, y, 14, r - 1.2, 'orange_stained_glass')
        elif y > 21:
            k.disc(44, y, 14, r - 1.1, 'air')
    for i, r in enumerate((3.2, 0.9, 0.6, 0.6, 1.2, 2.6, 3.2, 3.4, 3.4, 3.2)):
        z = 25 - i
        for x in range(5, 16):
            for y in range(13, 21):
                d = math.hypot(x - 10, y - 13 - min(r, 3.3) + 0.4)
                if d <= r and (i < 5 or d > r - 1.2):
                    k.set(x, y, z, 'glass')
    for x in range(5, 16):
        for z in range(7, 17):
            if math.hypot(x - 9.5, (z - 11) * 0.8) < 3.4 + 1.6 * k.noise(x, z, 0.8, 3):
                k.set(x, 12, z, 'red_terracotta')


def canteen_cake(k):
    cx, cz = CAKE
    for n, (r, low, roof) in enumerate(LAYERS):
        for x in range(cx - 13, cx + 14):
            for z in range(cz - 13, cz + 14):
                d, a = math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx))
                gone = slide(x, z) if z > 27 and slide(x, z) else 99  # what slid off with the icing
                if sliced(x, z):
                    continue
                if d <= r:
                    wall, face = d > r - 1.1, sliced(x, z, 1.4)
                    for y in range(low, min(roof, gone) + 1):
                        if y == roof:
                            k.set(x, y, z, k.pick(('top', n, x // 3, z // 3), ICING))
                        elif wall and not (face and y < roof):
                            k.set(x, y, z, k.pick(('icing', n, int((a + 180) // 20), y // 4), ICING))
                        elif face or n == 2:
                            k.set(x, y, z, SPONGE[y % 5])
                        elif not k.empty(x, y, z):
                            k.set(x, y, z, 'air')
                    if n == 0 and not wall and not face:
                        k.set(x, 12, z, 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
                elif d <= r + 1 and k.empty(x, roof, z) and gone == 99:
                    # The glaze ran down over the edge in tongues.
                    step = int((a + 180) / 360 * round(r * 2.4))
                    for y in range(roof - (k.pick(('glaze', n, step), {1: 2, 2: 3, 3: 3, 5: 1}) if step % 2 else 0), roof + 1):
                        k.soft(x, y, z, GLAZE)
                    k.soft(x, low, z, 'waxed_weathered_cut_copper')
        # Windows and rosettes along the edge.
        for i in range(int(r * 1.7)):
            a = math.tau * (i + 0.5) / int(r * 1.7)
            x, z = round(cx + (r - 0.6) * math.cos(a)), round(cz + (r - 0.6) * math.sin(a))
            if n < 2 and not sliced(x, z, 2.5) and not slide(x, z):
                for y in (low + 2, low + 3):
                    for dx in (0, 1) if abs(math.sin(a)) > 0.7 else (0,):
                        for dz in (0, 1) if abs(math.cos(a)) > 0.7 else (0,):
                            if not k.empty(x + dx, y, z + dz) and k.get(x + dx, y, z + dz) in ICING:
                                k.set(x + dx, y, z + dz, PANES)
        # Candles stand along the edges, burnt down to every length.
        for i in range((11, 7, 0)[n]):
            a = math.tau * (i + 0.5) / (11, 7, 1)[n]
            x, z = round(cx + (r - 2.2 + n * 1.2) * math.cos(a)), round(cz + (r - 2.2 + n * 1.2) * math.sin(a))
            if not sliced(x, z, 1.5) and not slide(x, z) and not (n == 1 and -0.2 < math.sin(a) and math.cos(a) > 0):
                high = k.pick(('candle', n, i), {2: 1, 4: 2, 5: 3, 6: 2})
                for y in range(roof + 1, roof + 1 + high):
                    k.set(x, y, z, 'orange_concrete' if (y + i) % 3 == 0 else 'white_concrete')
                k.set(x, roof + 1 + high, z, 'polished_blackstone_wall')
    # Candles. The tall one in the middle has not gone out.
    for x, z, high, live in ((24, 21, 7, 0), (32, 20, 8, 0), (28, 21, 12, 1), (25, 17, 5, 0), (31, 17, 4, 0), (30, 24, 6, 0)):
        for y in range(34, 34 + high):
            for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if live else ((0, 0),):
                k.set(x + dx, y, z + dz, 'orange_concrete' if (y + dx + 2 * dz) % 4 == 0 else 'white_concrete')
        k.set(x, 34 + high, z, 'polished_blackstone_wall')
        if live:
            y = 34 + high
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                k.set(x + dx, y + 1, z + dz, 'shroomlight')
            k.fill(x, y + 1, z, x, y + 3, z, 'ochre_froglight').set(x, y + 4, z, 'shroomlight')
    # The knife. Its back is as wide as a shoe.
    z = 14
    k.fill(22, 25, z, 36, 27, z, 'light_gray_concrete').fill(22, 25, z, 35, 25, z, 'white_concrete').set(36, 25, z, 'air').set(37, 27, z, 'light_gray_concrete')
    k.fill(12, 26, z, 21, 27, z, 'dark_oak_wood[axis=x]').fill(20, 25, z, 21, 27, z, 'waxed_copper_block').set(11, 26, z, 'dark_oak_wood[axis=x]').set(14, 26, z, 'waxed_copper_block').set(17, 26, z, 'waxed_copper_block')
    # Part of the edge went with the icing. The way round is on the other side.
    for x in range(cx, cx + 10):
        for z in range(cz, cz + 9):
            d, a = math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx))
            if 6.1 < d <= 10.2 and 4 < a < 56:
                k.air(x, 26 if d < 7.9 else 24 + k.rng.randint(0, 1) if 14 < a < 46 else 27, z, x, 28, z)


def canteen_hall(k):
    """The hall under the table: long, narrow and high. The table stands in it."""
    # A passage along the front with a gallery for the band over it.
    k.fill(7, 5, 9, 48, 5, 12, 'dark_oak_planks')
    for x in range(7, 49):
        post = (x - 7) % 5 == 0
        for y in range(1, 5):
            k.set(x, y, 12, 'white_concrete' if post or y == 4 else 'dark_oak_planks' if y == 1 else 'white_stained_glass')
        k.set(x, 6, 12, 'white_concrete' if post else BARS)
    k.air(45, 1, 12, 48, 3, 12)
    k.flight(12, 1, 9, 'west', 5, 2, 'dark_oak_stairs', 'dark_oak_planks')
    # Feet of the big table at the corners, under the hem.
    for x, z in ((5, 7), (50, 7), (5, 33), (50, 33)):
        for y in range(0, 4):
            k.disc(x, y, z, (1.0, 1.5, 1.0, 1.4)[y], 'stripped_dark_oak_wood')
    # The south wall with the hatch of the kitchen and what they had cut out of paper.
    for x in range(7, 49):
        for y in range(1, 11):
            k.set(x, y, 22, 'polished_tuff' if y == 1 else 'light_gray_concrete' if x % 7 == 0 else k.pick(('wall', x // 7, y // 4), SKIN))
    for x in range(7, 49, 7):
        k.fill(x, 1, 21, x, 10, 21, 'dark_oak_planks')
    k.air(22, 2, 22, 33, 3, 22).fill(22, 1, 22, 33, 1, 22, 'spruce_planks').fill(22, 4, 21, 33, 4, 21, 'waxed_weathered_cut_copper').air(16, 1, 22, 17, 3, 22).air(38, 1, 22, 39, 3, 22)
    k.letters(43, 5, 21, 'north', 'GOODBYE', gone=(6,))
    k.set(12, 1, 20, 'orange_concrete').set(13, 1, 20, 'orange_concrete').set(12, 1, 21, 'orange_concrete').set(15, 1, 20, 'orange_carpet').set(11, 1, 19, 'orange_carpet')
    # Paper chains from the gallery to the wall.
    for n, x in enumerate((9, 17, 34, 41)):
        k.set(x, 10, 13, 'white_wool').set(x, 10, 21, 'white_wool')
        for i in range(9):
            y = 9 - round(1.6 * math.sin(math.pi * i / 8))
            if n != 2 or i < 4:
                for yy in (y, 9 - round(1.6 * math.sin(math.pi * min(i + 1, 8) / 8))):
                    k.soft(x, yy, 13 + i, ('orange_wool', 'white_wool', 'lime_wool', 'white_wool', 'light_blue_wool')[(i + n) % 5])
    # Forty blocks of table.
    dishes = {1: ('light_gray_carpet', 'flower_pot'), 2: ('white_carpet', 'light_gray_carpet'), 3: ('candle[candles=3,lit=true]', 'candle[candles=4,lit=true]'), 4: ('flower_pot', 'white_carpet'), 0: ('light_gray_carpet', 'potted_oxeye_daisy')}
    kinds = ['spruce', 'spruce', 'spruce', 'birch', 'dark_oak', 'mangrove', 'waxed_weathered_cut_copper', 'polished_andesite', 'cherry']
    for x in range(8, 48):
        for j, z in enumerate((16, 17)):
            k.set(x, 1, z, 'smooth_quartz_slab[type=top]').set(x, 2, z, dishes[x % 5][(j + x // 5) % 2])
        if x % 2 == 0 and x not in (26, 28):
            k.set(x, 1, 15, k.rng.choice(kinds) + '_stairs[facing=north]').set(x, 1, 18, k.rng.choice(kinds) + '_stairs[facing=south]')
    for x, z in ((14, 16), (21, 17), (36, 16), (44, 17)):
        k.set(x, 2, z, 'cake')
    k.set(8, 2, 16, 'white_carpet').set(8, 2, 17, 'candle[candles=1,lit=true]').set(9, 2, 17, 'cake[bites=1]').set(7, 1, 16, 'dark_oak_stairs[facing=west]').set(7, 1, 17, 'barrel[facing=up]')
    # One guest came. The chair is still pushed back.
    k.set(10, 1, 18, 'air').set(11, 1, 19, 'spruce_stairs[facing=south]').set(10, 2, 17, 'light_gray_carpet')
    k.note(7, 1, 19, 'Speech', 'Thank you all for coming.\n(Wait for the clapping.)', 'I will be short.\n(Wait for the laughing.)', 'We will all see each other again on Monday.\n(Wait.)', facing='east')
    # What comes in where the knife went through the big table as well.
    for x in range(22, 35):
        for z in range(13, 22):
            if math.hypot(x - 28, z - 16) < 3.8 + 1.8 * k.noise(x, z, 0.7, 6):
                k.set(x, 0, z, {'moss_block': 4, 'grass_block': 2, 'rooted_dirt': 1})
                k.soft(x, 1, z, k.rng.choice(['short_grass', 'fern', 'air', 'moss_carpet']))
    for x in range(24, 33):
        for z in (16, 17):
            k.set(x, 2, z, 'moss_carpet' if k.rng.random() < 0.8 else 'air')
    k.beam((26, 0, 14), (26, 7, 14), 'oak_log').beam((26, 7, 14), (27, 12, 15), 'oak_log').beam((27, 12, 15), (27, 16, 15), 'oak_log')
    for x, y, z, r in ((27, 17, 15, 2.5), (29, 15, 14, 1.8)):
        k.each((x - 3, y - 3, z - 3, x + 3, y + 3, z + 3), lambda a, b, c: 'oak_leaves[persistent=true]' if (a - x) ** 2 + 1.4 * (b - y) ** 2 + (c - z) ** 2 < r * r * (0.8 + 0.4 * k.rng.random()) and k.empty(a, b, c) and sliced(a, c, 0.4) else None)
    for x, live in ((13, 1), (20, 0), (37, 1), (43, 1)):
        k.pendant(x, 8, 16, LAMP if live else 'waxed_copper_bulb[lit=false]')
    # The gallery of the band. They played until five.
    for x in (22, 24, 26, 31, 33):
        k.set(x, 6, 10, 'spruce_stairs[facing=north]')
    for x, block in ((23, 'note_block'), (25, 'note_block'), (30, 'jukebox'), (34, 'note_block'), (20, 'bell[attachment=floor,facing=south]')):
        k.set(x, 6, 11, block)
    k.fill(36, 6, 9, 37, 7, 10, 'orange_wool').fill(36, 6, 11, 37, 7, 11, 'white_wool').set(28, 6, 11, 'oak_fence').set(28, 7, 11, 'white_carpet').set(15, 6, 9, 'barrel[facing=up]').set(16, 6, 9, 'lantern')
    # Coats that were never fetched, a rack for twelve trays and the rail of the queue.
    for x, colour in ((15, 'gray'), (18, 'brown'), (19, 'blue'), (22, 'green')):
        k.set(x, 2, 11, colour + '_wool').set(x, 3, 11, 'waxed_weathered_copper_trapdoor[half=top,facing=north,open=false]')
    k.set(16, 1, 11, 'spruce_stairs[facing=south]').set(17, 1, 11, 'spruce_stairs[facing=south]').set(21, 1, 11, 'decorated_pot')
    for i in range(6):
        k.set(33 + i, 1, 11, 'waxed_weathered_cut_copper').set(33 + i, 2, 11, 'waxed_weathered_copper_trapdoor[half=top,facing=north,open=false]').set(33 + i, 3, 11, 'waxed_weathered_copper_trapdoor[half=top,facing=north,open=false]')
    k.note(32, 1, 11, 'Trays', 'There are twelve trays.\nPlease bring your tray back.', 'Brought back today: none.', 'The hill behind the canteen is not a part of the canteen.', facing='north')
    for x in range(34, 42, 2):
        k.set(x, 1, 9, BARS)
    k.set(28, 4, 10, LAMP).set(41, 4, 10, LAMP).set(47, 4, 10, LAMP).set(18, 4, 10, 'waxed_copper_bulb[lit=false]')
    # The door.
    k.air(26, 1, 6, 29, 4, 8).fill(25, 1, 7, 25, 5, 8, 'white_concrete').fill(30, 1, 7, 30, 5, 8, 'white_concrete').fill(25, 5, 7, 30, 6, 8, 'white_concrete')
    k.door(26, 1, 8, 'north', 'waxed_weathered_copper_door', opened=True).door(29, 1, 8, 'north', 'waxed_weathered_copper_door', opened=True)


def canteen_kitchen(k):
    """The kitchen and under the hill the washing up. A stair goes up through the table into the cake."""
    for x in range(7, 49):
        for z in range(23, 34):
            k.set(x, 0, z, 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
    for x in range(18, 39):
        for z in range(33, 43):
            room = min(slide(x, z) - 3, 8 if z > 33 else 5)
            if room >= 3 and (z > 34 or 30 <= x <= 34):
                k.air(x, 1, z, x, room, z).set(x, 0, z, 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
    for x in range(7, 49):
        for y in range(1, 11):
            if not (30 <= x <= 34 and y < 4):
                k.set(x, y, 33, k.pick(('back', x // 6, y // 4), SKIN))
    for x in (13, 42):
        for z in range(23, 33):
            for y in range(1, 11):
                k.set(x, y, z, 'polished_tuff' if y == 1 else 'light_gray_concrete' if z % 5 == 0 else k.pick((x, z // 5, y // 4), SKIN))
        k.air(x, 1, 25, x, 3, 26)
    # A pot nobody could lift, stoves under a hood and the counter behind the hatch.
    k.drum(25, 1, 5, 28, 2.6, 'waxed_copper_block', 'yellow_terracotta').disc(25, 5, 28, 1.6, 'yellow_terracotta').set(22, 4, 28, 'waxed_weathered_cut_copper').set(28, 4, 28, 'waxed_weathered_cut_copper').beam((26, 6, 28), (29, 10, 27), 'stripped_dark_oak_wood')
    for z, block in ((24, 'smoker[facing=west]'), (25, 'furnace[facing=west]'), (28, 'blast_furnace[facing=west]'), (29, 'furnace[facing=west]'), (30, 'smoker[facing=west]')):
        k.set(41, 1, z, block).set(41, 5, z, 'waxed_weathered_cut_copper').set(40, 5, z, 'waxed_weathered_cut_copper').set(41, 6, z, 'waxed_weathered_cut_copper')
    k.fill(41, 7, 27, 41, 10, 28, 'waxed_weathered_copper').set(41, 5, 27, 'waxed_weathered_cut_copper').set(41, 6, 27, 'waxed_weathered_cut_copper').set(41, 1, 26, 'water_cauldron[level=2]').set(41, 1, 27, 'spruce_planks').set(41, 2, 27, 'flower_pot')
    k.fill(24, 1, 23, 31, 1, 23, 'air').fill(32, 1, 26, 35, 1, 27, 'spruce_planks').set(32, 2, 26, 'cake').set(34, 2, 27, 'white_carpet').set(35, 2, 26, 'flower_pot').set(33, 2, 27, 'cake[bites=2]')
    for x in (31, 33, 35):
        k.pendant(x, 5, 26, 'waxed_weathered_copper_trapdoor[half=bottom,facing=north,open=false]')
    k.pendant(20, 6, 26, LAMP).pendant(37, 7, 29, LAMP).pendant(29, 6, 24, LAMP).pendant(38, 6, 24, LAMP)
    k.flight(17, 1, 31, 'east', 12, 2, 'polished_andesite_stairs', 'smooth_stone')
    k.air(28, 13, 31, 32, 16, 32).air(30, 13, 29, 32, 15, 31).set(33, 15, 32, LAMP).fill(29, 12, 29, 33, 12, 32, 'smooth_stone')
    # The washing up of the last day.
    for x, z, n in ((24, 36, 5), (25, 36, 3), (25, 37, 4), (27, 35, 6), (28, 36, 2), (23, 38, 2)):
        for j in range(n):
            k.soft(x, 1 + j, z, 'calcite' if j % 2 else 'white_concrete')
    k.set(20, 1, 35, 'water_cauldron[level=3]').set(20, 1, 36, 'water_cauldron[level=1]').set(20, 1, 37, 'spruce_planks').set(20, 2, 37, 'flower_pot').pendant(24, 6, 36, LAMP).pendant(33, 5, 37, LAMP)
    k.each((17, 1, 34, 39, 9, 43), lambda x, y, z: k.pick((x // 3, y, z // 3), {'polished_calcite': 3, 'white_concrete': 2}) if k.get(x, y, z) in ('packed_mud', 'dirt') and any(k.empty(x + a, y + b, z + c) and slide(x + a, z + c) > y + b for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))) else None)
    # A cold store on the right with the door the cook smoked at. Lockers are on the left.
    k.loot(47, 1, 32, 'north').set(47, 1, 31, 'air').set(46, 1, 32, 'barrel[facing=up]').set(48, 1, 32, 'packed_ice').set(48, 2, 32, 'packed_ice').set(48, 1, 31, 'packed_ice')
    for i, (x, z) in enumerate(((44, 24), (46, 24), (44, 29), (46, 28))):
        k.fill(x, 7, z, x, 10, z, 'iron_chain[axis=y]').fill(x, 5, z, x, 6, z, 'red_nether_bricks' if i % 2 else 'mangrove_wood[axis=y]')
    k.air(49, 1, 26, 49, 2, 27).set(48, 4, 26, LAMP).set(48, 1, 28, 'spruce_stairs[facing=east]').set(48, 1, 29, 'flower_pot')
    k.lockers(8, 1, 32, 'north', 4).set(12, 1, 32, 'barrel[facing=up]').set(9, 1, 28, 'spruce_stairs[facing=north]').set(10, 1, 28, 'spruce_stairs[facing=north]').set(10, 6, 28, LAMP).fill(10, 7, 28, 10, 10, 28, 'iron_chain[axis=y]')


def canteen_layers(k):
    """The bakery in the lowest layer, a round stair cut in the sponge and the baker's room over it."""
    cx, cz = CAKE
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 8, cz + 9):
            d, a = math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx)) % 360
            if 4.3 < d <= 6.5 and 85 <= a <= 215:
                half = min(15, int((a - 85) / 130 * 16))
                y = 13 + half // 2
                for yy in range(13, y):
                    k.set(x, yy, z, SPONGE[yy % 5])
                k.set(x, y, z, 'smooth_sandstone_slab[type=%s]' % ('top' if half % 2 else 'bottom'))
                if a > 145:
                    k.air(x, y + 1, z, x, 20, z)
                    if half == 15:
                        k.set(x, 20, z, 'smooth_sandstone_slab[type=top]')
            elif 3.6 < d <= 4.3 and 150 < a < 200:
                k.set(x, 21, z, BARS)
    # The bakery: ovens, dough and the whisk.
    for x, z in ((36, 24), (37, 22), (37, 20), (37, 18), (36, 15)):
        k.set(x, 13, z, k.rng.choice(['smoker[facing=west]', 'furnace[facing=west]', 'blast_furnace[facing=west]'])).set(x, 14, z, 'waxed_weathered_cut_copper')
    k.drum(33, 13, 15, 20, 2.3, 'waxed_copper_block', 'end_stone').disc(33, 15, 20, 1.4, 'end_stone')
    k.fill(33, 17, 20, 33, 19, 20, 'polished_deepslate')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.set(33 + dx, 17, 20 + dz, BARS).set(33 + dx, 16, 20 + dz, BARS)
    k.plan(20, 13, 23, 'WW./W../.b./', {'W': ('white_wool', 'white_wool'), 'b': ('spruce_planks', 'cake')}).set(19, 13, 20, 'spruce_planks').set(19, 14, 20, 'cake').set(19, 13, 18, 'spruce_planks').set(19, 14, 18, 'candle[candles=3,lit=false]')
    k.set(34, 16, 26, LAMP).set(20, 17, 16, LAMP).set(35, 17, 16, 'waxed_copper_bulb[lit=false]')
    # The baker's room.
    k.bed(29, 21, 24, 'east', 'orange').set(31, 21, 24, 'barrel[facing=up]').set(31, 22, 24, 'lantern').set(26, 21, 23, 'spruce_stairs[facing=north,half=top]').set(26, 22, 23, 'cake[bites=5]').set(27, 21, 23, 'spruce_stairs[facing=east]').set(33, 21, 21, 'bookshelf').set(33, 22, 21, 'potted_cactus')
    k.rug(28, 20, 31, 22, 21, 'white', 'orange')
    k.loot(33, 21, 22, 'west')
    k.ladder(35, 18, 21, 27, 'west').air(35, 28, 18, 35, 30, 18)
    k.set(30, 25, 21, LAMP).set(30, 26, 21, 'iron_chain[axis=y]')
    # The place they started from.
    k.air(27, 28, 24, 29, 30, 27).set(28, 30, 23, LAMP).loot(28, 28, 24, 'south', 'best').set(27, 28, 24, 'spruce_stairs[facing=north]')


def canteen_grounds(k):
    for x in range(20, 36):
        for z in range(0, 8):
            if k.free(x, 0, z):
                k.set(x, 0, z, k.paved(x, z, 2))
    k.planter(12, 2, 18, 3, 1).planter(38, 2, 44, 3, 1)
    # Eleven trays, wherever they stopped. The run between them is polished to ice.
    for z in range(25, 46):
        for x in range(24, 34):
            top = slide(x, z)
            if abs(x - 28.5 - 1.3 * math.sin(z / 4.5)) < 1.2 and top > 1 and k.noise(x, z, 0.5, 21) < 0.62:
                k.set(x, top, z, 'packed_ice')
    for x, z in ((27, 31), (31, 36), (24, 38), (35, 40), (28, 42), (20, 43), (33, 45), (39, 45), (12, 44), (47, 43)):
        y = slide(x, z)
        if k.free(x, 0, z):
            k.set(x, 0, z, 'moss_block')
        k.set(x, y + 1, z, TRAY)
    # The hedge at the end of the hill has two holes in it. One of them flew into a tree.
    for x in range(16, 41):
        if x not in (26, 27, 33, 34):
            k.set(x, 0, 47, 'rooted_dirt')
            for y in range(1, 4):
                if y < 3 or k.rng.random() < 0.7:
                    k.set(x, y, 47, OLIVE)
    k.tree(48, 1, 40, 8, 'oak_log', 'oak_leaves[persistent=true]', 3)
    k.set(50, 5, 40, 'oak_log[axis=x]').set(49, 5, 40, 'oak_log[axis=x]').set(51, 5, 40, 'oak_log[axis=x]').set(51, 6, 40, TRAY)
    k.wild()
    k.vines(8, 0.1, on=('white_concrete', 'white_wool', 'orange_concrete', 'snow_block', 'dark_oak_planks'))
# the clinic

HEEL, CROWN = (34.5, 7.0, 30.0), (25.5, 31.0, 23.5)  # the middles of the two round ends of the pill
WARD = 20  # the floor under the orange half
DRIP = (30, 27)  # the tube that hangs from the great bottle
AGES = ('birch', 'birch', 'oak', 'oak', 'spruce', 'spruce', 'dark_oak', 'stone_brick', 'mossy_stone_brick', 'mossy_cobblestone')


def pill(x, y, z):
    """How far x, y, z lies from the axis of the pill, how far along it (0 at the heel, 1 at the crown) and where round it (0 to 1)."""
    d = [b - a for a, b in zip(HEEL, CROWN)]
    long = math.sqrt(sum(c * c for c in d))
    u = [c / long for c in d]
    q = (x - HEEL[0], y - HEEL[1], z - HEEL[2])
    t = sum(a * b for a, b in zip(q, u)) / long
    s = max(0.0, min(1.0, t))
    q = [q[i] - d[i] * s for i in range(3)]
    flat = math.hypot(u[0], u[2])
    e = (-u[2] / flat, 0.0, u[0] / flat)
    f = (u[1] * e[2] - u[2] * e[1], u[2] * e[0] - u[0] * e[2], u[0] * e[1] - u[1] * e[0])
    turn = math.atan2(sum(a * b for a, b in zip(q, f)), sum(a * b for a, b in zip(q, e))) / math.tau % 1.0
    return math.sqrt(sum(c * c for c in q)), t, turn


def swallowed(x, y, z):
    """Whether x, y, z is in the pill. The orange cap is a little wider than the white half it sits on."""
    d, t, _ = pill(x, y, z)
    return d <= (12.7 if t > 0.5 else 12.0)


def heart_of(y):
    """The middle of the pill at the height y."""
    s = max(0.0, min(1.0, (y - 7) / 24))
    return 34.5 - 9 * s, 30 - 6.5 * s


def clinic():
    k = Lot('clinic', 48, 'PURPOSE: the clinic. READS: a capsule as high as a house, half white and half orange glass, that fell slanting into the lawn. White tablets with a groove across them lie round it. PLACE: the first tablet is '
            'the reception. In the white half of the capsule the waiting room goes up the wall as one long stair with a chair on every step, round a drip that hangs from the very top. Under the orange glass is the ward. '
            'Its floor is torn. On the far side lies the last patient: a piece of the wall that breathes.')
    clinic_tablets(k)
    clinic_pill(k)
    clinic_ward(k)
    clinic_stair(k)
    clinic_drip(k)
    clinic_patient(k)
    clinic_reception(k)
    clinic_grounds(k)
    k.crumbs()
    k.ways_in((27, 1, 0))
    return k


def tablet(k, cx, cz, r, high, where=lambda x, z: True, floor='smooth_stone', solid=False):
    """A round white tablet with a groove across the top."""
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x - cx, z - cz)
            for y in range(0, high + 1):
                rim = r - {0: 0.8, 1: 0.3, high - 1: 0.4, high: 1.6}.get(y, 0.0)
                if d <= rim and where(x, z):
                    groove = abs(z - cz) < 0.6
                    if y == high and groove:
                        continue
                    if y == 0:
                        k.set(x, y, z, floor)
                    elif d > rim - 1.2 or y >= high - 1 or solid:
                        k.set(x, y, z, 'gray_concrete' if groove and y == high - 1 and d < r - 2 else k.pick(('tablet', cx, x // 4, z // 4, y // 4), SKIN))
    return k


def clinic_tablets(k):
    tablet(k, 27.5, 13, 10, 7)
    # Take half a tablet: the other half has been moved aside.
    tablet(k, 48, 12, 6, 5, lambda x, z: x > 48)
    tablet(k, 45, 13, 6, 5, lambda x, z: x < 45 and x > 38)
    tablet(k, 8, 20, 5, 4, solid=True)


def clinic_pill(k):
    near = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if abs(a) + abs(b) + abs(c) in (1, 2)]
    tear = [(31, 23, 15, 6.0), (22, 34, 13, 2.4), (35, 36, 28, 2.8)]
    for x in range(10, 50):
        for y in range(0, 47):
            for z in range(8, 46):
                if not swallowed(x, y, z):
                    continue
                d, t, turn = pill(x, y, z)
                if all(swallowed(x + a, y + b, z + c) for a, b, c in near) and y:
                    if not k.empty(x, y, z):
                        k.set(x, y, z, 'air')
                    continue
                spoke = (turn * 8) % 1
                rib = min(spoke, 1 - spoke) < 0.17
                if t > 1:
                    pole = math.degrees(math.acos(max(-1, min(1, (t - 1) * 26.4 / max(d, 0.1)))))
                    ring = pole < 22 or 52 < pole < 60
                else:
                    ring = 0.74 < t < 0.79 or t > 0.98 or t < 0.6
                if y == 0:
                    block = 'polished_calcite' if (x + z) % 2 else 'light_gray_concrete'
                elif 0.5 < t < 0.56:
                    block = 'waxed_weathered_cut_copper'
                elif t > 0.5:
                    if any(math.dist((x, y, z), c[:3]) < c[3] + 2.2 * k.noise(x + y, z + y, 0.7, 3) - 0.8 for c in tear):
                        continue
                    block = 'orange_concrete' if rib or ring else 'orange_stained_glass'
                elif min(abs(t - r) for r in (0.0, 0.2, 0.38)) < 0.045 and abs(spoke - 0.5) < 0.14 and y > 3:
                    block = PANES
                else:
                    block = 'light_gray_concrete' if abs(t - 0.1) < 0.022 or 0.46 < t < 0.5 else k.pick(('pill', int(turn * 8), int(t * 3 + 9)), {'white_concrete': 6, 'polished_calcite': 1})
                k.set(x, y, z, block)
    for x, y, z in [at for at, role in k.b.grid.items() if role != 'air' and at[1] > 14]:
        if k.get(x, y, z) in ('orange_concrete', 'orange_stained_glass') and all(k.empty(x + a, y + b, z + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
            k.set(x, y, z, 'air')
    # The lawn broke where it went in.
    for x in range(18, 53):
        for z in range(14, 48):
            d = math.hypot(x - 34.5, z - 30)
            if k.free(x, 0, z) and 9 < d < 13.5 + 2 * k.noise(x, z, 0.5, 4):
                k.set(x, 0, z, {'coarse_dirt': 4, 'rooted_dirt': 2, 'gravel': 1})
                if d < 11.8 and k.rng.random() < 0.75 and k.empty(x, 1, z):
                    k.set(x, 1, z, {'coarse_dirt': 3, 'rooted_dirt': 2, 'moss_block': 2})


def clinic_ward(k):
    """The floor under the orange glass. It has a round hole in the middle for the drip and two pieces have fallen out of it."""
    cx, cz = heart_of(WARD)
    for x in range(14, 46):
        for z in range(12, 44):
            if not swallowed(x, WARD, z) or not k.empty(x, WARD, z):
                continue
            a = math.degrees(math.atan2(z - cz, x - cx)) % 360
            rough = 5 * k.noise(x, z, 0.8, 12)
            if math.hypot(x - DRIP[0], z - DRIP[1]) < 2.4 or 238 + rough < a < 338 - rough or 74 + rough * 0.5 < a < 106 - rough * 0.5:
                continue
            k.set(x, WARD, z, 'polished_calcite' if (x + z) % 2 else 'light_blue_terracotta' if k.rng.random() < 0.05 else 'light_gray_concrete').set(x, WARD - 1, z, 'smooth_stone')


def clinic_stair(k):
    """The waiting room. The chairs get older the longer one has to wait."""
    n, high, rim, seats = 1400, {}, {}, []
    for i in range(n + 1):
        f = i / n
        h = 1 + (WARD * f)
        a = math.radians(-70 + 292 * f)
        cx, cz = heart_of(h)
        r = 5.0
        while swallowed(cx + (r + 1.2) * math.cos(a), h + 1.5, cz + (r + 1.2) * math.sin(a)):
            r += 0.1
        for w in range(0, 9):
            x, z = round(cx + (r - w * 0.5) * math.cos(a)), round(cz + (r - w * 0.5) * math.sin(a))
            if (x, z) not in high:
                high[x, z] = h
            rim[x, z] = min(rim.get((x, z), 9), w)
        if i % 58 == 20:
            seats.append((round(cx + (r - 0.3) * math.cos(a)), round(cz + (r - 0.3) * math.sin(a)), a, f))
    taken = {(x, z) for x, z, _, _ in seats}
    for (x, z), h in high.items():
        half = round(h * 2)
        inner = rim[x, z] > 6
        top = math.ceil(half / 2) if (x, z) in taken or inner else half // 2
        for y in range(top, min(WARD + 4, top + 5)):
            if swallowed(x, y, z) and not (inner and y == top and h < WARD - 1):
                here = k.get(x, y, z)
                if here in ('smooth_stone', 'polished_calcite', 'light_gray_concrete', 'light_blue_terracotta') and y in (WARD, WARD - 1):
                    if y >= top:
                        k.set(x, y, z, 'air')
        for y in range(max(1, top - 2), top):
            k.set(x, y, z, 'orange_concrete' if inner else 'smooth_quartz')
        if inner and h < WARD - 1:
            k.set(x, top, z, BARS)
        elif half % 2 and (x, z) not in taken and not inner:
            k.set(x, half // 2, z, 'smooth_quartz_slab[type=bottom]')
    for x, z, a, f in seats:
        top = math.ceil(round(high.get((x, z), 0) * 2) / 2)
        if not top or f > 0.97:
            continue
        look = min(DIRS, key=lambda w: DIRS[w][0] * math.cos(a) + DIRS[w][1] * math.sin(a))
        wood = AGES[min(9, int(f * 10))]
        if int(f * n) // 58 % 5 == 3:
            k.set(x, top, z, wood + ('_planks' if f < 0.7 else 's')).set(x, top + 1, z, 'lantern')
        else:
            k.set(x, top, z, '%s_stairs[facing=%s]' % (wood, BACK[look]))
    x, z, a, f = [s for s in seats if s[3] <= 0.97][-1]
    top = math.ceil(round(high[x, z] * 2) / 2)
    k.set(x, top, z, 'bone_block[axis=y]').set(x, top + 1, z, 'skeleton_skull[rotation=0]')
    # How long it takes from here.
    for a, out, text in ((0, 'west', '9'), (90, 'north', '6')):
        f = ((a + 70) % 360) / 292
        h = round(1 + WARD * f) + 3
        cx, cz = heart_of(h + 3)
        ox, oz = DIRS[BACK[out]]
        r = 5
        while all(swallowed(cx + ox * (r + 2), yy, cz + oz * (r + 2)) for yy in (h, h + 6)):
            r += 1
        x, z = round(cx + ox * r), round(cz + oz * r)
        dx, dz = abs(oz), abs(ox)
        for u in range(-2, 3):
            for y in range(h, h + 7):
                k.set(x + dx * u, y, z + dz * u, 'black_concrete')
        sx, sz = k.way(BACK[out], 0, -1)
        k.number(x + sx, h + 1, z + sz, out, text)


def clinic_drip(k):
    """The bottle under the crown and the tube that hangs from it. It is the only straight thing in the house. It still drips."""
    x, z = DRIP
    for y in range(29, 39):
        r = {29: 1.0, 30: 1.8, 38: 2.0}.get(y, 2.6)
        k.disc(x, y, z, r, 'light_blue_stained_glass')
        if 30 < y < 38:
            k.disc(x, y, z, 1.5, 'water' if y < 36 else 'glass')
    k.disc(x, 39, z, 1.3, 'waxed_weathered_cut_copper')
    y = 40
    while y < 47 and k.empty(x, y, z):
        k.set(x, y, z, 'iron_chain[axis=y]')
        y += 1
    k.set(x, 28, z, 'waxed_copper_block').fill(x, 8, z, x, 27, z, 'light_blue_stained_glass').set(x, 17, z, 'waxed_copper_block')
    k.disc(x, 7, z, 1.2, 'light_blue_stained_glass').disc(x, 6, z, 1.2, 'light_blue_stained_glass').set(x, 6, z, 'water').set(x, 5, z, 'dripstone_block').set(x, 4, z, 'pointed_dripstone[thickness=tip,vertical_direction=down]')
    k.disc(x, 1, z, 2.6, 'smooth_quartz').disc(x, 1, z, 1.5, 'water')
    # A railing round the hole it goes through.
    for a in range(x - 6, x + 7):
        for b in range(z - 6, z + 7):
            if 2.4 <= math.hypot(a - x, b - z) < 3.2 and k.get(a, WARD, b) and k.empty(a, WARD + 1, b):
                k.set(a, WARD + 1, b, BARS)


def clinic_patient(k):
    """The wall by the window breathes, so it was put to bed."""
    y = WARD + 1
    a, c = math.radians(30), heart_of(23)
    bx, by, bz = c[0] + 11.0 * math.cos(a), 23.0, c[1] + 11.0 * math.sin(a)
    for x in range(30, 44):
        for yy in range(y, y + 7):
            for z in range(24, 40):
                if swallowed(x, yy, z):
                    d = math.dist((x, yy, z), (bx, by, bz))
                    if d <= 3.5:
                        k.set(x, yy, z, 'orange_terracotta' if abs((x - bx) + (z - bz)) < 0.8 and yy in (24, 25) or yy == 24 and abs(z - bz) < 1.6 and d > 2.6 else 'white_concrete')
                    elif d <= 4.5 and yy <= 22 and k.empty(x, yy, z):
                        k.set(x, yy, z, 'light_blue_wool' if (x + z) % 4 else 'white_wool')
    for x in range(35, 37):
        for z in range(29, 34):
            k.soft(x, y, z, 'light_blue_wool' if x > 35 else 'stripped_birch_wood')
    # The machine that breathes for it.
    k.fill(36, y, 25, 37, y + 1, 26, 'waxed_weathered_copper').set(36, y + 1, 26, LAMP).set(36, y + 2, 26, 'lever[face=floor,facing=west]')
    for j in range(4):
        k.set(38, y + j, 26, 'black_wool' if j % 2 else 'gray_wool')
    k.beam((38, y + 4, 26), (39, y + 4, 29), 'black_wool')
    k.set(33, y, 27, 'lightning_rod[facing=up]').set(33, y + 1, 27, 'lightning_rod[facing=up]').set(33, y + 2, 27, 'light_blue_stained_glass').set(34, y + 2, 27, 'iron_chain[axis=x]')
    k.set(36, y, 35, 'spruce_stairs[facing=south]').set(37, y, 34, 'barrel[facing=up]').set(37, y + 1, 34, 'potted_orange_tulip')
    for x, z, high, colour in ((37, 35, 4, 'orange'), (34, 36, 5, 'white')):
        if k.get(x, WARD, z):
            k.fill(x, y, z, x, y + high - 1, z, 'iron_chain[axis=y]').set(x, y + high, z, colour + '_wool').set(x, y + high + 1, z, colour + '_wool')
    k.loot(37, y, 27, 'west', 'best').set(37, y + 1, 27, 'air')
    k.note(35, y, 34, 'Ward log', 'Monday. The wall by the window is breathing. We gave it a bed.', 'Tuesday. It coughed. Two windows and a piece of the floor are gone.', 'Wednesday. Everybody was sent home at three.\nThe wall is breathing normally.', facing='west')
    k.set(35, y + 1, 34, 'air')
    # A stretcher lies over the gap.
    k.fill(26, y, 34, 33, y, 34, 'white_wool').set(26, y, 34, 'stripped_birch_log[axis=x]').set(33, y, 34, 'stripped_birch_log[axis=x]')
    # The other beds.
    for x, z, way, colour in ((21, 32, 'west', 'white'), (23, 35, 'south', 'orange'), (26, 36, 'south', 'white')):
        k.bed(x, y, z, way, colour)
    k.fill(24, y, 36, 24, y + 2, 36, 'white_wool').fill(20, y, 34, 21, y + 2, 34, 'white_wool')
    k.set(22, y, 36, 'barrel[facing=up]').set(22, y + 1, 36, 'candle[candles=2,lit=true]').set(19, y, 31, 'barrel[facing=up]').set(19, y + 1, 31, 'flower_pot')
    # A lamp for looking into people.
    k.disc(22, 30, 24, 2.6, 'waxed_weathered_cut_copper').disc(22, 29, 24, 1.6, LAMP).beam((22, 31, 24), (12, 33, 21), 'polished_deepslate')


def clinic_reception(k):
    # The door and a roof for the ambulance with the name on it.
    k.air(26, 1, 3, 29, 4, 5)
    k.fill(25, 1, 3, 25, 5, 3, 'white_concrete').fill(30, 1, 3, 30, 5, 3, 'white_concrete').door(26, 1, 4, 'north', 'waxed_weathered_copper_door', opened=True).door(29, 1, 4, 'north', 'waxed_weathered_copper_door', opened=True)
    k.fill(15, 6, 1, 40, 6, 4, 'white_concrete').fill(14, 6, 0, 41, 6, 0, 'waxed_weathered_cut_copper').fill(14, 6, 0, 14, 6, 5, 'waxed_weathered_cut_copper').fill(41, 6, 0, 41, 6, 5, 'waxed_weathered_cut_copper')
    for x in (16, 39):
        k.stripes(x, 0, 1, x, 5, 1)
    k.letters(38, 7, 1, 'north', 'CLINIC')
    for x in (20, 28, 35):
        k.set(x, 6, 2, LAMP)
    # The way through to the pill.
    k.air(28, 1, 19, 30, 4, 23)
    for z in range(19, 24):
        for x in range(27, 32):
            for y in range(1, 6):
                if (x in (27, 31) or y == 5) and not swallowed(x, y, z):
                    k.soft(x, y, z, 'white_concrete')
            k.set(x, 0, z, 'polished_calcite')
    k.set(29, 5, 20, LAMP)
    # The desk, the scales, a wheelchair and the lamps they held bones against.
    k.fill(21, 1, 12, 21, 1, 16, 'white_concrete').fill(20, 1, 12, 21, 1, 12, 'white_concrete').set(21, 2, 13, 'white_carpet').set(21, 2, 15, 'bell[attachment=floor,facing=east]').set(20, 1, 14, 'spruce_stairs[facing=west]')
    k.note(22, 1, 17, 'Waiting', 'Please take a seat on the stair.', 'The number on the wall is how many hours it takes from there.', 'At the top you are next. We are closed at the moment.', facing='east')
    k.set(34, 1, 11, 'polished_diorite').set(34, 2, 11, 'light_weighted_pressure_plate').set(35, 1, 11, 'andesite_wall').set(35, 2, 11, 'andesite_wall').set(35, 3, 11, 'daylight_detector')
    for z in (13, 15):
        k.set(36, 2, z, 'sea_lantern').set(36, 3, z, 'white_stained_glass').set(36, 2, z, 'white_stained_glass').set(37, 2, z, LAMP).set(37, 3, z, LAMP)
    k.set(24, 1, 7, 'birch_stairs[facing=west]').set(23, 1, 7, 'birch_stairs[facing=west]').set(32, 1, 7, 'black_wool').set(32, 2, 7, 'air').set(31, 1, 18, 'decorated_pot').set(31, 2, 18, OLIVE)
    for x, z in ((23, 9), (32, 9), (28, 13), (22, 15), (33, 16)):
        k.set(x, 5, z, LAMP)
    # The chart for the eyes. Nobody got past the first line.
    k.fill(21, 1, 19, 26, 5, 19, 'white_concrete').letters(25, 1, 18, 'north', 'E', 'black_concrete')
    k.fill(33, 1, 14, 35, 1, 14, 'white_wool').fill(33, 2, 17, 33, 4, 17, 'white_wool').fill(34, 4, 17, 36, 4, 17, 'iron_chain[axis=x]')
    # Half a tablet is the dispensary, the other half has lost its roof.
    for z in range(9, 16):
        for y in (1, 2, 3):
            if k.empty(52, y, z):
                k.set(52, y, z, ('birch_planks', 'light_blue_stained_glass', 'orange_stained_glass', 'brewing_stand', 'bookshelf', 'lime_stained_glass', 'white_concrete')[(y * 3 + z) % 7])
    k.fill(50, 1, 10, 50, 1, 14, 'birch_planks').set(50, 2, 11, 'brewing_stand').set(50, 2, 13, 'flower_pot').loot(50, 1, 8, 'south').set(51, 3, 12, LAMP)
    # Clean sheets and chairs with wheels that nobody needed any more.
    for z in range(9, 17):
        for y in (1, 2, 3):
            if k.empty(40, y, z):
                k.set(40, y, z, 'birch_planks' if y == 2 else ('white_wool', 'white_wool', 'light_blue_wool', 'barrel[facing=east]')[(z + y) % 4])
    for x, z, way in ((43, 9, 'south'), (42, 11, 'east'), (43, 15, 'north')):
        k.set(x, 1, z, 'dark_oak_stairs[facing=%s]' % BACK[way])
        k.set(x + DIRS[BACK[way]][0], 1, z + DIRS[BACK[way]][1], 'black_wool')
    k.set(42, 4, 13, LAMP).loot(41, 1, 13, 'east')
    # A round seat in the middle of the reception, with a plant for company.
    k.fill(32, 1, 9, 33, 1, 10, 'white_concrete').fill(32, 2, 9, 33, 2, 10, 'flowering_azalea_leaves[persistent=true]').set(32, 3, 10, OLIVE)
    for x, z, way in ((32, 8, 'north'), (33, 8, 'north'), (32, 11, 'south'), (33, 11, 'south'), (31, 9, 'west'), (31, 10, 'west')):
        k.set(x, 1, z, 'smooth_quartz_stairs[facing=%s]' % BACK[way])
    k.each((22, 0, 6, 34, 0, 18), lambda x, y, z: 'orange_concrete' if 4.6 < math.hypot(x - 27.5, z - 12) < 5.4 else None)


def clinic_grounds(k):
    k.van(44, 1, 3, 'east', 'white_concrete', 'orange_concrete')
    for x in range(18, 38):
        for z in range(0, 6):
            if k.free(x, 0, z):
                k.set(x, 0, z, k.paved(x, z, 1))
    for x in range(38, 54):
        for z in range(1, 6):
            if k.free(x, 0, z):
                k.set(x, 0, z, {'gray_concrete': 4, 'polished_andesite': 1})
    # Beds of herbs and the crutches of all who walked home.
    for i, x in enumerate((4, 8, 12)):
        k.planter(x, 30, x + 2, 40, 1, things=({'allium': 4, 'fern': 1}, {'cornflower': 3, 'short_grass': 2}, {'azure_bluet': 3, 'lily_of_the_valley': 2})[i], bare=0.15)
    for x, z in ((17, 27), (18, 26), (17, 25), (19, 27), (16, 26)):
        k.soft(x, 0, z, 'coarse_dirt')
        k.fill(x, 1, z, x, 2, z, 'birch_fence').set(x, 3, z, 'white_wool' if (x + z) % 2 else 'black_wool')
    for x in range(56):
        for z in range(48):
            if k.free(x, 0, z) and any(not k.empty(x, y, z) for y in (1, 2, 3)):
                k.set(x, 0, z, 'smooth_stone')
    k.wild()
    k.vines(9, 0.1, on=('white_concrete', 'waxed_weathered_cut_copper', 'orange_concrete', 'polished_calcite', 'light_gray_concrete'))
# the yard

RAMP = (37, 35)  # the middle of the winding road
DECK = 30  # the course its upper end lies in
LOAD = (16, 8)  # the middle of the ring segment on the carrier: z and y


def yard():
    k = Lot('yard', 46, 'PURPOSE: the yard. READS: a road that winds up round a tower, runs out over the yard on a gantry and stops in the air. PLACE: a carrier with one piece of a great ring on it stands under the gantry, half lifted. '
            'There are pumps under a wing, a wash that still drips and three carts in three bays. The board in the office has four hooks. The fourth bay is painted on the very end of the new road, behind a hole one beam wide.')
    yard_ground(k)
    yard_ramp(k)
    yard_tower(k)
    yard_deck(k)
    yard_gantry(k)
    yard_load(k)
    yard_bays(k)
    yard_wash(k)
    yard_pumps(k)
    yard_path(k)
    yard_front(k)
    k.crumbs()
    k.ways_in((27, 1, 0))
    return k


def yard_ground(k):
    """Asphalt from the gate to the foot of the ramp, with a yellow lane that shows the way."""
    for x in range(3, 53):
        for z in range(0, 31):
            near = 15 <= x <= 41 or z in range(4, 22)
            if not near or k.noise(x, z, 0.25, 40) > 0.83:
                continue
            block = {'gray_concrete': 9, 'polished_andesite': 1, 'cobbled_deepslate': 1}
            if z < 25 and x == 20 and z % 5 < 3:
                block = 'yellow_concrete'
            elif x < 37 and z == 26 and x > 19 and x % 5 < 3:
                block = 'yellow_concrete'
            k.set(x, 0, z, block)


def yard_path(k):
    """From the asphalt to the door of the office."""
    for x in range(22, 32):
        for z in range(29, 36):
            if z - 29 <= (x - 20) * 0.7 and z - 29 >= (x - 28) * 1.6 and k.free(x, 0, z) and k.rng.random() < 0.9:
                k.set(x, 0, z, {'smooth_stone': 3, 'andesite': 1, 'gravel': 1})


def rises(x, z):
    """How high the road of the ramp lies at x, z, once for every turn that passes there."""
    a = (math.degrees(math.atan2(z - RAMP[1], x - RAMP[0])) - 270) % 360
    return [1 + DECK * (a + 360 * n) / 630 for n in (0, 1) if a + 360 * n <= 630]


def yard_ramp(k):
    cx, cz = RAMP
    for x in range(cx - 12, cx + 12):
        for z in range(cz - 12, cz + 13):
            r = math.hypot(x - cx, z - cz)
            if not 5.6 < r <= 11.3:
                continue
            for h in rises(x, z):
                half = round(h * 2)
                top = math.ceil(half / 2)
                low = 0 if top < 5 else top - 2
                if r > 10.4:
                    # The side of the road, white with an orange line that winds up.
                    for y in range(low, top + 1):
                        k.set(x, y, z, 'orange_concrete' if y == top - 1 else 'light_gray_concrete' if y < top - 1 else 'white_concrete')
                    continue
                lane = 8.0 < r <= 8.9 and int(h * 2.4) % 2
                paint = 'yellow_concrete' if lane else 'gray_concrete'
                for y in range(low, half // 2):
                    k.set(x, y, z, paint if y == half // 2 - 1 and not half % 2 else 'light_gray_concrete')
                if half % 2:
                    k.set(x, half // 2, z, paint + '_slab[type=bottom]')
    # What grows on a road nobody uses.
    for x in range(cx - 10, cx + 11):
        for z in range(cz - 10, cz + 11):
            r = math.hypot(x - cx, z - cz)
            if 5.9 < r < 10.2 and k.noise(x, z, 0.5, 17) > 0.7:
                for h in rises(x, z):
                    y = round(h * 2) // 2
                    if round(h * 2) % 2 == 0 and k.empty(x, y, z) and k.get(x, y - 1, z) == 'gray_concrete':
                        k.set(x, y - 1, z, 'moss_block')
                        if k.rng.random() < 0.5:
                            k.set(x, y, z, k.rng.choice(['short_grass', 'fern', 'moss_carpet']))


def yard_tower(k):
    """The tower inside the ramp: the office below, the winch in the middle and the glass room of the yard master on top."""
    cx, cz = RAMP
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            r, a = math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx)) % 360
            if r > 7.3:
                continue
            for y in range(0, 35):
                wall = 4.5 < r <= 5.7
                if y in (0, 9, 26) and r <= 5.7:
                    k.set(x, y, z, 'smooth_stone' if (x + z) % 2 else 'polished_andesite')
                elif y == 33 and r <= 7.3:
                    k.set(x, y, z, 'waxed_weathered_cut_copper')
                elif y == 34 and r <= 6.2:
                    k.set(x, y, z, 'waxed_weathered_cut_copper' if r > 5 else 'smooth_stone')
                elif wall and 0 < y < 33:
                    post = (a + 11) % 45 < 11
                    if 27 < y < 32:
                        k.set(x, y, z, 'white_concrete' if post else PANES)
                    elif 11 < y < 24 and not post and (y - 12) % 6 in (1, 2, 3) and 11 < (a % 45) < 34:
                        k.set(x, y, z, PANES)
                    else:
                        k.set(x, y, z, 'light_gray_concrete' if y % 9 == 8 else k.pick(('tower', int(a // 45), y // 5), SKIN))
    # Doors: to the yard below and to the road on both turns.
    k.air(31, 1, 34, 33, 3, 35).door(32, 1, 34, 'west', 'waxed_weathered_copper_door', opened=True)
    for y in (10, 27):
        k.air(36, y, 39, 37, y + 2, 41)
        k.set(35, y + 3, 41, LAMP)
    # The office with the board for the keys. The fourth hook is empty.
    k.fill(39, 2, 32, 40, 4, 32, 'spruce_planks').fill(41, 2, 33, 41, 4, 36, 'spruce_planks')
    for i, z in enumerate((33, 34, 35, 36)):
        k.set(40, 3, z, 'tripwire_hook[facing=west]')
        if i < 3:
            k.set(40, 2, z, 'waxed_weathered_copper_chain[axis=y]')
        k.set(41, 2, z, 'birch_planks' if i == 3 else 'spruce_planks')
    k.plan(35, 1, 36, 'dDd/.n./', k.seats('spruce')).set(35, 2, 36, 'lantern').set(39, 1, 38, 'barrel[facing=up]').set(38, 1, 38, 'barrel[facing=up]').set(38, 2, 38, 'flower_pot').set(35, 1, 31, 'spruce_stairs[facing=north]').set(36, 1, 31, 'spruce_stairs[facing=north]').set(38, 1, 31, 'decorated_pot').set(38, 2, 31, OLIVE)
    k.note(39, 1, 34, 'Keys', 'Cart 1: in bay 1.\nCart 2: in bay 2.\nCart 3: in bay 3.', 'Cart 4: gone to see where the new road goes.', 'The new road is not finished.', facing='west')
    k.set(37, 8, 35, LAMP).pendant(37, 6, 33, LAMP)
    # The winch of the gantry.
    k.wheel(37, 15, 34, 3.2, 'z', 'yellow_concrete', 'waxed_weathered_cut_copper', 'polished_deepslate', thick=2)
    k.fill(37, 15, 32, 37, 15, 37, 'polished_basalt[axis=z]').fill(37, 10, 32, 37, 14, 32, 'polished_deepslate').fill(37, 10, 37, 37, 14, 37, 'polished_deepslate')
    k.fill(34, 15, 34, 34, 25, 34, 'iron_chain[axis=y]').set(40, 10, 36, 'waxed_copper_block').set(40, 11, 36, 'lever[face=floor,facing=north]').set(34, 10, 37, 'barrel[facing=up]').set(33, 10, 35, 'crafting_table').set(33, 10, 36, 'spruce_planks').set(33, 11, 36, 'lantern')
    k.pendant(39, 21, 36, LAMP)
    # The glass room.
    k.plan(34, 27, 31, '.dDLd./..n.../', k.seats('spruce')).set(40, 27, 36, 'bookshelf').set(40, 28, 36, 'potted_fern').loot(40, 27, 37, 'west').set(33, 27, 37, 'spruce_stairs[facing=west]').set(33, 27, 36, 'orange_carpet').set(34, 27, 37, 'flower_pot')
    k.set(37, 32, 35, LAMP)
    # A light for whatever flies and for the wind.
    k.fill(37, 35, 35, 37, 42, 35, 'waxed_weathered_copper').fill(36, 38, 35, 38, 38, 35, 'waxed_weathered_copper').set(37, 43, 35, 'shroomlight').set(37, 44, 35, 'waxed_weathered_lightning_rod[facing=up]').set(35, 38, 35, 'orange_wool').set(34, 38, 35, 'white_wool').set(33, 37, 35, 'orange_wool').set(34, 37, 35, 'white_wool')


def yard_deck(k):
    """The new road on top of the gantry. Between z 9 and 14 it has fallen down and one beam is left."""
    for z in range(2, 36):
        gone = 9 <= z <= 14
        for x in range(25, 32):
            if z == 35 and x > 25:
                continue
            side = x in (25, 31)
            if gone:
                ragged = z in (9, 14) and (x * 7 + z) % 3 == 0 and x > 27
                if not ragged:
                    continue
            if side:
                k.set(x, DECK - 1, z, 'light_gray_concrete').set(x, DECK, z, 'orange_concrete').set(x, DECK + 1, z, 'white_concrete')
            else:
                k.set(x, DECK, z, 'yellow_concrete' if x == 28 and z % 5 < 3 and z > 16 else 'gray_concrete').set(x, DECK - 1, z, 'light_gray_concrete')
        # The two trusses under it.
        for x in (26, 30):
            if z > 33 or gone and x == 30 and 9 < z < 14:
                continue
            k.set(x, DECK - 2, z, 'waxed_weathered_cut_copper')
            if not (gone and x == 26 and z in (11, 12)):
                k.set(x, DECK - 6, z, 'waxed_weathered_cut_copper')
            step = (z - 2) % 8
            tall = step if step < 5 else 8 - step
            if not gone:
                k.set(x, DECK - 6 + tall, z, 'waxed_weathered_cut_copper')
                if step % 4 == 0:
                    k.fill(x, DECK - 5, z, x, DECK - 3, z, 'waxed_weathered_copper')
    # The beam that is left. It has sagged a little in the middle.
    for z in range(8, 16):
        y = DECK - 1 if z in (11, 12) else DECK
        k.set(26, y, z, 'waxed_weathered_cut_copper').set(26, y - 1, z, 'waxed_weathered_cut_copper')
    # A barrier that was no use and the marks of the wheels from there to the end.
    for x in (25, 26, 30, 31):
        k.set(x, DECK + 1, 18, 'white_concrete').set(x, DECK + 2, 18, 'orange_concrete' if x % 2 else 'white_concrete')
    k.set(29, DECK + 1, 17, 'orange_concrete').set(28, DECK + 1, 15, 'white_wool')
    for x in (27, 29):
        for z in list(range(2, 8)) + list(range(15, 24)):
            if k.get(x, DECK, z) in ('gray_concrete', 'yellow_concrete'):
                k.set(x, DECK, z, 'black_concrete')
    for x in range(25, 32):
        if x in (25, 26, 30, 31):
            k.set(x, DECK, 2, 'orange_concrete').set(x, DECK + 1, 2, 'white_concrete')
    # Bay 4.
    for row, bits in enumerate(('101', '101', '111', '001', '001')):
        for col, bit in enumerate(bits):
            if bit == '1':
                k.set(27 + col, DECK, 3 + row, 'yellow_concrete')
    k.loot(30, DECK + 1, 4, 'west', 'best').set(30, DECK + 1, 5, 'orange_concrete').set(26, DECK + 1, 3, 'black_wool').set(30, DECK + 1, 3, 'lantern')
    for z in (6, 20, 30):
        k.fill(31, DECK + 2, z, 31, DECK + 6, z, 'waxed_weathered_copper').set(30, DECK + 6, z, 'waxed_weathered_copper').set(29, DECK + 6, z, 'waxed_weathered_cut_copper').set(29, DECK + 5, z, LAMP if z != 20 else 'waxed_copper_bulb[lit=false]')


def yard_gantry(k):
    """Two pairs of yellow legs."""
    for z, feet in ((5, (13, 43)), (22, (14, 42))):
        for side, foot in enumerate(feet):
            top = 25 if side == 0 else 31
            k.limb([(top, DECK - 3, z, 1.5), (foot, 1, z, 1.5)], lambda x, y, z: ('yellow_concrete' if (x + y + z) % 6 < 3 else 'black_concrete') if y < 7 else 'yellow_concrete', soft=True)
            k.fill(foot - 2, 0, z - 2, foot + 2, 1, z + 2, 'polished_deepslate')
        k.fill(24, DECK - 4, z - 1, 32, DECK - 3, z + 1, 'yellow_concrete')
    # The name between the front legs.
    k.fill(18, 11, 3, 38, 11, 4, 'waxed_weathered_cut_copper').fill(18, 12, 4, 38, 18, 4, 'black_concrete').fill(18, 19, 3, 38, 19, 4, 'waxed_weathered_cut_copper').letters(37, 13, 3, 'north', 'YARD')
    for x in (20, 28, 36):
        k.set(x, 10, 4, LAMP)


def yard_load(k):
    """The carrier and the piece of the ring that never left. It hangs by one chain and leans on the bed by one end."""
    cz, cy = LOAD
    for z in range(9, 26):
        for x in range(25, 31):
            k.set(x, 3, z, 'yellow_concrete' if x in (25, 30) and z % 4 else 'gray_concrete').set(x, 2, z, 'polished_deepslate' if 25 < x < 30 else 'air')
        if (z - 9) % 3 != 2:
            for x in (24, 25, 30, 31):
                k.set(x, 1, z, 'black_concrete').set(x, 2, z, 'black_concrete' if (z - 9) % 3 == 0 else 'polished_blackstone')
        k.set(27, 1, z, 'polished_deepslate').set(28, 1, z, 'polished_deepslate')
    # The cab. Its door is open.
    k.fill(25, 2, 7, 30, 5, 9, 'white_concrete').fill(25, 1, 7, 30, 1, 9, 'black_concrete').fill(26, 3, 8, 29, 4, 9, 'air').fill(26, 4, 7, 29, 4, 7, 'black_stained_glass').set(25, 4, 8, 'black_stained_glass').set(30, 4, 8, 'black_stained_glass').fill(25, 2, 7, 30, 2, 7, 'orange_concrete')
    k.air(25, 3, 9, 25, 4, 9).set(26, 3, 9, 'spruce_stairs[facing=south]').set(29, 3, 9, 'spruce_stairs[facing=south]').set(27, 3, 8, 'lever[face=floor,facing=north]').set(28, 3, 9, 'barrel[facing=up]').set(24, 1, 9, 'black_concrete').set(24, 2, 9, 'polished_blackstone_slab[type=bottom]')
    k.set(26, 2, 6, LAMP).set(29, 2, 6, LAMP)
    # The piece of the ring.
    for z in range(4, 32):
        for y in range(4, 21):
            d, a = math.hypot(z - cz, y - cy), math.degrees(math.atan2(y - cy, z - cz))
            if not 7.6 < d <= 11.5 or not -24 < a < 122:
                continue
            for x in range(26, 30):
                edge, end = x in (26, 29), a < -19 or a > 117
                if d > 10.5:
                    block = 'waxed_weathered_cut_copper' if int(a) % 24 < 5 else k.pick(('ring', int(a) // 24), {'white_concrete': 4, 'polished_calcite': 1})
                elif d <= 8.6:
                    block = 'waxed_weathered_copper' if edge else 'shroomlight' if int(a) % 24 in range(9, 14) else 'waxed_weathered_copper_grate'
                elif end:
                    block = k.pick((x, y, z), {'orange_concrete': 1, 'black_concrete': 2, 'waxed_copper_block': 1})
                else:
                    block = ('orange_concrete' if int(a) % 24 < 5 else 'light_gray_concrete') if edge else 'polished_tuff'
                k.set(x, y, z, block)
    # The trolley, one chain that holds and one that did not.
    k.fill(26, 22, 11, 30, 23, 18, 'yellow_concrete').fill(27, 21, 12, 29, 21, 17, 'polished_deepslate').wheel(28, 21, 14, 1.4, 'x', 'waxed_copper_block', 'waxed_copper_block')
    for z in (11, 14, 18):
        k.fill(26, 23, z, 26, 23, z, 'black_concrete').fill(30, 23, z, 30, 23, z, 'black_concrete')
    k.set(28, 20, 14, 'iron_chain[axis=y]').set(27, 20, 14, 'iron_chain[axis=y]').set(28, 19, 14, 'yellow_concrete').set(27, 19, 14, 'yellow_concrete')
    k.fill(29, 16, 18, 29, 21, 18, 'iron_chain[axis=y]').set(28, 17, 22, 'yellow_concrete')
    for x, y, z in ((33, 1, 19), (34, 1, 19), (35, 1, 19)):
        k.set(x, y, z, 'iron_chain[axis=x]')


def site_cart(k, x, y, z, turn, band):
    """One of the carts of the yard, three by three: turn is how often it is turned to the right from looking north."""
    cells = {(1, 0, 0): 'light_gray_stained_glass', (1, 0, 1): 'white_concrete', (1, 0, 2): 'white_concrete', (0, 1, 2): 'smooth_quartz_stairs[facing=south]', (1, 1, 2): 'smooth_quartz_stairs[facing=south]', (2, 1, 2): 'smooth_quartz_stairs[facing=south]',
             (0, 1, 1): 'lever[face=floor,facing=north]', (1, 1, 0): band + '_carpet'}
    for a in (0, 2):
        for b in (0, 2):
            cells[a, 0, b] = 'black_concrete'
            cells[a, 2, b] = 'waxed_weathered_lightning_rod[facing=up]'
        cells[a, 0, 1] = band + '_concrete'
        cells[a, 1, 0] = 'waxed_weathered_lightning_rod[facing=up]'
    for a in range(3):
        for b in range(3):
            cells[a, 3, b] = 'smooth_quartz_slab[type=bottom]'
    stamp(k, cells, x, y, z, turn)
    return k


def yard_bays(k):
    """Three bays, three carts and three numbers."""
    for z in range(24, 45):
        for x in range(1, 14):
            k.set(x, 0, z, 'white_concrete' if (z - 24) % 7 == 6 and x > 3 else {'light_gray_concrete': 4, 'smooth_stone': 1})
        for y in range(1, 6):
            k.set(1, y, z, 'light_gray_concrete' if (z - 24) % 7 == 6 or z == 24 else k.pick(('bay', z // 7, y // 3), SKIN))
        for x in range(0, 15):
            y = 6 + (x + 1) // 4
            k.set(x, y, z, 'waxed_weathered_cut_copper' if x in (0, 14) or (z - 24) % 7 == 6 else 'waxed_weathered_cut_copper_slab[type=bottom]' if (x + 1) % 4 < 2 else 'waxed_weathered_cut_copper')
    for x in range(1, 14):
        for y in range(1, 6 + (x + 1) // 4):
            for z in (24, 44):
                k.set(x, y, z, 'polished_tuff' if y == 1 else k.pick(('end', x // 5, y // 4, z), SKIN) if x < 9 or y > 5 else 'air')
    for i in range(3):
        z = 24 + 7 * i
        for row, bits in enumerate((('010', '110', '010', '010', '111'), ('111', '001', '111', '100', '111'), ('111', '001', '011', '001', '111'))[i]):
            for col, bit in enumerate(bits):
                if bit == '1':
                    k.set(2, 5 - row, z + 4 - col, 'orange_concrete')
        if i < 2:
            k.fill(13, 1, z + 6, 13, 8, z + 6, 'yellow_concrete')
        k.set(8, 7, z + 3, LAMP if i != 1 else 'waxed_copper_bulb[lit=false]')
    for z in (24, 30, 37, 44):
        k.fill(0, 0, z, 0, 5, z, 'polished_tuff')
    site_cart(k, 5, 1, 26, 1, 'orange')
    site_cart(k, 6, 1, 33, 1, 'lime')
    site_cart(k, 5, 1, 40, 1, 'light_blue')
    # The second one has been in its bay for so long that something moved in. The third one is up on blocks.
    k.set(6, 2, 34, 'moss_block').set(7, 2, 34, OLIVE).set(7, 2, 33, OLIVE).set(6, 2, 35, 'moss_carpet').set(6, 1, 34, 'moss_block')
    for x, z in ((5, 40), (7, 42)):
        k.set(x, 1, z, 'spruce_planks')
    k.set(9, 1, 42, 'black_concrete').set(9, 1, 41, 'black_concrete').set(10, 1, 39, 'barrel[facing=up]').set(3, 1, 43, 'crafting_table').set(4, 1, 43, 'grindstone[face=floor,facing=north]').loot(2, 1, 36, 'east').set(2, 1, 29, 'barrel[facing=east]').set(2, 2, 29, 'flower_pot')


def yard_wash(k):
    """The wash. Whoever turned it off did not turn it off."""
    for z in range(6, 20):
        for x in (4, 13):
            for y in range(1, 8):
                k.set(x, y, z, 'white_concrete' if z in (6, 7, 18, 19) or y == 7 else 'light_blue_concrete' if (y + z // 2) % 4 == 0 else 'light_blue_stained_glass' if y > 2 else 'white_concrete')
        for x in range(4, 14):
            k.set(x, 0, z, 'waxed_weathered_copper_grate' if 7 <= x <= 10 and z % 4 == 1 else 'polished_andesite')
        if z in (6, 7, 11, 12, 13, 18, 19):
            k.fill(4, 8, z, 13, 8, z, 'orange_concrete' if z in (6, 19) else 'white_concrete')
    # Water stands on the middle beam, so it drips.
    k.fill(5, 9, 11, 12, 9, 11, 'white_concrete').fill(5, 9, 13, 12, 9, 13, 'white_concrete').set(4, 9, 12, 'white_concrete').set(13, 9, 12, 'white_concrete').fill(5, 9, 12, 12, 9, 12, 'water')
    for x in (6, 9, 11):
        k.set(x, 7, 12, 'pointed_dripstone[thickness=tip,vertical_direction=down]').set(x, 8, 12, 'dripstone_block')
    for z, colour in ((9, 'blue'), (16, 'orange')):
        for x in (6, 11):
            for y in range(1, 8):
                k.disc(x, y, z, 1.2, colour + '_wool' if y % 2 else 'white_wool')
            k.set(x, 8, z, 'polished_deepslate')
            k.set(8 if x == 6 else 9, 8, z, 'polished_deepslate').set(7 if x == 6 else 10, 8, z, 'polished_deepslate')
        k.set(5, 8, z, 'polished_deepslate').set(12, 8, z, 'polished_deepslate').set(4, 8, z, 'white_concrete').set(13, 8, z, 'white_concrete')
    for x in range(5, 13):
        for z in range(9, 17):
            if k.empty(x, 1, z) and k.noise(x, z, 0.6, 5) > 0.5:
                if k.get(x, 0, z) != 'waxed_weathered_copper_grate':
                    k.set(x, 0, z, 'moss_block' if (x + z) % 3 else 'water')
                if k.get(x, 0, z) == 'moss_block':
                    k.soft(x, 1, z, k.rng.choice(['fern', 'moss_carpet', 'air', 'short_grass']))


def yard_pumps(k):
    """The pumps, under a wing that stands on one leg."""
    for x in range(41, 55):
        for z in range(8, 20):
            y = 6 + round(abs(x - 48) * 0.42)
            edge = x in (41, 54) or z in (8, 19)
            for yy in {y, 6 + round(abs(min(54, x + 1) - 48) * 0.42), 6 + round(abs(max(41, x - 1) - 48) * 0.42)}:
                if yy <= y:
                    k.set(x, yy, z, 'orange_concrete' if edge else 'white_concrete')
            if (x - 48) % 5 == 0 and not edge:
                k.set(x, y - 1, z, 'waxed_weathered_cut_copper')
    k.fill(48, 1, 13, 48, 5, 14, 'white_concrete').fill(47, 0, 10, 49, 0, 17, 'smooth_stone').fill(47, 1, 12, 49, 1, 15, 'yellow_concrete').fill(48, 1, 13, 48, 1, 14, 'white_concrete')
    for z in (11, 16):
        k.fill(48, 1, z, 48, 3, z, 'orange_concrete').set(48, 2, z, 'black_concrete').set(47, 2, z, 'lever[face=wall,facing=west]').set(49, 2, z, 'lever[face=wall,facing=east]')
    k.set(48, 5, 11, LAMP).set(48, 5, 16, LAMP)
    k.beam((46, 1, 16), (44, 1, 17), 'black_concrete')
    for x, z, n in ((52, 17, 2), (51, 18, 1), (52, 10, 1), (52, 18, 2)):
        for j in range(n):
            k.set(x, 1 + j, z, 'waxed_copper_block' if j else 'barrel[facing=up]')


def yard_front(k):
    # A fence with a gate for lorries. One half of the boom is up and the other half is in the grass.
    k.fence([(2, 2), (16, 2)], 1, gaps=0.2).fence([(39, 2), (53, 2)], 1, gaps=0.2)
    for x in (17, 38):
        k.fill(x, 0, 2, x, 4, 2, 'white_concrete').set(x, 5, 2, LAMP if x == 17 else 'waxed_copper_bulb[lit=false]')
    k.beam((18, 3, 2), (22, 10, 2), ['orange_concrete', 'white_concrete'], 2)
    k.fill(41, 0, 0, 46, 0, 0, 'coarse_dirt')
    for i in range(6):
        k.soft(41 + i, 1, 0, 'orange_concrete' if i // 2 % 2 else 'white_concrete')
    for x, z in ((34, 24), (35, 30), (33, 24)):
        k.soft(x, 1, z, 'orange_concrete')
    k.tree(18, 1, 41, 9, 'birch_log', 'birch_leaves', 3).tree(23, 1, 45, 6, 'oak_log', 'oak_leaves', 2)
    for x, z in ((2, 2), (23, 45), (18, 41)):
        k.soft(x, 0, z, 'rooted_dirt')
    k.wild()
    k.green(0.16, 0.5, on=('gray_concrete', 'polished_andesite', 'light_gray_concrete', 'cobbled_deepslate'))
    k.vines(12, 0.12, on=('white_concrete', 'light_gray_concrete', 'waxed_weathered_cut_copper'))
# writing them out

PLACES = {'lab_city_' + make.__name__: make for make in (office, dormitory, workshop, generator, greenhouse, store, control, canteen, clinic, yard)}


def finished(name):
    """The table of one lot. The city's ground is bare when a piece is put on it, so nothing has to be cleared but the ground course."""
    k = PLACES[name]().rooted()
    k.b.grid = {at: role for at, role in k.b.grid.items() if role != 'air' or at[1] <= 0}
    return k.spec()


def draw(c=None):
    """Writes the named lots to structures/ or all of them."""
    for name in c or PLACES:
        name = name if name.startswith('lab_city_') else 'lab_city_' + name
        spec = finished(name)
        for line in check(spec):
            if 'cannot be walked to' not in line:
                print('  %s: %s' % (name, line))
        with open(os.path.join(ROOT, 'structures', name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(spec, f, separators=(',', ':'), ensure_ascii=False)
            f.write('\n')
        print(name, spec['size'], len(spec['ops']), 'ops')


if __name__ == '__main__':
    draw(sys.argv[1:])
