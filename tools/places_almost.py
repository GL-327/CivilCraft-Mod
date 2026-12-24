"""The places of Almost Nothing (D10), where hardly any world is left and light is what holds the rest together. Whoever lived here kept a lamp lit and a diary. copy_118.py
calls draw(c).

It is night there for good, so every place is drawn as it looks in the dark: wax white and lamp yellow, with warm wood and brick where somebody still lives. What is missing is
drawn in light. Each place hangs over nothing on a root like the ones under the small floors, and a stair of light leads down from it for whoever comes from below."""

import math
import random

from craft import BACK, DIRS
from joinery import letters, winding
from places_sculpt import TAU, Potter, hung, lerp
from sculpt import bridge, spline

BACKING = 'cc:backing_stone'
LAWN = 'cc:leftover_turf'
DUST = 'cc:dust_floor'
STEP = 'cc:light_step'
EARTH = {BACKING: 5, DUST: 3}
LANTERN = 'lantern[hanging=true]'
WAX, PEARL = 'ochre_froglight[axis=y]', 'pearlescent_froglight[axis=y]'
CHAIN = 'iron_chain[axis=y]'
POST = 'stone_brick_wall'


def noise(x, z, size, seed=0):
    """Soft noise, 0 to 1, with lumps about size blocks wide."""
    def at(i, j):
        n = (i * 73856093 ^ j * 19349663 ^ seed * 83492791) & 0xffffffff
        n = (n ^ n >> 15) * 2246822519 & 0xffffffff
        n = (n ^ n >> 13) * 3266489917 & 0xffffffff
        return ((n ^ n >> 16) & 0xffff) / 65535
    i, j = math.floor(x / size), math.floor(z / size)
    u, v = x / size - i, z / size - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v


def root(k, cx, cz, r, top, depth, skin=LAWN, seed=1, keep=None, flat=0.0, ores=9, body=EARTH, squash=1.0):
    """The ground a place stands on, made the way the small floors of this world are: a skin, a board of stone under it and a ragged root. keep(x, z) false leaves a column out.
    Its top is level as far as flat, a share of the radius, and sinks a little towards the rim."""
    rnd = random.Random('%s%s' % (k.b.name, seed))
    low = []
    for x in range(int(cx - r * 1.2), int(cx + r * 1.2) + 1):
        for z in range(int(cz - r * squash * 1.2), int(cz + r * squash * 1.2) + 1):
            if not (0 <= x < k.size[0] and 0 <= z < k.size[2]) or keep and not keep(x, z):
                continue
            a = math.atan2((z - cz) / squash, x - cx)
            rho = math.hypot(x - cx, (z - cz) / squash) / (r * (1 + 0.05 * math.sin(a * 3 + seed) + 0.045 * math.sin(a * 7 + seed * 2.3) + 0.025 * math.sin(a * 16 + seed)))
            if rho >= 1:
                continue
            y1 = top - (int(max(0.0, rho - flat) / (1 - flat) * 1.9) if flat < 1 else 0)
            deep = depth * (1 - rho ** 1.7) * (0.62 + 0.76 * noise(x, z, 5.0, seed)) + 2.0 * rnd.random() + 1.4 * noise(x, z, 2.2, seed + 5)
            y0 = max(0, y1 - max(2, round(deep)))
            for y in range(y0, y1 + 1):
                k.set(x, y, z, skin if y == y1 else BACKING if y1 - y < 3 else body)
            low.append((x, y0, z))
    rnd.shuffle(low)
    for x, y, z in low[:ores]:
        k.set(x, y, z, 'cc:lastlight_ore')
    return k


def post_lamp(k, x, y, z, lit=True, n=4):
    """The lamp every floor of this world has: a short post of stone with candles on it."""
    return k.set(x, y, z, POST).set(x, y + 1, z, POST).set(x, y + 2, z, 'candle[candles=%d,lit=%s]' % (n, 'true' if lit else 'false'))


def rods(k, *points):
    """A line of light through corner points. Each leg runs along one axis."""
    for (x0, y0, z0), (x1, y1, z1) in zip(points, points[1:]):
        k.fill(x0, y0, z0, x1, y1, z1, 'end_rod[facing=%s]' % ('up' if y0 != y1 else 'east' if x0 != x1 else 'south'))
    return k


def light_stair(k, x, y, z, way, n, width=2, stairs='smooth_quartz_stairs'):
    """White steps with light under them, that hang on nothing. The first is at x, y, z."""
    k.flight(x, y, z, way, n, width, stairs)
    for i in range(n):
        for w in range(width):
            dx, dz = k.way(way, i, w)
            k.set(x + dx, y + i - 1, z + dz, STEP)
    return k


def let_hang(k):
    """The end of a drawing: over the lowest block of a column the game clears everything a drawing leaves open, so that air need not be written. Nothing is dropped for hanging loose."""
    grid, low = k.b.grid, {}
    for (x, y, z), role in grid.items():
        if role != 'air':
            low[x, z] = min(y, low.get((x, z), 999))
    for p in [p for p, role in grid.items() if role == 'air' and p[1] > low.get((p[0], p[2]), 999)]:
        del grid[p]
    return k.done()


# 1. The Half Kitchen

def half_kitchen(c):
    """A farmhouse and its ground, cut through the middle as clean as a cake. One half is brick and birch and somebody lives in it. The other half is drawn in light."""
    k = Potter(c.build('almost_half_kitchen', (60, 56, 58), 'where the one who kept the diary lived. Half a house is left with half a kitchen in it. The rest of it is there as a plan drawn in light. '
                       'The table goes on into it and so does the bed'), grain=(3.0, 1.8))
    F, ZM, CUT = 18, 29, 29
    X0, Z0, Z1 = 6, 18, 40
    WALL = {'white_terracotta': 7, 'calcite': 2}
    BEAM, FLOOR = 'stripped_spruce_log', {'birch_planks': 6, 'stripped_birch_wood[axis=y]': 1}
    LINE = STEP

    # Half a floor of this world, cut where the house is.
    root(k, 30, ZM, 27.6, F, 19, seed=4, keep=lambda x, z: x <= CUT, flat=0.86)
    for x, z in ((12, 12), (20, 48), (3, 33), (26, 6)):
        k.disc(x, F, z, 2.2, {LAWN: 3, 'moss_block': 2})

    # The house. A base of stone, walls of plaster between posts, a tall roof.
    k.fill(X0, F, Z0, CUT, F, Z1, 'stone_bricks')
    k.wall(X0, Z0, CUT, Z0, F + 1, 12, 'north', WALL)
    k.wall(X0, Z1, CUT, Z1, F + 1, 12, 'south', WALL)
    k.wall(X0, Z0, X0, Z1, F + 1, 12, 'west', WALL)
    for z, o in ((Z0, -1), (Z1, 1)):
        k.fill(X0 - 1, F, z + o, CUT, F + 2, z + o, {'stone_bricks': 4, 'cobblestone': 2, 'mossy_stone_bricks': 1})
        for x in range(X0 - 1, CUT + 1):
            k.set(x, F + 3, z + o, 'stone_brick_slab[type=bottom]').set(x, F + 9, z + o, BEAM + '[axis=x]')
            if x % 3 == 0:
                k.set(x, F + 8, z + o, 'spruce_stairs[facing=%s,half=top]' % ('south' if o < 0 else 'north'))
        for x in (X0 - 1, X0 + 7, X0 + 14, X0 + 21):
            k.fill(x, F + 3, z + o, x, F + 12, z + o, BEAM + '[axis=y]')
    for z in range(Z0 - 1, Z1 + 2):
        k.fill(X0 - 1, F, z, X0 - 1, F + 2, z, {'stone_bricks': 4, 'cobblestone': 2, 'mossy_stone_bricks': 1}).set(X0 - 1, F + 3, z, 'stone_brick_slab[type=bottom]').set(X0 - 1, F + 9, z, BEAM + '[axis=z]')
        if z in (Z0 - 1, Z0 + 5, Z1 - 5, Z1 + 1):
            k.fill(X0 - 1, F + 3, z, X0 - 1, F + 12, z, BEAM + '[axis=y]')
    top = F + 13
    for d in range(0, 14):
        y = top + d
        lo, hi = Z0 - 2 + d, Z1 + 2 - d
        for x in range(X0 - 2, CUT + 1):
            if lo >= hi:
                k.set(x, y - 1, ZM, 'bricks').set(x, y, ZM, 'brick_slab[type=bottom]')
                continue
            kind = 'spruce_stairs' if x == X0 - 2 else 'brick_stairs' if (x * 5 + d * 7 + d * d) % 13 else 'mud_brick_stairs'
            k.set(x, y, lo, kind + '[facing=south]').set(x, y, hi, kind + '[facing=north]')
            if d:
                k.set(x, y - 1, lo, 'spruce_planks').set(x, y - 1, hi, 'spruce_planks')
        for z in range(lo + 1, hi):
            if Z0 <= z <= Z1 and lo < hi:
                k.set(X0, y, z, WALL if (z - ZM) % 5 else BEAM + '[axis=y]')
    for z in range(Z0, Z1 + 1):
        k.set(X0 - 1, top + 3, z, BEAM + '[axis=z]') if abs(z - ZM) < 9 else None

    # The rooms.
    k.air(X0 + 1, F + 1, Z0 + 1, CUT, F + 8, Z1 - 1).air(X0 + 1, F + 10, Z0 + 1, CUT, F + 12, Z1 - 1)
    for x in range(X0 + 1, CUT + 1):
        for z in range(Z0 + 1, Z1):
            k.set(x, F, z, 'calcite' if (x // 2 + z // 2) % 2 else 'terracotta')
    k.fill(X0 + 1, F + 9, Z0 + 1, CUT, F + 9, Z1 - 1, FLOOR)
    for x in range(X0 + 3, CUT, 5):
        k.fill(x, F + 8, Z0 + 1, x, F + 8, Z1 - 1, BEAM + '[axis=z]')
    for x in range(X0 + 1, CUT + 1):
        for z in range(ZM - 7, ZM + 8):
            k.set(x, F + 18, z, BEAM + '[axis=x]' if abs(z - ZM) == 7 else FLOOR)

    # The chimney stands outside, broad at the foot.
    BRICK = {'bricks': 5, 'granite': 1, 'mud_bricks': 1}
    for y in range(F - 3, F + 34):
        w = 4 if y < F + 9 else 4 - (y - F - 8) if y < F + 11 else 2
        d = 4 if y < F + 9 else 3
        for x in range(X0 - d, X0 + 1):
            for z in range(ZM - w, ZM + w + 1):
                if y > F + 26 or x < X0 or y < F + 9:
                    k.set(x, y, z, BRICK)
        k.air(X0 - 2, y, ZM, X0 - 2, y, ZM) if y > F + 3 else None
    for z in range(ZM - 3, ZM + 4):
        for x in range(X0 - 4, X0 + 2):
            if abs(z - ZM) == 3 or x in (X0 - 4, X0 + 1):
                k.set(x, F + 32, z, 'brick_stairs[facing=%s,half=top]' % ('south' if z == ZM - 3 else 'north' if z == ZM + 3 else 'east' if x == X0 - 4 else 'west'))
    k.set(X0 - 2, F + 32, ZM, 'campfire[lit=true]').set(X0 - 2, F + 31, ZM, 'hay_block[axis=y]')
    # The fire in it, with the pot over it.
    k.air(X0 - 2, F + 1, ZM - 2, X0, F + 3, ZM + 2).air(X0 - 2, F + 4, ZM - 1, X0, F + 4, ZM + 1).fill(X0 - 3, F, ZM - 2, X0 + 1, F, ZM + 2, 'bricks')
    k.set(X0 - 2, F + 1, ZM, 'campfire[lit=true]').set(X0 - 2, F + 1, ZM - 1, 'spruce_log[axis=x]').set(X0 - 2, F + 1, ZM + 1, 'spruce_log[axis=x]').set(X0 - 1, F + 2, ZM, 'cauldron').set(X0 - 1, F + 3, ZM, CHAIN).set(X0 - 1, F + 4, ZM, CHAIN)
    k.fill(X0 + 1, F + 5, ZM - 4, X0 + 1, F + 5, ZM + 4, BEAM + '[axis=z]')
    for z in (ZM - 3, ZM + 3):
        k.fill(X0 + 1, F + 1, z, X0 + 1, F + 4, z, 'bricks')
    k.set(X0 + 1, F + 6, ZM - 3, 'candle[candles=3,lit=true]').set(X0 + 1, F + 6, ZM - 1, 'decorated_pot').set(X0 + 1, F + 6, ZM + 2, 'flower_pot').set(X0 + 1, F + 6, ZM + 3, 'candle[candles=2,lit=true]')

    # Windows with a light behind them.
    for x in (X0 + 4, X0 + 11, X0 + 18):
        for z, way in ((Z0, 'north'), (Z1, 'south')):
            if (x, z) != (X0 + 4, Z1):
                k.window(x, F + 4, z, way, 3, 3, 'glass_pane')
                for i in (-1, 0, 1):
                    k.set(x + i, F + 3, z + (1 if z == Z1 else -1), 'spruce_stairs[facing=%s,half=top]' % BACK[way]).set(x + i, F + 7, z + (1 if z == Z1 else -1), 'spruce_slab[type=bottom]')
    for z in (Z0 + 3, Z1 - 3):
        k.window(X0, F + 4, z, 'west', 2, 3, 'glass_pane').window(X0, F + 10, z, 'west', 2, 2, 'glass_pane')
        k.window(X0, F + 19, ZM + (3 if z > ZM else -3), 'west', 1, 2, 'glass_pane')
    # The back door.
    k.air(X0 + 3, F + 1, Z1, X0 + 5, F + 3, Z1 + 1).door(X0 + 4, F + 1, Z1, 'south', 'birch_door', double=True, opened=True).fill(X0 + 3, F, Z1 + 1, X0 + 6, F, Z1 + 2, 'stone_bricks')
    k.fill(X0 + 3, F + 1, Z1 + 1, X0 + 3, F + 4, Z1 + 1, BEAM + '[axis=y]').fill(X0 + 6, F + 1, Z1 + 1, X0 + 6, F + 4, Z1 + 1, BEAM + '[axis=y]').set(X0 + 3, F + 1, Z1, 'smooth_sandstone').set(X0 + 6, F + 1, Z1, WALL)
    k.fill(X0 + 3, F + 5, Z1 + 1, X0 + 6, F + 5, Z1 + 3, 'brick_slab[type=bottom]').set(X0 + 2, F + 4, Z1 + 1, 'lantern').fill(X0 + 3, F + 5, Z1 + 1, X0 + 6, F + 5, Z1 + 1, BEAM + '[axis=x]')

    # The edge of the cut is still warm.
    for z in range(Z0 - 1, Z1 + 2):
        k.set(CUT, F, z, LINE).set(CUT, F + 9, z, LINE)
    for z in (Z0 - 1, Z1 + 1):
        k.fill(CUT, F, z, CUT, F + 13, z, LINE)
    for d in range(0, 14):
        for z in (Z0 - 2 + d, Z1 + 2 - d):
            k.set(CUT, top + d, z, LINE)
    for z in range(ZM - 8, ZM + 9):
        k.set(CUT, F + 18, z, LINE)

    # The other half. Its floor is glass over the dark, held by lines.
    for x in range(CUT + 1, 55):
        for z in range(Z0, Z1 + 1):
            k.set(x, F, z, LINE if x in (36, 42, 48, 54) or z in (Z0, ZM, Z1) else 'white_stained_glass')
    E = 54
    for z in (Z0, Z1):
        k.fill(E, F + 1, z, E, F + 12, z, LINE).fill(CUT + 1, F + 13, z, E, F + 13, z, LINE)
        for x in (37, 46):
            rods(k, (x, F + 4, z), (x, F + 7, z), (x + 4, F + 7, z), (x + 4, F + 4, z), (x, F + 4, z)).set(x, F + 4, z, 'end_rod[facing=up]')
            k.fill(x + 2, F + 5, z, x + 2, F + 6, z, 'end_rod[facing=up]')
    k.fill(E, F + 13, Z0, E, F + 13, Z1, LINE).fill(CUT + 1, F + 26, ZM, E, F + 26, ZM, LINE)
    for d in range(1, 13):
        for z, s in ((Z0 - 1 + d, 1), (Z1 + 1 - d, -1)):
            k.set(E, top + d, z, LINE)
            for x in (38, 46):
                k.set(x, top + d, z, 'end_rod[facing=south]').set(x, top + d, z + s, 'end_rod[facing=up]')
    rods(k, (E, F + 1, ZM - 2), (E, F + 5, ZM - 2), (E, F + 5, ZM + 2), (E, F + 1, ZM + 2)).set(E, F + 2, ZM + 1, 'end_rod[facing=up]')
    rods(k, (E, F + 16, ZM - 2), (E, F + 20, ZM - 2), (E, F + 20, ZM + 2), (E, F + 16, ZM + 2), (E, F + 16, ZM - 2)).fill(E, F + 17, ZM, E, F + 19, ZM, 'end_rod[facing=up]')
    # What the rest of the ground looked like, and the fence that went round it.
    for y, r in ((F, 27.4), (F - 6, 21.0), (F - 12, 12.6)):
        for i in range(1, 400):
            a = -math.pi / 2 + math.pi * i / 400
            x, z = round(30 + r * math.cos(a)), round(ZM + r * math.sin(a))
            if x > CUT and k.empty(x, y, z):
                k.set(x, y, z, LINE)
                if y == F and i % 9 == 0:
                    k.set(x, y + 1, z, 'end_rod[facing=up]')
    for a in (-72, -36, 36, 72):
        for i in range(60):
            t = i / 59
            r = 27.4 * (1 - t ** 1.9)
            x, z = round(30 + r * math.cos(math.radians(a))), round(ZM + r * math.sin(math.radians(a)))
            if t < 0.92:
                k.soft(x, round(F - 17 * t), z, LINE)
    k.fill(E + 1, F, ZM - 1, 59, F, ZM + 1, LINE)
    k.air(E, F + 1, ZM - 1, E, F + 4, ZM + 1)

    # The stairs were in the other half.
    light_stair(k, 32, F + 1, Z0 + 1, 'east', 9, 3)
    for x in range(CUT + 1, 45):
        for z in range(Z0 + 1, Z0 + 7):
            if x > 40 or z > Z0 + 3:
                k.set(x, F + 9, z, LINE if z in (Z0 + 1, Z0 + 4, Z0 + 6) or x in (41, 44) else 'white_stained_glass')
    rods(k, (CUT + 1, F + 10, Z0 + 6), (44, F + 10, Z0 + 6)).set(44, F + 10, Z0 + 6, 'end_rod[facing=up]')
    for x in range(30, 41, 3):
        k.set(x, F + 10, Z0 + 4, 'end_rod[facing=up]')
    for z in range(Z0 + 1, Z0 + 6, 2):
        k.set(44, F + 10, z, 'end_rod[facing=up]')

    # The table goes on into the light.
    k.fill(21, F + 1, ZM - 1, CUT, F + 1, ZM + 1, 'spruce_slab[type=top]')
    for x in (21, CUT - 1):
        for z in (ZM - 1, ZM + 1):
            k.set(x, F + 1, z, 'stripped_spruce_log[axis=y]')
    k.set(19, F + 1, ZM, 'birch_stairs[facing=west]').set(22, F + 2, ZM, 'flower_pot').set(22, F + 2, ZM + 1, 'white_carpet').set(24, F + 2, ZM, 'cake[bites=2]').set(26, F + 2, ZM - 1, 'candle[candles=3,lit=true]').set(28, F + 2, ZM + 1, 'decorated_pot')
    k.fill(CUT + 1, F + 1, ZM - 1, 38, F + 1, ZM + 1, 'smooth_quartz_slab[type=top]')
    for z in (ZM - 1, ZM + 1):
        k.set(38, F + 1, z, 'end_rod[facing=up]')
    k.set(31, F + 2, ZM - 1, 'white_candle[candles=3,lit=true]').set(33, F + 2, ZM + 1, 'end_rod[facing=up]').set(36, F + 2, ZM, 'heavy_weighted_pressure_plate')
    k.set(40, F + 1, ZM, 'end_rod[facing=west]').set(41, F + 1, ZM, 'end_rod[facing=up]').set(41, F + 2, ZM, 'end_rod[facing=up]')
    for x in (24, 28):
        hung(k, x, F + 5, ZM, LANTERN)

    # The range stands under the windows.
    for i, block in enumerate(('barrel[facing=up]', 'furnace[facing=south,lit=true]', 'smoker[facing=south,lit=true]', 'birch_planks', 'cauldron', 'birch_planks', 'barrel[facing=south]', 'birch_planks', 'birch_planks', 'crafting_table', 'birch_planks', 'barrel[facing=south]')):
        k.set(9 + i, F + 1, Z0 + 1, block)
    for x, block in ((9, 'flower_pot'), (12, 'decorated_pot'), (14, 'potted_azalea_bush'), (15, 'candle[candles=2,lit=true]'), (17, 'cake'), (19, 'brewing_stand'), (20, 'decorated_pot')):
        k.set(x, F + 2, Z0 + 1, block)
    k.shelves(27, F + 1, Z1 - 1, 'north', 6, 4)
    k.rug(9, ZM - 2, 13, ZM + 2, F + 1, 'red', 'white').set(11, F + 1, ZM - 2, 'dark_oak_stairs[facing=north]').set(9, F + 1, ZM + 4, 'spruce_log[axis=x]').fill(7, F + 1, ZM + 4, 8, F + 2, ZM + 4, 'spruce_log[axis=x]')
    for x, z in ((10, 22), (17, 22), (10, 36), (25, 36)):
        hung(k, x, F + 6, z, LANTERN)

    # There is no wall for the cups, so the cups stand on the floor.
    for i in range(7):
        k.set(27, F + 1, ZM + 3 + i, 'flower_pot') if i != 3 else k.set(27, F + 1, ZM + 3 + i, 'candle[candles=1,lit=true]')
    # A dresser, a wash tub with the line over it, and what hangs from the beams.
    for z in range(ZM + 5, ZM + 10):
        k.set(X0 + 1, F + 1, z, 'spruce_planks' if z % 2 else 'barrel[facing=east]').set(X0 + 1, F + 3, z, 'spruce_slab[type=top]')
        k.set(X0 + 1, F + 2, z, ('decorated_pot', 'candle[candles=2,lit=true]', 'flower_pot', 'decorated_pot', 'lantern')[z - ZM - 5])
    k.set(15, F + 1, Z1 - 1, 'cauldron').set(16, F + 1, Z1 - 1, 'cauldron').set(14, F + 1, Z1 - 1, 'barrel[facing=up]').set(17, F + 1, Z1 - 1, 'white_wool').set(17, F + 2, Z1 - 1, 'light_blue_carpet')
    for x in (13, 18, 23):
        for z in (Z0 + 2, Z0 + 3, Z0 + 5):
            k.soft(x, F + 7, z, CHAIN if z != Z0 + 3 else 'hanging_roots')
            k.soft(x, F + 6, z, ('cauldron', 'decorated_pot')[(x + z) % 2]) if z != Z0 + 3 else None
    # The other chair is for whoever.
    k.set(9, F + 1, ZM + 2, 'dark_oak_stairs[facing=south]').set(13, F + 1, ZM + 3, 'spruce_slab[type=top]').set(13, F + 2, ZM + 3, 'candle[candles=2,lit=true]').set(14, F + 1, ZM - 3, 'white_wool').set(14, F + 2, ZM - 3, 'red_carpet')

    # The cellar. It was cut as well.
    k.fill(17, 7, ZM - 9, CUT, 16, ZM + 8, {'stone_bricks': 4, 'cobblestone': 2, 'mossy_stone_bricks': 1}).air(18, 9, ZM - 8, CUT, 14, ZM + 7)
    for z in range(ZM - 8, ZM + 8):
        for x in range(18, CUT + 1):
            k.set(x, 8, z, 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
            if abs(z - ZM + 0.5) > 5:
                k.set(x, 14, z, 'stone_brick_stairs[facing=%s,half=top]' % ('north' if z < ZM else 'south')) if abs(z - ZM + 0.5) > 7 else k.set(x, 15, z, 'stone_bricks')
    for z in range(ZM - 9, ZM + 9):
        k.set(CUT, 8, z, LINE).set(CUT, 15, z, LINE)
    for y in range(8, 16):
        k.set(CUT, y, ZM - 9, LINE).set(CUT, y, ZM + 8, LINE)
    k.flight(25, 9, ZM + 7, 'west', 10, 2, 'stone_brick_stairs', under='stone_bricks')
    k.rail([(16, ZM + 5), (21, ZM + 5), (21, ZM + 7)], F + 1, 'birch_fence')
    jars = ('decorated_pot', 'glass', 'barrel[facing=south]', 'honey_block', 'decorated_pot', 'glass', 'beehive[facing=south,honey_level=0]')
    for x in range(18, 28):
        for y in (9, 11):
            k.set(x, y, ZM - 8, jars[(x * 3 + y) % 7] if (x + y) % 5 else 'barrel[facing=south]').set(x, y + 1, ZM - 8, 'spruce_slab[type=top]' if y == 9 else 'air')
    for z in (ZM - 4, ZM + 1):
        k.set(18, 9, z, 'barrel[facing=east]').set(18, 10, z, 'barrel[facing=east]').set(18, 9, z + 1, 'barrel[facing=up]')
    for x in (20, 26):
        hung(k, x, 13, ZM - 2, LANTERN)
    # And the way down from it.
    light_stair(k, 37, 1, ZM - 1, 'west', 8, 2)
    k.fill(38, 0, ZM - 2, 59, 0, ZM - 1, LINE)
    for z in range(ZM - 8, ZM + 6):
        if z not in (ZM - 3, ZM - 2, ZM - 1, ZM):
            k.set(CUT, 9, z, 'end_rod[facing=up]')

    # Upstairs is half a bed.
    y = F + 10
    k.fill(26, y, ZM - 1, 26, y + 1, ZM + 1, 'spruce_planks').fill(27, y, ZM - 1, 27, y, ZM + 1, 'white_wool').fill(28, y, ZM - 1, CUT, y, ZM + 1, 'red_wool')
    rods(k, (CUT + 1, y, ZM - 1), (32, y, ZM - 1), (32, y, ZM + 1), (CUT + 1, y, ZM + 1)).set(32, y, ZM - 1, 'end_rod[facing=up]').set(32, y, ZM + 1, 'end_rod[facing=up]')
    k.set(26, y, ZM - 2, 'barrel[facing=up]').set(26, y + 1, ZM - 2, 'candle[candles=3,lit=true]').rug(21, ZM - 3, 24, ZM + 3, y, 'light_blue', 'white')
    for z in range(Z0 + 1, Z1):
        if not (Z0 + 4 <= z <= Z0 + 6 or abs(z - ZM) <= 1):
            k.set(CUT, y, z, 'end_rod[facing=up]')
    k.fill(12, y, Z1 - 2, 15, y + 2, Z1 - 2, 'spruce_planks')
    for x in range(12, 16):
        k.set(x, y, Z1 - 3, 'spruce_trapdoor[facing=north,half=bottom,open=true]').set(x, y + 1, Z1 - 3, 'spruce_trapdoor[facing=north,half=bottom,open=true]')
    k.set(20, y, Z1 - 2, 'cauldron').set(21, y, Z1 - 2, 'birch_planks').set(21, y + 1, Z1 - 2, 'flower_pot').set(24, y, Z1 - 2, 'bookshelf').set(25, y, Z1 - 2, 'bookshelf').set(25, y + 1, Z1 - 2, 'bookshelf')
    k.desk(12, y, Z0 + 3, 'south', 3, 'spruce')
    for x, z in ((12, ZM), (20, ZM - 5), (20, ZM + 5)):
        hung(k, x, y + 5, z, LANTERN)
    k.fill(7, y, ZM - 3, 7, F + 18, ZM - 3, 'stripped_spruce_log[axis=y]').ladder(8, ZM - 3, y, F + 18, 'east')
    # A stove of its own, a chair turned to the dark, and the washing.
    k.set(8, y, ZM, 'smoker[facing=east,lit=true]').fill(7, y, ZM, 7, y + 7, ZM, 'bricks').set(8, y + 1, ZM, 'cauldron').set(11, y, ZM - 1, 'spruce_stairs[facing=east]').set(11, y, ZM + 2, 'spruce_slab[type=top]').set(11, y + 1, ZM + 2, 'candle[candles=2,lit=true]')
    k.set(23, y, ZM - 7, 'spruce_stairs[facing=west]').set(21, y, ZM - 7, 'spruce_slab[type=top]').set(21, y + 1, ZM - 7, 'candle[candles=3,lit=true]').set(20, y, ZM - 7, 'bookshelf').set(20, y + 1, ZM - 7, 'flower_pot')
    k.fill(14, y + 4, ZM + 5, 19, y + 4, ZM + 5, 'stripped_spruce_log[axis=x]').fill(14, y, ZM + 5, 14, y + 3, ZM + 5, 'spruce_fence').fill(19, y, ZM + 5, 19, y + 3, ZM + 5, 'spruce_fence')
    for x, c_ in ((15, 'white'), (16, 'white'), (17, 'light_blue'), (18, 'red')):
        k.fill(x, y + 2 + (x == 17), ZM + 5, x, y + 3, ZM + 5, c_ + '_wool')
    # Under the roof there is a chair for looking out.
    y = F + 19
    k.rail([(7, ZM - 4), (9, ZM - 4), (9, ZM - 2)], y, 'birch_fence').set(CUT - 1, y, ZM - 1, 'spruce_stairs[facing=west]').set(CUT - 1, y, ZM + 2, 'spruce_fence').set(CUT - 1, y + 1, ZM + 2, 'waxed_lightning_rod[facing=east]').set(CUT, y + 1, ZM + 2, 'waxed_lightning_rod[facing=east]')
    for z in range(ZM - 5, ZM + 6):
        k.set(CUT, y, z, 'end_rod[facing=up]') if z not in (ZM - 1, ZM + 2) else None
    k.fill(16, y, ZM - 5, 18, y, ZM - 5, 'barrel[facing=south]').set(17, y + 1, ZM - 5, 'decorated_pot').set(19, y, ZM - 4, 'loom[facing=south]').set(21, y, ZM - 4, 'spruce_fence').set(21, y + 1, ZM - 4, 'white_wool').set(14, y, ZM + 4, 'jukebox').set(15, y, ZM + 4, 'candle[candles=2,lit=true]')
    k.crates(20, y, ZM + 4, 5, spread=1).set(15, y, ZM - 5, 'cobweb').set(12, y, ZM + 5, 'cobweb').fill(12, y, ZM - 4, 13, y, ZM - 4, 'bookshelf')
    for x in (14, 24):
        hung(k, x, y + 3, ZM, LANTERN)

    # The lawn. The tree was on the line.
    TX, TZ = CUT, 49
    k.fill(TX - 1, F + 1, TZ, TX - 1, F + 6, TZ, 'oak_log[axis=y]').line((TX - 1, F + 5, TZ), (TX - 4, F + 8, TZ + 1), 'oak_log[axis=x]').line((TX - 1, F + 6, TZ), (TX - 1, F + 9, TZ - 2), 'oak_log[axis=y]')
    for x in range(TX - 6, TX + 7):
        for y in range(F + 5, F + 14):
            for z in range(TZ - 6, TZ + 7):
                d = math.hypot(x - TX, (y - F - 9) * 1.35, z - TZ) + 0.9 * noise(x + y * 1.7, z - y, 2.4, 9)
                if d < 5.7:
                    if x <= CUT:
                        k.soft(x, y, z, 'oak_leaves[persistent=true]')
                    elif d > 4.6 and (x + y + z) % 2 == 0:
                        k.set(x, y, z, 'end_rod[facing=up]')
    k.set(TX - 5, F + 6, TZ - 1, 'shroomlight')
    k.set(TX - 4, F + 1, TZ - 3, 'birch_stairs[facing=south]')
    for spot, lit in (((22, 6), True), ((14, 47), True), ((3, 21), False)):
        post_lamp(k, spot[0], F + 1, spot[1], lit)
    # A row of herbs, a stack of wood and what is left of the fence.
    k.fill(12, F, 11, 22, F, 12, 'moss_block')
    for x in range(12, 23):
        k.set(x, F + 1, 11, ('azure_bluet', 'oxeye_daisy', 'lily_of_the_valley')[x % 3]).set(x, F + 1, 12, 'short_grass' if x % 4 else 'white_tulip')
    k.set(10, F + 1, 11, 'composter').set(24, F + 1, 12, 'barrel[facing=up]')
    k.fill(2, F + 1, 35, 4, F + 1, 38, 'spruce_log[axis=z]').fill(2, F + 2, 36, 4, F + 2, 38, 'spruce_log[axis=z]').fill(3, F + 3, 37, 3, F + 3, 38, 'spruce_log[axis=z]')
    for i in range(300):
        a = math.pi / 2 + math.pi * i / 300
        x, z = round(30 + 25.2 * math.cos(a)), round(ZM + 25.2 * math.sin(a))
        if x < CUT and k.get(x, F, z) and k.empty(x, F + 1, z) and not 8 <= x <= 12 and noise(x, z, 6, 3) > 0.3:
            k.set(x, F + 1, z, 'birch_fence')
    k.path([(10, Z1 + 3), (10, 46), (11, 53)], 2, {'stone_bricks': 2, 'cobblestone': 1, 'mossy_cobblestone': 1}, y=F)
    for x, z in ((10, 54), (11, 54), (11, 55), (12, 55), (12, 56), (13, 56), (13, 57)):
        k.set(x, F, z, LINE)

    k.stand(8, F + 1, Z1 - 1, 180, 'gleamhold').zone('subject', 16, F + 1, ZM - 3, 16, F + 1, ZM - 3)
    k.loot(CUT - 2, 9, ZM + 4, 'north', 'almost_half_kitchen').loot(18, F + 19, ZM - 5, 'south', 'almost_half_kitchen').loot(52, F + 1, Z1 - 1, 'north', 'almost_half_kitchen', 'barrel')
    k.note(17, F + 1, ZM + 3, 'Tea', 'I make tea for one and pour a little extra. The extra goes cold. That is fine.', 'The kettle still boils. The tap runs into the floor and the floor does not mind.', facing='west')
    k.note(27, F + 1, ZM - 4, 'The Other Half', 'The wall is cut clean on this side. I stood at the cut and saw the other half of my kitchen drawn in thin lines like a plan.',
           'I put the kettle on that side too. It stayed in the lines. I took it back.', facing='east')
    k.note(31, F + 1, Z0 + 5, 'The Stairs', 'My stairs were in the other half. I stood where they used to start and lifted one foot.', 'Something small and bright went under it. I said thank you all the way up.', facing='south')
    k.note(24, F + 10, ZM + 3, 'Half A Bed', 'I have the half with the pillow. I count myself lucky.', facing='north')
    k.note(24, 9, ZM - 6, 'Plums', 'I counted the jars. The rest of them are on the other side. I can read the labels from here. Plum. Plum. Plum. Something. Plum.', facing='south')
    k.note(26, F + 19, ZM + 4, 'Looking Out', 'From this chair I can see forty lamps. Yesterday it was forty one. I took a match and went to look for it.', 'It was mine. I had left it off to save the wick.', facing='north')
    let_hang(k)


# 2. The Lamp Store

def eight(dx, dz):
    """How far out a cell lies, measured in the shape of an eight sided tower."""
    return max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * 0.7071)


def corner_of(dx, dz):
    """How near a cell is to a corner of the eight sides, 0 on the corner."""
    a = math.degrees(math.atan2(dz, dx)) % 45
    return abs(a - 22.5)


def shell_eight(k, cx, y, cz, r, block, rib=None, thick=1.0):
    n = int(r) + 2
    for dx in range(-n, n + 1):
        for dz in range(-n, n + 1):
            d = eight(dx, dz)
            if r - thick < d <= r or d <= r and thick <= 1 and max(eight(dx + 1, dz), eight(dx - 1, dz), eight(dx, dz + 1), eight(dx, dz - 1)) > r:
                k.set(cx + dx, y, cz + dz, rib if rib and corner_of(dx, dz) < 26 / r else block)
    return k


def disc_eight(k, cx, y, cz, r, block, inner=0.0):
    n = int(r) + 1
    for dx in range(-n, n + 1):
        for dz in range(-n, n + 1):
            if inner <= eight(dx, dz) <= r:
                k.set(cx + dx, y, cz + dz, block)
    return k


def lamp_store(c):
    """A street lamp as tall as a church. The shop was built round its post, one stair goes up through all of it and out along the arm and into the lantern."""
    k = Potter(c.build('almost_lamp_store', (58, 75, 58), 'where the lamps of the small floors came from. It is a lamp itself. Whoever lived here carried the others out one at a time. The last of them never lit'),
               grain=(2.6, 1.8))
    F, PX, PZ, LX, LZ = 16, 17, 29, 42, 29
    BRASS, SHINE, CHASED = 'waxed_cut_copper', 'waxed_copper_block', 'waxed_chiseled_copper'
    ROOF, TILE = {'waxed_weathered_cut_copper': 5, 'waxed_oxidized_cut_copper': 2}, {'waxed_weathered_cut_copper_stairs': 5, 'waxed_oxidized_cut_copper_stairs': 2}
    FRAME, BOARD, PLASTER = 'stripped_dark_oak_log', 'dark_oak_planks', {'stripped_birch_wood[axis=y]': 5, 'birch_planks': 2}
    BARS, GRATE = 'waxed_copper_bars', 'waxed_copper_grate'

    # The ground, and what grows where the light falls.
    root(k, 23, 29, 20.3, F, 15, seed=11, flat=0.9)
    for x in range(26, 46):
        for z in range(17, 42):
            d = math.hypot(x - LX, z - LZ) + 1.6 * noise(x, z, 3, 4)
            if d < 10.5 and k.get(x, F, z):
                k.set(x, F, z, 'grass_block')
                if d < 9.4 and (x * 7 + z * 3 + x * z) % 4 == 0 and abs(z - 29) > 2:
                    k.set(x, F + 1, z, ('short_grass', 'dandelion', 'oxeye_daisy', 'short_grass', 'orange_tulip', 'poppy')[(x + z * 5) % 6])

    # The shop. Each floor is a little wider than the one under it.
    for y in range(F, F + 8):
        for x in range(8, 27):
            for z in range(20, 39):
                if x in (8, 26) or z in (20, 38):
                    k.set(x, y, z, 'polished_blackstone_bricks' if y < F + 2 else BOARD)
    k.fill(9, F, 21, 25, F, 37, {'polished_andesite': 3, 'smooth_stone': 2})
    for x in (8, 14, 20, 26):
        for z in (20, 38):
            k.fill(x, F + 1, z, x, F + 7, z, FRAME + '[axis=y]')
    for z in (26, 32):
        for x in (8, 26):
            k.fill(x, F + 1, z, x, F + 7, z, FRAME + '[axis=y]')
    for y in range(F + 8, F + 16):
        for x in range(7, 28):
            for z in range(19, 40):
                if x in (7, 27) or z in (19, 39):
                    k.set(x, y, z, FRAME + '[axis=%s]' % ('z' if x in (7, 27) else 'x') if y in (F + 8, F + 15) else PLASTER)
    for i in (0, 5, 10, 15, 20):
        for x, z in ((7 + i, 19), (7 + i, 39), (7, 19 + i), (27, 19 + i)):
            k.fill(x, F + 9, z, x, F + 14, z, FRAME + '[axis=y]')
    for i in range(1, 20, 2):
        k.set(7 + i, F + 7, 19, 'dark_oak_stairs[facing=south,half=top]').set(7 + i, F + 7, 39, 'dark_oak_stairs[facing=north,half=top]')
        k.set(7, F + 7, 19 + i, 'dark_oak_stairs[facing=east,half=top]').set(27, F + 7, 19 + i, 'dark_oak_stairs[facing=west,half=top]')
    k.fill(8, F + 8, 20, 26, F + 8, 38, 'spruce_planks').fill(8, F + 16, 20, 26, F + 16, 38, 'spruce_planks')

    # The roof is steep and stops short, for the lamp comes out of it.
    y, w = F + 16, 12
    while w > 5:
        for flat_ in (0, 1) if w < 11 else (0,):
            for i in range(-w, w + 1):
                for x, z, way in ((PX + i, PZ - w, 'south'), (PX + i, PZ + w, 'north'), (PX - w, PZ + i, 'east'), (PX + w, PZ + i, 'west')):
                    if flat_ or abs(i) < w or w > 10:
                        k.set(x, y, z, ROOF if not flat_ and w < 11 else '%s[facing=%s]' % ('waxed_weathered_cut_copper_stairs' if (x * 3 + z * 5 + y * 7) % 7 > 1 else 'waxed_oxidized_cut_copper_stairs', way))
                    if abs(i) < w and w < 12:
                        k.soft(x, y - 1, z, 'dark_oak_planks')
            for x, z in ((PX - w, PZ - w), (PX + w, PZ - w), (PX - w, PZ + w), (PX + w, PZ + w)):
                k.set(x, y, z, BRASS)
            y += 1
        w -= 1
    TOP = y
    k.fill(PX - 6, TOP, PZ - 6, PX + 6, TOP, PZ + 6, BRASS)
    for i in range(-6, 7):
        for x, z in ((PX + i, PZ - 6), (PX + i, PZ + 6), (PX - 6, PZ + i), (PX + 6, PZ + i)):
            k.set(x, TOP + 1, z, BRASS if abs(i) == 6 else BARS)
    for x in (PX - 6, PX + 6):
        for z in (PZ - 6, PZ + 6):
            k.set(x, TOP + 2, z, BRASS).set(x, TOP + 3, z, 'waxed_copper_lantern')

    # The post, with the stair round it.
    for y, r in ((F + 8, 4.95), (F + 16, 4.95), (TOP, 4.7)):
        k.disc(PX, y, PZ, r, 'air')
    ARM = 61
    for y in range(F + 1, ARM + 6):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                k.set(PX + dx, y, PZ + dz, CHASED if y in (F + 1, F + 9, F + 17, TOP + 1, ARM - 3) else SHINE if dx * dz == 0 else BRASS)
    disc = [(x, z) for x in range(PX - 7, PX + 8) for z in range(PZ - 7, PZ + 8) if math.hypot(x - PX, z - PZ) < 6.4]
    for x, z in disc:
        k.set(x, ARM, z, BRASS)
        if math.hypot(x - PX, z - PZ) > 5.4:
            k.set(x, ARM - 1, z, 'waxed_cut_copper_slab[type=top]').set(x, ARM + 1, z, BARS)
    winding(k, PX, PZ, 2.2, 4.4, F + 1, TOP, 'dark_oak_slab', per=10, turn=0.5)
    end = (0.5 + (TOP - F) / 10) % 1
    winding(k, PX, PZ, 2.2, 4.4, TOP + 1, ARM, 'waxed_cut_copper_slab', per=(ARM - TOP) / (1 + (1 - end) % 1), turn=end, rail=BARS, stringer='waxed_cut_copper_slab[type=top]')
    k.disc(PX, ARM + 6, PZ, 2.3, BRASS).disc(PX, ARM + 7, PZ, 1.1, SHINE).ball(PX, ARM + 10, PZ, 2.7, SHINE).set(PX, ARM + 13, PZ, BRASS).set(PX, ARM + 14, PZ, 'waxed_lightning_rod[facing=up]')

    # Dormers on all four sides.
    name_of = {v: n for n, v in DIRS.items()}
    for out in DIRS:
        def put(a, b, y, block):
            dx, dz = k.way(out, a, b)
            k.set(PX + dx, y, PZ + dz, block)
        side = name_of[k.way(out, 0, 1)]
        for a in range(5, 11):
            for b in range(-2, 3):
                for y in range(F + 17, F + 23):
                    if (y < F + 22 or abs(b) < 2) and (abs(b) < 2 or a >= 11 - (y - F - 16) // 2):
                        put(a, b, y, FRAME + '[axis=y]' if abs(b) == 2 else BOARD if a == 10 else 'air')
        for b in (-1, 0, 1):
            for y in range(F + 18, F + 21):
                put(10, b, y, 'glass_pane')
        for a in range(5, 12):
            for b in range(-3, 4):
                y = F + 24 - abs(b)
                if b:
                    put(a, b, y, 'waxed_weathered_cut_copper_stairs[facing=%s]' % (side if b < 0 else BACK[side]))
                    if abs(b) < 3 and a < 11:
                        put(a, b, y - 1, 'dark_oak_planks')
                else:
                    put(a, b, y, 'waxed_cut_copper_slab[type=bottom]')
                    put(a, b, y - 1, BRASS)
        dx, dz = k.way(out, 7, 0)
        hung(k, PX + dx, F + 21, PZ + dz, 'waxed_copper_lantern[hanging=true]')

    # The arm, with the brass scrolls under it.
    for x in range(PX - 13, LX + 5):
        if x > PX + 4 or x < PX - 5:
            k.set(x, ARM - 1, PZ, BRASS)
            for z in (PZ - 1, PZ, PZ + 1):
                k.set(x, ARM, z, BRASS if x > PX else 'air')
            for z in (PZ - 2, PZ + 2):
                if x > PX + 5:
                    k.set(x, ARM, z, 'waxed_cut_copper_slab[type=top]').set(x, ARM + 1, z, BARS)
    for z in range(PZ - 2, PZ + 3):
        k.set(LX + 5, ARM, z, 'waxed_cut_copper_slab[type=top]').set(LX + 5, ARM + 1, z, BARS)
    for x in (PX + 9, PX + 15, PX + 21, LX + 5):
        for z in (PZ - 2, PZ + 2):
            k.set(x, ARM, z, BRASS).set(x, ARM + 1, z, BRASS).set(x, ARM + 2, z, 'waxed_copper_lantern')
    for x, z in ((PX - 4, PZ - 4), (PX - 4, PZ + 4), (PX + 4, PZ - 4), (PX + 4, PZ + 4)):
        k.set(x, ARM + 1, z, BRASS).set(x, ARM + 2, z, 'waxed_copper_lantern')
    k.air(PX + 5, ARM + 1, PZ - 1, PX + 7, ARM + 3, PZ + 1)
    def scroll(cx, cy, r0, r1, a0, a1, block=BRASS, n=260):
        for i in range(n + 1):
            t = i / n
            a, r = math.radians(a0 + (a1 - a0) * t), r0 + (r1 - r0) * t
            k.set(round(cx + r * math.cos(a)), round(cy + r * math.sin(a)), PZ, block)
    scroll(PX + 17, ARM - 17, 16, 16, 180, 92)
    scroll(PX + 17, ARM - 17, 15, 15, 176, 96, SHINE)
    scroll(PX + 17, ARM - 5, 4, 1.2, 90, -330)
    scroll(PX + 5.5, ARM - 5, 2.6, 2.6, 0, 360)
    scroll(PX - 9, ARM - 5, 4, 1.2, 80, 500)
    k.ball(PX - 13, ARM - 1, PZ, 1.5, SHINE)
    for x, n in ((PX + 9, 7), (PX + 13, 4), (PX - 11, 6)):
        k.fill(x, ARM - 1 - n, PZ, x, ARM - 2, PZ, 'waxed_copper_chain[axis=y]').set(x, ARM - 2 - n, PZ, 'waxed_copper_lantern[hanging=true]')

    # The lantern itself.
    LF, GY = 31, 46
    PANE = 'white_stained_glass'
    disc_eight(k, LX, LF, LZ, 5.9, BRASS)
    shell_eight(k, LX, LF, LZ, 6.9, 'waxed_cut_copper_slab[type=top]', BRASS)
    for y, r in ((LF - 1, 4.7), (LF - 2, 3.2), (LF - 3, 1.8)):
        disc_eight(k, LX, y, LZ, r, BRASS)
    k.set(LX, LF - 4, LZ, SHINE).set(LX, LF - 5, LZ, 'waxed_lightning_rod[facing=down]')
    for y in range(LF + 1, GY):
        r = 5.9 + 1.7 * (y - LF - 1) / (GY - LF - 2)
        shell_eight(k, LX, y, LZ, r, {BRASS: 1, 'waxed_copper_bulb[lit=true]': 1} if y in (LF + 1, GY - 1) else PANE, SHINE)
    disc_eight(k, LX, GY, LZ, 8.0, GRATE, 4.6)
    shell_eight(k, LX, GY, LZ, 8.8, BRASS, SHINE, 1.6)
    for i, r in enumerate((9.8, 9.0, 8.0, 6.9, 5.8, 4.8, 3.9, 3.2)):
        shell_eight(k, LX, GY + 1 + i, LZ, r, ROOF, BRASS, 1.9)
    shell_eight(k, LX, GY, LZ, 9.8, 'waxed_weathered_cut_copper_slab[type=top]', BRASS)
    for y in range(GY + 9, GY + 12):
        shell_eight(k, LX, y, LZ, 2.7, GRATE if y == GY + 10 else BRASS, BRASS)
    disc_eight(k, LX, GY + 12, LZ, 3.4, BRASS)
    disc_eight(k, LX, GY + 13, LZ, 2.4, BRASS)
    for x in (LX - 2, LX + 2):
        k.fill(x, GY + 1, LZ, x, ARM - 1, LZ, SHINE)
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        x, z = round(LX + 9.2 * math.cos(a)), round(LZ + 9.2 * math.sin(a))
        n = 1 + i % 3
        k.fill(x, GY - n, z, x, GY - 1, z, 'waxed_copper_chain[axis=y]').set(x, GY - 1 - n, z, 'waxed_copper_lantern[hanging=true]')
    # A candle that has run, and its flame.
    for x in range(LX - 3, LX + 4):
        for z in range(LZ - 3, LZ + 4):
            d = math.hypot(x - LX, z - LZ)
            if d < 2.4:
                high = 6 if d < 1.5 else 5 + (x * 3 + z * 5) % 2
                k.fill(x, LF + 1, z, x, LF + high, z, {'bone_block[axis=y]': 3, 'calcite': 2, 'smooth_quartz': 2}).set(x, LF + high, z, PEARL)
            elif d < 3.3 and (x * 5 + z * 7) % 3 == 0:
                k.fill(x, LF + 1, z, x, LF + 1 + (x + z) % 3, z, 'calcite')
    k.set(LX, LF + 7, LZ, 'dark_oak_log[axis=y]').set(LX, LF + 8, LZ, 'dark_oak_log[axis=y]')
    for y, r in ((LF + 8, 1.5), (LF + 9, 2.1), (LF + 10, 2.3), (LF + 11, 2.0), (LF + 12, 1.6), (LF + 13, 1.1), (LF + 14, 0.8)):
        for x in range(LX - 3, LX + 4):
            for z in range(LZ - 3, LZ + 4):
                d = math.hypot(x - LX, z - LZ)
                if d < r and k.empty(x, y, z):
                    k.set(x, y, z, 'shroomlight' if y < LF + 9 or y == LF + 9 and d > 1.5 else WAX)
    # Down the neck, over the flame, round the wall.
    k.air(LX - 1, GY + 1, LZ, LX - 1, ARM + 1, LZ).ladder(LX - 1, LZ, GY + 1, ARM, 'east', back=False)
    k.fill(LX - 1, GY, LZ, LX, GY, LZ + 5, GRATE)
    for z in range(LZ + 1, LZ + 5):
        for x in (LX - 2, LX + 1):
            k.set(x, GY, z, 'waxed_cut_copper_slab[type=top]').set(x, GY + 1, z, BARS)
    winding(k, LX, LZ, 3.5, 4.9, LF + 1, GY, 'waxed_cut_copper_slab', per=15, turn=0.68, clear=3)
    # The cord that turns it off.
    k.fill(LX - 5, F + 3, LZ, LX - 5, LF - 1, LZ, 'white_wool').ladder(LX - 4, LZ, F + 2, LF, 'east', back=False).set(LX - 5, F + 2, LZ, SHINE)
    k.set(LX - 4, LF + 1, LZ, 'air').set(LX - 4, F + 1, LZ, 'birch_stairs[facing=west]').set(LX - 5, F + 1, LZ, SHINE).set(LX - 5, F, LZ, BRASS)
    # The glass takes the light of the flame.
    for i in range(8):
        a = math.radians(45 * i)
        for y in range(LF + 3, GY - 1, 4):
            k.soft(round(LX + 5 * math.cos(a)), y, round(LZ + 5 * math.sin(a)), 'light[level=15]')
    for x, z in ((LX - 5, LZ - 1), (LX - 5, LZ + 1), (LX - 6, LZ)):
        k.set(x, F + 2, z, SHINE)

    # The shop window, with the stock in it.
    for z0, z1 in ((21, 26), (32, 37)):
        k.fill(27, F + 1, z0, 28, F + 1, z1, BOARD).fill(28, F + 2, z0, 28, F + 5, z1, 'glass_pane').fill(27, F + 2, z0, 27, F + 5, z0, 'glass_pane').fill(27, F + 2, z1, 27, F + 5, z1, 'glass_pane')
        k.fill(28, F + 1, z0, 28, F + 5, z0, FRAME + '[axis=y]').fill(28, F + 1, z1, 28, F + 5, z1, FRAME + '[axis=y]').fill(27, F + 6, z0, 28, F + 6, z1, BRASS)
        k.fill(29, F + 6, z0, 29, F + 6, z1, 'waxed_cut_copper_slab[type=bottom]').fill(28, F + 7, z0, 28, F + 7, z1, 'waxed_cut_copper_slab[type=bottom]')
        k.air(26, F + 2, z0 + (z0 == 21), 26, F + 5, z1 - (z1 == 37))
        for z in range(z0 + 1, z1):
            k.set(27, F + 2, z, ('lantern', 'waxed_copper_lantern', 'candle[candles=4,lit=true]')[z % 3]).set(27, F + 3, z, 'dark_oak_slab[type=top]').set(27, F + 4, z, ('orange_candle[candles=3,lit=true]', 'lantern', 'waxed_copper_lantern')[z % 3])
    for z in (26, 32):
        k.fill(26, F + 1, z, 26, F + 7, z, FRAME + '[axis=y]')
    k.fill(26, F + 1, 27, 26, F + 6, 27, BOARD).fill(26, F + 1, 31, 26, F + 6, 31, BOARD).air(26, F + 1, 28, 26, F + 4, 30).fill(26, F + 5, 28, 26, F + 5, 30, FRAME + '[axis=z]').fill(26, F + 6, 28, 26, F + 6, 30, 'yellow_stained_glass_pane')
    for z, hinge in ((28, 'left'), (30, 'right')):
        for y, half in ((F + 1, 'lower'), (F + 2, 'upper')):
            k.set(26, y, z, 'dark_oak_door[facing=west,half=%s,hinge=%s,open=true]' % (half, hinge))
    k.set(27, F + 7, 29, BRASS).set(27, F + 6, 29, 'bell[attachment=ceiling,facing=east]')

    # Windows with light in them.
    for i in (2, 7, 12, 17):
        for x, z, out in ((7 + i, 19, 'north'), (7 + i, 39, 'south'), (7, 19 + i, 'west'), (27, 19 + i, 'east')):
            k.window(x, F + 10, z, out, 2, 3, 'glass_pane', sill='waxed_cut_copper_slab[type=top]', lintel='waxed_cut_copper_slab[type=bottom]')
    for i in (-10, -5, 0, 5, 10):
        for x, z in ((PX + i, PZ - 11), (PX + i, PZ + 11), (PX - 11, PZ + i), (PX + 11, PZ + i)):
            k.set(x, F + 15, z, 'waxed_copper_lantern[hanging=true]')
    for x, z, out in ((11, 20, 'north'), (23, 20, 'north'), (23, 38, 'south'), (8, 23, 'west'), (8, 35, 'west'), (8, 29, 'west')):
        k.window(x, F + 3, z, out, 3, 3, 'glass_pane', sill='waxed_cut_copper_slab[type=top]')
    k.air(16, F + 1, 20, 18, F + 4, 20).fill(16, F + 5, 20, 18, F + 5, 20, FRAME + '[axis=x]')

    # The wax house leans on the south side.
    WALL = {'bricks': 6, 'granite': 1}
    k.fill(13, F, 39, 24, F, 45, 'bricks').fill(13, F + 1, 39, 13, F + 6, 45, WALL).fill(24, F + 1, 39, 24, F + 6, 45, WALL).fill(13, F + 1, 45, 24, F + 4, 45, WALL)
    for z in range(40, 48):
        n = 14 - (z - 40)
        y, half = F + n // 2, 'bottom' if n % 2 == 0 else 'top'
        for x in range(12, 26):
            k.fill(x, y + 1, z, x, F + 7, z, 'air')
            k.set(x, y, z, ('waxed_weathered_cut_copper_slab', 'waxed_weathered_cut_copper_slab', 'waxed_oxidized_cut_copper_slab')[(x * 3 + z) % 3] + '[type=%s]' % half)
    k.air(14, F + 1, 39, 23, F + 6, 39).air(16, F + 1, 38, 18, F + 4, 38).fill(16, F + 5, 38, 18, F + 5, 38, FRAME + '[axis=x]')
    k.window(18, F + 2, 45, 'south', 4, 2, 'glass_pane').window(13, F + 2, 42, 'west', 2, 2, 'glass_pane')
    k.fill(21, F + 1, 43, 24, F + 4, 46, WALL).fill(22, F + 5, 44, 23, F + 21, 45, WALL).fill(21, F + 22, 43, 24, F + 22, 46, 'brick_slab[type=bottom]').set(22, F + 22, 44, 'campfire[lit=true]').set(23, F + 22, 45, 'campfire[lit=true]')
    k.air(22, F + 1, 43, 23, F + 2, 44).set(22, F + 1, 44, 'campfire[lit=true]').set(23, F + 1, 44, 'campfire[lit=true]')
    k.fill(15, F + 1, 41, 19, F + 1, 44, 'bricks').fill(16, F + 1, 41, 18, F + 1, 43, 'campfire[lit=true]')
    for x in range(15, 20):
        for z in range(40, 45):
            d = math.hypot(x - 17, z - 42.4)
            if d < 2.5:
                k.set(x, F + 2, z, SHINE).set(x, F + 3, z, SHINE if d > 1.5 else 'honey_block')
    k.set(20, F + 1, 40, 'birch_stairs[facing=west]').set(20, F + 1, 43, 'honeycomb_block').set(14, F + 1, 44, 'honeycomb_block').set(14, F + 2, 44, 'honeycomb_block').set(14, F + 1, 43, 'barrel[facing=up]')
    hung(k, 15, F + 5, 40, 'waxed_copper_lantern[hanging=true]')

    # Shelves full of lamps, a counter, and room to walk round the post.
    stock = ('lantern', 'waxed_copper_lantern', 'candle[candles=3,lit=true]', 'lantern', 'white_candle[candles=4,lit=true]', 'waxed_copper_lantern', 'yellow_candle[candles=2,lit=true]')
    def rack(x, z, way):
        k.set(x, F + 1, z, 'barrel[facing=%s]' % way)
        for j, y in enumerate((F + 2, F + 4, F + 6)):
            if j:
                k.set(x, y - 1, z, 'dark_oak_slab[type=top]')
            if (x * 5 + z * 3 + j * 4) % 9:
                k.set(x, y, z, stock[(x * 2 + z * 3 + j * 3) % 7])
    for x in list(range(13, 16)) + [19, 20, 21]:
        rack(x, 21, 'south')
    for x in (12, 13, 14, 19, 20, 21):
        rack(x, 37, 'north')
    for z in (26, 27, 31, 32):
        rack(9, z, 'east')
    k.fill(19, F + 1, 35, 24, F + 1, 35, 'dark_oak_slab[type=top]').set(19, F + 1, 35, BOARD).set(22, F + 1, 35, BOARD).set(23, F + 2, 35, 'bell[attachment=floor,facing=north]').set(20, F + 2, 35, 'candle[candles=2,lit=true]').set(24, F + 1, 37, 'barrel[facing=up]')
    k.bench(10, F + 1, 21, 'south', 2, 'dark_oak_stairs').set(24, F + 1, 21, 'decorated_pot').set(23, F + 1, 21, 'barrel[facing=up]')
    for i, (x, z) in enumerate(((22, 23), (23, 23), (22, 24), (23, 24))):
        k.set(x, F + 1, z, 'dark_oak_slab[type=top]').set(x, F + 2, z, '%s_candle[candles=%d,lit=true]' % (('lime', 'light_blue', 'magenta', 'cyan')[i], 1 + i))
    k.rug(22, 28, 25, 30, F + 1, 'green', 'brown')
    for x, z in ((23, 21), (11, 23), (23, 34), (11, 35)):
        hung(k, x, F + 6, z, 'waxed_copper_lantern[hanging=true]')

    # The dipping room.
    y = F + 9
    for z in (22, 24):
        k.fill(11, y + 5, z, 23, y + 5, z, FRAME + '[axis=x]')
        for x in range(12, 23):
            if (x * 3 + z) % 5:
                k.set(x, y + 4, z, 'end_rod[facing=down]')
        for x in (11, 23):
            k.fill(x, y, z, x, y + 4, z, 'dark_oak_fence')
    for x in range(13, 23, 3):
        k.set(x, y, 21, 'cauldron').set(x + 1, y, 21, 'honeycomb_block')
    k.fill(8, y, 27, 8, y, 32, 'dark_oak_slab[type=top]').set(8, y, 27, BOARD).set(8, y, 32, BOARD).set(8, y + 1, 28, 'white_wool').set(8, y + 1, 29, 'white_carpet').set(8, y + 1, 31, 'red_candle[candles=2,lit=true]').set(9, y, 33, 'loom[facing=east]').set(8, y, 34, 'white_wool').set(8, y + 1, 34, 'white_wool').set(8, y, 35, 'white_wool')
    k.fill(24, y, 37, 26, y, 38, 'honeycomb_block').fill(25, y + 1, 38, 26, y + 1, 38, 'honeycomb_block').set(26, y, 36, 'honeycomb_block').crates(11, y, 37, 5, spread=1)
    k.bench(26, y, 27, 'west', 4, 'dark_oak_stairs')
    for x, z in ((10, 21), (24, 22), (10, 36), (23, 35), (24, 29), (10, 28)):
        hung(k, x, F + 14, z, 'waxed_copper_lantern[hanging=true]')
    # The attic is for the finished ones.
    y = F + 17
    for z in (PZ - 7, PZ + 7):
        k.fill(PX - 6, y + 3, z, PX + 6, y + 3, z, FRAME + '[axis=x]')
        for x in range(PX - 6, PX + 7):
            if x % 4:
                k.set(x, y + 2, z, stock[x % 2] + '[hanging=true]')
        for x in (PX - 6, PX + 6):
            k.fill(x, y, z, x, y + 2, z, 'dark_oak_fence')
    k.crates(23, y, 35, 6, spread=1).crates(11, y, 23, 5, spread=1)

    # The young ones stand out at the back until they are ready.
    k.fill(14, F, 12, 31, F, 16, {'coarse_dirt': 3, 'packed_mud': 1})
    for j, z in enumerate((12, 14, 16)):
        for i in range(9):
            x = 14 + i * 2 + j % 2
            k.fill(x, F, z, x, F + i // 3, z, POST if i > 2 else 'coarse_dirt').set(x, F, z, 'coarse_dirt').set(x, F + 1 + i // 3, z, 'candle[candles=%d,lit=%s]' % (1 + min(3, i // 2), 'true' if i == 8 or (i, j) == (6, 1) else 'false'))
    k.set(12, F + 1, 15, 'cauldron').set(12, F + 1, 17, 'composter')
    k.path([(29, 29), (33, 30), (34, 38), (28, 46), (25, 49)], 2, {'polished_andesite': 3, 'smooth_stone': 2, 'andesite': 1}, y=F).path([(17, 18), (17, 17)], 3, {'polished_andesite': 3, 'andesite': 1}, y=F)
    k.bench(36, F + 1, 22, 'south', 3, 'dark_oak_stairs').set(5, F + 1, 26, 'barrel[facing=up]').set(5, F + 1, 25, 'barrel[facing=west]').set(6, F + 1, 25, 'barrel[facing=up]').set(5, F + 2, 25, 'waxed_copper_lantern')

    # And these were carried out, one at a time, as far as they would go.
    CX, CZ, R, N = 28.5, 28.5, 25.3, 12
    spots = []
    for i in range(N + 1):
        a = math.radians(98 - 200 * i / N)
        spots.append((CX + R * math.cos(a), round(F - F * i / N), CZ + R * math.sin(a)))
    for i in range(N * 40 + 1):
        t = i / 40
        n = min(N - 1, int(t))
        u = min(1.0, max(0.0, (t - n - 0.3) / 0.4))
        h = round(2 * (spots[n][1] + (spots[n + 1][1] - spots[n][1]) * u)) / 2
        a = math.radians(98 - 200 * t / N)
        for dr in (-0.5, 0.5):
            x, z = round(CX + (R + dr) * math.cos(a)), round(CZ + (R + dr) * math.sin(a))
            if k.empty(x, math.floor(h), z) and k.empty(x, math.floor(h) + 1, z) and k.empty(x, math.floor(h) - 1, z):
                k.set(x, math.floor(h), z, STEP)
                if h % 1:
                    k.set(x, math.floor(h) + 1, z, 'smooth_quartz_slab[type=bottom]')
    for i, (x, y, z) in enumerate(spots):
        root(k, x, z, 2.7, y, 3, (LAWN, 'birch_planks', DUST, LAWN, BACKING)[i % 5], seed=i, flat=1, ores=0, keep=(lambda a, b: a + b > 27) if i == N else None)
        k.air(round(x) - 2, y + 1, round(z) - 2, round(x) + 2, y + 3, round(z) + 2)
        if i < N:
            post_lamp(k, round(x), y + 1, round(z), n=max(1, 4 - i // 3))
    x, y, z = spots[N]
    k.set(round(x) + 1, y + 1, round(z), POST).set(round(x) + 1, y + 2, round(z), 'candle[candles=1,lit=false]')
    k.fill(24, F, 49, 25, F, 52, STEP).fill(round(x), 0, 0, round(x) + 1, 0, 2, STEP)

    k.stand(LX + 3, LF + 1, LZ + 3, 120, 'gleamhold')
    k.note(22, F + 1, 34, 'Stock', 'I have more lamps than floors. I light them one at a time and carry them out. Each one is a small yes.',
           'The big one was here first. I put a shop round it so that it would look less alone.', facing='north')
    k.note(20, F + 1, 42, 'Wicks', 'Wax I can make. Wicks I counted twice and then stopped counting.', 'There is a pair of scissors in the drawer for them. They are very sharp. Be nice to them.', facing='west')
    k.note(12, F + 1, 13, 'Seedlings', 'The small ones stand out here until they are ready. I water them. I do not know if it helps.', facing='north')
    k.note(LX - 3, LF + 1, LZ + 3, 'The Cord', 'This is the cord that turns it off. I have never pulled it. Now and then I check that it is still there.', facing='east')
    k.note(round(x), y + 1, round(z) + 2, 'The Fifty Second', 'This was to be number fifty two. The wick took and then thought better of it. I sat with it for a while.',
           'I am going back for a better match. If you find it lit then I found one.', facing='south')
    k.loot(LX - 1, LF + 1, LZ - 4, 'south', 'almost_lamp_store').loot(24, F + 17, 23, 'west', 'almost_lamp_store', 'barrel').loot(round(x) + 1, y + 1, round(z) + 1, 'south', 'almost_lamp_store')
    let_hang(k)


# 3. The Window Seat

GLASSW, FANY = 17, 25
COLUMNS, STOREYS = ((-16, -9), (-7, -1), (1, 7), (9, 16)), ((5, 10), (12, 17), (19, 24))
LOST, FLOWN = ((0, 1), (1, 0), (2, 1), (2, 2), (3, 0)), (1, 3, 4)


def morning(u, v):
    """The view that used to be there, as the colour of the glass at u blocks from the middle and v over the floor: the sun comes up behind some hills, and there is a house, a tree
    and a brook."""
    r, a = math.hypot(u, v - FANY), math.degrees(math.atan2(v - FANY, u))
    if v >= FANY - 1:
        if r < 6.6:
            return 'white' if r < 3.4 else 'yellow'
        ray = int((a + 7.5) // 15) % 2
        if r < 10.2:
            return 'orange' if ray else 'yellow'
        if any(((u - cx) / w) ** 2 + ((v - cy) / h) ** 2 < 1 for cx, cy, w, h in ((-10, 34.4, 4.2, 1.6), (-7.5, 35.6, 2.6, 1.7), (11, 31.6, 4.2, 1.5), (13, 32.6, 2.4, 1.6))):
            return 'white'
        return 'yellow' if not ray and r < 13.6 else 'light_blue'
    if -14 <= u <= -4 and 7 <= v <= 14:
        return 'brown' if -11 <= u <= -9 and v <= 10 else 'yellow' if v in (12, 13) and u in (-13, -12, -6, -5) else 'white'
    if 15 <= v <= 21 and abs(u + 9) <= 6.6 - (v - 15):
        return 'red'
    if u in (-6, -5) and 17 <= v <= 22:
        return 'brown'
    if math.hypot(u - 11.5, (v - 17) * 0.95) < 4.8:
        return 'lime' if math.hypot(u - 10, v - 18.6) < 1.7 else 'green'
    if u in (11, 12) and 6 <= v <= 13:
        return 'brown'
    if v < 15 and abs(u - 2.4 - 3.2 * math.sin((v - 5) * 0.42)) < 3.0 - v * 0.16:
        return 'light_blue' if (u + v) % 5 else 'white'
    if v > 19.4 + 1.8 * math.sin(u * 0.32 + 1.2):
        return 'yellow' if abs(u) < 8 else 'pink'
    if v > 15 + 2.0 * math.sin(u * 0.25 + 2.9):
        return 'cyan'
    if v > 10.4 + 1.5 * math.sin(u * 0.3 + 0.4):
        return 'green' if u < 5 else 'lime'
    if v < 9 and (u * 7 + v * 11) % 9 == 0:
        return ('pink', 'magenta', 'yellow')[(u + v) % 3]
    return 'lime' if u < 5 or v < 7 or (u + v) % 4 == 0 else 'yellow'


def daylight(colour):
    """What stands behind a pane so that it is still day in it."""
    return WAX if colour in ('yellow', 'orange', 'brown', 'red') else 'verdant_froglight[axis=y]' if colour in ('lime', 'green') else PEARL


def leading(u, v):
    """The white bars between the panes, 1 for a thin one, 2 for a thick one and 0 for glass."""
    if v <= FANY:
        return 2 if abs(u) == GLASSW or v in (4, FANY) or u == 0 else 1 if abs(u) == 8 or v in (11, 18) else 0
    r = math.hypot(u, v - FANY)
    if r > GLASSW - 0.6:
        return 2
    a = math.degrees(math.atan2(v - FANY, u))
    return 1 if abs(r - 8.4) < 0.5 or r > 8.4 and any(abs(math.sin(math.radians(a - b))) * r < 0.5 for b in (30, 60, 90, 120, 150)) else 0


def pane_of(u, v):
    """Which pane a piece of glass belongs to: a column and a storey, or a slice of the fan. None for the sun."""
    if v < FANY:
        return next(((i, j) for i, (a, b) in enumerate(COLUMNS) for j, (e, f) in enumerate(STOREYS) if a <= u <= b and e <= v <= f), None)
    return int(math.degrees(math.atan2(v - FANY, u)) // 30) if math.hypot(u, v - FANY) > 8.4 else None


def nothing(k, keep):
    """Has the game clear whatever hangs in the columns where keep(x, z) holds and nothing is drawn: a light that is out, at the very bottom."""
    used = {(x, z) for (x, y, z), role in k.b.grid.items() if role != 'air'}
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            if (x, z) not in used and keep(x, z):
                k.set(x, 0, z, 'light[level=0]')
    return k


def window_seat(c):
    """One wall of a large room stands at the edge of a floor with the window still in it. In the panes that are left it is still that morning. Where one fell out there is what is
    there now."""
    k = Potter(c.build('almost_window_seat', (63, 73, 47), 'where the one who kept the diary sat. The glass still has the last morning in it: hills, a house and a sun that does not get '
                       'any higher. Half the panes have come out and in those there is what is there now'), grain=(3.0, 1.8))
    F, CX, ZO, ZI = 18, 31, 14, 20
    BRICK, CORE = {'bricks': 7, 'granite': 1, 'mud_bricks': 1}, {'bricks': 3, 'mud_bricks': 2, 'packed_mud': 1}
    STONE, WHITE, DARK, WOOD = 'stone_bricks', 'smooth_quartz', 'dark_oak_planks', 'spruce_planks'
    TOP = 48

    def crest(dx):
        """How high the wall still stands: whole to the left, broken along the arch and down to the right."""
        n = noise(dx * 1.0 + 60, 3, 2.4, 5)
        if dx < -26:
            return 26 + 9 * n - 8 * (-27 - dx)
        if dx <= 7:
            return TOP
        if dx <= 19:
            return FANY + math.sqrt(max(0.0, 20.5 ** 2 - dx * dx)) + (1.6 if n > 0.62 else 0)
        return 33 - (dx - 20) * 1.1 + 3.2 * n if dx < 26 else 17 * n + 4 if dx < 29 else 0

    # What is left of the ground: a root, joists on it and boards on those.
    root(k, CX, 27, 26, F - 2, 16, skin=BACKING, seed=21, squash=0.57, flat=1)
    def end_of(dx):
        return 13 + 30 * max(0.0, 1 - (abs(dx) / 29.6) ** 2.6) ** 0.5
    for z in (22, 27, 32, 37):
        for dx in range(-28, 29):
            if end_of(dx) > z + 1.5:
                k.set(CX + dx, F - 1, z, 'stripped_dark_oak_log[axis=x]')
    for dx in range(-29, 30):
        board = (dx + 60) // 2
        stop = end_of(dx) + 2.6 * noise(board * 3.1, 7, 1.0, 8) - 1.0
        for z in range(ZO, min(45, int(stop) + 1)):
            u, v = dx - (z - ZI) * 0.22, (z - ZI) * 0.98
            lit = z > ZI and leading(round(u), round(v)) == 0 and v < FANY and pane_of(round(u), round(v)) not in LOST + (None,)
            k.set(CX + dx, F, z, 'birch_planks' if lit else 'stripped_spruce_wood[axis=z]' if (board * 7 + z // 5) % 6 == 0 else WOOD)

    # The wall. Its two jambs are thick enough for a stair.
    for dx in range(-29, 30):
        for z in range(ZO, ZI + 1):
            top = crest(dx) + (1.3 * noise(dx * 1.0, z * 1.0, 1.6, 12) if dx > 7 or dx < -26 else 0)
            for v in range(-3, int(top) + 1):
                if abs(dx) <= GLASSW and v >= 4 and (v <= FANY or math.hypot(dx, v - FANY) <= GLASSW + 0.4):
                    continue
                if z == ZO:
                    block = BRICK
                elif z == ZI:
                    block = DARK if v < 4 else ('smooth_sandstone', 'smooth_sandstone', 'light_blue_terracotta')[(dx + 60) % 3]
                    if 6 < v and (dx + 60) % 6 == 3 and v % 6 == 2:
                        block = 'pink_terracotta'
                else:
                    block = CORE
                k.set(CX + dx, F + v, z, STONE if v < 1 else block)
    # Round the arch: stone outside, white wood inside.
    for dx in range(-21, 22):
        for v in range(1, 47):
            r = math.hypot(dx, max(0, v - FANY))
            if not GLASSW + 0.4 < (r if v > FANY else abs(dx)) <= GLASSW + 3.4 or v > crest(dx):
                continue
            n = int(math.degrees(math.atan2(v - FANY, dx)) / 7.5 + 40) if v > FANY else v // 3
            block = STONE if n % 2 else 'smooth_stone'
            k.set(CX + dx, F + v, ZO, block).set(CX + dx, F + v, ZO - 1, block)
            if (r if v > FANY else abs(dx)) <= GLASSW + 2.4:
                k.set(CX + dx, F + v, ZI, WHITE).set(CX + dx, F + v, ZI + 1, 'quartz_block' if v % 9 == 0 else WHITE) if abs(dx) < 19 or v < FANY else k.set(CX + dx, F + v, ZI, WHITE)
    k.fill(CX - 1, F + 42, ZO - 2, CX + 1, F + 46, ZO - 2, 'chiseled_stone_bricks')
    # Corner stones, courses and two piers on the outside.
    for v in range(1, TOP + 1):
        for dx in (-26, -20, 20, 26):
            for i in range(2 if v % 4 < 2 else 1):
                x = dx + (i if dx in (-26, 20) else -i)
                if v <= crest(x) - 1:
                    k.set(CX + x, F + v, ZO, STONE)
    for dx in range(-29, 21):
        for v in (FANY, 44):
            if v < crest(dx) and k.get(CX + dx, F + v, ZO) and k.empty(CX + dx, F + v, ZO - 1):
                k.set(CX + dx, F + v, ZO - 1, 'stone_brick_stairs[facing=south,half=top]')
    for dx in (-23, 23):
        for v in range(-3, 21 if dx < 0 else 15):
            w = 1
            k.fill(CX + dx - w, F + v, ZO - (3 if v < 9 else 2), CX + dx + w, F + v, ZO - 1, BRICK if v > 0 else STONE)
        for x in range(CX + dx - 1, CX + dx + 2):
            k.set(x, F + 9, ZO - 3, 'stone_brick_stairs[facing=south]').set(x, F + (21 if dx < 0 else 15), ZO - 1, 'stone_brick_stairs[facing=south]').set(x, F + (21 if dx < 0 else 15), ZO - 2, 'stone_brick_stairs[facing=south]')

    # The glass.
    for u in range(-GLASSW, GLASSW + 1):
        for v in range(4, FANY + GLASSW + 1):
            if v > FANY and math.hypot(u, v - FANY) > GLASSW + 0.4:
                continue
            bar = leading(u, v)
            if bar:
                k.fill(CX + u, F + v, 15 - (bar > 1), CX + u, F + v, 17 + (bar > 1), WHITE)
                continue
            pane = pane_of(u, v)
            colour = morning(u, v)
            if pane in LOST or pane in FLOWN:
                near = min(abs(u - round(u + math.copysign(i, d))) for d in (-1, 1) for i in range(1, 9) if leading(round(u + math.copysign(i, d)), v)) if pane in LOST else 3
                high = min((i for i in range(1, 9) if leading(u, v + i)), default=9)
                low = min((i for i in range(1, 9) if leading(u, v - i)), default=9)
                splinter = near + high < 3.6 + 1.5 * noise(u, v, 1.7, 2) or pane not in ((1, 0), (0, 1)) and near + low < 3.2 + 1.5 * noise(u, v, 1.7, 4)
                if pane in FLOWN:
                    r = math.hypot(u, v - FANY)
                    splinter = noise(u, v, 2.0, 6) > 0.72 and (r > GLASSW - 2.6 or r < 10)
                if not splinter:
                    continue
            k.set(CX + u, F + v, 15, colour + '_stained_glass').set(CX + u, F + v, 16, daylight(colour)).set(CX + u, F + v, 17, colour + '_stained_glass')

    # Over the wall there is a walk behind a low parapet.
    for dx in range(-26, 8):
        k.set(CX + dx, F + TOP, ZO, STONE).set(CX + dx, F + TOP, ZI, STONE).fill(CX + dx, F + TOP - 1, ZO + 1, CX + dx, F + TOP - 1, ZI - 1, WOOD).air(CX + dx, F + TOP, ZO + 1, CX + dx, F + TOP + 3, ZI - 1)
        if (dx + 60) % 4 < 2 and dx < 5:
            k.set(CX + dx, F + TOP + 1, ZO, 'stone_brick_wall')
    for z in range(ZO, ZI + 1):
        k.fill(CX - 26, F + TOP, z, CX - 26, F + TOP + 1, z, STONE)

    # The left jamb: a door at the end of the seat, the stair, the gallery, the top.
    TX, TZ = CX - 22, 17
    k.fill(TX - 3, F + 4, TZ - 2, TX + 3, F + TOP - 1, TZ + 2, BRICK)
    for a, b in ((4, FANY), (FANY + 1, TOP - 1)):
        winding(k, TX, TZ, 1.0, 2.4, F + a, F + b, 'dark_oak_slab', per=4.4)
    k.disc(TX, F + TOP, TZ, 2.4, 'air').fill(TX, F + 4, TZ, TX, F + TOP + 1, TZ, 'stripped_dark_oak_log[axis=y]').set(TX, F + TOP + 2, TZ, 'lantern')
    for v in range(6, TOP, 6):
        k.set(TX, F + v, TZ, WAX)
    for v in (8, 15, 22, 30, 37, 44):
        k.set(TX, F + v, ZO, 'glass_pane').set(TX, F + v + 1, ZO, 'glass_pane').set(TX, F + v + 2, ZO, 'stone_brick_stairs[facing=south,half=top]').set(TX, F + v - 1, ZO - 1, 'stone_brick_slab[type=top]') if v > 21 else None
    for v in (4, FANY + 1):
        k.air(CX - 19, F + v, 18, CX - 17, F + v + 2, 19).fill(CX - 19, F + v - 1, 18, CX - 18, F + v - 1, 19, DARK)
        k.set(CX - 19, F + v, 19, 'dark_oak_fence').set(CX - 19, F + v + 1, 19, 'lantern') if v == 4 else None
    k.air(TX + 3, F + TOP, TZ - 1, TX + 3, F + TOP + 2, TZ + 1)

    # The seat, as long as the window, with a cushion for everybody.
    k.fill(CX - 17, F + 1, 18, CX + 17, F + 2, 20, DARK).fill(CX - 17, F + 3, 18, CX + 17, F + 3, 20, WOOD)
    for i, dx in enumerate(range(-16, 17, 4)):
        colour = ('red', 'light_blue', 'yellow', 'white', 'orange', 'lime', 'pink', 'cyan', 'magenta')[i]
        k.fill(CX + dx - 1, F + 3, 18, CX + dx + 1, F + 3, 20, colour + '_wool')
        if i not in (0, 7):
            k.set(CX + dx + (i % 2), F + 4, 18, ('white', 'red', 'cyan', 'brown', 'yellow')[i % 5] + '_carpet')
    for dx in range(-17, 18):
        k.set(CX + dx, F + 1, 21, DARK).set(CX + dx, F + 2, 21, 'barrel[facing=south]' if dx % 3 == 0 else 'dark_oak_trapdoor[facing=south,half=bottom,open=true]') if abs(dx) > 3 else None
    for i, z in enumerate((23, 22, 21)):
        for dx in range(-3, 4):
            k.fill(CX + dx, F + 1, z, CX + dx, F + i, z, DARK) if i else None
            k.set(CX + dx, F + 1 + i, z, 'dark_oak_stairs[facing=north]')
    for dx, what in ((-14, 'flower_pot'), (-5, 'candle[candles=3,lit=true]'), (5, 'cake[bites=1]'), (10, 'candle[candles=2,lit=true]'), (16, 'decorated_pot')):
        k.set(CX + dx, F + 4, 18, what)
    k.set(CX + 8, F + 4, 18, 'bookshelf').set(CX + 7, F + 4, 18, 'white_wool')

    # The gallery along the foot of the fan.
    k.fill(CX - 17, F + FANY, 18, CX + 17, F + FANY, 21, WOOD).fill(CX - 17, F + FANY, 21, CX + 17, F + FANY, 21, 'stripped_dark_oak_log[axis=x]').fill(CX - 16, F + FANY + 1, 21, CX + 16, F + FANY + 1, 21, 'dark_oak_fence')
    for dx in range(-16, 17, 8):
        k.set(CX + dx, F + FANY - 1, 20, 'dark_oak_stairs[facing=north,half=top]').set(CX + dx, F + FANY - 1, 21, 'dark_oak_stairs[facing=north,half=top]').set(CX + dx, F + FANY + 1, 21, 'stripped_dark_oak_log[axis=y]').set(CX + dx, F + FANY + 2, 21, 'candle[candles=2,lit=true]')
    k.set(CX - 3, F + FANY + 1, 19, 'spruce_stairs[facing=south]').set(CX - 2, F + FANY + 1, 20, 'spruce_slab[type=bottom]').set(CX + 9, F + FANY + 1, 20, 'cauldron').set(CX + 10, F + FANY + 1, 20, 'yellow_wool').set(CX - 14, F + FANY + 1, 20, 'barrel[facing=up]')

    # The right jamb: books, a ladder, and a room over it that has lost its roof.
    BX = CX + 22
    k.fill(BX - 3, F + 4, TZ - 2, BX + 3, F + FANY, TZ + 2, CORE).air(BX - 2, F + 4, TZ - 2, BX + 2, F + FANY - 1, TZ + 2).fill(BX - 2, F + 3, TZ - 2, BX + 2, F + 3, TZ + 2, WOOD)
    k.fill(BX - 2, F + FANY, TZ - 2, BX + 2, F + FANY, TZ + 2, WOOD).fill(BX + 3, F + 4, TZ, BX + 3, F + FANY, TZ, DARK).ladder(BX + 2, TZ, F + 4, F + FANY, 'west').air(BX - 2, F + FANY + 1, TZ - 2, BX + 2, F + 40, TZ + 2)
    for v in (4, FANY + 1):
        k.air(CX + 17, F + v, 18, CX + 19, F + v + 2, 19).fill(CX + 18, F + v - 1, 18, CX + 19, F + v - 1, 19, DARK)
    for v in range(4, FANY - 1):
        for x in range(BX - 2, BX + 2):
            k.set(x, F + v, TZ - 2, 'bookshelf' if v % 5 else 'dark_oak_slab[type=top]')
        k.set(BX - 1, F + v, TZ + 2, 'bookshelf') if v > 8 else None
        k.set(BX, F + v, TZ + 2, 'bookshelf') if v > 6 else None
    k.set(BX, F + 4, TZ + 2, 'spruce_stairs[facing=south]').set(BX - 1, F + 4, TZ - 1, 'spruce_slab[type=top]').set(BX - 1, F + 5, TZ - 1, 'candle[candles=3,lit=true]')
    for v in (9, 17, 23):
        k.set(BX - 1, F + v, TZ, 'lantern[hanging=true]').fill(BX - 1, F + v + 1, TZ, BX - 1, F + FANY - 1, TZ, CHAIN) if v == 9 else None
    k.set(BX - 2, F + FANY + 1, TZ - 1, 'spruce_slab[type=top]').set(BX - 2, F + FANY + 2, TZ - 1, 'candle[candles=2,lit=true]').set(BX - 1, F + FANY + 1, TZ - 1, 'spruce_slab[type=top]').set(BX, F + FANY + 1, TZ - 1, 'spruce_stairs[facing=east]')

    # The rod, and the left curtain on it. The right one came down.
    ROD = F + 45
    k.fill(CX - 27, ROD, 23, CX + 5, ROD, 23, 'stripped_dark_oak_log[axis=x]').ball(CX - 28, ROD, 23, 1.6, 'gold_block')
    for dx in (-25, -9, 4):
        k.fill(CX + dx, ROD, 21, CX + dx, ROD, 22, 'gold_block').set(CX + dx, ROD + 1, 23, 'gold_block')
    for v in range(1, 45):
        inner = -21 + 8.5 * ((v - 13) / 31) ** 0.65 if v > 13 else -21 + 2.6 * ((13 - v) / 12)
        n = 3.5
        for dx in range(-27, int(round(inner)) + 1):
            f = math.sin((dx + 27) / (inner + 27) * math.tau * n)
            hem = v in (1, 2, 12, 13)
            k.set(CX + dx, F + v, 22, 'yellow_wool' if hem else 'red_terracotta')
            if f > 0.1:
                k.set(CX + dx, F + v, 23, 'yellow_wool' if hem else 'red_wool')
    for v in (12, 13):
        k.fill(CX - 28, F + v, 22, CX - 20, F + v, 24, 'yellow_wool')
    k.fill(CX - 21, F + 8, 24, CX - 21, F + 11, 24, 'yellow_wool').set(CX - 21, F + 7, 24, 'gold_block')
    a, b = (CX + 26, F + 2, 32), (CX + 20, F + 23, 22)
    k.line(a, b, 'stripped_dark_oak_log[axis=y]', 0.75)
    k.ball(CX + 26.5, F + 1.6, 33, 1.6, 'gold_block')
    HX, HZ = CX + 17, 29
    def heap(x, z):
        ang = math.atan2(z - HZ, x - HX)
        d = math.hypot((x - HX) / 8.6, (z - HZ) / 6.4) / (1 + 0.09 * math.sin(ang * 5 + 1) + 0.05 * math.sin(ang * 11))
        return 0 if d >= 1 else 1 + 5.2 * (1 - d * d) ** 0.8 + 0.9 * math.sin(x * 1.15 + z * 0.55 + math.sin(z * 0.6))
    for x in range(HX - 10, HX + 11):
        for z in range(HZ - 8, HZ + 9):
            h = round(heap(x, z))
            hollow = math.hypot((x - HX + 1.0) / 2.6, (z - HZ - 1.5) / 1.8) < 1
            if h > 0 and k.get(x, F, z):
                h = min(h, 3) if hollow else h
                for v in range(1, h + 1):
                    fold = math.sin(x * 1.15 + z * 0.55 + math.sin(z * 0.6))
                    k.set(x, F + v, z, 'yellow_wool' if (h <= 1 and (x + z) % 7 < 5) else 'red_wool' if fold > -0.45 else 'red_terracotta')
                k.air(x, F + h + 1, z, x, F + h + 4, z) if hollow else None
    k.fill(HX - 3, F + 3, HZ + 1, HX + 1, F + 3, HZ + 2, 'white_wool').fill(HX - 3, F + 4, HZ + 1, HX - 3, F + 4, HZ + 2, 'white_wool').fill(HX - 1, F + 4, HZ + 1, HX + 1, F + 4, HZ + 2, 'light_blue_carpet')

    # A standing lamp of the same size as the window. Two chairs and a table that are not.
    LX, LZ = CX - 20, 31
    k.disc(LX, F + 1, LZ, 2.7, 'waxed_cut_copper').disc(LX, F + 2, LZ, 1.5, 'waxed_copper_block').fill(LX, F + 3, LZ, LX, F + 20, LZ, 'waxed_copper_block')
    for v, r in ((13, 5.4), (14, 5.2), (15, 4.9), (16, 4.5), (17, 4.1), (18, 3.7), (19, 3.2)):
        for x in range(LX - 6, LX + 7):
            for z in range(LZ - 6, LZ + 7):
                d = math.hypot(x - LX, z - LZ)
                if r - 1 < d <= r:
                    a = int(math.degrees(math.atan2(z - LZ, x - LX)) / 20 + 18) % 2
                    k.set(x, F + v, z, 'smooth_sandstone' if v in (13, 19) else WAX if a else 'yellow_wool')
    k.fill(LX - 3, F + 19, LZ, LX + 3, F + 19, LZ, 'waxed_copper_block').fill(LX, F + 19, LZ - 3, LX, F + 19, LZ + 3, 'waxed_copper_block').set(LX, F + 21, LZ, 'waxed_lightning_rod[facing=up]')
    for x, z in ((LX - 1, LZ), (LX + 1, LZ), (LX, LZ - 1), (LX, LZ + 1)):
        k.fill(x, F + 14, z, x, F + 15, z, 'shroomlight')
    k.fill(LX + 2, F + 8, LZ, LX + 2, F + 15, LZ, 'waxed_copper_chain[axis=y]').fill(LX + 2, F + 15, LZ, LX + 2, F + 15, LZ, 'waxed_copper_block').set(LX + 2, F + 7, LZ, 'gold_block')
    for x in range(LX - 1, LX + 14):
        for z in range(LZ - 5, LZ + 9):
            d = math.hypot((x - LX - 6) / 7.2, (z - LZ - 1) / 5.6)
            if d < 1 and k.get(x, F, z):
                k.soft(x, F + 1, z, ('white', 'blue', 'light_blue', 'red', 'blue', 'white')[min(5, int(d * 6))] + '_carpet')
    k.fill(LX + 5, F + 1, LZ, LX + 7, F + 1, LZ + 2, 'spruce_slab[type=top]').set(LX + 6, F + 2, LZ + 1, 'candle[candles=3,lit=true]')
    for x, z in ((5, 0), (7, 0), (5, 2), (7, 2), (6, 0)):
        k.set(LX + x, F + 2, LZ + z, 'flower_pot')
    k.set(LX + 5, F + 1, LZ + 4, 'dark_oak_stairs[facing=south]').set(LX + 7, F + 1, LZ + 4, 'dark_oak_stairs[facing=south]').set(LX + 9, F + 1, LZ + 1, 'red_wool').set(LX + 3, F + 1, LZ + 1, 'light_blue_wool').set(LX + 9, F + 1, LZ - 1, 'yellow_wool').set(LX + 3, F + 1, LZ - 1, 'white_wool')

    # Outside: a sill with one row of herbs, a ledge with a few lights, and that is all.
    for dx in range(-24, 25):
        for z in range(10, 14):
            n = noise(CX + dx, z, 3.0, 31)
            if z >= 12 - 2.4 * n and abs(dx) < 23 + 2 * n:
                for v in range(-round((z - 8) * (0.5 + n)), 1):
                    k.set(CX + dx, F + v, z, LAWN if v == 0 else BACKING)
    k.fill(CX - 17, F + 4, 13, CX + 17, F + 4, 13, 'smooth_stone')
    for dx in range(-16, 17):
        if not -8 <= dx <= 0:
            k.set(CX + dx, F + 4, 13, 'moss_block').set(CX + dx, F + 5, 13, ('fern', 'azure_bluet', 'fern', 'lily_of_the_valley')[dx % 4]).set(CX + dx, F + 4, 12, 'spruce_trapdoor[facing=north,half=top,open=true]')
    k.fill(CX - 8, F + 4, 11, CX, F + 4, 13, STONE).fill(CX - 8, F + 1, 11, CX, F + 3, 13, STONE)
    k.air(CX - 7, F + 1, 11, CX - 1, F + 2, 12).fill(CX - 7, F + 3, 11, CX - 1, F + 3, 11, 'stone_brick_stairs[facing=south,half=top]')
    k.flight(CX + 4, F + 1, 11, 'west', 4, 2, 'stone_brick_stairs', under=STONE)
    k.rail([(CX - 8, 11), (CX, 11)], F + 5, 'stone_brick_wall')
    for dx in (-20, -11, 9, 19):
        post_lamp(k, CX + dx, F + 1, 11 if k.get(CX + dx, F, 11) else 12, n=3) if k.get(CX + dx, F, 11) or k.get(CX + dx, F, 12) else None
    k.fill(CX - 7, F + 1, 12, CX - 1, F + 2, 12, 'spruce_log[axis=z]').set(CX - 4, F + 2, 12, 'candle[candles=3,lit=true]').set(CX - 1, F + 2, 12, 'air')

    # The cradle for cleaning it, on two long chains.
    y = F + 11
    for dx in (-17, -8):
        k.fill(CX + dx, F + TOP + 1, 10, CX + dx, F + TOP + 1, ZI, 'stripped_dark_oak_log[axis=z]').fill(CX + dx, y + 2, 11, CX + dx, F + TOP, 11, CHAIN).set(CX + dx, y + 1, 11, 'stripped_dark_oak_log[axis=y]')
        k.set(CX + dx, F + TOP + 2, ZO, 'stone_bricks')
    k.fill(CX - 17, y, 10, CX - 8, y, 13, 'spruce_slab[type=top]').fill(CX - 16, y, 14, CX - 9, y, 14, 'spruce_slab[type=top]').fill(CX - 17, y, 10, CX - 8, y, 10, 'stripped_dark_oak_log[axis=x]').fill(CX - 17, y + 1, 10, CX - 8, y + 1, 10, 'spruce_fence')
    for x in (CX - 17, CX - 8):
        k.fill(x, y + 1, 12, x, y + 1, 13, 'spruce_fence').set(x, y, 11, 'stripped_dark_oak_log[axis=y]')
    k.set(CX - 16, y + 1, 11, 'cauldron').set(CX - 15, y + 1, 11, 'wet_sponge').set(CX - 9, y + 1, 11, 'lantern')
    k.ladder(CX - 13, 18, F + 4, F + 11, 'south')

    # One pane has not finished falling.
    for u in range(1, 8):
        for v in range(19, 25):
            colour = morning(u, v)
            x, y, z = CX + 5 + u, round(F - 7 + (v - 19) * 0.78 + u * 0.36), round(2 + (v - 19) * 0.55)
            k.set(x, y, z, colour + '_stained_glass').set(x, y, z + 1, daylight(colour)).set(x, y, z + 2, colour + '_stained_glass')

    # Under the lid of the seat: the ones that did.
    R0, R1, Z0, Z1, B = CX - 13, CX + 13, 19, 34, 7
    k.fill(R0 - 1, B - 1, Z0 - 1, R1 + 1, F - 2, Z1 + 1, {BACKING: 4, 'stone_bricks': 1}).air(R0, B + 1, Z0, R1, F - 3, Z1).fill(R0, B, Z0, R1, B, Z1, {'dark_oak_planks': 4, 'spruce_planks': 1})
    for x in range(R0 + 3, R1, 6):
        k.fill(x, F - 3, Z0, x, F - 3, Z1, 'stripped_dark_oak_log[axis=z]')
    k.fill(CX + 12, F - 2, 19, CX + 12, F + 3, 19, 'air').fill(CX + 12, B + 1, 18, CX + 12, F + 3, 18, 'dark_oak_planks').ladder(CX + 12, 19, B + 1, F + 3, 'south').set(CX + 12, F + 4, 18, 'dark_oak_trapdoor[facing=south,half=bottom,open=true]')
    k.fill(CX + 11, F + 1, 20, CX + 13, F + 2, 20, 'white_wool').set(CX + 13, F + 3, 19, 'white_wool')
    def framed(u0, v0, u1, v1, put):
        """One of them against a wall in a frame of battens. put says where a piece at u, v goes and what stands behind it."""
        for u in range(u0 - 1, u1 + 2):
            for v in range(v0 - 1, v1 + 2):
                front, back = put(u, v)
                if u0 <= u <= u1 and v0 <= v <= v1:
                    colour = morning(u, v)
                    k.set(*front, colour + '_stained_glass').set(*back, daylight(colour))
                else:
                    k.set(*front, 'stripped_spruce_wood[axis=%s]' % ('y' if v0 <= v <= v1 else 'x')).set(*back, BACKING)
    def shown(pane, x, z, inward):
        (u0, u1), (v0, v1) = COLUMNS[pane[0]], STOREYS[pane[1]]
        framed(u0, v0, u1, v1, lambda u, v: ((x + (u - u0) * (1 if inward < 0 else -1), B + 2 + v - v0, z), (x + (u - u0) * (1 if inward < 0 else -1), B + 2 + v - v0, z - inward)))
    shown((0, 1), CX - 3, Z0, 1)
    shown((1, 0), CX + 8, Z0, 1)
    shown((2, 1), CX - 10, Z1, -1)
    shown((3, 0), CX + 1, Z1, -1)
    # The three from the fan stand by themselves. They have no straight side to stand on.
    for n, (x, z) in zip(FLOWN, ((CX - 10, 27), (CX - 2, 27), (CX + 7, 27))):
        for u in range(-GLASSW, GLASSW + 1):
            for v in range(FANY + 1, FANY + GLASSW):
                r = math.hypot(u, v - FANY)
                if leading(u, v) or pane_of(u, v) != n or r > GLASSW - 1:
                    continue
                m = math.radians(n * 30 + 15)
                across, up = -math.sin(m) * u + math.cos(m) * (v - FANY), math.cos(m) * u + math.sin(m) * (v - FANY)
                px, py = x + round(across), B + 2 + round((up - 9) * 0.8)
                if B < py < F - 2:
                    k.set(px, py, z, morning(u, v) + '_stained_glass').set(px, py, z + 1, daylight(morning(u, v))).set(px, py, z + 2, morning(u, v) + '_stained_glass')
        k.fill(x - 1, B + 1, z, x + 1, B + 1, z + 2, 'stripped_spruce_wood[axis=x]')
    for x, z in ((R0, 26), (R1, 25), (R1, 30), (R0, 30)):
        k.set(x, B + 1, z, 'barrel[facing=up]').set(x, B + 2, z, 'candle[candles=2,lit=true]')
    k.set(CX + 3, B + 1, 27, 'spruce_stairs[facing=south]').crates(R1 - 2, B + 1, 32, 5, spread=1)

    # The top: one more chair.
    y = F + TOP
    k.set(CX - 2, y, 17, 'spruce_stairs[facing=south]').set(CX - 3, y, 17, 'spruce_slab[type=top]').set(CX - 3, y + 1, 17, 'candle[candles=3,lit=true]').set(CX, y, 17, 'red_wool').set(CX - 10, y, 19, 'barrel[facing=up]').set(CX - 11, y, 19, 'barrel[facing=north]').set(CX - 10, y + 1, 19, 'flower_pot')
    k.fill(CX - 3, y, ZO, CX - 1, y + 1, ZO, 'air').fill(CX - 3, y, ZO, CX - 1, y, ZO, 'stone_brick_slab[type=bottom]')
    post_lamp(k, CX + 5, y, 17)
    for dx in (-22, -14, -7, 1):
        k.set(CX + dx, y + 1, ZI, 'lantern' if dx % 2 else 'candle[candles=3,lit=true]')
    for i, x in enumerate(range(CX - 18, CX - 13)):
        k.set(x, y, 15, ('flower_pot', 'potted_fern', 'decorated_pot', 'potted_dandelion', 'flower_pot')[i])
    k.set(CX - 6, y, 15, 'spruce_fence').set(CX - 6, y + 1, 15, 'waxed_lightning_rod[facing=north]').set(CX - 6, y + 1, 14, 'waxed_lightning_rod[facing=north]').set(CX - 6, y, 16, 'spruce_stairs[facing=south]').set(CX - 5, y, 15, 'white_wool')
    # And the daylight on the floor.
    for (i, j) in ((i, j) for i in range(4) for j in range(3) if (i, j) not in LOST):
        (u0, u1), (v0, v1) = COLUMNS[i], STOREYS[j]
        u, v = (u0 + u1) / 2, (v0 + v1) / 2
        z = ZI + v / 0.98
        for x in (u - 1.6, u + 1.6):
            if k.empty(CX + x + (z - ZI) * 0.22, F + 2, z) and k.get(CX + x + (z - ZI) * 0.22, F, z):
                k.set(CX + x + (z - ZI) * 0.22, F + 2, z, 'light[level=13]')

    # A stair of light from the dark.
    light_stair(k, 61, 1, 45, 'west', F, 2)
    k.fill(CX + 6, F, 42, CX + 13, F, 46, WOOD)

    k.stand(CX + 6, F + 1, 25, 180, 'gleamhold')
    k.note(CX - 6, F + 1, 25, 'The Window', 'I sat here a long time. The window shows what is out there, which is nothing, nicely framed. I have started to like it.',
           'The panes that are left still have the morning in them. I think it was the last one. It does not get any later.', facing='south')
    k.note(CX + 4, F + 4, 19, 'Cushions', 'I put out cushions in case somebody sat with me. Nobody has. The cushions stay warm anyway.', facing='south')
    k.note(HX - 4, F + 1, HZ + 7, 'The Curtain', 'The right hand curtain came down. It was the loudest thing that has happened here.', 'I could not get it back up so I sleep in it.', facing='south')
    k.note(CX + 1, B + 1, 24, 'The Ones That Fell', 'I went down for the panes that fell. I have seven. Each of them still has some of the morning in it.',
           'The eighth is on its way. You can see it from the sill.', 'I tried to put one back. It would not go. I keep them the right way up.', facing='south')
    k.note(CX - 11, F + 12, 12, 'Outside', 'I clean the outside as well. Somebody might want to look in.', facing='south')
    k.note(CX + 7, F + 1, 12, 'One Row', 'I planted one row of herbs. It came out very straight. There is nothing else to line it up with.', facing='north')
    k.note(CX + 1, F + TOP, 18, 'The Other Seat', 'From up here the window is behind me and there is nothing in the way of the nothing.', 'I waved at a lamp. It waved back or it went out.', facing='north')
    k.loot(CX - 12, F + TOP, 19, 'north', 'almost_window_seat').loot(R1, B + 1, 27, 'west', 'almost_window_seat').loot(CX - 14, F + 12, 11, 'south', 'almost_window_seat', 'barrel')
    nothing(k, lambda x, z: z < 13 and math.hypot((x - CX) / 30, (z - 13) / 13) < 1)
    let_hang(k)


# 4. The Wide Floor

TALLOW = {'bone_block[axis=y]': 3, 'calcite': 2, 'smooth_quartz': 2}
BRASSY, BRIGHT = 'waxed_cut_copper', 'waxed_copper_block'


def spin(k, cx, y, cz, table, block, thick=None):
    """Something turned on a wheel: table holds how wide it is at some heights over y. thick leaves it hollow with walls that wide. block may be a function of the angle in degrees
    and the height."""
    for j in range(int(table[0][0]), int(table[-1][0]) + 1):
        r = lerp(table, j)
        n = math.ceil(r) + 1
        for dx in range(-n, n + 1):
            for dz in range(-n, n + 1):
                d = math.hypot(dx, dz)
                if d <= r and (thick is None or d > r - thick):
                    k.set(cx + dx, y + j, cz + dz, block(math.degrees(math.atan2(dz, dx)) % 360, j) if callable(block) else block)
    return k


def flame(k, cx, y, cz, h, r):
    """A flame that stands still: orange at the wick, yellow round it, pale at the tip."""
    for j in range(h):
        t = j / (h - 1)
        wide = r * lerp(((0, 0.55), (0.16, 0.92), (0.34, 1.0), (0.55, 0.78), (0.78, 0.4), (1, 0.12)), t)
        for dx in range(-math.ceil(r) - 1, math.ceil(r) + 2):
            for dz in range(-math.ceil(r) - 1, math.ceil(r) + 2):
                d = math.hypot(dx, dz)
                if d <= max(0.4, wide):
                    k.set(cx + dx, y + j, cz + dz, 'shroomlight' if t < 0.3 and d < wide - 0.8 or t < 0.14 else PEARL if t > 0.86 else WAX)
    return k


def big_candle(k, cx, y, cz, r, h, lit=True, seed=0, hollow=None, fire=None):
    """A candle that has burnt for a while. Wax has run down it, the top glows when it is lit and there is a pool round the wick."""
    rnd = random.Random('%s candle %s' % (k.b.name, seed))
    runs = [(rnd.uniform(0, 360), rnd.uniform(0.2, 0.95), rnd.uniform(0.7, 1.4)) for _ in range(4 + int(r * 1.4))]
    n = math.ceil(r) + 2
    for j in range(h + 1):
        left = h - 1 - j
        for dx in range(-n, n + 1):
            for dz in range(-n, n + 1):
                d, a = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 360
                run = any(abs((a - at + 180) % 360 - 180) * math.pi / 180 * r < wide and left < h * down for at, down, wide in runs)
                edge = r + (0.95 if run else 0) + (1.0 if j == 0 else 0.5 if j == 1 else 0)
                if d > edge or j == h and not (run and d > r - 1.3) or left < 1 and d < r - 1.25 or hollow and d < r - hollow and left > 3:
                    continue
                glow = lit and (left <= 1 or left < 4 and noise(cx + dx + j * 2, cz + dz - j, 2.2, 3) > 0.42 or left < 7 and noise(cx + dx - j, cz + dz + j * 2, 2.2, 5) > 0.68)
                k.set(cx + dx, y + j, cz + dz, (PEARL if left > 0 else WAX) if glow else TALLOW)
    k.disc(cx, y + h - 2, cz, r - 1.25, WAX if lit else 'calcite')
    w = 1 if r < 4.5 else 2
    k.fill(cx, y + h - 1, cz, cx, y + h - 1 + w, cz, 'polished_blackstone' if not lit else 'dark_oak_log[axis=y]')
    if lit:
        flame(k, cx, y + h + w - 1, cz, fire or int(4 + r * 1.5), 0.55 * r + 0.3)
    return k


FLOORS = (
    lambda x, z: 'calcite' if (x // 2 + z // 2) % 2 else 'terracotta',
    lambda x, z: 'stripped_spruce_wood[axis=x]' if z % 5 == 0 else 'spruce_planks',
    lambda x, z: LAWN,
    lambda x, z: 'smooth_quartz' if (x + z) % 2 else 'cyan_terracotta',
    lambda x, z: 'dark_oak_planks' if (x + z // 6 * 3) % 7 else 'stripped_dark_oak_wood[axis=z]',
    lambda x, z: 'red_wool' if (x + z) % 6 and (x - z) % 6 else 'orange_terracotta',
    lambda x, z: 'stone_bricks' if (x * 7 + z * 3) % 11 else 'cracked_stone_bricks',
    lambda x, z: 'birch_planks' if (x // 3 + z // 3) % 2 else 'stripped_birch_wood[axis=x]',
    lambda x, z: DUST,
    lambda x, z: 'polished_andesite' if (x // 2 + z // 2) % 2 else 'polished_diorite',
    lambda x, z: 'bricks' if (x + z) % 5 else 'granite',
    lambda x, z: 'light_blue_wool' if x % 4 < 2 else 'white_wool',
    lambda x, z: 'oak_planks' if z % 4 else 'stripped_oak_wood[axis=x]',
    lambda x, z: 'packed_mud' if (x // 2 + z) % 3 else 'mud_bricks',
)


def wide_floor(c):
    """The one floor wide enough for everybody. It is put together from a piece of every other floor with light in the joins, and there are twelve candles round it. They were lit one
    after the other, so the first are out and the last stands tallest with the way down in its foot."""
    k = Potter(c.build('almost_the_wide_floor', (101, 80, 101), 'the one floor wide enough for everybody. A piece of every floor in reach is in it and light holds the joins. Twelve candles stand round '
                       'it. They were lit one after the other and by the time the last one burned the first was out'), grain=(2.6, 1.8))
    F, C, R = 17, 50, 34
    ISLE = 41

    # The pieces.
    rnd = random.Random('everybody')
    seeds = []
    for n in range(58):
        r, a = 38.5 * math.sqrt((n + 0.6) / 58), n * 2.399963 + 0.4
        seeds.append((C + r * math.cos(a) + rnd.uniform(-1.2, 1.2), C + r * math.sin(a) + rnd.uniform(-1.2, 1.2), n))
    kinds = {n: (n * 5 + n // 9) % len(FLOORS) for _, _, n in seeds}
    lip = {n: rnd.uniform(-0.6, 2.6) for _, _, n in seeds}
    for x in range(C - 38, C + 39):
        for z in range(C - 38, C + 39):
            d = math.hypot(x - C, z - C)
            if d > 38:
                continue
            wx, wz = x + 1.5 * math.sin(z * 0.45), z + 1.5 * math.sin(x * 0.4 + 1)
            (a, n), (b, _) = sorted((math.hypot(wx - sx, wz - sz), n) for sx, sz, n in seeds)[:2]
            gap = b - a
            edge = R + lip[n] + 1.4 * noise(x, z, 2.0, 17)
            if d < 4.6:
                k.set(x, F, z, FLOORS[0](x + 1, z + 1)).set(x, F - 1, z, BACKING)
            elif d < 5.6 or 31.0 <= d < 32.0 or d < edge - (0.8 if gap < 1.3 else 0) and gap < 1.0:
                k.set(x, F, z, STEP)
            elif d < edge:
                k.set(x, F, z, FLOORS[kinds[n]](x, z))
                for j, deep in enumerate((1.9, 4.2, 6.6)):
                    if gap > deep and d < edge - 1 - j:
                        k.set(x, F - 1 - j, z, BACKING if j < 2 else DUST)
    root(k, C, C, 12.5, F - 1, 15, skin=BACKING, seed=33, flat=1, ores=14)
    # Threads of light run from the middle to the rim underneath and hold it up.
    for i in range(12):
        a = math.radians(30 * i + 15)
        for j in range(61):
            t = j / 60
            r = 9 + 24 * t
            k.soft(C + r * math.cos(a), F - 1 - 7.5 * (1 - t) ** 1.6, C + r * math.sin(a), STEP)

    # Twelve candles in whatever would hold one. Each stands on the floor it was found on.
    def at(i, r=ISLE):
        a = math.radians(90 + 30 * i)
        return round(C + r * math.cos(a)), round(C + r * math.sin(a))
    def isle(i, r=6.6, floor=LAWN):
        x, z = at(i)
        root(k, x, z, r, F, 9, skin=LAWN, seed=50 + i, flat=0.94, ores=2)
        for px in range(x - 8, x + 9):
            for pz in range(z - 8, z + 9):
                if k.get(px, F, pz) and math.hypot(px - x, pz - z) < r * 0.97 and floor != LAWN:
                    k.set(px, F, pz, floor(px, pz))
        a = math.radians(90 + 30 * i)
        for t in range(0, 15):
            for w in (-2, -1, 0, 1, 2):
                r_ = 32 + t / 2
                px, pz = round(C + r_ * math.cos(a) - w * math.sin(a)), round(C + r_ * math.sin(a) + w * math.cos(a))
                if k.empty(px, F, pz):
                    k.set(px, F, pz, STEP)
        return x, z
    def saucer(x, z, r, out):
        k.disc(x, F + 1, z, r + 1.9, BRASSY)
        for px in range(x - 9, x + 10):
            for pz in range(z - 9, z + 10):
                if r + 1.6 < math.hypot(px - x, pz - z) <= r + 2.7:
                    k.set(px, F + 2, pz, BRASSY)
        dx, dz = DIRS[out]
        for q in range(0, 360, 12):
            u, v = r + 5.2 + 2.6 * math.cos(math.radians(q)), 2.5 + 2.2 * math.sin(math.radians(q))
            k.set(x + dx * u, F + 1 + v, z + dz * u, BRIGHT)
    def stick(x, z, up=11):
        spin(k, x, F + 1, z, [(0, 5.2), (1, 5.0), (2, 3.6), (3, 1.8), (5, 1.4), (6, 2.5), (7, 1.5), (up - 2, 1.4), (up - 1, 3.0), (up, 4.6)], lambda a, j: BRIGHT if j in (6, up) else BRASSY)
        for px in range(x - 6, x + 7):
            for pz in range(z - 6, z + 7):
                if 3.7 < math.hypot(px - x, pz - z) <= 4.7:
                    k.set(px, F + 2 + up, pz, BRASSY)
        return F + 2 + up

    x, z = isle(1, 7.0, FLOORS[3])          # a cup
    k.disc(x, F + 1, z, 6.4, 'smooth_quartz')
    spin(k, x, F + 2, z, [(0, 2.8), (1, 3.4), (3, 4.7), (6, 5.4), (7, 5.6)], lambda a, j: 'light_blue_concrete' if j == 6 or j in (3, 4) and a % 45 < 14 else 'smooth_quartz', thick=1.3)
    k.disc(x, F + 2, z, 2.6, 'smooth_quartz')
    for q in range(-90, 91, 10):
        k.set(x - 5 - 3 * math.cos(math.radians(q)), F + 6 + 2.4 * math.sin(math.radians(q)), z, 'smooth_quartz')
    big_candle(k, x, F + 3, z, 2.7, 4, False, 1)

    x, z = isle(2, 6.8, FLOORS[4])          # a jam jar
    spin(k, x, F + 1, z, [(0, 4.4), (1, 4.9), (8, 4.9), (9, 4.3), (10, 4.0)], 'glass', thick=1.1)
    k.disc(x, F + 1, z, 4.2, 'glass')
    spin(k, x, F + 1, z, [(10, 4.6), (11, 4.6)], BRASSY, thick=1.2)
    for q in range(100, 230, 6):
        for j in (4, 5, 6, 7):
            px, pz = x + 4.7 * math.cos(math.radians(q)), z + 4.7 * math.sin(math.radians(q))
            k.set(px, F + j, pz, 'red_terracotta' if j in (5, 6) and q % 24 < 12 else 'smooth_sandstone')
    big_candle(k, x, F + 2, z, 2.4, 5, False, 2)

    x, z = isle(3, 6.8, FLOORS[10])         # a tin
    spin(k, x, F + 1, z, [(0, 4.8), (8, 4.8)], lambda a, j: 'iron_block' if j % 3 else 'smooth_stone', thick=1.2)
    k.disc(x, F + 1, z, 4.0, 'iron_block')
    for u in range(-5, 6):
        for v in range(0, 10):
            if math.hypot(u, v - 4.8) < 4.9:
                k.set(x - 5 - round(v * 0.3), F + 9 + v, z + u, 'smooth_stone' if 3.2 < math.hypot(u, v - 4.8) < 4.1 else 'iron_block')
    big_candle(k, x, F + 2, z, 3.2, 8, False, 3)

    x, z = isle(4, 6.6)                     # a flower pot
    spin(k, x, F + 1, z, [(0, 3.4), (5, 4.6)], 'terracotta')
    spin(k, x, F + 1, z, [(6, 5.5), (8, 5.6)], 'terracotta', thick=1.6)
    k.disc(x, F + 7, z, 4.4, 'terracotta').disc(x, F + 8, z, 4.2, 'coarse_dirt')
    big_candle(k, x, F + 9, z, 2.7, 7, True, 4)

    x, z = isle(5, 6.6, FLOORS[1])          # a bottle
    spin(k, x, F + 1, z, [(0, 4.3), (1, 4.6), (8, 4.6), (12, 2.1), (15, 1.9)], 'green_stained_glass', thick=1.1)
    k.disc(x, F + 1, z, 4.0, 'green_stained_glass')
    spin(k, x, F + 1, z, [(14, 2.7), (15, 2.7)], 'green_terracotta')
    for q in (20, 75, 160, 200, 290, 330):
        for j in range(0, 4 + q % 7):
            r = lerp([(0, 4.6), (8, 4.6), (12, 2.4), (15, 2.7)], 15 - j) + 0.6
            k.set(x + r * math.cos(math.radians(q)), F + 16 - j, z + r * math.sin(math.radians(q)), 'calcite')
    big_candle(k, x, F + 17, z, 2.2, 6, True, 5)

    x, z = isle(6, 7.4, FLOORS[5])          # three books
    for j, (cover, ox, oz) in enumerate((('blue_terracotta', 0, 0), ('red_terracotta', 1, -1), ('green_terracotta', -1, 0))):
        y = F + 1 + j * 3
        k.fill(x - 5 + ox, y, z - 4 + oz, x + 5 + ox, y, z + 4 + oz, cover).fill(x - 5 + ox, y + 2, z - 4 + oz, x + 5 + ox, y + 2, z + 4 + oz, cover).fill(x - 5 + ox, y + 1, z - 4 + oz, x + 5 + ox, y + 1, z - 4 + oz, cover)
        k.fill(x - 4 + ox, y + 1, z - 3 + oz, x + 4 + ox, y + 1, z + 3 + oz, 'smooth_sandstone')
    big_candle(k, x, F + 10, z, 3.3, 13, True, 6)

    x, z = isle(7, 6.8)
    saucer(x, z, 3.4, 'north')
    big_candle(k, x, F + 2, z, 3.4, 24, True, 7)

    x, z = isle(8, 6.6, FLOORS[6])
    big_candle(k, x, stick(x, z, 11), z, 3.0, 17, True, 8)

    x, z = isle(9, 6.8, FLOORS[7])
    saucer(x, z, 3.7, 'east')
    big_candle(k, x, F + 2, z, 3.7, 32, True, 9)

    x, z = isle(10, 6.8)                    # a pot with a chip out of it
    spin(k, x, F + 1, z, [(0, 3.8), (6, 5.0)], lambda a, j: 'terracotta' if (int(a) // 9 + j) % 5 else 'red_terracotta')
    spin(k, x, F + 1, z, [(7, 5.8), (9, 5.9)], lambda a, j: 'air' if 20 < a < 50 + j else 'terracotta', thick=1.6)
    k.disc(x, F + 8, z, 4.4, 'terracotta').disc(x, F + 9, z, 4.4, 'coarse_dirt')
    big_candle(k, x, F + 10, z, 3.5, 27, True, 10)

    x, z = isle(11, 6.8, FLOORS[9])
    big_candle(k, x, stick(x, z, 13), z, 3.3, 28, True, 11)

    # The last one, with the way down in its foot and a stair of its own wax round it.
    GX, GZ, GR, H = C, C + 40, 7.4, 48
    root(k, GX, GZ, 9.9, F, 12, seed=70, flat=1, ores=6)
    for x in range(GX - 10, GX + 11):
        for z in range(GZ - 9, GZ + 11):
            d = math.hypot(x - GX, z - GZ)
            if d < 9.9 and k.get(x, F, z):
                k.set(x, F, z, 'smooth_quartz' if d < 8.6 else LAWN)
    k.fill(GX - 5, F, C + 31, GX + 5, F, GZ - 6, STEP).fill(GX - 3, F, C + 31, GX + 3, F, GZ + 8, 'smooth_quartz').fill(GX, F, C + 32, GX, F, GZ + 8, 'gold_block')
    big_candle(k, GX, F + 1, GZ, GR, H, True, 0, hollow=2.2, fire=15)
    k.disc(GX, F + 10, GZ, GR - 1.6, TALLOW).disc(GX, F + H - 5, GZ, GR - 1.6, TALLOW)
    for dx in range(-5, 6):
        for v in range(1, 11):
            r = math.hypot(dx, max(0, v - 5))
            for z in range(GZ - 9, GZ + 10):
                if r <= 3.5:
                    k.set(GX + dx, F + v, z, 'air') if not k.empty(GX + dx, F + v, z) else None
                elif r <= 4.6 and not k.empty(GX + dx, F + v, z) and (k.empty(GX + dx, F + v, z - 1) or k.empty(GX + dx, F + v, z + 1)):
                    k.set(GX + dx, F + v, z, 'gold_block' if v > 4 or v % 2 else 'chiseled_quartz_block')
    for z in range(GZ - 4, GZ + 5):
        for v in (3, 7):
            for dx in (-4, 4):
                if v == 3 and not k.empty(GX + dx, F + v, z):
                    k.set(GX + dx, F + v, z, WAX)
    k.air(GX - 3, F + 1, GZ - 10, GX + 3, F + 5, GZ - 8).air(GX - 3, F + 1, GZ + 8, GX + 3, F + 5, GZ + 10)
    # Its foot is beside the front of the arch. By the time it comes round to the back it is over the opening there.
    winding(k, GX, GZ, GR + 1.0, GR + 2.6, F + 1, F + H - 1, 'smooth_quartz_slab', per=22.0, turn=0.85, clear=4, stringer='calcite')
    for x in range(GX - 11, GX + 12):
        for z in range(GZ - 11, GZ + 11):
            low = next((y for y in range(F + 1, F + 6) if k.get(x, y, z)), None)
            if low and k.get(x, low, z) in ('smooth_quartz_slab', 'calcite') and k.get(x, F, z):
                k.fill(x, F + 1, z, x, low - 1, z, 'calcite') if low > F + 1 else None
            # The wax has run in between the first steps and the candle.
            d, up_ = math.hypot(x - GX, z - GZ), (math.atan2(z - GZ, x - GX) / math.tau - 0.85) % 1.0 * 22.0
            if x > GX + 5 and 6.2 < d < 9.2 and up_ < 7.5:
                for y in range(F + 1, F + 1 + int(up_)):
                    if k.empty(x, y, z):
                        k.set(x, y, z, 'calcite')
    for v in range(2, H - 2, 3):
        a = (0.85 + (v - 0.5) / 22.0) * math.tau
        px, pz = round(GX + (GR + 3.3) * math.cos(a)), round(GZ + (GR + 3.3) * math.sin(a))
        if 0 <= px <= 100 and 0 <= pz <= 100 and k.empty(px, F + v + 1, pz):
            k.set(px, F + v, pz, 'calcite').set(px, F + v + 1, pz, 'end_rod[facing=up]')

    # Lamps on lines from one to the next. They stop where the candles do.
    tops = {4: 13, 5: 19, 6: 19, 7: 21, 8: 27, 9: 30, 10: 33, 11: 38, 12: 43}
    for i in range(4, 12):
        (x0, z0), (x1, z1) = at(i), at(i + 1)
        n = math.hypot(x1 - x0, z1 - z0)
        w0, w1 = 4.4, 4.4 if i < 11 else 8.8
        a = x0 + (x1 - x0) * w0 / n, F + tops[i], z0 + (z1 - z0) * w0 / n
        b = x1 - (x1 - x0) * w1 / n, F + tops[i + 1], z1 - (z1 - z0) * w1 / n
        line = [tuple(a[q] + (b[q] - a[q]) * t / 16 - (4.6 * 4 * (t / 16) * (1 - t / 16) if q == 1 else 0) for q in range(3)) for t in range(17)]
        last = None
        for u, v in zip(line, line[1:]):
            for s_ in range(6):
                p = tuple(round(u[q] + (v[q] - u[q]) * s_ / 6) for q in range(3))
                if last and p != last:
                    q_ = list(last)
                    for axis in (1, 0, 2):
                        while q_[axis] != p[axis]:
                            q_[axis] += 1 if p[axis] > q_[axis] else -1
                            k.soft(*q_, 'dark_oak_fence')
                last = p
        for t in range(2, 16, 3):
            p = tuple(round(v) for v in line[t])
            y = next((y for y in range(p[1] - 1, p[1] + 3) if k.get(p[0], y, p[2]) == 'dark_oak_fence'), None)
            if y is not None and k.empty(p[0], y - 1, p[2]):
                k.set(p[0], y - 1, p[2], LANTERN)

    # Ways up from the dark, three of them, each between two candles.
    for way, sx, sz in (('south', C + 7, 0), ('east', 0, C - 7), ('west', 100, C + 7)):
        light_stair(k, sx, 1, sz, way, F, 4)
        for i in range(0, F, 3):
            for w in (-1, 4):
                dx, dz = k.way(way, i, w)
                k.set(sx + dx, 1 + i, sz + dz, STEP).set(sx + dx, 2 + i, sz + dz, 'end_rod[facing=up]')
        for i in range(F, F + 6):
            for w in range(4):
                dx, dz = k.way(way, i, w)
                k.soft(sx + dx, F, sz + dz, STEP)

    # A chair for everybody.
    WOODS = ('spruce', 'oak', 'birch', 'dark_oak', 'mangrove', 'spruce', 'oak', 'acacia', 'birch', 'jungle')
    open_ = [math.degrees(math.atan2(z - C, x - C)) % 360 for x, z in ((C + 5.5, C - 33), (C - 33, C - 5.5), (C + 33, C + 5.5), (C, C + 33), (C, C - 33))]
    n = 0
    for q in range(0, 720):
        a = q / 2
        if any(abs((a - o + 180) % 360 - 180) < (9 if j < 3 else 11) for j, o in enumerate(open_)) or q % 9:
            continue
        x, z = round(C + 33.2 * math.cos(math.radians(a))), round(C + 33.2 * math.sin(math.radians(a)))
        if not k.get(x, F, z) or not k.empty(x, F + 1, z):
            continue
        n += 1
        out = 'east' if abs(math.cos(math.radians(a))) > abs(math.sin(math.radians(a))) and math.cos(math.radians(a)) > 0 else 'west' if abs(math.cos(math.radians(a))) > abs(math.sin(math.radians(a))) else 'south' if math.sin(math.radians(a)) > 0 else 'north'
        if n % 5 == 0:
            k.set(x, F + 1, z, 'spruce_fence' if n % 2 else 'barrel[facing=up]').set(x, F + 2, z, ('flower_pot', 'candle[candles=2,lit=true]', 'lantern', 'candle[candles=1,lit=true]')[n // 5 % 4] if n % 2 == 0 else 'lantern')
        else:
            k.set(x, F + 1, z, '%s_stairs[facing=%s]' % (WOODS[n % 10], out))

    # The largest is for whatever collects the pieces. There is a cup by it.
    X, Z = C, C - 34
    k.fill(X - 3, F, Z - 2, X + 3, F, Z + 2, 'red_wool')
    k.fill(X - 2, F + 1, Z - 1, X + 2, F + 1, Z + 1, 'stripped_spruce_wood[axis=x]').fill(X - 1, F + 2, Z - 1, X + 1, F + 2, Z + 1, 'red_wool').fill(X - 2, F + 2, Z - 2, X + 2, F + 6, Z - 2, 'stripped_spruce_wood[axis=y]').fill(X - 1, F + 3, Z - 2, X + 1, F + 5, Z - 2, 'red_wool')
    for x in (X - 2, X + 2):
        k.fill(x, F + 2, Z - 1, x, F + 3, Z + 1, 'stripped_spruce_wood[axis=z]').set(x, F + 7, Z - 2, 'gold_block')
    k.fill(X + 4, F + 1, Z, X + 5, F + 2, Z + 1, 'spruce_planks').set(X + 4, F + 3, Z, 'decorated_pot').set(X + 5, F + 3, Z + 1, 'candle[candles=3,lit=true]')

    k.stand(C + 10, F + 1, C + 32, 180, 'gleamhold')
    k.note(GX + 5, F + 1, C + 32, 'The Wide Floor', 'There is one floor here wide enough for everybody. I took a piece of every floor I could reach. Light holds the joins.',
           'I made it with what light I had left. It is thin. Walk softly.', 'Whatever collects the pieces comes here to sort them. I have left it a cup.', facing='north')
    k.note(GX - 5, F + 1, C + 32, 'The Gate', 'The way down is at the south end under the arch. I lit it last. I did not go through. Somebody has to keep the lamps.', facing='north')
    k.note(X - 4, F + 1, Z + 1, 'Chairs', 'I put out a chair for every floor I have counted. I ran out of chairs before I ran out of floors.', 'The large one is taken.', facing='south')
    x, z = at(1)
    k.note(x + 5, F + 1, z - 5, 'Twelve Candles', 'There were twelve in the box. They looked smaller in the box.', 'I lit the first one and walked round with the match. When I had lit the last one the first was out.', facing='north')
    k.note(GX + 1, F + H, GZ - 6, 'Come Over', 'If you can see this light from where you are then you are close enough. Come over. There are chairs.', facing='north')
    k.loot(GX - 7, F + 1, GZ - 8, 'north').loot(C + 12, F + 1, C + 31, 'north').loot(GX - 6, F + H, GZ, 'west')
    k.lair((C, F + 1, C), (GX, F + 1, GZ))
    let_hang(k)


# 5. The One Tree

BARK = {'oak_wood[axis=y]': 10, 'spruce_wood[axis=y]': 3}


def limb(k, points, r0, r1, block=BARK, soft=False):
    """A bough or a root: a soft line through points that thins from one end to the other. Returns the points of the line."""
    line = spline(points, 0.5)
    for i, (x, y, z) in enumerate(line):
        r = r0 + (r1 - r0) * i / max(1, len(line) - 1)
        n = math.ceil(r)
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                for e in range(-n, n + 1):
                    px, py, pz = round(x) + a, round(y) + b, round(z) + e
                    if math.dist((px, py, pz), (x, y, z)) <= max(r, 0.71) and py >= 0:
                        (k.soft if soft else k.set)(px, py, pz, block)
    return line


def one_tree(c):
    """One tree on a floor just large enough for it. There is one fruit on it. Its roots go down as far as its boughs go up and have taken hold of what was falling past."""
    k = Potter(c.build('almost_one_tree', (67, 88, 67), 'the one tree. It has the one fruit and whoever lived here did not pick it. The roots have hold of a door, a bath, eleven steps, a chair, a bed '
                       'and a clock that were falling past'), grain=(1.7, 2.6))
    F, C = 42, 33
    DECK, BOARD, RAIL = 'spruce_slab', 'spruce_planks', 'spruce_fence'
    rnd = random.Random('one tree')
    def pt(r, a, y):
        return C + r * math.cos(math.radians(a)), y, C + r * math.sin(math.radians(a))

    # The floor it stands on is hardly wider than its shade.
    root(k, C, C, 13.6, F, 8, seed=91, flat=0.8, ores=8)
    for x, z, r in ((C - 7, C + 6, 3.0), (C + 6, C + 8, 2.4), (C + 2, C - 10, 2.6)):
        for px in range(int(x - r), int(x + r) + 1):
            for pz in range(int(z - r), int(z + r) + 1):
                if math.hypot(px - x, pz - z) <= r and k.get(px, F, pz) == 'leftover_turf':
                    k.set(px, F, pz, 'moss_block')

    # The trunk, and the root that goes straight down. The bark runs in streaks.
    k.wide, k.high = 1.25, 7.0
    limb(k, [(C, F - 5, C), (C + 0.4, F + 4, C - 0.4), (C - 0.8, F + 12, C + 0.4), (C, F + 20, C)], 4.8, 3.7)
    limb(k, [(C, F - 3, C), (C, F - 12, C), (C + 1.4, F - 22, C - 0.6), (C - 1.0, F - 31, C + 0.8), (C, F - 38, C)], 5.4, 1.0)

    # Eight roots. They run over the grass, go over the edge and reach for things.
    holds = {0: (13.0, -45, F - 12), 1: (20.5, 20, F - 16), 3: (17.5, 128, F - 27), 5: (18.0, 214, F - 31), 6: (20.0, 262, F - 20)}
    for i in range(8):
        a = -22.5 + 45 * i
        far = [pt(2.6, a, F + 3.4), pt(6.5, a + 3, F + 1.4), pt(10.5, a - 3, F + 0.7), pt(14.2, a + 2, F - 2.5)]
        if i in holds:
            r, b, y = holds[i]
            far += [pt(r + 3.2, (a + b * 2) / 3, (F + y) / 2 - 1), pt(r + 4.6, b, y - 0.5), pt(r + 1.0, b, y - 3.6), pt(r - 4.5, b + 6, y - 2.4)]
            limb(k, far, 2.1, 0.8)
        else:
            d = rnd.uniform(16, 27)
            far += [pt(16.4, a + 9, F - d * 0.45), pt(13.4, a + 18, F - d * 0.8), pt(14.6, a + 26, F - d)]
            limb(k, far, 2.0, 0.6)
    for i in range(12):
        a, y = 30 * i + rnd.uniform(-8, 8), F - rnd.uniform(9, 27)
        limb(k, [(C, y + 5, C), pt(4.5, a, y + 2), pt(8 + rnd.random() * 3, a + 12, y - 2), pt(8.5 + rnd.random() * 4, a + 20, y - 7)], 1.3, 0.4)

    # The boughs. Half of them have no leaves left.
    tips = []
    def bough(points, r0, r1, twigs, leaf):
        line = limb(k, points, r0, r1)
        for t in twigs:
            i = int(t * (len(line) - 1))
            p, q = line[i], line[min(len(line) - 1, i + 6)]
            along_ = math.degrees(math.atan2(q[2] - p[2], q[0] - p[0]))
            for side in (-1, 1):
                a = math.radians(along_ + side * rnd.uniform(34, 66))
                n, up = rnd.uniform(5, 8.5) * (1.15 - 0.5 * t), rnd.uniform(0.15, 0.75)
                mid = (p[0] + math.cos(a) * n * 0.55, p[1] + up * n * 0.4, p[2] + math.sin(a) * n * 0.55)
                end = (p[0] + math.cos(a + side * 0.25) * n, p[1] + up * n, p[2] + math.sin(a + side * 0.25) * n)
                limb(k, [p, mid, end], max(0.75, r1), 0.4)
                tips.append((end, leaf and rnd.random() < 0.72))
        tips.append((line[-1], leaf))
    FRUIT = [(C + 0.5, F + 16.5, C), (C + 7, F + 19.6, C + 1), (C + 14, F + 21.6, C + 2.4), (C + 21, F + 21.6, C + 3.6), (C + 27, F + 19.6, C + 4.4)]
    bough(FRUIT, 2.3, 0.9, (0.5,), False)
    bough([(C, F + 18, C), (C + 4, F + 27, C + 8), (C + 6, F + 33, C + 15), (C + 9, F + 36, C + 21)], 2.1, 0.7, (0.42, 0.68, 0.86), True)
    bough([(C, F + 18, C), (C - 8, F + 25, C + 7), (C - 15, F + 30, C + 12), (C - 22, F + 31, C + 16)], 2.1, 0.7, (0.4, 0.66, 0.86), True)
    bough([(C, F + 17, C), (C - 9, F + 22, C - 2), (C - 18, F + 26, C - 4), (C - 26, F + 26, C - 5)], 2.1, 0.7, (0.45, 0.72), False)
    bough([(C, F + 19, C), (C - 3, F + 27, C - 8), (C - 6, F + 34, C - 14), (C - 9, F + 36, C - 21)], 2.0, 0.7, (0.42, 0.7, 0.88), True)
    bough([(C, F + 18, C), (C + 7, F + 26, C - 6), (C + 13, F + 32, C - 13), (C + 17, F + 34, C - 20)], 2.0, 0.7, (0.4, 0.66, 0.86), False)
    bough([(C, F + 19, C), (C - 1, F + 28, C), (C + 2, F + 36, C + 1), (C, F + 41, C - 1)], 2.2, 0.7, (0.5, 0.72, 0.9), True)
    for n, ((x, y, z), leaf) in enumerate(tips):
        if not leaf:
            continue
        rx, ry = rnd.uniform(2.7, 3.9), rnd.uniform(1.6, 2.3)
        for px in range(round(x - rx) - 1, round(x + rx) + 2):
            for py in range(round(y - ry), round(y + ry) + 2):
                for pz in range(round(z - rx) - 1, round(z + rx) + 2):
                    d = math.hypot((px - x) / rx, (py - y - 0.6) / ry, (pz - z) / rx) + 0.35 * noise(px + py * 1.7, pz - py, 1.9, n)
                    if d < 1.05 and 0 <= px < 67 and 0 <= pz < 67 and py < 87:
                        k.soft(px, py, pz, {'oak_leaves[persistent=true]': 5, 'azalea_leaves[persistent=true]': 1})

    k.wide, k.high = 1.7, 2.6

    # The one fruit. It is a little warm.
    X, Y, Z = C + 26, F + 12, C + 4
    k.fill(X, Y + 3, Z, X, F + 20, Z, 'oak_wood[axis=y]')
    for px in range(X - 5, X + 6):
        for py in range(Y - 5, Y + 6):
            for pz in range(Z - 5, Z + 6):
                d = math.hypot(px - X, (py - Y) * (1.0 if py < Y else 1.12), pz - Z)
                if d <= 3.7:
                    k.set(px, py, pz, 'shroomlight' if noise(px * 1.3 + py, pz * 1.3 - py, 2.6, 4) > 0.55 else WAX)
    k.set(X, Y + 4, Z, 'oak_wood[axis=y]').set(X, Y + 3, Z, 'oak_wood[axis=y]')
    for dx, dy, dz in ((1, 5, 0), (2, 5, 0), (2, 5, 1), (3, 4, 1), (1, 5, 1), (3, 5, 0)):
        k.set(X + dx, Y + dy, Z + dz, 'oak_leaves[persistent=true]')

    # A stair up to half a house in the fork, and boards along the bough to the fruit. A root had to give way a little at the foot of it.
    winding(k, C, C, 4.7, 7.6, F + 1, F + 15, DECK, per=13.0, turn=0.728, rail=RAIL, clear=3, stringer=None)
    for x in range(C - 3, C):
        for z in range(C - 13, C - 4):
            if k.get(x, F, z) or z > C - 12:
                k.set(x, F, z, BOARD if z % 3 else 'stripped_spruce_wood[axis=x]').air(x, F + 1, z, x, F + 4, z)
    for x in range(C - 9, C + 10):
        for z in range(C - 9, C + 10):
            d, a = math.hypot(x - C, z - C), math.degrees(math.atan2(z - C, x - C)) % 360
            if d < 8.8 and k.empty(x, F + 15, z) and not (d > 4.2 and 214 < a < 317):
                k.set(x, F + 15, z, DECK + '[type=top]')
                k.air(x, F + 16, z, x, F + 18, z) if d > 3.4 else None
                if d > 7.9 and not (a < 22 or a > 352) and not (x == C - 8 and -4 < z - C < 2) or d > 4.6 and 206 < a <= 214:
                    k.set(x, F + 16, z, RAIL)
    for a in (15, 75):
        limb(k, [pt(3.6, a, F + 10.6), pt(7.4, a, F + 14)], 0.8, 0.6, 'stripped_spruce_wood[axis=y]')
    # The rest of it hangs on the boughs.
    for a in (36, 104, 128, 152, 232, 328):
        x, _, z = pt(8.3, a, 0)
        x, z = round(x), round(z)
        top = next((y for y in range(F + 18, F + 38) if not k.empty(x, y, z)), None)
        if top and k.get(x, F + 16, z) == RAIL:
            k.fill(x, F + 17, z, x, top - 1, z, CHAIN)
    # A lamp every so many steps, or it would be a long way up.
    rails = [(x, y, z) for x in range(C - 9, C + 10) for z in range(C - 9, C + 10) for y in range(F + 1, F + 18) if k.get(x, y, z) == RAIL and k.empty(x, y + 1, z)]
    for a, y in [(262 + 40 * i, F + 2.5 + 13 * i / 9) for i in range(1, 9)] + [(118, F + 16), (142, F + 16), (204, F + 16), (342, F + 16)]:
        x, y, z = min(rails, key=lambda p: math.dist(p, pt(7.6, a, y)))
        k.set(x, y + 1, z, 'lantern')
    # One wall of it, with the window.
    for z in range(C - 5, C + 4):
        for y in range(F + 16, F + 21):
            k.set(C - 7, y, z, 'stripped_spruce_wood[axis=y]' if z in (C - 5, C + 3) else 'glass_pane' if C - 3 <= z <= C + 1 and y in (F + 17, F + 18) else BOARD)
        k.set(C - 7, F + 21, z, 'spruce_stairs[facing=east]').set(C - 6, F + 21, z, 'spruce_slab[type=top]' if z % 2 else BOARD).set(C - 5, F + 22, z, 'spruce_stairs[facing=east]') if z > C - 5 else None
    k.set(C - 8, F + 16, C - 2, 'flower_pot').set(C - 8, F + 16, C, 'candle[candles=2,lit=true]').set(C - 8, F + 16, C + 1, 'flower_pot')
    k.set(C - 6, F + 16, C - 1, 'spruce_stairs[facing=west]').set(C - 6, F + 16, C + 1, 'barrel[facing=up]').set(C - 6, F + 17, C + 1, 'candle[candles=3,lit=true]').set(C - 6, F + 16, C - 3, 'white_wool').set(C - 6, F + 17, C - 3, 'red_carpet').set(C - 5, F + 16, C - 4, 'bookshelf')
    k.set(C - 6, F + 20, C - 1, LANTERN)
    walk_ = [(C + 6, F + 16), (C + 9, F + 17), (C + 12, F + 18), (C + 16, F + 19), (C + 20, F + 20), (C + 27, F + 20)]
    for x in range(C + 5, C + 28):
        y = lerp([(a - C, b) for a, b in walk_], x - C)
        half = round(y * 2) / 2
        mid = C + 1 + (x - C) * 0.12
        for dz in (-1, 0, 1):
            z = round(mid) + dz
            k.air(x, math.floor(half) + 1, z, x, math.floor(half) + 3, z)
            k.set(x, math.floor(half), z, DECK + ('[type=bottom]' if half == int(half) else '[type=top]'))
        for z in (round(mid) - 2, round(mid) + 2):
            k.set(x, math.floor(half), z, DECK + '[type=top]').set(x, math.floor(half) + 1, z, RAIL) if x > C + 7 and k.empty(x, math.floor(half) + 1, z) else None
    EY = F + 20
    k.fill(C + 25, EY, C + 1, C + 30, EY, C + 7, DECK + '[type=top]').air(C + 25, EY + 1, C + 1, C + 30, EY + 3, C + 7)
    k.rail([(C + 25, C + 1), (C + 30, C + 1), (C + 30, C + 7), (C + 25, C + 7)], EY + 1, RAIL).set(C + 26, EY + 1, C + 7, 'barrel[facing=up]')
    k.set(C + 29, EY + 1, C + 2, 'candle[candles=3,lit=true]').set(C + 30, EY + 2, C + 7, 'lantern').set(C + 30, EY + 2, C + 1, 'lantern')

    # On the grass: a chair for looking at it from, and what a garden needs.
    for x in range(C + 12, C + 19):
        for z in range(C - 1, C + 2):
            k.set(x, F, z, BOARD if x < C + 18 else DECK + '[type=top]')
    k.fill(C + 13, F - 1, C - 1, C + 17, F - 1, C - 1, 'stripped_spruce_log[axis=x]').fill(C + 13, F - 1, C + 1, C + 17, F - 1, C + 1, 'stripped_spruce_log[axis=x]')
    k.air(C + 11, F + 1, C - 1, C + 18, F + 4, C + 1).set(C + 16, F + 1, C, 'spruce_stairs[facing=west]').set(C + 16, F + 1, C + 1, 'spruce_slab[type=top]').set(C + 16, F + 2, C + 1, 'flower_pot').set(C + 16, F + 1, C - 1, 'lantern')
    post_lamp(k, C - 9, F + 1, C + 1)
    k.set(C - 8, F + 1, C + 6, 'cauldron').set(C - 7, F + 1, C + 8, 'composter').set(C - 9, F + 1, C + 5, 'barrel[facing=up]')
    for x, z, what in ((C - 6, C + 7, 'oxeye_daisy'), (C - 5, C + 9, 'short_grass'), (C + 6, C + 8, 'azure_bluet'), (C + 7, C + 9, 'white_tulip'), (C + 2, C - 10, 'lily_of_the_valley'), (C + 3, C - 11, 'short_grass'), (C + 1, C - 9, 'azure_bluet'), (C - 7, C + 5, 'fern')):
        if k.get(x, F, z) in ('moss_block', 'leftover_turf') and k.empty(x, F + 1, z):
            k.set(x, F + 1, z, what)
    # A swing.
    for z in (C - 11, C - 9):
        x = C - 5
        top = next((y for y in range(F + 40, F + 8, -1) if not k.empty(x, y, z)), None)
        if top:
            k.fill(x, F + 3, z, x, top - 1, z, CHAIN)
    k.fill(C - 5, F + 2, C - 11, C - 5, F + 2, C - 9, DECK + '[type=top]')

    # Down through the foot of the trunk to where the roots begin.
    k.air(C, F + 1, C + 1, C, F + 2, C + 6).air(C, F + 1, C, C, F + 3, C).set(C, F, C + 5, 'stone_bricks').set(C, F, C + 4, 'stone_bricks')
    k.door(C, F + 1, C + 4, 'south', 'spruce_door') if k.get(C - 1, F + 1, C + 4) else None
    k.air(C, F - 9, C, C, F, C).ladder(C, C, F - 9, F, 'south', back='oak_wood[axis=y]')
    k.air(C, F + 1, C, C, F + 2, C).set(C, F - 10, C, 'oak_wood[axis=y]')
    k.ball(C, F - 7, C + 2, 3.2, 'air').disc(C, F - 10, C + 2, 3.6, 'oak_planks').ladder(C, C, F - 9, F, 'south', back='oak_wood[axis=y]')
    for y in range(F - 9, F - 4):
        k.set(C, y, C - 1, 'oak_wood[axis=y]')
    k.set(C - 2, F - 9, C + 3, 'barrel[facing=up]').set(C - 2, F - 8, C + 3, 'candle[candles=3,lit=true]').set(C - 1, F - 9, C + 4, 'barrel[facing=north]').set(C + 2, F - 9, C + 4, 'spruce_stairs[facing=south]')

    def piece(x, z, y, w, d, block, seed):
        """A torn piece of floor: w across, d deep, ragged at the rim, with some of what was under it."""
        for px in range(x - w, x + w + 1):
            for pz in range(z - d, z + d + 1):
                e = max(abs(px - x) / (w + 0.5), abs(pz - z) / (d + 0.5)) + 0.22 * noise(px, pz, 1.8, seed)
                if e < 1.02:
                    k.air(px, y + 1, pz, px, y + 4, pz)
                    k.set(px, y, pz, block(px, pz) if callable(block) else block).set(px, y - 1, pz, BACKING if e < 0.92 else 'spruce_slab[type=top]')
                    if e < 0.6:
                        k.set(px, y - 2, pz, BACKING)
    def way_(a, b, sag=1.0):
        return bridge(k, a, b, sag=sag, wide=2.0, slab=DECK, rail=RAIL)

    # A door.
    DX, DZ, DY = C + 10, C - 9, F - 12
    piece(DX, DZ, DY, 3, 3, 'dark_oak_planks', 1)
    k.fill(DX - 1, DY + 1, DZ, DX - 1, DY + 4, DZ, 'stripped_dark_oak_log[axis=y]').fill(DX + 1, DY + 1, DZ, DX + 1, DY + 4, DZ, 'stripped_dark_oak_log[axis=y]').fill(DX - 1, DY + 4, DZ, DX + 1, DY + 4, DZ, 'stripped_dark_oak_log[axis=x]').set(DX, DY + 3, DZ, 'glass_pane')
    k.door(DX, DY + 1, DZ, 'north', 'dark_oak_door').set(DX, DY + 1, DZ + 1, 'red_carpet').set(DX + 2, DY + 1, DZ - 1, 'decorated_pot').set(DX + 2, DY + 1, DZ, 'lantern')
    k.air(C + 1, F - 9, C - 1, C + 5, F - 7, C + 2)
    way_((C + 3, F - 9, C + 1), (DX, DY + 1, DZ + 3), 0.4)
    # A bath.
    BX, BZ, BY = C + 19, C + 5, F - 16
    piece(BX, BZ, BY, 4, 5, lambda x, z: 'smooth_quartz' if (x + z) % 2 else 'cyan_terracotta', 2)
    k.fill(BX, BY + 1, BZ - 3, BX + 3, BY + 2, BZ + 2, 'smooth_quartz').air(BX + 1, BY + 2, BZ - 2, BX + 2, BY + 2, BZ + 1).fill(BX + 1, BY + 1, BZ - 2, BX + 2, BY + 1, BZ + 1, 'smooth_quartz').fill(BX + 1, BY + 2, BZ - 2, BX + 2, BY + 2, BZ + 1, 'water')
    k.set(BX + 3, BY + 3, BZ - 3, 'candle[candles=3,lit=true]').set(BX, BY + 3, BZ + 2, 'candle[candles=2,lit=true]').set(BX - 2, BY + 1, BZ - 3, 'white_wool').set(BX - 2, BY + 2, BZ - 3, 'light_blue_carpet').set(BX - 1, BY + 1, BZ, 'light_blue_carpet').set(BX - 1, BY + 1, BZ + 1, 'light_blue_carpet').set(BX - 3, BY + 1, BZ + 3, 'lantern')
    way_((DX + 3, DY + 1, DZ - 1), (BX - 1, BY + 1, BZ - 5), 0.8)
    # Eleven steps.
    SX, SZ, SY = C - 2, C + 15, BY - 11
    for i in range(11):
        x = SX + i
        for w in range(3):
            k.air(x, SY + 1 + i, SZ + w, x, SY + 5 + i, SZ + w).set(x, SY + 1 + i, SZ + w, '%s_stairs[facing=east]' % ('mangrove' if w == 1 else 'dark_oak')).set(x, SY + i, SZ + w, 'dark_oak_stairs[facing=west,half=top]' if i else 'dark_oak_planks')
        k.set(x, SY + 1 + i, SZ + 3, 'dark_oak_planks').set(x, SY + i, SZ + 3, 'dark_oak_planks').set(x, SY + 2 + i, SZ + 3, 'dark_oak_fence')
    k.fill(SX + 10, SY + 12, SZ + 3, SX + 10, SY + 14, SZ + 3, 'stripped_dark_oak_log[axis=y]').set(SX + 10, SY + 15, SZ + 3, 'gold_block')
    k.fill(SX + 11, BY, SZ, SX + 12, BY, SZ + 2, 'dark_oak_planks')
    way_((BX - 2, BY + 1, BZ + 5), (SX + 12, BY + 1, SZ + 1), 0.3)
    # A chair, with the lamp and the books that were by it.
    RX, RZ, RY = C - 9, C + 14, SY
    piece(RX, RZ, RY, 5, 4, lambda x, z: 'spruce_planks' if z % 4 else 'stripped_spruce_wood[axis=x]', 3)
    k.fill(SX - 3, RY, SZ, SX - 1, RY, SZ + 2, 'spruce_planks').air(SX - 3, RY + 1, SZ, SX - 1, RY + 3, SZ + 2)
    k.shelves(RX + 2, RY + 1, RZ - 4, 'south', 5, 3).rug(RX - 2, RZ - 1, RX + 1, RZ + 2, RY + 1, 'green', 'brown')
    k.set(RX - 1, RY + 1, RZ, 'red_wool').fill(RX - 2, RY + 1, RZ - 1, RX - 2, RY + 2, RZ + 1, 'red_wool').set(RX - 1, RY + 1, RZ - 1, 'red_wool').set(RX - 1, RY + 1, RZ + 1, 'red_wool').set(RX - 1, RY + 1, RZ, 'crimson_stairs[facing=west]')
    k.fill(RX - 3, RY + 1, RZ + 2, RX - 3, RY + 4, RZ + 2, 'waxed_lightning_rod[facing=up]').set(RX - 3, RY + 5, RZ + 2, WAX).set(RX - 3, RY + 6, RZ + 2, 'smooth_sandstone_slab[type=bottom]').set(RX + 1, RY + 1, RZ - 2, 'candle[candles=2,lit=true]')
    # A bed.
    HX, HZ, HY = C - 15, C - 9, F - 31
    piece(HX, HZ, HY, 4, 4, lambda x, z: 'birch_planks' if x % 3 else 'stripped_birch_wood[axis=z]', 4)
    k.bed(HX - 1, HY + 1, HZ - 1, 'north', 'white').bed(HX, HY + 1, HZ - 1, 'north', 'white').fill(HX - 2, HY + 1, HZ - 3, HX + 1, HY + 2, HZ - 3, 'spruce_planks').set(HX + 1, HY + 1, HZ - 2, 'barrel[facing=up]').set(HX + 1, HY + 2, HZ - 2, 'candle[candles=2,lit=true]').set(HX - 2, HY + 1, HZ - 2, 'spruce_slab[type=top]').set(HX - 2, HY + 2, HZ - 2, 'flower_pot')
    k.fill(HX - 1, HY + 1, HZ + 1, HX, HY + 1, HZ + 2, 'light_blue_carpet')
    way_((RX - 4, RY + 1, RZ - 4), (HX - 1, HY + 1, HZ + 4), 0.6)
    # A clock, further out than anybody can get.
    KX, KZ, KY = C - 3, C - 20, F - 20
    piece(KX, KZ, KY, 3, 2, 'spruce_planks', 5)
    k.fill(KX - 1, KY + 1, KZ - 1, KX + 1, KY + 8, KZ - 1, 'dark_oak_planks').fill(KX - 1, KY + 1, KZ, KX + 1, KY + 1, KZ, 'dark_oak_planks').fill(KX - 1, KY + 6, KZ, KX + 1, KY + 8, KZ, 'smooth_quartz').set(KX, KY + 7, KZ, 'gold_block').set(KX, KY + 9, KZ - 1, 'gold_block')
    for x in (KX - 1, KX + 1):
        k.fill(x, KY + 2, KZ, x, KY + 5, KZ, 'stripped_dark_oak_log[axis=y]').set(x, KY + 9, KZ, 'dark_oak_stairs[facing=%s]' % ('east' if x < KX else 'west')).set(x, KY + 9, KZ - 1, 'dark_oak_stairs[facing=%s]' % ('east' if x < KX else 'west'))
    k.set(KX, KY + 9, KZ, 'dark_oak_planks').fill(KX, KY + 3, KZ, KX, KY + 5, KZ, 'waxed_copper_chain[axis=y]').set(KX, KY + 2, KZ, 'gold_block').set(KX + 2, KY + 1, KZ, 'lantern')

    # The lowest lamp.
    LY = F - 37
    k.disc(C, LY, C, 3.6, BOARD).disc(C, LY - 1, C, 2.4, 'oak_wood[axis=y]').air(C - 3, LY + 1, C - 3, C + 3, LY + 3, C + 3)
    limb(k, [(C - 1, F - 30, C + 0.8), (C, LY + 3, C), (C, LY, C)], 1.3, 1.0)
    way_((HX + 4, HY + 1, HZ + 1), (C - 3, LY + 1, C - 1), 0.4)
    post_lamp(k, C + 2, LY + 1, C)

    # Lamps for company.
    for x, z, y in ((C + 5, C + 10, F + 22), (C + 8, C + 18, F + 27), (C - 11, C + 9, F + 20), (C - 19, C + 14, F + 24), (C - 14, C - 3, F + 17), (C - 22, C - 5, F + 19), (C - 5, C - 13, F + 24), (C - 8, C - 19, F + 28), (C + 9, C - 9, F + 20), (C + 15, C - 17, F + 26), (C + 1, C + 1, F + 30), (C + 11, C + 2, F + 17)):
        near = next(((x + a, z + b) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (2, 0), (0, 2), (-2, 0), (0, -2)) if any(not k.empty(x + a, j, z + b) for j in range(y + 2, y + 12)) and k.empty(x + a, y, z + b)), None)
        if near:
            hung(k, near[0], y, near[1], LANTERN, most=14)
    for i in range(10):
        a = 36 * i + 11
        x, y, z = pt(rnd.uniform(9, 19), a, 0)
        x, z = round(x), round(z)
        low = next((y for y in range(4, F - 3) if not k.empty(x, y, z)), None)
        if low and low > 6 and 'planks' not in k.get(x, low, z) and k.empty(x, low - 1, z):
            k.set(x, low - 1, z, CHAIN).set(x, low - 2, z, LANTERN)

    # From the dark to the chair there is a stair of light.
    light_stair(k, 0, 1, C + 14, 'east', RY - 1, 2)
    k.fill(RY - 1, RY, C + 14, RX - 4, RY, C + 15, STEP)

    k.stand(C - 2, F + 1, C + 10, 160, 'gleamhold').zone('post', C + 12, F + 1, C, C + 12, F + 1, C)
    k.note(C + 2, F + 1, C + 10, 'Good Morning', 'I say good morning to the tree. One of us should.', 'It has one fruit. It has had it for as long as I have had one chair. We both like having something to look forward to.', facing='south')
    k.note(C + 28, EY + 1, C + 6, 'Nearly', 'I came up here once with the scissors. We talked it over. I went down again.', facing='north')
    k.note(C + 1, F - 9, C + 4, 'What It Holds', 'The roots took hold of what was falling past. A door. A bath. Eleven steps. A chair. A bed.', 'And a clock. It says ten past six. That is still right in the window.', 'I never saw it reach for them. It was always just holding them.', facing='north')
    k.note(DX - 2, DY + 1, DZ + 2, 'The Door', 'I knock. It is only manners.', facing='south')
    k.note(BX - 2, BY + 1, BZ + 2, 'The Bath', 'It fills by itself. I have not found out where the water comes from. I have stopped looking in case it minds.', facing='west')
    k.note(C - 2, LY + 1, C + 1, 'The Lowest Lamp', 'This is as far down as I have a lamp.', 'I let a match fall from here and counted. I am still counting.', facing='west')
    k.loot(C + 27, EY + 1, C + 2, 'south', 'almost_one_tree').loot(C + 1, LY + 1, C - 2, 'south', 'almost_one_tree').loot(RX + 3, RY + 1, RZ + 2, 'west', 'almost_one_tree', 'barrel')
    let_hang(k)


# 6. Most Of A Tuesday

MORNING = (('smooth_sandstone', 0.10), ('white_terracotta', 0.19), ('calcite', 0.31), ('packed_ice', 0.60), ('blue_ice', 0.82), ('light_blue_concrete', 9.0))


def tuesday(c):
    """The bright part. A street where it is still ten past six on a Tuesday morning: five houses that are only as deep as somebody looked, the front half of a tram, the sun on two
    chains and over it all a sheet of blue sky, torn at the rim, with boards behind it and a washing pole under the corner that had come down."""
    k = Potter(c.build('almost_tuesday', (86, 70, 60), 'most of a Tuesday. One street of the last morning is left with a sheet of its own sky over it. It is ten past six there and it stays ten past '
                       'six. On the back of the sky it says what it was ordered as'), grain=(2.2, 1.6))
    F, G, ZF, ZB = 17, 18, 23, 13
    L1, L2, L3 = G + 6, G + 11, G + 16
    W = (12, 24, 32, 46, 54, 70)
    LOAF, RED, OAK = 'brown_mushroom_block', 'red_concrete', 'dark_oak_planks'
    rnd = random.Random('tuesday')

    # The ground. It was made to be as large as the street.
    root(k, 42, 29, 38.0, F, 16, seed=57, flat=0.9, ores=12, squash=0.68)
    def ground(x, z, top, y=F):
        deep = 2 + int(4 * noise(x, z, 4.0, 6))
        for j in range(y - deep, y):
            if k.empty(x, j, z):
                k.set(x, j, z, BACKING)
        k.set(x, y, z, top)
    ROAD = {'cobblestone': 4, 'andesite': 2, 'stone_bricks': 2}
    for x in range(3, 82):
        for z in range(27, 33):
            ground(x, z, 'polished_deepslate' if z in (28, 31) else ROAD)
    for x in range(10, 74):
        for z in range(ZB if 12 <= x <= 62 else 24, 27):
            ground(x, z, 'stone_bricks')
            if z > ZF:
                k.set(x, G, z, 'smooth_stone_slab[type=bottom]')
    for x in range(29, 58):
        for z in range(33, 48):
            ground(x, z, 'stone_bricks' if x in (29, 57) or z in (33, 47) or (x - 29) % 7 == 0 or (z - 33) % 7 == 0 else {'smooth_stone': 5, 'andesite': 2})
    for x in range(58, 76):
        for z in range(33, 36):
            ground(x, z, 'smooth_stone' if z > 33 else 'stone_bricks')

    # the sky
    def tower_(x, z, by=0):
        return 35 - by <= x <= 43 + by and 16 - by <= z <= 24 + by

    def sky(x, z):
        """How high the underside of the sky is over a column. None where it is torn or worn through."""
        u, v = (x - 43) / 41.5, (z - 29.5) / 27.5
        rim = (abs(u) ** 3.4 + abs(v) ** 3.4) ** (1 / 3.4)
        if tower_(x, z):
            return None
        if math.hypot(x - 9, z - 48) > 4.5 and rim > 0.93 + 0.19 * (noise(x, z, 5.5, 3) - 0.5) + (0.12 if x > 74 and 21 < z < 39 else 0) + (0.05 if x < 16 and z > 40 else 0):
            return None
        if noise(x, z, 2.7, 8) > 0.93 and not tower_(x, z, 6) and rim < 0.86:
            return None
        h = 48 + 1.35 * math.sin(x * 0.13 + 1.1) * math.cos(z * 0.16) - 10.5 * math.exp(-((x - 6) ** 2 + (z - 51) ** 2) / 330.0)
        near = math.exp(-((x - 44) ** 2 + (z - 20) ** 2) / 90.0)
        return round(h * (1 - near) + 48 * near)

    def hue(x, z):
        """Its colour: day comes up in the east. In the far west there is still some night in it."""
        t = (84 - x) / 82 + 0.10 * (noise(x, z, 7, 21) - 0.5) + 0.05 * (noise(x, z, 2.4, 22) - 0.5) + 0.03 * abs(z - 30) / 26
        return next(block for block, upto in MORNING if t < upto)

    CLOUDS = ((21, 19, 9, 3.6), (30, 43, 10, 4.2), (58, 40, 8, 3.8), (64, 13, 9, 3.2), (13, 33, 5.5, 2.6), (74, 46, 5, 2.4))
    def cloud(x, z):
        return max(1 - math.hypot((x - a) / b, (z - d) / e) + 0.5 * (noise(x, z, 2.8, 31 + i) - 0.5) for i, (a, d, b, e) in enumerate(CLOUDS))
    for x in range(86):
        for z in range(60):
            y = sky(x, z)
            if y is None:
                continue
            k.set(x, y, z, hue(x, z))
            # Behind it there are boards on a frame. They are a little smaller than what is nailed to them.
            if all(sky(x + a, z + b) is not None or tower_(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                k.set(x, y + 1, z, 'stripped_spruce_wood[axis=%s]' % ('x' if z % 9 == 2 else 'z') if x % 11 == 5 or z % 9 == 2 else {'spruce_planks': 5, 'oak_planks': 2})
            up_ = cloud(x, z)
            for j in range(1, 1 + (0 if up_ < 0 else 1 if up_ < 0.42 else 2)):
                k.set(x, y - j, z, 'white_wool')
    k.set(9, sky(9, 22) or 48, 22, WAX).set(16, sky(16, 10) or 48, 10, PEARL)

    # the sun
    SX, SY, SZ = 82, 28, 30
    for dy in range(-10, 11):
        for dz in range(-10, 11):
            d = math.hypot(dy, dz)
            if d <= 9.6:
                k.set(SX, SY + dy, SZ + dz, 'shroomlight' if d > 8.4 or d > 7.2 and noise(dy, dz, 2.0, 5) > 0.62 else WAX)
                if d < 7.4:
                    k.set(SX - 1, SY + dy, SZ + dz, WAX)
                if d < 8.8:
                    k.set(SX + 1, SY + dy, SZ + dz, 'stripped_spruce_wood[axis=y]' if dz % 6 == 0 else 'spruce_planks')
    for dz in (-6, 6):
        foot = SY + int(math.sqrt(9.6 ** 2 - 36)) + 1
        k.fill(SX, foot, SZ + dz, SX, (sky(SX, SZ + dz) or 48) - 1, SZ + dz, CHAIN)

    # the houses. Each is as deep as somebody looked, and there the light goes on for a bit
    PLASTER = {'white_terracotta': 5, 'calcite': 2}
    tops = {12: L2, 24: L3, 32: L3 + 1, 46: L3 + 1, 54: L3}
    for x, y in tops.items():
        k.fill(x, G + 1, ZB + 1, x, y, ZF, {'bricks': 5, 'mud_bricks': 1} if x == 12 else PLASTER).fill(x, G, ZB, x, y, ZB, STEP)
    for a, b, ys, woods in ((12, 24, (G, L1, L2), ('terracotta', 'spruce_planks', 'oak_planks')), (24, 32, (G, L1, L2, L3), ('polished_andesite', 'birch_planks', 'oak_planks', 'spruce_planks')),
                            (32, 46, (G, L1, L2, L3), ('stone_bricks', 'dark_oak_planks', 'spruce_planks', 'stone_bricks')), (46, 54, (G, L1, L2), ('mossy_stone_bricks', 'cherry_planks', 'birch_planks')),
                            (54, 62, (G, L1, L2), ('polished_andesite', 'oak_planks', 'spruce_planks'))):
        for y, wood in zip(ys, woods):
            k.fill(a + 1, y, ZB, b - 1, y, ZF - 1, wood)
            if y == G:
                k.fill(a, y, ZB, b, y, ZB, STEP)
            if y > G:
                for x in range(a + 2, b, 3):
                    k.fill(x, y - 1, ZB + 1, x, y - 1, ZF - 1, 'stripped_spruce_log[axis=z]')
    for x in W[:-1]:
        for y in (G, L1, L2) + ((L3,) if tops.get(x, 0) >= L3 else ()):
            k.fill(x, y, 9, x, y, ZB - 1, 'end_rod[facing=south]')
        k.fill(x, G + 1, 9, x, tops[x] - 1, 9, 'end_rod[facing=up]')
    for y in (G, L1, L2):
        for x in range(W[0] + 1, 62):
            k.soft(x, y, 9, 'end_rod[facing=east]')
    for x in range(25, 54):
        k.soft(x, L3, 9, 'end_rod[facing=east]')
    for x in range(48, 54, 3):
        k.fill(x, L3, ZB + 1, x, L3, ZF - 1, 'stripped_spruce_log[axis=z]')

    def front(x0, x1, top, wall, trim, eaves, courses, z=ZF):
        """The face of a house: a wall that ends in a gable of its own, a strip up both sides, a ledge at each floor and a cap along the top."""
        slab = trim + '_slab'
        for x in range(x0, x1 + 1):
            k.fill(x, G, z, x, top(x), z, wall).set(x, top(x) + 1, z, slab + '[type=bottom]')
            for y in courses:
                k.set(x, y, z + 1, slab + '[type=top]')
            k.set(x, eaves, z + 1, trim + '_stairs[facing=north,half=top]')
        for x in (x0, x1):
            k.fill(x, G + 1, z + 1, x, eaves - 1, z + 1, {'brick': 'bricks', 'dark_oak': 'stripped_dark_oak_log[axis=y]'}.get(trim, trim))

    def roof(x0, x1, y, stairs, rise=2):
        """Its two slopes run from the gable to the cut."""
        block = {'brick_stairs': 'bricks', 'deepslate_tile_stairs': 'deepslate_tiles', 'spruce_stairs': 'spruce_planks', 'mud_brick_stairs': 'mud_bricks'}[stairs]
        i = 0
        while x0 + i <= x1 - i:
            for x, way in ((x0 + i, 'east'), (x1 - i, 'west')):
                for z in range(ZB, ZF):
                    j = y + rise * i
                    if rise == 2:
                        k.set(x, j, z, STEP if z == ZB else block)
                        j += 1
                    k.set(x, j, z, STEP if z == ZB else block if x0 + i == x1 - i else '%s[facing=%s]' % (stairs, way))
            i += 1

    def pots(*spots):
        for x, y, z in spots:
            k.soft(x, y, z, ('flower_pot', 'potted_red_tulip', 'potted_azure_bluet', 'potted_oxeye_daisy')[(x * 3 + y) % 4])

    def doorstep(x, side=1):
        """A step to stand things on, and the milk."""
        k.fill(x - 1, G, ZF + 1, x + 1, G, ZF + 1, 'smooth_stone').set(x + side, G + 1, ZF + 1, 'white_candle[candles=2,lit=false]')

    # 1. The bakery. It is the only one that was up before this.
    front(12, 24, lambda x: L2 + 2 * (min(x - 12, 24 - x) | 1) + 2, {'smooth_sandstone': 6, 'cut_sandstone': 1}, 'brick', L2, (L1,))
    roof(12, 24, L2 + 1, 'brick_stairs')
    k.fill(13, G + 1, ZF, 23, G + 5, ZF, OAK)
    for x in (15, 21):
        k.window(x, G + 2, ZF, 'south', 3, 3, 'glass_pane')
        k.window(x + (x < 18), L1 + 2, ZF, 'south', 2, 3, 'glass_pane', sill='brick_slab[type=top]', lintel='brick_stairs', shutters='spruce_trapdoor', box=None)
        k.window(x, L2 + 2, ZF, 'south', 1, 2, 'glass_pane', sill='brick_slab[type=top]')
        pots((x + (x < 18), L1 + 2, ZF + 1), (x + (x < 18) - 1, L1 + 2, ZF + 1))
    k.window(18, L2 + 9, ZF, 'south', 1, 2, 'glass_pane', sill='brick_slab[type=top]')
    for x in range(13, 24):
        k.set(x, G + 5, ZF + 1, 'red_wool' if x % 2 else 'white_wool').set(x, G + 4, ZF + 2, 'red_wool' if x % 2 else 'white_wool')
    doorstep(18)
    k.air(18, G + 1, ZF, 18, G + 3, ZF).door(18, G + 1, ZF, 'south', 'birch_door', opened=True).set(18, G + 3, ZF, 'glass_pane')
    k.window(12, G + 2, 18, 'west', 2, 3, 'glass_pane', sill='brick_slab[type=top]', lintel='brick_stairs').window(12, L1 + 2, 20, 'west', 2, 3, 'glass_pane', sill='brick_slab[type=top]', lintel='brick_stairs', shutters='spruce_trapdoor')
    k.fill(11, G, 14, 11, L2 + 5, 15, 'bricks').set(11, L2 + 6, 14, 'brick_slab[type=bottom]').set(11, L2 + 6, 15, 'brick_slab[type=bottom]').fill(11, G, ZF, 11, L2, ZF, 'bricks')
    for z in range(16, ZF):
        k.set(11, L1, z, 'brick_slab[type=top]').set(11, L2, z, 'brick_stairs[facing=east,half=top]')
    # A sack of flour that has been on its way up since ten past six.
    k.fill(17, L2 + 1, ZF, 19, L2 + 4, ZF, 'air').fill(18, L2 + 7, ZF, 18, L2 + 7, ZF + 3, 'stripped_dark_oak_log[axis=z]').fill(18, L1 + 4, ZF + 3, 18, L2 + 6, ZF + 3, CHAIN).fill(18, L1 + 2, ZF + 3, 18, L1 + 3, ZF + 3, 'white_wool')
    for x in (16, 20):
        k.fill(x, L2 + 1, ZF + 1, x, L2 + 4, ZF + 1, 'spruce_trapdoor[facing=south,half=bottom,open=true]')
    k.fill(17, L2 + 1, ZF, 19, L2 + 1, ZF, 'spruce_fence')

    # 2. The narrow house has the stairs for everybody.
    BELL = (L3 + 3, L3 + 7, L3 + 9, L3 + 10, L3 + 11)
    front(24, 32, lambda x: BELL[min(x - 24, 32 - x)], {'waxed_oxidized_cut_copper': 4, 'waxed_weathered_cut_copper': 1}, 'smooth_quartz', L3, (L1, L2))
    roof(24, 32, L3 + 1, 'deepslate_tile_stairs')
    for y in (L1, L2):
        k.air(27, y + 1, ZF, 29, y + 4, ZF).fill(26, y + 1, ZF + 1, 30, y + 4, ZF + 1, 'smooth_quartz').fill(27, y + 2, ZF + 1, 29, y + 4, ZF + 1, 'glass_pane').fill(27, y, ZF, 29, y, ZF, 'birch_planks')
        for x in range(26, 31):
            k.set(x, y, ZF + 1, 'smooth_quartz_stairs[facing=north,half=top]' if y == L1 else 'smooth_quartz')
        k.fill(27, y + 1, ZF, 29, y + 1, ZF, 'dark_oak_slab[type=bottom]')
    k.fill(26, L3, ZF + 1, 30, L3, ZF + 1, 'smooth_quartz_slab[type=top]')
    k.window(28, L3 + 2, ZF, 'south', 3, 3, 'glass_pane', sill='smooth_quartz_slab[type=top]', lintel='smooth_quartz_stairs').window(28, L3 + 8, ZF, 'south', 1, 1, 'glass_pane')
    pots((27, L3 + 1, ZF + 1), (29, L3 + 1, ZF + 1))
    for x in (26, 30):
        k.window(x, G + 2, ZF, 'south', 1, 2, 'glass_pane', sill='smooth_quartz_slab[type=top]')
    doorstep(28)
    k.air(28, G + 1, ZF, 28, G + 2, ZF).door(28, G + 1, ZF, 'south', 'dark_oak_door', opened=True).set(28, G + 3, ZF, 'glass_pane').fill(27, G + 4, ZF + 1, 29, G + 4, ZF + 1, 'smooth_quartz_slab[type=top]')

    # 3. The clock. Its foot is a passage, its head is through the sky.
    BRICKS = 'bricks'
    front(32, 46, lambda x: L3 + 1, BRICKS, 'smooth_quartz', L3, (L1, L2))
    k.fill(35, G, 24, 43, 49, 24, BRICKS).fill(36, G + 1, ZF, 42, L3, ZF, 'air').fill(36, L1, ZF, 42, L1, ZF, OAK).fill(36, L2, ZF, 42, L2, ZF, 'spruce_planks').fill(35, G, ZF, 35, L3, ZF, BRICKS).fill(43, G, ZF, 43, L3, ZF, BRICKS)
    for x in (35, 43):
        k.fill(x, L3, 16, x, 49, 24, BRICKS)
    k.fill(35, L3, 16, 43, 49, 16, BRICKS).fill(36, L3, 17, 42, 49, 23, 'air')
    for x in (35, 43):
        for z in (15, 25):
            for y in range(L1 + 1 if z == 25 else L3 + 1, 50):
                k.set(x, y, z, 'smooth_quartz' if y % 4 > 1 else 'bricks')
        for z in (16, 24):
            o = x + (1 if x > 39 else -1)
            for y in range(L3 + 2, 50):
                k.soft(o, y, z, 'smooth_quartz' if y % 4 > 1 else 'bricks')
    for y in (L1, L2, L3 + 1):
        k.fill(34 if y > L2 else 35, y, 25, 44 if y > L2 else 43, y, 25, 'smooth_quartz_stairs[facing=north,half=top]')
    # Its face. Ten past six.
    CY = 41
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            far, near = max(abs(dx), abs(dy)), min(abs(dx), abs(dy))
            rim = far == 4 and near <= 2 or far == near == 3
            if rim or far < 4:
                k.set(39 + dx, CY + dy, 24, 'smooth_quartz').set(39 + dx, CY + dy, 25, 'polished_blackstone' if rim else 'air')
    for dx, dy in ((0, 3), (3, 0), (-3, 0)):
        k.set(39 + dx, CY + dy, 24, 'gold_block')
    for dx, dy in ((0, 0), (0, -1), (0, -2), (1, 1), (2, 1), (3, 2)):
        k.set(39 + dx, CY + dy, 25, 'gold_block' if not (dx or dy) else 'black_concrete')
    k.window(39, L1 + 1, 24, 'south', 3, 4, 'glass_pane', lintel='smooth_quartz_stairs').window(39, L2 + 2, 24, 'south', 3, 3, 'glass_pane', sill='smooth_quartz_slab[type=top]', lintel='smooth_quartz_stairs')
    k.fill(37, L1, 25, 41, L1, 26, 'smooth_quartz_slab[type=top]').fill(37, L1 + 1, 26, 41, L1 + 1, 26, 'iron_bars').set(37, L1 + 1, 25, 'iron_bars').set(41, L1 + 1, 25, 'iron_bars')
    k.set(39, L1 + 1, 24, 'air').set(39, L1 + 2, 24, 'air')
    pots((38, L1 + 1, 25), (40, L1 + 1, 25))
    # The passage and a small shop on either side of it.
    for x in (37, 41):
        k.fill(x, G + 1, ZB + 1, x, L1 - 1, 24, BRICKS)
    k.fill(38, G, ZB + 1, 40, G, 24, 'stone_bricks').air(38, G + 1, ZB, 40, G + 4, 25).fill(38, G + 5, ZB + 1, 40, G + 5, 24, 'bricks')
    for z in range(ZB + 1, 25):
        k.set(38, G + 4, z, 'brick_stairs[facing=west,half=top]').set(40, G + 4, z, 'brick_stairs[facing=east,half=top]')
    k.set(39, G + 5, 25, 'smooth_quartz').set(38, G + 5, 25, 'smooth_quartz_slab[type=top]').set(40, G + 5, 25, 'smooth_quartz_slab[type=top]')
    hung(k, 39, G + 4, 19, LANTERN)
    for x in (34, 45):
        k.fill(x - 1, G + 1, ZF, x, G + 5, ZF, OAK)
        k.window(x, G + 2, ZF, 'south', 2, 3, 'glass_pane', sill='smooth_quartz_slab[type=top]')
        k.window(x, L1 + 2, ZF, 'south', 2, 3, 'glass_pane', sill='smooth_quartz_slab[type=top]', lintel='smooth_quartz_stairs').window(x, L2 + 2, ZF, 'south', 2, 2, 'glass_pane', sill='smooth_quartz_slab[type=top]')
    for x in (37, 41):
        k.air(x, G + 1, 18, x, G + 3, 19)
    # What is over the sky: the bell, stopped on the way, and a green roof.
    k.fill(35, 50, 16, 43, 50, 24, 'smooth_quartz')
    for x in (35, 36, 42, 43):
        for z in (16, 17, 23, 24):
            if x in (35, 43) or z in (16, 24):
                k.fill(x, 51, z, x, 55, z, BRICKS)
    for x, z in ((35, 16), (43, 16), (35, 24), (43, 24)):
        k.set(x, 52, z, 'smooth_quartz').set(x, 54, z, 'smooth_quartz')
    k.fill(37, 51, 16, 41, 51, 16, 'stone_brick_wall').fill(37, 51, 24, 41, 51, 24, 'stone_brick_wall').fill(35, 51, 18, 35, 51, 22, 'stone_brick_wall').set(43, 51, 18, 'stone_brick_wall').set(43, 51, 22, 'stone_brick_wall')
    k.fill(35, 56, 16, 43, 56, 24, 'smooth_quartz').fill(36, 56, 17, 42, 56, 23, 'air').fill(36, 56, 20, 42, 56, 20, 'stripped_dark_oak_log[axis=x]').set(39, 55, 20, 'bell[attachment=ceiling,facing=east]')
    for a, way in ((37, 'west'), (41, 'east')):
        k.set(a, 55, 16, 'brick_stairs[facing=%s,half=top]' % way).set(a, 55, 24, 'brick_stairs[facing=%s,half=top]' % way)
    for a, way in ((18, 'north'), (22, 'south')):
        k.set(35, 55, a, 'brick_stairs[facing=%s,half=top]' % way).set(43, 55, a, 'brick_stairs[facing=%s,half=top]' % way)
    k.set(37, 55, 20, LANTERN).set(41, 55, 20, LANTERN)
    top = 57
    for i in range(6):
        for x in range(34 + i, 45 - i):
            for z in range(15 + i, 26 - i):
                if x in (34 + i, 44 - i) or z in (15 + i, 25 - i) or i == 5:
                    way = 'south' if z == 15 + i else 'north' if z == 25 - i else 'east' if x == 34 + i else 'west'
                    k.set(x, top + i, z, 'waxed_oxidized_cut_copper_stairs[facing=%s]' % way if i < 5 else 'waxed_oxidized_cut_copper')
    k.fill(39, top + 6, 20, 39, top + 8, 20, 'waxed_lightning_rod[facing=up]').set(39, top + 9, 20, 'gold_block').set(40, top + 8, 20, 'waxed_lightning_rod[facing=east]').set(38, top + 8, 20, 'waxed_lightning_rod[facing=west]')

    # 4. The flower shop.
    NECK = (L3 + 1, L3 + 3, L3 + 8, L3 + 8, L3 + 9)
    front(46, 54, lambda x: NECK[min(x - 46, 54 - x)], {'yellow_terracotta': 5, 'smooth_red_sandstone': 1}, 'smooth_quartz', L3, (L1, L2))
    roof(46, 54, L3 + 1, 'mud_brick_stairs', 1)
    k.set(47, L3 + 5, ZF, 'smooth_quartz_stairs[facing=east]').set(53, L3 + 5, ZF, 'smooth_quartz_stairs[facing=west]').set(46, L3 + 3, ZF, 'smooth_quartz_stairs[facing=east]').set(54, L3 + 3, ZF, 'smooth_quartz_stairs[facing=west]')
    for x in (48, 53):
        k.window(x, G + 2, ZF, 'south', 2, 3, 'glass_pane')
        for y in (L1 + 2, L2 + 2):
            k.window(x, y, ZF, 'south', 2, 3 if y < L2 else 2, 'glass_pane', sill='smooth_quartz_slab[type=top]', lintel='smooth_quartz_slab[type=bottom]')
        pots((x, L2 + 2, ZF + 1))
    k.window(50, L3 + 3, ZF, 'south', 3, 3, 'glass_pane', sill='smooth_quartz_slab[type=top]')
    for x in range(47, 54):
        k.set(x, G + 5, ZF + 1, 'green_wool' if x % 2 else 'white_wool').set(x, G + 4, ZF + 2, 'green_wool' if x % 2 else 'white_wool')
    k.fill(49, G, ZF + 1, 51, G, ZF + 1, 'smooth_stone')
    k.air(50, G + 1, ZF, 50, G + 2, ZF).door(50, G + 1, ZF, 'south', 'spruce_door', opened=True).set(50, G + 3, ZF, 'glass_pane')
    for x, step in ((47, 2), (48, 1), (52, 1), (53, 2)):
        k.fill(x, G, ZF + 1, x, G + step - 1, ZF + 1, 'moss_block').set(x, G + step, ZF + 1, ('red_tulip', 'oxeye_daisy', 'azure_bluet', 'pink_tulip')[x % 4]).set(x, G, ZF + 2, 'moss_block').set(x, G + 1, ZF + 2, ('white_tulip', 'cornflower', 'allium', 'orange_tulip')[x % 4])

    # 5. The last house is half there.
    front(54, 62, lambda x: L2 + (x - 54), PLASTER, 'dark_oak', L2, (L1,))
    roof(54, 70, L2 + 1, 'spruce_stairs', 1)
    for x in range(62, 71):
        k.unset(x, L2 + 1, ZB, x, L2 + 12, ZF)
    k.fill(62, L2 + 9, ZB, 62, L2 + 9, ZF, STEP)
    TIMBER = 'stripped_dark_oak_log[axis=y]'
    k.fill(55, G, ZF, 61, G + 1, ZF, 'stone_bricks').fill(54, G + 1, ZF + 1, 54, L2 - 1, ZF + 1, TIMBER)
    for x in (58, 61):
        k.fill(x, L1 + 1, ZF, x, L2 - 1, ZF, TIMBER)
    for x in range(55, 62):
        if (x - 54) % 3 == 0:
            k.fill(x, L2 + 1, ZF, x, L2 + x - 54, ZF, TIMBER)
        k.set(x, L2 + 1 + x - 54, ZF + 1, 'dark_oak_stairs[facing=east]')
    k.line((55, L1 + 1, ZF), (57, L1 + 4, ZF), 'stripped_dark_oak_log[axis=y]')
    k.window(56, G + 2, ZF, 'south', 2, 3, 'glass_pane', sill='dark_oak_slab[type=top]').window(61, G + 2, ZF, 'south', 2, 3, 'glass_pane', sill='dark_oak_slab[type=top]')
    k.window(57, L1 + 2, ZF, 'south', 2, 2, 'glass_pane', sill='dark_oak_slab[type=top]').window(60, L1 + 2, ZF, 'south', 2, 2, 'glass_pane', sill='dark_oak_slab[type=top]')
    k.window(60, L2 + 2, ZF, 'south', 2, 2, 'glass_pane')
    pots((57, L1 + 2, ZF + 1), (56, L1 + 2, ZF + 1), (60, L1 + 2, ZF + 1))
    doorstep(58)
    k.air(58, G + 1, ZF, 58, G + 2, ZF).door(58, G + 1, ZF, 'south', 'warped_door', opened=True).set(58, G + 3, ZF, 'glass_pane')
    for y in range(G, L2 + 9):
        k.set(62, y, ZF, STEP)
    for y in (G, L1, L2):
        k.fill(62, y, ZB, 62, y, ZF, STEP)
        k.fill(63, y, ZF, 69, y, ZF, 'end_rod[facing=east]').fill(63, y, ZB, 69, y, ZB, 'end_rod[facing=east]').fill(70, y, ZB + 1, 70, y, ZF - 1, 'end_rod[facing=south]')
    for z in (ZB, ZF):
        k.fill(70, G, z, 70, L2, z, 'end_rod[facing=up]')
        for i in range(8):
            k.set(63 + i, L2 + 8 - i, z, 'end_rod[facing=up]' if i % 2 else 'end_rod[facing=east]')
    for x in (65, 68):
        for y in (G + 2, L1 + 2):
            rods(k, (x - 1, y, ZF), (x + 1, y, ZF), (x + 1, y + 2, ZF), (x - 1, y + 2, ZF), (x - 1, y, ZF))

    # Ways up. One is in the narrow house and one at the florist's.
    for a, high in ((24, 3), (46, 2)):
        for y, n in ((G, 6), (L1, 5), (L2, 5))[:high]:
            k.flight(a + 1, y + 1, 21, 'north', n, 2, 'spruce_stairs')
            k.fill(a + 3, y + n + 1, 17, a + 3, y + n + 1, 20, 'spruce_fence')
    # He has been through the walls, politely.
    for x, y in ((24, L1), (24, L2), (32, L1), (32, L2), (32, L3), (46, L1), (46, L2), (54, L1)):
        k.air(x, y + 1, 15, x, y + 3, 16).set(x, y, 15, 'spruce_planks').set(x, y, 16, 'spruce_planks')

    # what was going on
    # Bread.
    k.fill(13, G + 1, 14, 15, G + 4, 16, {'bricks': 5, 'mud_bricks': 2}).set(15, G + 1, 15, 'smoker[facing=east,lit=true]').set(15, G + 2, 15, 'furnace[facing=east,lit=true]').set(15, G + 3, 15, 'brick_slab[type=top]')
    for y in range(G + 5, (sky(13, 15) or 48)):
        k.fill(13, y, 14, 14, y, 15, {'bricks': 5, 'mud_bricks': 2})
    for x, z in ((12, 14), (12, 15), (13, 13), (14, 13), (15, 14), (15, 15), (13, 16), (14, 16), (15, 16), (12, 16)):
        if sky(x, z):
            k.set(x, sky(x, z), z, 'gray_wool')
    k.fill(13, G + 1, 19, 19, G + 1, 19, OAK).set(13, G + 2, 19, LOAF).set(14, G + 2, 19, LOAF).set(16, G + 2, 19, 'light_weighted_pressure_plate').set(18, G + 2, 19, 'cake').set(19, G + 2, 19, 'flower_pot')
    for x in (14, 15, 16, 20, 21, 22):
        k.set(x, G + 1, 22, 'barrel[facing=up]').set(x, G + 2, 22, LOAF if x % 3 else 'hay_block[axis=x]')
    k.fill(18, G + 1, 15, 20, G + 1, 15, 'birch_slab[type=top]').set(18, G + 2, 15, 'white_carpet').set(20, G + 2, 15, 'decorated_pot').set(23, G + 1, 14, 'white_wool').set(23, G + 1, 15, 'white_wool').set(23, G + 2, 14, 'white_wool').set(22, G + 1, 14, 'white_wool')
    k.fill(23, G + 1, 18, 23, G + 1, 20, 'barrel[facing=west]').set(23, G + 2, 18, LOAF).set(23, G + 2, 19, 'hay_block[axis=z]').set(23, G + 2, 20, LOAF)
    k.set(22, G + 1, 17, 'spruce_stairs[facing=south]')
    for x in (17, 21):
        hung(k, x, G + 4, 17, LANTERN)
    # The baker's bed is still warm from this morning. Upstairs is the flour.
    k.bed(17, L1 + 1, 21, 'west', 'red').set(18, L1 + 1, 21, 'red_carpet').set(18, L1 + 1, 20, 'white_carpet').set(16, L1 + 1, 22, 'spruce_slab[type=top]').set(16, L1 + 2, 22, 'candle[candles=1,lit=true]').set(15, L1 + 1, 20, 'spruce_stairs[facing=south]')
    k.rug(18, 17, 21, 19, L1 + 1, 'brown', 'white').set(22, L1 + 1, 22, 'cauldron').set(23, L1 + 1, 22, 'spruce_slab[type=top]').set(23, L1 + 2, 22, 'flower_pot').fill(23, L1 + 1, 18, 23, L1 + 3, 19, 'spruce_planks').set(22, L1 + 1, 18, 'spruce_trapdoor[facing=west,half=bottom,open=true]').set(22, L1 + 2, 18, 'spruce_trapdoor[facing=west,half=bottom,open=true]')
    k.set(16, L1 + 1, 15, 'smoker[facing=east,lit=true]').set(16, L1 + 2, 15, 'cauldron').set(19, L1 + 1, 15, 'spruce_stairs[facing=west]')
    for x, y, z, n in ((14, L2 + 1, 18, 3), (15, L2 + 1, 20, 2), (22, L2 + 1, 21, 3), (22, L2 + 1, 19, 2), (16, L2 + 1, 22, 1), (20, L2 + 1, 22, 2)):
        k.fill(x, y, z, x + 1, y + n - 1, z, 'white_wool') if n > 1 else k.set(x, y, z, 'white_wool')
        k.set(x, y + n, z, 'white_carpet')
    k.set(20, L2 + 1, 15, 'barrel[facing=up]').set(20, L2 + 2, 15, 'candle[candles=2,lit=true]').set(16, L2 + 1, 14, 'composter')
    hung(k, 19, L1 + 4, 18, LANTERN)
    hung(k, 18, L2 + 5, 18, LANTERN)
    # The hall, breakfast for four, the children, and who looked at stars.
    k.set(31, G + 1, 21, 'spruce_fence').set(31, G + 2, 21, 'light_blue_wool').set(31, G + 1, 20, 'spruce_fence').set(31, G + 2, 20, 'red_wool').set(31, G + 1, 18, 'decorated_pot').set(30, G + 1, 15, 'barrel[facing=up]').set(30, G + 2, 15, 'flower_pot').rug(28, 16, 29, 21, G + 1, 'red', 'red')
    hung(k, 29, G + 4, 18, LANTERN)
    k.fill(29, L1 + 1, 18, 30, L1 + 1, 20, 'birch_slab[type=top]').set(29, L1 + 2, 19, LOAF).set(30, L1 + 2, 19, 'cake[bites=2]')
    for x, z in ((29, 18), (30, 18), (29, 20), (30, 20)):
        k.set(x, L1 + 2, z, 'white_candle[candles=1,lit=false]' if (x + z) % 2 else 'flower_pot')
    k.set(29, L1 + 1, 17, 'spruce_stairs[facing=north]').set(30, L1 + 1, 17, 'spruce_stairs[facing=north]').set(29, L1 + 1, 21, 'spruce_stairs[facing=south]').set(30, L1 + 1, 21, 'spruce_stairs[facing=south]')
    k.set(28, L1 + 1, 14, 'smoker[facing=south,lit=true]').set(29, L1 + 1, 14, 'birch_planks').set(29, L1 + 2, 14, 'flower_pot').set(27, L1 + 1, 14, 'water_cauldron[level=3]').set(28, L1 + 2, 14, 'cauldron').set(31, L1 + 1, 19, 'barrel[facing=west]').set(31, L1 + 2, 19, 'decorated_pot')
    hung(k, 29, L1 + 4, 19, LANTERN)
    k.bed(31, L2 + 1, 18, 'south', 'light_blue').bed(29, L2 + 1, 18, 'south', 'yellow').set(30, L2 + 1, 19, 'white_wool').set(30, L2 + 2, 19, 'candle[candles=1,lit=true]').set(30, L2 + 1, 21, 'red_wool').set(31, L2 + 1, 21, 'yellow_wool').set(31, L2 + 2, 21, 'blue_wool').set(29, L2 + 1, 14, 'barrel[facing=south]').set(29, L2 + 2, 14, 'decorated_pot').set(30, L2 + 1, 14, 'barrel[facing=south]')
    k.rug(29, 16, 30, 17, L2 + 1, 'pink', 'pink')
    hung(k, 28, L2 + 4, 17, LANTERN)
    k.set(28, L3 + 1, 21, 'spruce_fence').set(28, L3 + 2, 21, 'waxed_cut_copper').set(28, L3 + 2, 22, 'waxed_lightning_rod[facing=south]').set(29, L3 + 1, 20, 'dark_oak_stairs[facing=north]').set(31, L3 + 1, 18, 'bookshelf').set(31, L3 + 1, 19, 'bookshelf').set(31, L3 + 2, 18, 'bookshelf').set(31, L3 + 2, 19, 'candle[candles=3,lit=true]').set(30, L3 + 1, 22, 'cartography_table').set(31, L3 + 1, 21, 'barrel[facing=up]')
    hung(k, 28, L3 + 5, 17, LANTERN)
    # Watches on the left of the passage, tickets on the right.
    k.fill(33, G + 1, 20, 34, G + 1, 20, 'spruce_slab[type=top]').set(33, G + 2, 20, 'candle[candles=2,lit=true]').set(34, G + 2, 20, 'light_weighted_pressure_plate').set(33, G + 1, 21, 'spruce_stairs[facing=south]')
    for z in range(14, 18):
        k.set(33, G + 1, z, 'spruce_planks').set(33, G + 2, z, 'chiseled_bookshelf[facing=east]' if z % 2 else 'decorated_pot').set(33, G + 3, z, 'spruce_slab[type=top]')
    k.fill(36, G + 1, 14, 36, G + 4, 14, 'stripped_dark_oak_log[axis=y]').set(36, G + 3, 14, 'gold_block')
    hung(k, 34, G + 4, 18, LANTERN)
    hung(k, 44, G + 4, 18, LANTERN)
    k.fill(43, G + 1, 16, 45, G + 1, 16, OAK).fill(43, G + 3, 16, 45, G + 3, 16, 'iron_bars').fill(43, G + 4, 16, 45, G + 4, 16, OAK).set(44, G + 2, 16, 'white_carpet')
    k.fill(45, G + 1, 20, 45, G + 1, 22, 'spruce_stairs[facing=east]').set(42, G + 1, 22, 'decorated_pot').set(44, G + 1, 14, 'spruce_stairs[facing=north]')
    # Somebody on the first floor had not gone to bed yet.
    k.shelves(33, L1 + 1, 18, 'east', 4, 4).shelves(45, L1 + 1, 21, 'west', 4, 4)
    k.desk(37, L1 + 1, 21, 'north', 3, 'dark_oak', ('candle[candles=3,lit=true]', 'white_carpet', 'flower_pot')).rug(36, 17, 42, 19, L1 + 1, 'blue', 'white')
    for x, z in ((35, 20), (38, 18), (41, 20), (40, 17), (36, 22), (42, 22), (43, 18), (39, 15)):
        k.soft(x, L1 + 1, z, 'white_carpet')
    k.set(41, L1 + 1, 22, 'dark_oak_stairs[facing=east]').set(38, L1 + 1, 14, 'barrel[facing=south]').set(40, L1 + 1, 14, 'barrel[facing=south]')
    for x in (35, 43):
        hung(k, x, L1 + 4, 18, LANTERN)
    # The one who wound the clock. The stair to it goes round the walls.
    PATH = [(42, z) for z in range(17, 24)] + [(x, 23) for x in range(41, 35, -1)] + [(36, z) for z in range(22, 16, -1)] + [(x, 17) for x in range(37, 42)]
    k.fill(37, L3 + 1, 18, 41, L3 + 1, 22, 'spruce_planks').fill(37, 45, 18, 41, 45, 22, 'spruce_planks')
    for n in range(42):
        x, z = PATH[n % 24]
        y = L2 + 1 + n // 2
        k.air(x, y + 1, z, x, y + 3, z).set(x, y, z, 'spruce_slab[type=%s]' % ('top' if n % 2 else 'bottom'))
    for y0, y1 in ((L2 + 1, L3), (L3 + 2, 44)):
        for x, z in ((37, 18), (41, 18), (37, 22), (41, 22)):
            k.fill(x, y0, z, x, y1, z, 'stripped_dark_oak_log[axis=y]')
    k.fill(37, 51, 19, 37, 51, 22, 'stone_brick_wall').fill(38, 51, 22, 39, 51, 22, 'stone_brick_wall').set(39, 51, 23, 'stone_brick_wall')
    k.fill(39, L2 + 3, 20, 39, L3, 20, 'waxed_copper_chain[axis=y]').set(39, L2 + 2, 20, 'gold_block')
    k.wheel(39, 40, 20, 2, 'z', 'waxed_cut_copper', 'stripped_dark_oak_log[axis=y]', hub='gold_block', teeth=8, tooth='waxed_cut_copper')
    k.fill(39, 36, 20, 39, 37, 20, 'stripped_dark_oak_log[axis=y]').set(38, 36, 21, 'barrel[facing=up]').set(38, 37, 21, 'lantern')
    k.set(39, 46, 19, 'spruce_stairs[facing=west]').set(40, 46, 21, 'spruce_slab[type=top]').set(40, 47, 21, 'candle[candles=3,lit=true]')
    k.bed(34, L2 + 1, 21, 'north', 'green').set(33, L2 + 1, 20, 'spruce_slab[type=top]').set(33, L2 + 2, 20, 'candle[candles=1,lit=true]').set(33, L2 + 1, 22, 'barrel[facing=up]').set(44, L2 + 1, 21, 'smoker[facing=north,lit=true]').set(45, L2 + 1, 21, 'birch_planks').set(45, L2 + 2, 21, 'cauldron').set(45, L2 + 1, 19, 'spruce_stairs[facing=east]').set(38, L2 + 1, 14, 'barrel[facing=south]').set(39, L2 + 1, 14, 'barrel[facing=south]').set(38, L2 + 2, 14, 'decorated_pot')
    hung(k, 34, L2 + 4, 18, LANTERN)
    hung(k, 45, L2 + 4, 17, LANTERN)
    # A terrace on either side of it.
    k.set(33, L3 + 1, 21, 'spruce_stairs[facing=south]').set(34, L3 + 1, 21, 'barrel[facing=up]').set(34, L3 + 2, 21, 'potted_red_tulip').set(33, L3 + 1, 19, 'composter').fill(45, L3 + 1, 14, 45, L3 + 1, 22, 'moss_block').set(45, L3 + 2, 15, 'azalea').set(45, L3 + 2, 18, 'flowering_azalea').set(45, L3 + 2, 21, 'azalea')
    # Flowers, a bath that is running and a clock that is about to ring.
    for z, what in ((14, 'red_tulip'), (15, 'cornflower'), (16, 'white_tulip')):
        k.set(53, G + 1, z, 'moss_block').set(53, G + 2, z, what).set(52, G + 1, z, 'water_cauldron[level=3]' if z == 15 else 'moss_block')
        if z != 15:
            k.set(52, G + 2, z, 'allium' if z == 14 else 'oxeye_daisy')
    k.fill(51, G + 1, 19, 53, G + 1, 19, 'spruce_slab[type=top]').set(52, G + 2, 19, 'potted_azalea_bush').set(53, G + 2, 19, 'candle[candles=2,lit=true]').set(49, G + 1, 14, 'barrel[facing=up]').set(49, G + 2, 14, 'potted_cornflower')
    hung(k, 51, G + 4, 17, LANTERN)
    k.fill(51, L1 + 1, 18, 53, L1 + 1, 22, 'smooth_quartz').fill(52, L1 + 1, 19, 52, L1 + 1, 21, 'water').set(51, L1 + 2, 22, 'white_candle[candles=2,lit=true]').set(53, L1 + 2, 18, 'white_candle[candles=3,lit=true]').set(53, L1 + 2, 22, 'flower_pot')
    k.fill(50, L1 + 1, 17, 51, L1 + 1, 17, 'light_blue_carpet').set(50, L1 + 1, 18, 'light_blue_carpet').set(51, L1 + 1, 14, 'white_wool').set(51, L1 + 2, 14, 'light_blue_carpet').set(50, L1 + 1, 14, 'water_cauldron[level=3]').set(49, L1 + 1, 14, 'birch_planks').set(49, L1 + 2, 14, 'flower_pot')
    hung(k, 51, L1 + 4, 17, LANTERN)
    k.bed(52, L2 + 1, 19, 'south', 'white').bed(53, L2 + 1, 19, 'south', 'white').set(51, L2 + 1, 20, 'spruce_slab[type=top]').set(51, L2 + 2, 20, 'light_weighted_pressure_plate').rug(51, 17, 52, 18, L2 + 1, 'pink', 'white').fill(52, L2 + 1, 14, 53, L2 + 3, 14, 'cherry_planks').set(50, L2 + 1, 22, 'spruce_stairs[facing=west]').set(51, L2 + 1, 22, 'flower_pot')
    hung(k, 51, L2 + 4, 17, LANTERN)
    # Letters, and the milkman's bed. He is out.
    k.fill(55, G + 1, 19, 57, G + 1, 19, OAK).set(55, G + 2, 19, 'white_carpet').set(56, G + 2, 19, 'light_weighted_pressure_plate')
    for z in range(14, 19):
        for y in range(G + 1, G + 4):
            k.set(55, y, z, 'chiseled_bookshelf[facing=east,slot_%d_occupied=true]' % ((z + y) % 6) if (z * 2 + y) % 5 else 'barrel[facing=east]')
    for x, y, z in ((58, G + 1, 15), (59, G + 1, 14), (59, G + 1, 15), (59, G + 2, 14), (60, G + 1, 15), (60, G + 1, 17), (61, G + 1, 20)):
        k.set(x, y, z, 'spruce_planks' if (x + z) % 2 else 'barrel[facing=up]')
    k.set(59, G + 3, 14, 'white_carpet').set(60, G + 2, 17, 'white_carpet').set(57, G + 1, 16, 'spruce_stairs[facing=north]')
    hung(k, 58, G + 4, 18, LANTERN)
    k.bed(56, L1 + 1, 21, 'west', 'white').set(55, L1 + 1, 20, 'spruce_slab[type=top]').set(55, L1 + 2, 20, 'flower_pot').set(60, L1 + 1, 22, 'spruce_stairs[facing=south]').fill(59, L1 + 1, 18, 60, L1 + 1, 18, 'birch_slab[type=top]').set(59, L1 + 2, 18, 'white_candle[candles=3,lit=false]').set(60, L1 + 2, 18, LOAF).set(61, L1 + 1, 14, 'white_wool').set(60, L1 + 1, 14, 'white_wool').set(61, L1 + 2, 14, 'white_carpet').rug(57, 18, 58, 20, L1 + 1, 'light_gray', 'light_gray')
    hung(k, 58, L1 + 4, 17, LANTERN)
    # What was to go out tomorrow is in the loft.
    k.fill(61, L1 + 1, 14, 61, L2 + 1, 14, 'stripped_spruce_log[axis=y]').air(60, L1 + 1, 14, 60, L2 + 3, 14).ladder(60, 14, L1 + 1, L2, 'west')
    for x, z, n in ((57, 15, 1), (57, 17, 2), (57, 18, 1), (57, 20, 2), (58, 20, 3), (59, 21, 2), (60, 21, 3), (61, 21, 1), (60, 17, 1), (61, 17, 2), (61, 18, 1)):
        for j in range(n):
            k.set(x, L2 + 1 + j, z, ('barrel[facing=up]', 'spruce_planks', 'white_wool', 'birch_planks', 'barrel[facing=east]')[(x * 3 + z + j * 2) % 5])
    k.set(58, L2 + 1, 15, 'candle[candles=3,lit=true]')
    for x in (15, 21, 28, 34, 44, 51, 57):
        for y in (G + 4, L1 + 3, L2 + 3):
            k.soft(x, y, 21, 'light[level=13]')
    k.soft(39, 43, 22, 'light[level=12]').soft(39, L3, 22, 'light[level=12]')

    # the street
    # The front half of the tram. The rest of it is a drawing.
    TA, TB = 14, 24
    k.fill(TA, F + 1, 28, TB - 1, F + 1, 31, 'dark_oak_slab[type=top]')
    for x in (16, 17, 20, 21):
        for z in (28, 31):
            k.set(x, F + 1, z, 'polished_blackstone')
    k.fill(TA, F + 2, 28, TB, F + 2, 31, RED).fill(TA, F + 2, 29, TB - 1, F + 2, 30, 'spruce_planks').fill(TA, F + 3, 28, TB, F + 3, 31, RED).fill(TA, F + 4, 28, TB, F + 5, 31, 'glass_pane').fill(TA, F + 6, 28, TB, F + 6, 31, 'smooth_quartz').fill(TA, F + 7, 28, TB - 1, F + 7, 31, 'polished_andesite_slab[type=bottom]')
    k.air(TA, F + 3, 29, TB - 1, F + 6, 30)
    for z in (28, 31):
        for x in (TA + 1, 18, 21, TB):
            k.fill(x, F + 4, z, x, F + 5, z, 'smooth_quartz')
        k.fill(TB, F + 1, z, TB, F + 1, z, 'air')
    k.fill(TB + 1, F + 2, 29, TB + 1, F + 3, 30, RED).fill(TB + 1, F + 4, 29, TB + 1, F + 5, 30, 'glass_pane').fill(TB + 1, F + 6, 29, TB + 1, F + 6, 30, 'smooth_quartz').fill(TB, F + 3, 29, TB, F + 6, 30, 'air').fill(TB, F + 2, 29, TB, F + 2, 30, 'spruce_planks')
    k.set(TB + 1, F + 2, 28, 'air').set(TB, F + 3, 28, WAX).set(TB, F + 3, 31, WAX).fill(TB, F + 7, 29, TB + 1, F + 7, 30, 'polished_andesite_slab[type=bottom]')
    k.air(19, F + 3, 31, 20, F + 5, 31).set(19, F + 6, 31, 'smooth_quartz').fill(19, F + 1, 32, 20, F + 1, 32, 'spruce_stairs[facing=north]').fill(19, F + 2, 31, 20, F + 2, 31, 'spruce_planks')
    for x in (15, 16, 17):
        k.set(x, F + 3, 29, 'birch_stairs[facing=north]')
    k.set(21, F + 3, 29, 'birch_stairs[facing=north]').set(TB, F + 3, 29, 'lectern[facing=west]').set(17, F + 4, 30, 'air')
    k.fill(18, F + 8, 29, 18, F + 10, 29, 'waxed_lightning_rod[facing=up]')
    k.fill(TA - 1, F + 2, 28, TA - 1, F + 2, 31, STEP)
    for z in (28, 31):
        for y in (F + 2, F + 7):
            k.fill(5, y, z, TA - 1 - (y == F + 2), y, z, 'end_rod[facing=east]')
        k.fill(4, F + 2, z, 4, F + 7, z, 'end_rod[facing=up]')
    k.fill(4, F + 7, 29, 4, F + 7, 30, 'end_rod[facing=south]')
    # Its wire, and what holds that.
    k.fill(5, F + 11, 29, 78, F + 11, 29, 'iron_chain[axis=x]')
    for x in (11, 27, 48, 59, 73):
        z0 = ZF + 2 if 12 <= x <= 62 else 26
        if x in (11, 73):
            k.fill(x, F + 1, 26, x, F + 12, 26, 'polished_blackstone_wall').set(x, F + 1, 26, 'polished_blackstone')
        ground(x, 34, 'stone_bricks')
        k.fill(x, F + 12, z0, x, F + 12, 33, 'iron_chain[axis=z]').fill(x, F + 1, 34, x, F + 12, 34, 'polished_blackstone_wall').set(x, F + 1, 34, 'polished_blackstone').set(x, F + 13, 34, 'gold_block')
        for o in (-1, 1):
            k.set(x + o, F + 8, 34, 'polished_blackstone_wall').set(x + o, F + 7, 34, LANTERN)
    # A square with a tree in flower, a seat round it and a game somebody left.
    CX, CZ = 44, 40
    k.disc(CX, F, CZ, 3.4, 'moss_block')
    limb(k, [(CX, F, CZ), (CX + 0.6, F + 4, CZ - 0.3), (CX - 0.4, F + 7, CZ + 0.4)], 1.15, 0.8, 'cherry_wood[axis=y]')
    for a, n, up_ in ((10, 5.0, 3.2), (95, 4.6, 2.6), (170, 5.4, 3.6), (250, 4.4, 2.8), (310, 4.8, 4.2)):
        ex, ez = CX + n * math.cos(math.radians(a)), CZ + n * math.sin(math.radians(a))
        limb(k, [(CX, F + 6, CZ), ((CX + ex) / 2, F + 7.6, (CZ + ez) / 2), (ex, F + 7 + up_, ez)], 0.8, 0.5, 'cherry_wood[axis=y]', soft=True)
        for px in range(round(ex) - 4, round(ex) + 5):
            for py in range(round(F + 6 + up_), round(F + 11 + up_)):
                for pz in range(round(ez) - 4, round(ez) + 5):
                    if math.hypot((px - ex) / 3.5, (py - F - 8 - up_) / 2.1, (pz - ez) / 3.5) + 0.4 * noise(px + py * 1.3, pz - py, 2.0, 3) < 1.08:
                        k.soft(px, py, pz, 'cherry_leaves[persistent=true]')
    for x in range(CX - 4, CX + 5):
        for z in range(CZ - 4, CZ + 5):
            d = math.hypot(x - CX, z - CZ)
            if 3.4 < d <= 4.4:
                way = ('east' if x > CX else 'west') if abs(x - CX) >= abs(z - CZ) else ('south' if z > CZ else 'north')
                k.set(x, F + 1, z, 'dark_oak_stairs[facing=%s]' % BACK[way])
            elif 1.6 < d <= 3.4 and (x * 7 + z * 3) % 5 < 3:
                k.soft(x, F + 1, z, 'pink_petals[facing=%s,flower_amount=4]' % ('north', 'east', 'south', 'west')[(x + z) % 4])
    for x, z in ((35, 49), (38, 50), (43, 49), (47, 51), (50, 49), (28, 42), (27, 40), (54, 50), (41, 52)):
        if k.get(x, F, z) == LAWN:
            k.soft(x, F + 1, z, 'pink_petals[facing=%s,flower_amount=3]' % ('north', 'west')[x % 2])
    for x, z, what in ((31, 37, 'white'), (32, 37, 'yellow'), (33, 36, 'white'), (33, 38, 'white'), (34, 37, 'light_blue'), (35, 36, 'white'), (35, 38, 'white'), (36, 37, 'pink')):
        k.set(x, F, z, what + '_concrete')
    k.set(33, F + 7, 37, RED)
    for x in range(29, 58):
        k.set(x, F + 1, 47, 'stone_brick_wall') if x > 32 else None
    k.fill(57, F + 1, 37, 57, F + 1, 47, 'stone_brick_wall')
    for x, z in ((33, 47), (45, 47), (57, 47), (57, 37)):
        k.fill(x, F + 1, z, x, F + 2, z, 'stone_bricks').set(x, F + 3, z, 'lantern')
    k.set(38, F + 1, 45, 'dark_oak_stairs[facing=north]').set(39, F + 1, 45, 'dark_oak_stairs[facing=north]')
    k.set(56, F + 1, 34, 'red_concrete').set(56, F + 2, 34, 'red_concrete').set(56, F + 3, 34, 'red_nether_brick_slab[type=bottom]')
    # Newspapers.
    k.disc(66, F, 40, 4.2, 'smooth_stone')
    for x in range(62, 71):
        for z in range(36, 45):
            if math.hypot(x - 66, z - 40) <= 4.2:
                ground(x, z, 'smooth_stone')
    for x in (64, 68):
        for z in (38, 42):
            k.fill(x, F + 1, z, x, F + 4, z, 'stripped_dark_oak_log[axis=y]')
    k.fill(65, F + 1, 38, 67, F + 1, 38, 'warped_planks').fill(64, F + 1, 39, 64, F + 1, 41, 'warped_planks').fill(68, F + 1, 39, 68, F + 1, 41, 'warped_planks')
    for i, (x, z) in enumerate(((65, 38), (66, 38), (67, 38), (64, 39), (64, 40), (64, 41), (68, 39), (68, 40), (68, 41))):
        k.set(x, F + 2, z, 'white_carpet' if i % 3 else 'white_wool')
    k.fill(64, F + 5, 38, 68, F + 5, 42, 'warped_planks').fill(65, F + 5, 39, 67, F + 5, 41, 'air')
    for i in range(4):
        for x in range(63 + i, 70 - i):
            for z in range(37 + i, 44 - i):
                if x in (63 + i, 69 - i) or z in (37 + i, 43 - i):
                    way = 'south' if z == 37 + i else 'north' if z == 43 - i else 'east' if x == 63 + i else 'west'
                    k.set(x, F + 6 + i, z, 'waxed_oxidized_cut_copper_stairs[facing=%s]' % way if i < 3 else 'waxed_oxidized_cut_copper')
    k.set(66, F + 10, 40, 'gold_block')
    k.set(65, F + 1, 41, 'spruce_stairs[facing=west]').set(67, F + 1, 39, 'barrel[facing=up]')
    hung(k, 66, F + 5, 40, LANTERN)
    # Washing. The other pole is in use.
    k.fill(13, F + 1, 38, 13, F + 5, 38, 'spruce_fence').fill(27, F + 1, 38, 27, F + 5, 38, 'spruce_fence').fill(14, F + 5, 38, 26, F + 5, 38, 'iron_chain[axis=x]')
    for x, w, colour, low in ((15, 2, 'white', 2), (18, 1, 'light_blue', 3), (20, 2, 'white', 2), (23, 1, 'red', 4), (24, 1, 'red', 4), (25, 1, 'yellow', 3)):
        k.fill(x, F + low, 38, x + w - 1, F + 4, 38, colour + '_wool')
    k.set(17, F + 1, 40, 'barrel[facing=up]').set(18, F + 1, 40, 'white_wool')
    PX, PZ = 17, 43
    top = sky(9, 48)
    ground(PX, PZ, LAWN)
    k.fill(PX, F + 1, PZ, PX, F + 4, PZ, 'bookshelf')
    k.line((PX, F + 5, PZ), (9, top - 1, 48), 'stripped_spruce_wood[axis=y]').set(8, top - 1, 48, 'stripped_spruce_wood[axis=y]').set(9, top - 1, 49, 'stripped_spruce_wood[axis=y]').set(10, top - 1, 47, 'stripped_spruce_wood[axis=y]')
    # Both ends of the street.
    for x in range(6, 10):
        for z in (24, 25, 26):
            ground(x, z, LAWN)
    k.set(6, F + 1, 25, 'dark_oak_stairs[facing=east]').set(6, F + 1, 24, 'barrel[facing=up]').set(6, F + 2, 24, 'lantern')
    for x in range(76, 82):
        for z in (33, 34):
            ground(x, z, 'smooth_stone')
    k.ladder(80, 33, F + 1, F + 9, 'west', back='stripped_spruce_wood[axis=y]').set(79, F + 1, 34, 'water_cauldron[level=3]').set(78, F + 1, 34, 'white_wool')

    # under the street
    CB = F - 9
    k.fill(39, CB - 1, 24, 51, F - 2, 34, {'stone_bricks': 4, 'cobblestone': 2, 'mossy_stone_bricks': 1}).air(40, CB + 1, 25, 50, F - 4, 33)
    for x in range(40, 51):
        for z in range(25, 34):
            k.set(x, CB, z, 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
        k.set(x, F - 4, 25, 'stone_brick_stairs[facing=north,half=top]').set(x, F - 4, 33, 'stone_brick_stairs[facing=south,half=top]')
    k.air(48, CB + 1, 30, 48, F, 30).ladder(48, 30, CB + 1, F, 'north', back='stone_bricks').set(48, F + 1, 31, 'air')
    k.set(47, F, 30, 'polished_deepslate').set(49, F, 30, 'polished_deepslate').set(48, F, 29, 'polished_deepslate')
    # The evening of it.
    k.fill(40, CB + 1, 27, 41, CB + 5, 31, OAK).air(41, CB + 2, 28, 41, CB + 4, 30)
    for z in range(28, 31):
        k.set(40, CB + 1, z, OAK).set(40, CB + 2, z, 'shroomlight' if z == 29 else 'orange_wool').set(40, CB + 3, z, 'orange_wool' if z == 29 else 'pink_wool').set(40, CB + 4, z, 'purple_wool')
    for y in range(CB + 2, CB + 5):
        k.set(42, y, 27, 'dark_oak_planks').set(42, y, 31, 'dark_oak_planks')
    k.set(42, CB + 1, 27, OAK).set(42, CB + 1, 31, OAK).set(44, CB + 1, 29, 'dark_oak_stairs[facing=east]')
    for x, z, n in ((46, 25, 2), (47, 25, 1), (49, 25, 3), (50, 25, 2), (50, 33, 2), (49, 33, 1), (45, 33, 2), (43, 33, 1)):
        k.fill(x, CB + 1, z, x, CB + n, z, 'barrel[facing=%s]' % ('south' if z == 25 else 'north'))
    k.set(47, CB + 2, 25, 'candle[candles=2,lit=true]').set(49, CB + 2, 33, 'lantern').set(43, CB + 2, 33, 'decorated_pot')

    # behind the sky
    def back(x, z):
        return (sky(x, z) or 48) + 2
    # What it was ordered as stands up on a board, the way it was delivered.
    TX, foot = 61, min(back(61, z) for z in range(9, 32))
    k.fill(TX, foot, 9, TX, foot + 14, 31, {'spruce_planks': 4, 'oak_planks': 1})
    for z in (9, 31):
        k.fill(TX, foot, z, TX, foot + 14, z, 'stripped_spruce_wood[axis=y]')
    for y in (foot + 14, foot + 7, foot):
        k.fill(TX, y, 9, TX, y, 31, 'stripped_spruce_wood[axis=z]')
    letters(k, TX, foot + 8, 15, 'TUE', 'white_concrete', 'west')
    letters(k, TX, foot + 1, 10, '1 OF 7', 'white_concrete', 'west')
    for z in (11, 20, 29):
        k.fill(TX + 1, foot, z, TX + 1, foot + 13, z, 'stripped_spruce_wood[axis=y]')
        k.line((TX + 1, foot + 10, z), (TX + 8, back(TX + 8, z), z), 'stripped_spruce_wood[axis=x]')
    for x, z in ((46, 17), (46, 23), (54, 12), (55, 27), (66, 34), (74, 27), (59, 20)):
        if sky(x, z):
            k.set(x, back(x, z), z, 'spruce_fence').set(x, back(x, z) + 1, z, 'lantern')
    # Somebody kept the clouds in order from here.
    x, z = 54, 40
    k.set(x, back(x, z), z, 'white_wool').set(x + 1, back(x + 1, z), z, 'white_wool').set(x, back(x, z) + 1, z, 'white_wool').set(x + 2, back(x + 2, z + 1), z + 1, 'water_cauldron[level=3]').set(x + 3, back(x + 3, z - 1), z - 1, 'barrel[facing=up]')
    x, z = 72, 33
    k.set(x, back(x, z), z, 'dark_oak_stairs[facing=west]').set(x, back(x, z + 1), z + 1, 'spruce_slab[type=top]').set(x, back(x, z + 1) + 1, z + 1, 'candle[candles=3,lit=true]')

    # The stair of light comes up at the square.
    light_stair(k, 12, 1, 54, 'east', 17, 2)
    k.fill(29, F, 48, 32, F, 55, STEP).air(29, F + 1, 47, 32, F + 4, 55)

    # daylight. Nothing in this world has any but here: it lies on the street, on the faces of the houses and on the sky itself
    DAY = 'light[level=15]'
    for x in range(3, 85):
        for z in range(3, 58):
            y = sky(x, z)
            if y is not None and (2 * x + 3 * z) % 13 == 0:
                y -= 1
                while not k.empty(x, y, z) and y > 38:
                    y -= 1
                k.soft(x, y, z, DAY)
            if (x + 2 * z) % 5 == 0 and x < 81 and (z > 24 or z < ZB and 10 < x < 72) and any(not k.empty(x, F - i, z) for i in range(3)):
                k.soft(x, F + 3, z, DAY)
    for x in range(10, 72):
        for y in range(F + 5, 47):
            if (x + 2 * y) % 5 == 0:
                k.soft(x, y, 25, DAY)
            if (2 * x + 3 * y) % 13 == 0:
                k.soft(x, y, 28, DAY)
                if y > 36:
                    k.soft(x, y, 11, DAY)
    for x in (10, 33, 45):
        for z in range(13, 26):
            for y in range(F + 5, 47):
                if (z + 2 * y) % 5 == 0 and (x == 10 or y > L3 + 4):
                    k.soft(x, y, z, DAY)

    # what he wrote down
    k.stand(23, F + 3, 30, 270, 'gleamhold')
    k.note(31, F + 1, 46, 'The Bright Part', 'I saw it from eleven floors away. I took it for a very good lamp.', 'It is a street. It is ten past six in the morning here and it is a Tuesday. All the papers say so.',
           'I took my hat off. I had not needed one for anything in a long time.', facing='south')
    k.note(20, G + 1, 18, 'The Bread', 'The bread is warm. I took one roll and left a coin.', 'When I looked again the roll was back on the shelf. The coin was back in my pocket. I said good morning to the shelf.', facing='south')
    k.note(37, F + 1, 39, 'The Ball', 'Somebody threw a ball. It has been coming down since ten past six.', 'I stood under it with my hands out for a good while. I can wait. I would not like it to come down to nobody.', facing='west')
    k.note(18, F + 3, 30, 'The Tram', 'The front half of the tram is on time.', 'I sat in it for a while. I have never been taken nowhere so quietly.', facing='north')
    k.note(30, L1 + 1, 22, 'Breakfast', 'Four places. I washed a fifth cup and sat down with them. Nobody minded.', facing='north')
    k.note(6, F + 1, 27, 'Monday', 'The rails come from Monday. I looked over the edge. There is no Monday.', facing='west')
    k.note(78, F + 1, 27, 'The Sun', 'It is about as large as a barn. It is warm on this side.', 'It gathers dust like anything else. I said I would clean it on Wednesday.', facing='west')
    k.note(64, F + 1, 43, 'The Papers', 'Every paper is from today. I know all of it by now. It is going to be sunny.', facing='south')
    k.note(19, F + 1, 44, 'The Washing Pole', 'The sky had come down at this corner. I propped it up with the washing pole.', 'It was four books short. I picked four that I had read.', facing='south')
    k.note(46, back(46, 21), 21, 'The Back Of It', 'I went up to see what a sky looks like from behind. It is boards.', 'Somebody wrote on them. TUE. 1 OF 7. So they had an order for the whole week.', 'I have looked for the other six. I hope Sunday turned up somewhere.', facing='west')
    k.note(58, L2 + 1, 17, 'Wednesday', 'These were to go out on Wednesday. I have not opened them. I am not that sort of person.', 'I do lift one now and then. The small ones are always the heaviest.', facing='north')
    k.note(45, CB + 1, 31, 'The Evening Of It', 'I found the evening down here in a wardrobe. It must have been put away early.', 'I look at it on Sundays. I decide when it is Sunday.', facing='west')
    k.loot(22, G + 1, 15, 'west', 'almost_tuesday', 'barrel').loot(73, back(73, 31), 31, 'west', 'almost_tuesday').loot(45, CB + 1, 25, 'south', 'almost_tuesday').loot(59, L2 + 1, 18, 'west', 'almost_tuesday', 'barrel')
    let_hang(k)


def draw(c):
    half_kitchen(c)
    lamp_store(c)
    window_seat(c)
    wide_floor(c)
    one_tree(c)
    tuesday(c)
