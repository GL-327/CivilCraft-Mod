"""The places of Stopped Storm (C8), all of them caught one second before: a weather post the wind had just taken apart storey by storey, a market under one umbrella, a mess
tent that has left without its supper and the camp a whole thunderstorm stands over on one leg. copy_063.py calls draw(c).

The wind comes from the west in all of them. Whatever hangs in the air here is meant to."""

import heapq
import math
import random
from contextlib import contextmanager

from craft import BACK, check
from joinery import cart, laid, umbrella
from places_kilnworld import Potter
from places_local import Local

TAU = math.tau
BOLT = 'cc:bolt_glass'
WATER = 'cc:held_water'
CLOUD = 'cc:cloud_bank'
SLATE = {'cc:storm_slate': 7, 'gravel': 2, 'cobblestone': 1}
WORN = {'gravel': 4, 'coarse_dirt': 3, 'cobblestone': 2}
DECK = {'spruce_planks': 5, 'stripped_spruce_wood': 1, 'dark_oak_planks': 1}
FRAME = 'stripped_spruce_log[axis=y]'
TEA = 'brown_stained_glass'
BEAD, STREAK, DUST = 'light_blue_stained_glass', 'light_blue_stained_glass_pane', 'light_gray_stained_glass_pane'
BITS = ('spruce_planks', 'spruce_slab[type=bottom]', 'spruce_slab[type=top]', 'spruce_trapdoor[facing=north,half=bottom,open=false]', 'spruce_trapdoor[facing=west,half=bottom,open=true]',
        'spruce_stairs[facing=west]', 'stripped_dark_oak_log[axis=x]', 'pale_oak_planks', 'pale_oak_stairs[facing=east,half=top]')
PAPERS = ('pale_oak_trapdoor[facing=north,half=bottom,open=false]', 'pale_oak_trapdoor[facing=west,half=bottom,open=true]', 'pale_oak_trapdoor[facing=south,half=top,open=true]',
          'pale_oak_trapdoor[facing=east,half=top,open=false]')


class Stopped(Potter):
    """A Potter who may leave things in the air: what is drawn inside `with k.held():` stays where it hangs."""

    def __init__(self, build, grain=(2.7, 1.7)):
        super().__init__(build, grain)
        self.hung = set()

    @contextmanager
    def held(self):
        before = dict(self.b.grid)
        yield self
        self.hung.update(p for p, role in self.b.grid.items() if role != 'air' and before.get(p) != role)

    def close(self):
        """Drops crumbs nobody meant to hang and the air the game clears by itself, then says what is wrong."""
        grid = self.b.grid
        seen = {p for p, role in grid.items() if role != 'air' and (p[1] <= 0 or p in self.hung)}
        todo = list(seen)
        while todo:
            x, y, z = todo.pop()
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for d in (-1, 0, 1):
                        q = (x + a, y + b, z + d)
                        if q not in seen and grid.get(q, 'air') != 'air':
                            seen.add(q)
                            todo.append(q)
        for p in [p for p, role in grid.items() if role != 'air' and p not in seen]:
            grid[p] = 'air'
        low = {}
        for (x, y, z), role in grid.items():
            if role != 'air':
                low[x, z] = min(y, low.get((x, z), 999))
        for x, y, z in [p for p, role in grid.items() if role == 'air' and p[1] > low.get((p[0], p[2]), 999)]:
            del grid[x, y, z]
        for line in check(self.b.spec()):
            if 'hang in the air' not in line:
                print('  %s: %s' % (self.b.name, line))
        return self.b


# what the second is made of

def limb(k, points, r0, r1, block, soft=False):
    """A round line through some points that thins from r0 to r1."""
    legs = list(zip(points, points[1:]))
    long = sum(math.dist(a, b) for a, b in legs)
    gone = 0.0
    for a, b in legs:
        n = math.dist(a, b)
        ra, rb = r0 + (r1 - r0) * gone / long, r0 + (r1 - r0) * (gone + n) / long
        gone += n
        big = max(ra, rb) + 1
        ab = [b[i] - a[i] for i in range(3)]
        for x in range(math.floor(min(a[0], b[0]) - big), math.ceil(max(a[0], b[0]) + big) + 1):
            for y in range(max(0, math.floor(min(a[1], b[1]) - big)), math.ceil(max(a[1], b[1]) + big) + 1):
                for z in range(math.floor(min(a[2], b[2]) - big), math.ceil(max(a[2], b[2]) + big) + 1):
                    ap = x - a[0], y - a[1], z - a[2]
                    t = max(0.0, min(1.0, sum(ab[i] * ap[i] for i in range(3)) / (n * n)))
                    if math.sqrt(sum((ap[i] - ab[i] * t) ** 2 for i in range(3))) <= ra + (rb - ra) * t:
                        (k.soft if soft else k.set)(x, y, z, block)
    return k


def rain(k, n, box, keep, seed, big=0.1, tail=7):
    """Drops where they were when it stopped, each with the streak it came down on. keep(x, y, z) says where one may hang."""
    r = random.Random(seed)
    x0, y0, z0, x1, y1, z1 = box
    with k.held():
        for _ in range(n * 12):
            if n <= 0:
                break
            x, y, z = r.randint(x0, x1), r.randint(y0, y1), r.randint(z0, z1)
            long = r.randint(1, tail)
            if not keep(x, y, z) or any(not k.empty(x, y + j, z) for j in range(-1, long + 2)):
                continue
            n -= 1
            if y > 9 and r.random() < big and all(k.empty(x + a, y + b, z + d) for a in range(-2, 3) for b in range(-1, 5) for d in range(-2, 3)):
                drop(k, x, y, z, r.choice((1.5, 1.5, 2.3)))
                continue
            k.set(x, y, z, BEAD)
            for j in range(1, long + 1):
                if y + j <= y1 + 4:
                    k.set(x, y + j, z, STREAK)
    return k


def drop(k, x, y, z, r):
    """One big drop: a ball of water that ends in a point where it was coming from."""
    k.ball(x, y, z, r, WATER)
    for j in range(1, int(r * 2.2) + 1):
        w = r * (1 - j / (r * 2.4))
        for a in range(-2, 3):
            for d in range(-2, 3):
                if math.hypot(a, d) <= w:
                    k.set(x + a, y + j, z + d, WATER)
    return k.set(x, y + int(r * 2.2) + 1, z, BEAD).set(x, y + int(r * 2.2) + 2, z, STREAK)


def blown(k, x, y, z, far, n, things, seed, lift=0.3, wide=3.0, streak=0.3, keep=None):
    """What the wind had hold of: thick where it came from and thin further on to the east, some of it with a streak of dust behind it."""
    r = random.Random(seed)
    with k.held():
        for _ in range(n):
            t = r.random() ** 1.5
            at = round(x + far * t), round(y + lift * far * t + r.gauss(0, 0.5) * wide * (0.35 + t)), round(z + r.gauss(0, 0.5) * wide * (0.45 + t))
            if at[1] < 2 or not k.empty(*at) or keep and not keep(*at):
                continue
            k.set(*at, r.choice(things))
            if r.random() < streak:
                for j in range(1, r.randint(2, 4)):
                    if k.empty(at[0] - j, at[1], at[2]):
                        k.set(at[0] - j, at[1], at[2], DUST)
    return k


def tea(k, x, y, z, h, seed=0, ball=1.3):
    """What stood up out of a cup and stayed there: a rope of tea with a bend in it, a ball on top and drops that went their own way."""
    r = random.Random(seed)
    lean = r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2)
    with k.held():
        for j in range(h):
            t = j / max(1, h - 1)
            k.soft(x + lean[0] * math.sin(t * 2.4), y + j, z + lean[1] * math.sin(t * 2.4), TEA)
        top = x + lean[0] * 0.7, y + h + ball * 0.6, z + lean[1] * 0.7
        if ball:
            k.ball(*top, ball, TEA)
        for _ in range(int(3 + ball * 3)):
            a, d = r.uniform(0, TAU), r.uniform(ball + 1, ball + 2.6)
            k.soft(top[0] + math.cos(a) * d, top[1] + r.uniform(-1.2, 2.2), top[2] + math.sin(a) * d, TEA)
    return k


def flames(k, x, y, z, r=1, tall=3):
    """A fire, held: orange tongues, a yellow heart and tips that have not gone out."""
    with k.held():
        for a in range(-r, r + 1):
            for d in range(-r, r + 1):
                far = math.hypot(a, d)
                if far > r + 0.2:
                    continue
                for j in range(max(1, round(tall - far * 1.6 + (a * 3 + d * 5) % 2))):
                    k.set(x + a, y + j, z + d, 'yellow_stained_glass' if far < 0.7 and j < tall - 1 else 'orange_stained_glass')
        k.set(x + r, y + tall, z, 'orange_stained_glass').set(x, y + tall + 1, z - (r > 1), 'yellow_stained_glass')
    return k


# 1. The Weather Post

def turned(k, cx, cz, deg, half, y0, y1, fn):
    """A square box that stands turned by some degrees: fn(u, y, v) names the block in the box's own frame, or None."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for x in range(int(cx - half * 1.5) - 1, int(cx + half * 1.5) + 2):
        for z in range(int(cz - half * 1.5) - 1, int(cz + half * 1.5) + 2):
            u, v = (x - cx) * c + (z - cz) * s, (z - cz) * c - (x - cx) * s
            if max(abs(u), abs(v)) <= half + 0.05:
                for y in range(y0, y1 + 1):
                    block = fn(u, y, v)
                    if block:
                        k.set(x, y, z, block)
    return lambda u, v: (round(cx + u * c - v * s), round(cz + u * s + v * c))


def storey(k, cx, cz, deg, half, y, h, skin, panes, door=None, reach=0.0, seed=0, high=2):
    """One storey of the post: joists, a floor and four walls that were torn off at the top. panes(side, along) says where there is glass, side 0 east, 1 south, 2 west, 3 north."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    thick = abs(c) + abs(s)
    way = ('east', 'south', 'west', 'north')

    def part(u, j, v):
        far = max(abs(u), abs(v))
        side = (0 if u > 0 else 2) if abs(u) >= abs(v) else (1 if v > 0 else 3)
        along = v if side in (0, 2) else u
        corner = min(abs(u), abs(v)) > half - (0.75 if far <= half else 0.2)
        looks = way[(side + round(deg / 90)) % 4]
        glass = panes(side, along) and not corner
        if j == y - 1:
            return 'stripped_spruce_log[axis=%s]' % ('x' if abs(c) > abs(s) else 'z') if abs((v + 60) % 3 - 1.5) < 0.6 * thick and far < half + reach + 0.9 * math.sin(v * 2.7 + side) - 0.8 else None
        if j == y:
            return 'stripped_spruce_wood' if half - thick < far <= half else DECK if far <= half else 'spruce_stairs[facing=%s,half=top]' % BACK[looks]
        if far > half:
            # What stands out of the wall: posts at the corners, a sill and a hood at every window.
            if corner and j <= y + h:
                return FRAME
            if glass and j == y + 1:
                return 'spruce_stairs[facing=%s,half=top]' % BACK[looks]
            if glass and j == y + 2 + high:
                return 'spruce_slab[type=bottom]'
            return None
        if far <= half - thick:
            return 'air'
        torn = h + min(0, round(1.4 * math.sin(along * 0.9 + side * 2.1 + seed) + 0.8 * math.sin(along * 3.1 + side)))
        if corner:
            return FRAME if j <= y + h + (seed + side * 3) % 4 - 1 else None
        if j > y + torn:
            return None
        if door is not None and side == door and abs(along) < 1.6 and j <= y + 3:
            return 'air'
        if door is not None and side == door and abs(along) < 2.7 and j <= y + 4:
            return FRAME
        if glass and y + 2 <= j <= y + 1 + high:
            return 'light_blue_stained_glass'
        return skin
    return turned(k, cx, cz, deg, half + 0.95, y - 1, y + h + 3, part)


def flying_roof(k, at, r, h, yaw, tilt, tile, trim, under):
    """A pyramid of tiles with its rafters showing underneath, as it was when it had got this far. Returns the point of a rod so long over its top."""
    a, b = math.radians(tilt), math.radians(yaw)
    n = math.sin(a), math.cos(a), 0.0
    e, f = (math.cos(a), -math.sin(a), 0.0), (0.0, 0.0, 1.0)
    u = [e[i] * math.cos(b) + f[i] * math.sin(b) for i in range(3)]
    w = [f[i] * math.cos(b) - e[i] * math.sin(b) for i in range(3)]
    big = int(r * 1.5 + h) + 2
    for x in range(int(at[0]) - big, int(at[0]) + big + 1):
        for y in range(max(1, int(at[1]) - big), int(at[1]) + big + 1):
            for z in range(int(at[2]) - big, int(at[2]) + big + 1):
                d = x - at[0], y - at[1], z - at[2]
                up, p, q = (sum(d[i] * v[i] for i in range(3)) for v in (n, u, w))
                if not -0.5 <= up <= h:
                    continue
                far, lim = max(abs(p), abs(q)), r * (1 - max(0, up) / h) + 0.4
                if far > lim:
                    continue
                if far > lim - 1.7:
                    hip = abs(abs(p) - abs(q)) < 0.95
                    k.set(x, y, z, trim if up < 0.55 or hip else tile)
                elif up < 0.5 and (abs(p) < 0.7 or abs(q) < 0.7 or abs(abs(p) - r * 0.55) < 0.6):
                    k.set(x, y, z, under)
    return lambda far: tuple(at[i] + n[i] * far for i in range(3))


def weather_post(c):
    k = Stopped(c.build('stoppedstorm_weather_post', (60, 62, 50), 'the watchers house on stilts: the wind had just begun to take it apart. Three storeys hang over each other in the air, each turned a little '
                        'further than the last, the roof is leaving and the bolt is one hand above the rod. It has been about to get there ever since'), grain=(3.4, 1.4))
    X, Z = 18, 24

    def reach(x, z):
        return math.hypot((x - 20) / 25, (z - 26) / 26) + 0.05 * math.sin(math.atan2(z - 26, x - 20) * 5)
    # The ground: a yard with a path up to the stair, wet in the open and dry under the deck.
    k.ground(SLATE, reach=reach, edge=6)
    k.path([(0, 26), (6, 25), (9, 24)], 3.4, WORN).path([(9, 27), (10, 36), (9, 42)], 2.4, WORN)
    for x, z, r in ((29, 42, 2.4), (33, 12, 2.8), (5, 9, 2.2), (21, 44, 1.6), (38, 32, 2.0)):
        k.disc(x, 0, z, r, WATER)
    k.disc(X, 0, Z, 8.6, {'cobblestone': 3, 'gravel': 2, 'andesite': 2})

    # The stilts and what is kept between them.
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.fill(X + sx * 9, 0, Z + sz * 9, X + sx * 8, 0, Z + sz * 8, 'smooth_stone')
            k.fill(X + sx * 8, 1, Z + sz * 8, X + sx * 8, 3, Z + sz * 8, FRAME).fill(X + sx * 9, 1, Z + sz * 9, X + sx * 9, 1, Z + sz * 9, FRAME)
            k.set(X + sx * 9, 1, Z + sz * 8, 'dark_oak_stairs[facing=%s]' % ('west' if sx > 0 else 'east')).set(X + sx * 8, 1, Z + sz * 9, 'dark_oak_stairs[facing=%s]' % ('north' if sz > 0 else 'south'))
            k.set(X + sx * 7, 3, Z + sz * 8, 'dark_oak_stairs[facing=%s,half=top]' % ('east' if sx > 0 else 'west')).set(X + sx * 8, 3, Z + sz * 7, 'dark_oak_stairs[facing=%s,half=top]' % ('south' if sz > 0 else 'north'))
    k.fill(X - 9, 4, Z - 9, X + 9, 4, Z + 9, DECK).ring(X - 9, 4, Z - 9, X + 9, 4, Z + 9, 'stripped_dark_oak_log[axis=x]')
    for x in (X - 4, X + 4):
        k.fill(x, 1, Z - 6, x, 3, Z - 6, FRAME).fill(x, 1, Z + 6, x, 3, Z + 6, FRAME)
    k.flight(X - 13, 1, Z - 1, 'east', 4, 3, 'dark_oak_stairs', under='spruce_planks')
    for i in range(4):
        for z in (Z - 2, Z + 2):
            k.fill(X - 13 + i, 1, z, X - 13 + i, 1 + i, z, 'spruce_planks').set(X - 13 + i, 2 + i, z, 'dark_oak_fence')
    k.ring(X - 9, 5, Z - 9, X + 9, 5, Z + 9, 'dark_oak_fence').air(X - 9, 5, Z - 1, X - 9, 5, Z + 1)
    for x, z in ((X - 9, Z - 9), (X + 9, Z - 9), (X - 9, Z + 9), (X + 9, Z + 9)):
        k.fill(x, 5, z, x, 6, z, FRAME).set(x, 7, z, 'lantern')

    # First floor, still where it was built.
    WHITE, RED = {'pale_oak_planks': 6, 'stripped_pale_oak_wood': 2}, {'mangrove_planks': 6, 'stripped_mangrove_wood': 2}
    two = lambda side, a: 1.0 < abs(a) < 3.2  # noqa: E731
    storey(k, X, Z, 0, 6, 4, 5, WHITE, lambda side, a: side != 2 and two(side, a), door=2, seed=1)
    for z in (Z - 6, Z, Z + 6):
        k.fill(X - 8, 3, z, X + 8, 3, z, 'stripped_dark_oak_log[axis=x]')
    with k.held():
        # The second is three blocks off its place and a fifth of the way round to somewhere else. The third is further on both counts.
        b = storey(k, X + 3, Z - 0.5, 17, 6.6, 15, 5, RED, two, reach=1.5, seed=2)
        w = storey(k, X + 7.5, Z, 36, 7.4, 26, 6, WHITE, lambda side, a: abs(abs(a) - 2.6) < 1.7, reach=1.8, seed=3, high=3)
        rod = flying_roof(k, (X + 17.5, 36.5, Z - 1), 9.2, 9, 52, 21, {'waxed_oxidized_cut_copper': 6, 'waxed_weathered_cut_copper': 2}, 'waxed_copper_block', 'stripped_spruce_wood')
        limb(k, [rod(8), rod(11.4)], 0.6, 0.55, 'waxed_copper_block')
        x, y, z = tip = tuple(round(v) for v in rod(12.4))
        k.set(*tip, 'lightning_rod[facing=up]')
        # The bolt, out of the one cloud that came low enough, and its forks.
        main = [(x - 28, 60, z + 8), (x - 19, 56.5, z + 2), (x - 22, 53.5, z + 5), (x - 10, 53, z - 2), (x - 13, 50, z + 2), (x - 1.5, 50.4, z - 0.5), (x, y + 2, z)]
        limb(k, main, 1.8, 0.62, BOLT)
        limb(k, [main[2], (x - 27, 48, z + 9), (x - 25, 45, z + 11), (x - 31, 39, z + 13)], 1.0, 0.5, BOLT)
        limb(k, [main[3], (x - 5, 50, z - 8), (x - 8, 47, z - 10), (x - 3, 42, z - 13)], 0.9, 0.5, BOLT)
        limb(k, [(x - 25, 45, z + 11), (x - 20, 42, z + 16)], 0.7, 0.5, BOLT)
        for dx, dy, dz, r in ((-28, 58.5, 8, 7), (-22, 59, 3, 5.5), (-32, 59, 3, 5.5), (-31, 59, 14, 6), (-22, 59.5, 12, 4.6), (-27, 60, -2, 4.4)):
            k.ball(x + dx, dy, z + dz, r, CLOUD, squash=0.42, rough=0.16)
        # The stairs went with it. Every step is where it was, only the post in the middle did not make up its mind.
        k.spiral(X + 2, Z - 3, 5, 15, 'spruce_slab', FRAME, r=2, turn=0.25)
        k.spiral(X + 4, Z + 2, 16, 26, 'spruce_slab', FRAME, r=2, turn=0.0)
        k.fill(X + 2, 11, Z - 3, X + 2, 14, Z - 3, 'air').fill(X + 4, 22, Z + 2, X + 4, 25, Z + 2, 'air')

    # What is under the deck.
    k.crates(X + 3, 1, Z - 4, 7, spread=3).crates(X + 4, 1, Z + 2, 6, spread=2).fill(X - 6, 1, Z - 7, X - 1, 2, Z - 7, 'stripped_spruce_log[axis=z]').fill(X - 5, 3, Z - 7, X - 3, 3, Z - 7, 'spruce_log[axis=z]')
    k.set(X - 1, 2, Z, 'lantern[hanging=true]').set(X + 6, 1, Z + 6, 'water_cauldron[level=3]').set(X - 6, 1, Z + 5, 'barrel[facing=up]').set(X - 6, 1, Z + 4, 'spruce_planks').set(X - 6, 2, Z + 5, 'lantern')
    # The living room. Four places laid and three cups, all of them empty from the bottom up.
    laid(k, X - 1, 5, Z + 2, 3, 2, 'spruce', 'spruce_stairs', '.p..pp')
    k.set(X - 1, 5, Z + 5, 'air').set(X - 2, 5, Z + 5, 'spruce_stairs[facing=south]')
    for i, (x, z, h) in enumerate(((X, Z + 2, 4), (X, Z + 3, 7), (X + 1, Z + 3, 3))):
        tea(k, x, 7, z, h, seed=i + 3, ball=0.8 if h > 3 else 0)
    k.bed(X - 5, 5, Z - 3, 'north', 'light_blue').bed(X - 3, 5, Z - 3, 'north', 'gray').set(X - 4, 5, Z - 5, 'barrel[facing=up]').set(X - 4, 6, Z - 5, 'lantern')
    k.set(X + 5, 5, Z + 5, 'smoker[facing=north,lit=true]').fill(X + 5, 6, Z + 5, X + 5, 10, Z + 5, 'polished_blackstone_wall').set(X + 4, 5, Z + 5, 'barrel[facing=north]').set(X + 5, 5, Z + 4, 'cauldron')
    k.set(X + 5, 5, Z + 1, 'spruce_slab[type=top]').set(X + 5, 5, Z, 'spruce_slab[type=top]').set(X + 5, 6, Z + 1, 'decorated_pot').set(X + 5, 6, Z, 'candle[candles=2,lit=true]')
    for z in (Z + 3, Z + 4):
        k.set(X - 5, 7, z, 'yellow_wall_banner[facing=east]')
    k.note(X - 5, 5, Z + 5, 'To Whoever Has the Stove', 'The second floor left at ten to six. It is four metres up and nobody was on it.\nThe stairs went with it. Every step is where it should be, so we use them.',
           'Tea at the usual time. Bring the cup up to it.', facing='north')
    # The chart room. Everything in the drawers had just thought of the window.
    for u, v, block in ((5, -4, 'cartography_table'), (4, -4, 'dark_oak_slab[type=top]'), (3, -4, 'dark_oak_slab[type=top]'), (5, -2.6, 'bookshelf'), (5, -1.4, 'bookshelf'), (5, 0, 'bookshelf'),
                        (-4, 5, 'barrel[facing=north]'), (-3, 5, 'barrel[facing=north]'), (-2, 5, 'barrel[facing=north]'), (-5, 4, 'barrel[facing=east]'), (-5, 2.6, 'barrel[facing=east]'), (-5, 5, 'barrel[facing=up]')):
        x, z = b(u, v)
        k.set(x, 16, z, block)
        if block.startswith(('barrel', 'book')):
            k.set(x, 17, z, block)
        if 'slab' in block:
            k.set(x, 17, z, 'pale_oak_pressure_plate' if u > 3 else 'candle[candles=3,lit=true]')
    x, z = b(3, -2.8)
    k.set(x, 16, z, 'dark_oak_stairs[facing=south]')
    x, z = b(-3.6, 3.4)
    k.note(x, 16, z, 'Chart for Today', 'Wind: all of it, from the west.\nCloud: yes.\nRain: above us, stopped.\nOutlook: about to.', 'Chart for tomorrow is the same chart. I have changed the date.', facing='north')
    # The watch room, the end of the climb: a glass on the bolt, the log and what the post was paid to keep.
    with k.held():
        for i in range(4):
            x, z = w(-1.2 - i * 0.8, -2.2 - i * 0.2)
            k.set(x, 29 + i * 0.7, z, 'waxed_cut_copper' if i < 3 else 'waxed_copper_block')
    x, z = w(-1.2, -2.2)
    k.fill(x, 27, z, x, 28, z, 'dark_oak_fence').set(x, 29, z, 'waxed_cut_copper')
    for u, v, block in ((2, -5.4, 'dark_oak_slab[type=top]'), (3, -5.4, 'dark_oak_slab[type=top]'), (4, -5.4, 'dark_oak_slab[type=top]'), (5.3, 1.2, 'dark_oak_slab[type=top]'), (5.3, 2.4, 'dark_oak_slab[type=top]'),
                        (5.3, 3.6, 'barrel[facing=west]'), (4.4, 4.8, 'barrel[facing=up]')):
        x, z = w(u, v)
        k.set(x, 27, z, block)
    for u, v, block in ((2, -5.4, 'daylight_detector'), (3, -5.4, 'waxed_copper_bulb[lit=true]'), (4, -5.4, 'decorated_pot'), (5.3, 1.2, 'brewing_stand'), (5.3, 2.4, 'candle[candles=3,lit=true]'), (4.4, 4.8, 'lantern')):
        x, z = w(u, v)
        k.set(x, 28, z, block)
    x, z = w(2.8, -4)
    k.set(x, 27, z, 'dark_oak_stairs[facing=south]')
    x, z = w(0.2, -5.2)
    k.note(x, 27, z, 'Weather Post Log', 'Barometer reads storm. It has read storm since ten to six. We have stopped tapping it.\nThe rain gauge is full and is also still filling. It is the same drop.',
           'Day 3. Told base the weather had stopped. Base asked which weather. We said all of it.\nBase has not written back. We assume it is raining there.', facing='south')
    x, z = w(4.6, -1)
    k.loot(x, 27, z, 'west')
    x, z = w(2.6, 5.2)
    k.loot(x, 27, z, 'north', kind='barrel')
    x, z = w(-3.4, -0.6)
    k.stand(x, 27, z, yaw=120, look='stormhold')

    # What was already on its way out: boards from the joints, charts from the window, tiles from under the roof, smoke from the stove and a coat that nobody was in.
    blown(k, X + 9, 12, Z + 1, 20, 26, BITS, 5, lift=0.25, wide=3.4)
    blown(k, X + 11, 19, Z - 1, 24, 44, PAPERS, 8, lift=0.42, wide=4.2, streak=0.12)
    blown(k, X + 9, 33, Z + 1, 20, 34, BITS + ('waxed_oxidized_cut_copper_slab[type=bottom]', 'waxed_oxidized_cut_copper_stairs[facing=west]', 'waxed_oxidized_cut_copper'), 11, lift=0.45, wide=4.6)
    blown(k, X + 26, 38, Z - 2, 14, 16, ('waxed_oxidized_cut_copper_slab[type=bottom]', 'waxed_oxidized_cut_copper_stairs[facing=west]', 'stripped_dark_oak_log[axis=x]'), 14, lift=0.5, wide=4)
    with k.held():
        for i in range(11):
            k.set(X + 5 + i * 1.1, 11 + (i > 1) + (i > 6), Z + 5 + round(0.8 * math.sin(i * 0.8)), 'light_gray_stained_glass' if i % 3 else 'gray_stained_glass')
            if 2 < i < 9:
                k.set(X + 5 + i * 1.1, 12 + (i > 1) + (i > 6), Z + 5 + round(0.8 * math.sin(i * 0.8)), 'light_gray_stained_glass')
        x, y, z = X + 19, 9, Z + 9
        k.fill(x, y, z, x, y + 1, z, 'yellow_wool').set(x, y + 1, z - 1, 'yellow_wool').set(x, y + 1, z + 1, 'yellow_wool').set(x, y + 2, z - 2, 'yellow_wool').set(x, y + 1, z + 2, 'yellow_wool').set(x - 1, y - 1, z, 'yellow_wool')
        k.set(x + 1, y + 3, z, 'brown_wool')
    # The instrument plot: a screen for the thermometer, a gauge that is full and a sock that says west.
    k.path([(9, 38), (15, 40)], 2, WORN)
    for x0, z0, x1, z1 in ((11, 35, 25, 35), (11, 45, 25, 45), (25, 35, 25, 45), (11, 42, 11, 45), (11, 35, 11, 37)):
        k.fill(x0, 1, z0, x1, 1, z1, 'dark_oak_fence')
    x, z = 16, 41
    for a in (-1, 1):
        for d in (-1, 1):
            k.fill(x + a, 1, z + d, x + a, 2, z + d, 'pale_oak_fence').fill(x + a, 3, z + d, x + a, 4, z + d, 'stripped_pale_oak_log[axis=y]')
    k.fill(x - 1, 5, z - 1, x + 1, 5, z + 1, 'pale_oak_slab[type=bottom]').set(x, 3, z, 'pale_oak_planks').set(x, 4, z, 'daylight_detector')
    for a, d, way in ((0, -1, 'north'), (0, 1, 'south'), (-1, 0, 'west'), (1, 0, 'east')):
        k.fill(x + a, 3, z + d, x + a, 4, z + d, 'pale_oak_trapdoor[facing=%s,half=bottom,open=true]' % BACK[way])
    k.set(x, 1, z - 2, 'pale_oak_slab[type=bottom]')
    x, z = 21, 40
    k.disc(x, 0, z, 2, 'smooth_stone').disc(x, 1, z, 1, 'waxed_cut_copper').disc(x, 2, z, 1, 'glass').disc(x, 3, z, 1, 'glass').disc(x, 4, z, 1, 'glass').fill(x, 1, z, x, 4, z, WATER)
    with k.held():
        drop(k, x, 7, z, 1.2)
    x, z = 31, 40
    k.fill(x - 1, 0, z - 1, x + 1, 0, z + 1, 'smooth_stone').mast(x, z, 1, 21, block='iron_bars', leg='iron_block', w=3, rings=5, light='redstone_lamp[lit=true]')
    with k.held():
        for i in range(12):
            r = 1.9 - i * 0.09
            for a in range(-2, 3):
                for d in range(-2, 3):
                    if abs(math.hypot(a, d) - r) < 0.55:
                        k.set(x + 1 + i, 19 + a + round(0.4 * math.sin(i * 0.7)), z + d, ('orange_wool', 'white_wool')[i // 2 % 2])
        k.fill(x, 17, z, x, 21, z, 'iron_block').set(x + 1, 19, z, 'iron_bars').set(x + 1, 20, z, 'iron_bars').set(x + 1, 18, z, 'iron_bars')

    def dry(x, y, z):
        """Not in the post, on its stair or in anybody's face."""
        mid = X + (0 if y < 11 else 3 if y < 22 else 7.5)
        return math.hypot(x - mid, z - Z) > 12 and not (x < X - 6 and abs(z - Z - 1) < 5 and y < 9) and not (y < 5 and 9 < x < 26 and 34 < z < 47) and math.hypot(x - X - 17, y - 38) > 11
    rain(k, 95, (1, 3, 1, 50, 47, 48), dry, 2, big=0.12)
    return k.close()


# 2. The Umbrella Market

class Shaft:
    """The stick of the big umbrella: a line that leans into the wind, and what is measured from it. foot is where it meets the ground, up its length to the cloth."""

    def __init__(self, foot, lean, up):
        t = math.radians(lean)
        self.n = -math.sin(t), math.cos(t), 0.0
        self.u, self.w = (math.cos(t), math.sin(t), 0.0), (0.0, 0.0, 1.0)
        self.foot = foot
        self.top = self.at(up)

    def at(self, far, u=0.0, w=0.0):
        return tuple(self.foot[i] + self.n[i] * far + self.u[i] * u + self.w[i] * w for i in range(3))

    def mid(self, y):
        """The middle of the stick at a height."""
        return self.foot[0] + self.n[0] * (y - self.foot[1]) / self.n[1], self.foot[2]


def cloth(k, shaft, r, f, panels, rib, scallop=0.1, turn=0.5):
    """The big cloth: eight panels between eight ribs, hollow at the hem between two of them. Returns the height of its top at a column, or None."""
    v, n, u, w = shaft.top, shaft.n, shaft.u, shaft.w
    count, tops = len(panels), {}
    for x in range(int(v[0] - r) - 5, int(v[0] + r) + 6):
        for z in range(int(v[2] - r) - 3, int(v[2] + r) + 4):
            for y in range(int(v[1] - r), int(v[1] + r * 0.4) + 3):
                d = x - v[0], y - v[1], z - v[2]
                deep = -sum(d[i] * n[i] for i in range(3))
                p, q = sum(d[i] * u[i] for i in range(3)), sum(d[i] * w[i] for i in range(3))
                far = math.hypot(p, q)
                a = (math.atan2(q, p) / TAU * count + turn) % count
                off = abs(a - round(a)) * TAU / count
                if far > r * (1 - scallop * math.sin(min(1.0, off * count / math.pi) * math.pi / 2) ** 1.4) + 0.3:
                    continue
                e = [(u[i] * p + w[i] * q) / far if far > 0.01 else 0.0 for i in range(3)]
                g = deep - far * far / (4 * f)
                half = 0.5 * sum(abs(-n[i] - far / (2 * f) * e[i]) for i in range(3))
                if abs(g) <= half:
                    k.set(x, y, z, panels[int(a) % count])
                    tops[x, z] = max(y, tops.get((x, z), 0))
                elif half < g <= half + 1.3 and far * off < 0.75 and far > 2:
                    k.set(x, y, z, rib)
    return tops


def round_the(k, shaft, r0, r1, y0, y1, slab, per, turn=0.0, rail=None):
    """A stair of half steps round a stick that leans. The first step is at y0, the last is level with a floor whose blocks are at y1. Every column takes the step that fits it best, so the lean leaves no gap.
    slab may be a list, then every third step is something else."""
    count, steps = (y1 - y0 + 1) * 2, {}
    mids = [shaft.mid(y0 + i / 2) for i in range(count)]
    for x in range(int(min(m[0] for m in mids) - r1) - 1, int(max(m[0] for m in mids) + r1) + 2):
        for z in range(int(min(m[1] for m in mids) - r1) - 1, int(max(m[1] for m in mids) + r1) + 2):
            best = None
            for i, m in enumerate(mids + [None]):
                off = 9 if m is None else abs((((math.atan2(z - m[1], x - m[0]) / TAU - turn) * per * 2 - i - 0.5) + per) % (per * 2) - per)
                if off < 1.2:
                    best = min(best, (off, i)) if best else (off, i)
                elif best:
                    i, best = best[1], None
                    d = math.hypot(x - mids[i][0], z - mids[i][1])
                    if r0 - 0.5 < d <= r1 + 0.4:
                        steps[x, y0 + i // 2, z] = i, d
    for (x, y, z), (i, d) in sorted(steps.items(), key=lambda s: s[1][0]):
        for j in range(1, 4):
            if (x, y + j, z) not in steps and k.get(x, y + j, z) is not None:
                k.set(x, y + j, z, 'air')
        k.set(x, y, z, '%s[type=%s]' % (slab if isinstance(slab, str) else slab[i // 3 % len(slab)], 'top' if i % 2 else 'bottom'))
    for (x, y, z), (i, d) in steps.items():
        if rail and d > r1 - 0.6 and 1 < i < count - 1 and k.empty(x, y + 1, z):
            k.set(x, y, z, slab.replace('_slab', '_planks')).set(x, y + 1, z, rail)
    return k


def stall(k, x, z, out, h, one, two, counter, goods, shelf=(), side='barrel[facing=up]', r=4):
    """A stall with its own umbrella up. counter is what it is made of, goods the five things on it, shelf what stands behind."""
    p = Local(k, x, z, out)
    p.fill(-2, 1, 0, 2, 1, 0, counter)
    for a, block in enumerate(goods):
        if block:
            p.set(a - 2, 2, 0, block)
    for b in (1, 2):
        p.set(-3, 1, b, side).set(3, 1, b, side)
    p.fill(-2, 1, 4, 2, 1, 4, 'spruce_slab[type=top]')
    for a, block in enumerate(shelf):
        if block:
            p.set(a - 2, 2, 4, block)
    px, pz = p.at(0, 3)
    umbrella(k, px, 1, pz, h, r, one, two, post='dark_oak_fence', tip='end_rod[facing=up]')
    p.set(0, h - 1, 2, 'dark_oak_fence').set(0, h - 2, 2, 'lantern[hanging=true]')
    return p


def lost(k, x, y, z, r, one, two, tilt=0.35):
    """An umbrella that was let go: blown inside out and going, with its stick behind it."""
    out = lambda d: round(0.5 * r * (d / r) ** 1.8)  # noqa: E731
    with k.held():
        for a in range(-r - 1, r + 2):
            for b in range(-r - 1, r + 2):
                d = math.hypot(a, b)
                if d <= r + 0.35:
                    i = int((math.atan2(b, a) / TAU * 8 + 0.5) % 8) % 2
                    for j in range(out(d), out(max(0, d - 1)) - 1, -1):
                        k.set(x + j - round(a * tilt), y + a, z + b, one if i else two)
        for i in range(1, r + 4):
            k.set(x - i, y - round(i * tilt), z, 'dark_oak_planks' if i > r + 1 else 'dark_oak_fence')
        k.set(x - r - 3, y - round((r + 3) * tilt) - 1, z, 'dark_oak_planks')
    return k


def market(c):
    k = Stopped(c.build('stoppedstorm_market', (74, 48, 62), 'the market that opened early on the strength of the forecast, all of it under one umbrella as big as a church. Everybody else had theirs up as well '
                        'before it began, and they are all still holding them'), grain=(2.6, 1.6))
    s = Shaft((38.5, 5.6, 31.0), 13, 24.5)
    vx, vy, vz = s.top
    RX, RZ, TX, TZ = round(s.mid(15)[0]), 31, round(vx), 31
    DRY = {'cobblestone': 4, 'smooth_stone': 2, 'andesite': 3, 'gravel': 2}

    # The dry patch, the wet round it and the road in under the high side.
    k.ground({'cc:storm_slate': 8, 'gravel': 2}, reach=lambda x, z: math.hypot(x - 31, z - 31) / 31.5, edge=5)
    for x, z, r in ((8, 11, 2.6), (12, 53, 2.2), (53, 50, 2.4), (50, 9, 2.0), (33, 58, 1.7), (4, 38, 1.8)):
        k.disc(x, 0, z, r, WATER)
    for x in range(62):
        for z in range(62):
            d = math.hypot(x - 29.5, z - 31) + 0.7 * math.sin(math.atan2(z - 31, x - 29.5) * 8)
            if d < 23.5:
                k.set(x, 0, z, 'polished_andesite' if 22.3 < d else DRY)
    k.path([(61, 31), (48, 32)], 5, {'smooth_stone': 3, 'cobblestone': 3, 'gravel': 1}).path([(0, 29), (10, 30)], 4, {'smooth_stone': 2, 'cobblestone': 3, 'gravel': 2})

    # The umbrella. Its crook lies on the ground the way one does when somebody leans it on a wall.
    HANDLE, STICK, STEEL = {'stripped_dark_oak_wood': 3, 'dark_oak_planks': 4}, {'stripped_pale_oak_wood': 3, 'pale_oak_planks': 4}, 'polished_deepslate'
    red, white = {'red_wool': 9, 'red_concrete': 1}, {'white_wool': 9, 'white_concrete': 1}
    tops = cloth(k, s, 25.5, 16.5, [red, white] * 4, STEEL)
    bend = [s.at(-5.2 * math.sin(i * math.pi / 14), 5.2 * (1 - math.cos(i * math.pi / 14))) for i in range(15)]
    limb(k, bend + [s.at(2.5, 10.4)], 1.75, 1.6, HANDLE)
    k.ball(*s.at(3, 10.4), 1.7, 'waxed_copper_block')
    # The runner carries the struts and is the office of whoever ran the market.
    k.disc(RX, 15, RZ, 8, DECK).disc(RX, 15, RZ, 8, 'stripped_spruce_wood', inner=8).disc(RX, 14, RZ, 7, 'spruce_slab[type=top]', inner=7)
    for x, z in cells_round(RX, RZ, 8):
        k.set(x, 16, z, 'dark_oak_fence')
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        limb(k, [(RX + math.cos(a) * 7.6, 15, RZ + math.sin(a) * 7.6), s.at(24.5 - 17 ** 2 / 66 - 1.6, math.cos(a) * 17, math.sin(a) * 17)], 0.55, 0.55, STEEL)
        tip = s.at(24.5 - 25 ** 2 / 66 - 0.8, math.cos(a) * 25.4, math.sin(a) * 25.4)
        k.ball(*tip, 0.8, 'waxed_copper_block')
        x, y, z = (round(q) for q in tip)
        k.fill(x, y - 4, z, x, y - 1, z, 'iron_chain[axis=y]').set(x, y - 5, z, 'lantern[hanging=true]')
        k.set(RX + round(math.cos(a) * 7.6), 17, RZ + round(math.sin(a) * 7.6), 'lantern')
    # On top, round the tip: a place to stand where the first drop would have landed.
    k.disc(TX, 31, TZ, 5, DECK).disc(TX, 31, TZ, 5, 'stripped_spruce_wood', inner=5)
    for x, z in cells_round(TX, TZ, 5):
        k.set(x, 32, z, 'dark_oak_fence')
        k.fill(x, tops.get((x, z), 30) + 1, z, x, 30, z, 'dark_oak_fence') if tops.get((x, z), 30) < 30 else None
    limb(k, [s.at(0), s.at(24.5)], 1.5, 1.5, STICK)
    limb(k, [s.at(-0.4), s.at(1.2)], 2.3, 2.3, 'waxed_copper_block')
    limb(k, [s.at(25), s.at(32)], 1.4, 0.55, 'waxed_copper_block')
    round_the(k, s, 3, 5.0, 1, 15, 'spruce_slab', 10, turn=0.17, rail='dark_oak_fence')
    round_the(k, s, 3, 5.0, 16, 31, 'spruce_slab', 10, turn=0.8, rail='dark_oak_fence')
    for y in range(1, 32):
        cx, cz = s.mid(y)
        k.disc(cx, y, cz, 1.6, STICK if y > 7 else 'waxed_copper_block' if y > 4 else HANDLE)
    # Off the west side of it, down on to the cloth.
    k.air(TX - 5, 32, TZ - 1, TX - 5, 34, TZ + 1)
    for z in range(TZ - 1, TZ + 2):
        k.set(TX - 6, 31, z, 'spruce_stairs[facing=east]').set(TX - 7, 30, z, 'spruce_stairs[facing=east]').set(TX - 6, 30, z, 'spruce_planks').set(TX - 7, 29, z, 'spruce_planks')
        k.fill(TX - 6, 28, z, TX - 6, 29, z, 'spruce_planks').soft(TX - 7, 28, z, 'spruce_planks').air(TX - 7, 31, z, TX - 8, 33, z)
    k.loot(TX + 3, 32, TZ - 2, 'west').set(TX + 3, 32, TZ - 1, 'barrel[facing=up]').set(TX + 3, 33, TZ - 1, 'lantern')
    k.note(TX + 2, 32, TZ + 3, 'Before Anybody Asks', 'The rain is one hand above the cloth. I went up and measured.\nIt is the best umbrella we ever made and it has not been used.',
           'You can walk on it. Mind the hem. Do not touch the drops, we have not agreed who they belong to.', facing='west')
    k.stand(TX - 1, 32, TZ - 3, yaw=20, look='plate')
    return fill_market(k, s, tops, RX, RZ, TX, TZ)


def fill_market(k, s, tops, RX, RZ, TX, TZ):
    """Who was selling what, and to whom."""
    # The office: a desk with the takings on it, a bell nobody rang and a hoist for the baskets.
    for x, z, block in ((RX - 1, RZ - 7, 'dark_oak_slab[type=top]'), (RX, RZ - 7, 'dark_oak_slab[type=top]'), (RX + 1, RZ - 7, 'dark_oak_slab[type=top]'), (RX + 6, RZ - 3, 'bookshelf'), (RX + 6, RZ - 2, 'bookshelf'),
                        (RX + 7, RZ - 1, 'barrel[facing=west]'), (RX + 7, RZ, 'barrel[facing=west]'), (RX + 6, RZ + 3, 'dark_oak_stairs[facing=east]'), (RX + 6, RZ + 4, 'dark_oak_stairs[facing=east]')):
        k.set(x, 16, z, block)
    k.set(RX - 1, 17, RZ - 7, 'decorated_pot').set(RX, 17, RZ - 7, 'pale_oak_pressure_plate').set(RX + 1, 17, RZ - 7, 'candle[candles=3,lit=true]').set(RX, 16, RZ - 6, 'dark_oak_stairs[facing=south]')
    k.set(RX + 7, 16, RZ - 2, 'barrel[facing=up]').set(RX + 6, 17, RZ - 3, 'bookshelf').set(RX + 6, 17, RZ - 2, 'lantern').set(RX + 7, 17, RZ - 1, 'decorated_pot')
    k.loot(RX + 4, 16, RZ - 6, 'south', kind='barrel')
    k.note(RX - 4, 16, RZ - 6, 'Takings, Day One', 'Umbrellas: all of them.\nFruit: nobody can catch it.\nTea: sold, not drunk.\nForecasts: returned, as correct.', 'Closing time was to be when the rain stops. I have asked for a ruling on that.', facing='south')
    k.fill(RX + 9, 3, RZ + 2, RX + 9, 16, RZ + 2, 'iron_chain[axis=y]').set(RX + 9, 17, RZ + 2, 'stripped_spruce_log[axis=x]').set(RX + 8, 17, RZ + 2, 'stripped_spruce_log[axis=x]').set(RX + 7, 17, RZ + 2, 'stripped_spruce_log[axis=x]')
    k.set(RX + 7, 16, RZ + 2, FRAME).set(RX + 9, 2, RZ + 2, 'barrel[facing=up]')

    # Two rows of stalls with the road between them.
    rows = ((13, 23, 'south', 6, 'blue_wool', 'white_wool', 'spruce_planks', ('melon', 'pumpkin', 'melon', None, 'pumpkin'), ('hay_block[axis=y]', 'melon', 'hay_block[axis=x]', 'pumpkin', None), 'hay_block[axis=y]'),
            (23.5, 21, 'south', 7, 'yellow_wool', 'black_wool', 'barrel[facing=south]', ('lantern', 'candle[candles=4,lit=true]', 'soul_lantern', 'candle[candles=3,lit=true]', 'lantern'), ('lantern', None, 'end_rod[facing=up]', 'lantern', 'candle[candles=2,lit=true]'), 'barrel[facing=up]'),
            (34, 19, 'south', 6, 'orange_wool', 'white_wool', 'mangrove_planks', ('decorated_pot', 'flower_pot', 'decorated_pot', 'potted_red_tulip', 'decorated_pot'), ('decorated_pot', 'potted_fern', None, 'decorated_pot', 'potted_blue_orchid'), 'decorated_pot'),
            (45, 20, 'south', 7, 'light_blue_wool', 'white_wool', 'cc:storm_slate', ('blue_ice', 'dried_kelp_block', None, 'barrel[facing=south]', 'blue_ice'), ('dried_kelp_block', 'packed_ice', 'packed_ice', None, 'barrel[facing=up]'), 'barrel[facing=up]'),
            (13, 39, 'north', 7, 'lime_wool', 'white_wool', 'smoker[facing=north,lit=true]', ('cauldron', None, 'brown_stained_glass', 'cauldron', 'flower_pot'), ('barrel[facing=up]', 'flower_pot', 'flower_pot', None, 'decorated_pot'), 'spruce_planks'),
            (23.5, 41, 'north', 6, 'purple_wool', 'yellow_wool', 'white_wool', ('red_wool', 'light_blue_wool', 'yellow_wool', None, 'magenta_wool'), ('cyan_wool', 'white_wool', 'pink_wool', 'orange_wool', 'gray_wool'), 'light_gray_wool'),
            (34, 43, 'north', 7, 'red_wool', 'black_wool', 'dark_oak_planks', (None, 'pale_oak_pressure_plate', None, 'dark_oak_fence', None), (None,) * 5, 'dark_oak_planks'),
            (45, 42, 'north', 6, 'black_wool', 'white_wool', 'bookshelf', ('pale_oak_pressure_plate', 'pale_oak_planks', None, 'pale_oak_pressure_plate', 'candle[candles=3,lit=true]'), ('bookshelf', 'bookshelf', None, 'bookshelf', 'lantern'), 'bookshelf'))
    for x, z, out, h, one, two, counter, goods, shelf, side in rows:
        p = stall(k, round(x), z, out, h, one, two, counter, goods, shelf, side)
        if counter == 'dark_oak_planks':
            # Stall 6 sells umbrellas, shut ones in a rack behind and the last open one.
            for a, colour in enumerate(('red', 'black', 'blue', 'yellow', 'white')):
                p.set(a - 2, 1, 4, 'dark_oak_fence').fill(a - 2, 2, 4, a - 2, 3, 4, colour + '_wool').set(a - 2, 4, 4, 'end_rod[facing=up]')
    k.note(37, 1, 42, 'Price List, Stall 6', 'Umbrellas 3. Large umbrellas 5. Umbrellas already open 1, as they will not go through a door.\nThe one overhead is not for sale.\nWe opened at six on the strength of the forecast. The forecast was right.',
           'Everybody had theirs up before it began. We were very proud of that. It is a long time to hold one.', facing='north')
    # The queue for it. They have an umbrella over them already, and so they have theirs up under it.
    for i, (x, z, one, two) in enumerate(((34, 40, 'white_wool', 'red_wool'), (29, 38, 'black_wool', 'black_wool'), (24, 37, 'light_blue_wool', 'blue_wool'), (19, 36, 'yellow_wool', 'white_wool'))):
        k.stand(x, 1, z, yaw=180 - i * 8, look='plate')
        umbrella(k, x + 1, 1, z, 3, 2, one, two, post='dark_oak_fence', tip=None, dome=0.4)
    k.stand(23, 1, 24, yaw=0, look='plate').stand(46, 1, 23, yaw=0, look='plate').stand(12, 1, 36, yaw=180, look='plate')
    for z in (26, 33):
        k.fill(16, 1, z, 22, 1, z, 'spruce_slab[type=top]').fill(16, 1, z - 1, 22, 1, z - 1, 'spruce_stairs[facing=north]').fill(16, 1, z + 1, 22, 1, z + 1, 'spruce_stairs[facing=south]')
        k.set(17, 2, z, 'flower_pot').set(18, 2, z, 'cake').set(20, 2, z, 'candle[candles=3,lit=true]').set(21, 2, z, 'flower_pot')
        tea(k, 17, 3, z, 2, seed=z, ball=0)
        tea(k, 21, 3, z, 3, seed=z + 1, ball=0.6)
    # The tea man had just tipped the pot. The barrow had just met a stone.
    tea(k, 13, 3, 39, 6, seed=4, ball=1.5)
    cart(k, 52, 1, 28, 'west', 'spruce', ('melon', 'pumpkin'))
    r = random.Random(9)
    with k.held():
        for i in range(13):
            t = (i + 0.5) / 13
            k.soft(55 + t * 15, 3 + 8 * math.sin(t * 2.4) + r.uniform(-1.3, 1.3), 28.5 + r.uniform(-3.2, 3.2) * (0.5 + t), r.choice(('melon', 'pumpkin', 'melon', 'hay_block[axis=y]')))
    blown(k, 54, 5, 40, 17, 16, PAPERS, 21, lift=0.4, wide=4, streak=0.1)
    # The ones that were let go, on their way out over the wall of the world.
    lost(k, 65, 21, 14, 5, 'blue_wool', 'white_wool')
    lost(k, 69, 34, 33, 4, 'yellow_wool', 'black_wool', tilt=0.6)
    lost(k, 64, 13, 50, 5, 'lime_wool', 'white_wool', tilt=0.15)
    k.rail([(56, 26), (59, 26)], 1, 'dark_oak_fence').lamp(57, 1, 35, 5, arm='west').lamp(57, 1, 27, 5, arm='west').lamp(5, 1, 26, 4, arm='east').lamp(5, 1, 33, 4, arm='east')
    k.crates(49, 1, 22, 5, spread=2).crates(49, 1, 40, 6, spread=2).crates(17, 1, 20, 5, spread=2).crates(17, 1, 42, 5, spread=2)

    # The rain: a second roof over the first, one hand above the cloth.
    r = random.Random(31)
    with k.held():
        left = 170
        for x, z in r.sample(sorted(tops), len(tops)):
            y = tops[x, z] + 4 + r.randint(0, 1)
            if left and math.hypot(x - TX, z - TZ) > 7 and not (x < TX and abs(z - TZ) < 3 and x > TX - 12) and all(k.empty(x + a, y + j, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1) for j in (0, 1)):
                left -= 1
                k.set(x, y, z, BEAD)
                for j in range(1, r.randint(2, 7)):
                    k.set(x, y + j, z, STREAK)
    rain(k, 80, (1, 3, 1, 62, 38, 60), lambda x, y, z: math.hypot(x - 31, z - 31) > 28 and not (x > 48 and abs(z - 31) < 5 and y < 9), 6, big=0.16)
    return k.close()


def cells_round(cx, cz, r):
    """The cells of a rail round a disc."""
    return [(x, z) for x in range(cx - r - 1, cx + r + 2) for z in range(cz - r - 1, cz + r + 2) if r - 0.65 < math.hypot(x - cx, z - cz) <= r + 0.35]


# 3. The Mess Tent

def spline(points, n):
    """n points a leg on a smooth line through the given ones."""
    ps = [points[0]] + list(points) + [points[-1]]
    out = []
    for a, b, c, d in zip(ps, ps[1:], ps[2:], ps[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(len(b))))
    return out + [tuple(points[-1])]


def bell(k, x, z, r, h, one, two, out, y=1):
    """A round tent with a pole up the middle, a way in and room for two."""
    for j in range(h):
        w = r * (1 - (j / h) ** 1.25)
        for a in range(-r - 1, r + 2):
            for b in range(-r - 1, r + 2):
                d = math.hypot(a, b)
                if d <= w + 0.35:
                    i = int((math.atan2(b, a) / TAU * 8 + 0.5) % 8) % 2
                    k.set(x + a, y + j, z + b, (one if i else two) if d > w - 0.75 else 'air')
    k.fill(x, y, z, x, y + h, z, 'dark_oak_fence').set(x, y + h, z, 'end_rod[facing=up]')
    dx, dz = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}[out]
    for i in range(r - 1, r + 2):
        for a in (-1, 0, 1):
            for j in range(3 if a == 0 else 2):
                if i < r + 1 or k.get(x + dx * i + dz * a, y + j, z + dz * i + dx * a) in (one, two):
                    k.set(x + dx * i + dz * a, y + j, z + dz * i + dx * a, 'air')
    return k


def mess(c):
    k = Stopped(c.build('stoppedstorm_mess', (60, 40, 48), 'a mess tent that has left without its supper. The canvas stands over the laid tables like a wave about to break, still pegged down at one end, '
                        'and the man who held on to the rope went up with it'), grain=(2.6, 1.6))
    Z = 23
    k.ground(SLATE, reach=lambda x, z: math.hypot((x - 29) / 29.0, (z - Z) / 22.5), edge=6)
    k.fill(9, 0, 9, 45, 0, 37, {'coarse_dirt': 5, 'packed_mud': 3, 'gravel': 1})
    for x in range(12, 60):
        for z in range(20, 27):
            if (x // 3 + z) % 5 and (x < 47 or abs(z - 23) < 3):
                k.set(x, 0, z, 'spruce_planks' if (x // 3) % 4 else 'stripped_spruce_wood')
    for x, z, r in ((52, 9, 2.6), (6, 40, 2.0), (50, 40, 2.3), (22, 43, 1.7), (30, 4, 1.9), (3, 17, 1.6)):
        k.disc(x, 0, z, r, WATER)

    # The canvas: tied down in the west, up over the tables, over the top and round.
    one, two, top, low, roof = {'white_wool': 1}, {'yellow_wool': 8, 'yellow_terracotta': 1}, {}, {}, {}
    line = spline([(5.5, 0.6), (13, 7.6), (20, 12.4), (28, 17.4), (35, 22.6), (40, 26.2), (45, 27.4), (49.6, 25.2), (51.6, 20.6), (49.6, 16.4), (46, 15.4), (44.4, 17.4)], 26)
    n = len(line)
    with k.held():
        for i, (x, y) in enumerate(line):
            t = i / (n - 1)
            grown = min(1.0, t * 1.8)
            for v in range(-90, 91):
                u = v / 90
                z = Z + u * (14.4 + 3.4 * math.sin(t * 2.6)) + 1.2 * math.sin(t * 5) * grown
                fold = grown * (0.9 * math.sin(z * 0.62 + t * 6) + 5.5 * max(0.0, abs(u) - 0.62) ** 1.35 * 2.2)
                if abs(u) > 0.93 + 0.07 * math.sin(t * 60):
                    continue
                at = round(x + 0.35 * fold * (t > 0.6)), round(max(1, y - fold)), round(z)
                stripe = int((u + 1) * 5.5) % 2
                k.set(*at, two if stripe else one)
                if t < 0.66:
                    top[at[0], at[2]] = max(at[1], top.get((at[0], at[2]), 0))
                low[at[0], at[2]] = min(at[1], low.get((at[0], at[2]), 99))
                roof[at[0], at[2]] = max(at[1], roof.get((at[0], at[2]), 0))

    # What Tomas poured at ten past.
    for (x, z), y in low.items():
        d = math.hypot(x - 30, z - 29) + 0.8 * math.sin(x * 2.1 + z * 1.3)
        if d < 4.2:
            k.set(x, y, z, 'brown_wool' if d < 2.8 or (x + z) % 2 else 'brown_terracotta')
    with k.held():
        limb(k, [(30, 3, 29), (30.6, 7, 28.6), (29.6, 12, 29.3), (30, low[30, 29] - 1, 29)], 0.5, 1.1, TEA)
        for x, y, z in ((32, 9, 27), (28, 11, 31), (33, 14, 30), (27, 14, 28), (31, 6, 31), (29, 16, 26), (32, 17, 32)):
            k.soft(x, y, z, TEA)
    k.set(30, 2, 29, 'flower_pot')

    # The kitchen, at the low end. The stove pipe has gone through the cloth and is the only thing that still holds it.
    k.fill(10, 1, 18, 10, 2, 28, {'bricks': 5, 'granite': 1, 'mud_bricks': 2})
    for i, block in enumerate(('smoker[facing=east,lit=true]', 'furnace[facing=east,lit=true]', 'cauldron', 'blast_furnace[facing=east,lit=true]', 'furnace[facing=east,lit=true]', 'cauldron', 'smoker[facing=east,lit=true]')):
        k.set(11, 1, 20 + i, block)
    k.set(11, 1, 19, 'bricks').set(11, 1, 27, 'bricks').set(11, 2, 20, 'decorated_pot').set(11, 2, 23, 'cauldron').set(11, 2, 26, 'decorated_pot').set(11, 2, 24, 'flower_pot')
    k.fill(10, 3, 23, 10, 12, 23, 'polished_blackstone_wall').set(10, 13, 23, 'waxed_copper_block')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            y = roof.get((10 + a, 23 + b))
            if y and (a or b):
                k.set(10 + a, y, 23 + b, 'waxed_copper_block')
    blown(k, 11, 14, 23, 22, 44, ('light_gray_stained_glass', 'gray_stained_glass', 'light_gray_stained_glass'), 5, lift=0.55, wide=2.6, streak=0.35)
    k.fill(14, 1, 12, 14, 1, 17, 'spruce_slab[type=top]').set(14, 2, 12, 'melon').set(14, 2, 13, 'candle[candles=3,lit=true]').set(14, 2, 15, 'cake').set(14, 2, 16, 'decorated_pot').set(14, 2, 17, 'flower_pot')
    k.fill(11, 1, 11, 11, 2, 16, 'barrel[facing=east]').set(11, 3, 12, 'pumpkin').set(12, 1, 11, 'hay_block[axis=y]').set(12, 1, 12, 'hay_block[axis=x]')
    k.fill(11, 1, 30, 11, 2, 34, 'bookshelf').fill(11, 1, 30, 11, 1, 34, 'barrel[facing=east]').set(11, 3, 31, 'decorated_pot').set(11, 3, 33, 'lantern')
    k.crates(14, 1, 32, 6, spread=2)
    for z in (19, 20, 26, 27):
        k.set(18, 1, z, 'spruce_planks').set(18, 2, z, ('pale_oak_pressure_plate', 'decorated_pot')[z % 2])
    # The front pole thinks it is still holding the roof up. The other one knows.
    k.fill(18, 1, 23, 18, low[18, 23] - 1, 23, FRAME).set(18, 5, 22, 'lantern').set(18, 4, 22, 'spruce_stairs[facing=south,half=top]')
    k.fill(38, 1, 23, 38, 3, 23, FRAME).set(38, 4, 23, 'spruce_fence')
    with k.held():
        limb(k, [(41, 9, 22.5), (48, 13, 21)], 0.5, 0.5, 'stripped_spruce_wood')
        k.set(40, 8, 23, 'spruce_fence')

    # Two tables laid for sixteen, and what was on them.
    for z, back in ((16, (15, 18)), (29, (28, 31))):
        k.fill(21, 1, z, 36, 1, z + 1, 'spruce_slab[type=top]')
        for x in (22, 28, 35):
            k.fill(x, 1, z, x, 1, z + 1, 'spruce_planks')
        k.fill(21, 1, back[0], 36, 1, back[0], 'spruce_stairs[facing=south]').fill(21, 1, back[1], 36, 1, back[1], 'spruce_stairs[facing=north]')
        for i, x in enumerate(range(21, 37)):
            what = ('pale_oak_pressure_plate', None, 'flower_pot', 'pale_oak_pressure_plate', None, 'candle[candles=2,lit=true]', None, 'cake')[(i * 3 + z) % 8]
            if what and k.empty(x, 2, z + i % 2):
                k.set(x, 2, z + i % 2, what)
        blown(k, 24, 4, z + 0.5, 18, 26, ('pale_oak_trapdoor[facing=north,half=bottom,open=false]', 'pale_oak_trapdoor[facing=east,half=top,open=false]', 'flower_pot', 'end_rod[facing=east]', 'pale_oak_trapdoor[facing=west,half=bottom,open=true]',
                                                'lightning_rod[facing=east]', 'flower_pot'), z, lift=0.24, wide=3, streak=0)
        for x in (24, 33) if z == 16 else (23, 35):
            tea(k, x, 3, z, 2 + x % 3, seed=x, ball=0.6)

    # Soup at six. The cook had got as far as the lifting.
    with k.held():
        k.ball(23.4, 5, 23, 2.4, {'waxed_exposed_copper': 3, 'waxed_exposed_cut_copper': 1})
        k.ball(24.4, 5.2, 23, 1.7, 'orange_stained_glass')
        k.fill(26, 3, 21, 27, 7, 25, 'air').set(23, 8, 23, 'waxed_copper_block')
        limb(k, [(25, 5.4, 23), (29, 9, 23.4), (34, 10.6, 23), (38.5, 9, 22.4), (41, 6.4, 22.2)], 1.3, 0.5, 'orange_stained_glass')
        for x, y, z in ((31, 12, 22), (35, 13, 24), (39, 11, 24), (42, 5, 23), (43, 7, 21), (37, 7, 21), (28, 6, 24), (41, 4, 21)):
            k.soft(x, y, z, 'orange_stained_glass')
    k.stand(21, 1, 23, yaw=-90, look='plate').stand(28, 1, 22, yaw=90, look='plate').stand(31, 1, 24, yaw=90, look='plate').stand(34, 1, 22, yaw=100, look='plate').stand(30, 1, 27, yaw=0, look='plate')

    # Lamps on their chains, all of them leaning the same way.
    for x, z, m in ((24, 20, 6), (24, 26, 5), (33, 19, 8), (34, 27, 9), (41, 23, 7)):
        y = low[x, z]
        with k.held():
            for j in range(1, m):
                k.set(x + j // 2, y - j, z, 'iron_chain[axis=y]')
            k.set(x + m // 2, y - m + 1, z, 'iron_chain[axis=y]').set(x + m // 2, y - m, z, 'lantern[hanging=true]')
    # The ropes came up with their pegs.
    with k.held():
        for x in range(13, 50, 5):
            for z in (min(z for a, z in low if a == x), max(z for a, z in low if a == x)):
                y = low[x, z]
                m = min(5, y - 4)
                for j in range(1, m + 1):
                    k.set(x + j // 3, y - j, z, 'iron_chain[axis=y]')
                if m > 0:
                    k.set(x + m // 3, y - m - 1, z, 'dark_oak_fence').set(x + m // 3, y - m - 2, z, 'spruce_fence')
    for z in range(9, 39, 4):
        k.set(4, 1, z, 'dark_oak_fence').set(3, 1, z, {'packed_mud': 2, 'mud_bricks': 1})
    k.fill(2, 1, 14, 2, 1, 32, {'packed_mud': 2, 'mud_bricks': 1}).fill(3, 1, 15, 3, 1, 21, {'packed_mud': 2, 'mud_bricks': 1}).fill(2, 2, 16, 2, 2, 19, 'packed_mud')

    # Boards up the back of it, for whoever went to fetch him.
    for x in range(8, 43):
        for z in (22, 23):
            if x % 6 != 1 and top.get((x, z)):
                k.set(x, top[x, z] + 1, z, 'spruce_slab[type=bottom]')
        if x % 7 == 5:
            k.set(x, top[x, 24] + 1, 24, 'lantern')
    y = top[46, 23] + 1
    k.stand(46, y, 23, yaw=-90, look='stormhold')
    with k.held():
        for i in range(47, 57):
            k.set(i, y + 1 + (i - 47) // 3, 23, 'iron_chain[axis=x]')
        k.set(57, y + 4, 23, 'dark_oak_planks')
    k.loot(44, top[44, 20] + 1, 20, 'east').set(44, top[44, 19] + 1, 19, 'lantern')
    k.note(44, top[44, 26] + 1, 26, 'To Hold the Rope', 'I was told to hold the rope. Nobody said until when.\nIt has a good view from up here. I can see where the rain starts.', 'They have sent up a plate. The soup is not on it yet. It is on its way, I can see it from here.', facing='west')

    # The one tent nobody had pegged down properly has not moved.
    k.disc(41, 0, 41, 5, SLATE)
    bell(k, 41, 41, 4, 8, 'white_wool', 'light_gray_wool', 'north')
    k.bed(39, 1, 41, 'south', 'gray').bed(43, 1, 41, 'south', 'gray').set(42, 1, 43, 'lantern')
    k.loot(40, 1, 43, 'north', kind='barrel')
    k.note(24, 1, 19, 'Cooks Rota', 'Soup at six. Tea at ten past. Tomas on tea.\nTomas poured at ten past and the rest of it is on the ceiling. We eat what we can reach.',
           'The stove has been on since. It does not get any hotter. Tomas put his hand on it. He says it is fine and also that it is not going to be fine.', facing='south')
    # The washing up, dry by now if it were later.
    k.fill(24, 1, 5, 31, 1, 5, 'spruce_slab[type=top]').set(25, 2, 5, 'decorated_pot').set(29, 2, 5, 'flower_pot').set(30, 2, 5, 'pale_oak_pressure_plate').set(32, 1, 5, 'cauldron').set(33, 1, 5, 'cauldron')
    k.fill(37, 1, 3, 37, 5, 3, 'spruce_fence').fill(37, 1, 9, 37, 5, 9, 'spruce_fence')
    with k.held():
        k.fill(37, 5, 4, 37, 5, 8, 'iron_chain[axis=z]')
        for z, colour, m in ((4, 'white', 3), (5, 'light_blue', 4), (7, 'white', 4), (8, 'red', 2)):
            for i in range(m):
                k.set(38 + i, 5 + (i == m - 1), z, colour + '_wool')
    rain(k, 105, (1, 4, 1, 58, 37, 46), lambda x, y, z: (x, z) not in roof and math.hypot(x - 41, z - 41) > 6 or y > roof.get((x, z), 99) + 4, 14, big=0.1)
    return k.close()


# 4. The camp the storm stands over

class Whirl:
    """The middle of the whirlwind at every height, for a stair to go round."""

    def __init__(self, x, z, dx, dz, h, sway):
        self.x, self.z, self.dx, self.dz, self.h, self.sway = x, z, dx, dz, h, sway

    def mid(self, y):
        t = y / self.h
        return self.x + self.dx * t + self.sway * math.sin(t * 7), self.z + self.dz * t + self.sway * (math.cos(t * 7) - 1)


def lumps(k, puffs, caves, skin, core, low=0):
    """A cloud: everything inside one of the puffs (x, y, z, rx, ry, rz) and in none of the caves. skin is (under, side, top). Returns its cells."""
    cells = set()
    for x, y, z, rx, ry, rz in puffs:
        for i in range(math.ceil(x - rx), math.floor(x + rx) + 1):
            for j in range(max(low, math.ceil(y - ry)), math.floor(y + ry) + 1):
                a = ((i - x) / rx) ** 2 + ((j - y) / ry) ** 2
                if a <= 1:
                    w = rz * math.sqrt(1 - a)
                    cells.update((i, j, m) for m in range(math.ceil(z - w), math.floor(z + w) + 1))
    high = {}
    for x, y, z in cells:
        high.setdefault((x, z), []).append(y)
    for (x, z), ys in high.items():
        cells.update((x, y, z) for y in range(min(ys), max(ys)))
    cells = {p for p in cells if not any(cave(*p) for cave in caves)}
    for x, y, z in cells:
        if (x, y - 1, z) not in cells and y > low:
            block = skin[0]
        elif (x, y + 1, z) not in cells:
            block = skin[2]
        elif any(q not in cells for q in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1))):
            block = skin[1]
        else:
            block = core
        k.set(x, y, z, block)
    return cells


def climbable(k, cells, block, skip=lambda x, z: False):
    """Fills the pits in the top of a cloud, so that somebody who gets into one gets out again."""
    top = {}
    for x, y, z in cells:
        if not skip(x, z):
            top[x, z] = max(y, top.get((x, z), 0))
    edge = [(y, x, z) for (x, z), y in top.items() if any(q not in top for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)))]
    seen = {(x, z) for _, x, z in edge}
    heapq.heapify(edge)
    while edge:
        y, x, z = heapq.heappop(edge)
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q in top and q not in seen:
                seen.add(q)
                for j in range(top[q] + 1, y):
                    k.set(q[0], j, q[1], block)
                    cells.add((q[0], j, q[1]))
                top[q] = max(top[q], y - 1)
                heapq.heappush(edge, (top[q], *q))
    return top


def tunnel_camp(c):
    k = Stopped(c.build('stoppedstorm_tunnel_camp', (105, 84, 105), 'the camp a whole thunderstorm stands over on one leg. The bolt ends eleven metres over the stove, the whirlwind beside it is the way up '
                        'and at the top is what holds it all, which is a clothes peg'), grain=(5.5, 3.0))
    C = 52
    polar = lambda deg, r: (C + r * math.cos(math.radians(deg)), C + r * math.sin(math.radians(deg)))  # noqa: E731
    k.ground(SLATE, reach=lambda x, z: math.hypot(x - C, z - C) / 51.0, edge=6)

    # The storm: a foot of cloud, an anvil leaning away from the wind and bags of rain hung under it.
    r = random.Random(63)
    puffs = [(C, 50, C, 16, 8, 16), (57, 60, 50, 43, 5.6, 37), (52, 57, 52, 24, 6, 24)]
    for i in range(12):
        a = TAU * i / 12
        puffs.append((C + 11 * math.cos(a), 48.5 + r.uniform(-1.5, 2.5), C + 11 * math.sin(a), r.uniform(6, 8), r.uniform(4.5, 6.5), r.uniform(6, 8)))
    for i in range(30):
        a = TAU * i / 30
        w = r.uniform(4.2, 6.6)
        puffs.append((57 + 40 * math.cos(a), 60.5 + r.uniform(-1, 1.5), 50 + 34 * math.sin(a), w, w * 0.8, w))
    for i in range(34):
        a, d = r.uniform(0, TAU), math.sqrt(r.uniform(0.38, 0.95))
        w = r.uniform(3.0, 4.6)
        puffs.append((56 + 38 * d * math.cos(a), 55.6 - w * 0.25 + 1.8 * d, 50 + 32 * d * math.sin(a), w, w * 1.1, w))
    puffs += [(72 - i * 3.2, 52, 32 + i * 3.2, 7, 6.6, 7) for i in range(5)] + [(72 + 6 * math.cos(i), 54, 32 + 6 * math.sin(i), 6, 5, 6) for i in range(6)]
    whirl = Whirl(80, 24, -8, 8, 50, 1.8)

    def hall(x, y, z):
        return y >= 50 and ((x - C) / 13.4) ** 2 + ((y - 54) / 9.0) ** 2 + ((z - C) / 13.4) ** 2 <= 1 or math.hypot(x - C, z - C) <= 4.4 and y < 52

    def way(x, y, z):
        t = max(0.0, min(1.0, ((72 - x) + (z - 32)) / 24.0))
        return y >= 50 and math.hypot(x - 72 + 12 * t, z - 32 - 12 * t) ** 2 + max(0, y - 52) ** 2 * 1.4 <= 3.3 ** 2 or y > 40 and math.hypot(x - whirl.mid(min(y, 50))[0], z - whirl.mid(min(y, 50))[1]) < 4.4 and y < 55

    def up(x, y, z):
        return y >= 50 and math.hypot(x - 41, z - 56) < 2.9

    under, side, crown = {'cc:cloud_bank': 6, 'clay': 3}, {'cc:cloud_bank': 6, 'clay': 1, 'white_wool': 2}, {'white_wool': 5, 'snow_block': 3, 'cc:cloud_bank': 3}
    with k.held():
        storm = lumps(k, puffs, (hall, way, up), (under, side, crown), CLOUD, 40)
        climbable(k, storm, crown, lambda x, z: math.hypot(x - 41, z - 56) < 3.6)
        k.fill(101, 62, 42, 101, 62, 44, crown).set(100, 63, 62, crown)
    base = {}
    for x, y, z in storm:
        base[x, z] = min(y, base.get((x, z), 99))
    # Light that has already run through the belly of it.
    for i in range(9):
        a = TAU * i / 9 + r.uniform(-0.2, 0.2)
        x, z = C + 5 * math.cos(a), C + 5 * math.sin(a)
        for _ in range(r.randint(18, 40)):
            a += r.uniform(-0.5, 0.5)
            x, z = x + math.cos(a), z + math.sin(a)
            at = round(x), round(z)
            if at in base:
                k.set(at[0], base[at], at[1], BOLT)

    # The bolt, thick where it leaves and a finger wide where it means to land. Nothing of it hangs lower than its tip.
    with k.held():
        limb(k, [(C, 57, C), (C, 50, C), (55.5, 44, 50), (48.5, 37, 55), (55, 30, 50), (49, 24.5, 54), (53.6, 18.5, 51), (C, 13.4, C)], 2.2, 0.75, BOLT)
        for points, r0, r1 in (([(48.5, 37, 55), (40, 33, 61), (33, 27, 62), (26, 20, 69)], 1.5, 0.5), ([(40, 33, 61), (39, 26, 68), (33, 21, 75)], 1.0, 0.4), ([(55, 30, 50), (64, 27, 45), (70, 21, 44), (78, 15, 37)], 1.4, 0.45),
                               ([(70, 21, 44), (76, 20, 49), (81, 16, 53)], 0.8, 0.4), ([(55.5, 44, 50), (66, 40, 56), (73, 33, 63), (80, 26, 66), (84, 19, 74)], 1.5, 0.45), ([(73, 33, 63), (72, 25, 71), (67, 19, 78)], 0.9, 0.4),
                               ([(49, 24.5, 54), (43, 20, 48), (36, 15, 45)], 1.0, 0.4), ([(48.5, 37, 55), (42, 34, 46), (39, 27, 37), (30, 22, 31)], 1.2, 0.4), ([(39, 27, 37), (43, 20, 30), (42, 15, 24)], 0.8, 0.4),
                               ([(53.6, 18.5, 51), (59, 16, 56)], 0.7, 0.35)):
            limb(k, points, r0, r1, BOLT)

    # The burn was on the ground before the bolt was. It runs out from the stove as far as anybody has to stand.
    for x in range(C - 34, C + 35):
        for z in range(C - 34, C + 35):
            d = math.hypot(x - C, z - C)
            if d < 33.4:
                k.set(x, 0, z, {'cc:storm_slate': 8, 'deepslate_tiles': 1} if d < 31.4 else 'polished_deepslate')
    glass, char = set(), set()
    arms = [(C, C, TAU * i / 7 + r.uniform(-0.2, 0.2), 0) for i in range(7)]
    while arms:
        x, z, a, young = arms.pop()
        aim, gone = a, math.hypot(x - C, z - C)
        for _ in range(44):
            aim += r.uniform(-0.55, 0.55)
            aim += (a - aim) * 0.35
            x, z = x + math.cos(aim), z + math.sin(aim)
            gone = math.hypot(x - C, z - C)
            if gone > 30 or r.random() < 0.012 * max(0, gone - 16) or young and r.random() < 0.05:
                break
            glass.add((round(x), round(z)))
            char.update((round(x) + b, round(z) + d) for b in (-1, 0, 1) for d in (-1, 0, 1) if abs(b) + abs(d) < 2)
            if r.random() < 0.14 and gone > 5 and young < 2:
                arms.append((x, z, math.atan2(z - C, x - C) + r.choice((-0.75, 0.75)), young + 1))
    for x, z in char:
        k.set(x, 0, z, {'blackstone': 3, 'basalt[axis=y]': 1})
    for x, z in glass:
        k.set(x, 0, z, BOLT if (x * 7 + z * 3) % 9 or math.hypot(x - C, z - C) < 14 else 'calcite')

    # The stove it is over. They have kept it going, because the stove was what they had.
    k.fill(C - 2, 0, C - 2, C + 2, 0, C + 2, {'cobblestone': 3, 'stone_bricks': 2})
    k.fill(C - 1, 1, C - 1, C + 1, 1, C + 1, 'bricks').set(C, 1, C - 1, 'furnace[facing=north,lit=true]').set(C, 1, C + 1, 'smoker[facing=south,lit=true]').set(C - 1, 1, C, 'blast_furnace[facing=west,lit=true]')
    k.set(C + 1, 1, C, 'furnace[facing=east,lit=true]').set(C - 1, 2, C - 1, 'cauldron').set(C + 1, 2, C - 1, 'decorated_pot').set(C + 1, 2, C + 1, 'flower_pot').set(C - 1, 2, C + 1, 'candle[candles=3,lit=true]')
    k.fill(C, 1, C, C, 5, C, 'polished_blackstone_wall').set(C, 2, C, 'bricks').set(C, 6, C, 'waxed_copper_block')
    for a, b in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        k.set(C + a, 1, C + b, 'spruce_slab[type=bottom]')
    with k.held():
        k.set(C, 7, C, BEAD).set(C, 8, C, 'end_rod[facing=up]')

    # The peg. Somebody hung the whole thing up while they made the copy and never came back to take it in.
    WOOD = {'stripped_oak_log[axis=y]': 6, 'oak_planks': 2}
    with k.held():
        for y in range(51, 84):
            i = 1.5 if y < 59 else 0.6 if y < 68 else 0.6 + (y - 68) * 0.42
            o = 4.6 - max(0, 54 - y) * 0.7 if y < 59 else 4.9 if y < 68 else i + 4.2 - (y - 68) * 0.08
            for x in range(1, 13):
                if i - 0.1 <= x <= o:
                    for z in range(-2, 3):
                        k.set(C + x, y, C + z, WOOD).set(C - x, y, C + z, WOOD)
        for z in (-4, -3, 3, 4):
            for x in range(-4, 5):
                for y in range(-4, 5):
                    if abs(math.hypot(x, y) - 2.6) < 0.62:
                        k.set(C + x, 68 + y, C + z, 'waxed_copper_block')
            limb(k, [(C - 2, 69.5, C + z), (C + 6, 77, C + z)], 0.5, 0.5, 'waxed_copper_block')
            limb(k, [(C + 2, 69.5, C + z), (C - 6, 77, C + z)], 0.5, 0.5, 'waxed_copper_block')
        for w in (-1, 1):
            k.fill(C + 6 * w, 77, C - 4, C + 6 * w, 77, C + 4, 'waxed_copper_block')
    return camp_life(k, r, whirl, polar, storm, base, C)


def peg_hall(k, storm, C):
    """What is inside the cloud: the hall at the top of the bolt, the jaws of the peg in it and the stair out on to the roof of the weather."""
    for x in range(C - 14, C + 15):
        for z in range(C - 14, C + 15):
            d = math.hypot(x - C, z - C)
            if 4.4 < d < 7.6 and (x, 49, z) in storm:
                k.set(x, 49, z, DECK if d < 6.7 else 'stripped_spruce_wood')
    for x, z in cells_round(C, C, 5):
        k.set(x, 50, z, 'dark_oak_fence')
    for t in range(0, 17):
        x, z = 71 - t * 0.72, 33 + t * 0.72
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (round(x) + a, 49, round(z) + b) in storm:
                    k.set(round(x) + a, 49, round(z) + b, DECK)
    put = lambda deg, d: (round(C + d * math.cos(math.radians(deg))), round(C + d * math.sin(math.radians(deg))))  # noqa: E731
    for deg, d in ((20, 11), (75, 11), (110, 11), (215, 11), (262, 11), (300, 10)):
        x, z = put(deg, d)
        k.set(x, 50, z, 'dark_oak_fence').set(x, 51, z, 'lantern')
    # South: the desk and the chart. North: the instruments. East: a stove and two beds.
    k.fill(C - 3, 50, C + 10, C + 3, 50, C + 10, 'dark_oak_slab[type=top]').set(C - 3, 50, C + 10, 'dark_oak_planks').set(C + 3, 50, C + 10, 'dark_oak_planks').set(C, 50, C + 9, 'dark_oak_stairs[facing=south]')
    k.set(C - 2, 51, C + 10, 'candle[candles=3,lit=true]').set(C, 51, C + 10, 'pale_oak_pressure_plate').set(C + 2, 51, C + 10, 'decorated_pot').set(C + 1, 51, C + 10, 'flower_pot')
    k.fill(C - 3, 51, C + 12, C + 3, 53, C + 12, 'pale_oak_planks').set(C - 1, 52, C + 12, 'black_concrete').set(C, 53, C + 12, 'black_concrete').set(C + 1, 51, C + 12, 'black_concrete').set(C + 2, 52, C + 12, 'red_concrete')
    k.fill(C - 4, 50, C - 10, C - 1, 50, C - 10, 'barrel[facing=up]').set(C - 4, 51, C - 10, 'lightning_rod[facing=up]').set(C - 3, 51, C - 10, 'brewing_stand').set(C - 2, 51, C - 10, 'decorated_pot').set(C - 1, 51, C - 10, 'cauldron')
    k.set(C + 1, 50, C - 10, 'lectern[facing=south]').set(C + 3, 50, C - 10, 'cartography_table')
    k.bed(C + 9, 50, C + 4, 'east', 'gray').bed(C + 9, 50, C + 6, 'east', 'light_blue').set(C + 10, 50, C + 1, 'furnace[facing=west,lit=true]').fill(C + 10, 51, C + 1, C + 10, 56, C + 1, 'polished_blackstone_wall').set(C + 9, 50, C + 2, 'barrel[facing=up]')
    k.loot(C + 5, 50, C + 8, 'north')
    k.note(C - 6, 50, C + 7, 'What It Hangs From', 'We came up to see where it starts. It starts at a clothes peg.\nThere is a tag on it. MFLUX, hold for copying, release after use. Nobody has ticked release.',
           'We talked about it over supper. We have decided to leave it on.', facing='east')
    k.stand(C - 1, 50, C - 7, yaw=0, look='stormhold').stand(C - 5, 50, C + 5, yaw=-135, look='plate')
    k.set(C, 58, C + 3, 'pale_oak_planks').set(C, 57, C + 3, 'pale_oak_planks').set(C, 56, C + 3, 'pale_oak_planks').set(C, 59, C + 3, 'iron_chain[axis=y]')

    # Out through the top, where the rest of the peg is.
    top = max(y for x, y, z in storm if (x, z) == (38, 56))
    k.spiral(41, 56, 50, top, 'spruce_slab', FRAME, r=2, turn=0.5)
    for x, z in cells_round(41, 56, 3):
        k.set(x, top + 1, z, 'dark_oak_fence')
    k.fill(40, top + 1, 59, 42, top + 1, 59, 'air').fill(44, top + 1, 55, 44, top + 1, 57, 'air')
    k.set(38, top + 1, 60, 'dark_oak_fence').set(38, top + 2, 60, 'lantern')
    y = max(y for x, y, z in storm if (x, z) == (40, 64)) + 1
    k.fill(39, y, 63, 43, y, 65, 'spruce_slab[type=bottom]').loot(41, y + 1, 65, 'north').set(43, y + 1, 65, 'lantern').set(39, y + 1, 65, 'barrel[facing=up]')
    k.stand(42, y + 1, 63, yaw=180, look='plate')
    return k


def camp_life(k, r, whirl, polar, storm, base, C):
    """The way up, the rooms and whoever was there."""
    THINGS = ['spruce_slab', 'pale_oak_slab', 'dark_oak_slab', 'spruce_slab', 'birch_slab', 'mangrove_slab', 'dark_oak_slab', 'pale_oak_slab']
    # The whirlwind, with a stair in it made of whatever it had picked up so far.
    with k.held():
        for y in range(1, 49):
            cx, cz = whirl.mid(y)
            w = 5.2 + 3.6 * (y / 50) ** 2
            for x in range(int(cx - w) - 2, int(cx + w) + 3):
                for z in range(int(cz - w) - 2, int(cz + w) + 3):
                    d = math.hypot(x - cx, z - cz)
                    if abs(d - w) >= 0.62 or not k.empty(x, y, z):
                        continue
                    a = math.degrees(math.atan2(z - cz, x - cx)) % 360
                    if y < 6 and 35 < a < 135 - (y > 3) * 20:
                        continue
                    turn = (a / 360 * 3 - y * 0.085 + 0.06 * math.sin(y * 1.7 + a / 20)) % 1
                    if turn < 0.4:
                        k.set(x, y, z, {CLOUD: 5, 'clay': 2})
                    elif turn < 0.58:
                        k.set(x, y, z, 'light_gray_stained_glass')
                    elif turn < 0.66:
                        k.set(x, y, z, 'gray_stained_glass_pane')
        round_the(k, whirl, 1, 3.9, 1, 49, THINGS, 8, turn=0.25)
        for i in range(84):
            y = r.randint(3, 46)
            cx, cz = whirl.mid(y)
            a, w = y * 0.36 + r.choice((0, 2.1, 4.2)) + r.uniform(-0.35, 0.35), 5.2 + 3.6 * (y / 50) ** 2 + r.uniform(2.2, 6.0)
            x, z = round(cx + w * math.cos(a)), round(cz + w * math.sin(a))
            if k.empty(x, y, z) and 1 < x < 103 and 1 < z < 103:
                k.set(x, y, z, r.choice(BITS + PAPERS + ('barrel[facing=up]', 'hay_block[axis=x]', 'white_wool', 'flower_pot')))
        for y, way, colour in ((15, 'east', 'red'), (31, 'north', 'blue')):
            cx, cz = whirl.mid(y)
            k.bed(round(cx - 9), y, round(cz + 2), way, colour)

    with k.held():
        peg_hall(k, storm, C)

    # Cloud on the ground, in four rolls with ways in between. They have dug themselves into it, it is dry in there.
    side, crown = {CLOUD: 6, 'clay': 1, 'white_wool': 2}, {'white_wool': 5, 'snow_block': 3, CLOUD: 3}
    rooms = {45: (18, 72), 137: (112, 163), 222: (196, 250)}
    for mid, (a0, a1) in list(rooms.items()) + [(283, (278, 289)), (344, (339, 349))]:
        puffs = []
        for a in range(a0, a1 + 1, 4):
            w = 5.3 + 0.8 * math.sin(a * 0.9) - (a in (a0, a1)) * 1.2
            x, z = polar(a, 43.2)
            puffs.append((x, 1.8, z, w, w + 1.1, w))
        if mid in rooms:
            for a in range(a0 + 6, a1 - 4, 9):
                x, z = polar(a, 44.5)
                puffs.append((x, 6.5, z, 3.6, 3.2, 3.6))

        def dug(x, y, z, mid=mid):
            if mid not in rooms:
                return False
            far, a = math.hypot(x - C, z - C), math.degrees(math.atan2(z - C, x - C)) % 360
            off = math.radians(a - mid) * far
            return abs(a - mid) < 14.5 and (far - 43.2) ** 2 + max(0, y - 2.2) ** 2 * 1.9 < 3.5 ** 2 or abs(off) < 1.45 and 34 < far < 43 and y < 4

        cells = lumps(k, puffs, (dug,), (side, side, crown), CLOUD, 1)
        climbable(k, cells, crown, lambda x, z: dug(x, 1, z))
        if mid in rooms:
            for x in range(C - 48, C + 49):
                for z in range(C - 48, C + 49):
                    if dug(x, 1, z):
                        k.set(x, 0, z, DECK)
            for d in (36.4, 38.8):
                for off in (-3.4, 3.4):
                    x, z = polar(mid + off, d)
                    k.fill(round(x), 1, round(z), round(x), 4, round(z), FRAME)
                (ax, az), (bx, bz) = polar(mid - 3.4, d), polar(mid + 3.4, d)
                limb(k, [(round(ax), 5, round(az)), (round(bx), 5, round(bz))], 0.6, 0.6, 'stripped_spruce_wood')
            x, z = (round(q) for q in polar(mid, 36.4))
            k.set(x, 5, z, 'stripped_spruce_wood').set(x, 4, z, 'lantern[hanging=true]')
    at = lambda a, d: tuple(round(q) for q in polar(a, d))  # noqa: E731
    # South east they slept.
    for a, way, colour in ((34, 'south', 'gray'), (39, 'south', 'light_blue'), (52, 'east', 'gray'), (57, 'east', 'red')):
        x, z = at(a, 43.6)
        k.bed(x, 1, z, way, colour)
    for a, d, block in ((45, 45.6, 'barrel[facing=up]'), (31.5, 43, 'hay_block[axis=y]'), (58.6, 42, 'barrel[facing=up]')):
        x, z = at(a, d)
        k.set(x, 1, z, block).set(x, 2, z, 'lantern')
    # South west is the store. It is mostly umbrellas and string.
    for a, d, block, over in ((126, 43, 'barrel[facing=up]', 'decorated_pot'), (128, 45, 'barrel[facing=up]', 'barrel[facing=up]'), (131, 45.6, 'white_wool', 'lantern'), (134, 46, 'hay_block[axis=y]', None), (141, 46, 'barrel[facing=up]', 'candle[candles=3,lit=true]'),
                              (145, 45, 'white_wool', 'yellow_wool'), (148, 44, 'barrel[facing=up]', 'lantern'), (149, 41.6, 'spruce_planks', 'decorated_pot')):
        x, z = at(a, d)
        k.set(x, 1, z, block)
        if over:
            k.set(x, 2, z, over)
    k.loot(*(lambda p: (p[0], 1, p[1]))(at(137, 46)), 'east', kind='barrel')
    # North west they wrote it all down.
    for a, d, block, over in ((211, 43, 'bookshelf', 'bookshelf'), (213, 45, 'bookshelf', 'lantern'), (217, 46, 'dark_oak_slab[type=top]', 'decorated_pot'), (219, 46, 'dark_oak_slab[type=top]', 'candle[candles=4,lit=true]'), (222, 46.4, 'cartography_table', None),
                              (226, 46, 'dark_oak_slab[type=top]', 'pale_oak_pressure_plate'), (229, 45.4, 'bookshelf', 'bookshelf'), (233, 44, 'bookshelf', 'lantern'), (233, 41.4, 'barrel[facing=up]', None)):
        x, z = at(a, d)
        k.set(x, 1, z, block)
        if over:
            k.set(x, 2, z, over)
    x, z = at(216, 42)
    k.note(x, 1, z, 'Last Entry', 'The bolt is eleven metres over the cook tent. We measured it twice with the same string. It does not come down and it does not go up.\nWe have kept the stove going under it because the stove was what we had.',
           'If it lands we will not hear it. That is the one thing we are sure of.\nTomas has put his hand out to catch the tea. It has not reached it yet. He is very good at waiting.', facing='east')
    return camp_ground(k, r, at, C)


def camp_ground(k, r, at, C):
    """Tents, washing, a latrine that got away and the mouth of the tunnel."""
    for a, out, one, two in ((29, 'west', 'white_wool', 'light_gray_wool'), (60, 'north', 'white_wool', 'light_blue_wool'), (121, 'north', 'white_wool', 'yellow_wool'), (152, 'east', 'white_wool', 'light_gray_wool'),
                             (206, 'east', 'white_wool', 'light_blue_wool'), (241, 'south', 'white_wool', 'light_gray_wool'), (286, 'south', 'white_wool', 'yellow_wool')):
        x, z = at(a, 35.4)
        bell(k, x, z, 3, 7, one, two, out)
        k.disc(x, 0, z, 3, WORN)
        dx, dz = {'north': (0, 1), 'south': (0, -1), 'west': (1, 0), 'east': (-1, 0)}[out]
        k.set(x + dx * 2, 1, z + dz * 2, 'barrel[facing=up]').set(x + dx * 2, 2, z + dz * 2, 'lantern')
        # What a tent pole does when there is lightning looking for something to land on.
        with k.held():
            k.set(x, 9, z, 'end_rod[facing=up]').set(x, 10, z, BEAD).set(x + r.choice((-1, 1)), 11, z, 'end_rod[facing=up]')
    for a in (8, 172, 188, 262, 300, 352):
        x, z = at(a, 32.6)
        k.fill(x, 1, z, x, 4, z, 'dark_oak_fence')
        with k.held():
            k.fill(x, 5, z, x + 3, 5, z, 'dark_oak_fence').set(x + 3, 4, z, 'iron_chain[axis=y]').set(x + 3, 3, z, 'lantern[hanging=true]')
    # The washing. It would be dry by now if it were later.
    k.fill(23, 1, 27, 23, 6, 27, 'spruce_fence').fill(23, 1, 36, 23, 6, 36, 'spruce_fence')
    with k.held():
        k.fill(23, 6, 28, 23, 6, 35, 'iron_chain[axis=z]')
        for z, colour, m in ((28, 'white', 4), (30, 'light_blue', 3), (31, 'red', 3), (33, 'white', 5), (35, 'gray', 2)):
            for i in range(m):
                k.set(24 + i, 6 + (i > 2), z, colour + '_wool')
    # The latrine left at nine minutes to. It was occupied.
    x, z = at(133, 34)
    k.fill(x - 1, 0, z - 1, x + 1, 0, z + 1, 'coarse_dirt').set(x, 0, z, 'black_concrete')
    with k.held():
        y = 9
        k.fill(x - 1, y, z - 1, x + 2, y, z + 2, 'spruce_planks').fill(x - 1, y + 1, z - 1, x + 2, y + 4, z + 2, 'spruce_planks').fill(x, y + 1, z, x + 1, y + 4, z + 1, 'air')
        k.fill(x - 2, y + 5, z - 2, x + 3, y + 5, z + 3, 'dark_oak_slab[type=bottom]').fill(x + 2, y + 1, z, x + 2, y + 3, z + 1, 'air').set(x, y + 1, z + 1, 'spruce_stairs[facing=west,half=top]')
        k.set(x + 3, y + 1, z, 'spruce_trapdoor[facing=west,half=bottom,open=true]').set(x + 3, y + 2, z, 'spruce_trapdoor[facing=west,half=bottom,open=true]').set(x - 1, y + 3, z, 'yellow_stained_glass')
        k.set(x, y - 2, z, 'coarse_dirt').set(x + 1, y - 3, z + 1, 'packed_mud').set(x - 1, y - 1, z, 'spruce_slab[type=top]')
    k.stand(x + 1, y + 1, z, yaw=-90, look='plate')
    blown(k, x + 3, y + 2, z + 1, 14, 14, PAPERS, 8, lift=0.35, wide=2.2, streak=0)

    # The tunnel. A hill of what came out of it, a frame over the shaft and a mouth with props.
    HEAP = {'cc:storm_slate': 6, 'gravel': 3, 'coarse_dirt': 2, 'cobblestone': 1}
    hill = lumps(k, [(C, 0, 96, 13.5, 11, 10.5), (C - 9, 0, 97, 8, 6, 8), (C + 10, 0, 97, 8, 7, 8), (C + 2, 3, 98, 9, 10, 7)], (lambda x, y, z: z < 86 or abs(x - C) < 4 and y < 7 and z < 97,), (HEAP, HEAP, HEAP), 'cc:storm_slate', 1)
    climbable(k, hill, HEAP, lambda x, z: z < 86)
    for z in range(85, 97, 3):
        for x in (C - 4, C + 4):
            k.fill(x, 1, z, x, 7, z, FRAME)
        k.fill(C - 5, 8 if z == 85 else 7, z, C + 5, 8 if z == 85 else 7, z, 'stripped_spruce_log[axis=x]').set(C - 3, 6, z, 'spruce_stairs[facing=west,half=top]').set(C + 3, 6, z, 'spruce_stairs[facing=east,half=top]')
        if z > 85:
            k.set(C - 2, 6, z, 'lantern[hanging=true]')
    k.fill(C - 6, 1, 85, C - 5, 9, 86, {'cobblestone': 3, 'stone_bricks': 2}).fill(C + 5, 1, 85, C + 6, 9, 86, {'cobblestone': 3, 'stone_bricks': 2}).fill(C - 6, 9, 85, C + 6, 10, 86, {'cobblestone': 3, 'stone_bricks': 2})
    k.fill(C - 7, 11, 84, C + 7, 11, 86, 'stone_brick_slab[type=bottom]').set(C - 5, 7, 84, 'lantern[hanging=true]').set(C + 5, 7, 84, 'lantern[hanging=true]').set(C - 5, 8, 84, 'spruce_stairs[facing=south,half=top]').set(C + 5, 8, 84, 'spruce_stairs[facing=south,half=top]')
    k.fill(C - 3, 0, 78, C + 3, 0, 97, {'gravel': 3, 'cobblestone': 2, 'coarse_dirt': 2}).fill(C - 3, 1, 97, C + 3, 6, 97, 'black_concrete')
    for z in range(86, 97):
        k.set(C + 2, 1, z, 'rail[shape=north_south]')
    k.fill(C - 1, 11, 94, C + 5, 11, 100, 'spruce_planks')
    for x, z in ((C - 1, 94), (C + 5, 94), (C - 1, 100), (C + 5, 100)):
        k.fill(x, 12, z, x, 19, z, FRAME)
    k.fill(C - 1, 20, 94, C + 5, 20, 94, 'stripped_spruce_log[axis=x]').fill(C - 1, 20, 100, C + 5, 20, 100, 'stripped_spruce_log[axis=x]').fill(C + 2, 20, 94, C + 2, 20, 100, 'stripped_spruce_log[axis=z]')
    for y in range(-3, 4):
        for z in range(-3, 4):
            if 2.4 < math.hypot(y, z) < 3.5 or abs(math.hypot(y, z)) < 0.6 or y == 0 or z == 0:
                k.set(C + 2, 22 + y, 97 + z, 'waxed_copper_block' if math.hypot(y, z) > 2.4 or not (y or z) else 'spruce_planks')
    k.fill(C + 2, 12, 94, C + 2, 21, 94, 'iron_chain[axis=y]').set(C + 2, 11, 94, 'barrel[facing=up]')
    k.note(C - 4, 1, 82, 'Tunnel Diary', 'We have been digging since Tuesday. It is Tuesday.\nThe plan is to be under it when it lands.', 'Tomas asked how far down is far enough. We looked at the bolt and then at the spade and nobody said.', facing='north')
    k.stand(C + 5, 1, 82, yaw=160, look='stormhold')

    # The rain, with the floor kept clear of it.
    rain(k, 260, (2, 4, 2, 102, 44, 102), lambda x, y, z: math.hypot(x - C, z - C) > 34 or y > 15, 77, big=0.12, tail=8)
    k.lair((C, 1, C - 6), (C, 1, 82))
    return k.close()


def draw(c):
    weather_post(c)
    market(c)
    mess(c)
    tunnel_camp(c)
