"""What the government quarter and Exchange Square of the Capitol share: their stones, a mirror to draw with, round walls and a tighter way to write a piece down.
Used by capitol_faction_hall and the other buildings of the west side."""

import json
import math
import os
import re
from collections import Counter

from capitol_plan import OUT, Piece
from craft import Craft, grid_of, sheet

CU = 'waxed_oxidized_cut_copper'
COPPER = 'waxed_oxidized_copper'
WALL = 'polished_calcite_bricks'
FACE = 'polished_calcite'
TRIM = 'smooth_quartz'
PILLAR = 'quartz_pillar[axis=y]'
CARVED = 'chiseled_quartz_block'
FOOT = 'polished_tuff'
GOLD = 'gold_block'
GLASS = 'light_blue_stained_glass'
BARS = 'waxed_oxidized_copper_bars'
LAMP = 'waxed_oxidized_copper_lantern[hanging=true]'
STAND = 'waxed_oxidized_copper_lantern'
CHAIN = 'waxed_oxidized_copper_chain[axis=y]'
ROD = 'waxed_oxidized_lightning_rod[facing=up]'
GLOW = 'pearlescent_froglight[axis=y]'
BLACK = 'polished_blackstone'
SIDES = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}


def around(cx, cz, r0, r1):
    """Every cell of a ring with its distance from the middle and its angle in degrees, 0 in the east and 90 in the south."""
    for x in range(math.floor(cx - r1), math.ceil(cx + r1) + 1):
        for z in range(math.floor(cz - r1), math.ceil(cz + r1) + 1):
            r = math.hypot(x - cx, z - cz)
            if r0 < r <= r1:
                yield x, z, r, math.degrees(math.atan2(z - cz, x - cx)) % 360


def bay(a, step, r):
    """How far a place on a round wall lies from the middle of its bay and from the nearest edge between two, with a bay every step degrees and one at 0."""
    return ((a + step / 2) % step - step / 2) * math.radians(r), (a % step - step / 2) * math.radians(r)


def arched(u, y, w, y0, y1):
    """Whether a place is inside an opening with a round head: u from its middle, w half its width, its foot at y0 and its head springing at y1."""
    return abs(u) <= w and y0 <= y <= y1 + math.sqrt(max(0.0, w * w - u * u))


def outward(dx, dz):
    """The side a place lies towards from the middle of something."""
    return ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else ('south' if dz > 0 else 'north')


def facing(cx, cz, side, u, d):
    """The place d out from the middle of a square house on one of its sides and u along it, to the right for somebody who stands before that side."""
    return {'north': (cx - u, cz - d), 'south': (cx + u, cz + d), 'west': (cx - d, cz + u), 'east': (cx + d, cz - u)}[side]


def crown(k, x, y, z, top):
    """A square lamp on a chain with a light at each corner."""
    k.fill(x, y + 1, z, x, top, z, CHAIN).ring(x - 2, y, z - 2, x + 2, y, z + 2, BARS).fill(x - 1, y, z - 1, x + 1, y, z + 1, CU)
    for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        k.set(x + dx, y - 1, z + dz, LAMP)


def octagon(dx, dz, cut, front=None):
    """The ring a place lies on in a square with its corners cut off, counted from the middle, the side it belongs to and how far along that side it lies, to the right for
    somebody who stands before it. The corners begin where both distances together pass cut, the one in the south east where they pass front."""
    south_east = cut if front is None else front
    sides = (('east', dx, -dz), ('west', -dx, dz), ('south', dz, dx), ('north', -dz, -dx), ('se', dx + dz - south_east, (dx - dz) / 2), ('ne', dx - dz - cut, (-dx - dz) / 2),
             ('sw', dz - dx - cut, (dx + dz) / 2), ('nw', -dx - dz - cut, (dz - dx) / 2))
    side, ring, along = max(sides, key=lambda s: s[1])
    return ring, side, along


class Twin(Craft):
    """Draws everything twice, the second time in a mirror that stands north to south at x = mid."""

    def __init__(self, k, mid=0):
        super().__init__(k.b)
        self.k, self.mid, self.rng = k, mid, k.rng

    def flip(self, block):
        if isinstance(block, dict):
            return {self.flip(n): w for n, w in block.items()}
        if isinstance(block, (list, tuple)):
            return [self.flip(n) for n in block]
        return re.sub('=(east|west|left|right)', lambda m: '=' + {'east': 'west', 'west': 'east', 'left': 'right', 'right': 'left'}[m.group(1)], block)

    def set(self, x, y, z, block):
        self.k.set(x, y, z, block).set(2 * self.mid - x, y, z, self.flip(block))
        return self

    def fill(self, x0, y0, z0, x1, y1, z1, block):
        self.k.fill(x0, y0, z0, x1, y1, z1, block).fill(2 * self.mid - x0, y0, z0, 2 * self.mid - x1, y1, z1, self.flip(block))
        return self


class Work(Piece):
    """A piece that is written down in as few boxes as can be had cheaply."""

    def save(self, shot=None, cut=None, look=True):
        spec = super().save()
        spec['ops'] = pack(spec)
        path = os.path.join(OUT, self.b.name + '.json')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(spec, f, separators=(',', ':'))
        print('  packed into %d boxes, %d kB' % (len(spec['ops']), os.path.getsize(path) // 1024))
        if shot:
            sheet(spec, cut).save(shot)
        return spec


def pack(spec):
    """The blocks of a piece in boxes laid over each other. A common block is laid first and runs through under the rarer ones that come after it."""
    names = {v: k for k, v in spec['palette'].items()}
    grid = {p: names[b] for p, b in grid_of(spec).items()}
    count = Counter(grid.values())
    rank = {role: i for i, role in enumerate(sorted(count, key=lambda n: (-count[n], n)))}
    grid = {p: rank[role] for p, role in grid.items()}
    order = sorted(rank, key=rank.get)
    ops, left = [], set(grid)

    def clear(role, lo, hi):
        """Whether a block of a role may be laid through all of this: only its own cells and those of rarer blocks."""
        return all(grid.get((x, y, z), -1) >= role for x in range(lo[0], hi[0] + 1) for y in range(lo[1], hi[1] + 1) for z in range(lo[2], hi[2] + 1))
    for at in sorted(grid, key=lambda p: (grid[p], p[1], p[0], p[2])):
        if at not in left:
            continue
        role, best, most = grid[at], None, 0
        for axes in ((2, 0, 1), (0, 2, 1), (1, 2, 0), (1, 0, 2), (0, 1, 2), (2, 1, 0)):
            lo, hi = list(at), list(at)
            for i in axes:
                for end, step in ((hi, 1), (lo, -1)):
                    while True:
                        a, b = list(lo), list(hi)
                        a[i] = b[i] = end[i] + step
                        if not clear(role, a, b):
                            break
                        end[i] += step
            for i in range(3):          # no wider than what it is there for
                for end, step in ((hi, -1), (lo, 1)):
                    while lo[i] < hi[i]:
                        a, b = list(lo), list(hi)
                        a[i] = b[i] = end[i]
                        if any(grid[x, y, z] == role and (x, y, z) in left for x in range(a[0], b[0] + 1) for y in range(a[1], b[1] + 1) for z in range(a[2], b[2] + 1)):
                            break
                        end[i] += step
            won = sum(1 for x in range(lo[0], hi[0] + 1) for y in range(lo[1], hi[1] + 1) for z in range(lo[2], hi[2] + 1) if grid[x, y, z] == role and (x, y, z) in left)
            if won > most:
                best, most = (lo, hi), won
        lo, hi = best
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    if grid[x, y, z] == role:
                        left.discard((x, y, z))
        ops.append({'op': 'set', 'pos': lo, 'block': order[role]} if lo == hi else {'op': 'fill', 'box': lo + hi, 'block': order[role]})
    return ops
