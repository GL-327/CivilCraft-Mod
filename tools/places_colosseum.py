"""The places round The Colosseum (B11). The copy was made from a postage stamp, and what stands on its hills is what lay round the stamp on somebody's table: a folding loupe
over the stamp itself, an album that stands open like a wall, a hand stamp in its ink with a temple between its plates, a coil of stamps that unrolls into a street of shops
and a pair of tweezers that holds tomorrow's bill over the yard where it is read. copy_b11.py calls draw(c).

Two inks, carmine and cream, on white paper. Whatever is paper has a bitten edge."""

import math

from joinery import LETTERS, curve, field, ragged, winding
from places_kilnworld import Potter, finish
from places_sculpt import hung, spill
from places_stoppedstorm import limb

HATCH, CARMINE, GILT, PAGE = 'cc:colosseum_hatch', 'cc:colosseum_carmine', 'cc:colosseum_gilt', 'cc:colosseum_paper'
CREAM = {'smooth_sandstone': 6, 'cut_sandstone': 2}
WHITE = {'white_concrete': 7, 'calcite': 1}
INK = {'red_terracotta': 6, CARMINE: 2}
BRASS = {'waxed_copper_block': 5, 'waxed_cut_copper': 2}
STEEL = 'iron_block'
WOOD = {'dark_oak_planks': 5, 'stripped_dark_oak_wood[axis=y]': 2}
BOARD = {'spruce_planks': 6, 'oak_planks': 1}
LAND = {HATCH: 6, 'grass_block': 1, 'coarse_dirt': 1}

MOTIFS = {
    'bull': '..#.....#..|..##...##..|...#####...|..#######..|..#.###.#..|...#####...|....###....|....#.#....|.....#.....',
    'galley': '.....#.....|....###....|..#######..|..#######..|....###....|.....#....#|#.........#|###########|.#########.|..#.#.#.#..',
    'mask': '..#######..|.#########.|###########|##..###..##|##..###..##|###########|####...####|.##.....##.|.###...###.|...#####...',
    'laurel': '....#.#....|..##...##..|.##.....##.|##.......##|##.......##|##.......##|.##.....##.|..##...##..|....###....',
    'pine': '...#####...|.#########.|###########|.#########.|.....#.....|.....#.....|.....#.....|.....#.....|....###....|###########',
    'sun': '.....#.....|.#...#...#.|..#.###.#..|....###....|...#####...|#.#######.#|...#####...|....###....|..#.###.#..|.#...#...#.|.....#.....',
    'column': '.#########.|..#######..|...#.#.#...|...#.#.#...|...#.#.#...|...#.#.#...|...#.#.#...|...#.#.#...|..#######..|.#########.',
    'temple': '.....#.....|...#####...|.#########.|###########|.#.#.#.#.#.|.#.#.#.#.#.|.#.#.#.#.#.|.#.#.#.#.#.|###########|###########',
    'arena': '###########|#.#.#.#.#.#|#.#.#.#.#.#|###########|#.#.#.#.#.#|#.#.#.#.#.#|###########|#.#.#.#.#.#|#.#.#.#.#.#|###########'}


def bitten(u, v, w, h):
    """Whether a cell of a stamp's outermost course is one of the round bites."""
    e = min(u, w - 1 - u, v, h - 1 - v)
    if e:
        return False
    along = u if v in (0, h - 1) else v
    n = w if v in (0, h - 1) else h
    return (along - (n % 3) // 2) % 3 == 1 or (u in (0, w - 1) and v in (0, h - 1))


def stamp(put, w, h, motif=None, ink=INK, ground=None, value='1'):
    """A stamp w wide and h high: put(u, v, block) sets a cell counted from its lower left. A bitten edge, a white margin, a frame in ink, a picture and its value."""
    rows = MOTIFS[motif].split('|') if motif else []
    pw, ph = 11, len(rows)
    ox, oy = (w - pw) // 2, (h - ph) // 2 + (1 if h - ph > 6 else 0)
    for u in range(w):
        for v in range(h):
            if bitten(u, v, w, h):
                continue
            e = min(u, w - 1 - u, v, h - 1 - v)
            what = WHITE
            if e == 2:
                what = ink
            elif e > 2:
                what = ground or {'smooth_sandstone': 1}
                i, j = u - ox, h - 1 - v - (h - ph - oy)
                if 0 <= i < pw and 0 <= j < ph and rows[j][i] == '#':
                    what = ink
            put(u, v, what)
    glyph = LETTERS[value].split()
    if w > 14 and h > 18:
        for j, row in enumerate(glyph):
            for i, dot in enumerate(row):
                if dot == '#':
                    put(w - 7 + i, 8 - j, ink)


def ground(k, mix=LAND, depth=5, seed=0.4):
    return field(k, lambda x, z: None if ragged(k, x, z, depth, seed) < 0 else (0, mix))


# the loupe


def booth(c):
    W, H, D = 31, 30, 31
    b = c.build('colosseum_stamp_booth', (W, H, D), 'a folding loupe as big as a house, set down over the stamp the copy was made from: a brass foot with a rule along it, a back with a stair in it and '
                'a lens to stand on and look through')
    k = Potter(b)
    cx = 15
    k.disc(cx, 0, 15, 15.4, CREAM)
    k.disc(cx, 0, 15, 14.2, {GILT: 4, 'sand': 1})
    # the foot: a brass plate with an opening, and along the opening a rule
    for x in range(2, 29):
        for z in range(2, 29):
            inner = 7 <= x <= 23 and 7 <= z <= 26
            if not inner:
                k.set(x, 1, z, BRASS)
                if x in (6, 24) and 7 <= z <= 26:
                    k.set(x, 1, z, 'black_concrete' if z % 5 == 2 else 'white_concrete')
                if z == 27 and 7 <= x <= 23:
                    k.set(x, 1, z, 'black_concrete' if x % 5 == 0 else 'white_concrete')
            else:
                k.set(x, 0, z, 'black_concrete')
    # the stamp under it, held down by four pins
    stamp(lambda u, v, what: k.set(8 + u, 1, 25 - v, what), 15, 18, 'arena')
    for x, z in ((9, 9), (21, 9), (9, 24), (21, 24)):
        k.set(x, 2, z, 'waxed_copper_block').set(x, 3, z, 'lightning_rod[facing=up]')
    k.air(14, 1, 28, 16, 1, 28).set(14, 1, 28, 'waxed_cut_copper_stairs[facing=north]').set(15, 1, 28, 'waxed_cut_copper_stairs[facing=north]').set(16, 1, 28, 'waxed_cut_copper_stairs[facing=north]')
    # the back of it, thick enough for a stair: two flights inside, a door on the west side of the foot
    k.fill(2, 2, 2, 28, 15, 6, BRASS).air(4, 2, 3, 26, 15, 5)
    for x in range(2, 29):
        for y in (2, 15):
            k.set(x, y, 6, 'waxed_cut_copper')
    for x in range(5, 26, 5):
        k.fill(x, 5, 6, x + 1, 11, 6, 'orange_stained_glass')
    k.air(3, 2, 6, 4, 4, 6).set(2, 5, 6, 'waxed_copper_block')
    k.fill(4, 1, 3, 26, 1, 5, BOARD)
    k.flight(8, 2, 3, 'east', 7, 2, 'spruce_stairs')
    k.fill(15, 8, 3, 17, 8, 5, BOARD).fill(15, 2, 5, 15, 7, 5, 'stripped_spruce_log[axis=y]')
    k.set(16, 9, 5, 'air')
    k.fill(18, 8, 3, 18, 8, 5, BOARD)
    for i in range(1, 8):
        for z in (3, 4):
            k.air(18 + i, 9 + i, z, 18 + i, 12 + i, z)
            k.set(18 + i, 8 + i, z, 'spruce_stairs[facing=east]')
            if i > 1:
                k.set(18 + i, 7 + i, z, 'spruce_stairs[facing=west,half=top]')
    k.set(6, 2, 3, 'barrel[facing=up]').set(6, 3, 3, 'lantern').set(20, 2, 3, 'lantern').set(16, 9, 3, 'lantern')
    # hinges at both folds
    for z, y in ((2, 1), (2, 16)):
        for x in range(1, 30):
            k.set(x, y, 1, 'iron_block' if x % 7 else 'polished_deepslate')
            k.set(x, y, 2, 'iron_block' if x % 7 else 'polished_deepslate')
    # the plate with the lens
    for x in range(2, 29):
        for z in range(2, 28):
            r = math.hypot(x - cx, z - 16.5)
            if 25 <= x <= 26 and 3 <= z <= 4:
                k.air(x, 16, z, x, 16, z)
                continue
            if r <= 9.4:
                k.set(x, 16, z, 'glass')
                if r <= 6.6:
                    k.set(x, 17, z, 'glass').set(x, 15, z, 'glass')
            elif r <= 11.2:
                k.set(x, 16, z, 'waxed_cut_copper').set(x, 17, z, 'waxed_cut_copper_slab[type=bottom]')
            else:
                k.set(x, 16, z, BRASS)
            if x in (2, 28) or z == 27:
                k.set(x, 17, z, 'waxed_cut_copper_slab[type=bottom]')
    for z in (3, 4):
        k.set(25, 15, z, 'spruce_stairs[facing=east]').set(26, 16, z, BRASS)
    # two struts so the plate does not look as if it floats
    for x in (2, 28):
        k.fill(x, 2, 26, x, 15, 27, BRASS).set(x, 2, 26, 'iron_block').set(x, 15, 26, 'iron_block')
    for x, z in ((4, 25), (26, 25), (4, 7), (26, 7)):
        k.set(x, 17, z, 'lantern')
    # the seller's pitch at the front corner
    k.fill(24, 2, 21, 26, 2, 21, 'spruce_slab[type=top]').set(24, 3, 21, 'white_carpet').set(26, 3, 21, 'candle[candles=2,lit=true]').set(26, 2, 23, 'spruce_stairs[facing=south]').set(4, 2, 22, 'barrel[facing=up]').set(4, 2, 23, 'barrel[facing=up]')
    k.loot(4, 2, 21, 'east')
    b.note(15, 1, 7, 'Postage', 'Printed in two inks, perforated on all four sides. Value in the corner. Not valid for the return journey.',
           'Franked with the date of the games, which is tomorrow. If you go up and look down through the glass you can see the arena in it and the people in the arena. There are none.',
           'It has been through the post once. It was kept as a curiosity and then it was kept as something else.', facing='south')
    return finish(k)


# the album


def bill_wall(c):
    W, H, D = 83, 52, 45
    b = c.build('colosseum_bill_wall', (W, H, D), 'a stamp album that stands open on a hill, forty high: eight stamps on two pages, one gone from its place and lying against the foot of the page, a '
                'gallery to post new ones from and rooms in the thickness of the pages for whoever does it')
    k = Potter(b)
    ground(k, seed=1.7)
    k.path([(41, 44), (41, 30), (30, 24)], 4, {GILT: 4, 'sand': 1}).path([(41, 30), (56, 24)], 4, {GILT: 4, 'sand': 1})
    cx, z0, z1, high = 41, 8, 19, 42
    # covers, page blocks and the gutter between them
    k.fill(2, 0, z0 - 3, 80, 0, z1 + 1, CREAM)
    for x in range(3, 80):
        if abs(x - cx) > 2:
            k.fill(x, 1, z0 - 2, x, high + 2, z0 - 1, {'brown_terracotta': 9, 'brown_concrete': 1})
    for x in (3, 4, 78, 79):
        k.fill(x, 1, z0 - 2, x, high + 2, z1 + 1, {'brown_terracotta': 9, 'brown_concrete': 1})
    k.fill(cx - 3, 1, z0 - 3, cx + 3, high + 2, z0 - 2, {'brown_terracotta': 9, 'brown_concrete': 1})
    for y in (6, 14, 28, 38):
        k.fill(cx - 3, y, z0 - 4, cx + 3, y + 1, z0 - 4, 'yellow_terracotta').fill(cx - 4, y, z0 - 3, cx - 4, y + 1, z0 - 3, 'yellow_terracotta').fill(cx + 4, y, z0 - 3, cx + 4, y + 1, z0 - 3, 'yellow_terracotta')
    for s in (-1, 1):
        for i in range(3, 36):
            x = cx + s * i
            front = z1 - (2 if i < 4 else 1 if i < 6 else 0)
            for z in range(z0, front + 1):
                for y in range(1, high + 1):
                    leaf = z % 2 == 0
                    k.set(x, y, z, PAGE if z == front else ('smooth_sandstone' if leaf else 'white_terracotta') if i == 35 or y == high else 'smooth_sandstone')
    # the pages: a thin line round each, places for four stamps, a line of writing under every one
    spots = []
    for s, left in ((-1, 8), (1, 46)):
        for u in range(0, 29):
            for y in (3, high - 2):
                k.set(left + u, y, z1, INK)
        for y in range(3, high - 1):
            k.set(left, y, z1, INK).set(left + 28, y, z1, INK)
        for i in range(2):
            for j in range(2):
                spots.append((left + 1 + i * 14, 7 + j * 18))
    names = ['temple', 'galley', None, 'bull', 'laurel', 'mask', 'pine', 'sun']
    for n, ((x, y), name) in enumerate(zip(spots, names)):
        if name:
            stamp(lambda u, v, what, x=x, y=y: k.set(x + u, y + v, z1 + 1, what), 13, 15, name)
            for u in range(1, 12):
                if (u * 7 + n) % 5:
                    k.set(x + u, y - 2, z1, 'gray_terracotta')
        else:
            # a pale place where it was, the hinge that held it, and a hole behind
            for u in range(1, 12):
                for v in range(1, 14):
                    k.set(x + u, y + v, z1, 'white_terracotta')
            k.fill(x + 5, y + 12, z1 + 1, x + 7, y + 13, z1 + 1, 'yellow_terracotta')
            for u in range(1, 12):
                if (u * 7 + n) % 5:
                    k.set(x + u, y - 2, z1, 'gray_terracotta')
    # the one that came off leans against the page, with its gum to the inside. Somebody made a lean-to of it
    lx = spots[2][0]
    for u in range(15):
        for v in range(17):
            if bitten(u, v, 15, 17):
                continue
            y, z = 1 + v, z1 + 11 - round(v * 0.55)
            e = min(u, 14 - u, v, 16 - v)
            rows = MOTIFS['column'].split('|')
            i, j = u - 2, 13 - v
            ink = e == 2 or e > 2 and 0 <= i < 11 and 0 <= j < 10 and rows[j][i] == '#'
            k.set(lx - 1 + u, y, z, INK if ink else WHITE).set(lx - 1 + u, y, z - 1, 'honeycomb_block' if (u + v) % 4 else 'yellow_terracotta')

    # -- rooms in the pages. Behind the gap a store of old bills, with stairs down to where they boiled the paste
    def room(x0, x1, y0, y1, floor=BOARD):
        k.air(x0, y0, z0 + 2, x1, y1, z1 - 2).fill(x0, y0 - 1, z0 + 2, x1, y0 - 1, z1 - 2, floor).fill(x0, y1 + 1, z0 + 2, x1, y1 + 1, z1 - 2, 'smooth_sandstone')
        for x in range(x0 + 2, x1, 5):
            k.fill(x, y1, z0 + 2, x, y1, z1 - 2, 'stripped_spruce_log[axis=z]')
        for x in range(x0 + 4, x1, 8):
            k.set(x, y1 - 1, (z0 + z1) // 2, 'lantern[hanging=true]').set(x, y1, (z0 + z1) // 2, 'stripped_spruce_log[axis=x]')
    left = (7, 36)
    room(left[0], left[1], 1, 7, CREAM), room(left[0], left[1], 11, 18), room(left[0], left[1], 22, 30), room(46, 75, 1, 7, CREAM), room(46, 75, 22, 30)
    # ways in: at the foot of each page a cut in the paper, the empty place, and two stamps that are doors
    for x in (21, 60):
        k.air(x - 1, 1, z1 - 1, x + 1, 4, z1 + 1).set(x, 5, z1, 'air').set(x, 5, z1 - 1, 'air')
        k.fill(x - 2, 1, z1, x - 2, 5, z1, INK).fill(x + 2, 1, z1, x + 2, 5, z1, INK).fill(x - 1, 6, z1, x + 1, 6, z1, INK)
    gx, gy = spots[2]
    k.air(gx + 4, 11, z1 - 1, gx + 8, 16, z1).fill(gx + 3, 10, z1, gx + 9, 10, z1, 'spruce_planks')
    for (x, y) in (spots[1], spots[5]):
        # swung open on its hinge like a shutter
        for u in range(1, 12):
            for v in range(0, 8):
                k.set(x + u, y + v, z1 + 1, 'air')
        k.air(x + 4, 22, z1 - 1, x + 8, 28, z1 + 1).fill(x + 4, 21, z1 - 1, x + 8, 21, z1 + 1, 'spruce_planks')
        for v in range(15):
            for q in range(1, 12):
                if not bitten(q, v, 13, 15):
                    k.set(x - 1, y + v, z1 + 1 + q, INK if q in (2, 10) or v in (2, 12) else WHITE if q < 2 or q > 10 or v < 2 or v > 12 else 'smooth_sandstone')
    # stairs between them
    k.flight(28, 1, z0 + 2, 'west', 10, 2, 'spruce_stairs')
    k.air(19, 8, z0 + 2, 27, 10, z0 + 3)
    k.flight(12, 11, z0 + 2, 'east', 11, 2, 'spruce_stairs')
    k.air(14, 19, z0 + 2, 22, 21, z0 + 3)
    k.fill(46, 1, z0 + 2, 46, 21, z0 + 2, 'ladder[facing=east]').fill(45, 1, z0 + 2, 45, 21, z0 + 2, 'smooth_sandstone').set(46, 22, z0 + 2, 'air')
    # what is in them
    for x in (10, 13, 16):
        k.set(x, 1, z1 - 3, 'cauldron' if x % 2 else 'water_cauldron[level=3]')
    k.stove(8, 1, z0 + 5, 'east').stove(8, 1, z0 + 7, 'east', kind='smoker').fill(33, 1, z0 + 2, 35, 2, z0 + 3, 'barrel[facing=up]').set(33, 3, z0 + 2, 'lantern').set(30, 1, z1 - 3, 'spruce_slab[type=top]').set(31, 1, z1 - 3, 'spruce_slab[type=top]').set(30, 2, z1 - 3, 'white_carpet').set(31, 2, z1 - 3, 'candle[candles=3,lit=true]')
    for x in range(26, 36):
        for y in range(11, 11 + 1 + (x * 5) % 4):
            k.set(x, y, z0 + 3, 'white_wool' if (x + y) % 3 else 'red_wool')
    for x in range(8, 13):
        for y in range(11, 13 + x % 2):
            k.set(x, y, z1 - 3, 'white_wool' if (x + y) % 4 else 'light_gray_wool')
    for x in range(24, 36):
        k.fill(x, 22, z0 + 2, x, 25, z0 + 2, 'chiseled_bookshelf[facing=south]' if x % 3 else 'bookshelf')
    k.set(28, 22, z1 - 4, 'cartography_table').set(29, 22, z1 - 4, 'spruce_slab[type=top]').set(29, 23, z1 - 4, 'candle[candles=2,lit=true]').chair(28, 22, z1 - 3, 'south')
    for i, x in enumerate((55, 60, 65, 70)):
        k.bed(x, 1, z0 + 3, 'north', ('red', 'white')[i % 2]).set(x + 1, 1, z0 + 2, 'barrel[facing=up]')
    k.set(66, 2, z0 + 2, 'lantern').fill(50, 1, z1 - 4, 53, 1, z1 - 4, 'spruce_slab[type=top]').set(51, 2, z1 - 4, 'candle[candles=2,lit=true]').set(53, 2, z1 - 4, 'orange_carpet').chair(51, 1, z1 - 3, 'south').chair(53, 1, z1 - 3, 'south')
    for x in range(50, 74, 2):
        for y in range(23, 28):
            k.set(x, y, z0 + 1, 'white_terracotta' if (x // 2 + y) % 3 else 'red_terracotta')
    k.loot(74, 22, z0 + 4, 'west').set(74, 22, z0 + 3, 'barrel[facing=up]').set(74, 23, z0 + 3, 'lantern')
    b.note(62, 22, z0 + 5, 'The Bill Wall', 'One a day. We took each one down when the day was over and put the new one up. The new one says what the old one said.',
           'Somebody counted the nails. There are never more than there were. It would be a comfort to know why.',
           'If you are reading this the games are tomorrow. Doors open at noon. There is no entry fee. Nobody has ever asked for one.', facing='south')

    # -- outside: a gallery along both pages at half height, on posts, with the long ladder on wheels
    for x in range(6, 77):
        for z in range(z1 + 2, z1 + 6):
            k.set(x, 21, z, BOARD if z < z1 + 5 else 'spruce_planks')
        if k.b.empty(x, 21, z1 + 1):
            k.set(x, 21, z1 + 1, 'spruce_planks')
        k.set(x, 22, z1 + 5, 'spruce_fence')
    for (x, y) in (spots[1], spots[5]):
        k.air(x - 1, 22, z1 + 2, x - 1, 24, z1 + 4)
    for x in (6, 20, 34, 48, 62, 76):
        k.fill(x, 1, z1 + 5, x, 20, z1 + 5, 'stripped_spruce_log[axis=y]').line((x, 16, z1 + 4), (x, 20, z1 + 2), 'stripped_spruce_wood[axis=y]').set(x, 23, z1 + 5, 'lantern')
    k.fill(6, 1, z1 + 4, 6, 21, z1 + 4, 'ladder[facing=north]').fill(76, 1, z1 + 4, 76, 21, z1 + 4, 'ladder[facing=north]').set(6, 22, z1 + 4, 'air')
    for x in range(26, 32):
        k.set(x, 1, 33, 'spruce_planks')
    for x in (26, 31):
        k.wheel(x, 2, 33, 1, 'z', 'dark_oak_planks', 'dark_oak_planks')
        k.fill(x, 3, 33, x, 34, 33, 'stripped_spruce_log[axis=y]')
    for y in range(4, 34, 2):
        k.fill(27, y, 33, 30, y, 33, 'spruce_fence')
    k.fill(26, 35, 33, 31, 35, 33, 'spruce_planks')
    # the ribbon that marks the page, all the way down and out over the grass
    for y in range(1, high + 4):
        k.fill(cx - 1, y, z1 - 1, cx + 1, y, z1 - 1, 'red_wool')
    k.fill(cx - 1, high + 3, z0 - 2, cx + 1, high + 3, z1 - 1, 'red_wool')
    for i in range(12):
        for q in (-1, 0, 1):
            k.set(cx + q + round(math.sin(i * 0.5)), 1, z1 + i, 'red_carpet')
    for x, z, h in ((8, 38, 4), (74, 38, 4), (52, 41, 4), (30, 41, 4)):
        k.lamp(x, 1, z, h=h)
    # tins of paste and a brush as long as a boat
    limb(k, [(58, 1.5, 34), (74, 1.5, 31)], 0.8, 0.8, 'stripped_oak_wood[axis=x]')
    limb(k, [(53, 1.6, 35), (58, 1.6, 34)], 1.9, 1.7, 'white_wool'), limb(k, [(58, 1.6, 34), (60, 1.6, 33.6)], 1.8, 1.3, 'waxed_copper_block')
    k.drum(66, 1, 5, 37, 3.2, 'light_gray_concrete', inside=None).disc(66, 0, 37, 3.2, 'light_gray_concrete').disc(66, 4, 37, 2.5, 'white_wool')
    k.scatter(3, 20, 79, 43, 1, ['poppy', 'short_grass', 'short_grass'], 0.05, on=('colosseum_hatch', 'grass_block'))
    return finish(k)


# the hand stamp


def little_temple(c):
    W, H, D = 61, 62, 67
    b = c.build('colosseum_little_temple', (W, H, D), 'a hand stamp left standing on its ink pad: between its two brass plates a ring of columns and an altar of four wheels that turn to any day but '
                'today, and a stair in the turned wooden handle to a room in the knob')
    k = Potter(b)
    ground(k, seed=2.9)
    cx, cz = 30, 26
    # the tin with the pad in it and its lid thrown open behind
    for x in range(6, 55):
        for z in range(4, 49):
            e = min(x - 6, 54 - x, z - 4, 48 - z)
            if (x in (6, 54)) and (z in (4, 48)):
                continue
            k.set(x, 0, z, STEEL)
            if e < 1:
                k.fill(x, 1, z, x, 3, z, STEEL)
            else:
                k.set(x, 1, z, {'red_wool': 6, 'red_concrete': 1, 'red_terracotta': 1})
    for x in range(6, 55):
        for y in range(3, 40):
            e = min(x - 6, 54 - x, y - 3, 39 - y)
            k.set(x, y, 3, CARMINE if e == 3 else 'light_gray_concrete' if e == 2 else STEEL)
            k.set(x, y, 2, 'iron_block' if e < 2 or e in (4, 5) else 'light_gray_concrete')
            if e == 0:
                k.set(x, y, 4, 'iron_block')
    for x in (12, 48):
        k.fill(x - 2, 2, 3, x + 2, 4, 4, 'polished_deepslate')
    u = cx - 14
    for ch in 'TOMORROW':
        rows = LETTERS[ch].split()
        for j, row in enumerate(rows):
            for i, dot in enumerate(row):
                if dot == '#':
                    k.set(u + i, 33 - j, 4, CARMINE)
        u += len(rows[0]) + 1
    # the rubber with letters round it, then the lower plate
    for r in (15.4, 14.6):
        for a in range(0, 360, 2):
            x, z = cx + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))
            k.set(x, 2, z, 'red_terracotta' if a % 12 < 8 else 'brown_terracotta')
    k.disc(cx, 2, cz, 13.6, 'brown_terracotta').disc(cx, 3, cz, 16.4, WOOD).disc(cx, 4, cz, 16.8, BRASS).disc(cx, 5, cz, 16.0, BRASS)
    k.disc(cx, 5, cz, 14.6, {GILT: 3, 'smooth_sandstone': 2}).disc(cx, 5, cz, 9.6, 'red_concrete', inner=8.6)
    # up to it out of the ink
    k.air(cx - 3, 1, 48, cx + 3, 4, 48).fill(cx - 3, 0, 47, cx + 3, 0, 52, CREAM)
    for i in range(6):
        k.fill(cx - 3, 0, cz + 22 - i, cx + 3, i, cz + 22 - i, CREAM)
        for x in range(cx - 3, cx + 4):
            k.set(x, 1 + i, cz + 22 - i, 'smooth_sandstone_stairs[facing=north]')
        for x in (cx - 4, cx + 4):
            k.fill(x, 0, cz + 22 - i, x, 1 + i, cz + 22 - i, 'cut_sandstone')
    k.air(cx - 3, 6, cz + 15, cx + 3, 9, cz + 18)
    k.fill(cx - 3, 5, cz + 15, cx + 3, 5, cz + 16, BRASS)
    # columns, sixteen of them, and the plate they carry
    for n in range(16):
        a = math.tau * (n + 0.5) / 16
        x, z = cx + 13.6 * math.cos(a), cz + 13.6 * math.sin(a)
        k.fill(x, 6, z, x, 17, z, 'quartz_pillar[axis=y]').set(x, 6, z, 'cut_sandstone').set(x, 17, z, 'chiseled_quartz_block')
    k.disc(cx, 18, cz, 15.6, INK, inner=11).disc(cx, 19, cz, 16.8, BRASS).disc(cx, 20, cz, 16.0, BRASS).disc(cx, 21, cz, 12.0, WOOD).disc(cx, 18, cz, 11, 'smooth_sandstone')
    for a in range(0, 360, 15):
        x, z = cx + 16.4 * math.cos(math.radians(a)), cz + 16.4 * math.sin(math.radians(a))
        k.soft(x, 20, z, 'waxed_cut_copper_slab[type=bottom]')
    # the altar: four wheels on one axle with a day on every face
    for n, x in enumerate((cx - 6, cx - 2, cx + 2, cx + 6)):
        for y in range(6, 15):
            for z in range(cz - 6, cz + 3):
                r = math.hypot(y - 10, z - cz + 2)
                if r <= 4.4:
                    for w in (-1, 0, 1):
                        teeth = r > 3.6 and int(math.degrees(math.atan2(y - 10, z - cz + 2)) // 20) % 2
                        k.set(x + w, y, z, 'iron_block' if r < 1.2 else 'black_concrete' if r > 3.6 and w == 0 and teeth else {'white_terracotta': 1} if r > 3.4 else 'smooth_sandstone')
    k.fill(cx - 9, 10, cz - 2, cx + 9, 10, cz - 2, 'iron_block')
    for x in (cx - 9, cx + 9):
        k.fill(x, 6, cz - 3, x, 11, cz - 1, BRASS)
    k.fill(cx - 2, 6, cz + 5, cx + 2, 6, cz + 6, 'smooth_quartz').set(cx, 7, cz + 5, 'candle[candles=3,lit=true]').set(cx - 2, 7, cz + 5, 'candle[candles=2,lit=true]').set(cx + 2, 7, cz + 6, 'flower_pot')
    for x, z in ((cx - 10, cz + 6), (cx + 10, cz + 6), (cx - 8, cz - 9), (cx + 8, cz - 9)):
        k.set(x, 17, z, 'lantern[hanging=true]')
    # the handle: turned wood, narrow at the neck and round where a hand would lie on it
    prof = [(21, 8.4), (23, 7.0), (25, 5.0), (28, 4.4), (31, 5.0), (34, 6.8), (38, 9.2), (42, 10.4), (46, 10.0), (49, 8.0), (51, 5.6), (53, 3.0), (54, 1.6)]

    def wide(y):
        for (a, ra), (q, rq) in zip(prof, prof[1:]):
            if y <= q:
                t = (y - a) / (q - a)
                return ra + (rq - ra) * (3 * t * t - 2 * t * t * t)
        return 0
    turned = {'stripped_dark_oak_wood[axis=y]': 4, 'dark_oak_planks': 2}
    for y in range(22, 55):
        r = wide(y)
        band = y in (24, 25, 32) or y == 48
        for x in range(cx - 12, cx + 13):
            for z in range(cz - 12, cz + 13):
                d = math.hypot(x - cx, z - cz)
                if d <= r + 0.3:
                    solid = y == 36 or y > 50
                    k.set(x, y, z, (INK if band else turned) if d > r - 1.2 else (BOARD if y == 36 else turned) if solid else 'air')
    # a stair from the altar floor through the upper plate, up the neck to the room in the knob
    k.fill(cx + 8, 6, cz + 9, cx + 8, 21, cz + 9, 'ladder[facing=north]').fill(cx + 8, 6, cz + 10, cx + 8, 21, cz + 10, 'quartz_pillar[axis=y]').air(cx + 8, 22, cz + 9, cx + 8, 23, cz + 9)
    k.air(cx - 1, 22, cz + 3, cx + 1, 24, cz + 10)
    k.fill(cx - 2, 22, cz + 7, cx - 2, 25, cz + 7, INK).fill(cx + 2, 22, cz + 7, cx + 2, 25, cz + 7, INK).fill(cx - 2, 25, cz + 6, cx + 2, 25, cz + 7, INK)
    k.disc(cx, 21, cz, 7.0, BOARD)
    winding(k, cx, cz, 1.0, 3.0, 22, 36, 'dark_oak_slab', per=8, turn=0.3, clear=3)
    k.fill(cx, 22, cz, cx, 39, cz, 'stripped_dark_oak_log[axis=y]').set(cx, 40, cz, 'lantern')
    for a, w in ((0, 'east'), (90, 'south'), (180, 'west'), (270, 'north')):
        x, z = round(cx + 9.8 * math.cos(math.radians(a))), round(cz + 9.8 * math.sin(math.radians(a)))
        for d in (-1, 0, 1):
            for q in range(-2, 3):
                px, pz = (x + q if a in (0, 180) else x + d), (z + d if a in (0, 180) else z + q)
                for y in range(39, 44):
                    if math.hypot(px - cx, pz - cz) > wide(y) - 1.3 and (y < 43 or d == 0):
                        k.set(px, y, pz, 'glass_pane' if abs(math.hypot(px - cx, pz - cz) - wide(y) + 0.4) < 0.75 else 'air')
    for a in range(20, 360, 40):
        x, z = cx + 6.8 * math.cos(math.radians(a)), cz + 6.8 * math.sin(math.radians(a))
        k.set(x, 37, z, 'smooth_quartz_slab[type=top]' if a % 80 else 'barrel[facing=up]')
    k.set(cx + 5, 37, cz - 5, 'lantern').set(cx - 5, 37, cz - 5, 'lantern').set(cx - 5, 37, cz + 5, 'lantern')
    k.loot(cx + 6, 37, cz + 3, 'west')
    k.loot(cx - 9, 6, cz + 4, 'east', kind='barrel')
    b.note(cx, 6, cz + 11, 'The Little Temple', 'The incense is lit. The god is expected to come to the games, like everybody else. A seat was kept for him in the first tier and it has been warm all week.',
           'I came up the hill to ask for a good day tomorrow. The hill is quiet. You can turn the wheels to any day you like. It prints the same one.', facing='south')
    # what it printed last: a ring on the ground in front, letters round it
    for x in range(12, 49):
        for z in range(53, 65):
            if k.get(x, 0, z) and ((x - 30) / 17.5) ** 2 + ((z - 59) / 5.6) ** 2 <= 1:
                e = ((x - 30) / 17.5) ** 2 + ((z - 59) / 5.6) ** 2
                k.set(x, 0, z, CARMINE if e > 0.78 or 57 < z < 61 and (x + z) % 5 < 3 and abs(x - 30) < 11 else WHITE)
    for x, z in ((8, 54), (52, 54), (10, 62), (50, 62)):
        k.lamp(x, 1, z, h=4, post='sandstone_wall')
    k.scatter(2, 50, 58, 65, 1, ['poppy', 'short_grass', 'short_grass'], 0.08, on=('colosseum_hatch', 'grass_block'))
    return finish(k)


# the coil


def shop_row(c):
    W, H, D = 107, 34, 51
    b = c.build('colosseum_shop_row', (W, H, D), 'a coil of stamps that somebody let go of: the end of it runs out along a lane as six stamps in a row with an arch in every picture and a shop behind '
                'every arch, and the coil itself is a passage three turns long with the seller in the middle')
    k = Potter(b)
    ground(k, seed=0.9)
    ox, oz, high = 23, 23, 20
    turns, r0, r1 = 3.0, 4.6, 20.6
    pitch = (r1 - r0) / turns

    def coil(theta):
        return r0 + pitch * theta / math.tau
    # the paper, two thick: white with the print on the outside, gum on the inside
    n = 1500
    for i in range(n + 1):
        th = turns * math.tau * i / n
        r = coil(th)
        a = th + math.pi / 2                     # it ends pointing east along the lane, at the south
        along = 0.5 * pitch / math.tau * th * th + r0 * th
        for d, gum in ((0.0, False), (-1.0, True)):
            x, z = ox + (r + d) * math.cos(a), oz + (r + d) * math.sin(a)
            for y in range(1, high + 1):
                u = along % 12
                edge = y == high or y == 1
                if edge and int(along) % 3 == 1:
                    continue
                if gum:
                    what = 'honeycomb_block' if (int(along) + y) % 7 == 0 else 'yellow_terracotta' if (int(along) * 3 + y) % 5 == 0 else 'smooth_sandstone'
                    k.soft(x, y, z, what)
                else:
                    line = u < 0.9
                    frame = 1.6 < u < 2.6 or 10.6 < u < 11.6 or y in (3, high - 2)
                    k.set(x, y, z, 'light_gray_concrete' if line and y % 2 else WHITE if line or y < 3 or y > high - 2 else INK if frame else 'smooth_sandstone')
    # the passage: floor, lamps, and the seller's round room
    for x in range(ox - 21, ox + 22):
        for z in range(oz - 21, oz + 22):
            r = math.hypot(x - ox, z - oz)
            if r <= r1 - 0.5:
                k.set(x, 0, z, {GILT: 5, 'sand': 1} if r > r0 else {'red_concrete': 1} if int(r) % 2 else 'white_concrete')
    for i in range(1, 12):
        th = turns * math.tau * i / 12
        r = coil(th) - pitch / 2 - 0.4
        a = th + math.pi / 2
        x, z = round(ox + r * math.cos(a)), round(oz + r * math.sin(a))
        if r > 5:
            k.fill(x, 1, z, x, 2, z, 'sandstone_wall').set(x, 3, z, 'lantern')
    k.set(ox - 1, 1, oz - 1, 'spruce_slab[type=top]').set(ox, 1, oz - 1, 'spruce_slab[type=top]').set(ox + 1, 1, oz - 1, 'spruce_slab[type=top]').set(ox - 1, 2, oz - 1, 'white_carpet').set(ox + 1, 2, oz - 1, 'candle[candles=3,lit=true]')
    k.loot(ox, 1, oz - 3, 'south')
    # a ladder at the core up to the edge of the paper, which is wide enough to walk on, all the way round and out
    k.fill(ox + 3, 1, oz, ox + 3, high, oz, 'ladder[facing=west]').fill(ox + 4, 1, oz, ox + 4, high, oz, 'smooth_sandstone').set(ox + 3, high + 1, oz, 'air')
    b.note(ox - 1, 1, oz + 2, 'The Stamp Seller', 'The programmes are still warm from the press. They all say the same thing and every one of them is right.',
           'I sold the last of them this morning and found a full tray under the counter. I sold those too. The tray was full again after lunch.',
           'The value printed in the corner is the same for every seat. Nobody has asked me why.', facing='north')

    # -- the strip: six stamps along the lane, a shop behind each
    zf = oz + round(coil(turns * math.tau))
    names = ['mask', 'laurel', 'bull', 'galley', 'sun', 'temple']
    for x in range(ox, 103):
        for z in range(zf - 10, zf + 7):
            if x > ox + 18 or z >= zf:
                k.set(x, 0, z, {GILT: 5, 'sand': 1} if z >= zf + 1 else CREAM)
    for i, name in enumerate(names):
        left = 44 + i * 10
        # the shop behind it
        k.fill(left, 1, zf - 9, left + 9, 9, zf - 1, CREAM).air(left + 1, 1, zf - 8, left + 8, 7, zf - 1)
        k.fill(left + 1, 0, zf - 8, left + 8, 0, zf - 1, BOARD if i % 2 else 'red_terracotta').fill(left, 10, zf - 9, left + 9, 10, zf - 1, 'cut_sandstone')
        for z in (zf - 7, zf - 4):
            k.fill(left + 1, 7, z, left + 8, 7, z, 'stripped_spruce_log[axis=x]')
        k.set(left + 4, 6, zf - 4, 'lantern[hanging=true]')
    for x in range(ox, 105):
        for y in range(1, high + 1):
            u = (x - 44) % 10
            edge = y in (1, high)
            if edge and x % 3 == 1:
                continue
            if x == 104 and y % 3 == 1:
                continue
            line = u == 0
            frame = y in (3, high - 2)
            k.set(x, y, zf, 'light_gray_concrete' if line and y % 2 else WHITE if line or y < 3 or y > high - 2 or u in (1, 9) else INK if frame else 'smooth_sandstone')
            if x > 44 and y > 10 or x <= 44:
                k.soft(x, y, zf - 1, 'smooth_sandstone' if (x * 3 + y) % 5 else 'yellow_terracotta')
    for i, name in enumerate(names):
        left = 44 + i * 10
        rows = MOTIFS[name].split('|')
        for j, row in enumerate(rows[:8]):
            for q, dot in enumerate(row[1:10]):
                if dot == '#':
                    k.set(left + 1 + q, high - 3 - j, zf, INK)
        # the arch in the picture is the door of the shop
        for x in range(left + 2, left + 9):
            top = 5 + round(math.sqrt(max(0, 12.2 - (x - left - 5) ** 2)) * 0.9)
            for y in range(1, top + 1):
                k.set(x, y, zf, 'air')
                if y == top:
                    k.set(x, y + 1, zf, INK)
            k.set(x, 0, zf, 'smooth_sandstone')
        for x in (left + 1, left + 9):
            k.fill(x, 1, zf, x, 5, zf, INK)
        # counters with an awning over the lane
        for x in range(left + 2, left + 9):
            for q in range(1, 4):
                k.set(x, 10 - q // 2 if q < 3 else 8, zf + q, 'red_wool' if (x - left) % 2 else 'white_wool')
        k.fill(left + 2, 1, zf - 3, left + 6, 1, zf - 3, 'spruce_slab[type=top]')
    wares = [('red_carpet', 'white_carpet', 'candle[candles=2,lit=true]'), ('flower_pot', 'orange_carpet', 'flower_pot'), ('decorated_pot[facing=south]', 'white_carpet', 'candle[candles=3,lit=true]'),
             ('white_carpet', 'white_carpet', 'red_carpet'), ('orange_carpet', 'flower_pot', 'orange_carpet'), ('candle[candles=4,lit=true]', 'red_carpet', 'candle[candles=1,lit=true]')]
    backs = ['bookshelf', 'barrel[facing=up]', 'chiseled_bookshelf[facing=south]', 'red_wool', 'barrel[facing=up]', 'white_wool']
    for i in range(6):
        left = 44 + i * 10
        for j, x in enumerate((left + 2, left + 4, left + 6)):
            k.set(x, 2, zf - 3, wares[i][j])
        for x in range(left + 2, left + 8):
            for y in range(1, 2 + (x + i) % 3):
                k.set(x, y, zf - 8, backs[i])
        k.set(left + 8, 1, zf - 7, 'lantern' if i % 2 else 'barrel[facing=up]')
    k.loot(98, 1, zf - 6, 'west', kind='barrel')
    # behind them lies a strip of three that was torn off, its last stamp still curling up
    for n, name in enumerate(('pine', 'arena', 'column')):
        left = 56 + n * 13
        stamp(lambda u, v, what, left=left: k.set(left + u, 0, 22 - v, what) if n < 2 or u < 7 else None, 13, 16, name)
    for v in range(16):
        for i in range(0, 34):
            a = math.radians(i * 5 - 90)
            x, y = 88 + 7 * math.cos(a), 7.4 + 7 * math.sin(a)
            along = 7 + i
            if v in (0, 15) and i % 3 == 1:
                continue
            k.set(x, max(0, y), 22 - v, INK if v in (2, 13) or along in (10, 34) else 'smooth_sandstone' if 2 < v < 13 and 10 < along < 34 else WHITE)
            if y > 2:
                k.soft(x + (1 if i < 26 else 0), y + (1 if i > 20 else 0), 22 - v, 'honeycomb_block' if (i + v) % 5 == 0 else 'yellow_terracotta')
    k.bench(90, 1, 12, 'west', 3, 'smooth_sandstone_stairs').set(89, 1, 16, 'lantern')
    # a stair at the far end up to the shop roofs, benches and a counter without a customer in the lane
    k.flight(96, 1, zf - 12, 'west', 10, 2, 'smooth_sandstone_stairs', under='smooth_sandstone')
    k.fill(84, 10, zf - 12, 87, 10, zf - 10, 'cut_sandstone')
    for x in range(44, 104):
        if not 84 <= x <= 87:
            k.set(x, 11, zf - 9, 'sandstone_wall' if x % 4 else 'cut_sandstone')
    for x in range(50, 102, 12):
        k.lamp(x, 1, zf + 6, h=4, post='sandstone_wall')
    for x in (56, 80):
        k.bench(x, 1, zf + 6, 'south', 4, 'smooth_sandstone_stairs')
    k.scatter(2, 2, 104, 49, 1, ['poppy', 'short_grass', 'short_grass'], 0.05, on=('colosseum_hatch', 'grass_block'))
    return finish(k)


# the keeper's yard


def bill_yard(c):
    W, H, D = 85, 78, 85
    b = c.build('colosseum_bill_yard', (W, H, D), 'a ring of sand with seats for a small town, and over it a pair of tweezers seventy high that holds up tomorrow\'s bill behind the box where it is read')
    k = Potter(b)
    ground(k, seed=2.2)
    cx = cz = 42
    R = 23.4
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - cz)
            if r <= R:
                k.set(x, 0, z, GILT if z % 6 == 4 else {'sand': 5, GILT: 2})
            elif r <= 38.4:
                tier = int((r - R) / 2.2)
                h = 4 + tier
                if tier < 6:
                    k.fill(x, 0, z, x, h - 1, z, CREAM).set(x, h, z, 'smooth_sandstone' if (r - R) % 2.2 < 1.1 else 'cut_sandstone')
                else:
                    k.fill(x, 0, z, x, 12, z, CREAM)
                if r < R + 1.1:
                    k.fill(x, 0, z, x, 4, z, INK).set(x, 5, z, 'cut_sandstone_slab[type=bottom]')
    # the outer wall: two rows of arches and a cornice
    for a in range(0, 3600, 4):
        t = math.radians(a / 10)
        x, z = cx + 38.6 * math.cos(t), cz + 38.6 * math.sin(t)
        along = (a / 10) % 9
        for y in range(1, 17):
            level = (y - 1) % 8
            hole = 2.4 < along < 6.6 and (level < 4 or level == 4 and 3.2 < along < 5.8)
            if y in (8, 16):
                k.set(x, y, z, 'cut_sandstone')
            elif not hole:
                k.set(x, y, z, INK if y in (7, 15) else CREAM)
            elif y > 8:
                k.set(x, y, z, 'red_terracotta')
            else:
                k.set(x, y, z, 'red_sandstone')
        k.set(x, 17, z, 'smooth_sandstone_slab[type=bottom]')
    # ways in on three sides
    for ax, az in ((1, 0), (-1, 0)):
        for d in range(22, 41):
            for w in range(-3, 4):
                x, z = cx + ax * d, cz + w
                k.air(x, 1, z, x, 6 if abs(w) < 3 else 5, z).set(x, 0, z, GILT)
                if d < 39 and k.b.empty(x, 7, z):
                    k.set(x, 7, z, 'cut_sandstone')
            for w in (-4, 4):
                k.fill(cx + ax * d, 1, cz + w, cx + ax * d, 7, cz + w, CREAM if d % 4 else INK)
        for d in (27, 34):
            k.set(cx + ax * d, 6, cz, 'lantern[hanging=true]').set(cx + ax * d, 7, cz, 'cut_sandstone')
    # stairs beside both ways, up from the outside to the top of the seats and down again on foot
    for ax in (1, -1):
        for i in range(12):
            x = cx + ax * (40 - i)
            for z in (cz + 6, cz + 7):
                k.fill(x, 0, z, x, i, z, CREAM).air(x, i + 1, z, x, 17, z).set(x, 1 + i, z, 'smooth_sandstone_stairs[facing=%s]' % ('west' if ax > 0 else 'east'))
        for z in (cz + 5, cz + 8):
            k.fill(cx + ax * 38, 1, z, cx + ax * 38, 17, z, CREAM)
    # the lift gate on the south, where the bill raises what it names. The way down lies behind it
    for d in range(21, 41):
        for w in range(-5, 6):
            x, z = cx + w, cz + d
            k.air(x, 1, z, x, 7, z).set(x, 0, z, BOARD if d > 23 else GILT)
            k.set(x, 8, z, 'cut_sandstone')
        for w in (-6, 6):
            k.fill(cx + w, 1, cz + d, cx + w, 8, cz + d, CREAM if d % 4 else INK)
    for w in (-5, -4, 4, 5):
        k.fill(cx + w, 1, cz + 23, cx + w, 7, cz + 23, 'iron_bars')
    k.fill(cx - 3, 6, cz + 23, cx + 3, 7, cz + 23, 'iron_bars')
    for w in (-4, 4):
        k.set(cx + w, 7, cz + 28, 'lantern[hanging=true]').set(cx + w, 7, cz + 35, 'lantern[hanging=true]')
        k.set(cx + w, 1, cz + 30, 'barrel[facing=up]')
    # the box over the north side, with a stair down to the sand on its east
    k.fill(cx - 7, 0, cz - 25, cx + 7, 5, cz - 16, CREAM).fill(cx - 6, 5, cz - 24, cx + 6, 5, cz - 17, INK)
    k.air(cx - 7, 6, cz - 25, cx + 7, 12, cz - 16)
    for x in range(cx - 7, cx + 8):
        k.set(x, 6, cz - 16, 'sandstone_wall').set(x, 4, cz - 15, 'red_wool' if x % 2 else 'white_wool').set(x, 5, cz - 15, 'red_wool' if x % 2 else 'white_wool')
        k.set(x, 3, cz - 15, 'red_wool') if x % 4 == 2 else None
    for z in range(cz - 25, cz - 15):
        k.set(cx - 7, 6, z, 'sandstone_wall').set(cx + 7, 6, z, 'sandstone_wall')
    for i in range(5):
        for z in (cz - 21, cz - 20, cz - 19):
            k.fill(cx + 12 - i, 0, z, cx + 12 - i, i, z, CREAM).set(cx + 12 - i, 1 + i, z, 'smooth_sandstone_stairs[facing=west]')
            k.air(cx + 12 - i, 2 + i, z, cx + 12 - i, 6 + i, z)
    k.air(cx + 7, 6, cz - 21, cx + 7, 8, cz - 19).fill(cx + 13, 0, cz - 21, cx + 15, 0, cz - 19, GILT).air(cx + 13, 1, cz - 21, cx + 15, 5, cz - 17)
    for x in (cx - 6, cx + 6):
        k.set(x, 7, cz - 16, 'lantern')
    # tweezers: both points stand in the ground outside the ring and the steel meets high over the box
    top = 74
    for s in (-1, 1):
        pts = []
        for i in range(25):
            t = i / 24
            x = cx + s * (39.5 * (1 - t) ** 0.8 * (1 + 0.16 * math.sin(t * math.pi)) + 1.2)
            pts.append((x, 1 + t * (top - 6), cz - 27))
        for (xa, ya, za), (xb, yb, zb) in zip(pts, pts[1:]):
            m = int(math.dist((xa, ya), (xb, yb)) * 2) + 1
            for j in range(m + 1):
                q = j / m
                x, y = xa + (xb - xa) * q, ya + (yb - ya) * q
                half = 1 if y < 10 else 2 if y < 30 else 3
                for w in range(-half, half + 1):
                    for d in (0, 1):
                        k.set(x + s * d, y, cz - 27 + w, STEEL if abs(w) < half else 'light_gray_concrete')
                if 30 < y < 56 and int(y) % 3 == 0:
                    k.set(x + s * 1, y, cz - 27, 'gray_concrete')
    k.fill(cx - 3, top - 6, cz - 30, cx + 3, top - 2, cz - 24, STEEL).fill(cx - 2, top - 2, cz - 29, cx + 2, top, cz - 25, STEEL)
    # the bill: a stamp as tall as a house hung up by its top edge, and what it says
    bw, bh, bx, by, bz = 33, 43, cx - 16, 14, cz - 27
    stamp(lambda u, v, what: k.set(bx + u, by + v, bz + 1, what).set(bx + u, by + v, bz, WHITE), bw, bh, None, value=' ')
    rows = MOTIFS['arena'].split('|')
    for j, row in enumerate(rows):
        for i, dot in enumerate(row):
            for p in (0, 1):
                for q in (0, 1):
                    k.set(bx + 5 + i * 2 + p, by + 11 + (9 - j) * 2 + q, bz + 1, INK if dot == '#' else 'smooth_sandstone')
    for text, y in (('GAMES', by + 34), ('NOON', by + 4)):
        wide = sum(len(LETTERS[ch].split()[0]) + 1 for ch in text) - 1
        u = cx - wide // 2
        for ch in text:
            glyph = LETTERS[ch].split()
            for j, row in enumerate(glyph):
                for i, dot in enumerate(row):
                    if dot == '#':
                        k.set(u + i, y + 4 - j, bz + 1, INK)
            u += len(glyph[0]) + 1
    for y in range(by + bh - 1, top - 6):
        for s in (-1, 1):
            k.soft(cx + s * 2, y, bz, 'iron_chain[axis=y]')
    # awnings on masts over the seats, in halves of cream and red, and open over the sand
    for n in range(16):
        a = math.tau * (n + 0.5) / 16
        if math.sin(a) < -0.72:
            continue
        x, z = cx + 37 * math.cos(a), cz + 37 * math.sin(a)
        k.fill(x, 13, z, x, 24, z, 'stripped_spruce_log[axis=y]').set(x, 25, z, 'gold_block')
    for x in range(W):
        for z in range(D):
            r, a = math.hypot(x - cx, z - cz), math.atan2(z - cz, x - cx)
            if 26.5 <= r <= 38.2 and math.sin(a) > -0.6:
                n = int((a % math.tau) / math.tau * 32)
                sag = round(1.3 * math.sin(((a % math.tau) / math.tau * 16 - 0.5) % 1.0 * math.pi))
                k.soft(x, 23 - int((38.2 - r) / 3.0) - sag, z, 'red_wool' if n % 2 else 'white_wool')
    for x, z in ((cx - 18, cz + 12), (cx + 18, cz + 12), (cx - 20, cz - 8), (cx + 20, cz - 8)):
        k.fill(x, 1, z, x, 2, z, 'sandstone_wall').set(x, 3, z, 'lantern')
    k.loot(cx - 26, 5, cz + 9, 'east'), k.loot(cx + 5, 1, cz + 33, 'west', kind='barrel')
    b.note(cx + 8, 1, cz + 18, 'The Yard of the Bill', 'The Crier reads from the box. He reads what is posted. What is posted is what is going to happen. It has been posted for a very long time.',
           'When it is his turn to come down he steps off the box as if there were a stair. It is a good trick, because there is one.', facing='north')
    k.lair((cx, 6, cz - 19), (cx, 1, cz + 30))
    return finish(k)


def draw(c):
    shop_row(c)
    little_temple(c)
    bill_wall(c)
    booth(c)
    bill_yard(c)
