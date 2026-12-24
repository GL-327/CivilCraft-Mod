"""The places of Village Again: a filing cabinet as big as a town hall, a well laid on the same spot until it was a tower, the first house with the
copying frame still standing over it and a square where every seat in the house is the same house."""

import math

from craft import DIRS, Craft
from places_local import Local, again, helix

DAUB = 'cc:wattle_daub'
LOG = 'stripped_spruce_log[axis=y]'
STONE = {'cobblestone': 5, 'mossy_cobblestone': 2, 'stone': 1}
LANE = {'cc:lanestone': 7, 'stone_bricks': 1, 'cobblestone': 1}
LAWN = {'grass_block': 9, 'moss_block': 1}
SLATE = {'deepslate_tiles': 3, 'cc:eave_tile': 2}
SLATES = 'deepslate_tile_stairs'
PLANK = 'spruce_planks'


def front(p, w=9, h=5, door=True, pots=True, hood=True):
    """The one front, two posts and a door between two windows, its left post at a 0 and its floor at y 0."""
    p.fill(0, 1, 0, w - 1, 1, 0, STONE).fill(0, 2, 0, w - 1, h - 1, 0, DAUB).fill(0, h, 0, w - 1, h, 0, 'stripped_spruce_wood[axis=<a>]')
    for a in (0, w - 1):
        p.fill(a, 1, 0, a, h, 0, LOG).fill(a, 1, -1, a, h - 1, -1, LOG).set(a, h, -1, 'spruce_stairs[facing=<in>,half=top]')
    m = w // 2
    for a in (m - 2, m + 2):
        p.fill(a, 2, 0, a, 3, 0, 'glass_pane').set(a, 1, -1, 'spruce_stairs[facing=<in>,half=top]')
        if pots:
            p.set(a, 2, -1, 'potted_red_tulip')
        for s in (a - 1, a + 1):
            p.fill(s, 2, -1, s, 3, -1, 'spruce_trapdoor[facing=<out>,half=bottom,open=true]')
    p.fill(m - 1, 1, 0, m - 1, 3, 0, 'stripped_spruce_wood[axis=y]').fill(m + 1, 1, 0, m + 1, 3, 0, 'stripped_spruce_wood[axis=y]')
    p.set(m, 3, 0, 'glass_pane')
    if door:
        p.door(m, 1, 0)
    else:
        p.air(m, 1, 0, m, 2, 0)
    if hood:
        for a in (m - 1, m, m + 1):
            p.set(a, 4, -1, SLATES + '[facing=<in>]')
        p.set(m, 3, -1, 'lantern[hanging=true]')
    return p


def room(p, w=9, d=7, h=5, stove=True):
    """What is in it. It is always the same: a bed, a table laid for one, a barrel, a bench and the fire in."""
    p.fill(1, 1, 1, w - 2, h, d - 2, 'air').fill(1, 0, 1, w - 2, 0, d - 2, PLANK)
    p.bed(1, 1, d - 3, '<in>').set(1, 1, 1, 'crafting_table').set(w - 2, 1, 1, 'barrel[facing=up]')
    p.set(3, 1, d - 2, 'spruce_stairs[facing=<left>,half=top]').set(4, 1, d - 2, 'spruce_stairs[facing=<right>,half=top]').set(3, 2, d - 2, 'candle[candles=1,lit=true]').set(4, 2, d - 2, 'flower_pot')
    p.set(4, 1, d - 3, 'spruce_stairs[facing=<out>]')
    if stove:
        p.set(w - 2, 1, d - 2, 'smoker[facing=<out>,lit=true]')
    p.fill(1, h, d // 2, w - 2, h, d // 2, 'stripped_spruce_log[axis=<a>]').set(w // 2, h - 1, d // 2, 'lantern[hanging=true]')
    return p


def house(k, x, z, out, y=0, w=9, d=7, h=5, foot=True, stove=True, back=True):
    """The whole house as it stands all over this copy."""
    p = Local(k, x, z, out, y)
    p.fill(0, 0, 0, w - 1, 0, d - 1, PLANK)
    for a in (0, w - 1):
        p.fill(a, 1, 0, a, 1, d - 1, STONE).fill(a, 2, 0, a, h - 1, d - 1, DAUB).fill(a, h, 0, a, h, d - 1, 'stripped_spruce_wood[axis=<b>]')
    p.fill(0, 1, d - 1, w - 1, 1, d - 1, STONE).fill(0, 2, d - 1, w - 1, h - 1, d - 1, DAUB).fill(0, h, d - 1, w - 1, h, d - 1, 'stripped_spruce_wood[axis=<a>]')
    for a in (0, w - 1):
        p.fill(a, 1, d - 1, a, h, d - 1, LOG)
    if back:
        p.fill(w // 2, 2, d - 1, w // 2, 3, d - 1, 'glass_pane')
    room(p, w, d, h, stove)
    front(p, w, h)
    x0, z0 = p.at(0, 0)
    x1, z1 = p.at(w - 1, d - 1)
    k.gable(x0, z0, x1, z1, y + h + 1, SLATES, DAUB, axis=p.words['<a>'], over=1, ridge='cc:eave_tile')
    if stove:
        p.fill(w - 2, 2, d - 2, w - 2, h + 6, d - 2, 'bricks').set(w - 2, h + 7, d - 2, 'campfire[lit=true]')
    return p


def lamps(k, spots, h=4):
    for x, z in spots:
        k.lamp(x, 1, z, h, foot='cobblestone_wall')


# the register office

def drawer_front(k, x0, y0, z, sign='E'):
    """The face of a drawer that looks north, 13 wide and 8 high, with its card and its pull."""
    k.fill(x0, y0, z, x0 + 12, y0 + 7, z, PLANK)
    k.fill(x0, y0, z, x0 + 12, y0, z, 'stripped_spruce_wood[axis=x]').fill(x0, y0 + 7, z, x0 + 12, y0 + 7, z, 'stripped_spruce_wood[axis=x]')
    for x in (x0, x0 + 12):
        k.fill(x, y0, z, x, y0 + 7, z, LOG)
    k.fill(x0 + 3, y0 + 2, z, x0 + 9, y0 + 6, z, 'dark_oak_planks').fill(x0 + 4, y0 + 2, z, x0 + 8, y0 + 6, z, 'smooth_quartz')
    if sign:
        _sign(k, x0 + 5, y0 + 2, z, sign)
    k.fill(x0 + 3, y0 + 2, z + 1, x0 + 9, y0 + 6, z + 1, PLANK)
    for i in range(5):
        k.set(x0 + 4 + i, y0 + 1, z - 1, 'waxed_cut_copper_stairs[facing=south,half=top]')
    k.set(x0 + 3, y0 + 1, z - 1, 'gold_block').set(x0 + 9, y0 + 1, z - 1, 'gold_block')


def _sign(k, x, y, z, sign, ink='black_concrete'):
    """Three wide from x up, read by somebody north of it."""
    from places_local import LETTERS
    for r, row in enumerate(LETTERS[sign]):
        for i, c in enumerate(row):
            if c == '#':
                k.set(x + 2 - i, y + 4 - r, z, ink)


def drawer(k, x0, f, z1, out, sign='E', files=True, aisle='right'):
    """A drawer pulled out north from the face at z1 by so many blocks. Its floor is at f."""
    z0 = z1 - out
    k.fill(x0, f, z0, x0 + 12, f, z1, PLANK)
    k.air(x0 + 1, f + 1, z0 + 1, x0 + 11, f + 8, z1 + 1)
    for x in (x0, x0 + 12):
        k.fill(x, f + 1, z0 + 1, x, f + 3, z1, PLANK).fill(x, f + 4, z0 + 1, x, f + 4, z1, 'stripped_spruce_wood[axis=z]')
    drawer_front(k, x0, f + 1, z0, sign)
    if f:
        for x in (x0 + 1, x0 + 11):
            k.fill(x, f - 1, z1 - out // 2, x, f - 1, z1 - 1, 'polished_deepslate').set(x, f - 1, z1 - out // 2 - 1, 'polished_deepslate_stairs[facing=south,half=top]')
            k.set(x, f - 2, z1 - 1, 'polished_deepslate_stairs[facing=south,half=top]')
    if files:
        n = 0
        for z in range(z0 + 2, z1 + 1, 2):
            a0, a1 = (x0 + 1, x0 + 8) if aisle == 'right' else (x0 + 4, x0 + 11)
            h = 4 if k.rng.random() < 0.7 else 3
            k.fill(a0, f + 1, z, a1, f + h, z, ('smooth_sandstone', 'calcite', 'cc:wattle_daub')[n % 3])
            t = a0 + n * 2 % 7
            k.fill(t, f + h + 1, z, t + 1, f + h + 1, z, 'orange_terracotta' if n % 3 else 'white_terracotta')
            n += 1


def register_office(c):
    b = c.build('again_register_office', (46, 46, 44), 'the register office of the copied village; every birth, wedding and burial in it is in the name of Ennis, so the office ran out of room under E and grew into the '
                'cabinet they were filed in')
    k = Craft(b)
    x0, x1, zf, zb = 5, 39, 22, 39
    cols, floors = (8, 24), (0, 9, 18)
    # The cabinet: floors, posts, rails and a flat top.
    for f in floors:
        k.fill(x0, f, zf, x1, f, zb, PLANK)
    k.fill(x0, 27, zf, x1, 27, zb, SLATE)
    for y in range(1, 27):
        k.air(x0 + 1, y, zf, x1 - 1, y, zb - 1) if y % 9 else None
    for a, z in ((x0, zf), (21, zf), (37, zf)):
        k.fill(a, 0, z, a + 2, 27, z, 'spruce_log[axis=y]').fill(a + 1, 0, z - 1, a + 1, 27, z - 1, 'spruce_log[axis=y]')
    for f in (9, 18, 27):
        k.fill(x0, f, zf - 1, x1, f, zf, 'spruce_log[axis=x]')
    # The sides and the back are the same front, laid again on every floor. The doors came with it.
    for f in floors:
        for n in range(2):
            front(Local(k, x0, zb - n * 8, 'west', f), hood=f > 0 or n == 0).fill(0, 6, 0, 8, 8, 0, DAUB)
            front(Local(k, x1, zb - 8 - n * 8, 'east', f), hood=True).fill(0, 6, 0, 8, 8, 0, DAUB)
        for n in range(4):
            front(Local(k, x0 + 1 + (n + 1) * 8, zb, 'south', f)).fill(0, 6, 0, 8, 8, 0, DAUB)
        for x in (x0, x1):
            k.fill(x, f + 1, zf, x, f + 8, zf + 1, 'spruce_log[axis=y]').fill(x, f + 1, zb, x, f + 8, zb, 'spruce_log[axis=y]')
        for z in (zf, zf + 8, zb):
            k.fill(x0, f + 5, z, x0, f + 8, z, LOG).fill(x1, f + 5, z, x1, f + 8, z, LOG)
        k.fill(x0 - 1, f + 9, zf, x0 - 1, f + 9, zb, 'spruce_stairs[facing=east,half=top]').fill(x1 + 1, f + 9, zf, x1 + 1, f + 9, zb, 'spruce_stairs[facing=west,half=top]')
        k.fill(x0, f + 9, zb + 1, x1, f + 9, zb + 1, 'spruce_stairs[facing=north,half=top]')
    # The drawers.
    drawer(k, cols[0], 0, zf - 1, 15)
    drawer_front(k, cols[0], 10, zf - 1)
    drawer(k, cols[0], 18, zf - 1, 7, files=False)
    drawer(k, cols[1], 9, zf - 1, 11, aisle='left')
    drawer_front(k, cols[1], 19, zf - 1, None)
    k.fill(cols[0], 10, zf, cols[0] + 12, 17, zf, PLANK).fill(cols[1], 19, zf, cols[1] + 12, 26, zf, PLANK)
    # The old office is the bottom drawer on the right. It was a house once.
    k.fill(24, 1, zf, 36, 8, zf, DAUB).fill(24, 1, zf, 36, 1, zf, STONE)
    p = Local(k, 34, zf - 1, 'north')
    front(p)
    for x in (24, 25, 35, 36):
        k.fill(x, 1, zf - 1, x, 1, zf - 1, STONE).fill(x, 2, zf - 1, x, 5, zf - 1, DAUB)
    k.air(30, 1, zf, 30, 2, zf).fill(24, 6, zf - 1, 36, 6, zf - 1, SLATES + '[facing=south]').fill(24, 7, zf, 36, 8, zf, DAUB)
    # A board came off the side of the big drawer, and that is the way most people went in.
    k.air(20, 1, 11, 20, 3, 13).fill(22, 0, 10, 23, 0, 12, PLANK)
    k.set(21, 1, 10, 'spruce_stairs[facing=west]').set(22, 1, 14, 'spruce_slab[type=bottom]')
    # Ways up along the back wall.
    k.flight(9, 1, 37, 'east', 9, 2, 'spruce_stairs', head=5)
    k.flight(22, 10, 37, 'east', 9, 2, 'spruce_stairs', head=5)
    k.flight(18, 19, 38, 'west', 9, 2, 'spruce_stairs', head=5)
    for y, (a, d) in ((10, (11, 17)), (19, (24, 30)), (28, (10, 16))):
        k.fill(a, y, 36, d, y, 36, 'spruce_fence')
        k.fill(d + 1 if y < 28 else d + 1, y, 36, d + 1, y, 38, 'spruce_fence') if y == 28 else k.fill(a - 1, y, 36, a - 1, y, 38, 'spruce_fence')
    # Ground floor: the public side with its counter, and the hall of E.
    for x in (21, 22, 23):
        k.fill(x, 1, 24, x, 8, 24, LOG).fill(x, 1, 35, x, 8, 35, LOG)
    k.fill(22, 1, 25, 22, 8, 27, DAUB).fill(22, 1, 32, 22, 8, 34, DAUB).fill(22, 6, 28, 22, 8, 31, DAUB).fill(22, 5, 28, 22, 5, 31, 'stripped_spruce_wood[axis=z]')
    k.fill(24, 1, 30, 36, 1, 30, 'dark_oak_planks').fill(24, 2, 30, 36, 2, 30, 'spruce_slab[type=bottom]').air(35, 1, 30, 36, 2, 30)
    for x in (24, 27, 30, 33):
        k.fill(x, 2, 30, x, 4, 30, 'spruce_fence').set(x, 5, 30, 'spruce_fence')
    k.fill(24, 5, 30, 34, 5, 30, 'spruce_slab[type=bottom]')
    k.set(25, 2, 30, 'candle[candles=2,lit=true]').set(31, 2, 30, 'flower_pot').bench(37, 1, 24, 'west', 4)
    for x in (27, 28, 29, 32, 33):
        k.set(x, 1, 28 if x % 2 else 27, 'spruce_fence')
    k.shelves(33, 1, 35, 'north', 6, 5).set(25, 1, 32, 'spruce_stairs[facing=south]').set(28, 1, 32, 'spruce_stairs[facing=south]').set(31, 1, 32, 'spruce_stairs[facing=south]')
    k.chandelier(30, 8, 27, 2).chandelier(30, 8, 33, 2).rug(28, 24, 32, 26, 1, 'red', 'black')
    k.shelves(6, 1, 25, 'east', 11, 6, gaps=0.05).ladder(7, 30, 1, 6, 'east').chandelier(14, 8, 28, 2).chandelier(14, 8, 33, 2)
    for i in range(3):
        k.shelves(10 + i * 4, 1, 27, 'east', 6, 4, gaps=0.08)
    # First floor: births on the left, weddings on the right.
    k.fill(22, 10, 24, 22, 17, 35, DAUB).air(22, 10, 29, 22, 12, 31).fill(22, 10, 24, 22, 10, 28, STONE).fill(22, 10, 32, 22, 10, 35, STONE)
    for i in range(4):
        for j in range(2):
            x, z = 8 + i * 3, 26 + j * 5
            k.set(x, 10, z, 'birch_stairs[facing=west]').set(x + 1, 10, z, 'birch_stairs[facing=east]').set(x, 10, z + 1, 'light_blue_carpet' if (i + j) % 2 else 'pink_carpet').soft(x + 1, 10, z + 1, 'white_carpet')
    k.shelves(6, 10, 25, 'east', 10, 4).chandelier(13, 17, 29, 3).fill(8, 10, 23, 19, 10, 23, 'spruce_slab[type=top]').set(10, 11, 23, 'candle[candles=1,lit=true]').set(14, 11, 23, 'potted_blue_orchid')
    for i in range(3):
        k.bench(26, 10, 26 + i * 2, 'east', 1).fill(26, 10, 26 + i * 3, 29, 10, 26 + i * 3, 'spruce_stairs[facing=north]').fill(32, 10, 26 + i * 3, 35, 10, 26 + i * 3, 'spruce_stairs[facing=north]')
    k.rug(30, 23, 31, 35, 10, 'white').scatter(26, 24, 36, 35, 10, ['pink_carpet', 'white_carpet'], 0.16)
    k.fill(28, 10, 22, 28, 13, 22, 'flowering_azalea_leaves[persistent=true]').fill(33, 10, 22, 33, 13, 22, 'flowering_azalea_leaves[persistent=true]').fill(28, 14, 22, 33, 14, 22, 'flowering_azalea_leaves[persistent=true]')
    k.table(35, 10, 33, 2, 2, 'birch').set(35, 11, 33, 'cake[bites=1]').chandelier(30, 17, 29, 2, 2)
    # Second floor: the deaths. There is nothing to file.
    k.fill(22, 19, 24, 22, 26, 35, DAUB).air(22, 19, 29, 22, 21, 31).fill(22, 19, 24, 22, 19, 28, STONE).fill(22, 19, 32, 22, 19, 35, STONE)
    k.fill(6, 19, 25, 6, 23, 35, 'chiseled_bookshelf[facing=east]').desk(12, 19, 27, 'south', 5, 'dark_oak', ('black_candle[candles=1,lit=true]', 'air', 'black_candle[candles=1,lit=true]'))
    for i in range(3):
        k.fill(26 + i * 4, 19, 26, 26 + i * 4, 22, 34, 'chiseled_bookshelf[facing=east]')
    k.set(38, 26, 24, 'cobweb').set(24, 26, 34, 'cobweb').chandelier(14, 26, 30, 3).set(37, 19, 24, 'barrel[facing=up]')
    # The top: whoever keeps the register lives up here in the same house as everybody, with the office plant.
    k.fill(x0 - 1, 27, zf - 1, x1 + 1, 27, zf - 1, 'cc:eave_tile').fill(x0, 28, zf, x1, 28, zf, 'spruce_fence').fill(x0, 28, zf, x0, 28, zb, 'spruce_fence').fill(x1, 28, zf, x1, 28, zb, 'spruce_fence').fill(x0, 28, zb, x1, 28, zb, 'spruce_fence')
    house(k, 34, 26, 'north', 27)
    for j, r in enumerate((2.6, 2.9, 3.2, 3.5, 4.1)):
        k.disc(13, 28 + j, 29, r, 'terracotta' if j < 4 else 'orange_terracotta')
    k.disc(13, 32, 29, 3, 'coarse_dirt')
    again(k, 'plant').tree(13, 33, 29, 7, 'oak_log', 'oak_leaves', 3, 'round')
    k.path([(29, 25), (24, 30), (10, 35)], 2, {'cc:lanestone': 1}, y=27)
    k.table(20, 28, 25, 1, 1, 'spruce').chair(20, 28, 26, 'north').set(20, 29, 25, 'potted_dandelion')
    # The yard: spilt cards, the queue, stacks of ledgers.
    k.path([(30, 0), (30, 6), (30, zf - 2)], 4, LANE).path([(30, 9), (24, 11), (21, 12)], 3, LANE).path([(2, 41), (20, 42), (42, 41)], 2, LANE).path([(30, 14), (42, 18), (43, 41)], 2, LANE)
    for x, z in ((23, 3), (37, 3), (37, 13), (42, 20)):
        k.lamp(x, 1, z, 4)
    for x, z, w, d in ((3, 8, 3, 2), (5, 15, 2, 3), (26, 5, 2, 1), (34, 9, 3, 2), (40, 28, 2, 3), (2, 27, 1, 3)):
        k.fill(x, 0, z, x + w, 0, z + d, 'smooth_sandstone').fill(x, 0, z, x + w, 0, z, 'orange_terracotta')
    for i in range(6):
        k.set(3 + i // 2, 1 + i, 19, 'calcite').set(3 + i // 2, 1 + i, 20, 'calcite').set(3 + i // 2, 1 + i, 18, 'orange_terracotta' if i == 5 else 'calcite')
    k.fill(33, 1, 5, 33, 1, 8, 'spruce_stairs[facing=east]').fill(26, 1, 12, 26, 1, 14, 'spruce_fence').fill(34, 1, 12, 34, 1, 14, 'spruce_fence')
    k.ground(LAWN, edge=5).scatter(0, 0, 45, 21, 1, ['short_grass', 'poppy', 'dandelion', 'short_grass'], 0.09, on=('grass_block', 'moss_block'))
    k.loot(27, 28, 30, 'south').loot(37, 20, 24, 'south', kind='barrel').stand(17, 19, 24, 180, 'tiled_coat')
    k.set(37, 19, 24, 'spruce_planks')
    k.note(34, 1, 29, 'Register of Births', 'Ennis, a boy.\nEnnis, a girl.\nEnnis, twins.\nEnnis.\nEnnis.', 'Please state the name clearly.\n\nWe will write down Ennis.', facing='north')
    k.note(33, 10, 24, 'Register of Weddings', 'Ennis to Ennis.\nEnnis to Ennis.\n\nEnnis to Ennis. Ennis objected. Ennis was asked to sit down.', facing='south')
    k.note(15, 19, 30, 'Register of Deaths', 'None entered this year.\n\nWe could not be sure who it was.', 'The drawer is pulled out all the same. Somebody comes every week and stands in it and looks at the view.', facing='south')
    k.note(31, 28, 29, 'To Whoever Is Next', 'We ran out of room under E in the second year. MFLUX sent a bigger cabinet.\n\nIt is all E.', 'There is one drawer with no letter on it. It is for anybody who turns up with a name of their own.\n\nPlease water the plant.', facing='north')
    k.done()


# the green

def well(k, cx, cz, f, top=False):
    """One laying of the well: a curb, four posts, a windlass and a roof. The next one stands on it."""
    k.disc(cx, f, cz, 5.4, LANE if f else STONE)
    if f:
        k.disc(cx, f - 1, cz, 4.3, PLANK, inner=2)
        for d, (dx, dz) in DIRS.items():
            k.set(cx + dx * 5, f - 1, cz + dz * 5, 'spruce_stairs[facing=%s,half=top]' % {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}[d])
    k.air(cx - 3, f + 1, cz - 3, cx + 3, f + 5, cz + 3)
    k.ring(cx - 2, f + 1, cz - 2, cx + 2, f + 1, cz + 2, STONE).fill(cx - 1, f + 1, cz - 1, cx + 1, f + 1, cz + 1, 'water')
    for dx in (-3, 3):
        for dz in (-3, 3):
            k.fill(cx + dx, f + 1, cz + dz, cx + dx, f + 5, cz + dz, LOG)
            k.set(cx + dx, f + 4, cz + dz - dz // 3, 'spruce_stairs[facing=%s,half=top]' % ('north' if dz < 0 else 'south'))
    k.ring(cx - 3, f + 5, cz - 3, cx + 3, f + 5, cz + 3, 'stripped_spruce_wood[axis=x]')
    k.fill(cx - 3, f + 4, cz + 1, cx + 3, f + 4, cz + 1, 'spruce_log[axis=x]').set(cx - 1, f + 3, cz + 1, 'iron_chain[axis=y]').set(cx - 1, f + 2, cz + 1, 'cauldron').set(cx + 4, f + 4, cz + 1, 'spruce_fence')
    k.set(cx + 1, f + 4, cz - 3, 'lantern[hanging=true]').set(cx - 1, f + 4, cz + 3, 'lantern[hanging=true]')
    k.hip(cx - 3, cz - 3, cx + 3, cz + 3, f + 6, SLATES, over=1, stop=None if top else 3, cap='cc:eave_tile')


def stall(k, x, z, out, loaf=True):
    """A stall seven wide with a striped awning. They all sell the one loaf."""
    p = Local(k, x, z, out)
    p.fill(0, 0, 0, 6, 0, 3, PLANK).fill(0, 1, 0, 6, 1, 0, PLANK).set(0, 1, 0, LOG).set(6, 1, 0, LOG)
    p.fill(1, 2, 0, 5, 2, 0, 'white_carpet').air(3, 2, 0, 3, 2, 0)
    if loaf:
        p.set(3, 2, 0, 'mud_brick_slab[type=bottom]')
    for a in (0, 6):
        p.fill(a, 2, 0, a, 4, 0, 'spruce_fence').fill(a, 1, 3, a, 5, 3, LOG)
    p.fill(1, 1, 3, 5, 1, 3, 'barrel[facing=<out>]').fill(1, 2, 3, 5, 2, 3, 'spruce_slab[type=bottom]').set(2, 3, 3, 'decorated_pot') if loaf else p.set(5, 1, 3, 'barrel[facing=<out>]')
    p.set(4, 1, 2, 'hay_block[axis=y]')
    for a in range(-1, 8):
        c = 'red_wool' if a % 2 else 'white_wool'
        p.set(a, 4, -1, c).set(a, 5, 0, c).set(a, 5, 1, c).set(a, 6, 2, c).set(a, 6, 3, c)
    p.set(3, 4, 0, 'lantern[hanging=true]')


def kennel(k, x, z, out):
    p = Local(k, x, z, out)
    p.fill(0, 1, 0, 2, 2, 3, DAUB).fill(0, 1, 0, 0, 2, 0, LOG).fill(2, 1, 0, 2, 2, 0, LOG).air(1, 1, 0, 1, 1, 2).fill(1, 0, 0, 1, 0, 2, 'hay_block[axis=<b>]')
    for b in range(-1, 5):
        p.set(-1, 2, b, SLATES + '[facing=<right>]').set(3, 2, b, SLATES + '[facing=<left>]').set(0, 3, b, SLATES + '[facing=<right>]').set(2, 3, b, SLATES + '[facing=<left>]').set(1, 4, b, 'cc:eave_tile' if 0 <= b < 4 else 'deepslate_tile_slab[type=bottom]')
        p.set(1, 3, b, DAUB) if 0 <= b < 4 else None
    p.set(1, 1, -2, 'flower_pot').set(0, 1, -1, 'spruce_fence')


def bench_round(k, x, z, r=2):
    for d, (dx, dz) in DIRS.items():
        for i in (-1, 0, 1):
            k.soft(x + dx * r + dz * i, 1, z + dz * r + dx * i, 'spruce_stairs[facing=%s]' % {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}[d])


def village_green(c):
    b = c.build('again_village_green', (62, 41, 62), 'the green in the middle of the copied village; the well was laid on the same spot until it was a tower of wells, and a market round it sells the same loaf on every stall')
    k = Craft(b)
    cx = cz = 31
    # Paths, and the ring round the well.
    for a, e in (((cx, 0), (cx, 61)), ((0, cz), (61, cz))):
        k.path([a, e], 4, LANE)
    k.disc(cx, 0, cz, 12, LANE).disc(cx, 0, cz, 9, {'cc:lanestone': 3, 'cobblestone': 2, 'mossy_cobblestone': 1})
    # Four wells, each laid a block out from the last, and one doorstep laid over and over until it went round them.
    slips = ((0, 0), (1, 0), (1, 1), (0, 1))
    for i, (dx, dz) in enumerate(slips):
        well(k, cx + dx, cz + dz, i * 9, top=i == 3)
    for i in range(3, 0, -1):
        dx, dz = slips[i]
        k.fill(cx + dx, i * 9 - 1, cz + dz, cx + dx, i * 9, cz + dz, 'water[level=8]').fill(cx + dx, i * 9 - 7, cz + dz, cx + dx, i * 9 - 1, cz + dz, 'water[level=8]')
    k.set(cx, 40, cz + 1, 'lightning_rod').set(cx, 39, cz + 1, 'gold_block').set(cx, 38, cz + 1, 'cc:eave_tile')
    helix(k, cx + 0.5, cz + 0.5, 6.2, 8.2, 1, 28, 'stone_brick_slab', turn=0.0, per=18, rail='spruce_fence')
    for i in range(12):
        a = math.tau * i / 12
        x, z = round(cx + 0.5 + math.cos(a) * 8.4), round(cz + 0.5 + math.sin(a) * 8.4)
        y = 40
        while y > 1 and not (k.get(x, y, z) or '').startswith('stone_brick'):
            y -= 1
        for j in range(1, y):
            k.soft(x, j, z, LOG if i % 3 == 0 else 'spruce_fence')
    # The market. Eight stalls, one loaf each. One has sold out.
    for i, (x, z, out) in enumerate(((22, 13, 'south'), (46, 13, 'south'), (16, 49, 'north'), (40, 49, 'north'), (13, 16, 'east'), (13, 40, 'east'), (49, 22, 'west'), (49, 46, 'west'))):
        stall(k, x, z, out, loaf=i != 5)
    # Lost dogs, every one of them Ennis.
    for i in range(6):
        kennel(k, 6 + i * 5, 57, 'north')
    k.fill(3, 1, 53, 30, 1, 53, 'spruce_fence').air(12, 1, 53, 13, 1, 53)
    # The board, with the same bill on it eleven times.
    k.fill(40, 1, 6, 40, 6, 6, LOG).fill(52, 1, 6, 52, 6, 6, LOG).fill(41, 2, 6, 51, 5, 6, PLANK).fill(39, 7, 5, 53, 7, 5, SLATES + '[facing=south]').fill(39, 7, 6, 53, 7, 6, SLATES + '[facing=north]')
    for i in range(6):
        for j in range(2):
            k.set(41 + i * 2, 2 + j * 2, 7, 'birch_wall_sign[facing=south]').set(41 + i * 2, 3 + j * 2, 7, 'birch_wall_sign[facing=south]')
    k.path([(46, 9), (40, 12), (34, 16)], 3, LANE)
    # Thursday's supper, laid.
    k.table(4, 1, 24, 2, 3, 'spruce')
    for j in range(2):
        k.table(55, 1, 26 + j * 5, 2, 5, 'spruce')
    k.fill(54, 1, 26, 54, 1, 35, 'spruce_stairs[facing=west]').fill(57, 1, 26, 57, 1, 35, 'spruce_stairs[facing=east]')
    for z in range(26, 36):
        k.set(55 + z % 2, 2, z, 'candle[candles=2,lit=true]' if z % 3 == 0 else 'white_carpet')
    # The pond and the same oak four times.
    for x in range(44, 60):
        for z in range(51, 62):
            if ((x - 51.5) / 7) ** 2 + ((z - 56) / 4.4) ** 2 < 1:
                k.set(x, 0, z, 'water')
            elif ((x - 51.5) / 8.6) ** 2 + ((z - 56) / 5.9) ** 2 < 1:
                k.set(x, 0, z, LAWN)
    k.fill(50, 0, 51, 51, 0, 55, PLANK).set(50, 1, 55, 'spruce_fence').set(51, 1, 53, 'barrel[facing=up]').set(54, 1, 57, 'lily_pad').set(48, 1, 56, 'lily_pad').set(55, 1, 55, 'lily_pad')
    for x, z in ((8, 8), (55, 14), (6, 47), (57, 42)):
        again(k, 'the oak').tree(x, 1, z, 11, 'oak_log', 'oak_leaves', 4, 'wide')
        bench_round(k, x, z)
    lamps(k, ((27, 6), (35, 6), (27, 55), (35, 55), (6, 27), (6, 35), (56, 22), (56, 37), (20, 20), (42, 20), (20, 42), (42, 42)))
    k.ground(LAWN, edge=6).scatter(0, 0, 61, 61, 1, ['short_grass', 'short_grass', 'poppy', 'dandelion', 'oxeye_daisy'], 0.08, on=('grass_block', 'moss_block'))
    for x, z in ((46, 53), (47, 52), (57, 59), (56, 60), (58, 54), (45, 58)):
        if k.get(x, 0, z) == 'grass_block' and any(k.get(x + dx, 0, z + dz) == 'water' for dx, dz in DIRS.values()):
            k.fill(x, 1, z, x, 2 + x % 2, z, 'sugar_cane')
    k.loot(cx + 4, 28, cz + 1, 'west').loot(15, 1, 14, 'north', kind='barrel')
    k.note(46, 1, 9, 'Notice Board', 'LOST\nOne dog. Answers to Ennis.\n\nFOUND\nOne dog. Answers to Ennis.', 'Please do not bring us any more dogs.\n\nThe market is on Thursday. It is always Thursday.', facing='south')
    k.note(cx - 3, 28, cz + 1, 'Parish Water', 'The well was laid here on Monday. It was laid here again on Tuesday.\n\nWe have asked for it to stop. They say the order went in once and once is all it takes.',
           'Whoever wants the good water has to come up here for it. It is the same water.', facing='west')
    k.note(18, 1, 52, 'Found Dogs', 'All of them come when you call. All of them come at once.\n\nOne bowl each. No names on the bowls, please. We tried that.', facing='north')
    k.done()


# the last good copy

OAK = 'stripped_oak_log[axis=y]'


def pole(k, x, z, h):
    """A surveyor's rod, red and white."""
    for j in range(h):
        k.set(x, 1 + j, z, 'red_concrete' if j // 2 % 2 == 0 else 'white_concrete')


def last_good_copy(c):
    b = c.build('again_last_good_copy', (60, 36, 46), 'the first house, the one the rest were copied from, with the copying frame still standing over it and the next copy half laid beside it; you can tell the real one because it is lived in and '
                'the step creaks, and Ennis was the dog')
    k = Craft(b)
    brick, wall = {'bricks': 4, 'cobblestone': 1}, {DAUB: 1}
    # the house that is lived in. Ground floor, an upper floor that leans out over it, a wing and a lean to.
    x0, x1, z0, z1 = 10, 23, 17, 27
    k.fill(x0, 0, z0, x1, 0, z1, 'oak_planks').ring(x0, 1, z0, x1, 4, z1, wall).ring(x0, 1, z0, x1, 1, z1, STONE).air(x0 + 1, 1, z0 + 1, x1 - 1, 4, z1 - 1)
    for x in (x0, 14, 19, x1):
        k.fill(x, 1, z0, x, 4, z0, OAK).fill(x, 1, z1, x, 4, z1, OAK)
    for z in (z0, 22, z1):
        k.fill(x0, 1, z, x0, 4, z, OAK).fill(x1, 1, z, x1, 4, z, OAK)
    # The upper floor sticks out one block at the front on its beams.
    k.fill(x0, 5, z0 - 1, x1, 5, z1, 'oak_planks')
    for x in range(x0, x1 + 1, 2):
        k.fill(x, 5, z0 - 1, x, 5, z0, 'stripped_oak_log[axis=z]').set(x, 4, z0 - 1, 'oak_stairs[facing=south,half=top]')
    k.ring(x0, 6, z0 - 1, x1, 9, z1, wall).air(x0 + 1, 6, z0, x1 - 1, 9, z1 - 1)
    k.fill(x0, 6, z0 - 1, x1, 6, z0 - 1, 'stripped_oak_wood[axis=x]').fill(x0, 9, z0 - 1, x1, 9, z0 - 1, 'stripped_oak_wood[axis=x]').fill(x0, 9, z1, x1, 9, z1, 'stripped_oak_wood[axis=x]')
    for x in (x0, 14, 19, x1):
        k.fill(x, 6, z0 - 1, x, 9, z0 - 1, OAK).fill(x, 6, z1, x, 9, z1, OAK)
    for x, y in ((11, 7), (13, 8), (22, 7), (20, 8)):
        k.set(x, y, z0 - 1, 'stripped_oak_wood[axis=x]')
    top = k.gable(x0, z0 - 1, x1, z1, 10, 'deepslate_tile_stairs', DAUB, axis='x', over=1, ridge='cc:eave_tile', trim='oak_stairs')
    # The wing comes forward on the right with its own roof.
    w0, w1, v0, v1 = 21, 28, 12, 21
    k.fill(w0, 0, v0, w1, 0, v1, 'oak_planks').ring(w0, 1, v0, w1, 6, v1, wall).ring(w0, 1, v0, w1, 1, v1, STONE).air(w0 + 1, 1, v0 + 1, w1 - 1, 6, v1 - 1)
    for x, z in ((w0, v0), (w1, v0), (w1, v1), (w1, 17), (w0, v1)):
        k.fill(x, 1, z, x, 6, z, OAK)
    k.fill(w0, 6, v0, w1, 6, v0, 'stripped_oak_wood[axis=x]').fill(w1, 6, v0, w1, 6, v1, 'stripped_oak_wood[axis=z]')
    k.gable(w0, v0, w1, v1 + 2, 7, 'deepslate_tile_stairs', DAUB, axis='z', over=1, ridge='cc:eave_tile', trim='oak_stairs')
    k.air(x0 + 1, 6, z0, x1 - 1, 9, z1 - 1).air(w0 + 1, 1, v0 + 1, w1 - 1, 6, 16).air(w0 + 1, 1, 17, x1 - 1, 4, v1).fill(x0 + 1, 5, z0, x1 - 1, 5, z1 - 1, 'oak_planks')
    # Patches. Somebody has been up there with whatever tile they had.
    k.rng.seed(5)
    for (x, y, z), role in sorted(k.b.grid.items()):
        name = k.b.palette[role]
        if 'deepslate_tile_stairs' in name and k.rng.random() < 0.13:
            k.set(x, y, z, name.replace('minecraft:', '').replace('deepslate_tile', k.rng.choice(['brick', 'cobbled_deepslate', 'spruce', 'mossy_cobblestone'])))
    # The chimney leans, a block at a time.
    for j in range(20):
        x = 8 - (j > 9) - (j > 14)
        k.fill(x, 1 + j, 21, x + 1, 1 + j, 23, brick)
    k.fill(7, 0, 20, 9, 1, 24, STONE).set(6, 21, 22, 'campfire[lit=true]').fill(6, 21, 21, 7, 21, 21, 'brick_slab[type=bottom]').fill(6, 21, 23, 7, 21, 23, 'brick_slab[type=bottom]')
    # Windows, no two the same.
    k.window(12, 2, z0, 'north', 3, 2, sill='oak_stairs', shutters='oak_trapdoor').window(12, 7, z0 - 1, 'north', 1, 2, sill='oak_stairs', shutters='oak_trapdoor').window(16, 7, z0 - 1, 'north', 3, 2, sill='oak_stairs').window(21, 7, z0 - 1, 'north', 1, 1)
    k.window(24, 2, v0, 'north', 4, 3, sill='oak_stairs', lintel='oak_stairs', shutters='spruce_trapdoor').window(25, 8, v0, 'north', 2, 1, glass='orange_stained_glass_pane')
    k.window(w1, 2, 15, 'east', 2, 2, sill='oak_stairs').window(w1, 2, 19, 'east', 1, 3).window(x0, 7, 19, 'west', 2, 2, sill='oak_stairs').window(12, 2, z1, 'south', 2, 2, sill='oak_stairs').window(21, 7, z1, 'south', 2, 2, sill='oak_stairs', shutters='oak_trapdoor').window(14, 7, z1, 'south', 3, 2, sill='oak_stairs')
    k.set(17, 7, z0 - 1, 'oak_planks')
    # The porch and the step that creaks.
    k.door(17, 1, z0, 'north', 'oak_door').fill(15, 1, z0 - 3, 15, 3, z0 - 3, 'oak_fence').fill(19, 1, z0 - 3, 19, 3, z0 - 3, 'oak_fence')
    k.fill(14, 4, z0 - 4, 20, 4, z0 - 4, 'deepslate_tile_stairs[facing=south]').fill(14, 4, z0 - 3, 20, 4, z0 - 2, 'deepslate_tile_slab[type=top]').fill(15, 0, z0 - 3, 19, 0, z0 - 1, 'oak_planks').set(17, 1, z0 - 4, 'oak_slab[type=bottom]').set(16, 1, z0 - 4, 'oak_slab[type=bottom]')
    k.set(16, 3, z0 - 2, 'lantern[hanging=true]').set(19, 1, z0 - 1, 'oak_stairs[facing=south]').set(15, 1, z0 - 1, 'potted_oxeye_daisy')
    # Inside: the kitchen in the wing, the sitting room by the fire, two beds over it.
    k.hearth(9, 1, 22, 'east', brick, 'oak_slab[type=bottom]', 3, 3).set(10, 1, 20, 'barrel[facing=up]')
    k.rug(12, 20, 16, 24, 1, 'red', 'brown').chair(13, 1, 21, 'west', 'oak_stairs').chair(13, 1, 23, 'west', 'oak_stairs').shelves(11, 1, 26, 'north', 4, 3, extra=('decorated_pot',)).set(12, 1, 19, 'white_wool').set(12, 2, 19, 'white_carpet')
    k.table(24, 1, 15, 2, 4, 'oak').chair(23, 1, 16, 'east', 'oak_stairs').chair(23, 1, 17, 'east', 'oak_stairs').chair(26, 1, 16, 'west', 'oak_stairs').chair(26, 1, 17, 'west', 'oak_stairs')
    k.set(24, 2, 15, 'blue_candle[candles=1,lit=false]').set(25, 2, 16, 'cake[bites=2]').set(24, 2, 17, 'flower_pot').set(25, 2, 18, 'candle[candles=3,lit=true]')
    k.stove(27, 1, 13, 'west', 5).fill(27, 1, 14, 27, 1, 14, 'crafting_table').fill(22, 1, 13, 23, 1, 13, 'barrel[facing=south]').set(22, 2, 13, 'potted_fern').shelves(22, 1, 20, 'north', 1, 1).chandelier(24, 6, 16, 1)
    k.flight(20, 1, 26, 'west', 5, 2, 'oak_stairs', head=4)
    k.fill(16, 6, 24, 19, 6, 24, 'oak_fence').fill(20, 6, 25, 20, 6, 26, 'oak_fence').set(16, 4, 21, 'lantern[hanging=true]')
    k.bed(21, 6, 25, 'south', 'red').bed(22, 6, 25, 'south', 'red').set(20, 6, 26, 'barrel[facing=up]').bed(12, 6, 18, 'west', 'light_blue')
    k.set(11, 6, 21, 'crafting_table').set(11, 7, 21, 'lantern').rug(14, 18, 18, 21, 6, 'yellow', 'white').set(22, 6, 17, 'loom[facing=west]').fill(11, 6, 24, 11, 8, 24, 'bookshelf').set(13, 6, 20, 'spruce_slab[type=bottom]')
    k.set(17, 9, 20, 'lantern[hanging=true]').fill(17, 10, 20, 17, 10, 20, 'oak_planks').beams(x0 + 1, z0, x1 - 1, z1 - 1, 10, 'stripped_oak_log', 5, 'z')
    # The garden: beans in rows, a tree with a swing, washing, a dog's house with one bowl and a name over it.
    k.path([(17, 0), (17, 6), (17, z0 - 4)], 2, {'dirt_path': 3, 'cobblestone': 1}).path([(17, 12), (8, 13), (4, 20), (6, 32), (18, 31)], 1, 'dirt_path')
    for i in range(3):
        k.fill(4 + i * 3, 0, 3, 4 + i * 3, 0, 10, 'farmland[moisture=7]').fill(4 + i * 3, 1, 3, 4 + i * 3, 1, 10, ('carrots[age=7]', 'wheat[age=7]', 'beetroots[age=3]')[i])
    k.set(5, 0, 11, 'water').fill(2, 1, 2, 12, 1, 2, 'oak_fence').fill(2, 1, 2, 2, 1, 12, 'oak_fence').fill(20, 1, 2, 30, 1, 2, 'oak_fence').fill(13, 1, 2, 15, 1, 2, 'rose_bush[half=lower]').fill(13, 2, 2, 15, 2, 2, 'rose_bush[half=upper]')
    k.fill(12, 0, 2, 16, 0, 2, 'grass_block').set(12, 1, 4, 'composter[level=5]').set(12, 1, 6, 'pumpkin').set(12, 1, 9, 'hay_block[axis=x]')
    k.tree(9, 1, 34, 9, 'oak_log', 'oak_leaves', 4, 'wide', 0.0).tree(27, 1, 6, 6, 'cherry_log', 'cherry_leaves', 3)
    k.fill(16, 1, 33, 16, 4, 33, 'oak_fence').fill(26, 1, 33, 26, 4, 33, 'oak_fence').fill(17, 4, 33, 25, 4, 33, 'iron_chain[axis=x]')
    for x, col in ((18, 'white'), (19, 'white'), (21, 'light_blue'), (23, 'red'), (24, 'red')):
        k.fill(x, 3, 33, x, 3 if col == 'light_blue' else 2, 33, col + '_wool')
    kennel(k, 4, 27, 'west')
    # the copying frame. Four legs, two rails over the roof and a head with one eye that stopped between the two houses.
    iron, grey = 'iron_block', 'light_gray_concrete'
    for x in (4, 31, 56):
        for z in (14, 30):
            k.fill(x - 1, 0, z - 1, x + 1, 0, z + 1, 'polished_deepslate').fill(x - 1, 1, z - 1, x + 1, 1, z + 1, 'polished_deepslate')
            for j in range(2, 26):
                for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    k.set(x + dx, j, z + dz, grey)
                if j % 6 == 0:
                    k.fill(x - 1, j, z - 1, x + 1, j, z + 1, iron).set(x, j, z, 'air')
                else:
                    t = (j % 6 - 3)
                    if abs(t) < 2:
                        k.set(x, j, z - 1, 'iron_bars').set(x, j, z + 1, 'iron_bars').set(x - 1, j, z, 'iron_bars').set(x + 1, j, z, 'iron_bars')
    for z in (13, 15, 29, 31):
        k.truss((2, 26, z), (58, 26, z), grey, 3, 'iron_bars', 4)
    for z in (14, 30):
        k.fill(2, 29, z, 58, 29, z, 'polished_deepslate').fill(2, 26, z, 58, 26, z, 'polished_deepslate')
    k.ladder(4, 28, 1, 29, 'north', grey).set(4, 30, 28, 'air')
    # The carriage, the eye that looks at the first house and the mouth that lays the next.
    k.fill(29, 30, 12, 34, 30, 32, 'polished_deepslate').fill(30, 31, 12, 33, 31, 32, 'polished_deepslate_slab[type=bottom]').fill(29, 31, 12, 29, 31, 32, 'iron_bars').fill(34, 31, 12, 34, 31, 32, 'iron_bars')
    k.fill(29, 24, 19, 33, 29, 25, grey).fill(28, 25, 20, 34, 28, 24, 'iron_block').fill(30, 31, 20, 33, 33, 24, grey).fill(31, 34, 22, 31, 34, 22, 'redstone_lamp[lit=true]').set(31, 35, 22, 'lightning_rod')
    for x, y in ((27, 25), (26, 24)):
        k.wheel(x, y, 22, 3, 'x', 'black_concrete', 'light_blue_stained_glass', 'sea_lantern')
    k.fill(34, 26, 20, 40, 27, 24, grey).fill(34, 28, 22, 40, 28, 22, 'polished_deepslate')
    for z in (18, 21, 24):
        k.fill(41, 26, min(z, 21), 41, 27, max(z, 21), 'waxed_cut_copper').fill(41, 15, z, 41, 25, z, 'waxed_copper_grate').fill(41, 12, z, 41, 14, z, 'waxed_cut_copper').set(41, 11, z, 'lightning_rod[facing=down]')
    # the next copy, laid from the far end as far back as the frame got. It has the front, the chimney and no stairs.
    house(k, 40, 18, 'north')
    for (x, y, z), role in sorted(k.b.grid.items()):
        if 38 <= x <= 50 and 0 < y < 15 and 15 <= z <= 27 and (48 - x) * 1.1 + y * 0.9 + k.rng.random() * 1.3 > 10.2 or 38 <= x < 40 and 0 < y < 9 and 15 <= z <= 27:
            k.b.grid.pop((x, y, z))
    for x in range(40, 50):
        for z in (18, 24):
            k.soft(x, 0, z, DAUB)
    for x, z in ((38, 16), (50, 16), (38, 26), (50, 26)):
        pole(k, x, z, 3)
    for x, z, h in ((7, 15, 14), (30, 10, 9), (12, 29, 12), (29, 26, 10)):
        pole(k, x, z, h)
    k.fill(52, 1, 19, 54, 2, 21, DAUB).fill(53, 3, 20, 54, 3, 20, DAUB).fill(52, 1, 23, 53, 1, 26, PLANK).fill(52, 2, 24, 53, 2, 25, PLANK)
    k.fill(43, 1, 33, 45, 1, 33, 'polished_deepslate').console(43, 1, 36, 'south', 4).set(47, 1, 35, 'barrel[facing=up]').set(48, 1, 35, 'barrel[facing=up]').lamp(41, 1, 35, 5, 'iron_bars', foot='polished_deepslate_wall')
    k.path([(31, 40), (42, 38), (52, 38), (58, 30)], 3, {'gravel': 2, 'coarse_dirt': 1}).path([(44, 37), (44, 28), (44, 14)], 2, {'coarse_dirt': 2, 'gravel': 1})
    for x in range(36, 53):
        for z in range(14, 29):
            if k.b.grid.get((x, 0, z)) is None and k.rng.random() < 0.9:
                k.set(x, 0, z, {'coarse_dirt': 3, 'dirt': 1, 'gravel': 1})
    k.ground(LAWN, edge=5).scatter(0, 0, 59, 45, 1, ['short_grass', 'short_grass', 'poppy', 'cornflower', 'oxeye_daisy'], 0.1, on=('grass_block', 'moss_block'))
    k.loot(22, 6, 19, 'west')
    k.note(19, 1, 19, 'Pinned by the Door', 'This one is the first.\n\nYou can tell because the step creaks. None of the others creak.', 'Do not let them copy it again.\n\nIf they do, the real one has the chip out of the blue cup.', facing='north')
    k.note(4, 1, 23, 'Over the Kennel', 'ENNIS\n\nGood dog. Comes when he is called.', 'I was calling him in for his supper when the light went over.\n\nIt must have had the name in it by then.', facing='west')
    k.note(45, 1, 38, 'Job Sheet', 'Subject: one house. Take front, back, roof, chimney, sound.\n\nCopies wanted: 1', 'Fault: counter does not stop.\n\nWe have turned it off at the wall. It is laying the wall.', facing='south')
    k.done()


# the bell square

def lodging(p, a, d=7, up=True, door=True, furnished=True, upside=False):
    """One house in a row of them, its left post at a: the front, the walls between and what is in it."""
    x, z = p.at(a, 0)
    q = Local(p.k, x, z, p.out, p.y)
    for i in (0, 8):
        q.fill(i, 1, 1, i, 5, d - 1, DAUB)
    q.fill(1, 1, d - 1, 7, 5, d - 1, DAUB).fill(1, 0, 1, 7, 0, d - 2, PLANK).fill(0, 6, 0, 8, 6, d - 1, PLANK)
    if furnished:
        room(q, 9, d)
        q.door(4, 1, d - 1) if up else None
    else:
        q.air(1, 1, 1, 7, 5, d - 2)
    front(q, door=door, pots=furnished)
    if upside:
        flipped = {}
        for i in range(9):
            for b in (-1, 0):
                for y in range(1, 6):
                    x, z = q.at(i, b)
                    flipped[(x, q.y + 6 - y, z)] = p.k.b.grid.pop((x, q.y + y, z), None)
        for (x, y, z), role in flipped.items():
            block = p.k.b.palette[role].replace('minecraft:', '').replace('civilcraft:', 'cc:') if role else 'air'
            swap = {'half=top': 'half=bottom', 'half=bottom': 'half=top', 'half=lower': 'half=upper', 'half=upper': 'half=lower'}
            for old, new in swap.items():
                if old in block:
                    block = block.replace(old, new)
                    break
            if not block.startswith(('potted', 'lantern', 'spruce_door')):
                p.k.set(x, y, z, block)
        q.fill(1, 1, 1, 7, 5, d - 2, 'air').set(4, 5, 3, 'spruce_stairs[facing=<out>,half=top]').fill(3, 5, 4, 4, 5, 4, 'spruce_slab[type=top]').set(2, 5, 4, 'crafting_table').set(6, 5, 4, 'barrel[facing=down]').set(4, 1, 3, 'lantern').air(4, 1, 0, 4, 2, 0)
    return q


def big_bell(k, cx, y, cz):
    """The bell, eleven wide, gold at the lip and cracked up one side."""
    for j, r in enumerate((6.0, 5.6, 5.2, 4.9, 4.6, 4.4, 4.2, 4.0, 3.6, 2.8)):
        k.disc(cx, y + j, cz, r, 'gold_block' if j == 0 else 'waxed_cut_copper' if j in (2, 6) else {'waxed_copper_block': 5, 'waxed_exposed_copper': 1}, inner=max(1, r))
    k.disc(cx, y + 9, cz, 2.8, 'waxed_copper_block').disc(cx, y + 10, cz, 1.4, 'gold_block')
    for j, i in enumerate((0, 0, 1, 1, 0, -1)):
        for r in (3, 4, 5, 6, 7):
            k.set(cx + r, y + j, cz + i, 'air')
    k.fill(cx, y + 1, cz, cx, y + 8, cz, 'iron_chain[axis=y]').ball(cx, y - 0.2, cz, 1.3, 'raw_gold_block')


def bell_square(c):
    b = c.build('again_bell_square', (97, 62, 97), 'the square where the bell is rung for Ennis; the one front was laid all the way round it and then twice more on top, each a little further back, so it stands like a theatre with the same '
                'house in every seat; the way down is under the bell')
    k = Craft(b)
    m, worn = 48, {'cc:lanestone': 14, 'cobblestone': 1}
    # The masses: three terraces, each five back and seven up from the last.
    for x in range(0, 97):
        for z in range(0, 97):
            d = max(abs(x - m), abs(z - m))
            if 28 <= d <= 46:
                k.set(x, 0, z, 'cobblestone')
                k.air(x, 1, z, x, 20, z)
                if d <= 39:
                    k.set(x, 6, z, PLANK).set(x, 7, z, worn if d <= 33 else PLANK)
                else:
                    k.set(x, 6, z, PLANK).set(x, 7, z, PLANK)
                if d >= 33:
                    k.set(x, 13, z, PLANK).set(x, 14, z, worn if d <= 38 else PLANK)
                if d >= 38:
                    k.set(x, 20, z, PLANK)
    sides = ('south', 'west', 'north', 'east')

    def side(out, n, dist, y):
        dx, dz = DIRS[out]
        p = Local(k, m - dx * dist, m - dz * dist, out, y)
        x, z = p.at(-4 * n, 0)
        return Local(k, x, z, out, y)
    for s, out in enumerate(sides):
        for t, (n, dist) in enumerate(((7, 28), (8, 33), (9, 38))):
            p = side(out, n, dist, t * 7)
            for i in range(n):
                lodging(p, i * 8, d=9 if t == 2 else 7, up=t == 0, upside=(s, t, i) == (2, 1, 5))
            # The strip left over at each corner, the eaves and the rail of the terrace over them.
            for a in (-(dist - 4 * n), 8 * n):
                p.fill(a, 1, 0, a + dist - 4 * n, 5, 0, DAUB).fill(a, 1, 0, a + dist - 4 * n, 1, 0, STONE) if dist > 4 * n else None
            lo, hi = 4 * n - dist, 4 * n + dist
            p.fill(lo, 6, 0, hi, 6, 0, 'stripped_spruce_wood[axis=<a>]').fill(lo + 1, 6, -1, hi - 1, 6, -1, SLATES + '[facing=<in>]')
            if t < 2:
                p.fill(lo + 1, 8, 0, hi - 1, 8, 0, 'spruce_fence').fill(lo, 7, 0, hi, 7, 0, 'cc:eave_tile')
                # The last house of the row is the stair to the next terrace.
                a = 8 * n - 8
                p.air(a + 1, 1, 1, a + 7, 5, 5).air(a + 3, 1, -1, a + 5, 3, 0).fill(a + 1, 0, 1, a + 7, 0, 5, STONE)
                p.set(a + 7, 5, 1, 'lantern[hanging=true]')
                for j in range(7):
                    for w in (2, 3):
                        p.air(a + 1 + j, 2 + j, w, a + 1 + j, 5 + j, w).fill(a + 1 + j, 1, w, a + 1 + j, 1 + j, w, STONE).set(a + 1 + j, 1 + j, w, 'stone_brick_stairs[facing=<right>]')
                p.air(a + 8, 8, 2, a + 9, 11, 3).fill(a + 3, 8, 1, a + 7, 8, 1, 'spruce_fence').fill(a + 3, 8, 4, a + 7, 8, 4, 'spruce_fence').fill(a + 2, 8, 1, a + 2, 8, 4, 'spruce_fence')
        # Outside it is the same again, three high.
        p = side({'south': 'north', 'north': 'south', 'west': 'east', 'east': 'west'}[out], 11, -46, 0)
        q = Local(k, p.x, p.z, p.out, 0)
        for t in range(3):
            q.y = t * 7
            for i in range(11):
                if t == 0:
                    lodging(q, i * 8, up=True, furnished=i % 5 != 0)
                else:
                    x, z = q.at(i * 8, 0)
                    front(Local(k, x, z, q.out, t * 7), pots=False, door=True, hood=t == 1)
            for a in (-2, 89):
                q.fill(a, 1, 0, a + 1, 6, 0, STONE if t == 0 else DAUB)
            q.fill(-2, 6, 0, 90, 6, 0, 'stripped_spruce_wood[axis=<a>]').fill(-2, 6, -1, 90, 6, -1, 'spruce_stairs[facing=<in>,half=top]' if t < 2 else 'spruce_planks')
    # One roof goes all the way round.
    for x in range(1, 96):
        for z in range(1, 96):
            ax, az = abs(x - m), abs(z - m)
            d = max(ax, az)
            if 37 <= d <= 47:
                rise = min(d - 37, 47 - d)
                way = ('west' if x < m else 'east') if ax >= az else ('north' if z < m else 'south')
                if d > 42:
                    way = {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}[way]
                k.set(x, 21 + rise, z, 'cc:eave_tile' if d == 42 else SLATES + '[facing=%s]' % way)
                if 38 <= d <= 46 and rise > 1:
                    k.soft(x, 20 + rise, z, 'spruce_slab[type=top]')
    for out in sides:
        p = side(out, 9, 38, 0)
        for i in range(9):
            p.fill(i * 8 + 5, 21, 6, i * 8 + 5, 28, 6, 'bricks').set(i * 8 + 5, 29, 6, 'campfire[lit=true]')
    # Three streets come in under the houses.
    for out in ('south', 'north', 'west'):
        p = side(out, 7, 28, 0)
        p.air(25, 1, -1, 31, 5, 19).fill(25, 0, -1, 31, 0, 19, LANE)
        for b in (0, 6, 12, 18):
            for a, way in ((25, '<right>'), (31, '<left>')):
                p.fill(a, 1, b, a, 5, b, 'stone_bricks').set(a + (1 if a == 25 else -1), 5, b, 'stone_brick_stairs[facing=%s,half=top]' % ('<left>' if a == 25 else '<right>'))
        p.fill(24, 1, 1, 24, 5, 17, STONE).fill(32, 1, 1, 32, 5, 17, STONE).set(28, 5, 3, 'lantern[hanging=true]').set(28, 5, 9, 'lantern[hanging=true]').set(28, 5, 15, 'lantern[hanging=true]')
        p.air(24, 1, 9, 24, 2, 9).air(32, 1, 9, 32, 2, 9)
    # The back way. It runs behind every front, all the way round.
    for out in sides:
        p = side(out, 7, 28, 0)
        for a in range(-6, 63, 8):
            p.soft(a, 5, 9, 'lantern[hanging=true]')
            if a % 3 == 0:
                p.soft(a + 1, 1, 7, 'barrel[facing=up]').soft(a + 2, 1, 7, 'barrel[facing=<in>]')
    # The bell tower, where three of the houses on the west side would have been.
    t0, t1, u0, u1, cx, cz, belfry = 2, 20, 39, 57, 11, 48, 27
    tower = {'stone_bricks': 6, 'mossy_stone_bricks': 1, 'cc:lanestone': 2, 'cracked_stone_bricks': 1}
    top = belfry + 15
    k.fill(t0, 0, u0, t1, 0, u1, 'stone_bricks').air(t0, 1, u0, t1 + 1, 61, u1).ring(t0, 1, u0, t1, top, u1, tower).ring(t0 + 1, 1, u0 + 1, t1 - 1, belfry, u1 - 1, 'stone_bricks')
    for x in (t0, t1 - 2):
        for z in (u0, u1 - 2):
            k.fill(x, 0, z, x + 2, top, z + 2, tower)
            ex, ez = x - 1 if x == t0 else x + 3, z - 1 if z == u0 else z + 3
            k.fill(ex, 0, z, ex, belfry - 4, z + 2, tower).fill(x, 0, ez, x + 2, belfry - 4, ez, tower)
            for i in range(3):
                k.set(ex, belfry - 3, z + i, 'stone_brick_stairs[facing=%s]' % ('east' if x == t0 else 'west')).set(x + i, belfry - 3, ez, 'stone_brick_stairs[facing=%s]' % ('south' if z == u0 else 'north'))
    k.fill(t0, belfry, u0, t1, belfry, u1, 'stone_bricks')
    for y in (belfry, top):
        k.ring(t0 - 1, y, u0 - 1, t1 + 1, y, u1 + 1, 'stone_brick_slab[type=top]')
    for y in range(belfry + 1, top):
        k.air(t0 + 1, y, u0 + 3, t1 - 1, y, u1 - 3).air(t0 + 3, y, u0 + 1, t1 - 3, y, u1 - 1)
    for i in range(-6, 7):
        crown = top - 1 - (abs(i) > 3) - (abs(i) > 4) - (abs(i) > 5)
        for x in (t0, t1):
            k.air(x, belfry + 1, cz + i, x, crown, cz + i).set(x, belfry + 1, cz + i, 'stone_brick_wall')
        for z in (u0, u1):
            k.air(cx + i, belfry + 1, z, cx + i, crown, z).set(cx + i, belfry + 1, z, 'stone_brick_wall')
    # Slits up the shaft on the two sides that show, and a clock that has only the one hour on it.
    for y in (15, 20):
        for z in (cz - 6, cz + 6):
            k.fill(t1, y, z, t1, y + 2, z, 'glass_pane').fill(t1 - 1, y, z, t1 - 1, y + 2, z, 'air')
    for dy in range(-4, 5):
        for dz in range(-4, 5):
            d = math.hypot(dy, dz)
            if d <= 4.3:
                k.set(t1 + 1, 19 + dy, cz + dz, 'gold_block' if d > 3.4 else 'smooth_quartz')
    k.fill(t1 + 1, 19, cz, t1 + 1, 22, cz, 'black_concrete').set(t1 + 1, 19, cz - 1, 'black_concrete').set(t1 + 1, 19, cz - 2, 'black_concrete')
    # The great arch looks out on the square.
    for i in range(-4, 5):
        k.air(t1 - 1, 1, cz + i, t1 + 1, 11 - (abs(i) > 2) - (abs(i) > 3), cz + i)
    k.fill(t1 + 1, 1, cz - 5, t1 + 1, 12, cz - 5, 'chiseled_stone_bricks').fill(t1 + 1, 1, cz + 5, t1 + 1, 12, cz + 5, 'chiseled_stone_bricks').fill(t1 + 1, 13, cz - 5, t1 + 1, 13, cz + 5, 'stone_brick_stairs[facing=west]').set(t1 + 1, 12, cz, 'gold_block')
    k.disc(cx, belfry, cz, 3, 'air').disc(cx, belfry, cz, 4, 'gold_block', inner=4)
    for i in range(24):
        a = math.tau * i / 24
        k.set(cx + math.cos(a) * 4, belfry + 1, cz + math.sin(a) * 4, 'spruce_fence')
    k.fill(t0, top, u0, t1, top, u1, PLANK)
    for d in (-1, 1):
        k.fill(cx - 8, top - 1, cz + d, cx + 8, top - 1, cz + d, 'spruce_log[axis=x]')
    k.fill(cx, top - 1, cz - 8, cx, top - 1, cz + 8, 'spruce_log[axis=z]')
    big_bell(k, cx, belfry + 4, cz)
    k.fill(cx, 14, cz, cx, belfry + 2, cz, 'iron_chain[axis=y]').fill(cx, 12, cz, cx, 13, cz, 'red_wool')
    high = 17
    for j in range(high):
        q, after = round(11 * (1 - j / high)), round(11 * (1 - (j + 1) / high))
        k.ring(cx - q, top + 1 + j, cz - q, cx + q, top + 1 + j, cz + q, SLATE)
        for r in range(after + 1, q):
            k.ring(cx - r, top + 1 + j, cz - r, cx + r, top + 1 + j, cz + r, SLATE)
        for i in range(-q, q + 1):
            if after < q:
                for x, z, way in ((cx + i, cz - q, 'south'), (cx + i, cz + q, 'north'), (cx - q, cz + i, 'east'), (cx + q, cz + i, 'west')):
                    k.set(x, top + 1 + j, z, SLATES + '[facing=%s]' % way)
    k.fill(cx, top + high, cz, cx, top + high + 1, cz, 'gold_block').set(cx, top + high + 2, cz, 'lightning_rod')
    # Up the inside of the tower to the bell, three flights with a landing at each turn.
    k.fill(4, 1, 41, 7, 8, 42, tower).fill(4, 8, 41, 5, 8, 44, 'stone_bricks')
    k.flight(15, 1, 42, 'west', 8, 2, 'stone_brick_stairs', under=tower, head=6)
    k.flight(5, 9, 45, 'south', 9, 2, 'spruce_stairs', head=6)
    k.fill(4, 17, 54, 7, 17, 55, PLANK)
    k.flight(8, 18, 54, 'east', 10, 2, 'spruce_stairs', head=6)
    k.fill(6, 9, 43, 7, 9, 43, 'spruce_fence').fill(6, 9, 44, 6, 9, 44, 'spruce_fence').fill(7, 18, 53, 7, 18, 53, 'spruce_fence').fill(6, 18, 53, 6, 18, 53, 'spruce_fence').fill(11, belfry + 1, 53, 17, belfry + 1, 53, 'spruce_fence').fill(10, belfry + 1, 53, 10, belfry + 1, 55, 'spruce_fence')
    for z in (45, 51):
        k.set(17, 13, z, 'lantern[hanging=true]').set(17, 14, z, 'spruce_stairs[facing=east,half=top]').set(18, 14, z, 'spruce_planks')
    k.fill(13, 1, 54, 17, 1, 55, 'spruce_slab[type=top]').set(14, 2, 55, 'candle[candles=4,lit=true]').set(16, 2, 54, 'bell[attachment=floor,facing=north]').set(9, 1, 55, 'barrel[facing=up]').set(8, 1, 55, 'barrel[facing=up]').set(8, 2, 55, 'potted_red_tulip')
    k.set(17, belfry + 1, 42, 'spruce_stairs[facing=east]').set(16, belfry + 1, 41, 'barrel[facing=up]').set(16, belfry + 2, 41, 'lantern')
    # The square itself, flat and clear from front to front.
    for x in range(21, 76):
        for z in range(21, 76):
            d = math.hypot(x - m, z - m)
            a = math.atan2(z - m, x - m) / math.tau * 8
            ring = min(abs(d - 10), abs(d - 18), abs(d - 26)) < 0.6
            spoke = abs(a - round(a)) * math.tau / 8 * d < 0.7 and 10 < d < 26
            k.set(x, 0, z, 'gold_block' if abs(d - 3) < 0.5 else 'cc:eave_tile' if ring or spoke else 'cc:lanestone' if d < 26 else LANE)
    # Houses that were laid on the roof, since the ground was full.
    for x, z, out, high in ((38, 9, 'south', 2), (80, 21, 'west', 1), (16, 90, 'east', 1)):
        for i in range(high):
            q = house(k, x, z, out, 25 + i * 11)
            for a, b0 in ((0, 0), (8, 0), (0, 6), (8, 6)):
                fx, fz = q.at(a, b0)
                y = 24 + i * 11
                while y > 20 and k.empty(fx, y, fz):
                    k.set(fx, y, fz, LOG)
                    y -= 1
    # One corner of it is cut off clean, rooms and all, as this copy cuts everything sooner or later.
    for at in [at for at in k.b.grid if at[0] + at[2] > 146]:
        del k.b.grid[at]
    for (x, y, z), role in sorted(k.b.grid.items()):
        block = k.b.palette[role]
        if '_bed[' in block:
            dx, dz = DIRS[block.split('facing=')[1].split(',')[0]]
            n = 1 if 'part=foot' in block else -1
            if k.b.grid.get((x + dx * n, y, z + dz * n)) is None:
                k.set(x, y, z, 'air')
    k.path([(76, 76), (86, 86)], 7, LANE)
    k.path([(86, 86), (92, 95)], 4, LANE)
    for x, z in ((80, 88), (90, 78)):
        k.disc(x, 0, z, 1.6, LAWN).lamp(x, 1, z, 4)
    for x, z in ((23, 23), (73, 23), (23, 73)):
        k.lamp(x, 1, z, 5).set(x + 1, 1, z, 'spruce_fence').set(x - 1, 1, z, 'spruce_fence').set(x, 1, z + 1, 'spruce_fence').set(x, 1, z - 1, 'spruce_fence')
    k.loot(17, belfry + 1, 48, 'west').loot(48, 1, 85, 'north')
    k.note(18, 1, 43, 'Ringing Order', 'First peal: Ennis.\nSecond peal: Ennis.\nThird peal: whoever is left.', 'Do not turn round when it rings. If you turn round it was for you.', facing='east')
    k.note(26, 8, 19, 'Vacancies', 'Rooms to let. All of them face the square.\n\nSame bed, same stove, same table. Same neighbour.', 'Tenants are asked not to answer the bell unless it is for them.\n\nIt is for them.', facing='south')
    k.lair((48, 1, 48), (11, 1, 48))
    k.done()


def draw(c):
    register_office(c)
    village_green(c)
    last_good_copy(c)
    bell_square(c)
