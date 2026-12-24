"""The places of the server world: the wrecked labs, the sites round the Capitol, the ones further out and the three arenas.

    python tools/places_world.py                 writes all of them to structures/
    python tools/places_world.py --only a,b      only these
    python tools/places_world.py --list          their names

They stand on whatever the world has there, grass, sand, snow or a forest floor, so each brings its own stone and timber and ends in worn
earth. The labs are drawn in places_world_labs.py, the sites near the Capitol in places_world_near.py, the ones further out in
places_world_far.py, the arenas in places_world_arenas.py and the newest four in places_world_new.py.
"""

import argparse
import importlib
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from copykit import Build  # noqa: E402
from craft import BACK, DIRS, Craft, check, whole  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = ('labs', 'near', 'far', 'arenas', 'new')

PALE = {'white_concrete': 5, 'light_gray_concrete': 3, 'calcite': 2}
GREY = {'light_gray_concrete': 5, 'smooth_stone': 2, 'andesite': 2, 'polished_andesite': 1}
FOOT = {'deepslate_tiles': 4, 'polished_deepslate': 3, 'cracked_deepslate_tiles': 1}
SPOIL = {'gravel': 3, 'coarse_dirt': 3, 'cobblestone': 2, 'stone': 1, 'andesite': 1}
LAMP = 'waxed_copper_bulb[lit=true]'
DIM = 'waxed_weathered_copper_bulb[lit=true]'

FACES = {'0': ('111', '101', '101', '101', '111'), '1': ('010', '110', '010', '010', '111'), '2': ('111', '001', '111', '100', '111'), '3': ('111', '001', '011', '001', '111'),
         '4': ('101', '101', '111', '001', '001'), '5': ('111', '100', '111', '001', '111'), '6': ('111', '100', '111', '101', '111'), '7': ('111', '001', '010', '010', '010'),
         '8': ('111', '101', '111', '101', '111'), '9': ('111', '101', '111', '001', '111')}


class Works(Craft):
    """A Craft that also carries what the game reads about a place, with the parts MFLUX built from."""

    def __init__(self, name, size, why, **facts):
        build = Build(name, size)
        build.why, build.copy = why, 'world'
        super().__init__(build)
        self.facts = facts

    # small tools

    def pick(self, key, mix):
        """One block out of a mix for a whole panel, always the same one for the same key."""
        return random.Random('%s %s' % (self.b.name, key)).choice([n for n, w in mix.items() for _ in range(w)])

    def noise(self, x, z, f=0.35, seed=0):
        """A smooth bump between about -1 and 1."""
        a = seed * 1.7 + len(self.b.name)
        return (math.sin(x * f + a) * math.cos(z * f * 1.13 - a * 0.7) + 0.5 * math.sin((x + z) * f * 1.9 + a * 2.1)) / 1.5

    def free(self, x, y, z):
        """True where nothing has been said about a cell yet, not even that it is air."""
        return self.b.grid.get((x, y, z)) is None

    def stripes(self, x0, y0, z0, x1, y1, z1, a='yellow_concrete', b='black_concrete', w=2):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, a if (x + y + z) % (2 * w) < w else b)
        return self

    def number(self, x, y, z, out, text, paint='orange_concrete'):
        """Stencilled figures on a wall, three wide and five high each. x, z is the lowest left cell as somebody in front of it reads them."""
        for n, c in enumerate(text):
            for row, bits in enumerate(FACES[c]):
                for col, bit in enumerate(bits):
                    if bit == '1':
                        dx, dz = self.way(BACK[out], 0, n * 4 + col)
                        self.set(x + dx, y + 4 - row, z + dz, paint)
        return self

    def box(self, x0, z0, x1, z1, y0, y1, wall, floor=None, roof=None):
        """A room with its walls on the given lines, floor at y0 and roof at y1."""
        self.ring(x0, y0, z0, x1, y1, z1, wall)
        self.air(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y1 - 1, z1 - 1)
        if floor:
            self.fill(x0 + 1, y0, z0 + 1, x1 - 1, y0, z1 - 1, floor)
        if roof:
            self.fill(x0, y1, z0, x1, y1, z1, roof)
        return self

    def halls(self, x0, z0, x1, z1, y0, y1, stripe='orange_terracotta', floor='smooth_stone', roof=None, tiles=None):
        """A room of MFLUX's: a dark foot, grey to the hips, a painted line that says whose room it is and pale plates over it. Walls on the given lines, floor at y0, roof at y1."""
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    i = x if z in (z0, z1) else z
                    for y in range(y0, y1 + 1):
                        self.set(x, y, z, FOOT if y == y0 else 'polished_andesite' if y == y0 + 1 else {'andesite': 3, 'polished_andesite': 2} if y == y0 + 2 else stripe if y == y0 + 3 else
                                 self.pick((x0, z0, x if z in (z0, z1) else x0, i // 3), {'light_gray_concrete': 4, 'white_concrete': 2, 'smooth_stone': 1}))
                else:
                    self.air(x, y0 + 1, z, x, y1 - 1, z)
                    self.set(x, y0, z, floor if not tiles or (x + z) % 2 else tiles)
        if roof:
            self.fill(x0, y1, z0, x1, y1, z1, roof)
        return self

    def plated(self, x0, z0, x1, z1, y0, y1, mix, seam='polished_andesite', w=4, h=3):
        """A wall of cast plates, each one its own shade, with a seam between them."""
        cells = [(x, z0) for x in range(min(x0, x1), max(x0, x1) + 1)] if z0 == z1 else [(x0, z) for z in range(min(z0, z1), max(z0, z1) + 1)]
        for i, (x, z) in enumerate(cells):
            for y in range(y0, y1 + 1):
                self.set(x, y, z, seam if i % w == 0 else self.pick((x0, z0, i // w, (y - y0) // h), mix))
        return self

    def land(self, height, block='coarse_dirt', under=None):
        """Earth in every column nothing stands in, up to height(x, z). It stops under whatever is there."""
        sx, sy, sz = self.size
        for x in range(sx):
            for z in range(sz):
                top = max(0, int(round(height(x, z))))
                for y in range(min(top, sy - 1) + 1):
                    if not self.free(x, y, z):
                        if y:
                            break
                        continue
                    self.set(x, y, z, block if y == top or not under else under)
        return self

    def soil(self, x, z, seed=0):
        """What lies on worn ground at a place: gravel, earth and broken stone in patches."""
        n = self.noise(x, z, 0.31, 11 + seed) + 0.25 * self.noise(x, z, 1.3, 12 + seed)
        return 'gravel' if n < -0.38 else 'coarse_dirt' if n < 0.34 else 'cobblestone' if n > 0.72 else 'stone' if n > 0.55 else 'andesite'

    def heap(self, height, under='coarse_dirt', soil=None, steps=True):
        """Spoil up to height(x, z) in every column nothing stands in. Under 0.2 the world's own ground stays, up to a half only the ground course is worn. With steps a slab lies
        where the slope is half a block short."""
        sx, sy, sz = self.size
        for x in range(sx):
            for z in range(sz):
                h = height(x, z)
                if h < 0.2:
                    continue
                top = int(math.floor(h + 0.35))
                block = (soil or self.soil)(x, z)
                for y in range(min(top, sy - 1) + 1):
                    if not self.free(x, y, z):
                        if y:
                            break
                        continue
                    self.set(x, y, z, block if y == top else under)
                else:
                    if steps and top and h + 0.35 - top > 0.62 and block in ('cobblestone', 'stone', 'andesite') and self.free(x, top + 1, z):
                        self.set(x, top + 1, z, block + '_slab[type=bottom]')
        return self

    def arc3(self, c, r, a0, a1, hw, ht, basis, paint, joint=15, cut=1.0, proud=1):
        """A piece of a great ring: c its middle, r its radius, from a0 to a1 degrees, hw half its width along the axle and ht half its depth. basis is the two directions the
        ring lies in. paint(angle, w, q, kind, x, y, z) names a block: kind is skin, core or flange, w runs along the axle and q outwards. None leaves the cell alone."""
        e1, e2 = basis
        n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        far = r + ht + 2
        box = [(max(0, int(c[i] - (abs(e1[i]) + abs(e2[i])) * far - abs(n[i]) * (hw + 2)) - 1), min(self.size[i] - 1, int(c[i] + (abs(e1[i]) + abs(e2[i])) * far + abs(n[i]) * (hw + 2)) + 1)) for i in range(3)]
        for x in range(box[0][0], box[0][1] + 1):
            for y in range(box[1][0], box[1][1] + 1):
                for z in range(box[2][0], box[2][1] + 1):
                    d = (x - c[0], y - c[1], z - c[2])
                    u, v, w = (sum(d[i] * e[i] for i in range(3)) for e in (e1, e2, n))
                    q = math.hypot(u, v) - r
                    if abs(q) > ht + proud + 0.5 or abs(w) > hw + proud + 0.5:
                        continue
                    a = math.degrees(math.atan2(v, u))
                    while a < a0 - 8:
                        a += 360
                    if a > a1 + 8:
                        continue
                    near = abs(a - round(a / joint) * joint) * math.pi / 180 * r
                    if abs(w) <= hw + 0.5 and abs(q) <= ht + 0.5 and abs(w) + abs(q) <= hw + ht - cut + 0.5:
                        skin = abs(w) > hw - 0.5 or abs(q) > ht - 0.5 or abs(w) + abs(q) > hw + ht - cut - 0.5
                        kind = 'skin' if skin else 'core'
                    elif near < 0.75 and abs(w) + abs(q) <= hw + ht + proud * 2 - cut:
                        kind = 'flange'
                    else:
                        continue
                    block = paint(a, w, q, kind, x, y, z)
                    if block:
                        self.set(x, y, z, block)
        return self

    def dome2(self, cx, y0, cz, r, sectors=8, turn=0.5, skin=PALE, rib='polished_deepslate', seam='light_gray_concrete', gone=None, bare=None, proud=True, squash=1.0, bands=(0, 24, 47, 68)):
        """A dome of plates between ribs that stand one block proud. gone(x, y, z) says where the plates have fallen, bare(i, y) where rib i has as well."""
        for x in range(int(cx - r) - 2, int(cx + r) + 4):
            for z in range(int(cz - r) - 2, int(cz + r) + 4):
                flat = math.hypot(x - cx, z - cz)
                a = (math.atan2(z - cz, x - cx) / math.tau * sectors - turn) % sectors
                near = abs(a - round(a)) * math.tau / sectors * flat
                i = round(a) % sectors
                for j in range(int(r * squash) + 3):
                    d = math.hypot(flat, j / squash)
                    if not r - 0.75 < d <= r + 1.35:
                        continue
                    lift = math.degrees(math.atan2(j / squash, flat))
                    on_rib = near < 0.6 and flat > r * 0.3
                    if d > r + 0.35:
                        if proud and on_rib and near < 0.5 and flat > r * 0.42 and not (bare and bare(i, y0 + j)):
                            self.set(x, y0 + j, z, rib)
                        continue
                    if on_rib:
                        if not (bare and bare(i, y0 + j)):
                            self.set(x, y0 + j, z, rib)
                        continue
                    if gone and gone(x, y0 + j, z):
                        continue
                    band = sum(1 for b in bands if lift >= b)
                    edge = any(abs(lift - b) * math.pi / 180 * r < 0.5 for b in bands[1:])
                    self.set(x, y0 + j, z, seam if edge or abs(a % 1 - 0.5) * math.tau / sectors * flat < 0.5 and flat > 3 else self.pick((int(a), int(a * 2) % 2, band), skin))
        return self

    def barrel(self, x0, x1, y, cz, r, ribs, skin, rib='polished_deepslate', seam=None, glass=None, half=1.6, gone=None, live=0.7):
        """A half round roof along x that springs from walls at cz - r and cz + r at height y. ribs lists the x of its arches, which stand one block proud. glass is a strip of
        skylight half blocks to each side of the crown, live the share of it that is whole."""
        for x in range(x0, x1 + 1):
            rib_here = x in ribs
            bay = sum(1 for q in ribs if q <= x)
            for z in range(int(cz - r) - 2, int(cz + r) + 3):
                for j in range(int(r) + 3):
                    d = math.hypot(z - cz, j)
                    if rib_here and r - 0.7 < d <= r + 1.35:
                        self.set(x, y + j, z, rib)
                    elif r - 0.7 < d <= r + 0.35 and not (gone and gone(x, y + j, z)):
                        lift = int(math.degrees(math.atan2(j, z - cz)) // 26)
                        if glass and abs(z - cz) <= half:
                            if self.rng.random() < live:
                                self.set(x, y + j, z, glass)
                        else:
                            self.set(x, y + j, z, seam if seam and glass and abs(z - cz) <= half + 1 else self.pick((bay, lift, x % 2 if lift % 2 else 0), skin))
        return self

    def beam(self, a, b, block, step=0):
        """A straight run of blocks from a to b in any direction in which every block touches the next with a whole face. With step a list of blocks takes turns every step blocks."""
        n = int(math.dist(a, b) * 4) or 1
        last, length = None, math.dist(a, b)
        for i in range(n + 1):
            t = i / n
            at = [round(a[j] + (b[j] - a[j]) * t) for j in range(3)]
            if at == last:
                continue
            here = block[int(t * length // step) % len(block)] if step else block
            if last:
                for j in (1, 0, 2):
                    if at[j] != last[j] and at != last:
                        last[j] = at[j]
                        self.set(*last, here)
            else:
                self.set(*at, here)
            last = list(at)
        return self

    def limb(self, points, block, soft=False):
        """A round thing through points (x, y, z, r) whose thickness changes on the way: an arm, a horn, a root. block may be a function of x, y, z."""
        for (ax, ay, az, ar), (bx, by, bz, br) in zip(points, points[1:]):
            r = max(ar, br) + 1
            d = (bx - ax, by - ay, bz - az)
            n = sum(c * c for c in d) or 1e-9
            for x in range(int(math.floor(min(ax, bx) - r)), int(math.ceil(max(ax, bx) + r)) + 1):
                for y in range(int(math.floor(min(ay, by) - r)), int(math.ceil(max(ay, by) + r)) + 1):
                    for z in range(int(math.floor(min(az, bz) - r)), int(math.ceil(max(az, bz) + r)) + 1):
                        t = max(0.0, min(1.0, ((x - ax) * d[0] + (y - ay) * d[1] + (z - az) * d[2]) / n))
                        if math.dist((x, y, z), (ax + d[0] * t, ay + d[1] * t, az + d[2] * t)) <= ar + (br - ar) * t:
                            here = block(x, y, z) if callable(block) else block
                            if here:
                                (self.soft if soft else self.set)(x, y, z, here)
        return self

    def lattice(self, a, b, h0, h1, chords=('orange_concrete', 'white_concrete'), brace='waxed_weathered_copper_grate', step=8, bay=6):
        """A square mast from a to b in any direction, h0 thick (half its side) at a and h1 at b. The chords change colour every step blocks and a frame ties them every bay."""
        n = math.dist(a, b)
        d = [(b[i] - a[i]) / n for i in range(3)]
        flat = math.hypot(d[0], d[2])
        u = (-d[2] / flat, 0.0, d[0] / flat) if flat > 0.01 else (1.0, 0.0, 0.0)
        v = (u[1] * d[2] - u[2] * d[1], u[2] * d[0] - u[0] * d[2], u[0] * d[1] - u[1] * d[0])

        def corner(s, p, q):
            h = h0 + (h1 - h0) * s / n
            return [a[i] + d[i] * s + (u[i] * p + v[i] * q) * h for i in range(3)]
        sides = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        if brace:
            for i in range(int(n // bay) + 1):
                for one, two in zip(sides, sides[1:] + sides[:1]):
                    self.beam(corner(i * bay, *one), corner(i * bay, *two), brace)
        for side in sides:
            self.beam(corner(0, *side), corner(n, *side), chords, step)
        return self

    def planks(self, points, slab, wide=1, head=3, support=None):
        """A walk of half steps through points (x, surface, z), never more than half a block up at a time. Returns the cells it went over."""
        cells = []
        for (x0, y0, z0), (x1, y1, z1) in zip(points, points[1:]):
            n = int(max(abs(x1 - x0), abs(z1 - z0)) * 6) or 1
            for i in range(n + 1):
                t = i / n
                x, z = round(x0 + (x1 - x0) * t), round(z0 + (z1 - z0) * t)
                if cells and (x, z) == cells[-1][:2]:
                    continue
                y = y0 + (y1 - y0) * t
                if cells and x != cells[-1][0] and z != cells[-1][1]:
                    cells.append([cells[-1][0], z, y])
                cells.append([x, z, y])
        at = round(cells[0][2] * 2) / 2
        side = 1 if abs(points[-1][0] - points[0][0]) > abs(points[-1][2] - points[0][2]) else 0
        done = []
        for x, z, y in cells:
            at += max(-0.5, min(0.5, round((y - at) * 2) / 2))
            for w in range(wide):
                px, pz = (x, z + w) if side else (x + w, z)
                low = math.ceil(at) - 1
                self.air(px, low + 1, pz, px, low + head, pz)
                self.set(px, low, pz, '%s[type=%s]' % (slab, 'top' if at == int(at) else 'bottom'))
                if support:
                    self.soft(px, low - 1, pz, support)
            done.append((x, at, z))
        return done

    # what MFLUX put in its rooms. way is where the front looks

    def lockers(self, x, y, z, way, n, gone=0.2):
        """Steel lockers, some with the door off."""
        for i in range(n):
            dx, dz = self.way(way, 0, i)
            if self.rng.random() < gone:
                self.set(x + dx, y, z + dz, self.rng.choice(['light_gray_carpet', 'air', 'orange_carpet'])).set(x + dx, y + 1, z + dz, 'air')
                continue
            hinge = 'left' if i % 2 else 'right'
            for half in ('lower', 'upper'):
                self.set(x + dx, y + (half == 'upper'), z + dz, 'iron_door[facing=%s,half=%s,hinge=%s,open=false]' % (BACK[way], half, hinge))
        return self

    def racks(self, x, y, z, way, n, h=3, live=0.12):
        """Cabinets of switches, most of them dead."""
        for i in range(n):
            dx, dz = self.way(way, 0, i)
            for j in range(h):
                t = self.rng.random()
                self.set(x + dx, y + j, z + dz, 'waxed_copper_bulb[lit=true]' if t < live else self.rng.choice(
                    ['observer[facing=%s]' % BACK[way], 'black_glazed_terracotta[facing=%s]' % way, 'gray_concrete', 'dropper[facing=%s]' % way, 'black_concrete', 'crafter[orientation=%s_up]' % way]))
        return self

    def board(self, x, y, z, way, w=4):
        """A white board set into a wall, half of it written on. The other half was going to be."""
        for i in range(w):
            dx, dz = self.way(BACK[way], 0, i)
            for j in range(2):
                self.set(x + dx, y + j, z + dz, 'white_glazed_terracotta[facing=%s]' % self.rng.choice(sorted(DIRS)) if i < w // 2 and (j or i == 0) else 'white_concrete')
        return self

    def shelving(self, x, y, z, way, n, h=4, load=0.6, things=('barrel[facing=up]', 'gray_concrete', 'orange_concrete', 'waxed_weathered_cut_copper', 'composter', 'light_gray_wool', 'waxed_exposed_copper_grate')):
        """Steel shelves two decks high with what nobody carried off."""
        for i in range(n):
            dx, dz = self.way(way, 0, i)
            for j in range(h):
                if i in (0, n - 1) and j % 2 == 0:
                    self.set(x + dx, y + j, z + dz, 'iron_bars')
                elif j % 2:
                    self.set(x + dx, y + j, z + dz, 'smooth_stone_slab[type=top]')
                elif self.rng.random() < load:
                    self.set(x + dx, y + j, z + dz, self.rng.choice(things))
        return self

    def strip(self, x0, y, z0, x1, z1, light='sea_lantern', dead='light_gray_stained_glass', live=0.3, every=3):
        """Ceiling lights in a row, most of them out."""
        n = max(abs(x1 - x0), abs(z1 - z0))
        for i in range(0, n + 1, every):
            x, z = x0 + (x1 > x0) * i, z0 + (z1 > z0) * i
            self.set(x, y, z, light if self.rng.random() < live else dead)
        return self

    def drums(self, x, y, z, n, spread=2, colours=('blue_concrete', 'orange_concrete', 'waxed_oxidized_copper', 'light_gray_concrete', 'barrel[facing=up]')):
        """Oil drums that stand about."""
        for _ in range(n):
            i, j = self.rng.randint(0, spread), self.rng.randint(0, spread)
            if self.empty(x + i, y, z + j) and not self.empty(x + i, y - 1, z + j):
                self.set(x + i, y, z + j, self.rng.choice(colours))
                if self.rng.random() < 0.4:
                    self.set(x + i, y + 1, z + j, 'heavy_weighted_pressure_plate')
        return self

    def van(self, x, y, z, way, body='white_concrete', band='orange_concrete', wreck=True):
        """A company van seven long, three wide and three high. x, z is the middle of its rear axle and way where it was going."""
        def at(f, s, h):
            dx, dz = self.way(way, f, s)
            return x + dx, y + h, z + dz
        for f in range(-1, 6):
            for s in (-1, 0, 1):
                for h in range(3):
                    if f == 5 and h == 2 or f == 5 and h == 1:
                        continue
                    if h == 0:
                        self.set(*at(f, s, h), 'black_concrete' if f in (0, 4) and s else band if s else 'gray_concrete')
                    elif s == 0 and (0 <= f < 4):
                        self.set(*at(f, s, h), 'air' if h == 1 else body)
                    elif h == 1:
                        self.set(*at(f, s, h), ('air' if wreck else 'black_stained_glass') if f == 4 else 'black_stained_glass' if f == 3 and s else body)
                    else:
                        self.set(*at(f, s, h), body)
        self.set(*at(5, 0, 1), 'smooth_stone_slab[type=bottom]').set(*at(5, 1, 1), 'smooth_stone_slab[type=bottom]').set(*at(5, -1, 1), 'smooth_stone_slab[type=bottom]')
        self.set(*at(-1, 0, 1), 'air').set(*at(-1, 0, 0), 'gray_concrete')
        self.set(*at(3, 0, 3), 'waxed_weathered_copper_bulb[lit=false]')
        return self

    def fence(self, points, y, post='polished_andesite', bars='iron_bars', h=2, every=4, gaps=0.0, cap='smooth_stone_slab[type=bottom]'):
        """A fence through corner points (x, z) that stands on the ground at y, with gaps where it has given up."""
        k = 0
        for (x0, z0), (x1, z1) in zip(points, points[1:]):
            n = max(abs(x1 - x0), abs(z1 - z0))
            for i in range(n + 1):
                x, z = x0 + (x1 - x0) * i // max(1, n), z0 + (z1 - z0) * i // max(1, n)
                yy = y
                while not self.empty(x, yy, z) and yy < y + 4:
                    yy += 1
                if k % every == 0:
                    self.fill(x, yy, z, x, yy + h - 1, z, post).set(x, yy + h, z, cap)
                elif self.rng.random() >= gaps:
                    self.fill(x, yy, z, x, yy + (h if self.rng.random() > gaps else 1) - 1, z, bars)
                k += 1
        return self

    def dangle(self, x, y, z, n, block='iron_chain[axis=y]', end=None):
        """Something that hangs n blocks down from y."""
        for j in range(n):
            self.set(x, y - j, z, block)
        if end:
            self.set(x, y - n, z, end)
        return self

    def pendant(self, x, y, z, end=None, chain='iron_chain[axis=y]', most=16):
        """A lamp at y on a chain that runs up to whatever is over it."""
        top = next((j for j in range(y + 1, min(self.size[1], y + most)) if not self.empty(x, j, z)), None)
        if top:
            for j in range(y + 1, top):
                self.set(x, j, z, chain)
            self.set(x, y, z, end or chain)
        return self

    def ways_in(self, *cells):
        self.facts['entrances'] = [list(c) for c in cells]
        return self

    def settle(self):
        """What the game would change by itself is changed already: no grass under a roof, no dry plant on bare stone, no copper that ages and no lantern that hangs from air."""
        soil = ('dirt', 'grass_block', 'mud', 'podzol', 'moss_block', 'sand', 'terracotta')
        for (x, y, z), role in sorted(self.b.grid.items()):
            if role in (None, 'air'):
                continue
            name, _, state = self.b.palette[role].split(':')[1].partition('[')
            if name == 'grass_block':
                over = self.b.grid.get((x, y + 1, z))
                over = '' if over in (None, 'air') else self.b.palette[over].split(':')[1]
                n = over.split('[')[0]
                if whole(n) and not n.endswith(('glass', 'leaves', 'ice')) or n.endswith('_slab') and 'type=top' not in over or n.endswith('_stairs') and 'half=top' not in over:
                    self.set(x, y, z, 'dirt')
            elif name in ('dead_bush', 'short_dry_grass', 'tall_dry_grass'):
                under = self.get(x, y - 1, z)
                if under and (not under.endswith(soil) or under == 'packed_mud'):
                    self.set(x, y, z, 'air')
            elif name.endswith('lightning_rod') and not name.startswith('waxed'):
                self.set(x, y, z, 'waxed_' + name + ('[' + state if state else ''))
            elif name.endswith('lantern') and name not in ('sea_lantern', 'jack_o_lantern'):
                hung = 'hanging=true' in state
                if self.empty(x, y + 1 if hung else y - 1, z) and not self.empty(x, y - 1 if hung else y + 1, z):
                    self.set(x, y, z, name if hung else name + '[hanging=true]')

    def spec(self):
        """The finished table: a copykit spec without the copy it would belong to, with the facts of the place."""
        self.settle()
        out = self.b.spec()
        out.pop('copy')
        for key in ('zones', 'loot', 'notes', 'stands'):
            if not out[key]:
                out.pop(key)
        for name, zone in out.get('zones', {}).items():
            zone.update(self.facts.get('zone_facts', {}).get(name, {}))
        out.update({k: v for k, v in self.facts.items() if k != 'zone_facts'})
        return out


def places():
    """Every place by name, in the order they were drawn."""
    found = {}
    for part in PARTS:
        name = 'places_world_' + part
        if os.path.exists(os.path.join(ROOT, 'tools', name + '.py')):
            found.update(importlib.import_module(name).PLACES)
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--only', help='names with commas between them')
    parser.add_argument('--list', action='store_true')
    args = parser.parse_args()
    every = places()
    if args.list:
        print('\n'.join(every))
        return
    for name in args.only.split(',') if args.only else every:
        spec = every[name]().spec()
        for line in check(spec):
            if not (name.startswith('lab_') and 'cannot be walked to' in line):
                print('  %s: %s' % (name, line))
        with open(os.path.join(ROOT, 'structures', name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(spec, f, separators=(',', ':'), ensure_ascii=False)
            f.write('\n')
        print(name, spec['size'], len(spec['ops']), 'ops')


if __name__ == '__main__':
    main()
