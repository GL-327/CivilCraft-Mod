"""The workbench for the places of the five deep copies: Under the Bed, Spyhole, Seafront, Flashbulb and Numbered.

What stands in them is one small thing seen from very close, so most of it is round, leans or is printed on. A rule takes three arrays (x, y, z) and gives how far each place is outside a
thing: 0 and less is in. Rules are joined with np.minimum, cut with np.maximum(a, -b) and melted together with melt(). A thing is laid down full and its rooms are cut out of it after that, so
nothing is hollow by accident. A Pose turns a thing any way, and Paint puts a picture or letters on it in its own measure.

last(k) is the last line of every drawing. It drops crumbs, hangs lamps on chains that were drawn too short, takes away what would fall off in the game and puts light nobody can see into the
corners of rooms the lamps do not reach."""

import math

import numpy as np

import craft
from craft import BACK, DIRS, LEFT, RIGHT, whole  # noqa: F401
from joinery import LETTERS
from places_hangingsea import tidy
from places_kilnworld import Potter

TAU = math.tau
CHAIN, HANGING = 'iron_chain[axis=y]', 'lantern[hanging=true]'
LIT = {'lantern': 15, 'soul_lantern': 10, 'sea_lantern': 15, 'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15, 'glowstone': 15, 'shroomlight': 15, 'campfire': 15, 'soul_campfire': 10,
       'end_rod': 14, 'torch': 14, 'wall_torch': 14, 'jack_o_lantern': 15, 'beacon': 15, 'conduit': 15, 'crying_obsidian': 10, 'magma_block': 3, 'lava': 15}
#: Words in the name of a block that lets light through.
SHEER = {'glass', 'pane', 'bars', 'chain', 'fence', 'door', 'trapdoor', 'sign', 'lantern', 'ladder', 'carpet', 'rod', 'candle', 'banner', 'rail', 'button', 'plate', 'lectern', 'pot', 'bell', 'cobweb',
         'scaffolding', 'head', 'skull', 'lever', 'leaves', 'water', 'cauldron', 'chest', 'campfire', 'bed', 'cake', 'hook', 'cluster', 'bud', 'anvil', 'hopper', 'grindstone', 'stonecutter', 'azalea', 'slime',
         'honey', 'shelf', 'snow', 'grate', 'fire', 'vine', 'vines', 'lichen', 'coral', 'fan', 'roots', 'web'}
#: Blocks of a copy that give light themselves, by their name in the drawing, with how much.
GLOWS = {'underbed_light': 13}
SOILS = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'mud', 'muddy_mangrove_roots', 'mycelium', 'pale_moss_block')


# rules

def box(p, a, b, c, r=0.0):
    """A box of half sizes a, b, c with its edges rounded off by r."""
    q = [np.abs(v) - h + r for v, h in zip(p, (a, b, c))]
    out = np.sqrt(np.maximum(q[0], 0) ** 2 + np.maximum(q[1], 0) ** 2 + np.maximum(q[2], 0) ** 2)
    return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def ball(p, a, b=None, c=None):
    """An egg with half axes a, b and c, or a ball."""
    b, c = b or a, c or a
    return (np.sqrt((p[0] / a) ** 2 + (p[1] / b) ** 2 + (p[2] / c) ** 2) - 1) * min(a, b, c)


def rod(p, a, b, r, r2=None):
    """A round bar from a to b with round ends. r2 is its radius at b."""
    d = [b[i] - a[i] for i in range(3)]
    t = np.clip(sum((p[i] - a[i]) * d[i] for i in range(3)) / (sum(v * v for v in d) or 1e-9), 0, 1)
    return np.sqrt(sum((p[i] - a[i] - d[i] * t) ** 2 for i in range(3))) - (r if r2 is None else r + (r2 - r) * t)


def bar(p, a, b, r, r2=None):
    """The same with flat ends."""
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d)) or 1e-9
    t = sum((p[i] - a[i]) * d[i] for i in range(3)) / n
    far = np.sqrt(np.maximum(0, sum((p[i] - a[i]) ** 2 for i in range(3)) - t * t))
    return np.maximum(far - (r if r2 is None else r + (r2 - r) * np.clip(t / n, 0, 1)), np.maximum(-t, t - n))


def lathe(p, rows):
    """A thing turned round its own height: rows give (height, radius) from the foot up."""
    h, r = [q[0] for q in rows], [q[1] for q in rows]
    return np.maximum(np.hypot(p[0], p[2]) - np.interp(p[1], h, r), np.maximum(h[0] - p[1], p[1] - h[-1]))


def ring(p, wide, r, axis='y'):
    """A ring: wide from its middle to the middle of its round section. axis is what goes through its hole."""
    u, v, w = {'y': (0, 2, 1), 'x': (1, 2, 0), 'z': (0, 1, 2)}[axis]
    return np.sqrt((np.hypot(p[u], p[v]) - wide) ** 2 + p[w] ** 2) - r


def string(p, points, r, r2=None):
    """A round line through some marks that thins from r to r2."""
    n, best = len(points) - 1, None
    for i in range(n):
        one = rod(p, points[i], points[i + 1], *((r, r) if r2 is None else (r + (r2 - r) * i / n, r + (r2 - r) * (i + 1) / n)))
        best = one if best is None else np.minimum(best, one)
    return best


def outline(points, u, v):
    """Which places lie inside a flat outline."""
    u, v = np.broadcast_arrays(u, v)
    odd, j = np.zeros(u.shape, bool), len(points) - 1
    for i in range(len(points)):
        (x0, y0), (x1, y1) = points[i], points[j]
        if y0 != y1:
            odd ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0) * (v - y0) / (y1 - y0) + x0)
        j = i
    return odd


def plate(points, u, v, w, half):
    """A plate cut to an outline in u and v, with half its thickness in w."""
    return np.maximum(np.where(outline(points, u, v), -1.0, 1.0), np.abs(w) - half)


def bent(points, n=6, closed=False):
    """A line through some marks that bends softly, in as many measures as the marks have."""
    m, out = len(points), []
    for i in range(m if closed else m - 1):
        a, b, c, d = ((points[(i + j) % m] if closed else points[min(m - 1, max(0, i + j))]) for j in (-1, 0, 1, 2))
        for q in range(n):
            t = q / n
            out.append(tuple(0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in range(len(b))))
    return out if closed else out + [tuple(points[-1])]


def meet(*rules):
    """What every one of some rules says yes to."""
    out = rules[0]
    for one in rules[1:]:
        out = np.maximum(out, one)
    return out


def join(*rules):
    """What any one of them says yes to."""
    out = rules[0]
    for one in rules[1:]:
        out = np.minimum(out, one)
    return out


def melt(d, e, k=2.0):
    """Two rules joined the way wet clay joins."""
    h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1)
    return e + (d - e) * h - k * h * (1 - h)


def waves(x, y, z, size=1.0):
    """A number from about -1 to 1 that changes slowly from place to place, for patches and stains."""
    m = np if any(isinstance(v, np.ndarray) for v in (x, y, z)) else math
    x, y, z = x / size, y / size, z / size
    return (m.sin(x * 0.73 + z * 0.39 + 1.1) * m.cos(y * 0.57 - z * 0.63) + m.sin(y * 0.43 + x * 0.31 - 1.7) * m.cos(z * 0.81 + 0.9) + m.sin((x + y + z) * 0.29 + 0.4)) / 2.2


class Pose:
    """Where a thing stands and how it is turned: yaw about its own height, then pitch tips its top towards +z and roll its top towards +x, in degrees. Called with places of the world it gives them
    in the thing's own measure, and out() takes one back."""

    def __init__(self, o, yaw=0.0, pitch=0.0, roll=0.0):
        a, b, c = (math.radians(v) for v in (yaw, pitch, roll))
        turn = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
        tip = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        lean = np.array([[math.cos(c), math.sin(c), 0], [-math.sin(c), math.cos(c), 0], [0, 0, 1]])
        self.o, self.m = tuple(o), (lean @ tip @ turn).tolist()

    def __call__(self, p):
        q = [p[i] - self.o[i] for i in range(3)]
        return tuple(self.m[0][i] * q[0] + self.m[1][i] * q[1] + self.m[2][i] * q[2] for i in range(3))

    def out(self, u, v, w):
        return tuple(self.o[i] + self.m[i][0] * u + self.m[i][1] * v + self.m[i][2] * w for i in range(3))


def art(rows, key, size=1, middle=True):
    """A picture given in rows from the top down as a function of (across, up) that names a block or None. Across runs to the right of somebody who looks at it, from its middle, up from its foot."""
    rows = rows.split('|') if isinstance(rows, str) else rows
    wide, high = max(len(row) for row in rows), len(rows)

    def look(u, v):
        i, j = math.floor(u / size + (wide / 2 if middle else 0)), high - 1 - math.floor(v / size)
        return key.get(rows[j][i]) if 0 <= j < high and 0 <= i < len(rows[j]) else None
    look.wide, look.high = wide * size, high * size
    return look


def words(text, ink, size=1, gap=1):
    """The same for a line of letters five high."""
    rows = ['' for _ in range(5)]
    for ch in text:
        for j, row in enumerate(LETTERS[ch].split()):
            rows[j] += row + '.' * gap
    return art([row[:-gap] for row in rows], {'#': ink}, size)


def turned(look):
    """The same picture on a thing that was put down the wrong way up."""
    def other(u, v):
        return look(-u, look.high - v)
    other.wide, other.high = look.wide, look.high
    return other


def sketch(wide, high, *strokes):
    """A drawing in crayon. Each stroke is an ink and the marks it runs through, (across, down) from the upper left corner, or one mark of three numbers for a ring with its width."""
    dots = {}
    for ink, *marks in strokes:
        if len(marks[0]) == 3:
            x, y, r = marks[0]
            marks = [(x + math.cos(i * TAU / 24) * r, y + math.sin(i * TAU / 24) * r) for i in range(25)]
        for a, b in zip(marks, marks[1:] or marks):
            n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 1.5))
            for i in range(n + 1):
                dots[round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)] = ink

    def look(u, v):
        return dots.get((math.floor(u + wide / 2), high - 1 - math.floor(v)))
    look.wide, look.high = wide, high
    return look


# the workbench

class Body:
    """The cells of a solid. has() asks for one, deep(n) is what is left without its n outer courses, and bodies are joined with | and cut with -."""

    def __init__(self, m):
        self.m = m

    def has(self, x, y, z):
        return all(0 <= v < s for v, s in zip((x, y, z), self.m.shape)) and bool(self.m[x, y, z])

    def deep(self, n=1):
        m = self.m
        for _ in range(n):
            m = _inner(m)
        return Body(m)

    def __or__(self, other):
        return Body(self.m | other.m)

    def __and__(self, other):
        return Body(self.m & other.m)

    def __sub__(self, other):
        return Body(self.m & ~other.m)

    def cells(self):
        return [tuple(q) for q in np.argwhere(self.m).tolist()]


def _inner(m):
    """What of a mask has a neighbour on all six sides. Under the ground everything counts as full."""
    q = np.pad(m, 1)
    q[:, 0, :] = True
    return m & q[2:, 1:-1, 1:-1] & q[:-2, 1:-1, 1:-1] & q[1:-1, 2:, 1:-1] & q[1:-1, :-2, 1:-1] & q[1:-1, 1:-1, 2:] & q[1:-1, 1:-1, :-2]


class Deep(Potter):
    """The mason's kit with solids, trails, print and light."""

    def __init__(self, build, grain=(2.7, 1.7)):
        super().__init__(build, grain)
        self._known, self._kept = {}, []
        self.places = tuple(np.ogrid[0:self.size[0], 0:self.size[1], 0:self.size[2]][i].astype(float) for i in range(3))

    def r(self, block):
        if isinstance(block, str) and block.endswith('_leaves'):
            block += '[persistent=true]'
        key = block if isinstance(block, str) else id(block)
        if key not in self._known:
            self._known[key] = super().r(block)
            self._kept.append(block)
        return self._known[key]

    def loot(self, x, y, z, *more, **named):
        return super().loot(round(x), round(y), round(z), *more, **named)

    def note(self, x, y, z, *more, **named):
        return super().note(round(x), round(y), round(z), *more, **named)

    # solids

    def body(self, rule):
        """The cells a rule says yes to."""
        got = rule(self.places)
        return Body(np.broadcast_to(got if got.dtype == bool else got <= 0, self.size).copy())

    def write(self, m, block, soft=False):
        """Sets every cell of a mask. block may be a function of the place that names one, or None to leave it."""
        grid, own = self.b.grid, callable(block)
        role = None if own else self.r(block)
        for at in np.argwhere(m).tolist():
            at = tuple(at)
            if soft and grid.get(at) not in (None, 'air'):
                continue
            if own:
                what = block(*at)
                if what is None:
                    continue
                role = self.r(what)
            grid[at] = role if isinstance(role, str) else self.pick(*at, role)
        return self

    def lay(self, rule, skins, fill=None, slab=None, soft=False):
        """Lays a solid down with a skin for each of its outer courses, the first outside, and fill in its middle. With one skin and no fill it is all of that. slab, a kind of slab or a function of
        the place, softens the tops of what is round. Returns its Body."""
        got = rule if isinstance(rule, Body) else self.body(rule)
        many = isinstance(skins, (list, tuple)) and fill is not None or isinstance(skins, tuple)
        if not many and fill is None:
            self.write(got.m, skins, soft)
        else:
            left = got.m
            for skin in skins if isinstance(skins, tuple) else [skins]:
                inner = _inner(left)
                self.write(left & ~inner, skin, soft)
                left = inner
            if fill is not None:
                self.write(left, fill, soft)
        if slab and not isinstance(rule, Body):
            half = self.body(lambda p: rule((p[0], p[1] - 0.35, p[2])))
            over = half.m & ~got.m
            over[:, 1:, :] &= got.m[:, :-1, :]
            over[:, 0, :] = False

            def top(x, y, z):
                kind = slab(x, y, z) if callable(slab) else slab
                return '%s[type=bottom]' % kind if kind else None
            self.write(over, top, soft=True)
        return got

    def cut(self, rule, what='air'):
        """Takes a solid away."""
        got = rule if isinstance(rule, Body) else self.body(rule)
        self.write(got.m, what)
        return got

    def room(self, rule, within=None, floor=None, wall=None, roof=None):
        """Cuts a room out of the full. rule is a rule, or a box of six numbers. within is a Body it has to stay in. What it is cut out of gets a floor, walls and a roof of its own."""
        if isinstance(rule, tuple):
            m = np.zeros(self.size, bool)
            x0, y0, z0, x1, y1, z1 = rule
            m[max(0, x0):x1 + 1, max(0, y0):y1 + 1, max(0, z0):z1 + 1] = True
        else:
            m = self.body(rule).m
        if within is not None:
            m &= within.m
        self.write(m, 'air')
        q = np.pad(m, 1)
        for block, shifts in ((wall, ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))), (roof, ((0, 1, 0),)), (floor, ((0, -1, 0),))):
            if block is None:
                continue
            rim = np.zeros(q.shape, bool)
            for d in shifts:
                rim |= np.roll(q, d, (0, 1, 2))
            for at in np.argwhere(rim & ~q).tolist():
                at = tuple(v - 1 for v in at)
                if self.b.grid.get(at) not in (None, 'air') and all(0 <= at[i] < self.size[i] for i in range(3)):
                    self.set(*at, block(*at) or self.says(*at) if callable(block) else block)
        return Body(m)

    def pierce(self, x, y, z, way, w=1, h=2, glass=None, back=0, far=14, trim=None):
        """An opening from a room outwards: every line of it runs along way through what is solid until it comes out. The middle of its foot is at x, y, z, in the room or in its wall. glass stands
        back blocks behind the outer face, without it the way is clear. trim goes round it on the outer face."""
        a0, rim = -((w - 1) // 2), set()
        for i in range(a0, a0 + w):
            for j in range(h):
                line = []
                for d in range(far):
                    dx, dz = self.way(way, d, i)
                    at = x + dx, y + j, z + dz
                    if self.empty(*at):
                        if line:
                            break
                        continue
                    line.append(at)
                for n, at in enumerate(reversed(line)):
                    self.set(*at, glass if glass and n == min(back, len(line) - 1) else 'air')
                if trim and line:
                    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        if not (a0 <= i + di < a0 + w and 0 <= j + dj < h):
                            dx, dz = self.way(way, 0, di)
                            rim.add((line[-1][0] + dx, line[-1][1] + dj, line[-1][2] + dz))
        for at in rim:
            if not self.empty(*at):
                self.set(*at, trim)
        return self

    def says(self, x, y, z):
        """The block at a place as it was written, or '' for none."""
        role = self.b.grid.get((x, y, z))
        return '' if role in (None, 'air') else self.b.palette[role].replace('minecraft:', '').replace('civilcraft:', 'cc:')

    # ways

    def trail(self, points, wide, slab, full=None, under=None, deep=1, clear=3, rail=None, every=1, soft=False):
        """A way through marks (x, y, z) in half steps, y being how high feet stand on it. slab is a kind of slab, full the block for whole heights, under what goes below it, deep courses. rail
        stands on both edges. Legs that run over each other keep three blocks apart."""
        full = full or craft.full(slab)
        half = wide / 2
        lanes = {}
        gone = 0.0
        for a, b in zip(points, points[1:]):
            dx, dz = b[0] - a[0], b[2] - a[2]
            n = math.hypot(dx, dz)
            if n < 1e-6:
                continue
            for x in range(math.floor(min(a[0], b[0]) - half) - 1, math.ceil(max(a[0], b[0]) + half) + 2):
                for z in range(math.floor(min(a[2], b[2]) - half) - 1, math.ceil(max(a[2], b[2]) + half) + 2):
                    t = min(1.0, max(0.0, ((x - a[0]) * dx + (z - a[2]) * dz) / (n * n)))
                    off = math.hypot(x - a[0] - dx * t, z - a[2] - dz * t)
                    if off > half + 0.05:
                        continue
                    h = a[1] + (b[1] - a[1]) * t
                    spots = lanes.setdefault((x, z), [])
                    near = next((q for q in spots if abs(q[0] - h) < 2.6), None)
                    if near is None:
                        spots.append([h, off])
                    elif off < near[1]:
                        near[0], near[1] = h, off
            gone += n
        steps = [(x, z, round(h * 2), off) for (x, z), spots in lanes.items() for h, off in spots]
        for x, z, h, off in steps:
            y = h // 2
            if not soft:
                self.air(x, y + (h % 2), z, x, y + clear, z)
        for x, z, h, off in steps:
            y = h // 2 if h % 2 else h // 2 - 1
            if y < 0:
                continue
            self.set(x, y, z, '%s[type=bottom]' % slab if h % 2 else full)
            if under:
                for j in range(1, deep + 1):
                    if y - j >= 0:
                        self.soft(x, y - j, z, under)
        if rail:
            for x, z, h, off in steps:
                if off > half - 0.9 and (x + z) % every == 0:
                    y = h // 2 if h % 2 else h // 2 - 1
                    self.set(x, y, z, full).soft(x, y + 1, z, rail)
        return self

    def coil(self, mid, wide, y0, y1, a0, slab, within=None, turn=1, deep=1.6, clear=3):
        """A way in half steps that winds up a round thing from standing height y0 to y1. mid(y) is its middle (x, z) and wide(y) how far out it runs; it is deep blocks across, inwards. within is the
        Body it has to stay in."""
        a, y, seen = a0, y0, {}
        while y <= y1 + 1e-6:
            r = max(0.8, wide(y))
            for q in np.arange(0, deep + 0.01, 0.5):
                if r - q < 0.4:
                    break
                cx, cz = mid(y)
                at = math.floor(cx + (r - q) * math.cos(a) + 0.5), math.floor(cz + (r - q) * math.sin(a) + 0.5)
                h = round(y * 2)
                if within is None or within.has(at[0], h // 2, at[1]):
                    old = seen.get(at)
                    if old is None or h - old > 4:
                        seen[at] = h
                        cell = h // 2 if h % 2 else h // 2 - 1
                        self.set(at[0], cell, at[1], '%s[type=%s]' % (slab, 'bottom' if h % 2 else 'top'))
                        for d in range(1, clear + 1):
                            if (within is None or within.has(at[0], cell + d, at[1])) and h // 2 + d <= y1 + 3:
                                self.set(at[0], cell + d, at[1], 'air')
            a += turn * 0.25 / r
            y += 0.125
        return self

    def rungs(self, x, z, y0, y1, facing, back=None):
        """A ladder with something whole behind every rung of it. back is laid where nothing whole stands."""
        dx, dz = DIRS[BACK[facing]]
        for y in range(y0, y1 + 1):
            if back and not self.block(x + dx, y, z + dz):
                self.set(x + dx, y, z + dz, back)
            self.set(x, y, z, 'ladder[facing=%s]' % facing)
        return self

    # on faces

    def paint(self, body, way, look):
        """Paints what a body shows to somebody who stands on the side way of it, one of the four winds or up: look(x, y, z) names a block or None for the first cell of every line, and what has been
        cut away stays away."""
        axis, front = {'east': (0, True), 'west': (0, False), 'up': (1, True), 'down': (1, False), 'south': (2, True), 'north': (2, False)}[way]
        m = np.moveaxis(body.m if isinstance(body, Body) else body, axis, 0)
        first = (m.shape[0] - 1 - m[::-1].argmax(0)) if front else m.argmax(0)
        for a, b in np.argwhere(m.any(0)).tolist():
            at = [a, b]
            at.insert(axis, int(first[a, b]))
            what = None if self.empty(*at) else look(*at)
            if what:
                self.set(*at, what)
        return self

    def show(self, look, x, y, z, way, deep=1, board=None, rim=0):
        """Puts a picture of art() or words() on an upright face that looks way. x, z is the middle of its foot and y its lowest course. board fills what the picture leaves, rim blocks further out."""
        dx, dz = DIRS[RIGHT[BACK[way]]]
        ix, iz = DIRS[BACK[way]]
        for i in range(-rim, look.wide + rim):
            for j in range(-rim, look.high + rim):
                what = look(i + 0.5 - look.wide / 2, j + 0.5) or board
                if what:
                    u = i - (look.wide - 1) / 2
                    for d in range(deep):
                        self.set(math.floor(x + dx * u + ix * d + 0.5), y + j, math.floor(z + dz * u + iz * d + 0.5), what)
        return self

    def tag(self, x, y, z, way, text, w=9, h=5, ink='black_concrete', card='white_concrete', cord=None):
        """A paper label on an upright face that looks way, with a hole in its narrow end and its number."""
        dx, dz = DIRS[RIGHT[BACK[way]]]
        for i in range(w):
            for j in range(h):
                if (i == 0 and j in (0, h - 1)):
                    continue
                u = i - (w - 1) / 2
                self.set(math.floor(x + dx * u + 0.5), y + j, math.floor(z + dz * u + 0.5), 'red_concrete' if i == 1 and j == h // 2 else card)
        if text:
            look = words(text, ink)
            self.show(look, x + dx, y + (h - 5) // 2, z + dz, way)
        return self

    def rope(self, a, b, sag, block, r=0.0, soft=False):
        """A cord that hangs between two marks."""
        n = max(2, int(math.dist(a, b) / 2))
        marks = [tuple(a[i] + (b[i] - a[i]) * j / n - (math.sin(j / n * math.pi) * sag if i == 1 else 0) for i in range(3)) for j in range(n + 1)]
        if r > 0.6:
            self.lay(lambda p: string(p, marks, r), block, soft=soft)
        else:
            for one, two in zip(marks, marks[1:]):
                m = max(1, int(max(abs(two[i] - one[i]) for i in range(3)) * 1.6))
                for j in range(m + 1):
                    (self.soft if soft else self.set)(*(one[i] + (two[i] - one[i]) * j / m for i in range(3)), block)
        return self

    def land(self, mix, reach=None, seed=0.4, depth=5.0, y=0, keep=None):
        """The ground round a place, with a rim that wanders. reach(x, z) is 0 in the middle and 1 at the rim, a rounded box by default."""
        sx, _, sz = self.size
        for x in range(sx):
            for z in range(sz):
                if reach:
                    d = (1 - reach(x, z)) * min(sx, sz) / 2
                else:
                    ex, ez = min(x, sx - 1 - x), min(z, sz - 1 - z)
                    d = min(ex, ez, depth * 2 - math.hypot(max(0, depth * 2 - ex), max(0, depth * 2 - ez)))
                d += depth * (0.4 * math.sin(x * 0.31 + seed) * math.cos(z * 0.27 + seed * 2) + 0.25 * math.sin((x + z) * 0.53 + seed)) - depth * 0.45
                if d > 0 and (keep is None or keep(x, z)) and self.b.grid.get((x, y, z)) is None:
                    self.set(x, y, z, mix)
        return self

    # what holds what

    def block(self, x, y, z):
        """Whether a whole block that a ladder or a lamp can hold on to fills a cell."""
        name = self.get(x, y, z)
        return bool(name) and not name.endswith('_leaves') and name not in ('light', 'cobweb', 'farmland', 'dirt_path', 'chest', 'trapped_chest', 'lectern', 'snow', 'soul_sand', 'mud', 'honey_block', 'composter',
                                                                            'decorated_pot', 'brewing_stand', 'enchanting_table', 'stonecutter', 'azalea', 'flowering_azalea') and whole(name)

    def holds(self, x, y, z):
        """Whether a lamp can hang under it."""
        said, name = self.says(x, y, z), self.get(x, y, z) or ''
        return self.block(x, y, z) or name.endswith('_slab') and 'type=top' not in said or name.endswith('_stairs') and 'half=top' not in said or name.endswith(('_fence', '_wall', '_bars', '_pane')) \
            or name.endswith('_chain') and 'axis=x' not in said and 'axis=z' not in said

    def carries(self, x, y, z):
        """Whether a lamp or a candle can stand on it."""
        said, name = self.says(x, y, z), self.get(x, y, z) or ''
        return self.block(x, y, z) or name.endswith('_slab') and ('type=top' in said or 'type=double' in said) or name.endswith('_stairs') and 'half=top' in said \
            or name.endswith(('_fence', '_wall', '_bars', '_pane')) or name.endswith('_chain') and 'axis=y' in said

    def soil(self, x, y, z, dry=False):
        import stands
        own, name, ours = self.says(x, y, z).split('[')[0].replace('cc:', 'civilcraft:'), self.get(x, y, z), stands.soils()
        return name in SOILS or own in ours['supports_vegetation'] or dry and (name in ('sand', 'red_sand') or (name or '').endswith('terracotta') or own in ours['supports_dry_vegetation'])

    def settle(self):
        """Mends or takes away what the game would drop. Says how much of what."""
        lost = {}
        for _ in range(3):
            some = False
            for (x, y, z), role in sorted(self.b.grid.items()):
                if role == 'air' or self.b.grid.get((x, y, z)) != role:
                    continue
                said = self.says(x, y, z)
                name = said.split('[')[0]
                fine = True
                faces = said.split('facing=')[1].split(',')[0].rstrip(']') if 'facing=' in said else 'north'
                if name.endswith('lantern') and name not in ('sea_lantern', 'jack_o_lantern'):
                    if 'hanging=true' in said:
                        fine = self.holds(x, y + 1, z)
                        up = None if fine else next((d for d in range(1, 30) if not self.empty(x, y + d, z)), None)
                        if up and self.holds(x, y + up, z):
                            self.fill(x, y + 1, z, x, y + up - 1, z, CHAIN)
                            fine = True
                        elif not fine and up == 1 and (self.get(x, y + 1, z) or '').endswith(('_slab', '_stairs')):
                            self.set(x, y + 1, z, craft.full(self.get(x, y + 1, z)))
                            fine = True
                    else:
                        fine = y == 0 or self.carries(x, y - 1, z)
                elif name.endswith('candle') or name in ('torch', 'soul_torch', 'end_rod') and 'facing' not in said or name in ('rail', 'powered_rail', 'redstone_wire', 'cake', 'snow') or name.endswith('_door') and 'half=lower' in said \
                        or name.endswith('_sign') and not name.endswith(('wall_sign', 'hanging_sign')) or name.endswith('_banner') and not name.endswith('_wall_banner') or name.endswith('_pressure_plate'):
                    fine = y == 0 or self.carries(x, y - 1, z)
                elif name.endswith('_carpet'):
                    fine = y == 0 or not self.empty(x, y - 1, z)
                elif name.endswith('_door'):
                    fine = self.get(x, y - 1, z) == name
                elif name in ('ladder', 'wall_torch', 'tripwire_hook') or name.endswith(('_wall_banner', '_wall_sign')) or (name.endswith('_button') or name == 'lever') and 'face=floor' not in said and 'face=ceiling' not in said:
                    dx, dz = DIRS[BACK[faces]]
                    fine = self.block(x + dx, y, z + dz)
                elif name.endswith('_button') or name == 'lever':
                    fine = self.carries(x, y - 1, z) if 'face=floor' in said else self.holds(x, y + 1, z)
                elif name.endswith('_bed'):
                    dx, dz = DIRS[faces]
                    s = 1 if 'part=foot' in said else -1
                    fine = self.get(x + dx * s, y, z + dz * s) == name and not self.empty(x, y - 1, z)
                elif name in ('cave_vines', 'cave_vines_plant'):
                    fine = (self.get(x, y + 1, z) or '').startswith('cave_vines') or self.block(x, y + 1, z)
                elif name in ('hanging_roots', 'spore_blossom'):
                    fine = self.block(x, y + 1, z)
                elif name == 'sugar_cane':
                    fine = self.get(x, y - 1, z) == 'sugar_cane' or self.soil(x, y - 1, z) and any((self.get(x + a, y - 1, z + c) or '') in ('water', 'frosted_ice') for a, c in DIRS.values())
                elif name in ('dead_bush', 'short_dry_grass', 'tall_dry_grass'):
                    fine = self.soil(x, y - 1, z, True)
                elif craft.plant(name) and not name.endswith(('_sign', '_banner', 'candle', 'vine', 'cluster', '_bud', '_fan', 'cobweb', '_mushroom', 'glow_lichen', 'fire', 'torch', '_flower')) and not name.startswith('potted'):
                    fine = self.get(x, y - 1, z) == name if 'half=upper' in said else self.soil(x, y - 1, z)
                if not fine:
                    some = True
                    lost[name] = lost.get(name, 0) + 1
                    self.set(x, y, z, 'air')
            if not some:
                break
        return lost

    # light

    def _shine(self):
        """How light it is in every cell by the sky and by lamps, as the game spreads it, with one row of the world round the outside."""
        sx, sy, sz = self.size
        clear, lamp, how = np.ones((sx + 2, sy + 2, sz + 2), bool), np.zeros((sx + 2, sy + 2, sz + 2), np.int16), {}
        clear[:, 0, :] = False
        low = np.full((sx, sz), 999)
        for (x, y, z), role in self.b.grid.items():
            if role == 'air':
                continue
            low[x, z] = min(low[x, z], y)
            if role not in how:
                said = self.b.palette[role].split(':', 1)[1]
                name = said.split('[')[0]
                level = LIT.get(name, GLOWS.get(name, 0))
                if name == 'light':
                    level = int(said.split('level=')[1].split(',')[0].rstrip(']'))
                elif name.endswith('candle'):
                    level = 3 * int(said.split('candles=')[1][0]) if 'candles=' in said and 'lit=true' in said else 3 if 'lit=true' in said else 0
                elif name == 'redstone_lamp' or name.endswith('copper_bulb') or name in ('smoker', 'furnace', 'blast_furnace'):
                    level = 15 if 'lit=true' in said else 0
                elif name.endswith('copper_lantern'):
                    level = 15
                elif name.startswith('cave_vines'):
                    level = 14 if 'berries=true' in said else 0
                elif 'lit=false' in said:
                    level = 0
                own = self.b.palette[role].startswith('civilcraft:')
                see = name == 'light' or not own and name not in ('sea_lantern', 'jack_o_lantern', 'tinted_glass', 'snow_block', 'honeycomb_block', 'mangrove_roots') and (
                    craft.plant(name) or name.startswith('potted_') or name.endswith('_wall') or not name.endswith(('_stairs', '_slab')) and bool(SHEER & set(name.split('_'))))
                how[role] = see, level
            clear[x + 1, y + 1, z + 1], lamp[x + 1, y + 1, z + 1] = how[role]
        # The world's own ground lies under every column that starts higher up or is left alone.
        ground = low > 0
        clear[1:-1, 1, 1:-1] &= ~ground
        clear[0, 1, :] = clear[-1, 1, :] = clear[:, 1, 0] = clear[:, 1, -1] = False
        sky, level = np.zeros(clear.shape, np.int16), np.full((sx + 2, sz + 2), 15, np.int16)
        for y in range(sy + 1, -1, -1):
            level = np.where(clear[:, y, :], level, 0)
            sky[:, y, :] = level
        self._may = clear | (lamp > 0)
        return self._spread(sky, self._may), self._spread(lamp, self._may), ground

    @staticmethod
    def _spread(now, may):
        for _ in range(15):
            new = now.copy()
            for axis in range(3):
                a, b = [slice(None)] * 3, [slice(None)] * 3
                a[axis], b[axis] = slice(1, None), slice(None, -1)
                a, b = tuple(a), tuple(b)
                new[a] = np.maximum(new[a], now[b] - 1)
                new[b] = np.maximum(new[b], now[a] - 1)
            new = np.where(may, new, 0)
            if (new == now).all():
                break
            now = new
        return now

    def _feet(self, ground):
        """Every cell somebody's feet can be in with a roof over them."""
        sx, sy, sz = self.size
        full, free, thin = np.zeros((sx, sy + 2, sz), bool), np.ones((sx, sy + 2, sz), bool), {}
        for (x, y, z), role in self.b.grid.items():
            if role == 'air':
                continue
            if role not in thin:
                name = self.b.palette[role].split('[')[0].split(':')[1]
                thin[role] = name == 'light' or craft.plant(name) or any(name.endswith(t) or name == t for t in craft.THIN) or name in ('ladder', 'water')
            free[x, y, z], full[x, y, z] = thin[role], not thin[role]
        full[:, 0, :] |= ground
        roof = np.zeros(full.shape, bool)
        for d in range(2, 24):
            if d < full.shape[1]:
                roof[:, :-d, :] |= full[:, d:, :]
        feet = np.zeros(full.shape, bool)
        feet[:, 1:-1, :] = free[:, 1:-1, :] & free[:, 2:, :] & full[:, :-2, :]
        return feet & roof

    def glow(self, want=8, level=12, over=2, most=400, dark=()):
        """Puts light that cannot be seen into every corner under a roof that the sky and the lamps leave dim. dark holds boxes that stay as they are. Says how many it took."""
        sky, lit, ground = self._shine()
        feet, n = self._feet(ground), 0
        for x0, y0, z0, x1, y1, z1 in dark:
            feet[x0:x1 + 1, y0:y1 + 1, z0:z1 + 1] = False
        tall = feet.shape[1]
        while n < most:
            bright = np.maximum(sky, lit)[1:-1, 1:, 1:-1][:, :tall, :]
            if bright.shape[1] < tall:
                bright = np.pad(bright, ((0, 0), (0, tall - bright.shape[1]), (0, 0)), constant_values=15)
            need = feet & (bright < want)
            if not need.any():
                break
            count = need.astype(np.int32)
            for axis, r in ((0, 5), (2, 5), (1, 1)):
                total = count.copy()
                for d in range(1, r + 1):
                    total += np.roll(count, d, axis) + np.roll(count, -d, axis)
                count = total
            x, y, z = (int(v) for v in np.unravel_index(int(np.where(need, count, -1).argmax()), count.shape))
            at = next(((x, y + d, z) for d in (over, 1, 0) if y + d < self.size[1] and all(self.empty(x, y + q, z) for q in range(0 if d == 0 else 1, d + 1))), None)
            if at is None:
                feet[x, y, z] = False
                continue
            self.set(*at, 'light[level=%d]' % level)
            n += 1
            q = at[0] + 1, at[1] + 1, at[2] + 1
            part = tuple(slice(max(0, v - 15), v + 16) for v in q)
            self._may[q] = True
            lit[q] = max(level, lit[q])
            lit[part] = self._spread(lit[part], self._may[part])
        return n


def pockets(k, block, most=4, big=60):
    """Fills the holes somebody could drop into and not get out of again, course by course, with something that may well stand there, like a bush. Parts of more than big cells stay: those are a
    fault in the drawing and not a gap between two roofs. Says how many cells it took."""
    import walk
    sx, sy, sz = k.size
    n = 0
    for _ in range(most):
        spec = k.b.spec()
        w = walk.Walk(-4, sx + 3, -4, sy + 6, -4, sz + 3)
        for y in range(-4, 1):
            for i in range(w.index(-4, y, -4), w.index(sx + 3, y, sz + 3) + 1):
                w.grid[i] = walk.FULL
        w.lay(spec, dug=0)
        starts = [i for i in (w.index(x, 1, z) for x in range(-3, sx + 3) for z in range(-3, sz + 3) if not (0 <= x < sx and 0 <= z < sz)) if w.stands(i)]
        cells = [w.place(i) for part in w.clumps(w.stuck(starts)) if len(part) <= big for i in part]
        cells = [q for q in cells if all(0 <= q[i] < k.size[i] for i in range(3)) and k.empty(*q)]
        if not cells:
            break
        for x, y, z in cells:
            k.set(x, y, z, block(x, y, z) if callable(block) else block)
            n += 1
    return n


def last(k, dark=(), want=8, level=12, keep=()):
    """The last look: crumbs go, what would fall is mended or goes, dim rooms get their light, and the air that need not be written is left out. keep(x, y, z) boxes may hang in the air."""
    grid = k.b.grid
    held = {p: role for p, role in grid.items() if role != 'air' and any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 <= p[2] <= z1 for x0, y0, z0, x1, y1, z1 in keep)}
    lost = k.settle()
    tidy(k)
    grid.update(held)
    for name, n in k.settle().items():
        lost[name] = lost.get(name, 0) + n
    n = k.glow(want=want, level=level, dark=dark)
    low = {}
    for (x, y, z), role in grid.items():
        if role != 'air':
            low[x, z] = min(y, low.get((x, z), 999))
    for p in [p for p, role in grid.items() if role == 'air' and p[1] > low.get((p[0], p[2]), 999)]:
        del grid[p]
    if lost:
        print('  %s: taken away %s' % (k.b.name, ', '.join('%s %d' % q for q in sorted(lost.items()))))
    k.lit = n
    return k.b
