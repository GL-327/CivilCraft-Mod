"""The four places of the Left (B5), where the world came through the mirror and the people who were sent to map it came through after it.

The Map Room is a globe on its stand, and the map is on the inside because that is the side it is right on. A house stands on its chimney with the lawn over it.
Where they stopped walking there is one boot, a left one, in a ring of prints that are all of the left foot. The Meridian is their compass, lying open.
"""

import math

from craft import DIRS
from places_forms import flipped, winding
from places_kilnworld import Potter, finish
from places_twin import roofs

CHART = 'cc:chart_stone'
SLATE = 'cc:counter_slate'
BRASS = {'yellow_terracotta': 5, 'gold_block': 2}
DARK = {'stripped_dark_oak_log[axis=y]': 3, 'dark_oak_planks': 1}
TURF = {'grass_block': 5, 'moss_block': 2, 'coarse_dirt': 1}
# The lands of the globe: longitude, latitude, how many degrees they reach and which colour the crew gave them.
LANDS = ((-50, 30, 31, 't'), (-92, -8, 27, 't'), (-72, -42, 18, 't'), (52, 8, 29, 'y'), (90, 38, 29, 'y'), (62, -34, 17, 'y'), (146, -24, 33, 's'), (174, 16, 21, 's'), (-148, 44, 30, 't'), (12, -52, 18, 's'), (4, 34, 17, 'y'))
INKS = {'t': ('stripped_warped_hyphae[axis=y]', 'warped_planks', 'dark_prismarine'), 'y': ('yellow_terracotta', 'brown_terracotta', 'packed_mud'), 's': ('waxed_cut_copper', 'brown_terracotta', 'red_terracotta')}


def drawn(lon, lat):
    """What the crew drew at one place of the world. The sea is the paper it is on."""
    if lat > 74 + 5 * math.sin(math.radians(lon * 3)) or lat < -76:
        return 'white_concrete'
    a, b, best, ink = math.radians(lon), math.radians(lat), 0, None
    ragged = 5 * math.sin(a * 5 + 2.2 * math.sin(b * 4)) + 4 * math.sin(b * 7 - a * 2 + 1) + 2.5 * math.sin(a * 11 + b * 9)
    for x, y, r, colour in LANDS:
        p, q = math.radians(x), math.radians(y)
        far = math.degrees(math.acos(max(-1, min(1, math.sin(b) * math.sin(q) + math.cos(b) * math.cos(q) * math.cos(a - p)))))
        if r - far + ragged > best:
            best, ink = r - far + ragged, colour
    if not ink:
        return CHART
    land, coast, high = INKS[ink]
    return coast if best < 4.2 else high if best > 17 and math.sin(a * 13 + b * 5) + math.sin(b * 15 - a * 4) > 0.5 else land


def round_cells(r, inner=0.0):
    """Steps of a flat ring, as (x, z, distance)."""
    n = math.ceil(r)
    for x in range(-n, n + 1):
        for z in range(-n, n + 1):
            d = math.hypot(x, z)
            if inner <= d <= r:
                yield x, z, d


def easel(k, x, y, z, way, sheet='cyan_carpet', board=CHART):
    """A drawing desk: a table three wide with a sheet pinned to it, a board behind it that keeps the draught off, a light and a stool. way is where the draughtsman looks."""
    dx, dz = DIRS[way]
    for i in (-1, 0, 1):
        px, pz = x + dz * i, z + dx * i
        k.set(px, y, pz, 'birch_slab[type=top]').set(px, y + 1, pz, ('white_candle[candles=2,lit=true]', sheet, 'white_carpet')[i + 1])
        k.set(px + dx, y, pz + dz, 'birch_planks').set(px + dx, y + 1, pz + dz, board).set(px + dx, y + 2, pz + dz, board if i else 'birch_planks')
    k.set(x - dx, y, z - dz, 'birch_stairs[facing=%s]' % {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[way])
    return k


def pole(k, x, y, z, h=4):
    """A surveyor's pole, red and white by turns, with a brass point."""
    for i in range(h):
        k.set(x, y + i, z, 'red_concrete' if i % 2 else 'white_concrete')
    return k.set(x, y + h, z, 'lightning_rod[facing=up]')


def bell_tent(k, x, y, z, r=4, h=8, way='south', cloth='white_wool', trim='cyan_wool'):
    """A round tent with a pole through it and its flap open. y is the first free level over the ground."""
    dx, dz = DIRS[way]
    for i in range(h):
        rr = r + 0.3 if i == 0 else r * (1 - (i - 0.4) / h) + 0.3
        for a, b, d in round_cells(rr, max(0, rr - 1.25)):
            ahead, side = a * dx + b * dz, a * dz + b * dx
            if ahead > 0 and abs(side) < 1 and i < 3:
                continue
            k.set(x + a, y + i, z + b, trim if i == 0 or (i < h - 1 and round(math.degrees(math.atan2(b, a)) / 45 * 2) % 4 == 0 and i > 2) else cloth)
    k.fill(x, y, z, x, y + h, z, 'stripped_birch_log[axis=y]').set(x, y + h + 1, z, 'birch_fence').set(x, y + h + 2, z, 'birch_fence').set(x + 1, y + h + 2, z, trim)
    return k


def map_room(c):
    k = Potter(c.build('left_map_room', (51, 47, 71), 'the survey crew drew the world on a globe and it came out the wrong way round, so they moved the office inside it, where it is right. '
                       'Sheet 44 is the one that would not fit. It hangs out of the side and it is the way in'), (3.1, 2.3))
    X, Y, Z, R = 25, 20, 24, 16
    lean = math.radians(20)
    up, east = (math.sin(lean), math.cos(lean), 0), (math.cos(lean), -math.sin(lean), 0)

    def place(dx, dy, dz):
        d = math.sqrt(dx * dx + dy * dy + dz * dz) or 1
        return math.degrees(math.atan2(dx * east[0] + dy * east[1], dz)), math.degrees(math.asin(max(-1, min(1, (dx * up[0] + dy * up[1]) / d))))

    # the ground: slate and turf, worn where the crew walks.
    for x, z, d in round_cells(25):
        if d < 22.4 + 1.6 * math.sin(math.atan2(z, x) * 5) + 1.2 * math.sin(math.atan2(z, x) * 11 + 1):
            k.set(X + x, 0, Z + z, {SLATE: 3, 'gravel': 1} if abs(d - 14) < 2.6 + math.sin(math.atan2(z, x) * 4) else TURF)
    # the globe. One wall of paper with the world on both sides of it.
    gap = []
    for x in range(-R - 1, R + 2):
        for y in range(-R - 1, R + 2):
            for z in range(-R - 1, R + 2):
                d = math.sqrt(x * x + y * y + z * z)
                if not R - 1 < d <= R + 0.5:
                    if d <= R - 1:
                        k.set(X + x, Y + y, Z + z, 'air')
                    continue
                lon, lat = place(x, y, z)
                if abs(lon) < 17 and -40 < lat < 74:
                    gap.append((x, y, z, d))
                    continue
                k.set(X + x, Y + y, Z + z, 'waxed_cut_copper' if abs(lat) < 1.9 else drawn(lon, lat))
    # The seam where sheet 44 was meant to go is glazed for the time being, with brass bars.
    for x, y, z, d in gap:
        if y > 4 or -5 < y < 0:
            lon, lat = place(x, y, z)
            edge = abs(lon) > 13.4 or lat > 68
            k.set(X + x, Y + y, Z + z, 'gold_block' if edge else 'yellow_terracotta' if y % 6 == 2 or abs(lon) < 1.9 else 'light_blue_stained_glass')
        elif abs(place(x, y, z)[0]) > 14:
            k.set(X + x, Y + y, Z + z, 'gold_block')

    # the stand: a table with a hole in it for the world, six turned legs and a brass ring from pole to pole.
    for x, z, d in round_cells(22.5, 16.6):
        a = math.degrees(math.atan2(z, x)) % 360
        k.set(X + x, Y, Z + z, 'dark_oak_planks' if d > 21.4 or d < 17.6 else 'gold_block' if a % 15 < 2.6 and d > 20.4 else 'stripped_birch_log[axis=y]' if d > 20.4 else CHART if a % 60 < 30 else 'birch_planks')
        k.set(X + x, Y - 1, Z + z, 'dark_oak_planks')
        if 18 < d < 21.6:
            k.set(X + x, Y - 2, Z + z, 'stripped_dark_oak_log[axis=y]')
        if d > 21.6:
            k.set(X + x, Y + 1, Z + z, 'dark_oak_fence')
    legs = [(20.4 * math.cos(math.radians(a)), 20.4 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    turned = {0: 2.3, 1: 2.3, 2: 1.0, 3: 1.6, 4: 2.0, 5: 2.0, 6: 1.6, 7: 1.0, 8: 1.8, 9: 1.0, 10: 1.0, 11: 1.4, 12: 1.4, 13: 1.6, 14: 1.6, 15: 1.0, 16: 1.8, 17: 2.4}
    for lx, lz in legs:
        for y, r in turned.items():
            k.disc(X + lx, y, Z + lz, r, 'gold_block' if y in (2, 7, 15) else DARK)
    for x, z, d in round_cells(21.4, 19.4):
        k.set(X + x, 5, Z + z, 'stripped_dark_oak_log[axis=y]')
    for x in range(-24, 25):
        for y in range(-20, 26):
            d = math.hypot(x, y)
            if 17.3 < d <= 19.5 and Y + y > 0:
                a = math.degrees(math.atan2(y, x)) % 360
                for z in (-1, 0, 1):
                    k.set(X + x, Y + y, Z + z, 'waxed_cut_copper' if z == 0 and a % 10 < 3.2 and d > 18.6 else BRASS if z else 'gold_block')
    k.disc(X, 0, Z, 6, SLATE).disc(X, 1, Z, 4.4, DARK).disc(X, 2, Z, 3.2, DARK)
    for s in (1, -1):
        px, py = X + up[0] * 20.6 * s, Y + up[1] * 20.6 * s
        if s > 0:
            k.ball(px, py, Z, 1.7, 'gold_block').line((px, py, Z), (px + up[0] * 4, py + up[1] * 4, Z), 'waxed_copper_block', 1).ball(px + up[0] * 4.6, py + up[1] * 4.6, Z, 1.1, 'gold_block')
    # sheet 44. It has come away at the top and it lies on the grass with its end rolled up. It is boarded down the middle for boots.
    sill, long = Y - 9, 27
    course = {}
    for i in range(long):
        lat = -40 + i * 4.05
        wide, mid = R * math.cos(math.radians(lat)) * 0.29 + 0.6, X - 3.5 + 3.2 * math.sin(i / long * 1.7)
        y = max(1, sill - (i + 1) // 2)
        for x in range(round(mid - wide), round(mid + wide) + 1):
            block = drawn(math.degrees(math.asin(max(-1, min(1, (x - mid) / (R * math.cos(math.radians(lat))))))), lat)
            k.set(x, y, Z + 14 + i, block)
            if i % 2 == 0 and y > 1:
                k.set(x, y - 1, Z + 14 + i, block)
        course[i] = mid, wide, y
        if i % 2 and y >= 1 and sill - i / 2 > 1:
            for x in (-1, 0, 1):
                k.set(round(mid) + x, y + 1, Z + 14 + i, 'birch_slab[type=bottom]')
        if i in (3, 9, 15):
            for side in (-1, 1):
                x = round(mid + side * (wide - 0.6))
                k.fill(x, 1, Z + 14 + i, x, y - 1, Z + 14 + i, 'stripped_birch_log[axis=y]')
            k.fill(round(mid - wide + 0.6), y - 2, Z + 14 + i, round(mid + wide - 0.6), y - 2, Z + 14 + i, 'stripped_birch_log[axis=x]')
    mid, wide, y = course[long - 1]
    for a in range(-90, 330, 8):
        r = 2.4 - (a + 90) / 420 * 1.5
        yy, zz = 3.3 + r * math.sin(math.radians(a)), Z + 14 + long - 0.4 + r * math.cos(math.radians(a))
        for x in range(round(mid - 1.6), round(mid + 1.6) + 1):
            k.set(x, yy, zz, drawn((x - mid) * 9, 66 + (a + 90) * 0.03))
    for i in (long - 4, long - 3):
        for x in (round(mid - wide) - 1, round(mid + wide) + 1):
            k.set(x, 1, Z + 14 + i, 'birch_slab[type=bottom]')

    # inside. The drawing office is on the lowest floor that is wide enough for a table.
    def level(y, inner, border='dark_oak_planks', field='birch_planks'):
        for x, z, d in round_cells(R + 0.5, inner):
            r = math.sqrt(d * d + (y - Y) ** 2)
            if r <= R - 1 or r <= R + 0.5 and (abs(place(x, y - Y, z)[0]) < 14 and z > 0 and -42 < place(x, y - Y, z)[1] < 60):
                k.set(X + x, y, Z + z, border if d < inner + 1 and inner or R - 2.2 < r <= R - 1 else field)
        return k

    level(Y - 9, 0)
    for x, z, d in round_cells(6.4):
        a = math.degrees(math.atan2(z, x)) % 90
        point = min(a, 90 - a)
        k.set(X + x, Y - 9, Z + z, 'gold_block' if 5.6 < d else 'stripped_warped_hyphae[axis=y]' if d < 5.8 and point < (6 - d) * 5 else 'yellow_terracotta' if abs(a - 45) < (4.2 - d) * 7 else CHART)
    level(Y, 10)
    level(Y + 6, 7.6)
    for x, z, d in round_cells(11.2, 10):
        k.set(X + x, Y - 1, Z + z, 'dark_oak_planks')
    for x, z, d in round_cells(8.8, 7.6):
        k.set(X + x, Y + 5, Z + z, 'dark_oak_planks')
    for i in range(8):
        a = math.radians(22.5 + i * 45)
        x, z = X + round(10.6 * math.cos(a)), Z + round(10.6 * math.sin(a))
        k.fill(x, Y - 8, z, x, Y - 2, z, 'stripped_birch_log[axis=y]')
        x, z = X + round(8.8 * math.cos(a)), Z + round(8.8 * math.sin(a))
        x2, z2 = X + round(10.2 * math.cos(a)), Z + round(10.2 * math.sin(a))
        k.fill(x2, Y + 1, z2, x2, Y + 4, z2, 'stripped_birch_log[axis=y]').set(x2, Y + 5, z2, 'dark_oak_planks')
    for y, r in ((Y + 1, 10), (Y + 7, 7.7)):
        for x, z, d in round_cells(r + 0.5, r - 0.3):
            k.soft(X + x, y, Z + z, 'birch_fence')
    k.flight(X - 1, Y - 8, Z - 3, 'west', 9, 2, 'birch_stairs', 'birch_planks', 'birch_fence')
    k.air(X - 10, Y + 1, Z - 4, X - 9, Y + 3, Z - 3)
    k.flight(X - 3, Y + 1, Z - 11, 'east', 6, 2, 'birch_stairs', 'birch_planks', None)
    k.fill(X - 1, Y + 7, Z - 10, X + 2, Y + 7, Z - 10, 'birch_fence')
    # The pin the world turns on, with the sun on it.
    k.line((X - up[0] * 15, Y - up[1] * 15, Z), (X + up[0] * 15, Y + up[1] * 15, Z), 'waxed_copper_block', 1)
    k.ball(X, Y, Z, 1.8, 'ochre_froglight')
    for i in range(0, 360, 6):
        a = math.radians(i)
        k.set(X + 3.4 * math.cos(a) * east[0], Y + 3.4 * math.cos(a) * east[1], Z + 3.4 * math.sin(a), 'gold_block')
    # The door: wide open, with the paper going over the sill like a tongue.
    for x, y, z, d in gap:
        if -9 < y <= -5 and abs(place(x, y, z)[0]) <= 14:
            k.set(X + x, Y + y, Z + z, 'air')
    # A door at the back, out on to the ring.
    k.air(X - 1, Y + 1, Z - 17, X + 1, Y + 3, Z - 14)
    for x in (-2, 2):
        k.fill(X + x, Y + 1, Z - 16, X + x, Y + 3, Z - 16, 'gold_block')
    k.fill(X - 2, Y + 4, Z - 16, X + 2, Y + 4, Z - 16, 'gold_block').fill(X - 1, Y, Z - 17, X + 1, Y, Z - 14, 'birch_planks')
    # the drawing office. Every board shows one sheet and no two of them meet.
    y0 = Y - 8
    for x, z, way, sheet in ((8, -4, 'east', 'cyan_carpet'), (8, 2, 'east', 'yellow_carpet'), (4, -9, 'north', 'orange_carpet'), (-4, -9, 'north', 'cyan_carpet'), (-9, 3, 'west', 'yellow_carpet')):
        easel(k, X + x, y0, Z + z, way, sheet)
    for x, z in ((8, 7), (7, 8), (9, 6)):
        k.set(X + x, y0, Z + z, 'barrel[facing=west]').set(X + x, y0 + 1, Z + z, 'barrel[facing=west]')
    k.set(X + 9, y0 + 2, Z + 6, 'decorated_pot').set(X + 8, y0 + 2, Z + 7, 'white_carpet').set(X + 7, y0 + 2, Z + 8, 'white_candle[candles=3,lit=true]')
    for i, (x, z) in enumerate(((-10, 6), (-10, 7), (-9, 8), (-8, 9))):
        k.fill(X + x, y0, Z + z, X + x, y0 + 1 + i % 2, Z + z, ('bone_block[axis=x]', 'stripped_birch_log[axis=x]')[i % 2]).set(X + x + 1, y0, Z + z, 'bone_block[axis=x]')
    k.set(X + 3, y0, Z + 8, 'cartography_table').set(X + 4, y0, Z + 8, 'birch_planks').set(X + 4, y0 + 1, Z + 8, 'lantern').set(X - 4, y0, Z - 1, 'white_carpet').set(X + 2, y0, Z + 4, 'cyan_carpet').set(X + 5, y0, Z - 1, 'white_carpet')
    for i in range(0, 8, 2):
        a = math.radians(45 + i * 45)
        k.set(X + round(9.6 * math.cos(a)), Y - 2, Z + round(9.6 * math.sin(a)), 'lantern[hanging=true]').set(X + round(9.6 * math.cos(a)), Y - 1, Z + round(9.6 * math.sin(a)), 'dark_oak_planks')
    # Under the floor is the South Pole. Everything round ends up there.
    for x, z, d in round_cells(7):
        for y in (5, 6):
            if math.sqrt(d * d + (y - Y) ** 2) <= R - 1:
                k.set(X + x, y, Z + z, CHART)
    k.fill(X + 6, 7, Z - 5, X + 6, 10, Z - 5, 'stripped_birch_log[axis=y]').ladder(X + 5, Z - 5, 7, Y - 9, 'west', 'stripped_birch_log[axis=y]')
    for x, z in ((5, -6), (6, -6), (6, -5), (6, -4), (5, -4)):
        k.soft(X + x, y0, Z + z, 'birch_fence')
    k.set(X - 4, 7, Z + 3, 'melon').set(X - 2, 7, Z + 4, 'decorated_pot').set(X + 1, 7, Z + 5, 'pumpkin').set(X + 3, 7, Z + 3, 'barrel[facing=up]').set(X + 4, 7, Z + 2, 'melon').set(X - 5, 7, Z - 2, 'barrel[facing=east]').set(X - 4, 7, Z - 4, 'decorated_pot').set(X + 1, 7, Z - 5, 'snow_block').set(X - 1, 7, Z - 5, 'lantern')
    k.set(X + 2, 7, Z, 'lightning_rod[facing=east]').set(X + 1, 7, Z + 2, 'lightning_rod[facing=north]').set(X, 7, Z - 2, 'lightning_rod[facing=west]').set(X + 3, 7, Z - 2, 'lightning_rod[facing=south]').set(X + 5, 7, Z, 'lantern')
    # On the equator they sleep and read, and in the north Pell has a desk.
    y0 = Y + 1
    for i, z in enumerate((-1, 2, 5)):
        k.bed(X - 12, y0, Z + z, 'west', ('cyan', 'white', 'yellow')[i]).set(X - 13, y0, Z + z + 1, 'birch_planks').set(X - 13, y0 + 1, Z + z + 1, ('white_candle[candles=2,lit=true]', 'decorated_pot', 'lantern')[i])
    for x, z, d in round_cells(15, 13.2):
        if x > 0 and -8 < z < 8:
            k.set(X + x, y0, Z + z, 'bookshelf' if (x + z * 3) % 7 else 'barrel[facing=west]').set(X + x, y0 + 1, Z + z, 'bookshelf' if (x * 2 + z) % 5 else 'chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_2_occupied=true,slot_5_occupied=true]')
            if d < 14.4:
                k.soft(X + x, y0 + 2, Z + z, ('bone_block[axis=x]', 'white_candle[candles=1,lit=true]', 'stripped_birch_log[axis=x]', 'decorated_pot')[(z + 8) % 4])
    k.set(X + 11, y0, Z - 3, 'cyan_wool_stairs[facing=south]').set(X + 11, y0, Z + 2, 'cyan_wool_stairs[facing=north]').set(X + 11, y0, Z, 'birch_slab[type=top]').set(X + 11, y0 + 1, Z, 'white_candle[candles=3,lit=true]')
    k.set(X + 9, y0, Z + 10, 'water_cauldron[level=2]').set(X + 10, y0, Z + 9, 'birch_planks').set(X + 10, y0 + 1, Z + 9, 'flower_pot').set(X - 8, y0, Z + 11, 'loom[facing=north]')
    k.set(X - 4, y0, Z + 11, 'birch_stairs[facing=west]').set(X + 3, y0, Z + 11, 'birch_stairs[facing=east]').set(X - 11, y0, Z - 8, 'birch_planks').set(X - 11, y0 + 1, Z - 8, 'lantern').set(X + 10, y0, Z - 9, 'birch_planks').set(X + 10, y0 + 1, Z - 9, 'lantern')
    y0 = Y + 7
    for z in (-1, 0, 1):
        k.fill(X - 12, y0, Z + z, X - 12, y0 + 2, Z + z, 'white_concrete').fill(X - 11, y0, Z + z, X - 11, y0 + 3, Z + z, 'light_blue_stained_glass' if z == 0 else 'gold_block')
    k.set(X - 11, y0 + 3, Z, 'gold_block').set(X - 11, y0, Z, 'gold_block').set(X - 9, y0, Z + 2, 'birch_stairs[facing=south]').set(X - 9, y0, Z - 2, 'cyan_carpet').stand(X - 9, y0, Z, 90, 'contrary')
    k.bed(X + 10, y0, Z + 2, 'east', 'cyan').set(X + 10, y0, Z + 3, 'birch_planks').set(X + 10, y0 + 1, Z + 3, 'lantern').loot(X + 9, y0, Z + 6, 'west')
    k.fill(X + 10, y0, Z - 5, X + 10, y0, Z - 3, 'birch_slab[type=top]').set(X + 10, y0 + 1, Z - 5, 'white_candle[candles=2,lit=true]').set(X + 10, y0 + 1, Z - 3, 'cyan_carpet').set(X + 9, y0, Z - 4, 'birch_stairs[facing=west]')
    k.note(X + 9, y0, Z - 2, 'Sheet 44', 'Sheet 44 agrees with sheet 43. Sheet 43 agrees with sheet 1. The ground agrees with none of them.', 'Pell says to hold sheet 44 up to a mirror. Nobody is to do that again.', facing='west')
    k.set(X - 1, y0, Z + 9, 'birch_fence').set(X - 1, y0 + 1, Z + 9, 'lightning_rod[facing=south]').set(X + 2, y0, Z + 9, 'birch_stairs[facing=north]').set(X - 4, y0, Z + 9, 'birch_planks').set(X - 4, y0 + 1, Z + 9, 'lantern')
    # the hatch, the last steps and the top of the world.
    k.fill(X - 7, y0, Z + 5, X - 7, Y + 14, Z + 5, 'stripped_birch_log[axis=y]').ladder(X - 6, Z + 5, y0, Y + 14, 'east', 'stripped_birch_log[axis=y]').air(X - 6, Y + 15, Z + 5, X - 5, Y + 17, Z + 5)
    k.fill(X - 1, Y + 17, Z + 2, X + 1, Y + 19, Z + 2, 'dark_oak_planks').fill(X - 1, Y + 17, Z - 2, X + 1, Y + 19, Z - 2, 'dark_oak_planks').fill(X - 2, Y + 19, Z - 2, X + 2, Y + 19, Z + 2, 'birch_planks').air(X - 2, Y + 20, Z - 2, X + 2, Y + 24, Z + 2)
    for x, z, d in round_cells(3):
        if max(abs(x), abs(z)) == 2 and (x, z) != (0, 2):
            k.set(X + x, Y + 20, Z + z, 'birch_fence')
    k.ladder(X, Z + 3, Y + 17, Y + 19, 'south', 'dark_oak_planks').fill(X - 2, Y + 20, Z - 2, X - 2, Y + 25, Z - 2, 'birch_fence').fill(X - 1, Y + 24, Z - 2, X + 1, Y + 25, Z - 2, 'cyan_wool').set(X + 2, Y + 21, Z - 2, 'lantern').set(X + 2, Y + 21, Z + 2, 'lantern').set(X - 1, Y + 20, Z, 'daylight_detector')
    k.note(X + 1, Y + 20, Z - 1, 'From the Top', 'You can see the whole world from here. You are standing on it.', 'Please do not jump. The ink is still wet in the south.', facing='west')
    # Pins where they have been, with a red thread from one to the next. It comes back to the first one.
    been = []
    for lon, lat in ((38, 30), (76, 4), (128, 24), (-168, 40), (-112, 22), (-58, 44), (-32, 12)):
        a, b = math.radians(lon), math.radians(lat)
        way = [math.cos(b) * (math.sin(a) * east[i] + math.cos(a) * (0, 0, 1)[i]) + math.sin(b) * up[i] for i in range(3)]
        been.append(way)
        if abs(way[1]) > 0.12:
            k.line([X + way[0] * 16.6, Y + way[1] * 16.6, Z + way[2] * 16.6], [X + way[0] * 18.6, Y + way[1] * 18.6, Z + way[2] * 18.6], 'waxed_copper_block', 1).ball(X + way[0] * 20, Y + way[1] * 20, Z + way[2] * 20, 1.3, 'red_concrete')
    for p, q in zip(been, been[1:] + been[:1]):
        for i in range(60):
            v = [p[j] + (q[j] - p[j]) * i / 60 for j in range(3)]
            n = math.sqrt(sum(w * w for w in v))
            at = [round(o + w / n * 16.3) for o, w in zip((X, Y, Z), v)]
            if not k.empty(*at) and not any(w in k.get(*at) for w in ('glass', 'gold', 'ladder', 'birch')) and i % 6 < 4:
                k.set(*at, 'red_concrete')
    k.ball(X - up[0] * 17.6, Y - up[1] * 17.6, Z, 1.2, 'gold_block')

    # the field in front, with the other forty three sheets pegged out on it to see where they join.
    for x in range(51):
        for z in range(Z + 18, 71):
            d = math.hypot((x - X + 1) / 23.5, (z - Z - 30) / 16)
            if d < 0.94 + 0.05 * math.sin(math.atan2(z - Z - 30, x - X) * 7) + 0.04 * math.sin(x * 0.9 + z * 0.5):
                k.soft(x, 0, z, TURF)
    def on_paper(x, z):
        i = z - Z - 14
        return i in course and abs(x - course[i][0]) < course[i][1] + 1.6
    n = 1
    for row in range(4):
        for col in range(8):
            x, z = X - 22 + col * 6 + row % 2 * 2, Z + 24 + row * 5
            cells = [(x + i, z + j) for i in range(5) for j in range(4)]
            if any(on_paper(*q) or not k.b.get(q[0], 0, q[1]) or not k.empty(q[0], 1, q[1]) for q in cells) or (x > X + 5 and z > Z + 26):
                continue
            n += 1
            for i, (px, pz) in enumerate(cells):
                ink = drawn(-170 + (n * 61) % 340 + (px - x) * 6, 44 - (n * 29) % 88 + (pz - z) * 6)
                colour = {'stripped_warped_hyphae[axis=y]': 'cyan', 'warped_planks': 'cyan', 'dark_prismarine': 'green', 'yellow_terracotta': 'yellow', 'packed_mud': 'brown', 'brown_terracotta': 'brown', 'waxed_cut_copper': 'orange', 'red_terracotta': 'red'}.get(ink, 'light_blue')
                edge = px in (x, x + 4) or pz in (z, z + 3)
                k.set(px, 1, pz, 'stone_button[face=floor,facing=north]' if i in (0, 19) else 'white_carpet' if edge else colour + '_carpet')
    bell_tent(k, X + 15, 1, Z + 32, 4, 8, 'west')
    k.bed(X + 16, 1, Z + 33, 'east', 'white').set(X + 15, 1, Z + 30, 'barrel[facing=up]').set(X + 15, 2, Z + 30, 'lantern')
    k.set(X + 8, 1, Z + 37, 'campfire[lit=true]').fill(X + 7, 1, Z + 40, X + 9, 1, Z + 40, 'stripped_birch_log[axis=x]').fill(X + 5, 1, Z + 36, X + 5, 1, Z + 38, 'stripped_birch_log[axis=z]').set(X + 10, 1, Z + 35, 'cauldron').set(X + 12, 1, Z + 38, 'crafting_table')
    for x, z in ((-19, 21), (17, 23), (-14, 43), (6, 25), (-22, 32)):
        if k.b.get(X + x, 0, Z + z) and k.empty(X + x, 1, Z + z):
            pole(k, X + x, 1, Z + z)
    k.crates(X + 6, 1, Z + 10, 7, ('barrel[facing=up]', 'barrel[facing=west]', 'bone_block[axis=x]', 'birch_planks', 'stripped_birch_log[axis=z]'), 3).crates(X - 13, 1, Z - 5, 6, ('barrel[facing=up]', 'barrel[facing=south]', 'birch_planks', 'bone_block[axis=z]'), 2)
    for a in range(0, 360, 60):
        x, z = X + round(18.6 * math.cos(math.radians(a + 30))), Z + round(18.6 * math.sin(math.radians(a + 30)))
        k.set(x, Y - 3, z, 'lantern[hanging=true]') if k.get(x, Y - 2, z) else None
    k.scatter(1, Z + 18, 49, 69, 1, {'short_grass': 5, 'oxeye_daisy': 1, 'cornflower': 1, 'fern': 1}, 0.09, ('grass_block', 'moss_block'))
    k.scatter(1, 1, 49, Z + 18, 1, {'short_grass': 5, 'azure_bluet': 1, 'fern': 1}, 0.12, ('grass_block', 'moss_block'))
    k.loot(X - 5, 7, Z + 1, 'east', kind='barrel')
    k.note(X - 1, 7, Z + 5, 'Found at the South Pole', 'Eleven pencils. Two melons. Nine marbles. One apple, which Orla says is hers.', 'One ring with her name in it, the wrong way round. She says that one is not.', facing='north')
    k.note(round(course[20][0]) + 5, 1, Z + 38, 'Way In', 'The map is on the inside. From outside it is the wrong way round, so we have moved the office.', 'Please use sheet 44. It does not fit anywhere else.', facing='south')
    return finish(k)


def turn_over(k, top):
    """Everything drawn so far, standing on its head: what was at level 0 is at top."""
    grid, palette, known = k.b.grid, k.b.palette, {}
    new = {}
    for (x, y, z), role in grid.items():
        if role not in known:
            known[role] = role if role == 'air' else k.r(flipped(palette[role].replace('minecraft:', '').replace('civilcraft:', 'cc:')))
        if 0 <= top - y < k.b.size[1]:
            new[x, top - y, z] = known[role]
    k.b.grid = new
    return k


def prop(k, x, z, y1, axis='x', wide=3, log='stripped_birch_log[axis=y]'):
    """Two posts with braces between them, which is how the crew holds things up."""
    ax, az = (1, 0) if axis == 'x' else (0, 1)
    for w in (0, wide):
        px, pz = x + ax * w, z + az * w
        top = next((y for y in range(4, y1 + 4) if not k.empty(px, y, pz)), y1)
        k.set(px, 0, pz, SLATE).fill(px, 1, pz, px, top - 1, pz, log)
    for y in range(5, y1 - 2, 6):
        for w in range(1, wide):
            k.soft(x + ax * w, y, z + az * w, log.replace('=y', '=' + axis))
        for j in range(1, 6):
            w = 1 + (j - 1) * (wide - 1) // 5 if y // 6 % 2 else wide - 1 - (j - 1) * (wide - 1) // 5
            k.soft(x + ax * w, y + j, z + az * w, 'birch_fence')
    return k


def turned_house(c):
    k = Potter(c.build('left_turned_house', (49, 44, 51), 'a house that came through the mirror upside down with the fire still lit on what is now its ceiling. It stands on its chimney and on the spike of its turret, '
                       'the lawn is over it and the survey crew has propped it up and lives in the loft'), (3.1, 2.3))
    X, Z, T = 23, 21, 33
    WALL = {'calcite': 4, 'white_concrete': 3, 'smooth_quartz': 1}
    LOW = {'calcite': 3, 'white_concrete': 2, 'smooth_quartz': 1}
    POST, TILE = 'stripped_dark_oak_log[axis=y]', 'dark_prismarine_stairs'
    # the house as it was built, the right way up. The lawn is at 8, the rooms are at 10 and 16 and the loft is at 22.
    def over(x, z):
        """How far out a place on the lawn is. Over 1 it has fallen away."""
        a = math.atan2(z - Z - 1, x - X)
        return math.hypot((x - X) / 17.6, (z - Z - 1) / 15.2) / (1 + 0.07 * math.sin(a * 3 + 1) + 0.05 * math.sin(a * 7) + 0.03 * math.sin(a * 13 + 2))
    for x in range(49):
        for z in range(47):
            d = over(x, z)
            if d < 1:
                deep = 4.4 * (1 - d ** 2.6) + 1.3 * math.sin(x * 0.55 + 1) * math.sin(z * 0.6) + 0.6 * math.sin(z * 1.3 + x * 0.9)
                k.fill(x, max(1, round(7 - deep)), z, x, 7, z, {'dirt': 5, 'coarse_dirt': 3, 'rooted_dirt': 2, 'packed_mud': 1, 'stone': 1}).set(x, 8, z, 'moss_block')
    # The cellar. The earth round it has dropped off since.
    k.fill(X - 6, 1, Z - 7, X + 8, 7, Z + 3, {'stone_bricks': 5, 'cobblestone': 2, 'cracked_stone_bricks': 1, 'mossy_stone_bricks': 1}).air(X - 5, 3, Z - 6, X + 7, 7, Z + 2)
    def face(x0, z0, x1, z1, out, posts, low=(), high=(), shut='warped_trapdoor'):
        """One front, two storeys. posts are steps along it. low and high are its windows as (step, width, height)."""
        ax, (ox, oz) = 'x' if z0 == z1 else 'z', DIRS[out]
        def at(i, d=0):
            return (x0 + i, z0 + oz * d) if ax == 'x' else (x0 + ox * d, z0 + i)
        n = (x1 - x0) if ax == 'x' else (z1 - z0)
        k.fill(x0, 8, z0, x1, 9, z1, SLATE).fill(x0, 10, z0, x1, 14, z1, LOW).fill(x0, 15, z0, x1, 15, z1, 'stripped_dark_oak_log[axis=%s]' % ax).fill(x0, 16, z0, x1, 21, z1, WALL)
        for i in range(-1, n + 2):
            px, pz = at(i, 1)
            k.soft(px, 9, pz, SLATE).soft(px, 15, pz, 'dark_oak_slab[type=top]').soft(px, 21, pz, 'dark_oak_stairs[facing=%s,half=top]' % {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[out])
        for i in posts:
            px, pz = at(i, 1)
            k.fill(px, 8, pz, px, 21, pz, POST).set(px, 8, pz, SLATE).set(px, 9, pz, SLATE)
        for y, group in ((11, low), (17, high)):
            for i, w, h in group:
                px, pz = at(i)
                k.window(px, y, pz, out, w, h, 'glass_pane', 'dark_oak_stairs', 'dark_oak_slab[type=top]', shut)
        return at
    x0, x1, z0, z1 = X - 11, X + 11, Z - 8, Z + 6
    mid = Z - 1
    k.fill(x0, 9, z0, x1, 21, z1, 'air').fill(x0, 9, z0, x1, 9, z1, 'dark_oak_planks').fill(x0, 15, z0, x1, 15, z1, 'spruce_planks').fill(x0, 21, z0, x1, 21, z1, 'spruce_planks')
    k.fill(X - 7, 9, z1, X + 1, 21, z1 + 5, 'air').fill(X - 7, 9, z1, X + 1, 9, z1 + 5, 'dark_oak_planks').fill(X - 7, 15, z1, X + 1, 15, z1 + 5, 'spruce_planks').fill(X - 7, 21, z1, X + 1, 21, z1 + 5, 'spruce_planks')
    face(x0, z1, X - 8, z1, 'south', (0,), ((2, 1, 3),), ((2, 1, 3),))
    face(X + 2, z1, x1, z1, 'south', (4,), ((2, 1, 3),), ((2, 1, 3),))
    face(x0, z0, x1, z0, 'north', (0, 7, 15, 22), ((3, 3, 3), (11, 3, 3), (19, 3, 3)), ((3, 3, 3), (11, 3, 3), (19, 3, 3)))
    face(x0, z0, x0, z1, 'west', (0, 14), ((2, 1, 3), (12, 1, 3)), ((2, 1, 3), (12, 1, 3)))
    face(x1, z0, x1, z1, 'east', (0, 6), ((3, 3, 3),), ((3, 3, 3),))
    face(X - 7, z1 + 5, X + 1, z1 + 5, 'south', (0, 8), (), ((4, 3, 3),))
    face(X - 7, z1 + 1, X - 7, z1 + 5, 'west', (4,), ((2, 1, 3),), ((2, 1, 3),))
    face(X + 1, z1 + 1, X + 1, z1 + 5, 'east', (4,), ((2, 1, 3),), ((2, 1, 3),))
    # The turret at the corner, with a roof like a top.
    tx, tz = x1, z1
    k.drum(tx, 8, 9, tz, 4.4, SLATE).drum(tx, 10, 21, tz, 4.4, WALL).disc(tx, 9, tz, 3.4, 'dark_oak_planks').disc(tx, 15, tz, 4.4, 'dark_oak_planks').disc(tx, 21, tz, 4.4, 'dark_oak_planks').disc(tx, 15, tz, 3.4, 'spruce_planks')
    for y in (11, 17):
        for ox, oz in ((4, 0), (0, 4), (3, 3), (4, 1), (4, -1), (1, 4), (-1, 4)):
            k.fill(tx + ox, y, tz + oz, tx + ox, y + 2, tz + oz, 'glass_pane')
    for h in range(11):
        r = 5.6 * (1 - h / 11) ** 0.8 + 0.3
        k.disc(tx, 22 + h, tz, r, 'dark_prismarine' if h % 3 else 'warped_planks', inner=max(0, r - 1.6))
    k.fill(tx, 30, tz, tx, 33, tz, 'gold_block')
    roofs(k, [('x', x0, x1, mid, 7, 22, (True, True)), ('z', mid, z1 + 5, X - 3, 4, 22, (False, True))], TILE, WALL, ridge='dark_oak_slab[type=bottom]', trim='dark_oak_stairs', course=lambda u, h: 'warped_stairs' if (h - 22) % 3 == 1 else TILE)
    k.window(X - 3, 22, z1 + 5, 'south', 3, 3, 'air').window(x1, 24, mid, 'east', 3, 3, 'glass_pane', 'dark_oak_stairs').window(x0, 24, mid, 'west', 1, 3, 'glass_pane', 'dark_oak_stairs')
    # Rooms and what is nailed down in them. Doorways are tall because the crew has to step over the lintels.
    for x in (X - 3, X + 3):
        k.fill(x, 10, z0 + 1, x, 14, z1 - 1, LOW).fill(x, 16, z0 + 1, x, 20, z1 - 1, WALL)
    for x, z, y in ((X - 3, Z + 2, 10), (X + 3, Z - 4, 10), (X - 3, Z + 2, 16), (X + 3, Z + 2, 16)):
        k.air(x, y, z, x, y + 3, z + 1)
    k.fill(X + 4, 16, Z - 2, x1 - 1, 20, Z - 2, WALL).air(X + 6, 16, Z - 2, X + 7, 19, Z - 2)
    for y in (10, 16):
        k.air(X - 2, y, z1, X, y + 3, z1)
        for x, z, d in round_cells(5):
            if d < 3.3 or x < 0 and z < 0:
                k.air(tx + x, y, tz + z, tx + x, y + 4, tz + z)
    # The chimney, the fire and what else is nailed down.
    k.fill(x0 - 2, 8, mid - 1, x0, 33, mid + 1, 'bricks').fill(x0 - 2, 8, mid - 1, x0 - 2, 14, mid + 1, SLATE).fill(x0 - 3, 30, mid - 2, x0 + 1, 30, mid + 2, 'brick_stairs[facing=west,half=top]')
    for x, z in [(x0 - 3 + i, mid - 2 + j) for i in range(5) for j in range(5)]:
        if x in (x0 - 3, x0 + 1) or z in (mid - 2, mid + 2):
            k.set(x, 30, z, 'brick_slab[type=top]')
    k.fill(x0 + 1, 10, mid - 1, x0 + 1, 21, mid + 1, 'bricks').set(x0 + 1, 10, mid, 'shroomlight').set(x0 + 1, 11, mid, 'orange_stained_glass').fill(x0 + 1, 13, mid - 2, x0 + 1, 13, mid + 2, 'smooth_quartz_slab[type=top]').set(x0 + 1, 13, mid, 'bricks').set(x0 + 1, 13, mid - 1, 'bricks').set(x0 + 1, 13, mid + 1, 'bricks')
    k.fill(x0 + 1, 16, mid - 1, x0 + 1, 21, mid + 1, 'bricks').set(x0 + 1, 16, mid, 'shroomlight').set(x0 + 1, 17, mid, 'orange_stained_glass')
    def bed(x, y, z, colour, wide=2):
        k.fill(x, y, z, x + wide - 1, y, z + 2, 'white_wool').fill(x, y + 1, z + 1, x + wide - 1, y + 1, z + 2, colour + '_wool_slab[type=bottom]').fill(x, y + 1, z, x + wide - 1, y + 1, z, 'white_wool_slab[type=bottom]').fill(x, y, z - 1, x + wide - 1, y + 1, z - 1, 'dark_oak_planks')
    # Sitting room.
    k.fill(x0 + 4, 9, mid - 3, x0 + 7, 9, mid + 3, 'cyan_wool').fill(x0 + 5, 10, mid - 1, x0 + 5, 10, mid + 1, 'red_wool_stairs[facing=east]').set(x0 + 5, 10, mid - 2, 'red_wool').set(x0 + 5, 10, mid + 2, 'red_wool').set(x0 + 3, 10, mid, 'dark_oak_slab[type=top]').set(x0 + 3, 10, mid - 3, 'red_wool_stairs[facing=north]')
    k.fill(x0 + 3, 10, z0 + 1, x0 + 7, 12, z0 + 1, 'bookshelf').set(x0 + 5, 11, z0 + 1, 'air').set(x0 + 5, 12, z0 + 1, 'air').fill(x0 + 2, 10, z1 - 1, x0 + 4, 10, z1 - 1, 'dark_oak_planks').set(x0 + 5, 10, z1 - 1, 'jukebox')
    # The hall and its stair.
    k.flight(X - 2, 10, Z - 1, 'north', 6, 2, 'dark_oak_stairs', None, None)
    k.fill(X, 16, Z - 6, X, 16, Z - 1, 'dark_oak_fence').fill(X + 2, 10, z0 + 1, X + 2, 12, z0 + 1, 'dark_oak_planks').set(X + 2, 12, z0 + 1, 'white_concrete').set(X + 1, 10, z0 + 1, 'dark_oak_fence').fill(X - 5, 10, z1 + 4, X - 5, 11, z1 + 4, 'dark_oak_fence').fill(X + 2, 10, Z + 3, X + 2, 10, Z + 5, 'red_wool_stairs[facing=east]')
    # Kitchen and the breakfast table in the turret.
    k.fill(X + 4, 10, z0 + 1, x1 - 1, 10, z0 + 1, 'smooth_quartz').set(X + 6, 10, z0 + 1, 'furnace[facing=south,lit=true]').set(X + 7, 10, z0 + 1, 'smoker[facing=south,lit=true]').set(X + 9, 10, z0 + 1, 'quartz_stairs[facing=north,half=top]').fill(X + 6, 13, z0 + 1, X + 7, 14, z0 + 1, 'bricks').fill(x1 - 1, 10, z0 + 2, x1 - 1, 10, Z - 3, 'smooth_quartz').fill(x1 - 1, 12, z0 + 2, x1 - 1, 13, z0 + 3, 'bookshelf')
    k.set(tx, 10, tz, 'dark_oak_fence').disc(tx, 11, tz, 1, 'dark_oak_slab[type=bottom]').set(tx - 2, 10, tz, 'dark_oak_stairs[facing=west]').set(tx + 2, 10, tz, 'dark_oak_stairs[facing=east]').set(tx, 10, tz - 2, 'dark_oak_stairs[facing=north]').set(tx, 10, tz + 2, 'dark_oak_stairs[facing=south]').fill(X + 5, 9, Z - 1, X + 8, 9, Z + 3, 'yellow_wool')
    # Upstairs: a big bed, a small one and the bath, which is still full.
    bed(x0 + 4, 16, z0 + 2, 'red')
    k.fill(x0 + 2, 16, z0 + 1, x0 + 3, 16, z0 + 1, 'dark_oak_planks').fill(x0 + 7, 16, z0 + 1, x0 + 7, 18, z0 + 2, 'dark_oak_planks').fill(x0 + 3, 15, mid - 2, x0 + 7, 15, mid + 2, 'red_wool').fill(x0 + 5, 16, z1 - 1, x0 + 6, 16, z1 - 1, 'dark_oak_slab[type=top]').set(x0 + 5, 16, z1 - 2, 'dark_oak_stairs[facing=north]')
    k.fill(X + 4, 15, z0 + 1, x1 - 1, 15, Z - 3, 'smooth_quartz').fill(x1 - 3, 16, z0 + 1, x1 - 1, 16, z0 + 4, 'smooth_quartz').fill(x1 - 2, 16, z0 + 2, x1 - 2, 16, z0 + 3, 'light_blue_stained_glass').set(x1 - 2, 17, z0 + 1, 'waxed_cut_copper_stairs[facing=north]').set(X + 5, 16, z0 + 1, 'quartz_stairs[facing=north]').fill(X + 4, 16, Z - 4, X + 4, 16, Z - 3, 'smooth_quartz_slab[type=top]').set(X + 4, 18, Z - 4, 'light_blue_stained_glass')
    bed(X + 5, 16, Z, 'cyan', 1)
    k.fill(X + 7, 16, Z - 1, X + 8, 18, Z - 1, 'bookshelf').set(tx, 16, tz + 2, 'dark_oak_slab[type=top]').set(tx - 1, 16, tz + 2, 'dark_oak_slab[type=top]').set(tx, 16, tz + 1, 'dark_oak_stairs[facing=north]').fill(X + 6, 15, Z + 2, X + 8, 15, Z + 4, 'yellow_wool')
    for x, y, z in ((x0 + 6, 14, mid), (X + 8, 14, Z), (X - 3, 14, z1 + 2), (X + 1, 20, Z + 1), (x0 + 5, 20, mid + 2), (X - 4, 20, z1 + 3), (X + 8, 20, Z + 2)):
        k.fill(x, y - 1, z, x, y, z, 'iron_chain[axis=y]').set(x, y - 2, z, 'dark_oak_fence')
        for ox, oz in DIRS.values():
            k.set(x + ox, y - 2, z + oz, 'dark_oak_fence').set(x + ox, y - 3, z + oz, 'lantern[hanging=true]')
    # The front of the house: a porch, the door, two small windows and a letter box.
    k.fill(X - 8, 9, z1 + 6, X + 2, 9, z1 + 8, 'birch_planks').fill(X - 5, 8, z1 + 9, X - 1, 8, z1 + 9, 'birch_planks').fill(X - 5, 9, z1 + 9, X - 1, 9, z1 + 9, 'birch_stairs[facing=north]').fill(X - 9, 14, z1 + 6, X + 3, 14, z1 + 9, 'dark_prismarine_slab[type=bottom]').fill(X - 8, 14, z1 + 6, X + 2, 14, z1 + 8, 'birch_planks')
    for x in (X - 8, X - 6, X, X + 2):
        k.fill(x, 10, z1 + 8, x, 13, z1 + 8, 'stripped_birch_log[axis=y]')
    k.fill(X - 7, 10, z1 + 8, X - 7, 10, z1 + 8, 'birch_fence').set(X + 1, 10, z1 + 8, 'birch_fence').fill(X - 8, 10, z1 + 7, X - 8, 10, z1 + 6, 'birch_fence').fill(X + 2, 10, z1 + 7, X + 2, 10, z1 + 6, 'birch_fence')
    k.fill(X - 5, 10, z1 + 5, X - 1, 13, z1 + 5, 'dark_oak_planks').air(X - 4, 10, z1 + 5, X - 2, 12, z1 + 5).fill(X - 7, 10, z1 + 6, X - 5, 12, z1 + 6, 'warped_planks').set(X - 7, 11, z1 + 6, 'gold_block').set(X - 6, 12, z1 + 6, 'glass')
    k.set(X - 6, 11, z1 + 5, 'glass_pane').set(X - 6, 12, z1 + 5, 'glass_pane').set(X, 11, z1 + 5, 'glass_pane').set(X, 12, z1 + 5, 'glass_pane')
    # The garden, with everything in it that has roots.
    for x in range(49):
        for z in range(47):
            d = over(x, z)
            if 0.84 < d < 0.93 and k.empty(x, 9, z) and abs(x - X + 3) > 1 and any(over(x + ox, z + oz) >= 0.93 for ox, oz in DIRS.values()):
                k.set(x, 9, z, 'birch_fence')
    for i in range(z1 + 10, Z + 16):
        k.set(X - 3 + (i % 2), 8, i, CHART) if k.b.get(X - 3, 8, i) else None
    k.fill(X - 1, 9, Z + 14, X - 1, 10, Z + 14, 'birch_fence').set(X - 1, 11, Z + 14, 'barrel[facing=south]')
    for x, z in ((x0 - 1, Z - 5), (x0 - 1, Z + 3), (X + 4, z0 - 2), (X - 5, z0 - 2), (x1 + 2, Z - 4), (x1 + 2, Z - 2), (X + 4, z1 + 2), (X + 6, z1 + 2), (X - 9, z1 + 2)):
        k.ball(x, 9.4, z, 1.3, 'flowering_azalea_leaves[persistent=true]') if (x + z) % 2 else k.ball(x, 9.4, z, 1.3, 'azalea_leaves[persistent=true]')
    k.tree(X - 14, 9, Z + 7, 12, 'birch_log', 'birch_leaves', 4).tree(X + 13, 9, Z - 8, 10, 'birch_log', 'birch_leaves', 3).tree(X - 13, 9, Z - 7, 7, 'birch_log', 'birch_leaves', 3).tree(X + 5, 9, Z + 13, 6, 'birch_log', 'birch_leaves', 2)
    # Their dog had a house as well.
    k.fill(X + 8, 9, Z + 11, X + 10, 10, Z + 13, 'birch_planks').air(X + 9, 9, Z + 12, X + 9, 10, Z + 13).fill(X + 7, 11, Z + 11, X + 7, 11, Z + 13, 'warped_stairs[facing=east]').fill(X + 11, 11, Z + 11, X + 11, 11, Z + 13, 'warped_stairs[facing=west]').fill(X + 8, 11, Z + 11, X + 10, 11, Z + 13, 'birch_planks').fill(X + 8, 12, Z + 11, X + 8, 12, Z + 13, 'warped_stairs[facing=east]').fill(X + 10, 12, Z + 11, X + 10, 12, Z + 13, 'warped_stairs[facing=west]').fill(X + 9, 12, Z + 11, X + 9, 12, Z + 13, 'birch_planks').fill(X + 9, 13, Z + 11, X + 9, 13, Z + 13, 'warped_slab[type=bottom]')
    # The cellar keeps its racks. The bottles are all still in them.
    for x in (X - 3, X, X + 3):
        k.fill(x, 3, Z - 6, x + 1, 5, Z - 6, 'barrel[facing=south]')
    k.fill(X + 7, 3, Z - 4, X + 7, 4, Z + 1, 'dark_oak_planks').fill(X + 7, 5, Z - 4, X + 7, 5, Z + 1, 'dark_oak_slab[type=bottom]').fill(X + 1, 3, Z + 1, X + 3, 4, Z + 2, 'waxed_copper_block').fill(X + 2, 5, Z + 1, X + 2, 7, Z + 1, 'waxed_copper_block')
    turn_over(k, T)

    # from here on up is up. The ground under it, with the holes the chimney and the spike have made.
    for x in range(49):
        for z in range(51):
            a, d = math.atan2(z - Z - 3, x - X), math.hypot((x - X) / 23.5, (z - Z - 3) / 23)
            if d < 0.93 + 0.05 * math.sin(a * 5) + 0.03 * math.sin(a * 11 + 2):
                k.set(x, 0, z, {'coarse_dirt': 3, 'podzol': 2, 'grass_block': 2} if over(x, z) < 0.9 else TURF)
    for cx, cz, r in ((x0 - 1, mid, 4.4), (tx, tz, 3.4)):
        for x, z, d in round_cells(r):
            h = round(2.3 * math.sin(min(1, d / r) * math.pi) ** 1.5 + 0.2 * math.sin(x * 3 + z))
            if h > 0:
                for y in range(1, h + 1):
                    k.soft(cx + x, y, cz + z, {'coarse_dirt': 3, 'packed_mud': 2, 'rooted_dirt': 1})
    # what the crew has put in. Stairs to the window of the front gable and a floor in the loft.
    for i in range(8):
        z = z1 + 13 - i
        k.fill(X - 4, 1 + i, z, X - 2, 1 + i, z, 'birch_stairs[facing=north]').air(X - 4, 2 + i, z, X - 2, 5 + i, z)
        for x in (X - 5, X - 1):
            k.set(x, 1 + i, z, 'stripped_birch_log[axis=z]').set(x, 2 + i, z, 'birch_fence')
            if i % 3 == 2:
                k.fill(x, 1, z, x, i, z, 'stripped_birch_log[axis=y]')
    k.fill(X - 4, 8, z1 + 5, X - 2, 8, z1 + 6, 'birch_planks').air(X - 4, 9, z1 + 5, X - 2, 11, z1 + 6)
    for x in range(x0 + 1, x1):
        for z in range(mid - 3, z1 + 5):
            inside = abs(z - mid) <= 3 or abs(x - X + 3) <= 1
            if inside and k.empty(x, 8, z) and not (X + 5 < x < x1 and abs(z - mid) < 3):
                k.set(x, 8, z, 'birch_planks' if (x + z) % 5 else 'spruce_planks')
    for z in range(mid - 2, mid + 3):
        k.set(X + 5, 9, z, 'birch_fence')
    # What was not nailed down is in the point of the roof.
    for x in range(X + 6, x1):
        for z in range(mid - 2, mid + 3):
            for y in range(5, 8):
                if k.empty(x, y, z) and not k.empty(x, y - 1, z) and (y < 7 or (x * 7 + z * 3 + y) % 5 > 1):
                    k.set(x, y, z, ('bookshelf', 'spruce_planks', 'red_wool', 'composter', 'white_wool', 'decorated_pot', 'barrel[facing=up]', 'cyan_wool', 'dark_oak_stairs[facing=west]', 'jukebox', 'spruce_trapdoor[facing=north,half=top]')[(x * 3 + z * 5 + y) % 11])
    for i, z in enumerate((mid - 3, mid + 3)):
        for x in (x0 + 5, x0 + 8):
            k.bed(x, 9, z, 'east', ('cyan', 'white')[i])
        k.set(x0 + 7, 9, z, 'barrel[facing=up]').set(x0 + 7, 10, z, 'lantern')
    k.table(X + 1, 9, mid - 1, 2, 2, 'birch', chairs='birch_stairs').set(X + 1, 10, mid - 1, 'white_candle[candles=3,lit=true]').set(X + 2, 10, mid, 'cyan_carpet').set(X + 4, 9, mid - 3, 'crafting_table').set(X + 4, 9, mid + 3, 'cartography_table').set(X - 5, 9, mid + 3, 'barrel[facing=east]').set(X - 5, 10, mid + 3, 'decorated_pot')
    k.set(X - 1, 9, mid + 4, 'lantern') if k.empty(X - 1, 9, mid + 4) and not k.empty(X - 1, 8, mid + 4) else None
    # Ladders from room to room, each through the hole that was there for something else.
    hatch = x0 + 2
    k.ladder(hatch, mid, 9, 12, 'east', 'stripped_birch_log[axis=y]')
    k.ladder(X - 2, Z - 3, 13, 18, 'east', 'stripped_birch_log[axis=y]').fill(X - 1, 18, Z - 4, X - 1, 18, Z - 2, 'birch_planks').fill(X - 2, 18, Z - 2, X - 2, 18, Z - 2, 'birch_planks')
    k.air(X + 4, 24, Z, X + 4, 25, Z).ladder(X + 4, Z, 19, 25, 'east', 'stripped_birch_log[axis=y]')
    k.air(X - 5, 31, Z - 2, X - 5, 36, Z - 2).ladder(X - 5, Z - 2, 26, 32, 'east', 'stone_bricks')
    for x, z, y in ((X - 3, Z + 2, 19), (X + 3, Z - 4, 19), (X - 3, Z + 2, 13), (X + 3, Z + 2, 13)):
        for side in (-1, 1):
            k.set(x + side, y, z, 'birch_slab[type=bottom]').set(x + side, y, z + 1, 'birch_slab[type=bottom]')
    for x, z in ((X + 6, Z - 2), (X + 7, Z - 2)):
        k.set(x, 13, z - 1, 'birch_slab[type=bottom]').set(x, 13, z + 1, 'birch_slab[type=bottom]')
    # The front door hangs open. There is a rail along the ceiling of the porch now.
    k.fill(X - 4, 19, z1 + 4, X - 2, 19, z1 + 4, 'birch_planks').fill(X - 4, 19, z1 + 3, X - 2, 19, z1 + 3, 'birch_slab[type=bottom]')
    for x in range(X - 8, X + 3):
        k.soft(x, 20, z1 + 8, 'birch_fence')
    for z in (z1 + 6, z1 + 7):
        k.soft(X - 8, 20, z, 'birch_fence').soft(X + 2, 20, z, 'birch_fence')
    k.set(X + 1, 20, z1 + 6, 'birch_stairs[facing=north]').set(X, 20, z1 + 6, 'birch_planks').set(X, 21, z1 + 6, 'lantern')
    # Things that came down when it went over. Nobody has tidied them.
    fallen = ('dark_oak_stairs[facing=west]', 'decorated_pot', 'white_carpet', 'spruce_planks', 'bookshelf', 'red_carpet', 'flower_pot', 'dark_oak_stairs[facing=north]', 'white_candle[candles=2,lit=false]', 'cyan_carpet', 'white_wool')
    spots = ((x0 + 7, 13, Z + 4), (x0 + 6, 13, z0 + 2), (x0 + 4, 13, Z + 3), (X - 1, 13, Z + 5), (X + 1, 13, Z - 5), (X + 6, 13, Z + 4), (X + 9, 13, Z + 1), (X + 9, 13, Z - 5), (X + 5, 13, Z - 5), (tx, 13, tz + 2), (X - 5, 13, z1 + 3), (X - 1, 13, z1 + 4),
             (x0 + 3, 19, z0 + 3), (x0 + 6, 19, z0 + 2), (x0 + 7, 19, Z + 5), (x0 + 3, 19, Z + 4), (X + 1, 19, Z + 5), (X + 2, 19, Z + 2), (X + 5, 19, Z - 6), (X + 8, 19, Z - 5), (X + 9, 19, Z + 3), (tx - 1, 19, tz + 2), (X - 5, 19, z1 + 4), (X - 1, 19, z1 + 3), (X + 6, 19, Z + 4))
    for i, at in enumerate(spots):
        k.soft(*at, fallen[(i * 4) % len(fallen)])
    for x, y, z in ((x0 + 3, 13, z0 + 1), (X + 2, 13, z0 + 1), (X + 9, 13, Z - 1), (x0 + 2, 19, Z + 5), (X + 2, 19, z0 + 2), (X + 5, 19, Z + 5), (X - 6, 19, z1 + 2)):
        k.soft(x, y, z, 'birch_planks').soft(x, y + 1, z, 'lantern')
    # The cellar is the top floor now.
    for x, y, z in ((X - 4, 26, Z + 1), (X + 6, 26, Z - 5), (X + 1, 26, Z - 5)):
        k.set(x, y, z, 'birch_planks').set(x, y + 1, z, 'lantern')
    k.table(X - 1, 26, Z - 2, 3, 2, 'birch', chairs='birch_stairs').set(X - 1, 27, Z - 2, 'white_candle[candles=3,lit=true]').set(X + 1, 27, Z - 1, 'white_carpet').set(X + 6, 26, Z + 1, 'barrel[facing=up]').set(X + 5, 26, Z + 1, 'barrel[facing=north]').loot(X + 6, 26, Z - 1, 'west', kind='barrel')
    # on top of everything: the roof of the cellar, roots, the first new grass and the well, which sticks up like a chimney.
    top = lambda x, z: next((y for y in range(36, 20, -1) if not k.empty(x, y, z)), None)  # noqa: E731
    for x in range(49):
        for z in range(47):
            y = top(x, z) if over(x, z) < 1 else None
            if y and y > 25 and k.get(x, y, z).split('[')[0] in ('dirt', 'coarse_dirt', 'rooted_dirt', 'packed_mud'):
                if math.sin(x * 0.45 + 2) + math.sin(z * 0.5 + x * 0.2) > 0.35:
                    k.set(x, y, z, 'grass_block')
                    if (x * 5 + z * 11) % 6 == 0:
                        k.set(x, y + 1, z, ('short_grass', 'oxeye_daisy', 'short_grass', 'fern', 'cornflower')[(x + z) % 5])
    for tx2, tz2, n in ((X - 14, Z + 7, 5), (X + 13, Z - 8, 5), (X - 13, Z - 7, 4), (X + 5, Z + 13, 4)):
        base = top(tx2, tz2) or 26
        k.fill(tx2, base, tz2, tx2, base + 2, tz2, 'mangrove_roots')
        for i in range(n):
            a = i * 6.283 / n + tx2
            k.line((tx2, base, tz2), (tx2 + 3 * math.cos(a), base + 2 + i % 3, tz2 + 3 * math.sin(a)), 'mangrove_roots', 1)
    wx, wz = X + 11, Z + 5
    k.drum(wx, 25, 39, wz, 2.3, {'cobblestone': 4, 'mossy_cobblestone': 2, 'stone_bricks': 1}, 'air')
    k.disc(wx, 39, wz, 3.3, 'birch_planks').disc(wx, 38, wz, 3.3, 'cobblestone')
    for x, z, d in round_cells(3.4, 2.7):
        k.soft(wx + x, 40, wz + z, 'birch_fence')
    k.set(wx - 3, 40, wz, 'air').fill(wx - 3, 38, wz, wx - 3, 39, wz, 'air')
    k.ladder(wx - 3, wz, top(wx - 3, wz) + 1, 39, 'west', 'cobblestone')
    k.fill(wx + 2, 40, wz + 2, wx + 2, 43, wz + 2, 'birch_fence').fill(wx, 42, wz + 2, wx + 1, 43, wz + 2, 'cyan_wool').set(wx + 2, 40, wz - 2, 'birch_planks').set(wx + 2, 41, wz - 2, 'lantern').set(wx, 40, wz - 1, 'birch_stairs[facing=south]')
    k.note(wx + 1, 40, wz, 'From the Well', 'You can see where the house used to stand from here. It is the hole in the sky.', 'We have asked the owners to come down. They said the same to us.', facing='west')
    # A chest that somebody buried in the garden. It is not buried now.
    cx, cz = X + 11, Z - 4
    cy = top(cx, cz)
    k.fill(cx - 1, cy - 1, cz - 1, cx + 1, cy, cz + 1, 'coarse_dirt').set(cx, cy + 1, cz, 'air').loot(cx, cy + 1, cz, 'west').set(cx + 1, cy + 1, cz, 'coarse_dirt').set(cx, cy + 1, cz - 1, 'rooted_dirt').set(cx, cy + 1, cz + 1, 'coarse_dirt')
    k.bench(X - 2, 33, Z - 5, 'south', 3, 'birch_stairs').set(X + 1, 33, Z - 5, 'barrel[facing=up]').set(X + 1, 34, Z - 5, 'lantern').set(X + 5, 33, Z, 'birch_fence').set(X + 5, 34, Z, 'lightning_rod[facing=south]').set(X - 3, 33, Z - 1, 'lantern')
    # Props, a swing that works and the camp under it all.
    for x, z, axis in ((X - 16, Z, 'z'), (X + 15, Z - 5, 'z'), (X - 7, Z - 12, 'x'), (X + 4, Z - 12, 'x'), (X + 14, Z + 3, 'z')):
        prop(k, x, z, 24, axis, 3)
    for x, z in ((x0 + 5, mid - 5), (x0 + 13, mid - 5), (x0 + 5, mid + 5), (X + 5, mid + 5), (X + 7, mid - 5)):
        y = next(v for v in range(3, 14) if not k.empty(x, v, z))
        k.fill(x, 1, z, x, y - 1, z, 'stripped_dark_oak_log[axis=y]').set(x, 0, z, SLATE)
    sx, sz = X - 14, Z + 7
    k.fill(sx, 13, sz + 1, sx, 13, sz + 4, 'birch_log[axis=z]')
    for z in (sz + 2, sz + 4):
        k.fill(sx, 3, z, sx, 12, z, 'iron_chain[axis=y]')
    k.fill(sx, 2, sz + 2, sx, 2, sz + 4, 'birch_slab[type=bottom]')
    k.note(X - 6, 1, z1 + 13, 'On the Door', 'IF YOU CAN READ THIS you are the wrong way up.', 'Loft: beds. First floor: mind the bath. Ground floor: is not. Cellar: best view.', facing='south')
    k.note(X + 4, 9, mid, 'Inspection', 'Damp in the cellar. The cellar is on top now, so the damp is not where it was.', 'The bath is still full. We do not walk under the bath.', 'Somebody still goes about in the kitchen at night. We only have the ceiling of it.', facing='west')
    k.set(X + 8, 1, z1 + 14, 'campfire[lit=true]').fill(X + 7, 1, z1 + 17, X + 9, 1, z1 + 17, 'stripped_birch_log[axis=x]').fill(X + 11, 1, z1 + 13, X + 11, 1, z1 + 15, 'stripped_birch_log[axis=z]').set(X + 6, 1, z1 + 12, 'cauldron')
    k.crates(X - 12, 1, z1 + 9, 6, ('barrel[facing=up]', 'barrel[facing=west]', 'birch_planks', 'stripped_birch_log[axis=x]'), 2)
    for x, z in ((X - 14, Z - 14), (X + 17, Z + 12), (X + 3, Z + 24)):
        if k.b.get(x, 0, z) and k.empty(x, 1, z):
            pole(k, x, 1, z)
    for x, z in ((X - 4, Z + 9), (X + 3, Z + 2), (X - 8, Z - 12), (X + 12, Z - 12), (X + 2, Z + 10), (X - 13, Z - 3), (X + 16, Z), (X + 7, Z + 14)):
        if k.b.get(x, 0, z) and k.empty(x, 1, z):
            k.set(x, 1, z, 'dark_prismarine_slab[type=bottom]')
    k.scatter(1, 1, 48, 50, 1, {'short_grass': 5, 'fern': 2, 'oxeye_daisy': 1, 'dead_bush': 1}, 0.1, ('grass_block', 'moss_block', 'podzol'))
    return finish(k)


# The sole of a left boot from the back of the heel to the toe: step, how far it reaches to the inside of the foot and how far to the outside.
SOLE = ((0, 1.5, 1.5), (1, 3.2, 3.2), (3, 4.5, 4.5), (6, 4.9, 4.9), (10, 4.3, 4.7), (13, 3.9, 4.9), (17, 4.7, 5.9), (21, 5.7, 6.7), (24, 5.7, 6.3), (27, 5.1, 4.5), (29, 3.8, 1.8), (30, 2.6, -0.4))
# How high the leather stands over it.
UPPER = ((0, 10), (1, 12), (4, 14), (12, 15), (15, 13), (18, 10), (21, 7.8), (24, 6.4), (27, 5.8), (29, 4.6), (30, 3.4))


def along(table, u):
    """The values of a table at a step between its lines."""
    for a, b in zip(table, table[1:]):
        if a[0] <= u <= b[0]:
            t = (u - a[0]) / (b[0] - a[0])
            return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]
    return None


def circle(c):
    k = Potter(c.build('left_circle', (67, 38, 67), 'the map crew followed compasses that pointed both ways and walked this ring until they stopped. The prints they were following are all of a left foot, and in the middle of them is the boot. '
                       'From the top of it anybody can see that it is a circle'), (2.8, 2.1))
    X, Z, x0 = 33, 33, 18
    LEATHER = {'stripped_warped_hyphae[axis=y]': 6, 'warped_planks': 1}
    CAP, SOLEC, LACE, HOOK = 'warped_planks', {'brown_terracotta': 3, 'dark_oak_planks': 2}, 'yellow_terracotta', 'waxed_copper_block'
    # the ground: four prints, each as long as the boot, with rain in them and the mud they pushed up round them.
    prints = {}
    for x in range(67):
        for z in range(67):
            for dx, dz in ((x - X, z - Z), (z - Z, X - x), (X - x, Z - z), (Z - z, x - X)):
                u, w = dx + 15, dz - 23
                line = along(SOLE, max(0, min(30, u)))
                deep = min(line[0] - w, line[1] + w) - max(-u, u - 30, 0) * 1.4
                prints[x, z] = max(prints.get((x, z), -9), min(deep, 0.4) if 10 < u < 15 else deep)
    for x in range(67):
        for z in range(67):
            dx, dz = x - X, z - Z
            d, a = math.hypot(dx, dz), math.atan2(dz, dx)
            if d > 31.4 + 1.2 * math.sin(a * 6 + 1) + 0.9 * math.sin(a * 11):
                continue
            deep = prints.get((x, z), -9)
            track = abs(d - 17.2 - 0.6 * math.sin(a * 5)) < 1.7
            k.set(x, 0, z, 'water' if deep > 1.6 else 'mud' if deep > 0 else {'packed_mud': 3, 'coarse_dirt': 2} if track else TURF)
            if -2.2 < deep <= 0 and not track:
                k.set(x, 1, z, {'packed_mud': 3, 'mud': 1, 'coarse_dirt': 2})
                if -1.3 < deep <= -0.4 and math.sin(x * 1.1 + z * 0.7) > 0.2:
                    k.set(x, 2, z, {'packed_mud': 2, 'coarse_dirt': 1})
    # the boot. First the sole, then the leather as one solid that is scooped out.
    plate = lambda u: 3 if u <= 11 else 2 if u <= 14 else 1  # noqa: E731
    gape = lambda u: max(0, (u - 19.5)) * 0.42  # noqa: E731
    for u in range(-1, 32):
        line = along(SOLE, max(0, min(30, u)))
        for w in range(-8, 8):
            deep = min(line[0] - w, line[1] + w) - (1.4 if u in (-1, 31) else 0)
            x, z, p = x0 + u, Z + w, plate(u)
            if deep > -0.9 and 0 <= u <= 30:
                k.fill(x, p, z, x, p + 1, z, SOLEC)
                if deep <= 0.1:
                    k.set(x, p + 1, z, 'bone_block[axis=y]' if (u + w) % 2 else 'stripped_birch_log[axis=x]')
            if deep > -0.9 and 0 <= u <= 9:
                for y in range(0, 3):
                    k.set(x, y, z, 'dark_oak_planks' if y != 1 else 'yellow_terracotta')
            elif deep > -0.5 and 9 < u < 15:
                k.fill(x, 0, z, x, p - 1, z, {'packed_mud': 2, 'coarse_dirt': 1})
    def solid(u, y, w):
        if 0 <= u <= 30:
            (a, b), (h,) = along(SOLE, u), along(UPPER, u)
            base, mid, half = plate(u) + 2 + gape(u), (a - b) / 2, max(0.6, (a + b) / 2)
            if y >= base - 0.5 and ((abs(w - mid) / half) ** 2.6 + (max(0, y - base) / h) ** 2.2) <= 1:
                return True
        if 7 <= y <= 25:
            more = max(0, y - 19) * 0.16
            return ((u - 7.5 + (y - 8) * 0.05) / (7.2 + more)) ** 2 + (w / (5.3 + more)) ** 2 <= 1
        return False
    body = {(u, y, w) for u in range(-3, 32) for y in range(2, 27) for w in range(-9, 10) if solid(u, y, w)}
    near = [(i, j, m) for i in (-1, 0, 1) for j in (-1, 0, 1) for m in (-1, 0, 1)]
    for u, y, w in body:
        skin = any((u + i, y + j, w + m) not in body for i, j, m in near)
        line = along(SOLE, max(0, min(30, u)))
        floor = 0 < u < 20 and y <= plate(u) + 3 and min(line[0] - w, line[1] + w) > 1.7
        if not skin or floor or (y - plate(u) - 2 - gape(u) < 1.5 and u >= 20 and all((u + i, y, w + m) in body or i > 0 for i, j, m in near)):
            k.set(x0 + u, y, Z + w, 'air')
            continue
        front = u > 24.5 + 0.35 * abs(w)
        back = y < 12 and u < 4.6 - (y - 5) * 0.2
        edge = abs(u - 24.6 - 0.35 * abs(w)) < 0.55 or y < 13 and abs(u - 4.9 + (y - 5) * 0.2) < 0.5
        tongue = abs(w) < 2.2 and u > 9 and y > 9 and not front
        k.set(x0 + u, y, Z + w, ('bone_block[axis=y]' if (u + y + w) % 2 else LEATHER) if edge else CAP if front or back else 'cyan_wool' if tongue else LEATHER)
    # the laces. front is the line up the middle of the boot from the toe to the top, cell by cell, and lay() puts something on the leather beside it.
    top = lambda u, w: max((y for y in range(2, 27) if (u, y, w) in body), default=None)  # noqa: E731
    out = lambda y, w: max((u for u in range(-3, 32) if (u, y, w) in body), default=None)  # noqa: E731
    front, u = [], 21
    while u > 13 and top(u, 0) < 19:
        front += [(u, y, 'up') for y in range((front[-1][1] if front else top(u, 0)) + 1, top(u, 0) + 1)] + [(u, top(u, 0) + 1, 'up')]
        u -= 1
    last = front[-1][1]
    front += [(out(y, 0) + 1, y, 'out') for y in range(last + 1, 23)]
    def lay(i, w, block, proud=0):
        u, y, how = front[max(0, min(len(front) - 1, round(i)))]
        w = round(w)
        for _ in range(6):
            if how == 'out' and (u - 1, y, w) not in body or how == 'up' and (u, y - 1, w) not in body:
                u, y = (u - 1, y) if how == 'out' else (u, y - 1)
        if (u, y, w) not in body:
            k.set(x0 + u + (proud if how == 'out' else 0), y + (proud if how == 'up' else 0), Z + w, block)
        return u, y
    rows = [1 + i * (len(front) - 6) / 4 for i in range(5)]
    for i, j in zip(rows, rows[1:]):
        for side in (-1, 1):
            for t in range(25):
                lay(i + (j - i) * t / 24, side * (3 - 6 * t / 24), LACE)
    for i in rows:
        for side in (-1, 1):
            u, y = lay(i, 3 * side, HOOK)
            k.set(x0 + u, y, Z + 4 * side, HOOK) if (u, y, 4 * side) not in body else None
    # A bow at the top with its ends hanging down.
    bu = out(21, 0) + 2
    k.fill(x0 + bu, 20, Z - 1, x0 + bu, 22, Z + 1, LACE).set(x0 + bu + 1, 21, Z, LACE)
    for side in (-1, 1):
        for a in range(0, 360, 6):
            w, y = 4.4 + 3.5 * math.cos(math.radians(a)), 21.2 + 2.3 * math.sin(math.radians(a))
            for d in (0, 1):
                k.set(x0 + bu - d - max(0, round((w - 4) * 0.45)), y, Z + side * w, LACE)
        for t in range(20):
            w, y = side * (2 + 3.4 * t / 19), 19.6 - 5.2 * t / 19
            u = out(round(y), round(w))
            k.set(x0 + u + 1, y, Z + w, LACE if t < 16 else HOOK)
    # The top is lined with fleece, rolled over, and there is a strap behind to pull it on by.
    for u in range(-6, 20):
        for w in range(-10, 11):
            for y in range(23, 29):
                q = math.sqrt(((u - 6.6) / 8.2) ** 2 + (w / 6.3) ** 2)
                if ((q - 1) * 7) ** 2 + ((y - 25.6) * 0.95) ** 2 < 3.1:
                    k.set(x0 + u, y, Z + w, {'white_wool': 5, 'bone_block[axis=y]': 1})
                elif y >= 24 and q < 1:
                    k.set(x0 + u, y, Z + w, 'air')
                elif y == 23 and q < 0.95:
                    k.set(x0 + u, y, Z + w, 'birch_planks')
    for a in range(0, 360, 6):
        for w in (-1, 0, 1):
            k.set(x0 - 1.4 + 2.2 * math.cos(math.radians(a)), 27.5 + 3.6 * math.sin(math.radians(a)), Z + w, 'brown_terracotta' if w else 'yellow_terracotta')
    # the mouth. The sole has come away at the toe and the nails show.
    for u, w in ((29, 0), (30, 2), (28, 4), (26, 5), (24, 6), (28, -1), (26, -3), (24, -5)):
        y = next((v for v in range(4, 12) if not k.empty(x0 + u, v, Z + w)), None)
        if y and y > 4:
            k.set(x0 + u, y - 1, Z + w, 'pointed_dripstone[thickness=tip,vertical_direction=down]')
    for u, w in ((27, 5), (25, 5), (23, 5), (27, -3), (25, -4), (23, -5)):
        k.soft(x0 + u, 3, Z + w, 'lightning_rod[facing=up]')
    for w in range(-1, 5):
        k.set(x0 + 31, 1, Z + w, 'dark_oak_planks').set(x0 + 31, 2, Z + w, 'dark_oak_stairs[facing=west]').set(x0 + 32, 1, Z + w, 'dark_oak_stairs[facing=west]')
    # inside: a room in the foot, a store in the heel and a stair up the back of the leg.
    for y in (11, 17):
        for u in range(0, 13):
            for w in range(-6, 7):
                if k.empty(x0 + u, y, Z + w) and (u, y, w) in body:
                    k.set(x0 + u, y, Z + w, 'birch_planks' if u < 12 else 'stripped_birch_log[axis=z]')
        for w in range(-4, 5):
            k.soft(x0 + 12, y + 1, Z + w, 'birch_fence') if y == 11 and (12, y + 1, w) in body else None
    winding(k, x0 + 3, Z, 5, 23, 'birch', 'stripped_birch_log[axis=y]')
    # The living room: a stove with its pipe through the leather, a table, a bench and the washing. They only ever wash the one kind of sock.
    k.stove(x0 + 19, 3, Z - 4, 'south').set(x0 + 18, 3, Z - 4, 'cauldron').set(x0 + 20, 3, Z - 4, 'barrel[facing=up]')
    for y in range(4, 15):
        k.set(x0 + 19, y, Z - 4, 'polished_blackstone_wall')
    k.set(x0 + 19, 15, Z - 4, 'polished_blackstone_slab[type=bottom]')
    k.table(x0 + 17, 3, Z + 1, 3, 2, 'birch').set(x0 + 17, 4, Z + 1, 'white_candle[candles=3,lit=true]').set(x0 + 19, 4, Z + 2, 'flower_pot').set(x0 + 18, 4, Z + 2, 'white_carpet').set(x0 + 16, 3, Z + 1, 'birch_stairs[facing=west]').set(x0 + 20, 3, Z + 2, 'birch_stairs[facing=east]').set(x0 + 18, 3, Z + 3, 'birch_stairs[facing=south]')
    for x, z in ((x0 + 22, Z + 3), (x0 + 15, Z - 3)):
        y = next((v for v in range(5, 18) if not k.empty(x, v, z)), None)
        if y:
            k.fill(x, y - 2, z, x, y - 1, z, 'iron_chain[axis=y]').set(x, y - 3, z, 'lantern[hanging=true]')
    for z in range(Z - 5, Z + 6):
        if k.empty(x0 + 15, 8, z):
            k.set(x0 + 15, 8, z, 'iron_chain[axis=z]')
            if z % 2 and abs(z - Z) < 4:
                k.set(x0 + 15, 7, z, ('cyan_wool', 'white_wool', 'orange_wool')[z // 2 % 3])
    k.crates(x0 + 6, 5, Z - 4, 5, ('barrel[facing=up]', 'barrel[facing=south]', 'spruce_planks', 'composter'), 2).set(x0 + 9, 5, Z + 3, 'crafting_table').set(x0 + 7, 5, Z + 3, 'barrel[facing=up]').set(x0 + 7, 6, Z + 3, 'lantern').loot(x0 + 9, 5, Z - 3, 'south', kind='barrel')
    k.set(x0 + 24, 3, Z + 1, 'brown_carpet').set(x0 + 24, 3, Z, 'brown_carpet').set(x0 + 24, 3, Z + 2, 'brown_carpet').set(x0 + 22, 3, Z - 4, 'lantern')
    # Up the leg: two bunks, then a desk, each with a round window on both sides.
    k.bed(x0 + 8, 12, Z + 3, 'east', 'cyan').bed(x0 + 8, 12, Z - 3, 'east', 'white').set(x0 + 7, 12, Z + 3, 'barrel[facing=up]').set(x0 + 7, 12, Z - 3, 'birch_planks').set(x0 + 7, 13, Z - 3, 'lantern').set(x0 + 10, 12, Z, 'birch_slab[type=top]').set(x0 + 10, 13, Z, 'white_candle[candles=2,lit=true]').set(x0 + 7, 13, Z + 3, 'decorated_pot')
    k.fill(x0 + 11, 18, Z - 2, x0 + 11, 18, Z + 2, 'birch_slab[type=top]').set(x0 + 11, 19, Z - 2, 'lantern').set(x0 + 11, 19, Z, 'cyan_carpet').set(x0 + 11, 19, Z + 1, 'white_carpet').set(x0 + 10, 18, Z, 'birch_stairs[facing=west]').fill(x0 + 8, 18, Z - 4, x0 + 9, 19, Z - 4, 'bookshelf').set(x0 + 8, 18, Z + 3, 'cartography_table').set(x0 + 9, 18, Z + 3, 'bone_block[axis=x]').set(x0 + 9, 19, Z + 3, 'bone_block[axis=x]')
    for y in (13, 19):
        for side in (-1, 1):
            for u in range(5, 10):
                for v in range(-2, 3):
                    r = math.hypot(u - 7, v)
                    w = max((w for w in range(0, 9) if (u, y + v, side * w) in body), default=None)
                    if w and r < 2.4:
                        for q in range(w, 1, -1):
                            if (u, y + v, side * q) in body and k.empty(x0 + u, y + v, Z + side * q):
                                break
                            if v < -1 and y + v in (11, 17):
                                break
                            k.set(x0 + u, y + v, Z + side * q, HOOK if r > 1.5 else 'glass')
    # A patch on the outside, where it once let water in.
    for u in range(14, 21):
        for y in range(4, 9):
            w = max((w for w in range(0, 9) if (u, y, w) in body), default=None)
            if w:
                rim = u in (14, 20) or y in (4, 8)
                k.set(x0 + u, y, Z + w, 'bone_block[axis=y]' if rim and (u + y) % 2 else 'orange_terracotta' if rim else 'waxed_cut_copper')
    # The top. Anybody can see it from here.
    k.air(x0 + 4, 24, Z - 1, x0 + 5, 26, Z + 1).fill(x0 + 10, 24, Z - 2, x0 + 10, 24, Z + 2, 'birch_stairs[facing=east]').set(x0 + 9, 24, Z + 4, 'barrel[facing=up]').set(x0 + 9, 25, Z + 4, 'lantern').loot(x0 + 6, 24, Z - 4, 'south').set(x0 + 12, 24, Z + 2, 'birch_fence').set(x0 + 12, 25, Z + 2, 'lightning_rod[facing=east]')
    k.note(x0 + 6, 24, Z + 4, 'From Up Here', 'It is a circle. From up here that is quite clear.', 'Nobody had thought of coming up here. We were going to do it on the way back.', facing='north')
    k.note(x0 + 21, 3, Z + 4, 'About the Boot', 'It is a left one. We looked for the other one. There is one, but that is a left one too.', 'Socks: eleven. All left. Orla says they were not like that when she packed them.', facing='west')
    # the same fire four times over. Only one of them has the mark.
    for n in range(4):
        a = math.radians(45 + 90 * n)
        cx, cz = X + round(24.5 * math.cos(a)), Z + round(24.5 * math.sin(a))
        fx, fz = (1 if math.cos(a) > 0 else -1), (1 if math.sin(a) > 0 else -1)
        for i in range(-3, 4):
            for j in range(-3, 4):
                if abs(i) + abs(j) < 5 and k.get(cx + i, 0, cz + j):
                    k.set(cx + i, 0, cz + j, {'packed_mud': 2, 'coarse_dirt': 2, 'grass_block': 1}).air(cx + i, 1, cz + j, cx + i, 2, cz + j)
        k.set(cx, 1, cz, 'campfire[lit=%s]' % ('true' if n == 0 else 'false')).fill(cx + 2 * fx, 1, cz - 1, cx + 2 * fx, 1, cz + 1, 'stripped_birch_log[axis=z]').fill(cx - 1, 1, cz + 2 * fz, cx, 1, cz + 2 * fz, 'gray_carpet').set(cx + 1 * fx, 1, cz + 3 * fz, 'brown_wool').set(cx + 1 * fx, 2, cz + 3 * fz, 'light_gray_carpet').set(cx - 2 * fx, 1, cz - 1, 'flower_pot').set(cx - fx, 1, cz - 3 * fz, 'birch_planks').set(cx - fx, 2, cz - 3 * fz, 'lantern')
        if n == 2:
            k.fill(cx + 3 * fx, 1, cz, cx + 3 * fx, 2, cz, 'birch_fence').set(cx + 3 * fx, 3, cz, 'red_wool').set(cx + 3 * fx, 3, cz + fz, 'red_wool').set(cx + 2 * fx, 2, cz, 'red_carpet')
        if n == 0:
            k.stand(cx + 1, 1, cz + 2, 160, 'plate').stand(cx - 2, 1, cz + 1, -110, 'contrary').stand(cx + 1, 1, cz - 2, 20, 'plate')
            k.note(cx - 1, 1, cz - 3, 'Log, last page', 'We passed the fire again. Orla says it is a different fire.', 'We passed the fire again. I have put a mark on it.', 'We passed the fire again. It has no mark on it. We are going to sit down for a bit.', facing='south')
    # The way in from outside, and what they let go of on the way round.
    k.path(((X + 30, Z + 12), (X + 21, Z + 15), (X + 15, Z + 9), (x0 + 33, Z + 2)), 3, {'packed_mud': 3, 'coarse_dirt': 2}, 0)
    for i, a in enumerate(range(20, 360, 28)):
        x, z = X + round(17.2 * math.cos(math.radians(a))), Z + round(17.2 * math.sin(math.radians(a)))
        if k.get(x, 0, z) and k.empty(x, 1, z) and 'water' not in k.get(x, 0, z):
            k.set(x, 1, z, ('brown_carpet', 'barrel[facing=west]', 'white_carpet', 'decorated_pot', 'gray_carpet', 'bone_block[axis=z]', 'cyan_carpet')[i % 7])
    for x in range(67):
        for z in range(67):
            if 'water' in (k.get(x, 0, z) or '') and k.empty(x, 1, z) and (x * 7 + z * 13) % 23 == 0:
                k.set(x, 1, z, 'lily_pad')
    for x, z in ((X - 12, Z + 12), (X + 12, Z - 14), (X - 27, Z + 15), (X + 27, Z - 16)):
        if k.get(x, 0, z) and k.empty(x, 1, z):
            pole(k, x, 1, z)
    k.scatter(1, 1, 65, 65, 1, {'short_grass': 6, 'fern': 1, 'oxeye_daisy': 1, 'brown_mushroom': 1}, 0.14, ('grass_block', 'moss_block'))
    return finish(k)


GLYPHS = {'N': '#.....# ##....# #.#...# #..#..# #...#.# #....## #.....#', 'E': '##### #.... #.... ####. #.... #.... #####', 'S': '.#### #.... #.... .###. ....# ....# ####.', 'W': '#.....# #.....# #..#..# #..#..# #.#.#.# ##...## #.....#'}


def rose(px, py, r):
    """One spot of a compass card of a size, py counted towards north and px towards east: what is printed there, or None where the paper is bare."""
    d = math.hypot(px, py)
    a = math.degrees(math.atan2(px, py))
    if d <= 2.5:
        return 'hub'
    if d > r:
        return None
    if d > r - 2.6:
        off = abs((a + 5) % 10 - 5) * math.pi / 180 * d
        return 'mark' if abs((a + 15) % 30 - 15) * math.pi / 180 * d < 1.1 else 'tick' if off < 0.55 else 'scale'
    if d > r - 3.5:
        return 'line'
    turns = {'N': (px, py), 'E': (-py, px), 'S': (-px, -py), 'W': (py, -px)}
    for letter, (t, s) in turns.items():
        rows = GLYPHS[letter].split()
        j, i = round(r - 4.6 - s), round(t + len(rows[0]) / 2 - 0.5)
        if 0 <= j < 7 and 0 <= i <= len(rows[0]) and '#' in rows[j][max(0, i - 1):i + 1]:
            return 'north' if letter == 'N' else 'letter'
    for step, start, long, wide, names in ((90, 0, r - 10.6, 4.6, ('dark', 'light')), (90, 45, r - 11.6, 4.0, ('brass', 'copper')), (45, 22.5, r - 14, 2.6, ('slate', 'slate'))):
        off = (a - start + step / 2) % step - step / 2
        t, s = d * math.sin(math.radians(off)), d * math.cos(math.radians(off))
        lo = long * 0.24
        if s < long and abs(t) <= wide * (1 - (s - lo) / (long - lo)) and (s >= lo or abs(t) <= s * 0.9):
            name = names[t > 0]
            return ('north' if t > 0 else 'red') if start == 0 and abs(a) < 45 else name
    return 'thread' if abs(d - (r - 14.2)) < 0.5 else None


PRINT = {'hub': 'gold_block', 'mark': 'waxed_cut_copper', 'tick': 'black_concrete', 'scale': 'white_concrete', 'line': 'warped_planks', 'north': 'red_concrete', 'red': 'red_terracotta', 'letter': 'warped_planks', 'dark': 'warped_planks', 'light': 'stripped_warped_hyphae[axis=y]',
         'brass': 'yellow_terracotta', 'copper': 'gold_block', 'slate': SLATE, 'thread': 'yellow_terracotta'}


def meridian(c):
    k = Potter(c.build('left_meridian', (79, 60, 99), 'the Meridian, a pocket compass lying open. The card is a floor big enough to stand a crew on, the needle is the thing that fights and the way down is behind where south should be. '
                       'The card is printed the wrong way round and in the mirror of the lid it is right'), (3.4, 2.6))
    X, Z, R, C, LC = 39, 50, 24, 29, 27
    gold, floor = 'gold_block', 'dark_oak_planks'
    # the card, and the ring of the case with rooms in it and a walk on top.
    for x in range(79):
        for z in range(99):
            dx, dz = x - X, z - Z
            d, a = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 360
            if d <= R + 0.5:
                k.set(x, 0, z, PRINT.get(rose(dx, dz, R), CHART))
            elif d < 25.7:
                k.set(x, 0, z, gold)
            elif d < 34:
                k.set(x, 0, z, floor if 27 <= d < 32 else BRASS)
                if d < 27 or d >= 32:
                    k.fill(x, 1, z, x, 6, z, BRASS)
                    if d >= 32:
                        k.set(x, 1, z, 'waxed_cut_copper')
                k.fill(x, 6, z, x, 6, z, 'dark_oak_planks')
                k.set(x, 7, z, 'waxed_cut_copper' if d > 33 or d < 26.4 else 'yellow_terracotta' if a % 30 < 3.6 else 'smooth_sandstone' if a % 10 < 5 else 'birch_planks')
                if d < 26.4 or 32.6 < d <= 33.4:
                    k.set(x, 8, z, 'waxed_copper_bars')
            elif d < 34.8:
                k.set(x, 7, z, 'waxed_cut_copper')
                if a % 9 < 2.2:
                    k.fill(x, 0, z, x, 6, z, gold)
    # What is left of the glass stands in the groove. It is worst in the south.
    for i in range(0, 720):
        a = math.radians(i / 2)
        h = 3.2 + 2.6 * math.sin(a * 3 + 0.6) + 2.2 * math.sin(a * 7 + 2) + 1.6 * math.sin(a * 17) - 1.5 * max(0, math.sin(a))
        x, z = X + round(25.2 * math.cos(a)), Z + round(25.2 * math.sin(a))
        if h >= 1 and k.empty(x, 1, z):
            k.fill(x, 1, z, x, min(8, round(h)), z, 'light_blue_stained_glass')
    # four ways in. The one in the south goes through the crown, the one in the north into the lid.
    def spot(way, out, side):
        return {'e': (X + out, Z + side), 'w': (X - out, Z - side), 's': (X - side, Z + out), 'n': (X + side, Z - out)}[way]
    for way in 'ewsn':
        for out in range(24, 37):
            for side in range(-4, 5):
                x, z = spot(way, out, side)
                if not k.b.get(x, 0, z) and way in 'ew' and out > 34:
                    continue
                if abs(side) < 3:
                    k.air(x, 1, z, x, 5, z)
                    if out > 25:
                        k.set(x, 0, z, 'smooth_sandstone' if abs(side) < 2 else floor)
                elif abs(side) == 3 and 26 <= out <= 34:
                    k.fill(x, 0, z, x, 6, z, BRASS if out not in (26, 34) else gold)
                    if out in (29, 30):
                        k.air(x, 1, z, x, 3, z).set(x, 0, z, floor)
        for side in range(-3, 4):
            for out in (25.6, 34):
                x, z = spot(way, round(out), side)
                k.set(x, 6, z, gold)
        for side in (-2, 2):
            for out in (26, 34):
                x, z = spot(way, out, side)
                k.set(x, 5, z, gold)
        for out in (28, 32):
            x, z = spot(way, out, 0)
            k.set(x, 5, z, 'waxed_copper_lantern[hanging=true]')
    # the lid. It stands open in the north with the mirror in it, and there are eight floors behind the glass.
    levels = [0, 7, 13, 19, 25, 31, 37, 43, 49]
    zf = Z - 35
    step = lambda y: max(i for i, f in enumerate(levels) if y >= f)  # noqa: E731
    for y in range(0, LC + C + 1):
        n = step(y)
        for x in range(X - C - 1, X + C + 2):
            d = math.hypot(x - X, y - LC)
            if d > C + 0.4:
                continue
            z = zf - n
            if d > C - 2.2:
                k.fill(x, y, z + 1, x, y, z - 5, BRASS).set(x, y, z + 1, gold if round(math.degrees(math.atan2(y - LC, x - X))) % 12 < 3 else 'waxed_cut_copper').set(x, y, z - 5, 'waxed_cut_copper')
                continue
            card = rose(x - X, y - LC, C - 2.4)
            k.set(x, y, z, 'light_blue_stained_glass' if card not in ('scale', 'line', 'tick', 'mark') else PRINT[card])
            if card and card not in ('scale', 'line'):
                k.set(x, y, z + 1, PRINT[card])
            k.air(x, y, z - 1, x, y, z - 3)
            # The back is engraved the way watch cases are.
            wave = (d + 1.7 * math.sin(math.atan2(y - LC, x - X) * 9)) % 5
            k.set(x, y, z - 4, 'waxed_cut_copper' if wave < 1.1 else BRASS)
            if abs(d - 9) < 0.8 or abs(d - 17) < 0.8 or d < 3:
                k.set(x, y, z - 5, gold)
            if y in levels[1:]:
                k.fill(x, y, z - 1, x, y, z - 3, floor).fill(x, y, z, x, y, z + 1, 'yellow_terracotta')
                if card and card not in ('scale', 'line'):
                    k.set(x, y, z + 2, PRINT[card])
    # The case has a flat side where the lid is hinged to it.
    for x in range(X - 21, X + 22):
        for z in range(zf + 2, Z - 24):
            if z < zf + 4 or math.hypot(x - X, z - Z) >= 33.4:
                k.fill(x, 0, z, x, 6, z, gold if abs(x - X) == 21 else BRASS).set(x, 7, z, 'waxed_cut_copper' if abs(x - X) > 19 else 'smooth_sandstone').air(x, 8, z, x, 8, z)
    k.air(X - 2, 1, zf, X + 2, 5, zf + 9).air(X - 3, 8, zf + 1, X + 3, 8, zf + 6)
    for x in list(range(X - 21, X - 12)) + list(range(X + 13, X + 22)):
        for y in range(8, 13):
            for z in range(zf + 1, zf + 6):
                q = math.hypot(y - 9.6, z - zf - 3)
                if q < 2.1:
                    k.set(x, y, z, gold if abs(x - X) in (13, 17, 21) else 'waxed_copper_block' if q < 1 else 'yellow_terracotta')
    # Up through the lid, one flight to a floor, and what they kept on each of them.
    for n in range(8):
        y, up, east = levels[n] + 1, levels[n + 1] - levels[n], n % 2 == 0
        k.flight(X - 3 if east else X + 3, y, zf - 3 - n, 'east' if east else 'west', up, 1, 'birch_stairs', 'birch_planks' if n else None, None)
    k.air(X - 2, 1, zf - 2, X + 2, 4, zf + 1)
    for side in (-1, 1):
        x = X + side * 10
        k.air(x, 8, zf - 1, x + side, 10, zf + 1).fill(x - side, 8, zf, x - side, 11, zf, gold).fill(x + 2 * side, 8, zf, x + 2 * side, 11, zf, gold).fill(x, 11, zf, x + side, 11, zf, gold)
    def wide(n):
        # How far to either side a floor of the lid goes before the rim closes in at the height of a man.
        y = levels[n] + (1 if levels[n] < LC else 3)
        return int(math.sqrt(max(0, (C - 2.8) ** 2 - (y - LC) ** 2)))
    for n in range(9):
        y, z, w = levels[n] + 1, zf - n, wide(n)
        for x in (-w + 3, -w // 2 - 1, w // 2 + 1, w - 3):
            if n < 8 and abs(x) > 4:
                k.set(X + x, levels[n + 1] - 1, z - 2, 'waxed_copper_lantern[hanging=true]')
        for x in range(-w, w + 1):
            if abs(x) < 6:
                continue
            i = abs(x)
            if n in (1, 5):
                k.fill(X + x, y, z - 3, X + x, y + 2, z - 3, 'bookshelf' if n == 5 else 'barrel[facing=south]')
                if i % 4 == 0:
                    k.set(X + x, y + 1, z - 3, 'chiseled_bookshelf[facing=south,slot_1_occupied=true,slot_3_occupied=true]' if n == 5 else 'birch_planks').set(X + x, y + 2, z - 3, 'decorated_pot' if n == 5 else 'birch_planks')
            elif n == 3 and 6 < i < w - 3:
                k.set(X + x, y, z - 2, 'birch_slab[type=top]').set(X + x, y + 1, z - 2, ('cyan_carpet', 'white_carpet', 'white_candle[candles=2,lit=true]', 'white_carpet', 'yellow_carpet')[i % 5])
                if i % 2:
                    k.set(X + x, y, z - 3, 'birch_stairs[facing=north]')
            elif n == 4 and i > 7 and i % 5 < 2:
                k.fill(X + x, y, z - 3, X + x, y + 3, z - 3, gold if i % 5 == 0 else 'light_blue_stained_glass')
            elif n == 6 and i % 3 == 0:
                k.set(X + x, y, z - 3, 'birch_planks').set(X + x, y + 1, z - 3, ('lightning_rod[facing=up]', 'decorated_pot', 'lantern', 'lightning_rod[facing=up]')[i // 3 % 4])
        for side in (-1, 1):
            way, back = ('east', 'west') if side > 0 else ('west', 'east')
            if n == 2:
                for i in (8, 12, 16):
                    k.bed(X + side * i, y, z - 3, way, ('cyan', 'white', 'yellow')[i // 4 - 2]).set(X + side * (i - 1), y, z - 3, 'barrel[facing=up]')
            if n == 7:
                k.set(X + side * 8, y, z - 3, 'smoker[facing=south,lit=true]' if side > 0 else 'water_cauldron[level=3]').set(X + side * 9, y, z - 3, 'barrel[facing=up]').set(X + side * 9, y + 1, z - 3, 'cake' if side > 0 else 'flower_pot')
                k.fill(X + side * 13, y, z - 2, X + side * 14, y, z - 2, 'birch_slab[type=top]').set(X + side * 12, y, z - 2, 'birch_stairs[facing=%s]' % back).set(X + side * 15, y, z - 2, 'birch_stairs[facing=%s]' % way).set(X + side * 13, y + 1, z - 2, 'white_candle[candles=3,lit=true]')
    # The top floor has the window open.
    y, z = levels[8] + 1, zf - 8
    k.air(X - 2, y, z, X + 2, y + 2, z + 1).fill(X - 3, y - 1, z, X + 3, y - 1, z + 3, 'yellow_terracotta').fill(X - 3, y, z + 3, X + 3, y, z + 3, 'waxed_copper_bars').fill(X - 3, y, z + 1, X - 3, y, z + 2, 'waxed_copper_bars').fill(X + 3, y, z + 1, X + 3, y, z + 2, 'waxed_copper_bars')
    k.fill(X - 3, y, z, X - 3, y + 2, z, gold).fill(X + 3, y, z, X + 3, y + 2, z, gold).loot(X + 7, y, z - 3, 'south').set(X + 6, y, z - 3, 'birch_planks').set(X + 6, y + 1, z - 3, 'waxed_copper_lantern').set(X - 7, y, z - 3, 'birch_planks').set(X - 7, y + 1, z - 3, 'waxed_copper_lantern').set(X - 9, y, z - 3, 'birch_stairs[facing=north]')
    for x in range(X - 21, X + 22):
        for y in range(8):
            if not (abs(x - X) < 3 and 0 < y < 5):
                k.soft(x, y, zf + 1, BRASS if y < 7 else 'smooth_sandstone')
    # Two stays hold the lid up.
    for side in (-1, 1):
        k.line((X + side * 27, 8, Z - 17), (X + side * 26, 26, zf - 2), 'waxed_copper_block', 2).disc(X + side * 27, 8, Z - 17, 1.6, gold)

    # the crown, with the south gate through it, and the ring it hung by. The way down stands in the ring.
    for z in range(Z + 34, Z + 41):
        r = 4.9 if z < Z + 36 else 6.4 if z < Z + 40 else 5.6
        for x in range(X - 7, X + 8):
            for y in range(0, 11):
                d = math.hypot(x - X, y - 3.4)
                if d <= r and not (abs(x - X) < 3 and 0 < y < 6):
                    a = math.degrees(math.atan2(y - 3.4, x - X)) % 24
                    k.set(x, y, z, 'smooth_sandstone' if y == 0 and abs(x - X) < 3 else gold if d > r - 1.1 and a < 9 and z >= Z + 36 else 'waxed_cut_copper' if z < Z + 36 or z == Z + 40 else 'yellow_terracotta')
    k.air(X - 2, 1, Z + 34, X + 2, 5, Z + 41)
    for x in range(X - 12, X + 13):
        for y in range(0, 21):
            d = math.hypot(x - X, y - 7.4)
            if 8.2 < d <= 11:
                for z in (Z + 42, Z + 43, Z + 44):
                    k.set(x, y, z, gold if z == Z + 43 and d > 10 else 'waxed_cut_copper' if d < 9.2 and z == Z + 43 else BRASS)
    for side in (-1, 1):
        k.line((X + side * 6, 6, Z + 37), (X + side * 9.6, 7.4, Z + 43), 'waxed_copper_block', 2)
    for x in range(X - 7, X + 8):
        for z in range(Z + 41, Z + 48):
            k.set(x, 0, z, 'smooth_sandstone' if abs(x - X) < 5 and (x + z) % 4 else 'cc:counter_slate')
    # the rooms in the case, two between one gate and the next, and a stair to the walk at each side of the east and the west.
    def spin(a, d):
        return X + round(d * math.cos(math.radians(a))), Z + round(d * math.sin(math.radians(a)))
    def look(a, inwards=True):
        # The nearest straight direction to the middle of the card, or away from it.
        a = (a + (180 if inwards else 0)) % 360
        return ('east', 'south', 'west', 'north')[round(a / 90) % 4]
    for a in (45, 135, 225, 315):
        for i in range(260, 331):
            for w in (-0.5, 0, 0.5):
                x = X + round(i / 10 * math.cos(math.radians(a)) - w * math.sin(math.radians(a)))
                z = Z + round(i / 10 * math.sin(math.radians(a)) + w * math.cos(math.radians(a)))
                if 27 <= math.hypot(x - X, z - Z) < 32:
                    k.fill(x, 1, z, x, 5, z, 'birch_planks' if not 285 < i < 310 else 'air')
                    if 285 < i < 310:
                        k.fill(x, 4, z, x, 5, z, 'birch_planks')
    for n in range(8):
        mid = 22.5 + 45 * n
        # A round window to the outside and two tall ones to the card.
        for x in range(X - 36, X + 37):
            for z in range(Z - 36, Z + 37):
                d = math.hypot(x - X, z - Z)
                if not (32 <= d < 34.8 or 25.7 <= d < 27) or n in (5, 6) and d > 30:
                    continue
                off = ((math.degrees(math.atan2(z - Z, x - X)) - mid + 180) % 360 - 180) * math.pi / 180 * d
                for y in range(1, 6):
                    q = math.hypot(off, y - 3)
                    if d > 30 and q < 1.7:
                        k.set(x, y, z, 'glass' if 33 <= d < 34 else 'air')
                    elif d > 30 and q < 2.6 and not k.empty(x, y, z):
                        k.set(x, y, z, gold)
                    elif d < 30 and 1 < y < 5 and abs(abs(off) - 4) < 0.6:
                        k.set(x, y, z, 'glass')
        for i in (-11, 0, 11):
            x, z = spin(mid + i, 29.5)
            k.set(x, 5, z, 'waxed_copper_lantern[hanging=true]')
    for a in (15, 165, 195, 345):
        x, z = spin(a, 30.3)
        winding(k, x, z, 1, 7, 'birch', 'stripped_birch_log[axis=y]')
        k.set(x, 8, z, 'stripped_birch_log[axis=y]').set(x, 9, z, 'waxed_copper_lantern')
    kits = (
        ('mess', ((-8, 'smoker'), (-5, 'water_cauldron[level=3]'), (-2, 'barrel[facing=up]'), (5, 'birch_slab[type=top]+white_candle[candles=3,lit=true]'), (8, 'barrel[facing=up]+cake'))),
        ('desk', ((-9, 'bookshelf+lantern'), (-5, 'birch_slab[type=top]+white_carpet'), (-3, 'birch_slab[type=top]+white_candle[candles=2,lit=true]'), (3, 'cartography_table'), (7, 'barrel[facing=up]+decorated_pot'))),
        ('north', ((-9, 'birch_planks+red_candle[candles=3,lit=true]'), (9, 'birch_planks+red_candle[candles=3,lit=true]'))),
        ('bunks', ((-6, 'barrel[facing=up]+lantern'), (4, 'birch_planks+flower_pot'))),
        ('needles', ((-9, 'red_concrete+red_concrete+red_concrete'), (-6, 'white_concrete+white_concrete+white_concrete'), (-3, 'red_concrete+red_concrete+red_concrete'), (4, 'white_concrete+white_concrete+white_concrete'), (7, 'red_concrete+red_concrete+red_concrete'), (10, 'white_concrete+white_concrete'))),
        ('works', ((-9, 'anvil'), (-5, 'smithing_table'), (-2, 'grindstone[face=floor,facing=north]'), (4, 'blast_furnace'), (7, 'barrel[facing=up]+waxed_copper_bulb[lit=true]'), (10, 'stonecutter'))),
        ('poles', ((-9, 'red_concrete+white_concrete+red_concrete'), (-7, 'white_concrete+red_concrete+white_concrete'), (-4, 'barrel[facing=up]+barrel[facing=up]'), (4, 'red_concrete+white_concrete+red_concrete'), (8, 'barrel[facing=up]'), (10, 'composter'))),
        ('charts', ((-9, 'chiseled_bookshelf+bookshelf'), (-6, 'bookshelf+bookshelf'), (-2, 'birch_slab[type=top]+cyan_carpet'), (0, 'birch_slab[type=top]+white_carpet'), (5, 'bookshelf+decorated_pot'), (9, 'bookshelf+bookshelf'))),
    )
    for n, (what, things) in enumerate(kits):
        mid = 22.5 + 45 * n
        for off, pile in things:
            x, z = spin(mid + off, 31.2)
            for i, block in enumerate(pile.split('+')):
                if block in ('smoker', 'blast_furnace'):
                    block += '[facing=%s,lit=true]' % look(mid + off)
                elif block == 'chiseled_bookshelf':
                    block += '[facing=%s,slot_0_occupied=true,slot_4_occupied=true]' % look(mid + off)
                k.soft(x, 1 + i, z, block)
        if what in ('mess', 'desk', 'charts'):
            for off in (-4, 5):
                x, z = spin(mid + off, 29.4)
                k.soft(x, 1, z, 'birch_stairs[facing=%s]' % look(mid + off))
        if what == 'bunks':
            for off, colour in ((-10, 'cyan'), (0, 'white'), (8, 'yellow')):
                x, z = spin(mid + off, 30.2)
                k.bed(x, 1, z, look(mid + off, False), colour)
        if what == 'north':
            x, z = spin(mid, 30.4)
            k.fill(x - 1, 1, z - 1, x + 1, 1, z + 1, 'red_wool').set(x, 1, z, gold).set(x, 2, z, 'red_stained_glass').set(x - 1, 2, z, 'red_stained_glass_pane').set(x, 2, z + 1, 'red_stained_glass_pane')
            x, z = spin(mid + 8, 28.2)
            k.loot(x, 1, z, 'east')
            x, z = spin(mid - 7, 28.2)
            k.note(x, 1, z, 'Where North Was', 'North was kept in here, under glass, so that nobody would lean on it.', 'It has been let out. The glass was broken from the inside.', facing='east')
    # on the walk: a tall sight with a slit over the east gate and one over the west, so that a line can be laid across the card, and small ones on legs.
    for side in (-1, 1):
        x = X + side * 33
        for w in range(-3, 4):
            for y in range(7, 21):
                if abs(w) < 3 or y < 18:
                    edge = abs(w) == 3 or y == 20 or y > 17 and abs(w) == 2
                    k.set(x, y, Z + w, gold if edge else 'yellow_terracotta' if abs(w) == 2 or y in (8, 9, 18, 19) else 'waxed_cut_copper')
        k.air(x, 10, Z, x, 17, Z).fill(x, 10, Z, x, 17, Z, 'iron_chain[axis=y]').ball(x, 22, Z, 1.2, gold).set(x, 24, Z, 'lightning_rod[facing=up]')
        for w in (-3, 3):
            k.fill(x + side, 7, Z + w, x + side, 12, Z + w, 'waxed_cut_copper').set(x + side, 13, Z + w, 'waxed_cut_copper_stairs[facing=%s]' % ('west' if side > 0 else 'east'))
        k.set(x - side, 8, Z, 'birch_slab[type=bottom]')
    for a, way in ((45, 'west'), (135, 'east'), (225, 'east'), (315, 'west')):
        x, z = spin(a, 29.5)
        for dx, dz in ((1, 0), (-1, 1), (-1, -1)):
            k.set(x + dx, 8, z + dz, 'dark_oak_fence').set(x + dx, 9, z + dz, 'dark_oak_fence')
        k.fill(x - 1, 10, z - 1, x + 1, 10, z + 1, 'dark_oak_slab[type=bottom]').set(x, 9, z, 'waxed_copper_block').set(x, 10, z, 'waxed_copper_block').set(x, 11, z, gold)
        step = 1 if way == 'east' else -1
        k.set(x + step, 11, z, 'waxed_copper_block').set(x + 2 * step, 11, z, 'lightning_rod[facing=%s]' % way).set(x - step, 11, z, 'waxed_copper_block')
    for a in (25, 62, 118, 155, 205, 335):
        x, z = spin(a, 31.3)
        k.set(x, 8, z, 'birch_stairs[facing=%s]' % look(a, False)) if k.empty(x, 8, z) and not k.empty(x, 7, z) else None
        x, z = spin(a + 5, 31.3)
        k.set(x, 8, z, 'birch_planks').set(x, 9, z, 'waxed_copper_lantern') if k.empty(x, 8, z) and not k.empty(x, 7, z) else None
    k.note(X, 8, Z + 27, 'Bearing Plate', 'NORTH\n\n(the other one)', facing='north')
    k.note(X - 4, 8, Z - 28, 'About the Lid', 'The card is the wrong way round. In the mirror of the lid it is right.', 'We took every bearing off the lid for eleven days. That is how we come to be here.', facing='south')
    k.note(X - 7, levels[8] + 1, zf - 10, 'Eleventh Day', 'From up here you can see the needle go round. North has stopped interesting it.', 'It turns when we turn.', facing='south')
    x, z = spin(205, 28.3)
    k.note(x, 1, z, 'Spare Needles', 'Six. None of them will point at it. They point at whoever is holding them.', facing='east')
    k.lair((X, 1, Z), (X, 1, Z + 44))
    # the ground: worn where the bearings were walked in, and a line of poles for every one of them.
    solid = {(x, z) for x, y, z in k.b.grid if y == 0 and k.b.grid[x, y, z] != 'air'}
    near, todo = {p: 0 for p in solid}, list(solid)
    while todo:
        fresh = []
        for x, z in todo:
            for dx, dz in DIRS.values():
                q = x + dx, z + dz
                if q not in near and near[x, z] < 6:
                    near[q] = near[x, z] + 1
                    fresh.append(q)
        todo = fresh
    for (x, z), d in near.items():
        gate = abs(z - Z) < 4 or abs(x - X) < 4 and z > Z
        if d and 0 <= x < 79 and 0 <= z < 99 and d < 3.4 + 1.5 * math.sin(x * 0.43 + z * 0.19) + math.sin(z * 0.71 - x * 0.33) + 2 * gate:
            k.set(x, 0, z, {'gravel': 2, SLATE: 2, 'coarse_dirt': 1} if gate else TURF)
    for x, z in ((X - 10, Z + 38), (X + 10, Z + 38), (X - 13, Z + 45), (X + 13, Z + 45), (X - 30, Z + 26), (X + 30, Z + 26), (X - 32, Z - 22), (X + 32, Z - 22)):
        if k.b.get(x, 0, z) and k.empty(x, 1, z):
            pole(k, x, 1, z, 5)
    k.scatter(0, 0, 78, 98, 1, {'short_grass': 6, 'fern': 1, 'oxeye_daisy': 1, 'cornflower': 1}, 0.16, ('grass_block', 'moss_block'))
    return finish(k)


def draw(c):
    map_room(c)
    turned_house(c)
    circle(c)
    meridian(c)
