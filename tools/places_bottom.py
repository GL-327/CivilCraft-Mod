"""The places of The Bottom (124). It is the site as the copies remember it: one gatehouse, one corridor, one desk and one machine, made again at every size there is. Whatever
came loose in the copies above has come down here as well and lies where it fell.

The Gate Book is the visitors' book of the gate, open, as big as a square. The gatehouse stands up out of it in folded paper, and in its gate stands the gatehouse.
"""

import math

import numpy as np

import sculpt as s
from places_forms import letters, pixels, winding
from places_local import helix
from places_rustsea import grit
from places_static import Raster, free, towards
from places_surface import sweep

TAU = math.tau
SLAB, FORM, PLATE, SHEATH, PAPER = 'cc:sigma_slab', 'cc:formwork', 'cc:gantry_plate', 'cc:cable_sheath', 'cc:blank_paper'
LAND = {'cc:sigma_slab': 6, 'cc:formwork': 1}
SHEET = 'cc:blank_paper'
WHITE, INK, DARK = 'white_concrete', 'black_concrete', 'polished_deepslate'
LINE, GLOW, TEAL = 'sea_lantern', 'verdant_froglight', 'cyan_concrete'
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
CARD = {'birch_planks': 3, 'stripped_birch_wood': 1}
STEEL = {'cc:gantry_plate': 5, 'cc:sigma_slab': 1}


class Site(Raster):
    """A drawing on the grey slab of the Bottom."""

    def earth(self, x, y, z):
        return SLAB if (y * 3 + (x + z >> 4)) % 7 else FORM

    def dune(self, cx, cz, rx, rz, h, turn=0.0, ripple=0.1, paint=None):
        return super().dune(cx, cz, rx, rz, h, turn, ripple, paint or LAND)

    def yard(self, cx, cz, r, wave=2.2, paint=None, seed=0.0):
        return super().yard(cx, cz, r, wave, paint or LAND, seed)

    def settle(self, root=5, block=SLAB):
        return super().settle(root, block)


def hazard(x, y, z=0, wide=3):
    return 'yellow_concrete' if (x + y + z) // wide % 2 else INK


def flat(k, text, x, y, z, way, block, size=1, middle=True):
    """Letters that lie on the ground. way is where the top of the letters points."""
    lit, wide = pixels(text)
    up = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[way]
    right = -up[1], up[0]
    off = -(wide - 1) / 2 if middle else 0
    for i, j in lit:
        for a in range(size):
            for b in range(size):
                u, v = (i + off) * size + a, j * size + b
                k.set(round(x + right[0] * u - up[0] * v), y, round(z + right[1] * u - up[1] * v), block)
    return k


# the Gate Book

GATES = ((21, 70), (15, 53), (11, 40), (7, 30), (5, 22), (3, 16))


def gate_face(i, j, w):
    """What is printed on the gatehouse i blocks beside its middle and j blocks up, when its gate is w wide. Only w ever changes. None is a hole, False is off the paper."""
    u, v, a = i / w, (j + 0.5) / w, abs(i) / w
    if abs(i) <= (w - 1) / 2:
        if v < 0.82 + 0.42 * math.sqrt(max(0.0, 1 - (a / 0.5) ** 2)):
            return None
        top = 1.92
    elif a < 1.1:
        top = 2.3 if int((a - 0.5) / 0.12) % 2 == 0 else 2.2
    elif a < 1.62:
        top = 0.92 if int((a - 1.1) / 0.13) % 2 == 0 else 0.84
    else:
        return False
    if v > top:
        return False
    if v < 0.13:
        return 'yellow_concrete' if int((u + v) * 9 + 40) % 2 else INK
    if a < 0.5:
        # The number of the gate. It has only the one.
        if 1.36 < v < 1.84 and a < 0.24:
            if v > 1.74 and a < 0.18 or abs(u - (-0.06 + (v - 1.36) / 0.40 * 0.22)) < 0.055 and v < 1.78:
                return 'yellow_concrete'
            return INK
        return FORM if v > 1.86 or 1.26 < v < 1.32 else PLATE
    if a < 1.1:
        for low in (0.36, 1.02, 1.66):
            if low < v < low + 0.32 and 0.68 < a < 0.92:
                rim = v < low + 0.05 or v > low + 0.27 or a < 0.72 or a > 0.88
                return WHITE if rim and w > 8 else 'light_blue_stained_glass'
        if a < 0.56 or a > 1.04 or 0.88 < v < 0.94 or 1.5 < v < 1.56 or v > 2.14:
            return FORM
        return PLATE if (j // 3 + (i // 4) % 2) % 3 else SLAB
    return FORM if v > 0.78 else SLAB


def gate_book(c):
    k = Site(c.build('bottom_gatehouse_nest', (101, 64, 106), 'the gate book: the visitors sign in at the gate and the gate is in the book. The book lies open in the grey, as big as a square, and the gatehouse stands up out of it in '
                     'folded paper. In its gate stands the same gatehouse, and in the gate of that one the same again, down to one that stands on a desk beside the book'), 6)
    X, S = 50, 6
    top = S + 8
    book_block(k, X, S, top)
    for n, (w, z) in enumerate(GATES):
        gatehouse(k, X, z, w, top + 1, n)
    book_bellows(k, X, top)
    book_first(k, X, top)
    book_second(k, X, top)
    book_third(k, X, top)
    book_last(k, X, top)
    book_works(k, X, S, top)
    book_front(k, X, S, top)
    k.settle()


def book_block(k, X, S, top):
    """The covers, four hundred pages and the two that lie open."""
    for x in range(X - 44, X + 45):
        for z in range(8, 93):
            corner = min(x - X + 44, X + 44 - x) + min(z - 8, 92 - z)
            if corner < 2:
                continue
            k.set(x, S + 1, z, 'waxed_cut_copper' if corner < 9 and min(x - X + 44, X + 44 - x, z - 8, 92 - z) < 5 else TEAL)
    for y in range(S + 2, top + 1):
        row = y - S - 2
        for x in range(X - 41, X + 42):
            for z in range(10, 91):
                e = min(x - X + 41, X + 41 - x, z - 10, 90 - z)
                # Every few pages one sticks out.
                loose = 1 if row in (1, 4) else 0
                if e < 1 - loose + (1 if row == 5 and (x + z) % 17 < 8 else 0):
                    continue
                # The card the gatehouses stand on is glued over the fold.
                gutter = abs(z - 50) if abs(x - X) > 27 else 9
                if y > top - (3 if gutter < 1 else 2 if gutter < 3 else 1 if gutter < 6 else 0):
                    continue
                k.set(x, y, z, SHEET if row % 2 == 0 or y >= top - 1 else 'light_gray_concrete')
    # Ruled lines, the margin and the heads of the columns.
    for z in range(72, 90):
        for x in range(X - 39, X + 40):
            if (z - 79) % 4 == 0 and z > 77:
                k.set(x, top, z, 'light_blue_concrete' if x % 9 else 'light_blue_terracotta')
        for x in (X - 28, X + 30):
            k.set(x, top, z, 'pink_terracotta')
    for x in range(X - 40, X + 41):
        for z in range(12, 49):
            if (z - 15) % 4 == 0 and abs(x - X) > (8 if z < 40 else 27):
                k.set(x, top, z, 'light_blue_concrete')
    for side in (-1, 1):
        k.fill(X + side * 27, top, 42, X + side * 27, top, 58, 'light_gray_concrete')
    flat(k, 'NAME', X - 17, top, 72, 'north', INK)
    flat(k, 'IN', X + 8, top, 72, 'north', INK)
    flat(k, 'OUT', X + 23, top, 72, 'north', INK)
    # Every page has a number. It is the same one.
    flat(k, '7', X - 36, top, 84, 'north', INK)
    # The same hand on every line. In, and in, and in. Nobody has written anything under OUT.
    for z in (80, 84, 88):
        for x in range(X - 26, X - 8):
            t = (x - X + 26) * 0.9
            h = 1.35 * math.sin(t * 1.9 + z) + 0.6 * math.sin(t * 0.7)
            for q in range(3):
                if abs(q - 1 - h) < 0.75 and (x * 3 + z) % 23:
                    k.set(x, top, z - 1 + q, 'blue_concrete')
        for i, x in enumerate((X + 5, X + 6, X + 9, X + 10)):
            for q in range(3):
                if (i + q + z // 4) % 4:
                    k.set(x, top, z - 1 + q, 'blue_concrete')
    # A dog ear. The page under it is page 7 as well.
    for x in range(X + 30, X + 43):
        for z in range(79, 92):
            n = (x - X - 30) + (z - 79)
            if n > 11:
                k.set(x, top, z, 'air')
                if not k.empty(x, top - 1, z):
                    k.set(x, top - 1, z, 'light_blue_concrete' if (z - 79) % 4 == 0 else 'light_gray_concrete')
            elif x < X + 42 and z < 91:
                k.set(x, top + 1, z, 'light_gray_concrete' if n == 11 or x == X + 30 or z == 79 else SHEET)
    flat(k, '7', X + 38, top - 1, 85, 'north', INK)


def gatehouse(k, X, zf, w, y0, n):
    """One gatehouse with a gate w wide. Its face is printed, its back is not, and between them it is folded card."""
    deep = max(1, round(w * 0.48))
    half, high = round(w * 1.62), round(w * 2.3)
    zb = zf - deep + 1
    face = {(i, j): gate_face(i, j, w) for i in range(-half - 2, half + 3) for j in range(0, high + 3)}
    step = lambda i: 1 if 0.5 < abs(i) / w < 1.1 and w > 8 else 0
    for (i, j), block in face.items():
        x, y = X + i, y0 + j
        if block:
            k.set(x, y, zf + step(i), block)
            if step(i):
                k.set(x, y, zf, PAPER)
            if zb < zf:
                k.set(x, y, zb, block if 'glass' in block else 'light_gray_concrete' if (i * 2 + j) % 13 == 0 and w > 8 else PAPER)
        elif block is False and w > 4:
            # The white edge that is left when paper is cut out by hand.
            if any(face.get((i + a, j + b)) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                k.set(x, y, zf + (1 if step(i - 1) and step(i + 1) else 0), PAPER)
    # A lit line round the arch.
    if w > 4:
        for a in range(0, 181, 2):
            r = 0.5 * w + 1.0
            i, j = r * math.cos(math.radians(a)), 0.82 * w + 0.42 / 0.5 * r * math.sin(math.radians(a))
            k.set(round(X + i), round(y0 + j), zf + 1, LINE)
        for j in range(round(w * 0.14), round(w * 0.82) + 1):
            for side in (-1, 1):
                k.set(X + side * round(0.5 * w + 1), y0 + j, zf + 1, LINE)
    if deep < 3:
        return
    # The sides of the towers, the lid over the gate and the flat tops.
    inner, outer = (w + 1) // 2, round(w * 1.1) - (0 if abs(round(w * 1.1)) / w < 1.1 else 1)
    for side in (-1, 1):
        for z in range(zb + 1, zf):
            for j in range(0, high - 1):
                if face.get((inner, j)):
                    k.set(X + side * inner, y0 + j, z, PAPER if j % 7 else 'light_gray_concrete')
                if face.get((outer, j)):
                    k.set(X + side * outer, y0 + j, z, PAPER if j % 7 else 'light_gray_concrete')
            for i in range(inner, outer + 1):
                k.set(X + side * i, y0 + round(w * 2.18), z, SHEET)
            for i in range(outer + 1, half + 1):
                k.set(X + side * i, y0 + round(w * 0.8), z, SHEET)
    for i in range(-inner, inner + 1):
        lid = next(j for j in range(high) if face.get((i, j))) if any(face.get((i, j)) for j in range(high)) else 0
        for z in range(zb + 1, zf):
            if abs(i) < inner:
                k.set(X + i, y0 + lid, z, SHEET)
            k.set(X + i, y0 + round(w * 1.80), z, SHEET)
    # The bar. It is up, at every size.
    if w > 6:
        P = s.space(X - w, y0, zf - 1, X + w, y0 + round(w * 1.4), zf + 5)
        a = X - inner - 0.5, y0 + w * 0.22, zf + 3
        b = X + inner * 0.72, y0 + w * 0.22 + w * 0.62, zf + 3
        s.put(k, P, s.limb(P, a, b, max(0.7, w * 0.045)), lambda x, y, z: 'red_concrete' if int(math.hypot(x - a[0], y - a[1]) / (w * 0.13)) % 2 else WHITE)
        s.put(k, P, s.box(P, (a[0], y0 + w * 0.12, a[2]), (w * 0.05 + 0.5, w * 0.14, w * 0.05 + 0.5)), 'yellow_concrete')
        s.put(k, P, s.box(P, (a[0] - w * 0.09, a[1] - w * 0.04, a[2]), (w * 0.05, w * 0.05, w * 0.05)), DARK)


def book_bellows(k, X, top):
    """The folded strips at the sides that hold one gatehouse to the next, as in any book of this kind."""
    for (w0, z0), (w1, z1) in zip(GATES[:4], GATES[1:5]):
        zs, ze = z0 - max(1, round(w0 * 0.48)), z1
        for side in (-1, 1):
            a, b = 1.55 * w0, 1.55 * w1
            n = 2 if w0 > 10 else 1
            line = []
            for m in range(n * 2 + 1):
                t = m / (n * 2)
                line.append((X + side * (a + (b - a) * t + (w0 * 0.16 if m % 2 else 0)), zs + (ze - zs) * t))
            for (p, q), (u, v) in zip(line, line[1:]):
                m = int(max(abs(u - p), abs(v - q)) * 2) + 1
                for i in range(m + 1):
                    t = i / m
                    x, z = round(p + (u - p) * t), round(q + (v - q) * t)
                    h = round((w0 + (w1 - w0) * (zs - z) / max(1, zs - ze)) * 0.62)
                    for y in range(top + 1, top + 1 + h):
                        k.soft(x, y, z, 'light_gray_concrete' if i in (0, m) else 'light_blue_concrete' if (y - top) % 6 == 5 else PAPER)


def tower(X, zf, w, side):
    """The inside of a tower: its corners on the ground."""
    inner, outer = (w + 1) // 2 + 1, round(w * 1.1) - (0 if round(w * 1.1) / w < 1.1 else 1) - 1
    x0, x1 = sorted((X + side * inner, X + side * outer))
    return x0, x1, zf - max(1, round(w * 0.48)) + 2, zf - 1


def book_first(k, X, top):
    """The first gatehouse. A stair in the one tower, five rooms in the other and the book store over the gate."""
    w, zf = GATES[0]
    y = top + 1
    boards = {'birch_planks': 4, 'cc:formwork': 1}
    x0, x1, z0, z1 = tower(X, zf, w, -1)
    # The stair goes up round the walls, seven to a flight.
    levels = [0, 7, 14, 21, 28, 35]
    for n, f in enumerate(levels[1:]):
        k.fill(x0, y + f - 1, z0, x1, y + f - 1, z1, boards)
    for n, f in enumerate(levels[:-1]):
        if n % 2 == 0:
            k.flight(x0 + 1, y + f, z0, 'east', 7, 2, 'birch_stairs', None, None, 4)
            k.fill(x0 + 3, y + f + 7, z0 + 2, x1 - 1, y + f + 7, z0 + 2, 'birch_fence')
        else:
            k.flight(x1 - 1, y + f, z1, 'west', 7, 2, 'birch_stairs', None, None, 4)
            k.fill(x0 + 1, y + f + 7, z1 - 2, x1 - 3, y + f + 7, z1 - 2, 'birch_fence')
        k.set((x0 + x1) // 2, y + f + 5, (z0 + z1) // 2, HANG)
    # The ways into it: from the gate, and over the gate at two heights.
    k.fill(X - 11, y, zf - 5, X - 11, y + 3, zf - 3, 'air')
    lid = y + round(w * 1.26)
    k.fill(X - 10, y + 27, z0 + 1, X + 10, y + 27, z1 - 1, boards)
    k.fill(X - 10, y + 28, z0, X + 10, y + round(w * 1.80) - 1, z1, 'air')
    k.fill(X - 10, y + 27, z0, X + 10, y + 27, z1, boards)
    for side in (-1, 1):
        k.fill(X + side * 11, y + 28, zf - 5, X + side * 11, y + 31, zf - 4, 'air')
    k.set(X - 11, y + 27, zf - 5, 'birch_planks').set(X - 11, y + 27, zf - 4, 'birch_planks').set(X + 11, y + 27, zf - 5, 'birch_planks').set(X + 11, y + 27, zf - 4, 'birch_planks')
    # Over the gate: every gate book there has been. The table has a model of the gatehouse on it.
    b = y + 28
    k.shelves(X + 9, b, z1, 'north', 7, 5, 0.12)
    k.shelves(X - 3, b, z1, 'north', 6, 5, 0.12)
    k.table(X - 2, b, z0 + 1, 5, 2, 'dark_oak', ('white_carpet',), None)
    gate_model(k, X, b + 1, z0 + 2)
    for x in (X - 7, X, X + 7):
        k.set(x, y + round(w * 1.80) - 1, zf - 5, HANG)
    k.set(X - 6, b, z0 + 1, 'birch_stairs[facing=west]').set(X + 5, b, z0 + 1, 'birch_stairs[facing=east]')
    k.note(X + 4, b, z1 - 1, 'Gate Book', 'Gate 1 of 1. Sign in at the gate. The gate is inside the gate. Sign in again.',
           'Told the new one the gatehouse was bigger last week. He says it is the same size. I measured it. It is the same size. It is bigger.',
           'Deliveries go to the gate they fit. If it fits none, leave it outside and tell nobody.', facing='north')
    # Up through the lid to the roof over the gate, and on to the tops of the towers.
    r = y + round(w * 1.80) + 1
    k.fill(x0, y + 35, z0, x1, y + 45, z1, 'air')
    k.fill(X - 11, r, zf - 6, X - 11, r + 3, zf - 3, 'air')
    for i, q in enumerate(range(y + 35, r)):
        k.set(x1 - 3 + i if i < 4 else x1, q, z1 - 1, 'birch_stairs[facing=east]')
        for j in range(y + 35, q):
            k.set(x1 - 3 + i if i < 4 else x1, j, z1 - 1, 'birch_planks')
    k.set(x0 + 1, y + 44, zf - 5, HANG).set(x0 + 1, y + 35, z0, 'barrel[facing=up]').set(x0 + 2, y + 35, z0, 'barrel[facing=up]').set(x0 + 1, y + 36, z0, LAMP)
    # A rail of card round the roof over the gate. From here one sees how it goes on.
    for x in range(X - 9, X + 10, 3):
        k.set(x, r, z0 - 1, 'birch_fence')
    k.set(X + 2, r, zf - 4, 'birch_stairs[facing=south]').set(X - 2, r, zf - 4, 'birch_stairs[facing=south]').set(X, r, zf - 4, 'barrel[facing=up]').set(X, r + 1, zf - 4, LAMP)
    # The other tower: room over room, a ladder between them.
    x0, x1, z0, z1 = tower(X, zf, w, 1)
    k.fill(X + 11, y, zf - 5, X + 11, y + 3, zf - 3, 'air')
    for n, f in enumerate(levels[1:]):
        k.fill(x0, y + f - 1, z0, x1, y + f - 1, z1, boards)
    k.fill(x1, y, z0, x1, y + 38, z0, 'air')
    k.ladder(x1, z0, y, y + 35, 'south', PAPER)
    for f in levels[:-1]:
        k.set((x0 + x1) // 2, y + f + 5, (z0 + z1) // 2, HANG)
    k.set((x0 + x1) // 2, y + 44, (z0 + z1) // 2, HANG)
    k.desk(x0 + 4, y, z1, 'north', 4, 'dark_oak', (LAMP, 'white_carpet', 'white_carpet', 'flower_pot'))
    for i in range(x0 + 1, x1 - 1):
        k.set(i, y + 3, z0, 'tripwire_hook[facing=south]').set(i, y + 2, z0, 'tripwire_hook[facing=south]')
    k.stove(x0, y, z1, 'east', 5)
    f = y + 7
    k.table(x0 + 2, f, z0 + 3, 5, 2, 'birch', ('cake', LAMP, 'white_carpet', 'light_gray_carpet', 'candle[candles=2,lit=true]'), 'birch_stairs')
    k.set(x0, f, z1, 'smooth_stone').set(x0, f + 1, z1, 'cauldron').set(x0 + 1, f, z1, 'barrel[facing=up]').set(x0, f, z0, 'barrel[facing=up]')
    f = y + 14
    for i, x in enumerate(range(x0, x1 - 1, 2)):
        k.bed(x, f, z0 + 1, 'north', ('light_gray', 'cyan', 'white', 'light_gray', 'cyan')[i])
        k.set(x + 1, f, z0, 'birch_planks').set(x + 1, f + 1, z0, 'candle[candles=1,lit=%s]' % ('true' if i % 2 else 'false'))
    k.rug(x0 + 1, z1 - 2, x1 - 2, z1 - 1, f, 'red', 'white')
    f = y + 21
    for x in range(x0, x1 - 1):
        for j in range(3 if x % 3 else 1):
            k.set(x, f + j, z1, 'barrel[facing=north]' if (x + j) % 2 else 'barrel[facing=up]')
    k.set(x0, f, z0, 'lectern[facing=south]')
    f = y + 28
    k.shelves(x0 + 5, f, z1, 'north', 5, 4, 0.3)
    f = y + 35
    k.table(x0 + 2, f, z0 + 3, 4, 2, 'dark_oak', ('white_carpet', LAMP))
    k.set(x0 + 3, f, z0 + 5, 'birch_stairs[facing=south]')
    k.loot(x0, f, z1, 'north', 'bottom_gatehouse_nest', 'chest')


def gate_model(k, X, y, z):
    """The gatehouse at the size of a toy."""
    for i in (-2, 2):
        k.set(X + i, y, z, PLATE).set(X + i, y + 1, z, FORM)
    k.set(X - 1, y, z, SLAB).set(X + 1, y, z, SLAB).set(X, y + 1, z, 'smooth_stone_slab').set(X - 1, y + 1, z, 'smooth_stone_slab').set(X + 1, y + 1, z, 'smooth_stone_slab')
    k.set(X, y, z, 'air')


def book_second(k, X, top):
    """The yard behind the first gate and the second gatehouse."""
    w, zf = GATES[1]
    y = top + 1
    boards = {'birch_planks': 4, 'cc:formwork': 1}
    # A crate that came through the first gate and will not go through the second.
    P = s.space(X - 17, y, zf + 2, X - 1, y + 17, zf + 8)
    s.put(k, P, s.box(P, (X - 9.5, y + 6.6, zf + 4.6), (6.4, 7.1, 2.4)), lambda a, b, d: 'spruce_planks' if a in (X - 15, X - 16, X - 4) or b in (y, y + 13) or abs((a - X + 9.5) - (b - y - 6.5) * 0.9) < 0.8 or d == zf + 4 else 'birch_planks')
    letters(k, '7', X - 9, y + 9, zf + 8, 'south', INK)
    k.set(X + 5, y, zf + 5, 'barrel[facing=up]').set(X + 6, y, zf + 5, 'barrel[facing=west]').set(X + 5, y + 1, zf + 5, LAMP).set(X + 9, y, zf + 4, 'hay_block').set(X + 10, y, zf + 4, 'hay_block')
    k.bench(X + 12, y, zf + 6, 'west', 3, 'birch_stairs')
    k.stand(X + 8, y, zf + 5, 0, 'as_specified')
    # In: a ladder in the one tower, beds over the gate.
    for side in (-1, 1):
        x0, x1, z0, z1 = tower(X, zf, w, side)
        for f in (7, 14, 20):
            k.fill(x0, y + f - 1, z0, x1, y + f - 1, z1, boards)
        for f in (0, 7, 14, 20):
            k.set((x0 + x1) // 2, y + f + {14: 4, 20: 6}.get(f, 5), (z0 + z1) // 2, HANG)
        k.fill(X + side * 8, y, zf - 3, X + side * 8, y + 2, zf - 2, 'air')
        lx = x0 if side < 0 else x1
        k.fill(lx, y, z0, lx, y + 32, z0, 'air')
        k.ladder(lx, z0, y, y + 20, 'south', PAPER)
        k.fill(X + side * 8, y + 20, zf - 4, X + side * 8, y + 22, zf - 3, 'air')
        k.set(X + side * 8, y + 19, zf - 4, 'birch_planks').set(X + side * 8, y + 19, zf - 3, 'birch_planks')
    k.fill(X - 7, y + 19, zf - 5, X + 7, y + 19, zf - 1, boards)
    k.fill(X - 7, y + 20, zf - 5, X + 7, y + 25, zf - 1, 'air')
    for i, x in enumerate((X - 5, X - 2, X + 1, X + 4)):
        k.bed(x, y + 20, zf - 2, 'south', ('light_gray', 'cyan', 'white', 'red')[i])
        k.set(x + 1, y + 20, zf - 1, 'birch_planks').set(x + 1, y + 21, zf - 1, 'candle[candles=1,lit=true]')
    k.set(X, y + 25, zf - 4, HANG)
    x0, x1, z0, z1 = tower(X, zf, w, -1)
    k.crates(x0 + 2, y, z1 - 2, 4, spread=1)
    k.shelves(x1, y + 7, z1, 'north', 4, 4, 0.3)
    k.table(x0 + 2, y + 14, z1 - 1, 3, 2, 'birch', (LAMP, 'white_carpet'))
    x0, x1, z0, z1 = tower(X, zf, w, 1)
    k.stove(x0 + 1, y, z1, 'north', 5)
    k.set(x0 + 2, y, z1, 'cauldron').set(x0 + 3, y, z1, 'barrel[facing=up]')
    k.table(x0, y + 7, z1 - 1, 3, 2, 'birch', ('cake', LAMP))
    k.loot(x0 + 1, y + 14, z1, 'north', 'bottom_gatehouse_nest', 'barrel')


def book_third(k, X, top):
    """The third, where one has to duck, and the yard of the fourth, where one does not fit in at all."""
    y = top + 1
    w, zf = GATES[2]
    x0, x1, z0, z1 = tower(X, zf, w, -1)
    k.fill(X - 6, y, zf - 2, X - 6, y + 1, zf - 2, 'air')
    for f in (5, 11, 17):
        k.fill(x0, y + f, z0, x1, y + f, z1, 'birch_planks')
    for f in (4, 10, 16):
        k.set(x0 + 1, y + f, z0 + 1, HANG)
    k.set(x0, y, z1, 'barrel[facing=up]').set(x0 + 1, y, z1, 'light_gray_wool')
    k.shelves(x0 + 2, y + 6, z1, 'north', 3, 3, 0.3)
    k.fill(x0, y, z0, x0, y + 13, z0, 'air')
    k.ladder(x0, z0, y, y + 12, 'south', PAPER)
    # Over its gate somebody lives.
    k.fill(X - 6, y + 12, zf - 2, X - 6, y + 13, zf - 2, 'air')
    k.fill(X - 5, y + 11, z0, X + 5, y + 11, z1, 'birch_planks')
    k.bed(X + 4, y + 12, z0 + 1, 'north', 'cyan').set(X + 5, y + 12, z0, 'barrel[facing=up]').set(X + 5, y + 13, z0, 'candle[candles=2,lit=true]')
    k.set(X + 1, y + 12, z0, 'birch_slab[type=top]').set(X, y + 12, z0, 'birch_slab[type=top]').set(X, y + 13, z0, LAMP).set(X + 1, y + 12, z0 + 1, 'birch_stairs[facing=south]')
    k.note(X - 2, y + 12, z0, 'Third Gate', 'I live over the third. The ceiling is low and so is the rent. In the evening I hear somebody walking about in the fourth. It is 7 across. Nobody fits.',
           'He knocks when I am too loud.', facing='south')
    k.loot(X - 4, y + 12, z0, 'south', 'bottom_gatehouse_nest', 'barrel')
    # A delivery for every gate, in a row, by size.
    z = zf + 3
    for x, h in ((X + 5, 5), (X + 10, 3), (X + 13, 2), (X + 15, 1)):
        P = s.space(x - 3, y, z - 2, x + 3, y + 6, z + 3)
        half = h / 2
        s.put(k, P, s.box(P, (x, y - 0.5 + half, z), (half, half, half)), lambda a, b, d: 'spruce_planks' if h > 2 and (b in (y, y + h - 1) or (a + d) % 4 == 0) else 'birch_planks')
    k.set(X - 7, y, zf + 4, 'birch_stairs[facing=west]').set(X - 8, y, zf + 4, 'barrel[facing=up]').set(X - 8, y + 1, zf + 4, 'candle[candles=2,lit=true]')
    k.lamp(X - 12, y, zf + 5, 4, 'birch_fence', None, LAMP, PLATE)
    # The yards get smaller, and so does everything in them.
    for zz, xs in ((34, (-6, 6)), (25, (-5, 5)), (18, (-4, 4))):
        for q in xs:
            k.set(X + q, y, zz, PLATE).set(X + q, y + 1, zz, 'birch_fence' if zz > 20 else 'end_rod[facing=up]')
            if zz > 20:
                k.set(X + q, y + 2, zz, LAMP)


def book_last(k, X, top):
    """Behind the sixth stands a desk, and on the desk the seventh."""
    y = top + 1
    k.fill(X - 2, y, 12, X + 2, y, 12, 'dark_oak_planks')
    gate_model(k, X, y + 1, 12)
    k.set(X - 3, y, 12, 'dark_oak_planks').set(X - 3, y + 1, 12, LAMP).set(X + 3, y, 12, 'dark_oak_planks').set(X + 3, y + 1, 12, 'candle[candles=3,lit=true]')
    k.note(X + 1, y, 13, 'Sign In Here', 'You are the first today. You are the first every day. Please write smaller, we are running out of gate.', facing='south')
    k.set(X - 1, y, 13, 'dark_oak_stairs[facing=south]')
    k.loot(X - 5, y, 13, 'south', 'bottom_gatehouse_nest', 'chest')


def book_works(k, X, S, top):
    """Between the pages: what makes it stand up. One gets in along the tab that says PULL."""
    f = S + 2
    x0, x1, z0, z1 = X + 9, X + 34, 58, 88
    k.fill(x0 - 1, S + 2, z0 - 1, x1 + 1, S + 6, z1 + 1, SHEET)
    k.fill(x0, S + 3, z0, x1, S + 6, z1, 'air')
    k.fill(x0, S + 2, z0, x1, S + 2, z1, {'light_gray_concrete': 1, PAPER: 5})
    for x in range(x0 + 4, x1, 7):
        for z in range(z0 + 4, z1, 7):
            k.fill(x, S + 3, z, x, S + 6, z, 'birch_log[axis=y]')
            k.set(x + 1, S + 6, z, HANG) if (x + z) % 2 else None
    # Wheels of card, one on the other, that never go all the way round.
    for cx, cz, r, y, tint in ((x0 + 8, z0 + 10, 5.6, S + 3, 'birch_planks'), (x0 + 17, z0 + 8, 4.2, S + 3, 'stripped_birch_wood'), (x0 + 11, z0 + 19, 4.6, S + 4, 'birch_planks')):
        for x in range(int(cx - 8), int(cx + 9)):
            for z in range(int(cz - 8), int(cz + 9)):
                d, a = math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx))
                if x0 <= x <= x1 and z0 <= z <= z1 and (d < r - 0.9 or d < r + 0.4 and int((a + 360) / 20) % 2) and not (y == S + 3 and 1.2 < d < r - 2 and int((a + 380) / 60) % 2):
                    if k.empty(x, y, z):
                        k.set(x, y, z, tint)
        k.fill(cx, S + 3, cz, cx, S + 6, cz, 'waxed_cut_copper')
    # Strings from the wheels to the bar of the gate, and gatehouses that were cut out wrong.
    for a, b in (((x0 + 8, S + 6, z0 + 10), (x0, S + 6, z0 + 2)), ((x0 + 11, S + 6, z0 + 19), (x0 + 17, S + 6, z0 + 8))):
        s.thread(k, [a, b], 'iron_chain[axis=x]', soft=True)
    for n in range(4):
        z = z0 + 2 + n * 2
        for i in range(-3, 4):
            for j in range(4):
                if gate_face(i, j, 2.2) and x1 - 4 + i <= x1:
                    k.soft(x1 - 4 + i, S + 3 + j, z, PAPER if n % 2 else PLATE)
    k.set(x0 + 2, S + 3, z1 - 1, 'cauldron').set(x0 + 3, S + 3, z1 - 1, 'cauldron').set(x0 + 2, S + 3, z1 - 3, 'white_concrete').set(x0 + 2, S + 4, z1 - 3, 'birch_fence')
    k.table(x0 + 6, S + 3, z1 - 3, 4, 2, 'birch', (LAMP, 'white_carpet', 'red_carpet'), 'birch_stairs')
    k.bed(x0 + 13, S + 3, z1 - 1, 'east', 'cyan').set(x0 + 12, S + 3, z1 - 1, 'barrel[facing=up]')
    k.loot(x1, S + 3, z0 + 12, 'west', 'bottom_gatehouse_nest', 'barrel')
    k.note(x0 + 5, S + 3, z1 - 6, 'Paper Office', 'Pull the tab and the bar goes up. That is all it does. It took nine of us four years.',
           'The small ones are not cut by us. We only ever cut the first. They were there when we opened the page.', facing='south')
    # A ladder up into the tower with the rooms.
    lx, lz = X + 13, 63
    k.ladder(lx, lz, S + 3, top, 'south', PAPER)
    k.fill(lx, S + 3, lz + 1, lx, S + 5, lz + 1, 'air')
    # The slot and the tab.
    a, b = X + 14, X + 30
    k.fill(a, S + 3, z1 + 1, b, S + 5, z1 + 4, 'air')
    k.fill(a - 1, S + 6, 90, b + 1, S + 6, 90, 'red_concrete')
    for z in range(z1, 104):
        y = S + 2 if z < 99 else S + 1 if z < 102 else S
        for x in range(a, b + 1):
            if z > 100 and (x - a < z - 100 or b - x < z - 100):
                continue
            k.set(x, y, z, SHEET if x not in (a, b) else 'red_concrete')
            for q in range(1, 4):
                if z > 92:
                    k.soft(x, y + q, z, 'air')
    flat(k, 'PULL', a + 8, S + 2, 93, 'north', 'red_concrete')


def book_front(k, X, S, top):
    """The ribbon up to the page, the pen on its chain and the ground it all lies on."""
    for z in range(66, 91):
        for x in range(X - 2, X + 3):
            k.set(x, top, z, 'red_wool' if abs(x - X) < 2 else 'red_concrete')
    for i in range(8):
        z, y = 91 + i, top - i
        for x in range(X - 2, X + 3):
            k.set(x, y, z, 'red_wool_stairs[facing=north]')
            for yy in range(S + 1, y):
                k.set(x, yy, z, 'red_wool')
            for q in range(1, 5):
                if k.get(x, y + q, z) not in (None, 'air'):
                    k.set(x, y + q, z, 'air')
    for z in range(99, 106):
        for x in range(X - 2, X + 3):
            if z < 104 or abs(x - X) >= z - 104 + 1:
                k.set(x + (z - 99) // 3, S, z, 'red_wool' if abs(x - X) < 2 else 'red_concrete')
    # The pen. Everybody walks off with pens, so it is on a chain.
    nib, end = np.array((X - 9.0, top + 1.2, 84.0)), np.array((X - 46.0, S + 9.5, 101.0))
    P = s.space(X - 50, S, 78, X - 4, top + 14, 105)
    way = (end - nib) / np.linalg.norm(end - nib)
    long = float(np.linalg.norm(end - nib))
    d, along, _ = s.along(P, [tuple(nib), tuple(end)])
    body = np.where(along < 7, d - np.maximum(0.5, along / 7 * 2.1), d - 2.3)
    s.put(k, P, body, lambda x, y, z: (lambda t: 'waxed_copper_block' if t < 3 else 'waxed_cut_copper' if t < 7 or 24 < t < 26 or t > long - 2 else INK if t < 24 else 'cyan_concrete')(float(np.dot(np.array((x, y, z)) - nib, way))))
    clip = tuple(nib + way * 27 + np.array((0, 3.0, 0))), tuple(nib + way * 39 + np.array((0, 3.2, 0)))
    s.put(k, P, s.limb(P, clip[0], clip[1], 0.7), 'waxed_copper_block')
    s.put(k, P, s.limb(P, clip[1], tuple(np.array(clip[1]) - (0, 2, 0)), 0.8), 'waxed_copper_block')
    x, z = X - 47, 100
    for i in range(9):
        a = i * 0.36
        px, pz = X - 47.5 + 1.2 * math.sin(i), 97.0 - i * 2.6
        Q = s.space(int(px) - 3, S, int(pz) - 3, int(px) + 4, S + 5, int(pz) + 4)
        n = (0, 1, 0) if i % 2 else (1, 0.2, 0)
        s.put(k, Q, s.both(s.hoop(Q, (px, S + 1.6, pz), n, 1.5, 0.62), S + 1 - Q[1]), 'light_gray_concrete')
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                k.soft(round(px) + a, S + 1, round(pz) + b, SLAB)
    s.put(k, s.space(X - 48, S, 70, X - 42, S + 5, 78), s.hoop(s.space(X - 48, S, 70, X - 42, S + 5, 78), (X - 45, S + 2, 74), (0, 0, 1), 1.9, 0.7), 'waxed_copper_block')
    k.yard(X, 50, 48, 3.0, {'cc:sigma_slab': 6, 'cc:formwork': 2, 'cc:gantry_plate': 1}, 1.7)
    k.path([(X, 105), (X, 99)], 7, {'cc:gantry_plate': 3, 'cc:formwork': 2}, S)
    # Slips of paper that were never bound.
    for n in range(14):
        a = n * 2.4
        x, z = round(X + 47 * math.cos(a)), round(50 + 47 * math.sin(a))
        if 2 < x < 97 and 2 < z < 100 and k.empty(x, S + 1, z) and not k.empty(x, S, z):
            k.set(x, S + 1, z, 'white_carpet')


# Corridor B

# Inside width, inside height, length and thickness of the nine corridors, the first one first.
TUBES = ((31, 35, 25, 5), (23, 26, 18, 4), (17, 19, 14, 3), (13, 14, 10, 2), (9, 10, 8, 2), (7, 8, 6, 1), (5, 6, 4, 1), (3, 4, 4, 1), (1, 2, 3, 1))
DOORS = ((7, 14), (5, 10), (3, 7), (3, 6), (2, 4), (1, 3), (1, 2), (1, 1))
CABLES = ('orange_concrete', 'light_blue_concrete', 'yellow_concrete')


class Tube:
    """One of the corridors. u is the length of a step for whoever it was made for, and all else follows from it."""

    def __init__(self, n, z0):
        self.n = n
        self.w, self.h, self.long, self.t = TUBES[n]
        self.z0, self.z1, self.u = z0, z0 - self.long + 1, self.w / 5
        self.half, self.out, self.top = self.w // 2, self.w // 2 + self.t, self.h + self.t
        self.cut = round(self.u * 0.55) if self.w > 7 else 0
        self.r = self.t + 2 if self.t > 1 else 1
        # So far from the middle its roof is flat.
        self.flat = self.out - self.r

    def inside(self, d, v):
        return d <= self.half and 1 <= v <= self.h and d - self.half + v - self.h + self.cut <= 0

    def body(self, d, v, grow=0):
        a, b, r = d - self.flat, v - self.top + self.r, self.r + grow
        return d <= self.out + grow and v <= self.top + grow and (a <= 0 or b <= 0 or math.hypot(a, b) <= r + 0.35)

    def door(self, i):
        """Where the first and the second pair of doors stand."""
        return self.z0 - round(self.long * (0.22, 0.78)[i])


def corridor_b(c):
    k = Site(c.build('bottom_corridor_b', (72, 60, 108), 'corridor B: the plan drew the passage once and it was built at every size there is, each pushed through the end of the last like the pieces of a telescope. The first is as high as a '
                     'church and the last lets one person through sideways. The doors are the same doors all the way, and the number on them is 7'), 6)
    X, S = 35, 6
    tubes, z = [], 101
    for n in range(len(TUBES)):
        tubes.append(Tube(n, z))
        z = tubes[-1].z1 - 1
    for q in tubes:
        b_shell(k, X, S, q)
    for p, q in zip(tubes, tubes[1:]):
        b_ring(k, X, S, p, q)
    b_mouth(k, X, S, tubes[0])
    b_cupboard(k, X, S, tubes[0])
    b_doors(k, X, S, tubes)
    b_signs(k, X, S, tubes)
    b_first(k, X, S, tubes[0])
    b_under(k, X, S, tubes[1])
    b_on(k, X, S, tubes)
    b_end(k, X, S, tubes[-1])
    b_tower(k, X, S, tubes[0])
    b_roofs(k, X, S, tubes)
    b_yard(k, X, S, tubes)
    k.settle()


def lining(q, x, v, z):
    """The inside of a corridor. It is one drawing at every size."""
    u, d, far = q.u, abs(x), q.z0 - z
    tile = max(2, round(u * 0.9))
    joint = u > 2.5 and far % tile == 0
    if v == 0:
        if far == 0:
            return PLATE
        if d > q.half - max(1, round(u * 0.16)) and q.w > 5:
            return SHEATH
        t = max(1, round(u / 2))
        return 'light_gray_concrete' if ((x + 500 * t + t // 2) // t + far // t) % 2 else SLAB
    if v > q.h and d <= q.half - q.cut:
        lamp = round(u * 0.28)
        if d <= lamp:
            return SHEATH if u > 1.5 and far % max(3, round(u * 2.2)) == 0 else LINE
        return SHEATH if d == lamp + 1 and u > 1.5 else 'light_gray_concrete' if joint else WHITE
    if q.cut and d <= q.half and v > q.h - q.cut:
        return CABLES[(d - q.half + q.cut - 1) % 3]
    line = max(2, round(u * 1.45))
    if v == line and q.h > 3:
        return LINE
    if u > 4 and abs(v - line) == 1:
        return TEAL
    if v < line:
        if v <= round(u * 0.3) and u > 1.9:
            return SHEATH
        return 'polished_deepslate' if joint or u > 2.5 and (line - v) % tile == 0 else 'gray_concrete'
    if v > q.h - q.cut - (1 if u > 3 else 0):
        return PLATE
    return 'light_gray_concrete' if joint or u > 2.5 and (v - line) % tile == 0 else WHITE


def hull(q, x, v, z):
    """The outside of a corridor."""
    far = q.z0 - z
    if v == round(q.h * 0.62):
        return SHEATH
    return PLATE if (far // 8 + int(v) // 9) % 3 == 0 else FORM if (far // 8 + int(v) // 9) % 3 == 1 and v > q.h * 0.62 else SLAB


def b_shell(k, X, S, q):
    """One corridor, with its ribs."""
    near = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for x in range(-q.out - 1, q.out + 2):
        d = abs(x)
        for v in range(0, q.top + 2):
            if q.inside(d, v):
                continue
            if not q.body(d, v):
                # Ribs, but not on the flat of the roof, where people walk.
                if q.t > 1 and q.body(d, v, 1) and d > q.flat + 1:
                    for z in range(q.z0 - 8, q.z1 + 2, -8):
                        k.fill(X + x, S + v, z, X + x, S + v, z - 1, PLATE)
                continue
            inner = v == 0 and d <= q.half or any(q.inside(abs(x + a), v + b) for a, b in near)
            outer = any(not q.body(abs(x + a), v + b) for a, b in near)
            if not inner and not outer:
                k.fill(X + x, S + v, q.z1, X + x, S + v, q.z0, FORM)
                continue
            for z in range(q.z1, q.z0 + 1):
                k.set(X + x, S + v, z, lining(q, x, v, z) if inner else hull(q, x, v, z))


def b_ring(k, X, S, p, q):
    """The plate at the end of one corridor that carries the next."""
    for x in range(-p.out - 1, p.out + 2):
        d = abs(x)
        for v in range(0, p.top + 2):
            if q.inside(d, v) or not p.body(d, v, 1) or v == 0 and d <= q.half:
                continue
            e = max(d - q.half, v - q.h)
            rim = not p.body(d, v)
            if rim and (p.t < 2 or v > p.top and d <= p.flat + 1):
                continue
            tile = max(2, round(p.u * 0.9))
            if not p.inside(d, v):
                face = PLATE
            elif e == 1:
                face = LINE if q.n < 6 else PLATE
            elif e == 2 and q.n < 5:
                face = SHEATH
            elif q.n < 3 and e in (3, 4):
                face = hazard(x, v, 0, 2)
            else:
                face = 'gray_concrete' if v < p.u * 1.45 else 'light_gray_concrete' if p.u > 2.5 and (v - round(p.u * 1.45)) % tile == 0 else WHITE
            k.set(X + x, S + v, q.z0, face)
            if q.body(d, v):
                continue
            edge = p.t > 1 and (rim or not p.body(d, v, -1))
            k.set(X + x, S + v, q.z0 - 1, hazard(x, v, 0, 2) if edge else SHEATH if p.t > 1 and (x % 5 == 0 and v % 5 == 2) else PLATE)


def b_mouth(k, X, S, q):
    """The way in: the first flange, with its lit edge and the name of the corridor over it."""
    ZF = q.z0
    for x in range(-q.out - 3, q.out + 4):
        d = abs(x)
        for v in range(0, q.top + 4):
            if q.inside(d, v) or not q.body(d, v, 3):
                continue
            if v == 0 and d <= q.half:
                for z in range(ZF + 1, ZF + 4):
                    k.set(X + x, S, z, hazard(x, z, 0, 2) if z == ZF + 3 else PLATE)
                continue
            e = max(d - q.half, v - q.h)
            if q.cut and d > q.half - q.cut and v > q.h - q.cut and e < 2:
                e = 1
            for z in range(ZF + 1, ZF + 4):
                if not q.body(d, v, 3 if z == ZF + 2 else 2):
                    continue
                k.set(X + x, S + v, z, LINE if e == 1 else SHEATH if e == 2 else hazard(x, v) if e in (3, 4) else SHEATH if e == 6 and (x + v) % 6 == 0 else PLATE)
    # Its name.
    y = S + q.top + 3
    for x in range(X - 21, X + 22):
        for j in range(8):
            k.set(x, y + 1 + j, ZF + 1, SHEATH if abs(x - X) == 21 or j in (0, 7) else INK)
    letters(k, 'CORRIDOR B', X, y + 7, ZF + 1, 'south', WHITE)
    k.fill(X - 21, y + 1, ZF, X + 21, y + 8, ZF, SHEATH)
    for x in range(X - 20, X + 21, 10):
        k.fill(x, S + q.top - 6, ZF - 1, x, y + 8, ZF - 1, PLATE)
        for i in range(4):
            k.soft(x, y + 4 - i, ZF - 2 - i, PLATE)
    for x in range(X - 18, X + 19, 9):
        k.set(x, y + 9, ZF + 1, PLATE).set(x, y + 9, ZF + 2, PLATE).set(x, y + 8, ZF + 2, HANG)


# doors, signs and what hangs on the walls

def b_door(k, X, S, q, side, zc, kind='shut'):
    """A door in a wall. kind: shut, light (somebody has it on), feet (and stands behind it), open, or old (an 8 under the 7)."""
    dw, dh = DOORS[q.n]
    deep, wall, z0 = 1 if q.t > 1 else 0, q.half + 1, zc - dw // 2
    seven, eight = pixels('7')[0], pixels('8')[0]
    c0, jt = (dw - 3) // 2, dh - 3 if dh > 7 else dh - 1
    for i in range(-1, dw + 1):
        for j in range(dh + 1):
            z, y = z0 + i, S + 1 + j
            if i < 0 or i >= dw or j == dh:
                if q.n < 5:
                    k.set(X + side * wall, y, z, SHEATH)
                if q.n == 0:
                    k.set(X + side * (wall - 1), y, z, PLATE)
                continue
            if kind == 'open':
                k.fill(X + side * wall, y, z, X + side * (q.out + 2), y, z, 'air')
                if j == 0:
                    k.fill(X + side * wall, S, z, X + side * (q.out + 1), S, z, PLATE)
                continue
            if deep:
                k.set(X + side * wall, y, z, 'air')
            read = i - c0 if side > 0 else dw - 1 - i - c0
            row = jt - j
            block = 'cyan_concrete'
            if dw >= 5 and (i in (0, dw - 1) or j in (1, dh - 1, round(dh * 0.36))):
                block = 'cyan_terracotta'
            if dw >= 3 and 0 <= read < 3 and 0 <= row < 5:
                block = INK if (read, row) in seven else 'yellow_terracotta' if kind == 'old' and (read, row) in eight else 'yellow_concrete'
            elif dw == 7 and -1 <= read <= 3 and -1 <= row <= 5 or dw < 3 and dh > 1 and j == dh - 1:
                block = 'yellow_concrete'
            if j == 0 and q.n < 4:
                block = SHEATH
                if kind in ('light', 'feet'):
                    block = 'air'
                    k.set(X + side * (wall + deep + 1), y, z, INK if kind == 'feet' and i in (2, 4) else LINE)
            k.set(X + side * (wall + deep), y, z, block)
    if q.n < 3 and kind != 'open':
        z = z0 + (dw - 1 if side < 0 else 0)
        k.set(X + side * wall, S + 1 + round(dh * 0.36), z, 'waxed_copper_block')
        if q.n == 0:
            k.set(X + side * wall, S + 1 + round(dh * 0.36), z + side, 'waxed_cut_copper').set(X + side * wall, S + 1 + round(dh * 0.36), z + 2 * side, 'waxed_cut_copper')


def b_doors(k, X, S, tubes):
    kinds = {(0, -1, 0): 'feet', (0, -1, 1): 'shut', (0, 1, 0): 'light', (0, 1, 1): 'open', (1, -1, 0): 'open', (1, 1, 0): 'open', (1, 1, 1): 'old', (1, -1, 1): 'light', (2, 1, 1): 'light', (3, -1, 0): 'light',
             (6, -1, 0): 'open'}
    for q in tubes[:-1]:
        for side in (-1, 1):
            for i in (0, 1):
                b_door(k, X, S, q, side, q.door(i), kinds.get((q.n, side, i), 'shut'))
    # The door of the cupboard stands open into the corridor. It is hung on the side one does not expect.
    q = tubes[0]
    zc = q.door(1) + 4
    seven = pixels('7')[0]
    for i in range(7):
        for j in range(14):
            block = 'cyan_terracotta' if i in (0, 6) or j in (0, 13, 5) else 'cyan_concrete'
            if 1 <= i <= 5 and 5 < j < 13:
                block = INK if (i - 2, 11 - j) in seven else 'yellow_concrete'
            k.set(X + 9 + i, S + 1 + j, zc, block).set(X + 9 + i, S + 1 + j, zc - 1, 'cyan_terracotta' if i in (0, 6) or j in (0, 13, 5) else 'cyan_concrete')
    k.set(X + 9, S + 6, zc + 1, 'waxed_copper_block').set(X + 10, S + 6, zc + 1, 'waxed_cut_copper')


FALLS = ('##.....#.', '##.##..#.', '..#####..', '.#.###...', '#...####.', '...##...#', '.##......')


def wet_sign(k, x, y, z, w, h, foot, face):
    """A yellow sign that warns of a wet floor: two boards that lean on one another."""
    half = w // 2
    for j in range(h):
        off = foot * (1 - j / h)
        for i in range(-half, half + 1):
            rim = abs(i) == half or j in (0, h - 1)
            for side in (-1, 1):
                a, b = off, foot * (1 - (j + 1) / h)
                for q in range(int(math.floor(b)), int(math.floor(a)) + 1):
                    k.set(x + i, y + j, z + side * q, INK if rim and w > 3 else 'yellow_concrete')
    for (i, j), block in face.items():
        off = int(math.floor(foot * (1 - j / h)))
        k.set(x + i, y + j, z + off, block)
    return k


def b_signs(k, X, S, tubes):
    q = tubes[0]
    face = {(i - 5, 14 - j): INK for i, j in pixels('WET')[0]}
    for r, row in enumerate(FALLS):
        for i, ch in enumerate(row):
            if ch == '#':
                face[i - 4, 8 - r] = 'red_concrete'
    wet_sign(k, X + 8, S + 1, q.z0 - 7, 13, 17, 6.0, face)
    for q, w, h, foot in zip(tubes[1:5], (9, 5, 5, 3), (12, 9, 6, 4), (4.0, 3.0, 2.0, 1.4)):
        face = {(0, j): INK for j in range(2, h - 2) if j != 3} if h > 5 else {(0, 2): INK}
        if w == 9:
            face.update({(i, j): INK for i in (-1, 1) for j in (6, 7, 8, 9)})
        wet_sign(k, X + q.half - w // 2 - 1, S + 1, q.z0 - round(q.long * 0.48), w, h, foot, face)
    for q in tubes[5:7]:
        k.set(X + q.half, S + 1, q.z0 - 2, 'yellow_candle[candles=%d,lit=true]' % (4 if q.n == 5 else 1))
    # The calendar on the left wall. It is torn off every morning, and it is no use.
    q, seven = tubes[0], pixels('7')[0]
    x, z = X - q.half, q.z0 - 12
    for i in range(9):
        for j in range(16):
            col = (i - 1) // 2
            block = 'red_concrete' if j > 11 else INK if (col, (10 - j) // 2) in seven and i > 0 and j <= 10 and j > 0 else SHEET
            k.set(x, S + 14 + j, z + 4 - i, block)
    for i in (1, 4, 7):
        k.set(x, S + 30, z + 4 - i, 'waxed_copper_block').set(x + 1, S + 29, z + 4 - i, 'waxed_copper_block')
    for q, w, h in ((tubes[2], 5, 7), (tubes[4], 3, 4), (tubes[5], 1, 2)):
        x, z = X - q.half, q.z0 - round(q.long * 0.48)
        for i in range(w):
            for j in range(h):
                lit = w == 5 and (i - 1, 5 - j) in seven or w == 3 and i == 1 and j == 1
                k.set(x, S + round(q.h * 0.42) + j, z + w // 2 - i, 'red_concrete' if j == h - 1 else INK if lit else SHEET)
    # A hose on its reel, for a fire of the right size.
    for q, r in ((tubes[1], 3.6), (tubes[3], 2.0)):
        x, z, y = X - q.half, q.z0 - round(q.long * 0.48), S + round(q.h * 0.52)
        for a in range(-5, 6):
            for b in range(-5, 6):
                d = math.hypot(a, b)
                if d < r + 0.4:
                    k.set(x, y + b, z + a, 'red_concrete' if d > r - 0.7 else PLATE if d < 1 or a == 0 or b == 0 else SHEATH if int(d * 2) % 2 else 'red_concrete')
        if r > 3:
            k.set(x + 1, y, z, 'waxed_copper_block')
        # The end of it hangs down and goes along the wall.
        for yy in range(S + 1, y - round(r)):
            k.set(x, yy, z - round(r), 'red_concrete')
        for zz in range(q.z1 + 2, z - round(r)):
            k.set(x + (1 if math.sin(zz * 0.9) > 0.3 else 0), S + 1, zz, 'red_concrete')
        k.set(x + 1, S + 1, q.z1 + 1, 'waxed_copper_block')


# what is lived in

def b_first(k, X, S, q):
    """Under the yellow sign it is dry, so that is where they live."""
    y, zc = S + 1, q.z0 - 7
    for i, z in enumerate((zc - 4, zc - 2, zc + 2, zc + 4)):
        k.bed(X + 12, y, z, 'east', ('light_gray', 'cyan', 'yellow', 'light_gray')[i])
    k.set(X + 13, y, zc - 3, 'barrel[facing=up]').set(X + 13, y + 1, zc - 3, 'candle[candles=2,lit=true]').set(X + 13, y, zc + 3, 'barrel[facing=up]').set(X + 13, y + 1, zc + 3, 'candle[candles=1,lit=false]')
    k.loot(X + 13, y, zc, 'west', 'bottom_corridor_b', 'chest')
    k.rug(X + 5, zc - 2, X + 10, zc + 2, y, 'light_gray', 'cyan')
    k.set(X + 7, y, zc, 'birch_fence').set(X + 7, y + 1, zc, 'birch_pressure_plate').set(X + 8, y, zc, 'birch_fence').set(X + 8, y + 1, zc, LAMP)
    k.set(X + 7, y, zc - 1, 'birch_stairs[facing=north]').set(X + 8, y, zc + 1, 'birch_stairs[facing=south]').set(X + 6, y, zc, 'birch_stairs[facing=west]')
    k.fill(X + 8, y + 9, zc, X + 8, y + 15, zc, CHAIN).set(X + 8, y + 8, zc, HANG)
    k.stove(X + 4, y, zc - 3, 'west', 0).set(X + 4, y, zc - 4, 'cauldron').set(X + 4, y, zc + 3, 'barrel[facing=up]').set(X + 4, y + 1, zc + 3, 'cake')
    # Washing, from the sign to the calendar.
    line = s.sag((X - 14, S + 15, q.z0 - 17), (X + 8, S + 17, zc), 3.0, 24)
    s.thread(k, line, 'iron_chain[axis=x]', soft=True)
    for i, tint in ((4, 'white'), (7, 'cyan'), (11, 'light_gray'), (14, 'white'), (18, 'yellow')):
        p = line[i]
        a, b, d = round(float(p[0])), round(float(p[1])), round(float(p[2]))
        for j in range(1, 3 if i % 2 else 4):
            k.soft(a, b - j, d, tint + '_wool')
    # Days that were torn off. They make good carpets.
    for x, z, way in ((X - 9, 93, 'north'), (X - 4, 85, 'east'), (X - 11, 80, 'north'), (X - 1, 98, 'west')):
        a, b = (3, 2) if way in ('east', 'west') else (2, 3)
        k.fill(x - a, y, z - b, x + a, y, z + b, 'white_carpet')
        at = {'north': (x, z - 2), 'east': (x + 2, z), 'west': (x - 2, z)}[way]
        flat(k, '7', at[0], y, at[1], way, 'black_carpet')
    k.note(X + 9, y, zc - 1, 'Corridor Sheet', 'Corridor B, door 40 of 40. The doors on the left are the same doors as the ones on the right. Someone has been repainting the numbers. They are all 7.',
           'If the corridor is longer than the plan, walk. It ends. It has always ended. Today it ended later.', facing='south')
    # A door for people in the door for whoever it was, and the wall behind it. It goes to the stair.
    zd = q.door(1)
    k.fill(X - q.out - 2, y, zd - 1, X - q.half - 1, y + 2, zd, 'air')
    k.fill(X - q.half - 2, y + 3, zd - 2, X - q.half - 2, y + 3, zd + 1, SHEATH).fill(X - q.half - 2, y, zd - 2, X - q.half - 2, y + 2, zd - 2, SHEATH).fill(X - q.half - 2, y, zd + 1, X - q.half - 2, y + 2, zd + 1, SHEATH)
    k.fill(X - q.out - 1, S, zd - 1, X - q.half - 1, S, zd, PLATE)
    k.set(X - 18, y + 2, zd - 1, HANG)
    k.crates(X - 14, y, 76 + 1, 5, spread=1)


def b_cupboard(k, X, S, q):
    """Behind the door on the right: the broom cupboard, where they wash."""
    x0, x1, z0, z1, top = X + 21, X + 35, 74, 90, S + 22
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = min(x1 - x, z - z0, z1 - z)
            corner = min(x1 - x, 9) + min(z - z0, z1 - z)
            if corner < 2:
                continue
            for y in range(S, top + 1):
                if y == S:
                    k.set(x, y, z, 'light_gray_concrete' if (x // 3 + z // 3) % 2 else SLAB)
                elif y == top:
                    k.set(x, y, z, PLATE if e == 0 else SLAB)
                elif e == 0 or corner == 2:
                    k.set(x, y, z, SHEATH if y == S + 1 or y == top - 5 else PLATE if (x + z) % 7 == 0 else FORM if y > top - 5 else SLAB)
                elif y == top - 1 and e == 1 and (x + z) % 7 == 0:
                    k.set(x, y, z, PLATE)
    k.fill(x0 + 1, top + 1, z0 + 2, x1 - 2, top + 1, z1 - 2, SLAB)
    # The bucket.
    bx, bz = X + 27, 85
    P = s.space(bx - 6, S + 1, bz - 6, bx + 6, S + 14, bz + 6)
    r = 3.6 + (P[1] - S) * 0.11
    d = np.hypot(P[0] - bx, P[2] - bz) - r
    s.put(k, P, s.both(d, P[1] - S - 8.4), lambda a, b, e: 'waxed_copper_block' if b in (S + 8, S + 1) else 'light_gray_concrete')
    for a in range(bx - 5, bx + 6):
        for e in range(bz - 5, bz + 6):
            for y in range(S + 2, S + 9):
                if math.hypot(a - bx, e - bz) < 3.6 + (y - S) * 0.11 - 1.15:
                    k.set(a, y, e, 'water')
    s.put(k, P, s.hoop(P, (bx, S + 8.5, bz), (0.0, 0.5, 1.0), 4.7, 0.55), PLATE, soft=True)
    k.ladder(bx - 5, bz, S + 1, S + 8, 'west', PLATE)
    k.fill(bx - 4, S + 1, bz, bx - 4, S + 8, bz, 'light_gray_concrete')
    # The mop, with its hair on the floor.
    P = s.space(X + 23, S + 1, 73, X + 35, top + 13, 88)
    head, tip = (X + 30.5, S + 3, 78.5), (X + 26.0, top + 10, 81.0)
    s.put(k, P, s.limb(P, head, tip, 0.8), 'birch_planks')
    s.put(k, P, s.limb(P, (X + 26.35, top + 7.6, 80.8), tip, 1.4), TEAL)
    s.put(k, P, s.egg(P, (head[0], S + 1.6, head[2]), (3.2, 2.3, 2.6)), lambda a, b, e: 'white_wool' if (a * 2 + e) % 3 else 'light_gray_wool')
    s.put(k, P, s.ball(P, (head[0], S + 4.2, head[2]), 1.3), 'cyan_concrete')
    # Lamps for the ceiling. One of them still works.
    for i, z in enumerate((87, 84, 81)):
        for y in range(S + 1, S + 19):
            k.set(x1 - 1, y, z, PLATE if y in (S + 1, S + 18) else LINE if i == 1 else WHITE).set(x1 - 1, y, z + 1, PLATE if y in (S + 1, S + 18) else LINE if i == 1 else WHITE)
    # The shelf, and what one cleans a corridor of this size with.
    f = S + 11
    k.fill(x0 + 1, f, z0 + 1, x1 - 1, f, z0 + 5, 'birch_planks')
    k.fill(x0 + 1, f - 1, z0 + 5, x1 - 1, f - 1, z0 + 5, 'stripped_birch_log[axis=x]')
    for x in (X + 32,):
        P = s.space(x - 4, f + 1, z0 + 1, x + 4, top - 1, z0 + 6)
        s.put(k, P, s.join(s.drum(P, (x, f + 1, z0 + 3), (x, f + 5.6, z0 + 3), 1.9, 1.9), s.drum(P, (x, f + 5.6, z0 + 3), (x, f + 7.4, z0 + 3), 1.9, 0.7)), 'yellow_concrete')
        k.fill(x, f + 8, z0 + 3, x, f + 9, z0 + 3, 'red_concrete')
        k.fill(x - 1, f + 3, z0 + 5, x + 1, f + 4, z0 + 5, WHITE)
    k.fill(X + 24, f + 1, z0 + 1, X + 28, f + 2, z0 + 2, 'sponge')
    k.bed(X + 25, f + 3, z0 + 1, 'east', 'cyan').set(X + 28, f + 3, z0 + 1, LAMP)
    k.fill(X + 25, f + 1, z0 + 3, X + 26, f + 1, z0 + 3, 'birch_stairs[facing=north]')
    k.ladder(X + 23, z0 + 6, S + 1, f, 'south', 'birch_planks')
    k.fill(X + 23, S + 1, z0 + 5, X + 23, f - 1, z0 + 5, 'birch_planks')
    k.loot(X + 29, f + 1, z0 + 1, 'south', 'bottom_corridor_b', 'barrel')
    k.set(X + 22, f + 1, z0 + 1, 'barrel[facing=up]').set(X + 22, f + 2, z0 + 1, 'potted_fern')
    k.note(X + 27, f + 1, z0 + 5, 'Broom Cupboard', 'We mopped from the big end. By the time we got to the small end the big end was dry, so we could not prove it.',
           'Bath on odd days. All days are 7, so bath every day. Water is changed on even days.', facing='south')
    # A gutter, a pipe down the corner, the warm air of the bath and a hatch.
    for z in range(z0 + 2, z1 - 1):
        k.set(x1 + 0, top + 1, z, PLATE)
    for x in range(x0 + 2, x1 - 1):
        k.set(x, top + 1, z1, PLATE).set(x, top + 1, z0, PLATE)
    for y in range(S + 1, top + 2):
        k.set(x1 - 4, y, z1 + 1, 'waxed_copper_block' if (y - S) % 7 == 0 else 'waxed_cut_copper')
    P = s.space(X + 28, top + 1, 83, X + 34, top + 9, 90)
    s.put(k, P, s.drum(P, (X + 31, top + 1, 86), (X + 31, top + 4, 86), 1.4, 1.4), PLATE)
    s.put(k, P, s.drum(P, (X + 31, top + 4, 86), (X + 31, top + 6, 86), 2.6, 0.8), 'waxed_cut_copper')
    for z in range(z0 + 3, z1 - 2, 5):
        k.fill(x1 + 0, S + 5, z, x1 + 0, S + 5, z + 2, SHEATH)
    # Light.
    for x, z in ((X + 24, 80), (X + 31, 80), (X + 27, 88)):
        k.fill(x, top - 5, z, x, top - 1, z, CHAIN).set(x, top - 6, z, HANG)
    k.fill(x1, S + 13, 79, x1, S + 16, 80, 'light_blue_stained_glass').fill(x1, S + 13, 85, x1, S + 16, 86, 'light_blue_stained_glass')


def b_under(k, X, S, q):
    """The doors on the left are the same doors as the ones on the right. It takes a stair, a cellar and another stair."""
    f = S - 5
    z0, z1, zd = q.door(0) - 11, q.door(0) - 4, q.door(0)
    k.fill(X - 21, f, z0 - 1, X + 21, S - 1, z1 + 1, FORM)
    k.fill(X - 20, f, z0, X + 20, f, z1, {'cc:sigma_slab': 3, 'light_gray_concrete': 1})
    k.fill(X - 20, f + 1, z0, X + 20, S - 1, z1, 'air')
    k.fill(X - 21, S, z0 - 1, X - q.out - 1, S, z1 + 1, SLAB).fill(X + q.out + 1, S, z0 - 1, X + 21, S, z1 + 1, SLAB)
    for side in (-1, 1):
        a, b = sorted((X + side * (q.out + 1), X + side * (q.out + 6)))
        # The house over the stair.
        k.fill(a, S + 1, z1 - 6, b, S + 11, zd + 3, SLAB)
        k.fill(a, S + 12, z1 - 6, b, S + 12, zd + 3, PLATE)
        k.fill(a + 1, S + 13, z1 - 4, b - 1, S + 13, zd + 1, SHEATH)
        i0, i1 = (a, b - 1) if side > 0 else (a + 1, b)
        k.fill(i0, S + 1, z1 - 5, i1, S + 10, zd + 2, 'air')
        k.fill(i0, S, z1 + 1, i1, S, zd + 2, PLATE)
        k.fill(i0, S, z1 - 5, i1, S, z1, 'air')
        stairs = i0 + 2 if side > 0 else i0 + 1
        k.fill(i0, f + 1, z1 - 4, i1, S, z1, 'air')
        k.flight(i1, f + 1, z1 - 4, 'south', 5, i1 - i0 + 1, 'light_gray_concrete_stairs', FORM, None, 6)
        k.fill(a, S, z0 - 1, b, S, z1 - 6, SLAB)
        k.set((i0 + i1) // 2, S + 10, zd, HANG).set((i0 + i1) // 2, S + 10, z1 - 4, HANG)
        out_ = b if side > 0 else a
        k.fill(out_, S + 4, zd - 1, out_, S + 7, zd + 1, 'light_blue_stained_glass')
        # Coats, and what they paint with.
        far = i1 if side > 0 else i0
        k.set(far, S + 1, zd + 2, 'barrel[facing=up]').set(far, S + 2, zd + 2, LAMP)
        for i in range(3):
            k.set(far, S + 3, zd - 1 + i, 'tripwire_hook[facing=%s]' % ('west' if side > 0 else 'east'))
    # Light comes down through the floor, and up.
    for x in range(X - 9, X + 10, 6):
        for z in (z0 + 1, z0 + 5):
            k.fill(x, S, z, x + 1, S, z + 1, 'light_blue_stained_glass')
    for x in range(X - 18, X + 19, 6):
        if not k.empty(x, S, z0 + 3):
            k.set(x, S - 1, z0 + 3, HANG)
    # The paint store.
    y = f + 1
    for i, x in enumerate(range(X - 13, X + 14, 2)):
        if i in (6, 7):
            continue
        h = (3, 1, 2, 3, 2, 1, 0, 0, 3, 2, 3, 1, 2, 3)[i]
        for j in range(h):
            k.set(x, y + j, z0, 'yellow_concrete' if (i + j) % 3 else INK).set(x + 1, y + j, z0, INK if (i * j) % 4 == 1 else 'yellow_concrete')
    for i, x in enumerate(range(X - 8, X + 9, 4)):
        k.set(x, y, z1, 'cauldron').set(x + 1, y, z1, ('yellow_concrete_powder', 'black_concrete_powder')[i % 2]).set(x + 2, y, z1, 'barrel[facing=up]')
    k.table(X - 3, y, z0 + 3, 6, 2, 'birch', (LAMP, 'yellow_carpet', 'black_carpet', 'light_gray_carpet', 'yellow_carpet', 'flower_pot'), 'birch_stairs')
    k.note(X + 4, y, z0 + 5, 'Paint Store', 'Numbers in stock: 7. Numbers on order: 7.', 'If somebody asks for door 12, show him door 7. If he asks again, show him the other one.',
           'Went in on the left with a ladder. Came out on the right with a ladder. I do not think it was the same ladder.', facing='south')
    k.loot(X - 1, y, z0, 'south', 'bottom_corridor_b', 'chest')
    k.bed(X + 12, y, z0 + 5, 'east', 'light_gray').set(X + 14, y, z0 + 5, 'barrel[facing=up]').set(X + 14, y + 1, z0 + 5, 'candle[candles=2,lit=true]')


def b_on(k, X, S, tubes):
    """The rest of the way."""
    y = S + 1
    # Somebody is at work on a number.
    q = tubes[1]
    z, x = q.door(1), X + q.half
    for i in (-1, 2):
        k.fill(x - 1, y, z - i, x - 1, y + 4, z - i, 'scaffolding[distance=0]')
    k.fill(x - 1, y + 3, z - 2, x, y + 3, z + 1, 'birch_planks')
    k.fill(x - 1, y, z + 1, x - 1, y + 3, z + 1, 'scaffolding[distance=0]')
    k.set(x, y + 4, z - 2, 'cauldron').set(x, y + 4, z + 1, LAMP)
    k.set(x - 3, y, z - 1, 'barrel[facing=up]').set(x - 3, y + 1, z - 1, 'yellow_carpet').set(x - 4, y, z, 'black_concrete_powder')
    # The third: a break, as long as the pot lasts.
    q = tubes[2]
    z = q.z1 + 3
    k.table(X - 7, y, z, 3, 2, 'birch', ('light_gray_carpet', LAMP, 'cake'), 'birch_stairs')
    k.stove(X - 8, y, z + 4, 'east', 3).set(X - 8, y, z + 5, 'cauldron').set(X - 8, y, z - 1, 'barrel[facing=up]')
    k.stand(X + 3, y, q.z1 + 1, 160, 'as_specified')
    # The fourth: they were measured here, every one, on the way in and on the way out.
    q = tubes[3]
    for i in range(6):
        k.set(X + q.half, y + i, q.z1 + 1, ('birch_planks', 'stripped_birch_wood')[i % 2])
    k.set(X + q.half - 1, y + 3, q.z1 + 1, 'birch_slab[type=top]')
    k.set(X + q.half, y, q.z1 + 2, 'barrel[facing=up]').set(X + q.half, y + 1, q.z1 + 2, LAMP)
    k.note(X + q.half - 1, y, q.z1 + 2, 'Height Check', 'Measured going in, 1.80. Measured coming out, 1.80. He says he could not reach the bell on the way in. He rang it on the way out.',
           'Do not write 1.80 again. We know.', facing='west')
    k.set(X + 1, S + q.h, q.z1 + 1, 'bell[attachment=ceiling,facing=north]') if q.h < 9 else k.fill(X + q.half - 1, S + 8, q.z1 + 1, X + q.half - 1, S + q.h - 2, q.z1 + 1, CHAIN).set(X + q.half - 1, S + 7, q.z1 + 1, 'bell[attachment=ceiling,facing=north]')
    q = tubes[4]
    k.bench(X - q.half, y, q.z0 - 2, 'east', 3, 'birch_stairs')
    # The sixth is the right size, and that is worse.
    q = tubes[5]
    k.set(X - 2, y, q.z0 - 3, 'birch_stairs[facing=west]').set(X - 3, y, q.z0 - 3, 'barrel[facing=up]').set(X - 3, y + 1, q.z0 - 3, LAMP)
    k.note(X - 2, y, q.z0 - 1, 'This One Fits', 'Sit down for a minute. Everybody does. It is the only one that was ever the right size.', 'I got up and went on. It bothered me less when it was too big.', facing='south')


def b_end(k, X, S, q):
    """The other end of the telescope. The corridor comes out in the eyepiece, and somebody sits there and writes down where it ended."""
    cy, z1 = S + 5, q.z1 - 1
    rings = {z1: 4.6, z1 - 1: 5.2, z1 - 2: 5.8, z1 - 3: 6.0, z1 - 4: 6.2, z1 - 5: 6.4, z1 - 6: 6.8, z1 - 7: 7.6, z1 - 8: 7.6}
    for z, r in rings.items():
        for x in range(X - 9, X + 10):
            for y in range(S, S + 14):
                d = math.hypot(x - X, y - cy)
                if d > r + 0.3:
                    continue
                if y == S:
                    k.set(x, y, z, 'birch_planks' if z > z1 - 7 else SHEATH)
                elif z == z1:
                    k.set(x, y, z, PLATE if d > 3.2 else FORM)
                elif z == z1 - 6 and d <= r - 0.9:
                    k.set(x, y, z, 'light_blue_stained_glass' if d < 4.6 or (x + y) % 2 else LINE)
                elif d > r - 0.9:
                    k.set(x, y, z, SHEATH if z <= z1 - 7 else 'waxed_copper_block' if z in (z1 - 1, z1 - 5) else TEAL)
                elif z < z1 - 6 and d > 5.2:
                    k.set(x, y, z, SHEATH)
    k.fill(X, S + 1, z1, X, S + 2, z1, 'air')
    # A way out at the side.
    for y in (S + 1, S + 2, S + 3):
        k.fill(X - 8, y, z1 - 4, X - 4, y, z1 - 3, 'air')
    k.fill(X - 7, S, z1 - 4, X - 4, S, z1 - 3, PLATE)
    k.set(X - 3, S + 9, z1 - 3, HANG).set(X + 2, S + 9, z1 - 4, HANG)
    k.desk(X + 3, S + 1, z1 - 5, 'east', 3, 'birch', (LAMP, 'white_carpet', 'light_gray_carpet'))
    k.set(X - 2, S + 1, z1 - 1, 'barrel[facing=up]').set(X - 2, S + 2, z1 - 1, 'candle[candles=3,lit=true]')
    k.bed(X - 1, S + 1, z1 - 5, 'west', 'cyan')
    k.loot(X + 3, S + 1, z1 - 1, 'west', 'bottom_corridor_b', 'chest')
    k.note(X + 2, S + 1, z1 - 1, 'Where It Ended', 'Monday it ended here. Tuesday it ended here. I moved the chair back a little each day so that it would have the room.',
           'From this side it is the same corridor. The people in it are just further away.', 'There is a tenth. Look down the hole. I have seen the lamp in it go on.', facing='south')
    # The tenth.
    k.set(X + 1, S + 1, z1, 'light_gray_stained_glass')
    k.set(X + 1, S + 1, z1 + 1, 'end_rod[facing=down]')


# outside

def b_tower(k, X, S, q):
    """The stair to the roof, in its cage, with a way in at half height."""
    cx, cz, top = X - 28, q.door(1), S + q.top
    for a in range(8):
        px, pz = cx + 4.6 * math.cos(a * TAU / 8 + TAU / 16), cz + 4.6 * math.sin(a * TAU / 8 + TAU / 16)
        k.fill(round(px), S, round(pz), round(px), top + 5, round(pz), PLATE)
    for y in list(range(S + 8, top + 5, 8)) + [top + 5]:
        for a in range(0, 360, 5):
            px, pz = cx + 4.6 * math.cos(math.radians(a)), cz + 4.6 * math.sin(math.radians(a))
            k.soft(round(px), y, round(pz), SHEATH)
    k.fill(cx, S, cz, cx, top + 7, cz, {'cc:gantry_plate': 3, 'cc:sigma_slab': 1})
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 5, cz + 6):
            d = math.hypot(x - cx, z - cz)
            if d < 5.2:
                k.set(x, S, z, PLATE)
                k.set(x, top + 6, z, SHEATH if d > 4.2 else PLATE)
            if d < 3:
                k.set(x, top + 7, z, PLATE)
    k.set(cx, top + 8, cz, LINE)
    helix(k, cx, cz, 1.0, 3.6, S + 1, top + 1, 'light_gray_concrete_slab', 0.0, 8, 'iron_bars', None)
    for y in range(S + 6, top + 5, 8):
        k.set(cx - 1, y, cz, HANG) if k.empty(cx - 1, y, cz) and not k.empty(cx - 1, y + 1, cz) else None
    # In at the foot, out half way and at the top.
    k.fill(cx + 4, S + 1, cz - 1, cx + 6, S + 3, cz, 'air')
    k.fill(cx + 4, S, cz - 1, X - q.out - 1, S, cz, PLATE)
    for f, to in ((S + 16, X - q.half - 1), (top, X - q.flat)):
        k.fill(cx + 3, f + 1, cz - 1, to, f + 3, cz + 1, 'air')
        k.fill(cx + 4, f, cz - 1, to, f, cz + 1, PLATE)
        for x in range(cx + 5, min(to, X - q.out - 1) + 1):
            k.set(x, f + 1, cz - 2, 'iron_bars').set(x, f + 1, cz + 2, 'iron_bars').soft(x, f, cz - 2, SHEATH).soft(x, f, cz + 2, SHEATH)
    f = S + 16
    k.fill(X - q.half, f, cz - 4, X - q.half + 3, f, cz + 4, PLATE)
    k.fill(X - q.half, f - 1, cz - 4, X - q.half + 1, f - 1, cz + 4, SHEATH)
    k.fill(X - q.half + 3, f + 1, cz - 4, X - q.half + 3, f + 1, cz + 4, 'iron_bars').fill(X - q.half, f + 1, cz - 4, X - q.half + 2, f + 1, cz - 4, 'iron_bars').fill(X - q.half, f + 1, cz + 4, X - q.half + 2, f + 1, cz + 4, 'iron_bars')
    k.set(X - q.half, f + 1, cz + 3, 'birch_stairs[facing=west]').set(X - q.half, f + 1, cz - 3, 'barrel[facing=up]').set(X - q.half, f + 2, cz - 3, LAMP)


def b_roofs(k, X, S, tubes):
    """Down over the roofs, from the largest to the smallest."""
    stair = 'light_gray_concrete_stairs'
    for p, q in zip(tubes[:-2], tubes[1:-1]):
        n, y = p.top - q.top, S + q.top + 1
        z = q.z0 - 2
        if n >= 3:
            a = X + n // 2 + 1
            k.flight(a, y, z, 'west', n, 2 if q.long > 8 else 1, stair, None, None, 4)
            k.fill(a - n - 1, y + n - 1, z - (1 if q.long > 8 else 0), a - n, y + n - 1, z, PLATE)
            k.fill(a - n - 1, y, z, a - n - 1, y + n - 2, z, PLATE)
            k.fill(a - n - 1, y + n, z, a - n, y + n + 2, z + 3, 'air')
        else:
            for i in range(n):
                k.set(X, y + n - 1 - i, q.z0 - 2 - i, stair + '[facing=south]')
                k.fill(X, y, q.z0 - 2 - i, X, y + n - 2 - i, q.z0 - 2 - i, PLATE) if n - 2 - i >= 0 else None
            k.fill(X, y + n, q.z0 - 1, X, y + n + 1, q.z0, 'air')
    # Off the last but one to the ground.
    q = tubes[7]
    k.flight(X - q.out - q.top, S + 1, q.z1 + 2, 'east', q.top, 2, stair, SLAB, None, 4)
    # Rails.
    for q in tubes[:4]:
        y = S + q.top + 1
        for z in range(q.z1 + 1, q.z0 - (0 if q.n else -2)):
            for side in (-1, 1):
                x = X + side * (q.flat + 1)
                if k.empty(x, y, z) and not k.empty(x, y - 1, z):
                    k.set(x, y, z, 'iron_bars')
    q = tubes[0]
    top = S + q.top
    k.fill(X - q.flat - 1, top + 1, q.door(1) - 1, X - q.flat - 1, top + 1, q.door(1) + 1, 'air')
    # New numbers, laid out to dry.
    for x, z in ((X - 7, 96), (X, 96), (X + 7, 96), (X + 7, 87)):
        k.fill(x - 2, top + 1, z - 3, x + 2, top + 1, z + 3, 'yellow_carpet')
        flat(k, '7', x, top + 1, z - 2, 'north', 'black_carpet')
    # The tank, and the one who looks down the steps all day.
    tx, tz = X - 7, 88
    P = s.space(tx - 5, top + 1, tz - 5, tx + 5, top + 13, tz + 5)
    s.put(k, P, s.join(s.drum(P, (tx, top + 4, tz), (tx, top + 9, tz), 3.4, 3.4), s.drum(P, (tx, top + 9, tz), (tx, top + 11.4, tz), 3.6, 0.6)), lambda a, b, d: 'waxed_cut_copper' if b > top + 8 else SHEATH if b in (top + 5, top + 8) else TEAL)
    for a, b in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        k.fill(tx + a, top + 1, tz + b, tx + a, top + 3, tz + b, PLATE)
    hx, hz = X + 5, 80
    k.fill(hx - 3, top + 1, hz - 1, hx + 4, top + 4, hz + 3, FORM).fill(hx - 2, top + 1, hz - 1, hx + 3, top + 4, hz + 2, 'air')
    k.fill(hx - 4, top + 5, hz - 2, hx + 5, top + 5, hz + 4, SHEATH).fill(hx - 3, top + 6, hz, hx + 4, top + 6, hz + 3, PLATE)
    k.fill(hx - 2, top + 2, hz + 3, hx - 1, top + 3, hz + 3, 'light_blue_stained_glass').fill(hx + 2, top + 2, hz + 3, hx + 3, top + 3, hz + 3, 'light_blue_stained_glass')
    k.bed(hx + 2, top + 1, hz + 2, 'east', 'light_gray').stove(hx - 2, top + 1, hz + 2, 'north', 5).set(hx + 1, top + 4, hz + 1, HANG)
    k.set(hx, top + 1, hz - 1, 'birch_stairs[facing=south]').set(hx + 1, top + 1, hz - 1, 'barrel[facing=up]').set(hx + 1, top + 2, hz - 1, 'candle[candles=2,lit=true]')
    k.loot(hx - 1, top + 1, hz + 2, 'north', 'bottom_corridor_b', 'barrel')
    k.note(hx + 3, top + 1, hz, 'Roof Watch', 'Nine roofs, each lower than the last. From up here it looks like something being put away.', 'The last one was not there on my first shift. Nor was the one before it.', facing='west')
    # Pots and vents on the lower roofs, always the same ones.
    for q in tubes[1:4]:
        y, u = S + q.top + 1, q.u
        r = max(0.6, u * 0.36)
        for side in (-1, 1):
            x, z = X + side * (q.flat - round(r) - 1), q.z1 + round(q.long * 0.26)
            P = s.space(int(x - r) - 3, y, int(z - r) - 3, int(x + r) + 3, y + int(u * 1.6) + 3, int(z + r) + 3)
            s.put(k, P, s.drum(P, (x, y, z), (x, y + u * 0.9, z), r, r), PLATE)
            s.put(k, P, s.drum(P, (x, y + u * 0.9, z), (x, y + u * 1.3, z), r * 1.7, r * 0.5), SHEATH if side < 0 else 'waxed_cut_copper')
    # The name of the corridor on its flanks, at every size.
    for q, size in ((tubes[0], 3), (tubes[1], 2), (tubes[2], 1), (tubes[3], 1)):
        lit, wide = pixels('B')
        zc = q.z0 - (6 if q.n == 0 else round(q.long * 0.48))
        for side in (-1, 1):
            if q.n == 1:
                zc = q.z1 + 5
            y = S + round(q.h * 0.86)
            k.fill(X + side * (q.out + 1), y - 5 * size, zc - 2 * size, X + side * (q.out + 1), y + 1, zc + 2 * size, 'air')
            for i, j in lit:
                for a in range(size):
                    for b in range(size):
                        z = zc + side * (-1) * ((i - 1) * size + a - size // 2)
                        y = S + round(q.h * 0.86) - (j * size + b)
                        k.set(X + side * q.out, y, z, WHITE)


def b_yard(k, X, S, tubes):
    """The cables along the flanks and the ground."""
    for side in (-1, 1):
        for i, tint in enumerate(('orange_concrete', INK, 'light_blue_concrete')):
            last = None
            for q in tubes[:5]:
                for z in range(q.z0 - (0 if q.n else -1), q.z1 - 1, -1):
                    t = ((q.z0 - z) % 8) / 8
                    y = S + max(2, round(q.h * 0.30)) + i * (2 if q.n < 3 else 1) - round((1.4 if q.n < 3 else 0.6) * math.sin(math.pi * t))
                    x = X + side * (q.out + 1)
                    if k.empty(x, y, z):
                        k.set(x, y, z, tint)
                    if last:
                        for yy in range(min(y, last[1]), max(y, last[1]) + 1):
                            if k.empty(x, yy, z):
                                k.set(x, yy, z, tint)
                        for xx in range(min(x, last[0]), max(x, last[0]) + 1):
                            if k.empty(xx, last[1], z) and abs(last[0] - x) > 1:
                                k.set(xx, last[1], z, tint)
                    last = x, y
    k.yard(X, 84, 33, 3.4, {'cc:sigma_slab': 6, 'cc:formwork': 2, 'cc:gantry_plate': 1}, 0.6)
    k.yard(X, 52, 25, 3.0, {'cc:sigma_slab': 6, 'cc:formwork': 2, 'cc:gantry_plate': 1}, 2.1)
    k.yard(X, 18, 16, 2.6, {'cc:sigma_slab': 6, 'cc:formwork': 2, 'cc:gantry_plate': 1}, 4.0)
    k.path([(X, 107), (X, 103)], 11, {'cc:gantry_plate': 3, 'cc:formwork': 2}, S)
    k.path([(X - 6, 6), (X - 10, 16), (X - 13, 30), (X - 21, 48), (X - 24, 62), (X - 28, 76)], 3, {'cc:gantry_plate': 3, 'cc:formwork': 2}, S)
    for x, z in ((X - 11, 18), (X - 15, 36), (X - 23, 54), (X - 21, 105), (X + 20, 105)):
        k.lamp(x, S + 1, z, 5, 'iron_bars', None, LAMP, PLATE)


# the Control Desk

# Width, height, depth, how deep the slope with the switches is and how far it drops, the width of a pedestal, how thick a screen is, and a screen's width and height.
DESKS = ((73, 25, 39, 14, 6, 21, 4, 21, 15), (37, 12, 20, 7, 3, 10, 2, 11, 8), (19, 6, 10, 3, 1, 5, 1, 5, 4), (9, 3, 5, 2, 0, 2, 1, 3, 2), (5, 1, 2, 1, 0, 1, 0, 1, 1))
AMBER, RED, ROSE = 'ochre_froglight', 'redstone_lamp[lit=true]', 'pearlescent_froglight'


class Desk:
    """One of the five desks. The next one stands on it."""

    def __init__(self, n, X, y0, zb):
        self.n, self.X, self.y0, self.zb = n, X, y0, zb
        self.w, self.h, self.d, self.c, self.drop, self.p, self.m, self.mw, self.mh = DESKS[n]
        self.half, self.top, self.front = self.w // 2, y0 + self.h - 1, zb + self.d - 1
        self.brow = (7, 3, 2, 1, 1)[n]

    def y(self, z):
        """Its highest block in the row z."""
        over = z - self.front + self.c
        return self.top - (round(self.drop * over / self.c) if over > 0 else 0)


def control_desk(c):
    k = Site(c.build('bottom_control_desk', (108, 72, 86), 'the control desk: the only desk anybody was given. It felt as big as a town to the one who sat at it, so that is how it was remembered. On it stands the same desk half as big, and '
                     'on that one the same again, and on the fifth lies the log'), 6)
    X, S = 66, 6
    desks, y0, zb = [], S + 1, 6
    for n in range(5):
        desks.append(Desk(n, X, y0, zb))
        y0, zb = desks[-1].top + 1, zb + desks[-1].m + (1 if n < 3 else 0)
    for q in desks[:4]:
        d_body(k, q)
        d_screens(k, q)
        d_switches(k, q)
    d_works(k, X, S, desks[0])
    d_drawers(k, X, S, desks[0])
    d_cupboard(k, X, S, desks[0])
    d_under(k, X, S, desks[0])
    d_things(k, X, S, desks)
    d_climb(k, X, desks)
    d_last(k, X, desks)
    d_floor(k, X, S, desks[0])
    k.settle()


def d_body(k, q):
    """The desk itself: two pedestals, a panel at the back, the slope and the flat."""
    X, u = q.X, (14, 7, 3.5, 1.75, 1)[q.n]
    brow = q.y(q.front) - q.brow + 1
    panel = q.zb + round(q.d * 0.2)
    text = {}
    if q.n == 0:
        lit, wide = pixels('DESK 1 OF 1')
        text = {(i - wide // 2, q.y(q.front) - 1 - j) for i, j in lit}
    for x in range(-q.half, q.half + 1):
        ped = abs(x) > q.half - q.p
        for z in range(q.zb, q.front + 1):
            yt, side, end = q.y(z), abs(x) == q.half, z in (q.zb, q.front)
            low = q.y0 if ped or panel <= z <= panel + (1 if q.n < 2 else 0) else brow
            slope = z > q.front - q.c
            for y in range(low, yt + 1):
                if y == yt:
                    if side or end:
                        block = SHEATH
                    elif slope:
                        block = 'light_gray_concrete' if q.n < 2 and (x % round(u * 0.86) == 0 or (q.front - z) % round(u * 0.36) == 0 and q.n == 0) else WHITE
                    else:
                        block = PLATE if q.n == 0 and (x % 12 == 6 or z % 10 == 5) else FORM
                elif (side or end) and y == yt - 1 and q.n < 3 and not (z == q.front and q.n == 0):
                    block = LINE
                elif z == q.front and y >= brow:
                    block = WHITE if (x, y) in text else SHEATH if y in (brow, yt - 1) and q.n == 0 else INK
                    if q.n == 0 and y == brow:
                        block = LINE
                elif side:
                    if q.n == 0:
                        block = SHEATH if (z - q.zb) % 13 in (0, 12) or y in (q.y0, q.y0 + 1) or y in (yt - 2, yt - 3) else PLATE if (z - q.zb) % 13 in (1, 11) or y in (q.y0 + 2, yt - 4) else 'gray_concrete'
                    else:
                        block = SHEATH if y == q.y0 else 'gray_concrete' if (z - q.zb) % 5 else PLATE
                elif z == q.front:
                    # Fronts of drawers and of the cupboard.
                    i, j = abs(x) - q.half + q.p, y - q.y0
                    lots = max(1, round((brow - q.y0) / (u * 0.43)))
                    each = (brow - q.y0) / lots
                    edge = i in (0, 1) and q.n < 2 or j % max(1, round(each)) == 0
                    block = SHEATH if edge else 'light_gray_concrete'
                elif z == q.zb:
                    block = SHEATH if (x % 9 == 0 or y == q.y0) and q.n < 2 else PLATE if y % 3 else SLAB
                else:
                    block = FORM if q.n == 0 else SLAB
                k.set(X + x, y, z, block)


def d_screens(k, q):
    """Three screens at the back of the desk. The left one has the start-up on it, the right one the time and the one in the middle is only lit."""
    X, foot = q.X, (3, 1, 0, 0)[q.n]
    y0, rim = q.top + 1 + foot, 1 if q.n < 2 else 0
    time = set()
    if q.n == 0:
        for at, ch in ((0, '0'), (4, '6'), (10, '0'), (14, '0')):
            time |= {(at + i, j) for i, j in pixels(ch)[0]}
        time |= {(8, 1), (8, 3)}
    for side in (-1, 0, 1):
        cx = X + side * (q.mw + (3 if q.n == 0 else 1))
        for a in range(q.mw):
            for b in range(q.mh):
                x, y = cx - q.mw // 2 + a, y0 + b
                edge = min(a, q.mw - 1 - a, b, q.mh - 1 - b) < rim
                for z in range(q.zb, q.zb + q.m):
                    k.set(x, y, z, SHEATH if z == q.zb + q.m - 1 or q.n < 2 and (a in (0, q.mw - 1) or b in (0, q.mh - 1)) else PLATE if (b % 3 or a % 5 == 0) else INK)
                if edge:
                    continue
                i, j = a - rim, q.mh - 1 - rim - b
                wide, high = q.mw - 2 * rim, q.mh - 2 * rim
                if side == 0:
                    lit = LINE if q.n > 0 or 0 < i < wide - 1 and 0 < j < high - 1 else TEAL
                elif q.n == 0 and side < 0:
                    # Six steps. The last one is taking its time.
                    row, on = j // 2, j % 2 == 0
                    lit = INK if not on or row > 5 else 'lime_concrete' if i in (1, 2) and row < 5 else 'orange_concrete' if i in (1, 2) else LINE if 4 <= i < (17, 14, 16, 17, 12, 7)[row] else TEAL if 4 <= i < 18 and row == 5 and i % 2 else INK
                elif q.n == 0:
                    lit = LINE if (i - 1, j - 3) in time else TEAL if j in (1, 10) and 0 < i < wide - 1 else INK
                elif q.n == 1 and side < 0:
                    lit = LINE if j % 2 == 0 and i < (8, 6, 4)[j // 2] else INK
                elif q.n == 1:
                    lit = LINE if (i - 3, j) in pixels('7')[0] else INK
                else:
                    lit = TEAL if (a + b) % 2 else LINE
                k.set(x, y, q.zb + q.m - 1, lit)
        if foot:
            r = foot * 2 + 1
            k.fill(cx - r, q.top + 1, q.zb, cx + r, q.top + foot, q.zb + q.m - 1, PLATE)
            if q.n == 0:
                k.fill(cx - r - 3, q.top + 1, q.zb, cx + r + 3, q.top + 1, q.zb + q.m - 1, SHEATH)
    if q.n == 0:
        # What has been stuck to them.
        for cx, y, text, tint in ((X - 33, q.top + 5, 'NO', 'yellow_concrete'), (X + 19, q.top + 13, '7', 'yellow_concrete'), (X + 32, q.top + 4, 'NO', 'pink_concrete')):
            lit, wide = pixels(text)
            for i in range(-1, wide + 1):
                for j in range(-1, 6):
                    k.set(cx - wide // 2 + i, y + 4 - j, q.zb + q.m, INK if (i, j) in lit else tint)


def d_dial(k, q, cx, cz, r, turn):
    """A dial that lies in the slope."""
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x - cx, z - cz)
            if d > r + 0.4 or z >= q.front:
                continue
            a = math.degrees(math.atan2(-(z - cz), x - cx)) % 360
            # The needle.
            off = abs((x - cx) * math.sin(math.radians(turn)) + (z - cz) * math.cos(math.radians(turn)))
            fore = (x - cx) * math.cos(math.radians(turn)) - (z - cz) * math.sin(math.radians(turn))
            block = SHEATH if d > r - 0.6 else 'red_concrete' if d < 0.8 or off < 0.6 and fore > 0 else INK if d > r - 1.7 and int(a / 15) % 2 == 0 and a < 230 else WHITE
            k.set(x, q.y(z), z, block)


def d_switches(k, q):
    """What is on the slope. The big green one is on the right."""
    X, z0 = q.X, q.front - q.c
    tints = (LINE, 'light_gray_concrete', AMBER, 'white_terracotta', LINE, RED, 'light_gray_concrete', GLOW, AMBER, 'white_terracotta', ROSE)
    if q.n == 0:
        d_dial(k, q, X - 29, z0 + 7, 5, 120)
        d_dial(k, q, X - 17, z0 + 7, 5, 35)
        for i, x in enumerate(range(X - 9, X + 9, 4)):
            for j, t in enumerate((3, 7, 11)):
                if (i, j) == (4, 1):
                    continue
                z = z0 + t
                y = q.y(z)
                tint = tints[(i * 3 + j * 5) % 11]
                k.fill(x - 1, y - 1, z - 1, x + 1, y, z + 1, SHEATH)
                k.fill(x - 1, y + 1, z, x + 1, y + 1, z, tint).fill(x, y + 1, z - 1, x, y + 1, z + 1, tint)
                k.set(x, y, z, tint)
        # Sliders at the far right.
        for i, x in enumerate((X + 29, X + 32)):
            for z in range(z0 + 2, z0 + 13):
                k.set(x, q.y(z), z, INK)
            z = z0 + (4, 9)[i]
            k.fill(x - 1, q.y(z) + 1, z, x + 1, q.y(z) + 2, z, 'waxed_copper_block')
        # The green one, its ring and its rail.
        gx, gz = X + 19, z0 + 7
        P = s.space(gx - 9, q.y(gz) - 3, gz - 9, gx + 9, q.y(gz) + 8, gz + 9)
        for x in range(gx - 9, gx + 10):
            for z in range(gz - 7, gz + 7):
                d = math.hypot(x - gx, z - gz)
                if d < 6.9 and z < q.front:
                    k.set(x, q.y(z), z, hazard(x, z, 0, 2) if d > 5.4 else SHEATH)
        s.put(k, P, s.both(s.egg(P, (gx, q.y(gz), gz), (4.7, 4.4, 4.7)), q.y(gz) - 1.5 - P[1]), lambda x, y, z: GLOW if y > q.y(gz) + 2 else 'lime_concrete')
        for a in range(0, 360, 5):
            x, z = round(gx + 7.6 * math.cos(math.radians(a))), round(gz + 7.6 * math.sin(math.radians(a)))
            if z0 < z < q.front and not 250 < a < 290:
                free(k, x, q.y(z) + 1, z, 'iron_bars')
        for x, z in ((gx - 5, gz + 5), (gx + 5, gz + 5), (gx - 5, gz - 5), (gx + 5, gz - 5)):
            y = q.y(z) + 1
            k.set(x, y, z, PLATE).set(x, y + 1, z, LAMP)
        # The key. It has not been taken out since.
        kx, kz = X + 8, z0 + 3
        y = q.y(kz)
        for x in range(kx - 2, kx + 3):
            for z in range(kz - 2, kz + 3):
                if math.hypot(x - kx, z - kz) < 2.4:
                    k.set(x, q.y(z), z, 'waxed_cut_copper')
        k.fill(kx, y + 1, kz, kx, y + 3, kz, 'waxed_copper_block')
        P = s.space(kx - 5, y + 2, kz - 2, kx + 5, y + 12, kz + 2)
        s.put(k, P, s.hoop(P, (kx, y + 6, kz), (0, 0, 1), 2.6, 0.75), 'waxed_copper_block')
    elif q.n == 1:
        d_dial(k, q, X - 14, z0 + 4, 2.4, 120)
        d_dial(k, q, X - 8, z0 + 4, 2.4, 35)
        for i, x in enumerate(range(X - 4, X + 5, 2)):
            for j, t in enumerate((2, 5)):
                z = z0 + t
                k.set(x, q.y(z) + 1, z, tints[(i * 3 + j * 5) % 11])
        gx, gz = X + 9, z0 + 4
        for x in range(gx - 3, gx + 4):
            for z in range(gz - 3, gz + 3):
                d = math.hypot(x - gx, z - gz)
                if d < 3.4:
                    k.set(x, q.y(z), z, hazard(x, z, 0, 1) if d > 2.4 else SHEATH)
                if d < 2.3:
                    k.set(x, q.y(gz) + 1, z, 'lime_concrete')
                if d < 1.2:
                    k.set(x, q.y(gz) + 2, z, GLOW)
        for i, x in enumerate((X + 14, X + 16)):
            for z in range(z0 + 1, q.front):
                k.set(x, q.y(z), z, INK)
            k.set(x, q.y(z0 + 2 + i * 3) + 1, z0 + 2 + i * 3, 'waxed_copper_block')
    elif q.n == 2:
        for i, x in enumerate(range(X - 7, X + 3, 2)):
            k.set(x, q.y(q.front - 1), q.front - 1, tints[(i * 3) % 11]).set(x, q.y(q.front - 1) + 1, q.front - 1, 'stone_button[face=floor,facing=north]')
        k.fill(X + 4, q.y(q.front - 1), q.front - 1, X + 5, q.y(q.front - 1), q.front - 1, 'lime_concrete').fill(X + 4, q.y(q.front - 1) + 1, q.front - 1, X + 5, q.y(q.front - 1) + 1, q.front - 1, 'lime_carpet')
        k.set(X + 7, q.y(q.front - 1) + 1, q.front - 1, 'lever[face=floor,facing=north]').set(X + 8, q.y(q.front - 1) + 1, q.front - 1, 'lever[face=floor,facing=north,powered=true]')
    else:
        for i, x in enumerate(range(X - 3, X + 2, 2)):
            k.set(x, q.top, q.front, tints[(i * 5 + 2) % 11])
        k.set(X + 3, q.top, q.front, 'lime_concrete')


# inside

def d_works(k, X, S, q):
    """Under the switches: a lamp for each and somebody who changes them."""
    f, z0, z1 = q.y(q.front) - q.brow + 1, q.zb + 12, q.front - 2
    for z in range(z0, z1 + 1):
        k.fill(X - 35, f + 1, z, X + 35, q.y(z) - 2, z, 'air')
        k.fill(X - 35, f, z, X + 35, f, z, PLATE if z0 + 5 <= z <= z0 + 8 else SLAB)
    # Two walls, so that it is three rooms.
    for side in (-1, 1):
        x = X + side * 15
        for z in range(z0, z1 + 1):
            k.fill(x, f + 1, z, x, q.y(z) - 2, z, 'light_gray_concrete' if z % 5 else PLATE)
        k.fill(x, f + 1, z0 + 5, x, f + 4, z0 + 8, 'air')
        k.fill(x, f + 5, z0 + 4, x, f + 5, z0 + 9, SHEATH)
    # The lamps hang from the buttons above them.
    slope = q.front - q.c
    for i, x in enumerate(range(X - 9, X + 9, 4)):
        for j, t in enumerate((3, 7, 11)):
            if (i, j) == (4, 1):
                continue
            z = slope + t
            y = q.y(z) - 1
            tint = k.get(x, y + 1, z)
            k.fill(x - 1, y, z - 1, x + 1, y, z + 1, SHEATH).set(x, y - 1, z, PLATE)
            if y - 3 > f + 3 or (i + j) % 2:
                k.set(x, y - 2, z, tint or LINE) if y - 2 > f + 2 else None
    # Every lamp has a lead of its own, along the ceiling and down the wall.
    leads = ('orange_concrete', 'light_blue_concrete', 'yellow_concrete', INK, WHITE)
    for i, x in enumerate(range(X - 9, X + 9, 4)):
        for w in (0, 1):
            for z in range(z0, slope + 11 - w * 4):
                if k.get(x + w, q.y(z) - 1, z) not in (None, SHEATH):
                    k.set(x + w, q.y(z) - 1, z, leads[(i + w * 2) % 5])
            k.fill(x + w, f + 5 + (i + w) % 3, z0 - 1, x + w, q.y(z0) - 1, z0 - 1, leads[(i + w * 2) % 5])
        k.fill(X - 12, f + 5 + i % 3, z0 - 1, x + 1, f + 5 + i % 3, z0 - 1, leads[i % 5]) if i % 2 else k.fill(x, f + 5 + i % 3, z0 - 1, X + 12, f + 5 + i % 3, z0 - 1, leads[i % 5])
    for x in (X - 12, X - 6, X, X + 6, X + 12):
        k.set(x, q.y(z0 + 4) - 2, z0 + 4, HANG)
    for z in range(z0 + 2, slope + 2, 6):
        for x in (X - 9, X + 9):
            k.fill(x, f + 1, z, x, q.y(z) - 2, z, PLATE)
            k.set(x, f + 3, z, LINE)
    # The green one from below: a rod, a spring, and a hand's breadth of air.
    gx, gz = X + 19, slope + 7
    y = q.y(gz) - 2
    k.fill(gx - 1, y - 1, gz - 1, gx + 1, y, gz + 1, 'waxed_copper_block')
    for x in range(gx - 3, gx + 4):
        for z in range(gz - 3, gz + 4):
            d = math.hypot(x - gx, z - gz)
            if d < 3.4 and z < q.front:
                k.set(x, f, z, hazard(x, z, 0, 1) if d > 2.3 else 'redstone_block' if d < 1.2 else SHEATH)
                if 1.7 < d < 2.6:
                    for yy in range(f + 1, y + 1):
                        if (yy + int(math.degrees(math.atan2(z - gz, x - gx)) / 90)) % 3 == 0:
                            k.set(x, yy, z, 'waxed_cut_copper')
    # Left: the clockwork of the two dials. Right: the head of the stair.
    for cx, r, turn in ((X - 29, 4.4, 0), (X - 22, 3.4, 9), (X - 27, 2.6, 4)):
        z, cy = slope - (2 if r > 3 else 5), f + 5
        P = s.space(cx - 6, f + 1, z - 1, cx + 6, f + 11, z + 1)
        ang = np.degrees(np.arctan2(P[1] - cy, P[0] - cx)) + turn
        d = np.hypot(P[0] - cx, P[1] - cy)
        gear = np.where(d < 1.2, -1.0, np.where((d > r - 1.1) & (d < r + np.where(ang % 40 < 20, 0.9, 0.0)), -1.0, np.where((np.abs(ang % 60 - 30) < 9) & (d < r), -1.0, 1.0)))
        s.put(k, P, np.maximum(gear, np.abs(P[2] - z) - 0.5), 'waxed_cut_copper' if r > 4 else 'waxed_copper_block' if r > 3 else PLATE)
        k.fill(cx, cy, z0 - 1, cx, cy, z, SHEATH)
    for cx in (X - 29, X - 17):
        k.fill(cx, f + 1, slope + 7, cx, q.y(slope + 7) - 2, slope + 7, 'waxed_copper_block')
    # The bench of the one who does the lamps, his bed and his stores.
    y = f + 1
    k.desk(X + 5, y, z0, 'north', 5, 'birch', (LAMP, AMBER, 'white_carpet', LINE, 'flower_pot'))
    k.shelves(X - 3, y, z0, 'south', 6, 4, 0.5, ('barrel', 'barrel'))
    for i in range(4):
        k.set(X - 12 + i, y, z0, ('barrel[facing=up]', AMBER, 'barrel[facing=south]', LINE)[i])
    k.set(X - 12, y + 1, z0, ROSE)
    k.bed(X - 13, y, z0 + 13, 'south', 'cyan').set(X - 12, y, z0 + 14, 'barrel[facing=up]').set(X - 12, y + 1, z0 + 14, 'candle[candles=2,lit=true]')
    k.note(X + 6, y, z0 + 2, 'Lamps', 'One lamp for every switch. If it is out, change it. If it was never on, change it anyway.',
           'Somebody is walking about on the switches again. You can hear it from here. Go up and ask them to go round the green one.', facing='south')
    k.loot(X - 26, y, z0 + 1, 'south', 'bottom_control_desk', 'barrel')
    k.crates(X - 33, y, z0 + 1, 7, spread=3)
    k.table(X - 22, y, z0 + 2, 3, 2, 'birch', (LAMP, 'light_gray_carpet'), 'birch_stairs')
    k.set(X - 30, q.y(z0 + 8) - 2, z0 + 8, HANG).set(X - 20, q.y(z0 + 8) - 2, z0 + 8, HANG).set(X + 21, q.y(z0 + 8) - 2, z0 + 8, HANG)
    # Up through the hole where a switch is missing.
    hx, hz = X + 7, slope + 7
    k.fill(hx - 1, q.y(hz) - 2, hz - 1, hx + 1, q.y(hz), hz + 1, SHEATH)
    k.fill(hx, f + 1, hz, hx, q.y(hz) + 2, hz, 'air')
    k.ladder(hx, hz, f + 1, q.y(hz), 'south', PLATE)
    k.set(hx + 1, q.y(hz) + 1, hz - 1, 'orange_concrete').set(hx + 1, q.y(hz) + 2, hz - 1, LAMP)


def d_drawer(k, x0, x1, y, high, zin, zout, floor='birch_planks'):
    """A drawer that stands open: its front is at zout and its room goes back to zin."""
    k.fill(x0, y, zin, x1, y, zout, floor)
    for z in range(zin, zout + 1):
        for x in (x0, x1):
            k.fill(x, y + 1, z, x, y + high - 2, z, 'light_gray_concrete')
    k.fill(x0 + 1, y + 1, zin, x1 - 1, y + high - 1, zout - 1, 'air')
    k.fill(x0 - 1, y, zout, x1 + 1, y + high - 1, zout, 'light_gray_concrete')
    for x in (x0 - 1, x1 + 1):
        k.fill(x, y, zout, x, y + high - 1, zout, SHEATH)
    k.fill(x0 - 1, y, zout, x1 + 1, y, zout, SHEATH)
    mid = (x0 + x1) // 2
    k.fill(mid - 4, y + 2, zout + 1, mid + 4, y + 2, zout + 1, 'waxed_copper_block').set(mid - 4, y + 3, zout + 1, 'waxed_cut_copper').set(mid + 4, y + 3, zout + 1, 'waxed_cut_copper')
    k.fill(mid - 3, y + 4, zout, mid + 3, y + 4, zout, WHITE)


def d_drawers(k, X, S, q):
    """The left pedestal. The drawers were left open, the lowest one furthest, so that is the stair."""
    x0, x1, front = X - 34, X - 17, q.front
    k.fill(x0 - 1, q.y0, q.front, x1 + 1, q.y0 + 11, q.front, 'air')
    d_drawer(k, x0, x1, q.y0, 6, q.zb + 9, front + 14)
    d_drawer(k, x0, x1, q.y0 + 6, 6, q.zb + 9, front + 7)
    for z in (front,):
        for y in range(q.y0, q.y0 + 12):
            k.set(x0 - 1, y, z, SHEATH).set(x1 + 1, y, z, SHEATH)
    # Over the edge of the first, over the edge of the second and up to the switches.
    k.ladder(x0 + 3, front + 15, q.y0, q.y0 + 5, 'south', None)
    k.ladder(x0 + 3, front + 13, q.y0 + 1, q.y0 + 5, 'north', None)
    k.ladder(x0 + 6, front + 8, q.y0 + 1, q.y0 + 11, 'south', PLATE)
    k.ladder(x0 + 6, front + 6, q.y0 + 7, q.y0 + 11, 'north', None)
    k.ladder(x0 + 9, front + 1, q.y0 + 7, q.y(front), 'south', PLATE)
    # The first: beds, filed by the hour of the shift.
    y = q.y0 + 1
    tints = ('light_gray', 'cyan', 'white', 'light_gray', 'yellow', 'cyan', 'light_gray')
    for i, z in enumerate(range(q.zb + 11, front - 2, 4)):
        k.bed(x0 + 3, y, z, 'west', tints[i % 7]).bed(x1 - 3, y, z, 'east', tints[(i + 3) % 7])
        k.set(x0 + 1, y, z + 1, 'birch_planks').set(x0 + 1, y + 1, z + 1, 'candle[candles=1,lit=%s]' % ('true' if i % 2 else 'false'))
        k.set(x1 - 1, y, z + 1, 'birch_planks').set(x1 - 1, y + 1, z + 1, 'candle[candles=1,lit=%s]' % ('false' if i % 2 else 'true'))
        for x in (x0 + 5, x1 - 5):
            k.set(x, y, z + 2, 'birch_fence').set(x, y + 1, z + 2, 'birch_fence')
    for z in range(q.zb + 12, front, 8):
        k.set((x0 + x1) // 2, q.y0 + 5, z, HANG)
    k.rug((x0 + x1) // 2 - 1, q.zb + 11, (x0 + x1) // 2 + 1, front + 8, y, 'light_gray', 'cyan')
    k.crates(x1 - 4, y, front + 7, 6, spread=2)
    k.note(x0 + 6, y, front - 1, 'Drawer Three', 'Beds are filed by shift. All shifts are the first one, so take whichever is warm.', 'Do not shut the drawer. I mean it. It took four of us to open it.', facing='south')
    # The second: forms, hung up in rows.
    y = q.y0 + 7
    for n, z in enumerate(range(q.zb + 13, front - 3, 3)):
        gap = x0 + 3 + (n * 5) % 12
        for x in range(x0 + 1, x1):
            if gap <= x <= gap + 1:
                continue
            for j in range(4):
                k.set(x, y + j, z, ('light_blue_concrete' if j == 3 and x < x0 + 6 else 'orange_concrete' if j == 3 and n % 3 == 0 and x > x1 - 5 else 'light_gray_concrete' if j == 1 and x % 3 else SHEET))
    for z in range(q.zb + 14, front, 6):
        k.set((x0 + x1) // 2, q.y0 + 11, z, HANG)
    k.table(x1 - 6, y, front + 2, 4, 2, 'birch', (LAMP, 'white_carpet', 'light_gray_carpet'), 'birch_stairs')
    # At the back of it a stair up to the lamps.
    f = q.y(q.front) - q.brow + 1
    k.fill(x0 + 1, y, q.zb + 9, x1 - 1, y + 4, q.zb + 12, 'air')
    k.fill(x0 + 5, f, q.zb + 10, x0 + 12, f, q.zb + 12, 'air')
    k.fill(x0 + 5, f + 1, q.zb + 10, x0 + 14, f + 5, q.zb + 12, 'air')
    k.flight(x0 + 5, y, q.zb + 11, 'east', 6, 2, 'light_gray_concrete_stairs', SLAB, None, 5)
    k.fill(x0 + 11, f, q.zb + 10, x0 + 14, f, q.zb + 12, SLAB)
    k.fill(x0 + 5, f + 1, q.zb + 12, x0 + 10, f + 1, q.zb + 12, 'air')


def d_cupboard(k, X, S, q):
    """The right pedestal: the relays, and the short way up."""
    x0, x1, z0, z1, f = X + 17, X + 34, q.zb + 2, q.front - 1, q.y(q.front) - q.brow + 1
    y = q.y0
    k.fill(x0, y, z0, x1, f - 1, z1, 'air')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            k.set(x, y - 1, z, 'light_gray_concrete' if (x // 2 + z // 2) % 2 else SLAB)
    # Its door is off the latch.
    k.fill(X + 20, y, q.front, X + 27, y + 9, q.front, 'air')
    for z in range(q.front + 1, q.front + 9):
        for j in range(10):
            k.set(X + 28, y + j, z, SHEATH if z in (q.front + 1, q.front + 8) or j in (0, 9) else 'light_gray_concrete')
    k.fill(X + 27, y + 4, q.front + 7, X + 27, y + 6, q.front + 7, 'waxed_copper_block').fill(X + 29, y + 4, q.front + 7, X + 29, y + 6, q.front + 7, 'waxed_copper_block')
    # Racks along the left, with their little lights.
    for z in range(z0 + 9, z1 - 3):
        for j in range(9):
            post = (z - z0) % 5 == 4
            k.set(x0, y + j, z, PLATE)
            k.set(x0 + 1, y + j, z, PLATE if post or j in (0, 8) else (INK, LINE, 'gray_concrete', INK, AMBER, 'gray_concrete', INK, 'gray_concrete')[(z * 5 + j * 3) % 8])
    for z in range(z0 + 11, z1 - 3, 5):
        for i, tint in enumerate(('orange_concrete', 'light_blue_concrete', 'yellow_concrete')):
            k.fill(x0 + 1, y + 9, z + i, x0 + 1, f - 1, z + i, tint)
    # The stair.
    k.fill(x1 - 1, f, z0 + 12, x1, f, z1 - 6, 'air')
    k.flight(x1 - 1, y, z1 - 5, 'north', f - y + 1, 2, 'light_gray_concrete_stairs', None, None, 5)
    top = z1 - 5 - (f - y + 1)
    k.fill(x1 - 1, f, top - 1, x1, f, top, SLAB)
    k.fill(x1 - 2, f + 1, top + 1, x1 - 2, f + 1, z1 - 5, 'iron_bars')
    # The one big thing in here that hums.
    cx, cz = X + 25, z0 + 13
    P = s.space(cx - 5, y, cz - 5, cx + 5, f, cz + 5)
    s.put(k, P, s.drum(P, (cx, y, cz), (cx, f - 1, cz), 3.2, 3.2), lambda a, b, d: 'waxed_copper_block' if b % 2 else 'waxed_cut_copper')
    s.put(k, P, s.join(s.drum(P, (cx, y - 0.5, cz), (cx, y + 1.4, cz), 4.4, 4.4), s.drum(P, (cx, f - 2.4, cz), (cx, f - 0.6, cz), 4.4, 4.4)), SHEATH)
    for a, b in ((-4, 0), (4, 0), (0, -4), (0, 4)):
        k.fill(cx + a, y + 2, cz + b, cx + a, f - 3, cz + b, LINE if a else PLATE)
    # At the back the fuses, behind a wall of their own.
    zw = z0 + 6
    k.fill(x0, y, zw, x1, f - 1, zw, PLATE)
    k.fill(x0 + 7, y, zw, x0 + 8, y + 2, zw, 'air')
    for x in range(x0, x1 + 1):
        for j in range(8):
            k.set(x, y + j, z0, PLATE if x % 3 == 0 or j % 3 == 0 else ('orange_concrete', INK, 'light_gray_concrete', INK)[(x + j) % 4])
    k.loot(x0 + 3, y, z0 + 1, 'south', 'bottom_control_desk', 'chest')
    k.desk(x1 - 2, y, z0 + 1, 'north', 4, 'birch', (LAMP, 'white_carpet', 'light_gray_carpet'))
    k.crates(x0, y, z0 + 3, 4, spread=1)
    k.set(x0 + 9, f - 1, z0 + 3, HANG).set(x0 + 8, f - 1, zw + 14, HANG).set(x0 + 8, f - 1, zw + 22, HANG)
    k.stand(x0 + 5, y, z1 - 2, 200, 'as_specified')


def d_under(k, X, S, q):
    """Between the pedestals, where the feet would go: a street of huts, a table and the lead."""
    y, f, zp = q.y0, q.y(q.front) - q.brow + 1, q.zb + round(q.d * 0.2)
    for x in range(X - 15, X + 16):
        for z in range(zp + 2, q.front + 1):
            k.set(x, y - 1, z, 'light_gray_concrete' if (x // 4 + z // 4) % 2 else SLAB)
    # The way through at the back.
    k.fill(X - 1, y, zp, X + 1, y + 3, zp + 1, 'air').fill(X - 2, y + 4, zp + 2, X + 2, y + 4, zp + 2, SHEATH)
    k.fill(X - 1, y - 1, q.zb, X + 1, y - 1, zp + 1, PLATE)
    for z in range(zp + 6, q.front, 9):
        for x in (X - 4, X + 5):
            k.fill(x, f - 4, z, x, f - 1, z, CHAIN).set(x, f - 5, z, HANG)
    # Three huts against the left side.
    for i, (z, d, h, tint) in enumerate(((zp + 4, 7, 4, 'birch_planks'), (zp + 12, 6, 6, 'cc:formwork'), (zp + 19, 8, 4, 'birch_planks'))):
        x0, x1, z1 = X - 15, X - 9, z + d - 1
        k.fill(x0, y, z, x1, y + h - 1, z1, tint).fill(x0, y, z + 1, x1 - 1, y + h - 1, z1 - 1, 'air')
        for zz in (z, z1):
            k.fill(x1, y, zz, x1, y + h - 1, zz, 'stripped_birch_log[axis=y]')
        for a in range(4):
            k.fill(x0, y + h + a, z - 1 + a, x1 + 1, y + h + a, z - 1 + a, 'light_gray_concrete_stairs[facing=south]') if z - 1 + a <= z1 + 1 - a else None
            k.fill(x0, y + h + a, z1 + 1 - a, x1 + 1, y + h + a, z1 + 1 - a, 'light_gray_concrete_stairs[facing=north]') if z - 1 + a < z1 + 1 - a else None
            if z + a < z1 - a:
                k.fill(x1, y + h + a, z + a, x1, y + h + a, z1 - a, tint)
        k.fill(x1, y, z + 2, x1, y + 1, z + 2, 'air')
        k.set(x1, y + 1, z1 - 2, 'light_blue_stained_glass').set(x1 + 1, y + h - 1, z - 1, HANG) if h < 6 else k.fill(x1, y + 3, z + 2, x1, y + 4, z + 3, 'light_blue_stained_glass')
        k.set(x0 + 2, y + h - 1, z + 2, HANG) if k.get(x0 + 2, y + h, z + 2) else None
        k.bed(x0 + 1, y, z1 - 1, 'west', ('cyan', 'light_gray', 'yellow')[i])
        k.set(x0, y, z + 1, 'barrel[facing=up]').set(x0, y + 1, z + 1, LAMP)
        k.set(x0 + 3, y, z1 - 1, 'birch_stairs[facing=north]')
    # The kitchen on the right, and one table for everybody.
    x = X + 15
    k.stove(x, y, zp + 5, 'west', f - y - 1).stove(x, y, zp + 7, 'west', 0).set(x, y, zp + 6, 'cauldron').set(x, y, zp + 8, 'smooth_stone').set(x, y, zp + 9, 'barrel[facing=up]').set(x, y + 1, zp + 9, 'cake')
    k.shelves(x, y, zp + 17, 'west', 5, 4, 0.4)
    k.crates(x - 3, y, zp + 20, 8, spread=3)
    for z in range(zp + 6, zp + 18):
        k.set(X + 8, y, z, 'birch_fence').set(X + 8, y + 1, z, 'birch_pressure_plate' if z % 4 else LAMP)
        if z % 2 == 0:
            k.set(X + 7, y, z, 'birch_stairs[facing=west]').set(X + 9, y, z, 'birch_stairs[facing=east]')
    # A lead with six sockets. Its plug is in the sixth, and it works.
    z = zp + 3
    k.fill(X + 3, y, z, X + 14, y + 1, z + 1, WHITE).fill(X + 3, y, z + 1, X + 14, y, z + 1, 'light_gray_concrete')
    for i in range(6):
        k.set(X + 4 + i * 2, y + 1, z + 1, INK if i else 'red_concrete')
    k.fill(X + 14, y + 2, z, X + 14, y + 3, z, SHEATH).set(X + 14, y + 2, z + 1, SHEATH)
    s.thread(k, [(X + 14, y + 4, z), (X + 12, y + 6, z), (X + 6, y + 6, z), (X + 2, y + 4, z), (X + 2, y + 1, z)], INK)
    k.note(X + 6, y, zp + 19, 'Under The Desk', 'The lead is plugged into itself. It has been on since 06:00. Nobody is to touch it until we know what it is on for.',
           'Dinner is when the lamp over the table swings. That means somebody has sat down up there.', facing='south')


# what stands on it and beside it

def d_chair(k, cx, y0, cz, u, turn, cloth='cyan_wool'):
    """A chair on five wheels, as it was left when somebody got up. turn is where its front looks, 0 is east."""
    r = int(u * 1.1) + 3
    P = s.space(cx - r, y0, cz - r, cx + r, y0 + int(u * 2.9) + 2, cz + r)
    a = math.radians(turn)
    fore = (P[0] - cx) * math.cos(a) + (P[2] - cz) * math.sin(a)
    side = -(P[0] - cx) * math.sin(a) + (P[2] - cz) * math.cos(a)
    Q = [fore, P[1], side]
    m = lambda v: max(0.6, v * u)
    for i in range(5):
        b = a + math.pi + i * TAU / 5
        foot = cx + 0.86 * u * math.cos(b), y0 + 0.16 * u, cz + 0.86 * u * math.sin(b)
        s.put(k, P, s.limb(P, (cx, y0 + 0.30 * u, cz), foot, m(0.10), m(0.07)), SHEATH)
        s.put(k, P, s.ball(P, (foot[0], y0 - 0.5 + 0.12 * u, foot[2]), m(0.13)), INK)
    s.put(k, P, s.drum(P, (cx, y0 - 0.5, cz), (cx, y0 + 0.86 * u, cz), m(0.11), m(0.11)), PLATE)
    seat = y0 + 0.95 * u
    s.put(k, P, s.box(Q, (0, seat, 0), (0.60 * u, m(0.11), 0.62 * u), 0.10 * u), cloth)
    s.put(k, P, s.box(Q, (0, seat - 0.15 * u, 0), (0.36 * u, m(0.05), 0.36 * u)), SHEATH, soft=True)
    s.put(k, P, s.box(Q, (-0.66 * u, seat - 0.12 * u, 0), (0.24 * u, m(0.06), m(0.12))), SHEATH, soft=True)
    # The back leans a little.
    lean = [fore + (P[1] - seat) * 0.10, P[1], side]
    s.put(k, P, s.box(lean, (-0.66 * u, seat + 0.98 * u, 0), (m(0.09), 0.62 * u, 0.56 * u), 0.08 * u), lambda x, y, z: 'cyan_terracotta' if int((y - seat) / max(2.0, u * 0.24)) % 2 and u > 5 else cloth)
    s.put(k, P, s.box(lean, (-0.80 * u, seat + 0.36 * u, 0), (m(0.05), 0.64 * u, m(0.10))), SHEATH)
    for w in (-1, 1):
        s.put(k, P, s.box(Q, (0.02 * u, seat + 0.48 * u, w * 0.66 * u), (0.36 * u, m(0.05), m(0.07))), SHEATH)
        s.put(k, P, s.box(Q, (-0.12 * u, seat + 0.20 * u, w * 0.64 * u), (max(0.6, 0.05 * u), 0.30 * u, max(0.6, 0.06 * u))), SHEATH)
    return int(math.floor(seat + 0.11 * u))


def d_lamp(k, foot, elbow, neck, aim, r, tint='waxed_copper_block'):
    """A lamp with two arms. aim is the middle of its mouth."""
    lo = [int(min(p[i] for p in (foot, elbow, neck, aim)) - r - 3) for i in range(3)]
    hi = [int(max(p[i] for p in (foot, elbow, neck, aim)) + r + 3) for i in range(3)]
    P = s.space(max(0, lo[0]), max(0, lo[1]), max(0, lo[2]), hi[0], hi[1], hi[2])
    s.put(k, P, s.drum(P, (foot[0], foot[1] - 0.5, foot[2]), (foot[0], foot[1] + 0.12 * r + 0.6, foot[2]), 0.72 * r, 0.6 * r), tint)
    t = max(0.6, 0.15 * r)
    s.put(k, P, s.join(s.limb(P, foot, elbow, t), s.limb(P, elbow, neck, t)), PLATE)
    s.put(k, P, s.join(s.ball(P, elbow, t * 1.7), s.ball(P, neck, t * 1.7)), SHEATH)
    way = np.array(aim, float) - np.array(neck, float)
    long = float(np.linalg.norm(way))
    way /= long
    on = sum((P[i] - neck[i]) * way[i] for i in range(3))
    off = np.sqrt(np.maximum(sum((P[i] - neck[i]) ** 2 for i in range(3)) - on * on, 0))
    wide = 0.26 * r + np.clip(on / long, 0, 1) * 0.74 * r
    shade = np.maximum(np.maximum(off - wide, -on), on - long)
    hollow = np.maximum(np.maximum(off - wide + max(1.0, 0.17 * r), -on + 0.25 * long), on - long - 1)
    s.put(k, P, np.maximum(shade, -hollow), tint)
    s.put(k, P, s.ball(P, tuple(np.array(neck) + way * long * 0.62), 0.34 * r), LINE)


def d_things(k, X, S, desks):
    q, h = desks[0], desks[1]
    y = q.top + 1
    seat = d_chair(k, X - 51, q.y0, 42, 14.0, -35)
    d_chair(k, X - 25, h.y0, 20, 7.0, -30)
    d_chair(k, X - 14, desks[2].y0, 19, 3.5, 0)
    k.set(X - 7, desks[3].y0, 17, 'birch_fence').fill(X - 7, desks[3].y0 + 1, 17, X - 7, desks[3].y0 + 1, 18, 'cyan_wool').set(X - 7, desks[3].y0 + 2, 17, 'cyan_wool').set(X - 7, desks[3].y0, 18, 'birch_fence')
    # On the first chair stands a chair. Somebody has the watch.
    cx, cz = X - 51, 42
    k.set(cx + 1, seat + 1, cz - 1, 'warped_stairs[facing=west]').set(cx + 1, seat + 1, cz + 1, 'barrel[facing=up]').set(cx + 1, seat + 2, cz + 1, LAMP).rug(cx - 1, cz - 3, cx + 3, cz + 3, seat + 1, 'light_gray', 'white')
    k.note(cx + 2, seat + 1, cz - 3, 'The Chair', 'Kept warm by order. Whoever gets up is to be replaced before he has finished getting up.', 'I got up at 06:00. I have not finished.', facing='south')
    k.crates(cx - 4, seat + 1, cz + 2, 3, spread=1)
    # Up inside the leg, round the wheels.
    lx = cx + 2
    for yy in range(q.y0, seat + 1):
        k.set(lx, yy, cz, 'ladder[facing=east]')
        if k.empty(cx + 1, yy, cz):
            k.set(cx + 1, yy, cz, PLATE)
        for a in (1, 2):
            if yy < q.y0 + 3 and not k.empty(lx + a, yy, cz):
                k.set(lx + a, yy, cz, 'air')
    k.fill(lx, seat + 1, cz, lx, seat + 3, cz, 'air')
    # The lamp, and the same lamp.
    d_lamp(k, (X + 30, y, 27), (X + 36, y + 21, 22), (X + 26, y + 33, 17), (X + 18.5, y + 26.5, 19.5), 6.6)
    d_lamp(k, (X + 16, h.top + 1, 22), (X + 17, h.top + 10, 19), (X + 11, h.top + 15, 18), (X + 7, h.top + 11, 18.5), 3.6)
    z = desks[2]
    k.set(X + 8, z.top + 1, 19, 'waxed_cut_copper').fill(X + 8, z.top + 2, 19, X + 8, z.top + 5, 19, 'iron_bars').fill(X + 6, z.top + 5, 19, X + 7, z.top + 5, 19, 'iron_bars').set(X + 6, z.top + 4, 19, HANG)
    # Tea. There is a tank of it.
    mx, mz = X - 32, 26
    P = s.space(mx - 5, y, mz - 6, mx + 5, y + 9, mz + 6)
    d = np.hypot(P[0] - mx, P[2] - mz)
    s.put(k, P, s.both(d - 3.7, P[1] - y - 7.4), lambda a, b, e: TEAL if b == y + 5 else WHITE)
    s.put(k, P, s.both(s.hoop(P, (mx, y + 4, mz + 4.2), (1, 0, 0), 2.2, 0.6), 3.6 - d), WHITE, soft=True)
    for a in range(mx - 3, mx + 4):
        for b in range(mz - 3, mz + 4):
            if math.hypot(a - mx, b - mz) < 2.7:
                k.set(a, y, b, 'brown_concrete').fill(a, y + 1, b, a, y + 7, b, 'water')
    k.ladder(mx + 4, mz, y, y + 7, 'east', WHITE)
    k.fill(mx + 3, y, mz, mx + 3, y + 7, mz, WHITE)
    m2 = h.top + 1
    k.fill(X - 17, m2, 14, X - 15, m2 + 2, 16, WHITE).set(X - 16, m2 + 2, 15, 'brown_concrete').set(X - 14, m2 + 1, 15, WHITE)
    # Forms on the flat, and a stamp on one of them.
    for x0, z0, w, d in ((X + 20, 12, 11, 4), (X - 30, 12, 6, 3)):
        for a in range(w):
            for b in range(d):
                k.soft(x0 + a, y, z0 + b, 'light_gray_carpet' if b % 2 else 'white_carpet')
    # The basket, and what missed it.
    bx, bz, y = X + 26, 66, S + 1
    for a in range(0, 720):
        t = math.radians(a / 2)
        for j in range(15):
            r = 7.0 + j * 0.1
            x, z = round(bx + r * math.cos(t)), round(bz + r * math.sin(t))
            n = int(a / 2 / 360 * 44)
            if j in (0, 13, 14):
                k.set(x, y + j, z, SHEATH)
            elif (n + j) % 4 == 0 or (n - j) % 4 == 0:
                k.set(x, y + j, z, PLATE)
    for x in range(bx - 8, bx + 9):
        for z in range(bz - 8, bz + 9):
            if math.hypot(x - bx, z - bz) < 7:
                k.set(x, S, z, SHEATH)
    balls = ((bx - 3.0, y + 8, bz - 2.6, 3.0), (bx + 3.2, y + 8.6, bz - 1.4, 3.1), (bx - 0.4, y + 9, bz + 3.4, 3.2), (bx + 0.4, y + 12.4, bz - 0.4, 3.1), (bx - 4.6, y + 4.4, bz + 1.6, 1.9), (bx + 4.4, y + 3.6, bz + 2.6, 2.1),
             (bx - 15, y + 1.9, bz + 3, 2.6), (bx - 9, y + 1.7, bz + 13, 2.4), (bx + 3.0, y + 1.9, bz + 11, 2.6), (bx - 17.5, y + 1.0, bz - 5, 1.7))
    for i, (x, yy, z, r) in enumerate(balls):
        P = s.space(int(x - r) - 2, y, int(z - r) - 2, int(x + r) + 3, int(yy + r) + 2, int(z + r) + 3)
        P = [P[0], P[1], P[2]]
        lump = s.noise(P, 2.6, 3.0 + i) * 0.9
        s.put(k, P, s.ball(P, (x, yy, z), r) + lump, lambda a, b, e: 'light_gray_concrete' if (a * 5 + b * 3 + e * 7) % 6 == 0 else SHEET)
    # Somebody has made himself a hole at the bottom of it.
    k.fill(bx - 8, y, bz - 1, bx - 6, y + 2, bz, 'air')
    for x in range(bx - 5, bx + 6):
        for z in range(bz - 5, bz + 6):
            if math.hypot(x - bx, z - bz) < 5.6:
                k.fill(x, y, z, x, y + 2, z, 'air')
    k.loot(bx + 4, y, bz, 'west', 'bottom_control_desk', 'barrel')
    k.bed(bx + 1, y, bz + 4, 'east', 'white').set(bx, y, bz + 4, 'white_wool').set(bx + 3, y, bz - 3, 'barrel[facing=up]').set(bx + 3, y + 1, bz - 3, 'candle[candles=3,lit=true]').set(bx + 4, y, bz - 2, 'white_wool')
    k.note(bx - 1, y, bz + 3, 'Thrown Away', '1 Coolant. 2 Pressure. 3 Spin. 4 Ignite. 5 Load. 6 Open the door. 7', 'All of them stop there. There are four hundred in here. I have read them so that nobody else has to.', facing='south')


def d_climb(k, X, desks):
    """From one desk to the next over the handbooks."""
    covers = (TEAL, 'red_terracotta', 'yellow_terracotta', 'light_blue_terracotta', TEAL)

    def books(x0, x1, z0, z1, y, n):
        for i in range(n):
            tint = covers[i // 3 % 5]
            for x in range(x0, x1 + 1):
                for z in range(z0 + (i // 3) % 2, z1 + 1):
                    k.soft(x, y + i, z, tint if i % 3 == 0 or n < 7 and i % 3 == 2 else SHEET)
    a, b = desks[0], desks[1]
    # Twelve steps to the second desk.
    x, z = b.half + X + 2, 29
    books(X + b.half + 1, x + 3, z - 12, z - 8, b.y0, 12)
    k.flight(x, b.y0, z, 'north', 12, 3, 'birch_stairs', None, None, 5)
    for i in range(12):
        for w in range(3):
            for yy in range(b.y0, b.y0 + i):
                k.set(x + w, yy, z - i, covers[(yy - b.y0) // 3 % 5] if (yy - b.y0) % 3 == 0 else SHEET)
    k.fill(X + b.half + 1, b.top, z - 12, x + 2, b.top, z - 11, TEAL)
    k.fill(X + b.half - 1, b.top + 1, z - 13, x + 3, b.top + 4, z - 10, 'air')
    # Six to the third, three to the fourth.
    c = desks[2]
    x, z = X + c.half + 1, 23
    k.flight(x, c.y0, z, 'north', 6, 2, 'birch_stairs', None, None, 4)
    for i in range(6):
        for w in range(2):
            for yy in range(c.y0, c.y0 + i):
                k.set(x + w, yy, z - i, covers[1 + (yy - c.y0) // 3] if (yy - c.y0) % 3 == 0 else SHEET)
    k.fill(x, c.top, z - 7, x + 1, c.top, z - 6, 'red_terracotta')
    k.fill(x, c.y0, z - 7, x + 1, c.top - 1, z - 6, SHEET)
    k.fill(x - 1, c.top + 1, z - 7, x + 1, c.top + 3, z - 5, 'air')
    e = desks[3]
    x, z = X + e.half + 1, 20
    k.flight(x, e.y0, z, 'north', 3, 1, 'birch_stairs', 'cc:blank_paper', None, 4)
    k.fill(x, e.top, z - 3, x, e.top, z - 3, TEAL).fill(x, e.y0, z - 3, x, e.top - 1, z - 3, SHEET)


def d_last(k, X, desks):
    """The fifth desk. It is the right size, and it is where the log is kept."""
    q = desks[4]
    y, z = q.y0, q.zb
    for i, x in enumerate(range(X - 2, X + 3)):
        k.set(x, y, z, SHEATH).set(x, y, z + 1, 'smooth_quartz_stairs[facing=south,half=top]' if i in (0, 4) else 'smooth_quartz_slab[type=top]')
    k.set(X - 1, y + 1, z, LINE).set(X, y + 1, z, LINE).set(X + 1, y + 1, z, LINE)
    k.set(X - 2, y + 1, z + 1, 'stone_button[face=floor,facing=north]').set(X - 1, y + 1, z + 1, 'lever[face=floor,facing=north,powered=true]').set(X, y + 1, z + 1, 'white_carpet').set(X + 1, y + 1, z + 1, 'lime_carpet').set(X + 2, y + 1, z + 1, LAMP)
    k.set(X, y, z + 2, 'warped_stairs[facing=south]')
    k.note(X + 2, y, z + 2, 'Desk Log', 'Start-up ran at 06:00. Start-up ran at 06:00. I was there. I was also there. Please do not lean on the big green one.',
           'The desk was made for one person. It has grown. We have not. We have checked.', 'There is a desk on this desk. It is very small. The light is on.', facing='south')
    k.loot(X - 3, y, z + 2, 'south', 'bottom_control_desk', 'chest').zone('post', X - 1, y, z + 3, X - 1, y, z + 3)


def d_floor(k, X, S, q):
    """The leads down the back and the ground."""
    for i, (x, tint) in enumerate(((X - 28, 'orange_concrete'), (X - 26, INK), (X - 24, 'light_blue_concrete'), (X - 3, 'yellow_concrete'), (X + 3, WHITE), (X + 22, 'light_blue_concrete'), (X + 24, INK), (X + 27, 'orange_concrete'))):
        y = q.top + 6 + i % 3
        pts = [(x, y, q.zb), (x, y - 1, q.zb - 1), (x + (i % 3) - 1, q.top - 6, q.zb - 1), (x + (i % 2), S + 4, q.zb - 1), (x + (i % 2), S + 1, q.zb - 2), (x + (i % 5) - 2, S + 1, q.zb - 5)]
        for p, r in zip(pts, pts[1:]):
            n = int(max(abs(p[j] - r[j]) for j in range(3)) * 2) + 1
            for m in range(n + 1):
                a = [round(p[j] + (r[j] - p[j]) * m / n) for j in range(3)]
                if a[2] < q.zb:
                    k.set(a[0], a[1], a[2], tint)
                    k.set(a[0] + 1, a[1], a[2], tint)
    # A drum of cable that nobody has asked for.
    cx, cy, cz = X - 20, S + 6.5, 73
    P = s.space(cx - 6, S + 1, cz - 8, cx + 6, S + 14, cz + 8)
    d = np.hypot(P[1] - cy, P[2] - cz)
    s.put(k, P, np.maximum(d - 4.3, np.abs(P[0] - cx) - 3.5), lambda x, y, z: 'orange_concrete' if x % 2 else 'orange_terracotta')
    for side in (-4, 4):
        s.put(k, P, np.maximum(d - 6.0, np.abs(P[0] - cx - side) - 0.5), lambda x, y, z: SHEATH if math.hypot(y - cy, z - cz) < 1.3 or math.hypot(y - cy, z - cz) > 5.2 else 'birch_planks')
    s.thread(k, [(cx, S + 1, cz + 5), (cx + 3, S + 1, cz + 7), (cx + 9, S + 1, cz + 5), (cx + 13, S + 1, cz)], 'orange_concrete')
    k.yard(X, 38, 36, 3.6, {'cc:sigma_slab': 6, 'cc:formwork': 2, 'cc:gantry_plate': 1}, 0.9)
    k.yard(X - 44, 44, 19, 2.6, {'cc:sigma_slab': 6, 'cc:formwork': 2, 'cc:gantry_plate': 1}, 2.2)
    k.yard(X + 22, 62, 17, 2.6, {'cc:sigma_slab': 6, 'cc:formwork': 2, 'cc:gantry_plate': 1}, 3.1)
    k.yard(X - 12, 66, 17, 2.6, {'cc:sigma_slab': 6, 'cc:formwork': 2, 'cc:gantry_plate': 1}, 4.4)
    k.path([(X, 85), (X, 60), (X, 44)], 7, {'cc:gantry_plate': 3, 'cc:formwork': 2}, S)
    for x, z in ((X - 6, 62), (X + 7, 62), (X - 6, 78), (X + 7, 78)):
        k.lamp(x, S + 1, z, 5, 'iron_bars', None, LAMP, PLATE)


# the Start-Up Hall

# One stone from every copy, from the first one down to this one's neighbour. The door is made of them.
SCRAPS = ('mown_turf', 'chart_stone', 'twicebark', 'riserstone', 'brine_crust', 'leafmould', 'wattle_daub', 'lint', 'blank_paper', 'dune_glass', 'pleura', 'celadon_glaze', 'wrack_stone', 'lode_rock', 'shred_drift',
          'old_bone', 'cliffrock', 'scald_ice', 'canvas_red', 'bolt_glass', 'silver_floor', 'crayon_turf', 'rust_scale', 'ghost_print', 'moon_rind', 'ash_drift', 'scan_block', 'lilac_stone', 'seam_gneiss',
          'sill_stone', 'leftover_turf')
# Where the steps stand, in degrees from the north, and the colour of the line each one sends to the middle.
STEPS = ((62, 'light_blue_concrete'), (95, 'orange_concrete'), (127, 'yellow_concrete'), (-62, 'red_concrete'), (-95, 'black_concrete'))
DOOR = 95, 33, 28.0, 4.5  # the middle of the great door in z and y, how wide the ring is and how thick


def bearing(C, a, r):
    """A point r from the middle, a degrees from the north by way of the east."""
    return C + r * math.sin(math.radians(a)), C - r * math.cos(math.radians(a))


def startup_hall(c):
    k = Site(c.build('bottom_start_up_hall', (107, 78, 110), 'the start-up hall: the sheet has six steps and every step is a machine as high as a tower, set round the floor in the order they are run. The sixth is the door, a ring made of one '
                     'stone from every copy there is. It is open and it is lit, and there is nothing behind it. The place for the seventh step has been cleared and nobody has been told what goes there'), 14)
    C, S, F = 53, 14, 6
    h_ground(k, C, S, F)
    h_door(k, C, S, F)
    h_desks(k, C, S, F)
    h_ways(k, C, S, F)
    h_coolant(k, C, S, F)
    h_pressure(k, C, S, F)
    h_spin(k, C, S, F)
    h_ignite(k, C, S, F)
    h_load(k, C, S, F)
    h_seventh(k, C, S, F)
    h_numbers(k, C, S, F)
    h_booth(k, C, S, F)
    h_crown(k, C, S, F)
    k.lair((C, F + 2, C), (C, F + 1, C + 29))
    k.settle()


def h_ground(k, C, S, F):
    """The floor, the wall round it and the terrace the steps stand on."""
    for x in range(0, 107):
        for z in range(0, 110):
            dx, dz = x - C, z - C
            r, a = math.hypot(dx, dz), math.degrees(math.atan2(dx, -dz))
            fore = dz > 0 and abs(dx) <= 27 and r > 36.4 and z < 90
            if r <= 36.4 or fore:
                k.fill(x, F - 3, z, x, F - 1, z, SLAB)
                k.set(x, F, z, h_floor(dx, dz, r, a))
                k.fill(x, F + 1, z, x, S + 3, z, 'air')
                continue
            edge = 52.6 + 1.2 * math.sin(math.radians(a * 7)) + 0.8 * math.sin(math.radians(a * 11 + 40))
            if z >= 90 and abs(dx) <= 38 and z <= 101 or r > edge:
                continue
            north = abs(a) <= 44
            if north:
                top = F + 2 if r <= 41 else F + 5 if r <= 45 else S
                k.fill(x, F - 3, z, x, top - 1, z, SLAB)
                k.set(x, top, z, PLATE if (int(a / 4) + int(r / 2)) % 5 == 0 else FORM)
                k.fill(x, top + 1, z, x, S + 3, z, 'air')
                if r <= 37.4 or 41 < r <= 42 or 45 < r <= 46:
                    # The fronts of the steps they sit on.
                    low = {0: F, 1: F + 2, 2: F + 5}[0 if r < 40 else 1 if r < 44 else 2]
                    for y in range(low + 1, top + 1):
                        k.set(x, y, z, LINE if y == top - 1 and r < 40 else SHEATH if y == low + 1 else PLATE)
                continue
            k.fill(x, F - 3, z, x, S - 1, z, SLAB)
            line = next((tint for at, tint in STEPS if abs(r * math.sin(math.radians(a - at))) <= 1.2 and abs(a - at) < 60), None)
            if r <= 38.4:
                for y in range(F + 1, S + 1):
                    rib = int((a + 180) * 0.65) % 6 == 0
                    k.set(x, y, z, line if line else SHEATH if y == F + 1 else hazard(int((a + 180) * 1.3), 0, 0, 2) if y == S else LINE if y == S - 2 else PLATE if rib or y == S - 1 else FORM)
            else:
                k.set(x, S, z, line if line and r < 44 else PLATE if (int(a / 5) + int(r / 3)) % 6 == 0 else FORM if (int(a / 7) * 3 + int(r / 4)) % 5 == 0 else SLAB)
            if r <= 38.0 and not line:
                k.set(x, S + 1, z, 'iron_bars')
    # The machine's own step.
    for x in range(C - 6, C + 7):
        for z in range(C - 6, C + 7):
            r = math.hypot(x - C, z - C)
            if r < 5.6:
                k.set(x, F + 1, z, 'smooth_stone_slab' if r > 4.6 else LINE if 3.6 < r <= 4.6 else PLATE)


def h_floor(dx, dz, r, a):
    """The floor is the plan: a line from every step to the machine, and a lit one from the machine to the door."""
    if r < 6.4:
        return SHEATH
    if abs(dx) <= 1 and dz > 0:
        return LINE if dx == 0 else TEAL
    if r < 36.4:
        for at, tint in STEPS:
            off = abs(r * math.sin(math.radians(a - at)))
            if off <= 1.2 and abs(a - at) < 60:
                return tint
            if off <= 2.1 and abs(a - at) < 60 and r > 7.5:
                return WHITE
        if abs(r - 34) < 0.55:
            return WHITE
        if abs(r - 20) < 1.05 or abs(r - 9) < 0.6:
            return PLATE
    return FORM if 25 < r < 33.4 and int((a + 180) / 9) % 2 == 0 or r >= 36.4 and (int(dx + 60) // 5 + int(dz) // 5) % 3 == 0 else SLAB


# the sixth step

def h_door(k, C, S, F):
    """A ring as high as a tower. One can walk through it and one can walk round inside it."""
    zc, cy, R, t = DOOR
    turn, inner = 360 / len(SCRAPS), t - 1.7
    for x in range(C - 39, C + 40):
        for z in range(zc - 6, zc + 7):
            for y in range(0, cy + 36):
                dx, dy, dz = x - C, y - cy, z - zc
                rho = math.hypot(dx, dy)
                if abs(rho - R) > 6.2:
                    continue
                d = math.hypot(rho - R, dz)
                a = math.degrees(math.atan2(dx, -dy)) % 360
                part = a / turn
                near = min(part % 1, 1 - part % 1) * turn * math.pi / 180 * R
                collar = near < 0.75
                if d > (t + 0.75 if collar else t) + 0.2:
                    continue
                if d < inner:
                    k.set(x, y, z, 'air')
                    continue
                if rho < R - 3.2 and abs(dz) < 1.6 and d > t - 1.3:
                    k.set(x, y, z, LINE if abs(dz) < 0.6 else TEAL)
                else:
                    k.set(x, y, z, PLATE if collar else 'cc:' + SCRAPS[int(part) % len(SCRAPS)])
    # What it lies in: concrete under it, and a block at either side that holds it.
    for x in range(C - 38, C + 39):
        dx = abs(x - C)
        under = cy - math.sqrt(max(0.0, (R + t) ** 2 - dx * dx)) if dx < R + t else 99
        for z in range(zc - 5, zc + 7):
            hold = 25 <= dx <= 38
            for y in range(1, 41):
                if hold:
                    wide = 38.4 - max(0, y - S) * 0.20
                    thick = 6.4 - max(0, y - S) * 0.085
                    if dx > wide or abs(z - zc) > thick:
                        continue
                elif y > min(under + 1, F if z < zc - 4 else 99) or abs(z - zc) > 5.3:
                    continue
                if (x, y, z) in k.b.grid or math.hypot(x - C, y - cy) < R - t - 0.4:
                    continue
                skin = hold and (dx > wide - 1.2 or abs(z - zc) > thick - 1.2 or y == 40)
                k.set(x, y, z, SHEATH if y <= S + 1 else hazard(z, y, 0, 2) if skin and 36 <= y <= 38 else PLATE if skin and (dx in (29, 35) or y % 9 == 4) else FORM)
    # The hole in it goes down as far as it does.
    for x in range(C - 27, C + 28):
        for z in range(90, 102):
            for y in range(1, S + 4):
                if (x, y, z) not in k.b.grid and math.hypot(x - C, y - cy) < R:
                    k.set(x, y, z, 'air')
    # The way through: up from the floor, over the ring and down to where they were met.
    for x in range(C - 6, C + 7):
        dx = abs(x - C)
        for z in range(86, 106):
            y = min(F + 3, F + z - 85) if z < 90 else F + 3
            for yy in range(F - 3 if z < 90 or z > 100 else F, y + 1):
                if k.get(x, yy, z) in (None, 'air') or yy == y or z < 90:
                    k.set(x, yy, z, FORM)
            if dx == 6:
                k.set(x, y, z, hazard(z, 0, 0, 2))
                if z < 101 or z == 105:
                    k.set(x, y + 1, z, 'iron_bars' if z % 4 else PLATE)
                    if z % 4 == 0:
                        k.set(x, y + 2, z, LAMP)
            elif z < 89:
                k.set(x, y, z, 'light_gray_concrete_stairs[facing=south]')
            else:
                k.set(x, y, z, LINE if dx == 0 else TEAL if dx == 1 else PLATE if (z + dx) % 5 == 0 else 'light_gray_concrete')
            for yy in range(y + 1, S + 4):
                if dx < 6 and yy < y + 6 or (x, yy, z) not in k.b.grid:
                    k.set(x, yy, z, 'air')
    # Arrivals.
    y = F + 3
    for x in range(C - 22, C + 23):
        for z in range(101, 110):
            dx = abs(x - C)
            if z > 105 and dx > 5:
                continue
            if z == 105 and dx > 5 or dx == 22:
                k.fill(x, y - 2, z, x, S, z, FORM if x % 6 else PLATE).set(x, S + 1, z, 'iron_bars')
                continue
            if z >= 105:
                n = z - 105
                k.fill(x, y - 2, z, x, y + n, z, FORM)
                k.set(x, y + n + 1, z, 'light_gray_concrete_stairs[facing=south]' if dx < 5 else FORM)
                k.fill(x, y + n + 2, z, x, S + 4, z, 'air')
                if dx == 5:
                    k.fill(x, y + n + 2, z, x, S, z, FORM).set(x, S + 1, z, 'iron_bars')
                continue
            k.fill(x, y - 3, z, x, y - 1, z, SLAB)
            if dx > 6:
                k.set(x, y, z, 'light_gray_concrete' if (x // 3 + z // 3) % 2 else SLAB)
                k.fill(x, y + 1, z, x, S + 4, z, 'air')
        for yy in range(y - 4, y + 1):
            if abs(x - C) < 22 and k.empty(x, yy, 100):
                k.set(x, yy, 100, FORM if yy < y else PLATE)
    f = y + 1
    k.desk(C - 14, f, 103, 'south', 5, 'dark_oak', (LAMP, 'white_carpet', 'light_gray_carpet', 'flower_pot', 'candle[candles=3,lit=true]'))
    k.bench(C + 12, f, 104, 'north', 7, 'birch_stairs')
    for i, x in enumerate(range(C + 9, C + 20, 2)):
        k.set(x, f, 101, 'birch_fence')
    k.note(C - 10, f, 102, 'Arrivals', 'Whoever comes out of the door is to sign here and be given tea. The book is clean. So are the cups.',
           'I have the night shift. I have asked what I should do if it is me.', facing='south')
    for x in (C - 20, C + 20):
        k.lamp(x, f, 103, 5, 'iron_bars', None, LAMP, PLATE)
    h_inside(k, C, S, F)


def h_inside(k, C, S, F):
    """The walk inside the ring, past every copy there is: up in an arc, up five ladders and over the top."""
    zc, cy, R, t = DOOR
    stair = 'light_gray_concrete_stairs'
    free_ = lambda x, y, z: k.b.grid.get((x, y, z)) == 'air'
    for side in (-1, 1):
        for top in (False, True):
            last = None
            for d in range(0, 21):
                x = C + side * d
                mid = cy + (1 if top else -1) * math.sqrt(R * R - d * d)
                f = round(mid - 2.3)
                for z in range(zc - 3, zc + 4):
                    for y in range(f - 5, f + 1):
                        if free_(x, y, z):
                            k.set(x, y, z, PLATE)
                    # Room for a head.
                    for y in range(f + 1, f + 4):
                        if abs(z - zc) < 2 and not free_(x, y, z) and k.get(x, y, z) not in (None,):
                            k.set(x, y, z, 'air')
                if last is not None and f != last:
                    up = f > last
                    at, y = (x, f) if up else (x - side, last)
                    way = ('east' if side > 0 else 'west') if up else ('west' if side > 0 else 'east')
                    for z in range(zc - 1, zc + 2):
                        k.set(at, y, z, '%s[facing=%s]' % (stair, way))
                last = f
                if d % 6 == 3:
                    k.set(x, f + 1, zc + (2 if (d // 6) % 2 else -2), LAMP) if free_(x, f + 1, zc + (2 if (d // 6) % 2 else -2)) else None
        # The ladders. Every landing is another copy.
        lands = (11, 18, 25, 32, 39, 46, 50)
        for y0, y1, lx in zip(lands, lands[1:], (21, 25, 27, 27, 26, 23)):
            x = C + side * lx
            for a in range(17, 32):
                for z in range(zc - 3, zc + 4):
                    if free_(C + side * a, y1, z):
                        k.set(C + side * a, y1, z, PLATE)
        for y0, y1, lx in zip(lands, lands[1:], (21, 25, 27, 27, 26, 23)):
            x = C + side * lx
            k.fill(x, y0 + 1, zc - 2, x, y1 + 2, zc - 1, 'air')
            k.set(x, y1, zc - 1, PLATE)
            for y in range(y0 + 1, y1 + 1):
                k.set(x, y, zc - 3, PLATE)
                k.set(x, y, zc - 2, 'ladder[facing=south]')
            k.set(x + side, y1 + 1, zc + 1, LAMP) if free_(x + side, y1 + 1, zc + 1) and not free_(x + side, y1, zc + 1) else None
        # In from the floor, at the height of the floor.
        x = C + side * 14
        for a in (-1, 0, 1):
            k.fill(x + a, F + 1, zc - 6, x + a, F + 3, zc - 2, 'air')
            for z in range(zc - 6, zc - 2):
                k.set(x + a, F, z, PLATE)
        k.fill(x - 2, F + 1, zc - 5, x - 2, F + 4, zc - 5, SHEATH).fill(x + 2, F + 1, zc - 5, x + 2, F + 4, zc - 5, SHEATH).fill(x - 1, F + 4, zc - 5, x + 1, F + 4, zc - 5, SHEATH)
        # Out half way up, on the block that holds it.
        for y in (41, 42, 43):
            for a in range(20, 36):
                if k.b.grid.get((C + side * a, y, zc)) is not None:
                    k.set(C + side * a, y, zc, 'air').set(C + side * a, y, zc + 1, 'air')
        k.fill(C + side * 24, 40, zc - 5, C + side * 33, 40, zc + 5, PLATE)
        k.set(C + side * 27, 40, zc - 2, 'ladder[facing=south]').set(C + side * 27, 40, zc - 3, PLATE).fill(C + side * 27, 41, zc - 2, C + side * 27, 43, zc - 2, 'air')
        for a in range(23, 34):
            for w in (-5, 5):
                if k.empty(C + side * a, 41, zc + w):
                    k.set(C + side * a, 41, zc + w, 'iron_bars')
        for w in range(-4, 5):
            if k.empty(C + side * 33, 41, zc + w):
                k.set(C + side * 33, 41, zc + w, 'iron_bars')
        k.set(C + side * 32, 41, zc - 3, 'birch_stairs[facing=%s]' % ('west' if side > 0 else 'east')).set(C + side * 32, 41, zc - 2, 'barrel[facing=up]').set(C + side * 32, 42, zc - 2, LAMP)


def h_crown(k, C, S, F):
    """On top of the ring."""
    zc, cy, R, t = DOOR
    top = cy + 33
    for x in range(C - 6, C + 7):
        for z in range(zc - 5, zc + 6):
            d = math.hypot(x - C, z - zc)
            if d < 5.6:
                k.set(x, top, z, SHEATH if d > 4.6 else PLATE)
                if d > 4.6:
                    k.set(x, top + 1, z, 'iron_bars')
    k.fill(C + 2, cy + 27, zc - 2, C + 2, top + 2, zc - 2, 'air')
    k.fill(C + 2, cy + 27, zc - 1, C + 2, cy + 29, zc - 1, 'air')
    f = max(y for y in range(cy + 20, cy + 28) if not k.empty(C + 2, y, zc))
    for y in range(f + 1, top + 1):
        k.set(C + 2, y, zc - 3, PLATE).set(C + 2, y, zc - 2, 'ladder[facing=south]')
    k.fill(C - 3, top + 1, zc, C - 3, top + 8, zc, PLATE).set(C - 3, top + 9, zc, LINE).set(C - 3, top + 10, zc, 'lightning_rod[facing=up]')
    k.loot(C - 1, top + 1, zc + 3, 'north', 'bottom_start_up_hall', 'chest')
    k.set(C + 1, top + 1, zc + 3, 'birch_stairs[facing=south]').set(C + 2, top + 1, zc + 3, 'barrel[facing=up]').set(C + 2, top + 2, zc + 3, LAMP)
    k.note(C - 3, top + 1, zc - 2, 'Top Of The Door', 'I walked round the inside of it. It took me past everywhere I have been. It is not a long walk.',
           'From up here everything is the right size.', facing='south')


# the desks

def h_desks(k, C, S, F):
    """Three rows of them, and every one looks at the machine. Nobody sits there. The lamps are on."""
    for x in range(C - 40, C + 41):
        for z in range(0, C):
            dx, dz = x - C, z - C
            r, a = math.hypot(dx, dz), math.degrees(math.atan2(dx, -dz))
            if abs(a) > 41 or abs(dx) <= 3:
                continue
            for r0, f in ((36.5, F + 2), (41.1, F + 5), (45.1, S)):
                n = int((a + 90) * r0 / 57.3)
                if r0 <= r < r0 + 1.05:
                    k.set(x, f + 1, z, WHITE if n % 7 else SHEATH)
                    m = n % 7
                    if m in (2, 3):
                        k.set(x, f + 2, z, INK if m == 2 else LINE)
                    elif m == 4:
                        k.set(x, f + 2, z, 'lever[face=floor,facing=north,powered=%s]' % ('true' if n % 2 else 'false'))
                    elif m == 5:
                        k.set(x, f + 2, z, 'white_carpet' if n % 3 else 'stone_button[face=floor,facing=north]')
                    elif m == 0:
                        k.set(x, f + 2, z, LAMP)
                elif r0 + 2.0 <= r < r0 + 3.0 and n % 7 == 3 and k.empty(x, f + 1, z) and k.empty(x - 1, f + 1, z):
                    k.set(x, f + 1, z, 'warped_stairs[facing=north]')
    # The steps down the middle, and the lit line beside them.
    for z0, y, n in ((C - 36, F + 1, 2), (C - 40, F + 3, 3), (C - 44, F + 6, 3)):
        k.flight(C - 2, y, z0, 'north', n, 5, 'light_gray_concrete_stairs', FORM, None, 5)
    for side in (-1, 1):
        for z in range(4, C - 35):
            x = C + side * 3
            y = max(v for v in range(F, S + 1) if not k.empty(x, v, z)) if any(not k.empty(x, v, z) for v in range(F, S + 1)) else None
            if y and k.get(x, y, z) not in ('iron_bars',):
                k.set(x, y, z, LINE if z % 4 else PLATE)
    k.stand(C - 9, S + 1, 5, 0, 'as_specified')


def h_ways(k, C, S, F):
    """The passage behind the wall, the doors into it, the stairs out of it and what is kept there."""
    for x in range(8, 99):
        for z in range(8, 99):
            dx, dz = x - C, z - C
            r, a = math.hypot(dx, dz), math.degrees(math.atan2(dx, -dz))
            if 38.4 < r <= 41.6 and abs(a) > 40 and not (dz > 0 and abs(dx) <= 27) and z < 89:
                k.fill(x, F + 1, z, x, F + 4, z, 'air')
                k.set(x, F, z, 'light_gray_concrete' if 39.4 < r <= 40.6 else SHEATH)
                k.set(x, F + 5, z, LINE if 39.6 < r <= 40.4 and int((a + 180) * 0.7) % 7 < 2 else FORM)
    # Through the wall to the floor, and straight on up to the terrace.
    for side in (-1, 1):
        for z in (44, 68):
            xs = sorted((C + side * 33, C + side * 42))
            k.fill(xs[0], F + 1, z - 1, xs[1], F + 3, z + 1, 'air')
            k.fill(C + side * 36, F + 4, z - 2, C + side * 37, F + 4, z + 2, SHEATH)
            for w in (z - 2, z + 2):
                k.fill(C + side * 35, F + 1, w, C + side * 37, F + 4, w, SHEATH)
            for x in range(xs[0], xs[1] + 1):
                for w in (z - 1, z, z + 1):
                    if k.get(x, F, w) in (SLAB, FORM, None):
                        k.set(x, F, w, PLATE)
            k.fill(C + side * 42, F + 5, z - 1, C + side * 49, S, z + 1, 'air')
            k.fill(C + side * 41, F + 1, z - 1, C + side * 41, F + 4, z + 1, 'air')
            k.flight(C + side * 42, F + 1, z - 1 if side > 0 else z + 1, 'east' if side > 0 else 'west', 8, 3, 'light_gray_concrete_stairs', SLAB, None, 5)
            for w in (z - 2, z + 2):
                k.fill(C + side * 42, S + 1, w, C + side * 49, S + 1, w, 'iron_bars')
            k.fill(C + side * 41, S + 1, z - 2, C + side * 41, S + 1, z + 2, 'iron_bars')
    # A room under every step.
    for n, a in enumerate((62, 95, 127, -62, -95, -127)):
        px, pz = bearing(C, a, 47)
        px, pz = round(px), round(pz)
        x0, x1 = max(2, px - 4), min(104, px + 4)
        k.fill(x0, F, pz - 4, x1, F, pz + 4, 'light_gray_concrete' if n % 2 else PLATE)
        k.fill(x0, F + 1, pz - 4, x1, F + 4, pz + 4, 'air')
        for t in range(0, 14):
            qx, qz = bearing(C, a, 40 + t * 0.5)
            qx, qz = round(qx), round(qz)
            k.fill(qx - 1, F + 1, qz - 1, qx + 1, F + 3, qz + 1, 'air')
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    k.set(qx + i, F, qz + j, PLATE)
        side = 1 if a > 0 else -1
        back = x1 if side > 0 else x0
        way = 'west' if side > 0 else 'east'
        y = F + 1
        k.set(px, F + 4, pz - 2, HANG).set(px, F + 4, pz + 2, HANG)
        if n == 0:
            # The pumps. They have frozen to their beds.
            for z in (pz - 2, pz + 2):
                k.fill(px - 1, y, z - 1, px + 1, y + 1, z + 1, 'waxed_cut_copper').set(px, y + 2, z, 'light_blue_concrete').fill(px, y + 3, z, px, y + 3, z, 'light_blue_concrete')
            k.fill(back, y, pz - 4, back, y + 2, pz + 4, 'packed_ice').fill(back - side, y, pz - 4, back - side, y, pz - 1, 'snow_block').set(back - side, y, pz + 4, 'snow_block')
        elif n == 1:
            for z in range(pz - 3, pz + 4, 2):
                k.set(back, y, z, 'blast_furnace[facing=%s,lit=true]' % way).set(back, y + 1, z, 'waxed_copper_block').set(back, y, z + 1, 'coal_block').set(back, y + 2, z, 'waxed_copper_block').set(back, y + 3, z, 'waxed_copper_block')
            k.set(back - side, y, pz + 4, 'coal_block').set(back - side * 2, y, pz + 4, 'coal_block').set(back - side, y + 1, pz + 4, 'coal_block')
            k.bed(px - 3, y, pz - 4, 'east', 'orange')
        elif n == 2:
            for i, z in enumerate((pz - 3, pz, pz + 3)):
                P = s.space(back - 2, y, z - 3, back, y + 3, z + 3)
                s.put(k, P, np.maximum(np.hypot(P[1] - y - 1.4, P[2] - z) - 1.7, np.abs(P[0] - back) - 0.5), lambda a_, b_, c_: SHEATH if (b_ + c_) % 2 else PLATE)
            k.crates(px - 3, y, pz + 2, 5, spread=1)
        elif n == 3:
            # Matches, in case.
            for z in range(pz - 4, pz + 5):
                for j in range(3):
                    if (z * 3 + j) % 5:
                        k.fill(back, y + j, z, back - side * 2, y + j, z, 'stripped_birch_log[axis=x]').set(back - side * 3, y + j, z, 'red_concrete')
        elif n == 4:
            for i, (z, h) in enumerate(((pz - 3, 3), (pz, 2), (pz + 2, 1))):
                k.fill(back, y, z, back - side * (h - 1), y + h - 1, z + h - 1, INK).set(back - side * (h // 2), y + h, z + h // 2, 'iron_chain[axis=y]') if h < 3 else k.fill(back, y, z - 1, back - side * 2, y + 2, z + 1, INK)
            k.bed(px + 2, y, pz - 4, 'west', 'light_gray')
        else:
            # The store for the seventh step has been swept.
            k.set(back, y + 2, pz, 'tripwire_hook[facing=%s]' % way)
            k.loot(px, y, pz, 'east', 'bottom_start_up_hall', 'chest')
            k.note(px, y, pz - 3, 'Stores, Step Seven', 'Ordered: one of whatever it is. Delivered: one. It fits in the box. Nobody has asked to see it.', facing='south')
    # Under the desks: where they eat.
    for x in range(C - 27, C + 28):
        for z in range(2, C - 26):
            dx, dz = x - C, z - C
            r, a = math.hypot(dx, dz), math.degrees(math.atan2(dx, -dz))
            if 42.6 < r < 51 and abs(a) < 41 and not (abs(dx) <= 3 and z > 6):
                k.fill(x, F + 1, z, x, F + 3 if r <= 46.2 else S - 2, z, 'air')
                k.set(x, F, z, 'light_gray_concrete' if (x // 3 + z // 3) % 2 else SLAB)
    for side in (-1, 1):
        for a in range(37, 47):
            for r in range(78, 95):
                x, z = bearing(C, side * a, r / 2)
                x, z = round(x), round(z)
                k.fill(x, F + 1, z, x, F + 3, z, 'air')
                if k.get(x, F, z) is None or k.get(x, F, z) == SLAB:
                    k.set(x, F, z, PLATE)
        for x in range(8, 25, 4):
            z = 5 if x < 15 else 7
            if k.empty(C + side * x, F + 1, z):
                k.set(C + side * x, S - 2, z, HANG)
        x = C + side * 14
        for i in range(9):
            k.set(x - 4 + i, F + 1, 7, 'birch_fence').set(x - 4 + i, F + 2, 7, 'birch_pressure_plate' if i % 4 else LAMP)
            if i % 2:
                k.set(x - 4 + i, F + 1, 6, 'birch_stairs[facing=north]').set(x - 4 + i, F + 1, 8, 'birch_stairs[facing=south]')
    k.shelves(C - 3, F + 1, 3, 'south', 7, 4, 0.4)
    k.set(C - 5, F + 1, 3, 'smoker[facing=south,lit=true]').set(C - 6, F + 1, 3, 'cauldron').set(C - 7, F + 1, 3, 'smoker[facing=south,lit=true]').set(C + 5, F + 1, 3, 'barrel[facing=up]').set(C + 5, F + 2, 3, 'cake')
    k.loot(C + 6, F + 1, 3, 'south', 'bottom_start_up_hall', 'barrel')
    k.note(C + 1, F + 1, 5, 'Canteen', 'Tea at 05:45. Start-up at 06:00. Tea at 05:45. Nobody has ever finished a cup.', facing='south')


# the other steps

def h_coolant(k, C, S, F):
    """1. A cooling tower. What came out of it froze as it came out."""
    x, z = (round(v) for v in bearing(C, STEPS[0][0], 46.5))
    top = S + 33
    P = s.space(x - 12, S + 1, z - 12, min(106, x + 12), S + 52, z + 12)
    r = 5.6 + 2.5 * ((P[1] - S - 21) / 20.0) ** 2
    d = np.hypot(P[0] - x, P[2] - z)
    wall = np.maximum(np.maximum(d - r, r - 1.15 - d), P[1] - top)
    s.put(k, P, wall, lambda a, b, e: 'light_blue_concrete' if (b - S) % 8 == 0 or b == top else SHEATH if b == S + 1 else ('packed_ice', 'snow_block', WHITE, WHITE)[(a * 3 + b * 5 + e * 7) % 4] if b < S + 6 or b > top - 5 else 'light_gray_concrete' if int((math.degrees(math.atan2(e - z, a - x)) + 180) / 15) % 4 == 0 else WHITE)
    cloud = s.join(s.ball(P, (x, top + 3.5, z), 6.6), s.ball(P, (x + 3.5, top + 8, z - 2), 5.4), s.ball(P, (x - 3.6, top + 10, z + 2), 5.0), s.ball(P, (x + 1, top + 14, z), 3.8)) + s.noise(P, 4.0, 5.0) * 1.0
    s.put(k, P, np.maximum(cloud, top - 1 - P[1]), lambda a, b, e: 'snow_block' if (a + b * 2 + e) % 4 else 'packed_ice', soft=True, skin=2.2)
    helix(k, x, z, 1.4, 3.5, S + 1, S + 25.45, 'smooth_stone_slab', 0.53, 8, None, None)
    k.fill(x, S, z, x, top - 2, z, 'light_blue_concrete')
    # In at the foot, and out on a ring near the waist of it.
    a = STEPS[0][0] + 180
    for t in range(6, 21):
        px, pz = x + t * 0.5 * math.sin(math.radians(a)), z - t * 0.5 * math.cos(math.radians(a))
        k.fill(round(px) - 1, S + 1, round(pz) - 1, round(px) + 1, S + 3, round(pz) + 1, 'air') if t > 10 else None
    for px in range(x - 9, x + 10):
        for pz in range(z - 9, z + 10):
            d = math.hypot(px - x, pz - z)
            if 4.4 < d < 7.9:
                k.soft(px, S + 25, pz, PLATE if d < 6.9 else SHEATH)
                if d > 6.9:
                    k.soft(px, S + 26, pz, 'iron_bars')
    k.fill(x - 7, S + 26, z - 1, x - 4, S + 28, z + 1, 'air').fill(x - 6, S + 25, z - 1, x - 3, S + 25, z + 1, PLATE)
    k.set(x - 7, S + 26, z - 1, 'iron_bars').set(x - 7, S + 26, z, 'iron_bars').set(x - 7, S + 26, z + 1, 'iron_bars')
    k.note(x - 5, S + 26, z + 3, 'Step One', 'Coolant. Open until cold, then close. It was cold when I opened it. It was cold when I closed it. I have put on a second jumper.', facing='north')
    for i in (-1, 1):
        q = bearing(C, STEPS[0][0] + i * 2.4, 44), bearing(C, STEPS[0][0] + i * 2.4, 38)
        s.thread(k, [(q[0][0], S + 3, q[0][1]), (q[1][0], S + 3, q[1][1]), (q[1][0], S + 1, q[1][1])], 'light_blue_concrete')
        s.thread(k, [(q[0][0], S + 1, q[0][1]), (q[0][0], S + 3, q[0][1])], 'light_blue_concrete')


def h_pressure(k, C, S, F):
    """2. A boiler, and a gauge as wide as a house. All its numbers are the same one, and it is past the last of them."""
    gx, gy, gz = 91, S + 15, 57
    for z in range(gz - 12, gz + 13):
        for y in range(gy - 12, gy + 13):
            w, v = z - gz, y - gy
            d = math.hypot(w, v)
            if d > 11.4:
                continue
            # Seen from the west, left is north.
            a = math.degrees(math.atan2(v, w)) % 360
            turn = (225 - a) % 360  # 0 at the first mark, 270 at the last
            k.set(gx + 1, y, z, PLATE).set(gx + 2, y, z, 'waxed_cut_copper' if d > 8 else PLATE)
            if d > 10.4:
                k.fill(gx - 1, y, z, gx, y, z, 'waxed_copper_block')
            else:
                tick = turn <= 272 and (turn % 27 < 7 or turn % 27 > 25.5) and d > 8.4
                k.set(gx, y, z, 'red_concrete' if 216 < turn <= 275 and d > 7.4 and not tick else INK if tick else WHITE)
    for t in range(-6, 19):
        b = math.radians(225 - 292)
        w, v = t * 0.5 * math.cos(b), t * 0.5 * math.sin(b)
        k.set(gx - 1, round(gy + v), round(gz + w), 'red_concrete' if t > -4 else INK)
    k.fill(gx - 1, gy - 1, gz - 1, gx - 1, gy + 1, gz + 1, INK).set(gx - 2, gy, gz, 'waxed_copper_block')
    for w, v in ((-5, 3), (5, 3), (0, 6), (-5, -4)):
        letters(k, '7', gx, gy + v + 2, gz + w, 'west', INK)
    # The stand, and the boiler behind it.
    for z in (gz - 6, gz + 6):
        k.fill(gx + 1, S + 1, z - 1, gx + 2, gy - 8, z + 1, PLATE)
    k.fill(gx + 1, S + 1, gz - 1, gx + 2, gy - 11, gz + 1, SHEATH)
    bx, by, r, half = 100, S + 6, 5.2, 4.4
    P = s.space(bx - 6, S + 1, gz - 11, min(106, bx + 6), S + 14, gz + 11)
    tank = s.limb(P, (bx, by, gz - half), (bx, by, gz + half), r)
    s.put(k, P, tank, lambda a, b, e: PLATE if (e - gz) % 5 == 0 else 'waxed_copper_block' if (e - gz) % 5 in (1, 4) and (a + b) % 3 == 0 else 'waxed_cut_copper')
    f = by - 3
    for x in range(bx - 4, bx + 5):
        for z in range(gz - 9, gz + 10):
            for y in range(f, by + 5):
                if s_in(x - bx, y - by, max(0, abs(z - gz) - half), r - 1.3):
                    k.set(x, y, z, 'air')
            if k.b.grid.get((x, f, z)) == 'air':
                k.set(x, f, z, SHEATH)
    for z in (gz - 5, gz + 5):
        k.fill(bx - 3, S + 1, z, bx + 3, S + 2, z, SHEATH)
    # Up three steps between the two and in at the side.
    k.fill(bx - 6, f + 1, gz - 1, bx - 3, f + 3, gz, 'air')
    k.fill(bx - 6, S + 1, gz - 1, bx - 6, f, gz, PLATE).fill(bx - 5, f, gz - 1, bx - 3, f, gz, PLATE)
    for i in range(3):
        k.fill(bx - 6, S + 1, gz + 1 + i, bx - 6, f - i, gz + 1 + i, SLAB)
        k.set(bx - 6, f - i, gz + 1 + i, 'light_gray_concrete_stairs[facing=north]')
        k.fill(bx - 6, f - i + 1, gz + 1 + i, bx - 6, f - i + 3, gz + 1 + i, 'air')
    k.set(bx, by + 3, gz - 2, HANG).set(bx, by + 3, gz + 2, HANG)
    k.table(bx, f + 1, gz + 1, 2, 2, 'birch', (LAMP, 'light_gray_carpet', 'white_carpet'))
    k.bed(bx + 2, f + 1, gz - 3, 'north', 'orange').set(bx + 2, f + 1, gz + 4, 'cauldron').set(bx + 1, f + 1, gz + 5, 'barrel[facing=up]')
    k.loot(bx, f + 1, gz - 5, 'south', 'bottom_start_up_hall', 'barrel')
    k.note(bx - 2, f + 1, gz + 3, 'Step Two', 'Pressure. Bring it up to 7. The dial only has the one number, so it is always right.', 'The needle went past it on Tuesday. I live in here now. It is the only place that is not under pressure.', facing='north')
    # The valve on top. It is wide open.
    k.fill(bx, by + 5, gz, bx, by + 10, gz, 'waxed_copper_block').fill(bx - 1, by + 11, gz - 1, bx + 1, by + 11, gz + 1, 'waxed_cut_copper')
    P = s.space(bx - 5, by + 12, gz - 5, min(106, bx + 6), by + 22, gz + 5)
    s.put(k, P, s.join(s.ball(P, (bx, by + 14, gz), 2.4), s.ball(P, (bx + 1.4, by + 17, gz + 1), 2.8), s.ball(P, (bx + 0.4, by + 20, gz - 1), 1.9)), lambda a, b, e: 'white_wool' if (a + b + e) % 3 else 'light_gray_wool')
    k.fill(bx, by + 12, gz, bx, by + 12, gz, 'white_wool')


def s_in(a, b, c, r):
    return a * a + b * b + c * c < r * r


def h_spin(k, C, S, F):
    """3. A flywheel. It is held by a broom."""
    a = math.radians(STEPS[2][0])
    x, z = bearing(C, STEPS[2][0], 45.5)
    nx, nz = math.sin(a), -math.cos(a)
    cy, r = S + 12.0, 12.4
    P = s.space(int(x) - 16, S - 1, int(z) - 16, min(106, int(x) + 17), S + 27, int(z) + 16)
    u = (P[0] - x) * nx + (P[2] - z) * nz
    w = -(P[0] - x) * nz + (P[2] - z) * nx
    v = P[1] - cy
    rho = np.hypot(w, v)
    ang = np.degrees(np.arctan2(v, w)) % 60
    ray = rho * np.sin(np.radians(np.minimum(ang, 60 - ang)))
    rim = np.maximum(np.abs(rho - (r - 1.3)) - 1.5, np.abs(u) - 1.7)
    spokes = np.maximum(np.maximum(np.abs(ray) - 0.95, np.abs(u) - 0.8), rho - r + 1)

    def tint(px, py, pz):
        t = math.degrees(math.atan2(py - cy, -(px - x) * nz + (pz - z) * nx)) % 60
        return 'yellow_concrete' if t < 8 else SHEATH if int(t / 6) % 2 else PLATE
    s.put(k, P, spokes, TEAL)
    s.put(k, P, rim, tint)
    s.put(k, P, np.maximum(rho - 2.9, np.abs(u) - 2.4), 'waxed_cut_copper')
    s.put(k, P, np.maximum(rho - 1.2, np.abs(u) - 5.6), 'waxed_copper_block')
    at = lambda uu, yy, ww: (x + uu * nx - ww * nz, yy, z + uu * nz + ww * nx)
    for uu in (-4.6, 4.6):
        for ww in (-6, 6):
            s.put(k, P, s.limb(P, at(uu, cy, 0), at(uu, S, ww), 1.0), PLATE)
        s.put(k, P, s.limb(P, at(uu, S + 5, -3.6), at(uu, S + 5, 3.6), 0.7), SHEATH)
        s.put(k, P, s.ball(P, at(uu, cy, 0), 2.0), SHEATH)
    # The broom.
    s.put(k, P, s.limb(P, at(7.0, S + 4.5, 7.6), at(-6.5, S + 8.0, 5.8), 0.75), 'birch_planks')
    s.put(k, P, s.box([u, P[1], w], (7.4, S + 3.0, 7.7), (1.1, 2.2, 2.6)), lambda a_, b_, c_: 'hay_block' if b_ < S + 4 else 'yellow_terracotta')
    p = at(-8, S + 1, -2)
    k.note(round(p[0]), S + 1, round(p[2]), 'Step Three', 'Spin. It is held by a broom. Do not take the broom.', 'Somebody asked how we sweep. We do not sweep.', facing='north')
    # Its motor, which is a good deal smaller than one would like.
    p = at(3.5, S + 2.4, -12)
    s.put(k, P, np.maximum(np.hypot(P[1] - p[1], w + 12) - 2.0, np.abs(u - 3.2) - 2.6), lambda a_, b_, c_: 'waxed_cut_copper' if (a_ + c_) % 2 else 'waxed_copper_block')


def h_ignite(k, C, S, F):
    """4. A box of matches."""
    x0, x1, z0, z1 = 4, 16, 16, 34
    y = S + 1
    k.fill(x0, y, z0, x1, y + 8, z1, SHEET).fill(x0 + 1, y, z0, x1 - 1, y + 7, z1, 'air')
    k.fill(x0 + 1, S, z0, x1 - 1, S, z1 + 6, 'cc:shred_drift')
    for z in range(z0, z1 + 1):
        for j in range(1, 8):
            for x in (x0, x1):
                k.set(x, y + j - 1, z, 'brown_terracotta' if 1 < j < 7 and (z * 3 + j * 5) % 7 else 'brown_concrete' if 1 < j < 7 else TEAL)
    # The label: a flame and the brand.
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = min(x - x0, x1 - x, z - z0, z1 - z)
            k.set(x, y + 8, z, TEAL if e == 0 else 'yellow_concrete' if e == 1 else 'red_concrete')
    flat(k, '7', 10, y + 8, 20, 'north', WHITE, 2)
    # The drawer, pulled out to the south.
    for z in range(z0 + 1, z1 + 7):
        for x in (x0 + 1, x1 - 1):
            k.fill(x, y, z, x, y + 4, z, SHEET)
    k.fill(x0 + 1, y, z1 + 6, x1 - 1, y + 4, z1 + 6, SHEET).fill(x0 + 1, y, z0, x1 - 1, y + 6, z0, SHEET)
    k.fill(9, y, z1 + 6, 10, y + 2, z1 + 6, 'air')
    # Matches, and the people between them.
    for i, (x, yy) in enumerate(((x0 + 2, y), (x0 + 4, y), (x0 + 3, y + 2))):
        k.fill(x, yy, z0 + 2, x + 1, yy + 1, z1 + 1, 'birch_planks')
        k.fill(x, yy, z1 + 2, x + 1, yy + 1, z1 + 4, 'red_concrete')
    for i, z in enumerate((z0 + 3, z0 + 6, z0 + 9)):
        k.bed(x1 - 3, y, z, 'east', ('red', 'light_gray', 'white')[i])
        k.set(x1 - 2, y, z + 1, 'barrel[facing=up]')
    k.table(x1 - 4, y, z1 - 3, 2, 3, 'birch', (LAMP, 'white_carpet', 'light_gray_carpet'), 'birch_stairs')
    for z in range(z0 + 3, z1, 5):
        k.set(10, y + 7, z, HANG)
    k.set(x1 - 2, y, z0 + 1, 'barrel[facing=south]').set(x1 - 3, y, z0 + 1, 'cauldron')
    k.note(9, y, z1 + 3, 'Step Four', 'Ignite. The drawing shows a coil, two banks of relays and a key. We use a match.', 'There were fifty in the box. There are fifty in the box. One of them is black.', facing='south')
    # The one that was struck.
    a, b = (19.5, S + 1, 19), (22.5, S + 40, 25)
    P = s.space(14, S, 13, 30, S + 47, 31)
    s.put(k, P, s.limb(P, a, b, 1.35), lambda x, yy, z: INK if yy > S + 27 or yy > S + 22 and (x + yy + z) % 3 else 'gray_concrete' if yy > S + 19 and (x + z) % 2 else 'birch_planks')
    s.put(k, P, s.egg(P, (22.8, S + 42, 25.4), (2.7, 3.6, 2.7)) + s.noise(P, 2.5, 8.0) * 0.6, lambda x, yy, z: 'magma_block' if (x * 5 + yy * 3 + z * 7) % 9 == 0 else INK)
    for t in (0, 1, 2):
        g = t * TAU / 3 + 0.5
        s.put(k, P, s.limb(P, (20.3, S + 13, 20.8), (20.3 + 4.6 * math.cos(g), S + 0.6, 20.8 + 4.6 * math.sin(g)), 0.7), PLATE)
    s.put(k, P, s.hoop(P, (20.4, S + 13, 21), (0.08, 1, 0.12), 2.3, 0.7), SHEATH)


def h_load(k, C, S, F):
    """5. Something heavy on a hook."""
    x, z, top = 10, 57, S + 33
    for zz in (z - 10, z + 10):
        for a, b in ((x - 3, zz - 1), (x + 2, zz - 1), (x - 3, zz + 1), (x + 2, zz + 1)):
            k.fill(a, S + 1, b, a + 1, top, b, PLATE)
        for y in range(S + 1, top):
            t = (y - S) % 8
            k.set(x - 2 + min(t, 3), y, zz - 1, SHEATH).set(x - 2 + min(t, 3), y, zz + 1, SHEATH) if t < 4 else k.set(x + 1 - min(t - 4, 3), y, zz - 1, SHEATH).set(x + 1 - min(t - 4, 3), y, zz + 1, SHEATH)
        k.fill(x - 4, S + 1, zz - 2, x + 4, S + 1, zz + 2, SHEATH)
    # The beam, with its stripes and its walk.
    for zz in range(z - 14, z + 15):
        for xx in range(x - 2, x + 3):
            k.set(xx, top + 1, zz, PLATE)
            k.set(xx, top + 3, zz, SHEATH if abs(xx - x) == 2 else PLATE)
        for xx in (x - 2, x + 2):
            k.set(xx, top + 2, zz, hazard(zz, 0, 0, 2))
            if xx > x or not z - 11 < zz < z - 8:
                k.set(xx, top + 4, zz, 'iron_bars')
    k.fill(x - 1, top + 2, z - 14, x + 1, top + 2, z + 14, SHEATH)
    k.fill(x - 3, top - 1, z - 2, x + 3, top, z + 2, 'yellow_concrete').fill(x - 3, top - 1, z - 2, x - 3, top, z + 2, INK).fill(x + 3, top - 1, z - 2, x + 3, top, z + 2, INK)
    # The weight.
    w0 = S + 9
    P = s.space(x - 8, w0 - 1, z - 8, x + 8, top, z + 8)
    half = 5.6 - (P[1] - w0) * 0.17
    body = np.maximum(np.maximum(np.abs(P[0] - x), np.abs(P[2] - z)) - half, np.abs(P[1] - w0 - 4.5) - 5.0)
    s.put(k, P, body, lambda a, b, e: SHEATH if b in (w0, w0 + 9) else INK)
    s.put(k, P, s.hoop(P, (x, w0 + 11.4, z), (1, 0, 0), 2.6, 0.95), SHEATH)
    face = x + 5
    for i, j in pixels('7T')[0]:
        yy = w0 + 7 - j
        xx = next(q for q in range(face + 1, x, -1) if not k.empty(q, yy, z + 3 - i))
        k.set(xx, yy, z + 3 - i, WHITE)
    s.put(k, P, s.limb(P, (x, w0 + 13.5, z), (x, top, z), 0.9), PLATE)
    s.put(k, P, s.hoop(P, (x, w0 + 15.4, z), (0, 0, 1), 1.9, 0.8), 'waxed_copper_block')
    # What it is weighed on.
    for a in range(x - 7, x + 8):
        for b in range(z - 7, z + 8):
            e = max(abs(a - x), abs(b - z))
            if e < 7 or e == 7 and (a + b) % 2:
                k.set(a, S + 1, b, hazard(a, b, 0, 2) if e >= 6 else PLATE)
    # Up, to the one who holds it there.
    lx, lz = x + 1, z + 9
    k.fill(lx, S + 1, lz + 1, lx, top + 3, lz + 1, PLATE)
    k.fill(lx, S + 1, lz, lx, top + 5, lz, 'air')
    k.ladder(lx, lz, S + 1, top + 3, 'north', PLATE)
    k.fill(lx, S + 1, lz - 1, lx, S + 2, lz - 1, 'air')
    y = top + 4
    k.fill(x - 2, y, z + 11, x + 2, y + 4, z + 15, 'light_gray_concrete').fill(x - 1, y, z + 12, x + 1, y + 3, z + 14, 'air').fill(x - 1, y, z + 11, x, y + 1, z + 11, 'air')
    k.fill(x - 3, y + 5, z + 10, x + 3, y + 5, z + 16, SHEATH).fill(x + 2, y + 1, z + 12, x + 2, y + 2, z + 14, 'light_blue_stained_glass').fill(x - 2, y + 1, z + 12, x - 2, y + 2, z + 14, 'light_blue_stained_glass')
    k.fill(x - 3, top + 3, z + 15, x + 3, top + 3, z + 16, SHEATH)
    k.set(x + 1, y, z + 12, 'birch_stairs[facing=west]').set(x - 1, y, z + 14, 'barrel[facing=up]').set(x - 1, y + 1, z + 14, LAMP)
    k.loot(x + 1, y, z + 14, 'north', 'bottom_start_up_hall', 'barrel')
    k.note(x, y, z + 14, 'Step Five', 'Load. Lower it until it touches. It has never touched. I have been lowering it since Monday.', 'It weighs 7. I asked 7 what. They said yes.', facing='north')


def h_seventh(k, C, S, F):
    """7. A place has been cleared."""
    x, z = (round(v) for v in bearing(C, -127, 46.0))
    for a in range(x - 9, x + 10):
        for b in range(z - 9, z + 10):
            d = math.hypot(a - x, b - z)
            if d < 8.4:
                k.set(a, S + 1, b, 'light_gray_concrete_slab' if d > 7.4 else SHEATH)
            if d < 6.6:
                k.set(a, S + 2, b, 'light_gray_concrete_slab' if d > 5.6 else LINE if d > 4.7 else 'light_gray_concrete' if d > 2.6 else WHITE)
    # Something stood on it, or is meant to. There is a chair, for whoever finds out.
    y = S + 3
    k.set(x - 1, y, z + 1, 'warped_stairs[facing=west]').set(x - 1, y, z - 1, 'barrel[facing=up]').set(x - 1, y + 1, z - 1, 'potted_azalea_bush').set(x + 1, y, z + 2, LAMP)
    k.note(x + 1, y, z - 1, 'Start-Up Sheet', '1 Coolant. 2 Pressure. 3 Spin. 4 Ignite. 5 Load. 6 Open the door. There is no step 7. Someone has pencilled "then what" and rubbed it out. It has been written again.',
           'Nobody checks the door now. It was open when I got here and it is lit. Lit is all it was ever asked to be.', facing='east')
    # The board. It has been rubbed out more than once.
    bx, z0, z1 = max(5, x - 10), z - 10, z + 10
    k.fill(bx, S + 1, z0 + 2, bx, S + 3, z0 + 3, PLATE).fill(bx, S + 1, z1 - 3, bx, S + 3, z1 - 2, PLATE)
    k.fill(bx, S + 4, z0, bx, S + 19, z1, INK).fill(bx - 1, S + 3, z0, bx - 1, S + 20, z1, 'birch_planks')
    for zz in (z0 - 1, z1 + 1):
        k.fill(bx - 1, S + 3, zz, bx, S + 20, zz, 'birch_planks')
    k.fill(bx - 1, S + 3, z0, bx, S + 3, z1, 'birch_planks').fill(bx - 1, S + 20, z0, bx, S + 20, z1, 'birch_planks')
    for zz in range(z0 + 1, z1, 6):
        k.fill(bx - 2, S + 1, zz, bx - 2, S + 20, zz, 'stripped_birch_log[axis=y]')
        for i in range(1, 9):
            if bx - 2 - i // 2 >= 0:
                k.soft(bx - 2 - i // 2, S + 10 - i, zz, 'stripped_birch_log[axis=y]')
    k.fill(bx - 2, S + 8, z0, bx - 2, S + 8, z1, 'stripped_birch_log[axis=z]').fill(bx - 2, S + 15, z0, bx - 2, S + 15, z1, 'stripped_birch_log[axis=z]')
    for row, text in ((S + 17, 'THEN'), (S + 10, 'WHAT')):
        lit, wide = pixels(text)
        for i, j in lit:
            v = (i * 31 + j * 17 + row) % 10
            k.set(bx, row - j, z + wide // 2 - i, WHITE if v > 4 and row < S + 12 else 'light_gray_concrete' if v > 2 else 'gray_concrete')
            if v < 3:
                k.set(bx, row - j - 1, z + wide // 2 - i, 'gray_concrete') if k.get(bx, row - j - 1, z + wide // 2 - i) == INK else None
    k.fill(bx + 1, S + 1, z + 5, bx + 1, S + 6, z + 5, 'ladder[facing=east]')
    k.fill(bx, S + 1, z + 5, bx, S + 3, z + 5, PLATE)
    k.fill(bx + 1, S + 7, z + 3, bx + 2, S + 7, z + 4, 'birch_planks').fill(bx + 1, S + 1, z + 3, bx + 1, S + 6, z + 3, 'birch_fence').set(bx + 1, S + 7, z + 5, 'birch_trapdoor[facing=east,half=bottom,open=true]')
    k.set(bx + 1, S + 8, z + 3, 'cauldron').set(bx + 2, S + 8, z + 3, 'white_carpet')
    k.set(bx + 1, S + 7, z + 5, 'air')


def h_numbers(k, C, S, F):
    """Every step has its number, as high as two men, turned to the floor. The seventh board is blank."""
    for a, text in ((46.5, '1'), (79.5, '2'), (111, '3'), (-46.5, '4'), (-79.5, '5'), (-111, '')):
        x, z = (round(v) for v in bearing(C, a, 39.8))
        side = 1 if a > 0 else -1
        k.fill(x, S + 1, z - 3, x + side, S + 2, z - 2, SHEATH).fill(x, S + 1, z + 2, x + side, S + 2, z + 3, SHEATH)
        k.fill(x, S + 3, z - 5, x + side, S + 16, z + 5, PLATE).fill(x, S + 4, z - 4, x, S + 15, z + 4, INK)
        for i, j in (pixels(text)[0] if text else ()):
            for p in (0, 1):
                for q in (0, 1):
                    k.set(x, S + 14 - j * 2 - q, z + side * ((i - 1) * 2 + p) + (0 if side > 0 else 0), LINE)
        k.fill(x + side, S + 1, z, x + side, S + 2, z, SHEATH)
    # The sixth hangs in the door.
    zc, cy, R, t = DOOR
    y = cy + 21
    k.fill(C - 4, y - 13, zc, C + 4, y, zc + 1, PLATE).fill(C - 3, y - 12, zc, C + 3, y - 1, zc, INK)
    for i, j in pixels('6')[0]:
        for p in (0, 1):
            for q in (0, 1):
                k.set(C + 2 - i * 2 - p, y - 2 - j * 2 - q, zc, LINE)
    for x in (C - 3, C + 3):
        k.fill(x, y + 1, zc, x, cy + 24, zc, SHEATH)


def h_booth(k, C, S, F):
    """The way in from the north, and over it the glass box they watched from."""
    x0, x1, z1 = C - 15, C + 15, 5
    y = S + 1
    k.fill(x0, S, 0, x1, S, z1, PLATE)
    k.fill(x0, y, 0, x1, y + 4, z1, FORM).fill(x0 + 1, y, 1, x1 - 1, y + 3, z1 - 1, 'air')
    k.fill(C - 2, y, 0, C + 2, y + 3, z1, 'air')
    for x in (C - 4, C + 4):
        k.fill(x, y, 1, x, y + 3, z1 - 1, FORM)
    # The room over it, a step wider than what carries it.
    f = y + 4
    k.fill(x0 - 1, f, 0, x1 + 1, f, z1 + 1, SHEATH).fill(x0, f, 1, x1, f, z1, 'light_gray_concrete')
    for x in range(x0 - 1, x1 + 2):
        for z in range(0, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (0, z1 + 1):
                post = (x - C) % 5 == 0 or x in (x0 - 1, x1 + 1) and z in (0, z1 + 1)
                for j in range(1, 6):
                    k.set(x, f + j, z, PLATE if post or z == 0 and j != 3 else FORM if j == 1 or z == 0 else 'glass')
            else:
                k.fill(x, f + 1, z, x, f + 5, z, 'air')
    k.fill(x0 - 2, f + 6, 0, x1 + 2, f + 6, z1 + 2, SHEATH).fill(x0, f + 7, 0, x1, f + 7, z1, PLATE)
    for side in (-1, 1):
        # A cloakroom and a stair on either hand.
        a = C + side * 4
        k.fill(a, y, 2, a, y + 2, 3, 'air')
        k.fill(C + side * 8, f, 1, C + side * 13, f, 2, 'air')
        way = 'east' if side > 0 else 'west'
        k.flight(C + side * 8, y, 1 if side > 0 else 2, way, 5, 2, 'light_gray_concrete_stairs', SLAB, None, 5)
        k.fill(C + side * 13, f, 1, C + side * 13, f, 2, 'light_gray_concrete')
        k.fill(C + side * 7, f + 1, 3, C + side * 12, f + 1, 3, 'iron_bars')
        k.set(C + side * 10, y + 3, z1 - 1, HANG).set(C + side * 9, f + 5, z1 - 1, HANG)
        for i in range(3):
            k.set(C + side * (9 + i), y + 2, z1 - 1, 'tripwire_hook[facing=north]')
        k.set(C + side * 14, y, z1 - 1, 'barrel[facing=up]').set(C + side * 14, y + 1, z1 - 1, LAMP)
    k.set(C - 1, y + 3, 3, HANG).set(C + 1, y + 3, 3, HANG).set(C, f + 5, 3, HANG)
    # Their bench, the length of the window. The big key is in the middle.
    for x in range(C - 12, C + 13):
        k.set(x, f + 1, z1, WHITE if (x - C) % 5 else SHEATH)
        m = (x - C) % 5
        k.set(x, f + 2, z1, ('lever[face=floor,facing=north,powered=true]' if x == C else LAMP, 'stone_button[face=floor,facing=north]', 'light_gray_carpet', 'lever[face=floor,facing=north]', 'white_carpet')[m])
        if m == 2:
            k.set(x, f + 1, z1 - 2, 'warped_stairs[facing=north]')
    k.loot(C + 5, f + 1, 1, 'south', 'bottom_start_up_hall', 'chest')
    k.note(C - 4, f + 1, 2, 'Shift Leader', 'All six lamps are green. All six lamps were green when I came on. I do not know who is doing it.',
           'If the floor is on fire, that is step four. If the floor is not on fire, wait.', facing='south')
    # START-UP, to be read from outside.
    k.fill(C - 17, f + 8, 0, C + 17, f + 14, 0, INK).fill(C - 17, f + 8, 1, C + 17, f + 14, 1, SHEATH)
    letters(k, 'START-UP', C, f + 13, 0, 'north', LINE)
    for x in (C - 14, C, C + 14):
        for i in range(4):
            k.set(x, f + 11 - i, 2 + i, PLATE)
    # Two masts with lamps.
    for side in (-1, 1):
        x, z = C + side * 24, 6
        k.fill(x, S + 1, z, x + 1, S + 26, z + 1, PLATE)
        for y0 in range(S + 4, S + 26, 6):
            k.fill(x - 1, y0, z, x - 1, y0, z + 1, SHEATH).fill(x + 2, y0, z, x + 2, y0, z + 1, SHEATH)
        k.fill(x - 3, S + 27, z, x + 4, S + 32, z, SHEATH)
        for i in range(3):
            for j in range(2):
                k.fill(x - 2 + i * 3 - (1 if i == 2 else 0) * 1, S + 28 + j * 2, z + 1, x - 1 + i * 3 - (1 if i == 2 else 0) * 1, S + 29 + j * 2 - 1, z + 1, LINE)
        k.set(x, S + 27, z + 1, PLATE)


# the Plughole

def plughole(c):
    k = Site(c.build('bottom_plughole', (88, 68, 94), 'the plughole: whatever comes loose in a copy falls, and this is where it stops. A basin as wide as a square with two taps over it, and round the hole in the middle lies a swirl of '
                     'everything that ever came down, one stone from every copy and whatever stood on it'), 22)
    X, Z, S = 44, 52, 22
    p_basin(k, X, Z, S)
    p_swirl(k, X, Z, S)
    p_drain(k, X, Z, S)
    p_office(k, X, Z, S)
    p_taps(k, X, Z, S)
    p_plug(k, X, Z, S)
    p_caught(k, X, Z, S)
    p_plank(k, X, Z, S)
    p_ground(k, X, Z, S)
    k.settle()


def lay(k, P, d, paint, ok):
    """Fills a shape where ok(x, y, z) says so."""
    x0, y0, z0 = (int(P[i][0, 0, 0]) for i in range(3))
    for i, j, m in np.argwhere(d <= 0):
        x, y, z = int(i) + x0, int(j) + y0, int(m) + z0
        if ok(x, y, z):
            k.set(x, y, z, paint(x, y, z) if callable(paint) else paint)


def p_bowl(r, S):
    """How high the enamel is r blocks from the middle."""
    return S - 12 + 15 * (min(r, 33) / 33) ** 2.3


def p_basin(k, X, Z, S):
    """The basin, its rim and the shelf the taps stand on."""
    for x in range(X - 42, X + 43):
        for z in range(Z - 46, Z + 42):
            r = math.hypot(x - X, z - Z)
            a = math.degrees(math.atan2(z - Z, x - X)) % 360
            shelf = z < Z - 20 and abs(x - X) <= 25 and z >= Z - 45 and not (abs(x - X) > 21 and z < Z - 41 and abs(x - X) - 21 + Z - 41 - z > 4)
            crack = abs(math.sin(math.radians(a * 5 + 9 * math.sin(r * 0.35)))) < 0.05 and 14 < r < 40 and 60 < a < 200
            if r <= 33:
                y = round(p_bowl(r, S))
                k.fill(x, y - 2, z, x, y - 1, z, 'light_gray_concrete')
                k.set(x, y, z, 'gray_concrete' if crack else WHITE)
                if r > 32 and y >= S + 2:
                    k.set(x, S + 1, z, WHITE)
                k.fill(x, y + 1, z, x, S + 6, z, 'air')
                if 30.4 < r <= 31.6:
                    k.set(x, y, z, LINE)
            elif r <= 37.4 or shelf:
                top = S + 3 if r <= 36.6 or shelf else S + 2
                k.fill(x, S - 2, z, x, top, z, WHITE)
                if crack and not shelf:
                    k.set(x, top, z, 'gray_concrete')
            elif r <= 41 and not shelf:
                y = S + 1 if r < 38.6 else S
                k.fill(x, S - 2, z, x, y, z, LAND if y == S else 'light_gray_concrete')
    # The edge of the shelf, and one place where the enamel has gone.
    for x in range(X - 25, X + 26):
        for z in range(Z - 45, Z - 30):
            if k.get(x, S + 3, z) == WHITE and (k.empty(x - 1, S + 3, z) or k.empty(x + 1, S + 3, z) or k.empty(x, S + 3, z - 1)):
                k.set(x, S + 3, z, 'light_gray_concrete')
    for x in range(X + 24, X + 38):
        for z in range(Z + 10, Z + 26):
            r = math.hypot(x - X, z - Z)
            if 31.8 < r < 37.4 and math.hypot(x - X - 29, (z - Z - 18) * 1.3) < 5.4:
                for y in range(S, S + 4):
                    if k.get(x, y, z) == WHITE:
                        k.set(x, y, z, 'gray_concrete' if (x + z) % 3 else SHEATH)


ARMS = (('celadon_glaze', 'mown_turf', 'crayon_turf', 'leftover_turf', 'scan_block'), ('blank_paper', 'bolt_glass', 'brine_crust', 'lint', 'ghost_print'), ('leafmould', 'rust_scale', 'wattle_daub', 'twicebark'),
        ('silver_floor', 'chart_stone', 'dune_glass', 'lilac_stone'), ('canvas_red', 'pleura', 'scald_ice'), ('wrack_stone', 'cliffrock', 'lode_rock', 'moon_rind', 'ash_drift'),
        ('riserstone', 'old_bone', 'shred_drift', 'sill_stone', 'seam_gneiss'))


def p_swirl(k, X, Z, S):
    """Seven arms that go round and in. Between them they are made of every copy there is, and each has kept to its own colour."""
    for x in range(X - 33, X + 34):
        for z in range(Z - 33, Z + 34):
            r = math.hypot(x - X, z - Z)
            if not 6.6 < r < 30.2:
                continue
            a = math.atan2(z - Z, x - X) / TAU
            p = (a * 7 + 5.2 * math.log(r + 4) + 0.06 * math.sin(r * 1.3)) % 7
            arm, f = int(p), p % 1
            stones = ARMS[arm]
            wide = 0.64 - 0.14 * (r / 31)
            y = round(p_bowl(r, S))
            if f > wide:
                # What has come off an arm on the way.
                if (x * 73856093 ^ z * 19349663) % 47 == 0 and r > 9:
                    k.set(x, y + 1, z, 'cc:' + stones[(x + z) % len(stones)] if (x + z) % 3 else 'white_carpet')
                continue
            high = math.sin(math.pi * f / wide) * (0.7 + 2.3 * math.sin(math.pi * min(1.0, (r - 5) / 25)) ** 1.5) * (1.1 + 0.25 * math.sin(r * 0.8 + arm * 2))
            part = (r - 6.6) / 23.6 * len(stones) + 0.25 * math.sin(a * 40 + arm)
            stone = 'cc:' + stones[min(len(stones) - 1, max(0, int(part)))]
            for i in range(1, max(1, round(high)) + 1):
                k.set(x, y + i, z, stone)


def p_drain(k, X, Z, S):
    """The hole, what is over it and the bend under it."""
    y = S - 12
    for x in range(X - 7, X + 8):
        for z in range(Z - 7, Z + 8):
            r = math.hypot(x - X, z - Z)
            if r <= 7.2:
                k.fill(x, y + 1, z, x, S + 6, z, 'air')
                k.fill(x, y - 2, z, x, y - 1, z, SHEATH)
                k.set(x, y, z, 'waxed_copper_block' if r > 6.2 else 'waxed_cut_copper')
            if r <= 5.2:
                k.fill(x, 1, z, x, y, z, 'air')
                a = (math.degrees(math.atan2(z - Z, x - X)) + 360) % 60
                bar = min(a, 60 - a) * math.pi / 180 * r < 0.8 or r < 1.8
                gone = x > X + 1 and -1 <= z - Z <= 1
                if bar and not gone:
                    k.set(x, y, z, 'waxed_copper_block')
    # The bend: down, along under the shelf and up again.
    P = s.space(X - 7, 0, Z - 44, X + 7, 12, Z + 7)
    run = s.limb(P, (X, 5.2, Z), (X, 5.2, Z - 36), 5.4)
    lay(k, P, np.maximum(run, 0.5 - P[1]), lambda a, b, e: PLATE if e % 9 == 0 else 'waxed_cut_copper' if e % 9 in (1, 8) else SHEATH, lambda a, b, e: (a, b, e) not in k.b.grid or k.get(a, b, e) == 'light_gray_concrete')
    hollow = s.join(s.limb(P, (X, 5.2, Z), (X, 5.2, Z - 36), 4.2), s.drum(P, (X, 4, Z), (X, y + 0.4, Z), 4.6, 4.6))
    for i, j, m in np.argwhere(hollow <= 0):
        a, b, e = int(i) + X - 7, int(j), int(m) + Z - 44
        if 1 <= b < y:
            k.set(a, b, e, 'air')
    for z in range(Z - 41, Z + 6):
        for x in range(X - 5, X + 6):
            if k.b.grid.get((x, 2, z)) == 'air':
                k.set(x, 2, z, 'cc:leafmould' if (x * 3 + z * 5) % 11 == 0 else 'cc:lint' if (x * 7 + z * 3) % 6 == 0 else SHEATH)
            if k.b.grid.get((x, 1, z)) == 'air':
                k.set(x, 1, z, SHEATH)
    # Down through the bar that is missing.
    k.fill(X + 4, 3, Z, X + 4, y + 2, Z, 'air').fill(X + 5, 2, Z, X + 5, y, Z, PLATE)
    for yy in range(3, y + 1):
        k.set(X + 4, yy, Z, 'ladder[facing=west]')
    # What got as far as the bend. The ring is gold, and somebody will have looked for it everywhere.
    P = s.space(X - 5, 2, Z - 19, X + 5, 10, Z - 9)
    s.put(k, P, s.hoop(P, (X, 5.4, Z - 14), (0.5, 0.25, 1), 3.1, 0.8), 'gold_block')
    k.fill(X - 1, 3, Z - 14, X + 1, 5, Z - 13, 'air')
    P = s.space(X - 5, 2, Z - 34, X + 5, 10, Z - 22)
    clot = s.join(s.egg(P, (X - 2.6, 4.4, Z - 28), (2.6, 3.4, 4.6)), s.egg(P, (X + 3.2, 3.2, Z - 25.5), (1.8, 2.0, 2.8))) + s.noise(P, 2.4, 7.0) * 0.8
    lay(k, P, clot, lambda a, b, e: 'cc:lint' if (a + b * 2 + e) % 5 else 'black_wool', lambda a, b, e: k.b.grid.get((a, b, e)) == 'air')
    k.fill(X + 3, 3, Z - 20, X + 3, 3, Z - 18, 'gold_block').set(X - 3, 3, Z - 6, 'cc:canvas_red').set(X - 2, 3, Z - 6, 'white_wool')
    # Somebody has looked before you.
    e = Z - 34
    k.set(X - 1, 3, e, 'birch_stairs[facing=north]').set(X, 3, e - 1, 'barrel[facing=up]').set(X, 4, e - 1, LAMP)
    k.loot(X + 2, 3, e, 'south', 'bottom_plughole', 'chest')
    k.note(X + 1, 3, e + 2, 'As Far As It Goes', 'This is as far as it goes. I looked. There was a lamp here when I came, so somebody had looked before me.', 'I have left it on.', facing='south')
    for z in (Z - 8, Z - 21):
        k.set(X, 9, z, HANG)
    # This copy was made from whatever fell this far, so right under the hole is where that is found.
    k.zone('subject', X, 3, Z, X, 3, Z)


def p_office(k, X, Z, S):
    """The overflow. Behind its bars is the lost property office."""
    x0, x1, z0, z1, f = X - 12, X + 12, Z - 42, Z - 35, S - 6
    k.fill(x0 - 1, f, z0 - 1, x1 + 1, S + 2, z1 + 1, FORM)
    k.fill(x0, f, z0, x1, f, z1, 'birch_planks').fill(x0, f + 1, z0, x1, S - 1, z1, 'air')
    # The slot in the wall of the basin.
    for x in range(X - 9, X + 10):
        for z in range(z1 + 1, Z - 14):
            r = math.hypot(x - X, z - Z)
            if r > 23.0:
                k.fill(x, f + 1, z, x, f + 4, z, 'air')
                k.fill(x, f - 1, z, x, f, z, 'waxed_cut_copper')
                if abs(x - X) == 9 and p_bowl(r, S) < f + 5:
                    k.fill(x, f, z, x, round(p_bowl(r, S)), z, 'waxed_copper_block')
        z = next(q for q in range(Z - 38, Z) if math.hypot(x - X, q - Z) <= 30.6)
        rim = abs(x - X) == 9
        for y in range(f + 1, f + 5):
            k.set(x, y, z, 'waxed_copper_block' if rim or (x - X) % 3 == 0 and abs(x - X) > 1 else 'air')
        k.set(x, f + 5, z, 'waxed_copper_block')
        k.set(x, f, z, 'waxed_copper_block')
    # Shelves with everything nobody has asked for.
    y = f + 1
    odd = ('barrel[facing=south]', 'cc:canvas_red', 'decorated_pot', 'cc:celadon_glaze', 'white_wool', 'barrel[facing=south]', 'cc:bolt_glass', 'potted_fern', 'cc:old_bone', 'lantern', 'cc:pleura', 'cake', 'cc:silver_floor')
    for i, x in enumerate(range(x0, X - 2)):
        for j in (0, 2):
            k.set(x, y + j, z0, odd[(i * 5 + j * 2) % len(odd)])
            k.set(x, y + j + 1, z0, 'birch_slab[type=top]')
    for i, z in enumerate(range(z0 + 1, z1)):
        k.set(x0, y, z, odd[(i * 3 + 1) % len(odd)]).set(x0, y + 1, z, 'birch_slab[type=top]').set(x0, y + 2, z, odd[(i * 4 + 6) % len(odd)])
    # A stack in the middle for what came in pairs, and a rail for the coats.
    for i, x in enumerate(range(X + 1, X + 9)):
        for j in (0, 2):
            k.set(x, y + j, z0 + 4, odd[(i * 7 + j * 3 + 2) % len(odd)] if (i + j) % 8 else 'air').set(x, y + j + 1, z0 + 4, 'birch_slab[type=top]')
        if i in (0, 7):
            k.fill(x, y, z0 + 4, x, y + 3, z0 + 4, 'stripped_birch_log[axis=y]')
    for x in (X - 10, X - 5):
        k.fill(x, y, z0 + 3, x, y + 2, z0 + 3, 'birch_fence')
    k.fill(X - 10, y + 3, z0 + 3, X - 5, y + 3, z0 + 3, 'birch_planks')
    for i, tint in enumerate(('red', 'black', 'cyan', 'brown')):
        k.fill(X - 9 + i, y + 1, z0 + 3, X - 9 + i, y + 2, z0 + 3, tint + '_wool')
    k.rug(X - 6, z1 - 3, X - 1, z1 - 2, y, 'light_gray', 'cyan')
    # Somebody has lined up the left hands of all the gloves.
    for i, x in enumerate(range(X + 3, X + 9)):
        k.set(x, y, z1 - 1, ('white', 'brown', 'black', 'white', 'red', 'gray')[i] + '_carpet')
    # The counter faces the basin, in case.
    k.fill(X - 6, y, z1 - 1, X - 2, y, z1 - 1, 'dark_oak_planks').set(X - 6, y + 1, z1 - 1, LAMP).set(X - 4, y + 1, z1 - 1, 'white_carpet').set(X - 3, y + 1, z1 - 1, 'light_gray_carpet').set(X - 4, y, z1 - 3, 'dark_oak_stairs[facing=north]')
    k.bed(x1 - 1, y, z1 - 1, 'east', 'cyan').set(x1, y, z1 - 2, 'barrel[facing=up]').set(x1, y + 1, z1 - 2, 'candle[candles=2,lit=true]')
    k.stove(x1, y, z1 - 4, 'west', 0).set(x1, y, z1 - 3, 'cauldron')
    k.set(X - 7, S - 1, z0 + 3, HANG).set(X + 8, S - 1, z0 + 3, HANG)
    k.loot(x0 + 2, y, z1, 'north', 'bottom_plughole', 'barrel')
    k.note(X - 5, y, z1 - 2, 'Lost Property', 'One wardrobe. One boat. One tree with the bird in it. One left boot. Two hundred of the right.', 'If something is yours you have only to say so. So far it has all been nobody\'s.',
           'We do not go down on the enamel after six. It still turns a little.', facing='north')
    # Down to the bend, and up to the taps.
    k.fill(X + 3, 3, Z - 37, X + 3, f + 3, Z - 37, 'air').fill(X + 3, 3, Z - 38, X + 3, f, Z - 38, PLATE)
    for yy in range(3, f + 1):
        k.set(X + 3, yy, Z - 37, 'ladder[facing=south]')
        for q in (-1, 1):
            if k.empty(X + 3 + q, yy, Z - 37) and yy > 8:
                k.set(X + 3 + q, yy, Z - 37, SHEATH)
        if yy > 8 and k.empty(X + 3, yy, Z - 36):
            k.set(X + 3, yy, Z - 36, SHEATH)
    k.fill(X + 3, 3, Z - 36, X + 3, 5, Z - 36, 'air')
    k.fill(X + 1, S, z0, X + 5, S + 3, z0 + 1, 'air')
    k.flight(X + 9, y, z0 + 1, 'west', 9, 2, 'birch_stairs', 'birch_planks', None, 4)
    for x in range(X + 1, X + 7):
        k.soft(x, S + 4, z0 + 2, 'iron_bars').soft(x, S + 4, z0 - 1, 'iron_bars')
    k.soft(X + 6, S + 4, z0, 'iron_bars').soft(X + 6, S + 4, z0 + 1, 'iron_bars')


def p_taps(k, X, Z, S):
    """Cold on the left and hot on the right. The cold one has been about to drip for as long as anybody has been here."""
    for side, letter, tint in ((-1, 'C', 'blue_concrete'), (1, 'H', 'red_concrete')):
        x, z, y = X + side * 15, Z - 37, S + 4
        P = s.space(x - 14, S + 3, z - 11, x + 14, S + 45, z + 27)
        s.put(k, P, s.join(s.lathe(P, (x, y - 1, z), (x, y + 30, z), [(0, 7.4), (0.05, 7.4), (0.09, 5.6), (0.16, 4.5), (0.60, 4.2), (0.64, 5.6), (0.74, 5.6), (0.79, 3.6), (0.90, 3.0), (0.93, 4.2), (1, 3.4)])),
              lambda a, b, e: 'waxed_copper_block' if b - y in (0, 1, 18, 19, 20, 21, 28, 29) else 'waxed_cut_copper')
        inward = -side * 3.5
        s.put(k, P, s.bent(P, [(x, y + 19, z), (x + inward * 0.2, y + 24, z + 7), (x + inward * 0.6, y + 24.5, z + 15), (x + inward, y + 18, z + 21)], 3.8, 3.0), 'waxed_copper_block')
        s.put(k, P, s.drum(P, (x + inward, y + 18.6, z + 20.8), (x + inward, y + 14, z + 21.2), 4.0, 4.0), 'waxed_cut_copper')
        s.put(k, P, s.drum(P, (x + inward, y + 16, z + 21), (x + inward, y + 13.2, z + 21.2), 2.5, 2.5), INK)
        # The handle.
        top = y + 32
        for i in range(4):
            g = i * TAU / 4 + 0.35 * side
            tip = x + 8.2 * math.cos(g), top, z + 8.2 * math.sin(g)
            s.put(k, P, s.join(s.limb(P, (x, top, z), tip, 1.5), s.ball(P, tip, 2.5)), 'waxed_copper_block')
        s.put(k, P, s.egg(P, (x, top + 0.8, z), (3.9, 2.8, 3.9)), WHITE)
        for i, j in pixels(letter)[0]:
            yy = next(v for v in range(S + 44, S + 30, -1) if not k.empty(x - 1 + i, v, z - 2 + j))
            k.set(x - 1 + i, yy, z - 2 + j, tint)
        # Its letter, on a plate that looks at the basin.
        fz = z + 6
        for a in range(-7, 8):
            for b in range(-7, 8):
                d = math.hypot(a, b)
                if d < 6.6:
                    k.fill(x + a, y + 10 + b, fz - 2, x + a, y + 10 + b, fz - 1, 'waxed_cut_copper')
                    k.set(x + a, y + 10 + b, fz, tint if d > 5.2 else WHITE)
        for i, j in pixels(letter)[0]:
            k.fill(x - 2 + i * 2, y + 13 - j * 2, fz, x - 1 + i * 2, y + 14 - j * 2, fz, tint)
        if side < 0:
            dx, dz = round(x + inward), round(z + 21)
            P = s.space(dx - 5, y - 3, dz - 5, dx + 5, y + 14, dz + 5)
            s.put(k, P, s.join(s.ball(P, (dx, y + 5.0, dz), 3.6), s.drum(P, (dx, y + 6, dz), (dx, y + 13, dz), 2.9, 0.6)), lambda a, b, e: 'light_blue_stained_glass' if math.hypot(a - dx, b - y - 5, e - dz) > 1.9 else LINE)


def p_plug(k, X, Z, S):
    """The plug. It is on its chain and nobody has ever tried it."""
    a = math.radians(-28)
    cx, cz = X + 27.5 * math.cos(a), Z + 27.5 * math.sin(a)
    cy = p_bowl(27.5, S) + 4.4
    P = s.space(int(cx) - 9, S - 8, int(cz) - 9, int(cx) + 10, S + 12, int(cz) + 10)
    n = (-math.cos(a) * 0.55, 0.84, -math.sin(a) * 0.55)
    p0 = tuple(np.array((cx, cy, cz)) - np.array(n) * 1.7)
    p1 = tuple(np.array((cx, cy, cz)) + np.array(n) * 1.7)
    s.put(k, P, s.drum(P, p0, p1, 5.2, 6.4), lambda x, y, z: INK if (x + y * 2 + z) % 9 else 'gray_concrete')
    s.put(k, P, s.drum(P, p1, tuple(np.array(p1) + np.array(n) * 0.9), 3.4, 2.6), 'waxed_copper_block')
    eye = tuple(np.array(p1) + np.array(n) * 2.6)
    s.put(k, P, s.hoop(P, eye, (0.3, 0.2, 1), 1.7, 0.6), 'waxed_copper_block')
    # The chain, ball by ball, along the rim to a peg between the taps.
    pts = [eye, (X + 32, S + 5, Z - 17), (X + 26, S + 5, Z - 26), (X + 16, S + 5, Z - 31), (X + 6, S + 4.6, Z - 34), (X, S + 6, Z - 35)]
    for p, q in zip(pts, pts[1:]):
        m = max(1, int(math.dist(p, q) / 2.1))
        for i in range(m):
            t = i / m
            b = [p[j] + (q[j] - p[j]) * t for j in range(3)]
            Q = s.space(int(b[0]) - 2, int(b[1]) - 2, int(b[2]) - 2, int(b[0]) + 3, int(b[1]) + 3, int(b[2]) + 3)
            s.put(k, Q, s.ball(Q, b, 1.15), 'waxed_copper_block' if i % 2 else 'waxed_cut_copper')
    k.fill(X, S + 4, Z - 36, X, S + 8, Z - 36, 'waxed_copper_block').fill(X - 1, S + 8, Z - 36, X + 1, S + 8, Z - 36, 'waxed_copper_block')
    for x, z, y0 in ((66, 31, 22), (66, 32, 22), (66, 33, 22), (67, 31, 22), (67, 32, 22), (67, 33, 22), (19, 35, 22)):
        for y in range(y0, S + 3):
            k.soft(x, y, z, WHITE)
    # Soap, in its dish.
    P = s.space(X - 26, S + 3, Z - 46, X - 15, S + 12, Z - 24)
    s.put(k, P, s.box(P, (X - 20.5, S + 4.2, Z - 27.5), (4.6, 0.7, 3.4), 0.6), 'light_gray_concrete')
    s.put(k, P, s.box(P, (X - 20.5, S + 6.4, Z - 27.5), (3.8, 1.8, 2.7), 1.2), lambda x, y, z: 'pink_concrete' if (x + z) % 7 else 'pink_terracotta')
    flat(k, '7', X - 20, S + 8, Z - 30, 'north', 'pink_terracotta')


def p_caught(k, X, Z, S):
    """What stood on the stones that came down."""
    def spot(r, deg, up=0.0):
        a = math.radians(deg)
        return X + r * math.cos(a), p_bowl(r, S) + up, Z + r * math.sin(a)

    def inside(o, big):
        return s.space(int(o[0] - big), max(1, int(o[1] - big)), int(o[2] - big), int(o[0] + big) + 1, int(o[1] + big) + 1, int(o[2] + big) + 1)

    # A wardrobe on its back, with one door open.
    o = spot(22, 40, 4)
    P = inside(o, 11)
    Q = s.turned(P, o, 40, 24, 12)
    s.put(k, P, s.box(Q, (0, 0, 0), (3.2, 5.2, 2.3)), lambda a, b, e: 'dark_oak_planks' if (a + e) % 4 else 'stripped_dark_oak_log[axis=y]')
    s.put(k, P, s.cut(s.box(Q, (0, 0.4, 1.6), (2.2, 4.0, 1.6)), s.box(Q, (-1.6, 0, 1.8), (0.4, 5, 3))), 'red_wool')
    s.put(k, P, s.box(Q, (3.6, 0, 3.8), (0.5, 4.8, 2.0)), 'dark_oak_planks')
    # A boat.
    o = spot(25, 118, 3.4)
    P = inside(o, 13)
    Q = s.turned(P, o, 25, 6, 18)
    hull_ = s.both(s.egg(Q, (0, 1.4, 0), (3.6, 3.4, 8.2)), Q[1] - 1.6)
    s.put(k, P, hull_, lambda a, b, e: 'cc:brine_crust' if (a + b + e) % 6 == 0 else 'spruce_planks')
    s.put(k, P, s.both(s.egg(Q, (0, 2.0, 0), (2.6, 2.7, 7.0)), -(Q[1] + 0.4)), 'air')
    s.put(k, P, s.limb(Q, (0, -0.6, 1), (0, 10.5, 1), 0.6), 'stripped_spruce_log[axis=y]')
    s.put(k, P, s.both(s.box(Q, (1.8, 6.0, 1), (1.8, 3.0, 0.5)), (Q[0] + (Q[1] - 6) * 0.6 - 2.2)), 'white_wool')
    # A tree, with its roots in the air.
    o = spot(23, 172, 4)
    P = inside(o, 14)
    Q = s.turned(P, o, 100, 62, 0)
    s.put(k, P, s.limb(Q, (0, -5, 0), (0, 6, 0), 1.5, 0.9), 'cc:twicebark')
    for i in range(5):
        g = i * TAU / 5
        s.put(k, P, s.limb(Q, (0, -4.6, 0), (3.6 * math.cos(g), -7.4, 3.6 * math.sin(g)), 0.8, 0.5), 'cc:twicebark')
    s.put(k, P, s.join(s.ball(Q, (0, 8, 0), 3.8), s.ball(Q, (2.4, 6, 1), 2.6)) + s.noise(P, 2.5, 2.0), 'azalea_leaves[persistent=true]')
    # A small house that came down with its lamp on.
    o = spot(20, 232, 3.6)
    P = inside(o, 12)
    Q = s.turned(P, o, -30, 0, -14)
    roof = np.maximum(np.abs(Q[0]) * 0.9 + (Q[1] - 3.2) - 4.4, np.maximum(np.abs(Q[2]) - 4.4, 2.6 - Q[1]))
    s.put(k, P, s.box(Q, (0, 0, 0), (3.6, 3.2, 3.8)), lambda a, b, e: 'cc:wattle_daub' if (a * 2 + e) % 5 else 'spruce_planks')
    s.put(k, P, roof, 'red_terracotta')
    s.put(k, P, s.join(s.box(Q, (0, 0.4, 3.8), (1.0, 1.0, 0.8)), s.box(Q, (3.6, 0.4, 0), (0.8, 1.0, 1.0))), 'yellow_stained_glass')
    s.put(k, P, s.ball(Q, (0, 0.4, 0), 1.6), LINE)
    # A tent, a clock with no hands left, a lamp from a street and a chair.
    o = spot(26, 292, 2.6)
    P = inside(o, 9)
    Q = s.turned(P, o, 10, 0, 16)
    s.put(k, P, s.lathe(Q, (0, -2, 0), (0, 6.4, 0), [(0, 4.6), (0.45, 3.4), (0.5, 3.7), (1, 0.4)]), lambda a, b, e: 'cc:canvas_red' if int(math.degrees(math.atan2(e - o[2], a - o[0])) + 180) // 30 % 2 else WHITE)
    o = spot(16, 335, 3.4)
    P = inside(o, 7)
    Q = s.turned(P, o, 60, 38, 0)
    d = np.hypot(Q[0], Q[1])
    s.put(k, P, np.maximum(d - 4.0, np.abs(Q[2]) - 0.8), WHITE)
    s.put(k, P, np.maximum(np.abs(d - 3.7) - 0.6, np.abs(Q[2]) - 1.2), 'waxed_copper_block')
    o = spot(14, 80, 2)
    P = inside(o, 10)
    Q = s.turned(P, o, 20, 30, 20)
    s.put(k, P, s.limb(Q, (0, -2, 0), (0, 6.4, 0), 0.6), 'cc:lode_rock')
    s.put(k, P, s.ball(Q, (0, 7, 0), 1.4), AMBER)
    o = spot(15, 205, 2.2)
    P = inside(o, 7)
    Q = s.turned(P, o, 140, 20, 30)
    s.put(k, P, s.join(s.box(Q, (0, 0, 0), (1.9, 0.6, 1.9)), s.box(Q, (0, 2.4, -1.7), (1.9, 2.4, 0.6))), 'cherry_planks')
    for a, b in ((-1.5, -1.5), (1.5, -1.5), (-1.5, 1.5), (1.5, 1.5)):
        s.put(k, P, s.limb(Q, (a, 0, b), (a, -2.6, b), 0.55), 'cherry_planks')
    # A duck. It is the only thing here that was made for this.
    o = spot(27, 8, 3.6)
    P = inside(o, 11)
    Q = s.turned(P, o, 70, 0, 22)
    s.put(k, P, s.join(s.egg(Q, (0, 0, 0), (3.8, 3.1, 5.0)), s.limb(Q, (0, 1, -3.4), (0, 3.0, -5.6), 1.6, 0.6)), 'yellow_concrete')
    s.put(k, P, s.ball(Q, (0, 4.6, 2.6), 2.7), 'yellow_concrete')
    s.put(k, P, s.egg(Q, (0, 4.2, 5.6), (1.5, 0.7, 1.6)), 'orange_concrete')
    for i in (-1, 1):
        s.put(k, P, s.ball(Q, (i * 1.9, 5.3, 4.3), 0.8), INK)


def p_plank(k, X, Z, S):
    """The way down over the enamel, for those who sort."""
    y0, y1 = S - 12, S + 3
    for z in range(Z + 6, Z + 38):
        r = z - Z
        y = min(y1, round(p_bowl(r, S)) + (1 if r < 31 else 0)) if r < 33 else y1
        run = max(round(p_bowl(q, S)) + 1 for q in range(6, min(r, 31) + 1)) if r < 32 else y1
        y = max(y, run) if r < 33 else y1
        for x in (X - 1, X, X + 1):
            k.fill(x, y + 1, z, x, S + 6, z, 'air')
            k.set(x, y, z, 'birch_planks')
            if r < 33:
                for yy in range(round(p_bowl(r, S)) + 1, y):
                    k.set(x, yy, z, 'birch_planks')
        for x in (X - 2, X + 2):
            if r < 33 and z % 4 == 2:
                k.fill(x, round(p_bowl(r, S)) + 1, z, x, y + 1, z, 'stripped_birch_log[axis=y]').set(x, y + 2, z, LAMP if z % 8 == 2 else 'birch_fence')
                k.fill(x, y + 3, z, x, S + 6, z, 'air')
    last = None
    for z in range(Z + 6, Z + 34):
        y = max(v for v in range(1, S + 5) if not k.empty(X, v, z))
        if last is not None and y > last:
            for x in (X - 1, X, X + 1):
                k.set(x, y, z, 'birch_stairs[facing=south]')
        last = y
    # Up to the rim from outside.
    for i, z in enumerate(range(Z + 37, Z + 41)):
        for x in range(X - 2, X + 3):
            k.fill(x, S - 1, z, x, S + 2 - i, z, WHITE)
            if i < 4:
                k.set(x, S + 3 - i, z, 'smooth_quartz_stairs[facing=north]')
                k.fill(x, S + 4 - i, z, x, S + 7, z, 'air')
    k.fill(X - 3, S + 1, Z + 37, X - 3, S + 3, Z + 38, WHITE).fill(X + 3, S + 1, Z + 37, X + 3, S + 3, Z + 38, WHITE)
    k.lamp(X - 4, S + 4, Z + 35, 4, 'iron_bars', None, LAMP, PLATE).lamp(X + 4, S + 4, Z + 35, 4, 'iron_bars', None, LAMP, PLATE)
    k.note(X + 3, S + 4, Z + 36, 'The Plughole', 'Nothing is to be put down here. Everything has been.', 'It went round for a year before it stopped. We heard every piece of it.', facing='south')
    k.stand(X + 5, S + 4, Z + 34, 180, 'as_specified')


def p_ground(k, X, Z, S):
    k.yard(X, Z, 41, 2.4, {'cc:sigma_slab': 6, 'cc:formwork': 2, 'cc:gantry_plate': 1}, 1.1)
    k.path([(X, Z + 41), (X, Z + 39)], 7, {'cc:gantry_plate': 3, 'cc:formwork': 2}, S)
    # The boots. All of them are for the right foot.
    for i in range(12):
        a = math.radians(98 + i * 6)
        x, z = round(X + 40.0 * math.cos(a)), round(Z + 40.0 * math.sin(a))
        dx, dz = round(math.cos(a)), round(math.sin(a))
        tint = ('black', 'brown', 'black', 'gray')[i % 4]
        if all(k.empty(x + dx * j, S + 1, z + dz * j) and not k.empty(x + dx * j, S, z + dz * j) for j in (0, 1)):
            k.set(x, S + 1, z, tint + '_wool').set(x, S + 2, z, tint + '_carpet').set(x + dx, S + 1, z + dz, tint + '_wool_slab')


def draw(c):
    gate_book(c)
    corridor_b(c)
    control_desk(c)
    startup_hall(c)
    plughole(c)
