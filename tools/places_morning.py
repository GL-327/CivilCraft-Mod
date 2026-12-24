"""The places of The Morning, copy A1. It is ten past eight, somebody has only just gone out of every room, and what they left on the table and on the line is as large as a house.

  morning_bakery           a tin loaf as long as a street. Three slices are off it, the knife is halfway through the fourth and nobody is holding it
  morning_garden           the washing is out: a shirt, pyjama trousers, a sheet and one sock on a line forty blocks up, and a tub of suds to fall into
  morning_subject_kitchen  the kitchen it was all made from, as a mouse knows it
  morning_thin_house       a terrace with one house taken out of it. Its wallpaper, its stairs and its fires are still on the neighbours' walls
  morning_post             the Division's camp in a tartan slipper. The other one lies on its side
  morning_landing          the landing at the top of the stairs with a grandfather clock at the end of it, and what is in the clock
  morning_egg              breakfast: a boiled egg with its top off, a soldier of toast that leads up into it and the salt
  morning_front_door       the front door on its own, not quite shut, with the milk on the step and the coats on the other side of it
"""

import math

from craft import DIRS, LEFT, RIGHT
from places_giant import TAU, Giant, brick, cells, grain, inside, lerp, letters, outof, rod, rounded, seed, spun, turned  # noqa: F401
from places_giant import carve, festoon, helix, pipe, pixels, sheet, smooth, twine, winding  # noqa: F401

TURF, ROOF, HEARTH, FLAG = 'cc:striped_turf', 'cc:roof_tile', 'cc:hearth_tile', 'cc:wet_flag'
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
LAWN = {TURF: 6, 'grass_block': 1}
CRUMB = {'smooth_sandstone': 8, 'end_stone': 1, 'bone_block': 2}
BOARD = ['oak_planks', 'stripped_oak_log[axis=x]', 'oak_planks', 'stripped_oak_wood[axis=x]']


def draw(c):
    for place in (bakery, garden, kitchen, thin_house, post, landing, egg, front_door):
        place(c)


def ten_past(cx, cy, r):
    """The two hands of a clock at ten past eight, as lines from its middle: across to the right of a reader and up."""
    out = []
    for turn, far in (((8 + 10 / 60) / 12, 0.52), (10 / 60, 0.8)):
        a = turn * TAU
        out.append(((cx, cy), (cx + math.sin(a) * r * far, cy + math.cos(a) * r * far)))
    return out


# the loaf

def _slice(v, h, high=26.0):
    """The cut of a tin loaf: v from its middle, h over the board. 0 and less is bread."""
    if h < 0 or h > high:
        return 1.0
    if h <= 15:
        return abs(v) - 11.4 - h * 0.09
    t = (h - 15) / (high - 14.6)
    return abs(v) - (14.1 * max(0.0, 1 - t ** 2.3) ** (1 / 2.3) if h > 16 else 13.4)


def _crust(h, x, z, x1=99):
    """What a loaf is baked to at a height over the board: pale over the tin's rim, darkest on its crown."""
    g = grain(x, h, z, 1.4)
    if h < 1.5:
        return 'terracotta'
    if h < 12.5:
        return 'packed_mud' if g > 0.42 else 'mud_bricks' if g < -0.5 else 'brown_mushroom_block'
    if h < 16:
        return 'stripped_jungle_wood[axis=x]' if g > -0.1 else 'jungle_planks'
    if h < 20:
        return 'terracotta' if g > -0.2 else 'brown_mushroom_block'
    return 'orange_terracotta' if g > 0.25 else 'terracotta' if g > -0.35 else 'stripped_acacia_wood[axis=x]'


PRETZEL = ('.###.###.', '#...#...#', '#...#...#', '#..#.#..#', '.##...##.', '..#...#..', '...###...')


def bakery(c):
    k = Giant(c.build('morning_bakery', (98, 41, 72), 'the bakers on the corner: the first batch is out, the knife is halfway through the fourth slice and whoever was holding it has only just gone through to the back'))
    mid = 26
    # The board it lies on, with its hole to hang it up by.
    edge = rounded([(5, 9), (30, 7), (60, 8), (88, 8), (92, 12), (92, 21), (97, 23), (97, 29), (92, 31), (91, 43), (60, 46), (30, 45), (5, 45), (3, 26)], 5)
    k.flat(edge, 0, 1, lambda x, y, z: BOARD[(z // 3) % 4] if (x // 11 + z // 3) % 7 else 'spruce_planks')
    for x in range(98):
        for z in range(72):
            if k.get(x, 1, z) and any(k.empty(x + a, 1, z + b) for a, b in DIRS.values()):
                k.set(x, 1, z, 'spruce_slab[type=bottom]')
    k.hollow((92, 1, 24, 96, 1, 28), lambda x, y, z: math.hypot(x - 94, z - 26) - 1.3)
    k.lawn(LAWN, lambda x, z: max(abs(x - 48) / 49, abs(z - 33) / 37), edge=6)

    # The loaf. Its left end is crust and its right end is where the knife has been. The tin had ribs.
    def loaf(x, y, z):
        cap = max(0.0, (17 - x) / 9.4) if y > 16 else max(0.0, (10.2 - x) / (1.9 if y > 3 and z % 6 < 3 else 1.0))
        if x > 44 or cap > 1:
            return 1.0
        rib = 0.9 if 3 < y < 16 and x % 6 < 3 else 0
        return _slice((z - mid) / max(0.08, (1 - cap ** 2.3) ** (1 / 2.3)) if y > 16 else z - mid, y - 2) - rib

    def crust(x, y, z):
        if x > 43.5:
            return CRUMB
        if y > 24 and abs(z - mid + math.sin(x * 0.5) * 1.3) < 1.6 and x < 37:
            return ['smooth_sandstone', 'smooth_sandstone', 'honeycomb_block', 'stripped_jungle_wood[axis=x]']
        return 'white_terracotta' if y > 21 and grain(x, y, z + 40, 1.7) > 0.52 else _crust(y - 2, x, z)
    k.solid((6, 2, 8, 44, 29, 44), loaf, [crust, lambda x, y, z: CRUMB if x > 42 else ['smooth_sandstone', 'brown_mushroom_block']], CRUMB)
    # Bubbles in the cut face. The deep ones are windows.
    for y, z, r in ((22, 19, 1.4), (17, 33, 1.7), (24, 29, 1.2), (19, 25, 0.9), (6, 17, 1.1), (15, 37, 1.0), (11, 15.5, 1.2)):
        k.hollow((42, y - 3, int(z) - 3, 44, y + 3, int(z) + 3), lambda a, b, d: math.dist((a, b, d), (44.6, y, z)) - r - 0.6)

    # Inside: the shop by the cut face, the bakehouse behind it and the bakers' beds over both.
    k.fill(12, 1, 17, 36, 1, 35, HEARTH)
    k.air(12, 2, 17, 36, 8, 35).fill(12, 9, 17, 36, 9, 35, ['birch_planks', 'birch_planks', 'stripped_birch_log[axis=z]'])
    k.air(13, 10, 18, 36, 15, 34)
    for x in (15, 21, 27, 33):
        k.fill(x, 8, 17, x, 8, 35, 'stripped_spruce_log[axis=z]').fill(x, 15, 18, x, 15, 34, 'stripped_spruce_log[axis=z]')
    # The way in through the bread, wide enough for a cart, with what is on sale in the bubbles beside it.
    k.hollow((36, 2, 20, 44, 9, 32), lambda x, y, z: max(math.hypot(z - mid, max(0, y - 4.4)) - 3.3, 0))
    for z in (22, 30):
        for x in (38, 41):
            s = 1 if z > mid else -1
            k.hollow((x - 1, 3, z - 2, x + 1, 5, z + 2), lambda a, b, d: math.dist((a, b, d), (x, 4, z + s * 0.6)) - 1.3)
            k.set(x, 3, z + s, 'hay_block[axis=x]' if x == 38 else 'cake').set(x, 4, z + s, 'candle[candles=3,lit=true]' if x == 38 else 'air')
    for z in range(21, 32):
        cloth = 'red_wool' if z % 2 else 'white_wool'
        k.set(45, 9, z, cloth).set(46, 8, z, cloth).set(47, 7, z, cloth)
    for z in (21, 31):
        k.fill(47, 2, z, 47, 6, z, 'birch_fence').set(46, 2, z, 'barrel[facing=up]').set(46, 3, z, 'potted_red_tulip')
    # The front on the street: a door, three windows, an awning over all of it and the sign of the trade.
    for x in (15, 21, 33):
        k.air(x - 1, 3, 36, x + 1, 6, 40).fill(x - 1, 3, 37, x + 1, 6, 37, 'glass_pane').fill(x - 1, 2, 38, x + 1, 2, 40, 'spruce_planks').fill(x - 2, 3, 38, x - 2, 6, 38, 'mud_bricks').fill(x + 2, 3, 38, x + 2, 6, 38, 'mud_bricks')
        for i in (-1, 0, 1):
            k.set(x + i, 3, 38, ['hay_block[axis=x]', 'cake', 'hay_block[axis=z]', 'potted_oxeye_daisy'][(x + i) % 4])
    k.air(26, 2, 35, 29, 5, 40).fill(26, 6, 36, 29, 6, 40, 'spruce_planks').fill(25, 2, 40, 25, 6, 40, 'stripped_spruce_log[axis=y]').fill(30, 2, 40, 30, 6, 40, 'stripped_spruce_log[axis=y]')
    k.door(27, 2, 37, 'south', 'spruce_door', double=True, opened=True).fill(26, 2, 37, 26, 5, 37, 'spruce_planks').fill(29, 2, 37, 29, 5, 37, 'spruce_planks').fill(27, 4, 37, 28, 5, 37, 'glass_pane')
    for x in range(12, 38):
        cloth = 'red_wool' if (x // 2) % 2 else 'white_wool'
        for j in range(4):
            k.soft(x, 9 - j, 40 + j, cloth)
        k.set(x, 5, 43, cloth if x % 2 else 'air')
    for x in (12, 37):
        k.fill(x, 2, 43, x, 4, 43, 'birch_fence')
    for i, row in enumerate(PRETZEL):
        for j, dot in enumerate(row):
            if abs(i - 3) + abs(j - 4) < 7:
                k.fill(21 + j, 18 - i, 39, 21 + j, 18 - i, 40, 'white_terracotta')
                k.set(21 + j, 18 - i, 41, 'brown_terracotta' if dot == '#' else 'air')
    k.crates(31, 2, 41, 5, ('barrel[facing=up]', 'hay_block[axis=x]', 'composter')).set(24, 2, 42, 'spruce_stairs[facing=north]').set(23, 2, 42, 'spruce_stairs[facing=north]').set(16, 2, 42, 'potted_red_tulip')
    # The shop: a counter from wall to wall with one gap in it, a till, and the shelves behind.
    k.fill(30, 2, 18, 30, 2, 34, 'birch_planks').fill(30, 3, 18, 30, 3, 34, 'smooth_quartz_slab[type=top]').air(30, 2, 26, 30, 3, 27)
    k.set(30, 4, 21, 'note_block').set(30, 4, 23, 'cake[bites=2]').set(30, 4, 30, 'cake').set(30, 4, 33, 'candle[candles=4,lit=true]').set(30, 4, 19, 'potted_dandelion')
    for z in list(range(18, 25)) + list(range(29, 33)):
        for y in (2, 4, 6):
            k.set(24, y, z, 'birch_slab[type=top]').set(24, y + 1, z, ['hay_block[axis=x]', 'hay_block[axis=z]', 'air', 'decorated_pot[facing=east]'][(z * 3 + y) % 4])
        k.fill(23, 2, z, 23, 8, z, 'mud_bricks')
    k.fill(23, 5, 25, 23, 8, 28, 'mud_bricks').fill(23, 2, 33, 23, 8, 35, 'mud_bricks')
    k.fill(33, 2, 18, 35, 2, 18, 'birch_stairs[facing=north]').table(33, 2, 21, 2, 2, 'birch', ('potted_oxeye_daisy',)).chair(35, 2, 21, 'west', 'birch_stairs').chair(33, 2, 23, 'north', 'birch_stairs')
    k.lamps(6, (27, 22), (27, 30), (33, 22), (33, 30))
    # The bakehouse: three ovens still going, dough on the table under its cloth, racks and sacks.
    for z in (20, 26, 32):
        k.fill(12, 2, z - 2, 14, 7, z + 2, 'bricks').fill(13, 3, z - 1, 14, 4, z + 1, 'air').fill(13, 3, z - 1, 13, 3, z + 1, 'campfire[lit=true]')
        k.set(14, 5, z - 1, 'brick_stairs[facing=north,half=top]').set(14, 5, z + 1, 'brick_stairs[facing=south,half=top]').set(14, 5, z, 'air').fill(15, 2, z - 1, 15, 2, z + 1, 'brick_slab[type=bottom]')
        k.set(14, 6, z, 'chiseled_stone_bricks')
    k.fill(10, 3, 25, 12, 33, 27, 'bricks').air(11, 4, 26, 11, 33, 26).set(11, 33, 26, 'campfire[lit=true,signal_fire=true]').ring(9, 31, 24, 13, 31, 28, 'brick_wall')
    k.fill(18, 2, 24, 20, 2, 30, 'spruce_planks').fill(18, 3, 24, 20, 3, 30, 'spruce_slab[type=bottom]').fill(18, 3, 25, 20, 3, 27, 'white_concrete').set(19, 4, 26, 'white_concrete').set(19, 3, 29, 'hay_block[axis=x]').set(18, 4, 25, 'white_carpet')
    for x, z in ((17, 34), (18, 34), (19, 34), (18, 35), (22, 34), (22, 33), (18, 33)):
        k.set(x, 2, z, 'white_wool')
    k.set(18, 3, 34, 'white_wool').set(20, 2, 34, 'barrel[facing=up]').set(21, 2, 35, 'barrel[facing=north]').set(22, 2, 21, 'water_cauldron[level=3]').set(22, 2, 22, 'composter')
    k.lamps(6, (17, 23), (17, 29), (21, 32))
    # Up to the beds along the north wall.
    k.flight(14, 2, 17, 'east', 8, 2, 'birch_stairs', head=7)
    k.fill(14, 10, 19, 21, 10, 19, 'birch_fence')
    for i, x in enumerate((15, 18, 24, 27, 30)):
        k.bed(x, 10, 32, 'south', ['white', 'yellow', 'white', 'red', 'white'][i]).set(x + 1, 10, 33, 'barrel[facing=up]').set(x + 1, 11, 33, ['candle[candles=2,lit=true]', 'flower_pot', 'candle[lit=true]', 'potted_cornflower', 'flower_pot'][i])
    k.rug(17, 23, 29, 29, 10, 'red', 'white').table(21, 10, 25, 4, 2, 'birch', ('cake[bites=1]', 'flower_pot', 'candle[candles=3,lit=true]'), 'birch_stairs')
    k.desk(34, 10, 20, 'south', 3, 'birch').set(33, 10, 33, 'water_cauldron[level=2]').lamps(13, (17, 26), (28, 26), (33, 30))
    for y, z in ((12, 21), (12, 26), (13, 31)):
        k.hollow((36, y - 2, z - 2, 44, y + 2, z + 2), lambda a, b, d: math.hypot(b - y, d - z) - 1.35)
        k.fill(43, y - 1, z - 1, 43, y + 1, z + 1, 'glass_pane').set(37, y - 1, z, LAMP)
    # The bubbles over the loft: one leads to the next and the last one to the crust.
    way = [(16, 18.5, 24, 3.0), (21, 19, 28.5, 3.2), (26.5, 20, 24, 3.4), (31.5, 22, 28, 3.4)]
    for i, (x, y, z, r) in enumerate(way):
        k.hollow((int(x) - 5, int(y) - 4, int(z) - 5, int(x) + 5, int(y) + 5, int(z) + 5), lambda a, b, d: math.dist((a, b, d), (x, y, z)) - r if b > y - r * 0.62 else 1)
        if i < 3:
            q = way[i + 1]
            k.hollow((int(x) - 2, int(y) - 4, int(min(z, q[2])) - 2, int(q[0]) + 2, int(q[1]) + 4, int(max(z, q[2])) + 2), lambda a, b, d: rod((a, b, d), (x, y - 0.3, z), (q[0], q[1] - 0.3, q[2]), 1.5))
    k.fill(34, 20, 27, 35, 27, 29, CRUMB).air(33, 20, 28, 33, 32, 28).ladder(33, 28, 20, 28, 'west').set(33, 19, 28, CRUMB)
    k.fill(13, 10, 22, 13, 18, 22, 'smooth_sandstone').ladder(14, 22, 10, 17, 'east')
    k.set(17, 17, 26, 'ochre_froglight[axis=y]').set(24, 18, 22, 'ochre_froglight[axis=y]').set(31, 19, 30, 'ochre_froglight[axis=y]').set(21, 17, 30, 'barrel[facing=up]').set(26, 18, 26, 'brown_carpet')
    # Where they have their break: a table on the crust under a parasol.
    top = next(y for y in range(32, 20, -1) if k.get(24, y, 26))
    k.fill(24, top + 1, 26, 24, top + 5, 26, 'birch_fence')
    for x in range(20, 29):
        for z in range(22, 31):
            d = math.hypot(x - 24, z - 26)
            if d < 4.4:
                k.set(x, top + 6 - (d > 1.5) - (d > 3.4), z, 'red_wool' if int((math.atan2(z - 26, x - 24) / TAU + 1) * 8 + 0.5) % 2 else 'white_wool')

    # The knife, halfway down. Its back is one block wide and leads out of the loaf to the handle.
    k.air(39, 20, 8, 39, 30, 45)
    for z in range(4, 50):
        for y in range(20, 27):
            if y - 20 >= (9 - z) * 0.9 and not (y == 20 and z % 3 == 0):
                k.set(39, y, z, 'iron_block' if (y + z // 5) % 6 else 'light_gray_concrete')
    k.fill(38, 21, 49, 40, 26, 50, 'smooth_stone').fill(38, 27, 50, 40, 29, 50, 'smooth_stone')
    k.solid((34, 19, 51, 44, 32, 71), lambda x, y, z: brick((x - 39, y - 26, z - 60.5), 3.6 + (0.9 if z > 68 else 0), 4.4 + (0.9 if z > 68 else 0), 9.6, 2.0),
            [lambda x, y, z: 'dark_oak_planks' if grain(x, y * 2, z * 0.4) > 0.1 else 'stripped_dark_oak_wood[axis=z]'], 'dark_oak_planks')
    k.air(37, 27, 52, 41, 29, 68).air(39, 27, 47, 39, 28, 52).fill(37, 26, 52, 41, 26, 68, 'spruce_planks')
    for z in (54, 60, 66):
        for x in (36, 42):
            k.set(x, 27, z, 'waxed_copper_block').set(x, 26, z, 'waxed_copper_block')
    k.air(38, 27, 68, 40, 29, 71).fill(38, 27, 69, 40, 29, 69, 'glass_pane')
    for z in (57, 63):
        k.fill(36, 28, z, 36, 28, z + 1, 'glass_pane').fill(42, 28, z, 42, 28, z + 1, 'glass_pane')
    k.bed(37, 27, 66, 'south', 'yellow').set(41, 27, 62, 'barrel[facing=up]').set(41, 28, 62, LAMP).chair(40, 27, 65, 'south', 'birch_stairs').rug(38, 55, 40, 60, 27, 'white', 'red')
    k.lamps(29, (39, 56), (39, 66)).set(37, 27, 54, 'barrel[facing=east]').set(37, 28, 54, 'potted_red_tulip')

    # Three slices are off: one stands, one leans and one lies flat with butter on it.
    def plate(o, roll):
        into = turned((o[0], o[1], mid), roll=roll)

        def rule(x, y, z):
            u, v, w = into(x, y, z)
            return max(_slice(w, v), abs(u) - 2.1)

        def skin(x, y, z):
            u, v, w = into(x, y, z)
            return _crust(v, w, x) if _slice(w, v) > -1.35 else CRUMB
        return rule, skin
    rule, skin = plate((53.5, 2), 9)
    k.solid((48, 2, 8, 64, 31, 44), rule, [skin], CRUMB)
    k.hollow((48, 2, 20, 62, 10, 32), lambda x, y, z: math.hypot(z - mid, max(0, y - 4.6)) - 3.4)
    for y, z, r in ((19, 21, 2.3), (21, 31, 1.6), (13, 33, 1.5), (13, 18.5, 1.2), (25, 26, 1.1)):
        k.hollow((48, y - 3, int(z) - 3, 64, y + 3, int(z) + 3), lambda a, b, d: math.hypot(b - y, d - z) - r)
    rule, skin = plate((63.5, 2.6), 62)
    k.solid((56, 2, 8, 92, 22, 44), rule, [skin], CRUMB)
    k.solid((66, 2, 10, 94, 5, 42), lambda x, y, z: max(_slice(z - mid, x - 67.5), y - 5), [lambda x, y, z: _crust(x - 67.5, z, y) if _slice(z - mid, x - 67.5) > -1.35 else CRUMB], CRUMB)
    k.flight(80, 2, 42, 'north', 4, 2, 'smooth_sandstone_stairs', under='smooth_sandstone')
    # The butter, half melted, gives a warm light after the lamps are out.
    k.lump((78, 6, 13, 90, 9, 24), lambda x, y, z: brick((x - 83.5, y - 6.5, z - 18), 4, 2.4, 3.2, 0.8), 'ochre_froglight[axis=y]')
    k.lump((76, 6, 12, 91, 6, 27), lambda x, y, z: math.hypot((x - 82) / 6, (z - 20) / 6) + 0.25 * math.sin(x + z * 1.7) - 1, 'smooth_sandstone_slab[type=bottom]', soft=True)
    k.set(86, 6, 22, 'smooth_sandstone').set(86, 7, 21, 'air')
    # Crumbs. In the largest somebody keeps what the birds would have.
    k.solid((60, 0, 50, 74, 9, 64), lambda x, y, z: brick((x - 67, y - 3.4, z - 57), 4.6, 4, 4.4, 3) + 0.7 * math.sin(x * 1.3) * math.cos(z * 1.1 + y), [lambda x, y, z: _crust(y * 2.4, x, z), CRUMB], 'air')
    k.air(66, 1, 50, 67, 2, 55).fill(64, 0, 54, 70, 0, 60, 'coarse_dirt').set(69, 1, 59, LAMP).set(64, 1, 59, 'hay_block[axis=y]')
    for x, z, r in ((56, 53, 1.6), (80, 52, 2.2), (50, 60, 1.0), (86, 58, 1.3), (22, 55, 1.8), (28, 60, 1.1), (12, 53, 1.2), (20, 3, 1.5), (56, 4, 1.8)):
        k.rock(x, 1, z, r, _crust(r * 9, x, z) if x % 3 else CRUMB)
    k.path([(48, 26), (62, 26)], 5, HEARTH, 1)
    k.path([(66, 49), (56, 49), (44, 48), (28, 48), (28, 45)], 2, FLAG)
    k.path([(28, 47), (27, 70)], 3, FLAG)
    for x, z in ((49, 19), (49, 33)):
        k.lamp(x, 2, z, 5, 'birch_fence', foot='spruce_planks')
    k.loot(36, 10, 22, 'west', kind='barrel').loot(69, 1, 56, 'west').loot(39, 27, 67, 'north').loot(21, 2, 30, 'west', kind='barrel')
    k.note(30, 3, 25, 'Order Book', 'Six loaves, a tin and three of the small ones. Collected by eight.\nTen past. Collected by ten past. Collected.',
           'The new girl asked why the clock above the door has stuck. We said it is only the clock.', facing='east')
    k.note(37, 27, 60, 'Slice Four', 'The knife stopped at ten past eight, halfway down. We have been waiting for it to go on.\nSlice four has been paid for. The customer has been told it is coming.',
           'I moved in here to be the first to see. The view is good. You can see every garden there is and the chairs are all still warm.', facing='east')
    k.finish(ground=LAWN)


# the washing

#: Somebody with their arms up at the line, in the light behind the sheet, from the hands down.
SHADOW = ('.##.......##.', '.##.......##.', '.##..###..##.', '.##.#####.##.', '.##.#####.##.', '.##.#####.##.', '..##.###.##..', '..#########..', '...#######...', '...#######...', '...#######...', '....#####....',
          '....#####....', '...#######...', '...#######...', '..#########..', '..#########..', '.###########.', '.###########.', '.###########.', '....##.##....', '....##.##....', '....##.##....', '....##.##....',
          '...###.###...')


def garden(c):
    k = Giant(c.build('morning_garden', (106, 53, 68), 'the back garden behind the houses: the washing is out, the hose is still running and there is a shadow on the sheet of somebody who is not there', **{}))
    z0 = 22

    def line(x):
        return 42 - round(1.6 * math.sin(math.pi * (x - 4) / 59 if x < 63 else math.pi * (x - 63) / 38))
    k.lawn(LAWN, lambda x, z: max(abs(x - 53) / 54, abs(z - 33) / 35), edge=6)

    # Two posts with a crossbar, and the line between them, three strands wide.
    for x in (4, 101):
        k.fill(x - 1, 0, z0 - 1, x + 1, 46, z0 + 1, ['stripped_spruce_log[axis=y]', 'stripped_spruce_wood[axis=y]']).fill(x - 2, 0, z0 - 2, x + 2, 2, z0 + 2, 'stone_bricks').fill(x - 1, 43, z0 - 7, x + 1, 44, z0 + 7, 'stripped_spruce_log[axis=z]')
        for z in (z0 - 7, z0 + 7):
            k.fill(x - 1, 41, z, x + 1, 42, z, 'iron_bars')
        for y in range(6, 42, 6):
            k.set(x, y, z0 + 2, 'iron_block').set(x, y, z0 - 2, 'iron_block')
        k.set(x, 47, z0, LAMP)
    for x in range(5, 101):
        for z in (z0 - 1, z0, z0 + 1):
            k.set(x, line(x), z, 'white_wool' if (x + z * 2) % 5 else 'light_gray_wool')

    def peg(x, y=None, wood='birch'):
        """Two halves with the line between them. There is room to walk through under the spring."""
        y = y or line(x)
        for s in (-1, 1):
            for j in range(-5, 8):
                d = 2 if j < 1 else 3 if j < 6 else 4
                k.fill(x, y + j, z0 + s * d, x + 1, y + j, z0 + s * (d + (1 if j < 6 else 0)), 'stripped_%s_log[axis=y]' % wood)
        k.fill(x, y + 4, z0 - 2, x + 1, y + 4, z0 + 2, 'iron_block').fill(x, y + 5, z0 - 1, x + 1, y + 5, z0 + 1, 'iron_bars')

    # The sheet, with the sun behind it and somebody's shadow on it.
    def cloth(x, y):
        return z0 + (40 - y) / 34 * 4.0 * math.sin(x * 0.27 + y * 0.09 + 0.4)
    for x in range(8, 31):
        low = 7 + round(1.4 * math.sin(x * 0.55))
        for y in range(low, line(x)):
            i, j = x - 13, 37 - y
            shade = 0 <= i < 13 and 0 <= j < len(SHADOW) and SHADOW[j][i] == '#'
            what = 'light_gray_wool' if shade else 'light_blue_wool' if y - low in (2, 3, 6) else 'white_wool'
            near = [cloth(x + a, y + b) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
            for z in range(round(min(near)), round(near[0]) + 1):
                k.set(x, y, z, what)
    for x in (10, 18, 27):
        peg(x)

    # The shirt. It has three floors, a pocket to sit in and a hatch at the collar.
    def shirt(x, y, z):
        blow = 1.3 * math.sin(x * 0.3 + 1) * (39 - y) / 26
        body = brick((x - 46, y - 26, z - z0 - blow), 9.4 + max(0, 22 - y) * 0.09, 13, 4.3, 2.4) + max(0.0, abs(x - 46) - 4) * 0.12 * (y > 34)
        arms = min(rod((x, y, z), (46 + s * 8, 35, z0), (46 + s * 14.5, 18, z0 + s), 3.5, 3.2) if y > 17 else 9 for s in (-1, 1))
        return min(body, max(arms, 17 - y))

    def stripes(x, y, z):
        if y < 14.5 or math.hypot(abs(x - 46) - 14, y - 18.5) < 3.4 and y < 20:
            return 'white_wool'
        if z > z0 and abs(x - 46) < 1.6:
            return 'white_wool'
        return 'light_blue_concrete' if x % 4 == 2 and y % 5 == 0 else 'light_blue_wool' if x % 4 == 2 or y % 5 == 0 else 'white_wool'
    body = k.solid((27, 12, 14, 65, 40, 31), shirt, [stripes])
    for y in (15, 22, 29):
        for p in body:
            if p[1] == y and k.empty(*p):
                k.set(*p, 'birch_planks' if (p[0] + p[2] // 3) % 5 else 'stripped_birch_log[axis=z]')
    for s in (-1, 1):
        for p in body:
            if p[1] == 18 and abs(p[0] - (46 + s * 14)) < 5 and k.empty(*p):
                k.set(*p, 'birch_planks')
    for y in (13, 17, 20, 24, 27, 31, 34):
        front = max(z for x, yy, z in body if x == 46 and yy == y)
        k.set(46, y, front + 1, 'smooth_quartz' if y != 27 else 'air')
        if y in (17, 24, 31):
            k.fill(43, y, front - 1, 43, y + 2, front + 1, 'air').fill(49, y, front - 1, 49, y + 2, front + 1, 'air')
            for x in (43, 49):
                f = max(z for a, yy, z in body if a == x and yy == y)
                k.fill(x, y, f, x, y + 2, f, 'glass_pane')
    # The collar and the way in through it.
    for x in range(41, 52):
        for y in range(39, 42):
            for z in (z0 - 4, z0 + 4):
                if abs(x - 46) + (y - 39) < 6 and not (z > z0 and abs(x - 46) < 41 - y):
                    k.set(x, y, z, 'white_wool')
    k.fill(41, 38, z0 - 4, 51, 38, z0 + 4, 'white_wool').air(46, 30, z0 - 3, 46, 41, z0 - 3).ladder(46, z0 - 3, 30, 38, 'south', 'birch_planks')
    k.set(43, 39, z0 + 2, 'white_wool').fill(42, 39, z0 + 2, 42, 40, z0 + 2, 'white_wool')
    peg(39)
    peg(52)
    # The pocket, with a table for two in it.
    f = max(z for x, y, z in body if x == 51 and y == 26)
    k.fill(48, 22, f + 1, 55, 28, f + 4, 'white_wool').air(49, 23, f + 1, 54, 29, f + 3).fill(48, 28, f + 4, 55, 28, f + 4, 'light_blue_wool').air(50, 23, f - 1, 51, 24, f).fill(49, 22, f + 1, 54, 22, f + 3, 'birch_planks')
    k.air(50, 24, f + 4, 53, 26, f + 4).fill(50, 24, f + 4, 53, 24, f + 4, 'birch_fence')
    k.set(54, 23, f + 2, 'birch_fence').set(54, 24, f + 2, 'white_carpet').chair(54, 23, f + 3, 'north', 'birch_stairs').set(49, 23, f + 3, 'potted_red_tulip')
    k.fill(49, 24, f + 4, 49, 24, f + 4, LAMP)
    k.note(53, 23, f + 1, 'Left in a Pocket', 'It has been through the wash. What can still be read is a time, ten past eight, and the word please.', facing='south')
    # Bottom floor: ironing. Middle: a bedroom. Top: whoever mends things.
    k.fill(40, 16, 20, 44, 16, 20, 'birch_fence').fill(40, 17, 20, 44, 17, 20, 'white_carpet').set(45, 16, 20, 'birch_fence').set(45, 17, 20, 'heavy_weighted_pressure_plate').set(39, 16, 24, 'water_cauldron[level=3]')
    for x, col in ((50, 'white'), (51, 'light_blue'), (52, 'red'), (53, 'white')):
        k.fill(x, 16, 20, x, 16 + x % 2, 20, col + '_wool')
    k.bed(39, 23, 21, 'east', 'light_blue').set(39, 23, 22, 'barrel[facing=up]').set(39, 24, 22, 'candle[candles=2,lit=true]').rug(42, 20, 50, 24, 23, 'red', 'white').desk(43, 23, 20, 'south', 3, 'birch').shelves(53, 23, 20, 'south', 1, 3)
    k.set(52, 30, 20, 'loom[facing=south]').set(53, 30, 20, 'loom[facing=south]').set(41, 30, 24, 'fletching_table').set(40, 30, 24, 'chest[facing=north]')
    for x, col in ((39, 'red'), (40, 'yellow'), (41, 'light_blue')):
        k.fill(x, 30, 20, x, 31, 20, col + '_wool').set(x, 32, 20, 'birch_slab[type=bottom]')
    for x, y in ((53, 16), (53, 23)):
        k.ladder(x, 23, y, y + 6, 'west', 'birch_planks')
    k.fill(54, 16, 23, 54, 29, 23, 'birch_planks')
    k.lamps(20, (42, 22), (50, 22)).lamps(27, (42, 22), (49, 22)).lamps(35, (42, 21), (50, 21), chain=CHAIN)
    # The left sleeve is a way down to the cuff and out of it on a loose thread.
    for p in body:
        if p[1] == 24 and p[0] < 37 and k.empty(*p):
            k.set(*p, 'birch_planks')
    k.fill(33, 19, z0, 33, 24, z0, 'birch_planks').ladder(32, z0, 19, 24, 'west').fill(37, 25, z0 + 1, 37, 29, z0 + 1, 'birch_planks').ladder(36, z0 + 1, 25, 29, 'west')
    k.set(34, 25, z0 - 1, LAMP).set(35, 25, z0 - 1, 'light_blue_wool').set(30, 19, z0 + 1, 'light_blue_wool')
    for y in range(1, 18):
        k.set(32, y, z0 - 1, 'white_wool' if y % 4 else 'light_gray_wool')
    k.ladder(32, z0, 1, 18, 'south').set(32, 18, z0 - 1, 'birch_planks')

    # Pyjama trousers, a stair up one leg and stores in the other.
    def trousers(x, y, z):
        blow = 1.0 * math.sin(y * 0.16) * (39 - y) / 34
        hips = brick((x - 73, y - 34, z - z0 - blow), 7.6, 6.4, 4.4, 2)
        legs = min(brick((x - 73 - s * (4.2 + (31 - y) * 0.09), y - 18, z - z0 - blow), 3.7, 16.5 - (s > 0) * 1.5, 3.9, 1.6) for s in (-1, 1))
        return min(hips, legs)

    def pyjama(x, y, z):
        if y > 37 or y < 4:
            return 'red_wool'
        return 'red_wool' if (x if abs(z - z0) > 2.6 else z) % 4 == 1 else 'smooth_quartz'
    body = k.solid((60, 1, 14, 87, 41, 31), trousers, [pyjama])
    for p in body:
        if p[1] == 28 and k.empty(*p) or p[1] in (8, 14, 21) and p[0] > 73 and k.empty(*p):
            k.set(*p, 'spruce_planks')
    for y in range(1, 30):
        cx = 73 - round(4.2 + (31 - y) * 0.09)
        k.set(cx, y, z0, 'stripped_spruce_log[axis=y]')
    winding(k, 68, z0, 1, 28, 'birch', 'stripped_spruce_log[axis=y]')
    k.ladder(77, z0 - 2, 1, 8, 'south', 'spruce_planks').air(66, 1, z0 + 2, 70, 3, z0 + 6).fill(66, 0, z0 - 2, 70, 0, z0 + 4, FLAG)
    k.ladder(77, z0 - 2, 9, 28, 'south', 'spruce_planks')
    for y in (9, 15, 22):
        k.set(80, y, z0 + 1, 'barrel[facing=west]').set(76, y, z0 + 1, 'white_wool').set(80, y, z0, LAMP if y != 15 else 'white_wool').set(79, y, z0 + 2, 'barrel[facing=up]')
    k.fill(70, 29, 19, 71, 29, 19, 'birch_stairs[facing=north]').table(72, 29, 23, 3, 2, 'birch', ('flower_pot', 'candle[candles=3,lit=true]'), None).rug(73, 20, 77, 22, 29, 'red', 'white')
    k.ladder(79, z0, 29, 41, 'west', 'spruce_planks').set(66, 29, 24, 'barrel[facing=up]').set(66, 29, 20, 'smoker[facing=east,lit=true]').lamps(34, (71, 22), (75, 22))
    k.air(79, 40, z0, 79, 43, z0).ladder(79, z0, 29, line(79), 'west', 'spruce_planks')
    for x in (70, 74, 77):
        f = max(z for a, y, z in body if a == x and y == 32)
        k.fill(x, 31, f, x, 33, f, 'glass_pane')
    peg(67)
    peg(76)

    # One sock. The other peg has nothing on it.
    def sock(x, y, z):
        blow = 0.9 * math.sin(y * 0.22)
        return min(rod((x, y, z - blow), (87, 40, z0), (87, 24, z0), 3.5), rod((x, y, z - blow), (87, 23.5, z0), (94, 21.5, z0), 3.8, 3.4))
    body = k.solid((82, 16, 14, 100, 40, 31), sock, [lambda x, y, z: 'red_wool' if x > 94 or y > 37 or math.hypot(x - 84.6, y - 21) < 3.2 else 'orange_wool' if y % 5 == 0 and y > 25 else 'yellow_wool'])
    for p in body:
        if p[1] == 20 and k.empty(*p):
            k.set(*p, 'yellow_terracotta')
    k.air(86, 38, z0 - 1, 88, 41, z0 + 1)
    for x in (86, 87, 88):
        k.fill(x, line(x), z0 - 1, x, line(x), z0 + 1, 'white_wool')
    k.set(88, line(88), z0, 'air').ladder(88, z0, 21, line(88), 'west', 'yellow_wool')
    k.fill(89, 21, z0, 89, line(88) - 1, z0, 'yellow_wool').air(89, 21, z0, 89, 24, z0).ladder(88, z0, 25, line(88), 'west').fill(88, 21, z0 + 1, 88, 24, z0 + 1, 'yellow_wool')
    for y in range(21, 25):
        k.set(88, y, z0, 'ladder[facing=north]')
    k.set(93, 21, z0 + 1, LAMP).set(92, 21, z0 - 2, 'white_wool').loot(95, 21, z0, 'west')
    peg(85)
    peg(95)

    # The prop that holds the line up in the middle, and what somebody who walks off its end falls into.
    for i in range(41):
        y, z = 1 + i, 64 - i
        for x in (62, 63, 64):
            k.set(x, y, z, 'spruce_stairs[facing=north]' if x == 63 else 'stripped_spruce_log[axis=z]').set(x, y - 1, z, 'spruce_planks')
            if i > 2:
                k.set(x, y - 2, z, 'spruce_planks')
        if i % 4 == 2:
            k.set(62, y + 1, z, 'spruce_fence').set(64, y + 1, z, 'spruce_fence')
    for x in (62, 63, 64):
        k.fill(x, 41, 12, x, 42, 23, 'stripped_spruce_log[axis=z]')
        k.air(x, 43, 12, x, 46, 24)
    k.fill(62, 43, 17, 62, 45, 19, 'stripped_spruce_log[axis=y]').fill(64, 43, 17, 64, 45, 19, 'stripped_spruce_log[axis=y]').set(62, 46, 18, LAMP).set(64, 46, 18, LAMP)
    k.fill(62, 43, 12, 62, 43, 12, 'red_wool').fill(64, 43, 12, 64, 43, 12, 'red_wool')
    k.drum(63, 0, 8, 10, 9.3, 'iron_block', None).disc(63, 0, 10, 9, 'smooth_stone')
    for y in range(0, 9):
        k.disc(63, y, 10, 9.6 if y in (2, 5, 8) else 9.3, 'light_gray_concrete' if y in (2, 5, 8) else 'iron_block', inner=9.3)
    for y in range(1, 7):
        k.disc(63, y, 10, 8.3, 'water')
    for i in range(26):
        a = i * 2.4
        d = 5.2 + k.rng.random() * 2.6
        r = k.rng.uniform(0.6, 1.6)
        k.lump((int(63 + math.cos(a) * d) - 3, 7, int(10 + math.sin(a) * d) - 3, int(63 + math.cos(a) * d) + 3, 11, int(10 + math.sin(a) * d) + 3),
               lambda x, y, z: max(math.dist((x, y, z), (63 + math.cos(a) * d, 6.6, 10 + math.sin(a) * d)) - r - 0.4, math.hypot(x - 63, z - 10) - 8.4), 'white_stained_glass' if i % 3 else 'white_wool', soft=True)
    # The bar of soap is the step in and out, and the board stands in the suds.
    k.lump((73, 0, 6, 82, 7, 15), lambda x, y, z: brick((x - 77.5, y - 3, z - 10), 4, 3, 3.2, 1.2), 'pink_terracotta').flight(80, 1, 9, 'west', 6, 3, 'quartz_stairs', under='pink_terracotta')
    k.fill(72, 7, 9, 74, 7, 11, 'pink_terracotta').fill(71, 8, 9, 73, 8, 11, 'light_gray_concrete')
    k.fill(68, 7, 10, 71, 7, 10, 'spruce_planks')
    for i in range(14):
        k.fill(59, 6 + i, 4 - i // 5, 67, 6 + i, 4 - i // 5, 'light_gray_concrete' if i % 2 else 'iron_block').set(58, 6 + i, 4 - i // 5, 'stripped_spruce_log[axis=y]').set(68, 6 + i, 4 - i // 5, 'stripped_spruce_log[axis=y]')
    k.fill(58, 20, 1, 68, 21, 1, 'stripped_spruce_log[axis=x]')

    # The basket it was all carried out in, with the pegs beside it. Somebody has made a den between the pillow cases.
    def basket(x, y, z):
        return brick((x - 29, y - 6, z - 50), 12 + y * 0.18, 7.2, 8 + y * 0.18, 4)
    k.solid((12, 0, 37, 46, 12, 63), lambda x, y, z: max(basket(x, y, z), y - 12), [lambda x, y, z: 'air' if y == 12 and basket(x, y, z) < -1.2 else 'stripped_birch_wood[axis=x]' if y in (3, 4, 11, 12) else ['oak_planks', 'stripped_birch_wood[axis=y]'][(x + y + z) % 2]], 'air')
    k.air(16, 11, 42, 42, 12, 58)
    for x, y, z, r, col in ((22, 6, 47, 5.4, 'white_wool'), (35, 7, 48, 5.6, 'light_blue_wool'), (24, 5, 56, 4.6, 'white_wool'), (35, 5, 56, 4.8, 'red_wool'), (29, 9, 44, 3.6, 'white_wool')):
        k.lump((int(x - r) - 1, 1, int(z - r) - 1, int(x + r) + 1, 13, int(z + r) + 1), lambda a, b, d: max(brick((a - x, b - y, d - z), r, r * 0.75, r * 0.8, 2) + 0.6 * math.sin(a * 0.9 + d), basket(a, b, d) + 1.2), col, soft=True)
    k.air(27, 1, 50, 31, 3, 53).air(28, 1, 53, 30, 3, 62).set(27, 1, 50, 'red_wool').bed(27, 1, 51, 'south', 'white').set(31, 1, 53, LAMP).set(31, 1, 51, 'barrel[facing=west]').fill(27, 0, 50, 31, 0, 60, 'birch_planks')
    for z in (40, 60):
        k.arch(29, 13, z, 'south', 7, 3).fill(25, 13, z, 25, 15, z, 'oak_planks').fill(33, 13, z, 33, 15, z, 'oak_planks').fill(25, 16, z, 33, 16, z, 'oak_planks')

    def lying(x, z, yaw, wood='birch'):
        """A peg on the grass."""
        t = turned((x, 1, z), yaw=yaw)
        k.lump((int(x) - 8, 1, int(z) - 8, int(x) + 8, 4, int(z) + 8), lambda a, b, d: min(brick((abs(t(a, b, d)[0]) - 1.6 - max(0, t(a, b, d)[2] - 2) * 0.12, t(a, b, d)[1] - 0.6, t(a, b, d)[2]), 0.75, 1.0, 6.2, 0.2), brick((t(a, b, d)[0], t(a, b, d)[1] - 0.6, t(a, b, d)[2] + 1), 2.2, 1.2, 0.7)), 'stripped_%s_log[axis=z]' % wood)
    lying(50, 46, 35)
    lying(50, 57, -20)
    lying(10, 35, 70)
    # The hose has been running since before the paper came.
    run = smooth_run([(105, 0.6, 52), (97, 0.6, 58), (86, 0.6, 54), (88, 0.6, 44), (97, 0.6, 38), (90, 0.6, 32), (80, 0.6, 36), (76, 1.6, 42)])
    pipe(k, run, 1.15, {'green_concrete': 7, 'green_terracotta': 2})
    k.lump((70, 0, 38, 80, 6, 50), lambda x, y, z: rod((x, y, z), (76, 1.8, 42), (73.6, 3.2, 45.4), 1.6, 1.9), 'waxed_copper_block')
    for x in range(64, 78):
        for z in range(44, 60):
            if math.hypot((x - 71) / 6, (z - 51) / 6.4) + 0.12 * math.sin(x * 1.1 + z) < 1 and (x < 60 or x > 65):
                k.set(x, 0, z, 'water')
    k.set(73, 3, 46, 'water').fill(73, 1, 46, 73, 2, 46, 'water')
    k.fill(72, 1, 45, 74, 2, 45, 'waxed_copper_block').set(72, 1, 46, 'mossy_cobblestone').set(74, 1, 46, 'mossy_cobblestone').set(73, 1, 47, 'mossy_cobblestone').fill(72, 2, 46, 72, 3, 46, 'mossy_cobblestone').fill(74, 2, 46, 74, 3, 46, 'mossy_cobblestone').fill(73, 2, 47, 73, 3, 47, 'mossy_cobblestone')
    # A chair in the shade of the sheet. It is warm.
    k.path([(18, 34), (32, 30), (50, 32), (68, 30)], 3, FLAG)
    k.path([(68, 30), (68, 26)], 4, FLAG)
    k.table(17, 1, 30, 2, 2, 'birch', ()).set(17, 2, 30, 'potted_red_tulip').set(18, 2, 31, 'white_carpet').chair(19, 1, 31, 'west', 'birch_stairs').chair(17, 1, 32, 'north', 'birch_stairs').lamp(15, 1, 30, 4, 'birch_fence', foot='stone_bricks')
    k.set(20, 1, 33, 'red_carpet').lamp(52, 1, 36, 4, 'birch_fence', foot='stone_bricks').lamp(66, 1, 28, 4, 'birch_fence', foot='stone_bricks').lamp(26, 1, 64, 4, 'birch_fence', foot='stone_bricks')
    k.note(20, 1, 30, 'Crossword', 'Nine across. Where you are. Seven letters. Somebody has written MORNING in pen and not crossed out the rest.',
           'The hose has been running since before the paper came. The paper has not come.', facing='west')
    for x in range(106):
        for z in range(68):
            if k.name(x, 0, z) == 'grass_block' and k.b.grid.get((x, 1, z)) is None and k.rng.random() < 0.3:
                k.set(x, 1, z, ['short_grass', 'dandelion', 'oxeye_daisy', 'short_grass', 'short_grass'][k.rng.randrange(5)])
    k.loot(31, 1, 52, 'west', kind='barrel').loot(40, 30, 24, 'north').loot(80, 15, 21, 'west', kind='barrel')
    k.finish(ground=LAWN)


def smooth_run(marks):
    from places_giant import smooth
    return smooth(marks, 8)


# the kitchen

def kitchen(c):
    k = Giant(c.build('morning_subject_kitchen', (80, 46, 66), 'the kitchen it was made from, as a mouse knows it: the kettle has boiled, two cups are out and the back door is open on the path where the hose is still running'))
    # The floor, in squares of cream and black that end where the copy stopped listening.
    for i in range(12):
        for j in range(10):
            far = max(i - 8.2, j - 7.4) + 0.55 * math.sin(i * 2.1 + j * 1.3)
            if far > 1.1 or far > 0.2 and (i + j) % 3 == 0:
                continue
            for x in range(3 + i * 6, 9 + i * 6):
                for z in range(3 + j * 6, 9 + j * 6):
                    k.set(x, 0, z, HEARTH if (i + j) % 2 == 0 else 'black_concrete' if (x + z) % 7 else 'black_terracotta')
    k.lawn(LAWN, lambda x, z: max(abs(x - 39) / 41, abs(z - 32) / 34), edge=6)

    # Two walls: paper inside, brick outside, and nobody has told them where to end.
    def top(u):
        return 41 - round(2.2 * max(0.0, math.sin(u * 0.21)) + (max(0, u - 58) * 1.3))

    def paper(u, y):
        if y < 4:
            return 'smooth_quartz'
        if 16 <= y < 27:
            return 'quartz_bricks'
        if y in (27, 4):
            return 'stripped_birch_log[axis=y]'
        return 'orange_terracotta' if (u % 8 == 2 and y % 6 == 2) or (u % 8 == 6 and y % 6 == 5) else 'smooth_sandstone' if (u // 2) % 4 < 2 else 'white_terracotta'
    for u in range(2, 74):
        for y in range(1, top(u) + 1):
            k.set(u, y, 2, 'bricks' if (u + y) % 11 else 'mud_bricks').set(u, y, 3, 'stone_bricks').set(u, y, 4, paper(u, y))
            if u < 63:
                k.set(2, y, u, 'bricks' if (u + y) % 11 else 'mud_bricks').set(3, y, max(3, u), 'stone_bricks').set(4, y, max(4, u), paper(u, y) if not 16 <= y < 27 else paper(u, y + 12))
        if u % 9 == 2:
            k.fill(u, 1, 1, u, top(u) - 1, 1, 'bricks')
            if u < 63:
                k.fill(1, 1, u, 1, top(u) - 1, u, 'bricks')
        for y, block in ((1, 'stone_bricks'), (2, 'stone_brick_slab[type=bottom]'), (20, 'stone_brick_slab[type=top]'), (34, 'stone_brick_slab[type=top]')):
            if y < top(u):
                k.soft(u, y, 1, block)
                if u < 63:
                    k.soft(1, y, u, block)
        k.set(u, 1, 5, 'smooth_quartz').set(u, 2, 5, 'smooth_quartz')
        if u < 63:
            k.set(5, 1, max(5, u), 'smooth_quartz').set(5, 2, max(5, u), 'smooth_quartz')
    k.fill(24, 1, 0, 25, 38, 1, 'gray_concrete')
    for y in range(6, 38, 9):
        k.fill(23, y, 0, 26, y, 1, 'light_gray_concrete')

    seed(k, 'rose')
    for x0, high in ((8, 30), (14, 37), (60, 24)):
        x = x0
        for y in range(1, high):
            x += k.rng.choice((-1, 0, 0, 1)) * (y % 2)
            k.set(x, y, 0, 'stripped_spruce_wood[axis=y]')
            if y > 5 and y % 3 == 0:
                k.lump((x - 4, y - 3, 0, x + 4, y + 3, 1), lambda a, b, d: math.hypot(a - x - math.sin(y), (b - y) * 1.2) - 2.4 - k.rng.random(), ['oak_leaves[persistent=true]', 'oak_leaves[persistent=true]', 'azalea_leaves[persistent=true]', 'flowering_azalea_leaves[persistent=true]'], soft=True)

    # The fridge with its light on. Every shelf of it is somebody's floor.
    k.solid((5, 1, 5, 22, 36, 20), lambda x, y, z: brick((x - 13.5, y - 18.5, z - 12.5), 7.6, 17.4, 7.4, 2), [{'white_concrete': 6, 'smooth_quartz': 1}, 'white_concrete'], 'air')
    k.air(8, 3, 17, 19, 33, 22)
    for i, y in enumerate((3, 10, 17, 24)):
        k.fill(8, y, 7, 19, y, 18, 'white_concrete' if i == 0 else 'light_blue_stained_glass').fill(8, y, 18, 19, y, 18, 'iron_block')
    k.fill(7, 3, 7, 7, 33, 18, 'light_blue_concrete').fill(20, 3, 7, 20, 33, 18, 'light_blue_concrete').fill(8, 3, 6, 19, 33, 6, 'light_blue_concrete').fill(11, 33, 9, 16, 33, 12, 'sea_lantern')
    for y in (9, 16, 23):
        k.set(9, y, 7, 'sea_lantern').set(18, y, 7, 'sea_lantern')
    k.lump((20, 1, 21, 23, 36, 37), lambda x, y, z: brick((x - 21.5, y - 18.5, z - 29), 0.9, 17.4, 8, 0.8), {'white_concrete': 6, 'smooth_quartz': 1})
    k.fill(21, 4, 23, 21, 33, 35, 'light_blue_concrete').fill(23, 13, 34, 23, 23, 34, 'iron_block').flight(9, 1, 21, 'north', 2, 6, 'smooth_quartz_stairs', under='smooth_quartz').air(23, 14, 34, 23, 22, 34).fill(24, 13, 34, 24, 23, 34, 'iron_block')
    for y in (8, 15, 22, 28):
        k.fill(20, y, 23, 20, y, 35, 'white_concrete').fill(19, y, 23, 19, y + 1, 35, 'light_blue_stained_glass').fill(20, y + 1, 26, 20, y + 1 + y % 3, 27, ['white_concrete', 'red_concrete', 'lime_concrete'][y % 3])
    # What is in it: a cheese to live in, eggs, a bottle of milk and half a jelly.
    k.solid((8, 4, 7, 19, 9, 15), lambda x, y, z: max(4 - y, y - 8.5, (x - 9) * 0.42 - (15 - z), 7 - z, 8.5 - x, x - 17.4), [{'yellow_concrete': 4, 'yellow_terracotta': 1}], 'air')
    for x, y, z, r in ((11, 6, 14, 1.5), (16, 7, 12, 1.3), (14, 5, 13, 1.0)):
        k.hollow((x - 2, 4, z - 2, x + 2, 8, z + 2), lambda a, b, d: math.dist((a, b, d), (x, y, z)) - r)
    k.air(10, 4, 11, 12, 6, 16).bed(10, 4, 8, 'east', 'orange').set(13, 4, 8, LAMP).set(17, 4, 16, 'barrel[facing=up]')
    for x in (10, 14, 18):
        k.lump((x - 2, 11, 7, x + 2, 16, 14), lambda a, b, d: math.sqrt(((a - x) / 1.7) ** 2 + ((b - 12.6) / 2.4) ** 2 + ((d - 10) / 1.7) ** 2) - 1, ['smooth_sandstone', 'white_terracotta', 'brown_mushroom_block'][x // 4 % 3])
    k.lump((8, 18, 7, 13, 23, 13), lambda x, y, z: spun((x - 10.5, y - 18, z - 10), [(0, 2.4), (3.4, 2.3), (4.4, 1.2), (5.5, 1.2)]), lambda x, y, z: 'white_concrete' if y < 22 else 'waxed_copper_block')
    k.lump((14, 18, 8, 19, 22, 14), lambda x, y, z: brick((x - 16.5, y - 18, z - 11), 2.4, 3.4, 2.4, 1.2), 'red_stained_glass').fill(12, 25, 8, 17, 26, 12, 'ochre_froglight[axis=y]').set(12, 26, 12, 'air')
    # From shelf to shelf goes a wire rack at the back.
    k.ladder(19, 7, 4, 31, 'south', 'light_blue_concrete')
    for y in (10, 17, 24):
        k.set(19, y, 7, 'ladder[facing=south]')

    # Worktop and cupboards, a sink with the tap on and a cooker with the kettle still rocking.
    k.fill(24, 1, 6, 52, 13, 18, 'air').fill(23, 14, 6, 53, 15, 20, 'stripped_oak_wood[axis=x]').fill(23, 14, 20, 53, 14, 20, 'oak_planks').fill(23, 1, 6, 23, 13, 18, 'birch_planks')
    k.fill(24, 1, 6, 52, 1, 17, 'spruce_planks')
    for x0, x1, ajar in ((32, 38, True), (39, 45, False), (46, 52, True)):
        k.fill(x0, 1, 6, x0, 13, 18, 'birch_planks').fill(x1, 1, 6, x1, 13, 18, 'birch_planks')
        for x in range(x0 + 1, x1):
            for y in range(3, 14):
                rim = x in (x0 + 1, x1 - 1) or y in (3, 13)
                if not ajar:
                    k.set(x, y, 18, 'light_blue_terracotta' if not rim else 'birch_planks')
        if ajar:
            for j in range(x1 - x0 - 1):
                for y in range(3, 14):
                    k.set(x1, y, 19 + j, 'birch_planks' if j in (0, x1 - x0 - 2) or y in (3, 13) else 'light_blue_terracotta')
            k.set(x1 - 1, 9, 17 + x1 - x0, 'iron_block')
    # Three drawers left open, each less far than the one under it. The tea towels in them make a stair.
    for y, z in ((2, 40), (6, 32), (10, 25)):
        k.fill(24, y, 10, 31, y + 3, z, 'birch_planks').air(25, y + 1, 10, 30, y + 3, z - 1).fill(23, y, z, 32, y + 3, z, 'birch_planks').fill(24, y + 1, z, 31, y + 2, z, 'light_blue_terracotta').fill(27, y + 2, z + 1, 28, y + 2, z + 1, 'iron_block')
    k.fill(25, 3, 10, 30, 5, 23, 'birch_planks').fill(25, 7, 10, 30, 9, 23, 'birch_planks').fill(25, 11, 10, 30, 13, 17, 'birch_planks').air(25, 14, 21, 30, 15, 24)
    for i, (z, y) in enumerate(((39, 5), (38, 6), (37, 7), (36, 8), (35, 9), (34, 9), (33, 9), (31, 9), (30, 10), (29, 11), (28, 12), (27, 13), (26, 13), (24, 13), (23, 14), (22, 15), (21, 15))):
        k.fill(25, 3 if z > 32 else 7 if z > 25 else 11, z, 30, y, z, ['white_wool', 'red_wool', 'white_wool', 'light_blue_wool', 'yellow_wool'][i // 2 % 5])
    pipe(k, [(26, 1, 54), (26, 5.4, 41), (26, 6.2, 39)], 0.8, 'stripped_oak_wood[axis=z]')
    k.lump((21, 0, 50, 31, 3, 59), lambda x, y, z: math.sqrt(((x - 26) / 3.4) ** 2 + ((y - 0.6) / 1.6) ** 2 + ((z - 55) / 4) ** 2) - 1, 'stripped_oak_wood[axis=z]')
    k.fill(25, 1, 41, 27, 6, 52, 'air')
    for i in range(10):
        k.set(26, 1 + i // 2, 50 - i, 'oak_slab[type=%s]' % ('top' if i % 2 else 'bottom')).soft(26, i // 2, 50 - i, 'stripped_oak_wood[axis=z]')
    # Under the sink and in the pan cupboard.
    k.lump((38, 2, 7, 42, 13, 14), lambda x, y, z: min(rod((x, y, z), (40, 13, 11), (40, 6, 11), 1.1), rod((x, y, z), (40, 6, 11), (40, 5, 8), 1.1), rod((x, y, z), (40, 5, 8), (40, 9, 6), 1.1)), 'light_gray_concrete')
    k.air(41, 2, 18, 42, 4, 18).set(38, 2, 16, 'barrel[facing=up]').set(38, 3, 16, LAMP).fill(42, 2, 8, 42, 4, 9, 'lime_concrete')
    k.solid((44, 1, 6, 53, 10, 18), lambda x, y, z: max(math.hypot(x - 48, z - 11.5) - 3.6, 1.5 - y, y - 6.4), ['waxed_copper_block'], 'air')
    k.air(46, 6, 9, 50, 7, 14).air(48, 2, 14, 48, 3, 16).set(48, 2, 11, LAMP).set(47, 2, 10, 'white_wool').set(49, 2, 10, 'white_wool')
    k.set(35, 2, 8, 'barrel[facing=up]').set(34, 2, 8, 'white_wool').set(33, 2, 9, LAMP).fill(33, 2, 7, 37, 2, 7, 'spruce_planks').lamps(10, (35, 12), (48, 15), (41, 15))
    # The sink. The tap has been on since ten past eight.
    k.air(38, 10, 8, 49, 15, 17).fill(38, 9, 8, 49, 9, 17, 'smooth_quartz').ring(37, 9, 7, 50, 15, 18, 'smooth_quartz').fill(39, 10, 9, 48, 11, 16, 'water').fill(38, 10, 8, 49, 11, 8, 'smooth_quartz').fill(38, 10, 17, 49, 11, 17, 'smooth_quartz')
    k.ladder(38, 16, 12, 15, 'east').fill(25, 11, 18, 30, 13, 20, 'yellow_wool').fill(38, 10, 9, 38, 11, 16, 'smooth_quartz').fill(49, 10, 9, 49, 11, 16, 'smooth_quartz')
    pipe(k, smooth_run([(43.5, 16, 6), (43.5, 23, 6), (43.5, 25, 9), (43.5, 23, 12.5)]), 1.2, 'iron_block')
    k.fill(43, 12, 12, 44, 21, 13, 'light_blue_stained_glass').set(43, 14, 12, 'white_stained_glass').set(44, 18, 13, 'white_stained_glass').set(43, 20, 13, 'white_stained_glass')
    for x in (39, 48):
        k.fill(x, 16, 6, x, 19, 6, 'iron_block').fill(x - 1, 20, 6, x + 1, 20, 6, 'iron_block').set(x, 20, 7, 'red_concrete' if x == 39 else 'light_blue_concrete').set(x, 20, 5, 'iron_block')
    k.fill(36, 16, 14, 36, 16, 19, 'white_wool').fill(36, 11, 21, 36, 15, 21, 'white_wool').fill(36, 11, 21, 34, 15, 21, 'red_wool').fill(34, 16, 14, 36, 16, 20, 'red_wool')
    # The window over it, with the curtains back.
    k.air(36, 22, 2, 51, 37, 4).ring(35, 21, 3, 52, 38, 3, 'smooth_quartz').fill(36, 22, 3, 51, 37, 3, 'glass_pane').fill(43, 22, 3, 44, 37, 3, 'smooth_quartz').fill(36, 30, 3, 51, 30, 3, 'smooth_quartz').fill(35, 21, 1, 52, 21, 6, 'smooth_quartz')
    for i in range(6):
        for x in (32 + i, 55 - i):
            wave = 5 + (x % 2)
            k.fill(x, 24 + i * 2, wave, x, 39, wave, 'red_wool' if (x // 2) % 2 else 'white_wool')
    k.fill(31, 40, 6, 56, 40, 6, 'stripped_spruce_log[axis=x]')
    k.lump((36, 22, 4, 42, 27, 9), lambda x, y, z: spun((x - 38.5, y - 22, z - 5.6), [(0, 1.4), (3, 2.0), (3.6, 2.2)]), 'terracotta').lump((35, 25, 3, 43, 31, 9), lambda x, y, z: math.dist((x, y, z), (38.5, 28, 5.8)) - 2.6, 'oak_leaves[persistent=true]', soft=True)

    # The cooker: rings alight, a kettle that somebody took a bath in, and an oven with its door down.
    k.solid((53, 1, 6, 69, 15, 21), lambda x, y, z: brick((x - 61, y - 8, z - 13), 7.6, 7.4, 7.4, 1), [{'white_concrete': 6, 'smooth_quartz': 1}], 'gray_concrete')
    k.fill(54, 15, 6, 68, 15, 20, 'black_concrete').air(55, 3, 16, 67, 11, 22).fill(54, 2, 7, 68, 2, 20, 'gray_concrete').fill(54, 3, 7, 54, 12, 19, 'gray_concrete').fill(68, 3, 7, 68, 12, 19, 'gray_concrete').fill(54, 3, 6, 68, 12, 6, 'gray_concrete').fill(54, 12, 6, 68, 12, 20, 'gray_concrete')
    for i in range(10):
        k.fill(55, 2, 21 + i, 67, 2, 21 + i, 'white_concrete' if i < 8 else 'iron_block')
    k.fill(58, 2, 23, 64, 2, 26, 'gray_stained_glass').fill(55, 1, 28, 67, 1, 31, 'smooth_quartz_stairs[facing=north]').air(55, 1, 29, 67, 1, 31).fill(55, 1, 31, 67, 1, 31, 'smooth_quartz_stairs[facing=north]').fill(55, 1, 21, 67, 1, 30, 'air')
    for x in range(55, 68):
        k.set(x, 1, 31, 'smooth_quartz_stairs[facing=north]')
        for z in range(8, 19, 3):
            k.set(x, 3, z, 'iron_bars' if x % 4 else 'iron_block')
    k.fill(55, 3, 7, 67, 3, 7, 'shroomlight').fill(55, 11, 8, 67, 11, 8, 'iron_bars')
    k.lump((56, 4, 8, 66, 10, 17), lambda x, y, z: brick((x - 61, y - 6, z - 13), 4.4, 2.6, 2.8, 1), lambda x, y, z: 'light_gray_concrete' if y < 7 else 'terracotta')
    for x in (55, 58, 61, 64, 67):
        k.set(x, 13, 21, 'iron_block').set(x, 13, 22, 'red_concrete' if x == 58 else 'black_concrete')
    for x, z in ((57, 9), (65, 9), (57, 17), (65, 17)):
        k.disc(x, 16, z, 2.4, 'iron_block' if (x, z) != (65, 9) else 'sea_lantern', inner=2.4)
        k.set(x, 16, z, 'light_blue_concrete')
    kettle = [(0, 5.2), (1.5, 5.6), (5, 5.2), (8, 3.8), (9.4, 2.4)]
    body = k.solid((55, 17, 4, 73, 28, 18), lambda x, y, z: spun((x - 62.5, y - 17, z - 11), kettle), [lambda x, y, z: 'red_concrete' if y > 18 else 'light_gray_concrete'], 'air')
    pipe(k, [(67.5, 19.5, 11), (71, 23.5, 11), (72.4, 24.4, 11)], 1.0, 'red_concrete')
    k.air(61, 26, 10, 63, 28, 12).fill(59, 18, 8, 66, 18, 14, 'water')
    for p in body:
        if p[1] == 18 and k.empty(*p):
            k.set(*p, 'water')
    for x in range(57, 69):
        a = (x - 62.5) / 5.6
        if abs(a) <= 1:
            y = 25 + 7.5 * math.sqrt(1 - a * a)
            k.fill(x, round(y), 10, x, round(y) + 1, 12, 'black_concrete')
    k.fill(57, 21, 10, 57, 27, 12, 'black_concrete').fill(68, 21, 10, 68, 27, 12, 'black_concrete')
    k.lump((57, 26, 14, 64, 28, 21), lambda x, y, z: math.hypot(x - 60.5, z - 17) - 2.8 if y == 27 else 9, 'red_concrete').set(60, 28, 17, 'black_concrete')
    k.air(57, 19, 14, 59, 20, 18).fill(57, 18, 15, 59, 18, 16, 'light_gray_concrete').set(58, 17, 17, 'iron_block').set(58, 16, 17, 'iron_block').set(58, 17, 16, 'light_gray_concrete')
    k.ladder(62, 13, 19, 26, 'north', 'red_concrete')
    puff = [(74, 27, 12, 1.4), (75, 30, 13, 1.9), (74, 34, 14, 2.4)]
    for x, y, z, r in puff:
        k.ball(x, y, z, r, 'white_stained_glass')
    k.line((72, 25, 11), (74, 27, 12), 'white_stained_glass').line((74, 28, 12), (75, 30, 13), 'white_stained_glass')
    # Cupboards on the wall. One is open and there is a bed in it.
    for x0, x1 in ((22, 31), (57, 71)):
        k.fill(x0, 29, 5, x1, 40, 13, 'birch_planks').air(x0 + 1, 30, 5, x1 - 1, 39, 12).fill(x0 + 1, 35, 5, x1 - 1, 35, 12, 'birch_planks')
        mid = (x0 + x1) // 2
        for x in range(x0 + 1, x1):
            for y in range(30, 40):
                rim = x in (x0 + 1, mid, mid + 1, x1 - 1) or y in (30, 39)
                if x0 == 57 or x > mid:
                    k.set(x, y, 13, 'birch_planks' if rim else 'light_blue_terracotta')
    for j in range(4):
        k.fill(22, 30, 14 + j, 22, 39, 14 + j, 'birch_planks' if j == 3 else 'light_blue_terracotta')
    k.bed(24, 36, 6, 'east', 'white').set(27, 36, 6, 'barrel[facing=up]').set(27, 37, 6, LAMP).rug(23, 7, 28, 10, 36, 'yellow', 'white').table(28, 36, 9, 2, 2, 'birch', ('flower_pot',)).fill(23, 30, 6, 25, 32, 8, 'white_concrete').fill(23, 33, 6, 25, 33, 8, 'light_blue_concrete')
    k.fill(30, 30, 6, 30, 40, 6, 'birch_planks').ladder(30, 7, 30, 40, 'south', 'birch_planks').fill(58, 30, 6, 58, 40, 6, 'birch_planks').ladder(58, 7, 30, 40, 'south', 'birch_planks').set(28, 30, 7, 'hay_block[axis=x]').set(30, 30, 9, LAMP)
    for x, y, what in ((61, 30, 'red_concrete'), (65, 30, 'orange_stained_glass'), (69, 30, 'lime_stained_glass'), (63, 36, 'white_concrete'), (68, 36, 'light_blue_concrete')):
        k.fill(x - 1, y, 6, x + 1, y + 2, 8, what).fill(x - 1, y + 3, 6, x + 1, y + 3, 8, 'iron_block' if 'glass' in what else 'spruce_planks')
    k.set(60, 30, 10, LAMP).set(66, 36, 10, LAMP).set(60, 36, 11, 'hay_block[axis=x]').set(70, 36, 11, 'barrel[facing=up]')
    # A mouse hole behind the oven. It goes up inside the wall to the cupboard and to the top of the fridge.
    k.air(70, 1, 4, 71, 3, 6).fill(70, 0, 4, 71, 0, 6, 'coarse_dirt').set(69, 1, 5, 'smooth_quartz')
    k.air(28, 1, 3, 71, 3, 3).air(70, 1, 4, 71, 2, 4).set(72, 1, 3, 'stone_bricks').fill(29, 0, 3, 71, 0, 3, 'coarse_dirt')
    k.set(60, 3, 3, HANG).set(44, 3, 3, HANG).set(50, 1, 3, 'yellow_carpet').set(36, 1, 3, 'red_carpet')
    k.air(28, 1, 3, 28, 31, 3).ladder(28, 3, 1, 30, 'east', None)
    for y in range(1, 31):
        k.set(27, y, 3, 'stone_bricks')
    k.air(29, 30, 3, 29, 32, 4).set(29, 29, 3, 'stone_bricks').set(29, 29, 4, 'stone_bricks').air(28, 31, 3, 28, 32, 3)
    k.air(29, 30, 5, 29, 32, 6).set(30, 31, 5, 'air')
    k.air(22, 36, 7, 22, 38, 9).fill(19, 35, 7, 22, 35, 9, 'spruce_planks')
    k.loot(70, 36, 7, 'south').loot(9, 36, 10, 'east').set(9, 36, 12, LAMP).set(10, 36, 8, 'red_wool').set(17, 36, 15, 'hay_block[axis=x]').set(12, 36, 15, 'potted_oxeye_daisy')

    # The clock, and the back door open on the path.
    for y in range(24, 40):
        for z in range(24, 40):
            d = math.hypot(y - 32, z - 32)
            if d <= 7.4:
                k.set(5, y, z, 'black_concrete' if d > 6.4 else 'white_concrete')
                if d > 4.9 and d <= 6.4 and abs((math.atan2(y - 32, z - 32) / TAU * 12) % 1 - 0.5) > 0.4:
                    k.set(5, y, z, 'black_concrete')
    for (a, b), (d, e) in ten_past(0, 0, 6.4):
        k.line((6, 32 + b, 32 - a), (6, 32 + e, 32 - d), 'black_concrete')
    k.set(6, 32, 32, 'red_concrete')
    k.air(1, 1, 44, 5, 33, 57).ring(2, 1, 43, 4, 34, 58, 'smooth_quartz').air(1, 1, 44, 5, 33, 57)
    for y in range(1, 35):
        for z in (43, 58):
            k.fill(2, y, z, 5, y, z, 'smooth_quartz')
    k.fill(2, 34, 43, 5, 34, 58, 'smooth_quartz').fill(2, 0, 44, 5, 0, 57, 'spruce_planks')
    for x in range(6, 20):
        for y in range(1, 34):
            panel = 2 < x - 6 < 11 and (4 < y < 15 or 18 < y < 30)
            k.set(x, y, 58, 'light_blue_concrete').set(x, y, 57, 'light_blue_terracotta' if panel else 'light_blue_concrete').set(x, y, 59, 'light_blue_terracotta' if panel else 'light_blue_concrete')
            if panel and x - 6 in (3, 10) or panel and y in (5, 14, 19, 29):
                k.set(x, y, 57, 'light_blue_concrete').set(x, y, 59, 'light_blue_concrete')
    k.fill(17, 16, 56, 17, 17, 56, 'waxed_copper_block').fill(17, 16, 60, 17, 17, 60, 'waxed_copper_block')
    k.path([(0, 51), (6, 51)], 9, FLAG).set(6, 1, 47, LAMP)

    # The table: two cups, toast with one bite out of it and the radio on low.
    k.fill(30, 18, 32, 62, 19, 52, ['stripped_birch_wood[axis=x]', 'stripped_birch_wood[axis=x]', 'birch_planks'])
    for x, z in ((30, 32), (62, 32), (30, 52), (62, 52)):
        k.fill(x, 18, z, x, 19, z, 'air')
        s, t = 1 if x == 30 else -1, 1 if z == 32 else -1
        k.fill(x + s * 2, 1, z + t * 2, x + s * 4, 17, z + t * 4, 'stripped_birch_log[axis=y]').fill(x + s, 14, z + t, x + s * 5, 17, z + t * 5, 'birch_planks')
    k.fill(34, 16, 34, 58, 17, 34, 'birch_planks').fill(34, 16, 50, 58, 17, 50, 'birch_planks')
    for z in range(36, 50):
        for x in range(30, 63):
            if (x - 46) ** 2 / 14 ** 2 + (z - 42.5) ** 2 / 6.6 ** 2 < 1:
                k.set(x, 19, z, 'white_wool' if (x // 2 + z // 2) % 2 else 'red_wool')

    def cup(x, z, tea, handle):
        k.disc(x, 20, z, 5, 'white_concrete').disc(x, 21, z, 5.4, 'light_blue_concrete', inner=5.4)
        k.solid((x - 6, 21, z - 6, x + 6, 28, z + 6), lambda a, b, d: spun((a - x, b - 21, d - z), [(0, 2.2), (1.6, 3.2), (6, 3.9)]), [lambda a, b, d: 'light_blue_concrete' if b in (25, 26) else 'white_concrete'], tea)
        k.disc(x, 27, z, 3.2, 'air').disc(x, 26, z, 3.0, tea)
        for i in range(12):
            a = -1.4 + i * 0.26
            k.set(x + handle * (3.4 + 2.4 * math.cos(a)), 24 + 2.2 * math.sin(a), z, 'white_concrete')
    cup(37, 45, 'brown_terracotta', -1)
    cup(55, 39, 'brown_terracotta', 1)
    for x, z in ((37, 45), (55, 39)):
        k.set(x, 27, z, 'white_stained_glass').set(x + 1, 28, z, 'white_stained_glass').set(x, 29, z + 1, 'white_stained_glass')
    k.disc(47, 20, 45, 5.4, 'smooth_quartz').disc(47, 20, 45, 3.6, 'white_concrete')
    k.lump((41, 21, 39, 53, 22, 51), lambda x, y, z: max(brick((x - 47, y - 21.5, z - 45), 3.4, 1, 3.4, 0.6), 2.4 - math.hypot(x - 51, z - 42)), lambda x, y, z: 'brown_mushroom_block' if max(abs(x - 47), abs(z - 45)) > 2 else 'honeycomb_block' if (x + z) % 3 else 'smooth_sandstone')
    k.solid((33, 20, 33, 46, 29, 39), lambda x, y, z: brick((x - 39.5, y - 24, z - 36), 5.4, 4, 2.6, 1), ['stripped_dark_oak_wood[axis=x]'], 'air')
    for x in range(35, 40):
        for y in range(22, 27):
            k.set(x, y, 38, 'spruce_trapdoor[facing=south,half=bottom,open=true]' if (x + y) % 2 else 'brown_wool')
    k.fill(41, 25, 38, 43, 26, 38, 'redstone_lamp[lit=true]').set(41, 23, 39, 'smooth_quartz').set(43, 23, 39, 'smooth_quartz').fill(44, 21, 36, 44, 22, 36, 'air').set(36, 21, 35, 'jukebox').set(38, 21, 35, 'note_block').set(40, 21, 35, 'barrel[facing=up]').set(40, 22, 35, LAMP).line((44, 29, 35), (47, 38, 34), 'iron_bars')
    k.fill(40, 20, 34, 40, 20, 37, 'spruce_planks').fill(35, 20, 34, 44, 20, 37, 'spruce_planks')
    k.fill(50, 20, 48, 59, 20, 51, 'white_terracotta')
    for x in range(51, 59):
        k.set(x, 20, 48, 'gray_concrete' if x % 3 else 'white_terracotta').set(x, 20, 50, 'light_gray_concrete' if x % 4 else 'white_terracotta')

    # Two chairs. One was pushed back in a hurry and the other is warm.
    def chair(x, z, back, seat):
        def at(a, y0, b, d, y1, e, what):
            (dx, dz), (ex, ez) = k.way(back, b, a), k.way(back, e, d)
            k.fill(x + dx, y0, z + dz, x + ex, y1, z + ez, what)
        for a in (-5, 5):
            at(a, 1, -5, a, 10, -5, 'stripped_spruce_log[axis=y]')
            at(a, 1, 5, a, 32, 5, 'stripped_spruce_log[axis=y]')
        at(-5, 11, -5, 5, 12, 5, 'stripped_spruce_wood[axis=x]')
        at(-4, 13, -4, 4, 13, 4, seat)
        for y in (18, 24, 30):
            at(-5, y, 5, 5, y + 1, 5, 'stripped_spruce_wood[axis=x]')
        at(-5, 5, -5, 5, 5, -5, 'stripped_spruce_log[axis=y]')
        at(-5, 4, 5, 5, 4, 5, 'stripped_spruce_log[axis=y]')
    chair(70, 45, 'east', 'yellow_wool')
    chair(40, 27, 'north', 'red_wool')
    # A scarf over the warm one, down to the floor. Whoever sat here was in no hurry.
    for i in range(13):
        for x in range(44, 48):
            k.set(x + 2 + i, 13 - i, 27, 'red_wool' if (i // 2) % 2 else 'white_wool') if x < 45 else None
        for z in (26, 27, 28):
            for d in (0, 1):
                k.set(46 + i, 13 - i - d if 13 - i - d > 0 else 1, z, 'red_wool' if (i // 2) % 2 else 'white_wool')
    k.fill(45, 13, 26, 46, 13, 28, 'white_wool').fill(40, 13, 27, 41, 13, 28, 'shroomlight').set(40, 14, 27, 'red_carpet').set(41, 14, 27, 'red_carpet').set(40, 14, 28, 'red_carpet').set(41, 14, 28, 'red_carpet')
    k.flight(35, 14, 30, 'east', 6, 2, 'spruce_stairs', under=['red_concrete', 'white_concrete', 'light_blue_concrete']).air(38, 21, 33, 39, 22, 33)
    k.loot(36, 14, 25, 'south').loot(41, 21, 35, 'south', kind='barrel').loot(34, 2, 9, 'south', kind='barrel')
    for x, z in ((20, 40), (68, 44), (68, 56), (36, 60), (12, 26)):
        k.lamp(x, 1, z, 4, 'birch_fence', foot='smooth_quartz')
    k.note(43, 14, 27, 'The Household', 'Subject: one kitchen, ten past eight. Household not named.\nThe contractor had no breath to spare and there was no tunnel nearby that was not already being used. This was nearest the mouth.',
           'There was toast on the table and two cups out and the radio on low. Nobody could say who had been sitting in the second chair. It was warm.', facing='west')
    k.note(14, 36, 9, 'On the Fridge', 'Milk. Eggs. Ring your sister.\nIt has been ten past eight for so long that the milk is still fresh. Nobody has rung her.', facing='south')
    k.zone('subject', 30, 5, 24, 62, 28, 54)
    k.finish(ground=LAWN)


# a terrace with one house out of it

def thin_house(c):
    k = Giant(c.build('morning_thin_house', (72, 40, 50), 'the row of houses the next tunnel took one out of, doorstep to chimney. What it left is on the neighbours\' walls: the papers, the stairs and three fires'))
    brickwork, pale = {'bricks': 9, 'mud_bricks': 1, 'granite': 1}, 'smooth_sandstone'
    z0, z1 = 14, 33

    def house(x0, x1, gap, colour):
        """One of the neighbours, 18 wide. gap is the side that has been cut."""
        a, b = (x0, x1) if gap == 'east' else (x1, x0)
        s = 1 if gap == 'east' else -1
        k.fill(x0, 0, z0, x1, 0, z1, 'spruce_planks').fill(x0, 1, z0, x1, 23, z1, brickwork).air(x0 + 1, 1, z0 + 1, x1 - 1, 22, z1 - 1)
        for y in (8, 15):
            k.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'spruce_planks').fill(x0, y, z1 + 1, x1, y, z1 + 1, pale).fill(x0, y, z0 - 1, x1, y, z0 - 1, pale)
        k.fill(x0, 1, z1 + 1, x1, 1, z1 + 1, 'stone_bricks').fill(x0, 23, z1 + 1, x1, 23, z1 + 1, 'smooth_sandstone_stairs[facing=north,half=top]').fill(x0, 23, z0 - 1, x1, 23, z0 - 1, 'smooth_sandstone_stairs[facing=south,half=top]')
        for x in (x0, x1):
            k.fill(x, 1, z1 + 1, x, 22, z1 + 1, 'granite')
        high = k.gable(x0, z0, x1, z1, 24, 'brick_stairs', 'bricks', axis='x', over=1, ridge='brick_slab[type=bottom]')
        # Paper on the walls, and a second skin of brick on the end of the row.
        for x in (x0, x1):
            for z in range(z0 + 1, z1):
                for y in range(1, 23):
                    if y in (8, 15):
                        continue
                    room = 'red_terracotta' if z % 3 else 'pink_terracotta'
                    if y > 15:
                        room = 'orange_terracotta' if (z + y * 3) % 7 == 0 else 'white_terracotta'
                    elif y > 8:
                        room = 'lime_terracotta' if (z * 2 + y) % 5 else 'white_terracotta'
                    k.set(x, y, z, 'stripped_spruce_wood[axis=z]' if y in (1, 9, 16) else room)
        o = x0 - 1 if s > 0 else x1 + 1
        k.fill(o, 1, z0, o, 23, z1, brickwork).fill(o, 24, z0, o, 24, z1, 'smooth_sandstone_slab[type=bottom]').fill(o, 1, z0, o, 1, z1, 'stone_bricks').fill(o, 0, z0, o, 0, z1, 'stone_bricks')
        # The stack on the outer end smokes. The one over the gap went with the house.
        e = x0 if s > 0 else x1 - 2
        k.fill(e, 24, 21, e + 2, high + 4, 26, 'bricks').fill(e, high + 3, 21, e + 2, high + 3, 26, 'mud_bricks')
        for z in (21, 23, 25):
            k.set(e + 1, high + 5, z, 'flower_pot').fill(e + 1, high + 5, z, e + 1, high + 6, z, 'terracotta').set(e + 1, high + 7, z, 'campfire[lit=true]' if z == 23 else 'air')
        # A bay with a room in it on the street, over two floors, and the door beside it.
        bx = a + s * 5
        for y0 in (1, 9):
            k.fill(bx - 3, y0, z1 + 1, bx + 3, y0 + 6, z1 + 3, brickwork).air(bx - 2, y0, z1, bx + 2, y0 + 5, z1 + 2)
            k.fill(bx - 2, y0 + 1, z1 + 3, bx + 2, y0 + 4, z1 + 3, 'glass_pane').fill(bx, y0 + 1, z1 + 3, bx, y0 + 4, z1 + 3, 'smooth_quartz')
            k.fill(bx - 3, y0 + 1, z1 + 2, bx - 3, y0 + 4, z1 + 2, 'glass_pane').fill(bx + 3, y0 + 1, z1 + 2, bx + 3, y0 + 4, z1 + 2, 'glass_pane')
            k.fill(bx - 3, y0 + 7, z1 + 1, bx + 3, y0 + 7, z1 + 4, 'smooth_sandstone_slab[type=bottom]' if y0 > 1 else pale).fill(bx - 3, y0, z1 + 4, bx + 3, y0, z1 + 4, 'smooth_sandstone_slab[type=top]')
        dx = a + s * 12
        k.air(dx, 1, z1, dx + 1, 5, z1 + 1).fill(dx - 1, 1, z1 + 2, dx - 1, 5, z1 + 2, 'smooth_quartz').fill(dx + 2, 1, z1 + 2, dx + 2, 5, z1 + 2, 'smooth_quartz').fill(dx - 1, 6, z1 + 2, dx + 2, 6, z1 + 3, 'smooth_quartz')
        k.door(dx + 1, 1, z1, 'south', colour, double=True, opened=gap == 'east').fill(dx, 3, z1, dx + 1, 4, z1, 'glass_pane').fill(dx, 5, z1, dx + 1, 5, z1, 'smooth_quartz').fill(dx - 1, 0, z1 + 1, dx + 2, 0, z1 + 3, 'smooth_quartz')
        k.fill(dx - 1, 9, z1 + 1, dx + 2, 9, z1 + 1, 'smooth_quartz')
        for y in (10, 17):
            k.fill(dx, y, z1, dx + 1, y + 3, z1, 'glass_pane').set(dx, y - 1, z1 + 1, 'smooth_quartz_stairs[facing=north,half=top]').set(dx + 1, y - 1, z1 + 1, 'smooth_quartz_stairs[facing=north,half=top]').fill(dx, y + 4, z1 + 1, dx + 1, y + 4, z1 + 1, 'smooth_quartz_slab[type=top]')
            k.set(dx, y, z1 + 1, 'potted_red_tulip').set(dx + 1, y, z1 + 1, 'potted_oxeye_daisy')
        k.fill(bx - 1, 17, z1, bx + 1, 20, z1, 'glass_pane').fill(bx - 1, 16, z1 + 1, bx + 1, 16, z1 + 1, 'smooth_quartz_slab[type=top]').fill(bx - 1, 21, z1 + 1, bx + 1, 21, z1 + 1, 'smooth_quartz_slab[type=top]')
        for x in (a + s * 4, a + s * 12):
            for y in (2, 10, 17):
                k.fill(x, y, z0, x + 1, y + 3, z0, 'glass_pane').fill(x, y - 1, z0 - 1, x + 1, y - 1, z0 - 1, 'smooth_quartz_slab[type=top]')
        k.fill(a, 1, z0 - 1, a, 23, z0 - 1, 'gray_concrete')
        # Inside, the same on both sides of the gap and the wrong way round on one of them.
        k.fill(a + s * 10, 1, z0 + 1, a + s * 10, 7, z1 - 1, 'white_terracotta').air(a + s * 10, 1, z0 + 15, a + s * 10, 3, z0 + 16).fill(a + s * 10, 9, z0 + 1, a + s * 10, 14, z1 - 1, 'white_terracotta').air(a + s * 10, 9, z0 + 15, a + s * 10, 11, z0 + 16)
        k.fill(a + s * 10, 16, z0 + 1, a + s * 10, 22, z1 - 1, 'white_terracotta').air(a + s * 10, 16, z0 + 15, a + s * 10, 18, z0 + 16)
        for y, n, z, d, us in ((1, 8, z1 - 4, -1, (15, 16)), (9, 7, z0 + 5, 1, (11, 12))):
            for u in us:
                q = a + s * u
                k.fill(q, y + n - 1, z + d * 3, q, y + n - 1, z + d * (n - 1), 'air')
                for i in range(n):
                    k.set(q, y + i, z + d * i, 'spruce_stairs[facing=%s]' % ('north' if d < 0 else 'south'))
                    if i:
                        k.fill(q, y, z + d * i, q, y + i - 1, z + d * i, 'spruce_planks')
        # Front room, kitchen, two bedrooms, a bathroom and a loft.
        fx = a + s
        k.hearth(fx, 1, z0 + 14, gap if gap == 'east' else 'west', 'bricks', 'smooth_quartz_slab[type=top]')
        k.rug(a + s * 4, z0 + 12, a + s * 8, z1 - 3, 1, 'red' if s > 0 else 'light_blue', 'yellow').chair(a + s * 4, 1, z1 - 2, 'north', 'birch_stairs').chair(a + s * 6, 1, z1 - 2, 'north', 'birch_stairs').set(a + s * 8, 1, z1 - 2, 'barrel[facing=up]').set(a + s * 8, 2, z1 - 2, LAMP)
        k.fill(a + s * 2, 1, z0 + 1, a + s * 7, 1, z0 + 1, 'birch_planks').fill(a + s * 2, 2, z0 + 1, a + s * 7, 2, z0 + 1, 'smooth_quartz_slab[type=bottom]').set(a + s * 4, 1, z0 + 1, 'smoker[facing=south,lit=true]').set(a + s * 7, 2, z0 + 1, 'air').set(a + s * 7, 1, z0 + 1, 'water_cauldron[level=3]')
        k.table(min(a + s * 4, a + s * 6), 1, z0 + 5, 3, 2, 'birch', ('cake[bites=2]', 'flower_pot', 'candle[candles=2,lit=true]')).chair(a + s * 5, 1, z0 + 7, 'north', 'birch_stairs').chair(a + s * 5, 1, z0 + 4, 'south', 'birch_stairs')
        k.bed(a + s * 4, 9, z1 - 2, 'south', 'red' if s > 0 else 'light_blue').bed(a + s * 5, 9, z1 - 2, 'south', 'red' if s > 0 else 'light_blue').set(a + s * 7, 9, z1 - 1, 'barrel[facing=up]').set(a + s * 7, 10, z1 - 1, LAMP).rug(a + s * 3, z0 + 11, a + s * 7, z0 + 15, 9, 'white', 'yellow')
        k.fill(a + s * 2, 9, z0 + 2, a + s * 2, 9, z0 + 5, 'smooth_quartz').set(a + s * 2, 9, z0 + 3, 'water_cauldron[level=3]').set(a + s * 2, 9, z0 + 4, 'water_cauldron[level=3]').set(a + s * 6, 9, z0 + 1, 'quartz_stairs[facing=north]').set(a + s * 8, 9, z0 + 1, 'water_cauldron[level=1]')
        k.bed(a + s * 3, 16, z0 + 4, 'north', 'yellow').set(a + s * 5, 16, z0 + 2, 'barrel[facing=up]').set(a + s * 5, 17, z0 + 2, 'potted_cornflower').shelves(min(a + s * 7, a + s * 9), 16, z0 + 1, 'south', 1, 3).desk(min(a + s * 4, a + s * 6), 16, z1 - 1, 'north', 3, 'birch').rug(a + s * 3, z0 + 8, a + s * 7, z0 + 12, 16, 'red' if s > 0 else 'light_blue')
        for y in (6, 13, 20):
            for dz in (4, 14):
                k.set(a + s * 6, y + (y < 20), z0 + dz, HANG).set(a + s * 14, y + (y < 20), z0 + dz, HANG)
        return high
    house(2, 19, 'east', 'mangrove_door')
    house(50, 67, 'west', 'warped_door')

    # What is left of the house between them, on the wall of each neighbour. The second wall is the first one in a mirror.
    papers = ({'yellow_terracotta': 1}, 'light_blue_terracotta', 'white_terracotta')
    for x, s in ((20, 1), (49, -1)):
        for z in range(z0 - 1, z1 + 2):
            for y in range(1, 24 + min(z - z0 + 2, z1 + 2 - z, 11)):
                rim = z in (z0 - 1, z1 + 1)
                if rim and y > 23:
                    continue
                level = min(2, (y - 1) // 8 if y < 16 else 2)
                front = z > z0 + 10
                if y in (8, 15):
                    what = 'stripped_dark_oak_log[axis=x]' if z % 2 else 'gray_concrete'
                elif z == z0 + 10 and y < 23:
                    what = 'light_gray_concrete'
                elif y > 22:
                    what = 'bricks'
                elif rim:
                    what = 'stone_bricks' if y % 3 else 'bricks'
                elif not front and level == 1:
                    what = 'light_blue_concrete' if (y + z) % 2 else 'white_concrete' if y < 13 else 'white_terracotta'
                elif not front and level == 0:
                    what = 'yellow_terracotta' if y < 5 else 'smooth_sandstone'
                elif level == 0:
                    what = 'red_terracotta' if z % 3 else 'pink_terracotta'
                elif level == 1:
                    what = 'lime_terracotta' if (z * 2 + y) % 5 else 'white_terracotta'
                else:
                    what = 'orange_terracotta' if (z + y * 3) % 7 == 0 else 'white_terracotta'
                k.set(x, y, z, what)
        # Its fires, one over the other, and the flue up to where the chimney was.
        for y in (1, 9, 16):
            k.fill(x, y, z0 + 13, x, y + 4, z0 + 17, 'smooth_quartz' if y != 9 else 'stripped_spruce_log[axis=y]').fill(x, y, z0 + 14, x, y + 2, z0 + 16, 'black_concrete').fill(x + s, y + 4, z0 + 13, x + s, y + 4, z0 + 17, 'smooth_quartz_slab[type=top]' if y != 9 else 'spruce_slab[type=top]')
            k.set(x + s, y, z0 + 15, 'campfire[lit=true]' if y == 1 else 'air')
            k.fill(x, y + 5, z0 + 15, x, min(30, y + 7), z0 + 15, 'black_concrete')
        for i, what in ((13, 'candle[candles=3,lit=true]'), (15, 'decorated_pot[facing=%s]' % ('east' if s > 0 else 'west')), (17, 'potted_red_tulip')):
            k.set(x + s, 14, z0 + i, what)
        # The stairs that went up it: a zigzag of what the paint did not reach, with a few treads still in the wall.
        for i in range(8):
            z = z0 + 9 - i
            k.fill(x, 1 + i, z, x, 1 + i, z, 'stripped_dark_oak_wood[axis=y]').set(x, 2 + i, z, 'brown_terracotta')
            if i < 7:
                k.set(x, 9 + i, z0 + 2 + i, 'stripped_dark_oak_wood[axis=y]').set(x, 10 + i, z0 + 2 + i, 'brown_terracotta')
        # A bath that hangs by its own pipes, a coat on its hook, a shelf with a clock on it, a picture and a door on to nothing.
        if s > 0:
            k.fill(x + 1, 9, z0 + 2, x + 3, 9, z0 + 6, 'smooth_quartz').fill(x + 1, 10, z0 + 2, x + 3, 10, z0 + 6, 'smooth_quartz').fill(x + 2, 10, z0 + 3, x + 2, 10, z0 + 5, 'water').fill(x + 1, 11, z0 + 4, x + 1, 12, z0 + 4, 'iron_bars').set(x + 2, 12, z0 + 4, 'iron_bars').fill(x + 1, 1, z0 + 2, x + 1, 8, z0 + 2, 'gray_concrete')
        else:
            k.fill(x - 1, 16, z0 + 3, x - 2, 16, z0 + 6, 'spruce_planks').bed(x - 1, 17, z0 + 5, 'north', 'white').set(x - 2, 17, z0 + 6, 'barrel[facing=up]').set(x - 2, 18, z0 + 6, LAMP)
    k.set(21, 13, 20, 'red_wool').set(21, 12, 20, 'red_wool').set(48, 12, 22, 'white_wool').set(48, 11, 22, 'white_wool')
    for x, s in ((20, 1), (49, -1)):
        k.fill(x, 18, z0 + 12, x, 20, z0 + 12, 'spruce_planks')

    # The gap itself: the plan of the house in black, a doorstep, two pints and the path that still goes to it.
    for x in range(21, 49):
        for z in range(z0 - 1, z1 + 2):
            edge = z in (z0, z1) or z == z0 + 10 or x == 34 and z > z0 + 10 or x == 30 and z < z0 + 10
            k.set(x, 0, z, 'black_concrete' if edge and x not in (34, 35, 36) or edge and z == z0 + 10 and x % 9 else {'smooth_stone': 4, FLAG: 3, 'light_gray_concrete': 1})
    for x in range(21, 49):
        for z in (z0, z1):
            if x not in range(33, 37):
                k.set(x, 1, z, 'brick_slab[type=bottom]' if (x * 7 + z) % 4 else 'air')
    k.fill(32, 1, z1 + 1, 37, 1, z1 + 2, 'smooth_quartz').fill(32, 1, z1 + 3, 37, 1, z1 + 3, 'smooth_quartz_stairs[facing=north]').fill(32, 1, z1, 37, 1, z1, 'smooth_quartz_stairs[facing=south]')
    k.set(32, 2, z1 + 1, 'white_stained_glass').set(32, 3, z1 + 1, 'white_candle').set(33, 2, z1 + 1, 'white_stained_glass').set(33, 3, z1 + 1, 'white_candle').set(34, 2, z1 + 2, 'brown_carpet').set(35, 2, z1 + 2, 'brown_carpet').set(37, 2, z1 + 1, 'potted_red_tulip')
    # The three front gardens and the wall along the street. The bell on the middle gate still rings.
    for x0, x1, gate in ((1, 20, 14), (21, 48, 34), (49, 68, 55)):
        for x in range(x0, x1 + 1):
            if x in (gate, gate + 1):
                continue
            k.fill(x, 1, 43, x, 2, 43, brickwork).set(x, 3, 43, 'smooth_sandstone_slab[type=bottom]')
        for x in (gate - 1, gate + 2):
            k.fill(x, 1, 43, x, 3, 43, 'granite').set(x, 4, 43, LAMP)
        k.path([(gate + 0.5, 37), (gate + 0.5, 49)], 2, FLAG)
        for z in range(36, 43):
            for x in (x0, x1):
                k.fill(x, 1, z, x, 2, z, 'oak_leaves[persistent=true]')
    k.fill(33, 4, 43, 36, 5, 43, 'stripped_spruce_log[axis=x]').air(34, 4, 43, 35, 4, 43).set(34, 4, 43, 'bell[attachment=ceiling,facing=north]')
    for x in range(1, 70):
        for z in range(37, 43):
            if k.b.grid.get((x, 0, z)) is None:
                k.set(x, 0, z, 'grass_block')
                if k.rng.random() < 0.22 and k.empty(x, 1, z):
                    k.set(x, 1, z, ['red_tulip', 'white_tulip', 'short_grass', 'dandelion', 'oxeye_daisy'][k.rng.randrange(5)])
    k.path([(3, 47), (70, 47)], 3, FLAG)
    # Behind: three yards with their washing, a shed and a wall that somebody small has made a hole in.
    for x in (1, 20, 49, 68):
        k.fill(x, 1, 2, x, 3, z0 - 1, brickwork).fill(x, 4, 2, x, 4, z0 - 1, 'smooth_sandstone_slab[type=bottom]')
    k.fill(1, 1, 2, 68, 3, 2, brickwork).fill(1, 4, 2, 68, 4, 2, 'smooth_sandstone_slab[type=bottom]').air(33, 1, 2, 36, 4, 2).fill(32, 1, 2, 32, 5, 2, 'granite').fill(37, 1, 2, 37, 5, 2, 'granite')
    for x in (15, 54):
        k.fill(x, 1, z0, x + 1, 4, z0, 'bricks').fill(x, 1, z0 - 1, x + 1, 4, z0 - 1, 'air').door(x, 1, z0, 'north', 'spruce_door', opened=x == 15).fill(x, 3, z0 - 1, x + 1, 3, z0 - 1, 'smooth_quartz_slab[type=bottom]')
    k.fill(54, 1, z0 + 1, 54, 2, z0 + 1, 'barrel[facing=up]').fill(55, 1, z1 - 1, 56, 2, z1 - 1, 'barrel[facing=up]').set(55, 3, z1 - 1, 'spruce_planks')
    k.fill(12, 1, 4, 17, 4, 8, 'spruce_planks').air(13, 1, 5, 16, 3, 7).door(14, 1, 8, 'south', 'birch_door').fill(11, 5, 3, 18, 5, 9, 'spruce_slab[type=bottom]').set(13, 1, 5, 'barrel[facing=up]').set(16, 1, 5, 'composter').set(16, 1, 7, 'hay_block[axis=x]').set(14, 3, 5, HANG)
    for x0, x1 in ((3, 18), (51, 66)):
        k.fill(x0, 1, 11, x0, 6, 11, 'birch_fence').fill(x1, 1, 11, x1, 6, 11, 'birch_fence').fill(x0, 7, 11, x1, 7, 11, 'white_wool')
        for i in range(x0 + 2, x1 - 1):
            if (i - x0) % 5 < 3:
                k.fill(i, 4 + i % 2, 11, i, 6, 11, ['red_wool', 'light_blue_wool', 'yellow_wool'][(i - x0) // 5 % 3])
    for x in (22, 47):
        k.lamp(x, 1, 6, 5, 'birch_fence', foot='stone_bricks').lamp(x, 1, 38, 5, 'birch_fence', foot='stone_bricks')

    # Somebody went across. A plank from loft to loft, a line to hold on to, and the door over there is shut from inside.
    for x0, x1, s in ((2, 19, 1), (50, 67, -1)):
        k.fill(x0 + 1, 23, z0 + 1, x1 - 1, 23, z1 - 1, 'spruce_planks')
        lx = 17 if s > 0 else 52
        k.ladder(lx, z0 + 2, 16, 23, 'south', 'white_terracotta').air(lx, 24, z0 + 2, lx, 26, z0 + 2)
        for z in range(z0 + 6, z1 - 5, 6):
            k.set(x0 + 9, 24, z, 'barrel[facing=up]').set(x0 + 9, 25, z, LAMP)
        for i in range(5):
            k.set(x0 + 4 + i * 2, 24, z1 - 4, ['white_wool', 'barrel[facing=up]', 'spruce_planks', 'composter', 'hay_block[axis=x]'][i])
    for x in (19, 20, 49, 50):
        k.air(x, 24, 27, x, 26, 29).fill(x, 27, 26, x, 27, 30, 'stripped_spruce_log[axis=z]')
    for x in range(20, 50):
        sag = round(1.3 * math.sin(math.pi * (x - 20) / 29))
        k.set(x, 23 - sag, 28, 'spruce_planks' if x % 5 else 'stripped_spruce_log[axis=x]')
        if x % 7 == 3:
            k.set(x, 24 - sag, 29, 'birch_fence').set(x, 23 - sag, 29, 'spruce_slab[type=top]')
    k.fill(57, 24, 20, 58, 24, 21, 'white_wool').bed(61, 24, 19, 'west', 'red').set(61, 24, 20, 'birch_planks').set(61, 25, 20, 'candle[candles=3,lit=true]').rug(57, 23, 62, 27, 24, 'red', 'yellow')
    # What was painted on the end of the row when there was something to sell.
    for x, way in ((1, 'west'), (68, 'east')):
        for z in range(z0 + 1, z1):
            for y in range(3, 22):
                if grain(x, y, z, 0.7) > -0.62:
                    k.set(x, y, z, 'green_terracotta' if z not in (z0 + 1, z1 - 1) and y not in (3, 21) else 'white_terracotta')
        for y, word in ((15, 'TEN'), (9, 'PAST'), (4, 'TEA')):
            k.print_(word, x, y, 23.5, way, 'white_terracotta')
    k.loot(64, 24, 20, 'west').loot(6, 1, 15, 'south', kind='barrel').loot(16, 1, 6, 'west', kind='barrel')
    k.note(31, 1, z1 + 3, 'Thin Point', 'Where the tunnel opened the nearest thing was a house. It was taken with the doorstep and the chimney and the bread in the oven.\nWhat is left is the shape. It is dry in there. It smells of toast.',
           'If you are reading this you know what the next copy is made of. It is a house with nobody in it, and everyone in it is only just out of sight.', facing='south')
    k.note(59, 24, 24, 'To Number Eight', 'I could still hear your radio through the wall after the wall was all there was.\nI have put the chain on downstairs. If you come back, come over the plank. I have kept your post.', facing='west')
    k.zone('thin', 24, 0, z0 + 1, 45, 6, z1 - 1)
    k.lawn(LAWN, lambda x, z: max(abs(x - 35) / 37, abs(z - 25) / 26), edge=5)
    k.finish(ground=LAWN)


# the slipper

def post(c):
    k = Giant(c.build('morning_post', (52, 22, 44), 'the camp the Division left in the Morning: somebody came down in a hurry and stepped out of their slippers. One is dry inside and has a bed in the toe'))
    def tartan(u, v):
        a, b = round(u) % 8 < 2, round(v) % 8 < 2
        return 'black_wool' if a and b else 'green_wool' if a or b else 'yellow_wool' if round(u) % 8 == 5 and round(v) % 8 == 5 else 'red_wool'

    def slipper(o, yaw, roll=0.0):
        """One slipper 34 long. u runs from the heel to the toe, v up and w across."""
        t = turned(o, yaw=yaw, roll=roll)

        def plan(u, w, more=0.0):
            half = lerp([(-17, 4.4), (-13, 6.6), (-4, 6.3), (6, 7.9), (12, 7.6), (15, 5.4), (17.4, 1.5)], u) + more
            return abs(w + 0.5 * math.sin(u * 0.13)) - half if -17.4 <= u <= 17.6 else 1.0

        def upper(u, w):
            """How high it stands over its sole."""
            if u < -1:
                return lerp([(-17, 9.4), (-12, 7.6), (-6, 5.2), (-1, 4.6)], u)
            return lerp([(-1, 5.0), (0, 10.4), (4, 11.0), (10, 9.6), (15, 6.2), (17.6, 2.5)], u) * math.sqrt(max(0.02, 1 - (w / 9.2) ** 2))

        def rule(x, y, z):
            u, v, w = t(x, y, z)
            return max(plan(u, w, 0.9 if v < 2 else 0), -v, v - max(1.99, upper(u, w)))
        return t, rule, plan, upper
    t, rule, plan, upper = slipper((26, 1, 25), 0)

    def skin(x, y, z):
        u, v, w = t(x, y, z)
        if v < 2:
            return 'brown_terracotta' if v < 1 else 'stripped_dark_oak_wood[axis=x]'
        if -2.2 < u < 1.6 and v > 4 or u < -1 and v > upper(u, w) - 1.1:
            return 'white_wool'
        return tartan(u * 1.0 + (v * 0.5 if u > 6 else 0), w if abs(w) < 5 and v > 6 else v)
    body = k.solid((6, 1, 14, 46, 14, 36), rule, [skin, lambda x, y, z: 'white_wool' if t(x, y, z)[1] >= 2 else 'spruce_planks'], 'air')
    # The open heel, lined with fleece and trodden down by the way in.
    for x, y, z in sorted(body):
        u, v, w = t(x, y, z)
        if v >= 2 and plan(u, w) < -1.6 and (u < 0.5 or v < upper(u, w) - 1.8):
            k.set(x, y, z, 'air')
    for x, y, z in sorted(body):
        u, v, w = t(x, y, z)
        if 1 <= v < 2 and plan(u, w) < -1.4:
            k.set(x, y, z, 'white_wool' if (x * 3 + z * 5) % 11 else 'light_gray_wool')
    k.air(7, 3, 23, 12, 13, 27).fill(8, 2, 23, 10, 2, 27, 'red_wool').fill(5, 1, 23, 7, 1, 27, 'spruce_stairs[facing=east]').air(5, 2, 23, 7, 6, 27)
    # In the toe: the bed, the stores and the lamp of the last party.
    k.bed(35, 3, 22, 'east', 'red').bed(35, 3, 27, 'east', 'white').set(37, 3, 24, 'barrel[facing=up]').set(37, 4, 24, LAMP).fill(33, 3, 20, 33, 3, 21, 'barrel[facing=up]').set(33, 4, 20, 'barrel[facing=south]').set(32, 3, 29, 'smithing_table').set(31, 3, 29, 'crafting_table').set(33, 3, 29, 'water_cauldron[level=3]')
    k.rug(29, 23, 34, 26, 3, 'red', 'yellow').set(29, 3, 20, 'chest[facing=south]').set(30, 3, 20, 'furnace[facing=south]').set(29, 3, 29, 'spruce_stairs[facing=south]').lamps(8, (30, 25), (36, 25))
    k.set(36, 3, 19, 'air').table(20, 3, 23, 3, 2, 'birch', (), None).set(20, 4, 23, 'flower_pot').set(22, 4, 24, 'candle[candles=2,lit=true]').chair(19, 3, 24, 'east', 'birch_stairs').chair(23, 3, 23, 'west', 'birch_stairs')
    # The bobble on the front of it.
    hx = max(y for x, y, z in body if x == 29 and z == 25)
    k.lump((23, hx - 3, 19, 35, hx + 6, 31), lambda x, y, z: math.dist((x, y, z), (29, hx + 1.6, 25)) - 2.7 + 0.5 * math.sin(x * 2.1 + y * 1.7 + z * 2.9), ['white_wool', 'white_wool', 'yellow_wool'])
    k.lamp(15, 3, 21, 4, 'birch_fence', foot='birch_planks').lamp(22, 3, 28, 4, 'birch_fence', foot='birch_planks')
    # The other one lies on its side, sole to the wind, and keeps the wood dry.
    t2, rule2, plan2, upper2 = slipper((29, 7.4, 8.4), 8)

    def side(x, y, z):
        """The second one turned on its edge."""
        return x, 1 + (13.5 - z), y + 1.0

    def rule_side(x, y, z):
        a, b, d = side(x, y, z)
        u = a - 29
        w, v = d - 8.6, b - 1
        return max(plan(u, w, 0.9 if v < 2 else 0), -v, v - max(1.99, upper(u, w)))

    def skin_side(x, y, z):
        a, b, d = side(x, y, z)
        u, w, v = a - 29, d - 8.6, b - 1
        if v < 2:
            return 'stripped_spruce_wood[axis=x]' if (round(u) + abs(round(w))) % 5 == 0 or plan(u, w) > -0.6 else 'brown_terracotta'
        return 'white_wool' if -2.2 < u < 1.6 and v > 4 or u < -1 and v > upper(u, w) - 1.1 else tartan(u, w if v > 6 else v)
    other = k.solid((10, 0, 0, 48, 18, 14), rule_side, [skin_side, 'white_wool'], 'air')
    for x, y, z in sorted(other):
        a, b, d = side(x, y, z)
        u, w, v = a - 29, d - 8.6, b - 1
        if v >= 2 and plan(u, w) < -1.6 and (u < 0.5 or v < upper(u, w) - 1.8):
            k.set(x, y, z, 'air')
    for i in range(14):
        k.soft(20 + i % 7, 2 + i // 7, 9 + i % 2, 'stripped_birch_log[axis=z]')
    k.set(34, 2, 8, 'hay_block[axis=x]').set(35, 2, 8, 'hay_block[axis=z]').set(36, 2, 7, LAMP)
    # Outside: a fire between them, the crates and what they hung up to dry.
    k.lawn(LAWN, lambda x, z: max(abs(x - 26) / 27, abs(z - 22) / 23), edge=5)
    k.path([(2, 25), (9, 25)], 5, FLAG).path([(3, 25), (3, 15), (12, 15)], 3, FLAG)
    k.fill(4, 1, 30, 6, 1, 32, 'stone_brick_slab[type=bottom]').set(5, 1, 31, 'campfire[lit=true]').set(2, 1, 31, 'stripped_birch_log[axis=z]').set(5, 1, 34, 'stripped_birch_log[axis=x]').set(4, 1, 34, 'stripped_birch_log[axis=x]').set(8, 1, 33, 'water_cauldron[level=3]')
    k.fill(42, 1, 36, 44, 1, 38, 'barrel[facing=up]').set(43, 2, 37, 'barrel[facing=east]').set(42, 2, 36, LAMP).set(45, 1, 38, 'hay_block[axis=x]').lamp(3, 1, 20, 4, 'birch_fence', foot='stone_bricks').lamp(48, 1, 25, 4, 'birch_fence', foot='stone_bricks').lamp(14, 1, 38, 4, 'birch_fence', foot='stone_bricks')
    k.loot(35, 3, 20, 'south', kind='barrel').loot(29, 3, 20, 'south')
    k.note(27, 3, 28, 'Post 4, The Morning', 'Requisition: one bed, one bench, stores for three. Mend the lamp and it all works. Only here.\nDo not eat the toast. It is not ours.',
           'If the tap is running when you arrive it was running when we arrived. The slipper was still warm. We have not found the foot.', facing='north')
    k.zone('post', 15, 2, 19, 40, 9, 31)
    k.finish(ground=LAWN)


# the landing

def landing(c):
    k = Giant(c.build('morning_landing', (101, 66, 106), 'the landing at the top of the stairs: the alarm on the table has been going since ten past eight and nobody has come up to turn it off. What stands at the end of it keeps the same time'))
    F = 8
    wood, dark = ['stripped_oak_wood[axis=x]', 'oak_planks', 'stripped_oak_wood[axis=x]'], 'stripped_dark_oak_wood[axis=y]'
    # The floor, boards and all, and the rug the whole house has walked over.
    k.fill(18, 0, 14, 82, F - 1, 76, 'spruce_planks')
    for x in range(18, 83):
        for z in range(14, 77):
            d = math.hypot(x - 50, z - 45)
            rug = ['red_wool', 'red_wool', 'white_wool', 'light_blue_wool', 'white_wool', 'red_wool', 'yellow_wool', 'red_wool'][int(d / 2.8) % 8] if d < 22.4 else None
            k.set(x, F, z, rug or (wood[(z // 2) % 3] if (x + z // 2 * 7) % 13 else 'stripped_spruce_log[axis=y]'))
    # Four steps of a giant with a runner down the middle that takes them in halves.
    for i in range(4):
        top, z = F - 2 * i, 77 + i * 6
        k.fill(36, 0, z, 64, top - 1, z + 5, 'spruce_planks').fill(36, top, z, 64, top, z + 5, 'stripped_oak_wood[axis=x]').fill(36, top - 1, z + 5, 64, top - 1, z + 5, 'smooth_quartz')
        k.fill(36, top, z + 6, 64, top, z + 6, 'stripped_oak_wood[axis=x]')
        k.fill(45, top, z, 55, top, z + 5, 'red_wool').fill(45, top, z, 45, top, z + 6, 'yellow_wool').fill(55, top, z, 55, top, z + 6, 'yellow_wool').fill(46, top, z + 6, 54, top, z + 6, 'red_wool')
        if i < 4:
            k.fill(44, top - 1, z + 7, 56, top - 1, z + 7, 'smooth_quartz_stairs[facing=north]' if top > 1 else 'air')
            k.fill(43, top - 1, z + 8, 57, top - 1, z + 8, 'air') if top - 1 > F - 2 * (i + 1) else None
            k.fill(46, top - 1, z + 6, 54, top - 1, z + 6, 'red_wool').fill(43, top - 1, z + 7, 43, top - 1, z + 7, 'gold_block').fill(57, top - 1, z + 7, 57, top - 1, z + 7, 'gold_block')
    k.fill(44, 1, 101, 56, 1, 101, 'smooth_quartz_stairs[facing=north]').fill(34, 0, 101, 66, 0, 103, FLAG)

    def post(x, z, y0, y1):
        """A newel post with a ball on it."""
        k.fill(x - 1, y0, z - 1, x + 1, y1, z + 1, dark).fill(x - 2, y0, z - 2, x + 2, y0 + 2, z + 2, 'dark_oak_planks').fill(x - 2, y1 - 3, z - 2, x + 2, y1 - 2, z + 2, 'dark_oak_planks').fill(x - 2, y1 - 7, z - 2, x + 2, y1 - 7, z + 2, 'dark_oak_planks')
        for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            k.fill(x + a, y0 + 4, z + b, x + a, y1 - 9, z + b, 'air')
        k.lump((x - 3, y1 + 1, z - 3, x + 3, y1 + 6, z + 3), lambda a, b, d: math.dist((a, b, d), (x, y1 + 3, z)) - 2.5, ['stripped_oak_wood[axis=y]', 'oak_planks'])

    def spindle(x, z, y0, y1):
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            k.set(x, y, z, 'smooth_quartz')
            if 0.12 < t < 0.42 or t > 0.9 or t < 0.06:
                for a, b in DIRS.values():
                    k.soft(x + a, y, z + b, 'smooth_quartz')
    # The banister. Its rail is three wide and goes from the top of the stairs to the walls.
    R = F + 11
    for x0, x1, z0, z1 in ((20, 34, 75, 75), (66, 80, 75, 75), (19, 19, 58, 74), (81, 81, 58, 74)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x + z) % 4 == 0:
                    spindle(x, z, F + 1, R - 2)
        k.fill(x0 - (x0 == x1), R - 1, z0 - (z0 == z1), x1 + (x0 == x1), R - 1, z1 + (z0 == z1), 'dark_oak_planks').fill(x0 - (x0 == x1), R, z0 - (z0 == z1), x1 + (x0 == x1), R, z1 + (z0 == z1), 'stripped_dark_oak_wood[axis=%s]' % ('x' if z0 == z1 else 'z'))
        k.fill(x0, F + 1, z0, x1, F + 1, z1, 'dark_oak_planks')
    for x in (35, 65):
        post(x, 75, F + 1, R + 4)
        post(x, 101, 1, 15)
        for i in range(24):
            z, y = 77 + i, R - i * 8 // 24
            k.fill(x - 1, y - 1, z, x + 1, y, z, 'stripped_dark_oak_wood[axis=z]')
            if i % 3 == 1:
                spindle(x, z, F - 2 * (i // 6) + 1, y - 2)
    for x, z in ((19, 75), (81, 75)):
        post(x, z, F + 1, R + 4)

    # Three walls with nothing behind them but what holds them up.
    H = 34

    def paper(u, y):
        if y < F + 4:
            return 'smooth_quartz'
        if y == F + 11 or y == H - 3:
            return 'stripped_oak_wood[axis=y]'
        if y > H - 2:
            return 'smooth_quartz'
        if y < F + 11:
            return 'yellow_terracotta' if u % 6 in (0, 5) or y in (F + 4, F + 10) else 'orange_terracotta'
        return 'pink_terracotta' if (u % 10, y % 8) in ((2, 3), (1, 4), (3, 4), (2, 5), (7, 7), (6, 0), (8, 0), (7, 1)) else 'green_terracotta' if (u % 10, y % 8) in ((2, 2), (7, 6)) else 'smooth_sandstone' if (u // 2) % 5 < 3 else 'white_terracotta'
    for y in range(F + 1, H + 1):
        for x in range(18, 83):
            k.set(x, y, 15, paper(x, y)).set(x, y, 14, 'smooth_sandstone')
        for z in range(16, 58):
            k.set(18, y, z, paper(z, y)).set(17, y, z, 'smooth_sandstone').set(82, y, z, paper(z, y)).set(83, y, z, 'smooth_sandstone')
    for y in range(0, H + 1):
        for x in range(17, 84):
            if x % 5 == 2 or y in (0, 1, F, 21, H):
                k.set(x, y, 13, 'spruce_planks' if y in (0, 1, F, 21, H) else 'stripped_spruce_log[axis=y]')
            elif y < F:
                k.set(x, y, 13, 'bricks')
            elif (x + y * 2) % 9 == 0:
                k.set(x, y, 13, 'spruce_slab[type=top]')
        for z in range(13, 78):
            for x in (16, 84):
                if y > F and z > 57:
                    continue
                if z % 5 == 3 or y in (0, 1, F, 21, H):
                    k.set(x, y, z, 'spruce_planks' if y in (0, 1, F, 21, H) else 'stripped_spruce_log[axis=y]')
                elif y < F:
                    k.set(x, y, z, 'bricks')
                elif (z + y * 2) % 9 == 0:
                    k.set(x, y, z, 'spruce_slab[type=top]')
    k.fill(17, 0, 13, 17, F, 77, 'bricks').fill(83, 0, 13, 83, F, 77, 'bricks').fill(17, 0, 77, 35, F - 1, 77, 'bricks').fill(65, 0, 77, 83, F - 1, 77, 'bricks').fill(17, F, 77, 35, F, 77, 'smooth_quartz').fill(65, F, 77, 83, F, 77, 'smooth_quartz')
    for x in (20, 26, 32, 68, 74, 80):
        k.fill(x, 0, 78, x, F - 1, 78, 'smooth_quartz')
    pipe(k, [(15, 1, 24), (15, 30, 24), (15, 30, 50), (15, 1, 50)], 0.6, 'waxed_copper_block')
    pipe(k, [(85, 1, 30), (85, 26, 30), (85, 26, 20)], 0.6, 'waxed_copper_block')

    def door(at, plane, way, ajar, colour):
        """A door twelve wide and twenty high in a wall. ajar is how far its free edge has gone back."""
        def to(u, y, d):
            return (at + u, y, plane - d) if way == 'south' else (plane - d, y, at + u) if way == 'east' else (plane + d, y, at + u)
        for u in range(-7, 8):
            for y in range(F + 1, F + 24):
                edge = abs(u) > 5 or y > F + 21
                for d in ((-1, 0, 1, 2) if edge else (0, 1, 2)):
                    k.set(*to(u, y, d), 'smooth_quartz' if edge else 'air')
        for u in range(-5, 6):
            if ajar and u > 2:
                continue
            for y in range(F + 1, F + 22):
                panel = abs(abs(u + (1.5 if ajar else 0)) - 2.5) < 1.6 and (F + 3 < y < F + 10 or F + 12 < y < F + 20)
                k.set(*to(u, y, 1 + (u + 5) // 3 if ajar else 1), colour[1] if panel else colour[0])
        if not ajar:
            for u in range(-5, 6):
                for y in range(F + 1, F + 22):
                    k.set(*to(u, y, 2), 'stripped_spruce_log[axis=y]' if abs(u) == 4 else 'spruce_planks')
        k.set(*to(1 if ajar else 4, F + 11, 2 if ajar else 0), 'gold_block')
        k.set(*to(1 if ajar else 4, F + 11, 1 if ajar else -1), 'gold_block')

    def closet(x0, z0, x1, z1, floor, wall):
        """A room behind a door, as a box on the back of the wall."""
        k.fill(x0, 0, z0, x1, F - 1, z1, 'bricks').fill(x0, F, z0, x1, H - 4, z1, 'spruce_planks').air(x0 + 1, F + 1, z0 + 1, x1 - 1, H - 5, z1 - 1).fill(x0 + 1, F, z0 + 1, x1 - 1, F, z1 - 1, floor)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for ox, oz, on in ((-1, 0, x == x0), (1, 0, x == x1), (0, -1, z == z0), (0, 1, z == z1)):
                    if on and not (12 < z + oz < 78 and 15 < x + ox < 85):
                        u = z if ox else x
                        for y in range(0, H - 3):
                            if u % 5 == 2 or y in (0, F, H - 4) or y in ((F + 7, F + 15) if (u // 5) % 2 else (F + 5, F + 12)):
                                k.set(x + ox, y, z + oz, 'stripped_spruce_log[axis=y]' if u % 5 == 2 else 'spruce_planks')
                k.set(x, H - 3, z, 'spruce_slab[type=bottom]' if x in (x0, x1) or z in (z0, z1) else 'dark_oak_planks')
    cream, blue = ('smooth_quartz', 'white_terracotta'), ('light_blue_concrete', 'light_blue_terracotta')
    # Left of the clock the airing cupboard, right of it a room with two cases packed.
    closet(20, 1, 38, 13, 'spruce_planks', None)
    closet(62, 1, 80, 13, 'white_wool', None)
    door(29, 15, 'south', True, cream)
    door(71, 15, 'south', True, cream)
    for i, y in enumerate((F + 6, F + 12, F + 18)):
        k.fill(21, y, 2, 37, y, 7, 'stripped_birch_log[axis=x]')
        for j, x in enumerate((22, 27, 32)):
            for q in range(3 - (i + j) % 2):
                k.fill(x, y + 1 + q, 3, x + 3, y + 1 + q, 6, ['white_wool', 'light_blue_wool', 'yellow_wool', 'red_wool', 'pink_wool'][(i * 2 + j + q) % 5])
    k.lump((21, F + 1, 2, 27, F + 6, 8), lambda x, y, z: math.hypot(x - 24, z - 5) - 2.6, 'waxed_copper_block').fill(23, F + 1, 7, 25, F + 4, 7, 'red_wool')
    k.fill(37, F + 1, 8, 37, F + 19, 8, 'stripped_birch_log[axis=y]').ladder(36, 8, F + 1, F + 19, 'west').fill(33, F + 1, 3, 33, F + 2, 4, 'barrel[facing=up]').air(36, F + 18, 7, 36, F + 21, 7)
    k.ladder(37, 9, F + 19, H - 4, 'south', None).fill(37, F + 19, 8, 37, H - 4, 8, 'stripped_birch_log[axis=y]').fill(36, F + 18, 8, 37, F + 18, 9, 'stripped_birch_log[axis=x]').set(36, F + 18, 8, 'ladder[facing=west]').set(37, H - 3, 9, 'ladder[facing=south]').set(37, H - 3, 8, 'dark_oak_planks')
    for x0, z0, y, w, col, lid in ((64, 3, F + 1, 8, ('brown_terracotta', 'stripped_dark_oak_wood[axis=x]'), True), (66, 3, F + 7, 9, ('red_terracotta', 'brown_terracotta'), False)):
        k.fill(x0, y, z0, x0 + w, y + 5, z0 + 5, col[0])
        for x in (x0, x0 + w):
            for yy in (y, y + 5):
                k.fill(x, yy, z0, x, yy, z0 + 5, 'gold_block')
        for x in (x0 + 2, x0 + w - 2):
            k.fill(x, y, z0 + 5, x, y + 5, z0 + 5, col[1]).set(x, y + 4, z0 + 5, 'gold_block')
        if lid:
            k.air(x0 + 1, y + 1, z0 + 1, x0 + w - 1, y + 4, z0 + 4).air(x0 + 3, y + 1, z0 + 5, x0 + 5, y + 3, z0 + 5).fill(x0 + 1, y, z0 + 1, x0 + w - 1, y, z0 + 4, 'yellow_wool').bed(x0 + 1, y + 1, z0 + 2, 'south', 'yellow').set(x0 + 7, y + 1, z0 + 1, LAMP)
    k.fill(75, F + 1, 9, 77, F + 1, 11, 'light_blue_wool').set(76, F + 2, 10, 'white_wool').lamps(26, (29, 9), (71, 9))
    # On the left the bathroom. The door on the right is shut, there is a light under it and from outside you can see that it goes nowhere.
    closet(3, 26, 16, 46, 'smooth_quartz', None)
    door(36, 18, 'east', True, blue)
    for z in range(27, 46):
        for y in range(F + 1, F + 12):
            k.set(4, y, z, 'white_concrete' if (y + z) % 2 else 'light_blue_concrete')
    k.solid((4, F + 1, 28, 12, F + 11, 40), lambda x, y, z: max(math.hypot((x - 4) / 7, (z - 34) / 5.4) - 1 + max(0, F + 8 - y) * 0.12, y - F - 9), ['smooth_quartz', 'smooth_quartz'], 'air')
    k.lump((3, F + 1, 31, 9, F + 6, 37), lambda x, y, z: math.hypot(x - 5, z - 34) - 2.2 - max(0, F + 3 - y), 'smooth_quartz')
    k.fill(5, F + 9, 30, 9, F + 9, 38, 'air').fill(5, F + 8, 31, 8, F + 8, 37, 'water').fill(4, F + 7, 30, 10, F + 7, 38, 'smooth_quartz')
    pipe(k, [(4, F + 10, 34), (4, F + 13, 34), (7, F + 13, 34), (7, F + 12, 34)], 0.6, 'iron_block')
    k.lump((4, F + 9, 40, 10, F + 16, 46), lambda x, y, z: math.hypot(x - 7, z - 43) - 2.3, 'light_blue_stained_glass').fill(6, F + 9, 43, 7, F + 9, 43, 'air').fill(4, F + 8, 41, 10, F + 8, 45, 'smooth_quartz')
    k.line((7, F + 9, 43), (6, F + 23, 41), 'red_concrete').fill(5, F + 20, 41, 5, F + 23, 42, 'white_wool').line((7, F + 9, 44), (8, F + 22, 44), 'lime_concrete').fill(8, F + 19, 45, 8, F + 22, 45, 'white_wool')
    k.fill(12, F + 1, 28, 14, F + 1, 31, 'yellow_wool').set(13, F + 2, 29, 'potted_oxeye_daisy').lamps(26, (11, 36))
    door(36, 82, 'west', False, ('spruce_planks', 'stripped_spruce_wood[axis=y]'))
    k.fill(81, F + 1, 31, 81, F + 1, 41, 'spruce_planks').fill(82, F + 1, 32, 82, F + 1, 40, 'shroomlight').set(81, F + 1, 36, 'air')
    # Pictures, hooks and two lamps on brackets.
    for x0, x1, y0, wall in ((22, 30, 50, 'w'), (44, 52, 50, 'w'), (20, 27, 50, 'e'), (45, 54, 50, 'e')):
        x = 19 if wall == 'w' else 81
        for u in range(x0, x1 + 1):
            for y in range(23, 31):
                rim = u in (x0, x1) or y in (23, 30)
                sea = y < 26 + math.sin(u * 0.9)
                k.set(x, y, u, 'gold_block' if rim else 'green_concrete' if sea else 'yellow_concrete' if math.hypot(u - x1 + 3, y - 28) < 1.2 else 'light_blue_concrete')
    for z in (50, 53, 56):
        k.set(19, 18, z, 'gold_block').set(20, 18, z, 'gold_block')
    k.fill(20, 10, 49, 20, 17, 51, 'red_wool').fill(20, 9, 50, 20, 9, 50, 'red_wool').fill(20, 13, 53, 20, 17, 54, 'light_gray_wool').fill(21, 12, 53, 21, 16, 53, 'light_gray_wool')
    for x, z in ((19, 21), (81, 21), (19, 47), (81, 47), (39, 16), (61, 16)):
        k.set(x, 24, z, 'gold_block').set(x, 25, z, 'ochre_froglight[axis=y]').set(x, 26, z, 'gold_block')

    # The clock. Somebody has left the door of its case open and there is a draught out of it.
    case, trim = ['stripped_dark_oak_wood[axis=y]', 'dark_oak_planks', 'stripped_dark_oak_wood[axis=y]'], 'dark_oak_planks'
    k.fill(40, 0, 2, 60, F, 17, 'dark_oak_planks').fill(41, F + 1, 3, 59, F + 5, 17, case).fill(40, F + 1, 2, 60, F + 2, 18, trim).fill(43, F + 6, 4, 57, 40, 16, case).fill(41, F + 6, 3, 59, F + 6, 17, trim)
    k.air(44, F + 1, 5, 56, 39, 15).fill(44, F, 5, 56, F, 18, 'smooth_quartz').air(46, F + 1, 15, 54, F + 9, 18)
    for y in (F + 1, F + 2):
        k.fill(44, y, 18, 45, y, 18, trim).fill(55, y, 18, 56, y, 18, trim)
    k.fill(45, F + 10, 16, 55, F + 11, 17, trim).fill(46, F + 12, 16, 54, 36, 16, 'glass').fill(46, 37, 16, 54, 37, 17, trim)
    for x in (43, 57):
        k.fill(x, F + 6, 17, x, 38, 17, 'stripped_oak_wood[axis=y]')
    k.fill(46, 24, 16, 54, 24, 16, trim).fill(50, 25, 16, 50, 36, 16, trim)
    for y in (F + 10, 22, 34):
        k.fill(43, y, 3, 57, y, 3, 'stripped_oak_wood[axis=x]')
    for x in (43, 47, 53, 57):
        k.fill(x, F + 6, 3, x, 39, 3, 'stripped_oak_wood[axis=y]')
    for x in range(44, 57):
        for y in range(45, 56):
            if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                k.set(x, y, 2, 'stripped_oak_wood[axis=y]')
    k.fill(48, 25, 3, 52, 29, 3, 'gold_block').fill(49, 26, 3, 51, 28, 3, 'black_concrete')
    # The pendulum has stopped a little left of the middle.
    k.line((50, 38, 11), (48, 25, 11), 'gold_block')
    for x in range(43, 54):
        for y in range(17, 28):
            if math.hypot(x - 48, y - 22) < 3.4:
                k.set(x, y, 11, 'gold_block' if math.hypot(x - 48, y - 22) > 1.5 else 'yellow_concrete')
    for x, y in ((45, 28), (55, 20)):
        k.fill(x, y, 9, x, y + 5, 9, 'gold_block').fill(x, y + 6, 9, x, 39, 9, CHAIN)
    # The hood, the face and the works behind it.
    k.fill(40, 40, 2, 60, 42, 18, trim).fill(41, 43, 3, 59, 57, 17, case).air(42, 43, 4, 58, 56, 16).fill(42, 42, 4, 58, 42, 16, 'dark_oak_planks').fill(40, 57, 2, 60, 58, 18, trim)
    for x in (40, 60):
        k.fill(x, 43, 18, x, 56, 18, 'gold_block').fill(x, 43, 18, x, 43, 18, trim).fill(x, 43, 2, x, 56, 2, 'stripped_oak_wood[axis=y]')
    for x in range(41, 60):
        for y in range(43, 58):
            d = math.hypot(x - 50, y - 50)
            if d <= 7.3:
                a = (math.atan2(x - 50, y - 50) / TAU * 12) % 1
                k.set(x, y, 17, 'white_concrete' if d < 6.4 else 'gold_block').set(x, y, 18, 'black_concrete' if 4.7 < d < 6.4 and min(a, 1 - a) < 0.13 else 'air')
            elif abs(x - 50) + abs(y - 50) > 13:
                k.set(x, y, 17, 'gold_block')
    for (a, b), (d, e) in ten_past(50, 50, 6.4):
        k.line((a, b, 18), (d, e, 18), 'black_concrete')
    k.set(50, 50, 18, 'gold_block').set(50, 50, 19, 'gold_block')
    for x in range(40, 61):
        t = abs(x - 50) / 10
        y = 59 + round(3.4 * math.sin(math.pi * min(1, t * 1.05)) ** 1.0) if t > 0.18 else 58
        k.fill(x, 59, 15, x, y, 17, trim) if y > 58 else None
    k.fill(49, 59, 15, 51, 60, 17, 'dark_oak_planks').ball(50, 62, 16, 1.6, 'gold_block')
    for x, y, z, r in ((46, 48, 8, 3), (51, 50, 10, 4), (55, 46, 7, 2)):
        k.wheel(x, y, z, r, 'z', 'waxed_copper_block', 'gold_block', 'gold_block', teeth=round(r * 5), tooth='waxed_cut_copper')
    k.fill(50, 50, 11, 50, 50, 16, 'iron_block').set(46, 56, 14, 'bell[attachment=ceiling,facing=north]').set(55, 43, 14, 'barrel[facing=up]').set(55, 44, 14, LAMP).set(44, 43, 13, 'spruce_stairs[facing=west]').set(43, 43, 15, 'white_wool').lamps(53, (54, 12), chain=CHAIN)
    for x in (39, 61):
        k.fill(x, 0, 2, x, H - 4, 12, 'spruce_planks')
    k.fill(81, F, 13, 81, H - 3, 13, 'spruce_planks')
    # A ladder behind the weights goes up to them.
    k.ladder(56, 6, F + 1, 42, 'west', None).air(56, 43, 6, 56, 45, 6).air(41, 43, 10, 41, 45, 11).air(59, 43, 10, 59, 45, 11)
    for x in (41, 59):
        k.fill(x + (1 if x > 50 else -1), 42, 9, x + (2 if x > 50 else -2), 42, 12, 'dark_oak_planks').set(x + (2 if x > 50 else -2), 43, 9, 'dark_oak_fence').set(x + (2 if x > 50 else -2), 43, 12, 'dark_oak_fence')
    # Under the stairs: coats, a carpet sweeper and a crawl between the joists to the bathroom.
    k.air(38, 1, 62, 62, 6, 76).fill(38, 0, 62, 62, 0, 76, 'spruce_planks').fill(38, 7, 62, 62, 7, 76, 'spruce_planks')
    for x in range(40, 63, 5):
        k.fill(x, 6, 62, x, 6, 76, 'stripped_spruce_log[axis=z]')
    k.air(33, 1, 72, 37, 4, 74).air(35, 1, 72, 38, 4, 74)
    k.air(17, 1, 72, 37, 3, 74).fill(18, 0, 72, 37, 0, 74, 'spruce_planks').air(14, 1, 72, 17, 3, 74)
    k.fill(16, 1, 71, 16, 5, 71, 'smooth_quartz').fill(16, 1, 75, 16, 5, 75, 'smooth_quartz').fill(16, 4, 72, 16, 5, 74, 'smooth_quartz').door(16, 1, 73, 'west', 'spruce_door', opened=True).set(16, 1, 72, 'spruce_planks').set(16, 2, 72, 'spruce_planks').set(16, 1, 74, 'spruce_planks').set(16, 2, 74, 'spruce_planks').set(16, 3, 72, 'spruce_planks').set(16, 3, 73, 'spruce_planks').set(16, 3, 74, 'spruce_planks')
    k.lump((52, 1, 64, 61, 5, 71), lambda x, y, z: brick((x - 57, y - 2, z - 67.5), 3.4, 1.4, 2.6, 1), 'red_concrete').line((55, 3, 68), (44, 6, 73), 'stripped_birch_log[axis=x]').set(53, 1, 65, 'black_concrete').set(61, 1, 65, 'black_concrete').set(53, 1, 70, 'black_concrete').set(61, 1, 70, 'black_concrete')
    for i, x in enumerate((40, 42, 44, 47, 49)):
        k.fill(x, 5, 63, x, 6, 63, 'iron_bars').fill(x, 2 + i % 2, 63, x, 4, 63, ['red_wool', 'light_blue_wool', 'brown_wool', 'yellow_wool', 'gray_wool'][i])
    k.set(39, 1, 70, 'barrel[facing=up]').set(39, 1, 69, 'barrel[facing=east]').set(39, 2, 70, LAMP).lamps(4, (46, 70), (54, 74), (58, 63)).set(52, 1, 75, 'white_wool').set(53, 1, 75, 'white_wool')
    for z in range(36, 63):
        k.air(39, 1, z, 40, 3, z).set(39, 0, z, 'dirt').set(40, 0, z, 'dirt')
    k.air(8, 1, 35, 40, 3, 36).fill(8, 0, 35, 40, 0, 36, 'dirt').ladder(14, 35, 1, F, 'east', 'bricks')
    k.set(30, 3, 35, HANG).set(39, 3, 50, HANG).set(20, 1, 36, 'white_wool').set(26, 1, 35, 'barrel[facing=up]').set(40, 1, 44, 'red_wool')
    k.air(14, F + 1, 35, 14, F + 4, 35)

    k.lawn(LAWN, lambda x, z: max(abs(x - 50) / 51, abs(z - 52) / 54), edge=6)
    k.path([(50, 104), (50, 105)], 12, FLAG)
    for x in (30, 70):
        k.lamp(x, 1, 96, 6, 'birch_fence', foot='smooth_quartz')
    k.path([(14, 73), (8, 80), (14, 96), (34, 102)], 3, FLAG)
    k.loot(68, F + 2, 4, 'south').loot(33, F + 1, 5, 'east', kind='barrel').loot(57, 43, 14, 'west').loot(58, 1, 74, 'north')
    k.stand(23, F + 1, 26, yaw=270, look='housecoat')
    k.note(50, F + 1, 72, 'Last Entry', 'It went off at ten past eight. Somebody came up and stood here a moment and went down again. The stairs are warm where they stood.',
           'It has been going ever since. You can talk over it. It does not stop.', facing='south')
    k.note(44, 43, 12, 'Wound', 'I came up to wind it. It does not want winding. The spring is full and nothing takes from it.\nThere is a way down in the case where the weights should land. I have not gone. I can hear it is ten past there as well.', facing='east')
    k.lair((50, F + 1, 45), (50, F + 1, 11))
    k.finish(ground=LAWN)


# the egg

def egg(c):
    k = Giant(c.build('morning_egg', (108, 82, 96), 'breakfast, laid out on the lawn on its cloth. The egg has had its top taken off and a soldier of toast leans against it with yolk on its end, so that is the stair. Under the yolk it is warm, on the end of the spoon one can sit, and there are rooms in the salt'))
    seed(k, 'egg')
    SHELL = {'white_terracotta': 22, 'granite': 1}
    CRUST, SOFT = {'brown_mushroom_block': 4, 'packed_mud': 1}, {'smooth_sandstone': 6, 'end_stone': 1}
    # the cloth, and the plate on it
    for x in range(108):
        for z in range(96):
            e = max(abs(x - 53.5) - 50.5, abs(z - 47.5) - 44.5)
            if e <= 0 or e < 2 and (x + z) % 4 < 2:
                a, b = (x // 4) % 2, (z // 4) % 2
                k.set(x, 0, z, 'light_blue_wool' if a and b else 'white_wool' if not a and not b else 'light_blue_concrete' if e > -1 else ('light_blue_wool' if (x + z) % 2 else 'white_wool'))
    PX, PZ = 47, 49
    for x in range(108):
        for z in range(96):
            d = math.hypot(x - PX, z - PZ)
            if d <= 38.4:
                y = 1 if d < 25 else 2 if d < 30 else 3 if d < 35 else 4
                k.fill(x, 1, z, x, y, z, 'smooth_quartz')
                if 35.2 < d < 37.2:
                    k.set(x, y, z, 'blue_concrete')
                elif 26.5 < d < 28.2 and math.sin(math.atan2(z - PZ, x - PX) * 24) > -0.2:
                    k.set(x, y, z, 'light_blue_concrete')
    # Ways up on to it for somebody without wings.
    for a in (90, 200, 320):
        q = math.radians(a)
        for r in range(29, 42):
            for w in range(-3, 4):
                x, z = round(PX + r * math.cos(q) - w * math.sin(q)), round(PZ + r * math.sin(q) + w * math.cos(q))
                if k.name(x, 1, z):
                    k.air(x, 2 if r < 38 else 1, z, x, 5, z)

    # the cup with its foot
    X, Z = 42, 44
    cup = [(2, 13), (3, 12.4), (4, 9), (6, 5.4), (9, 4.8), (11, 7), (13, 12), (16, 15.8), (20, 18), (24, 18.8), (25, 19)]
    k.solid((X - 20, 2, Z - 20, X + 20, 25, Z + 20), lambda x, y, z: spun((x - X, y, z - Z), cup), [lambda x, y, z: 'light_blue_concrete' if y in (14, 15, 20, 21) or y == 3 else 'white_concrete' if y != 25 else 'blue_concrete'], 'white_concrete')
    # the egg in it, with a jagged edge where the top came off, and the yolk that has run over
    A, B, H, CUT = 16.6, 21.5, 33, 47

    def oval(x, y, z, less=0.0):
        return (math.sqrt(((x - X) / (A - less)) ** 2 + ((y - H) / (B - less)) ** 2 + ((z - Z) / (A - less)) ** 2) - 1) * (A - less)

    def rim(x, z):
        a = math.atan2(z - Z, x - X)
        return CUT + 1.6 * math.sin(a * 5) * math.sin(a * 11 + 1) - (4.5 if abs((a - 0.18 + math.pi) % TAU - math.pi) < 0.42 else 0)
    for p in cells((X - 18, 11, Z - 18, X + 18, CUT + 3, Z + 18), lambda x, y, z: oval(x, y, z) <= 0 and y <= rim(x, z)):
        x, y, z = p
        deep = -oval(x, y, z)
        yolk = math.sqrt(((x - X) / 11.4) ** 2 + ((y - 34) / 11.6) ** 2 + ((z - Z) / 11.4) ** 2) < 1 or y >= 40 and deep > 3.4
        if deep < 1.1:
            k.set(*p, SHELL)
        elif y > 44:
            k.set(*p, 'air' if deep > 2.4 else 'snow_block')
        else:
            k.set(*p, ('orange_concrete' if grain(x, y, z, 3) > 0.6 else 'yellow_concrete') if yolk else 'snow_block')
    for q in smooth([(X + 10, 44, Z + 4), (X + 14, 43, Z + 6), (X + 16.6, 38, Z + 7.4), (X + 17.6, 30, Z + 8), (X + 19, 25, Z + 8.6), (X + 19.4, 18, Z + 8.4)], 16):
        r = 2.4 if q[1] > 24 else 1.9
        k.lump((round(q[0]) - 3, round(q[1]) - 3, round(q[2]) - 3, round(q[0]) + 3, round(q[1]) + 3, round(q[2]) + 3), lambda x, y, z: math.dist((x, y, z), q) - r, 'yellow_concrete', soft=True)
    # The room under the yolk.
    F = 27
    for p in cells((X - 11, F, Z - 11, X + 11, F + 10, Z + 11), lambda x, y, z: math.sqrt(((x - X) / 9.2) ** 2 + ((y - F) / 9.0) ** 2 + ((z - Z) / 9.2) ** 2) < 1):
        k.set(*p, 'air')
    k.disc(X, F - 1, Z, 9.6, 'orange_concrete').disc(X, F - 1, Z, 4, 'shroomlight')

    # the soldier: one stair at half a right angle from the cloth into the yolk
    x0, y0, z0 = 103, 0, Z + 6
    for x in range(X + 2, 108):
        for y in range(1, 62):
            along, up = ((x0 - x) + (y - y0)) / math.sqrt(2), ((y - y0) - (x0 - x)) / math.sqrt(2)
            if not (-3 <= along <= 75 and -7.5 <= up <= 0.6):
                continue
            wet = along > 66
            for z in range(z0 - 5, z0 + 6):
                side = abs(z - z0) > 4 or up < -6.3
                if not (k.empty(x, y, z) or k.name(x, y, z) in ('yellow_concrete', 'orange_concrete', 'snow_block', 'white_terracotta', 'granite', 'smooth_quartz', 'blue_concrete')):
                    continue
                k.set(x, y, z, 'orange_concrete' if wet and grain(x, y, z) > 0.4 else 'yellow_concrete' if wet else CRUST if side else 'air' if grain(x, y, z, 3) < 0.14 and up < -2 else SOFT)
    for i in range(0, 51):
        x, y = x0 - i, y0 + 1 + i
        for z in range(z0 - 3, z0 + 4):
            k.air(x, y, z, x, y + 4, z)
            if y > 1:
                k.set(x, y - 1, z, 'birch_stairs[facing=west]' if abs(z - z0) < 3 else 'smooth_sandstone')
    for i in range(6):
        for z in range(z0 - 2, z0 + 3):
            k.air(X + 10 - i, 50 - i, z, X + 10 - i, 55, z)
            k.set(X + 10 - i, 49 - i, z, 'birch_stairs[facing=east]').fill(X + 10 - i, 44, z, X + 10 - i, 48 - i, z, 'yellow_concrete')

    # the spoon stands in it. Down it goes to the warm, up it goes to a seat
    SX, SZ = X - 5, Z - 4
    k.solid((SX - 6, F, SZ - 7, SX + 3, F + 12, SZ + 7), lambda x, y, z: max(math.hypot((x - SX) / 1.6, (y - F - 5) / 6.4, (z - SZ) / 4.4) - 1, 0), ['iron_block'], 'iron_block')
    for y in range(F + 8, 76):
        half = 1 if y < 66 else 2
        k.fill(SX, y, SZ - half, SX, y, SZ + half, 'iron_block')
    k.fill(SX - 1, 76, SZ - 3, SX + 4, 76, SZ + 3, 'iron_block').fill(SX, 77, SZ - 3, SX, 77, SZ + 3, 'iron_block').set(SX, 78, SZ, 'gold_block').set(SX, 78, SZ - 1, 'iron_block').set(SX, 78, SZ + 1, 'iron_block')
    k.air(SX + 1, F, SZ, SX + 1, 80, SZ).air(SX + 1, 45, SZ - 1, SX + 2, 47, SZ + 1).fill(SX, F, SZ, SX, F + 8, SZ, 'iron_block').ladder(SX + 1, SZ, F, 76, 'east', 'iron_block')
    k.chair(SX + 3, 77, SZ - 2, 'east', 'birch_stairs').set(SX + 3, 77, SZ + 3, LAMP)
    k.loot(SX + 2, 77, SZ + 3, 'east', kind='barrel')
    k.loot(X + 7, F, Z, 'west').bed(X + 2, F, Z - 6, 'east', 'yellow').set(X + 1, F, Z - 6, 'barrel[facing=up]').set(X + 1, F + 1, Z - 6, LAMP).set(X + 5, F, Z + 5, 'white_wool').set(X + 4, F, Z + 6, 'white_wool').set(X - 1, F, Z + 7, 'crafting_table').set(X - 2, F, Z + 7, 'smoker[facing=north]')
    k.note(X + 6, F, Z - 3, 'Under the Yolk', 'It is the warmest room on the lawn. I came in for a minute and took my boots off.',
           'Somebody tapped on the shell. Twice, the way one does. I tapped back and it stopped.', facing='west')

    # its top, put down on the plate, and somebody has moved in
    TX, TZ = 57, 72
    for p in cells((TX - 14, 2, TZ - 14, TX + 14, 12, TZ + 14), lambda x, y, z: math.sqrt(((x - TX) / A) ** 2 + ((y + 12.6) / B) ** 2 + ((z - TZ) / A) ** 2) <= 1):
        deep = (1 - math.sqrt(((p[0] - TX) / A) ** 2 + ((p[1] + 12.6) / B) ** 2 + ((p[2] - TZ) / A) ** 2)) * A
        a = math.atan2(p[2] - TZ, p[0] - TX)
        gap = abs((a - 0.9 + math.pi) % TAU - math.pi) < 0.24 and p[1] < 6 or p[1] < 3 + 1.4 * math.sin(a * 7) and math.sin(a * 5 + 1) > 0.8
        k.set(*p, 'air' if gap else SHELL if deep < 1.0 else 'snow_block' if deep < 1.9 else 'air')
    k.bed(TX - 5, 2, TZ + 1, 'west', 'white').set(TX - 5, 2, TZ + 3, 'barrel[facing=up]').set(TX - 5, 3, TZ + 3, LAMP).set(TX, 2, TZ - 7, 'smoker[facing=south]').set(TX + 1, 2, TZ - 7, 'crafting_table').table(TX - 1, 2, TZ + 1, 2, 2, 'birch', ('cake', '')).lamps(6, (TX + 2, TZ - 3))

    # more soldiers, put down any old how. Two of them hold up a third
    def soldier(ox, oy, oz, yaw, long_):
        into = turned((ox, oy, oz), yaw)
        for p in cells((max(0, ox - 24), max(1, oy - 4), max(0, oz - 24), ox + 24, oy + 4, min(95, oz + 24)), lambda x, y, z: brick(into(x, y, z), long_ / 2, 3.4, 4.2, 0.8) <= 0):
            u, v, w = into(*p)
            k.set(*p, CRUST if abs(w) > 3.3 or v < -2.5 else 'orange_concrete' if u > long_ / 2 - 4 and grain(*p) > 0.3 else 'yellow_concrete' if u > long_ / 2 - 5 else SOFT)
    soldier(20, 4, 74, 8, 34)
    soldier(22, 4, 90, -4, 34)
    soldier(21, 11, 82, 80, 26)
    soldier(31, 11, 82, 97, 26)
    k.set(12, 1, 82, 'barrel[facing=east]').set(12, 1, 83, 'barrel[facing=up]').set(12, 2, 83, LAMP).set(12, 1, 81, 'composter').bed(16, 1, 80, 'west', 'brown').set(28, 1, 85, 'barrel[facing=up]').set(28, 2, 85, LAMP)

    # the salt. The way up is along the glass and the holes in the lid are its windows
    CX, CZ, R = 91, 15, 10.6

    def letter(u, v):
        """An S, three blocks to a dot."""
        i, j = math.floor((u + 4.5) / 3), 4 - math.floor(v / 3)
        return 0 <= i < 3 and 0 <= j < 5 and ('###', '#..', '###', '..#', '###')[j][i] == '#'

    def eight(x, z):
        a = math.atan2(z - CZ, x - CX) % (TAU / 8) - TAU / 16
        return math.hypot(x - CX, z - CZ) * math.cos(a) / math.cos(TAU / 16)
    for y in range(1, 54):
        for x in range(CX - 13, CX + 14):
            for z in range(max(0, CZ - 13), CZ + 14):
                e = eight(x, z)
                if y < 38:
                    if e <= R:
                        wall = e > R - 1
                        k.set(x, y, z, 'light_gray_concrete' if y in (1, 2, 37) and wall else ('gray_concrete' if letter(x - CX, y - 14) and z > CZ else 'glass') if wall else 'snow_block' if y < 2.6 + 0.42 * (x - CX) - 0.3 * (z - CZ) + 1.6 * grain(x, 0, z, 4) else 'air')
                else:
                    d = math.hypot(x - CX, z - CZ, max(0, y - 41) * 0.94)
                    if d <= 11.4:
                        k.set(x, y, z, 'iron_block' if d > 10.2 or y in (38, 39) else 'air')
    for r in range(6, 14):
        for w in (-1, 0, 1):
            x, z = round(CX - r * 0.72 - w * 0.7), round(CZ + r * 0.7 - w * 0.72)
            k.air(x, 1, z, x, 3, z)
    twine(k, lambda y: (CX, CZ), 5.0, 8.3, 1, 39.5, 9.5, 2.75, 'quartz_slab')
    for i in range(7):
        a = TAU * i / 6
        q = (CX + (7.4 * math.cos(a) if i < 6 else 0), 48.4 if i < 6 else 52, CZ + (7.4 * math.sin(a) if i < 6 else 0))
        k.hollow((round(q[0]) - 3, 44, max(0, round(q[2]) - 3), round(q[0]) + 3, 55, round(q[2]) + 3), lambda x, y, z: math.hypot(x - q[0], z - q[2]) - 1.6)
    k.bed(CX + 3, 40, CZ - 6, 'east', 'white').bed(CX + 3, 40, CZ - 4, 'east', 'light_gray').set(CX + 2, 40, CZ - 5, 'barrel[facing=up]').set(CX + 2, 41, CZ - 5, LAMP).set(CX - 2, 40, CZ + 1, 'snow_block').set(CX - 2, 40, CZ, 'snow_block').set(CX - 1, 40, CZ, 'snow_block').set(CX - 2, 41, CZ, 'snow_block')
    k.loot(CX, 40, CZ - 8, 'south', kind='barrel')
    k.note(CX + 2, 40, CZ + 2, 'Out of the Salt', 'It comes out of the holes if one turns the house over. We had to be told that. We had already moved in.',
           'It has not been picked up since ten past eight. We are not worried. We have tied down the beds.', facing='west')
    k.note(96, 1, z0 + 8, 'Four Minutes', 'Four minutes from the boil. It has been out of the water since ten past eight and it is still too hot to hold.',
           'The soldier was cut for somebody small. Go up on it. They will not mind.', facing='south')
    k.lawn(LAWN, lambda x, z: max(abs(x - 53.5) / 55, abs(z - 47.5) / 49), edge=5)
    k.finish(ground=LAWN)


# the front door

def front_door(c):
    k = Giant(c.build('morning_front_door', (92, 104, 104), 'the front door, standing on the lawn without the house. It is not quite shut, for whoever went out by it is too small for the knob. On the one side is the step with the milk and the paper. On the other are the coat, the hat, the mittens on their string and the boots that somebody small has gone without, and the way into the pockets is over the milk and in at the letter box'))
    seed(k, 'door')
    X0, X1, DZ, H = 24, 66, 44, 84
    LEAD, FRAME, BRASS = 'cyan_concrete', 'smooth_quartz', 'gold_block'
    BRICK = {'bricks': 6, 'granite': 1, 'brown_terracotta': 1}
    # what is left of the wall it was in, and the frame
    for x in range(92):
        for y in range(1, 104):
            out = max(X0 - 8 - x, x - X1 - 8)
            if out < 0:
                continue
            high = 66 - out * 3.4 + 6 * math.sin(x * 1.7) + 3 * math.sin(x * 0.6)
            if y <= high and out < 15:
                for z in range(DZ - 3, DZ + 4):
                    joint = y % 4 == 0 or (x + (y // 4 % 2) * 4) % 8 == 0
                    k.set(x, y, z, 'white_terracotta' if z < DZ - 1 else 'light_gray_terracotta' if joint and z == DZ + 3 else BRICK)
    for x in range(X0 - 8, X1 + 9):
        for y in range(1, 103):
            inside_ = X0 <= x <= X1 and y <= H
            u = (x - 45) / 29.5
            arch = H + 4 + 14.5 * math.sqrt(max(0, 1 - u * u))
            if inside_ or y > arch:
                continue
            fan = H + 3 < y < arch - 3 and abs(x - 45) < 25
            step = min(x - X0 + 8, X1 + 8 - x) if y <= H else 3
            deep = 5 if step in (0, 1, 5) and y <= H or not fan and y > H and (arch - y < 1.6 or y in (H + 1, H + 3)) else 3
            for z in range(DZ - deep, DZ + deep + 1):
                if fan:
                    if z == DZ:
                        a = math.atan2(y - H - 3, x - 45)
                        r = math.hypot(x - 45, y - H - 3)
                        bar_ = abs((a / math.pi * 7) % 1 - 0.5) > 0.5 - 0.7 / max(2, r) or abs(r - 7) < 0.7
                        k.set(x, y, z, FRAME if bar_ else 'yellow_stained_glass' if r < 7 else ('light_blue_stained_glass', 'orange_stained_glass')[int(a / math.pi * 7) % 2])
                    continue
                k.set(x, y, z, FRAME)

    # the leaf. It has four panels, a number, a knocker, a letter box and a key that has been left in it
    TILT = 0.25
    N = math.sqrt(1 + TILT * TILT)

    def leaf_(x, z):
        """Along the leaf from its hinges and out from the middle of it."""
        return ((x - X0) - (z - DZ) * TILT) / N, ((z - DZ) + (x - X0) * TILT) / N
    for x in range(X0, X1 + 2):
        for z in range(DZ - 16, DZ + 5):
            t, q = leaf_(x, z)
            if not (0 <= t <= 41.5 and abs(q) <= 2.3):
                continue
            for y in range(2, H):
                panel = min(abs(t - s_) for s_ in (11, 31)) < 7.4 and (6 < y < 32 or 48 < y < 78)
                rim = panel and (min(abs(t - s_) for s_ in (11, 31)) > 6 or y in (7, 31, 49, 77))
                slot = 13 < t < 29 and 38 <= y <= 42
                if slot:
                    k.set(x, y, z, 'air')
                    continue
                if abs(q) > 1.4 and (panel and not rim):
                    continue
                k.set(x, y, z, 'dark_prismarine' if rim else LEAD)

    def on_leaf(t, q):
        """The place in the world for one on the leaf."""
        return X0 + (t + q * TILT) / N, DZ + (q - t * TILT) / N
    for t2 in range(22, 63):
        for y in range(35, 46):
            t = t2 / 2
            if 11 < t < 31 and (y in (36, 37, 43, 44) or t < 13 or t > 29):
                for q in (2.6, -2.6):
                    x, z = on_leaf(t, q)
                    k.set(x, y, z, BRASS)
    for q in (2.6, -2.6):
        x, z = on_leaf(36.5, q * 1.9)
        k.ball(x, 42, z, 2.6, BRASS).line((round(x), 42, round(z)), tuple(round(v) for v in (on_leaf(36.5, q)[0], 42, on_leaf(36.5, q)[1])), BRASS)
    seven = {(u, v) for u in range(-3, 4) for v in range(10) if v > 7 or abs(u - (v - 8) * 0.55 - 2.6) < 1.1}
    for u, v in seven:
        for q in (2.0, 2.8):
            x, z = on_leaf(21 + u, q)
            k.set(x, 65 + v, z, BRASS)
    for i in range(48):
        a = TAU * i / 48
        x, z = on_leaf(21 + 4.6 * math.cos(a), 3.4)
        k.set(x, 54 + 4.6 * math.sin(a), z, BRASS)
    x, z = on_leaf(21, 2.8)
    k.ball(x, 59, z, 1.9, BRASS)
    # The key, on the side of those who were at home, with its tag.
    for i in range(3, 9):
        k.set(on_leaf(36.5, -i)[0], 34, on_leaf(36.5, -i)[1], 'iron_block').set(on_leaf(36.5, -i)[0], 35, on_leaf(36.5, -i)[1], 'iron_block')
    for i in range(24):
        a = TAU * i / 24
        k.set(on_leaf(36.5 + 2.6 * math.cos(a), -10)[0], 34.5 + 2.6 * math.sin(a), on_leaf(36.5 + 2.6 * math.cos(a), -10)[1], 'iron_block')
    k.fill(*[round(v) for v in (on_leaf(36.5, -10)[0] - 1, 20, on_leaf(36.5, -10)[1])], *[round(v) for v in (on_leaf(36.5, -10)[0] + 1, 31, on_leaf(36.5, -10)[1])], 'red_wool')

    # the step with its mat, two bottles that are full and one that has been washed and put out
    S = 2
    k.fill(12, 0, 48, 78, S, 74, {'smooth_stone': 5, 'light_gray_concrete': 1}).fill(X0, 0, DZ - 4, X1, S - 1, 47, {'smooth_stone': 5, 'light_gray_concrete': 1})
    lit, wide = pixels('WELCOME')
    for x in range(27, 64):
        for z in range(60, 72):
            edge = x in (27, 63) or z in (60, 71)
            k.set(x, S, z, 'black_wool' if (x - 45 + wide // 2, z - 63) in lit or edge else 'brown_wool')
    for x in range(12, 79):
        k.set(x, 1, 75, 'smooth_stone_slab')
    side = [(0, 6.6), (1, 7), (20, 7), (24, 6), (28, 4), (31, 3.4), (33, 3.4), (34, 4.2), (36, 4.2)]

    def bottle(bx, bz, milk, top=None):
        for y in range(0, 37):
            r = lerp(side, y)
            for x in range(bx - 8, bx + 9):
                for z in range(bz - 8, bz + 9):
                    d = math.hypot(x - bx, z - bz)
                    if d <= r + 0.2:
                        wall = d > r - 0.8 or y == 0 or d > lerp(side, min(36, y + 1)) + 0.2 and y < 36
                        k.set(x, S + 1 + y, z, 'white_stained_glass' if wall and (y in (34, 36) or y == 0) else 'white_concrete' if y <= milk else 'glass' if wall else 'air')
        if top:
            for y in range(33, 39):
                k.disc(bx, S + 1 + y, bz, 4.9 - (0.9 if y == 38 else 0), top)
    BX, BZ = [round(v) for v in on_leaf(21, 15.5)]
    bottle(BX, BZ, -1)
    bottle(66, 60, 26, 'gold_block')
    bottle(22, 63, 28, 'light_gray_concrete')
    # A straw in the empty one. It is the way up, and the post that does not go through the slot is the way in.
    k.fill(BX, S + 2, BZ, BX, 52, BZ, 'red_concrete')
    for y in range(S + 2, 53):
        if y // 2 % 2:
            k.set(BX, y, BZ, 'white_concrete')
    k.air(BX + 1, S + 2, BZ, BX + 1, 42, BZ).ladder(BX + 1, BZ, S + 2, S + 37, 'east', None)
    for z in range(BZ + 4, BZ + 9):
        k.air(BX - 1, S + 2, z, BX + 1, S + 4, z)
    if k.empty(BX, S + 1, BZ + 7):
        k.fill(BX - 1, S + 1, BZ + 6, BX + 1, S + 1, BZ + 8, 'smooth_stone')
    for q2 in range(-10, 28):
        for t2 in range(-9, 10):
            x, z = on_leaf(21 + t2 / 2, 2 + q2 / 2)
            x, z = round(x), round(z)
            if z == BZ and x in (BX, BX + 1):
                continue
            edge = abs(t2) > 8 or q2 > 26
            k.set(x, S + 37, z, 'light_blue_concrete' if edge and (q2 // 3) % 2 else 'red_concrete' if edge else 'smooth_quartz').air(x, S + 38, z, x, S + 40, z)
    for t2, q2 in ((-3, 5), (-3, 6), (-2, 5), (-2, 6)):
        k.set(on_leaf(21 + t2, 2 + q2)[0], S + 37, on_leaf(21 + t2, 2 + q2)[1], 'lime_concrete')
    # A blue tit has been at the cream.
    bx, bz, by = 66, 60, S + 41
    k.solid((bx - 7, by - 1, bz - 7, bx + 9, by + 12, bz + 7), lambda x, y, z: min(math.sqrt(((x - bx) / 5.0) ** 2 + ((y - by - 3.4) / 3.6) ** 2 + ((z - bz) / 3.4) ** 2) * 3.4 - 3.4, math.dist((x, y, z), (bx - 3.6, by + 7, bz)) - 2.9),
            [lambda x, y, z: 'light_blue_wool' if y > by + 8.4 or x > bx and y > by + 3 else 'black_wool' if x < bx - 1 and y == by + 7 else 'white_wool' if x < bx - 1 and y > by + 4.5 else 'yellow_wool'], 'yellow_wool')
    k.fill(bx - 8, by + 6, bz, bx - 6, by + 6, bz, 'black_concrete').line((bx + 4, by + 4, bz), (bx + 10, by + 6, bz), 'blue_wool').line((bx + 4, by + 4, bz + 1), (bx + 10, by + 6, bz + 1), 'blue_wool').fill(bx - 1, by - 2, bz - 1, bx - 1, by - 1, bz - 1, 'iron_bars').fill(bx - 1, by - 2, bz + 1, bx - 1, by - 1, bz + 1, 'iron_bars')

    # the paper, still rolled up. It is dry in there
    PX0, PX1, PY, PZ = 26, 66, 6, 83
    word, broad = pixels('MORNING')
    for x in range(PX0, PX1 + 1):
        for y in range(1, 13):
            for z in range(PZ - 7, PZ + 8):
                d, a = math.hypot(y - PY, z - PZ), math.atan2(y - PY, z - PZ)
                if d <= 6.1:
                    arc = a * 6
                    ink = (x - 46 + broad // 2, 4 - round(arc - 1)) in word
                    lines = abs(arc) > 7 and (x // 1) % 7 not in (0, 6) and round(arc) % 2 == 0
                    k.set(x, y, z, 'air' if d <= 4.2 else ('gray_concrete' if ink and d > 5 else 'light_gray_concrete' if lines and d > 5 else 'smooth_quartz'))
        k.set(x, 1, PZ, 'smooth_quartz').set(x, 1, PZ - 1, 'smooth_quartz').set(x, 1, PZ + 1, 'smooth_quartz')
        k.air(x, 2, PZ - 1, x, 4, PZ + 1)
    for x in (PX0 + 12, PX1 - 12):
        for i in range(40):
            a = TAU * i / 40
            k.set(x, PY + 6.4 * math.sin(a), PZ + 6.4 * math.cos(a), 'red_wool')
    k.shift(0, 12)
    DZ += 12

    # the other side: as much of the hall as came along with the door
    for x in range(3, 89):
        for z in range(2, DZ - 2):
            if max(abs(x - 46) / 41, abs(z - 28) / 29) + 0.16 * grain(x, 0, z, 2.6) < 1:
                k.set(x, 0, z, 'smooth_quartz' if (x // 5 + z // 5) % 2 else 'black_concrete')
    # The post has come through and one corner of it rests on the edge of a pocket.
    for q2 in range(-35, -5):
        for t2 in range(-9, 10):
            x, z = (round(v) for v in on_leaf(21 + t2 / 2, q2 / 2))
            y = S + 37 - (q2 < -20)
            edge = abs(t2) > 8 or q2 < -33
            k.set(x, y, z, 'light_blue_concrete' if edge and (q2 // 3) % 2 else 'red_concrete' if edge else 'gray_concrete' if q2 in (-12, -13, -18, -19) and abs(t2) < 6 else 'smooth_quartz').air(x, y + 1, z, x, y + 3, z)

    # the coat. It has toggles, a hood and moths
    CX, CZ, COAT, SEAM, DARK, WOOD = 38, 23, 'yellow_terracotta', 'orange_terracotta', 'brown_terracotta', 'stripped_dark_oak_wood'
    broad_ = [(8, 14.8), (20, 13.4), (34, 11.6), (44, 12.8), (50, 13.0), (54, 11.2), (57, 7.4), (59, 5.0)]
    thick = [(8, 9.0), (20, 8.0), (34, 6.8), (44, 7.2), (50, 6.8), (54, 6.0), (57, 5.2), (59, 5.0)]

    def fit(x, y, z, less=0.0):
        fold = max(0, 26 - y) / 18 * 0.9 * math.sin(math.atan2(z - CZ, x - CX) * 11)
        return (abs(x - CX) / (lerp(broad_, y) + fold - less)) ** 2.6 + (abs(z - CZ) / (lerp(thick, y) + fold - less)) ** 2.6 <= 1
    body = k.solid((CX - 17, 9, CZ - 11, CX + 17, 59, CZ + 11), lambda x, y, z: 0 if fit(x, y, z) else 1,
                   [lambda x, y, z: SEAM if y == 9 or x == CX and (z > CZ or y < 47) or y == 47 and z < CZ else COAT, lambda x, y, z: 'light_blue_wool' if x // 2 % 2 else 'white_wool'])
    for x, y, z in body:
        if y < 13 and fit(x, y, z, 2.2):
            k.set(x, y, z, 'air')

    def arm(p, s):
        return min(rod(p, (CX + s * 9, 51, CZ), (CX + s * 16, 43, CZ), 5.2, 4.7), rod(p, (CX + s * 16, 43, CZ), (CX + s * 17, 27, CZ), 4.7, 4.5))
    for s_ in (1, -1):
        for x, y, z in cells((CX - 23, 25, CZ - 7, CX + 23, 58, CZ + 7), lambda x, y, z: arm((x, y, z), s_) <= 0):
            if not fit(x, y, z):
                core = arm((x, y, z), s_) <= -1
                sewn = any(fit(x + i, y + j, z) for i in (-1, 0, 1) for j in (0, -1)) and y > 40
                k.set(x, y, z, ('air' if s_ > 0 else 'light_blue_wool') if core else DARK if y in (28, 29) else SEAM if sewn or y == 25 else COAT)
    # Toggles, with their loops and the patches the loops are sewn on.
    for y in (50, 42, 31, 22):
        front = max(z for z in range(CZ, CZ + 12) if fit(CX, y, z))
        for x in range(CX - 7, CX + 8):
            f = max(z for z in range(CZ, CZ + 12) if fit(x, y, z))
            if abs(x - CX) > 5:
                for v in (-1, 0, 1):
                    k.set(x, y + v, max(z for z in range(CZ, CZ + 12) if fit(x, y + v, z)), DARK)
            elif abs(x - CX) > 2:
                k.set(x, y, f + 1, 'brown_wool')
        k.fill(CX - 3, y, front + 1, CX + 3, y, front + 2, 'bone_block[axis=x]').fill(CX - 2, y - 1, front + 1, CX + 2, y - 1, front + 2, 'bone_block[axis=x]')
    # The hood hangs open down the back.
    HZ = CZ - 9
    for x, y, z in cells((CX - 9, 50, HZ - 7, CX + 9, 62, CZ - 3), lambda x, y, z: math.sqrt(((x - CX) / 8.2) ** 2 + ((y - 59.5) / 7.6) ** 2 + ((z - HZ) / 6.2) ** 2) <= 1 and y < 61 + abs(x - CX) * 0.2):
        d = math.sqrt(((x - CX) / 7.2) ** 2 + ((y - 59.5) / 6.6) ** 2 + ((z - HZ) / 5.2) ** 2)
        if not fit(x, y, z):
            k.set(x, y, z, COAT if d > 1 else 'light_blue_wool' if y < 57 else 'air')
    # The pocket on its breast with a clean handkerchief in it.
    for x in range(CX + 3, CX + 12):
        back = max(z for z in range(CZ, CZ + 12) if fit(x, 36, z))
        for z in range(back + 1, CZ + 11):
            for y in range(33, 38):
                k.set(x, y, z, DARK if y == 37 and (z == CZ + 10 or x in (CX + 3, CX + 11)) else COAT if z == CZ + 10 or x in (CX + 3, CX + 11) or y == 33 else 'white_wool' if y < 36 else 'air')
        if x > CX + 7:
            k.fill(x, 36, back + 1, x, 38 + (5, 3, 4, 1)[x - CX - 8], CZ + 8 - (x % 2), {'white_wool': 5, 'red_wool': 1})
    # The pocket on its hip, and what somebody small keeps in there. The other one has a hole in it and is empty.
    for x0, room in ((CX - 12, True), (CX + 3, False)):
        for x in range(x0, x0 + 10):
            for y in range(16, 29):
                back = max(z for z in range(CZ, CZ + 12) if fit(x, y, z))
                face = CZ + (14 if room else 11) - (1 if x in (x0, x0 + 9) or y == 16 else 0)
                for z in range(back + 1, face + 1):
                    wall = z == face or x in (x0, x0 + 9) or y < 18 or y == 28
                    k.set(x, y, z, COAT if wall or not room else 'air')
            k.fill(x, 25, CZ + (15 if room else 12), x, 28, CZ + (15 if room else 12), DARK)

    # the stand it all hangs on
    for i in range(3):
        a = TAU / 4 + TAU * i / 3
        k.lump((CX - 16, 1, CZ - 16, CX + 16, 13, CZ + 16), lambda x, y, z: rod((x, y, z), (CX, 11, CZ), (CX + 13 * math.cos(a), 2, CZ + 13 * math.sin(a)), 1.7, 1.5), WOOD)
    for y in range(1, 68):
        k.disc(CX, y, CZ, 1.6, WOOD)
    for s_ in (1, -1):
        k.lump((CX - 16, 55, CZ - 2, CX + 16, 66, CZ + 2), lambda x, y, z: min(rod((x, y, z), (CX, 59, CZ), (CX + s_ * 13, 61, CZ), 1.1), math.dist((x, y, z), (CX + s_ * 14, 62, CZ)) - 1.8), WOOD)

    # two floors in it, put in by somebody who does not mind moths
    for y, block in ((17, 'spruce_planks'), (35, 'birch_planks')):
        for x in range(CX - 15, CX + 16):
            for z in range(CZ - 9, CZ + 10):
                if fit(x, y, z, 2) and math.hypot(x - CX, z - CZ) > 1.6:
                    k.set(x, y, z, block)
    holes = [((CX - 6, 45, CZ + 9), 1.7, 'z'), ((CX + 7, 27, CZ - 9), 2.2, 'z'), ((CX - 8, 40, CZ - 9), 1.6, 'z'), ((CX - 3, 25, CZ - 9), 1.3, 'z'), ((CX + 5, 46, CZ - 9), 1.8, 'z'), ((CX - 8, 32, CZ + 9), 1.4, 'z'), ((CX + 6, 29.5, CZ + 9), 1.2, 'z')]
    for (hx, hy, hz), r, _ in holes:
        for x, y, z in cells((hx - 3, math.floor(hy) - 3, min(hz, CZ) if hz < CZ else CZ + 3, hx + 3, math.floor(hy) + 3, max(hz, CZ + 1) if hz > CZ else CZ - 3), lambda x, y, z: math.hypot(x - hx, y - hy) <= r):
            if k.name(x, y, z) in (COAT, SEAM, 'light_blue_wool', 'white_wool'):
                k.set(x, y, z, 'air')

    # ways through it: up the pole to the hood and the hat, down it to the hall floor, and out through a sleeve
    k.air(CX, 36, CZ - 3, CX, 68, CZ - 2).air(CX - 1, 57, CZ - 8, CX + 1, 59, CZ - 3).fill(CX - 1, 56, CZ - 6, CX + 1, 56, CZ - 3, 'light_blue_wool').air(CX, 56, CZ - 3, CX, 56, CZ - 2)
    k.ladder(CX, CZ - 2, 36, 68, 'north', WOOD).air(CX, 17, CZ + 2, CX, 35, CZ + 2).set(CX, 17, CZ + 2, 'spruce_planks').ladder(CX, CZ + 2, 18, 35, 'south', WOOD)
    k.air(CX, 4, CZ - 2, CX, 17, CZ - 2).ladder(CX, CZ - 2, 4, 17, 'north', WOOD)
    k.hollow((CX + 8, 36, CZ - 2, CX + 14, 39, CZ + 2), lambda x, y, z: math.hypot(y - 37.2, z - CZ) - 1.8)
    MX, MZ = CX + 17, CZ - 1
    for x in range(MX - 5, MX + 6):
        for z in range(CZ - 4, CZ + 5):
            if arm((x, 35, z), 1) <= -1 and (x, z) != (MX, CZ - 3):
                k.set(x, 35, z, 'birch_planks')

    # mittens on a string, so that they are not lost. Whoever they are for did not get as far as the coat
    KNIT = ('..#.#..', '#..#..#', '.#.#.#.', '..###..', '#######', '..###..', '.#.#.#.', '#..#..#', '..#.#..')
    for mx in (MX, 2 * CX - MX):
        s_ = 1 if mx > CX else -1

        def hand(x, y, z):
            palm = (math.sqrt(((x - mx) / 5.8) ** 2 + ((y - 10) / 7.4) ** 2 + ((z - MZ) / 4.6) ** 2) - 1) * 4.6
            return min(palm if y < 17 else 9, math.hypot(x - mx, z - MZ) - 3.9 if 15 <= y <= 20 else 9, rod((x, y, z), (mx + s_ * 4, 8, MZ), (mx + s_ * 8, 13, MZ), 2.4, 2.1))
        body = k.solid((mx - 11, 3, MZ - 6, mx + 11, 20, MZ + 6), hand, [lambda x, y, z: ('white_wool' if (x + z) % 2 else 'light_gray_wool') if y > 15 else 'white_wool' if 0 <= x - mx + 3 < 7 and 0 <= y - 6 < 9 and KNIT[y - 6][x - mx + 3] == '#' else 'red_wool'], 'air' if s_ > 0 else 'red_wool')
        if s_ > 0:
            for x, y, z in body:
                if y > 15 and math.hypot(x - mx, z - MZ) < 2.9 or y == 5:
                    k.set(x, y, z, 'air' if y > 15 else 'white_wool')
        k.fill(mx, 17 if s_ < 0 else 6, CZ - 4, mx, 26, CZ - 4, 'red_wool')
    k.air(MX, 6, CZ - 3, MX, 36, CZ - 3).ladder(MX, CZ - 3, 6, 35, 'south', 'red_wool')
    k.air(MX + 3, 3, MZ, MX + 3, 5, MZ).ladder(MX + 3, MZ, 3, 5, 'west', 'red_wool')

    # the hat. She has dropped a stitch, and that makes a ladder
    dome = [(62, 9.6), (69, 9.6), (72, 9.1), (75, 7.6), (77, 5.8), (79, 3.6), (80, 2.4)]
    for y in range(62, 81):
        r = lerp(dome, y)
        for x in range(CX - 12, CX + 13):
            for z in range(CZ - 12, CZ + 13):
                d, a = math.hypot(x - CX, z - CZ), math.atan2(z - CZ, x - CX)
                if d > r + (1.3 if y < 69 else 0.2):
                    continue
                if y < 69 and d > 8.4:
                    k.set(x, y, z, 'white_wool' if math.floor(a * 12) % 2 else 'light_gray_wool')
                elif y == 68:
                    if k.name(x, y, z) != 'ladder':
                        k.set(x, y, z, 'birch_planks')
                elif y > 68:
                    zig = abs(math.floor(a * 9.6 + 0.5) % 8 - 4)
                    k.set(x, y, z, 'air' if d < lerp(dome, y + 1) - 0.9 and d < r - 1.1 and y < 78 else 'white_wool' if (y + zig) % 6 < 2 else 'red_wool')
    k.ball(CX, 83, CZ, 3.9, {'white_wool': 5, 'light_gray_wool': 1}, rough=0.35)
    k.air(CX + 7, 69, CZ, CX + 12, 70, CZ)
    for y in range(69, 81):
        west = min(x for x in range(CX - 12, CX) if k.name(x, y, CZ) in ('white_wool', 'red_wool') and math.hypot(x - CX, 0) <= lerp(dome, y) + 0.3)
        k.set(west - 1, y, CZ, 'ladder[facing=west]')

    # a pair of boots. One has fallen over
    def boot(p, less=0.0):
        u, v, w = p
        if v < 0 or v > 21.4:
            return 9
        return min(math.hypot(u, w) - lerp([(0, 5.0), (7, 4.8), (21, 5.8)], v), brick((u, v - 4.2, w - 6), 4.9, 4.2, 10.5, 4)) + less
    for o, yaw, roll, box in (((82, 1, 12), 90, 0, (62, 1, 4, 90, 23, 20)), ((67, 6, 37), 180, 90, (66, 1, 16, 90, 12, 45))):
        into = turned(o, yaw, 0, roll)
        for x, y, z in cells(box, lambda x, y, z: boot(into(x, y, z)) <= 0):
            u, v, w = into(x, y, z)
            core = boot((u, v, w), 1.0) <= 0 and v > 1.4
            k.set(x, y, z, 'air' if core else 'black_concrete' if v < 1.5 else 'white_concrete' if v > 19 else 'red_concrete')
    k.hollow((60, 2, 9, 70, 6, 15), lambda x, y, z: math.dist((x, y, z), (65, 3.4, 12)) - 2.1)
    k.fill(66, 1, 11, 70, 1, 13, 'black_concrete')
    k.air(85, 2, 12, 85, 22, 12).ladder(85, 12, 2, 20, 'west', 'red_concrete')

    # who has moved in
    k.loot(MX - 2, 6, MZ, 'east').set(MX - 2, 6, MZ + 1, 'barrel[facing=up]').set(MX - 2, 7, MZ + 1, LAMP)
    k.set(CX + 4, 79, CZ, 'red_wool').loot(CX + 4, 79, CZ, 'east', kind='barrel').set(CX + 3, 80, CZ, LAMP)
    k.set(CX - 5, 69, CZ + 3, 'crafting_table').set(CX - 5, 69, CZ + 4, 'barrel[facing=up]').set(CX - 5, 70, CZ + 4, LAMP).bed(CX + 1, 69, CZ + 5, 'east', 'red').set(CX + 5, 69, CZ - 3, 'white_wool').set(CX + 4, 69, CZ - 4, 'red_wool')
    k.note(CX - 2, 69, CZ + 6, 'Dropped Stitch', 'She dropped a stitch at ten past eight and it has run all the way up to the bobble. It makes a good ladder.\nIt is on the outside. Go out where the wool is thin and round to the other side. Do not look at the floor.', facing='north')
    k.hollow((CX + 3, 36, CZ + 3, CX + 8, 39, CZ + 6), lambda x, y, z: math.hypot(x - CX - 5.5, y - 37.2) - 1.7)
    k.bed(CX - 8, 36, CZ - 2, 'north', 'light_blue').set(CX - 9, 36, CZ - 1, 'barrel[facing=up]').set(CX - 9, 37, CZ - 1, LAMP).set(CX - 9, 36, CZ + 1, 'crafting_table').table(CX - 6, 36, CZ + 3, 2, 1, 'birch', ('potted_poppy', ''))
    k.note(CX + 5, 36, CZ - 4, 'From the Lining', 'We eat the lining and nothing else. The pockets are not ours. There are things in them.\nIt is cold out. The small one went at ten past eight with no coat and no hat and one hand held.',
           'The mittens are on a string so that they are not lost. Down the sleeve is how one gets to them. We have not told anybody.', facing='south')
    k.bed(CX + 1, 57, HZ - 3, 'east', 'white').set(CX - 2, 57, HZ - 3, 'barrel[facing=up]').set(CX - 2, 58, HZ - 3, LAMP)
    # The hall under it, and the pocket.
    k.hollow((CX - 11, 18, CZ + 3, CX - 5, 21, CZ + 11), lambda x, y, z: math.hypot(x - CX + 7.5, y - 19) - 1.8)
    k.bed(CX - 10, 18, CZ - 3, 'west', 'yellow').bed(CX + 9, 18, CZ - 3, 'east', 'light_blue').set(CX + 10, 18, CZ - 1, 'barrel[facing=up]').set(CX + 10, 19, CZ - 1, LAMP).set(CX - 10, 18, CZ - 1, 'barrel[facing=up]').set(CX - 10, 19, CZ - 1, LAMP)
    k.set(CX + 8, 18, CZ + 4, 'loom[facing=west]').table(CX + 4, 18, CZ + 3, 2, 2, 'spruce', ('cake', ''))
    k.ball(CX - 5, 19, CZ + 11, 1.6, 'dark_oak_planks').set(CX - 5, 20, CZ + 12, 'white_terracotta').ball(CX - 10, 19, CZ + 12, 1.4, 'dark_oak_planks')
    k.ball(CX - 10, 22, CZ + 10, 1.3, 'light_blue_stained_glass').set(CX - 10, 22, CZ + 10, 'sea_lantern').set(CX - 7, 18, CZ + 12, 'orange_concrete').set(CX - 6, 18, CZ + 12, 'white_wool').set(CX - 8, 18, CZ + 12, 'white_wool')
    k.loot(CX - 7, 19, CZ + 12, 'north', kind='barrel')

    # The boot that lies down has somebody in it who sent for the paper.
    k.bed(72, 3, 37, 'west', 'green').set(74, 3, 35, 'barrel[facing=up]').set(74, 4, 35, LAMP).set(78, 3, 35, 'smoker[facing=south]').set(80, 3, 39, 'crafting_table').set(77, 3, 39, 'composter')
    k.fill(89, 1, 36, 90, 1, 38, 'smooth_quartz')
    # The paper, and who has not got any further than that.
    k.loot(PX0 + 2, 2, PZ + 12, 'east', kind='barrel').bed(PX0 + 6, 2, PZ + 13, 'west', 'light_gray').set(PX0 + 3, 2, PZ + 11, 'barrel[facing=up]').set(PX0 + 3, 3, PZ + 11, LAMP)
    k.note(PX1 - 3, 2, PZ + 11, 'Paper Round', 'Seven. Nine. Eleven. Nothing for number eight until it is back.',
           'I put the paper down to knock. The door moved. I did not go in. I went round to the back and there is no back.\nThere is a hat in there with a light in it.', facing='south')
    k.lawn(LAWN, lambda x, z: max(abs(x - 45.5) / 47, abs(z - 51.5) / 53), edge=5)
    k.finish(ground=LAWN)
