"""Four houses round a court with a well, no two of a kind: a tall one with a stepped gable and a hoist, a round one under a cone, a low one under thatch and one with a roof of
glass where somebody paints. A plank goes from the tall one to the round one, high over the way in."""

import math
import sys

from capitol_south import BASE, CU, GOLD, LAMP, STAND, TRIM, Quarter, around, cover, lamp, off, plate, seat
from joinery import recess
from places_local import helix

BRICK, SLATE = 'bricks', 'deepslate_tile'
PALE, SUN = {'polished_calcite': 4, 'calcite': 1}, 'yellow_terracotta'
STRAW = ('hay_block[axis=y]', 'bamboo_mosaic_stairs', 'bamboo_mosaic_slab')
WX, WZ = 95, 81                                         # the well


def storeys(k, x0, z0, x1, z1, floors, top, wall, boards):
    """A square house from the ground to top with a floor of boards at each height in floors."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(0, top + 1):
                k.set(x, y, z, (BASE if y < 2 else wall) if edge else boards[(x + z) % len(boards)] if y in floors else 'air')
    return k


def tall(k):
    """Number one. Brick with white corners, shutters of the store in the middle of every floor and a beam with a barrel on it at the very top."""
    x0, z0, x1, z1 = 89, 68, 96, 76
    storeys(k, x0, z0, x1, z1, (0, 5, 10, 15), 16, BRICK, ('spruce_planks', 'spruce_planks', 'dark_oak_planks'))
    cover(k, lambda x, z: 17.3 + 2 * min(x - x0, x1 - x) if x0 <= x <= x1 and z0 < z < z1 else None, x0, z0, x1, z1, lambda x, z: (SLATE + 's', SLATE + '_stairs', SLATE + '_slab'))
    for z in range(z0 + 1, z1):
        k.set(x0 - 1, 16, z, SLATE + '_stairs[facing=east]').set(x1 + 1, 16, z, SLATE + '_stairs[facing=west]').set(92, 23, z, SLATE + '_slab').set(93, 23, z, SLATE + '_slab')
    for z, s in ((z0, -1), (z1, 1)):
        for i in range(4):
            for x in (x0 + i, x1 - i):
                k.fill(x, 15, z, x, 18 + 2 * i, z, BRICK).set(x, 19 + 2 * i, z, TRIM).set(x, 20 + 2 * i, z, 'smooth_quartz_slab')
        k.fill(92, 26, z, 93, 26, z, TRIM).set(92, 27, z, 'smooth_quartz_stairs[facing=east]').set(93, 27, z, 'smooth_quartz_stairs[facing=west]')
        for y in (5, 10, 15):
            k.fill(x0, y, z, x1, y, z, TRIM)
            for x in range(x0, x1 + 1):
                k.set(x, y, z + s, 'smooth_quartz_stairs[facing=%s,half=top]' % ('south' if s < 0 else 'north'))
        for y in range(2, 16):
            if y % 3:
                k.set(x0, y, z, TRIM).set(x1, y, z, TRIM)
        k.fill(92, 17, z, 93, 19, z, 'glass_pane')
        # Doors to the street and to the court.
        k.fill(92, 1, z, 93, 3, z, 'air').fill(92, 0, z, 93, 0, z, 'polished_tuff').fill(92, 4, z, 93, 4, z, 'yellow_stained_glass').set(91, 4, z + s, LAMP).set(94, 4, z + s, LAMP)
    for y in (2, 7, 12):
        for left, z, out in ((90, z0, 'north'), (91, z1, 'south')):
            if y == 2:
                recess(k, 90, y, z, out, 1, 2, 'glass_pane', 0, 'smooth_quartz_stairs')
                recess(k, 95, y, z, out, 1, 2, 'glass_pane', 0, 'smooth_quartz_stairs')
                continue
            for x in (left, left + 4):
                recess(k, x, y, z, out, 2, 3, 'glass_pane', 0, 'smooth_quartz_stairs', shutters='dark_oak_trapdoor')
        for z in (71, 75) if y > 2 else (72,):
            recess(k, x0, y, z, 'west', 2, 2, 'glass_pane', 0, 'smooth_quartz_stairs')
        if y > 2:
            k.fill(92, y - 1, z0, 93, y + 1, z0, 'dark_oak_planks').fill(92, y + 2, z0, 93, y + 2, z0, 'dark_oak_stairs[facing=south,half=top]')      # the doors of the store
    k.fill(92, 23, z0 - 1, 92, 23, z0, 'dark_oak_log[axis=z]').fill(92, 20, z0 - 1, 92, 22, z0 - 1, 'iron_chain[axis=y]').set(92, 19, z0 - 1, 'barrel[facing=up]')
    for x, y in ((95, 1), (95, 6), (94, 11)):
        k.flight(x, y, 74, 'north', 5, 1, 'spruce_stairs', head=3 if y > 9 else 4)
    k.fill(94, 6, 71, 94, 6, 74, 'dark_oak_fence').fill(93, 16, 71, 93, 16, 74, 'dark_oak_fence').fill(90, 16, 73, 90, 25, 73, 'bricks').set(90, 26, 73, 'terracotta')
    # The office of a trader, a sitting room, a bedroom and the store under the roof.
    k.fill(90, 1, 72, 91, 1, 72, 'dark_oak_slab[type=top]').set(90, 2, 72, 'candle[candles=2,lit=true]').set(91, 2, 72, 'decorated_pot').chair(90, 1, 73, 'north').set(90, 1, 69, 'barrel[facing=south]').set(90, 1, 70, 'barrel[facing=up]').set(90, 2, 70, 'potted_fern').set(95, 1, 69, 'lectern[facing=south,has_book=true]')
    k.set(90, 1, 75, 'barrel[facing=up]').set(91, 1, 75, 'barrel[facing=north]').set(90, 2, 75, 'barrel[facing=east]').set(94, 1, 69, 'cartography_table').rug(92, 71, 93, 74, 1, 'red', 'brown')
    k.stove(90, 6, 73, 'east', 8).shelves(90, 6, 75, 'north', 1, 3).set(91, 6, 69, 'dark_oak_stairs[facing=west]').set(91, 6, 70, 'dark_oak_stairs[facing=west]').set(92, 6, 70, 'dark_oak_slab[type=top]').set(92, 7, 70, 'cake').set(93, 6, 70, 'dark_oak_stairs[facing=east]').rug(91, 72, 93, 74, 6, 'green', 'lime').set(90, 6, 70, 'potted_azalea_bush').set(93, 6, 75, 'jukebox')
    k.set(90, 10, 73, 'polished_blackstone').bed(91, 11, 74, 'south', 'red').bed(92, 11, 74, 'south', 'red').set(90, 11, 75, 'dark_oak_slab[type=top]').set(90, 12, 75, 'lantern').rug(91, 70, 93, 72, 11, 'red', 'orange').set(90, 11, 69, 'barrel[facing=south]').set(91, 11, 69, 'barrel[facing=south]').set(90, 12, 69, 'potted_red_tulip').set(90, 11, 71, 'chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]')
    for x, y, z in ((91, 16, 69), (91, 16, 70), (91, 17, 69), (91, 16, 75), (92, 16, 75), (91, 17, 75), (94, 16, 75)):
        k.set(x, y, z, {'barrel[facing=up]': 2, 'barrel[facing=east]': 1, 'hay_block[axis=y]': 1})
    for y, x, z in ((4, 92, 70), (4, 92, 74), (9, 92, 72), (14, 92, 71)):
        k.set(x, y, z, LAMP)
    lamp(k, 92, next(y for y in range(17, 24) if not k.empty(92, y, 72)) - 1, 72, 0)


def round_house(k):
    """Number two. Every wall is bent, the stair runs along the inside of it and the cone at the top opens to the stars."""
    cx, cz = 105, 73
    for x, z, r, a in around(cx, cz, 6.4):
        if r <= 4.7:
            k.set(x, 0, z, BASE if r > 3.6 else 'polished_calcite' if int(r + 0.5) % 2 else 'polished_andesite')
            for y in range(1, 16):
                stripe = y in (5, 10, 15)
                k.set(x, y, z, ('birch_planks' if (x + y) % 3 else 'pale_oak_planks') if stripe and r <= 3.7 else 'air' if r <= 3.7 else BASE if y == 1 else TRIM if stripe or off(a, 45 * round(a / 45)) * r < 36 else PALE)
        if 4.7 < r <= 5.7:
            if off(a, 45 * round(a / 45)) * r < 36:
                k.fill(x, 1, z, x, 1, z, BASE).set(x, 2, z, 'polished_tuff_slab')
            k.set(x, 10, z, 'smooth_quartz_slab[type=top]').set(x, 9, z, CU + '_slab[type=top]' if off(a, 45 * round(a / 45)) * r < 36 else 'air').set(x, 15, z, CU)
            if r > 4.95:
                k.set(x, 11, z, 'waxed_oxidized_copper_bars')
        if r <= 5.9:
            for y in range(16, 29):
                reach = 5.7 * (1 - (y - 16) / 12.5) ** 1.12 + 0.2
                if reach - 1.7 < r <= reach:
                    k.set(x, y, z, 'light_blue_stained_glass' if 18 <= y <= 21 and off(a, 225) < 32 else CU if (y + x + z) % 11 else 'waxed_weathered_cut_copper')
    k.set(cx, 28, cz, CU).set(cx, 29, cz, GOLD).set(cx, 30, cz, 'waxed_oxidized_lightning_rod[facing=up]')
    # Windows between the pilasters.
    for y in (2, 7, 12):
        for a in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
            for x, z, r, b in around(cx, cz, 4.7):
                if 3.7 < r <= 4.7 and off(a, b) * r < 40:
                    k.fill(x, y + 0, z, x, y + 1, z, 'light_blue_stained_glass_pane' if y != 7 else 'glass_pane')
    # The stair along the wall, half a turn for a floor.
    for y0, turn in ((1, 0.0), (6, 0.5), (11, 0.0)):
        for x, z, r, a in around(cx, cz, 4):
            if 2.6 < r <= 3.7 and 0.16 < ((a / 360 + turn) % 1) < 0.495:
                k.set(x, y0 + 4, z, 'air')
        helix(k, cx, cz, 2.95, 3.35, y0, y0 + 5, 'birch_slab', turn=turn, per=10)
    # The way in from the court, and the door to the balcony.
    k.fill(cx - 5, 1, 75, cx - 2, 3, 76, 'air').fill(cx - 5, 0, 75, cx - 3, 0, 76, 'polished_tuff').fill(cx - 5, 11, cz, cx - 4, 13, cz + 1, 'air').fill(cx - 4, 10, cz, cx - 4, 10, cz + 1, 'birch_planks')
    k.fill(cx - 4, 1, 74, cx - 4, 4, 74, TRIM).fill(cx - 4, 1, 77, cx - 4, 4, 77, TRIM)
    k.set(cx - 5, 4, 75, LAMP).set(cx - 5, 5, 75, CU).set(cx - 5, 5, 76, CU + '_slab').set(cx - 5, 5, 74, CU + '_slab')
    # A kitchen with a round table, a library, a bed in the middle of its room and a telescope.
    k.set(cx, 1, cz, 'birch_fence').set(cx, 2, cz, 'white_carpet').set(cx - 1, 1, cz, 'birch_stairs[facing=west]').set(cx + 1, 1, cz, 'birch_stairs[facing=east]').set(cx, 1, cz - 1, 'birch_stairs[facing=north]')
    k.stove(cx + 1, 1, cz - 3, 'south', 3).set(cx, 1, cz - 3, 'birch_slab[type=top]').set(cx - 1, 1, cz - 3, 'water_cauldron[level=3]').set(cx, 2, cz - 3, 'cake').set(cx - 2, 1, cz - 2, 'barrel[facing=up]').set(cx - 2, 2, cz - 2, 'potted_oxeye_daisy')
    k.rug(cx - 2, cz - 1, cx + 2, cz + 1, 6, 'light_blue').rug(cx - 1, cz - 2, cx + 1, cz + 2, 6, 'light_blue').fill(cx, 6, cz, cx, 9, cz, 'stripped_birch_log[axis=y]').set(cx + 3, 6, cz + 1, 'birch_stairs[facing=east]').set(cx + 2, 6, cz + 2, 'birch_slab[type=top]').set(cx + 2, 7, cz + 2, 'candle[candles=3,lit=true]')
    for x, z, way in ((cx - 1, cz, 'west'), (cx + 1, cz, 'east'), (cx, cz - 1, 'north'), (cx, cz + 1, 'south')):
        for y in (6, 7, 8):
            k.set(x, y, z, 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_1_occupied=%s,slot_3_occupied=true,slot_5_occupied=%s]' % (way, 'true' if (x + y) % 2 else 'false', 'false' if (z + y) % 2 else 'true'))
    k.bed(cx, 11, cz, 'east', 'light_blue').set(cx + 1, 11, cz - 1, 'birch_slab[type=top]').set(cx + 1, 12, cz - 1, 'lantern').set(cx, 11, cz + 1, 'white_carpet').set(cx - 1, 11, cz + 1, 'white_carpet').set(cx - 1, 11, cz, 'white_carpet').set(cx + 1, 11, cz + 1, 'barrel[facing=up]').set(cx + 1, 12, cz + 1, 'potted_blue_orchid')
    k.set(cx - 1, 16, cz - 1, 'polished_tuff_wall').set(cx - 1, 17, cz - 1, 'waxed_copper_block').set(cx - 2, 18, cz - 2, 'waxed_copper_grate').set(cx, 16, cz, 'birch_stairs[facing=east]').set(cx + 1, 16, cz - 2, 'lectern[facing=south,has_book=true]').set(cx + 2, 16, cz - 1, 'cartography_table')
    for y in (4, 9, 14):
        k.set(cx - (y > 4), y, cz - (y > 4), LAMP)
    y = next(j for j in range(20, 29) if not k.empty(cx, j, cz))
    lamp(k, cx, y - 1, cz, y - 21)


def low(k):
    """Number three. A loaf of straw on thick walls with everything of one life in a single room, and a bed under the roof."""
    x0, z0, x1, z1 = 89, 87, 97, 93
    wall = {'white_terracotta': 5, 'packed_mud': 1}
    storeys(k, x0, z0, x1, z1, (0,), 4, wall, ('spruce_planks', 'packed_mud', 'spruce_planks'))

    def loaf(x, z):
        u, v = abs(x - 93) / 5.6, abs(z - 90) / 4.7
        d = (u ** 2.6 + v ** 2.2) ** (1 / 2.3)
        eye = 1.8 * max(0, 1 - abs(x - 93) / 2.6) if z < 88 else 0    # it lifts over the door
        return None if d > 1.06 else 3.6 + 7.4 * max(0, 1 - d ** 1.9) ** 0.8 + eye
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x in (x0, x1) or z in (z0, z1)) and loaf(x, z):
                k.fill(x, 5, z, x, max(4, math.floor(loaf(x, z)) - 1), z, wall)
    cover(k, loaf, 88, 85, 98, 95, lambda x, z: STRAW)
    for x in range(90, 97):
        if k.empty(x, 11, 90) and not k.empty(x, 10, 90):
            k.set(x, 11, 90, 'hay_block[axis=x]')
    # Door, windows with tubs, a chimney as wide as a bed.
    k.fill(92, 1, z0, 93, 3, z0, 'air').set(92, 0, z0, 'polished_tuff').set(93, 0, z0, 'polished_tuff').fill(91, 1, z0, 91, 4, z0, 'spruce_log[axis=y]').fill(94, 1, z0, 94, 4, z0, 'spruce_log[axis=y]').fill(91, 4, z0, 94, 4, z0, 'spruce_log[axis=x]')
    for x, z, out in ((90, z0, 'north'), (96, z0, 'north'), (91, z1, 'south'), (95, z1, 'south'), (x1, 91, 'east')):
        recess(k, x, 2, z, out, 1 if z == z0 else 2, 2, 'glass_pane', 0, 'spruce_stairs')
    k.fill(88, 0, 89, 89, 3, 91, {'cobblestone': 3, 'mossy_cobblestone': 2, 'tuff': 1}).fill(88, 4, 89, 89, 12, 90, {'cobblestone': 3, 'mossy_cobblestone': 2, 'tuff': 1}).fill(88, 13, 89, 89, 13, 90, 'cobblestone_slab').set(88, 13, 89, 'campfire[lit=true]').set(89, 13, 90, 'terracotta')
    k.fill(90, 1, 89, 90, 1, 91, 'air').set(89, 1, 90, 'campfire[lit=true]').set(89, 2, 90, 'air').set(90, 3, 90, 'spruce_slab[type=top]').set(90, 3, 89, 'spruce_slab[type=top]').set(90, 3, 91, 'spruce_slab[type=top]').set(90, 4, 90, 'potted_fern').set(90, 0, 90, 'polished_tuff')
    # One room.
    k.set(90, 1, 88, 'barrel[facing=up]').set(90, 1, 92, 'spruce_log[axis=z]').set(91, 1, 92, 'smoker[facing=north,lit=true]').set(92, 1, 92, 'spruce_slab[type=top]').set(93, 1, 92, 'water_cauldron[level=3]').set(92, 2, 92, 'cake')
    k.set(91, 1, 90, 'spruce_stairs[facing=east]').rug(92, 89, 93, 90, 1, 'orange', 'brown').table(94, 1, 90, 2, 1, 'spruce').set(94, 2, 90, 'candle[candles=2,lit=true]').set(95, 2, 90, 'flower_pot').chair(94, 1, 89, 'south').chair(95, 1, 91, 'north')
    k.set(96, 1, 88, 'composter[level=6]').set(95, 1, 88, 'barrel[facing=up]').set(95, 2, 88, 'potted_red_tulip')
    k.fill(93, 5, 88, 96, 5, 92, 'spruce_planks').fill(91, 5, 92, 92, 5, 92, 'spruce_log[axis=x]').fill(96, 1, 92, 96, 5, 92, 'ladder[facing=west]').bed(95, 6, 90, 'north', 'orange').set(94, 6, 89, 'barrel[facing=up]').set(94, 7, 89, 'lantern').set(93, 6, 91, 'spruce_fence').set(93, 6, 90, 'spruce_fence').set(93, 6, 89, 'spruce_fence').set(93, 4, 89, LAMP).set(95, 4, 91, LAMP)
    for x, plant in ((91, 'pale_hanging_moss[tip=true]'), (92, 'spore_blossom')):
        k.set(x, 4, 92, plant)
    # Its garden.
    k.fill(94, 0, 85, 98, 0, 86, 'farmland[moisture=7]').fill(94, 1, 85, 98, 1, 85, 'carrots[age=7]').fill(95, 1, 86, 98, 1, 86, 'wheat[age=7]').set(94, 0, 86, 'grass_block').fill(88, 0, 85, 91, 0, 86, 'grass_block').set(88, 1, 85, 'bee_nest[facing=north,honey_level=5]').set(90, 1, 85, 'poppy').set(91, 1, 86, 'cornflower').set(90, 1, 86, 'short_grass')
    for x, z in ((94, 86), (91, 85)):
        k.set(x, 1, z, 'pumpkin' if x > 92 else 'dandelion')


def bright(k):
    """Number four. The upper floors stand out over the lower one, and the roof is one slope of glass to the north, for the light."""
    x0, z0, x1, z1 = 101, 81, 106, 87
    storeys(k, x0, z0, x1, z1, (0,), 5, SUN, ('pale_oak_planks',))
    k.fill(100, 5, 80, 107, 5, 88, 'pale_oak_planks')
    for x in range(100, 108):
        for z in range(80, 89):
            edge = x in (100, 107) or z in (80, 88)
            for y in range(6, 22):
                slope = 12 + (z - 80) * 1.1
                if y > 10 and y > slope + 0.5:
                    continue
                roof = y > 10 and y > slope - 0.6
                if roof:
                    k.set(x, y, z, 'waxed_exposed_cut_copper' if x in (100, 102, 105, 107) else 'light_blue_stained_glass')
                elif edge:
                    k.set(x, y, z, 'waxed_exposed_cut_copper' if y == 10 or x in (100, 107) and z in (80, 88) else SUN)
                else:
                    k.set(x, y, z, 'pale_oak_planks' if y == 10 else 'air')
    top = max(y for y in range(12, 24) if not k.empty(103, y, 88))
    k.fill(100, top + 1, 88, 107, top + 1, 88, 'waxed_exposed_cut_copper_slab')
    for x in range(100, 108):
        k.set(x, 4, 80, 'pale_oak_stairs[facing=south,half=top]').set(x, 4, 88, 'pale_oak_stairs[facing=north,half=top]')
    for z in range(81, 88):
        k.set(100, 4, z, 'pale_oak_stairs[facing=east,half=top]').set(107, 4, z, 'pale_oak_stairs[facing=west,half=top]')
    for x, y, z, out, w in ((103, 7, 80, 'north', 2), (100, 7, 85, 'west', 2), (107, 7, 83, 'east', 2), (103, 7, 88, 'south', 2), (103, 13, 88, 'south', 2), (107, 13, 85, 'east', 2), (103, 2, 87, 'south', 2), (106, 2, 84, 'east', 2), (103, 2, 81, 'north', 2)):
        recess(k, x, y, z, out, w, 2, 'glass_pane', 0, 'pale_oak_stairs', shutters='pale_oak_trapdoor' if y == 7 else None)
    for j, row in enumerate(('oooyyooo', 'ooyyyyoo', 'pyyyyyyp', 'pbbyybbp', 'bbwbbbwb', 'wwbwwwbw')):    # the painter could not leave the back wall alone
        for i, c in enumerate(row):
            k.set(107 - i, 20 - j, 88, {'o': 'orange', 'y': 'yellow', 'p': 'pink', 'b': 'light_blue', 'w': 'blue'}[c] + '_concrete')
    # The palette over the door.
    for (y, z), colour in {(12, 82): 'pale', (12, 83): 'red', (12, 84): 'pale', (13, 82): 'yellow', (13, 83): 'pale', (13, 84): 'blue', (14, 83): 'pale', (14, 84): 'lime', (11, 83): 'pale', (11, 84): 'orange', (13, 85): 'pale', (12, 85): 'magenta', (14, 85): 'pale', (15, 84): 'pale'}.items():
        k.set(99, y, z, 'pale_oak_planks' if colour == 'pale' else colour + '_concrete')
    k.fill(x0, 1, 83, x0, 3, 84, 'air').fill(x0, 0, 83, x0, 0, 84, 'polished_tuff').set(100, 3, 82, LAMP).set(100, 3, 85, LAMP)
    for y in (1, 6):
        k.flight(105, y, 86, 'north', 5, 1, 'pale_oak_stairs', head=4)
    k.fill(104, 6, 83, 104, 6, 86, 'pale_oak_fence').fill(104, 11, 83, 104, 11, 86, 'pale_oak_fence')
    # Below a kitchen, then a room to live in, and the studio under the glass.
    k.stove(102, 1, 86, 'north', 3).set(103, 1, 86, 'pale_oak_slab[type=top]').set(103, 2, 86, 'potted_dandelion').set(102, 1, 82, 'barrel[facing=up]').set(102, 2, 82, 'potted_pink_tulip').set(104, 1, 82, 'pale_oak_slab[type=top]').set(104, 2, 82, 'candle[candles=2,lit=true]').set(103, 1, 82, 'pale_oak_stairs[facing=west]')
    k.bed(101, 6, 86, 'south', 'magenta').set(102, 6, 87, 'pale_oak_slab[type=top]').set(102, 7, 87, 'lantern').rug(102, 82, 103, 84, 6, 'yellow', 'orange').set(101, 6, 81, 'dark_oak_stairs[facing=west]').set(101, 6, 82, 'dark_oak_stairs[facing=west]').set(106, 6, 81, 'loom[facing=west]').set(101, 6, 83, 'chiseled_bookshelf[facing=east,slot_2_occupied=true,slot_3_occupied=true]').set(101, 7, 83, 'decorated_pot')
    for j, row in enumerate(('byy', 'bby', 'gbb', 'ggw')):    # a picture of the lake on the back wall
        for i, c in enumerate(row):
            k.set(101 + i, 15 - j, 87, {'b': 'light_blue_concrete', 'y': 'yellow_concrete', 'g': 'lime_concrete', 'w': 'white_concrete'}[c])
    k.set(102, 11, 84, 'dark_oak_fence').set(102, 12, 84, 'white_wool').set(101, 11, 84, 'dark_oak_fence').set(101, 12, 84, 'light_blue_wool').set(101, 13, 84, 'white_wool').set(102, 13, 84, 'orange_wool').set(102, 11, 83, 'air')
    k.set(103, 11, 82, 'pale_oak_stairs[facing=north]').set(101, 11, 82, 'pale_oak_slab[type=top]').set(101, 12, 82, 'red_candle[candles=4,lit=false]').set(101, 11, 81, 'barrel[facing=up]').set(106, 11, 87, 'barrel[facing=up]').set(106, 12, 87, 'flower_pot').set(106, 11, 86, 'lime_wool').set(104, 11, 87, 'magenta_wool').set(106, 12, 86, 'yellow_wool')
    for x, y, z in ((103, 4, 84), (103, 9, 83)):
        k.set(x, y, z, LAMP)
    y = next(j for j in range(13, 22) if not k.empty(103, j, 85))
    lamp(k, 103, y - 1, 85, 1)


def court(k):
    """The well with its roof, stones laid in rings round it, a lime tree with a bench and washing on two lines."""
    ring = ('stone_bricks', 'andesite', 'polished_andesite', 'stone_bricks', 'tuff_bricks')
    for x in range(88, 111):
        for z in range(67, 96):
            r = math.hypot(x - WX, z - WZ)
            if k.empty(x, 0, z) and math.hypot(x, z - 12) < 131:
                lane = 97 <= x <= 99 and z < WZ or abs(z - WZ) < 2 and x < WX or abs(x - 97.5 - (z - WZ) * 0.35) < 1.8 and z > WZ
                k.set(x, 0, z, ring[int(r + 0.5) % 5] if r < 6.5 else {'polished_andesite': 3, 'stone_bricks': 2, 'andesite': 1} if lane or z < 69 else 'grass_block')
    for x, z, r, a in around(WX, WZ, 2.3):
        if r <= 2.3:
            k.fill(x, -3, z, x, 0, z, 'stone_bricks').set(x, -4, z, 'stone')
            if r < 1.2:
                k.fill(x, -3, z, x, 0, z, 'water')
            elif r > 1.2:
                k.set(x, 1, z, {'stone_bricks': 3, 'mossy_stone_bricks': 1} if r < 2.1 else 'stone_brick_slab')
    for s in (-1, 1):
        k.fill(WX + 2 * s, 2, WZ, WX + 2 * s, 4, WZ, 'dark_oak_log[axis=y]')
    k.fill(WX - 2, 4, WZ, WX + 2, 4, WZ, 'dark_oak_log[axis=x]').set(WX, 3, WZ, 'iron_chain[axis=y]').set(WX, 2, WZ, 'iron_chain[axis=y]').set(WX, 1, WZ, 'cauldron')
    for x in range(WX - 3, WX + 4):
        k.set(x, 5, WZ - 1, CU + '_stairs[facing=south]').set(x, 5, WZ + 1, CU + '_stairs[facing=north]').set(x, 6, WZ, CU + '_slab').set(x, 5, WZ, CU)
    k.set(WX - 1, 3, WZ, LAMP).set(WX + 1, 3, WZ, LAMP).set(WX, 7, WZ, GOLD)
    # The arch over the way in and the plank above it.
    for z in (69, 70):
        k.fill(97, 5, z, 100, 6, z, BRICK).set(97, 4, z, 'brick_stairs[facing=west,half=top]').set(99, 4, z, 'brick_stairs[facing=east,half=top]').set(100, 4, z, BRICK).fill(100, 1, z, 100, 4, z, BRICK).fill(97, 7, z, 100, 7, z, 'smooth_quartz_slab[type=bottom]').fill(100, 1, z, 100, 1, z, BASE)
    k.set(98, 4, 70, LAMP)
    k.fill(96, 11, 69, 96, 13, 70, 'air').fill(97, 10, 68, 99, 10, 75, 'spruce_planks').fill(100, 10, 73, 100, 10, 74, 'spruce_planks').fill(100, 11, 73, 100, 11, 74, 'air')
    k.fill(97, 11, 68, 99, 11, 68, 'dark_oak_fence').fill(97, 11, 75, 99, 11, 75, 'dark_oak_fence').fill(99, 11, 69, 99, 11, 71, 'dark_oak_fence').fill(97, 11, 71, 97, 11, 74, 'dark_oak_fence').set(97, 12, 71, STAND)
    # Washing between the tall house and the low one, and the tree.
    for z in range(77, 85):
        k.set(89, 8, z, 'iron_chain[axis=z]')
    for z, c in ((78, 'white'), (80, 'light_blue'), (81, 'red'), (83, 'white')):
        k.set(89, 7, z, c + '_wool_slab[type=top]')
    k.fill(89, 1, 85, 89, 8, 85, 'spruce_fence')
    k.tree(101, 1, 92, 6, 'oak_log', 'flowering_azalea_leaves', 2.6, 'round')
    seat(k, 101, 1, 78, 'west', 2, 'spruce_stairs')
    for x, z, plant in ((96, 77, 'azalea'), (100, 80, 'flowering_azalea'), (88, 77, 'flowering_azalea'), (104, 90, 'azalea')):
        k.set(x, 1, z, 'polished_tuff').set(x, 2, z, plant)
    for x, z in ((97, 67), (101, 67), (88, 79), (99, 91), (110, 79)):
        k.set(x, 1, z, 'polished_tuff_wall').set(x, 2, z, 'polished_tuff_wall').set(x, 3, z, STAND)


def signs(k):
    plate(k, 91, 2, 67, 'north', 'NUMBER ONE', 'The tall one', 'Come on in')
    plate(k, 91, 2, 77, 'south', 'NUMBER ONE', 'The tall one', 'A plank up top')
    plate(k, 100, 2, 74, 'west', 'NUMBER TWO', 'The round one', 'No corners')
    plate(k, 94, 2, 86, 'north', 'NUMBER THREE', 'The low one', 'Mind your head')
    plate(k, 100, 2, 82, 'west', 'NUMBER FOUR', 'The bright one', 'Wet paint')
    plate(k, 100, 2, 68, 'north', 'WELL COURT', 'Four houses,', 'all open')
    plate(k, WX + 3, 1, WZ, 'east', 'THE WELL', 'Four blocks', 'deep, we asked')


def main():
    k = Quarter('capitol_town_houses')
    k.sink = 4
    tall(k)
    round_house(k)
    low(k)
    bright(k)
    court(k)
    signs(k)
    k.marker('town_houses.door_1', 93, 1, 77, 'south').marker('town_houses.door_2', 99, 1, 75, 'west').marker('town_houses.door_3', 92, 1, 86, 'north').marker('town_houses.door_4', 100, 1, 84, 'west')
    k.mark('well', WX + 4, 1, WZ).mark('studio', 103, 11, 84).mark('plank', 98, 11, 73)
    k.entrance(98, 1, 67).entrance(88, 1, 82).entrance(92, 1, 67)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
