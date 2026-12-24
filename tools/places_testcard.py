"""The places of Test Card, copy E8. It is the picture between two programmes, and these are the things that stand about in a studio while nothing is on.

  testcard_waiting_room   seven chairs in the seven colours, stacked, with something of somebody on every seat
"""

import math

from places_bench import (CHAIN, FACE, HANG, HEART, LAMP, SIX, SMILE, TAU, Big, around, bar, bent, brick, burrow, bunk, cells, chock, climb, coil, cubes, dish, flip, grain, ground, helix, hung, ink, inside,  # noqa: F401
                          lay, lerp, letters, lines, outof, over, pipe, pixels, put, rod, rounded, seed, sheet, slabs, smooth, soft_box, spill, spun, stool, table, tie, torus, turned, twine, winding, wire,
                          words, yard)

BAR, STEP, GRID, SET = 'cc:testcard_bar_stone', 'cc:testcard_step_block', 'cc:testcard_grid_block', 'cc:testcard_set_floor'
WHITE, BLACK, GRAY, SILVER = 'white_concrete', 'black_concrete', 'gray_concrete', 'light_gray_concrete'
SEVEN = (WHITE, 'yellow_concrete', 'light_blue_concrete', 'lime_concrete', 'purple_concrete', 'red_concrete', 'blue_concrete')
WOOLS = ('white', 'yellow', 'light_blue', 'lime', 'purple', 'red', 'blue')
LIT = 'redstone_lamp[lit=true]'


def draw(c):
    for place in (waiting_room, control_room, caption_store, made_earlier, the_card, continuity_desk, post, white_dot):
        place(c)


def studio(k, deep, edge=4):
    """Studio floor with a rim that is no line, a few marks of tape where somebody ought to stand and a line of black where the paint has gone."""
    yard(k, SET, deep, edge, stains=((BLACK, 5, 0.74),))
    sx, _, sz = k.size
    for _ in range(9):
        x, z, tone = k.rng.randrange(3, sx - 3), k.rng.randrange(3, sz - 3), k.rng.choice(SEVEN[1:])
        if all(k.name(x + a, 0, z + b) == 'testcard_set_floor' and k.empty(x + a, 1, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
            for a, b in ((0, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)):
                k.set(x + a, 0, z + b, tone)
    return k


# the waiting room

def waiting_room(c):
    k = Big(c.build('testcard_waiting_room', (66, 98, 72), 'the chairs that were set out for the programme. When there was no more room beside each other they went on top of each other, seven of them in the seven colours, and on every seat somebody has '
                    'left something to keep it. The last one is for whoever gets there'))
    seed(k, 'chairs')
    X, Z = 32, 28
    spots, floor = [], 1.0
    sizes = (12.0, 10.6, 9.4, 8.3, 7.3, 6.4, 5.6)
    yaws, slip = (8, 96, -10, 187, 78, -14, 24), (0, 1.0, 1.1, 1.0, 1.0, 1.0, 0.9)
    cx, cz, lastyaw = X, Z, 0
    for i, (a, yaw) in enumerate(zip(sizes, yaws)):
        if i:
            # it stands a little in front of the back of the one below
            dx, dz = outof((0, 0, 0), lastyaw)(0, 0, 1)[0], outof((0, 0, 0), lastyaw)(0, 0, 1)[2]
            cx, cz = cx + dx * slip[i], cz + dz * slip[i]
        high = round(a * 1.15) if i else 13
        spots.append((cx, cz, floor, a, yaw, high))
        into = turned((cx, floor, cz), yaw)
        tone, dark = SEVEN[i], ('light_gray_concrete', 'yellow_terracotta', 'light_blue_terracotta', 'green_concrete', 'magenta_concrete', 'red_terracotta', 'blue_terracotta')[i]
        big = math.ceil(a * 1.5) + 2
        for x in range(math.floor(cx) - big, math.ceil(cx) + big + 1):
            for z in range(math.floor(cz) - big, math.ceil(cz) + big + 1):
                u, _, w = into(x, 0, z)
                for y in range(int(floor), int(floor) + high + 2 + round(a * 1.75) + 1):
                    v = y - floor
                    r = 1.2 if a > 8 else 1.05
                    leg = min(math.hypot(u - s * (a - 1.6), w - t * (a - 1.6)) for s in (-1, 1) for t in (-1, 1)) - r
                    post = min(math.hypot(u - s * (a - 1.6), w + a - 1.6) for s in (-1, 1)) - r
                    seat = max(abs(u) - a, abs(w) - a)
                    up = v - high - 2
                    slat = max(abs(u) - a + 1.6, abs(w + a - 1.6) - 0.7) if a * 1.3 < up < a * 1.72 or 0 <= up and abs((u + 40) % 3.6 - 1.8) < 0.75 and up < a * 1.72 else 9
                    if v < high and leg <= 0 or v < high + 2 + a * 1.75 and post <= 0 or slat <= 0:
                        k.set(x, y, z, dark if (slat <= 0 and post > 0) else tone)
                    elif high <= v < high + 2 and seat <= 0:
                        k.set(x, y, z, dark if seat > -1 or v < high + 1 else tone)
                    elif v == high - 2 and (abs(abs(u) - a + 1.6) < 0.6 or abs(abs(w) - a + 1.6) < 0.6) and seat <= 0:
                        k.set(x, y, z, dark)
        floor += high + 2
        lastyaw = yaw
    # a ladder by one leg of each, through its seat
    for i, (cx, cz, f, a, yaw, high) in enumerate(spots):
        out = outof((cx, 0, cz), yaw)
        best, first = None, ((1, 1), (-1, 1), (1, 1), (1, -1), (-1, 1), (-1, 1), (1, 1))[i]
        for s, t in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            lx, _, lz = out(s * (a - 1.6), 0, t * (a - 1.6))
            lx, lz = round(lx), round(lz)
            for way, (dx, dz) in (('east', (1, 0)), ('west', (-1, 0)), ('south', (0, 1)), ('north', (0, -1))):
                for q in (1, 2, 3):
                    px, pz = lx + dx * q, lz + dz * q
                    if k.empty(px, int(f) + 2, pz) and not k.empty(px - dx, int(f) + 2, pz - dz):
                        d = math.hypot(px - cx, pz - cz) + (0 if (s, t) == first else 20)
                        clear = all(k.empty(px, int(f) + high + 2 + j, pz) for j in (0, 1, 2)) and (i == 0 or not k.empty(px, int(f) - 1, pz)) and k.empty(px, int(f), pz)
                        if clear and (best is None or d < best[0]):
                            best = d, px, pz, way
                        break
        _, px, pz, way = best
        for y in range(int(f), int(f) + high + 2):
            k.set(px, y, pz, 'ladder[facing=%s]' % way)
            dx, dz = {'east': (-1, 0), 'west': (1, 0), 'south': (0, -1), 'north': (0, 1)}[way]
            k.soft(px + dx, y, pz + dz, SEVEN[i])
        k.air(px, int(f) + high + 2, pz, px, int(f) + high + 3, pz)

    def on(i, u, w, dy=0):
        """A spot on seat i, counted from its middle."""
        cx, cz, f, a, yaw, high = spots[i]
        x, _, z = outof((cx, 0, cz), yaw)(u, 0, w)
        return round(x), int(f) + high + 2 + dy, round(z)

    def lay_(i, u, w, block, dy=0):
        x, y, z = on(i, u, w, dy)
        if k.empty(x, y, z) and not k.name(x, y, z) == 'ladder':
            k.set(x, y, z, block)
        return x, y, z
    # what keeps them
    x, y, z = on(0, -6, 3)
    k.lump((x - 4, y, z - 4, x + 4, y + 4, z + 4), lambda a, b, d: math.sqrt(((a - x) / 3.8) ** 2 + ((b - y) / 2.2) ** 2 + ((d - z) / 2.6) ** 2) - 1 + 0.18 * grain(a, b, d, 1.4), {'gray_wool': 3, 'light_gray_wool': 1}, soft=True)
    x, y, z = on(0, 5, 5)
    k.disc(x, y, z, 2, 'brown_wool').disc(x, y + 1, z, 1, 'brown_wool')
    k.loot(*on(0, 7, -6), 'west', kind='barrel')
    x, y, z = on(1, -4, 4)
    k.disc(x, y, z, 2, 'white_terracotta').disc(x, y + 1, z, 1, WHITE).set(x, y + 1, z, 'brown_terracotta')
    lay_(1, 5, -4, 'barrel[facing=up]'), lay_(1, 5, -4, LAMP, 1), lay_(1, 5, 2, 'cake')
    x, y, z = on(2, -3, 3)
    k.ball(x, y + 1.6, z, 2.0, {'pink_wool': 3, 'magenta_wool': 1})
    k.line((x - 3, y, z - 2), (x + 3, y + 5, z + 2), 'stripped_birch_wood')
    lay_(2, 3, -5, 'barrel[facing=up]'), lay_(2, 3, -5, LAMP, 1)
    for u in range(-3, 4):
        for w in range(-2, 3):
            x, y, z = on(3, u, w + 1)
            k.soft(x, y + (2 - abs(w)), z, 'smooth_quartz' if (u + w) % 3 else 'light_gray_wool')
    lay_(3, -5, -4, 'barrel[facing=up]'), lay_(3, -5, -4, LAMP, 1)
    x, y, z = on(4, 2, 2)
    k.loot(*on(4, -4, -3), 'south', kind='barrel')
    for q in range(3):
        k.fill(x - 1, y + q, z - 1, x + 1, y + q, z + 1, 'red_wool' if q % 2 else 'white_wool')
    k.fill(x - 1, y + 3, z - 1, x + 1, y + 3, z + 1, {'yellow_wool': 2, 'white_wool': 2}).set(x + 1, y + 3, z + 1, 'air').set(x + 1, y + 2, z + 1, 'air')
    lay_(4, 4, -3, LAMP)
    x, y, z = on(5, 0, 2)
    k.set(x, y, z, 'blue_wool').set(x + 1, y, z, 'blue_wool').set(x - 1, y, z, 'blue_wool').line((x - 2, y, z + 1), (x + 3, y + 1, z + 1), 'stripped_spruce_wood')
    lay_(5, 3, -3, LAMP)
    # the last seat
    k.loot(*on(6, 0, -2), 'south')
    lay_(6, 3, -2, LAMP), lay_(6, -3, 1, 'yellow_carpet')
    k.note(*on(6, -3, -2), 'Reserved', 'This seat has been kept. The name on it is under the thumb of whoever is holding the list.', 'From here one can see the ring from the front. The picture is just about to come back.', facing='south')

    # the ones that found a place on the floor, in rows before a screen that is off
    k.fill(X - 13, 7, 64, X + 13, 21, 65, BLACK).frame(X - 13, 7, 64, X + 13, 21, 64, SILVER).frame(X - 13, 7, 65, X + 13, 21, 65, SILVER)
    for x in (X - 11, X + 11):
        k.fill(x, 1, 64, x, 6, 65, 'iron_block').fill(x, 1, 62, x, 1, 67, 'iron_block')
    n = 0
    for row, z in enumerate((48, 51, 54, 57)):
        for x in range(X - 17, X + 18, 2):
            if abs(x - X) < 2:
                continue
            n += 1
            tone = ('smooth_quartz', 'smooth_quartz', 'smooth_red_sandstone', 'warped', 'smooth_quartz')[(x + row) % 5]
            if k.rng.random() < 0.9:
                k.set(x, 1, z, tone + '_stairs[facing=north]')
    for x, z, what in ((X - 9, 49, 'white_wool'), (X + 6, 52, 'potted_fern'), (X + 10, 55, 'red_wool'), (X - 14, 58, 'candle[candles=2,lit=true]')):
        k.soft(x, 1, z, what)
    k.note(X, 1, 60, 'Seating Notice', 'Please take any seat. The programme will begin shortly. Seats are not reserved.',
           'There are more chairs than yesterday. Nobody has brought any in. The count on the sheet is higher than the count in the room, and the room is the higher one.', facing='north')
    for x, z in ((X - 22, 46), (X + 22, 46), (X - 20, 62), (X + 20, 62), (X - 24, 20), (X + 24, 18)):
        k.lamp(x, 1, z, 5, 'iron_bars', foot='smooth_stone')
    studio(k, lambda x, z: max(27 - math.hypot(x - X, z - Z), min(25 - abs(x - X), 14 - abs(z - 56))))
    k.finish(ground=SET)
    return k


# the control room

def screen(k, x0, y0, z, n):
    """One of the seven pictures, eleven wide and seven high on a wall that is looked at from the south."""
    for i in range(11):
        for j in range(7):
            u, v = i - 5, j - 3
            if n == 0:
                what = 'orange_terracotta' if v < -1 else 'brown_terracotta' if abs(u) < 3 and v < 1 else 'orange_wool' if v < 1 and abs(u) == 3 else 'white_terracotta'
            elif n == 1:
                what = 'yellow_concrete' if math.hypot(u - 3, v - 1) < 1.6 else 'lime_concrete' if math.hypot(u + 2, v * 1.4) < 2.6 else 'light_blue_concrete'
            elif n == 2:
                what = WHITE if u == 0 or abs(math.hypot(u, v) - 2) < 0.5 else 'green_concrete' if i % 2 else 'lime_concrete'
            elif n == 3:
                what = SEVEN[min(6, i * 7 // 11)] if j > 1 else (WHITE, SILVER, GRAY, BLACK)[min(3, i * 4 // 11)]
            elif n == 4:
                what = WHITE if (i * 7 + j * 13 + i * j) % 5 < 2 else GRAY if (i + j * 3) % 3 else BLACK
            elif n == 5:
                what = BLACK if (abs(u), v) in ((2, 1), (2, 0)) or v == -2 and abs(u) < 3 or v == -1 and abs(u) == 3 else 'yellow_concrete' if math.hypot(u, v * 1.2) < 4.4 else 'blue_concrete'
            else:
                what = 'sea_lantern' if u == 0 and v == 0 else BLACK
            k.set(x0 + i, y0 + j, z, what)
    return k


def control_room(c):
    k = Big(c.build('testcard_control_room', (72, 88, 66), 'a remote control as high as a block of flats, leaning a little, with its back off and a battery out. There is a floor for each of its seven programmes with the picture of it on the wall. Number '
                    'four is pressed in and nobody has been able to get it out again'))
    seed(k, 'remote')
    X, H, LEAN = 34, 74, 9
    O = (X, 1.0, 40)
    into, out = turned(O, 0, -LEAN, 0), outof(O, 0, -LEAN, 0)
    A, D = 13.0, 6.5
    CASE, RUBBER = {'gray_concrete': 1}, 'light_gray_concrete'
    face = {}
    for i, (u, v) in enumerate([(a, b) for b in (62, 53, 44) for a in (-8, 0, 8)] + [(0, 35)]):
        face[str((i + 1) % 10)] = (u, v)

    def body(u, v, w):
        return max(brick((u, v - H / 2, w), A, H / 2, D, 3.0), 0)
    for x in range(X - 15, X + 16):
        for y in range(0, 78):
            for z in range(12, 52):
                u, v, w = into(x, y, z)
                e = brick((u, v - H / 2, w), A, H / 2, D, 3.0)
                if e > 0:
                    # keys stand out a little
                    if 0 < w - D <= 1.5:
                        for name, (a, b) in face.items():
                            if name != '4' and abs(u - a) <= 3.1 and abs(v - b) <= 3.9 and not (abs(u - a) > 2.4 and abs(v - b) > 3.2):
                                lit, wide = pixels(name)
                                on = (math.floor(u - a + wide / 2), 4 - math.floor(v - b + 2.5)) in lit
                                k.set(x, y, z, WHITE if on else RUBBER if name else RUBBER)
                        if math.hypot(u + 8, v - 70) < 2.5:
                            k.set(x, y, z, 'red_concrete')
                        for q, tone in enumerate(('red_concrete', 'lime_concrete', 'yellow_concrete', 'blue_concrete')):
                            if abs(u + 9 - q * 6) <= 2.2 and abs(v - 27.5) <= 1.6:
                                k.set(x, y, z, tone)
                        for a in (-7, 7):
                            if abs(u - a) <= 2.8 and abs(v - 17) <= 6.0 - max(0, abs(u - a) - 1.6):
                                plus = abs(u - a) < 0.6 and abs(v - 20.5) < 1.6 or abs(v - 20.5) < 0.6 and abs(u - a) < 1.6 or abs(v - 13.5) < 0.6 and abs(u - a) < 1.6
                                k.set(x, y, z, WHITE if plus else RUBBER)
                    continue
                pit = w < -D + 5.4 and abs(u) < 9.2 and 9 < v < 40
                if pit:
                    if w < -D + 4.0:
                        k.set(x, y, z, 'air')
                    else:
                        k.set(x, y, z, BLACK if (round(v) + round(u)) % 7 else 'waxed_copper_block' if v > 37 or v < 11 else BLACK)
                    continue
                if e > -1.5:
                    glass = v > H - 4.5
                    pressed = abs(u + 8) <= 3.1 and abs(v - 53) <= 3.9 and w > 0
                    k.set(x, y, z, 'red_stained_glass' if glass else 'yellow_concrete' if pressed and e > -0.8 else 'smooth_stone' if abs(w) < 0.8 and e > -0.9 else CASE)
                else:
                    k.set(x, y, z, 'air')
    # number four has gone in
    for x in range(X - 13, X - 2):
        for y in range(40, 66):
            for z in range(20, 50):
                u, v, w = into(x, y, z)
                if abs(u + 8) <= 3.1 and abs(v - 53) <= 3.9 and D - 4.2 < w <= D - 1:
                    lit, wide = pixels('4')
                    k.set(x, y, z, 'air' if w > D - 1.9 and brick((u, v - H / 2, w), A, H / 2, D, 3.0) > -1.5 else WHITE if (math.floor(u + 8 + wide / 2), 4 - math.floor(v - 53 + 2.5)) in lit and w > D - 3 else 'yellow_concrete')
    # a floor for each programme
    axis = lambda y: (X - 9, 40 - (y - 1) * math.tan(math.radians(LEAN)) + 1.4)  # noqa: E731
    floors = [2, 13, 24, 34, 44, 54, 64]
    for n, y in enumerate(floors):
        zc = 40 - (y - 1) * math.tan(math.radians(LEAN))
        for x in range(X - 12, X + 13):
            for z in range(int(zc) - 7, int(zc) + 8):
                u, v, w = into(x, y, z)
                if brick((u, v - H / 2, w), A, H / 2, D, 3.0) < -1.3 and k.empty(x, y, z) and not (w < -D + 5.4 and abs(u) < 9.2 and 9 < v < 40):
                    k.set(x, y, z, 'green_concrete' if (x * 3 + z * 5) % 11 else 'waxed_copper_block')
        # its picture on the back wall, or where the batteries are in the way on the end wall
        zb = next((z for z in range(int(zc), int(zc) - 9, -1) if not k.empty(X, y + 3, z)), None)
        if zb:
            screen(k, X - 4, y + 2, zb, n)
            k.set(X - 5, y + 1, zb + 1, SILVER).set(X + 7, y + 1, zb + 1, 'lever[face=floor,facing=south]') if k.empty(X + 7, y + 1, zb + 1) and not k.empty(X + 7, y, zb + 1) else None
        k.set(X + 10, y + 1, round(zc), 'barrel[facing=up]').set(X + 10, y + 2, round(zc), LAMP)
        if n != 3:
            k.set(X + 4, y + 1, round(zc) + 2, 'quartz_stairs[facing=south]').set(X + 1, y + 1, round(zc) + 2, 'quartz_stairs[facing=south]')
    twine(k, axis, 0.9, 2.8, 3, floors[-1] + 1, 5.0, 0.6, 'smooth_stone_slab', clear=3)
    for y in range(2, floors[-1] + 3):
        ax, az = axis(y)
        k.set(round(ax), y, round(az), 'iron_block')
    y = floors[-1] + 1
    zc = 40 - y * math.tan(math.radians(LEAN))
    k.loot(X + 7, y, round(zc) - 2, 'south').set(X + 5, y, round(zc) - 2, 'sea_lantern')
    k.note(X + 8, y, round(zc) + 2, 'Output', 'This is the end that points at things. Everything we press comes out here and none of it has ever come back.', 'There is something in front of it that is looking the other way.', facing='north')
    y = floors[2] + 1
    zc = 40 - y * math.tan(math.radians(LEAN))
    k.note(X + 8, y, round(zc) + 2, 'Gallery Log', 'Seven screens, one output. The switch on the end sends out whichever one you have your hand on.',
           'Screen four is the one we were told to put out. We put it out. Screen four is still on and so is the output.', facing='north')

    # one battery still in its place, the other on the ground with somebody's bed in it
    def cell(a, b, r):
        k.lump(tuple(math.floor(min(a[i], b[i]) - r - 2) if i != 1 else max(0, math.floor(min(a[i], b[i]) - r - 2)) for i in range(3)) + tuple(math.ceil(max(a[i], b[i]) + r + 2) for i in range(3)),
               lambda x, y, z: (lambda t, d: max(d - r, -t, t - math.dist(a, b)))(*along(x, y, z, a, b)),
               lambda x, y, z: (lambda t, d: 'waxed_copper_block' if t > math.dist(a, b) - 7 else 'iron_block' if t < 1.2 else BLACK)(*along(x, y, z, a, b)))

    def along(x, y, z, a, b):
        n = math.dist(a, b)
        t = sum((p - q) * (r_ - q) for p, q, r_ in zip((x, y, z), a, b)) / n
        return t, math.sqrt(max(0.0, math.dist((x, y, z), a) ** 2 - t * t))
    p0, p1 = out(5.0, 11, -D + 0.6), out(5.0, 38, -D + 0.6)
    cell(p0, p1, 3.7)
    bx, bz = 56, 34
    cell((bx, 6.4, bz - 15), (bx, 6.4, bz + 15), 6.6)
    k.lump((bx - 3, 3, bz + 15, bx + 3, 10, bz + 17), lambda x, y, z: math.hypot(x - bx, y - 6.4) - 2.5, 'iron_block')
    k.lump((bx - 6, 1, bz - 13, bx + 6, 12, bz + 13), lambda x, y, z: math.hypot(x - bx, y - 6.4) - 5.3, 'air')
    for x in range(bx - 5, bx + 6):
        for z in range(bz - 13, bz + 14):
            if k.b.grid.get((x, 3, z)) == 'air':
                k.set(x, 3, z, 'spruce_planks' if z % 4 else 'stripped_spruce_log[axis=x]')
            k.set(x, 2, z, BLACK) if k.b.grid.get((x, 2, z)) == 'air' else None
    k.air(bx - 7, 4, bz - 1, bx - 4, 6, bz + 1).fill(bx - 7, 3, bz - 1, bx - 5, 3, bz + 1, 'spruce_planks')
    for i in range(3):
        for z in (bz - 1, bz, bz + 1):
            k.set(bx - 8 - i, 3 - i, z, 'smooth_quartz_stairs[facing=east]').fill(bx - 8 - i, 0, z, bx - 8 - i, 2 - i, z, SILVER).air(bx - 8 - i, 4 - i, z, bx - 8 - i, 7 - i, z)
    y = 4
    k.bed(bx + 2, y, bz - 9, 'north', 'lime').bed(bx - 1, y, bz - 9, 'north', 'white').set(bx + 3, y, bz - 6, 'barrel[facing=up]').set(bx + 3, y + 1, bz - 6, LAMP).table(bx, y, bz + 4, 2, 3, 'spruce', ('candle[candles=3,lit=true]', 'cake')).chair(bx + 2, y, bz + 5, 'west')
    k.set(bx + 3, y, bz + 9, 'smoker[facing=west,lit=true]').set(bx + 3, y, bz + 10, 'crafting_table').loot(bx - 2, y, bz + 11, 'north', kind='barrel').lamps(8, (bx, bz - 4), (bx, bz + 7))

    # the lid of it leans against the back and is the way in
    lip = out(0, 10, -D + 1)
    ly, lz = round(lip[1]), round(lip[2])
    for i in range(ly + 2):
        for x in range(X - 9, X + 3):
            z = lz - 2 - i
            if ly - i >= 0 and z > 0:
                k.set(x, ly - i, z, 'gray_concrete' if x not in (X - 9, X + 2) else 'smooth_stone')
                if ly - i - 1 >= 0 and i:
                    k.set(x, ly - i - 1, z, 'gray_concrete')
        for x in range(X - 6, X - 2):
            z = lz - 2 - i
            if ly - i >= 1:
                k.set(x, ly - i, z, 'smooth_stone_stairs[facing=south]' if False else 'polished_andesite_stairs[facing=south]').air(x, ly - i + 1, z, x, ly - i + 4, z)
    for x in range(X - 8, X + 1):
        for z in range(lz - 2, lz + 5):
            u, v, w = into(x, ly, z)
            if w < -D + 4.2:
                k.set(x, ly, z, 'polished_andesite')
                k.air(x, ly + 1, z, x, ly + 4, z)
    # a hole that somebody has cut between the springs
    for z in range(lz - 1, lz + 14):
        for x in range(X - 3, X):
            u, v, w = into(x, ly + 2, z)
            if -D + 1 < w < 0:
                k.set(x, ly, z, 'polished_andesite').air(x, ly + 1, z, x, ly + 3, z)
    for x, z in ((20, 52), (46, 56), (62, 56), (14, 30), (66, 12)):
        k.lamp(x, 1, z, 5, 'iron_bars', foot='smooth_stone')
    studio(k, lambda x, z: min(34 - abs(x - 37), 32 - abs(z - 33)))
    k.finish(ground=SET)
    return k


# the caption store

def arc_(cx, cy, rx, ry, a0, a1, n=14):
    """Marks along a piece of an oval, in degrees from the right going up."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def caption_store(c):
    k = Big(c.build('testcard_caption_store', (110, 46, 44), 'the word SORRY, standing where it was put when something went wrong. The letters are hollow and every line that was ever put under a picture is kept in them. One goes in at the foot of the S and '
                    'has to go through all five, and the only word that was never used is in the fork of the Y'))
    seed(k, 'sorry')
    R, IN, Z0, Z1 = 3.35, 1.75, 12, 21
    B = 5   # the foot of the letters
    H = 30.0
    S = arc_(9.5, 9.6, 7.0, 6.4, 215, 440, 16) + arc_(9.5, 22.0, 6.8, 6.0, 250, 40, 16)
    O_ = arc_(9.5, 15.5, 7.2, 12.4, 0, 360, 30)
    RR = [[(3.2, 3.2), (3.2, 27.8)], [(3.2, 27.6)] + arc_(10.5, 21.4, 6.6, 6.2, 90, -90, 12) + [(3.2, 15.2)], [(9.0, 15.0), (16.4, 3.2)]]
    Y = [[(9.5, 3.2), (9.5, 14.5)], [(9.5, 14.5), (3.0, 27.8)], [(9.5, 14.5), (16.0, 27.8)]]
    shapes = ([S], [O_], RR, RR, Y)
    lefts, lifts, shifts = (4, 25, 46, 67, 88), (0, 1, 0, -2, 1), (0, 1, 0, 2, -1)
    inner = {}

    def off(marks, u, v):
        best = 99.0
        for line in marks:
            for a, b in zip(line, line[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                n = dx * dx + dy * dy or 1e-9
                t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / n))
                best = min(best, math.hypot(u - a[0] - dx * t, v - a[1] - dy * t))
        return best
    # the stand they are on
    for x in range(2, 108):
        for z in range(Z0 - 4, Z1 + 6):
            e = brick((x - 55, 0, z - 17), 53, 3, 9.5, 3)
            if e <= 0:
                for y in range(0, B - 2):
                    k.set(x, y, z, BLACK if y or e > -1 else GRAY)
    ink(k, 55, 0, 43, 'south', (' ',), WHITE) if False else None
    for n, (marks, x0, lift, shift) in enumerate(zip(shapes, lefts, lifts, shifts)):
        for x in range(x0 - 2, x0 + 22):
            for y in range(B - 2, B + 34):
                u, v = x - x0, y - B - lift + 1
                d = off(marks, u, v)
                if d > R or y < B - 2:
                    continue
                for z in range(Z0 + shift, Z1 + shift + 1):
                    front, rear = z == Z1 + shift, z == Z0 + shift
                    if d <= IN and not (front or rear):
                        k.set(x, y, z, 'air')
                        inner[(x, y, z)] = n
                    else:
                        k.set(x, y, z, WHITE if front else BLACK if rear else 'smooth_quartz' if d > IN else SILVER)
        # a little shadow, as letters on a caption have it
        for x in range(x0 - 2, x0 + 22):
            for y in range(B - 2, B + 34):
                if not k.empty(x, y, Z1 + shift) and k.empty(x + 1, y - 1, Z1 + shift) and y > B - 1:
                    k.soft(x + 1, y - 1, Z1 + shift - 1, BLACK)
    # flat floors wherever the hollow bends, and ladders on the rear wall where it goes up
    for (x, y, z), n in sorted(inner.items()):
        if (x + y * 2 + z) % 9 == 0 and k.empty(x, y, z) and not k.empty(x, y - 1, z) and z == Z0 + shifts[n] + 1:
            k.set(x, y, z, k.rng.choice(('chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]', 'barrel[facing=south]', 'chiseled_bookshelf[facing=south,slot_2_occupied=true,slot_3_occupied=true]')))

    def climbs(n):
        """Rungs on the rear wall wherever the hollow of a letter goes up more than along."""
        z = Z0 + shifts[n] + 1
        runs = {}
        for x in range(lefts[n] - 3, lefts[n] + 23):
            ys = sorted(y for (a, y, b), m in inner.items() if a == x and b == z and m == n)
            for y in ys:
                last = runs.setdefault(x, [])
                if last and last[-1][1] == y - 1:
                    last[-1][1] = y
                else:
                    last.append([y, y])
        for x, all_ in runs.items():
            for a, b in all_:
                if b - a < 4:
                    continue
                near = [q for d in (-1, 1) for q in runs.get(x + d, []) if q[0] <= b and q[1] >= a]
                if b - a >= 9 and any(q[1] - q[0] > b - a or q[1] - q[0] == b - a and d < x for d in (x - 1, x + 1) for q in runs.get(d, []) if q in near):
                    continue
                for y in range(a, b + 1):
                    k.set(x, y, z, 'ladder[facing=south]')
                    for q in (1, 2):
                        k.set(x, y, z + q, 'air')

    def hatch(n, x0, x1, y, high=2):
        """A hole in the wall of a letter to where it is open."""
        for x in range(x0, x1 + 1):
            for z in range(Z0 + shifts[n] + 1, Z1 + shifts[n] - 1):
                for q in range(y, y + high):
                    if k.name(x, q, z) != 'ladder':
                        k.set(x, q, z, 'air')

    def landing(n, y):
        """A floor in the stem of a letter, with the ladder going through it."""
        for (x, q, z), m in inner.items():
            if m == n and q == y and x <= lefts[n] + 6 and k.name(x, y - 1, z) != 'ladder' and k.name(x, y, z) != 'ladder':
                k.set(x, y - 1, z, 'spruce_planks')
                if not k.empty(x, y, z):
                    k.set(x, y, z, 'air')

    def link(n, m, v, u0, u1, high=3):
        """A way from one letter into the next at a height v over their feet."""
        y = B + v
        z0, z1 = max(Z0 + shifts[n], Z0 + shifts[m]) + 2, min(Z1 + shifts[n], Z1 + shifts[m]) - 2
        for x in range(lefts[n] + u0, lefts[m] + u1 + 1):
            for z in range(Z0 + min(shifts[n], shifts[m]) + 2, z1 + 1):
                if z < z0 and (x, y, z) not in inner or 'ladder' in (k.name(x, y - 1, z), k.name(x, y, z)):
                    continue
                k.set(x, y - 1, z, 'spruce_planks' if x % 3 else 'stripped_spruce_log[axis=z]').air(x, y, z, x, y + high - 1, z)
            if (x, y, z0) not in inner and (x, y, z0) not in inner:
                k.soft(x, y, z0 - 1, 'iron_bars').soft(x, y, z1 + 1, 'iron_bars')
    # S: in at its foot and up over the bend, into the O and all the way along
    for n in range(5):
        climbs(n)
    for x in range(lefts[0] + 1, lefts[0] + 9):
        for z in range(Z0 + 3, Z1 - 2):
            k.air(x, B + 1, z, x, B + 4, z).set(x, B, z, 'spruce_planks' if x > lefts[0] + 3 else 'air')
    for n in (2, 3):
        for y in (18, 23, 30):
            landing(n, y + lifts[n])
    hatch(0, 16, 19, 13), hatch(0, 9, 12, 24), hatch(2, 50, 53, 23), hatch(3, 71, 74, 21), hatch(2, 61, 64, 12), hatch(3, 82, 86, 10)
    for x in range(lefts[0] - 3, lefts[0] + 6):
        for z in range(Z0 + 2, Z1):
            k.set(x, B - 1, z, 'spruce_planks')
    for i in range(B - 1):
        for x in range(lefts[0] - 2, lefts[0] + 3):
            k.set(x, B - 1 - i, Z1 + i, 'quartz_stairs[facing=north]').fill(x, 0, Z1 + i, x, B - 2 - i, Z1 + i, SILVER).air(x, B - i, Z1 + i, x, B + 3 - i, Z1 + i)
    link(0, 1, 9, 15, 5)
    # O: once round it
    link(1, 2, 16, 15, 5)
    # R: the stem, the bow and out of the bow
    link(2, 3, 21, 14, 5)
    link(3, 4, 14, 8, 11)
    # Y: up one arm. Between the arms is where the last one is kept
    x0, y0 = lefts[4], B + lifts[4] - 1
    for u in range(4, 16):
        for z in range(Z0, Z1 + 1):
            if k.empty(x0 + u, y0 + 25, z):
                k.set(x0 + u, y0 + 25, z, 'spruce_planks' if u % 3 else 'stripped_spruce_log[axis=z]')
                k.air(x0 + u, y0 + 26, z, x0 + u, y0 + 29, z)
    hatch(4, x0 + 5, x0 + 8, y0 + 26)
    k.loot(x0 + 10, y0 + 26, Z0 + 1, 'south').set(x0 + 12, y0 + 26, Z0 + 1, 'barrel[facing=up]').set(x0 + 12, y0 + 27, Z0 + 1, LAMP).set(x0 + 8, y0 + 26, Z0 + 1, 'spruce_stairs[facing=north]')
    k.note(x0 + 11, y0 + 26, Z1 - 2, 'The last drawer', 'It holds one card. It says HELLO.', 'It is not filed under any of the above. We put it up on the back where nobody has to read it. Then we thought that was sad and came to live next to it.', facing='north')
    # what it says is on the back, which is black
    for i, row in enumerate(lines('HELLO')):
        for j, on in enumerate(row):
            if on == '#':
                for q in range(0, 8):
                    x, y, z = 55 + 9 - j, 3 - 0 + 0, 0
    k.fill(44, 1, 7, 66, 9, 7, BLACK).frame(44, 1, 7, 66, 9, 7, SILVER).print_('HELLO', 55.5, 3, 6, 'north', WHITE)
    # index and beds
    k.note(lefts[0] + 6, B, Z0 + 3, 'Caption Index', 'Back Soon. Please Stand By. We Apologise. Normal Service. Over To. And Now. Next. Later. Sorry.',
           'The last drawer holds one card that says Hello. It is not filed under any of the above. We have not found who it was meant for.', facing='west')
    for n, u, v in ((1, 9, 1), (2, 3, 2), (3, 3, 2), (1, 9, 26), (2, 10, 26), (3, 10, 26), (4, 9, 2)):
        x, z = lefts[n] + u, Z0 + shifts[n] + 5
        y = next((q for q in range(B + v - 3, B + v + 6) if (x, q, z) in inner and not k.empty(x, q - 1, z)), None)
        if y:
            k.set(x + 1, y, z + 1, LAMP) if (x + 1, y, z + 1) in inner and not k.empty(x + 1, y - 1, z + 1) else None
    y = next(q for q in range(B + 22, B + 30) if (lefts[1] + 9, q, Z0 + 5) in inner)
    k.loot(lefts[1] + 9, y, Z0 + 5, 'south', kind='barrel')
    y = next(q for q in range(B, B + 6) if (lefts[1] + 9, q, Z0 + 6) in inner)
    k.bed(lefts[1] + 9, y, Z0 + 6, 'east', 'light_blue') if (lefts[1] + 10, y, Z0 + 6) in inner and not k.empty(lefts[1] + 10, y - 1, Z0 + 6) else None
    for x, z in ((10, 34), (40, 34), (70, 34), (98, 34), (30, 5), (84, 5)):
        k.lamp(x, 1, z, 5, 'iron_bars', foot='smooth_stone')
    # letters that were not needed, in a heap
    for i, (t, x, z) in enumerate((('W', 24, 33), ('E', 52, 35), ('S', 82, 33), ('N', 62, 31))):
        lit, wide = pixels(t)
        for a, b in lit:
            k.set(x + a * 1, 1, z + b, WHITE).set(x + a, 0, z + b, SILVER)
    studio(k, lambda x, z: min(55 - abs(x - 55), 21 - abs(z - 21)))
    k.finish(ground=SET)
    return k


# the card, the subject

CHAIR = ('.##.....', '.##.....', '.##.....', '.##.....', '.######.', '.######.', '.##..##.', '.##..##.', '.##..##.')
GREYS = (BLACK, 'polished_deepslate', GRAY, 'gray_wool', SILVER, 'light_gray_wool', WHITE)


def the_card(c):
    k = Big(c.build('testcard_the_card', (100, 72, 100), 'the test card on its stand with the camera still pointed at it. There is a hole in the middle of the card, and what belongs in the hole stands on a pole half way to the camera. Through the camera nothing '
                    'is wrong. From anywhere else one can see that there is something behind the hole'))
    seed(k, 'card')
    X, CY, ZC = 50, 36, 18
    HOLE = 9.2

    def card(u, v):
        d = math.hypot(u, v)
        if max(abs(u) - 34, abs(v) - 25) > 0:
            return WHITE if (math.floor((u if abs(v) > 25 else v) / 4)) % 2 else BLACK
        if 23.4 < d <= 25:
            return WHITE
        if d > 25:
            return WHITE if round(u) % 8 == 0 or round(v) % 8 == 0 else GRAY
        if v > 10:
            return SEVEN[max(0, min(6, math.floor((u + 24.5) / 7)))]
        if v > 6:
            return WHITE if math.floor(u / 3) % 2 else BLACK
        if v > -10:
            if abs(u) > 17:
                return 'cyan_concrete' if u < 0 else 'orange_concrete'
            return SILVER if (round(u) + round(v)) % 4 else GRAY
        if v > -16:
            return GREYS[max(0, min(6, math.floor((u + 21) / 6)))]
        return BLACK if v > -17 else 'yellow_concrete' if abs(u) > 11 else 'red_concrete'
    for x in range(X - 36, X + 37):
        for y in range(CY - 27, CY + 28):
            u, v = x - X, y - CY
            if math.hypot(u, v) <= HOLE:
                continue
            what = card(u, v)
            k.set(x, y, ZC, what).set(x, y, ZC - 1, 'spruce_planks')
            if (u + 36) % 12 == 0 or (v + 27) % 18 == 0 or abs(math.hypot(u, v) - HOLE - 0.8) < 0.8:
                k.set(x, y, ZC - 2, 'stripped_spruce_log[axis=y]' if (u + 36) % 12 == 0 else 'stripped_spruce_log[axis=x]')
    k.print_('E 8', X, CY - 23, ZC, 'south', WHITE)
    # its stand
    k.fill(X - 38, 1, ZC - 3, X + 38, 7, ZC + 1, BLACK).fill(X - 38, 8, ZC + 1, X + 38, 8, ZC + 2, SILVER).fill(X - 38, 1, ZC + 2, X + 38, 1, ZC + 3, BLACK)
    for s in (-1, 1):
        for z in range(2, 34):
            k.fill(X + s * 30 - 1, 1, z, X + s * 30 + 1, 2, z, GRAY)
        bar(k, (X + s * 30, 2, 3), (X + s * 30, 46, ZC - 2), 0.9, 'stripped_spruce_wood')

    # where it has to be looked at from, and what is missing, at the height and in the size in which it fits
    EX, EY, EZ = X, 24.6, 86
    ZD = 40
    f = (EZ - ZD) / (EZ - ZC)
    dy, dr = EY + (CY - EY) * f, HOLE * f + 0.35
    for x in range(X - 10, X + 11):
        for y in range(16, 50):
            d = math.hypot(x - X, y - dy)
            if d <= dr:
                i, j = x - X + 4, 4 - (round(y - dy))
                on = 0 <= j < 9 and 0 <= i < 8 and CHAIR[j][i] == '#'
                k.set(x, y, ZD, WHITE if d > dr - 1 else BLACK if on else 'lime_concrete').set(x, y, ZD - 1, 'spruce_planks')
    k.fill(X, 2, ZD - 2, X, round(dy + 3), ZD - 2, 'iron_block').fill(X - 3, 1, ZD - 2, X + 3, 1, ZD - 2, 'iron_block').fill(X, 1, ZD - 5, X, 1, ZD + 1, 'iron_block').fill(X - 2, round(dy), ZD - 2, X + 2, round(dy), ZD - 2, 'iron_block')

    # the camera
    CAM = {'light_gray_terracotta': 1, 'cyan_terracotta': 5}
    x0, x1, y0, y1, z0, z1 = X - 9, X + 9, 21, 35, 70, 92
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                e = brick((x - X, y - (y0 + y1) / 2, z - (z0 + z1) / 2), (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2, 1.6)
                if e > 0:
                    continue
                edge = e > -1.0
                k.set(x, y, z, (SILVER if (z - z0) % 11 == 0 or y == y0 + 1 else CAM) if edge else 'air')
    for x in range(x0 + 1, x1):
        for y in range(y0 + 1, y1):
            q = (z0 - EZ) / (ZC - EZ)
            if abs(x - X) <= 36.4 * q + 0.4 and abs(y - (EY + (CY - EY) * q)) <= 27.4 * q + 0.4:
                k.air(x, y, z0, x, y, z0 + 2)
    for z in range(62, z0 + 2):
        q = (z - EZ) / (ZC - EZ)
        a, b, m = 36.4 * q + 1.2, 27.4 * q + 1.2, EY + (CY - EY) * q
        for x in range(X - 20, X + 21):
            for y in range(8, 48):
                e = max(abs(x - X) - a, abs(y - m) - b)
                if 0 < e <= 1.05:
                    k.set(x, y, z, BLACK if z > 62 else SILVER)
                elif z >= z0 - 1 and -3.4 < e <= 0 and max(abs(x - X) - 8.6, abs(y - m) - b + 1.6) > 0:
                    k.set(x, y, z, BLACK)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            k.set(x, 22, z, 'smooth_stone' if (x + z) % 5 else GRAY)
    k.fill(X - 1, 22, EZ - 1, X + 1, 22, EZ + 1, 'smooth_stone')
    for a, b in ((0, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)):
        k.set(X + a, 22, EZ + b, 'red_concrete')
    ink(k, 99, 26, 81, 'east', lines('1'), WHITE), ink(k, 0, 26, 81, 'west', lines('1'), WHITE)
    k.fill(X - 1, 36, 74, X + 1, 38, 76, 'red_concrete').set(X, 39, 75, LIT).fill(X - 4, 36, 80, X + 4, 37, 88, GRAY)
    # its pedestal, with a stair round it and a wheel to steer it by
    for x in range(X - 12, X + 13):
        for z in range(68, 95):
            d = math.hypot(x - X, z - 81)
            if d <= 11.4:
                k.set(x, 0, z, SET)
                k.set(x, 1, z, BLACK if d > 10 else GRAY)
            if d <= 2.3:
                k.fill(x, 2, z, x, 20, z, SILVER if d > 1.4 else 'iron_block')
    k.lump((X - 9, 12, 72, X + 9, 16, 90), lambda x, y, z: torus((x - X, y - 14, z - 81), 7.6, 0.8), BLACK, soft=True)
    helix(k, X, 81, 2.6, 5.4, 2, 23, 'smooth_stone_slab', turn=0.75, per=7.0)
    for q in range(6, 9):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k.soft(X + dx * q, 14, 81 + dz * q, BLACK).soft(X + dx * q, 14, 81 + dz * q + (dz == 0), BLACK)
    k.set(X + 6, 23, 74, 'barrel[facing=up]').set(X + 6, 24, 74, LAMP).set(X - 6, 23, 90, 'barrel[facing=up]').set(X - 6, 24, 90, LAMP).loot(X + 6, 23, 88, 'west', kind='barrel')
    k.note(X - 6, 23, 84, 'Line up', 'Stand on the mark and look along the lens. It is correct. Everything in it is where it should be.', 'Now walk round to the back of the card.', facing='east')
    wire(k, smooth([(X, 22, 93), (X, 10, 96), (X + 6, 1, 96), (X + 24, 1, 90), (X + 36, 1, 70), (X + 44, 1, 50)], 8), 0.7, BLACK)

    # behind it: a stair of poles and boards up to the hole
    y = CY - 8
    for x in range(X - 9, X + 10):
        for z in range(6, ZC + 1):
            if z < ZC - 2 or math.hypot(x - X, y - 1 - CY) <= HOLE + 1.6:
                k.set(x, y - 1, z, 'spruce_planks' if x % 4 else 'stripped_spruce_log[axis=z]')
            k.air(x, y, z, x, y + 4, z) if math.hypot(x - X, y + 1 - CY) < HOLE and z >= ZC - 2 else None
    for x in (X - 9, X, X + 9):
        for z in (6, 13):
            k.fill(x, 1, z, x, y - 2, z, 'stripped_spruce_log[axis=y]')
    for x in range(X + 10, X + 19):
        for z in range(6, 13):
            k.set(x, y - 1, z, 'spruce_planks' if x % 4 else 'stripped_spruce_log[axis=z]')
    winding(k, X + 16, 9, 1, y - 1, 'spruce', 'stripped_spruce_log[axis=y]')
    for x in range(X - 9, X + 19):
        k.soft(x, y, 5, 'spruce_fence').soft(x, y - 1, 5, 'spruce_planks')
    for x in (X - 9, X + 9):
        for yy in range(y, y + 9):
            k.soft(x, yy, 6, 'stripped_spruce_log[axis=y]').soft(x, yy, 14, 'stripped_spruce_log[axis=y]')
    for x in range(X - 9, X + 10):
        for z in range(6, 16):
            h = y + 9 + round(0.6 * math.sin(x * 0.7))
            k.set(x, h, z, 'red_wool' if (x // 3) % 2 else 'white_wool')
    k.set(X, y, 12, 'quartz_stairs[facing=north]').loot(X + 4, y, 8, 'south').set(X + 6, y, 8, 'barrel[facing=up]').set(X + 6, y + 1, 8, LAMP).set(X - 6, y, 8, 'white_wool').bed(X - 5, y, 9, 'west', 'lime')
    k.note(X - 3, y, 14, 'Behind', 'Somebody has sat here for a long time, in the middle of the picture, and never been in it.', 'It is the best seat there is. You can see everybody who is waiting.', facing='north')
    for x, name in ((X - 22, 'UP'), (X + 22, 'UP')):
        k.print_(name, x, 40, ZC - 2, 'north', BLACK)

    # the tone
    bx, bz = 18, 50
    k.table(bx - 4, 1, bz - 3, 9, 7, 'dark_oak')
    k.fill(bx - 3, 2, bz - 2, bx + 3, 6, bz + 2, 'stripped_dark_oak_wood').fill(bx - 2, 3, bz + 3, bx + 1, 5, bz + 3, 'brown_wool').set(bx + 3, 5, bz + 3, 'yellow_concrete').set(bx + 3, 3, bz + 3, SILVER)
    k.line((bx + 4, 1, bz), (bx + 12, 1, bz + 5), 'black_carpet')
    k.set(bx + 13, 1, bz + 5, 'black_wool')
    k.note(bx + 8, 1, bz - 2, 'Subject Record', 'Copy E8. Subject: the test card between bands of D8. One long tone.',
           'It is the picture that was on when there was nothing else on. It has been checked and it is correct. Everything in it is where it should be, including the part that is not.',
           'The tone comes from the box on the table. The box is not plugged in. We have not found what it is plugged into.', facing='south')
    k.zone('subject', X - 12, 1, 24, X + 12, 4, 34)
    # lights on stands
    for x, z in ((16, 28), (84, 28)):
        s = 1 if x < X else -1
        k.fill(x, 1, z, x, 30, z, 'iron_bars').fill(x - 2, 0, z, x + 2, 0, z, GRAY).fill(x, 0, z - 2, x, 0, z + 2, GRAY).set(x, 1, z, GRAY)
        k.fill(x - 2, 31, z - 1, x + 2, 35, z + 1, BLACK).fill(x + s * 1 - 1, 32, z - 2, x + s * 1 + 1, 34, z - 2, 'sea_lantern')
    studio(k, lambda x, z: max(min(46 - abs(x - X), 30 - abs(z - 26)), min(26 - abs(x - X), 36 - abs(z - 64))))
    k.finish(ground=SET)
    return k


# the continuity desk, the keeper's

def continuity_desk(c):
    k = Big(c.build('testcard_continuity_desk', (108, 80, 102), 'the desk of the one who speaks between programmes, with a ring on it and the one who speaks in the ring, at a desk. Round it stand a microphone with its light on, a glass of water with a pencil '
                    'leaning on it, a vase, the script and a card that says SMILE'))
    seed(k, 'desk')
    X, Z, T = 54, 50, 4
    WOOD = {'dark_oak_planks': 5, 'stripped_dark_oak_wood': 2}
    # the top of it, with a lane for each colour and the colours round the rim of the ring
    for x in range(108):
        for z in range(102):
            e = brick((x - X, 0, z - 49), 52.5, 20, 46.5, 12)
            if e > 0:
                continue
            u, w = x - X, z - Z
            d = math.hypot(u, w)
            front = z - 49 > 0 and e > -1.0 and abs(u) < 42
            for y in range(0, T):
                k.set(x, y, z, SEVEN[max(0, min(6, math.floor((u + 42) / 12)))] if front else BLACK if y == 0 else WOOD)
            lane = max(0, min(6, math.floor((u + 24.5) / 7)))
            seam = abs((u + 24.5) % 7) < 0.6 or abs((u + 24.5) % 7 - 7) < 0.6
            k.set(x, T, z, (WHITE if 27.6 < d <= 29 else SEVEN[lane] if 24.4 < d <= 27.6 else (GRAY if abs(d - 12) < 0.55 or d < 1.2 else SILVER if seam else SET)) if d <= 29 else SILVER if e > -1.2 else WOOD if (z + round(2 * math.sin(x * 0.07))) % 9 else 'spruce_planks')

    # ways up on to it: books that somebody has pushed against the edge
    def steps(x0, x1, z0, z1, way, tones):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                far = {'north': z - z0, 'west': x - x0, 'east': x1 - x}[way]
                h = max(0, T - far)
                for y in range(1, h + 1):
                    k.soft(x, y, z, tones[(h - y) % len(tones)])
                k.soft(x, 0, z, SET)
    steps(22, 34, 96, 101, 'north', ('red_terracotta', 'smooth_sandstone')), steps(74, 86, 96, 101, 'north', ('cyan_terracotta', 'smooth_sandstone'))

    # the card it reads from
    k.fill(X - 17, T + 5, 94, X + 17, T + 23, 95, 'smooth_sandstone').frame(X - 17, T + 5, 94, X + 17, T + 23, 94, WHITE)
    k.print_('SMILE', X + 0.5, T + 12, 93, 'north', BLACK)
    k.fill(X - 12, T + 8, 93, X + 12, T + 8, 93, 'red_concrete').fill(X - 13, T + 9, 93, X - 13, T + 9, 93, 'red_concrete').fill(X + 13, T + 9, 93, X + 13, T + 9, 93, 'red_concrete')
    ink(k, X, T + 10, 101, 'south', FACE, 'red_concrete')
    for x in (X - 12, X + 12):
        k.fill(x - 1, T + 1, 93, x + 1, T + 4, 95, 'polished_blackstone').fill(x - 3, T + 1, 91, x + 3, T + 1, 95, 'polished_blackstone')

    # the microphone, with a stair round its neck and a room in its head
    MZ = lambda y: 13 - 4.5 * math.sin(max(0.0, min(1.0, (y - T - 4) / 24)) * math.pi) + max(0, y - 34) * 0.16  # noqa: E731
    for x in range(X - 12, X + 13):
        for z in range(2, 25):
            d = math.hypot(x - X, z - 12)
            if d <= 10.4:
                k.fill(x, T + 1, z, x, T + (3 if d < 8.4 else 2 if d <= 9.4 else 1), z, 'polished_blackstone' if d < 8.4 else GRAY)
    for y in range(T + 3, 50):
        for x in range(X - 3, X + 4):
            for z in range(2, 24):
                if math.hypot(x - X, z - MZ(y)) <= 1.7:
                    k.set(x, y, z, 'polished_blackstone' if y % 3 else GRAY)
    HY, HZ = 57, 15
    for p in cells((X - 9, 46, 4, X + 9, 68, 26), lambda x, y, z: math.sqrt(((x - X) / 7.6) ** 2 + ((y - HY) / 9.6) ** 2 + ((z - HZ) / 7.6) ** 2) <= 1):
        d = math.sqrt(((p[0] - X) / 7.6) ** 2 + ((p[1] - HY) / 9.6) ** 2 + ((p[2] - HZ) / 7.6) ** 2)
        shell = d > 0.83
        k.set(*p, 'red_concrete' if shell and p[1] in (53, 54) else ('iron_block' if (p[0] + p[1]) % 3 == 0 or (p[2] + p[1]) % 3 == 0 else 'light_gray_stained_glass') if shell and p[1] > 54 else 'polished_blackstone' if shell or p[1] < 53 else 'air')
    twine(k, lambda y: (X, MZ(y)), 1.9, 4.3, T + 4, 53, 6.2, 1.2, 'polished_blackstone_slab', clear=3)
    for y in range(47, 54):
        k.set(X, y, round(MZ(y)), 'polished_blackstone')
    k.loot(X - 3, 53, HZ - 4, 'south').set(X + 5, 53, HZ - 2, 'barrel[facing=up]').set(X + 5, 54, HZ - 2, LAMP).set(X - 4, 53, HZ + 3, 'quartz_stairs[facing=south]').set(X, 66, HZ, LIT)
    k.note(X + 5, 53, HZ + 2, 'Red light', 'It has been on since before the first programme. Everything that is said on the desk comes in here first.', 'We listened. It says how sorry it is, and it says it to somebody by name, and the name is different every time.', facing='west')

    # the glass of water, a pencil against it and what lies at the bottom
    GX, GZ, RIM = 17, 20, T + 32
    for x in range(GX - 12, GX + 13):
        for z in range(GZ - 12, GZ + 13):
            d = math.hypot(x - GX, z - GZ)
            for y in range(T + 1, RIM + 1):
                big = 8.4 + (y - T) * 0.06
                if d > big:
                    continue
                if d > big - 1.45 or y < T + 3:
                    k.set(x, y, z, 'light_blue_stained_glass' if y < T + 3 or y == RIM else 'glass')
                else:
                    k.set(x, y, z, 'water' if y < RIM - 0 else 'air')
    k.loot(GX + 2, T + 3, GZ - 3, 'south').set(GX - 3, T + 3, GZ + 1, 'sea_lantern').set(GX + 4, T + 3, GZ + 2, 'gravel').set(GX - 1, T + 3, GZ + 4, 'gravel')
    z1, n = GZ + 9, RIM - T
    for i in range(-2, n + 14):
        t = i
        y, z = RIM - i * 0.9, z1 + i
        for x in range(GX - 4, GX + 5):
            for q in range(-4, 3):
                yy = round(y + q)
                if yy > T and max(abs(x - GX) * 0.9, abs(x - GX) * 0.45 + abs(q + 1) * 0.8) <= 2.5 and z < 94:
                    end = n / 0.9
                    k.soft(x, yy, z, 'pink_terracotta' if i < 2 else SILVER if i < 5 else 'stripped_birch_wood' if y < T + 5 else BLACK if False else 'yellow_concrete' if (x - GX) % 2 or q < 1 else 'yellow_terracotta')
    climb(k, [(GX, T + 1.5, z1 + (RIM - T) / 0.9 - 0.5), (GX, RIM + 1, z1), (GX, RIM + 1, z1 - 2)], 2.0, 'bamboo', head=4)

    # the vase
    VX, VZ = 90, 19
    bowl = [(T + 1, 5.4), (T + 3, 6.4), (T + 9, 9.2), (T + 14, 9.0), (T + 20, 5.4), (T + 23, 4.6), (T + 25, 6.0)]
    for x in range(VX - 11, VX + 12):
        for z in range(VZ - 11, VZ + 12):
            d, a = math.hypot(x - VX, z - VZ), math.atan2(z - VZ, x - VX)
            for y in range(T + 1, T + 26):
                big = table(bowl, y)
                if d <= big:
                    zig = abs(((a * 6 / TAU) % 1) - 0.5) * 6
                    k.set(x, y, z, ('blue_concrete' if abs((y - T - 9) - zig) < 0.9 or y in (T + 2, T + 21) else 'smooth_quartz') if d > big - 1.4 or y < T + 3 else 'mud' if y < T + 23 else 'air')
    for bx, by, bz, r, tone in ((VX - 7, 58, VZ - 3, 5.6, 'pink_wool'), (VX + 5, 50, VZ + 5, 5.0, 'yellow_wool'), (VX + 3, 66, VZ - 6, 6.0, 'white_wool')):
        stem = smooth([(VX, T + 6, VZ), (VX + (bx - VX) * 0.2, T + 25, VZ + (bz - VZ) * 0.2), (bx, by, bz)], 9)
        wire(k, stem, 0.75, {'green_concrete': 3, 'green_terracotta': 1})
        for p in cells((bx - 9, by - 3, bz - 9, bx + 9, by + 5, bz + 9), lambda x, y, z: True):
            d, a = math.hypot(p[0] - bx, p[2] - bz), math.atan2(p[2] - bz, p[0] - bx)
            petal = r * (0.62 + 0.38 * abs(math.cos(a * 3.5)))
            lift = by + 0.13 * d * d * 0.5
            if d <= 2.4 and by <= p[1] <= by + 1:
                k.set(*p, 'orange_wool')
            elif d <= petal and abs(p[1] - lift) < 0.8 and 0 <= p[0] < 108 and p[2] >= 0:
                k.set(*p, tone)
        for q in (0.35, 0.6):
            s = stem[int(len(stem) * q)]
            for i in range(5):
                for j in (0, 1):
                    if i == 1 or j == 0:
                        k.soft(s[0] + i * (1 if bx > VX else -1), s[1] + i * 0.6, s[2] + j, 'green_wool')
    k.set(VX - 9, T + 1, VZ + 9, 'pink_wool').set(VX - 11, T + 1, VZ + 11, 'white_wool').set(VX - 6, T + 1, VZ + 12, 'pink_carpet')

    # the script, and the clock that counts down to it
    for i, (dx, dz, tone) in enumerate(((0, 0, WHITE), (1, 0, 'smooth_quartz'), (0, 1, WHITE), (1, 1, 'smooth_quartz'), (0, 0, WHITE))):
        k.fill(7 + dx, T + 1 + i, 74 + dz, 24 + dx, T + 1 + i, 90 + dz, tone)
    for r in range(6):
        k.fill(9, T + 5, 76 + r * 2, 22 - (r * 5) % 7, T + 5, 76 + r * 2, GRAY)
    k.set(20, T + 5, 88, 'red_concrete').set(21, T + 5, 88, 'red_concrete')
    for i in range(5):
        k.fill(25 + 5 - i, T + 1, 78, 25 + 5 - i, T + 1 + i, 81, 'smooth_sandstone' if i % 2 else 'red_terracotta')
    k.fill(82, T + 1, 78, 102, T + 14, 88, BLACK).frame(82, T + 1, 77, 102, T + 14, 77, SILVER).fill(83, T + 2, 77, 101, T + 13, 77, BLACK)
    ink(k, 92, T + 3, 60, 'north', (' #  ###', '##  # #', ' #  # #', ' #  # #', '### ###'), 'red_concrete', deep=0) if False else None
    for text, off in (('1', 4), ('0', -4)):
        lit, wide = pixels(text)
        for i, j in lit:
            for a in range(2):
                for b in range(2):
                    k.set(92 + off + 2 - (i * 2 + a) + 1, T + 3 + (4 - j) * 2 + b, 76, 'redstone_block' if (i + j) % 5 == 0 else 'red_concrete')
    k.air(84, T + 2, 80, 100, T + 12, 86).air(91, T + 1, 87, 93, T + 4, 88).fill(84, T + 1, 80, 100, T + 1, 86, 'spruce_planks')
    k.air(91, T + 2, 87, 93, T + 4, 88)
    y = T + 2
    k.bed(86, y, 82, 'west', 'light_blue').bed(86, y, 85, 'west', 'white').set(85, y, 84, 'barrel[facing=up]').set(85, y + 1, 84, LAMP).table(95, y, 82, 3, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake'), 'spruce_stairs').set(100, y, 86, 'smoker[facing=west,lit=true]').set(100, y, 85, 'crafting_table')
    k.loot(98, y, 86, 'north', kind='barrel').lamps(y + 6, (89, 83), (96, 85))
    k.note(X - 6, T + 1, 86, 'Running Order', 'Continuity. Desk, lights, smile. When the red light is on, speak. When it is off, keep speaking.',
           'Nobody has been given a script for this part. The one at the desk has been saying it for a long time and the mouth still moves.', facing='north')
    # lights at the corners of the ring
    for x, z in ((26, 34), (82, 34), (28, 72), (80, 72)):
        k.lamp(x, T + 1, z, 6, 'iron_bars', foot='smooth_stone')
    k.lair((X, T + 1, Z), (X, T + 1, Z + 20))
    studio(k, lambda x, z: min(54 - abs(x - 54), 51 - abs(z - 51)))
    k.finish(ground=SET)
    return k


# the field post

def post(c):
    k = Big(c.build('testcard_post', (68, 62, 58), 'a clapperboard as big as a barn, propped up with its jaw open. It says scene 12, take 41. The Division has its camp in the lean-to behind it, and the long cable goes in at the back'))
    seed(k, 'clap')
    X, LEAN = 33, 20
    O = (X, 1.0, 40)
    into, out = turned(O, 0, -LEAN, 0), outof(O, 0, -LEAN, 0)
    A, H, D = 27.0, 34.0, 2.2
    BOARD = {BLACK: 1}

    def stripe(u):
        return WHITE if math.floor(u / 6) % 2 else BLACK
    for x in range(X - 30, X + 31):
        for y in range(0, 60):
            for z in range(4, 48):
                u, v, w = into(x, y, z)
                if abs(u) <= A and 0 <= v <= H and abs(w) <= D:
                    front = w > D - 1.1
                    what = BLACK
                    if front:
                        if abs(u) > A - 1.2 or v > H - 5.6 and v <= H and False:
                            what = SILVER
                        elif v > H - 6:
                            what = stripe(u + (v - H) * 0.8)
                        elif v > H - 7.2 or abs(v - 13.2) < 0.6 or abs(v - 6.2) < 0.55 and u > 0 or abs(u) < 0.6 and v < 13.2:
                            what = SILVER
                    elif w < -D + 1.1:
                        what = 'spruce_planks' if (u + 27) % 9 > 1 else 'stripped_spruce_log[axis=y]'
                    k.set(x, y, z, what)
                # the upper jaw, on a hinge at the left end and wide open
                uu, vv = u + A - 2, v - H - 1.5
                a = math.radians(27)
                p, q = uu * math.cos(a) + vv * math.sin(a), -uu * math.sin(a) + vv * math.cos(a)
                if -2 <= p <= 2 * A - 2 and 0 <= q <= 5.4 and abs(w) <= D:
                    k.set(x, y, z, stripe(-(p + (q - 3) * 0.8)) if w > D - 1.1 or w < -D + 1.1 else BLACK)
                if math.hypot(uu, vv + 0.4) <= 2.6 and abs(w) <= D + 0.9:
                    k.set(x, y, z, 'iron_block')

    def chalk(text, u0, v0, size, tone=WHITE):
        """Written on the front of the board, however it leans."""
        lit, wide = pixels(text)
        for i, j in lit:
            for a in range(size):
                for b in range(size):
                    p = out(u0 + i * size + a - wide * size / 2 + 0.5, v0 + (4 - j) * size + b, D - 0.4)
                    x, y, z = round(p[0]), round(p[1]), round(p[2])
                    for q in (z + 1, z, z - 1):
                        if not k.empty(x, y, q):
                            k.set(x, y, q, tone)
                            break
    chalk('SCENE 12', 0, 21, 1), chalk('TAKE', -13, 7, 1), chalk('41', 13, 7.4, 1, 'yellow_concrete'), chalk('E 8', -13, 0.8, 1), chalk('DAY', 13, 0.6, 1)

    # the props it leans on, and the sheet over them that makes a house of it
    BACK = 8
    for x in range(X - 24, X + 25):
        for z in range(BACK, 42):
            u, v, w = into(x, 1, z)
            roof = None
            for y in range(1, 40):
                uu, vv, ww = into(x, y, z)
                if ww >= -D - 0.4:
                    roof = y
                    break
            top = min(24, round(4 + (z - BACK) * 0.72 + 0.5 * math.sin(x * 0.55)))
            zz = out(0, 0, 0)[2] - (top - 1) * math.tan(math.radians(LEAN)) - D - 1
            if z < zz:
                k.soft(x, top, z, ('lime_wool' if (x // 6) % 2 else 'white_wool') if abs(x - X) < 24 else 'white_wool')
                k.set(x, 0, z, 'spruce_planks' if x % 4 else 'stripped_spruce_log[axis=z]')
                if abs(x - X) == 24:
                    for y in range(1, top):
                        k.soft(x, y, z, 'white_wool' if (y + z) % 5 else 'light_gray_wool')
            elif z < 40 and k.empty(x, 1, z):
                k.set(x, 0, z, 'spruce_planks')
                if abs(x - X) == 24:
                    for y in range(1, 26):
                        if into(x, y, z)[2] < -D and y < top:
                            k.soft(x, y, z, 'white_wool')
        for y in range(1, round(4 + 0.5 * math.sin(x * 0.55))):
            k.soft(x, y, BACK, 'white_wool')
    for x in (X - 24, X - 12, X, X + 12, X + 24):
        tie(k, (x, 1, BACK + 1), (x, 24, 30), 'stripped_spruce_wood')
        k.fill(x, 1, 16, x, 8, 16, 'stripped_spruce_log[axis=y]')
    # two ways in, at the ends
    for s in (-1, 1):
        k.air(X + s * 24, 1, 24, X + s * 24, 4, 27).fill(X + s * 24, 5, 23, X + s * 24, 5, 28, 'stripped_spruce_log[axis=z]')
        for z in (23, 28):
            k.fill(X + s * 24, 1, z, X + s * 24, 5, z, 'stripped_spruce_log[axis=y]')
    # the camp
    k.bed(X - 18, 1, 15, 'north', 'lime').bed(X - 15, 1, 15, 'north', 'white').bed(X - 8, 1, 15, 'north', 'yellow').set(X - 17, 1, 14, 'barrel[facing=up]').set(X - 17, 2, 14, LAMP).set(X - 6, 1, 14, 'barrel[facing=up]').set(X - 6, 2, 14, 'candle[candles=3,lit=true]')
    k.table(X - 3, 1, 24, 6, 3, 'spruce', ('lantern', 'cake', 'candle[candles=2,lit=true]', 'potted_fern'), 'spruce_stairs')
    for x, z, h in ((X + 16, 14, 2), (X + 17, 14, 3), (X + 18, 14, 1), (X + 16, 13, 1), (X + 19, 15, 2), (X + 14, 13, 2), (X + 20, 17, 1)):
        for y in range(h):
            k.soft(x, 1 + y, z, 'barrel[facing=%s]' % ('up' if (x + y) % 2 else 'south'))
    k.loot(X + 12, 1, 14, 'south', kind='barrel').set(X - 20, 1, 21, 'smoker[facing=east,lit=true]').set(X - 20, 1, 22, 'crafting_table').set(X - 20, 1, 19, 'smithing_table').set(X - 20, 1, 18, 'grindstone[face=floor,facing=east]')
    k.fill(X - 20, 2, 21, X - 20, 13, 21, 'polished_blackstone_wall')
    k.lamps(6, (X - 12, 22), (X + 9, 22), (X, 18))
    k.note(X + 4, 1, 20, 'Field Post, E8', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
           'Do not unplug the long cable. We do not know what is on the other end and the tone has been steady since we pulled it in.', facing='south')
    k.zone('post', X - 18, 1, 17, X + 18, 4, 28).zone('bed', X - 18, 1, 14, X - 18, 1, 15).zone('storage', X + 14, 1, 13, X + 20, 2, 17).zone('bench', X - 20, 1, 18, X - 20, 1, 22)
    # up the back of the board, along the lower jaw and into the hinge
    lx = X + 20
    y1 = 0
    marks = []
    for i in range(0, 33):
        y = 1 + i
        z = next((q for q in range(6, 47) if not k.empty(lx - 3, y, q) and into(lx - 3, y, q)[2] > -D - 1.6), None)
        if z is None:
            continue
        marks.append((y, z))
    y, last = 1, None
    for y, z in marks:
        k.soft(lx - 3, y, z - 1, 'ladder[facing=north]') if False else None
    # half steps up the slope of its back, in one long run
    path = []
    u0, u1, high = 22.0, -21.0, 31.5
    run = []
    for i in range(3):
        a, b = (u0, u1) if i % 2 == 0 else (u1, u0)
        run.append((a, b, 1 + high * i / 3, 1 + high * (i + 1) / 3))
    tops = {}
    for i, (a, b, h0, h1) in enumerate(run):
        for j in range(87):
            t = j / 86
            u, h = a + (b - a) * t, h0 + (h1 - h0) * t
            zz = 40 - (h - 1) * math.tan(math.radians(LEAN)) - D / math.cos(math.radians(LEAN)) - 1.2
            for q in (((0, 1) if i % 2 == 0 else (2, 3)) if 0.07 < t < 0.93 else (0, 1, 2, 3)):
                key = (round(X + u), round(zz - q))
                highs = tops.setdefault(key, [])
                hh = round(h * 2) / 2
                if not any(abs(hh - o) < 2.4 for o in highs):
                    highs.append(hh)
    lay(k, tops, 'spruce', head=3, under=None)
    for (x, z), highs in tops.items():
        for h in highs:
            y = math.ceil(h)
            for q in range(y, y + 3):
                if k.name(x, q, z).endswith('_wool') or k.name(x, q, z).startswith('stripped_spruce'):
                    k.set(x, q, z, 'air')
    for x in range(X - 22, X - 18):
        for z in range(22, 28):
            if k.empty(x, 32, z) or k.name(x, 32, z).endswith('_slab'):
                k.set(x, 32, z, 'spruce_planks').air(x, 33, z, x, 35, z)
    ty = round(H * math.cos(math.radians(LEAN))) + 1
    tz = round(40 - H * math.sin(math.radians(LEAN)))
    k.loot(X - 18, over(k, X - 18, tz, 20, 14), tz, 'south')
    k.note(X - 14, over(k, X - 14, tz, 20, 14), tz, 'Between two', 'It has been open since we came. Take 41 has begun and nobody has said so.', 'We sleep under it. When it shuts we would like to be told.', facing='south')
    put(k, X - 21, tz, LAMP, 20, 14)
    # the cable
    wire(k, smooth([(X + 6, 1, 9), (X + 8, 1, 4), (X - 8, 1, 3), (X - 26, 1, 7), (X - 31, 1, 24), (X - 30, 1, 44), (X - 12, 1, 54), (X + 10, 1, 55)], 8), 0.6, 'black_wool')
    k.fill(X + 6, 1, 10, X + 6, 1, 13, 'black_wool')
    # chalk, and a duster
    k.lump((44, 1, 46, 62, 5, 54), lambda x, y, z: rod((x, y, z), (47, 2.4, 51), (58, 2.4, 48), 1.7), {'smooth_quartz': 3, WHITE: 1})
    k.fill(12, 1, 47, 21, 2, 51, 'stripped_spruce_wood').fill(12, 3, 47, 21, 4, 51, 'gray_wool')
    for x, z in ((8, 50), (60, 42), (5, 14), (62, 14), (34, 50)):
        k.lamp(x, 1, z, 5, 'iron_bars', foot='smooth_stone')
    studio(k, lambda x, z: min(34 - abs(x - 34), 29 - abs(z - 29)))
    k.finish(ground=SET)
    return k


# the white dot, the thin point

def white_dot(c):
    k = Big(c.build('testcard_white_dot', (88, 66, 72), 'the picture going out. Its seven colours run down out of the frame like water down a sink, turning as they go, and where they end the dot hangs over the floor. One can climb up to the frame and jump in. '
                    'The dot is soft'))
    seed(k, 'dot')
    X, Z, DY, TOP = 44, 36, 6, 54
    A, B = 37.0, 27.5

    def frame(y):
        t = max(0.0, min(1.0, (y - DY - 3) / (TOP - DY - 3)))
        s = t ** 2.3
        return 1.9 + (A - 1.9) * s, 1.9 + (B - 1.9) * s, 3.7 * (1 - t) ** 1.7, t
    for y in range(DY + 6, TOP + 1):
        a, b, turn, t = frame(y)
        a1, b1 = frame(y + 1)[:2]
        ca, sa = math.cos(turn), math.sin(turn)
        r = min(a, b) * (1.0 - 0.86 * t)
        big = math.ceil(max(a1, b1) * 1.3) + 3
        for x in range(X - big, X + big + 1):
            for z in range(Z - big, Z + big + 1):
                u, w = (x - X) * ca + (z - Z) * sa, -(x - X) * sa + (z - Z) * ca
                e = brick((u, 0, w), a, 99, b, r)
                grow = min(6.0, max(1.5, (a1 - a) * 1.02 + 0.6))
                if -0.6 <= e <= grow and brick((u, 0, w), a1 + 0.7, 99, b1 + 0.7, r) <= 0.2:
                    i = max(0, min(6, math.floor((u / a + 1) * 3.5)))
                    k.set(x, y, z, SEVEN[i])
    # the dot, and four threads that still hold it
    for p in cells((X - 5, 1, Z - 5, X + 5, DY + 5, Z + 5), lambda x, y, z: math.dist((x, y * 0.92, z), (X, DY * 0.92, Z)) <= 3.0):
        k.set(*p, 'powder_snow' if p[1] >= DY + 1 and math.hypot(p[0] - X, p[2] - Z) < 2.3 else 'pearlescent_froglight[axis=y]' if (p[0] + p[1] + p[2]) % 3 == 0 else 'sea_lantern' if (p[0] + p[1]) % 2 else 'smooth_quartz')
    for i in range(4):
        a = TAU * i / 4 + 0.6
        tie(k, (X + 2.4 * math.cos(a), DY + 1.6, Z + 2.4 * math.sin(a)), (X + 2.8 * math.cos(a), DY + 7, Z + 2.8 * math.sin(a)), SEVEN[i * 2])

    # the frame it runs out of, on four poles. One of them has a stair round it
    for x in range(X - 41, X + 42):
        for z in range(Z - 32, Z + 33):
            out_ = max(abs(x - X) - A, abs(z - Z) - B)
            if 0 < out_ <= 4:
                k.set(x, TOP, z, BLACK if out_ <= 1 or out_ > 3 else 'smooth_stone')
                if out_ > 3:
                    k.set(x, TOP + 1, z, SILVER)
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = X + sx * (A + 2), round(Z + sz * (B + 2))
            px = round(px)
            k.fill(px, 1, pz, px, TOP - 1, pz, 'iron_block').fill(px - 2, 0, pz - 2, px + 2, 0, pz + 2, GRAY)
            for i in range(1, 7):
                k.soft(px - sx * i, TOP - 7 + i, pz, SILVER).soft(px, TOP - 7 + i, pz - sz * i, SILVER)
    px, pz = X - round(A + 2), Z - round(B + 2) + 0
    pz = round(Z - (B + 2))
    helix(k, px, pz, 0.9, 3.1, 1, TOP + 1, 'smooth_stone_slab', turn=0.4, per=6)
    k.fill(px, 1, pz, px, TOP + 2, pz, 'iron_block').set(px, TOP + 3, pz, LAMP)
    # what somebody has put up there
    qx, qz = X + 39, Z + 29
    k.loot(qx, TOP + 1, qz, 'west').set(qx, TOP + 1, qz - 2, 'barrel[facing=up]').set(qx, TOP + 2, qz - 2, LAMP).set(qx - 2, TOP + 1, qz, 'quartz_stairs[facing=south]').set(qx - 3, TOP + 1, qz, 'quartz_stairs[facing=south]')
    k.note(qx - 5, TOP + 1, qz, 'What was on', 'We stood here and watched it go. It was not a good programme. We would give a lot to see the end of it.', 'It is all right to jump. You come out where it does.', facing='north')
    for x, z in ((X - 39, Z + 29), (X + 39, Z - 29)):
        k.set(x, TOP + 1, z, LAMP)

    # the floor under it, dark, with the glow of what it was
    for x in range(88):
        for z in range(72):
            d, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
            if d < 25 + 2.5 * math.sin(a * 5) + 1.5 * math.sin(a * 9):
                i = math.floor(((a + d * 0.10) / TAU * 14) % 14)
                k.set(x, 0, z, WHITE if d < 3.4 else SEVEN[i // 2] if i % 2 == 0 and d < 14 + 3 * math.sin(i * 2.3) else GRAY if (x + z) % 9 == 0 else BLACK)
    for i in range(14):
        a = TAU * i / 14 + 0.2
        x, z = round(X + 17 * math.cos(a)), round(Z + 17 * math.sin(a))
        way = ('west' if math.cos(a) > 0 else 'east') if abs(math.cos(a)) > abs(math.sin(a)) else 'north' if math.sin(a) > 0 else 'south'
        if i not in (3, 10):
            k.set(x, 1, z, 'quartz_stairs[facing=%s]' % {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}[way])
    k.loot(X + 21, 1, Z - 6, 'west', kind='barrel').set(X + 21, 1, Z - 4, LAMP)
    k.note(X - 6, 1, Z + 20, 'Thin Place', 'A white dot, about the size of a door. It was left behind when the set went off and it has been shrinking since.',
           'Anything that went in came out of a different set. We did not go in. We threw a chair. The chair came back and was a different chair.', facing='north')
    k.zone('thin', X - 5, 1, Z - 4, X + 5, 5, Z + 4)
    for x, z in ((X - 24, Z + 18), (X + 24, Z + 18), (X - 22, Z - 16), (X + 24, Z - 20)):
        k.lamp(x, 1, z, 4, 'iron_bars', foot='smooth_stone')
    studio(k, lambda x, z: max(29 - math.hypot(x - X, z - Z), 5 - min(math.hypot(x - X - sx * 39, z - Z - sz * 29.5) for sx in (-1, 1) for sz in (-1, 1))))
    k.finish(ground=SET)
    return k


# the one they made earlier

def made_earlier(c):
    k = Big(c.build('testcard_made_earlier', (92, 70, 86), 'the cake out of a programme about cooking. It was made earlier. A slice has been cut and the fork still leans on the stand, and somebody has eaten his way in from the cut, round and up to the candle'))
    seed(k, 'cake')
    X, Z, P = 38, 38, 12
    R, TOPY = 26.5, P + 30
    SPONGE, JAM, CREAM, ICING = {'yellow_terracotta': 1, 'sandstone': 3, 'smooth_sandstone': 2}, {'red_concrete': 3, 'red_terracotta': 1}, {WHITE: 2, 'smooth_quartz': 2}, {'pink_concrete': 4, 'pink_wool': 1}
    CUT0, CUT1 = 0.12, 1.18
    # the stand
    foot = [(1, 17.5), (2, 17.0), (3, 8.0), (5, 4.4), (8, 3.8), (10, 6.0), (11, 12.0)]
    for x in range(X - 34, X + 35):
        for z in range(Z - 34, Z + 35):
            d, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
            for y in range(1, P):
                if d <= table(foot, y):
                    k.set(x, y, z, 'light_blue_stained_glass' if y > 2 or d > 15.5 else 'smooth_quartz')
            if d <= 32 + 0.7 * math.cos(a * 24):
                k.set(x, P, z, 'smooth_quartz' if d < 30.6 else 'light_blue_concrete')
            elif d <= 33.2:
                k.set(x, P + 1, z, 'light_blue_stained_glass')
    # the cake
    def drip(a):
        return 5.5 + 3.2 * math.sin(a * 9 + 1) + 2.2 * math.sin(a * 17)
    for x in range(X - 28, X + 29):
        for z in range(Z - 28, Z + 29):
            d, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
            if d > R or CUT0 < a < CUT1 and d > 1.5:
                continue
            for y in range(P + 1, TOPY + 1):
                h = y - P
                if h > 27 + (2 if d < R - 2 else 1):
                    continue
                side, top = d > R - 1.6, h >= 28
                if top or side and h > 28 - drip(a):
                    what = ICING
                elif side:
                    what = CREAM
                else:
                    what = JAM if h in (9, 10, 19) else CREAM if h in (11, 20, 21) else SPONGE
                k.set(x, y, z, what)
    # roses of cream round the edge with a cherry on each
    for i in range(13):
        a = CUT1 + 0.22 + (TAU - (CUT1 - CUT0) - 0.44) * i / 12
        bx, bz = X + 21.4 * math.cos(a), Z + 21.4 * math.sin(a)
        for q, r in ((0, 3.6), (1, 3.4), (2, 2.7), (3, 1.9)):
            for x in range(int(bx) - 5, int(bx) + 7):
                for z in range(int(bz) - 5, int(bz) + 7):
                    if math.hypot(x - bx, z - bz) <= r + 0.35 * math.cos(math.atan2(z - bz, x - bx) * 5 + q):
                        k.set(x, P + 30 + q, z, 'white_wool' if (q + i) % 2 else 'smooth_quartz')
        k.lump((bx - 3, P + 33, bz - 3, bx + 3, P + 39, bz + 3), lambda x, y, z, bx=bx, bz=bz: math.dist((x, y, z), (bx, P + 35.4, bz)) - 2.1, {'red_concrete': 3, 'red_wool': 1})
        if i % 3 == 1:
            tie(k, (bx, P + 37, bz), (bx + 1.4, P + 41, bz + 0.8), 'green_terracotta')
    # the candle
    for y in range(P + 30, P + 46):
        for x in range(X - 3, X + 4):
            for z in range(Z - 3, Z + 4):
                if math.hypot(x - X, z - Z) <= 2.3:
                    k.set(x, y, z, 'light_blue_concrete' if (y + math.floor((math.atan2(z - Z, x - X) + math.pi) / TAU * 6)) % 6 < 3 else WHITE)
    k.set(X, P + 46, Z, BLACK).set(X, P + 47, Z, 'shroomlight').lump((X - 3, P + 47, Z - 3, X + 3, P + 54, Z + 3), lambda x, y, z: math.hypot(x - X, z - Z) - table([(P + 47, 0.8), (P + 49, 1.7), (P + 52, 0.8), (P + 53, 0.2)], y), {'shroomlight': 2, 'ochre_froglight[axis=y]': 1})

    # where somebody has eaten his way in. It goes round twice and gets to the candle
    way = []
    n = 54
    for i in range(n + 1):
        t = i / n
        a = CUT0 - 0.02 - t * (TAU * 1.46)
        r = 17.5 - 6.5 * max(0.0, t - 0.55) / 0.45
        way.append((X + r * math.cos(a), P + 2 + 21.0 * t, Z + r * math.sin(a)))
    burrow(k, way, 1.75, None, high=4, keep=lambda x, y, z: y > P + 1 and y < P + 29)
    climb(k, way, 2.6, 'smooth_sandstone', head=3)

    def den(t, r, high=5):
        """A room off the way, eaten out of the sponge."""
        i = int(t * n)
        x0, y0, z0 = way[i]
        d = math.hypot(x0 - X, z0 - Z)
        s = (d - 5.6) / d if d > 14 else (d + 5.6) / d
        cx, cz, y = round(X + (x0 - X) * s), round(Z + (z0 - Z) * s), round(y0)
        k.hollow((cx - r - 1, y, cz - r - 1, cx + r + 1, y + high + 1, cz + r + 1), lambda x, q, z: math.sqrt(((x - cx) / r) ** 2 + ((z - cz) / r) ** 2 + ((q - y) / high) ** 2) - 1)
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                if math.hypot(x - cx, z - cz) <= r and k.empty(x, y, z) and not k.name(x, y - 1, z).endswith('_slab'):
                    k.set(x, y - 1, z, 'smooth_sandstone' if (x + z) % 3 else 'yellow_terracotta')
        return cx, y, cz
    x, y, z = den(0.16, 5)
    k.bed(x, y, z, 'west', 'pink').bed(x, y, z + 2, 'west', 'white').set(x + 1, y, z - 2, 'barrel[facing=up]').set(x + 1, y + 1, z - 2, LAMP)
    x, y, z = den(0.44, 5)
    k.table(x - 1, y, z, 3, 2, 'birch', ('cake', 'candle[candles=3,lit=true]')).set(x, y, z - 2, 'birch_stairs[facing=north]').loot(x + 2, y, z + 2, 'north', kind='barrel').set(x - 2, y, z - 2, 'white_wool')
    x, y, z = way[-1]
    a = math.atan2(z - Z, x - X)
    for q in range(12, 0, -1):
        for w in (-1, 0, 1):
            px, pz = round(X + q * math.cos(a) - w * math.sin(a)), round(Z + q * math.sin(a) + w * math.cos(a))
            k.air(px, P + 23, pz, px, P + 25, pz)
            if not k.name(px, P + 22, pz).endswith('_slab'):
                k.set(px, P + 22, pz, 'smooth_sandstone')
    k.hollow((X - 5, P + 23, Z - 5, X + 5, P + 28, Z + 5), lambda x, y, z: math.sqrt(((x - X) / 4.6) ** 2 + ((z - Z) / 4.6) ** 2 + ((y - P - 23) / 4.6) ** 2) - 1)
    for x in range(X - 4, X + 5):
        for z in range(Z - 4, Z + 5):
            if k.empty(x, P + 23, z):
                k.set(x, P + 22, z, 'pink_wool' if (x + z) % 2 else WHITE)
    s = -1 if math.cos(a) > 0 else 1
    k.loot(X + s * 2, P + 23, Z - 1, 'south').set(X + s * 2, P + 23, Z + 1, 'barrel[facing=up]').set(X + s * 2, P + 24, Z + 1, LAMP)
    k.note(X, P + 23, Z - 3, 'The coin', 'There is always one baked in. Whoever gets it in his slice may make a wish.', 'We found it and wished for the programme to begin. That was the wrong wish. It is back in for the next one.', facing='south')
    # a ladder from the wish up to the icing
    lx, lz = X - s * 3, Z + 2
    top = P + 29
    for y in range(P + 23, top + 1):
        k.set(lx, y, lz + 1, SPONGE if y < P + 28 else ICING).set(lx, y, lz, 'ladder[facing=north]')
    k.air(lx, top + 1, lz, lx, top + 2, lz)

    # the slice, on a plate of its own
    SX, SZ = 72, 66
    for x in range(SX - 18, min(92, SX + 19)):
        for z in range(SZ - 18, min(86, SZ + 19)):
            d = math.hypot(x - SX, z - SZ)
            if d <= 17:
                k.set(x, 1, z, 'smooth_quartz' if d < 15.4 else 'light_blue_concrete')
    for x in range(SX - 14, SX + 12):
        for z in range(SZ - 14, SZ + 14):
            u, w = x - SX + 12, z - SZ
            if u < 0 or math.hypot(u, w) > 23 or abs(w) > u * 0.42:
                continue
            for h in range(1, 18):
                rim = math.hypot(u, w) > 21.4
                what = ICING if h >= 16 or rim and h > 9 + 2 * math.sin(w) else CREAM if rim or h in (6, 11) else JAM if h in (5, 10) else SPONGE
                if math.dist((u, h, w), (3.5, 15, 0)) > 4.6:
                    k.set(x, 1 + h, z, what)
    k.lump((SX + 2, 18, SZ - 4, SX + 10, 26, SZ + 4), lambda x, y, z: min(math.dist((x, y, z), (SX + 6, 22.4, SZ)) - 2.0, max(abs(y - 19.6) - 1.4, math.hypot(x - SX - 6, z - SZ) - 3.2)), lambda x, y, z: 'red_concrete' if y > 20 else 'white_wool')

    # the fork, which is the way up on to the stand
    fz = Z + 8
    STEEL = {'iron_block': 5, 'light_gray_concrete': 1}
    fx0, fx1 = 88, X + 31
    for x in range(fx1 - 6, fx0 + 1):
        t = (fx0 - x) / (fx0 - fx1)
        h = 1 + (P + 1) * min(1.0, t)
        wide = 3 if t < 0.12 else 1.6 if t < 0.62 else 4
        for w in range(-4, 5):
            if abs(w) <= wide and (t < 0.78 or abs(w) in (0, 2, 4)):
                k.set(x, round(h) - 1 if round(h) > 1 else 1, fz + w, STEEL)
    climb(k, [(fx0 - 0.5, 1.6, fz), (fx1, P + 1.5, fz), (fx1 - 4, P + 1.5, fz)], 3.0, 'smooth_stone', under='iron_block', head=4)
    # the bowl it was made in, with the whisk still standing in it
    BX, BZ = 16, 72
    for x in range(BX - 14, BX + 15):
        for z in range(BZ - 14, min(86, BZ + 15)):
            d = math.hypot(x - BX, z - BZ)
            for y in range(1, 16):
                big = 6.0 + 7.4 * math.sin(min(1.0, y / 15) * math.pi / 2)
                if d <= big:
                    k.set(x, y, z, ('light_blue_concrete' if y in (6, 7, 12, 13) else WHITE) if d > big - 1.5 or y < 2 else 'yellow_concrete' if y == 14 and (x + z) % 5 else 'sandstone' if y <= 14 else 'air')
    for i in range(6):
        a = TAU * i / 6
        wire(k, smooth([(BX + 2, 13, BZ), (BX + 2 + 4.4 * math.cos(a), 17, BZ + 4.4 * math.sin(a)), (BX + 4 + 3.4 * math.cos(a), 24, BZ + 3.4 * math.sin(a)), (BX + 6, 30, BZ)], 6), 0.55, 'iron_block')
    bar(k, (BX + 6, 30, BZ), (BX + 10, 44, BZ), 1.5, {'red_concrete': 1})
    k.note(74, 1, 44, 'Made earlier', 'Here is one we made earlier. How much earlier is not on the card.', 'It does not go stale. We have tried it every day to be sure.', facing='south')
    for x, z in ((66, 38), (88, 50), (40, 80), (4, 52), (72, 12), (8, 12)):
        k.lamp(x, 1, z, 5, 'iron_bars', foot='smooth_stone')
    studio(k, lambda x, z: min(46 - abs(x - 46), 43 - abs(z - 43)))
    k.finish(ground=SET)
    return k
