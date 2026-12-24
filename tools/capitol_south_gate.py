"""The South Gate. Two copper golems as tall as towers stand on both sides of the avenue and hold a board between them with the city's name in lights, once for those who come and
once for those who leave. The avenue runs through two arches under the board. A stair climbs in each golem to the room over the avenue, to the walk on the city's wall and to
the guard room in the head, and from there a ladder goes up the rod to a lookout in the ball."""

import math
import sys

from capitol_south import BARS, BASE, CU, FROG, GOLD, LAMP, TRIM, Quarter, lamp, plate, pot, seat
from joinery import letters

GLASS = 'light_blue_stained_glass'
WALL = 'polished_calcite_bricks'
AGE = ('waxed_oxidized_', 'waxed_weathered_', 'waxed_exposed_', 'waxed_')
MID = 147                       # the line between town and country, down the middle of everything


def skin(y, x=0, z=0, cut=False):
    """Copper that is green at the feet and bright at the head, in stains and not in bands."""
    v = (y - 5) / 6.2 + 0.55 * math.sin(x * 0.8 + y * 0.45) * math.cos(z * 0.7 - y * 0.3)
    age = AGE[max(0, min(3, int(v)))]
    return age + ('cut_copper' if cut else 'copper' if age != 'waxed_' else 'copper_block')


def shell(k, x0, y0, z0, x1, y1, z1, inside='air', seams=()):
    """A hollow box of copper plates with its edges in cut copper."""
    x0, x1 = min(x0, x1), max(x0, x1)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                n = (x in (x0, x1)) + (y in (y0, y1)) + (z in (z0, z1))
                if n:
                    k.set(x, y, z, skin(y, x, z, n > 1 or y in seams))
                elif inside:
                    k.set(x, y, z, inside)


def golem(k, s):
    """One of the two. s is its side of the avenue."""
    X = lambda a: s * a  # noqa: E731
    out, home = ('east', 'west') if s > 0 else ('west', 'east')
    # Feet, legs with the way between them, belly.
    for a0, a1 in ((8, 11), (14, 17)):
        k.fill(X(a0), 0, 142, X(a1), 1, 152, BASE).fill(X(a0), 2, 142, X(a1), 2, 142, 'polished_tuff_slab').fill(X(a0), 2, 152, X(a1), 2, 152, 'polished_tuff_slab')
    shell(k, X(8), 0, 143, X(17), 17, 151, seams=(9, 13))
    k.fill(X(8), 0, 143, X(17), 0, 151, 'polished_tuff')
    k.fill(X(8), 1, 143, X(8), 1, 151, BASE).fill(X(17), 1, 143, X(17), 1, 151, BASE).fill(X(8), 1, 151, X(17), 1, 151, BASE).fill(X(8), 1, 143, X(17), 1, 143, BASE)
    for z, o in ((143, -1), (151, 1)):
        k.fill(X(12), 1, z, X(13), 8, z, 'air').fill(X(12), 4, z - o, X(13), 8, z - o, 'waxed_oxidized_cut_copper').fill(X(12), 1, z - o, X(13), 3, z - o, 'air')
        k.fill(X(12), 0, z + o, X(13), 0, z - o, 'polished_tuff').set(X(12), 8, z, LAMP).set(X(13), 8, z, LAMP)
    k.fill(X(12), 1, 150, X(13), 3, 150, 'waxed_oxidized_copper_bars').fill(X(12), 1, 151, X(13), 1, 151, 'moss_block').set(X(12), 2, 151, 'azalea').set(X(13), 2, 151, 'flowering_azalea')
    # The arm that hangs, with its hand by the wall.
    k.fill(X(18), 15, 143, X(20), 17, 148, skin(15, cut=True))
    for y in range(7, 18):
        for a in range(18, 21):
            for z in range(144, 148):
                k.set(X(a), y, z, 'waxed_copper_block' if y < 10 else skin(y, a, z, y in (10, 14)))
    for z in (144, 146):
        k.set(X(20), 7, z, 'air').set(X(19), 7, z, 'air').set(X(18), 7, z, 'air')
    head(k, s, X, out, home)
    rod(k, X)
    # The end of the city's wall and the way out onto it.
    k.fill(X(18), 0, 149, X(20), 1, 153, BASE).fill(X(18), 2, 149, X(20), 5, 153, WALL).fill(X(18), 6, 149, X(20), 6, 153, TRIM)
    k.fill(X(18), 7, 153, X(20), 7, 153, TRIM).set(X(20), 8, 153, CU).set(X(18), 8, 153, CU).set(X(19), 8, 153, 'calcite_wall').fill(X(18), 7, 149, X(20), 7, 149, BARS).fill(X(20), 0, 154, X(18), 3, 154, BASE)
    k.fill(X(17), 7, 150, X(17), 9, 151, 'air').fill(X(17), 6, 150, X(17), 6, 151, TRIM).fill(X(16), 7, 150, X(16), 9, 150, 'air').fill(X(17), 10, 150, X(17), 10, 151, CU).fill(X(18), 3, 154, X(20), 3, 154, 'polished_tuff_slab')
    stairs(k, X, out, home)


def head(k, s, X, out, home):
    """Four eyes, two noses and a room."""
    shell(k, X(7), 17, 141, X(18), 25, 153, seams=(22,))
    k.fill(X(8), 17, 142, X(17), 17, 152, 'spruce_planks').fill(X(7), 17, 141, X(18), 17, 141, skin(18, cut=True)).fill(X(7), 17, 153, X(18), 17, 153, skin(18, cut=True)).fill(X(18), 17, 142, X(18), 17, 152, skin(18, cut=True))
    for z, o in ((141, -1), (153, 1)):
        k.fill(X(8), 18, z, X(17), 24, z, 'waxed_exposed_copper').fill(X(7), 18, z, X(7), 25, z, 'waxed_cut_copper').fill(X(18), 18, z, X(18), 25, z, 'waxed_cut_copper')
        for a, shine in ((9, 9), (15, 16)):
            k.fill(X(a - 1), 19, z, X(a + 2), 23, z, 'waxed_oxidized_cut_copper').fill(X(a), 20, z, X(a + 1), 22, z, GLASS).set(X(shine), 22, z, 'white_stained_glass')
            k.fill(X(a - 1), 24, z + o, X(a + 2), 24, z + o, 'waxed_cut_copper_slab[type=bottom]')
        # The nose, bright from all who touched it when the head still stood on the ground.
        k.fill(X(11), 18, z, X(14), 22, z, 'waxed_copper_block').fill(X(11), 18, z + o, X(14), 20, z + o, 'waxed_copper_block')
        k.fill(X(11), 21, z + o, X(14), 21, z + o, 'waxed_cut_copper_stairs[facing=%s]' % ('south' if o < 0 else 'north'))
    # Ears are vents, and there is a way out to the terrace.
    k.fill(X(18), 20, 145, X(18), 22, 149, 'waxed_copper_grate').fill(X(18), 21, 146, X(18), 21, 148, GLASS)
    k.fill(X(7), 18, 146, X(7), 20, 148, 'air').fill(X(7), 21, 145, X(7), 21, 149, 'waxed_oxidized_cut_copper').fill(X(7), 17, 142, X(7), 17, 152, TRIM)
    furnish = (barracks, armoury)[s < 0]
    furnish(k, X, out, home)
    for a, z in ((10, 144), (15, 144), (10, 150), (15, 150)):
        lamp(k, X(a), 24, z, drop=1)


def rod(k, X):
    """The rod is hollow and so is the ball on it."""
    shell(k, X(11), 26, 145, X(14), 31, 148)
    shell(k, X(10), 31, 144, X(15), 36, 149, seams=())
    k.fill(X(12), 25, 146, X(13), 31, 147, 'air').fill(X(13), 31, 146, X(13), 31, 147, 'waxed_cut_copper').fill(X(12), 31, 147, X(12), 31, 147, 'waxed_cut_copper')
    k.fill(X(11), 18, 146, X(11), 25, 146, 'waxed_cut_copper').fill(X(12), 18, 146, X(12), 31, 146, 'ladder[facing=%s]' % ('east' if X(1) > 0 else 'west'))
    for a in range(11, 15):
        k.set(X(a), 33, 144, GLASS).set(X(a), 33, 149, GLASS)
        k.set(X(10), 33, 134 + a, GLASS).set(X(15), 33, 134 + a, GLASS)
    k.set(X(13), 36, 147, FROG).set(X(14), 32, 148, 'spruce_stairs[facing=south]').set(X(14), 32, 145, 'barrel[facing=up]').set(X(14), 33, 145, 'lantern')


def stairs(k, X, out, home):
    """Three flights round the inside of the belly, with a landing at the height of the wall's walk."""
    step = 'polished_andesite_stairs[facing=%s]'
    wide = lambda a, y, z0, z1, way: k.fill(X(a), y, z0, X(a), y, z1, step % way)  # noqa: E731
    k.fill(X(9), 11, 144, X(16), 11, 150, 'spruce_planks').fill(X(15), 6, 144, X(16), 6, 150, 'spruce_planks')
    k.fill(X(10), 11, 144, X(14), 11, 145, 'air').fill(X(11), 17, 149, X(15), 17, 150, 'air')
    for i in range(6):
        wide(9 + i, 1 + i, 149, 150, out)
        k.fill(X(9 + i), 0, 149, X(9 + i), i, 150, 'polished_andesite')
        wide(10 + i, 12 + i, 149, 150, out)
        if i:
            k.fill(X(10 + i), 12, 149, X(10 + i), 11 + i, 150, 'spruce_planks')
    for i in range(5):
        wide(14 - i, 7 + i, 144, 145, home)
        k.fill(X(14 - i), 6 + i, 144, X(14 - i), 6 + i, 145, 'spruce_planks')
    k.fill(X(14), 7, 146, X(14), 7, 148, 'spruce_fence').fill(X(10), 12, 146, X(14), 12, 146, 'spruce_fence').fill(X(11), 18, 148, X(15), 18, 148, 'spruce_fence').set(X(10), 18, 148, 'spruce_fence').set(X(10), 18, 149, 'spruce_fence').set(X(10), 18, 150, 'spruce_fence')
    k.set(X(14), 8, 146, 'lantern').set(X(14), 13, 146, 'lantern').set(X(16), 1, 147, 'barrel[facing=up]').set(X(16), 2, 147, 'lantern').set(X(15), 1, 147, 'barrel[facing=north]').set(X(16), 1, 146, 'hay_block[axis=x]')
    k.fill(X(9), 5, 147, X(9), 5, 147, 'spruce_slab[type=top]').set(X(9), 4, 147, LAMP).set(X(9), 10, 147, LAMP)
    # The way over to the room above the avenue, and a slit of light on each floor.
    k.fill(X(6), 12, 146, X(8), 14, 148, 'air').fill(X(6), 11, 146, X(8), 11, 148, 'spruce_planks')
    for y in (4, 5, 13, 14):
        k.set(X(17), y, 146, GLASS).set(X(17), y, 147, GLASS) if y > 9 else k.set(X(10), y, 143, GLASS).set(X(15), y, 143, GLASS)


def barracks(k, X, out, home):
    """Where the guard sleeps: bunks along the back, a stove, a table with a game left on it."""
    for z in (143, 145):
        for y in (18, 20):
            k.set(X(17), y, z, 'light_blue_bed[facing=%s,part=head]' % out).set(X(16), y, z, 'light_blue_bed[facing=%s,part=foot]' % out)
        k.fill(X(16), 19, z, X(17), 19, z, 'spruce_slab[type=top]').set(X(17), 18, z + 1, 'barrel[facing=%s]' % home)
    k.set(X(15), 18, 145, 'air').set(X(17), 19, 144, 'potted_poppy').fill(X(17), 18, 147, X(17), 18, 148, 'spruce_planks')
    k.set(X(17), 18, 151, 'smoker[facing=%s,lit=true]' % home).fill(X(17), 19, 151, X(17), 24, 151, 'polished_blackstone_wall').set(X(17), 18, 152, 'stripped_spruce_log[axis=x]').set(X(17), 19, 152, 'stripped_spruce_log[axis=x]').set(X(16), 18, 152, 'stripped_spruce_log[axis=z]')
    k.set(X(9), 18, 143, 'spruce_stairs[facing=north]').set(X(9), 18, 144, 'spruce_slab[type=top]').set(X(9), 19, 144, 'candle[candles=2,lit=true]').set(X(9), 18, 145, 'spruce_stairs[facing=south]').set(X(10), 18, 144, 'spruce_slab[type=top]').set(X(10), 18, 143, 'spruce_stairs[facing=north]')
    k.set(X(8), 18, 151, 'water_cauldron[level=3]').set(X(8), 18, 152, 'barrel[facing=up]').set(X(8), 19, 152, 'decorated_pot')


def armoury(k, X, out, home):
    """Where its things are kept: targets, a grindstone, racks and the bell."""
    for z in (143, 144, 145):
        k.fill(X(17), 18, z, X(17), 20, z, 'stripped_spruce_log[axis=y]')
    k.set(X(17), 21, 144, 'waxed_copper_bulb[lit=true]').set(X(17), 19, 143, 'target').set(X(17), 19, 145, 'target')
    k.set(X(16), 18, 147, 'smithing_table').set(X(17), 18, 147, 'anvil[facing=north]').set(X(17), 18, 148, 'grindstone[face=floor,facing=%s]' % home)
    for i, z in enumerate((150, 151, 152)):
        k.fill(X(17), 18, z, X(17), 20, z, 'barrel[facing=%s]' % home)
    k.set(X(17), 19, 151, 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_4_occupied=true]' % home).set(X(16), 18, 152, 'barrel[facing=up]')
    k.set(X(9), 18, 143, 'spruce_slab[type=top]').set(X(10), 18, 143, 'spruce_slab[type=top]').set(X(9), 19, 143, 'candle[candles=3,lit=true]').set(X(9), 18, 144, 'spruce_stairs[facing=south]').set(X(8), 18, 143, 'barrel[facing=up]').set(X(8), 19, 143, 'potted_fern')
    k.set(X(8), 18, 151, 'spruce_fence').set(X(8), 19, 151, 'bell[attachment=floor,facing=%s]' % home).set(X(8), 18, 152, 'spruce_planks')


def gates(k):
    """The avenue's own part: white piers, an arch to each side with a portcullis drawn up in one and great doors laid back in the other, and a higher vault between them."""
    for x in range(-7, 8):
        for z in range(140, 155):
            a = abs(x)
            end = z in (140, 154)
            arch = not 145 <= z <= 149
            for y in range(0, 12):
                r = math.hypot(a, max(0, y - 5))
                if y == 0:
                    k.set(x, 0, z, ('polished_tuff' if a > 4 else TRIM if a == 4 else 'polished_andesite' if (x + z) % 2 else 'stone_bricks') if a <= 5 else BASE)
                elif a > 5 or arch and r > 5.6 or y == 11:
                    if end and (y > 10 or a > 7):
                        continue
                    ring = arch and 5.6 < r <= 6.9 and y > 4
                    k.set(x, y, z, BASE if y <= 2 else TRIM if ring and (end or z in (144, 150)) or y == 4 and a > 5 else 'calcite' if ring else WALL)
    k.set(0, 11, 141, GOLD).set(0, 11, 153, GOLD)
    # The portcullis with its teeth, and the leaves of the inner gate in their niches.
    for x in range(-5, 6):
        k.fill(x, 9 if x % 2 else 8, 152, x, 11, 152, 'iron_bars')
        if math.hypot(x, 9 - 5) > 5.6:
            k.fill(x, 8, 152, x, 10, 152, TRIM)
    for s in (-1, 1):
        for z in range(145, 150):
            k.fill(s * 6, 1, z, s * 6, 9, z, 'dark_oak_planks').set(s * 6, 3, z, 'waxed_oxidized_cut_copper').set(s * 6, 7, z, 'waxed_oxidized_cut_copper')
        k.fill(s * 6, 1, 147, s * 6, 9, 147, 'dark_oak_log[axis=y]').set(s * 6, 5, 146, GOLD).set(s * 6, 5, 148, GOLD).fill(s * 6, 10, 145, s * 6, 10, 149, TRIM)
        k.fill(s * 5, 10, 145, s * 5, 10, 149, 'smooth_quartz_stairs[facing=%s,half=top]' % ('east' if s > 0 else 'west'))
        for z in (142, 151):
            if not k.empty(s * 5, 8, z):
                k.set(s * 5, 7, z, LAMP)
    for z in (142, 147, 152):
        k.set(-4, 0, z, FROG).set(4, 0, z, FROG)
    # Glass in the floor of the room above, and a ring of lamps under it.
    for x, z in ((-3, 147), (3, 147), (0, 145), (0, 149)):
        lamp(k, x, 10, z, drop=1)


def board(k):
    """The board with the letters on both faces, the room in it and the terrace on it."""
    for z0, z1, face in ((141, 142, 141), (152, 153, 153)):
        k.fill(-15, 11, z0, 15, 17, z1, 'waxed_oxidized_copper')
        k.fill(-15, 11, face, 15, 11, face, TRIM).fill(-15, 17, face, 15, 17, face, TRIM).fill(-15, 11, face, -15, 17, face, TRIM).fill(15, 11, face, 15, 17, face, TRIM)
        for x in (-15, 15):
            k.set(x, 11, face, GOLD).set(x, 17, face, GOLD)
    letters(k, -13, 12, 153, 'CAPITOL', 'pearlescent_froglight[axis=y]', 'south')
    letters(k, 13, 12, 141, 'CAPITOL', 'pearlescent_froglight[axis=y]', 'north')
    k.fill(-7, 11, 143, 7, 11, 151, 'spruce_planks').fill(-7, 17, 143, 7, 17, 151, 'polished_andesite').fill(-5, 12, 143, 5, 16, 151, 'air')
    for x in range(-3, 4):
        k.set(x, 11, 146, GLASS).set(x, 11, 148, GLASS)
    for s in (-1, 1):
        k.fill(s * 6, 12, 143, s * 7, 16, 151, WALL).fill(s * 6, 12, 146, s * 8, 14, 148, 'air').fill(s * 6, 15, 145, s * 6, 15, 149, 'dark_oak_log[axis=z]')
        for z in (144, 147, 150):
            k.fill(s * 5, 16, z, 0, 16, z, 'stripped_dark_oak_log[axis=x]')
        # Hands on the upper edge of the board, on both faces.
        for z0, z1 in ((140, 143), (151, 154)):
            k.fill(s * 4, 18, z0, s * 6, 19, z1, 'waxed_copper_block').set(s * 5, 19, z0, 'waxed_cut_copper').set(s * 5, 19, z1, 'waxed_cut_copper')
            k.fill(s * 4, 17, z0 if z0 == 140 else z1, s * 6, 17, z0 if z0 == 140 else z1, 'waxed_copper_block')
    # The room over the avenue: the winch, a table with the roads on it and racks.
    k.fill(-5, 12, 151, -4, 13, 151, 'dark_oak_planks').wheel(0, 14, 150, 1.5, 'z', 'dark_oak_planks', 'dark_oak_planks', 'waxed_copper_block')
    k.set(-2, 12, 150, 'dark_oak_log[axis=y]').set(2, 12, 150, 'dark_oak_log[axis=y]').set(-2, 13, 150, 'dark_oak_fence').set(2, 13, 150, 'dark_oak_fence').fill(-3, 14, 150, -2, 14, 150, 'iron_chain[axis=x]').fill(2, 14, 150, 3, 14, 150, 'iron_chain[axis=x]')
    k.table(-1, 12, 144, 3, 1, 'dark_oak').set(0, 13, 144, 'lantern')
    k.set(-3, 12, 144, 'cartography_table').chair(0, 12, 145, 'north', 'dark_oak_stairs').set(4, 12, 144, 'barrel[facing=up]').set(5, 12, 144, 'barrel[facing=south]').set(5, 13, 144, 'decorated_pot').set(-5, 12, 144, 'chiseled_bookshelf[facing=south,slot_1_occupied=true,slot_3_occupied=true]')
    k.set(4, 12, 150, 'barrel[facing=north]').set(5, 12, 150, 'barrel[facing=north]').set(5, 13, 150, 'barrel[facing=north]').set(-5, 12, 150, 'smithing_table').set(-4, 12, 150, 'grindstone[face=floor,facing=north]')
    for x in (-4, 4):
        k.set(x, 15, 147, LAMP).set(x, 16, 147, 'stripped_dark_oak_log[axis=x]')
    terrace(k)


def terrace(k):
    for x in range(-6, 7):
        for z in range(142, 153):
            if k.empty(x, 18, z) or z not in (142, 152):
                k.set(x, 17, z, TRIM if z in (143, 151) or abs(x) == 6 else CU if abs(x) <= 1 and abs(z - MID) <= 1 else 'polished_andesite')
        for z in (141, 153):
            k.soft(x, 18, z, 'calcite_wall' if x % 3 else TRIM)
            if x % 3 == 0 and k.empty(x, 19, z):
                k.set(x, 19, z, CU + '_slab')
    # The flag, seats round it and lanterns on the wall.
    k.set(0, 18, MID, 'chiseled_quartz_block').set(0, 19, MID, TRIM).fill(0, 20, MID, 0, 32, MID, 'waxed_oxidized_copper_bars').set(0, 33, MID, GOLD)
    for i in range(8):
        for j in range(5):
            y = 31 - j - round(0.8 * math.sin(i * 0.8))
            k.set(1 + i, y, MID, 'light_blue_wool' if j in (0, 4) or i == 0 else 'white_wool' if (i, j) not in ((3, 1), (4, 1), (2, 2), (5, 2), (3, 3), (4, 3)) else 'cyan_wool')
    for x, way in ((-2, 'west'), (2, 'east')):
        seat(k, x, 18, MID - 1 if way == 'east' else MID + 1, way, 3, 'dark_oak_stairs')
    for x in (-3, 3):
        for z in (143, 151):
            k.soft(x, 18, z, 'waxed_oxidized_copper_lantern[hanging=false]')
    pot(k, 0, 18, 143)
    pot(k, 0, 18, 151, 'flowering_azalea')


def signs(k):
    plate(k, 6, 3, 155, 'south', 'THE CAPITOL', 'South Gate', 'Welcome')
    plate(k, -6, 3, 155, 'south', 'THE CAPITOL', 'Straight on to', 'the great hall', 'and the trains')
    plate(k, 6, 3, 139, 'north', 'SOUTH GATE', 'Beyond this', 'you look after', 'yourself')
    plate(k, -6, 3, 139, 'north', 'SOUTH GATE', 'Bring food and', 'a bed')
    for s, words in ((1, ('GUARD ROOM', 'Stairs to the', 'wall, the view', 'and the bunks')), (-1, ('ARMOURY', 'Stairs to the', 'wall and the', 'view on top'))):
        plate(k, s * 11, 3, 142, 'north', *words)
    plate(k, 5, 14, 145, 'west', 'WINCH ROOM', 'Look through', 'the floor')
    k.marker('south_gate.door', 0, 1, 139, 'north')


def main():
    k = Quarter('capitol_south_gate')
    gates(k)
    for s in (-1, 1):
        golem(k, s)
    board(k)
    for s in (-1, 1):
        # Bollards where the avenue narrows.
        k.fill(s * 7, 0, 138, s * 7, 1, 138, BASE).set(s * 7, 2, 138, 'polished_tuff_wall').set(s * 7, 3, 138, 'waxed_oxidized_copper_lantern[hanging=false]')
    signs(k)
    k.mark('view', 0, 18, 145).mark('guard_room', 0, 12, 147)
    k.entrance(0, 1, 140).entrance(0, 1, 154).entrance(12, 1, 143).entrance(-12, 1, 143)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
