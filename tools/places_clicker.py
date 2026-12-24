"""The places of The Clicker (F5). copy_f5.py calls draw(c).

One thought holds them together: this copy is one click short. The counter reads 9998, and everything that stands here was counted, pressed, wound or tried up to the last but one before somebody
took their thumb away. So every place is a thing a thumb works, as large as a church, and it has been waiting for one more click ever since: a pawl on the very tip of its tooth, a spring that is held by
three ropes of four, a button with the print of whoever pressed it last. What is worth having lies where the next click would come down.

The places are numbered on the ground: 2 the pawl house, 3 the spring works, 4 the reset shed, 7 the counter, 8 the press floor. The ring hole and the post still stand in their older drawing in
copy_f5.py. 1 is kept for the post, 5 and 6 are free, and the nine is the hole."""

import math

import numpy as np

import craft
from craft import BACK, DIRS, LEFT, RIGHT  # noqa: F401
from joinery import LETTERS
from places_deep import CHAIN, HANGING, Body, Deep, Pose, _inner, art, ball, bar, bent, box, join, last, lathe, meet, melt, outline, plate, pockets, ring, rod, sketch, string, waves, words  # noqa: F401

LETTERS.setdefault('-', '.. .. ## .. ..')
TAU = math.tau
FACE, PAINT, SHELL, GRIT = 'cc:clicker_drum_face', 'cc:clicker_numeral', 'cc:clicker_wheel_shell', 'cc:clicker_ratchet_grit'
BLACK, WHITE, RED = 'black_concrete', 'white_concrete', 'red_concrete'
STEEL, BRASS, DARK = 'iron_block', 'waxed_copper_block', 'polished_deepslate'
#: Polished metal by how far it looks up, from the underside to the top. The dark band in it is the horizon, which is what makes it look polished.
CHROME = ('polished_andesite', 'smooth_stone', 'light_gray_concrete', 'polished_deepslate', 'polished_andesite', 'smooth_stone', 'iron_block', 'white_concrete', 'iron_block')


# figures

def _arc(cx, cy, rx, ry, a0, a1, n=20):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


#: The figures of the drums as strokes, each one wide and one point six high round its middle.
STROKES = {
    '0': [_arc(0, 0, 0.36, 0.67, 0, 360, 36)],
    '1': [[(-0.22, 0.44), (0.06, 0.67), (0.06, -0.67)], [(-0.2, -0.67), (0.32, -0.67)]],
    '2': [_arc(0, 0.31, 0.36, 0.36, 165, -20) + [(-0.36, -0.67), (0.38, -0.67)]],
    '3': [_arc(-0.02, 0.33, 0.33, 0.34, 150, -90), _arc(-0.02, -0.31, 0.37, 0.36, 90, -150)],
    '4': [[(0.16, -0.67), (0.16, 0.67), (-0.4, -0.28), (0.4, -0.28)]],
    '5': [[(0.32, 0.67), (-0.28, 0.67), (-0.32, 0.05)] + _arc(-0.01, -0.26, 0.37, 0.41, 130, -150)],
    '6': [_arc(0, -0.27, 0.37, 0.40, 0, 360, 30), [(-0.37, -0.27), (-0.34, 0.12), (-0.2, 0.45), (0.12, 0.67)]],
    '7': [[(-0.36, 0.67), (0.37, 0.67), (0.12, 0.1), (-0.06, -0.67)]],
    '8': [_arc(0, 0.34, 0.30, 0.33, 0, 360, 28), _arc(0, -0.31, 0.37, 0.36, 0, 360, 30)],
    '9': [_arc(0, 0.27, 0.37, 0.40, 0, 360, 30), [(0.37, 0.27), (0.34, -0.12), (0.2, -0.45), (-0.12, -0.67)]],
}


def figure(ch, u, v, high, thick):
    """How far a place is outside a figure of the drums, high blocks tall and drawn thick blocks wide. u runs to the right from its middle and v up."""
    q = high / 1.6
    best = None
    for line in STROKES[ch]:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            ax, ay, bx, by = ax * q, ay * q, bx * q, by * q
            dx, dy = bx - ax, by - ay
            t = np.clip(((u - ax) * dx + (v - ay) * dy) / (dx * dx + dy * dy or 1e-9), 0, 1)
            d = np.hypot(u - ax - dx * t, v - ay - dy * t)
            best = d if best is None else np.minimum(best, d)
    return best - thick / 2


BARS = {'0': 'abcdef', '1': 'bc', '2': 'abdeg', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg', '6': 'acdefg', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}


def seven(ch, u, v, w, h, t):
    """The same in seven bars, the way the ground of this copy is printed. Says yes or no. w and h are half sizes to the outside of the bars and t how thick they are."""
    on = BARS[ch]
    left, right, top, mid, foot = u < -w + t, u >= w - t, v >= h - t, np.abs(v) < t / 2, v < -h + t
    got = np.zeros(np.broadcast(u, v).shape, bool)
    for name, part in (('a', top), ('g', mid), ('d', foot), ('f', left & (v > -t / 2)), ('e', left & (v < t / 2)), ('b', right & (v > -t / 2)), ('c', right & (v < t / 2))):
        if name in on:
            got = got | part
    return got & (np.abs(u) <= w) & (np.abs(v) <= h)


def ridge(u, v, pitch, core=0.0, high=30.0, wide=1.25):
    """Whether a place lies on a ridge of a thumb print: rings round its core that open towards the joint until they run straight across. u and v are measured from the middle of the print."""
    down = np.clip((core - v) / (high * 0.62), 0, 1)
    bend = np.sin(u * 0.21 + v * 0.13) * 0.35 + np.sin(v * 0.17 - u * 0.09) * 0.3
    far = np.hypot(u * wide * (1 - 0.94 * down ** 1.4), v - core + bend)
    turn = np.arctan2(v - core, u) / TAU * (1 - down)
    return (far / pitch + turn) % 1.0 < 0.5


# the ground

def dial(k, number=None, at=None, seed=0.0, keep=None, depth=5.0, reach=None):
    """The ground round a place: the black enamel of a drum with the brass coming through where it is worn, a rim that wanders and the number of the place printed on it for whoever comes from the south.
    at is the middle of the figure."""
    sx, _, sz = k.size
    for x in range(sx):
        for z in range(sz):
            if reach:
                e = (1 - reach(x, z)) * min(sx, sz) / 2
            else:
                ex, ez = min(x, sx - 1 - x), min(z, sz - 1 - z)
                e = min(ex, ez, depth * 2.4 - math.hypot(max(0, depth * 2.4 - ex), max(0, depth * 2.4 - ez)))
            e += 2.2 * math.sin(x * 0.29 + seed) * math.cos(z * 0.25 + seed * 1.7) + 1.2 * math.sin((x + z) * 0.47 + seed) - 1.6
            if e <= 0 or keep and not keep(x, z) or k.b.grid.get((x, 0, z)) is not None:
                continue
            if number is not None and bool(seven(number, x - at[0], at[1] - z, 6, 10, 3)):
                k.set(x, 0, z, PAINT)
                continue
            worn = waves(x, 0, z, 2.6) + 0.5 * waves(z, 3, x, 1.1)
            k.set(x, 0, z, SHELL if worn > 0.92 else GRIT if worn < -0.35 and e < 2.6 else FACE)
    return k


def shine(k, rule, tones, soft=False, light=(0, 1, 0), fill=None, blur=0.06, keep=None):
    """Lays a solid down and gives its skin a tone by how far each spot of it looks towards the light, so what is round looks round. tones run from the side that looks away to the side that looks at it.
    fill goes inside, without it the skin's darkest tone does. Returns the Body."""
    d = np.broadcast_to(rule(k.places), k.size).astype(float)
    m = d <= 0
    if keep is not None:
        m = m & keep
    rim = m & ~_inner(m)
    gx, gy, gz = np.gradient(d)
    n = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9
    s = (gx * light[0] + gy * light[1] + gz * light[2]) / n / math.sqrt(sum(v * v for v in light))
    grid = k.b.grid
    if fill is not False:
        k.write(m & ~rim, fill or tones[0], soft)
    roles = [k.r(t) for t in tones]
    for x, y, z in np.argwhere(rim).tolist():
        if soft and grid.get((x, y, z)) not in (None, 'air'):
            continue
        a = (s[x, y, z] + 1) / 2 + blur * (((x * 73 + y * 151 + z * 37) % 17) / 8.0 - 1)
        role = roles[min(len(tones) - 1, max(0, int(a * len(tones))))]
        grid[(x, y, z)] = role if isinstance(role, str) else k.pick(x, y, z, role)
    return Body(m)


def ribs(k, room, axis, every, first, block, deep=1):
    """Ribs along the inside of a hull: whatever of a room lies against its skin, every so many blocks along an axis. Called before the floors go in."""
    rim = room.m & ~_inner(room.m)
    if deep > 1:
        rim = room.m & ~room.deep(deep).m
    at = np.moveaxis(np.zeros(k.size, bool), axis, 0)
    at[first::every] = True
    k.write(rim & np.moveaxis(at, 0, axis), block)
    return k


def bathe(k, spots, level=13):
    """Light nobody can see in front of what has to be seen from far off. The sky of this copy only gives half of it."""
    for x, y, z in spots:
        if 0 <= x < k.size[0] and 0 < y < k.size[1] and 0 <= z < k.size[2] and k.empty(x, y, z):
            k.set(x, y, z, 'light[level=%d]' % level)
    return k


def front(k, x0, x1, y0, y1, z0, off=4, step=9, level=13, way=1):
    """The same before a whole front: off blocks before whatever stands furthest out towards way on z."""
    for x in range(x0, x1 + 1, step):
        for y in range(y0, y1 + 1, step):
            line = range(k.size[2] - 1, z0, -1) if way > 0 else range(0, z0)
            z = next((z for z in line if not k.empty(x, y, z)), None)
            if z is not None and 0 <= z + way * off < k.size[2] and k.empty(x, y, z + way * off):
                k.set(x, y, z + way * off, 'light[level=%d]' % level)
    return k


def lower(k, n):
    """Lets everything drawn so far n blocks into the ground."""
    b = k.b
    b.grid = {(x, y - n, z): role for (x, y, z), role in b.grid.items() if y >= n}
    for each in b.loots + b.notes + b.stands:
        each['pos'][1] -= n
    for zone in b.zones.values():
        zone['box'][1] -= n
        zone['box'][4] -= n
    return k


def porch(k, x, y, z, way, wide=2, high=3, deep=3, post='stripped_dark_oak_log[axis=y]', beam='dark_oak_planks', lamp=True, floor=None):
    """A doorway that can be seen from far off: two posts, a beam and a lamp, deep blocks out from the inside of a wall. x, z is the first block of the way in as somebody sees it who comes out, on the inner
    side of the wall, and y its foot."""
    for d in range(deep):
        for i in range(-1, wide + 1):
            dx, dz = k.way(way, d, i)
            if i in (-1, wide):
                k.fill(x + dx, y, z + dz, x + dx, y + high - 1, z + dz, post)
            else:
                k.air(x + dx, y, z + dz, x + dx, y + high - 1, z + dz)
                if floor:
                    k.set(x + dx, y - 1, z + dz, floor)
            k.set(x + dx, y + high, z + dz, beam)
    if lamp:
        for i in (-1, wide):
            dx, dz = k.way(way, deep, i)
            k.set(x + dx, y + high, z + dz, beam).set(x + dx, y + high - 1, z + dz, HANGING)
    return k


def cog(k, cx, cy, cz, r, axis, block, hub=DARK, teeth=None, deep=1, soft=False, holes=5):
    """A toothed wheel with round holes in it. axis is the way its axle runs."""
    n = teeth or max(8, int(r * 2.4))

    def rule(p):
        u, v, w = {'x': (p[2] - cz, p[1] - cy, p[0] - cx), 'z': (p[0] - cx, p[1] - cy, p[2] - cz), 'y': (p[0] - cx, p[2] - cz, p[1] - cy)}[axis]
        far, a = np.hypot(u, v), np.arctan2(v, u)
        out = np.maximum(far - r - 1.1 * (np.cos(a * n) > 0.1), np.abs(w) - deep + 0.5)
        for i in range(holes if r > 3.4 else 0):
            q = TAU * i / holes + 0.5
            out = np.maximum(out, r * 0.21 - np.hypot(u - math.cos(q) * r * 0.58, v - math.sin(q) * r * 0.58))
        return out
    k.lay(rule, block, soft=soft)
    k.lay(lambda p: bar(p, *(((cx - deep - 0.5, cy, cz), (cx + deep + 0.5, cy, cz)) if axis == 'x' else ((cx, cy, cz - deep - 0.5), (cx, cy, cz + deep + 0.5)) if axis == 'z' else ((cx, cy - deep - 0.5, cz), (cx, cy + deep + 0.5, cz))), max(0.9, r * 0.2)), hub, soft=soft)
    return k


def zigzag(k, x, z, n, y0, flights, stairs, plank, post, rail='spruce_fence', first='north'):
    """A stair tower of timber: flights of n steps that go to and fro along z in two lanes two blocks wide, x to x + 3, with a landing at each end. It takes n + 4 blocks of z from z on. Returns the height
    somebody stands at when they are up, on the landing the last flight ends at."""
    y = y0
    for i in range(flights):
        north = (i % 2 == 0) == (first == 'north')
        if north:
            k.flight(x, y, z + n + 1, 'north', n, 2, stairs)
            k.fill(x, y + n - 1, z, x + 3, y + n - 1, z + 1, plank)
        else:
            k.flight(x + 3, y, z + 2, 'south', n, 2, stairs)
            k.fill(x, y + n - 1, z + n + 2, x + 3, y + n - 1, z + n + 3, plank)
        y += n
    top = y - 1
    for a in (x - 1, x + 4):
        for e in (z - 1, z + n // 2 + 1, z + n + 4):
            k.fill(a, 1, e, a, top + 3, e, post)
        for h in range(y0 + n - 1, y + 1, n):
            k.fill(a, h, z - 1, a, h, z + n + 4, post.replace('axis=y', 'axis=z'))
            for e in range(z, z + n + 4):
                if rail and h < y and k.empty(a, h + 1, e):
                    k.set(a, h + 1, e, rail)
    for e in (z - 1, z + n + 4):
        for h in range(y0 + n - 1, y + 1, n):
            k.fill(x - 1, h, e, x + 4, h, e, post.replace('axis=y', 'axis=x'))
            for a in range(x, x + 4):
                if rail and h < y and k.empty(a, h + 1, e):
                    k.set(a, h + 1, e, rail)
        # a brace from corner to corner on the two narrow sides
        for h in range(y0 + n - 1, y - n + 1, n):
            for i in range(n):
                k.soft(x - 1 + round(i * 5 / n), h + i, e, 'spruce_fence')
    return y


# the subject: the counter


def the_counter(c):
    W, H, D = 98, 105, 76
    b = c.build('clicker_the_counter', (W, H, D), 'the one hand tally counter everything here was made from, as high as a church and standing on its finger ring. Its window says 9998 and the button is down as far as it goes. '
                'One gets up inside the ring, through the four wheels from the last to the first and out into the window. The nine that comes next is on its wheel already, under the eight, where nobody can see it from outside')
    k = Deep(b)
    cx, cy, cz, R, T = 45, 52, 27, 33, 14
    ay, inn = cy, R - 2
    plank = {'spruce_planks': 6, 'stripped_spruce_wood[axis=x]': 1}

    def case(p, r=R, t=T, e=6.0):
        a, d = np.hypot(p[0] - cx, p[1] - cy) - (r - e), np.abs(p[2] - cz) - (t - e)
        return np.hypot(np.maximum(a, 0), np.maximum(d, 0)) + np.minimum(np.maximum(a, d), 0) - e

    def finger(p, r=4.1, t=6.4):
        return (np.sqrt(((np.hypot(p[0] - cx, p[1] - 9) - 12) / r) ** 2 + ((p[2] - cz) / t) ** 2) - 1) * r
    # the finger ring, the case, the collar, the button and the knob that turns it back
    shine(k, finger, CHROME, blur=0.02)
    whole_ = shine(k, case, CHROME, blur=0.02)
    shine(k, lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(80, 11.4), (88, 11.0), (90, 10.6), (91, 10.4)]), CHROME, blur=0.02)
    shine(k, lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(90, 8.2), (99, 8.2), (100, 7.7), (101, 6.6)]), ('red_nether_bricks', RED, RED, 'red_wool', 'polished_cinnabar'), blur=0.02)
    for y in (84, 86):
        k.lay(lambda p, y=y: ring((p[0] - cx, p[1] - y, p[2] - cz), 11.2, 0.75), DARK)
    shine(k, lambda p: bar(p, (74, cy, cz), (80, cy, cz), 5.4), CHROME, blur=0.02)
    shine(k, lambda p: np.maximum(np.hypot(p[1] - cy, p[2] - cz) - 7.4 - 0.8 * (np.cos(np.arctan2(p[1] - cy, p[2] - cz) * 13) > 0), np.abs(p[0] - 86) - 6.6), CHROME, blur=0.02)
    k.lay(lambda p: np.maximum(np.hypot(p[1] - cy, p[2] - cz) - 6.2, np.abs(p[0] - 92.6) - 1), BRASS)
    # the face: a bezel, a groove and brushed steel, and behind the same with a cover on four screws
    plate_ = words('E-5', DARK, 2)

    def look(x, y, z, way):
        r = math.hypot(x - cx, y - cy)
        if abs(z - cz) < T - 3 or r > R - 1.6:
            return None
        if r > 28.6:
            return WHITE if y > cy + 6 else STEEL
        if r > 27.2:
            return DARK
        if way == 'north':
            for sx in (-1, 1):
                for sy in (-1, 1):
                    a, e = x - cx - sx * 15.5, y - cy - sy * 15.5
                    if math.hypot(a, e) < 3.8:
                        return DARK if abs(a * sx - e * 0.6) < 1.1 else 'smooth_stone'
            if 20.4 < r < 21.8:
                return 'polished_andesite'
        elif plate_(x - cx + 0.5, y - cy + 24):
            return DARK
        return 'polished_diorite' if int(r * 1.1) % 4 == 3 else STEEL
    for way in ('south', 'north'):
        k.paint(whole_, way, lambda x, y, z, way=way: look(x, y, z, way))
    room = k.body(lambda p: case(p, inn, T - 2, 5.0))
    k.cut(room)
    ribs(k, room, 0, 9, 9, 'polished_andesite')
    # the floors: the works under the wheels, the loft over them and a landing in the neck of the ring
    works, loft = 31, 64
    for y in (works, loft):
        k.write(room.m & (np.abs(k.places[1] - y) < 0.5), plank)
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[0] - cx) - 8, np.abs(p[2] - cz) - 5), np.abs(p[1] - 21.5) - 2.6), SHELL)
    k.cut(lambda p: np.maximum(np.maximum(np.abs(p[0] - cx) - 7, np.abs(p[2] - cz) - 4), np.abs(p[1] - 25.2) - 5.4))
    # the four wheels, each with the figure in the window, the one before and the one to come
    said, nxt = '9998', '0009'
    drums = []
    for i in range(4):
        x0 = cx - 21 + i * 11
        mid = x0 + 4.5

        def paint(x, y, z, mid=mid, i=i):
            a = math.atan2(y - ay, z - cz)
            if math.hypot(y - ay, z - cz) < 9.7:
                return SHELL
            for ch, at in ((said[i], 0.0), (nxt[i], -1.5), (str((int(said[i]) + 9) % 10), 1.5)):
                if figure(ch, x - mid, (a - at) * 11, 13.6, 2.7) <= 0:
                    return PAINT
            return FACE
        drums.append(k.lay(lambda p, mid=mid: np.maximum(np.hypot(p[1] - ay, p[2] - cz) - 11.2, np.abs(p[0] - mid) - 5), paint))
        hollow = lambda p, mid=mid: np.maximum(np.hypot(p[1] - ay, p[2] - cz) - 9.4, np.abs(p[0] - mid) - 4)
        k.cut(hollow)
        k.write(k.body(lambda p: np.maximum(hollow(p), np.abs(p[1] - 43.6) - 0.9)).m, 'polished_andesite')
        # the loops of the figures are dark glass: that is what one looks out of
        for x in range(x0, x0 + 10):
            for y in range(ay - 9, ay + 10):
                u, v = x - mid, y - ay
                if any((u / p) ** 2 + ((v - e) / q) ** 2 <= 1 for e, p, q in (((2.3, 2.1, 2.2),) if said[i] == '9' else ((2.9, 1.7, 1.8), (-2.6, 2.1, 1.9)))):
                    for z in range(cz + 8, cz + 13):
                        if drums[i].has(x, y, z):
                            k.set(x, y, z, 'black_stained_glass' if math.hypot(y - ay, z - cz) > 10.2 else 'air')
    k.lay(lambda p: bar(p, (17, ay, cz), (72, ay, cz), 1.5), STEEL, soft=True)
    # the window. There is no glass in it any more
    pane = lambda p, m=0.0: box((p[0] - cx, p[1] - ay, p[2] - cz - T + 1), 22.5 + m, 9.6 + m, 3.4, 1.6)
    k.write(k.body(lambda p: np.maximum(np.maximum(pane(p, 1.9), -pane(p, 0.0)), cz + T - 2.4 - p[2])).m, BLACK)
    k.write(k.body(lambda p: np.maximum(np.maximum(pane(p, 1.9), -pane(p, 0.9)), np.abs(p[2] - cz - T - 0.6) - 0.6)).m, DARK)
    k.cut(lambda p: np.maximum(pane(p), cz + 11.4 - p[2]))
    for i in range(1, 4):
        x = cx - 22 + i * 11
        k.fill(x, ay - 9, cz + 12, x, ay + 9, cz + 12, 'polished_andesite')
        k.write(room.m & k.body(lambda p, x=x: np.maximum(np.maximum(np.abs(p[0] - x) - 0.4, np.hypot(p[1] - ay, p[2] - cz) - 11.2), 0 * p[0])).m, 'polished_andesite')
    # what lies in the window can only be got at from the loft: a wall behind it on both sides, a sill along the foot of the wheels and a cell under the last of them
    X, Y, Z = k.places
    k.write(room.m & (np.abs(Z - 34) < 0.5) & (Y > 41.5) & (Y < loft) & (np.abs(X - cx) > 21.6), SHELL)
    k.write(room.m & (np.abs(Y - 42) < 0.5) & (Z > 31.6), SHELL)
    k.write(room.m & (np.abs(Y - 44) < 0.5) & (np.abs(X - cx) > 21.6) & (Z < 34), 'polished_andesite')
    k.write(room.m & (Y < works) & ~np.broadcast_to((np.abs(X - cx) < 7.5) & (np.abs(Z - cz) < 4.5) & (Y > 19.5), k.size), SHELL)
    cell = (X > 55.5) & (X < 67.5) & (Z > 26.5) & (Z < 40) & (Y > 35.5) & (Y < 42.5)
    for x, y, z in np.argwhere(np.broadcast_to(cell & room.m, k.size)).tolist():
        rim = x in (56, 67) or y == 36 or z == 27 or not room.has(x, y, z + 1)
        if not drums[3].has(x, y, z):
            k.set(x, y, z, SHELL if rim else 'air')
    k.air(57, 42, 36, 58, 42, 38)
    k.rungs(57, 35, 37, 42, 'south', SHELL).air(57, 43, 35, 57, 44, 35)
    # up: a door in the front of the ring, a ladder in its left leg, a winding stair in the neck
    k.cut(lambda p: meet(finger(p, 2.7, 4.8), p[0] - 40, p[1] - 19.4, 3.6 - p[1]))
    porch(k, 34, 4, cz + 3, 'south', deep=6)
    k.rungs(36, cz, 4, 19, 'west', SHELL).air(36, 20, cz, 37, 22, cz)
    k.spiral(47, cz, 20, works, 'spruce_slab', 'stripped_spruce_log[axis=y]')
    k.set(41, 25, cz, HANGING).set(33, 4, cz - 3, 'lantern')
    # the works: gears that hang under the wheels, a desk and what two people need who stay near it
    for x, y, r, block in ((28, 38, 4.6, BRASS), (37, 36, 3.4, 'waxed_weathered_copper'), (45, 38, 4.8, BRASS)):
        cog(k, x, y, 16, r, 'z', block)
    for x in (32, 43, 54):
        # the fork that hands the ten on from one wheel to the next
        k.fill(x, works + 1, 27, x, 40, 27, STEEL).fill(x - 1, 40, 26, x + 2, 40, 28, STEEL).fill(x - 1, works + 1, 26, x + 1, works + 1, 28, DARK)
    k.flight(57, works + 1, 15, 'east', 13, 2, 'spruce_stairs')
    k.desk(31, works + 1, 38, 'north', 4, 'dark_oak', ('white_candle[candles=3,lit=true]', 'air', 'flower_pot', 'air'))
    k.shelves(23, works + 1, 22, 'east', 1, 3).shelves(23, works + 1, 24, 'east', 4, 3)
    k.bed(39, works + 1, 37, 'east', 'red').bed(43, works + 1, 37, 'east', 'light_gray').set(42, works + 1, 37, 'barrel[facing=up]').set(42, works + 2, 37, 'white_candle[candles=2,lit=true]')
    k.stove(50, works + 1, 16, 'south', 5).set(49, works + 1, 16, 'barrel[facing=up]').set(52, works + 1, 16, 'crafting_table').set(53, works + 1, 16, 'barrel[facing=south]')
    for i, what in enumerate(('smithing_table', 'grindstone[face=floor,facing=south]', 'smithing_table', 'stonecutter[facing=south]', 'anvil[facing=east]', 'barrel[facing=up]')):
        k.set(30 + i * 2, works + 1, 17, what)
    k.crates(61, works + 1, 34, 8).crates(62, works + 1, 29, 5).fill(25, works + 1, 34, 27, works + 1, 34, 'waxed_copper_block').fill(25, works + 2, 34, 26, works + 2, 34, 'waxed_copper_block')
    k.table(37, works + 1, 22, 3, 2, 'spruce', (None, 'cake', 'flower_pot'), 'spruce_stairs')
    k.note(36, works + 1, 38, 'Works', 'Four wheels. The last one does the work and the others are asked now and then.', 'There is room for five figures on a wheel of this size. We have counted them. Nobody knows where the other five are kept.', facing='north')
    k.loot(24, works + 1, 28, 'east', kind='barrel')
    for x, z in ((30, 27), (45, 30), (61, 20)):
        k.set(x, works + 7, z, HANGING)
    # the last wheel first: in from the right and through all four
    k.air(66, 45, cz - 1, 67, 46, cz)
    for i in range(3):
        k.air(cx - 12 + i * 11, 45, cz - 1, cx - 10 + i * 11, 46, cz)
    k.air(23, 45, cz - 1, 24, 46, cz)
    # units: the watch, a chair at the eight
    k.chair(61, 45, 30, 'south', 'dark_oak_stairs').set(63, 45, 30, 'barrel[facing=up]').set(63, 46, 30, 'white_candle[candles=2,lit=true]').set(58, 45, 30, 'barrel[facing=up]')
    # tens: a table for four with three cups on it
    k.table(49, 45, 24, 3, 1, 'spruce', (None,)).set(49, 46, 24, 'flower_pot').set(50, 46, 24, 'flower_pot').set(51, 46, 24, 'flower_pot')
    for x in (49, 50, 51):
        k.chair(x, 45, 23, 'south')
    # hundreds: beds
    k.bed(36, 45, 23, 'east', 'white').bed(41, 45, 23, 'east', 'gray').bed(36, 45, 30, 'east', 'red').set(40, 45, 30, 'barrel[facing=up]').set(40, 46, 30, 'lantern')
    # thousands: what was written down, all of it the same
    k.shelves(25, 45, 23, 'south', 4, 3, 0.1).shelves(30, 45, 23, 'south', 3, 2, 0.2).set(32, 45, 30, 'lectern[facing=north]')
    for i in range(4):
        k.set(cx - 17 + i * 11 + (i == 3), 50, cz, HANGING)
    # the knob
    k.cut(lambda p: np.maximum(np.maximum(np.hypot(p[1] - cy, p[2] - cz) - 5.6, np.abs(p[0] - 85) - 5.6), 48.5 - p[1]))
    k.flight(72, 45, cz - 1, 'east', 4, 2, 'spruce_stairs').air(75, 49, cz - 1, 80, 51, cz).fill(75, 48, cz - 1, 79, 48, cz, 'spruce_planks')
    k.fill(80, 48, cz - 3, 90, 48, cz + 3, 'spruce_planks').bed(87, 49, cz + 2, 'east', 'red').set(86, 49, cz + 2, 'barrel[facing=up]').set(86, 50, cz + 2, 'lantern')
    k.note(89, 49, cz - 2, 'Knob', 'Turn it and everything goes back to nought. One of us sleeps in it, so that nobody does.', 'It was turned a hand while he was in it. He says he slept very well and asks what day it is.', facing='west')
    # the other end: two flights up to the loft
    k.flight(22, 45, 31, 'north', 16, 2, 'spruce_stairs').fill(20, 60, 15, 23, 60, 15, 'spruce_planks').air(20, 61, 15, 23, 64, 15)
    k.flight(21, 61, 16, 'south', 4, 2, 'spruce_stairs').fill(20, 60, 16, 21, 60, 17, 'spruce_planks')
    k.set(18, 50, 20, HANGING)
    # the loft: the button comes down through the roof of it in a coil as thick as a man
    coil = [(cx + 7 * math.cos(t * 0.35), 66 + t * 0.29, cz + 7 * math.sin(t * 0.35)) for t in range(58)]
    k.lay(lambda p: string(p, coil, 1.3), 'waxed_exposed_copper')
    k.lay(lambda p: bar(p, (cx, 65, cz), (cx, 91, cz), 4.2), STEEL)
    for y in range(66, 82, 2):
        k.paint(k.body(lambda p, y=y: np.maximum(bar(p, (cx, 65, cz), (cx, 91, cz), 4.2), np.abs(p[1] - y) - 0.4)), 'south', lambda x, yy, z, y=y: RED if y == 72 else DARK if abs(x - cx) < 2 or y % 4 == 0 else None)
    k.lay(lambda p: bar(p, (cx, 65, cz), (cx, 66, cz), 5.6), DARK)
    k.cut(lambda p: np.maximum(np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 8.6, 4.4 - np.hypot(p[0] - cx, p[2] - cz)), np.abs(p[1] - 85) - 4.6))
    k.rungs(cx, 18, 65, 91, 'south', 'stripped_spruce_log[axis=y]')
    k.air(cx, 92, 18, cx, 94, 18)
    k.rungs(cx, 18, 92, 100, 'north', RED)
    k.note(cx + 9, 65, cz + 6, 'Button Watch', 'It is down. It was down when we came. We put a red line on it to see whether it goes any further.', 'The line has not moved. We have started to lean on the rail and look at it for whole afternoons.', facing='north')
    for x, w in ((56, 'east'), (60, 'east')):
        k.bed(x, 65, 20, w, 'gray' if x == 56 else 'white').bed(x, 65, 23, w, 'white' if x == 56 else 'gray')
    # a rail round it to lean on and a cloth before the beds
    for x in range(cx - 11, cx + 12):
        for z in range(cz - 11, cz + 12):
            if 9.6 < math.hypot(x - cx, z - cz) <= 10.6 and k.empty(x, 65, z) and not (abs(z - cz) < 2 or abs(x - cx) < 2):
                k.set(x, 65, z, 'polished_blackstone_wall' if (x + z) % 4 == 0 else 'iron_bars')
    for x in range(55, 66):
        k.fill(x, 65, 26, x, 67, 26, 'light_gray_wool') if x % 6 != 1 else None
    k.table(27, 65, 31, 4, 2, 'spruce', ('white_candle[candles=3,lit=true]', None, 'flower_pot'), 'spruce_stairs').shelves(24, 65, 17, 'south', 5, 3, 0.2)
    k.set(59, 65, 20, 'barrel[facing=up]').set(59, 66, 20, 'lantern').crates(30, 65, 17, 7).loot(34, 65, 17, 'south')
    k.bench(cx - 4, 65, cz + 10, 'north', 6).set(cx + 3, 65, cz + 10, 'barrel[facing=up]').set(cx + 3, 66, cz + 10, 'white_candle[candles=3,lit=true]')
    for x, z in ((27, 27), (63, 27), (cx, 37)):
        k.set(x, 75 if x == cx else 70, z, HANGING)
    # down from there into the window, along the sill in front of all four figures and to the one that comes next
    k.air(20, 64, 35, 21, 64, 36)
    k.rungs(21, 35, 43, 64, 'south', SHELL)
    for x in (22, 23):
        k.air(x, 43, 35, x, 46, 39)
    k.loot(65, 37, 33, 'west').set(65, 37, 34, 'lantern')
    k.note(62, 37, 38, 'Next', 'It is painted already. It has been under the eight the whole time and the paint is dry.', 'We always thought there had to be a click first.', facing='north')
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 8, cz + 9):
            if k.block(x, 101, z) and k.empty(x, 102, z) and bool(ridge(float(x - cx), float(cz - z), 2.0, 1.0, 9.0, 1.1)):
                k.set(x, 101, z, 'pink_terracotta')
    # light in front of the figures, which are the reason to come here
    bathe(k, [(cx - 16 + i * 11 + dx, y, cz + 13) for i in range(4) for dx in (-2, 3) for y in (ay - 6, ay, ay + 6)], 14)
    # outside: what holds it up, a desk with a reading of its own and the number of the place
    lower(k, 3)
    for sx in (-1, 1):
        for z0, z1 in ((8, 18), (46, 36)):
            k.lay(lambda p, sx=sx, z0=z0, z1=z1: rod(p, (cx + sx * 33, 1, z0), (cx + sx * 24, 30, z1), 1.25), 'stripped_spruce_wood[axis=y]', soft=True)
            k.fill(cx + sx * 33 - 2, 1, z0 - 2, cx + sx * 33 + 2, 1, z0 + 2, 'spruce_planks')
        k.lay(lambda p, sx=sx: rod(p, (cx + sx * 31, 8, 10), (cx + sx * 31, 8, 44), 0.9), 'stripped_spruce_wood[axis=z]', soft=True)
    k.desk(24, 1, 52, 'north', 4, 'dark_oak', ('white_candle[candles=2,lit=true]', 'air', 'air', 'flower_pot')).note(cx, 1, 52, 'Subject Record',
        'Copy F-5. Subject: one hand tally counter, E-5. Reading 9998. The button had been pressed 9998 times when it was caught and has not been let up since.',
        'The thumb belongs to nobody we have found. It was already pressing. We have written it down as the nearest thing.',
        'The reading in the window is the real one. The one on our desk is not. We have stopped comparing them.', facing='south')
    for x, z in ((38, 48), (52, 48), (21, 54)):
        k.lamp(x, 1, z, 4, 'dark_oak_fence', foot='polished_blackstone_wall')
    for i, x in enumerate(range(26, 41, 3)):
        k.chair(x, 1, 62, 'north') if i != 3 else k.set(x, 1, 62, 'red_carpet')
    k.zone('subject', cx - 2, 1, 46, cx + 2, 4, 48)
    dial(k, '7', (66, 60), 0.7)
    front(k, cx - 24, cx + 24, 19, 37, cz, off=5, step=12, level=12)
    b = last(k, want=9, level=13)
    pockets(k, SHELL)
    return b


# the pawl house


def pawl_house(c):
    W, H, D = 108, 98, 62
    b = c.build('clicker_pawl_house', (W, H, D), 'a ratchet wheel as high as a church and the pawl that lets it turn one way only, with the house of the people who look after it on its back. It stands on the very tip of a tooth. '
                'The wheel goes one way and so does everybody on it: a step up is a step up, and at the end of each tooth there is a drop. The gap the pawl is about to fall into has a chest in it')
    k = Deep(b)
    wx, wy, cz, Rr, high, half = 39, 26, 22, 32, 4.0, 7
    pitch, crest = TAU / 16, math.radians(14)
    brass, bright, copper = {'polished_sulfur': 9, 'sulfur_bricks': 1}, 'gold_block', 'waxed_cut_copper'

    def polar(p):
        return np.hypot(p[0] - wx, p[1] - wy), np.arctan2(p[0] - wx, p[1] - wy)

    def teeth(p):
        r, a = polar(p)
        return r - Rr - high * (((a - crest) / pitch) % 1.0)

    def spoked(p):
        r, a = polar(p)
        out = r - 24
        for i in range(6):
            q = math.radians(30 + i * 60)
            out = np.maximum(out, 6.0 - np.hypot(p[0] - wx - 18.6 * math.sin(q), p[1] - wy - 18.6 * math.cos(q)))
        return out

    # the wheel: a rim with sixteen teeth, a web with six holes in it and a hub
    def skin(x, y, z):
        r, a = math.hypot(x - wx, y - wy), math.atan2(x - wx, y - wy)
        side = abs(z - cz) > half - 1
        if r > Rr - 1.4:
            return copper if side else {'waxed_cut_copper': 3, 'waxed_copper_block': 1}
        if side and (r > Rr - 2.6 or 22.4 < r < 24):
            return bright
        return brass
    rim = k.lay(lambda p: np.maximum(np.maximum(teeth(p), 22.5 - polar(p)[0]), np.abs(p[2] - cz) - half), skin)
    web = k.lay(lambda p: np.maximum(spoked(p), np.abs(p[2] - cz) - half + 2), brass, soft=True)
    for i in range(6):
        q = math.radians(30 + i * 60)
        k.lay(lambda p, q=q: np.maximum(np.maximum(np.abs(np.hypot(p[0] - wx - 18.6 * math.sin(q), p[1] - wy - 18.6 * math.cos(q)) - 6.5) - 0.6, polar(p)[0] - 24.4), np.abs(p[2] - cz) - half + 1), bright)
    hub = k.lay(lambda p: np.maximum(polar(p)[0] - 9.6, np.abs(p[2] - cz) - half - 1), lambda x, y, z: DARK if math.hypot(x - wx, y - wy) > 8.4 or abs(z - cz) > half else brass)
    shine(k, lambda p: bar(p, (wx, wy, cz - 14), (wx, wy, cz + 14), 3.2), CHROME)
    k.lay(lambda p: np.maximum(polar(p)[0] - 2.2, np.abs(np.abs(p[2] - cz) - 14.6) - 0.6), BRASS)
    # what carries it: a trestle before it and one behind
    for s in (-1, 1):
        z = cz + s * 11
        for dx in (-1, 1):
            k.lay(lambda p, z=z, dx=dx: rod(p, (wx + dx * 17, 0, z + s * 3), (wx + dx * 2, wy + 2, z), 1.6), 'stripped_dark_oak_wood[axis=y]', soft=True)
        k.lay(lambda p, z=z: np.maximum(np.maximum(np.abs(p[0] - wx) - 11, np.abs(p[1] - 11) - 1), np.abs(p[2] - z - s * 1.6) - 1), 'stripped_dark_oak_wood[axis=x]', soft=True)
        k.lay(lambda p, z=z: box((p[0] - wx, p[1] - wy, p[2] - z), 5, 5, 1.6, 1), DARK, soft=True)
        shine(k, lambda p, z=z: bar(p, (wx, wy, z - 3), (wx, wy, z + 3), 3.2), CHROME)
    # the pawl: a claw of dark steel on an axle, level, with its tip on the tip of a tooth
    marks = [(91, 68, 4.4), (60, 68, 4.4), (53.5, 66.2, 3.8), (49.2, 62.0, 1.5)]

    def claw(p, m=0.0, wide=5.0):
        best = None
        for (ax, ay, ar), (bx, by, br) in zip(marks, marks[1:]):
            t = np.clip(((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
            d = np.hypot(p[0] - ax - (bx - ax) * t, p[1] - ay - (by - ay) * t) - ar - (br - ar) * t
            best = d if best is None else np.minimum(best, d)
        return np.maximum(best + m, np.abs(p[2] - cz) - wide)
    pawl = k.lay(claw, lambda x, y, z: BLACK if abs(z - cz) > 4 and (y > 71 or y < 65) and x > 56 else {'polished_deepslate': 6, 'polished_blackstone': 1})
    for x in range(56, 86, 6):
        for z in (cz - 6, cz + 6):
            k.set(x, 68, z, 'gold_block')
    k.lay(lambda p: np.maximum(np.maximum(claw(p), p[0] - 51.5), 0 * p[0]), STEEL)
    k.lay(lambda p: bar(p, (90, 68, cz - 15), (90, 68, cz + 15), 2.6), STEEL)
    for s in (-1, 1):
        z = cz + s * 9
        k.lay(lambda p, z=z: np.maximum(np.hypot(p[0] - 90, p[1] - 68) - 5.2, np.abs(p[2] - z) - 1.6), DARK)
        k.lay(lambda p, z=z: np.maximum(np.hypot(p[0] - 90, p[1] - 68) - 3.4, np.abs(p[2] - z - s * 1.6) - 0.6), BRASS)
        for dx in (-1, 1):
            k.lay(lambda p, z=z, dx=dx, s=s: rod(p, (90 + dx * 9, 0, cz + s * 15), (90 + dx * 1.5, 64, z), 1.7), 'stripped_dark_oak_wood[axis=y]', soft=True)
        for y in (16, 34, 50):
            w, off = 9 - y * 0.115, s * (15 - y * 0.094)
            k.lay(lambda p, y=y, w=w, off=off: np.maximum(np.maximum(np.abs(p[0] - 90) - w, np.abs(p[1] - y) - 0.8), np.abs(p[2] - cz - off) - 0.8), 'stripped_dark_oak_wood[axis=x]', soft=True)
    # the stair to it
    f = zigzag(k, 99, cz - 8, 12, 1, 6, 'spruce_stairs', 'spruce_planks', 'stripped_spruce_log[axis=y]')
    frame, wall_, roof_ = 'stripped_dark_oak_log[axis=y]', {'smooth_sandstone': 6, 'cut_sandstone': 1}, 'waxed_weathered_cut_copper'
    k.fill(87, f - 1, cz - 6, 98, f - 1, cz + 7, 'spruce_planks')
    for x, z in ((98, cz - 6), (92, cz - 6), (87, cz - 6), (87, cz + 7), (92, cz + 7)):
        k.set(x, f, z, 'spruce_fence').set(x, f + 1, z, 'spruce_fence')
    k.fill(88, f, cz - 6, 97, f, cz - 6, 'spruce_fence').fill(88, f, cz + 7, 97, f, cz + 7, 'spruce_fence').fill(98, f, cz - 5, 98, f, cz + 5, 'spruce_fence')
    k.set(92, f + 2, cz + 7, 'lantern').set(98, f + 2, cz - 6, 'lantern')
    k.air(98, f, cz + 6, 99, f + 2, cz + 7)
    # the house on its back: the day shift to the east, the night shift to the west and everybody's bed under the roof
    x0, x1, z0, z1 = 63, 86, cz - 6, cz + 6
    k.fill(x0, f - 1, z0, x1, f - 1, z1, 'spruce_planks')
    for x in range(x0, x1 + 1):
        for z, way in ((z0, 'south'), (z1, 'north')):
            k.set(x, f - 2, z, 'dark_oak_stairs[facing=%s,half=top]' % way) if k.empty(x, f - 2, z) else None
    k.ring(x0, f, z0, x1, f + 5, z1, wall_)
    for x in (x0, 67, 71, 75, 79, 83, x1):
        for z in (z0, z1):
            k.fill(x, f, z, x, f + 5, z, frame)
    for z in (z0, cz - 2, cz + 2, z1):
        for x in (x0, x1):
            k.fill(x, f, z, x, f + 5, z, frame)
    for y in (f, f + 5):
        for z in (z0, z1):
            k.fill(x0, y, z, x1, y, z, 'stripped_dark_oak_log[axis=x]')
        for x in (x0, x1):
            k.fill(x, y, z0, x, y, z1, 'stripped_dark_oak_log[axis=z]')
    k.fill(x0 + 1, f + 5, z0 + 1, x1 - 1, f + 5, z1 - 1, 'spruce_planks')
    for x in (65, 69, 73, 77, 81):
        for z, way in ((z0, 'north'), (z1, 'south')):
            k.window(x, f + 2, z, way, 2 if x != 77 else 2, 2, 'glass_pane', sill='dark_oak_stairs', shutters='dark_oak_trapdoor')
    top = k.gable(x0, z0, x1, z1, f + 6, roof_ + '_stairs', wall_, axis='x', over=1, ridge='waxed_weathered_cut_copper', trim='dark_oak_stairs')
    for x in (x0, x1):
        k.fill(x, f + 7, cz - 1, x, f + 9, cz + 1, frame).fill(x, f + 8, cz, x, f + 8, cz, 'glass_pane').fill(x, f + 7, cz, x, f + 9, cz, 'glass_pane')
    k.chimney(80, cz - 4, f, top + 3, 'bricks', 2, 'brick_stairs')
    # the dividing wall and the two doors
    k.fill(75, f, z0 + 1, 75, f + 4, z1 - 1, 'spruce_planks').air(75, f, cz, 75, f + 2, cz + 1).fill(75, f + 3, cz - 1, 75, f + 3, cz + 2, frame.replace('=y', '=z'))
    k.air(x1, f, cz, x1, f + 2, cz + 1).air(x0, f, cz - 1, x0, f + 2, cz)
    k.door(x1, f, cz, 'east', 'dark_oak_door', double=True, opened=True).door(x0, f, cz, 'west', 'dark_oak_door', double=True, opened=True)
    # day: a table laid for four, the stove, the crank nobody turns
    k.table(78, f, cz + 1, 3, 2, 'spruce', (), 'spruce_stairs').set(78, f + 1, cz + 1, 'flower_pot').set(79, f + 1, cz + 2, 'cake').set(80, f + 1, cz + 1, 'white_candle[candles=3,lit=true]')
    k.stove(82, f, z0 + 1, 'south', 4).set(83, f, z0 + 1, 'barrel[facing=up]').set(84, f, z0 + 1, 'crafting_table').set(84, f + 1, z0 + 1, 'flower_pot').set(77, f, z0 + 1, 'water_cauldron[level=3]')
    k.note(85, f, cz - 2, 'Pawl Rota', 'Day shift winds. Night shift listens. Nobody touches the pawl.', 'We held it back once to see what it would do. It was very quiet. Then it caught up all at once.', facing='west')
    k.loot(76, f, cz - 5, 'south', kind='barrel').set(77, f + 4, cz, HANGING).set(82, f + 4, cz + 2, HANGING)
    # night: a horn as large as a man that goes through the floor into the steel, and a stool at it
    for y, r in ((f - 1, 0.6), (f, 0.8), (f + 1, 1.3), (f + 2, 2.4)):
        k.disc(68, y, cz - 2, r, BRASS if y < f + 2 else 'waxed_cut_copper')
    k.air(68, f + 2, cz - 2, 68, f + 2, cz - 2).chair(68, f, cz + 1, 'north', 'dark_oak_stairs').rug(66, cz + 1, 71, cz + 4, f, 'gray', 'black')
    k.shelves(64, f, z0 + 1, 'south', 3, 3, 0.1).set(73, f, z1 - 1, 'barrel[facing=up]').set(73, f + 1, z1 - 1, 'white_candle[candles=2,lit=true]').set(66, f + 4, cz + 3, HANGING).set(72, f + 4, cz - 3, HANGING)
    # up to the beds
    k.rungs(74, z0 + 1, f, f + 5, 'south', frame).air(74, f + 6, z0 + 1, 74, f + 7, z0 + 2)
    for i, x in enumerate((65, 69, 78, 82)):
        k.bed(x, f + 6, cz + 2, 'south', ('gray', 'white', 'red', 'light_gray')[i]) if i % 2 == 0 else k.bed(x, f + 6, cz - 2, 'north', ('gray', 'white', 'red', 'light_gray')[i])
        k.set(x + 1, f + 6, cz + 3 if i % 2 == 0 else cz - 3, 'barrel[facing=up]')
    k.set(72, f + 6, cz, 'lantern').set(84, f + 6, cz, 'lantern')
    # a terrace on the neck of it and steps down the back of the claw to the tooth
    for x in (59, 62):
        for z in (cz - 5, cz + 5):
            k.set(x, f, z, 'polished_blackstone_wall')
    k.set(62, f + 1, cz - 5, 'lantern').set(62, f + 1, cz + 5, 'lantern')
    k.flight(47, f - 11, cz - 1, 'east', 11, 2, 'polished_deepslate_stairs', under=DARK)
    k.bench(60, f, cz + 4, 'north', 2, 'dark_oak_stairs')
    # the gap it is about to fall into
    peak = lambda x, z=cz, high=60: next(y for y in range(high, 0, -1) if k.block(x, y, z)) + 1
    k.loot(52, peak(52, cz + 2, 60), cz + 2, 'west')
    k.note(54, peak(54, cz - 2, 60), cz - 2, 'Gap', 'If you can read this you are standing where it comes down.', 'It has been about to for as long as we have been here. We still eat somewhere else.', facing='west')
    # a hatch in the back of the next tooth, a stair in a spoke, the hub and a ladder in the spoke that points down
    inner = rim.deep(2)
    k.room((58, 38, cz - 3, 66, 45, cz + 3), within=inner | web.deep(1), floor=SHELL, wall=SHELL)
    hx = 64
    k.fill(hx + 1, 38, cz, hx + 1, 49, cz, SHELL).rungs(hx, cz, 38, peak(hx, cz, 58) - 1, 'west', SHELL)
    k.air(hx, peak(hx + 1, cz - 1, 58), cz, hx, 52, cz)
    k.trail([(60, 38, cz), (58, 38, cz), (47.6, 32, cz), (45, 32, cz)], 2.4, 'polished_blackstone_slab', full='polished_blackstone', clear=3)
    core = k.room(lambda p: np.maximum(np.maximum(polar(p)[0] - 7.8, np.abs(p[2] - cz) - 6), 20.5 - p[1]), floor='spruce_planks', wall='spruce_planks')
    shine(k, lambda p: bar(p, (wx, wy, cz - 7), (wx, wy, cz + 7), 3.2), CHROME)
    k.fill(45, 31, cz - 1, 46, 31, cz + 1, 'polished_blackstone').air(45, 32, cz - 1, 47, 34, cz + 1)
    k.fill(45, 21, cz, 45, 31, cz, 'polished_blackstone').rungs(44, cz, 21, 31, 'west', 'polished_blackstone').air(44, 32, cz, 44, 33, cz)
    k.bed(41, 21, cz + 5, 'east', 'gray').bed(41, 21, cz - 5, 'east', 'white').set(35, 21, cz + 4, 'barrel[facing=up]').set(35, 22, cz + 4, 'lantern').chair(34, 21, cz - 2, 'east', 'dark_oak_stairs')
    k.loot(35, 21, cz - 5, 'east', kind='barrel').set(43, 21, cz - 4, 'lantern')
    k.note(37, 21, cz + 5, 'Axle', 'Ear to the axle, all night. It is like listening to a lift that has not come yet.', 'Way out below. There is no way back up on to the teeth from here. We did ask.', facing='north')
    k.cut(lambda p: np.maximum(np.maximum(np.abs(p[0] - wx) - 2.4, np.abs(p[2] - cz) - 2.4), np.abs(p[1] - 2.4) - 1.6))
    k.air(wx - 2, 1, cz, wx - 2, 20, cz).rungs(wx - 2, cz, 1, 20, 'east', SHELL).set(wx + 2, 1, cz - 2, 'lantern')
    porch(k, wx + 1, 1, cz + 3, 'south', deep=6)
    # the numbers of the teeth, on both faces
    for n in range(16):
        q = crest + pitch * (n + 0.5)
        if n in (7, 8) and abs(math.degrees(q) - 180) < 18:
            continue
        for way, z in (('south', cz + half), ('north', cz - half)):
            pic = words(str(n + 1), BLACK)
            mx, my = wx + 27 * math.sin(q), round(wy + 27 * math.cos(q)) - 2
            if my > 1:
                for i in range(pic.wide):
                    for j in range(5):
                        what = pic(i + 0.5 - pic.wide / 2, j + 0.5)
                        px = math.floor(mx + (i - (pic.wide - 1) / 2) * (1 if way == 'south' else -1) + 0.5)
                        if what and rim.has(px, my + j, z):
                            k.set(px, my + j, z, what)
    # the winch they held it back with
    k.lay(lambda p: string(p, [(57, 72, cz + 6), (62, 40, cz + 13), (70, 6, cz + 20)], 0.95), cord, soft=True)
    k.lay(lambda p: bar(p, (66, 4, cz + 20), (75, 4, cz + 20), 2.6), 'stripped_spruce_log[axis=x]')
    k.lay(lambda p: bar(p, (63, 4, cz + 20), (78, 4, cz + 20), 0.7), STEEL)
    for x in (65, 76):
        k.fill(x, 1, cz + 18, x, 5, cz + 22, 'dark_oak_planks').fill(x, 4, cz + 20, x, 4, cz + 20, STEEL)
    cog(k, 78, 5, cz + 20, 3.4, 'x', BRASS)
    for x, z in ((30, cz + 21), (50, cz + 21), (92, cz + 26)):
        k.lamp(x, 1, z, 4, 'dark_oak_fence', foot='polished_blackstone_wall')
    dial(k, '2', (22, 50), 1.9)
    front(k, 8, 72, 8, 56, cz, off=5, step=13, level=12)
    front(k, 8, 72, 8, 56, cz, off=5, step=13, level=12, way=-1)
    b = last(k, want=9, level=13)
    pockets(k, SHELL)
    return b


# the spring works


def cord(x, y, z):
    """Rope: two tones that wind round it."""
    return 'stripped_birch_wood[axis=y]' if (x + y * 2 + z) % 6 < 3 else 'stripped_oak_wood[axis=y]'


def spring_works(c):
    W, H, D = 86, 104, 86
    b = c.build('clicker_spring_works', (W, H, D), 'the spring that brings the thumb back up, with the plate of the button still on it, held down by four ropes. There are three. It has leant over since and the crew lives where it is '
                'tightest, between the turns, because it is out of the wind. On the side where the rope went there is a gap under the plate, and that is where everybody told everybody else not to go')
    k = Deep(b)
    cx, cz, y0, Rc, r, Hc, turns, lean = 43, 40, 13, 16, 4.2, 56, 4.6, 9.0
    a0 = math.radians(62)
    steel = ('gray_concrete', 'polished_deepslate', 'cyan_terracotta', 'light_blue_terracotta', 'light_blue_terracotta', 'polished_andesite', 'smooth_stone', 'iron_block')
    brass = ('brown_terracotta', 'yellow_terracotta', 'polished_sulfur', 'polished_sulfur', 'polished_sulfur', 'gold_block')

    def at(t, out=0.0, up=0.0):
        """The middle of the wire t turns from its foot, out blocks further from the axle and up blocks higher."""
        s = min(1.0, max(0.0, t / turns))
        g = min(1.0, max(0.0, (s - 0.09) / 0.82))
        g = g * g * (3 - 2 * g) * 0.35 + g * 0.65
        a = a0 + t * TAU
        return cx - lean * s ** 1.7 + (Rc + out) * math.cos(a), y0 + Hc * g + 1.0 * s * s * math.cos(a) + up, cz + (Rc + out) * math.sin(a)
    line = [at(i / 26) for i in range(int(turns * 26) + 1)]
    wire = shine(k, lambda p: string(p, line, r), steel, blur=0.03)
    # the cup it stands in, brass, with a hall in it
    shine(k, lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(0, 28), (2, 28), (2.4, 26.4), (8, 26.4), (8.4, 27.4), (10, 27.4)]), brass, blur=0.02, soft=True)
    k.lay(lambda p: np.maximum(np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 28.4, np.abs(p[1] - 1) - 0.6), 27.2 - np.hypot(p[0] - cx, p[2] - cz)), DARK)
    for i in range(24):
        a = TAU * i / 24
        k.set(cx + 27 * math.cos(a), 5, cz + 27 * math.sin(a), 'gold_block')
    # the stem in the middle and the plate, which has come up on the side the rope went
    top = (cx - lean, y0 + Hc + 7.4, cz)
    tilt = Pose(top, 0, 0, -13)
    k.lay(lambda p: bar(p, (cx, 8, cz), top, 2.3), STEEL, soft=True)
    disc = lambda p: lathe(tilt(p), [(-2.6, 25.4), (-2.0, 26.4), (2.0, 26.4), (2.6, 25.4)])
    shine(k, disc, CHROME, blur=0.02, light=(0.2, 1, 0.3))
    k.lay(lambda p: np.maximum(np.maximum(np.hypot(tilt(p)[0], tilt(p)[2]) - 22.6, 21.4 - np.hypot(tilt(p)[0], tilt(p)[2])), np.abs(tilt(p)[1] - 2.4) - 1.0), DARK)
    cap = lambda p: lathe(tilt(p), [(2.0, 18.6), (9.5, 18.6), (12.4, 17.0), (14.2, 13.4), (15, 9)])
    shine(k, cap, ('red_nether_bricks', 'nether_wart_block', RED, RED, 'red_wool', 'polished_cinnabar'), blur=0.03, light=(-0.3, 1, 0.5))
    # three ropes and what is left of the fourth
    for name, a in (('south', 90), ('west', 180), ('north', 270), ('east', 0)):
        a = math.radians(a)
        u, w = 25 * math.cos(a), 25 * math.sin(a)
        eye = tilt.out(u, 0, w)
        peg = (cx + 36 * math.cos(a) - (3 if name in ('south', 'north') else 0), 3, cz + 36 * math.sin(a))
        k.lay(lambda p, eye=eye: ring((p[0] - eye[0], p[1] - eye[1], p[2] - eye[2]), 3.0, 1.1, 'x' if name in ('south', 'north') else 'z'), DARK)
        k.lay(lambda p, peg=peg, a=a: rod(p, (peg[0] - 2.4 * math.cos(a), -1, peg[2] - 2.4 * math.sin(a)), (peg[0] + 1.2 * math.cos(a), 6, peg[2] + 1.2 * math.sin(a)), 1.7), STEEL)
        k.lay(lambda p, peg=peg: ball((p[0] - peg[0], p[1] - 4.5, p[2] - peg[2]), 3.0), cord)
        if name != 'east':
            k.lay(lambda p, peg=peg, eye=eye: rod(p, (peg[0], 5, peg[2]), (eye[0], eye[1] - 2, eye[2]), 1.45), cord)
        else:
            k.lay(lambda p, eye=eye: string(p, bent([(eye[0], eye[1] - 2, eye[2]), (eye[0] + 2, eye[1] - 9, eye[2] + 1), (eye[0] + 5, eye[1] - 14, eye[2] + 3), (eye[0] + 4, eye[1] - 19, eye[2] + 6)], 5), 1.45, 0.7), cord)
            coil = [(peg[0], 5, peg[2])] + [(peg[0] - 1 + (3 + i * 0.55) * math.cos(i * 0.6), 1.4 + max(0, 2 - i * 0.4), peg[2] + 9 + (3 + i * 0.3) * math.sin(i * 0.6)) for i in range(1, 19)]
            k.lay(lambda p: string(p, coil, 1.45, 0.8), cord, soft=True)
    # the wire is hollow. It starts with a flat end on the cup, and that is where one gets in
    X, Y, Z = k.places
    foot, face = at(0.0), (math.sin(a0), -math.cos(a0))
    before = lambda p: (p[0] - foot[0]) * face[0] + (p[2] - foot[2]) * face[1]
    near = lambda p: np.hypot(p[0] - foot[0], p[2] - foot[2]) - 8
    k.cut(lambda p: np.maximum(np.maximum(0.2 - before(p), near(p)), 10.6 - p[1]) + 9 * (p[1] > 17.6))
    k.write(wire.m & k.body(lambda p: np.maximum(np.maximum(np.abs(before(p) + 0.6) - 0.8, near(p)), p[1] - 17.6)).m, DARK)
    pipe = lambda p, w: string(p, line[:13], w)
    lining = lambda x, y, z: 'polished_andesite' if int((math.atan2(z - cz, x - cx) + 7) * 16) % 5 == 0 else {'light_blue_terracotta': 4, 'cyan_terracotta': 1}
    k.room(lambda p: np.maximum(np.maximum(pipe(p, 2.95), before(p) - 1 + 9 * (near(p) > 0)), 10.6 - p[1]), within=wire, wall=lining, roof=lining)
    k.write(k.body(lambda p: np.maximum(pipe(p, 3.3), np.abs(p[1] - 10) - 0.5)).m, 'spruce_planks')
    for t in (0.06, 0.13, 0.2, 0.27, 0.34, 0.41):
        for up in (0, 1):
            for out in (2.6, 3.4, 4.1):
                k.set(*at(t, out, up), 'orange_stained_glass' if out > 4 else 'air')
        x, _, z = at(t + 0.03)
        k.set(x, 15, z, HANGING)
    # the two who leaned on it live at the far end
    x, _, z = (round(v) for v in at(0.33))
    k.bed(x - 2, 11, z + 1, 'north', 'gray').bed(x + 2, 11, z + 1, 'north', 'gray')
    for d, what in ((-2, 'white_candle[candles=2,lit=true]'), (2, 'flower_pot')):
        k.set(x + d, 11, z + 2, 'barrel[facing=up]').set(x + d, 12, z + 2, what)
    x, _, z = (round(v) for v in at(0.415))
    k.loot(x, 11, z, 'south', kind='barrel').note(x + 1, 11, z, 'From In Here', 'It is comfortable. The count is slow in here. We have it at twelve.', 'Please knock before you lean on anything.', facing='south')
    # the hall in the cup: the capstan they wound it with, the gauge and the new rope
    hall = k.room(lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 24.6, np.abs(p[1] - 4.6) - 4.0), floor={'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1}, wall='yellow_terracotta')
    k.write(hall.m & k.body(lambda p: np.maximum(23.4 - np.hypot(p[0] - cx, p[2] - cz), np.abs(((np.arctan2(p[2] - cz, p[0] - cx) / TAU * 16) % 1) - 0.5) - 0.1)).m, 'polished_sulfur')
    k.lay(lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(0, 6.4), (1.4, 6.4), (1.5, 4.0), (9.5, 3.4)]), STEEL)
    k.lay(lambda p: np.maximum(np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 6.6, np.abs(p[1] - 1) - 0.5), 5.4 - np.hypot(p[0] - cx, p[2] - cz)), DARK)
    k.lay(lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 5.0, np.abs(p[1] - 4) - 1.1), DARK)
    for way in DIRS:
        for d in range(5, 11):
            dx, dz = k.way(way, d)
            k.set(cx + dx, 4, cz + dz, 'stripped_spruce_log[axis=%s]' % ('x' if dx else 'z'))
    for x in range(cx - 11, cx + 12):
        for z in range(cz - 11, cz + 12):
            if 8 < math.hypot(x - cx, z - cz) < 10.6:
                k.set(x, 0, z, 'stripped_oak_wood[axis=x]')
    gx = 53
    k.fill(gx - 6, 1, 19, gx + 6, 8, 19, 'dark_oak_planks').fill(gx - 6, 1, 18, gx + 6, 8, 18, 'spruce_planks')
    for x in range(gx - 4, gx + 5):
        for y in range(1, 9):
            u, v = x - gx, y - 4.5
            r, a = math.hypot(u, v), math.degrees(math.atan2(u, v))
            if r < 4.6:
                k.set(x, y, 19, DARK if r > 3.9 else (RED if a > 100 else 'lime_concrete' if a < 60 else 'yellow_concrete') if r > 2.9 and abs(a) < 135 else RED if abs(u * 0.5 + v * 0.86) < 0.55 and u > -1 else WHITE)
    k.lay(lambda p: bar(p, (61, 4.2, 28), (61, 4.2, 35), 2.6), cord)
    for z in (27, 36):
        k.lay(lambda p, z=z: np.maximum(np.hypot(p[0] - 61, p[1] - 4.2) - 3.7, np.abs(p[2] - z) - 0.5), 'spruce_planks')
    k.note(57, 1, 38, 'New Rope', 'The new one came the morning after. It is longer than the old one and has never been unrolled.', 'Whoever puts it on has to stand under the plate while he does it. We draw lots every Monday. So far everybody has been ill.', facing='west')
    k.table(50, 1, 48, 7, 2, 'spruce', (None,), 'spruce_stairs').set(51, 2, 48, 'white_candle[candles=3,lit=true]').set(53, 2, 49, 'flower_pot').set(55, 2, 48, 'cake')
    k.stove(33, 1, 21, 'south', 7).set(34, 1, 21, 'barrel[facing=up]').set(32, 1, 21, 'crafting_table').shelves(28, 1, 24, 'south', 3, 3, 0.2)
    k.crates(23, 1, 30, 9).crates(21, 1, 36, 7).loot(22, 1, 34, 'east', kind='barrel')
    k.bench(26, 1, 53, 'north', 3).bench(31, 1, 53, 'north', 3).rug(24, 46, 31, 51, 1, 'red', 'black').bench(50, 1, 25, 'north', 3).rug(48, 21, 58, 23, 1, 'gray')
    k.lay(lambda p: string(p, [(29 + 4 * math.cos(i * 0.5), 1.3 + i * 0.16, 31 + 4 * math.sin(i * 0.5)) for i in range(34)], 0.8), cord, soft=True)
    k.write(k.body(lambda p: np.maximum(np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 24.4, np.abs(p[1] - 9) - 0.5), np.abs((p[2] - cz + 100) % 8 - 4) - 0.5)).m, 'stripped_dark_oak_log[axis=x]')
    for a in range(0, 360, 45):
        k.set(cx + 14 * math.cos(math.radians(a + 22)), 7, cz + 14 * math.sin(math.radians(a + 22)), HANGING)
    porch(k, 48, 1, cz + 24, 'south', deep=5, floor='spruce_planks')
    porch(k, cx + 24, 1, 42, 'east', deep=5, floor='spruce_planks')
    # up: a stair to the top of the cup and one more to the back of the wire
    k.flight(38, 1, 58, 'west', 10, 2, 'spruce_stairs')
    k.flight(20, 11, 47, 'north', 7, 2, 'spruce_stairs', under='stripped_spruce_wood[axis=y]')
    k.fill(20, 17, 36, 28, 17, 40, 'spruce_planks').air(20, 18, 36, 27, 21, 40)
    for x, z in ((20, 36), (23, 36), (20, 40)):
        k.fill(x, 11, z, x, 17, z, 'stripped_spruce_log[axis=y]').set(x, 18, z, 'spruce_fence')
    k.set(20, 19, 36, 'lantern')
    # the street on the back of the wire. It is level where it goes through a house
    huts = [(1.078, 'south'), (1.828, 'east'), (2.328, 'west')]
    level = {t0: round(at(t0)[1] + 5) for t0, _ in huts}

    def street(t):
        y = at(t)[1] + 5
        for t0, _ in huts:
            y += (level[t0] - y) * min(1.0, max(0.0, (0.115 - abs(t - t0)) / 0.055))
        return y
    marks = [i / 100 for i in range(36, 316, 2)]
    k.trail([(at(t)[0], street(t), at(t)[2]) for t in marks], 2.9, 'spruce_slab', full='spruce_planks', under='stripped_spruce_wood[axis=y]')
    for i, t in enumerate(i / 100 for i in range(40, 314, 4)):
        if all(abs(t - t0) > 0.08 for t0, _ in huts):
            x, _, z = (round(v) for v in at(t, 2.1))
            y = next((y for y in range(int(street(t)) + 2, 0, -1) if not k.empty(x, y, z)), 0) + 1
            k.fill(x, y, z, x, y + (i % 2 == 0), z, 'dark_oak_fence')
            if i % 2 == 0:
                k.set(x, y + 2, z, 'lantern')

    def hut(t0, way, half=0.056):
        """A house between two turns. It has four walls and the wire for a roof. Says where things stand in it: i to the right of somebody who looks out, j from the axle."""
        ax, hf = cx - lean * (t0 / turns) ** 1.7, level[t0]
        r = np.hypot(X - ax, Z - cz)
        dt = (((np.arctan2(Z - cz, X - ax) - a0) / TAU - t0 + 0.5) % 1.0) - 0.5
        flat = np.broadcast_to((np.abs(dt) <= half) & (r > 12.0) & (r < 21.0), k.size)
        inner = np.broadcast_to((np.abs(dt) <= half - 0.011) & (r > 13.0) & (r < 20.0), k.size)
        over = at(t0 + 1)[1] + 0.5
        k.write(flat & (np.abs(Y - hf + 1) < 0.5), 'spruce_planks')
        k.write(flat & (np.abs(Y - hf + 2) < 0.5) & (np.abs(r - 16) < 4.0), 'dark_oak_planks', soft=True)
        k.write(flat & (np.abs(Y - hf + 3) < 0.5) & (np.abs(r - 16) < 3.4), 'dark_oak_planks', soft=True)
        beat = np.broadcast_to((np.abs(((dt + half) * TAU * 16 / 3.0) % 1.0 - 0.5) > 0.34), k.size)
        shell = flat & ~inner & (Y > hf - 0.5) & (Y < over)
        k.write(shell, {'spruce_planks': 5, 'stripped_spruce_wood[axis=y]': 1}, soft=True)
        k.write(shell & (beat | (Y < hf + 0.5)) & ~wire.m, 'stripped_dark_oak_log[axis=y]')
        k.write(shell & ~beat & (Y > hf + 0.5) & (Y < hf + 3.5) & (np.abs(dt) < half - 0.011), 'yellow_stained_glass_pane')
        k.write(np.broadcast_to((np.abs(dt) <= half + 0.004) & (np.abs(dt) > half - 0.02) & (np.abs(r - 16) < 1.6), k.size) & (Y > hf - 0.5) & (Y < hf + 2.5), 'air')
        k.write(np.broadcast_to((np.abs(dt) <= half) & (np.abs(dt) > half - 0.011) & (np.abs(r - 16) < 2.6), k.size) & (np.abs(Y - hf - 3) < 0.5), 'stripped_dark_oak_log[axis=y]')

        def spot(i, j):
            dx, dz = k.way(way, j, i)
            return round(ax) + dx, cz + dz
        return hf, spot
    # the office. Everything they have written is in it and every line says full
    y, spot = hut(*huts[0])
    x, z = spot(1, 19)
    k.desk(x, y, z, 'north', 3, 'dark_oak', ('white_candle[candles=2,lit=true]', 'air', 'flower_pot'))
    k.note(*(lambda q: (q[0], y, q[1]))(spot(-3, 19)), 'Tension Log', 'Wound to full. Every reading says full. The thumb comes back up each time as if it were nothing.',
           'Two of the crew leaned on the coil to check it. They are in it now. They say it is comfortable and that the count is slow from in here.', facing='north')
    # the kitchen. The floor leans, so everything that rolls is at one end of it
    y, spot = hut(*huts[1])
    for i, what in ((-4, 'smoker[facing=west,lit=true]'), (-3, 'barrel[facing=up]'), (-2, 'crafting_table'), (3, 'barrel[facing=west]')):
        x, z = spot(i, 19)
        k.set(x, y, z, what)
    x, z = spot(-4, 19)
    k.fill(x, y + 1, z, x, y + 5, z, 'polished_blackstone_wall')
    for i in (0, 1):
        x, z = spot(i, 19)
        k.set(x, y, z, 'spruce_slab[type=top]').set(x, y + 1, z, 'flower_pot' if i else 'white_candle[candles=3,lit=true]')
        x, z = spot(i, 18)
        k.chair(x, y, z, 'east')
    x, z = spot(-3, 19)
    k.set(x, y + 1, z, 'flower_pot')
    x, z = spot(4, 18)
    k.loot(x, y, z, 'west', kind='barrel')
    # the beds
    y, spot = hut(*huts[2])
    for i, colour in ((-4, 'red'), (0, 'white')):
        x, z = spot(i + 1, 19)
        k.bed(x, y, z, 'south', colour)
        x, z = spot(i + 2, 19)
        k.set(x, y, z, 'barrel[facing=up]').set(x, y + 1, z, 'white_candle[candles=2,lit=true]' if i else 'flower_pot')
    for i in (-3, 1):
        x, z = spot(i, 14)
        k.set(x, y, z, 'barrel[facing=west]').set(x, y + 1, z, 'chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_2_occupied=true]')
    x, z = spot(-1, 17)
    k.rug(x - 1, z - 2, x, z + 2, y, 'gray', 'white')
    for t0, way in huts:
        for d in (-0.03, 0.03):
            x, _, z = at(t0 + d)
            k.set(x, level[t0] + 4, z, HANGING)
    # the end of the street: a floor round the stem and a ladder on the inside of the last turn but one
    ex, ey, ez = at(3.14)
    ey = round(ey + 5)
    sx = cx - lean * (ey - 9) / (top[1] - 8)
    k.write(k.body(lambda p: np.maximum(np.hypot(p[0] - sx, p[2] - cz) - 5.4, np.abs(p[1] - ey + 1) - 0.5)).m, 'spruce_planks', soft=True)
    k.trail([(ex, ey, ez), (sx - 1, ey, cz + 4)], 2.9, 'spruce_slab', full='spruce_planks', clear=2)
    lx, lz = 47, 38
    k.trail([(sx + 4, ey, lz), (lx, ey, lz)], 2.9, 'spruce_slab', full='spruce_planks', clear=2)
    k.bench(round(sx) - 1, ey, cz - 4, 'south', 3).set(round(sx) + 3, ey, cz - 3, 'barrel[facing=up]').set(round(sx) + 3, ey + 1, cz - 3, 'lantern')
    shelf = round(at(3.8)[1] + 5) + 1

    def ledge(t):
        y = at(t)[1] + 5
        return y + (shelf - y) * min(1.0, max(0.0, (0.1 - abs(t - 3.8)) / 0.05))
    k.trail([(at(t)[0], ledge(t), at(t)[2]) for t in (i / 100 for i in range(362, 404, 2))], 3.6, 'spruce_slab', full='spruce_planks', under='stripped_spruce_wood[axis=y]', clear=2)
    k.fill(48, shelf - 1, 36, 57, shelf - 1, 43, 'spruce_planks').air(47, shelf, 36, 56, shelf + 2, 43)
    k.fill(lx + 1, ey - 1, lz, lx + 1, shelf - 1, lz, 'stripped_spruce_log[axis=y]').rungs(lx, lz, ey, shelf - 1, 'west')
    # the gap where the plate has come up, held open with eleven props that would not hold it
    under = k.body(disc)

    def low(x, z):
        return next((y for y in range(60, H) if under.has(round(x), y, round(z))), None)
    n = 0
    for t in (3.62, 3.68, 3.74, 3.86, 3.92, 3.98):
        for out in (-3, 3):
            x, y, z = (round(v) for v in at(t, out))
            y1 = low(x, z)
            y0 = next(q for q in range(y1 - 1, 40, -1) if not k.empty(x, q, z)) + 1
            n += 1
            k.fill(x, y0, z, x, y0 + 1 if n == 8 else y1 - 1, z, 'stripped_spruce_log[axis=y]')
            if n == 8:
                k.set(x, y1 - 1, z, 'stripped_spruce_log[axis=y]')
    for t in (3.66, 3.78, 3.9, 4.0):
        x, _, z = (round(v) for v in at(t))
        k.set(x, low(x, z) - 1, z, HANGING)
    x, _, z = (round(v) for v in at(4.02))
    y = next(q for q in range(low(x, z) - 1, 40, -1) if not k.empty(x, q, z)) + 1
    k.loot(x, y, z, 'east')
    x, _, z = (round(v) for v in at(3.95, 1.4))
    y = next(q for q in range(low(x, z) - 1, 40, -1) if not k.empty(x, q, z)) + 1
    k.note(x, y, z, 'Props', 'There are eleven props in here. They would not stop it and they were a great deal of work.', 'We all agreed that we sleep better.', facing='north')
    # a hatch in the plate, the walk round the cap and what they do up there on a Sunday
    hx, hz = 55, 42
    y1 = max(y for y in range(60, H) if under.has(hx, y, hz))
    k.fill(hx + 1, shelf, hz, hx + 1, y1, hz, 'stripped_spruce_log[axis=y]').rungs(hx, hz, shelf, y1, 'west').air(hx, y1 + 1, hz, hx, y1 + 3, hz).air(hx - 1, y1 + 1, hz, hx - 1, y1 + 3, hz)
    red, zc = k.body(cap), cz - 4
    y, was = y1 - 1, None
    while y < H - 8:
        x = next((x for x in range(66, 20, -1) if red.has(x, y, zc)), None)
        if x is None or was is not None and was - x > 1:
            break
        if k.empty(x + 1, y, zc):
            k.set(x + 1, y, zc, 'ladder[facing=east]')
        was, y = x, y + 1
    px, py, pz = (round(v) for v in tilt.out(0, 15, 0))
    py = max(y for y in range(60, H) if not k.empty(px, y, pz)) + 1
    k.fill(px, py, pz, px, py + 3, pz, 'stripped_spruce_log[axis=y]')
    for x in range(px - 4, px + 5):
        for z in range(pz - 4, pz + 5):
            r = math.hypot(x - px, z - pz)
            if r < 4.3:
                k.set(x, py + 4 + (r < 2.4), z, 'yellow_wool' if int((math.atan2(z - pz, x - px) + 7) / TAU * 8) % 2 else 'white_wool')
    for dx, dz, way in ((-2, 1, 'south'), (2, 1, 'south')):
        y = max(y for y in range(60, py + 3) if not k.empty(px + dx, y, pz + dz)) + 1
        k.chair(px + dx, y, pz + dz, way, 'birch_stairs')
    y = max(y for y in range(60, py + 3) if not k.empty(px, y, pz + 1)) + 1
    k.set(px, y, pz + 1, 'barrel[facing=up]').set(px, y + 1, pz + 1, 'flower_pot').set(px, py + 3, pz - 1, HANGING)
    y = max(y for y in range(60, py + 3) if not k.empty(px + 3, y, pz - 2)) + 1
    k.note(px + 3, y, pz - 2, 'Day Off', 'We sit on it on Sundays. Six of us and a cake. It has not gone down by a hair.', 'It wants a thumb.', facing='south')
    # outside: where the fourth rope was, and light on all of it
    k.note(75, 1, 33, 'Fourth Rope', 'It went at night and nobody heard it. In the morning the plate was a hand higher on this side.', 'It has been a hand higher every morning since.', facing='south')
    for x, z in ((36, 78), (56, 78), (76, 52), (8, 58)):
        k.lamp(x, 1, z, 4, 'dark_oak_fence', foot='polished_blackstone_wall')
    for y in range(16, 78, 12):
        bathe(k, [(cx - lean * ((y - 13) / 60) ** 1.7 + 25 * math.cos(math.radians(a)), y, cz + 25 * math.sin(math.radians(a))) for a in range(15, 375, 45)], 13)
    bathe(k, [(top[0] + 31 * math.cos(math.radians(a)), 88, cz + 31 * math.sin(math.radians(a))) for a in range(0, 360, 60)], 13)
    dial(k, '3', (70, 70), 2.3)
    b = last(k, want=9, level=13)
    pockets(k, SHELL)
    return b


# the reset shed


#: Foil, from what looks away to what looks at the light. The last of them shines by itself.
FOIL = ('crimson_planks', 'stripped_crimson_hyphae[axis=y]', 'magenta_terracotta', 'pink_concrete', 'stripped_crimson_hyphae[axis=y]', 'pink_concrete', 'pink_concrete', 'pink_wool', 'pink_wool', 'pearlescent_froglight')


def hose(p, points, radii):
    """A round line whose radius is given at every mark of it."""
    best = None
    for (a, b), (ra, rb) in zip(zip(points, points[1:]), zip(radii, radii[1:])):
        one = rod(p, a, b, ra, rb)
        best = one if best is None else np.minimum(best, one)
    return best


def pennants(k, points, colours, every=3, off=1.4):
    """Little flags that hang from both edges of a way."""
    n, i = 0.0, 0
    for a, b in zip(points, points[1:]):
        dx, dz = b[0] - a[0], b[2] - a[2]
        far = math.hypot(dx, dz) or 1e-9
        while n < far:
            t = n / far
            x, y, z = (a[j] + (b[j] - a[j]) * t for j in range(3))
            for s in (-1, 1):
                fx, fz = x - dz / far * off * s, z + dx / far * off * s
                block = colours[i % len(colours)] + '_wool'
                for q in (0, 1):
                    k.soft(fx + dx / far * q, math.ceil(y) - 2, fz + dz / far * q, block)
                k.soft(fx + dx / far * 0.5, math.ceil(y) - 3, fz + dz / far * 0.5, block)
            i += 1
            n += every
        n -= far
    return k


def reset_shed(c):
    W, H, D = 109, 84, 58
    b = c.build('clicker_reset_shed', (W, H, D), 'what they ordered for the day the counter turns over: a one and four noughts of pink foil, each as high as a house. The one got away on the first morning, so what is left says 0000. '
                'Three of them pull at their strings and the last still sits half full on the gas bottle it was filled from, and that is the shed. The table under them has been laid ever since')
    k = Deep(b)
    cz, bx = 20, 93
    marks = [_arc(0, 0, 7.6, 13.2, 0, 360, 40)][0]
    flat = [(u, v, 0.0) for u, v in marks]
    foils = []
    # three that float
    for mid, turn in (((24, 51, cz), (10, 0, -5)), ((46, 45, cz), (-7, 0, 4)), ((68, 52, cz), (5, 0, -3))):
        pose = Pose(mid, *turn)
        inner = lambda p, w=1.0, pose=pose: (lambda q: string((q[0], q[1], q[2] * 0.78), flat, 3.7 * w))(pose(p))
        foils.append((pose, inner, shine(k, inner, FOIL, light=(-0.45, 0.75, 0.6), blur=0.03)))
        k.lay(lambda p, pose=pose: (lambda q: np.maximum(string((q[0], q[1], q[2] * 0.4), flat, 4.5), np.abs(q[2]) - 0.55))(pose(p)), 'stripped_crimson_hyphae[axis=y]', soft=True)
    # the bottle: orange, with a label, a hand wheel and a gauge
    can = lambda p: lathe((p[0] - bx, p[1], p[2] - cz), [(0, 10.2), (2, 10.2), (2.4, 9.4), (29, 9.4), (32, 8.6), (35, 6.4), (37, 4.2), (38, 3.3), (43.5, 3.3)])
    tin = shine(k, can, ('brown_terracotta', 'orange_terracotta', 'orange_terracotta', 'resin_block', 'orange_concrete', 'orange_wool', 'orange_wool'), light=(-0.55, 0.3, 0.8), blur=0.03)
    said = words('9998', BLACK)
    for way in ('north', 'east', 'west', 'south'):
        k.paint(tin, way, lambda x, y, z, way=way: None if not 15 <= y <= 24 else way == 'south' and said(x - bx + 0.5, y - 17) or (BLACK if y in (15, 24) else WHITE))
    k.lay(lambda p: np.maximum(np.hypot(p[0] - bx, p[2] - cz) - 9.9, np.abs(p[1] - 29) - 0.6), 'brown_terracotta')
    shine(k, lambda p: bar(p, (bx, 38, cz), (bx, 43, cz), 4.2), CHROME)
    k.lay(lambda p: bar(p, (bx, 40, cz), (bx, 40, cz + 9), 1.4), STEEL)
    cog(k, bx, 40, cz + 9, 3.6, 'z', RED, holes=3)
    k.lay(lambda p: bar(p, (bx + 3, 40, cz), (bx + 8, 40, cz), 1.2), STEEL)
    k.lay(lambda p: np.maximum(np.hypot(p[0] - bx - 9, p[1] - 41) - 3.4, np.abs(p[2] - cz - 1) - 0.6), DARK)
    k.lay(lambda p: np.maximum(np.hypot(p[0] - bx - 9, p[1] - 41) - 2.5, np.abs(p[2] - cz - 2) - 0.5), WHITE)
    k.line((bx + 9, 41, cz + 2), (bx + 7, 40, cz + 2), RED)
    # the last nought. It is full below and limp above and has gone to sleep over its own shoulder
    limp = [(0, 0, 0), (4, 0.8, 0), (7.2, 4, 0), (8.4, 9.5, 0), (7.6, 15.5, 0), (4.4, 20.5, 0.6), (-0.6, 23.2, 1.4), (-6, 22.6, 2.4), (-10, 19, 3.4), (-11.8, 14.4, 4.4), (-11.6, 10.2, 5.0), (-9.6, 9.4, 4.6), (-8.4, 12.4, 3.2), (-6.4, 15.6, 2.0), (-4.6, 14.4, 0.8),
            (-5.6, 10.6, 0), (-7.0, 7.4, 0), (-6.6, 3.6, 0), (-3.8, 0.8, 0), (0, 0, 0)]
    fat = [3.8, 3.8, 3.8, 3.6, 3.2, 2.7, 2.3, 2.1, 1.9, 1.7, 1.5, 1.4, 1.5, 1.7, 2.0, 2.6, 3.3, 3.7, 3.8, 3.8]
    sad = lambda p, m=0.0: hose((p[0] - bx, p[1] - 47.6, (p[2] - cz) * 0.8), limp, [r - m for r in fat])
    last_ = shine(k, sad, FOIL, light=(-0.45, 0.75, 0.6), blur=0.04)
    foils.append((None, sad, last_))
    # their strings and what those are tied to
    def gift(x, z, colour, bow, n=2):
        k.fill(x - n, 1, z - n, x + n, 2 * n - 1, z + n, colour).fill(x, 1, z - n, x, 2 * n - 1, z + n, bow).fill(x - n, 1, z, x + n, 2 * n - 1, z, bow)
        for dx, dz in DIRS.values():
            k.set(x + dx, 2 * n, z + dz, bow)
        return k.set(x, 2 * n, z, bow)
    gift(24, 19, 'yellow_wool', 'white_wool').fill(24, 5, 19, 24, 33, 19, 'white_wool')
    gift(43, 25, 'light_blue_wool', 'white_wool').rope((46, 29, cz), (43, 5, 25), 1.6, 'white_wool', 0.7, True)
    gift(72, 15, 'lime_wool', 'white_wool').rope((68, 36, cz), (72, 5, 15), 1.6, 'white_wool', 0.7, True)
    # five rooms in the bottle round a winding stair, and a ladder through the valve
    for i in range(5):
        k.room(lambda p, i=i: np.maximum(np.maximum(np.hypot(p[0] - bx, p[2] - cz) - 7.4, can((p[0], p[1] + 1.2, p[2])) + 2.2), np.abs(p[1] - 3.5 - 7 * i) - 2.6), floor={'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1}, wall='white_terracotta', roof='spruce_planks')
    k.spiral(bx, cz, 1, 28, 'pale_oak_slab', 'stripped_pale_oak_log[axis=y]')
    k.rungs(bx, cz, 29, 45, 'north', 'stripped_pale_oak_log[axis=y]').air(bx, 46, cz, bx, 47, cz)
    porch(k, bx + 1, 1, cz + 8, 'south', deep=4, post='stripped_pale_oak_log[axis=y]', beam='pale_oak_planks', floor='spruce_planks')
    for y, ways in ((3, ('west', 'east')), (10, ('west', 'south', 'east', 'north')), (25, ('west', 'south', 'east', 'north'))):
        for way in ways:
            dx, dz = DIRS[way]
            k.pierce(bx + 6 * dx, y, cz + 6 * dz, way, 2, 2, 'glass', back=0)
    k.desk(bx + 1, 1, cz - 6, 'north', 3, 'dark_oak', ('white_candle[candles=3,lit=true]', 'air', 'flower_pot'))
    k.note(bx - 3, 1, cz - 5, 'Reset Book', 'Ordered for the day it turns over: one 1 and four noughts. The 1 got away on the first morning. What is left has said 0000 at six ever since.',
           'By noon the counter says what it said before. We leave the table laid.', facing='south')
    k.stove(bx - 6, 1, cz + 2, 'east', 5).set(bx - 6, 1, cz + 3, 'barrel[facing=up]').set(bx - 5, 1, cz + 4, 'crafting_table').crates(bx + 4, 1, cz + 2, 5)
    for (x, z), wrap, bow in zip(((-5, -3), (-4, 3), (4, -4), (5, 1), (2, 5)), ('yellow', 'light_blue', 'lime', 'red', 'pink'), ('white', 'pink', 'yellow', 'white', 'yellow')):
        k.fill(bx + x, 8, cz + z, bx + x + 1, 9, cz + z + 1, wrap + '_wool').set(bx + x, 10, cz + z, bow + '_carpet').set(bx + x + 1, 10, cz + z + 1, bow + '_carpet').set(bx + x, 9, cz + z + 1, bow + '_wool')
    k.bed(bx - 5, 15, cz - 1, 'north', 'pink').bed(bx + 5, 15, cz + 1, 'north', 'white').bed(bx - 1, 15, cz + 5, 'west', 'yellow').set(bx - 4, 15, cz + 1, 'barrel[facing=up]').set(bx - 4, 16, cz + 1, 'white_candle[candles=2,lit=true]').set(bx + 5, 15, cz + 2, 'barrel[facing=up]').set(bx + 5, 16, cz + 2, 'flower_pot')
    for x in range(bx - 6, bx + 7):
        for z in range(cz - 6, cz + 7):
            if 2.6 < math.hypot(x - bx, z - cz) < 6.6 and k.empty(x, 22, z):
                k.set(x, 22, z, ('pink', 'yellow', 'white', 'light_blue', 'lime')[(x * 7 + z * 11 + x * z) % 5] + '_carpet')
    k.set(bx - 5, 22, cz - 2, 'air').loot(bx - 5, 22, cz - 2, 'east', kind='barrel').set(bx + 4, 22, cz - 3, 'barrel[facing=up]').set(bx + 5, 22, cz - 2, 'barrel[facing=up]').set(bx + 4, 23, cz - 3, 'lantern')
    k.set(bx + 4, 29, cz + 2, 'barrel[facing=up]').set(bx + 4, 30, cz + 2, 'lantern').set(bx - 4, 29, cz + 2, 'cauldron')
    for y in (6, 13, 20, 27):
        k.set(bx - 4, y, cz + (3 if y % 2 else -3), HANGING).set(bx + 4, y, cz + (-3 if y % 2 else 3), HANGING)
    # through the last nought and along the garland that is threaded through the others
    k.room(lambda p: np.maximum(np.maximum(sad(p, 1.15), p[0] - bx - 3.4), p[1] - 53), within=last_, wall='pink_wool', roof='pink_wool')
    lane = [(bx, 46, cz), (bx - 3, 46.5, cz), (bx - 5.4, 47.6, cz + 1), (bx - 5.6, 48, cz + 6.5), (82, 47.6, cz + 7.8), (75, 46, cz + 7.6), (70.6, 44.8, cz + 5), (68, 44, cz + 0.5), (66, 43.4, cz - 5), (62, 42, cz - 7.4), (55, 39.4, cz - 7.6), (50, 37.8, cz - 6), (46, 37, cz - 0.5),
            (44, 37.2, cz + 5), (40, 38.2, cz + 7.4), (33, 40.6, cz + 7.6), (28, 42.2, cz + 5.8), (24.5, 43, cz + 0.5)]
    k.trail(lane[:4], 2.4, 'pale_oak_slab', full='pale_oak_planks', clear=2)
    way_, n = [], 0
    for a, e in zip(lane[3:], lane[4:]):
        m = max(1, round(math.hypot(e[0] - a[0], e[2] - a[2]) / 1.5))
        way_ += [tuple(a[j] + (e[j] - a[j]) * i / m for j in range(3)) for i in range(m)]
    way_.append(lane[-1])
    pennants(k, way_[2:-2], ('yellow', 'light_blue', 'white', 'lime', 'red'))
    k.trail(way_, 3.9, 'pale_oak_slab', full='pale_oak_planks', rail='pale_oak_fence', clear=3)
    for i in range(9):
        for d in (-1, 0, 1):
            x, z = bx - 5.6 + d, cz + 2.5 + i * 0.6
            for y in (47, 48, 49):
                if k.says(round(x), y, round(z)).endswith('_fence'):
                    k.set(x, y, z, 'air')
    for x in range(20, 92):
        for z in range(cz - 11, cz + 12):
            for y in range(34, 50):
                said_ = k.says(x, y, z)
                if said_.startswith('pale_oak_') and not said_.endswith('fence'):
                    j = min(range(len(way_)), key=lambda j: (way_[j][0] - x) ** 2 + (way_[j][2] - z) ** 2 + (way_[j][1] - y) ** 2 * 0.2)
                    if j // 2 % 2:
                        k.set(x, y, z, said_.replace('pale_oak', 'bamboo'))
    k.rungs(bx, cz, 29, 45, 'north')
    # the last of them. There is a hole in it, and the string goes on inside
    pose, rule, foil = foils[0]
    belly = k.room(lambda p: np.maximum(rule(p, 0.72), pose(p)[1] + 6.4), within=foil, floor='pink_wool', wall='pink_wool', roof='pink_wool')
    k.fill(24, 34, 19, 24, 43, 19, 'white_wool').rungs(24, cz, 4, 42, 'south').air(24, 43, cz, 24, 46, cz)
    for x, z in ((22, cz + 1), (26, cz + 1), (22, cz - 1), (26, cz - 1), (23, cz + 2), (25, cz + 2)):
        y = next((y for y in range(46, 38, -1) if not k.empty(x, y, z)), None)
        if y and not k.says(x, y, z).endswith('fence'):
            k.set(x, y, z, 'white_wool')

    def rest(x, z, top=40):
        return next(y for y in range(top, 30, -1) if not k.empty(x, y, z)) + 1
    k.loot(20, rest(20, cz), cz, 'east').set(28, rest(28, cz), cz, 'lantern').set(21, rest(21, cz - 1), cz - 1, 'white_candle[candles=3,lit=true]')
    k.note(27, rest(27, cz + 1), cz + 1, 'Slow Leak', 'There is a hole in this one. We found it, put a chest behind it and said nothing.', 'If you hear a hiss, that is you.', facing='west')
    # where the one was
    gift(6, 20, 'red_wool', 'white_wool')
    k.lay(lambda p: string(p, [(6 + i * 0.75, 1, 20 - 2 + 3.2 * math.sin(i * 0.8) - i * 0.5) for i in range(18)], 0.7), 'white_wool', soft=True)
    k.chair(9, 1, 25, 'north', 'pale_oak_stairs').set(10, 1, 25, 'barrel[facing=up]').set(10, 2, 25, 'lantern')
    k.note(7, 1, 25, 'The 1', 'It went up at ten past six. You could still see it at lunch.', 'We keep the weight here in case it comes back for it.', facing='south')
    # the table. It is laid for everybody
    for x in range(32, 72):
        for z in (36, 37):
            k.set(x, 1, z, 'pale_oak_slab[type=top]')
            k.soft(x, 2, z, 'light_weighted_pressure_plate' if x % 2 == 0 else 'flower_pot' if (x + z) % 4 == 1 else 'air')
        if x % 2 == 0:
            k.chair(x, 1, 35, 'south', 'cherry_stairs').chair(x, 1, 38, 'north', 'cherry_stairs')
    for x, z in ((37, 36), (43, 37), (49, 36), (55, 37), (61, 36), (67, 37)):
        k.set(x, 2, z, 'cake')
    for x, z in ((35, 37), (41, 36), (47, 37), (53, 36), (59, 37), (65, 36)):
        k.set(x, 2, z, 'pink_candle[candles=4,lit=true]')
    k.fill(29, 1, 35, 30, 1, 38, 'red_wool').fill(28, 1, 35, 28, 6, 38, 'red_wool').fill(29, 1, 34, 30, 3, 34, 'pale_oak_planks').fill(29, 1, 39, 30, 3, 39, 'pale_oak_planks').fill(28, 1, 34, 28, 5, 34, 'pale_oak_planks').fill(28, 1, 39, 28, 5, 39, 'pale_oak_planks')
    k.note(33, 1, 40, 'Seating', 'Everybody has a place. The big one at the end is for the thumb.', 'The cakes are changed on Mondays.', facing='south')
    for x in (31, 72):
        k.fill(x, 1, 33, x, 8, 33, 'stripped_pale_oak_log[axis=y]')
    k.rope((31, 8, 33), (72, 8, 33), 2.2, 'pale_oak_fence')
    for i, x in enumerate(range(34, 71, 4)):
        y = next(y for y in range(9, 3, -1) if not k.empty(x, y, 33))
        k.set(x, y - 1, 33, HANGING)
        for q in (1, 2):
            y = next(y for y in range(9, 3, -1) if not k.empty(x + q, y, 33))
            k.set(x + q, y - 1, 33, ('yellow', 'light_blue', 'white', 'lime', 'red')[(i * 2 + q) % 5] + '_wool')
    # light on the foil, and what came out of the poppers
    for x in range(14, 100, 11):
        for y in (32, 46, 60):
            bathe(k, [(x, y, cz + 11), (x, y, cz - 11)], 13)
    dial(k, '4', (15, 44), 3.1)
    for x in range(W):
        for z in range(D):
            if k.block(x, 0, z) and k.empty(x, 1, z) and k.says(x, 0, z) != PAINT and (x * 31 + z * 57 + x * z * 3) % 23 == 0 and math.hypot(x - 52, (z - 36) * 1.6) < 44:
                k.set(x, 1, z, ('pink', 'yellow', 'light_blue', 'lime', 'white')[(x * 3 + z) % 5] + '_carpet')
    b = last(k, want=9, level=13)
    pockets(k, 'pink_wool')
    return b


# the press floor


def tuft(p, o, rows, wild, seed=0.0):
    """A brush head: a thing turned round its height whose hairs end where they like. rows as for lathe, wild how far they stray."""
    u, v, w = p[0] - o[0], p[1] - o[1], p[2] - o[2]
    a = np.arctan2(w, u)
    hair = np.sin(a * 17 + seed) * np.sin(v * 0.21 + a * 5) * 0.6 + np.sin(a * 41 + v * 0.13) * 0.4
    return lathe((u, v + hair * wild * 0.8, w), rows) - hair * wild * 0.5


def press_floor(c):
    W, H, D = 109, 110, 109
    b = c.build('clicker_press_floor', (W, H, D), 'the button the thumb comes down on, seventy blocks across and as red as it was, with the print of whoever pressed it last in the enamel. Somebody dusted it to see whose it is. '
                'Their brush stands behind it in its powder, as high as a church, and from up in its hair one can read the whole print. It fits everybody. Under the button are the two contacts that have never touched')
    k = Deep(b)
    X, Y, Z = k.places
    cx, cz, R, deck = 54, 66, 32.5, 8
    jz = 15
    far = np.hypot(X - cx, Z - cz)
    # the button and the collar it sits in
    red = shine(k, lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(0, R), (6.4, R), (7.4, R - 0.7), (8.4, R - 2)]), ('red_nether_bricks', 'nether_wart_block', RED, RED, 'red_wool'), blur=0.02, light=(-0.3, 1, 0.6), fill=RED)
    shine(k, lambda p: np.sqrt(((np.hypot(p[0] - cx, p[2] - cz) - 35.6) / 2.6) ** 2 + ((p[1] - 1.2) / 3.0) ** 2) * 2.6 - 2.6, CHROME, blur=0.02, soft=True)

    def print_(x, y, z):
        u, v = float(cx - x), float(z - cz)
        r = math.hypot(u, v)
        if r > R - 1.6:
            return None
        if (u / 22) ** 2 + ((v - 1) / 29) ** 2 > 1 or not bool(ridge(u, v, 3.7, 5.0, 38.0, 1.3)):
            return RED
        dusted = v < -17 + 3 * math.sin(u * 0.5) + 2 * math.sin(u * 1.3)
        return 'white_terracotta' if dusted else 'pink_terracotta'
    k.paint(red, 'up', print_)
    # under it: a room with springs, a wall of cards and the two contacts
    cellar = k.room(lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 29.6, np.abs(p[1] - 3.5) - 2.6), floor={'smooth_stone': 5, 'polished_andesite': 1}, wall='light_gray_concrete', roof='polished_andesite')
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        x, z = cx + 19 * math.cos(a), cz + 19 * math.sin(a)
        k.lay(lambda p, x=x, z=z: string(p, [(x + 2.3 * math.cos(q * 0.5), 0.6 + q * 0.17, z + 2.3 * math.sin(q * 0.5)) for q in range(35)], 0.75), 'light_blue_terracotta', soft=True)
        k.lay(lambda p, x=x, z=z: np.maximum(np.hypot(p[0] - x, p[2] - z) - 3.3, np.abs(p[1] - 6) - 0.4), STEEL, soft=True)
        k.lay(lambda p, x=x, z=z: np.maximum(np.hypot(p[0] - x, p[2] - z) - 3.3, np.abs(p[1]) - 0.4), DARK)
    k.lay(lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 4.2, np.abs(p[1] - 5) - 1.5), 'waxed_copper_block')
    k.lay(lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 5.4, np.abs(p[1] - 6) - 0.4), DARK)
    k.lay(lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 4.2, np.abs(p[1]) - 0.4), 'waxed_copper_block')
    k.lay(lambda p: np.maximum(np.abs(np.hypot(p[0] - cx, p[2] - cz) - 5.6) - 0.6, np.abs(p[1]) - 0.4), DARK)
    k.loot(cx, 1, cz, 'south')
    for i, a in enumerate(range(20, 380, 24)):
        q = math.radians(a)
        x, z = cx + 29 * math.cos(q), cz + 29 * math.sin(q)
        # one card for everybody they asked, and the same print on every one of them
        side = abs(math.cos(q)) > abs(math.sin(q))
        for u in range(-2, 3):
            for y in range(1, 7):
                at = (x, y, z + u) if side else (x + u, y, z)
                for d in range(-2, 4):
                    px, pz = (at[0] + d * math.copysign(1, math.cos(q)), at[2]) if side else (at[0], at[2] + d * math.copysign(1, math.sin(q)))
                    if not k.empty(px, y, pz):
                        k.set(px, y, pz, 'gray_concrete' if y in (1, 6) or abs(u) == 2 else 'red_terracotta' if (u, y) in ((0, 3), (-1, 5), (0, 5), (1, 5), (-1, 2), (1, 2)) else WHITE)
                        break
    k.note(cx + 7, 1, cz + 3, 'Cards', 'Fifteen people, fifteen cards, one print. Please do not mix them up.', 'What you are standing between has never touched. We measured the gap and it is one click.', facing='west')
    for a in range(0, 360, 36):
        q = math.radians(a)
        k.set(cx + 12 * math.cos(q), 6, cz + 12 * math.sin(q), HANGING).set(cx + 25 * math.cos(q), 6, cz + 25 * math.sin(q), HANGING)
    for a in (40, 130, 220, 310):
        q = math.radians(a)
        x, z = round(cx + 24 * math.cos(q)), round(cz + 24 * math.sin(q))
        k.shelves(x - 1, 1, z, 'south', 3, 2, 0.3).set(x + 2, 1, z, 'barrel[facing=up]')
    # up on it from three sides and in under it from two
    stone = 'polished_andesite'
    k.flight(cx - 3, 1, cz + 38, 'north', 8, 7, 'polished_andesite_stairs', under=stone)
    k.flight(cx + 38, 1, cz + 2, 'west', 8, 5, 'polished_andesite_stairs', under=stone)
    k.flight(cx - 38, 1, cz - 2, 'east', 8, 5, 'polished_andesite_stairs', under=stone)
    porch(k, cx + 28, 1, cz + 9, 'east', deep=11, floor='spruce_planks')
    porch(k, cx - 28, 1, cz + 10, 'west', deep=11, floor='spruce_planks')
    # the jar of powder and the camp of the people who dusted it
    jar = lambda p, m=0.0: lathe((p[0] - cx, p[1], p[2] - jz), [(0, 11.6 - m), (1.4, 12.3 - m), (24, 12.3 - m), (26, 11.4 - m), (27.4, 9.8 - m), (33, 9.8 - m)])
    k.lay(jar, 'light_gray_stained_glass')
    k.write(k.body(lambda p: np.maximum(jar(p, 1.0), p[1] - 8.4)).m, {'gray_wool': 4, 'black_wool': 3, 'gray_concrete': 2})
    k.write(k.body(lambda p: np.maximum(jar(p, 1.0), 8.6 - p[1])).m, 'air')
    for y in (0, 33):
        k.write(k.body(lambda p, y=y: np.maximum(jar(p), np.abs(p[1] - y) - 0.5)).m & ~k.body(lambda p: jar(p, 1.6)).m, WHITE)
    for y in (29, 31):
        k.lay(lambda p, y=y: ring((p[0] - cx, p[1] - y, p[2] - jz), 10.2, 0.8), WHITE, soft=True)
    said = words('DUST', BLACK)
    whole_ = k.body(jar)
    k.paint(whole_, 'south', lambda x, y, z: None if not 15 <= y <= 22 or abs(x - cx) > 9 else said(x - cx + 0.5, y - 16) or (RED if y in (15, 22) else WHITE))
    k.fill(cx - 2, 8, jz + 9, cx + 2, 8, cz - 30, 'spruce_planks').air(cx - 1, 9, jz + 9, cx + 1, 11, cz - 30)
    for z in range(jz + 13, cz - 31):
        k.set(cx - 2, 9, z, 'spruce_fence').set(cx + 2, 9, z, 'spruce_fence')
    # the brush: a handle with a winding stair in it, a ferrule and the hair
    wood = ('spruce_planks', 'oak_planks', 'stripped_oak_wood[axis=y]', 'stripped_oak_wood[axis=y]', 'stripped_birch_wood[axis=y]')
    shine(k, lambda p: lathe((p[0] - cx, p[1], p[2] - jz), [(6, 4.4), (11, 4.8), (16, 4.4), (24, 3.9), (46, 3.7), (58, 4.4), (64, 5.0), (66, 4.6)]), wood, light=(-0.6, 0.2, 0.8), blur=0.05)
    shine(k, lambda p: lathe((p[0] - cx, p[1], p[2] - jz), [(65, 5.6), (75, 6.2)]), CHROME, light=(-0.6, 0.3, 0.8), blur=0.02)
    for y in (67, 73):
        k.lay(lambda p, y=y: ring((p[0] - cx, p[1] - y, p[2] - jz), 6.0, 0.8), BRASS)
    o = (cx, 0, jz)

    def hair(x, y, z):
        a = math.atan2(z - jz, x - cx)
        s = math.sin(a * 17 + 0.9 * math.sin(y * 0.13)) + 0.6 * math.sin(a * 41 + y * 0.09)
        if y + s * 2.6 > 101:
            return 'gray_wool' if s > -0.4 else 'black_wool'
        return 'light_gray_wool' if s > 0.75 else 'bone_block[axis=y]' if s < -0.9 else 'white_wool'
    plume = k.lay(lambda p: tuft(p, o, [(74, 5.4), (79, 6.8), (85, 9.4), (91, 12.4), (96, 14.2), (100, 14.0), (103, 12.2), (106, 8.6), (108, 4.0)], 1.9), hair)
    k.room(lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - jz) - 7.6, np.abs(p[1] - 92.5) - 3.6), within=plume, floor='spruce_planks')
    k.fill(cx - 3, 88, jz + 6, cx + 3, 88, jz + 16, 'spruce_planks').air(cx - 3, 89, jz + 6, cx + 3, 92, jz + 16)
    for x in range(cx - 3, cx + 4):
        k.set(x, 89, jz + 16, 'spruce_fence')
    for z in range(jz + 11, jz + 17):
        k.set(cx - 3, 89, z, 'spruce_fence').set(cx + 3, 89, z, 'spruce_fence')
    k.set(cx - 3, 90, jz + 16, 'lantern').set(cx + 3, 90, jz + 16, 'lantern')
    k.spiral(cx, jz, 9, 88, 'birch_slab', 'stripped_spruce_log[axis=y]')
    k.air(cx + 2, 9, jz, cx + 5, 11, jz + 1).set(cx + 5, 12, jz, 'spruce_planks')
    for i, y in enumerate(range(18, 62, 8)):
        k.pierce(cx, y, jz + (3 if i % 2 else -3), 'south' if i % 2 else 'north', 1, 2, 'glass')
    k.loot(cx - 6, 89, jz - 2, 'east').bench(cx + 3, 89, jz - 5, 'south', 3).set(cx - 5, 89, jz - 4, 'barrel[facing=up]').set(cx - 5, 90, jz - 4, 'lantern').set(cx + 6, 89, jz + 2, 'barrel[facing=up]').set(cx + 6, 90, jz + 2, 'white_candle[candles=3,lit=true]')
    k.note(cx - 2, 89, jz + 14, 'From Up Here', 'From up here you can read the whole of it. It is mine.', 'He was up here on Tuesday. He says it is his.', facing='north')
    # what they live on, all of it on the powder
    k.bed(cx - 9, 9, jz + 1, 'north', 'red').bed(cx - 9, 9, jz + 4, 'north', 'gray').bed(cx - 6, 9, jz + 8, 'east', 'white').set(cx - 10, 9, jz + 5, 'barrel[facing=up]').set(cx - 8, 9, jz + 6, 'barrel[facing=up]').set(cx - 8, 10, jz + 6, 'lantern')
    k.desk(cx + 2, 9, jz - 9, 'north', 4, 'dark_oak', ('brewing_stand', 'white_candle[candles=3,lit=true]', 'air', 'flower_pot')).shelves(cx - 6, 9, jz - 8, 'south', 3, 3, 0.2)
    k.note(cx + 6, 9, jz - 6, 'Dusting', 'We dusted it to find out whose thumb it is. It came out very clear.', 'It is mine. It is also hers and the driver\'s. It fits everybody we have tried.', facing='south')
    k.stove(cx + 9, 9, jz + 1, 'west', 0).set(cx + 9, 9, jz + 2, 'barrel[facing=up]').set(cx + 9, 9, jz - 1, 'crafting_table').set(cx + 9, 10, jz + 2, 'flower_pot').loot(cx + 7, 9, jz + 7, 'west', kind='barrel')
    k.table(cx + 4, 9, jz + 6, 2, 1, 'spruce', (None,)).set(cx + 4, 10, jz + 6, 'white_candle[candles=3,lit=true]').chair(cx + 4, 9, jz + 7, 'north')
    for x, z in ((-8, -5), (7, -4), (-6, 6), (7, 3), (0, -7)):
        k.lamp(cx + x, 9, jz + z, 3, 'dark_oak_fence', foot='polished_blackstone_wall')
    k.rug(cx + 2, jz - 8, cx + 5, jz - 6, 9, 'red', 'white').rug(cx - 9, jz + 2, cx - 6, jz + 3, 9, 'gray')
    # the glass they read it with. What is in it now is the same print, only nearer
    lx, ly, lz, dx, dy = 77.5, 19.0, 13.0, 0.758, -0.652
    shine(k, lambda p: ring((p[0] - lx, p[1] - ly, p[2] - lz), 10.2, 1.7, 'z'), ('brown_terracotta', 'yellow_terracotta', 'polished_sulfur', 'gold_block', 'gold_block'), light=(-0.4, 0.8, 0.5))
    k.lay(lambda p: np.maximum(np.hypot(p[0] - lx, p[1] - ly) - 9.4, np.abs(p[2] - lz) - 0.5), lambda x, y, z: 'red_stained_glass' if bool(ridge(float(x - lx), float(y - ly), 5.4, -3.0, 60.0, 1.2)) else 'white_stained_glass', soft=True)
    shine(k, lambda p: rod(p, (lx + dx * 13, ly + dy * 13, lz), (lx + dx * 27.5, ly + dy * 27.5, lz), 2.0, 2.8), ('black_concrete', 'black_concrete', 'polished_blackstone', 'polished_deepslate'), light=(-0.4, 0.8, 0.5))
    k.lay(lambda p: bar(p, (lx + dx * 11, ly + dy * 11, lz), (lx + dx * 14, ly + dy * 14, lz), 2.6), 'gold_block')
    # the lid of the jar, where they put it down. They eat in it
    vx, vz = 21, 16
    lid = lambda p, m=0.0: np.maximum(np.hypot(p[0] - vx, p[2] - vz) - 12.2 + m - 0.7 * (np.cos(np.arctan2(p[2] - vz, p[0] - vx) * 36) > 0) * (m == 0), np.abs(p[1] - 2.5) - 2.5)
    k.lay(lid, lambda x, y, z: DARK if y == 5 else BLACK)
    k.cut(lambda p: np.maximum(lid(p, 1.8), 1.6 - p[1]))
    k.write(k.body(lambda p: np.maximum(lid(p, 1.8), np.abs(p[1] - 1) - 0.4)).m, 'white_terracotta')
    k.flight(vx - 1, 1, vz + 13, 'north', 1, 3, 'polished_andesite_stairs').air(vx - 1, 2, vz + 10, vx + 1, 5, vz + 13).fill(vx - 1, 1, vz + 10, vx + 1, 1, vz + 12, stone)
    k.table(vx - 4, 2, vz - 1, 8, 2, 'spruce', (None,), 'spruce_stairs').set(vx - 3, 3, vz, 'white_candle[candles=4,lit=true]').set(vx, 3, vz - 1, 'cake').set(vx + 2, 3, vz, 'flower_pot')
    k.stove(vx - 8, 2, vz - 4, 'east', 0).set(vx - 8, 2, vz - 3, 'barrel[facing=up]').set(vx - 8, 2, vz - 2, 'water_cauldron[level=3]').crates(vx + 6, 2, vz - 6, 6)
    k.lamp(vx - 7, 2, vz + 6, 4, 'dark_oak_fence', foot='polished_blackstone_wall').lamp(vx + 7, 2, vz + 6, 4, 'dark_oak_fence', foot='polished_blackstone_wall')
    # a scale beside it, for the photograph
    for z in range(38, 97):
        for x in range(4, 9):
            k.set(x, 0, z, DARK if (z - 38) % 2 == 0 and x - 4 < (5 if (z - 38) % 10 == 0 else 2) else PAINT)
    k.note(cx + 6, 1, cz + 38, 'Press Log', 'The thumb comes down once a minute. We have timed it. It does not care that we have timed it.',
           'Stand on the red and you will feel it a moment before it lands. Everything on the floor turns a little afterward. That is all it is for.', facing='south')
    k.lair((cx, deck + 1, cz), (cx, deck + 1, cz + 24))
    for x, z in ((cx - 6, cz + 39), (cx - 38, cz + 5), (cx - 38, cz - 5), (cx + 38, cz + 5), (cx + 38, cz - 5)):
        k.lamp(x, 1, z, 4, 'dark_oak_fence', foot='polished_blackstone_wall')
    # light: over the floor, on the hair and on the stick
    for x in range(-24, 25, 12):
        for z in range(-24, 25, 12):
            if math.hypot(x, z) < 29:
                bathe(k, [(cx + x, 16, cz + z)], 14)
    for a in range(0, 360, 60):
        q = math.radians(a + 30)
        bathe(k, [(cx + r * math.cos(q), y, jz + r * math.sin(q)) for r, y in ((9, 38), (9, 52), (11, 70), (16, 86), (17, 100))], 13)
    dial(k, '8', (95, 96), 4.4)
    b = last(k, want=9, level=13)
    pockets(k, SHELL)
    return b


# all of them


def draw(c):
    for place in (the_counter, pawl_house, spring_works, reset_shed, press_floor):
        place(c)
