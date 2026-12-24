"""The inn between the fish hall and the lake: mud brick below, timber and plaster above, nothing quite straight. A roof that sags like an old horse, a chimney that changed its mind
three times and a stair tower with a bent hat. A terrace looks at the lake, and one of the wardrobes upstairs is not for coats."""

import math
import sys

from capitol_south import BASE, CU, GOLD, LAMP, STAND, Quarter, cover, lamp, plate, seat
from joinery import corbel, laid, recess, umbrella
from places_local import helix

LOW, UP = (-30, 94, -13, 107), (-31, 93, -12, 108)      # the walls of the ground floor and of the floor over it, which stands out by one
TX, TZ = -15, 95                                        # the middle of the stair tower
MUD = {'mud_bricks': 6, 'packed_mud': 3}
PLASTER = 'white_terracotta'
OAK, BARE = 'dark_oak_log', 'stripped_dark_oak_log'
OLD, GREEN = [('waxed_%s_cut_copper' % a, 'waxed_%s_cut_copper_stairs' % a, 'waxed_%s_cut_copper_slab' % a) for a in ('exposed', 'weathered')]


def roof(x, z):
    """The height of the roof: a ridge along the house that sags in the middle, and a gable to the street that leans."""
    if not (-33 <= x <= -11 and 91 <= z <= 110):
        return None
    t = (x + 33) / 22
    ridge, line = 22.6 - 2.8 * math.sin(math.pi * t) - 0.8 * t, 101 + 0.9 * math.sin(math.tau * t)
    d = (line - z) / (line - 90.5) if z < line else (z - line) / (110.5 - line)
    h = 10.4 + (ridge - 10.4) * max(0, 1 - d) ** 1.12
    if z < 102:
        middle = -25.8 + (z - 91) * 0.14
        side = abs(x - middle) / (6.6 if x < middle else 5.6)
        if side < 1:
            h = max(h, 10.4 + 9.2 * (1 - side) ** 1.08)
    return h


def skin(x, z):
    return GREEN if math.sin(x * 0.9 + z * 0.35) + math.sin(z * 1.1 - x * 0.4) > 1.15 else OLD


def frame(k, box, y0, y1, fill, every, top=None):
    """Four walls in timber: posts, a rail at the foot and the head, and something between them. top lets them grow up into the roof."""
    x0, z0, x1, z1 = box
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            along = x - x0 if z in (z0, z1) else z - z0
            corner = x in (x0, x1) and z in (z0, z1)
            axis = 'x' if z in (z0, z1) else 'z'
            high = y1 if top is None else max(y1, math.floor(top(x, z)) - 2)
            for y in range(y0, high + 1):
                if y > y1 and not k.empty(x, y, z):
                    continue
                k.set(x, y, z, OAK + '[axis=y]' if corner or along % every == 0 else '%s[axis=%s]' % (OAK, axis) if y in (y0, y1) or y > y1 and (y - y1) % 4 == 0 else fill)


def shell(k):
    for x in range(LOW[0] - 1, LOW[2] + 2):
        for z in range(LOW[1] - 1, LOW[3] + 2):
            inner = LOW[0] < x < LOW[2] and LOW[1] < z < LOW[3]
            k.set(x, 0, z, ('spruce_planks' if (x + z // 5) % 3 else 'dark_oak_planks') if inner else BASE)
    frame(k, LOW, 1, 5, MUD, 4)
    x0, z0, x1, z1 = LOW
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            k.set(x, 1, z, BASE)
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            k.set(x, 1, z, BASE)
    corbel(k, *LOW, 5, 'dark_oak_stairs')
    for x in range(UP[0], UP[2] + 1):
        for z in range(UP[1], UP[3] + 1):
            k.set(x, 6, z, 'spruce_planks' if (z + x // 6) % 3 else 'dark_oak_planks').set(x, 11, z, 'spruce_planks' if z % 4 else 'stripped_spruce_log[axis=x]')
    cover(k, roof, -33, 91, -11, 110, skin, 'spruce_planks', lambda x, z: UP[0] < x < UP[2] and UP[1] < z < UP[3])
    frame(k, UP, 6, 11, PLASTER, 4, roof)
    # The ridge, a beam that sticks out of each gable.
    for x in range(-33, -10):
        z = max(range(98, 105), key=lambda j: roof(x, j))
        k.set(x, math.floor(roof(x, z)) + (roof(x, z) % 1 > 0.5), z, OLD[2] if 0 < (x + 33) % 5 else OLD[0])


def tower(k):
    """A round stair to every floor with a small room on top, all under a hat."""
    for x in range(TX - 6, TX + 6):
        for z in range(TZ - 5, TZ + 6):
            r, a = math.hypot(x - TX, z - TZ), math.degrees(math.atan2(z - TZ, x - TX)) % 360
            if r <= 3.7:
                k.set(x, 0, z, BASE if r > 2.6 else 'spruce_planks')
                for y in range(1, 18):
                    k.set(x, y, z, 'air' if r <= 2.6 else BASE if y == 1 else OAK + '[axis=y]' if a % 60 * r < 55 and y > 6 else (MUD if y < 7 else PLASTER))
            r = math.hypot(x - TX + 1, z - TZ)
            if r <= 4.7 and x > TX - 7:
                for y in range(16, 22):
                    post = abs((a + 22.5) % 45 - 22.5) * r < 32
                    if y == 16:
                        if r > 3.4:
                            k.set(x, y, z, 'dark_oak_planks')
                    elif y == 17:
                        if r > 2.4 or k.empty(x, y, z):
                            k.set(x, y, z, 'dark_oak_planks' if r > 3.8 else 'spruce_planks')
                    elif r > 3.8:
                        k.set(x, y, z, OAK + '[axis=y]' if post else PLASTER if y in (18, 21) else 'glass_pane')
                    else:
                        k.set(x, y, z, 'air')
    helix(k, TX, TZ, 0.9, 2.5, 1, 7, 'spruce_slab', turn=0.5, per=8)
    helix(k, TX, TZ, 0.9, 2.5, 7, 12, 'spruce_slab', turn=0.75, per=5)
    helix(k, TX, TZ, 0.9, 2.5, 12, 18, 'spruce_slab', turn=0.75, per=6)
    k.fill(TX, 1, TZ, TX, 18, TZ, BARE + '[axis=y]').set(TX, 19, TZ, STAND)
    for y in (4, 9, 14):
        k.set(TX, y, TZ, 'ochre_froglight[axis=y]')
    # The hat: a brim, a band with a buckle and a point that hangs over.
    for y in range(22, 33):
        t = (y - 22) / 11
        k.disc(TX - 1 - 2.6 * t ** 2, y, TZ + 0.8 * t, 5.2 if y == 22 else 4.6 * (1 - t) ** 1.25 + 0.9, CU if y != 23 else OLD[0], inner=2 if y < 26 else 0)
    k.fill(TX - 5, 33, TZ + 1, TX - 4, 33, TZ + 1, CU).fill(TX - 7, 34, TZ + 1, TX - 4, 34, TZ + 1, CU).fill(TX - 8, 33, TZ + 1, TX - 7, 33, TZ + 1, CU).set(TX - 4, 35, TZ + 1, CU + '_slab').set(TX - 5, 35, TZ + 1, CU + '_slab')
    k.set(TX - 1, 23, TZ - 5, GOLD).set(TX - 1, 23, TZ - 4, GOLD)
    k.set(TX - 8, 32, TZ + 1, 'iron_chain[axis=y]').set(TX - 8, 31, TZ + 1, 'bell[attachment=ceiling,facing=north]')
    seat(k, TX - 4, 18, TZ - 1, 'east', 3, 'dark_oak_stairs')
    k.set(TX - 3, 18, TZ + 3, 'dark_oak_slab[type=top]').set(TX - 3, 19, TZ + 3, 'potted_fern')
    # Doors to the floors, and small windows that climb with the stair.
    for y in (7, 12):
        k.fill(TX - 1, y, TZ + 3, TX, y + 2, TZ + 4, 'air').fill(TX - 1, y - 1, TZ + 3, TX, y - 1, TZ + 4, 'spruce_planks')
    k.fill(TX - 4, 1, TZ, TX - 3, 3, TZ + 1, 'air').fill(TX - 4, 0, TZ, TX - 3, 0, TZ + 1, 'spruce_planks')
    for y, x, z in ((3, 0, -3), (6, 3, 0), (9, 0, -3), (12, 3, 0), (14, 0, -3)):
        for j in (0, 1):
            k.set(TX + x, y + j, TZ + z, 'yellow_stained_glass')


def chimney(k):
    for y0, y1, x in ((0, 8, -26), (9, 13, -27), (14, 18, -26), (19, 25, -25)):
        k.fill(x, y0, 108, x + 2, y1, 109, {'mud_bricks': 3, 'bricks': 2} if y0 else BASE)
    k.fill(-26, 26, 107, -22, 26, 110, 'polished_tuff_slab').fill(-25, 26, 108, -23, 26, 109, 'polished_tuff').set(-25, 27, 108, 'terracotta').set(-23, 27, 109, 'terracotta').set(-25, 28, 108, 'decorated_pot').set(-23, 28, 109, 'campfire[lit=true]')


def outside(k):
    """Doors, windows with shutters and pots, a porch on crooked posts and the mug over the way in."""
    sill, wood = 'dark_oak_stairs', 'spruce_trapdoor'
    for x, w in ((-28, 2), (-21, 1)):
        recess(k, x, 3, LOW[1], 'north', w, 2, 'glass_pane', 0, sill, shutters=wood)
    for x, y in ((-29, 8), (-26, 8), (-22, 8)):
        recess(k, x, y, UP[1], 'north', 2, 2, 'glass_pane', 0, sill, shutters=wood)
        k.set(x, y, UP[1] - 1, 'potted_red_tulip').set(x + 1, y, UP[1] - 1, 'potted_dandelion')
    recess(k, -26, 13, UP[1], 'north', 2, 3, 'yellow_stained_glass', 0, sill, 'dark_oak_stairs')
    for z in (97, 105):
        recess(k, LOW[0], 3, z, 'west', 2, 2, 'glass_pane', 0, sill, shutters=wood)
    for z in (96, 105):
        recess(k, UP[0], 8, z, 'west', 2, 2, 'glass_pane', 0, sill, shutters=wood)
        k.set(UP[0] - 1, 8, z, 'potted_cornflower').set(UP[0] - 1, 8, z + 1, 'potted_oxeye_daisy')
    for a in range(-2, 3):                                 # the round window in the gable to the lake
        for b in range(-2, 3):
            if math.hypot(a, b) < 2.4:
                k.set(UP[0], 15 + b, 101 + a, 'yellow_stained_glass' if math.hypot(a, b) < 1.5 else BARE + '[axis=x]')
    for x in (-29, -21, -17):
        recess(k, x, 8, UP[3], 'south', 2, 2, 'glass_pane', 0, sill, shutters=wood)
    recess(k, -20, 3, LOW[3], 'south', 2, 2, 'glass_pane', 0, sill, shutters=wood)
    for z in (101, 104):
        recess(k, LOW[2], 3, z, 'east', 2, 2, 'glass_pane', 0, sill)
        recess(k, UP[2], 8, z, 'east', 2, 2, 'glass_pane', 0, sill, shutters=wood)
    recess(k, UP[2], 13, 102, 'east', 2, 2, 'yellow_stained_glass', 0, sill, 'dark_oak_stairs')
    # The door to the street under a small roof of its own.
    k.fill(-25, 1, 94, -24, 3, 94, 'air').fill(-25, 0, 90, -24, 0, 94, 'polished_andesite').fill(-26, 1, 94, -26, 4, 94, OAK + '[axis=y]').fill(-23, 1, 94, -23, 4, 94, OAK + '[axis=y]')
    for x in range(-27, -21):
        k.set(x, 4, 92, OLD[1] + '[facing=south]').set(x, 5, 93, OLD[1] + '[facing=south]').set(x, 4, 93, 'dark_oak_planks')
    k.fill(-27, 1, 92, -27, 3, 92, BARE + '[axis=y]').fill(-22, 1, 92, -22, 2, 92, BARE + '[axis=y]').set(-22, 3, 92, BARE + '[axis=x]').set(-27, 1, 92, BASE).set(-22, 1, 92, BASE)
    k.set(-26, 3, 93, LAMP).set(-23, 3, 93, LAMP)
    # A mug as large as a cow, on an arm over the corner.
    k.fill(-32, 10, 90, -32, 10, 93, OAK + '[axis=z]').fill(-32, 9, 91, -32, 9, 91, 'iron_chain[axis=y]').set(-32, 8, 91, 'white_wool').set(-32, 8, 92, 'white_wool').set(-32, 8, 90, 'white_wool_slab')
    k.fill(-32, 5, 91, -32, 7, 92, 'honeycomb_block').set(-32, 6, 91, 'yellow_concrete').set(-32, 7, 92, 'yellow_concrete').set(-32, 7, 90, 'waxed_copper_block').set(-32, 6, 90, 'waxed_oxidized_copper_bars').set(-32, 5, 90, 'waxed_copper_block')


def terrace(k):
    """Boards towards the lake with tables, two parasols and lanterns on a line, and a balcony over them."""
    k.fill(-36, 0, 92, -31, 0, 108, 'spruce_planks')
    for x in range(-36, -30, 2):
        k.fill(x, 0, 92, x, 0, 108, 'stripped_spruce_log[axis=z]')
    k.fill(-31, 0, 94, -31, 0, 107, 'spruce_planks').fill(LOW[0], 1, 100, LOW[0], 3, 101, 'air').fill(LOW[0], 0, 100, LOW[0], 0, 101, 'spruce_planks')
    for z in range(92, 109):
        if z not in (100, 101):
            k.set(-36, 1, z, 'spruce_fence')
    for z in (92, 99, 102, 108):
        k.fill(-36, 1, z, -36, 3, z, BARE + '[axis=y]').set(-36, 4, z, STAND)
    k.fill(-35, 1, 92, -34, 1, 92, 'spruce_fence').fill(-35, 1, 108, -34, 1, 108, 'spruce_fence')
    for z, one, two in ((95, 'red_wool', 'white_wool'), (105, 'yellow_wool', 'white_wool')):
        umbrella(k, -34, 1, z, 3, 2, one, two, ribs=8, tip=None)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k.soft(-34 + a, 4, z + b, one)
        k.set(-35, 1, z, 'spruce_slab[type=top]').set(-33, 1, z, 'spruce_slab[type=top]').set(-34, 1, z - 1, 'spruce_slab[type=top]').set(-34, 1, z + 1, 'spruce_slab[type=top]')
        k.chair(-34, 1, z - 2, 'south').chair(-34, 1, z + 2, 'north').chair(-32, 1, z, 'west').set(-33, 2, z, 'candle[candles=2,lit=true]').set(-34, 2, z + 1, 'flower_pot')
    # The balcony on two posts.
    k.fill(-33, 6, 97, -32, 6, 104, 'spruce_planks').fill(-33, 7, 97, -33, 7, 104, 'dark_oak_fence').set(-32, 7, 97, 'dark_oak_fence').set(-32, 7, 104, 'dark_oak_fence')
    for z in (98, 103):
        k.fill(-33, 1, z, -33, 5, z, BARE + '[axis=y]').set(-33, 1, z, BASE).set(-32, 5, z, 'dark_oak_stairs[facing=west,half=top]')
    k.fill(UP[0], 7, 100, UP[0], 9, 101, 'air').set(-32, 7, 98, 'potted_azalea_bush').set(-32, 5, 100, LAMP)
    seat(k, -32, 7, 103, 'west', 1, 'dark_oak_stairs')


def common(k):
    """The room everybody comes into: fire at one end, bar at the other, tables between them."""
    k.hearth(-25, 1, 107, 'north', {'mud_bricks': 3, 'bricks': 1}, 'dark_oak_slab[type=bottom]', w=5, h=4)
    k.set(-27, 5, 106, 'mud_bricks').set(-23, 5, 106, 'mud_bricks').fill(-26, 5, 106, -24, 5, 106, 'bricks').fill(-27, 0, 104, -23, 0, 105, 'polished_tuff')
    k.set(-27, 6, 106, 'spruce_planks')
    k.rug(-27, 102, -23, 103, 1, 'red', 'orange')
    k.chair(-28, 1, 103, 'east', 'dark_oak_stairs').chair(-28, 1, 104, 'east', 'dark_oak_stairs').chair(-23, 1, 103, 'west', 'dark_oak_stairs').set(-29, 1, 106, 'spruce_log[axis=x]').set(-28, 1, 106, 'spruce_log[axis=x]').set(-29, 2, 106, 'spruce_log[axis=x]')
    # The bar.
    k.fill(-22, 1, 99, -22, 1, 103, BARE + '[axis=z]').fill(-22, 2, 99, -22, 2, 99, STAND).set(-21, 1, 99, BARE + '[axis=x]')
    for z in range(99, 104):
        k.set(-23, 1, z, 'spruce_fence') if z in (100, 102) else None
        k.set(-23, 2, z, 'spruce_pressure_plate') if z in (100, 102) else None
        k.set(-20, 1, z, 'barrel[facing=west]').set(-20, 2, z, 'barrel[facing=west]' if z % 2 else 'dark_oak_shelf[facing=west]').set(-20, 3, z, 'dark_oak_shelf[facing=west]' if z % 2 else 'barrel[facing=west]')
    k.set(-22, 2, 101, 'candle[candles=3,lit=true]').set(-22, 2, 103, 'decorated_pot')
    k.fill(-22, 5, 99, -22, 5, 103, BARE + '[axis=z]').set(-22, 4, 100, LAMP).set(-22, 4, 102, LAMP)
    # Tables: a long one by the west windows, one for two by the door and one in the corner by the stair.
    laid(k, -28, 1, 97, 4, 1, 'spruce', 'spruce_stairs', 'cc.p.cpc')
    k.set(-27, 2, 97, STAND)
    k.set(-21, 1, 95, 'spruce_slab[type=top]').set(-21, 2, 95, 'cake').chair(-22, 1, 95, 'east').chair(-21, 1, 96, 'north')
    k.fill(-25, 1, 99, -25, 4, 99, OAK + '[axis=y]').fill(-29, 5, 99, -20, 5, 99, OAK + '[axis=x]').fill(-29, 5, 103, -23, 5, 103, OAK + '[axis=x]')
    k.set(-26, 4, 99, 'dark_oak_stairs[facing=east,half=top]').set(-24, 4, 99, 'dark_oak_stairs[facing=west,half=top]')
    lamp(k, -27, 5, 101, 1)
    lamp(k, -24, 5, 96, 1)
    k.set(-29, 1, 99, 'barrel[facing=up]').set(-29, 2, 99, 'potted_fern').set(-29, 1, 95, 'note_block').set(-28, 1, 95, 'jukebox')


def kitchen(k):
    k.fill(-19, 1, 99, -19, 5, 106, PLASTER).fill(-19, 1, 104, -19, 3, 105, 'air').fill(-19, 1, 103, -19, 5, 103, OAK + '[axis=y]').fill(-19, 1, 106, -19, 5, 106, OAK + '[axis=y]')
    k.fill(-18, 1, 99, -14, 5, 99, PLASTER).fill(-19, 1, 99, -19, 5, 99, OAK + '[axis=y]')
    k.fill(-18, 0, 100, -14, 0, 106, 'polished_andesite')
    for x in range(-18, -13):
        for z in range(100, 107):
            if (x + z) % 2:
                k.set(x, 0, z, 'polished_calcite')
    k.stove(-17, 1, 100, 'south', 4).stove(-16, 1, 100, 'south', 0, 'blast_furnace').set(-18, 1, 100, 'spruce_slab[type=top]').set(-18, 2, 100, 'cake').set(-15, 1, 100, 'water_cauldron[level=3]').set(-14, 1, 100, 'barrel[facing=up]').set(-14, 2, 100, 'barrel[facing=south]')
    k.set(-16, 2, 100, 'waxed_copper_trapdoor[facing=south,half=bottom,open=false]').table(-17, 1, 103, 3, 1, 'spruce').set(-17, 2, 103, 'melon').set(-15, 2, 103, 'candle[candles=2,lit=true]').set(-16, 2, 103, 'brown_mushroom')
    k.set(-14, 1, 102, 'composter[level=5]').set(-14, 1, 103, 'spruce_slab[type=top]').set(-14, 1, 104, 'spruce_slab[type=top]').set(-14, 1, 106, 'hay_block').set(-18, 1, 106, 'barrel[facing=east]').set(-18, 2, 106, 'barrel[facing=east]')
    k.set(-14, 2, 104, 'potted_red_mushroom')
    k.fill(-17, 5, 103, -15, 5, 103, BARE + '[axis=x]').set(-17, 4, 103, 'iron_chain[axis=y]').set(-16, 4, 103, LAMP).set(-15, 4, 103, 'pale_hanging_moss[tip=true]')
    k.fill(-16, 1, 107, -15, 3, 107, 'air').fill(-16, 0, 107, -15, 0, 109, 'polished_andesite')


def rooms(k):
    """Four guest rooms and a place to wash along a passage, each in its own colour."""
    walls = PLASTER
    k.fill(-30, 7, 99, -17, 10, 99, walls).fill(-30, 7, 102, -13, 10, 102, walls).fill(-25, 7, 94, -25, 10, 98, walls).fill(-19, 7, 94, -19, 10, 98, walls).fill(-24, 7, 103, -24, 10, 107, walls).fill(-17, 7, 103, -17, 10, 107, walls)
    for x in range(-30, -12, 4):
        for z in (99, 102):
            if not k.empty(x, 8, z):
                k.fill(x, 7, z, x, 10, z, OAK + '[axis=y]')
    for x, z in ((-28, 99), (-22, 99), (-27, 102), (-21, 102), (-15, 102)):
        k.fill(x, 7, z, x + 1, 9, z, 'air').set(x, 10, z, BARE + '[axis=x]').set(x + 1, 10, z, BARE + '[axis=x]')
    k.rug(-29, 100, -18, 101, 7, 'orange', 'brown')
    for x in (-24, -17):
        k.set(x, 10, 100, LAMP)
    # 1, green, looks at the lake and the street.
    k.bed(-29, 7, 96, 'north', 'green').set(-28, 7, 94, 'barrel[facing=south]').set(-28, 8, 94, 'lantern').set(-26, 7, 94, 'dark_oak_slab[type=top]').chair(-26, 7, 95, 'north').set(-26, 8, 94, 'candle[candles=2,lit=true]')
    k.rug(-28, 95, -27, 97, 7, 'lime').set(-30, 7, 98, 'potted_fern')
    # 2, blue, under the gable.
    k.bed(-20, 7, 95, 'north', 'blue').set(-21, 7, 94, 'dark_oak_slab[type=top]').set(-21, 8, 94, 'lantern').set(-24, 7, 94, 'barrel[facing=up]').set(-24, 8, 94, 'potted_blue_orchid').set(-24, 7, 97, 'chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_4_occupied=true]').set(-24, 7, 98, 'dark_oak_slab[type=top]')
    k.rug(-22, 95, -21, 97, 7, 'light_blue')
    # 3, red. The wardrobe has no back.
    k.bed(-25, 7, 105, 'south', 'red').set(-26, 7, 106, 'dark_oak_slab[type=top]').set(-26, 8, 106, 'lantern').rug(-28, 104, -26, 105, 7, 'red', 'orange')
    k.fill(-30, 7, 103, -29, 10, 103, 'dark_oak_planks').fill(-30, 7, 105, -29, 10, 105, 'dark_oak_planks').fill(-29, 9, 103, -29, 10, 105, 'dark_oak_planks').fill(-30, 7, 104, -29, 8, 104, 'air')
    k.fill(-30, 7, 104, -30, 11, 104, 'ladder[facing=east]').door(-29, 7, 104, 'east', 'dark_oak_door').set(-29, 7, 107, 'dark_oak_slab[type=top]').set(-29, 8, 107, 'potted_red_tulip').chair(-28, 7, 107, 'west')
    # 4, yellow, over the bar.
    k.bed(-18, 7, 105, 'south', 'yellow').set(-19, 7, 106, 'dark_oak_slab[type=top]').set(-19, 8, 106, 'lantern').set(-23, 7, 106, 'barrel[facing=east]').set(-23, 7, 107, 'barrel[facing=up]').set(-23, 8, 107, 'potted_dandelion').set(-23, 7, 104, 'loom[facing=east]')
    k.rug(-22, 104, -20, 106, 7, 'yellow', 'white')
    # The place to wash.
    k.fill(-14, 7, 106, -13, 7, 107, 'polished_calcite_slab[type=bottom,waterlogged=true]').set(-16, 7, 107, 'water_cauldron[level=3]').set(-15, 7, 107, 'polished_calcite_slab[type=top]').set(-15, 8, 107, 'potted_bamboo').set(-13, 7, 103, 'barrel[facing=west]').set(-13, 8, 103, 'lantern')
    k.fill(-16, 6, 103, -13, 6, 107, 'polished_calcite').set(-13, 7, 100, 'potted_azalea_bush').set(-16, 10, 105, LAMP)


def attic(k):
    """Under the roof: beds for late guests on the side of the tower, and behind a wall without a door the room the wardrobe leads to."""
    for x, z in ((-19, 105), (-16, 105)):
        k.bed(x, 12, z, 'south', 'brown').set(x + 1, 12, z + 1, 'barrel[facing=up]').set(x + 1, 13, z + 1, 'lantern')
    for z in range(94, 108):
        for y in range(12, 24):
            if k.empty(-21, y, z) and y < math.floor(roof(-21, z)) - 1:
                k.set(-21, y, z, 'dark_oak_planks' if y % 3 else 'spruce_planks')
    k.fill(-21, 12, 101, -21, 18, 101, OAK + '[axis=y]')
    k.set(-20, 12, 97, 'barrel[facing=up]').set(-20, 12, 98, 'spruce_planks').set(-20, 13, 97, 'spruce_planks').rug(-18, 100, -15, 103, 12, 'brown', 'orange')
    lamp(k, -17, next(y for y in range(14, 24) if not k.empty(-17, y, 101)) - 1, 101, 2)
    # The room without a door.
    k.set(-30, 11, 104, 'ladder[facing=east]')
    k.rug(-28, 98, -24, 102, 12, 'purple', 'magenta', 'yellow')
    k.set(-26, 12, 97, 'dark_oak_stairs[facing=north]').set(-25, 12, 97, 'dark_oak_stairs[facing=north]').set(-29, 12, 102, 'dark_oak_stairs[facing=east]').set(-29, 12, 100, 'dark_oak_slab[type=top]').set(-29, 13, 100, 'candle[candles=4,lit=true]')
    k.set(-22, 12, 99, 'chiseled_bookshelf[facing=west,slot_1_occupied=true,slot_2_occupied=true,slot_5_occupied=true]').set(-22, 12, 100, 'chiseled_bookshelf[facing=west,slot_0_occupied=true]').set(-22, 13, 99, 'chiseled_bookshelf[facing=west,slot_3_occupied=true]').set(-22, 13, 100, 'skeleton_skull[rotation=4]')
    k.set(-22, 12, 102, 'barrel[facing=west]').set(-22, 12, 103, 'barrel[facing=west]').set(-22, 13, 102, 'barrel[facing=west]').set(-22, 12, 104, 'jukebox').set(-27, 12, 105, 'cake')
    lamp(k, -25, next(y for y in range(14, 24) if not k.empty(-25, y, 100)) - 1, 100, 2)


def yard(k):
    """Wood for the fire and a few beds of greens behind the kitchen."""
    k.fill(-36, 0, 109, -10, 0, 110, BASE).fill(-36, 0, 90, -10, 0, 91, BASE).fill(-12, 0, 98, -10, 0, 109, BASE)
    for x in range(-21, -17):
        k.set(x, 1, 109, 'spruce_log[axis=z]').set(x, 1, 110, 'spruce_log[axis=z]')
        if x > -20:
            k.set(x, 2, 109, 'spruce_log[axis=z]')
    k.fill(-13, 0, 109, -11, 0, 110, 'farmland[moisture=7]').fill(-13, 1, 109, -11, 1, 109, 'carrots[age=7]').fill(-13, 1, 110, -11, 1, 110, 'beetroots[age=3]')
    for z in (99, 101, 103):
        k.set(-11, 1, z, 'barrel[facing=up]')
    k.set(-31, 2, 109, STAND).set(-21, 2, 110, STAND).set(-11, 2, 99, STAND).set(-11, 2, 101, 'potted_fern').set(-31, 1, 109, 'barrel[facing=up]').set(-30, 1, 109, 'barrel[facing=up]').set(-30, 2, 109, 'pumpkin')
    for x, z in ((-10, 90), (-10, 110), (-36, 90), (-28, 90)):
        k.set(x, 1, z, 'polished_tuff_wall').set(x, 2, z, STAND)
    k.fill(-21, 1, 92, -20, 1, 92, 'moss_block').set(-21, 2, 92, 'azalea').set(-20, 2, 92, 'flowering_azalea').fill(-30, 1, 92, -28, 1, 92, 'moss_block').set(-30, 2, 92, 'flowering_azalea').set(-29, 2, 92, 'fern').set(-28, 2, 92, 'azalea')


def signs(k):
    plate(k, -26, 2, 93, 'north', 'LAKE INN', 'Soup, a fire', 'and four beds')
    plate(k, -23, 2, 93, 'north', 'LAKE INN', 'No straight', 'corners inside')
    plate(k, -31, 2, 99, 'west', 'LAKE INN', 'Way in from', 'the lake')
    plate(k, -14, 2, 108, 'south', 'KITCHEN', 'Wipe your feet')
    for x, z, out, lines in ((-29, 100, 'south', ('ROOM 1', 'Lake view')), (-23, 100, 'south', ('ROOM 2', 'Mind your head')), (-28, 101, 'north', ('ROOM 3', 'The wardrobe is', 'not for coats')), (-22, 101, 'north', ('ROOM 4', 'The floor is', 'the slope')), (-16, 101, 'north', ('WASH ROOM', 'One at a time'))):
        plate(k, x, 8, z, out, *lines)
    plate(k, -19, 2, 97, 'west', 'STAIRS', 'Rooms, attic', 'and the hat')
    plate(k, -30, 13, 98, 'east', 'WELL DONE', 'Tell nobody')
    plate(k, TX - 4, 19, TZ, 'east', 'THE HAT', 'Best view of', 'the lake')


def main():
    k = Quarter('capitol_inn')
    shell(k)
    tower(k)
    outside(k)
    chimney(k)
    terrace(k)
    common(k)
    kitchen(k)
    rooms(k)
    attic(k)
    yard(k)
    signs(k)
    k.marker('inn.door', -25, 1, 91, 'north')
    k.mark('inn_fire', -25, 1, 103).mark('inn_terrace', -34, 1, 100).mark('inn_snug', -26, 12, 100)
    k.entrance(-25, 1, 92).entrance(-35, 1, 100).entrance(-15, 1, 109)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
