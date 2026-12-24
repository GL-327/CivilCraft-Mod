"""The practice yard: a round floor of sand with two tiers of seats on arches. People come in through a helmet as high as a house. A sword that came out of the
copying twenty times too large stands in the far seats, where the outer wall is highest. Under the seats a ring of rooms runs all the way round."""

import math
import sys

from capitol_plan import Piece
from capitol_yard import BACK, BARS, BASE, CU, DIRS, IRON, LAMP, NEW, OLD, hang, plate

CX, CZ = 62, -86
STONE = {'smooth_sandstone': 5, 'cut_sandstone': 2, 'sandstone': 1}
PALE, FRAME, COPPER, SKIN = 'white_terracotta', 'cut_sandstone', 'waxed_copper_block', 'waxed_exposed_copper'
OAK = 'stripped_dark_oak_wood'
GATES = {'east': (1, 0), 'north': (0, -1), 'west': (-1, 0)}
# The ground rises from the sand outward: how far from the middle each ring ends, what it is and the height of its top block.
TIERS = ((12.55, 'podium', 3), (13.6, 'walk', 3), (14.6, 'seat', 4), (15.6, 'seat', 5), (16.6, 'seat', 6), (17.6, 'walk', 6), (18.5, 'seat', 8), (19.45, 'seat', 9))


def polar(dx, dz):
    return math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 360


def spot(a, r):
    return round(r * math.cos(math.radians(a))), round(r * math.sin(math.radians(a)))


def away(dx, dz):
    """The way that leads out of the ring at a place."""
    return ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else 'south' if dz > 0 else 'north'


def crown(a):
    """How high the outer wall is: it climbs in four steps to the north."""
    b = abs((a - 270 + 180) % 360 - 180)
    return 20 if b < 42 else 14 + 2 * math.ceil((78 - b) / 12) if b < 78 else 14


def helmet(dx, y, dz, a=7.4, b=4.75, c=7.2):
    return (abs(dx) / a) ** 2.4 + (abs(dz - 16.9) / b) ** 2.4 + (max(0, y - 8) / c) ** 2.2


def gate(dx, dz):
    """Which gate a place belongs to, how far out it is and how far to the side."""
    for way, (gx, gz) in GATES.items():
        u, t = dx * gx + dz * gz, abs(dx * gz - dz * gx)
        if u > 11 and t <= 3:
            return way, u, t
    return None, 0, 9


def slot(dx, dz):
    """The short stairs from the ring under the seats to the walk in front of them: 16, 15 and 14 are its steps."""
    for gx, gz in GATES.values():
        u, t = dx * gx + dz * gz, abs(dx * gz - dz * gx)
        if t in (4, 5, 6, 7) and 12 <= u <= 16:
            return u if t in (5, 6) else -u
    return 0


def outer(k, dx, dz, d, a, top):
    """The outer wall in bays of fifteen degrees: arches between half columns, a grille below, open above and small windows where it is highest."""
    w = ((a + 7.5) % 15 - 7.5) * math.pi / 180 * 20.4
    arch = math.sqrt(max(0, 2.6 - w * w))
    way, u, t = gate(dx, dz)
    for y in range(1, top + 1):
        hole = abs(w) < 1.65 and (2 <= y <= 4.3 + arch or 10 <= y <= 11.6 + arch) or abs(w) < 1.1 and top > 17 and 16 <= y <= 18
        if way and y < 7:
            hole = t <= 1 and y <= 5 - (t == 1)
            if not hole:
                k.set(CX + dx, y, CZ + dz, COPPER if (t, y) == (0, 6) else IRON if t == 2 or y == 6 else BASE if y < 3 else STONE)
            continue
        if d > 20.4:
            pier, band = abs(w) > 1.75, y in (7, 8, 14) or y == top
            if band:
                k.set(CX + dx, y, CZ + dz, CU if y in (7, top) else FRAME)
            elif pier:
                k.set(CX + dx, y, CZ + dz, BASE if y < 3 else PALE if y in (6, 13) else FRAME)
            elif y == 1 or y == 9:
                k.set(CX + dx, y, CZ + dz, BASE if y == 1 else FRAME)
        elif not hole:
            k.set(CX + dx, y, CZ + dz, BASE if y < 2 else STONE)
        elif y < 7 or y == 10 or y > 15:
            k.set(CX + dx, y, CZ + dz, BARS)
        elif y == 13 and abs(w) < 0.6 and d < 20:
            k.set(CX + dx, y, CZ + dz, LAMP)
    if d > 20.4 and abs(w) > 2.1:
        k.set(CX + dx, top + 1, CZ + dz, FRAME + '_slab')


def ring(k):
    for dx in range(-21, 22):
        for dz in range(-21, 22):
            d, a = polar(dx, dz)
            x, z = CX + dx, CZ + dz
            if d > 21.35:
                continue
            if d <= 11.55:
                line = abs(d - 7) < 0.5 or (dx, dz) in ((0, 0), (0, 9))
                k.set(x, 0, z, 'red_sand' if line else {'sand': 9, 'smooth_sandstone': 2})
                continue
            floor = {'east': 'spruce_planks', 'north': 'coarse_dirt', 'south': 'polished_tuff', 'west': 'smooth_sandstone'}[('east' if dx > 0 else 'north') if dz < 0 else 'south' if dx > 0 else 'west']
            k.set(x, 0, z, BASE if d > 19.45 or helmet(dx, 0, dz) <= 1 or gate(dx, dz)[0] else floor)
            if helmet(dx, 0, dz) <= 1:
                continue
            if d > 19.45:
                outer(k, dx, dz, d, a, crown(a))
                continue
            kind, top = next((kind, y) for edge, kind, y in TIERS if d <= edge)
            if abs(dx) <= 2 and dz > 0:
                k.set(x, 0, z, BASE)
                continue
            way, u, t = gate(dx, dz)
            if way:
                if d <= 17.6:
                    kind, top = 'box', 6
                door = t >= 2 and u in (16, 17, 18)
                k.fill(x, 1, z, x, top, z, STONE)
                if t <= 1 or door:
                    k.air(x, 1, z, x, 4 if t <= 1 else 3, z)
                if t == 0:
                    k.set(x, 5, z, LAMP if u in (14, 18) else 'air')
                k.set(x, top, z, (COPPER if t == 3 or u == 12 else 'polished_tuff') if kind == 'box' else '%s_stairs[facing=%s]' % ('smooth_sandstone', away(dx, dz)))
                if u == 12:
                    k.set(x, 7, z, BARS)
                continue
            s = slot(dx, dz)
            if s > 13:
                step = 17 - s
                k.fill(x, 1, z, x, step, z, STONE).set(x, step, z, 'polished_tuff_stairs[facing=%s]' % BACK[away(dx, dz)])
                if s > 14:
                    k.set(x, top, z, 'smooth_sandstone_stairs[facing=%s]' % away(dx, dz) if kind == 'seat' else 'polished_tuff')
                continue
            if s > 0 and d > 12.55:
                k.fill(x, 1, z, x, 3, z, STONE)
                continue
            low = 1 if d <= 14.6 or -16 < s < 0 else top - 1
            k.fill(x, low, z, x, top, z, STONE)
            if kind == 'seat':
                k.set(x, top, z, '%s_stairs[facing=%s]' % ('smooth_sandstone' if abs(a % 45 - 22.5) > 3.4 else 'polished_tuff', away(dx, dz)))
                if top == 8:
                    k.set(x, 7, z, CU)
            elif kind == 'walk':
                k.set(x, top, z, 'polished_tuff')
                if top == 6 and abs((a % 45) - 22.5) < 3.4:
                    k.set(x, 7, z, 'smooth_sandstone_stairs[facing=%s]' % away(dx, dz))
            else:
                k.fill(x, 1, z, x, 2, z, 'red_terracotta').set(x, 3, z, FRAME).set(x, 4, z, BARS)
            if d > 18.6 and abs(((a + 15) % 15) - 7.5) < 1.8:
                k.fill(x, 1, z, x, top - 1, z, STONE)
            elif 16.6 < d <= 17.6 and a % 15 < 3.4:
                hang(k, x, 4, z, top - 1)


EYES = {1: (7, 8), 2: (7, 8, 9), 3: (7, 8, 9), 4: (8, 9), 5: (9,)}


def slit(dx, y):
    """The T in the face of the helmet: the way in, the gap on both sides of the nose and the eyes."""
    a = abs(dx)
    return a <= 2 if 1 <= y <= 4 else a in (1, 2) if y in (5, 6) else y in EYES.get(a, ())


def head(k):
    """The helmet: a shell with a slit and two eyes in front, a room behind the eyes and a brush of red across the top."""
    for dx in range(-8, 9):
        for dz in range(12, 22):
            for y in range(1, 17):
                if helmet(dx, y, dz) > 1:
                    continue
                x, z, front = CX + dx, CZ + dz, dz > 17
                if helmet(dx, y, dz, 6.3, 3.7, 6.2) <= 1:
                    k.set(x, y, z, 'dark_oak_planks' if y == 6 else 'air')
                elif slit(dx, y) if front else abs(dx) <= 2 and y <= 4 or abs(dx) <= 3 and y in (8, 9):
                    k.set(x, y, z, 'tinted_glass' if front and y > 6 else BARS if y == 8 else 'air')
                elif abs(dx) > 5 and (dz in (15, 16) and y in (7, 8, 9) or dz in (16, 17) and y < 4):
                    k.set(x, y, z, 'air')
                else:
                    edge = front and (dx == 0 or any(slit(dx + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)))
                    seam = not front and dz < 15 and (dx == 0 and y > 9 or y in (6, 11) or y == 7 and abs(dx) < 5)
                    k.set(x, y, z, BASE if y == 1 else COPPER if edge else OLD if seam else NEW if y == 2 or y == 12 else SKIN)
    # The brush, held by a rail.
    for dx in range(-12, 13):
        for y in range(9, 21):
            r, t = math.hypot(dx, y - 8), math.degrees(math.atan2(y - 8, dx))
            if 7.1 < r <= 11.6 and 32 < t < 148:
                for dz in (16, 17):
                    k.soft(CX + dx, y, CZ + dz, COPPER if r <= 8 else 'red_concrete' if (t - 32) % 9 < 3.5 else 'red_wool')
    # Towards the sand: long cloths, and lights that count the rounds.
    for dx in (-5, 5):
        z = next(z for z in range(12, 17) if k.get(CX + dx, 8, CZ + z))
        k.fill(CX + dx, 5, CZ + z, CX + dx, 9, CZ + z, 'red_wool').set(CX + dx, 5, CZ + z, 'yellow_wool').set(CX + dx, 10, CZ + z, COPPER)
    for i, dx in enumerate((-2, -1, 1, 2)):
        k.set(CX + dx, 10, CZ + 13, 'waxed_copper_bulb[lit=%s]' % ('true' if i < 3 else 'false'))
    # Up to the room behind the eyes, and what is in it.
    for i in range(6):
        x, z = CX - 5, CZ + 20 - i
        k.fill(x, 1, z, x + 1, i, z, STONE if i else 'air').set(x, 1 + i, z, 'dark_oak_stairs[facing=north]').set(x + 1, 1 + i, z, 'dark_oak_stairs[facing=north]')
        k.air(x, 2 + i, z, x + 1, 4 + i + (i > 2), z)
    k.fill(CX + 3, 1, CZ + 14, CX + 5, 1, CZ + 14, 'dark_oak_stairs[facing=north]').fill(CX + 4, 1, CZ + 19, CX + 5, 2, CZ + 19, 'barrel[facing=up]').set(CX + 3, 1, CZ + 20, 'grindstone[face=floor,facing=west]')
    for dx in (-3, 3):
        k.set(CX + dx, 4, CZ + 17, LAMP).soft(CX + dx, 5, CZ + 17, OAK)
    k.fill(CX - 1, 7, CZ + 14, CX + 1, 7, CZ + 14, 'dark_oak_slab[type=top]').set(CX - 1, 8, CZ + 14, 'bell[attachment=floor,facing=south]').set(CX + 1, 8, CZ + 14, 'candle[candles=3,lit=true]')
    k.set(CX, 7, CZ + 15, 'dark_oak_stairs[facing=south]').set(CX + 3, 7, CZ + 19, 'barrel[facing=north]').set(CX + 4, 7, CZ + 19, 'target').set(CX + 4, 8, CZ + 19, 'lantern').set(CX + 2, 7, CZ + 19, 'decorated_pot')
    for dx in (-2, 2):
        hang(k, CX + dx, 11, CZ + 17, 18)


def boxes(k):
    """Over each of the other gates a box with a flat floor: guests in the west, music in the east, the winch of the portcullis in the north."""
    def at(way, u, t):
        gx, gz = GATES[way]
        return CX + gx * u - gz * t, CZ + gz * u + gx * t
    for way, cloth in (('west', 'red_wool'), ('east', 'cyan_wool')):
        for u in range(13, 18):
            for t in range(-3, 4):
                x, z = at(way, u, t)
                k.set(x, 11 - (u < 15), z, 'white_wool' if t % 2 else cloth)
                if u == 13:
                    k.set(x, 9, z, ('white_wool' if t % 2 else cloth) + '_stairs[facing=%s,half=top]' % way)
        for u, t in ((13, -3), (13, 3), (17, -3), (17, 3)):
            x, z = at(way, u, t)
            k.fill(x, 7, z, x, 9 if u == 13 else 10, z, OAK)
        x, z = at(way, 15, 0)
        hang(k, x, 9, z, 12)
    for t in (-2, -1, 1, 2):
        k.set(*(lambda p: (p[0], 7, p[1]))(at('west', 15, t)), 'red_wool_stairs[facing=west]')
        k.set(*(lambda p: (p[0], 7, p[1]))(at('east', 14, t)), 'note_block')
    for t, block in ((-2, 'bell[attachment=floor,facing=east]'), (2, 'jukebox')):
        x, z = at('east', 16, t)
        k.set(x, 7, z, block)
    # The north gate has teeth of iron, and a drum with a chain to pull them up.
    for t in (-1, 0, 1):
        x, z = at('north', 12, t)
        k.set(x, 5, z, BARS)
        if t:
            k.fill(x, 7, z, x, 8, z, 'iron_chain[axis=y]').set(x, 9, z, IRON)
    k.fill(CX - 3, 7, CZ - 12, CX - 3, 9, CZ - 12, IRON).fill(CX + 3, 7, CZ - 12, CX + 3, 9, CZ - 12, IRON).fill(CX - 2, 9, CZ - 12, CX + 2, 9, CZ - 12, 'stripped_dark_oak_log[axis=x]')
    k.fill(CX - 2, 7, CZ - 16, CX + 2, 8, CZ - 16, 'stripped_oak_log[axis=x]').set(CX - 3, 7, CZ - 16, IRON).set(CX + 3, 7, CZ - 16, IRON)


def sword(k):
    """The large one. Its point comes through into the pens below and the seats round the blade are broken."""
    lean = math.radians(7)
    for i in range(0, 72):
        for j in range(-14, 15):
            q, e = i / 2, j / 2
            blade, guard = q < 22, 22 <= q < 24
            half = min(2.5, 0.4 + q * 0.42) if blade else 6.5 if guard else 1.1 if q < 32 else math.sqrt(max(0, 4.4 - (q - 33.6) ** 2))
            if abs(e) > half:
                continue
            x, y = CX - 7.6 - q * math.sin(lean) + e * math.cos(lean), 1 + q * math.cos(lean) + e * math.sin(lean)
            for dz in (-16, -15, -14, -13) if guard and abs(e) < 6 or q > 32 and abs(e) < 1.6 else (-15, -14):
                k.set(x, y, CZ + dz, ('polished_andesite' if abs(e) < 0.6 else 'iron_block' if abs(e) < 1.8 else 'light_gray_concrete') if blade else (COPPER if abs(e) < 5.4 else OLD) if guard
                      else ('brown_wool' if int(q) % 3 else OAK) if q < 32 else COPPER)
    for dx, y, dz, block in ((-10, 9, -17, 'smooth_sandstone_slab'), (-6, 9, -16, 'cut_sandstone'), (-11, 7, -13, 'smooth_sandstone_slab'), (-5, 7, -13, 'smooth_sandstone_stairs[facing=west]'), (-6, 6, -12, 'cut_sandstone_slab'), (-4, 8, -16, 'cut_sandstone_slab')):
        k.soft(CX + dx, y, CZ + dz, block)


def flags(k):
    colours = ('cyan_wool', 'red_wool', 'yellow_wool', 'white_wool')
    for i, a in enumerate((7.5, 37.5, 142.5, 172.5, 292.5, 322.5, 352.5)):
        dx, dz = spot(a, 20.6)
        top = crown(a)
        k.fill(CX + dx, top + 1, CZ + dz, CX + dx, top + 7, CZ + dz, 'dark_oak_fence').set(CX + dx, top + 8, CZ + dz, COPPER)
        for j in range(1, 5):
            for y in range(3):
                if j < 4 or y != 1:
                    k.soft(CX + dx, top + 5 + y - (j > 2), CZ + dz + (j if dz < 0 else -j), colours[i % 4] if y != 1 else 'white_wool')


def rooms(k):
    """What stands in the ring under the seats: arms, a healer, pens and a hall for practice."""
    def put(a, r, *blocks, y=1):
        dx, dz = spot(a, r)
        for j, block in enumerate(blocks):
            k.set(CX + dx, y + j, CZ + dz, block.replace('<out>', away(dx, dz)).replace('<in>', BACK[away(dx, dz)])) if block else None
    spear, books = 'waxed_lightning_rod[facing=up]', 'chiseled_bookshelf[facing=<out>,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=true]'
    arms = ((OAK, spear, spear), (OAK, spear, spear), ('smithing_table',), ('barrel[facing=up]', 'lantern'), ('anvil[facing=<out>]',), (OAK, spear, spear), ('grindstone[face=floor,facing=<out>]',), ('chiseled_copper', 'decorated_pot'),
            ('stonecutter[facing=<out>]',), ('barrel[facing=<out>]', 'barrel[facing=up]'))
    for i, things in enumerate(arms):
        put(29 + 3.9 * i, 15.3, *things)
        if i % 3 == 2:
            put(29 + 3.9 * i, 15.3, ('red', 'cyan', 'yellow')[i // 3] + '_wall_banner[facing=<out>]', y=3)
    for a in (45, 60):
        put(a, 18.6, 'dark_oak_stairs[facing=<out>]')
    # The healer: couches with their heads to the wall and what is needed between them.
    for a, things in ((116, ('water_cauldron[level=3]',)), (128, ('dark_oak_planks', 'brewing_stand')), (140, (books, 'potted_red_tulip')), (150, ('composter[level=6]', 'azalea'))):
        put(a, 15.3, *things)
    for a in (122, 134, 145):
        put(a, 15.2, 'smooth_quartz_stairs[facing=<in>]')
        put(a, 16.2, 'white_wool_slab')
        put(a, 15.2, 'white_wall_banner[facing=<out>]', y=3)
    put(120, 18.6, 'barrel[facing=up]', 'flower_pot')
    put(135, 18.6, 'smooth_quartz_stairs[facing=<out>]')
    # Three pens behind bars. The gate of the last one hangs open.
    for a in (205, 217, 229):
        for r in (14.8, 15.4, 16.1, 16.8, 17.2):
            put(a, r, BARS, BARS, BARS)
    for a in range(205, 230, 2):
        if a not in (221, 223, 225):
            put(a, 17.2, BARS, BARS, BARS)
    for a, r, things in ((208, 15, ('hay_block[axis=y]',)), (211, 15, ('hay_block[axis=x]', 'hay_block[axis=x]')), (214, 15, ('bone_block[axis=x]',)), (220, 15, ('water_cauldron[level=2]',)), (225, 15, ('hay_block[axis=y]', 'skeleton_skull'))):
        put(a, r, *things)
    put(210, 18.6, 'barrel[facing=up]', 'lantern')
    # The hall for practice: men of straw, sacks to hit and rings to shoot at.
    for a in (299, 309, 319):
        put(a, 15.4, 'dark_oak_fence', 'hay_block[axis=y]', 'carved_pumpkin[facing=<out>]')
    for a, things in ((304, ('target', 'target')), (314, ('heavy_core',)), (324, ('iron_block', 'heavy_core')), (329, ('barrel[facing=up]', 'target'))):
        put(a, 15.3, *things)
    for a in (304, 314, 324):
        put(a, 17.2, 'brown_wool', 'iron_chain[axis=y]', 'iron_chain[axis=y]', y=2)
    put(315, 18.6, 'dark_oak_stairs[facing=<out>]')


def board(k):
    """The bounty board on the wall of the sand, beside the way in."""
    x, z = CX + 4, CZ + 11
    k.fill(x - 1, 1, z, x + 1, 1, z, OAK).fill(x - 1, 2, z, x + 1, 3, z, 'brown_terracotta').set(x - 1, 2, z, 'birch_planks').set(x + 1, 3, z, 'birch_planks').set(x, 2, z, 'bookshelf')
    k.fill(x - 1, 4, z, x + 1, 4, z, CU + '_slab').fill(x - 1, 1, z + 1, x + 1, 3, z + 1, FRAME)
    k.sign(x, 3, z - 1, 'dark_oak_wall_sign[facing=north]', 'BOUNTY BOARD', 'Take a hunt', 'earn a reward')


def signs(k):
    for s in (-1, 1):
        plate(k, CX + 3 * s, 3, CZ + 21, 'south', 'PRACTICE YARD', 'Fight here', 'before you', 'fight outside', wall=COPPER)
    names = {('east', 1): ('ARMOURY', 'Arms and tools'), ('east', -1): ('TRAINING HALL', 'Hit the straw'), ('west', 1): ('BEAST PENS', 'All empty', 'for now'), ('west', -1): ('HEALER', 'Sit down', 'and breathe'),
             ('north', 1): ('TRAINING HALL', 'Hit the straw'), ('north', -1): ('BEAST PENS', 'All empty', 'for now')}
    for (way, t), lines in names.items():
        gx, gz = GATES[way]
        look = {(0, 1): 'north', (0, -1): 'south', (1, 0): 'west', (-1, 0): 'east'}[(-gz * t, gx * t)]
        plate(k, CX + gx * 15 - gz * t, 2, CZ + gz * 15 + gx * t, look, *lines)
        # The name of the yard in a niche beside the gate.
        x, z = CX + gx * 21 - gz * 3 * t, CZ + gz * 21 + gx * 3 * t
        if (way, t) != ('north', -1):
            plate(k, x, 3, z, way, 'PRACTICE YARD', way.title() + ' gate')
    plate(k, CX - 3, 2, CZ + 16, 'east', 'TO THE SEATS', 'and the room', 'behind the eyes')
    for y, dz, way in ((3, -16, 'north'), (8, -13, 'south')):
        plate(k, CX - 8 - (y > 5), y, CZ + dz, way, 'A COPY', 'that came out', 'a little large')


def corner(k):
    """A hedge fills the gap between the arena and the wall of the town, where somebody could fall in and not get out."""
    leaf = {'azalea_leaves[persistent=true]': 3, 'flowering_azalea_leaves[persistent=true]': 1}
    for x, z, y0, y1 in ((71, -105, 2, 5), (72, -106, 2, 5), (72, -105, 1, 6), (72, -104, 2, 6), (73, -107, 2, 4), (73, -106, 1, 6), (73, -105, 1, 6), (73, -104, 2, 6), (74, -107, 2, 4), (74, -106, 1, 4), (74, -105, 1, 6), (74, -104, 1, 6),
                         (75, -105, 1, 6)):
        for y in range(y0, y1 + 1):
            k.soft(x, y, z, leaf)


def main():
    k = Piece('capitol_practice_yard')
    ring(k)
    head(k)
    boxes(k)
    sword(k)
    flags(k)
    rooms(k)
    board(k)
    signs(k)
    corner(k)
    k.mark('fight_centre', CX, 1, CZ).mark('player_start', CX, 1, CZ + 9).mark('mob_spawn_north', CX, 1, CZ - 7).mark('mob_spawn_west', CX - 7, 1, CZ).mark('mob_spawn_east', CX + 7, 1, CZ)
    k.mark('south_gate', CX, 1, CZ + 13).mark('east_gate', CX + 13, 1, CZ).mark('bounty_board', CX + 4, 2, CZ + 11).mark('behind_the_eyes', CX, 7, CZ + 17)
    k.marker('practice_yard.door', CX, 1, CZ + 22, 'south')
    k.entrance(CX, 1, CZ + 21).entrance(CX + 21, 1, CZ).entrance(CX - 21, 1, CZ).entrance(CX, 1, CZ - 21)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
