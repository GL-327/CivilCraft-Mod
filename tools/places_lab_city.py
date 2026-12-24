"""The spine of a lab city: its ring hall, gatehouse and square, what stands in the street, the towers and the crater.

    python tools/places_lab_city.py                   writes all of them to structures/
    python tools/places_lab_city.py ringhall gate     only these

MFLUX built a campus wherever it bent rings and built it to impress visitors. All of it was left in one afternoon. White plates with open
joints, pale concrete, copper that has turned, a little orange. The ten buildings on the lots are drawn in places_lab_city_lots.py and
borrow what stands in the first part of this file.
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import walk  # noqa: E402
from craft import BACK, DIRS, check, whole  # noqa: E402
from places_world import DIM, FOOT, GREY, LAMP, ROOT  # noqa: E402
from places_world_labs import LEAVES, OX, PIECES, WE, Lab  # noqa: E402

# what the whole campus is made of

# White plates, each one its own shade.
SKIN = {'white_concrete': 7, 'polished_calcite': 2, 'light_gray_concrete': 1}
# The pale concrete under them.
CAST = {'light_gray_concrete': 5, 'smooth_stone': 2, 'andesite': 1}
# What the halls are lined with inside.
LINING = {'polished_tuff': 4, 'tuff_bricks': 2, 'smooth_stone': 1}
# Copper that has been out for years. It is waxed so that the game leaves it as it is.
PATINA = {'waxed_weathered_cut_copper': 12, 'waxed_oxidized_cut_copper': 1, 'waxed_weathered_copper': 1}
BARS = 'waxed_weathered_copper_bars'
GRATE = 'waxed_weathered_copper_grate'
DARK = 'polished_deepslate'
# Glass that has not been washed since.
PANES = {'gray_stained_glass': 9, 'light_gray_stained_glass': 2, 'glass': 1}
# What has come up between the stones.
GREEN = {'moss_block': 4, 'grass_block': 2, 'rooted_dirt': 1}
OLIVE = 'azalea_leaves[persistent=true]'

FONT = {'A': ('0110', '1001', '1111', '1001', '1001'), 'B': ('1110', '1001', '1110', '1001', '1110'), 'C': ('0111', '1000', '1000', '1000', '0111'), 'D': ('1110', '1001', '1001', '1001', '1110'),
        'E': ('111', '100', '110', '100', '111'), 'F': ('111', '100', '110', '100', '100'), 'G': ('0111', '1000', '1011', '1001', '0111'), 'H': ('1001', '1001', '1111', '1001', '1001'),
        'I': ('1', '1', '1', '1', '1'), 'L': ('100', '100', '100', '100', '111'), 'M': ('10001', '11011', '10101', '10001', '10001'), 'N': ('1001', '1101', '1011', '1001', '1001'),
        'O': ('0110', '1001', '1001', '1001', '0110'), 'P': ('1110', '1001', '1110', '1000', '1000'), 'R': ('1110', '1001', '1110', '1010', '1001'), 'S': ('0111', '1000', '0110', '0001', '1110'),
        'T': ('111', '010', '010', '010', '010'), 'U': ('1001', '1001', '1001', '1001', '0110'), 'V': ('10001', '10001', '01010', '01010', '00100'), 'W': ('10001', '10001', '10101', '11011', '10001'),
        'X': ('10001', '01010', '00100', '01010', '10001'), 'Y': ('101', '101', '010', '010', '010'), 'K': ('1001', '1010', '1100', '1010', '1001'), ' ': ('00', '00', '00', '00', '00')}


class City(Lab):
    """A piece of a lab city, with the parts all of them share."""

    # A flat wall of white plates with open joints one block deep. x0, z0 to x1, z1 is the face, the wall is two thick and goes in from there.
    def plates(self, x0, z0, x1, z1, y0, y1, out, mix=None, w=5, h=4, back='polished_tuff', joint=None, start=0):
        ox, oz = DIRS[BACK[out]]
        cells = [(x, z0) for x in range(min(x0, x1), max(x0, x1) + 1)] if z0 == z1 else [(x0, z) for z in range(min(z0, z1), max(z0, z1) + 1)]
        for i, (x, z) in enumerate(cells):
            for y in range(y0, y1 + 1):
                a, b = (i + start) % (w + 1), (y - y0) % (h + 1)
                gap = a == w and 0 < i < len(cells) - 1 or b == h and y < y1
                self.set(x + ox, y, z + oz, joint or 'gray_concrete' if gap else back)
                if not gap:
                    self.set(x, y, z, self.pick((x0, z0, (i + start) // (w + 1), (y - y0) // (h + 1)), mix or SKIN))
        return self

    # The copper edge of a flat roof: a course of copper that stands one block out over the wall, on stairs upside down.
    def eave(self, x0, z0, x1, z1, y, stairs='waxed_weathered_cut_copper_stairs', top='waxed_weathered_cut_copper_slab', skip=()):
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                side = 'south' if z < z0 else 'north' if z > z1 else 'east' if x < x0 else 'west' if x > x1 else None
                if side and BACK[side] not in skip:
                    self.set(x, y, z, '%s[facing=%s,half=top]' % (stairs, side)).set(x, y + 1, z, top + '[type=bottom]')
        return self

    # A planter of white concrete with earth in it and whatever grew. things maps what stands in it to how often, bare is the share of empty earth.
    def planter(self, x0, z0, x1, z1, y, h=1, rim='white_concrete', things=None, bare=0.3, soil='grass_block'):
        things = things or {'azalea': 2, 'fern': 3, 'short_grass': 4, 'oxeye_daisy': 1, OLIVE: 1}
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                self.fill(x, y, z, x, y + h - 1, z, rim if edge else 'dirt')
                if not edge:
                    self.set(x, y + h - 1, z, soil)
                    if self.rng.random() > bare:
                        self.set(x, y + h, z, things)
        return self

    # Letters five blocks high that stand on y. x, z is the foot of the first one as somebody in front of it reads them. gone lists the ones that fell. Returns how wide they are.
    def letters(self, x, y, z, out, text, paint='orange_concrete', deep=1, gone=()):
        at = 0
        for n, c in enumerate(text):
            for row, bits in enumerate(FONT[c]):
                for col, bit in enumerate(bits):
                    if bit == '1' and n not in gone:
                        for d in range(deep):
                            dx, dz = self.way(BACK[out], d, at + col)
                            self.set(x + dx, y + 4 - row, z + dz, paint)
            at += len(FONT[c][0]) + 1
        return at - 1

    # A window wall: glass between posts, a few panes gone and here and there a blind half down behind it.
    def glazing(self, x0, z0, x1, z1, y0, y1, out, every=4, post='white_concrete', bar=None, broken=0.06, blinds=0.15, glass=None):
        cells = [(x, z0) for x in range(min(x0, x1), max(x0, x1) + 1)] if z0 == z1 else [(x0, z) for z in range(min(z0, z1), max(z0, z1) + 1)]
        ox, oz = DIRS[BACK[out]]
        for i, (x, z) in enumerate(cells):
            if i % every == 0 or i == len(cells) - 1:
                self.fill(x, y0, z, x, y1, z, post)
                continue
            down = self.pick(('blind', x0, z0, i // every), {0: 10, 1: 1, 2: 1}) if self.rng.random() < blinds * 4 else 0
            for y in range(y0, y1 + 1):
                if bar and (y - y0) % bar == bar - 1 and y < y1:
                    self.set(x, y, z, post)
                elif self.rng.random() >= broken:
                    self.set(x, y, z, self.pick((x0, z0, i // every, (y - y0) // (bar or 9)), glass or PANES))
                if down and y > y1 - (y1 - y0) * down // 2:
                    self.soft(x + ox, y, z + oz, 'white_wool' if (y - y0) % 2 else 'light_gray_wool')
        return self

    # Moss, grass and worn stone on whatever flat ground lies open, thicker where noise says so.
    def overgrow(self, x0, z0, x1, z1, y, share=0.25, on=None, plants=0.35):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                here = self.get(x, y, z)
                if here and whole(here) and self.empty(x, y + 1, z) and (not on or here in on) and self.noise(x, z, 0.33, 9) * 0.5 + 0.5 < share + (self.rng.random() - 0.5) * 0.3:
                    self.set(x, y, z, GREEN)
                    if self.rng.random() < plants and self.get(x, y, z) != 'rooted_dirt':
                        self.set(x, y + 1, z, {'short_grass': 5, 'fern': 2, 'moss_carpet': 2, 'azalea': 1})
        return self

    # Vines on the edges over height low, in patches. on is what they hang from, copper and white concrete when nothing is given.
    def vines(self, low, share=0.28, on=None, most=5, patch=0.35):
        on = on or tuple(PATINA) + ('white_concrete',)
        for x, y, z in sorted(at for at, role in self.b.grid.items() if role not in (None, 'air') and at[1] > low):
            if self.get(x, y, z) in on and self.empty(x, y - 1, z) and self.empty(x, y - 2, z) and self.noise(x + y, z * 1.7, 0.35, 31) > patch and self.rng.random() < share:
                for j in range(1, self.rng.randint(2, most + 1)):
                    if self.empty(x, y - j, z) and self.empty(x, y - j - 1, z):
                        self.set(x, y - j, z, 'cave_vines_plant[berries=false]')
        return self

    # A length of the avenue as the city lays it: nine of road with a broken yellow line, a kerb and two of pavement on each side of the column cx. zebra lists the rows of a crossing.
    def avenue(self, cx, z0, z1, y=0, zebra=(), start=0, sides=(-1, 1)):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            for d in range(-7, 8):
                if abs(d) > 4 and (d > 0) - (d < 0) not in sides:
                    continue
                worn = self.noise(cx + d, z, 0.35, 77) > 0.62
                self.set(cx + d, y, z, self.rng.choice(('cobbled_deepslate', 'gray_concrete', 'tuff')) if worn and abs(d) < 5 else ('white_concrete' if d % 2 == 0 else 'gray_concrete') if z in zebra and abs(d) < 5 else
                         'yellow_concrete' if d == 0 and (z + start) % 6 < 3 else 'gray_concrete' if abs(d) < 5 else 'smooth_stone' if abs(d) == 5 else {'light_gray_concrete': 6, 'polished_andesite': 1, 'andesite': 1})
        return self

    # Puts in what the code of the doorways reads, as Lab.fit does, for a floor at any height and a cable that may also run down a wall.
    def fit_at(self, floor, axis, centre, standing, line, tank, cable, desk, bed, power):
        """floor is the layer of the floor's own blocks. The pipe and the cable lie in it, so their trenches are one deep."""
        cx, cyy, cz = centre

        def at(u, v, d):
            return [cx + u, cyy + v, cz + d] if axis == 'z' else [cx + d, cyy + v, cz + u]
        marks = {}
        for u in range(-3, 4):
            for v in range(-3, 4):
                for d in (-2, -1, 0, 1, 2, 3):
                    self.set(*at(u, v, d), 'air')
        for n, piece in enumerate(PIECES, 1):
            state, blocks = standing.get(n, ('missing', '......'))
            cells = [at(u, v, d) for u, v in piece for d in (0, 1)]
            marks['ring_segment_%d' % n] = {'state': state, 'cells': cells}
            for cell, b in zip(cells, blocks):
                self.set(*cell, {'o': OX, 'w': WE, '.': 'air'}[b])
        for n, leaf in enumerate(LEAVES, 1):
            marks['aperture_leaf_%d' % n] = [at(u, v, 0) for u, v in leaf]
        marks['ring'] = {'axis': axis, 'centre': [cx, cyy, cz], 'span': 7, 'layers': 2, 'segments': 8, 'note': 'segments 1..8 run clockwise from the top as seen along the axis'}
        runs = []
        for points in (line, cable):
            run = [list(points[0])]
            for a, b in zip(points, points[1:]):
                n = max(abs(b[i] - a[i]) for i in range(3))
                run += [[a[j] + (b[j] - a[j]) * i // n for j in range(3)] for i in range(1, n + 1)]
            runs.append(run)
            for x, y, z in run:
                self.set(x, y, z, 'air')
                if y in (floor, points[0][1]):
                    self.soft(x, y - 1, z, FOOT).air(x, y + 1, z, x, y + 2, z)
        marks['coolant_line'], marks['coolant_tank'], marks['cable'] = runs[0], list(tank), runs[1]
        way = DIRS[desk[1]]
        x0, y0, z0, x1, _, z1 = desk[2]
        marks['desk'] = {'pos': list(desk[0]), 'facing': desk[1], 'footprint': list(desk[2])}
        self.air(min(x0, x0 - way[0] * 2), y0 + 1, min(z0, z0 - way[1] * 2), max(x1, x1 - way[0] * 2), y0 + 3, max(z1, z1 - way[1] * 2))
        marks['generator_bed'], marks['power_point'] = list(bed), list(power)
        self.air(bed[0] - 1, bed[1] + 1, bed[2] - 1, bed[3] + 1, bed[1] + 4, bed[5] + 1)
        self.fill(*tank, OX).fill(*desk[2], OX).fill(*bed, OX).set(*power, 'air')
        marks['aperture_note'] = "leaf cells lie in the ring's first layer, inside the hole"
        self.facts['markers'] = marks
        return self


QUARTER = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
# What falls off when nothing holds it.
LOOSE = ('carpet', 'button', 'lever', 'plate', 'torch', 'door', 'bed', 'candle', 'lantern', 'ladder', 'banner', 'snow', 'fern', 'grass', 'azalea', 'bush', 'daisy', 'plant', 'water', 'cake', 'rail', 'bell', 'campfire', 'cobweb')


def turned(block, turn=0, over=False):
    """A block as it looks after quarter turns to the right and, with over, upside down."""
    name, _, state = block.partition('[')
    if not state:
        return block
    out = []
    for part in state[:-1].split(','):
        key, value = part.split('=')
        if key == 'facing' and value in QUARTER:
            for _ in range(turn % 4):
                value = QUARTER[value]
        elif key == 'facing' and over:
            value = {'up': 'down', 'down': 'up'}[value]
        elif key == 'axis' and turn % 2 and value != 'y':
            value = 'z' if value == 'x' else 'x'
        elif key in ('half', 'type') and over:
            value = {'top': 'bottom', 'bottom': 'top'}.get(value, value)
        out.append('%s=%s' % (key, value))
    return name + '[' + ','.join(out) + ']'


def stamp(k, cells, x0, y0, z0, turn=0, over=False, soft=False):
    """Sets cells, a dict of (x, y, z) to block that starts at nought, down with its low corner at x0, y0, z0, turned to the right in quarters and upside down when over is set."""
    wide, high, deep = (1 + max(at[i] for at in cells) for i in range(3))
    for (x, y, z), block in cells.items():
        x, z = ((x, z), (deep - 1 - z, x), (wide - 1 - x, deep - 1 - z), (z, wide - 1 - x))[turn % 4]
        at = (x0 + x, y0 + (high - 1 - y if over else y), z0 + z)
        if all(0 <= at[i] < k.size[i] for i in range(3)):
            (k.soft if soft else k.set)(*at, turned(block, turn, over))
    return k


def cells_of(k):
    """What a drawing holds, as a dict stamp can set down. Its loot is not in it."""
    return {at: k.b.palette[role].split(':', 1)[1] for at, role in k.b.grid.items() if role is not None and role != 'air'}


def paced(k):
    """The drawing as tools/walk.py sees it, with the earth round it and under it and the spots somebody comes from."""
    sx, sy, sz = k.size
    g = k.facts.get('ground', 0)
    w = walk.Walk(-4, sx + 3, -4, sy + 6, -4, sz + 3)
    low = {}
    for (x, y, z), role in k.b.grid.items():
        if role is not None and role != 'air':
            low[x, z] = min(low.get((x, z), 999), y)
    for x in range(-4, sx + 4):
        for z in range(-4, sz + 4):
            for y in range(-4, g + 1):
                if y < low.get((x, z), 999) or g == 0 and y < 1:
                    w.grid[w.index(x, y, z)] = walk.FULL
    kinds = {}
    for (x, y, z), role in k.b.grid.items():
        if role is not None:
            if role not in kinds:
                kinds[role] = walk.FREE if role == 'air' else walk.kind(k.b.palette[role])
            w.grid[w.index(x, y, z)] = kinds[role]
    out = k.b.spec()
    for thing in out['loot'] + out['notes']:
        w.grid[w.index(*thing['pos'])] = walk.FULL
    return w, [i for i in (w.index(x, g + 1, z) for x in range(-3, sx + 3) for z in range(-3, sz + 3) if not (0 <= x < sx and 0 <= z < sz)) if w.stands(i)]


def untrap(k, block, where=lambda x, y, z: True, rounds=8):
    """Fills the pockets somebody could fall into and never leave again, a layer at a time."""
    for _ in range(rounds):
        w, starts = paced(k)
        cells = [at for at in map(w.place, w.stuck(starts)) if where(*at) and k.empty(*at)]
        if not cells:
            break
        for at in cells:
            k.set(*at, block)
    return k


# the ring hall

CX, FL = 47, 6
# The floors of the three galleries.
G1, G2, G3 = 15, 24, 33
# The first layer of the ring people mend. Its middle is five over the floor.
RZ = 39


def heart(r):
    """How high the middle of a circle lies. All the rings of the hall are one family: they shrink towards the ring on the dais, which is the last of them."""
    return 11 + (r - 3.5) * 0.6


# Inner radius, first and last layer of the three drums the hall is made of.
DRUMS = ((25.5, 18, 33), (20.5, 29, 52), (15.5, 48, 66))
GREAT = 28.0


def half(r, y):
    """Half the width of a circle of the family at a height."""
    d = r * r - (y - heart(r)) ** 2
    return math.sqrt(d) if d > 0 else 0.0


def ring_hall():
    """lab_city_ringhall: three drums drawn out like a telescope behind a copper ring sixty blocks across."""
    k = City('lab_city_ringhall', (95, 60, 72), WHY_HALL, zone_facts={n: {'lit': True} for n in ('bay', 'ctrl', 'gen', 'st1', 'st2', 'gal')})
    hall_ground(k)
    hall_shell(k)
    hall_cradles(k)
    hall_great_ring(k)
    hall_front(k)
    hall_steps(k)
    hall_wings(k)
    hall_podium(k)
    hall_flanks(k)
    hall_eighth(k)
    hall_walks(k)
    hall_court(k)
    hall_chains(k)
    hall_dock(k)
    hall_floors(k)
    hall_eye(k)
    hall_stairs(k)
    hall_machine(k)
    hall_doors(k)
    hall_foyer(k)
    hall_show(k)
    hall_feast(k)
    hall_stores(k)
    hall_power(k)
    hall_pumps(k)
    hall_archive(k)
    hall_under(k)
    hall_control(k)
    hall_lounge(k)
    hall_galleries(k)
    hall_bore(k)
    hall_belly(k)
    hall_climb(k)
    hall_years(k)
    k.fit_at(FL, 'z', (CX, FL + 5, RZ), {3: ('broken', 'wow...'), 4: ('standing', 'wowwow'), 5: ('standing', 'owwowo'), 6: ('standing', 'wwowow'), 7: ('broken', 'ow.w..')},
             ((69, FL, RZ), (55, FL, RZ)), (70, FL, RZ, 71, FL, RZ + 1), ((CX, G1, 51), (CX, G1, 48), (CX, FL, 48), (CX, FL, 47)), ((CX, G1 + 1, 52), 'north', (45, G1, 52, 49, G1, 53)),
             (76, FL, 44, 78, FL, 46), (75, FL + 1, 45))
    k.zone('bay', 32, FL + 1, 29, 62, G1 - 1, 49).zone('gal', 29, G1 + 1, 29, 65, G3 + 5, 47).zone('ctrl', 33, G1 + 1, 51, 61, G2 - 2, 64)
    k.zone('gen', 65, FL + 1, 34, 81, 13, 50).zone('st1', 13, FL + 1, 34, 28, 12, 41).zone('st2', 13, FL + 1, 44, 28, 12, 50)
    k.ways_in((CX, FL + 1, 18), (14, 1, 17), (80, 1, 17), (CX, FL + 1, 67))
    return k


WHY_HALL = ('LORE: the ring hall of a lab city, a large campus MFLUX built where it bent its rings and left in one afternoon. PURPOSE: the end of the walk and the place a player mends a doorway into the '
            'copies. READS: a copper circle as high as the hall with one of its eight pieces missing and that piece beside the steps with a ribbon on it, three drums drawn out like a telescope that get smaller towards '
            'the ring on the dais, rings of magnets round it, galleries on three levels, a control room behind one round window, a clean round hole through everything over the ring. PLACE: the floor of the '
            'hall lies six over the ground and the podium is solid but for the belly of the middle drum. The coolant line and the cable lie in the floor.')


def off(r, x, y):
    """How far a cell is outside a circle of the family. Under nought is inside."""
    return math.hypot(x - CX, y - heart(r)) - r


def wing(z):
    """Half the width of the podium in a row. It steps in with the drums."""
    return 0 if z < 18 else 42 if z < 34 else 38 if z < 53 else 32


def hall_ground(k):
    """Stone under everything up to the floor. Only the belly of the middle drum stays open."""
    for z in range(18, 67):
        for x in range(CX - wing(z), CX + wing(z) + 1):
            belly = 29 <= z <= 52 and off(20.5, x, 3) < 9 and any(off(20.5, x, y) < 2 for y in range(0, FL))
            for y in range(0, FL):
                if not belly or off(20.5, x, y) >= 2:
                    k.set(x, y, z, 'stone')


def shade(k, r, a, z, z0, outer):
    """One block of a drum: plates with open joints outside, tuff between dark lines inside."""
    step = 15 if r > 18 else 22.5
    along = (z - z0) % 6
    joint = abs(a / step - round(a / step)) * step * math.pi / 180 * r < 0.5 or along == 5 and z not in (32, 51, 65)
    if outer:
        return None if joint else k.pick((r, int(a // step), (z - z0) // 6), SKIN)
    return 'gray_concrete' if joint else k.pick((r, 'in', int(a // step), (z - z0) // 6), LINING)


def hall_shell(k):
    for r, z0, z1 in DRUMS:
        for x in range(95):
            for y in range(0, 60):
                d = off(r, x, y)
                if d < -1 or d >= 3:
                    continue
                a = math.degrees(math.atan2(y - heart(r), x - CX)) % 360
                for z in range(z0, z1 + 1):
                    lip, collar = r < 25 and z - z0 < 2, z > z1 - 1
                    if 0 <= d < 2:
                        if lip or collar or r > 25 and z == z0:
                            k.set(x, y, z, k.pick((r, z0, int(a // 7.5)), PATINA))
                        else:
                            block = shade(k, r, a, z, z0, d >= 1)
                            if block:
                                k.set(x, y, z, block)
                    elif 2 <= d < 3 and (lip or collar):
                        k.set(x, y, z, k.pick((r, z0, int(a // 7.5)), PATINA))
                # The lamps in the lip of a drum, a ring of light with dead lengths in it.
                if r < 25 and 0.5 <= d < 1.5 and y > FL:
                    k.set(x, y, z0, 'sea_lantern' if k.pick((r, 'lit', int(a // 15)), {1: 5, 0: 4}) else 'light_gray_stained_glass')
    # The open crescents between one drum and the next are glazed.
    for (r, _, z1), (small, _, _) in zip(DRUMS, DRUMS[1:]):
        middle = (heart(r) + heart(small)) / 2 + 1
        for x in range(95):
            for y in range(FL, 60):
                if off(r, x, y) < 0 and off(small, x, y) >= 2:
                    a = math.degrees(math.atan2(y - middle, x - CX)) % 360
                    near = abs(a / 11.25 - round(a / 11.25)) * 11.25 * math.pi / 180 * r
                    k.set(x, y, z1, CAST if y < G1 + 1 else 'waxed_weathered_cut_copper' if near < 0.5 else
                          'air' if k.pick(('gone', r, int(a // 11.25), int(off(small, x, y))), {1: 1, 0: 14}) else k.pick((r, 'pane', int(a // 11.25)), PANES))


def cradle(k, z0, z1, r, x0, top, y0=0, power=1.5, mix='light_gray_concrete', holes=()):
    """A pair of fins that hold a drum or the great ring from both sides, from x0 on the ground up to where they touch it at the height top. Copper runs up the outer edge."""
    middle = heart(r)
    touch = CX - math.sqrt(max(0.0, (r + 2.5 if r == GREAT else r + 2) ** 2 - (top - middle) ** 2))
    edge = [x0 + (touch - x0) * (y / top) ** power for y in range(top + 2)]
    for y in range(y0, top + 1):
        first = math.ceil(edge[y] - 0.5)
        after = math.ceil(edge[y + 1] - 0.5)
        for x in range(first, CX):
            if math.hypot(x - CX, y - middle) <= (r + 2.5 if r == GREAT else r + 2) or any(math.hypot(x - hx, y - hy) < hr for hx, hy, hr in holes):
                continue
            rim = any(math.hypot(x - hx, y - hy) < hr + 1 for hx, hy, hr in holes)
            for z in range(z0, z1 + 1):
                for s in (-1, 1):
                    at = CX + s * (CX - x)
                    if not k.empty(at, y, z) and y > FL:
                        continue
                    if x == first:
                        k.set(at, y, z, 'waxed_weathered_cut_copper_stairs[facing=%s,half=bottom]' % ('east' if s < 0 else 'west') if after > first else 'waxed_weathered_cut_copper')
                    elif x == first + 1 and after > first + 1:
                        k.set(at, y, z, 'waxed_weathered_cut_copper_stairs[facing=%s,half=bottom]' % ('east' if s < 0 else 'west'))
                    else:
                        k.set(at, y, z, FOOT if y < 2 else 'white_concrete' if rim else 'light_gray_concrete')
            # The big pair has a white rim on its face, along the ring, along its outer edge and round the arch.
            if r == GREAT and y > 1 and x > first:
                far = math.hypot(x - CX, y - middle)
                if far < r + 3.6 or rim or x == first + 1:
                    for s in (-1, 1):
                        k.set(CX + s * (CX - x), y, z0 - 1, 'white_concrete')
    # Ribs run out from the ring over that face.
    if r == GREAT:
        for n in range(-5, 3):
            a = math.radians(n * 10 + 4)
            for i in range(0, 90):
                far = r + 3 + i * 0.3
                x, y = round(CX - math.cos(a) * far), round(middle + math.sin(a) * far)
                if y < 2 or x <= edge[min(top + 1, max(0, y))] or k.empty(x, y, z0):
                    continue
                for s in (-1, 1):
                    k.set(side(s, x), y, z0 - 1, 'white_concrete')


def hall_faces(k):
    """The backs of the last fins are what people see who come from behind: ribs that run out from the drum, a rim and a round window on each side."""
    r, x0, top = 15.5, 13, 21
    middle, touch = heart(r), CX - math.sqrt(17.5 ** 2 - (21 - heart(15.5)) ** 2)
    for y in range(1, top + 2):
        for x in range(x0, CX):
            if k.empty(x, y, 66) or off(r, x, y) < 2.2:
                continue
            first = x0 + (touch - x0) * (min(y, top) / top) ** 1.5
            ray = math.degrees(math.atan2(y - middle, CX - x))
            far = math.hypot(x - CX, y - middle)
            port = math.hypot(x - 23.5, y - 10.5)
            for s in (-1, 1):
                at = side(s, x)
                if port < 2.7:
                    k.set(at, y, 66, 'gray_stained_glass' if k.rng.random() < 0.8 else 'air').set(at, y, 65, 'air')
                    if abs(x - 23.5) < 0.6 or abs(y - 10.5) < 0.6:
                        k.set(at, y, 66, 'waxed_weathered_cut_copper')
                elif port < 3.8 or x - first < 1.6 or y == 1 or abs(ray / 13 - round(ray / 13)) * 13 * math.pi / 180 * far < 0.6 or abs(far - r - 9) < 0.55:
                    k.set(at, y, 67, 'white_concrete')
                elif y > 1 and 3 < x - first and k.pick(('fin', x // 3, y // 3), {1: 1, 0: 3}):
                    k.set(at, y, 66, 'light_gray_concrete' if y % 2 else 'gray_concrete')


def hall_cradles(k):
    cradle(k, 13, 17, GREAT, 3, 30, holes=((14, 5, 5.2), (14, 2, 5.2)))
    cradle(k, 32, 33, 25.5, 3, 27, holes=((15.5, 21, 2.6),))
    cradle(k, 42, 43, 20.5, 7, 25, holes=((20.5, 20.5, 2.2),))
    cradle(k, 51, 52, 20.5, 7, 25, holes=((20.5, 20.5, 2.2),))
    cradle(k, 65, 66, 15.5, 13, 21)
    hall_faces(k)


def hall_great_ring(k, gone=(1,)):
    """Seven of its eight pieces. The one on the upper east side was never put in. gone lists the pieces that are not there, counted from the east upwards."""
    y0 = heart(GREAT)
    for x in range(10, 85):
        for y in range(0, 60):
            q = math.hypot(x - CX, y - y0) - GREAT
            if abs(q) > 4:
                continue
            a = math.degrees(math.atan2(y - y0, x - CX)) % 360
            piece = int((a + 22.5) // 45) % 8
            seam = (((a + 22.5) % 45 + 22.5) % 45 - 22.5) * math.pi / 180 * GREAT
            flange = abs(seam) < 1.6 and abs(q) <= 3.6
            if piece in gone and not flange:
                continue
            worn = k.pick((piece, int(a // 6)), {0: 9, 1: 2, 2: 1})
            for z in range(12, 19):
                deep = min(z - 13, 17 - z)
                if abs(q) <= 1.5 and deep > 0 and (y < G3 or x > CX and y < 38):
                    k.set(x, y, z, 'black_concrete' if (x + y) % 5 else 'orange_concrete')
                elif flange:
                    if abs(q) <= 1.5 and deep > 0:
                        k.set(x, y, z, 'air')
                    elif abs(q) <= 2.6 or deep >= 0:
                        k.set(x, y, z, 'waxed_oxidized_cut_copper' if abs(seam) > 1.05 else 'deepslate_tiles' if (int(q + 9) + z) % 2 else DARK)
                elif abs(q) <= 2.5 and deep >= 0:
                    if abs(q) <= 1.5 and deep > 0:
                        k.set(x, y, z, 'air')
                    elif abs(q) <= 1.5:
                        k.set(x, y, z, ('waxed_oxidized_copper', 'waxed_weathered_copper', 'waxed_oxidized_copper')[worn])
                    elif not (z == 17 and abs(q) > 1.9):
                        k.set(x, y, z, ('waxed_weathered_cut_copper', 'waxed_oxidized_cut_copper', 'waxed_exposed_cut_copper')[worn])
                elif z == 12 and 1.4 < abs(q) <= 2.5:
                    k.set(x, y, z, ('waxed_weathered_cut_copper', 'waxed_weathered_cut_copper', 'waxed_exposed_cut_copper')[worn])
            # Lamps in the channel of its face.
            if abs(q) < 0.6 and abs((a % 9) - 4.5) * math.pi / 180 * GREAT < 0.6 and not flange and piece not in gone:
                k.set(x, y, 13, 'sea_lantern' if k.pick(('bulb', int(a // 9)), {1: 2, 0: 3}) else 'black_concrete')


def hall_front(k, lost=()):
    """The front in the mouth of the first drum: a fan of glass over a gate nobody could miss."""
    r, z0, _ = DRUMS[0]
    for x in range(95):
        for y in range(FL + 1, 60):
            if off(r, x, y) >= 0:
                continue
            ribs = [q for q in (20.5, 15.5, 10.5) if abs(off(q, x, y)) < 0.55]
            a = math.degrees(math.atan2(y - 11, x - CX))
            far = math.hypot(x - CX, y - 11)
            ray = abs(a / 15 - round(a / 15)) * 15 * math.pi / 180 * far < 0.55 and off(10.5, x, y) > 0
            rim = off(r, x, y) > -1
            if ribs or ray or rim or y in (G1, G1 + 1):
                k.set(x, y, 20, 'white_concrete')
                if ribs or rim:
                    k.set(x, y, 19, 'white_concrete' if not rim else 'light_gray_concrete')
                continue
            cell = (int(a // 15), sum(off(q, x, y) > 0 for q in (20.5, 15.5, 10.5)))
            if k.pick(('hole', cell, x // 2, y // 2), {1: 1, 0: 16}):
                continue
            k.set(x, y, 20, k.pick(('pane', cell), PANES))
    # The gate: dark piers, a lintel with a hazard line and the doors, which stand open.
    k.air(40, FL + 1, 18, 54, 14, 21)
    for s in (-1, 1):
        k.fill(CX + s * 8, FL + 1, 18, CX + s * 9, 16, 21, DARK).fill(CX + s * 10, FL + 1, 19, CX + s * 10, 16, 20, 'light_gray_concrete')
    k.fill(38, 15, 18, 56, 16, 21, DARK).stripes(40, 15, 18, 54, 15, 18)
    k.letters(65, 17, 18, 'north', 'RING HALL', deep=1, gone=lost)
    k.fill(29, 16, 18, 65, 16, 19, 'waxed_weathered_cut_copper')


def hall_steps(k):
    """Six broad steps up from the avenue, through the great ring."""
    for i in range(FL):
        w = 11
        k.fill(CX - w, i, 1 + i * 2, CX + w, i, 17, 'stone')
        for x in range(CX - w, CX + w + 1):
            k.set(x, i + 1, 1 + i * 2, 'smooth_stone_slab[type=bottom]').set(x, i + 1, 2 + i * 2, 'smooth_stone')
    k.fill(CX - 16, 0, 13, CX + 16, FL - 1, 17, 'stone')
    k.fill(CX - 16, FL, 13, CX + 16, FL, 19, 'smooth_stone')


# The bays of the wings: first and last row, foot, height and drum of the fin each one leans on and the rows of its ribs.
BAYS = ((18, 31, 3, 27, 25.5, (22, 27)), (34, 41, 7, 25, 20.5, (38,)), (44, 50, 7, 25, 20.5, (47,)), (53, 64, 13, 21, 15.5, (57, 61)))


def lean(bay, y):
    """Where the sloping side of a wing stands at a height in the west: two blocks behind the edge of the fin beside it."""
    _, _, x0, top, r, _ = bay
    touch = CX - math.sqrt((r + 2) ** 2 - (top - heart(r)) ** 2)
    return x0 + (touch - x0) * (y / top) ** 1.5 + 2


def side(s, x):
    """A column of the west side or the one across from it in the east."""
    return CX + s * (CX - x)


def hall_wings(k):
    """Rooms on both sides of the drums under a skirt of glass, plates and louvres that leans on the fins."""
    kinds = {-1: ('glass', 'plates', 'plates', 'glass'), 1: ('glass', 'louvre', 'louvre', 'plates')}
    for s in (-1, 1):
        for n, bay in enumerate(BAYS):
            z0, z1, _, top, r, ribs = bay
            for z in range(z0, z1 + 1):
                for y in range(FL + 1, top + 5):
                    a = math.ceil(lean(bay, y) - 0.5)
                    b = max(a, math.ceil(lean(bay, y + 1) - 0.5) - 1)
                    rib = z in ribs
                    for x in range(a - rib, b + 1):
                        if off(r, x, y) < 2:
                            continue
                        cell = (s, n, sum(z > q for q in ribs), (y - 8) // 4)
                        if rib:
                            block = 'white_concrete'
                        elif y == FL + 1:
                            block = 'light_gray_concrete'
                        elif kinds[s][n] == 'glass':
                            block = 'waxed_weathered_cut_copper' if (y - 8) % 4 == 3 else None if k.pick(('gone', cell, y, z // 2), {1: 1, 0: 24}) else k.pick(cell, PANES)
                        elif kinds[s][n] == 'louvre':
                            block = GRATE if (y - 8) % 4 in (1, 2) else k.pick(cell, PATINA)
                        else:
                            block = 'gray_concrete' if (y - 8) % 4 == 3 else k.pick(cell, SKIN)
                        if block:
                            k.set(side(s, x), y, z, block)
                # The floor.
                for x in range(math.ceil(lean(bay, FL) - 0.5) - 1, CX):
                    if off(r, x, FL) >= 1:
                        k.set(side(s, x), FL, z, k.pick((x // 3, z // 3, s), {'smooth_stone': 3, 'polished_andesite': 2, 'light_gray_concrete': 2}) if n else 'white_concrete' if (x // 3 + z // 3) % 2 else 'polished_calcite')
        # The wall between the first bay and the great ring.
        for x in range(5, CX):
            for y in range(FL + 1, 26):
                if x >= lean(BAYS[0], y) - 0.5 and off(25.5, x, y) >= 2:
                    k.soft(side(s, x), y, 18, 'light_gray_concrete').set(side(s, x), y, 18, 'light_gray_concrete')


def hall_podium(k):
    """The foot of the wings: a pier under every rib, sunk panels with louvres between them and what has washed up against it all."""
    for s in (-1, 1):
        for n, (z0, z1, _, _, _, ribs) in enumerate(BAYS):
            edge = CX - wing(z0)
            for z in range(z0, z1 + 1):
                near = min([abs(z - q) for q in ribs] + [z - z0 + 1, z1 - z + 1])
                for y in range(0, FL + 1):
                    if z in ribs:
                        k.set(side(s, edge - 1), y, z, FOOT if y == 0 else 'light_gray_concrete').set(side(s, edge), y, z, 'light_gray_concrete')
                    elif 1 <= y <= 4:
                        k.set(side(s, edge), y, z, 'air')
                        k.set(side(s, edge + 1), y, z, GRATE if near > 1 and y in (2, 3) and (n + (s > 0) + z // 5) % 2 else k.pick((s, n, z // 3, y // 3), CAST))
                    else:
                        k.set(side(s, edge), y, z, FOOT if y == 0 else 'smooth_stone')
                if z not in ribs:
                    k.set(side(s, edge - 1), 5, z, 'smooth_stone_slab[type=top]')
                # Earth and moss against the wall.
                wide = int(2.2 + 2.6 * k.noise(z, n * 9 + s * 40, 0.4))
                for d in range(1, wide + 1):
                    x = side(s, edge - 1 - d)
                    if 0 <= x < 95:
                        k.soft(x, 0, z, GREEN)
                        if d < wide - 1 and k.empty(x, 1, z):
                            k.set(x, 1, z, GREEN)
                        if k.rng.random() < 0.5:
                            k.soft(x, 2 if d < wide - 1 else 1, z, {'short_grass': 5, 'fern': 3, 'azalea': 1, OLIVE: 1})
        # A pipe that drains the wing and has drained it for years.
        x = side(s, 8)
        k.fill(x, 1, 36, x, 4, 36, 'waxed_oxidized_copper').set(side(s, 7), 1, 36, 'waxed_oxidized_copper').set(side(s, 7), 0, 36, 'mud').set(side(s, 6), 0, 36, 'mud')


def post(k, x, y, z, h=3, lit=True):
    """The firm's garden lamp: a thin post, a bulb and a small copper hat."""
    k.set(x, y, z, 'polished_deepslate_wall').fill(x, y + 1, z, x, y + h - 1, z, 'waxed_weathered_lightning_rod[facing=up]')
    k.set(x, y + h, z, 'waxed_weathered_copper_bulb[lit=%s]' % ('true' if lit else 'false')).set(x, y + h + 1, z, 'waxed_weathered_cut_copper_slab[type=bottom]')


def hall_flanks(k):
    """White blocks beside the steps, each two higher than the one before, with planters and lamps on them. Vault doors stand open at the top."""
    for s in (-1, 1):
        for i, z in enumerate((1, 5, 9)):
            top = 2 + 2 * i
            x0, x1 = sorted((CX + s * 12, CX + s * 16))
            k.fill(x0, 0, z, x1, 0, z + 3, FOOT).fill(x0, 1, z, x1, top, z + 3, 'white_concrete')
            for y in range(2, top, 2):
                k.fill(x0, y, z, x1, y, z, 'light_gray_concrete')
            for x in (x0, x1):
                k.fill(x, 1, z + 3, x, top - 1, z + 3, 'light_gray_concrete')
            k.fill(x0 + 1, top, z + 1, x1 - 1, top, z + 3, GREEN)
            for x in range(x0 + 1, x1):
                for q in range(z + 1, z + 4):
                    if k.rng.random() < 0.6:
                        k.set(x, top + 1, q, {'fern': 4, 'short_grass': 3, OLIVE: 2, 'oxeye_daisy': 1, 'azalea': 1})
            post(k, CX + s * 14, top + 1, z, 3, lit=(s, i) not in ((1, 1), (-1, 2)))
        # A leaf of the great door, open against the wall, with its bolts out.
        x = CX + s * 9
        k.fill(x, FL + 1, 12, x, 14, 18, 'white_concrete').fill(x + s, FL + 1, 13, x + s, 14, 18, 'light_gray_concrete').fill(x, FL + 1, 12, x, 14, 12, DARK).fill(x, 14, 12, x, 14, 18, DARK)
        k.stripes(x, FL + 1, 13, x, FL + 1, 18)
        k.fill(x, 9, 15, x, 12, 16, 'orange_concrete').fill(x - s, 9, 14, x - s, 9, 17, 'waxed_weathered_lightning_rod[facing=south]').fill(x - s, 12, 14, x - s, 12, 17, 'waxed_weathered_lightning_rod[facing=south]')
        for y in (8, 10, 12):
            k.set(x, y, 11, 'waxed_weathered_lightning_rod[facing=north]')


def hall_eighth(k):
    """The eighth piece of the great ring. It was waxed for the day it would be lifted in, so it still shines. A ladder runs up inside."""
    ox, oy = 40.5, 13.7
    for x in range(60, 75):
        for y in range(1, 28):
            q = math.hypot(x - ox, y - oy) - GREAT
            a = math.degrees(math.atan2(y - oy, x - ox))
            if abs(q) > 3.6 or abs(a) > 23.4:
                continue
            flange = abs(a) > 20.6
            for z in range(2, 9):
                deep = min(z - 3, 7 - z)
                if abs(q) <= 1.5 and deep > 0:
                    k.set(x, y, z, 'air')
                elif flange and (abs(q) <= 2.6 or deep >= 0):
                    k.set(x, y, z, 'waxed_cut_copper' if abs(a) < 22 else DARK)
                elif abs(q) <= 2.5 and deep >= 0:
                    k.set(x, y, z, 'waxed_copper_block' if abs(q) <= 1.5 else 'waxed_cut_copper')
                elif not flange and z == 2 and 1.4 < abs(q) <= 2.5:
                    k.set(x, y, z, 'waxed_cut_copper')
            if abs(q) < 0.6 and not flange and abs((a % 9) - 4.5) < 1.3:
                k.set(x, y, 3, 'sea_lantern')
    # Rungs all the way up, the way in at its foot and a grating at the top with the hole people climb through.
    for y in range(2, 26):
        for x in range(62, 73):
            if k.get(x, y, 4) == 'air' and k.get(x, y, 3) not in (None, 'air'):
                k.set(x, y, 4, 'ladder[facing=south]')
    for x in range(63, 73):
        if k.empty(x, 24, 5) and k.get(x - 1, 24, 7) is not None and k.get(x, 24, 7) is not None:
            k.fill(x, 24, 5, x, 24, 6, GRATE)
    # What it stands on: a round step, a white block and two fins that hold it.
    for x in range(58, 79):
        for z in range(0, 13):
            d = math.hypot(x - 67.5, (z - 5) * 1.05)
            if d <= 6.4 and x > 63:
                k.set(x, 0, z, 'polished_calcite' if d < 5.3 else 'white_concrete')
    for y in range(1, 9):
        for x in range(63 - (y < 2), 74 - y // 2):
            for z in (3, 7):
                if k.empty(x, y, z):
                    k.set(x, y, z, 'white_concrete')
    k.fill(63, 1, 4, 71, 1, 6, 'white_concrete')
    k.air(63, 2, 4, 67, 4, 6)
    # A ribbon round its waist, for scissors that never came.
    for z in range(1, 10):
        for x in range(63, 75):
            q = math.hypot(x - ox, 13 - oy) - GREAT
            if (z in (2, 8) and abs(q) <= 3.4 and k.empty(x, 13, z)) or (abs(abs(q) - 3) <= 0.5 and 2 <= z <= 8 and k.empty(x, 13, z)):
                k.fill(x, 13, z, x, 14, z, 'orange_wool')
    for row, bits in enumerate(('11...11', '1.1.1.1', '1111111', '..111..', '.11.11.', '11...11')):
        for col, bit in enumerate(bits):
            if bit == '1':
                k.set(71 - col, 16 - row, 1, 'orange_wool' if (row, col) not in ((2, 3), (3, 3)) else 'red_wool')


def hall_walks(k):
    """Before the hall: a walk to the side door on each side and the stairs behind it."""
    for s in (-1, 1):
        for z in range(0, 18):
            for x in range(11, 18):
                if x in (11, 17) and k.rng.random() < 0.3 and z < 12:
                    continue
                k.set(side(s, x), 0, z, 'smooth_stone' if x in (11, 17) else k.pick((s, x // 2, z // 3), {'light_gray_concrete': 3, 'polished_andesite': 2, 'white_concrete': 2}))
        # Stairs from the arch up into the wing.
        k.air(side(s, 11), FL + 1, 18, side(s, 17), 10, 18).air(side(s, 11), 1, 18, side(s, 17), 5, 18)
        k.flight(side(s, 11 if s > 0 else 17), 1, 18, 'south', 6, 7, 'polished_andesite_stairs', under='smooth_stone')
        for z in range(19, 24):
            for x in (10, 18):
                k.set(side(s, x), FL + 1, z, BARS)
        k.fill(side(s, 10), FL + 1, 18, side(s, 10), 11, 18, 'white_concrete').fill(side(s, 18), FL + 1, 18, side(s, 18), 11, 18, 'white_concrete')
        k.fill(side(s, 10), 11, 18, side(s, 18), 11, 18, 'white_concrete')


def hall_court(k):
    """The chairs of the ceremony and a tree that did not stay in its planter."""
    # The tree. It was planted by the chairman and has outgrown his planter.
    k.planter(21, 2, 31, 9, 0, h=2, things={'fern': 3, 'short_grass': 4, 'azalea': 1}, bare=0.5)
    for x, y, z in ((21, 1, 4), (21, 1, 5), (22, 1, 9), (23, 1, 9), (31, 1, 8), (31, 1, 9)):
        k.set(x, y, z, 'air')
    k.tree(26, 2, 5, 15, 'oak_log', 'azalea_leaves[persistent=true]', 5)
    k.limb([(26, 2, 5, 1.6), (23, 1.6, 4.5, 1.0), (19.5, 0.8, 4, 0.6)], 'oak_wood[axis=x]').limb([(26, 2, 5, 1.4), (24.5, 1.6, 9, 0.9), (24, 0.8, 11.5, 0.6)], 'oak_wood[axis=z]')
    for x in range(22, 31, 2):
        k.set(x, 1, 1, 'smooth_quartz_stairs[facing=south,half=bottom]').set(x + 1, 1, 1, 'smooth_quartz_stairs[facing=south,half=bottom]')
    # Three flags, one of them still up.
    for i, (x, h, cloth) in enumerate(((3, 17, 4), (6, 17, 1), (9, 11, 0))):
        k.set(x, 0, 3, 'polished_andesite').set(x, 1, 3, 'smooth_stone')
        k.fill(x, 2, 3, x, h, 3, 'iron_bars').set(x, h + 1, 3, 'waxed_copper_bulb[lit=false]')
        for d in range(1, 2 * cloth + 1):
            for y in range(h - 4, h):
                if (y - h + d) % 7 != 5 or d < 4:
                    k.set(x, y - (d > 4), 3 + d, 'orange_wool' if y - h == -2 else 'white_wool')
    k.set(9, 1, 5, 'iron_bars').set(9, 1, 6, 'iron_bars')
    # The chairs, in rows that look at the eighth piece.
    k.note(74, 1, 5, 'Speech, page one of nine', 'Dear guests. Behind me stands the eighth piece. It goes up today at four and then the ring is whole.', 'We could have waited for it with the first test. We did not see why.',
           '(Pause for the ribbon.)', '(Pause for applause.)', facing='west')
    for i, x in enumerate((77, 86, 88, 90)):
        for z in range(1, 11):
            if z == 6 or k.rng.random() < 0.18:
                continue
            fallen = k.rng.random() < 0.15
            k.set(x, 1, z, 'quartz_stairs[facing=%s,half=%s]' % ('east' if not fallen else k.rng.choice(('north', 'south')), 'top' if fallen else 'bottom'))
    k.set(87, 1, 8, 'decorated_pot').set(75, 1, 6, 'waxed_weathered_lightning_rod[facing=up]').set(75, 1, 4, 'waxed_weathered_lightning_rod[facing=up]')
    for x in range(72, 94):
        for z in range(0, 12):
            if k.noise(x, z, 0.3, 3) > 0.25:
                k.soft(x, 0, z, GREEN)
            elif k.rng.random() < 0.7 and x < 92:
                k.soft(x, 0, z, {'light_gray_concrete': 4, 'polished_andesite': 1, 'smooth_stone': 1})
    k.overgrow(72, 0, 93, 12, 0, 0.3)
    k.overgrow(0, 0, 34, 17, 0, 0.35)


def hall_chains(k):
    """Chains hang from the gap in the great ring and wait."""
    for x, y, z, n in ((57, 48, 13, 9), (58, 48, 16, 14), (56, 47, 17, 5), (71, 37, 13, 6), (74, 34, 13, 11), (73, 34, 17, 7)):
        while y > 20 and k.empty(x, y, z):
            y += 1
            if y > 58:
                break
        if y <= 58:
            k.fill(x, y - n, z, x, y - 1, z, 'iron_chain[axis=y]')
            if n > 8:
                k.set(x, y - n - 1, z, 'heavy_core')


def hall_dock(k):
    """The back of the hall: a loading door in the smallest of the big rings and the way under it into the belly."""
    for x in range(36, 59):
        for z in range(67, 72):
            k.set(x, FL, z, ('yellow_concrete' if (x // 2) % 2 else 'black_concrete') if z == 71 else GRATE if 44 <= x <= 50 and z > 67 else 'smooth_stone')
            k.set(x, FL - 1, z, DARK if x in (36, 41, 53, 58) or z == 71 else 'air')
    for x in (36, 41, 53, 58):
        for z in (67, 71):
            k.fill(x, 0, z, x, FL - 1, z, 'light_gray_concrete')
    for z in range(67, 72):
        for x in range(34, 61):
            for y in range(FL + 1, 28):
                d = off(10.5, x, y)
                if not 0 <= d < (2 if z in (67, 71) else 1):
                    continue
                if z in (67, 71):
                    k.set(x, y, z, k.pick(('dock', x // 3, y // 3), PATINA) if d < 1 or z == 67 else 'white_concrete')
                elif y > 15 and not k.pick(('hood', x // 2, y // 2, z), {1: 1, 0: 9}):
                    k.set(x, y, z, k.pick(('hood', x // 4, y // 4), PANES))
    k.air(43, FL + 1, 65, 51, 12, 66)
    for x in (42, 52):
        k.fill(x, FL + 1, 65, x, 13, 67, DARK)
    k.fill(42, 13, 65, 52, 13, 67, DARK).stripes(43, 13, 67, 51, 13, 67)
    for x in range(43, 52):
        for y in range(11, 13):
            k.set(x, y, 66, 'waxed_weathered_cut_copper' if y == 12 else 'waxed_weathered_copper_trapdoor[facing=south,half=top,open=false]')
    k.flight(30, 1, 69, 'east', 6, 3, 'polished_andesite_stairs', under='smooth_stone')
    for x in range(30, 36):
        k.set(x, x - 28, 68, BARS)
    for x in list(range(36, 41)) + list(range(54, 59)):
        k.set(x, FL + 1, 71, BARS)
    for z in range(67, 71):
        k.set(58, FL + 1, z, BARS)


PLATES = {'smooth_stone': 3, 'polished_andesite': 3, 'light_gray_concrete': 2}
FLOORING = {'smooth_stone': 4, 'light_gray_concrete': 1}


def hall_floors(k):
    """The floor of the hall, laid in circles round the ring and three galleries over one another."""
    for z in range(21, 67):
        for x in range(CX - 26, CX + 27):
            ins = [r for r, z0, z1 in DRUMS if z0 <= z <= z1 and off(r, x, FL) < 0]
            if not ins or any(z0 <= z <= z1 and 0 <= off(r, x, FL) < 2 for r, z0, z1 in DRUMS[1:]):
                continue
            d, a = math.hypot(x - CX, z - RZ - 0.5), math.degrees(math.atan2(z - RZ - 0.5, x - CX)) % 360
            line = min(abs(d - q) for q in (9, 14, 19, 24)) < 0.5
            if 9.6 < d < 11.4 and abs(x - CX) < 12 and int(a // 7.5) % 6:
                block = GRATE
            elif 7.6 < d < 8.5:
                block = 'yellow_concrete' if int(a // 9) % 2 else 'black_concrete'
            elif abs(x - CX) <= 3 and z < 33:
                block = k.pick(('way', x // 4, z // 4), {'white_concrete': 3, 'polished_calcite': 2})
            else:
                block = DARK if line or abs(x - CX) == 4 and z < 33 else k.pick((int(d // 5), int(a // 12)), PLATES)
            k.set(x, FL, z, block)
    # The first gallery: a balcony for visitors over the way in, on both sides along the hall and into the control room.
    for z in range(21, 52):
        for x in range(CX - 25, CX + 26):
            dx = abs(x - CX)
            inside = off(25.5, x, G1) < 0 and z <= 32 and not (z >= 29 and off(20.5, x, G1) < 2) or off(20.5, x, G1) < 0 and z >= 29
            if inside and (dx >= 18 if z < 25 else True if z < 29 else dx >= 15):
                k.soft(x, G1, z, FLOORING)
    # The second and the third.
    for z in range(29, 52):
        for s in (-1, 1):
            for dx in range(16, 22):
                if off(20.5, CX + s * dx, G2) < 0:
                    k.soft(CX + s * dx, G2, z, FLOORING)
            for dx in range(10, 18):
                if off(20.5, CX + s * dx, G3) < 0 and z < 48:
                    k.soft(CX + s * dx, G3, z, FLOORING)
    k.fill(CX - 9, G3, 44, CX + 9, G3, 47, FLOORING)
    for z in range(21, 33):
        for x in range(CX - 25, CX + 26):
            if off(25.5, x, G2) < 0 and (x > CX and x - CX >= 15 and z < 29 or z >= 29 and off(20.5, x, G2) >= 2):
                k.soft(x, G2, z, FLOORING)
            if off(25.5, x, G3) < 0 and (x < CX and CX - x >= 18 and z < 29 or z >= 29 and off(20.5, x, G3) >= 2):
                k.soft(x, G3, z, FLOORING)
    # Edges, rails and the lamps let into the floors.
    def edge(dx, y, z0, z1, s):
        x = CX + s * dx
        for z in range(z0, z1 + 1):
            k.set(x, y, z, 'waxed_weathered_cut_copper').set(x, y - 1, z, 'waxed_weathered_cut_copper_stairs[facing=%s,half=top]' % ('east' if s > 0 else 'west'))
            k.set(x, y + 1, z, 'waxed_weathered_chiseled_copper' if (z - z0) % 6 == 0 else BARS)
            if (z - z0) % 6 == 3:
                k.set(x + s * 2, y, z, 'sea_lantern' if k.rng.random() < 0.6 else 'light_gray_stained_glass')
    for s in (-1, 1):
        edge(15, G1, 29, 47, s)
        edge(16, G2, 29, 49, s)
        edge(10, G3, 29, 44, s)

    def across(z, y, x0, x1, out):
        for x in range(x0, x1 + 1):
            k.set(x, y, z, 'waxed_weathered_cut_copper').set(x, y - 1, z, 'waxed_weathered_cut_copper_stairs[facing=%s,half=top]' % BACK[out])
            k.set(x, y + 1, z, 'waxed_weathered_chiseled_copper' if (x - x0) % 6 == 0 else BARS)
    across(28, G1, CX - 15, CX + 15, 'south')
    across(25, G1, CX - 17, CX + 17, 'north')
    across(44, G3, CX - 10, CX + 10, 'north')
    for z in range(21, 29):
        k.set(CX + 15, G2, z, 'waxed_weathered_cut_copper').set(CX + 15, G2 + 1, z, BARS)
        k.set(CX - 18, G3, z, 'waxed_weathered_cut_copper').set(CX - 18, G3 + 1, z, BARS)
    for x in range(CX + 15, CX + 25):
        k.set(x, G2 + 1, 21, BARS)
    # Struts between the foot of the drum and the first gallery.
    for z in range(32, 48, 5):
        for s in (-1, 1):
            k.fill(CX + s * 15, 8, z, CX + s * 15, G1 - 1, z, DARK).set(CX + s * 16, 8, z + 2, 'sea_lantern' if k.rng.random() < 0.7 else 'light_gray_stained_glass')


def hall_eye(k):
    """The mouth of the last drum is one round window. The control room looks through its lower half and the guests of the house through the upper one."""
    r = 15.5
    for z in range(48, 66):
        for x in range(CX - 16, CX + 17):
            for y in (G1, G2):
                if off(r, x, y) < 0 and not (y == G2 and z < 50):
                    k.soft(x, y, z, FLOORING)
    for x in range(CX - 16, CX + 17):
        for y in range(G1 + 1, 40):
            if off(r, x, y) >= 0:
                continue
            dx = x - CX
            bar = abs(dx) in (5, 10) or y in (G2 - 1, G2, G2 + 1) or off(r, x, y) > -1 or y == G2 + 5 or y == G1 + 5 and abs(dx) > 5
            if bar:
                k.set(x, y, 50, 'white_concrete')
            elif not k.pick(('eye', (dx + 15) // 5, y // 5, x, y), {0: 14, 1: 1}):
                k.set(x, y, 50, k.pick(('eye', (dx + 15) // 5, y // 5), {'light_gray_stained_glass': 2, 'gray_stained_glass': 1, 'glass': 1}))
    for x in range(CX - 15, CX + 16):
        if off(r, x, G1) < 0:
            k.set(x, G1, 48, 'waxed_weathered_cut_copper').set(x, G1 - 1, 48, 'waxed_weathered_cut_copper_stairs[facing=south,half=top]')
    # The pillar the cable comes down on.
    k.fill(CX - 2, FL + 1, 49, CX + 2, G1 - 1, 50, DARK).fill(CX - 1, FL + 1, 49, CX + 1, G1 - 1, 49, 'light_gray_concrete')
    # The wall at the far end.
    for x in range(CX - 16, CX + 17):
        for y in range(1, 36):
            if off(r, x, y) < 0 and not (42 <= x <= 52 and FL < y <= 13):
                a = math.degrees(math.atan2(y - heart(r), x - CX)) % 360
                far = math.hypot(x - CX, y - heart(r))
                ray = abs(a / 22.5 - round(a / 22.5)) * 22.5 * math.pi / 180 * far < 0.5 and far > 5
                ring = abs(far - 10) < 0.5
                k.set(x, y, 65, k.pick(('end', int(a // 22.5), far > 10), LINING))
                k.set(x, y, 66, 'gray_concrete' if ray or ring else k.pick(('back', int(a // 22.5), far > 10), SKIN))


def hall_stairs(k):
    step = 'polished_andesite_stairs'
    # Up from the way in to the balcony on both sides.
    for s, way, z in ((-1, 'west', 24), (1, 'east', 22)):
        k.flight(CX + s * 9, FL + 1, z, way, 9, 3, step)
        for i in range(9):
            k.set(CX + s * (9 + i), FL + 1 + i, 25, 'white_concrete')
            if i < 7:
                k.set(CX + s * (9 + i), FL + 2 + i, 25, BARS)
    # From the balcony to the second gallery, up between the drums in the west.
    k.flight(24, G1 + 1, 21, 'south', 9, 2, step, head=3)
    k.air(24, G2 + 1, 29, 26, G2 + 3, 32).air(25, G2 + 1, 31, 28, G2 + 3, 32)
    k.fill(22, G2, 30, 28, G2, 32, FLOORING)
    # From the second to the third in the east.
    k.flight(69, G2 + 1, 21, 'south', 9, 2, step, head=3)
    k.air(60, G3 + 1, 31, 67, G3 + 3, 32).fill(60, G3, 31, 69, G3, 32, FLOORING)
    k.air(27, G3 + 1, 31, 34, G3 + 3, 32).fill(25, G3, 31, 34, G3, 32, FLOORING)
    # From the ring straight up to the control room, one on each side.
    for s in (-1, 1):
        x0 = CX + s * 7
        k.flight(x0 if s < 0 else CX + 9, FL + 1, 47, 'south', 9, 3, step)
    # Out of the galleries into the control room and the room over it.
    for s in (-1, 1):
        for y, a, b in ((G1, 14, 18), (G2, 13, 17)):
            for dx in range(a, b + 1):
                k.air(CX + s * dx, y + 1, 51, CX + s * dx, y + 3, 51).set(CX + s * dx, y, 51, FLOORING)


def coil(k, r, z0, z1, n, low=FL + 1):
    """A ring of magnets: thick windings of copper on a dark yoke."""
    for x in range(CX - int(r) - 3, CX + int(r) + 4):
        for y in range(low, 60):
            d = off(r, x, y)
            if abs(d) > 1.6:
                continue
            a = math.degrees(math.atan2(y - heart(r), x - CX)) % 360
            t = a * n / 360 % 1
            wound = 0.2 < t < 0.8
            for z in range(z0 - wound, z1 + wound + 1):
                if wound and abs(d) <= 1.5 or not wound and abs(d) <= 0.8 and z0 <= z <= z1:
                    if z in (z0 - 1, z1 + 1) and abs(d) > 0.9:
                        continue
                    k.set(x, y, z, 'waxed_cut_copper' if wound and int(t * 20) % 3 else 'waxed_exposed_copper' if wound else DARK)


def bundle(k, points, r=1.1, stripe='orange_concrete'):
    """Cables tied together, as thick as a man."""
    k.limb([(x, y, z, r) for x, y, z in points], lambda x, y, z: stripe if (x + y * 2 + z) % 5 == 0 else 'gray_concrete' if (x + z) % 3 == 0 else 'black_concrete')


def sag(a, b, drop, n=8):
    return [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n - math.sin(t / n * math.pi) * drop, a[2] + (b[2] - a[2]) * t / n) for t in range(n + 1)]


def hall_machine(k):
    """The dais, the rings of magnets round the ring and the cables that feed them."""
    zc = RZ + 0.5
    for x in range(CX - 8, CX + 9):
        for z in range(RZ - 8, RZ + 10):
            d = math.hypot(x - CX, z - zc)
            if d <= 6.6:
                k.set(x, FL + 1, z, ('yellow_concrete' if int(math.degrees(math.atan2(z - zc, x - CX)) // 15) % 2 else 'black_concrete') if d > 5.7 else FOOT)
            elif d <= 7.6:
                k.set(x, FL + 1, z, 'polished_deepslate_slab[type=bottom]')
    for n in range(12):
        a = math.radians(n * 30 + 15)
        x, z = round(CX + math.cos(a) * 9.4), round(zc + math.sin(a) * 9.4)
        k.set(x, FL, z, 'sea_lantern' if n not in (2, 7, 8, 11) else 'light_gray_stained_glass')
    coil(k, 13.5, 31, 31, 20)
    coil(k, 8.5, 35, 35, 14, low=FL + 1)
    coil(k, 8.5, 44, 44, 14, low=FL + 1)
    for s in (-1, 1):
        bundle(k, sag((CX + s * 19, 21, 33), (CX + s * 9.5, 15, 35), 2.5))
        bundle(k, sag((CX + s * 20, 20, 46), (CX + s * 9.5, 16, 44), 2.5))
        bundle(k, sag((CX + s * 19, 22, 31), (CX + s * 12.5, 23, 31), 1.0), 0.8, 'waxed_weathered_copper')


def hall_bore(k):
    """What the doorway did on the one day it worked: it opened upwards. Everything over it is gone in a clean round hole."""
    for x in range(CX - 7, CX + 8):
        for z in range(RZ - 7, RZ + 9):
            d = math.hypot(x - CX, z - RZ - 0.5)
            for y in range(FL + 10, 60):
                if d <= 5.4:
                    k.set(x, y, z, 'air')
                elif d <= 6.5 and not k.empty(x, y, z) and (off(20.5, x, y) >= -0.5 or k.get(x, y, z) in ('yellow_concrete', 'orange_concrete')):
                    k.set(x, y, z, 'smooth_basalt' if k.rng.random() < 0.8 else 'obsidian')


def hall_doors(k):
    """Ways between the drums and the wings, all with copper round them."""
    for s in (-1, 1):
        for z, x0, x1, h in ((32, 19, 22, 10), (42, 18, 21, 10) if s < 0 else (42, 15, 27, 11), (51, 23, 26, 10)):
            a, b = sorted((side(s, x0), side(s, x1)))
            k.fill(a - 1, FL + 1, z, b + 1, h + 1, z + 1, 'waxed_weathered_cut_copper').air(a, FL + 1, z, b, h, z + 1).fill(a, FL, z, b, FL, z + 1, DARK)
        for r, z0, z1, h in ((25.5, 26, 28, 10), (20.5, 36, 40, 10), (15.5, 57, 60, 10)):
            for z in range(z0 - 1, z1 + 2):
                for y in range(FL + 1, h + 2):
                    for x in range(CX):
                        if 0 <= off(r, x, y) < 2:
                            k.set(side(s, x), y, z, 'waxed_weathered_cut_copper' if z in (z0 - 1, z1 + 1) or y == h + 1 else 'air')


def small_ring(k, x, y, z, n, block, stairs):
    """A ring n across that stands in the plane of z, with its low west corner at x, y."""
    for i in range(n):
        for j in range(n):
            if (i in (0, n - 1)) != (j in (0, n - 1)):
                k.set(x + i, y + j, z, block)
            elif i in (0, n - 1):
                k.set(x + i, y + j, z, '%s[facing=%s,half=%s]' % (stairs, 'west' if i else 'east', 'bottom' if j else 'top'))


def hall_foyer(k):
    """Where visitors were counted. The town on the table is finished, the coats are still behind the counter."""
    # The counter in the west.
    k.fill(42, FL + 1, 25, 42, FL + 1, 28, 'smooth_quartz').fill(42, FL + 2, 25, 42, FL + 2, 28, 'smooth_quartz_slab[type=bottom]').set(41, FL + 1, 28, 'smooth_quartz').set(41, FL + 2, 28, 'smooth_quartz_slab[type=bottom]')
    k.set(42, FL + 2, 26, 'bell[attachment=floor,facing=east]').set(42, FL + 2, 28, 'potted_fern')
    k.chair(40, FL + 1, 26, 'east', 'waxed_weathered_cut_copper_stairs').set(40, FL + 1, 27, 'orange_carpet')
    for i, cloth in enumerate(('gray_wool', 'orange_wool', 'white_wool')):
        k.set(38, FL + 1, 26 + i, 'dark_oak_fence').set(38, FL + 2, 26 + i, cloth if i != 1 else 'dark_oak_fence')
    # The town on the table: the avenue, the square, the hall at its end.
    k.fill(52, FL + 1, 25, 56, FL + 1, 28, 'light_gray_concrete')
    for z in range(25, 29):
        for x in range(52, 57):
            k.set(x, FL + 2, z, 'gray_carpet' if x == 54 else {'smooth_quartz_slab[type=bottom]': 3, 'stone_button[face=floor,facing=north]': 1, 'waxed_weathered_cut_copper_slab[type=bottom]': 1, 'white_candle[candles=3,lit=false]': 1, 'light_weighted_pressure_plate': 1})
    k.set(54, FL + 2, 28, 'waxed_copper_trapdoor[facing=north,half=bottom,open=true]').set(52, FL + 2, 25, 'waxed_lightning_rod[facing=up]').set(56, FL + 2, 25, 'waxed_lightning_rod[facing=up]')
    # Ropes that kept visitors on the white stones.
    for s in (-1, 1):
        for i, z in enumerate((29, 32)):
            if (s, i) != (1, 1):
                k.set(CX + s * 5, FL + 1, z, 'waxed_weathered_lightning_rod[facing=up]')
        if s < 0:
            k.fill(CX + s * 5, FL + 1, 30, CX + s * 5, FL + 1, 31, 'waxed_weathered_copper_chain[axis=z]')
        else:
            k.set(CX + 6, FL + 1, 31, 'waxed_weathered_lightning_rod[facing=east]')
    # Lights under the balcony and two boards that say where to go with a colour only.
    for x in range(CX - 15, CX + 16, 5):
        k.set(x, G1, 26, 'sea_lantern' if k.rng.random() < 0.6 else 'light_gray_stained_glass')
    for s in (-1, 1):
        k.fill(CX + s * 10, 11, 26, CX + s * 10, 12, 28, 'orange_concrete' if s < 0 else 'waxed_oxidized_copper')


def hall_show(k):
    """The west wing: all the rings that came before. Each one was a success and each one took something with it."""
    y = FL + 1
    # The first was as big as a plate. The table went with it.
    k.fill(20, y, 19, 22, y, 21, 'white_concrete')
    for x, z in ((20, 19), (22, 19), (20, 21), (22, 21)):
        k.set(x, y + 1, z, 'dark_oak_fence')
    k.set(21, y + 1, 20, 'waxed_copper_trapdoor[facing=west,half=bottom,open=true]').set(21, y, 22, 'orange_candle[candles=1,lit=false]')
    # The second took half a chair.
    k.fill(20, y, 24, 22, y, 24, 'white_concrete')
    small_ring(k, 20, y + 1, 24, 3, 'waxed_exposed_cut_copper', 'waxed_exposed_cut_copper_stairs')
    k.set(19, y, 24, 'orange_candle[candles=2,lit=false]')
    # The third took a round piece of the wall.
    k.fill(10, y, 29, 16, y, 30, 'white_concrete').fill(11, y, 28, 15, y, 28, 'smooth_quartz_slab[type=bottom]')
    small_ring(k, 11, y + 1, 30, 5, 'waxed_weathered_cut_copper', 'waxed_weathered_cut_copper_stairs')
    for x in range(11, 16):
        for yy in range(y + 1, y + 6):
            if math.hypot(x - 13, yy - y - 3) < 1.6:
                k.air(x, yy, 31, x, yy, 33)
    k.set(16, y, 28, 'orange_candle[candles=3,lit=false]')
    k.note(17, y, 26, 'Our rings so far', 'One. Four centimetres. A full success. If anybody finds the table, please tell us.', 'Two. Thirty centimetres. A full success. Do not sit on the chair.',
           'Three. One metre. A full success. The hole in the wall is part of the exhibition.', 'Four. Seven metres. Straight ahead under the lights. We have moved the furniture.', facing='north')
    k.bench(9, y, 24, 'east', 3, 'smooth_quartz_stairs')
    k.planter(8, 20, 9, 22, y, things={'fern': 2, OLIVE: 2, 'azalea': 1}, bare=0.0)
    for x, z in ((10, 25), (18, 21), (18, 29), (23, 23)):
        k.pendant(x, 11, z, 'waxed_weathered_copper_lantern[hanging=true]' if k.rng.random() < 0.7 else 'waxed_oxidized_copper_bulb[lit=false]')


def hall_feast(k):
    """The east wing: what they had put out for the guests. The cake is a ring as well and somebody could not wait."""
    y = FL + 1
    e = lambda x: side(1, x)
    for x in range(10, 17):
        for z in range(26, 32):
            d = math.hypot(x - 13, z - 28.5)
            if d < 3:
                k.set(e(x), y, z, 'white_concrete')
    for n, (dx, dz) in enumerate(((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))):
        if n != 1:
            k.set(e(13) + dx, y + 1, 28 + dz, 'cake[bites=%d]' % (3 if n == 2 else 0))
    k.set(e(13), y + 1, 28, 'orange_candle[candles=4,lit=false]')
    # The buffet.
    for z in range(19, 25):
        k.set(e(24), y, z, 'smooth_quartz_slab[type=top]' if z not in (19, 24) else 'smooth_quartz')
        k.set(e(24), y + 1, z, ('decorated_pot', 'light_weighted_pressure_plate', 'heavy_weighted_pressure_plate', 'flower_pot', 'white_candle[candles=3,lit=false]', 'decorated_pot')[z - 19])
    for x, z, top in ((20, 20, 'flower_pot'), (21, 24, 'heavy_weighted_pressure_plate'), (18, 26, 'flower_pot')):
        k.set(e(x), y, z, 'iron_bars').set(e(x), y + 1, z, 'smooth_quartz_slab[type=bottom]')
        if top is None:
            k.set(e(x), y + 1, z, 'white_carpet')
    k.chair(e(20), y, 21, 'north', 'smooth_quartz_stairs').set(e(22), y, 22, 'smooth_quartz_stairs[facing=east,half=top]')
    # The orange carpet, still down.
    for z in range(24, 27):
        for x in range(13, 16):
            if k.rng.random() < 0.85:
                k.soft(e(x), y, z, 'orange_carpet')
    for x in range(16, 25):
        for z in (27, 28):
            if k.rng.random() < 0.8:
                k.soft(e(x), y, z, 'orange_carpet')
    # Three cameras on legs, waiting for somebody to come down the carpet.
    k.planter(e(9), 19, e(8), 23, y, things={'fern': 2, OLIVE: 2, 'azalea': 1}, bare=0.0)
    for x, z, way in ((10, 25, 'west'), (18, 23, 'north'), (18, 31, 'south')):
        k.soft(e(x), y, z, 'dark_oak_fence').set(e(x), y + 1, z, 'observer[facing=%s]' % way)
    for x, z in ((10, 26), (18, 21), (18, 29), (22, 22)):
        k.pendant(e(x), 11, z, 'waxed_weathered_copper_lantern[hanging=true]' if k.rng.random() < 0.6 else 'waxed_oxidized_copper_bulb[lit=false]')
    # Paper that was going to be thrown.
    k.scatter(e(25), 24, e(9), 31, y, {'white_carpet': 1, 'orange_carpet': 1}, 0.04)


def hall_stores(k):
    """The west wing goes on: spare pieces of the ring in their racks, then the room where people got into their suits."""
    y = FL + 1
    for z0 in (34, 39):
        for z in (z0, z0 + 2):
            k.fill(15, y, z, 15, y + 5, z, DARK).fill(17, y, z, 17, y + 4, z, DARK)
        for yy in (y, y + 3):
            k.fill(15, yy, z0, 17, yy, z0 + 2, 'polished_deepslate_slab[type=top]')
            if (z0, yy) != (34, y + 3):
                k.fill(16, yy + 1, z0, 16, yy + 1, z0 + 2, OX).set(16, yy + 2, z0 + 1, WE if z0 == 39 else OX)
    k.fill(18, 13, 38, 29, 13, 38, 'waxed_weathered_cut_copper')
    k.fill(24, 11, 38, 24, 12, 38, 'iron_chain[axis=y]').set(24, 10, 38, 'heavy_core').fill(23, 9, 38, 25, 9, 38, OX)
    k.crates(25, y, 34, 7, spread=2, kinds=('barrel[facing=up]', 'spruce_planks', 'composter', 'barrel[facing=south]', 'hay_block'))
    k.set(23, y, 34, 'hay_block[axis=y]').set(23, y, 35, 'spruce_slab[type=bottom]')
    k.loot(27, y, 35, 'south', kind='barrel')
    for x, z in ((20, 35), (26, 40)):
        k.pendant(x, 11, z, 'waxed_weathered_copper_lantern[hanging=true]')
    # Suits.
    k.lockers(28, y, 44, 'south', 6, gone=0.35)
    k.lockers(14, y, 50, 'north', 7, gone=0.25)
    k.bench(17, y, 47, 'north', 5, 'polished_deepslate_stairs')
    for x in (15, 16, 17):
        k.soft(x, y + 1, 44, 'white_wall_banner[facing=south]' if x != 16 else 'orange_wall_banner[facing=south]')
    k.fill(25, FL, 48, 28, FL, 50, GRATE)
    for x in (25, 27):
        k.set(x, y + 3, 50, 'waxed_weathered_copper_trapdoor[facing=north,half=top,open=false]').set(x + 1, y, 50, 'moss_carpet')
    k.fill(24, y, 49, 24, y + 2, 50, 'light_gray_stained_glass').set(18, y, 46, 'white_carpet').set(20, y, 48, 'orange_carpet')
    k.pendant(20, 11, 47, 'waxed_weathered_copper_lantern[hanging=true]')


def hall_power(k):
    """The east wing goes on: the room that fed the ring, with a tank through its roof."""
    y = FL + 1
    k.tank(77, 37, y, 13, 2.6, 'white_concrete', band='waxed_weathered_cut_copper', every=5)
    for yy in range(y, y + 13):
        k.disc(77, yy, 37, 1.6, 'packed_ice')
    k.fill(74, y, 36, 74, y + 1, 38, DARK).set(74, y + 1, 37, 'waxed_copper_bulb[lit=true]').set(73, y, 37, 'air')
    k.pipe([(74, y, 39), (72, y, 39)], 'waxed_oxidized_copper')
    # Two rows of cabinets on the wall in the south, coils beside the bed and copper bars over it.
    k.racks(66, y, 50, 'north', 9, 4, live=0.2)
    k.coil(80, 48, y, y + 4, dead=False).coil(66, 45, y, y + 5)
    k.coil(66, 47, y, y + 5)
    for dz in (44, 46):
        k.fill(67, 14, dz, 77, 14, dz, 'waxed_cut_copper')
        for x in (70, 74, 77):
            k.fill(x, 15, dz, x, 15, dz, 'white_glazed_terracotta[facing=north]')
        for yy in range(12, 14):
            k.set(77, yy, dz, 'waxed_copper_bars')
    k.limb([(77, 8, 47.5, 0.8), (74, 7.6, 48, 0.8), (70, 7.6, 47, 0.8), (67, 9, 44, 0.8), (66, 12, 44, 0.8)], lambda x, yy, z: 'orange_concrete' if (x + z) % 4 == 0 else 'black_concrete')
    k.fill(80, y, 44, 80, y + 1, 46, 'gray_concrete').set(80, y + 1, 45, 'waxed_copper_bulb[lit=true]')
    k.console(72, y, 35, 'south', 3)
    for x, z in ((68, 36), (72, 41), (72, 45), (79, 42)):
        k.pendant(x, 12, z, 'waxed_weathered_copper_lantern[hanging=true]')


def hall_pumps(k):
    """Two more tanks at the back. One of them burst and the cold has not left the room since."""
    y = FL + 1
    for z in (56, 62):
        k.tank(70, z, y, 11, 2.4, 'white_concrete', band='waxed_weathered_cut_copper', every=5)
        for yy in range(y, y + 11):
            k.disc(70, yy, z, 1.6, 'packed_ice')
    for x in range(61, 76):
        for z in range(53, 65):
            d = math.hypot(x - 67, (z - 61) * 0.9)
            if d < 7 and k.noise(x, z, 0.5, 7) + d / 5 < 1.0:
                if k.empty(x, y, z) and not k.empty(x, FL, z):
                    k.set(x, FL, z, {'packed_ice': 3, 'blue_ice': 1, 'snow_block': 2})
                    if d > 2.4 and k.get(x, FL, z) == 'snow_block' and k.rng.random() < 0.8:
                        k.set(x, y, z, 'snow[layers=%d]' % k.rng.randint(1, 3))
    for x, yy, z in ((68, y, 61), (68, y + 1, 61), (68, y, 62), (68, y + 1, 62), (68, y + 2, 62), (68, y, 63), (67, y, 62)):
        k.set(x, yy, z, {'packed_ice': 2, 'blue_ice': 1})
    k.set(67, y, 63, 'snow_block').set(66, FL, 62, 'snow_block').set(66, y, 62, 'snow[layers=5]').set(67, y, 62, 'snow_block').set(67, y + 1, 62, 'snow[layers=3]')
    k.pipe([(70, y + 2, 59), (64, y + 2, 59)], 'waxed_oxidized_copper').pipe([(65, y, 54), (65, y + 4, 54), (72, y + 4, 54)], 'waxed_oxidized_copper')
    for z in (54, 56):
        k.set(66, y, z, 'polished_deepslate').set(66, y + 1, z, 'waxed_copper_bulb[lit=%s]' % ('true' if z == 54 else 'false')).set(67, y, z, 'piston[facing=west]')
    k.pendant(65, 11, 57, 'waxed_weathered_copper_lantern[hanging=true]')


def hall_archive(k):
    """The paper of the whole firm. The roof let the rain in and now something else lives off it."""
    y = FL + 1
    for x in (22, 25, 28):
        k.shelves(x, y, 54 if x < 28 else 55, 'west' if x != 25 else 'east', 1, 4)
        for z in range(54, 63 - (x == 22) * 3):
            for h in range(4 - (x == 22)):
                t = k.rng.random()
                k.set(x, y + h, z, 'bookshelf' if t < 0.62 else 'chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_2_occupied=true]' if t < 0.8 else 'barrel[facing=east]' if t < 0.9 else 'moss_block' if h < 2 else 'air')
    for x in range(20, 34):
        for z in range(53, 65):
            if k.noise(x, z, 0.4, 5) > -0.1 and k.empty(x, y, z) and not k.empty(x, FL, z):
                k.set(x, FL, z, 'moss_block')
                t = k.rng.random()
                if t < 0.45:
                    k.set(x, y, z, {'short_grass': 4, 'fern': 3, 'moss_carpet': 3, 'azalea': 1})
    k.table(30, y, 62, 2, 2, 'dark_oak', things=('white_carpet',)).set(31, y + 1, 63, 'candle[candles=2,lit=true]').chair(30, y, 61, 'south', 'dark_oak_stairs')
    k.loot(23, y, 63, 'east', kind='chest')
    k.pendant(27, 11, 58, 'waxed_weathered_copper_lantern[hanging=true]')


def hall_under(k):
    """Under the control room: the way in for everything that did not come up the front steps."""
    y = FL + 1
    for z in range(51, 65):
        for x in range(CX - 13, CX + 14):
            if off(15.5, x, FL) < 0:
                k.set(x, FL, z, ('yellow_concrete' if z // 2 % 2 else 'black_concrete') if abs(x - CX) == 5 else k.pick((x // 3, z // 3), PLATES))
    for x in (CX - 3, CX + 3):
        for z in range(51, 65, 4):
            k.set(x, G1, z, 'sea_lantern' if (x + z) % 3 else 'light_gray_stained_glass')
    # Cable trays under the ceiling.
    for x in (CX - 6, CX + 6):
        k.fill(x, G1 - 1, 51, x, G1 - 1, 64, GRATE)
        for z in range(51, 65):
            if z % 7:
                k.set(x, G1 - 2, z, 'orange_concrete' if z % 6 == 0 else 'black_concrete')
    # What came in last: four long crates for the missing pieces. All four are open and full of straw.
    for x, z in ((38, 58), (38, 62), (55, 61)):
        for i in range(3):
            k.set(x + i, y, z, 'spruce_planks').set(x + i, y, z + 1, 'spruce_planks').set(x + i, y + 1, z, 'hay_block[axis=x]' if i % 2 else 'spruce_trapdoor[facing=south,half=bottom,open=true]').set(x + i, y + 1, z + 1, 'hay_block[axis=x]' if (i + x) % 3 else 'spruce_trapdoor[facing=north,half=bottom,open=true]')


def hall_control(k):
    """The room behind the eye. A winding of the magnets came in through the glass while they were counting."""
    y = G1 + 1
    r = 15.5
    for z in range(51, 65):
        for x in range(CX - 16, CX + 17):
            if off(r, x, G1) < 0 and not k.empty(x, G1, z) and not (52 <= z <= 53 and 45 <= x <= 49):
                k.set(x, G1, z, DARK if abs(x - CX) in (4, 10) or z == 57 else k.pick((x // 3, z // 3), {'smooth_stone': 3, 'light_gray_concrete': 1}))
    # Low desks on both sides of the big one.
    for x in (41, 42, 43, 51, 52, 53):
        k.set(x, y, 52, 'smooth_quartz' if x not in (41, 53) else 'light_gray_concrete').set(x, y, 53, 'waxed_weathered_cut_copper_stairs[facing=north]')
        k.set(x, y + 1, 52, {'black_stained_glass': 3, 'waxed_copper_bulb[lit=true]': 1, 'observer[facing=north]': 1, 'waxed_copper_bulb[lit=false]': 1})
    for x in (42, 52):
        k.chair(x, y, 55, 'north', 'smooth_quartz_stairs')
    # The second row, where the numbers were read out and the winding that lies in it.
    for x in range(39, 57):
        if 52 <= x <= 55:
            continue
        k.set(x, y, 58, 'smooth_quartz_slab[type=top]' if (x - 39) % 4 else 'smooth_quartz')
        k.set(x, y + 1, 58, {'black_stained_glass': 3, 'air': 3, 'flower_pot': 1, 'white_candle[candles=1,lit=false]': 1, 'heavy_weighted_pressure_plate': 1, 'lever[face=floor,facing=north]': 1})
        if (x - 39) % 4 == 2:
            k.chair(x, y, 60, 'north', 'waxed_weathered_cut_copper_stairs')
    k.set(47, y + 1, 58, 'cake[bites=2]')
    for x in range(52, 56):
        for yy in range(y, y + 3):
            for z in range(58, 62):
                d = math.dist((x, yy, z), (53.6, y + 0.8, 59.6))
                if d < 1.9:
                    k.set(x, yy, z, 'waxed_cut_copper' if (x + yy) % 3 else 'waxed_exposed_copper')
    k.set(51, G1, 58, 'cobbled_deepslate').set(53, G1, 57, 'tuff').set(54, G1, 57, 'cobbled_deepslate').set(56, G1, 60, 'tuff').set(51, y, 60, 'smooth_quartz_stairs[facing=west,half=top]').set(56, y, 58, 'smooth_quartz_slab[type=bottom]')
    for x in range(48, 60):
        for yy in range(y + 1, y + 7):
            if math.hypot(x - 53, yy - y - 3.5) < 2.2 and off(r, x, yy) < -1:
                k.set(x, yy, 50, 'air')
    # The board on the back wall: a lamp for every piece of the ring. One of them never came on.
    k.fill(41, y, 65, 53, y + 6, 65, 'black_concrete')
    for n, piece in enumerate(PIECES, 1):
        for u, v in piece:
            k.set(CX - u, y + 3 + v, 65, 'waxed_copper_bulb[lit=%s]' % ('false' if n == 2 else 'true'))
    k.set(CX, y + 3, 65, 'orange_concrete')
    for x in (41, 42, 43, 51, 52, 53):
        for yy in range(y + 1, y + 6, 2):
            k.set(x, yy, 65, {'waxed_weathered_copper_bulb[lit=true]': 1, 'gray_concrete': 3, 'waxed_oxidized_copper_bulb[lit=false]': 2})
    # Cabinets in the west, the chairman's box in the east with a button that was never wired to anything.
    k.racks(33, y, 57, 'east', 4, 4, live=0.2)
    k.fill(58, y, 58, 58, y + 3, 62, 'light_gray_stained_glass').fill(58, y, 62, 62, y + 3, 62, 'light_gray_stained_glass').fill(58, y, 58, 58, y + 4, 58, 'white_concrete').fill(58, y, 62, 58, y + 4, 62, 'white_concrete').air(58, y, 59, 58, y + 2, 60)
    k.set(60, y, 61, 'white_wool').set(60, y, 60, 'waxed_weathered_cut_copper_stairs[facing=south]').set(60, y, 58, 'smooth_quartz').set(60, y + 1, 58, 'crimson_button[face=floor,facing=north]').set(61, y, 61, 'potted_fern')
    # Two blinds that stuck half way.
    k.fill(42, y + 5, 51, 46, y + 6, 51, 'white_wool').fill(37, y + 4, 51, 41, y + 6, 51, 'light_gray_wool')
    for x, z in ((41, 56), (53, 56), (47, 61), (36, 57), (59, 56)):
        k.set(x, G2, z, 'sea_lantern' if (x + z) % 3 else 'light_gray_stained_glass')
    # Up to the room over it.
    k.flight(33, y, 63, 'east', 9, 2, 'polished_andesite_stairs')
    k.fill(36, G2 + 1, 62, 41, G2 + 1, 62, BARS).fill(36, G2 + 1, 63, 36, G2 + 1, 64, BARS)
    k.note(47, y, 60, 'Count, last day', 'Ten. All lamps on but one. We were told that is normal.', 'Six. The chairman asks if he may press the button. He may. It is not connected.',
           'Two. Something came through the window. Nobody is hurt. We carry on.', 'Zero. It opened. It opened upwards. Full success. Please leave by the front and do not run on the steps.', facing='south')


def hall_lounge(k):
    """Over the control room under the round roof: where the guests stood with a glass in their hand."""
    y = G2 + 1
    r = 15.5
    for z in range(51, 65):
        for x in range(CX - 14, CX + 15):
            if off(r, x, y) < 0 and not k.empty(x, G2, z):
                d = math.hypot(x - CX, z - 57)
                k.set(x, G2, z, 'polished_calcite' if d < 3.6 else 'waxed_weathered_cut_copper' if d < 4.6 else k.pick((x // 3, z // 3), {'white_concrete': 3, 'polished_calcite': 1}))
    for x in range(36, 59):
        if (x - 36) % 6 < 3 and not 44 < x < 50:
            k.chair(x, y, 53, 'north', 'waxed_weathered_cut_copper_stairs')
        elif (x - 36) % 6 == 4 and not 44 < x < 50:
            k.set(x, y, 53, 'smooth_quartz').set(x, y + 1, 53, {'flower_pot': 2, 'orange_candle[candles=2,lit=false]': 1})
    # The lamp over the middle is a ring too. One of its chains let go.
    for x in range(CX - 4, CX + 5):
        for z in range(53, 62):
            d = math.hypot(x - CX, z - 57)
            if 2.5 <= d < 3.6:
                yy = y + 4 - (1 if x > CX + 1 else 0)
                k.set(x, yy, z, 'sea_lantern' if (x + z) % 3 == 0 and x <= CX + 1 else 'waxed_weathered_cut_copper')
    for x, z in ((CX - 3, 57), (CX, 54), (CX, 60)):
        for yy in range(y + 5, 40):
            if not k.empty(x, yy, z):
                break
            k.set(x, yy, z, 'iron_chain[axis=y]')
    k.fill(CX + 3, y + 6, 57, CX + 3, y + 7, 57, 'iron_chain[axis=y]')
    # The bar.
    for z in range(56, 62):
        k.set(56, y, z, 'dark_oak_planks' if z % 2 else 'stripped_dark_oak_log[axis=y]').set(56, y + 1, z, 'smooth_quartz_slab[type=bottom]')
        k.set(59, y, z, 'barrel[facing=west]' if z % 3 else 'dark_oak_planks')
        k.set(59, y + 1, z, {'brewing_stand': 1, 'decorated_pot': 1, 'white_candle[candles=4,lit=false]': 1, 'orange_candle[candles=3,lit=false]': 1})
    for z in (57, 59, 60):
        k.set(54, y, z, 'polished_deepslate_wall')
    k.loot(58, y, 62, 'west', kind='chest')
    # A piano with its lid open.
    k.fill(37, y, 58, 37, y, 60, 'dark_oak_planks').fill(38, y, 58, 38, y, 60, 'dark_oak_stairs[facing=west,half=top]').fill(37, y + 1, 58, 37, y + 1, 60, 'dark_oak_trapdoor[facing=west,half=bottom,open=true]').chair(40, y, 59, 'west', 'dark_oak_stairs')
    for x, z in ((46, 62), (49, 63)):
        k.set(x, y, z, 'white_concrete').set(x, y + 1, z, OLIVE)


def hall_galleries(k):
    """Seats on the first gallery, instruments on the second and tools on the third."""
    y = G1 + 1
    for x in range(CX - 14, CX + 15):
        if abs(x - CX) > 1:
            k.soft(x, y, 27, 'smooth_quartz_stairs[facing=north]')
    for s in (-1, 1):
        way = 'west' if s > 0 else 'east'
        for z in range(31, 47):
            if z % 5 < 3:
                k.set(CX + s * 19, y, z, 'smooth_quartz_stairs[facing=%s]' % BACK[way])
            elif z % 5 == 3:
                k.set(CX + s * 19, y, z, 'white_concrete').set(CX + s * 19, y + 1, z, 'potted_fern')
        # The second.
        y2 = G2 + 1
        for z in range(31, 47):
            t = (z + (s > 0) * 2) % 7
            if t < 4:
                k.set(CX + s * 19, y2, z, DARK).set(CX + s * 19, y2 + 1, z, {'black_stained_glass': 3, 'waxed_copper_bulb[lit=true]': 1, 'observer[facing=%s]' % way: 1, 'waxed_weathered_copper_bulb[lit=false]': 1})
                k.set(CX + s * 18, y2, z, 'deepslate_tile_stairs[facing=%s]' % BACK[way])
            elif t == 5:
                k.set(CX + s * 19, y2, z, 'barrel[facing=up]')
        # The third.
        y3 = G3 + 1
        for z, block in ((30, 'smithing_table'), (31, 'barrel[facing=up]'), (34, 'waxed_weathered_copper_grate'), (35, 'heavy_core'), (41, 'crafting_table'), (42, 'orange_concrete')):
            if off(20.5, CX + s * 15, y3) < 0 and k.empty(CX + s * 15, y3, z):
                k.soft(CX + s * 15, y3, z, block)
        k.fill(CX + s * 11, y3 + 3, 30, CX + s * 11, y3 + 3, 48, 'waxed_weathered_cut_copper')
        for z in (30, 48):
            k.fill(CX + s * 12, y3 + 3, z, CX + s * 14, y3 + 3, z, 'waxed_weathered_cut_copper')
    # The crane that ran over the ring. The middle of its bridge went up with the roof.
    for x in range(CX - 11, CX + 12):
        for z in (37, 41):
            k.set(x, G3 + 5, z, 'yellow_concrete' if (x // 2) % 2 else 'orange_concrete')
        if x % 3 == 0:
            k.fill(x, G3 + 5, 38, x, G3 + 5, 40, GRATE)
    k.fill(CX - 9, G3 + 3, 38, CX - 7, G3 + 4, 40, 'waxed_weathered_cut_copper').fill(CX - 8, G3 - 8, 39, CX - 8, G3 + 2, 39, 'iron_chain[axis=y]').set(CX - 8, G3 - 9, 39, 'heavy_core')


def hall_belly(k):
    """Under the floor the middle drum goes on. The foot of the ring stands there in the water that has found its way in."""
    r = 20.5
    for z in range(29, 53):
        for x in range(CX - 13, CX + 14):
            for y in range(1, FL):
                if off(r, x, y) >= 0:
                    continue
                dx = abs(x - CX)
                if y == 1:
                    k.set(x, y, z, GRATE if dx in (3, 4) else 'water[level=0]' if dx < 3 else 'polished_tuff')
                elif y == 2 and dx >= 5 and off(r, x, 1) >= 0:
                    if off(r, x, 2) > -1.5:
                        k.set(x, y, z, 'polished_tuff_slab[type=bottom]' if dx == 5 else 'polished_tuff')
    # What carries the ring.
    k.fill(CX - 2, 1, 36, CX + 2, FL - 1, 43, 'light_gray_concrete').fill(CX - 2, 3, 36, CX + 2, 3, 43, 'waxed_weathered_cut_copper')
    for z in (36, 43):
        k.fill(CX - 2, 1, z, CX + 2, FL - 1, z, DARK).fill(CX - 1, 2, z, CX + 1, FL - 1, z, 'waxed_cut_copper')
    # Pipes, lamps that still burn and a bed somebody made here later.
    for s in (-1, 1):
        k.pipe([(CX + s * 8, 5, 29), (CX + s * 8, 5, 51)], 'waxed_oxidized_copper' if s > 0 else 'waxed_weathered_copper', joint='waxed_weathered_cut_copper', every=6)
    for z, s in ((32, -1), (40, 1), (48, -1)):
        k.set(CX + s * 5, 5, z, 'waxed_weathered_copper_lantern[hanging=true]')
    if k.empty(CX + 6, 3, 31) and not k.empty(CX + 6, 2, 31) and not k.empty(CX + 6, 2, 30):
        k.bed(CX + 6, 3, 31, 'north', 'white')
    if not k.empty(CX + 5, 2, 33):
        k.set(CX + 5, 3, 33, 'campfire[lit=false]')
    k.loot(CX - 6, 3, 30, 'east', kind='chest')
    # The way out at the back.
    k.fill(CX - 3, 0, 53, CX + 3, FL - 1, 66, LINING).air(CX - 2, 1, 53, CX + 2, 4, 66)
    k.fill(CX - 2, 0, 53, CX + 2, 0, 66, 'smooth_stone').fill(CX, 0, 53, CX, 0, 66, GRATE)
    for z in range(55, 66, 5):
        k.fill(CX - 2, 4, z, CX - 2, 4, z, 'waxed_weathered_cut_copper').fill(CX + 2, 4, z, CX + 2, 4, z, 'waxed_weathered_cut_copper').set(CX, 5, z, 'sea_lantern')
    k.fill(CX - 2, 1, 66, CX - 1, 4, 66, 'iron_bars').fill(CX - 2, 4, 66, CX + 2, 4, 66, 'iron_bars').set(CX + 2, 1, 65, 'iron_bars').set(CX + 2, 2, 65, 'iron_bars')
    # A sill keeps the water where it is.
    k.fill(CX - 2, 1, 52, CX + 2, 1, 52, 'polished_tuff')
    # A ladder up to the hall.
    k.fill(42, 2, 46, 42, FL - 1, 46, DARK)
    k.ladder(43, 46, 2, FL, 'east')


def hall_climb(k):
    """From the third gallery out onto the great ring, up inside it and down to its open end."""
    y0 = heart(GREAT)
    inside = lambda x, y, m=1.5: abs(math.hypot(x - CX, y - y0) - GREAT) <= m
    # Out of the glass.
    k.fill(24, G3, 19, 28, G3, 21, 'smooth_stone')
    k.fill(25, G3 + 1, 19, 28, G3 + 4, 20, 'white_concrete').air(26, G3 + 1, 18, 27, G3 + 3, 21)
    for z in range(13, 20):
        for x in range(23, 30):
            k.set(x, G3, z, GRATE if x not in (23, 29) and z != 13 else 'waxed_weathered_cut_copper')
            if (x == 29 or z == 13) and k.empty(x, G3 + 1, z):
                k.set(x, G3 + 1, z, BARS)
    for z in (13, 17):
        for i in range(4):
            k.set(24 + i, G3 - 1, z, 'waxed_weathered_cut_copper_stairs[facing=west,half=top]')
    k.air(23, G3 + 1, 14, 24, G3 + 3, 16)
    for x in range(16, 24):
        for y in range(G3, G3 + 4):
            for z in (14, 15, 16):
                if y == G3 and inside(x, y):
                    k.set(x, y, z, GRATE)
                elif y > G3 and y < G3 + 3 and x > 20 and math.hypot(x - CX, y - y0) - GREAT < 0:
                    k.set(x, y, z, 'air')
    # Rungs on the front wall where it is steep, steps where it is not.
    low = {}
    for x in range(16, 60):
        ys = [y for y in range(G3 + 1, 60) if inside(x, y)]
        if ys:
            low[x] = min(ys)
    for x in range(17, 30):
        for y in range(G3 + 1, 49):
            if inside(x, y) and k.empty(x, y, 14) and (x < 28 or y < low[28] + 3):
                k.set(x, y, 14, 'ladder[facing=south]')
    for x in range(27, 59):
        for z in (14, 15, 16):
            if low.get(x + 1, 0) > low.get(x, 99) and x < CX:
                k.set(x, low[x], z, 'polished_deepslate_stairs[facing=east]')
            elif low.get(x - 1, 0) > low.get(x, 99) and x > CX:
                k.set(x, low[x], z, 'polished_deepslate_stairs[facing=west]')
    for x in range(30, 57, 6):
        top = max(y for y in range(40, 60) if inside(x, y))
        k.set(x, top + 1, 15, 'sea_lantern' if x % 12 else 'light_gray_stained_glass')
    # Out on top, for the view.
    k.ladder(CX, 14, low[CX], 57 - 1, 'south')
    k.set(17, 21, 17, 'light_gray_concrete').set(77, 21, 17, 'light_gray_concrete')
    for x in range(CX - 7, CX + 8):
        for z in (13, 17):
            if k.empty(x, 57, z) and not k.empty(x, 56, z):
                k.set(x, 57, z, BARS)
    k.fill(CX + 4, 57, 15, CX + 4, 58, 15, 'waxed_weathered_lightning_rod[facing=up]').set(CX + 4, 59, 15, 'waxed_copper_bulb[lit=true]')
    # The end, where the next piece would begin.
    for z in (14, 16):
        if k.empty(58, low[58], z):
            k.soft(58, low[58] + 1, z, BARS)
    k.loot(56, low[56] + (1 if not k.empty(56, low[56], 16) else 0), 16, 'west', table='best')


def hall_years(k):
    """All the years since: moss where the rain comes in, green on the steps and vines from every edge."""
    for x in range(CX - 14, CX + 15):
        for z in range(29, 51):
            d = math.hypot(x - CX, z - RZ - 0.5)
            if 8.6 < d < 13.5 and k.noise(x, z, 0.4, 21) > -0.15 and k.empty(x, FL + 1, z) and k.get(x, FL, z) in PLATES:
                k.set(x, FL, z, GREEN if d < 12 else 'moss_block')
                if k.rng.random() < 0.5 and k.get(x, FL, z) != 'rooted_dirt':
                    k.set(x, FL + 1, z, {'short_grass': 4, 'fern': 4, 'moss_carpet': 3, 'azalea': 1, 'firefly_bush': 1})
    for i in range(FL + 1):
        for x in range(CX - 11, CX + 12):
            for z in range(1, 18):
                if k.get(x, i, z) == 'smooth_stone' and k.empty(x, i + 1, z) and k.rng.random() < 0.10 + 0.25 * (abs(x - CX) > 8):
                    k.set(x, i, z, 'moss_block' if k.rng.random() < 0.6 else 'andesite')
                    if k.rng.random() < 0.35:
                        k.set(x, i + 1, z, {'moss_carpet': 2, 'short_grass': 2, 'fern': 1})
    k.vines(9)


# the gate

# The middle and the radius of the circle the gatehouse is cut with. The wheel fits under it when it is closed. Then the wheel where it stands and its radius.
GX, GY, GR = 35, 13.5, 14.5
WX, WR = 55, 13.2


def gate():
    """lab_city_gate: a wave of white plates that breaks over the road and the copper wheel that is rolled under it to shut the city."""
    k = City('lab_city_gate', (71, 34, 27), WHY_GATE)
    gate_yard(k)
    gate_wave(k)
    gate_beam(k)
    gate_wheel(k)
    gate_engine(k)
    gate_rooms(k)
    gate_keeper(k)
    k.vines(8, 0.3)
    k.avenue(GX, 0, 26, zebra=(1, 2, 3))
    for z in range(10, 17):
        k.set(30, 0, z, DARK).set(40, 0, z, DARK)
        for x in range(31, 40):
            k.set(x, 0, z, DARK if z in (10, 16) else 'gray_concrete' if (x % 3) else 'waxed_weathered_cut_copper')
    k.ways_in((35, 1, 0), (35, 1, 26), (14, 1, 3))
    return k


WHY_GATE = ('LORE: the gatehouse of a lab city, a campus MFLUX left in one afternoon. PURPOSE: the way into the city along the avenue. READS: a wave of white plates that rises beside the road and breaks over it, cut '
            'underneath with the circle of a copper wheel as high as a house and that wheel standing beside the road where it can be rolled under the wave to shut the city. It never was. The keeper has his room in the '
            'hub and it is level only while the gate is shut. PLACE: x 31 to 39 is the carriageway and stays free up to y 8. The fence of the city meets it at z 13 on both sides.')


def wave(x, y):
    """Where a cell lies in the wave: how far from the middle of the closed wheel, how far the wave reaches there and at which angle, nought in the west and ninety over the road."""
    dx, dy = GX - x, y - GY
    r, a = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
    return r, 19 + (90 - a) / 90 * 13 if a > 0 else 32 / max(0.2, math.cos(math.radians(a))), a


def gate_wave(k):
    for x in range(1, 37):
        for y in range(0, 34):
            r, reach, a = wave(x, y)
            if not GR <= r <= reach + (1 if y < 2 else 0) or x > 36 or a > 92 or y < GY and x > 30:
                continue
            back = round(3 * max(0.0, a) / 90)
            z0, z1 = 4 + back, 22 - back
            share = (r - GR) / max(1.0, reach - GR)
            near, far = r < GR + 1.3, (r > reach - 1.3 if y > GY else x <= 4)
            seam = abs(a / 10 - round(a / 10)) * 10 * math.pi / 180 * r < 0.5
            for z in range(z0, z1 + 1):
                deep = min(z - z0, z1 - z)
                if y == 0:
                    k.set(x, y, z, FOOT if deep == 0 or far else 'polished_calcite' if (x // 3 + z // 3) % 2 else 'white_concrete')
                elif near:
                    glass = y in (14, 15, 16) and 8 <= z <= 18 or y in (8, 9) and 11 <= z <= 15 or y in (20, 21) and 11 <= z <= 15
                    k.set(x, y, z, 'black_concrete' if z in (9, 17) and not glass else k.pick(('low', y // 3, z // 4), PANES) if glass else 'waxed_weathered_copper' if seam else k.pick(('under', int(a // 10), z // 5), PATINA))
                elif far:
                    if 12 <= z <= 14 and y > 7:
                        k.set(x, y, z, 'white_concrete' if seam else k.pick(('spine', int(a // 10), z), PANES))
                    elif deep == 0:
                        k.set(x, y, z, k.pick(('rim', int(a // 6)), PATINA))
                    else:
                        k.set(x, y, z, 'gray_concrete' if z in (8, 18) or seam and r < reach - 0.4 else k.pick(('back', int(a // 10), z // 5), SKIN))
                elif deep < 2:
                    ray = abs(a / 9 - round(a / 9)) * 9 * math.pi / 180 * r < 0.55
                    if y == 1:
                        block = FOOT if deep == 0 else 'light_gray_concrete'
                    elif y < 6:
                        block = ('white_concrete' if x % 5 == 3 else None) if deep == 0 else 'light_gray_concrete' if x % 5 == 3 else k.pick((x // 5, z), PANES)
                    elif y in (6, 12):
                        block = 'white_concrete'
                    elif y < 12:
                        block = ('gray_concrete' if (x - 5) % 6 == 5 and deep else k.pick(('fascia', x // 6, z, y // 4), SKIN)) if deep == 0 or (x - 5) % 6 != 5 else 'gray_concrete'
                    elif share < 0.24 or 0.62 < share < 0.72:
                        block = 'white_concrete' if deep == 0 or share < 0.24 else 'light_gray_concrete'
                    elif share <= 0.62:
                        block = 'white_concrete' if ray else 'waxed_weathered_cut_copper' if y == 18 and deep else None if deep == 0 else k.pick(('sweep', int(a // 9), z), PANES)
                    else:
                        block = 'light_gray_concrete' if ray and deep == 0 else k.pick(('top', int(a // 9), share > 0.86, z), SKIN)
                    if block:
                        k.set(x, y, z, block)
    # Piers up its back.
    for z in (5, 9, 17, 21):
        for y in range(0, 16):
            k.set(2 if y < 14 else 3, y, z, FOOT if y == 0 else 'white_concrete')
        k.set(1, 0, z, FOOT).set(1, 1, z, 'polished_deepslate_stairs[facing=east,half=bottom]')
    # The name over the door and the door.
    k.letters(22, 7, 3, 'north', 'GATE', deep=1)
    for z in (4, 5):
        k.air(13, 1, z, 17, 4, z).fill(12, 1, z, 12, 5, z, 'white_concrete').fill(18, 1, z, 18, 5, z, 'white_concrete').fill(13, 5, z, 17, 5, z, 'white_concrete')
    k.fill(13, 1, 5, 13, 4, 5, 'light_gray_stained_glass').fill(17, 1, 5, 17, 4, 5, 'light_gray_stained_glass').fill(11, 6, 2, 19, 6, 3, 'waxed_weathered_cut_copper')
    for x in (11, 19):
        k.fill(x, 1, 2, x, 5, 2, 'waxed_weathered_copper_chain[axis=y]')


def gate_beam(k):
    """The tip of the wave runs on as the beam that keeps the wheel upright. The name of the firm stands on it, much too large."""
    for x in range(36, 71):
        for z in range(8, 19):
            edge = z in (8, 18)
            k.set(x, 28, z, 'waxed_weathered_cut_copper' if edge or x == 70 else GRATE if 11 <= z <= 15 else 'smooth_stone')
        for z in (8, 9, 17, 18):
            k.set(x, 25, z, 'waxed_weathered_cut_copper' if z in (8, 18) else DARK)
            for y in (26, 27):
                if z in (9, 17):
                    k.set(x, y, z, 'light_gray_concrete')
                elif (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    k.set(x, y, z, 'white_concrete')
        k.set(x, 29, 18, 'waxed_weathered_chiseled_copper' if x % 6 == 0 else BARS)
        if x % 6 == 2:
            k.set(x, 28, 10, 'sea_lantern' if x % 4 else 'light_gray_stained_glass')
    k.fill(70, 29, 9, 70, 29, 17, BARS)
    wide = k.letters(65, 29, 8, 'north', 'MFLUX', deep=1)
    for x in range(36, 71):
        if k.empty(x, 29, 8):
            k.set(x, 29, 8, BARS)
        if 65 - wide < x <= 65 and (x + 1) % 5 == 0 and k.empty(x, 30, 9):
            k.fill(x, 29, 9, x, 30, 9, DARK)
    # The cup that holds the wheel from the east.
    for x in range(44, 71):
        for y in range(0, 26):
            d = math.hypot(x - WX, y - GY)
            if d < 13.9 or x < WX and y > 2 or x < 60 and y > 6:
                continue
            for z in (6, 7, 8, 18, 19, 20):
                out = z in (6, 20)
                rib = d < 15.1 or x == 70 or y == 0
                if out and not (rib or (x + y) % 5 == 0 and y < 22):
                    continue
                k.set(x, y, z, FOOT if y == 0 else 'waxed_weathered_cut_copper' if d < 15.1 else 'white_concrete' if out else k.pick((x // 4, y // 4, z), CAST))


def gate_wheel(k):
    """Seven thick, with a tooth every nine degrees. Eight plates on each face, one of them orange and a room in the hub."""
    for x in range(WX - 14, WX + 15):
        for y in range(0, 28):
            d = math.hypot(x - WX, y - GY)
            if d > WR:
                continue
            a = math.degrees(math.atan2(y - GY, x - WX)) % 360
            eighth, seam = int((a + 22.5) // 45) % 8, abs(((a + 22.5) % 45 + 22.5) % 45 - 22.5) * math.pi / 180 * d < 0.6
            for z in range(9, 18):
                face = z in (10, 16)
                if z in (9, 17):
                    if 5.9 < d <= 6.9 or 10.9 < d <= 11.9 and int(a // 9) % 2 == 0:
                        k.set(x, y, z, 'waxed_weathered_cut_copper' if d < 7 else 'waxed_oxidized_cut_copper')
                elif d > 12.1:
                    if int(a // 4.5) % 2 or 12 <= z <= 14:
                        k.set(x, y, z, 'waxed_weathered_cut_copper' if int(a // 4.5) % 2 else DARK)
                elif d > 10.6:
                    k.set(x, y, z, k.pick(('wheel', int(a // 9)), PATINA))
                elif d > 6.9:
                    if not face:
                        k.set(x, y, z, 'gray_concrete' if seam else 'light_gray_concrete' if eighth != 1 else 'orange_concrete')
                    elif not (seam or 7.9 < d < 9.6 and abs((a + 22.5) % 45 - 22.5) < 11):
                        k.set(x, y, z, 'orange_concrete' if eighth == 1 else k.pick(('plate', eighth, z), {'white_concrete': 5, 'polished_calcite': 1}))
                elif d > 5.9:
                    k.set(x, y, z, 'waxed_weathered_cut_copper')
                elif face:
                    k.set(x, y, z, 'waxed_weathered_copper' if abs(x - WX) < 0.6 or abs(y - GY) < 0.6 else k.pick(('hub', x > WX, y > GY, z), PANES))
    for n in range(8):
        a = math.radians(n * 45)
        x, y = round(WX + math.cos(a) * 9), round(GY + math.sin(a) * 9)
        for z in (11, 15):
            k.set(x, y, z, 'sea_lantern' if n in (0, 3, 4, 6) else 'light_gray_stained_glass')
    # The rail it runs on, with a slot for every tooth.
    for x in range(20, 71):
        for z in range(10, 17):
            if k.empty(x, 0, z) or x > 43:
                k.set(x, 0, z, DARK if z in (10, 16) or x % 3 else 'waxed_weathered_cut_copper')


def gate_engine(k):
    """A small gear against the big one and the shed with the engine that would turn it."""
    for x in range(63, 71):
        for y in range(1, 8):
            d = math.hypot(x - 67, y - 3.6)
            a = math.degrees(math.atan2(y - 3.6, x - 67)) % 360
            if d < 3.2 and math.hypot(x - WX, y - GY) > WR and (d < 2.4 or int(a // 24) % 2):
                k.fill(x, y, 12, x, y, 14, DARK if d < 1 else 'waxed_exposed_cut_copper')
    k.fill(67, 4, 15, 67, 4, 23, 'polished_deepslate')
    for x in range(55, 71):
        for z in range(21, 27):
            k.set(x, 0, z, 'smooth_stone' if x > 55 else 'light_gray_concrete')
            for y in range(1, 8):
                d = math.hypot(y - 0.5, (z - 20.5) * 1.05)
                if x in (55, 70):
                    if d <= 6.4:
                        k.set(x, y, z, 'white_concrete' if d > 5.4 else 'light_gray_concrete')
                elif 5.4 < d <= 6.4:
                    k.set(x, y, z, 'waxed_weathered_cut_copper' if x % 5 == 0 else k.pick((x // 5, y // 2), PANES) if x % 5 in (2, 3) and y < 6 else k.pick(('shed', x // 5), SKIN))
    k.air(55, 1, 22, 55, 3, 23)
    # The engine: a drum of windings between two plates.
    for x in range(61, 66):
        for y in range(1, 6):
            for z in range(21, 24):
                d = math.hypot(x - 63, y - 2.8)
                if d < 2.3:
                    k.set(x, y, z, 'waxed_cut_copper' if z == 22 else DARK)
    k.fill(65, 4, 23, 67, 4, 23, 'polished_deepslate').set(58, 1, 21, 'smithing_table').set(59, 1, 21, 'barrel[facing=up]').set(68, 1, 24, 'waxed_copper_bulb[lit=true]').set(68, 2, 24, 'lever[face=floor,facing=south]')
    k.pendant(60, 4, 22, 'waxed_weathered_copper_lantern[hanging=true]')


def gate_rooms(k):
    """The hall where visitors were written down, the guards over it, the lever over them and the stair up the back of the wave."""
    for y in (6, 12, 18):
        for x in range(4, 24):
            r, reach, a = wave(x, y)
            if r > GR + 1 and r < reach - 1:
                for z in range(6, 21):
                    k.soft(x, y, z, {6: 'smooth_stone', 12: 'polished_andesite', 18: 'smooth_stone'}[y] if (x + z) % 7 else 'light_gray_concrete')
    for x in range(22, 37):
        for z in range(8, 19):
            r, reach, a = wave(x, 28)
            if GR <= r < reach - 1:
                k.set(x, 28, z, k.pick(('tip', x // 3, z // 4), PATINA) if r < GR + 1.3 else 'smooth_stone' if z % 4 else 'light_gray_concrete')
                if r < GR + 1.3:
                    if 9 < z < 17:
                        k.air(x, 29, z, x, 30, z)
    st = 'polished_andesite_stairs'
    for x, y, z, way, n in ((6, 1, 19, 'east', 6), (13, 7, 19, 'east', 6), (18, 13, 17, 'west', 6), (14, 19, 19, 'east', 10)):
        k.flight(x, y, z, way, n, 2, st, head=3)
    k.fill(8, 7, 18, 11, 7, 18, BARS).fill(7, 7, 18, 7, 7, 20, BARS).fill(15, 13, 18, 18, 13, 18, BARS).fill(14, 13, 18, 14, 13, 20, BARS).fill(13, 19, 15, 17, 19, 15, BARS).fill(17, 19, 16, 17, 19, 17, BARS)
    # Out at the tip of the wave.
    k.air(36, 29, 11, 37, 31, 15)
    for y in (29, 30, 31, 32):
        for z in range(8, 19):
            if (z in (10, 16) or y == 32) and k.empty(36, y, z) and wave(36, y)[0] < 19:
                k.set(36, y, z, 'white_concrete')
    # The hall.
    k.fill(20, 1, 8, 20, 1, 12, 'smooth_quartz').fill(20, 2, 8, 20, 2, 12, 'smooth_quartz_slab[type=bottom]').air(20, 2, 10, 20, 2, 10).fill(21, 1, 8, 22, 1, 8, 'smooth_quartz')
    k.note(20, 2, 10, 'Visitors, last book', 'Please write down your name, the time you came and the time you left.', 'Two hundred and twelve names on the last page. All of them have a time of coming.',
           'Under time of leaving somebody has written: all of us, about ten past four, no queue.', facing='west')
    k.set(20, 2, 12, 'bell[attachment=floor,facing=west]').chair(22, 1, 10, 'west', 'waxed_weathered_cut_copper_stairs')
    # A ring to walk through that tells whether somebody carries something. It has never said yes.
    for y in range(1, 6):
        for z in range(7, 12):
            d = math.hypot(y - 2.6, z - 9)
            if 1.9 < d < 2.9:
                k.set(16, y, z, 'waxed_cut_copper' if (y + z) % 2 else 'waxed_exposed_copper')
    k.set(16, 5, 9, 'waxed_copper_bulb[lit=true]')
    k.fill(16, 1, 13, 16, 1, 17, BARS).fill(16, 1, 6, 16, 1, 6, BARS)
    k.bench(6, 1, 8, 'east', 5, 'smooth_quartz_stairs').planter(6, 14, 8, 16, 1, things={OLIVE: 2, 'azalea': 1, 'fern': 1}, bare=0.0)
    small = ((-1, 2), (0, 2), (1, 2), (2, 1), (2, 0), (2, -1), (1, -2), (0, -2), (-1, -2), (-2, -1), (-2, 0), (-2, 1))
    for n, (u, v) in enumerate(small):
        k.set(5, 3 + v, 11 + u, 'waxed_cut_copper' if n != 3 else 'waxed_oxidized_cut_copper')
    # What visitors left behind, on two shelves.
    for i, z in enumerate(range(14, 19)):
        k.soft(21, 1, z, 'spruce_slab[type=top]').soft(21, 2, z, ('orange_wool', 'decorated_pot', 'white_wool', 'flower_pot', 'black_wool')[i])
    k.loot(18, 1, 20, 'north', kind='barrel')
    for x, z in ((10, 10), (10, 16), (19, 15)):
        k.set(x, 6, z, 'sea_lantern')
    # The guards: two beds, lockers, a table with a game of cards that went on without them.
    k.lockers(12, 7, 6, 'south', 5, gone=0.2)
    for z in (9, 12):
        k.bed(6, 7, z, 'west', 'white')
        k.set(6, 7, z + 1, 'barrel[facing=up]')
    k.table(12, 7, 11, 3, 2, 'spruce', things=('white_carpet', 'flower_pot', 'candle[candles=1,lit=false]')).chair(11, 7, 11, 'east').chair(15, 7, 12, 'west').set(13, 7, 14, 'spruce_stairs[facing=south,half=top]')
    k.racks(18, 7, 8, 'south', 4, 3, live=0.3)
    k.set(10, 12, 12, 'sea_lantern').set(16, 12, 12, 'sea_lantern')
    k.fill(18, 9, 11, 18, 9, 15, 'white_wool').soft(17, 7, 15, 'smooth_quartz_slab[type=top]').soft(17, 7, 14, 'smooth_quartz_slab[type=top]').soft(17, 8, 15, 'flower_pot').chair(16, 7, 14, 'east')
    for i, z in enumerate(range(7, 12)):
        if i in (1, 3):
            k.soft(17, 7, z, 'dark_oak_fence')
    # The lever, a chair with a view of the road and a cup.
    for z in range(9, 18):
        k.soft(19, 13, z, 'smooth_quartz_slab[type=top]' if z not in (9, 17) else 'smooth_quartz')
    k.set(19, 14, 13, 'lever[face=floor,facing=east]').set(19, 14, 11, 'waxed_copper_bulb[lit=true]').set(19, 14, 12, 'waxed_copper_bulb[lit=false]').set(19, 14, 15, 'flower_pot').chair(17, 13, 13, 'east', 'waxed_weathered_cut_copper_stairs')
    k.board(15, 14, 5, 'south', 4).soft(12, 13, 7, 'waxed_lightning_rod[facing=up]').soft(12, 14, 7, 'orange_wool').soft(13, 14, 7, 'orange_wool')
    k.shelves(6, 13, 9, 'east', 5, 3)
    k.rug(9, 9, 14, 14, 13, 'gray', 'orange')
    k.loot(6, 13, 16, 'east', kind='chest')
    for x in (9, 14):
        k.set(x, 18, 12, 'sea_lantern')
    # Under the roof: a kitchen for two.
    k.fill(8, 19, 8, 8, 19, 12, 'smooth_quartz').set(8, 20, 8, 'potted_fern').set(8, 19, 10, 'smoker[facing=east]').set(8, 19, 12, 'water_cauldron[level=2]').set(8, 20, 11, 'cake[bites=5]')
    k.table(12, 19, 9, 2, 2, 'dark_oak', things=('flower_pot',)).chair(11, 19, 9, 'east', 'dark_oak_stairs').chair(14, 19, 10, 'west', 'dark_oak_stairs')
    k.pendant(13, 22, 10, 'waxed_weathered_copper_lantern[hanging=true]').pendant(17, 24, 13, 'waxed_weathered_copper_lantern[hanging=true]')


def gate_keeper(k):
    """The room in the hub. It was drawn for a shut gate, so its floor is a wall and all that was screwed down is still there. The rest lies at the bottom."""
    for y in range(6, 22):
        for z in range(11, 16):
            for x in (49, 50, 60, 61):
                if math.hypot(x - WX, y - GY) <= 5.9:
                    k.set(x, y, z, 'dark_oak_planks' if x == 50 and (y + z) % 2 else 'spruce_planks' if x == 50 else 'white_concrete' if x >= 60 else 'light_gray_concrete')
    # Rug, desk, bed and shelf stand out of what was the floor. The lamp hangs sideways.
    k.fill(50, 12, 12, 50, 15, 14, 'orange_wool').fill(50, 13, 13, 50, 14, 13, 'white_wool')
    k.fill(51, 16, 12, 51, 16, 12, 'stripped_dark_oak_log[axis=x]').fill(51, 16, 14, 51, 16, 14, 'stripped_dark_oak_log[axis=x]').fill(52, 15, 11, 52, 17, 15, 'dark_oak_planks').set(53, 16, 14, 'waxed_copper_bulb[lit=false]')
    k.set(51, 13, 14, 'stripped_dark_oak_log[axis=x]').set(52, 13, 14, 'dark_oak_trapdoor[facing=east,half=bottom,open=true]').set(52, 12, 14, 'dark_oak_trapdoor[facing=east,half=bottom,open=true]')
    k.fill(51, 9, 11, 51, 11, 12, 'white_wool').fill(51, 11, 11, 51, 11, 12, 'orange_wool').fill(51, 9, 15, 53, 10, 15, 'bookshelf')
    k.fill(58, 13, 14, 59, 13, 14, 'iron_chain[axis=x]').set(57, 13, 14, 'waxed_copper_bulb[lit=true]')
    for x, y, z, block in ((54, 8, 12, 'bookshelf'), (55, 8, 14, 'dark_oak_stairs[facing=east,half=top]'), (56, 8, 12, 'decorated_pot'), (53, 8, 13, 'white_carpet'), (57, 8, 11, 'brown_wool'), (55, 8, 11, 'cobweb')):
        k.soft(x, y, z, block)
    # The way down from the beam.
    k.air(59, 10, 13, 59, 28, 13)
    k.ladder(59, 13, 10, 28, 'west')
    k.air(58, 10, 13, 58, 12, 13)
    k.note(56, 8, 13, 'From the keeper', 'My room is level when the gate is shut. The gate has never been shut.', 'I have asked for a chair that turns. They sent me a second desk. It is on the wall as well.',
           'If it is ever shut, please knock first. I will need a moment to come down.', facing='north')
    k.loot(54, 8, 15, 'north', table='best')


def gate_yard(k):
    """What grows and stands on both sides of the road and the end of the fence."""
    for x in range(0, 28):
        for z in range(0, 27):
            if 12 <= x <= 18 and z < 5 or k.noise(x, z, 0.2, 2) > -0.1 and (z < 5 or z > 21):
                k.set(x, 0, z, {'light_gray_concrete': 4, 'polished_andesite': 1, 'andesite': 1} if 11 <= x <= 19 else GREEN)
    for x in range(43, 71):
        for z in range(0, 27):
            if k.noise(x, z, 0.2, 4) > -0.25:
                k.set(x, 0, z, GREEN if k.noise(x, z, 0.3, 5) > -0.3 else {'light_gray_concrete': 3, 'andesite': 1})
    for x in range(0, 3):
        k.set(x, 0, 13, 'light_gray_concrete').set(x, 1, 13, 'light_gray_concrete').fill(x, 2, 13, x, 4, 13, 'tuff' if x % 4 == 0 else BARS)
    k.planter(4, 0, 9, 2, 1, h=1, things={'fern': 3, OLIVE: 2, 'azalea': 1, 'short_grass': 2}, bare=0.1).planter(21, 0, 26, 2, 1, h=1, things={'fern': 3, OLIVE: 2, 'short_grass': 3}, bare=0.2)
    # Bicycles nobody came back for.
    for i, x in enumerate((44, 46, 48)):
        k.set(x, 1, 2, 'iron_bars').set(x, 1, 1, 'waxed_weathered_copper_trapdoor[facing=east,half=bottom,open=true]').set(x, 1, 3, 'waxed_weathered_copper_trapdoor[facing=east,half=bottom,open=true]')
    # The booth for those who leave and the arms of the barrier. They stand up.
    for x in range(43, 48):
        for z in range(20, 25):
            d = math.hypot(x - 45, z - 22)
            if d < 2.6:
                k.set(x, 0, z, 'smooth_stone')
                if d > 1.6:
                    for y in range(1, 5):
                        k.set(x, y, z, 'white_concrete' if y in (1, 4) else 'light_gray_stained_glass')
                k.set(x, 5, z, 'waxed_weathered_cut_copper')
                if d < 1.6:
                    k.set(x, 6, z, 'waxed_weathered_cut_copper_slab[type=bottom]')
    k.air(43, 1, 22, 43, 2, 22).set(45, 1, 23, 'smooth_quartz_slab[type=top]').set(46, 1, 22, 'waxed_weathered_cut_copper_stairs[facing=east]').set(45, 4, 22, 'waxed_weathered_copper_lantern[hanging=true]')
    for x, z in ((29, 2), (41, 24)):
        k.fill(x, 1, z, x, 2, z, 'light_gray_concrete')
        for y in range(3, 10):
            k.set(x, y, z, 'orange_concrete' if y % 2 else 'white_concrete')


# the square

# The middle of the globe in the west and its radius. The other one stands as far from the road in the east.
SX, SY, SZ, SR = 13, 18, 22, 11


def square():
    """lab_city_square: a globe and its copy. The west half of the square was built. The east half was copied from it in one afternoon and it shows."""
    k = City('lab_city_square', (71, 37, 45), WHY_SQUARE)
    square_half(k)
    square_copy(k)
    square_ground(k)
    square_arch(k)
    square_inside(k)
    square_words(k)
    k.vines(9, 0.25, on=('white_concrete', 'waxed_weathered_cut_copper'))
    untrap(k, 'light_blue_stained_glass', lambda x, y, z: x > 42 and y > 8)
    k.ways_in((35, 1, 0), (35, 1, 44), (21, 2, 22))
    return k


WHY_SQUARE = ('LORE: the square in the middle of a lab city MFLUX left in one afternoon. The firm copied worlds and this is where it showed that off. PURPOSE: the middle of the walk to the ring hall. READS: two globes '
              'eleven across from the middle joined by an arch over the road. The west half of the square is the original. The east half is a copy of it that was stopped half way: slices of the globe have slid, the colour '
              'runs out towards the top, then only the ribs are left, the water came out hard, a tree stands on its head and the door was never cut, so the only way in leads over the arch. PLACE: x 31 to 39 stays '
              'free from end to end.')

FLIP = {'facing=east': 'facing=west', 'facing=west': 'facing=east', 'hinge=left': 'hinge=right', 'hinge=right': 'hinge=left'}


def flip(block):
    """A block as a mirror shows it when left and right change places."""
    for a, b in FLIP.items():
        if a in block:
            return block.replace(a, b)
    return block


def globe_at(k, x, y, z):
    """What the skin of the globe is made of at a cell or None where there is no skin. The second value says whether it is a rib."""
    d = math.dist((x, y, z), (SX, SY, SZ))
    if not SR - 1.05 <= d < SR + 0.15:
        return None, False
    lat, lon = math.degrees(math.asin(max(-1, min(1, (y - SY) / d)))), math.degrees(math.atan2(z - SZ, x - SX))
    rib = abs(lon / 45 - round(lon / 45)) * 45 * math.pi / 180 * math.cos(math.radians(lat)) * d < 0.55
    if abs(y - SY) < 0.6:
        return 'waxed_weathered_cut_copper', True
    if rib or lat > 74:
        return 'white_concrete', True
    if abs(lat) > 60:
        return k.pick(('ice', x // 2, z // 2), {'polished_calcite': 2, 'white_stained_glass': 1}), False
    n = k.noise(x * 1.0 + y * 0.8, z * 1.0 - y * 0.7, 0.23, 12)
    if n > 0.12:
        return 'moss_block' if n > 0.42 else 'waxed_weathered_copper' if n > 0.2 else 'waxed_exposed_copper', False
    return k.pick(('sea', x // 3, y // 3, z // 3), {'light_blue_stained_glass': 5, 'cyan_stained_glass': 1}), False


def square_half(k):
    # The basin with the foot of the globe in it.
    for x in range(0, 28):
        for z in range(SZ - 13, SZ + 14):
            r = math.hypot(x - SX, z - SZ)
            if r <= 6.6:
                k.set(x, 0, z, FOOT).set(x, 1, z, 'polished_calcite' if (x + z) % 2 else 'white_concrete')
                for y in range(2, 9):
                    a = math.degrees(math.atan2(z - SZ, x - SX)) % 360
                    if r > 5.5:
                        k.set(x, y, z, 'waxed_weathered_cut_copper' if y in (2, 8) else 'gray_concrete' if abs(a / 30 - round(a / 30)) * 30 * math.pi / 180 * r < 0.4 else k.pick(('foot', int(a // 30), y // 4), SKIN))
                    elif y == 7:
                        k.set(x, y, z, 'smooth_stone')
            elif r <= 11:
                k.set(x, 0, z, 'waxed_oxidized_cut_copper' if (x + z) % 5 else 'prismarine_bricks').set(x, 1, z, 'water[level=0]')
            elif r <= 12.5:
                k.set(x, 0, z, 'light_gray_concrete').set(x, 1, z, 'white_concrete' if r > 11.7 or r < 11.4 else 'light_gray_concrete')
    # The bridge to the door.
    k.fill(19, 1, 20, 26, 1, 24, 'smooth_stone').fill(27, 1, 20, 27, 1, 24, 'polished_andesite_stairs[facing=west]')
    for z in (20, 24):
        for x in range(20, 27):
            k.set(x, 2, z, 'waxed_weathered_chiseled_copper' if x in (20, 26) else BARS)
    k.fill(19, 2, 20, 19, 6, 24, 'waxed_weathered_cut_copper').air(18, 2, 21, 19, 5, 23).fill(20, 6, 19, 20, 6, 25, 'waxed_weathered_cut_copper_slab[type=top]')
    # The globe.
    for x in range(SX - 12, SX + 13):
        for y in range(SY - 12, SY + 13):
            for z in range(SZ - 12, SZ + 13):
                block, _ = globe_at(k, x, y, z)
                if block and (y > 8 or math.hypot(x - SX, z - SZ) > 6.6):
                    k.set(x, y, z, block)
    # A ring round its waist, a little too large, on eight arms.
    for x in range(SX - 14, SX + 15):
        for z in range(SZ - 14, SZ + 15):
            r = math.hypot(x - SX, z - SZ)
            if 11.2 < r <= 13.3 and x >= 0:
                k.set(x, SY, z, 'waxed_exposed_cut_copper_slab[type=top]')
            a = math.degrees(math.atan2(z - SZ, x - SX))
            if 11 < r <= 12.1 and abs(a / 45 - round(a / 45)) * 45 * math.pi / 180 * r < 0.55 and x >= 0:
                k.set(x, SY, z, 'waxed_weathered_cut_copper')
    # Trees in planters, a kiosk with two tables, benches and lamps.
    for z0 in (1, 38):
        k.planter(21, z0, 25, z0 + 4, 0, h=2, things={'fern': 3, 'short_grass': 4, 'oxeye_daisy': 1}, bare=0.3)
        k.tree(23, 2, z0 + 2, 8, 'birch_log', 'azalea_leaves[persistent=true]', 3)
    for x in range(3, 11):
        for z in range(36, 45):
            r = math.hypot(x - 7, z - 40)
            if r <= 3.4:
                k.set(x, 0, z, 'smooth_stone')
                if r > 2.4:
                    for y in range(1, 5):
                        k.set(x, y, z, 'white_concrete' if y in (1, 4) else 'orange_concrete' if (x + z) % 2 and y == 3 else 'light_gray_stained_glass')
                k.set(x, 5, z, 'waxed_weathered_cut_copper' if r > 2.4 else 'smooth_stone')
                if r <= 2.4:
                    k.set(x, 6, z, 'waxed_weathered_cut_copper' if r < 1.5 else 'waxed_weathered_cut_copper_slab[type=bottom]')
    k.set(7, 7, 40, 'waxed_weathered_lightning_rod[facing=up]')
    k.air(9, 2, 39, 10, 3, 41).fill(10, 1, 39, 10, 1, 41, 'smooth_quartz').air(7, 1, 37, 7, 2, 37).fill(11, 4, 38, 11, 4, 42, 'orange_wool').fill(12, 4, 38, 12, 4, 42, 'white_wool')
    k.set(6, 1, 41, 'smoker[facing=north]').set(8, 2, 42, 'flower_pot').set(7, 4, 40, 'waxed_weathered_copper_lantern[hanging=true]')
    for x, z in ((15, 40), (16, 43)):
        k.set(x, 1, z, 'iron_bars').set(x, 2, z, 'smooth_quartz_slab[type=bottom]').chair(x - 1, 1, z, 'east', 'smooth_quartz_stairs').chair(x + 1, 1, z, 'west', 'smooth_quartz_stairs')
    for x, z, way, n in ((24, 11, 'east', 3), (24, 31, 'east', 3), (3, 7, 'south', 3)):
        k.bench(x, 1, z, way, n, 'smooth_quartz_stairs')
    for x, z in ((26, 9), (26, 35), (2, 10), (2, 34)):
        post(k, x, 1, z, 4)


def square_copy(k):
    """Runs over the west half cell by cell and sets it down in the east, with everything that goes wrong when a copy is stopped half way."""
    slid = {14: (2, 0), 15: (2, 0), 16: (2, 1), 19: (-1, -2), 20: (-1, -2), 21: (0, 2)}
    for (x, y, z), role in sorted(k.b.grid.items()):
        if x > 27 or role is None or role == 'air':
            continue
        block = k.b.palette[role].split(':', 1)[1]
        r = math.hypot(x - SX, z - SZ)
        at = [70 - x, y, z]
        if r < 14 and y > 8:
            a = math.atan2(z - SZ, x - SX)
            stop = 21.5 + 2.2 * math.sin(a * 3 + 1) + k.rng.random()
            _, rib = globe_at(k, x, y, z)
            if y > stop and not rib and y != SY:
                continue
            if y > 26 and r > 2 and rib and k.rng.random() < 0.15:
                continue
            if 'blue' in block or 'cyan' in block:
                block = block if y < 16 else 'light_gray_stained_glass' if y < 20 else 'glass'
            elif not rib and y > 18 and ('copper' in block or 'moss' in block):
                block = {'moss_block': 'light_gray_concrete', 'waxed_weathered_copper': 'white_concrete'}.get(block, 'smooth_stone')
            dx, dz = slid.get(y, (0, 0))
            at[0] += dx
            at[2] += dz
        elif block.startswith('water'):
            block = 'packed_ice' if (x * 7 + z) % 11 else 'blue_ice'
        elif 'leaves' in block and z < 10 or 'birch_log' in block and z < 10:
            at[1] = 14 - y
            if at[1] < 2:
                continue
        elif block.startswith('smooth_quartz_stairs') and k.rng.random() < 0.4:
            block = 'smooth_quartz_stairs[facing=%s,half=%s]' % (k.rng.choice(sorted(DIRS)), k.rng.choice(('top', 'bottom')))
        elif x < 12 and z > 35 and y > 0 and k.rng.random() < 0.08:
            at[1] += 1
        if 43 <= at[0] < 71 and 0 <= at[2] < 45:
            k.set(at[0], at[1], at[2], flip(block))
    # The door is there. Nobody told the machine that a door is a hole.
    k.fill(51, 2, 21, 52, 5, 23, 'white_concrete').fill(51, 2, 22, 51, 5, 22, 'light_gray_concrete').set(50, 3, 23, 'waxed_weathered_lightning_rod[facing=west]')
    # What slid all the way out lies on the hard water.
    for x, y, z, block in ((48, 2, 14, 'moss_block'), (49, 2, 14, 'waxed_weathered_copper'), (48, 2, 15, 'waxed_weathered_copper'), (49, 3, 14, 'white_concrete'), (64, 2, 29, 'white_concrete'), (65, 2, 29, 'light_blue_stained_glass'),
                           (47, 2, 28, 'light_blue_stained_glass'), (47, 2, 29, 'white_concrete')):
        k.set(x, y, z, block)


def square_ground(k):
    """Paving in rings round the middle of the square, worn away at the edges, with the road through it."""
    k.avenue(35, 0, 44, zebra=(8, 9, 10, 34, 35, 36))
    for x in range(71):
        for z in range(45):
            if not k.empty(x, 0, z):
                continue
            d = math.hypot(x - 35, (z - 22) * 1.1)
            edge = min(x, 70 - x, z + 3, 47 - z)
            if edge + 3.2 * k.noise(x, z, 0.35, 6) < 1.6:
                if k.noise(x, z, 0.5, 8) > 0:
                    k.set(x, 0, z, GREEN)
                continue
            line = abs(d % 7 - 3.5) < 0.5
            k.set(x, 0, z, 'white_concrete' if line else 'moss_block' if k.noise(x, z, 0.3, 15) > 0.5 else k.pick((int(d // 7), int(math.degrees(math.atan2(z - 22, x - 35)) // 12)), {'light_gray_concrete': 4, 'polished_andesite': 2, 'smooth_stone': 2}))
            if k.get(x, 0, z) == 'moss_block' and k.empty(x, 1, z) and k.rng.random() < 0.4:
                k.set(x, 1, z, {'short_grass': 4, 'fern': 2, 'moss_carpet': 2})
    # The firm's ring in the middle of the road, laid flat, with a gap where the eighth piece belongs.
    for n, piece in enumerate(PIECES, 1):
        for u, v in piece:
            k.set(35 + u, 0, 22 + v, 'waxed_weathered_cut_copper' if n != 2 else 'gray_concrete')


def crown(x):
    """The height of the arch over the road in a column."""
    return 12 + math.sqrt(max(0.0, 22.6 ** 2 - (x - 35) ** 2))


def square_arch(k):
    """The arch from the pole of one globe to the other. It is a piece of a ring, as everything here is."""
    for x in range(17, 54):
        top = round(crown(x))
        lost = x > 50
        for z in range(19, 26):
            side_ = z in (19, 25)
            if lost and (x + z * 2) % 3 == 0:
                continue
            if side_:
                for y in range(top - 2, top + 1):
                    k.set(x, y, z, 'white_concrete' if y == top or (x % 6 == 0) else 'waxed_weathered_cut_copper')
                if not lost:
                    k.set(x, top + 1, z, 'waxed_weathered_chiseled_copper' if x % 6 == 0 else BARS)
            else:
                k.set(x, top - 1, z, 'waxed_oxidized_cut_copper' if x % 6 else DARK)
                up, down = round(crown(x + 1)) > top, round(crown(x - 1)) > top
                k.set(x, top, z, 'waxed_weathered_cut_copper')
                if up or down:
                    k.set(x, top + 1, z, 'waxed_weathered_cut_copper_stairs[facing=%s]' % ('east' if up else 'west'))
        if x % 6 == 3 and not lost:
            k.set(x, top - 2, 22, 'sea_lantern' if x != 33 else 'light_gray_stained_glass')
            k.set(x, top, 22, 'sea_lantern' if x % 4 else 'waxed_weathered_cut_copper')
    # A round landing on each pole. The one in the east is as finished as the rest of the copy.
    for m in (0, 1):
        for x in range(7, 20):
            for z in range(16, 29):
                d = math.hypot(x - 12.5, z - SZ)
                at = 70 - x if m else x
                if d > 5.3 or m and (d > 4.4 or x > 13 and abs(z - SZ) > 1 or x < 12):
                    continue
                if d <= 4.4 or x > 15 and abs(z - SZ) < 3:
                    k.set(at, SY + SR - 1, z, 'smooth_stone' if (x + z) % 4 else 'light_gray_concrete').air(at, SY + SR, z, at, SY + SR + 1, z)
                else:
                    k.set(at, SY + SR - 1, z, 'waxed_weathered_cut_copper').set(at, SY + SR, z, 'waxed_weathered_chiseled_copper' if (x + z) % 5 == 0 else BARS)


def kitchen(k, f, wrong):
    """Somebody's kitchen, the first room that was ever copied. f turns a column of the west into the one that is meant and wrong says that this is the copy."""
    y = SY - 4
    way = (lambda d: {'east': 'west', 'west': 'east'}.get(d, d)) if wrong else (lambda d: d)
    put = lambda x, yy, z, block: k.set(f(x), yy, z, flip(block) if wrong else block)
    for x in range(14, 21):
        for z in range(18, 27):
            if math.dist((x, y - 1, z), (SX, SY, SZ)) < SR - 1:
                put(x, y - 1, z, 'birch_planks' if not wrong or (x + z) % 4 else 'spruce_planks')
    for x in range(14, 19):
        for yy in range(y, y + 4):
            if math.dist((x, yy, 17), (SX, SY, SZ)) < SR - 0.9:
                put(x, yy, 17, 'white_terracotta')
    if wrong:
        put(16, y + 1, 17, 'white_terracotta')
        put(16, y + 1, 18, 'glass_pane')
        put(15, y + 3, 18, 'glass_pane')
    else:
        put(15, y + 1, 17, 'glass_pane')
        put(16, y + 1, 17, 'glass_pane')
        put(15, y + 2, 17, 'glass_pane')
        put(16, y + 2, 17, 'glass_pane')
    # Stove, sink and cupboard along the wall.
    put(14, y, 18, 'furnace[facing=south]' if not wrong else 'furnace[facing=north]')
    put(17, y, 18, 'water_cauldron[level=3]' if not wrong else 'birch_stairs[facing=south,half=top]')
    put(18, y, 18, 'birch_planks')
    put(18, y + 1, 18, 'flower_pot' if not wrong else 'cauldron')
    # The table with two chairs, a cake and a cup. The copy has three chairs. One stands on the table.
    for z in (22, 23):
        put(17, y, z, 'birch_slab[type=top]')
        put(18, y, z, 'birch_slab[type=top]')
    put(17, y + 1, 22, 'cake[bites=3]' if not wrong else 'birch_stairs[facing=east,half=bottom]')
    if not wrong:
        put(18, y + 1, 23, 'flower_pot')
    put(17, y, 21, 'birch_stairs[facing=north]')
    put(17, y, 24, 'birch_stairs[facing=south]' if not wrong else 'birch_stairs[facing=north,half=top]')
    if wrong:
        put(19, y, 25, 'cake[bites=0]')
        put(19, y + 1, 25, 'white_carpet')
    put(20, y, 24, 'potted_fern' if not wrong else 'oak_leaves[persistent=true]')
    if wrong:
        put(20, y + 1, 24, 'oak_leaves[persistent=true]')
    for x in (15, 16):
        for z in (20, 21):
            put(x, y, z, 'orange_carpet' if not wrong else 'blue_carpet')
    return y


def square_inside(k):
    """The way up through the first globe, the shop in its foot, the kitchen half way and the same kitchen in the second."""
    # The shop. All that is left are small globes.
    for z in (18, 26):
        for x in range(11, 17):
            if math.hypot(x - SX, z - SZ) < 5.3:
                k.set(x, 2, z, 'spruce_slab[type=top]').set(x, 3, z, {'light_blue_stained_glass': 3, 'flower_pot': 1, 'air': 2, 'moss_block': 1}).set(x, 4, z, 'spruce_slab[type=bottom]').set(x, 5, z, {'light_blue_stained_glass': 2, 'air': 3, 'white_carpet': 1})
    k.set(16, 2, 25, 'smooth_quartz').set(16, 3, 25, 'bell[attachment=floor,facing=east]').set(15, 6, 22, 'waxed_weathered_copper_lantern[hanging=true]')
    # The floor half way.
    for x in range(SX - 9, SX + 10):
        for z in range(SZ - 9, SZ + 10):
            if math.dist((x, SY - 5, z), (SX, SY, SZ)) < SR - 1:
                k.set(x, SY - 5, z, 'smooth_stone' if (x + z) % 5 else 'light_gray_concrete')
                k.soft(70 - x, SY - 5, z, 'smooth_stone' if (x + z) % 4 else 'light_gray_concrete')
    k.loot(8, 1, 42, 'north', kind='barrel')
    k.set(62, 1, 42, 'barrel[facing=up]')
    y = kitchen(k, lambda x: x, False)
    k.loot(19, y, 20, 'west', kind='chest')
    k.note(14, y, 26, 'About my kitchen', 'They carried my kitchen here for the show. I said yes because I was promised the copy.', 'I have now seen the copy. I would like to keep this one, please.', facing='north')
    k.spiral(11, SZ, 2, SY + SR - 1, 'smooth_stone_slab', 'white_concrete', r=2, turn=0.25)
    for yy in range(4, 28, 4):
        k.set(11, yy, SZ, 'sea_lantern')
    # The second globe: a post with rungs from the pole down to the kitchen that is almost right.
    x = 57
    y = kitchen(k, lambda c: 70 - c, True)
    k.fill(x, SY - 4, SZ, x, SY + SR - 1, SZ, 'white_concrete')
    for yy in range(SY - 1, 28, 4):
        k.set(x, yy, SZ, 'sea_lantern' if yy != 21 else 'light_gray_stained_glass')
    k.air(x - 1, SY - 4, SZ, x - 1, SY + SR + 1, SZ)
    k.ladder(x - 1, SZ, SY - 4, SY + SR - 1, 'west')
    # Under that kitchen the copy is solid. A room is a hole as well.
    for xx in range(46, 69):
        for z in range(SZ - 11, SZ + 12):
            for yy in range(2, SY - 5):
                if math.hypot(xx - x, z - SZ) < 5.6 and yy < 9 or yy > 7 and math.dist((xx, yy, z), (x, SY, SZ)) < SR - 1:
                    k.set(xx, yy, z, 'white_concrete')
    k.loot(70 - 19, y, 20, 'east', table='best')


def square_words(k):
    """Two names in front of the globes and a stone that explains them."""
    for x0, text, back in ((2, 'ONE', False), (54, 'TWO', True)):
        k.fill(x0, 1, 7, x0 + 14, 1, 8, 'white_concrete').fill(x0, 0, 7, x0 + 14, 0, 8, 'light_gray_concrete')
        at = 0
        for c in text:
            for row, bits in enumerate(FONT[c]):
                for col, bit in enumerate(bits):
                    if bit == '1':
                        k.set(x0 + 1 + at + col if back else x0 + 13 - at - col, 6 - row, 7, 'orange_concrete')
            at += len(FONT[c][0]) + 1
    k.note(29, 1, 13, 'One and two', 'On one side you see a square. On the other side you see the same square. We made it in one afternoon.', 'There are twelve differences. Whoever finds all of them gets a cup.',
           'Correction. There are thirteen.', 'Correction. There are fifty one. We have put the cup away.', facing='north')


# what stands in the street. y 0 is the first layer over the paving, the front looks at the road

COP, SLAB, STEP = 'waxed_weathered_cut_copper', 'waxed_weathered_cut_copper_slab', 'waxed_weathered_cut_copper_stairs'
WHITE = 'smooth_quartz'


def thing(name, wide, high, deep, what):
    return City('lab_city_' + name, (wide, high, deep), 'LORE: a street of a lab city MFLUX left in one afternoon. PURPOSE: the city sets it down along its avenue. READS: %s PLACE: y 0 is the first layer over the paving and '
                'the front looks at the road.' % what)


def lamp():
    """lab_city_lamp: a white pole that bends over the pavement like a piece of a ring, with two lamps in its end."""
    k = thing('lamp', 3, 10, 4, 'a street lamp that still burns, its pole on a dark foot at the back, its arm a bent piece of copper over the pavement.')
    k.set(1, 0, 3, DARK).set(0, 0, 3, 'polished_deepslate_stairs[facing=east]').set(2, 0, 3, 'polished_deepslate_stairs[facing=west]')
    k.set(1, 1, 3, 'white_concrete').set(1, 2, 3, 'orange_concrete').fill(1, 3, 3, 1, 6, 3, 'pale_oak_fence')
    k.set(1, 7, 3, COP).set(1, 7, 2, STEP + '[facing=south,half=top]').set(1, 8, 3, STEP + '[facing=north,half=bottom]').fill(1, 8, 1, 1, 8, 2, COP).set(1, 8, 0, STEP + '[facing=south,half=bottom]')
    k.fill(1, 7, 0, 1, 7, 1, 'waxed_copper_bulb[lit=true]')
    for x, way in ((0, 'east'), (2, 'west')):
        k.fill(x, 7, 0, x, 7, 1, 'waxed_weathered_copper_trapdoor[facing=%s,half=top,open=false]' % BACK[way])
    k.set(1, 9, 2, 'waxed_weathered_lightning_rod[facing=up]')
    return k


def lamp_out():
    """lab_city_lamp_out: the same lamp after something hit it. It has a knee now, the lamp hangs from its cable and the end of the arm lies on the ground."""
    k = thing('lamp_out', 3, 9, 4, 'the same street lamp dead and bent, its head on a cable, the end of its arm on the pavement.')
    k.set(1, 0, 3, DARK).set(2, 0, 3, 'polished_deepslate_stairs[facing=west]').set(0, 0, 3, 'moss_carpet')
    k.set(1, 1, 3, 'white_concrete').set(1, 2, 3, 'orange_concrete').set(1, 3, 3, 'pale_oak_fence')
    k.set(1, 4, 3, STEP + '[facing=east,half=bottom]').set(2, 4, 3, STEP + '[facing=west,half=top]').fill(2, 5, 3, 2, 6, 3, 'pale_oak_fence')
    k.set(2, 7, 3, COP).set(2, 8, 3, STEP + '[facing=north,half=bottom]').set(2, 8, 2, STEP + '[facing=south,half=bottom]').set(2, 7, 2, 'iron_chain[axis=y]').set(2, 6, 2, 'iron_chain[axis=y]')
    k.set(2, 5, 2, 'waxed_oxidized_copper_bulb[lit=false]').set(1, 5, 2, 'waxed_oxidized_copper_trapdoor[facing=west,half=top,open=true]').set(2, 4, 2, 'cave_vines_plant[berries=false]')
    k.set(2, 0, 2, SLAB + '[type=bottom]').set(2, 0, 1, STEP + '[facing=south,half=bottom]').set(2, 0, 0, 'waxed_oxidized_copper_trapdoor[facing=north,half=bottom,open=false]').set(1, 0, 2, 'moss_carpet')
    return k


def seat():
    """lab_city_bench: a white bench with a coat over its back, a cup on its arm and the case somebody was going to come back for."""
    k = thing('bench', 5, 2, 2, 'a white bench and what somebody left on it: a coat, a cup and a case.')
    k.set(0, 0, 1, WHITE + '_stairs[facing=west]').fill(1, 0, 1, 3, 0, 1, WHITE + '_stairs[facing=south]').set(4, 0, 1, WHITE + '_stairs[facing=east]')
    k.set(4, 1, 1, 'flower_pot').set(1, 1, 1, 'orange_carpet').set(3, 0, 0, 'dark_oak_trapdoor[facing=south,half=bottom,open=false]').set(0, 0, 0, 'moss_carpet').set(0, 1, 1, 'moss_carpet')
    return k


def tub():
    """lab_city_planter: a small tree that was meant to stay small. It has pushed the back out of its planter and leans over the pavement."""
    k = thing('planter', 5, 7, 2, 'a white planter whose tree has gone wild and broken it from behind.')
    k.fill(0, 0, 0, 4, 0, 0, 'white_concrete').set(0, 0, 1, 'white_concrete').set(4, 0, 1, 'light_gray_concrete').set(1, 0, 1, 'rooted_dirt').set(2, 0, 1, 'oak_wood[axis=x]').set(3, 0, 1, 'rooted_dirt')
    k.set(0, 1, 0, 'moss_carpet').set(1, 1, 1, 'fern').set(3, 1, 1, 'short_grass').set(3, 1, 0, OLIVE).set(1, 1, 0, 'moss_carpet').set(4, 1, 0, 'moss_carpet')
    k.set(2, 1, 1, 'oak_wood[axis=y]').set(2, 2, 1, 'oak_wood[axis=y]').set(3, 2, 1, 'oak_fence').set(1, 3, 1, 'oak_wood[axis=x]').set(2, 3, 1, 'oak_wood[axis=x]').set(1, 4, 1, 'oak_wood[axis=y]')
    for x, y, z in ((0, 3, 0), (0, 3, 1), (0, 4, 0), (0, 4, 1), (1, 4, 0), (2, 4, 0), (2, 4, 1), (3, 4, 1), (3, 4, 0), (4, 4, 1), (0, 5, 0), (0, 5, 1), (1, 5, 0), (1, 5, 1), (2, 5, 0), (2, 5, 1), (3, 5, 0), (3, 5, 1), (1, 6, 1), (2, 6, 1), (1, 6, 0), (3, 3, 1), (4, 3, 1), (1, 3, 0)):
        k.set(x, y, z, {OLIVE: 3, 'flowering_azalea_leaves[persistent=true]': 1})
    k.set(4, 2, 1, 'cave_vines_plant[berries=false]').set(0, 2, 0, 'cave_vines_plant[berries=false]').set(3, 3, 0, 'cave_vines_plant[berries=false]')
    return k


def signs():
    """lab_city_signs: arrows in the colours of the firm. Orange points one way and white the other. The green one has come off and points at the ground."""
    k = thing('signs', 5, 6, 2, 'a signpost with an orange arrow and a white one that point different ways and a green one that fell off.')
    k.set(2, 0, 1, DARK).set(1, 0, 1, 'polished_deepslate_stairs[facing=east]').set(3, 0, 1, 'polished_deepslate_stairs[facing=west]').fill(2, 1, 1, 2, 5, 1, 'pale_oak_fence')
    for y, x0, x1, block, tip, end in ((5, 1, 3, 'orange_concrete', 4, 'waxed_cut_copper_stairs[facing=west,half=bottom]'), (4, 1, 3, 'white_concrete', 0, WHITE + '_stairs[facing=east,half=top]'),
                                       (3, 1, 2, 'yellow_concrete', 3, 'bamboo_stairs[facing=west,half=bottom]')):
        k.fill(x0, y, 0, x1, y, 0, block).set(tip, y, 0, end)
    k.set(4, 0, 1, 'waxed_oxidized_cut_copper_stairs[facing=west,half=bottom]').set(4, 0, 0, 'waxed_oxidized_cut_copper_slab[type=bottom]').set(3, 0, 0, 'waxed_oxidized_cut_copper_slab[type=bottom]').set(0, 0, 1, 'moss_carpet')
    return k


def delivery():
    """lab_city_crates: a delivery that came on the last afternoon. The man with the cart left it on the kerb and drove on."""
    k = thing('crates', 5, 3, 2, 'a delivery nobody took in: a pallet with boxes, a barrel and the cart it came on.')
    k.fill(0, 0, 0, 2, 0, 1, 'spruce_slab[type=top]').set(0, 1, 1, 'white_concrete').set(1, 1, 1, 'white_concrete').set(0, 2, 1, 'white_concrete').set(1, 2, 1, 'white_carpet')
    k.set(0, 1, 0, 'birch_trapdoor[facing=south,half=bottom,open=true]').set(1, 1, 0, 'orange_carpet').set(2, 1, 1, 'composter').set(2, 1, 0, 'spruce_trapdoor[facing=west,half=bottom,open=true]')
    k.loot(3, 0, 1, 'north', kind='barrel')
    k.set(3, 1, 1, 'orange_concrete').set(4, 0, 1, 'iron_bars').set(4, 1, 1, 'iron_bars').set(4, 0, 0, 'waxed_weathered_copper_trapdoor[facing=south,half=bottom,open=false]').set(3, 0, 0, 'moss_carpet')
    k.set(3, 2, 1, 'white_carpet')
    return k


def van():
    """lab_city_van: the white van of the firm with its driver's door open and its load still in it."""
    k = thing('van', 5, 5, 9, 'the white van of the firm, one door open, one leaf at the back open, a barrel and a reel of cable inside.')
    for z in range(0, 8):
        for x in range(5):
            edge = x in (0, 4)
            if z == 0:
                k.set(x, 0, z, 'polished_deepslate_slab[type=top]').set(x, 1, z, 'light_gray_stained_glass' if edge else 'waxed_weathered_copper_grate' if x == 2 else 'white_concrete').set(x, 2, z, WHITE + '_stairs[facing=south]')
                continue
            wheel = z in (2, 6)
            k.set(x, 0, z, ('black_concrete' if wheel else 'polished_deepslate_slab[type=top]') if edge else 'gray_concrete')
            for y in (1, 2, 3):
                if not edge and z not in (1, 7):
                    continue
                if z == 1:
                    block = 'white_concrete' if y == 1 else 'black_stained_glass' if y == 3 or not edge else 'white_concrete'
                    if y == 2:
                        block = 'white_concrete'
                elif z == 7:
                    block = 'white_concrete' if edge or x > 2 else None
                elif y == 3 and z in (2, 3):
                    block = 'black_stained_glass'
                else:
                    block = 'orange_concrete' if y == 2 and z > 3 else 'white_concrete'
                if block:
                    k.set(x, y, z, block)
            k.set(x, 4, z, WHITE + ('_stairs[facing=south]' if z == 1 else '_stairs[facing=north]' if z == 7 else '_stairs[facing=%s]' % ('east' if x == 0 else 'west') if edge else '_slab[type=bottom]'))
    # The driver's door on the west side stands open. Behind the seats a wall with a hatch, then the load.
    k.air(0, 1, 3, 0, 3, 3)
    k.set(1, 1, 3, 'polished_deepslate_stairs[facing=south]').set(3, 1, 3, 'polished_deepslate_stairs[facing=south]').set(1, 2, 2, 'lever[face=wall,facing=south]').set(2, 1, 2, 'polished_deepslate_slab[type=bottom]').set(1, 1, 2, 'black_carpet')
    k.set(1, 1, 4, 'light_gray_concrete').set(3, 1, 4, 'light_gray_concrete').set(1, 2, 4, 'light_gray_stained_glass').set(3, 2, 4, 'light_gray_stained_glass')
    k.set(3, 1, 5, 'waxed_cut_copper').set(3, 2, 5, 'polished_deepslate_slab[type=bottom]').set(1, 1, 5, 'spruce_slab[type=bottom]')
    k.loot(3, 1, 6, 'west', kind='barrel')
    k.set(3, 2, 6, 'orange_carpet')
    for y in (1, 2, 3):
        k.set(0, y, 8, 'iron_trapdoor[facing=east,half=bottom,open=true]')
    k.set(2, 4, 3, 'waxed_oxidized_copper_bulb[lit=false]').set(1, 0, 8, 'waxed_weathered_copper_trapdoor[facing=north,half=top,open=false]').set(2, 0, 8, 'waxed_weathered_copper_trapdoor[facing=north,half=top,open=false]')
    k.set(4, 0, 8, 'moss_carpet')
    return k


def bus():
    """lab_city_bus: the bus that brought the staff every morning and waited for them that afternoon. Its door is open."""
    k = thing('bus', 5, 6, 15, 'the staff bus at its stop with its door open, seats in two rows, coats and cups on them and a chest at the back.')
    for z in range(15):
        for x in range(5):
            edge, end = x in (0, 4), z in (0, 14)
            corner = edge and end
            wheel = z in (3, 11)
            k.set(x, 0, z, ('black_concrete' if wheel else 'polished_deepslate_slab[type=top]') if edge or end else 'gray_concrete')
            if edge or end:
                k.set(x, 1, z, 'orange_concrete' if not end else 'light_gray_stained_glass' if edge else 'white_concrete')
                k.set(x, 2, z, 'white_concrete')
                k.set(x, 3, z, 'white_concrete' if corner or edge and z in (5, 9, 13) else 'black_stained_glass' if end or z < 3 else 'light_gray_stained_glass' if z % 3 else 'gray_stained_glass')
                k.set(x, 4, z, 'orange_concrete' if end and not edge and z == 0 else 'white_concrete')
            if edge or end:
                way = 'south' if z == 0 else 'north' if z == 14 else 'east' if x == 0 else 'west'
                k.set(x, 5, z, WHITE + '_stairs[facing=%s]' % way)
            else:
                k.set(x, 5, z, WHITE + '_slab[type=bottom]' if (x, z) not in ((2, 4), (2, 5), (2, 6)) else 'light_gray_concrete')
    # The door is on the side of the pavement, at the front.
    k.air(0, 1, 1, 0, 3, 2).set(0, 0, 1, 'polished_deepslate_slab[type=bottom]').set(0, 0, 2, 'polished_deepslate_slab[type=bottom]')
    # The driver, then seats on both sides of the aisle.
    k.set(3, 1, 2, 'polished_deepslate_stairs[facing=south]').set(3, 1, 1, 'polished_deepslate_slab[type=top]').set(3, 2, 1, 'lever[face=floor,facing=north]')
    for z in range(4, 13, 2):
        for x in (1, 3):
            if (x, z) != (1, 8):
                k.set(x, 1, z, STEP + '[facing=south]')
    k.set(1, 1, 8, STEP + '[facing=north,half=top]').set(1, 1, 5, 'orange_carpet').set(3, 1, 9, 'flower_pot').set(3, 1, 5, 'white_carpet').set(1, 1, 11, 'decorated_pot')
    k.set(1, 1, 13, 'gray_concrete').set(2, 1, 13, STEP + '[facing=south]')
    k.loot(3, 1, 13, 'west', kind='chest')
    for z in (3, 7, 11):
        k.set(2, 4, z, 'pale_oak_trapdoor[facing=north,half=top,open=false]' if z != 7 else 'waxed_copper_bulb[lit=true]')
    for x in (1, 3):
        k.fill(x, 4, 4, x, 4, 12, 'iron_chain[axis=z]')
    k.set(1, 1, 14, 'white_concrete').set(2, 1, 14, 'waxed_weathered_copper_grate').set(3, 1, 14, 'white_concrete')
    return k


def cart():
    """lab_city_cart: an open electric cart with a trailer. It was carrying a tree in a pot and one barrel from one end of the city to the other."""
    k = thing('cart', 5, 4, 7, 'an open electric cart with a roof on four rods and a trailer with a small tree and a barrel on it.')
    k.fill(1, 0, 0, 3, 0, 2, 'white_concrete').set(1, 0, 0, 'black_concrete').set(3, 0, 0, 'black_concrete').set(1, 0, 2, 'black_concrete').set(3, 0, 2, 'black_concrete').set(2, 0, 0, 'light_gray_stained_glass')
    k.fill(1, 1, 0, 3, 1, 0, 'orange_carpet')
    k.set(1, 1, 2, STEP + '[facing=south]').set(2, 1, 2, STEP + '[facing=south]').set(3, 1, 2, STEP + '[facing=south]').set(1, 1, 1, 'lever[face=floor,facing=north]')
    for x in (0, 4):
        k.set(x, 0, 1, 'waxed_weathered_copper_trapdoor[facing=%s,half=top,open=false]' % ('west' if x == 0 else 'east'))
    k.set(1, 1, 0, 'waxed_weathered_lightning_rod[facing=up]').set(3, 1, 0, 'waxed_weathered_lightning_rod[facing=up]').set(1, 2, 0, 'waxed_weathered_lightning_rod[facing=up]').set(3, 2, 0, 'waxed_weathered_lightning_rod[facing=up]')
    k.set(1, 2, 2, 'waxed_weathered_lightning_rod[facing=up]').set(3, 2, 2, 'waxed_weathered_lightning_rod[facing=up]').fill(1, 3, 0, 3, 3, 2, WHITE + '_slab[type=bottom]')
    k.set(2, 0, 3, 'iron_chain[axis=z]')
    # The trailer.
    k.fill(1, 0, 4, 3, 0, 6, 'spruce_slab[type=top]').set(0, 0, 5, 'black_concrete').set(4, 0, 5, 'black_concrete')
    k.set(1, 1, 4, 'spruce_trapdoor[facing=south,half=bottom,open=true]').set(2, 1, 4, 'spruce_trapdoor[facing=south,half=bottom,open=true]').set(3, 1, 4, 'spruce_trapdoor[facing=south,half=bottom,open=true]')
    k.set(3, 1, 5, 'white_concrete').set(3, 2, 5, OLIVE).set(3, 3, 5, OLIVE).set(3, 2, 6, OLIVE).set(4, 2, 5, OLIVE).set(3, 1, 6, 'composter')
    k.loot(1, 1, 5, 'south', kind='barrel')
    k.set(1, 1, 6, 'orange_carpet').set(2, 1, 6, 'spruce_slab[type=bottom]')
    return k


# the towers at the corners

WHY_TOWER = ('LORE: a watch tower at a corner of the fence round a lab city MFLUX left in one afternoon. PURPOSE: a landmark at each corner and a view over the whole city. READS: eight straight struts that lean '
             'past each other and make an hourglass, with hoops of copper round them, a round guard room under it, a stair up the middle, a resting place round the waist, a wide deck and a lamp '
             'under a copper cap. PLACE: the fence of the city runs up to the round wall on two sides.')


def tower():
    """lab_city_tower: an hourglass made of eight straight struts with a stair up the middle and a lamp on top."""
    k = City('lab_city_tower', (17, 54, 17), WHY_TOWER)
    c, y0, y1 = 8, 6, 38
    # The guard room.
    for x in range(17):
        for z in range(17):
            r = math.hypot(x - c, z - c)
            a = math.degrees(math.atan2(z - c, x - c)) % 360
            if r <= 8.3:
                k.set(x, 0, z, FOOT if r > 7.3 else 'polished_calcite' if (x + z) % 2 else 'smooth_stone')
            if r <= 7.6:
                for y in range(1, 6):
                    if r > 6.6:
                        joint = abs(a / 22.5 - round(a / 22.5)) * 22.5 * math.pi / 180 * r < 0.5
                        k.set(x, y, z, 'waxed_weathered_cut_copper' if y == 5 else 'light_gray_concrete' if y == 1 else 'gray_stained_glass' if y == 3 and int(a // 22.5) % 2 and not joint else k.pick((int(a // 22.5), y // 3), SKIN))
                k.set(x, 6, z, 'waxed_weathered_cut_copper' if r > 6.4 else 'smooth_stone')
            elif r <= 8.3:
                k.set(x, 6, z, SLAB + '[type=top]')
    k.fill(6, 1, 0, 10, 4, 1, 'white_concrete').fill(6, 5, 0, 10, 5, 1, COP).air(7, 1, 0, 9, 3, 2).fill(7, 0, 0, 9, 0, 1, 'smooth_stone')
    # The struts. All of them are straight. They only look bent because they lean past each other.
    broken, turned = 2, math.radians(128)
    for n in range(8):
        a = math.radians(n * 45 + 22.5)
        for i in range(0, 240):
            t = i / 239
            x = c + (1 - t) * 7.4 * math.cos(a) + t * 6.8 * math.cos(a + turned)
            z = c + (1 - t) * 7.4 * math.sin(a) + t * 6.8 * math.sin(a + turned)
            y = y0 + 1 + t * (y1 - y0 - 1)
            if n == broken and 0.2 < t < 0.4:
                continue
            k.set(round(x), round(y), round(z), 'white_concrete' if n != broken else 'polished_calcite')
        x, z = round(c + 7.4 * math.cos(a)), round(c + 7.4 * math.sin(a))
        k.fill(x, y0 + 1, z, x, y0 + 2, z, COP)

    def girth(y):
        t = (y - y0 - 1) / (y1 - y0 - 1)
        return math.sqrt(((1 - t) * 7.4) ** 2 + (t * 6.8) ** 2 + 2 * t * (1 - t) * 7.4 * 6.8 * math.cos(turned))
    # The piece that is missing from the broken one hangs by its cable.
    a, t = math.radians(broken * 45 + 22.5), 0.41
    b = a + turned
    x, z = round(c + (1 - t) * 7.4 * math.cos(a) + t * 6.8 * math.cos(b)), round(c + (1 - t) * 7.4 * math.sin(a) + t * 6.8 * math.sin(b))
    top = next(y for y in range(y0 + 8, y1) if not k.empty(x, y, z))
    k.fill(x, top - 4, z, x, top - 1, z, 'iron_chain[axis=y]').set(x, top - 5, z, 'white_concrete')
    # Hoops of copper on the inside of the struts.
    for y in (11, 16, 28, 33):
        r = girth(y) + 0.1
        for i in range(160):
            a = math.tau * i / 160
            k.soft(round(c + math.cos(a) * r), y, round(c + math.sin(a) * r), COP)
    # The resting place round the waist.
    for x in range(17):
        for z in range(17):
            r = math.hypot(x - c, z - c)
            if 2.4 < r <= 5.4:
                k.set(x, 22, z, GRATE if r < 4.6 else COP)
                if r > 4.6:
                    k.set(x, 23, z, BARS)
                elif r > 3.4:
                    k.air(x, 23, z, x, 24, z)
    # The deck with its brackets.
    for x in range(17):
        for z in range(17):
            r = math.hypot(x - c, z - c)
            a = math.degrees(math.atan2(z - c, x - c)) % 360
            rib = abs(a / 45 - round(a / 45)) * 45 * math.pi / 180 * r < 0.55
            if r <= 8.3:
                k.set(x, 38, z, COP if r > 7.3 else DARK if rib else 'smooth_stone')
                if r > 7.3:
                    k.set(x, 39, z, 'waxed_weathered_chiseled_copper' if rib else BARS)
                    k.set(x, 37, z, SLAB + '[type=top]')
                elif rib and r > 3:
                    k.set(x, 37, z, 'white_concrete')
                    if r < 6:
                        k.set(x, 36, z, 'white_concrete')
            # The house of the lamp.
            if r <= 3.7:
                for y in range(39, 46):
                    if r > 2.7:
                        k.set(x, y, z, 'white_concrete' if y in (39, 45) or rib and (abs(x - c) < 1 or abs(z - c) < 1) else 'light_gray_stained_glass' if y < 42 else 'glass')
                k.set(x, 46, z, COP)
            elif r <= 4.6:
                k.set(x, 46, z, SLAB + '[type=top]')
            if r <= 2.8:
                k.set(x, 47, z, COP)
            if r <= 1.6:
                k.set(x, 48, z, COP)
    k.set(c, 49, c, COP).fill(c, 50, c, c, 53, c, 'waxed_weathered_lightning_rod[facing=up]')
    # The stair, then the lamp over it: a ring of light round a dark core that only shines outwards.
    k.spiral(c, c, 1, 38, 'smooth_stone_slab', 'white_concrete', r=2, turn=0.75)
    for y in range(5, 38, 8):
        k.set(c, y, c, 'sea_lantern')
    k.fill(c, 39, c, c, 45, c, 'white_concrete')
    for y in (43, 44):
        for x in (7, 8, 9):
            for z in (7, 8, 9):
                k.set(x, y, z, DARK if (x, z) == (c, c) else 'sea_lantern' if (x == c) != (z == c) else 'waxed_copper_bulb[lit=true]' if y == 43 else COP)
    k.fill(5, 39, c, 5, 41, c, 'air').air(4, 39, c, 5, 41, c)
    # What is left of the guards: bunk, stove, lockers, a table with a map. Up on the deck four telescopes and one of them was turned round.
    k.bed(3, 1, 11, 'south', 'white').set(4, 1, 12, 'barrel[facing=up]').set(4, 2, 12, 'flower_pot')
    k.set(13, 1, 6, 'smoker[facing=west]').set(13, 1, 7, 'spruce_planks').set(13, 2, 7, 'decorated_pot').fill(13, 2, 6, 13, 5, 6, 'polished_deepslate_wall')
    k.table(10, 1, 12, 2, 1, 'spruce', things=('white_carpet',)).chair(10, 1, 11, 'south').set(12, 1, 12, 'spruce_stairs[facing=west,half=top]')
    k.set(3, 1, 5, 'dark_oak_fence').set(3, 2, 5, 'orange_wool').set(4, 1, 4, 'dark_oak_fence').set(4, 2, 4, 'white_wool')
    for x, z, way in ((c, 1, 'north'), (15, c, 'west'), (c, 15, 'south'), (1, 7, 'west')):
        k.set(x, 39, z, 'pale_oak_fence').set(x, 40, z, 'waxed_weathered_lightning_rod[facing=%s]' % way)
    k.chair(13, 39, c, 'west', 'smooth_quartz_stairs').set(13, 39, 9, 'flower_pot')
    k.loot(12, 39, 12, 'west', kind='chest')
    # Green at its foot and on its edges.
    for x in range(17):
        for z in range(17):
            r = math.hypot(x - c, z - c)
            if r > 8.3 and k.noise(x, z, 0.4, 3) > -0.2 and k.rng.random() < 0.7 and r < 10.5:
                k.set(x, 0, z, GREEN)
                if k.rng.random() < 0.5:
                    k.set(x, 1, z, {'short_grass': 4, 'fern': 2, OLIVE: 1})
    k.vines(4, 0.35)
    k.ways_in((c, 1, 0))
    return k


# the crater

# The layer of the ground course. Then the middle of the hole and its half axes at the height of the hall's floor.
GROUND = 18
VX, VZ, VA, VB = 47, 41, 33.0, 17.0

WHY_CRATER = ('LORE: the ring hall of a lab city in a city where the ring was still running when everybody left. The hall went down its own hole and stopped on the way. PURPOSE: the end of the walk in a city without '
              'a doorway, with loot instead. READS: the steps, the gate and the west of the copper ring still stand, the back wall with the loading door too and between them is a bowl drawn like a whirl with '
              'everything that was in the hall hanging over it in three arms: pieces of galleries, windings, cars, chairs, letters of the name. In the middle of the water at the bottom lies one small heavy thing. '
              'That is the hall. PLACE: the only piece of a city that goes under the ground. The bowl is lined side by side and two ledges lead down into it, one from the west wing and one from the loading door.')


def hole(k, x, z):
    """How far a column lies from the middle of the hole, one at its ragged edge."""
    return math.hypot((x - VX) / VA, (z - VZ) / VB) + 0.07 * k.noise(x, z, 0.3, 3)


def torn(k, x, y, z):
    """The same for a cell of the hall, y over the ground. Under one it is gone."""
    if y < FL - 1:
        return hole(k, x, z)
    if y <= FL:
        return hole(k, x, z) + 0.06
    up = max(0, y - 14)
    u = math.hypot((x - VX) / (VA + up * 0.05), (z - VZ) / (VB + up * 0.14))
    return u + 0.09 * k.noise(x + y * 0.7, z - y * 0.5, 0.33, 3) + k.pick(('torn', x // 3, y // 3, z // 3), {0.0: 2, 0.05: 1, -0.05: 1})


def bowl(u):
    """The height of the bowl's own surface at a distance from its middle."""
    return 1 + 23 * min(1.0, max(0.0, u)) ** 1.7


def crater_hall():
    """The hall as it stood in that city: with all eight pieces in its ring and without the machine, which went first."""
    h = City('lab_city_crater', (95, 60, 72), '')
    hall_ground(h)
    hall_shell(h)
    hall_cradles(h)
    hall_great_ring(h, gone=(1, 2))
    hall_front(h, lost=(1, 5, 8))
    hall_steps(h)
    hall_wings(h)
    hall_podium(h)
    hall_flanks(h)
    hall_walks(h)
    hall_dock(h)
    hall_floors(h)
    hall_eye(h)
    hall_stairs(h)
    for part in (hall_doors, hall_foyer, hall_show, hall_feast, hall_stores, hall_power, hall_pumps, hall_archive, hall_under, hall_control, hall_lounge, hall_galleries, hall_years):
        part(h)
    return h


def ledge(start, u0, u1, turn=297, low=3, high=GROUND + FL):
    """A way down the bowl: from the angle start and the distance u0 to u1 while it goes round. Gives every column its height and the points along its middle."""
    points = []
    for i in range(1200):
        t = i / 1199
        a, u = math.radians(start - turn * t), u0 - (u0 - u1) * t
        points.append((VX + math.cos(a) * VA * u, VZ + math.sin(a) * VB * u))
    run = [0.0]
    for p, q in zip(points, points[1:]):
        run.append(run[-1] + math.dist(p, q))
    ways = {}
    for (px, pz), gone in zip(points, run):
        y = high - (high - low) * gone / run[-1]
        for x in range(int(px) - 2, int(px) + 4):
            for z in range(int(pz) - 2, int(pz) + 4):
                d = math.hypot(x - px, z - pz)
                if d < 1.75 and d < ways.get((x, z), (9, 0))[0]:
                    ways[x, z] = (d, round(y))
    return {at: y for at, (_, y) in ways.items()}


def crater():
    """lab_city_crater: the ring hall in the moment it went down its own hole, stopped half way."""
    k = City('lab_city_crater', (95, 74, 72), WHY_CRATER, ground=GROUND)
    h = crater_hall()
    whole_hall = cells_of(h)
    for (x, y, z), block in sorted(whole_hall.items()):
        if torn(k, x, y, z) > 1:
            k.set(x, y + GROUND, z, block)
    ways = ledge(197, 0.93, 0.15)
    ways.update(ledge(90, 0.98, 0.15))
    crater_bowl(k, ways)
    crater_arms(k, whole_hall)
    crater_cars(k)
    crater_edges(k)
    # Nothing hangs in the way of somebody who walks down.
    for (x, z), y in ways.items():
        for yy in range(y + 1, y + 5):
            if not k.empty(x, yy, z) and hole(k, x, z) < 0.97:
                k.set(x, yy, z, 'air')
    crater_rooms(k)
    shake(k)
    k.vines(GROUND + 9, 0.3)
    untrap(k, 'tuff', lambda x, y, z: hole(k, x, z) < 1.25)
    k.ways_in((CX, GROUND + FL + 1, 18), (14, GROUND + 1, 17), (80, GROUND + 1, 17), (CX, GROUND + FL + 1, 67))
    return k


def shake(k):
    """Takes away what stands or hangs on something that is no longer there."""
    for _ in range(3):
        for (x, y, z), role in sorted(k.b.grid.items()):
            if role is None or role == 'air':
                continue
            block = k.b.palette[role].split(':', 1)[1]
            name = block.split('[')[0]
            if name == 'ladder' or name.endswith(('wall_banner', 'lever', 'button')) and 'face=floor' not in block:
                way = next((d for d in DIRS if 'facing=' + d in block), 'north')
                dx, dz = DIRS[BACK[way]]
                if k.empty(x + dx, y, z + dz):
                    k.set(x, y, z, 'air')
            elif 'vines' in name or name.endswith('lantern') and 'hanging=true' in block:
                if k.empty(x, y + 1, z):
                    k.set(x, y, z, 'air')
            elif any(w in name for w in LOOSE) and 'trapdoor' not in name and 'leaves' not in name and name != 'water' and k.empty(x, y - 1, z):
                k.set(x, y, z, 'air')
    return k


# The stripes of the whirl, light and dark by turns and how often another block gets in.
WHIRL = ('light_gray_concrete', 'tuff', 'deepslate', 'smooth_stone', 'andesite', 'polished_deepslate')
STRAY = {'light_gray_concrete': 'white_concrete', 'tuff': 'polished_tuff', 'deepslate': 'cobbled_deepslate', 'smooth_stone': 'polished_andesite', 'andesite': 'stone', 'polished_deepslate': 'smooth_basalt'}


def crater_bowl(k, ways):
    """The bowl, painted by what was dragged over it, with a pond at the bottom and the hall in the middle of it."""
    height = {}
    for x in range(8, 87):
        for z in range(18, 66):
            u = hole(k, x, z)
            if u > 1:
                continue
            r = math.hypot(x - VX, z - VZ)
            y = bowl(u) + 0.5 * k.noise(x, z, 0.35, 5) * min(1, u * 2)
            height[x, z] = 1 if r <= 3.4 else 2 if r <= 5 else ways.get((x, z), max(2, round(y)))
    for (x, z), y in height.items():
        u, r = hole(k, x, z), math.hypot(x - VX, z - VZ)
        a = math.atan2((z - VZ) / VB, (x - VX) / VA) / math.tau
        turn = (a * 12 - 5.4 * math.log(u + 0.04) + 0.12 * k.noise(x, z, 0.4, 7)) % 6
        band, share = int(turn), turn % 1
        deep = min([y] + [height.get((x + dx, z + dz), y) for dx, dz in DIRS.values()]) - 1
        own = min(y, round(bowl(u)))
        for yy in range(max(0, min(deep, own - 1, GROUND if y > GROUND else y)), y + 1):
            mix = WHIRL[band] if u > 0.2 or band % 3 != 0 else 'smooth_basalt'
            if band == 3 and share < 0.3 and u > 0.25:
                mix = COP if k.rng.random() < 0.8 else 'waxed_exposed_cut_copper'
            k.set(x, yy, z, STRAY[mix] if mix in STRAY and k.rng.random() < 0.12 else mix)
        if (x, z) in ways and r > 5:
            k.set(x, y, z, {'smooth_stone': 3, 'polished_andesite': 2, 'andesite': 1, 'cracked_stone_bricks': 1})
        elif r <= 3.4:
            k.set(x, 2, z, 'water[level=0]')
        elif u > 0.4 and (band == 1 and share < 0.8 and k.noise(x, z, 0.2, 9) > -0.5 or u > 0.9 and k.noise(x, z, 0.3, 9) > 0.1):
            k.set(x, y, z, GREEN)
            if k.rng.random() < 0.4 and k.get(x, y, z) != 'rooted_dirt':
                k.set(x, y + 1, z, {'short_grass': 5, 'fern': 3, 'azalea': 1, 'firefly_bush': 1})
    k.fill(VX, 0, VZ, VX, 2, VZ, 'obsidian').set(VX, 3, VZ, 'heavy_core')
    for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        k.set(VX + dx, 1, VZ + dz, 'sea_lantern').set(VX + dx, 0, VZ + dz, 'obsidian')
    # Cables that were pulled along lie on the slope and point at the middle.
    for start, first, cloth in ((30, 0.9, 'orange_concrete'), (160, 0.88, 'waxed_weathered_copper'), (262, 0.92, 'orange_concrete'), (330, 0.8, 'waxed_cut_copper')):
        points = []
        for i in range(15):
            u = first - i * 0.05
            a = math.radians(start - 150 * (first - u) / 0.8)
            x, z = VX + math.cos(a) * VA * u, VZ + math.sin(a) * VB * u
            points.append((x, height.get((round(x), round(z)), 24) + 0.8, z, 1.1 - i * 0.03))
        k.limb(points, lambda x, y, z, c=cloth: c if (x + z) % 5 == 0 else 'black_concrete' if (x + y) % 3 else 'gray_concrete')


def piece_of(lost, at, wide, high, deep):
    """What the hall had in a box, moved to nought."""
    x0, y0, z0 = at
    return {(x - x0, y - y0, z - z0): lost[x, y, z] for x in range(x0, x0 + wide) for y in range(y0, y0 + high) for z in range(z0, z0 + deep) if (x, y, z) in lost}


# Pieces of the hall by what they were: the box they are cut from, how many quarters they have turned and whether they hang upside down.
ARMS = ((95, 9, 13, (('roof', (38, 38, 34, 9, 6, 8), 1, 0), ('gallery', (27, 14, 33, 7, 5, 9), 1, 0), ('eye', (41, 19, 49, 13, 12, 3), 0, 0), ('desks', (39, 15, 51, 8, 4, 8), 2, 0), ('stair', (37, 7, 47, 4, 10, 9), 1, 0))),
        (275, 6, 8, (('roof', (56, 26, 34, 9, 9, 7), 2, 1), ('gallery', (61, 23, 33, 7, 5, 9), 3, 0), ('floor', (38, 5, 29, 9, 2, 8), 0, 0), ('piano', (35, 24, 52, 7, 4, 8), 1, 1), ('crane', (36, 36, 36, 8, 3, 6), 0, 0))))


def crater_arms(k, hall):
    """Two arms of what was in the hall, wide apart at the edge and close together near the middle. All of it has stopped."""
    for start, lift, rise, parts in ARMS:
        for i, (_, (x0, y0, z0, wide, high, deep), turn, over) in enumerate(parts):
            u = 0.9 * 0.8 ** i
            a = math.radians(start + -145 * math.log(0.9 / u))
            part = {at: b for at, b in piece_of(hall, (x0, y0, z0), wide, high, deep).items() if b not in ('stone', 'black_concrete') and not any(w in b for w in LOOSE)}
            # A torn piece has no corners.
            for at in list(part):
                far = max(abs(at[0] - (wide - 1) / 2) / wide, abs(at[2] - (deep - 1) / 2) / deep) + min(abs(at[0] - (wide - 1) / 2) / wide, abs(at[2] - (deep - 1) / 2) / deep)
                if far > 0.72 + k.rng.random() * 0.2 and wide * deep > 30:
                    del part[at]
            if not part:
                continue
            low = [min(at[n] for at in part) for n in range(3)]
            part = {tuple(at[n] - low[n] for n in range(3)): b for at, b in part.items()}
            w, d = (deep, wide) if turn % 2 else (wide, deep)
            x, y, z = VX + math.cos(a) * VA * u, bowl(u) + lift + rise * u, VZ + math.sin(a) * VB * u
            stamp(k, part, round(x - w / 2), round(y), round(z - d / 2), turn=turn, over=bool(over), soft=True)
            # Small things that fly between this piece and the next.
            for n in range(4):
                v = u * (0.98 - n * 0.05)
                b = math.radians(start + -145 * math.log(0.9 / v)) + k.rng.uniform(-0.12, 0.12)
                at = (round(VX + math.cos(b) * VA * v), round(bowl(v) + lift + rise * v + k.rng.uniform(-3, 5)), round(VZ + math.sin(b) * VB * v))
                k.soft(*at, {WHITE + '_stairs[facing=%s,half=%s]' % (k.rng.choice(sorted(DIRS)), k.rng.choice(('top', 'bottom'))): 6, 'waxed_cut_copper': 2, 'sea_lantern': 1, 'gray_stained_glass': 1, 'barrel[facing=east]': 1})
    # The water at the bottom lies open. The last of it comes down like a thread, straight into the middle.
    for x in range(VX - 6, VX + 7):
        for z in range(VZ - 6, VZ + 7):
            if math.hypot(x - VX, z - VZ) < 5.6:
                k.air(x, 4, z, x, 22, z)
    for i in range(20):
        a, y, r = i * 0.8, 5 + i, 0.3 + i * 0.12
        k.soft(round(VX + math.cos(a) * r), y, round(VZ + math.sin(a) * r), {'waxed_cut_copper': 3, 'white_concrete': 2, 'gray_stained_glass': 1, 'polished_deepslate': 1})
    # Windings of the magnets and the letters that left the front.
    for x, y, z in ((63, 36, 47), (34, 32, 33), (55, 19, 46), (40, 20, 37)):
        for dx in range(3):
            for dy in range(3):
                for dz in range(3):
                    if (dx, dy, dz) not in ((0, 0, 0), (2, 2, 2), (0, 2, 0), (2, 0, 2)):
                        k.soft(x + dx, y + dy, z + dz, 'waxed_cut_copper' if (dx + dy) % 3 else 'waxed_exposed_copper')
    for x, y, z, c in ((60, 37, 28, 'I'), (52, 27, 33, 'H'), (38, 22, 34, 'L')):
        k.letters(x, y, z, 'north', c)
    # Two pieces of the great ring. The crown hangs over the hole like a bridge that leads nowhere.
    mid = heart(GREAT)
    for piece, (mx, my, mz) in ((2, (-2, -7, 27)), (1, (4, -22, 22))):
        for x in range(15, 85):
            for y in range(20, 60):
                q = math.hypot(x - CX, y - mid) - GREAT
                a = math.degrees(math.atan2(y - mid, x - CX)) % 360
                if abs(q) > 3.6 or int((a + 22.5) // 45) % 8 != piece:
                    continue
                end = min((a + 22.5) % 45, 45 - (a + 22.5) % 45) < 2.6
                for z in range(13, 18):
                    if abs(q) <= 1.5 and 13 < z < 17 or abs(q) > (3.6 if end else 2.5) or end and k.rng.random() < 0.3:
                        continue
                    at = (x + mx, y + my + GROUND, z + mz)
                    if k.empty(*at):
                        k.set(*at, DARK if end else 'waxed_oxidized_copper' if abs(q) <= 1.5 else k.pick(('fell', piece, int(a // 6)), {COP: 3, 'waxed_oxidized_cut_copper': 1}))


def crater_cars(k):
    """What stood in the street and in the yard behind the hall came as well."""
    car, coach, lorry, light, tree = cells_of(van()), cells_of(bus()), cells_of(cart()), cells_of(lamp()), cells_of(tub())
    # The bus is stuck in the wall of the podium in the east, half in and half out.
    for x in range(73, 91):
        for z in range(37, 44):
            for y in range(GROUND + 1, GROUND + 9):
                if y > GROUND + 1 or x < 80:
                    if 38 <= z <= 42 or k.rng.random() < 0.4:
                        k.set(x, y, z, 'air')
    stamp(k, coach, 75, GROUND + 1, 38, turn=3)
    k.air(89, GROUND + 2, 40, 90, GROUND + 4, 40).air(74, GROUND + 2, 40, 74, GROUND + 4, 42)
    k.loot(88, GROUND + 2, 39, 'south', kind='chest')
    # A van on its roof in the air, a cart that made it nearly to the bottom, two lamps and a tree in its planter.
    stamp(k, car, 22, GROUND + 14, 42, turn=1, over=True)
    stamp(k, lorry, 38, 9, 45, turn=1, soft=True)
    stamp(k, light, 66, GROUND + 9, 44, over=True)
    stamp(k, light, 30, GROUND + 7, 32, turn=1)
    stamp(k, tree, 52, GROUND + 16, 36, turn=2)


def crater_edges(k):
    """Broken floors with their iron showing, chains and cables that hang over the edge and glass that went in first."""
    for (x, y, z), role in sorted(k.b.grid.items()):
        if role is None or role == 'air' or y < GROUND + FL:
            continue
        name = k.get(x, y, z)
        # The glass of the front.
        if z == 20 and 'glass' in name and k.noise(x, y, 0.3, 41) > -0.25:
            k.set(x, y, z, 'air')
            continue
        if name not in PLATES and name not in FLOORING and name != DARK:
            continue
        dx, dz = (VX > x) - (VX < x), (VZ > z) - (VZ < z)
        if k.empty(x, y + 1, z) and k.empty(x, y, z + dz) and k.empty(x, y - 1, z + dz) and hole(k, x, z) < 1.2:
            t = k.rng.random()
            if t < 0.22:
                k.set(x, y, z + dz, 'iron_bars')
                if t < 0.12:
                    k.set(x, y - 1, z + dz, 'iron_bars')
            elif t < 0.3:
                for j in range(1, k.rng.randint(3, 7)):
                    if k.empty(x, y - j, z):
                        k.set(x, y - j, z, 'iron_chain[axis=y]')
    # Pipes that end in the wall of the hole. Some still drip.
    for a, y in ((15, 21), (65, 20), (118, 21), (150, 22), (212, 20), (245, 21), (300, 22), (345, 20)):
        a = math.radians(a)
        for i in range(30):
            u = 0.86 + i * 0.012
            x, z = round(VX + math.cos(a) * VA * u), round(VZ + math.sin(a) * VB * u)
            k.set(x, y, z, 'waxed_oxidized_copper' if i else 'waxed_weathered_copper_grate')


def crater_rooms(k):
    """What is left of the rooms and what people wrote in them afterwards. y counts from the ground here, so g lifts it."""
    g = GROUND
    # Somebody has put up a barrier and a stand where the floor ends.
    for x in range(41, 54):
        z = next((z for z in range(30, 19, -1) if not k.empty(x, g + FL, z) and k.empty(x, g + FL + 1, z)), None)
        if z:
            k.set(x, g + FL + 1, z, 'waxed_weathered_lightning_rod[facing=up]' if x % 4 == 1 else 'waxed_weathered_copper_chain[axis=x]' if x != 47 else 'air')
            if x % 4 == 1:
                if x in (45, 53):
                    k.set(x, g + FL + 2, z, 'waxed_copper_bulb[lit=true]')
    k.fill(50, g + FL, 21, 52, g + FL, 23, 'smooth_stone')
    k.note(51, g + FL + 1, 22, 'The new hall', 'We have measured the hall again. It is twelve centimetres across now.', 'All departments have moved in. Nobody has moved out.', 'In the matter of space this is a full success.', facing='north')
    k.air(66, g + FL + 1, 59, 74, g + FL + 3, 59)
    # From the loading door up into what is left of the control room and the room over it.
    for y in range(FL + 1, G1 + 1):
        k.set(CX - 6, g + y, 65, 'light_gray_concrete')
    k.ladder(CX - 6, 64, g + FL + 1, g + G1, 'north')
    k.air(CX - 6, g + G1 + 1, 64, CX - 6, g + G1 + 3, 64)
    for x in range(36, 59):
        for z in range(60, 65):
            for y in (FL, G1, G2):
                if off(15.5, x, y) < 0 and (x, z, y) != (CX - 6, 64, G1) and k.empty(x, g + y, z) and not (y == G2 and z > 62 and 34 < x < 42):
                    k.set(x, g + y, z, FLOORING)
    k.note(50, g + G1 + 1, 62, 'Count, second day', 'Ten. All eight lamps are on. The chairman has pressed the button himself.', 'Zero. It opened. Full success.', 'One. It is still opening.', 'Two. Where is the lever, please.', facing='south')
    k.loot(52, g + G2 + 1, 62, 'north', table='best')
    k.loot(23, g + FL + 1, 63, 'east', kind='chest')
    k.loot(9, g + FL + 1, 29, 'east', kind='barrel')
    k.loot(43, 3, 38, 'east', kind='barrel')
    # The court: the stand of the eighth piece with a ribbon that was cut, the chairs on their way in and the tree that came half way.
    for x in range(61, 75):
        for z in range(0, 12):
            d = math.hypot(x - 67.5, (z - 5) * 1.05)
            if d <= 6.4 and x > 63:
                k.set(x, g, z, 'polished_calcite' if d < 5.3 else 'white_concrete')
    k.fill(64, g + 1, 4, 71, g + 1, 6, 'white_concrete').fill(64, g + 2, 3, 64, g + 5, 3, 'white_concrete').fill(71, g + 2, 3, 71, g + 4, 3, 'white_concrete').fill(64, g + 2, 7, 64, g + 3, 7, 'white_concrete')
    for x in range(65, 71):
        if x not in (67, 68):
            k.set(x, g + 2, 5, 'orange_carpet')
    k.set(66, g + 1, 2, 'orange_carpet').set(69, g + 1, 2, 'orange_carpet')
    for n in range(46):
        t = k.rng.random()
        x, z = round(84 - 34 * t + k.rng.uniform(-5, 5)), round(3 + 14 * t + k.rng.uniform(-3, 3))
        y = next((y for y in range(g + 14, g, -1) if not k.empty(x, y - 1, z)), g + 1)
        if 0 <= z < 20 and k.empty(x, y, z) and y < g + 9 and not (40 <= x <= 54 and z > 12):
            k.set(x, y, z, WHITE + '_stairs[facing=%s,half=%s]' % (k.rng.choice(sorted(DIRS)), 'top' if k.rng.random() < 0.4 else 'bottom'))
    k.planter(21, 2, 31, 9, g, h=2, things={'fern': 3, 'short_grass': 4}, bare=0.5)
    for x, y, z in ((31, 1, 4), (31, 1, 5), (31, 1, 6), (30, 1, 5)):
        k.set(x, g + y, z, 'air')
    k.limb([(25, g + 2, 5, 1.8), (30, g + 4, 6, 1.4), (36, g + 7.5, 9, 1.0), (40, g + 10, 12, 0.8)], 'oak_wood[axis=x]')
    for cx, cy, cz, r in ((38, g + 10, 11, 3.2), (42, g + 12, 13, 2.6), (35, g + 10, 9, 2.4)):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for y in range(int(cy - r) - 1, int(cy + r) + 2):
                for z in range(int(cz - r) - 1, int(cz + r) + 2):
                    if math.dist((x, y, z), (cx, cy, cz)) < r + k.rng.random() * 0.5 and not (40 <= x <= 54 and y < g + 13):
                        k.soft(x, y, z, OLIVE)
    k.limb([(25, g + 2, 5, 1.2), (22, g + 3, 3, 0.8), (20, g + 5, 2, 0.5)], 'oak_wood[axis=x]').limb([(25, g + 2, 6, 1.0), (23, g + 4, 8, 0.6)], 'oak_wood[axis=z]')


# writing them out

PLACES = {'lab_city_ringhall': ring_hall, 'lab_city_gate': gate, 'lab_city_square': square, 'lab_city_lamp': lamp, 'lab_city_lamp_out': lamp_out, 'lab_city_bench': seat, 'lab_city_planter': tub,
          'lab_city_signs': signs, 'lab_city_crates': delivery, 'lab_city_van': van, 'lab_city_bus': bus, 'lab_city_cart': cart, 'lab_city_tower': tower, 'lab_city_crater': crater}


def draw(c=None):
    """Writes the named pieces to structures/ or all of them."""
    for name in c or PLACES:
        name = name if name.startswith('lab_city_') else 'lab_city_' + name
        k = PLACES[name]()
        # The city's ground is bare when a piece is put on it, so nothing has to be cleared but the ground course.
        k.b.grid = {at: role for at, role in k.b.grid.items() if role != 'air' or at[1] <= k.facts.get('ground', 0)}
        spec = k.spec()
        for line in check(spec):
            if 'cannot be walked to' not in line:
                print('  %s: %s' % (name, line))
        with open(os.path.join(ROOT, 'structures', name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(spec, f, separators=(',', ':'), ensure_ascii=False)
            f.write('\n')
        print(name, spec['size'], len(spec['ops']), 'ops')


if __name__ == '__main__':
    draw(sys.argv[1:])
