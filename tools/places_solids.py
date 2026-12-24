"""Shapes the mason's kit has no word for: dishes that lean, horns, pipes on a slant, round windows and wheels with rooms in them."""

import math

from craft import DIRS


def unit(v):
    n = math.sqrt(sum(q * q for q in v))
    return tuple(q / n for q in v)


def frame(n):
    """Two unit vectors across n. The first is level."""
    n = unit(n)
    u = unit((n[2], 0, -n[0])) if abs(n[1]) < 0.999 else (1, 0, 0)
    w = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    return n, u, w


def at(o, *parts):
    """o plus some (length, vector) pairs."""
    return tuple(o[i] + sum(s * v[i] for s, v in parts) for i in range(3))


def bowl(k, v, n, r, f, face, ribs=0, rib=None, deep=2.4, rings=()):
    """A dish whose middle is at v and that looks along n, with its focus f away. face(d, a) names the block d from the axis at angle a, or None for a hole.
    ribs of another block stand behind it, and hoops at the distances in rings."""
    n, u, w = frame(n)
    half = 0.5 * sum(abs(q) for q in n)
    reach = int(r + r * r / (4 * f)) + 4
    for x in range(int(v[0]) - reach, int(v[0]) + reach + 1):
        for y in range(int(v[1]) - reach, int(v[1]) + reach + 1):
            for z in range(int(v[2]) - reach, int(v[2]) + reach + 1):
                d = x - v[0], y - v[1], z - v[2]
                p, q = sum(d[i] * u[i] for i in range(3)), sum(d[i] * w[i] for i in range(3))
                far = math.hypot(p, q)
                if far > r + 0.4:
                    continue
                s = sum(d[i] * n[i] for i in range(3)) - far * far / (4 * f)
                a = math.atan2(q, p)
                if -half <= s < half:
                    block = face(far, a)
                    if block:
                        k.set(x, y, z, block)
                elif rib and -half - deep * (1 - 0.55 * far / r) <= s < -half:
                    t = a / math.tau * ribs
                    if abs(t - round(t)) * math.tau / ribs * far < 0.75 or any(abs(far - g) < 0.6 for g in rings):
                        k.soft(x, y, z, rib)
    return n, u, w


def tube(k, a, b, r, block, inside='air', r2=None, bell=1.0, skin=0.62, band=None, every=0):
    """A round pipe from a to b at any slant. r2 is its radius at b, and bell over 1 keeps the flare for the end. band is a hoop every so many blocks."""
    n = tuple(b[i] - a[i] for i in range(3))
    long = math.sqrt(sum(q * q for q in n))
    n = unit(n)
    r2 = r if r2 is None else r2
    big = max(r, r2) + 2
    lo = [int(min(a[i], b[i]) - big) for i in range(3)]
    hi = [int(max(a[i], b[i]) + big) + 1 for i in range(3)]
    for x in range(lo[0], hi[0] + 1):
        for y in range(max(0, lo[1]), hi[1] + 1):
            for z in range(lo[2], hi[2] + 1):
                d = x - a[0], y - a[1], z - a[2]
                t = sum(d[i] * n[i] for i in range(3))
                if t < -0.5 or t > long + 0.5:
                    continue
                far = math.sqrt(max(0, sum(q * q for q in d) - t * t))
                f = min(1, max(0, t / long))
                rr = r + (r2 - r) * f ** bell
                slope = abs(r2 - r) * bell * f ** max(0, bell - 1) / long
                thick = skin * math.sqrt(1 + slope * slope)
                if abs(far - rr) <= thick:
                    k.set(x, y, z, band if band and (every and round(t) % every == 0) else block)
                elif far < rr and inside:
                    k.set(x, y, z, inside)
    return k


def ring_cells(cx, cz, r):
    """The cells of a round wall with their angle, east 0 and south a quarter turn."""
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x - cx, z - cz)
            if r - 0.65 < d <= r + 0.35:
                yield x, z, math.atan2(z - cz, x - cx)


def ring_set(k, cx, y0, y1, cz, r, block, a0=None, a1=None, soft=False):
    """Part of a round wall between two angles in degrees, all of it without them."""
    for x, z, a in ring_cells(cx, cz, r):
        if a0 is not None and (math.degrees(a) - a0) % 360 > a1 - a0:
            continue
        for y in range(y0, y1 + 1):
            (k.soft if soft else k.set)(x, y, z, block)
    return k


def lights(k, cx, cz, r, y0, y1, n, glass, width=2.4, skip=(), sill=None, head=None):
    """n windows round a drum, the first to the east. Piers of drum() with the same count stand between them."""
    for x, z, a in ring_cells(cx, cz, r):
        i = round(a / math.tau * n) % n
        off = abs((a - math.tau * i / n + math.pi) % math.tau - math.pi) * r
        if off < width / 2 and i not in skip:
            k.fill(x, y0, z, x, y1, z, glass)
            if sill:
                ox, oz = round(cx + math.cos(a) * (r + 1)), round(cz + math.sin(a) * (r + 1))
                k.soft(ox, y0 - 1, oz, sill)
                k.soft(ox, y1 + 1, oz, head or sill)
    return k


def round_steps(k, cx, cz, r0, y, n, block, slab):
    """A round stair of whole courses that gets wider downwards, half a block a step. y is the ground people come from."""
    for i in range(n):
        half = n - 1 - i
        k.disc(cx, y + half // 2, cz, r0 + i, slab if half % 2 == 0 else block)
    return k


def side(facing):
    return DIRS[facing]
