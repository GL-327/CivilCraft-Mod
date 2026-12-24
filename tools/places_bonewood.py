"""The places of Bonewood (C6), where nobody can say whether it is a wood or somebody. A camp between two ribs with a tape measure as big as a house, a clamp on a knuckle, a pair
of antlers that nobody looked under, a cage with its door open, one tooth with a waiting list and a wishbone that is still being pulled. copy_040.py calls draw(c).

Old bone and bone bark with moss on them, amber wherever something is wet, dark oak and canvas for whatever was carried in and one loud colour to a place."""

import math

from joinery import cart
from places_forms import pixels
from places_kilnworld import Potter, capsule, finish, melt
from places_local import helix
from places_solids import unit

TAU = math.tau
OLD, BARK, NET, GRISTLE = 'cc:old_bone', 'cc:bone_bark', 'cc:cancellous', 'cc:cartilage'
HORN, MOSS = 'bone_block[axis=y]', 'pale_moss_block'
AMBER, GLOW = 'orange_stained_glass', 'shroomlight'
OAK, BEAM, PALE = 'dark_oak_planks', 'stripped_dark_oak_log[axis=y]', 'pale_oak_planks'
CANVAS, GREY, INK, IRON = 'white_wool', 'light_gray_wool', 'black_concrete', 'iron_block'
YELLOW, RED, WHITE = 'yellow_concrete', 'red_concrete', 'white_concrete'
GROUND = {MOSS: 8, BARK: 1, OLD: 1}


# what the places here are made of

def oval(x, y, cx, cy, a, b):
    """Where a point lies to an oval: how far outside its line and at what angle."""
    p = math.hypot((x - cx) / a, (y - cy) / b)
    if p < 0.05:
        return -min(a, b), 0
    return (p - 1) * math.hypot(x - cx, y - cy) / p, math.degrees(math.atan2((y - cy) / b, (x - cx) / a))


def rib(k, zc, cx, cy, a, b, t0, t1, r0, r1, flat=1.35, seed=0):
    """A rib that stands across the picture and bends over. t0 and t1 are the angles of its foot and its tip, r0 and r1 how thick it is there and flat how much wider than thick."""
    for x in range(int(cx - a - r0) - 1, int(cx + a + r0) + 2):
        for y in range(0, int(cy + b + r0) + 2):
            d, t = oval(x, y, cx, cy, a, b)
            if t < t0 - 90:
                t += 360
            if not t0 <= t <= t1:
                continue
            s = (t - t0) / (t1 - t0)
            r = r0 + (r1 - r0) * s ** 0.8
            r *= min(1, 0.35 + (t1 - t) / 9)
            if abs(d) > r:
                continue
            wide = r * flat * math.sqrt(max(0, 1 - (d / r) ** 2))
            for z in range(math.ceil(zc - wide), math.floor(zc + wide) + 1):
                old = 0.6 * math.sin(t * 0.21 + seed) + 0.4 * math.sin(t * 0.093 + z * 0.5 + seed)
                k.set(x, y, z, BARK if d < -r * 0.45 or s < 0.16 + 0.05 * old or old > 0.86 else MOSS if y < 9 and old > 0.4 else OLD)


def beards(k, x0, y0, z0, x1, y1, z1, chance=0.12, long=5):
    """Pale moss that hangs down from whatever bone there is in a box."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y1, y0, -1):
                if k.rng.random() < chance and str(k.get(x, y, z)).split(':')[-1] in ('old_bone', 'bone_bark', 'pale_moss_block') and k.empty(x, y - 1, z) and k.empty(x, y - 2, z):
                    n = k.rng.randint(2, long)
                    for i in range(1, n + 1):
                        if not k.empty(x, y - i, z) or y - i < 2:
                            break
                        k.set(x, y - i, z, 'pale_hanging_moss[tip=%s]' % str(i == n or not k.empty(x, y - i - 1, z)).lower())


def shoot(k, x, z, high, way, thick=0.6):
    """A young one, not yet higher than a house, that has begun to bend."""
    dx, dz = way
    last = None
    for i in range(high * 2 + 1):
        t = i / (high * 2)
        p = (x + dx * high * 0.55 * t ** 2.4, high * math.sin(t * 1.45), z + dz * high * 0.55 * t ** 2.4)
        if last:
            k.line(last, p, BARK if t < 0.3 else OLD, thick * (1 - t) + 0.1)
        last = p


def hung(k, x, y, z, chain=0, light='lantern[hanging=true]'):
    """A lamp under whatever is over a place, with so many links of chain."""
    while k.empty(x, y + 1, z) and y < k.size[1] - 1:
        y += 1
    for i in range(chain):
        k.set(x, y - i, z, 'iron_chain[axis=y]')
    return k.set(x, y - chain, z, light)


def tent(k, x0, z0, long, half, y, axis='z', open_at=1, cloth=CANVAS, stripe=GREY):
    """A ridge tent of canvas with its poles. x0, z0 is the middle of its first end."""
    for s in range(long):
        for u in range(-half, half + 1):
            h = half - abs(u)
            x, z = (x0 + u, z0 + s) if axis == 'z' else (x0 + s, z0 + u)
            for q in (h, h + 1):
                k.set(x, y + q, z, stripe if s % 4 == 0 else cloth)
            end = s == 0 if open_at else s == long - 1
            if (s in (0, long - 1)) and h > 0:
                for q in range(h):
                    if end and not (abs(u) <= 1 and q < 3):
                        k.set(x, y + q, z, cloth)
                    elif s in (0, long - 1) and not end and not (abs(u) <= 1 and q < 3):
                        k.set(x, y + q, z, cloth)
    return k


def board(k, text, x, y, z, struck=False, ink=INK, field=PALE):
    """A number on a board on two posts, facing south. x is its left edge and y its lower one."""
    lit, wide = pixels(text)
    k.fill(x, y, z, x + wide + 1, y + 6, z, field)
    for u, v in lit:
        k.set(x + 1 + u, y + 5 - v, z, ink)
    if struck:
        for u in range(wide + 2):
            k.set(x + u, y + 1 + round(u * 4 / (wide + 1)), z, RED)
    for q in (x, x + wide + 1):
        k.fill(q, 1, z, q, y - 1, z, BEAM)
    return wide + 2


def through(points, step=0.5):
    """A smooth row of close points through a few."""
    ends, line = [points[0], *points, points[-1]], []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        n = max(2, int(math.dist(b, c) / step))
        for j in range(n):
            t = j / n
            line.append([0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in range(3)])
    return line + [list(points[-1])]


def bough(k, line, radius, paint):
    """A round limb along a row of close points. radius(t) is how thick it is, t from 0 at its root to 1 at its tip, and paint(x, y, z, t, point) what it is made of, or None."""
    best, last = {}, len(line) - 1
    for i, p in enumerate(line):
        r = radius(i / last)
        for x in range(math.floor(p[0] - r), math.ceil(p[0] + r) + 1):
            for y in range(math.floor(p[1] - r), math.ceil(p[1] + r) + 1):
                for z in range(math.floor(p[2] - r), math.ceil(p[2] + r) + 1):
                    d = math.dist((x, y, z), p) / max(r, 0.6)
                    if d <= 1 and d < best.get((x, y, z), (9,))[0]:
                        best[x, y, z] = d, i
    for (x, y, z), (d, i) in best.items():
        block = paint(x, y, z, i / last, line[i]) if callable(paint) else paint
        if block:
            k.set(x, y, z, block)
    return k


def gangway(k, a, b, sag=0.0, wide=1, rail='dark_oak_fence', floor='dark_oak_slab', side=OAK):
    """A hanging bridge in half steps, along x or along z. a and b are its first and its last cell, with y the height where somebody stands."""
    turned = abs(b[2] - a[2]) > abs(b[0] - a[0])
    if turned:
        a, b = (a[2], a[1], a[0]), (b[2], b[1], b[0])

    def cell(u, y, w):
        return (w, y, u) if turned else (u, y, w)
    n, way = abs(b[0] - a[0]), 1 if b[0] > a[0] else -1
    q = [round(2 * (a[1] + (b[1] - a[1]) * i / n - sag * 4 * i / n * (1 - i / n))) / 2 for i in range(n + 1)]
    for order in (range(1, n + 1), range(n - 1, -1, -1)):
        for i in order:
            j = i - 1 if order.step > 0 else i + 1
            q[i] = min(max(q[i], q[j] - 0.5), q[j] + 0.5)
    for i, top in enumerate(q):
        u, w = a[0] + way * i, round(a[2] + (b[2] - a[2]) * i / n)
        whole, y = top == int(top), math.ceil(top)
        k.air(*cell(u, y, w - wide), *cell(u, y + 2, w + wide))
        k.fill(*cell(u, y - 1, w - wide), *cell(u, y - 1, w + wide), floor + ('[type=top]' if whole else '[type=bottom]'))
        for v in (-wide - 1, wide + 1):
            k.set(*cell(u, y - 1, w + v), side).set(*cell(u, y, w + v), rail)
            if i % 6 == 3:
                k.set(*cell(u, y + 1, w + v), rail if i % 12 == 3 else 'lantern')
    return q


def climb(k, x, y, z, way, n, width=2, rail='dark_oak_fence'):
    """A flight with a string and a railing on both sides and nothing under it."""
    k.flight(x, y, z, way, n, width, 'dark_oak_stairs')
    for i in range(n):
        for w in (-1, width):
            dx, dz = k.way(way, i, w)
            k.set(x + dx, y + i, z + dz, OAK).set(x + dx, y + i + 1, z + dz, rail)
    return k


# 1. The Survey Camp

def survey_camp(c):
    """Two ribs that are seventeen metres apart, whoever counts, and the tape measure that says so: as big as a house, with its tape out over the ground and up over the top."""
    k = Potter(c.build('bonewood_survey_camp', (72, 58, 46), 'the survey lived between rib 41 and rib 42. They brought a tape measure big enough for the job, pulled it out along the ground and over the rib and moved in where the tape had '
                       'been. It is seventeen metres. It is always seventeen metres'), grain=(3.4, 2.1))
    CX, CY, A, B = 37, 13, 28, 35
    Z41, Z42 = 12, 29
    for zc, seed in ((Z41, 0), (Z42, 2)):
        rib(k, zc, CX, CY, A, B, -34, 152, 3.6, 1.7, seed=seed)

    # the case: a square with its corners rubbed off, yellow, with the reading in its window
    X0, YC, ZF, ZB = 17, 12, 37, 22

    def inside(x, y, shrink=0.0):
        return (abs(x - X0) / (12.6 - shrink)) ** 5 + (abs(y - YC) / (12.6 - shrink)) ** 5 <= 1
    for x in range(X0 - 13, X0 + 14):
        for y in range(0, YC + 14):
            if not inside(x, y):
                continue
            rim = not inside(x, y, 1.7) and (y != 1 or abs(x - X0) > 10)
            rubber = abs(x - X0) > 9 and abs(y - YC) > 6 or abs(x - X0) > 11.4 and y < 7
            for z in range(ZB, ZF + 1):
                face = z in (ZB, ZF)
                lip = z in (ZB + 1, ZF - 1)
                if face and not inside(x, y, 0.9):
                    continue
                if rim or face:
                    k.set(x, y, z, INK if rubber and not face else 'gray_concrete' if rubber else 'yellow_terracotta' if lip and rim else YELLOW)
                else:
                    k.set(x, y, z, 'air')
    # The window on the front with what it reads, and the same thing on the back the wrong way round, since it is the same tape.
    lit = pixels('17.0')[0]
    for x in range(X0 - 10, X0 + 11):
        for y in range(YC - 10, YC + 11):
            r = math.hypot(x - X0, y - YC)
            if r <= 9.6:
                u, v = x - X0 + 6, YC + 2 - y
                k.set(x, y, ZF, WHITE if (u, v) in lit else 'gray_stained_glass' if r <= 8.4 else INK)
                k.set(x, y, ZB, INK if r > 8.4 else 'gray_stained_glass' if (x - X0) % 5 and (y - YC) % 5 else BEAM)
    for x in range(X0 - 5, X0 + 6):                         # a name for it
        k.set(x, YC - 5, ZF, 'light_gray_concrete')

    # the tape: out of its mouth, over the ground, up over rib 42 and across to 41
    def mark(s, w, half):
        """What is printed on the tape so many blocks along it and so many across."""
        return INK if abs(w) == half and s % 2 == 0 or abs(w) >= half - 1 and s % 6 == 0 else YELLOW
    for x in range(8, 67):
        for w in range(-3, 4):
            if x > 28 or abs(w) < 3:
                k.set(x, 0, Z42 + w, mark(x, w, 3))
        if 31 < x < 58:
            for w in (-4, 4):
                k.set(x, 0, Z42 + w, 'yellow_terracotta').set(x, 1, Z42 + w, 'yellow_concrete_slab[type=bottom]')
    for text, x in (('16', 34), ('15', 46)):
        for u, v in pixels(text)[0]:
            k.set(x + u, 0, Z42 - 2 + v, RED)
    for x in range(CX - A - 6, CX + A + 7):                 # up the back of the rib
        for y in range(0, CY + B + 6):
            d, t = oval(x, y, CX, CY, A, B)
            if not -34 <= t <= 76:
                continue
            r = 3.6 - 1.9 * ((t + 34) / 186) ** 0.8
            if r - 0.4 <= d <= r + 0.75:
                s = int((t + 34) * 0.62)
                for w in range(-2, 3):
                    k.set(x, y, Z42 + w, mark(s, w, 2))
    # Its mouth, with the brush that keeps the moss out, and the thumb that holds it.
    k.fill(X0 + 11, 1, Z42 - 4, X0 + 14, 6, Z42 + 4, INK).air(X0 + 5, 1, Z42 - 2, X0 + 14, 4, Z42 + 2)
    k.fill(X0 + 14, 5, Z42 - 2, X0 + 14, 5, Z42 + 2, 'gray_wool')
    for i in range(6):
        k.fill(X0 + 5 + i, 24, 30, X0 + 5 + i, 24 + min(4, 1 + i), 36, RED if i % 2 else 'red_terracotta')

    # rooms where the rest of the tape used to be. What is left of it is wound up on the wall
    for x in range(X0 - 11, X0 + 12):
        for y in range(1, 24):
            r, a = math.hypot(x - X0, y - YC), math.atan2(y - YC, x - X0) / TAU
            if inside(x, y, 1.7) and r > 3 and r < 10.6 and (r + a * 2.6) % 2.6 < 1.4:
                k.set(x, y, ZB + 1, YELLOW if int(r * 9 + a * 40) % 9 else INK)
    for y in (8, 16):
        for x in range(X0 - 11, X0 + 12):
            for z in range(ZB + 2, ZF):
                if inside(x, y, 1.7):
                    k.set(x, y, z, OAK if (z - ZB) % 4 else BEAM.replace('=y', '=x'))
    k.flight(X0 - 7, 1, ZF - 2, 'east', 8, 2, 'dark_oak_stairs').flight(X0 + 7, 9, ZB + 4, 'west', 8, 2, 'dark_oak_stairs').flight(X0 - 7, 17, ZF - 2, 'east', 8, 2, 'dark_oak_stairs')
    k.air(X0 + 1, 24, ZF - 2, X0 + 2, 27, ZF - 1)
    # Down: the plans and the boots. In the middle: whoever wrote it down. Up: four bunks.
    k.table(X0 - 3, 1, ZB + 5, 5, 3, 'dark_oak').set(X0 - 2, 2, ZB + 6, 'lantern').set(X0, 2, ZB + 5, 'white_carpet').set(X0 + 1, 2, ZB + 7, 'white_carpet').set(X0 - 3, 2, ZB + 7, 'flower_pot')
    for x in range(X0 - 3, X0 + 2, 2):
        k.chair(x, 1, ZB + 4, 'south', 'dark_oak_stairs')
    k.crates(X0 - 9, 1, ZB + 4, 6).crates(X0 + 6, 1, ZB + 3, 5).shelves(X0 - 10, 1, ZB + 9, 'east', 4, 3)
    k.desk(X0 - 9, 9, ZB + 5, 'east', 4, 'dark_oak', ('candle[candles=3,lit=true]', 'white_carpet', 'flower_pot')).chair(X0 - 7, 9, ZB + 6, 'west', 'dark_oak_stairs')
    k.desk(X0 + 9, 9, ZB + 8, 'west', 4, 'dark_oak', ('white_carpet', 'candle[candles=2,lit=true]')).chair(X0 + 7, 9, ZB + 9, 'east', 'dark_oak_stairs')
    k.fill(X0 - 6, 9, ZB + 2, X0 - 2, 11, ZB + 2, {'bookshelf': 3, 'barrel[facing=south]': 1})
    for i, (x, z, way) in enumerate(((X0 - 8, ZB + 4, 'north'), (X0 - 5, ZB + 4, 'north'), (X0 + 6, ZB + 9, 'south'), (X0 + 9, ZB + 9, 'south'))):
        k.bed(x, 17, z, way, ('white', 'light_gray', 'yellow', 'white')[i]).set(x + 1, 17, z, 'barrel[facing=up]').set(x + 1, 18, z, ('candle[candles=1,lit=true]', 'flower_pot')[i % 2])
    k.stove(X0 + 8, 17, ZB + 3, 'west', 0).rug(X0 - 3, ZB + 6, X0 + 3, ZB + 9, 17, 'yellow', 'white')
    for x, y, z in ((X0, 7, ZB + 9), (X0 - 8, 7, ZB + 11), (X0 + 8, 7, ZB + 11), (X0, 15, ZB + 8), (X0 - 6, 15, ZB + 11), (X0 + 7, 15, ZB + 5), (X0, 23, ZB + 7)):
        hung(k, x, y - 2, z)
    k.note(X0 - 4, 1, ZF - 4, 'Issue', 'One tape. Do not let go of the end.\n\nWe let go of the end in week 2. It took four of us off the hill and put them in the case. That is why there are beds in here.', facing='north')

    # up: a stair pegged to the side of rib 42, from the lid of the case to the top
    k.flight(9, 25, 25, 'east', 12, 3, 'dark_oak_stairs').fill(21, 36, 25, 22, 36, 27, OAK).flight(23, 37, 25, 'east', 14, 3, 'dark_oak_stairs')
    k.air(21, 37, 25, 22, 40, 27)
    for x in range(9, 37):
        y = 25 + min(x - 9, 12) + max(0, x - 22)
        k.set(x, y, 24, OAK).set(x, y + 1, 24, 'dark_oak_fence')
        if x % 3 == 0:
            for z in (28, 29):
                k.soft(x, y - 1, z, 'stripped_dark_oak_log[axis=z]')
    k.set(22, 37, 25, 'barrel[facing=up]').set(22, 38, 25, 'lantern')

    # the top camp, on both ribs at once
    top = 50
    for x in range(28, 54):
        for z in range(Z41 - 3, Z42 + 5):
            if 28 <= x < 37 and 24 <= z <= 27 or x in (28, 53) and (z * 5 + x) % 7 < 3:
                continue
            k.set(x, top, z, PALE if (x - 28) % 5 else 'stripped_pale_oak_log[axis=z]')
    for x in (30, 38, 46, 52):
        k.fill(x, top - 1, Z41, x, top - 1, Z42, 'stripped_dark_oak_log[axis=z]')
        for z in (Z41, Z42):
            y = top - 2
            while y > 30 and k.empty(x, y, z):
                k.set(x, y, z, BEAM)
                y -= 1
    for s, z in enumerate(range(Z42 + 2, Z41 - 3, -1)):
        for w in range(-2, 3):
            k.set(43 + w, top, z, mark(s, w, 2))
    k.fill(41, top - 2, Z41 - 4, 45, top + 1, Z41 - 4, IRON).fill(41, top, Z41 - 3, 45, top, Z41 - 3, IRON)
    for x in range(29, 53, 2):
        if not 41 <= x <= 45:
            k.set(x, top + 1, Z41 - 3, 'pale_oak_fence')
        k.set(x, top + 1, Z42 + 4, 'pale_oak_fence')
    tent(k, 34, 11, 11, 3, top + 1, open_at=0)
    tent(k, 49, 11, 11, 3, top + 1, open_at=0)
    k.bed(33, top + 1, 13, 'north', 'yellow').bed(35, top + 1, 13, 'north', 'white').set(34, top + 1, 12, 'barrel[facing=up]').set(34, top + 2, 12, 'candle[candles=2,lit=true]')
    k.loot(48, top + 1, 12, 'south').loot(50, top + 1, 12, 'south', kind='barrel').set(49, top + 1, 12, 'candle[candles=3,lit=true]')
    k.stand(49, top + 1, 16, 180, 'boughcage')
    for x in (34, 49):
        k.set(x, top + 3, 18, 'lantern[hanging=true]')
    k.table(48, top + 1, 26, 3, 2, 'dark_oak').set(49, top + 2, 26, 'white_carpet').set(48, top + 2, 27, 'candle[candles=2,lit=true]').chair(49, top + 1, 28, 'north', 'dark_oak_stairs')
    k.fill(52, top + 1, 24, 52, top + 2, 24, 'dark_oak_fence').set(52, top + 3, 24, 'waxed_copper_block').set(53, top + 3, 24, 'lightning_rod[facing=east]')
    k.fill(29, top + 1, 14, 29, top + 6, 14, 'dark_oak_fence').fill(29, top + 6, 15, 29, top + 6, 19, YELLOW).fill(29, top + 5, 15, 29, top + 5, 18, YELLOW).set(29, top + 7, 14, 'lantern')
    k.note(39, top + 1, 25, 'Tape Log', 'Rib 41 to rib 42: 17.0 m. Rib 42 to rib 43: 17.0 m. A month of this and we have not found either end. The tape is the only thing here that agrees with itself.',
           'Day 90. Rib 41 is now rib 38. Somebody renumbered the stakes. Nobody admits it. The stakes are bone now and nobody put them in.', facing='south')

    # canvas from rib to rib, on the side the weather comes from
    for x in range(CX, CX + A + 1):
        for y in range(8, CY + B):
            for z in range(Z41 + 3, Z42 - 2):
                sag = 2.6 * (1 - ((z - 20.5) / 6.5) ** 2) + 1.4
                d, t = oval(x, y, CX, CY, A, B)
                if 9 <= t <= 60 and -0.62 <= d + sag <= 0.62:
                    k.soft(x, y, z, GREY if int(t) % 13 < 2 else CANVAS)
    for t in range(12, 60, 8):                              # and what it is tied down with
        x, y = CX + A * math.cos(math.radians(t)), CY + B * math.sin(math.radians(t))
        for z in (Z41 + 3, Z42 - 3):
            k.set(x - 1, y - 1, z, 'dark_oak_fence').soft(x, y, z, 'dark_oak_fence')

    # under it: supper, the cart and a stake for every four metres
    k.table(44, 1, 19, 6, 2, 'dark_oak').set(45, 2, 19, 'candle[candles=3,lit=true]').set(47, 2, 20, 'white_carpet').set(49, 2, 19, 'cake')
    for x in range(44, 50, 2):
        k.chair(x, 1, 18, 'south', 'dark_oak_stairs').chair(x + 1, 1, 21, 'north', 'dark_oak_stairs')
    k.stove(53, 1, 15, 'south', 3).set(54, 1, 15, 'cauldron').crates(56, 1, 20, 7).crates(41, 1, 14, 4)
    k.set(40, 1, 23, 'dark_oak_log[axis=x]').set(41, 1, 23, 'dark_oak_log[axis=x]').set(40, 1, 22, 'campfire[lit=true]')
    for i, z in enumerate(range(Z41, Z42, 4)):
        k.fill(33, 1, z, 33, 3 + i % 2, z, HORN if i % 2 else 'dark_oak_fence').set(33, 4 + i % 2, z, 'lantern' if i % 2 == 0 else MOSS)
    board(k, '42', 52, 5, 34)
    k.set(50, 1, 34, 'air')
    wide = board(k, '41', 47, 5, 8, struck=True)
    board(k, '38', 48 + wide, 3, 8, field=OLD)
    for x, z in ((47, 34), (62, 35), (44, 8), (34, 8)):
        k.set(x, 1, z, 'dark_oak_fence').set(x, 2, z, 'lantern')

    def yard(x, z):
        return ((abs(x - 36) / 37) ** 3 + (abs(z - 23) / 24) ** 3) ** (1 / 3) + 0.06 * math.sin(x * 0.42) * math.cos(z * 0.5)
    k.ground(GROUND, yard, 5)
    for x, z in ((64, 12), (65, 29)):
        k.ball(x - 1, 0, z, 5.4, GROUND, squash=0.55)
    # Between them the next ones are coming up. Nobody has given those a number.
    for x, z, high, way in ((36, 6, 9, (-1, 0.2)), (41, 5, 6, (-1, 0)), (56, 40, 7, (-1, -0.3)), (32, 40, 5, (1, 0)), (5, 16, 8, (0.6, -0.8)), (10, 12, 5, (1, 0)), (60, 21, 5, (-0.7, -0.7))):
        shoot(k, x, z, high, way)
    cart(k, 38, 1, 17, 'east', 'dark_oak', (OLD, BARK, OLD), 'dark_oak_trapdoor')
    beards(k, 8, 26, Z41 - 5, 60, 48, Z41 + 5, 0.16, 6)
    beards(k, 8, 26, Z42 - 1, 60, 48, Z42 + 4, 0.16, 6)
    finish(k)


# 2. The Marrow Press

def crib(k, x0, z0, x1, z1, y0, y1, step=3, wood='dark_oak_log'):
    """Sleepers laid crosswise one on another, the way anything too heavy for legs is held up. The last course is a closed one."""
    for y in range(y0, y1 + 1):
        if y == y1:
            for x in range(x0 - 1, x1 + 2):
                for z in range(z0 - 1, z1 + 2):
                    k.soft(x, y, z, wood + '[axis=z]')
        elif (y - y0) % 2:
            for x in range(x0, x1 + 1, step):
                for z in range(z0 - 1, z1 + 2):
                    k.soft(x, y, z, wood + '[axis=z]')
        else:
            for z in range(z0, z1 + 1, step):
                for x in range(x0 - 1, x1 + 2):
                    k.soft(x, y, z, wood.replace('dark', 'stripped_dark') + '[axis=x]')


def vat(k, cx, cz, r, high, fill=AMBER):
    """A round vat of staves with iron hoops, full to a little under its rim and lit from below."""
    for y in range(0, high + 1):
        k.disc(cx, y, cz, r, 'stripped_dark_oak_log[axis=y]' if y % 3 != 1 and y != high else 'waxed_cut_copper')
        if y:
            k.disc(cx, y, cz, r - 1.1, GLOW if y < high - 1 and y % 2 else fill)
    k.disc(cx, high, cz, r - 1.1, 'air')
    return k


def marrow_press(c):
    """A bone as long as a street in a clamp as high as a church. They tighten it a little every day and it gives a little every day."""
    k = Potter(c.build('bonewood_marrow_press', (70, 64, 58), 'the press is a clamp with a whole bone in it. A crew walked the bar round on top until the bone cracked, and what came out ran off the lower jaw into a vat and from there '
                       'into four more. It has not stopped and nobody has asked it to'), grain=(3.0, 2.2))
    CX, CZ, BY = 34, 28, 24
    PAINT, EDGE, STEEL = 'blue_concrete', 'lapis_block', 'polished_deepslate'

    # the clamp: a big C of cast iron, painted, with its back to the north
    def round_box(z, y, z0, y0, z1, y1, r):
        dz, dy = max(z0 + r - z, 0, z - (z1 - r)), max(y0 + r - y, 0, y - (y1 - r))
        return z0 <= z <= z1 and y0 <= y <= y1 and math.hypot(dz, dy) <= r + 0.3

    def frame(z, y, grow=0.0):
        if not round_box(z, y, 2 + grow, 9 + grow, 80, 48 - grow, 10) or round_box(z, y, 12 - grow, 18 - grow, 90, 40 + grow, 7):
            return False
        return z <= (38 - grow if y < 29 else CZ + 4 - grow)
    for z in range(0, 40):
        for y in range(8, 50):
            if frame(z, y):
                rim = not frame(z, y, 1.3)
                for dx in range(-4, 5):
                    if rim or abs(dx) < 4:
                        k.set(CX + dx, y, z, EDGE if rim else PAINT)
    for y in range(38, 50):                                 # the eye the screw goes through
        k.disc(CX, y, CZ, 6.2 if y in (38, 39, 48, 49) else 5.4, EDGE if y in (38, 39, 48, 49) else PAINT)
    for u, v in pixels('40T')[0]:
        k.set(CX + 4, 46 - v, 17 - u, WHITE).set(CX - 4, 46 - v, 7 + u, WHITE)
    # The screw, its foot, and the bar to turn it by.
    for y in range(31, 57):
        k.disc(CX, y, CZ, 2.5 if y % 2 else 2.1, STEEL if y % 2 else 'deepslate_tiles')
    k.disc(CX, 31, CZ, 5.4, STEEL).disc(CX, 32, CZ, 5.0, STEEL).disc(CX, 33, CZ, 3.4, 'deepslate_tiles').disc(CX, 56, CZ, 3.2, STEEL).disc(CX, 57, CZ, 2.0, STEEL)
    k.line((CX - 15, 54, CZ), (CX + 15, 54, CZ), STEEL, 0.6).ball(CX - 16, 54, CZ, 1.9, 'deepslate_tiles').ball(CX + 16, 54, CZ, 1.9, 'deepslate_tiles')
    for dx in (-10, -7, 7, 10):
        k.fill(CX + dx, 52, CZ, CX + dx, 53, CZ, 'dark_oak_fence')
    crib(k, CX - 5, 4, CX + 5, 34, 1, 8)
    k.fill(CX, 13, 1, CX, 43, 1, EDGE)                      # the seam it was cast with

    # the bone
    def smooth(a, b, s=3.0):
        return max(a, b) + max(0, s - abs(a - b)) ** 2 / (4 * s)

    def bone(x, y, z):
        """How deep inside the bone a point is."""
        t = min(1, max(0, (x - 11) / 46))
        pinch = 1.1 * math.exp(-((x - CX) / 4) ** 2)
        f = 6.4 + 1.1 * abs(t * 2 - 1) ** 2 - pinch - math.hypot(max(0, 11 - x, x - 57), y - BY, z - CZ)
        for bx, by, bz, r in ((10, 23.4, 21.4, 8.2), (10, 23.4, 34.6, 8.2), (60, 27, 32, 8.0), (54, 28, 21, 5.8)):
            f = smooth(f, r - math.hypot(x - bx, y - by, z - bz))
        return f

    def crack(x, y, z):
        a = math.atan2(z - CZ, y - BY)
        return min(abs(x - CX - 2.2 * math.sin(a * 3) - 1.2 * math.sin(a * 7 + 1)), abs(x - CX - 7 - 2.6 * math.sin(a * 2 + 2) - 0.8 * math.sin(a * 9)) + (0.5 if a > 0.4 else 0),
                   abs(x - CX + 8 - 2.2 * math.sin(a * 2.5)) + (0.6 if abs(a) > 1.6 else 0))
    for x in range(0, 70):
        for y in range(12, 38):
            for z in range(10, 46):
                f = bone(x, y, z)
                if f < 0 or frame(z, y) and abs(x - CX) <= 4 and z < 15:
                    continue
                q = crack(x, y, z) if abs(x - CX) < 14 else 9
                grain = math.sin(x * 0.23 + math.sin(z * 0.4)) + 0.7 * math.sin(math.atan2(z - CZ, y - BY) * 5 + x * 0.05)
                if q < 0.75 and f < 2.4:
                    k.set(x, y, z, AMBER if f < 1.2 else GLOW)
                else:
                    k.set(x, y, z, 'air' if f >= 2.4 else NET if f >= 1.3 else BARK if grain > 1.25 else OLD)
    crib(k, 5, 17, 15, 38, 1, 17)
    crib(k, 53, 19, 63, 36, 1, 20)

    # what comes out of it
    for z in range(CZ - 9, 39):
        for x in range(CX - 3, CX + 4):
            if k.empty(x, 18, z):
                k.set(x, 18, z, AMBER)
            if abs(x - CX) < 3 and z > 20:
                k.set(x, 17, z, GLOW if (x + z) % 3 == 0 else AMBER)
    for x in range(CX - 3, CX + 4):
        for y in range(6, 18):
            wave = 39 + (1 if y < 14 else 0) + (1 if y < 9 else 0)
            if abs(x - CX) < 3 or y > 10:
                k.set(x, y, wave, AMBER)
                if abs(x - CX) < 2:
                    k.set(x, y, wave + 1, AMBER)
        k.set(x, 17, 39, AMBER).set(x, 18, 38, AMBER)
    for x, z, n in ((CX - 9, CZ + 3, 4), (CX - 7, CZ + 5, 3), (CX + 6, CZ + 4, 5), (CX + 9, CZ + 2, 3), (CX + 7, CZ - 3, 4), (CX - 8, CZ - 2, 5)):
        y = 24
        while y > 14 and not k.empty(x, y, z):
            y -= 1
        for i in range(n):
            k.set(x, y - i, z, AMBER)

    # the vats, and the pipes from the big one to the others
    vat(k, CX, 46, 7.6, 7)
    for x in range(CX - 2, CX + 3):
        k.set(x, 7, 40, AMBER).set(x, 7, 41, AMBER)
    for cx, high, last in ((21, 6, CX), (46, 6, CX), (55, 5, 46), (64, 4, 55)):
        vat(k, cx, 48, 4.4, high)
        way = 1 if cx < last else -1
        k.line((cx + way * 4, 3, 48), (last - way * (7 if last == CX else 4), 3, 48), 'waxed_copper_block').set(cx + way * 5, 4, 48, 'waxed_copper_bulb[lit=true]')
        k.set(cx, 1, 53, 'barrel[facing=up]').set(cx, 2, 52, 'lever[face=wall,facing=south]').set(cx + 1, 1, 53, 'barrel[facing=up]')
    # Sold ahead to three Divisions: three stacks, three colours.
    for i, wool in enumerate(('red', 'green', 'yellow')):
        x = 14 + 4 * i
        for dx in range(2):
            for dz in range(3):
                for y in range(1, 3 + (dx + dz + i) % 2):
                    k.set(x + dx, y, 56 - dz, 'barrel[facing=%s]' % ('south' if y % 2 else 'up'))
        k.set(x, 3 + (i + 1) % 2, 55, wool + '_carpet').set(x + 1, 3 + i % 2, 55, wool + '_carpet')

    # up: three flights of timber to the knuckle in the west, with a canvas over the last landing
    for x, z in ((0, 42), (0, 49), (14, 49), (7, 49)):
        k.fill(x, 1, z, x, 24 if x else 22, z, BEAM)
    k.flight(4, 1, 46, 'east', 7, 2, 'dark_oak_stairs').fill(11, 7, 43, 14, 7, 48, OAK)
    k.flight(10, 8, 45, 'west', 7, 2, 'dark_oak_stairs').fill(0, 14, 43, 3, 14, 48, OAK)
    k.flight(4, 15, 46, 'east', 7, 2, 'dark_oak_stairs').fill(11, 21, 40, 14, 21, 48, OAK)
    for y, x0, x1, x in ((8, 11, 14, 14), (15, 0, 3, 0), (22, 11, 14, 14)):
        k.fill(x0, y, 48, x1, y, 48, 'dark_oak_fence').fill(x, y, 43, x, y, 47, 'dark_oak_fence').set(x1 if x else x0, y + 1, 48, 'lantern')
    for y, z in ((7, 43), (14, 48), (21, 43)):
        k.fill(0, y - 1, z, 14, y - 1, z, 'dark_oak_log[axis=x]') if y != 14 else k.fill(0, y - 1, 49, 14, y - 1, 49, 'dark_oak_log[axis=x]')
    k.line((1, 1, 49), (13, 12, 49), OAK).line((1, 12, 49), (13, 1, 49), OAK)
    for x in range(-1, 16):
        for z in range(41, 51):
            k.set(x, 27 - (z - 41) // 3, z, GREY if x % 4 == 0 else CANVAS)
    k.fill(14, 22, 42, 14, 26, 42, BEAM).fill(14, 22, 49, 14, 24, 49, BEAM)

    # inside: a floor of boards from knuckle to knuckle
    for x in range(1, 69):
        for z in range(12, 44):
            if bone(x, 22, z) >= 2.4 or bone(x, 21, z) >= 1.3 and bone(x, 22, z) >= 1.6:
                k.set(x, 21, z, 'spruce_planks' if x % 7 else BEAM.replace('=y', '=z'))
                if bone(x, 22, z) >= 2.4:
                    k.air(x, 22, z, x, 23, z)
    k.air(11, 22, 38, 12, 24, 43)
    for x in (10, 13):
        k.fill(x, 22, 42, x, 25, 42, BEAM)
    k.fill(10, 25, 42, 13, 25, 42, BEAM.replace('=y', '=x'))
    for x in (15, 22, 29, 39, 46, 53):
        for z in (25, 31):
            y = 22
            while y < 27 and k.empty(x, y, z):
                k.set(x, y, z, BEAM)
                y += 1
        for z in range(25, 32):
            k.soft(x, 26, z, BEAM.replace('=y', '=z'))
    for x in range(14, 54):
        k.soft(x, 22, 29, 'rail[shape=east_west]')
    for x, z in ((26, 26), (34, 31), (41, 26), (42, 31), (19, 31), (49, 26)):
        k.set(x, 22, z, 'cauldron')
        y = 24
        while y < 30 and k.empty(x, y, z):
            y += 1
        k.set(x, y - 1, z, AMBER).set(x, y, z, GLOW)
    k.set(18, 22, 25, 'barrel[facing=up]').set(19, 22, 25, 'barrel[facing=south]').set(18, 23, 25, 'honey_block').set(48, 22, 31, 'barrel[facing=up]').set(49, 22, 31, 'barrel[facing=north]')
    # In the west what was drawn off, in the east whoever did it.
    for x, z in ((6, 20), (6, 22), (8, 17), (10, 16), (6, 35), (7, 37)):
        k.set(x, 22, z, 'barrel[facing=up]')
        if (x + z) % 3:
            k.set(x, 23, z, 'barrel[facing=up]')
    k.fill(9, 22, 27, 9, 24, 29, {'barrel[facing=east]': 1, 'honey_block': 2}).set(8, 22, 28, STEEL)
    k.set(12, 22, 18, 'cauldron').set(13, 22, 19, 'crafting_table').set(12, 22, 36, 'composter')
    for x, z, way, colour in ((61, 27, 'north', 'white'), (63, 28, 'north', 'light_gray'), (60, 36, 'south', 'white')):
        k.bed(x, 22, z, way, colour)
    k.table(56, 22, 30, 2, 2, 'dark_oak').set(56, 23, 30, 'cake').set(57, 23, 31, 'candle[candles=2,lit=true]').chair(55, 22, 30, 'east', 'dark_oak_stairs').chair(58, 22, 31, 'west', 'dark_oak_stairs')
    k.stove(63, 22, 34, 'west', 0).set(54, 22, 21, 'barrel[facing=up]').set(54, 23, 21, 'flower_pot')
    for x, z in ((10, 21), (10, 34), (19, 28), (27, 28), (43, 28), (50, 28), (60, 31)):
        hung(k, x, 24, z)
    # A door in the far end with a hoist over it, and a ladder for whoever missed the hoist.
    k.air(65, 22, 31, 69, 24, 33).fill(66, 21, 30, 69, 21, 34, OAK)
    k.fill(65, 27, 28, 69, 27, 28, BEAM.replace('=y', '=x')).fill(68, 5, 28, 68, 26, 28, 'iron_chain[axis=y]').set(68, 4, 28, 'barrel[facing=up]')
    k.fill(67, 22, 30, 69, 22, 30, 'dark_oak_fence').fill(69, 22, 31, 69, 22, 33, 'dark_oak_fence')
    for y in range(1, 22):
        k.set(66, y, 35, BEAM)
    k.ladder(66, 34, 1, 20, 'north')
    k.set(66, 21, 34, 'ladder[facing=north]').air(66, 22, 34, 66, 24, 34)

    # over to the clamp, up inside its back and along its arm
    k.air(CX - 1, 22, 10, CX + 1, 24, 26).fill(CX - 1, 21, 10, CX + 1, 21, 23, OAK)
    for z in range(13, 22, 2):
        k.set(CX - 2, 21, z, OAK).set(CX + 2, 21, z, OAK).set(CX - 2, 22, z, 'dark_oak_fence').set(CX + 2, 22, z, 'dark_oak_fence')
    k.air(CX - 2, 22, 5, CX + 2, 47, 9).fill(CX - 2, 21, 4, CX + 2, 21, 10, OAK)
    k.air(CX - 2, 42, 10, CX + 2, 46, 25).fill(CX - 2, 41, 5, CX + 2, 41, 25, OAK)
    k.spiral(CX, 7, 22, 41, 'dark_oak_slab', BEAM).spiral(CX, 7, 42, 48, 'dark_oak_slab', BEAM, turn=0.0)
    k.set(CX, 49, 7, BEAM).set(CX, 50, 7, 'lantern')
    for z in (19, 22):
        for dx in (-3, 3):
            k.fill(CX + dx, 43, z, CX + dx, 45, z + 1, 'light_blue_stained_glass')
    k.fill(CX - 2, 42, 24, CX + 2, 46, 25, STEEL)
    k.desk(CX - 2, 42, 12, 'west', 3, 'dark_oak', ('candle[candles=3,lit=true]', 'white_carpet')).chair(CX, 42, 13, 'west', 'dark_oak_stairs')
    k.loot(CX - 1, 42, 23, 'north').loot(CX + 1, 42, 23, 'north', kind='barrel').set(CX, 42, 23, 'orange_candle[candles=3,lit=true]')
    k.fill(CX + 2, 42, 11, CX + 2, 44, 15, {'bookshelf': 2, 'barrel[facing=west]': 1}).stand(CX + 1, 42, 19, 90, 'boughcage')
    hung(k, CX, 44, 15)
    hung(k, CX, 44, 21)
    k.note(CX - 1, 42, 17, 'Press Ledger', 'Yield: 40 litres a day. Amber and clean burning and it keeps for years. Sold ahead to three Divisions and none of them have asked where it comes from.',
           'The vats are full again in the morning. We stopped asking where from. It is better not to have that on file.', facing='east')

    # the floor on top, where the bar went round. You can see where they walked
    for x in range(CX - 13, CX + 14):
        for z in range(CZ - 13, CZ + 14):
            r = math.hypot(x - CX, z - CZ)
            if r <= 12.6 and r > 2.7 and not (abs(x - CX) <= 2 and z < 10):
                k.set(x, 50, z, BEAM.replace('=y', '=x') if r > 11.6 else 'stripped_oak_log[axis=x]' if 6.2 < r < 8.8 else OAK)
                if r > 11.8 and not (abs(x - CX) < 3 and z < CZ):
                    k.set(x, 51, z, 'dark_oak_fence')
    for dx in (-1, 1):
        for a, b in (((CX + dx * 4, 44, CZ - 6), (CX + dx * 10, 49, CZ - 6)), ((CX + dx * 5, 44, CZ), (CX + dx * 11, 49, CZ)), ((CX + dx * 4, 45, CZ + 3), (CX + dx * 8, 49, CZ + 7))):
            k.line(a, b, BEAM)
    for x in range(CX - 2, CX + 3):
        for z in range(9, 17):
            k.set(x, 49, z, EDGE if abs(x - CX) == 2 else OAK)
    for x, z in ((CX - 9, CZ - 9), (CX + 9, CZ - 9), (CX - 9, CZ + 9), (CX + 9, CZ + 9)):
        k.set(x, 52, z, 'lantern').soft(x, 51, z, 'dark_oak_fence')
    k.set(CX - 10, 51, CZ + 4, 'barrel[facing=up]').set(CX - 10, 52, CZ + 4, 'flower_pot').bench(CX + 8, 51, CZ - 5, 'west', 2, 'dark_oak_stairs')
    k.note(CX + 5, 51, CZ + 8, 'Turns', 'Half a turn a day. That was the order.\n\nOn day 40 the bar went round by itself. We let go and it went on. We have written it down as our half turn.', facing='north')

    def yard(x, z):
        return ((abs(x - 34) / 36) ** 3 + (abs(z - 29) / 30) ** 3) ** (1 / 3) + 0.06 * math.sin(x * 0.42) * math.cos(z * 0.5)
    k.ground(GROUND, yard, 5)
    k.path([(30, 57), (24, 55), (10, 53), (3, 51), (3, 47)], 2, {BARK: 4, OLD: 1}, 0)
    for x, z, high, way in ((22, 6, 9, (-1, 0.3)), (48, 7, 7, (1, 0)), (17, 10, 5, (-1, 0)), (58, 12, 6, (1, -0.4))):
        shoot(k, x, z, high, way)
    beards(k, 2, 14, 12, 66, 24, 44, 0.05, 5)
    finish(k)


# 3. The Lookout

def horn(k, points, r0, r1, up=0.0):
    """An antler or a tine of one, round through its points: brown at the root and all along its underside, worn white at the tip. up is how far along the whole of it this piece begins."""
    line = through(points)

    def paint(x, y, z, t, p):
        t, r = up + (1 - up) * t, r0 + (r1 - r0) * t
        under = (y - p[1]) / max(r, 1) < -0.42 or r > 2 and abs(y - p[1]) < 0.5 and x < p[0]
        return BARK if t < 0.17 + 0.04 * math.sin(x * 1.3 + z) or under and t < 0.74 else 'calcite' if t > 0.84 else OLD
    bough(k, line, lambda t: (r0 + (r1 - r0) * t) * min(1, 0.35 + (1 - t) * len(line) / 5), paint)


def hut(k, x0, z0, x1, z1, y, open_to, cloth='red_wool', turn='x'):
    """A cabin of dark boards under a pitched canvas. y is where its floor lies and open_to the side with the doorway."""
    k.fill(x0, y, z0, x1, y, z1, OAK).fill(x0, y + 1, z0, x1, y + 4, z1, PALE).air(x0 + 1, y + 1, z0 + 1, x1 - 1, y + 4, z1 - 1)
    for x in (x0, x1):
        for z in (z0, z1):
            k.fill(x, y, z, x, y + 4, z, BEAM)
    for x in range(x0 + 2, x1 - 1, 3):
        for z in (z0, z1):
            k.fill(x, y + 2, z, x + 1, y + 3, z, 'glass_pane')
    for z in range(z0 + 2, z1 - 1, 3):
        for x in (x0, x1):
            k.fill(x, y + 2, z, x, y + 3, z + 1, 'glass_pane')
    mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
    if open_to in ('east', 'west'):
        x = x1 if open_to == 'east' else x0
        k.fill(x, y + 1, mz - 1, x, y + 4, mz + 2, BEAM).air(x, y + 1, mz, x, y + 3, mz + 1)
    else:
        z = z1 if open_to == 'south' else z0
        k.fill(mx - 1, y + 1, z, mx + 2, y + 4, z, BEAM).air(mx, y + 1, z, mx + 1, y + 3, z)
    k.gable(x0, z0, x1, z1, y + 5, cloth + '_stairs', PALE, axis=turn, over=1, trim='white_wool_stairs')
    return k


def lookout(c):
    """They climb the highest thing there is to look for the head. It has two eyes and a pair of antlers and they keep potatoes in it."""
    k = Potter(c.build('bonewood_lookout', (75, 78, 50), 'the survey needed something high to count from and there was a pair of antlers. They hung a cabin between the tips and laced the way up from side to side. What the antlers '
                       'grow out of has two round cellars in the front. They keep potatoes in one'), grain=(3.2, 2.2))
    CX, CZ = 37, 17

    # the head, up to its eyes in moss
    def eye(x, y, z, s):
        """How far along and how far beside the line of sight of an eye a point is."""
        v = x - CX - s * 9.5, y - 4.8, z - CZ - 9.5
        along = v[0] * s * 0.38 + v[2] * 0.925
        return along, math.sqrt(max(0, v[0] ** 2 + v[1] ** 2 + v[2] ** 2 - along ** 2))

    def head(x, y, z):
        p = x - CX, y, z - CZ
        d = (math.hypot(p[0] / 16, (y - 0.5) / 13.5, p[2] / 14) - 1) * 13.5
        d = melt(d, capsule(p, (0, 5.5, 5), (0, -4.5, 31), 7.4, 5.2), 3)
        for s in (-1, 1):
            d = melt(d, capsule(p, (s * 4, 11.4, 11), (s * 15.5, 8.4, 6.5), 2.6, 1.8), 1.6)
        return d
    for x in range(CX - 17, CX + 18):
        for y in range(0, 17):
            for z in range(CZ - 15, CZ + 33):
                d = head(x, y, z)
                along, beside = min((eye(x, y, z, s) for s in (-1, 1)), key=lambda e: e[1] + (40 if e[0] < -6 else 0))
                rim = -5 < along and 4.9 <= beside < 6.6
                if d > (1.1 if rim else 0):
                    continue
                dx, dz = x - CX, z - CZ
                if y and (beside < 4.9 and along > -1.5 or math.dist((abs(dx), y, dz), (9, 4.8, 4.8)) < 5.3):
                    k.set(x, y, z, 'air')
                    continue
                brain = math.hypot(dx / 8.4, (y - 5) / 5.8, (dz + 3.4) / 6.8)
                socket = beside < 6 and along > -3 or math.dist((abs(dx), y, dz), (9, 4.8, 4.8)) < 6.5
                seam = abs(dx - 1.3 * math.sin(z * 1.6)) < 0.6 and dz < 3 or abs(dz + 1.5 - 1.4 * math.sin(x * 1.4)) < 0.6
                damp = 0.6 * math.sin(dx * 0.33 + 1.2) + 0.4 * math.sin(dz * 0.41 + y * 0.2)
                k.set(x, y, z, 'air' if brain < 1 and y else GRISTLE if brain < 1.15 and d < -1.1 else HORN if rim and d > -1 else BARK if socket or seam and d > -1.6 else MOSS if damp > 0.62 and d > -1.2 or damp > 0.2 and y < 3 else OLD)
    for i in range(7):                                      # behind the brooms
        k.air(CX + 4 + i // 2, 1, CZ - 2 + i // 2, CX + 6 + i // 2, 3, CZ - 1 + i // 2)

    # the antlers: twelve points
    for s in (-1, 1):
        def at(*points):
            return [(CX + s * x, y, CZ + z) for x, y, z in points]
        horn(k, at((7, 10, -1), (9.5, 17, -4), (15, 26, -7), (22, 35, -8), (27, 45, -6), (28, 55, -1), (24.5, 64, 4), (18, 71, 7)), 3.5, 1.1)
        horn(k, at((8, 14, -1), (10, 17, 5), (12.5, 23, 10), (12.5, 31, 12)), 2.0, 0.8, 0.3)
        horn(k, at((16, 27, -7), (15, 33, -11), (11, 42, -12), (9, 50, -10)), 1.9, 0.8, 0.35)
        horn(k, at((26, 43, -6.5), (23, 50, -10), (18, 58, -11), (16, 65, -9)), 1.7, 0.8, 0.45)
        horn(k, at((28, 54, -1.5), (32, 61, -4), (33.5, 70, -6)), 1.6, 0.8, 0.55)
        horn(k, at((28, 57, 0), (30, 63, 7), (29, 71, 11)), 1.6, 0.8, 0.55)
        for i in range(16):                                 # the burr at its foot
            a = i * TAU / 16
            k.ball(CX + s * 7.4 + 4.1 * math.cos(a), 13.4 - 1.1 * math.cos(a) * s, CZ - 1.6 + 4.1 * math.sin(a), 1.35 + 0.3 * (i % 2), BARK)

    # up the nose, between the eyes
    k.flight(CX - 1, 1, CZ + 31, 'north', 5, 3, 'dark_oak_stairs', under=OLD).fill(CX - 1, 5, CZ + 24, CX + 1, 5, CZ + 26, OAK)
    k.flight(CX - 1, 6, CZ + 23, 'north', 5, 3, 'dark_oak_stairs', under=OLD).fill(CX - 1, 10, CZ + 16, CX + 1, 10, CZ + 18, OAK)
    k.flight(CX - 1, 11, CZ + 15, 'north', 4, 3, 'dark_oak_stairs', under=OLD)
    for x in range(CX - 7, CX + 8):
        for z in range(CZ + 3, CZ + 12):
            if abs(x - CX) + max(0, z - CZ - 6) < 10 and k.empty(x, 14, z) or abs(x - CX) < 7:
                k.set(x, 14, z, OAK if x % 4 else 'stripped_dark_oak_log[axis=z]')
                k.air(x, 15, z, x, 17, z) if abs(x - CX) < 4 else None
    for x in (CX - 6, CX + 6):
        for y in range(13, 3, -1):
            if not k.empty(x, y, CZ + 11):
                break
            k.set(x, y, CZ + 11, BEAM)
    for x in range(CX - 6, CX + 7):
        if abs(x - CX) > 1:
            k.set(x, 15, CZ + 11, 'dark_oak_fence')
    for x, z, y in ((CX - 2, CZ + 11, 16), (CX + 2, CZ + 11, 16), (CX - 2, CZ + 25, 6), (CX + 2, CZ + 17, 11)):
        k.set(x, y - 1, z, OAK) if y < 15 else None
        k.set(x, y, z, 'dark_oak_fence' if y < 15 else 'lantern')
        if y < 15:
            k.set(x, y + 1, z, 'lantern')
    k.set(CX + 5, 15, CZ + 9, 'campfire[lit=true]').bench(CX + 3, 15, CZ + 10, 'north', 2, 'dark_oak_stairs').set(CX - 5, 15, CZ + 9, 'barrel[facing=up]').set(CX - 6, 15, CZ + 9, 'barrel[facing=up]').set(CX - 6, 16, CZ + 9, 'barrel[facing=up]')

    # the cellars. One lamp between them
    for y in range(6, 11):
        if k.empty(CX - 9, y, CZ + 8):
            k.set(CX - 9, y, CZ + 8, 'iron_chain[axis=y]')
    k.set(CX - 9, 5, CZ + 8, GLOW).set(CX + 9, 5, CZ + 8, 'light[level=13]').set(CX, 4, CZ - 4, 'light[level=9]')
    k.crates(CX - 12, 1, CZ + 3, 7, ('barrel[facing=up]', 'barrel[facing=south]', 'composter[level=8]')).set(CX - 8, 1, CZ + 1, 'barrel[facing=south]').set(CX - 9, 1, CZ + 1, 'composter[level=7]').set(CX - 6, 1, CZ + 3, 'hay_block[axis=y]')
    for x, z in ((CX + 11, CZ + 2), (CX + 12, CZ + 4), (CX + 12, CZ + 6)):
        k.fill(x, 1, z, x, 2, z, 'dark_oak_fence').set(x, 3, z, 'hay_block[axis=y]')
    k.set(CX + 5, 1, CZ + 6, 'cauldron').set(CX + 10, 1, CZ + 1, 'barrel[facing=up]')
    k.note(CX + 7, 1, CZ + 9, 'Cellars', 'Two round cellars under the tower, side by side, the same to the centimetre. Potatoes in the left one and brooms in the right one.\n\nWe own one lamp. At night both of them are lit.', facing='south')
    k.chair(CX, 1, CZ - 6, 'south', 'pale_oak_stairs').loot(CX + 2, 1, CZ - 7, 'south', kind='barrel')
    k.note(CX - 2, 1, CZ - 5, 'Cellar 3', 'Behind the brooms. Nobody dug it. It is very quiet.\n\nYou come in with one thought and after a while there are two.', facing='south')

    # the way up, laced from side to side
    for x0, x1, z0, z1, y in ((CX - 21, CX - 9, CZ - 4, CZ + 8, 27), (CX + 16, CX + 29, CZ - 4, CZ + 7, 37), (CX - 33, CX - 20, CZ - 1, CZ + 10, 50)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1)) + (z in (z0, z1)) < 2:
                    k.set(x, y, z, OAK if (x - x0) % 4 else 'stripped_dark_oak_log[axis=z]')
                    if x in (x0, x1) or z in (z0, z1):
                        k.set(x, y + 1, z, 'dark_oak_fence')
        k.fill(x0 + 1, y - 1, z0 + 2, x1 - 1, y - 1, z0 + 2, 'dark_oak_log[axis=x]').fill(x0 + 1, y - 1, z1 - 2, x1 - 1, y - 1, z1 - 2, 'dark_oak_log[axis=x]')
    for a, b in (((CX - 11, 26, CZ + 6), (CX - 10, 17, CZ - 1)), ((CX - 19, 26, CZ + 6), (CX - 13, 21, CZ - 4)), ((CX + 17, 36, CZ + 5), (CX + 18, 29, CZ - 5)), ((CX + 28, 36, CZ + 5), (CX + 22, 31, CZ - 5)),
                 ((CX - 21, 49, CZ + 8), (CX - 25, 40, CZ - 5)), ((CX - 32, 49, CZ + 8), (CX - 27, 41, CZ - 4))):
        k.line(a, b, BEAM)
    hut(k, CX - 21, CZ - 4, CX - 14, CZ + 3, 27, 'east')
    hut(k, CX + 22, CZ - 4, CX + 29, CZ + 3, 37, 'west')
    hut(k, CX - 33, CZ - 1, CX - 26, CZ + 6, 50, 'east')
    climb(k, CX + 4, 15, CZ + 6, 'west', 13)
    k.air(CX - 9, 28, CZ + 5, CX - 9, 30, CZ + 6)
    gangway(k, (CX - 9, 28, CZ - 1), (CX + 16, 38, CZ + 4), 0.6)
    gangway(k, (CX + 16, 38, CZ - 1), (CX - 20, 51, CZ + 2), 1.4)
    gangway(k, (CX - 20, 51, CZ + 7), (CX - 7, 57, CZ + 5), 0)

    # what is in the huts: supper, sleep and arithmetic
    k.stove(CX - 20, 28, CZ - 3, 'east', 8).table(CX - 18, 28, CZ + 1, 2, 1, 'dark_oak').set(CX - 18, 29, CZ + 1, 'cake').set(CX - 17, 29, CZ + 1, 'candle[candles=2,lit=true]').chair(CX - 19, 28, CZ + 1, 'east', 'dark_oak_stairs')
    k.set(CX - 15, 28, CZ - 3, 'barrel[facing=up]').set(CX - 16, 28, CZ - 3, 'cauldron').set(CX - 15, 29, CZ - 3, 'flower_pot')
    for x, colour in ((CX + 24, 'red'), (CX + 26, 'white'), (CX + 28, 'red')):
        k.bed(x, 38, CZ - 2, 'north', colour)
    k.set(CX + 25, 38, CZ - 3, 'barrel[facing=up]').set(CX + 25, 39, CZ - 3, 'candle[candles=1,lit=true]').set(CX + 27, 38, CZ - 3, 'barrel[facing=up]').set(CX + 27, 39, CZ - 3, 'flower_pot').crates(CX + 27, 38, CZ + 2, 3)
    for i, x in enumerate(range(CX - 32, CX - 26)):         # a stroke to a rib and every fifth one across
        k.fill(x, 51, CZ - 1, x, 54, CZ - 1, PALE)
        if i % 2 == 0:
            k.fill(x, 52, CZ - 1, x, 53, CZ - 1, INK)
    k.desk(CX - 32, 51, CZ + 1, 'east', 3, 'dark_oak', ('white_carpet', 'candle[candles=3,lit=true]', 'white_carpet')).chair(CX - 30, 51, CZ + 2, 'west', 'dark_oak_stairs').fill(CX - 31, 51, CZ + 5, CX - 28, 52, CZ + 5, {'bookshelf': 3, 'barrel[facing=north]': 1})
    for x, y, z in ((CX - 17, 28, CZ), (CX + 25, 38, CZ + 1), (CX - 29, 51, CZ + 3)):
        hung(k, x, y + 3, z)
    # The count, where the ones on the ground can read it.
    for text, x, y, z in (('212', CX - 33, 43, CZ + 10), ('190', CX + 17, 30, CZ + 7)):
        lit, wide = pixels(text)
        k.fill(x, y - 1, z, x + wide + 1, y + 5, z, PALE)
        for u, v in lit:
            k.set(x + 1 + u, y + 4 - v, z, INK)
        for q in (x, x + wide + 1):
            k.set(q, y + 6, z, 'dark_oak_fence')

    # the cabin that hangs between the tips
    MZ = CZ + 5
    for y, r in ((51, 1.0), (52, 1.8), (53, 3.0), (54, 4.2), (55, 5.3), (56, 6.6)):
        k.disc(CX, y, MZ, r, 'stripped_dark_oak_log[axis=y]' if y in (52, 54) else OAK)
    k.set(CX, 50, MZ, 'iron_chain[axis=y]').set(CX, 49, MZ, 'iron_chain[axis=y]').set(CX, 48, MZ, GLOW)
    for x in range(CX - 7, CX + 8):
        for z in range(MZ - 7, MZ + 8):
            r, a = math.hypot(x - CX, z - MZ), int(math.atan2(z - MZ, x - CX) / TAU * 16 + 16.5)
            if r > 6.3:
                continue
            for y in range(57, 62):
                k.set(x, y, z, 'air' if r <= 5.2 else BEAM if a % 2 == 0 or y == 61 else PALE if y == 57 else 'glass_pane')
    k.disc(CX, 62, MZ, 7.4, OAK).disc(CX, 62, MZ, 7.4, 'stripped_dark_oak_log[axis=x]', inner=6.4)
    for x in range(CX - 8, CX + 9):
        for z in range(MZ - 8, MZ + 9):
            if 6.5 < math.hypot(x - CX, z - MZ) <= 7.4:
                k.set(x, 63, z, 'dark_oak_fence')
    for dx in (-4, 4):
        for dz in (-4, 4):
            k.fill(CX + dx, 63, MZ + dz, CX + dx, 67, MZ + dz, BEAM)
    for y, r in ((67, 7.0), (68, 5.8), (69, 4.4), (70, 3.0), (71, 1.6)):
        for x in range(CX - 8, CX + 9):
            for z in range(MZ - 8, MZ + 9):
                if r - 1.9 < math.hypot(x - CX, z - MZ) <= r:
                    k.set(x, y, z, 'red_wool' if int(math.atan2(z - MZ, x - CX) / TAU * 8 + 8.5) % 2 else CANVAS)
    k.fill(CX, 71, MZ, CX, 76, MZ, 'dark_oak_fence').fill(CX + 1, 75, MZ, CX + 5, 75, MZ, 'red_wool').fill(CX + 1, 74, MZ, CX + 4, 74, MZ, 'red_wool')
    k.air(CX - 7, 57, MZ - 1, CX - 5, 59, MZ + 1)
    k.spiral(CX, MZ, 57, 62, 'dark_oak_slab', BEAM, turn=0.5)
    k.fill(CX, 63, MZ, CX, 66, MZ, BEAM)
    for s in (-1, 1):
        k.line((CX + s * 18, 71, CZ + 7), (CX + s * 4, 67, MZ + 4), 'brown_wool').line((CX + s * 16, 65, CZ - 9), (CX + s * 4, 67, MZ - 4), 'brown_wool')
    # Inside: whoever wrote it down. On top: the glass, the view and what there is to take.
    k.desk(CX + 3, 57, MZ + 3, 'west', 1, 'dark_oak', ('candle[candles=3,lit=true]',)).set(CX - 1, 57, MZ - 4, 'barrel[facing=up]').set(CX + 1, 57, MZ - 4, 'cartography_table').set(CX, 57, MZ - 5, 'barrel[facing=south]').set(CX - 3, 57, MZ + 3, 'barrel[facing=up]').set(CX - 3, 58, MZ + 3, 'lantern')
    k.set(CX - 3, 57, MZ - 3, 'white_carpet').set(CX + 4, 57, MZ + 1, 'white_carpet')
    k.note(CX, 57, MZ + 4, 'Lookout Log', 'From the top we count 212 ribs to the north and 190 to the south. The head is past the end of one of them. We flipped a coin and it came down on its edge.',
           'Day 300. Climbed the rib to see where it ends. It does not end. I mean it is the same rib. It is the same rib every time.',
           'Day 301. There is a nest on the other side. Three eggs. We have counted the eggs as well. It was nice to get to the end of something.', facing='north')
    for i in range(24):
        t = i / 23
        k.ball(CX + 2, 65 + 2.6 * t, MZ + 1 + 12 * t, 0.9 if t < 0.35 else 1.25 if t < 0.7 else 1.7, 'gold_block' if t < 0.08 or 0.3 < t < 0.4 or 0.66 < t < 0.76 or t > 0.93 else INK)
    k.ball(CX + 2, 67.7, MZ + 13.2, 1.1, 'light_blue_stained_glass').fill(CX + 2, 63, MZ + 5, CX + 2, 65, MZ + 5, 'dark_oak_fence').fill(CX + 1, 63, MZ + 5, CX + 3, 63, MZ + 5, 'dark_oak_fence')
    k.loot(CX - 2, 63, MZ - 5, 'south').stand(CX + 1, 63, MZ - 5, 180, 'boughcage').set(CX - 3, 63, MZ - 4, 'barrel[facing=up]').set(CX - 3, 64, MZ - 4, 'lantern')

    # and the nest on the other side
    NX, NZ = CX + 28, CZ + 1
    for x in range(NX - 7, NX + 7):
        for z in range(NZ - 7, NZ + 8):
            for y in range(58, 66):
                d = math.hypot(math.hypot(x - NX, z - NZ) - 4.2, (y - 61) * 0.85)
                if d < 1.7 + 0.5 * math.sin(math.atan2(z - NZ, x - NX) * 7 + y) or y == 59 and math.hypot(x - NX, z - NZ) < 4:
                    if x < 74 and k.empty(x, y, z):
                        k.set(x, y, z, {'stripped_spruce_wood': 3, 'mangrove_roots': 3, 'spruce_wood': 2})
    for dx, dz in ((-1.4, -1.2), (1.5, -0.4), (-0.3, 1.8)):
        k.ball(NX + dx, 61.6, NZ + dz, 1.5, GRISTLE).set(NX + dx, 63, NZ + dz, GRISTLE)

    # the yard
    for x, z in ((14, 40), (60, 41)):
        k.ball(x, 0, z, 4.4, GROUND, squash=0.5)

    def yard(x, z):
        return ((abs(x - CX) / 27) ** 2.6 + (abs(z - 25) / 24.5) ** 2.6) ** (1 / 2.6) + 0.06 * math.sin(x * 0.42) * math.cos(z * 0.5)
    k.ground(GROUND, yard, 5)
    k.path([(CX, 48), (CX - 6, 40), (CX - 10, 31)], 2, {BARK: 4, OLD: 1}, 0).path([(CX, 48), (CX + 6, 40), (CX + 10, 31)], 2, {BARK: 4, OLD: 1}, 0)
    cart(k, CX - 14, 1, 35, 'east', 'dark_oak', ('barrel[facing=up]', 'composter[level=8]'), 'dark_oak_trapdoor')
    for x, z, high, way in ((16, 30, 8, (1, 0)), (58, 32, 6, (-1, 0.2)), (55, 12, 7, (0.3, 1)), (18, 13, 5, (0, 1))):
        shoot(k, x, z, high, way)
    beards(k, 3, 20, 2, 72, 66, 30, 0.10, 6)
    finish(k)


# 4. The Hollow

def hoop(k, cx, y, cz, wide, thick, block):
    """A lying ring."""
    n = int(wide * 9)
    for i in range(n):
        a = TAU * i / n
        k.ball(cx + wide * math.cos(a), y, cz + wide * math.sin(a), thick, block)
    return k


def blob(k, cx, cy, cz, r):
    """A tuft of pale leaves round a twig."""
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                if math.hypot(x - cx, (y - cy) * 1.4, z - cz) < r + 0.8 * math.sin(x * 1.7 + y * 2.3 + z * 1.1):
                    k.soft(x, y, z, 'pale_oak_leaves[persistent=true]')


def hollow(c):
    """A birdcage of ribs on the trunk it grew from, with its door open and its swing tied back. Whoever built the camp outside has worked out how large the bird was."""
    k = Potter(c.build('bonewood_hollow', (105, 101, 105), 'the middle of the ribcage: a cut trunk to fight on and a cage of ribs standing round it, with a door, a seed cup, a bottle and a swing. The survey came to see whether the heart '
                       'was in there. The door was open'), grain=(3.6, 2.4))
    C, F = 52, 6

    # the trunk and its roots. The face of it is the floor
    roots = ((90, 9.5, 1.0), (50, 5.5, 0.95), (20, 5, 0.8), (338, 6, 1.0), (308, 5, 0.85), (284, 4, 0.7), (256, 4, 0.7), (230, 6, 1.0), (202, 5, 0.9), (172, 5, 0.8), (130, 6, 1.0))
    cracks = ((200, 33), (322, 29), (66, 31))
    for x in range(105):
        for z in range(105):
            dx, dz = x - C, z - C
            r, a = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 360
            if r <= 37.4:
                w = math.hypot(dx - 3, dz + 2) + 0.9 * math.sin(math.radians(a) * 3 + 1) + 0.5 * math.sin(math.radians(a) * 7)
                top = HORN if r > 33.6 else BARK if w % 4.3 < 0.95 else NET if w < 7 else OLD
                split = min((r * math.sin(math.radians(min(abs(a - at - 2.4 * math.sin(r * 0.35)), 60))) if 3 < r < long and abs(a - at) < 60 else 9 for at, long in cracks), default=9)
                if split < 0.35 + r * 0.026:
                    top = AMBER
                elif r > 28 and math.sin(dx * 0.4 + 2) * math.cos(dz * 0.37) > 0.72:
                    top = MOSS
                k.fill(x, 0, z, x, F - 2, z, OLD).set(x, F - 1, z, GLOW if top == AMBER else OLD).set(x, F, z, top)
                continue
            rough = r + 0.8 * math.sin(math.radians(a) * 38) + 0.4 * math.sin(math.radians(a) * 17)
            h = F + 0.5 - max(0, rough - 38.6) * 2.6
            for at, half, long in roots:
                u = (r - 37) / (14.5 * long)
                if u < 1:
                    off = r * math.radians((a - at - 4 * math.sin(r * 0.22 + at) * u + 180) % 360 - 180)
                    w = half * (1 - 0.62 * u)
                    if abs(off) < w:
                        h = max(h, (F + 0.6) * (1 - u) ** 1.05 * math.sqrt(1 - (off / w) ** 2))
            rim = r + 2.2 * math.sin(a * 0.11 + 1) + 1.4 * math.sin(a * 0.27)
            if h < 1:
                if rim < 50.4:
                    k.set(x, 0, z, GROUND)
                continue
            h = int(h)
            k.fill(x, 0, z, x, h, z, BARK)
            if math.sin(dx * 0.31) + math.cos(dz * 0.29 + h) > 0.9 and r > 40:
                k.set(x, h, z, MOSS)
            if 38 < rough < 39.6 and h >= F and not (74 < a < 106 or 252 < a < 288 or math.sin(a * 0.35) > 0.8):
                k.set(x, F + 1, z, BARK)
    for i in range(8):                                      # knots that shine
        x, z = C + 21 * math.cos(TAU * (i + 0.5) / 8), C + 21 * math.sin(TAU * (i + 0.5) / 8)
        k.disc(x, F, z, 1.5, BARK).set(x, F, z, GLOW)
    for dx, dz in ((0, 0), (13, 0), (-13, 0), (0, 13), (0, -13)):   # there is a light but nothing is lit
        k.set(C + dx, F + 7, C + dz, 'light[level=15]')

    # the cage: ribs from the rim to a collar at the top
    def stave(a, low, high=999):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        line = [(C + 35 * ca, F + 0.6 * i, C + 35 * sa) for i in range(67)] + [(C + 35 * math.cos(math.radians(t)) * ca, 46 + 37 * math.sin(math.radians(t)), C + 35 * math.cos(math.radians(t)) * sa) for t in range(0, 85)]

        def paint(x, y, z, t, p):
            if not low <= y + 1.2 * math.sin(x * 1.9 + z * 2.3) <= high:
                return None
            inner = math.dist((x, y, z), (C, min(y, 46), C)) < math.dist(p, (C, min(p[1], 46), C)) - 0.7
            return BARK if y < F + 4 + 2 * math.sin(a * 1.7) + math.sin(x + z) or inner and t < 0.93 else HORN if t > 0.9 else MOSS if F + 4 < y < 26 and math.sin(y * 0.4 + x * 0.9 + z * 0.7 + a) > 0.9 else OLD
        bough(k, line, lambda t: 1.95 - 1.15 * t + 1.1 * max(0, 1 - t * 16), paint)
    for i in range(24):
        if i == 18:                                         # the spine is there
            continue
        if i == 13:
            stave(i * 15, 0, 17), stave(i * 15, 39, 67)
        else:                                               # every other one goes all the way up
            stave(i * 15, 27 if i == 6 else 0, 67 if i % 2 else 999)
    hoop(k, C, 28, C, 35, 1.35, HORN)
    hoop(k, C, 46, C, 35.2, 1.5, HORN)
    hoop(k, C, 66, C, 35 * math.sqrt(1 - (20 / 37) ** 2), 1.1, HORN)
    k.drum(C, 81, 84, C, 5.2, HORN, inside=HORN).drum(C, 85, 86, C, 3.2, OLD, inside=OLD)
    for i in range(80):                                     # and the ring it hangs by, or did
        a = TAU * i / 80
        k.ball(C + 5.8 * math.cos(a), 92.6 + 5.8 * math.sin(a), C, 1.45, 'calcite' if 0.2 < i / 80 < 0.3 else HORN)
    # The one that broke fell outward and makes a good way up.
    bough(k, through([(C - 35, F + 2.4, C - 8), (C - 41, F, C - 3), (C - 46, 3.4, C - 9), (C - 49.5, 0.6, C - 20)]), lambda t: 2.3 - 0.9 * t, lambda x, y, z, t, p: BARK if y < p[1] - 0.8 else OLD)

    # the door, which stands open
    HX, HZ, W, DX, DZ = C - 10.6, C + 36, 17, -math.cos(math.radians(56)), math.sin(math.radians(56))

    def leaf(u, y):
        return HX + DX * u, y, HZ + DZ * u
    for a, b, t in (((0, 9), (0, 26), 1.15), ((W, 9), (W, 22), 1.15), ((0, 9), (W, 9), 1.15), ((0, 26), (W - 5, 26.5), 1.15), ((W - 5, 26.5), (W, 22), 1.15), ((0, 17), (W, 17), 0.8)):
        k.line(leaf(*a), leaf(*b), HORN, t)
    for u in (4.2, 8.4, 12.6):
        k.line(leaf(u, 9), leaf(u, 26), OLD, 0.6)
    for y in (12, 23):
        k.line((C - 9, y, C + 34), leaf(0, y), 'calcite', 1.0).ball(*leaf(0, y), 1.9, 'calcite')
    k.line(leaf(W, 16), leaf(W + 1.6, 16), 'calcite', 0.8).line(leaf(W + 1.6, 16), leaf(W + 1.6, 13.5), 'calcite', 0.6)
    k.flight(C - 2, 1, C + 46, 'north', 6, 5, 'dark_oak_stairs', under=OAK).fill(C - 2, F, C + 38, C + 2, F, C + 40, OAK).air(C - 2, F + 1, C + 38, C + 2, F + 4, C + 40)
    for x in (C - 3, C + 3):
        for z, y in ((C + 40, F + 1), (C + 46, 1)):
            k.set(x, y - 1, z, OAK).fill(x, y, z, x, y + 1, z, 'dark_oak_fence').set(x, y + 2, z, 'lantern')

    # the foot of the spine, with the way down in it
    SZ = C - 41
    for x in range(C - 12, C + 13):
        for z in range(1, C - 30):
            for y in range(0, F + 12):
                dx, dz = abs(x - C), z - SZ
                wide = 10.8 - 0.1 * max(0, y - F) - 2.2 * max(0, y - F - 8) / 3
                if (dx / wide) ** 3 + (abs(dz) / 8.2) ** 3 > 1:
                    continue
                room = y > F and z > SZ - 7 and (dx <= 5 and y <= F + 5 or math.hypot(dx / 5.4, (y - F - 5) / 3.6) <= 1)
                eye = any(math.hypot(dx - ex, y - F - ey) < 1.35 for ex, ey in ((8, 3), (7.6, 7.4)))
                k.set(x, y, z, 'air' if room else (AMBER if dz > 5 else GLOW) if eye and dz > 2 else OAK if y == F and dx <= 5 and dz > -8 else BARK if y < F + 1 + math.sin(x * 0.9) or y == F + 8 and (x + z) % 3 else OLD)
    for z in (SZ - 5, SZ, SZ + 5):
        for x in range(C - 6, C + 7):
            for y in range(F + 1, F + 10):
                dx = abs(x - C)
                if not (dx <= 4 and y <= F + 6 or math.hypot(dx / 4.6, (y - F - 6) / 2.2) <= 1) and k.empty(x, y, z) and dx <= 5:
                    k.set(x, y, z, HORN)
    for z in (SZ - 3, SZ + 2):
        for x in (C - 6, C + 6):
            k.set(x, F + 4, z, GLOW)

    # the spine itself, a stair wound round it and the crest along the top
    line = through([(C, F + 9, SZ), (C, 30, SZ), (C, 46, SZ + 0.6), (C, 58, C - 36), (C, 69, C - 28), (C, 78, C - 16), (C, 83, C - 4)])
    bough(k, line, lambda t: (4.2 - 1.7 * max(0, t - 0.35)) * (0.88 + 0.13 * math.cos(t * len(line) * 0.5 / 5 * TAU)), lambda x, y, z, t, p: GRISTLE if math.cos(t * len(line) * 0.5 / 5 * TAU) < -0.62 else OLD)
    for i in range(0, len(line), 10):
        x, y, z = line[i]
        if y > 45:
            v = unit((0, y - 40, z - C))
            k.line((x, y, z), (x, y + v[1] * 8, z + v[2] * 8), HORN, 0.8)
            for s in (-1, 1):
                k.line((x, y, z), (x + s * 7, y + 1.5, z), OLD, 0.8)
    top = F + 11
    for y in range(top + 1, 42):
        k.disc(C, y, SZ, 7.6, 'air', inner=4.4)
    helix(k, C, SZ, 5, 7, top + 1, 41, 'dark_oak_slab', turn=-0.375, per=8, rail='dark_oak_fence', under='stripped_dark_oak_log[axis=y]')
    k.set(C - 3, top + 1, SZ - 3, OLD)
    climb(k, C + 14, F + 1, C - 36, 'north', 11)
    k.fill(C + 6, top, SZ - 7, C + 16, top, SZ - 5, OAK).fill(C + 13, top, SZ - 6, C + 16, top, SZ - 6, OAK)
    k.fill(C + 8, top + 1, SZ - 8, C + 16, top + 1, SZ - 8, 'dark_oak_fence').fill(C + 16, top + 1, SZ - 7, C + 16, top + 1, SZ - 5, 'dark_oak_fence').fill(C + 8, top, SZ - 8, C + 16, top, SZ - 8, OAK)
    for x, z in ((C + 16, SZ - 8), (C + 16, SZ - 4), (C + 13, SZ - 2)):
        y = top - 1
        while y > 0 and k.empty(x, y, z):
            k.set(x, y, z, BEAM)
            y -= 1
    k.set(C + 16, top + 2, SZ - 8, 'lantern')

    # the swing, tied back to the spine
    for x in range(C - 6, C + 1):
        for z in range(C - 37, C - 29):
            if math.hypot(x - C, z - SZ) > 4.4:
                k.set(x, 40, z, OAK).air(x, 41, z, x, 43, z)
    k.fill(C - 7, 40, C - 37, C - 7, 40, C - 30, OAK).fill(C - 7, 41, C - 37, C - 7, 41, C - 30, 'dark_oak_fence').fill(C, 41, C - 33, C, 41, C - 30, 'dark_oak_fence')
    gangway(k, (C - 3, 41, C - 30), (C - 3, 41, C - 16), 1.4)
    k.line((C - 13, 38.6, C - 14), (C + 13, 38.6, C - 14), 'stripped_dark_oak_log[axis=x]', 1.9).fill(C - 13, 40, C - 15, C + 13, 40, C - 13, 'stripped_dark_oak_log[axis=x]')
    for s in (-1, 1):
        k.line((C + s * 3, 81, C - 2), (C + s * 12, 40, C - 14), GRISTLE, 0.7)
        for x, y, z in ((9, 42, C - 34), (9, 46, C - 34), (17.5, 46, C - 30), (2, 49, SZ + 4)):
            k.line((C + s * 13, 40, C - 15), (C + s * x, y, z), 'brown_wool')
        for dx in (11, 12, 13):
            k.fill(C + s * dx, 37, C - 16, C + s * dx, 41, C - 16, 'brown_wool').fill(C + s * dx, 36, C - 15, C + s * dx, 36, C - 13, 'brown_wool').fill(C + s * dx, 37, C - 12, C + s * dx, 41, C - 12, 'brown_wool')
    k.line((C + 5, 41, C - 16), (C + 2, 47, SZ + 4), 'brown_wool').fill(C - 10, 41, C - 13, C + 10, 41, C - 13, 'dark_oak_fence').air(C - 4, 41, C - 15, C - 2, 43, C - 14)
    k.loot(C + 10, 41, C - 14, 'west').stand(C + 7, 41, C - 15, 90, 'boughcage').set(C + 10, 41, C - 15, 'barrel[facing=up]').set(C + 10, 42, C - 15, 'candle[candles=3,lit=true]')
    k.note(C - 9, 41, C - 15, 'The Swing', 'It was still moving when we got here. We tied it back to the spine with nine ropes.\n\nIt pulls.', facing='east').set(C - 10, 41, C - 14, 'barrel[facing=up]').set(C - 10, 42, C - 14, 'lantern')
    # Its bell.
    for x in range(C - 5, C + 6):
        for y in range(59, 70):
            for z in range(C - 10, C + 1):
                if math.dist((x, y, z), (C, 64, C - 5)) <= 4.4:
                    k.set(x, y, z, INK if y < 64 and min(abs(x - C), abs(z - C + 5)) < 0.6 else 'iron_block' if y == 64 else 'gold_block')
    k.fill(C, 68, C - 5, C, 70, C - 5, IRON).line((C, 71, C - 5), (C, 81, C - 2), IRON)

    # a cup of seeds in the east. The survey slept in it
    EX, EY = C + 44, 21
    for x in range(EX - 9, EX + 9):
        for y in range(EY - 9, EY + 2):
            for z in range(C - 9, C + 10):
                d = math.dist((x, y, z), (EX, EY, C))
                if d <= 7.8:
                    k.set(x, y, z, 'air' if d < 6.5 and y > 16 else OAK if d < 6.5 and y == 16 else GRISTLE if y in (17, 18) else 'calcite')
                elif y > EY - 1 and math.hypot(x - EX, z - C) < 8.6 and d < 9 and math.hypot(x - EX, z - C) > 6.6:
                    k.set(x, y, z, 'calcite')
    bough(k, through([(EX - 7, EY, C - 2), (C + 36, EY + 3, C - 2), (C + 33.6, EY + 5, C - 1), (C + 33.4, EY + 1, C)]), lambda t: 1.2, HORN)
    for sx, sz, high in ((EX + 3, C - 3, 11), (EX + 2, C + 4, 9)):
        for y in range(high + 1):
            r = 2.7 * math.sin(math.pi * (0.27 + 0.73 * y / high))
            for u in range(-3, 4):
                for v in range(-3, 4):
                    if math.hypot(u, v * 1.3) <= max(r, 0.4):
                        k.set(sx + v, 17 + y, sz + u, WHITE if abs(u) == 1 and y < high - 1 else INK)
    for x in range(EX - 9, EX - 1):                         # half a tent over the other half
        for z in range(C - 8, C + 9):
            if math.hypot(x - EX, z - C) < 8.6:
                k.soft(x, 23 + (x - EX + 9) // 3, z, GREY if z % 4 == 0 else CANVAS)
    for z in (C - 6, C + 6):
        k.fill(EX - 2, 17, z, EX - 2, 25, z, 'dark_oak_fence')
    k.fill(C + 33, F, C + 15, C + 40, F, C + 17, OAK).air(C + 34, F + 1, C + 15, C + 40, F + 3, C + 17)
    climb(k, C + 38, F + 1, C + 14, 'north', 10)
    k.fill(C + 40, F + 1, C + 16, C + 40, F + 1, C + 17, 'dark_oak_fence').set(C + 40, F + 2, C + 17, 'lantern')
    k.fill(C + 37, 16, C + 1, C + 40, 16, C + 4, OAK).air(C + 37, 17, C + 2, C + 41, 19, C + 4).fill(C + 37, 17, C + 4, C + 37, 17, C + 1, 'dark_oak_fence')
    k.bed(EX - 3, 17, C - 4, 'north', 'red').bed(EX - 1, 17, C - 4, 'north', 'white').set(EX - 2, 17, C - 5, 'barrel[facing=up]').set(EX - 2, 18, C - 5, 'candle[candles=2,lit=true]').table(EX - 1, 17, C + 3, 2, 1, 'dark_oak').set(EX, 18, C + 3, 'white_carpet')
    k.note(EX - 2, 17, C + 5, 'Seed Cup', 'We sleep in the cup. It is dry and out of the wind. The seeds are as long as a bed.\n\nTwo of them are cracked open and the shells are clean.', facing='north')
    hung(k, EX - 3, 19, C)

    # and something to drink in the west
    BX, BZ = C - 43.5, C + 4.6
    for x in range(int(BX) - 7, int(BX) + 8):
        for z in range(int(BZ) - 7, int(BZ) + 8):
            r = math.hypot(x - BX, z - BZ)
            for y in range(8, 46):
                wide = 4.9 if 17 <= y <= 41 else 4.9 * math.sqrt(max(0, 1 - ((y - 41) / 4.6) ** 2)) if y > 41 else 2.6 if y < 13 else 2.0 + (y - 13) * 0.75
                if r > wide:
                    continue
                skin = r > wide - 1.1 or y > 43
                k.set(x, y, z, HORN if y < 13 else (AMBER if skin else GLOW if r < 1.2 else AMBER) if y < 35 else 'white_stained_glass' if skin else 'air')
    for y in (20, 38):
        hoop(k, BX, y, BZ, 5.5, 0.8, HORN)
        k.line((BX + 5, y, BZ - 1), (C - 35, y, C), HORN, 0.7).line((BX + 5, y, BZ + 1), (C - 33.8, y, C + 9), HORN, 0.7)
    bough(k, through([(BX, 9, BZ), (BX + 3, 8.6, BZ), (BX + 7, 10, BZ), (BX + 10.4, 9.4, BZ)]), lambda t: 1.35 - 0.3 * t, HORN)
    k.set(BX + 11, 8, BZ, AMBER).disc(BX + 11, F, BZ, 1.6, AMBER)

    # the only one it lost
    P0, P1 = (C + 27, C + 51), (C + 51, C + 23)
    long = math.dist(P0, P1)
    ax, az = (P1[0] - P0[0]) / long, (P1[1] - P0[1]) / long
    for x, z in (P0, P1):
        k.disc(x, 0, z, 3.2, GROUND)
    for i in range(int(long * 3) + 1):
        t = i / (long * 3)
        wide = 0 if t < 0.14 else 5.6 * math.sin(min(1, (t - 0.14) / 0.3) * math.pi / 2) * (1 - max(0, t - 0.62) / 0.38) ** 0.55
        for j in range(-20, 21):
            v = j / 20 * wide
            lean = t - abs(v) * 0.022                       # the barbs run forward
            gap = lean % 0.21 < 0.022 and abs(v) > 1.6 + 2 * math.sin(lean * 60) or abs(v) > wide - 0.8 and int(lean * 60) % 3 == 0
            if gap:
                continue
            x, z = P0[0] + ax * long * t - az * v, P0[1] + az * long * t + ax * v
            y = 8.6 * math.sin(math.pi * min(1, t * 1.04)) ** 0.8 - 0.07 * v * v
            if y < 0.5:
                continue
            k.set(x, y, z, 'pink_wool' if t < 0.27 else 'red_wool' if int(lean * 34) % 4 else 'red_concrete')
    for i in range(int(long * 2.7)):
        t = i / (long * 3)
        x, z, y = P0[0] + ax * long * t, P0[1] + az * long * t, 8.6 * math.sin(math.pi * min(1, t * 1.04)) ** 0.8
        k.set(x, y, z, WHITE).set(x, y + 1, z, WHITE)

    # the last camp, and what they wrote before one of them went in
    tent(k, C - 32, C + 37, 8, 3, 1, open_at=0)
    tent(k, C - 41, C + 30, 8, 3, 1, open_at=0)
    for x, z in ((C - 32, C + 37), (C - 41, C + 30)):
        k.fill(x - 3, 0, z, x + 3, 0, z + 8, GROUND)
        k.bed(x, 1, z + 3, 'north', 'red' if x == C - 32 else 'white').set(x + 1, 1, z + 2, 'lantern')
    k.set(C - 31, 1, C + 48, 'campfire[lit=true]').bench(C - 32, 1, C + 50, 'north', 3, 'dark_oak_stairs').crates(C - 38, 1, C + 42, 5)
    k.disc(C - 31, 0, C + 48, 3.4, GROUND)
    k.loot(C - 6, F + 1, C + 34, 'north')
    k.note(C + 5, F + 1, C + 34, 'Last Entry', 'We found the middle. It is hollow. Somebody has to go in and check the heart is not here either. It is my turn.',
           'It is not here. There is a light but nothing is lit. Do not stand still in here. It is gentle about it and then it is not.', facing='south')
    k.note(C + 5, F + 1, C + 39, 'The Door', 'It has a door. The bars are nine metres apart and we walk in and out between them.\n\nThe hinges grew there. They are worn.', facing='south')

    # leaves at the shoulder of it, since it is still a tree as far as it knows
    for i, t in ((1, 30), (3, 44), (4, 27), (8, 38), (10, 30), (11, 50), (14, 34), (16, 46), (20, 32), (22, 48)):
        a, t = math.radians(i * 15), math.radians(t)
        blob(k, C + 36 * math.cos(t) * math.cos(a), 47 + 37 * math.sin(t), C + 36 * math.cos(t) * math.sin(a), 3.1)
    k.lair((C, F + 1, C), (C, F + 1, SZ - 2))
    beards(k, 4, 24, 4, 100, 82, 100, 0.05, 6)
    finish(k)


# 5. The Molar

ENAMEL, PINK, KNIT = 'smooth_quartz', 'pink_concrete', 'pink_wool'


def molar(c):
    """One tooth with nobody round it. A dentist moved in, since the rest of the mouth cannot be far."""
    k = Potter(c.build('bonewood_molar', (84, 54, 52), 'one back tooth, as high as a church, standing on its roots with nothing else of the mouth anywhere near. A dentist set up practice in it and is waiting for the patient. The gum is knitted'),
               grain=(3.0, 2.2))
    CX, CZ, LOW, UP, TOP = 27, 20, 18, 26, 35

    # the tooth
    heights = ((14, 0.66), (17, 0.72), (20, 0.88), (24, 0.99), (29, 1.0), (34, 0.95), (38, 0.86), (42, 0.74))

    def lump(dx, dz):
        """How high a cusp stands over the furrows."""
        return 6 * max(0, 1 - (abs(dx) - 7) ** 2 / 31 - (abs(dz) - 6) ** 2 / 25)

    def crown(x, y, z):
        """How deep in the crown a point lies, under 0 when it is outside."""
        if not 14 <= y <= 42:
            return -9
        for (a, p), (b, q) in zip(heights, heights[1:]):
            if a <= y <= b:
                f = p + (q - p) * (y - a) / (b - a)
        dx, dz = x - CX, z - CZ
        rx, rz = 15.6 * f - (1.1 * math.exp(-(dz / 1.8) ** 2) if y > 25 else 0), 13.6 * f - (1.1 * math.exp(-(dx / 1.8) ** 2) if y > 25 else 0)
        s = ((abs(dx) / rx) ** 3 + (abs(dz) / rz) ** 3) ** (1 / 3)
        return min((1 - s) * rz, TOP + lump(dx, dz) + 0.6 - y)
    # Three roots: a straight one with its canal and two that go their own way.
    RX, RZ = CX - 8, CZ + 4

    def root(x, y, z, t, p):
        old = math.sin(y * 0.31 + x * 0.5) + 0.6 * math.sin(z * 0.6 + y * 0.12)
        return BARK if y < 2.5 + old or old > 1.28 else NET if old < -1.3 else OLD
    for points, r0, r1 in (([(RX, 19, RZ), (RX, 10, RZ), (RX - 0.6, 0, RZ + 0.5)], 5.4, 4.9), ([(CX + 7, 19, CZ + 4), (CX + 9.5, 10, CZ + 6), (CX + 14, 0, CZ + 8)], 5.6, 2.9), ([(CX + 1, 19, CZ - 4), (CX, 10, CZ - 8), (CX - 2, 0, CZ - 14)], 5.8, 3.1)):
        bough(k, through(points), lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t, root)
    for x in range(CX - 17, CX + 18):
        for z in range(CZ - 15, CZ + 16):
            for y in range(14, 43):
                d = crown(x, y, z)
                if d < 0:
                    continue
                dx, dz = x - CX, z - CZ
                gold = dx > 1.5 and dz < -1.5 and y >= TOP
                top = TOP + lump(dx, dz) - y
                if LOW < y < UP and d > 2.3 or UP < y < 33 and d > 2.3 or gold and y > TOP and d > 1.6 and top > 1.2:
                    k.set(x, y, z, 'air')
                elif y in (LOW, UP) and d > 2.3:
                    k.set(x, y, z, 'cherry_planks' if (x + 40) % 4 else 'stripped_cherry_log[axis=z]')
                elif gold:
                    k.set(x, y, z, 'gold_block')
                elif lump(dx, dz) < 0.9 and top < 1.6 and y >= TOP - 1 and max(abs(dx) / 13, abs(dz) / 11) < 1:
                    k.set(x, y, z, AMBER if y >= TOP else GLOW)
                elif 1.3 < d <= 2.3 and LOW < y < 33:
                    k.set(x, y, z, PINK if y < UP and (y - LOW) < 3 else 'white_concrete')
                else:
                    k.set(x, y, z, OLD if y < 20 + 1.3 * math.sin(math.atan2(dz, dx) * 5) else ENAMEL)

    # the hole it is lived in through
    HX, HY = CX + 6, 30.5
    for x in range(HX - 8, HX + 9):
        for y in range(UP - 1, UP + 13):
            for z in range(CZ + 6, CZ + 16):
                f = math.hypot(x - HX, (y - HY) * 1.05)
                edge = 5.2 + 0.7 * math.sin(math.atan2(y - HY, x - HX) * 5 + 1)
                if crown(x, y, z) < 0 or y <= UP and f < edge:
                    continue
                if f < edge:
                    k.set(x, y, z, 'air')
                elif f < edge + 1.5:
                    k.set(x, y, z, 'black_terracotta' if f < edge + 0.6 else 'brown_terracotta')
    k.fill(HX - 4, UP, CZ + 11, HX + 4, UP, CZ + 17, OAK).air(HX - 3, UP + 1, CZ + 13, HX + 3, UP + 3, CZ + 17)
    for x in range(HX - 4, HX + 5):
        k.set(x, UP + 1, CZ + 17, 'dark_oak_fence')
    for x in (HX - 4, HX + 4):
        for z in range(CZ + 13, CZ + 17):
            if crown(x, UP + 1, z) < 0:
                k.set(x, UP + 1, z, 'dark_oak_fence')
        k.line((x, UP - 1, CZ + 16), (x, UP - 5, CZ + 12), BEAM)
    k.set(HX - 4, UP + 1, CZ + 17, 'dark_oak_log[axis=y]').set(HX - 4, UP + 2, CZ + 17, 'potted_pink_tulip').set(HX + 4, UP + 1, CZ + 17, 'dark_oak_log[axis=y]').set(HX + 4, UP + 2, CZ + 17, 'lantern')

    # a gum for it, knitted, and what it was knitted from
    for x in range(CX - 19, CX + 20):
        for z in range(CZ - 17, CZ + 18):
            a = math.atan2(z - CZ, x - CX)
            for y in range(13, 23):
                wave = 17.4 + 1.2 * math.cos(a * 4)
                d = crown(x, max(14, y), z)
                if -2.3 * math.sqrt(max(0, 1 - ((y - wave) / 3.4) ** 2)) - 0.25 < d < 0 and k.empty(x, y, z):
                    k.set(x, y, z, 'magenta_wool' if y - wave > 1.6 or y - wave < -2.4 else CANVAS if abs(y - wave + 0.4) < 0.5 else KNIT)
    k.ball(CX + 20, 3.6, CZ + 20, 4.2, KNIT)
    for x in range(CX + 15, CX + 26):
        for y in range(0, 9):
            for z in range(CZ + 15, CZ + 26):
                if 3.3 < math.dist((x, y, z), (CX + 20, 3.6, CZ + 20)) <= 4.3 and abs((x - CX - 20) * 0.5 + (y - 3.6) * 0.8 + (z - CZ - 20) * 0.3) % 3 < 0.8:
                    k.set(x, y, z, 'magenta_wool')
    for a, b in (((CX + 28, 17, CZ + 18), (CX + 17, 2, CZ + 21)), ((CX + 13, 17, CZ + 23), (CX + 23, 2, CZ + 19))):
        k.line(a, b, OAK, 0.5).ball(*a, 1.5, RED)
    k.line((CX + 18, 7, CZ + 18), (CX + 12, 15, CZ + 9), KNIT)

    # the root canal, the way everybody goes in
    k.spiral(RX, RZ, 1, LOW, 'smooth_quartz_slab', 'pink_concrete', turn=0.25)
    for y in range(1, LOW):
        for x in range(RX - 4, RX + 5):
            for z in range(RZ - 4, RZ + 5):
                if 2.4 < math.hypot(x - RX, z - RZ) < 3.5:
                    k.set(x, y, z, PINK if (x + z + y // 3) % 4 else 'red_terracotta')
    k.air(RX - 1, 1, RZ + 2, RX + 1, 3, RZ + 7).fill(RX - 2, 1, RZ + 5, RX - 2, 4, RZ + 5, ENAMEL).fill(RX + 2, 1, RZ + 5, RX + 2, 4, RZ + 5, ENAMEL).fill(RX - 2, 4, RZ + 5, RX + 2, 5, RZ + 5, ENAMEL)
    for y in (6, 12):
        k.set(RX + 3, y, RZ, GLOW).set(RX - 3, y + 3, RZ, GLOW)
    # The sign over the door: the thing itself.
    for v, row in enumerate(('.###.###.', '#########', '#########', '#########', '.#######.', '.###.###.', '.##...##.', '.##...##.')):
        for u, ch in enumerate(row):
            if ch == '#':
                k.set(RX - 4 + u, 14 - v, RZ + 7, 'white_concrete' if v < 5 else OLD)
    k.fill(RX, 12, RZ + 5, RX, 12, RZ + 6, BEAM)

    # downstairs: a room full of chairs and nobody
    for x, z, way in ((CX - 3, CZ + 7, 'north'), (CX - 1, CZ + 7, 'north'), (CX + 1, CZ + 7, 'north'), (CX + 3, CZ + 7, 'north'), (CX + 5, CZ + 6, 'north'), (CX + 9, CZ + 2, 'west'), (CX + 9, CZ, 'west'), (CX - 9, CZ - 2, 'east'), (CX - 9, CZ - 4, 'east')):
        k.chair(x, LOW + 1, z, way, 'quartz_stairs')
    k.table(CX, LOW + 1, CZ + 2, 3, 2, 'cherry').set(CX, LOW + 2, CZ + 2, 'pink_carpet').set(CX + 2, LOW + 2, CZ + 3, 'white_carpet').set(CX + 1, LOW + 2, CZ + 2, 'potted_pink_tulip')
    k.fill(CX - 4, LOW + 1, CZ - 5, CX, LOW + 1, CZ - 5, 'quartz_block').set(CX - 4, LOW + 2, CZ - 5, 'bell[attachment=floor,facing=south]').set(CX, LOW + 2, CZ - 5, 'candle[candles=3,lit=true]').chair(CX - 2, LOW + 1, CZ - 6, 'south', 'cherry_stairs')
    k.fill(CX - 4, LOW + 3, CZ - 8, CX, LOW + 7, CZ - 8, INK)
    for u, v in pixels('1')[0]:
        k.set(CX - 3 + u, LOW + 7 - v, CZ - 8, WHITE)
    k.note(CX - 2, LOW + 1, CZ - 4, 'Appointments', '9.00 The mouth.\n9.30 The mouth.\n10.00 The mouth.\n\nIt is late. We are not worried. A tooth like that does not go anywhere alone.', facing='south')
    k.spiral(CX + 6, CZ - 3, LOW + 1, UP, 'smooth_quartz_slab', 'stripped_cherry_log[axis=y]', turn=0.5)
    for x, z in ((CX - 4, CZ + 1), (CX + 4, CZ + 4), (CX - 1, CZ - 3)):
        hung(k, x, UP - 3, z)

    # upstairs: the chair, kept warm
    k.set(HX, UP + 1, CZ + 5, 'quartz_block').set(HX, UP + 1, CZ + 6, 'smooth_quartz_stairs[facing=north]').set(HX, UP + 2, CZ + 4, 'pink_wool').set(HX, UP + 1, CZ + 4, 'quartz_block').set(HX, UP + 1, CZ + 7, 'smooth_quartz_slab[type=bottom]')
    k.set(HX - 1, UP + 1, CZ + 5, 'smooth_quartz_stairs[facing=west]').set(HX + 1, UP + 1, CZ + 5, 'smooth_quartz_stairs[facing=east]')
    k.fill(HX + 3, UP + 1, CZ + 4, HX + 3, UP + 5, CZ + 4, 'iron_bars').fill(HX + 1, UP + 5, CZ + 4, HX + 2, UP + 5, CZ + 4, 'iron_bars').set(HX, UP + 5, CZ + 4, GLOW)
    k.set(HX + 3, UP + 1, CZ + 6, 'grindstone[face=floor,facing=west]').set(HX - 3, UP + 1, CZ + 5, 'water_cauldron[level=3]').set(HX - 3, UP + 1, CZ + 4, 'quartz_block').set(HX - 3, UP + 2, CZ + 4, 'potted_pink_tulip')
    for i, x in enumerate(range(CX - 4, CX + 5)):           # a shelf of what has been filled so far
        k.set(x, UP + 1, CZ - 10, 'quartz_block' if i % 3 else 'barrel[facing=south]').set(x, UP + 2, CZ - 10, ('calcite', 'white_candle[candles=2,lit=false]', 'bone_block[axis=y]')[i % 3])
    for v, row in enumerate(('.#.......#.', '.#.......#.', '..#.....#..', '...#####...')):
        for u, ch in enumerate(row):
            k.set(CX - 5 + u, UP + 6 - v, CZ - 11, INK if ch == '.' else 'gold_block' if (u, v) == (9, 1) else GREY)
    k.set(CX - 12, UP + 1, CZ - 3, 'smoker[facing=east,lit=true]').set(CX - 12, UP + 1, CZ - 4, 'barrel[facing=up]').set(CX - 12, UP + 2, CZ - 4, 'potted_pink_tulip').set(CX - 12, UP + 1, CZ - 2, 'quartz_block').set(CX - 12, UP + 2, CZ - 2, 'candle[candles=3,lit=true]')
    k.fill(CX + 12, UP + 1, CZ - 4, CX + 12, UP + 2, CZ - 2, 'bookshelf').table(CX + 1, UP + 1, CZ - 4, 2, 2, 'cherry').set(CX + 1, UP + 2, CZ - 4, 'white_carpet').set(CX + 2, UP + 2, CZ - 3, 'candle[candles=2,lit=true]').chair(CX + 1, UP + 1, CZ - 6, 'south', 'cherry_stairs')
    k.bed(CX - 11, UP + 1, CZ + 3, 'west', 'pink').set(CX - 11, UP + 1, CZ + 4, 'barrel[facing=up]').set(CX - 11, UP + 2, CZ + 4, 'lantern').set(CX - 9, UP + 1, CZ + 7, 'loom[facing=north]').set(CX - 7, UP + 1, CZ + 8, KNIT).set(CX - 8, UP + 1, CZ + 8, 'magenta_wool')
    k.note(CX, UP + 1, CZ + 3, 'Findings', 'One molar, upper left. Worn flat along one side, so it has been in use. The hole is ours by now.\n\nIt was warm when we moved in. It is still warm.', facing='south')
    k.spiral(CX - 6, CZ, UP + 1, TOP, 'smooth_quartz_slab', 'stripped_cherry_log[axis=y]', turn=0.0)
    for x, z in ((CX + 1, CZ - 4), (CX - 2, CZ + 7), (CX + 10, CZ + 1)):
        hung(k, x, UP + 4, z)

    # on top, between the cusps
    k.air(CX - 9, TOP + 1, CZ - 1, CX - 2, TOP + 4, CZ + 1)
    k.air(CX + 2, TOP + 1, CZ - 6, CX + 6, TOP + 3, CZ - 5)
    k.loot(CX + 8, TOP + 1, CZ - 7, 'west').stand(CX + 6, TOP + 1, CZ - 8, 180, 'boughcage').set(CX + 9, TOP + 1, CZ - 5, 'lantern')
    k.note(CX + 1, TOP + 1, CZ - 5, 'The Gold One', 'The back corner was gold when we came. It is very good work.\n\nSo somebody has been in here before us and it held still for him.', facing='south')
    k.set(CX - 3, TOP + 5, CZ - 6, 'dark_oak_fence').line((CX - 5, TOP + 7, CZ + 5), (CX - 5, TOP + 7, CZ - 5), 'dark_oak_fence')
    for z in (CZ - 3, CZ, CZ + 2):                          # coats
        k.fill(CX - 5, TOP + 5, z, CX - 5, TOP + 6, z, CANVAS)
    k.bench(CX + 3, TOP + 1, CZ + 1, 'south', 2, 'cherry_stairs')

    # the brush
    FX, FZ, DX, DY = CX + 51, CZ - 3, -0.66, 0.75
    for i in range(0, 121):
        t = i / 2
        half = 2.7 - 0.9 * max(0, 1 - t / 3) if t < 26 else 2.7 - 1.5 * min(1, (t - 26) / 6) if t < 44 else 2.9 - 1.2 * max(0, 1 - (t - 44) / 2) - 1.2 * max(0, (t - 58) / 2)
        for j in range(-6, 7):
            w = j / 2
            if abs(w) > half:
                continue
            for n in (-0.9, 0, 0.9):
                k.soft(FX + DX * t - DY * n, 0.6 + DY * t + DX * n, FZ + w, WHITE if 5 < t < 25 and abs(w) < 1.2 and n < 0 else 'light_blue_concrete')
            if 45.5 < t < 59 and int(t * 2) % 5 < 4 and abs(w) < 2.7:
                for q in range(3, 14):
                    k.soft(FX + DX * t - DY * q / 2, 0.6 + DY * t + DX * q / 2, FZ + w, 'light_blue_wool' if 49 < t < 55.5 else CANVAS)

    # the mirror, which shows what it is held up to
    MX, MY, MZ = CX - 23, 24, CZ + 12
    k.line((MX - 1, 0, MZ + 7), (MX - 1, MY - 5, MZ + 2), 'polished_deepslate', 0.7)
    for y in range(MY - 8, MY + 9):
        for z in range(MZ - 8, MZ + 9):
            r = math.hypot(y - MY, z - MZ)
            if r <= 7.6:
                k.set(MX - 1, y, z, 'polished_deepslate').set(MX, y, z, 'polished_deepslate' if r > 6.4 else 'light_blue_concrete')
    for v, row in enumerate(('.##.##.', '#######', '#######', '#######', '.#####.', '.##.##.', '.#...#.')):
        for u, ch in enumerate(row):
            if ch == '#':
                k.set(MX, MY + 3 - v, MZ + 3 - u, WHITE if v < 4 else 'pink_concrete' if v == 4 else OLD)

    # the queue
    k.fill(RX - 7, 0, CZ + 16, RX + 7, 0, CZ + 28, ENAMEL).fill(RX - 1, 0, RZ + 2, RX + 1, 0, CZ + 30, ENAMEL)
    for i, z in enumerate((CZ + 16, CZ + 20, CZ + 24, CZ + 28)):
        x0, x1 = ((RX - 7, RX + 7), (RX - 7, RX + 4), (RX - 4, RX + 7), (RX - 7, RX + 7))[i]
        for x in range(x0, x1 + 1):
            if i in (0, 3) and abs(x - RX) < 2:
                continue
            k.set(x, 0, z, PINK).set(x, 1, z, 'polished_blackstone_wall' if (x - RX) % 3 == 1 or x in (x0, x1) else 'iron_chain[axis=x]')
    for x in (RX - 7, RX + 7):
        for z in range(CZ + 17, CZ + 28):
            k.set(x, 0, z, PINK).set(x, 1, z, 'polished_blackstone_wall' if (z - CZ) % 4 == 0 else 'iron_chain[axis=z]')
    k.bench(CX - 1, 1, CZ + 3, 'south', 3, 'cherry_stairs').bench(CX + 3, 1, CZ - 2, 'south', 3, 'cherry_stairs').set(CX + 2, 1, CZ + 3, 'potted_pink_tulip')
    for x, z in ((RX - 3, CZ + 14), (RX + 3, CZ + 30)):
        k.fill(x, 1, z, x, 3, z, 'dark_oak_fence').set(x, 4, z, 'lantern')
    for x, z in ((CX, CZ), (CX + 4, CZ + 8)):
        hung(k, x, 9, z, 4)

    def yard(x, z):
        return ((abs(x - CX + 1) / 27) ** 2.8 + (abs(z - 25) / 26) ** 2.8) ** (1 / 2.8) + 0.06 * math.sin(x * 0.42) * math.cos(z * 0.5)
    k.ground(GROUND, yard, 5)
    k.disc(FX, 0, FZ, 4.2, GROUND).disc(FX - 6, 0, FZ + 1, 3.4, GROUND)
    for x, z, high, way in ((8, 10, 6, (1, 0)), (44, 32, 7, (-1, 0.3)), (40, 5, 5, (0, 1))):
        shoot(k, x, z, high, way)
    finish(k)


# 6. The Wishbone

BLUE = 'blue_concrete'


def vine(k, middle, r0, r1, y0, y1, start, per, slab, rail=None):
    """A winding stair in half steps round a limb that leans, turning against the clock. middle(y) is where the limb is at a height, start the angle of the first step in whole turns
    (east 0, south .25) and per how much it rises in a turn. Somebody arrives on it standing at y1."""
    laid = {}
    for n in range(int(2 * (y1 - y0))):
        h = y0 + n / 2
        cx, cz = middle(h)
        for x in range(math.floor(cx - r1 - 1), math.ceil(cx + r1 + 1) + 1):
            for z in range(math.floor(cz - r1 - 1), math.ceil(cz + r1 + 1) + 1):
                r = math.hypot(x - cx, z - cz)
                if not r0 <= r <= r1 + (1 if rail else 0):
                    continue
                a = (start - math.atan2(z - cz, x - cx) / TAU) % 1 * per * 2
                if (a - n + 0.15) % (2 * per) < 1.3 and all(abs(m - n) > 6 for m in laid.get((x, z), ())):
                    laid.setdefault((x, z), []).append(n)
                    y = y0 + n // 2
                    for q in range(1, 4):
                        k.set(x, y + q, z, 'air')
                    if r > r1:
                        k.set(x, y, z, OAK).set(x, y + 1, z, rail)
                    else:
                        k.set(x, y, z, slab + '[type=%s]' % ('top' if n % 2 else 'bottom'))
    return laid


def wishbone(c):
    """A wishbone as high as a church and a house on each side that pulls at it. Neither has let go."""
    k = Potter(c.build('bonewood_wishbone', (89, 68, 40), 'a wishbone as high as a church with a crew at each leg. Whoever gets the longer half gets the wish, so they dug in and pulled, for years, until the houses came off '
                       'their foundations. Each of them goes up at night and mends the crack so that it is not over'), grain=(3.2, 2.2))
    CX, CZ = 44, 18

    # the bone
    leg = through([(u, y, 0) for u, y in ((13.5, 0), (15.8, 8), (17.3, 17), (17.2, 26), (14.6, 34.2), (10, 38.8), (5, 43.8), (1, 47.5))])

    def lean(y):
        """How far from the middle a leg is at a height."""
        return min(leg, key=lambda p: abs(p[1] - y))[0]
    for s in (-1, 1):
        def bone(x, y, z, t, p):
            old = math.sin(x * 0.35 + y * 0.22) + 0.6 * math.sin(z * 0.7 + y * 0.13)
            inner = (p[0] - x) * s * min(1, (1 - t) * 2.4) + (p[1] - y) * min(1, t * 1.4)
            return BARK if inner > 2.9 or y < 2.4 + old or old > 1.46 else MOSS if y < 10 and old < -1.25 else OLD
        bough(k, [(CX + s * u, y, CZ) for u, y, _ in leg], lambda t: 4.3 + 1.2 * max(0, 1 - t * 12) - 0.6 * max(0, t * 2 - 1), bone)

    def knob(x, y, z):
        return ((x - CX) / 8.4) ** 2 + ((y - 49) / 8.4) ** 2 + ((z - CZ) / 4.4) ** 4
    for x in range(CX - 9, CX + 10):
        for y in range(40, 59):
            for z in range(CZ - 5, CZ + 6):
                if knob(x, y, z) <= 1:
                    k.set(x, y, z, BARK if y < 43 + 0.6 * math.sin(x * 0.8) else OLD)
    beards(k, CX - 20, 30, CZ - 5, CX + 20, 47, CZ + 5, 0.05, 6)

    # the crack in it and what they did about it
    for z in (CZ + 4, CZ + 3, CZ - 4, CZ - 3):
        x = CX
        for i, y in enumerate(range(58, 39, -1)):
            x += (0, 1, 1, 0, -1, -1, -1, 0, 1, 1)[i % 10]
            for q in (0, 1) if i % 5 == 2 else (0,):
                if knob(x + q, y, z) <= 1:
                    k.set(x + q, y, z, AMBER if abs(z - CZ) == 4 else GLOW)
    for turn in (1, -1):                                    # one on the front and one on the back
        for x in range(CX - 9, CX + 10):
            for y in range(40, 60):
                a, b = ((x - CX) * turn + y - 49) * 0.707, ((x - CX) * turn - y + 49) * 0.707
                if math.hypot(max(0, abs(a) - 5.6), b) > 2.7:
                    continue
                z = 5
                while z > 0 and knob(x, y, CZ + z) > 1:
                    z -= 1
                if z > 0:
                    k.set(x, y, CZ + turn * (z + 1), CANVAS if abs(a) < 2.5 else 'pink_terracotta' if round(a * 2) % 5 == 0 and round(b * 2) % 4 == 0 else 'cherry_planks')

    # red goes up by its stair, tidy, twice round the leg
    k.fill(CX - 24, 34, CZ - 2, CX - 18, 34, CZ + 2, OAK)
    for z in (CZ - 2, CZ + 2):
        k.line((CX - 24, 33, z), (CX - 20, 27, z), BEAM)
    vine(k, lambda y: (CX - lean(y), CZ), 4.7, 7.2, 1, 35, 0.25, 19.4, 'dark_oak_slab', 'dark_oak_fence')
    for x in range(CX - 24, CX - 21):
        k.set(x, 35, CZ + 2, 'dark_oak_fence')
    for z in range(CZ - 1, CZ + 3):
        k.set(CX - 24, 35, z, 'dark_oak_fence')
    k.set(CX - 24, 36, CZ + 2, 'lantern')
    climb(k, CX - 19, 35, CZ - 1, 'east', 12, 3)
    climb(k, CX + 19, 35, CZ + 1, 'west', 12, 3)

    # blue goes up inside, by ladder, through the rooms it lives in
    def shell(y, r):
        return [(x, z) for x in range(CX + 8, CX + 26) for z in range(CZ - 5, CZ + 6) if math.hypot(x - CX - lean(y), z - CZ) <= r]
    floors = (0, 7, 14, 21, 28)
    for i, f in enumerate(floors):
        for x, z in shell(f, 3.5):
            k.set(x, f, z, PALE)
        for y in range(f + 1, f + 7 if i < 4 else 33):
            for x, z in shell(y, 2.95):
                k.set(x, y, z, 'air')
    at = [round(CX + lean(f + 7)) + (-1, 1)[i % 2] for i, f in enumerate(floors[:4])]
    for i, f in enumerate(floors[:4]):
        k.ladder(at[i], CZ - 3, f + 1, f + 7, 'south', OLD).air(at[i], f + 1, CZ - 2, at[i], f + 6, CZ - 2).air(at[i], f + 8, CZ - 2, at[i], f + 9, CZ - 2).air(at[i], f + 8, CZ - 3, at[i], f + 9, CZ - 3)
    k.fill(CX + 18, 34, CZ - 2, CX + 24, 34, CZ + 2, OAK).ladder(CX + 20, CZ, 29, 34, 'west', BEAM).air(CX + 20, 35, CZ, CX + 20, 37, CZ)
    for x in range(CX + 21, CX + 25):
        k.set(x, 35, CZ + 2, 'dark_oak_fence').set(x, 35, CZ - 2, 'dark_oak_fence')
    k.fill(CX + 24, 35, CZ - 1, CX + 24, 35, CZ + 1, 'dark_oak_fence').set(CX + 24, 36, CZ + 2, 'lantern')
    for z in (CZ - 2, CZ + 2):
        k.line((CX + 24, 33, z), (CX + 20, 27, z), BEAM)
    for f in floors[1:]:                                    # one window to each room, towards the front
        x = round(CX + lean(f + 3))
        for z in range(CZ + 2, CZ + 6):
            for u in (x - 1, x, x + 1):
                for y in (f + 2, f + 3, f + 4):
                    if not k.empty(u, y, z):
                        k.set(u, y, z, 'air' if z < CZ + 4 else AMBER if (u, y) != (x, f + 5) else OLD)
    door = round(CX + lean(2))
    k.air(door - 1, 1, CZ + 2, door, 3, CZ + 7)
    for x in (door - 2, door + 1):
        k.fill(x, 1, CZ + 5, x, 4, CZ + 5, BEAM)
    k.fill(door - 2, 4, CZ + 5, door + 1, 4, CZ + 5, 'stripped_dark_oak_log[axis=x]').set(door - 2, 5, CZ + 5, 'lantern').set(door + 1, 5, CZ + 5, BLUE)
    for f in floors:
        hung(k, round(CX + lean(f + 5)), f + 3, CZ + 1)
    a, b, d, e, g = (round(CX + lean(f + 1)) for f in floors)
    k.set(a + 2, 1, CZ, 'barrel[facing=up]').set(a + 2, 2, CZ, 'flower_pot').set(a + 2, 1, CZ - 1, 'barrel[facing=south]').set(a - 2, 1, CZ - 1, 'blue_wool')
    k.set(b - 2, 8, CZ + 1, 'brown_wool').set(b - 2, 8, CZ, 'brown_wool').set(b - 2, 9, CZ, 'brown_wool').set(b + 2, 8, CZ + 1, 'barrel[facing=up]').set(b + 2, 8, CZ, 'barrel[facing=west]').set(b + 2, 9, CZ, 'lantern')
    k.bed(d + 2, 15, CZ, 'south', 'blue').bed(d - 2, 15, CZ, 'south', 'light_blue')
    k.set(e + 2, 22, CZ, 'smoker[facing=west,lit=true]').set(e + 2, 22, CZ + 1, 'barrel[facing=up]').set(e + 2, 23, CZ + 1, 'candle[candles=2,lit=true]').set(e - 2, 22, CZ + 1, 'dark_oak_stairs[facing=west]').set(e - 2, 22, CZ, 'dark_oak_stairs[facing=west]')
    k.set(g - 2, 29, CZ + 1, 'honey_block').set(g - 2, 29, CZ, 'water_cauldron[level=2]').set(g - 1, 29, CZ + 2, 'cherry_planks').set(g, 29, CZ + 2, 'white_wool')
    k.note(d, 15, CZ - 1, 'Blue Crew', 'At night one of us goes up and puts glue in the crack. If it breaks it is over and then we would have to go home.\n\nThere are two plasters on it by now. We only put on one.', facing='south')

    # the two houses, which would be the same house if it were not for the paint
    for s, name, hard in ((-1, 'red', RED), (1, 'blue', BLUE)):
        into, out = ('east', 'west') if s < 0 else ('west', 'east')

        def at_(u, s=s):
            return CX + s * u
        lo, hi = sorted((at_(26), at_(34)))
        for z in (CZ - 3, CZ + 3):                          # what it slides on, what it has pushed up in front and the track it has left
            k.fill(at_(23), 1, z, at_(35), 1, z, 'dark_oak_log[axis=x]').set(at_(22), 1, z, 'dark_oak_stairs[facing=%s]' % out).set(at_(22), 2, z, 'dark_oak_stairs[facing=%s]' % out)
            k.set(at_(23), 2, z, 'dark_oak_log[axis=x]')
            k.fill(at_(36), 0, z, at_(43), 0, z, 'coarse_dirt')
            for u in range(19, 24):
                for w in (-1, 0, 1):
                    k.soft(at_(u), 1, z + w, 'coarse_dirt') if abs(w) + abs(u - 21) < 3 else None
            k.soft(at_(22), 2, z, 'coarse_dirt').soft(at_(21), 2, z, BARK)
        for u in (26, 30, 34):
            k.fill(at_(u), 1, CZ - 2, at_(u), 1, CZ + 2, 'stripped_dark_oak_log[axis=z]')
        k.fill(lo, 2, CZ - 4, hi, 2, CZ + 4, OAK).fill(lo, 3, CZ - 4, hi, 8, CZ + 4, PALE).air(lo, 3, CZ - 3, hi, 7, CZ + 3)
        k.fill(at_(34), 3, CZ - 3, at_(34), 8, CZ + 3, PALE).fill(lo, 8, CZ - 3, hi, 8, CZ + 3, OAK)
        for u in (26, 30, 34):
            for z in (CZ - 4, CZ + 4):
                k.fill(at_(u), 2, z, at_(u), 8, z, BEAM)
        k.fill(at_(34), 2, CZ, at_(34), 8, CZ, BEAM).fill(at_(26), 8, CZ - 4, at_(26), 8, CZ + 4, 'stripped_dark_oak_log[axis=z]')
        for z in (CZ - 4, CZ + 4):
            k.fill(at_(27), 3, z, at_(29), 3, z, hard).fill(at_(31), 3, z, at_(33), 3, z, hard)
            k.fill(at_(28), 5, z, at_(28), 6, z, AMBER)
        k.fill(at_(34), 3, CZ - 3, at_(34), 3, CZ - 1, hard).fill(at_(34), 3, CZ + 1, at_(34), 3, CZ + 3, hard).fill(at_(34), 5, CZ - 2, at_(34), 6, CZ - 2, AMBER)
        k.gable(lo, CZ - 4, hi, CZ + 4, 9, name + '_wool_stairs', PALE, axis='x', over=1, trim='white_wool_stairs')
        k.fill(at_(26), 10, CZ - 1, at_(26), 11, CZ + 1, 'air').fill(at_(26), 12, CZ, at_(26), 12, CZ, 'air').fill(at_(34), 10, CZ, at_(34), 11, CZ, AMBER)
        for z in (CZ - 1, CZ, CZ + 1):
            k.set(at_(26), 9, z, 'dark_oak_fence')
        # The way in, on the front.
        x = min(at_(31), at_(32))
        k.air(x, 3, CZ + 4, x + 1, 5, CZ + 4).flight(x if s > 0 else x, 1, CZ + 6, 'north', 2, 2, 'dark_oak_stairs').fill(x, 6, CZ + 4, x + 1, 6, CZ + 4, 'stripped_dark_oak_log[axis=x]')
        k.set(x - 1, 3, CZ + 5, 'air').set(at_(30), 6, CZ + 5, 'lantern[hanging=true]').set(at_(30), 7, CZ + 5, 'dark_oak_fence')
        # The winch with its rope and its engine.
        for z in range(CZ - 3, CZ + 4):
            for x in range(at_(29) - 3, at_(29) + 4):
                for y in range(3, 8):
                    r = math.hypot(x - at_(29), y - 5)
                    if r <= (2.3 if abs(z - CZ) == 2 else 1.9 if abs(z - CZ) < 2 else 0.5):
                        k.set(x, y, z, 'polished_deepslate' if abs(z - CZ) >= 2 else (name + '_wool' if (z + y) % 4 == 0 else 'brown_wool'))
        k.stove(at_(33), 3, CZ - 3, into, 13, 'blast_furnace').set(at_(32), 3, CZ - 3, 'coal_block').set(at_(33), 3, CZ - 2, 'barrel[facing=up]')
        k.ladder(at_(33), CZ + 1, 3, 8, into, PALE)
        k.set(at_(33), 3, CZ - 1, 'barrel[facing=%s]' % into).set(at_(33), 4, CZ - 1, 'lantern')
        bough(k, through([(at_(19), 5, CZ), (at_(24), 5.3, CZ), (at_(30), 6.6, CZ)]), lambda t: 1.15, lambda x, y, z, t, p: name + '_wool' if (x + y + z) % 5 == 0 else 'brown_wool')
        # The collar round the leg.
        for y in (4, 5, 6):
            for x in range(CX - 26, CX + 27):
                for z in range(CZ - 8, CZ + 9):
                    r = math.hypot(x - at_(lean(y)), z - CZ)
                    if 4.0 < r <= 5.5 and k.empty(x, y, z):
                        k.set(x, y, z, hard if y != 5 else IRON)
        k.fill(at_(21), 4, CZ - 1, at_(21), 6, CZ + 1, 'polished_deepslate')
        # Its chimney and its front door did not come along.
        for u in range(36, 45):
            for z in range(CZ - 4, CZ + 5):
                if abs(z - CZ) != 3 and ((u * 7 + z * 5) % 6 or u > 42):
                    k.set(at_(u), 0, z, 'mossy_cobblestone' if u == 44 or abs(z - CZ) == 4 else OAK)
        k.fill(at_(41), 1, CZ - 2, at_(43), 5, CZ + 2, 'stone_bricks').fill(at_(41), 1, CZ - 1, at_(42), 3, CZ + 1, 'air').set(at_(42), 1, CZ, 'campfire[lit=true]')
        k.fill(at_(41), 6, CZ - 1, at_(43), 13, CZ + 1, 'stone_bricks').fill(at_(41), 14, CZ - 1, at_(43), 14, CZ + 1, 'stone_brick_slab[type=bottom]').set(at_(42), 14, CZ, 'campfire[lit=true,signal_fire=true]')
        for z, h in ((CZ - 4, 4), (CZ - 3, 6), (CZ + 3, 5), (CZ + 4, 3)):
            k.fill(at_(43), 1, z, at_(43), h, z, PALE)
        k.set(at_(41), 6, CZ - 2, 'flower_pot').set(at_(41), 6, CZ + 2, 'candle[candles=2,lit=true]')
        k.chair(at_(39), 1, CZ, out, 'dark_oak_stairs').set(at_(40), 1, CZ + 2, 'barrel[facing=up]').set(at_(40), 2, CZ + 2, 'flower_pot')
        for u in (37, 39):
            k.fill(at_(u), 1, CZ + 4, at_(u), 4, CZ + 4, BEAM)
        k.fill(at_(37), 4, CZ + 4, at_(39), 4, CZ + 4, 'stripped_dark_oak_log[axis=x]').door(at_(38), 1, CZ + 4, 'south', 'dark_oak_door').set(at_(38), 3, CZ + 4, hard).set(at_(38), 1, CZ + 5, name + '_carpet')
        # Up under the roof.
        if s < 0:
            for i, z in enumerate((CZ - 2, CZ, CZ + 2)):
                k.bed(at_(30), 9, z, out, 'red' if i != 1 else 'white') if z != CZ + 2 else k.bed(at_(28), 9, z, out, 'red')
            k.set(at_(27), 9, CZ - 2, 'barrel[facing=up]').set(at_(27), 10, CZ - 2, 'candle[candles=2,lit=true]')
        else:
            k.fill(at_(29), 9, CZ - 2, at_(31), 9, CZ - 1, 'brown_wool').fill(at_(29), 10, CZ - 2, at_(30), 10, CZ - 1, 'blue_wool').crates(at_(30), 9, CZ + 1, 4, spread=1)
    k.note(CX - 31, 3, CZ + 2, 'Red Crew', 'Winch checked. Rope checked. The others have not let go.\n\nThe house has come nine metres nearer since spring. The chimney and the front door would not come along. We go back to them for tea.', facing='north')

    # in the knob: half of it is red and half of it blue
    k.air(CX - 4, 47, CZ - 2, CX + 4, 50, CZ + 2)
    for s, name in ((-1, 'red'), (1, 'blue')):
        for u in range(5, 11):
            for z in (CZ - 1, CZ, CZ + 1):
                k.fill(CX + s * u, 47, z, CX + s * u, 49, z, 'air')
                if u < 8:
                    k.set(CX + s * u, 46, z, OAK)
        for u in range(1, 5):
            for z in range(CZ - 2, CZ + 3):
                k.set(CX + s * u, 46, z, OAK).set(CX + s * u, 47, z, name + '_carpet')
    k.fill(CX, 46, CZ - 2, CX, 46, CZ + 2, WHITE)
    k.loot(CX, 47, CZ + 2, 'north').stand(CX - 4, 47, CZ + 2, 135, 'boughcage')
    k.note(CX, 47, CZ - 2, 'Two Envelopes', 'Red. To be opened when it breaks.\n\nWe wish that they would let go.', 'Blue. To be opened when it breaks.\n\nWe wish that they would let go.', facing='south')
    k.set(CX - 2, 50, CZ, 'lantern[hanging=true]').set(CX + 2, 50, CZ, 'lantern[hanging=true]')
    k.ladder(CX + 3, CZ - 2, 47, 57, 'south', OLD)
    for x in range(CX - 5, CX + 6):
        for z in range(CZ - 4, CZ + 5):
            r = math.hypot((x - CX) / 5.4, (z - CZ) / 3.9)
            if r <= 1:
                if (x, z) != (CX + 3, CZ - 2):
                    k.set(x, 57, z, OAK)
                if math.hypot((abs(x - CX) + 1) / 5.4, (z - CZ) / 3.9) > 1 or math.hypot((x - CX) / 5.4, (abs(z - CZ) + 1) / 3.9) > 1:
                    k.set(x, 58, z, 'dark_oak_fence')
    k.fill(CX, 58, CZ, CX, 66, CZ, 'dark_oak_fence').set(CX, 67, CZ, 'lightning_rod')
    for u in range(1, 7):                                   # each flag flies its own way, whatever the wind says
        for y in (62, 63, 64, 65):
            k.set(CX - u, y - (u in (3, 4)), CZ, 'red_wool').set(CX + u, y - (u in (3, 4)), CZ, 'blue_wool')
    k.set(CX - 5, 59, CZ, 'lantern').set(CX + 5, 59, CZ, 'lantern')

    # the plumb line that says who is winning
    y = 45
    while 'bone' in str(k.get(CX, y, CZ)):
        y -= 1
    k.fill(CX, 11, CZ, CX, y, CZ, CANVAS)
    for y, r in enumerate((0.4, 0.9, 1.5, 2.1, 2.3, 2.1, 1.5, 0.9), 3):
        k.disc(CX, y, CZ, r, 'gold_block')
    for x in range(CX - 8, CX + 9):
        for z in range(CZ - 8, CZ + 9):
            r, u = math.hypot(x - CX, z - CZ), x - CX
            if r <= 7.6:
                k.set(x, 0, z, INK if u == 0 else (RED if u < 0 else BLUE) if r > 6.4 or u % 2 == 0 and abs(z - CZ) <= 5 - abs(u) // 2 else HORN)

    # the umpire
    UZ = CZ - 12
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.line((CX + sx * 4, 0, UZ + sz * 3), (CX + sx * 2, 14, UZ + sz * 2), BEAM)
    for y in (4, 9):
        k.fill(CX - 3, y, UZ - 2, CX + 3, y, UZ - 2, 'stripped_dark_oak_log[axis=x]')
    k.fill(CX - 3, 14, UZ - 3, CX + 3, 14, UZ + 3, OAK).fill(CX - 3, 15, UZ + 3, CX + 3, 15, UZ + 3, PALE)
    for z in range(UZ - 3, UZ + 3):
        k.set(CX - 3, 15, z, 'dark_oak_fence').set(CX + 3, 15, z, 'dark_oak_fence')
    k.ladder(CX + 2, UZ - 4, 1, 14, 'north', 'dark_oak_log[axis=y]').air(CX + 2, 15, UZ - 4, CX + 2, 17, UZ - 3)
    k.set(CX + 2, 14, UZ - 3, OAK).set(CX + 1, 15, UZ - 3, 'dark_oak_fence').set(CX, 15, UZ - 3, 'dark_oak_fence').set(CX - 1, 15, UZ - 3, 'dark_oak_fence').set(CX - 2, 15, UZ - 3, 'dark_oak_fence')
    k.set(CX, 15, UZ - 1, OAK).set(CX, 16, UZ - 1, 'white_wool_stairs[facing=north]').set(CX, 17, UZ - 2, PALE).set(CX, 16, UZ - 2, PALE).set(CX, 15, UZ - 2, PALE).set(CX, 15, UZ, 'dark_oak_stairs[facing=north]')
    k.fill(CX - 2, 15, UZ - 2, CX - 2, 21, UZ - 2, 'dark_oak_fence')
    for x in range(CX - 7, CX + 5):
        for z in range(UZ - 6, UZ + 5):
            r = math.hypot(x - CX + 1, z - UZ + 1)
            if r <= 5.2:
                k.set(x, 22 - round(r * r / 11), z, (CANVAS if abs(x - CX + 1) < 1 else 'red_wool' if x < CX - 1 else 'blue_wool'))
    k.note(CX - 1, 15, UZ + 1, 'Score', 'Red pulled. Blue pulled. The line hangs where it hung. Nil, nil.\n\nI have written that down every evening since the firm left. Nobody has told me that it is over, so it is not.', facing='north')
    # Nil, nil, so big that nobody can say they did not see it.
    k.fill(CX - 7, 6, UZ + 4, CX + 7, 12, UZ + 4, INK)
    for u, v in pixels('0-0')[0]:
        k.set(CX - 5 + u, 11 - v, UZ + 4, RED if u < 3 else WHITE if u < 7 else 'light_blue_concrete')
    for x in (CX - 7, CX + 7):
        k.fill(x, 1, UZ + 4, x, 5, UZ + 4, BEAM)
    k.fill(CX - 7, 13, UZ + 4, CX + 7, 13, UZ + 4, 'stripped_dark_oak_log[axis=x]')

    # the ground they have been standing on for so long
    k.path([(CX, 37), (CX, CZ + 9)], 3, BARK, 0).path([(CX, 34), (CX - 14, CZ + 9)], 2, BARK, 0).path([(CX, 34), (CX + 14, CZ + 9)], 2, BARK, 0)
    k.path([(CX - 14, CZ + 9), (CX - 32, CZ + 8)], 2, BARK, 0).path([(CX + 14, CZ + 9), (CX + 32, CZ + 8)], 2, BARK, 0).path([(CX + 8, CZ), (CX + 9, CZ - 12), (CX + 2, CZ - 16)], 2, BARK, 0)
    for s, name in ((-1, 'red'), (1, 'blue')):
        k.fill(CX + s * 4, 1, 36, CX + s * 4, 4, 36, 'dark_oak_fence').set(CX + s * 4, 5, 36, 'lantern').set(CX + s * 5, 4, 36, name + '_wool').set(CX + s * 5, 3, 36, name + '_wool')
        k.bench(CX + s * 6 - 1, 1, 30, 'north', 3, 'dark_oak_stairs')

    def yard(x, z):
        return ((abs(x - CX) / 43) ** 3 + (abs(z - 19.5) / 20) ** 3) ** (1 / 3) + 0.05 * math.sin(x * 0.4) * math.cos(z * 0.5)
    k.ground(GROUND, yard, 5)
    for x, z, high, way in ((12, 34, 7, (1, 0)), (72, 33, 6, (-1, 0.2)), (22, 4, 6, (0.4, 1)), (66, 5, 8, (-0.5, 1))):
        shoot(k, x, z, high, way)
    finish(k)


def draw(c):
    survey_camp(c)
    marrow_press(c)
    lookout(c)
    hollow(c)
    molar(c)
    wishbone(c)
