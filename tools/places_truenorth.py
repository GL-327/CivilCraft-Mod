"""The places of True North (C5), where every needle agrees with every other one: a pocket compass as big as a house with its lid up, a needle works that stands between the legs
of a horseshoe magnet, a freight train that went up with lift 41 and the pole, a needle on its tip in a crown of black sand. copy_031.py calls draw(c)."""

import math
import random

from joinery import LETTERS
from places_stoppedstorm import Stopped, cells_round, limb, round_the, spline, turned

TAU = math.tau
SAND, ROCK, SLATE, CHALK = 'cc:lode_sand', 'cc:lode_rock', 'cc:pole_slate', 'cc:null_chalk'
GROUND = {SAND: 7, ROCK: 3}
BRASS = {'waxed_copper_block': 5, 'waxed_cut_copper': 3}
AGED = {'waxed_exposed_copper': 4, 'waxed_exposed_cut_copper': 3}
DECK = {'dark_oak_planks': 5, 'spruce_planks': 1}
RED, WHITE = {'red_concrete': 7, 'red_terracotta': 1}, {'white_concrete': 6, 'cc:null_chalk': 2}


def rose(dx, dz, big, small, mirror=False):
    """What a compass rose shows at a spot off its middle: 'n' and 'm' the two halves of the north point, 'a' and 'b' of the others, 'c' and 'd' of the points between, or None."""
    far = math.hypot(dx, dz)
    if far < 0.6:
        return 'a'
    a = math.degrees(math.atan2(dz, -dx if mirror else dx)) % 360
    for at, long, wide in ((0, big, 0.2), (45, small, 0.2)):
        for i in range(4):
            off = (a - at - i * 90 + 180) % 360 - 180
            if abs(off) < 45:
                along, across = far * math.cos(math.radians(off)), far * abs(math.sin(math.radians(off)))
                if along <= long and across <= wide * big * min(1.0, along / (wide * big)) * (1 - along / long) / (1 - wide * big / long) and across <= along:
                    if at:
                        return 'c' if off < 0 else 'd'
                    return ('n' if off < 0 else 'm') if i == 3 else 'a' if off < 0 else 'b'
    return None


def thorn(k, x, z, h, r, to=None, lean=0.25, block=GROUND, y=0):
    """A spike of black sand that stands up along the field and bends towards `to`."""
    dx, dz = (to[0] - x, to[1] - z) if to else (0, 0)
    n = math.hypot(dx, dz) or 1
    pts = []
    for i in range(6):
        t = i / 5
        pts.append((x + dx / n * h * lean * t * t, y + h * t, z + dz / n * h * lean * t * t))
    legs = list(zip(pts, pts[1:]))
    for i, (a, b) in enumerate(legs):
        limb(k, [a, b], r * (1 - i / 5) ** 1.3 + 0.35, r * (1 - (i + 1) / 5) ** 1.3 + 0.35, block)
    return k


# 1. The Survey Hut

def survey_hut(c):
    k = Stopped(c.build('truenorth_survey_hut', (61, 50, 66), 'the survey hut, a pocket compass as big as a house with its lid up. Twenty surveyors lived round the dial with their backs to the wall. '
                        'They stopped using the dial after the first week and kept the hut'), grain=(2.4, 1.6))
    X, Z, R = 30, 33, 18
    ang = lambda x, z: math.degrees(math.atan2(z - Z, x - X)) % 360  # noqa: E731
    k.ground(GROUND, reach=lambda x, z: math.hypot((x - 30) / 30.0, (z - 33) / 32.0), edge=6)
    r = random.Random(31)
    for a in range(8, 360, 17):
        if 60 < a < 120 or 250 < a < 290:
            continue
        d = r.uniform(22.5, 27)
        x, z = X + d * math.cos(math.radians(a)), Z + d * math.sin(math.radians(a))
        thorn(k, x, z, r.choice((4, 5, 7, 9, 12)), r.uniform(1.3, 2.4), (X, Z), 0.35)

    # The case: a round brass wall with a milled edge, the dial sunk in the middle of it.
    PROFILE = (17.0, 17.8, 18.3, 18.5, 18.5, 18.5, 18.5, 18.3, 17.8, 18.8, 18.8)
    for x in range(X - 20, X + 21):
        for z in range(Z - 20, Z + 21):
            d, a = math.hypot(x - X, z - Z), ang(x, z)
            for y, w in enumerate(PROFILE):
                if d <= w + 0.3:
                    if y == 0:
                        k.set(x, 0, z, DECK if d > 12.6 else 'light_gray_concrete')
                    elif d > w - 1.7:
                        k.set(x, y, z, AGED if y > 8 or y < 2 else 'waxed_copper_block' if int(a / 360 * 58) % 2 else 'waxed_cut_copper')
                    else:
                        k.set(x, y, z, 'air')
    for a in range(0, 360, 10):
        x, z = round(X + 18.6 * math.cos(math.radians(a))), round(Z + 18.6 * math.sin(math.radians(a)))
        k.set(x, 10, z, 'gold_block' if a % 90 == 0 else 'black_concrete' if a % 30 == 0 else 'waxed_cut_copper')
    INK = {'n': 'red_concrete', 'm': 'red_terracotta', 'a': 'black_concrete', 'b': 'gray_concrete', 'c': 'waxed_copper_block', 'd': 'waxed_exposed_copper'}
    for x in range(X - 13, X + 14):
        for z in range(Z - 13, Z + 14):
            d = math.hypot(x - X, z - Z)
            if d < 12.6:
                ink = rose(x - X, z - Z, 11.4, 7.6)
                k.set(x, 0, z, INK[ink] if ink else ('black_concrete' if int(ang(x, z) / 5) % 2 else 'white_concrete') if d > 11.6 else {CHALK: 5, 'white_concrete': 2})
    # The lid stands open behind it. Inside it is a mirror, and in the mirror is the dial the wrong way round.
    T = math.radians(10)
    hy, hz, L = 10, Z - R, 17.8
    PALE = {'n': 'pink_concrete', 'm': 'red_terracotta', 'a': 'gray_concrete', 'b': 'light_gray_concrete', 'c': 'waxed_copper_block', 'd': 'waxed_exposed_copper'}
    back = {}
    for x in range(X - 19, X + 20):
        for y in range(8, 48):
            for z in range(hz - 11, hz + 4):
                s, n, u = (y - hy) * math.cos(T) - (z - hz) * math.sin(T), (z - hz) * math.cos(T) + (y - hy) * math.sin(T), x - X
                d = math.hypot(s - L, u)
                if d > L + 0.2 or abs(n) > (2.3 if d > L - 1.6 else 1.35):
                    continue
                if abs(u) <= max(0, (s - 32.2) * 0.75) and s > 32:
                    continue
                if u == 0 and 13 < s < 24:
                    k.set(x, y, z, 'iron_chain[axis=y]') if abs(n) < 0.5 else None
                    continue
                if d > L - 1.6:
                    block = AGED if n < 1.2 and d < L - 0.6 else BRASS
                elif n > -0.1:
                    ink = rose(u, L - s, 13.6, 9.0, mirror=True)
                    block = PALE[ink] if ink else 'black_concrete' if 14.6 < d < 15.4 and int(math.degrees(math.atan2(s - L, u)) % 360 / 10) % 2 else {'packed_ice': 5, 'snow_block': 2}
                else:
                    ink = rose(u, L - s, 13, 8)
                    block = 'gold_block' if ink in ('n', 'm', 'a', 'b') and d < 14 else BRASS if ink else AGED
                k.set(x, y, z, block)
                back[y] = min(z, back.get(y, 99))
    for x in range(X - 7, X + 8):
        for y in range(-2, 3):
            for z in range(-2, 3):
                if math.hypot(y, z) <= 1.9:
                    k.set(x, hy + y, hz - 1 + z, 'gold_block' if abs(x - X) > 6 else AGED if (x // 3) % 2 else 'waxed_copper_block')

    # The gallery round the dial, on posts.
    for x in range(X - 18, X + 19):
        for z in range(Z - 18, Z + 19):
            d = math.hypot(x - X, z - Z)
            if 12.6 <= d < 16.9:
                k.set(x, 5, z, DECK)
                if d < 13.5:
                    k.set(x, 6, z, 'dark_oak_fence')
    for i in range(16):
        a = math.radians(i * 22.5 + 11.25)
        x, z = round(X + 13 * math.cos(a)), round(Z + 13 * math.sin(a))
        k.fill(x, 1, z, x, 4, z, 'polished_deepslate').set(x, 6, z, 'dark_oak_planks').set(x, 7, z, 'lantern' if i % 2 else 'dark_oak_fence')
    # The needle goes right across at the height of the gallery and is how they got from one side to the other.
    for z in range(Z - 14, Z + 15):
        t = abs(z - Z) / 14
        w = 1.2 + 1.9 * (1 - t) + (1.6 if abs(z - Z) < 2.5 else 0)
        for x in range(-5, 6):
            if abs(x) <= w:
                k.set(X + x, 5, z, (RED if z < Z else WHITE) if abs(x) < w - 0.9 or t > 0.85 else ('red_terracotta' if z < Z else 'light_gray_concrete')).air(X + x, 6, z, X + x, 8, z)
                if abs(x) < w - 1:
                    k.set(X + x, 4, z, 'iron_block')
    k.disc(X, 1, Z, 2.4, 'waxed_exposed_cut_copper').disc(X, 2, Z, 1.6, 'waxed_exposed_copper').disc(X, 3, Z, 1.6, 'waxed_exposed_copper').disc(X, 6, Z, 1.6, 'gold_block').set(X, 7, Z, 'gold_block')
    # The crystal over all of it, starred in one place where something came through on its way to the pole.
    for x in range(X - 18, X + 19):
        for z in range(Z - 18, Z + 19):
            d = math.hypot(x - X, z - Z)
            if d < 17.3:
                y = 10 + round(4.2 * math.sqrt(1 - (d / 17.6) ** 2))
                hit = math.hypot(x - X - 7, z - Z + 5)
                a = math.degrees(math.atan2(z - Z + 5, x - X - 7)) % 360
                if hit > 3.2 and not (hit < 12 and any(abs((a - c + 180) % 360 - 180) * hit / 57 < 0.55 for c in (20, 75, 130, 200, 250, 310))):
                    k.set(x, y, z, 'glass').set(x, y - 1, z, 'glass') if d > 14 and y > 10 else k.set(x, y, z, 'glass')

    # The crown is the way in, through the bow. Its chain lies where it was dropped.
    for z in range(Z + 17, Z + 25):
        for x in range(-5, 6):
            for y in range(-1, 6):
                d = math.hypot(x, y - 1.6)
                w = 4.4 if z < Z + 19 or z > Z + 23 else 4.0 if (z % 2) else 3.6
                if d <= w and y + 1 >= 1:
                    k.set(X + x, y + 1, z, BRASS if int(math.degrees(math.atan2(y - 1.6, x)) % 360 / 24) % 2 else AGED) if abs(x) > 1 or y > 3 else k.set(X + x, y + 1, z, 'air')
        k.fill(X - 1, 0, z, X + 1, 0, z, 'black_concrete' if z % 2 else 'light_gray_concrete')
    k.air(X - 1, 1, Z + 15, X + 1, 3, Z + 19)
    for x in range(-9, 10):
        for y in range(-2, 17):
            d = math.hypot(x, y - 5.2)
            if 5.6 < d < 8.2 and y >= 0:
                for z in (Z + 26, Z + 27):
                    k.set(X + x, y, z, 'waxed_copper_block' if d > 6.4 else 'waxed_exposed_copper')
    k.path([(X, Z + 24), (X, Z + 32)], 3, {'light_gray_concrete': 2, ROCK: 3, 'gravel': 1})
    links = spline([(X + 6, 1, Z + 28), (X + 14, 1, Z + 29), (X + 20, 1, Z + 24), (X + 25, 1, Z + 16), (X + 27, 1, Z + 6)], 30)
    for i in range(0, len(links) - 9, 11):
        (x0, _, z0), (x1, _, z1) = links[i], links[i + 8]
        dx, dz = (x1 - x0), (z1 - z0)
        n = math.hypot(dx, dz) or 1
        flat = (i // 11) % 2
        for t in range(9):
            q = t / 8 * 2 - 1
            for w in (-1, 1):
                off = 1.5 * math.sqrt(max(0, 1 - q ** 4)) * w
                x, z = (x0 + x1) / 2 + dx / n * q * 3.2, (z0 + z1) / 2 + dz / n * q * 3.2
                k.set(x - dz / n * off, 1, z + dx / n * off, AGED) if flat else k.set(x, max(0, 1.2 + off), z, 'waxed_copper_block')
    return hut_life(k, X, Z, R, back, r)


def hut_life(k, X, Z, R, back, r):
    """Who lived round the dial, and the way up behind the mirror."""
    # Two stairs to the gallery, east and west.
    k.flight(X + 14, 1, Z + 4, 'north', 5, 2, 'dark_oak_stairs', under='dark_oak_planks', head=5).flight(X - 14, 1, Z - 4, 'south', 5, 2, 'dark_oak_stairs', under='dark_oak_planks', head=5)
    # North: every needle they had, pinned to one wall.
    k.fill(X - 4, 1, Z - 15, X + 4, 4, Z - 15, 'dark_oak_planks')
    for x in range(X - 4, X + 5):
        for y in range(1, 5):
            if (x + y) % 2 or y == 2:
                k.set(x, y, Z - 14, 'end_rod[facing=south]' if (x * y) % 3 else 'lightning_rod[facing=south]')
    # The rest of the ring: charts, cots, a kitchen, a bench for mending and the store.
    put = lambda a, d: (round(X + d * math.cos(math.radians(a))), round(Z + d * math.sin(math.radians(a))))  # noqa: E731
    for a, d, block, over in ((300, 15.4, 'cartography_table', None), (307, 15.4, 'bookshelf', 'bookshelf'), (314, 15.4, 'bookshelf', 'bookshelf'), (321, 15.4, 'lectern[facing=west]', None), (328, 15.2, 'dark_oak_planks', 'candle[candles=3,lit=true]'),
                              (120, 15.4, 'barrel[facing=up]', 'decorated_pot'), (127, 15.4, 'barrel[facing=up]', 'barrel[facing=up]'), (134, 15.4, 'barrel[facing=up]', None), (141, 15.4, 'hay_block[axis=y]', 'lantern'),
                              (205, 15.4, 'anvil[facing=east]', None), (212, 15.4, 'smithing_table', None), (219, 15.4, 'dark_oak_planks', 'lightning_rod[facing=up]'), (226, 15.4, 'grindstone[face=floor,facing=east]', None), (233, 15.4, 'dark_oak_planks', 'lantern'),
                              (40, 15.4, 'smoker[facing=west,lit=true]', None), (47, 15.4, 'furnace[facing=west,lit=true]', None), (54, 15.4, 'cauldron', None), (61, 15.4, 'barrel[facing=up]', 'decorated_pot')):
        x, z = put(a, d)
        k.set(x, 1, z, block)
        if over:
            k.set(x, 2, z, over)
    for a in (343, 353, 170, 180, 190):
        x, z = put(a, 15)
        k.bed(x, 1, z, 'south' if a > 200 else 'north', 'gray')
    x, z = put(100, 15.4)
    k.loot(*put(148, 15)[:1], 1, put(148, 15)[1], 'east', kind='barrel')
    k.stand(X + 4, 1, Z + 7, yaw=180, look='driftplate').stand(X - 6, 1, Z - 3, yaw=-60, look='plate')
    k.note(X - 5, 1, Z - 11, 'Station Log', 'Day 1. Compasses read true. Day 6. Every compass reads the same thing and nobody calls it north.\nDay 9. Compasses read the hut.',
           'Day 12. They have been moved to the map table. They read the map table.\nDay 20. We pinned every needle we had to one wall. We did not choose the wall.', facing='south')
    # Upstairs they read, and wrote letters about it.
    for a in range(20, 170, 13):
        x, z = put(a, 16)
        k.set(x, 6, z, ('bookshelf', 'barrel[facing=up]', 'chiseled_bookshelf[facing=north]', 'dark_oak_planks')[a % 4]).set(x, 7, z, ('bookshelf', None, 'lantern', 'decorated_pot')[a % 4] or 'candle[candles=2,lit=true]')
    for a in (205, 222, 318, 335):
        x, z = put(a, 15.6)
        k.bed(x, 6, z, 'west' if a < 270 else 'east', 'light_gray')

    # Out over the hinge and up the back of the mirror to the notch.
    k.air(X - 1, 6, Z - 19, X + 1, 8, Z - 16)
    k.fill(X - 9, 5, Z - 26, X + 9, 5, Z - 18, 'spruce_planks')
    for x in (X - 9, X, X + 9):
        k.fill(x, 1, Z - 26, x, 4, Z - 26, 'stripped_spruce_log[axis=y]').fill(x, 1, Z - 21, x, 4, Z - 21, 'stripped_spruce_log[axis=y]')
    k.rail([(X - 9, Z - 18), (X - 9, Z - 26), (X + 9, Z - 26), (X + 9, Z - 18)], 6, 'spruce_fence')
    low, high = min(back), max(back)
    behind = lambda y: back[max(low, min(high, y))]  # noqa: E731
    for j in range(3):
        way, lane = 1 if j % 2 == 0 else -1, 2 if j % 2 == 0 else 4
        x = X - 6 if way > 0 else X + 5
        for y in range(6 + 12 * j, 18 + 12 * j):
            z = behind(y + 1) - lane
            k.fill(x, y, z - 1, x, y, z, 'spruce_stairs[facing=%s]' % ('east' if way > 0 else 'west')).fill(x, y - 1, z - 1, x, y - 1, z, 'spruce_slab[type=top]').air(x, y + 1, z - 1, x, y + 3, z)
            if j < 2 or y > 33:
                k.set(x, y, z - 2, 'spruce_planks').set(x, y + 1, z - 2, 'spruce_fence')
            x += way
        y = 17 + 12 * j
        z0, z1 = behind(y + 2) - 5, behind(y) - 1
        x0, x1 = sorted((x, x + 2 * way)) if j < 2 else (X - 8, X + 8)
        k.fill(x0, y, z0, x1, y, z1, 'spruce_planks').air(x0, y + 1, z0, x1, y + 3, z1 - 1)
        far = x + 2 * way
        k.fill(far, y + 1, z0, far, y + 1, z1 - 1, 'spruce_fence').fill(x0, y + 1, z0, x1, y + 1, z0, 'spruce_fence').set(far, y + 2, z0, 'lantern')
        for q in ((x0, x1) if j == 2 else (far,)):
            for h in range(y - 1, 0, -1):
                if not k.empty(q, h, z0):
                    break
                k.set(q, h, z0, 'stripped_spruce_log[axis=y]')
        if j == 2:
            for q in range(1, 5):
                z = behind(37 + q) - lane
                k.fill(X + q, y, z - 1, X + q, y, z, 'air').set(X + q, y + 1, z - 2, 'spruce_fence')
            k.fill(X, y + 1, z - 1, X, y + 1, z, 'spruce_fence')
            k.fill(X + 5, y + 1, z0 + 1, X + 5, y + 1, z0 + 2, 'air').fill(X + 8, y + 1, z0, X + 8, y + 1, z1 - 1, 'spruce_fence').fill(X - 8, y + 1, z0, X - 8, y + 1, z1 - 1, 'spruce_fence')
            k.loot(X - 6, y + 1, z0 + 1, 'south').set(X - 5, y + 1, z0 + 1, 'barrel[facing=up]').set(X - 5, y + 2, z0 + 1, 'lantern').set(X + 2, y + 1, z1 - 1, 'lightning_rod[facing=south]')
            k.note(X - 3, y + 1, z0 + 1, 'From the Notch', 'You line the wire up with the notch and look where it points.\nIt points at a man. He is standing in the middle of nothing with his hands at his sides.',
                   'We could see him wave on the first day. On the second day we could see that it was the needle moving.', facing='south')
            k.stand(X, y + 1, z1 - 1, yaw=0, look='driftplate')
    return k.close()


# 2. The Needle Works

EARTH = ('lode_sand', 'lode_rock', 'pole_slate', 'null_chalk', 'calcite')


def unpit(k, x0, z0, x1, z1, block, high=9):
    """Fills every hole in the sand that somebody could fall into and not hop out of again."""
    free = lambda x, y, z: y > 0 and k.empty(x, y, z)  # noqa: E731
    sides = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for _ in range(9):
        spots = {(x, y, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(1, high + 1) if free(x, y, z) and free(x, y + 1, z) and not k.empty(x, y - 1, z)}
        out = {p for p in spots if p[1] < 3 and any(k.empty(p[0] + dx, 0, p[2] + dz) for dx, dz in sides)}
        line = list(out)
        while line:
            x, y, z = line.pop()
            for dx, dz in sides:
                for j in range(max(1, y - 1), high + 1):
                    q = x + dx, j, z + dz
                    if q in spots and q not in out and (free(q[0], j + 2, q[2]) if y == j + 1 else all(free(x, i, z) for i in range(y, j + 2))):
                        out.add(q)
                        line.append(q)
        holes = [p for p in spots - out if k.get(p[0], p[1] - 1, p[2]) in EARTH]
        if not holes:
            break
        for p in holes:
            k.set(*p, block)


def filings(k, poles, sea, keep, step=18, seed=5):
    """The lines that iron sand draws on the ground between two poles: every circle that goes through both of them. keep(x, z) says where a ridge may stand."""
    (ax, az), (bx, bz) = poles
    d, r = math.hypot(bx - ax, bz - az), random.Random(seed)
    for x, z in sea:
        if not keep(x, z):
            continue
        p, q = (ax - x, az - z), (bx - x, bz - z)
        m, n = math.hypot(*p), math.hypot(*q)
        if min(m, n) < 2:
            continue
        psi = math.degrees(math.atan2(p[0] * q[1] - p[1] * q[0], p[0] * q[0] + p[1] * q[1]))
        off = abs((abs(psi) + step / 2) % step - step / 2) * math.pi / 180 * m * n / d
        if off < 0.58 and abs(psi) < 172:
            h = 1 + (min(m, n) < 12 and off < 0.45) + (r.random() < 0.04)
            k.set(x, 0, z, SAND).fill(x, 1, z, x, h, z, SAND)


def needle_works(c):
    k = Stopped(c.build('truenorth_needle_works', (66, 56, 60), 'the needle works, a long shed that runs between the legs of a horseshoe magnet fifty blocks high. Blanks were drawn at one end and stroked under the poles '
                        'until they took a north. The last one is still on the line and both of its ends came out red'), grain=(2.4, 1.6))
    X, Z, r = 33, 28, random.Random(41)
    k.ground({CHALK: 6, 'calcite': 1}, reach=lambda x, z: math.hypot((x - 33) / 32.5, (z - 29) / 30.0) / 0.84, edge=5)
    k.ground(GROUND, reach=lambda x, z: math.hypot((x - 33) / 32.5, (z - 29) / 30.0), edge=6)
    BRICK, IRON = {'deepslate_bricks': 6, 'cracked_deepslate_bricks': 1, 'deepslate_tiles': 1}, {'iron_block': 5, 'light_gray_concrete': 1}
    DARK = 'polished_deepslate'

    # The shed first, so that the magnet stands over it.
    x0, x1, z0, z1 = X - 8, X + 8, 8, 50
    k.fill(x0, 0, z0, x1, 0, z1, {'polished_andesite': 3, 'andesite': 2, 'light_gray_concrete': 1})
    for z in range(z0, z1 + 1):
        pier = (z - z0) % 6 == 0
        for x, out in ((x0, -1), (x1, 1)):
            k.fill(x, 1, z, x, 9, z, BRICK)
            if pier:
                k.fill(x + out, 0, z, x + out, 8, z, DARK).set(x + out, 9, z, 'deepslate_brick_stairs[facing=%s,half=bottom]' % ('east' if out < 0 else 'west'))
            elif (z - z0) % 6 in (2, 3, 4):
                k.fill(x, 3, z, x, 6, z, 'glass_pane' if (z * 7) % 5 else 'air').set(x, 7, z, 'deepslate_brick_stairs[facing=%s,half=top]' % ('west' if out < 0 else 'east'))
                k.set(x + out, 2, z, 'deepslate_brick_slab[type=top]')
    for x in range(x0, x1 + 1):
        rise = 9 + round((8 - abs(x - X)) * 0.75)
        for z in (z0, z1):
            k.fill(x, 1, z, x, rise, z, BRICK)
        # The roof: copper that has gone brown, with a lantern along the ridge.
        for z in range(z0 - 1, z1 + 2):
            y = rise + 1
            k.set(x, y, z, {'waxed_weathered_cut_copper': 5, 'waxed_exposed_cut_copper': 2} if (z - z0) % 6 else 'waxed_exposed_copper')
            if abs(x - X) < 7 and (8 - abs(x - X)) % 4 == 1:
                k.soft(x, y - 1, z, 'dark_oak_planks')
    for z in range(z0 + 3, z1 - 2):
        for x in range(X - 2, X + 3):
            k.set(x, 16, z, 'air').set(x, 15, z, 'air')
        for x in (X - 3, X + 3):
            k.fill(x, 14, z, x, 15, z, 'dark_oak_planks').fill(x, 16, z, x, 17, z, 'glass' if (z - z0) % 4 else 'dark_oak_planks')
        for x in range(X - 4, X + 5):
            k.set(x, 18 + (abs(x - X) < 2), z, 'waxed_weathered_cut_copper')
        for x in (X - 3, X + 3):
            if z in (z0 + 3, z1 - 3):
                k.fill(X - 3, 14, z, X + 3, 18, z, 'dark_oak_planks')
    for z in range(z0 + 6, z1, 6):
        k.fill(x0 + 1, 9, z, x1 - 1, 9, z, 'dark_oak_planks').set(X - 5, 8, z, 'iron_chain[axis=y]').set(X + 5, 8, z, 'iron_chain[axis=y]').set(X - 5, 7, z, 'lantern[hanging=true]').set(X + 5, 7, z, 'lantern[hanging=true]')
        for x in (x0 + 1, x1 - 1):
            k.fill(x, 1, z, x, 9, z, 'stripped_dark_oak_log[axis=y]').set(x + (1 if x < X else -1), 8, z, 'dark_oak_stairs[facing=%s,half=top]' % ('west' if x < X else 'east'))
    # The gate, wide enough for what comes out of it.
    k.air(X - 5, 1, z1, X + 5, 7, z1).fill(X - 6, 1, z1, X - 6, 9, z1 + 1, DARK).fill(X + 6, 1, z1, X + 6, 9, z1 + 1, DARK).fill(X - 6, 8, z1, X + 6, 9, z1 + 1, DARK).fill(X - 7, 10, z1 + 1, X + 7, 10, z1 + 1, 'deepslate_brick_slab[type=bottom]')
    for x in range(-3, 4):
        for y in range(-3, 4):
            if math.hypot(x, y) < 3.3:
                ink = rose(x, y, 3.2, 0)
                k.set(X + x, 13 + y, z1, 'red_concrete' if ink in ('n', 'm') else 'black_concrete' if ink else 'white_concrete' if math.hypot(x, y) < 2.6 else 'waxed_copper_block')

    # The magnet. Its poles are on the ground either side of the shed and all the iron for a mile is on its way to them.
    def horseshoe(x, y):
        """How deep a spot lies inside the U, or a negative number."""
        far = abs(math.hypot(x - X, y - 32) - 13) if y > 32 else abs(abs(x - X) - 13)
        return 4.6 - far

    for x in range(X - 18, X + 19):
        for y in range(1, 51):
            deep = horseshoe(x, y)
            if deep < 0:
                continue
            for z in range(-5, 6):
                edge = min(deep, 4.6 - abs(z))
                if edge < 0 or deep + 4.6 - abs(z) < 0.9:
                    continue
                if y <= 10:
                    block = IRON if y < 10 else DARK
                elif edge < 0.7:
                    block = 'red_terracotta' if deep < 0.7 and abs(z) > 3.9 else RED
                elif edge < 1.7:
                    block = RED
                else:
                    block = 'air'
                if edge >= 1.7:
                    block = 'air'
                k.set(x, y, Z + z, block)
    return works_life(k, X, Z, r, x0, x1, z0, z1, BRICK, IRON, DARK, horseshoe)


def works_life(k, X, Z, r, x0, x1, z0, z1, BRICK, IRON, DARK, horseshoe):
    """The needle on its line, what clings to the poles, the stair in one leg and the office that went up."""
    hub = lambda t: math.sqrt(max(0.0, 1 - t * t))  # noqa: E731
    W, E = X - 13, X + 13

    # Inside the shed the poles come through the walls, with the way into each leg.
    for x, inner in ((x0, 1), (x1, -1)):
        for z in range(Z - 5, Z + 6):
            k.fill(x, 1, z, x, 9, z, IRON if abs(z - Z) < 5 else DARK)
        k.air(x, 1, Z - 1, x, 3, Z + 1)
        for d in (1, 2, 3):
            k.air(x - inner * d, 1, Z - 1, x - inner * d, 3, Z + 1)
        for d in range(4):
            k.fill(x - inner * d, 0, Z - 1, x - inner * d, 0, Z + 1, 'polished_andesite')

    # The needle. It lies on trestles from the forge to well outside the gate and both ends of it are red.
    for z in range(15, 59):
        t = abs(z - 36.5) / 21.5
        w = 0.35 + 2.5 * (1 - t) ** 0.8
        for x in range(-3, 4):
            for y in (-1, 0, 1):
                if abs(x) / w + abs(y) / (0.5 + w * 0.45) <= 1.15:
                    k.set(X + x, 4 + y, z, RED if t > 0.36 else {'iron_block': 4, 'white_concrete': 2})
    k.set(X, 4, 14, 'red_concrete').set(X, 4, 59, 'red_concrete')
    for x in range(-2, 3):
        for z in range(-2, 3):
            if math.hypot(x, z) < 2.3:
                k.set(X + x, 6, 36 + z, 'waxed_copper_block' if math.hypot(x, z) > 1 else 'gold_block')
    for z in (19, 28, 45, 54):
        w = 2 if z in (28, 45) else 1
        for y in range(1, 4):
            if k.empty(X, y, z):
                k.set(X, y, z, 'dark_oak_log[axis=y]')
        for x in (-w - 1, w + 1):
            k.set(X + x, 1, z, 'dark_oak_stairs[facing=%s]' % ('east' if x < 0 else 'west')).soft(X + x * w / (w + 1), 2, z, 'dark_oak_planks')
    for z in range(20, 54):
        if z not in (28, 45) and k.empty(X, 1, z):
            k.set(X, 1, z, 'rail[shape=north_south]')
    # The coil they stroked it with: six copper rings.
    for z in (16, 19, 22, 40, 43, 46):
        for x in range(-5, 6):
            for y in range(-5, 6):
                if 3.7 <= math.hypot(x, y) < 4.7 and 4 + y >= 0:
                    k.set(X + x, 4 + y, z, 'waxed_copper_block' if z % 2 else 'waxed_cut_copper')
        if z not in (22, 46):
            k.fill(X - 4 if z % 2 else X + 4, 7, z + 1, X - 4 if z % 2 else X + 4, 7, z + 2, 'waxed_copper_block')

    # Benches along the walls. Everything on them lies the same way.
    for x, inward, z_s in ((x0 + 1, 1, (9, 10, 12, 15, 16, 17, 21, 22, 34, 35, 36, 40, 41, 42, 46, 47)), (x1 - 1, -1, (12, 15, 16, 21, 22, 34, 35, 36, 40, 41, 42, 46, 47))):
        for i, z in enumerate(z_s):
            what = ('dark_oak_planks', 'smithing_table', 'dark_oak_planks', 'barrel[facing=up]', 'dark_oak_planks')[i % 5]
            k.set(x, 1, z, what)
            k.set(x, 2, z, ('end_rod[facing=north]', 'end_rod[facing=north]', 'lightning_rod[facing=north]', 'decorated_pot', 'candle[candles=2,lit=true]')[(i * 2 + (x > X)) % 5])
    k.stand(X - 5, 1, 32, yaw=-90, look='driftplate')
    k.note(X + 5, 1, 38, 'Batch Sheet', 'Stroke each blank from tip to eye, one hundred times, one way. Mark the north end red.',
           'The last batch was stroked two hundred times. The north ends came out red. So did the south ends. We did not check what that meant.', facing='west')

    # The forge at the far end and its chimney, which leans a little further over to the magnet every week.
    k.fill(X - 4, 1, z0 + 1, X + 4, 1, z0 + 3, BRICK).fill(X - 4, 2, z0 + 1, X - 4, 4, z0 + 3, BRICK).fill(X + 4, 2, z0 + 1, X + 4, 4, z0 + 3, BRICK).fill(X - 4, 2, z0 + 1, X + 4, 4, z0 + 1, BRICK)
    for i in range(4):
        k.fill(X - 4 + i, 5 + i, z0 + 1, X + 4 - i, 5 + i, z0 + 3 - min(i, 2), 'waxed_weathered_cut_copper')
    for x in range(X - 3, X + 4):
        k.set(x, 1, z0 + 2, 'magma_block').set(x, 1, z0 + 3, 'deepslate_brick_stairs[facing=north]')
        if x % 2:
            k.set(x, 2, z0 + 2, 'campfire[lit=true,facing=south]')
    k.set(X + 6, 1, z0 + 2, 'coal_block').set(X + 7, 1, z0 + 2, 'coal_block').set(X + 7, 1, z0 + 3, 'coal_block').set(X + 7, 2, z0 + 2, 'coal_block').set(X - 6, 1, z0 + 5, 'anvil[facing=north]').set(X + 5, 1, z0 + 5, 'water_cauldron[level=3]')
    for z in (z0 - 1, z0 - 2):
        for x in range(X - 6, X + 7):
            if (x - X) % 6 == 0:
                k.fill(x, 0, z0 - 1, x, 9 + (x == X) * 4, z0 - 1, DARK)
    cx, cz = X + 11, 13
    pts = [(cx, 0, cz), (cx, 12, cz), (cx + 0.6, 20, cz + 1.4), (cx + 1.2, 27, cz + 4.2), (cx + 1.6, 32, cz + 7.5)]
    limb(k, pts, 3.1, 2.0, {'bricks': 5, 'mud_bricks': 2})
    limb(k, pts, 1.3, 1.1, 'air')
    k.disc(cx, 0, cz, 3.4, DARK).disc(cx, 1, cz, 3.4, DARK, inner=1.2)
    k.fill(cx, 1, cz, cx, 1, cz, 'magma_block').fill(X + 8, 4, cz - 1, X + 8, 6, cz + 1, 'deepslate_brick_wall')
    for i in (1, 2, 3):
        (ax, ay, az), (bx, by, bz) = pts[i], pts[i + 1]
        mid = ((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2)
        for x in range(-4, 5):
            for z in range(-4, 5):
                if 1.9 < math.hypot(x, z) < 3.5:
                    k.set(mid[0] + x, mid[1], mid[2] + z, 'iron_block' if i > 1 else 'waxed_weathered_copper')

    # The sleeping loft over the gate.
    k.fill(x0 + 1, 9, 39, x1 - 1, 9, z1 - 1, DECK)
    k.fill(x0 + 1, 10, 39, x1 - 1, 10, 39, 'dark_oak_fence').set(x0 + 2, 10, 39, 'air')
    k.ladder(x0 + 2, 38, 1, 9, 'north', back='dark_oak_planks')
    for x in range(-3, 4):
        for y in range(-3, 4):
            if math.hypot(x, y) < 2.6 and (abs(x) > 0 and abs(y) > 0):
                k.set(X + x, 13 + y, z1, 'white_stained_glass')
    for z in (41, 44, 47):
        k.bed(X - 4, 10, z, 'west', 'gray').bed(X + 4, 10, z, 'east', 'gray')
    k.set(X, 10, 44, 'dark_oak_fence').set(X, 11, 44, 'dark_oak_pressure_plate').set(X, 10, 42, 'dark_oak_stairs[facing=north]').set(X, 10, 46, 'dark_oak_stairs[facing=south]')
    k.set(X - 1, 10, 48, 'barrel[facing=up]').set(X + 1, 10, 48, 'bookshelf').set(X + 1, 11, 48, 'lantern').set(X - 5, 10, 48, 'lantern')

    # Up the west leg, over the top and down the east one. The post is hung with bulbs.
    for cx, turn, end in ((W, 0.7, 290), (E, 0.2, 110)):
        k.fill(cx - 2, 0, Z - 2, cx + 2, 0, Z + 2, 'polished_deepslate')
        k.spiral(cx, Z, 1, 35, 'polished_deepslate_slab', 'waxed_exposed_copper', r=2, turn=turn)
        for x in range(-2, 3):
            for z in range(-2, 3):
                if (x or z) and (math.degrees(math.atan2(z, x)) - end) % 360 <= 95:
                    k.set(cx + x, 35, Z + z, 'polished_deepslate')
        for y in range(4, 35, 6):
            k.set(cx, y, Z, 'waxed_copper_bulb[lit=true]')
        out = -1 if cx < X else 1
        for y in (13, 19, 25, 31):
            for d in (3, 4, 5):
                k.set(cx + out * d, y, Z, 'glass' if d == 4 else 'air').set(cx + out * d, y + 1, Z, 'glass' if d == 4 else 'air')
    for side in (-1, 1):
        for i in range(7):
            q = X + side * (10 - i)
            k.fill(q, 35 + i, Z - 2, q, 35 + i, Z + 2, 'polished_deepslate').fill(q, 36 + i, Z - 2, q, 36 + i, Z + 2, 'polished_deepslate_stairs[facing=%s]' % ('east' if side < 0 else 'west')).air(q, 37 + i, Z - 2, q, min(39 + i, 46), Z + 2)
    k.fill(X - 3, 42, Z - 2, X + 3, 42, Z + 2, DECK)
    return works_top(k, X, Z, r, BRICK, IRON, DARK)


def works_top(k, X, Z, r, BRICK, IRON, DARK):
    """The keeper's room in the bow, the deck on it and the office stuck under it. Then the sand."""
    k.air(X - 3, 43, Z - 2, X + 3, 46, Z + 2)
    for z in (Z - 3, Z - 4, Z - 5, Z + 3, Z + 4, Z + 5):
        k.set(X - 2, 44, z, 'glass' if abs(z - Z) == 4 else 'air').set(X + 2, 44, z, 'glass' if abs(z - Z) == 4 else 'air').set(X - 2, 45, z, 'glass' if abs(z - Z) == 4 else 'air').set(X + 2, 45, z, 'glass' if abs(z - Z) == 4 else 'air')
    k.bed(X - 2, 43, Z + 2, 'west', 'red').set(X, 43, Z + 2, 'dark_oak_planks').set(X, 44, Z + 2, 'candle[candles=3,lit=true]').set(X + 1, 43, Z + 2, 'dark_oak_stairs[facing=east]').set(X - 3, 43, Z - 2, 'barrel[facing=up]').set(X - 3, 44, Z - 2, 'lantern')
    k.note(X + 1, 43, Z - 2, 'The Keeper', 'A magnet wants a keeper. That is the bar that goes across its ends when nobody needs it, so that it does not pull at things all night.\nWe lifted the bar off for the big batch.',
           'It took thirty men to lift it off. It would take the same thirty to put it back and they will not come near.\nThey gave me the room up here and the title.', facing='south')
    # A hatch to the top and a hatch to the office.
    k.ladder(X + 3, Z - 2, 43, 49, 'south', back=RED)
    k.air(X + 3, 50, Z - 2, X + 3, 52, Z - 2)
    for x in range(X - 5, X + 6):
        for z in range(Z - 3, Z + 4):
            if not (x == X + 3 and z == Z - 2):
                k.set(x, 49, z, DARK).air(x, 50, z, x, 52, z)
            if abs(x - X) == 5 or abs(z - Z) == 3:
                k.set(x, 50, z, 'iron_bars')
    k.loot(X - 4, 50, Z, 'east', kind='barrel').set(X - 4, 50, Z - 2, 'waxed_copper_block').set(X - 4, 51, Z - 2, 'lantern')
    k.fill(X, 50, Z, X, 53, Z, 'lightning_rod[facing=up]')

    y0 = 31
    ox0, ox1, oz0, oz1 = X - 5, X + 5, Z - 3, Z + 5
    for x in range(ox0, ox1 + 1):
        for z in range(oz0, oz1 + 1):
            k.set(x, y0, z, DECK).soft(x, y0 - 1, z, 'dark_oak_slab[type=top]' if (x + z) % 5 else SAND)
            edge = x in (ox0, ox1) or z in (oz0, oz1)
            corner = x in (ox0, ox1) and z in (oz0, oz1)
            for y in range(y0 + 1, y0 + 5):
                k.set(x, y, z, 'stripped_dark_oak_log[axis=y]' if corner else {'spruce_planks': 5, 'stripped_spruce_wood': 1} if edge else 'air')
    for z in range(oz0 - 1, oz1 + 2):
        for x in range(-6, 7):
            y = y0 + 5 + (6 - abs(x)) - 1
            if y > 40:
                y = 40
            if abs(x) < 6:
                for j in range(y0 + 5, y):
                    k.set(X + x, j, z, {'spruce_planks': 5, 'stripped_spruce_wood': 1} if z in (oz0, oz1) else 'air') if oz0 <= z <= oz1 else None
            if k.empty(X + x, y, z) or y < 39:
                k.set(X + x, y, z, 'deepslate_tile_stairs[facing=%s]' % ('east' if x < 0 else 'west') if x else 'deepslate_tiles')
    k.air(X, 38, Z - 2, X, 42, Z - 2)
    k.ladder(X, Z - 2, y0 + 1, 42, 'south', back='spruce_planks')
    # Its windows, its front door and the three steps that used to go down to the yard.
    for x in (ox0, ox1):
        k.fill(x, y0 + 2, Z, x, y0 + 3, Z + 2, 'glass_pane')
    for x in (X - 3, X + 3):
        k.fill(x, y0 + 2, oz1, x, y0 + 3, oz1, 'glass_pane')
    k.air(X, y0 + 1, oz1, X, y0 + 2, oz1)
    with k.held():
        k.fill(X - 1, y0, oz1 + 1, X + 1, y0, oz1 + 1, DECK).fill(X - 1, y0 - 1, oz1 + 2, X + 1, y0 - 1, oz1 + 2, 'dark_oak_stairs[facing=north]').fill(X - 1, y0 - 2, oz1 + 3, X + 1, y0 - 2, oz1 + 3, 'dark_oak_stairs[facing=north]')
        k.set(X - 1, y0 + 1, oz1 + 1, 'spruce_fence').set(X + 1, y0 + 1, oz1 + 1, 'spruce_fence').set(X + 1, y0 + 2, oz1 + 1, 'lantern')
        for i, (x, z) in enumerate(((X - 4, Z - 2), (X + 3, Z + 1), (X - 1, Z + 4), (X + 4, Z + 4), (X - 5, Z + 2))):
            k.fill(x, y0 - 3 - i % 3, z, x, y0 - 2, z, ('iron_chain[axis=y]', 'end_rod[facing=down]')[i % 2])
    k.fill(ox0 + 1, y0 + 1, oz1 - 1, ox0 + 1, y0 + 1, oz1 - 2, 'dark_oak_planks').set(ox0 + 1, y0 + 2, oz1 - 1, 'lantern').set(ox0 + 2, y0 + 1, oz1 - 2, 'dark_oak_stairs[facing=east]')
    k.fill(ox1 - 1, y0 + 1, oz0 + 1, ox1 - 1, y0 + 3, oz0 + 3, 'bookshelf').set(ox1 - 1, y0 + 1, oz0 + 4, 'cartography_table').set(ox0 + 1, y0 + 1, oz0 + 1, 'furnace[facing=south]').set(ox0 + 2, y0 + 1, oz0 + 1, 'barrel[facing=up]').set(ox0 + 2, y0 + 2, oz0 + 1, 'decorated_pot')
    k.loot(ox1 - 1, y0 + 1, oz1 - 1, 'west', kind='chest')
    k.note(X + 2, y0 + 1, oz0 + 1, 'The Office', 'This office stood in the yard until the ninth day. It was put up with two thousand iron nails.\nIt went up again with all of them.',
           'We cut a hatch from above because there was work on the desk. The front door still opens. Do not use the front door.', facing='south')

    # The sand: ridges on the ground from pole to pole, a skirt of spikes round each foot and tufts on the iron.
    W, E = X - 13, X + 13
    sea = [(x, z) for x in range(66) for z in range(60) if not k.empty(x, 0, z) and k.empty(x, 1, z) and k.empty(x, 2, z)]
    inside = lambda x, z: X - 9 <= x <= X + 9 and 7 <= z <= 51  # noqa: E731
    filings(k, ((W, Z), (E, Z)), sea, lambda x, z: not inside(x, z) and not (abs(x - X) < 4 and z > 48) and k.get(x, 0, z) in ('lode_sand', 'lode_rock', 'null_chalk', 'calcite'), step=15)
    for cx, out in ((W, -1), (E, 1)):
        for a in range(-150, 151, 15):
            q = math.radians(a) if out > 0 else math.radians(180 - a)
            dx, dz = math.cos(q), math.sin(q)
            m = 5.2 / max(abs(dx), abs(dz))
            x, z = cx + dx * m, Z + dz * m
            if abs(x - X) < 9.6:
                continue
            for lift in (1, 4, 7):
                if r.random() < (0.95 if lift == 1 else 0.7):
                    far = r.uniform(2.5, 5.5) * (1 if lift < 7 else 0.6)
                    y = lift + r.uniform(-1, 1)
                    limb(k, [(x - dx, y, z - dz), (x + dx * far * 0.6, y + far * 0.1, z + dz * far * 0.6), (x + dx * far, y + far * 0.45, z + dz * far)], 1.25 if lift == 1 else 0.95, 0.35, SAND, soft=True)
    k.fill(X + 9, 3, 22, X + 9, 4, 23, SAND).set(X - 7, 1, 39, 'barrel[facing=up]').set(X - 7, 2, 39, 'decorated_pot')
    unpit(k, 0, 0, 65, 59, SAND)
    return k.close()


# 3. The Float Yard

class Climb:
    """A line that runs round a middle and rises as it goes. s is how far along it a spot is, u how far out from it."""

    def __init__(self, k, cx, cz, r, start, top=0.5, foot=10, ease=26):
        self.k, self.cx, self.cz, self.r, self.start = k, cx, cz, r, math.radians(start)
        self.rise, h = [], 0.0
        for i in range(1600):
            t = max(0.0, min(1.0, (i / 10 - foot) / ease))
            self.rise.append(h)
            h += top * t * t * (3 - 2 * t) / 10

    def h(self, s):
        """The height of the line, in half blocks."""
        return round(self.rise[max(0, min(1599, int(s * 10)))] * 2) / 2 if s > 0 else 0.0

    def at(self, s, u=0.0):
        a = self.start + s / self.r
        return round(self.cx + (self.r + u) * math.cos(a)), round(self.cz + (self.r + u) * math.sin(a))

    def spot(self, x, z, before=18):
        around = TAU * self.r
        s = self.r * ((math.atan2(z - self.cz, x - self.cx) - self.start) % TAU)
        return (s - around if s > around - before else s), math.hypot(x - self.cx, z - self.cz) - self.r

    def put(self, s, u, block, v=0):
        """A thing on the floor of a wagon, v above it."""
        x, z = self.at(s, u)
        s1, _ = self.spot(x, z)
        y = int(self.h(s1)) + 4 + v
        self.k.set(x, y, z, block)
        return x, y, z

    def facing(self, s, way):
        """The compass word for on, back, out or in at a spot on the line."""
        a = math.degrees(self.start + s / self.r) + {'out': 0, 'on': 90, 'in': 180, 'back': 270}[way]
        return ('east', 'south', 'west', 'north')[round(a / 90) % 4]


TRAIN = ((0, 11, 'van'), (14, 26, 'coach'), (29, 40, 'box'), (43, 53, 'flat'), (56, 64, 'tender'), (64, 97, 'loco'))
FORTYONE = ('#..#..#', '#..#.##', '####..#', '...#..#', '...#.###')


def wagon(kind, s, s0, s1, u, half):
    """What stands in one column of the train: height over the rails to block. The floor is 3."""
    a, out = abs(u), {}
    wall, last = 2.5 <= a < 3.5, a < 3.5
    end = s - s0 < 1 or s1 - s <= 1
    t = s - s0
    if kind == 'loco':
        return loco(t, u, half)
    if not last:
        return {8: 'deepslate_tile_slab[type=bottom]'} if a < 4.3 and kind in ('van', 'coach', 'box') else out
    out[3] = DECK if kind != 'tender' else 'polished_blackstone'
    if a < 2.5:
        out[2] = 'polished_deepslate'
    if kind in ('van', 'coach', 'box'):
        porch = kind == 'van' and t < 3
        for v in range(4, 9):
            out[v] = 'air'
        out[9 if a < 2 else 8] = {'deepslate_tiles': 4, 'polished_deepslate': 1}
        skin = {'van': {'red_terracotta': 5, 'mangrove_planks': 3}, 'coach': {'white_terracotta': 4, 'birch_planks': 2}, 'box': {'spruce_planks': 5, 'stripped_spruce_wood': 1}}[kind]
        if porch:
            if wall and not (u < 0 and 0.8 < t < 2.4):
                out[4] = 'dark_oak_fence'
                if t < 1:
                    out.update({v: 'dark_oak_fence' for v in range(5, 8)})
            elif t < 1:
                out[4] = 'dark_oak_fence'
        elif wall or t < 4 and kind == 'van' or end:
            for v in range(4, 9 if a < 2 else 8):
                out[v] = skin
            if kind == 'coach' and wall:
                out[4] = 'red_terracotta'
            if kind == 'box' and (int(t) % 4 == 0 or end):
                out.update({v: 'dark_oak_planks' for v in range(4, 8)})
            if wall and not end and (kind == 'coach' and int(t) % 3 or kind == 'van' and 6 <= t < 9):
                out[5] = out[6] = 'glass_pane'
            if a < 1.3 and (end or t < 4):
                out.update({v: 'air' for v in range(4, 8)})
            if kind == 'box' and u > 0 and wall and 4 <= t < 8:
                out.update({v: 'air' for v in range(4, 8)})
        if kind == 'van' and 5 <= t < 9 and a < 2.4:
            rim = a >= 1.4 or t < 6 or t >= 8
            out[9] = 'air' if not rim else skin
            out[10] = 'glass' if rim else 'air'
            out[11] = {'deepslate_tiles': 4, 'polished_deepslate': 1}
    elif kind == 'flat':
        for v in range(4, 9):
            out[v] = 'air'
        if wall and (u > 0 or t < 2 or t > 8.4):
            out[4] = 'dark_oak_fence'
    elif kind == 'tender':
        for v in range(4, 10):
            out[v] = 'air'
        if wall or end and a >= 1.3:
            out.update({v: 'polished_blackstone_bricks' if v < 8 else 'red_concrete' for v in range(3, 9)})
        elif 1 < t < s1 - s0 - 1.5:
            heap = 4 + (1.5 < t < 7) + (2.5 < t < 6 and a > 1.3)
            out.update({v: {'coal_block': 5, 'black_concrete': 1} for v in range(4, heap)})
        if wall and u > 0 and 0.5 < t < 8:
            i = int(t - 0.5)
            for v in range(5):
                i7 = 6 - i
                if 0 <= i7 < len(FORTYONE[v]) and FORTYONE[v][i7] == '#':
                    out[8 - v] = 'white_concrete'
    if half and a < 2.5 and out.get(4) == 'air':
        out[4] = 'dark_oak_slab[type=bottom]' if kind != 'tender' else 'polished_blackstone_slab[type=bottom]'
    return out


def loco(t, u, half):
    """The engine: a cab, a boiler with its dome and chimney and a deck in front of the lamp. A walk goes along its outer side."""
    a, out = abs(u), {}
    step = 'polished_blackstone_slab[type=bottom]'
    walk = 2.5 <= u < 5.3 and t > 4.6 or 2.5 <= -u < 4.5 and t >= 8
    if t < 8:
        if a >= 3.5 and not walk:
            return {10: 'red_concrete'} if a < 4.4 else out
        if a < 3.5:
            out[2] = out[3] = 'polished_blackstone'
            for v in range(4, 10):
                out[v] = 'air'
            if a >= 2.5:
                out.update({v: 'polished_blackstone_bricks' for v in range(4, 10)})
                out[3] = 'red_concrete'
                if 1.6 <= t < 4.4:
                    out[6] = out[7] = 'air' if u > 0 else 'glass_pane'
                if u > 0 and 4.6 < t < 7:
                    out[4] = out[5] = out[6] = 'air'
            if t >= 7:
                out.update({v: 'polished_blackstone_bricks' for v in range(4, 10)})
                if 1.4 < a < 2.5:
                    out[7] = 'glass'
        if a < 4.4:
            out[10] = 'red_concrete' if a >= 3.5 or t < 1 else 'polished_blackstone'
        if half and a < 2.5 and t < 7:
            out[4] = step
    elif t < 24.5:
        if a < 2.5:
            out[3] = 'polished_blackstone'
        for v in range(4, 11):
            d = math.hypot(u, v - 6.7)
            if d < 2.75:
                out[v] = 'polished_blackstone_bricks' if t > 20 else 'gold_block' if int(t) in (11, 15, 19) and d > 1.7 else 'black_concrete' if d > 1.7 else 'coal_block'
        dome, stack = math.hypot(t - 13.5, u), math.hypot(t - 21.5, u)
        for v in range(9, 12):
            if dome < 1.9 - max(0, v - 10) * 0.9:
                out[v] = 'waxed_copper_block' if v < 11 else 'gold_block'
        for v in range(9, 15):
            if stack < (1.2 if v < 13 else 1.9):
                out[v] = ('polished_blackstone' if v < 13 else 'red_concrete') if stack > 0.7 or v < 13 else SAND
    elif t < 29 and a < 5.3:
        # The deck in front of the lamp.
        out[3] = 'red_concrete'
        for v in range(4, 8):
            out[v] = 'air'
        if half:
            out[4] = step
        if t >= 28 or a >= 4.5 and not (u < 0 and 26 <= t < 28):
            out[5 if half else 4] = 'iron_bars'
        if t < 25.5 and a < 2.75:
            for v in range(4, 10):
                if math.hypot(u, v - 6.7) < 2.75:
                    out[v] = 'polished_blackstone' if math.hypot(u, v - 6.7) > 1.2 else 'sea_lantern'
    if walk and t < 24.5:
        out[3] = 'red_concrete' if a >= 3.5 else 'polished_blackstone'
        for v in range(4, 7):
            if out.get(v) is None:
                out[v] = 'air'
        if half and out[4] == 'air':
            out[4] = step
        if u >= 4.5 or -u >= 3.5:
            out[5 if half else 4] = 'iron_bars'
    if 28 <= t < 32.5:
        for v in range(0, 4):
            if a <= 4.4 - (t - 28) * 0.95 and t - 28 <= 4.2 - v * 1.1:
                out[v] = 'red_concrete' if int(a + 0.5) % 2 else 'iron_block'
    return out


def float_yard(c):
    k = Stopped(c.build('truenorth_float_yard', (66, 60, 66), 'the float yard, where they tried what would lift. Lift 41 was the goods train. It went up round the coil with its track behind it and has been '
                        'standing on nothing ever since, with the guard\'s van still at the platform'), grain=(2.4, 1.6))
    X, Z, r = 33, 33, random.Random(77)
    k.ground({CHALK: 3, 'calcite': 1}, reach=lambda x, z: math.hypot(x - X, z - Z) / 12.5, edge=3)
    k.ground(GROUND, reach=lambda x, z: math.hypot(x - X, z - Z) / 32.5, edge=6)
    line = Climb(k, X, Z, 19, 72)
    with k.held():
        for x in range(66):
            for z in range(66):
                s, u = line.spot(x, z)
                a = abs(u)
                if a > 5.4 or s < -17 or s > 101:
                    continue
                q = line.h(s)
                y, half = int(q), q % 1 > 0
                torn = s > 96 and r.random() < (s - 96) / 6
                # The line: rails and sleepers, on stones as long as there is ground under it.
                if a < 4.4 and not torn:
                    lay = 'smooth_stone_slab' if 2.5 <= a < 3.5 else 'dark_oak_slab' if int(s) % 3 == 0 else None
                    if y == 0 and not half:
                        k.set(x, 0, z, 'smooth_stone' if 2.5 <= a < 3.5 else 'dark_oak_planks' if int(s) % 3 == 0 else {'gravel': 3, ROCK: 2})
                    elif lay:
                        k.set(x, y + (1 if half else 0), z, lay + ('[type=bottom]' if half else '[type=top]'))
                for s0, s1, kind in TRAIN:
                    if s0 <= s < s1:
                        for v, block in wagon(kind, s, s0, s1, u, half).items():
                            k.set(x, y + v, z, block)
                    elif s1 <= s < s1 + 3 and kind not in ('tender', 'loco'):
                        # The planks between two wagons, with a chain either side.
                        if a < 1.5:
                            k.set(x, y + 3, z, 'spruce_planks')
                            if half:
                                k.set(x, y + 4, z, 'spruce_slab[type=bottom]')
                        elif a < 2.5:
                            k.set(x, y + 3, z, 'spruce_slab[type=top]').set(x, y + 4, z, 'dark_oak_fence')
                if 0 < s < 92 and 2.5 <= a < 3.5:
                    small = min(abs(s - w) for w in (2.6, 5, 8.2, 16.5, 19, 23.4, 31.4, 34, 37.6, 45.2, 47.8, 51, 57.8, 60.4))
                    big = min(abs(s - w) for w in (69, 74.4, 79.8))
                    lead = abs(s - 85.6)
                    for v in range(1, 6):
                        if math.hypot(small, v - 1.4) < 1.35 or math.hypot(lead, v - 1.7) < 1.6:
                            k.set(x, y + v, z, 'polished_deepslate' if v > 1 or small > 0.5 else 'iron_block')
                        if v < 5 and 0.4 <= math.hypot(big, v - 2.2) < 2.5:
                            k.set(x, y + v, z, 'red_concrete' if math.hypot(big, v - 2.2) > 1.5 or big < 0.6 or abs(v - 2.2) < 0.6 else 'polished_blackstone')
        return yard_life(k, line, X, Z, r)


def yard_life(k, line, X, Z, r):
    """The platform, the coil it went up round, what was in the wagons and the hut where somebody is still counting."""
    top = int(line.h(91)) + 3
    # The coil: copper wound round a core of lodestone. Inside the core is the way down.
    k.disc(X, 0, Z, 9.4, 'polished_deepslate').disc(X, 0, Z, 8.4, 'deepslate_tiles').disc(X, 1, Z, 4.4, 'polished_deepslate').disc(X, 2, Z, 3.8, 'polished_deepslate')
    for y in range(1, top + 1):
        k.disc(X, y, Z, 3.3, 'iron_block' if y % 7 == 3 else 'lodestone' if y % 7 in (2, 4) else {ROCK: 4, 'polished_deepslate': 2}, inner=1.5)
    turns = 6.5
    pts = [(X + 6.6 * math.cos(TAU * turns * i / 170 + 2.0), 2.2 + (top - 7) * i / 170, Z + 6.6 * math.sin(TAU * turns * i / 170 + 2.0)) for i in range(171)]
    limb(k, pts, 1.05, 1.05, {'waxed_copper_block': 5, 'waxed_cut_copper': 1})
    for deg in (20, 110, 200, 290):
        q = math.radians(deg)
        for y in range(6, top - 5, 7):
            limb(k, [(X + 3 * math.cos(q), y, Z + 3 * math.sin(q)), (X + 6 * math.cos(q), y, Z + 6 * math.sin(q))], 0.5, 0.5, 'polished_deepslate', soft=True)
        x, z = round(X + 8.4 * math.cos(q + 0.6)), round(Z + 8.4 * math.sin(q + 0.6))
        k.fill(x, 1, z, x, 2, z, 'polished_deepslate').set(x, 3, z, 'lantern')
    k.disc(X, top, Z, 5.35, DECK).fill(X - 1, top, Z - 1, X + 1, top, Z + 1, 'polished_deepslate')
    for x, z in cells_round(X, Z, 5):
        k.set(x, top + 1, z, 'dark_oak_fence')
    for x in range(-1, 2):
        for z in range(-1, 2):
            k.air(X + x, 1, Z + z, X + x, top - 1, Z + z)
    k.fill(X, 4, Z - 1, X, top, Z - 1, 'ladder[facing=south]').set(X, top + 1, Z - 1, 'air')
    k.fill(X - 1, 1, Z + 2, X + 1, 3, Z + 4, 'air').fill(X - 1, 0, Z + 2, X + 1, 0, Z + 9, 'polished_deepslate')
    for y in range(8, top, 8):
        k.set(X, y, Z + 2, 'waxed_copper_bulb[lit=true]')
    # The way off that the yard put up for the driver.
    ax, az = line.at(91.2, -4.2)
    n = math.hypot(ax - X, az - Z)
    dx, dz = (ax - X) / n, (az - Z) / n
    for i in range(0, int((n - 4.4) * 2) + 1):
        d = 4.6 + i / 2
        for w in (-1.0, -0.5, 0, 0.5, 1.0):
            x, z = X + dx * d - dz * w, Z + dz * d + dx * w
            k.set(x, top, z, 'spruce_planks').air(x, top + 1, z, x, top + 3, z)
    for i in range(0, int((n - 6.5) * 2) + 1):
        d = 6 + i / 2
        for w in (-1.9, 1.9):
            x, z = X + dx * d - dz * w, Z + dz * d + dx * w
            if k.get(x, top, z) != 'spruce_planks':
                k.set(x, top, z, 'spruce_slab[type=top]').set(x, top + 1, z, 'spruce_fence')

    # The platform runs along the inside, with its name over the roof of the van.
    for x in range(66):
        for z in range(66):
            s, u = line.spot(x, z)
            if not -9.8 <= u < -3.6 or not -12 <= s < 18:
                continue
            if s < -8:
                h = (s + 12) / 4 * 2
                k.fill(x, 0, z, x, int(h), z, 'stone_bricks')
                if h % 1 >= 0.5:
                    k.set(x, int(h) + 1, z, 'stone_brick_slab[type=bottom]')
                continue
            if s >= 14 and s > 24 + u * 1.2:
                continue
            k.fill(x, 0, z, x, 1, z, 'stone_bricks').set(x, 2, z, 'white_concrete' if u > -4.6 else {'polished_andesite': 4, 'andesite': 1})
            if -4.6 < u < -3.6 and 0.5 < s < 2.6:
                k.set(x, 3, z, 'stone_brick_slab[type=bottom]')
            if -9.4 < u < -5.2 and s < 13:
                k.set(x, 8, z, 'waxed_weathered_cut_copper')
                if u > -6.2 or u < -8.4:
                    k.set(x, 7, z, 'dark_oak_trapdoor[half=top,open=true,facing=%s]' % line.facing(s, 'out' if u < -8 else 'in'))
    for s in (-7, -2, 3, 8, 12):
        x, z = line.at(s, -7.4)
        k.fill(x, 3, z, x, 7, z, 'waxed_weathered_copper' if s % 2 else 'waxed_oxidized_copper').set(x, 3, z, 'polished_deepslate')
        x, z = line.at(s + 1.6, -7.4)
        k.set(x, 8, z, 'waxed_weathered_cut_copper').set(x, 7, z, 'lantern[hanging=true]')
    dots = []
    for ch in 'LIFT':
        rows = LETTERS[ch].split() if ch != ' ' else ['.'] * 5
        dots += [[row[i] == '#' for row in rows] for i in range(len(rows[0]))] + [[False] * 5]
    for x in range(66):
        for z in range(66):
            s, u = line.spot(x, z)
            i = len(dots) - 2 - int((s + 7.6) / 1.62) if s > -7.6 else -1
            if -7.9 <= u < -6.9 and 0 <= i < len(dots):
                for j in range(5):
                    if dots[i][j]:
                        k.set(x, 13 - j, z, 'white_concrete')
    for s, block, over in ((-5, 'barrel[facing=up]', 'barrel[facing=up]'), (-4, 'barrel[facing=up]', None), (5, 'spruce_stairs[facing=%s]' % line.facing(5, 'in'), None), (6, 'spruce_stairs[facing=%s]' % line.facing(6, 'in'), None), (10, 'hay_block[axis=y]', 'lantern')):
        x, z = line.at(s, -8.7)
        k.set(x, 3, z, block)
        if over:
            k.set(x, 4, z, over)

    # In the wagons.
    f = line.facing
    line.put(4.6, -2, 'smoker[facing=%s,lit=true]' % f(4.6, 'out')), line.put(4.6, -2, 'iron_chain[axis=y]', 1), line.put(4.6, -2, 'iron_chain[axis=y]', 2), line.put(4.6, -2, 'iron_chain[axis=y]', 3)
    line.put(7, 2, 'dark_oak_planks'), line.put(7, 2, 'candle[candles=3,lit=true]', 1), line.put(8.2, 2, 'dark_oak_stairs[facing=%s]' % f(8, 'on')), line.put(8.4, -2, 'barrel[facing=up]'), line.put(8.4, -2, 'decorated_pot', 1)
    for s in (15.6, 18.6, 21.6, 24.4):
        for u in (-2, 2):
            line.put(s, u, 'red_wool'), line.put(s, u, 'birch_trapdoor[half=top,open=false]', 3)
            if s < 24:
                line.put(s + 1.5, u, 'dark_oak_fence'), line.put(s + 1.5, u, 'dark_oak_pressure_plate', 1)
        line.put(s, 0, 'lantern[hanging=true]', 4)
    for s, u, v in ((30.6, -2, 3), (31.4, -1, 3), (33.2, 2, 3), (34.4, 1, 3), (36, -2, 3), (37.2, -1, 3), (38.4, 2, 3)):
        line.put(s, u, 'barrel[facing=down]' if s % 2 > 1 else 'spruce_wood[axis=x]', v), line.put(s, u, 'barrel[facing=up]', v + 1)
        for j in range(v):
            line.put(s, u, 'iron_chain[axis=y]', j)
    bx, bz = line.at(48, -2.1)
    by = int(line.h(48)) + 5.6
    k.ball(bx, by, bz, 2.3, {'lodestone': 2, ROCK: 3})
    for dx, dy, dz, way in ((3, 0, 0, 'east'), (0, 3, 0, 'up'), (0, 1, 3, 'south'), (1, 3, 1, 'up'), (-1, 3, 0, 'up'), (3, 1, 1, 'east')):
        if k.empty(bx + dx, by + dy, bz + dz):
            k.set(bx + dx, by + dy, bz + dz, 'lightning_rod[facing=%s]' % way)
    line.put(70, 0, 'blast_furnace[facing=%s,lit=true]' % f(70, 'back')), line.put(70, -1, 'polished_blackstone'), line.put(70, 1, 'polished_blackstone'), line.put(70, -1, 'lever[face=floor,facing=north]', 1), line.put(70, 1, 'lever[face=floor,facing=east]', 1)
    line.put(67, 2, 'dark_oak_stairs[facing=%s]' % f(67, 'out')), line.put(70, 0, 'waxed_copper_bulb[lit=true]', 1)
    x, y, z = line.put(67.4, -2, 'air')
    k.loot(x, y, z, f(67.4, 'out'), kind='barrel')
    x, y, z = line.put(69, -2, 'air')
    k.note(x, y, z, 'Lift 41', 'Lift 41 is the goods train. The coil was meant to take the weight off it for one minute so that we could read the springs.\nThe driver was told to stay in the cab and touch nothing.',
           'He touched nothing. You can see from the levers that he touched nothing.\nThe guard got off at the platform because his van never left it. He thinks about that.', facing=f(69, 'out'))
    x, y, z = line.put(68.6, 0.6, 'air')
    k.stand(x, y, z, yaw=(math.degrees(line.start + 68.6 / line.r)) % 360, look='driftplate')
    x, y, z = line.put(90.6, 3, 'air')
    k.loot(x, y, z, f(90.6, 'in'), kind='chest')
    line.put(91, 1.5, 'barrel[facing=up]'), line.put(91, 1.5, 'lantern', 1)

    # Black smoke. It is sand and it is on its way to the coil as well.
    x, z = line.at(85.5, 0)
    y = int(line.h(85.5)) + 15
    for i, (s, u, up, big) in enumerate(((85, 0, 1.6, 1.7), (82, -0.4, 4.0, 2.3), (77.5, -1, 6.2, 2.9), (72, -2, 7.6, 3.3), (66, -3.4, 8.2, 3.3), (60, -5, 7.8, 2.8), (55, -6.4, 7.0, 2.0), (51.5, -7.5, 6.2, 1.2))):
        px, pz = line.at(s, u)
        k.ball(px, y + up, pz, big, {SAND: 6, ROCK: 1}, squash=1.15, rough=0.5)
    # Stones, sleepers and crates that went up with it and the peaks of sand that reach for it.
    for _ in range(70):
        s, u = r.uniform(26, 95), r.uniform(-4, 4)
        x, z = line.at(s, u)
        y = int(line.h(s)) - r.randint(1, 5)
        if y > 2 and k.empty(x, y, z) and k.empty(x, y + 1, z):
            k.set(x, y, z, r.choice((ROCK, 'cobblestone', 'andesite', 'dark_oak_slab[type=bottom]', SAND)))
    for x, y, z, n in ((14, 21, 22, 1), (50, 24, 17, 1), (9, 26, 38, 1), (24, 32, 40, 1), (47, 15, 44, 1), (55, 21, 50, 1), (20, 9, 24, 1), (43, 34, 45, 1), (26, 20, 56, 1), (44, 9, 30, 0), (12, 15, 48, 0), (38, 29, 50, 0)):
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                for q in range(-n, n + 1):
                    edge = sum(abs(v) == n for v in (i, j, q)) >= 2
                    k.soft(x + i, y + j, z + q, ('dark_oak_planks' if edge else 'spruce_planks') if n else 'barrel[facing=up]')
        for j in range(1, 3 + (x + z) % 3):
            k.soft(x, y - n - j, z, 'iron_chain[axis=y]')
    for s in range(47, 90, 4):
        for u in (-r.uniform(2.5, 4.5), r.uniform(4, 8.5)):
            x, z = line.at(s + r.uniform(-1.5, 1.5), u)
            h = (4 + (s - 46) * 0.26) * r.uniform(0.75, 1.1)
            to = line.at(s + 3, 0)
            thorn(k, x, z, h, min(2.6, 1.2 + h * 0.12), to, 0.2)
    return counting_hut(k, line, X, Z, r)


def counting_hut(k, line, X, Z, r):
    """Under the nose of the engine: one room, a big window in its roof and a count that has not stopped."""
    x0, x1, z0, z1 = 53, 61, 28, 36
    k.fill(x0, 0, z0, x1, 0, z1, DECK)
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            inside = x0 <= x <= x1 and z0 <= z <= z1
            edge = inside and (x in (x0, x1) or z in (z0, z1))
            corner = x in (x0, x1) and z in (z0, z1)
            for y in range(1, 6):
                if inside:
                    k.set(x, y, z, 'stripped_dark_oak_log[axis=y]' if corner else ('stone_bricks' if y == 1 else {'white_terracotta': 4, 'birch_planks': 1}) if edge else 'air')
            step = min(x - x0 + 1, x1 + 1 - x, z - z0 + 1, z1 + 1 - z)
            k.set(x, 5 + step, z, 'waxed_weathered_cut_copper_slab[type=top]' if step == 0 else 'waxed_weathered_cut_copper' if step == 1 or x - x0 == z - z0 or x - x0 == z1 - z else 'glass')
            if inside and step > 1:
                k.air(x, 6, z, x, 4 + step, z)
    k.air(x0, 1, 31, x0, 3, 33).set(x0 - 1, 0, 32, 'polished_andesite')
    for z in (30, 34):
        k.fill(x1, 2, z - 1, x1, 4, z, 'glass_pane')
    k.fill(56, 2, z1, 58, 4, z1, 'glass_pane').fill(56, 2, z0, 58, 4, z0, 'black_concrete')
    for x, y in ((56, 4), (57, 4), (58, 4), (56, 3), (57, 3)):
        k.set(x, y, z0 + 1, 'end_rod[facing=south]')
    k.fill(x1 - 1, 1, 30, x1 - 1, 1, 33, 'dark_oak_planks').set(x1 - 1, 2, 30, 'lantern').set(x1 - 1, 2, 33, 'candle[candles=4,lit=true]').set(x1 - 2, 1, 32, 'dark_oak_stairs[facing=west]')
    k.bed(x0 + 2, 1, z1 - 1, 'west', 'light_gray').set(x0 + 5, 1, z1 - 1, 'smoker[facing=north,lit=true]').set(x0 + 6, 1, z1 - 1, 'barrel[facing=up]').set(x0 + 6, 2, z1 - 1, 'decorated_pot')
    k.fill(x0 + 1, 1, z0 + 1, x0 + 1, 3, z0 + 1, 'bookshelf')
    k.note(x1 - 1, 2, 31, 'Lift Count', 'Lift 1 to 40 went up and came down on the count. Lift 41 went up. The count carried on without it.',
           'We kept saying the number out loud for the sake of the log. Somewhere past 600 it came down once and rang and went up again.', facing='west')
    k.path([(52, 32), (45, 33)], 3, {'gravel': 1, ROCK: 3, 'cobblestone': 1}).zone('post', 50, 1, 32, 50, 1, 32)
    unpit(k, 0, 0, 65, 65, SAND)
    return k.close()


# 4. The Pole

class Rib:
    """One line of the field: out of the top of the needle, over and down to the ground forty five blocks away. mid(y) makes it an axis that a stair can go round."""
    BEND = ((3, 50), (16, 64), (46, 58), (45, -1))

    def __init__(self, c, deg):
        self.c, self.a = c, math.radians(deg)
        self.line = []
        for i in range(61):
            t = i / 60
            w = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            self.line.append((sum(w[j] * self.BEND[j][0] for j in range(4)), sum(w[j] * self.BEND[j][1] for j in range(4))))

    def at(self, r, y):
        return self.c + r * math.cos(self.a), y, self.c + r * math.sin(self.a)

    def points(self, step=3):
        return [self.at(*p) for p in self.line[::step]]

    def mid(self, y):
        for (r0, y0), (r1, y1) in zip(self.line[::-1], self.line[-2::-1]):
            if y0 <= y <= y1:
                r = r0 + (r1 - r0) * (y - y0) / ((y1 - y0) or 1)
                break
        else:
            r = self.line[-1][0]
        x, _, z = self.at(r, 0)
        return x, z


N = ('#...#', '##..#', '#.#.#', '#..##', '#...#')


def the_pole(c):
    k = Stopped(c.build('truenorth_the_pole', (105, 72, 105), 'the pole. One surveyor stood still in the middle of his own compass and the iron came. The needle stands on its tip, the black sand goes out from '
                        'the top of it and down again all round like the bars of a cage, and the camp was moved so that every tent faces him'), grain=(2.6, 1.6))
    C, r = 52, random.Random(31)
    polar = lambda deg, far: (C + far * math.cos(math.radians(deg)), C + far * math.sin(math.radians(deg)))  # noqa: E731
    off = lambda deg, at: abs((deg - at + 180) % 360 - 180)  # noqa: E731
    k.ground({CHALK: 6, 'calcite': 1}, reach=lambda x, z: math.hypot(x - C, z - C) / 46.0, edge=4)
    k.ground(GROUND, reach=lambda x, z: math.hypot(x - C, z - C) / 51.5, edge=6)

    # The sand lies in rays. Every one of them points at him.
    for x in range(105):
        for z in range(105):
            d, a = math.hypot(x - C, z - C), math.degrees(math.atan2(z - C, x - C)) % 360
            if 29.5 < d < 50 and not k.empty(x, 0, z):
                ray = abs((a + 4) % 8 - 4) * d * math.pi / 180
                if min(off(a, 90), off(a, 270)) * d * math.pi / 180 < 5.5:
                    k.set(x, 0, z, {'light_gray_concrete': 2, 'andesite': 3, 'polished_andesite': 2})
                elif ray < 0.62:
                    k.set(x, 0, z, SAND)
                    if d > 31.5:
                        k.set(x, 1, z, SAND)
                        if ray < 0.3 and r.random() < 0.12:
                            k.set(x, 2, z, SAND)

    # The floor: a compass that has an N on every side.
    INK = {'n': 'red_concrete', 'a': 'red_concrete', 'm': 'red_terracotta', 'b': 'red_terracotta', 'c': 'black_concrete', 'd': 'gray_concrete'}
    for x in range(C - 29, C + 30):
        for z in range(C - 29, C + 30):
            d, a = math.hypot(x - C, z - C), math.degrees(math.atan2(z - C, x - C)) % 360
            if d > 28.6:
                continue
            ink = rose(x - C, z - C, 18.4, 12.5)
            if d > 27.4:
                block = 'polished_deepslate'
            elif d > 25.6:
                block = 'black_concrete' if int(a / 5) % 2 else 'white_concrete'
            elif d > 24.7:
                block = 'black_concrete'
            elif ink:
                block = INK[ink]
            elif 18.2 < d < 19.2 or 12.4 < d < 13.2:
                block = 'gray_concrete' if d < 14 else 'red_concrete'
            else:
                block = {CHALK: 5, 'white_concrete': 2} if d > 13 else {'light_gray_concrete': 3, 'white_concrete': 2}
            k.set(x, 0, z, block)
    for ox, oz in ((0, -1), (0, 1), (1, 0), (-1, 0)):
        for j, row in enumerate(N):
            for i, dot in enumerate(row):
                if dot == '#':
                    k.set(C + ox * (24 - j) - oz * (i - 2), 0, C + oz * (24 - j) + ox * (i - 2), 'black_concrete')

    # The needle on its tip.
    k.fill(C - 1, 1, C - 1, C + 1, 1, C + 1, 'polished_deepslate').set(C, 2, C, 'iron_block')
    for x, z in ((C - 1, C), (C + 1, C), (C, C - 1), (C, C + 1)):
        k.set(x, 2, z, 'iron_block')
    for y in range(3, 68):
        w = 0.4 + 3.4 * ((y - 2) / 28) ** 0.95 if y <= 30 else 0.3 + 3.5 * (1 - (y - 30) / 37) ** 0.9
        for x in range(-4, 5):
            for z in range(-4, 5):
                if abs(x) + abs(z) <= w * 1.2 and max(abs(x), abs(z)) <= w:
                    lit = x < 0 or x == 0 and z < 0
                    k.set(C + x, y, C + z, ('red_concrete' if lit else 'red_terracotta') if y > 30 else 'white_concrete' if lit else 'light_gray_concrete')
    for y in (29, 30, 31):
        k.disc(C, y, C, 4.6 if y == 30 else 4.0, 'waxed_copper_block' if y == 30 else 'gold_block')

    ribs = [Rib(C, 180 + 36 * i) for i in range(10)]
    for i, rib in enumerate(ribs):
        limb(k, rib.points(), 1.2, 2.3 if i == 0 else 3.0, {SAND: 6, ROCK: 3, SLATE: 1})
        # Filings stand up on the outside of every line.
        for j in range(12, 57, 3 if i else 9):
            (r0, y0), (r1, y1) = rib.line[j - 1], rib.line[j + 1]
            n = math.hypot(r1 - r0, y1 - y0)
            out, up = (y0 - y1) / n, (r1 - r0) / n
            far, lean = r.uniform(3.4, 6.5) * (0.5 + j / 110), r.uniform(-2.6, 2.6)
            px, py, pz = rib.at(*rib.line[j])
            qx, qy, qz = rib.at(rib.line[j][0] + out * far, rib.line[j][1] + up * far)
            limb(k, [(px, py, pz), (qx - lean * math.sin(rib.a), min(70, qy), qz + lean * math.cos(rib.a))], 1.0, 0.3, SAND, soft=True)
        if i:
            x, _, z = rib.at(45, 0)
            k.mound(x, z, 6, 4, GROUND)
            for a in range(4):
                q = r.uniform(0, 360)
                thorn(k, x + 5 * math.cos(q), z + 5 * math.sin(q), r.uniform(4, 9), 1.5, (C, C), 0.3)

    # A crown of eight thorns round the floor. They lean in and stop short of it.
    for i in range(10):
        deg = 18 + 36 * i
        if deg in (90, 270, 342):
            continue
        tall = r.uniform(0.9, 1.15)
        pts = [(*polar(deg, far)[:1], y * tall, polar(deg, far)[1]) for far, y in ((32.5, 0), (34.6, 8), (34.0, 15), (31.6, 21), (28.4, 26))]
        limb(k, pts, 2.5, 0.3, {SAND: 6, ROCK: 3})
        x, z = polar(deg, 34)
        k.mound(x, z, 4.4, 3, GROUND)
    return pole_life(k, C, r, polar, ribs)


def camp_tent(k, polar, deg, far, one, two):
    """A ridge tent whose open end looks at him, whatever side of him it is on. Returns the way from its middle to a place in it, out and across."""
    x, z = polar(deg, far)

    def part(u, y, v):
        if y == 0:
            return DECK if abs(v) <= 3.4 else None
        w = 4.0 * (1 - (y - 1) / 5.4)
        if abs(v) > w + 0.35:
            return None
        cloth = one if int((u + 4.5) / 1.8) % 2 else two
        if abs(v) > w - 0.8 or u > 3.1 or y > 5:
            return cloth
        return 'air'

    at = turned(k, x, z, deg, 4, 0, 6, part)
    for u in (-3.6, 3.8):
        px, pz = at(u, 0)
        k.set(px, 6, pz, 'dark_oak_fence').set(px, 7, pz, 'dark_oak_fence')
    return at


def pole_life(k, C, r, polar, ribs):
    """The camp round him, the hut on legs where they watched him and the way up a line of the field to its top."""
    CARD = ('east', 'south', 'west', 'north')
    with k.held():
        # A ring of lodestones hangs round the needle the way one hangs round him.
        for i in range(12):
            x, z = polar(15 + 30 * i, 9.5)
            y = 29 + (i % 3 == 1) - (i % 4 == 2)
            k.fill(round(x), y, round(z), round(x) + 1, y + 1, round(z) + 1, 'lodestone')
        for i in range(26):
            x, z = polar(r.uniform(0, 360), r.uniform(5, 13))
            y = r.randint(24, 46)
            if k.empty(x, y, z):
                k.set(x, y, z, r.choice((SAND, SAND, 'end_rod[facing=up]', 'end_rod[facing=down]', ROCK)))
    tents = {}
    for i, deg in enumerate((0, 36, 72, 108, 144, 216, 252, 288)):
        tents[deg] = at = camp_tent(k, polar, deg, 36.5, 'white_wool', 'red_wool' if i % 2 else 'light_gray_wool')
        way = CARD[round(deg / 90) % 4]
        for v in (-1.7, 1.7):
            x, z = at(-0.4, v)
            k.bed(x, 1, z, way, 'gray' if v < 0 else 'red')
        x, z = at(2.4, 0)
        k.set(x, 1, z, 'barrel[facing=up]').set(x, 2, z, 'lantern')
        x, z = at(-5.4, 0)
        k.set(x, 0, z, 'red_concrete')
    for i in range(10):
        deg = 36 * i
        x, z = polar(deg, 29.6)
        if i != 5:
            k.fill(x, 1, z, x, 2, z, 'polished_deepslate_wall').set(x, 3, z, 'lantern')
        x, z = polar(deg + 11, 30.2)
        k.fill(x, 1, z, x, 2, z, 'dark_oak_fence').set(x, 3, z, 'observer[facing=%s]' % CARD[round((deg + 11 + 180) / 90) % 4])
    x, z = tents[108](-1.5, 0)
    k.note(x, 1, z, 'Cot Plan', 'You may sleep with your head to him or with your feet to him. It makes no difference.\nEverybody wakes up with his face to him.',
           'The cots have been bolted down since Thursday. The bolts are all in on the one side.', facing='north')
    # The surveyors painted arrows so that nobody would walk into him in the dark.
    for way in (-1, 1):
        for d in range(31, 48):
            for w in range(-4, 5):
                if d < 36 and abs(w) <= d - 31 or d >= 36 and abs(w) <= 1:
                    k.set(C + w, 0, C + way * d, 'red_concrete')

    # The hut on legs. From its porch you look straight at him.
    x0, x1, z0, z1, f = 82, 90, 36, 44, 8
    for x in (x0 - 3, x0, x0 + 4, x1):
        for z in (z0, z0 + 4, z1):
            k.fill(x, 0, z, x, f - 1, z, 'stripped_dark_oak_log[axis=y]').air(x + 1, 1, z, x + 1, 3, z)
    for z in (z0, z0 + 4, z1):
        limb(k, [(x0 - 2, f - 4, z), (x0 + 2, f - 1, z)], 0.4, 0.4, 'dark_oak_wood', soft=True)
        limb(k, [(x1 - 1, f - 4, z), (x1 - 4, f - 1, z)], 0.4, 0.4, 'dark_oak_wood', soft=True)
    k.fill(x0 - 3, f, z0 - 1, x1 + 1, f, z1 + 1, 'spruce_planks').fill(x0 - 3, f - 1, z0, x1, f - 1, z0, 'dark_oak_planks').fill(x0 - 3, f - 1, z1, x1, f - 1, z1, 'dark_oak_planks')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge, corner = x in (x0, x1) or z in (z0, z1), x in (x0, x1) and z in (z0, z1)
            for y in range(f + 1, f + 6):
                k.set(x, y, z, 'stripped_dark_oak_log[axis=y]' if corner else ('dark_oak_planks' if y == f + 1 else {'spruce_planks': 5, 'stripped_spruce_wood': 1}) if edge and y < f + 5 else 'dark_oak_planks' if edge else 'air')
    k.hip(x0, z0, x1, z1, f + 6, 'deepslate_tile_stairs', over=1, stop=4, cap='deepslate_tiles')
    k.fill(x0, f + 2, z0 + 2, x0, f + 4, z1 - 2, 'glass_pane').fill(x0, f + 1, z1 - 2, x0, f + 3, z1 - 1, 'air')
    for z in (z0, z1):
        k.fill(x0 + 3, f + 2, z, x0 + 5, f + 3, z, 'glass_pane')
    k.rail([(x0 - 3, z1), (x0 - 3, z0 - 1), (x1 + 1, z0 - 1), (x1 + 1, z1 + 1), (x0 + 2, z1 + 1)], f + 1, 'dark_oak_fence')
    k.flight(x1, 1, z1 + 3, 'west', f, 2, 'spruce_stairs', under='spruce_planks', rail='dark_oak_fence', head=5)
    k.fill(x0 - 3, f, z1 + 1, x0, f, z1 + 3, 'spruce_planks').air(x0 - 2, f + 1, z1 + 1, x0, f + 3, z1 + 3).rail([(x0 - 3, z1), (x0 - 3, z1 + 3), (x0, z1 + 3)], f + 1, 'dark_oak_fence').fill(x0 - 3, 0, z1 + 3, x0 - 3, f - 1, z1 + 3, 'stripped_dark_oak_log[axis=y]')
    k.fill(x0 + 1, f + 1, z0 + 2, x0 + 1, f + 1, z0 + 5, 'dark_oak_planks').set(x0 + 1, f + 2, z0 + 2, 'lantern').set(x0 + 1, f + 2, z0 + 4, 'lightning_rod[facing=west]').set(x0 + 2, f + 1, z0 + 3, 'dark_oak_stairs[facing=east]')
    k.fill(x1 - 1, f + 1, z0 + 1, x1 - 1, f + 3, z0 + 3, 'bookshelf').set(x1 - 1, f + 1, z0 + 4, 'cartography_table').set(x1 - 1, f + 1, z0 + 5, 'smoker[facing=west,lit=true]').set(x1 - 1, f + 1, z0 + 6, 'barrel[facing=up]').set(x1 - 1, f + 2, z0 + 6, 'decorated_pot')
    k.fill(x0 + 1, f + 1, z0 + 1, x0 + 1, f + 4, z0 + 1, 'bookshelf').bed(x0 + 4, f + 1, z1 - 1, 'east', 'light_gray').set(x0 + 4, f + 5, z0 + 4, 'dark_oak_planks').set(x0 + 4, f + 4, z0 + 4, 'lantern[hanging=true]')
    for i in range(11):
        k.set(x0 + 2 + i % 4, f + 4 - i // 4, z0 + 1, 'end_rod[facing=south]') if i % 5 else None
    k.loot(x1 - 1, f + 1, z1 - 1, 'west', kind='chest')
    k.stand(x0 + 2, f + 1, z0 + 6, yaw=90, look='driftplate')
    k.note(x0 + 1, f + 2, z0 + 3, 'Watch Rota', 'First watch. He has not moved. Second watch. He has not moved.\nThird watch. The ground has moved. We wrote down which way.',
           'It is no good asking the instruments. We asked the instruments and they all pointed at him.', facing='east')

    # Up the line in the west: a stair round it, then a flight along its back and out over the top.
    rib = ribs[0]
    round_the(k, rib, 2.7, 5.0, 1, 42, 'dark_oak_slab', 8, turn=0.46, rail='dark_oak_fence')
    for y in range(6, 42, 7):
        x, z = rib.mid(y)
        k.set(x - 2, y, z, 'sea_lantern').set(x + 2, y + 3, z, 'sea_lantern')
    ax = round(rib.mid(42)[0])
    for x in range(ax - 1, ax + 4):
        for z in range(C - 6, C - 2):
            k.soft(x, 42, z, DECK)
    k.rail([(ax - 1, C - 6), (ax + 3, C - 6)], 43, 'dark_oak_fence')
    k.flight(ax + 4, 43, C - 5, 'east', 16, 2, 'dark_oak_stairs', under=None, rail='dark_oak_fence', head=4)
    for i in range(1, 16, 3):
        limb(k, [(ax + 4 + i, 42 + i, C - 3), (ax + 4 + i, 40 + i, C)], 0.5, 0.5, 'dark_oak_wood', soft=True)
    top, bx = 58, ax + 20
    k.fill(bx, top, C - 6, bx + 3, top, C + 2, DECK).fill(bx + 4, top, C - 2, C - 7, top, C + 2, DECK).air(bx, top + 1, C - 5, bx + 3, top + 3, C + 1).air(bx + 4, top + 1, C - 1, C - 7, top + 3, C + 1)
    k.rail([(bx, C - 3), (bx, C + 2), (C - 8, C + 2)], top + 1, 'dark_oak_fence').rail([(bx, C - 6), (bx + 3, C - 6), (bx + 3, C - 2), (C - 8, C - 2)], top + 1, 'dark_oak_fence')
    for x in range(C - 9, C + 10):
        for z in range(C - 9, C + 10):
            d = math.hypot(x - C, z - C)
            if d < 8.6:
                for y in range(top + 1, top + 5):
                    if not (abs(x - C) + abs(z - C) < 3):
                        k.set(x, y, z, 'air')
                if abs(x - C) + abs(z - C) > 1:
                    k.set(x, top, z, 'glass' if 3.4 < d < 6.6 and abs(x - C) > 1 and abs(z - C) > 1 else DECK)
                if d > 7.6 and not (x < C and abs(z - C) < 2):
                    k.set(x, top + 1, z, 'dark_oak_fence')
    for x, z in ((C - 5, C - 5), (C + 5, C - 5), (C - 5, C + 5), (C + 5, C + 5)):
        k.set(x, top, z, DECK).fill(x, top + 1, z, x, top + 2, z, 'dark_oak_fence').set(x, top + 3, z, 'lantern')
    k.fill(C + 5, top + 1, C - 2, C + 5, top + 1, C + 2, 'dark_oak_planks').set(C + 5, top + 2, C - 1, 'candle[candles=3,lit=true]').set(C + 5, top + 2, C + 2, 'lightning_rod[facing=down]')
    k.loot(C + 6, top + 1, C, 'west', kind='chest')
    k.note(C + 4, top + 1, C - 3, 'Last Entry', 'Surveyor Teague has not moved since the first day. We moved the camp round him. The tents face him and so do the cots.',
           'He asked us once what the arrows were for. Nobody told him.', facing='west')
    k.lair((C, 1, C + 6), (C, 1, C + 22))
    unpit(k, 0, 0, 104, 104, SAND)
    return k.close()


def draw(c):
    survey_hut(c)
    needle_works(c)
    float_yard(c)
    the_pole(c)
