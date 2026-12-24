"""The carver's drawer: whole shapes given by a rule, cloth, lamps on chains and the small things of a room. Used by the places of Cold Fire, Nursery, Negative, Last Reading,
the Seam and Almost Nothing. Every one takes the Craft first and blocks are written as craft.py writes them."""

import math
import random

import craft
from craft import BACK, DIRS, LEFT, RIGHT, whole  # noqa: F401
from places_kilnworld import Potter, capsule, finish, melt  # noqa: F401

craft.FULL.update({'snow_brick': 'snow_bricks', 'packed_ice_brick': 'packed_ice_bricks', 'polished_calcite_brick': 'polished_calcite_bricks', 'cinnabar_brick': 'cinnabar_bricks', 'sulfur_brick': 'sulfur_bricks',
                   'smooth_quartz': 'smooth_quartz'})
TAU = math.tau
SIX = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


def lerp(table, t):
    """The value at t of a table of (t, value) pairs, or of (t, value, value ...) rows, in smooth steps."""
    if t <= table[0][0]:
        got = table[0][1:]
    elif t >= table[-1][0]:
        got = table[-1][1:]
    else:
        for a, b in zip(table, table[1:]):
            if a[0] <= t <= b[0]:
                f = (t - a[0]) / (b[0] - a[0])
                f = f * f * (3 - 2 * f)
                got = [u + (v - u) * f for u, v in zip(a[1:], b[1:])]
                break
    return got[0] if len(got) == 1 else tuple(got)


def cells(box, inside):
    """Every cell of a box for which inside(x, y, z) holds. Corners may be fractions."""
    x0, y0, z0, x1, y1, z1 = (int(math.floor(v)) for v in box)
    return {(x, y, z) for x in range(x0, x1 + 1) for y in range(max(0, y0), y1 + 1) for z in range(z0, z1 + 1) if inside(x, y, z)}


def layers(body, n):
    """How deep each of the outer n courses of a body lies: a dict of cell to 1 (the skin), 2 and so on. What is under the ground counts as body, so a floor is not a skin."""
    out, left = {}, set(body)
    for depth in range(1, n + 1):
        rim = {p for p in left if any((p[0] + a, p[1] + b, p[2] + c) not in left and p[1] + b >= 0 for a, b, c in SIX)}
        for p in rim:
            out[p] = depth
        left -= rim
    return out


def carve(k, body, skins, fill='air', keep=None):
    """Lays a body down with a skin for each of its outer courses, the first outside. A skin is a block, a mix, a function of the place or None. fill goes inside, None leaves it. keep(x, y, z) false
    leaves a cell out."""
    deep = layers(body, len(skins))
    for p in sorted(body):
        if keep and not keep(*p):
            continue
        d = deep.get(p)
        what = skins[d - 1] if d else fill
        if callable(what):
            what = what(*p)
        if what is not None:
            k.set(*p, what)
    return deep


def hung(k, x, y, z, light='soul_lantern[hanging=true]', chain='iron_chain[axis=y]', most=24):
    """A lamp on a chain from whatever is over it. Without a ceiling it stays away."""
    x, z = round(x), round(z)
    top = next((j for j in range(y + 1, y + most) if not k.empty(x, j, z)), None)
    if top is None:
        return k
    k.fill(x, y + 1, z, x, top - 1, z, chain) if top > y + 1 else None
    return k.set(x, y, z, light)


def ice_lamp(k, x, y, z, chain='iron_chain[axis=y]'):
    """What gives a warm light here: a lump of glowing ice in a tin cradle, on a chain."""
    hung(k, x, y, z, 'ochre_froglight[axis=y]', chain)
    if k.get(x, y, z):
        for d, (dx, dz) in DIRS.items():
            k.soft(x + dx, y, z + dz, 'iron_trapdoor[facing=%s,half=bottom,open=true]' % d)
    return k


def lamps(k, y, *spots, **how):
    for x, z in spots:
        hung(k, x, y, z, **how)
    return k


def ribbon(k, points, wide, block, thick=1, turn=None):
    """A strip of cloth through some points, wide blocks across it (level, at a right angle to the way it runs). block may be a function of (how far along, how far across)."""
    legs = list(zip(points, points[1:]))
    gone = 0.0
    for a, b in legs:
        n = math.dist(a, b)
        d = [(b[i] - a[i]) / n for i in range(3)]
        flat = math.hypot(d[0], d[2]) or 1
        side = turn or (-d[2] / flat, 0, d[0] / flat)
        for i in range(int(n * 2) + 1):
            for j in range(int(wide * 2) + 1):
                v = -wide / 2 + j / 2
                p = [a[q] + d[q] * i / 2 + side[q] * v for q in range(3)]
                what = block(gone + i / 2, v) if callable(block) else block
                if what:
                    for t in range(thick):
                        k.set(p[0], p[1] - t, p[2], what)
        gone += n
    return k


def smooth(points, n=10):
    """A line through marks that bends softly, n points to a leg."""
    out = []
    ps = [points[0]] + list(points) + [points[-1]]
    for i in range(1, len(ps) - 2):
        p0, p1, p2, p3 = ps[i - 1:i + 3]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[q] + (p2[q] - p0[q]) * t + (2 * p0[q] - 5 * p1[q] + 4 * p2[q] - p3[q]) * t * t + (3 * p1[q] - p0[q] - 3 * p2[q] + p3[q]) * t ** 3) for q in range(3)))
    return out + [tuple(points[-1])]


def pipe(k, points, r, block, joint=None, every=0, hollow=False, soft=False):
    """A round pipe through marks: every cell within r of the line. joint(along) or every so many blocks a hoop a little wider."""
    legs = list(zip(points, points[1:]))
    gone = 0.0
    for a, b in legs:
        n = math.dist(a, b) or 1e-6
        d = [(b[i] - a[i]) / n for i in range(3)]
        big = r + 1.2
        for x in range(math.floor(min(a[0], b[0]) - big), math.ceil(max(a[0], b[0]) + big) + 1):
            for y in range(max(0, math.floor(min(a[1], b[1]) - big)), math.ceil(max(a[1], b[1]) + big) + 1):
                for z in range(math.floor(min(a[2], b[2]) - big), math.ceil(max(a[2], b[2]) + big) + 1):
                    ap = x - a[0], y - a[1], z - a[2]
                    t = max(0.0, min(n, sum(d[i] * ap[i] for i in range(3))))
                    off = math.sqrt(sum((ap[i] - d[i] * t) ** 2 for i in range(3)))
                    hoop = joint and every and (gone + t) % every < 1
                    if off <= r + (0.7 if hoop else 0):
                        what = joint if hoop and off > r - 0.6 else 'air' if hollow and off <= r - 0.95 else block
                        (k.soft if soft else k.set)(x, y, z, what)
        gone += n
    return k


def drift(k, cx, cz, r, h, block, seed=0, squash=1.0, y=1):
    """A bank of snow or ash with a soft edge that only fills what is empty."""
    rnd = random.Random('%s%s%s' % (seed, cx, cz))
    p = rnd.uniform(0, 6)
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            a = math.atan2(z - cz, x - cx)
            d = math.hypot(x - cx, (z - cz) / squash) / (r * (1 + 0.16 * math.sin(a * 3 + p) + 0.08 * math.sin(a * 7 + p * 2)))
            if d < 1:
                for j in range(round(h * (math.cos(d * math.pi) + 1) / 2)):
                    k.soft(x, y + j, z, block)
    return k


def yard(k, reach, block, y=0, edge=5):
    """Ground with a ragged rim: reach(x, z) is 0 in the middle and 1 at the rim."""
    return k.ground(block, lambda x, z: reach(x, z), edge, y)


def oval(cx, cz, a, b, e=2.0):
    return lambda x, z: ((abs(x - cx) / a) ** e + (abs(z - cz) / b) ** e) ** (1 / e)


def under(k, block, reach=1):
    """Ground under whatever stands at y 1 with nothing below it."""
    for (x, y, z), role in sorted(k.b.grid.items()):
        if y == 1 and role != 'air' and k.b.grid.get((x, 0, z)) in (None, 'air'):
            k.set(x, 0, z, block)
    return k


def spill(k, x0, z0, x1, z1, y, things, n, seed=0, on=None):
    """n things on the floor of a box, each only where there is a whole block under it and nothing on it."""
    rnd = random.Random('%s%s' % (k.b.name, seed))
    left, tries = n, n * 30
    while left > 0 and tries > 0:
        tries -= 1
        x, z = rnd.randint(min(x0, x1), max(x0, x1)), rnd.randint(min(z0, z1), max(z0, z1))
        floor = k.get(x, y - 1, z)
        if k.empty(x, y, z) and floor and whole(floor) and (not on or floor in on):
            k.set(x, y, z, rnd.choice(things))
            left -= 1
    return k


def rows(k, x, y, z, way, w, h, choose):
    """A front of shelves that runs to the right of somebody who looks out of it: choose(i, j) names what stands in each cell."""
    for i in range(w):
        dx, dz = k.way(way, 0, i)
        for j in range(h):
            what = choose(i, j)
            if what:
                k.set(x + dx, y + j, z + dz, what)
    return k


def dome_cells(cx, cy, cz, a, b, c):
    return lambda x, y, z: ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 + ((z - cz) / c) ** 2 <= 1


def stair_lane(k, x, y, z, way, n, width, stairs, under_=None, head=4, side=None):
    """flight() that gives back the craft, with a wall of side along both edges up to the step."""
    k.flight(x, y, z, way, n, width, stairs, under=under_, head=head)
    if side:
        for i in range(n):
            for w in (-1, width):
                dx, dz = k.way(way, i, w)
                k.soft(x + dx, y + i, z + dz, side)
    return k


def under_spiral(k, cx, cz, y0, block, r=2, high=3):
    """Fills what lies under the first steps of a winding stair, so nobody drops into a hole there."""
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            if (x, z) == (cx, cz) or math.hypot(x - cx, z - cz) > r + 0.35:
                continue
            low = next((y for y in range(y0, y0 + high + 1) if not k.empty(x, y, z)), None)
            if low is not None and low > y0:
                k.fill(x, y0, z, x, low - 1, z, block)
    return k


def big_chain(k, a, b, block='polished_deepslate', link=4, soft=False):
    """A chain of links as long as a man: they stand crossed, one after the other, along a line."""
    n = math.dist(a, b)
    d = [(b[i] - a[i]) / n for i in range(3)]
    for i in range(int(n * 2) + 1):
        t = i / 2
        p = [a[q] + d[q] * t for q in range(3)]
        turn = int(t // link) % 2
        for s in (-0.8, 0.8):
            u = t % link
            w = s * (0.0 if u < 0.6 or u > link - 0.6 else 1.0)
            (k.soft if soft else k.set)(p[0] + (w if turn else 0), p[1], p[2] + (0 if turn else w), block)
    return k


def dish(k, cx, y, cz, r, deep, block, rim=None, thick=1.0):
    """A pan: a shallow bowl whose rim lies at y and whose belly hangs deep below it."""
    big = (r * r + deep * deep) / (2 * deep)
    for x in range(math.floor(cx - r) - 1, math.ceil(cx + r) + 2):
        for z in range(math.floor(cz - r) - 1, math.ceil(cz + r) + 2):
            f = math.hypot(x - cx, z - cz)
            if f > r + 0.4:
                continue
            low = y - deep + big - math.sqrt(max(0.0, big * big - f * f))
            for j in range(math.floor(low), y + 1):
                if j < low + thick:
                    k.set(x, j, z, rim if rim and f > r - 0.9 else block)
                elif f <= r - 0.6:
                    k.set(x, j, z, 'air')
    return k


def tallies(k, x, y, z, way, count, block, rows=1, gap=2, high=3, per=5):
    """A count scratched on a wall that looks way: four strokes and one across, from left to right as a reader sees it, rows from the top down."""
    dx, dz = DIRS[RIGHT[BACK[way]]]
    u, row, col = 0, 0, 0
    for i in range(count):
        n = i % per
        if n < per - 1:
            for j in range(high):
                k.set(x + dx * (u + n * 2), y - row * (high + 2) - j, z + dz * (u + n * 2), block)
        else:
            for q in range(-1, (per - 1) * 2):
                j = round((high - 1) * (1 - (q + 1) / ((per - 1) * 2)))
                k.set(x + dx * (u + q), y - row * (high + 2) - (high - 1) + j, z + dz * (u + q), block)
            u, col = u + (per - 1) * 2 + gap, col + 1
            if rows > 1 and col % rows == 0:
                u, row = 0, row + 1
    return k


def snowed(k, box, much=0.6, seed=0, deep=4, skip=('stairs', 'glass', 'chain', 'bars', 'light', 'cinder')):
    """Snow on whatever lies open to the sky inside a box, thick here and swept there. much is how large a part of it is covered."""
    x0, y0, z0, x1, y1, z1 = box
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            top = next((y for y in range(k.size[1] - 1, y0 - 1, -1) if not k.empty(x, y, z)), None)
            if top is None or top > y1 or top + 1 >= k.size[1]:
                continue
            name = k.get(x, top, z)
            if not whole(name) or any(w in name for w in skip):
                continue
            n = 0.5 + 0.25 * math.sin(x * 0.61 + seed) * math.cos(z * 0.53 - seed) + 0.25 * math.sin((x + z) * 0.31 + seed * 2.3)
            if n < much:
                k.set(x, top + 1, z, 'snow[layers=%d]' % max(1, min(8, round(deep * (much - n) / much * 1.8))))
    return k
