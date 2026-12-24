"""The Academy, where newcomers learn. An open book lies on a brick schoolhouse for a roof: its cover is the eaves, its ribbon hangs down over the door, one leaf is just being turned
and a quill stands at the end of the last line. Four classrooms are below and two rooms more inside the pages."""

import math
import sys

from capitol_south import BARS, BASE, CHAIN, CU, FROG, GOLD, LAMP, TRIM, Quarter, lamp, plate, seat
from joinery import curve
from places_local import Local

X0, X1, Z0, Z1, CZ = 13, 33, 70, 100, 85          # the outer face of the walls, and the line the book's spine lies on
BRICK = {'bricks': 7, 'granite': 1}
PLASTER, WOOD, DARK = 'polished_calcite', 'spruce_planks', 'dark_oak_planks'
PAGE, EDGE, INK = 'smooth_quartz', 'bone_block[axis=y]', 'gray_concrete'
PANE = 'light_blue_stained_glass'
RED = 'red_wool'


def leaf(d):
    """How high the open pages stand over the cover, d blocks from the spine, to half a block."""
    d = abs(d)
    v = 6.6 * math.sin(math.pi / 2 * d / 6) ** 0.75 if d <= 6 else 2.4 + 4.2 * (0.5 + 0.5 * math.cos(math.pi * (d - 6) / 12.5))
    return max(1.0, round(v * 2) / 2)


def front(k, L, half, windows, piers):
    """One side of the house: tuff foot, two storeys of brick between white piers, a course between them and a cornice under the book. L looks out of it."""
    L.fill(-half, 0, 0, half, 1, 1, BASE).fill(-half, 2, 0, half, 11, 0, BRICK).fill(1 - half, 1, 1, half - 1, 2, 1, DARK).fill(1 - half, 3, 1, half - 1, 11, 1, PLASTER)
    L.fill(-half, 6, 0, half, 6, 0, TRIM).fill(-half, 6, -1, half, 6, -1, 'smooth_quartz_slab[type=top]').fill(-half - 1, 11, -1, half + 1, 11, -1, 'smooth_quartz_stairs[facing=<in>,half=top]')
    L.fill(-half - 1, 0, -1, half + 1, 0, -1, BASE).fill(-half - 1, 1, -1, half + 1, 1, -1, 'polished_tuff_slab')
    for a in windows:
        for y, h in ((2, 3), (8, 3)):
            L.air(a - 1, y, 0, a + 1, y + h - 1, 0).fill(a - 1, y, 1, a + 1, y + h - 1, 1, PANE)
            L.fill(a - 1, y - 1, -1, a + 1, y - 1, -1, 'smooth_quartz_slab[type=top]' if y > 2 else 'polished_tuff')
            L.set(a - 1, y + h - 1, 0, 'brick_stairs[facing=<left>,half=top]').set(a + 1, y + h - 1, 0, 'brick_stairs[facing=<right>,half=top]')
            L.set(a, y + h, 0, TRIM if y < 6 else GOLD)
            if y > 6:
                L.set(a - 1, y, 0, 'potted_red_tulip').set(a + 1, y, 0, 'potted_azalea_bush')
    for a in piers:
        L.fill(a, 0, -1, a, 1, -1, BASE).set(a, 2, -1, 'chiseled_quartz_block').fill(a, 3, -1, a, 10, -1, 'quartz_pillar[axis=y]').set(a, 6, -1, TRIM).set(a, 11, -1, 'chiseled_quartz_block')


def house(k):
    k.fill(X0, 0, Z0, X1, 0, Z1, WOOD)
    west, east, north, south = Local(k, X0, CZ, 'west'), Local(k, X1, CZ, 'east'), Local(k, 23, Z0, 'north'), Local(k, 23, Z1, 'south')
    for L in (west, east):
        front(k, L, 15, (-12, -6, 6, 12), (-15, -9, -4, 4, 9, 15))
    for L in (north, south):
        front(k, L, 10, (-6, 0, 6), (-10, -3, 3, 10))
    # The way in: a white porch as deep as the book hangs over, a round head and a fanlight.
    for a in range(-4, 5):
        for y in range(12):
            r = math.hypot(a, max(0, y - 3))
            for b in (-1, 0, 1):
                if r <= 2.3 and y:
                    west.set(a, y, b, 'air')
                elif r <= 3.5 or b == -1:
                    west.set(a, y, b, BASE if y <= 1 else TRIM if r > 3.5 or b != -1 else 'chiseled_quartz_block' if a == 0 else 'calcite')
    for a in (-4, -3, 3, 4):
        west.fill(a, 0, -2, a, 1, -2, BASE).fill(a, 2, -2, a, 9, -2, 'quartz_pillar[axis=y]' if abs(a) == 4 else 'calcite')
    west.fill(-4, 10, -2, 4, 10, -2, 'chiseled_quartz_block').fill(-4, 11, -2, 4, 11, -2, TRIM).fill(-2, 0, -2, 2, 0, 1, 'polished_tuff')
    for a in (-1, 0, 1):
        west.set(a, 9, -1, GOLD if a == 0 else TRIM).set(a, 8, -1, PANE).set(a, 8, 0, PANE).set(a, 8, 1, PANE).set(a, 7, -1, PANE).set(a, 7, 0, PANE).set(a, 7, 1, PANE)
    # The back door to the lane.
    east.air(-1, 1, 0, 1, 3, 1).fill(-2, 0, -1, 2, 0, 1, 'polished_tuff').fill(-1, 1, -1, 1, 1, -1, 'air')
    east.fill(-2, 1, 0, -2, 4, 0, TRIM).fill(2, 1, 0, 2, 4, 0, TRIM).fill(-2, 4, -1, 2, 4, 0, TRIM).set(0, 4, -1, GOLD).fill(-2, 1, -1, -2, 3, -1, TRIM).fill(2, 1, -1, 2, 3, -1, TRIM)
    east.fill(-1, 8, 1, 1, 10, 1, PANE).air(-1, 8, 0, 1, 10, 0).set(0, 7, 0, TRIM).set(0, 11, 0, GOLD)
    for z in (74, 80, 90, 96):
        lamp(k, 11, 11, z)
    for z in (81, 89):
        k.set(12, 1, z, 'air')


def book(k):
    """The cover, the two halves of the pages with their edges in layers, the writing on them, the leaf in the air and the quill."""
    k.fill(10, 12, 67, 34, 12, 103, CU).fill(X0 + 1, 12, Z0 + 1, X1 - 1, 12, Z1 - 1, DARK)
    for x, sx in ((10, 1), (34, -1)):
        for z, sz in ((67, 1), (103, -1)):
            for i in range(4):
                k.set(x + sx * i, 12, z, GOLD).set(x, 12, z + sz * i, GOLD)
            k.set(x + sx, 12, z + sz, GOLD)
    k.fill(10, 11, 84, 12, 11, 86, CU).fill(10, 11, 85, 12, 11, 85, GOLD).fill(X1 + 1, 11, 84, X1 + 1, 11, 86, CU)
    for z in range(68, 103):
        d = z - CZ
        h = leaf(d)
        low = min(leaf(d - 1), leaf(d + 1), h) if abs(d) < 17 else 0
        for x in range(11, 34):
            for y in range(math.ceil(h)):
                half = y + 1 > h
                deep = int(h - y)
                if x in (11, 33):
                    slit = deep == 2 and 4 <= abs(d) <= 13 and y > 0 and d % 4
                    k.set(x, 13 + y, z, PAGE + '_slab' if half else PANE if slit else PAGE if deep % 2 == 0 else EDGE)
                elif y >= low - 1.01 or abs(d) in (0, 1, 17):
                    k.set(x, 13 + y, z, PAGE + '_slab' if half else PAGE)
    k.fill(10, 13, 85, 33, 13, 85, RED)
    ink(k)
    turned(k)
    quill(k)
    # The ribbon.
    k.fill(10, 12, 84, 10, 13, 86, RED).fill(10, 8, 84, 10, 11, 86, RED).set(10, 7, 84, RED).set(10, 7, 86, RED).set(10, 9, 85, GOLD)


def ink(k):
    """What is written, seen from the avenue: words on both pages, a picture at the head of the left one."""
    def dot(x, z, block):
        h = leaf(z - CZ)
        k.set(x, 13 + math.ceil(h) - 1, z, block if h == int(h) else block + '_slab')
    for x in range(14, 32, 2):
        for side in (-1, 1):
            at, end = 3, 15
            if side < 0 and x > 21 or side > 0 and x < 18:
                continue
            while at < end:
                n = (2, 4, 3, 5, 3)[(x * 5 + at * 3 + side) % 5]
                for i in range(at, min(at + n, end)):
                    d = i if side > 0 else 18 - i
                    if not (side > 0 and x == 18 and d > 7):
                        dot(x, CZ + side * d, INK)
                at += n + 1
    rows = ['bbbbbbybbbb', 'bbbbbyyybbb', 'bwwbbbybbbb', 'bbbbbbbbggb', 'bbggbbbgggg', 'bggggbggggg', 'ggggggggggg', 'cccccccccgg', 'ccccccccccc']
    key = {'b': 'light_blue_concrete', 'y': 'yellow_concrete', 'w': 'white_concrete', 'g': 'lime_concrete', 'c': 'blue_concrete'}
    for i, row in enumerate(rows):
        for j, c in enumerate(row):
            dot(31 - i, 71 + j, key[c])


def turned(k):
    """One leaf in the air between the two halves, further over at its near end."""
    for x in range(12, 33):
        u = (x - 12) / 20
        p = ((85.0, 14.0), (88.5 - 2 * u, 20.0 + u), (80.0 + 3 * u, 23.0 + 2 * u), (77.0 + 5 * u, 29.5 + 2.5 * u))
        for i in range(140):
            t = i / 139
            z, y = (sum(c * q[j] for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), p)) for j in (0, 1))
            word = x % 3 == 1 and 14 < x < 31 and 0.3 < t < 0.92 and int(t * 26 + x) % 6
            k.set(x, round(y), round(z), 'light_gray_concrete' if word else PAGE)


def quill(k):
    """A feather with its nib on the paper, turned a little so that it shows from both streets."""
    at = lambda t: (18.4 + 6.5 * t, 19.0 + 20 * t - 1.5 * t * t, 93 + 3.5 * t + 4.5 * t * t)  # noqa: E731
    for i in range(400):
        t = i / 399
        x, y, z = at(t)
        w = 0 if t < 0.2 else 3.4 * math.sin(math.pi * min(1.0, ((t - 0.2) / 0.8)) ** 0.62) ** 0.8
        for j in range(-14, 15):
            v = j / 14
            a = v * w
            # The barbs slant to the tip and stand apart here and there.
            if abs(v) > 0.55 and int(t * 24 + (v > 0) * 2) % 5 == 0:
                continue
            k.set(x + a * 0.45, y + abs(a) * 0.5 - a * 0.32, z + a * 0.86, 'white_wool' if v < 0.25 else 'light_gray_wool' if v > 0.8 else 'white_wool')
    curve(k, [at(i / 12) for i in range(12)], 'smooth_quartz')
    k.line((18, 18, 93), at(0.12), GOLD).set(18, 18, 93, 'black_concrete')


def floors(k):
    """The upper floor with its well, the walls between the rooms and the three stairs."""
    k.fill(X0 + 2, 6, Z0 + 2, X1 - 2, 6, Z1 - 2, WOOD)
    for x in range(X0 + 2, X1 - 1):
        for z in range(80, 91):
            k.set(x, 0, z, 'polished_tuff' if z in (80, 90) else 'dark_oak_planks' if (x + z) % 4 == 0 or (x - z) % 4 == 0 else 'birch_planks')
    for z, y1 in ((79, 11), (91, 11)):
        k.fill(X0 + 2, 1, z, X1 - 2, 2, z, DARK).fill(X0 + 2, 3, z, X1 - 2, y1, z, PLASTER).fill(X0 + 2, 6, z, X1 - 2, 6, z, 'dark_oak_log[axis=x]')
        for y in (1, 7):
            k.fill(20, y, z, 23, y + 2, z, 'air').fill(20, y + 3, z, 23, y + 3, z, 'dark_oak_slab[type=top]')
            for x in (19, 24):
                k.fill(x, y, z, x, y + 3, z, 'stripped_dark_oak_log[axis=y]')
    for z in (72, 75, 78, 81, 89, 92, 95, 98):
        for y in (5, 11):
            k.fill(X0 + 2, y, z, X1 - 2, y, z, 'stripped_dark_oak_log[axis=x]')
    k.air(18, 5, 83, 28, 6, 87)
    k.flight(23, 1, 84, 'east', 6, 3, 'polished_tuff_stairs', under='polished_tuff', head=5)
    for x in range(17, 29):
        k.set(x, 7, 82, BARS).set(x, 7, 88, BARS)
    k.fill(17, 7, 83, 17, 7, 87, BARS)
    for x in (17, 23, 28):
        for z in (82, 88):
            k.fill(x, 1, z, x, 5, z, 'stripped_dark_oak_log[axis=y]').set(x, 7, z, 'dark_oak_fence').set(x, 8, z, 'lantern' if x != 23 else 'potted_fern')
    k.flight(30, 7, 83, 'north', 6, 2, 'dark_oak_stairs', head=5)
    k.flight(31, 7, 87, 'south', 6, 2, 'dark_oak_stairs', head=5)
    for z0, z1, end in ((79, 83, 84), (87, 91, 86)):
        k.fill(29, 13, z0, 29, 13, z1, 'dark_oak_fence').fill(29, 13, end, 31, 13, end, 'dark_oak_fence')


def hall(k):
    # A copy under glass: an island with a hill, a pond, a tree and a doorway no bigger than a cup.
    k.disc(20, 1, 85, 2.4, 'chiseled_tuff_bricks').disc(20, 1, 85, 1.5, 'dirt').disc(20, 2, 85, 2.4, 'grass_block')
    k.set(21, 2, 84, 'water').set(21, 2, 83, 'sand').set(20, 3, 86, 'mossy_cobblestone').set(21, 3, 86, 'stone').set(21, 4, 86, 'calcite').set(21, 3, 87, 'mossy_cobblestone_slab').set(22, 3, 86, 'cobblestone_slab')
    k.set(18, 3, 85, 'azalea').set(19, 3, 84, 'bush').set(19, 3, 86, 'firefly_bush').set(20, 3, 84, 'short_grass').set(19, 3, 85, 'waxed_oxidized_lightning_rod[facing=up]')
    k.set(20, 5, 85, FROG).fill(20, 6, 85, 20, 11, 85, CHAIN)
    # The desk by the door and the board on the wall behind it.
    for x in (18, 19, 20):
        k.set(x, 1, 88, 'dark_oak_stairs[facing=south,half=top]' if x != 19 else 'dark_oak_planks')
    k.set(18, 2, 88, 'bell[attachment=floor,facing=north]').set(20, 2, 88, 'lantern').set(17, 1, 88, 'dark_oak_planks').set(17, 2, 88, 'potted_blue_orchid')
    for x in (16, 17, 18):
        for y in (1, 2, 3):
            k.set(x, y, 91, 'spruce_planks')
    k.set(15, 1, 90, 'barrel[facing=north]').set(15, 2, 90, 'decorated_pot')
    k.mark('reception_board', 17, 2, 90).mark('greeter', 16, 1, 82)
    seat(k, 27, 1, 80, 'south', 3, 'dark_oak_stairs')
    for x in (25, 26, 29, 30):
        k.set(x, 1, 90, 'bookshelf').set(x, 2, 90, 'bookshelf').set(x, 3, 90, 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true]')
    k.set(16, 1, 80, 'moss_block').set(16, 2, 80, 'azalea').set(15, 1, 80, 'moss_block').set(15, 2, 80, 'flowering_azalea')
    for x, z in ((16, 81), (16, 89), (26, 81), (26, 89), (30, 81), (30, 89)):
        k.set(x, 4, z, LAMP)
    for x, z in ((19, 81), (19, 89), (25, 81), (25, 89)):
        k.set(x, 10, z, LAMP)
    seat(k, 15, 7, 84, 'east', 3, 'dark_oak_stairs')


def desks(k, rows, z, y, wood='spruce'):
    """Rows of desks that look east, two to a desk."""
    for x in rows:
        for a in z:
            k.set(x, y, a, wood + '_slab[type=top]').set(x, y, a + 1, wood + '_stairs[facing=west,half=top]')
            for c in (a, a + 1):
                k.set(x - 1, y, c, wood + '_stairs[facing=west]')
            k.set(x, y + 1, a + (x // 3 + a) % 2, 'candle[candles=%d,lit=true]' % (1 + (x + a) % 3))


def classrooms(k):
    # Fields: beds with a ditch between them, and one row of wheat from the seed to the ear.
    k.fill(26, 1, 72, 31, 1, 78, 'farmland[moisture=7]').fill(26, 1, 72, 26, 1, 78, 'polished_tuff').fill(27, 1, 75, 31, 1, 75, 'water')
    for z, crop in ((72, 'wheat[age=7]'), (73, 'carrots[age=7]'), (74, 'potatoes[age=7]'), (76, 'beetroots[age=3]'), (77, 'torchflower')):
        k.fill(27, 2, z, 31, 2, z, crop)
    for i, x in enumerate(range(27, 32)):
        k.set(x, 2, 78, 'wheat[age=%d]' % (0, 2, 4, 6, 7)[i])
    k.set(26, 2, 75, 'lantern').set(25, 1, 72, 'composter[level=6]').set(24, 1, 72, 'barrel[facing=up]').set(25, 1, 78, 'hay_block[axis=y]').set(25, 2, 78, 'carved_pumpkin[facing=west]').set(24, 1, 78, 'hay_block[axis=x]')
    for x in (28, 30):
        for z in (73, 77):
            k.set(x, 5, z, FROG)
    # Mines: the layers of the ground from the bottom up with an ore of each in them, behind props.
    strata = ['dDrDgDd', 'DrdDDlD', 'tcStiSt', 'SiScSSe', 'cSSiSkS']
    ore = {'d': 'deepslate_diamond_ore', 'D': 'deepslate', 'r': 'deepslate_redstone_ore', 'g': 'deepslate_gold_ore', 'l': 'deepslate_lapis_ore', 't': 'tuff', 'c': 'copper_ore', 'S': 'stone', 'i': 'iron_ore', 'e': 'emerald_ore', 'k': 'coal_ore'}
    for j, row in enumerate(strata):
        for i, c in enumerate(row):
            k.set(31, 1 + j, 92 + i, ore[c])
            if (i + j * 2) % 5 == 0 and j < 2:
                k.soft(30, 1 + j, 92 + i, ore[c])
    for z in (92, 98):
        k.fill(29, 1, z, 29, 4, z, 'oak_log[axis=y]')
    k.fill(29, 5, 92, 29, 5, 98, 'oak_log[axis=z]').set(29, 4, 93, 'oak_stairs[facing=north,half=top]').set(29, 4, 97, 'oak_stairs[facing=south,half=top]').set(29, 4, 95, 'lantern[hanging=true]')
    for x in range(26, 31):
        k.soft(x, 1, 95, 'rail[shape=east_west]')
    k.set(28, 1, 97, 'grindstone[face=floor,facing=north]').set(28, 1, 93, 'stonecutter[facing=west]').set(27, 1, 98, 'barrel[facing=up]').set(26, 1, 98, 'barrel[facing=north]').set(27, 2, 98, 'lantern').set(26, 1, 92, 'raw_iron_block').set(27, 1, 92, 'raw_copper_block').set(27, 2, 92, 'cobblestone_slab')
    desks(k, (17, 20, 23), (73, 76), 1)
    desks(k, (17, 20, 23), (93, 96), 1, 'oak')
    # Boards on the outer walls between the windows.
    for z, face in ((72, 'south'), (98, 'north')):
        for x0 in (20, 25):
            k.fill(x0, 2, z, x0 + 1, 4, z, 'black_concrete').fill(x0, 1, z, x0 + 1, 1, z, 'dark_oak_slab[type=top]').set(x0, 2, z, 'gray_concrete')
    # Doorways, up one flight: a small one that works on a stage, and benches in steps before it.
    k.fill(27, 7, 72, 31, 7, 78, 'dark_oak_slab[type=bottom]')
    for a, y in ((-1, 7), (0, 7), (1, 7), (-2, 8), (2, 8), (-2, 9), (2, 9), (-2, 10), (2, 10), (-1, 11), (0, 11), (1, 11)):
        k.set(29, y, 75 + a, 'waxed_weathered_cut_copper' if (a + y) % 2 else CU)
    k.fill(29, 8, 74, 29, 10, 76, 'light_blue_stained_glass').set(30, 9, 75, FROG).set(30, 8, 75, 'waxed_copper_grate').set(30, 7, 75, 'waxed_copper_block')
    k.set(27, 8, 77, 'lectern[facing=west]').set(28, 7, 72, 'waxed_copper_block').set(28, 8, 72, 'waxed_copper_bulb[lit=true]')
    for i, x in enumerate((24, 21, 18)):
        for z in list(range(73, 75)) + list(range(76, 78)):
            if i:
                k.fill(x, 7, z, x + 1, 6 + i, z, 'spruce_planks')
            k.set(x, 7 + i, z, 'spruce_stairs[facing=west]')
        if i:
            k.set(x + 1, 7, 75, 'spruce_stairs[facing=west]').fill(x, 7, 75, x, 6 + i, 75, 'spruce_planks')
    k.fill(18, 7, 75, 19, 7, 75, 'spruce_planks').set(19, 8, 75, 'spruce_stairs[facing=west]').set(20, 7, 75, 'air').set(22, 7, 75, 'spruce_stairs[facing=west]').set(21, 7, 75, 'spruce_planks').set(20, 7, 75, 'spruce_planks')
    # Trophies: heads on the wall and cups on their stands.
    k.fill(31, 7, 93, 31, 11, 98, 'dark_oak_planks')
    for y, z, head in ((10, 94, 'creeper_wall_head'), (10, 96, 'zombie_wall_head'), (8, 95, 'skeleton_wall_skull'), (8, 97, 'piglin_wall_head'), (10, 98, 'wither_skeleton_wall_skull')):
        k.set(31, y, z, 'red_nether_bricks').set(30, y, z, head + '[facing=west]')
    for x, z, cup in ((17, 97, 'gold_block'), (20, 97, 'waxed_copper_golem_statue[facing=north]'), (26, 97, 'gold_block'), (23, 97, 'dragon_head[rotation=0]'), (17, 93, 'decorated_pot'), (26, 93, 'waxed_oxidized_copper_golem_statue[facing=south]')):
        k.set(x, 7, z, 'chiseled_quartz_block').set(x, 8, z, cup)
        if cup == 'gold_block':
            k.set(x, 8, z, 'polished_blackstone_wall').set(x, 9, z, 'gold_block').set(x - 1, 9, z, 'waxed_lightning_rod[facing=west]').set(x + 1, 9, z, 'waxed_lightning_rod[facing=east]')
    seat(k, 21, 7, 94, 'south', 3, 'dark_oak_stairs')
    for y in (4, 10):
        for x in (18, 25):
            for z in (74, 76, 94, 96):
                if z in (74, 96) and k.empty(x, y, z):
                    k.set(x, y + 1, z, 'dark_oak_slab[type=top]').set(x, y, z, LAMP)


def pages(k):
    """The two rooms in the book: a library in the left half, and in the right the desks of those who write it, with a ladder out through a blot."""
    for x in range(13, 29):
        if x % 5 != 2:
            k.set(x, 13, 70, 'bookshelf').set(x, 14, 70, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_5_occupied=true]' if x % 3 else 'bookshelf')
    for x0 in (15, 22):
        k.fill(x0, 13, 73, x0 + 4, 15, 73, 'bookshelf').fill(x0, 16, 73, x0 + 4, 16, 73, 'dark_oak_slab').set(x0 + 1, 14, 73, 'decorated_pot').set(x0 + 3, 15, 73, 'chiseled_bookshelf[facing=south,slot_2_occupied=true,slot_4_occupied=true]')
        k.set(x0 - 1, 13, 73, 'stripped_dark_oak_log[axis=y]').fill(x0 - 1, 14, 73, x0 - 1, 15, 73, 'stripped_dark_oak_log[axis=y]').set(x0 - 1, 16, 73, 'lantern')
        k.table(x0, 13, 77, 4, 2, 'dark_oak').set(x0 + 1, 14, 77, 'candle[candles=3,lit=true]').set(x0 + 3, 14, 78, 'lantern')
        for i in range(4):
            k.chair(x0 + i, 13, 76, 'south', 'dark_oak_stairs').chair(x0 + i, 13, 79, 'north', 'dark_oak_stairs')
    k.rug(13, 75, 27, 80, 13, 'red', 'yellow')
    k.set(12, 13, 76, 'lectern[facing=east]').set(12, 13, 78, 'potted_fern').set(12, 13, 74, 'barrel[facing=up]')
    for z in (89, 92, 97):
        for x in (18, 22, 26):
            way = 'north' if z != 97 else 'south'
            k.set(x, 13, z, 'lectern[facing=%s]' % way).set(x + 1, 13, z, 'dark_oak_slab[type=top]').set(x + 1, 14, z, 'candle[candles=2,lit=true]').set(x + 1, 13, z + (1 if way == 'north' else -1), 'dark_oak_stairs[facing=%s]' % ('south' if way == 'north' else 'north'))
    for x in range(13, 29, 3):
        k.set(x, 13, 100, 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_3_occupied=true]').set(x + 1, 13, 100, 'barrel[facing=north]').set(x, 14, 100, 'candle[candles=3,lit=true]')
    k.fill(14, 13, 97, 14, 17, 97, 'dark_oak_log[axis=y]')
    top = 13 + math.ceil(leaf(96 - CZ)) - 1
    for a in (-1, 0, 1):
        for c in (-1, 0, 1):
            h = leaf(96 + c - CZ)
            k.set(14 + a, 13 + math.ceil(h) - 1, 96 + c, 'black_concrete' if h == int(h) else 'black_concrete_slab')
    k.fill(14, 13, 96, 14, top, 96, 'ladder[facing=north]').set(14, top + 1, 96, 'air')
    k.set(16, 13, 94, 'cauldron').set(12, 13, 93, 'black_glazed_terracotta').set(12, 14, 93, 'black_stained_glass').set(12, 13, 90, 'potted_azalea_bush')
    for x in (15, 20, 25, 30):
        for z in (72, 78, 91, 97):
            top = next(y for y in range(15, 22) if not k.empty(x, y, z))
            if 'slab' in k.get(x, top, z):
                k.set(x, top - 1, z, PAGE)
                top -= 1
            if k.empty(x, 13, z):
                lamp(k, x, top - 1, z, drop=max(0, top - 17))


def signs(k):
    plate(k, 10, 3, 82, 'west', 'ACADEMY', 'New here?', 'Start inside')
    plate(k, 10, 3, 88, 'west', 'ACADEMY', 'Four classrooms', 'and two rooms', 'in the book')
    plate(k, 34, 2, 82, 'east', 'ACADEMY', 'Back door')
    plate(k, 19, 2, 90, 'north', 'RECEPTION', 'Ask about', 'anything')
    plate(k, 22, 2, 82, 'west', 'UPSTAIRS', 'Doorways left', 'Trophies right', 'Library above')
    # A name at each room's door and a tip on the wall inside.
    plate(k, 18, 2, 80, 'south', 'FIELDS', 'How to grow', 'what you eat')
    plate(k, 18, 2, 90, 'north', 'MINES', 'How to dig and', 'come back')
    plate(k, 18, 8, 80, 'south', 'DOORWAYS', 'How to mend one')
    plate(k, 18, 8, 90, 'north', 'TROPHIES', 'Each came home', 'with somebody')
    plate(k, 19, 2, 72, 'south', 'Water feeds the', 'soil four', 'blocks around')
    plate(k, 18, 2, 78, 'north', 'Ripe wheat is', 'gold. Cut it', 'and sow again')
    plate(k, 25, 2, 92, 'south', 'Diamonds lie', 'deep down. Take', 'an iron pickaxe')
    plate(k, 18, 2, 92, 'south', 'Never dig', 'straight down', 'or straight up')
    plate(k, 25, 8, 78, 'north', 'Set the pieces,', 'cool it, power', 'it, step in')
    plate(k, 25, 8, 92, 'south', 'Ask a friend.', 'Two of you', 'bring home more')
    k.marker('academy.door', 9, 1, 85, 'west')


def main():
    k = Quarter('capitol_academy')
    book(k)
    house(k)
    floors(k)
    classrooms(k)
    hall(k)
    pages(k)
    signs(k)
    k.entrance(12, 1, 85).entrance(34, 1, 85)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
