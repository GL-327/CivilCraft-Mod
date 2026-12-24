"""The places of Idle, copy E7. Every machine here runs and nobody has a hand on anything. What the people who minded them left behind has the size of the machines.

  idle_operator_cab   the driver's seat with a jacket over its back. The spring under it is the stair
"""

import math

from places_bench import (CHAIN, FACE, HANG, LAMP, SIX, TAU, Big, around, bar, bent, brick, burrow, bunk, cells, chock, climb, coil, cubes, flip, grain, ground, helix, hung, ink, inside, lay, lerp, letters,  # noqa: F401
                          lines, outof, over, pipe, pixels, put, rod, rounded, seed, sheet, slabs, smooth, soft_box, spill, spun, stool, table, tie, torus, turned, twine, winding, wire, words, yard)

SPOIL, PLATE, BELT, SEAT = 'cc:idle_spoil', 'cc:idle_plate', 'cc:idle_belt', 'cc:idle_seat'
YELLOW, BLACK, GRAY = 'yellow_concrete', 'black_concrete', 'gray_concrete'
STEEL = {'iron_block': 5, 'light_gray_concrete': 1}
DARKST = {'polished_deepslate': 3, 'gray_concrete': 2}
LIT = 'redstone_lamp[lit=true]'
MUD = {SPOIL: 7, 'coarse_dirt': 1}
CRUMB = {'smooth_sandstone': 4, 'birch_planks': 2}


def draw(c):
    for place in (operator_cab, belt_head, grease_store, time_clock, gantry, the_machine, post, the_gap):
        place(c)


def hazard(x, y, z=0):
    return YELLOW if (x + y + z) % 6 < 3 else BLACK


def deck(k, deep, edge=3, plates=9):
    """Deck plate on spoil, with seams, and spoil where the plate ends."""
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            if k.b.grid.get((x, 0, z)) is None and deep(x, z) > 0:
                k.set(x, 0, z, GRAY if x % plates == 0 or z % plates == 0 else PLATE)
    return k


# the operator's cab

def operator_cab(c):
    k = Big(c.build('idle_operator_cab', (66, 94, 66), 'a driver\'s seat with a jacket hung over its back. The seat is warm. One goes up the spring it stands on, through the stuffing and out on to the cushion, then in behind the back and up the lining of '
                    'the jacket, where the best of it is in the inside pocket'))
    seed(k, 'seat')
    X, Z = 32, 33
    FOAM = {'yellow_terracotta': 3, 'yellow_wool': 3, 'sandstone': 1}
    HI, BAND, LINING = {'orange_wool': 6, 'orange_concrete': 1}, 'light_gray_concrete', {'black_wool': 3, 'gray_wool': 2}
    # the plate it is bolted to, two rails and the foot
    for x in range(X - 21, X + 22):
        for z in range(Z - 20, Z + 21):
            e = brick((x - X, 0, z - Z), 20.5, 5, 19.5, 5)
            if e <= 0:
                k.set(x, 0, z, PLATE).set(x, 1, z, hazard(x, z) if e > -2.0 else PLATE)
    for s in (-1, 1):
        k.fill(X + s * 11 - 1, 2, Z - 18, X + s * 11 + 1, 2, Z + 18, 'iron_block').fill(X + s * 11, 3, Z - 18, X + s * 11, 3, Z + 18, 'iron_block')
        for z in (Z - 16, Z + 16):
            k.fill(X + s * 11 - 1, 3, z - 1, X + s * 11 + 1, 4, z + 1, DARKST)
    k.fill(X - 13, 4, Z - 12, X + 13, 5, Z + 12, DARKST)
    for x in range(X - 13, X + 14):
        for z in range(Z - 12, Z + 13):
            if brick((x - X, 0, z - Z), 13.4, 3, 12.4, 4) > 0:
                k.air(x, 4, z, x, 5, z)

    # the spring, and what keeps it from bouncing for ever
    k.drum(X, 6, 28, Z, 4, 'iron_block', 'iron_block').drum(X, 6, 16, Z, 5, YELLOW, YELLOW).disc(X, 17, Z, 5, BLACK).disc(X, 11, Z, 5, BLACK)
    k.flight(X - 1, 1, Z + 21, 'north', 4, 4, 'polished_andesite_stairs', 'polished_andesite')
    for z in range(Z + 10, Z + 18):
        k.fill(X - 1, 5, z, X + 2, 5, z, 'polished_andesite').air(X - 1, 6, z, X + 2, 9, z)
    LOW = 28
    for x in range(X - 15, X + 16):
        for z in range(Z - 14, Z + 15):
            if brick((x - X, 0, z - Z), 14.5, 3, 13.5, 4) <= 0:
                k.set(x, LOW, z, DARKST).set(x, LOW - 1, z, DARKST)

    # the cushion, with the shape of somebody in it
    def cushion(x, y, z):
        sit = 3.6 * math.exp(-(((x - X - 5.6) / 5.0) ** 2 + ((z - Z - 2) / 9.0) ** 2)) + 3.6 * math.exp(-(((x - X + 5.6) / 5.0) ** 2 + ((z - Z - 2) / 9.0) ** 2)) + 2.2 * math.exp(-(((x - X) / 9.0) ** 2 + ((z - Z + 8) / 5.0) ** 2))
        return max(brick((x - X, y - 34.5, z - Z), 16.4, 6.6, 16.0, 4.5), y - 40.6 + sit)
    k.lump((X - 18, LOW, Z - 18, X + 18, 42, Z + 18), cushion, lambda x, y, z: (BLACK if y == 35 and cushion(x, y, z) > -1.2 or (abs(x - X) in (11, ) and y > 33 and cushion(x, y, z) > -1.2) else SEAT) if cushion(x, y, z) > -1.9 else FOAM)

    # the back
    lean = turned((X, 36, Z - 13), 0, -7, 0)

    def back(x, y, z):
        u, v, w = lean(x, y, z)
        return brick((u, v - 17, w), 15.0 - 0.10 * max(0, v - 10), 18.5, 4.4, 3.6)
    k.lump((X - 18, 32, 4, X + 18, 76, Z - 2), back, lambda x, y, z: (BLACK if abs(x - X) in (9, ) and back(x, y, z) > -1.2 or round(lean(x, y, z)[1]) % 11 == 6 and back(x, y, z) > -1.2 else SEAT) if back(x, y, z) > -1.9 else FOAM)
    hx, hy, hz = X, 85, Z - 20.5
    for s in (-1, 1):
        bar(k, (X + s * 4, 70, Z - 18), (X + s * 4, 84, hz), 0.9, 'iron_block')
    k.lump((X - 11, 78, 6, X + 11, 92, 20), lambda x, y, z: brick((x - hx, y - hy, z - hz), 9.4, 4.6, 3.6, 3.0), lambda x, y, z: SEAT if (x - hx) % 6 else BLACK)

    # the arm with its lever, and the other one folded up
    k.lump((X + 15, 38, Z - 14, X + 25, 52, Z + 12), lambda x, y, z: min(brick((x - X - 20, y - 48, z - Z + 1), 2.8, 1.9, 11.5, 1.6), rod((x, y, z), (X + 18.6, 38, Z - 9), (X + 20, 47, Z - 9), 1.7)), {BLACK: 4, GRAY: 1})
    bar(k, (X + 20, 49, Z + 7), (X + 21.4, 57, Z + 9), 0.9, 'iron_block')
    k.lump((X + 16, 54, Z + 4, X + 27, 63, Z + 15), lambda x, y, z: math.dist((x, y, z), (X + 21.8, 58.6, Z + 9.4)) - 2.7, 'red_concrete')
    k.lump((X - 25, 38, Z - 20, X - 15, 64, Z), lambda x, y, z: brick((x - X + 19.4, y - 51, z - Z + 11.6), 2.0, 11.0, 2.4, 1.6), {BLACK: 4, GRAY: 1})

    # the jacket over it. Between it and the back there is room for somebody, and somebody has made use of that
    def coat(x, y, z, grow):
        u, v, w = lean(x, y, z)
        a = table([(-6, 20.5), (4, 19.8), (24, 18.6), (34, 17.0), (38, 13.4), (41, 7.0)], v) + grow
        b = table([(-6, 11.6), (6, 11.2), (28, 10.2), (35, 8.8), (39, 7.2), (41, 5.4)], v) + grow
        w += table([(-6, 4.2), (20, 3.4), (35, 2.4), (40, 1.0)], v)
        q = math.hypot(u / a, w / b) or 1e-6
        return (q - 1) * math.hypot(u, w) / q
    for x in range(X - 23, X + 24):
        for y in range(30, 80):
            for z in range(0, Z + 2):
                u, v, w = lean(x, y, z)
                hem = -4.4 + 1.2 * math.sin(u * 0.5)
                if v < hem or v > 40.6 or back(x, y, z) <= 0.6:
                    continue
                if v > 37.4 and math.hypot(u / 7.0, (w + 1.6) / 4.2) < 1:
                    continue
                open_ = w > 3.0 and abs(u) < table([(-6, 14), (20, 11.5), (33, 8.0), (38, 6.0), (41, 4.0)], v)
                d = coat(x, y, z, 0.0)
                if d <= 0 and not open_:
                    if d > -1.25:
                        stripe = 6 <= v < 9 or 14 <= v < 17 or 26 < v and 8 <= abs(u) < 10.4
                        k.set(x, y, z, BAND if stripe else HI)
                    elif d > -2.3:
                        k.set(x, y, z, LINING if (round(u) + round(v)) % 6 else 'light_gray_wool')
                    elif k.b.grid.get((x, y, z)) is None:
                        k.set(x, y, z, LINING if v < 2.5 and w < 6 else 'air')
    # its collar
    for a in range(200):
        q = TAU * a / 200
        for h in range(min(5, max(1, math.ceil((abs(q - math.pi) - 0.2) / 0.27)))):
            u, w = (7.4 + h * 0.5) * math.cos(q), (4.6 + h * 0.5) * math.sin(q)
            if w > 2.4 and abs(u) < 5:
                continue
            p = outof((X, 36, Z - 13), 0, -7, 0)(u, 40 + h, w - 1.6)
            k.soft(*p, HI if h < 4 else 'brown_wool').soft(p[0], p[1], p[2] - 1, HI)
    # its sleeves. One has fallen into the seat, the other hangs down to the plate
    def sleeve(marks, r):
        pts = smooth(marks, 9)
        for a, b in zip(pts, pts[1:]):
            bar(k, a, b, r, lambda x, y, z: None if back(x, y, z) <= 0.4 or cushion(x, y, z) <= 0 or k.name(x, y, z) in ('polished_deepslate', 'gray_concrete', 'black_concrete') and y > 38 else HI)
        return pts
    left = sleeve([(X - 14, 69, Z - 17), (X - 20, 62, Z - 12), (X - 21.5, 52, Z - 5), (X - 17, 44, Z + 3), (X - 9, 40.5, Z + 8)], 3.7)
    right = sleeve([(X + 14, 69, Z - 18), (X + 21, 61, Z - 19), (X + 24.5, 48, Z - 19), (X + 25.5, 32, Z - 17), (X + 25.5, 18, Z - 14), (X + 26, 5, Z - 11)], 3.9)
    for pts, n0, n1 in ((left, 30, 34), (left, 39, 43), (right, 33, 37), (right, 45, 47)):
        for a, b in zip(pts[n0:n1], pts[n0 + 1:n1 + 1]):
            bar(k, a, b, 4.0, lambda x, y, z: BAND if k.name(x, y, z) in ('orange_wool', 'orange_concrete') else None)
    # the chest pocket, with a flap, and what is in it
    k.lump((X + 8, 48, Z - 10, X + 20, 62, Z), lambda x, y, z: brick((lambda q: (q[0] - 14.6, q[1] - 21, q[2] - 5.0))(lean(x, y, z)), 4.4, 5.2, 2.4, 1.4), HI, soft=True)
    k.lump((X + 8, 56, Z - 10, X + 21, 66, Z + 1), lambda x, y, z: brick((lambda q: (q[0] - 14.6, q[1] - 26, q[2] - 5.6))(lean(x, y, z)), 4.9, 1.6, 2.8, 0.8), BAND)
    ink(k, X, 48, 0, 'north', lines('CREW 2'), BLACK, deep=40)

    # through the stuffing: from the last turn of the spring into the foam, and out of it in the crease
    room = [(X - 2, 30, Z - 1), (X - 8, 31, Z - 3), (X - 9.5, 34, Z - 8), (X - 5, 37.2, Z - 9.4), (X + 1, 40.5, Z - 8.6)]
    k.hollow((X - 11, 30, Z - 6, X + 11, 35, Z + 9), lambda x, y, z: math.sqrt(((x - X) / 10.5) ** 2 + ((z - Z - 1) / 7.0) ** 2 + ((y - 30) / 5.2) ** 2) - 1)
    for x in range(X - 11, X + 12):
        for z in range(Z - 7, Z + 10):
            if ((x - X) / 10.5) ** 2 + ((z - Z - 1) / 7.0) ** 2 <= 1:
                k.set(x, 29, z, 'spruce_planks' if (x + z) % 4 else 'yellow_wool')
    burrow(k, smooth(room, 5), 1.7, 'smooth_sandstone', high=4)
    coil(k, X, Z, 9.6, 1.5, 4.4, 3.2, 7.4, 'gray_concrete', 'polished_andesite', start=0.25, wide=1.3)
    y = 30
    k.bed(X - 4, y, Z + 5, 'south', 'yellow').bed(X, y, Z + 5, 'south', 'gray').set(X - 2, y, Z + 6, 'barrel[facing=up]').set(X - 2, y + 1, Z + 6, LAMP).set(X + 5, y, Z + 4, 'smoker[facing=west,lit=true]').set(X + 5, y, Z + 3, 'crafting_table')
    k.set(X + 3, y, Z - 4, 'barrel[facing=up]').set(X + 3, y + 1, Z - 4, 'candle[candles=3,lit=true]').loot(X + 1, y, Z - 5, 'south', kind='barrel').set(X - 3, y, Z - 4, 'spruce_stairs[facing=west]')

    # on the cushion: a log that somebody kept and a cup
    top = lambda x, z: over(k, x, z, 34, 14)  # noqa: E731
    k.note(X + 12, top(X + 12, Z - 5), Z - 5, 'Cab Log', 'We took turns in the seat to see where it was going. It was digging. That was all it was doing and it did it very well.',
           'Hale left his jacket on the first seat. The seat was warm when we found it. We have stopped checking.', facing='west')
    put(k, X + 12, Z - 3, LAMP, 34, 14)
    put(k, X - 12, Z + 11, LAMP, 34, 14)
    put(k, X + 12, Z + 10, 'barrel[facing=up]', 34, 14)

    # in behind the back and up the lining, on what they hung there
    y0 = 40
    fr = outof((X, 36, Z - 13), 0, -7, 0)
    free = lambda x, y, z: back(x, y, z) > 0.1 and coat(x, y, z, 0) < -2.2  # noqa: E731
    for x in range(X - 20, X - 13):
        for z in range(Z - 24, Z - 6):
            for y in range(y0 - 1, y0 + 4):
                if back(x, y, z) > 0.1 and (free(x, y, z) or z > Z - 12 and x > X - 19):
                    k.set(x, y, z, 'spruce_planks' if y < y0 else 'air')
    for z in range(Z - 17, Z - 8):
        for x in (X - 17, X - 16):
            k.set(x, y0 - 1, z, 'spruce_planks')
            for y in range(y0, y0 + 4):
                if back(x, y, z) > 0.1 or y == y0:
                    k.set(x, y, z, 'air')
    level, side, n = float(y0), -1, 28
    runs = []
    while level < 71.4:
        high = min(6.4, 72 - level)
        a = 15.6 - max(0, level - 58) * 0.18
        runs.append((side * a, level, -side * a, level + high))
        level, side = level + high, -side
    tops = {}
    for i, (u0, h0, u1, h1) in enumerate(runs):
        for j in range(n * 2 + 1):
            t = j / n / 2
            u, h = u0 + (u1 - u0) * t, h0 + (h1 - h0) * t
            for w in ((-5.6, -6.5) if i % 2 == 0 else (-7.7, -8.6)) if 0.09 < t < 0.91 else (-5.6, -6.1, -6.6, -7.1, -7.6, -8.1, -8.6):
                x, y, z = (round(q) for q in fr(u, h - 36, w))
                if free(x, y, z):
                    tops.setdefault((x, z), {})[round(h * 2) / 2] = 1
    ways = {}
    for at, highs in tops.items():
        keep = []
        for h in sorted(highs):
            if not keep or h - keep[-1] > 2.6:
                keep.append(h)
        ways[at] = keep
    lay(k, ways, 'spruce', head=3, under='spruce_planks')
    # what lies under the first run is more jackets
    for x in range(X - 20, X + 21):
        for z in range(4, Z - 8):
            for y in range(36, y0 if x < X + 14 or z < Z - 18 else 46):
                if back(x, y, z) > 0.1 and coat(x, y, z, 0) < -2.0 and lean(x, y, z)[2] < 5:
                    k.soft(x, y, z, LINING)
    for (x, z), highs in ways.items():
        if highs[0] < 47.5:
            for y in range(36, max(40, math.ceil(highs[0]) - 1)):
                k.soft(x, y, z, LINING)
    for x in range(X - 18, X + 19):
        for z in range(4, Z - 12):
            if (x, z) not in ways and free(x, 39, z) and x > X - 14:
                near = [highs[0] for (a, b), highs in ways.items() if abs(a - x) <= 1 and abs(b - z) <= 2 and highs[0] < 47.5]
                if near:
                    for y in range(36, math.ceil(min(near)) - 1):
                        k.soft(x, y, z, LINING)
    for x in (X + 14, X + 15, X + 16):
        for z in (17, 18, 19):
            for y in range(38, 46):
                k.soft(x, y, z, LINING)
    y = 72
    for x in range(X - 13, X + 14):
        for z in range(Z - 26, Z - 11):
            if coat(x, y, z, 0) < -1.4 and not any(h > 70 for h in ways.get((x, z), [])) and k.empty(x, y - 1, z):
                k.set(x, y - 1, z, 'spruce_planks')
            for q in range(y, y + 4):
                if coat(x, q, z, 0) < -2.2 and back(x, q, z) > 0 and k.name(x, q, z) not in ('iron_block', ):
                    k.set(x, q, z, 'air')
    k.loot(X + 9, y, Z - 18, 'west').set(X + 9, y, Z - 20, 'barrel[facing=up]').set(X + 9, y + 1, Z - 20, LAMP).set(X - 8, y, Z - 18, 'barrel[facing=up]').set(X - 8, y + 1, Z - 18, 'candle[candles=3,lit=true]')
    k.note(X + 7, y, Z - 15, 'Inside pocket', 'A pen, a ticket for the canteen and a list. The list is of names, and each has a time after it. They are all the same time.',
           'His is the last one. He has not signed out. Neither has anybody.', facing='west')
    # the belt of it, which nobody has ever done up. It lies behind the seat in folds
    for x in range(X - 20, X + 21):
        h = 2 + round(1.6 + 1.4 * math.sin(x * 0.55))
        for z in range(0, 6):
            for y in range(1, h + 1):
                k.soft(x, y, z, 'black_wool' if z in (0, 5) or y < h else 'gray_wool')
    k.lump((X + 16, 1, 0, X + 26, 6, 7), lambda x, y, z: brick((x - X - 21, y - 2.6, z - 2.6), 3.6, 1.8, 2.8, 0.8), lambda x, y, z: 'red_concrete' if abs(x - X - 21.5) < 1.6 and abs(z - 2.6) < 1.6 and y > 3 else 'iron_block')
    k.finish(ground=PLATE)
    return k


# the belt head

def belt_head(c):
    k = Big(c.build('idle_belt_head', (108, 58, 56), 'two belts that cross and tip on to each other\'s feet, so that the same spoil goes round for ever. The crew has dug itself into the heap at one end. One belt has a walk beside it and the other has none, '
                    'so whoever wants what is at the head of it has to ride'))
    seed(k, 'belts')
    L, R, LOW, HIGH = 20, 90, 5, 33
    ZA, ZB = 16, 30
    rise = lambda x: LOW + (x - L) * (HIGH - LOW) / (R - L)  # noqa: E731
    ya, yb = rise, lambda x: rise(L + R - x)
    # heaps under both ends
    def heap(cx, cz, r, h, grit=0.5):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            for z in range(int(cz - r - 2), int(cz + r + 3)):
                d = math.hypot(x - cx, (z - cz) * 1.04) / r
                top = h * (1 - d) ** 0.92 + grit * grain(x, 0, z, 3) if d < 1 else -1
                for y in range(1, round(top) + 1):
                    k.soft(x, y, z, 'raw_iron_block' if (x * 7 + y * 5 + z * 3) % 53 == 0 else MUD)
    heap(21, 30, 20, 17)
    heap(95, 22, 13, 9)

    def belt(z0, y_at, up):
        """One belt: its bed of rubber, two sides, rollers under it and a frame with crosses that carries it all."""
        for x in range(L - 2, R + 3):
            y = round(y_at(x))
            if not LOW - 1 <= y <= HIGH + 1:
                continue
            for z in range(z0, z0 + 5):
                k.air(x, y + 1, z, x, y + 4, z)
                k.set(x, y, z, BELT)
                k.set(x, y - 1, z, 'iron_block' if x % 3 == 0 else GRAY)
            for z in (z0 - 1, z0 + 5):
                k.set(x, y, z, YELLOW).set(x, y + 1, z, YELLOW if x % 6 else BLACK).set(x, y - 1, z, YELLOW)
                low = y - 5
                if low > 0:
                    k.set(x, low, z, YELLOW)
                    q = (x - L) % 8
                    k.set(x, low + (q if q <= 4 else 8 - q), z, YELLOW)
            if y - 5 > 0 and x % 8 == 4:
                k.fill(x, y - 5, z0, x, y - 2, z0 + 4, GRAY)
            if x % 11 in (0, 1, 2) and L + 14 < x < R - 6:
                k.set(x, y + 1, z0 + 1 + (x // 11) % 3, MUD).set(x, y + 1, z0 + 2 + (x // 11) % 2, MUD) if x % 11 != 2 else k.set(x, y + 1, z0 + 2, 'raw_iron_block' if x % 22 < 11 else SPOIL)
    belt(ZA, ya, 1)
    belt(ZB, yb, -1)
    # legs
    def saddle(x, z0, h):
        for z in range(z0 - 1, z0 + 6):
            for y in range(h + 1, h + 9):
                if not k.empty(x, y, z):
                    break
                k.set(x, y, z, GRAY)
    for x in (38, 72):
        for z0, y_at in ((ZA, ya), (ZB, yb)):
            h = round(y_at(x)) - 5
            if h > 3:
                for dx in (0, 1):
                    bent(k, x + dx, z0 - 1, z0 + 5, z0 - 3 - h // 6, z0 + 7 + h // 6, h, h, log=STEEL, brace=GRAY, every=9, r=0.8)
                    saddle(x + dx, z0, h)
    for z0, x in ((ZA, R - 6), (ZB, L + 6)):
        h = HIGH - 8
        for dx in (0, 1):
            bent(k, x + dx, z0 - 1, z0 + 5, z0 - 7, z0 + 11, h, h, log=STEEL, brace=GRAY, every=9, r=0.8)
            saddle(x + dx, z0, h)

    # the drums the belts turn on, and what falls off the end down a chute on to the other one's foot
    for z0, x, foot in ((ZA, R + 2, (R + 3, 9, ZB + 1)), (ZB, L - 2, (L - 3, 9, ZA + 3))):
        s = 1 if x > 50 else -1
        for y in range(HIGH - 7, HIGH + 3):
            for a in range(x - 5, x + 6):
                d = math.hypot(a - x, y - HIGH + 3)
                if d <= 4.4:
                    for z in range(z0 - 1, z0 + 6):
                        end = z in (z0 - 1, z0 + 5)
                        k.set(a, y, z, (hazard(a, y) if d > 3 else 'iron_block' if d < 1.4 else PLATE) if end else BELT if d > 3.3 else PLATE)
        a, b = (x + s * 4.4, HIGH - 5, z0 + 2), foot
        bar(k, a, b, 2.7, PLATE)
        bar(k, (a[0], a[1] + 1.4, a[2]), (b[0], b[1] + 1.6, b[2]), 1.9, MUD)
        for t in (0.25, 0.5, 0.75):
            p = [a[i] + (b[i] - a[i]) * t for i in range(3)]
            k.lump((p[0] - 5, p[1] - 5, p[2] - 5, p[0] + 5, p[1] + 5, p[2] + 5), lambda u, v, w, p=p: max(abs(v - p[1]) - 0.6, 2.4 - math.dist((u, v, w), p), math.dist((u, v, w), p) - 3.6), YELLOW)

    # the walk beside the first belt
    climb(k, [(L + 12, ya(L + 12) + 0.5, ZA - 3.5), (R - 4, HIGH + 1, ZA - 3.5)], 2.0, 'smooth_stone', under=None, head=4)
    for x in range(L + 13, R - 4):
        y = round(ya(x) + 0.4)
        k.soft(x, y - 1, ZA - 2, 'iron_bars').soft(x, y + 1, ZA - 5, 'iron_bars').soft(x, y, ZA - 5, 'light_gray_concrete')
        if x % 12 == 0:
            k.fill(x, y + 1, ZA - 5, x, y + 3, ZA - 5, 'light_gray_concrete').set(x, y + 4, ZA - 5, LIT)
            for i in range(1, 4):
                k.soft(x, y - i, ZA - 5 + i, 'light_gray_concrete')
    # the steps up to it from the ground
    n = round(ya(L + 12))
    k.flight(L + 12 - n, 1, ZA - 5, 'east', n, 2, 'polished_andesite_stairs', 'polished_andesite')

    # a tower where they cross, with a bridge from one to the other and the board that counts
    TX, TZ = (L + R) // 2, (ZA + ZB) // 2 + 2
    for x in (TX - 4, TX + 4):
        for z in (TZ - 3, TZ + 3):
            k.fill(x, 1, z, x, 46, z, STEEL)
    for y in range(6, 32, 8):
        for x in range(TX - 4, TX + 5):
            for z in (TZ - 3, TZ + 3):
                k.soft(x, y, z, YELLOW)
        for z in range(TZ - 3, TZ + 4):
            for x in (TX - 4, TX + 4):
                k.soft(x, y, z, YELLOW)
        for i in range(9):
            if y < 44:
                k.soft(TX - 4 + i, y + i, TZ - 3, GRAY).soft(TX + 4 - i, y + i, TZ + 3, GRAY)
    mid = round(ya(TX))
    for z in range(ZA - 1, ZB + 6):
        for x in range(TX - 1, TX + 2):
            if not ZA <= z < ZA + 5 and not ZB <= z < ZB + 5:
                k.set(x, mid, z, 'spruce_planks').air(x, mid + 1, z, x, mid + 3, z)
    for x in range(TX - 3, TX + 4):
        for z in range(TZ - 2, TZ + 3):
            k.set(x, mid, z, 'spruce_planks' if x % 3 else 'stripped_spruce_log[axis=z]')
            k.set(x, 36, z, 'spruce_planks' if x % 3 else 'stripped_spruce_log[axis=z]')
    k.fill(TX + 3, mid + 1, TZ, TX + 3, 36, TZ, 'air').ladder(TX + 3, TZ, mid + 1, 36, 'west', GRAY).air(TX + 3, 37, TZ, TX + 3, 38, TZ)
    k.set(TX - 3, mid + 1, TZ - 2, 'barrel[facing=up]').set(TX - 3, mid + 2, TZ - 2, LAMP)
    for side, z in (('south', TZ + 4), ('north', TZ - 4)):
        k.fill(TX - 14, 37, z, TX + 14, 53, z, BLACK).frame(TX - 14, 37, z, TX + 14, 53, z, YELLOW)
        k.print_('TONS', TX, 47, z, side, 'white_concrete')
        k.print_('ALL', TX, 38 if False else 39, z, side, 'orange_concrete')
    for x in (TX - 14, TX + 14):
        k.fill(x, 38, TZ - 3, x, 52, TZ + 3, GRAY).fill(x, 44, TZ - 2, x, 46, TZ + 2, 'air')
    k.fill(TX - 13, 53, TZ - 3, TX + 13, 53, TZ + 3, GRAY).fill(TX - 13, 36, TZ - 3, TX - 4, 36, TZ + 3, GRAY).fill(TX + 4, 36, TZ - 3, TX + 13, 36, TZ + 3, GRAY)
    k.loot(TX - 9, 37, TZ - 2, 'south', kind='barrel').set(TX + 9, 37, TZ, LIT).set(TX - 11, 37, TZ, LIT).set(TX + 7, 37, TZ + 2, 'spruce_stairs[facing=south]').set(TX - 4, 37, TZ + 2, 'crafting_table')
    k.note(TX - 7, 37, TZ + 2, 'Count', 'The board has room for one word and this is the word it has.', 'We changed it to SOME once. In the morning it had been changed back.', facing='north')

    # the house at the head of the first belt
    def house(x0, x1, z0, z1, y, door):
        """A tin house on the frame. door is the side it is open to."""
        k.fill(x0, y - 1, z0, x1, y - 1, z1, PLATE)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                for h in range(6):
                    post = x in (x0, x1) and z in (z0, z1)
                    k.set(x, y + h, z, 'air' if not edge else YELLOW if post or h == 5 else 'light_gray_concrete' if (x + z) % 2 else GRAY)
                k.set(x, y + 6 + (1 if (z - z0) * 2 < (z1 - z0) else 0), z, 'weathered_cut_copper' if x % 3 else 'oxidized_cut_copper')
        for z in ((z0 + z1) // 2,):
            for x in (x0, x1):
                k.fill(x, y + 2, z - 1, x, y + 3, z + 1, 'gray_stained_glass_pane')
        zz = z1 if door == 'south' else z0
        mx = (x0 + x1) // 2
        k.air(mx - 1, y, zz, mx, y + 2, zz).fill(mx + 2, y + 2, zz, x1 - 1, y + 3, zz, 'gray_stained_glass_pane')
        k.lamps(y + 4, (mx, (z0 + z1) // 2))
    y = HIGH + 1
    house(R - 12, R - 2, ZA - 11, ZA - 5, y, 'south')
    for x in range(R - 12, R - 1):
        for z in range(ZA - 4, ZA - 1):
            k.set(x, y - 1, z, PLATE).air(x, y, z, x, y + 3, z)
    for x in (R - 11, R - 3):
        tie(k, (x, y - 2, ZA - 11), (x, y - 9, ZA - 5), 'light_gray_concrete')
    k.console(R - 11, y, ZA - 10, 'south', 4).bed(R - 4, y, ZA - 9, 'north', 'gray').set(R - 5, y, ZA - 10, 'barrel[facing=up]').set(R - 5, y + 1, ZA - 10, 'candle[candles=2,lit=true]').set(R - 11, y, ZA - 7, 'crafting_table')
    k.note(R - 5, y, ZA - 6, 'Belt Head Log', 'Tonnage so far: all of it. The heap has not grown. We asked where it goes and the belt had no answer.',
           'The man in the hut says every shift ends the same way. The belt stops and somebody walks past and then it starts again with more on it.', facing='west')
    # and the one at the head of the other, which has no walk to it
    house(L + 2, L + 13, ZB + 6, ZB + 13, y, 'north')
    for x in range(L + 1, L + 15):
        k.set(x, y - 1, ZB + 5, PLATE).air(x, y, ZB + 5, x, y + 3, ZB + 5)
        k.air(x, y, ZB + 4, x, y + 3, ZB + 4)
    for x in (L + 3, L + 12):
        tie(k, (x, y - 2, ZB + 13), (x, y - 12, ZB + 5), 'light_gray_concrete')
    k.loot(L + 4, y, ZB + 12, 'north').set(L + 3, y, ZB + 10, 'barrel[facing=up]').set(L + 3, y + 1, ZB + 10, LAMP).set(L + 10, y, ZB + 12, 'orange_wool').set(L + 11, y, ZB + 12, 'spruce_stairs[facing=east]').set(L + 11, y, ZB + 9, SEAT).set(L + 11, y, ZB + 10, 'lever[face=floor,facing=north]')
    k.note(L + 8, y, ZB + 12, 'The other end', 'There was never a walk along this one. Whoever drew it knew that nobody would have to come here twice.', 'Everything that goes past the window has been past the window.', facing='north')

    # the hut in the heap
    hx, hz = 21, 38
    for p in cells((hx - 9, 1, hz - 8, hx + 9, 8, hz + 7), lambda x, y, z: math.sqrt(((x - hx) / 8.6) ** 2 + ((z - hz) / 6.4) ** 2 + ((y - 1) / 6.0) ** 2) <= 1):
        k.set(*p, 'air')
    for x in range(hx - 9, hx + 10):
        for z in range(hz - 7, hz + 8):
            if ((x - hx) / 8.6) ** 2 + ((z - hz) / 6.4) ** 2 <= 1:
                k.set(x, 0, z, 'spruce_planks')
    for x in (hx - 5, hx, hx + 5):
        k.fill(x, 1, hz - 5, x, 5, hz - 5, 'stripped_spruce_log[axis=y]').fill(x, 1, hz + 4, x, 4, hz + 4, 'stripped_spruce_log[axis=y]').fill(x, 5, hz - 5, x, 5, hz + 4, 'stripped_spruce_log[axis=z]')
    for x in range(hx - 1, hx + 2):
        for z in range(hz + 3, 56):
            k.air(x, 1, z, x, 3, z).set(x, 0, z, 'spruce_planks' if z < 50 else SPOIL)
    for z in (hz + 6, hz + 9):
        for x in (hx - 2, hx + 2):
            k.fill(x, 1, z, x, 4, z, 'stripped_spruce_log[axis=y]')
        k.fill(hx - 2, 4, z, hx + 2, 4, z, 'stripped_spruce_log[axis=x]')
    k.bed(hx - 6, 1, hz - 1, 'west', 'gray').bed(hx - 6, 1, hz + 2, 'west', 'yellow').set(hx - 7, 1, hz + 1, 'barrel[facing=up]').set(hx - 7, 2, hz + 1, LAMP)
    k.set(hx + 7, 1, hz - 1, 'smoker[facing=west,lit=true]').fill(hx + 7, 2, hz - 1, hx + 7, 14, hz - 1, 'polished_blackstone_wall').set(hx + 7, 1, hz, 'crafting_table').set(hx + 7, 1, hz + 1, 'barrel[facing=up]')
    k.table(hx + 2, 1, hz - 1, 3, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake'), 'spruce_stairs').set(hx - 3, 1, hz - 4, 'barrel[facing=south]').set(hx - 2, 1, hz - 4, 'barrel[facing=up]')
    k.lamps(3, (hx - 3, hz), (hx + 3, hz + 3))
    # from the hut to the foot of the first belt, which starts inside the heap
    for z in range(ZA + 8, hz - 4):
        for x in range(hx - 1, hx + 2):
            k.air(x, 1, z, x, 4, z).set(x, 0, z, 'spruce_planks')
            if z in (24, 29):
                k.fill(x, 5, z, x, 5, z, 'stripped_spruce_log[axis=x]')
    for i in range(4):
        for x in range(hx - 1, hx + 2):
            k.set(x, 1 + i, ZA + 9 - i, 'spruce_stairs[facing=north]').fill(x, 0, ZA + 9 - i, x, i, ZA + 9 - i, 'spruce_planks').air(x, 2 + i, ZA + 9 - i, x, 5 + i, ZA + 9 - i)
    for x in range(L - 3, L + 13):
        y = max(LOW, round(ya(x)))
        for z in range(ZA - 1, ZA + 6):
            for q in range(y + 1, y + 5):
                if k.name(x, q, z) in ('idle_spoil', 'coarse_dirt', 'raw_iron_block'):
                    k.set(x, q, z, 'air')
    for x in range(L - 1, L + 3):
        k.air(x, 5, ZA + 5, x, 8, ZA + 6).set(x, 4, ZA + 6, 'spruce_planks').set(x, 4, ZA + 5, 'spruce_planks')
    for x, z in ((46, 48), (66, 46), (88, 44), (60, 6), (30, 5)):
        k.lamp(x, 1, z, 4, 'iron_bars', foot='polished_andesite')
    for x in range(50, 64):
        for z in range(40, 48):
            if (x + z * 3) % 17 == 0:
                k.set(x, 1, z, k.rng.choice(('barrel[facing=up]', 'raw_iron_block', 'iron_block', 'orange_wool')))
    yard(k, PLATE, lambda x, z: min(54 - abs(x - 54), 27 - abs(z - 27)), 4, stains=((SPOIL, 7, 0.15), ('yellow_concrete', 3, 0.86)))
    k.finish(ground=PLATE)
    return k


# the grease store

def grease_store(c):
    k = Big(c.build('idle_grease_store', (100, 72, 62), 'an oil can with one drop at the end of its spout, which has been about to fall since the day on the drums. The drums stand in the can and are the stair, the way goes on up through the spout, and '
                    'whoever has been in the drop can jump: what lies under it is soft'))
    seed(k, 'can')
    X, Z = 68, 30
    ENAMEL, BRASS, RUST = {'green_concrete': 6, 'green_terracotta': 1}, {'waxed_cut_copper': 3, 'waxed_copper_block': 2}, {'brown_terracotta': 2, 'terracotta': 1}
    body = [(1, 23.0), (3, 23.0), (4, 21.6), (6, 21.4), (20, 19.0), (22, 19.6), (23, 18.0), (27, 14.0), (31, 8.6), (34, 5.4), (37, 4.4), (41, 4.2)]
    for x in range(X - 25, X + 26):
        for z in range(Z - 25, Z + 26):
            r = math.hypot(x - X, z - Z)
            for y in range(0, 42):
                big = table(body, max(1, y))
                if r > big:
                    continue
                if y == 0:
                    k.set(x, y, z, PLATE if r > 16 else 'smooth_stone')
                elif r > big - (1.7 if y < 22 else 2.1) or y in (34, 40) and r > 2.6:
                    a = math.atan2(z - Z, x - X)
                    chip = grain(x, y, z, 2.6) > 0.72 and y < 30
                    k.set(x, y, z, RUST if chip else BRASS if y > 30 or y in (3, 21, 22) else 'smooth_sandstone' if 7 <= y <= 17 and abs((a - 1.571 + math.pi) % TAU - math.pi) < 1.25 or 7 <= y <= 17 and abs((a + 1.571 + math.pi) % TAU - math.pi) < 1.25 else ENAMEL)
                else:
                    k.set(x, y, z, 'air')
    ink(k, X, 8, 61, 'south', lines('OIL'), BLACK, size=2)
    ink(k, X, 8, 0, 'north', lines('OIL'), BLACK, size=2)
    # its grip and the lever one pumps it with
    grip = smooth([(X + 19, 7, Z), (X + 27, 10, Z), (X + 28, 20, Z), (X + 22, 29, Z), (X + 9, 32, Z)], 8)
    wire(k, grip, 1.5, {BLACK: 4, GRAY: 1})
    wire(k, smooth([(X + 6, 38, Z), (X + 16, 40, Z), (X + 24, 37, Z), (X + 28, 31, Z)], 6), 1.1, STEEL)
    k.lump((X + 24, 26, Z - 3, X + 31, 33, Z + 3), lambda x, y, z: math.dist((x, y, z), (X + 28, 30, Z)) - 2.4, 'red_concrete')

    for y in range(1, 34):
        if y > 14 and k.empty(X + 28, y, Z):
            break
        k.soft(X + 29, y, Z, BLACK).set(X + 30, y, Z, 'ladder[facing=east]')

    # the spout
    TIP = (15, 60)
    spine = smooth([(X, 38, Z), (X - 4, 43, Z), (X - 14, 47.5, Z), (X - 32, 54.4, Z), (TIP[0] + 2, TIP[1] - 0.4, Z), (TIP[0] - 2, TIP[1] + 0.4, Z)], 8)
    n = len(spine)
    for i, (a, b) in enumerate(zip(spine, spine[1:])):
        r = 4.0 - 1.0 * i / n
        bar(k, a, b, r, lambda x, y, z, i=i: 'waxed_exposed_cut_copper' if (x + y) % 9 == 0 else BRASS)
    ways = [(p[0], p[1] - 1.6, p[2]) for p in spine if p[0] < X - 5]
    burrow(k, [(X, 38, Z), (X - 3, 40, Z)] + ways, 1.55, None, high=3)
    climb(k, [(X - 1, 38.5, Z), (X - 3, 40, Z)] + ways, 2.4, 'waxed_cut_copper', head=0)
    for y in range(37, 44):
        for z in (Z - 1, Z, Z + 1):
            k.set(X, y, z, 'air')

    # the drop. It hangs from the end of the spout and there is a room in it
    dx, dy = TIP[0] - 3, 50
    AMBER = {'orange_stained_glass': 4, 'yellow_stained_glass': 1}
    drop = lambda x, y, z, g=0.0: math.hypot(x - dx, z - Z) - table([(43.4, 0), (44, 3.2), (46, 5.2), (49, 6.2), (52, 5.8), (55, 4.4), (58, 3.0), (61.4, 2.2), (62, 0)], y) - g  # noqa: E731
    k.lump((dx - 8, 43, Z - 8, dx + 8, 62, Z + 8), lambda x, y, z: drop(x, y, z) if y > 43.4 else 9, lambda x, y, z: AMBER if drop(x, y, z) > -1.3 or y < 46 else None, soft=True)
    k.hollow((dx - 8, 46, Z - 8, dx + 8, 61, Z + 8), lambda x, y, z: drop(x, y, z, -1.5))
    for x in range(dx - 6, dx + 7):
        for z in range(Z - 6, Z + 7):
            if k.b.grid.get((x, 46, z)) == 'air':
                k.set(x, 46, z, 'honey_block' if math.hypot(x - dx, z - Z) > 2 else 'smooth_sandstone')
    k.air(dx, 59, Z - 1, TIP[0] + 3, 61, Z + 1).fill(dx + 2, 58, Z - 1, TIP[0] + 3, 58, Z + 1, 'waxed_copper_block')
    for y in range(47, 59):
        k.set(dx + 2, y, Z, 'waxed_copper_block').set(dx + 1, y, Z, 'ladder[facing=west]')
    k.loot(dx - 3, 47, Z, 'east').set(dx - 2, 47, Z - 3, 'ochre_froglight[axis=y]')
    k.note(dx, 47, Z + 3, 'The last one', 'It has been about to fall since the day on the drums. We have a chair put out for it.', 'You can get down from here by the quick way. We put something under it that is good for that. Aim for the middle.', facing='north')
    k.air(dx - 7, 47, Z - 1, dx - 4, 49, Z + 1).set(dx - 5, 46, Z, 'honey_block').set(dx - 5, 46, Z - 1, 'honey_block').set(dx - 5, 46, Z + 1, 'honey_block')
    # what lies under it, and the chair
    for x in range(0, 30):
        for z in range(Z - 15, Z + 16):
            r = math.hypot(x - dx, (z - Z) * 0.95) + 0.9 * math.sin(math.atan2(z - Z, x - dx) * 5)
            if r < 8.6:
                k.set(x, 0, z, 'slime_block' if r < 7.2 else 'honey_block')
            elif r < 12 and x > 0:
                k.set(x, 0, z, 'black_concrete' if grain(x, 0, z, 2) > -0.1 else 'gray_concrete')
    k.set(dx + 12, 1, Z + 4, 'spruce_stairs[facing=east]').set(dx + 12, 1, Z + 6, 'barrel[facing=up]').set(dx + 12, 2, Z + 6, LAMP)

    # inside: a pool in the middle and the drums, every one a little higher than the one before it
    for x in range(X - 9, X + 10):
        for z in range(Z - 9, Z + 10):
            r = math.hypot(x - X, z - Z)
            if r < 7.4:
                k.set(x, 0, z, 'honey_block' if r > 1.6 else 'waxed_copper_block')
            elif r < 8.8:
                k.set(x, 1, z, 'smooth_stone_slab[type=bottom]')
    first = 1.95
    count = 19
    for i in range(count):
        a = first + i * TAU / 21.0
        cx, cz = X + 15.4 * math.cos(a), Z + 15.4 * math.sin(a)
        top = 1 + i
        tone = ('blue_concrete', 'red_concrete', 'yellow_concrete', 'light_gray_concrete')
        for x in range(round(cx) - 4, round(cx) + 5):
            for z in range(round(cz) - 4, round(cz) + 5):
                if math.hypot(x - cx, z - cz) <= 2.75 and math.hypot(x - X, z - Z) < table(body, min(22, max(1, top))) - 1.2:
                    for y in range(1, top + 1):
                        m = (top - y) % 6
                        k.set(x, y, z, GRAY if m in (0, 5) and math.hypot(x - cx, z - cz) > 1.9 else tone[(i + (top - y) // 6) % 4])
                    k.air(x, top + 1, z, x, top + 4, z)
        if i % 4 == 1:
            k.set(round(cx), top + 1, round(cz), 'lantern') if i > 3 else None
    a = first + (count - 1) * TAU / 21.0
    lx, lz = X + 15.4 * math.cos(a), Z + 15.4 * math.sin(a)
    high = count
    for q in range(60):
        t = q / 59
        for w in (-0.6, 0.6):
            px, pz = lx + (X + 1 - lx) * t + w * math.sin(a), lz + (Z - lz) * t - w * math.cos(a)
            if math.hypot(px - X, pz - Z) > 1.4:
                k.set(px, high, pz, 'spruce_planks').air(round(px), high + 1, round(pz), round(px), high + 3, round(pz))
    # the pipe it drinks through, with a ladder that has lost its lower half
    for y in range(1, 37):
        for ddx, ddz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if y < high - 2:
                k.set(X + ddx, y, Z + ddz, BRASS)
    k.fill(X - 1, high - 2, Z - 1, X + 1, high - 1, Z + 1, BRASS)
    for x in range(X - 2, X + 3):
        for z in range(Z - 2, Z + 3):
            k.set(x, high, z, 'spruce_planks') if math.hypot(x - X, z - Z) < 2.6 else None
    k.air(X, high + 1, Z - 1, X, 37, Z + 1)
    for y in range(high + 1, 39):
        k.set(X, y, Z - 1, BRASS).set(X, y, Z, 'ladder[facing=south]')
    k.set(X, 38, Z - 1, BRASS).air(X - 1, 39, Z - 1, X + 1, 42, Z + 1)
    for x in (X - 1, X, X + 1):
        for z in (Z - 1, Z, Z + 1):
            if (x, z) != (X, Z):
                k.set(x, 38, z, BRASS)
    k.note(X + 4, 1, Z + 10, 'Grease Book', 'Every drum is dated the same day. We opened one to check the date against the grease. The grease was warm.',
           'Do not use the wrong drum. There is no wrong drum. We have written this down anyway.', facing='north')
    k.set(X + 7, 1, Z + 9, 'barrel[facing=up]').set(X + 7, 2, Z + 9, LAMP).loot(X + 9, 1, Z + 7, 'west', kind='barrel').set(X + 10, 1, Z + 5, 'crafting_table').set(X + 10, 1, Z + 4, 'smithing_table')
    k.bed(X + 10, 1, Z - 3, 'north', 'gray').set(X + 11, 1, Z - 2, 'barrel[facing=up]')
    for y, r in ((14, 9.0), (18, 6.0)):
        for i in range(5):
            q = TAU * i / 5 + y
            hung(k, X + r * math.cos(q), y, Z + r * math.sin(q), HANG, CHAIN)
    # the door is a place where it has rusted through
    a = 1.18
    for i in range(12, 27):
        for w in range(-2, 3):
            px, pz = round(X + i * math.cos(a) - w * math.sin(a)), round(Z + i * math.sin(a) + w * math.cos(a))
            if i > 17:
                k.air(px, 1, pz, px, 5 - abs(w), pz)
            k.set(px, 0, pz, PLATE)
    for i in range(18, 25):
        for w in (-4, -3, 3, 4):
            px, pz = round(X + i * math.cos(a) - w * math.sin(a)), round(Z + i * math.sin(a) + w * math.cos(a))
            for y in range(1, 7):
                if k.name(px, y, pz) in ('green_concrete', 'green_terracotta', 'smooth_sandstone', 'waxed_cut_copper', 'waxed_copper_block') and (w * w + y) % 3:
                    k.set(px, y, pz, RUST)
    for x, z in ((X - 14, 58), (X + 16, 57), (34, 48), (30, 12), (50, 8)):
        k.lamp(x, 1, z, 4, 'iron_bars', foot='polished_andesite')
    for x, z, h, t in ((40, 14, 5, 0), (45, 11, 4, 1), (44, 18, 3, 2), (92, 50, 5, 3), (87, 54, 3, 1)):
        for y in range(1, h + 1):
            k.disc(x, y, z, 2, GRAY if y in (1, h) else ('blue_concrete', 'red_concrete', 'yellow_concrete', 'light_gray_concrete')[t])
    yard(k, PLATE, lambda x, z: max(29 - math.hypot(x - X, z - Z), min(17 - math.hypot(x - dx - 3, z - Z), 99), 13 - abs(z - Z) if dx < x < X else -9), 4, stains=((SPOIL, 6, 0.3), (YELLOW, 3, 0.86), (BLACK, 3, 0.8)))
    k.finish(ground=PLATE)
    return k


# the gantry, the keeper's

def gantry(c):
    k = Big(c.build('idle_gantry', (106, 92, 98), 'the ring the biggest machine turns on, and over it the levers that work it. The one with the red knob stops everything when a hand lets go of it. There is no hand. Somebody has hung his lunch box on it, and '
                    'that has been enough'))
    seed(k, 'levers')
    CX, CZ, R = 53, 62, 25.4
    # the ring, with its teeth
    for x in range(106):
        for z in range(98):
            d, a = math.hypot(x - CX, z - CZ), math.atan2(z - CZ, x - CX)
            if d <= R:
                spoke = abs((a * 8 / TAU + 0.5) % 1 - 0.5) * d * TAU / 8 < 0.9 and 8 < d < 20
                k.set(x, 0, z, hazard(int(a * 24), 0) if 22.4 < d <= 24.2 else GRAY if spoke or 19.4 < d < 20.6 or 7 < d < 8.2 else 'iron_block' if d < 3 or 12.6 < d < 14.6 and abs((a * 16 / TAU) % 1 - 0.5) < 0.09 else PLATE)
            elif d <= R + 5.4:
                tooth = (a * 26 / TAU) % 1 < 0.52
                k.set(x, 0, z, GRAY)
                if tooth:
                    k.fill(x, 1, z, x, 3 if d < R + 4.4 else 2, z, DARKST)

    # the desk the levers stand in
    X0, X1, Z0, Z1 = 5, 100, 5, 26
    roof = lambda z: 15 - (z - Z0) * 0.24  # noqa: E731
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            e = brick((x - (X0 + X1) / 2, 0, z - (Z0 + Z1) / 2), (X1 - X0) / 2, 5, (Z1 - Z0) / 2, 4)
            if e > 0:
                continue
            top = round(roof(z))
            for y in range(0, top + 1):
                shell = e > -1.6 or y in (0, top)
                seam = x % 19 == 5 or y == 5
                k.set(x, y, z, ((GRAY if seam and e > -1.6 else PLATE) if y else PLATE) if shell else 'air')
            if e > -1.2 and z > Z1 - 3:
                k.set(x, top, z, hazard(x, 0))
    for x in range(X0 + 6, X1 - 4, 8):
        k.fill(x, 0, Z0 - 1, x, 14, Z0 - 1, GRAY).set(x, 13, Z0 - 2, 'light_gray_concrete')
    for y, what in ((4, 'waxed_copper_block'), (7, 'light_gray_concrete'), (10, YELLOW)):
        bar(k, (X0 + 5, y, Z0 - 2), (X1 - 5, y, Z0 - 2), 0.8, what)
    for i, x in enumerate((13, 27, 69, 81, 93)):
        for u in range(-3, 4):
            for v in range(-3, 4):
                d = math.hypot(u, v)
                if d <= 3.3:
                    k.set(x + u, 4 + v, Z1 + 1, YELLOW if d > 2.4 else 'red_concrete' if (u, v) in ((0, 0), (1, 1), (0, 1))[:3] and i % 2 or (u, v) in ((0, 0), (-1, 1)) and not i % 2 else 'white_concrete')
    # lamps along its front. All of them are on
    for x in range(X0 + 6, X1 - 4, 6):
        k.set(x, 8, Z1, LIT).set(x - 1, 8, Z1, BLACK).set(x + 1, 8, Z1, BLACK).set(x, 9, Z1, BLACK).set(x, 7, Z1, BLACK)

    def quadrant(cx, r, wide=2):
        """The round plate a lever moves over, with a slot in it."""
        for x in range(math.floor(cx - r), math.ceil(cx + r) + 1):
            for y in range(10, 10 + math.ceil(r) + 1):
                d = math.hypot(x - cx, y - 10)
                if d <= r:
                    for z in range(15 - wide, 16 + wide):
                        k.set(x, y, z, (YELLOW if d > r - 1.4 else GRAY) if abs(z - 15) == wide else (BLACK if d < r - 1.4 else 'air') if z == 15 else DARKST)
    BIG, PIV, TAN = 42, 12, math.tan(math.radians(24))
    axis = lambda y: (BIG + (y - PIV) * TAN, 15)  # noqa: E731
    KX, KY = round(axis(77)[0]), 77
    quadrant(BIG, 14, 3)
    for cx, lean, high, tone, r in ((15, -14, 40, 'black_concrete', 4.0), (26, 10, 34, 'green_concrete', 3.6), (84, -8, 30, 'yellow_concrete', 3.4), (94, 12, 36, 'black_concrete', 3.8)):
        quadrant(cx, 8 if cx != 26 else 7, 2)
        t = math.tan(math.radians(lean))
        bar(k, (cx, 10, 15), (cx + (high - 10) * t, high, 15), 1.25, STEEL)
        k.lump((cx - 10, 11, 6, cx + 10, 26, 25), lambda x, y, z, cx=cx, t=t: math.hypot(x - cx - (y - 12) * t, z - 15) - table([(12, 8.2), (22, 1.3)], y) if y <= 22 else 9, lambda x, y, z: BLACK if y % 2 else 'gray_concrete')
        k.lump((0, high - 6, 8, 105, high + 7, 22), lambda x, y, z, cx=cx, t=t, high=high, r=r: math.dist((x, y, z), (cx + (high + 1 - 10) * t, high + 1, 15)) - r, tone)
    # RUN and STOP
    k.fill(BIG + 14, 11, Z1 - 1, BIG + 28, 17, Z1 - 1, BLACK).fill(BIG - 32, 11, Z1 - 1, BIG - 14, 17, Z1 - 1, BLACK)
    k.print_('RUN', BIG + 21, 12, Z1 - 1, 'south', 'lime_concrete')
    k.print_('STOP', BIG - 23, 12, Z1 - 1, 'south', 'red_concrete')
    for x in range(BIG - 32, BIG + 29):
        if not k.empty(x, 11, Z1 - 1):
            k.fill(x, 9, Z1 - 1, x, 10, Z1 - 1, DARKST)

    # the dead man's handle, with a stair round it all the way up into the knob
    for y in range(12, 72):
        ax, az = axis(y)
        for x in range(int(ax) - 4, int(ax) + 5):
            for z in range(11, 20):
                if math.hypot((x - ax) * 0.92, z - az) <= 1.75:
                    k.set(x, y, z, STEEL)
    k.lump((KX - 11, KY - 10, 4, KX + 11, KY + 11, 26), lambda x, y, z: math.dist((x, y, z), (KX, KY, 15)) - 8.9, lambda x, y, z: 'red_stained_glass' if abs(y - KY) < 1.6 and math.dist((x, y, z), (KX, KY, 15)) > 7.4 and (x + z) % 5 else 'red_concrete')
    k.hollow((KX - 9, KY - 8, 6, KX + 9, KY + 9, 24), lambda x, y, z: max(math.dist((x, y, z), (KX, KY, 15)) - 7.3, KY - 3 - y))
    for x in range(KX - 7, KX + 8):
        for z in range(8, 23):
            if math.dist((x, KY - 3, z), (KX, KY, 15)) <= 7.4:
                k.set(x, KY - 4, z, 'spruce_planks' if (x + z) % 4 else 'red_wool')
    k.lump((KX - 12, 64, 8, KX + 8, KY - 6, 22), lambda x, y, z: math.hypot(x - axis(y)[0], z - 15) - table([(66, 2.2), (67, 4.4), (69, 4.4), (70, 3.4), (72, 3.4)], y) if 66 <= y <= 70 else 9, 'iron_block')
    for x in range(BIG + 5, BIG + 13):
        for z in (12, 13, 14):
            k.fill(x, 13, z, x, min(23, 23 - max(0, x - BIG - 9) * 3), z, DARKST)
    twine(k, axis, 2.0, 4.5, 24.5, KY - 3, 6.4, -1.75, 'polished_andesite_slab', clear=3)
    y = KY - 3
    k.loot(KX - 1, y, 20, 'north').set(KX - 3, y, 20, 'barrel[facing=up]').set(KX - 3, y + 1, 20, LAMP).set(KX + 2, y, 20, 'spruce_stairs[facing=south]').set(KX - 5, y, 13, 'barrel[facing=up]').set(KX - 5, y + 1, 13, 'candle[candles=2,lit=true]')
    k.note(KX + 3, y, 11, 'Hold', 'There is a label on the inside as well. It says the same thing. We have held it for one shift each and it did not feel like holding a lever.',
           'It felt like holding a hand. So we let go very carefully, and nothing stopped, because of the lunch box.', facing='south')
    k.lamps(KY + 3, (KX, 15), light=HANG)

    # the label on it
    k.fill(35, 41, 15, 53, 49, 15, 'smooth_sandstone').print_('HOLD', 44, 43, 15, 'south', 'red_concrete').print_('HOLD', 44, 43, 15, 'north', 'red_concrete') if False else None
    for x in range(30, 50):
        for yy in range(36, 46):
            if not (x in (30, 49) and yy in (36, 45)):
                k.soft(x, yy, 21, 'smooth_sandstone' if (x + yy) % 9 else 'cut_sandstone')
    k.print_('HOLD', 40, 38, 21, 'south', 'red_concrete')
    tie(k, (45, 45, 21), (axis(52)[0] - 1, 53, 17), 'white_wool')

    # and what hangs on it
    LX, LY = KX + 9, 40
    TIN = {'light_blue_concrete': 5, 'light_blue_terracotta': 1}
    can = lambda x, y, z, g=0.0: brick((x - LX, y - LY, z - 15), 12.5 + g, 8.5 + g, 7.0 + g, 3.0)  # noqa: E731
    k.lump((LX - 14, LY - 10, 6, LX + 14, LY + 10, 24), can, lambda x, y, z: ('iron_block' if y in (LY + 2, LY + 3) else TIN) if can(x, y, z) > -1.5 else None)
    k.hollow((LX - 12, LY - 8, 8, LX + 12, LY + 8, 22), lambda x, y, z: can(x, y, z, -1.5))
    for s in (-1, 1):
        k.fill(LX + s * 7 - 1, LY, 23 if True else 22, LX + s * 7 + 1, LY + 5, 23, 'iron_block')
    ink(k, LX, LY - 6, 60, 'south', lines('HALE'), 'white_concrete', deep=50)
    wire(k, smooth([(LX - 7, LY + 8, 15), (LX - 6, LY + 13, 15), (LX + 6, LY + 13, 15), (LX + 7, LY + 8, 15)], 6), 0.9, 'iron_block')
    top = KY - 4
    sx = KX + 5
    for yy in range(LY + 8, KY + 1):
        k.set(sx + 1, yy, 15, 'brown_wool').set(sx + 1, yy, 14, 'brown_wool')
    for yy in range(LY - 7, KY - 3):
        k.set(sx, yy, 15, 'ladder[facing=west]')
        if yy < LY + 8:
            k.set(sx + 1, yy, 15, 'iron_block')
    k.air(sx, KY - 3, 15, sx, KY - 1, 15).set(sx + 1, KY - 3, 15, 'red_concrete').set(sx + 1, KY - 3, 14, 'air').set(sx + 1, KY - 2, 15, 'air').set(sx + 1, KY - 2, 14, 'air').set(sx + 1, KY - 1, 14, 'air').set(sx + 1, KY - 1, 15, 'air').set(sx + 1, KY, 14, 'air').set(sx + 1, KY, 15, 'air')
    fy = LY - 7
    for x in range(LX - 11, LX + 12):
        for z in range(9, 22):
            if k.b.grid.get((x, fy, z)) == 'air':
                k.set(x, fy - 1, z, 'white_wool' if (x + z) % 2 else 'light_blue_wool')
    for x in range(LX + 3, LX + 11):
        for z in range(9, 16):
            for q, what in enumerate((CRUMB, 'lime_concrete', 'red_concrete' if (x + z) % 3 else 'yellow_concrete', CRUMB)):
                if not (x + z > LX + 24):
                    k.soft(x, fy + q, z, what)
    k.lump((LX + 2, fy, 15, LX + 11, fy + 7, 22), lambda x, y, z: math.dist((x, y * 1.05, z), (LX + 6.5, (fy + 2.4) * 1.05, 18.4)) - 2.9, 'red_concrete', soft=True)
    k.set(LX + 6, fy + 5, 18, 'stripped_spruce_log[axis=y]')
    for i, z in enumerate((9, 10, 11)):
        k.fill(LX + 2, fy, z, LX + 2, fy + i, z, CRUMB)
    for x in range(LX + 9, LX + 13):
        for z in range(8, 23):
            for q in range(4):
                if k.b.grid.get((x, fy + q, z)) == 'air':
                    k.set(x, fy + q, z, 'white_wool')
    k.loot(LX - 9, fy, 17, 'east', kind='barrel').set(LX - 9, fy, 11, 'barrel[facing=up]').set(LX - 9, fy + 1, 11, LAMP).lamps(LY + 3, (LX - 6, 13), (LX + 2, 18), light=HANG)
    k.note(LX - 6, fy, 20, 'His lunch', 'Cheese and something green, and an apple. It is as heavy as a hand, near enough.', 'He has not been back for it. Do not eat it. We mean that for the lever, not for him.', facing='north')

    # in the desk: the ends of the levers, the rods and somebody's beds
    k.air(BIG + 3, 1, Z1 - 3, BIG + 8, 5, Z1 + 1)
    for x in (BIG + 2, BIG + 9):
        k.fill(x, 1, Z1, x, 6, Z1, YELLOW)
    k.fill(BIG + 2, 6, Z1, BIG + 9, 6, Z1, YELLOW)
    for x in range(X0 + 2, X1 - 1):
        for z in range(Z0 + 2, Z1 - 1):
            k.set(x, 0, z, PLATE if (x // 4 + z // 4) % 2 else GRAY)
    for z in (9, 21):
        bar(k, (X0 + 8, 9, z), (X1 - 8, 9, z), 0.8, STEEL)
    for cx in (15, 26, BIG, 84, 94):
        bar(k, (cx, 10, 15), (cx - 3, 2, 15), 1.2, STEEL)
        k.wheel(cx - 3, 5, 9, 3, 'z', 'iron_block', GRAY, 'iron_block')
        for z in range(9, 22):
            k.set(cx - 3, 4, z, 'iron_block') if z != 9 else None
    for i, x in enumerate((60, 64, 68)):
        k.bed(x, 1, 9, 'north', ('yellow', 'gray', 'orange')[i]).set(x + 1, 1, 8, 'barrel[facing=up]')
        k.set(x + 1, 2, 8, LAMP if i % 2 == 0 else 'potted_fern')
    k.table(62, 1, 17, 4, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake', 'potted_dead_bush'), 'spruce_stairs').set(72, 1, 8, 'smoker[facing=south,lit=true]').set(73, 1, 8, 'crafting_table').set(76, 1, 10, 'barrel[facing=up]').set(77, 1, 10, 'barrel[facing=south]').set(76, 2, 10, 'barrel[facing=up]')
    k.lamps(6, (52, 18), (66, 14), (76, 18), (34, 18), (20, 12), (90, 18))
    # up on to the desk: a stair inside, out through a hatch behind the big quadrant
    k.flight(BIG + 6, 1, 8, 'east' if False else 'west', 14, 2, 'polished_andesite_stairs') if False else None
    hx = BIG + 16
    n = round(roof(9))
    for i in range(n):
        for z in (8, 9):
            k.set(hx - i, 1 + i, z, 'polished_andesite_stairs[facing=west]').air(hx - i, 2 + i, z, hx - i, min(20, 5 + i), z)
            if i:
                k.soft(hx - i, i, z, 'polished_andesite_stairs[facing=east,half=top]')
    k.air(hx - n - 1, n + 1, 8, hx - n, n + 4, 9)
    # the first steps of the stair round the lever start on the plate it moves over
    qx = BIG
    for i in range(12):
        for z in (10, 11):
            k.set(BIG - 13 + i, 14 + i, z, 'polished_andesite_stairs[facing=east]').fill(BIG - 13 + i, 13, z, BIG - 13 + i, 13 + i, z, DARKST).air(BIG - 13 + i, 15 + i, z, BIG - 13 + i, 18 + i, z) if 14 + i < 25 else None
    for x in range(BIG - 3, BIG + 6):
        for z in range(10, 14):
            k.set(x, 24, z, 'polished_andesite').air(x, 25, z, x, 28, z) if k.name(x, 25, z) not in ('iron_block', 'polished_andesite_slab') else None
    k.fill(BIG - 3, 14, 11, BIG + 5, 23, 11, DARKST)
    k.note(CX - 4, 1, CZ + 27, 'Deck Log', 'The control is at the back. It is a lever with a red knob and a note on it that says Hold. It stops the machine when somebody lets go of it. Nobody has been holding it.',
           'The machine has no temper at all. It has been told to run and nobody has told it to stop. The one control that would is waiting for a hand.', facing='south')
    for a in range(12):
        q = TAU * (a + 0.25) / 12
        x, z = round(CX + (R + 8) * math.cos(q)), round(CZ + (R + 8) * math.sin(q))
        if z > Z1 + 2 and 1 < x < 104 and z < 96 and k.empty(x, 1, z):
            k.lamp(x, 1, z, 5, 'iron_bars', foot='polished_andesite', light=LIT if False else 'lantern')
    k.lair((CX, 1, CZ), (CX, 1, CZ + 20))
    yard(k, PLATE, lambda x, z: max(36 - math.hypot(x - CX, z - CZ), min(50 - abs(x - 53), 16 - abs(z - 15))), 4, stains=((SPOIL, 6, 0.25), (YELLOW, 3, 0.86)))
    k.finish(ground=PLATE)
    return k


# the machine, the subject

def the_machine(c):
    k = Big(c.build('idle_the_machine', (108, 78, 62), 'the walking machine out of D-7, stopped in the middle of a step with its engine going. It has bent its neck and put its cab down on the ground with the door open, as if it wanted somebody to get in. '
                    'One goes up the neck into the engine, over its back and out to the wheel it digs with'))
    seed(k, 'machine')
    Z = 30
    HULL = {PLATE: 8, 'smooth_stone': 1}
    # the hull with its engine
    hx, hy = 50, 33
    shell = lambda x, y, z: brick((x - hx, y - hy, z - Z), 17.5, 9.5, 12.5, 4.0)  # noqa: E731
    for x in range(hx - 19, hx + 20):
        for y in range(hy - 11, hy + 12):
            for z in range(Z - 14, Z + 15):
                e = shell(x, y, z)
                if e > 0:
                    continue
                band = y in (hy + 4, hy + 5)
                rib = (x - hx) % 9 == 0
                louvre = hy - 5 <= y <= hy + 1 and y % 2 and abs(x - hx) % 9 in (3, 4, 5, 6) and abs(z - Z) > 10
                k.set(x, y, z, (hazard(x, 0) if band else GRAY if rib or louvre else HULL) if e > -1.5 else 'air')
    for s in (-1, 1):
        for x in range(hx - 14, hx + 15):
            if (x - hx) % 9 == 0:
                k.fill(x, hy - 7, Z + s * 13, x, hy + 7, Z + s * 13, GRAY)
    F0, F1, TOP = hy - 9, hy + 1, hy + 9   # the blocks of the engine floor, of the gallery and of the roof
    for x in range(hx - 16, hx + 17):
        for z in range(Z - 11, Z + 12):
            if shell(x, F0, z) <= 0:
                k.set(x, F0, z, PLATE if (x + z) % 7 else GRAY)
            if shell(x, F1, z) < -1.5 and (z > Z + 5 or x > hx + 9 or x < hx - 11):
                k.set(x, F1, z, 'polished_andesite')
            if shell(x, TOP, z) <= 0:
                k.set(x, TOP, z, PLATE if (x * 3 + z) % 11 else GRAY)
    # the engine: a block with six pistons, a flywheel and a stove pipe for each side
    k.fill(hx - 9, F0 + 1, Z - 7, hx + 6, F0 + 4, Z - 1, DARKST).fill(hx - 9, F0 + 5, Z - 6, hx + 6, F0 + 5, Z - 2, YELLOW)
    for i in range(6):
        x = hx - 8 + i * 3
        up = 2 + round(1.6 * math.sin(i * 1.7) + 1)
        k.fill(x, F0 + 6, Z - 5, x + 1, F0 + 6 + up, Z - 3, 'iron_block').fill(x, F0 + 7 + up, Z - 5, x + 1, F0 + 7 + up, Z - 3, 'waxed_copper_block')
    k.wheel(hx + 9, F0 + 6, Z - 4, 5, 'x', DARKST, 'iron_block', YELLOW, thick=2)
    k.fill(hx + 7, F0 + 5, Z - 4, hx + 10, F0 + 6, Z - 4, 'iron_block')
    for s in (0, 1):
        x = hx - 12 - s * 4
        k.fill(x, F0 + 4, Z - 8, x + 1, TOP + 10 - s * 3, Z - 7, 'gray_concrete').fill(x, TOP + 6 - s * 3, Z - 8, x + 1, TOP + 6 - s * 3, Z - 7, YELLOW)
        for dx in (0, 1):
            for dz in (0, 1):
                k.set(x + dx, TOP + 11 - s * 3, Z - 8 + dz, 'campfire[lit=true]' if (dx + dz) % 2 == 0 else 'black_concrete')
    for y in (F0 + 8, F0 + 9):
        k.set(hx - 3, y, Z + 3, 'air')
    k.console(hx - 4, F0 + 1, Z + 9, 'north', 5).set(hx + 4, F0 + 1, Z + 9, 'smoker[facing=north,lit=true]').set(hx + 5, F0 + 1, Z + 9, 'crafting_table').set(hx + 7, F0 + 1, Z + 9, 'barrel[facing=up]').set(hx + 7, F0 + 2, Z + 9, LAMP)
    k.lamps(F0 + 6, (hx - 6, Z + 3), (hx + 4, Z + 3)).lamps(TOP - 3, (hx - 6, Z + 8), (hx + 4, Z + 8), (hx + 12, Z), (hx - 13, Z + 2))
    k.zone('subject', hx - 9, F0 + 1, Z + 1, hx + 6, F0 + 5, Z + 7)
    # down from the gallery to the engine
    n = F1 - F0
    for i in range(n):
        for z in (Z + 3, Z + 4):
            k.set(hx + 9 - i, F1 - i, z, 'polished_andesite_stairs[facing=east]').air(hx + 9 - i, F1 - i + 1, z, hx + 9 - i, F1 - i + 3, z)
            k.soft(hx + 9 - i, F1 - i - 1, z, 'polished_andesite_stairs[facing=west,half=top]') if i < n - 1 else None
    for x in range(hx - 10, hx + 9):
        k.soft(x, F1 + 1, Z + 6, 'iron_bars') if x % 5 else k.set(x, F1 + 1, Z + 6, 'light_gray_concrete')
    k.bed(hx - 4, F1 + 1, Z + 9, 'west', 'yellow').bed(hx - 8, F1 + 1, Z + 9, 'west', 'gray').set(hx - 6, F1 + 1, Z + 9, 'barrel[facing=up]').set(hx - 6, F1 + 2, Z + 9, 'candle[candles=2,lit=true]').set(hx - 2, F1 + 1, Z + 9, 'orange_wool')
    k.loot(hx + 14, F1 + 1, Z - 6, 'west', kind='barrel').set(hx + 14, F1 + 1, Z - 4, 'barrel[facing=up]').set(hx + 14, F1 + 1, Z + 6, 'barrel[facing=up]')
    # up through the roof
    k.air(hx - 14, F1 + 1, Z, hx - 14, TOP, Z).ladder(hx - 14, Z, F1 + 1, TOP, 'east', DARKST)

    # legs. Three stand and one is in the air over the print it has left
    def leg(x, s, lift, bend):
        hip, knee, foot = (x, hy - 1, Z + s * 13), (x + bend, hy + 3 - abs(bend) * 0.3, Z + s * 23), (x - bend * 0.6, 4 + lift, Z + s * 23.5)
        k.lump((x - 6, hy - 7, Z + s * 13 - 3, x + 6, hy + 5, Z + s * 13 + 3), lambda a, b, d: max(math.hypot(a - x, b - hy + 1) - 4.6, abs(d - Z - s * 13.5) - 1.6), lambda a, b, d: YELLOW if math.hypot(a - x, b - hy + 1) > 3.4 else DARKST)
        bar(k, hip, knee, 2.3, lambda a, b, d: YELLOW if shell(a, b, d) > 0 else None)
        bar(k, knee, foot, 1.9, YELLOW)
        bar(k, (hip[0], hip[1] - 2.9, hip[2]), (knee[0], knee[1] - 2.9, knee[2]), 0.9, 'iron_block', soft=True)
        k.lump((round(foot[0]) - 6, 3 + lift, round(foot[2]) - 6, round(foot[0]) + 6, 9 + lift, round(foot[2]) + 6), lambda a, b, d: math.hypot(a - foot[0], d - foot[2]) - table([(3 + lift, 4.4), (8 + lift, 1.9)], b), DARKST, soft=True)
        k.lump((round(knee[0]) - 5, round(knee[1]) - 5, round(knee[2]) - 4, round(knee[0]) + 5, round(knee[1]) + 5, round(knee[2]) + 4), lambda a, b, d: max(math.hypot(a - knee[0], b - knee[1]) - 3.3, abs(d - knee[2]) - 2.6), DARKST)
        fx, fz = round(foot[0]), round(foot[2])
        for a in range(fx - 7, fx + 8):
            for d in range(fz - 5, fz + 6):
                if brick((a - fx, 0, d - fz), 7, 3, 5, 2) <= 0 and 0 <= d < 62:
                    k.fill(a, 1 + lift, d, a, 2 + lift, d, BLACK if a % 3 else GRAY)
                    if abs(a - fx) < 5 and abs(d - fz) < 4:
                        k.set(a, 3 + lift, d, YELLOW)
        return fx, fz
    leg(38, -1, 0, 3), leg(62, 1, 0, -4), leg(62, -1, 0, -3)
    fx, fz = leg(38, 1, 7, 4)
    for a in range(fx - 7, fx + 8):
        for d in range(fz - 5, fz + 6):
            if brick((a - fx, 0, d - fz), 7, 3, 5, 2) <= 0 and d < 62:
                k.set(a, 0, d, 'black_concrete' if a % 3 == 0 else MUD)

    # the neck, with a stair in it, and the cab it has put down
    n = 30
    x0, y0 = 93, 4
    for i in range(6, n + 1):
        x, y = x0 - i, y0 + i
        for z in range(Z - 4, Z + 5):
            side = abs(z - Z) == 4
            if side:
                q = i % 8
                for h in (-1, 0, 7, 8):
                    if shell(x, y + h, z) > -1:
                        k.soft(x, y + h, z, YELLOW)
                if shell(x, y + 4, z) > -1:
                    k.soft(x, y + (q if q < 4 else 8 - q) * 1.6 + 0.4, z, GRAY)
            else:
                k.air(x, y + 1, z, x, y + 6, z)
                k.set(x, y, z, 'polished_andesite_stairs[facing=west]' if abs(z - Z) < 2 else BELT if z < Z else GRAY).soft(x, y - 1, z, DARKST)
                if i % 4 == 0 and shell(x, y + 8, z) > 0:
                    k.set(x, y + 8, z, GRAY)
                if abs(z - Z) == 2:
                    k.set(x, y + 1, z, 'iron_bars') if z > Z else k.set(x, y + 1, z, MUD if i % 5 < 3 else 'air')
        if i % 8 == 4 and shell(x, y + 8, Z) > 0:
            k.set(x, y + 8, Z, GRAY).set(x, y + 7, Z, 'iron_bars').set(x, y + 6, Z, HANG)
    for x in range(hx + 9, x0 - n):
        for z in range(Z - 3, Z + 4):
            k.set(x, F1, z, 'polished_andesite').air(x, F1 + 1, z, x, F1 + 4, z)
    cx, cy = 96, 10
    cab = lambda x, y, z: max(brick((x - cx, y - cy, z - Z), 9.6, 8.6, 11.0, 3.2), ((x - cx) * 0.55 + (y - cy) - 9.6) * 0.8)  # noqa: E731
    for x in range(cx - 11, cx + 11):
        for y in range(1, 21):
            for z in range(Z - 13, Z + 14):
                e = cab(x, y, z)
                if e > 0:
                    continue
                front = (x - cx) * 0.55 + (y - cy) > 7.4 or x > cx + 7
                pane = 8 <= y <= 15 and (front and abs(z - Z) < 9 and abs(z - Z) != 3 or abs(z - Z) > 9 and cx - 4 < x < cx + 6 and x != cx + 1)
                inner = e < -1.4
                neck = x < cx - 7 and abs(z - Z) <= 3 and 9 <= y <= 14
                k.set(x, y, z, 'air' if inner and y > 3 or neck else 'light_gray_stained_glass' if pane else hazard(z, y) if x > cx + 7 and y in (3, 4) else YELLOW if y > 4 else DARKST)
    for x in range(cx - 8, cx + 9):
        for z in range(Z - 10, Z + 11):
            if cab(x, 3, z) < 0:
                k.set(x, 3, z, GRAY if (x + z) % 2 else 'polished_andesite')
    for s in (-1, 1):
        # its eyes
        k.lump((cx + 5, 3, Z + s * 8 - 4, cx + 11, 10, Z + s * 8 + 4), lambda x, y, z, s=s: max(math.hypot(y - 6, z - Z - s * 8) - 2.7, abs(x - cx - 9) - 1.2), lambda x, y, z, s=s: 'pearlescent_froglight[axis=x]' if math.hypot(y - 6, z - Z - s * 8) < 1.8 else BLACK)
        k.fill(cx - 5, 18, Z + s * 8, cx - 5, 21, Z + s * 8, 'iron_bars').set(cx - 5, 22, Z + s * 8, LIT)
    for z in range(Z - 3, Z + 4):
        k.set(cx - 4, 19, z, 'light_gray_concrete') if False else None
    # the way in: its door stands open, and a step
    k.air(cx - 3, 4, Z + 9, cx - 1, 7, Z + 12)
    for x in (cx - 4, cx):
        k.fill(x, 4, Z + 11, x, 8, Z + 11, BLACK)
    for i in range(3):
        for x in range(cx - 3, cx):
            k.set(x, 3 - i, Z + 12 + i, 'polished_andesite_stairs[facing=north]').fill(x, 0, Z + 12 + i, x, 2 - i, Z + 12 + i, DARKST).air(x, 4 - i, Z + 12 + i, x, 7 - i, Z + 12 + i)
    k.fill(cx - 5, 3, Z + 12, cx - 5, 8, Z + 15, YELLOW).fill(cx - 5, 5, Z + 13, cx - 5, 7, Z + 14, 'light_gray_stained_glass')
    k.fill(cx - 4, 1, Z + 9, cx, 3, Z + 11, DARKST)
    for x in range(cx + 6, cx + 10):
        for z in range(Z - 11, Z + 12):
            for y in (4, 5):
                if k.b.grid.get((x, y, z)) == 'air':
                    k.set(x, y, z, GRAY)
    # inside: two seats with a jacket over each, the levers, the radio
    for z in (Z - 6, Z + 5):
        k.fill(cx + 1, 4, z, cx + 2, 4, z + 1, SEAT).fill(cx, 4, z, cx, 6, z + 1, SEAT).fill(cx - 1, 5, z, cx - 1, 6, z + 1, 'orange_wool').set(cx, 7, z, 'orange_wool').set(cx, 7, z + 1, 'orange_wool')
        for d in (-1, 2):
            k.set(cx + 3, 4, z + d, BLACK).set(cx + 3, 5, z + d, 'lever[face=floor,facing=east]')
    k.fill(cx + 5, 4, Z - 8, cx + 5, 4, Z + 8, DARKST).fill(cx + 5, 5, Z - 1, cx + 5, 5, Z + 1, 'jukebox')
    for z in range(Z - 8, Z + 9, 2):
        if abs(z - Z) > 1:
            k.set(cx + 5, 5, z, k.rng.choice((LIT, 'observer[facing=west]', 'black_stained_glass')))
    k.lamps(14, (cx - 2, Z - 6), (cx - 2, Z + 5))
    for i in range(8):
        for z in (Z - 1, Z, Z + 1):
            k.set(cx - 3 - i, 4 + i, z, 'polished_andesite_stairs[facing=west]').air(cx - 3 - i, 5 + i, z, cx - 3 - i, 9 + i, z)
            if 0 < i < 7:
                k.fill(cx - 3 - i, 4, z, cx - 3 - i, 3 + i, z, DARKST)
    k.note(cx - 4, 4, Z + 5, 'Cab Record', 'Subject Record. Copy E-7. One walking machine from D-7. Engine running. Cab empty. The seat is warm and it has been warm for as long as anybody has checked.',
           'The hand on the lever has gone and the lever has not noticed. It is set to Run. We have written Run in the log every shift and signed it with the name of the last person who was here.', facing='east')

    # the tail: two arms, the wheel between them and a mast that holds it all up
    wx, wy, wr = 15, 54, 12.4
    IRON = 'polished_deepslate_stairs[facing=south]'
    for z in (Z - 5, Z + 5):
        for dy in (0, 5):
            bar(k, (hx - 10, hy + 6 + dy * 0.6, z), (wx, wy - 1 + dy * 0.25, z), 1.0, YELLOW, soft=True)
        for i in range(12):
            t = i / 12
            a = [hx - 14 + (wx - hx + 14) * t, hy + 8 + (wy - hy - 8) * t]
            tie(k, (a[0], a[1] - 0.5, z), (a[0] - 1.6, a[1] + 2.6, z), GRAY)
    k.lump((0, 38, Z - 5, 32, 70, Z + 5), lambda x, y, z: (lambda d, a: min(max(abs(d - wr + 0.8) - 1.2, abs(z - Z) - 2.4), max(d - wr, abs(((a * 8 / TAU) % 1) - 0.5) * d * TAU / 8 - 1.1 if d > 3 else 0, abs(z - Z) - 1.4), max(d - 3.2, abs(z - Z) - 3.4)))(
        math.hypot(x - wx, y - wy), math.atan2(y - wy, x - wx) + TAU / 16), lambda x, y, z: (lambda d: 'bamboo_mosaic_stairs[facing=south]' if d > wr - 1.4 else IRON if d > 3.4 else 'polished_andesite_stairs[facing=south]')(math.hypot(x - wx, y - wy)))
    k.fill(wx - 1, wy - 1, Z - 6, wx + 1, wy + 1, Z + 6, 'polished_andesite_stairs[facing=south]')
    for i in range(8):
        a = TAU * i / 8 + TAU / 4
        bx, by = wx + (wr + 1.8) * math.cos(a), wy + (wr + 1.8) * math.sin(a)
        if i == 0:
            continue
        t = a + 0.5
        k.lump((bx - 6, by - 6, Z - 4, bx + 6, by + 6, Z + 4), lambda x, y, z, bx=bx, by=by, t=t: (lambda u, v: max(brick((u, v, z - Z), 2.6, 2.6, 3.4, 0.6), 0 if not (abs(u) < 1.5 and v > 1.6 and abs(z - Z) < 2.4) else 9))(
            (x - bx) * math.cos(t) + (y - by) * math.sin(t), -(x - bx) * math.sin(t) + (y - by) * math.cos(t)), {IRON: 3, 'deepslate_tile_stairs[facing=north]': 2}, soft=True)
    # the bucket at the very top is the one with something in it
    by = round(wy + wr)
    for x in range(wx - 4, wx + 5):
        for z in range(Z - 4, Z + 5):
            for y in range(by, by + 5):
                e = max(abs(x - wx) - 3.6 + (y - by == 0) * 0.9, abs(z - Z) - 3.6)
                if e <= 0.5:
                    edge = max(abs(x - wx), abs(z - Z)) >= 4 or y == by
                    k.set(x, y, z, (GRAY if y < by + 4 else 'iron_block' if x % 2 else GRAY) if edge else 'air')
    k.set(wx - 3, by + 1, Z - 3, MUD).set(wx - 2, by + 1, Z - 3, 'raw_iron_block').set(wx - 3, by + 1, Z - 2, MUD).set(wx - 3, by + 2, Z - 3, MUD)
    k.loot(wx + 2, by + 1, Z - 2, 'south').set(wx - 2, by + 1, Z + 2, 'barrel[facing=up]').set(wx - 2, by + 2, Z + 2, LAMP)
    k.note(wx + 3, by + 1, Z + 1, 'Full', 'This is the only one of the eight that has anything in it. It has been on its way down since we got here.', 'From up here you can see where it has walked. It has not been digging. It has been looking for somebody.', facing='west')
    k.ladder(wx, Z + 5, wy + 2, by + 4, 'south', YELLOW)
    for y in range(wy + 2, by + 5):
        k.soft(wx, y, Z + 4, YELLOW).set(wx, y, Z + 5, 'ladder[facing=south]')
    k.air(wx, by + 3, Z + 4, wx, by + 4, Z + 4).set(wx, by + 3, Z + 4, 'iron_bars') if False else None
    k.set(wx, by + 3, Z + 4, YELLOW).set(wx, by + 4, Z + 4, YELLOW).set(wx, by + 5, Z + 4, 'polished_andesite_slab[type=bottom]').set(wx, by + 5, Z + 5, 'air').ladder(wx, Z + 3, by + 1, by + 4, 'north')
    for y in range(by - 3, by + 5):
        for s, way in ((1, 'east'), (-1, 'west')):
            if k.empty(wx + s * 5, y, Z) or y >= by:
                k.set(wx + s * 4, y, Z, GRAY).set(wx + s * 5, y, Z, 'ladder[facing=%s]' % way)
    # the walk along the tail
    way = [(hx - 12, TOP + 1, Z + 8), (hx - 17, TOP + 1.4, Z + 8), (wx + 5, wy + 2, Z + 8), (wx - 3, wy + 2, Z + 8)]
    climb(k, way, 2.0, 'smooth_stone', head=4, rail=None)
    for x in range(wx - 4, wx + 6):
        for z in range(Z + 6, Z + 10):
            k.set(x, wy + 1, z, 'smooth_stone').air(x, wy + 2, z, x, wy + 5, z)
        k.set(x, wy + 2, Z + 10, 'iron_bars')
    for i in range(1, 12):
        t = i / 12
        x, y = hx - 17 + (wx + 5 - hx + 17) * t, TOP + 1.4 + (wy - TOP) * t
        k.soft(round(x), round(y) + 1, Z + 10, 'iron_bars').soft(round(x), round(y) - 1, Z + 10, 'light_gray_concrete').soft(round(x), round(y), Z + 10, 'light_gray_concrete')
        k.soft(round(x), round(y) - 2, Z + 7, GRAY).soft(round(x), round(y) - 2, Z + 6, GRAY).soft(round(x), round(y) - 2, Z + 5, GRAY).soft(round(x), round(y) - 1, Z + 7, GRAY)
    # the mast and its cables
    for s in (-1, 1):
        bar(k, (hx + 2, TOP, Z + s * 7), (hx + 2, TOP + 24, Z + s * 1.5), 0.95, STEEL)
    for y in range(TOP + 6, TOP + 24, 6):
        w = round(7 - 5.5 * (y - TOP) / 24)
        k.fill(hx + 2, y, Z - w, hx + 2, y, Z + w, GRAY)
    k.set(hx + 2, TOP + 25, Z, LIT).fill(hx + 1, TOP + 24, Z - 2, hx + 3, TOP + 24, Z + 2, YELLOW)
    for a, b in (((hx + 1, TOP + 24, Z - 2), (wx + 3, wy + 1, Z - 5)), ((hx + 1, TOP + 24, Z + 2), (wx + 3, wy + 1, Z + 5)), ((hx + 3, TOP + 24, Z - 2), (80, 29, Z - 4)), ((hx + 3, TOP + 24, Z + 2), (80, 29, Z + 4))):
        tie(k, a, b, 'polished_blackstone_wall' if False else GRAY)
    k.air(hx - 14, TOP + 1, Z, hx - 14, TOP + 3, Z)
    for x in range(hx - 14, hx + 15):
        for z in (Z - 11, Z + 11):
            if shell(x, TOP, z) <= 0:
                k.soft(x, TOP + 1, z, 'iron_bars' if x % 4 else 'light_gray_concrete')
    k.set(hx + 8, TOP + 1, Z - 4, 'barrel[facing=up]').set(hx + 8, TOP + 2, Z - 4, LAMP).set(hx + 9, TOP + 1, Z + 3, 'orange_wool')
    yard(k, PLATE, lambda x, z: min(54 - abs(x - 54), 31 - abs(z - 30)), 4, stains=((SPOIL, 8, 0.02), (YELLOW, 3, 0.88)))
    for x, z in ((76, 46), (84, 12), (20, 46), (24, 12), (100, 50)):
        k.lamp(x, 1, z, 5, 'iron_bars', foot='polished_andesite')
    k.finish(ground=PLATE)
    return k


# the field post

def post(c):
    k = Big(c.build('idle_post', (66, 60, 56), 'a flask of tea with its cup beside it and half a sandwich in paper. The flask has no lid, nothing has been spilled and the tea is hot. The Division sleeps at the bottom of it, and there are two seats out of a cab that '
                    'one is asked to leave as they are'))
    seed(k, 'flask')
    X, Z = 23, 25
    TIN = {'iron_block': 4, 'light_gray_concrete': 1}

    def tartan(a, y, r):
        """Red with green squares, a thin yellow line and a thin white one."""
        s = (a * r) % 13.0
        t = (y - 3) % 13.0
        lines_ = [abs(s - 9) < 0.5, abs(t - 9) < 0.5]
        if any(lines_):
            return 'yellow_wool'
        if s < 5 and t < 5:
            return 'black_wool'
        if s < 5 or t < 5:
            return 'green_wool' if (round(s) + round(t)) % 2 else 'black_wool' if (s < 5 and t < 5) else 'green_terracotta'
        return 'red_wool'
    side = [(0, 11.4), (2, 11.4), (3, 10.6), (39, 10.6), (40, 11.0), (41, 10.8), (44, 8.4), (46, 7.0), (51, 6.8), (52, 7.4)]
    for x in range(X - 12, X + 13):
        for z in range(Z - 12, Z + 13):
            r, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
            for y in range(0, 53):
                big = table(side, y)
                if r > big:
                    continue
                if y == 0:
                    k.set(x, y, z, 'spruce_planks' if r < 8.4 else TIN)
                elif r > big - 1.5:
                    k.set(x, y, z, TIN if y < 3 or y >= 40 else tartan(a, y, 10.6))
                elif r > big - 2.5 and y < 46:
                    k.set(x, y, z, 'light_gray_stained_glass' if (x + y + z) % 5 == 0 else 'smooth_quartz')
                else:
                    k.set(x, y, z, 'air')
    # its handle
    wire(k, smooth([(X + 10, 34, Z), (X + 17, 33, Z), (X + 18, 24, Z), (X + 17, 14, Z), (X + 10, 12, Z)], 7), 1.3, BLACK)
    # the door, and the rooms
    k.air(X - 1, 1, Z + 7, X + 1, 3, Z + 12)
    for x in (X - 2, X + 2):
        k.fill(x, 1, Z + 10, x, 4, Z + 11, YELLOW)
    k.fill(X - 2, 4, Z + 10, X + 2, 4, Z + 11, YELLOW)
    for x in range(X - 1, X + 2):
        k.set(x, 0, Z + 12, PLATE)
    for y in (12, 23, 34):
        for x in range(X - 9, X + 10):
            for z in range(Z - 9, Z + 10):
                if math.hypot(x - X, z - Z) <= 8.2:
                    k.set(x, y, z, 'spruce_planks' if x % 4 else 'stripped_spruce_log[axis=z]')
    winding(k, X, Z - 5, 1, 34, 'spruce', 'stripped_spruce_log[axis=y]')
    k.bed(X - 6, 1, Z + 1, 'south', 'gray').set(X - 7, 1, Z, 'barrel[facing=up]').set(X - 7, 2, Z, LAMP)
    k.set(X + 6, 1, Z + 1, 'barrel[facing=up]').set(X + 6, 1, Z + 2, 'barrel[facing=west]').set(X + 5, 1, Z + 4, 'barrel[facing=up]').set(X + 6, 2, Z + 1, 'barrel[facing=up]').set(X + 6, 1, Z + 3, 'chest[facing=west]') if False else None
    for x, z, y in ((X + 6, Z + 1, 1), (X + 6, Z + 2, 1), (X + 6, Z + 3, 1), (X + 5, Z + 4, 1), (X + 6, Z + 2, 2)):
        k.set(x, y, z, 'barrel[facing=%s]' % ('up' if (x + z) % 2 else 'west'))
    k.set(X + 7, 1, Z - 1, 'smithing_table').set(X + 7, 1, Z - 2, 'crafting_table').set(X + 6, 1, Z - 3, 'grindstone[face=floor,facing=west]')
    k.set(X - 6, 1, Z - 2, 'smoker[facing=east,lit=true]').set(X - 5, 1, Z - 4, 'cauldron')
    k.lamps(6, (X - 3, Z + 3), (X + 3, Z + 2))
    k.zone('bed', X - 6, 1, Z + 1, X - 6, 1, Z + 2).zone('storage', X + 4, 1, Z + 1, X + 6, 2, Z + 4).zone('bench', X + 5, 1, Z - 3, X + 7, 1, Z - 1).zone('post', X - 5, 1, Z - 1, X + 5, 3, Z + 6)
    k.loot(X + 4, 1, Z + 6, 'north', kind='barrel')
    k.note(X - 3, 1, Z + 7, 'Field Post, E7', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
           'Leave the second seat as you found it. It is warm. Nobody needs to know why. Do not sit in it for longer than a shift.', facing='north')
    y = 13
    for x, warm in ((X - 4, 0), (X + 2, 1)):
        k.fill(x, y, Z + 3, x + 1, y, Z + 4, SEAT).fill(x, y, Z + 5, x + 1, y + 2, Z + 5, SEAT).fill(x, y + 2, Z + 6, x + 1, y + 2, Z + 6, 'orange_wool').set(x, y + 3, Z + 5, 'orange_wool')
    k.set(X - 7, y, Z, 'barrel[facing=up]').set(X - 7, y + 1, Z, LAMP).set(X + 7, y, Z, 'jukebox').set(X + 7, y, Z + 1, 'barrel[facing=up]').lamps(18, (X, Z + 3))
    y = 24
    k.bed(X - 6, y, Z, 'south', 'yellow').bed(X + 6, y, Z, 'south', 'gray').bed(X - 3, y, Z + 5, 'south', 'white').bed(X + 3, y, Z + 5, 'south', 'orange').set(X, y, Z + 7, 'barrel[facing=up]').set(X, y + 1, Z + 7, LAMP).set(X, y, Z + 6, 'orange_wool').lamps(29, (X, Z + 2))
    y = 35
    k.crates(X - 6, y, Z + 1, 6, spread=2).table(X + 3, y, Z + 2, 2, 2, 'spruce', ('brewing_stand', 'candle[candles=2,lit=true]')).chair(X + 3, y, Z + 1, 'south').set(X + 7, y, Z - 1, 'barrel[facing=up]').lamps(39, (X, Z + 2))
    # up the neck to the rim. What comes out of it is steam
    k.ladder(X, Z - 7, 35, 40, 'south', 'smooth_quartz') if False else None
    for yy in range(35, 53):
        k.set(X + 1, yy, Z, 'smooth_quartz' if yy < 46 else TIN).set(X, yy, Z, 'ladder[facing=west]')
    for x in range(X - 7, X + 8):
        for z in range(Z - 7, Z + 8):
            r = math.hypot(x - X, z - Z)
            if r <= 5.6 and (x, z) != (X, Z):
                k.set(x, 49, z, 'spruce_planks' if (x, z) != (X + 1, Z) else TIN)
    k.air(X, 53, Z, X, 54, Z).set(X + 1, 50, Z, 'air').set(X + 1, 51, Z, 'air').set(X + 1, 52, Z, 'air')
    for yy in range(50, 53):
        k.set(X, yy, Z, 'air')
    k.loot(X + 3, 50, Z - 2, 'west').set(X + 3, 50, Z + 1, 'barrel[facing=up]').set(X + 3, 51, Z + 1, LAMP)
    k.note(X - 3, 50, Z + 2, 'Hot', 'We poured a cup on the first day and it came up to the rim again behind us. We have been drinking it for a year.', 'It tastes of the lid. There is no lid.', facing='east')
    for x, z in ((X - 4, Z), (X - 3, Z - 3), (X, Z - 4)):
        k.set(x, 50, z, 'campfire[lit=true]')
    # windows
    for y, a in ((15, 0.6), (15, 2.5), (26, 0.0), (26, 3.14), (26, 1.2), (37, 1.57), (37, 0.4), (37, 2.7)):
        for d in range(6, 13):
            for w in (0, 1):
                px, pz = round(X + d * math.cos(a) - w * math.sin(a)), round(Z + d * math.sin(a) + w * math.cos(a))
                for yy in (y, y + 1):
                    name = k.name(px, yy, pz)
                    if name.endswith(('wool', 'terracotta')):
                        k.set(px, yy, pz, 'glass_pane')
                    elif name in ('smooth_quartz', 'light_gray_stained_glass'):
                        k.set(px, yy, pz, 'air')

    # its cup, with some left in it
    U, V = 50, 40
    for x in range(U - 11, U + 12):
        for z in range(V - 11, V + 12):
            r = math.hypot(x - U, z - V)
            for y in range(0, 12):
                big = 8.4 + y * 0.12
                if r <= big:
                    k.set(x, y, z, 'red_concrete' if r > big - 1.4 or y < 2 else ('ochre_froglight[axis=y]' if (x * 3 + z * 5) % 13 == 0 else 'orange_terracotta') if y == 7 else 'brown_stained_glass' if y == 8 else 'orange_terracotta' if y < 7 else 'air')
    wire(k, smooth([(U + 8, 9, V), (U + 13, 9, V), (U + 13.4, 4, V), (U + 8, 3, V)], 6), 0.95, 'red_concrete')
    for i in range(9):
        for z in (V - 1, V, V + 1):
            k.set(U - 18 + i, 1 + i, z, 'spruce_stairs[facing=east]').fill(U - 18 + i, 0, z, U - 18 + i, i, z, 'spruce_planks') if i in (0, 3, 6) or True else None
    for x in range(U - 9, U - 5):
        for z in (V - 1, V, V + 1):
            k.air(x, 10, z, x, 13, z).set(x, 9, z, 'spruce_planks')
    k.set(U - 5, 9, V + 3, 'orange_wool').set(U + 3, 9, V - 3, 'barrel[facing=up]').set(U + 3, 10, V - 3, LAMP).set(U, 9, V + 4, 'spruce_stairs[facing=south]')
    # half a sandwich in its paper
    for x in range(38, 60):
        for z in range(6, 24):
            u, v = x - 39, z - 7
            if u >= 0 and v >= 0 and u / 18.0 + v / 14.0 <= 1:
                for y, what in enumerate((CRUMB, CRUMB, 'lime_concrete', 'white_terracotta', 'yellow_concrete', CRUMB, CRUMB), 1):
                    edge = u < 1 or v < 1
                    if (u - 14) ** 2 + (v - 3) ** 2 > 7 and not (y > 5 and u / 18.0 + v / 14.0 > 0.9):
                        k.set(x, y, z, 'brown_terracotta' if edge and y in (1, 2, 6, 7) else what)
            q = u / 20.0 + v / 16.0
            if -2 <= u and -2 <= v and q <= 1.12 and k.empty(x, 1, z):
                k.set(x, 0, z, 'white_wool')
            if (u in (-1, ) or v in (-1, )) and -1 <= u and -1 <= v and q < 0.8:
                k.fill(x, 1, z, x, 4 + round(1.4 * math.sin(u * 0.9 + v)), z, 'white_wool')
    for x, z in ((36, 48), (10, 44), (44, 27), (60, 26)):
        k.lamp(x, 1, z, 3, 'iron_bars', foot='polished_andesite')
    k.crates(8, 1, 40, 5, spread=2)
    yard(k, PLATE, lambda x, z: min(33 - abs(x - 33), 28 - abs(z - 28)), 4, stains=((SPOIL, 6, 0.3), (YELLOW, 3, 0.88)))
    k.finish(ground=PLATE)
    return k


# the gap, the thin point

def the_gap(c):
    k = Big(c.build('idle_the_gap', (98, 66, 46), 'a flange as high as a tower with eight places for bolts. Seven are in. The eighth hole is at the bottom, bright and empty with its thread going back into the dark, and somebody has left the spanner on the next one, which is the way up'))
    seed(k, 'flange')
    X, Y, ZF, R = 34, 30, 17, 29.4
    METAL, CLEAN = PLATE, 'iron_block'
    RUST = {'brown_terracotta': 2, 'terracotta': 1, 'waxed_exposed_cut_copper': 1}
    HOLE = Y - 21
    for x in range(66):
        for y in range(0, 62):
            d, a = math.hypot(x - X, y - Y), math.atan2(y - Y, x - X)
            if d > R:
                continue
            for z in range(ZF, ZF + 9):
                face = z == ZF + 8
                if d < 11.6 or math.hypot(x - X, y - HOLE) < 5.2 or face and (d > R - 1.2):
                    continue
                stain = min(abs(x - X - 21 * math.cos(q)) for q in [i * TAU / 8 for i in range(8)]) < 1.6 and grain(x, y * 0.4, z, 2.2) > 0.1 and y > 4
                k.set(x, y, z, YELLOW if face and 12.6 < d < 14.2 else RUST if face and stain else CLEAN if d < 12.8 else 'smooth_stone' if abs(d - 25.5) < 0.6 and face else GRAY if grain(x, y, z, 6) > 0.5 else 'smooth_stone' if d > R - 2.4 else METAL)
    # the pipe it was made for, which goes back a little way and stops
    for x in range(X - 16, X + 17):
        for y in range(Y - 16, Y + 17):
            d = math.hypot(x - X, y - Y)
            for z in range(2, ZF):
                if d <= 14.6 - (z % 5 == 2) * 0.0:
                    k.set(x, y, z, 'air' if d < 11.6 and z > 3 else BLACK if z <= 3 and d < 11.6 else METAL if d < 13.6 or z % 5 == 0 else 'air' if d > 13.6 else METAL)
    for x in range(X - 12, X + 13):
        for z in range(4, ZF + 9):
            if (x - X) ** 2 + 64 <= 11.5 ** 2 + 0 or abs(x - X) < 8.2:
                k.set(x, Y - 9, z, 'spruce_planks' if x % 4 else 'stripped_spruce_log[axis=z]')
                k.set(x, Y - 10, z, METAL)
    # two feet under it
    for s in (-1, 1):
        for i in range(24):
            k.fill(X + s * 14 - 1, 1, ZF - 1 - i // 2, X + s * 14 + 1, max(1, 26 - i * 2 - (i > 11) * 0), ZF - 1 - i // 2, DARKST if i % 4 else YELLOW) if 26 - i * 2 > 0 else None

    # seven bolts
    def hexed(u, v, r):
        return max(abs(u) * 0.866 + abs(v) * 0.5, abs(v)) - r * 0.93
    spots = {}
    for i in range(8):
        a = -TAU / 4 + i * TAU / 8
        bx, by = X + 21 * math.cos(a), Y + 21 * math.sin(a)
        spots[i] = bx, by
        if i == 0:
            continue
        for x in range(math.floor(bx) - 9, math.ceil(bx) + 10):
            for y in range(max(1, math.floor(by) - 9), math.ceil(by) + 10):
                d = math.hypot(x - bx, y - by)
                for z in range(ZF + 9, ZF + 18):
                    w = z - ZF - 9
                    if w == 0 and d <= 7.4:
                        k.set(x, y, z, GRAY)
                    elif 1 <= w <= 5 and hexed(x - bx, y - by, 6.6) <= 0:
                        k.set(x, y, z, 'light_gray_concrete' if hexed(x - bx, y - by, 5.6) > 0 and w == 5 else RUST if grain(x, y, z, 2) > 0.8 else CLEAN)
                    elif 6 <= w <= 8 and d <= 3.7:
                        k.set(x, y, z, GRAY if (w * 0.5 + math.atan2(y - by, x - bx) / TAU) % 1 < 0.5 and d > 2.6 else 'light_gray_concrete')
    # the print of the one that has gone
    for x in range(X - 9, X + 10):
        for y in range(1, 20):
            d = math.hypot(x - X, y - HOLE)
            if 5.2 <= d and hexed(x - X, y - HOLE, 6.9) <= 0:
                k.set(x, y, ZF + 8, 'air').set(x, y, ZF + 7, 'iron_block')
    # its hole, with the thread round the inside
    for z in range(3, ZF + 9):
        for x in range(X - 8, X + 9):
            for y in range(1, 18):
                d, a = math.hypot(x - X, y - HOLE), math.atan2(y - HOLE, x - X)
                if d <= 7.4 and z < ZF:
                    k.set(x, y, z, METAL if d > 5.2 else BLACK if z == 3 else 'air')
                if 4.2 < d <= 5.6 and z > 3:
                    ridge = (z / 3.0 + a / TAU) % 1 < 0.5
                    k.set(x, y, z, 'waxed_copper_block' if ridge and d > 4.6 else CLEAN if d > 5.2 else 'waxed_cut_copper' if ridge else 'air')
        for x in range(X - 3, X + 4):
            k.set(x, HOLE - 4, z, 'polished_andesite' if (x + z) % 5 else GRAY)
            for y in range(HOLE - 3, HOLE + 2):
                if k.name(x, y, z).startswith('waxed') and abs(x - X) < 4:
                    k.set(x, y, z, 'air')
    base = HOLE - 4
    for i in range(base):
        for x in range(X - 3, X + 4):
            k.set(x, base - i, ZF + 9 + i, 'polished_andesite_stairs[facing=north]').fill(x, 0, ZF + 9 + i, x, base - i - 1, ZF + 9 + i, DARKST)
            k.air(x, base - i + 1, ZF + 9 + i, x, base - i + 4, ZF + 9 + i)
    k.zone('thin', X - 2, base + 1, ZF - 4, X + 2, base + 4, ZF + 4)
    k.set(X - 3, base + 1, 6, LAMP).set(X + 3, base + 1, 6, LAMP).set(X + 3, base + 1, ZF + 6, LAMP)
    k.note(X - 3, base + 1, ZF + 5, 'Gap Note', 'There was a part here. It was as wide as three men and it had a thread cut round it. Whoever took it took the washer with it and left the holes.',
           'The threads are still bright. They have not been used since the day it came off. We tried a bolt from the stores. It did not fit and it did not fall out.', facing='east')

    # the spanner on the bolt at the side. Its handle comes down to the ground, and it is as steep as a stair
    sx, sy = (round(v) for v in spots[2])
    for x in range(sx - 14, 98):
        for y in range(1, 46):
            p, q = (x - sx) * 0.7071 - (y - sy) * 0.7071, (x - sx) * 0.7071 + (y - sy) * 0.7071
            d = math.hypot(p, q)
            jaw = d <= 12.6 and hexed(x - sx, y - sy, 6.6) > 0 and not (p < 1 and abs(q) < 5.6)
            handle = 9 <= p <= 40 and abs(q) <= 3.0
            if jaw or handle:
                for z in range(ZF + 11, ZF + 15):
                    k.set(x, y, z, 'waxed_weathered_cut_copper' if handle and abs(q) < 1.3 and 14 < p < 34 and z == ZF + 14 else {'polished_deepslate': 3, 'deepslate_tiles': 1})
    ground_x = sx + sy + 4
    for i in range(sy + 2):
        x, y = ground_x - i, 1 + i
        if math.hypot(x - sx, y - sy) < 7.6 or x < sx + 6:
            break
        for z in range(ZF + 11, ZF + 15):
            k.fill(x, max(0, y - 4), z, x, y - 1, z, 'polished_deepslate').set(x, y, z, 'polished_deepslate_stairs[facing=west]').air(x, y + 1, z, x, y + 4, z)
    # the mouth of the pipe, along planks from where the handle is as high
    py = Y - 9
    for x in range(X - 16, ground_x - py + 1):
        for z in range(ZF + 9, ZF + 12):
            if k.name(x, py, z) not in ('polished_deepslate_stairs',):
                k.set(x, py, z, 'spruce_planks' if x % 4 else 'stripped_spruce_log[axis=z]')
            for y in range(py + 1, py + 4):
                if not k.empty(x, y, z) and k.name(x, y, z) != 'polished_deepslate_stairs':
                    k.set(x, y, z, 'air')
    for x in range(X - 7, X + 8):
        for z in range(ZF + 7, ZF + 12):
            k.set(x, py, z, 'spruce_planks')
            k.air(x, py + 1, z, x, py + 3, z)
    for x in range(X - 14, X + 22, 4):
        k.soft(x, py + 1, ZF + 12, 'iron_bars').soft(x, py, ZF + 12, 'light_gray_concrete')
    # from bolt to bolt with ladders, and over the worn edge on to the top of it
    def rungs(x, y0, y1, step):
        for y in range(y0, y1 + 1):
            k.soft(x, y, ZF + 8, METAL).set(x, y, ZF + 9, 'ladder[facing=south]')
            for z in (ZF + 10, ZF + 11):
                if k.name(x, y, z) in ('iron_block', 'light_gray_concrete', 'gray_concrete', 'smooth_stone'):
                    k.set(x, y, z, 'air')
        k.set(x + step, y1, ZF + 9, GRAY) if step else None
    t2 = over(k, sx, ZF + 12, 30, 14)
    for x in range(sx + 1, sx + 7):
        for z in (ZF + 9, ZF + 10, ZF + 11):
            k.set(x, t2 - 1, z, 'spruce_planks').air(x, t2, z, x, t2 + 3, z)
    rungs(sx + 7, py + 1, t2 - 1, 0)
    k.air(sx + 7, t2, ZF + 9, sx + 7, t2 + 2, ZF + 10)
    y57 = math.floor(Y + math.sqrt(R * R - 23 * 23))
    rungs(sx + 2, t2, y57, 0)
    for x in range(sx - 6, sx + 5):
        for z in range(ZF + 3, ZF + 9):
            for y in range(y57 + 1 + max(0, sx + 2 - x), 62):
                k.set(x, y, z, 'air') if not k.empty(x, y, z) else None
    # and up to the ladder from the jaw of the spanner
    for i in range(1, 7):
        for z in range(ZF + 11, ZF + 15):
            k.fill(sx + 12 - i, sy, z, sx + 12 - i, min(t2 - 1, sy + 3 + i), z, 'polished_deepslate') if False else None
    rungs(X - 13, py + 1, round(spots[6][1]) + 6, 0)
    for x in (X - 14, X - 15, X - 16, X - 17):
        k.set(x, round(spots[6][1]) + 6, ZF + 9, GRAY).set(x, round(spots[6][1]) + 6, ZF + 10, GRAY)
    chock(k, (X - 9, 1, 3, X + 9, 22, ZF - 1), METAL, 7, lambda x, z: False) if False else None
    for z in range(3, ZF):
        for x in range(X - 9, X + 10):
            for y in range(HOLE + 1, Y - 9):
                if math.hypot(x - X, y - HOLE) > 5.4 and math.hypot(x - X, y - Y) > 11.6:
                    k.soft(x, y, z, METAL)
    k.loot(X, py + 1, 5, 'south').set(X - 4, py + 1, 5, 'barrel[facing=up]').set(X - 4, py + 2, 5, LAMP).set(X + 5, py + 1, 6, 'barrel[facing=up]').bed(X - 6, py + 1, 10, 'south', 'gray').set(X + 6, py + 1, 11, 'orange_wool').set(X + 6, py + 1, 14, 'spruce_stairs[facing=east]')
    k.set(X + 3, py + 1, 12, 'campfire[lit=true]')
    k.note(X + 4, py + 1, 16, 'Hand tight', 'Seven of them are only hand tight. We went round with the spanner and got as far as this one.',
           'It turned the wrong way. It turned very easily. Something on the other side of the plate was turning it back.', facing='south')
    # the top, where one can sit over all of it
    for x in range(X - 6, X + 26):
        y = over(k, x, ZF + 4, 30, 40)
        if 40 < y < 62 and x % 5 == 0:
            k.set(x, y, ZF + 1, 'iron_bars')
    ty = over(k, X, ZF + 4, 40, 30)
    k.loot(X - 2, over(k, X - 2, ZF + 3, 40, 30), ZF + 3, 'south', kind='barrel').set(X + 1, ty, ZF + 3, 'spruce_stairs[facing=north]').set(X + 2, over(k, X + 2, ZF + 3, 40, 30), ZF + 3, 'spruce_stairs[facing=north]').set(X - 4, over(k, X - 4, ZF + 3, 40, 30), ZF + 3, LAMP)
    # washers and a nut nobody has picked up
    for x, z, r in ((12, 38, 5.6), (18, 41, 4.2)):
        for a in range(x - 7, x + 8):
            for b in range(z - 7, z + 8):
                d = math.hypot(a - x, b - z)
                if r * 0.45 < d <= r and b < 46:
                    k.set(a, 1, b, CLEAN)
    for a in range(70, 85):
        for b in range(4, 20):
            if hexed(a - 77, b - 12, 6.2) <= 0 and math.hypot(a - 77, b - 12) > 3.3:
                k.fill(a, 1, b, a, 5, b, RUST if grain(a, 0, b, 2) > 0.5 else CLEAN)
    k.fill(76, 1, 4, 78, 3, 9, 'air')
    for x, z in ((X - 14, 34), (X + 12, 36), (6, 28), (66, 38)):
        k.lamp(x, 1, z, 4, 'iron_bars', foot='polished_andesite')
    yard(k, PLATE, lambda x, z: min(49 - abs(x - 49), 23 - abs(z - 23)), 4, stains=((SPOIL, 6, 0.2), (YELLOW, 3, 0.88)))
    k.finish(ground=PLATE)
    return k


# the time clock

def time_clock(c):
    k = Big(c.build('idle_time_clock', (100, 64, 46), 'the clock everybody stamped a card in, and the two racks for the cards. The rack that says IN is full. The one that says OUT has one card in it, and the way to that goes through the clock, out along its '
                    'lever and up the empty places'))
    seed(k, 'clock')
    X, Y0, FRONT = 50, 34, 27
    CASE, TRIM = {'stripped_spruce_wood': 4, 'spruce_planks': 3}, 'dark_oak_planks'
    W = 14
    # the case, round at the top
    for x in range(X - W - 1, X + W + 2):
        for y in range(0, 53):
            top = 44 + 7.5 * math.sqrt(max(0.0, 1 - ((x - X) / (W + 0.5)) ** 2)) if abs(x - X) <= W else 0
            for z in range(7, FRONT + 1):
                if abs(x - X) > W or y > top:
                    continue
                shell = abs(x - X) >= W - 1 or z <= 8 or z >= FRONT - 1 or y > top - 2 or y == 0
                edge = abs(x - X) == W and z in (7, FRONT) or y in (1, 2, 22) or y > top - 1 and z in (7, FRONT)
                k.set(x, y, z, (TRIM if edge else CASE) if shell else 'air')
            if abs(x - X) <= W + 1 and y in (0, 1, 2, 22, 23):
                for z in (6, FRONT + 1):
                    k.set(x, y, z, TRIM)
    for x in (X - 9, X, X + 9):
        k.fill(x, 3, 6, x, 44, 6, TRIM)
    # its face
    for x in range(X - 12, X + 13):
        for y in range(Y0 - 12, Y0 + 13):
            d, a = math.hypot(x - X, y - Y0), math.atan2(x - X, y - Y0)
            if d <= 11.8:
                tick = d > 7.6 and abs((a * 12 / TAU + 0.5) % 1 - 0.5) * d * TAU / 12 < 0.62
                k.set(x, y, FRONT + 1, 'waxed_copper_block' if d > 10.4 else BLACK if tick else 'white_stained_glass' if d > 2 and grain(x, y, 0, 3) > 0.35 else 'white_concrete')
                if d <= 10.4:
                    k.set(x, y, FRONT, 'white_stained_glass' if k.name(x, y, FRONT + 1) == 'white_stained_glass' else 'white_concrete').set(x, y, FRONT - 1, 'air')
                if d > 10.4:
                    k.set(x, y, FRONT + 2, 'waxed_cut_copper')
    for a, long_, thick in ((math.radians(179), 6.2, 0.9), (math.radians(354), 9.0, 0.6)):
        bar(k, (X, Y0, FRONT + 2), (X + long_ * math.sin(a), Y0 + long_ * math.cos(a), FRONT + 2), thick, BLACK)
    k.set(X, Y0, FRONT + 3, 'waxed_copper_block')
    # the slot, two lamps and a card that somebody has put in and not taken out
    k.fill(X - 8, 6, FRONT + 1, X + 8, 20, FRONT + 1, 'light_gray_concrete').frame(X - 8, 6, FRONT + 1, X + 8, 20, FRONT + 1, 'iron_block')
    k.fill(X - 5, 9, FRONT - 1, X + 5, 13, FRONT + 1, 'air').fill(X - 6, 14, FRONT + 1, X + 6, 14, FRONT + 2, 'iron_block').fill(X - 6, 9, FRONT + 1, X - 6, 14, FRONT + 2, 'iron_block').fill(X + 6, 9, FRONT + 1, X + 6, 14, FRONT + 2, 'iron_block')
    k.fill(X - 6, 17, FRONT + 1, X - 4, 18, FRONT + 1, 'verdant_froglight[axis=z]').fill(X + 4, 17, FRONT + 1, X + 6, 18, FRONT + 1, 'red_terracotta')
    CARD = {'smooth_sandstone': 6, 'cut_sandstone': 1}
    for z in range(FRONT - 3, 46):
        h = 9.0 - max(0, z - FRONT) * 0.5
        if h < 0.5:
            continue
        for x in range(X - 5, X + 6):
            y = math.ceil(round(h * 2) / 2) - 1
            half = round(h * 2) % 2
            ink_ = (z - FRONT) % 4 == 1 and abs(x - X) < 4 and z > FRONT + 1
            k.set(x, y, z, 'cut_red_sandstone_slab[type=%s]' % ('bottom' if half else 'top') if ink_ else 'smooth_sandstone_slab[type=%s]' % ('bottom' if half else 'top'))
            for q in range(1, 5):
                if not k.empty(x, y + q, z) and z <= FRONT + 2:
                    k.set(x, y + q, z, 'air')
            if y > 0 and z > FRONT + 1:
                k.soft(x, y - 1, z, 'smooth_sandstone')
    # its lever, at the side
    ARM = 26
    k.lump((X + W, 20, 12, X + W + 6, 32, 24), lambda x, y, z: max(math.hypot(y - ARM + 1, z - 18) - 4.4, x - X - W - 3), lambda x, y, z: 'waxed_copper_block' if math.hypot(y - ARM + 1, z - 18) > 3.2 else 'iron_block')
    k.fill(X + W - 2, ARM, 17, X + W + 3, ARM + 2, 19, 'air')
    bar(k, (X + W - 2, ARM - 2, 18), (X + W + 15, ARM - 2, 18), 1.45, STEEL)
    for x in range(X + W - 3, X + W + 16):
        for z in (17, 18, 19):
            k.set(x, ARM - 1, z, 'polished_andesite').air(x, ARM, z, x, ARM + 2, z)
    bar(k, (X + W + 14, ARM - 2, 19), (X + W + 15, ARM - 6, 25), 1.2, STEEL, soft=True)
    k.lump((X + W + 9, 12, 20, X + W + 22, 28, 34), lambda x, y, z: math.dist((x, y, z), (X + W + 15, ARM - 7, 27)) - 4.4, 'red_concrete')

    # the racks
    def rack(x0, name, full_):
        """Four across and five high. A place holds a card that stands up out of it."""
        x1, z0, z1 = x0 + 27, 12, 20
        k.fill(x0, 0, z0, x1, 47, z0 + 1, 'spruce_planks').fill(x0, 0, z0, x0, 48, z1, TRIM).fill(x1, 0, z0, x1, 48, z1, TRIM)
        for x in range(x0, x1 + 1):
            for y in (0, 48):
                k.fill(x, y, z0, x, y, z1, TRIM)
        k.fill(x0, 49, z0 + 2, x1, 57, z0 + 4, CASE).frame(x0, 49, z0 + 4, x1, 57, z0 + 4, TRIM)
        for x in range(x0 + 3, x1, 7):
            k.fill(x, 1, z0 - 1, x, 47, z0 - 1, TRIM)
        for y in (14, 34):
            k.fill(x0 + 1, y, z0 - 1, x1 - 1, y + 1, z0 - 1, TRIM)
        k.print_(name, (x0 + x1) // 2 + 0.5, 51, z0 + 5, 'south', 'white_concrete')
        tones = ({'smooth_sandstone': 1}, {'pink_terracotta': 1}, {'light_blue_terracotta': 1}, {'smooth_sandstone': 1}, {'yellow_terracotta': 1})
        for row in range(5):
            y = 1 + row * 9
            if full_:
                k.fill(x0 + 1, y + 1, z0 + 2, x1 - 1, y + (8 if row < 4 else 10), z1 - 3, TRIM)
            k.fill(x0 + 1, y, z0 + 2, x1 - 1, y, z1, 'spruce_planks')
            k.fill(x0 + 1, y + 1, z1, x1 - 1, y + 2, z1, 'stripped_spruce_wood')
            for col in range(4):
                cx = x0 + 1 + col * 6.5
                k.fill(round(cx + 6), y + 1, z0 + 2, round(cx + 6), y + 7, z1 - 1, TRIM) if col < 3 else None
                one = full_ or (row == 4 and col == 3)
                if one:
                    tone = tones[(row * 3 + col * 2) % 5] if full_ else {'red_terracotta': 1}
                    a = round(cx) + 1
                    for x in range(a, a + 5):
                        for h in range(1, 8):
                            zz = z1 - 2 - (1 if h > 4 else 0)
                            k.set(x, y + h, zz, 'brown_terracotta' if h in (6,) and 0 < x - a < 4 else 'gray_terracotta' if h == 4 and (x + row) % 2 else tone)
                        if row == 4 and not full_:
                            k.fill(x, y + 8, z1 - 3, x, y + 10, z1 - 2, TRIM)
        return x0, x1, z0, z1
    rack(3, 'IN', True)
    rx0, rx1, rz0, rz1 = rack(X + W + 6, 'OUT', False)
    # up the empty places of the second one, from the end of the lever
    for row in range(5):
        y = 1 + row * 9
        lip = rx0 + (8 if row % 2 else 14)
        for x in range(rx0 + 1, rx1):
            if k.name(x, y + 1, rz1) and row < 5:
                pass
        if row in (0, 2, 3):
            hole = rx0 + (16 if row != 3 else 4)
            k.air(hole, y + 9, rz0 + 2, hole, y + 9, rz0 + 2)
            for q in range(y + 1, y + 10):
                k.set(hole, q, rz0 + 2, 'ladder[facing=south]')
        for col in range(3):
            wx = round(rx0 + 1 + col * 6.5 + 6)
            k.air(wx, y + 1, rz0 + 3, wx, y + 3, rz0 + 5)
    k.air(rx0 + 7, ARM, 16, rx0 + 7, ARM + 1, 19)
    k.air(rx0 + 9, 2, rz1, rx0 + 11, 3, rz1)
    k.air(rx0, ARM, 17, rx0, ARM + 1, 19).set(rx0, ARM - 1, 17, 'polished_andesite').set(rx0, ARM - 1, 18, 'polished_andesite').set(rx0, ARM - 1, 19, 'polished_andesite')
    # the lever comes in at the third row
    y2 = 1 + 2 * 9
    k.air(X + W + 15, ARM, 17, X + W + 15, ARM + 2, 19)
    ex = X + W + 15
    for i in range(ARM - y2 - 1):
        for z in (17, 18):
            k.set(ex + 1 + i, ARM - 1 - i, z, 'polished_andesite_stairs[facing=west]').air(ex + 1 + i, ARM - i, z, ex + 1 + i, ARM + 3 - i, z)
    wall = round(rx0 + 1 + 6)
    k.air(rx0, ARM - 4, 17, rx0, ARM + 2, 19) if False else None
    top = 1 + 4 * 9
    k.loot(rx1 - 3, top + 1, rz0 + 2, 'south').set(rx1 - 1, top + 1, rz0 + 2, 'barrel[facing=up]').set(rx1 - 1, top + 2, rz0 + 2, LAMP)
    k.note(rx1 - 5, top + 1, rz0 + 3, 'The one that is out', 'It has today on it and it has your name on it. It was stamped before you came in.', 'So somebody has gone home for you. That was good of them.', facing='south')

    # inside: where it stamps, the works over that and the bell at the top
    k.fill(X - 12, 8, 9, X + 12, 8, FRONT - 2, 'spruce_planks')
    k.fill(X - 6, 9, 14, X + 6, 9, 17, 'iron_block').fill(X - 5, 10, 14, X + 5, 10, 16, 'black_wool').fill(X - 3, 13, 14, X + 3, 16, 17, 'iron_block').fill(X - 1, 17, 15, X + 1, 21, 16, 'light_gray_concrete')
    for i, x in enumerate((X - 10, X - 7)):
        k.wheel(x, 14, 11, 3, 'x', 'waxed_copper_block', 'waxed_cut_copper', 'iron_block', teeth=8, tooth='waxed_copper_block')
    # beds under the floor
    k.air(X + 11, 1, 10, X + 11, 8, 10).ladder(X + 11, 10, 1, 8, 'south', TRIM)
    k.set(X + 11, 8, 9, 'spruce_planks')
    for i, x in enumerate((X - 10, X - 7, X - 4)):
        k.bed(x, 1, 11, 'north', ('gray', 'yellow', 'orange')[i])
    k.set(X - 11, 1, 9, 'barrel[facing=up]').set(X - 11, 2, 9, LAMP).table(X, 1, 13, 3, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake'), 'spruce_stairs').set(X + 6, 1, 9, 'smoker[facing=south,lit=true]').set(X + 7, 1, 9, 'crafting_table').loot(X + 10, 1, 20, 'west', kind='barrel').lamps(5, (X - 6, 18), (X + 6, 18))
    k.set(X - 11, 1, 20, 'orange_wool').set(X - 11, 1, 21, 'barrel[facing=up]').set(X - 11, 1, 22, 'barrel[facing=up]').set(X - 11, 2, 21, 'barrel[facing=east]')
    # the floors of the works and the stair in the corner
    for y in (ARM - 1, 38):
        for x in range(X - 12, X + 13):
            for z in range(9, FRONT - 1):
                if not (abs(x - X) < 6 and 13 < z < 22 and y < 30) and k.empty(x, y, z):
                    k.set(x, y, z, 'spruce_planks' if x % 4 else 'stripped_spruce_log[axis=z]')
    for x in range(X - 5, X + 6):
        for z, way in ((13, 'north'), (22, 'south')):
            k.soft(x, ARM, z, 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % way)
    for z in range(14, 22):
        for x, way in ((X - 6, 'west'), (X + 6, 'east')):
            k.soft(x, ARM, z, 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % way)
    winding(k, X - 10, 22, 9, 38, 'spruce', 'stripped_spruce_log[axis=y]')
    for cx, cy, r, tone in ((X + 1, 27, 6, 'waxed_cut_copper'), (X - 3, 33, 4, 'waxed_copper_block')):
        k.wheel(cx, cy, 17, r, 'z', tone, 'waxed_copper_block', 'iron_block', teeth=10, tooth=tone, thick=2)
    bar(k, (X, Y0, 17), (X, Y0, FRONT), 0.6, 'iron_block')
    y = ARM
    k.set(X + 11, y, 11, 'barrel[facing=up]').set(X + 11, y + 1, 11, LAMP).set(X + 10, y, 10, 'barrel[facing=south]').set(X - 11, y, 11, 'orange_wool')
    k.note(X + 9, y, 24, 'Works', 'It gains nothing and it loses nothing. It has been a minute to six since the last card went in.',
           'There is a way along the lever from here. Mind the end of it. When somebody comes on, it goes down.', facing='west')
    y = 39
    for p in cells((X - 6, 39, 11, X + 6, 51, 23), lambda x, y, z: math.hypot(x - X, z - 17) <= 5.7 and y >= 41):
        r = math.hypot(p[0] - X, p[2] - 17)
        out_, in_ = table([(41, 5.7), (42, 5.4), (45, 4.2), (47, 3.2), (48, 1.6)], p[1]), table([(41, 4.4), (45, 3.0), (46, 1.6), (47, -1)], p[1])
        if p[1] > 48 or r > out_:
            k.soft(*p, TRIM) if p[1] > 43 else None
        else:
            k.set(*p, 'air' if r <= in_ else 'waxed_copper_block' if p[1] != 42 else 'waxed_cut_copper')
    k.fill(X, 43, 17, X, 46, 17, CHAIN).set(X, 42, 17, 'iron_block')
    k.set(X + 11, y, 12, 'barrel[facing=up]').set(X + 11, y + 1, 12, LAMP).set(X + 10, y, 22, 'spruce_stairs[facing=east]')
    k.note(X + 9, y, 14, 'The bell', 'This is the one you hear. We took the clapper out in the second week.', 'It made no difference.', facing='west')
    # a card that fell, a pencil and lamps
    for x in range(8, 24):
        for z in range(30, 41):
            if k.b.grid.get((x, 0, z)) is None:
                k.set(x, 0, z, 'smooth_sandstone' if (z - 30) % 3 or x in (8, 9, 22, 23) else 'brown_terracotta')
    for x, z in ((30, 33), (70, 32), (5, 26), (94, 28), (64, 40)):
        k.lamp(x, 1, z, 4, 'iron_bars', foot='polished_andesite')
    yard(k, PLATE, lambda x, z: min(50 - abs(x - 50), 23 - abs(z - 23)), 4, stains=((SPOIL, 6, 0.25), (YELLOW, 3, 0.88)))
    k.finish(ground=PLATE)
    return k
