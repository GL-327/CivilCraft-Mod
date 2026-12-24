"""Places that were not there before: the Weigh House, the Sample Shelf, Proof Row and the Held Door.

Each is one thing somebody did about the copies and then left standing: MFLUX weighed them, the records kept a piece of every kind, the printers ran one house
through three times and a Division held a door.
"""

import math

from craft import boxes
from places_world import Works


# the Weigh House

MID, ARM, PIVOT, TILT = 25, 17, 30, 5.5
HEAVY, LIGHT = MID - ARM, MID + ARM
BRICK = 'bricks'
BRASS = {'yellow_terracotta': 5, 'honeycomb_block': 2}
# The cottage and its copy. Everything is where it was, only fainter.
TRUE = {'wall': 'calcite', 'post': 'dark_oak_log', 'beam': 'stripped_dark_oak_log', 'foot': {'cobblestone': 3, 'stone_bricks': 1}, 'roof': 'bamboo_mosaic_stairs', 'edge': 'dark_oak_stairs',
        'end': 'calcite', 'door': 'warped_door', 'floor': 'spruce_planks', 'wood': 'spruce', 'turf': 'grass_block', 'fence': 'oak_fence', 'log': 'oak_log', 'leaf': 'oak_leaves[persistent=true]',
        'fruit': 'red_concrete', 'bed': 'red', 'path': 'packed_mud', 'glass': 'glass_pane', 'shut': 'warped_trapdoor', 'stack': 'bricks', 'flowers': ('poppy', 'cornflower', 'oxeye_daisy', 'dandelion', 'allium')}
FAINT = {'wall': 'white_concrete', 'post': 'pale_oak_log', 'beam': 'stripped_pale_oak_log', 'foot': 'diorite', 'roof': 'pale_oak_stairs', 'edge': 'smooth_quartz_stairs',
         'end': 'white_concrete', 'door': 'pale_oak_door', 'floor': 'pale_oak_planks', 'wood': 'pale_oak', 'turf': 'pale_moss_block', 'fence': 'pale_oak_fence', 'log': 'pale_oak_log',
         'leaf': 'pale_oak_leaves[persistent=true]', 'fruit': 'light_gray_concrete', 'bed': 'white', 'path': 'calcite', 'glass': 'white_stained_glass_pane', 'shut': 'pale_oak_trapdoor',
         'stack': 'polished_diorite', 'flowers': ('closed_eyeblossom', 'azure_bluet', 'white_tulip', 'closed_eyeblossom')}


def level(x):
    """The middle line of the beam at x."""
    return PIVOT + (x - MID) * TILT / ARM


def depth(x):
    """Half the depth of the beam at x: deep over the tower, thin at the hooks."""
    return 0.9 + 2.7 * (1 - min(1, abs(x - MID) / 19) ** 1.6)


def weigh_house():
    """A balance as tall as a church with a cottage in one pan and the copy of the cottage in the other."""
    k = Works('weigh_house', (51, 45, 25),
              "LORE: MFLUX wanted to know whether a copy was all there, so it had a balance built that would take a house. It put a cottage in one pan and the copy of the cottage in the other. The copy came "
              "up light. They hung sandbags on it and stood every weight they had in its garden and it stayed up. The records have the two down as one cottage and the difference as rounding. The "
              "clerks upstairs had a glass on the copy's windows all day, in case somebody came out. PURPOSE: a landmark that reads as a pair of scales from a long way off. The weighing floor is open on "
              "all sides, the office and the bearing are up the tower, the beam can be walked inside from end to end and a ladder goes down from its high end through the roof of the copy, where "
              "the chest is.")
    k.ways_in((25, 1, 0), (25, 1, 24), (17, 1, 24), (50, 1, 12))
    weigh_ground(k)
    weigh_hall(k)
    weigh_tower(k)
    weigh_beam(k)
    for x, y, kind in ((HEAVY, 1, TRUE), (LIGHT, 12, FAINT)):
        weigh_pan(k, x, y, kind)
        weigh_cottage(k, x, y, kind)
        weigh_garden(k, x, y, kind)
    weigh_inside(k)
    weigh_yard(k)
    return k


def weigh_ground(k):
    """Paving round the hall, a track in from both sides and the round bare place the light pan used to lie on."""
    for x in range(51):
        for z in range(25):
            hall = max(17 - x, x - 33, 3 - z, z - 21, 0)
            track = abs(x - 25 - 1.2 * math.sin(z * 0.5)) < 2.6
            pan = math.hypot(x - LIGHT, z - 12)
            if hall < 1.2 + 0.8 * k.noise(x, z, 0.8, 2) or track and k.rng.random() < 0.85:
                k.set(x, 0, z, {'cobblestone': 4, 'stone_bricks': 2, 'andesite': 2, 'gravel': 2})
            elif 6.6 < pan < 8.3 and k.rng.random() < 0.8:
                k.set(x, 0, z, {'cobblestone': 2, 'gravel': 2, 'coarse_dirt': 1})
            elif pan <= 6.6:
                k.set(x, 0, z, {'packed_mud': 4, 'coarse_dirt': 2} if pan < 6 - k.noise(x, z, 0.7, 4) else 'coarse_dirt')
            elif math.hypot(x - HEAVY, z - 12) < 9.6 + 0.8 * k.noise(x, z, 0.9, 5):
                k.set(x, 0, z, {'coarse_dirt': 3, 'cobblestone': 1, 'gravel': 1})
    return k


def weigh_hall(k):
    """The weighing floor, open to the street on every side, and the office over it."""
    x0, z0, x1, z1 = 19, 5, 31, 19
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            k.set(x, 0, z, 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
    k.ring(x0, 1, z0, x1, 12, z1, BRICK).air(x0 + 1, 1, z0 + 1, x1 - 1, 16, z1 - 1)
    k.ring(x0, 1, z0, x1, 1, z1, 'stone_bricks')
    # White stone: the corners by turns, the band between the floors and the cornice.
    for x, sx in ((x0, -1), (x1, 1)):
        for z, sz in ((z0, -1), (z1, 1)):
            for y in range(1, 13):
                k.set(x, y, z, 'calcite')
                if y % 2:
                    k.set(x - sx, y, z, 'calcite').set(x, y, z - sz, 'calcite')
    k.ring(x0 - 1, 7, z0 - 1, x1 + 1, 7, z1 + 1, 'smooth_quartz_slab[type=top]').ring(x0, 7, z0, x1, 7, z1, 'calcite')
    k.fill(x0 + 1, 7, z0 + 1, x1 - 1, 7, z1 - 1, 'spruce_planks')
    for z in range(z0 + 1, z1, 3):
        k.fill(x0 + 1, 6, z, x1 - 1, 6, z, 'stripped_spruce_log[axis=x]')
    for x, z, out, w, h in ((25, z0, 'north', 5, 5), (25, z1, 'south', 5, 5), (x1, 12, 'east', 3, 4)):
        k.arch(x, 1, z, out, w, h, trim='calcite', stairs='smooth_quartz_stairs', key='chiseled_quartz_block')
    for x in (21, 29):
        for z, out in ((z0, 'north'), (z1, 'south')):
            k.window(x, 2, z, out, 1, 3, 'iron_bars', sill='smooth_quartz_slab[type=top]', lintel='smooth_quartz_slab[type=bottom]')
    # Upstairs: tall windows with shutters, the widest ones toward the two pans.
    for x in (22, 25, 28):
        for z, out in ((z0, 'north'), (z1, 'south')):
            k.window(x, 9, z, out, 1, 3, sill='smooth_quartz_slab[type=top]', lintel='smooth_quartz_slab[type=bottom]', shutters='mangrove_trapdoor' if x != 25 else None)
    for z in (8, 12, 16):
        for x, out in ((x0, 'west'), (x1, 'east')):
            k.window(x, 9, z, out, 3 if z == 12 else 1, 3, sill='smooth_quartz_slab[type=top]', lintel='smooth_quartz_slab[type=bottom]')
    for z in (8, 12, 16):
        k.window(x0, 3, z, 'west', 1, 2, 'iron_bars', sill='smooth_quartz_slab[type=top]', lintel='smooth_quartz_slab[type=bottom]')
    # The roof and a stepped gable to each street.
    k.hip(x0, z0, x1, z1, 13, 'deepslate_tile_stairs', stop=4, cap='deepslate_tiles', end='calcite')
    for z, dz in ((z0, 1), (z1, -1)):
        for i in range(-4, 5):
            top = {0: 20, 1: 19, 2: 17, 3: 15, 4: 13}[abs(i)]
            k.fill(25 + i, 13, z, 25 + i, top, z, BRICK if abs(i) < 4 else 'calcite')
            if abs(i) < 4:
                k.set(25 + i, top + 1, z, 'smooth_quartz_slab[type=bottom]')
            for d in range(1, 5):
                h = 17 - abs(i)
                if abs(i) < 4:
                    k.set(25 + i, h + 1, z + dz * d, 'deepslate_tiles' if not i else 'deepslate_tile_stairs[facing=%s]' % ('east' if i < 0 else 'west')).air(25 + i, 13, z + dz * d, 25 + i, h, z + dz * d)
        k.set(25, 15, z, 'white_stained_glass').set(25, 16, z, 'white_stained_glass').set(24, 15, z, 'calcite').set(26, 15, z, 'calcite').set(24, 16, z, 'calcite').set(26, 16, z, 'calcite').set(25, 14, z, 'calcite').set(25, 17, z, 'calcite')
    return k


def weigh_tower(k):
    """The tower the beam turns in: a stair round an open shaft with a plumb line in it and a gauge on both faces."""
    x0, z0, x1, z1 = MID - 3, 9, MID + 3, 15
    feet, top = PIVOT - 1, PIVOT + 4
    k.ring(x0, 13, z0, x1, top, z1, BRICK).air(x0 + 1, 13, z0 + 1, x1 - 1, top, z1 - 1)
    for x in (x0, x1):
        for z in (z0, z1):
            k.fill(x, 14, z, x, top, z, 'calcite')
    for y in (18, 24):
        k.ring(x0 - 1, y, z0 - 1, x1 + 1, y, z1 + 1, 'smooth_quartz_slab[type=top]').ring(x0, y, z0, x1, y, z1, 'calcite')
    for x, out in ((x0, 'west'), (x1, 'east')):
        k.window(x, 20, 12, out, 1, 3, sill='smooth_quartz_slab[type=top]', lintel='smooth_quartz_slab[type=bottom]')
    k.window(MID, 20, z0, 'north', 1, 3, sill='smooth_quartz_slab[type=top]').window(MID, 20, z1, 'south', 1, 3, sill='smooth_quartz_slab[type=top]')
    # Three steps to a side and a landing in every corner, seven sides in all.
    corners = [(x0 + 1, z1 - 1), (x0 + 1, z0 + 1), (x1 - 1, z0 + 1), (x1 - 1, z1 - 1)]
    ways = ('north', 'east', 'south', 'west')
    y = 8
    for side in range(1, 8):
        cx, cz = corners[side % 4]
        dx, dz = k.way(ways[side % 4], 1)
        ix, iz = k.way(ways[(side + 1) % 4], 1)
        for i in range(1, 4):
            k.fill(cx + dx * i + ix, max(8, y + i - 1), cz + dz * i + iz, cx + dx * i + ix, y + i + (i < 3), cz + dz * i + iz, 'spruce_fence')
            k.set(cx + dx * i, y + i - 1, cz + dz * i, 'spruce_stairs[facing=%s]' % ways[side % 4])
            if y + i > 9:
                k.set(cx + dx * i, y + i - 2, cz + dz * i, 'spruce_stairs[facing=%s,half=top]' % ways[(side + 2) % 4])
        y += 3
        cx, cz = corners[(side + 1) % 4]
        k.set(cx, y - 1, cz, 'spruce_planks')
        for j in range(8, y - 1 if side < 5 else 8):
            k.soft(cx, j, cz, 'spruce_fence')
        if side in (3, 5, 6):
            k.set(cx, y - 2, cz, 'lantern[hanging=true]')
    k.air(MID - 1, 7, 11, MID + 1, 7, 13)
    k.fill(MID, 6, 12, MID, feet - 2, 12, 'waxed_copper_chain[axis=y]').ball(MID, 4.6, 12, 1.2, 'yellow_terracotta').set(MID, 3, 12, 'waxed_cut_copper').set(MID, 2, 12, 'waxed_lightning_rod[facing=down]')
    # Four posts and a frame carry the tower upstairs, four stone piers below.
    for x in (x0, x1):
        for z in (z0, z1):
            k.fill(x, 8, z, x, 11, z, 'stripped_spruce_log[axis=y]').fill(x, 1, z, x, 5, z, 'polished_andesite').set(x, 1, z, 'chiseled_stone_bricks').set(x, 5, z, 'chiseled_stone_bricks')
        k.fill(x, 12, z0, x, 12, z1, 'stripped_spruce_log[axis=z]')
    for z in (z0, z1):
        k.fill(x0 + 1, 12, z, x1 - 1, 12, z, 'stripped_spruce_log[axis=x]')
    # The bearing. The walls stand aside for the beam and the floor is one with the walk inside it.
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if not (z == z1 - 1 and x > x0 + 1):
                k.set(x, feet - 1, z, 'spruce_planks')
    for x in (x0, x1):
        k.air(x, feet, z0 + 1, x, feet + 4, z1 - 1)
        k.set(x, feet + 4, z0 + 1, 'smooth_quartz_stairs[facing=north,half=top]').set(x, feet + 4, z1 - 1, 'smooth_quartz_stairs[facing=south,half=top]')
    for z, out in ((z0, 'north'), (z1, 'south')):
        face, front = z + (-1 if out == 'north' else 1), z + (-2 if out == 'north' else 2)
        # The gauge sits on the end of the axle. The red mark is where the needle would stand if the two weighed the same.
        for x in range(MID - 6, MID + 7):
            for y in range(PIVOT - 6, PIVOT + 7):
                r = math.hypot(x - MID, PIVOT - y)
                if r < 4.6:
                    k.set(x, y, face, 'white_concrete')
                elif r < 5.7:
                    k.set(x, y, face, 'waxed_cut_copper')
        for deg in range(-90, 91, 30):
            k.set(MID + round(4.1 * math.sin(math.radians(deg))), PIVOT - round(4.1 * math.cos(math.radians(deg))), face, 'red_concrete' if not deg else 'black_concrete')
        for deg in range(0, 360, 45):
            k.set(MID + round(5.1 * math.sin(math.radians(deg))), PIVOT - round(5.1 * math.cos(math.radians(deg))), face, 'waxed_copper_bulb[lit=true]')
        for j in range(-2, 6):
            k.set(MID + round(j * 0.42), PIVOT - j, front, 'polished_blackstone')
        k.set(MID, PIVOT, front, 'waxed_cut_copper')
    k.ring(x0 - 1, top, z0 - 1, x1 + 1, top, z1 + 1, 'smooth_quartz_slab[type=top]')
    for i in range(5):
        y, r = top + 1 + 2 * i, 4 - i
        k.ring(MID - r, y, 12 - r, MID + r, y, 12 + r, 'deepslate_tiles')
        for j in range(-r, r + 1):
            for x, z, d in ((MID + j, 12 - r, 'south'), (MID + j, 12 + r, 'north'), (MID - r, 12 + j, 'east'), (MID + r, 12 + j, 'west')):
                k.set(x, y + 1, z, 'deepslate_tile_stairs[facing=%s]' % d if r else 'waxed_lightning_rod')
    return k


def last_top(k, x, z):
    """The highest block of a column."""
    return next(y for y in range(k.size[1] - 1, -1, -1) if not k.empty(x, y, z))


def weigh_beam(k):
    """Two plates of brass with a walk between them, and a frame on a hook at each end."""
    x0, x1 = MID - 3, MID + 3
    last = {}
    for x in range(MID - 20, MID + 21):
        if x0 < x < x1:
            continue
        up, low = level(x) + depth(x), level(x) - depth(x)
        for z in (10, 14):
            for name, y in (('up', up), ('low', low)):
                y = round(y)
                a = last.get((name, z), y) if x != x1 else y
                k.fill(x, min(a, y) if abs(a - y) > 1 else y, z, x, max(a, y) if abs(a - y) > 1 else y, z, BRASS)
                last[(name, z)] = y
            a, b = round(low), round(up)
            for y in range(a + 1, b):
                post = (x - MID) % 4 == 0
                k.set(x, y, z, 'waxed_cut_copper' if post else 'waxed_exposed_copper_bars' if y <= level(x) + 1.4 else 'air')
    for x in (MID - 20, MID + 20):
        k.ball(x, level(x), 12, 2.3, 'yellow_terracotta')
        k.fill(x, round(level(x)), 9, x, round(level(x)), 15, 'waxed_cut_copper')
    for x in range(MID - 16, MID + 17, 4):
        if abs(x - MID) > 3:
            for z in (10, 14):
                k.set(x, last_top(k, x, z) + 1, z, 'lantern')
    # The walk, half a step at a time.
    for way in (-1, 1):
        cells = [(MID + way * i, round((level(MID + way * i) - 1) * 2) / 2, 11) for i in range(3, 19)]
        for x, at, _ in cells:
            y = math.ceil(at) - 1
            for z in (11, 12, 13):
                k.air(x, y + 1, z, x, y + 3, z).set(x, y, z, 'spruce_slab[type=%s]' % ('top' if at == int(at) else 'bottom'))
        end = MID + way * 19
        y = math.ceil(level(end) - 1.2)
        k.fill(end, y, 11, end, y + 1, 13, 'waxed_cut_copper')
    return k


def weigh_pan(k, cx, y, kind):
    """A dish on four chains. The rim stands a hand high so nothing rolls off."""
    for j, r in ((0, 6), (-1, 6.2), (-2, 4.2), (-3, 1.8)):
        if y + j >= 0:
            k.disc(cx, y + j, 12, r, BRASS if j else 'dirt')
    for x in range(cx - 8, cx + 9):
        for z in range(4, 21):
            r = math.hypot(x - cx, z - 12)
            if 6.55 < r <= 7.6:
                k.set(x, y, z, BRASS).set(x, y + 1, z, 'waxed_cut_copper_slab[type=bottom]')
            elif r <= 6.55:
                k.set(x, y, z, kind['turf'])
    # The frame under the hook, and the chains from the rim to its corners.
    hook = round(level(cx) - depth(cx)) - 1
    frame = hook - 5
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.beam((cx + sx * 5, y + 1, 12 + sz * 5), (cx + sx * 3, frame, 12 + sz * 3), ['gray_concrete', 'light_gray_concrete'], 2)
            k.beam((cx + sx * 3, frame, 12 + sz * 3), (cx, hook, 12), 'gray_concrete')
    k.ring(cx - 3, frame, 9, cx + 3, frame, 15, 'yellow_terracotta')
    for sx in (-3, 3):
        for sz in (-3, 3):
            k.set(cx + sx, frame, 12 + sz, 'honeycomb_block')
    k.fill(cx, hook - 1, 12, cx, hook + 1, 12, 'polished_blackstone')
    return k


def weigh_cottage(k, cx, y, kind):
    """Nine by seven, one room and a loft. The copy has its stack on the wrong end."""
    faint = kind is FAINT
    x0, x1, z0, z1 = cx - 4, cx + 4, 9, 15
    k.fill(x0, y, z0, x1, y, z1, kind['floor'])
    k.ring(x0, y + 1, z0, x1, y + 4, z1, kind['wall']).air(x0 + 1, y + 1, z0 + 1, x1 - 1, y + 4, z1 - 1)
    k.ring(x0, y + 1, z0, x1, y + 1, z1, kind['foot'])
    top = k.gable(x0, z0, x1, z1, y + 5, kind['roof'], kind['end'], axis='x', steep=True, trim=kind['edge'])
    for x in (x0, x1):
        for z in (z0, z1):
            k.fill(x, y + 1, z, x, y + 4, z, kind['post'] + '[axis=y]')
        k.fill(x, y + 5, z0, x, y + 5, z1, kind['beam'] + '[axis=z]').fill(x, y + 6, 12, x, y + 11, 12, kind['post'] + '[axis=y]')
        k.window(x, y + 7, 11, 'west' if x == x0 else 'east', 1, 2, kind['glass']).window(x, y + 7, 13, 'west' if x == x0 else 'east', 1, 2, kind['glass'])
    for z in (z0, z1):
        k.fill(x0 + 1, y + 4, z, x1 - 1, y + 4, z, kind['beam'] + '[axis=x]')
    k.fill(x0 + 1, y + 5, z0 + 1, x1 - 1, y + 5, z1 - 1, kind['floor'])
    k.door(cx, y + 1, z1, 'south', kind['door'])
    for x in (cx - 2, cx + 2):
        k.window(x, y + 2, z1, 'south', 1, 2, kind['glass'], shutters=kind['shut'], box=kind['flowers'][x % 3])
        k.window(x, y + 2, z0, 'north', 1, 2, kind['glass'])
    # The stack, on the hearth's side in one and on the other side in the other.
    s = 1 if faint else -1
    sx = cx + s * 5
    k.fill(sx, y + 1, 11, sx, y + 7, 13, kind['stack']).fill(sx, y + 8, 12, sx, y + 15, 12, kind['stack']).set(sx, y + 8, 11, kind['stack']).set(sx, y + 8, 13, kind['stack'])
    if not faint:
        k.set(sx, y + 16, 12, 'campfire[lit=true]')
    # The hearth is on the west wall in both.
    k.fill(x0 + 1, y + 1, 11, x0 + 1, y + 3, 13, kind['stack']).air(x0 + 1, y + 1, 12, x0 + 1, y + 2, 12).set(x0 + 1, y + 1, 12, 'campfire[lit=%s]' % str(not faint).lower())
    k.set(cx + 1, y + 1, 11, kind['wood'] + '_slab[type=top]').set(cx, y + 1, 11, kind['wood'] + '_slab[type=top]').chair(cx - 1, y + 1, 11, 'east', kind['wood'] + '_stairs').chair(cx + 2, y + 1, 11, 'west', kind['wood'] + '_stairs')
    k.set(cx, y + 2, 11, 'white_candle[candles=1,lit=%s]' % str(not faint).lower())
    if not faint:
        k.set(cx + 1, y + 2, 11, 'potted_poppy').set(x0 + 1, y + 4, 12, 'decorated_pot').set(cx - 2, y + 1, 10, 'barrel[facing=up]').set(cx - 2, y + 2, 10, 'cake')
    # Up to the loft along the east wall.
    k.ladder(x1 - 1, z0 + 1, y + 1, y + 5, 'south')
    k.bed(cx - 2, y + 6, 13, 'west', kind['bed'])
    if not faint:
        k.bed(cx - 2, y + 6, 11, 'west', 'yellow').set(cx + 3, y + 6, 14, 'chest[facing=north]').rug(cx - 1, 11, cx + 1, 13, y + 6, 'red', 'orange')
    return k, top


def weigh_garden(k, cx, y, kind):
    """What grows round the house. In the copy the same things grow in the same places."""
    faint = kind is FAINT
    for x in range(cx - 8, cx + 9):
        for z in range(4, 21):
            r = math.hypot(x - cx, z - 12)
            if 6.55 < r <= 7.6 and not (x in (cx - 1, cx, cx + 1) and z > 12) and k.empty(x, y + 2, z):
                k.set(x, y + 1, z, kind['fence'] if not faint else 'waxed_exposed_copper_bars')
    for z in range(16, 20):
        k.set(cx, y, z, kind['path']).set(cx, y + 1, z, 'air')
    if faint:
        k.set(cx - 1, y + 1, 19, kind['fence']).set(cx + 1, y + 1, 19, kind['fence']).set(cx, y + 1, 19, 'pale_oak_fence_gate[facing=south]')
    else:
        k.set(cx - 1, y + 1, 19, kind['fence']).set(cx + 1, y + 1, 19, kind['fence']).set(cx, y, 20, 'cobblestone_stairs[facing=north]').set(cx, 0, 20, 'cobblestone')
    # A tree by the north west corner, a bed of flowers under each window and a line for the washing.
    k.fill(cx - 5, y + 1, 7, cx - 5, y + 4, 7, kind['log'] + '[axis=y]').ball(cx - 5, y + 6, 7, 2.3, kind['leaf'], rough=0.3)
    k.set(cx - 5, y + 5, 9, kind['fruit']).set(cx - 6, y + 4, 8, kind['fruit'])
    for x, z in ((cx - 3, 17), (cx - 2, 17), (cx + 2, 17), (cx + 3, 17), (cx - 2, 16), (cx + 4, 17), (cx - 4, 17), (cx + 3, 7), (cx + 1, 7)):
        k.soft(x, y + 1, z, k.rng.choice(kind['flowers']))
    return k


def weigh_inside(k):
    """The weighing floor, the office over it, the bearing and the way down through the roof of the copy."""
    # A stair along the west wall, and a brass star in the paving under the plumb line.
    k.flight(20, 1, 17, 'north', 7, 1, 'spruce_stairs', under='spruce_planks')
    k.fill(21, 8, 11, 21, 8, 16, 'spruce_fence').set(20, 8, 16, 'spruce_fence').set(20, 8, 17, 'air')
    for x, z in ((25, 12), (24, 12), (26, 12), (25, 11), (25, 13)):
        k.set(x, 0, z, 'waxed_cut_copper')
    k.set(23, 0, 12, 'yellow_terracotta').set(27, 0, 12, 'yellow_terracotta').set(25, 0, 10, 'yellow_terracotta').set(25, 0, 14, 'yellow_terracotta')
    # The small scale for small things, sacks, and the weights that go on it.
    k.fill(29, 4, 8, 29, 5, 8, 'waxed_copper_chain[axis=y]').set(28, 4, 8, 'spruce_fence').set(30, 4, 8, 'spruce_fence').set(28, 3, 8, 'waxed_copper_chain[axis=y]').set(30, 3, 8, 'waxed_copper_chain[axis=y]')
    k.set(28, 2, 8, 'waxed_cut_copper_slab[type=bottom]').set(30, 2, 8, 'waxed_cut_copper_slab[type=bottom]').set(29, 4, 8, 'spruce_fence')
    for x, z, b in ((21, 7, 'white_wool'), (22, 7, 'brown_wool'), (21, 8, 'brown_wool'), (30, 17, 'barrel[facing=up]'), (29, 17, 'white_wool'), (30, 16, 'white_wool')):
        k.set(x, 1, z, b)
    k.set(21, 2, 7, 'brown_wool').set(30, 2, 17, 'barrel[facing=north]')
    k.bench(22, 1, 17, 'north', 1).bench(28, 1, 17, 'north', 1)
    k.pendant(22, 5, 9, 'lantern[hanging=true]').pendant(28, 5, 15, 'lantern[hanging=true]')
    # Two clerks with their backs to the stair, ledgers behind them and a stove.
    k.desk(24, 8, 17, 'north', 3, 'spruce', ('candle[candles=2,lit=true]', 'white_carpet', 'white_carpet')).desk(28, 8, 17, 'north', 3, 'spruce', ('white_carpet', 'white_carpet', 'candle[candles=1,lit=true]'))
    k.shelves(24, 8, 7, 'south', 1, 3, 0).shelves(27, 8, 6, 'south', 1, 3, 0).shelves(23, 8, 6, 'south', 1, 4, 0).shelves(24, 8, 6, 'south', 1, 4, 0).shelves(26, 8, 6, 'south', 1, 4, 0)
    k.stove(20, 8, 6, 'south', 5, 'smoker').set(24, 8, 7, 'air').set(24, 9, 7, 'air').set(24, 10, 7, 'air').set(20, 8, 8, 'barrel[facing=up]')
    # The glass on the copy's windows, a chair, and a cot for whoever had the night.
    k.set(30, 8, 12, 'spruce_fence').set(30, 9, 12, 'waxed_lightning_rod[facing=east]').chair(29, 8, 12, 'east').set(30, 8, 13, 'lectern[facing=west]').set(30, 8, 11, 'spruce_slab[type=top]').set(30, 9, 11, 'flower_pot')
    k.bed(30, 8, 9, 'north', 'brown').set(29, 8, 7, 'spruce_trapdoor[facing=south,half=top]')
    k.pendant(21, 12, 14, 'lantern[hanging=true]').pendant(29, 12, 14, 'lantern[hanging=true]').pendant(28, 12, 8, 'lantern[hanging=true]')
    # The bearing: grease, a hammer and the lamp somebody forgot to put out.
    y = PIVOT - 1
    k.set(23, y, 10, 'cauldron').set(27, y, 10, 'barrel[facing=up]').set(27, y + 1, 10, 'lantern')
    for z in (9, 15):
        k.fill(24, PIVOT, z, 26, PIVOT, z, 'waxed_cut_copper').fill(25, PIVOT - 1, z, 25, PIVOT + 1, z, 'waxed_cut_copper')
    # The high end. The pole goes down through the thatch and so does everybody else.
    k.fill(LIGHT, 18, 12, LIGHT, 32, 12, 'stripped_spruce_log[axis=y]')
    k.ladder(LIGHT, 13, 18, 34, 'south')
    # What is at the end of it, and a barrel in the loft of the other.
    k.loot(LIGHT + 3, 13, 14, 'west', 'copy')
    k.loot(HEAVY + 3, 7, 14, 'west', 'cottage', 'barrel')
    return k


def weight(k, x, y, z, n):
    """An iron weight with a knob, n blocks across."""
    k.fill(x, y, z, x + n - 1, y + n - 1, z + n - 1, 'polished_deepslate')
    if n > 2:
        for i in (0, n - 1):
            for j in (0, n - 1):
                k.set(x + i, y + n - 1, z + j, 'polished_deepslate_slab[type=bottom]')
    k.set(x + n // 2, y + n, z + n // 2, 'polished_deepslate_wall')
    return k


def weigh_yard(k):
    """Under the light pan: the weights still to go up, the sandbags that did not help and the next things to be weighed, two of each."""
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        x, z = LIGHT + round(7.2 * math.cos(a)), 12 + round(7.2 * math.sin(a))
        top = next((y for y in range(14, 8, -1) if not k.empty(x, y, z)), None)
        if top:
            while not k.empty(x, top, z):
                top -= 1
            n = 1 + i % 3
            k.fill(x, top - n + 1, z, x, top, z, 'iron_chain[axis=y]').fill(x, top - n - 1, z, x, top - n, z, 'brown_wool' if i % 4 else 'white_wool')
    weight(k, 39, 13, 17, 1)
    weight(k, 45, 13, 17, 1)
    weight(k, 44, 13, 17, 1)
    weight(k, 41, 13, 6, 2)
    for x, z, n in ((39, 10, 4), (44, 9, 3), (45, 14, 2), (42, 15, 2), (40, 16, 1)):
        weight(k, x, 1, z, n)
    # Two of each, one of them fainter.
    for i, (a, b) in enumerate((('spruce_stairs[facing=north]', 'pale_oak_stairs[facing=north]'), ('barrel[facing=up]', 'stripped_pale_oak_log[axis=y]'), ('potted_red_tulip', 'potted_white_tulip'),
                                ('hay_block', 'white_wool'))):
        x = 33 + i * 4
        for j, block in enumerate((a, b)):
            k.set(x + j, 0, 21, 'stone_bricks').set(x + j, 1, 21, 'smooth_stone_slab[type=bottom]' if 'potted' in block else block)
            if 'potted' in block:
                k.set(x + j, 1, 21, 'smooth_stone').set(x + j, 2, 21, block)
    return k


# the Sample Shelf

BAYS, POSTS, BACKED = (9, 25, 41), (1, 17, 33, 49), 10
LOW, HIGH, TOP = 3, 20, 37
WOOD, EDGE = {'dark_oak_planks': 1}, 'stripped_dark_oak_log[axis=x]'
FROST = 'white_stained_glass'
CORK = {'stripped_jungle_wood[axis=y]': 3, 'stripped_jungle_log[axis=y]': 1}
# The colour on the card under each jar, by the middle of its bay and the board it stands on.
CARDS = {(9, 3): 'black_concrete', (25, 3): 'blue_concrete', (41, 3): 'orange_concrete', (9, 20): 'yellow_concrete', (25, 20): 'light_blue_concrete', (41, 20): 'green_concrete'}
# The outline of a jar from its foot to its lip: the radius at each height.
JAR = (6, 6, 6, 6, 6, 6, 6, 6, 6, 5.6, 4.7, 3.5, 3.5)


def sample_shelf():
    """A shelf of jars the size of houses, a piece of a different world in each."""
    k = Works('sample_shelf', (51, 45, 41),
              "LORE: the records file a sample of everything. Somewhere in the filing a unit of measure went missing, so these came through at the size they were written down: a night, a piece of sea with "
              "its ship, a desert, some weather and a wood that did not fit. The sixth was a winter. Somebody was bringing it down the ladder. PURPOSE: a landmark that is a shelf of jars from as far as it can "
              "be seen, by day and lit by night. ROUTES: three steps up to the lower board and into the night and the desert, a flight between two jars to the deck of the ship in the sea. The ladder that leans "
              "on it goes up to the second board, into the weather and into the wood, whose trunk has rungs up to a room in its crown with the best chest. The jar that fell is walked into through its neck "
              "or its broken side and has a cabin in it. SCALE: 51x45x41, a jar 13 across and 13 high.")
    k.ways_in((25, 1, 40), (17, 1, 40), (0, 1, 30), (50, 1, 22))
    shelf_ground(k)
    shelf_frame(k)
    jar(k, BAYS[0], LOW, 'gray_stained_glass', 'pearlescent_froglight', stars=True)
    jar_night(k, BAYS[0], LOW)
    jar(k, BAYS[1], LOW, FROST, 'sea_lantern')
    jar_sea(k, BAYS[1], LOW)
    jar(k, BAYS[2], LOW, FROST, 'ochre_froglight')
    jar_desert(k, BAYS[2], LOW)
    jar(k, BAYS[0], HIGH, FROST, 'pearlescent_froglight')
    jar_weather(k, BAYS[0], HIGH)
    jar(k, BAYS[2], HIGH, FROST, 'verdant_froglight', cork=False)
    jar_wood(k, BAYS[2], HIGH)
    shelf_gap(k)
    shelf_ladder(k)
    shelf_winter(k)
    shelf_clerk(k)
    return k


def shelf_ground(k):
    """A path to the steps, bare earth along the foot of the shelf and a trodden ring round the ladder."""
    for x in range(51):
        for z in range(41):
            n = k.noise(x, z, 0.5, 7)
            way = min(math.hypot((x - 31) / 2.6, max(0, 24 - z, z - 40) / 2), abs(x - 31 + 5 * max(0, z - 26) / 14) / 2.4 if z > 22 else 9)
            if z < 23 and 0.6 < 2.2 - max(0, 1 - x, x - 49, 1 - z, z - 21) + n * 0.9 or way < 1 + 0.25 * n or math.hypot(x - 17, z - 39) < 4.6 + n:
                k.set(x, 0, z, k.soil(x, z, 3) if way >= 1 or k.rng.random() < 0.3 else {'coarse_dirt': 3, 'packed_mud': 3, 'gravel': 2})
    return k


def shelf_frame(k):
    """Four posts to the front and four to the back, two boards, and a rail round the top with nothing on it."""
    for x in POSTS:
        for z in (2, 19):
            k.fill(x, 0, z, x, TOP - 2, z + 1, 'dark_oak_log[axis=y]').set(x, TOP - 1, z + (z > 2), 'dark_oak_slab[type=bottom]')
            k.fill(x - 1, 0, z - 1, x + 1, 0, z + 2, 'polished_blackstone_bricks').fill(x - (x > 1), 1, z, x + (x < 49), 1, z + 1, 'dark_oak_wood[axis=y]')
        for y in (10, 27, TOP - 3):
            k.fill(x, y, 4, x, y, 18, 'stripped_dark_oak_log[axis=z]')
    for z in (2, 20):
        k.fill(1, TOP - 3, z, 49, TOP - 3, z, EDGE)
        for cx in BAYS:
            for x in (cx - 4, cx, cx + 4):
                k.set(x, TOP - 3, z, 'ochre_froglight[axis=x]')
        for x in POSTS:
            k.set(x, TOP - 3, z, 'dark_oak_log[axis=y]')
    for y in (LOW - 2, HIGH - 2):
        k.fill(1, y, 3, 49, y, 19, WOOD).fill(1, y + 1, 2, 49, y + 1, 20, WOOD)
        k.fill(0, y + 1, 21, 50, y + 1, 21, EDGE).fill(0, y + 1, 1, 50, y + 1, 1, EDGE)
        k.fill(0, y + 1, 2, 0, y + 1, 20, 'stripped_dark_oak_log[axis=z]').fill(50, y + 1, 2, 50, y + 1, 20, 'stripped_dark_oak_log[axis=z]')
        for x in range(1, 50):
            k.set(x, y, 20, 'dark_oak_stairs[facing=north,half=top]').set(x, y, 2, 'dark_oak_stairs[facing=south,half=top]')
    # The upper board is lit from below, as the shelves in a shop are.
    for cx in BAYS:
        for x in (cx - 5, cx - 2, cx + 2, cx + 5):
            k.set(x, HIGH - 2, 18, 'ochre_froglight').set(x, HIGH - 2, 3, 'ochre_froglight')
    for y in (10, 27):
        k.fill(1, y, 2, 49, y, 2, 'stripped_dark_oak_log[axis=x]')
    # A brass rail so that nothing rolls off, and a card under every jar.
    for y in (LOW, HIGH):
        k.fill(1, y, 21, 49, y, 21, 'waxed_copper_bars').fill(1, y, 1, 49, y, 1, 'waxed_copper_bars')
        for x in range(1, 50, 8):
            k.set(x, y, 21, 'waxed_cut_copper').set(x, y, 1, 'waxed_cut_copper')
    for cx in BAYS:
        for y in (LOW - 1, HIGH - 1):
            for i in range(-4, 5):
                k.set(cx + i, y, 21, 'black_concrete' if i in (-1, 0, 2) else 'white_concrete').set(cx + i, y - 1, 21, 'light_gray_concrete' if i in (-1, 0, 1, 2, 3) else 'white_concrete')
            k.fill(cx - 4, y - 1, 21, cx - 3, y, 21, CARDS[(cx, y + 1)])
    return k


def jar(k, cx, y, tint, lamp, stars=False, cork=True):
    """A jar with its foot at y, one block thick all over. Clear in front, frosted behind and lit from the board round its foot."""
    cz = BACKED
    for j, r in enumerate(JAR):
        outer, over = r + 0.35, (JAR[j + 1] if j + 1 < len(JAR) else r) + 0.35
        for x in range(cx - 7, cx + 8):
            for z in range(cz - 7, cz + 8):
                d = math.hypot(x - cx, z - cz)
                if d > outer:
                    continue
                if d > min(outer, over) - 1 or not j:
                    k.set(x, y + j, z, 'sea_lantern' if stars and j > 3 and k.rng.random() < 0.045 else 'glass' if not stars and z > cz and 0 < j < 10 else tint)
                else:
                    k.set(x, y + j, z, 'air')
    k.disc(cx, y + 12, cz, 4.4, tint, inner=3.4)
    for a in range(0, 360, 30):
        k.set(cx + 7 * math.sin(math.radians(a)), y - 1, cz + 7 * math.cos(math.radians(a)), lamp)
    if cork:
        k.disc(cx, y + 11, cz, 2.3, CORK).disc(cx, y + 12, cz, 2.6, CORK).disc(cx, y + 13, cz, 2.8, CORK)
        if not stars:
            k.fill(cx - 1, y + 11, cz - 1, cx + 1, y + 11, cz + 1, 'pearlescent_froglight')
    return k


def hatch(k, cx, y, w=2):
    """A door cut into the front of a jar, one step up from the board, with white edges where the glass was sawn."""
    z = BACKED + 6
    for i in range(-1, w + 1):
        for j in range(1, 5):
            inside = 0 <= i < w and j < 4
            for d in (0, -1):
                if inside:
                    k.set(cx + i, y + j, z + d, 'air')
                elif not k.empty(cx + i, y + j, z + d) and (k.get(cx + i, y + j, z + d) or '').endswith('glass'):
                    k.set(cx + i, y + j, z + d, 'white_stained_glass')
        if 0 <= i < w:
            k.set(cx + i, y, z, 'waxed_cut_copper').set(cx + i, y, z + 1, 'waxed_cut_copper_stairs[facing=north]')
    return k


def within(cx, x, z, j=1):
    """Whether a cell j up from the foot is inside the glass."""
    return math.hypot(x - cx, z - BACKED) < JAR[min(max(j, 0), len(JAR) - 1)] - 0.65


def jar_floor(k, cx, y, height, block, under=None):
    """Ground in a jar up to height(x, z). block may be a function of x, z."""
    for x in range(cx - 6, cx + 7):
        for z in range(BACKED - 6, BACKED + 7):
            if within(cx, x, z):
                top = int(round(height(x, z)))
                for j in range(top + 1):
                    k.set(x, y + j, z, (block(x, z) if callable(block) else block) if j == top or not under else under)
    return k


def jar_night(k, cx, y):
    """One night, town. A street corner with its lamp lit and one window that is still up."""
    jar_floor(k, cx, y, lambda x, z: 1 if z > 12 or z < 8 else 0, lambda x, z: 'polished_blackstone' if z > 12 or z < 8 else 'cobbled_deepslate')
    # A slice of a house, no deeper than its front.
    for x in range(cx - 3, cx + 4):
        k.fill(x, y + 2, 6, x, y + (8 if abs(x - cx) < 3 else 7), 6, {'deepslate_bricks': 4, 'cracked_deepslate_bricks': 1})
    k.fill(cx - 3, y + 5, 7, cx + 3, y + 5, 7, 'deepslate_brick_slab[type=top]')
    k.door(cx + 2, y + 2, 6, 'south', 'dark_oak_door').set(cx + 2, y + 1, 7, 'polished_blackstone')
    for x, yy, lit in ((cx - 1, 3, 0), (cx - 1, 6, 1), (cx + 1, 6, 0)):
        k.fill(x, y + yy, 6, x, y + yy + 1, 6, 'ochre_froglight' if lit else 'black_stained_glass')
    # The lamp and the bench under it.
    k.set(cx - 2, y + 1, 11, 'polished_blackstone').fill(cx - 2, y + 2, 11, cx - 2, y + 5, 11, 'polished_blackstone_wall').set(cx - 2, y + 6, 11, 'ochre_froglight').set(cx - 2, y + 7, 11, 'polished_blackstone_slab[type=bottom]')
    k.bench(cx - 3, y + 2, 13, 'north', 3, 'dark_oak_stairs').set(cx + 3, y + 2, 12, 'air')
    k.fill(cx + 3, y + 2, 7, cx + 3, y + 3, 7, 'dark_oak_leaves[persistent=true]')
    hatch(k, cx + 1, y)
    k.set(cx + 1, y, 14, 'polished_blackstone').set(cx + 2, y, 14, 'polished_blackstone')
    return k


def jar_sea(k, cx, y):
    """Some sea, with the ship that was on it."""
    jar_floor(k, cx, y, lambda x, z: 1 + (k.noise(x, z, 0.8, 8) > 0.35), lambda x, z: 'sandstone' if k.noise(x, z, 0.9, 3) < 0.2 else 'smooth_sandstone', 'sandstone')
    for x in range(cx - 6, cx + 7):
        for z in range(4, 17):
            if within(cx, x, z):
                for j in range(1, 5):
                    if k.empty(x, y + j, z):
                        k.set(x, y + j, z, 'water')
    for x, z, h, b in ((cx - 4, 8, 2, 'tube_coral_block'), (cx - 3, 13, 1, 'fire_coral_block'), (cx + 3, 7, 2, 'brain_coral_block'), (cx + 4, 12, 1, 'horn_coral_block'), (cx, 14, 1, 'bubble_coral_block'), (cx + 1, 6, 1, 'fire_coral_block')):
        for j in range(1, 2 + h):
            if k.get(x, y + j, z) == 'water':
                k.set(x, y + j, z, b)
    for x, z in ((cx - 1, 7), (cx + 2, 13), (cx - 2, 11), (cx + 4, 9)):
        k.set(x, y + 1, z, 'sea_lantern')
    # The ship sails to the right as somebody in front of the shelf sees it.
    for x in range(cx - 4, cx + 6):
        i = x - cx
        half = 1 if -4 <= i <= 2 else 0
        for z in range(10 - half, 11 + half):
            if within(cx, x, z):
                if -3 <= i <= 3:
                    k.set(x, y + 3, z, 'dark_oak_planks' if z == 10 or -2 <= i <= 1 else k.get(x, y + 3, z) or 'water')
                k.set(x, y + 4, z, 'spruce_planks')
                edge = abs(z - 10) == half or i in (-4, 4)
                if edge and -4 <= i <= 4:
                    k.set(x, y + 5, z, 'dark_oak_slab[type=bottom]' if -2 <= i <= 1 else 'dark_oak_planks')
    k.set(cx + 5, y + 5, 10, 'spruce_fence')
    k.fill(cx, y + 5, 10, cx, y + 10, 10, 'stripped_spruce_log[axis=y]')
    for j, back, front in ((7, 4, 4), (8, 4, 3), (9, 3, 2), (10, 2, 1)):
        for i in range(1, back + 1):
            if within(cx, cx - i, 10, j):
                k.set(cx - i, y + j, 10, 'white_wool')
        for i in range(1, front + 1):
            if within(cx, cx + i, 10, j):
                k.set(cx + i, y + j, 10, 'light_gray_wool' if i == 1 else 'white_wool')
    k.set(cx - 1, y + 11, 10, 'red_wool')
    # Steps up between two jars to a hatch over the water line. People board at the stern.
    x = cx - 7
    for i in range(5):
        k.fill(x - 1, y + i, 17 - i, x, y + i, 17 - i, 'spruce_stairs[facing=north]')
        if i:
            k.fill(x - 1, y + i - 1, 17 - i, x, y + i - 1, 17 - i, 'spruce_stairs[facing=south,half=top]')
    k.fill(x - 1, y + 4, 9, x, y + 4, 12, 'spruce_slab[type=top]').fill(x - 1, y, 9, x - 1, y + 3, 9, 'spruce_fence').fill(x - 1, y + 5, 8, x, y + 5, 8, 'spruce_fence').fill(x - 1, y + 4, 8, x, y + 4, 8, 'spruce_slab[type=top]')
    for z in (10, 11):
        k.set(cx - 6, y + 4, z, 'waxed_cut_copper').air(cx - 6, y + 5, z, cx - 5, y + 7, z).set(cx - 5, y + 4, z, 'spruce_planks')
    k.air(cx - 4, y + 5, 10, cx - 4, y + 6, 11)
    k.set(cx - 4, y + 5, 9, 'lantern').loot(cx + 2, y + 5, 10, 'west', 'ship', 'barrel')
    return k


def jar_desert(k, cx, y):
    """Some desert. The sun was entered separately."""
    layers = ('red_sandstone', 'orange_terracotta', 'smooth_red_sandstone', 'white_terracotta', 'orange_terracotta', 'red_terracotta', 'smooth_red_sandstone')
    jar_floor(k, cx, y, lambda x, z: 1 + (z < 9) + (z < 7 and abs(x - cx) > 1) + 0.6 * k.noise(x, z, 0.7, 9), lambda x, z: 'smooth_red_sandstone', 'red_sandstone')
    # An arch of the banded rock.
    for x in range(cx - 5, cx + 6):
        for j in range(1, 9):
            for z in (7, 8):
                i = x - cx
                d = math.hypot(i / 1.0, (j - 1) / 1.35)
                if within(cx, x, z, j) and (3.1 < d < 5.2 if j < 8 else abs(i) < 4) and j < 9 - (z == 8 and abs(i) < 2):
                    k.set(x, y + j, z, layers[(j + (i > 0)) % 7])
    k.fill(cx + 2, y + 1, 12, cx + 2, y + 1, 12, 'red_sand').fill(cx + 2, y + 2, 12, cx + 2, y + 4, 12, 'cactus').set(cx - 4, y + 1, 12, 'red_sand').set(cx - 4, y + 2, 12, 'dead_bush')
    # Ribs of whatever walked here.
    for x, z in ((cx - 2, 13), (cx, 14)):
        k.set(x, y + 1, z, 'smooth_red_sandstone')
    for i in range(3):
        k.set(cx - 3 + i, y + 2, 13, 'bone_block[axis=x]')
    k.set(cx - 3, y + 3, 12, 'bone_block[axis=y]')
    # The sun, on its own wire.
    k.fill(cx - 1, y + 5, 10, cx + 1, y + 7, 10, 'ochre_froglight').fill(cx, y + 8, 10, cx, y + 10, 10, 'iron_chain[axis=y]')
    hatch(k, cx - 1, y)
    k.set(cx - 1, y, 14, 'smooth_red_sandstone').set(cx, y, 14, 'smooth_red_sandstone')
    k.air(cx - 1, y + 2, 13, cx, y + 3, 14).air(cx - 1, y + 1, 14, cx, y + 1, 15)
    return k


def jar_weather(k, cx, y):
    """Weather, one. Somebody left an umbrella up in it."""
    jar_floor(k, cx, y, lambda x, z: 0.6 + 0.6 * k.noise(x, z, 0.6, 4), lambda x, z: 'grass_block', 'dirt')
    for x, z, r in ((cx - 2, 9, 2.4), (cx + 1, 11, 2.8), (cx + 2, 8, 2.2), (cx - 1, 12, 2.0), (cx, 10, 3.0)):
        for i in range(-4, 5):
            for j in range(-2, 4):
                for m in range(-4, 5):
                    if math.sqrt(i * i + (j * 1.5) ** 2 + m * m) < r + 0.8 and within(cx, x + i, z + m, 8 + j):
                        k.set(x + i, y + 8 + j, z + m, 'gray_wool' if j < 0 else 'light_gray_wool' if j == 0 else 'white_wool')
    for _ in range(26):
        x, z = cx + k.rng.randint(-5, 5), BACKED + k.rng.randint(-5, 5)
        if within(cx, x, z) and k.empty(x, y + 5, z):
            top = k.rng.randint(4, 6)
            for j in range(top - k.rng.randint(1, 2), top + 1):
                k.soft(x, y + j, z, 'light_blue_stained_glass_pane')
    # The lightning goes for the tree, there is only the one.
    for dx, j in ((0, 6), (0, 5), (-1, 5), (-1, 4), (-1, 3), (0, 3), (0, 2)):
        k.set(cx + 3 + dx, y + j, 8, 'pearlescent_froglight')
    k.fill(cx + 3, y + 1, 8, cx + 3, y + 1, 8, 'stripped_oak_wood[axis=y]')
    # The umbrella, and the bench under it.
    k.fill(cx - 2, y + 1, 12, cx - 2, y + 4, 12, 'spruce_fence')
    for i in range(-2, 3):
        for m in range(-2, 3):
            if abs(i) + abs(m) < 4 and within(cx, cx - 2 + i, 12 + m):
                k.set(cx - 2 + i, y + 4, 12 + m, 'red_wool' if (i + m) % 2 or not i and not m else 'red_concrete')
    k.set(cx - 2, y + 5, 12, 'red_wool')
    hatch(k, cx + 1, y)
    k.air(cx + 1, y + 1, 13, cx + 2, y + 3, 15)
    return k


def jar_wood(k, cx, y):
    """A wood that did not fit. It has pushed its cork out and gone on over the top of the shelf."""
    jar_floor(k, cx, y, lambda x, z: 1 + 0.5 * k.noise(x, z, 0.8, 5) + (abs(x - cx) > 3 and z < 11), lambda x, z: k.rng.choice(('moss_block', 'moss_block', 'podzol', 'grass_block')), 'rooted_dirt')
    trunk = 'jungle_wood[axis=y]'
    for j in range(1, 21):
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, -1), (1, -1), (-1, -1)):
            k.set(cx + dx, y + j, BACKED - 1 + dz, trunk)
    for dx, dz in ((2, -1), (-2, 0), (0, -3), (3, -2), (-3, 1), (2, 1)):
        k.set(cx + dx, y + 1, BACKED - 1 + dz, trunk)
        if abs(dx) + abs(dz) < 4:
            k.set(cx + dx, y + 2, BACKED - 1 + dz, trunk)
    # Leaves flat against the glass, and through it where it has given up.
    for x in range(cx - 7, cx + 8):
        for z in range(3, 18):
            for j in range(3, 12):
                d = math.hypot(x - cx, z - BACKED)
                n = k.noise(x + j, z - j, 0.7, 6) + 0.5 * k.noise(x * 1.7, z + j * 1.9, 0.9, 2)
                r = JAR[j]
                if d < r - 0.65 and d > r - 2.6 and n > 0.12 and not (abs(x - cx) < 3 and z > 10 and j < 5):
                    k.soft(x, y + j, z, {'jungle_leaves[persistent=true]': 4, 'flowering_azalea_leaves[persistent=true]': 2, 'azalea_leaves[persistent=true]': 2})
                elif r - 0.65 <= d < r + 1.4 and n > 0.72 and 4 < j < 10:
                    k.set(x, y + j, z, {'jungle_leaves[persistent=true]': 3, 'flowering_azalea_leaves[persistent=true]': 1})
    for x, z, b in ((cx - 3, 13, 'fern'), (cx + 3, 13, 'azalea'), (cx - 4, 11, 'blue_orchid'), (cx + 4, 10, 'fern'), (cx + 2, 14, 'red_tulip'), (cx - 2, 14, 'fern')):
        if k.empty(x, y + 2, z) and not k.empty(x, y + 1, z):
            k.set(x, y + 2, z, b)
        elif k.empty(x, y + 1, z):
            k.set(x, y + 1, z, b)
    for ex, ey, ez, r in ((cx, 41.5, 9, 5.0), (cx - 6, 38.6, 11, 4.0), (cx + 5, 39.4, 13, 4.0), (cx + 4, 39.6, 4, 3.9), (cx - 4, 40, 5, 3.8), (cx, 38.4, 16, 3.8)):
        k.beam((cx, 34, 9), (ex, ey - 1, ez), trunk)
        for x in range(int(ex - r) - 1, int(ex + r) + 2):
            for z in range(int(ez - r) - 1, int(ez + r) + 2):
                for yy in range(34, 45):
                    d = math.sqrt((x - ex) ** 2 + ((yy - ey) * 1.35) ** 2 + (z - ez) ** 2)
                    if d < r + 0.6 * k.noise(x + yy, z - yy, 0.9, 1):
                        k.soft(x, yy, z, {'jungle_leaves[persistent=true]': 6, 'azalea_leaves[persistent=true]': 2, 'flowering_azalea_leaves[persistent=true]': 1})
    # Berries hang down over the front of the shelf.
    for x, z, n in ((cx - 7, 13, 5), (cx - 3, 18, 8), (cx + 1, 19, 6), (cx + 5, 16, 7), (cx + 7, 12, 5), (cx - 5, 15, 4)):
        top = next((yy for yy in range(44, 32, -1) if (k.get(x, yy, z) or '').endswith('leaves')), None)
        if top:
            while (k.get(x, top, z) or '').endswith('leaves'):
                top -= 1
            for j in range(n):
                if k.empty(x, top - j, z):
                    k.set(x, top - j, z, 'cave_vines_plant[berries=%s]' % ('true' if j % 2 == 0 else 'false'))
    # The way up: rungs in the bark from the moss to the lid.
    hatch(k, cx - 1, y)
    k.air(cx - 1, y + 2, 11, cx, y + 4, 15).air(cx - 1, y + 1, 15, cx, y + 1, 15)
    for z in range(11, 15):
        for x in (cx - 1, cx):
            k.set(x, y + 1, z, 'moss_block' if z < 14 else 'moss_carpet').set(x, y, z, 'rooted_dirt')
    k.air(cx - 2, TOP, 6, cx + 2, TOP + 3, 13)
    for x in range(cx - 3, cx + 4):
        for z in range(6, 14):
            k.set(x, TOP - 1, z, 'jungle_planks' if (x + z) % 5 else 'stripped_jungle_wood[axis=x]')
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, -1), (1, -1), (-1, -1)):
        k.fill(cx + dx, TOP - 1, BACKED - 1 + dz, cx + dx, TOP + 3, BACKED - 1 + dz, trunk)
    k.ladder(cx, BACKED, y + 2, TOP, 'south')
    k.rail(((cx - 3, 13), (cx + 3, 13), (cx + 3, 6), (cx - 3, 6), (cx - 3, 13)), TOP, 'jungle_fence')
    k.set(cx + 2, TOP, 12, 'lantern').set(cx - 2, TOP, 12, 'brown_bed[facing=north,part=foot]').set(cx - 2, TOP, 11, 'brown_bed[facing=north,part=head]')
    k.loot(cx + 2, TOP, 7, 'south', 'crown')
    # Somebody has cut a window in the leaves.
    for z in range(14, 23):
        for x in range(cx - 2, cx + 3):
            for j in (1, 2, 3):
                if abs(x - cx) + j < 5 and (k.get(x, TOP + j, z) or '').endswith(('leaves', 'cave_vines_plant')):
                    k.air(x, TOP + j, z, x, TOP + j, z)
    # Its cork, where it came down.
    for j in range(3):
        k.disc(33, HIGH + j, 6, 2.6 + 0.1 * j, CORK)
    return k


def shelf_gap(k):
    """Where the sixth jar stood: a clean ring in the dust, and the chest and the pencil on top of it all."""
    cx = BAYS[1]
    for x in range(cx - 7, cx + 8):
        for z in range(4, 18):
            d = math.hypot(x - cx, z - BACKED)
            if 5.4 < d < 6.4:
                k.set(x, HIGH - 1, z, 'spruce_planks')
            elif d < 5.4:
                k.set(x, HIGH - 1, z, 'stripped_dark_oak_wood[axis=x]')
    # The pencil it was all written down with.
    for i in range(14):
        body = 'pink_terracotta' if i == 0 else 'waxed_cut_copper' if i == 1 else 'yellow_concrete' if i < 11 else 'birch_planks' if i < 13 else 'black_concrete'
        for m in (0, 1):
            for j in (0, 1):
                if i < 11 or not j and not m:
                    k.set(18 + i, HIGH + j, 14 + m - i // 5, body)
    return k


def shelf_ladder(k):
    """A ladder as long as a street, leaning where the sixth jar stood."""
    x = POSTS[1]
    for i in range(HIGH - 1):
        z, y = 21 + HIGH - 2 - i, 1 + i
        k.air(x, y, z, x, y + 4, z).set(x, y, z, 'spruce_stairs[facing=north]')
        for sx in (x - 1, x + 1):
            k.fill(sx, max(1, y - 1), z, sx, y + 1, z, 'stripped_spruce_log[axis=y]')
    k.air(x, HIGH, 21, x, HIGH + 2, 21)
    # Three steps up to the lower board, for everybody else.
    for z, y in ((23, 1), (22, 2)):
        k.fill(30, 1, z, 32, y, z, 'dark_oak_planks').fill(30, y, z, 32, y, z, 'dark_oak_stairs[facing=north]')
    k.air(30, LOW, 21, 32, LOW, 21)
    return k


def shelf_winter(k):
    """The sixth jar. It came down on its side, broke along the front and the winter in it went on where it lay."""
    foot, cy, cz = 35, 3, 31
    # Where the glass gave way: up the front, open to the ground, with an edge like teeth.
    gone = lambda x, y, z: z > cz + 1 and math.hypot((x - 40.5) / 1.15, (y - 3.5) / 1.25) < 2.9 + 1.5 * k.noise(x * 1.9, y * 1.9, 0.9, 5)  # noqa: E731
    for x in range(28, 51):
        for z in range(22, 41):
            out = max(0, abs(x - 40.5) - 3.5) * 0.36 + max(0, z - 37) * 0.5 if z > cz + 4 else 9
            neck = max(0, abs(z - cz) - 1.5) * 0.45 + max(0, x - 46) * 0.42 if x > 44 else 9
            inside = 0.3 if foot < x < 46 and abs(z - cz) < 5 else 9
            along = max(0, z - 38.2, 35 - z) * 0.9 + max(0, x - 46, 33 - x) * 0.5 if z > 34 else 9
            deep = 1.9 - min(out, neck, inside, along) + 0.55 * k.noise(x, z, 0.7, 3)
            if deep > 0.2:
                k.set(x, 0, z, 'snow_block')
                lying = min(3, int((deep - 0.9) * 2.6)) if deep > 1 else 0
                if deep > 1.7 and z > 36 and abs(x - 40.5) > 3.2:
                    k.set(x, 1, z, 'snow_block')
                elif lying > 0 and min(abs(x - 41) + abs(z - 31), abs(x - 42) + abs(z - 29)) > 3:
                    k.set(x, 1, z, 'snow[layers=%d]' % lying)
    # The jar. Its foot stands up like a wall at one end and the neck is open at the other.
    for t, r in enumerate(JAR):
        outer, over = r + 0.35, (JAR[t + 1] if t + 1 < len(JAR) else r) + 0.35
        x = foot + t
        for y in range(0, 11):
            for z in range(cz - 7, cz + 8):
                d = math.hypot(y - cy, z - cz)
                if d > outer and not (t == 12 and d <= 4.75):
                    continue
                if t and d <= min(outer, over) - 1:
                    if y > 1:
                        k.air(x, y, z, x, y, z)
                elif gone(x, y, z) and t:
                    if y > 0:
                        k.air(x, y, z, x, y, z)
                elif y or d > 3:
                    k.set(x, y, z, 'glass' if z > cz and 0 < t < 10 else FROST)
    # Cracks run off from the break.
    for points in (((38, 5), (37, 7), (36, 7)), ((43, 6), (44, 8)), ((44, 3), (45, 2)), ((37, 3), (36, 2))):
        for x, y in points:
            z = max((z for z in range(cz, cz + 8) if (k.get(x, y, z) or '').endswith('glass')), default=None)
            if z:
                k.set(x, y, z, FROST)
    # The cabin that was in it, still lit.
    x0, z0, x1, z1 = 38, 27, 42, 31
    k.fill(x0, 0, z0, x1, 0, z1, 'spruce_planks').air(x0, 1, z0, x1, 5, z1)
    k.ring(x0, 1, z0, x1, 3, z1, 'spruce_log[axis=x]')
    for x in (x0, x1):
        k.fill(x, 1, z0 + 1, x, 3, z1 - 1, 'spruce_log[axis=z]')
        for z in (z0, z1):
            k.fill(x, 1, z, x, 3, z, 'spruce_log[axis=y]')
    k.gable(x0, z0, x1, z1, 4, 'snow_brick_stairs', 'spruce_planks', axis='x')
    k.door(x0 + 1, 1, z1, 'south', 'spruce_door').set(x0 + 3, 2, z1, 'ochre_froglight').set(x1, 2, 29, 'ochre_froglight')
    k.set(x0 + 3, 2, z0 + 1, 'wall_torch[facing=south]').bed(x1 - 1, 1, z0 + 2, 'north', 'light_blue')
    k.loot(x0 + 1, 1, z0 + 1, 'south', 'winter', 'barrel')
    k.set(x0 + 1, 1, z1 + 1, 'air').set(x0 + 1, 0, z1 + 1, 'snow_block')
    # Firs: two still under glass, two that got out.
    for x, z, h, r in ((37, 34, 3, 1.5), (44, 29, 3, 1.4), (45, 38, 4, 1.9), (36, 39, 3, 1.6)):
        k.set(x, 0, z, 'snow_block').tree(x, 1, z, h, 'spruce_log', 'spruce_leaves', r, 'tall')
    # Glass that went further than the rest.
    for x, z, b in ((42, 39, 'white_stained_glass'), (43, 39, 'white_stained_glass_pane'), (38, 38, 'white_stained_glass_pane'), (39, 40, 'white_stained_glass_pane'), (47, 36, 'white_stained_glass')):
        k.set(x, 0, z, 'snow_block').set(x, 1, z, b)
    # Its cork went on without it.
    for i in range(3):
        for y in range(1, 6):
            for z in range(23, 29):
                if math.hypot(y - 3, z - 25.5) < 2.55:
                    k.set(47 + i, y, z, CORK)
    return k


def shelf_clerk(k):
    """The clerk's table under an awning, with cards still to write, and the place where somebody has begun to sweep."""
    x0, z0 = 3, 25
    for x in range(x0 - 1, x0 + 9):
        for z in range(z0 - 1, z0 + 8):
            if k.noise(x, z, 0.7, 2) > -0.55:
                k.set(x, 0, z, k.soil(x, z, 5))
    for x in (x0, x0 + 7):
        for z, h in ((z0, 4), (z0 + 6, 3)):
            k.set(x, 0, z, 'coarse_dirt').fill(x, 1, z, x, h, z, 'spruce_fence')
    for x in range(x0 - 1, x0 + 9):
        for z in range(z0 - 1, z0 + 8):
            k.set(x, 5 if z < z0 + 2 else 4, z, 'green_wool' if (x - x0) // 2 % 2 else 'white_wool')
    k.desk(x0 + 2, 1, z0 + 3, 'north', 4, 'spruce', ('candle[candles=2,lit=true]', 'white_carpet', 'yellow_carpet', 'light_blue_carpet'))
    k.shelves(x0 + 1, 1, z0, 'south', 3, 3, 0.1).set(x0 + 5, 1, z0, 'barrel[facing=up]').set(x0 + 6, 1, z0, 'composter').set(x0 + 6, 1, z0 + 1, 'barrel[facing=up]').set(x0 + 5, 2, z0, 'lantern')
    # Cards that are written and not hung yet, each as long as a cart.
    for i, colour in enumerate(('light_blue_concrete', 'purple_concrete', 'pink_concrete')):
        z = z0 + 9 + i * 2
        for x in range(x0, x0 + 6):
            if z < 40:
                k.set(x, 0, z, 'coarse_dirt').set(x, 1, z, 'white_concrete' if x > x0 else colour)
                if x in (x0 + 2, x0 + 4):
                    k.set(x, 1, z, 'light_gray_concrete')
    # The broom got this far.
    for x in range(29, 34):
        for z in range(28, 34):
            if x + z < 64:
                k.unset(x, 0, z, x, 1, z).set(x, 0, z, 'packed_mud')
    k.set(28, 0, 31, 'packed_mud').set(28, 1, 31, 'white_stained_glass').set(28, 1, 30, 'white_stained_glass_pane').set(28, 0, 30, 'packed_mud').set(28, 0, 32, 'packed_mud').set(28, 1, 32, 'white_stained_glass_pane').set(27, 0, 31, 'packed_mud').set(27, 1, 31, 'snow_block')
    k.set(29, 1, 33, 'hay_block').set(29, 0, 33, 'packed_mud').fill(29, 2, 33, 29, 3, 33, 'spruce_fence')
    return k


# Proof Row

# What each block of the house is, so that a run can be given its own ink for it.
KIND = {'cobblestone': 'stone', 'yellow_terracotta': 'wall', 'dark_oak_log': 'post', 'stripped_dark_oak_log': 'beam', 'brick_stairs': 'roof', 'brick_slab': 'roof', 'bricks': 'brick', 'dark_oak_stairs': 'edge', 'dark_oak_slab': 'edge', 'warped_door': 'door', 'warped_trapdoor': 'door', 'warped_slab': 'door', 'flowering_azalea_leaves': 'leaf', 'spruce_planks': 'plank', 'spruce_stairs': 'step', 'glass_pane': 'glass',
        'stone_bricks': 'path', 'smoker': 'iron', 'spruce_slab': 'plank', 'potted_red_tulip': 'pot', 'red_bed': 'bed', 'chest': 'chest', 'barrel': 'chest', 'oak_log': 'post', 'oak_stairs': 'plank'}
FULL = {'stone': 'cobblestone', 'wall': 'yellow_terracotta', 'post': 'dark_oak_wood[axis=y]', 'beam': 'stripped_dark_oak_wood[axis=x]', 'roof': 'bricks', 'brick': 'bricks', 'edge': 'dark_oak_planks', 'door': 'warped_planks',
        'leaf': 'flowering_azalea_leaves[persistent=true]', 'glass': 'glass'}
FAINTER = {'stone': 'andesite', 'wall': 'smooth_sandstone', 'post': 'light_gray_terracotta', 'beam': 'light_gray_terracotta', 'roof': 'stripped_cherry_wood[axis=x]', 'brick': 'stripped_cherry_wood[axis=y]', 'edge': 'light_gray_terracotta',
           'door': 'prismarine_bricks', 'leaf': 'azalea_leaves[persistent=true]', 'plank': 'birch_planks', 'step': 'birch_planks', 'glass': 'light_blue_stained_glass', 'path': 'andesite', 'iron': 'light_gray_concrete',
           'pot': 'pink_terracotta', 'bed': 'pink_wool', 'chest': 'birch_planks', 'lamp': 'ochre_froglight'}
BLANK = {'stone': 'calcite', 'wall': 'snow_block', 'post': 'smooth_quartz', 'beam': 'smooth_quartz', 'roof': 'white_wool', 'brick': 'smooth_quartz', 'edge': 'smooth_quartz', 'door': 'calcite',
         'leaf': 'white_wool', 'plank': 'smooth_quartz', 'step': 'white_concrete', 'glass': 'white_stained_glass', 'path': 'smooth_quartz', 'iron': 'calcite', 'pot': 'white_wool', 'bed': 'white_wool', 'chest': 'calcite',
         'lamp': 'pearlescent_froglight'}


def proof_house(k, ox, oz):
    """The house all three of them are: seven wide with its eaves, eight deep with its garden and nine high."""
    def put(x, y, z, block):
        k.set(ox + x, y, oz + z, block)

    def box(x0, y0, z0, x1, y1, z1, block):
        k.fill(ox + x0, y0, oz + z0, ox + x1, y1, oz + z1, block)
    box(1, 0, 0, 5, 0, 5, 'cobblestone')
    box(2, 0, 1, 4, 0, 4, 'spruce_planks')
    box(3, 0, 6, 3, 0, 7, 'stone_bricks')
    for z in (0, 5):
        box(1, 1, z, 5, 1, z, 'cobblestone')
        box(1, 2, z, 5, 3, z, 'yellow_terracotta')
        box(1, 4, z, 5, 4, z, 'stripped_dark_oak_log[axis=x]')
        box(2, 5, z, 4, 6, z, 'yellow_terracotta')
        put(3, 7, z, 'yellow_terracotta')
    for x in (1, 5):
        box(x, 1, 1, x, 1, 4, 'cobblestone')
        box(x, 2, 1, x, 3, 4, 'yellow_terracotta')
        box(x, 4, 1, x, 4, 4, 'stripped_dark_oak_log[axis=z]')
        box(x, 5, 1, x, 5, 4, 'yellow_terracotta')
        for z in (0, 5):
            box(x, 1, z, x, 5, z, 'dark_oak_log[axis=y]')
    box(5, 1, 2, 5, 3, 2, 'dark_oak_log[axis=y]')
    box(1, 1, 2, 1, 3, 2, 'dark_oak_log[axis=y]')
    put(3, 3, 0, 'dark_oak_log[axis=y]')
    for z in range(6):
        for i in range(3):
            put(i, 5 + i, z, 'brick_stairs[facing=east]')
            put(6 - i, 5 + i, z, 'brick_stairs[facing=west]')
        put(3, 8, z, 'brick_slab[type=bottom]')
    for i in range(3):
        put(i, 5 + i, 6, 'dark_oak_stairs[facing=east]')
        put(6 - i, 5 + i, 6, 'dark_oak_stairs[facing=west]')
    put(3, 8, 6, 'dark_oak_slab[type=bottom]')
    box(2, 4, 1, 4, 4, 4, 'spruce_planks')
    box(2, 4, 2, 2, 4, 4, 'air')
    for i in range(4):
        put(2, 1 + i, 4 - i, 'spruce_stairs[facing=north]')
    # Openings.
    k.door(ox + 3, 1, oz + 5, 'south', 'warped_door', opened=True)
    for x, y, z in ((2, 2, 5), (4, 2, 5), (3, 5, 5), (3, 6, 5), (5, 2, 3), (3, 2, 0)):
        put(x, y, z, 'glass_pane')
    put(1, 2, 6, 'warped_trapdoor[facing=south,open=true]')
    put(5, 2, 6, 'warped_trapdoor[facing=south,open=true]')
    put(3, 3, 6, 'warped_slab[type=bottom]')
    put(2, 1, 6, 'flowering_azalea_leaves[persistent=true]')
    put(4, 1, 6, 'flowering_azalea_leaves[persistent=true]')
    # The stove and its chimney, a table with a flower and the chair somebody has pushed back.
    put(4, 1, 1, 'smoker[facing=south]')
    box(4, 2, 1, 4, 9, 1, 'bricks')
    put(4, 1, 3, 'spruce_slab[type=top]')
    put(4, 2, 3, 'potted_red_tulip')
    put(4, 1, 4, 'oak_stairs[facing=south]')
    # The loft: a bed under the slope and a chest by the window.
    k.bed(ox + 4, 5, oz + 3, 'north', 'red')
    put(4, 5, 4, 'chest[facing=west]')
    # Under the eaves on the far side: a rain barrel and the wood.
    put(6, 1, 4, 'barrel[facing=up]')
    box(6, 1, 0, 6, 1, 1, 'oak_log[axis=z]')
    return k


def enlarged(k, n, ox, oz, ink):
    """The house again, n times as large. ink(kind, x, y, z) says what a cell comes out in, or None where nothing does."""
    first = Works('proof_first', (7, 12, 8), '')
    proof_house(first, 0, 0)
    cells = {p: first.b.palette[r] for p, r in first.b.grid.items() if r not in (None, 'air')}
    for (x, y, z), block in sorted(cells.items()):
        name = block.split('[')[0].split(':')[1]
        kind = KIND[name]
        shape = boxes(block)
        if name == 'glass_pane':
            shape = [(0, 0, 5, 16, 16, 9)] if z in (0, 5) else [(5, 0, 0, 9, 16, 16)]
        elif name.endswith('_bed'):
            shape = [(0, 0, 0, 16, 9, 16)]
        elif kind == 'edge':
            # The boards along the gable stay one block deep, else no light would come to the front of the last house.
            shape = [(q[0], q[1], q[2], q[3], q[4], min(q[5], 16 // n)) for q in shape]
        for i in range(n):
            for m in range(n):
                for j in range(n if y else 1):
                    hits = 0
                    for a in range(4):
                        for b in range(4):
                            for c in range(4):
                                u, v, w = ((i + (a + 0.5) / 4) * 16 / n, (j + (b + 0.5) / 4) * 16 / n if y else 15.9, (m + (c + 0.5) / 4) * 16 / n)
                                hits += any(q[0] <= u < q[3] and q[1] <= v < q[4] and q[2] <= w < q[5] for q in shape)
                    at = ox + x * n + i, 1 + (y - 1) * n + j if y else 0, oz + z * n + m
                    if n == 4 and y and kind == 'wall' and (z == 5 and m == 3 or z == 0 and m == 0 or x == 5 and i == 3 or x == 1 and i == 0):
                        continue
                    if hits >= 22:
                        what = ink('pillow' if name.endswith('_bed') and 'head' in block and m < n * 0.6 else 'flower' if kind == 'pot' and (j + 0.5) * 16 / n > 6 else kind, *at)
                        if what:
                            k.set(*at, what)
    return k


def proof_row():
    """One house run off three times, each run twice the size of the last and with less in it."""
    k = Works('proof_row', (52, 45, 34),
              "LORE: MFLUX copied places before anybody had asked whether the copy should be the same size. It wanted a street and ran one house off first to see how it would look. The next run came out twice "
              "the size and so did the one after, and by then there was no colour left. PURPOSE: a landmark whose outline is one small gabled house, the same house twice the size and the same house "
              "again, forty blocks high and blank. Everything in the first is in the others, in the same place, down to the smoke from the chimney. ROUTES: through the garden gate and the open door of each. "
              "The stair to the loft is too steep in the second and too large in the third, where the crew cut a flight of its own into it. The chest stands by the window of each loft. The last one is large "
              "enough to stand in and has the rest in it. One corner of the last house is being painted by hand, from a scaffold with a barrel at the top. Behind the row are the ink drums and the model of "
              "the street. SCALE: 52x45x34, the houses 7, 14 and 28 wide.")
    k.ways_in((4, 1, 33), (15, 1, 33), (36, 1, 33), (0, 1, 12))
    proof_ground(k)
    proof_house(k, 1, 25)
    proof_first(k)
    proof_second(k)
    proof_third(k)
    proof_works(k)
    return k


def proof_ground(k):
    """The street that was going to be here: a strip of worn earth along the gates, beds along the fences and bare ground under the eaves."""
    for x in range(52):
        for z in range(34):
            n = k.noise(x, z, 0.6, 3)
            street = z > 32 and n > -0.45
            eaves = 23 <= x <= 50 and z < 25 or 9 <= x <= 22 and 16 <= z < 30 or 1 <= x <= 7 and 24 <= z < 32
            yard = x < 23 and z < 17 and math.hypot((x - 10) / 11.5, (z - 8.5) / 8.5) < 0.95 + 0.14 * n
            if street or eaves and n > -0.75 or yard:
                k.set(x, 0, z, k.soil(x, z, 6))
    return k


def proof_first(k):
    """The first one, which is right. Somebody still lights the stove."""
    k.set(5, 10, 26, 'campfire[lit=true]').loot(5, 5, 29, 'west').set(4, 3, 27, 'lantern[hanging=true]').set(4, 1, 28, 'red_carpet')
    for x in range(1, 8):
        if x != 4:
            k.set(x, 1, 32, 'pale_oak_fence').set(x, 0, 32, 'podzol').set(x, 0, 31, 'podzol')
    k.set(4, 1, 32, 'pale_oak_fence_gate[facing=south,open=true]').set(3, 2, 32, 'lantern').set(5, 2, 32, 'lantern')
    for x, flower in ((1, 'cornflower'), (2, 'oxeye_daisy'), (6, 'red_tulip'), (7, 'cornflower')):
        if k.empty(x, 1, 31):
            k.set(x, 1, 31, flower)
    return k


def proof_second(k):
    """Twice the size. The ink gave out on the way up."""
    def ink(kind, x, y, z):
        blank = y in (12, 14, 15) or y > 16 or y in (11, 13, 16) and k.noise(x * 1.7, z * 1.3 + y * 5, 0.8, 4) > (0.1 if y > 12 else 0.55)
        return {'pillow': 'white_wool', 'flower': 'pink_concrete'}.get(kind) or (BLANK if blank else FAINTER)[kind]
    enlarged(k, 2, 9, 17, ink)
    k.set(15, 6, 21, 'ochre_froglight').set(16, 6, 21, 'ochre_froglight').fill(17, 10, 25, 17, 10, 26, 'light_gray_concrete').set(16, 9, 20, 'lantern')
    for x in range(9, 23):
        if x not in (15, 16):
            k.set(x, 0, 32, 'coarse_dirt').fill(x, 1, 32, x, 2, 32, 'birch_fence')
    # The smoke was on the picture, so there had to be smoke.
    k.ball(17.6, 20.2, 19.6, 1.25, 'light_gray_wool').ball(19.0, 22.4, 20.2, 1.6, {'light_gray_wool': 2, 'white_wool': 3})
    return k


def proof_third(k):
    """Twice the size again and blank, but for the corner where somebody has begun to put it right by hand."""
    kinds = {}

    def ink(kind, x, y, z):
        kinds[(x, y, z)] = kind
        return {'pillow': 'smooth_quartz', 'flower': None}.get(kind, BLANK.get(kind))
    enlarged(k, 4, 23, 1, ink)
    k.ball(40.6, 38.4, 6.6, 2.4, 'white_wool').ball(43.4, 40.4, 8.0, 2.9, 'white_wool').ball(47.4, 41.8, 10.4, 2.6, 'white_wool')
    # The crew's own stair, cut into the big one.
    k.flight(32, 1, 20, 'north', 16, 3, 'spruce_stairs')
    for i in range(1, 14):
        k.set(34, 2 + i, 20 - i, 'spruce_fence')
        if i % 4 == 1:
            k.set(34, 3 + i, 20 - i, 'lantern')
    # The lamp in the hall and the fire in the stove are blank too and they work.
    k.fill(36, 9, 10, 37, 10, 11, 'pearlescent_froglight').fill(36, 11, 10, 37, 11, 11, 'smooth_quartz').fill(36, 12, 11, 36, 12, 11, 'smooth_quartz')
    k.fill(40, 2, 8, 41, 2, 8, 'pearlescent_froglight').fill(39, 4, 9, 42, 4, 9, 'smooth_quartz_slab[type=bottom]')
    # A pot on the table with a flower that never got its red. The crew slept underneath.
    k.air(39, 5, 13, 42, 12, 16).fill(40, 5, 14, 41, 5, 15, 'smooth_quartz').fill(40, 6, 14, 41, 6, 15, 'calcite')
    k.fill(40, 7, 14, 40, 9, 14, 'white_concrete').set(39, 7, 14, 'white_wool').set(39, 8, 14, 'white_wool').set(41, 7, 15, 'white_wool').set(41, 8, 15, 'white_wool')
    for x, z in ((40, 13), (39, 14), (41, 14), (40, 15)):
        k.fill(x, 10, z, x, 11, z, 'white_wool')
    k.set(40, 10, 14, 'white_wool')
    k.bed(40, 1, 15, 'north', 'gray').bed(42, 1, 15, 'north', 'green').set(41, 1, 14, 'barrel[facing=up]').set(41, 2, 14, 'lantern').set(39, 1, 16, 'campfire[lit=false]')
    # Two crates and the chair, and a person stands on the table.
    k.set(38, 1, 17, 'barrel[facing=up]').set(42, 3, 17, 'barrel[facing=south]').set(42, 3, 18, 'spruce_planks').set(39, 5, 20, 'lantern')
    # The window in the gable never got its glass. The chest beside it is large enough to stand in.
    k.air(35, 17, 21, 38, 24, 24).fill(35, 17, 24, 38, 17, 24, 'birch_fence')
    k.air(40, 17, 18, 41, 19, 19).air(39, 17, 18, 39, 18, 18).fill(38, 19, 18, 38, 20, 19, 'calcite')
    k.loot(41, 17, 19, 'west', 'blank').set(41, 17, 18, 'lantern')
    k.fill(39, 19, 9, 42, 19, 10, 'smooth_quartz_slab[type=bottom]').fill(39, 19, 13, 42, 19, 13, 'smooth_quartz_slab[type=bottom]').set(38, 17, 15, 'barrel[facing=up]').set(38, 17, 8, 'lantern')
    for z in (7, 13, 19):
        k.pendant(36, 22, z, 'lantern[hanging=true]')
    # The garden fence. The gate is open here too.
    for x in range(23, 51):
        post = (x - 25) % 4 == 0
        if post and not 34 < x < 39 or x in (34, 39):
            k.fill(x, 1, 31, x, 4, 31, 'smooth_quartz')
        elif not 34 < x < 39:
            k.set(x, 2, 31, 'smooth_quartz_slab[type=top]').set(x, 4, 31, 'smooth_quartz_slab[type=top]')
    for x in (34, 39):
        for z in (29, 30):
            k.set(x, 2, z, 'smooth_quartz_slab[type=top]').set(x, 4, z, 'smooth_quartz_slab[type=top]')
    # The rain barrel with its hoops and the wood with its rings, though nothing has ever burnt or rained here.
    k.fill(47, 1, 17, 50, 4, 20, 'quartz_pillar[axis=y]').fill(47, 1, 17, 50, 1, 20, 'calcite').fill(47, 3, 17, 50, 3, 20, 'calcite').fill(48, 4, 18, 49, 4, 19, 'smooth_quartz_slab[type=bottom]')
    k.fill(47, 1, 1, 50, 4, 8, 'quartz_pillar[axis=z]').air(47, 4, 1, 47, 4, 8).air(50, 4, 1, 50, 4, 8).air(50, 1, 8, 50, 2, 8).air(48, 3, 8, 48, 3, 8).set(49, 1, 9, 'quartz_pillar[axis=x]').set(50, 1, 9, 'quartz_pillar[axis=x]')
    proof_paint(k, kinds)
    return k


def proof_paint(k, kinds):
    """The corner in its real colours, as far as an arm reaches from the boards. The scaffold stands beside it so that the work can be seen from the street."""
    for (x, y, z), kind in kinds.items():
        round_the_corner = 44 - x if z > 20 else (24 - z) + 1.5
        if kind in FULL and (z > 20 or x > 42) and x > 36 and not k.empty(x, y, z):
            if (round_the_corner / 6.8) ** 2 + ((y - 6.5) / 9.0) ** 2 + 0.3 * k.noise((x - z) * 1.1, y * 1.3, 0.7, 2) < 1:
                k.set(x, y, z, FULL[kind])
    x0, z0, x1, z1 = 48, 21, 51, 25
    for x in (x0, x1):
        for z in (z0, z1):
            k.set(x, 0, z, 'coarse_dirt').fill(x, 1, z, x, 13, z, 'spruce_fence')
    for y in (5, 10):
        k.fill(x0, y, z0, x1, y, z1, 'spruce_slab[type=bottom]')
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x == x1 or z in (z0, z1):
                    k.set(x, y + 1, z, 'spruce_fence')
    # Up the big post itself, and what a painter takes along.
    k.ladder(47, 22, 1, 10, 'east').set(47, 0, 22, 'coarse_dirt')
    k.loot(50, 11, 24, 'up', kind='barrel').set(50, 11, 22, 'lantern').set(48, 11, 24, 'yellow_terracotta').set(48, 12, 24, 'yellow_carpet')
    k.set(50, 6, 24, 'cauldron').set(50, 6, 22, 'warped_planks').set(50, 7, 22, 'warped_trapdoor[half=bottom,open=false]')
    return k


def proof_works(k):
    """Behind the row: the drums the ink came out of, the rack its pipes run along, rolls of blank stock and the model of the street."""
    inks = ('red_concrete', 'yellow_concrete', 'cyan_concrete')
    for i, paint in enumerate(inks):
        cx = 4 + i * 5
        k.disc(cx, 0, 3, 2.4, 'smooth_stone')
        k.tank(cx, 3, 1, 6, 1.9, 'light_gray_concrete', band=paint, every=3, lid=False, glass='white_stained_glass')
        k.disc(cx, 7, 3, 2.3, 'smooth_stone_slab[type=bottom]').set(cx, 7, 3, 'smooth_stone').set(cx, 8, 3, 'iron_trapdoor[half=bottom,open=false]')
        k.set(cx, 1, 5, paint)
        # Out of the drum, up to the rack and along it.
        k.fill(cx, 1, 6 + i, cx, 5, 6 + i, paint).fill(cx, 1, 5, cx, 1, 6 + i, paint)
        k.fill(cx, 5, 6 + i, 27, 5, 6 + i, paint)
    for x in (2, 8, 14, 20):
        for z in (5, 9):
            if k.empty(x, 1, z):
                k.set(x, 0, z, 'smooth_stone').fill(x, 1, z, x, 4, z, 'polished_andesite')
        k.fill(x, 4, 5, x, 4, 9, 'polished_andesite_slab[type=top]')
    # One set of pipes turns off for the second house.
    for i, paint in enumerate(inks):
        k.fill(17 + i, 5, 6 + i, 17 + i, 5, 17, paint)
    # A roof over the model of the street, which stands on the ground because nobody had a table that long.
    for x in (1, 14):
        for z in (10, 16):
            k.set(x, 0, z, 'smooth_stone').fill(x, 1, z, x, 3 if z == 16 else 4, z, 'stripped_spruce_log[axis=y]')
    for x in range(0, 16):
        for z in range(10, 18):
            k.set(x, 5 if z < 12 else 4, z, 'waxed_weathered_cut_copper_slab[type=%s]' % ('bottom' if z < 12 else 'top' if z < 15 else 'bottom'))
    for x in range(2, 14):
        for z in range(11, 16):
            k.set(x, 0, z, 'smooth_stone')
            if z in (13,):
                k.set(x, 1, z, 'gray_carpet')
    for i in range(4):
        for z in (11, 15):
            x = 2 + i * 3
            if (i, z) == (3, 15):
                continue
            wall, stem = ('smooth_quartz', 'smooth_quartz') if (i, z) == (2, 11) else ('yellow_terracotta', 'brick')
            k.fill(x, 1, z, x + 1, 1, z, wall).set(x, 2, z, stem + '_stairs[facing=east]').set(x + 1, 2, z, stem + '_stairs[facing=west]')
    k.set(11, 1, 15, 'white_carpet').set(12, 1, 15, 'white_carpet').set(14, 1, 13, 'barrel[facing=up]').set(14, 2, 13, 'lantern').set(1, 1, 13, 'spruce_stairs[facing=west]')
    # Blank stock.
    for x in range(16, 22):
        for z in (11, 14):
            for dy, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k.set(x, 2 + dy, z + dz, 'white_wool' if x not in (16, 21) or dy or dz else 'stripped_spruce_log[axis=x]')
    return k


# the Held Door

CAST = {'light_gray_concrete': 6, 'smooth_stone': 3, 'stone': 2, 'andesite': 1}
SUNK = {'stone': 4, 'andesite': 3, 'smooth_stone': 2}
MINT, MINT_PLATE = 'waxed_oxidized_copper', 'waxed_oxidized_cut_copper'
CABLES = ('red_wool', 'yellow_wool', 'blue_wool', 'black_wool', 'green_wool', 'orange_wool', 'white_wool', 'light_blue_wool')
TOP = 37


def way_through(x, y, grow=0.0):
    """True inside the doorway, sixteen wide and twenty seven high with round shoulders, or inside a line that runs so far outside it."""
    dx = abs(x - 21.5)
    if y < 1:
        return False
    if y > 23 and dx > 3.5:
        return math.hypot(dx - 3.5, y - 23) <= 4.5 + grow
    return dx < 8 + grow and y <= 27.5 + grow


def on_leaf(z, y, inset=0.0):
    """True on the door itself, which stands open to the south and is as large as the hole it left."""
    dz, dy, hz, hy, r = abs(z - 27), abs(y - 15.5), 7.5 - inset, 14.0 - inset, 4 - inset * 0.5
    if dz > hz - r and dy > hy - r:
        return math.hypot(dz - (hz - r), dy - (hy - r)) <= r
    return dz < hz and dy < hy


def warn(a, b):
    return 'yellow_concrete' if (a + b) % 4 < 2 else 'black_concrete'


def held_door():
    """A blast door thirty blocks high in a field, open, with a piece of wall round it and nothing on either side."""
    k = Works('held_door', (44, 45, 36),
              "LORE: MFLUX copied a blast door and the wall it belonged to never came through. Division 13 was ordered to hold it and held it for years. PURPOSE: a landmark whose outline is a door "
              "that stands open in a field. ROUTES: the road runs through the doorway and a trodden path runs round the left of it. Behind the door is the camp. It hangs on the back of the wall, three huts "
              "on one side and the stair on the other, with the washing between them. The stair goes up to the gallery, through a hole that was cut into the works over the door and on to the roof. From the "
              "works a ladder goes down inside the wall to the guard room, whose window everybody has seen on the way in. SCALE: 44x45x36, the door 16 wide and 27 high.")
    k.ways_in((16, 1, 35), (3, 1, 35), (21, 1, 0), (43, 1, 15))
    door_ground(k)
    door_wall(k)
    door_rooms(k)
    door_leaf(k)
    door_front(k)
    door_stairs(k)
    door_huts(k)
    door_roof(k)
    return k


def door_ground(k):
    """The floor that came along with the door, as far as it goes, the rail the door runs on and the path everybody took."""
    for x in range(44):
        for z in range(36):
            n = k.noise(x, z, 0.55, 3)
            r = math.hypot(x - 30.5, z - 19.5)
            trail = min(abs(x - 3.2 - max(0, z - 24) * 0.45), abs(x - 3.2)) if z > 6 else 9
            if z > 18 and x < 31 and abs(r - 14.2) < 0.75:
                k.set(x, 0, z, 'polished_blackstone' if int(math.degrees(math.atan2(z - 19.5, 30.5 - x)) // 9) % 2 else 'polished_andesite')
            elif 12 < x < 31 and (z > 18 and z - 18 < 9 + 3 * n - abs(x - 21.5) * 0.35 or z < 11 and 11 - z < 8 + 3 * n):
                k.set(x, 0, z, 'yellow_concrete' if x in (21, 22) and n > -0.5 and z % 5 else 'smooth_stone' if (x - 14) % 4 and z % 4 else 'andesite')
            elif trail < 1.6 + 0.4 * n or z < 11 and n > -0.2 or z > 18 and n > 0.15 or x > 33 and z > 18 and n > -0.3:
                k.set(x, 0, z, k.soil(x, z, 2))
    return k


def door_cut(k, y, z):
    """What a wall like this looks like where it was cut: stone with iron in it, two pipes and the cables."""
    for cz, cy, r in ((14.5, 9.5, 2.3), (13.5, 19.5, 1.6), (15.5, 24, 1.5)):
        d = math.hypot(z - cz, y - cy)
        if d < r:
            return ('waxed_exposed_copper' if r > 2 else 'polished_deepslate') if d > r - 1 else 'black_concrete'
    if y in (32, 33) and 12 < z < 17:
        return CABLES[(z - 13) + (y - 32) * 4]
    if z in (11, 18) or y == TOP:
        return 'smooth_stone'
    if y % 4 == 2 and z in (12, 17):
        return 'raw_iron_block'
    return k.rng.choice(('andesite', 'andesite', 'stone', 'cobblestone', 'gray_concrete'))


def door_wall(k):
    """The piece of wall that came through: thirty two wide, thirty seven high and eight thick, cut clean at both ends."""
    for x in range(6, 38):
        for y in range(TOP + 1):
            if way_through(x, y):
                continue
            lining = way_through(x, y, 1)
            for z in range(11, 19):
                if lining and y:
                    b = 'polished_blackstone' if z in (14, 15) else 'polished_andesite'
                elif not y and 13 < x < 30:
                    b = warn(x, z) if z in (11, 18) else 'polished_blackstone' if z in (14, 15) else 'smooth_stone'
                elif x in (6, 37):
                    b = door_cut(k, y, z)
                else:
                    b = k.pick((x // 5, y // 4, z > 14), CAST)
                k.set(x, y, z, b)
            if way_through(x, y, 2.4) and y:
                k.set(x, y, 19, warn(x, y))
            if lining and y:
                k.set(x, y, 10, 'polished_deepslate')
    # Sunk panels, a foot and a cornice, else it would be a plain slab.
    for x0, x1 in ((7, 10), (33, 36)):
        for y0, y1 in ((3, 8), (10, 15), (17, 22), (24, 28)):
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    k.set(x, y, 18, 'air').set(x, y, 17, k.pick((x0, y0), SUNK))
    for x0, x1 in ((7, 13), (30, 36)):
        for x in range(x0, x1 + 1):
            for y in range(31, 36):
                k.set(x, y, 18, 'air').set(x, y, 17, 'waxed_weathered_copper_grate' if y % 2 and x not in (x0, x1) else 'gray_concrete')
    for x in range(6, 38):
        if not way_through(x, 1, 2.4):
            k.set(x, 1, 19, 'andesite_stairs[facing=north]')
        k.set(x, TOP, 19, 'smooth_stone_slab[type=bottom]').set(x, TOP - 1, 19, 'andesite_stairs[facing=north,half=top]')
    # The lamps in the frame still burn.
    for x, y in ((13, 5), (13, 11), (13, 17), (13, 23), (30, 5), (30, 11), (30, 17), (30, 23), (17, 28), (21, 28), (22, 28), (26, 28)):
        k.set(x, y, 13, 'waxed_copper_bulb[lit=true]').set(x, y, 16, 'waxed_copper_bulb[lit=true]')
    # What stuck out when it was cut.
    for y in range(2, TOP, 4):
        for z in (12, 17):
            for x, way in ((5, 'west'), (38, 'east')):
                if (y + z) % 8 < 5:
                    k.set(x, y, z, 'waxed_weathered_lightning_rod[facing=%s]' % way)
    for x in (5, 38):
        for i, z in enumerate(range(13, 17)):
            k.dangle(x, 33 - i % 2, z, 3 + (i * 7 + x) % 5, 'iron_chain[axis=y]')
    return k


def door_leaf(k):
    """The door. It is open and nobody has ever got it to do anything else."""
    for z in range(20, 35):
        for y in range(2, 30):
            if not on_leaf(z, y):
                continue
            band = not on_leaf(z, y, 2.2)
            k.set(31, y, z, 'black_concrete').set(32, y, z, warn(y, z)).set(33, y, z, warn(y, z) if band else MINT if y % 6 == 3 or z in (24, 30) else MINT_PLATE)
            if on_leaf(z, y, 1.1):
                k.set(30, y, z, MINT if not on_leaf(z, y, 2.2) or y % 7 == 1 else MINT_PLATE)
    # Hinges with their straps.
    for y in (6, 24):
        k.fill(34, y - 1, 19, 35, y + 2, 20, 'polished_blackstone').fill(34, y, 21, 34, y + 1, 26, 'polished_deepslate').fill(36, y, 19, 37, y + 1, 19, 'polished_deepslate').set(34, y + 3, 19, 'polished_deepslate_slab').set(35, y + 3, 19, 'polished_deepslate_slab')
    # The wheel on the outside.
    k.wheel(35, 15, 28, 4.2, 'x', 'red_concrete', 'red_concrete', 'polished_blackstone')
    k.fill(34, 14, 27, 34, 16, 29, 'polished_deepslate')
    # The works on the inside: a gear, the rods it moves and the bolts at the end of them.
    k.wheel(29, 15, 27, 3, 'x', 'polished_andesite', 'polished_andesite', 'waxed_copper_block', teeth=12, tooth='polished_andesite')
    for y in (7, 15, 24):
        if y != 15:
            lo, hi = sorted((y, 15 + (3 if y > 15 else -3)))
            k.fill(29, lo, 27, 29, hi, 27, 'polished_deepslate')
            k.fill(29, y, 27, 29, y, 33, 'polished_deepslate')
        else:
            k.fill(29, y, 31, 29, y, 33, 'polished_deepslate')
        k.fill(31, y, 35, 32, y + 1, 35, 'iron_block')
    return k


def door_front(k):
    """The dial, the wedge and the post in front of the door, manned to the last."""
    # The dial over the door. It has said open since the day it came.
    for x in range(13, 31):
        for y in range(30, TOP):
            r, a = math.hypot(x - 21.5, y - 29.6), math.degrees(math.atan2(y - 29.6, x - 21.5))
            if r < 5.4:
                k.set(x, y, 18, ('lime_concrete' if a < 60 else 'yellow_concrete' if a < 120 else 'red_concrete') if r > 3.7 else 'white_concrete')
            elif r < 6.5:
                k.set(x, y, 19, 'polished_deepslate')
    for x, y in ((21, 30), (20, 30), (19, 31), (18, 31), (17, 32)):
        k.set(x, y, 19, 'black_concrete')
    # The wedge, and a crate to get up on it. Somebody liked to sit there.
    for z in range(28, 32):
        for x in range(21, 32):
            h = (31 - x) + 1
            k.set(x, 0, z, 'smooth_stone')
            for y in range(1, h // 2 + 1):
                k.set(x, y, z, 'stripped_spruce_wood[axis=x]' if y % 3 else 'spruce_planks')
            if h % 2:
                k.set(x, h // 2 + 1, z, 'spruce_slab[type=bottom]')
    k.set(28, 0, 32, 'smooth_stone').set(28, 1, 32, 'barrel[facing=up]').set(20, 3, 29, 'iron_chain[axis=y]').set(20, 2, 29, 'iron_chain[axis=y]').set(20, 1, 29, 'iron_chain[axis=y]').set(21, 6, 28, 'lantern').set(21, 6, 30, 'spruce_stairs[facing=east]')

    def on_floor(x, y, z, block):
        if k.empty(x, 0, z):
            k.set(x, 0, z, 'coarse_dirt')
        k.set(x, y, z, block)
    # The wedges that came before it.
    for x, z, b in ((34, 32, 'spruce_stairs[facing=east]'), (35, 30, 'oak_stairs[facing=north]'), (36, 32, 'spruce_slab[type=bottom]'), (34, 23, 'birch_stairs[facing=east]'), (35, 27, 'dark_oak_stairs[facing=south]'), (37, 30, 'spruce_stairs[facing=south]'), (31, 33, 'spruce_slab[type=bottom]')):
        on_floor(x, 1, z, b)
    for x, y, z, b in ((40, 1, 24, 'barrel[facing=up]'), (41, 1, 24, 'barrel[facing=east]'), (40, 2, 24, 'lantern'), (41, 1, 25, 'red_concrete'), (40, 1, 26, 'cauldron')):
        on_floor(x, y, z, b)
    # Sandbags with a gap and a barrier that is up.
    for x0, x1, z in ((11, 16, 25), (21, 26, 25)):
        for x in range(x0, x1 + 1):
            end = x in (x0, x1)
            on_floor(x, 1, z, 'mud_bricks')
            k.set(x, 2, z, 'mud_brick_slab[type=bottom]' if end else 'mud_bricks')
            if not end and x % 3:
                k.set(x, 3, z, 'mud_brick_slab[type=bottom]')
        out = x0 if x0 < 20 else x1
        for z in (23, 24):
            on_floor(out, 1, z, 'mud_bricks')
            k.set(out, 2, z, 'mud_brick_slab[type=bottom]')
    on_floor(17, 1, 26, 'polished_andesite')
    for y in range(2, 10):
        k.set(17, y, 26, 'crimson_fence' if y % 4 < 2 else 'pale_oak_fence')
    k.set(17, 10, 26, 'lantern')
    # The desk everybody signs in at, under a parasol.
    for x, y, z, b in ((8, 1, 29, 'spruce_slab[type=top]'), (9, 1, 29, 'spruce_slab[type=top]'), (10, 1, 29, 'lectern[facing=south]'), (9, 1, 28, 'spruce_stairs[facing=north]'), (8, 2, 29, 'lantern'), (7, 1, 28, 'spruce_fence')):
        on_floor(x, y, z, b)
    k.fill(7, 2, 28, 7, 3, 28, 'spruce_fence')
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) < 4:
                k.set(7 + dx, 4, 28 + dz, ('red_wool' if (dx * dz >= 0) == (abs(dx) > abs(dz)) else 'white_wool') if dx or dz else 'spruce_planks')
    k.set(7, 5, 28, 'red_carpet')
    # The sentry box and who is in it.
    for x in range(10, 13):
        for z in range(20, 23):
            k.set(x, 0, z, 'spruce_planks')
            for y in range(1, 5):
                if x != 11 or z == 20:
                    k.set(x, y, z, 'red_terracotta' if (x + y + z) % 4 < 2 else 'white_terracotta')
                else:
                    k.set(x, y, z, 'white_terracotta' if y == 4 and z == 22 else 'air')
    k.hip(10, 20, 12, 22, 5, 'dark_oak_stairs', over=1)
    k.stand(11, 1, 21, 0, 'plate')
    # It has a bell, and a mat.
    on_floor(15, 1, 20, 'polished_andesite')
    k.set(15, 2, 20, 'bell[attachment=floor,facing=south]')
    for x in range(18, 26):
        for z in range(20, 23):
            on_floor(x, 1, z, 'black_carpet' if x in (18, 25) or z in (20, 22) else 'brown_carpet')
    return k


def door_rooms(k):
    """Inside the wall: the works over the door, a shaft for the weight on the right and four small rooms one over the other on the left."""
    floor = {'smooth_stone': 3, 'polished_andesite': 1}
    k.air(7, 29, 12, 36, 36, 16)
    for x in range(7, 37):
        for z in range(12, 17):
            if 'bulb' not in (k.get(x, 28, z) or ''):
                k.set(x, 28, z, k.pick((x // 3, z // 2), floor))
    for y in (1, 8, 15, 22):
        k.air(7, y, 12, 12, y + 5, 16)
        k.fill(7, y - 1, 12, 12, y - 1, 16, 'smooth_stone')
    k.air(31, 1, 12, 36, 27, 16).fill(31, 0, 12, 36, 0, 16, 'smooth_stone')
    k.ladder(8, 12, 1, 28, 'south').set(7, 29, 12, 'iron_bars').set(9, 29, 12, 'iron_bars')
    # The weight that would have shut the door, on its chains, and the winch over it.
    k.air(32, 28, 12, 35, 28, 14)
    for y in range(12, 19):
        for x in range(32, 36):
            for z in range(12, 15):
                k.set(x, y, z, warn(x, y + z) if y in (12, 18) else 'polished_deepslate')
    for x in (32, 35):
        for z in (12, 14):
            k.fill(x, 19, z, x, 32, z, 'iron_chain[axis=y]')
    k.fill(32, 33, 12, 35, 34, 14, 'waxed_exposed_copper').fill(31, 32, 12, 31, 35, 14, 'polished_deepslate').fill(36, 32, 12, 36, 35, 14, 'polished_deepslate')
    k.fill(32, 29, 15, 35, 29, 15, 'iron_bars').fill(31, 29, 12, 31, 29, 14, 'iron_bars').ladder(36, 16, 1, 28, 'north')
    # The works: the dial's own gear, a small one, the motor and the desk nobody could make head or tail of.
    k.wheel(21, 32, 16, 3, 'z', 'waxed_weathered_copper', 'waxed_weathered_copper', 'waxed_copper_block', teeth=12, tooth='waxed_weathered_copper')
    k.wheel(27, 31, 16, 2, 'z', 'polished_andesite', 'polished_andesite', 'waxed_copper_block', teeth=8, tooth='polished_andesite')
    k.fill(29, 29, 16, 30, 31, 16, 'waxed_oxidized_cut_copper').set(29, 32, 16, 'waxed_oxidized_copper_grate').set(30, 32, 16, 'waxed_oxidized_copper_grate')
    k.console(14, 29, 15, 'north', 3, screens=('waxed_copper_bulb[lit=true]', 'black_stained_glass', 'sea_lantern', 'observer'))
    k.racks(10, 29, 16, 'north', 3, h=4)
    for i, z in enumerate(range(13, 17)):
        for j in (0, 1):
            k.fill(7, 32 + j, z, 9 + (i + j) % 3, 32 + j, z, CABLES[i + j * 4])
    for x in (11, 16, 20, 25, 30):
        k.pendant(x, 33, 13, 'waxed_copper_bulb[lit=true]')
    k.set(9, 29, 16, 'lantern').set(24, 29, 16, 'lantern')
    k.loot(30, 29, 12, 'south', 'works')
    # Going down: spare parts, the sockets the bolts would have gone into, the pipe and the guard room.
    k.shelving(9, 22, 16, 'north', 4, h=4).set(7, 22, 16, 'barrel[facing=up]').set(7, 23, 16, 'lantern').set(12, 22, 12, 'composter')
    for y in (15, 18):
        k.fill(10, y, 14, 12, y + 1, 15, 'polished_andesite').fill(10, y, 14, 10, y + 1, 15, 'polished_blackstone')
    k.set(7, 15, 16, 'lantern').set(9, 15, 16, 'cauldron')
    k.fill(7, 8, 14, 9, 10, 16, 'waxed_exposed_copper').set(10, 9, 15, 'waxed_copper_grate').fill(11, 9, 15, 12, 9, 15, 'waxed_exposed_copper').set(12, 10, 12, 'lantern').set(12, 9, 12, 'polished_andesite').set(12, 8, 12, 'polished_andesite')
    k.fill(13, 2, 13, 13, 3, 15, 'glass').set(12, 1, 13, 'spruce_slab[type=top]').set(12, 1, 15, 'spruce_slab[type=top]').set(12, 1, 14, 'spruce_slab[type=top]').set(12, 2, 15, 'white_candle[candles=3,lit=true]')
    k.loot(7, 1, 15, 'east', 'post').set(7, 1, 16, 'barrel[facing=up]').set(7, 2, 16, 'lantern').set(9, 1, 16, 'spruce_stairs[facing=south]')
    k.pendant(10, 4, 13, 'lantern[hanging=true]')
    k.stand(11, 1, 14, 270, 'plate')
    # Under the weight, where no officer would look: a still.
    k.fill(32, 1, 13, 33, 1, 14, 'bricks').set(33, 1, 14, 'campfire[lit=true]').fill(32, 2, 13, 33, 2, 14, 'waxed_copper_block').set(33, 2, 14, 'waxed_copper_grate')
    k.fill(32, 3, 13, 33, 3, 14, 'waxed_cut_copper_slab[type=bottom]').set(32, 3, 13, 'waxed_copper_block').set(32, 4, 13, 'waxed_lightning_rod[facing=up]').set(33, 4, 13, 'waxed_lightning_rod[facing=east]').set(34, 4, 13, 'waxed_lightning_rod[facing=east]')
    k.set(35, 4, 13, 'waxed_copper_chain[axis=y]').set(35, 3, 13, 'waxed_copper_chain[axis=y]').set(35, 2, 13, 'waxed_copper_chain[axis=y]').set(35, 1, 13, 'water_cauldron[level=3]')
    k.set(31, 1, 12, 'barrel[facing=up]').set(31, 2, 12, 'barrel[facing=south]').set(32, 1, 12, 'barrel[facing=south]').loot(31, 1, 13, 'up', kind='barrel').set(31, 2, 13, 'lantern').set(31, 1, 16, 'spruce_stairs[facing=west]').set(34, 1, 16, 'lantern')
    return k


def door_stairs(k):
    """The crew's own stair up the back. The proper one was in the wall, a little further along."""
    for x in (30, 35, 40):
        for z in (5, 8):
            k.set(x, 0, z, 'smooth_stone').fill(x, 1, z, x, 40, z, 'stripped_spruce_log[axis=y]' if x != 35 else 'spruce_fence')
    for y, west in ((7, False), (14, True), (21, False), (28, True), (35, False)):
        x0, x1 = (30, 31) if west else (39, 40)
        for x in range(x0, x1 + 1):
            for z in range(6, 11):
                k.soft(x, y, z, 'spruce_planks')
        for x in range(31, 40):
            k.set(x, y, 5, 'spruce_slab[type=top]' if x != 35 else 'stripped_spruce_log[axis=x]')
        # Rails round the landing.
        out = 29 if west else 41
        for z in range(5, 11):
            k.soft(out, y, z, 'spruce_slab[type=top]')
            if not (y == 28 and z > 8):
                k.soft(out, y + 1, z, 'spruce_fence')
        for x in range(x0, x1 + 1):
            k.soft(x, y + 1, 5, 'spruce_fence')
    for n, (x, y, z, way) in enumerate(((32, 1, 6, 'east'), (38, 8, 10, 'west'), (32, 15, 6, 'east'), (38, 22, 10, 'west'), (32, 29, 6, 'east'))):
        k.flight(x, y, z, way, 7, 2, 'spruce_stairs')
        for i in range(7):
            px = x + i if way == 'east' else x - i
            for side in ((5, 8) if way == 'east' else (8,)):
                k.soft(px, y + i, side, 'spruce_fence').soft(px, y + i + 1, side, 'spruce_fence')
    k.flight(38, 36, 10, 'west', 2, 2, 'spruce_stairs')
    k.fill(34, TOP, 9, 36, TOP, 10, 'spruce_planks').fill(33, TOP, 8, 36, TOP, 8, 'spruce_planks').fill(33, 38, 8, 36, 38, 8, 'spruce_fence').fill(33, TOP, 9, 33, TOP, 10, 'spruce_planks').fill(33, 38, 9, 33, 38, 10, 'spruce_fence')
    # A sheet of copper over the top.
    for x in range(29, 42):
        for z in range(4, 11):
            k.soft(x, 41 if z > 6 else 40, z, 'waxed_weathered_cut_copper_slab[type=%s]' % ('bottom' if z > 6 else 'top' if z > 4 else 'bottom'))
    # The gallery under the works, on chains, and the hole that lets in.
    for x in range(13, 30):
        for z in (9, 10):
            k.soft(x, 28, z, 'spruce_planks')
        k.soft(x, 28, 8, 'stripped_spruce_log[axis=x]').soft(x, 29, 8, 'spruce_fence')
    for x in (15, 21, 27):
        k.fill(x, 37, 8, x, 37, 10, 'stripped_spruce_log[axis=z]').fill(x, 30, 8, x, 36, 8, 'iron_chain[axis=y]')
    k.air(18, 29, 11, 20, 31, 11).air(21, 29, 11, 21, 30, 11).set(17, 32, 11, 'black_concrete').set(17, 30, 11, 'black_concrete').set(19, 32, 11, 'blackstone').set(21, 31, 11, 'black_concrete').set(22, 30, 11, 'blackstone')
    k.fill(24, 29, 10, 26, 29, 10, 'light_gray_concrete').set(24, 30, 10, 'smooth_stone').set(25, 30, 10, 'light_gray_concrete')
    k.fill(41, 39, 7, 43, 39, 7, 'stripped_spruce_log[axis=x]').fill(43, 14, 7, 43, 38, 7, 'iron_chain[axis=y]').fill(42, 12, 6, 43, 13, 7, 'spruce_planks').set(42, 13, 6, 'barrel[facing=up]').set(43, 12, 7, 'barrel[facing=south]')
    for x, y, z in ((40, 8, 10), (31, 15, 10), (40, 22, 10), (40, 36, 7)):
        k.soft(x, y, z, 'barrel[facing=up]').soft(x, y + 1, z, 'lantern')
    return k


def hut(k, x0, x1, z0, y, roof, tone='spruce_planks', post='stripped_spruce_log[axis=y]'):
    """A cabin hung on the back of the wall with a roof that leans on it. y is its floor and the wall itself is its fourth side."""
    k.fill(x0, y, z0, x1, y, 10, 'spruce_planks')
    for x in range(x0, x1 + 1):
        if (x - x0) % 3 == 0:
            k.soft(x, y, z0 - 1, 'stripped_spruce_log[axis=z]').soft(x, y - 1, 10, 'spruce_stairs[facing=south,half=top]')
    k.air(x0 + 1, y + 1, z0 + 1, x1 - 1, y + 4, 10)
    for h in (1, 2, 3):
        for x in range(x0, x1 + 1):
            for z in range(z0, 11):
                if x in (x0, x1) or z == z0:
                    k.set(x, y + h, z, post if (x in (x0, x1)) and z in (z0, 10) else tone)
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, 11):
            rise = (z - z0 + 1) // 2
            k.set(x, y + 4 + rise // 2, z, '%s_slab[type=%s]' % (roof, 'top' if rise % 2 else 'bottom'))
            if x in (x0, x1) and z >= z0:
                for h in range(4, 4 + rise // 2):
                    k.set(x, y + h, z, tone)
    return k


def door_huts(k):
    """Three huts one over the other on the other side: where they planned, where they slept and where they made wedges."""
    # Long poles that carry the lot.
    for x, z in ((2, 3), (7, 3), (12, 3), (2, 8)):
        k.set(x, 0, z, 'smooth_stone').fill(x, 1, z, x, 28, z, 'stripped_spruce_log[axis=y]')
    # The top one is a proper little house.
    k.fill(3, 28, 4, 12, 28, 10, 'spruce_planks')
    for x in (3, 6, 9, 12):
        k.set(x, 28, 3, 'stripped_spruce_log[axis=z]').set(x, 27, 10, 'spruce_stairs[facing=south,half=top]')
    k.air(4, 29, 5, 11, 33, 10)
    for h in (29, 30, 31):
        for x in range(3, 13):
            for z in range(4, 11):
                if x in (3, 12) or z == 4:
                    k.set(x, h, z, 'stripped_spruce_log[axis=y]' if x in (3, 12) and z in (4, 10) else 'pale_oak_planks' if h > 29 else 'spruce_planks')
    k.gable(3, 4, 12, 10, 32, 'dark_oak_stairs', 'pale_oak_planks', 'z', 1)
    k.fill(3, 32, 4, 12, 32, 4, 'stripped_spruce_log[axis=x]')
    k.window(6, 30, 4, 'north', 1, 1, 'glass_pane', shutters='spruce_trapdoor').window(9, 30, 4, 'north', 1, 1, 'glass_pane', shutters='spruce_trapdoor').fill(3, 30, 6, 3, 30, 8, 'glass_pane').set(7, 34, 4, 'glass_pane').set(8, 34, 4, 'glass_pane')
    k.air(12, 29, 9, 12, 30, 9)
    k.door(12, 29, 9, 'east', 'spruce_door', opened=True)
    k.desk(9, 29, 5, 'north', 3, 'dark_oak', ('candle[candles=2,lit=true]', 'flower_pot'))
    k.stove(4, 29, 10, 'east', 0).fill(4, 30, 10, 4, 36, 10, 'polished_blackstone_wall').bed(4, 29, 6, 'south', 'gray').set(4, 29, 5, 'barrel[facing=up]').set(4, 30, 5, 'lantern')
    k.board(11, 30, 11, 'north', 4)
    k.fill(6, 29, 7, 7, 29, 7, 'dark_oak_slab[type=top]').set(6, 30, 7, 'white_carpet').set(7, 30, 7, 'lantern').set(5, 29, 7, 'dark_oak_stairs[facing=west]').set(8, 29, 7, 'dark_oak_stairs[facing=east]').fill(11, 29, 7, 11, 30, 7, 'chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_3_occupied=true]')
    k.pendant(7, 32, 7, 'lantern[hanging=true]')
    # Bunks.
    hut(k, 1, 10, 3, 19, 'waxed_weathered_cut_copper', 'mangrove_planks')
    k.fill(3, 21, 3, 4, 21, 3, 'glass_pane').fill(7, 21, 3, 8, 21, 3, 'glass_pane').fill(1, 21, 6, 1, 21, 7, 'glass_pane')
    k.bed(2, 20, 5, 'north', 'light_gray').bed(2, 20, 9, 'south', 'gray').bed(7, 20, 5, 'north', 'gray').bed(9, 20, 5, 'north', 'light_gray').set(4, 20, 4, 'barrel[facing=up]').set(4, 21, 4, 'lantern').set(8, 20, 4, 'barrel[facing=up]').set(8, 21, 4, 'lantern')
    k.lockers(3, 20, 10, 'north', 2, 0).set(5, 20, 7, 'spruce_slab[type=top]').set(5, 21, 7, 'candle[candles=2,lit=true]').set(4, 20, 7, 'spruce_stairs[facing=west]').set(6, 20, 7, 'spruce_stairs[facing=east]').set(9, 20, 10, 'red_carpet')
    k.air(10, 20, 8, 10, 21, 8)
    k.door(10, 20, 8, 'east', 'spruce_door', opened=True)
    k.fill(11, 19, 6, 13, 19, 9, 'spruce_planks').fill(11, 20, 6, 13, 20, 6, 'spruce_fence').fill(13, 20, 7, 13, 20, 9, 'spruce_fence').fill(11, 20, 9, 12, 20, 9, 'spruce_fence').fill(13, 20, 8, 13, 22, 8, 'stripped_spruce_log[axis=y]').fill(13, 11, 6, 13, 18, 6, 'spruce_fence')
    # The wedge shop.
    hut(k, 3, 12, 4, 10, 'spruce', 'spruce_planks')
    k.fill(5, 12, 4, 6, 12, 4, 'glass_pane').fill(9, 12, 4, 10, 12, 4, 'glass_pane').fill(12, 12, 6, 12, 12, 8, 'glass_pane')
    for x, b in ((5, 'smithing_table'), (6, 'spruce_slab[type=top]'), (9, 'stonecutter[facing=south]'), (10, 'grindstone[face=floor,facing=south]')):
        k.set(x, 11, 5, b)
    k.set(6, 12, 5, 'lantern')
    for z in (6, 7, 8):
        k.set(4, 11, z, 'spruce_stairs[facing=west]').set(4, 12, z, 'spruce_slab[type=top]').set(4, 13, z, ('birch_stairs', 'dark_oak_stairs', 'spruce_stairs')[z - 6] + '[facing=west]')
    k.pendant(9, 13, 8, 'lantern[hanging=true]')
    # The next one, on its trestles.
    k.set(6, 11, 8, 'spruce_fence').set(8, 11, 8, 'spruce_fence').set(5, 12, 8, 'stripped_spruce_wood[axis=x]').set(6, 12, 8, 'stripped_spruce_wood[axis=x]').set(7, 12, 8, 'spruce_stairs[facing=west]').set(8, 12, 8, 'spruce_slab[type=bottom]').set(5, 11, 8, 'spruce_fence').set(7, 11, 8, 'birch_slab[type=bottom]')
    # Down the wall from hut to hut.
    k.ladder(8, 10, 20, 28, 'north').ladder(6, 10, 11, 19, 'north').ladder(10, 10, 1, 10, 'north')
    k.set(9, 29, 10, 'spruce_fence').set(7, 29, 10, 'spruce_fence').set(5, 20, 10, 'spruce_fence').set(7, 20, 10, 'spruce_fence').set(9, 11, 10, 'spruce_fence').set(11, 11, 10, 'spruce_fence')
    # The washing. It hangs in the doorway because that is where the wind is.
    k.fill(14, 22, 8, 29, 22, 8, 'iron_chain[axis=x]')
    for x, w, h, c in ((15, 2, 3, 'white_wool'), (18, 1, 2, 'light_blue_wool'), (19, 1, 2, 'light_blue_wool'), (21, 3, 2, 'red_wool'), (25, 1, 2, 'gray_wool'), (27, 2, 3, 'white_wool')):
        k.fill(x, 22 - h, 8, x + w - 1, 21, 8, c)
    k.set(21, 19, 8, 'red_wool').set(23, 19, 8, 'red_wool')
    # The kitchen under it all.
    k.fill(3, 1, 7, 8, 1, 7, 'spruce_slab[type=top]')
    for x in range(3, 9):
        k.set(x, 1, 6, 'spruce_stairs[facing=north]' if x != 6 else 'air').set(x, 1, 8, 'spruce_stairs[facing=south]')
    k.set(4, 2, 7, 'candle[candles=3,lit=true]').set(6, 2, 7, 'flower_pot').set(7, 2, 7, 'cake[bites=3]')
    k.stove(3, 1, 10, 'north', 0).fill(3, 2, 10, 3, 6, 10, 'polished_blackstone_wall').set(4, 1, 10, 'smooth_stone').set(4, 2, 10, 'cauldron').set(5, 1, 10, 'barrel[facing=up]').set(12, 1, 10, 'barrel[facing=up]').set(12, 1, 9, 'water_cauldron[level=3]').set(12, 2, 10, 'lantern')
    k.loot(6, 1, 10, 'up', kind='barrel')
    for x in range(1, 13):
        for z in range(1, 9):
            k.soft(x, 6 if 4 < z else 5 if z > 1 else 4, z, 'yellow_wool' if x % 4 < 2 else 'white_wool')
    k.pendant(5, 4, 5, 'lantern[hanging=true]')
    # They kept count of the days.
    for x in (23, 25, 27, 29):
        k.fill(x, 30, 11, x, 36, 11, 'black_concrete')
    for x in range(22, 31):
        k.set(x, 31 + (x - 22) // 2, 11, 'red_concrete')
    for x in (14, 16):
        k.fill(x, 30, 11, x, 36, 11, 'black_concrete')
    for x0, x1 in ((23, 29), (13, 16)):
        for x in range(x0, x1 + 1):
            for y in range(29, 37):
                k.set(x, y, 12, 'polished_andesite' if x in (x0, x1) or y in (29, 36) else k.pick((x // 3, y // 3, 'pier'), SUNK))
    k.fill(4, 32, 10, 4, 38, 10, 'polished_blackstone_wall').set(4, 39, 10, 'campfire[lit=true]')
    return k


def door_roof(k):
    """Years on top of a door: a garden, two chairs, a lamp and a flag they drew themselves."""
    f = TOP + 1
    for x in range(6, 38):
        for z in range(11, 19):
            k.set(x, TOP, z, k.pick((x // 3, z // 3, 'top'), {'smooth_stone': 3, 'stone': 2, 'andesite': 1}) if 6 < x < 37 and 11 < z < 18 else 'smooth_stone')
            if x in (6, 37) or z in (11, 18):
                if not (z == 11 and 32 < x < 37):
                    k.set(x, f, z, 'mud_bricks' if (x + z) % 7 else 'mud_brick_slab[type=bottom]')
                    if (x * 3 + z) % 8 < 3 and (x + z) % 7:
                        k.set(x, f + 1, z, 'mud_brick_slab[type=bottom]')
    # Beds made of the crates the wedges came in, with one square of water in each.
    crops = {15: ('wheat[age=7]', 'wheat[age=7]', None, 'wheat[age=6]'), 22: ('carrots[age=7]', 'potatoes[age=7]', None, 'beetroots[age=3]')}
    for x0 in (15, 22):
        for x in range(x0, x0 + 6):
            for z in (14, 15, 16):
                edge = x in (x0, x0 + 5) or z != 15
                k.set(x, f, z, 'water' if x == x0 + 3 and z == 15 else 'spruce_planks' if edge else 'farmland[moisture=7]')
                if not edge and crops[x0][x - x0 - 1]:
                    k.set(x, f + 1, z, crops[x0][x - x0 - 1])
    k.set(21, f, 16, 'composter').set(21, f, 14, 'water_cauldron[level=2]')
    # The scarecrow has seen no crows.
    k.set(17, f + 1, 16, 'spruce_fence').set(17, f + 2, 16, 'hay_block[axis=y]').set(16, f + 2, 16, 'spruce_fence').set(18, f + 2, 16, 'spruce_fence').set(17, f + 3, 16, 'carved_pumpkin[facing=south]')
    # The look-out with a bunk, a stool and a slit all round.
    for x in range(7, 13):
        for z in range(12, 18):
            wall = x in (7, 12) or z in (12, 17)
            corner = x in (7, 12) and z in (12, 17)
            for y in range(f, f + 4):
                k.set(x, y, z, 'air' if not wall else 'stripped_spruce_log[axis=y]' if corner else 'glass_pane' if y == f + 1 and x + z not in (24, 25) and not (x == 12 and z < 15) else 'spruce_planks' if y != f + 3 else 'dark_oak_planks')
    k.air(12, f, 14, 12, f + 1, 14)
    k.door(12, f, 14, 'east', 'spruce_door', opened=True)
    for x in range(6, 14):
        for z in range(11, 19):
            edge = x in (6, 13) or z in (11, 18)
            k.set(x, f + 4, z, 'waxed_weathered_cut_copper_slab[type=bottom]' if edge else 'waxed_weathered_cut_copper')
    k.fill(8, f + 5, 13, 11, f + 5, 16, 'waxed_weathered_cut_copper_slab[type=bottom]')
    k.bed(8, f, 14, 'north', 'gray').set(8, f, 16, 'spruce_stairs[facing=north]').set(10, f, 16, 'barrel[facing=up]').set(10, f + 1, 16, 'waxed_lightning_rod[facing=south]').set(11, f, 13, 'lantern')
    # The lamp that kept an eye on the road.
    k.set(35, f, 16, 'polished_andesite')
    for x in range(34, 37):
        for y in range(f + 1, f + 4):
            k.set(x, y, 15, 'gray_concrete').set(x, y, 16, 'gray_concrete').set(x, y, 17, 'ochre_froglight' if (x, y) != (35, f + 2) else 'shroomlight')
    k.set(35, f + 2, 14, 'polished_blackstone_button[face=wall,facing=north]').set(35, f + 1, 14, 'air')
    # Two chairs for the evening and the flag. They had drawn it themselves and it is a door.
    k.set(29, f, 16, 'spruce_stairs[facing=north]').set(31, f, 16, 'spruce_stairs[facing=north]').set(30, f, 16, 'barrel[facing=up]').set(30, f + 1, 16, 'lantern')
    k.fill(32, f, 14, 32, 44, 14, 'stripped_spruce_log[axis=y]')
    for y, row in ((44, 'wwwwwww'), (43, 'wwcccww'), (42, 'wwcrcww'), (41, 'wwcccww'), (40, 'wwcccww')):
        for i, c in enumerate(row):
            k.set(25 + i, y, 14, {'w': 'white_wool', 'c': 'cyan_wool', 'r': 'red_wool'}[c])
    return k


PLACES = {'weigh_house': weigh_house, 'sample_shelf': sample_shelf, 'proof_row': proof_row, 'held_door': held_door}
