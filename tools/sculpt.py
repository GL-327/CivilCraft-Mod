"""The sculptor's bench: round, leaning and melted shapes for the places_*.py of the copies far down the lines, where the kit in craft.py only knows walls and roofs.

    P = space(0, 0, 0, 40, 30, 40)                 every cell of a box, as three arrays
    hand = melt(egg(P, (20, 9, 20), (10, 5, 9)), limb(P, (12, 8, 14), (8, 22, 10), 3.4, 2.6), 2.5)
    put(k, P, hand, {'cc:cliffrock': 5, 'deepslate': 1})
    put(k, P, hand + 2, 'air')                     hollows it out with walls two thick

A shape is an array that says how far every cell is from the skin of something: under 0 is inside. Shapes are joined with join, melt, cut and both, moved by asking
for them in another frame (see turned) and only become blocks in put. Everything takes x, y, z in blocks and angles in degrees.
"""

import math

import numpy as np


def space(x0, y0, z0, x1, y1, z1):
    return np.meshgrid(np.arange(x0, x1 + 1, dtype=np.float32), np.arange(y0, y1 + 1, dtype=np.float32), np.arange(z0, z1 + 1, dtype=np.float32), indexing='ij')


def basis(yaw=0.0, pitch=0.0, roll=0.0):
    """Three unit vectors: ahead, up and to the right. yaw 0 looks east and 90 south, pitch lifts the nose, roll tips the top over to the right."""
    a, p, r = (math.radians(v) for v in (yaw, pitch, roll))
    ahead = np.array([math.cos(p) * math.cos(a), math.sin(p), math.cos(p) * math.sin(a)])
    right = np.array([-math.sin(a), 0.0, math.cos(a)])
    up = np.cross(right, ahead)
    return ahead, up * math.cos(r) + right * math.sin(r), right * math.cos(r) - up * math.sin(r)


def turned(P, origin, yaw=0.0, pitch=0.0, roll=0.0, scale=1.0):
    """The same cells in the frame of something that stands at origin and looks along yaw: how far ahead, how far up and how far to the right."""
    D = [P[i] - origin[i] for i in range(3)]
    return [sum(D[i] * float(v[i]) for i in range(3)) / scale for v in basis(yaw, pitch, roll)]


def out(origin, yaw, pitch, roll, at, scale=1.0):
    """Where a point of such a frame lies in the world."""
    f = basis(yaw, pitch, roll)
    return tuple(origin[i] + scale * sum(at[j] * float(f[j][i]) for j in range(3)) for i in range(3))


# shapes

def ball(P, c, r):
    return np.sqrt(sum((P[i] - c[i]) ** 2 for i in range(3))) - r


def egg(P, c, r):
    """A ball stretched to three radii. Near its skin the distance is about right."""
    q = [(P[i] - c[i]) / r[i] for i in range(3)]
    n = np.sqrt(sum(v * v for v in q))
    g = np.sqrt(sum((q[i] / r[i]) ** 2 for i in range(3))) + 1e-6
    return n * (n - 1.0) / g


def limb(P, a, b, ra, rb=None):
    """A round bar from a to b that goes from one thickness to another, with round ends."""
    rb = ra if rb is None else rb
    ab = [b[i] - a[i] for i in range(3)]
    n = sum(v * v for v in ab) or 1e-9
    t = np.clip(sum((P[i] - a[i]) * ab[i] for i in range(3)) / n, 0, 1)
    return np.sqrt(sum((P[i] - a[i] - ab[i] * t) ** 2 for i in range(3))) - (ra + (rb - ra) * t)


def bent(P, points, r0, r1=None, k=0.0):
    """A bar through several points. k over 0 melts its joints."""
    r1 = r0 if r1 is None else r1
    legs = [math.dist(a, b) for a, b in zip(points, points[1:])]
    long, gone, d = sum(legs) or 1.0, 0.0, None
    for (a, b), n in zip(zip(points, points[1:]), legs):
        e = limb(P, a, b, r0 + (r1 - r0) * gone / long, r0 + (r1 - r0) * (gone + n) / long)
        d = e if d is None else melt(d, e, k) if k else np.minimum(d, e)
        gone += n
    return d


def box(P, c, half, soft=0.0):
    """A block of three half sizes, its edges rounded by soft."""
    q = [np.abs(P[i] - c[i]) - (half[i] - soft) for i in range(3)]
    outside = np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q))
    return outside + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - soft


def drum(P, a, b, r0, r1=None):
    """A round bar from a to b with flat ends, or a cone when its two ends differ."""
    r1 = r0 if r1 is None else r1
    long = math.dist(a, b)
    d = [(b[i] - a[i]) / long for i in range(3)]
    t = sum((P[i] - a[i]) * d[i] for i in range(3))
    off = np.sqrt(np.maximum(sum((P[i] - a[i]) ** 2 for i in range(3)) - t * t, 0))
    lean = math.cos(math.atan2(abs(r1 - r0), long))
    return np.maximum((off - (r0 + (r1 - r0) * np.clip(t / long, 0, 1))) * lean, np.maximum(-t, t - long))


def lathe(P, a, b, rings, flat=True):
    """Something turned: rings is a list of (how far along from 0 to 1, radius) from a to b."""
    long = math.dist(a, b)
    d = [(b[i] - a[i]) / long for i in range(3)]
    t = sum((P[i] - a[i]) * d[i] for i in range(3))
    off = np.sqrt(np.maximum(sum((P[i] - a[i]) ** 2 for i in range(3)) - t * t, 0))
    r = np.interp(t / long, [u for u, _ in rings], [v for _, v in rings])
    return np.maximum(off - r, np.maximum(-t, t - long)) if flat else off - r


def hoop(P, c, n, R, r, r2=None):
    """A ring round a middle, n the way its axle points. r is how thick it is across and r2, when given, along the axle."""
    m = math.sqrt(sum(v * v for v in n))
    n = [v / m for v in n]
    D = [P[i] - c[i] for i in range(3)]
    t = sum(D[i] * n[i] for i in range(3))
    off = np.sqrt(np.maximum(sum(v * v for v in D) - t * t, 0)) - R
    if r2 is None:
        return np.sqrt(off * off + t * t) - r
    return np.maximum(np.abs(off) - r, np.abs(t) - r2)


def below(P, c, n):
    """Everything on the far side of a plane through c that looks along n."""
    m = math.sqrt(sum(v * v for v in n))
    return sum((P[i] - c[i]) * n[i] / m for i in range(3))


def noise(P, size=6.0, seed=0.0):
    """Soft bumps from about -1 to 1."""
    x, y, z = (v / size for v in P)
    s = seed * 1.7
    return (np.sin(x * 2.1 + 1.3 * np.sin(z * 1.7 + s) + s) + np.sin(y * 1.9 + 1.1 * np.sin(x * 1.3 - s) + 2 * s) + np.sin(z * 2.3 + 1.2 * np.sin(y * 1.5 + s) - s)) / 3


# joining

def join(*shapes):
    d = shapes[0]
    for e in shapes[1:]:
        d = np.minimum(d, e)
    return d


def both(*shapes):
    d = shapes[0]
    for e in shapes[1:]:
        d = np.maximum(d, e)
    return d


def cut(d, *holes):
    for e in holes:
        d = np.maximum(d, -e)
    return d


def melt(d, e, k=1.5):
    """Two shapes joined the way wet clay joins."""
    h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1)
    return e + (d - e) * h - k * h * (1 - h)


def carve(d, e, k=1.5):
    """A shape with another pressed into it."""
    return -melt(-d, e, k)


# blocks

def put(k, P, d, paint, soft=False, skin=None, keep=None):
    """Lays blocks where a shape is. paint is a block, a mix, or paint(x, y, z) that names one or None. skin limits it to that many blocks under the surface. soft leaves
    what stands already. keep is a second shape: only cells inside it are laid. Returns the cells."""
    inside = d <= 0
    if skin is not None:
        inside &= d > -skin
    if keep is not None:
        inside &= keep <= 0
    x0, y0, z0 = int(P[0][0, 0, 0]), int(P[1][0, 0, 0]), int(P[2][0, 0, 0])
    cells = [(int(a) + x0, int(b) + y0, int(c) + z0) for a, b, c in np.argwhere(inside)]
    lay = k.soft if soft else k.set
    if callable(paint):
        for x, y, z in cells:
            block = paint(x, y, z)
            if block:
                lay(x, y, z, block)
    else:
        for x, y, z in cells:
            lay(x, y, z, paint)
    return cells


def value(P, d, x, y, z):
    """What a shape says at one cell."""
    return float(d[int(x - P[0][0, 0, 0]), int(y - P[1][0, 0, 0]), int(z - P[2][0, 0, 0])])


# lines, ropes and rings

def spline(points, step=1.0, closed=False):
    """A soft line through points, as a list of points about step apart."""
    pts = [np.array(p, float) for p in points]
    n = len(pts)
    line = []
    for i in range(n if closed else n - 1):
        a, b = pts[i], pts[(i + 1) % n]
        before = pts[i - 1] if i or closed else a * 2 - b
        after = pts[(i + 2) % n] if closed or i + 2 < n else b * 2 - a
        m = max(1, int(math.dist(a, b) / step))
        for j in range(m):
            t = j / m
            line.append(tuple(0.5 * (2 * a + (b - before) * t + (2 * before - 5 * a + 4 * b - after) * t * t + (3 * a - before - 3 * b + after) * t ** 3)))
    line.append(tuple(pts[0] if closed else pts[-1]))
    return line


def along(P, points, up=None):
    """For every cell: how far it is from a line through points, how far along that line in blocks, and at which angle round it, in turns."""
    d0 = s0 = a0 = None
    gone, u = 0.0, None if up is None else np.array(up, float)
    for a, b in zip(points, points[1:]):
        v = np.array(b, float) - np.array(a, float)
        long = float(np.linalg.norm(v))
        if long < 1e-6:
            continue
        v /= long
        if u is None:
            u = np.cross(v, (0, 1, 0) if abs(v[1]) < 0.9 else (1, 0, 0))
        u = u - v * float(np.dot(u, v))
        u /= max(1e-9, float(np.linalg.norm(u)))
        w = np.cross(v, u)
        D = [P[i] - a[i] for i in range(3)]
        t = np.clip(sum(D[i] * float(v[i]) for i in range(3)), 0, long)
        q = [D[i] - float(v[i]) * t for i in range(3)]
        d = np.sqrt(sum(c * c for c in q))
        ang = np.arctan2(sum(q[i] * float(w[i]) for i in range(3)), sum(q[i] * float(u[i]) for i in range(3))) / math.tau
        if d0 is None:
            d0, s0, a0 = d, gone + t, ang
        else:
            m = d < d0
            d0, s0, a0 = np.where(m, d, d0), np.where(m, gone + t, s0), np.where(m, ang, a0)
        gone += long
    return d0, s0, a0


def span(points, r, size=None):
    """The cells round a line, r blocks to every side, kept inside a drawing of a size."""
    lo = [math.floor(min(p[i] for p in points) - r) for i in range(3)]
    hi = [math.ceil(max(p[i] for p in points) + r) for i in range(3)]
    lo[1] = max(0, lo[1])
    if size:
        lo, hi = [max(0, v) for v in lo], [min(size[i] - 1, v) for i, v in enumerate(hi)]
    return space(*lo, *hi)


def rope(k, points, r, light, dark, strands=3, lay=8.0, groove=0.35, soft=False):
    """A thick laid rope along points: strands that wind round each other, with the dark mix in the grooves between them."""
    P = span(points, r + 1, k.size)
    d, s, a = along(P, points)
    f = (a * strands + s / lay) % 1.0
    deep = np.abs(f - 0.5) * 2
    inside = d <= r - groove * (deep > 0.72)
    x0, y0, z0 = int(P[0][0, 0, 0]), int(P[1][0, 0, 0]), int(P[2][0, 0, 0])
    for i, j, m in np.argwhere(inside):
        (k.soft if soft else k.set)(int(i) + x0, int(j) + y0, int(m) + z0, dark if deep[i, j, m] > 0.62 else light)
    return k


def circle(cx, cz, r):
    """The cells of a ring one block wide that has no diagonal gaps, in order round it from the east by the south."""
    seen, line = set(), []
    n = int(r * 26) + 8
    last = None
    for i in range(n + 1):
        a = math.tau * i / n
        c = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
        if last and c != last and c[0] != last[0] and c[1] != last[1]:
            m = min(((last[0], c[1]), (c[0], last[1])), key=lambda q: abs(math.hypot(q[0] - cx, q[1] - cz) - r))
            if m not in seen:
                seen.add(m)
                line.append(m)
        if c not in seen:
            seen.add(c)
            line.append(c)
        last = c
    return line


def fence_round(k, cx, cz, r, y, rail, light=None, every=8, gaps=(), wide=0.05, post=None):
    """A rail round a deck. gaps are angles in turns from the east by the south where it is left open, wide to each side of them. Every so many cells stands a lamp."""
    for i, (x, z) in enumerate(circle(cx, cz, r)):
        a = math.atan2(z - cz, x - cx) / math.tau % 1.0
        if any(abs((a - g + 0.5) % 1.0 - 0.5) < wide for g in gaps):
            continue
        k.soft(x, y, z, post if post and i % every == 0 else rail)
        if light and i % every == 0:
            k.soft(x, y + 1, z, light)
    return k


def sag(a, b, deep, n=14):
    """The points of a rope that hangs between two others."""
    return [tuple(a[i] + (b[i] - a[i]) * t / n - (deep * 4 * (t / n) * (1 - t / n) if i == 1 else 0) for i in range(3)) for t in range(n + 1)]


def thread(k, points, block, soft=True):
    """A line one block thick through points without a gap at the corners."""
    last = None
    for a, b in zip(points, points[1:]):
        n = max(1, int(math.dist(a, b) * 3))
        for i in range(n + 1):
            c = tuple(round(a[j] + (b[j] - a[j]) * i / n) for j in range(3))
            if c == last:
                continue
            if last:
                x, y, z = last
                for axis in (1, 0, 2):
                    if c[axis] != last[axis] and sum(c[m] != (x, y, z)[m] for m in range(3)) > 1:
                        step = [x, y, z]
                        step[axis] = c[axis]
                        x, y, z = step
                        (k.soft if soft else k.set)(x, y, z, block)
            (k.soft if soft else k.set)(*c, block)
            last = c
    return k


def stair(k, x, y, z, way, n, width, stairs, side='stripped_spruce_wood', rail='spruce_fence', posts=None, every=4, foot=0, head=4):
    """An open timber stair: treads with their undersides showing, a string along each edge with a rail on it and, when posts is given, legs down to foot. Takes the same
    corner as Craft.flight and returns the first cell past the top."""
    back = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[way]
    for i in range(n):
        for w in range(-1 if side else 0, width + (1 if side else 0)):
            dx, dz = k.way(way, i, w)
            edge = w in (-1, width)
            for j in range(1, head + 1):
                if not edge and k.get(x + dx, y + i + j, z + dz) not in (None, 'air'):
                    k.set(x + dx, y + i + j, z + dz, 'air')
            if edge:
                k.set(x + dx, y + i, z + dz, side)
                if rail:
                    k.set(x + dx, y + i + 1, z + dz, rail)
                if i:
                    k.soft(x + dx, y + i - 1, z + dz, side)
                if posts and i % every == every - 1:
                    for yy in range(foot, y + i - 1):
                        k.soft(x + dx, yy, z + dz, posts)
            else:
                k.set(x + dx, y + i, z + dz, '%s[facing=%s]' % (stairs, way))
                if i:
                    k.soft(x + dx, y + i - 1, z + dz, '%s[facing=%s,half=top]' % (stairs, back))
    dx, dz = k.way(way, n, 0)
    return x + dx, y + n, z + dz


def bridge(k, a, b, sag=1.0, wide=2.0, slab='spruce_slab', rail='spruce_fence', clear=3):
    """A hanging bridge of half steps between two cells one stands on: a and b are (x, y, z) of the feet at its two ends, sag how much lower its middle hangs. Its rails leave the
    ends open."""
    long = math.hypot(b[0] - a[0], b[2] - a[2])
    ux, uz = (b[0] - a[0]) / long, (b[2] - a[2]) / long
    rails = []
    for x in range(math.floor(min(a[0], b[0]) - wide - 1), math.ceil(max(a[0], b[0]) + wide + 1) + 1):
        for z in range(math.floor(min(a[2], b[2]) - wide - 1), math.ceil(max(a[2], b[2]) + wide + 1) + 1):
            f, w = (x - a[0]) * ux + (z - a[2]) * uz, abs(-(x - a[0]) * uz + (z - a[2]) * ux)
            if not -0.5 <= f <= long + 0.5 or w > wide / 2 + 1.05:
                continue
            t = min(1.0, max(0.0, f / long))
            h = round((a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t)) * 2) / 2
            y = math.ceil(h) - 1
            if w <= wide / 2 + 0.05:
                for j in range(1, clear + 1):
                    if k.get(x, y + j, z) not in (None, 'air'):
                        k.set(x, y + j, z, 'air')
                k.set(x, y, z, '%s[type=%s]' % (slab, 'bottom' if h != int(h) else 'top'))
            elif rail:
                rails.append((x, y, z))
    for x, y, z in rails:
        if k.get(x, y, z) in (None, 'air') and k.get(x, y + 1, z) in (None, 'air'):
            k.set(x, y, z, '%s[type=top]' % slab).set(x, y + 1, z, rail)
    return k
