"""The three places of the world nobody counted (103.5), where things were built for the look of them and nothing means harm.

The Orangery is half an orange stood up on its edge, with the cut side for a window and the peel for a way down. The Moon Bridge goes through the moon, which is asleep.
The Listening Garden is laid out like the inside of an ear, with bellflowers as tall as a church leaning in over one chair.
"""

import math

from joinery import cart
from places_forms import winding
from places_hangingsea import bezier, dinghy, reclad
from places_kilnworld import Potter, finish
from places_local import helix

STONE = 'cc:lilac_stone'
DEW = 'cc:dew_glass'
RIND = {'orange_wool': 6, 'orange_concrete': 4, 'resin_block': 1}
PITH = 'smooth_quartz'
TURF = {'grass_block': 6, 'moss_block': 2}
LEAF = {'azalea_leaves[persistent=true]': 5, 'flowering_azalea_leaves[persistent=true]': 1, 'oak_leaves[persistent=true]': 2}
BARK = {'oak_wood[axis=y]': 3, 'stripped_spruce_wood[axis=y]': 1}
WILD = {'short_grass': 5, 'pink_petals[flower_amount=4,facing=north]': 3, 'pink_petals[flower_amount=2,facing=east]': 2, 'pink_tulip': 1, 'allium': 1, 'lily_of_the_valley': 1, 'wildflowers[flower_amount=3,facing=south]': 1}


def lawn(k, sx, sz, reach=3.4, turf=TURF, keep=None):
    """Turf with a ragged edge round whatever stands on the ground so far."""
    near = {(x, z): 0 for x, y, z in k.b.grid if y == 0 and k.b.grid[x, y, z] != 'air'}
    todo = list(near)
    while todo:
        fresh = []
        for x, z in todo:
            for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if q not in near and near[x, z] < reach + 5:
                    near[q] = near[x, z] + 1
                    fresh.append(q)
        todo = fresh
    for (x, z), d in near.items():
        if d and 0 <= x < sx and 0 <= z < sz and d < reach + 1.5 * math.sin(x * 0.41 + z * 0.23) + 1.2 * math.sin(z * 0.63 - x * 0.37) and not (keep and keep(x, z)):
            k.set(x, 0, z, turf)
    return k


def turned(a, mid, half):
    """How far an angle is from another one, as a share of half."""
    return ((a - mid + 180) % 360 - 180) / half


def orangery(c):
    k = Potter(c.build('between_orangery', (62, 46, 58), 'somebody in the uncounted world grew oranges under glass because the light was good. It is half an orange stood on its edge: the cut side is the window, '
                       'a tree with a stair round it grows up through the middle and the peel, which came off in one piece, is the way down'), (2.2, 1.7))
    X, Y, F, R, T = 30, 13, 25, 20, 25 - 7.5

    def slip(a):
        """The peel: how high it is at one angle round the orange and how far out, or None where there is none of it."""
        if not 190 <= a <= 396:
            return None
        h = 33 - 32 * (a - 190) / 200
        rs = math.sqrt(max(0, R * R - (h - Y) ** 2))
        return max(1, h), max(9, rs + 2.6) if h > Y else 22.6 + (Y - h) * 0.34

    # the half orange: rind outside, white inside, with the strip missing that has been peeled off.
    for x in range(X - R - 1, X + R + 2):
        for y in range(0, Y + R + 1):
            for z in range(F - R - 1, F):
                d = math.sqrt((x - X) ** 2 + (y - Y) ** 2 + (z - F) ** 2)
                if not R - 2.3 < d <= R + 0.4:
                    continue
                s = slip(math.degrees(math.atan2(z - F, x - X)) % 360)
                bare = s and s[0] - 0.5 < y < s[0] + 5
                if d <= R - 0.8:
                    k.set(x, y, z, PITH)
                elif not bare:
                    k.set(x, y, z, RIND)
    # The cut: a rim of rind, the white and ten segments of glass set back between their skins.
    for x in range(X - R - 1, X + R + 2):
        for y in range(0, Y + R + 1):
            r, a = math.hypot(x - X, y - Y), math.degrees(math.atan2(y - Y, x - X)) % 360
            if r > R + 0.4:
                continue
            if r > R - 1.5:
                k.fill(x, y, F - 1, x, y, F + 1, RIND)
                continue
            t = abs(turned(a, 18 + 36 * round((a - 18) / 36), 18))
            skin = (1 - t) * math.radians(18) * r < 0.62
            if r < 2.4 or r > R - 2.7 - 2 * t ** 4 or skin:
                k.fill(x, y, F - 2, x, y, F, PITH)
                if r < 1.5:
                    k.set(x, y, F + 1, 'gold_block')
            else:
                drop = (round(r * 0.5 + 2.2 * math.sin(a * 0.9)) + round(a / 4)) % 8 == 0
                k.set(x, y, F - 1, 'yellow_stained_glass' if drop else 'orange_stained_glass')
    # A few pores in the rind let light in at the back.
    for a, y in ((205, 9), (238, 10), (302, 25), (335, 23), (318, 15), (222, 15), (345, 15)):
        px, py, pz = math.cos(math.radians(a)), (y - Y) / R, math.sin(math.radians(a))
        flat = math.sqrt(1 - py * py)
        for x in range(X - R, X + R + 1):
            for yy in range(y - 3, y + 4):
                for z in range(F - R, F):
                    v = (x - X, yy - Y, z - F)
                    d = math.sqrt(sum(i * i for i in v))
                    if R - 2.3 < d <= R + 0.4:
                        off = math.sqrt(max(0, d * d - (v[0] * px * flat + v[1] * py + v[2] * pz * flat) ** 2))
                        if off < 1.6:
                            k.set(x, yy, z, DEW if d <= R - 0.8 else 'air')
                        elif off < 2.6 and d > R - 0.8:
                            k.set(x, yy, z, 'orange_terracotta')
    # Where the stalk was, a star of green on the back.
    for x in range(X - 6, X + 7):
        for y in range(Y - 7, Y + 6):
            r, a = math.hypot(x - X, y - Y), math.atan2(y - Y, x - X)
            if r < 3 + 2.6 * abs(math.cos(a * 2.5 + 0.8)):
                z = next(z for z in range(F - R - 2, F) if not k.empty(x, y, z))
                k.set(x, y, z - 1, 'waxed_oxidized_cut_copper' if r > 1.6 else 'stripped_jungle_wood[axis=y]')
                if r < 1.6:
                    k.set(x, y, z - 2, 'stripped_jungle_wood[axis=y]')

    # the way in: the outer end of the segment at the bottom has been eaten.
    k.fill(X - 2, 0, F - 2, X + 2, 5, F + 1, PITH).air(X - 1, 1, F - 2, X + 1, 4, F + 1).air(X - 2, 1, F, X + 2, 4, F + 1)
    # three floors round the tree, well back from the window so that the light goes all the way down.
    def inside(x, y, z, off=0.0):
        return z < F - 1 and math.sqrt((x - X) ** 2 + (y - Y) ** 2 + (z - F) ** 2) <= R - 2.3 - off
    for x in range(X - R, X + R + 1):
        for z in range(F - R, F - 1):
            d = math.hypot(x - X, z - T)
            if inside(x, 1, z, -1):
                k.set(x, 0, z, STONE if (x + z) % 2 else PITH if d > 5 else 'cherry_planks')
            for y in (6, 12, 18):
                hole = 5.5 if y < 18 else 5.9
                if z <= F - 4 and d > hole and inside(x, y, z, -0.6) or abs(x - X) < 2 and z < T - 3 and inside(x, y, z, -0.6):
                    k.set(x, y, z, 'stripped_cherry_log[axis=x]' if z == F - 4 or d < hole + 1 else 'cherry_planks')
                    if (z == F - 4 or d < hole + 1) and abs(x - X) > 1 and inside(x, y + 1, z):
                        k.set(x, y + 1, z, 'cherry_fence')
    # the tree. The stair goes round it to the top and out through the leaves.
    for y in range(0, 40):
        k.disc(X, y, T, 1.7 if y < 30 else 1.2, BARK)
    for a in range(0, 360, 60):
        for r in (2, 3, 4):
            k.soft(X + r * math.cos(math.radians(a + 20)), 1, T + r * math.sin(math.radians(a + 20)), BARK) if r < 4 else None
    crown = []
    for bx, by, bz, r in ((X, 26, T + 1, 8.4), (X - 7, 25, T + 2, 5.5), (X + 7, 25, T + 2, 5.5)):
        crown += [(x, y, z) for x in range(int(bx - r) - 1, int(bx + r) + 2) for y in range(20, 33) for z in range(int(bz - r) - 1, int(bz + r) + 2) if (x - bx) ** 2 + ((y - by) * 1.3) ** 2 + (z - bz) ** 2 < r * r + 1.6 * math.sin(x * 1.7 + z * 2.1 + y) and inside(x, y, z) and z < F - 2]
    for bx, by, bz, r in ((X, 41, T, 4.8), (X - 4, 39.5, T - 1, 3.2), (X + 4, 40, T + 1, 3.4), (X + 1, 39.5, T - 4, 3)):
        crown += [(x, y, z) for x in range(int(bx - r) - 1, int(bx + r) + 2) for y in range(36, 46) for z in range(int(bz - r) - 1, int(bz + r) + 2) if (x - bx) ** 2 + ((y - by) * 1.15) ** 2 + (z - bz) ** 2 < r * r + 1.6 * math.sin(x * 1.7 + z * 2.1 + y)]
    for x, y, z in crown:
        k.soft(x, y, z, LEAF)
    top = 32
    for x in range(X - 13, X + 11):
        for z in range(F - 18, F - 1):
            d = math.hypot(x - X, z - T)
            if d < 4.9:
                k.air(x, 27, z, x, 33, z) if d > 1.9 else None
                for y in range(27, 34):
                    if d > 4.4 and (x, y, z) in crown and y < 30:
                        k.set(x, y, z, LEAF)
            elif d < 7.7 or x < X - 5 and F - 8 < z < F - 1:
                h = Y + math.sqrt(max(0, R * R - (x - X) ** 2 - (z - F) ** 2))
                if h > 28.5:
                    k.fill(x, round(h), z, x, top, z, PITH).set(x, top, z, 'cherry_planks' if d > 5.6 else 'stripped_cherry_log[axis=x]').air(x, top + 1, z, x, top + 3, z)
    helix(k, X, T, 2, 4.2, 1, 32.45, 'cherry_slab', turn=0.25, per=6, rail='cherry_fence')
    fruit = ('shroomlight', 'orange_wool', 'orange_wool')
    skinny = set(crown)
    for n, (x, y, z) in enumerate(crown):
        if (x * 5 + y * 11 + z * 3) % 19 == 0 and 'leaves' in (k.get(x, y, z) or '') and any((x + i, y + j, z + m) not in skinny for i, j, m in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0))):
            k.set(x, y, z, fruit[n % 3])
        if (x * 7 + y * 3 + z * 11) % 13 == 0 and 'leaves' in (k.get(x, y, z) or '') and k.empty(x, y - 1, z) and math.hypot(x - X, z - T) > 5:
            k.set(x, y - 1, z, fruit[n % 3])

    # the peel, all the way round the back and down to the grass, with its edges curled up.
    for x in range(0, 62):
        for z in range(0, 58):
            a = math.degrees(math.atan2(z - F, x - X)) % 360
            s = slip(a if a >= 190 else a + 360)
            if not s or (a >= 190 and z >= F - 1):
                continue
            w = math.hypot(x - X, z - F) - s[1]
            if abs(w) > 2.5 or a < 36 and abs(w) > 2.5 - max(0, a - 26) * 0.18:
                continue
            half = round(s[0] * 2)
            y = half // 2
            k.fill(x, max(0, y - 2), z, x, max(0, y - 1), z, RIND).air(x, y, z, x, y + 3, z)
            if abs(w) > 1.6:
                k.set(x, y, z, RIND)
            elif half % 2:
                k.set(x, y - 1, z, PITH).set(x, y, z, 'smooth_quartz_slab[type=bottom]')
            else:
                k.set(x, y - 1, z, PITH)
    for x in range(X - 13, X + 11):
        for z in range(F - 14, F - 1):
            if k.get(x, top, z) in ('cherry_planks', 'stripped_cherry_log[axis=x]') and k.empty(x, top + 1, z) and any(all(k.empty(x + i, y, z + j) for y in (30, 31, 32, 33)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                k.set(x, top + 1, z, 'cherry_fence')

    # what goes on inside. by() is the last free spot in front of the wall at one angle.
    def by(a, y):
        for r in range(36, 10, -1):
            x, z = round(X + r / 2 * math.cos(math.radians(a))), round(F + r / 2 * math.sin(math.radians(a)))
            if k.empty(x, y, z) and not k.empty(x, y - 1, z) and inside(x, y, z):
                return x, z
        return X, F - 14
    look = lambda a: 'east' if a < 225 else 'south' if a < 315 else 'west'  # noqa: E731
    walls = {
        7: ((192, 'barrel[facing=up]+honey_block'), (198, 'smoker[lit=true,facing=%s]'), (204, 'water_cauldron[level=3]'), (210, 'smoker[lit=true,facing=%s]'), (216, 'cauldron'), (223, 'crafting_table+honey_block'), (230, 'barrel[facing=up]+lantern'),
            (238, 'cherry_planks+honey_block+orange_carpet'), (302, 'cherry_planks+honey_block+orange_carpet'), (310, 'barrel[facing=up]+honey_block'), (317, 'cherry_planks+honey_block+orange_carpet'), (324, 'cherry_planks+honey_block+orange_carpet'), (331, 'barrel[facing=up]+lantern'), (345, 'cherry_planks+honey_block+orange_carpet')),
        13: ((192, 'composter[level=6]'), (199, 'water_cauldron[level=2]'), (206, 'barrel[facing=up]+potted_azalea_bush'), (214, 'cherry_planks+potted_orange_tulip'), (226, 'barrel[facing=up]+potted_flowering_azalea_bush'), (240, 'cherry_planks+lantern'),
             (300, 'cherry_planks+potted_orange_tulip'), (312, 'bookshelf+bookshelf'), (318, 'bookshelf+decorated_pot'), (325, 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]+lantern'), (338, 'barrel[facing=up]+potted_azalea_bush')),
        19: ((192, 'bookshelf+bookshelf'), (199, 'bookshelf+bookshelf+potted_orange_tulip'), (206, 'bookshelf+lantern'), (240, 'cherry_planks+potted_pink_tulip'), (300, 'cherry_planks+potted_allium'), (330, 'barrel[facing=up]+cake'), (337, 'cherry_planks+lantern'), (345, 'barrel[facing=up]+honey_block')),
    }
    for y, things in walls.items():
        for a, pile in things:
            x, z = by(a, y)
            for i, block in enumerate(pile.split('+')):
                k.soft(x, y + i, z, block % look(a) if '%s' in block else block)
    # Marmalade below, seedlings over that and over that two people who had nothing to do.
    k.table(X - 14, 7, F - 11, 4, 2, 'cherry').set(X - 14, 8, F - 11, 'honey_block').set(X - 13, 8, F - 10, 'honey_block').set(X - 11, 8, F - 11, 'white_candle[candles=3,lit=true]').set(X - 12, 8, F - 10, 'orange_carpet')
    k.set(X - 13, 7, F - 9, 'cherry_stairs[facing=south]').set(X - 11, 7, F - 9, 'cherry_stairs[facing=south]')
    k.crates(X + 11, 7, F - 9, 7, ('barrel[facing=up]', 'barrel[facing=south]', 'orange_wool', 'cherry_planks'), 2)
    x, z = by(338, 7)
    k.loot(x, 7, z, 'west', kind='barrel')
    for row in (F - 12, F - 8):
        for x in range(X - 14, X - 8):
            if k.empty(x, 13, row) and not k.empty(x, 12, row):
                k.set(x, 13, row, 'rooted_dirt').soft(x, 13, row + 1, 'cherry_trapdoor[facing=south,open=true,half=bottom]').set(x, 14, row, ('azalea', 'orange_tulip', 'flowering_azalea', 'fern')[(x + row) % 4])
    k.fill(X + 10, 13, F - 10, X + 10, 13, F - 8, 'cherry_slab[type=top]').set(X + 10, 14, F - 10, 'orange_candle[candles=2,lit=true]').set(X + 10, 14, F - 9, 'white_carpet').set(X + 10, 14, F - 8, 'orange_carpet').set(X + 11, 13, F - 9, 'cherry_stairs[facing=east]')
    k.fill(X - 14, 19, F - 10, X - 11, 19, F - 7, 'orange_carpet').set(X - 13, 19, F - 9, 'cherry_stairs[facing=north]').set(X - 12, 19, F - 9, 'cherry_slab[type=top]').set(X - 12, 20, F - 9, 'potted_orange_tulip').bed(X - 11, 19, F - 12, 'east', 'orange')
    k.table(X + 11, 19, F - 9, 2, 2, 'cherry').set(X + 11, 20, F - 9, 'white_candle[candles=2,lit=true]').set(X + 12, 20, F - 8, 'flower_pot').set(X + 11, 19, F - 10, 'cherry_stairs[facing=north]').set(X + 12, 19, F - 7, 'cherry_stairs[facing=south]')
    for y in (5, 11, 17):
        for x, z in ((X - 11, F - 7), (X + 11, F - 7), (X - 9, F - 13), (X + 9, F - 13)):
            if k.empty(x, y, z) and not k.empty(x, y + 1, z):
                k.set(x, y, z, 'lantern[hanging=true]')
    for a in (200, 340):
        x, z = by(a, 1)
        k.set(x, 1, z, 'water_cauldron[level=3]')
    for a, thing in ((215, 'cherry_stairs[facing=west]'), (222, 'cherry_stairs[facing=west]'), (318, 'cherry_stairs[facing=east]'), (325, 'cherry_stairs[facing=east]'), (235, 'flowering_azalea'), (305, 'azalea')):
        x, z = by(a, 1)
        k.set(x, 1, z, thing)
    # The top, under the leaves.
    k.loot(X + 7, top + 1, F - 9, 'west').set(X + 7, top + 1, F - 7, 'barrel[facing=up]').set(X + 7, top + 2, F - 7, 'lantern')
    k.fill(X - 8, top + 1, F - 7, X - 8, top + 1, F - 6, 'cherry_stairs[facing=east]').set(X - 8, top + 1, F - 8, 'cherry_planks').set(X - 8, top + 2, F - 8, 'orange_candle[candles=3,lit=true]')
    k.note(X - 7, top + 1, F - 3, 'One Piece', 'The peel came off in one piece. We were so pleased with it that we left it up.', 'You can walk down it. We do, most evenings.', facing='west')
    k.note(X - 9, 7, F - 12, 'Marmalade', 'Stir until it smells like the good half of a morning.', 'Jars so far: four hundred and six. Visitors so far: you.', facing='south')
    k.note(X + 9, 13, F - 12, 'Names', 'Every one gets a name before it is picked. Today: Juno, Old Pip, Thursday, Gerald.', 'There is a Gerald already. He says he does not mind.', facing='south')

    # a slice laid down before the door, and a segment that somebody has had a bite of.
    SZ = F + 17
    for x in range(X - 13, X + 14):
        for z in range(SZ - 13, SZ + 14):
            r, a = math.hypot(x - X, z - SZ), math.degrees(math.atan2(z - SZ, x - X)) % 360
            if r > 12.5:
                continue
            t = abs(turned(a, 18 + 36 * round((a - 18) / 36), 18))
            white = r < 1.8 or r > 9.9 - 1.6 * t ** 4 or (1 - t) * math.radians(18) * r < 0.6
            k.set(x, 0, z, 'gold_block' if r < 0.8 else RIND if r > 11.3 else PITH if white else 'shroomlight' if (x * 5 + z * 3) % 17 == 0 else 'honeycomb_block')
    k.fill(X - 2, 0, F + 2, X + 2, 0, F + 5, PITH)
    for x in range(1, 14):
        for y in range(0, 8):
            for z in range(SZ - 10, SZ + 8):
                v, u = x - 3, z - SZ + 1
                if v >= 0 and y <= v * 0.84 + 0.3 and v * v + y * y + u * u <= 76 and (x - 13) ** 2 + (y - 2) ** 2 + u * u > 17:
                    deep = v * v + y * y + u * u <= 58 and y < v * 0.84 - 0.8
                    k.set(x, y, z, 'shroomlight' if deep and (x + y + z) % 5 == 0 else 'honeycomb_block' if deep else PITH if v < 1 else 'yellow_stained_glass' if (x * 2 + z * 5 + y) % 11 == 0 else 'orange_stained_glass')
    k.fill(9, 0, SZ - 4, 13, 0, SZ + 2, PITH).set(11, 1, SZ - 1, 'cherry_fence').set(11, 2, SZ - 1, 'orange_carpet').set(11, 1, SZ - 3, 'cherry_stairs[facing=north]').set(11, 1, SZ + 1, 'cherry_stairs[facing=south]')
    for tx, tz, h in ((X - 18, F + 6, 5), (X + 17, F + 5, 6), (X + 17, SZ + 10, 5), (X - 17, SZ + 11, 6)):
        k.fill(tx, 1, tz, tx, h, tz, 'jungle_log[axis=y]').set(tx, 0, tz, 'rooted_dirt')
        for x in range(tx - 3, tx + 4):
            for y in range(h - 1, h + 5):
                for z in range(tz - 3, tz + 4):
                    if (x - tx) ** 2 + ((y - h - 1) * 1.15) ** 2 + (z - tz) ** 2 < 9.2 + 1.5 * math.sin(x * 2 + z * 3 + y):
                        k.soft(x, y, z, LEAF)
        for x, z, n in ((tx + 2, tz + 1, 0), (tx - 2, tz + 1, 1), (tx + 1, tz - 2, 2), (tx, tz + 2, 1)):
            y = next((y for y in range(2, 12) if 'leaves' in (k.get(x, y, z) or '')), None)
            if y:
                k.set(x, y - 1, z, fruit[n])
    k.set(X - 18, 4, F + 7, 'bee_nest[facing=south,honey_level=5]').set(X - 16, 1, F + 8, 'barrel[facing=up]').set(X - 15, 1, F + 8, 'orange_wool').set(X + 15, 1, F + 7, 'barrel[facing=up]')
    cart(k, X + 13, 1, F + 8, 'south', 'cherry', ('orange_wool', 'orange_wool', 'shroomlight'), 'cherry_trapdoor')
    for x in (X - 4, X + 4):
        k.set(x, 1, F + 3, 'cherry_fence').set(x, 2, F + 3, 'cherry_fence').set(x, 3, F + 3, 'ochre_froglight[axis=y]')
    k.note(X - 3, 1, F + 5, 'Come In', 'Open. There is no door to close.', 'Take one for the way. Take two, they get lonely.', facing='south')
    lawn(k, 62, 58, 5)
    k.path(((X, SZ + 11), (X + 1, 57)), 3, {'grass_block': 1, 'coarse_dirt': 1, 'packed_mud': 1}, 0)
    k.scatter(0, 0, 61, 57, 1, WILD, 0.2, ('grass_block', 'moss_block'))
    return finish(k)


# The face of the moon from the chin to the brow: how high on it, how far it stands out there and how wide that is.
PROFILE = ((-14, 0, 5), (-12, 0.8, 5), (-10.6, 2.4, 5), (-9, 2.9, 4.6), (-7.8, 1.9, 4.2), (-7.1, 0.9, 3.8), (-6.3, 2.0, 3.6), (-5.5, 0.4, 3.4), (-4.7, 0.4, 3.4), (-4, 2.0, 3.4), (-3.1, 0.8, 3), (-2.3, 3.8, 2.8), (-1.2, 5.4, 2.8), (0.2, 4.6, 2.7), (3.6, 1.4, 2.8), (5, 0.3, 6), (8.5, 1.4, 9), (12.5, 0, 9))


def moon_bridge(c):
    k = Potter(c.build('between_moon_bridge', (62, 48, 50), 'a bridge in the uncounted world that goes over water it did not need to cross. It wanted to go under the moon, which stands in the pool with its face to the bridge, asleep, '
                       'with a star let down from the upper horn. The way in is the mouth'), (2.4, 1.9))
    CX, CY, R, D, M = 26, 20, 22, 8.6, 24
    ux, uy, r = math.cos(math.radians(20)), math.sin(math.radians(20)), 17
    IX, IY = CX + 8.5 * ux, CY + 8.5 * uy
    SKIN = {'smooth_sandstone': 6, 'end_stone': 2, 'bone_block[axis=y]': 1}

    def local(x, y):
        """How far towards the open side of the moon and how far up its face."""
        return (x - IX) * ux + (y - IY) * uy, (y - IY) * ux - (x - IX) * uy

    def face(p, dz):
        for (a, h, w), (b, i, v) in zip(PROFILE, PROFILE[1:]):
            if a <= p <= b:
                t = (p - a) / (b - a)
                return (h + (i - h) * t) * max(0, 1 - (dz / (w + (v - w) * t)) ** 2)
        return 0

    def moon(x, y, z, off=0.0):
        dz = z - M
        if ((x - CX) ** 2 + (y - CY) ** 2) / (R + 0.3 - off) ** 2 + (dz / (D - off)) ** 2 > 1:
            return False
        q, p = local(x, y)
        if q < 0 and abs(p) < r + off:
            return q < -math.sqrt((r + off) ** 2 - p * p) + (face(p, dz) if not off else 0)
        return math.hypot(q, p) > r + off

    body = {(x, y, z) for x in range(CX - R - 1, CX + R + 2) for y in range(0, CY + R + 1) for z in range(M - 9, M + 10) if moon(x, y, z)}
    for x, y, z in body:
        if y >= 12 and moon(x, y, z, 1.8):
            continue
        near = any((x + i, y + j, z + m) not in body for i, j, m in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
        q, p = local(x, y)
        k.set(x, y, z, SKIN if near and not (q < 0 and -13 < p < 5 and math.hypot(q, p) < r + 1) else 'smooth_sandstone')
    # What is drawn on both cheeks: a brow, an eye that is shut, its lashes, some colour and the end of a smile.
    for y0, x0, ink, rows in ((28, 9, 'magenta_terracotta', ('..#####.', '.#.....#')), (24, 8, 'purple_terracotta', ('#.......#', '##.....##', '.#######.', '#..#.#..#')), (17, 10, 'pink_wool', ('.###.', '#####', '#####', '.###.')), (15, 14, 'purple_terracotta', ('#......', '#......', '.#.....', '..#####'))):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == '#':
                    for side in (-1, 1):
                        w = max((w for w in range(0, 10) if (x0 + i, y0 - j, M + side * w) in body), default=None)
                        if w is not None:
                            k.set(x0 + i, y0 - j, M + side * w, ink)
    # A few craters on the back and the top, some of them glazed for the rooms behind.
    for deg, dz, size, glazed in ((172, -3, 2.3, True), (150, 3.4, 1.9, True), (196, 3.8, 1.9, True), (131, -3.2, 2.6, False), (109, 3, 1.8, False), (212, -3.4, 2.9, False), (232, 3.4, 2.2, False), (252, -4, 2.4, False), (283, 3.4, 2.1, False), (160, -6.4, 1.6, False), (186, 7, 1.5, False)):
        ax, ay = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        rim = math.sqrt(max(0, 1 - (dz / D) ** 2)) * R
        for x, y, z in body:
            v = ((x - CX) - rim * ax, (y - CY) - rim * ay, z - M - dz)
            d = math.sqrt(sum(i * i for i in v))
            if d < size + 1.1 and not moon(x, y, z, 1.8):
                deep = moon(x, y, z, 1)
                if d < size:
                    k.set(x, y, z, 'air' if not deep else DEW if glazed else 'white_terracotta')
                elif not deep:
                    k.set(x, y, z, 'bone_block[axis=y]')

    # the rooms, one over the other, and a stair in the back of the head.
    for f in (11, 16, 21, 26):
        for x in range(4, 24):
            for z in range(M - 7, M + 8):
                if moon(x, max(12, f), z, 1.8) or f == 11 and moon(x, 12, z, 1.8):
                    k.set(x, f, z, 'cherry_planks')
    winding(k, 9, M, 12, 27, 'cherry', 'stripped_cherry_log[axis=y]')
    # on top of the horn a walk with rails, and at the end of it the star is let down on its chain.
    k.flight(12, 27, M, 'east', 15, 2, 'cherry_stairs')
    for x in range(21, 37):
        w = 3 if x < 31 else 2
        for z in range(M - w, M + w + 1):
            if x < 27 and M <= z <= M + 1:
                continue
            k.set(x, 41, z, 'smooth_sandstone').air(x, 42, z, x, 44, z)
            if abs(z - M) == w or x in (21, 36):
                k.set(x, 42, z, 'cherry_fence')
            y = next((y for y in range(40, 34, -1) if not k.empty(x, y, z)), 0)
            if y and abs(z - M) < w:
                k.fill(x, y, z, x, 40, z, 'smooth_sandstone')
    for x, w in ((22, 3), (30, 3), (36, 2)):
        for z in (M - w, M + w):
            k.set(x, 42, z, 'stripped_cherry_log[axis=y]').set(x, 43, z, 'pearlescent_froglight[axis=y]')
    SX, SY = 35, 25
    k.fill(SX, SY + 5, M, SX, 40, M, 'iron_chain[axis=y]')
    for x in range(SX - 7, SX + 8):
        for y in range(SY - 7, SY + 8):
            d, a = math.hypot(x - SX, y - SY), math.degrees(math.atan2(y - SY, x - SX))
            t = math.radians(abs((a - 90 + 36) % 72 - 36))
            edge = 6.4 * 2.7 * math.sin(math.radians(36)) / (6.4 * math.sin(t) + 2.7 * math.sin(math.radians(36) - t))
            if d <= edge:
                for w in range(-2, 3):
                    if abs(w) <= 2.2 * (1 - d / edge) + 0.35:
                        k.set(x, y, M + w, 'ochre_froglight[axis=z]' if d < edge * 0.62 else 'gold_block')
    for x, y, z in ((30, 33, M - 1), (39, 31, M + 1), (32, 20, M - 5), (28, 29, M + 3)):
        roof = next((v for v in range(y + 2, 44) if not k.empty(x, v, z)), None)
        if roof:
            k.fill(x, y + 1, z, x, roof - 1, z, 'iron_chain[axis=y]').set(x, y, z, 'ochre_froglight[axis=y]').set(x + 1, y, z, 'end_rod[facing=east]').set(x - 1, y, z, 'end_rod[facing=west]').set(x, y - 1, z, 'end_rod[facing=down]').set(x, y, z + 1, 'end_rod[facing=south]').set(x, y, z - 1, 'end_rod[facing=north]')

    # the bridge, north to south under the star, and a stair over the chin to the mouth.
    BX = 34
    for z in range(3, 46):
        s = abs(z - M)
        h = max(1, 7 - 6 * (s / 20) ** 2)
        half = round(h * 2)
        y = half // 2
        low = max(0, math.ceil(min(h - 2.2, 3.3 * math.sqrt(max(0, 1 - ((s - 12.6) / 5.4) ** 2)) if abs(s - 12.6) < 5.4 else 0)))
        for x in range(BX - 3, BX + 4):
            k.air(x, y, z, x, y + 3, z)
            side = abs(x - BX) == 3
            if s < 6 and side and x < BX and s < 2:
                side = False
            for yy in range(low, y):
                if yy == y - 1 or (x, yy, z) not in body:
                    k.set(x, yy, z, 'stripped_cherry_log[axis=z]' if side and yy == y - 1 else 'cherry_planks' if yy == y - 1 else STONE)
            if side:
                k.set(x, y, z, 'stripped_cherry_log[axis=z]' if half % 2 else 'cherry_fence')
                if half % 2:
                    k.set(x, y + 1, z, 'cherry_fence')
                if s in (6, 13, 19):
                    k.set(x, y, z, STONE).set(x, y + 1, z, 'cherry_fence').set(x, y + 2, z, 'pearlescent_froglight[axis=y]')
            elif half % 2:
                k.set(x, y, z, 'cherry_slab[type=bottom]')
    for x in range(21, 32):
        half = round((7 + (31 - x) * 0.5) * 2)
        y = half // 2
        for z in range(M - 2, M + 3):
            k.air(x, y, z, x, y + 2, z)
            for yy in range(5, y):
                if k.empty(x, yy, z):
                    k.set(x, yy, z, 'smooth_sandstone')
            if abs(z - M) == 2:
                k.set(x, y, z, 'cherry_fence' if x > 21 else 'pink_concrete')
            elif half % 2:
                k.set(x, y, z, 'smooth_quartz_slab[type=bottom]')
            else:
                k.set(x, y - 1, z, 'smooth_quartz')
    k.air(16, 12, M - 1, 21, 14, M + 1)
    for z in range(M - 2, M + 3):
        for x in (20, 21, 22):
            k.set(x, 15 if abs(z - M) < 2 else 14, z, 'pink_concrete')
            if x < 22:
                k.set(x, 11, z, 'pink_concrete')
    for z in (M - 2, M + 2):
        k.set(21, 13, z, 'pink_concrete').set(21, 12, z, 'pink_concrete')

    # who lives in a moon. wall() is the last free spot in front of the side of a room.
    def wall(x, y, side):
        w = 1
        while w < 9 and k.empty(x, y, M + side * w):
            w += 1
        return x, y, M + side * (w - 1)
    def put(x, y, side, pile):
        at = wall(x, y, side)
        for i, block in enumerate(pile.split('+')):
            k.set(at[0], at[1] + i, at[2], block % ('south' if side < 0 else 'north') if '%s' in block else block)
    for x, side, pile in ((12, -1, 'barrel[facing=up]+lantern'), (13, -1, 'smoker[facing=%s,lit=true]'), (14, -1, 'water_cauldron[level=3]'), (15, -1, 'cherry_planks+potted_pink_tulip'), (16, -1, 'barrel[facing=up]+cake'), (16, 1, 'cherry_planks+potted_allium'), (12, 1, 'bookshelf+lantern')):
        put(x, 12, side, pile)
    k.fill(13, 12, M + 3, 14, 12, M + 3, 'cherry_slab[type=top]').set(13, 13, M + 3, 'pink_candle[candles=2,lit=true]').set(14, 13, M + 3, 'flower_pot').set(12, 12, M + 3, 'cherry_stairs[facing=west]').set(15, 12, M + 3, 'cherry_stairs[facing=east]')
    x, y, z = wall(13, 17, 1)
    k.bed(12, 17, z, 'east', 'pink').set(14, 17, z, 'cherry_planks').set(14, 18, z, 'pink_candle[candles=1,lit=true]').set(11, 17, z, 'barrel[facing=up]')
    for x, side, pile in ((12, -1, 'bookshelf+bookshelf'), (13, -1, 'bookshelf+potted_lily_of_the_valley'), (15, -1, 'decorated_pot')):
        put(x, 17, side, pile)
    x, y, z = wall(14, 17, -1)
    k.loot(x, y, z, 'south', kind='barrel')
    k.fill(12, 17, M - 1, 14, 17, M + 1, 'pink_carpet').air(16, 17, M, 18, 18, M).set(18, 17, M, 'cherry_stairs[facing=east]').set(19, 18, M, 'pearlescent_froglight[axis=x]')
    for x, side, pile in ((12, -1, 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_2_occupied=true]+bookshelf'), (13, -1, 'bookshelf+chiseled_bookshelf[facing=%s,slot_1_occupied=true]'), (14, -1, 'bookshelf+lantern'), (12, 1, 'bookshelf+decorated_pot')):
        put(x, 22, side, pile)
    x, y, z = wall(14, 22, 1)
    k.fill(13, 22, z, 15, 22, z, 'cherry_slab[type=top]').set(13, 23, z, 'white_carpet').set(14, 23, z, 'white_carpet').set(15, 23, z, 'pink_candle[candles=3,lit=true]').set(14, 22, z - 1, 'cherry_stairs[facing=north]').set(13, 23, z, 'white_carpet')
    k.note(15, 22, M - 2, 'Said in Its Sleep', 'Tuesday: not the red one. Wednesday: nothing. Thursday: thank you, it was lovely.', 'Friday it laughed. Everybody came out to look.', facing='west')
    for x, side, pile in ((13, -1, 'gold_block+end_rod[facing=up]'), (14, -1, 'smithing_table+yellow_candle[candles=3,lit=true]'), (15, -1, 'barrel[facing=up]+ochre_froglight[axis=y]'), (13, 1, 'cherry_planks+gold_block+end_rod[facing=up]'), (15, 1, 'barrel[facing=up]+lantern')):
        put(x, 27, side, pile)
    for x, y in ((13, 15), (13, 20), (13, 25), (13, 31)):
        if k.empty(x, y, M) and not k.empty(x, y + 1, M):
            k.set(x, y, M, 'lantern[hanging=true]')
    k.loot(35, 42, M - 1, 'west').set(33, 42, M + 1, 'cherry_stairs[facing=north]').set(32, 42, M + 1, 'cherry_stairs[facing=north]').set(28, 42, M - 2, 'cherry_planks').set(28, 43, M - 2, 'lightning_rod[facing=east]')
    k.note(33, 42, M - 1, 'The Star', 'It is let down at dusk. In the morning nobody pulls it up again. It likes it there.', 'If it goes out, breathe on it.', facing='south')
    k.note(BX + 4, 1, 47, 'Go Quietly', 'There was no need to cross the water here. We wanted to go under the moon.', 'It is asleep. You can go in, it does not mind. Please wipe your feet on the chin.', facing='south')

    # the pool, with lilies, a boat and blossom on the banks.
    def shore(x, z):
        a = math.atan2((z - 24) / 18.6, (x - 30) / 27.6)
        return math.hypot((x - 30) / 27.6, (z - 24) / 18.6) - 0.055 * math.sin(a * 3 + 0.8) - 0.035 * math.sin(a * 5 + 2)
    for x in range(62):
        for z in range(50):
            d = shore(x, z)
            if k.get(x, 0, z):
                continue
            if d < 1:
                k.set(x, 0, z, 'water')
                if (x * 7 + z * 11) % 29 == 0 and d < 0.93 and k.empty(x, 1, z):
                    k.set(x, 1, z, 'lily_pad')
            elif d < 1.07:
                k.set(x, 0, z, DEW if (x * 3 + z) % 7 == 0 else STONE)
                if (x * 5 + z * 3) % 13 == 0:
                    k.set(x, 1, z, STONE)
    for x, y, z in body:
        if y == 0:
            for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, 1), (1, -1), (-1, -1)):
                if k.get(x + i, 0, z + j) == 'water':
                    k.set(x + i, 0, z + j, DEW)
    dinghy(k, 50, 2, 27, 'z', 3, 'cherry_planks', rim='stripped_cherry_log[axis=z]')
    for old in ('spruce_stairs', 'spruce_slab', 'stripped_dark_oak_log'):
        reclad(k, old, lambda *at, new=old.replace('spruce', 'cherry').replace('dark_oak', 'cherry'): new)
    k.fill(55, 0, 24, 58, 0, 25, 'cherry_planks').fill(54, 1, 24, 54, 2, 24, 'cherry_fence').set(54, 3, 24, 'pearlescent_froglight[axis=y]')
    trees = ((10, 7, 9, 4), (51, 7, 10, 4.4), (9, 41, 7, 3.4), (52, 41, 6, 3))
    for x, z, h, r in trees:
        k.set(x, 0, z, 'rooted_dirt')
    lawn(k, 62, 50, 4)
    for z0, z1 in ((44, 49), (0, 4)):
        k.path(((BX, z0), (BX + 1, z1)), 4, {'cherry_planks': 1, STONE: 3, 'grass_block': 1}, 0)
    for x, z, h, r in trees:
        k.tree(x, 1, z, h, 'cherry_log', 'cherry_leaves', r, 'round', 0.12)
    k.scatter(0, 0, 61, 49, 1, WILD, 0.26, ('grass_block', 'moss_block'))
    return finish(k)


STALK = {'waxed_oxidized_copper': 3, 'waxed_oxidized_cut_copper': 1}


def stroke(k, points, r0, r1, block):
    """A stalk along a line of points, thicker where it begins."""
    points = list(points)
    for i, (x, y, z) in enumerate(points):
        r = r0 + (r1 - r0) * i / max(1, len(points) - 1)
        for a in range(math.floor(x - r), math.ceil(x + r) + 1):
            for b in range(max(0, math.floor(y - r)), math.ceil(y + r) + 1):
                for e in range(math.floor(z - r), math.ceil(z + r) + 1):
                    if (a - x) ** 2 + (b - y) ** 2 + (e - z) ** 2 <= r * r + 0.2:
                        k.set(a, b, e, block)
    return k


def blade(k, x, y, z, deg, long, wide, rise):
    """A pointed leaf that grows from a foot, bows over and comes down again."""
    ca, sa = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    last = {}
    for i in range(int(long * 3) + 1):
        t = i / (long * 3)
        half = wide * math.sin(math.pi * t ** 0.75) + 0.25
        h = y + rise * math.sin(math.pi * min(1, t * 0.95 + 0.05))
        for j in range(-int(half * 3), int(half * 3) + 1):
            w = j / 3
            q, v = (round(x + ca * long * t - sa * w), round(z + sa * long * t + ca * w)), max(1, round(h - abs(w) * 0.3))
            if v < last.get(q, 99) and k.empty(q[0], v, q[1]):
                last[q] = v
                k.set(q[0], v, q[1], 'waxed_oxidized_cut_copper' if abs(w) < 0.4 else 'waxed_oxidized_copper')
    return k


def bellflower(k, cx, top, cz, long, r, skins, turn=0.0, tongue='gold_block'):
    """A bell that hangs from its stalk with its five petals open at the bottom. skins is the colour at the stalk, the colour of the bell and that of its veins and rim."""
    shape = ((0, 0.16), (0.05, 0.42), (0.14, 0.66), (0.3, 0.78), (0.55, 0.8), (0.75, 0.84), (0.88, 0.94), (1, 1.1), (1.4, 1.44))
    dark, skin, vein = skins
    for y in range(top - round(long * 1.32), top + 1):
        t = (top - y) / long
        rr, over = (next(p + (q - p) * (v - a) / (b - a) for (a, p), (b, q) in zip(shape, shape[1:]) if a <= v <= b + 1e-9) * r for v in (t, max(0, t - 1 / long)))
        for x in range(int(cx - rr) - 2, int(cx + rr) + 3):
            for z in range(int(cz - rr) - 2, int(cz + rr) + 3):
                d, a = math.hypot(x - cx, z - cz), math.atan2(z - cz, x - cx)
                lobe = (1 + math.cos(5 * a - turn)) / 2
                rim = 0.84 + 0.46 * lobe ** 0.55
                if t > rim:
                    continue
                if min(rr - 0.95 if t > 0.12 else 0, over - 0.3) <= d <= rr + 0.25:
                    hem = t > rim - 1.4 / long
                    k.set(x, y, z, dark if t < 0.12 else vein if lobe > 0.93 or hem else skin)
                elif t < 0.3 and rr + 0.25 < d <= rr + 1.2 and lobe < 0.3 - t * 0.6:
                    k.set(x, y, z, STALK)
    foot = top - round(long * 1.02)
    k.fill(cx, foot + 1, cz, cx, top - 1, cz, 'iron_chain[axis=y]').ball(cx, foot, cz, max(0.6, r * 0.2), tongue)
    return k


def bandstand(c):
    k = Potter(c.build('between_bandstand', (63, 50, 63), 'a garden in the uncounted world laid out for hearing the wind in, with one chair. The path goes round and in the way it does inside an ear, up a hill to the chair, '
                       'and bellflowers as tall as a church lean in over it. There is a cellar full of winds under the hill and a gallery in the biggest bell'), (2.4, 1.7))
    X = Z = 31
    turns, r0, pitch = 1.75, 20.5, 8.2

    def lie(x, z):
        """How high the hill is at one spot, and whether the path runs there."""
        d = math.hypot(x - X, z - Z)
        part = ((math.degrees(math.atan2(z - Z, x - X)) - 90) % 360) / 360
        marks = [(r0 - pitch * (part + n), 1 + 7 * (part + n) / turns) for n in (0, 1) if part + n <= turns]
        for rp, h in marks:
            if abs(d - rp) <= 1.6:
                return h, True
        out = [m for m in marks if m[0] > d]
        ins = [m for m in marks if m[0] < d]
        if not ins:
            return (8, None) if d < 6.4 else (out[-1][1] + 0.5, False)
        rp, h = max(ins)
        if out:
            ro, ho = min(out)
            t = (d - rp - 1.6) / max(0.1, ro - rp - 3.2)
            return h + (ho - h) * t + 2.1 * math.sin(math.pi * max(0, min(1, t))), False
        t = (d - rp - 1.6) / (3.4 + 0.8 * h)
        return (h * (1 - t) + 2.4 * math.sin(math.pi * t) * (1 - 0.4 * t), False) if t < 1 else (1, False)

    for x in range(63):
        for z in range(63):
            d = math.hypot(x - X, z - Z)
            h, path = lie(x, z)
            if d > 27:
                continue
            if path is None:
                k.fill(x, 0, z, x, 6, z, 'dirt').set(x, 7, z, 'gold_block' if d < 0.5 else DEW if d < 1.8 else PITH if d < 2.6 or 4.4 < d < 5.4 else STONE)
            elif path:
                half = round(h * 2)
                y = half // 2
                k.fill(x, 0, z, x, y - 1, z, 'dirt').set(x, y - 1, z, PITH)
                if half % 2:
                    k.set(x, y, z, 'smooth_quartz_slab[type=bottom]')
            else:
                y = max(1, round(h))
                k.fill(x, 0, z, x, y - 1, z, 'dirt').set(x, y - 1, z, TURF)
                if y > 2:
                    k.set(x, y - 2, z, 'moss_block')
    # the flowers. The biggest hangs over the chair, and a stair goes round its stalk.
    stalk = [(X, y, 7) for y in range(0, 34)] + [p for t, p in bezier((X, 33, 7), (X, 46, 7), (X, 57, Z), (X, 38, Z), 60)]
    stroke(k, stalk, 1.7, 1.1, STALK)
    bellflower(k, X, 39, Z, 14, 8.4, ('amethyst_block', STONE, 'amethyst_block'), 0.3)
    for (bx, bz), high, (cx, cz), top, long, r, skins, turn in (
            ((9, 21), 34, (18, 27), 28, 9, 5.4, ('pink_concrete', 'pink_wool', 'pink_concrete'), 1),
            ((54, 17), 31, (44, 24), 25, 9, 5.2, ('pink_wool', 'white_wool', 'pink_wool'), 2),
            ((11, 48), 27, (20, 41), 22, 8, 4.7, ('light_blue_concrete', DEW, 'light_blue_wool'), 0),
            ((53, 46), 23, (44, 41), 19, 7.5, 4.3, ('magenta_wool', 'purpur_block', 'magenta_wool'), 2.6)):
        stroke(k, [p for t, p in bezier((bx, 0, bz), (bx, high, bz), (cx, high * 1.32, cz), (cx, top, cz), 70)], 1.4, 0.8, STALK)
        bellflower(k, cx, top, cz, long, r, skins, turn)
        out = math.degrees(math.atan2(bz - Z, bx - X))
        for i, (off, size) in enumerate(((-62, 10), (8, 8), (70, 11), (150, 7))):
            blade(k, bx, 1, bz, out + off, size, 2.1, 4.4 - i % 2)
    for bx, bz, high, cx, cz, skin in ((19, 8, 15, 22, 12, 'pink_wool'), (57, 31, 13, 53, 32, 'white_wool'), (41, 57, 11, 39, 53, STONE)):
        stroke(k, [p for t, p in bezier((bx, 0, bz), (bx, high, bz), (cx, high * 1.35, cz), (cx, high - 3, cz), 40)], 0.7, 0.5, STALK)
        k.ball(cx, high - 5, cz, 1.6, skin, squash=1.5).set(cx, high - 3, cz, STALK).set(cx, high - 8, cz, 'ochre_froglight[axis=y]')
        blade(k, bx, 1, bz, 40, 5, 1.2, 2.4)
        blade(k, bx, 1, bz, 200, 5, 1.2, 2.4)
    for deg, size in ((250, 9), (292, 9), (200, 10), (338, 10)):
        blade(k, X, 1, 7, deg, size, 1.9, 4)
    helix(k, X, 7, 2, 4.2, 1, 29, 'waxed_oxidized_cut_copper_slab', turn=0.25, per=8, rail='cherry_fence')
    for z, half in ((14, 7), (13, 8), (12, 9)):
        for x in range(X - 1, X + 2):
            y = half // 2
            k.fill(x, 1, z, x, y - 1, z, 'dirt').set(x, y - 1, z, PITH).air(x, y, z, x, y + 3, z)
            if half % 2:
                k.set(x, y, z, 'smooth_quartz_slab[type=bottom]')
    # A leaf for a bridge, and a gallery in the bell with slits to look out by.
    for z in range(11, 25):
        t = (z - 11) / 14
        w = max(1.2, 2.9 * math.sin(math.pi * (0.12 + 0.8 * t)))
        for x in range(X - 3, X + 4):
            if abs(x - X) <= w + 0.3:
                k.set(x, 28, z, 'waxed_oxidized_cut_copper' if x == X or (z - 11) % 4 == abs(x - X) else 'waxed_oxidized_copper').air(x, 29, z, x, 32, z)
                if abs(x - X) > w - 0.7 and abs(x - X) > 1:
                    k.set(x, 29, z, 'moss_block')
    for x in range(X - 8, X + 9):
        for z in range(Z - 8, Z + 9):
            d = math.hypot(x - X, z - Z)
            if 3.2 < d and k.empty(x, 28, z) and d < 7.4:
                k.set(x, 28, z, 'stripped_cherry_log[axis=y]' if d < 4.2 else 'cherry_planks')
                if d < 4.2:
                    k.set(x, 29, z, 'cherry_fence')
            if 6 < d < 8 and k.get(x, 30, z) in (STONE, 'amethyst_block'):
                a = (math.degrees(math.atan2(z - Z, x - X)) + 90) % 72
                if min(a, 72 - a) * math.radians(1) * d < 1.2 and z > Z - 5:
                    k.fill(x, 30, z, x, 31, z, 'magenta_stained_glass')
    k.air(X - 1, 29, Z - 8, X + 1, 31, Z - 6)
    k.loot(X, 29, Z + 6, 'north').set(X - 2, 29, Z + 6, 'cherry_planks').set(X - 2, 30, Z + 6, 'white_candle[candles=3,lit=true]').set(X + 2, 29, Z + 5, 'cherry_planks').set(X + 2, 30, Z + 5, 'pearlescent_froglight[axis=y]')
    k.note(X + 5, 29, Z - 2, 'What the Wind Said', 'We sat in here for a summer and wrote down everything it said.', 'It is all on the page by the chair.', facing='west')

    # under the hill, where the winds are kept.
    for x in range(X - 8, X + 9):
        for z in range(Z - 8, Z + 9):
            d = math.hypot(x - X, z - Z)
            if d < 7.3:
                k.set(x, 0, z, DEW if d < 1.5 else PITH if 3 < d < 4 else STONE)
                if d < 6.1:
                    k.air(x, 1, z, x, 5, z).set(x, 6, z, 'cherry_planks' if d > 2 else 'amethyst_block')
                else:
                    k.fill(x, 1, z, x, 6, z, STONE)
    for z in range(Z + 6, Z + 20):
        for x in range(X - 2, X + 3):
            side = abs(x - X) == 2
            k.set(x, 0, z, STONE if side else PITH if z % 3 else DEW)
            if not side:
                k.air(x, 1, z, x, 3, z)
            elif z < Z + 18:
                k.fill(x, 1, z, x, 3, z, STONE)
            if z < Z + 18:
                k.soft(x, 4, z, TURF)
    for x in range(X - 4, X + 5):
        for y in range(1, 8):
            d = math.hypot(x - X, y - 2)
            if 2.3 < d <= 4.3 and not (abs(x - X) < 2 and y < 4):
                k.set(x, y, Z + 17, 'amethyst_block' if d > 3.4 else STONE).set(x, y, Z + 16, STONE)
    for i in range(24):
        a = math.radians(90 + 24 + i * (360 - 48) / 23)
        x, z = X + round(5.45 * math.cos(a)), Z + round(5.45 * math.sin(a))
        if k.empty(x, 1, z):
            k.set(x, 1, z, 'cherry_planks').set(x, 2, z, ('decorated_pot', 'decorated_pot', 'potted_allium', 'decorated_pot', 'pink_candle[candles=2,lit=true]')[i % 5])
            k.set(x, 4, z, 'cherry_slab[type=bottom]').set(x, 5, z, 'decorated_pot') if i % 4 != 2 else k.set(x, 4, z, 'lantern[hanging=false]').set(x, 3, z, 'cherry_planks')
    for i in range(6):
        a = math.radians(i * 60)
        k.set(X + round(3 * math.cos(a)), 5, Z + round(3 * math.sin(a)), 'amethyst_cluster[facing=down]')
    k.set(X, 1, Z, 'pearlescent_froglight[axis=y]').set(X, 5, Z, 'amethyst_cluster[facing=down]')
    k.loot(X - 4, 1, Z - 1, 'east', kind='barrel')
    k.note(X + 3, 1, Z + 2, 'Cellar', 'Top shelf: a gate in April. Under it: rain on a tent. Under that: somebody else\'s kite.', 'Please put the lids back on. Last week a Tuesday got out.', facing='west')

    # the chair.
    k.set(X, 8, Z, 'cherry_stairs[facing=north]').set(X - 1, 8, Z, 'cherry_trapdoor[facing=west,open=true,half=bottom]').set(X + 1, 8, Z, 'cherry_trapdoor[facing=east,open=true,half=bottom]')
    k.note(X + 2, 8, Z + 2, 'A Page', ' ', 'It is blank.\n\nIt is a very good page.', facing='south')
    for i in range(5):
        a = math.radians(18 + 72 * i)
        k.set(X + round(5 * math.cos(a)), 8, Z + round(5 * math.sin(a)), 'potted_allium' if i % 2 else 'potted_pink_tulip')
    # Chimes on crooks along the way up.
    for part in (0.12, 0.36, 0.62, 0.86, 1.1, 1.34):
        a, rr = math.radians(90 + 360 * part), r0 - pitch * part + 2.4
        x, z = X + round(rr * math.cos(a)), Z + round(rr * math.sin(a))
        ix, iz = X + round((rr - 1) * math.cos(a)), Z + round((rr - 1) * math.sin(a))
        y = next(v for v in range(20, 0, -1) if not k.empty(x, v - 1, z))
        if y < 13 and k.empty(ix, y + 3, iz):
            k.fill(x, y, z, x, y + 4, z, 'cherry_fence').set(ix, y + 4, iz, 'cherry_planks').set(x, y + 4, z, 'cherry_planks').set(ix, y + 3, iz, 'amethyst_cluster[facing=down]')
    k.path(((X, Z + 20), (X, 62)), 4, {STONE: 3, PITH: 2, 'grass_block': 1}, 0)
    for x in (X - 3, X + 3):
        k.fill(x, 1, 57, x, 4, 57, 'cherry_fence').set(x, 5, 57, 'pearlescent_froglight[axis=y]')
    k.note(X + 3, 1, 59, 'One Chair', 'There is one chair. If somebody is in it, there is also the grass.', 'Up the hill to listen. Under the hill for the ones we kept.', facing='south')
    lawn(k, 63, 63, 3)
    k.scatter(0, 0, 62, 62, 1, WILD, 0.3, ('grass_block', 'moss_block'))
    for y in range(2, 11):
        k.scatter(4, 4, 58, 58, y, WILD, 0.42, ('grass_block', 'moss_block'))
    return finish(k)


def draw(c):
    orangery(c)
    moon_bridge(c)
    bandstand(c)
