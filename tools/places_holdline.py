"""The places of Please Hold, copy A10.

The thought they all belong to: people here were told it would not be long. What is left of them is what they waited with, and it has grown a little with every hour: a paper on a bench, a number off a
roll, a bell on a counter, an egg timer, the shoes they stood in. The things have kept their place in the queue. Nobody is in it, and the line is still open.

  holdline_bus_stop    a bench as long as a street and a newspaper over somebody who is no longer under it. It says LATE
  holdline_ticket_row  what the numbers come out of. The strip is the way in and the first number was in the middle of the roll
  holdline_dial        the telephone. The Agent waits on its dial, the handset is a bridge and the cord a stair
  holdline_subject     one small telephone on one small table, and the shoes of everybody who waited for it
  holdline_thin_point  the bowl the dish left and what was put up instead, a tin can on a string
  holdline_post        the camp under the bell on the counter
  holdline_timer       new: the timer somebody turned over to see how long it would be
"""

import math

import numpy as np

from craft import DIRS  # noqa: F401
from places_forms import letters, pixels, stand_on, winding  # noqa: F401
from places_local import helix  # noqa: F401
from places_outlook import around  # noqa: F401
from places_titan import CHAIN, HANGING, LANTERN, TAU, Pose, Titan, bar, bend, chain_of, cube, cutout, egg, fuse, hoop, lathe, noise, rod  # noqa: F401

TILE, FELT, CREAM, LINE = 'cc:waiting_tile', 'cc:hold_felt', 'cc:handset_plastic', 'cc:queue_line'
BLACK = {'black_concrete': 9, 'polished_blackstone': 1}
SILVER = {'light_gray_concrete': 6, 'smooth_stone': 1}
WHITE, YELLOW = 'white_concrete', 'yellow_concrete'
PAVED = {TILE: 5, FELT: 1}
WOOD = {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 2}


def draw(c):
    for place in (bus_stop, ticket_row, dial, subject, thin_point, post, timer):
        place(c)


# the bench, and the paper on it

def _print(u, v):
    """A column of newspaper at u to the side and v down: words nobody can make out, and white between them."""
    i, a = u // 13, u % 13
    if a > 10:
        return 'white_concrete'
    if v % 2:
        return 'white_concrete'
    n = (i * 7 + v * 5) % 11
    gone = (a * 3 + n * 5 + v) % 9 in (2, 5)
    last = v % 12 == 10 and a > 3 + n % 5
    return 'white_concrete' if gone or last else 'light_gray_concrete' if (a + n) % 5 else 'gray_concrete'


def bus_stop(c):
    k = Titan(c.build('holdline_bus_stop', (106, 76, 60), 'the first stop on the queue: a bench as long as a street with a newspaper spread over somebody who is no longer under it, a cup of tea at one end and the sign at the other. '
                      'The stop itself is below it, in the size people are. Everybody was told it would not be long and has been very good about it'))
    for x in range(2, 104):
        for z in range(2, 58):
            if (x - 2) + (z - 2) > 2 and (103 - x) + (57 - z) > 2:
                k.set(x, 0, z, LINE if z == 50 and x % 6 < 4 else PAVED)
    seat, front, back = 21, 42, 13
    iron = {'green_concrete': 5, 'green_terracotta': 1}
    # Cast ends, slats and a back that leans.
    for x in (13, 52, 86):
        k.lump((x - 4, 0, 2, x + 4, 48, 48), lambda p, x=x: np.maximum(np.abs(p[0] - x) - 1.6, np.minimum(np.minimum(np.minimum(
            np.sqrt((p[1] - 0) ** 2 + (p[2] - 40) ** 2) * 0 + bar(p, (x, 0, 41), (x, seat - 1, 36), 1.7), bar(p, (x, 0, 9), (x, seat - 1, 17), 1.7)), bar(p, (x, seat - 2, 12), (x, seat - 2, 41), 1.5)),
            np.minimum(bar(p, (x, seat - 2, 14), (x, 46, 6), 1.6), np.maximum(np.abs(np.hypot(p[1] - 10, p[2] - 26) - 6) - 1, 0 * p[0])))), iron)
    for x in (13, 86):
        k.lump((x - 4, 18, 8, x + 4, 40, 48), lambda p, x=x: np.maximum(np.abs(p[0] - x) - 1.6, np.minimum(np.minimum(bar(p, (x, seat, 38), (x, 31, 40), 1.4), bar(p, (x, 31, 40), (x, 33, 13), 1.5)), np.maximum(np.hypot(p[1] - 31, p[2] - 41) - 2.6, 1 - np.hypot(p[1] - 31, p[2] - 41)))), iron)
    for n in range(5):
        k.fill(5, seat - 2, back + n * 6, 94, seat, back + n * 6 + 4, WOOD)
        if n < 4:
            k.fill(5, seat - 2, back + n * 6 + 5, 94, seat - 1, back + n * 6 + 5, 'dark_oak_planks')
    for n in range(3):
        y = 26 + n * 7
        for j in range(5):
            z = round(13 - (y + j - 20) * 0.3)
            k.fill(5, y + j, z - 1, 94, y + j, z, WOOD)
    # The paper. It has kept the shape of whoever went to sleep under it.
    u0, u1 = 33, 82

    def ridge(x):
        return 34.5 + 4 * np.exp(-((x - 45) / 8) ** 2) + 2.6 * np.exp(-((x - 69) / 7) ** 2)

    def seg(y, z, ya, za, yb, zb):
        dy, dz = yb - ya, zb - za
        t = np.clip(((y - ya) * dy + (z - za) * dz) / (dy * dy + dz * dz), 0, 1)
        return np.hypot(y - ya - dy * t, z - za - dz * t)

    def sheet(p):
        x, y, z = p
        h = ridge(x)
        wave = 1.2 * np.sin(x * 0.55)
        d = np.minimum(np.minimum(seg(y, z, 23.5 + 0 * x, 15.5, h, 24.5), seg(y, z, h, 24.5, h - 7, 37.0)), seg(y, z, h - 7, 37.0, 13 + wave, 45.5 + 0.4 * wave))
        return np.maximum(d - 1, np.abs(x - (u0 + u1) / 2) - (u1 - u0) / 2 - 0.8 * np.sin(y * 0.9))
    head, sub = pixels('LATE')[0], pixels('AGAIN')[0]

    def news(x, y, z):
        if z < 25:
            return _print(x - u0 + 3, 60 - y)
        u, v = x - u0 - 2, int(35 - y)
        if 0 <= u < 45 and 1 <= v <= 15 and (u // 3, (v - 1) // 3) in head:
            return 'black_concrete'
        if v in (-1, 17):
            return 'gray_concrete' if 0 <= u < 46 else WHITE
        if v > 17 and u < 22 and (u - 1, v - 18) in sub:
            return 'black_concrete'
        if v > 17 and u >= 24:
            return 'light_gray_concrete' if u in (24, 45) or v == 18 else 'gray_concrete' if 28 <= u <= 42 and 19 <= v <= 21 and (u % 4 or v != 20) else 'light_blue_terracotta' if v < 22 else 'gray_terracotta'
        return WHITE if v <= 16 or v < 23 else _print(u, v)
    k.lump((u0 - 2, 8, 13, u1 + 2, 46, 50), sheet, news)
    # A page of it has slid off and is the way up.
    k.trail([(49, 1, 51), (88, 22, 51), (91, 22, 51), (91, 22, 40)], 6, 'smooth_quartz_slab', 'smooth_quartz', under=(WHITE, 1))
    for x in range(46, 95):
        for z in range(47, 56):
            for y in range(0, 22):
                got = str(k.get(x, y, z))
                if x % 3 == 0 and 49 <= z <= 53 and (x + z * 5) % 7:
                    if got == 'smooth_quartz':
                        k.set(x, y, z, 'light_gray_concrete')
                    elif got.startswith('smooth_quartz_slab'):
                        k.set(x, y, z, 'andesite_slab[type=bottom]')
    k.fill(88, 21, 43, 94, 21, 53, WHITE)
    # A cup of tea. It was poured at ten past eight.
    tx, tz = 24, 29
    k.body((tx - 10, 22, tz - 10, tx + 10, 40, tz + 10), lambda p: np.maximum(lathe((p[0] - tx, p[1] - 22, p[2] - tz), [(0, 5.4), (17, 7.6), (17.6, 8.2), (18, 8.2)]), 0 * p[1]),
           lambda x, y, z: 'white_concrete' if y > 35 or y < 27 else 'brown_terracotta' if (y + int((math.atan2(z - tz, x - tx) / TAU + 1) * 24)) % 3 else 'orange_terracotta', fill='orange_terracotta')
    k.hole((tx - 9, 34, tz - 9, tx + 9, 41, tz + 9), lambda p: np.hypot(p[0] - tx, p[2] - tz) - np.where(p[1] < 36.5, 5.4, 6.2))
    k.disc(tx, 34, tz, 5.4, 'water').disc(tx, 35, tz, 5.4, 'water').disc(tx, 33, tz, 5.4, {'orange_terracotta': 5, 'brown_terracotta': 2})
    k.room((tx - 6, 23, tz - 6, tx + 6, 30, tz + 6), lambda p: np.hypot(p[0] - tx, p[2] - tz) - 4.2, floor='spruce_planks', wall='white_terracotta', roof='orange_terracotta')
    around(k, lambda y: (tx, tz), lambda y: 8.4 + (y - 22) * 0.12, 22, 40, 0.1, lambda y: 1 / 13, 2.4, 'smooth_quartz_slab')
    # The spoon is still in it, which is as well for whoever has fallen in.
    k.fill(tx, 34, tz - 6, tx, 47, tz - 6, 'light_gray_concrete').fill(tx - 1, 48, tz - 6, tx + 1, 49, tz - 6, 'light_gray_concrete').ladder(tx, tz - 5, 34, 40, 'south', 'light_gray_concrete').fill(tx + 1, 40, tz - 7, tx + 1, 40, tz - 5, WHITE)
    k.pierce(tx, 23, tz + 4, 'south', 2, 3, far=6).set(tx, 22, tz + 6, 'spruce_slab[type=bottom]').set(tx + 1, 22, tz + 6, 'spruce_slab[type=bottom]')
    k.air(tx, 23, tz + 5, tx + 1, 25, tz + 8)
    k.loot(tx - 3, 23, tz - 1, 'east', kind='barrel').bed(tx + 3, 23, tz - 1, 'north', 'orange').set(tx, 23, tz - 4, 'smoker[facing=south,lit=true]').set(tx - 1, 23, tz - 4, 'cauldron').set(tx, 30, tz, HANGING)
    k.line((tx + 5, 41, tz + 6), (tx + 8, 40, tz + 8), 'white_wool').line((tx + 8, 40, tz + 8), (tx + 8, 34, tz + 9), 'white_wool').fill(tx + 6, 29, tz + 9, tx + 10, 33, tz + 9, YELLOW).fill(tx + 7, 30, tz + 9, tx + 9, 32, tz + 9, 'red_concrete')
    # Under the paper it is warm, and people have moved in who say they are only waiting too.
    y = seat + 1
    for z in (18, 24, 30, 36):
        k.fill(u0, seat, z, u1, seat, z, 'dark_oak_planks')
    for x in (44, 58, 72):
        k.fill(x, y, 24, x, y + 9, 24, 'stripped_birch_wood[axis=y]')
        for z in range(18, 31):
            if k.empty(x, y + 8, z):
                k.set(x, y + 8, z, 'stripped_birch_wood[axis=z]')
        k.set(x, y + 7, 21, HANGING).set(x, y + 7, 27, HANGING)
    k.dice('sleepers')
    for n, (x, tone) in enumerate(((47, 'light_gray'), (50, 'white'), (53, 'yellow'), (62, 'white'), (65, 'light_gray'))):
        k.bed(x, y, 18, 'north', tone).set(x + 1, y, 17, 'birch_slab[type=top]')
        if n % 2 == 0:
            k.set(x + 1, y + 1, 17, 'candle[candles=2,lit=true]')
    k.rug(47, 25, 55, 31, y, 'light_gray', 'black').table(49, y, 27, 5, 2, 'birch', ('paper' if False else 'white_carpet', LANTERN, 'flower_pot'), chairs='birch_stairs')
    k.set(61, y, 32, 'bookshelf').set(62, y, 32, 'bookshelf').set(63, y, 32, 'bookshelf').set(62, y + 1, 32, 'decorated_pot[facing=north]').set(65, y, 32, 'barrel[facing=north]').set(66, y, 32, 'barrel[facing=up]').set(66, y + 1, 32, LANTERN)
    k.loot(68, y, 32, 'north').stove(76, y, 19, 'south').set(77, y, 19, 'barrel[facing=up]').set(75, y, 19, 'cauldron')
    k.note(64, y, 26, 'Late', 'It says LATE. That is the whole of the paper. We have read it several times and it does not say what is.',
           'Somebody lay here and was very quiet about it. The paper has kept the shape. We have all tried it and it fits.', facing='west')
    # The sign, and the case with the times in its post.
    px, pz = 97, 26

    def disc(x, y, z):
        d = math.hypot(x - px, y - 60)
        i, j = x - px + 5, 62 - y
        if z > pz + 1 and (i, j) in pixels('BUS')[0]:
            return 'black_concrete'
        return 'black_concrete' if d > 7.4 else YELLOW

    k.fill(px - 1, 1, pz - 1, px + 1, 66, pz + 1, 'light_gray_concrete')
    k.lump((px - 9, 50, pz, px + 9, 70, pz + 3), lambda p: np.maximum(np.hypot(p[0] - px, p[1] - 60) - 8.4, np.abs(p[2] - pz - 1) - 1.4), disc)
    k.fill(px - 9, 42, pz + 1, px + 9, 51, pz + 2, 'black_concrete').fill(px - 8, 43, pz + 2, px + 8, 50, pz + 2, WHITE)
    for i, j in pixels('8')[0]:
        k.set(px - 5 + i, 49 - j, pz + 2, 'black_concrete')
    for i, j in pixels('10')[0]:
        k.set(px + 1 + i, 49 - j, pz + 2, 'black_concrete')
    k.set(px - 1, 45, pz + 2, 'red_concrete')
    k.fill(px - 6, 0, pz - 4, px + 6, 1, pz + 5, 'gray_concrete').fill(px - 6, 2, pz - 4, px + 6, 11, pz + 5, 'gray_concrete').air(px - 5, 2, pz - 3, px + 5, 10, pz + 4)
    k.fill(px - 5, 3, pz + 5, px + 5, 10, pz + 5, 'glass').fill(px - 1, 2, pz - 1, px + 1, 11, pz + 1, 'light_gray_concrete')
    for n in range(4):
        k.fill(px - 5 + (n % 2) * 6, 9 - (n // 2) * 3, pz - 4, px - 1 + (n % 2) * 6, 9 - (n // 2) * 3 + 1, pz - 4, WHITE)
    k.air(px, 2, pz, px, 68, pz).air(px, 2, pz + 1, px, 4, pz + 1).ladder(px, pz, 2, 66, 'south', 'light_gray_concrete')
    k.pierce(px - 6, 2, pz + 3, 'west', 1, 3, far=3).set(px - 7, 1, pz + 3, 'smooth_quartz_slab[type=bottom]')
    k.disc(px, 68, pz + 1, 2.6, 'spruce_planks').air(px, 68, pz, px, 72, pz).air(px, 67, pz, px, 67, pz).ladder(px, pz, 66, 68, 'south', 'light_gray_concrete')
    k.loot(px - 2, 69, pz + 1, 'east').chair(px + 1, 69, pz + 2, 'south', 'spruce_stairs').set(px + 2, 69, pz + 1, 'barrel[facing=up]').set(px + 2, 70, pz + 1, LANTERN).note(px - 1, 69, pz + 3, 'Looking Out for It', 'One can see the whole of the line from up here. It is in very good order. Nothing has been on it.', facing='north')
    k.set(px - 4, 2, pz - 3, 'barrel[facing=up]').set(px + 4, 2, pz - 3, 'barrel[facing=south]').set(px + 4, 2, pz - 1, 'spruce_slab[type=top]').set(px + 4, 3, pz - 1, 'candle[candles=3,lit=true]').chair(px + 3, 2, pz - 1, 'east', 'spruce_stairs').set(px, 9, pz + 3, 'air')
    # The stop itself. It has three benches and they are all free.
    sx, sz = 20, 21
    k.fill(sx, 0, sz, sx + 26, 0, sz + 10, CREAM).fill(sx, 0, sz + 12, sx + 26, 0, sz + 12, LINE)
    for x in (sx, sx + 9, sx + 17, sx + 26):
        k.fill(x, 1, sz, x, 5, sz, 'light_gray_concrete')
        if x in (sx, sx + 26):
            k.fill(x, 1, sz + 7, x, 5, sz + 7, 'light_gray_concrete').fill(x, 2, sz + 1, x, 4, sz + 4, 'glass')
    for x in range(sx, sx + 27):
        for z in range(sz, sz + 9):
            k.set(x, 6, z, 'smooth_stone' if z in (sz, sz + 8) or x in (sx, sx + 26) else 'white_stained_glass')
        k.soft(x, 1, sz, CREAM).soft(x, 5, sz, CREAM)
        for y in (2, 3, 4):
            k.soft(x, y, sz, 'glass')
    for n in range(3):
        k.bench(sx + 7 + n * 8, 1, sz + 2, 'south', 5, 'spruce_stairs')
    for x in (sx + 5, sx + 13, sx + 21):
        k.set(x, 5, sz + 4, HANGING)
    k.fill(sx + 11, 2, sz, sx + 15, 4, sz, WHITE).loot(sx + 25, 1, sz + 2, 'west', kind='barrel').set(sx + 25, 1, sz + 3, 'cauldron').set(sx + 1, 1, sz + 2, 'dispenser[facing=south]').set(sx + 1, 2, sz + 2, 'redstone_lamp[lit=true]')
    k.note(sx + 13, 1, sz + 4, 'Timetable', 'Every row says 8:10. The 8:10 has not come. The sign says it is on its way and we have no reason to think the sign is lying.',
           'Somebody has scratched a tally under the board. It is not long. It stops at eight and starts again.', facing='south')
    k.fill(sx + 29, 1, sz + 10, sx + 29, 5, sz + 10, 'light_gray_concrete').fill(sx + 28, 6, sz + 10, sx + 30, 8, sz + 10, YELLOW).set(sx + 29, 7, sz + 10, 'black_concrete')
    for n in range(4):
        k.fill(sx + 2 + n * 7, 1, sz + 14, sx + 2 + n * 7, 2, sz + 14, 'iron_bars').set(sx + 2 + n * 7, 3, sz + 14, YELLOW)
    # And an umbrella, in case it is a long wait.
    a, b = (6, 0, 54), (4.5, 40, 42)
    k.lump((0, 0, 36, 14, 52, 59), lambda p: np.maximum(bar(p, a, b, 1.2, 3.2) + 0.5 * np.sin(np.arctan2(p[2] - 48, p[0] - 5) * 5), 1 - p[1]), lambda x, y, z: 'black_wool' if (x + z + y // 3) % 5 else 'gray_wool')
    k.lump((0, 38, 30, 14, 56, 50), lambda p: np.minimum(rod(p, b, (4, 47, 40), 1), np.maximum(np.hypot(np.hypot(p[1] - 47, p[2] - 37.2) - 2.8, p[0] - 4) - 1, 46.5 - p[1])), {'stripped_spruce_wood[axis=y]': 3, 'spruce_planks': 1})
    return k.finish(ground=PAVED)


def _round(d, w, half, r):
    """A flat outline (how far each place is outside of it) made half thick to both sides of w, with its edges rounded off by r."""
    a, b = d + r, np.abs(w) - half + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


def ticket_row(c):
    k = Titan(c.build('holdline_ticket_row', (109, 66, 68), 'the ticket row: the thing the numbers come out of, as high as it has to be to be seen from the back, and a rope on posts for a crowd that has been coming for some time. '
                      'The strip is the way in. It has said 8 since it was bolted down'))
    for x in range(2, 107):
        for z in range(4, 67):
            if min(x - 2, 106 - x) + min(z - 4, 66 - z) > 3:
                k.set(x, 0, z, LINE if z in (38, 56) and x % 6 < 4 else PAVED)
    cx, cy, cz, r = 33, 35, 20, 27
    red = 'red_concrete'

    def flat(p, grow=0.0):
        x, y = p[0], p[1]
        low = (y - (8 + (x - 33) * 5 / 36)) * -0.99
        high = (y - (27 + (69 - x) * 1.704)) * 0.506
        beak = np.maximum(np.maximum(low, high), np.maximum(x - 69, (33 - x) * 0.868 + (y - 8) * 0.497))
        return fuse(np.hypot(x - cx, y - cy) - r, beak, 3) + grow

    def paint(x, y, z):
        d = math.hypot(x - cx, y - cy)
        if (z < 10 or z > 30) and d < 19:
            if d > 17.4:
                return 'black_concrete'
            i, j = (x - cx + 7) // 5, (cy + 12 - y) // 5
            if z < 10:
                i = 2 - i
            return 'black_concrete' if (i, j) in pixels('8')[0] and 0 <= j < 5 else WHITE
        if (z < 10 or z > 30) and 44 < x < 67 and y < 40:
            i, j = (x - 50) if z > 30 else 64 - x, 25 - y
            if (i, j) in pixels('TAKE')[0] or (i - 2, j - 6) in pixels('ONE')[0]:
                return WHITE
        return red
    box = 3, 5, 6, 72, 64, 34
    k.body(box, lambda p: _round(flat(p), p[2] - cz, 11, 3), [paint, 'red_terracotta'], fill='red_terracotta')
    # Its foot, with the four bolts.
    k.fill(20, 1, 11, 46, 9, 29, {'gray_concrete': 6, 'light_gray_concrete': 0} if False else 'gray_concrete').fill(12, 0, 6, 54, 2, 34, 'gray_concrete').fill(13, 3, 7, 53, 3, 33, 'light_gray_concrete')
    for x in (15, 51):
        for z in (9, 31):
            k.disc(x, 4, z, 1.5, 'light_gray_concrete').disc(x, 5, z, 1.5, 'light_gray_concrete')
    # Hollow, with the roll in it.
    k.room(box, lambda p: _round(flat(p, 2.6), p[2] - cz, 8.4, 2), floor='red_terracotta', wall='red_terracotta', roof='red_terracotta')

    def rolled(x, y, z):
        d, a = math.hypot(x - cx, y - cy), math.atan2(y - cy, x - cx) / TAU
        return 'light_gray_concrete' if (d + a * 3) % 3 < 1 else WHITE
    k.lump((8, 10, 16, 58, 60, 29), lambda p: np.maximum(np.hypot(p[0] - cx, p[1] - cy) - 19.3, np.abs(p[2] - 22.5) - 5.6), rolled)
    # The strip. Each ticket is a landing long and has its number on it.
    k.air(64, 17, 14, 74, 23, 26)
    k.trail([(37, 17, 20), (70, 17, 20), (101, 1, 20)], 13, 'smooth_quartz_slab', 'smooth_quartz', under=(WHITE, 1), clear=6)
    for x in range(101, 107):
        k.fill(x, 0, 14, x, 0, 26, 'smooth_quartz')
    marks = {}
    for n, digit in enumerate('876'):
        for i, j in pixels(digit)[0]:
            for a in range(2):
                for b in range(2):
                    marks[75 + n * 12 + i * 2 + a, 15 + j * 2 + b] = 1
    for x in range(36, 107):
        for z in range(13, 28):
            for y in range(0, 18):
                what = str(k.get(x, y, z))
                if not what.startswith('smooth_quartz'):
                    continue
                tone = 'black' if (x, z) in marks else 'gray' if (x - 73) % 12 == 0 and z % 2 else None
                if tone == 'black':
                    k.set(x, y, z, 'polished_blackstone_slab[type=bottom]' if 'slab' in what else 'black_concrete')
                elif tone:
                    k.set(x, y, z, 'andesite_slab[type=bottom]' if 'slab' in what else 'light_gray_concrete')
    for z in range(14, 27):
        k.set(69, 23, z, 'light_gray_concrete').set(70, 23, z, 'light_gray_concrete')
        if z % 2:
            k.set(70, 22, z, 'light_gray_concrete')
    k.lump((52, 12, 10, 66, 28, 30), lambda p: np.maximum(np.hypot(p[0] - 60, p[1] - 24.5) - 2.4, np.abs(p[2] - 20) - 8), {'gray_wool': 3, 'black_wool': 2})
    # Under the strip is the store, and the stair to everything else is behind the roll.
    k.fill(18, 10, 12, 46, 10, 28, 'spruce_planks')
    winding(k, 33, 14, 11, 54, 'spruce', 'stripped_spruce_wood[axis=y]', turn=3)
    k.fill(28, 54, 12, 31, 54, 16, 'spruce_planks').fill(31, 54, 16, 36, 54, 16, 'spruce_planks').set(28, 53, 12, 'spruce_planks')
    for y in (26, 42):
        k.pierce(33, y, 12, 'north', 3, 3, glass='white_stained_glass', far=6)
    k.dice('store')
    for z in range(17, 27):
        for y in (11, 12, 13):
            k.set(21, y, z, 'white_wool' if (z + y) % 4 else 'light_gray_wool')
    for x, z in ((24, 28), (25, 28), (26, 28), (29, 28), (30, 28)):
        k.set(x, 11, z, 'barrel[facing=north]')
    k.set(25, 12, 28, 'barrel[facing=up]').set(29, 12, 28, LANTERN).loot(24, 12, 28, 'north', kind='barrel').set(27, 11, 28, 'white_wool').set(28, 11, 28, 'white_wool').set(28, 12, 28, 'white_wool')
    k.bed(25, 11, 18, 'west', 'red').bed(25, 11, 21, 'west', 'white').set(24, 11, 19, 'spruce_slab[type=top]').set(24, 12, 19, 'candle[candles=3,lit=true]')
    k.table(38, 11, 21, 4, 2, 'spruce', ('white_carpet', 'flower_pot', LANTERN), chairs='spruce_stairs').stove(37, 11, 27, 'north').set(38, 11, 27, 'cauldron').set(39, 11, 27, 'crafting_table')
    k.note(31, 11, 24, 'Stock', 'The roll holds nine thousand. Two have been taken.\n\nThey were both 8.', 'We have sent for a new roll. They said to take a number.', facing='west')
    # Up over the roll and down through the paper to the middle of it.
    k.room((28, 32, 18, 36, 38, 27), floor='birch_planks', wall='white_wool', roof='white_wool')
    k.set(37, 54, 24, WHITE).ladder(36, 24, 32, 54, 'west').air(36, 55, 24, 36, 57, 24).set(35, 55, 26, LANTERN)
    k.loot(32, 32, 27, 'north').stand(29, 32, 26, 135, 'holdline').bed(30, 32, 18, 'west', 'light_gray').set(32, 32, 18, 'birch_slab[type=top]').set(32, 33, 18, 'candle[candles=4,lit=true]').set(33, 32, 18, 'barrel[facing=south]').set(34, 32, 18, 'bookshelf').set(34, 33, 18, 'flower_pot').set(32, 38, 22, HANGING)
    k.note(33, 32, 25, 'Number One', 'The numbers start in here. The first one is gone. It was torn off very neatly.', 'Somebody has it. We hope they were seen.', facing='north')
    k.fill(29, 60, 11, 31, 62, 11, red).ladder(30, 12, 55, 62, 'south').air(30, 63, 12, 30, 65, 12)
    k.loot(36, 62, 18, 'north', kind='barrel').set(36, 62, 20, 'spruce_fence').set(36, 63, 20, 'spruce_fence').set(36, 64, 20, YELLOW).chair(34, 62, 20, 'south', 'spruce_stairs')
    # The row in the size it was. Five of them, and ropes for a crowd.
    for n in range(5):
        x = 20 + n * 11
        k.set(x, 1, 42, CREAM).set(x, 2, 42, 'dispenser[facing=south]').set(x, 3, 42, 'redstone_lamp[lit=true]').set(x - 1, 1, 42, red).set(x + 1, 1, 42, red).set(x, 1, 41, 'gray_concrete').set(x, 2, 41, 'gray_concrete')
    for n, z in enumerate((46, 49, 52)):
        a, b = (14, 62) if n % 2 else (18, 66)
        for x in range(a, b + 1):
            if (x - a) % 6 == 0:
                k.set(x, 1, z, 'iron_bars').set(x, 2, z, YELLOW)
            else:
                k.set(x, 2, z, 'iron_chain[axis=x]')
    k.note(42, 1, 44, 'Take a Number', 'Take a number and wait to be called. The display says 8. It has said 8 since the machines were bolted down.',
           'Under it somebody has written a different number in pen and then crossed it out. Then written it again.', facing='south')
    # And one rope in the size of the wait. It bears people, as long as they do not hurry.
    posts = (12, 60), (52, 61), (92, 60)
    brass = {'yellow_concrete': 4, 'yellow_terracotta': 1}
    for n, (x, z) in enumerate(posts):
        k.lump((x - 8, 0, z - 6, x + 8, 34, z + 6), lambda p, x=x, z=z: lathe((p[0] - x, p[1], p[2] - z), [(0, 6), (1, 6), (2, 4), (3, 1.9), (21, 1.9), (21.5, 3.8), (23, 3.8), (23.5, 1.9), (25, 1.9), (26, 3), (28, 4), (30, 3), (31, 1)]), brass)
    for (x0, z0), (x1, z1) in zip(posts, posts[1:]):
        marks = [(x0 + 3 + (x1 - x0 - 6) * t, 21.4 - 7 * (1 - (2 * t - 1) ** 2), z0 + (z1 - z0) * t) for t in (q / 12 for q in range(13))]
        k.lump((x0, 8, 54, x1, 26, 66), lambda p, m=marks: chain_of(p, m, 1.7), {'red_wool': 5, 'red_concrete': 1}, soft=True)
    k.ladder(12, 62, 3, 23, 'south').air(12, 24, 62, 12, 26, 62).loot(94, 24, 62, 'west', kind='barrel').set(94, 24, 58, 'barrel[facing=up]').set(94, 25, 58, LANTERN)
    k.fill(30, 1, 35, 33, 1, 35, 'gray_concrete')
    return k.finish(ground=PAVED)


def dial(c):
    k = Titan(c.build('holdline_dial', (108, 44, 109), 'the dial: a desk telephone as large as a square in a town, ten finger holes to stand in, and the cradle at the back where nothing hangs. The handset lies beside it with its cord. '
                      'It has been off the hook since before anybody came'))
    cx, cz, dz = 62, 48, 56
    for x in range(2, 106):
        for z in range(2, 108):
            if min(x - 2, 105 - x) + min(z - 2, 107 - z) > 6:
                k.set(x, 0, z, 'spruce_planks' if min(x - 2, 105 - x, z - 2, 107 - z) in (2, 3) else {'dark_oak_planks': 5, 'stripped_dark_oak_wood[axis=x]': 1})
    silver = 'light_gray_concrete'

    def plan(x, z, grow):
        wide = (33 + 5 * np.clip((z - 6) / 84, 0, 1)) / 38
        a, b = np.abs(x - cx) / wide - 38 + 12, np.abs(z - cz) - 42 + 12
        return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - 12 - grow

    def body(p):
        x, y, z = p
        low = plan(x, z, 3.2 * np.clip((11 - y) / 11, 0, 1) ** 2)
        a, b = low + 2.5, y - 12.4 + 2.5
        base = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - 2.5
        hump = cube((x - cx, y - 14, z - 14 - np.clip(y - 13, 0, 20) * 0.12), 27 - np.clip(y - 13, 0, 20) * 0.35, 14, 9, 4)
        return fuse(base, hump, 5)

    def face(x, y, z):
        if y < 11 or z < 24:
            return CREAM if y != 1 else 'gray_concrete'
        u, v = x - cx, z - dz
        d = math.hypot(u, v)
        if d > 29.6:
            return CREAM
        if d > 28:
            return silver
        if d < 9.6:
            if d > 8.4:
                return silver
            i, j = u + 7, v + 2
            return 'black_concrete' if (i, j) in pixels('HOLD')[0] else WHITE
        for n in range(10):
            a = math.radians(60 + n * 30)
            i, j = u - round(20 * math.cos(a)), v + round(20 * math.sin(a))
            if math.hypot(i, j) < 4.4:
                return 'black_concrete' if (i + 1, j + 2) in pixels(str((n + 1) % 10))[0] else CREAM
            if math.hypot(i, j) < 5.3:
                return 'gray_concrete'
        return BLACK
    k.body((14, 0, 2, 107, 32, 96), body, [face, CREAM], fill='smooth_sandstone')
    # What the handset hung on.
    for x in (cx - 19, cx + 19):
        for z, s in ((8, -1), (20, 1)):
            k.lump((x - 6, 24, z - 9, x + 6, 43, z + 9), lambda p, x=x, z=z, s=s: np.maximum(cube((p[0] - x, p[1] - 31, p[2] - z - s * np.clip(p[1] - 30, 0, 12) * 0.25), 3.4, 9, 2.6, 1.6), 24 - p[1]), CREAM)
        k.fill(x - 1, 26, 13, x + 1, 31, 15, silver)
    # The finger stop.
    a = math.radians(14)
    k.lump((70, 10, 30, 107, 24, 62), lambda p: chain_of(p, [(cx + r * math.cos(a), y, dz - r * math.sin(a)) for r, y in ((31.5, 11), (31, 15), (28.5, 17.5), (24, 17.5), (18, 14.6))], 1.5), silver)
    # The handset. It is warm at one end.
    A, B = (13, 5.5, 86), (25, 17.5, 34)
    d = [B[i] - A[i] for i in range(3)]
    n = math.hypot(d[0], d[2])
    ux, uz = d[0] / n, d[2] / n
    marks = [(A[0] + d[0] * t, A[1] + d[1] * t + 7.5 * math.sin(math.pi * t) + 1.5, A[2] + d[2] * t) for t in (q / 14 for q in range(15))]
    k.body((0, 0, 18, 40, 40, 100), lambda p: fuse(fuse(chain_of(p, marks, 3.6), bar(p, (A[0], 0, A[2]), (A[0] - ux * 0.5, 8.6, A[2]), 8, 6), 4), np.maximum(bar(p, (B[0], 0, B[2]), (B[0], 20.5, B[2]), 8, 6), 12.6 - p[1]), 4), CREAM, fill=CREAM, slab='smooth_sandstone_slab')
    around(k, lambda y: (B[0], B[2]), lambda y: 10.2, 13, 21, 0.16, lambda y: -1 / 24, 2.4, 'smooth_sandstone_slab', under='smooth_sandstone')
    # Its cord: a coil that stands and is a stair, and a coil that lies.
    black = 'black_concrete'
    k.lump((6, 0, 90, 24, 9, 108), lambda p: np.maximum(np.hypot(p[0] - 13, p[2] - 99.5) - 2.2, p[1] - 9), 'gray_concrete')
    helix(k, 13, 99.5, 2.6, 5.4, 1, 10, 'polished_blackstone_slab', turn=0.4, per=6)
    k.fill(12, 9, 92, 14, 9, 96, black)
    loop = [(19 + t * 13, 3.8 + 2.9 * math.sin(t * 5 * TAU - 1.4), 99.5 - t * 12 + 2.9 * math.cos(t * 5 * TAU - 1.4)) for t in (q / 70 for q in range(71))]
    k.lump((10, 0, 80, 40, 9, 108), lambda p: chain_of(p, loop, 0.95), black, soft=True)
    k.line(loop[-1], (36, 3, 84), black, thick=1)
    # Up to it from the front on the rubber mat.
    k.trail([(cx, 1, 107), (cx, 13, 87), (cx, 13, 85)], 13, 'polished_blackstone_slab', 'polished_blackstone', under=('gray_concrete', 12))
    # What rings. It is all still there, and so is the hole the cord goes in by.
    hall = k.room((26, 2, 28, 98, 9, 86), lambda p: np.maximum(plan(p[0], p[2], -5), 30 - p[2]) + 0 * p[1], floor={'polished_andesite': 5, 'andesite': 1}, wall='stripped_oak_wood[axis=y]', roof='smooth_stone')
    for x in (42, 62, 82):
        for z in (40, 74):
            k.fill(x - 1, 2, z - 1, x + 1, 9, z + 1, 'light_gray_concrete')
    for s in (-1, 1):
        x = cx + s * 15
        k.lump((x - 11, 2, 46, x + 11, 9, 68), lambda p, x=x: np.maximum(np.abs(egg((p[0] - x, p[1] - 1.5, p[2] - 57), 9, 7, 9)) - 0.9, 2 - p[1]), {'yellow_concrete': 5, 'yellow_terracotta': 1})
        k.fill(x, 2, 57, x, 9, 57, silver)
        k.air(x - 1, 2, 57 + 7, x + 1, 4, 57 + 10)
    k.lump((52, 2, 38, 72, 9, 68), lambda p: np.minimum(np.sqrt((p[0] - 59) ** 2 + (p[1] - 6) ** 2 + (p[2] - 50) ** 2) - 2, bar(p, (59, 6, 50), (62, 6, 38), 0.8)), silver)
    for x, z in ((36, 38), (50, 34), (74, 34), (88, 38), (38, 78), (86, 78)):
        k.lump((x - 4, 2, z - 4, x + 4, 9, z + 4), lambda p, x=x, z=z: np.hypot(p[0] - x, p[2] - z) - np.where(np.abs(p[1] - 5) < 2.6, 2.4, 3.2), lambda x, y, z: 'waxed_cut_copper' if 3 <= y <= 7 else black)
    k.lump((14, 1, 66, 34, 7, 76), lambda p: np.hypot(p[1] - 3.8, p[2] - 71) - 2.6, 'air')
    k.fill(24, 1, 69, 33, 1, 73, 'gray_concrete').loot(cx + 19, 2, 54, 'south', kind='barrel').bed(cx - 18, 2, 55, 'west', 'light_blue').set(cx - 16, 2, 53, 'barrel[facing=up]').set(cx - 16, 3, 53, LANTERN)
    k.loot(cx, 2, 82, 'north', kind='barrel').set(cx + 1, 2, 82, 'barrel[facing=up]').set(cx + 1, 3, 82, LANTERN).table(66, 2, 79, 5, 2, 'spruce', ('flower_pot', 'candle[candles=2,lit=true]', LANTERN), chairs='spruce_stairs')
    k.bed(52, 2, 82, 'south', 'light_gray').bed(54, 2, 82, 'south', 'yellow').set(53, 2, 83, 'spruce_slab[type=top]').set(53, 3, 83, LANTERN).stove(58, 2, 83, 'north').set(57, 2, 83, 'cauldron')
    k.note(cx, 2, 66, 'Inside', 'It rings in here when it rings. It has rung twice.', 'The second time was to say that the first had been a mistake.', facing='south')
    # The cradle: a niche for what comes up, the exchange on one side of it and a bed on the other.
    k.room((42, 13, 8, 82, 24, 19), floor='birch_planks', wall='stripped_birch_wood[axis=y]', roof='birch_planks')
    k.fill(57, 13, 8, 57, 24, 19, 'stripped_birch_wood[axis=y]').fill(67, 13, 8, 67, 24, 19, 'stripped_birch_wood[axis=y]').fill(58, 20, 8, 66, 24, 19, 'smooth_sandstone').fill(58, 19, 8, 66, 19, 19, 'gray_concrete')
    k.air(58, 13, 11, 66, 18, 30).fill(58, 12, 11, 66, 12, 24, 'gray_concrete').fill(58, 13, 8, 66, 18, 10, 'gray_concrete')
    k.air(57, 13, 16, 57, 15, 17).air(67, 13, 16, 67, 15, 17)
    winding(k, 46, 12, 2, 12, 'birch', 'stripped_birch_wood[axis=y]', turn=1)
    k.air(45, 2, 11, 47, 9, 13).fill(43, 1, 9, 50, 1, 32, 'polished_andesite').air(44, 2, 10, 48, 8, 14).air(47, 2, 14, 49, 5, 31)
    winding(k, 46, 12, 2, 12, 'birch', 'stripped_birch_wood[axis=y]', turn=1)
    k.dice('exchange')
    for x in range(43, 56):
        for y in (14, 15, 16, 17):
            k.set(x, y, 8, k.rng.choice(('black_concrete', 'black_concrete', 'redstone_lamp[lit=true]', 'note_block', 'observer[facing=south]')))
        k.set(x, 13, 8, 'spruce_planks').set(x, 18, 8, 'spruce_planks')
    for x in (50, 52, 54):
        k.set(x, 13, 9, 'spruce_slab[type=top]').chair(x, 13, 10, 'north', 'spruce_stairs')
    k.loot(43, 13, 17, 'east').note(51, 13, 14, 'Exchange', 'Eight lines come in. None go out.', 'We asked about that. They told us that was the idea.', facing='north').set(50, 24, 14, HANGING).set(43, 13, 19, 'barrel[facing=up]').set(43, 14, 19, LANTERN)
    k.bed(72, 13, 9, 'north', 'white').bed(75, 13, 9, 'north', 'light_gray').bed(78, 13, 9, 'north', 'yellow').set(73, 13, 8, 'birch_slab[type=top]').set(73, 14, 8, 'candle[candles=3,lit=true]').set(76, 13, 8, 'birch_slab[type=top]').set(76, 14, 8, 'flower_pot').set(74, 24, 14, HANGING)
    k.rug(71, 13, 78, 16, 13, 'gray', 'yellow').set(82, 13, 8, 'barrel[facing=south]').set(70, 13, 19, 'cauldron').set(71, 13, 19, 'smoker[facing=north,lit=true]')
    # Out on the cradle and up one of its horns.
    k.fill(81, 13, 14, 81, 28, 14, 'stripped_birch_wood[axis=y]').ladder(80, 14, 13, 28, 'west').air(80, 29, 14, 80, 32, 14)
    k.air(81, 29, 15, 81, 30, 20).air(81, 29, 21, 81, 40, 21).ladder(81, 21, 29, 40, 'north', CREAM)
    k.stand(48, 13, 15, 200, 'holdline').loot(80, 41, 23, 'north').set(82, 41, 23, LANTERN)
    k.note(54, 13, 82, 'Last Call', 'Your call is important to us. We never said to whom.',
           'The agent is the one thing here that kept the shift. It will tell you the next number if you ask. It is always the same one.', facing='south')
    k.lair((cx, 13, dz), (cx, 13, 16))
    return k.finish(ground=PAVED)


# the queue

LAST = (0, .26), (.05, .34), (.2, .37), (.42, .31), (.66, .43), (.8, .43), (.92, .33), (1, .1)


def _shoe(k, x, z, side, yaw, long, wide, top, paint, leg=None, sole=2, wall=1.6, heel=None, fill='brown_terracotta', full=False, open_=0.0):
    """One shoe with its heel at x, z and its toe to the west. top gives (share of its length from the heel, height), leg is (middle, half length, half width, height) of what stands up on it, heel lifts
    the back of the sole. Returns its pose and its rule; in the frame of the pose a runs from the heel to the toe, v up and w across."""
    at = Pose((x, 0, z), yaw=yaw)
    ts, hs = [q[0] for q in LAST], [q[1] for q in LAST]
    tt, th = [q[0] for q in top], [q[1] for q in top]

    def rule(p, g=0.0, low=0.0):
        u, v, w = at.into(p)
        a = -u
        t = a / long
        w = w - side * 0.05 * wide * np.sin(np.clip(t, 0, 1) * math.pi)
        lift = 0 * t if heel is None else heel * np.clip(1 - t / 0.62, 0, 1) ** 1.15
        h = np.interp(t, tt, th)
        v_ = v - lift
        half = np.interp(t, ts, hs) * wide * np.sqrt(np.clip(1 - 0.55 * np.clip(v_ / np.maximum(h, 1), 0, 1) ** 2, 0.05, 1))
        if g and open_:
            h = np.where(t < open_, 99, h)
        d = np.maximum(np.maximum(np.abs(w) - half + g, v_ - h + g), np.maximum(low - v_, np.maximum(g - a, a - long + g)))
        if leg:
            m, ra, rb, high = leg
            shaft = (np.hypot((a - m) / (ra - g), w / (rb - g)) - 1) * min(ra, rb)
            shaft = np.maximum(np.maximum(shaft, v_ - high - (6 if g else 0)), low - v_)
            d = shaft if full and g else np.minimum(d, shaft)
        return d
    reach = long + 6
    box = x - reach, 0, z - reach, x + 6, max(max(th), leg[3] if leg else 0) + (heel or 0) + 3, z + reach

    def skin(i, j, m):
        u, v, w = at.into((i, j, m))
        return paint(-u, v, w)
    k.body(box, rule, skin, fill=fill)
    k.hole(box, lambda p: rule(p, wall, sole))
    return at


def subject(c):
    k = Titan(c.build('holdline_subject', (109, 58, 56), 'the head of the queue: one telephone on one table, off the hook. Behind it stands everybody who ever waited for it, as far as their shoes. '
                      'Nobody is in them and none of them has moved up'))
    mid = 25
    for x in range(1, 108):
        for z in range(3, 54):
            if min(x - 1, 107 - x) + min(z - 3, 53 - z) > 6:
                k.set(x, 0, z, LINE if z in (5, 51) and x % 6 < 4 else PAVED)
    # The cord runs back through all of them.
    for q in range(9 * 40, 107 * 40):
        t = q / 40
        k.set(round(t + 1.4 * math.cos(t * 1.25)), 0, round(mid + 3.2 * math.sin(t * 0.11) + 1.9 * math.sin(t * 1.25)), 'black_concrete')
    # The table and what is on it, in the size it always was.
    k.disc(7, 0, mid, 5, CREAM).fill(6, 1, mid - 1, 8, 1, mid + 1, 'dark_oak_slab[type=top]').set(7, 1, mid, 'dark_oak_planks')
    k.set(6, 2, mid, 'black_concrete').set(6, 3, mid, 'polished_blackstone_slab[type=bottom]').set(7, 2, mid, 'polished_blackstone_button[face=wall,facing=east]').set(8, 2, mid + 1, 'end_rod[facing=south]').set(8, 2, mid - 1, 'paper' if False else 'white_carpet')
    k.fill(3, 1, mid - 4, 3, 13, mid - 4, 'iron_bars').fill(3, 14, mid - 4, 3, 14, mid - 1, 'light_gray_concrete').set(4, 14, mid - 1, 'light_gray_concrete').fill(5, 14, mid - 1, 6, 14, mid, 'gray_concrete').set(5, 13, mid, 'shroomlight').set(6, 13, mid, 'shroomlight')
    for x, z in ((11, mid - 4), (11, mid + 4), (14, mid - 4), (14, mid + 4)):
        k.set(x, 1, z, 'iron_bars').set(x, 2, z, YELLOW)
    k.note(10, 1, mid + 2, 'Subject', 'Copy A10. Subject: one telephone, left on hold. Caller not named.',
           'We lifted the handset to check. The line was live and it was playing something. We are told that is what the copy is. We had hoped it was just the phone.',
           'Everyone in the queue came from the music. There was nobody in it when we got here and we think that is correct.', facing='east')
    k.zone('subject', 9, 1, mid, 9, 1, mid)
    # A red pair with heels. Whoever it was has been first for longer than anybody.
    red = 'red_concrete'
    for s, z, yaw in ((-1, mid - 8, 2), (1, mid + 7, -4)):
        at = Pose((43, 0, z), yaw=yaw)
        a, b = at.out(-1.6, 0, 0), at.out(-2.6, 13.4, 0)
        k.lump((34, 0, z - 7, 48, 14, z + 7), lambda p, a=a, b=b: bar(p, a, b, 1.5, 3.4), red)
        _shoe(k, 43, z, s, yaw, 24, 12.5, ((0, 7.5), (.1, 7.5), (.3, 3.6), (.6, 3.4), (.74, 6), (.9, 4.6), (1, 2)), lambda a, v, w: red if v > 1.2 or a < 15 else 'black_concrete', heel=12.4, sole=1.2, wall=1.2, open_=0.68, fill='red_terracotta')
    # A small pair beside them, turned round.
    for s, z, yaw in ((1, 41, 170), (-1, 48, 206)):
        _shoe(k, 27 + (z == 48) * 2, z, s, yaw, 13, 8.4, ((0, 6.4), (.3, 6), (.5, 5.6), (.8, 5.2), (1, 2)), lambda a, v, w: ('shroomlight' if a < 1 and abs(w) < 1 else WHITE) if v < 1.5 else YELLOW if 5.6 < a < 8 else 'light_blue_concrete',
              leg=(3.6, 3.5, 3, 7.4), sole=1, wall=1.1, fill='light_blue_terracotta', full=True)
    # Work boots.

    def leather(a, v, w):
        if v < 2.8:
            return 'black_concrete' if v < 1.8 or a < 10 else 'brown_concrete'
        if a > 24.5:
            return 'brown_concrete'
        if abs(w) < 2.6 and a > 11 and round(v) % 3 != 1:
            return YELLOW if round(v) % 3 == 0 else 'brown_wool'
        return {'brown_terracotta': 5, 'brown_wool': 1}
    boots = [_shoe(k, 77, z, s, yaw, 30, 14.5, ((0, 16), (.3, 16), (.45, 14), (.6, 11), (.75, 9.6), (.9, 8), (1, 3.6)), leather, leg=(7.6, 7.3, 6.2, 27)) for s, z, yaw in ((-1, mid - 10, -2), (1, mid + 9, 4))]
    # Wellingtons, at the very end.

    def rubber(a, v, w):
        if v < 2:
            return 'black_concrete'
        if v > 47 or 10 < v < 11.5 and a < 14:
            return 'lime_terracotta'
        return {'green_concrete': 6, 'green_terracotta': 1}
    wells = [_shoe(k, 107, z, s, yaw, 27, 13.5, ((0, 12), (.45, 12), (.62, 10), (.8, 8), (.92, 6), (1, 3.4)), rubber, leg=(6.8, 6.6, 6.3, 50), fill='green_terracotta') for s, z, yaw in ((-1, mid - 8, 3), (1, mid + 8, -2))]
    # The heels: a ladder up the back, then down the slope of it to the toe.
    for n, z in enumerate((mid - 8, mid + 7)):
        k.fill(43, 1, z, 43, 12, z, red).ladder(44, z, 1, 12, 'east', red).air(41, 13, z, 44, 15, z).set(42, 12, z, red)
    k.loot(23, 2, mid - 8, 'east', kind='barrel').set(23, 2, mid - 9, 'barrel[facing=up]').set(23, 3, mid - 9, LANTERN)
    k.bed(24, 2, mid + 7, 'west', 'red').set(24, 2, mid + 8, 'barrel[facing=up]').set(24, 3, mid + 8, LANTERN)
    # The boots. The first has a family in it, the second has worn through at the toe.
    bx, bz = 69, mid - 10
    for z_ in (bz, mid + 9):
        for x in range(62, 77):
            for z in range(z_ - 6, z_ + 7):
                if k.empty(x, 10, z) and math.hypot((x - 69.4) / 6, (z - z_ - .4) / 5) < 1:
                    k.set(x, 10, z, 'spruce_planks')
    k.pierce(66, 2, bz + 4, 'south', 2, 3, far=6).set(66, 1, bz + 7, 'spruce_slab[type=bottom]').set(67, 1, bz + 7, 'spruce_slab[type=bottom]')
    k.ladder(75, bz, 2, 26, 'west').air(75, 27, bz, 75, 30, bz)
    k.pierce(64, 11, bz, 'west', 2, 3, far=5)
    k.bed(52, 2, bz + 1, 'west', 'brown').bed(52, 2, bz - 2, 'west', 'yellow').set(52, 2, bz - 1, 'spruce_slab[type=top]').set(52, 3, bz - 1, 'candle[candles=3,lit=true]').rug(56, bz - 2, 62, bz + 1, 2, 'brown', 'orange')
    k.table(58, 2, bz - 1, 3, 2, 'spruce', ('flower_pot', LANTERN), chairs='spruce_stairs').stove(70, 2, bz - 4, 'south').set(69, 2, bz - 4, 'cauldron').set(71, 2, bz - 4, 'barrel[facing=up]').loot(68, 11, bz + 4, 'north', kind='barrel').bed(71, 11, bz - 3, 'east', 'orange').set(69, 11, bz + 4, 'barrel[facing=up]').set(69, 12, bz + 4, LANTERN)
    k.note(64, 11, bz + 3, 'Instep', 'We rent the left foot and we are happy with it. The right one lets in water and it has been spoken for.', facing='east')
    # The other boot has a mouth.
    at = boots[1]

    def gap(p):
        u, v, w = at.into(p)
        return np.maximum(np.maximum(np.maximum(19 + u, -31 - u), 1.9 - v), np.maximum(v - 5.6 - (-u - 19) * 0.12, np.abs(w) - 6.4))
    k.hole((40, 0, mid - 2, 66, 12, mid + 20), gap)
    for w in (-4, -2, 0, 2, 4):
        q = at.out(-27.4, 5, w * 0.8)
        k.soft(round(q[0]), 6, round(q[2]), 'light_gray_concrete')
        k.soft(round(q[0]) + 1, 6, round(q[2]), 'brown_terracotta')
    k.ladder(75, mid + 9, 2, 26, 'west').air(75, 27, mid + 9, 75, 30, mid + 9)
    k.loot(72, 2, mid + 12, 'north', kind='barrel').set(71, 2, mid + 12, 'cauldron').set(64, 2, mid + 5, 'barrel[facing=up]').set(64, 3, mid + 5, LANTERN).bed(70, 11, mid + 6, 'east', 'light_gray')
    # The wellingtons: up the one, over the plank and down in the other. The last in the line had the number all the time.
    wx, wz, vz = 100, 17, 33
    k.fill(wx, 2, wz, wx, 49, wz, 'stripped_dark_oak_wood[axis=y]')
    helix(k, wx, wz, 1, 4.1, 2, 49, 'dark_oak_slab', turn=0.8, per=8)
    k.pierce(wx - 1, 2, wz + 4, 'south', 2, 3, far=6)
    for x in range(wx - 4, wx + 5):
        for y in range(1, 8):
            z = max((z for z in range(wz + 3, wz + 9) if not k.empty(x, y, z)), default=None)
            if z and (x < wx - 1 or x > wx or y > 4) and abs(x - wx + .5) < 4 and y < 7:
                k.set(x, y, z, 'orange_terracotta' if abs(x - wx + .5) > 3 or y == 6 else 'red_terracotta')
    for y, what in ((49, 'spruce_planks'), (37, 'spruce_planks'), (25, 'spruce_planks'), (13, 'spruce_planks')):
        for x in range(wx - 6, wx + 7):
            for z in range(vz - 6, vz + 7):
                if math.hypot((x - 100.2) / 5.6, (z - 33.2) / 5.2) < 1:
                    k.set(x, y, z, what)
    k.ladder(104, vz, 2, 49, 'west', 'green_concrete').air(104, 50, vz, 104, 53, vz)
    k.fill(wx, 50, wz + 3, wx, 50, vz - 4, 'spruce_planks').air(wx, 51, wz - 2, wx, 54, vz + 2)
    for x in range(wx - 4, wx + 5):
        for z in range(wz + 1, wz + 6):
            if all(k.empty(x, y, z) for y in (47, 48, 49)) and math.hypot((x - 100.2) / 5.6, (z - 16.6) / 5.2) < 1:
                k.set(x, 49, z, 'spruce_planks')
    k.bed(98, 38, vz + 2, 'west', 'green').set(99, 38, vz - 3, 'barrel[facing=south]').set(100, 38, vz - 3, 'spruce_slab[type=top]').set(100, 39, vz - 3, LANTERN).set(98, 26, vz - 3, 'crafting_table').set(99, 26, vz - 3, 'smoker[facing=south,lit=true]').set(100, 26, vz - 3, 'cauldron').loot(98, 26, vz + 3, 'north', kind='barrel').set(99, 26, vz + 4, 'barrel[facing=up]').set(99, 27, vz + 4, LANTERN)
    k.set(98, 14, vz - 3, 'bookshelf').set(99, 14, vz - 3, 'bookshelf').set(100, 14, vz - 3, 'bookshelf').chair(98, 14, vz + 1, 'east', 'spruce_stairs').set(98, 14, vz + 2, 'spruce_slab[type=top]').set(98, 15, vz + 2, 'candle[candles=4,lit=true]')
    k.loot(84, 2, vz, 'east', 'holdline_subject', 'chest').set(84, 2, vz + 1, 'barrel[facing=up]').set(84, 3, vz + 1, LANTERN)
    k.note(98, 50, vz - 2, 'Last in Line', 'One can see the telephone from up here. It is very small.', 'We have been told that we are next.', facing='east')
    return k.finish(ground=PAVED)


# the can on a string

def thin_point(c):
    k = Titan(c.build('holdline_thin_point', (96, 92, 96), 'where the listening post was: a bowl of clean black with four bolts in it and the stump of a mast. The dish was taken, so somebody has put up what there was, '
                      'a tin can on a string. The string goes up and it is tight'))
    cx, cz = 50, 48
    # The bowl the dish lay in. It is the exact size.
    for x in range(96):
        for z in range(96):
            d = math.hypot(x - cx, z - cz)
            if d > 45.5:
                continue
            h = 0.5 + 9 * (d / 36) ** 2 if d < 36 else 9.5 - (d - 36) * 1.02
            h = max(0, h)
            y = int(h)
            for j in range(0, y + 1):
                k.set(x, j, z, FELT if j < y else 'black_concrete' if d < 34.5 else 'gray_concrete' if d < 36 else PAVED)
            if h - y > 0.5 and d < 45:
                k.set(x, y + 1, z, 'polished_blackstone_slab[type=bottom]' if d < 34.5 else 'andesite_slab[type=bottom]' if d < 36 else 'smooth_sandstone_slab[type=bottom]')
    for x, z in ((cx - 11, cz - 11), (cx + 11, cz - 11), (cx - 11, cz + 11), (cx + 11, cz + 11)):
        k.lump((x - 6, 0, z - 6, x + 6, 11, z + 6), lambda p, x=x, z=z: np.minimum(np.maximum(np.maximum(np.maximum(np.abs(p[0] - x) * 0.866 + np.abs(p[2] - z) * 0.5, np.abs(p[2] - z)) - 3.4, p[1] - 5), -p[1]), np.maximum(np.hypot(p[0] - x, p[2] - z) - 1.7, p[1] - 8)), 'light_gray_concrete')
    # The can: its mouth to the ground and its back to the sky.
    d = np.array((-0.54, 0.645, -0.54))
    d /= np.linalg.norm(d)
    M = np.array((69.0, 13.5, 67.0))
    long, r = 34, 13
    side = np.cross(d, (0, 1, 0))
    side /= np.linalg.norm(side)
    up = np.cross(side, d)

    def frame(p):
        q = [p[i] - M[i] for i in range(3)]
        s = q[0] * d[0] + q[1] * d[1] + q[2] * d[2]
        a = q[0] * side[0] + q[1] * side[1] + q[2] * side[2]
        b = q[0] * up[0] + q[1] * up[1] + q[2] * up[2]
        return s, a, b

    def can(p):
        s, a, b = frame(p)
        rib = np.where((np.abs(s - 6) < 3.5) | (np.abs(s - long + 5) < 3.5), 0.35 * np.cos(s * 2.1), 0)
        return np.maximum(np.maximum(np.hypot(a, b) - r - rib - np.where((np.abs(s - 0.6) < 0.8) | (np.abs(s - long + 0.6) < 0.8), 0.7, 0), -s), s - long)
    three = pixels('3')[0]

    def label(x, y, z):
        s, a, b = frame((x, y, z))
        if s < 9.5 or s > long - 8.5:
            return 'light_gray_concrete' if round(s) % 2 else 'smooth_stone'
        if s < 10.6 or s > long - 9.6:
            return YELLOW
        for u, v in ((17 - s, b) if a < 0 else (s - 17, b), (a, s - 17)):
            if (math.floor((u + 3) / 2), math.floor((5 - v) / 2)) in three and (abs(a) > 9 if v == b else b > 9):
                return WHITE
        return 'green_concrete'
    # The stump of the mast holds it up.
    k.lump((cx - 7, 0, cz - 7, cx + 7, 26, cz + 7), lambda p: np.minimum(bar(p, (cx, 0, cz), (cx, 24, cz), 3.4), np.maximum(bar(p, (cx, 0, cz), (cx, 7, cz), 5.4, 3.6), -p[1])), 'gray_concrete')
    box = 30, 0, 28, 92, 52, 92
    k.body(box, can, label, fill='light_gray_concrete')
    inner = k.hole(box, lambda p: (lambda q: np.maximum(np.maximum(np.hypot(q[1], q[2]) - r + 1.6, q[0] - long + 1.7), -4 - q[0]))(frame(p)))
    B = M + d * long
    # What it is tied down with.
    for s in (12, 24):
        for q in range(200):
            t = q / 200 * TAU
            p = M + d * s + side * (r + 0.8) * math.cos(t) + up * (r + 0.8) * math.sin(t)
            k.set(round(p[0]), max(1, round(p[1])), round(p[2]), 'brown_wool' if q % 7 else 'brown_terracotta')
    # Three decks in it, level as decks have to be.
    for y in (10, 20, 36):
        for x, yy, z in inner.cells():
            if yy == y and frame((x, y, z))[0] > (0.5 if y < 30 else 20):
                k.set(x, y, z, 'spruce_planks' if (x - z) % 5 else 'stripped_spruce_wood[axis=x]')
    winding(k, 66, 64, 3, 20, 'spruce', 'stripped_spruce_wood[axis=y]', turn=1)
    winding(k, 54, 52, 21, 36, 'spruce', 'stripped_spruce_wood[axis=y]', turn=5)
    # The string. It is tight, and one can walk on it.
    twist = lambda x, y, z: 'white_wool' if (x + z - y) % 4 < 2 else 'light_gray_wool' if (x + z - y) % 4 < 3 else WHITE  # noqa: E731
    ends = [B + d * t for t in (-1, 24, 58, 74)]
    k.lump((0, 32, 0, 56, 91, 56), lambda p: fuse(fuse(rod(p, ends[0], ends[3], 1.45), np.sqrt(sum((p[i] - ends[1][i]) ** 2 for i in range(3))) - 2.8, 4), np.sqrt(sum((p[i] - ends[2][i]) ** 2 for i in range(3))) - 6.4 + 0.5 * np.sin((p[0] - p[2]) * 0.9 + p[1]), 3), twist)
    k.hole((44, 36, 42, 58, 42, 56), lambda p: (lambda q: np.maximum(np.maximum(np.abs(q[1]) - 1.7, np.maximum(long - 3.5 - q[0], q[0] - long - 0.3)), np.maximum(36.6 - p[1], p[1] - 39.6)))(frame(p)))
    K = [round(v) for v in ends[2]]
    k.room((K[0] - 6, K[1] - 3, K[2] - 6, K[0] + 6, K[1] + 5, K[2] + 6), lambda p: np.sqrt((p[0] - K[0]) ** 2 + (p[1] - K[1]) ** 2 + (p[2] - K[2]) ** 2) - 4.7, floor='birch_planks', wall='white_wool', roof='white_wool')
    k.hole((K[0], K[1] - 3, K[2], K[0] + 9, K[1] + 3, K[2] + 9), lambda p: (lambda q: np.maximum(np.maximum(np.abs(q[1]) - 1.3, np.abs(q[0] - long - 52) - 5), np.maximum(K[1] - 3.5 - p[1], p[1] - K[1] - 0.6)))(frame(p)))
    # Who listens, and what with.
    for x, z in ((57, 58), (60, 55), (57, 52)):
        k.chair(x, 21, z, 'west', 'spruce_stairs')
    k.set(55, 21, 58, 'cauldron').set(54, 21, 58, CREAM).set(54, 22, 58, 'cauldron').chair(52, 21, 58, 'east', 'spruce_stairs')
    k.set(60, 21, 60, 'barrel[facing=up]').set(60, 22, 60, LANTERN).loot(61, 21, 59, 'west', kind='barrel').set(59, 21, 61, 'spruce_slab[type=top]').set(59, 22, 61, 'candle[candles=3,lit=true]')
    k.bed(64, 21, 56, 'north', 'light_gray').bed(66, 21, 57, 'north', 'green').set(65, 21, 55, 'spruce_slab[type=top]').set(65, 22, 55, LANTERN).stove(62, 21, 52, 'south').set(61, 21, 52, 'crafting_table')
    k.note(60, 21, 57, 'Listening', 'We put an ear to it every hour. For the first week there was nothing. In the second week there was nothing and it was nearer.',
           'The label says peas. There were peas.', facing='north')
    k.zone('thin', 62, 21, 58, 62, 21, 58)
    k.set(K[0] - 1, K[1] + 4, K[2], HANGING).loot(K[0] - 4, K[1] - 3, K[2], 'east').bed(K[0], K[1] - 3, K[2] - 3, 'west', 'white').set(K[0] + 1, K[1] - 3, K[2] - 3, 'barrel[facing=up]').set(K[0] + 1, K[1] - 2, K[2] - 3, LANTERN)
    k.note(K[0], K[1] - 3, K[2] + 2, 'The Other End', 'The string goes on from here. Somebody has hold of the other end.', 'If one is quiet it pulls, a little. Then once more.', facing='east')
    # What the crew left on the rim when it took the dish.
    for x, z, what in ((76, 80, 'barrel[facing=up]'), (74, 81, 'barrel[facing=south]'), (73, 80, 'composter'), (78, 77, 'spruce_planks'), (79, 76, 'barrel[facing=up]'), (cx - 6, cz + 5, 'barrel[facing=up]'), (cx - 7, cz + 4, 'barrel[facing=east]'), (cx - 6, cz + 7, 'spruce_planks')):
        y = max(y for y in range(12) if not k.empty(x, y, z))
        if 'slab' in str(k.get(x, y, z)):
            y -= 1
        k.set(x, y + 1, z, what)
    k.set(cx - 6, 0, cz + 5, 'black_concrete').note(76, 6, 78, 'Thin Point', 'Dish 3 and the post under it were taken for the next one down the line. It left this. We measured it twice and it is the exact size.',
           'The next one is the one that listens. It is quieter than this. We have not decided whether that helps.', facing='south')
    return k.finish(ground=PAVED)


# the bell

def post(c):
    k = Titan(c.build('holdline_post', (72, 58, 76), 'the camp MFLUX left on the queue, under the bell on the counter. One is asked to ring for attention. It has been rung, one can tell by the button, and the camp is what came of it'))
    cx, cz = 36, 33
    brass = {'yellow_concrete': 6, 'yellow_terracotta': 1}
    # The counter and the ring the bell stands on.
    for x in range(1, 71):
        for z in range(1, 75):
            if min(x - 1, 70 - x) + min(z - 1, 74 - z) > 5:
                k.set(x, 0, z, 'dark_oak_planks' if min(x - 1, 70 - x, z - 1, 74 - z) in (1, 2) else WOOD)
    k.lump((2, 0, 0, 70, 4, 68), lambda p: np.maximum(np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 29.5, 20.5 - np.hypot(p[0] - cx, p[2] - cz)), p[1] - 1.6), 'black_concrete')

    def dome(p, g=0.0):
        d = np.hypot(p[0] - cx, p[2] - cz)
        shell = (np.sqrt((d / (27 - g)) ** 2 + (np.maximum(p[1] - 8, 0) / (25 - g)) ** 2) - 1) * 25
        lip = np.where((p[1] < 9) & (g == 0), 1.2, 0)
        return np.maximum(shell - lip, 6 - p[1])

    def shine(x, y, z):
        u, v = x - cx, z - cz
        if y < 8:
            return 'orange_terracotta'
        a = math.atan2(v, u) / TAU
        if 0.33 < a < 0.4 and 12 < y < 27 or 0.27 < a < 0.29 and 14 < y < 24:
            return WHITE
        return brass
    k.body((4, 4, 2, 68, 36, 66), dome, shine, fill='yellow_terracotta')
    k.hole((4, 4, 2, 68, 36, 66), lambda p: dome(p, 1.9))
    # The button.
    k.lump((26, 0, 22, 46, 46, 44), lambda p: np.minimum(np.minimum(lathe((p[0] - cx, p[1], p[2] - cz), [(30, 3), (36, 3)]), lathe((p[0] - cx, p[1], p[2] - cz), [(36, 5.4), (38, 6), (40.4, 5), (41.6, 2.6)])), lathe((p[0] - cx, p[1], p[2] - cz), [(0, 4), (1.4, 4), (2, 1.5), (31, 1.5)])),
           lambda x, y, z: 'light_gray_concrete' if y < 36 else 'black_concrete')
    # Up inside it, past the loft, through the shaft of the button and out on top.
    for x in range(cx - 25, cx + 26):
        for z in range(cz - 25, cz + 26):
            d = math.hypot(x - cx, z - cz)
            if 6.2 < d < 24 and k.empty(x, 15, z) and (z < cz - 2 or d > 15.5):
                k.set(x, 15, z, 'spruce_planks')
                if (d < 7.2 and z < cz - 2) or (15.5 < d < 16.5 and z >= cz - 2) or (z == cz - 3 and 7 < d < 16):
                    k.set(x, 16, z, 'spruce_fence')
    helix(k, cx, cz, 2, 5.4, 1, 33, 'spruce_slab', turn=0.0, per=28 / 3)
    k.air(cx - 6, 16, cz - 7, cx - 4, 18, cz - 3).air(cx - 3, 16, cz - 7, cx - 2, 18, cz - 6)
    k.ladder(cx + 4, cz, 33, 40, 'east').air(cx + 4, 41, cz, cx + 4, 44, cz)
    k.loot(cx - 1, 42, cz - 1, 'south', kind='barrel').chair(cx - 1, 42, cz + 1, 'south', 'spruce_stairs').note(cx + 1, 42, cz - 1, 'Attention', 'We rang. Then we sat down where we could be seen.\n\nThe card says to ring. It does not say how often.', facing='south')
    # A card that says what to do.
    k.lump((13, 1, 60, 58, 18, 75), lambda p: np.maximum(np.maximum(np.abs(np.abs(p[2] - 68) - (15.5 - p[1]) * 0.33) - 0.75, np.abs(p[0] - 35.5) - 21.6), p[1] - 16), WHITE)
    ring = pixels('RING')[0]
    for i, j in ring:
        for a in range(2):
            for b in range(2):
                x, y = 21 + i * 2 + a, 13 - j * 2 - b
                z = max((z for z in range(66, 76) if not k.empty(x, y, z)), default=None)
                if z:
                    k.set(x, y, z, 'black_concrete')
    for x in range(17, 56, 13):
        k.set(x, 13, 68, HANGING)
    k.bed(30, 1, 68, 'west', 'light_gray').bed(26, 1, 68, 'west', 'yellow').bed(42, 1, 68, 'east', 'white').set(33, 1, 68, 'spruce_slab[type=top]').set(33, 2, 68, 'candle[candles=3,lit=true]').set(35, 1, 67, 'barrel[facing=up]').set(36, 1, 67, 'barrel[facing=south]').loot(37, 1, 67, 'south', kind='barrel')
    # A pen on a chain, so that nobody takes it.
    a, b = (64, 2.6, 71), (55, 29.5, 35)
    tip = tuple(a[i] + (a[i] - b[i]) * 0.09 for i in range(3))
    k.lump((48, 0, 26, 71, 36, 76), lambda p: np.maximum(np.minimum(np.minimum(bar(p, a, b, 2.2), bar(p, b, tuple(b[i] + (b[i] - a[i]) * 0.05 for i in range(3)), 1.3)), bar(p, a, tip, 2, 0.6)), 0.6 - p[1]),
           lambda x, y, z: 'light_gray_concrete' if y < 5 or y > 28 or 18.4 < y < 19.6 else 'blue_concrete')
    marks = [(55 + 11 * t, 30 - 28.6 * t ** 0.6, 34 - 18 * t) for t in (q / 16 for q in range(17))]
    for n, m in enumerate(marks[1:]):
        k.lump((m[0] - 3, m[1] - 3, m[2] - 3, m[0] + 3, m[1] + 3, m[2] + 3), lambda p, m=m: np.sqrt(sum((p[i] - m[i]) ** 2 for i in range(3))) - 1.1, 'light_gray_concrete', soft=True)
    k.lump((48, 0, 10, 71, 36, 40), lambda p: chain_of(p, marks, 0.6), 'light_gray_concrete', soft=True)
    k.disc(66, 1, 15, 3, 'black_concrete').disc(66, 2, 15, 1.5, 'light_gray_concrete')
    # The camp. It has the bed, the stores, the bench and the stove, and nobody has had cause to turn the stove off.
    k.rug(cx - 4, cz + 8, cx + 4, cz + 14, 1, 'gray', 'yellow').table(cx - 2, 1, cz + 10, 5, 2, 'spruce', ('flower_pot', 'candle[candles=2,lit=true]', 'white_carpet', LANTERN, 'potted_dead_bush'), chairs='spruce_stairs')
    k.stove(cx + 10, 1, cz - 8, 'south', pipe=3).set(cx + 11, 1, cz - 8, 'cauldron').set(cx + 9, 1, cz - 8, 'barrel[facing=up]').set(cx + 9, 2, cz - 8, LANTERN).set(cx + 8, 1, cz - 8, 'spruce_slab[type=top]').set(cx + 8, 2, cz - 8, 'flower_pot')
    k.set(cx - 12, 1, cz - 8, 'smithing_table').set(cx - 11, 1, cz - 8, 'crafting_table').set(cx - 10, 1, cz - 8, 'grindstone[face=floor,facing=south]').set(cx - 9, 1, cz - 8, 'barrel[facing=south]').set(cx - 9, 2, cz - 8, LANTERN)
    k.note(cx - 6, 1, cz + 9, 'Post 10', 'Field post, Copy A10. Bed, stores and a bench. The bench will not work on anything made outside this copy. We tried. It just sat there.',
           'Whoever finds this: the kettle is not ours. Neither is the second cup.', facing='south')
    k.zone('bench', cx - 12, 1, cz - 8, cx - 9, 1, cz - 8).zone('post', cx, 1, cz + 13, cx, 1, cz + 13)
    # The loft.
    k.bed(cx - 8, 16, cz - 16, 'north', 'light_gray').bed(cx - 5, 16, cz - 16, 'north', 'white').bed(cx - 2, 16, cz - 16, 'north', 'yellow').set(cx - 7, 16, cz - 17, 'spruce_slab[type=top]').set(cx - 7, 17, cz - 17, 'candle[candles=2,lit=true]')
    for x in range(cx + 3, cx + 12):
        k.set(x, 16, cz - 17, 'barrel[facing=south]' if x % 3 else 'spruce_planks').set(x, 17, cz - 17, 'spruce_slab[type=bottom]' if x % 2 else 'barrel[facing=up]')
    k.loot(cx + 12, 16, cz - 14, 'west').set(cx + 2, 16, cz - 17, 'barrel[facing=up]').set(cx + 2, 17, cz - 17, LANTERN)
    k.zone('bed', cx - 8, 16, cz - 17, cx - 2, 16, cz - 16).zone('storage', cx + 2, 16, cz - 17, cx + 12, 17, cz - 14)
    return k.finish(ground=PAVED)


# the timer

def timer(c):
    k = Titan(c.build('holdline_timer', (60, 102, 60), 'the timer somebody turned over to see how long it would be. The sand has stopped on its way down. There are people above who say there is plenty left and people below who say it is nearly over'))
    cx = cz = 30
    dark = {'dark_oak_planks': 4, 'stripped_dark_oak_wood[axis=y]': 2}
    sand = {'smooth_sandstone': 6, 'sandstone': 1}
    glass = 'glass'
    rows = [(6, 9), (9, 14.5), (14, 18.6), (20, 19.8), (27, 18.4), (34, 13), (40, 6.4), (44, 4), (47, 3.6), (50, 4), (54, 6.4), (60, 13), (67, 18.4), (74, 19.8), (80, 18.6), (85, 14.5), (88, 9)]
    hs, rs = [q[0] for q in rows], [q[1] for q in rows]
    wide = lambda y: np.interp(y, hs, rs)  # noqa: E731
    # Foot and top.
    for y0, y1 in ((0, 6), (88, 94)):
        k.lump((2, y0, 2, 58, y1, 58), lambda p, a=y0: lathe((p[0] - cx, p[1] - a, p[2] - cz), [(0, 26.5), (1.4, 26.5), (1.6, 25), (4.4, 25), (4.6, 26.5), (6, 26.5)]), dark)
    # The glass.
    k.lump((8, 6, 8, 52, 88, 52), lambda p: np.maximum(np.abs(np.hypot(p[0] - cx, p[2] - cz) - wide(p[1]) + 0.55) - 0.62, 0 * p[1]), glass)
    for y in range(7, 88):
        a, b = float(wide(y)), float(wide(y + 1))
        lo, hi = min(a, b) - 1.2, max(a, b)
        if hi - lo > 1.3:
            for x in range(cx - 21, cx + 22):
                for z in range(cz - 21, cz + 22):
                    d = math.hypot(x - cx, z - cz)
                    if lo < d <= a and k.empty(x, y, z) and d > b - 1.2:
                        k.set(x, y, z, glass)
    # Three turned posts. The one at the back has steps to it, for whoever turns it over.
    for t, far in ((-90, 24.6), (32, 23), (148, 23)):
        x, z = cx + far * math.cos(math.radians(t)), cz + far * math.sin(math.radians(t))
        k.lump((x - 5, 6, z - 5, x + 5, 88, z + 5), lambda p, x=x, z=z, t=t: np.hypot(p[0] - x, p[2] - z) - 1.6 - (0.9 * np.maximum(0, np.cos((p[1] - 47) / 41 * math.pi * 3)) ** 2 if t > 0 else 0), dark)
    # The sand, above and below.
    k.lump((8, 48, 8, 52, 70, 52), lambda p: np.maximum(np.maximum(np.hypot(p[0] - cx, p[2] - cz) - wide(p[1]) + 1, p[1] - 58 - np.hypot(p[0] - cx, p[2] - cz) * 0.36), 2.2 + np.maximum(0, p[1] - 54) - np.hypot(p[0] - cx, p[2] - cz)), sand)
    k.lump((8, 6, 8, 52, 32, 52), lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - wide(p[1]) + 1, np.minimum(np.hypot(p[0] - cx, p[2] - cz) - (30 - p[1]) * 0.8, p[1] - 9)), sand)
    slab, step = 'smooth_sandstone_slab', 'smooth_sandstone'
    k.trail([(42, 1, 58), (42, 7, 47)], 3, 'dark_oak_slab', 'dark_oak_planks')
    helix(k, cx, cz - 24.6, 2, 3.9, 7, 95, 'dark_oak_slab', turn=0.0, per=9)
    # In at the top, where the cork was.
    k.hole((20, 86, 20, 40, 96, 40), lambda p: np.hypot(p[0] - cx, p[2] - cz) - 2.9)
    k.lump((36, 94, 22, 52, 101, 34), lambda p: np.maximum(np.hypot(p[1] - 97.4, p[2] - 28) - 2.7 + (p[0] - 41) * 0.05, np.abs(p[0] - 44) - 5), {'stripped_oak_wood[axis=x]': 3, 'oak_planks': 1})
    k.fill(cx, 41, cz - 2, cx, 94, cz - 2, 'stripped_spruce_wood[axis=y]').ladder(cx, cz - 1, 41, 94, 'south', 'stripped_spruce_wood[axis=y]')
    k.fill(cx, 59, cz, cx, 59, cz + 7, 'spruce_planks').air(cx, 60, cz, cx, 62, cz + 7)
    # The neck, and what stopped in it.
    k.fill(cx - 1, 45, cz, cx + 1, 45, cz + 1, 'spruce_planks').set(cx, 45, cz + 2, 'spruce_planks').loot(cx, 46, cz + 2, 'north').set(cx + 1, 46, cz + 1, LANTERN)
    ring = (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)
    k.air(cx - 1, 31, cz - 1, cx + 1, 40, cz + 1)
    for i in range(20):
        a, b = ring[(i + 1) % 8]
        k.set(cx + a, 31 + i // 2, cz + b, '%s[type=%s]' % (slab, 'top' if i % 2 else 'bottom'))
    k.set(cx, 40, cz, step).set(cx, 30, cz, step)
    around(k, lambda y: (cx, cz), lambda y: max(2.4, (30 - y) * 0.8 + 0.6), 10, 30, 0.25, lambda y: 0.31 / max(2.6, (30 - y) * 0.8), 2.2, slab, under=step)
    # Out at the bottom, where somebody did not want to wait for the rest of it. The sand has followed him.
    k.air(cx - 1, 10, cz + 13, cx + 1, 12, cz + 17).set(cx - 2, 12, cz + 14, 'air').set(cx + 2, 10, cz + 14, 'air').set(cx + 1, 13, cz + 15, 'air')
    k.trail([(cx, 10, cz + 13), (cx, 7, cz + 20)], 4, slab, step, under=(step, 4))
    k.room((cx - 7, 10, cz - 6, cx + 7, 16, cz + 7), lambda p: egg((p[0] - cx, p[1] - 10, p[2] - cz), 6.4, 6, 6.4), floor='birch_planks', wall='smooth_sandstone', roof='sandstone')
    k.pierce(cx, 10, cz + 6, 'south', 2, 3, far=9)
    k.bed(cx - 4, 10, cz + 1, 'west', 'red').bed(cx - 4, 10, cz - 2, 'west', 'black').set(cx - 5, 10, cz - 1, 'birch_slab[type=top]').set(cx - 5, 11, cz - 1, 'candle[candles=1,lit=true]').loot(cx + 5, 10, cz, 'west', kind='barrel').set(cx + 5, 10, cz + 1, 'barrel[facing=up]').set(cx + 5, 11, cz + 1, LANTERN)
    k.set(cx, 10, cz - 5, 'smoker[facing=south,lit=true]').set(cx - 1, 10, cz - 5, 'cauldron').table(cx - 1, 10, cz - 1, 3, 1, 'birch', ('flower_pot', 'white_carpet'), chairs='birch_stairs')
    k.note(cx + 2, 10, cz + 3, 'Down Here', 'It is nearly over. Look how much of it is down here already.', 'We tell the ones above whenever they are listening. They say we have always been like this.', facing='south')
    # The people above have put up a windbreak.
    def ground_at(x, z):
        return max(y for y in range(50, 72) if not k.empty(x, y, z)) + 1
    for n, (x, tone) in enumerate(((18, 'red_wool'), (19, 'white_wool'), (20, 'red_wool'), (21, 'white_wool'), (22, 'red_wool'), (23, 'white_wool'), (24, 'red_wool'))):
        y = ground_at(x, 41)
        k.fill(x, y, 41, x, 66, 41, tone)
    for x, z, what in ((20, 38, 'bed'), (23, 39, 'bed'), (39, 36, 'fire'), (36, 41, 'chair'), (41, 40, 'chair'), (40, 24, 'chest'), (18, 26, 'table')):
        y = ground_at(x, z)
        k.fill(x - 1, y - 1, z - 1, x + 1, y - 1, z + 1, sand).air(x - 1, y, z - 1, x + 1, y + 2, z + 1)
        if what == 'bed':
            k.bed(x, y, z, 'south', 'light_blue' if x < 22 else 'orange')
        elif what == 'fire':
            k.set(x, y, z, 'campfire[lit=true,facing=south]')
        elif what == 'chair':
            k.chair(x, y, z, 'north', 'birch_stairs')
        elif what == 'chest':
            k.loot(x, y, z, 'west', kind='barrel').set(x, y, z + 1, 'barrel[facing=up]').set(x, y + 1, z + 1, LANTERN).set(x, y, z - 1, 'crafting_table')
        else:
            k.set(x, y, z, 'birch_fence').set(x, y + 1, z, 'birch_pressure_plate').chair(x + 1, y, z, 'west', 'birch_stairs').fill(x, y, z - 1, x, y + 3, z - 1, 'birch_fence')
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    k.set(x + a, y + 4, z - 1 + b, 'yellow_wool' if (a + b) % 2 else 'white_wool')
    y = ground_at(34, 40)
    k.note(34, y, 40, 'Up Here', 'There is plenty left. We measured it when we came and it has not gone down since.', 'People below keep shouting that it is nearly over. We do not know what they are looking at.', facing='north')
    # How long it takes.
    said, wide_ = pixels('3 MIN')
    k.fill(cx - wide_ // 2 - 2, 0, 54, cx + wide_ // 2 + 2, 6, 57, 'dark_oak_planks')
    for i, j in said:
        k.set(cx - wide_ // 2 + i, 5 - j, 57, YELLOW)
    k.set(cx + 5, 95, cz + 6, 'spruce_fence').set(cx + 5, 96, cz + 6, LANTERN)
    return k.finish(ground=PAVED)
