"""The places of The Doors (D2). There is one front door, painted twice, and every other door leads to it. The crew went through the first one to look and they are all still
inside, one door over.

The Wardrobe is the issue cabinet for field coats, as high as a church. Through its back one comes into the same wardrobe, half as big, and through the back of that into the
same again.
"""

import math

import numpy as np

import sculpt as s
from places_forms import letters, pixels, winding
from places_local import helix
from places_rustsea import grit
from places_static import Raster, free, husk, towards
from places_surface import sweep

TAU = math.tau
TURF, SILL, TIMBER, HATCH = 'cc:doormat_turf', 'cc:sill_stone', 'cc:jamb_timber', 'cc:hatch_plate'
WOOD = {'cc:jamb_timber': 6, 'spruce_planks': 2}
DARK = {'dark_oak_planks': 5, 'stripped_dark_oak_wood': 2}
PALE = {'birch_planks': 4, 'stripped_birch_wood': 2}
STONE = {'cc:sill_stone': 6, 'smooth_sandstone': 1}
BRASS, GREEN = 'waxed_cut_copper', 'waxed_oxidized_copper'
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'


class Field(Raster):
    """A drawing in the turf of the Doors."""

    def earth(self, x, y, z):
        return TURF if y >= self.level - 1 else SILL

    def dune(self, cx, cz, rx, rz, h, turn=0.0, ripple=0.1, paint=None):
        return super().dune(cx, cz, rx, rz, h, turn, ripple, paint or TURF)

    def yard(self, cx, cz, r, wave=2.2, paint=None, seed=0.0):
        return super().yard(cx, cz, r, wave, paint or TURF, seed)

    def settle(self, root=5, block=SILL):
        return super().settle(root, block)


# a door of any size

def six(w, h):
    """The panels of a front door: where each begins and ends across and up."""
    e, m = max(2.0, w * 0.14), max(1.5, w * 0.1)
    a, b = w / 2 - m / 2, w / 2 + m / 2
    rows = ((e * 1.3, h * 0.36), (h * 0.36 + e * 1.2, h * 0.76), (h * 0.76 + e * 0.8, h - e))
    return [(u0, v0, u1, v1, 'panel') for v0, v1 in rows for u0, u1 in ((e, a), (b, w - e))]


class Leaf:
    """A door with everything that belongs to one, as big and as crooked as one likes. at is the foot of its hinge, yaw where it runs to from there. u goes from the hinge to
    the knob, v up and n out of its face."""

    def __init__(self, at, yaw, w, h, pitch=0.0, roll=0.0, thick=1.0):
        self.at, self.w, self.h, self.turn = at, w, h, (yaw, pitch, roll)
        self.axes = s.basis(yaw, pitch, roll)
        self.core = 0.5 * sum(abs(v) for v in self.axes[2]) + 0.02
        self.half = self.core + thick

    def spot(self, u, v, n=0.0):
        """The cell at a place on the door."""
        return tuple(round(self.at[i] + u * self.axes[0][i] + v * self.axes[1][i] + n * self.axes[2][i]) for i in range(3))

    def point(self, u, v, n=0.0):
        return tuple(self.at[i] + u * self.axes[0][i] + v * self.axes[1][i] + n * self.axes[2][i] for i in range(3))

    def space(self, k, more=4):
        ends = [self.point(u, v, n) for u in (0, self.w) for v in (0, self.h) for n in (-self.half, self.half)]
        lo = [max(0, math.floor(min(p[i] for p in ends)) - more) for i in range(3)]
        hi = [min(k.size[i] - 1, math.ceil(max(p[i] for p in ends)) + more) for i in range(3)]
        return s.space(*lo, *hi)

    def frame(self, P):
        return s.turned(P, self.at, *self.turn)

    def lay(self, k, paint, panels=None, holes=(), soft=False, knob='gold_block', plate='waxed_cut_copper', number=None, ink='gold_block', letter=True, hinges='waxed_exposed_copper', knob_v=0.44, back=None):
        """paint is (stiles, panels, the line round a panel). back is the same for the other face, when that is painted otherwise."""
        P = self.space(k)
        u, v, n = self.frame(P)
        w, h = self.w, self.h
        inside = (u >= -0.5) & (u <= w + 0.5) & (v >= -0.5) & (v <= h + 0.5) & (np.abs(n) <= self.half)
        x0, y0, z0 = (int(P[i][0, 0, 0]) for i in range(3))
        panels = six(w, h) if panels is None else panels
        lay = k.soft if soft else k.set
        glyphs, wide = pixels(str(number)) if number is not None else ((), 0)
        glyphs = set(glyphs)
        size = 2 if number is not None and w >= wide * 2 + 8 and h > 26 else 1
        for a, b, c in np.argwhere(inside):
            uu, vv, nn = float(u[a, b, c]), float(v[a, b, c]), float(n[a, b, c])
            if any(m[0] <= uu <= m[2] and m[1] <= vv <= m[3] for m in holes):
                continue
            main, field, line = back if back and nn < 0 else paint
            block = main
            for m in panels:
                if m[0] <= uu <= m[2] and m[1] <= vv <= m[3]:
                    edge = min(uu - m[0], m[2] - uu, vv - m[1], m[3] - vv)
                    kind = m[4]
                    if kind == 'panel':
                        if edge < 1.0:
                            block = line if abs(nn) <= self.core + 0.35 else None
                        else:
                            block = field if abs(nn) <= self.core or (edge > 2.2 and m[2] - m[0] > 7) else None
                    else:
                        block = line if edge < 1.0 and abs(nn) <= self.core + 0.6 else kind if abs(nn) <= self.core else None
                    break
            if glyphs and self.half - 1.0 < abs(nn):
                i = (uu - (w - wide * size) / 2) / size if nn > 0 else ((w + wide * size) / 2 - uu) / size
                j = (h * 0.76 - (h * 0.0) - vv) / size
                if (math.floor(i), math.floor(j)) in glyphs and i >= 0 and j >= 0:
                    block = ink
            if block:
                lay(int(a) + x0, int(b) + y0, int(c) + z0, block)
        if letter:
            v0 = h * 0.40
            for i in range(-3, 4):
                for side in (-1, 1):
                    q = self.spot(w / 2 + i, v0, side * (self.half - 0.3))
                    k.set(*q, 'black_concrete' if abs(i) < 3 else plate)
                    k.set(*self.spot(w / 2 + i, v0 + 1, side * (self.half - 0.3)), plate)
        if knob:
            r = max(1.05, min(2.4, w * 0.105))
            for side in (-1, 1):
                c = self.point(w - max(1.6, w * 0.1), h * knob_v, side * (self.half + r * 0.75))
                s.put(k, P, s.join(s.ball(P, c, r), s.limb(P, c, self.point(w - max(1.6, w * 0.1), h * knob_v, 0), 0.7)), knob)
                if plate:
                    for j in range(-round(r) - 1, round(r) + 2):
                        q = self.spot(w - max(1.6, w * 0.1), h * knob_v + j - r, side * (self.half - 0.3))
                        k.set(*q, plate)
                    k.set(*self.spot(w - max(1.6, w * 0.1), h * knob_v - r * 2, side * (self.half - 0.3)), 'black_concrete')
        if hinges:
            for f in (0.14, 0.84):
                for j in range(-1, 2):
                    for side in (-1, 1):
                        k.set(*self.spot(0, h * f + j, side * self.half), hinges)
        return self


# the Wardrobe

PAPER = ('pink_terracotta', 'white_terracotta', 'white_terracotta')
DRAB = {'green_terracotta': 5, 'green_wool': 2, 'lime_terracotta': 1}
RED = {'red_wool': 7, 'red_concrete': 2}


def papered(x, y, z):
    """The lining of a wardrobe: old wallpaper with a stripe in it."""
    return PAPER[(x + z) % 3] if (x * 7 + y * 5) % 23 else 'white_terracotta'


def coat(k, hook, yaw, long, half, thick, main, fold, lining='white_terracotta', button='gold_block', sleeve=(0.7, 0.7), swing=(1.8, 1.8), hollow=False, tag=None, belt=None, pocket=True):
    """A coat on a hanger. hook is the middle of its shoulders at the top, yaw the way its buttons look. sleeve says how long each arm is of the whole and swing how far it stands off."""
    Q0 = [hook[0], hook[1] - long / 2, hook[2]]
    far = half + 6
    P = s.space(max(0, int(hook[0] - far) - 1), max(0, int(hook[1] - long) - 3), max(0, int(hook[2] - far) - 1), min(k.size[0] - 1, int(hook[0] + far) + 2), min(k.size[1] - 1, int(hook[1]) + 4),
                min(k.size[2] - 1, int(hook[2] + far) + 2))
    n, up, w = s.turned(P, hook, yaw)
    v = -up
    q = half / 6.6
    fall = np.maximum(np.abs(w) - 2.0 * q, 0) * 0.32
    edge = np.interp(v, (0, long * 0.12, long * 0.4, long), (half, half * 0.98, half * 0.93, half * 1.26))
    deep = np.interp(v, (0, long * 0.15, long), (thick * 0.62, thick, thick * 1.12)) + 0.38 * np.sin(w * 1.5 / max(0.6, q)) * np.clip(v / long, 0, 1)
    hem = long + 0.5 * np.sin(w * 0.9)
    body = s.both((np.abs(w) - edge) * 0.95, np.abs(n) - deep, fall - v, v - hem)
    d = body
    for i, side in enumerate((-1, 1)):
        a = s.limb([n, up, w], (0, -1.9 * q - 0.6, side * (half - 0.9 * q)), (0.4 * q, -long * sleeve[i], side * (half + swing[i])), 1.75 * q + 0.2, 1.6 * q + 0.1)
        d = s.join(d, a)
    collar = s.both(s.join(s.hoop([n, up, w], (0, 0.6 * q, 0), (0, 1, 0), 2.3 * q, 0.62 + 0.2 * q, 1.5 * q)), 0 - np.zeros_like(n) - 9)
    d = s.join(d, collar)
    keep = d.copy()
    x0, y0, z0 = (int(P[i][0, 0, 0]) for i in range(3))
    inner = s.both((np.abs(w) - edge + 1.3), np.abs(n) - deep + 1.25, fall - v + 1.4, v - long + (-2 if hollow else 1.0))
    for a, b, c in np.argwhere(d <= 0):
        x, y, z = int(a) + x0, int(b) + y0, int(c) + z0
        nn, vv, ww = float(n[a, b, c]), float(v[a, b, c]), float(w[a, b, c])
        if hollow and inner[a, b, c] <= 0:
            k.set(x, y, z, 'air')
            continue
        block = main
        crease = math.sin(ww * 1.5 / max(0.6, q)) * min(1, vv / long * 1.6)
        if crease < -0.62:
            block = fold
        front = nn > 0 and body[a, b, c] <= 0
        lapel = max(0.0, long * 0.30 - vv) * 0.16
        if front and abs(ww) < lapel and vv > 0.5:
            block = lining
        elif front and abs(ww) < 0.55:
            block = fold
        elif front and lapel <= abs(ww) < lapel + 1.3 and vv < long * 0.32:
            block = fold
        if vv < 0.4 and abs(ww) < 3.4 * q:
            block = fold
        if belt and abs(vv - long * 0.46) < 0.9 * q and body[a, b, c] <= 0:
            block = belt
        if front and pocket and q > 0.5 and abs(vv - long * 0.60) < 0.8 and 2.2 * q < abs(ww) < 5.2 * q:
            block = fold
        if vv > hem[a, b, c] - 1.0 and nn < deep[a, b, c] - 1.4:
            block = lining if not hollow else block
        k.set(x, y, z, block)
    axes = s.basis(yaw)

    def spot(nn, vv, ww):
        return tuple(round(hook[i] + nn * axes[0][i] - vv * axes[1][i] + ww * axes[2][i]) for i in range(3))
    if button and q > 0.5:
        for t in range(3 if q < 0.9 else 5):
            vv = long * (0.34 + 0.115 * t)
            k.set(*spot(thick + 0.45, vv, 1.6 * q), button)
    if tag:
        for i in range(-1, 2):
            for j in range(4):
                k.set(*spot(thick + 0.6, long * 0.30 + j, -2.6 * q - 1 + i), tag if j or i == 0 else 'birch_planks')
    return P, keep, spot


def hanger(k, x, y, z, across, half, top, wood='stripped_birch_wood', wire='iron_block'):
    """The wooden yoke in a coat and the hook that goes up to top. across is 'x' or 'z'."""
    for i in range(-round(half) + 1, round(half)):
        dx, dz = (i, 0) if across == 'x' else (0, i)
        k.set(x + dx, y - round(abs(i) * 0.32) + 1, z + dz, wood)
    for yy in range(y + 2, top + 1):
        k.set(x, yy, z, wire)


def cabinet(k, x0, z0, S, h0, W, D, H, B, mid, C, crest=0, near=1, feet=True, back=True):
    """A wardrobe without its doors. x0 is its left side, z0 its front, h0 the height of the board one stands on, W, D and H how wide, deep and high it is inside and out, B how far
    it goes on under the board, mid the two sides of the wall between its halves and C how high the cornice is."""
    x1, z1 = x0 + W - 1, z0 + D - 1
    t = 2 if W > 30 else 1
    y0, top = S + h0, S + h0 + H + 1
    low = y0 - B
    e = 3 if W > 30 else 1

    def side(y, z):
        """Where the sides are drawn in."""
        if t == 1:
            return False
        zz, yy = z - z0, y - low
        return 2 <= zz % ((D - 2) // 2) <= (D - 2) // 2 - 1 and zz < D - 2 and yy % 11 not in (0, 1) and y < top - 1

    for y in range(low + e + (1 if feet and t == 2 else 0), top + 1):
        for z in range(z0, z1 + 1):
            for x, inner in ((x0, x0 + t - 1), (x1, x1 - t + 1)):
                if side(y, z):
                    k.set(inner, y, z, WOOD if (y + z) % 5 else 'spruce_planks')
                else:
                    for q in range(min(x, inner), max(x, inner) + 1):
                        k.set(q, y, z, DARK)
        if back:
            for x in range(x0, x1 + 1):
                for z in range(z1 - t + 1, z1 + 1):
                    k.set(x, y, z, DARK if t == 1 or x - x0 < 3 or x1 - x < 3 or (x - x0) % 10 in (0, 1) or (y - low) % 11 in (0, 1) else WOOD)
    # The lining.
    for y in range(y0 + 1, top):
        for x in range(x0 + t, x1 - t + 1):
            if t == 2:
                k.set(x, y, z1 - 1, papered(x, y, 0))
    # The board one stands on, the one over it and the wall between the halves.
    k.fill(x0, y0, z0, x1, y0, z1, DARK)
    k.fill(x0 + t, y0, z0 + t, x1 - t, y0, z1 - t, {'spruce_planks': 5, 'cc:jamb_timber': 2})
    k.fill(x0, top, z0, x1, top, z1, DARK)
    if mid:
        k.fill(mid[0], y0 + 1, z0 + 1, mid[1], top - 1, z1 - t, WOOD)
    # The posts at the front.
    for x, w in ((x0, 1), (x1, -1)):
        for y in range(low + (e if feet else 0), top + 1):
            for i in range(e):
                k.set(x + w * i, y, z0, DARK)
            if t == 2:
                ring = (y - low) % 8 == 0
                for i in range(e):
                    if ring or i == 1:
                        k.set(x + w * i, y, z0 - 1, 'stripped_dark_oak_wood' if not ring else 'waxed_cut_copper')
    # The cornice grows outward row by row.
    for i in range(C):
        o = min(i + 1, 3) if W > 30 else 1 if i else 0
        y = top + 1 + i
        k.fill(max(0, x0 - o), y, z0 - o, min(k.size[0] - 1, x1 + o), y, z1 + (min(o, 1) if back else 0), 'dark_oak_planks' if i % 2 == 0 or W < 12 else WOOD)
        if W > 30 and i == 1:
            for x in range(x0 - o, x1 + o + 1, 2):
                k.set(x, y, z0 - o - 1, 'stripped_dark_oak_wood')
    # Feet like buns.
    if feet:
        r = B * 0.215 if W > 30 else 1.2
        for x in (x0 + r, x1 - r):
            for z in (z0 + r, z1 - r):
                if t == 2:
                    Q = s.space(int(x - r) - 1, low - 1, int(z - r) - 1, int(x + r) + 1, low + e + 2, int(z + r) + 1)
                    s.put(k, Q, s.both(s.egg(Q, (x, low + r * 0.8, z), (r + 0.5, r, r + 0.5)), low - Q[1]), DARK)
    return top + C


def crest(k, X, y, z, half, high, deep=3):
    """What stands in the middle of a cornice: two scrolls that never meet and a keyhole between them."""
    for x in range(X - half, X + half + 1):
        u = abs(x - X) / half
        top = high * (0.30 + 0.70 * (0.5 + 0.5 * math.cos(math.pi * min(1, max(0, (u - 0.28) / 0.72))))) if u > 0.28 else 0
        for i in range(deep):
            for h in range(round(top) + 1 if top else 0):
                k.set(x, y + h, z + i, 'dark_oak_planks' if h >= round(top) - 1 or i == 0 and h == 0 else WOOD)
    r = 2.6
    P = s.space(X - half, y, z - 2, X + half, y + high + 9, z + deep + 1)
    for side in (-1, 1):
        s.put(k, P, s.drum(P, (X + side * half * 0.34, y + high - 0.5, z - 1), (X + side * half * 0.34, y + high - 0.5, z + deep), r), DARK)
        s.put(k, P, s.drum(P, (X + side * half * 0.34, y + high - 0.5, z - 1.6), (X + side * half * 0.34, y + high - 0.5, z - 0.5), 1.1), 'waxed_cut_copper')
    s.put(k, P, s.join(s.drum(P, (X, y + high * 0.72 + 3.6, z), (X, y + high * 0.72 + 3.6, z + deep - 1), 3.3), s.box(P, (X, y + high * 0.4, z + deep / 2 - 0.5), (1.9, high * 0.42, deep / 2), 0.3)), 'waxed_cut_copper')
    s.put(k, P, s.join(s.drum(P, (X, y + high * 0.72 + 3.8, z - 1), (X, y + high * 0.72 + 3.8, z + deep + 1), 1.2), s.box(P, (X, y + high * 0.72 + 1.6, z + 1), (0.55, 1.8, 4))), 'air')


def suitcase(k, x0, y0, z0, x1, y1, z1, hide, strap='dark_oak_planks', handle='north', lid=0, metal='waxed_cut_copper'):
    """A suitcase that lies on its side: rounded edges, two straps, brass corners and a line where it opens."""
    P = s.space(x0, y0, z0, x1, y1, z1)
    c, half = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2 + 0.5, (y1 - y0) / 2 + 0.5, (z1 - z0) / 2 + 0.5)
    seam = y1 - max(1, (y1 - y0) // 3)
    long = 'x' if x1 - x0 >= z1 - z0 else 'z'
    a0, a1 = (x0, x1) if long == 'x' else (z0, z1)
    n = a1 - a0 + 1

    def paint(x, y, z):
        a = (x if long == 'x' else z) - a0
        corner = (x in (x0, x1)) + (y in (y0, y1)) + (z in (z0, z1))
        if corner >= 2 and min(a, n - 1 - a) < 2 and y1 - y0 > 3:
            return metal
        if n > 7 and (abs(a - n * 0.22) < 0.9 or abs(a - n * 0.78 + 0.5) < 0.9):
            return strap
        if y == seam:
            return 'black_concrete' if (x + z) % 7 else metal
        return hide
    s.put(k, P, s.box(P, c, half, 1.0), paint)
    if handle:
        dx, dz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[handle]
        x, z = (round(c[0]), z0 - 1 if dz < 0 else z1 + 1) if dz else (x0 - 1 if dx < 0 else x1 + 1, round(c[2]))
        for i in (-1, 0, 1):
            k.set(x + (i if dz else 0), seam - 1, z + (i if dx else 0), strap)
    return seam


def wardrobe(c):
    k = Field(c.build('doors_wardrobe', (76, 74, 78), 'the issue cabinet for field coats, as high as a church, with the one coat too many hung on its door. Through its back one comes into the same wardrobe '
                      'half as big, through the back of that into the same again, and every coat has been out that way'), 6)
    S = 6
    # The big one.
    top = cabinet(k, 19, 32, S, 14, 43, 18, 31, 14, (41, 42), 5)
    k.fill(21, S + 15, 32, 40, S + 45, 34, 'air')
    wardrobe_drawer(k, S)
    Leaf((20, S + 15, 31), -90, 19.4, 30).lay(k, (DARK, WOOD, 'waxed_cut_copper'), [(3, 3, 16.4, 10, 'panel'), (3, 13, 16.4, 27, 'panel')], knob='waxed_cut_copper', plate=None, letter=False, knob_v=0.40)
    Leaf((41, S + 15, 32), 0, 19, 30).lay(k, (DARK, WOOD, 'waxed_cut_copper'), [(3, 3, 16, 10, 'panel'), (3, 13, 16, 27, 'panel')], knob=None, plate=None, letter=False, hinges=None)
    crest(k, 40, top + 1, 29, 9, 7)
    wardrobe_mirror(k, S)
    wardrobe_nest(k, S)
    wardrobe_coats(k, S, top)
    wardrobe_shelves(k, S)
    wardrobe_top(k, S, top)
    wardrobe_yard(k, S)
    k.settle()


def wardrobe_drawer(k, S):
    """The wide drawer at the foot. It was pulled out for a scarf and never pushed back."""
    k.fill(22, S + 7, 23, 58, S + 7, 47, {'spruce_planks': 5, 'cc:jamb_timber': 2})
    k.fill(23, S + 8, 23, 57, S + 13, 47, 'air')
    for z in range(23, 48):
        for y in range(S + 7, S + 14):
            for x in (22, 58):
                k.set(x, y, z, WOOD if z < 32 else DARK)
    k.fill(22, S + 8, 48, 58, S + 13, 48, WOOD)
    for x in range(21, 60):
        for y in range(S + 6, S + 15):
            edge = min(x - 21, 59 - x, y - S - 6, S + 14 - y)
            k.set(x, y, 22, WOOD)
            k.set(x, y, 21, 'waxed_cut_copper' if edge == 1 else DARK if edge == 0 or edge > 1 and (x - 21) % 13 == 6 else WOOD if edge > 1 else DARK)
    for X in (30, 50):
        for i in range(-3, 4):
            k.set(X + i, S + 11, 20, 'waxed_cut_copper')
            if abs(i) == 3:
                k.set(X + i, S + 10, 20, 'waxed_cut_copper')
                k.set(X + i, S + 9, 20, 'waxed_cut_copper')
            else:
                k.set(X + i, S + 8, 19, 'waxed_cut_copper')
        for i in (-3, 3):
            k.set(X + i, S + 8, 19, 'waxed_cut_copper')
            k.set(X + i, S + 8, 20, 'waxed_cut_copper')


def wardrobe_mirror(k, S):
    """The glass on the inside of the open door. It shows a field with a red door in it, and that field is not the one in front of it."""
    for z in range(15, 28):
        for h in range(29, 41):
            a, b = (z - 21) / 6.4, (h - 35) / 6.4
            d = a * a + b * b
            if d > 1.12:
                continue
            if d > 0.80:
                block = 'waxed_cut_copper'
            elif abs((z - 21) + (h - 35) - 3) < 1:
                block = 'white_concrete'
            elif h < 33:
                block = 'lime_terracotta'
            elif abs(z - 18) < 1 and h < 36:
                block = 'red_concrete'
            else:
                block = 'smooth_sandstone'
            k.set(22, S + h, z, block)


def wardrobe_nest(k, S):
    """The same wardrobe in the back of the first one, and in the back of that, and in the back of that. The boards one stands on are all on one level."""
    f = S + 15
    k.fill(21, f, 48, 40, S + 33, 49, 'air')
    k.fill(21, S + 14, 48, 40, S + 14, 50, DARK)
    t2 = cabinet(k, 21, 50, S, 14, 19, 8, 14, 6, (30, 30), 3, feet=False)
    k.fill(22, S + 8, 51, 38, S + 13, 56, 'spruce_planks')
    for x in range(21, 41):
        for y in range(f, S + 34):
            if k.empty(x, y, 50) or y > t2:
                k.set(x, y, 49, papered(x, y, 0))
    k.set(40, S + 15, 49, WOOD)
    k.fill(22, f, 50, 29, S + 28, 50, 'air')
    crest_small(k, 30, t2 + 1, 49, 4)
    Leaf((22, f, 49), -90, 7.4, 13, thick=0.0).lay(k, (DARK, WOOD, 'waxed_cut_copper'), [(1.6, 2, 5.9, 5, WOOD), (1.6, 7, 5.9, 11.6, 'light_blue_stained_glass')], knob=None, letter=False, hinges=None)
    Leaf((31, f, 50), 0, 7, 13, thick=0.0).lay(k, (DARK, WOOD, 'waxed_cut_copper'), [(1.6, 2, 5.6, 5, WOOD), (1.6, 7, 5.6, 11.6, WOOD)], knob=None, letter=False, hinges=None)
    coat(k, (34.5, S + 27, 48), -90, 11, 2.9, 1.1, RED, 'red_concrete', button='gold_block', sleeve=(0.75, 0.75), swing=(0.9, 0.9), pocket=False)
    # Its back is the front of the third.
    k.fill(22, f, 57, 29, S + 22, 57, 'air')
    t3 = cabinet(k, 22, 58, S, 14, 8, 4, 6, 3, (26, 26), 1, feet=False)
    k.fill(23, S + 11, 58, 28, S + 13, 60, 'spruce_planks')
    k.fill(23, f, 58, 25, S + 20, 58, 'air')
    k.fill(27, f, 58, 28, S + 20, 58, WOOD)
    k.set(27, S + 17, 57, 'red_wool').set(28, S + 17, 57, 'red_wool').set(27, S + 18, 57, 'red_wool').set(28, S + 18, 57, 'red_wool').set(27, S + 16, 57, 'red_wool').set(28, S + 16, 57, 'red_wool')
    k.set(27, S + 19, 57, 'red_carpet').set(28, S + 19, 57, 'red_carpet')
    # And the fourth is as big as a wardrobe is.
    k.fill(23, f, 61, 26, S + 18, 61, 'air')
    k.fill(22, S + 14, 61, 29, S + 14, 61, DARK)
    k.fill(23, S + 14, 62, 26, S + 14, 64, DARK)
    for z in (62, 63, 64):
        for y in range(f, S + 18):
            k.set(23, y, z, DARK).set(26, y, z, DARK)
    k.fill(23, S + 18, 62, 26, S + 18, 64, DARK)
    k.fill(24, S + 19, 62, 25, S + 19, 64, 'dark_oak_slab')
    k.fill(24, f, 62, 25, S + 17, 64, 'air')
    k.door(25, f, 62, 'north', 'dark_oak_door')
    k.set(25, S + 17, 62, DARK)
    k.set(25, S + 17, 64, DARK).set(25, S + 16, 64, DARK).set(25, f, 64, DARK)
    k.stand(25, f, 63, 180, 'doorframe')
    # The coats that belong to somebody, small and smaller.
    for i, x in enumerate((22, 24, 26, 28)):
        k.set(x, S + 27, 54, 'waxed_cut_copper')
        for z in range(52, 56):
            for y in range(S + 22, S + 27):
                if y < S + 26 or 53 <= z <= 54:
                    k.set(x, y, z, 'green_wool' if (y + z) % 4 else 'green_terracotta')
    k.fill(22, S + 27, 54, 29, S + 27, 54, 'waxed_cut_copper')
    for x in (23, 25):
        k.set(x, S + 20, 60, 'green_wool').set(x, S + 19, 60, 'green_wool')
    k.set(24, S + 20, 60, 'waxed_cut_copper')
    luggage(k, S)


def crest_small(k, X, y, z, half):
    for i in range(-half, half + 1):
        k.set(X + i, y, z, 'dark_oak_planks')
        if 1 <= abs(i) <= half - 1:
            k.set(X + i, y + 1, z, 'dark_oak_planks')
    k.set(X, y + 1, z, 'waxed_cut_copper').set(X, y + 2, z, 'waxed_cut_copper')


def luggage(k, S):
    """What the small ones stand on: a trunk, a case and a smaller case. The trunk is the lost property."""
    suitcase(k, 16, S + 1, 50, 44, S + 7, 72, {'brown_terracotta': 5, 'cc:jamb_timber': 1}, 'dark_oak_planks', None)
    suitcase(k, 19, S + 8, 58, 36, S + 10, 71, {'yellow_terracotta': 5, 'orange_terracotta': 1}, 'brown_terracotta', None)
    suitcase(k, 21, S + 11, 62, 31, S + 14, 70, {'cyan_terracotta': 5, 'light_blue_terracotta': 1}, 'dark_oak_planks', None)
    k.fill(18, S + 2, 52, 42, S + 6, 70, 'air')
    k.fill(18, S + 1, 52, 42, S + 1, 70, {'spruce_planks': 4, 'cc:jamb_timber': 2})
    for x in (24, 36):
        for z in (57, 65):
            k.fill(x, S + 2, z, x, S + 6, z, 'stripped_dark_oak_log[axis=y]')
    # The way in stands open on the side away from the big door.
    k.fill(43, S + 2, 60, 44, S + 4, 62, 'air')
    k.fill(43, S + 1, 60, 44, S + 1, 62, 'spruce_planks')
    k.set(45, S + 1, 60, 'spruce_stairs[facing=west]').set(45, S + 1, 61, 'spruce_stairs[facing=west]').set(45, S + 1, 62, 'spruce_stairs[facing=west]')
    # The way down from the last wardrobe, case by case.
    folded(k, 51, S + 1, 66, 'west', 7, 3)
    folded(k, 39, S + 8, 66, 'west', 3, 3)
    folded(k, 35, S + 11, 66, 'west', 4, 3)
    for z in range(65, 70):
        k.soft(21, S + 15, z, 'dark_oak_fence')
    for x in range(22, 31):
        k.soft(x, S + 15, 70, 'dark_oak_fence')
    k.set(21, S + 16, 70, LAMP).soft(21, S + 15, 70, 'dark_oak_fence')
    k.loot(23, S + 15, 69, 'north', 'doors_wardrobe', 'chest')
    k.note(27, S + 15, 69, 'Coat Check', 'The cabinet is for field coats. Every coat is accounted for. There is one more coat than there were people.',
           'I hung mine on the rail and went out by the back. It was the same room. I came in and hung my coat up again. The window was on the other side.',
           'I went on through the back until the wardrobe was my size. After that it was smaller than I am, so I stopped. The front door is out here as well. It is red. Under the red it is green.', facing='north')
    front_door(k, 29, S + 15, 63)


def front_door(k, x, f, z):
    """The one all the others lead to, as big as a door is. Whoever opens the red one has the green one behind it, and behind that is the wardrobe again."""
    for a in (x - 1, x + 1):
        k.fill(a, f, z, a, f + 2, z, SILL).fill(a, f, z - 1, a, f + 2, z - 1, TIMBER)
    k.fill(x - 1, f + 3, z, x + 1, f + 3, z, SILL).fill(x - 1, f + 3, z - 1, x + 1, f + 3, z - 1, TIMBER)
    k.door(x, f, z, 'south', 'mangrove_door').door(x, f, z - 1, 'south', 'waxed_oxidized_copper_door')
    k.set(x, f + 2, z, 'yellow_stained_glass').set(x, f + 2, z - 1, SHUT_IN)
    k.set(x - 1, f + 4, z, 'smooth_sandstone_stairs[facing=east]').set(x, f + 4, z, 'smooth_sandstone').set(x + 1, f + 4, z, 'smooth_sandstone_stairs[facing=west]').set(x, f + 5, z, 'smooth_sandstone_slab')
    k.fill(x - 1, f + 4, z - 1, x + 1, f + 4, z - 1, 'smooth_sandstone_slab').fill(x - 1, f + 3, z + 1, x + 1, f + 3, z + 1, 'smooth_sandstone_slab')
    k.set(x + 1, f + 2, z + 1, HANG).set(x + 1, f + 1, z + 1, 'stone_button[face=wall,facing=south]')
    k.set(x, f, z + 1, 'brown_carpet').set(x + 2, f, z, 'potted_red_tulip').set(x - 2, f, z, 'potted_azalea_bush').set(x - 2, f, z - 1, 'decorated_pot')
    k.zone('subject', x, f, z + 1, x, f, z + 1)


FOLDS = ('white_wool', 'light_gray_wool', 'light_blue_wool', 'white_wool', 'yellow_wool', 'light_gray_wool')


def folded(k, x, y, z, way, n, width, tints=FOLDS):
    """A stair of folded linen."""
    for i in range(n):
        tint = tints[i % len(tints)]
        for w in range(width):
            dx, dz = k.way(way, i, w)
            for j in range(1, 5):
                if k.get(x + dx, y + i + j, z + dz) not in (None, 'air'):
                    k.set(x + dx, y + i + j, z + dz, 'air')
            k.set(x + dx, y + i, z + dz, '%s_stairs[facing=%s]' % (tint, way))
            for j in range(y, y + i):
                k.soft(x + dx, j, z + dz, tints[(j - y) % len(tints)])


def wardrobe_coats(k, S, top):
    f = S + 15
    # Five that belong to somebody.
    for i, x in enumerate((23, 27, 31, 35, 39)):
        lean = (0, 6, -4, 3, -7)[i]
        coat(k, (x, S + 42, 41), 180 + lean, 11.5, 5.2, 1.15, DRAB, 'green_terracotta' if i % 2 else 'lime_terracotta', button=None, sleeve=(1.0, 1.05), swing=(0.6, 0.6), pocket=False, tag=None)
        hanger(k, x, S + 42, 41, 'z', 4.4, S + 44)
        k.set(x - 2, S + 38, 38, 'white_concrete').set(x - 2, S + 37, 38, 'white_concrete')
    k.fill(21, S + 44, 41, 40, S + 44, 41, 'waxed_cut_copper')
    boots(k, f)
    # And the one too many, on the outside.
    P, d, spot = coat(k, (50, S + 45, 28), -90, 27, 6.4, 2.7, RED, 'red_concrete', lining='pink_terracotta', sleeve=(0.76, 0.70), swing=(2.6, 2.9), hollow=True, belt='red_terracotta', tag='white_concrete')
    for i in range(-5, 6):
        k.set(50 + i, S + 45 - round(abs(i) * 0.32), 28, 'stripped_birch_wood')
    s.thread(k, [(50, S + 46, 27), (50, S + 55, 27), (50, S + 56, 29), (50, S + 55, 31), (50, S + 52, 31)], 'iron_block', soft=False)
    red_coat_inside(k, S, f)
    # The scarf came out of its sleeve and lies over the drawer as far as the grass.
    scarf(k, S)


LEATHER = {'brown_terracotta': 6, 'brown_wool': 1}


def boots(k, f):
    """What stands at the bottom of a wardrobe. One of them has fallen over and somebody put a bed in it."""
    P = s.space(28, f, 33, 40, f + 13, 39)
    # The one that stands, its toe to the front.
    shaft = s.both(np.hypot((P[0] - 35.5) / 1.0, (P[2] - 36.6) / 0.95) - 2.5, f - P[1], P[1] - f - 9.5 - 0.25 * (P[2] - 36))
    toe = s.both(s.egg(P, (35.5, f + 1.2, 35.0), (2.6, 3.0, 3.3)), f - P[1])
    s.put(k, P, s.join(shaft, toe), lambda x, y, z: 'black_concrete' if y == f else 'waxed_cut_copper' if y == f + 9 else LEATHER)
    s.put(k, P, s.both(np.hypot(P[0] - 35.5, P[2] - 36.6) - 1.5, f + 7 - P[1]), 'light_gray_wool')
    for i, y in enumerate(range(f + 3, f + 9)):
        z = 33 if y < f + 4 else 34
        for dx in ((-1, 1) if i % 2 else (0,)):
            k.set(35 + dx, y, z, 'white_wool')
    # The one that lies, its mouth to the way through.
    P = s.space(27, f, 43, 40, f + 6, 47)
    leg = s.both(np.hypot((P[1] - f - 2.0), (P[2] - 45.0)) - 2.75, 29.5 - P[0], P[0] - 39)
    foot = s.both(s.egg(P, (37.6, f + 2.0, 44.6), (2.7, 3.0, 3.2)), f - P[1])
    s.put(k, P, s.both(s.join(leg, foot), f - P[1]), lambda x, y, z: 'black_concrete' if x == 40 else 'waxed_cut_copper' if x == 30 else LEATHER)
    k.fill(30, f, 44, 37, f + 2, 46, 'air')
    k.fill(31, f, 44, 37, f, 46, 'light_gray_carpet')
    k.bed(35, f, 45, 'east', 'brown')
    k.set(37, f, 44, 'barrel[facing=up]').set(37, f + 1, 44, LAMP)
    # Lamps let down from the rail between the coats.
    for x, z, low in ((25, 41, 22), (33, 41, 24), (37, 41, 21)):
        for y in range(f - 15 + low + 1, f - 15 + 44):
            if k.empty(x, y, z):
                k.set(x, y, z, CHAIN)
        k.set(x, f - 15 + low, z, HANG)


def red_coat_inside(k, S, f):
    ink = {'pink_terracotta': 4, 'white_terracotta': 1}
    for x in range(43, 58):
        for z in (27, 28, 29):
            for h in (26, 36):
                if k.b.grid.get((x, S + h, z)) == 'air':
                    k.set(x, S + h, z, ink)
    # The ladder in the seam.
    for y in range(f, S + 52):
        k.set(52, y, 29, 'stripped_birch_wood' if y < S + 49 else 'dark_oak_planks')
        k.set(52, y, 28, 'ladder[facing=north]')
        for x, z in ((52, 27),):
            if k.get(x, y, z) not in (None, 'air') and not (y in (S + 26, S + 36)):
                k.set(x, y, z, 'air') if y > S + 17 and y < S + 47 else None
    k.fill(51, S + 43, 27, 53, S + 48, 27, 'air')
    for h in (27, 28):
        k.fill(51, S + h, 28, 51, S + h, 28, 'air')
    # The pocket: a bunk, a lamp and a moth hole to look out of.
    k.bed(45, S + 27, 29, 'east', 'white')
    k.set(48, S + 27, 29, 'barrel[facing=up]')
    k.loot(55, S + 27, 28, 'west', 'doors_wardrobe', 'barrel')
    k.set(50, S + 32, 29, HANG).set(50, S + 33, 29, 'stripped_birch_wood')
    for x, y in ((47, 29), (48, 29), (47, 30), (48, 30), (48, 31)):
        k.set(x, S + y, 26, 'air').set(x, S + y, 25, 'air')
    for x, y in ((50, 39), (51, 39), (50, 40), (51, 40)):
        k.set(x, S + y, 26, 'air').set(x, S + y, 25, 'air')
    k.set(48, S + 37, 29, 'spruce_stairs[facing=west]')


def scarf(k, S):
    """Red and white, a good hundred feet of it. It is the way up."""
    tint = lambda n: 'red_wool' if (n // 3) % 2 == 0 else 'white_wool'
    n = 0
    for y in range(S + 26, S + 14, -1):
        for x in (40, 41, 42):
            k.set(x, y, 27, tint(n))
            k.soft(x, y, 26, tint(n))
        n += 1
    for z in range(26, 20, -1):
        for x in range(38, 44):
            k.set(x, S + 14, z, tint(n))
            for y in (15, 16, 17):
                if x not in (40, 41, 42) or z < 26:
                    k.set(x, S + y, z, 'air')
        n += 1
    for i in range(14):
        z, y = 20 - i, S + 14 - i
        for x in range(38, 44):
            for j in range(1, 5):
                k.set(x, y + j - (0 if j else 0), z, 'air') if j else None
            k.set(x, y, z, tint(n) + '_stairs[facing=south]')
            if y > S + 1:
                k.set(x, y - 1, z, tint(n))
        n += 1
    # Its end lies in the grass, bent, with its fringe out.
    for i in range(16):
        t = i / 15
        cx, cz = 40.5 - 9 * t * t, 6 - 4.2 * math.sin(t * 2.2)
        for x in range(28, 46):
            for z in range(0, 8):
                a = math.hypot(x - cx, (z - cz) * 1.0)
                if a < 2.8 and z < 7:
                    k.set(x, S, z, tint(n + i))
    return k


def wardrobe_shelves(k, S):
    """The half behind the shut door is shelves. Everybody lived on them, one shelf each for everything."""
    for h in (22, 30, 38):
        k.fill(43, S + h, 34, 59, S + h, 47, {'spruce_planks': 5, 'cc:jamb_timber': 2})
        k.fill(43, S + h, 34, 59, S + h, 34, DARK)
    k.fill(43, S + 15, 33, 59, S + 45, 33, WOOD)
    # Through the wall between the halves, under the coats.
    for z in (39, 40, 41, 42):
        for x in (41, 42):
            for h in range(15, 19 if z in (40, 41) else 18):
                k.set(x, S + h, z, 'air')
    for z in (38, 43):
        for h in range(15, 19):
            k.set(41, S + h, z, DARK).set(42, S + h, z, DARK)
    folded(k, 45, S + 15, 46, 'east', 8, 2)
    folded(k, 57, S + 23, 46, 'west', 8, 2)
    folded(k, 45, S + 31, 46, 'east', 8, 2)
    # One: where the coats were given out.
    y = S + 15
    k.fill(47, y, 38, 56, y, 38, 'dark_oak_planks').fill(47, y + 1, 38, 56, y + 1, 38, 'dark_oak_slab')
    k.set(50, y + 1, 38, 'dark_oak_planks').set(50, y + 2, 38, 'bell[attachment=floor,facing=north]')
    k.set(54, y + 1, 38, 'dark_oak_planks').set(54, y + 2, 38, 'candle[candles=3,lit=true]')
    k.fill(47, y, 38, 47, y + 1, 38, 'air')
    k.shelves(50, y, 35, 'south', 8, 5, 0.2)
    k.chair(52, y, 36, 'north', 'dark_oak_stairs')
    k.set(58, y, 36, 'barrel[facing=up]').set(58, y + 1, 36, 'barrel[facing=up]').set(59, y, 36, 'barrel[facing=up]')
    k.set(51, S + 21, 42, HANG)
    k.crates(57, y, 41, 5)
    # Coats rolled up and strapped for whoever comes next, and the pair that was handed back.
    for x, z, n in ((53, 44, 2), (54, 44, 3), (55, 44, 1), (54, 45, 2), (44, 35, 3), (45, 35, 4), (46, 35, 2), (44, 36, 1)):
        for j in range(n):
            k.set(x, y + j, z, ('green_wool', 'green_terracotta', 'green_wool', 'lime_terracotta')[(x + z + j) % 4])
        k.set(x, y + n, z, 'brown_carpet' if (x + z) % 3 else 'white_carpet')
    k.bench(48, y, 42, 'south', 4, 'dark_oak_stairs')
    k.set(46, y, 38, 'dark_oak_fence').set(46, y + 1, 38, 'dark_oak_fence').set(46, y + 2, 38, LAMP)
    for x, z in ((46, 41), (57, 38), (56, 45)):
        k.set(x, S + 21, z, HANG)
    # Two: where they ate.
    y = S + 23
    k.table(49, y, 38, 4, 2, 'spruce', (LAMP, 'cake', 'candle[candles=2,lit=true]', 'light_gray_carpet'), 'spruce_stairs')
    k.stove(57, y, 36, 'north', 6)
    k.shelves(46, y, 35, 'south', 4, 4, 0.3)
    k.set(51, S + 29, 39, HANG)
    k.set(59, y, 40, 'water_cauldron[level=2]').set(59, y, 41, 'barrel[facing=up]').set(59, y + 1, 41, 'flower_pot')
    k.rug(47, 40, 54, 43, y, 'light_gray', 'white')
    # The sideboard. Six plates, and the sixth has never been used.
    k.fill(50, y, 34, 55, y, 34, 'dark_oak_planks')
    for x in range(50, 56):
        k.set(x, y + 1, 34, 'white_carpet' if x < 55 else 'red_carpet')
        k.set(x, y + 3, 34, 'dark_oak_slab[type=top]')
        k.set(x, y + 4, 34, ('decorated_pot', 'flower_pot', 'lantern', 'decorated_pot', 'candle[candles=3,lit=true]', 'flower_pot')[x - 50])
    for x, block in ((44, 'barrel[facing=up]'), (45, 'hay_block'), (46, 'barrel[facing=up]')):
        k.set(x, y, 42, block)
    k.set(44, y + 1, 42, 'barrel[facing=south]').set(44, y, 41, 'composter')
    # The washing goes across the room on a string.
    for x in range(44, 60):
        k.soft(x, S + 28, 44, 'spruce_fence')
    for x, tint in ((46, 'white_wool'), (47, 'white_wool'), (49, 'light_blue_wool'), (51, 'red_wool'), (54, 'light_gray_wool'), (55, 'light_gray_wool')):
        k.set(x, S + 27, 44, tint)
    for x, z in ((46, 38), (56, 41)):
        k.set(x, S + 29, z, HANG)
    # Three: five beds. The sixth coat has none.
    y = S + 31
    for i, x in enumerate((44, 47, 50, 53, 56)):
        k.bed(x, y, 36, 'north', ('green', 'light_gray', 'green', 'light_gray', 'green')[i])
        k.set(x + 1, y, 35, 'spruce_planks').set(x + 1, y + 1, 35, 'candle[candles=1,lit=%s]' % ('true' if i != 3 else 'false'))
    for x in (44, 45, 46, 58):
        k.set(x, y, 41 + (x % 2), 'white_wool').set(x, y + 1, 41 + (x % 2), 'light_gray_wool')
    for x, z in ((51, 40), (46, 37), (57, 42)):
        k.set(x, S + 37, z, HANG)
    k.rug(46, 40, 56, 42, y, 'red', 'white')
    k.set(48, y, 44, 'barrel[facing=up]').set(49, y, 44, 'spruce_stairs[facing=south]').set(48, y + 1, 44, 'candle[candles=1,lit=true]')
    # Four: the desk where somebody drew all the doors and where they lead.
    y = S + 39
    k.desk(55, y, 37, 'north', 4, 'dark_oak', (LAMP, 'light_gray_carpet', 'white_carpet', 'flower_pot'))
    k.shelves(44, y, 35, 'south', 6, 5, 0.15)
    for x, z in ((50, 40), (45, 38), (56, 43)):
        k.set(x, S + 45, z, HANG)
    # Doors he had taken off to measure. They lean where he put them.
    for x, wood in ((52, 'spruce'), (53, 'birch'), (54, 'dark_oak')):
        for j in range(3):
            k.set(x, y + j, 34, '%s_planks' % wood)
        k.set(x, y + 1, 35, '%s_button[face=wall,facing=south]' % wood)
    k.rug(50, 38, 56, 41, y, 'green', 'white')
    k.bench(47, y, 44, 'south', 3, 'dark_oak_stairs')
    for i, x in enumerate((46, 49, 52, 55, 58)):
        for h in (43, 44):
            k.set(x, S + h, 48, 'dark_oak_planks')
        a, b = (x, 42), (52, 40)
        for j in range(7):
            t = j / 6
            k.set(round(a[0] + (b[0] - a[0]) * t), S + round(a[1] + (b[1] - a[1]) * t), 48, 'red_terracotta')
    k.set(52, S + 40, 48, 'red_concrete').set(52, S + 41, 48, 'red_concrete')
    k.ladder(59, 40, S + 39, S + 51, 'west', DARK)


def wardrobe_top(k, S, top):
    """What people keep on a wardrobe: two suitcases and a box for a hat."""
    y = top + 1
    suitcase(k, 22, y, 36, 40, y + 6, 48, {'cc:jamb_timber': 1, 'brown_terracotta': 4}, 'dark_oak_planks', 'north')
    k.fill(24, y + 1, 38, 38, y + 5, 46, 'air')
    k.fill(24, y, 38, 38, y, 46, 'light_gray_wool')
    k.fill(40, y + 1, 41, 40, y + 3, 42, 'air').fill(39, y + 1, 41, 39, y + 3, 42, 'air')
    k.set(41, y, 41, 'white_wool_stairs[facing=west]').set(41, y, 42, 'white_wool_stairs[facing=west]')
    k.bed(26, y + 1, 45, 'east', 'red').bed(26, y + 1, 39, 'east', 'light_gray')
    k.set(29, y + 1, 45, 'spruce_planks').set(29, y + 2, 45, LAMP)
    k.crates(36, y + 1, 45, 4)
    k.set(32, y + 1, 39, 'barrel[facing=up]').set(33, y + 1, 39, 'barrel[facing=up]').set(32, y + 2, 39, 'candle[candles=2,lit=true]')
    suitcase(k, 25, y + 7, 34, 34, y + 10, 47, {'yellow_terracotta': 4, 'orange_terracotta': 2}, 'brown_terracotta', 'north')
    # The hat box, with its lid put on in a hurry.
    X, Z = 52, 41
    P = s.space(X - 9, y, Z - 9, X + 9, y + 13, Z + 9)
    off = np.hypot(P[0] - X, P[2] - Z)
    wall = s.both(np.abs(off - 6.2) - 0.75, y - P[1], P[1] - y - 7)

    def stripes(x, yy, z):
        a = math.atan2(z - Z, x - X) / TAU * 24
        return 'red_terracotta' if yy - y in (3,) else 'white_terracotta' if int(a + 24) % 2 else 'light_blue_terracotta'
    s.put(k, P, s.both(off - 6.6, np.abs(P[1] - y) - 0.4), PALE)
    s.put(k, P, wall, stripes)
    Q = s.turned(P, (X, y + 8.4, Z), 0, 7)
    lid = np.hypot(Q[0], Q[2])
    s.put(k, P, s.both(lid - 7.4, np.abs(Q[1] - 1.0) - 0.62), 'light_blue_terracotta')
    s.put(k, P, s.both(np.abs(lid - 7.2) - 0.8, np.abs(Q[1]) - 1.3), 'white_terracotta')
    s.put(k, P, s.both(s.join(s.hoop(Q, (1.6, 2.2, 0), (0.3, 0, 1), 1.5, 0.6), s.hoop(Q, (-1.6, 2.2, 0), (-0.3, 0, 1), 1.5, 0.6)), y + 8 - P[1]), 'red_terracotta')
    for yy in range(y, y + 4):
        for z in (Z, Z + 1):
            for x in range(X - 8, X - 4):
                k.set(x, yy + (1 if yy == y else 0), z, 'air') if yy > y else None
    k.fill(X - 7, y + 1, Z, X - 5, y + 3, Z + 1, 'air')
    k.loot(X + 4, y + 1, Z, 'west', 'doors_wardrobe', 'barrel')
    k.chair(X + 1, y + 1, Z - 3, 'south', 'dark_oak_stairs')
    k.set(X + 2, y + 1, Z + 3, 'barrel[facing=up]').set(X + 2, y + 2, Z + 3, LAMP)
    k.set(X - 1, y + 1, Z + 4, 'decorated_pot')


def wardrobe_yard(k, S):
    f = S + 1
    # Rolled socks at the back of the drawer, and whoever had to look after them.
    for x, z, one, two in ((27, 44, 'light_gray_wool', 'gray_wool'), (33, 45, 'white_wool', 'red_wool'), (30, 40, 'white_wool', 'light_blue_wool'), (52, 44, 'light_gray_wool', 'gray_wool'), (47, 45, 'white_wool', 'green_wool'),
                           (55, 38, 'white_wool', 'light_blue_wool'), (26, 26, 'white_wool', 'red_wool'), (34, 25, 'light_gray_wool', 'gray_wool')):
        P = s.space(x - 3, S + 8, z - 3, x + 3, S + 13, z + 3)
        s.put(k, P, s.ball(P, (x, S + 10, z), 2.5), lambda a, b, c: two if (a + b) % 4 == 0 else one)
    # The jumpers that fill it, and the stair of them down to the socks.
    for x in range(36, 55):
        for z in range(23, 32):
            for h in range(8, 15):
                far = min(x - 36, 54 - x)
                if (h - 8) % 3 == 0 and far == 0:
                    continue
                if x > 46 and z < 25 and h > 11:
                    continue
                if not (38 <= x <= 43 and h == 14 and z < 27):
                    k.set(x, S + h, z, (('light_gray_wool', 'cyan_terracotta', 'white_wool')[(h - 8) // 3] if x <= 46 else ('white_wool', 'yellow_terracotta', 'light_gray_wool')[(h - 8) // 3]) if (h - 8) % 3 != 2 or far else 'gray_wool')
    folded(k, 29, S + 8, 28, 'east', 7, 3)
    k.set(40, S + 13, 38, HANG).set(29, S + 13, 34, HANG).set(52, S + 13, 34, HANG)
    k.crates(41, S + 8, 45, 4)
    k.bench(38, S + 8, 41, 'south', 3, 'spruce_stairs')
    k.yard(40, 40, 33, 3.0, None, 1.3)
    path = {'coarse_dirt': 4, 'packed_mud': 3, 'cc:doormat_turf': 1}
    k.path([(40, 0), (41, 6), (40, 9)], 5, path, S)
    k.path([(48, 8), (62, 16), (66, 34), (64, 52), (54, 65), (50, 67)], 3, path, S)
    k.path([(54, 65), (46, 61)], 3, path, S)


# the Long Corridor

GATE = {'waxed_oxidized_cut_copper': 5, 'waxed_weathered_cut_copper': 1}
FELT, CREAM, SLATE, LATH = 'dark_prismarine', 'smooth_sandstone', {'dark_prismarine': 4, 'cc:hatch_plate': 3}, {'birch_planks': 5, 'stripped_birch_wood': 3}
STUD, GRAPHITE = 'stripped_dark_oak_wood', 'gray_concrete'
COLOURS = {'green': ('waxed_oxidized_cut_copper', 'dark_prismarine'), 'red': ('red_terracotta', 'red_concrete'), 'white': ('white_terracotta', 'smooth_sandstone'), 'black': ('gray_concrete', 'black_concrete')}


def side_of(dx, dz):
    """The nearest of the four ways."""
    return ('east' if dx > 0 else 'west') if abs(dx) >= abs(dz) else ('south' if dz > 0 else 'north')


class Coil:
    """The corridor. A is how far round it one has walked in degrees, from the south side by the west, d how far out of the middle of the runner and j how high over the floor. Before
    0 it runs straight in from the east, past the last turn straight out to the west. t is the same way in blocks, from the point of the pencil on."""

    def __init__(self, k, cx, cz, R, S, pitch, turns, before, after):
        self.k, self.cx, self.cz, self.R, self.S, self.pitch, self.turns, self.before, self.after = k, cx, cz, R, S, pitch, turns, before, after
        self.last = 360 * turns

    def floor(self, A):
        """The course of the floor and whether half a block lies on it."""
        h = math.floor(2 * self.pitch * min(self.last, max(0, A)) / 360 + 0.5)
        return self.S + h // 2, h % 2

    def spot(self, A, d, j=0):
        a, B = math.radians(90 + A), self.floor(A)[0]
        if A < 0 or A > self.last:
            return round(self.cx - (A if A < 0 else A - self.last)), B + j, round(self.cz + self.R + d)
        return round(self.cx + (self.R + d) * math.cos(a)), B + j, round(self.cz + (self.R + d) * math.sin(a))

    def out(self, A):
        a = math.radians(90 + A)
        return (0, 1) if A < 0 or A > self.last else (math.cos(a), math.sin(a))

    def on(self, A):
        """The way one goes when one goes on."""
        x, z = self.out(A)
        return -z, x

    def cells(self, wide):
        """x, z, A, d, t of everything the corridor covers."""
        k = self.k
        turn = math.tau * self.R
        for x in range(k.size[0]):
            for z in range(k.size[2]):
                r = math.hypot(x - self.cx, z - self.cz)
                if abs(r - self.R) <= wide:
                    A = (math.degrees(math.atan2(z - self.cz, x - self.cx)) - 90) % 360
                    for n in range(self.turns):
                        yield x, z, A + 360 * n, r - self.R, self.before + turn * (A / 360 + n)
                d = z - self.cz - self.R
                if abs(d) <= wide:
                    if self.cx < x <= self.cx + self.before:
                        yield x, z, self.cx - x, d, self.before + self.cx - x
                    elif self.cx - self.after <= x <= self.cx:
                        yield x, z, self.last + self.cx - x, d, self.before + turn * self.turns + self.cx - x


class Gap:
    """A door of the corridor: three wide, five high and a fanlight."""

    def __init__(self, coil, A, side, tint, open_=False, number=None, deep=False):
        self.coil, self.A, self.side, self.tint, self.open, self.number, self.deep = coil, A, side, tint, open_, number, deep
        self.B = coil.floor(A)[0]

    def along(self, A, d):
        """How far a cell is from the middle of the door, on the line of its wall."""
        if A < 0 or A > self.coil.last or self.A < 0 or self.A > self.coil.last:
            return (A - self.A) if (A < 0) == (self.A < 0) and (A > self.coil.last) == (self.A > self.coil.last) else 99
        return math.radians(A - self.A) * (self.coil.R + d)


def corridor(c):
    k = Field(c.build('doors_corridor', (108, 64, 68), 'a corridor that somebody drew before there was a house to put it in. It would not stop getting longer, so it was coiled up like a hose. Its old end stands on a pile of doors '
                      'and has a doormat, its new end is still only lines, and the pencil leans where it stopped'), 6)
    S = 6
    u = Coil(k, 44, 33, 20, S, 16, 2, 52, 24)
    gaps = corridor_doors(u)
    corridor_shell(k, u, gaps, S)
    corridor_new_end(k, u, S)
    for A, kind in ((90, 'paint'), (270, 'bath'), (450, 'beds'), (630, 'kitchen')):
        corridor_bay(k, u, A, kind)
    corridor_house(k, u, S)
    for g in gaps:
        corridor_leaf(k, u, g)
    corridor_props(k, u, S)
    corridor_pencil(k, S)
    corridor_pile(k, S)
    corridor_things(k, u, S)
    corridor_court(k, u, S)
    corridor_yard(k, u, S)
    k.settle()


def corridor_doors(u):
    """Forty doors, twenty on each side."""
    left = (20, 18, 17, 16, 15, 14, 12, 12, 11, 10, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1)
    gaps = []
    for n in range(20):
        A = 18 + 36 * n
        gaps.append(Gap(u, A, 1, 'red' if n % 3 == 1 else 'green', n in (1, 2, 6, 7, 11, 12, 15, 17, 18), left[n], deep=n in (2, 7, 12, 17)))
        gaps.append(Gap(u, A, -1, 'green' if n % 3 == 1 else 'red', n in (0, 4, 9, 13)))
    # The newest are primed and have no number yet. The oldest never had one.
    for A, side, tint, open_ in ((-10, 1, 'white', True), (-20, 1, 'white', False), (-20, -1, 'white', False), (728, 1, 'black', False), (737, 1, 'green', False), (732, -1, 'green', True)):
        gaps.append(Gap(u, A, side, tint, open_))
    return gaps


def corridor_shell(k, u, gaps, S):
    by = {(g.side, round((g.A - 18) / 36)): g for g in gaps if 0 <= g.A <= u.last}
    others = [g for g in gaps if not 0 <= g.A <= u.last]
    painted = {g: (pixels(str(g.number))[0], len(str(g.number)) * 4 - 1) for g in gaps if g.number}
    for x, z, A, d, t in u.cells(7.0):
        if t < 26:
            continue
        q, side = abs(d), 1 if d > 0 else -1
        B, half = u.floor(A)
        old = t > 270
        g, n = None, round((A - 18) / 36)
        if 0 <= A <= u.last:
            g = by.get((side, n))
        for o in others:
            if o.side == side and abs(o.along(A, d)) < 4:
                g = o
        s = g.along(A, d) if g else 99
        # The number is painted to the right of its door, as somebody in the grass reads it.
        digits = None
        for o in (g, by.get((side, n + 1))) if side > 0 and 0 <= A <= u.last else ():
            if o in painted and 3.0 <= -o.along(A, d) < 3.4 + painted[o][1] + 0.6:
                digits = o, math.floor(-o.along(A, d) - 3.4)
        # Under the floor.
        rim = 4.5 <= q < 5.5
        if q < 5.5 and (rim or int(t) % 4 == 0):
            k.set(x, B - 1, z, STUD)
        if q < 5.5 and B - S <= 3:
            for y in range(S, B):
                k.set(x, y, z, STONE)
        runner = q < 1.6
        bare = old and grit(x, 0, z, 3.0, 5.0) > 0.35
        plank = 'red_wool' if runner and q < 1.1 and not bare else 'pink_terracotta' if runner and not bare else {'spruce_planks': 4, 'cc:jamb_timber': 3}
        if q < 5.5:
            k.set(x, B, z, plank if q < 3.5 else CREAM if q >= 4.5 else 'spruce_planks')
        if q < 3.5:
            for j in range(1, 8):
                k.set(x, B + j, z, 'air')
            if half:
                k.set(x, B + 1, z, 'red_wool_slab' if runner and not bare else 'spruce_slab')
        # Its walls, paper inside and lath outside.
        if 3.5 <= q < 4.5:
            for j in range(1, 8):
                k.set(x, B + j, z, FELT if j < 3 else 'waxed_oxidized_cut_copper' if j == 3 else 'dark_oak_planks' if j == 7 else 'birch_planks' if old and grit(x, B + j, z, 2.6, 1.0) > 0.42 else PAPER[int(t) % 3])
                if t < 42 and (t < 32 or j > 3 and int(t) % 6 < (42 - t) * 0.6):
                    k.set(x, B + j, z, LATH)
        if 4.5 <= q < 5.5:
            for j in range(1, 8):
                k.set(x, B + j, z, LATH if j != 4 else 'stripped_birch_wood')
            if digits:
                for j in range(2, 7):
                    if (digits[1], 6 - j) in painted[digits[0]][0]:
                        k.set(x, digits[0].B + j, z, 'dark_prismarine' if digits[0].tint == 'green' else 'red_terracotta')
        stud = int(t * (u.R + d) / u.R if 0 <= A <= u.last else t) % 5 == 0
        if 5.5 <= q < 6.1 and stud and not digits:
            for j in range(0, 8):
                k.set(x, B + j, z, STUD)
        # The lid.
        if q < 6.1:
            k.set(x, B + 8, z, 'smooth_sandstone' if q >= 4.5 else {'white_terracotta': 5, 'smooth_sandstone': 2} if q < 3.5 else 'dark_oak_planks')
        if q < 5.6:
            k.set(x, B + 9, z, SLATE)
        elif q < 6.8:
            k.set(x, B + 9, z, 'dark_prismarine_slab')
        if q < 3.4:
            k.set(x, B + 10, z, SLATE)
        elif q < 4.7:
            k.set(x, B + 10, z, 'dark_prismarine_slab')
        if q < 1.2:
            k.set(x, B + 11, z, 'waxed_oxidized_cut_copper')
        elif q < 2.5:
            k.set(x, B + 11, z, 'dark_prismarine_slab')
        # Doors.
        if g and abs(s) <= 2.6 and 3.5 <= q < 6.1:
            for j in range(1, 8):
                y = g.B + j
                if abs(s) > 1.5 or j == 7:
                    if q < 5.9:
                        k.set(x, y, z, CREAM)
                elif j == 6:
                    k.set(x, y, z, 'ochre_froglight' if q < 4.5 else 'air')
                elif g.open or q >= 4.5:
                    k.set(x, y, z, 'air')
                else:
                    main, field = COLOURS[g.tint]
                    i = -1 if s < -0.5 else 1 if s > 0.5 else 0
                    k.set(x, y, z, field if i == 0 and j in (2, 4) else 'waxed_cut_copper' if i == 0 and j == 3 else 'waxed_copper_block' if j == 3 and i == 1 else main)
            if abs(s) <= 1.5:
                k.set(x, g.B, z, CREAM)
        if g and abs(s) <= 1.6 and 5.5 <= q <= 7.0:
            k.set(x, g.B, z, 'smooth_sandstone_slab[type=top]')
            k.set(x, g.B + 1, z, 'green_carpet' if g.tint == 'red' else 'red_carpet')


def corridor_leaf(k, u, g):
    """The door that stands open: its leaf is out over the mat."""
    if not g.open:
        return
    main, field = COLOURS[g.tint]
    ox, oz = u.out(g.A)
    wx, wz = u.on(g.A)
    base = u.R + g.side * 5.4 if 0 <= g.A <= u.last else 0
    for i in range(12):
        far = 0.4 + i * 0.25
        x = round(u.cx + ox * (base + g.side * far) + wx * 2.1)
        z = round(u.cz + oz * (base + g.side * far) + wz * 2.1)
        n = min(2, int(far))
        for j in range(1, 6):
            k.set(x, g.B + j, z, field if n == 1 and j in (2, 4) else 'waxed_copper_block' if n == 2 and j == 3 else main)


def corridor_new_end(k, u, S):
    """From the line on the grass to the first lath: how a corridor is made."""
    X, Z = u.cx + u.before, u.cz + u.R
    # Lines.
    for x in range(X - 6, X + 1):
        for d in (-4, 4):
            if not (d == -4 and X - 5 <= x <= X - 3):
                k.set(x, S, Z + d, 'black_concrete')
    for i in range(0, 91, 6):
        a = math.radians(i)
        k.set(round(X - 5 + 3 * math.sin(a)), S, round(Z - 4 - 3 * math.cos(a)), 'black_concrete')
    for j in range(4):
        k.set(X - 5, S, Z - 4 - j, 'black_concrete')
    for x in range(X + 1, min(k.size[0], X + 11)):
        for d in (-4, 4):
            if (x - X) % 3:
                k.set(x, S, Z + d, 'gray_concrete_powder')
    # The lines get up.
    for x in range(X - 14, X - 5):
        n = X - 6 - x
        for d in (-4, 4):
            k.set(x, S, Z + d, GRAPHITE)
            k.set(x, S + 8, Z + d, GRAPHITE)
        k.set(x, S + 12, Z, GRAPHITE)
        if n % 4 == 0:
            for y in range(S, S + 9):
                k.set(x, y, Z - 4, GRAPHITE).set(x, y, Z + 4, GRAPHITE)
            for d in range(-4, 5):
                k.set(x, S + 12 - abs(d), Z + d, GRAPHITE)
                if n == 0:
                    k.set(x, S + 8, Z + d, GRAPHITE)
    # Timber.
    for x in range(X - 22, X - 13):
        n = X - 14 - x
        for d in range(-5, 6):
            if abs(d) <= 3 and (n > 4 or n % 2 == 0):
                k.set(x, S, Z + d, {'spruce_planks': 4, 'cc:jamb_timber': 3})
            if abs(d) in (4, 5):
                k.set(x, S, Z + d, CREAM)
        for d in (-4, 4):
            k.set(x, S + 8, Z + d, 'birch_planks')
            if n % 3 == 0:
                for y in range(S + 1, S + 8):
                    k.set(x, y, Z + d, 'stripped_birch_wood')
            elif n > 5:
                for y in range(S + 1, S + 2 + (n - 5) * 2):
                    k.soft(x, y, Z + d, LATH)
        k.set(x, S + 12, Z, 'birch_planks')
        if n % 3 == 0:
            for d in range(-5, 6):
                k.set(x, S + 12 - abs(d), Z + d, 'stripped_birch_wood')
    # Lath and the first slates.
    for x in range(X - 26, X - 21):
        n = X - 22 - x
        for d in range(-5, 6):
            q = abs(d)
            k.set(x, S, Z + d, CREAM if q > 3 else {'spruce_planks': 4, 'cc:jamb_timber': 3})
            if q == 5:
                for y in range(S + 1, S + 8):
                    k.set(x, y, Z + d, LATH if (y + n) % 7 else 'stripped_birch_wood')
            if q == 4 and n % 3 == 0:
                for y in range(S + 1, S + 8):
                    k.set(x, y, Z + d, STUD)
            k.set(x, S + 8, Z + d, 'birch_planks' if q > 3 or n % 2 == 0 else 'air')
        for q in range(0, 7):
            for d in (-q, q):
                if n * 2 + 1 >= 6 - q:
                    k.set(x, S + 12 - (q + 1) // 2, Z + d, SLATE)
    # The runner is still on its roll.
    P = s.space(X - 32, S, Z - 4, X - 22, S + 6, Z + 4)
    s.put(k, P, s.both(s.drum(P, (X - 26, S + 2.4, Z - 1.4), (X - 26, S + 2.4, Z + 1.4), 1.75)), lambda x, y, z: 'red_wool' if (x + y) % 2 else 'red_concrete')


def corridor_props(k, u, S):
    """What holds it up: posts from the back of one turn to the belly of the next."""
    for n in range(20):
        A = 36 * n + 0.01 if n else 5
        for d in (-5.0, 5.0):
            x, y, z = u.spot(A, d, -2)
            if y < S + 2:
                continue
            low = y
            while low > S and k.empty(x, low, z):
                low -= 1
            for yy in range(low + 1, y + 1):
                k.set(x, yy, z, 'stripped_dark_oak_log[axis=y]')
            if y - low > 2:
                wx, wz = u.on(A)
                for w in (-1, 1):
                    for i in (1, 2):
                        k.soft(round(x + wx * w * i), y - 2 + i, round(z + wz * w * i), STUD)
            if low == S:
                k.set(x, S + 1, z, CREAM)


def corridor_bay(k, u, A, kind):
    """A room that hangs outside its door. Only four of the forty have one."""
    way = 'west' if A % 360 == 90 else 'east'
    inn = 'east' if way == 'west' else 'west'
    sx, B, Z = -1 if way == 'west' else 1, u.floor(A)[0], u.cz
    X = lambda b: u.cx + sx * (u.R + 6 + b)
    box = lambda b0, w0, j0, b1, w1, j1, block: k.fill(X(b0), B + j0, Z + w0, X(b1), B + j1, Z + w1, block)
    box(0, -5, 0, 8, 5, 0, {'spruce_planks': 4, 'cc:jamb_timber': 3})
    for b in range(0, 9, 2):
        box(b, -5, -1, b, 5, -1, STUD)
    box(0, -5, 1, 8, 5, 7, LATH)
    box(0, -4, 1, 7, 4, 7, 'air')
    # Skirting, corner posts, a rail under the roof.
    for w in (-5, 5):
        box(0, w, 0, 8, w, 0, CREAM)
        for b in (0, 4, 8):
            box(b, w + (1 if w > 0 else -1), 0, b, w + (1 if w > 0 else -1), 7, STUD)
    box(8, -5, 0, 8, 5, 0, CREAM)
    for w in (-5, 5):
        box(9, w, 0, 9, w, 7, STUD)
    box(9, -4, 7, 9, 4, 7, CREAM)
    x0, x1 = sorted((X(1), X(8)))
    k.gable(x0, Z - 5, x1, Z + 5, B + 8, 'dark_prismarine_stairs', LATH, axis='x', over=1, ridge='waxed_oxidized_cut_copper')
    glass = 'white_stained_glass_pane' if kind == 'bath' else 'glass_pane'
    k.window(X(8), B + 3, Z, way, 3, 3, glass, 'smooth_sandstone_stairs', 'smooth_sandstone_stairs', box=None if kind == 'bath' else 'poppy' if kind == 'beds' else 'oxeye_daisy')
    for w, out in ((-5, 'north'), (5, 'south')):
        k.window(X(4) + (1 if kind == 'paint' else 0), B + 3, Z + w, out, 2, 3, glass, 'smooth_sandstone_stairs', 'smooth_sandstone_stairs')
    box(0, -3, 8, 8, 3, 8, 'air')
    box(3, -4, 8, 3, 4, 8, 'dark_oak_planks')
    k.set(X(3), B + 7, Z, HANG)
    # Posts at the far corners.
    for w in (-5, 5):
        y = B - 2
        while y > u.S and k.empty(X(8), y, Z + w):
            y -= 1
        box(8, w, y + 1 - B, 8, w, -2, 'stripped_dark_oak_log[axis=y]')
        for i in (1, 2, 3):
            k.set(X(8 - i), B - 5 + i, Z + w, STUD).set(X(8), B - 5 + i, Z + w - (i if w > 0 else -i), STUD)
    put = lambda b, w, j, block: k.set(X(b), B + j, Z + w, block)
    if kind == 'paint':
        # Where the numbers were made. Pots along the wall, the stencils over them.
        for w, tint in ((-4, 'green_concrete'), (-3, 'red_concrete'), (-2, 'white_concrete'), (2, 'green_concrete'), (3, 'white_concrete')):
            put(7, w, 1, 'barrel[facing=up]' if w in (-3, 3) else 'cauldron')
            if w in (-3, 3):
                put(7, w, 2, tint)
        k.table(X(3) - (1 if sx > 0 else 0), B + 1, Z + 2, 2, 2, 'spruce', ('white_carpet', LAMP))
        k.bed(X(5), B + 1, Z - 4, way, 'light_gray')
        put(4, -4, 1, 'barrel[facing=up]')
        put(4, -4, 2, 'candle[candles=2,lit=true]')
        letters(k, '7', X(2), B + 6, Z + 5, 'north', 'red_terracotta')
        letters(k, '4', X(6) + 1, B + 6, Z + 5, 'north', 'dark_prismarine')
        k.loot(X(1), B + 1, Z + 4, inn, 'doors_corridor', 'barrel')
    elif kind == 'bath':
        for b in range(0, 8):
            for w in range(-4, 5):
                put(b, w, 0, 'smooth_quartz' if (b + w) % 2 else 'dark_prismarine')
        # The tub, full, and still warm by the look of it.
        box(3, 1, 1, 6, 4, 1, 'smooth_quartz')
        box(4, 2, 1, 5, 3, 1, 'water')
        for b, w in ((3, 1), (6, 1), (3, 4), (6, 4)):
            put(b, w, 2, 'smooth_quartz_slab')
        put(6, 3, 2, 'waxed_copper_block')
        put(6, 3, 3, 'end_rod[facing=down]')
        put(7, -4, 1, 'quartz_stairs[facing=north]')
        put(7, -2, 1, 'water_cauldron[level=3]')
        put(4, -4, 1, 'smooth_quartz_stairs[facing=north]')
        put(2, -4, 1, 'barrel[facing=up]')
        put(2, -4, 2, 'white_wool')
        put(1, -4, 1, 'white_wool')
        put(1, -4, 2, 'light_blue_wool')
        k.note(X(1), B + 1, Z + 3, 'Notice on Door 12', 'This Door 12 has a bathroom behind it. The other Door 12 has grass. Knock on the right one.',
               'Nobody drew a bathroom. We looked on every sheet. The water is warm. We have agreed not to ask.', facing=inn)
    elif kind == 'beds':
        for w, tint in ((-4, 'red'), (-1, 'green'), (4, 'white')):
            k.bed(X(6), B + 1, Z + w, way, tint)
        for w in (-3, 3):
            put(7, w, 1, 'dark_oak_planks')
            put(7, w, 2, LAMP)
        k.rug(min(X(1), X(4)), Z - 1, max(X(1), X(4)), Z + 1, B + 1, 'red', 'white')
        for j in range(1, 5):
            put(1, -4, j, 'dark_oak_planks')
            put(2, -4, j, 'dark_oak_planks')
        put(1, 4, 1, 'brown_wool')
        put(2, 4, 1, 'brown_wool')
        put(2, 4, 2, 'brown_carpet')
        put(4, 4, 1, 'spruce_stairs[facing=south]')
    else:
        k.stove(X(6), B + 1, Z - 4, 'south', 12)
        put(7, -4, 1, 'smooth_stone')
        put(7, -4, 2, 'cauldron')
        put(5, -4, 1, 'smooth_stone')
        put(5, -4, 2, 'decorated_pot')
        put(4, -4, 1, 'water_cauldron[level=2]')
        k.shelves(X(5), B + 1, Z + 4, 'north', 3, 4, 0.4)
        k.table(min(X(3), X(5)), B + 1, Z, 3, 2, 'birch', ('cake', LAMP, 'white_carpet', 'light_gray_carpet'), 'spruce_stairs')
        put(1, 4, 1, 'barrel[facing=up]')
        put(1, -4, 1, 'barrel[facing=up]')
        put(1, -4, 2, 'barrel[facing=south]')
        put(2, -4, 1, 'hay_block')
    # The way in stays free.
    box(0, -1, 1, 1, 1, 5, 'air')


def corridor_house(k, u, S):
    """The old end. A hall, a stair and a front door are as far as the house got."""
    B, Z = S + 32, u.cz + u.R
    X0, X1, Z0, Z1 = 4, 20, Z - 8, Z + 8
    k.fill(X0, B - 1, Z0, X1, B - 1, Z1, STUD)
    k.fill(X0, B, Z0, X1, B, Z1, CREAM)
    glaze = lambda out: lambda x, y, z, bay: k.window(x, y + 2, z, out, 2, 4, 'glass_pane', 'smooth_sandstone_stairs', 'smooth_sandstone_stairs', box='poppy' if (x + z) % 2 else 'azure_bluet')
    k.fill(X0 + 1, B + 1, Z0 + 1, X1 - 1, B + 9, Z1 - 1, 'air')
    k.wall(X0, Z0, X1, Z0, B + 1, 9, 'north', LATH, STUD, 5, CREAM, None, 'smooth_sandstone_stairs', glaze('north'))
    k.wall(X0, Z1, X1, Z1, B + 1, 9, 'south', LATH, STUD, 5, CREAM, None, 'smooth_sandstone_stairs', glaze('south'))
    k.wall(X0, Z0, X0, Z1, B + 1, 9, 'west', LATH, STUD, 5, CREAM, None, 'smooth_sandstone_stairs', None)
    k.wall(X1, Z0, X1, Z1, B + 1, 9, 'east', LATH, STUD, 5, CREAM, None, 'smooth_sandstone_stairs', None)
    k.gable(X0, Z0, X1, Z1, B + 10, 'dark_prismarine_stairs', LATH, axis='x', over=1, ridge='waxed_oxidized_cut_copper')
    k.fill(X0 + 1, B + 10, Z0 + 1, X1 - 1, B + 10, Z1 - 1, 'air')
    # The way on into the corridor.
    k.fill(X1, B + 1, Z - 3, X1 + 1, B + 7, Z + 3, 'air')
    for z in (Z - 4, Z + 4):
        k.fill(X1 - 1, B + 1, z, X1, B + 7, z, CREAM)
    k.fill(X1 - 1, B + 8, Z - 4, X1, B + 8, Z + 4, CREAM)
    # The hall floor, green and cream, and the runner as far as the mat.
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, Z1):
            k.set(x, B, z, 'red_wool' if abs(z - Z) <= 1 else CREAM if (x + z) % 2 else 'dark_prismarine')
    # The front door, wide open.
    for z in range(Z - 2, Z + 3):
        for j in range(1, 8):
            edge = abs(z - Z) == 2 or j == 7
            k.set(X0, B + j, z, CREAM if edge else 'ochre_froglight' if j == 6 else 'air')
            if edge:
                k.set(X0 - 1, B + j, z, CREAM)
    for i in range(3):
        for j in range(1, 6):
            k.set(X0 + 1 + i, B + j, Z - 2, 'dark_prismarine' if i == 1 and j in (2, 4) else 'waxed_copper_block' if i == 2 and j == 3 else 'waxed_oxidized_cut_copper')
    for z in (Z - 6, Z + 5):
        k.window(X0, B + 3, z, 'west', 2, 4, 'glass_pane', 'smooth_sandstone_stairs', 'smooth_sandstone_stairs', box='poppy')
    # A round window in the gable.
    for z in range(Z - 3, Z + 4):
        for j in range(-3, 4):
            r = math.hypot(z - Z, j)
            if r < 3.4:
                k.set(X0, B + 14 + j, z, 'yellow_stained_glass' if r < 2.3 and z != Z and j else CREAM)
    # Porch.
    k.fill(1, B, Z - 3, X0 - 1, B, Z + 3, CREAM)
    k.fill(1, B - 1, Z - 3, X0 - 1, B - 1, Z + 3, STUD)
    k.fill(2, B + 1, Z - 1, 2, B + 1, Z + 1, 'brown_carpet')
    for z in (Z - 3, Z + 3):
        k.fill(1, B + 1, z, 1, B + 6, z, 'dark_oak_fence')
        k.set(3, B + 1, z, 'decorated_pot').set(3, B + 2, z, 'oak_leaves[persistent=true]').set(3, B + 3, z, 'oak_leaves[persistent=true]')
        k.fill(1, B + 5, z, 1, B + 5, z, 'dark_oak_fence')
    k.fill(0, B + 8, Z - 4, X0 - 1, B + 8, Z + 4, 'dark_prismarine_slab')
    k.fill(1, B + 7, Z - 3, X0 - 1, B + 7, Z + 3, CREAM)
    k.set(2, B + 6, Z, HANG)
    k.fill(0, B - 1, Z - 1, 0, B - 1, Z + 1, 'smooth_sandstone_stairs[facing=east]')
    # The attic floor and the stair to it.
    k.fill(X0 + 1, B + 8, Z0 + 1, X1 - 1, B + 8, Z1 - 1, {'spruce_planks': 4, 'cc:jamb_timber': 3})
    for x in range(X0 + 3, X1 - 1, 4):
        k.fill(x, B + 7, Z0 + 1, x, B + 7, Z1 - 1, 'dark_oak_planks')
    k.flight(16, B + 1, Z1 - 1, 'west', 8, 2, 'dark_oak_stairs', 'spruce_planks', 'dark_oak_fence', 3)
    k.fill(X0 + 1, B + 9, Z1 - 1, 8, B + 11, Z1 - 2, 'air')
    for x in range(9, 18):
        k.soft(x, B + 9, Z1 - 3, 'dark_oak_fence')
    k.fill(17, B + 9, Z1 - 1, 17, B + 9, Z1 - 2, 'dark_oak_fence')
    # What stands in a hall.
    k.hearth(12, B + 1, Z0 + 1, 'south', 'bricks', None, 5, 4)
    k.fill(9, B + 5, Z0 + 1, 15, B + 5, Z0 + 2, 'dark_oak_slab[type=top]')
    k.set(10, B + 6, Z0 + 1, 'decorated_pot').set(12, B + 6, Z0 + 1, LAMP).set(14, B + 6, Z0 + 1, 'candle[candles=3,lit=true]')
    k.fill(11, B + 1, Z0 - 1, 13, B + 20, Z0 - 1, 'bricks')
    k.fill(11, B - 1, Z0 - 1, 13, B, Z0 - 1, 'bricks')
    k.fill(11, B + 21, Z0 - 1, 13, B + 21, Z0 - 1, 'brick_slab').set(12, B + 21, Z0 - 1, 'campfire[lit=true,signal_fire=false]')
    for j in range(1, 5):
        k.set(6, B + j, Z0 + 1, 'dark_oak_planks' if j != 4 else 'waxed_copper_bulb[lit=true]')
    k.set(6, B + 5, Z0 + 1, 'dark_oak_slab')
    for i, tint in ((0, 'green'), (1, 'light_gray'), (2, 'green')):
        k.set(18, B + 5, Z0 + 1 + i, 'dark_oak_slab[type=top]').set(18, B + 4, Z0 + 1 + i, tint + '_wool').set(18, B + 3, Z0 + 1 + i, tint + '_wool')
        k.set(19, B + 5, Z0 + 1 + i, 'dark_oak_planks')
    k.fill(6, B + 1, Z + 4, 8, B + 1, Z + 4, 'dark_oak_slab[type=top]')
    k.set(6, B + 2, Z + 4, LAMP).set(7, B + 2, Z + 4, 'white_carpet').set(8, B + 2, Z + 4, 'flower_pot')
    k.set(8, B + 1, Z0 + 3, 'dark_oak_stairs[facing=west]').set(15, B + 1, Z0 + 4, 'dark_oak_stairs[facing=east]')
    k.set(12, B + 7, Z - 2, CHAIN).set(12, B + 6, Z - 2, HANG).set(12, B + 7, Z + 2, CHAIN).set(12, B + 6, Z + 2, HANG)
    k.note(17, B + 1, Z - 5, 'The House', 'The house was to have nine rooms. We drew the corridor first, so that there would be a way to get to them.',
           'We are still drawing the corridor.', facing='west')
    # The attic is where it was drawn. The table looks out of the round window.
    f = B + 9
    k.table(6, f, Z - 2, 2, 5, 'dark_oak', (LAMP, 'white_carpet', 'white_carpet', 'candle[candles=2,lit=true]', 'light_gray_carpet'))
    k.set(8, f, Z, 'dark_oak_stairs[facing=east]')
    k.shelves(19, f, Z - 3, 'west', 6, 4, 0.2)
    k.bed(16, f, Z - 5, 'east', 'white')
    k.set(18, f, Z - 4, 'barrel[facing=up]').set(18, f + 1, Z - 4, LAMP)
    k.set(12, f + 6, Z, HANG).set(12, f + 7, Z, CHAIN)
    for y in range(f + 8, f + 11):
        k.soft(12, y, Z, CHAIN)
    k.rug(10, Z - 2, 14, Z + 2, f, 'green', 'white')
    for i, (x, z) in enumerate(((10, Z - 5), (11, Z - 5), (12, Z - 5), (10, Z - 6))):
        k.set(x, f, z, 'white_wool')
        if i < 2:
            k.set(x, f + 1, z, 'white_terracotta')
    k.loot(19 - 1, f, Z + 4, 'west', 'doors_corridor', 'chest')
    k.stand(9, f, Z + 2, 90, 'doorframe')
    k.note(9, f, Z - 4, 'Drawing Office', 'Sheet 1 has a front door. Sheet 2 has a hall. Sheets 3 to 212 have corridor.',
           'I put the pencil down on Monday to look for the ruler. It was not where I put it on Tuesday. The corridor was four doors longer.',
           'It is a very good pencil. I would never have taken it that far.', facing='south')


PILE = ('waxed_oxidized_cut_copper', 'red_terracotta', 'spruce_planks', 'dark_prismarine', 'smooth_sandstone', 'waxed_oxidized_cut_copper', 'dark_oak_planks', 'red_concrete', 'cc:jamb_timber', 'white_terracotta', 'dark_prismarine')


def corridor_pile(k, S):
    """The old end stands on doors. They were taken off as they came and nobody could say where they belonged."""
    X, Z = 12, 53
    for n, y in enumerate(range(S + 1, S + 31)):
        turn = math.radians(((n * 37) % 23 - 11) * (1.0 if n < 26 else 0.4))
        ox, oz = ((n * 13) % 7 - 3) * 0.35, ((n * 29) % 5 - 2) * 0.3
        long, wide = 7.6 - (n % 4 == 1) * 0.7, 4.4 - (n % 3 == 2) * 0.6
        tint = PILE[(n * 7) % len(PILE)]
        for x in range(X - 11, X + 12):
            for z in range(Z - 8, Z + 9):
                a, b = (x - X - ox) * math.cos(turn) + (z - Z - oz) * math.sin(turn), -(x - X - ox) * math.sin(turn) + (z - Z - oz) * math.cos(turn)
                if abs(a) <= long and abs(b) <= wide and x >= 0:
                    k.set(x, y, z, tint)
                elif n % 3 == 0 and abs(a - 5.2) < 0.6 and wide < abs(b) <= wide + 1:
                    k.set(x, y, z, 'waxed_copper_block')
    # The sheets somebody went down by.
    x, z, B = 2, Z + 5, S + 32
    tints = ('white_wool', 'light_blue_wool', 'white_wool', 'pink_wool', 'light_gray_wool', 'white_wool')
    k.set(2, B, Z + 5, 'stripped_dark_oak_log[axis=z]').set(1, B, Z + 5, CREAM).set(1, B, Z + 4, CREAM).set(1, B - 1, Z + 4, STUD)
    for y in range(S + 1, B):
        n = (B - y) // 6
        k.set(x, y, z, tints[n % 6])
        k.set(x, y, z - 1, 'ladder[facing=north]')
        if (B - y) % 6 == 0:
            for dx, dz in ((1, 0), (-1, 0), (0, 1)):
                k.set(x + dx, y, z + dz, tints[n % 6])
            k.set(x + 1, y - 1, z + 1, tints[n % 6])
    k.set(x, B, z - 1, 'ladder[facing=north]')
    for dx, dz in ((0, 1), (1, 1), (1, 0), (2, 0), (1, 2)):
        k.soft(x + dx, S + 1, z + dz, 'white_wool' if dx + dz < 3 else 'white_carpet')
    k.fill(1, B + 1, Z + 3, 1, B + 1, Z + 3, 'dark_oak_fence')


class Nook:
    """A bit of wall in the corridor and what stands at it. i runs along the wall, d stands off from it, j is up."""

    def __init__(self, k, u, A, side):
        self.k, self.u, self.A, self.side = k, u, A, side
        ox, oz = u.out(A)
        self.front = side_of(-side * ox, -side * oz)
        self.back = side_of(side * ox, side * oz)
        self.line = side_of(*u.on(A))
        self.base = u.spot(A, 0)[1]

    def at(self, i, d, j):
        off = self.side * (3 - d)
        flat = self.A < 0 or self.A > self.u.last
        x, _, z = self.u.spot(self.A + (i if flat else math.degrees(i / (self.u.R + off))), off)
        return x, self.base + j, z

    def set(self, i, d, j, block):
        self.k.set(*self.at(i, d, j), block)
        return self


def corridor_things(k, u, S):
    """All that has been carried in, from the paste table at the new end to the cobwebs at the old one."""
    for n in range(1, 20):
        x, y, z = u.spot(36 * n, 0, 7)
        k.set(x, y, z, HANG)
    for A in (-6, -16, 727, 737):
        x, y, z = u.spot(A, 0, 7)
        k.set(x, y, z, HANG)
    lay = {
        'table': lambda q: [q.set(i, 0, 1, 'dark_oak_slab[type=top]') for i in (-1, 0, 1)] and q.set(-1, 0, 2, 'flower_pot').set(0, 0, 2, LAMP).set(1, 0, 2, 'white_carpet'),
        'clock': lambda q: q.set(0, 0, 1, 'dark_oak_planks').set(0, 0, 2, 'dark_oak_log[axis=y]').set(0, 0, 3, 'dark_oak_planks').set(0, 0, 4, 'waxed_copper_bulb[lit=true]').set(0, 0, 5, 'dark_oak_slab'),
        'bench': lambda q: [q.set(i, 0, 1, 'dark_oak_stairs[facing=%s]' % q.back) for i in (-1, 0, 1)],
        'doors': lambda q: [q.set(i, d, j, ('white_terracotta', 'smooth_sandstone')[d]) for d in (0, 1) for i in (-1, 0, 1) for j in range(1, 6 - d)],
        'ladder': lambda q: [q.set(0, 0, j, 'ladder[facing=%s]' % q.front) for j in range(1, 7)] and q.set(1, 0, 1, 'cauldron').set(-1, 0, 1, 'barrel[facing=up]').set(-1, 0, 2, 'white_concrete'),
        'paper': lambda q: [q.set(i, 0, 1, 'spruce_slab[type=top]') for i in (-1, 0, 1)] and q.set(-1, 0, 2, 'white_terracotta').set(1, 0, 2, 'pink_terracotta').set(0, 0, 2, 'white_carpet').set(2, 0, 1, 'cauldron'),
        'crates': lambda q: q.set(0, 0, 1, 'barrel[facing=up]').set(1, 0, 1, 'barrel[facing=%s]' % q.front).set(0, 0, 2, 'barrel[facing=%s]' % q.front).set(-1, 0, 1, 'hay_block'),
        'coats': lambda q: [q.set(i, 0, 5, 'dark_oak_slab[type=top]') for i in (-1, 0, 1)] and [q.set(i, 0, j, ('green_wool', 'red_wool', 'green_wool')[i + 1]) for i in (-1, 1) for j in (3, 4)],
        'plant': lambda q: q.set(0, 0, 1, 'decorated_pot').set(0, 0, 2, 'flowering_azalea_leaves[persistent=true]').set(0, 0, 3, 'azalea_leaves[persistent=true]'),
        'frame': lambda q: [q.set(i, -1, j, 'waxed_cut_copper' if abs(i) == 2 or j in (4, 7) else 'red_terracotta' if i == 0 and j == 5 else 'lime_terracotta' if j == 5 else 'light_blue_terracotta') for i in range(-2, 3) for j in range(4, 8)],
        'trolley': lambda q: q.set(0, 0, 1, 'smooth_quartz_slab[type=top]').set(1, 0, 1, 'smooth_quartz_slab[type=top]').set(0, 0, 2, 'cake').set(1, 0, 2, 'candle[candles=3,lit=true]'),
        'buckets': lambda q: q.set(0, 0, 1, 'cauldron').set(1, 0, 1, 'green_concrete').set(-1, 0, 1, 'barrel[facing=up]').set(-1, 0, 2, 'flower_pot'),
        'web': lambda q: q.set(0, 0, 7, 'cobweb').set(1, 0, 7, 'cobweb').set(0, 0, 6, 'cobweb'),
    }
    for A, side, kind in ((-24, 1, 'ladder'), (-24, -1, 'paper'), (-15, 1, 'crates'), (-13, -1, 'doors'), (-4, 1, 'paper'), (-5, -1, 'buckets'), (36, 1, 'ladder'), (36, -1, 'table'), (72, 1, 'doors'), (108, 1, 'frame'), (108, -1, 'bench'),
                          (144, 1, 'trolley'), (144, -1, 'plant'), (180, -1, 'clock'), (216, 1, 'coats'), (216, -1, 'plant'), (252, 1, 'bench'), (252, -1, 'bench'), (288, 1, 'bench'), (288, -1, 'frame'), (324, 1, 'table'), (324, -1, 'crates'),
                          (396, 1, 'crates'), (396, -1, 'plant'), (432, 1, 'frame'), (432, -1, 'table'), (468, 1, 'coats'), (504, 1, 'bench'), (504, -1, 'frame'), (540, -1, 'clock'), (576, 1, 'table'), (576, -1, 'web'), (612, 1, 'plant'),
                          (612, -1, 'coats'), (648, 1, 'trolley'), (648, -1, 'web'), (684, 1, 'frame'), (684, -1, 'bench'), (712, 1, 'web'), (708, -1, 'crates'), (723, 1, 'clock'), (733, 1, 'table'), (741, -1, 'web')):
        lay[kind](Nook(k, u, A, side))
    # Three camp beds against the north wall of each turn.
    for A in (180, 540):
        q = Nook(k, u, A, 1)
        for i, tint in ((-3, 'light_gray'), (1, 'green')):
            x, y, z = q.at(i, 0, 1)
            k.bed(x, y, z, 'east', tint)
        q.set(0, 0, 1, 'barrel[facing=up]').set(0, 0, 2, 'candle[candles=2,lit=true]')
    # Where the numbers meet. A line on the floor and a table with two books.
    q = Nook(k, u, 360, 1)
    for d in range(0, 7):
        x, y, z = q.at(0, d, 0)
        k.set(x, y, z, 'yellow_concrete')
    for i in (-1, 0, 1):
        q.set(i, 0, 1, 'dark_oak_planks' if i == 0 else 'dark_oak_slab[type=top]')
    q.set(-1, 0, 2, 'white_carpet').set(1, 0, 2, 'light_gray_carpet').set(0, 0, 2, LAMP)
    q.set(-2, 0, 1, 'dark_oak_stairs[facing=east]').set(2, 0, 1, 'dark_oak_stairs[facing=west]')
    x, y, z = Nook(k, u, 360, -1).at(-2, 0, 1)
    k.note(x, y, z, 'Corridor Log', 'We numbered the doors on the left. Then we numbered the doors on the right. The numbers meet in the middle and disagree.',
           'The doors all open on the grass. We checked each one. Nobody has come in by the grass. The corridor is getting longer on the side where we are not looking.',
           'It is the same grass, the same lamp and the same chair. From door 40 the chair is a little warmer.', facing='south')
    x, y, z = Nook(k, u, 360, -1).at(1, 0, 1)
    k.loot(x, y, z, 'south', 'doors_corridor', 'chest')
    x, y, z = Nook(k, u, -19, 1).at(0, 0, 1)
    k.note(x, y, z, 'Site Note', 'Day 3. The corridor is four doors longer than it was last night. The new ones are not painted yet.',
           'Whoever has the pencil, please put it back. It is as long as the street, so we will notice.', facing='north')


def corridor_court(k, u, S):
    """The bit of grass all the doors open on: a lamp, a chair, tea for one, and a post that says where to go."""
    X, Z = u.cx, u.cz
    k.yard(X, Z, 13.5, 0.8, {TURF: 9, 'moss_block': 1}, 2.0)
    k.disc(X, S + 1, Z, 2.4, CREAM).disc(X, S + 1, Z, 1.2, 'cc:sill_stone')
    for y in range(S + 1, S + 36):
        k.set(X, y, Z, 'stripped_dark_oak_log[axis=y]' if y % 8 else 'waxed_cut_copper')
    k.set(X, S + 36, Z, 'waxed_cut_copper').set(X, S + 37, Z, LAMP)
    for top, ways, texts in ((34, ('east', 'west'), ('1', '40')), (26, ('north', 'south'), ('12', '12')), (18, ('west', 'east'), ('20', '21')), (10, ('south', 'north'), ('30', '13'))):
        for way, text in zip(ways, texts):
            tint, ink = (('waxed_oxidized_cut_copper', 'smooth_sandstone'), ('red_terracotta', 'smooth_sandstone'))[(top // 8 + ways.index(way)) % 2]
            dx, dz = {'east': (1, 0), 'west': (-1, 0), 'north': (0, -1), 'south': (0, 1)}[way]
            for i in range(1, 12):
                for j in range(7):
                    if i < 9 or abs(j - 3) <= 11 - i:
                        k.set(X + dx * i, S + top - j, Z + dz * i, tint)
            for face in (('south', 'north') if dx else ('east', 'west')):
                fx, fz = {'east': (1, 0), 'west': (-1, 0), 'north': (0, -1), 'south': (0, 1)}[face]
                letters(k, text, X + dx * 5 + fx, S + top - 1, Z + dz * 5 + fz, face, ink)
    k.lamp(X + 6, S + 1, Z + 6, 4, 'dark_oak_fence', None, LAMP, 'cobblestone_wall')
    k.set(X + 4, S + 1, Z + 7, 'spruce_slab[type=top]').set(X + 4, S + 2, Z + 7, 'candle[candles=1,lit=true]')
    k.set(X + 3, S + 1, Z + 7, 'spruce_stairs[facing=west]')
    for a in range(0, 360, 24):
        x, z = round(X + 11.5 * math.cos(math.radians(a))), round(Z + 11.5 * math.sin(math.radians(a)))
        if k.empty(x, S + 1, z) and not k.empty(x, S, z):
            k.set(x, S + 1, z, ('short_grass', 'azure_bluet', 'short_grass', 'poppy', 'fern')[a // 24 % 5])


def corridor_yard(k, u, S):
    X, Z = u.cx + u.before, u.cz + u.R
    path = {'coarse_dirt': 4, 'packed_mud': 3, TURF: 2}
    k.path([(107, Z), (X + 2, Z)], 4, path, S)
    k.path([(X - 6, Z + 6), (66, Z + 9), (50, Z + 9), (34, Z + 9), (22, Z + 6)], 3, path, S)
    # Steps down from the first open doors.
    for A, side in ((18, -1), (54, 1)):
        B = u.floor(A)[0]
        ox, oz = u.out(A)
        wx, wz = u.on(A)
        up = side_of(-side * ox, -side * oz)
        for n in range(1, B - S + 1):
            for w in (-1, 0, 1):
                x = round(u.cx + ox * (u.R + side * (6.6 + n)) + wx * w)
                z = round(u.cz + oz * (u.R + side * (6.6 + n)) + wz * w)
                y = B - n + 1
                if y > S:
                    k.set(x, y - (0 if n else 1), z, 'smooth_sandstone_stairs[facing=%s]' % up)
                    for yy in range(S + 1, y):
                        k.soft(x, yy, z, CREAM)
    # What was rubbed out, and what came off the rubber.
    for x in range(X - 3, X + 9):
        for z in range(Z + 7, Z + 12):
            q = grit(x, 0, z, 2.2, 4.0)
            if q > -0.1 and z < k.size[2]:
                k.set(x, S, z, 'light_gray_concrete_powder' if q > 0.1 else TURF)
            if q > 0.5:
                k.set(x, S + 1, z, 'pink_carpet')
    for x, z in ((X - 1, Z + 8), (X + 4, Z + 9), (X + 6, Z + 7)):
        k.set(x, S + 1, z, 'pink_wool')
    # Timber, slates and doors that wait their turn.
    for i in range(8):
        for j in range(3 - (i > 5)):
            k.set(72 + i, S + 1 + j, Z + 8, 'stripped_birch_log[axis=x]').set(72 + i, S + 1, Z + 9, 'birch_log[axis=x]')
    for i, tint in enumerate(('white_terracotta', 'smooth_sandstone', 'white_terracotta', 'smooth_sandstone')):
        k.fill(62, S + 1 + i, Z + 9 + (i % 2), 67, S + 1 + i, Z + 11, tint)


def corridor_pencil(k, S):
    """The pencil. It is as long as the street and leans on the last turn."""
    tip, rest = np.array((96.0, S + 0.8, 57.0)), np.array((67.0, S + 43.0, 46.5))
    way = (rest - tip) / np.linalg.norm(rest - tip)
    long = np.linalg.norm(rest - tip) + 9
    end = tip + way * long
    lo, hi = np.minimum(tip, end) - 5, np.maximum(tip, end) + 5
    P = s.space(*[max(0, int(v)) for v in lo], *[min(k.size[i] - 1, int(hi[i]) + 1) for i in range(3)])
    side = np.cross(way, (0, 1, 0))
    side /= np.linalg.norm(side)
    up = np.cross(side, way)
    rel = [P[i] - tip[i] for i in range(3)]
    t = sum(rel[i] * way[i] for i in range(3))
    a = sum(rel[i] * side[i] for i in range(3))
    b = sum(rel[i] * up[i] for i in range(3))
    hexa = np.maximum.reduce([np.abs(a * math.cos(q) + b * math.sin(q)) for q in (0, math.pi / 3, -math.pi / 3)])
    r = 3.3
    cone = 11.0
    d = np.where(t < cone, np.hypot(a, b) - np.maximum(0.6, t / cone * 3.5), np.where(t > long - 9, np.hypot(a, b) - 3.3, hexa - r))
    d = np.maximum(d, np.maximum(-t, t - long))
    x0, y0, z0 = (int(P[i][0, 0, 0]) for i in range(3))
    for i, j, m in np.argwhere(d < 0):
        tt, aa, bb = float(t[i, j, m]), float(a[i, j, m]), float(b[i, j, m])
        face = math.floor((math.degrees(math.atan2(bb, aa)) + 30) / 60) % 6
        edge = abs((math.degrees(math.atan2(bb, aa)) + 30) % 60 - 30)
        if tt < 3.6:
            block = 'black_concrete'
        elif tt < cone - 1.2 + 1.8 * (edge / 30):
            block = 'birch_planks' if (int(tt) + face) % 4 else 'stripped_birch_wood'
        elif tt < long - 9:
            block = ('yellow_concrete', 'yellow_terracotta', 'yellow_concrete', 'orange_terracotta', 'yellow_terracotta', 'orange_terracotta')[face]
            if long - 14 < tt < long - 13:
                block = 'dark_oak_planks'
        elif tt < long - 5:
            block = 'waxed_exposed_cut_copper' if int(tt * 1.01) % 2 else 'waxed_copper_block'
        else:
            block = 'pink_concrete' if tt < long - 1.2 or (int(aa) + int(bb)) % 3 else 'pink_terracotta'
        k.set(int(i) + x0, int(j) + y0, int(m) + z0, block)


# the Room With One Wall

HIDE, TICK = {'dark_oak_planks': 4, 'cc:jamb_timber': 2}, ('white_wool', 'white_wool', 'light_blue_wool')
QUILT = ('red_wool', 'white_wool', 'green_wool', 'yellow_wool', 'light_blue_wool', 'brown_wool', 'pink_wool')


def big_paper(x, y):
    """The paper of the one wall: a stripe, and between two stripes a rose on its stalk."""
    m, n = (x - 8) % 8, (y + (4 if (x - 8) // 8 % 2 else 0)) % 9
    if m < 2:
        return 'pink_terracotta' if m == 0 or y % 3 else 'white_terracotta'
    u, v = m - 5, n - 5
    if abs(u) + abs(v) <= 1:
        return 'red_terracotta'
    if (u, v) in ((0, -2), (0, -3), (-1, -3), (1, -2)):
        return 'green_terracotta'
    return 'white_terracotta'


def one_wall(c):
    k = Field(c.build('doors_one_wall', (78, 54, 76), 'a room that was written up as a room: a bed, a lamp and a wall. The wall is as high as a church and the crew lives inside it like mice. Its door was taken out and '
                      'stands by itself in the middle of the floor, and the second wall got as far as three bricks'), 6)
    S = 6
    wall_floor(k, S)
    wall_body(k, S)
    wall_front(k, S)
    wall_back(k, S)
    wall_inside(k, S)
    wall_bed(k, S)
    wall_lamp(k, S)
    wall_free_door(k, S)
    wall_bricks(k, S)
    wall_small(k, S)
    # The path keeps off the beds of the garden.
    for x in range(12, 24):
        for z in range(6, 15, 2):
            if not 16 <= x <= 18 and not k.empty(x, S + 1, z):
                k.set(x, S, z, 'moss_block')
    k.settle()


def wall_floor(k, S):
    """Boards as wide as a street that stop where the job stopped, and white lines where the other walls were to go."""
    for x in range(8, 70):
        n = (x - 8) // 6
        end = (58, 66, 61, 69, 64, 71, 67, 62, 68, 60, 55)[n % 11] + ((x - 8) % 6 in (2, 3))
        for z in range(27, end):
            k.set(x, S, z, 'dark_oak_planks' if (x - 8) % 6 == 5 else ({'cc:jamb_timber': 5, 'spruce_planks': 1}, {'spruce_planks': 4, 'stripped_spruce_wood': 1}, {'cc:jamb_timber': 2, 'spruce_planks': 2})[n % 3])
    for z in range(27, 74):
        for x in (7, 70):
            if z % 6 > 1:
                k.soft(x, S, z, 'white_concrete_powder')
    for x in range(7, 71):
        if x % 6 > 1:
            k.soft(x, S, 74, 'white_concrete_powder')
    for x, z in ((7, 74), (70, 74), (7, 50)):
        k.set(x, S + 1, z, 'dark_oak_fence').set(x, S + 2, z, 'dark_oak_fence')
    # The rug, with its fringe.
    for x in range(21, 43):
        for z in range(44, 67):
            e = min(x - 21, 42 - x, z - 45, 65 - z)
            if e < 0:
                if (x % 2) == 0:
                    k.set(x, S, z, 'white_wool')
                continue
            a, b = abs(x - 31.5), abs(z - 55)
            k.set(x, S, z, 'red_wool' if e in (0, 1) else 'yellow_wool' if e == 2 else 'red_wool' if e == 3 else 'white_wool' if abs(a / 6.5 + b / 7.0 - 1) < 0.13 else 'light_blue_wool' if a / 6.5 + b / 7.0 < 0.45 else 'green_wool' if a / 6.5 + b / 7.0 < 1 else 'red_wool')


def wall_body(k, S):
    for x in range(8, 62):
        for y in range(S, S + 38):
            k.set(x, y, 26, big_paper(x, y))
            k.set(x, y, 20, LATH if (y - S) % 7 else 'stripped_birch_wood')
            for z in range(21, 26):
                k.set(x, y, z, STUD if x in (8, 61) else 'air' if y > S else {'spruce_planks': 4, 'cc:jamb_timber': 3})
    for f in (7, 14, 21, 29, 37):
        k.fill(9, S + f, 21, 60, S + f, 25, {'spruce_planks': 4, 'cc:jamb_timber': 3})
        for x in range(9, 61, 4):
            k.fill(x, S + f - 1, 21, x, S + f - 1, 25, 'dark_oak_slab[type=top]')
    # What is left of the hole a door was in, and nothing lives to the left of it.
    k.fill(9, S + 1, 21, 10, S + 28, 25, LATH)
    k.fill(11, S + 1, 20, 23, S + 28, 26, 'dark_oak_planks')
    k.fill(12, S + 1, 20, 22, S + 27, 26, 'air')
    k.fill(11, S, 19, 23, S, 28, CREAM)
    # The window.
    k.fill(40, S + 15, 20, 55, S + 28, 26, CREAM)
    k.fill(41, S + 15, 20, 54, S + 28, 26, 'air')
    for x in range(41, 55):
        for y in range(S + 15, S + 29):
            bar = x in (41, 54, 47, 48) or y in (S + 15, S + 28, S + 21, S + 22)
            k.set(x, y, 23, 'smooth_sandstone' if bar else 'glass')
            if bar:
                k.set(x, y, 24, 'smooth_sandstone').set(x, y, 22, 'smooth_sandstone')
    k.fill(38, S + 14, 19, 57, S + 14, 30, CREAM)
    k.fill(38, S + 13, 28, 57, S + 13, 29, CREAM)


def wall_front(k, S):
    """The side with the paper: skirting, dado, picture rail and cornice, and what hangs on it."""
    hole = lambda x: 10 <= x <= 24
    for x in range(8, 62):
        if not hole(x):
            k.fill(x, S + 1, 27, x, S + 6, 27, FELT).fill(x, S + 1, 28, x, S + 4, 28, FELT)
            k.set(x, S + 5, 28, 'dark_prismarine_stairs[facing=north]').set(x, S + 6, 27, 'waxed_oxidized_cut_copper')
            for y in range(S + 7, S + 14):
                m = (x - 25) % 9
                rim = m == 8 or y in (S + 7, S + 13)
                edge = m in (0, 7) or y in (S + 8, S + 12)
                k.set(x, y, 26, 'waxed_oxidized_cut_copper' if rim else FELT if edge else 'waxed_weathered_cut_copper')
                if rim:
                    k.set(x, y, 27, 'waxed_oxidized_cut_copper')
            k.set(x, S + 14, 27, CREAM)
            k.set(x, S + 14, 28, 'smooth_sandstone_slab[type=top]') if k.empty(x, S + 14, 28) else None
        k.set(x, S + 34, 27, 'dark_oak_planks')
        for y in (S + 35, S + 36):
            k.set(x, y, 26, 'white_terracotta')
        k.set(x, S + 35, 26, 'yellow_stained_glass' if x % 4 == 2 and 9 < x < 60 else CREAM)
        k.fill(x, S + 36, 27, x, S + 36, 27, 'smooth_sandstone_stairs[facing=north,half=top]')
        k.fill(x, S + 37, 26, x, S + 37, 28, CREAM).fill(x, S + 38, 26, x, S + 38, 29, CREAM)
        k.set(x, S + 37, 29, 'smooth_sandstone_stairs[facing=north,half=top]')
        k.set(x, S + 39, 29, 'smooth_sandstone_slab').set(x, S + 39, 28, 'smooth_sandstone_slab').set(x, S + 39, 27, 'smooth_sandstone_slab').set(x, S + 39, 26, 'smooth_sandstone_slab')
    # Round the hole and round the window.
    for z in (27, 28):
        o = z == 28
        k.fill(10, S + 1, z, 11 - o, S + 28, z, CREAM).fill(23 + o, S + 1, z, 24, S + 28, z, CREAM).fill(10, S + 28 + o, z, 24, S + 29, z, CREAM)
        k.fill(39, S + 15, z, 40 - o, S + 29, z, CREAM).fill(55 + o, S + 15, z, 56, S + 29, z, CREAM).fill(39, S + 29 + o, z, 56, S + 30, z, CREAM)
    # The curtains, one of them drawn.
    k.fill(36, S + 32, 30, 59, S + 32, 30, 'waxed_cut_copper')
    for x in (36, 59):
        P = s.space(x - 2, S + 30, 28, x + 2, S + 34, 32)
        s.put(k, P, s.ball(P, (x, S + 32, 30), 1.6), 'waxed_cut_copper')
        k.fill(x, S + 32, 27, x, S + 32, 29, 'waxed_cut_copper')
    for x0, x1, tie in ((37, 45, 38.0), (54, 58, 57.5)):
        for x in range(x0, x1 + 1):
            for y in range(S + 9, S + 33):
                v = (y - S - 9) / 23
                far = abs(v - 0.42)
                pull = max(0.24, min(1.0, far * 2.6)) if v > 0.12 else 0.75
                u = (x - tie) / pull
                src = tie + u
                if not x0 - 0.5 <= src <= x1 + 0.5:
                    continue
                z = 30 + round(0.9 * math.sin(u * 1.9))
                k.set(x, y, z, 'red_terracotta' if abs(far) < 0.03 else 'green_terracotta' if int(u * 1.0) % 3 == 0 else 'green_wool')
    # The switch. Somebody has put tape over it.
    k.fill(25, S + 17, 27, 27, S + 21, 27, 'smooth_quartz')
    k.set(26, S + 19, 28, 'white_concrete').set(26, S + 20, 28, 'smooth_quartz_slab')
    k.set(26, S + 18, 27, 'black_concrete')
    for x, y in ((25, 17), (26, 18), (27, 19)):
        k.set(x, S + y, 28, 'yellow_concrete')
    # The socket: two holes to look out of on the left, a plug as big as a barrel on the right.
    k.fill(28, S + 8, 27, 38, S + 12, 27, 'smooth_quartz')
    k.fill(28, S + 8, 26, 38, S + 12, 26, 'smooth_quartz')
    for x, y in ((29, S + 9), (31, S + 9), (30, S + 11)):
        k.set(x, y, 27, 'air').set(x, y, 26, 'air')
    P = s.space(32, S + 6, 28, 40, S + 14, 33)
    s.put(k, P, s.box(P, (36, S + 10, 29.6), (2.3, 2.3, 1.8), 0.8), 'gray_concrete')
    s.put(k, P, s.limb(P, (36, S + 9, 31), (36, S + 7.5, 32.6), 0.9), 'black_concrete')
    portrait(k, S)
    # A strip that came off, and what is under it.
    for x in range(58, 62):
        for y in range(S + 20, S + 34):
            k.set(x, y, 26, LATH if y % 4 else STUD)
    for i in range(16):
        y, z = S + 21 + round(4.4 * math.cos(i / 15 * 2.4)) - i // 3, 27 + round(4.0 * math.sin(min(1, i / 11) * 2.2)) + (i > 11) * -1
        for x in range(58, 62):
            k.set(x, y, z, 'white_terracotta' if i % 4 else 'pink_terracotta') if i else None
    # The mouse hole.
    k.fill(30, S + 1, 26, 32, S + 4, 28, 'air')
    k.set(30, S + 4, 28, 'dark_prismarine_stairs[facing=west,half=top]').set(32, S + 4, 28, 'dark_prismarine_stairs[facing=east,half=top]')
    for x in (29, 33):
        k.set(x, S + 3, 29, HANG).set(x, S + 4, 29, 'dark_oak_fence').set(x, S + 5, 29, 'dark_oak_slab[type=top]')
    k.fill(30, S + 1, 29, 32, S + 1, 30, 'brown_carpet')
    # Where the second wall was to be tied in: bricks that stick out every other row.
    for side, x0 in ((-1, 7), (1, 62)):
        for n in range(9):
            y = S + 1 + n * 4
            for i in range(4 if n % 2 == 0 else 2):
                for j in range(4):
                    k.fill(x0 + side * i, y + j, 21, x0 + side * i, y + j, 26, 'light_gray_concrete' if j == 3 or i == 0 and n % 2 == 0 else {'red_terracotta': 4, 'terracotta': 2, 'bricks': 1})


def portrait(k, S):
    """Whoever keeps the door, in oils. His eyes are holes and somebody is mostly behind them."""
    x0, y0 = 29, S + 17
    for x in range(x0, x0 + 10):
        for y in range(y0, y0 + 14):
            e = min(x - x0, x0 + 9 - x, y - y0, y0 + 13 - y)
            if e == 0:
                k.set(x, y, 27, 'waxed_cut_copper')
                if (x - x0) in (0, 9) and (y - y0) in (0, 13) or (x - x0) in (4, 5):
                    k.set(x, y, 28, 'waxed_cut_copper')
                continue
            i, j = abs(x - x0 - 4.5), y - y0
            block = 'brown_terracotta'
            if j < 5 and i <= (3.5 if j < 4 else 2.5):
                block = 'red_concrete' if i > 0.6 else 'waxed_cut_copper' if j % 2 else 'red_terracotta'
            if 5 <= j <= 10 and i <= 2.5:
                block = 'white_terracotta' if i < 2 or 6 <= j <= 9 else 'brown_terracotta'
            if j == 6 and i < 2:
                block = 'gray_wool'
            if j == 7 and i == 1.5:
                block = 'air'
            if j >= 10 and i <= 3.5 - (j == 12):
                block = 'black_concrete' if j == 10 else 'waxed_cut_copper' if i < 1 and j == 11 else 'dark_prismarine'
            k.set(x, y, 26, block)


def wall_back(k, S):
    """The side without paper. Laths, props with sacks on their feet, and the back windows of whoever lives in there."""
    for x in range(8, 62):
        inside = 11 <= x <= 23
        if (x - 9) % 4 == 0 and not 12 <= x <= 22 and not 40 <= x <= 55:
            k.fill(x, S + 1, 19, x, S + 36, 19, STUD)
        for f in (7, 14, 21, 29, 36):
            if not (12 <= x <= 22 and f < 28) and not (41 <= x <= 54 and 14 < f < 29):
                k.set(x, S + f, 19, 'stripped_spruce_wood')
        if not inside:
            k.set(x, S + 1, 19, CREAM)
        k.set(x, S + 37, 20, 'stripped_spruce_wood').set(x, S + 37, 19, 'dark_oak_slab[type=top]')
        k.soft(x, S + 38, 19, 'dark_oak_fence') if not 28 <= x <= 29 else None
    k.fill(10, S + 1, 19, 11, S + 28, 19, CREAM).fill(23, S + 1, 19, 24, S + 28, 19, CREAM).fill(10, S + 28, 19, 24, S + 28, 19, CREAM)
    k.fill(39, S + 14, 19, 40, S + 29, 19, CREAM).fill(55, S + 14, 19, 56, S + 29, 19, CREAM).fill(39, S + 29, 19, 56, S + 29, 19, CREAM)
    # Small windows for small people.
    for x, f in ((36, 1), (46, 1), (56, 1), (27, 8), (36, 8), (46, 8), (56, 8), (27, 15), (36, 15), (59, 15), (27, 22), (36, 22), (59, 22), (12, 30), (20, 30), (28, 30), (36, 30), (56, 30)):
        k.fill(x - 1, S + f + 1, 19, x + 2, S + f + 4, 19, CREAM)
        k.fill(x, S + f + 2, 19, x + 1, S + f + 3, 19, 'air')
        k.fill(x, S + f + 2, 20, x + 1, S + f + 3, 20, 'glass_pane')
        if (x + f) % 3 == 0:
            k.fill(x, S + f + 1, 18, x + 1, S + f + 1, 18, 'grass_block').fill(x, S + f + 2, 18, x + 1, S + f + 2, 18, ('poppy', 'azure_bluet', 'dandelion')[(x // 3) % 3])
    # The props.
    for n, x in enumerate((9, 31, 43, 57)):
        P = s.space(x - 2, S, 0, x + 3, S + 36, 20)
        a, b = (x + 0.5, S + 33, 18.5), (x + 0.5, S + 0.5, 3.5)
        s.put(k, P, s.both(s.limb(P, a, b, 1.05), S - P[1]), STUD)
        s.put(k, P, s.limb(P, (x + 0.5, S + 14, 19), (x + 0.5, S + 14, 10), 0.75), 'stripped_spruce_wood')
        s.put(k, P, s.limb(P, (x + 0.5, S + 24, 19), (x + 0.5, S + 24, 14.5), 0.75), 'stripped_spruce_wood')
        for i, (dx, dz, dy) in enumerate(((-1.6, 3.0, 0), (1.9, 2.6, 0), (0.4, 1.4, 0), (0.3, 3.6, 1.5))):
            Q = s.space(int(x + dx) - 3, S + 1, 0, int(x + dx) + 4, S + 5, 8)
            s.put(k, Q, s.both(s.egg(Q, (x + dx, S + 1.9 + dy, dz), (2.2, 1.3, 1.5)), S + 1 - Q[1]), ('white_wool', 'light_gray_wool', 'white_wool', 'brown_wool')[(i + n) % 4])
    # Washing between the props, and the stove pipe.
    for (x0, x1), y, z in (((34, 42), S + 12, 9), ((46, 56), S + 17, 11)):
        tints = ('white_wool', None, 'red_wool', 'white_wool', None, 'green_wool', 'light_blue_wool', None, 'white_wool', 'pink_wool')
        for x in range(x0 - 2, x1 + 1):
            k.soft(x, y, z, 'spruce_fence')
            tint = tints[(x - x0) % len(tints)]
            if tint and x0 <= x < x1:
                k.set(x, y - 1, z, tint).set(x, y - 2, z, tint)
    k.fill(38, S + 5, 19, 38, S + 5, 21, 'polished_blackstone')
    for y in range(S + 5, S + 43):
        k.set(38, y, 18, 'polished_blackstone_wall' if y > S + 5 else 'polished_blackstone')
    k.set(38, S + 43, 18, 'campfire[lit=true,signal_fire=false]')
    # The back door.
    k.fill(25, S + 1, 19, 28, S + 4, 19, CREAM)
    k.fill(26, S + 1, 19, 27, S + 3, 20, 'air')
    k.fill(26, S + 1, 18, 27, S + 1, 18, 'brown_carpet')
    k.set(28, S + 4, 18, 'dark_oak_slab').set(28, S + 3, 18, HANG)
    # Their garden: rows, a bench and a barrel.
    for x in range(12, 24):
        for z in range(6, 15):
            if x < 16 or x > 18:
                k.set(x, S, z, 'coarse_dirt' if z % 2 else 'moss_block')
                if z % 2 == 0 and (x * 5 + z) % 3:
                    k.set(x, S + 1, z, ('fern', 'azalea', 'pumpkin', 'short_grass', 'poppy')[(x * 3 + z) % 5])
    k.bench(33, S + 1, 16, 'north', 3, 'spruce_stairs')
    k.set(37, S + 1, 16, 'barrel[facing=up]').set(37, S + 2, 16, 'potted_poppy')


def wall_inside(k, S):
    """Five floors, five blocks deep. The stairs go along the back, whoever lives there along the front."""
    up = lambda x, f, way, n, z: k.flight(x, S + f + 1, z, way, n, 2, 'dark_oak_stairs', None, None, 4)
    k.fill(24, S + 1, 21, 24, S + 36, 25, 'air')
    k.fill(24, S + 7, 21, 24, S + 7, 25, 'spruce_planks').fill(24, S + 14, 21, 24, S + 14, 25, 'spruce_planks').fill(24, S + 21, 21, 24, S + 21, 25, 'spruce_planks').fill(24, S + 29, 21, 24, S + 29, 25, 'spruce_planks')
    up(44, 0, 'east', 7, 21)
    up(39, 7, 'west', 7, 22)
    up(31, 14, 'west', 7, 22)
    up(30, 21, 'east', 8, 21)
    up(44, 29, 'east', 8, 21)
    for x, f in ((46, 7), (33, 14), (25, 21), (33, 29), (47, 37)):
        for i in range(4 if f != 37 else 5):
            k.soft(x + i, S + f + 1, 23, 'dark_oak_fence')
    def lamp(x, f, z=23):
        y = S + f + (7 if f in (21, 29) else 6)
        y = y if k.empty(x, y, z) else y - 1
        k.set(x, y, z, HANG)
        if 'slab' in (k.get(x, y + 1, z) or ''):
            k.set(x, y + 1, z, 'dark_oak_planks')
    for x, f in ((27, 0), (34, 0), (42, 0), (52, 0), (58, 0), (26, 7), (31, 7), (42, 7), (52, 7), (58, 7), (26, 14), (37, 14), (27, 21), (38, 21), (12, 29), (18, 29), (24, 29), (30, 29), (42, 29), (55, 29)):
        lamp(x, f)
    y = S + 1
    # Behind the skirting: boots, coats, a stove, a table and everything that was ever found under the bed.
    k.set(28, y, 25, 'dark_oak_stairs[facing=south]')
    for x, tint in ((33, 'green'), (34, 'red'), (35, 'green')):
        k.set(x, y + 3, 25, 'dark_oak_slab[type=top]').set(x, y + 2, 25, tint + '_wool').set(x, y + 1, 25, tint + '_wool')
    k.set(33, y, 25, 'brown_carpet').set(35, y, 25, 'brown_carpet')
    k.stove(38, y, 21, 'south', 4)
    k.set(39, y, 21, 'smooth_stone').set(39, y + 1, 21, 'cauldron').set(40, y, 21, 'smooth_stone').set(40, y + 1, 21, 'decorated_pot').set(41, y, 21, 'water_cauldron[level=2]')
    k.table(38, y, 25, 5, 1, 'spruce', (LAMP, 'cake', 'white_carpet')).zone('post', 40, y, 23, 40, y, 23)
    for x in (38, 40, 42):
        k.set(x, y, 24, 'spruce_stairs[facing=north]')
    k.crates(53, y, 23, 7)
    k.shelves(56, y, 25, 'north', 4, 4, 0.5)
    k.set(59, y, 21, 'hay_block').set(58, y, 21, 'hay_block').set(59, y + 1, 21, 'barrel[facing=up]')
    # Behind the dado: easy chairs in front of the socket, which is the best view there is.
    y = S + 8
    for x in (29, 31):
        k.set(x, y, 24, 'dark_oak_stairs[facing=north]')
    k.set(30, y, 24, 'dark_oak_slab[type=top]').set(30, y + 1, 24, LAMP)
    k.rug(26, 22, 32, 24, y, 'red', 'white')
    k.shelves(25, y, 21, 'south', 1, 4, 0.1).shelves(26, y, 21, 'south', 5, 4, 0.2)
    k.table(41, y, 24, 5, 2, 'dark_oak', (LAMP, 'white_carpet', 'light_gray_carpet', 'candle[candles=3,lit=true]', 'red_carpet'))
    for x in (42, 44):
        k.set(x, y, 23, 'spruce_stairs[facing=north]')
    k.shelves(56, y, 25, 'north', 4, 4, 0.3)
    k.set(56, y, 21, 'barrel[facing=up]').set(57, y, 21, 'barrel[facing=up]')
    k.ladder(60, 23, S + 8, S + 30, 'west')
    # Behind the switch.
    y = S + 15
    for i, x in enumerate((25, 26, 27)):
        k.set(x, y + 1, 25, 'lever[face=wall,facing=north,powered=%s]' % ('true' if i == 1 else 'false'))
        k.set(x, y + 3, 25, 'waxed_copper_bulb[lit=%s]' % ('true' if i == 1 else 'false'))
        k.set(x, y + 4, 25, CHAIN).set(x, y + 5, 25, CHAIN)
    k.set(24, y, 25, 'barrel[facing=up]').set(24, y + 1, 25, 'candle[candles=1,lit=true]')
    k.set(28, y, 25, 'dark_oak_slab[type=top]').set(29, y, 25, 'dark_oak_slab[type=top]').set(29, y + 1, 25, 'yellow_carpet')
    k.set(29, y, 24, 'dark_oak_stairs[facing=north]')
    k.stand(37, y, 24, 180, 'doorframe')
    k.note(31, y, 25, 'The Switch', 'This is the switch for the lamp. We turned it off and nothing got darker.',
           'We went outside and looked at the sun for a while. It has not moved since we came. Somebody has left it on.',
           'There is tape over the switch now. Nobody touches it until we know which one it is.', facing='north')
    k.crates(34, y, 24, 4, spread=1)
    # Behind the portrait: a step to stand on, brushes and the paint for the parts that wear off.
    y = S + 22
    k.fill(31, y, 25, 36, y, 25, 'dark_oak_planks')
    k.set(38, y, 25, 'barrel[facing=up]').set(38, y + 1, 25, 'red_concrete').set(39, y, 25, 'cauldron').set(39, y, 24, 'barrel[facing=up]').set(39, y + 1, 24, 'flower_pot')
    k.shelves(26, y, 25, 'north', 3, 4, 0.3)
    k.set(24, y, 25, 'spruce_stairs[facing=west]')
    # Two cupboards on the way up the ladder.
    for f, things in ((14, ('white_wool', 'light_blue_wool', 'pink_wool')), (21, ('barrel[facing=up]', 'hay_block', 'barrel[facing=west]'))):
        k.fill(57, S + f + 1, 24, 59, S + f + 1, 25, 'spruce_planks')
        for i, block in enumerate(things):
            k.set(57 + i, S + f + 2, 25, block)
    k.set(58, S + 20, 23, HANG).set(58, S + 28, 23, HANG)
    k.loot(57, S + 23, 24, 'north', 'doors_one_wall', 'barrel')
    # Behind the cornice: eight beds in a row, and at the far end the one with the chest.
    y = S + 30
    for i, x in enumerate((11, 14, 17, 20, 23, 26, 40)):
        k.bed(x, y, 24, 'south', ('red', 'green', 'white', 'red', 'light_blue', 'green', 'white')[i])
        k.set(x + 1, y, 25, 'spruce_planks').set(x + 1, y + 1, 25, 'candle[candles=1,lit=%s]' % ('true' if i % 3 else 'false'))
    k.loot(9, y, 23, 'east', 'doors_one_wall', 'chest')
    k.set(9, y, 21, 'barrel[facing=up]').set(9, y + 1, 21, LAMP)
    k.rug(11, 21, 27, 22, y, 'light_gray', 'white')
    k.note(30, y, 25, 'House Rules', 'No hammering on the paper side. No running behind the skirting. Whoever sleeps in the big bed makes the big bed. That takes four of us.',
           'Do not feed what is in the trap. Do not go in the trap for the cake. We have been over this.', facing='north')
    k.table(54, y, 24, 4, 2, 'spruce', (LAMP, 'white_carpet', 'flower_pot'))
    k.set(55, y, 23, 'spruce_stairs[facing=north]').set(57, y, 23, 'spruce_stairs[facing=north]')
    # Up on top: chairs that look at the sun, pots and a box somebody keeps things in.
    y = S + 38
    for x in (30, 33, 36):
        k.set(x, y, 23, 'spruce_stairs[facing=%s]' % 'north')
    k.set(31, y, 23, 'barrel[facing=up]').set(31, y + 1, 23, 'candle[candles=3,lit=true]')
    for x in (12, 18, 25, 41, 57):
        k.set(x, y, 24, 'decorated_pot').set(x, y + 1, 24, ('azalea' if x % 2 else 'flowering_azalea') + '_leaves[persistent=true]')
    k.fill(28, y - 1, 18, 29, y - 1, 18, 'dark_oak_slab[type=top]')
    for x in (9, 60):
        k.set(x, y, 22, 'dark_oak_fence').set(x, y + 1, 22, LAMP)


def wall_bed(k, S):
    """The bed. Four people make it."""
    X, Z = 47.5, 46
    P = s.space(36, S, 31, 59, S + 24, 63)
    for x in (40, 55):
        for z in (33.4, 60):
            s.put(k, P, s.both(s.lathe(P, (x, S + 1, z), (x, S + (23 if z < 40 else 15), z), [(0, 1.3), (0.08, 2.0), (0.2, 1.4), (0.9, 1.5), (0.95, 2.1), (1, 1.6)], False), S + 1 - P[1], P[1] - S - (23 if z < 40 else 15)), HIDE)
            s.put(k, P, s.ball(P, (x, S + (24 if z < 40 else 16), z), 1.9), 'waxed_cut_copper')
    # Head and foot.
    for z0, high in ((33, 18), (60, 11)):
        for x in range(41, 55):
            u = (x - X) / 7
            top = S + high + round((4 if z0 == 33 else 2) * math.cos(u * math.pi / 2))
            for y in range(S + 4, top + 1):
                panel = (x - 41) % 5 in (1, 2, 3) and S + 7 < y < top - 2
                k.set(x, y, z0, 'cc:jamb_timber' if panel else 'dark_oak_planks')
                if not panel:
                    k.set(x, y, z0 + 1 if z0 == 33 else z0 - 1, 'dark_oak_planks')
            k.set(x, top + 1, z0, 'dark_oak_slab')
    k.fill(40, S + 5, 34, 40, S + 7, 59, 'dark_oak_planks').fill(55, S + 5, 34, 55, S + 7, 59, 'dark_oak_planks')
    k.fill(41, S + 6, 34, 54, S + 6, 59, {'spruce_planks': 5, 'stripped_spruce_wood': 1})
    s.put(k, P, s.both(s.box(P, (X, S + 9, 46.7), (7.8, 2.6, 12.6), 1.3), S + 7 - P[1]), lambda x, y, z: TICK[(x + 1) % 3])
    for x, tilt in ((43.6, 8), (51.4, -5)):
        Q = s.turned(P, (x, S + 12.6, 38), tilt, 0, 0)
        s.put(k, P, s.egg([Q[2], Q[1], Q[0]], (0, 0, 0), (3.5, 1.9, 2.8)), lambda x, y, z: 'white_wool' if y > S + 11 else 'light_gray_wool')
    k.fill(41, S + 7, 34, 54, S + 11, 34, 'white_wool')
    # The quilt, turned down, off on one side and down to the rug.
    wide, inner = s.box(P, (X, S + 9.4, 51.2), (8.9, 3.2, 8.6), 1.4), s.box(P, (X, S + 8.4, 51.2), (7.9, 3.2, 9.4), 1.2)
    s.put(k, P, s.both(s.cut(wide, inner), S + 5 - P[1]), lambda x, y, z: QUILT[(x // 4 * 3 + z // 4 * 5 + (y // 4 if x < 39 or x > 55 else 3)) % 7])
    s.put(k, P, s.both(s.box(P, (X, S + 12.3, 43.6), (8.7, 1.1, 1.9), 0.6)), 'white_wool')
    for i in range(12):
        for z in range(48, 55):
            x, y = 38 - i, S + 12 - i
            tint = QUILT[(i // 4 * 3 + z // 4 * 5 + 4) % 7]
            k.set(x, y, z, tint + '_stairs[facing=east]')
            for j in range(max(S + 1, y - 2), y):
                k.set(x, j, z, tint)
            for j in range(1, 4):
                if k.get(x, y + j, z) not in (None, 'air') and x > 36:
                    k.set(x, y + j, z, 'air')
    for x in (47, 48):
        k.set(x, S + 12, 41, 'white_wool_stairs[facing=south]')
        for y in (S + 13, S + 14, S + 15):
            if k.get(x, y, 41) not in (None, 'air'):
                k.set(x, y, 41, 'air')
    # A book somebody fell asleep over, and a camp beside it.
    for x in range(44, 54):
        for z in range(48, 55):
            m = abs(x - 48.5)
            k.set(x, S + 13, z, 'red_concrete' if z in (48, 54) or x in (44, 53) else ('light_gray_concrete' if (z % 2 == 0 and 1 < m < 4) else 'white_concrete') if m > 0.6 else 'light_gray_wool')
    k.bed(42, S + 13, 57, 'north', 'white')
    k.set(43, S + 13, 56, 'barrel[facing=up]').set(43, S + 14, 56, LAMP)
    k.note(42, S + 13, 50, 'Room 1 of 1', 'We were told this was a room. It has a bed and a lamp and a wall. We are not complaining about the other three walls.',
           'They were never specified. Somebody has put a door in the middle of the floor for the people who would rather leave without going round.',
           'The bed is slept in every night. It is not one of us. We hear it get up and go out by the door that is not in the wall.', facing='west')
    # Under the bed.
    for i, x in enumerate((42, 44, 46)):
        k.bed(x, S + 1, 37, 'north', ('green', 'red', 'green')[i])
    k.set(43, S + 1, 36, 'barrel[facing=up]').set(43, S + 2, 36, 'candle[candles=2,lit=true]')
    for x, z in ((44, 40), (51, 44), (44, 54)):
        k.set(x, S + 5, z, HANG)
    suitcase(k, 47, S + 1, 47, 53, S + 3, 56, {'brown_terracotta': 5, 'cc:jamb_timber': 1}, 'dark_oak_planks', 'west')
    k.table(49, S + 1, 40, 3, 2, 'spruce', ('white_carpet', 'cake'), 'spruce_stairs')
    for x, z, r in ((44, 58, 1.7), (52, 36, 1.4)):
        P = s.space(x - 2, S + 1, z - 2, x + 2, S + 4, z + 2)
        s.put(k, P, s.ball(P, (x, S + 1.6, z), r), {'light_gray_wool': 3, 'gray_wool': 2})


def wall_lamp(k, S):
    """The bedside table with the lamp on it. Its lead goes along the skirting to the plug."""
    X, Z = 63, 40
    for x in (X - 5, X + 5):
        for z in (Z - 5, Z + 5):
            k.fill(x, S + 1, z, x, S + 11, z, 'dark_oak_planks')
            k.set(x, S + 1, z, 'waxed_cut_copper')
    k.fill(X - 5, S + 8, Z - 5, X + 5, S + 11, Z + 5, WOOD)
    k.fill(X - 4, S + 9, Z - 4, X + 4, S + 11, Z + 6, 'air')
    k.fill(X - 6, S + 12, Z - 6, X + 6, S + 12, Z + 6, 'dark_oak_planks')
    k.fill(X - 5, S + 13, Z - 5, X + 5, S + 13, Z + 5, 'white_carpet')
    for x in range(X - 6, X + 7):
        k.set(x, S + 11, Z + 6, 'dark_oak_stairs[facing=north,half=top]')
    # Its drawer is out as far as it goes.
    for x in range(X - 4, X + 5):
        for y in range(S + 8, S + 12):
            for z in range(Z + 5, Z + 11):
                edge = x in (X - 4, X + 4) or y == S + 8 or z == Z + 10
                k.set(x, y, z, 'dark_oak_planks' if z == Z + 10 else WOOD if edge else 'air')
    k.set(X, S + 10, Z + 11, 'waxed_cut_copper').set(X, S + 9, Z + 11, 'waxed_cut_copper')
    k.fill(X - 3, S + 9, Z + 1, X + 3, S + 9, Z + 8, 'light_gray_carpet')
    for y in (S + 9, S + 10, S + 11):
        k.set(X - 3, y, Z + 9, 'ladder[facing=north]')
    k.bed(X - 2, S + 9, Z + 6, 'south', 'pink')
    k.set(X + 2, S + 9, Z + 7, 'white_wool').set(X + 2, S + 9, Z + 6, 'light_blue_wool').set(X + 1, S + 9, Z + 8, 'barrel[facing=up]').set(X + 1, S + 10, Z + 8, 'candle[candles=2,lit=true]')
    # The lamp.
    P = s.space(X - 9, S + 12, Z - 9, X + 9, S + 36, Z + 9)
    s.put(k, P, s.lathe(P, (X, S + 13, Z), (X, S + 23, Z), [(0, 3.4), (0.08, 3.4), (0.14, 2.2), (0.42, 3.9), (0.62, 3.6), (0.85, 1.4), (1, 1.2)]),
          lambda x, y, z: 'waxed_cut_copper' if y in (S + 13, S + 23, S + 22) else 'white_terracotta' if y in (S + 16, S + 19) else 'red_terracotta' if y in (S + 17, S + 18) and (x + z) % 3 else 'waxed_oxidized_copper')
    off, v = np.hypot(P[0] - X, P[2] - Z), (P[1] - S - 23) / 11
    r = 8.2 - 3.6 * v
    shade = s.both(np.abs(off - r) - 0.62, S + 23 - P[1], P[1] - S - 34)
    s.put(k, P, shade, lambda x, y, z: 'red_wool' if y in (S + 23, S + 34) else 'waxed_cut_copper' if y == S + 24 else 'ochre_froglight' if (round(math.degrees(math.atan2(z - Z, x - X)) / 15)) % 3 else 'smooth_sandstone')
    s.put(k, P, s.ball(P, (X, S + 27.5, Z), 2.3), 'shroomlight')
    k.fill(X, S + 24, Z, X, S + 25, Z, 'waxed_cut_copper')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for i in range(2, 6):
            k.soft(X + dx * i, S + 33, Z + dz * i, 'waxed_cut_copper')
    k.fill(X, S + 30, Z, X, S + 33, Z, 'waxed_cut_copper')
    for i in range(0, 360, 12):
        x, z = round(X + 8.2 * math.cos(math.radians(i))), round(Z + 8.2 * math.sin(math.radians(i)))
        k.soft(x, S + 22, z, 'red_wool' if i % 24 else 'yellow_wool')
    for y in range(S + 15, S + 24):
        k.set(X - 5, y, Z + 2, CHAIN if y > S + 16 else 'waxed_copper_block')
    k.set(X - 5, S + 24, Z + 2, 'waxed_cut_copper').set(X - 4, S + 24, Z + 2, 'waxed_cut_copper').set(X - 3, S + 24, Z + 2, 'waxed_cut_copper').set(X - 2, S + 24, Z + 1, 'waxed_cut_copper').set(X - 1, S + 24, Z + 1, 'waxed_cut_copper').set(X - 1, S + 24, Z, 'waxed_cut_copper')
    # A glass of water, two thirds full, and the way up.
    P = s.space(X - 1, S + 12, Z + 1, X + 7, S + 20, Z + 7)
    cup = s.drum(P, (X + 3.6, S + 13, Z + 4), (X + 3.6, S + 18, Z + 4), 2.0, 2.4)
    s.put(k, P, cup, 'glass')
    s.put(k, P, s.both(cup + 1.0, P[1] - S - 16), 'light_blue_stained_glass')
    s.put(k, P, s.both(cup + 1.0, S + 16.5 - P[1]), 'air')
    k.fill(X - 6, S + 12, Z - 4, X - 6, S + 13, Z - 4, 'air')
    k.ladder(X - 6, Z - 4, S + 1, S + 12, 'west', 'dark_oak_planks')
    k.loot(X + 4, S + 13, Z - 4, 'west', 'doors_one_wall', 'barrel')
    # The lead.
    s.thread(k, [(X, S + 14, Z - 4), (X, S + 13, Z - 7), (X, S + 1, Z - 8), (X - 4, S + 1, 30), (54, S + 1, 30), (40, S + 1, 30), (37, S + 2, 31), (36, S + 7, 32)], 'black_wool', soft=False)


def wall_free_door(k, S):
    """The door that was in the wall. It stands ajar, and there is as much on one side of it as on the other."""
    at, yaw = (13.0, S + 1, 50.0), 16
    P = s.space(6, S, 38, 34, S + 34, 64)
    Q = s.turned(P, at, yaw)
    for u in (-1.6, 12.6):
        s.put(k, P, s.box(Q, (u, 13, 0), (1.35, 13.5, 1.5)), CREAM)
    s.put(k, P, s.box(Q, (5.5, 26.4, 0), (8.6, 1.3, 1.6)), CREAM)
    s.put(k, P, s.box(Q, (5.5, 28.0, 0), (9.6, 0.6, 2.4)), 'smooth_sandstone')
    s.put(k, P, s.box(Q, (5.5, -1.0, 0), (8.2, 0.55, 2.2)), CREAM)
    # Struts at the back of it so that it stays up.
    for u in (-1.6, 12.6):
        a, b = s.out(at, yaw, 0, 0, (u, 17, -1)), s.out(at, yaw, 0, 0, (u, -0.5, -9))
        s.put(k, P, s.both(s.limb(P, a, b, 0.8), S + 1 - P[1]), 'stripped_spruce_wood')
    Leaf((13.6, S + 1, 50.6), yaw + 46, 11.4, 24.6, thick=0.6).lay(k, (GATE, FELT, 'waxed_cut_copper'), knob='waxed_copper_block', plate='waxed_cut_copper', letter=True, hinges='waxed_exposed_copper')
    # The mat in front of it.
    for u in range(-1, 13):
        for w in range(4, 11):
            x, _, z = s.out(at, yaw, 0, 0, (u, 0, w))
            for dx, dz in ((0, 0), (0.5, 0), (0, 0.5)):
                k.set(round(x + dx), S, round(z + dz), 'brown_wool' if u in (-1, 12) or w in (4, 10) else 'brown_terracotta' if (u + w) % 2 else 'green_wool' if 3 <= u <= 8 else 'brown_wool')


def wall_bricks(k, S):
    """The second wall, as far as it got."""
    red = {'red_terracotta': 5, 'terracotta': 3, 'bricks': 1}
    P = s.space(66, S, 26, 77, S + 16, 66)

    def brick(c, yaw=90, roll=0, pitch=0, frog=True):
        Q = s.turned(P, c, yaw, pitch, roll)
        body = s.box(Q, (0, 0, 0), (5.6, 2.5, 2.7), 0.5)
        s.put(k, P, s.both(body, S - P[1]), red)
        if frog:
            s.put(k, P, s.both(s.box(Q, (0, 2.6, 0), (3.6, 1.0, 1.3), 0.3), S + 1 - P[1]), 'terracotta')
            s.put(k, P, s.both(s.box(Q, (0, 2.9, 0), (3.4, 0.6, 1.1), 0.2), S + 1 - P[1]), 'air')
    for z in (33, 45.4):
        brick((71.5, S + 3.6, z))
    s.put(k, P, s.box(P, (71.5, S + 0.9, 39.4), (2.9, 0.6, 12.6)), 'light_gray_concrete')
    s.put(k, P, s.box(P, (71.5, S + 3.4, 39.2), (2.4, 2.4, 0.8)), 'light_gray_concrete')
    s.put(k, P, s.melt(s.box(P, (71.5, S + 6.6, 39), (2.8, 0.5, 6.2)), s.egg(P, (71.5, S + 6.6, 47.5), (2.2, 1.2, 2.6)), 0.8), 'light_gray_concrete')
    brick((71.5, S + 9.4, 39))
    brick((71, S + 3.0, 58), 64, 0, 0)
    # The trowel, where it was put down.
    Q = s.turned(P, (71.5, S + 8.6, 48.6), 82, 4)
    blade = s.both(np.abs(Q[1]) - 0.55, np.abs(Q[2]) - (4.6 - Q[0]) * 0.42 - 0.3, -3.0 - Q[0], Q[0] - 5)
    Q2 = [-Q[0], Q[1], Q[2]]
    s.put(k, P, s.both(np.abs(Q[1]) - 0.55, np.abs(Q[2]) - 0.42 * (Q[0] + 5.2) - 0.3, Q[0] - 1.6, -5 - Q[0]), 'smooth_stone')
    s.put(k, P, s.limb(P, s.out((71.5, S + 8.6, 48.6), 82, 4, 0, (1.4, 0.4, 0)), s.out((71.5, S + 8.6, 48.6), 82, 4, 0, (4.0, 2.2, 0)), 0.75), 'gray_concrete')
    s.put(k, P, s.limb(P, s.out((71.5, S + 8.6, 48.6), 82, 4, 0, (4.2, 2.3, 0)), s.out((71.5, S + 8.6, 48.6), 82, 4, 0, (10.0, 2.3, 0)), 1.25), WOOD)
    k.note(68, S + 1, 52, 'Wall 2', 'Ordered: three walls. Delivered: three bricks. The rest was to follow. That was the whole message.',
           'It took all of us a week to lay them. The view is better without, so nobody has written back.', facing='west')


def wall_small(k, S):
    """The trap, the slippers and the ways between."""
    # The trap is set, right outside the hole. The bait is good.
    k.fill(23, S + 1, 32, 28, S + 1, 42, {'birch_planks': 4, 'stripped_birch_wood': 1})
    k.fill(23, S + 2, 37, 28, S + 2, 37, 'gray_wool')
    for x in (23, 28):
        for z in range(38, 43):
            k.set(x, S + 2, z, 'polished_blackstone_wall')
    for x in range(23, 29):
        k.set(x, S + 2, 42, 'polished_blackstone_wall')
    k.fill(25, S + 2, 33, 26, S + 2, 34, 'waxed_cut_copper_slab').set(25, S + 2, 35, 'polished_blackstone_wall').set(25, S + 2, 36, 'polished_blackstone_wall')
    k.set(25, S + 2, 33, 'cake')
    k.loot(27, S + 2, 34, 'east', 'doors_one_wall', 'barrel')
    k.note(34, S + 1, 31, 'About the Trap', 'Somebody has put a trap outside our door. It has a cake on it. None of us has seen a mouse here.',
           'It is not the size for a mouse. We measured. It is our size.', facing='south')
    # Slippers.
    for x, z, yaw in ((29.5, 61, 84), (24.6, 60, 100)):
        P = s.space(int(x) - 6, S, int(z) - 7, int(x) + 7, S + 6, min(75, int(z) + 7))
        Q = s.turned(P, (x, S + 1, z), yaw)
        sole = s.both(s.egg([Q[0], Q[1], Q[2]], (0, 0, 0), (5.2, 2.0, 2.3)), S + 1 - P[1], P[1] - S - 1.2)
        toe = s.both(s.egg(Q, (1.6, 0, 0), (3.7, 3.7, 2.6)), S + 1 - P[1])
        s.put(k, P, sole, 'brown_wool')
        s.put(k, P, s.cut(toe, s.both(s.egg(Q, (0.2, 0.8, 0), (3.4, 2.4, 1.7)), S + 2 - P[1])), lambda a, b, d: 'red_wool' if (a + d) % 3 else 'green_wool' if (a - d) % 2 else 'red_concrete')
    path = {'coarse_dirt': 4, 'packed_mud': 3, TURF: 2}
    for line in ([(17, 0), (17, 10), (17, 19)], [(26, 18), (24, 14), (17, 12)], [(31, 75), (30, 70), (31, 66)]):
        k.path(line, 3, path, S)
    k.yard(40, 11, 9, 3.0, {TURF: 5, 'coarse_dirt': 1}, 0.7)


# the Threshold Hall

COIR = {'packed_mud': 6, 'brown_mushroom_block': 3}
LEAFAGE = {'azalea_leaves[persistent=true]': 3, 'flowering_azalea_leaves[persistent=true]': 2, 'oak_leaves[persistent=true]': 1}
SHUT_IN = 'ochre_froglight'


class Giant:
    """One of the doors that stand round the mat. u goes along its sill, v up from it and n towards the middle of the mat."""

    def __init__(self, k, C, S, a, r=41.0, reach=13, high=42, deep=11):
        self.k, self.yaw = k, a + 90
        self.p = C + r * math.cos(math.radians(a)), S + 1, C + r * math.sin(math.radians(a))
        c = max(reach, deep) + 3
        self.P = s.space(max(0, int(self.p[0]) - c), S, max(0, int(self.p[2]) - c), min(k.size[0] - 1, int(self.p[0]) + c), min(k.size[1] - 1, S + high), min(k.size[2] - 1, int(self.p[2]) + c))
        self.Q = s.turned(self.P, self.p, self.yaw)

    def at(self, u, v, n=0.0):
        return s.out(self.p, self.yaw, 0, 0, (u, v, n))

    def cell(self, u, v, n=0.0):
        return tuple(round(q) for q in self.at(u, v, n))

    def put(self, d, paint, **more):
        return s.put(self.k, self.P, d, paint, **more)

    def box(self, u, v, n, hu, hv, hn, paint, soft=0.0):
        return self.put(s.box(self.Q, (u, v, n), (hu, hv, hn), soft), paint)

    def frame(self, w, h, paint, cap=None, post=1.4, deep=1.6, step=CREAM, out=2.0):
        """Two posts, a lintel, a board on top of it and the step."""
        for side in (-1, 1):
            self.box(side * (w / 2 + post), h / 2, 0, post, h / 2 + 0.6, deep, paint)
        self.box(0, h + post, 0, w / 2 + post * 2, post, deep, paint)
        self.box(0, h + post * 2 + 0.6, 0, w / 2 + post * 2 + 1.2, 0.7, deep + 1.1, cap or paint)
        self.box(0, -0.2, 1.4 if out > 1 else 0.6, w / 2 + post * 2, 0.6, deep + out, step)
        return self

    def sheet(self, u0, open_, w, h, paint, v0=0.0, thick=1, n0=0.0):
        """A leaf painted cell by cell: paint(u, v) names a block, or None for a hole. It hangs at u0 and stands open that many degrees. w under 0 hangs it on the other side."""
        way = 1 if w > 0 else -1
        yaw = math.radians(self.yaw + open_)
        ahead, right = (math.cos(yaw) * way, math.sin(yaw) * way), (-math.sin(yaw), math.cos(yaw))
        x, y, z = self.at(u0, v0, n0)
        for i in range(int(abs(w) / 0.45) + 1):
            u = i * 0.45
            for j in range(int(h) + 1):
                block = paint(u, j)
                if block:
                    for t in range(thick):
                        self.k.set(round(x + ahead[0] * u + right[0] * t), round(y + j), round(z + ahead[1] * u + right[1] * t), block)
        return self


def threshold_hall(c):
    k = Field(c.build('doors_threshold_hall', (105, 68, 105), 'the landing the Doorman keeps: a doormat as wide as a field and round it twelve front doors as high as towers. The great one in the south is full of light and the crew '
                      'stands in it. They went to look and they are one door over. A corner of the mat is turned up, for that is where people leave the key'), 12)
    C, S = 52, 12
    hall_ground(k, C, S)
    hall_under(k, C, S)
    hall_fold(k, C, S)
    hall_great(k, C, S)
    hall_cottage(k, Giant(k, C, S, 120))
    hall_twin(k, Giant(k, C, S, 150))
    hall_barn(k, Giant(k, C, S, 180, reach=16, r=42))
    hall_vault(k, Giant(k, C, S, 210))
    hall_rose(k, Giant(k, C, S, 240))
    hall_turning(k, C, S)
    hall_kitchen(k, Giant(k, C, S, 300))
    hall_flap(k, Giant(k, C, S, 330, r=45))
    hall_lift(k, Giant(k, C, S, 0, high=50))
    hall_shop(k, Giant(k, C, S, 30))
    hall_gothic(k, Giant(k, C, S, 60, high=50))
    hall_round(k, C, S)
    hall_steps(k, C, S)
    k.lair((C, S + 1, C), (C, S + 1, C + 35))
    k.settle()


def on_mat(x, z, C):
    return abs(x - C) <= 31 and abs(z - C) <= 28 and (x - C - 16) - (z - C + 28) <= 0


def hall_ground(k, C, S):
    """The mat, and the flags it lies on."""
    lit, wide = pixels('WELCOME')
    for x in range(105):
        for z in range(105):
            r, a = math.hypot(x - C, z - C), math.atan2(z - C, x - C)
            if on_mat(x, z, C):
                e = min(31 - abs(x - C), 28 - abs(z - C))
                # Somebody who comes in from the north and looks at the great door can read it.
                i, j = C - x + wide, z - C + 7
                fold = (x - C - 16) - (z - C + 28) > -2
                block = 'black_concrete' if e == 0 or fold else 'dark_prismarine' if e in (2, 3) else 'red_wool' if e == 5 else COIR
                if 0 <= i < wide * 2 and 0 <= j < 15 and (i // 2, 4 - j // 3) in lit:
                    block = 'dark_prismarine'
                k.set(x, S, z, block).set(x, S - 1, z, 'black_concrete').set(x, S - 2, z, 'gray_concrete' if (x + z) % 6 == 0 or (x - z) % 6 == 0 else 'black_concrete')
            elif r < 47.5 + 1.8 * math.sin(5 * a) + 1.1 * math.sin(11 * a + 1):
                worn = grit(x, 0, z, 5.0, 3.0)
                k.set(x, S, z, TURF if worn > 0.25 or x % 5 == 0 and z % 3 or z % 5 == 0 and x % 3 else {'cc:sill_stone': 5, 'smooth_sandstone': 1} if worn > -0.4 else 'coarse_dirt')
                k.set(x, S - 1, z, SILL)


def hall_under(k, C, S):
    """Under the mat. The key is there, as it always is, and so are those who had nowhere else to go."""
    f = S - 8
    brick = {'cc:sill_stone': 5, 'smooth_sandstone': 1, 'cc:hatch_plate': 1}

    rooms = {}
    for x0, z0, x1, z1, top in ((C - 4, C - 26, C + 21, C - 9, S - 3), (C - 28, C - 18, C - 4, C - 16, S - 4), (C - 28, C - 16, C - 26, C + 11, S - 4)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                rooms[x, z] = max(top, rooms.get((x, z), 0))
    for (x, z), top in rooms.items():
        k.set(x, f, z, {'spruce_planks': 4, 'cc:jamb_timber': 3})
        k.fill(x, f + 1, z, x, top, z, 'air')
        k.soft(x, top + 1, z, brick)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (x + a, z + b) not in rooms:
                    for y in range(f, top + 2):
                        k.soft(x + a, y, z + b, STUD if (x + a + z + b) % 5 == 0 else brick)
    # Beams under the rubber, on posts.
    for x in range(C - 2, C + 21, 6):
        k.fill(x, S - 3, C - 26, x, S - 3, C - 9, 'stripped_dark_oak_log[axis=z]')
        for z in (C - 22, C - 13):
            k.fill(x, f + 1, z, x, S - 4, z, 'stripped_dark_oak_log[axis=y]')
    # The key. It is as long as a boat and has a label on it.
    P = s.space(C - 4, f, C - 22, C + 20, f + 6, C - 12)
    y = f + 2
    s.put(k, P, s.hoop(P, (C + 1, y, C - 17.5), (0, 1, 0), 3.0, 1.0, 0.7), 'waxed_copper_block')
    s.put(k, P, s.limb(P, (C + 4.5, y, C - 17.5), (C + 17, y, C - 17.5), 0.85), 'waxed_cut_copper')
    s.put(k, P, s.hoop(P, (C + 6, y, C - 17.5), (1, 0, 0), 0.8, 0.9, 0.6), 'waxed_copper_block')
    k.fill(C - 1, f + 1, C - 19, C + 3, f + 1, C - 16, 'spruce_planks')
    for x, n in ((C + 13, 3), (C + 14, 2), (C + 16, 4), (C + 17, 4)):
        k.fill(x, y, C - 17, x, y, C - 17 + n, 'waxed_cut_copper')
    for x in (C + 1, C + 8, C + 15):
        k.fill(x, f + 1, C - 18, x, f + 1, C - 17, 'spruce_planks')
    k.fill(C - 3, f + 1, C - 16, C - 1, f + 1, C - 12, 'white_concrete').fill(C - 2, f + 1, C - 15, C - 2, f + 1, C - 13, 'red_concrete')
    # Six beds, a stove, a table and what comes through the weave.
    for i, x in enumerate((C - 3, C - 1, C + 1, C + 5, C + 7, C + 9)):
        k.bed(x, f + 1, C - 25, 'north', ('green', 'red', 'light_gray', 'green', 'white', 'red')[i])
        k.set(x + 1, f + 1, C - 26, 'spruce_planks').set(x + 1, f + 2, C - 26, 'candle[candles=1,lit=%s]' % ('true' if i % 2 else 'false'))
    k.stove(C + 14, f + 1, C - 26, 'south', 4)
    k.set(C + 15, f + 1, C - 26, 'smooth_stone').set(C + 15, f + 2, C - 26, 'cauldron').set(C + 13, f + 1, C - 26, 'water_cauldron[level=3]')
    k.table(C + 6, f + 1, C - 12, 5, 2, 'dark_oak', (LAMP, 'cake', 'white_carpet', 'light_gray_carpet', 'candle[candles=3,lit=true]'), 'spruce_stairs')
    k.shelves(C + 17, f + 1, C - 9, 'north', 5, 4, 0.3)
    for x, z in ((C + 1, C - 20), (C + 7, C - 15), (C + 13, C - 20), (C + 18, C - 12), (C - 3, C - 11)):
        k.set(x, S - 4, z, HANG)
        k.soft(x, S - 3, z, 'dark_oak_planks')
        if k.get(x, S - 3, z) == 'air':
            k.set(x, S - 3, z, 'dark_oak_planks')
    for x, z in ((C - 10, C - 17), (C - 19, C - 17), (C - 27, C - 12), (C - 27, C - 3), (C - 27, C + 6)):
        k.set(x, S - 4, z, HANG)
    k.crates(C - 3, f + 1, C - 11, 4, spread=1)
    k.loot(C + 20, f + 1, C - 19, 'west', 'doors_threshold_hall', 'chest')
    k.note(C + 12, f + 1, C - 14, 'Under the Mat', 'This is where people leave the key. We left ourselves here as well.',
           'He walks up and down over us all day. When he stops it means that somebody has come. Then we hold the lamp still.',
           'The key is for the thirteenth door. There are twelve. We have counted them by their feet.', facing='south')
    # What was pushed under it on the west side: letters, one glove, more letters.
    for n in range(26):
        x, z = C - 27 + (n * 5) % 3 - 1, C - 14 + n
        if (n * 7) % 4 == 0:
            k.soft(x, f + 1, z, 'white_carpet' if n % 3 else 'light_gray_carpet')
            if k.get(x, f + 1, z) == 'air':
                k.set(x, f + 1, z, 'white_carpet' if n % 3 else 'light_gray_carpet')
    k.set(C - 28, f + 1, C - 6, 'barrel[facing=up]').set(C - 28, f + 1, C - 5, 'barrel[facing=east]').set(C - 28, f + 2, C - 5, 'white_wool').set(C - 26, f + 1, C + 2, 'red_wool')
    # The way out by the boot scraper.
    for i in range(8):
        for z in (C + 9, C + 10, C + 11):
            x, y = C - 29 - i, f + 1 + i
            for j in range(1, 6):
                if y + j <= S + 3:
                    k.set(x, y + j, z, 'air')
            k.set(x, y, z, 'smooth_sandstone_stairs[facing=west]')
            k.set(x, y - 1, z, brick)
        for z in (C + 8, C + 12):
            for y in range(f + i, S):
                k.set(C - 29 - i, y, z, brick)
    for z in (C + 8, C + 12):
        k.fill(C - 37, S, z, C - 32, S, z, CREAM)
        for x in range(C - 36, C - 31):
            post = x in (C - 36, C - 32)
            k.set(x, S + 1, z, 'waxed_cut_copper' if post else 'iron_bars')
            if post:
                k.set(x, S + 2, z, 'waxed_copper_block')
    for x in range(C - 36, C - 30):
        for z in (C + 9, C + 10, C + 11):
            if k.get(x, S, z) not in (None, 'air') and 'stairs' not in k.get(x, S, z):
                k.set(x, S, z, 'air')


def hall_fold(k, C, S):
    """The corner that is turned up, with the way down where it lay."""
    f = S - 8
    o, l = (math.sqrt(0.5), -math.sqrt(0.5)), (math.sqrt(0.5), math.sqrt(0.5))
    mid = C + 16 + 7.5, C - 28 + 7.5
    rho = 6.0
    brick = {'cc:sill_stone': 5, 'smooth_sandstone': 1}
    # Steps down into the dark, along the edge of the hole.
    for x in range(C + 17, C + 32):
        for z in range(C - 28, C - 12):
            if (x - C - 16) - (z - C + 28) <= 0:
                continue
            if x <= C + 29 and C - 27 <= z <= C - 23:
                deep = max(f, S - (C + 29 - x))
                for y in range(deep + 1, S + 1):
                    k.set(x, y, z, 'air')
                k.set(x, deep, z, 'smooth_sandstone_stairs[facing=east]' if deep > f else {'spruce_planks': 4, 'cc:jamb_timber': 3})
                k.set(x, deep - 1, z, brick)
            elif z in (C - 28, C - 22) or x >= C + 30:
                for y in range(f, S):
                    k.set(x, y, z, brick)
                k.set(x, S, z, CREAM)
            else:
                k.set(x, S, z, {'coarse_dirt': 3, 'packed_mud': 2, 'rooted_dirt': 1})
    # From the foot of the steps in under the rubber.
    for x in range(C + 18, C + 23):
        for z in range(C - 26, C - 22):
            for y in range(f + 1, S - 2):
                k.set(x, y, z, 'air')
            k.set(x, f, z, {'spruce_planks': 4, 'cc:jamb_timber': 3})
    for i in range(-44, 45):
        along = i * 0.25
        for j in range(0, int((11.2 - abs(along)) / 0.25) + 1):
            w = j * 0.25
            th = w / rho
            for layer, r in enumerate((rho + 0.6, rho - 0.5)):
                h, off = rho - r * math.cos(th), r * math.sin(th)
                x, z = mid[0] + l[0] * along + o[0] * off, mid[1] + l[1] * along + o[1] * off
                edge = 11.2 - abs(along) - w
                if layer:
                    block = 'black_concrete' if edge < 0.8 else 'dark_prismarine' if 1.6 < edge < 3.2 else COIR
                else:
                    block = 'gray_concrete' if (int(w) % 3 == 0 or int(along + 30) % 3 == 0) else 'black_concrete'
                if h >= 0.5 or layer == 0 and h > -0.5:
                    k.set(round(x), S + round(h), round(z), block)


def hall_great(k, C, S):
    """The great door in the south. It stands wide open and is full of light, and there are people in the light."""
    D = Giant(k, C, S, 90, r=45.5, reach=22, high=55, deep=11)
    w, h = 18, 29
    # Pillars, beam and steps.
    for side in (-1, 1):
        D.box(side * 11.5, h / 2, -1, 2.1, h / 2 + 0.6, 2.6, CREAM)
        D.box(side * 11.5, h / 2 + 1, 1.8, 0.9, h / 2 - 3, 0.7, 'white_terracotta')
        D.box(side * 11.5, 1, -0.6, 2.9, 1.7, 3.4, 'smooth_sandstone')
        D.box(side * 11.5, h - 0.5, -0.6, 3.0, 1.2, 3.5, 'waxed_cut_copper')
        D.box(side * 11.5, h - 2.6, -0.6, 2.6, 0.6, 3.0, GATE)
    D.box(0, h + 2, -1, 14.5, 1.7, 2.8, CREAM)
    D.box(0, h + 4.2, -0.6, 16.0, 0.8, 3.8, 'smooth_sandstone')
    D.box(0, 0, 1.0, 15, 0.6, 5.2, CREAM)
    # What is in it.
    P, Q = D.P, D.Q
    D.put(s.box(Q, (0, h / 2 + 0.6, -1.6), (9.4, h / 2 + 0.2, 0.6)), lambda x, y, z: SHUT_IN if math.hypot((x - C) * 1.15, (y - S - 5) * 0.62) + 1.6 * math.sin(x * 1.3 + y * 0.7) < 13 or (x + y) % 2 else 'yellow_stained_glass')
    D.put(s.box(Q, (0, h / 2 + 0.6, -2.7), (9.4, h / 2 + 0.2, 0.55)), 'yellow_concrete')
    front = round(D.p[2]) + 1
    for u, tall, arm in ((-6.6, 6, 0), (-3.4, 5, 0), (0.2, 7, 0), (3.6, 6, 1), (6.4, 5, 0)):
        x = round(C - u)
        for j in range(tall + 1):
            for i in (-1, 0, 1):
                if j < 2 and i == 0 or j == tall and i:
                    continue
                k.set(x + i, S + 1 + j, front, 'brown_concrete')
        if arm:
            for j in (4, 5, 6):
                k.set(x - 2, S + 1 + j, front, 'brown_concrete')
    # From behind it is shut.
    Leaf(tuple(D.at(9.2, 0.4, -4.0)), D.yaw + 180, 18.4, h, thick=0.5).lay(k, (GATE, FELT, 'waxed_cut_copper'), number='1', knob='waxed_copper_block')
    # Its two leaves, swung in.
    for side in (-1, 1):
        Leaf(tuple(D.at(side * 9.6, 1.0, 2.0)), D.yaw + (100 if side < 0 else 80), 8.6, h - 1.0, thick=0.5).lay(k, (GATE, FELT, 'waxed_cut_copper'), knob='waxed_copper_block', letter=False)
    k.fill(C + 11, S + 2, C + 42, C + 12, S + 4, C + 42, CREAM).fill(C + 12, S + 16, C + 37, C + 12, S + 21, C + 37, CREAM)
    # The fanlight comes up over it like a sun.
    top = h + 5
    r = np.hypot(Q[0], Q[1] - top)
    up = top - Q[1]
    a = np.degrees(np.arctan2(Q[1] - top, Q[0]))
    spoke = np.abs((a + 11.25) % 22.5 - 11.25) * np.pi / 180 * r
    D.put(s.both(r - 11.5, up, np.abs(Q[2] + 1.0) - 0.55), 'yellow_stained_glass')
    D.put(s.both(r - 11.5, up, np.abs(Q[2] + 2.0) - 0.55), SHUT_IN)
    D.put(s.both(np.minimum.reduce([np.abs(r - 11.8) - 0.9, np.abs(r - 7.4) - 0.5, np.abs(r - 3.4) - 0.6]), up, np.abs(Q[2] + 1.0) - 1.6), CREAM)
    D.put(s.both(spoke - 0.55, r - 11.5, 3.4 - r, up, np.abs(Q[2] + 0.6) - 1.0), CREAM)
    D.put(s.both(r - 2.9, up, np.abs(Q[2] + 0.6) - 1.6), 'waxed_copper_block')
    long = np.where(np.abs((a + 22.5) % 45 - 22.5) < 11.25, 19.4, 16.4)
    D.put(s.both(spoke - (0.2 + (19.6 - r) * 0.11), r - long, 12.5 - r, up, np.abs(Q[2] + 1.0) - 0.6), lambda x, y, z: 'yellow_concrete' if (x + y) % 3 else 'waxed_cut_copper')


def hall_cottage(k, D):
    """A stable door in two halves with a thatch over it. The top half is open for talking."""
    w, h = 11, 17
    D.frame(w, h, HIDE, 'dark_oak_planks')
    u, v, n = D.Q
    slope = h + 13 - np.abs(u) * 0.95
    D.put(s.both(np.abs(v - slope) - 1.3, np.abs(u) - 12.5, np.abs(n - 0.6) - 4.2, h + 2.5 - v), lambda x, y, z: 'hay_block[axis=y]' if (x + y * 2 + z) % 5 else 'stripped_spruce_wood')
    D.put(s.both(v - slope + 1, h + 2.6 - v, np.abs(n) - 0.8), LATH)
    D.put(s.both(np.hypot(u, v - h - 6.5) - 1.8, np.abs(n) - 1.2), 'yellow_stained_glass')

    def lower(a, b):
        if b in (1, 6) and a < 6.6:
            return 'black_concrete'
        return 'waxed_copper_block' if b in (5, 6) and 9.2 < a < 10.4 else 'dark_oak_planks' if a < 0.7 or a > 10.4 else 'spruce_planks' if int(a) % 3 else 'stripped_spruce_wood'

    def upper(a, b):
        m = abs(a - 5.5)
        if b in (5, 6) and m < 2.0 or b == 4 and m < 1.5 or b == 3 and m < 0.6:
            return None
        return 'black_concrete' if b == 1 and a < 6.6 else 'dark_oak_planks' if a < 0.7 or a > 10.4 else 'spruce_planks' if int(a) % 3 else 'stripped_spruce_wood'
    D.sheet(-5.5, 28, 11, 7.4, lower, v0=0.6)
    D.sheet(-5.5, 78, 11, 7.6, upper, v0=9.2)
    # The paper has come.
    m = D.at(9.5, 1.2, 6.0)
    P = s.space(*(int(q) - (7 if i != 1 else 1) for i, q in enumerate(m)), *(int(q) + 8 for q in m))
    a, b = D.at(5.5, 1.2, 7.0), D.at(13.5, 1.2, 5.0)
    s.put(k, P, s.drum(P, a, b, 1.85), lambda x, y, z: 'white_concrete' if (x * 2 + z) % 5 else 'light_gray_concrete')
    s.put(k, P, s.both(s.drum(P, a, b, 2.5), s.ball(P, m, 2.7)), 'red_wool')


def hall_twin(k, D):
    """The same front door again, in red. Where the red has come off it is green."""
    w, h = 12, 24
    D.frame(w, h + 4, CREAM, 'smooth_sandstone')
    D.box(0, h + 1, 0, 6.2, 0.6, 1.4, CREAM)
    for i in (-4, 0, 4):
        D.box(i, h + 2.8, 0, 1.4, 1.5, 0.6, SHUT_IN)
    Leaf(tuple(D.at(-6.0, 0.6, 0)), D.yaw, 12, h - 0.6, thick=0.5).lay(k, ('red_concrete', 'red_terracotta', 'waxed_cut_copper'), number='12', knob='waxed_copper_block', holes=[(3.6, -1, 7.9, 4.6)])
    P = D.P
    x0, y0, z0 = (int(P[i][0, 0, 0]) for i in range(3))
    for x in range(x0, x0 + P[0].shape[0]):
        for y in range(y0, y0 + P[0].shape[1]):
            for z in range(z0, z0 + P[0].shape[2]):
                if k.get(x, y, z) in ('red_concrete', 'red_terracotta') and grit(x, y, z, 3.4, 6.0) > 0.42:
                    k.set(x, y, z, 'waxed_oxidized_cut_copper')
    # Milk for three, two of them drunk.
    for i, (u, n) in enumerate(((-9.6, 6.2), (-12.6, 5.0), (-10.4, 9.6))):
        x, y, z = D.at(u, 0, n)
        P = s.space(int(x) - 3, int(y), int(z) - 3, int(x) + 4, int(y) + 10, int(z) + 4)
        glass = lambda a, b, d: 'light_gray_concrete' if b == round(y + 9) and i == 0 else 'white_concrete' if i == 0 and b < y + 7 else 'white_stained_glass'
        s.put(k, P, s.lathe(P, (x, y, z), (x, y + 9, z), [(0, 1.7), (0.05, 2.0), (0.55, 2.0), (0.78, 0.9), (0.92, 0.9), (1, 1.3)]), glass)


def hall_barn(k, D):
    """Barn doors with a cross on each, a hoist and hay."""
    w, h = 20, 19
    D.frame(w, h, CREAM, 'smooth_sandstone', step={'spruce_planks': 3, 'cc:jamb_timber': 2})
    u, v, n = D.Q
    roof = np.where(np.abs(u) < 8, h + 14 - np.abs(u) * 0.5, h + 10 - (np.abs(u) - 8) * 1.7)
    D.put(s.both(v - roof, h + 2.4 - v, np.abs(n) - 0.9), lambda x, y, z: 'red_terracotta' if z % 4 else 'red_concrete')
    D.put(s.both(np.abs(v - roof - 0.6) - 0.9, np.abs(u) - 14.5, np.abs(n) - 2.8, h + 1 - v), 'dark_prismarine')
    D.put(s.both(np.abs(u) - 2.6, np.abs(v - h - 6.5) - 2.6, np.abs(n) - 1.3), CREAM)
    D.put(s.both(np.abs(u) - 1.7, np.abs(v - h - 6.5) - 1.7, np.abs(n) - 1.4), 'hay_block[axis=y]')
    s.thread(k, [D.at(0, h + 11, 0), D.at(0, h + 11, 5)], 'stripped_dark_oak_wood', soft=False)
    for j in range(1, 7):
        k.set(*D.cell(0, h + 11 - j, 5), CHAIN)
    k.set(*D.cell(0, h + 4, 5), 'hay_block[axis=y]')

    def cross(a, b):
        p, q = a / 9.8, (b / 9.0) % 1
        if a < 0.8 or a > 9.0 or b < 1 or b > 17 or abs(b - 9) < 0.9 or abs(q - p) < 0.09 or abs(1 - q - p) < 0.09:
            return CREAM
        return 'red_terracotta' if int(a) % 2 else 'red_concrete'
    D.sheet(-9.8, 52, 9.8, 18, cross, v0=0.6)
    D.sheet(9.8, -24, -9.8, 18, cross, v0=0.6)
    for p, q, r in ((-3, 0, -4), (1, 0, -5), (5, 0, -4), (-1, 2, -4.6)):
        x, y, z = D.cell(p, q, r)
        k.fill(x - 1, y, z - 1, x + 1, y + 1, z + 1, 'hay_block[axis=y]')


def hall_vault(k, D):
    """The door of a strongroom. There was no strongroom."""
    P, Q = D.P, D.Q
    grey = {'cc:hatch_plate': 5, 'polished_deepslate': 1}
    D.box(0, 1.2, 0, 10.5, 1.8, 3.2, grey)
    D.put(s.both(np.abs(np.hypot(Q[0], Q[1] - 12) - 10.2) - 1.7, np.abs(Q[2]) - 2.4), lambda x, y, z: 'light_gray_concrete' if (x + y + z) % 7 == 0 else 'cc:hatch_plate')
    D.put(s.both(np.abs(np.hypot(Q[0], Q[1] - 12) - 9.0) - 0.6, np.abs(Q[2] - 2.4) - 0.6), 'waxed_cut_copper')
    for i in range(12):
        a = math.radians(i * 30 + 15)
        for q in (-2.8, 2.8):
            k.set(*D.cell(10.2 * math.cos(a), 12 + 10.2 * math.sin(a), q), 'waxed_copper_block')
    # Its door, on one hinge, thick as a wall.
    H = s.turned(P, D.at(-10.4, 12, 1.5), D.yaw + 74)
    r = np.hypot(H[0] - 9.4, H[1])
    D.put(s.both(r - 8.4, np.abs(H[2]) - 1.7), 'cc:hatch_plate')
    D.put(s.both(np.abs(r - 8.0) - 0.7, np.abs(H[2]) - 2.1), 'light_gray_concrete')
    D.put(s.both(np.abs(r - 5.4) - 0.5, np.abs(np.abs(H[2]) - 2.0) - 0.6), 'waxed_cut_copper')
    for side in (-1, 1):
        D.put(s.both(np.abs(r - 3.2) - 0.55, np.abs(H[2] - side * 3.6) - 0.6), 'waxed_copper_block')
        for i in range(3):
            a = math.radians(i * 60 + 20)
            along = np.abs((H[0] - 9.4) * -math.sin(a) + H[1] * math.cos(a))
            D.put(s.both(along - 0.5, r - 3.6, np.abs(H[2] - side * 3.4) - 0.6), 'waxed_copper_block')
        D.put(s.both(r - 0.9, np.abs(H[2] - side * 2.6) - 1.4), 'light_gray_concrete')
    D.box(-11.4, 12, 1.6, 1.4, 3.4, 1.8, 'light_gray_concrete')
    for way in (-1, 1):
        for high, far in ((0, 7.4), (1, 6.0), (2, 4.6)):
            D.box(0, high / 2 - 0.3, way * far / 2, 6.4 - high * 0.6, high / 2 + 0.6, far / 2, grey)
    # Inside it: one box.
    x, y, z = D.cell(4, 3, 0)
    m = D.at(0, 0, 1)
    k.loot(x, y, z, side_of(m[0] - D.p[0], m[2] - D.p[2]), 'doors_threshold_hall', 'barrel')


def hall_rose(k, D):
    """A garden gate under roses."""
    u, v, n = D.Q
    arch = np.where(v < 13, np.abs(np.abs(u) - 7.2), np.abs(np.hypot(u, v - 13) - 7.2))
    bumps = 0.7 * s.noise(D.P, 3.0, 2.0)
    D.put(s.both(arch - 1.7 - bumps, np.abs(n) - 2.6 - bumps, -v), LEAFAGE)
    D.put(s.both(arch - 0.7, np.abs(np.abs(n) - 1.4) - 0.5, -v), 'white_concrete')
    for i in range(46):
        a = i * 2.39996
        x = 8.4 * math.cos(a) if i % 2 else (7.2 + 1.6 * math.sin(i)) * (1 if i % 4 < 2 else -1)
        y = 13 + 8.4 * abs(math.sin(a)) if i % 2 else (i * 7) % 13
        q = D.cell(x, y, 2.8 * math.cos(i * 1.7))
        if not k.empty(*q):
            k.set(*q, ('red_wool', 'pink_wool', 'red_wool', 'white_wool')[i % 4])

    def picket(a, b):
        i = int(a / 1.35)
        return 'white_concrete' if b in (2, 6) or i % 2 == 0 and b <= (8 if i % 4 == 0 else 7) else None
    D.sheet(-5.4, 58, 10.6, 8, picket, v0=0)
    for side in (-1, 1):
        for i in range(12):
            for b in range(0, 6 - i // 4):
                if b in (1, 4) or i % 2 == 0:
                    k.set(*D.cell(side * (9.0 + i * 0.9), b, -i * 0.12), 'white_concrete')
    for i in range(30):
        q = D.cell(-10 + (i * 7) % 21, 0, (4 + (i * 5) % 4) * (1 if i % 3 else -1))
        if k.empty(*q) and k.get(q[0], q[1] - 1, q[2]) == TURF:
            k.set(*q, ('poppy', 'allium', 'azure_bluet', 'short_grass', 'fern')[i % 5])


def hall_turning(k, C, S):
    """The way in from the north goes round. It says IN on both sides."""
    X, Z = C, C - 41
    P = s.space(X - 12, S, Z - 11, X + 12, S + 28, Z + 12)
    off, a = np.hypot(P[0] - X, P[2] - Z), np.degrees(np.arctan2(P[2] - Z, P[0] - X))
    side = np.abs((a + 90) % 180 - 90)
    wall = s.both(np.abs(off - 8.6) - 0.6, S + 1 - P[1], P[1] - S - 15)
    s.put(k, P, s.both(wall, side - 42), lambda x, y, z: 'waxed_cut_copper' if y in (S + 1, S + 2, S + 8, S + 15) or z == Z else 'glass')
    for q in (45, 135, 225, 315):
        x, z = X + 8.7 * math.cos(math.radians(q)), Z + 8.7 * math.sin(math.radians(q))
        s.put(k, P, s.both(np.hypot(P[0] - x, P[2] - z) - 1.3, S + 1 - P[1], P[1] - S - 15), GATE)
    s.put(k, P, s.both(off - 9.4, np.abs(P[1] - S) - 0.4), {'waxed_cut_copper': 1, 'smooth_sandstone': 2})
    s.put(k, P, s.both(np.abs(off - 4.5) - 0.7, np.abs(P[1] - S) - 0.4), 'dark_prismarine')
    # Four wings on a post, stopped halfway.
    for q in (24, 114, 204, 294):
        dx, dz = math.cos(math.radians(q)), math.sin(math.radians(q))
        for i in range(2, 16):
            r = i * 0.5
            for y in range(S + 1, S + 14):
                edge = y in (S + 1, S + 13, S + 7) or r > 7 or r < 1.4
                k.set(round(X + dx * r), y, round(Z + dz * r), 'waxed_cut_copper' if edge else 'glass')
    s.put(k, P, s.both(off - 1.2, S + 1 - P[1], P[1] - S - 15), 'waxed_copper_block')
    # Its hat.
    s.put(k, P, s.both(off - 10.4, np.abs(P[1] - S - 16.5) - 1.1), CREAM)
    s.put(k, P, s.both(np.abs(off - 10.6) - 0.7, np.abs(P[1] - S - 18) - 0.6), 'waxed_cut_copper')
    s.put(k, P, s.both(s.egg(P, (X, S + 17, Z), (9.4, 6.4, 9.4)), S + 18 - P[1]), lambda x, y, z: 'waxed_cut_copper' if int((math.degrees(math.atan2(z - Z, x - X)) + 360) / 22.5) % 4 == 0 else GATE)
    s.put(k, P, s.ball(P, (X, S + 24.6, Z), 1.7), 'waxed_copper_block')
    for z, way in ((Z - 10, 'north'), (Z + 10, 'south')):
        k.fill(X - 5, S + 14, z, X + 5, S + 20, z, 'dark_prismarine')
        letters(k, 'IN', X, S + 19, z + (-1 if way == 'north' else 1), way, SHUT_IN)
    for x, z in ((X - 5, Z), (X + 4, Z + 4), (X + 4, Z - 4)):
        k.set(x, S + 14, z, HANG)
        k.soft(x, S + 15, z, CREAM)


def hall_kitchen(k, D):
    """Swing doors with round windows, one on its way in and one on its way out."""
    w, h = 17, 17
    D.frame(w, h, {'white_concrete': 5, 'smooth_quartz': 2}, 'red_concrete')

    def swing(a, b):
        r = math.hypot(a - 4.2, b - 11)
        return 'glass' if r < 1.9 else 'light_gray_concrete' if r < 2.9 or b < 4 or a < 0.6 or a > 7.7 else 'smooth_quartz'
    D.sheet(-8.4, 34, 8.2, 16, swing, v0=0.6)
    D.sheet(8.4, 34, -8.2, 16, swing, v0=0.6)
    # The clock over it. It is ten past, of something.
    u, v, n = D.Q
    r = np.hypot(u, v - h - 8.4)
    D.put(s.both(r - 5.4, np.abs(n) - 1.3), 'red_concrete')
    D.put(s.both(r - 4.6, np.abs(n) - 1.7), 'white_concrete')
    for m in range(12):
        a = math.radians(m * 30)
        for q in (-1.7, 1.7):
            k.set(*D.cell(3.9 * math.sin(a), h + 8.4 + 3.9 * math.cos(a), q), 'gray_concrete')
    for q in (-2, 2):
        for i in range(4):
            k.set(*D.cell(i * 0.87 * (-1 if q > 0 else 1), h + 8.4 + i * 0.5, q), 'black_concrete')
        for i in range(3):
            k.set(*D.cell(0, h + 8.4 + i, q), 'black_concrete')
    # A parcel nobody signed for.
    x, y, z = D.at(-12, 2.6, 6.5)
    P = s.space(int(x) - 6, int(y) - 4, int(z) - 6, int(x) + 7, int(y) + 5, int(z) + 7)
    B = s.turned(P, (x, y, z), D.yaw + 24)
    body = s.box(B, (0, 0, 0), (4.2, 2.9, 3.2), 0.3)
    s.put(k, P, body, {'cc:jamb_timber': 1, 'packed_mud': 3})
    s.put(k, P, s.both(body - 0.6, np.minimum(np.abs(B[0]), np.abs(B[2])) - 0.5, D.p[1] - P[1]), 'white_wool')
    k.set(round(x), round(y) + 4, round(z), 'white_wool')


def hall_flap(k, D):
    """A door with a flap in it. The flap is as high as a man."""
    w, h = 12, 26
    D.frame(w, h, CREAM, 'smooth_sandstone', out=0.8)
    Leaf(tuple(D.at(-6.0, 0.6, 0)), D.yaw, 12, h - 0.6, thick=0.5).lay(k, (GATE, FELT, 'waxed_cut_copper'), knob='waxed_copper_block', holes=[(3.0, -1, 9.0, 5.8)])
    for u in (-3.6, 3.6):
        D.box(u, 2.6, 0, 0.6, 3.6, 1.5, 'waxed_cut_copper')
    D.box(0, 6.4, 0, 4.2, 0.6, 1.5, 'waxed_cut_copper')
    for i in range(6):
        for u in range(-3, 4):
            k.set(*D.cell(u, 5.8 - i * 0.62, 1.2 + i * 0.8), 'light_gray_stained_glass' if i < 5 else 'waxed_cut_copper')


def hall_lift(k, D):
    """A lift. Its doors stuck halfway. The cage behind is empty, and there is a stair in it now."""
    w, h = 12, 26
    dark = {'polished_blackstone': 4, 'gray_concrete': 2}
    D.frame(w, h, dark, 'waxed_cut_copper')

    def chevron(a, b):
        return 'waxed_cut_copper' if (b + int(a)) % 8 < 2 or a < 0.6 else 'polished_blackstone' if (b + int(a)) % 8 < 5 else 'gray_concrete'
    for side in (-1, 1):
        D.sheet(side * 6.2, 0, -side * 3.0, h - 0.6, chevron, v0=0.6)
    # The dial says it is between floors.
    u, v, n = D.Q
    top = h + 4.4
    r = np.hypot(u, v - top)
    D.put(s.both(r - 6.4, top - 0.4 - v, np.abs(n) - 1.0), dark)
    D.put(s.both(np.abs(r - 6.2) - 0.7, top - 0.4 - v, np.abs(n) - 1.6), 'waxed_cut_copper')
    for m in range(7):
        a = math.radians(m * 30)
        for q in (-1.2, 1.2):
            k.set(*D.cell(4.6 * math.cos(a), top + 0.4 + 4.6 * math.sin(a), q), SHUT_IN if m == 4 else 'white_concrete')
    for i in range(5):
        for q in (-1.6, 1.6):
            k.set(*D.cell(-i * 0.42, top + 0.4 + i * 0.9, q), 'red_concrete')
    # The shaft, a cage of bars.
    X, Z, S = round(D.p[0]) + 7, round(D.p[2]), D.p[1] - 1
    for y in range(S + 1, S + 31):
        for x in range(X - 4, X + 5):
            for z in range(Z - 4, Z + 5):
                rim, corner = max(abs(x - X), abs(z - Z)) == 4, abs(x - X) == 4 and abs(z - Z) == 4
                if corner or rim and (y - S) % 8 == 0:
                    k.set(x, y, z, 'polished_blackstone' if corner else 'waxed_cut_copper')
                elif rim and not (x == X - 4 and abs(z - Z) <= 2 and y < S + 26):
                    k.set(x, y, z, 'iron_bars')
                else:
                    k.set(x, y, z, 'air')
    k.fill(X - 4, S, Z - 4, X + 4, S, Z + 4, {'polished_blackstone': 1, 'gray_concrete': 1})
    k.fill(X - 4, S + 30, Z - 4, X + 4, S + 30, Z + 4, {'spruce_planks': 4, 'cc:jamb_timber': 3})
    for z in (Z - 4, Z + 4):
        k.fill(X - 5, S + 1, z, X - 5, S + 29, z, 'polished_blackstone')
    k.fill(X - 5, S, Z - 4, X - 5, S, Z + 4, 'polished_blackstone')
    helix(k, X, Z, 1.0, 3.4, S + 1, S + 31, 'dark_oak_slab', 0.0, 12, None, None)
    for x in range(X - 4, X + 5):
        for z in range(Z - 4, Z + 5):
            if max(abs(x - X), abs(z - Z)) == 4 and not (x == X - 4 and abs(z - Z) < 4):
                k.set(x, S + 31, z, 'iron_bars')
    k.fill(X, S + 1, Z, X, S + 33, Z, 'waxed_cut_copper')


def hall_shop(k, D):
    """A shop door with its blind down. It says SHUT, on both sides."""
    w, h = 12, 26
    D.frame(w, h, GATE, 'smooth_sandstone')
    D.box(0, h - 4.4, 0, 6.2, 0.7, 1.2, CREAM)
    D.box(0, h - 1.9, 0, 6.2, 1.9, 0.5, 'yellow_stained_glass')
    Leaf(tuple(D.at(-6.0, 0.6, 0)), D.yaw - 38, 11.6, h - 6, thick=0.4).lay(k, (GATE, FELT, 'waxed_cut_copper'), [(1.6, 1.6, 10, 6, 'panel'), (1.6, 8, 10, 18.4, 'glass')], knob='waxed_copper_block', letter=False)
    # The blind.
    for i in range(20):
        for j in range(-20, 21):
            u = j * 0.45
            tint = 'red_wool' if int(u + 9.4) // 3 % 2 else 'white_wool'
            k.set(*D.cell(u, h - 1.0 - i * 0.28, 1.8 + i * 0.4), tint)
            if i == 19 and int(u + 9.4) % 3 != 1:
                k.set(*D.cell(u, h - 2.0 - i * 0.28, 1.8 + i * 0.4), tint)
    # A bell on a spring.
    x, y, z = D.cell(4, h - 6, 1.6)
    k.set(x, y + 1, z, 'waxed_cut_copper').set(x, y, z, 'bell[attachment=ceiling,facing=north]')
    # The board stands on the step, where it was put when it fell off.
    lit, wide = pixels('SHUT')
    for q, flip in ((8.0, 1), (7.0, -1)):
        for i in np.arange(-1.0, wide + 0.01, 0.5):
            for j in range(-1, 7):
                on = (round(i), j) in lit
                u = (i - (wide - 1) / 2) * 0.95 * flip
                if q == 8.0 or on or True:
                    pos = D.cell(-u, 6.0 - j, q - (6 - j) * 0.16)
                    if on or k.empty(*pos):
                        k.set(*pos, 'smooth_sandstone' if on else 'red_terracotta')


def hall_gothic(k, D):
    """The door of a church, with a bell over it and nothing under the bell."""
    h = 26
    stone = {'cc:sill_stone': 6, 'smooth_sandstone': 2, 'cc:hatch_plate': 1}
    u, v, n = D.Q
    spring = 15.0
    pointed = np.where(v < spring, np.abs(u) - 6.4, np.maximum(np.hypot(u - 4.6, v - spring) - 11.0, np.hypot(u + 4.6, v - spring) - 11.0))
    D.put(s.both(s.box(D.Q, (0, h / 2, 0), (9.4, h / 2 + 0.6, 1.7)), -pointed), stone)
    D.put(s.both(np.abs(pointed - 1.2) - 0.7, np.abs(n - 1.7) - 0.9, -v - 0.4), 'smooth_sandstone')
    for side in (-1, 1):
        D.box(side * 9.6, h / 2 - 2, 0, 1.0, h / 2 - 2, 2.6, stone)
        D.put(s.both(s.box(D.Q, (side * 9.6, h - 2.4, 0), (1.0, 1.6, 2.6)), v - (h - 1.4) + np.abs(n) * 0.8), 'smooth_sandstone')
    D.box(0, h + 1.6, 0, 10.0, 1.2, 2.0, stone)
    D.box(0, h + 3.4, 0, 10.6, 0.7, 2.7, 'smooth_sandstone')
    D.box(0, -0.2, 1.4, 9.6, 0.6, 3.6, CREAM)

    def oak(a, b):
        uu = 6.4 - a
        if b > spring and math.hypot(uu + 4.6, b - spring) > 10.8:
            return None
        if b in (3, 4, 12, 13) and a < 5.4 or b in (5, 11, 14, 2) and 4.0 < a < 5.0:
            return 'gray_concrete'
        return 'waxed_copper_block' if 5.2 < a < 6.0 and b in (8, 9) else 'dark_oak_planks' if int(a) % 2 else 'stripped_dark_oak_wood'
    D.sheet(-6.4, 40, 6.3, 25, oak, v0=0.4)
    D.sheet(6.4, -40, -6.3, 25, oak, v0=0.4)
    # The bell hangs over the lintel in a stool of stone.
    for side in (-1, 1):
        D.box(side * 4.4, h + 9.4, 0, 0.9, 5.4, 1.2, stone)
    D.put(s.both(np.abs(v - (h + 20 - np.abs(u) * 0.9)) - 0.9, np.abs(u) - 6.4, np.abs(n) - 2.8), 'dark_prismarine')
    D.put(s.both(v - (h + 20 - np.abs(u) * 0.9), h + 14.4 - v, np.abs(n) - 0.7), stone)
    a, b = D.at(0, h + 8.0, 0), D.at(0, h + 13.6, 0)
    s.put(k, D.P, s.cut(s.lathe(D.P, a, b, [(0, 2.9), (0.15, 2.4), (0.6, 1.7), (0.9, 1.3), (1, 0.6)]), s.lathe(D.P, (a[0], a[1] - 1, a[2]), (b[0], b[1] - 1.4, b[2]), [(0, 2.0), (0.6, 0.9), (1, 0.2)])), 'waxed_copper_block')
    k.set(*D.cell(0, h + 14, 0), 'stripped_dark_oak_wood')


def hall_round(k, C, S):
    """The way along the tops of four of the doors, out of the lift. From up there one can read the mat."""
    y = S + 31
    boards = {'spruce_planks': 4, 'cc:jamb_timber': 3}
    tops = {a: (C + r * math.cos(math.radians(a)), C + r * math.sin(math.radians(a))) for a, r in ((330, 45), (0, 41), (30, 41), (60, 41))}
    shaft = lambda x, z: abs(x - C - 48) < 4 and abs(z - C) < 4
    line = lambda a: (-math.sin(math.radians(a)), math.cos(math.radians(a)))
    for a, (x, z) in tops.items():
        tx, tz = line(a)
        nx, nz = -math.cos(math.radians(a)), -math.sin(math.radians(a))
        for i in range(-23, 24):
            for j in range(-5, 6):
                u, n = i * 0.45, j * 0.45
                if a == 0:
                    n = n * 0.5 - 2.8
                px, pz = round(x + tx * u + nx * n), round(z + tz * u + nz * n)
                if shaft(px, pz):
                    continue
                k.soft(px, y - 1, pz, boards)
                if a != 0:
                    k.set(px, y - 1, pz, boards)
                keep = a == 60 and 3.0 < abs(u) < 5.8 and abs(n) < 1.7
                for h in range(4):
                    if not keep and k.get(px, y + h, pz) not in (None, 'air') and not (a == 0 and abs(n) < 2):
                        k.set(px, y + h, pz, 'air')
            for j in (-3.0, 3.0):
                if a == 0:
                    continue
                q = round(x + tx * i * 0.45 + nx * j), y, round(z + tz * i * 0.45 + nz * j)
                if not k.empty(q[0], y - 1, q[2]):
                    k.soft(*q, 'dark_oak_fence')
    for a, b in ((330, 0), (0, 30), (30, 60)):
        ends = []
        for q, side in ((a, 1), (b, -1)):
            x, z = tops[q]
            tx, tz = line(q)
            back = 2.8 if q == 0 else 0.0
            ends.append((x + tx * side * 9.4 + math.cos(math.radians(q)) * back, z + tz * side * 9.4 + math.sin(math.radians(q)) * back))
        (x0, z0), (x1, z1) = ends
        long = math.hypot(x1 - x0, z1 - z0)
        dx, dz = (x1 - x0) / long, (z1 - z0) / long
        n = int(long * 2.4) + 1
        for i in range(-2, n + 3):
            t = i / n
            low = 5.2 * max(0, t * (1 - t))
            h = int(round(2 * (y - low)))
            for w in np.arange(-1.0, 1.01, 0.5):
                cell = round(x0 + (x1 - x0) * t - dz * w), round(z0 + (z1 - z0) * t + dx * w)
                if h % 2:
                    k.soft(cell[0], h // 2, cell[1], 'spruce_slab')
                else:
                    k.soft(cell[0], h // 2 - 1, cell[1], 'spruce_planks')
            if 0 <= i <= n:
                for w in (-2.0, 2.0):
                    cell = round(x0 + (x1 - x0) * t - dz * w), round(z0 + (z1 - z0) * t + dx * w)
                    k.soft(cell[0], h // 2 - 1, cell[1], 'stripped_spruce_wood').soft(cell[0], h // 2, cell[1], 'spruce_fence')
    # A chair to read it from, and what the last reader left.
    x, _, z = round(tops[330][0]), 0, round(tops[330][1])
    k.set(x, y, z, 'dark_oak_stairs[facing=east]').set(x + 1, y, z + 1, 'barrel[facing=up]').set(x + 1, y + 1, z + 1, LAMP)
    k.note(x + 1, y, z - 1, 'Reading the Mat', 'From up here it says WELCOME. From down there it does not say anything. You are standing on it.', facing='west')
    x, z = round(tops[60][0]), round(tops[60][1])
    k.loot(x, y, z, 'north', 'doors_threshold_hall', 'barrel')


def hall_steps(k, C, S):
    """Lamps between the doors, two trees by the great one, a stand with umbrellas and the box the Doorman's book is in."""
    for i in (0, 1, 4, 5, 6, 7, 8, 11):
        a = math.radians(15 + 30 * i)
        k.lamp(round(C + 38.5 * math.cos(a)), S + 1, round(C + 38.5 * math.sin(a)), 6, 'dark_oak_fence', None, LAMP, 'waxed_cut_copper')
    for side in (-1, 1):
        x, z = C + side * 19.5, C + 40
        P = s.space(int(x) - 7, S, int(z) - 7, int(x) + 8, S + 28, int(z) + 8)
        s.put(k, P, s.lathe(P, (x, S + 1, z), (x, S + 7, z), [(0, 2.4), (0.8, 3.3), (0.82, 3.9), (1, 3.9)]), {'terracotta': 5, 'orange_terracotta': 1})
        s.put(k, P, s.drum(P, (x, S + 6, z), (x, S + 7.4, z), 2.9), 'coarse_dirt')
        s.put(k, P, s.limb(P, (x, S + 7, z), (x, S + 21, z), 0.8), 'stripped_dark_oak_wood')
        for y, r in ((S + 12.5, 4.2), (S + 19.5, 3.2), (S + 24.4, 2.1)):
            s.put(k, P, s.ball(P, (x, y, z), r) + 0.35 * s.noise(P, 2.4, y), LEAFAGE, soft=True)
    # Umbrellas.
    a = math.radians(256)
    x, z = C + 42 * math.cos(a), C + 42 * math.sin(a)
    P = s.space(int(x) - 8, S, int(z) - 8, int(x) + 9, S + 24, int(z) + 9)
    pot = s.lathe(P, (x, S + 1, z), (x, S + 10, z), [(0, 2.9), (0.08, 3.2), (0.9, 3.2), (0.92, 3.8), (1, 3.8)])
    s.put(k, P, s.cut(pot, s.drum(P, (x, S + 3, z), (x, S + 12, z), 2.2)), lambda q, y, w: 'waxed_cut_copper' if y in (S + 1, S + 10, S + 9) else 'light_blue_terracotta' if y in (S + 4, S + 6) else 'white_terracotta')
    for dx, dz, tint, tall in ((1.6, 0.6, 'black_wool', 17), (-1.5, 1.0, 'red_wool', 15), (0.2, -1.6, 'green_wool', 16)):
        foot, head = (x + dx * 0.4, S + 3, z + dz * 0.4), (x + dx * 2.2, S + tall, z + dz * 2.2)
        s.put(k, P, s.limb(P, foot, head, 0.8, 1.9), tint, soft=True)
        s.put(k, P, s.bent(P, [head, (head[0] + dx * 0.4, head[1] + 3, head[2] + dz * 0.4), (head[0] + dx * 0.9, head[1] + 4, head[2] + dz * 0.9), (head[0] + dx * 1.5, head[1] + 2.4, head[2] + dz * 1.5)], 0.6), 'stripped_dark_oak_wood', soft=True)
    # The box. A desk, a board with hooks and a stool.
    X, Z = C + 13, C - 41
    k.fill(X - 3, S, Z - 3, X + 3, S, Z + 3, {'spruce_planks': 4, 'cc:jamb_timber': 3})
    for y in range(S + 1, S + 7):
        for x in range(X - 3, X + 4):
            for z in range(Z - 3, Z + 4):
                rim, corner = max(abs(x - X), abs(z - Z)) == 3, abs(x - X) == 3 and abs(z - Z) == 3
                k.set(x, y, z, 'dark_prismarine' if corner else 'air' if not rim else 'glass_pane' if S + 3 <= y < S + 6 and z != Z - 3 else GATE)
    k.fill(X - 1, S + 1, Z + 3, X, S + 3, Z + 3, 'air')
    k.hip(X - 3, Z - 3, X + 3, Z + 3, S + 7, 'dark_prismarine_stairs', over=1, cap='waxed_cut_copper')
    for x in range(X - 2, X + 3):
        for y in (S + 4, S + 5):
            k.set(x, y, Z - 2, 'tripwire_hook[facing=south]')
    k.fill(X + 2, S + 1, Z - 1, X + 2, S + 1, Z + 1, 'dark_oak_slab[type=top]')
    k.set(X + 2, S + 2, Z + 1, LAMP).set(X + 2, S + 2, Z, 'bell[attachment=floor,facing=west]').set(X + 1, S + 1, Z, 'dark_oak_stairs[facing=west]')
    k.set(X, S + 6, Z, HANG)
    k.note(X - 2, S + 1, Z - 2, 'Reception', 'The Doorman was hired to keep the door. Nobody said which one. He is very thorough. He has kept all of them.',
           'If he asks whether you are expected, say yes. Everybody is. That is what the floor is for.', facing='south')
    k.loot(X - 2, S + 1, Z + 1, 'east', 'doors_threshold_hall', 'barrel')
    k.stand(X + 5, S + 1, Z + 1, 270, 'doorframe')
    k.path([(C, 0), (C, 4)], 5, {'coarse_dirt': 4, 'packed_mud': 3, TURF: 2}, S)


# the Bell Board

# Who lives there, from the top down, the left side first, with the colour each has painted the back of the house.
TENANTS = (('MAY', 'lime_terracotta'), ('LEN', 'light_blue_terracotta'), ('IVY', 'green_terracotta'), ('SID', 'white_terracotta'), ('ANN', 'pink_terracotta'),
           ('YOU', 'yellow_terracotta'), ('JOE', 'cyan_terracotta'), ('PAM', 'magenta_terracotta'), ('NED', 'blue_terracotta'), ('KIT', 'orange_terracotta'))
PANEL = {'waxed_exposed_cut_copper': 9, 'waxed_weathered_cut_copper': 1}
SHINE, INK_ = 'waxed_copper_block', 'black_concrete'
BRICK = {'bricks': 7, 'terracotta': 1, 'brown_terracotta': 1}
FRONT = {'smooth_sandstone': 5, 'white_terracotta': 2, 'cc:sill_stone': 2}


def bell_board(c):
    k = Field(c.build('doors_bell_board', (72, 86, 74), 'the bell board: the panel from beside a front door, with ten bells on it, as high as the house would have been. The house was never ordered. It came anyway, as thick as the '
                      'panel, and behind every bell somebody was just on the way down. The tenth name was put in last and it says YOU'), 8)
    X, S, F = 34, 8, 44
    bell_shell(k, X, S, F)
    bell_panel(k, X, S, F)
    bell_stairs(k, X, S, F)
    for n, (name, tint) in enumerate(TENANTS):
        side, row = -1 if n < 5 else 1, 4 - n % 5
        bell_flat(k, X, S, F, side, row, n, name, tint)
    bell_ground(k, X, S, F)
    bell_cellar(k, X, S, F)
    bell_attic(k, X, S, F)
    bell_front(k, X, S, F)
    bell_yard(k, X, S, F)
    k.settle()


def storey(S, row):
    """The floor of a row of flats."""
    return S + 9 + 8 * row


def bell_shell(k, X, S, F):
    """The walls and floors behind the panel and the torn piece of house front it is screwed to."""
    top = storey(S, 5)
    for y in range(S + 1, S + 72):
        for x in range(-33, 34):
            edge = 30.6 + 1.6 * math.sin(y * 0.55 + (1 if x > 0 else 3)) + 1.2 * math.sin(y * 1.9)
            head = S + 66 + 2.2 * math.sin(x * 0.42) + 1.3 * math.sin(x * 1.3 + 1)
            if abs(x) > edge or y > head:
                continue
            # The courses end where the bricks end.
            if (abs(x) > edge - 1 or y > head - 1) and (x + y) % 2:
                continue
            for z in (F - 2, F - 1, F):
                if z == F and (abs(x) > edge - 2 and y % 3 == 0):
                    continue
                torn = abs(x) > edge - 2.6 or y > head - 2.6 or abs(math.sin(x * 0.9 + y * 0.37)) < 0.06
                k.set(X + x, y, z, 'cc:sill_stone' if y in (S + 1, S + 2) or abs(x) == 27 or y == S + 64 else BRICK if torn or z < F else FRONT)
    for side in (-1, 1):
        for y in range(S + 1, top + 1):
            k.fill(X + side * 25, y, F - 14, X + side * 25, y, F - 3, 'cc:sill_stone' if (y - S - 9) % 8 == 0 else {'bricks': 5, 'brown_terracotta': 1})
        k.fill(X + side * 4, S + 1, F - 13, X + side * 4, top - 1, F - 3, 'white_terracotta')
    k.fill(X - 25, S + 1, F - 14, X + 25, top, F - 14, {'bricks': 5, 'terracotta': 1})
    k.fill(X - 25, S, F - 14, X + 25, S, F, SILL)
    for row in range(6):
        f = storey(S, row)
        k.fill(X - 24, f, F - 13, X + 24, f, F - 3, 'spruce_planks')
        k.fill(X - 24, f - 1, F - 13, X + 24, f - 1, F - 3, 'white_terracotta')


def bell_panel(k, X, S, F):
    """The panel: ten bells, ten names, a grille to talk to and a hood over it."""
    y0, y1, w = S + 1, S + 62, 26
    for x in range(-w, w + 1):
        for y in range(y0, y1 + 1):
            e = min(w - abs(x), y - y0, y1 - y)
            if min(w - abs(x), 9) + min(y - y0, y1 - y) < 2:
                continue
            k.set(X + x, y, F, SHINE if e == 0 else BRASS if e == 1 else PANEL)
            k.set(X + x, y, F - 1, 'brown_terracotta')
            if e == 0:
                k.set(X + x, y, F + 1, BRASS)
    for x in (-22, 22):
        for y in (S + 58,):
            for a in range(-2, 3):
                for b in range(-2, 3):
                    if math.hypot(a, b) < 2.4:
                        k.set(X + x + a, y + b, F + 1, INK_ if a == (b if x * (y - 30) > 0 else -b) else SHINE)
    # The bells and the names.
    for n, (name, tint) in enumerate(TENANTS):
        side, f = -1 if n < 5 else 1, storey(S, 4 - n % 5)
        cx, cy = X + side * 6, f + 4
        for a in range(-4, 5):
            for b in range(-4, 5):
                d = math.hypot(a, b)
                if d < 3.5:
                    k.set(cx + a, cy + b, F, SHINE)
                    k.set(cx + a, cy + b, F + 1, 'white_concrete' if d < 2.4 else BRASS)
        # It can be rung. The bell hangs on the other side of it.
        bx, by = X + side * 5, f + 2
        k.set(bx, by, F + 2, 'stone_button[face=wall,facing=south]')
        k.fill(bx, by, F - 3, bx, by + 1, F, 'air').set(bx, by, F, 'bell[attachment=single_wall,facing=south]').set(bx, by + 1, F, SHINE)
        mine = name == 'YOU'
        lit, wide = pixels(name)
        px = X + side * 17
        for a in range(-7, 8):
            for b in range(7):
                rim = abs(a) == 7 or b in (0, 6)
                i, j = a + 5, 5 - b
                k.set(px + a, f + 1 + b, F + (1 if rim else 0), SHINE if rim else ('red_concrete' if mine else INK_) if (i, j) in lit else 'pearlescent_froglight' if mine else 'ochre_froglight')
        # Rain has run down from every plate.
        for a in (-6, -3, 2, 5):
            for b in range((a * 7 + n * 5) % 4):
                if k.get(px + a, f - b, F) in ('waxed_exposed_cut_copper', 'waxed_weathered_cut_copper'):
                    k.set(px + a, f - b, F, 'waxed_oxidized_cut_copper')
    # What one talks to.
    cy = S + 55
    for x in range(-17, 18):
        for y in range(-5, 6):
            if abs(x) > 15 and abs(y) > 3:
                continue
            k.set(X + x, cy + y, F + 1, SHINE if abs(x) == 17 or abs(y) == 5 or abs(x) > 15 and abs(y) == 3 else BRASS)
            if abs(x) < 16 and abs(y) < 5 and (x + 16) % 4 in (1, 2) and (y + 5) % 3 in (1, 2):
                k.fill(X + x, cy + y, F - 2, X + x, cy + y, F + 1, 'air')
    # The hood, and the lamp under it.
    for x in range(-28, 29):
        for d in range(5):
            y = y1 + 2 - (d // 2)
            k.set(X + x, y, F + 1 + d, BRASS if abs(x) < 28 else SHINE)
            k.set(X + x, y + 1, F + 1 + d, 'waxed_cut_copper_slab') if d in (0, 2, 4) else None
        k.set(X + x, y1 - 1, F + 5, SHINE)
        k.fill(X + x, y1 + 1, F - 1, X + x, y1 + 3, F, BRASS)
        if abs(x) < 26 and x % 6 in (0, 1, 2):
            k.set(X + x, y1, F + 3, SHUT_IN)
    for x in (-28, 28):
        for d in range(5):
            k.fill(X + x, y1 - 1, F + 1 + d, X + x, y1 + 2 - (d // 2), F + 1 + d, SHINE)
    # RING and WAIT, on two small plates at the foot.
    for x, text in ((-17, 'RING'), (17, 'WAIT')):
        lit, wide = pixels(text)
        for a in range(-9, 10):
            for b in range(7):
                rim = abs(a) == 9 or b in (0, 6)
                k.set(X + x + a, S + 1 + b, F + (1 if rim else 0), SHINE if rim else INK_ if (a + 7, 5 - b) in lit else 'smooth_sandstone')
    # In by the keyhole.
    for x in range(-6, 7):
        for y in range(1, 9):
            if abs(x) + (y - 1 if y < 2 else 8 - y if y > 6 else 9) > 5 and abs(x) < 7:
                k.set(X + x, S + y, F + 1, SHINE if abs(x) == 6 or y == 8 else BRASS)
            if math.hypot(x, y - 5.2) < 2.7 or abs(x) <= 1 and y < 5:
                k.fill(X + x, S + y, F - 2, X + x, S + y, F + 1, 'air')
            elif math.hypot(x, y - 5.2) < 3.8 or abs(x) == 2 and y < 5:
                k.set(X + x, S + y, F + 1, INK_)


def bell_stairs(k, X, S, F):
    """The stairs in the middle, with a landing at every pair of doors, and the pipe that carries what is said."""
    stair = 'spruce_stairs'
    k.fill(X - 3, S + 1, F - 13, X + 3, storey(S, 5) - 2, F - 3, 'air')
    for row in range(-1, 5):
        f = S if row < 0 else storey(S, row)
        up = storey(S, row + 1)
        rise = up - f
        second = rise - 4
        if row >= 0:
            k.fill(X - 3, f, F - 6, X + 3, f, F - 3, 'spruce_planks').fill(X - 3, f - 1, F - 6, X + 3, f - 1, F - 3, 'white_terracotta')
        if row == 4:
            break
        for i in range(4):
            for x in (X - 3, X - 2, X - 1):
                k.set(x, f + 1 + i, F - 7 - i, stair + '[facing=north]').set(x, f + i, F - 7 - i, stair + '[facing=south,half=top]') if i else k.set(x, f + 1, F - 7, stair + '[facing=north]')
        m = f + 4
        k.fill(X - 3, m, F - 13, X + 3, m, F - 11, 'spruce_planks')
        for i in range(second):
            z = F - 6 - second + i
            for x in (X + 1, X + 2, X + 3):
                k.set(x, m + 1 + i, z, stair + '[facing=south]')
                if i:
                    k.set(x, m + i, z, stair + '[facing=north,half=top]')
        for i in range(4):
            k.set(X, f + 2 + i, F - 7 - i, 'spruce_fence')
        k.set(X - 3, m + 1, F - 13, ('potted_fern', 'barrel[facing=up]', 'potted_red_tulip', 'decorated_pot', 'barrel[facing=up]')[row % 5])
        # A window on the half landing.
        k.fill(X - 1, m + 2, F - 14, X + 1, m + 4, F - 14, 'yellow_stained_glass').fill(X - 2, m + 1, F - 15, X + 2, m + 1, F - 15, 'cc:sill_stone')
        k.set(X + 2, m + 5, F - 12, HANG) if k.get(X + 2, m + 6, F - 12) else None
        if row >= 0:
            k.set(X, f + 6, F - 4, HANG)
    k.fill(X, S + 1, F - 9, X, storey(S, 5) - 1, F - 9, 'waxed_oxidized_copper')
    k.set(X, S + 7, F - 4, HANG)
    # The ways into the flats.
    for row in range(5):
        f = storey(S, row)
        for side in (-1, 1):
            k.fill(X + side * 4, f + 1, F - 6, X + side * 4, f + 3, F - 5, 'air')
            for z in (F - 7, F - 4):
                k.fill(X + side * 4, f + 1, z, X + side * 4, f + 4, z, TIMBER)
            k.fill(X + side * 4, f + 4, F - 6, X + side * 4, f + 4, F - 5, TIMBER)
            k.set(X + side * 3, f + 1, F - 6, ('red', 'brown', 'green', 'gray', 'brown')[row] + '_carpet').set(X + side * 3, f + 1, F - 5, ('red', 'brown', 'green', 'gray', 'brown')[row] + '_carpet')


WALLS = ('pink_wool', 'light_blue_wool', 'green_wool', 'white_wool', 'orange_wool', 'white_terracotta', 'cyan_wool', 'magenta_wool', 'light_gray_wool', 'yellow_wool')


def bell_flat(k, X, S, F, side, row, n, name, tint):
    """One flat. Whoever lives there had just got up to answer."""
    f = storey(S, row)
    y = f + 1
    way = 'east' if side > 0 else 'west'      # away from the stairs
    back = 'west' if side > 0 else 'east'

    def put(u, v, w, block):
        """u from the stairs outwards, v up, w from the panel to the back."""
        k.set(X + side * (5 + u), y + v, F - 4 - w, block)

    def box(u0, v0, w0, u1, v1, w1, block):
        k.fill(X + side * (5 + u0), y + v0, F - 4 - w0, X + side * (5 + u1), y + v1, F - 4 - w1, block)

    def free_(u, v, w):
        return k.empty(X + side * (5 + u), y + v, F - 4 - w)
    # Walls of its own colour inside and out.
    box(0, 0, 0, 18, 5, 9, 'air')
    paper = WALLS[n]
    for u in range(19):
        for v in range(6):
            if (u + v) % 2 == 0 or v in (0, 5):
                k.set(X + side * (5 + u), y + v, F - 3, paper if v else TIMBER)
            if k.get(X + side * (5 + u), y + v, F - 14):
                k.set(X + side * (5 + u), y + v, F - 14, tint if (u * 3 + v * 5) % 13 else 'bricks')
            box(u, v, -1, u, v, -1, paper if v else TIMBER) if not (u == 0 and v in (1, 2)) else None
    k.fill(X + side * 5, y + 1, F - 3, X + side * 5, y + 2, F - 3, 'air')
    for w in range(10):
        box(18, 0, w, 18, 5, w, 'air')
        k.fill(X + side * 24, y, F - 4 - w, X + side * 24, y + 5, F - 4 - w, paper).set(X + side * 24, y, F - 4 - w, TIMBER)
    # A window at the back, a way out to the balcony and a window at the side.
    for u0 in (3,):
        k.fill(X + side * (5 + u0), y + 1, F - 14, X + side * (7 + u0), y + 3, F - 14, 'glass_pane')
        k.fill(X + side * (4 + u0), y, F - 15, X + side * (8 + u0), y, F - 15, 'cc:sill_stone').fill(X + side * (4 + u0), y + 4, F - 15, X + side * (8 + u0), y + 4, F - 15, 'cc:sill_stone')
        for i in range(3):
            k.set(X + side * (5 + u0 + i), y + 1, F - 15, ('potted_red_tulip', 'potted_fern', 'potted_oxeye_daisy')[(i + n) % 3]) if n % 2 == 0 else None
    k.fill(X + side * 17, y, F - 14, X + side * 18, y + 2, F - 14, 'air').fill(X + side * 16, y, F - 14, X + side * 16, y + 3, F - 14, TIMBER).fill(X + side * 19, y, F - 14, X + side * 19, y + 3, F - 14, TIMBER)
    k.fill(X + side * 17, y + 3, F - 14, X + side * 18, y + 3, F - 14, TIMBER)
    k.fill(X + side * 14, f, F - 17, X + side * 21, f, F - 15, 'spruce_planks').fill(X + side * 14, f - 1, F - 15, X + side * 21, f - 1, F - 15, 'spruce_stairs[facing=south,half=top]')
    k.fill(X + side * 14, y, F - 17, X + side * 21, y, F - 17, 'spruce_fence')
    for z in (F - 16, F - 15):
        k.set(X + side * 14, y, z, 'spruce_fence').set(X + side * 21, y, z, 'spruce_fence')
    k.fill(X + side * 25, y + 1, F - 9, X + side * 25, y + 3, F - 8, 'glass_pane').fill(X + side * 24, y + 1, F - 9, X + side * 24, y + 3, F - 8, 'air')
    k.fill(X + side * 26, y, F - 10, X + side * 26, y, F - 7, 'cc:sill_stone')
    # What every one of them has: a hall with a hook, a table with one cup, a stove and a bed.
    box(9, 0, 4, 9, 5, 9, paper)
    box(9, 0, 4, 9, 0, 9, TIMBER)
    box(9, 0, 6, 9, 2, 7, 'air')
    put(4, 5, 5, HANG)
    put(13, 5, 3, HANG)
    if n != 5:
        # The way from the chair to the door, as somebody in a hurry took it.
        for u, w in ((5, 6), (4, 4), (3, 3), (1, 2), (0, 1)):
            put(u, 0, w, 'brown_carpet' if (u + w) % 2 else 'light_gray_carpet')
        put(6, 0, 7, 'spruce_fence')
        put(6, 1, 7, 'spruce_pressure_plate')
        put(5, 0, 8, 'oak_stairs[facing=%s]' % ('south' if n % 2 else way))
        put(7, 0, 9, 'smoker[facing=south,lit=true]')
        put(8, 0, 9, 'cauldron')
        put(7, 2, 9, 'spruce_slab[type=top]')
        put(8, 2, 9, 'spruce_slab[type=top]')
        put(7, 3, 9, 'decorated_pot')
        put(8, 3, 9, 'candle[candles=2,lit=true]')
        put(2, 2, 0, 'tripwire_hook[facing=north]')
        k.bed(X + side * 22, y, F - 12, way, ('lime', 'light_blue', 'green', 'gray', 'pink', 'yellow', 'cyan', 'magenta', 'blue', 'orange')[n])
        put(18, 0, 9, 'barrel[facing=up]')
        put(18, 1, 9, 'candle[candles=1,lit=true]')
    if name == 'MAY':
        for u, w, p in ((1, 9, 'potted_fern'), (2, 9, 'potted_azalea_bush'), (0, 8, 'potted_oxeye_daisy'), (11, 9, 'potted_fern'), (12, 9, 'potted_flowering_azalea_bush'), (17, 1, 'potted_fern'), (15, 1, 'potted_red_tulip'), (13, 1, 'potted_blue_orchid')):
            put(u, 0, w, p)
        box(11, 0, 1, 12, 0, 1, 'grass_block')
        put(11, 1, 1, 'potted_allium')
        put(12, 1, 1, 'potted_cornflower')
        put(16, 0, 4, 'cauldron')
    elif name == 'LEN':
        box(11, 0, 9, 14, 0, 9, 'crafting_table')
        put(12, 1, 9, LAMP)
        put(14, 1, 9, 'light_gray_carpet')
        box(18, 0, 1, 18, 4, 1, 'ladder[facing=%s]' % back)
        put(13, 0, 1, 'anvil[facing=east]')
        put(15, 0, 1, 'barrel[facing=up]')
    elif name == 'IVY':
        for u in range(10, 18):
            for w in range(0, 10):
                if (u * 7 + w * 5) % 4 == 0 and free_(u, 4, w):
                    put(u, 5, w, 'azalea_leaves[persistent=true]')
                    if (u + w) % 3 == 0:
                        put(u, 4, w, 'azalea_leaves[persistent=true]')
        box(13, 0, 5, 13, 4, 5, 'stripped_oak_log[axis=y]')
        for u, v, w in ((12, 4, 5), (14, 4, 5), (13, 4, 4), (13, 4, 6), (12, 3, 5), (14, 3, 4)):
            put(u, v, w, 'azalea_leaves[persistent=true]')
    elif name == 'SID':
        for u in range(10, 18):
            for w in (0, 1, 2):
                h = (u * 5 + w * 3) % 5 - w
                for v in range(h):
                    put(u, v, w, 'cc:shred_drift' if (u + v) % 3 else 'white_wool')
        put(11, 0, 9, 'white_wool')
        put(12, 0, 9, 'cc:shred_drift')
        put(12, 1, 9, 'white_wool')
        k.note(X + side * 16, y, F - 9, 'Every Morning', 'I keep the papers for when I have time. There is one from every day I was going to go out.', 'All the front pages are the same. It says the bell rang.', facing='south')
    elif name == 'ANN':
        box(12, 0, 0, 16, 1, 0, 'dark_oak_planks')
        for u in range(12, 17):
            put(u, 0, 1, 'note_block')
            put(u, 1, 1, 'white_carpet' if u % 2 else 'black_carpet')
        put(14, 0, 3, 'dark_oak_stairs[facing=north]')
        put(12, 2, 0, 'candle[candles=3,lit=true]')
        put(16, 2, 0, 'potted_red_tulip')
    elif name == 'YOU':
        k.bed(X + side * 22, y, F - 12, way, 'white')
        put(18, 0, 9, 'barrel[facing=up]')
        put(18, 1, 9, LAMP)
        put(16, 0, 7, 'black_carpet')
        put(5, 0, 7, 'oak_planks')
        put(5, 1, 7, 'potted_poppy')
        put(4, 0, 7, 'oak_stairs[facing=%s]' % back)
        put(7, 0, 9, 'smoker[facing=south,lit=true]')
        put(8, 0, 9, 'cauldron')
        k.rug(X + side * 7, F - 9, X + side * 11, F - 5, y, 'white', 'red')
        k.loot(X + side * 6, y, F - 13, 'south', 'doors_bell_board', 'chest')
        k.note(X + side * 9, y, F - 13, 'For You', 'There was one flat left and one plate left. The bed is made and the kettle has just boiled.',
               'Nobody told us your name, so we put what everybody says. You have post. It has been coming for years.', facing='south')
    elif name == 'JOE':
        box(11, 0, 0, 16, 1, 3, 'white_concrete')
        box(12, 1, 1, 15, 1, 2, 'water')
        put(11, 2, 1, BRASS)
        put(12, 2, 0, 'black_carpet')
        put(15, 0, 4, 'spruce_planks')
        put(14, 0, 5, 'light_blue_carpet')
        put(13, 0, 4, 'light_blue_carpet')
        put(16, 0, 6, 'white_carpet')
    elif name == 'PAM':
        for i, u in enumerate(range(11, 18)):
            box(u, 0, 0, u, i % 3, 0, ('red_wool', 'white_wool', 'yellow_wool', 'purple_wool', 'light_blue_wool', 'pink_wool', 'lime_wool')[i])
        put(12, 0, 4, 'loom[facing=south]')
        put(14, 0, 4, 'birch_planks')
        put(14, 1, 4, 'magenta_carpet')
        put(11, 0, 9, 'barrel[facing=up]')
    elif name == 'NED':
        box(11, 0, 0, 17, 2, 2, 'glass')
        box(12, 0, 1, 16, 1, 1, 'water')
        box(12, 2, 1, 16, 2, 1, 'glass')
        put(13, 0, 1, 'tube_coral_block')
        put(15, 0, 1, 'horn_coral_block')
        box(11, 0, 0, 17, 0, 0, 'light_blue_concrete')
        put(14, 0, 5, 'oak_stairs[facing=%s]' % 'north')
    elif name == 'KIT':
        for v, half_ in enumerate((2, 1, 0)):
            for a in range(-half_, half_ + 1):
                for w in range(1, 5):
                    if abs(a) == half_:
                        put(14 + a, v, w, 'red_wool' if w % 2 else 'white_wool')
        put(14, 0, 1, 'light_gray_carpet')
        for u, w, p in ((11, 6, 'red_concrete'), (12, 6, 'blue_concrete'), (12, 7, 'yellow_concrete'), (17, 5, 'lime_concrete')):
            put(u, 0, w, p)
        put(12, 1, 6, 'yellow_concrete')


def bell_ground(k, X, S, F):
    """Down by the door: the bicycles on the left, the post on the right."""
    y = S + 1
    for side in (-1, 1):
        a, b = sorted((X + side * 5, X + side * 24))
        k.fill(a, y, F - 13, b, y + 6, F - 4, 'air')
        k.fill(a, S, F - 13, b, S, F - 4, 'cc:sill_stone')
        k.fill(X + side * 4, y, F - 6, X + side * 4, y + 2, F - 5, 'air')
        for z in (F - 7, F - 4):
            k.fill(X + side * 4, y, z, X + side * 4, y + 3, z, TIMBER)
        k.fill(X + side * 4, y + 3, F - 6, X + side * 4, y + 3, F - 5, TIMBER)
        k.set(X + side * 10, y + 6, F - 8, HANG).set(X + side * 19, y + 6, F - 8, HANG)
        k.fill(X + side * 25, y + 2, F - 9, X + side * 25, y + 4, F - 8, 'glass_pane')
        k.fill(X + side * 26, y + 1, F - 10, X + side * 26, y + 1, F - 7, 'cc:sill_stone')
    # Out at the back.
    k.fill(X - 1, y, F - 14, X, y + 2, F - 14, 'air').fill(X - 2, y, F - 14, X - 2, y + 3, F - 14, TIMBER).fill(X + 1, y, F - 14, X + 1, y + 3, F - 14, TIMBER).fill(X - 2, y + 3, F - 14, X + 1, y + 3, F - 14, TIMBER)
    # Boxes for letters. One of them is full.
    for i in range(10):
        x = X + 7 + i
        for j in range(2):
            k.set(x, y + 1 + j, F - 4, 'barrel[facing=north]' if i != 6 else 'white_wool')
        k.set(x, y, F - 4, 'spruce_planks')
    k.set(X + 13, y, F - 5, 'white_wool').set(X + 13, y + 1, F - 5, 'white_carpet').set(X + 12, y, F - 5, 'white_carpet').set(X + 14, y, F - 6, 'white_carpet').set(X + 13, y, F - 6, 'white_carpet')
    k.desk(X + 20, y, F - 13, 'north', 4, 'spruce', (LAMP, 'white_carpet', 'light_gray_carpet', 'flower_pot'))
    k.crates(X + 6, y, F - 13, 6, spread=2)
    k.note(X + 11, y, F - 6, 'Post', 'All the post is for one flat. It is addressed by hand. It says You.', 'The other nine have never had so much as a card.', facing='north')
    # Bicycles, more or less.
    for i, x in enumerate((X - 23, X - 20, X - 17)):
        tint = ('red_concrete', 'cyan_concrete', 'gray_concrete')[i]
        for z in (F - 6, F - 10):
            k.set(x, y, z, 'black_concrete').set(x, y + 1, z, 'iron_bars')
        k.fill(x, y + 1, F - 9, x, y + 1, F - 7, tint).set(x, y + 2, F - 7, 'black_carpet')
    k.set(X - 14, y, F - 4, 'barrel[facing=up]').set(X - 13, y, F - 4, 'spruce_planks').set(X - 14, y + 1, F - 4, LAMP)


def bell_cellar(k, X, S, F):
    """Under the house all ten wires come down to one bell, and one person answers it."""
    x0, x1, z0, z1 = X - 22, X - 3, F - 13, F - 4
    k.fill(x0 - 1, 1, z0 - 1, x1 + 1, S - 1, z1 + 1, SILL).fill(x0, 1, z0, x1, 1, z1, 'spruce_planks').fill(x0, 2, z0, x1, S - 2, z1, 'air')
    # Down from the bicycles.
    k.fill(x0, S - 1, z0, x0 + 6, S, z0 + 1, 'air')
    k.flight(x0 + 6, 2, z0 + 1, 'west', 7, 2, 'spruce_stairs', None, None, 5)
    k.fill(x0 - 1, S, z0, x0 - 1, S, z0 + 1, SILL)
    for x in range(x0, x0 + 7):
        k.set(x, S + 1, z0 + 2, 'spruce_fence')
    k.set(x0 + 7, S + 1, z0, 'spruce_fence').set(x0 + 7, S + 1, z0 + 1, 'spruce_fence').set(x0 + 7, S + 1, z0 + 2, 'spruce_fence')
    # The wires, one for every bell, across the ceiling and down to the desk.
    bx, bz = X - 9, z1
    for i, tint in enumerate(('red', 'white', 'green', 'yellow', 'blue', 'orange', 'pink', 'light_blue', 'black', 'lime')):
        x = x1 - i
        k.fill(x, S - 2, z0, x, S - 2, z1 - (i % 3), tint + '_concrete')
        k.fill(min(x, bx), S - 2, z1 - (i % 3), max(x, bx), S - 2, z1 - (i % 3), tint + '_concrete')
    k.fill(bx, 5, z1, bx, S - 3, z1, 'red_concrete').set(bx - 1, 5, z1, 'yellow_concrete').set(bx + 1, 5, z1, 'blue_concrete')
    k.set(bx, 4, z1, 'bell[attachment=ceiling,facing=north]')
    k.fill(bx - 2, 2, z1, bx + 2, 2, z1, 'dark_oak_planks').set(bx - 2, 3, z1, LAMP).set(bx + 1, 3, z1, 'white_carpet').set(bx + 2, 3, z1, 'flower_pot').set(bx, 2, z1 - 1, 'dark_oak_stairs[facing=north]')
    k.set(bx, 3, z1, 'light_gray_carpet')
    # The mouth of the pipe.
    P = s.space(X - 7, 1, F - 13, X + 2, S, F - 4)
    k.fill(X - 4, 5, F - 9, X, 5, F - 9, 'waxed_oxidized_copper').fill(X, 5, F - 9, X, S, F - 9, 'waxed_oxidized_copper')
    s.put(k, P, s.drum(P, (X - 6.4, 5, F - 9), (X - 3.6, 5, F - 9), 1.7, 0.7), BRASS)
    k.bed(x0 + 1, 2, z1, 'west', 'red').set(x0, 2, z1 - 1, 'barrel[facing=up]').set(x0, 3, z1 - 1, 'candle[candles=3,lit=true]')
    k.stove(x0 + 5, 2, z1, 'north', 0).set(x0 + 6, 2, z1, 'cauldron').set(x0 + 7, 2, z1, 'barrel[facing=up]').set(x0 + 7, 3, z1, 'cake')
    # Everything that has ever been said through it, on cards.
    k.shelves(X - 13, 2, z0, 'south', 8, 4, 0.2)
    k.set(X - 12, S - 2, F - 8, HANG) if k.empty(X - 12, S - 2, F - 8) else None
    k.set(x0 + 9, S - 2, z1 - 4, HANG)
    k.loot(x1, 2, z0 + 1, 'west', 'doors_bell_board', 'chest')
    k.note(bx - 1, 2, z1 - 2, 'What To Say', 'All ten bells ring down here. I answer as whoever they rang for. One: Who is it. Two: Come up. Three: I am on my way down.',
           'Never say Two and Three to the same bell. We did that once. They are still passing each other on the stairs.', facing='north')


def bell_attic(k, X, S, F):
    """Behind the grille, under the roof."""
    f = storey(S, 5)
    for x in range(X - 25, X + 26):
        for z in range(F - 15, F - 1):
            y = f + 2 + (z - F + 15)
            rim = abs(x - X) == 25
            if rim and z > F - 15 and z < F - 1:
                k.fill(x, f, z, x, y - 1, z, 'bricks')
            k.set(x, y, z, 'spruce_stairs[facing=south]' if (x + z) % 9 else 'dark_oak_stairs[facing=south]')
            if z < F - 2:
                k.set(x, y, z + 1, 'spruce_planks')
            if not rim and z >= F - 13:
                k.fill(x, f + 1, z, x, y - 2, z, 'air')
    for z in range(F - 15, F - 1):
        y = f + 2 + (z - F + 15)
        for x in (X - 26, X + 26):
            k.set(x, y, z, 'dark_oak_stairs[facing=south]').set(x, y - 1, z, 'dark_oak_stairs[facing=north,half=top]')
    # Up from the last landing.
    k.fill(X - 3, f - 1, F - 6, X - 3, f, F - 6, 'air')
    for y in range(storey(S, 4) + 1, f + 1):
        k.set(X - 3, y, F - 6, 'ladder[facing=east]')
        if k.empty(X - 4, y, F - 6):
            k.set(X - 4, y, F - 6, TIMBER)
    # The horn, narrow at the pipe and wide at the grille.
    cy = S + 55
    P = s.space(X - 12, f, F - 12, X + 12, f + 14, F - 2)
    long = 7.0
    t = (P[2] - (F - 9.5)) / long
    r = 0.9 + 4.4 * np.clip(t, 0, 1) ** 1.6
    d = np.hypot(P[0] - X, P[1] - cy)
    s.put(k, P, np.maximum(np.maximum(d - r, r - 1.3 - d), np.maximum(-t, t - 1.0)), BRASS)
    k.fill(X, f, F - 9, X, cy - 1, F - 9, 'waxed_oxidized_copper').set(X, cy, F - 9, 'waxed_oxidized_copper')
    # Boxes, a chair at a hole and what one sees from it.
    y = f + 1
    k.crates(X - 23, y, F - 9, 8, spread=3).crates(X + 18, y, F - 8, 8, spread=3)
    k.set(X + 11, y, F - 4, 'spruce_stairs[facing=north]').set(X + 12, y, F - 4, 'barrel[facing=up]').set(X + 12, y + 1, F - 4, LAMP)
    k.bed(X - 12, y, F - 5, 'west', 'light_gray').set(X - 13, y, F - 4, 'barrel[facing=up]').set(X - 13, y + 1, F - 4, 'candle[candles=2,lit=true]')
    k.fill(X - 9, y, F - 4, X - 9, y + 2, F - 4, 'spruce_planks').fill(X + 9, y, F - 4, X + 9, y + 2, F - 4, 'spruce_planks')
    k.loot(X + 15, y, F - 5, 'north', 'doors_bell_board', 'barrel')
    k.note(X + 10, y, F - 5, 'From The Grille', 'You can hear the ones outside from here. They are very polite. They say it does not matter and they will wait.', 'I counted the chairs. I did not know what to do then.', facing='north')
    # Chimneys, one for every kettle on that side.
    for side in (-1, 1):
        x, z = X + side * 17, F - 9
        k.fill(x - 1, f + 6, z - 1, x + 1, f + 15, z + 1, {'bricks': 5, 'terracotta': 1})
        k.fill(x - 2, f + 14, z - 2, x + 2, f + 14, z + 2, 'cc:sill_stone')
        for a in (-1, 1):
            k.fill(x + a, f + 16, z, x + a, f + 17, z, 'terracotta')
        k.set(x, f + 16, z, 'campfire[lit=true,signal_fire=false]')


def bell_front(k, X, S, F):
    """The rungs up the middle, with a step at every pair of bells for those who cannot reach."""
    top = storey(S, 4)
    for y in range(S + 9, top + 1):
        k.set(X, y, F + 1, 'ladder[facing=south]')
    for y in range(S + 1, S + 10):
        k.set(X + 7, y, F + 2, 'ladder[facing=south]').set(X + 7, y, F + 1, BRASS if y != S + 9 else SHINE)
    for row in range(5):
        f = storey(S, row)
        for x in range(-2, 3 if row else 8):
            for z in (F + 1, F + 2, F + 3):
                if x == 0 and z == F + 1 or x == 7 and z == F + 2:
                    continue
                k.set(X + x, f, z, 'spruce_planks')
            k.set(X + x, f + 1, F + 3, 'spruce_fence')
        k.set(X - 2, f + 1, F + 2, 'spruce_fence')
        if row:
            k.set(X + 2, f + 1, F + 2, 'spruce_fence')
        for x in (-2, 2):
            k.set(X + x, f - 1, F + 1, 'spruce_stairs[facing=north,half=top]').set(X + x, f - 1, F + 2, 'spruce_stairs[facing=north,half=top]') if row else None
        k.set(X + 2, f + 1, F + 1, LAMP) if row else k.set(X + 5, f + 1, F + 1, LAMP)
    k.set(X, top + 1, F + 1, 'air')


CHAIRS = ('oak', 'spruce', 'birch', 'dark_oak', 'cherry', 'acacia', 'mangrove', 'oak', 'spruce', 'birch', 'warped', 'dark_oak', 'oak', 'cherry', 'spruce', 'birch')


def bell_yard(k, X, S, F):
    """Those who rang, and what they brought."""
    y = S + 1
    # The mat and two steps to a door that was not ordered.
    k.fill(X - 4, S, F + 2, X + 4, S, F + 4, 'packed_mud').fill(X - 4, S, F + 1, X + 4, S, F + 1, SILL)
    # The queue goes away over the grass.
    at = []
    for i in range(16):
        t = i / 15
        at.append((X - 5 + 16 * math.sin(t * 4.2) * (0.35 + t), F + 5 + 19 * t))
    left = ('potted_red_tulip', None, 'black_carpet', None, 'potted_oxeye_daisy', 'cake', None, 'white_carpet', None, 'red_carpet', None, None, 'potted_cornflower', None, None, None)
    for i, (x, z) in enumerate(at):
        x, z = round(x), round(z)
        if not k.empty(x, y, z):
            continue
        k.set(x, y, z, CHAIRS[i] + '_stairs[facing=south]')
        if left[i]:
            if 'potted' in left[i] or left[i] == 'cake':
                k.soft(x + 1, y, z, 'spruce_planks').soft(x + 1, y + 1, z, left[i])
            else:
                k.soft(x + 1, y, z, left[i])
    for x, z, w, h, d, tint, band in ((X - 9, F + 9, 3, 2, 1, 'brown_wool', 'waxed_cut_copper'), (X + 4, F + 12, 2, 2, 1, 'red_terracotta', 'waxed_cut_copper'), (X + 12, F + 19, 3, 2, 2, 'green_wool', 'waxed_cut_copper')):
        k.fill(x, y, z, x + w - 1, y + h - 1, z + d - 1, tint).set(x + w // 2, y + h, z, 'black_carpet')
    k.note(X - 6, y, F + 5, 'The Bell Board', 'Ring once. They are on their way down.', 'I have been here since the ladder was shorter. It is no trouble. I brought flowers. They have come up.', facing='south')
    # Milk, for a house of this size.
    for x, z, full_ in ((X - 28, F + 6, True), (X - 23, F + 9, False)):
        P = s.space(x - 4, S + 1, z - 4, x + 4, S + 13, z + 4)
        b = s.lathe(P, (x, S + 0.6, z), (x, S + 11.4, z), [(0, 2.8), (0.55, 2.8), (0.72, 1.6), (0.92, 1.6), (1, 1.9)])
        s.put(k, P, b, lambda a, b_, e: 'red_terracotta' if b_ >= S + 11 else 'white_concrete' if full_ or b_ < S + 3 else 'white_stained_glass')
        if not full_:
            s.put(k, P, s.both(np.hypot(P[0] - x, P[2] - z) - 1.7, S + 2.5 - P[1], P[1] - S - 7), 'air')
    # Parcels that could not be delivered, and a way in between them.
    q = X + 28
    boxes = ((q, F + 7, 7, 6, 7), (q - 5, F + 13, 4, 4, 5), (q + 1, F + 15, 6, 5, 5), (q - 6, F + 19, 5, 3, 4), (q + 1, F + 8, 5, 4, 5, 6), (q + 1, F + 15, 3, 3, 3, 5))
    for i, b in enumerate(boxes):
        x, z, w, h, d = b[:5]
        o = b[5] if len(b) > 5 else 0
        for a in range(w):
            for e in range(d):
                for v in range(h):
                    rim = sum((a in (0, w - 1), e in (0, d - 1), v in (0, h - 1)))
                    string = a == w // 2 or e == d // 2
                    if rim:
                        k.set(x + a, y + o + v, z + e, 'red_wool' if string and i % 2 else 'white_wool' if string else 'packed_mud' if (a + e + v) % 5 else 'brown_terracotta')
    k.fill(q + 1, y + 1, F + 8, q + 5, y + 4, F + 12, 'air')
    k.fill(q, y, F + 10, q, y + 1, F + 10, 'air').fill(q + 1, y, F + 8, q + 5, y, F + 12, 'packed_mud').set(q, y - 1, F + 10, 'packed_mud')
    k.fill(q - 1, y, F + 10, q - 1, y + 2, F + 10, 'air')
    k.fill(q, y + 1, F + 10, q, y + 2, F + 10, 'air').set(q, y, F + 10, 'spruce_slab')
    k.loot(q + 5, y + 1, F + 11, 'west', 'doors_bell_board', 'barrel')
    k.set(q + 5, y + 1, F + 8, LAMP).set(q + 4, y + 1, F + 8, 'white_wool').set(q + 1, y + 1, F + 12, 'white_carpet').bed(q + 3, y + 1, F + 12, 'east', 'brown')
    # Washing between the balconies.
    for row in (1, 2, 4):
        f = storey(S, row)
        line = s.sag((X - 13, f + 3, F - 17), (X + 13, f + 3, F - 17), 1.6, 26)
        s.thread(k, line, 'iron_chain[axis=x]', soft=True)
        for i, tint in ((3, 'white'), (6, 'red'), (9, 'light_blue'), (15, 'yellow'), (19, 'white'), (22, 'green')):
            if (i + row) % 5:
                p = line[i]
                for j in range(1, 3 if i % 2 else 4):
                    k.soft(round(p[0]), round(p[1]) - j, round(p[2]), tint + '_wool')
        for x in (X - 13, X + 13):
            k.fill(x, f + 1, F - 17, x, f + 3, F - 17, 'spruce_fence').set(x, f, F - 17, 'spruce_planks').fill(x, f, F - 16, x, f, F - 15, 'spruce_planks')
    # Pipes down the back.
    for x in (X - 11, X + 11):
        k.fill(x, S + 1, F - 15, x, storey(S, 5), F - 15, 'waxed_oxidized_cut_copper')
    # The back garden.
    for x, z in ((X - 20, F - 24), (X - 12, F - 22), (X + 16, F - 23)):
        k.fill(x, S, z, x + 6, S, z + 2, 'coarse_dirt')
        for i in range(7):
            for j in range(3):
                if (i * 3 + j) % 4 == 0 and k.empty(x + i, y, z + j):
                    k.set(x + i, y, z + j, ('poppy', 'oxeye_daisy', 'cornflower', 'fern')[(i + j) % 4])
    k.path([(X, F - 14), (X + 1, F - 20), (X - 2, F - 30)], 3, {'coarse_dirt': 4, 'packed_mud': 3, TURF: 2}, S)
    k.path([(X, F + 5), (X + 1, F + 14), (X - 1, F + 29)], 3, {'coarse_dirt': 4, 'packed_mud': 3, TURF: 2}, S)
    k.yard(X, F - 8, 33, 3.4, None, 0.8)
    k.yard(X, F + 10, 24, 3.0, None, 2.4)
    k.yard(X + 27, F + 12, 12, 1.6, None, 1.2)
    for x, z in ((X - 25, F + 17), (X + 9, F + 26), (X - 8, F - 27)):
        k.lamp(x, y, z, 5, 'dark_oak_fence', None, LAMP, 'cc:sill_stone')


def draw(c):
    wardrobe(c)
    corridor(c)
    one_wall(c)
    threshold_hall(c)
    bell_board(c)
