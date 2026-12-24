"""What the seven buildings of the south quarter share: the city's own blocks, walls whose mixes lie in patches so that wear reads as stains and the files stay small, and the
lamps, plants and small furniture they all have."""

import math

from capitol_plan import Piece
from craft import BACK, DIRS, LEFT, RIGHT

CU = 'waxed_oxidized_cut_copper'
COPPER = 'waxed_oxidized_copper'
WALL = {'polished_calcite_bricks': 6, 'polished_calcite': 2, 'calcite': 1}
TRIM = 'smooth_quartz'
BASE = {'polished_tuff': 4, 'tuff_bricks': 1}
GOLD = 'gold_block'
GLASS = 'light_blue_stained_glass'
BARS = 'waxed_oxidized_copper_bars'
LAMP = 'waxed_oxidized_copper_lantern[hanging=true]'
STAND = 'waxed_oxidized_copper_lantern[hanging=false]'
CHAIN = 'waxed_oxidized_copper_chain[axis=y]'
FROG = 'pearlescent_froglight[axis=y]'
ROD = 'waxed_oxidized_lightning_rod[facing=up]'
SIX = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


class Quarter(Piece):
    """A Piece that takes a place between two blocks for the nearest one and lays its mixes in patches."""

    grain = 2.6, 1.6

    def pick(self, x, y, z, roles):
        salt = len(self.b.name) * 7
        a = int((x + 1.3 * math.sin(y * 0.9 + z * 0.61 + salt)) // self.grain[0])
        b = int((y + 0.7 * math.sin(x * 0.7 + z * 0.45)) // self.grain[1])
        c = int((z + 1.3 * math.sin(y * 1.1 + x * 0.57 + salt)) // self.grain[0])
        n = (a * 73856093 ^ b * 19349663 ^ c * 83492791 ^ salt * 2654435761) & 0xffffffff
        n = (n ^ n >> 15) * 2246822519 & 0xffffffff
        n = (n ^ n >> 13) * 3266489917 & 0xffffffff
        return roles[(n ^ n >> 16) * len(roles) >> 32]

    def set(self, x, y, z, block):
        role = self.r(block)
        self.b.set(x, y, z, role if isinstance(role, str) else self.pick(round(x), round(y), round(z), role))
        return self

    def fill(self, x0, y0, z0, x1, y1, z1, block):
        role = self.r(block)
        x0, y0, z0, x1, y1, z1 = (int(round(v)) for v in (x0, y0, z0, x1, y1, z1))
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.b.set(x, y, z, role if isinstance(role, str) else self.pick(x, y, z, role))
        return self

    def tidy(self):
        """Takes away crumbs that hang in the air with nothing between them and the ground."""
        grid = self.b.grid
        seen = {p for p, role in grid.items() if role != 'air' and p[1] <= 0}
        todo = list(seen)
        while todo:
            x, y, z = todo.pop()
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for c in (-1, 0, 1):
                        q = (x + a, y + b, z + c)
                        if q not in seen and grid.get(q, 'air') != 'air':
                            seen.add(q)
                            todo.append(q)
        for p in [p for p, role in grid.items() if role != 'air' and p not in seen]:
            del grid[p]
        return self


def lamp(k, x, y, z, drop=1, light=LAMP, chain=CHAIN):
    """A lantern on drop links of chain. y is the first free cell under what it hangs from."""
    for i in range(drop):
        k.set(x, y - i, z, chain)
    return k.set(x, y - drop, z, light)


def sconce(k, x, y, z, out, light=LAMP, arm='waxed_oxidized_cut_copper_slab[type=top]'):
    """A lantern under a small bracket on a wall that looks out. x, z is the cell in front of the wall and y the bracket's."""
    return k.set(x, y, z, arm).set(x, y - 1, z, light)


def pot(k, x, y, z, plant='azalea', rim='polished_tuff'):
    """A tub with something in it."""
    return k.set(x, y, z, 'moss_block').set(x, y + 1, z, plant)


def seat(k, x, y, z, way, n=2, stairs='spruce_stairs', arms=None):
    """A bench n long that runs to the right of somebody who sits on it and looks way."""
    for i in range(n):
        dx, dz = k.way(way, 0, i)
        k.set(x + dx, y, z + dz, '%s[facing=%s]' % (stairs, BACK[way]))
    if arms:
        for i, side in ((-1, LEFT[way]), (n, RIGHT[way])):
            dx, dz = k.way(way, 0, i)
            k.set(x + dx, y, z + dz, '%s[facing=%s,half=bottom,open=true]' % (arms, side))
    return k


def rounded(k, x, y, z, out, block, stairs, w):
    """Stairs in the two top corners of an opening w wide whose left foot is x, z, seen from outside. y is its top row."""
    for i, side in ((0, LEFT[out]), (w - 1, RIGHT[out])):
        dx, dz = k.way(out, 0, i)
        k.set(x + dx, y, z + dz, '%s[facing=%s,half=top]' % (stairs, side))
    return k


def around(cx, cz, r):
    """Cells of a square round a middle, with how far out and in which direction each lies, in degrees from the east by the south."""
    n = int(r) + 2
    for x in range(round(cx) - n, round(cx) + n + 1):
        for z in range(round(cz) - n, round(cz) + n + 1):
            yield x, z, math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx)) % 360


def off(a, b):
    """The angle between two directions in degrees, 0 to 180."""
    return abs((a - b + 180) % 360 - 180)


def step(way, n=1):
    return DIRS[way][0] * n, DIRS[way][1] * n


def cover(k, f, x0, z0, x1, z1, family, lining=None, within=None):
    """A roof from its height f(x, z), None where it has none. It has no holes where it is steep and is smoothed with stairs and slabs. family gives the full block, the stairs and
    the slab for a place. lining is what shows from inside, laid under it where within(x, z) holds."""
    top = {(x, z): f(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    top = {p: h for p, h in top.items() if h is not None}
    for (x, z), h in top.items():
        full, stairs, slab = family(x, z)
        near = {way: top[(x + dx, z + dz)] for way, (dx, dz) in DIRS.items() if (x + dx, z + dz) in top}
        y, low = math.floor(h), min([math.floor(v) for v in near.values()] + [math.floor(h)])
        k.fill(x, low - 1, z, x, y - 1, z, full)
        up = max(near, key=near.get) if near else None
        if up and near[up] - h > 0.6:
            k.set(x, y, z, '%s[facing=%s]' % (stairs, up))
        elif h - y >= 0.5:
            k.set(x, y, z, slab)
        if lining and (not within or within(x, z)):
            k.set(x, low - 2, z, lining)
    return top


def beam(k, a, b, block):
    """A slanting timber whose blocks all touch with a face, so that it reads as one piece."""
    at, end = [round(v) for v in a], [round(v) for v in b]
    d = [e - c for e, c in zip(b, a)]

    def off_line(p):
        t = sum((p[j] - a[j]) * d[j] for j in range(3)) / (sum(v * v for v in d) or 1)
        return math.dist(p, [a[j] + d[j] * t for j in range(3)])
    k.set(*at, block)
    while at != end:
        moves = [[v + (1 if end[j] > v else -1) * (i == j) for i, v in enumerate(at)] for j, v in enumerate(at) if end[j] != v]
        at = min(moves, key=off_line)
        k.set(*at, block)
    return k


def plate(k, x, y, z, out, *lines, wood='dark_oak'):
    """A sign on a wall that looks out, with up to four lines of at most fifteen letters. It is hung last and says so when it has no wall behind it or stands in something."""
    dx, dz = DIRS[out]
    back = k.get(x - dx, y, z - dz)
    if back is None or any(w in back for w in ('slab', 'stairs', 'pane', 'bars', 'fence', 'lantern', '_wall')) or not k.empty(x, y, z) or not (k.empty(x + dx, y, z + dz) or 'carpet' in k.get(x + dx, y, z + dz)):
        print('  %s: the sign at %s hangs badly, behind it %s, in its place %s, before it %s' % (k.b.name, (x, y, z), back, k.get(x, y, z), k.get(x + dx, y, z + dz)))
    return k.sign(x, y, z, '%s_wall_sign[facing=%s]' % (wood, out), *lines)
