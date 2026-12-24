"""The places of the Orrery (D5), where a survey was sent to count the small worlds and the number kept going up. There is no ground here, so every one of them hangs in the
dark at the height of the worlds and is a thing somebody uses worlds for.

The Counting Post is an abacus. Its beads are worlds, there were fourteen of them last night and the way through it goes from the first to the last.
"""

import math

import numpy as np

import sculpt as s
from places_forms import gear, letters, pixels, winding
from places_local import helix
from places_rustsea import grit
from places_surface import Easel

TAU = math.tau
BRASS = {'waxed_cut_copper': 5, 'waxed_copper_block': 4, 'waxed_exposed_cut_copper': 1}
OLD = {'waxed_exposed_cut_copper': 4, 'waxed_exposed_copper': 3, 'waxed_cut_copper': 1}
GOLD = 'gold_block'
OAK = {'stripped_oak_wood[axis=y]': 5, 'oak_planks': 2}
OAKX = {'stripped_oak_wood[axis=x]': 5, 'oak_planks': 2}
FLOOR = {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1}
MOON = {'cc:moon_rind': 9, 'calcite': 1, 'andesite': 1}
CORE = 'cc:core_rock'
WHITE = {'smooth_quartz': 6, 'calcite': 1}
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
RAIL = 'iron_bars'
MOONS, STORM, RIME, EMBER = range(4)


def skin(kind, seed=0.0):
    """What a world is covered with. Every kind has something under it that shows through in patches."""
    def paint(x, y, z):
        v = grit(x, y, z, 5.2, seed)
        if kind == MOONS:
            return 'cc:moon_rind' if v < 0.34 else 'andesite' if v < 0.42 else 'light_gray_concrete_powder' if v > 0.62 else 'cc:moon_rind'
        if kind == STORM:
            return 'cc:storm_loam' if v < 0.18 else 'moss_block' if v < 0.34 else 'warped_wart_block' if v > 0.52 else 'cc:storm_loam'
        if kind == RIME:
            return 'cc:rime_crust' if v < 0.26 else 'snow_block' if v < 0.52 else 'packed_ice'
        return 'magma_block' if 0.20 < v < 0.25 else 'orange_terracotta' if v < 0.40 else 'terracotta' if v < 0.55 else 'red_terracotta'
    return paint


class Void(Easel):
    """A drawing with nothing under it. level is where the landings are."""

    def __init__(self, build, level, grain=(2.6, 2.0)):
        super().__init__(build, grain)
        self.level, self.floor = level, level + 1

    def settle(self, keep=60, block=CORE):
        """The end of a drawing: crumbs go, free cells that mean nothing go and what nobody can see becomes one block."""
        grid = self.b.grid
        left, big = {p for p, r in grid.items() if r != 'air'}, 0
        while left:
            first = left.pop()
            body, todo = [first], [first]
            while todo:
                x, y, z = todo.pop()
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        for d in (-1, 0, 1):
                            q = (x + a, y + b, z + d)
                            if q in left:
                                left.discard(q)
                                body.append(q)
                                todo.append(q)
            if len(body) < keep:
                for p in body:
                    del grid[p]
            else:
                big += 1
                if big > 1:
                    print('  %s: a body of %d blocks hangs on nothing round %s' % (self.b.name, len(body), first))
        low = {}
        for (x, y, z), r in grid.items():
            if r != 'air':
                low[x, z] = min(y, low.get((x, z), 999))
        for p in [p for p, r in grid.items() if r == 'air' and p[1] > low.get((p[0], p[2]), 999)]:
            del grid[p]
        self.core(block)
        return self.done()

    def core(self, block):
        """What nobody can see is all one block, so the file stays small."""
        name = {role: b.split(':')[-1].split('[')[0] for role, b in self.b.palette.items()}
        clear = ('glass', 'lamp', 'lantern', 'slab', 'stairs', 'bars', 'fence', 'wall', 'chain', 'ladder', 'carpet', 'leaves', 'torch', 'candle', 'campfire', 'barrel', 'chest', 'light', 'door', 'bulb', 'pot', 'bed', 'button', 'lever', 'cake',
                 'bookshelf', 'lectern', 'cauldron', 'anvil', 'grindstone', 'bell', 'smoker', 'furnace', 'rod', 'froglight', 'sapling', 'bush', 'fern', 'grass', 'fungus', 'roots', 'grate', 'plate', 'sign', 'banner', 'dripstone', 'head', 'loom')
        dense = {p for p, r in self.b.grid.items() if r != 'air' and (not any(w in name.get(r, '') for w in clear) or 'light_gray' in name.get(r, '') or 'moss' in name.get(r, ''))}
        for x, y, z in [p for p in dense if all(q in dense for q in ((p[0] + 1, p[1], p[2]), (p[0] - 1, p[1], p[2]), (p[0], p[1] + 1, p[2]), (p[0], p[1] - 1, p[2]), (p[0], p[1], p[2] + 1), (p[0], p[1], p[2] - 1)))]:
            self.set(x, y, z, block)


def near(c, r):
    """The space round a ball."""
    return s.space(max(0, int(c[0] - r) - 2), max(0, int(c[1] - r) - 2), max(0, int(c[2] - r) - 2), int(c[0] + r) + 2, int(c[1] + r) + 2, int(c[2] + r) + 2)


def world(k, c, r, kind, seed=0.0, dents=5, paint=None):
    """A small round world with its own skin. Dents are the places it was hit."""
    P = near(c, r)
    d = s.ball(P, c, r)
    rnd = np.random.default_rng(int(seed * 13 + 7))
    s.put(k, P, d, paint or skin(kind, seed))
    if kind == MOONS and dents:
        for _ in range(dents):
            a, h, q = rnd.uniform(0, TAU), rnd.uniform(-0.7, 0.9), rnd.uniform(0.16, 0.30) * r
            n = (math.cos(a) * math.sqrt(1 - h * h), h, math.sin(a) * math.sqrt(1 - h * h))
            e = tuple(c[i] + n[i] * (r + q * 0.35) for i in range(3))
            s.put(k, P, s.both(s.ball(P, e, q * 1.15), d), 'cc:core_rock' if q > 0.24 * r else 'andesite')
            s.put(k, P, s.ball(P, e, q), 'air')
    return P, d


def write(k, text, c, r, top, scale=1.0, block='white_concrete', way=1, axis='z'):
    """Paints a number on the side of a ball. way 1 is the south side and -1 the north side, and it can be read from there."""
    lit, wide = pixels(text)
    lit = set(lit)
    span = int(max(wide, 5) * scale) + 2
    for u in range(-span, span + 1):
        for v in range(0, int(5 * scale) + 1):
            i, j = int(math.floor(u / scale + wide / 2)), int(v / scale)
            if (i, j) not in lit:
                continue
            x, y = round(c[0] + u * way), round(top - v)
            for w in range(int(r) + 2, -1, -1):
                q = (x, y, round(c[2] + w * way)) if axis == 'z' else (round(c[0] + w * way), y, round(c[2] - u * way))
                if not k.empty(*q):
                    k.set(*q, block)
                    break


def strokes(k, x0, x1, y, z, high=3, block='dark_oak_planks', salt=0):
    """Tally marks along a beam: four and one across."""
    for x in range(x0, x1 + 1):
        n = (x - x0) % 12
        if n in (1, 3, 5, 7):
            k.fill(x, y, z, x, y + high - 1, z, block)
        elif n in (0, 2, 4, 6, 8) and (x + salt) % 36 > 3:
            k.set(x, y + high // 2, z, block)


# the Counting Post

ROWS = (15, 35, 55)


def counting_post(c):
    k = Void(c.build('orrery_counting_post', (103, 86, 25), 'the census post: an abacus as high as a church with worlds for beads; there were fourteen of them last night, a street goes through all of them from the first to the last and there is a fifteenth at the end of it with no number on'), 6)
    Z, R = 12, 7.0
    P = s.space(0, 0, 0, 102, 85, 24)
    y = P[1]
    # The frame: two feet, two beams and two turned posts.
    for x in (7, 95):
        s.put(k, P, s.box(P, (x, 3.0, Z), (3.6, 3.4, 10.4), 0.7), OAK)
        s.put(k, P, s.box(P, (x, 4, Z), (3.2, 1.5, 7.4), 0.6), OAK)
        for w in (2, 22):
            s.put(k, P, s.both(s.ball(P, (x, 3, w), 2.6), y - 6.4), GOLD)
    s.put(k, P, s.box(P, (51, 4.2, Z), (47.5, 2.3, 4.6), 0.7), OAKX)
    s.put(k, P, s.both(s.box(P, (51, 6, Z), (46.4, 0.4, 4.4))), FLOOR)
    s.put(k, P, s.box(P, (51, 69, Z), (49.5, 2.5, 3.2), 0.8), OAKX)
    s.put(k, P, s.box(P, (51, 72, Z), (50.4, 0.6, 3.9), 0.3), BRASS)
    rings = [(0, 5.2), (0.05, 5.6), (0.08, 4.5), (0.16, 4.3), (0.3, 4.7), (0.34, 5.5), (0.38, 4.6), (0.48, 4.3), (0.6, 4.7), (0.64, 5.5), (0.68, 4.6), (0.8, 4.3), (0.9, 4.6), (0.95, 5.6), (1, 5.4)]
    for x in (6, 96):
        post = s.lathe(P, (x, 4, Z), (x, 68, Z), rings)
        s.put(k, P, post, OAK)
        for t in (0.05, 0.34, 0.64, 0.95):
            s.put(k, P, s.both(s.lathe(P, (x, 4, Z), (x, 68, Z), [(a, b + 0.35) for a, b in rings]), np.abs(y - 4 - 64 * t) - 0.9), BRASS)
        s.put(k, P, s.ball(P, (x, 76, Z), 3.6), BRASS)
        s.put(k, P, s.ball(P, (x, 80.4, Z), 1.5), GOLD)
        k.fill(x - 1, 3, Z - 1, x + 1, 67, Z + 1, 'oak_planks')
    # The sign says how many there are.
    s.put(k, P, s.box(P, (51, 76.6, Z), (13.5, 4.6, 1.5), 0.6), {'dark_oak_planks': 4, 'stripped_dark_oak_wood[axis=x]': 1})
    s.put(k, P, s.both(s.box(P, (51, 76.6, Z), (14.6, 5.6, 0.9), 0.8), -s.box(P, (51, 76.6, Z), (12.6, 3.7, 3))), BRASS)
    for way in (1, -1):
        w = Z + way
        letters(k, '14', 51 - 6 * way, 79, w, 'south' if way > 0 else 'north', 'white_concrete')
        letters(k, '15', 51 + 6 * way, 79, w, 'south' if way > 0 else 'north', 'white_concrete')
        for i in range(-4, 5):
            k.set(51 - 6 * way + i * way, 77 + round(i * 0.45), w, 'red_concrete')
    for w in (Z - 3, Z + 3):
        strokes(k, 14, 88, 68, w, 3, salt=w)
    for w in (7, 17):
        strokes(k, 13, 89, 3, w, 3, salt=w * 3)
    # The rods, with a walk on each.
    for yk in ROWS:
        s.put(k, P, s.limb(P, (8, yk - 2.6, Z), (94, yk - 2.6, Z), 1.7), BRASS)
        for x in range(10, 93):
            k.fill(x, yk - 1, Z - 1, x, yk - 1, Z + 1, OLD)
            for w in (Z - 2, Z + 2):
                k.set(x, yk - 1, w, BRASS if x % 8 else GOLD).set(x, yk, w, RAIL)
                if x % 8 == 4:
                    k.set(x, yk + 1, w, LAMP)
    beads = [(17.6 + 14.2 * i, ROWS[0]) for i in range(5)] + [(84.4 - 14.2 * i, ROWS[1]) for i in range(5)] + [(17.6 + 14.2 * i, ROWS[2]) for i in range(4)] + [(84.4, ROWS[2])]
    kinds = (MOONS, STORM, RIME, EMBER, MOONS, STORM, EMBER, RIME, MOONS, EMBER, STORM, RIME, EMBER, MOONS, None)
    for n, ((x, yk), kind) in enumerate(zip(beads, kinds), 1):
        bead(k, (x, yk, Z), R, kind, n)
    for (x, yk), n in zip(beads, range(1, 16)):
        k.air(round(x - R) - 1, yk, Z - 1, round(x - R) + 3, yk + 2, Z + 1)
        if n < 15:
            k.air(round(x + R) - 3, yk, Z - 1, round(x + R) + 1, yk + 2, Z + 1)
        for u in range(round(x - R) - 1, round(x + R) + 2):
            for w in (Z - 1, Z, Z + 1):
                if k.empty(u, yk - 1, w):
                    k.set(u, yk - 1, w, OLD)
    for (x, yk), what in zip(beads, ROOMS):
        what(k, round(x), yk, Z)
        if what not in (thirteen, fifteen):
            u = next(u for u in range(yk + 2, yk + 9) if not k.empty(round(x), u + 1, Z))
            k.set(round(x), u, Z, HANG)
    # The stairs in the posts. The way goes back and forth, like a finger.
    stair_in(k, 6, Z, 6, 14, 1)
    stair_in(k, 96, Z, 14, 34, -1)
    stair_in(k, 6, Z, 34, 54, 1)
    # The deck, with a landing on both sides for people who jump.
    for x in range(12, 91):
        for w, way in ((Z - 4, -1), (Z + 4, 1)):
            if abs(x - 51) > 5:
                k.set(x, 7, w, RAIL if x % 6 else 'dark_oak_fence')
                if x % 12 == 0:
                    k.set(x, 8, w, LAMP)
    for way in (-1, 1):
        for w in range(5, 13):
            for x in range(-5, 6):
                if abs(x) + max(0, w - 9) * 1.2 < 6:
                    k.set(51 + x, 6, Z + w * way, BRASS if abs(x) == 5 or w == 12 else FLOOR)
                    if w < 9 or abs(x) < 3:
                        k.set(51 + x, 5, Z + w * way, OAK)
        for x in range(43, 60):
            k.soft(x, 5, Z + 5 * way, OAK).soft(x, 6, Z + 5 * way, FLOOR)
        for x in (46, 56):
            k.fill(x, 7, Z + 8 * way, x, 8, Z + 8 * way, 'dark_oak_fence').set(x, 9, Z + 8 * way, LAMP)
    deck_life(k, Z)
    k.settle()


def stair_in(k, cx, cz, y0, y1, way):
    """A stair in a post from the floor at y0 to the floor at y1, with a door at both ends on the side that way points to."""
    turn = 0 if way > 0 else 4
    k.fill(cx - 1, y0, cz - 1, cx + 1, y0, cz + 1, 'oak_planks')
    winding(k, cx, cz, y0 + 1, y1, 'dark_oak', 'stripped_dark_oak_log[axis=y]', turn)
    k.fill(cx - 1, y1 + 4, cz - 1, cx + 1, y1 + 4, cz + 1, 'oak_planks').set(cx, y1 + 1, cz, 'stripped_dark_oak_log[axis=y]').set(cx, y1 + 2, cz, LAMP)
    for y in (y0, y1):
        for x in range(2, 7):
            for w in (-1, 0, 1):
                k.air(cx + x * way, y + 1, cz + w, cx + x * way, y + 3, cz + w)
                if k.empty(cx + x * way, y, cz + w):
                    k.set(cx + x * way, y, cz + w, OLD)
    for y in range(y0 + 5, y1, 5):
        for w in (-1, 1):
            k.set(cx, y, cz + 5 * w, 'air').set(cx, y, cz + 4 * w, 'air').set(cx, y, cz + 3 * w, 'air').set(cx, y, cz + 2 * w, 'glass')


def bead(k, c, r, kind, n):
    """A world on a rod, with a room in the upper half of it."""
    if kind is None:
        P, d = world(k, c, r, None, n, paint=WHITE)
    else:
        P, d = world(k, c, r, kind, n * 3.7, dents=6)
    x, y, z = c
    s.put(k, P, s.both(s.ball(P, c, r - 1.75), y - 0.5 - P[1]), 'air')
    s.put(k, P, s.both(s.ball(P, c, r - 1.2), np.abs(P[1] - y + 1) - 0.4), FLOOR if kind != RIME else 'spruce_planks')
    if kind is None:
        return
    # Windows that look out between the neighbours, and the number.
    for a in (45, 135, 225, 315):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.put(k, P, s.both(s.limb(P, (x + dx * (r - 2.2), y + 2.0, z + dz * (r - 2.2)), (x + dx * (r + 1), y + 2.0, z + dz * (r + 1)), 1.25), -s.ball(P, c, r - 1.5), s.ball(P, c, r + 0.2)), 'glass')
    ink = 'white_concrete' if kind in (STORM, EMBER) else 'black_concrete'
    for way in (1, -1):
        write(k, str(n), c, r, y + 2, 1.0, ink, way)
    topping(k, P, c, r, kind)


def topping(k, P, c, r, kind):
    """What grows on a world: dark trees, firs and icicles, a mountain with a fire in it or a lamp on a pole."""
    x, y, z = c
    top = lambda a, b: next((v for v in range(int(y + r) + 2, int(y), -1) if not k.empty(round(x) + a, v, round(z) + b)), int(y))
    if kind == STORM:
        for a, b, h in ((-2, 1, 3), (2, -2, 2), (1, 3, 2)):
            v = top(a, b)
            k.fill(round(x) + a, v + 1, round(z) + b, round(x) + a, v + h, round(z) + b, 'warped_stem[axis=y]')
            for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k.set(round(x) + a + i, v + h + 1 - (abs(i) + abs(j)) // 1 * (h > 2), round(z) + b + j, 'warped_wart_block')
        v = top(-3, -2)
        k.fill(round(x) - 3, v + 1, round(z) - 2, round(x) - 3, v + 3, round(z) - 2, 'waxed_copper_block').set(round(x) - 3, v + 4, round(z) - 2, 'lightning_rod')
    elif kind == RIME:
        for a, b, h in ((-1, 2, 5), (3, -1, 4), (-3, -2, 3)):
            v = top(a, b)
            k.set(round(x) + a, v + 1, round(z) + b, 'spruce_log[axis=y]')
            for u in range(2, h + 1):
                w = 1 if (h - u) % 2 and u < h else 0
                k.set(round(x) + a, v + u, round(z) + b, 'spruce_leaves[persistent=true]')
                for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if w else ():
                    k.soft(round(x) + a + i, v + u, round(z) + b + j, 'spruce_leaves[persistent=true]')
            k.set(round(x) + a, v + h + 1, round(z) + b, 'snow_block' if h > 3 else 'snow[layers=3]')
        for a, b in ((-2, -3), (2, 3), (0, 1), (-4, 1)):
            v = next(v for v in range(int(y - r) - 1, int(y)) if not k.empty(round(x) + a, v, round(z) + b))
            k.fill(round(x) + a, v - 2, round(z) + b, round(x) + a, v - 1, round(z) + b, 'packed_ice')
    elif kind == EMBER:
        v = top(0, 0)
        s.put(k, P, s.lathe(P, (x, y + r - 1.2, z), (x, y + r + 2.6, z), [(0, 4.2), (0.5, 2.9), (1, 1.9)]), 'basalt[axis=y]')
        v = top(0, 0)
        k.set(round(x), v, round(z), 'campfire[lit=true]')
    else:
        v = top(2, 1)
        k.fill(round(x) + 2, v + 1, round(z) + 1, round(x) + 2, v + 4, round(z) + 1, RAIL).set(round(x) + 2, v + 5, round(z) + 1, 'end_rod')


def office(k, x, y, z):
    """One. Two chairs, two sheets and a wall that is full."""
    for u in range(-4, 5):
        for v in range(0, 4):
            if not k.empty(x + u, y + v, z - 5) or not k.empty(x + u, y + v, z - 6):
                k.set(x + u, y + v, z - 5, 'black_concrete' if (u + 9) % 2 or v == 3 else 'white_concrete')
    k.set(x - 2, y, z + 3, 'spruce_planks').set(x - 1, y, z + 3, 'spruce_planks').set(x + 1, y, z + 3, 'spruce_planks').set(x, y, z + 3, 'spruce_planks')
    k.set(x - 1, y, z + 4, 'dark_oak_stairs[facing=south]').set(x + 1, y, z + 4, 'dark_oak_stairs[facing=south]').set(x, y + 1, z + 3, LAMP)
    k.set(x - 3, y, z + 3, 'lectern[facing=south]').set(x + 3, y, z + 3, 'barrel[facing=up]').set(x + 3, y, z - 3, 'chiseled_bookshelf[facing=north]')
    k.note(x - 3, y, z + 2, 'Count, Night 1', 'Counted 14 worlds from the deck. Wrote it down. Went to bed.\nNight 2. Counted 15. Looked at the sheet for night 1. It says 15.',
           'I did not change it. Somebody did. We are all being very calm about it.', facing='north')
    k.note(x + 3, y, z + 2, 'Standing Order', 'Nobody counts alone. Two count and both say the number at the same moment.',
           'It fixes nothing. It is nice to say a number with somebody. We have kept the rule for that.', facing='north')


def bunks(k, x, y, z):
    k.bed(x - 1, y, z + 3, 'east', 'cyan').bed(x - 1, y, z - 3, 'east', 'light_blue').set(x + 2, y, z + 3, 'barrel[facing=up]').set(x + 2, y + 1, z + 3, LAMP).set(x + 2, y, z - 3, 'barrel[facing=up]').set(x + 2, y + 1, z - 3, 'candle[candles=2,lit=true]')
    k.set(x - 3, y, z - 3, 'water_cauldron[level=3]').rug(x - 2, z - 2, x + 2, z + 2, y, 'cyan', 'gray')


def larder(k, x, y, z):
    k.set(x - 3, y, z + 3, 'blue_ice').set(x - 3, y + 1, z + 3, 'cake').set(x - 2, y, z + 4, 'blue_ice').set(x - 2, y + 1, z + 4, 'snow_block').set(x, y, z + 4, 'barrel[facing=south]').set(x + 1, y, z + 4, 'barrel[facing=up]').set(x, y + 1, z + 4, 'barrel[facing=up]')
    k.set(x - 2, y, z - 4, 'packed_ice').set(x - 1, y, z - 4, 'chest[facing=south]').set(x + 2, y, z - 4, 'blue_ice').set(x + 3, y, z - 3, 'snow[layers=4]')


def kitchen(k, x, y, z):
    k.set(x - 1, y, z - 4, 'smoker[facing=south,lit=true]').set(x, y, z - 4, 'furnace[facing=south,lit=true]').set(x + 1, y, z - 4, 'crafting_table').set(x + 2, y, z - 4, 'water_cauldron[level=2]')
    k.table(x - 1, y, z + 3, 3, 1, 'spruce', ('cake',)).set(x - 2, y, z + 3, 'spruce_stairs[facing=west]').set(x + 2, y, z + 3, 'spruce_stairs[facing=east]').set(x - 3, y, z - 3, 'barrel[facing=up]')


def sheets(k, x, y, z):
    for u in range(-3, 4):
        for v in range(3):
            if k.empty(x + u, y + v, z - 4) and (abs(u) < 3 or v < 2):
                k.set(x + u, y + v, z - 4, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_2_occupied=true,slot_4_occupied=true]' if (u + v) % 3 else 'bookshelf')
    k.set(x - 2, y, z + 3, 'lectern[facing=south]').set(x + 1, y, z + 3, 'white_wool').set(x + 2, y, z + 3, 'white_wool').set(x + 1, y + 1, z + 3, 'white_carpet').set(x + 3, y, z + 3, 'barrel[facing=up]')
    k.note(x - 2, y, z + 2, 'Filing', 'All sheets are filed by number of worlds.\nThe drawer for 14 is empty. It was full on Monday.', facing='north')


def garden(k, x, y, z):
    for a, b in ((-3, 3), (-2, 3), (-2, 4), (2, 3), (1, 4), (3, 3), (-3, -3), (-2, -4), (2, -4), (3, -3), (0, 4), (-1, 4)):
        if k.empty(x + a, y, z + b):
            k.set(x + a, y - 1, z + b, 'moss_block').set(x + a, y, z + b, ('fern', 'warped_fungus', 'warped_roots', 'short_grass')[(a * 3 + b) % 4])
    k.set(x, y - 1, z - 3, 'moss_block').fill(x, y, z - 3, x, y + 2, z - 3, 'warped_stem[axis=y]')
    for a, b, d in ((0, 3, 0), (1, 3, 0), (-1, 3, 0), (0, 3, 1), (0, 3, -1), (0, 4, 0), (1, 2, 0), (-1, 2, 0)):
        k.soft(x + a, y + b, z - 3 + d, 'warped_wart_block')
    k.set(x + 1, y - 1, z - 3, 'moss_block').set(x + 1, y, z - 4, 'composter[level=5]')


def stones(k, x, y, z):
    """Seven. A handful of lodestones, still turning. They are what all this was made from."""
    k.fill(x - 1, y, z - 4, x + 1, y, z - 3, 'polished_blackstone').set(x, y + 1, z - 3, 'waxed_copper_bulb[lit=true]')
    for a, v, b in ((-2, 3, -3), (2, 2, -3), (-1, 1, -4), (1, 3, -2), (0, 4, -4)):
        if k.empty(x + a, y + v, z + b):
            k.set(x + a, y + v, z + b, 'lodestone')
            if k.empty(x + a, y + v + 1, z + b):
                k.set(x + a, y + v + 1, z + b, CHAIN)
    k.set(x - 1, y, z + 4, 'dark_oak_stairs[facing=south]').set(x + 1, y, z + 4, 'dark_oak_stairs[facing=south]').set(x + 3, y, z + 3, 'barrel[facing=up]').set(x + 3, y + 1, z + 3, LAMP)
    k.zone('subject', x, y, z - 2, x, y, z - 2)


def bath(k, x, y, z):
    k.fill(x - 1, y, z + 3, x + 1, y, z + 4, 'water_cauldron[level=3]').set(x - 2, y, z + 3, 'smooth_quartz').set(x + 2, y, z + 3, 'smooth_quartz').set(x + 2, y + 1, z + 3, 'candle[candles=3,lit=true]')
    k.set(x - 2, y, z - 4, 'white_wool').set(x - 1, y, z - 4, 'light_blue_wool').set(x + 1, y, z - 4, 'stripped_spruce_log[axis=x]').set(x + 2, y, z - 4, 'campfire[lit=true]').rug(x - 2, z - 2, x + 2, z + 2, y, 'white', 'light_blue')


def smithy(k, x, y, z):
    k.set(x - 2, y, z - 4, 'blast_furnace[facing=south,lit=true]').set(x, y, z - 3, 'anvil[facing=east]').set(x + 2, y, z - 4, 'grindstone[face=floor,facing=south]').set(x + 3, y, z - 3, 'waxed_copper_block')
    k.fill(x - 2, y, z + 4, x + 1, y, z + 4, 'waxed_cut_copper').set(x - 1, y + 1, z + 4, 'cc:moon_rind').set(x + 1, y + 1, z + 4, 'cc:rime_crust').set(x + 3, y, z + 3, 'barrel[facing=up]')
    k.stand(x - 3, y, z + 3, yaw=180, look='armillary')


def paints(k, x, y, z):
    """Ten. Everything for the next number."""
    for a, b, one in ((-3, 3, 'white_concrete_powder'), (-2, 4, 'water_cauldron[level=3]'), (0, 4, 'white_concrete_powder'), (1, 4, 'loom[facing=north]'), (3, 3, 'barrel[facing=up]')):
        k.set(x + a, y, z + b, one)
    for u, on in ((-3, (0, 1, 2)), (-1, (0, 1, 2)), (0, (0, 2)), (1, (1, 2))):
        for v in on:
            k.set(x + u, y + v, z - 4, 'white_concrete')
    for u in (-2, 2):
        k.fill(x + u, y, z - 4, x + u, y + 2, z - 4, 'black_concrete')
    k.loot(x + 3, y, z - 2, 'west', kind='barrel')
    k.note(x - 1, y, z + 3, 'Paint', 'White, one tin a number. There is always one tin more than there are numbers.\nWe have stopped sending them back.', facing='north')


def lookout(k, x, y, z):
    for a, b, way in ((-1, 4, 'north'), (1, 4, 'north')):
        k.set(x + a, y, z + b, 'dark_oak_stairs[facing=south]')
    k.set(x, y, z + 4, 'cartography_table').set(x, y + 1, z + 4, LAMP).set(x - 2, y, z - 4, 'waxed_copper_block').set(x - 2, y + 1, z - 4, 'waxed_copper_block').set(x - 2, y + 2, z - 4, 'lightning_rod[facing=north]')
    k.set(x + 1, y, z - 4, 'dark_oak_stairs[facing=north]').set(x + 3, y, z - 3, 'barrel[facing=up]')


def sickbay(k, x, y, z):
    k.bed(x - 1, y, z - 3, 'east', 'white').set(x + 2, y, z - 3, 'smooth_quartz').set(x + 2, y + 1, z - 3, 'candle[candles=1,lit=true]').set(x - 3, y, z - 3, 'brewing_stand').rug(x - 2, z - 2, x + 2, z + 2, y, 'white', 'red')
    k.set(x - 1, y, z + 4, 'smooth_quartz').set(x, y, z + 4, 'barrel[facing=up]').set(x + 2, y, z + 3, 'spruce_stairs[facing=south]')
    k.note(x + 1, y, z + 3, 'Patient 1', 'Counted alone. Says the number is right and it is the worlds that are wrong.\nTemperature normal. We have put his bed away from the window.', facing='north')


def thirteen(k, x, y, z):
    """Nobody stays in thirteen."""
    for a, b in ((-4, 2), (3, -3), (-2, 4), (2, 4), (1, -4), (-3, -2)):
        k.soft(x + a, y, z + b, 'cobweb')
    k.set(x - 1, y, z + 4, 'dark_oak_stairs[facing=south]').set(x, y, z + 4, 'dark_oak_planks').set(x, y + 1, z + 4, 'candle[candles=1,lit=false]').set(x + 2, y, z - 4, 'jack_o_lantern[facing=south]')
    k.note(x - 1, y, z - 3, 'Thirteen', 'Counted from outside. Please walk through it and say nothing.', facing='south')


def watch(k, x, y, z):
    """Fourteen. The last one with a lamp in it."""
    k.set(x + 1, y, z + 4, 'dark_oak_stairs[facing=south]').set(x, y, z + 4, 'spruce_planks').set(x, y + 1, z + 4, LAMP).bed(x - 2, y, z - 3, 'east', 'gray').set(x + 1, y, z - 3, 'barrel[facing=up]').set(x + 1, y + 1, z - 3, 'candle[candles=4,lit=true]').set(x + 3, y, z + 3, 'bell[attachment=floor,facing=east]')
    k
    k.note(x - 1, y, z + 3, 'Night Watch', 'It was not there at two. It was there at ten past.\nIt has no lamp and no number. Somebody has to go over with the paint.',
           'We drew straws. There were fifteen straws.', facing='north')


def fifteen(k, x, y, z):
    """It has counted them as well."""
    lit, wide = pixels('14')
    for i, j in lit:
        w = next(w for w in range(z - 2, z - 9, -1) if not k.empty(x - 3 + i, y + 4 - j, w))
        k.set(x - 3 + i, y + 4 - j, w, 'black_concrete')
    k.loot(x + 3, y, z + 2, 'west').set(x + 3, y, z, 'dark_oak_stairs[facing=east]')
    k.note(x + 2, y, z - 2, 'Count, Night 1', 'Counted fourteen of them from in here. Wrote it on the wall.\nThey have lamps. They walk from one to the next and touch the wall in each.',
           'They have not looked up yet.', facing='west')
    k.loot(x, y, z + 3, 'north', kind='barrel')
    # Somebody came as far as the door with the paint. A one is done.
    for v in range(-1, 4):
        w = next(w for w in range(z + 9, z, -1) if not k.empty(x - 3, y + v, w))
        k.set(x - 3, y + v, w, 'black_concrete')
    for u in range(-7, 4):
        w = z + 8
        k.set(x + u, y - 3, w, 'oak_planks').set(x + u, y - 3, w + 1, 'oak_planks')
    for u in (-6, 2):
        for v in range(y - 2, ROWS[2] + 11):
            k.set(x + u, v, z + 10, CHAIN)
        k.set(x + u, y - 3, z + 10, 'oak_planks').fill(x + u, y + 11, z + 3, x + u, y + 11, z + 10, 'oak_log[axis=z]')
    k.set(x - 1, y - 2, z + 9, 'white_concrete_powder').set(x + 1, y - 2, z + 9, 'cauldron').set(x - 5, y - 2, z + 9, LAMP)


ROOMS = (office, bunks, larder, kitchen, sheets, garden, stones, bath, smithy, paints, lookout, sickbay, thirteen, watch, fifteen)


def deck_life(k, z):
    k.set(20, 7, z + 2, 'dark_oak_stairs[facing=north]').set(22, 7, z + 2, 'dark_oak_stairs[facing=north]').set(21, 7, z + 2, 'barrel[facing=up]').set(21, 8, z + 2, LAMP)
    k.crates(30, 7, z - 2, 4).crates(70, 7, z + 2, 5).set(76, 7, z - 2, 'white_concrete_powder').set(77, 7, z - 2, 'cauldron').set(78, 7, z - 3, 'barrel[facing=up]')
    for x in (40, 62):
        k.set(x, 7, z - 2, 'spruce_stairs[facing=south]').set(x + 1, 7, z - 2, 'spruce_stairs[facing=south]').set(x + 2, 7, z - 2, 'spruce_stairs[facing=south]')


# the Winding Room

def winding_room(c):
    """A world with a key in its side. X is the axle: the crank of whoever is at the other end, the world, the key."""
    S = 22
    k = Void(c.build('orrery_winding_room', (96, 62, 47), 'the winding room: a small winter world with a brass key as high as a house in its side; three shifts wound it before one asked what it drove, and at the far end of the axle there is a second handle and somebody winds back'), S)
    X, Y, Z, R = 32, 26, 23, 20.5
    P = s.space(0, 0, 0, 95, 61, 46)
    y, C = P[1], (X, Y, Z)
    ball = s.ball(P, C, R)
    snow = skin(RIME, 5)

    def coat(a, b, d):
        # The weather has come off at the bottom and there is brass under it.
        if b < Y - 1 and grit(a, b, d, 4.2, 9) > 0.55 - (Y - 1 - b) * 0.075:
            return 'gold_block' if (a + 40) % 5 == 0 and (b + d) % 5 == 0 else 'waxed_cut_copper' if (a // 5 + b // 5 + d // 5) % 2 else 'waxed_copper_block'
        return snow(a, b, d)
    s.put(k, P, ball, coat)
    inside = s.ball(P, C, R - 1.8)
    s.put(k, P, inside, 'air')
    s.put(k, P, s.both(s.ball(P, C, R - 1.2), -s.ball(P, C, R - 2.4)), lambda a, b, d: 'waxed_cut_copper' if b % 6 == 0 and b < 40 else 'deepslate_tiles' if b < S else 'stripped_oak_wood[axis=y]' if (a + d) % 5 == 0 else 'oak_planks' if b < 38 else 'spruce_planks')
    # The three floors, and a well in the middle one for the spring.
    for v, block in ((13, {'cc:core_rock': 5, 'polished_deepslate': 2}), (S, FLOOR), (38, FLOOR)):
        s.put(k, P, s.both(s.ball(P, C, R - 1.8), np.abs(y - v) - 0.4), block)
    well = s.both(np.abs(P[0] - X) - 3.4, np.abs(P[2] - Z) - 11.4, np.abs(y - S) - 0.4)
    s.put(k, P, well, 'air')
    for v, turns in ((31, (30, 60, 120, 150, 210, 240, 300, 330)), (41, (45, 135, 225, 315))):
        flat = math.sqrt(R * R - (v - Y) ** 2)
        for a in turns:
            dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
            line = s.limb(P, (X + dx * (flat - 4), v, Z + dz * (flat - 4)), (X + dx * (flat + 3), v, Z + dz * (flat + 3)), 1.55)
            s.put(k, P, s.both(line - 1, s.ball(P, C, R + 0.4), -s.ball(P, C, R - 2.4)), 'waxed_cut_copper')
            s.put(k, P, s.both(line, s.ball(P, C, R + 0.4), -s.ball(P, C, R - 1.4)), 'glass')
            s.put(k, P, s.both(line, s.ball(P, C, R - 1.4)), 'air')
    axle(k, P, X, Y, Z)
    spring(k, X, Y, Z)
    works(k, P, X, Y, Z)
    key(k, P, X, Y, Z, R)
    other_end(k, P, X, Y, Z, R)
    # The seam where the two halves were joined is the road round it.
    d = np.sqrt((P[0] - X) ** 2 + (P[2] - Z) ** 2)
    s.put(k, P, s.both(d - 23.4, 19.4 - d, np.abs(y - S) - 0.4), lambda a, b, e: 'gold_block' if (a * 3 + e * 5) % 17 == 0 else 'waxed_cut_copper' if (a + e) % 2 else 'waxed_copper_block')
    s.put(k, P, s.both(d - 22.6, 19.6 - d, np.abs(y - S + 1) - 0.4), OLD)
    for i in range(72):
        a = TAU * i / 72
        q = round(X + 23 * math.cos(a)), round(Z + 23 * math.sin(a))
        if abs(q[0] - X) > 3:
            k.set(q[0], S + 1, q[1], 'waxed_copper_block' if i % 6 == 0 else RAIL)
            if i % 6 == 0:
                k.set(q[0], S + 2, q[1], LAMP)
    for way in (-1, 1):
        w = Z + way * 19
        k.air(X - 1, S + 1, min(w - 2, w + 2), X + 1, S + 4, max(w - 2, w + 2)).fill(X - 1, S, min(w - 3, w + 2), X + 1, S, max(w - 3, w + 2), 'waxed_cut_copper')
        for u in (-2, 2):
            k.fill(X + u, S + 1, w + way, X + u, S + 5, w + way, 'waxed_copper_block').set(X + u, S + 3, w + 2 * way, 'wall_torch[facing=%s]' % ('south' if way > 0 else 'north'))
        k.fill(X - 1, S + 5, w + way, X + 1, S + 5, w + way, GOLD)
    winding_life(k, X, Y, Z, S)
    cabin(k, P, X, Y, Z, R)
    k.settle()


def axle(k, P, X, Y, Z):
    s.put(k, P, s.drum(P, (3, Y, Z), (62, Y, Z), 1.5), 'waxed_copper_block')
    for x in (14, 24, 38, 50):
        s.put(k, P, s.drum(P, (x - 0.6, Y, Z), (x + 0.6, Y, Z), 2.5), GOLD)


def spring(k, X, Y, Z):
    """Three turns and a bit of blue steel. It has never been all the way down."""
    n = 520
    for i in range(n):
        t = i / (n - 1)
        a, r = 0.7 + t * TAU * 3.25, 2.4 + 7.9 * t
        y, z = round(Y + r * math.sin(a)), round(Z + r * math.cos(a))
        k.fill(X - 2, y, z, X + 2, y, z, 'waxed_oxidized_copper' if (i // 13) % 4 else 'waxed_oxidized_cut_copper')
    a = 0.7 + TAU * 3.25
    y, z = round(Y + 10.3 * math.sin(a)), round(Z + 10.3 * math.cos(a))
    k.fill(X - 3, y - 1, z, X + 3, y + 1, z, 'iron_block')
    for u in (-3, 3):
        k.fill(X + u, y, z, X + u, 38, z, 'waxed_copper_block')


def works(k, P, X, Y, Z):
    """The train of wheels on the west side, from the slow one on the axle to the one that swings."""
    gear(k, X - 8, Y, Z, 9, 'x', 'waxed_cut_copper', 'waxed_copper_block', 'iron_block', 6)
    for m in (-1, 1):
        gear(k, X - 8, Y + 5, Z + 13 * m, 4, 'x', 'gold_block', 'gold_block', 'iron_block', 4)
        s.put(k, P, s.drum(P, (X - 13, Y + 5, Z + 13 * m), (X - 5, Y + 5, Z + 13 * m), 0.6), 'iron_block')
    # The balance.
    s.put(k, P, s.hoop(P, (X - 14, Y, Z), (1, 0, 0), 7.2, 0.9, 0.7), 'waxed_oxidized_cut_copper')
    for i in range(3):
        a = 0.5 + math.pi * i / 3
        s.put(k, P, s.limb(P, (X - 14, Y - 7 * math.sin(a), Z - 7 * math.cos(a)), (X - 14, Y + 7 * math.sin(a), Z + 7 * math.cos(a)), 0.5), 'waxed_copper_block')
        for m in (-1, 1):
            s.put(k, P, s.ball(P, (X - 14, Y + 8.2 * m * math.sin(a), Z + 8.2 * m * math.cos(a)), 1.1), GOLD)


def key(k, P, X, Y, Z, R):
    x0 = X + R - 2
    s.put(k, P, s.drum(P, (x0 - 1, Y, Z), (x0 + 3, Y, Z), 7.2), BRASS)
    s.put(k, P, s.hoop(P, (x0 + 3, Y, Z), (1, 0, 0), 6.8, 0.8, 0.8), GOLD)
    s.put(k, P, s.drum(P, (x0, Y, Z), (66, Y, Z), 3.4), BRASS)
    for x in (58, 64):
        s.put(k, P, s.drum(P, (x - 0.8, Y, Z), (x + 0.8, Y, Z), 4.6), GOLD)
    s.put(k, P, s.egg(P, (69, Y, Z), (6.0, 6.0, 3.4)), BRASS)
    for m in (-1, 1):
        c = (76.5, Y + 9.8 * m, Z)
        ear = s.both(s.melt(np.hypot(P[0] - c[0], P[1] - c[1]) - 10.6, np.hypot(P[0] - 69, P[1] - Y) - 5.0, 4.0), np.abs(P[2] - Z) - 1.6)
        ear = s.both(ear, 4.7 - np.hypot(P[0] - c[0] - 1.0, P[1] - c[1] - 0.6 * m))
        s.put(k, P, ear, lambda a, b, d: 'waxed_cut_copper' if (a + b) % 2 else 'waxed_copper_block')
        rim = s.both(np.abs(np.hypot(P[0] - c[0], P[1] - c[1]) - 10.2) - 0.7, np.abs(P[2] - Z) - (2.4 if m > 0 else 1.6), 71 - P[0])
        s.put(k, P, rim, GOLD)
    # A thumb was here. It was a large one.
    tx, ty = 80.5, Y - 14.5
    for w in (Z - 2, Z + 2):
        for a in range(68, 92):
            for b in range(0, 20):
                u, v = (a - tx) / 1.0, (b - ty) / 1.35
                q = math.hypot(u * 0.92 + v * 0.3, v - u * 0.2)
                if q < 5.6 and int(q * 1.15) % 2 == 0 and not k.empty(a, b, Z + (1 if w > Z else -1)) and k.get(a, b, Z + (1 if w > Z else -1)) != GOLD:
                    k.set(a, b, Z + (1 if w > Z else -1), 'waxed_weathered_copper')
    # From the road up on to it, along it and up the ear.
    top = Y + 4
    for x in range(int(x0) + 2, 66):
        for w in range(-1, 2):
            v = next(v for v in range(Y + 9, Y, -1) if not k.empty(x, v, Z + w))
            if v < top:
                k.fill(x, v + 1, Z + w, x, top, Z + w, BRASS)
        if x > x0 + 4:
            for w in (-2, 2):
                k.set(x, top, Z + w, BRASS).set(x, top + 1, Z + w, RAIL if x % 5 else 'waxed_copper_block')
                if x % 5 == 0:
                    k.set(x, top + 2, Z + w, LAMP)
    for x in range(int(x0) + 2, 70):
        k.air(x, top + 1, Z - 1, x, top + 4, Z + 1)
    for i in range(9):
        w = Z + 11 - i
        for x in (55, 56):
            k.air(x, S_ROAD + i + 1, w, x, S_ROAD + i + 4, w).set(x, S_ROAD + i, w, 'waxed_cut_copper_stairs[facing=north]')
            if i:
                k.set(x, S_ROAD + i - 1, w, OLD)
    for x in range(52, 57):
        for w in range(Z + 10, Z + 14):
            k.soft(x, S_ROAD, w, 'waxed_cut_copper')
    seat(k, X, Y, Z, top)


def seat(k, X, Y, Z, top):
    """The hole in the upper ear is the best place to sit for a long way in any direction. The way there is inside the brass."""
    hx, hy = 77, Y + 10
    floor = next(v for v in range(hy, 0, -1) if not k.empty(hx, v, Z))
    x = 67
    for v in range(top + 1, floor + 3):
        k.air(x, v, Z, x, v, Z).set(x + 1, v, Z, 'waxed_copper_block' if v <= floor else 'air')
        if v <= floor + 1:
            k.set(x, v, Z, 'ladder[facing=west]')
    k.set(x + 1, floor + 1, Z, 'air').set(x, floor + 3, Z, BRASS)
    for u in range(x - 1, x + 1):
        k.air(u, top + 1, Z, u, top + 2, Z)
    for u in range(x + 1, hx):
        if not k.empty(u, floor, Z):
            k.air(u, floor + 1, Z, u, floor + 2, Z)
        for w in (-1, 1):
            for v in (floor + 1, floor + 2):
                if u < hx - 3:
                    k.soft(u, v, Z + w, BRASS)
    k.fill(hx - 3, floor, Z - 1, hx + 3, floor, Z + 1, 'waxed_cut_copper')
    for u in range(hx - 3, hx + 4):
        for w in (-1, 1):
            if k.empty(u, floor + 1, Z + w):
                k.set(u, floor + 1, Z + w, RAIL)
    k.set(hx + 3, floor + 1, Z, 'dark_oak_stairs[facing=east]').set(hx + 1, floor + 1, Z - 1, 'waxed_copper_block').set(hx + 1, floor + 2, Z - 1, LAMP)
    k.note(hx - 1, floor + 1, Z + 1, 'The Seat', 'You can see both ends from here. We sit with our backs to the other one.', facing='north')
    # And up to the rim, where the wind is.
    up = next(v for v in range(60, 0, -1) if not k.empty(hx, v, Z))
    for v in range(floor + 1, up + 1):
        k.set(hx + 2, v, Z, 'ladder[facing=west]').air(hx + 2, up + 1, Z, hx + 2, up + 2, Z)
        if k.empty(hx + 3, v, Z):
            k.set(hx + 3, v, Z, 'waxed_copper_block')
        if v > floor + 7 and not k.empty(hx + 1, v, Z) and v <= up:
            pass
    k.set(hx + 3, floor + 1, Z, 'waxed_copper_block').set(hx - 2, floor + 1, Z, 'dark_oak_stairs[facing=west]') if False else None
    for u in range(hx - 5, hx + 6):
        v = next((v for v in range(60, 0, -1) if not k.empty(u, v, Z)), None)
        for w in (-2, 2):
            if v and not k.empty(u, v, Z + w) and k.empty(u, v + 1, Z + w):
                k.set(u, v + 1, Z + w, RAIL)
    k.fill(87, 20, Z - 1, 87, 20, Z + 1, RAIL)
    v = next(v for v in range(60, 0, -1) if not k.empty(hx - 3, v, Z))
    k.loot(hx - 3, v + 1, Z, 'east')
    k.set(hx - 4, v + 1, Z - 1, 'waxed_copper_block').set(hx - 4, v + 2, Z - 1, LAMP)


S_ROAD = 22


def other_end(k, P, X, Y, Z, R):
    """Nobody has gone round to look. There is a crank, it is as large as the key and it is warm."""
    s.put(k, P, s.drum(P, (X - R - 1.6, Y, Z), (X - R + 2, Y, Z), 5.0), OLD)
    s.put(k, P, s.limb(P, (6, Y, Z), (6, Y + 13, Z - 5), 2.2, 1.8), OLD)
    s.put(k, P, s.ball(P, (6, Y, Z), 3.0), GOLD)
    s.put(k, P, s.lathe(P, (7, Y + 13, Z - 5), (0, Y + 13, Z - 5), [(0, 1.6), (0.2, 2.2), (0.6, 2.8), (0.9, 2.3), (1, 1.2)]), {'red_terracotta': 4, 'red_concrete': 1})
    for x in range(1, 6):
        if x % 2:
            k.set(x, Y + 15, Z - 5, 'stripped_oak_wood[axis=x]')


def tea(k, X, Z, S):
    x = X - 22
    k.set(x, S + 1, Z + 4, 'spruce_planks').set(x, S + 2, Z + 4, 'flower_pot').set(x + 1, S + 1, Z + 5, 'spruce_stairs[facing=south]').set(x + 1, S + 1, Z + 3, 'spruce_stairs[facing=north]')
    k.note(x + 1, S + 1, Z + 7, 'Tea', 'We put a cup out at this end of the shaft every evening. We do not wait to see.\nIn the morning it is empty and somebody has washed it.', facing='north')


def winding_life(k, X, Y, Z, S):
    """Three shifts, one bed, one crank."""
    tea(k, X, Z, S)
    v = S + 1
    # The well has a rail with a gap where the wheel is wound.
    for x in range(X - 4, X + 5):
        for w in range(Z - 12, Z + 13):
            if (abs(x - X) == 4 or abs(w - Z) == 12) and abs(w - Z) > 3 and k.empty(x, v, w) and not k.empty(x, S, w):
                k.set(x, v, w, RAIL)
    # The wheel the shift turns: round a drum on the axle, with a grip for every hand.
    x = X + 11
    for i in range(90):
        a = TAU * i / 90
        k.set(x, round(Y + 0.4 + 3.4 * math.sin(a)), round(Z + 3.4 * math.cos(a)), 'dark_oak_planks')
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        k.set(x, round(Y + 0.4 + 4.6 * math.sin(a)), round(Z + 4.6 * math.cos(a)), 'gold_block') if math.sin(a) > -0.5 else None
        for r in (1.6, 2.4):
            k.set(x, round(Y + 0.4 + r * math.sin(a)), round(Z + r * math.cos(a)), 'stripped_oak_wood[axis=x]')
    k.set(x + 3, v, Z - 5, 'lectern[facing=west]').set(x + 3, v, Z + 5, 'bell[attachment=floor,facing=east]').set(x + 2, v, Z + 7, 'dark_oak_stairs[facing=east]').set(x + 2, v, Z + 8, 'dark_oak_stairs[facing=east]').set(x + 1, v, Z - 8, 'barrel[facing=up]').set(x + 1, v + 1, Z - 8, LAMP)
    k.note(x + 1, v, Z - 5, 'Winding Roster', 'Shift 1 wound. Shift 2 wound. Shift 3 asked what it was winding.', 'The room agreed it was a good question. Shift 3 wound.', facing='west')
    k.note(X - 9, v, Z - 13, 'Logbook', 'The wheel turns easier every year. We have not oiled it.', 'We have stopped looking at what turns the other end of the shaft. It is better manners.', facing='south')
    k.set(X + 7, v, Z - 13, 'crafting_table').set(X + 8, v, Z - 12, 'barrel[facing=up]').set(X + 9, v, Z - 11, 'anvil[facing=north]')
    for a in range(20, 360, 40):
        q = round(X + 15.6 * math.cos(math.radians(a))), round(Z + 15.6 * math.sin(math.radians(a)))
        if k.empty(q[0], v, q[1]) and k.empty(q[0], v + 1, q[1]):
            k.set(q[0], v, q[1], 'waxed_copper_block').set(q[0], v + 1, q[1], LAMP)
    for q in ((X + 3, Z - 14), (X - 6, Z + 13), (X + 8, Z + 9), (X - 7, Z - 11), (X + 13, Z)):
        k.fill(q[0], 33, q[1], q[0], 37, q[1], CHAIN).set(q[0], 32, q[1], HANG)
    # Down to the store and up to the bed.
    k.air(X - 10, S, Z + 7, X - 8, S, Z + 9)
    winding(k, X - 9, Z + 8, 14, S, 'spruce', 'stripped_spruce_log[axis=y]', 1)
    k.air(X + 6, 38, Z - 7, X + 8, 38, Z - 5)
    winding(k, X + 7, Z - 6, S + 1, 38, 'spruce', 'stripped_spruce_log[axis=y]', 5)
    for q in [(X + 5, Z - 8 + i) for i in (0, 1, 3, 4)] + [(X + 5 + i, w) for i in range(1, 5) for w in (Z - 8, Z - 4)] + [(X + 9, Z - 8 + i) for i in range(1, 4)]:
        if k.empty(q[0], 39, q[1]) and not k.empty(q[0], 38, q[1]):
            k.set(q[0], 39, q[1], 'spruce_fence')
    # The bed is always warm. There are three of everything else.
    b = 39
    for x in range(X - 5, X + 6):
        k.fill(x, b, Z + 9, x, b + 3, Z + 9, 'oak_planks' if x % 3 else 'stripped_spruce_wood[axis=y]')
    k.bed(X - 1, b, Z + 7, 'east', 'red').set(X + 2, b, Z + 7, 'barrel[facing=up]').set(X + 2, b + 1, Z + 7, LAMP).rug(X - 3, Z + 4, X + 3, Z + 6, b, 'red', 'white')
    for x in (X - 3, X + 3):
        k.fill(x, b, Z + 7, x, b + 3, Z + 7, 'stripped_spruce_log[axis=y]')
    k.fill(X - 3, b + 3, Z + 7, X + 3, b + 3, Z + 7, 'stripped_spruce_wood[axis=x]')
    for x, colour in ((X - 2, 'red'), (X - 1, 'white'), (X, 'red'), (X + 1, 'white'), (X + 2, 'red')):
        k.set(x, b + 2, Z + 8, '%s_wall_banner[facing=north]' % colour) if False else None
    for i, colour in enumerate(('yellow', 'light_blue', 'red')):
        x = X - 13 + i
        w = Z - 5 + 5 * i
        # A chair, a mug and a pair of boots each.
        k.set(X - 9 + 3 * i, b, Z - 3, 'spruce_stairs[facing=north]').set(X - 9 + 3 * i, b, Z - 1, 'spruce_stairs[facing=south]' if i == 1 else 'oak_trapdoor[facing=south,half=bottom,open=false]')
        k.set(X - 9 + 3 * i, b + 1, Z - 2, 'flower_pot')
        k.set(X - 9 + 3 * i, b, Z + 9, '%s_wool' % colour).set(X - 9 + 3 * i, b + 1, Z + 9, '%s_carpet' % colour) if False else None
    k.fill(X - 10, b, Z - 2, X - 2, b, Z - 2, 'spruce_slab[type=top]').set(X - 6, b + 1, Z - 2, LAMP)
    k.stove(X - 3, b, Z - 9, 'south', 4).set(X - 4, b, Z - 9, 'barrel[facing=up]').set(X - 5, b, Z - 9, 'crafting_table').set(X - 6, b, Z - 9, 'water_cauldron[level=3]').set(X - 7, b, Z - 9, 'barrel[facing=south]')
    for x, colour in ((X + 7, 'yellow'), (X + 8, 'light_blue'), (X + 9, 'red')):
        k.set(x, b, Z + 6, 'spruce_planks').set(x, b + 1, Z + 6, colour + '_carpet').set(x, b, Z + 5, 'spruce_trapdoor[facing=north,half=bottom,open=false]')
    for q in ((X - 8, Z + 3), (X + 8, Z), (X, Z - 6), (X, Z + 3)):
        v = next(v for v in range(b + 1, 60) if not k.empty(q[0], v + 1, q[1]))
        k.set(q[0], v, q[1], HANG)
    k.loot(X + 9, b, Z + 3, 'west').stand(X + 5, b, Z + 8, yaw=150, look='armillary')
    k.note(X - 4, b, Z + 5, 'The Bed', 'Shift 1 gets up. Shift 2 lies down. Shift 3 waits on the stair.\nOne bed is enough. It has been warm for years.', facing='east')
    # The store.
    k.crates(X - 2, 14, Z + 8, 5).crates(X + 7, 14, Z + 3, 4).set(X + 6, 14, Z - 6, 'waxed_copper_block').set(X + 7, 14, Z - 6, 'waxed_cut_copper').set(X + 6, 15, Z - 6, LAMP).set(X - 7, 14, Z - 5, 'cauldron').set(X - 8, 14, Z - 5, 'barrel[facing=up]').set(X - 8, 15, Z - 5, LAMP)
    gear(k, X + 4, 14, Z - 9, 3, 'y', 'waxed_exposed_cut_copper', 'waxed_exposed_copper', 'iron_block', 4)
    k.loot(X - 4, 14, Z + 10, 'north', kind='barrel')


def conifer(k, x, y, z, h, snow=True):
    """A small fir with its first block at y. Snow lies on what it can lie on."""
    leaf = 'spruce_leaves[persistent=true]'
    for u in range(h + 1):
        down = h - u
        w = 0 if down == 0 else (1, 1, 2, 1, 2, 2, 3, 2)[min(down - 1, 7)] if u else 0
        for i in range(-w, w + 1):
            for j in range(-w, w + 1):
                if abs(i) + abs(j) <= w and (i or j):
                    k.soft(x + i, y + u, z + j, leaf)
        k.set(x, y + u, z, leaf if down < 2 else 'spruce_log[axis=y]')
    if snow:
        for u in range(h + 1):
            for i in range(-3, 4):
                for j in range(-3, 4):
                    if k.get(x + i, y + u, z + j) == 'spruce_leaves' and k.empty(x + i, y + u + 1, z + j) and (i * 3 + j + u) % 3:
                        k.set(x + i, y + u + 1, z + j, 'snow[layers=%d]' % (1 + (i + j + u) % 2))


def cabin(k, P, X, Y, Z, R):
    """The way out is through a house on the top of it. It snows there and it is always four in the afternoon."""
    y0 = 46
    for a in range(-3, 4):
        for b in range(-3, 4):
            k.fill(X + a, y0 - 1, Z + b, X + a, y0, Z + b, 'spruce_planks')
            edge = max(abs(a), abs(b)) == 3
            corner = abs(a) == 3 and abs(b) == 3
            for v in range(1, 4):
                k.set(X + a, y0 + v, Z + b, 'stripped_spruce_log[axis=y]' if corner else 'spruce_planks' if edge else 'air')
    for a in range(-1, 2):
        k.set(X + a, y0 + 2, Z - 3, 'glass_pane' if abs(a) < 1 else 'spruce_planks')
    k.set(X - 3, y0 + 2, Z, 'glass_pane').set(X + 3, y0 + 2, Z, 'glass_pane')
    k.gable(X - 3, Z - 3, X + 3, Z + 3, y0 + 4, 'smooth_quartz_stairs', 'spruce_planks', 'x', over=1)
    k.door(X, y0 + 1, Z + 3, 'south')
    for v in range(39, y0 + 1):
        k.set(X, v, Z - 2, 'ladder[facing=south]').set(X, v, Z - 3, 'spruce_planks')
        k.air(X, v, Z - 1, X, v, Z - 1) if v > 43 else None
    k.air(X, y0 + 1, Z - 2, X, y0 + 2, Z - 2)
    k.set(X - 2, y0 + 1, Z - 2, 'furnace[facing=south,lit=true]').fill(X - 2, y0 + 2, Z - 2, X - 2, y0 + 9, Z - 2, 'cobblestone_wall').set(X - 2, y0 + 10, Z - 2, 'campfire[lit=true]').set(X + 2, y0 + 1, Z - 2, 'barrel[facing=up]').set(X + 2, y0 + 2, Z - 2, LAMP).set(X + 2, y0 + 1, Z, 'spruce_stairs[facing=east]')
    for a in range(-8, 9):
        for b in range(-8, 9):
            v = next((v for v in range(50, 30, -1) if not k.empty(X + a, v, Z + b)), None)
            if v and max(abs(a), abs(b)) > 3 and v < 47 and (a * 7 + b * 3) % 5 and not (abs(a) < 2 and b > 0):
                k.set(X + a, v + 1, Z + b, 'snow[layers=%d]' % (1 + (a * a + b) % 3))
    for a, b, h in ((-7, 2, 7), (6, -6, 6), (-5, -7, 8), (8, 3, 5), (5, 8, 6), (-9, -3, 5), (-6, 8, 5)):
        v = next(v for v in range(50, 25, -1) if not k.empty(X + a, v, Z + b) and 'snow[' not in k.b.palette.get(k.b.grid[X + a, v, Z + b], ''))
        conifer(k, X + a, v + 1, Z + b, h)
    k.set(X + 3, y0 + 1, Z + 5, 'campfire[lit=true]') if not k.empty(X + 3, y0, Z + 5) else None


# the Lens House

LEATHER = {'brown_terracotta': 5, 'brown_wool': 3, 'brown_concrete': 1}


def lens_house(c):
    """A telescope as long as a street, on three legs on a world too small for it. It rises one block in two, so the way up through it is a ramp of half steps from the eye to the glass."""
    S, Z = 31, 19
    k = Void(c.build('orrery_lens_house', (110, 97, 39), 'the lens house: a brass telescope as long as a street on a small wet world; people walk in where the eye goes and out through the big glass at the other end, where a moon hangs with a luggage tag on it that says Spare'), S)
    P = s.space(0, 0, 0, 109, 96, 38)
    O, tilt = (53, 55, Z), math.degrees(math.atan(0.5))
    t, v, w = s.turned(P, O, 0, tilt)
    rho = np.hypot(v, w)
    W = (53, 14, Z)
    world(k, W, 15, STORM, 21)
    tripod(k, P, W, O, Z)
    draws(k, P, t, v, w, rho)
    walk_up(k, P, t, rho, S, Z)
    eye_deck(k, P, S, Z)
    spare(k, P, S, Z)
    portraits(k, P, W, Z)
    wet_world(k, W, S, Z)
    creepers(k, W, 15)
    for y in range(15, 23):
        k.set(53, y, Z + 15, CHAIN if k.empty(53, y, Z + 14) or y < 21 else GOLD)
    finder(k, P, t, v, w, O, Z)
    k.settle()


def starred(x, y, z):
    n = (x * 73856093 ^ y * 19349663 ^ z * 83492791) % 47
    return 'sea_lantern' if n == 0 else 'ochre_froglight' if n == 1 else 'black_concrete'


def draws(k, P, t, v, w, rho):
    """Three tubes that slide into each other. The first is bound in leather. Inside it is black, as it should be, and somebody has put stars on it."""
    def tube(a, b, r, paint):
        s.put(k, P, s.both(rho - r, np.abs(t - (a + b) / 2) - (b - a) / 2), paint)
    polish = lambda x, y, z: 'waxed_cut_copper' if (x + 2 * y) % 7 == 0 else 'waxed_copper_block'
    tube(-44, -21, 7.0, polish)
    tube(-22, 7, 9.0, polish)
    tube(4, 41, 11.4, LEATHER)
    for a in (-17, -12, 1.5):
        s.put(k, P, s.both(np.abs(rho - 9.0) - 0.5, np.abs(t - a) - 0.6), GOLD)
    for a, b, r, what in ((4, 9, 11.9, BRASS), (31, 42, 12.4, BRASS), (8.4, 9.8, 12.5, GOLD), (30.4, 31.8, 13.0, GOLD), (40.6, 42.4, 13.0, GOLD), (-22.6, -20.6, 9.7, GOLD), (3.4, 5.0, 12.5, GOLD), (-43, -41, 7.8, GOLD), (-24.5, -23.5, 7.7, GOLD)):
        tube(a, b, r, what)
    # The seam of the leather, sewn by somebody with long stitches.
    s.put(k, P, s.both(rho - 11.9, 10.7 - rho, np.abs(w - 0.5) - 0.9, -v, np.abs(t - 20) - 10), lambda x, y, z: 'white_wool' if x % 3 else None)
    # The cup for the eye.
    s.put(k, P, s.both(rho - (7.6 + (-44 - t) * 0.7), np.abs(t + 45.2) - 1.6), 'polished_blackstone')
    for a, b, r in ((-48, -21, 4.9), (-22, 7, 6.9), (5, 44, 9.4)):
        s.put(k, P, s.both(rho - r - 1.0, np.abs(t - (a + b) / 2) - (b - a) / 2, t - 40, -44 - t), starred)
    for a, b, r in ((-48, -20, 4.9), (-22, 6, 6.9), (5, 44, 9.4)):
        s.put(k, P, s.both(rho - r, np.abs(t - (a + b) / 2) - (b - a) / 2), 'air')
    # Black rings inside, to keep out light that comes from the wrong side.
    for a, r0, r1 in ((-20.5, 4.6, 7.5), (6.2, 6.6, 10), (18.5, 7.9, 10), (-7, 5.8, 7.5)):
        s.put(k, P, s.both(rho - r1, r0 - rho, np.abs(t - a) - 0.55), 'polished_blackstone')
    # The great glass.
    lens = s.both(np.abs(t - 35.5) - 0.6 - 2.0 * np.sqrt(np.maximum(1 - (rho / 9.8) ** 2, 0)), rho - 9.8)
    s.put(k, P, lens, lambda x, y, z: 'light_blue_stained_glass')
    s.put(k, P, s.both(rho - 10.4, 8.9 - rho, np.abs(t - 35.5) - 1.2), GOLD)


def tripod(k, P, W, O, Z):
    x, y = O[0], O[1]
    s.put(k, P, s.drum(P, (x, 38, Z), (x, 42.5, Z), 4.2), BRASS)
    s.put(k, P, s.drum(P, (x, 42, Z), (x, 43.4, Z), 5.4), GOLD)
    for a in (90, 210, 330):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        top, foot = (x + 3.2 * dx, 40, Z + 3.2 * dz), (x + 12.4 * dx, 21.5, Z + 12.4 * dz)
        s.put(k, P, s.limb(P, top, foot, 1.9, 1.5), OAK)
        mid = tuple((top[i] + foot[i]) / 2 for i in range(3))
        s.put(k, P, s.ball(P, mid, 2.3), BRASS)
        s.put(k, P, s.ball(P, foot, 2.0), GOLD)
        s.put(k, P, s.ball(P, top, 2.4), GOLD)
    # The fork that holds it and the two pins it turns on.
    for m in (-1, 1):
        s.put(k, P, s.limb(P, (x, 43.5, Z + 3 * m), (x, 47, Z + 11.4 * m), 1.7), BRASS)
        s.put(k, P, s.limb(P, (x, 47, Z + 11.4 * m), (x, y, Z + 11.4 * m), 1.7), BRASS)
        s.put(k, P, s.drum(P, (x, y, Z + 8.6 * m), (x, y, Z + 13.6 * m), 3.1), GOLD)
        gear(k, 43, 50, Z + 11 * m, 4, 'z', 'waxed_cut_copper', 'waxed_exposed_cut_copper', 'gold_block', 4)
        s.put(k, P, s.drum(P, (43, 50, Z + 8 * m), (43, 50, Z + 11 * m), 1.2), 'waxed_copper_block')
    s.put(k, P, s.limb(P, (x - 3, 40.5, Z - 3), (x - 15, 37.5, Z - 13), 0.9), BRASS)
    s.put(k, P, s.limb(P, (x - 12, 38.2, Z - 10.5), (x - 18, 36.7, Z - 15.5), 1.7), {'dark_oak_planks': 3, 'stripped_dark_oak_wood[axis=x]': 1})


def rise(x):
    """How high the walk is over the first deck, in halves."""
    return min(x, 83) - 13


def walk_up(k, P, t, rho, S, Z):
    inside = s.join(s.both(rho - 4.9, t + 21, 11 - P[0]), s.both(rho - 6.9, np.abs(t + 7.5) - 14), s.both(rho - 9.4, 4 - t, t - 42.4))
    cells = {}
    for a, b, d in np.argwhere(inside <= 0):
        cells.setdefault((int(a), int(d)), []).append(int(b))
    # Rooms on both sides of the ramp, each a step of four higher than the one before.
    left = [(15, 23), (24, 32), (33, 41), (42, 50), (51, 59), (60, 67), (68, 75), (76, 82)]
    right = [(15, 19), (20, 28), (29, 37), (38, 46), (47, 55), (56, 63), (64, 71), (72, 78), (79, 82)]
    plan = {}
    for side, rows in ((-1, left), (1, right)):
        for xa, xb in rows:
            n = rise((xa + xb) // 2)
            for x in range(xa, xb + 1):
                plan[x, side] = S + n // 2
    for (x, z), column in cells.items():
        n = rise(x)
        side = 0 if abs(z - Z) <= 1 or x >= 83 or x < 15 else 1 if z > Z else -1
        flat = S + n // 2 if side == 0 else plan[x, side]
        plank = 'spruce_planks' if side else 'dark_oak_planks'
        for y in column:
            if y <= flat:
                k.set(x, y, z, plank if y == flat else 'dark_oak_planks')
        if side == 0 and n % 2 and flat + 1 in column and 13 < x < 83:
            k.set(x, flat + 1, z, 'dark_oak_slab[type=bottom]')
    for x in range(15, 83):
        for side in (-1, 1):
            f, here = plan[x, side], S + rise(x) / 2
            z = Z + 2 * side
            if f - here >= 1.5 and k.empty(x, f + 1, z):
                k.set(x, f + 1, z, RAIL)
            if here - f >= 1.5:
                for y in range(f + 1, int(here) + 2):
                    if k.empty(x, y, z) and y <= here + 1:
                        k.set(x, y, z, 'dark_oak_fence')
    rooms(k, plan, S, Z)


def rooms(k, plan, S, Z):
    f = lambda x, side: plan[x, side] + 1
    L, R = -1, 1
    # The logs, a night to a book.
    for x in (16, 17, 21, 22, 25, 26, 30, 31):
        for side in (L, R):
            for z in range(Z + 2 * side, Z + 6 * side, side):
                y = f(x, side)
                if k.empty(x, y, z) and not k.empty(x, y, z + side):
                    for u in range(3):
                        if k.empty(x, y + u, z):
                            k.set(x, y + u, z, 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_5_occupied=true]' % ('south' if side < 0 else 'north') if (x + u) % 3 else 'bookshelf')
    k.set(28, f(28, L), Z - 3, 'lectern[facing=south]').set(23, f(23, R), Z + 3, 'barrel[facing=up]').set(23, f(23, R) + 1, Z + 3, LAMP)
    # The kitchen on the left, the bunks on the right.
    y = f(42, L)
    k.set(43, y, Z - 6, 'smoker[facing=south,lit=true]').set(44, y, Z - 6, 'crafting_table').set(45, y, Z - 6, 'water_cauldron[level=2]').set(48, y, Z - 5, 'spruce_slab[type=top]').set(48, y, Z - 4, 'spruce_slab[type=top]').set(48, y + 1, Z - 5, 'cake').set(48, y + 1, Z - 4, 'candle[candles=2,lit=true]').set(47, y, Z - 4, 'spruce_stairs[facing=west]').set(49, y, Z - 4, 'spruce_stairs[facing=east]')
    y = f(39, R)
    k.bed(39, y, Z + 5, 'east', 'brown').set(41, y, Z + 5, 'barrel[facing=up]').set(41, y + 1, Z + 5, LAMP).bed(42, y, Z + 5, 'east', 'white').rug(39, Z + 3, 44, Z + 3, y, 'brown', 'white')
    k.note(45, y, Z + 4, 'Bunks', 'One of us sleeps while the other one looks. We have never met. He leaves the bed very tidy.', facing='north')
    # Two more rooms before the big ones.
    y = f(34, L)
    k.set(35, y, Z - 5, 'chest[facing=south]').set(37, y, Z - 5, 'white_wool').set(38, y, Z - 5, 'light_gray_wool').set(38, y + 1, Z - 5, 'white_carpet').set(40, y, Z - 5, 'barrel[facing=up]').set(40, y + 1, Z - 5, LAMP)
    k.unset(35, y, Z - 5, 35, y, Z - 5).loot(35, y, Z - 5, 'south')
    y = f(52, L)
    k.fill(53, y, Z - 6, 57, y, Z - 6, 'spruce_planks').set(54, y + 1, Z - 6, 'flower_pot').set(56, y + 1, Z - 6, LAMP).set(55, y, Z - 5, 'spruce_stairs[facing=south]').set(53, y, Z - 4, 'loom[facing=south]')
    y = f(50, R)
    k.set(48, y, Z + 5, 'warped_stem[axis=y]').set(48, y + 1, Z + 5, 'warped_fungus').set(50, y, Z + 6, 'barrel[facing=north]').set(51, y, Z + 6, 'barrel[facing=north]').set(51, y + 1, Z + 6, 'barrel[facing=up]').set(53, y, Z + 5, 'dark_oak_stairs[facing=east]').set(53, y, Z + 4, 'dark_oak_stairs[facing=east]')
    # Where the glass is ground: a wheel, and the ones that came out wrong.
    y = f(60, L)
    k.set(62, y, Z - 6, 'grindstone[face=floor,facing=south]').set(63, y, Z - 6, 'smooth_stone').set(64, y, Z - 6, 'water_cauldron[level=3]').set(60, y, Z - 6, 'anvil[facing=east]')
    for i, x in enumerate((61, 63, 65)):
        k.disc(x, y + 1, Z - 8, 0.9, 'air') if False else None
        if k.empty(x, y + 1, Z - 8):
            k.set(x, y + 1, Z - 8, 'light_blue_stained_glass')
        if k.empty(x, y + 2, Z - 8):
            k.set(x, y + 2, Z - 8, 'light_blue_stained_glass')
    k.set(66, y, Z - 5, 'barrel[facing=up]').set(66, y + 1, Z - 5, LAMP).set(66, y, Z - 6, 'light_blue_stained_glass').set(66, y, Z - 7, 'barrel[facing=up]')
    # Charts.
    y = f(66, R)
    k.fill(65, y, Z + 6, 69, y, Z + 6, 'dark_oak_planks').set(66, y + 1, Z + 6, 'white_carpet').set(67, y + 1, Z + 6, 'white_carpet').set(69, y + 1, Z + 6, LAMP).set(67, y, Z + 5, 'dark_oak_stairs[facing=north]').set(65, y, Z + 4, 'cartography_table').set(70, y, Z + 4, 'lectern[facing=west]')
    k.stand(70, y, Z + 7, yaw=140, look='armillary')
    # A model of what can be seen, turning on a thread.
    y = f(72, L)
    for q in ((71, Z - 5), ):
        up = next(u for u in range(y, y + 20) if not k.empty(q[0], u + 1, q[1]))
        k.fill(q[0], y + 4, q[1], q[0], up, q[1], CHAIN)
        k.ball(q[0], y + 3, q[1], 1.2, 'gold_block')
        for a, b, d, what in ((3, 0, 0, 'cc:moon_rind'), (-3, 1, 1, 'cc:rime_crust'), (0, 1, 3, 'orange_terracotta'), (1, 0, -3, 'cc:storm_loam')):
            if k.empty(q[0] + a, y + 3 + b, q[1] + d):
                k.set(q[0] + a, y + 3 + b, q[1] + d, what)
        for a, d in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            k.soft(q[0] + a, y + 3, q[1] + d, 'lightning_rod[facing=%s]' % ('east' if a else 'south'))
    k.set(69, y, Z - 7, 'dark_oak_stairs[facing=north]').set(70, y, Z - 7, 'dark_oak_stairs[facing=north]').set(74, y, Z - 7, 'barrel[facing=up]').set(74, y + 1, Z - 7, LAMP)
    # The best chair in the house.
    y = f(76, L)
    g = S + rise(83) // 2 + 1
    k.fill(82, g, Z - 5, 84, g, Z - 3, 'red_wool').fill(82, g + 1, Z - 5, 82, g + 2, Z - 3, 'red_wool').set(83, g + 1, Z - 5, 'red_wool').set(84, g + 1, Z - 5, 'red_carpet').set(83, g + 1, Z - 3, 'red_wool').set(84, g + 1, Z - 3, 'red_carpet')
    k.set(86, g, Z - 4, 'red_carpet').set(84, g, Z - 7, 'dark_oak_planks').set(84, g + 1, Z - 7, LAMP).set(83, g, Z - 7, 'dark_oak_planks').set(83, g + 1, Z - 7, 'flower_pot')
    k.loot(84, g, Z + 6, 'west').set(83, g, Z + 7, 'barrel[facing=up]').set(83, g + 1, Z + 7, LAMP).set(84, g, Z + 3, 'lectern[facing=west]')
    k.note(84, g, Z + 4, 'Last Entry', 'We stopped counting the worlds and started counting the nights between counts. That number is the only one that stayed put.',
           'It is 14. It has been 14 for as long as I can remember it being a number.', facing='west')


def eye_deck(k, P, S, Z):
    """Where the one who looks sits. The small glass has been taken out and leans on the wall."""
    d = np.hypot(P[0] - 9, P[2] - Z)
    s.put(k, P, s.both(d - 8.8, np.abs(P[1] - S) - 0.4), lambda x, y, z: GOLD if (x - 9) ** 2 + (z - Z) ** 2 > 60 and (x + z) % 4 == 0 else 'spruce_planks' if (x - 9) ** 2 + (z - Z) ** 2 < 60 else 'waxed_cut_copper', soft=True)
    s.put(k, P, s.both(d - 8.8, d * 0 + np.abs(P[1] - S + 1) - 0.4, 6.4 - d), OLD, soft=True)
    for m in (-1, 1):
        s.put(k, P, s.limb(P, (4, S - 1, Z + 4 * m), (22, 32, Z + 3 * m), 0.8), 'dark_oak_wood[axis=x]', soft=True)
    for i in range(48):
        a = TAU * i / 48
        x, z = round(9 + 8.4 * math.cos(a)), round(Z + 8.4 * math.sin(a))
        if x < 15 and k.empty(x, S + 1, z) and not (z > Z + 5 and x > 9):
            k.set(x, S + 1, z, RAIL if i % 6 else 'waxed_copper_block')
            if i % 6 == 0:
                k.set(x, S + 2, z, LAMP)
    k.air(11, S + 1, Z - 1, 15, S + 3, Z + 1)
    k.set(9, S + 1, Z - 2, 'dark_oak_stairs[facing=west]').set(9, S + 1, Z - 4, 'lectern[facing=west]').set(6, S + 1, Z - 5, 'barrel[facing=up]').set(6, S + 2, Z - 5, 'candle[candles=3,lit=true]').set(5, S + 1, Z - 4, 'dark_oak_stairs[facing=west]')
    for y, z in ((1, 5), (1, 6), (2, 5), (2, 6), (3, 5)):
        k.soft(8, S + y, Z + z - 1, 'light_blue_stained_glass')
    k.note(9, S + 1, Z - 5, 'Lens Log', 'Night 14. Saw a world with no number. Went to put one on it. Somebody had left a tag. The tag says Spare.',
           'There is a smaller body at the edge of the glass that does not go round anything. It does not seem to mind.', facing='south')
    k.air(9, S + 1, Z + 6, 15, S + 3, Z + 8)
    for x in range(9, 15):
        for z in range(Z + 6, Z + 9):
            k.soft(x, S, z, 'spruce_planks')
    # Over to the world the legs stand on.
    s.bridge(k, (14, S + 1, Z + 7), (46, 27, Z + 6), 2.0, 3, 'dark_oak_slab', 'dark_oak_fence')


def spare(k, P, S, Z):
    """A moon nobody ordered, with a label so that nobody uses it."""
    c = (102.6, 69.5, Z)
    world(k, c, 6.2, MOONS, 3, dents=4)
    s.put(k, P, s.ball(P, c, 4.7), 'air')
    s.put(k, P, s.both(s.ball(P, c, 5.2), P[1] - 66.4), 'spruce_planks')
    # The string goes round it twice and has a knot.
    for n in ((1, 0, 0.25), (0.15, 0, 1)):
        s.put(k, P, s.hoop(P, c, n, 6.3, 0.62), 'white_wool')
    s.put(k, P, s.ball(P, (103, 62.6, Z), 1.7), 'white_wool')
    s.put(k, P, s.limb(P, (103, 62, Z), (103, 57.4, Z), 0.5), 'white_wool')
    tag = s.both(np.abs(P[0] - 102) - 4.5, np.abs(P[1] - 40.5) - 18.4, np.abs(P[2] - Z) - 0.9, np.abs(P[0] - 102) + (P[1] - 58.4) - 2.6)
    s.put(k, P, tag, {'birch_planks': 4, 'stripped_birch_wood[axis=y]': 1})
    s.put(k, P, s.hoop(P, (102, 55.5, Z), (0, 0, 1), 1.6, 0.8, 1.0), 'red_concrete')
    k.air(102, 55, Z - 1, 102, 56, Z + 1).set(102, 56, Z, 'white_wool').set(102, 57, Z, 'white_wool')
    for i, ch in enumerate('SPARE'):
        for way, z in (('south', Z + 1), ('north', Z - 1)):
            letters(k, ch, 102, 52 - 6 * i, z, way, 'black_concrete')
    # A plank from the big glass. The door in the moon is just as wide.
    y = 66
    k.air(84, y + 1, Z - 1, 94, y + 3, Z + 1)
    for x in range(86, 99):
        for z in range(Z - 1, Z + 2):
            if k.empty(x, y, z):
                k.set(x, y, z, 'spruce_planks' if x % 3 else 'dark_oak_planks')
    for x in (85, 86, 87, 88):
        for z in (Z - 2, Z + 2):
            for u in range(1, 5):
                if k.get(x, y + u, z) == 'light_blue_stained_glass':
                    k.set(x, y + u, z, GOLD)
        for z in range(Z - 2, Z + 3):
            if k.get(x, y + 4, z) == 'light_blue_stained_glass':
                k.set(x, y + 4, z, GOLD)
    for x in range(92, 97, 2):
        k.set(x, y + 1, Z + 1, 'spruce_fence') if False else None
    k.air(95, y + 1, Z - 1, 99, y + 3, Z + 1)
    # Somebody lives in it and looks back.
    k.bed(104, y + 1, Z - 2, 'east', 'light_gray').set(104, y + 1, Z + 3, 'barrel[facing=up]').set(104, y + 2, Z + 3, LAMP).set(102, y + 1, Z + 3, 'dark_oak_stairs[facing=south]').set(101, y + 1, Z - 3, 'waxed_copper_block').set(101, y + 2, Z - 3, 'lightning_rod[facing=west]')
    k.loot(106, y + 1, Z, 'west')
    k.note(103, y + 1, Z + 3, 'Nine', 'Somebody looks at me from the long house every night. I wave at nine.\nThey write something down. I hope it is about the waving.'.replace('\\\n', '\n'), facing='north')


def portraits(k, P, W, Z):
    """Under the legs, in the world: everybody they have a number for."""
    x0, x1, y0 = 42, 65, 8
    k.fill(x0 - 1, y0 - 1, Z - 4, x1 + 1, y0 + 6, Z + 4, 'dark_oak_planks').air(x0, y0, Z - 3, x1, y0 + 5, Z + 3).fill(x0, y0 - 1, Z - 3, x1, y0 - 1, Z + 3, FLOOR)
    for x in range(x0, x1 + 1, 4):
        k.fill(x, y0 + 5, Z - 3, x, y0 + 5, Z + 3, 'stripped_dark_oak_wood[axis=z]')
    looks = [('light_gray_concrete', 'gray_concrete'), ('green_terracotta', 'cyan_terracotta'), ('light_blue_concrete', 'white_concrete'), ('orange_concrete', 'red_terracotta'), ('white_concrete', 'light_gray_concrete'), ('cyan_concrete', 'green_concrete'),
             ('yellow_concrete', 'orange_terracotta'), ('blue_concrete', 'light_blue_concrete'), ('gray_concrete', 'light_gray_concrete'), ('red_concrete', 'orange_concrete'), ('lime_terracotta', 'green_terracotta'), ('light_blue_terracotta', 'white_concrete'), ('brown_concrete', 'yellow_terracotta')]
    spots = [(x0 + 2 + 4 * i, Z - 4) for i in range(6)] + [(x0 + 2 + 4 * i, Z + 4) for i in range(6)]
    for (x, z), (one, two) in zip(spots, looks):
        for i in (-1, 0, 1):
            for j in (0, 1, 2):
                k.set(x + i, y0 + 1 + j, z, one if (i + j) % 3 else two)
        for i in (-1, 1):
            k.set(x + i, y0 + 3, z, 'black_concrete') if (x // 4) % 2 else k.set(x + i, y0 + 1, z, 'black_concrete')
    for i in (-1, 0, 1):
        for j in (0, 1, 2):
            k.set(x0 - 1, y0 + 1 + j, Z + i, looks[12][(i + j) % 2]).set(x1 + 1, y0 + 1 + j, Z + i, 'white_concrete' if i or j != 1 else 'light_gray_concrete')
    for x in range(x0 + 4, x1, 4):
        for z, way in ((Z - 3, 'south'), (Z + 3, 'north')):
            k.set(x, y0 + 3, z, 'wall_torch[facing=%s]' % way)
    # The fifteenth frame, still on its stand.
    for x in (58, 60):
        k.fill(x, y0, Z, x, y0 + 3, Z, 'dark_oak_fence')
    k.fill(58, y0 + 1, Z, 60, y0 + 3, Z, 'white_concrete').fill(58, y0 + 4, Z, 60, y0 + 4, Z, 'dark_oak_slab[type=bottom]')
    k.set(57, y0, Z + 2, 'spruce_stairs[facing=south]').set(61, y0, Z + 2, 'white_concrete_powder').set(56, y0, Z - 3, 'barrel[facing=up]')
    k.rug(47, Z - 1, 55, Z + 1, y0, 'red', 'black')
    k.note(62, y0, Z, 'Portraits', 'We paint each of them on the night we give it its number. It is polite and it helps with the tax.\nFifteen frames came. We ordered fourteen.'.replace('\\\n', '\n'), facing='west')
    k.loot(43, y0, Z - 3, 'east', kind='barrel')
    # Down from between the legs.
    for y in range(y0, 30):
        if y > y0 + 5:
            k.fill(48, y, Z - 1, 48, y, Z + 1, 'polished_deepslate') if y < 27 else None
            k.air(47, y, Z, 47, y, Z)
        k.set(47, y, Z, 'ladder[facing=west]') if y < 29 else None
    for y in range(y0, y0 + 6):
        k.set(48, y, Z, 'dark_oak_log[axis=y]')
    k.set(48, 28, Z, 'dark_oak_log[axis=y]').set(48, 29, Z, LAMP)


def wet_world(k, W, S, Z):
    """Wet earth, dark trees and the rain that is about to come."""
    cx, cy, cz = W
    top = lambda x, z: next(v for v in range(34, 0, -1) if k.get(x, v, z) in ('storm_loam', 'moss_block', 'warped_wart_block', 'core_rock', 'polished_deepslate'))
    for x, z, h in ((61, Z + 6, 5), (52, Z - 11, 6), (65, Z + 2, 4)):
        v = top(x, z)
        k.fill(x, v + 1, z, x, v + h, z, 'warped_stem[axis=y]')
        for a in range(-3, 4):
            for b in range(-3, 4):
                r = abs(a) + abs(b)
                if r <= 3 and (r < 3 or (a + b) % 2):
                    k.soft(x + a, v + h + 1 - (r > 1), z + b, 'warped_wart_block')
                if r == 3 and (a * b) % 2 == 0 and (a + z) % 3 == 0:
                    k.soft(x + a, v + h - 1, z + b, 'warped_wart_block')
        k.soft(x, v + h + 2, z, 'warped_wart_block').soft(x + 1, v + h, z, 'shroomlight')
    for x in range(40, 67):
        for z in range(Z - 13, Z + 14):
            if (x - cx) ** 2 + (z - cz) ** 2 < 170:
                v = top(x, z)
                n = (x * 7 + z * 13 + x * z) % 11
                if k.empty(x, v + 1, z) and n < 3 and abs(z - Z) > 1:
                    k.set(x, v, z, 'moss_block').set(x, v + 1, z, ('warped_roots', 'fern', 'nether_sprouts')[n]) if n != 2 else k.set(x, v + 1, z, 'moss_carpet')
    # Somebody has put a fence round the top, after the first one walked off.
    for i in range(240):
        a = TAU * i / 240
        x, z = round(cx + 10.3 * math.cos(a)), round(cz + 10.3 * math.sin(a))
        v = next(v for v in range(32, 0, -1) if not k.empty(x, v, z) and k.get(x, v, z) not in ('dark_oak_fence', 'warped_roots', 'fern', 'nether_sprouts', 'moss_carpet', 'warped_stem', 'shroomlight'))
        if v < 31 and k.get(x, v, z) not in ('dark_oak_slab', 'polished_deepslate'):
            k.set(x, v + 1, z, 'dark_oak_fence')
    # A path from the bridge to the hatch.
    for x, z in ((45, Z + 5), (45, Z + 4), (46, Z + 4), (46, Z + 3), (46, Z + 2), (46, Z + 1), (46, Z), (45, Z + 3), (47, Z + 3), (45, Z + 2), (45, Z + 1), (45, Z)):
        v = top(x, z)
        k.set(x, v, z, 'polished_deepslate').air(x, v + 1, z, x, v + 3, z)
    k.set(49, top(49, Z + 4) + 1, Z + 4, 'barrel[facing=up]').set(49, top(49, Z + 4) + 2, Z + 4, LAMP)


def creepers(k, c, r, earth=('storm_loam', 'moss_block', 'warped_wart_block', 'core_rock')):
    """What grows down the steep sides of a world. Whoever slips can climb back."""
    cx, cy, cz = c
    top = {}
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            v = next((v for v in range(int(cy + r) + 1, int(cy) - 1, -1) if k.get(x, v, z) in earth), None)
            if v:
                top[x, z] = v
    for (x, z), v in top.items():
        for dx, dz, face in ((1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')):
            high = top.get((x + dx, z + dz), 0)
            if high >= v + 2 and all(k.empty(x, u, z) for u in range(v + 1, high + 1)) and all(not k.empty(x + dx, u, z + dz) for u in range(v + 1, high + 1)):
                for u in range(v + 1, high + 1):
                    k.set(x, u, z, 'vine[%s=true]' % face)
                break


def finder(k, P, t, v, w, O, Z):
    """A small one on the back of the big one, to find where to point the big one. There is a chair beside it."""
    up = np.hypot(v - 15.6, w)
    s.put(k, P, s.both(up - 2.3, np.abs(t - 20) - 13), BRASS)
    s.put(k, P, s.both(up - 3.1, np.abs(t - 32) - 2.4), GOLD)
    s.put(k, P, s.both(up - 2.9, np.abs(t - 8) - 1.0), 'polished_blackstone')
    s.put(k, P, s.both(up - 2.1, np.abs(t - 33.6) - 0.9), 'light_blue_stained_glass')
    for a in (12, 27):
        s.put(k, P, s.both(up - 3.2, np.abs(t - a) - 0.7), GOLD)
        s.put(k, P, s.both(np.abs(t - a) - 0.7, np.abs(w) - 1.2, np.abs(v - 12.5) - 1.8), BRASS)
    # Up from the charts through the back of it.
    x, z = 72, Z + 5
    low = next(u for u in range(71, 45, -1) if not k.empty(x - 1, u, z)) + 1
    top = next(u for u in range(96, 45, -1) if not k.empty(x, u, z))
    for u in range(low, top + 1):
        k.set(x, u, z, 'stripped_dark_oak_log[axis=y]').set(x - 1, u, z, 'ladder[facing=west]')
    yd = top
    for a in range(-5, 5):
        for b in range(-1, 5):
            if (a, b) != (-1, 0):
                k.fill(x + a, yd, z + b, x + a, yd, z + b, 'spruce_planks')
            k.air(x + a, yd + 1, z + b, x + a, yd + 3, z + b)
            if a in (-5, 4) or b == 4:
                k.set(x + a, yd + 1, z + b, RAIL if (a + b) % 4 else 'waxed_copper_block')
                if (a + b) % 4 == 0:
                    k.set(x + a, yd + 2, z + b, LAMP)
    k.set(x - 1, yd, z, 'ladder[facing=west]').set(x + 2, yd + 1, z + 1, 'dark_oak_stairs[facing=west]').set(x + 2, yd + 1, z + 3, 'barrel[facing=up]')
    k.note(x + 1, yd + 1, z + 3, 'On the Roof', 'Up here you can see them all with nothing in front of your eye. We come up when we want to stop looking.', facing='west')


# the Uncounted

ORDER = (MOONS, STORM, RIME, EMBER, MOONS, STORM, EMBER, RIME, MOONS, EMBER, STORM, RIME, EMBER, MOONS)
# How big each of the fourteen is and how high its middle hangs over the floor. The four that are seven across the middle have rooms.
HUNG = ((6.2, 15), (5.0, 7), (7.0, 1), (4.4, 21), (5.6, -4), (7.0, 1), (4.2, 12), (6.4, 19), (5.2, -5), (7.0, 1), (4.6, 13), (6.0, 23), (7.0, 1), (5.0, 9))


def the_uncounted(c):
    """The great orrery. A table with a dial on it that stands on one foot on nothing, fourteen worlds on brass arms round it and a fifteenth arm that holds nothing."""
    F = 30
    k = Void(c.build('orrery_the_uncounted', (105, 93, 105), 'the great orrery: a dial as wide as a square on one brass foot, fourteen worlds on arms round it, each with its number, and a fifteenth arm with an empty claw and a sign that says Spare; what belongs in the claw goes round nothing and is not pleased'), F)
    X = Z = 52
    P = s.space(0, 0, 0, 104, 92, 104)
    x, y, z = P
    flat, turn = np.hypot(x - X, z - Z), np.degrees(np.arctan2(z - Z, x - X))
    stand(k, P, X, F, Z)
    dial(k, X, F, Z)
    road(k, P, X, F, Z, flat)
    for i, ((r, h), kind) in enumerate(zip(HUNG, ORDER), 1):
        a = 90 + 24 * i + {3: 1.6, 6: 1.6, 10: 1.6, 13: 1.6}.get(i, 0)
        hung(k, X, F, Z, i, a, r, h, kind)
    claw(k, P, X, F, Z)
    hoops(k, P, X, F, Z)
    works_below(k, P, X, F, Z)
    ways(k, X, F, Z)
    four_rooms(k, X, F, Z)
    benches(k, X, F, Z)
    k.loot(X + 9, F + 1, Z + 28, 'north').loot(X - 9, F + 1, Z + 28, 'north')
    k.stand(X + 6, F + 1, Z + 28, yaw=180, look='armillary')
    k.note(X - 6, F + 1, Z + 28, 'Last Count', 'We counted every world and went round again. There was always one left over.',
           'We called it the remainder and then the spare and then the moon. It goes round nothing. We never counted it. That is why it is still counting us.', facing='north')
    k.lair((X, F + 1, Z), (X, F + 1, Z + 26))
    k.thrift = True
    k.settle()


PROFILE = [(0, 15.5), (0.06, 16.4), (0.10, 15.4), (0.15, 10.5), (0.20, 7.4), (0.27, 5.9), (0.34, 5.6), (0.39, 7.0), (0.42, 7.6), (0.45, 6.6), (0.50, 5.8), (0.55, 6.4), (0.59, 11.0), (0.65, 18.5), (0.75, 25.0), (0.86, 29.8), (0.94, 32.0), (1.0, 32.6)]


def inside_of(P, X, F, Z):
    return s.both(s.lathe(P, (X, 1.4, Z), (X, F + 2.3, Z), [(a, b - 0.9) for a, b in PROFILE]), 20.6 - P[1], P[1] - (F - 2.4))


def stand(k, P, X, F, Z):
    x, y, z = P
    foot = s.lathe(P, (X, -0.5, Z), (X, F + 0.4, Z), PROFILE)

    def metal(a, b, d):
        t = math.degrees(math.atan2(d - Z, a - X)) % 24
        if b >= F - 1 or 11.4 < b < 13.6 or b in (2, 17):
            return GOLD
        return 'waxed_copper_block' if t < 12 and b > 17 else 'waxed_cut_copper'
    s.put(k, P, foot, metal)
    # Felt under the foot.
    k.disc(X, 0, Z, 15.2, 'green_wool')
    k.disc(X, 0, Z, 4, 'dark_oak_planks')
    s.put(k, P, s.both(s.lathe(P, (X, -0.5, Z), (X, F + 0.4, Z), [(a, b - 1.0) for a, b in PROFILE]), np.abs(y - 20) - 0.4), FLOOR)
    # The big wheels round the stem.
    gear(k, X, 8, Z, 12, 'y', 'waxed_cut_copper', 'waxed_exposed_cut_copper', 'waxed_copper_block', 6)
    gear(k, X, 15, Z, 9, 'y', 'waxed_exposed_cut_copper', 'waxed_cut_copper', 'waxed_copper_block', 5)
    for a in (20, 140, 260):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        gear(k, round(X + 16.5 * dx), 8, round(Z + 16.5 * dz), 4, 'y', 'gold_block', 'gold_block', 'iron_block', 3)
        s.put(k, P, s.drum(P, (X + 16.5 * dx, 3, Z + 16.5 * dz), (X + 16.5 * dx, 22, Z + 16.5 * dz), 0.9), 'waxed_copper_block')
    s.put(k, P, foot, metal, soft=True, keep=s.both(np.hypot(x - X, z - Z) - 6.5, y - 17))


def dial(k, X, F, Z):
    """What one stands on: a blue sky with a gold sun in the middle, the eight faces of the moon round it and a white ring with fourteen numbers and room for one more."""
    sign = [pixels(str(n)) for n in range(1, 15)] + [(set(), 3)]
    for a in range(-33, 34):
        for d in range(-33, 34):
            r = math.hypot(a, d)
            if r > 32.7:
                continue
            t = math.degrees(math.atan2(d, a)) % 360
            n = ((a + 40) * 7919 ^ (d + 40) * 104729) % 53
            what = 'lapis_block' if n in (7, 19, 31, 43) else 'blue_concrete'
            if r < 21 and n == 0:
                what = 'sea_lantern'
            elif r < 21 and n in (1, 2):
                what = 'gold_block'
            # The sun.
            ray = abs((t % 30) - 15)
            if r < 3.7:
                what = 'gold_block' if r > 1.2 else 'ochre_froglight'
            elif r < 8.4 and ray > 15 - (8.4 - r) * 2.3:
                what = 'gold_block' if (t // 30) % 2 else 'waxed_copper_block'
            # The moon, from new to full and back.
            for i in range(8):
                u0 = math.radians(45 * i + 22.5)
                p, q = a - 14 * math.cos(u0), d - 14 * math.sin(u0)
                side = -p * math.sin(u0) + q * math.cos(u0)
                along = p * math.cos(u0) + q * math.sin(u0)
                if p * p + q * q < 9.6:
                    edge = math.cos(TAU * i / 8) * math.sqrt(max(0, 9.6 - along * along))
                    lit = side > edge if i <= 4 else side < -edge
                    what = 'smooth_quartz' if lit else 'black_concrete'
                elif p * p + q * q < 14:
                    what = 'waxed_cut_copper'
            if 20.6 < r <= 21.6 or 29.6 < r <= 30.6:
                what = 'gold_block'
            elif 21.6 < r <= 29.6:
                what = 'smooth_quartz' if (a * 3 + d * 5) % 7 else 'calcite'
                for i in range(15):
                    u0 = math.radians(114 + 24 * i)
                    side = -a * math.sin(u0) + d * math.cos(u0)
                    along = a * math.cos(u0) + d * math.sin(u0)
                    if along > 0 and abs(side) < 5.5:
                        lit, wide = sign[i]
                        size = 1.25
                        if (math.floor(side / size + wide / 2), math.floor((28.9 - along) / size)) in lit and i < 14:
                            what = 'black_concrete' if i % 4 else 'red_concrete'
                if abs((t - 6) % 24 - 12) < 1.0 and r < 23.4:
                    what = 'black_concrete'
            elif r > 30.6:
                what = 'waxed_cut_copper' if (a + d) % 2 else 'waxed_copper_block'
            k.set(X + a, F, Z + d, what)
            for b in range(1, 9):
                k.air(X + a, F + b, Z + d, X + a, F + b, Z + d)
    for i in range(300):
        t = TAU * i / 300
        q = round(X + 32 * math.cos(t)), round(Z + 32 * math.sin(t))
        lamp = int(math.degrees(t)) % 12 == 0
        k.set(q[0], F + 1, q[1], 'waxed_copper_block' if lamp else RAIL)
        if lamp:
            k.set(q[0], F + 2, q[1], LAMP)


def road(k, P, X, F, Z, flat):
    """The ring outside the worlds. It is where people land."""
    y = P[1]
    s.put(k, P, s.both(flat - 51.6, 47.4 - flat, np.abs(y - F) - 0.4), lambda a, b, d: 'gold_block' if int(math.degrees(math.atan2(d - Z, a - X)) + 360) % 24 in (0, 1) else 'waxed_cut_copper' if (a + d) % 2 else 'waxed_exposed_cut_copper')
    s.put(k, P, s.both(flat - 51.0, 48.2 - flat, np.abs(y - F + 1) - 0.4), OLD)
    for r, step in ((51.2, 480), (47.8, 440)):
        for i in range(step):
            t = TAU * i / step
            q = round(X + r * math.cos(t)), round(Z + r * math.sin(t))
            if r > 50 and min(abs(q[0] - X), abs(q[1] - Z)) < 5:
                continue
            k.set(q[0], F + 1, q[1], RAIL)
    for i in range(15):
        t = math.radians(102 + 24 * i)
        for r in (51.2, 47.8):
            q = round(X + r * math.cos(t)), round(Z + r * math.sin(t))
            k.set(q[0], F + 1, q[1], 'waxed_copper_block').set(q[0], F + 2, q[1], LAMP)


def benches(k, X, F, Z):
    """Where people land there is a bench to wait on, for the next one or for the count."""
    y = F + 1
    for q, way in (((X - 7, Z + 49), 'south'), ((X + 7, Z - 49), 'north')):
        for i in range(3):
            k.set(q[0] + i - 1, y, q[1], 'dark_oak_stairs[facing=%s]' % way)
        k.set(q[0] + 2, y, q[1], 'barrel[facing=up]').set(q[0] + 2, y + 1, q[1], LAMP)
    for q, way in (((X + 49, Z + 7), 'east'), ((X - 49, Z - 7), 'west')):
        for i in range(3):
            k.set(q[0], y, q[1] + i - 1, 'dark_oak_stairs[facing=%s]' % way)
        k.set(q[0], y, q[1] + 2, 'barrel[facing=up]').set(q[0], y + 1, q[1] + 2, LAMP)
    k.note(X - 9, y, Z + 49, 'Visitors', 'Please do not touch the worlds. Please do not count them out loud.\nIf you make it fifteen, keep it to yourself.', facing='north')


def arm(k, a, y0, reach, y1, X, Z, thick=1.15):
    """A brass arm from the works out to reach and up to y1."""
    dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
    at = lambda r, v: (X + r * dx, v, Z + r * dz)
    line = [at(4, y0 + 1), at(reach - 9, y0 - 1.2), at(reach - 3, y0 + 0.4), at(reach, y0 + 4), at(reach, y1)] if y1 > y0 + 4 else [at(4, y0 + 1), at(reach - 7, y0 - 1.5), at(reach - 2, y0), at(reach, y1)]
    xs, ys, zs = zip(*line)
    P = s.space(max(0, int(min(xs)) - 3), max(0, int(min(ys)) - 3), max(0, int(min(zs)) - 3), min(104, int(max(xs)) + 3), int(max(ys)) + 3, min(104, int(max(zs)) + 3))
    for p, q in zip(line, line[1:]):
        s.put(k, P, s.limb(P, p, q, thick), BRASS, soft=True)
    s.put(k, P, s.ball(P, line[-2], thick + 0.8), GOLD)


def hung(k, X, F, Z, i, a, r, h, kind):
    dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
    reach = 40.4
    c = (X + reach * dx, F + h, Z + reach * dz)
    if h == 1:
        c = tuple(map(round, c))
    low = c[1] - r
    y0 = min(24 - 3 * (i % 3), low - 5)
    arm(k, a, y0, reach, low + 0.5, X, Z)
    P, d = world(k, c, r, kind, i * 3.7, dents=5)
    s.put(k, P, s.both(s.ball(P, c, r + 0.7), P[1] - (low + 1.3)), GOLD)
    number_on(k, P, d, str(i), c, r, (-dx, -dz), 1.0 if r < 6 or i > 9 else 1.25, 'white_concrete' if kind in (STORM, EMBER) else 'black_concrete')
    number_on(k, P, d, str(i), c, r, (dx, dz), 1.0, 'white_concrete' if kind in (STORM, EMBER) else 'black_concrete')
    if h != 1:
        topping(k, P, c, r, kind)


def number_on(k, P, d, text, c, r, toward, scale, block):
    """A number on the side of a ball that looks to where toward points."""
    lit, wide = pixels(text)
    lit = set(lit)
    nx, nz = toward
    x, y, z = P
    face = (x - c[0]) * nx + (z - c[2]) * nz
    side = -(-(x - c[0]) * nz + (z - c[2]) * nx)
    shell = (d <= 0) & (d > -1.5) & (face > r * 0.3)
    x0, y0, z0 = int(x[0, 0, 0]), int(y[0, 0, 0]), int(z[0, 0, 0])
    for p in np.argwhere(shell):
        u, v = float(side[tuple(p)]), float(y[tuple(p)] - c[1])
        if (math.floor(u / scale + wide / 2), math.floor((2.5 * scale - v) / scale)) in lit:
            q = (int(p[0]) + x0, int(p[1]) + y0, int(p[2]) + z0)
            if not k.empty(*q):
                k.set(*q, block)


def claw(k, P, X, F, Z):
    """The fifteenth arm. It is in good order and holds nothing."""
    zc, yc = Z + 40, F + 32
    arm(k, 90, 20, 40, yc - 8, X, Z, 1.4)
    c = (X, yc, zc)
    s.put(k, P, s.lathe(P, (X, yc - 11, zc), (X, yc - 5.5, zc), [(0, 1.6), (0.3, 2.8), (0.5, 2.2), (0.8, 4.2), (1, 4.8)]), GOLD)
    for a in range(45, 405, 90):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        line = [(X + r * dx, yc + v, zc + r * dz) for r, v in ((3.4, -6.2), (6.4, -3.6), (7.4, 0.2), (6.6, 3.6), (5.0, 5.6))]
        for p, q, w in zip(line, line[1:], (1.1, 1.0, 0.9, 0.8)):
            s.put(k, P, s.limb(P, p, q, w), BRASS)
        s.put(k, P, s.ball(P, line[-1], 1.0), GOLD)
    # The sign was ordered with it.
    y0, z0 = F + 17, Z + 35
    s.put(k, P, s.box(P, (X, y0 - 2, z0), (16.5, 5.2, 0.8), 0.4), {'birch_planks': 4, 'stripped_birch_wood[axis=x]': 1})
    s.put(k, P, s.both(s.box(P, (X, y0 - 2, z0), (17.4, 6.0, 1.0), 0.4), -s.box(P, (X, y0 - 2, z0), (15.6, 4.4, 3))), BRASS)
    for way, z in (('north', z0 - 1), ('south', z0 + 1)):
        letters(k, 'SPARE', X, y0, z, way, 'black_concrete')
    for m in (-1, 1):
        s.put(k, P, s.limb(P, (X + 9 * m, y0 + 3.4, z0), (X + 1.6 * m, yc - 9, zc), 0.6), 'waxed_copper_block')


def hoops(k, P, X, F, Z):
    """Two great circles over everything, one that leans, and the lamp in the place of the sun."""
    x, y, z = P
    w = 1 / math.sqrt(2)
    for n in ((w, 0, w), (w, 0, -w)):
        s.put(k, P, s.both(s.hoop(P, (X, F, Z), n, 53.6, 0.9, 1.3), F - 5 - y), lambda a, b, d: GOLD if b % 8 == 0 else 'waxed_cut_copper' if b % 2 else 'waxed_copper_block')
    for a in (45, 135, 225, 315):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.put(k, P, s.both(np.hypot(x - X - 52 * dx, z - Z - 52 * dz) - 4.2, np.abs(y - F) - 0.4, 51.4 - np.hypot(x - X, z - Z)), BRASS, soft=True)
        s.put(k, P, s.ball(P, (X + 53.6 * dx, F - 5, Z + 53.6 * dz), 2.2), GOLD)
    lean = math.radians(21)
    n = (-math.sin(lean), math.cos(lean), 0)
    ring = s.hoop(P, (X, F, Z), n, 34.6, 0.9, 1.2)
    s.put(k, P, ring, lambda a, b, d: 'black_concrete' if int(math.degrees(math.atan2(d - Z, a - X)) + 360) % 15 == 0 else 'waxed_weathered_cut_copper' if (a + d) % 5 else GOLD, soft=True)
    s.put(k, P, s.ball(P, (X, F + 54, Z), 3.2), GOLD)
    s.put(k, P, s.limb(P, (X, F + 56.5, Z), (X, F + 61, Z), 1.2, 0.5), GOLD)
    for v in range(F + 40, F + 52):
        k.set(X, v, Z, 'waxed_copper_block' if v % 3 == 0 else CHAIN)
    c = (X, F + 35, Z)
    s.put(k, P, s.ball(P, c, 4.6), lambda a, b, d: 'shroomlight' if (a + b + d) % 5 == 0 else 'ochre_froglight')
    for i in range(12):
        t = TAU * i / 12
        long = 9.2 if i % 2 else 7.4
        s.put(k, P, s.limb(P, (X + 4 * math.cos(t), F + 35, Z + 4 * math.sin(t)), (X + long * math.cos(t), F + 35, Z + long * math.sin(t)), 1.2, 0.4), GOLD)
    for m in (-1, 1):
        s.put(k, P, s.limb(P, (X, F + 35 + 4 * m, Z), (X, F + 35 + 7 * m, Z), 1.2, 0.5), GOLD)


def ways(k, X, F, Z):
    """Four bridges between the worlds, from the ring to the dial."""
    for a in (30, 150, 222, 318):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        for p in range(-54, 55):
            for q in range(-54, 55):
                f, w = p * dx + q * dz, -p * dz + q * dx
                if not 30.6 <= f <= 48.6 or abs(w) > 2.6 or math.hypot(p, q) > 49:
                    continue
                at = X + p, Z + q
                if abs(w) <= 1.6:
                    k.air(at[0], F + 1, at[1], at[0], F + 4, at[1]).set(at[0], F, at[1], 'waxed_cut_copper' if round(f) % 3 else 'waxed_copper_block')
                    if abs(w) < 1:
                        k.set(at[0], F - 1, at[1], OLD)
                elif 33 < f < 47.2:
                    k.set(at[0], F, at[1], BRASS)
                    if k.empty(at[0], F + 1, at[1]):
                        k.set(at[0], F + 1, at[1], RAIL)
    # In at the foot and up the stem.
    k.air(X - 1, 1, Z + 1, X + 1, 3, Z + 17)
    for q in range(Z + 2, Z + 17):
        k.fill(X - 1, 0, q, X + 1, 0, q, 'waxed_cut_copper')
    for m in (-2, 2):
        k.fill(X + m, 1, Z + 15, X + m, 4, Z + 15, GOLD)
    k.fill(X - 1, 4, Z + 15, X + 1, 4, Z + 15, GOLD).set(X - 2, 2, Z + 17, LAMP) if False else None
    winding(k, X, Z, 1, 20, 'dark_oak', 'waxed_copper_block', 2)
    for v in range(5, 20, 4):
        for m in (-1, 1):
            for r in range(2, 8):
                k.set(X + r * m, v, Z, 'glass' if r == 4 else 'air') if not k.empty(X + r * m, v, Z) else None
    # Out under the numbers.
    hatch = Z - 26
    low = next(v for v in range(F - 1, 0, -1) if k.b.grid.get((X, v, hatch)) == 'air' and not k.empty(X, v - 1, hatch))
    for v in range(low, F):
        k.set(X, v, hatch - 1, 'waxed_copper_block').set(X, v, hatch, 'ladder[facing=south]')
    k.set(X, F, hatch, 'ladder[facing=south]').set(X, F, hatch - 1, 'waxed_copper_block').set(X, F + 1, hatch, 'copper_trapdoor[facing=south,half=bottom,open=false]') if False else k.set(X, F, hatch, 'spruce_trapdoor[facing=south,half=top,open=false]')


def works_below(k, P, X, F, Z):
    """Under the dial. Fourteen wheels turn and a fifteenth was fitted and has nothing to do."""
    y = 21
    s.put(k, P, inside_of(P, X, F, Z), 'air')
    gear(k, X, 27, Z, 14, 'y', 'waxed_cut_copper', 'waxed_copper_block', 'gold_block', 7)
    k.fill(X, 21, Z, X, 28, Z, 'waxed_copper_block')
    for a, r in ((55, 6), (125, 5), (200, 6), (330, 5)):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        gear(k, round(X + 19.5 * dx), 27, round(Z + 19.5 * dz), r, 'y', 'waxed_exposed_cut_copper', 'waxed_exposed_copper', 'iron_block', 4)
    for m in (-1, 1):
        gear(k, X + 10 * m, 23, Z + 9, 3, 'x', 'gold_block', 'gold_block', 'iron_block', 3)
        s.put(k, P, s.drum(P, (X + 7 * m, 23, Z + 9), (X + 14 * m, 23, Z + 9), 0.6), 'iron_block')
    for a in range(0, 360, 45):
        q = round(X + 9 * math.cos(math.radians(a + 20))), round(Z + 9 * math.sin(math.radians(a + 20)))
        v = next(v for v in range(22, 30) if not k.empty(q[0], v + 1, q[1]))
        k.set(q[0], v, q[1], HANG)
    k.set(X - 7, y, Z - 6, 'crafting_table').set(X - 6, y, Z - 7, 'anvil[facing=east]').set(X - 5, y, Z - 8, 'barrel[facing=up]').set(X - 5, y + 1, Z - 8, LAMP).set(X + 5, y, Z - 8, 'barrel[facing=south]').set(X + 6, y, Z - 8, 'barrel[facing=up]').set(X + 6, y + 1, Z - 8, 'barrel[facing=up]').set(X + 7, y, Z - 7, 'cauldron')
    k.set(X + 8, y, Z - 3, 'dark_oak_stairs[facing=east]').set(X + 8, y, Z - 1, 'dark_oak_planks').set(X + 8, y + 1, Z - 1, LAMP)
    k.loot(X - 8, y, Z + 3, 'east', kind='barrel')
    for a in range(0, 360, 30):
        q = round(X + 17.4 * math.cos(math.radians(a + 11))), round(Z + 17.4 * math.sin(math.radians(a + 11)))
        v = next(v for v in range(21, 30) if k.empty(q[0], v, q[1]))
        w = next(w for w in range(v, 30) if not k.empty(q[0], w + 1, q[1]))
        if w > v + 2:
            k.set(q[0], w, q[1], HANG)
    # Two that were sent back and one that was never unpacked.
    cx, cz = X - 12, Z + 6
    for a in range(-3, 4):
        for b in range(-2, 3):
            q = cx + a, cz + b
            if k.empty(q[0], y, q[1]) and not k.empty(q[0], y - 1, q[1]):
                edge = abs(a) == 3 or abs(b) == 2
                k.set(q[0], y, q[1], 'spruce_planks' if edge else 'hay_block[axis=y]')
                if edge:
                    k.set(q[0], y + 1, q[1], 'spruce_fence' if (a + b) % 2 else 'spruce_planks')
    for a, kind in ((-1, 'cc:rime_crust'), (1, 'orange_terracotta')):
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for u in (1, 2, 3):
                    if abs(i) + abs(j) + abs(u - 2) < 3 and (a + i) != 0:
                        k.set(cx + a + i, y + u, cz + j, kind)
    # The fifteenth wheel.
    gear(k, X + 1, 25, Z - 15, 3, 'z', 'gold_block', 'gold_block', 'iron_block', 3)
    k.fill(X + 1, 21, Z - 14, X + 1, 24, Z - 14, 'waxed_copper_block').set(X + 1, 25, Z - 14, 'iron_block')
    k.table(X + 10, y, Z - 11, 2, 2, 'spruce', ('lantern',))
    for a, b, way in ((9, -11, 'west'), (9, -10, 'west'), (12, -11, 'east'), (10, -12, 'north')):
        free(k, X + a, y, Z + b, 'spruce_stairs[facing=%s]' % way)
    k.crates(X - 13, y, Z - 6, 5).crates(X + 13, y, Z + 5, 4)
    k.note(X + 7, y, Z + 1, 'The Bill', 'Worlds, brass mounted: 14. Arms for the same: 15.\nWe asked. They said it comes as a set.', facing='west')
    k.note(X - 1, 1, Z + 9, 'Felt', 'Green felt under the foot, so that it does not scratch.\nNobody could say what.', facing='east')


def four_rooms(k, X, F, Z):
    """The four worlds on the level of the dial have a door on the bridge."""
    what = {3: maker, 6: washing, 10: records, 13: tenant}
    gate = {3: 150, 6: 222, 10: 318, 13: 30}
    for i in what:
        a = 90 + 24 * i + 1.6
        r = HUNG[i - 1][0]
        c = round(X + 40.4 * math.cos(math.radians(a))), F + 1, round(Z + 40.4 * math.sin(math.radians(a)))
        P = near(c, r)
        s.put(k, P, s.both(s.ball(P, c, r - 1.7), c[1] - 0.5 - P[1]), 'air')
        s.put(k, P, s.both(s.ball(P, c, r - 1.2), np.abs(P[1] - F) - 0.4), FLOOR)
        # The door is where the bridge is nearest.
        t = math.radians(gate[i])
        f = (c[0] - X) * math.cos(t) + (c[2] - Z) * math.sin(t)
        bx, bz = X + f * math.cos(t), Z + f * math.sin(t)
        long = math.hypot(bx - c[0], bz - c[2])
        ux, uz = (bx - c[0]) / long, (bz - c[2]) / long
        for u in range(0, 24):
            e = u / 2
            if e > long - 1.0:
                break
            for w in (-0.9, 0, 0.9):
                q = round(c[0] + ux * e - uz * w), round(c[2] + uz * e + ux * w)
                k.air(q[0], F + 1, q[1], q[0], F + 3, q[1])
                if k.empty(q[0], F, q[1]) or e > r - 2:
                    k.set(q[0], F, q[1], 'waxed_cut_copper')
        v = next(v for v in range(F + 2, F + 9) if not k.empty(c[0], v + 1, c[2]))
        k.set(c[0], v, c[2], HANG)
        what[i](k, c[0], F + 1, c[2])
        topping(k, P, c, r, ORDER[i - 1])


def free(k, x, y, z, block):
    """Puts a thing on a floor when the place is empty and there is something under it."""
    if k.empty(x, y, z) and not k.empty(x, y - 1, z):
        k.set(x, y, z, block)
    return k


def maker(k, x, y, z):
    """Who made the worlds. There are three on the bench that nobody has asked for yet."""
    for a in range(-2, 3):
        free(k, x + a, y, z - 4, 'spruce_planks')
    k.set(x - 2, y + 1, z - 4, 'cc:moon_rind').set(x, y + 1, z - 4, 'cc:storm_loam').set(x + 1, y + 1, z - 4, LAMP)
    free(k, x, y, z - 3, 'spruce_stairs[facing=south]')
    free(k, x + 3, y, z + 3, 'barrel[facing=up]')
    free(k, x - 4, y, z + 1, 'grindstone[face=floor,facing=east]')
    k.loot(x + 1, y, z + 4, 'north')
    k.note(x - 2, y, z + 3, 'To Order', 'Fourteen, as ordered, each with a number, a skin and some weather.\nI made one more for practice and gave it no number. It is not very round. I put it out of the way.', facing='north')


def washing(k, x, y, z):
    for a, colour in ((-3, 'white'), (-2, 'light_blue'), (-1, 'white')):
        free(k, x + a, y, z + 3, colour + '_wool')
    free(k, x + 3, y, z - 3, 'water_cauldron[level=3]')
    free(k, x + 4, y, z - 1, 'water_cauldron[level=2]')
    free(k, x + 1, y, z + 4, 'barrel[facing=up]')
    free(k, x + 4, y, z + 1, 'composter[level=0]')
    k.loot(x - 4, y, z, 'east', kind='barrel')


def records(k, x, y, z):
    for a in range(-3, 4):
        for v in range(3):
            if k.empty(x + a, y + v, z + 4) and not k.empty(x + a, y + v - 1, z + 4):
                k.set(x + a, y + v, z + 4, 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]' if (a + v) % 3 else 'bookshelf')
    free(k, x + 4, y, z, 'lectern[facing=west]')
    free(k, x - 3, y, z - 3, 'barrel[facing=up]')
    k.loot(x + 3, y, z - 2, 'west')
    k.note(x + 3, y, z + 2, 'Minutes', 'The count was read. It was fourteen. It was read again. It was fifteen.\nIt was moved that the count be read more quietly.', facing='west')


def tenant(k, x, y, z):
    """He took the room because it had a view."""
    k.bed(x - 1, y, z + 4, 'east', 'orange') if k.empty(x - 1, y, z + 4) and k.empty(x, y, z + 4) else None
    free(k, x + 1, y, z + 4, 'spruce_planks')
    k.set(x + 1, y + 1, z + 4, LAMP)
    free(k, x - 4, y, z - 1, 'spruce_stairs[facing=west]')
    free(k, x - 4, y, z, 'smoker[facing=east,lit=true]')
    free(k, x + 3, y, z + 3, 'barrel[facing=up]')
    k.loot(x + 4, y, z + 1, 'west', kind='barrel')
    k.note(x + 2, y, z - 4, 'To Whom It May Concern', 'I was told this was a world. I have lived on it for some years.\nYesterday I found the screw.', facing='south')


def draw(c):
    counting_post(c)
    winding_room(c)
    lens_house(c)
    the_uncounted(c)
