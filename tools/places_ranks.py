"""The places of The Terracotta Army (E11), where one small clay archer off the end of a shelf was copied until he filled the pits. The far end is
where the other one of the pair kneels, with his back to all of them. copy_e11.py calls draw(c).

Yellow earth in its layers, earth beaten hard, spruce for whatever was put up in a hurry and the four colours he is painted in: red, green, purple
and black. The archers in here are the same blocks as in the pits, so their heads turn too."""

import math

from craft import DIRS
from places_kilnworld import Potter, capsule, finish, melt, tent
from places_local import Local

LOESS, OLD, MARL, RAMMED, SLIP, PAVING = ('cc:ranks_' + n for n in ('loess', 'old_soil', 'marl', 'rammed', 'slip', 'paving'))
LOG, POST, PLANK = 'spruce_log', 'stripped_spruce_log[axis=y]', 'spruce_planks'
DECK = {PLANK: 6, 'stripped_spruce_wood': 1, 'oak_planks': 1}
MUD = {'mud_bricks': 6, 'packed_mud': 2, RAMMED: 1}
MAT = {'bamboo_mosaic_slab': 5, 'bamboo_slab': 3, 'oak_slab': 1}
TREAD = {RAMMED: 6, PAVING: 2, 'packed_mud': 2}
FELT = {'green_wool': 7, 'green_concrete_powder': 1}
RED, GREEN, PURPLE, BLACK = 'red_terracotta', 'green_terracotta', 'purple_terracotta', 'black_terracotta'

# What of each layer an archer fills: his front row, his middle and his back, each from his right to his left. Archers.java has the same table.
FILLS = ('#########', '.########', '##.###.#.', '######...', '...###...', '....#....')
WEST, NORTH, EAST, SOUTH = range(4)


# what all of them are made of

def cell(dx, layer, dz, quarter):
    """The block of an archer in one column of his three by three, or None where there is none of him."""
    x, z = dx, dz
    for _ in range(quarter):
        x, z = z, -x
    if FILLS[layer][(x + 1) * 3 + z + 1] != '#':
        return None
    if dx == dz == 0 and layer == 5:
        return 'cc:ranks_archer_head[turn=%d]' % (quarter * 4)
    part = {1: 'legs', 3: 'body'}.get(layer, 'solid') if dx == dz == 0 else 'solid'
    return 'cc:ranks_archer[layer=%d,part=%s,quarter=%d]' % (layer, part, quarter)


def archer(k, x, y, z, quarter=SOUTH, felt=True, turn=None):
    """One of them on his square of felt. y is the first free block over the ground he kneels on. turn from 0 to 15 is where he looks to begin with."""
    for layer in range(6):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                block = cell(dx, layer, dz, quarter)
                if block:
                    k.set(x + dx, y + layer, z + dz, block if turn is None or 'head' not in block else 'cc:ranks_archer_head[turn=%d]' % turn)
    if felt:
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if max(abs(dx), abs(dz)) == 2 and k.empty(x + dx, y, z + dz) and not k.empty(x + dx, y - 1, z + dz):
                    k.set(x + dx, y, z + dz, 'green_carpet')
    return k


def layer_of(x, y, z, top):
    """The earth at a place that lies under a surface at top: it was blown there in one yellow heap with two old brown floors in it and stiff clay at the bottom."""
    deep = top - y + 1.3 * math.sin(x * 0.11 + z * 0.07) + math.sin(z * 0.17 - x * 0.05)
    return OLD if 5 <= deep < 7.4 or 13 <= deep < 14.6 else MARL if deep > 18.6 else LOESS


def earth(k, x0, z0, x1, z1, top, keep=None):
    """Solid ground up to top in every column of a box, in its layers. keep(x, z) false leaves a column to the world."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if keep is None or keep(x, z):
                for y in range(top + 1):
                    k.set(x, y, z, layer_of(x, y, z, top))
    return k


def lean_roof(k, high, low, cells, y_high, y_low, mat):
    """A mat roof that falls from y_high over high to y_low over low, in half steps. cells(a) gives the columns that lie a blocks along the fall."""
    n = abs(low - high)
    for i in range(n + 1):
        half = round((y_high + (y_low - y_high) * i / n) * 2)
        for x, z in cells(i):
            what = mat(x, z)
            if what:
                k.set(x, half // 2, z, what.replace('?', 'top' if half % 2 else 'bottom'))
    return k


def plain(k):
    """Makes the earth nobody will ever see one kind, so that the file stays small."""
    grid = k.b.grid
    role = k.r(LOESS)
    same = {k.r(b) for b in (LOESS, OLD, MARL, RAMMED)}
    shut = [p for p, r in grid.items() if r in same and all(p[1] + b < 0 or grid.get((p[0] + a, p[1] + b, p[2] + c), 'air') in same for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))]
    for p in shut:
        grid[p] = role
    return k


def footed(k, top):
    """Earth up to top under whatever stands on the rim of a pit past the ground that was drawn. Without it the game would dig the land away from under it."""
    low = {}
    for (x, y, z), role in k.b.grid.items():
        if role != 'air':
            low[x, z] = min(y, low.get((x, z), 999))
    for (x, z), y in low.items():
        if y > 1:
            for j in range(min(y - 1, top) + 1):
                k.set(x, j, z, layer_of(x, j, z, top))
    return k


def lamp_post(k, x, y, z, h=3, light='lantern'):
    return k.set(x, y, z, 'mud_brick_wall').fill(x, y + 1, z, x, y + h - 1, z, 'spruce_fence').set(x, y + h, z, light)


def paint_tub(k, x, y, z, colour):
    """An open tub of paint: a barrel with the colour level with its rim."""
    return k.set(x, y, z, 'composter').set(x, y + 1, z, colour + '_carpet')


def persimmon(k, x, y, z, h=7, r=3):
    """The tree of this country: grey green leaves and orange fruit on it that nobody picked."""
    k.tree(x, y, z, h, log='dark_oak_log', leaves='acacia_leaves', r=r)
    for (a, b, c), role in sorted(k.b.grid.items()):
        if role != 'air' and abs(a - x) <= r + 4 and abs(c - z) <= r + 4 and k.get(a, b, c) == 'acacia_leaves' and k.empty(a, b - 1, c) and k.rng.random() < 0.14:
            k.set(a, b, c, 'orange_wool')
    return k


# the far end

def picture(k, x0, y0, z):
    """What they painted for him, 33 across and 22 high: the sky, the sun, two hills, a red door in one of them and a bow. It is meant to be seen from the south."""
    def ridge(i):
        return 5.2 + 2.2 * math.sin(i * 0.23 + 0.4) + 1.1 * math.sin(i * 0.51 + 2)

    def near(i):
        return 4.6 + 3.4 * math.sin(i * 0.145 + 0.55)

    for i in range(33):
        for j in range(22):
            sun = math.hypot(i - 7, j - 16)
            cloud = min(((i - a) / w) ** 2 + ((j - b) / h) ** 2 for a, b, w, h in ((13, 18, 4.4, 1.5), (16, 19, 3.2, 1.6), (4, 11, 3.6, 1.3), (20, 12.5, 3.8, 1.2)))
            what = 'light_blue_concrete' if j > 15 + math.sin(i * 0.4) else 'light_blue_wool' if j > 10 + math.sin(i * 0.33 + 1) else 'white_terracotta'
            if sun < 3.3:
                what = 'yellow_concrete' if sun < 2.5 else 'yellow_wool'
            elif sun < 5 and (i + j) % 3 == 0:
                what = 'yellow_wool'
            if cloud < 1:
                what = 'white_concrete' if j % 2 else 'white_wool'
            if j < ridge(i) + 2.4:
                what = 'light_blue_terracotta' if j < ridge(i) + 1.4 else 'cyan_wool'
            if j < near(i):
                what = 'lime_concrete' if j > near(i) - 1.2 else 'green_concrete' if (i * 3 + j * 5) % 11 else 'lime_terracotta'
            k.set(x0 + i, y0 + j, z, what)
    # The way up to the door, then the bow. It is as high as he is and stands where his hands would find it.
    for i, j in ((8, 0), (9, 0), (9, 1), (10, 1), (11, 2), (11, 3), (10, 3), (9, 4), (9, 5), (10, 5), (11, 6), (11, 7)):
        k.set(x0 + i, y0 + j, z, 'yellow_terracotta')
    for n in range(-90, 91):
        t = n / 90
        i = 24.5 + 5.6 * (1 - t * t) ** 0.62 - 1.6 * math.exp(-((abs(t) - 1) / 0.16) ** 2) - 0.6 * math.exp(-(t / 0.1) ** 2)
        for w in (0, 1) if abs(t) < 0.9 else (0,):
            k.set(x0 + i + w, y0 + 10.5 + t * 9.6, z, 'red_wool' if abs(t) < 0.14 else 'black_terracotta' if abs(t) > 0.92 else 'brown_concrete')
    k.fill(x0 + 24, y0 + 1, z, x0 + 24, y0 + 20, z, 'white_concrete')
    return k


def paint_hut(k, x0, z0, y):
    """Where the colours were mixed. x0, z0 is its north west corner. They tried every colour out on the outside first."""
    x1, z1 = x0 + 8, z0 + 11
    k.fill(x0, y - 1, z0, x1, y - 1, z1, DECK)
    for x, z, a, b, out in ((x0, z0, x1, z0, 'north'), (x0, z1, x1, z1, 'south'), (x0, z0, x0, z1, 'west'), (x1, z0, x1, z1, 'east')):
        k.wall(x, z, a, b, y, 5, out, 'white_terracotta', pier=LOG + '[axis=y]', every=4, plinth='mud_bricks', foot='mud_brick_slab')
    k.air(x0 + 1, y, z0 + 1, x1 - 1, y + 4, z1 - 1)
    tries = ('red', 'orange', 'yellow', 'lime', 'green', 'cyan', 'light_blue', 'blue', 'purple', 'magenta', 'pink', 'brown', 'black', 'gray')
    n = 0
    for z in range(z0 + 1, z1):
        for j in range(1, 5):
            if k.get(x0, y + j, z) == 'white_terracotta' and k.empty(x0 - 1, y + j, z) and (z * 3 + j * 5) % 7 != 0:
                k.set(x0, y + j, z, tries[n * 5 % len(tries)] + '_concrete')
                n += 1
    for x in range(x0 + 1, x1):
        for j in range(1, 5):
            if k.get(x, y + j, z1) == 'white_terracotta' and k.empty(x, y + j, z1 + 1) and (x * 5 + j * 3) % 4 == 0:
                k.set(x, y + j, z1, tries[(n * 3 + 1) % len(tries)] + '_concrete')
                n += 1
    k.gable(x0, z0, x1, z1, y + 5, 'mud_brick_stairs', 'white_terracotta', axis='z', over=1, trim='spruce_stairs')
    k.beams(x0 + 1, z0 + 1, x1 - 1, z1 - 1, y + 5, 'stripped_spruce_log', every=3, axis='x')
    k.air(x1 + 1, y, z0 + 5, x1 + 1, y + 2, z0 + 6).door(x1, y, z0 + 5, 'east', 'spruce_door', double=True, opened=True)
    k.window(x1, y + 1, z0 + 2, 'east', 1, 2, sill='spruce_stairs').window(x1, y + 1, z1 - 2, 'east', 1, 2, sill='spruce_stairs').window(x0 + 4, y + 2, z0, 'north', 2, 2, sill='spruce_stairs')
    # Inside: tubs along the back, a bench to mix at, brushes drying and a bed that nobody got round to moving out.
    for i, colour in enumerate(('light_blue', 'white', 'lime', 'green', 'yellow')):
        paint_tub(k, x0 + 1, y, z0 + 2 + i * 2, colour)
        k.set(x0 + 1, y, z0 + 3 + i * 2, 'barrel[facing=up]') if i < 4 else None
    k.table(x0 + 4, y, z0 + 2, 2, 3, 'spruce').set(x0 + 4, y + 1, z0 + 2, 'flower_pot').set(x0 + 5, y + 1, z0 + 3, 'decorated_pot').set(x0 + 4, y + 1, z0 + 4, 'brown_carpet')
    k.set(x0 + 6, y, z0 + 1, 'loom[facing=south]').set(x0 + 7, y, z0 + 1, 'cauldron')
    k.bed(x0 + 5, y, z1 - 1, 'west', 'light_gray')
    for z in (z0 + 4, z0 + 7):
        k.set(x0 + 4, y + 4, z, 'lantern[hanging=true]')
    k.loot(x0 + 3, y, z1 - 1, 'north', 'ranks_far_end', 'barrel')
    k.note(x0 + 6, y, z1 - 3, 'Paint List', 'SKY 40 pots. HILL 26 pots. BOW 6 pots. DOOR, see me.', 'The hill is from memory. We asked round and nobody could say whose.',
           'He has the hands for a bow, so somebody meant him to have one. We could not find it. We looked in every pit we roofed.', facing='west')
    return k


def far_rim(k, side, cx, L):
    """What the crew left standing round the top."""
    y = L + 1
    for s in (-1, 1):
        for z in range(6, 71):
            if not 31 <= z <= 36:
                k.soft(side(31, s), y, z, 'spruce_fence')
        for z in (8, 22, 48, 62):
            k.set(side(31, s), y, z, 'mud_brick_wall').set(side(31, s), y + 1, z, 'lantern')
    paint_hut(k, 3, 9, y)
    k.path([(14, 15), (14, 33)], 2, TREAD, L).path([(8, 34), (14, 34)], 2, TREAD, L).path([(8, 36), (8, 72)], 2.4, TREAD, L).path([(84, 34), (84, 72)], 2.4, TREAD, L)
    # The paths ran over the last tread of both stairs.
    for s, kind in ((-1, 'spruce_stairs[facing=west]'), (1, 'mud_brick_stairs[facing=east]')):
        k.fill(side(37, s), L, 72, side(37, s), L, 74, kind)

    # The winch that let the picture down, with the chain still on it.
    wx, wz = 84, 8
    for x in (wx - 5, wx + 5):
        k.fill(x, y, wz, x, y + 3, wz, POST).fill(x, y, wz - 1, x, y + 1, wz - 1, 'spruce_stairs[facing=south]').set(x, y, wz + 1, 'spruce_stairs[facing=north]')
        k.set(x, y + 4, wz, 'spruce_slab[type=bottom]')
        k.wheel(x + (1 if x > wx else -1), y + 3, wz, 3, 'x', 'spruce_planks', 'spruce_fence', 'iron_block')
    for x in range(wx - 4, wx + 5):
        for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            k.set(x, y + 3 + a, wz + b, 'stripped_spruce_log[axis=x]' if (a, b) == (0, 0) or abs(x - wx) > 2 else 'iron_chain[axis=x]')
    k.fill(wx, L, wz - 2, wx, L, wz + 2, PLANK)

    # Rolls of matting, and the trough the plaster was trodden in.
    for x, z, n in ((3, 44, 3), (5, 44, 2), (3, 49, 2)):
        for j in range(n):
            k.fill(x, y + j, z, x, y + j, z + 3, 'hay_block[axis=z]')
    k.fill(3, L, 56, 7, L, 61, PLANK).ring(3, y, 56, 7, y, 61, 'spruce_trapdoor[facing=north,half=bottom,open=false]')
    k.ring(3, y, 56, 7, y, 61, 'stripped_spruce_log[axis=x]').fill(4, L, 57, 6, L, 60, 'mud').fill(4, y, 57, 6, y, 58, SLIP)
    k.set(5, y, 60, 'mud_brick_slab[type=bottom]')

    # The bench under the tree, turned to him. Two people sat here of an evening.
    persimmon(k, 86, y, 50, 7, 3)
    k.fill(83, L, 46, 88, L, 54, {'grass_block': 5, LOESS: 1})
    k.bench(83, y, 48, 'west', 3).set(83, y, 47, 'spruce_slab[type=top]').set(83, y + 1, 47, 'flower_pot').set(83, y, 51, 'barrel[facing=up]')
    k.scatter(78, 38, 91, 70, y, ['short_dry_grass'], 0.1, (LOESS.split(':')[1], 'grass_block')).scatter(1, 22, 13, 70, y, ['short_dry_grass'], 0.1, (LOESS.split(':')[1],))
    return k


def far_end(c):
    W, H, D, cx, zb, L = 93, 47, 81, 46, 42, 24
    k = Potter(c.build('ranks_far_end', (W, H, D), 'the end of the pit. The other bookend kneels here with his back to everybody and holds them all up. The crew that roofed the pits got as far as his head. '
                       'He had been looking at a wall since before they came, so they painted him a picture and hung it in front of him. There is a bow in it. The ladder is still against the frame, below the '
                       'red door on the hill, and the door opens'), grain=(3.1, 1.3))
    k.zone('bookend', cx - 6, 1, zb - 26, cx + 5, 24, zb - 15)
    k.lair((cx, 1, zb), (cx, 1, D - 9))
    side = lambda a, s: cx + s * a  # noqa: E731

    # the ground: the rim, two ledges along each side and the floor
    ragged = lambda x, z: abs(x - cx) <= max(41 + 3 * math.sin(z * 0.19) + 1.7 * math.sin(z * 0.43 + (x > cx)), 45 if z < 23 else 0)  # noqa: E731
    earth(k, 0, 0, W - 1, D - 1, L, ragged)
    for s in (-1, 1):
        for a in range(32):
            low = 0 if a < 14 else 8 if a < 22 else 16 if a < 31 else L
            if low < L:
                k.air(side(a, s), low + 1, 6, side(a, s), H - 1, 74)
        # What each step is faced with, and the beam along its lip.
        for a, foot, top in ((14, 1, 8), (22, 9, 16), (31, 17, L)):
            for z in range(6, 72):
                for y in range(foot, top):
                    n = math.sin(z * 0.21 + a) + math.sin(z * 0.083 + y * 0.6 + s)
                    if a < 31 or n > 0.7:
                        k.set(side(a, s), y, z, RAMMED if n < 1.45 or a == 31 else MUD)
                k.set(side(a, s), top, z, 'stripped_spruce_log[axis=z]')
            for z in range(6, 72, 8):
                k.fill(side(a - 1, s), foot, z, side(a - 1, s), top - 1, z, LOG + '[axis=y]')
                k.set(side(a - 1, s), top, z, 'spruce_slab[type=top]')
                if a < 31 and z % 16 == 14:
                    k.set(side(a - 1, s), top + 1, z, 'lantern')
            for z in range(6, 70):
                if z % 8 != 6 and (z + a) % 5 < 4:
                    k.soft(side(a - 1, s), top - 2, z, 'spruce_trapdoor[facing=%s,half=top,open=true]' % ('east' if s < 0 else 'west'))
        for a0, a1, y in ((15, 21, 8), (23, 30, 16)):
            for a in range(a0, a1 + 1):
                for z in range(6, 72):
                    k.set(side(a, s), y, z, TREAD)
    # The floor, and the square of felt he kneels on.
    for x in range(cx - 13, cx + 14):
        for z in range(6, 75):
            a = abs(x - cx)
            k.set(x, 0, z, FELT if a <= 10 and 11 <= z <= 31 else 'mud_bricks' if a == 9 or a == 4 and z > 32 else PAVING if (x + z) % 7 else RAMMED)

    # the ranks
    for s in (-1, 1):
        for i in range(6):
            archer(k, side(11, s), 1, zb - 16 + 8 * i)
        for z in range(14, 70, 8):
            archer(k, side(18, s), 9, z)
        for z in range(10, 70, 8):
            if (s, z) != (1, 42):
                archer(k, side(26, s), 17, z)

    # the north wall. Some of them are still in it.
    for x in (31, 43, 52, 60):
        k.air(x - 1, 5, 5, x + 1, 7, 5)
        for a in (-2, 2):
            k.set(x + a, 1, 6, OLD).set(x + a, 2, 6, LOESS)
        archer(k, x, 1, 5, SOUTH, felt=False)
    for x in range(cx - 13, cx + 14):
        k.soft(x, 1, 6, {'air': 5, OLD: 2, LOESS: 1})

    # the picture on its wall, the frame round it and what it hangs from
    px, py = cx - 16, 13
    picture(k, px, py, 6)
    for x in range(px - 1, px + 34):
        for y in (py - 1, py + 22):
            k.set(x, y, 6, 'stripped_dark_oak_log[axis=x]').set(x, y, 7, 'stripped_dark_oak_log[axis=x]')
    for y in range(py, py + 22):
        for x in (px - 1, px + 33):
            k.set(x, y, 6, 'stripped_dark_oak_log[axis=y]').set(x, y, 7, 'stripped_dark_oak_log[axis=y]')
    for x in (px - 1, px + 33):
        for y in (py - 1, py + 22):
            k.fill(x, y, 6, x, y, 7, 'raw_gold_block')
    for x in range(px - 1, px + 34):
        for y in range(L + 1, py + 23):
            k.set(x, y, 5, PLANK if (x - px + 1) % 8 and y not in (L + 1, py + 22) else LOG + '[axis=y]')
    top = 42
    for x in (px - 4, px + 36):
        k.fill(x, L, 3, x + (x > cx), top, 4, LOG + '[axis=y]')
        for i in range(16):
            k.set(x, L + 1 + i, 2 - (15 - i) // 6, 'stripped_spruce_log[axis=y]')
    k.fill(px - 6, top, 4, px + 39, top, 4, 'stripped_spruce_log[axis=x]').fill(px - 6, top - 1, 4, px + 39, top - 1, 4, 'stripped_spruce_log[axis=x]')
    for x in (px + 2, px + 11, px + 21, px + 30):
        k.fill(x, top - 1, 5, x, top - 1, 6, 'stripped_spruce_log[axis=z]').fill(x, py + 23, 6, x, top - 2, 6, 'iron_chain[axis=y]')
        k.set(x, top, 5, 'spruce_slab[type=bottom]')

    # The cradle they stood in to paint the grip.
    k.fill(px + 27, 20, 7, px + 32, 20, 8, 'spruce_slab[type=top]')
    for x in (px + 27, px + 32):
        k.fill(x, 21, 8, x, top - 2, 8, 'iron_chain[axis=y]').fill(x, top - 1, 5, x, top - 1, 8, 'stripped_spruce_log[axis=z]')
    paint_tub(k, px + 29, 21, 7, 'red')
    k.set(px + 31, 21, 7, 'brown_carpet')

    # The ladder up to the red door, and whoever painted it lives behind it.
    lx = px + 7
    k.fill(lx, 1, 7, lx, py - 2, 7, LOG + '[axis=y]')
    for y in range(1, py):
        k.set(lx, y, 8, 'ladder[facing=south]')
    k.fill(lx, py - 1, 7, lx, py - 1, 7, 'stripped_dark_oak_log[axis=x]')
    k.fill(px + 2, py - 1, 1, px + 12, py - 1, 5, DECK).fill(px + 2, py + 4, 1, px + 12, py + 4, 5, 'stripped_spruce_log[axis=z]')
    k.air(px + 3, py, 2, px + 11, py + 3, 5)
    for x in range(px + 2, px + 13):
        for y in range(py, py + 4):
            k.set(x, y, 1, SLIP)
            if x in (px + 2, px + 12):
                k.fill(x, y, 1, x, y, 5, SLIP)
    k.door(lx, py, 6, 'south', 'mangrove_door')
    k.bed(px + 10, py, 3, 'north', 'red').set(px + 11, py, 2, 'spruce_planks').set(px + 11, py + 1, 2, 'candle[candles=2,lit=true]')
    k.set(px + 3, py, 2, 'crafting_table').set(px + 4, py, 2, 'spruce_slab[type=top]').set(px + 4, py + 1, 2, 'flower_pot')
    paint_tub(k, px + 3, py, 4, 'red')
    k.set(lx, py + 3, 3, 'lantern[hanging=true]')
    k.loot(px + 5, py, 2, 'south', 'ranks_far_end')
    k.note(px + 9, py, 2, 'Behind The Picture', 'There was one pot of red left when the bow was done. I painted a door on the hill. Nobody had asked for one.',
           'It was dry in an hour. I tried the handle to see if it was dry.', 'He has the bow. I have the door. I think that is fair.', facing='south')

    # the south wall: the gate, and two ways down along it
    for x in range(cx - 13, cx + 14):
        for y in range(1, L):
            n = math.sin(x * 0.31) + math.sin(y * 0.7 + x * 0.12)
            if n > 0.9:
                k.set(x, y, 75, RAMMED)
    k.air(cx - 5, 1, 75, cx + 5, 10, D - 1)
    for z in range(75, D):
        k.fill(cx - 5, 0, z, cx + 5, 0, z, PAVING)
        for s in (-1, 1):
            k.fill(side(6, s), 1, z, side(6, s), 11, z, LOG + '[axis=y]' if (z - 75) % 3 == 0 else RAMMED)
        k.fill(cx - 5, 11, z, cx + 5, 11, z, 'stripped_spruce_log[axis=x]' if (z - 75) % 3 == 0 else DECK)
    for s in (-1, 1):
        k.fill(side(6, s), 1, 74, side(6, s), 12, 74, 'stripped_spruce_log[axis=y]')
        k.set(side(4, s), 10, 75, 'lantern[hanging=true]')
        way = 'west' if s < 0 else 'east'
        kind = 'spruce_stairs' if s < 0 else 'mud_brick_stairs'
        z = 74 if s < 0 else 72
        solid = LOESS if s < 0 else RAMMED
        k.air(side(10, s), 1, 72, side(37, s), H - 1, 74)
        for a, y in ((10, 1), (20, 9), (30, 17)):
            k.flight(side(a, s), y, z, way, 8, 3, kind, head=5)
            for i in range(8):
                k.fill(side(a + i, s), 0, 72, side(a + i, s), y + i - 1, 74, solid)
        for a, y in ((18, 8), (28, 16)):
            k.fill(side(a, s), 0, 72, side(a + 1, s), y - 1, 74, solid).fill(side(a, s), y, 72, side(a + 1, s), y, 74, PLANK if s < 0 else PAVING)
        for a in range(10, 38):
            y = a - 9 if a < 18 else 8 if a < 20 else a - 11 if a < 28 else 16 if a < 30 else a - 13
            k.set(side(a, s), min(y + 1, L), 75, 'stripped_spruce_log[axis=x]' if s < 0 else 'mud_bricks')
        lamp_post(k, side(39, s), L + 1, 75)
        lamp_post(k, side(39, s), L + 1, 71)

    # the bridge behind his neck, where the roof stopped
    for x in range(cx - 35, cx + 36):
        a = abs(x - cx)
        k.fill(x, L + 1, 32, x, L + 1, 35, DECK if a < 35 else 'air')
        if a < 34:
            k.set(x, L + 2, 32, 'spruce_fence').set(x, L + 2, 35, 'spruce_fence')
        if a < 31:
            k.set(x, L, 33, 'stripped_spruce_log[axis=x]').set(x, L, 34, 'stripped_spruce_log[axis=x]')
        if a == 35:
            k.fill(x, L + 1, 33, x, L + 1, 34, 'spruce_stairs[facing=%s]' % ('east' if x < cx else 'west'))
    for s in (-1, 1):
        for a, foot in ((15, 9), (23, 17)):
            for z in (32, 35):
                k.fill(side(a, s), foot, z, side(a, s), L, z, LOG + '[axis=y]')
            k.fill(side(a, s), L - 1, 33, side(a, s), L - 1, 34, 'spruce_slab[type=top]')
            for i in range(5):
                k.soft(side(a - 1 - i, s), L - 5 + i, 33 + i % 2, 'spruce_stairs[facing=%s,half=top]' % ('west' if s < 0 else 'east'))
    for x in (cx - 10, cx + 10):
        k.set(x, L + 3, 32, 'lantern').set(x, L + 3, 35, 'lantern')
    k.note(cx + 2, L + 2, 33, 'At His Ear', 'We have roofed every pit in this country. This is as far as we got with his. The next beam goes where his head is.',
           'Somebody asks him to move every morning. It was funny for a week. It is just manners now.', 'If you stand here you can see what he sees. Before the picture it was a wall.', facing='south')

    # the roof on its posts, over the ranks on both sides
    for s in (-1, 1):
        for z in range(40, 69, 8):
            k.fill(side(23, s), 17, z, side(23, s), L + 4, z, LOG + '[axis=y]').fill(side(34, s), L + 1, z, side(34, s), L + 2, z, LOG + '[axis=y]')
            for a in range(24, 34):
                k.set(side(a, s), L + 4 - (a - 21) // 4, z, 'stripped_spruce_log[axis=x]')
            k.set(side(22, s), L + 3, z, 'spruce_stairs[facing=%s,half=top]' % ('west' if s < 0 else 'east'))

        def mat(x, z, s=s):
            strip, along = (abs(x - cx) - 21) // 5, (z - 38 + 3 * ((abs(x - cx) - 21) // 5)) // 6
            n = math.sin(strip * 2.7 + along * 1.9 + s * 4) + math.sin(along * 3.1 + s)
            if s > 0 and z > 53 + 2.5 * math.sin(x * 0.8) + (abs(x - cx) - 28) * 0.4:
                return SLIP
            return None if n > 1.25 else ('bamboo_mosaic_slab' if n > -0.9 else 'bamboo_slab') + '[type=?]'
        lean_roof(k, 21, 36, lambda i, s=s: [(side(21 + i, s), z) for z in range(38, 69)], L + 6, L + 3, mat)
    for z in range(40, 69, 8):
        k.fill(side(23, -1), L + 5, z, side(23, 1), L + 5, z, 'stripped_spruce_log[axis=x]')
        for x in (cx - 8, cx + 8):
            k.set(x, L + 4, z, 'iron_chain[axis=y]').set(x, L + 3, z, 'lantern[hanging=true]')
    far_rim(k, side, cx, L)
    return finish(plain(footed(k, L)))


# the large head

CLAY = {'terracotta': 8, 'packed_mud': 2}
RAW_HAIR = {'brown_terracotta': 6, 'soul_soil': 2}
SKIN = 'white_terracotta'


def ball_at(p, c, r):
    """How far p is from an egg at c with the radii r. Right enough near its skin."""
    q = math.sqrt(sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)))
    return (q - 1) * min(r)


def giant(u, v, f):
    """The head as one lump of clay: u to his left, v up from the ground, f the way he faces. Gives how far a place is from it and what it is there."""
    p = u, v, f
    a = abs(u), v, f
    d = melt(ball_at(p, (0, 21.5, -1), (12, 14, 13)), ball_at(p, (0, 13.5, 2.5), (9.6, 9, 9.6)), 2.5)
    d = melt(d, ball_at(a, (5.4, 15.6, 6.9), (4.4, 4.2, 4)), 2)
    d = melt(d, ball_at(p, (0, 8.2, 8.4), (3.8, 3, 3.2)), 2)
    d = melt(d, capsule(a, (1.4, 22.8, 11.3), (7.8, 23.9, 8.3), 1.7, 1.3), 1.2)
    what = 'skin'
    # The eyes lie deep under the brows.
    d = max(d, -ball_at(a, (4.7, 20.1, 12.4), (3.5, 1.9, 2.6)))
    eye = ball_at(a, (4.7, 20, 9.7), (3.3, 1.9, 1.9))
    if eye < d:
        d, what = eye, 'pupil' if (abs(u) - 4.7) ** 2 + (v - 20) ** 2 < 2.1 else 'eye'
    nose = min(capsule(p, (0, 23, 11.4), (0, 17.2, 14.6), 1.2, 2.0), ball_at(a, (1.9, 16.6, 13), (1.6, 1.4, 1.9)))
    d = melt(d, nose, 0.8)
    for y, half, r in ((12.9, 3.4, 1.05), (10.7, 2.7, 1.15)):
        lip = capsule(a, (0, y, 12.2), (half, y + (0.1 if y > 12 else 0.5), 10.6), r, 0.6)
        if lip < d + 0.2:
            d, what = min(d, lip), 'lip'
    hair = min(capsule(a, (0.7, 14.9, 13.0), (5.4, 13.1, 10.9), 0.7, 0.5), capsule(a, (2.2, 24.4, 12), (8, 25.2, 8.6), 0.8, 0.6))
    hair = min(hair, capsule(p, (0, 9.4, 11.8), (0, 8, 11.7), 0.9, 0.8))
    if hair < d + 0.1:
        d, what = min(d, hair), 'hair'
    if abs(u) < 3 and abs(v - 11.8) < 0.55 and f > 5:
        what = 'mouth'
    ear = max(ball_at(a, (12.2, 19.4, -0.6), (1.9, 4.2, 2.8)), -ball_at(a, (13.8, 19.6, 0), (1.4, 2.6, 1.6)))
    if ear < d:
        d = ear
    # His hair is one thick cap with a straight edge over the brow, and it goes down in front of the ears and to the nape.
    if v > 28.4 or f < -2.6 - max(0, 20 - v) * 0.25 and v > 9 or v > 17.5 and f < 2.6 and abs(u) > 9.4 and f > 1.2:
        cap = ball_at(p, (0, 21.8, -1.4), (13, 14.8, 13.8))
        if v > 28.4 and f > 2:
            cap = max(cap, 28.4 - v)
        if cap < d + 0.6:
            d, what = min(d, cap), 'hair'
    return d, what


def giant_head(c):
    W, H, D, cx, cz = 61, 49, 69, 30, 33
    k = Potter(c.build('ranks_giant_head', (W, H, D), 'one that was going to be big enough for all of it. The head came first and it was as far as anybody got. It was put down looking north, at the scaffold. It turned round, a '
                       'little every night, and they painted whatever was in front of them in the morning. The pegs in the ring show where its nose was each day. They live in it, since it is dry'), grain=(2.4, 1.6))
    lean = math.radians(5)
    solid, kinds = set(), {}
    for x in range(cx - 17, cx + 18):
        for y in range(3, 42):
            for z in range(cz - 19, cz + 19):
                u, v, f = x - cx, y - 9, z - cz
                u, v = u * math.cos(lean) + v * math.sin(lean), v * math.cos(lean) - u * math.sin(lean) + 9
                d, what = giant(u, v, f)
                if d <= 0.15:
                    solid.add((x, y, z))
                    kinds[x, y, z] = what, d, math.degrees(math.atan2(u, f))
    # The neck and the scarf wound twice round it, which is what it stands on, with its knot at the throat.
    for x in range(cx - 18, cx + 19):
        for y in range(0, 12):
            for z in range(cz - 18, cz + 23):
                u, f = x - cx, z - cz
                far = math.hypot(u, f)
                turn = math.atan2(u, f)
                low = math.hypot(far - 10.8 - 0.5 * math.sin(turn * 5), (y - 2.4) * 1.05) - 3.9
                high = math.hypot(far - 8.6 - 0.4 * math.sin(turn * 4 + 2), (y - 7.2) * 1.1) - 2.9
                knot = min(ball_at((u, y, f), (-4.6, 5.4, 14.2), (3.4, 3, 2.8)), capsule((u, y, f), (-5.5, 4.5, 15), (-9.6, 0.4, 18.4), 1.9, 1.5), capsule((u, y, f), (-3.6, 3.5, 15.4), (-4.4, 0.2, 19.4), 1.6, 1.4))
                wound = min(low, high, knot)
                d = min(wound, far - 9.5)
                if d <= 0.2 and (x, y, z) not in solid:
                    solid.add((x, y, z))
                    kinds[x, y, z] = 'scarf' if wound < 0.3 and far > 6 else 'skin', d, math.degrees(turn)
    # The knot of hair on the left of his head, with its ribbon, and the plait that is laid flat up the back.
    for x in range(cx - 8, cx + 16):
        for y in range(32, H):
            for z in range(cz - 10, cz + 8):
                p = x - cx - 4.6, y, z - cz + 1.5
                band = math.hypot(math.hypot(p[0], p[2]) - 3.6, p[1] - 36.6) - 1.5
                bun = min(ball_at(p, (0, 41.2, 0), (5.6, 4.6, 5.6)), ball_at(p, (0.6, 45.8, -0.4), (3, 2.2, 3)), max(math.hypot(p[0], p[2]) - 3.6, 33 - y, y - 40))
                if min(band, bun) <= 0.1 and (x, y, z) not in solid:
                    solid.add((x, y, z))
                    kinds[x, y, z] = 'ribbon' if band < 0.4 else 'hair', min(band, bun), 180
    for y in range(9, 34):
        for w in range(-3, 4):
            back = next((z for z in range(cz - 20, cz) if (cx + w, y, z) in solid), None)
            if back is not None:
                kinds[cx + w, y, back - 1] = 'plait', 0, 180
                solid.add((cx + w, y, back - 1))

    def painted(x, y, turn):
        """What part of him is painted: 1 as it should be, 2 with whatever was on the brush."""
        rag = 5 * math.sin(y * 0.9) + 4 * math.sin(y * 0.37 + 1)
        if y > 33:
            return 0
        if -6 + rag * 0.5 < turn < 96 + rag:
            return 1
        if turn >= 96 + rag or turn < -150 + rag:
            stroke = math.sin(y * 1.55 + 0.4) + 0.5 * math.sin(turn * 0.11 + y * 2.2)
            return 2 if stroke > -0.25 and 10 < y < 31 else 0
        return 0

    for (x, y, z), (what, d, turn) in kinds.items():
        done = painted(x, y, turn)
        if what == 'plait':
            block = {'black_terracotta': 3, 'brown_terracotta': 1} if (y + abs(x - cx)) % 4 < 2 else 'brown_terracotta'
        elif done == 2 and what in ('skin', 'hair', 'scarf'):
            block = SKIN if what != 'scarf' else 'red_terracotta'
        elif what == 'hair':
            block = {'black_concrete': 4, 'black_terracotta': 2} if done else RAW_HAIR
        elif what == 'eye':
            block = 'white_stained_glass' if done else 'light_gray_stained_glass'
        elif what in ('pupil', 'mouth'):
            block = 'black_stained_glass'
        elif what == 'lip':
            block = 'red_terracotta' if done else 'brown_terracotta'
        elif what == 'scarf':
            fold = math.sin(turn * 0.22 + y * 0.8)
            block = ('red_concrete' if fold > 0.3 else 'red_terracotta') if done else 'terracotta' if fold > 0 else 'packed_mud'
        elif what == 'ribbon':
            block = 'red_wool'
        else:
            block = CLAY
            if done:
                cheek = math.hypot(abs(x - cx) - 6.4, y - 15.6) < 2.4 and 20 < turn < 60
                block = 'pink_terracotta' if cheek else SKIN
        k.set(x, y, z, block)

    head_rooms(k, cx, cz, solid, kinds)
    head_yard(k, cx, cz)
    # A fold of the scarf that somebody could fall into and stay in.
    k.fill(cx - 2, 5, cz + 12, cx - 2, 6, cz + 12, 'terracotta')
    return finish(k)


def head_rooms(k, cx, cz, solid, kinds):
    """What is inside: a hall in the neck, bunks in the scarf, the mess behind the mouth, two chairs behind the eyes, an office where he would think and a bed in the knot of his hair."""
    inner = {p for p, (what, d, turn) in kinds.items() if d < -2.1 and p[1] > 7 and what != 'scarf'}
    for p in inner:
        k.set(*p, 'air')
    # The hall is round, and the scarf has a passage in it all the way about.
    for y in range(1, 9):
        k.disc(cx, y, cz, 7, 'air')
    for x in range(cx - 14, cx + 15):
        for z in range(cz - 14, cz + 15):
            far = math.hypot(x - cx, z - cz)
            if far < 13.2:
                k.set(x, 0, z, DECK)
            if 9.4 <= far <= 12.4:
                k.fill(x, 1, z, x, 3, z, 'air')
            elif 7.4 < far < 9.4:
                for y in range(1, 5):
                    k.set(x, y, z, SLIP if y > 1 else 'mud_bricks')
    for x0, z0, x1, z1 in ((cx, cz + 7, cx + 1, cz + 15), (cx - 10, cz, cx - 7, cz + 1), (cx + 7, cz - 1, cx + 10, cz)):
        k.air(x0, 1, z0, x1, 3, z1)
    k.fill(cx, 0, cz + 12, cx + 1, 0, cz + 16, DECK)
    for x in (cx - 1, cx + 2):
        k.fill(x, 1, cz + 14, x, 3, cz + 14, LOG + '[axis=y]')
    k.fill(cx - 1, 4, cz + 14, cx + 2, 4, cz + 14, LOG + '[axis=x]')
    k.door(cx, 1, cz + 13, 'south', 'spruce_door', double=True, opened=True)

    for y in (8, 16, 24, 30):
        for x in range(cx - 14, cx + 15):
            for z in range(cz - 15, cz + 15):
                if (x, y, z) in inner or y == 8 and math.hypot(x - cx, z - cz) <= 7.3:
                    k.set(x, y, z, DECK)
                    if (z - cz) % 5 == 0 and k.empty(x, y - 1, z):
                        k.set(x, y - 1, z, 'stripped_spruce_log[axis=x]')
    def shelf(x, y, z, way, w):
        """Books along the inside of his head, wherever there is room for them."""
        for i in range(w):
            dx, dz = k.way(way, 0, i)
            for j in range(3):
                if (x + dx, y + j, z + dz) in inner and k.empty(x + dx, y + j, z + dz):
                    k.set(x + dx, y + j, z + dz, 'bookshelf' if (i * 5 + j * 3) % 7 else 'barrel[facing=%s]' % way)
    sx, sz = cx - 1, cz - 5
    k.spiral(sx, sz, 1, 24, 'spruce_slab', 'stripped_spruce_log[axis=y]', r=2, turn=0.25)
    for y in (9, 17, 25):
        for x in range(sx - 3, sx + 4):
            for z in range(sz - 3, sz + 4):
                if 2.4 < math.hypot(x - sx, z - sz) <= 3.4 and y == 25 and not (x <= sx and z < sz) and k.empty(x, y, z) and not k.empty(x, y - 1, z):
                    k.set(x, y, z, 'spruce_fence')

    # The hall: the colours in their tubs, somewhere to grind them and the stove everybody dries on.
    for a, colour in ((150, 'white'), (174, 'pink'), (-150, 'black'), (-126, 'red')):
        t = math.radians(a)
        paint_tub(k, cx + round(6 * math.sin(t)), 1, cz + round(6 * math.cos(t)), colour) if abs(a) < 149 or a > 170 else None
    k.stove(cx - 6, 1, cz - 2, 'east', pipe=6).set(cx - 6, 1, cz - 3, 'spruce_planks').set(cx - 6, 2, cz - 3, 'decorated_pot')
    k.table(cx + 3, 1, cz + 3, 2, 2, 'spruce').set(cx + 3, 2, cz + 3, 'grindstone[face=floor,facing=north]').set(cx + 4, 2, cz + 4, 'brown_carpet').set(cx + 5, 1, cz + 3, 'cauldron')
    k.set(cx - 4, 1, cz + 4, 'barrel[facing=up]').set(cx - 5, 1, cz + 3, 'barrel[facing=up]').set(cx - 4, 2, cz + 4, 'lantern')
    k.set(cx + 2, 6, cz, 'lantern[hanging=true]')
    k.rug(cx - 2, cz + 1, cx + 1, cz + 4, 1, 'red', 'brown')
    k.note(cx + 5, 1, cz - 2, 'The Large One', 'ORDER. One figure, big enough to hold up everything. To be delivered in parts. HEAD first.', 'The head came. The hands came. They came out shut.',
           'Nobody has answered about the rest. We have painted what there is and moved in.', facing='west')
    # Bunks in the scarf. It is the warmest place in the country.
    for x, z, way, colour in ((cx - 11, cz - 2, 'north', 'red'), (cx - 9, cz + 7, 'north', 'orange'), (cx + 11, cz + 3, 'north', 'green'), (cx + 9, cz - 6, 'north', 'purple'), (cx - 3, cz - 11, 'east', 'light_gray'),
                              (cx - 8, cz - 7, 'north', 'brown')):
        k.bed(x, 1, z, way, colour)
    for x, z in ((cx - 11, cz + 1), (cx + 11, cz), (cx + 1, cz - 11), (cx - 7, cz + 9), (cx + 8, cz + 8)):
        k.set(x, 1, z, 'barrel[facing=up]').set(x, 2, z, 'lantern' if (x + z) % 2 else 'candle[candles=2,lit=true]')
    k.loot(cx + 7, 1, cz - 9, 'south', 'ranks_giant_head', 'barrel')

    # The mess. The red runner goes from the head of the table to the lips and everybody has made the joke.
    y = 9
    k.table(cx - 1, y, cz + 2, 2, 4, 'spruce')
    for z in range(cz + 2, cz + 6):
        k.chair(cx - 2, y, z, 'east').chair(cx + 1, y, z, 'west')
    k.set(cx - 1, y + 1, cz + 2, 'candle[candles=3,lit=true]').set(cx, y + 1, cz + 4, 'flower_pot').set(cx - 1, y + 1, cz + 5, 'white_carpet').set(cx, y + 1, cz + 3, 'white_carpet')
    for z in range(cz + 6, cz + 11):
        for x in (cx - 1, cx):
            if k.empty(x, y, z) and not k.empty(x, y - 1, z):
                k.set(x, y, z, 'red_carpet')
    k.stove(cx + 4, y, cz - 1, 'west').set(cx + 4, y, cz, 'smithing_table').set(cx + 4, y, cz + 1, 'barrel[facing=west]').set(cx + 4, y + 1, cz + 1, 'cake[bites=3]')
    k.set(cx - 5, y, cz + 1, 'barrel[facing=east]').set(cx - 5, y, cz + 2, 'composter')
    k.set(cx - 1, y + 5, cz + 5, 'lantern[hanging=true]')

    # Behind the eyes: a chair to each, and what they wrote down.
    y = 17
    for s in (-1, 1):
        k.chair(cx + s * 5, y, cz + 7, 'south', 'dark_oak_stairs').set(cx + s * 7, y, cz + 7, 'spruce_slab[type=top]')
    k.set(cx - 7, y + 1, cz + 7, 'flower_pot').set(cx + 7, y + 1, cz + 7, 'candle[candles=1,lit=true]')
    k.note(cx, y, cz + 8, 'What It Looks At', 'Sit in either chair and look out. It is looking at the road.', 'MON the scaffold. TUE the edge of the scaffold. WED the tent. We moved the tent. THU where the tent was.',
           'It has been on the road since Sunday. We think somebody is coming.', facing='north')
    shelf(cx + 9, y, cz - 3, 'west', 6)
    shelf(cx - 9, y, cz + 3, 'east', 6)
    k.rug(cx - 3, cz + 1, cx + 3, cz + 5, y, 'green', 'black')
    k.set(cx - 4, y + 5, cz, 'lantern[hanging=true]').set(cx + 4, y + 5, cz, 'lantern[hanging=true]')

    # The office, where he would think.
    y = 25
    k.desk(cx + 1, y, cz + 3, 'north', 4, 'dark_oak', ('candle[candles=3,lit=true]', 'white_carpet', 'flower_pot'))
    shelf(cx - 9, y, cz + 4, 'east', 7)
    shelf(cx + 9, y, cz - 2, 'west', 7)
    k.rug(cx - 5, cz, cx + 5, cz + 1, y, 'red', 'black')
    k.set(cx - 3, y, cz + 8, 'loom[facing=north]').set(cx - 2, y, cz + 8, 'cartography_table').set(cx + 3, y, cz + 8, 'barrel[facing=north]')
    k.loot(cx + 5, y, cz + 7, 'north', 'ranks_giant_head')
    k.set(cx, y + 3, cz + 5, 'lantern[hanging=true]')
    # A ladder on to the crown, and one more up into the knot of his hair.
    k.set(cx + 2, y, cz - 5, POST).ladder(cx + 2, cz - 4, y, 30, 'south', POST)
    kx, kz = cx + 5, cz - 2
    k.air(kx - 2, 31, kz - 1, kx, 38, kz + 1)
    for j in range(39, 44):
        k.disc(kx, j, kz, 3 if j < 43 else 2, 'air')
    k.disc(kx, 38, kz, 3, DECK)
    k.fill(kx - 1, 31, kz - 2, kx - 1, 38, kz - 2, POST)
    for j in range(31, 39):
        k.set(kx - 1, j, kz - 1, 'ladder[facing=south]')
    k.bed(kx + 1, 39, kz + 2, 'west', 'black').set(kx + 2, 39, kz - 1, 'spruce_planks').set(kx + 2, 40, kz - 1, 'candle[candles=1,lit=true]')
    k.loot(kx + 3, 39, kz, 'west', 'ranks_giant_head')
    k.set(cx - 3, 31, cz + 3, 'barrel[facing=up]').set(cx - 5, 31, cz + 1, 'hay_block').set(cx - 5, 31, cz + 2, 'hay_block').set(cx - 3, 32, cz + 3, 'lantern')
    return k


def fist(k, cx, cz):
    """One of the hands, shut round a bow that nobody made. The path goes through where the bow would be. The wrist lies to the east."""
    cells = {}
    for x in range(cx - 8, cx + 19):
        for y in range(0, 13):
            for z in range(cz - 8, cz + 9):
                p = x - cx, y - 3.7, z - cz
                d = 9
                for i in range(4):
                    d = min(d, math.hypot(math.hypot(p[0], p[1]) - 4.5, p[2] - 5.1 + i * 3.4) - 1.9)
                palm = ball_at(p, (5.4, 0.4, 0), (3.6, 5.4, 6.6))
                wrist = max(capsule(p, (6, 0, 0), (17, 0.6, 0.6), 3.7, 4), p[0] - 13.5 - 1.6 * math.sin(p[1] * 1.3) - 1.2 * math.sin(p[2] * 1.7))
                thumb = capsule(p, (6, 4.6, 5), (-2.4, 6, 4.6), 2.1, 1.7)
                d = melt(melt(d, palm, 1), wrist, 1.2)
                d = min(d, thumb)
                if d <= 0.15:
                    between = p[0] < 3 and min(abs(p[2] - 3.4 + i * 3.4) for i in range(3)) < 0.55 and thumb > 0.3
                    cells[x, y, z] = 'brown_terracotta' if between else 'green_terracotta' if p[0] > 11 else 'white_terracotta' if thumb < 0.2 and p[0] < -2 and p[1] > 6.6 else CLAY
    for (x, y, z), block in cells.items():
        k.set(x, y, z, block)
    k.air(cx - 1, 1, cz - 8, cx + 1, 5, cz + 8)
    return k


def head_yard(k, cx, cz):
    """The ring it has turned in with a peg for every day, the scaffold it turned away from and the hand on the path."""
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            u, f = x - cx, z - cz
            far, turn = math.hypot(u, f), math.degrees(math.atan2(u, f))
            if far < 14 or k.b.grid.get((x, 0, z)):
                continue
            wave = 0.8 * math.sin(turn * 0.12) + 0.5 * math.sin(turn * 0.31)
            if far < 17.5 + wave:
                # Its scarf has ploughed the ground from where it began round to where it looks now.
                k.set(x, 0, z, {OLD: 4, RAMMED: 2} if turn > -25 or far < 15.5 else LOESS)
            elif far < 19 + wave and turn > -20:
                k.set(x, 0, z, LOESS)
                if (x * 7 + z * 3) % 5 < 3 and not 0 < turn < 8:
                    k.set(x, 1, z, OLD if (x + z) % 3 else LOESS)
            elif far < 24 + wave * 2:
                k.set(x, 0, z, {LOESS: 6, 'coarse_dirt': 1})
    for i in range(10):
        t = math.radians(180 - i * 19.6)
        x, z = cx + round(21 * math.sin(t)), cz + round(21 * math.cos(t))
        k.set(x, 0, z, RAMMED).set(x, 1, z, 'red_banner[rotation=%d]' % (round((180 - math.degrees(t)) / 22.5) % 16) if i < 9 else 'spruce_fence')
        if i == 9:
            k.set(x, 2, z, 'spruce_fence').set(x, 3, z, 'lantern')

    # The scaffold, four boards high, where its face was. It stands off him, and a pair of planks goes across from every board.
    x0, x1, z0, z1 = cx - 10, cx + 10, 8, 10
    k.fill(x0 - 1, 0, z0 - 1, x1 + 1, 0, z1 + 3, {LOESS: 5, RAMMED: 2})
    levels = (8, 15, 22, 29)
    for x in range(x0, x1 + 1, 5):
        k.fill(x, 1, z0, x, 31, z0, POST).fill(x, 1, z1, x, 29, z1, POST)
    for n, y in enumerate(levels):
        k.fill(x0, y, z0, x1, y, z1, DECK)
        for x in range(x0, x1 + 1):
            k.soft(x, y + 1, z0, 'spruce_fence')
        k.set(x0, y + 1, z0 + 1, 'spruce_fence').set(x1, y + 1, z0 + 1, 'spruce_fence')
        gang = (cx - 8, cx + 5, cx - 6, cx + 1)[n]
        for x in (gang, gang + 1):
            for z in range(z1 + 1, cz):
                if not k.empty(x, y, z):
                    break
                k.set(x, y, z, 'spruce_slab[type=top]')
                if n == 3 and not k.empty(x, y + 1, z + 1):
                    k.set(x, y + 1, z, 'spruce_slab[type=bottom]')
    # Braces from post to post, and ladders that change sides so that nobody falls all the way.
    for n in range(4):
        y = 1 if n == 0 else levels[n - 1] + 1
        for i in range(6):
            k.soft(x0 + (i if n % 2 else 10 - i), y + i, z0, 'spruce_fence').soft(x1 - (i if n % 2 else 10 - i), y + i, z0, 'spruce_fence')
        lx = cx - 3 if n % 2 == 0 else cx + 3
        for j in range(y, levels[n] + 1):
            k.set(lx, j, z0 + 1, 'ladder[facing=south]')
            if k.get(lx, j, z0) in (None, 'spruce_fence'):
                k.set(lx, j, z0, POST)
    for x, y, z, colour in ((cx - 9, 9, z1, 'white'), (cx + 8, 16, z1, 'white'), (cx - 8, 23, z1, 'pink'), (cx + 8, 23, z1, 'white'), (cx - 8, 30, z1, 'black')):
        paint_tub(k, x, y, z, colour)
    for y in (9, 16, 23, 30):
        k.set(x1 - 1, y, z0 + 1, 'spruce_fence').set(x1 - 1, y + 1, z0 + 1, 'lantern')
    k.note(cx + 1, 23, z0 + 2, 'Painting', 'MON both eyes and half of the nose. TUE came up and it was all cheek here. Did the cheek.', 'WED an ear. THU behind the ear. That is hair. I had only brought skin.',
           'FRI it is the back of his head and I have two tubs left. I am paid by the tub.', facing='south')
    k.loot(cx - 9, 30, z0 + 1, 'south', 'ranks_giant_head', 'barrel')

    # A brush made to match, standing in its tub against the end of the boards.
    bx, bz = cx + 17, 12
    k.disc(bx, 0, bz, 5, LOESS)
    for y in range(1, 5):
        k.disc(bx, y, bz, 4, 'dark_oak_planks' if y in (1, 4) else PLANK, inner=4).disc(bx, y, bz, 3, 'red_concrete' if y < 4 else 'air')
    for i in range(33):
        far = (i / 32) * 7.5
        r = 2.2 - abs(i - 6) * 0.28 if i < 9 else 1.5 if i < 12 else 1.15 if i < 31 else 0.6
        for x in range(bx - 11, bx + 4):
            for z in range(bz - 7, bz + 4):
                if math.hypot(x - bx + far, z - bz + far * 0.42) <= max(0.5, r):
                    k.set(x, 2 + i, z, 'red_wool' if i < 5 else 'white_wool' if i < 9 else 'gold_block' if i < 12 else 'stripped_oak_wood' if i < 30 else 'red_terracotta')

    fist(k, cx + 1, 60)
    k.path([(cx + 1, 68), (cx + 1, cz + 15)], 3, TREAD).path([(cx - 1, cz + 20), (cx - 14, cz + 15), (cx - 19, cz), (cx - 14, z1 + 3), (cx - 4, z1)], 2.2, TREAD)
    # What they had outside before they moved in: the tent that was moved on Wednesday and a fire.
    k.fill(4, 0, 46, 17, 0, 59, {LOESS: 5, RAMMED: 1, 'coarse_dirt': 1})
    tent(k, 6, 52, 10, 57, 1, 'north')
    k.set(12, 1, 49, 'campfire[lit=false]').set(10, 1, 49, 'stripped_spruce_log[axis=z]').set(12, 1, 51, 'stripped_spruce_log[axis=x]').set(14, 1, 48, 'stripped_spruce_log[axis=z]')
    lamp_post(k, cx - 3, 1, 54)
    lamp_post(k, cx + 5, 1, 54)
    persimmon(k, 52, 1, 47, 8, 3)
    k.disc(52, 0, 47, 3, {'grass_block': 4, LOESS: 1})
    k.scatter(0, 0, k.size[0] - 1, k.size[2] - 1, 1, ['short_dry_grass', 'short_dry_grass', 'bush'], 0.03, (LOESS.split(':')[1], 'coarse_dirt'))
    return k


# the long kiln

FIREBRICK = {'bricks': 6, 'mud_bricks': 2, 'terracotta': 2}
GLAZE = {'waxed_oxidized_cut_copper': 5, 'waxed_oxidized_copper': 3, 'waxed_weathered_copper': 1}


def pushed(k, dz):
    """Moves a whole drawing dz blocks to the south, to make room behind it."""
    b = k.b
    b.size = k.size = b.size[0], b.size[1], b.size[2] + dz
    b.grid = {(x, y, z + dz): role for (x, y, z), role in b.grid.items()}
    for each in b.loots + b.notes + b.stands:
        each['pos'][2] += dz
    for zone in b.zones.values():
        zone['box'][2] += dz
        zone['box'][5] += dz
    return k


def lay_figure(k, x, y, z, quarter, layers):
    """An archer who is not one yet: plain blocks in the shape he will have, one name for each of his six layers."""
    for layer in range(6):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if cell(dx, layer, dz, quarter):
                    k.set(x + dx, y + layer, z + dz, layers[layer])
    return k


def long_kiln(c):
    W, H, D, cx = 59, 46, 84, 30
    k = Potter(c.build('ranks_dragon_kiln', (W, H, D), 'where they are fired. It is one long oven that goes up a hill in four rooms, and it has been burning for so long that it has grown a face. They go in grey at the bottom '
                       'and come out painted at the top, and nobody has ever put any paint in. The stokers keep feeding it because it looks at them. The tail is the chimney'), grain=(2.2, 1.4))
    rise = lambda z: 12 * max(0.0, min(1.0, (64 - z) / 48))  # noqa: E731
    bend = lambda z: cx + 2.6 * math.sin((z - 14) * 0.085)  # noqa: E731
    rooms = [(49, 3), (39, 6), (29, 9), (19, 12)]
    step = lambda z: round(rise(z))  # noqa: E731

    # the hill it lies on: a shoulder either side of it with a walk up it, then a bank down to the plain
    k.b.size = k.size = W, H, D
    for x in range(W):
        for z in range(D):
            off = abs(x - bend(z))
            top = step(z)
            bank = off - 14.5 - 1.1 * math.sin(z * 0.23 + (x > cx) * 2) - 0.7 * math.sin(z * 0.6)
            if z < 5:
                bank = max(bank, 4 - z + 0.8 * math.sin(x * 0.4))
            if bank > 0:
                top = round(top - bank * 1.15)
            if top >= 0 and (top > 0 or off < 21 + 2 * math.sin(z * 0.3) and z < 80):
                for y in range(top + 1):
                    k.set(x, y, z, layer_of(x, y, z, 16))
                k.set(x, top, z, (TREAD if 9.5 < off < 13.5 else {LOESS: 5, RAMMED: 2}) if bank <= 0 else {LOESS: 7, 'coarse_dirt': 1, OLD: 1})
    for z in range(6, 72):
        if step(z - 1) > step(z):
            for x in range(W):
                if 9.4 < abs(x - bend(z)) < 14:
                    k.set(x, step(z) + 1, z, 'mud_brick_stairs[facing=north]')

    hollow = set()
    # the body: four rooms with a hump to each, brick with the fire showing through it and glaze run down from the ridge
    def girth(z):
        hump = 0.5 + 0.5 * math.cos((z - 19) / 10 * math.tau)
        return 7.1 + 1.0 * hump, 9.6 + 1.9 * hump

    body = {}
    for z in range(12, 62):
        w, h = girth(z)
        base, mid = rise(z), bend(z)
        for x in range(int(mid - w) - 1, int(mid + w) + 2):
            for y in range(int(base) - 1, int(base + h) + 2):
                q = ((abs(x - mid) / w) ** 2.3 + (max(0.0, y - base) / h) ** 2.3) ** (1 / 2.3)
                if q <= 1.02:
                    body[x, y, z] = y - base, h, abs(x - mid)
    def hide(x, y, z, up, h, off):
        """The skin of it: glaze from the ridge down in long drops, brick under that and here and there a crack with the fire behind it."""
        drop = 0.63 + 0.16 * math.sin(z * 1.3 + x * 0.2) + 0.08 * math.sin(z * 2.9 + 1)
        if up > h * drop:
            return GLAZE
        crack = math.sin(z * 0.83 + y * 0.55 + x * 0.3) + math.sin(y * 1.27 - z * 0.38)
        return 'magma_block' if abs(crack) < 0.10 and up > 1 else FIREBRICK
    for (x, y, z), (up, h, off) in body.items():
        k.set(x, y, z, hide(x, y, z, up, h, off))
    for n, (zc, floor) in enumerate(rooms):
        for z in range(zc - 4, zc + 5):
            w, h = girth(z)
            mid, top = bend(z), rise(z) + h - 2.1
            for x in range(int(mid - w), int(mid + w) + 1):
                for y in range(floor, int(top) + 1):
                    if (abs(x - mid) / (w - 2.0)) ** 2.3 + ((y - floor) / (top - floor)) ** 2.3 <= 1:
                        k.set(x, y, z, 'air' if y > floor else {'bricks': 3, 'terracotta': 2, 'packed_mud': 1})
                        hollow.add((x, y, z))
    # From room to room, three steps at a time.
    for n, (zc, floor) in enumerate(rooms):
        mid = round(bend(zc + 5))
        for i, z in enumerate((zc + 6, zc + 5, zc + 4)):
            low = floor - 2 + i
            k.fill(mid - 1, low - 1, z, mid + 1, low - 1, z, 'bricks').air(mid - 1, low + 1, z, mid + 1, max(low + 3, floor + 3), z)
            k.fill(mid - 1, low, z, mid + 1, low, z, 'brick_stairs[facing=north]' if low <= floor else 'bricks')
        z = zc + 5
        mid = round(bend(z))
        for x in (mid - 2, mid + 2):
            k.fill(x, floor - 1, z, x, floor + 4, z, 'polished_granite')
        k.fill(mid - 1, floor + 4, z, mid + 1, floor + 4, z, 'polished_granite')

    # Stoke holes: a row of small windows on the fire along each side, with brick round them.
    for zc, floor in rooms:
        for z in (zc - 3, zc, zc + 3):
            w, h = girth(z)
            for s in (-1, 1):
                if s < 0 and z == zc and floor in (6, 12):
                    continue
                y = floor + 4
                edge = next((x for x in range(round(bend(z)) + s * 9, round(bend(z)), -s) if not k.empty(x, y, z)), None)
                if edge is not None:
                    k.set(edge, y, z, 'shroomlight').set(edge, y + 1, z, 'chiseled_polished_blackstone').set(edge, y - 1, z, 'polished_granite')
    # Doors on the side of the second and the last room, for whoever has to fetch them out.
    for zc, floor in (rooms[1], rooms[3]):
        for z in (zc, zc + 1):
            for x in range(round(bend(z)) - 10, round(bend(z)) - 3):
                k.air(x, floor + 1, z, x, floor + 3, z)
                if not k.empty(x, floor - 1, z) or x > round(bend(z)) - 8:
                    k.set(x, floor, z, 'bricks')
        x = round(bend(zc)) - 8
        for z in (zc - 1, zc + 2):
            k.fill(x, floor + 1, z, x, floor + 3, z, 'polished_granite')
        k.fill(x, floor + 4, zc - 1, x, floor + 4, zc + 2, 'polished_granite')
        if step(zc) < floor:
            k.fill(x - 2, floor, zc, x - 2, floor, zc + 1, 'mud_brick_stairs[facing=east]')

    # what is in the four rooms
    clay = ['clay'] * 6
    fired = ['brown_terracotta', 'terracotta', 'terracotta', 'orange_terracotta', 'terracotta', 'terracotta']
    rising = [BLACK, GREEN, PURPLE, 'terracotta', 'terracotta', 'terracotta']
    for n, (zc, floor) in enumerate(rooms):
        for s in (-1, 1):
            for z in (zc - 2, zc + 2):
                mid = round(bend(z))
                x = mid + s * 3
                if n < 3:
                    lay_figure(k, x, floor + 1, z, SOUTH, (clay, fired, rising)[n])
                else:
                    archer(k, x, floor + 1, z, SOUTH, felt=False)
        k.set(round(bend(zc)), floor + (9 if n else 8), zc, 'air')
    zc, floor = rooms[2]
    k.note(round(bend(zc - 4)) - 1, floor + 1, zc - 4, 'Third Room', 'They go in grey. They come out of the next room painted. Nobody has put any paint in.', 'The colour comes up from the feet. It takes about a day.',
           'Do not stand still in here. It starts on your boots.', facing='south')
    zc, floor = rooms[3]
    k.loot(round(bend(zc - 4)) + 1, floor + 1, zc - 4, 'south', 'ranks_dragon_kiln')

    kiln_face(k, bend, cx)
    kiln_tail(k, bend, rise, hollow)
    kiln_yard(k, bend, step, rooms)
    # The hill goes down behind it as well.
    pushed(k, 8)
    for x in range(W):
        for z in range(8):
            back = 12 - z + 0.8 * math.sin(x * 0.4)
            bank = max(back, abs(x - bend(z - 8)) - 14.5 - 1.1 * math.sin((z - 8) * 0.23 + (x > cx) * 2) - 0.7 * math.sin((z - 8) * 0.6))
            top = round(step(0) - bank * 1.15)
            if top >= 0:
                for y in range(top + 1):
                    k.set(x, y, z, layer_of(x, y, z, 16))
                k.set(x, top, z, {LOESS: 7, 'coarse_dirt': 1, OLD: 1})
    return finish(plain(k))


def kiln_face(k, bend, cx):
    """The end with the fire in it: a skull over the fire room, a snout with its mouth open, a tongue to walk in on, horns that smoke and eyes that are lit from behind."""
    fx = round(bend(64))
    cells = {}
    for x in range(fx - 14, fx + 15):
        for y in range(0, 24):
            for z in range(54, 84):
                a = abs(x - fx), y, z
                p = x - fx, y, z
                skull = ball_at(a, (0, 8.5, 62), (8.6, 7.6, 7.6))
                cheek = ball_at(a, (5.6, 5.4, 64), (4, 4.6, 5.4))
                upper = max(abs(a[0]) - (5.6 - (z - 66) * 0.10), abs(y - 9.6 + (z - 64) * 0.06) - 2.5 - 0.5 * math.cos((z - 70) * 0.4), abs(z - 70) - 8.4)
                nose = min(ball_at(a, (2.6, 11.6, 76.4), (2.4, 2.1, 2.5)), ball_at(p, (0, 10.4, 77), (4.6, 2.4, 2.4)))
                lower = max(abs(a[0]) - (5.0 - (z - 66) * 0.10), abs(y - 1.0) - 1.3, abs(z - 69) - 8.5)
                brow = capsule(a, (2.6, 14.4, 66.6), (8, 15.8, 61), 1.8, 1.3)
                d = melt(melt(skull, cheek, 1.5), upper, 1.6)
                d = melt(d, nose, 0.9)
                d = min(d, lower, brow)
                if d <= 0.2:
                    what = 'glaze' if brow < 0.5 or y > 12.2 + 1.6 * math.sin(z * 1.1) + 0.8 * math.sin(x * 1.7) else 'brick'
                    cells[x, y, z] = what
                eye = ball_at(a, (6.3, 12.6, 66.2), (2.2, 2.2, 2.2))
                if eye <= 0.2:
                    cells[x, y, z] = 'slit' if z == 67 and abs(y - 12.6) < 2 else 'eye'
    for (x, y, z), what in cells.items():
        crack = math.sin(z * 0.9 + y * 0.7) + math.sin(y * 1.2 - x * 0.7)
        k.set(x, y, z, {'glaze': GLAZE, 'eye': 'shroomlight', 'slit': 'black_concrete'}.get(what) or ('magma_block' if abs(crack) < 0.12 and y > 3 else FIREBRICK))
    # The mouth and the fire room behind it. The coals lie either side of the way through, behind a kerb.
    for z in range(56, 80):
        half = 4 if z > 62 else 4
        for x in range(fx - half, fx + half + 1):
            for y in range(2 if z > 61 else 3, 7 if z > 62 else 9):
                if y < 7 or abs(x - fx) < 4 - (y - 7):
                    k.set(x, y, z, 'air')
    for z in range(55, 62):
        for x in range(fx - 4, fx + 5):
            a = abs(x - fx)
            k.set(x, 2, z, 'polished_blackstone' if a < 2 else 'bricks' if a == 2 else 'magma_block')
            if a == 2:
                k.set(x, 3, z, 'brick_wall')
            elif a > 2:
                k.set(x, 3, z, 'campfire[lit=true]' if (x + z) % 3 == 0 else 'shroomlight' if (x * 3 + z) % 4 == 0 else 'magma_block')
    # Teeth, and the tongue out over the lip and down to the ground.
    for z in range(63, 78, 2):
        for s in (-1, 1):
            edge = round(5.0 - (z - 66) * 0.10)
            k.set(fx + s * edge, 6, z, 'quartz_block' if z % 4 == 3 else 'quartz_stairs[facing=%s,half=top]' % ('west' if s > 0 else 'east'))
            k.set(fx + s * (edge - 1 if z > 74 else edge), 3 if z > 62 else 4, z, 'quartz_slab[type=bottom]' if z % 4 == 3 else 'quartz_block')
    for x in (fx - 3, fx + 3):
        k.set(x, 6, 78, 'quartz_block').set(x, 5, 78, 'quartz_block').set(x, 4, 78, 'pointed_dripstone[vertical_direction=down,thickness=tip]')
    for z in range(61, 79):
        for x in range(fx - 1, fx + 2):
            k.set(x, 2, z, 'red_concrete' if x == fx else 'red_terracotta')
    for x in range(fx - 1, fx + 2):
        k.set(x, 2, 79, 'red_nether_brick_stairs[facing=north]').set(x, 1, 79, 'red_terracotta').set(x, 1, 80, 'red_nether_brick_stairs[facing=north]')
        k.set(x, 0, 80, RAMMED).set(x, 0, 79, RAMMED).set(x, 0, 81, TREAD).set(x, 0, 82, TREAD)
    k.set(fx - 1, 1, 80, 'red_terracotta').set(fx - 1, 1, 80, 'red_nether_brick_stairs[facing=north]')
    # Nostrils, and what comes out of them.
    for s in (-1, 1):
        k.set(fx + s * 3, 13, 77, 'campfire[lit=true]').set(fx + s * 3, 12, 78, 'black_concrete')
    # Horns, whiskers and the frill behind the jaw.
    for s in (-1, 1):
        k.line((fx + s * 4, 15, 61), (fx + s * 6, 20, 56), 'bone_block[axis=y]', thick=1).line((fx + s * 6, 20, 56), (fx + s * 6, 25, 53), 'bone_block[axis=y]', thick=1).line((fx + s * 6, 25, 53), (fx + s * 5, 28, 53), 'black_terracotta')
        k.set(fx + s * 5, 29, 53, 'campfire[lit=true]')
        k.line((fx + s * 5, 9, 76), (fx + s * 9, 7, 79), 'red_wool').line((fx + s * 9, 7, 79), (fx + s * 12, 10, 77), 'red_wool').line((fx + s * 12, 10, 77), (fx + s * 13, 15, 73), 'red_wool')
        for i, (y, out) in enumerate(((3, 3), (6, 4), (9, 5), (12, 4))):
            for j in range(out + 1):
                k.soft(fx + s * (8 + j), y + j // 2, 60 - j // 2, 'waxed_oxidized_cut_copper' if j < out else 'waxed_weathered_copper')
    return k


def kiln_tail(k, bend, rise, hollow):
    """The plates down its back, its feet, and the tail that is the chimney."""
    for n, z in enumerate(range(15, 62, 3)):
        x = round(bend(z))
        top = next((y for y in range(k.size[1] - 1, 0, -1) if not k.empty(x, y, z)), None)
        high = 3 if n % 2 else 2
        for j in range(high):
            for i in range(-(high - 1 - j), high - j):
                k.soft(x, top + 1 + j, z + i, 'dark_prismarine')
    for z in (57, 27):
        for s in (-1, 1):
            x, y = bend(z) + s * 8.2, rise(z)
            for a in range(round(x) - 6, round(x) + 7):
                for b in range(max(1, round(y) - 2), round(y) + 9):
                    for d in range(z - 6, z + 9):
                        p = a, b, d
                        leg = min(ball_at(p, (x, y + 3.6, z), (2.8, 4.2, 4.2)), capsule(p, (x + s * 1.4, y + 2.6, z + 1), (x + s * 2.0, y + 1.0, z + 5), 1.9, 1.7))
                        toes = min(capsule(p, (x + s * 2.0 + t, y + 1.0, z + 5), (x + s * 2.0 + t * 1.7, y + 0.8, z + 7.2), 0.9, 0.7) for t in (-1.6, 0, 1.6))
                        if min(leg, toes) <= 0.15 and k.empty(a, b, d):
                            k.set(a, b, d, 'quartz_block' if d > z + 6.4 else GLAZE if b > y + 6 else FIREBRICK)
    tx, ty = bend(12), rise(12)
    marks = [(tx, ty + 5, 14), (tx - 1, ty + 7, 9), (tx - 5, ty + 11, 6.5), (tx - 10, ty + 16, 7), (tx - 12.5, ty + 22, 9), (tx - 10, ty + 27.5, 11), (tx - 5, ty + 29, 11.5), (tx - 2, ty + 26, 11), (tx - 3.5, ty + 23, 10.5)]
    for i, (a, b) in enumerate(zip(marks, marks[1:])):
        r0, r1 = 5.0 - i * 0.52, 4.5 - i * 0.52
        lo = [int(min(a[j], b[j]) - r0) - 1 for j in range(3)]
        hi = [int(max(a[j], b[j]) + r0) + 2 for j in range(3)]
        for x in range(lo[0], hi[0]):
            for y in range(max(1, lo[1]), hi[1]):
                for z in range(max(0, lo[2]), hi[2]):
                    if capsule((x, y, z), a, b, r0, r1) <= 0.1 and k.empty(x, y, z) and (x, y, z) not in hollow:
                        over = y - (a[1] + b[1]) / 2 > r0 * 0.25 + math.sin(x * 1.1 + z)
                        k.set(x, y, z, GLAZE if over else 'magma_block' if abs(math.sin(x * 0.9 + y * 0.8) + math.sin(y * 1.1 - z * 0.6)) < 0.09 else FIREBRICK)
    x, y, z = marks[-1]
    k.set(x, y - 2, z, 'waxed_oxidized_cut_copper')
    x, y, z = marks[6]
    k.set(x, y + 3, z, 'campfire[lit=true,signal_fire=true]')
    return k


def kiln_yard(k, bend, step, rooms):
    """The stokers' hut by its cheek, their wood in stacks up the east side and the finished ones waiting at the top."""
    # The hut.
    x0, z0, x1, z1 = 47, 63, 56, 71
    k.fill(x0 - 1, 0, z0 - 2, x1 + 1, 0, z1 + 2, {LOESS: 5, RAMMED: 2}).fill(x0, 0, z0, x1, 0, z1, DECK)
    for x, z, a, b, out in ((x0, z0, x1, z0, 'north'), (x0, z1, x1, z1, 'south'), (x0, z0, x0, z1, 'west'), (x1, z0, x1, z1, 'east')):
        k.wall(x, z, a, b, 1, 5, out, MUD, pier=LOG + '[axis=y]', every=5, plinth='mud_bricks', foot='mud_brick_slab')
    k.air(x0 + 1, 1, z0 + 1, x1 - 1, 5, z1 - 1)
    k.gable(x0, z0, x1, z1, 6, 'brick_stairs', MUD, axis='x', over=1, trim='spruce_stairs')
    k.beams(x0 + 1, z0 + 1, x1 - 1, z1 - 1, 6, 'stripped_spruce_log', every=3, axis='z')
    k.air(x0 - 1, 1, z0 + 3, x0 - 1, 3, z0 + 4).door(x0, 1, z0 + 3, 'west', 'spruce_door', double=True)
    k.window(x0 + 5, 2, z1, 'south', 2, 2, sill='spruce_stairs').window(x1, 2, z0 + 4, 'east', 2, 2, sill='spruce_stairs')
    k.bed(x1 - 2, 1, z0 + 1, 'east', 'red').bed(x1 - 2, 1, z0 + 3, 'east', 'orange').set(x1 - 1, 1, z0 + 2, 'barrel[facing=up]').set(x1 - 1, 2, z0 + 2, 'candle[candles=2,lit=true]')
    k.table(x0 + 3, 1, z1 - 3, 3, 1, 'spruce', chairs='spruce_stairs').set(x0 + 3, 2, z1 - 3, 'flower_pot').set(x0 + 5, 2, z1 - 3, 'decorated_pot')
    k.stove(x0 + 1, 1, z0 + 1, 'south', pipe=8).set(x0 + 2, 1, z0 + 1, 'barrel[facing=south]').set(x0 + 3, 1, z0 + 1, 'crafting_table')
    k.set(x0 + 4, 5, z0 + 4, 'lantern[hanging=true]')
    k.loot(x1 - 1, 1, z1 - 1, 'west', 'ranks_dragon_kiln', 'barrel')
    k.note(x0 + 1, 1, z1 - 1, 'Stoking Log', 'It was lit when we came. There is no wood in it and it has not gone out.', 'We feed it anyway. It opens its mouth when it hears the barrow and it would be rude not to.',
           'IN 0. OUT 212. We have been over the sheet twice.', facing='east')
    # Wood, in stacks between posts, under a roof that goes up with the hill.
    for i, (zc, floor) in enumerate(rooms[:3]):
        y = step(zc) + 1
        x = round(bend(zc)) + 12
        for z in (zc - 4, zc + 4):
            for a, h in ((x - 2, 5), (x + 2, 4)):
                low = next((j for j in range(y + 2, 0, -1) if not k.empty(a, j - 1, z)), 1)
                k.fill(a, low, z, a, y + h - 1, z, LOG + '[axis=y]')
        for z in range(zc - 5, zc + 6):
            for a in range(x - 3, x + 4):
                half = round((y + 5 - (a - x + 3) * 0.25) * 2)
                k.set(a, half // 2, z, ('bamboo_mosaic_slab' if (z + i) % 5 else 'spruce_slab') + '[type=%s]' % ('top' if half % 2 else 'bottom'))
        for z in range(zc - 3, zc + 4):
            for a in range(x - 1, x + 2):
                ground = next((j for j in range(y + 2, 0, -1) if not k.empty(a, j - 1, z)), 1)
                for j in range(ground, y + 3):
                    if (z * 5 + a * 3 + j) % 9 > (j - y) * 2:
                        k.set(a, j, z, ('oak_log', 'spruce_log', 'birch_log')[(a + z + j) % 3] + '[axis=x]')
    # The top yard: the last ones out stand on their felt with nowhere to go.
    y = step(8) + 1
    for i, x in enumerate((38, 44)):
        archer(k, x, y, 9, SOUTH if i else EAST)
    archer(k, 40, y, 16, SOUTH)
    k.set(35, y, 6, 'barrel[facing=up]').set(36, y, 6, 'barrel[facing=up]').set(35, y + 1, 6, 'lantern')
    k.note(37, y, 5, 'Top Of The Hill', 'They stand here till somebody fetches them. Somebody always has by the morning. We have never met him.', facing='south')
    for x in range(33, 48):
        if x % 2:
            k.soft(x, y, 4, 'spruce_fence')
    lamp_post(k, round(bend(72)) - 6, 1, 81)
    lamp_post(k, round(bend(72)) + 6, 1, 81)
    # Broken ones, thrown down the bank.
    for x, z in ((8, 40), (11, 47), (7, 52), (10, 33), (6, 45)):
        ground = next((j for j in range(20, 0, -1) if not k.empty(x, j - 1, z)), 1)
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1)):
            if (a * 3 + b * 5 + x) % 4:
                k.soft(x + a, next((j for j in range(20, 0, -1) if not k.empty(x + a, j - 1, z + b)), 1), z + b, (RED, 'terracotta', GREEN, PURPLE)[(x + a + z * 2 + b) % 4])
    k.scatter(0, 0, k.size[0] - 1, k.size[2] - 1, 1, ['short_dry_grass', 'short_dry_grass', 'bush'], 0.04, (LOESS.split(':')[1], 'coarse_dirt'))
    return k


# the yard below

def cave(k, x, z, out, y, deep, lining, front='mud_bricks', closed=True, glass='white_stained_glass_pane'):
    """A room dug into a wall of earth with a round roof: five wide, five high and deep blocks back. x, z is the middle of its front and y the course of its floor. The front is a wall of
    brick with a door in it and a window of paper over the door. Gives the frame it is measured in: a to the right of somebody who looks out, b inwards."""
    room = Local(k, x, z, out, y)
    for b in range(deep + 1):
        for a in range(-3, 4):
            for h in range(0, 7):
                high = 5 if abs(a) < 2 else 4 if abs(a) == 2 else 0
                if h == 0:
                    if abs(a) < 3 and b < deep:
                        room.set(a, 0, b, {PAVING: 4, 'packed_mud': 2, RAMMED: 1})
                elif h <= high and b < deep:
                    room.set(a, h, b, 'air')
                elif lining:
                    room.set(a, h, b, lining)
    if closed:
        for a in range(-2, 3):
            for h in range(1, 6 if abs(a) < 2 else 5):
                room.set(a, h, 1, front if h < 4 else glass if (a + h) % 2 or a == 0 else 'spruce_planks')
        for a in (-2, 2):
            room.set(a, 2, 1, glass).set(a, 1, 1, front)
        room.door(0, 1, 1, 'spruce_door', opened=False)
        room.set(1, 1, 1, front).set(-1, 1, 1, front).set(1, 2, 1, glass).set(-1, 2, 1, glass).set(1, 3, 1, 'spruce_planks').set(0, 3, 1, 'spruce_planks').set(-1, 3, 1, 'spruce_planks')
    # A ring of brick round the mouth of it.
    for a in range(-3, 4):
        for h in range(1, 7):
            high = 5 if abs(a) < 2 else 4 if abs(a) == 2 else 0
            near = max(abs(a) - 2, 0) == 1 and h <= 4 or h == high + 1 and abs(a) <= 2
            if near:
                room.set(a, h, 0, front)
    room.set(-2, 5, 0, 'mud_brick_stairs[facing=<left>,half=top]').set(2, 5, 0, 'mud_brick_stairs[facing=<right>,half=top]')
    return room


def sunken_yard(c):
    W, H, D, m, L, Y = 61, 42, 64, 30, 19, 11
    k = Potter(c.build('ranks_sunken_yard', (W, H, D), 'a farm that was dug and not built: a square yard eight deep with the rooms cut into its sides, so that all there is to see of it from the plain is smoke and the top of a tree. '
                       'The family was digging a well in the middle. At nine metres there was a face, and it looked up. They were making the pantry larger as well'), grain=(3, 1.3))
    ragged = lambda x, z: math.hypot(max(0, abs(x - m) - 17), max(0, abs(z - 31.5) - 18)) < 12.4 + math.sin(x * 0.5 + z * 0.3) * 0.8  # noqa: E731
    earth(k, 0, 0, W - 1, D - 1, L, ragged)

    # the yard: raw earth over a brick foot, with a tiled edge that throws the rain in
    for x in range(m - 11, m + 12):
        for z in range(m - 11, m + 12):
            k.air(x, Y + 1, z, x, H - 1, z)
            d = max(abs(x - m), abs(z - m))
            k.set(x, Y, z, 'mud_bricks' if d == 11 else PAVING if min(abs(x - m), abs(z - m)) < 2 or 3 <= d <= 4 else {RAMMED: 4, LOESS: 3, 'packed_mud': 2})
    for i in range(-13, 14):
        for x, z, way in ((m + i, m - 12, 'south'), (m + i, m + 12, 'north'), (m - 12, m + i, 'east'), (m + 12, m + i, 'west')):
            if abs(i) <= 11:
                k.fill(x, Y + 1, z, x, Y + 2, z, 'mud_bricks')
                dx, dz = DIRS[way]
                k.set(x + dx, L - 1, z + dz, 'deepslate_tile_stairs[facing=%s,half=top]' % {'south': 'north', 'north': 'south', 'east': 'west', 'west': 'east'}[way]).set(x + dx, L, z + dz, 'deepslate_tile_slab[type=bottom]')
            if abs(i) <= 12:
                k.set(x, L, z, 'mud_bricks').set(x, L + 1, z, 'mud_brick_wall' if i % 6 else 'mud_bricks')
                if i % 6 == 0:
                    k.set(x, L + 2, z, 'deepslate_tile_slab[type=bottom]')

    # the rooms. North is for people, west for work, east for the school and the old, south for food and the way out.
    white = {'white_terracotta': 6, SLIP: 1}
    n1 = cave(k, m - 8, m - 12, 'south', Y, 9, white)
    n2 = cave(k, m, m - 12, 'south', Y, 10, white)
    n3 = cave(k, m + 8, m - 12, 'south', Y, 8, {LOESS: 1})
    w1 = cave(k, m - 12, m - 8, 'east', Y, 8, {LOESS: 1})
    w2 = cave(k, m - 12, m, 'east', Y, 10, white)
    w3 = cave(k, m - 12, m + 8, 'east', Y, 8, white)
    e1 = cave(k, m + 12, m - 8, 'west', Y, 7, {LOESS: 1}, closed=False)
    e2 = cave(k, m + 12, m, 'west', Y, 10, white)
    e3 = cave(k, m + 12, m + 8, 'west', Y, 8, white)
    s2 = cave(k, m, m + 12, 'north', Y, 7, {LOESS: 1})
    s3 = cave(k, m + 8, m + 12, 'north', Y, 9, {LOESS: 1})
    # Which way right is depends on the front: a runs to the right of somebody who looks out of it.
    hang = lambda room, a, b: room.set(a, 5, b, 'lantern[hanging=true]')  # noqa: E731
    for room, b in ((n1, 5), (n2, 5), (n3, 4), (w1, 4), (w2, 5), (w3, 4), (e2, 5), (e3, 4), (s2, 4), (s3, 4)):
        hang(room, 0, b)

    # The kitchen: supper for five and four bowls.
    n1.set(-2, 1, 7, 'smoker[facing=<right>,lit=true]').set(-2, 1, 6, 'mud_bricks').set(-2, 1, 5, 'furnace[facing=<right>,lit=true]').set(-2, 1, 4, 'mud_brick_stairs[facing=<left>,half=top]').set(-2, 2, 6, 'decorated_pot')
    n1.set(2, 1, 8, 'water_cauldron[level=3]').set(1, 1, 8, 'barrel[facing=<out>]').set(0, 1, 8, 'barrel[facing=<out>]').set(-1, 1, 8, 'composter').set(0, 2, 8, 'cake[bites=1]').set(1, 2, 8, 'barrel[facing=<out>]')
    for b in (4, 5):
        n1.set(1, 1, b, 'spruce_slab[type=top]').set(2, 1, b, 'spruce_slab[type=top]').set(1, 2, b, 'white_carpet').set(2, 2, b, 'white_carpet')
    n1.set(1, 1, 3, 'spruce_stairs[facing=<out>]').set(2, 1, 3, 'spruce_stairs[facing=<out>]').set(1, 1, 6, 'spruce_stairs[facing=<in>]').set(2, 1, 6, 'spruce_stairs[facing=<in>]')
    # The main room, with a bed of brick that the stove warms and everybody sleeps on.
    n2.fill(-2, 1, 7, 2, 1, 9, 'mud_bricks').fill(-2, 1, 7, 2, 1, 7, 'mud_brick_slab[type=top]')
    for a, colour in ((-2, 'red'), (-1, 'red'), (1, 'orange'), (2, 'light_blue')):
        n2.bed(a, 2, 8, '<in>', colour)
    n2.set(0, 2, 8, 'spruce_slab[type=bottom]').set(-2, 1, 5, 'furnace[facing=<right>,lit=false]').set(-2, 1, 6, 'mud_bricks').set(-2, 2, 5, 'mud_brick_wall').set(2, 1, 4, 'barrel[facing=<left>]').set(2, 1, 5, 'loom[facing=<left>]')
    n2.set(2, 2, 4, 'flower_pot').set(0, 1, 6, 'mud_brick_stairs[facing=<in>]')
    x, z = n2.at(2, 3)
    k.loot(x, Y + 1, z, 'west', 'ranks_sunken_yard')
    # Grain.
    for a, h, b in ((-2, 1, 7), (-1, 1, 7), (0, 1, 7), (1, 1, 7), (2, 1, 7), (-2, 1, 6), (2, 1, 6), (-2, 1, 5), (2, 1, 4), (-1, 2, 7), (1, 2, 7), (2, 2, 7), (-2, 2, 6)):
        n3.set(a, h, b, ('decorated_pot', 'barrel[facing=up]', 'hay_block', 'decorated_pot', 'barrel[facing=<out>]')[(a * 3 + h * 2 + b) % 5] if h == 1 else ('decorated_pot', 'hay_block')[(a + b) % 2])
    # Tools.
    w1.set(-2, 1, 6, 'smithing_table').set(-1, 1, 7, 'anvil[facing=<a>]'.replace('<a>', 'south')).set(1, 1, 7, 'grindstone[face=floor,facing=<out>]').set(2, 1, 6, 'crafting_table').set(2, 1, 5, 'barrel[facing=up]').set(-2, 1, 4, 'stonecutter[facing=<right>]').set(0, 1, 7, 'barrel[facing=<out>]')
    # The felt room: squares of green, cut to one size, and an order that has no number on it.
    for b in (4, 5, 6):
        w2.set(-2, 1, b, 'spruce_slab[type=top]').set(-1, 1, b, 'spruce_slab[type=top]').set(-2, 2, b, 'green_carpet').set(-1, 2, b, 'green_wool' if b == 5 else 'green_carpet')
    w2.set(2, 1, 4, 'loom[facing=<left>]').set(2, 1, 5, 'loom[facing=<left>]').set(2, 1, 7, 'cauldron').set(2, 1, 8, 'green_wool').set(1, 1, 9, 'green_wool').set(2, 1, 9, 'green_wool').set(2, 2, 9, 'green_wool').set(-1, 1, 9, 'green_wool').set(-2, 1, 9, 'green_wool').set(-2, 2, 9, 'green_wool').set(-2, 3, 9, 'lime_wool')
    x, z = w2.at(0, 8)
    k.note(x, Y + 1, z, 'Felt', 'ORDER. Squares, green, a man wide each way. To go under something. How many: all of them.', 'We asked all of what. We have done four thousand. The geese are bald.', facing='east')
    # Bunks for whoever came to help with the digging.
    w3.bed(-2, 1, 4, '<in>', 'brown').bed(-2, 1, 6, '<in>', 'gray').bed(2, 1, 4, '<in>', 'brown').bed(2, 1, 6, '<in>', 'light_gray').set(0, 1, 7, 'barrel[facing=<out>]').set(0, 2, 7, 'candle[candles=2,lit=true]')
    # A stall nobody is in.
    e1.fill(-2, 1, 1, 2, 1, 1, 'spruce_fence').set(0, 1, 1, 'spruce_fence_gate[facing=<out>]').set(-2, 1, 6, 'hay_block').set(-1, 1, 6, 'hay_block').set(-2, 2, 6, 'hay_block').set(2, 1, 6, 'water_cauldron[level=2]').set(1, 1, 4, 'cobweb')
    # The school. Six places, and a face on the board that somebody drew from life.
    for b in (3, 5):
        for a in (-2, 2):
            e2.set(a, 1, b, 'spruce_stairs[facing=<out>]').set(a, 1, b + 1, 'spruce_slab[type=top]')
    for a in (-2, 2):
        e2.set(a, 2, 4, 'white_carpet').set(a, 2, 6, 'white_carpet' if a < 0 else 'flower_pot')
    for a in range(-2, 3):
        for h in range(1, 6 if abs(a) < 2 else 5):
            e2.set(a, h, 9, 'black_concrete' if 2 <= h <= 4 else 'spruce_planks')
    e2.set(0, 3, 9, 'white_terracotta').set(0, 4, 9, 'brown_terracotta').set(-1, 4, 9, 'black_concrete').set(0, 2, 9, 'red_terracotta')
    x, z = e2.at(-1, 7)
    k.note(x, Y + 1, z, 'Class Work', 'WRITE WHAT YOU SAW IN THE WELL.', 'I saw a man. He saw me.', 'He has a kind face and his hair is up. My father says he was here first and we have to think about that.', 'I did not see anything because it was my turn to hold the rope.', facing='west')
    # The old one's room. There is a candle and some fruit in it for the man in the well.
    e3.bed(2, 1, 5, '<in>', 'purple').set(2, 1, 4, 'barrel[facing=<left>]').set(-2, 1, 3, 'loom[facing=<right>]').set(-1, 1, 7, 'spruce_planks').set(0, 1, 7, 'spruce_planks').set(1, 1, 7, 'spruce_planks').set(-1, 2, 7, 'candle[candles=3,lit=true]').set(0, 2, 7, 'orange_wool').set(1, 2, 7, 'candle[candles=1,lit=true]')
    # The pantry, and the one that was going to be a larger pantry.
    for a in (-2, 2):
        for b in range(3, 7):
            for h in (1, 2, 3):
                s2.set(a, h, b, ('barrel[facing=%s]' % ('<right>' if a < 0 else '<left>'), 'spruce_planks', 'orange_wool', 'decorated_pot')[(b * 3 + h * 5 + a) % 4] if h < 3 else 'spruce_slab[type=bottom]')
    x, z = s2.at(0, 6)
    k.loot(x, Y + 1, z, 'north', 'ranks_sunken_yard', 'barrel')
    s3.set(-2, 1, 3, 'barrel[facing=up]').set(-2, 1, 4, 'barrel[facing=up]').set(-2, 2, 3, 'lantern').set(2, 1, 6, LOESS).set(2, 1, 7, LOESS).set(1, 1, 7, OLD).set(2, 2, 7, LOESS)

    way_in(k, m, L, Y)
    under_the_well(k, m, Y)
    yard_life(k, m, L, Y)
    return finish(plain(footed(k, L)))


def way_in(k, m, L, Y):
    """A round-roofed passage out of the south side that turns into a stair, and a gate over the top of it."""
    x = m - 8
    for z in range(m + 12, m + 27):
        up = max(0, z - (m + 17))
        floor = min(L, Y + up)
        for a in range(-2, 3):
            if floor < L:
                k.fill(x + a, floor + 1, z, x + a, min(H_TOP, floor + (5 if abs(a) < 2 else 4)) if floor + 6 < L else k.size[1] - 1, z, 'air')
            for y in range(1, 6):
                if abs(a) == 2 and floor + 5 <= L:
                    k.set(x + a, floor + 5, z, 'mud_bricks')
        for s in (-3, 3):
            k.fill(x + s, floor, z, x + s, min(L, floor + 3), z, 'mud_bricks')
        if up and up <= 8:
            for a in range(-2, 3):
                k.set(x + a, Y + up, z, 'mud_brick_stairs[facing=south]').set(x + a, Y + up - 1, z, 'mud_bricks')
        elif not up:
            for a in range(-2, 3):
                k.set(x + a, Y, z, PAVING)
    front = Local(k, x, m + 12, 'north', Y)
    for h in range(1, 6):
        for a in (-3, 3):
            front.set(a, h, 0, 'mud_bricks')
    for a in range(-2, 3):
        front.set(a, 5 if abs(a) == 2 else 6, 0, 'mud_bricks')
    for z in (m + 14, m + 18):
        k.set(x, Y + 5 + max(0, z - (m + 17)), z, 'lantern[hanging=true]')
    # The gate on the plain: two posts, a tiled roof and a doorstep.
    z = m + 27
    for s in (-3, 3):
        k.fill(x + s, L + 1, z, x + s, L + 5, z, 'mud_bricks').fill(x + s, L + 1, z - 1, x + s, L + 5, z - 1, 'mud_bricks')
        k.fill(x + s, L + 1, m + 21, x + s, L + 1, z - 2, 'mud_brick_wall')
    k.fill(x - 3, L + 5, z - 1, x + 3, L + 5, z, 'stripped_spruce_log[axis=x]').fill(x - 2, L, z - 1, x + 2, L, z + 2, PAVING)
    k.gable(x - 3, z - 2, x + 3, z + 1, L + 6, 'deepslate_tile_stairs', 'mud_bricks', axis='x', over=1)
    k.set(x - 1, L + 4, z, 'lantern[hanging=true]').set(x + 1, L + 4, z, 'lantern[hanging=true]')
    k.path([(x, z + 1), (x, z + 6)], 3, TREAD, L)
    return k


H_TOP = 41


def under_the_well(k, m, Y):
    """Where the bucket goes: a round hole nine deep with somebody at the bottom of it, and the ranks behind him. It goes on to the back of the pantry they were making larger."""
    for y in range(1, 9):
        r = 5.4 if y < 6 else 4.4 if y < 7 else 3
        for x in range(m - 6, m + 7):
            for z in range(m - 6, m + 7):
                if math.hypot(x - m, z - m) <= r + 0.5 * math.sin(x * 1.7 + z * 1.1 + y):
                    k.set(x, y, z, 'air')
    for x in range(m - 5, m + 6):
        for z in range(m - 5, m + 6):
            if math.hypot(x - m, z - m) <= 5.6:
                k.set(x, 0, z, {RAMMED: 3, OLD: 1, 'mud': 1})
    archer(k, m, 1, m, SOUTH)
    for y in range(8, Y + 1):
        for x in range(m - 2, m + 3):
            for z in range(m - 2, m + 3):
                k.set(x, y, z, 'air' if max(abs(x - m), abs(z - m)) < 2 else 'mud_bricks')
    for y in range(1, Y + 2):
        k.set(m + 1, y, m - 2, 'mud_bricks').set(m + 1, y, m - 1, 'ladder[facing=south]')
    # The passage south, and the ones they did not mean to find.
    for z in range(m + 4, m + 27):
        half = 1 if z < m + 9 else 4
        for x in range(m - half, m + half + 1):
            for y in range(1, 5 if half == 1 else 9 if abs(x - m) < 4 else 8):
                k.set(x, y, z, 'air')
            k.set(x, 0, z, {RAMMED: 3, OLD: 1, LOESS: 1})
    for x, z in ((m - 3, m + 12), (m + 3, m + 12), (m - 3, m + 19), (m + 3, m + 19)):
        archer(k, x, 1, z, NORTH, felt=False)
    for z in (m + 10, m + 16, m + 22):
        for s in (-4, 4):
            k.fill(m + s, 1, z, m + s, 7, z, LOG + '[axis=y]')
        k.fill(m - 4, 8, z, m + 4, 8, z, 'stripped_spruce_log[axis=x]')
        k.set(m, 7, z, 'lantern[hanging=true]')
    k.loot(m - 3, 1, m + 24, 'east', 'ranks_sunken_yard')
    # A stair of beaten earth from there to the back of the store room.
    for i in range(11):
        x = m + 1 + i
        k.air(x, i + 2, m + 24, x, min(i + 6, 17), m + 26)
        k.set(x, i + 1, m + 24, 'mud_brick_stairs[facing=east]').set(x, i + 1, m + 25, 'mud_brick_stairs[facing=east]').set(x, i + 1, m + 26, 'mud_brick_stairs[facing=east]')
    k.air(m + 12, Y + 1, m + 21, m + 13, Y + 4, m + 26)
    k.fill(m + 12, Y, m + 21, m + 13, Y, m + 26, RAMMED)
    k.air(m + 8, Y + 1, m + 20, m + 11, Y + 3, m + 22).fill(m + 8, Y, m + 20, m + 11, Y, m + 22, RAMMED)
    k.set(m + 12, Y + 1, m + 21, LOESS).set(m + 9, Y + 1, m + 20, OLD)
    k.set(m + 13, Y + 1, m + 26, 'mud_brick_wall').set(m + 13, Y + 2, m + 26, 'lantern')
    return k


def yard_life(k, m, L, Y):
    """The well head, the tree, the smoke and what was going on that day."""
    y = Y + 1
    for x in range(m - 2, m + 3):
        for z in range(m - 2, m + 3):
            if max(abs(x - m), abs(z - m)) == 2 and not (z == m + 2 and abs(x - m) < 1):
                k.set(x, y, z, 'mud_brick_wall' if (x + z) % 2 else 'mud_bricks')
    k.set(m + 1, y, m - 2, 'mud_bricks')
    for x in (m - 2, m + 2):
        k.fill(x, y, m, x, y + 3, m, POST)
    k.fill(m - 2, y + 3, m, m + 2, y + 3, m, 'stripped_spruce_log[axis=x]').set(m + 3, y + 3, m, 'grindstone[face=wall,facing=east]')
    k.gable(m - 2, m - 2, m + 2, m + 2, y + 4, 'deepslate_tile_stairs', 'spruce_planks', axis='x', over=0)
    k.fill(m, y - 1, m, m, y + 2, m, 'iron_chain[axis=y]').set(m, y - 2, m, 'cauldron')
    k.note(m - 3, y, m + 3, 'Digging', '3 metres. Yellow. 5 metres. Brown. 7 metres. Yellow again.', '9 metres. A man.', 'He looked up. We have stopped digging.', facing='south')
    # The tree stands in the corner of the yard and its head is over the plain.
    trunk = [(m - 7, y, m + 6), (m - 6.4, y + 6, m + 5), (m - 4, y + 11, m + 3.4), (m - 2, y + 15, m + 2)]
    for a, b, r0, r1 in ((trunk[0], trunk[1], 1.5, 1.2), (trunk[1], trunk[2], 1.2, 1.0), (trunk[2], trunk[3], 1.0, 0.7)):
        for x in range(m - 11, m + 3):
            for yy in range(y, y + 18):
                for z in range(m - 2, m + 10):
                    if capsule((x, yy, z), a, b, r0, r1) <= 0:
                        k.set(x, yy, z, 'dark_oak_wood')
    tops = [(-12, 14, 6, 4), (-7, 17.5, 10, 4.2), (0, 16, 10, 3.8), (-8, 19.5, 2, 4.8), (-2, 21.5, 4, 5), (4.5, 18, 4, 4.2), (2, 19, -3, 4.2), (-13, 16.5, -2, 3.6), (-6, 17.5, -6, 3.8)]
    for a, b, d, r in tops:
        k.line(trunk[2], (m + a, y + b, m + d), 'dark_oak_wood')
    for a, b, d, r in tops:
        for x in range(int(m + a - r) - 1, int(m + a + r) + 2):
            for yy in range(int(y + b - r) - 1, int(y + b + r) + 2):
                for z in range(int(m + d - r) - 1, int(m + d + r) + 2):
                    if math.sqrt((x - m - a) ** 2 + ((yy - y - b) * 1.35) ** 2 + (z - m - d) ** 2) + k.rng.random() * 1.1 < r + 0.4:
                        k.soft(x, yy, z, 'acacia_leaves[persistent=true]')
    for (x, yy, z), role in sorted(k.b.grid.items()):
        if role != 'air' and k.get(x, yy, z) == 'acacia_leaves' and k.empty(x, yy - 1, z) and k.rng.random() < 0.16:
            k.set(x, yy, z, 'orange_wool')
    # A kite somebody let go of, with its tail over the leaves.
    for i in range(-3, 4):
        for j in range(-3, 4):
            if abs(i) + abs(j) < 4:
                k.set(m + 2 + i, y + 26 + j, m - 1 - (j + 3) // 3, 'spruce_planks' if i == 0 else 'red_wool' if i * (j + 0.5) > 0 else 'yellow_wool')
    for i, (a, b) in enumerate(((0, 0), (1, 0), (2, -1), (3, -1), (4, -2), (5, -2), (6, -1))):
        k.set(m + 2 + a, y + 22 + b, m - 1, 'red_wool' if i % 2 else 'yellow_wool')
    # Under it a table for four with three cups, and a millstone that somebody walked round.
    k.fill(m - 9, Y, m + 4, m - 5, Y, m + 8, {'grass_block': 2, RAMMED: 1})
    k.table(m - 4, y, m + 7, 2, 2, 'spruce').set(m - 4, y + 1, m + 7, 'flower_pot').set(m - 3, y + 1, m + 8, 'white_carpet').set(m - 5, y, m + 7, 'spruce_stairs[facing=west]').set(m - 2, y, m + 8, 'spruce_stairs[facing=east]')
    k.disc(m + 7, Y, m + 6, 2, PAVING).set(m + 7, y, m + 6, 'smooth_stone').set(m + 7, y + 1, m + 6, 'grindstone[face=floor,facing=north]').set(m + 8, y + 1, m + 6, 'spruce_fence').set(m + 9, y + 1, m + 6, 'spruce_fence')
    # Felt on its lines.
    for z in (m - 9, m - 6):
        for x in range(m + 4, m + 10):
            k.set(x, y, z, 'spruce_fence').set(x, y + 1, z, 'green_carpet')
    k.fill(m - 9, Y, m - 8, m - 6, Y, m - 5, 'farmland[moisture=7]')
    for x in range(m - 9, m - 5):
        for z in range(m - 8, m - 4):
            k.set(x, y, z, 'wheat[age=%d]' % (4 + (x + z) % 4) if x % 2 else 'carrots[age=6]')
    # Smoke out of the ground, a stack to every room with a stove in it.
    for x, z, h in ((m - 10, m - 19, 5), (m - 2, m - 19, 6), (m - 20, m + 2, 4), (m + 20, m + 9, 4)):
        k.fill(x, L - 3, z, x, L + h, z, 'mud_bricks').fill(x, L + 1, z, x + 1, L + 2, z + 1, 'mud_bricks')
        k.set(x, L + h + 1, z, 'campfire[lit=true]').set(x + 1, L + 3, z, 'mud_brick_slab[type=bottom]').set(x + 1, L + 3, z + 1, 'mud_brick_slab[type=bottom]').set(x, L + 3, z + 1, 'mud_brick_slab[type=bottom]')
    # On the plain: the earth that came out of the well with bits of colour in it, a rick, and the floor they thresh on.
    for i in range(9):
        k.disc(50 - i % 2, L + 1 + i // 2, 49, 4.6 - i * 0.5, {LOESS: 4, OLD: 3, 'red_terracotta': 1}) if i % 2 == 0 else None
    for y1, r in ((1, 3), (2, 3), (3, 2), (4, 1)):
        k.disc(9, L + y1, 14, r, 'hay_block[axis=y]')
    k.disc(48, L, 13, 5, {RAMMED: 3, 'packed_mud': 2}).fill(47, L + 1, 13, 49, L + 1, 13, 'smooth_stone_slab[type=bottom]')
    k.scatter(44, 9, 53, 18, L + 1, ['short_dry_grass'], 0.05, (RAMMED.split(':')[1],))
    k.scatter(0, 0, k.size[0] - 1, k.size[2] - 1, L + 1, ['short_dry_grass', 'short_dry_grass', 'bush'], 0.04, (LOESS.split(':')[1],))
    return k


# the leaning house

GLYPHS = {'S': ('.####', '#....', '.###.', '....#', '####.'), 'O': ('.###.', '#...#', '#...#', '#...#', '.###.'), 'U': ('#...#', '#...#', '#...#', '#...#', '.###.'), 'P': ('####.', '#...#', '####.', '#....', '#....'),
          'M': ('#...#', '##.##', '#.#.#', '#...#', '#...#'), 'A': ('.###.', '#...#', '#####', '#...#', '#...#'), 'R': ('####.', '#...#', '####.', '#..#.', '#...#'), 'E': ('#####', '#....', '###..', '#....', '#####')}
PAGES = {'smooth_sandstone': 4, 'birch_planks': 3, 'bone_block[axis=x]': 1}
GOLD = 'gold_block'
HIM = ('......KK.....', '.....KKKK....', '.....RRRR....', '....KKKKKK...', '....KSSSSK...', '....SKSSKS...', '....SSSSSS...', '.....SKKS....', '...GGGGGGGG..', '..RRRRRRRRRR.', '.RRPRRPRRPRRR', '.RR.RRRRRR.RR',
       '.SSRRRRRRRRRR', '.SSPRRPRRPRR.', '..PPPPPPPPPP.', '..GGGG.PPGGG.', '..GGGG...GGGG', '..KKKK...GGGG', '..KKKK..KKKKK')


class Book:
    """A book as high as a house that stands on its foot and leans deg degrees to the east. px is where the lower corner of its east cover stands on the ground, thick how thick it is between
    the outsides of its covers and high how long it is. Its back, with the title on it, looks south at z1 and the edge of its pages north at z0."""

    def __init__(self, k, px, deg, thick, high, z0, z1, cloth, title):
        self.k, self.px, self.thick, self.high, self.z0, self.z1 = k, px, thick, high, z0, z1
        self.s, self.c = math.sin(math.radians(deg)), math.cos(math.radians(deg))
        letters = {}
        tall = len(title) * 6 - 1
        low = int((high + 5 - tall) / 2)
        for n, sign in enumerate(title):
            for r, row in enumerate(GLYPHS[sign]):
                for i, ch in enumerate(row):
                    if ch == '#':
                        letters[i, low + tall - 1 - n * 6 - r] = True
        for x in range(int(px - thick * self.c) - 2, int(px + high * self.s) + 3):
            for y in range(1, int(high * self.c + thick * self.s) + 3):
                u, v = self.local(x, y)
                if not (-thick <= u <= 0 and 0 <= v <= high):
                    continue
                cover = u > -1.45 or u < 1.45 - thick
                outside = u > -0.75 or u < 0.75 - thick
                for z in range(z0, z1 + 1):
                    if cover or z >= z1 - 1:
                        block = cloth
                        if outside and (2 <= v < 3 or high - 3 < v <= high - 2 or z in (z0 + 2, z1 - 3)) and 2 <= v <= high - 2 and z0 + 2 <= z <= z1 - 3:
                            block = GOLD if (v < 4.4 or v > high - 4.4) and (z < z0 + 5 or z > z1 - 6) else 'yellow_terracotta'
                        if z >= z1 - 1 and not cover:
                            i = math.floor(u + thick / 2 + 2.5)
                            if letters.get((i, math.floor(v))):
                                block = 'yellow_stained_glass'
                        k.set(x, y, z, block)
                    elif 1 <= v <= high - 1 and z > z0:
                        k.set(x, y, z, 'air' if 2.5 <= v <= high - 2.5 and z > z0 + 2 else PAGES)
                for band in (4.2, high - 2.6):
                    if abs(v - band) < 0.6:
                        k.set(x, y, z1 + 1, cloth if cover else GOLD if abs(u + thick / 2) < 1 else 'yellow_terracotta')

    def local(self, x, y):
        """How far east of the inside of its own frame a place is, measured from the east cover, and how far up along the cover."""
        dx, dy = x - self.px, y - 0.5
        return dx * self.c - dy * self.s, dx * self.s + dy * self.c

    def span(self, y):
        """The first and the last free column at a height."""
        free = [x for x in range(int(self.px - self.thick) - 1, int(self.px + self.high * self.s) + 2) if 1.45 - self.thick <= self.local(x, y)[0] <= -1.45 and 2.5 <= self.local(x, y)[1] <= self.high - 2.5]
        return free[0], free[-1]

    def floors(self, courses, stairs='spruce_stairs'):
        """Level floors in a house that is not, with a flight from each to the next along the edge of the pages."""
        k, z0, z1 = self.k, self.z0, self.z1
        for y in courses:
            for x in range(int(self.px - self.thick) - 1, int(self.px + self.high * self.s) + 2):
                u, v = self.local(x, y)
                if 1.0 - self.thick <= u <= -1.0 and v <= self.high - 2:
                    k.fill(x, y, z0 + 3, x, y, z1 - 2, DECK)
                    if y == courses[0]:
                        for j in range(1, y):
                            if k.empty(x, j, z0 + 4):
                                k.fill(x, j, z0 + 3, x, j, z1 - 2, PAGES)
        for y, up in zip(courses, courses[1:]):
            x = max(self.span(up + 1)[0], self.span(y + 1)[0])
            n = up - y
            k.flight(x, y + 1, z0 + 3 + n, 'north', n, 2, stairs, head=4)
            for z in range(z0 + 5, z0 + 4 + n):
                if k.empty(x + 2, up + 1, z) and not k.empty(x + 2, up, z):
                    k.set(x + 2, up + 1, z, 'spruce_fence')
        return self

    def hole(self, side, y, z, wide=3, high=3, glass='glass'):
        """A window in one of its covers. side is west or east."""
        for x in range(int(self.px - self.thick) - 2, int(self.px + self.high * self.s) + 3):
            for j in range(high):
                u, v = self.local(x, y + j)
                if (-0.1 - self.thick <= u < 1.6 - self.thick) if side == 'west' else (-1.6 < u <= 0.1):
                    out = u < 0.7 - self.thick if side == 'west' else u > -0.7
                    for i in range(wide):
                        self.k.set(x, y + j, z + i, 'air' if glass is None else glass if out else 'air')
        return self


def leaning_house(c):
    W, H, D = 68, 42, 56
    k = Potter(c.build('ranks_leaning_house', (W, H, D), 'some of the books came through with him, off the same shelf, and they came through as big as he is. There was nothing to hold up the end. They have been leaning on each other ever since, '
                       'with six of the army put at the last one because a bookend was asked for. People live in SOUP, MAPS and ROPE. The one on the ground has nothing in it but him. The small one is shut'), grain=(2.6, 1.5))
    k.ground({LOESS: 7, 'coarse_dirt': 1, RAMMED: 1}, edge=6)
    z0, z1 = 4, 24
    soup = Book(k, 54, 0, 10, 31, z0, z1, {'green_terracotta': 6, 'green_concrete': 1}, 'SOUP')
    maps = Book(k, 40, 7, 11, 37, z0, z1, {'purple_terracotta': 6, 'crimson_planks': 1}, 'MAPS')
    rope = Book(k, 24, 16, 9.4, 34, z0, z1, {'red_terracotta': 6, 'mangrove_planks': 1}, 'ROPE')
    soup.floors((2, 8, 14, 20), 'birch_stairs')
    maps.floors((3, 9, 15, 21, 27))
    rope.floors((4, 10, 16, 22))
    # Ways in through the backs, up a stoop, and ways from book to book where the covers meet.
    for book, x, floor in ((soup, 49, 2), (maps, 34, 3), (rope, 20, 4)):
        k.air(x, floor + 1, z1 - 1, x + 1, floor + 3, z1 + 1)
        for i in range(2):
            k.set(x + i, floor, z1, DECK).set(x + i, floor, z1 - 1, DECK)
        k.door(x, floor + 1, z1 - 1, 'south', 'spruce_door', double=True)
        for i in range(floor):
            k.fill(x - 1, floor - i, z1 + 1 + i, x + 2, floor - i, z1 + 1 + i, 'birch_stairs[facing=north]')
            for j in range(1, floor - i):
                k.fill(x - 1, j, z1 + 1 + i, x + 2, j, z1 + 1 + i, PAGES)
        k.fill(x - 1, floor + 5, z1 + 1, x + 2, floor + 5, z1 + 1, 'waxed_cut_copper_slab[type=bottom]').set(x + 2, floor + 4, z1 + 1, 'air')
        k.set(x - 1, floor + 4, z1 + 1, 'lantern[hanging=true]').set(x + 2, floor + 4, z1 + 1, 'lantern[hanging=true]')
    for x in range(41, 47):
        k.air(x, 22, 15, x, 24, 16).fill(x, 21 if x < 44 else 20, 15, x, 21 if x < 44 else 20, 16, DECK)
    k.fill(44, 21, 15, 44, 21, 16, 'spruce_stairs[facing=west]')
    for x in range(27, 35):
        k.air(x, 23, 15, x, 25, 16).fill(x, 22 if x < 32 else 21, 15, x, 22 if x < 32 else 21, 16, DECK)
    k.fill(32, 22, 15, 32, 22, 16, 'spruce_stairs[facing=west]')
    # Windows where a cover shows.
    for y in (4, 10, 16, 22):
        for z in (8, 17) if y < 20 else (8, 13, 18):
            soup.hole('east', y, z)
    for y in (6, 12, 18, 24):
        for z in (7, 16):
            rope.hole('west', y, z)
    for z in (8, 17):
        maps.hole('east', 33, z, 3, 2).hole('west', 33, z, 3, 2)

    soup_rooms(k, soup)
    maps_rooms(k, maps)
    rope_rooms(k, rope)
    open_book(k, 35, 28, 51)
    shut_book(k)
    book_ends(k)
    k.path([(35, 55), (35, 52)], 3, TREAD).path([(50, 28), (52, 40), (51, 52), (36, 54)], 2, TREAD).path([(20, 29), (17, 34), (15, 46), (30, 54)], 2, TREAD)
    k.scatter(0, 0, W - 1, D - 1, 1, ['short_dry_grass', 'short_dry_grass', 'bush'], 0.04, (LOESS.split(':')[1], 'coarse_dirt'))
    return finish(k)


def room_of(k, book, y):
    """Puts things into a room of a book by how far they are from its west wall, or from its east wall when that is a negative number, and by how far north of the back they stand."""
    lo, hi = book.span(y + 1)

    def put(a, h, b, block):
        x = lo + a if a >= 0 else hi + 1 + a
        z = book.z1 - 2 - b
        if k.empty(x, y + h, z) and book.local(x, y + h)[0] > 1.2 - book.thick and book.local(x, y + h)[0] < -1.2:
            k.set(x, y + h, z, block)
        return put
    return put, lo, hi


def soup_rooms(k, book):
    put, lo, hi = room_of(k, book, 2)
    # The kitchen, with a pot on that somebody only stepped away from.
    for b, block in enumerate(('smoker[facing=west,lit=true]', 'furnace[facing=west,lit=true]', 'water_cauldron[level=3]', 'barrel[facing=west]', 'crafting_table')):
        put(-1, 1, b + 1, block)
    put(-1, 2, 4, 'decorated_pot')(-1, 2, 5, 'flower_pot')(0, 1, 5, 'barrel[facing=up]')(0, 1, 6, 'barrel[facing=up]')(0, 2, 6, 'cake[bites=0]')(0, 1, 7, 'composter')(3, 5, 4, 'lantern[hanging=true]')(0, 1, 1, 'spruce_slab[type=top]')(0, 1, 2, 'spruce_slab[type=top]')(0, 2, 1, 'orange_wool')
    # The long table. Eight places, eight bowls, all of them soup.
    put, lo, hi = room_of(k, book, 8)
    for b in range(1, 7):
        put(2, 1, b, 'spruce_slab[type=top]')(3, 1, b, 'spruce_slab[type=top]')(1, 1, b, 'spruce_stairs[facing=west]')(4, 1, b, 'spruce_stairs[facing=east]')
        put(2 + b % 2, 2, b, 'white_carpet' if b % 3 else 'candle[candles=3,lit=true]')
    put(6, 1, 3, 'barrel[facing=west]')(6, 1, 4, 'barrel[facing=west]')(3, 5, 4, 'lantern[hanging=true]')
    # Stock.
    put, lo, hi = room_of(k, book, 14)
    for a in (0, -1):
        for b in range(1, 7):
            for h in (1, 2, 3):
                put(a, h, b, ('barrel[facing=%s]' % ('east' if a == 0 else 'west'), 'hay_block', 'decorated_pot', 'spruce_planks')[(b * 5 + h * 3 + a) % 4] if h < 3 else 'spruce_slab[type=bottom]')
    put(3, 5, 4, 'lantern[hanging=true]')(3, 1, 1, 'composter')
    # Where the cook sleeps, under the last page.
    put, lo, hi = room_of(k, book, 20)
    k.bed(hi - 1, 21, book.z1 - 4, 'south', 'white')
    put(-1, 1, 0, 'barrel[facing=up]')(-1, 2, 0, 'candle[candles=1,lit=true]')(0, 1, 2, 'bookshelf')(0, 1, 3, 'bookshelf')(0, 2, 2, 'bookshelf')(0, 2, 3, 'flower_pot')(3, 1, 0, 'spruce_slab[type=top]')(3, 1, 1, 'spruce_stairs[facing=north]')
    k.loot(lo, 21, book.z1 - 2, 'north', 'ranks_leaning_house')
    k.set(lo + 3, 25, book.z1 - 6, 'iron_chain[axis=y]').set(lo + 3, 26, book.z1 - 6, 'iron_chain[axis=y]').set(lo + 3, 27, book.z1 - 6, 'iron_chain[axis=y]').set(lo + 3, 24, book.z1 - 6, 'lantern[hanging=true]')


def maps_rooms(k, book):
    # The hall: boots, coats and the only map with this house on it.
    put, lo, hi = room_of(k, book, 3)
    put(0, 1, 2, 'cartography_table')(0, 1, 3, 'cartography_table')(0, 2, 3, 'candle[candles=2,lit=true]')(-1, 1, 1, 'barrel[facing=west]')(-1, 1, 2, 'spruce_stairs[facing=east]')(-1, 1, 3, 'spruce_stairs[facing=east]')(-1, 1, 5, 'decorated_pot')(3, 5, 4, 'lantern[hanging=true]')
    for b in range(2, 6):
        for a in (3, 4):
            put(a, 1, b, 'purple_carpet')
    k.note(hi, 4, book.z1 - 6, 'Catalogue', 'Five came through with him. They came through at his size. SOUP. MAPS. ROPE. One with nothing in it but him. One that is shut.',
           'There is one page to a floor. We have read SOUP twice. It is mostly onions.', 'ROPE leans on MAPS. MAPS leans on SOUP. SOUP is what is holding everything up and nobody is to move the stove.', facing='west')
    # A globe, as well as anybody remembers it.
    put, lo, hi = room_of(k, book, 9)
    cx, cz = (lo + hi) // 2 + 1, book.z1 - 6
    for x in range(cx - 2, cx + 3):
        for y in range(11, 16):
            for z in range(cz - 2, cz + 3):
                if math.dist((x, y, z), (cx, 13, cz)) < 2.4 and k.empty(x, y, z):
                    k.set(x, y, z, 'blue_wool' if math.sin(x * 1.9 + y) + math.sin(z * 1.3 - y * 0.7) > -0.3 else 'lime_wool')
    k.set(cx, 10, cz, 'spruce_fence').set(cx, 15, cz, 'waxed_cut_copper_slab[type=bottom]')
    put(0, 1, 1, 'bookshelf')(0, 1, 2, 'bookshelf')(0, 2, 1, 'bookshelf')(0, 2, 2, 'chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_3_occupied=true]')(0, 3, 1, 'bookshelf')(-1, 1, 1, 'spruce_stairs[facing=east]')
    # The office.
    put, lo, hi = room_of(k, book, 15)
    for b in (1, 2, 3):
        put(-1, 1, b, 'dark_oak_slab[type=top]')
    put(-1, 2, 1, 'flower_pot')(-1, 2, 2, 'white_carpet')(-1, 2, 3, 'candle[candles=2,lit=true]')(-2, 1, 2, 'dark_oak_stairs[facing=west]')(0, 1, 1, 'bookshelf')(0, 1, 2, 'bookshelf')(0, 1, 3, 'loom[facing=east]')(0, 2, 1, 'bookshelf')(0, 2, 2, 'bookshelf')(3, 5, 4, 'lantern[hanging=true]')
    put(0, 1, 5, 'cartography_table')(0, 1, 6, 'barrel[facing=east]')
    # Bunks, set level with wedges under them.
    put, lo, hi = room_of(k, book, 21)
    k.bed(lo, 22, book.z1 - 4, 'south', 'purple').bed(hi, 22, book.z1 - 4, 'south', 'purple')
    put(0, 1, 3, 'barrel[facing=up]')(0, 2, 3, 'candle[candles=1,lit=true]')(-1, 1, 3, 'barrel[facing=up]')(3, 1, 0, 'spruce_slab[type=top]')(3, 5, 5, 'lantern[hanging=true]')
    # The top page: a window each way and something to draw on.
    put, lo, hi = room_of(k, book, 27)
    put(3, 1, 2, 'spruce_slab[type=top]')(4, 1, 2, 'spruce_slab[type=top]')(3, 2, 2, 'white_carpet')(4, 2, 2, 'flower_pot')(3, 1, 3, 'spruce_stairs[facing=north]')(-1, 1, 0, 'barrel[facing=north]')(0, 1, 0, 'cartography_table')(0, 1, 1, 'bookshelf')
    k.loot(hi, 28, book.z1 - 3, 'west', 'ranks_leaning_house')
    k.note(lo + 1, 28, book.z1 - 2, 'The Whole Country', 'I have drawn it from up here. It is him, eight apart, as far as the paper goes.', 'I ran out of paper before I ran out of him.', facing='north')


def rope_rooms(k, book):
    # Everything that was not tied down is along the east wall.
    put, lo, hi = room_of(k, book, 4)
    for a, h, b, block in ((-1, 1, 1, 'barrel[facing=up]'), (-1, 1, 2, 'spruce_stairs[facing=east]'), (-1, 2, 1, 'barrel[facing=west]'), (-1, 1, 3, 'crafting_table'), (-2, 1, 2, 'spruce_slab[type=bottom]'), (-1, 1, 4, 'decorated_pot'), (-1, 1, 5, 'loom[facing=west]'), (-1, 2, 3, 'spruce_stairs[facing=south]'),
                           (-2, 1, 4, 'barrel[facing=east]'), (-1, 1, 6, 'composter')):
        put(a, h, b, block)
    k.note(lo, 5, book.z1 - 5, 'House Rules', 'If it rolls, it lives by the east wall. If it does not roll yet, wait.', 'Tie yourself in before you sleep. There is a chapter on it.', facing='east')
    # Rope, by the coil.
    put, lo, hi = room_of(k, book, 10)
    for b in (1, 3, 5):
        for h in range(1, 4 - b // 3):
            put(-1, h, b, 'hay_block[axis=x]')(-1, h, b + 1, 'hay_block[axis=x]')
    put(0, 1, 2, 'spruce_fence')(0, 2, 2, 'iron_chain[axis=y]')(0, 1, 4, 'spruce_fence')(0, 2, 4, 'iron_chain[axis=y]')(2, 5, 4, 'lantern[hanging=true]')
    # Beds with their feet nailed down.
    put, lo, hi = room_of(k, book, 16)
    k.bed(hi, 17, book.z1 - 4, 'south', 'red').bed(hi, 17, book.z1 - 7, 'south', 'red')
    put(0, 1, 2, 'barrel[facing=up]')(0, 2, 2, 'candle[candles=2,lit=true]')(0, 1, 4, 'barrel[facing=up]')(2, 5, 4, 'lantern[hanging=true]')
    # The plumb line. It hangs straight and the house does not, and there is a mark on the floor for every month.
    put, lo, hi = room_of(k, book, 22)
    x, z = hi - 1, book.z1 - 6
    top = next((y for y in range(24, 36) if not k.empty(x, y, z)), 30)
    k.fill(x, 25, z, x, top - 1, z, 'iron_chain[axis=y]').set(x, 24, z, 'waxed_cut_copper').set(x, 23, z, 'pointed_dripstone[vertical_direction=down,thickness=tip]')
    for i, colour in enumerate(('white', 'white', 'yellow', 'orange', 'red')):
        if lo <= hi - 1 - i:
            k.set(hi - i, 22, z, colour + '_concrete')
    k.loot(lo, 23, book.z1 - 3, 'east', 'ranks_leaning_house', 'barrel')
    k.note(lo + 1, 23, book.z1 - 2, 'The Line', 'The line hangs where it hangs. It is the floor that goes. White, white, yellow, orange, red.', 'A finger a month. When it is past red we are to go down and stand in the yard.', 'It has been past red since the spring. We go down on Sundays.', facing='north')


def open_book(k, gx, z0, z1):
    """The one that has nothing in it but him, open on its back in the yard with the ribbon still in it. gx is its fold."""
    rise = (1, 2, 3, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2)
    for x in range(gx - 16, gx + 17):
        i = abs(x - gx)
        for z in range(z0, z1 + 1):
            k.set(x, 0, z, RAMMED)
            if i > 14 or z in (z0, z1):
                k.set(x, 1, z, 'black_terracotta' if i % 16 and z not in (z0, z1) or (i + z) % 4 else 'waxed_cut_copper')
                continue
            for y in range(1, rise[i] + 1):
                k.set(x, y, z, 'red_wool' if i == 0 else PAGES if y < rise[i] else 'smooth_quartz')
    for z in range(z1, z1 + 3):
        k.set(gx, 0 if z > z1 else 1, z, 'red_wool')
    # The left page is about him. The words were set by somebody who had never seen any.
    for r, z in enumerate(range(z0 + 3, z1 - 1, 2)):
        for i in range(3, 14):
            if (r * 7 + i * 5) % 9 > 1 and not (r in (3, 7) and i > 8) and not (r == 0 and not 5 < i < 11):
                k.set(gx - i, rise[i], z, 'gray_concrete' if r else 'black_concrete')
    # The right page is him.
    ink = {'K': 'black_concrete', 'R': 'red_concrete', 'G': 'green_concrete', 'P': 'purple_concrete', 'S': 'white_terracotta'}
    for r, row in enumerate(HIM):
        for i, ch in enumerate(row):
            if ch != '.':
                k.set(gx + 2 + i, rise[2 + i], z0 + 2 + r, ink[ch])
    return k


def shut_book(k):
    """A small fat one with a strap round it. There is a hole in the pages at the back, about the size of somebody."""
    x0, x1, y1, z0, z1 = 1, 13, 7, 7, 24
    hide = {'black_terracotta': 5, 'black_concrete': 1}
    k.fill(x0, 0, z0, x1, 0, z1, RAMMED).fill(x0, 1, z0, x1, 1, z1, hide).fill(x0, y1, z0, x1, y1, z1, hide).fill(x1 - 1, 1, z0, x1, y1, z1, hide)
    k.fill(x0 + 1, 2, z0 + 1, x1 - 2, y1 - 1, z1 - 1, PAGES)
    k.air(x0 + 3, 2, z0 + 4, x1 - 3, y1 - 1, z1 - 4)
    for z in (z0 + 4, z1 - 4):
        k.fill(x0, y1 + 1, z, x1, y1 + 1, z, 'iron_trapdoor[half=bottom,open=false]').fill(x0, 1, z, x0, y1, z, 'polished_deepslate')
    k.fill(x0, 3, z0 + 8, x0, 5, z0 + 9, GOLD).set(x0, 4, z0 + 8, 'black_concrete')
    for x, z in ((x0, z0), (x0, z1), (x1, z0), (x1, z1)):
        k.set(x, 1, z, GOLD).set(x, y1, z, GOLD)
    k.air(x0 + 6, 2, z0, x0 + 6, 3, z0 + 4).set(x0 + 6, 1, z0 - 1, 'birch_slab[type=bottom]')
    k.bed(x1 - 3, 2, z1 - 6, 'south', 'gray').set(x1 - 3, 2, z1 - 7, 'barrel[facing=up]').set(x1 - 3, 3, z1 - 7, 'candle[candles=1,lit=true]')
    k.rug(x0 + 5, z0 + 8, x0 + 7, z0 + 10, 2, 'red', 'black')
    k.set(x0 + 3, 2, z0 + 6, 'bookshelf').set(x0 + 3, 2, z0 + 7, 'bookshelf').set(x0 + 3, 3, z0 + 6, 'bookshelf').set(x0 + 6, 5, z0 + 9, 'lantern[hanging=true]').set(x0 + 6, 6, z0 + 9, 'birch_planks')
    k.loot(x0 + 4, 2, z1 - 4, 'north', 'ranks_leaning_house')
    k.note(x0 + 7, 2, z1 - 4, 'The Shut One', 'I came in by the back. It is about us.', 'We are on page 40. We are asking for a bookend.', 'I have not read page 41. There are only 41.', facing='north')
    return k


def book_ends(k):
    """What holds up the end: props of spare beams, and six of the army with their backs to the cover."""
    for z in (10, 18):
        for (x, y), (a, b) in (((66, 1), (55, 25)), ((62, 1), (55, 13))):
            for i in range(41):
                t = i / 40
                for y2 in (0, 1):
                    k.soft(x + (a - x) * t, y + (b - y) * t + y2, z, 'stripped_spruce_wood')
        k.fill(55, 12, z - 1, 55, 14, z + 1, PLANK).fill(55, 24, z - 1, 55, 26, z + 1, PLANK).fill(61, 1, z - 1, 63, 1, z + 1, 'spruce_slab[type=bottom]').fill(65, 1, z - 1, 67, 1, z + 1, 'spruce_slab[type=bottom]')
        k.soft(62, 1, z, LOG + '[axis=x]')
    for x in (58, 64):
        for z in (6, 14, 22):
            archer(k, x, 1, z, EAST)
    k.note(57, 1, 27, 'Holding', 'We wrote and asked for a bookend. They sent six.', 'They are the right thing. They are the wrong size.', facing='south')
    k.set(58, 1, 27, 'barrel[facing=up]').set(58, 2, 27, 'lantern')
    k.fill(60, 1, 30, 65, 1, 32, 'stripped_spruce_log[axis=x]').fill(60, 2, 30, 65, 2, 31, 'stripped_spruce_log[axis=x]')
    persimmon(k, 60, 1, 43, 7, 3)
    k.disc(60, 0, 43, 3, {'grass_block': 4, LOESS: 1})
    return k


# the lookout

BOARD = {'oak_planks': 6, 'stripped_oak_wood': 2}
BAR = {PLANK: 6, 'stripped_spruce_wood': 2}
POSTS = 'stripped_dark_oak_wood'
OAK = 'stripped_oak_wood'
SHOE = 'polished_deepslate'


def lookout(c):
    W, H, D, cx, cz = 55, 52, 47, 27, 18
    k = Potter(c.build('ranks_lookout', (W, H, D), 'a builder\'s level as high as a church, set up on the top of the mound to see whether the mound is level. It is two legs, a bar and a line with a weight on it. The line hangs two blocks off '
                       'the mark. They live in the bar. From the top every head in the country can be seen, and all of them are looking up'), grain=(3.4, 0.9))
    mid = mid_at
    flat = lambda x, z: abs(x - cx) + abs(z - 23) <= 36 and abs(z - 23) <= 23  # noqa: E731
    for x in range(W):
        for z in range(D):
            a = max(abs(x - cx) / 27.5, abs(z - 23) / 23.5, (abs(x - cx) + abs(z - 23)) / 36.5) + 0.05 * math.sin(x * 0.7) * math.cos(z * 0.6)
            if flat(x, z) and a < 0.97:
                k.set(x, 0, z, {'grass_block': 5, LOESS: 2, 'coarse_dirt': 1} if a > 0.55 else {'grass_block': 3, LOESS: 3, 'packed_mud': 1})

    # the two legs. They are hollow, with a stair that goes to and fro across each of them as it leans in.
    for y in range(1, 46):
        for s in (-1, 1):
            m = cx + s * mid(y)
            for x in range(int(m - 6), int(m + 7)):
                off = abs(x - m)
                if off > 4.2:
                    continue
                if s * (x - cx) < 0 and mid(y) > 3:
                    continue
                for z in range(cz - 4, cz + 5):
                    edge, face = off > 3.1, abs(z - cz) == 4
                    if edge or face:
                        band = 'red_terracotta' if 4 <= y < 7 or 10 <= y < 13 else 'white_terracotta' if 7 <= y < 10 else None
                        k.set(x, y, z, SHOE if y < 4 or y in (15, 30) else band or (POSTS if edge and face else BOARD))
                        if face and off < 1.2 and y % 5 in (2, 3) and y > 13 and not 19 < y < 27 and y < 38:
                            k.set(x, y, z, 'oak_fence')
                    elif k.b.grid.get((x, y, z)) is None:
                        k.set(x, y, z, 'air')
                    if y == 1 and not (edge or face):
                        k.set(x, 0, z, DECK)
    for y in range(1, 4):
        for s in (-1, 1):
            m = cx + s * mid(y)
            for x in range(round(m) - 5, round(m) + 6):
                for z in (cz - 5, cz + 5):
                    k.set(x, y, z, SHOE if y < 3 else 'polished_deepslate_slab[type=bottom]') if 0 <= x < W else None

    # the bar, with its ends through the legs and pegged
    for x in range(cx - 20, cx + 21):
        a = abs(x - cx)
        for y in range(20, 27):
            for z in range(cz - 4, cz + 5):
                rim = y in (20, 26) or abs(z - cz) == 4 or a >= 19
                k.set(x, y, z, POSTS if rim and (y in (20, 26) and abs(z - cz) == 4 or a in (19, 20)) else BAR if rim else 'air')
    for s in (-1, 1):
        for z in range(cz - 6, cz + 7):
            k.set(cx + s * 19, 23, z, 'dark_oak_wood') if abs(z - cz) > 4 else None

    def stair(s, n):
        """One flight in a leg. They go to and fro, each a little nearer the middle than the last."""
        y = 5 * n
        x = round(cx + s * mid(y)) - s * 1
        lo = min(x, x - s)
        way = 'north' if n % 2 == 0 else 'south'
        z = cz + 2 if n % 2 == 0 else cz - 2
        k.flight(lo if way == 'north' else lo + 1, y + 1, z, way, 5, 2, 'oak_stairs', head=3)
        return k
    for s in (-1, 1):
        for n in range(8):
            # The floor a flight comes up to is laid first, so that the flight can cut its own way through it.
            y = 5 * (n + 1)
            for i in range(-4, 5):
                for j in range(-3, 4):
                    a = round(cx + s * mid(y)) + i
                    if k.empty(a, y, cz + j) and abs(a - cx - s * mid(y)) < 3.2:
                        k.set(a, y, cz + j, DECK)
        for n in range(8):
            stair(s, n)
        # The roof of the bar is a block higher than the landing the flight under it was made for.
        lo = round(cx + s * mid(20)) - (2 if s > 0 else -1)
        k.fill(lo, 26, cz - 3, lo + 1, 26, cz - 3, 'oak_stairs[facing=north]')
        # Where a stair cut into the outside of the leg it is boarded up again.
        for y in range(5, 38):
            m = cx + s * mid(y)
            for x in range(int(m - 6), int(m + 7)):
                if 3.1 < abs(x - m) <= 4.2 and not 19 < y < 27:
                    for z in range(cz - 3, cz + 4):
                        k.soft(x, y, z, BOARD)
    # The room at the top of both of them, and the lid.
    k.fill(cx - 5, 40, cz - 3, cx + 5, 40, cz + 3, DECK).air(cx - 4, 41, cz - 3, cx + 4, 44, cz + 3)
    for s in (-1, 1):
        x = round(cx + s * mid(35)) - s
        k.air(min(x, x - s), 40, cz - 1, max(x, x - s), 44, cz + 2)
        k.flight(min(x, x - s) + 1, 36, cz - 2, 'south', 5, 2, 'oak_stairs', head=3)
    k.fill(cx - 7, 45, cz - 5, cx + 7, 45, cz + 5, BAR).ring(cx - 7, 45, cz - 5, cx + 7, 45, cz + 5, POSTS)
    k.ring(cx - 7, 46, cz - 5, cx + 7, 46, cz + 5, 'oak_fence')
    k.ladder(cx + 4, cz - 3, 41, 45, 'south', OAK)
    k.set(cx + 4, 45, cz - 3, 'ladder[facing=south]')
    for x in (cx - 7, cx + 7):
        for z in (cz - 5, cz + 5):
            k.fill(x, 46, z, x, 48, z, OAK)
            k.set(x, 49, z, 'lantern')
    # The peg that holds the legs together, with a brass end to it.
    for z in (cz - 5, cz + 5):
        for x in range(cx - 3, cx + 4):
            for y in range(38, 45):
                d = math.hypot(x - cx, y - 41)
                if d < 3.3 and y < 45:
                    k.set(x, y, z, GOLD if d < 1.3 else 'dark_oak_wood')

    the_line(k, cx, cz)
    in_the_bar(k, cx, cz)
    mound_top(k, cx, cz)
    return finish(k)


def the_line(k, cx, cz):
    """The weight on its line and the table under it, and the marks on the bar that the line is read against."""
    lx, lz = cx - 2, cz + 7
    k.fill(lx, 43, cz + 4, lx, 43, lz, OAK).fill(lx, 44, cz + 4, lx, 44, lz - 1, OAK)
    k.fill(lx, 15, lz, lx, 42, lz, 'iron_chain[axis=y]')
    k.set(lx, 14, lz, 'waxed_cut_copper').disc(lx, 13, lz, 1, 'waxed_cut_copper')
    for y in range(5, 13):
        r = 3.4 if y > 10 else 3.4 * (y - 4.2) / 6.6
        k.disc(lx, y, lz, max(0.4, r), GOLD if y in (9, 12) else {'waxed_cut_copper': 4, 'waxed_copper_block': 2})
    k.set(lx, 4, lz, 'waxed_cut_copper').set(lx, 3, lz, 'lightning_rod[facing=down]')
    # Paper pasted on the bar, a stroke for every block and red for the middle.
    for x in range(cx - 9, cx + 10):
        for y in (21, 22):
            k.set(x, y, cz + 5, 'red_concrete' if x == cx else 'black_concrete' if (x - cx) % 3 == 0 and (y == 21 or (x - cx) % 9 == 0) else 'white_concrete')
    k.fill(cx - 10, 20, cz + 5, cx + 10, 20, cz + 5, 'oak_stairs[facing=north,half=top]')
    # The table, with the place where it should point and pegs for where it did.
    k.disc(cx, 1, lz, 5, 'smooth_stone_slab[type=bottom]').disc(cx, 1, lz, 4, 'smooth_stone')
    k.set(cx, 1, lz, 'red_concrete')
    for i, (a, b) in enumerate(((-1, 0), (-2, 0))):
        k.set(cx + a, 1, lz + b, 'chiseled_stone_bricks')
    for a in (-4, 4):
        k.set(cx + a, 1, lz, 'black_concrete')
    for b in (-4, 4):
        k.set(cx, 1, lz + b, 'black_concrete')
    return k


def in_the_bar(k, cx, cz):
    """Somebody lives in the bar: beds to the west, the count in the middle, supper to the east."""
    y = 21
    for x in range(cx - 10, cx + 11):
        k.set(x, 20, cz, DECK)
    for x in range(cx - 8, cx + 9, 4):
        for z in (cz - 4, cz + 4):
            k.fill(x, y + 2, z, x + 1, y + 3, z, 'glass_pane')
        if x + 1 < cx + 9:
            k.set(x, y + 1, cz - 5, 'oak_trapdoor[facing=north,half=top,open=false]').set(x + 1, y + 1, cz - 5, 'oak_trapdoor[facing=north,half=top,open=false]')
    k.bed(cx - 8, y, cz - 3, 'west', 'green').bed(cx - 5, y, cz - 3, 'west', 'red').bed(cx - 8, y, cz + 3, 'west', 'purple')
    k.set(cx - 7, y, cz - 3, 'barrel[facing=up]').set(cx - 7, y + 1, cz - 3, 'candle[candles=2,lit=true]').set(cx - 6, y, cz + 3, 'barrel[facing=up]')
    k.fill(cx - 3, y, cz - 3, cx + 2, y, cz - 3, 'spruce_slab[type=top]')
    for x in (cx - 3, cx, cx + 2):
        k.set(x, y + 1, cz - 3, 'lightning_rod[facing=north]')
    k.set(cx - 2, y + 1, cz - 3, 'white_carpet').set(cx + 1, y + 1, cz - 3, 'flower_pot').chair(cx - 2, y, cz - 2, 'north').chair(cx + 1, y, cz - 2, 'north')
    k.note(cx, y, cz + 3, 'The Count', 'From here you can do it in an afternoon. 18,700, and then somebody coughed and they all looked round.', '18,700 again. It is easier when it rains. They look at the rain.',
           'It is the same number every time as far as we get.', facing='north')
    k.stove(cx + 9, y, cz + 3, 'north').set(cx + 8, y, cz + 3, 'barrel[facing=north]').set(cx + 7, y, cz + 3, 'crafting_table').table(cx + 5, y, cz - 3, 3, 1, 'spruce').set(cx + 5, y + 1, cz - 3, 'white_carpet').set(cx + 7, y + 1, cz - 3, 'candle[candles=3,lit=true]')
    k.chair(cx + 5, y, cz - 2, 'north').chair(cx + 7, y, cz - 2, 'north')
    for x in (cx - 6, cx, cx + 6):
        k.set(x, y + 4, cz, 'lantern[hanging=true]')
    k.loot(cx + 6, y, cz + 3, 'north', 'ranks_lookout', 'barrel')
    # The top.
    k.loot(cx - 5, 41, cz, 'east', 'ranks_lookout')
    k.set(cx, 44, cz, 'lantern[hanging=true]').set(cx - 5, 41, cz + 2, 'barrel[facing=up]')
    k.note(cx, 46, cz - 4, 'From Up Here', 'Every head in the country is looking at you. They do it to whoever is up here.', 'Do not wave. We waved.', facing='south')
    k.set(cx - 2, 46, cz - 4, 'spruce_fence').set(cx - 2, 47, cz - 4, 'lightning_rod[facing=north]')
    return k


def mound_top(k, cx, cz):
    """The rest of the hill: doors into the feet, a stone on the back of a tortoise, and a seat."""
    for s, out in ((-1, 'west'), (1, 'east')):
        x = round(cx + s * mid_at(1))
        # In at the side of the foot, under the lean of it, out of the wind.
        k.air(x - s, 1, cz + 4, x - s, 3, cz + 5).air(x, 1, cz + 4, x, 3, cz + 5)
        k.set(x, 0, cz + 4, SHOE).set(x - s, 0, cz + 4, SHOE)
        k.fill(min(x, x - s), 4, cz + 5, max(x, x - s), 4, cz + 5, 'oak_slab[type=bottom]')
        k.door(min(x, x - s), 1, cz + 4, 'south', 'oak_door').door(max(x, x - s), 1, cz + 4, 'south', 'oak_door')
        k.path([(x, cz + 6), (cx + s * 8, 33), (cx + s * 4, 42)], 2, TREAD)
    # The tortoise. He has carried the stone for as long as there has been a hill.
    tx, tz = cx, 36
    shell = {'smooth_stone': 3, 'andesite': 3, 'stone': 2}
    for x in range(tx - 5, tx + 6):
        for y in range(1, 6):
            for z in range(tz - 5, tz + 8):
                p = x - tx, y, z - tz
                a = abs(p[0]), p[1], p[2]
                d = min(ball_at(p, (0, 1.4, 0), (4.4, 2.8, 5)), ball_at(p, (0, 2.6, 6), (1.7, 1.6, 2)), ball_at(a, (3.8, 0.9, 3.4), (1.5, 1.2, 1.6)), ball_at(a, (3.8, 0.9, -3.4), (1.5, 1.2, 1.6)))
                if d <= 0.1:
                    k.set(x, y, z, 'chiseled_stone_bricks' if d < -0.1 and (x + z) % 4 == 0 and y > 2 else shell)
    k.fill(tx - 2, 4, tz - 1, tx + 2, 14, tz, {'smooth_stone': 5, 'andesite': 2}).fill(tx - 3, 12, tz - 1, tx + 3, 14, tz, 'stone_bricks').set(tx - 2, 15, tz - 1, 'stone_brick_slab[type=bottom]').set(tx + 2, 15, tz, 'stone_brick_slab[type=bottom]')
    k.fill(tx - 1, 15, tz - 1, tx + 1, 15, tz, 'stone_bricks')
    for y in (7, 9, 11):
        k.set(tx, y, tz, 'chiseled_stone_bricks')
    k.note(tx + 5, 1, tz + 4, 'The Mound', 'It was on the drawing, so it was copied. There is meant to be somebody under it.', 'We dug down to see. It is hill all the way.', facing='south')
    for x, z in ((cx - 14, 37), (cx + 14, 37), (cx - 10, 4), (cx + 10, 4)):
        lamp_post(k, x, 1, z)
    k.bench(cx + 9, 1, 40, 'south', 3)
    k.scatter(0, 0, k.size[0] - 1, k.size[2] - 1, 1, ['short_dry_grass', 'short_grass', 'bush'], 0.05, (LOESS.split(':')[1], 'grass_block'))
    return k


def mid_at(y):
    return 22.5 - y * 0.5


# the corners the crew left in the pits. Only their blocks are laid, over the floor of the pit, and their front is to the south.

def corner(c, name, why, size=(14, 8, 8)):
    """A corner of a pit. The book on the lectern and what is in the barrels are put in by the game, so both are plain blocks here."""
    return Potter(c.build(name, size, why), grain=(2.2, 1.3))


def spare_heads(c):
    k = corner(c, 'ranks_spare_heads', 'five heads that came off when a roof did, on a bench so that they can see. The bench was turned to the wall. They were not')
    k.fill(0, 0, 0, 13, 0, 7, {PLANK: 5, 'stripped_spruce_wood': 1, PAVING: 2})
    # The screen at the back is wattle with a coat of clay, and the coat did not reach.
    for x in range(1, 13):
        for y in range(1, 6):
            k.set(x, y, 0, 'stripped_spruce_log[axis=y]' if x in (1, 5, 9, 12) else 'spruce_planks' if y in (1, 5) else SLIP if y < 4 - (x % 4 == 2) else 'spruce_fence')
    for x in (1, 12):
        k.fill(x, 1, 6, x, 4, 6, POST)
    lean_roof(k, 0, 7, lambda z: [(x, z) for x in range(14)], 7, 5, lambda x, z: None if (x // 3 * 5 + z // 3 * 7) % 11 == 3 else ('bamboo_mosaic_slab' if (x // 3 + z // 3) % 3 else 'bamboo_slab') + '[type=?]')
    for x in (1, 5, 9, 12):
        k.fill(x, 6, 0, x, 6, 1, 'stripped_spruce_log[axis=z]').fill(x, 5, 6, x, 5, 6, 'stripped_spruce_log[axis=x]') if x in (1, 12) else k.set(x, 6, 0, 'stripped_spruce_log[axis=z]')
    # Two trestles and a plank. The backs of the seats are to the south, so whoever sits here looks at the screen.
    for x in range(2, 12):
        k.set(x, 1, 3, 'spruce_stairs[facing=south]' if x in (2, 11) else 'spruce_slab[type=top]')
    for i, x in enumerate((2, 4, 6, 8, 10)):
        k.set(x, 2, 3, 'cc:ranks_archer_head[turn=%d]' % (12, 13, 12, 11, 12)[i])
    k.set(11, 2, 3, 'candle[candles=2,lit=true]')
    # What else came down with the roof: hands, plates and a good deal of red.
    for x, y, z, block in ((9, 1, 1, RED), (10, 1, 1, PURPLE), (10, 2, 1, RED), (11, 1, 1, 'terracotta'), (11, 1, 2, GREEN), (3, 1, 1, 'terracotta'), (2, 1, 1, RED), (2, 1, 2, BLACK), (4, 1, 1, 'decorated_pot'), (6, 1, 1, 'red_carpet'), (7, 1, 1, 'red_carpet')):
        k.set(x, y, z, block)
    k.set(2, 1, 6, 'lectern[facing=south]').set(11, 1, 6, 'barrel[facing=up]').set(10, 1, 6, 'barrel[facing=south]').set(11, 2, 6, 'lantern')
    for x in range(4, 10):
        k.set(x, 1, 5, 'green_carpet') if x != 7 else None
    return k.done()


def paint_stage(c):
    k = corner(c, 'ranks_paint_stage', 'a stage put up round one of them so that somebody could touch up the paint. It did not need it, and the brush is still wet')
    k.fill(0, 0, 0, 13, 0, 7, {PLANK: 3, PAVING: 4, RAMMED: 2})
    for x in range(3, 12):
        for z in range(1, 8):
            k.set(x, 1, z, 'white_carpet' if (x * 5 + z * 3) % 8 else ('red', 'green', 'purple', 'black')[(x + z) % 4] + '_carpet')
    archer(k, 7, 1, 4, SOUTH)
    # Boards at his elbow on both sides and behind his head, with one way up to all of it.
    for x in (2, 4, 10, 12):
        for z in (1, 5):
            k.fill(x, 1, z, x, 4 if z == 5 else 6, z, POST)
    for x0, x1 in ((2, 4), (10, 12)):
        k.fill(x0, 3, 1, x1, 3, 6, DECK)
    k.fill(2, 5, 0, 12, 5, 1, DECK)
    for x in range(2, 13):
        k.soft(x, 6, 0, 'spruce_fence')
    for x in (2, 12):
        for z in range(2, 7):
            k.soft(x, 4, z, 'spruce_fence')
    for y in range(1, 4):
        k.set(3, y, 7, 'ladder[facing=south]').set(3, y, 6, POST)
    k.set(3, 3, 6, 'spruce_planks')
    for y in (4, 5):
        k.set(3, y, 2, 'ladder[facing=south]')
    k.set(3, 4, 1, POST).set(11, 4, 2, 'spruce_stairs[facing=north]')
    for x, y, z, colour in ((4, 4, 3, 'red'), (10, 4, 4, 'green'), (10, 4, 2, 'purple'), (9, 6, 1, 'black')):
        k.set(x, y, z, 'composter').set(x, y + 1, z, colour + '_carpet')
    k.set(5, 6, 1, 'lantern').set(4, 4, 5, 'lantern').set(10, 4, 5, 'flower_pot')
    k.set(5, 1, 7, 'lectern[facing=south]').set(11, 1, 7, 'barrel[facing=up]').set(10, 1, 7, 'barrel[facing=up]').set(12, 1, 7, 'composter').set(11, 2, 7, 'red_carpet')
    return k.done()


def beam_stack(c):
    k = corner(c, 'ranks_beam_stack', 'forty beams, stacked and squared, that were not on the drawing and have nowhere to go')
    k.fill(0, 0, 0, 13, 0, 7, {PAVING: 5, RAMMED: 3})
    n = 0
    for x in (2, 6, 11):
        k.fill(x, 1, 0, x, 1, 6, 'dark_oak_log[axis=z]')
    # Seven wide and five high, and five on top. That is all forty and they are proud of it.
    for y in range(2, 8):
        for z in range(7):
            if n < 40:
                ends = 1 if (y * 5 + z * 3) % 7 == 0 else 0
                k.fill(ends, y, z, 12 + ends, y, z, ('stripped_spruce_log', 'spruce_log', 'stripped_spruce_log')[(y + z * 2) % 3] + '[axis=x]')
                n += 1
    k.set(2, 1, 7, 'lectern[facing=south]').set(10, 1, 7, 'barrel[facing=up]').set(11, 1, 7, 'barrel[facing=south]').set(10, 2, 7, 'lantern')
    k.set(5, 1, 7, 'spruce_stairs[facing=east,half=top]').set(6, 1, 7, 'spruce_slab[type=top]').set(7, 1, 7, 'spruce_stairs[facing=west,half=top]').set(5, 2, 7, 'white_carpet').set(6, 2, 7, 'white_carpet').set(7, 2, 7, 'stonecutter[facing=south]')
    return k.done()


def mess(c):
    k = corner(c, 'ranks_mess', 'where they ate. The table was turned round so that nobody had to look at them, and that was worse')
    k.fill(0, 0, 0, 13, 0, 7, DECK)
    # A sheet on a line, for not being looked at. It is too short.
    for x in (0, 4, 9, 13):
        k.fill(x, 1, 0, x, 4, 0, 'spruce_fence')
    for x in range(1, 13):
        if x not in (4, 9):
            k.set(x, 4, 0, 'spruce_fence').set(x, 3, 0, 'white_wool' if x % 3 else 'light_gray_wool')
            if x % 4 != 2:
                k.set(x, 2, 0, 'white_wool')
    # The long table with seats down one side of it, so that all the backs are to the pit.
    for x in range(2, 9):
        k.set(x, 1, 3, 'spruce_stairs[facing=%s,half=top]' % ('west' if x == 2 else 'east') if x in (2, 8) else 'spruce_slab[type=top]')
        if x % 2 == 0:
            k.set(x, 1, 4, 'spruce_stairs[facing=south]')
    for x, block in ((2, 'white_carpet'), (3, 'flower_pot'), (4, 'white_carpet'), (5, 'candle[candles=3,lit=true]'), (6, 'white_carpet'), (8, 'white_carpet')):
        k.set(x, 2, 3, block)
    k.set(5, 1, 5, 'spruce_stairs[facing=south]')
    # The soup.
    k.set(11, 1, 2, 'campfire[lit=true]').set(11, 2, 2, 'cauldron').fill(10, 1, 2, 10, 3, 2, 'spruce_fence').fill(12, 1, 2, 12, 3, 2, 'spruce_fence').fill(10, 4, 2, 12, 4, 2, 'stripped_spruce_log[axis=x]').set(11, 3, 2, 'iron_chain[axis=y]')
    k.set(13, 1, 4, 'barrel[facing=west]').set(13, 1, 5, 'barrel[facing=west]').set(13, 2, 4, 'decorated_pot').set(13, 1, 6, 'composter').set(12, 1, 4, 'crafting_table')
    k.set(1, 1, 6, 'lectern[facing=south]').set(3, 1, 7, 'barrel[facing=up]').set(3, 2, 7, 'lantern').set(9, 1, 7, 'hay_block[axis=x]')
    k.set(0, 5, 0, 'lantern').set(13, 5, 0, 'lantern')
    return k.done()


def umbrella(k, x, z, top, r, cloth, trim, drop=2.4):
    """A paper umbrella on a pole, as wide as a room. The rim hangs drop below the tip."""
    for a in range(int(x - r) - 1, int(x + r) + 2):
        for b in range(int(z - r) - 1, int(z + r) + 2):
            far = math.hypot(a - x, b - z)
            if far > r + 0.3:
                continue
            y = top - round(drop * (far / r) ** 1.3)
            rib = min(abs((math.atan2(b - z, a - x) / math.tau * 8) % 1), 1 - abs((math.atan2(b - z, a - x) / math.tau * 8) % 1)) * math.tau / 8 * far < 0.45
            k.set(a, y, b, trim if far > r - 0.8 or rib and far > 1.2 else cloth)
    k.fill(x, 1, z, x, top - 1, z, 'spruce_fence').set(x, top + 1, z, 'spruce_fence')
    for d, (dx, dz) in DIRS.items():
        k.soft(x + dx, top - 2, z + dz, 'spruce_fence')
    return k


def dig_post(c):
    """The crew's own corner. They roofed three pits, had forty beams left over and slept in the rain."""
    k = corner(c, 'ranks_dig_post', 'where the roofing crew lived. They put a roof over every pit in the country and never thought of one for themselves. When it rained on the beds they sent for umbrellas', (26, 12, 18))
    for x in range(26):
        for z in range(18):
            edge = min(x, 25 - x, z, 17 - z) + 0.8 * math.sin(x * 0.9 + z * 0.4)
            k.set(x, 0, z, DECK if edge > 1 else {PAVING: 4, RAMMED: 3})
    umbrella(k, 5, 4, 8, 4.4, 'red_wool', 'red_terracotta')
    umbrella(k, 14, 3, 6, 3.4, 'purple_wool', 'purple_terracotta', 1.8)
    umbrella(k, 21, 5, 9, 4.4, 'green_wool', 'green_terracotta')
    umbrella(k, 6, 12, 7, 4.8, 'yellow_wool', 'yellow_terracotta')
    umbrella(k, 20, 13, 6, 3.6, 'black_wool', 'gray_wool', 1.8)
    # Beds, under the red one and the purple one.
    k.bed(3, 1, 3, 'north', 'red').bed(7, 1, 3, 'north', 'red').bed(3, 1, 6, 'north', 'orange').bed(12, 1, 3, 'north', 'purple').bed(16, 1, 3, 'north', 'purple')
    for x, z, block in ((5, 2, 'barrel[facing=up]'), (2, 4, 'barrel[facing=up]'), (7, 5, 'barrel[facing=up]'), (14, 1, 'barrel[facing=up]'), (13, 5, 'spruce_slab[type=bottom]')):
        k.soft(x, 1, z, block)
    k.set(5, 2, 2, 'candle[candles=2,lit=true]').set(7, 2, 5, 'lantern').set(14, 2, 1, 'candle[candles=1,lit=true]')
    # The kitchen, under the green one.
    k.set(23, 1, 3, 'smoker[facing=west,lit=true]').set(23, 1, 4, 'water_cauldron[level=3]').set(23, 1, 5, 'barrel[facing=west]').set(23, 1, 6, 'crafting_table').set(23, 2, 5, 'cake[bites=2]').set(19, 1, 3, 'composter').set(19, 1, 4, 'hay_block').set(21, 1, 2, 'barrel[facing=south]').set(22, 1, 2, 'barrel[facing=south]').set(21, 2, 2, 'decorated_pot')
    # The table, under the yellow one, with the drawing of every beam on it and the cups holding it down.
    for x in range(3, 10):
        for z in (11, 13):
            k.soft(x, 1, z, 'spruce_slab[type=top]')
        if x != 6:
            k.set(x, 1, 12, 'spruce_slab[type=top]').set(x, 2, 12, 'white_carpet')
        k.set(x, 2, 11, 'white_carpet' if x % 3 else 'light_gray_carpet').set(x, 2, 13, 'white_carpet' if x % 4 else 'flower_pot')
        if x % 2:
            k.set(x, 1, 10, 'spruce_stairs[facing=north]').set(x, 1, 14, 'spruce_stairs[facing=south]')
    k.set(2, 1, 12, 'cartography_table')
    # The log, under the black one.
    k.set(20, 1, 11, 'lectern[facing=south]').set(22, 1, 12, 'barrel[facing=up]').set(22, 1, 13, 'barrel[facing=up]').set(22, 2, 13, 'lantern').set(18, 1, 13, 'spruce_stairs[facing=west]').set(18, 1, 14, 'spruce_slab[type=top]').set(18, 2, 14, 'white_carpet')
    # Their tools in a row, in the order they were hung up on the last day.
    for i, block in enumerate(('smithing_table', 'anvil[facing=north]', 'grindstone[face=floor,facing=south]', 'stonecutter[facing=south]', 'loom[facing=south]')):
        k.set(11 + i, 1, 16, block)
    for x in (10, 16):
        k.fill(x, 1, 16, x, 3, 16, 'spruce_fence')
    k.fill(10, 4, 16, 16, 4, 16, 'stripped_spruce_log[axis=x]')
    for i, x in enumerate((11, 12, 13, 14, 15)):
        k.set(x, 3, 16, 'lightning_rod[facing=down]' if i % 2 == 0 else 'iron_chain[axis=y]')
    # One that is shut, and the crate they came in.
    k.fill(24, 1, 9, 24, 5, 9, 'spruce_fence').set(24, 3, 9, 'red_wool').set(24, 4, 9, 'red_wool').set(24, 2, 9, 'red_wool').set(24, 1, 10, 'spruce_planks').set(24, 1, 8, 'spruce_planks').set(23, 1, 9, 'spruce_slab[type=bottom]')
    return k.done()


def draw(c):
    giant_head(c)
    sunken_yard(c)
    leaning_house(c)
    lookout(c)
    for corner_of in (spare_heads, paint_stage, beam_stack, mess, dig_post):
        corner_of(c)
    long_kiln(c)
    far_end(c)
