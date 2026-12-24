"""The titan's workbench: solids that are worked out for a whole box at once, turned any way, rooms cut out of the full, ways that climb in half steps, soft light for the corners
and a last look over what traps somebody. Used by the places of One Brick, Outlook Fine, Patchwork, Please Hold, The Longest Day and The Launch.

A rule takes three arrays (x, y, z) and gives how far each place is outside a thing, so 0 and less is in. Rules are joined with np.minimum, cut with np.maximum(a, -b) and melted
together with fuse(). A solid is drawn full and its rooms are cut out of it afterwards, so nothing is hollow by accident."""

import math
import random

import numpy as np

import craft
from craft import BACK, DIRS, LEFT, RIGHT, whole  # noqa: F401
from places_forms import pixels
from places_kilnworld import Potter
from places_local import Local, helix  # noqa: F401

craft.FULL.update({'smooth_quartz': 'smooth_quartz', 'cut_copper': 'cut_copper', 'waxed_cut_copper': 'waxed_cut_copper', 'smooth_sandstone': 'smooth_sandstone', 'cut_sandstone': 'cut_sandstone',
                   'smooth_red_sandstone': 'smooth_red_sandstone', 'polished_calcite_brick': 'polished_calcite_bricks', 'cinnabar_brick': 'cinnabar_bricks', 'sulfur_brick': 'sulfur_bricks'})
TAU = math.tau
LANTERN, HANGING, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
LIT = {'lantern': 15, 'soul_lantern': 10, 'sea_lantern': 15, 'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15, 'glowstone': 15, 'shroomlight': 15, 'campfire': 15, 'soul_campfire': 10,
       'end_rod': 14, 'torch': 14, 'wall_torch': 14, 'soul_torch': 10, 'jack_o_lantern': 15, 'beacon': 15, 'conduit': 15, 'crying_obsidian': 10, 'magma_block': 3, 'lava': 15}
SHEER = ('glass', 'pane', 'bars', 'chain', 'fence', 'door', 'sign', 'lantern', 'ladder', 'carpet', 'rod', 'candle', 'banner', 'rail', 'button', 'plate', 'lectern', 'pot', 'bell', 'cobweb', 'scaffolding', 'head',
         'lever', 'leaves', 'water', 'light', 'cauldron', 'chest', 'campfire', 'bed', 'cake', 'hook', 'cluster', 'bud', 'sensor', 'anvil', 'hopper', 'grindstone', 'stonecutter', 'azalea', 'snow', 'slime', 'honey')


# rules

def cube(p, a, b, c, r=0.0):
    """A box of half sizes a, b, c with its edges rounded off by r."""
    q = [np.abs(v) - h + r for v, h in zip(p, (a, b, c))]
    out = np.sqrt(np.maximum(q[0], 0) ** 2 + np.maximum(q[1], 0) ** 2 + np.maximum(q[2], 0) ** 2)
    return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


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


def lathe(p, rows, soft=False):
    """A thing turned round its own height: rows give (height, radius) from the foot up."""
    h, r = [q[0] for q in rows], [q[1] for q in rows]
    y = p[1]
    if soft:
        i = np.clip(np.searchsorted(h, y, side='right') - 1, 0, len(h) - 2)
        h_, r_ = np.array(h, float), np.array(r, float)
        t = np.clip((y - h_[i]) / np.maximum(1e-9, h_[i + 1] - h_[i]), 0, 1)
        t = t * t * (3 - 2 * t)
        wide = r_[i] + (r_[i + 1] - r_[i]) * t
    else:
        wide = np.interp(y, h, r)
    return np.maximum(np.hypot(p[0], p[2]) - wide, np.maximum(h[0] - y, y - h[-1]))


def egg(p, a, b, c):
    """An egg with half axes a, b, c, measured roughly in blocks."""
    k = np.sqrt((p[0] / a) ** 2 + (p[1] / b) ** 2 + (p[2] / c) ** 2)
    return (k - 1) * min(a, b, c)


def hoop(p, wide, r, flat=None):
    """A ring that lies level: wide from its middle to the middle of its round section. flat gives the section another height."""
    d = np.hypot(p[0], p[2]) - wide
    return np.sqrt(d ** 2 + (p[1] * (r / flat if flat else 1)) ** 2) - r


def outline(points, u, v):
    """Which places lie inside a flat outline, as an array of yes and no."""
    u, v = np.broadcast_arrays(u, v)
    odd = np.zeros(u.shape, bool)
    j = len(points) - 1
    for i in range(len(points)):
        (x0, y0), (x1, y1) = points[i], points[j]
        if y0 != y1:
            odd ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0) * (v - y0) / (y1 - y0) + x0)
        j = i
    return odd


def cutout(points, u, v, w, half):
    """A plate with an outline in u and v and half its thickness in w."""
    return np.maximum(np.where(outline(points, u, v), -1.0, 1.0), np.abs(w) - half)


def bend(points, n=6, closed=True):
    """A line through some flat marks that bends softly."""
    m, out = len(points), []
    for i in range(m if closed else m - 1):
        a, b, c, d = ((points[(i + j) % m] if closed else points[min(m - 1, max(0, i + j))]) for j in (-1, 0, 1, 2))
        for q in range(n):
            t = q / n
            out.append(tuple(0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in range(len(b))))
    return out if closed else out + [tuple(points[-1])]


def fuse(d, e, k=2.0):
    """Two rules joined the way wet clay joins."""
    h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1)
    return e + (d - e) * h - k * h * (1 - h)


def chain_of(p, points, r, r2=None):
    """A round line through many marks that thins from r to r2."""
    n, best = len(points) - 1, None
    for i in range(n):
        a = r if r2 is None else r + (r2 - r) * i / n
        b = r if r2 is None else r + (r2 - r) * (i + 1) / n
        d = rod(p, points[i], points[i + 1], a, b)
        best = d if best is None else np.minimum(best, d)
    return best


class Pose:
    """Where a thing stands and how it is turned: yaw about its own height, then pitch tips its top towards +z and roll its top towards +x, all in degrees. into() takes places of the world into
    its frame and out() takes one back."""

    def __init__(self, o, yaw=0.0, pitch=0.0, roll=0.0):
        a, b, c = (math.radians(v) for v in (yaw, pitch, roll))
        turn = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
        tip = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        lean = np.array([[math.cos(c), math.sin(c), 0], [-math.sin(c), math.cos(c), 0], [0, 0, 1]])
        self.o, self.m = o, lean @ tip @ turn

    def into(self, p):
        q = [p[i] - self.o[i] for i in range(3)]
        return tuple(self.m[0][i] * q[0] + self.m[1][i] * q[1] + self.m[2][i] * q[2] for i in range(3))

    def out(self, u, v, w):
        return tuple(self.o[i] + self.m[i][0] * u + self.m[i][1] * v + self.m[i][2] * w for i in range(3))


def noise(x, y, z, size=1.0):
    """A number from about -1 to 1 that changes slowly from place to place, for patches and stains. Works on numbers and on arrays."""
    m = math if not any(isinstance(v, np.ndarray) for v in (x, y, z)) else np
    x, y, z = x / size, y / size, z / size
    return (m.sin(x * 0.73 + z * 0.39 + 1.1) * m.cos(y * 0.57 - z * 0.63) + m.sin(y * 0.43 + x * 0.31 - 1.7) * m.cos(z * 0.81 + 0.9) + m.sin((x + y + z) * 0.29 + 0.4)) / 2.2


class Body:
    """The cells of a solid: has(x, y, z), and deep(n) for what is left of it without its n outer courses."""

    def __init__(self, o, m):
        self.o, self.m = o, m

    def has(self, x, y, z):
        at = x - self.o[0], y - self.o[1], z - self.o[2]
        return all(0 <= at[i] < self.m.shape[i] for i in range(3)) and bool(self.m[at])

    def deep(self, n=1):
        m = self.m
        for _ in range(n):
            m = _inner(m, self.o[1] == 0)
        return Body(self.o, m)

    def cells(self):
        return [(a + self.o[0], b + self.o[1], c + self.o[2]) for a, b, c in np.argwhere(self.m).tolist()]


def _inner(m, ground):
    """What of a mask has a neighbour on all six sides. Under the ground everything counts as full."""
    q = np.pad(m, 1)
    if ground:
        q[:, 0, :] = True
    return m & q[2:, 1:-1, 1:-1] & q[:-2, 1:-1, 1:-1] & q[1:-1, 2:, 1:-1] & q[1:-1, :-2, 1:-1] & q[1:-1, 1:-1, 2:] & q[1:-1, 1:-1, :-2]


# the workbench

class Titan(Potter):
    """The mason's kit with solids, rooms and light. sunk is how many courses lie under the world's ground, for a place whose class digs it in."""

    def __init__(self, build, grain=(2.7, 1.7), sunk=0):
        super().__init__(build, grain)
        self.sunk, self._known, self._kept = sunk, {}, []

    def r(self, block):
        key = block if isinstance(block, str) else id(block)
        if key not in self._known:
            self._known[key] = super().r(block)
            self._kept.append(block)
        return self._known[key]

    def dice(self, key):
        """Starts the dice again from a key, so the same thing comes out the same every time."""
        self.rng = random.Random('%s %s' % (self.b.name, key))
        return self

    # solids

    def mesh(self, box):
        """The box cut to the drawing, and its places as three arrays."""
        lo = [max(0, math.floor(box[i])) for i in range(3)]
        hi = [min(self.size[i] - 1, math.ceil(box[i + 3])) for i in range(3)]
        if any(a > b for a, b in zip(lo, hi)):
            return None, None
        return lo, tuple(np.ogrid[lo[0]:hi[0] + 1, lo[1]:hi[1] + 1, lo[2]:hi[2] + 1][i].astype(float) for i in range(3))

    def mask(self, box, rule):
        lo, p = self.mesh(box)
        if lo is None:
            return Body((0, 0, 0), np.zeros((1, 1, 1), bool))
        got = rule(p)
        shape = tuple(p[i].shape[i] for i in range(3))
        return Body(tuple(lo), np.broadcast_to(got if got.dtype == bool else got <= 0, shape).copy())

    def write(self, o, m, block, soft=False):
        """Sets every cell of a mask. block may be a function of the place that names one, or None to leave it."""
        grid, own = self.b.grid, callable(block)
        role = None if own else self.r(block)
        for a, b, c in np.argwhere(m).tolist():
            at = a + o[0], b + o[1], c + o[2]
            if soft and grid.get(at) not in (None, 'air'):
                continue
            if own:
                what = block(*at)
                if what is None:
                    continue
                role = self.r(what)
            grid[at] = role if isinstance(role, str) else self.pick(*at, role)
        return self

    def body(self, box, rule, skins, fill=None, slab=None):
        """Lays a solid down with a skin for each of its outer courses, the first outside, and fill in its middle. slab, a kind of slab or a function of the place, softens the tops of what is
        rounded. Returns the Body."""
        got = self.mask(box, rule)
        left, ground = got.m, got.o[1] == 0
        for skin in skins if isinstance(skins, (list, tuple)) else [skins]:
            inner = _inner(left, ground)
            self.write(got.o, left & ~inner, skin)
            left = inner
        if fill is not None:
            self.write(got.o, left, fill)
        if slab:
            half = self.mask(box, lambda p: rule((p[0], p[1] - 0.3, p[2])))
            over = half.m & ~got.m
            over[:, 1:, :] &= got.m[:, :-1, :]
            over[:, 0, :] = False
            self.write(got.o, over, (lambda x, y, z: '%s[type=bottom]' % slab(x, y, z) if slab(x, y, z) else None) if callable(slab) else slab + '[type=bottom]', soft=True)
        return got

    def lump(self, box, rule, block, soft=False):
        """A solid all of one stuff."""
        got = self.mask(box, rule)
        self.write(got.o, got.m, block, soft)
        return got

    def hole(self, box, rule):
        """Takes a solid away."""
        got = self.mask(box, rule)
        self.write(got.o, got.m, 'air')
        return got

    def room(self, box, rule=None, within=None, floor=None, wall=None, roof=None, inside='air'):
        """Cuts a room out of the full: a box, or what a rule leaves of one. within is a Body the room has to stay in. What it is cut out of gets a floor, walls and a roof of its own."""
        got = self.mask(box, rule or (lambda p: np.zeros(np.broadcast_shapes(*(q.shape for q in p)))))
        m = got.m
        if within is not None:
            keep = np.zeros(m.shape, bool)
            lo = [max(got.o[i], within.o[i]) for i in range(3)]
            hi = [min(got.o[i] + m.shape[i], within.o[i] + within.m.shape[i]) for i in range(3)]
            if all(a < b for a, b in zip(lo, hi)):
                mine, theirs = tuple(slice(lo[i] - got.o[i], hi[i] - got.o[i]) for i in range(3)), tuple(slice(lo[i] - within.o[i], hi[i] - within.o[i]) for i in range(3))
                keep[mine] = within.m[theirs]
            m = got.m = m & keep
        self.write(got.o, m, inside)
        q = np.pad(m, 1)
        for block, shifts in ((wall, ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))), (roof, ((0, 1, 0),)), (floor, ((0, -1, 0),))):
            if block is None:
                continue
            rim = np.zeros(q.shape, bool)
            for d in shifts:
                rim |= np.roll(q, d, (0, 1, 2))
            rim &= ~q
            for a, b, c in np.argwhere(rim).tolist():
                at = a - 1 + got.o[0], b - 1 + got.o[1], c - 1 + got.o[2]
                if self.b.grid.get(at) not in (None, 'air') and all(0 <= at[i] < self.size[i] for i in range(3)):
                    self.set(*at, block)
        return got

    def pierce(self, x, y, z, way, w=1, h=2, glass=None, back=0, far=14, sill=None):
        """An opening from a room outwards: every line of it runs along way through what is solid until it comes out. The middle of its foot is at x, y, z, in the room or in its wall. glass stands
        back blocks behind the outer face, without it the way is clear. sill is laid under a clear way, where it leaves a gap."""
        a0 = -((w - 1) // 2)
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
                    if sill and j == 0 and self.empty(at[0], at[1] - 1, at[2]):
                        self.set(at[0], at[1] - 1, at[2], sill)
        return self

    def trail(self, points, wide, slab, full=None, under=None, clear=3, rail=None, every=1):
        """A way through marks (x, y, z) in half steps, y being how high feet stand on it. slab is a kind of slab and full the block for whole heights. under goes below: a block for one course or
        (block, how deep). rail stands on both edges."""
        full = full or craft.full(slab)
        legs, done = list(zip(points, points[1:])), {}
        for n, (a, b) in enumerate(legs):
            d = b[0] - a[0], b[2] - a[2]
            long = d[0] ** 2 + d[1] ** 2 or 1e-9
            for x in range(math.floor(min(a[0], b[0]) - wide), math.ceil(max(a[0], b[0]) + wide) + 1):
                for z in range(math.floor(min(a[2], b[2]) - wide), math.ceil(max(a[2], b[2]) + wide) + 1):
                    t = min(1.0, max(0.0, ((x - a[0]) * d[0] + (z - a[2]) * d[1]) / long))
                    off = math.hypot(x - a[0] - d[0] * t, z - a[2] - d[1] * t)
                    if off <= wide / 2:
                        h = round((a[1] + (b[1] - a[1]) * t) * 2)
                        for q in (h - 1, h, h + 1):
                            if (x, z, q) in done and abs(done[(x, z, q)][1] - n) <= 1:
                                break
                        else:
                            done[(x, z, h)] = off, n
        for (x, z, h) in done:
            y = (h - 1) // 2 if h % 2 == 0 else h // 2
            self.air(x, y + 1, z, x, y + clear, z)
        for (x, z, h), (off, n) in done.items():
            y = h // 2 if h % 2 else h // 2 - 1
            self.set(x, y, z, '%s[type=bottom]' % slab if h % 2 else full)
            if under:
                block, deep = under if isinstance(under, tuple) else (under, 1)
                for j in range(1, deep + 1):
                    if y - j < 0:
                        break
                    self.soft(x, y - j, z, block)
        if rail:
            for (x, z, h), (off, n) in done.items():
                if off > wide / 2 - 0.9 and (x + z) % every == 0:
                    y = h // 2 if h % 2 else h // 2 - 1
                    self.set(x, y, z, full)
                    self.set(x, y + 1, z, rail)
        return self

    # on faces

    def print_(self, text, x, y, z, way, block, size=1, board=None, tall=1):
        """Letters three by five, size blocks to a dot (and tall times as high), on a face that looks way. x, z is the middle of the line and y its foot."""
        lit, wide = pixels(text)
        dx, dz = DIRS[RIGHT[BACK[way]]]
        off = -(wide * size) / 2
        for i in range(-1 if board else 0, wide + (1 if board else 0)):
            for j in range(-1 if board else 0, 6 if board else 5):
                what = block if (i, j) in lit else board
                if what:
                    for a in range(size):
                        for b in range(size * tall):
                            u = i * size + a + off + 0.5
                            self.set(math.floor(x + dx * u + 0.5), y + (4 - j) * size * tall + b, math.floor(z + dz * u + 0.5), what)
        return self

    def stencil(self, rows, x, y, z, way, key, deep=1, size=1):
        """A picture in rows from the top down, a letter for each block of key, on a face that looks way. x, z is the middle of its foot and y its lowest course."""
        dx, dz = DIRS[RIGHT[BACK[way]]]
        ix, iz = DIRS[BACK[way]]
        wide = max(len(row) for row in rows) * size
        for j, row in enumerate(reversed(rows)):
            for i, ch in enumerate(row):
                if ch in key:
                    for a in range(size):
                        for b in range(size):
                            u = i * size + a - (wide - 1) / 2
                            for d in range(deep):
                                self.set(math.floor(x + dx * u + ix * d + 0.5), y + j * size + b, math.floor(z + dz * u + iz * d + 0.5), key[ch])
        return self

    # light

    def buried(self):
        """Every cell that is the world's own ground: under the lowest thing drawn in its column and no higher than the ground."""
        out = []
        for x in range(self.size[0]):
            for z in range(self.size[2]):
                for y in range(self.sunk + 1):
                    if self.b.grid.get((x, y, z)) is not None:
                        break
                    out.append((x, y, z))
        return out

    def _shine(self):
        """How light it is in every cell by the sky and by lamps, as the game spreads it, with one row of the world round the outside."""
        sx, sy, sz = self.size
        clear, lamp = np.ones((sx + 2, sy + 2, sz + 2), bool), np.zeros((sx + 2, sy + 2, sz + 2), np.int16)
        clear[:, 0, :] = False
        how = {}
        for (x, y, z), role in self.b.grid.items():
            if role == 'air':
                continue
            if role not in how:
                said = self.b.palette[role].split(':', 1)[1]
                name = said.split('[')[0]
                level = LIT.get(name, 0)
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
                see = name == 'light' or name not in ('sea_lantern', 'jack_o_lantern', 'tinted_glass') and (
                    craft.plant(name) or name.startswith('potted_') or name.endswith('_wall') or not name.endswith(('_stairs', '_slab')) and any(w in name for w in SHEER))
                how[role] = see, level
            clear[x + 1, y + 1, z + 1], lamp[x + 1, y + 1, z + 1] = how[role]
        for x, y, z in self.buried():
            clear[x + 1, y + 1, z + 1] = False
        low = slice(1, self.sunk + 2)
        clear[0, low, :] = clear[-1, low, :] = clear[:, low, 0] = clear[:, low, -1] = False
        sky, level = np.zeros(clear.shape, np.int16), np.full((sx + 2, sz + 2), 15, np.int16)
        for y in range(sy + 1, -1, -1):
            level = np.where(clear[:, y, :], level, 0)
            sky[:, y, :] = level
        self._may, self._lamp = clear | (lamp > 0), lamp
        return self._spread(sky, self._may), self._spread(lamp.copy(), self._may)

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

    def _floors(self):
        """Every cell somebody's feet can be in with a roof over them."""
        sx, sy, sz = self.size
        full, free = np.zeros((sx, sy + 2, sz), bool), np.ones((sx, sy + 2, sz), bool)
        thin = {}
        for (x, y, z), role in self.b.grid.items():
            if role == 'air':
                continue
            if role not in thin:
                name = self.b.palette[role].split('[')[0].split(':')[1]
                thin[role] = name == 'light' or craft.plant(name) or any(name.endswith(t) or name == t for t in craft.THIN) or name in ('ladder', 'water')
            free[x, y, z], full[x, y, z] = thin[role], not thin[role]
        for x, y, z in self.buried():
            free[x, y, z], full[x, y, z] = False, True
        roof = np.zeros(full.shape, bool)
        for d in range(2, 46):
            if d < full.shape[1]:
                roof[:, :-d, :] |= full[:, d:, :]
        feet = np.zeros(full.shape, bool)
        feet[:, 1:-1, :] = free[:, 1:-1, :] & free[:, 2:, :] & full[:, :-2, :]
        return feet & roof

    def glow(self, want=9, level=13, over=2, most=500, dark=()):
        """Puts light that cannot be seen into every corner under a roof that the sky and the lamps leave dim. dark holds boxes that stay as they are. Returns how many it took."""
        sky, lit = self._shine()
        feet, n = self._floors(), 0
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
            # The places that need it most go first, as many at once as stand too far apart to light each other.
            spots, chosen = np.argwhere(need), []
            worth = count[need]
            for i in np.argsort(-worth, kind='stable')[:4000]:
                x, y, z = (int(v) for v in spots[i])
                if worth[i] * 2 < worth.max() and chosen:
                    break
                if all(max(abs(x - a), abs(y - b), abs(z - c)) > 13 for a, b, c in chosen):
                    chosen.append((x, y, z))
            for x, y, z in chosen:
                at = next(((x, y + d, z) for d in (over, 1, 0) if y + d < self.size[1] and all(self.empty(x, y + q, z) for q in range(0 if d == 0 else 1, d + 1))), None)
                if at is None:
                    feet[x, y, z] = False
                    continue
                self.set(*at, 'light[level=%d]' % level)
                n += 1
                q = at[0] + 1, at[1] + 1, at[2] + 1
                box = tuple(slice(max(0, v - 15), v + 16) for v in q)
                self._may[q] = True
                lit[q] = max(level, lit[q])
                lit[box] = self._spread(lit[box], self._may[box])
        return n

    # the last look

    def _walk(self):
        """The drawing as walk.py sees it, and where somebody comes from."""
        import walk
        sx, sy, sz = self.size
        w = walk.Walk(-4, sx + 3, -4, sy + self.sunk + 6, -4, sz + 3)
        for y in range(-4, self.sunk + 1):
            for i in range(w.index(-4, y, -4), w.index(sx + 3, y, sz + 3) + 1):
                w.grid[i] = walk.FULL
        low = {}
        for x, y, z in self.b.grid:
            low[x, z] = min(y, low.get((x, z), 999))
        for (x, z), y0 in low.items():
            for y in range(max(0, y0), self.sunk + 1):
                w.grid[w.index(x, y, z)] = walk.FREE
        kinds = {role: walk.kind(block) for role, block in self.b.palette.items()}
        for (x, y, z), role in self.b.grid.items():
            w.grid[w.index(x, y, z)] = kinds[role]
        for each in self.b.loots + self.b.notes:
            w.grid[w.index(*each['pos'])] = walk.FULL
        y = self.sunk + 1
        starts = [i for i in (w.index(x, y, z) for x in range(-3, sx + 3) for z in range(-3, sz + 3) if not (0 <= x < sx and 0 <= z < sz)) if w.stands(i)]
        return w, starts

    def pockets(self, most=10):
        """Fills the little holes somebody could fall into and never get out of: between a pipe and a wall, behind a stud. Larger ones are left to be seen."""
        taken = {tuple(e['pos']) for e in self.b.loots + self.b.notes + self.b.stands}
        for _ in range(6):
            w, starts = self._walk()
            again = False
            for part in w.clumps(w.stuck(starts)):
                if len(part) > most:
                    continue
                for i in part:
                    x, y, z = w.place(i)
                    if (x, y, z) in taken or not all(0 <= v < n for v, n in zip((x, y, z), self.size)):
                        continue
                    for a, b, c in ((0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
                        name = self.get(x + a, y + b, z + c)
                        if name and whole(name) and name not in ('barrel', 'chest', 'sea_lantern', 'crafting_table', 'furnace', 'smoker', 'light'):
                            self.b.grid[(x, y, z)] = self.b.grid[(x + a, y + b, z + c)]
                            again = True
                            break
            if not again:
                break
        return self

    def footing(self, block, y=0):
        """Ground under whatever stands on the first course with nothing below it."""
        for (x, h, z), role in sorted(self.b.grid.items()):
            if h == y + 1 and role != 'air' and self.b.grid.get((x, y, z)) in (None, 'air'):
                self.set(x, y, z, block)
        return self

    def finish(self, want=9, level=13, ground=None, dark=(), loose=()):
        """The last look: ground under everything, no crumbs in the air (loose holds places that may hang), no holes to be caught in, light in every corner and none of the air the game clears by itself."""
        if ground:
            self.footing(ground)
        grid = self.b.grid
        seen = {p for p, role in grid.items() if role != 'air' and (p[1] <= 0 or p in loose)}
        todo = list(seen)
        while todo:
            x, y, z = todo.pop()
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for c in (-1, 0, 1):
                        q = x + a, y + b, z + c
                        if q not in seen and grid.get(q, 'air') != 'air':
                            seen.add(q)
                            todo.append(q)
        gone = [p for p, role in grid.items() if role != 'air' and p not in seen]
        if gone:
            print('  %s: %d blocks hung on nothing and are gone, the first at %s' % (self.b.name, len(gone), min(gone)))
        for p in gone:
            grid[p] = 'air'
        self.pockets()
        if want:
            self.glow(want, level, dark=dark)
        low = {}
        for (x, y, z), role in grid.items():
            if role != 'air':
                low[x, z] = min(y, low.get((x, z), 999))
        for x, y, z in [p for p, role in grid.items() if role == 'air' and p[1] > low.get((p[0], p[2]), 999)]:
            del grid[x, y, z]
        return self.b
