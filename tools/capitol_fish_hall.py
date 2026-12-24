"""The Fish Hall: a market inside a fish of iron, glass and copper that lies along South Street. In at the mouth over a red tongue, between counters of ice to the fishmonger and the
tank behind him. A bigger fish hangs from the ribs and is about to eat a smaller one. The room over the mouth looks out of both eyes, and the tail hides the cold room."""

import math
import sys

from capitol_south import BASE, CU, LAMP, STAND, TRIM, Quarter, lamp, plate, seat
from craft import BACK

CZ, HIP = 76, 5
SHAPE = ((-14.5, 3.6, 8.0), (-17, 5.2, 11.2), (-20, 6.3, 13.4), (-24, 7.0, 15.0), (-28, 7.0, 15.0), (-31, 6.0, 13.2), (-34, 4.2, 10.4), (-37, 2.0, 7.6))   # x, half the width, the top
RIBS = (-26, -30, -34)
LIP, RAY, SEA, BONE = 'waxed_exposed_cut_copper', 'waxed_weathered_cut_copper', 'dark_prismarine', 'bone_block'
PAVE = {'polished_andesite': 5, 'stone_bricks': 2, 'andesite': 1}


def size(x):
    """Half the width and the height of the fish at x."""
    for (x0, w0, t0), (x1, w1, t1) in zip(SHAPE, SHAPE[1:]):
        if x1 <= x <= x0:
            t = (x0 - x) / (x0 - x1)
            return w0 + (w1 - w0) * t, t0 + (t1 - t0) * t
    return 0, 0


def within(x, y, z):
    w, top = size(x)
    d = abs(z - CZ)
    if not w:
        return False
    return d <= w + 0.2 if y <= HIP else (d / (w + 0.2)) ** 2 + ((y - HIP) / (top - HIP + 0.2)) ** 2 <= 1


def rim(x, y, z):
    """Whether a cell of the body lies on its outside."""
    return within(x, y, z) and not all(within(x + a, y + b, z + c) for a, b, c in ((0, 0, 1), (0, 0, -1), (0, 1, 0), (1, 0, 0), (-1, 0, 0)))


def skin(k):
    """The body one block thick: a solid head, a pale belly with windows and glass scales over it, ribs that stand out by one."""
    for x in range(-37, -14):
        for z in range(CZ - 9, CZ + 10):
            for y in range(0, 17):
                if within(x, y, z):
                    edge = rim(x, y, z)
                    low = 1 + max(0, -32 - x) * 0.9
                    if y == 0:
                        k.set(x, y, z, BASE)
                    elif edge and y < low:
                        k.set(x, y, z, BASE)
                    elif edge and x > -22:
                        k.set(x, y, z, 'polished_calcite_bricks' if y <= 3 else TRIM if y == 4 else 'prismarine_bricks' if (x + y) % 5 else 'prismarine')
                    elif edge and y <= HIP:
                        k.set(x, y, z, 'polished_tuff' if y == 1 else TRIM if y == HIP else 'light_blue_stained_glass' if x > -33 else 'polished_calcite_bricks')
                    elif edge:
                        top = size(x)[1]
                        v = round(math.atan2((y - HIP) / (top - HIP), abs(z - CZ) / 7) / (math.pi / 2) * 14)
                        u = (x + 2 * (v // 3 % 2)) % 4
                        frame = u > 0 if v % 3 == 0 else u == 0
                        k.set(x, y, z, SEA if abs(z - CZ) < 1 else CU if frame else 'white_stained_glass' if v % 3 == 2 and u == 2 else 'light_blue_stained_glass' if v < 9 else 'cyan_stained_glass')
                elif y == 0 and any(within(x + a, 1, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                    k.set(x, 0, z, BASE)
    # Piers outside, the gill in copper, and white bones on the inside.
    for x in RIBS + (-22, -21):
        for z in range(CZ - 9, CZ + 10):
            for y in range(1, 17):
                near = any(within(x, y + a, z + b) for a, b in ((-1, 0), (0, 1), (0, -1), (-1, 1), (-1, -1)))
                if not within(x, y, z) and near and (y > 7 if x == -21 else y <= HIP or x > -23):
                    k.set(x, y, z, (RAY if x == -21 else CU) if x > -23 else 'polished_tuff' if y < HIP else TRIM)
                elif within(x, y, z) and x in RIBS and y <= HIP and k.get(x, y, z):
                    k.set(x, y, z, 'polished_tuff')
                elif x in RIBS and x > -34 and y > 4 and within(x, y, z) and any(rim(x, y + a, z + b) for a, b in ((1, 0), (0, 1), (0, -1))):
                    k.set(x, y, z, BONE + ('[axis=y]' if abs(z - CZ) > 4 else '[axis=z]'))
    for x in range(-33, -21):
        k.set(x, int(size(x)[1]) - 1, CZ, BONE + '[axis=x]')


def head(k):
    """The mouth with its copper lips, two nostrils and the eyes, which bulge."""
    for z in range(CZ - 4, CZ + 5):
        d = abs(z - CZ)
        for y in range(1, 8):
            hole = (d / 2.9) ** 2 + (max(0, y - 1.5) / 4.4) ** 2 <= 1
            lip = (d / 3.9) ** 2 + (max(0, y - 1.5) / 5.4) ** 2 <= 1
            if hole:
                k.fill(-17, y, z, -14, y, z, 'air')
            elif lip:
                k.fill(-15, y, z, -14, y, z, LIP)
    for s in (-1, 1):
        k.set(-15, 7, CZ + s, 'light_blue_stained_glass')
        for x in range(-22, -15):
            for y in range(6, 13):
                r = math.hypot(x + 19, y - 9)
                if r > 2.6:
                    continue
                for d in range(3, 7):
                    if r > 1.6:
                        if d == 6 or not within(x, y, CZ + s * (d + 1)):
                            k.set(x, y, CZ + s * d, TRIM)
                    else:
                        k.set(x, y, CZ + s * d, ('black_concrete' if r < 0.5 else 'yellow_stained_glass') if d == 6 else 'air')
    k.fill(-14, 0, CZ - 3, -14, 0, CZ + 3, LIP).fill(-22, 1, CZ - 1, -14, 1, CZ + 1, 'air')


def fins(k):
    # Along the back.
    for i, x in enumerate(range(-21, -33, -1)):
        base, h = int(size(x)[1] + 0.2), (1, 3, 3, 5, 4, 5, 3, 4, 3, 3, 1, 1)[i]
        if h > 1:
            k.fill(x, base + 1, CZ, x, base + h - 1, CZ, RAY if i % 2 else 'waxed_oxidized_copper_grate')
        k.set(x, base + h, CZ, LIP if i % 2 else CU + '_slab')
    # Over both side doors.
    for s in (-1, 1):
        for i in range(8):
            y = 6.5 - i * 0.25
            for d in (8, 9):
                if d < 9 or i > 0:
                    k.set(-21 - i, int(y), CZ + s * d, (LIP if d == 9 or i == 0 else CU).replace('_copper', '_copper_slab') + ('[type=top]' if y % 1 >= 0.5 else '[type=bottom]'))
            if 0 < i < 7:
                k.set(-21 - i, int(y) + 1, CZ + s * 8, RAY if i % 2 else CU)
        k.set(-29, 4, CZ + s * 9, LIP.replace('_copper', '_copper_slab') + '[type=top]')
    # The tail stands upright on a stone of its own.
    for x in range(-40, -34):
        t = (-34 - x) / 6
        for y in range(0, 20):
            up, down, notch = 8 + 10.5 * t ** 0.8, 5 - 6 * t, max(0, t - 0.45) * 8.5
            if down <= y <= up and abs(y - 6.5) >= notch and (y > 0):
                a = math.atan2(y - 6.5, t * 6 + 3)
                block = LIP if x == -40 or y > up - 1 else CU if int((a + 2) * 7) % 2 else RAY
                k.set(x, y, CZ, block)
                if t < 0.55 and abs(y - 6.5) < 5 - t * 6:
                    k.set(x, y, CZ - 1, block).set(x, y, CZ + 1, block)
    k.fill(-40, 0, CZ - 2, -36, 0, CZ + 2, BASE).fill(-39, 1, CZ - 1, -37, 1, CZ + 1, BASE)
    for x, z in ((-40, CZ - 1), (-40, CZ + 1), (-38, CZ - 2), (-38, CZ + 2)):
        k.set(x, 1, z, 'tuff_brick_slab')


def doors(k):
    """The street door and the door to the inn, under the fins."""
    for s, out in ((-1, 'north'), (1, 'south')):
        k.fill(-25, 1, CZ + s * 7, -23, 4, CZ + s * 7, 'air').fill(-25, 4, CZ + s * 7, -23, 4, CZ + s * 7, 'light_blue_stained_glass_pane').fill(-25, 0, CZ + s * 6, -23, 0, CZ + s * 9, 'polished_andesite')
        for x in (-26, -22):
            k.fill(x, 1, CZ + s * 8, x, 4, CZ + s * 8, 'polished_tuff')
        k.set(-24, 4, CZ + s * 8, LAMP)


def floor(k):
    """Tiles with a drain along each side of the way in, water running under it."""
    for x in range(-36, -14):
        for z in range(CZ - 7, CZ + 8):
            if within(x, 1, z) and k.empty(x, 1, z) and k.empty(x, 2, z):
                k.set(x, 0, z, SEA if z in (73, 79) and x > -27 else 'polished_calcite_bricks' if (x + z) % 2 else 'polished_calcite')
    for z in (74, 78):
        k.fill(-26, -2, z - 1, -16, 0, z + 1, 'stone_bricks').fill(-26, 0, z, -16, 0, z, 'waxed_oxidized_copper_grate').fill(-26, -1, z, -16, -1, z, 'water')
        for x in range(-26, -15):
            k.set(x, 0, 73 if z == 74 else 79, SEA).set(x, 0, 75 if z == 74 else 77, 'polished_calcite_bricks' if x % 2 else 'polished_calcite')
    k.fill(-25, 0, 70, -23, 0, 82, 'polished_andesite').disc(-24, 0, CZ, 1.6, SEA).set(-24, 0, CZ, 'pearlescent_froglight[axis=y]')
    k.rug(-21, CZ - 1, -13, CZ + 1, 1, 'red')
    for z in (CZ - 1, CZ, CZ + 1):
        k.set(-13, 1, z, 'air')


def lying(k, x, y, z, way, colour, belly='white', n=3):
    """A fish on ice, head first, made of half blocks."""
    dx, dz = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}[way]
    for i in range(n):
        k.set(x + dx * i, y, z + dz * i, '%s_concrete_slab' % (belly if i == n - 2 else colour))
    return k.set(x + dx * n, y, z + dz * n, '%s_concrete_stairs[facing=%s]' % (colour, BACK[way]))


def market(k):
    # Two counters of ice along the way in, each under its own striped cloth.
    for z, s in ((73, -1), (79, 1)):
        k.fill(-21, 1, z, -18, 1, z, 'packed_ice').set(-22, 1, z, 'waxed_oxidized_cut_copper').set(-17, 1, z, 'waxed_oxidized_cut_copper')
        for x in (-22, -17):
            k.fill(x, 2, z, x, 3, z, 'waxed_oxidized_copper_bars').set(x, 4, z, CU + '_slab[type=bottom]')
        for x in range(-21, -17):
            k.set(x, 4, z, ('white' if x % 2 else 'light_blue') + '_wool_slab[type=bottom]')
    lying(k, -21, 2, 73, 'east', 'orange', 'pink', 3)
    lying(k, -18, 2, 79, 'west', 'blue', 'light_gray', 3)
    # Behind the north counter: shelves, an ice chest and a scale.
    k.set(-21, 1, 71, 'barrel[facing=up]').set(-20, 1, 71, 'powder_snow_cauldron[level=3]').set(-19, 1, 71, 'barrel[facing=up]').set(-21, 2, 71, 'sea_pickle[pickles=4,waterlogged=false]').set(-19, 2, 71, 'turtle_egg[eggs=4]')
    # The fishmonger's counter runs right across, with a gap by the south wall.
    k.fill(-27, 1, 70, -27, 1, 79, 'packed_ice').fill(-27, 1, 75, -27, 1, 77, TRIM).set(-27, 1, 79, 'waxed_oxidized_cut_copper').set(-27, 2, 79, 'waxed_oxidized_copper_bars').set(-27, 3, 79, STAND)
    lying(k, -27, 2, 71, 'south', 'light_blue', 'white', 3)
    k.set(-27, 2, 70, 'turtle_egg[eggs=3]').set(-27, 2, 78, 'sea_pickle[pickles=3,waterlogged=false]').set(-27, 2, 77, 'white_candle[candles=2,lit=true]').set(-27, 2, 75, 'decorated_pot')
    # His workplace.
    k.set(-30, 1, 71, 'barrel[facing=up]').set(-30, 1, 72, 'water_cauldron[level=3]').set(-30, 2, 71, 'lantern').set(-29, 1, 70, 'smithing_table').set(-28, 1, 70, 'spruce_slab[type=top]').set(-28, 2, 70, 'cake')
    k.set(-30, 1, 82, 'barrel[facing=north]').set(-29, 1, 82, 'barrel[facing=up]').set(-28, 1, 82, 'smoker[facing=north,lit=true]').set(-30, 2, 82, 'barrel[facing=north]')
    # Tubs by the doors.
    for x, z, what in ((-22, 70, 'water_cauldron[level=3]'), (-22, 82, 'barrel[facing=up]')):
        k.set(x, 1, z, what)


def tank(k):
    """A tank in the wall behind the counter, seen through from both sides, and beside it the way into the cold room in the tail."""
    for z in range(70, 83):
        for y in range(1, 13):
            if within(-31, y, z) and k.empty(-31, y, z) and y <= 6:
                k.set(-31, y, z, SEA if y in (1, 6) or z in (71, 77, 81) else 'polished_calcite_bricks')
    k.fill(-33, 1, 72, -31, 6, 77, SEA).fill(-32, 2, 72, -32, 5, 76, 'water').fill(-31, 2, 72, -31, 5, 76, 'glass').fill(-33, 2, 72, -33, 5, 76, 'glass')
    for z, block in ((72, 'brain_coral_block'), (73, 'sand'), (74, 'tube_coral_block'), (75, 'sand'), (76, 'fire_coral_block')):
        k.set(-32, 1, z, block)
    k.set(-32, 2, 72, 'tube_coral_fan[waterlogged=true]').set(-32, 2, 73, 'sea_pickle[pickles=3,waterlogged=true]').set(-32, 2, 74, 'horn_coral[waterlogged=true]').set(-32, 2, 75, 'kelp_plant').set(-32, 3, 75, 'kelp_plant').set(-32, 4, 75, 'kelp[age=25]').set(-32, 2, 76, 'fire_coral_fan[waterlogged=true]')
    k.set(-32, 6, 73, 'sea_lantern').set(-32, 6, 75, 'sea_lantern')
    k.fill(-31, 1, 78, -31, 3, 79, 'air').fill(-31, 4, 78, -31, 4, 79, SEA)
    # The cold room: ice, hooks and the one that got away.
    for x in range(-36, -31):
        for z in range(71, 82):
            if within(x, 1, z) and k.empty(x, 1, z):
                k.set(x, 0, z, 'packed_ice')
    k.set(-34, 1, 74, 'blue_ice').set(-34, 1, 73, 'packed_ice').set(-34, 2, 73, 'snow[layers=3]').set(-35, 1, 75, 'packed_ice').set(-35, 2, 75, 'snow[layers=2]').set(-34, 2, 74, 'packed_ice')
    k.set(-36, 3, 76, 'sea_lantern')
    y = next(j for j in range(4, 14) if not k.empty(-34, j, 77))
    k.fill(-34, 5, 77, -34, y - 1, 77, 'iron_chain[axis=y]').set(-34, 4, 77, 'waxed_oxidized_lightning_rod[facing=down]')
    k.fill(-32, 1, 80, -32, 6, 80, 'ladder[facing=west]')


def upstairs(k):
    """A stair by the mouth, the room behind the eyes and a gallery with a bar down to the tail."""
    for x in range(-22, -14):
        for z in range(70, 80):
            if within(x, 6, z) and k.empty(x, 6, z):
                k.set(x, 6, z, 'spruce_planks' if z % 3 else 'stripped_spruce_log[axis=x]')
    for x in range(-32, -21):
        for z in range(79, 84):
            if within(x, 6, z) and k.empty(x, 6, z) and (x, z) != (-32, 80):
                k.set(x, 6, z, 'dark_oak_planks' if z == 79 else 'spruce_planks')
    k.fill(-24, 6, 78, -23, 6, 78, 'dark_oak_planks')
    k.flight(-17, 1, 81, 'west', 6, 2, 'spruce_stairs', under='spruce_planks', head=4)
    rail = 'waxed_oxidized_copper_bars'
    k.fill(-22, 7, 71, -22, 7, 78, rail).fill(-24, 7, 78, -23, 7, 78, rail).fill(-31, 7, 79, -24, 7, 79, rail).fill(-21, 7, 79, -17, 7, 79, rail).set(-21, 7, 79, 'air')
    for z in (74, 78):
        k.set(-22, 5, z, CU + '_slab[type=top]')
    for x in (-26, -30):
        k.fill(x, 1, 79, x, 5, 79, 'waxed_oxidized_cut_copper' if x < -27 else 'polished_tuff_wall').set(x, 5, 79, CU)
    # The room behind the eyes.
    seat(k, -18, 7, 71, 'south', 3, 'spruce_stairs')
    k.set(-16, 7, 75, 'spruce_slab[type=top]').set(-16, 7, 76, 'spruce_slab[type=top]').set(-16, 7, 77, 'lectern[facing=west,has_book=true]').set(-16, 8, 75, 'candle[candles=3,lit=true]').set(-17, 7, 76, 'spruce_stairs[facing=west]')
    k.set(-16, 7, 74, 'barrel[facing=up]').set(-17, 7, 73, 'chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_3_occupied=true]')
    k.rug(-21, 74, -18, 77, 7, 'light_blue', 'cyan')
    # The bar: high seats at a board along the glass.
    for x in range(-30, -22):
        if within(x, 7, 82) and k.empty(x, 7, 82):
            k.set(x, 7, 82, 'spruce_slab[type=top]')
            if x % 2:
                k.set(x, 7, 81, 'spruce_stairs[facing=north]')
    for x, what in ((-24, 'white_candle[candles=2,lit=true]'), (-26, 'potted_blue_orchid'), (-28, 'turtle_egg[eggs=3]'), (-29, 'sea_pickle[pickles=2,waterlogged=false]')):
        if not k.empty(x, 7, 82):
            k.set(x, 8, 82, what)


def hanging(k):
    """The fish that hangs in the middle, seven long, and the small one right before its mouth."""
    cx, cy, cz = -27, 10, 75
    for i in range(-3, 4):
        h, w = (0, 1, 2, 2, 2, 1, 1)[i + 3], (0, 1, 1, 1, 1, 1, 0)[i + 3]
        for y in range(-h, h + 1):
            for z in range(-w, w + 1):
                if abs(y) == h and z and h > 1:
                    continue
                k.set(cx + i, cy + y, cz + z, 'white_concrete' if y < 0 else 'red_concrete' if i in (-1, 1) and y > 0 else 'orange_concrete')
    for y in range(-2, 3):
        k.set(cx - 4, cy + y, cz, 'orange_concrete' if abs(y) == 1 else 'red_concrete' if abs(y) == 2 else 'air')
    k.set(cx - 5, cy + 2, cz, 'red_concrete').set(cx - 5, cy - 2, cz, 'red_concrete').set(cx - 4, cy, cz, 'orange_concrete')
    k.set(cx + 3, cy, cz, 'air').set(cx + 3, cy + 1, cz, 'orange_concrete').set(cx + 3, cy - 1, cz, 'white_concrete')
    for s in (-1, 1):
        k.set(cx + 2, cy + 1, cz + s, 'black_concrete').set(cx, cy, cz + 2 * s, 'red_concrete_stairs[facing=%s,half=top]' % ('north' if s > 0 else 'south'))
    k.fill(cx, cy + 3, cz, cx + 1, cy + 3, cz, 'red_concrete').set(cx - 1, cy + 3, cz, 'red_concrete_stairs[facing=east]')
    k.set(cx + 4, cy, cz, 'yellow_concrete_stairs[facing=east]').set(cx + 5, cy, cz, 'yellow_concrete_slab')
    for x in (cx - 1, cx + 1):
        y = cy + 3 + (x > cx)
        while k.empty(x, y, cz) or y < cy + 3:
            y += 1
        top = next(j for j in range(y + 1, 18) if not k.empty(x, j, cz))
        k.fill(x, y + 1, cz, x, top - 1, cz, 'iron_chain[axis=y]')
    k.set(cx + 4, cy + 1, cz, 'iron_chain[axis=y]')
    top = next(j for j in range(cy + 1, 18) if k.get(cx + 4, j, cz) not in (None, 'iron_chain'))
    k.fill(cx + 4, cy + 1, cz, cx + 4, top - 1, cz, 'iron_chain[axis=y]')


def yard(k):
    """What stands round the fish: ice on a cart, pots for lobsters, racks for nets, an anchor and a table under a cloth."""
    for x in range(-40, -13):
        for z in range(67, 86):
            if not k.get(x, 0, z):
                k.set(x, 0, z, 'polished_tuff' if x in (-40, -14) or z in (67, 85) else PAVE)
    # An ice cart in the corner by the street.
    k.fill(-19, 2, 68, -17, 2, 69, 'spruce_slab[type=top]').fill(-19, 3, 68, -18, 3, 69, 'packed_ice').set(-17, 3, 68, 'blue_ice').set(-19, 4, 68, 'snow[layers=4]').set(-17, 3, 69, 'barrel[facing=up]')
    for x in (-19, -17):
        k.set(x, 1, 68, 'spruce_trapdoor[facing=north,half=bottom,open=true]').set(x, 1, 69, 'spruce_fence')
    k.set(-16, 2, 68, 'spruce_fence').set(-15, 2, 68, 'spruce_fence').set(-15, 1, 68, 'spruce_fence')
    # An anchor by the way in from the south.
    k.fill(-17, 1, 84, -15, 1, 84, 'polished_tuff').fill(-16, 2, 84, -16, 6, 84, 'polished_blackstone').set(-17, 2, 84, 'polished_blackstone').set(-15, 2, 84, 'polished_blackstone').set(-18, 3, 84, 'polished_blackstone_stairs[facing=east]').set(-14, 3, 84, 'polished_blackstone_stairs[facing=west]')
    k.set(-18, 2, 84, 'polished_blackstone_stairs[facing=east,half=top]').set(-14, 2, 84, 'polished_blackstone_stairs[facing=west,half=top]').set(-17, 5, 84, 'polished_blackstone_slab[type=top]').set(-15, 5, 84, 'polished_blackstone_slab[type=top]').set(-16, 7, 84, 'iron_chain[axis=y]')
    k.set(-18, 1, 84, 'polished_tuff').set(-14, 1, 84, 'polished_tuff')
    # Pots for lobsters and a rack of nets by the tail, tables on the other side of it.
    for x, y, z in ((-39, 1, 69), (-38, 1, 69), (-39, 1, 70), (-39, 2, 69), (-36, 1, 68)):
        k.set(x, y, z, 'scaffolding')
    k.set(-38, 2, 69, 'barrel[facing=south]').set(-37, 1, 69, 'barrel[facing=up]').set(-37, 2, 69, 'dead_tube_coral_fan[waterlogged=false]')
    for x in (-34, -30):
        k.fill(x, 1, 68, x, 3, 68, 'dark_oak_fence')
    k.fill(-34, 4, 68, -30, 4, 68, 'dark_oak_slab').fill(-33, 3, 68, -31, 3, 68, 'pale_hanging_moss[tip=false]').fill(-33, 2, 68, -31, 2, 68, 'pale_hanging_moss[tip=true]').set(-32, 2, 68, 'air').set(-32, 3, 68, 'dried_kelp_block')
    k.table(-37, 1, 82, 2, 1, 'spruce').chair(-38, 1, 82, 'east').chair(-35, 1, 82, 'west').set(-37, 2, 82, 'lantern').set(-36, 2, 82, 'cake')
    for x, z in ((-40, 67), (-40, 85), (-28, 67), (-20, 85)):
        k.set(x, 1, z, 'polished_tuff').set(x, 2, z, 'polished_tuff_wall').set(x, 3, z, 'polished_tuff_wall').set(x, 4, z, STAND)


def signs(k):
    for z in (72, 80):
        plate(k, -14, 2, z, 'east', 'FISH HALL', 'Walk right in,' if z < 76 else 'Fresh from', 'mind the tongue' if z < 76 else 'the lake')
    plate(k, -22, 2, 67, 'north', 'FISH HALL', 'Fish, ice and', 'a bar upstairs')
    plate(k, -26, 2, 85, 'south', 'FISH HALL', 'Fish, ice and', 'a bar upstairs')
    plate(k, -26, 1, 73, 'east', 'TODAY', 'Cod and salmon', 'Boots half off')
    plate(k, -18, 1, 74, 'south', 'SALMON', 'Orange outside', 'and inside')
    plate(k, -18, 1, 78, 'north', 'BLUEFIN', 'Sold by length')
    plate(k, -36, 2, 76, 'east', 'THE ONE THAT', 'GOT AWAY', 'It was this big')
    plate(k, -30, 3, 77, 'east', 'COLD ROOM', 'Staff and the', 'curious only')


def main():
    k = Quarter('capitol_fish_hall')
    k.sink = 2
    skin(k)
    head(k)
    fins(k)
    floor(k)
    doors(k)
    tank(k)
    upstairs(k)
    market(k)
    hanging(k)
    yard(k)
    for x, z, drop in ((-24, 72, 3), (-28, 72, 3), (-24, 80, 1), (-28, 80, 1), (-18, 77, 1), (-29, 78, 1), (-19, 74, 1)):
        y = next(j for j in range(8 if z in (80, 74, 77) else 3 if z == 78 else 6, 17) if not k.empty(x, j, z))
        lamp(k, x, y - 1, z, drop=drop)
    k.set(-17, 5, 76, LAMP).set(-20, 5, 76, LAMP).set(-29, 5, 81, LAMP).set(-20, 5, 72, LAMP)
    signs(k)
    k.marker('fish_hall.door', -13, 1, CZ, 'east')
    k.station('fishmonger', -28, 1, CZ, 'east')
    k.mark('hanging_fish', -23, 1, CZ).mark('eye_room', -19, 7, 73)
    k.entrance(-14, 1, CZ).entrance(-24, 1, 68).entrance(-24, 1, 84)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
