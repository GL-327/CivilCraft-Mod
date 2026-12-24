"""The places of Worn Through (B9), a world that is only cloth and has worn through: a needle that stopped in the middle of a stitch, a yard of cotton reels, a thimble somebody dropped,
a pair of shears that stands over the cutting table and the machine that sewed the last seam. copy_012.py calls draw(c)."""

import math
import random

from joinery import LETTERS
from places_local import Local
from places_stoppedstorm import Stopped, cells_round, climbable, limb, round_the, spline, turned
from places_truenorth import unpit

TAU = math.tau
FELT, THREAD, LINT = 'cc:worn_felt', 'cc:seam_thread', 'cc:lint'
GROUND = {FELT: 7, 'grass_block': 2, 'coarse_dirt': 1, LINT: 1}
STEEL = {'iron_block': 6, 'light_gray_concrete': 1}
DECK = {'birch_planks': 4, 'oak_planks': 1}
# What the crew cut off the world to mend it with: a lawn, a beach, a field under snow, somebody's wall, a piece of sea, a floor.
PLACES = ({'grass_block': 7, 'moss_block': 2}, {'smooth_sandstone': 5, 'cut_sandstone': 1}, {'snow_block': 6, 'white_wool': 1}, {'bricks': 6, 'granite': 1}, {'light_blue_wool': 5, 'packed_ice': 1},
          {'birch_planks': 3, 'stripped_birch_log': 1}, {FELT: 5, 'light_gray_wool': 1})
HEADS = ('red_concrete', 'light_blue_concrete', 'yellow_concrete', 'white_concrete', 'lime_concrete')


class Lean:
    """A straight thing that leans: foot is where it goes into the ground, dx and dz how far it goes over for every block it goes up."""

    def __init__(self, foot, dx, dz):
        self.foot, self.dx, self.dz = foot, dx, dz

    def mid(self, y):
        return self.foot[0] + self.dx * y, self.foot[1] + self.dz * y

    def at(self, y, x=0.0, z=0.0):
        return self.foot[0] + self.dx * y + x, y, self.foot[1] + self.dz * y + z


def pin(k, x, z, h, head, lean=(0, 0), r=1.7, y=0, thick=0.62):
    """A dressmaker's pin stuck into the ground: a thin steel shank and a round glass head."""
    top = (x + lean[0], y + h, z + lean[1])
    limb(k, [(x, y, z), top], thick, thick, 'iron_block')
    k.ball(top[0], top[1] + r * 0.7, top[2], r, head)
    return top


def patch(col, row, u, v, size=6.0):
    """One spot on a quilt: which place the square was cut from, with a running stitch along its edges. u and v count from the square's corner."""
    if min(u, v) < 1 and int(u + v) % 4 < 2:
        return THREAD
    return PLACES[(col * 3 + row * 5 + (col * row) % 2) % len(PLACES)]


def stitch(k, a, b, high=3.0, r=0.9):
    """One stitch over the ground from a to b."""
    pts = [(a[0] + (b[0] - a[0]) * i / 10, -0.6 + high * math.sin(math.pi * i / 10), a[1] + (b[1] - a[1]) * i / 10) for i in range(11)]
    return limb(k, pts, r, r, THREAD)


# 1. The Repair Crew's Tent

def repair_tent(c):
    k = Stopped(c.build('worn_repair_tent', (68, 66, 62), 'the last repair crew\'s tent. It is the last patch they made, sewn from whatever they cut off the world to mend it with, and it hangs where the needle '
                        'stopped, halfway through a stitch'), grain=(2.2, 1.4))
    X, Z, r = 35, 30, random.Random(12)
    k.ground(GROUND, reach=lambda x, z: math.hypot((x - 34) / 33.5, (z - 30) / 30.5), edge=6)
    needle = Lean((29.4, 31.6), 0.225, -0.062)
    PEAK, px, pz = 30.0, *needle.mid(28)

    def height(x, z):
        """How high the cloth hangs over a spot, or None outside it."""
        dx, dz = x - px, z - pz
        d, a = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 360
        reach = 25.0 + 2.4 * math.cos(math.radians(6 * a + 40))
        t = d / reach
        if t > 1:
            return None
        h = PEAK * (1 - t) ** 1.95 + 3.2 * math.cos(math.radians(6 * a + 40)) * t * (1 - t) * 2
        for at, wide, high in ((92, 16, 9.5), (318, 11, 7.0)):
            off = abs((a - at + 180) % 360 - 180)
            h += high * math.exp(-(off / wide) ** 2) * t ** 2.2
        return max(1.0, h)

    field = {(x, z): height(x, z) for x in range(68) for z in range(62)}
    for (x, z), h in field.items():
        if h is None:
            continue
        near = [field.get((x + dx, z + dz)) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        low = min([q for q in near if q is not None] + [h])
        top = round(h)
        base = top if top - round(low) < 2 else round(low) + 1
        d, a = math.hypot(x - px, z - pz), math.degrees(math.atan2(z - pz, x - px)) % 360
        slope = math.hypot(d, PEAK - h)
        big = 8.6
        row = int(slope / big)
        ring = (4, 7, 10, 13, 15, 17)[min(row, 5)]
        col = a / 360 * ring
        wide = max(3.0, TAU * d / ring)
        for y in range(1, top + 1):
            if y >= base or top <= 2:
                k.set(x, y, z, patch(int(col) % ring, row, (col % 1) * wide, slope % big))
            else:
                k.set(x, y, z, 'air')
        if top > 2:
            k.set(x, 0, z, {FELT: 6, LINT: 1} if d > 8 else {FELT: 3, 'light_gray_wool': 1})
    return tent_life(k, X, Z, r, needle, field, px, pz)


def tent_life(k, X, Z, r, needle, field, px, pz):
    """The needle, the thread that is still in it, the stair of thread up to its eye and what the crew left under the cloth."""
    # The needle: a point that has gone through the ground, a shank and an eye that somebody could live in.
    EYE = 46
    for y in range(0, EYE + 1):
        mx, mz = needle.mid(y)
        w = 1.9
        for x in range(int(mx) - 4, int(mx) + 6):
            for z in range(int(mz) - 4, int(mz) + 6):
                d = math.hypot(x - mx, z - mz)
                if d <= w + 0.15:
                    k.set(x, y, z, 'quartz_block' if x - mx < -0.9 else 'light_gray_concrete' if x - mx > 1.0 else 'iron_block')
    hoop = [needle.at(52.4 - 7.4 * math.cos(TAU * i / 48), 0, 4.3 * math.sin(TAU * i / 48)) for i in range(49)]
    limb(k, [needle.at(59, 0, 0), needle.at(62.4, 0, 0)], 1.4, 0.7, STEEL)
    # The stair is the last of the thread, wound round the shank from the floor to the eye.
    round_the(k, needle, 2.5, 4.5, 1, EYE, 'mangrove_slab', 8, turn=0.3)
    for y in range(3, EYE - 1):
        mx, mz = needle.mid(y)
        for x in range(int(mx) - 6, int(mx) + 7):
            for z in range(int(mz) - 6, int(mz) + 7):
                if 4.0 < math.hypot(x - mx, z - mz) <= 5.0 and k.get(x, y, z) == 'mangrove_slab' and k.empty(x, y + 1, z) and (x + z) % 2 == 0:
                    k.set(x, y + 1, z, 'iron_bars')
    ex, ez = needle.mid(EYE)
    for x in range(int(ex) - 6, int(ex) + 8):
        for z in range(int(ez) - 6, int(ez) + 8):
            d, a = math.hypot(x - ex, z - ez), math.degrees(math.atan2(z - ez, x - ex)) % 360
            if d <= 5.3 and (a - 14) % 360 <= 168:
                k.set(x, EYE, z, DECK).air(x, EYE + 1, z, x, EYE + 3, z)
                if d > 4.5:
                    k.set(x, EYE + 1, z, 'mangrove_fence')
    limb(k, hoop, 0.95, 0.95, STEEL)
    for i in range(4):
        x, z = ex + 4.2 * math.cos(i * 1.57 + 0.8), ez + 4.2 * math.sin(i * 1.57 + 0.8)
        limb(k, [(x, EYE - 1, z), (ex + (x - ex) * 0.4 - 0.7, EYE - 5, ez + (z - ez) * 0.4)], 0.4, 0.4, 'mangrove_wood', soft=True)
    # Thread through the eye: one tail goes to the ground and on across the land as a seam, the other was bitten off.
    top = needle.at(57.4)
    limb(k, spline([(top[0] - 7, 49.5, top[2] + 6), (top[0] - 5.5, 55.5, top[2] + 3), top, (top[0] + 6, 56.5, top[2] - 3), (top[0] + 12.5, 42, top[2] - 5.5), (62.5, 22, 17), (62.6, 0, 20)], 60), 1.0, 1.0, THREAD)
    for i, (dx, dy, dz) in enumerate(((-1.6, -2.6, 0.6), (0.2, -3.6, 1.4), (1.2, -2.2, -0.4))):
        limb(k, [(top[0] - 7, 49.5, top[2] + 6), (top[0] - 7 + dx, 49.5 + dy, top[2] + 6 + dz)], 0.5, 0.4, THREAD)
    marks = [(62.6, 20), (62, 29), (60, 38), (54.5, 46.5), (46.5, 52.5), (36, 56.5)]
    for a, b in zip(marks, marks[1:]):
        dx, dz = (b[0] - a[0]) * 0.16, (b[1] - a[1]) * 0.16
        stitch(k, (a[0] + dx, a[1] + dz), (b[0] - dx, b[1] - dz), 3.4, 0.95) if b[0] > 40 else stitch(k, (a[0] + dx, a[1] + dz), (b[0] - dx, b[1] - dz), 1.6, 0.9)
    for a, b in zip(((2.5, 35), (10, 34)), ((9.5, 34.2), (16, 33.2))):
        stitch(k, a, b, 3.0, 0.95)
    # The hem is held down with pins and with rope to them.
    for i in range(11):
        a = 20 + i * 32.7
        if abs((a - 92 + 180) % 360 - 180) < 14 or abs((a - 318 + 180) % 360 - 180) < 12:
            continue
        q = math.radians(a)
        x, z = px + 27.4 * math.cos(q), pz + 27.4 * math.sin(q)
        if not (3 < x < 65 and 3 < z < 58):
            continue
        tip = pin(k, x, z, r.uniform(6, 9.5), HEADS[i % 5], (2.4 * math.cos(q), 2.4 * math.sin(q)), 1.6)
        inner = px + 20 * math.cos(q), pz + 20 * math.sin(q)
        h = field.get((round(inner[0]), round(inner[1]))) or 1
        k.cable((round(tip[0]), round(tip[1] - 1), round(tip[2])), (round(inner[0]), round(h) + 1, round(inner[1])), 1, 'iron_chain[axis=y]') if h < 7 else None
    for x, h, head in ((26.5, 13, 'red_concrete'), (43.5, 11.5, 'yellow_concrete')):
        pin(k, x, 53.5, h, head, (-1.6 if x < 35 else 1.6, 0.6), 2.0)
    return crew(k, X, Z, r, needle, field, px, pz)


def crew(k, X, Z, r, needle, field, px, pz):
    """Under the cloth: the bench, the loom, four cots, a pot of soup and the last hole they closed."""
    k.path([(35, 60), (35, 40)], 3, {'coarse_dirt': 2, FELT: 3, 'gravel': 1})
    # The hole the needle went into, with a hem sewn round it.
    fx, fz = needle.mid(0)
    for x in range(int(fx) - 7, int(fx) + 8):
        for z in range(int(fz) - 7, int(fz) + 8):
            d = math.hypot(x - fx, z - fz)
            if d < 6.4:
                k.set(x, 0, z, 'black_wool' if d < 2.8 else THREAD if d < 3.8 or 5.4 < d and int(math.degrees(math.atan2(z - fz, x - fx)) / 18) % 2 else 'white_wool')
    # Cutting table, with a piece of somebody's lawn on it and the shears.
    k.fill(43, 1, 36, 49, 1, 38, 'birch_slab[type=top]').fill(43, 1, 36, 43, 1, 38, 'birch_planks').fill(49, 1, 36, 49, 1, 38, 'birch_planks').fill(44, 2, 36, 46, 2, 37, 'moss_carpet').fill(47, 2, 37, 48, 2, 38, 'white_carpet').set(47, 2, 36, 'red_carpet').set(49, 2, 36, 'lantern')
    k.set(45, 1, 39, 'birch_stairs[facing=north]').set(47, 1, 39, 'birch_stairs[facing=north]')
    for i, (x, z, block) in enumerate(((50, 33, 'red_wool'), (50, 32, 'light_blue_wool'), (51, 33, 'white_wool'), (50.0, 31, 'yellow_wool'))):
        k.fill(int(x), 1, int(z), int(x) + (2 if i < 2 else 1), 1, int(z), 'stripped_birch_log[axis=x]').fill(int(x), 2, int(z), int(x) + 1, 2, int(z), block)
    # The loom and the baskets.
    k.fill(25, 1, 39, 25, 4, 39, 'stripped_birch_log[axis=y]').fill(29, 1, 39, 29, 4, 39, 'stripped_birch_log[axis=y]').fill(25, 5, 39, 29, 5, 39, 'stripped_birch_log[axis=x]').fill(26, 2, 39, 28, 4, 39, 'white_wool').fill(26, 2, 39, 28, 2, 39, THREAD).set(27, 1, 39, 'loom[facing=south]').set(27, 1, 41, 'birch_stairs[facing=north]')
    k.set(24, 1, 38, 'barrel[facing=up]').set(24, 2, 38, 'red_carpet').set(31, 1, 40, 'stripped_oak_log[axis=y]').set(24, 1, 37, 'stripped_oak_log[axis=y]').set(31, 1, 39, 'stripped_oak_log[axis=y]')
    # Cots, the pot and the washing.
    for i, (x, z) in enumerate(((28, 17), (31, 15), (34, 14), (37, 14))):
        k.bed(x, 1, z, 'north', ('red', 'light_blue', 'yellow', 'white')[i]).set(x + 1, 1, z - 1, 'barrel[facing=up]' if i % 2 else 'birch_planks').set(x + 1, 2, z - 1, 'candle[candles=2,lit=true]' if i % 2 == 0 else 'decorated_pot')
    k.set(43, 1, 22, 'campfire[lit=true,facing=south]').set(45, 1, 22, 'cauldron').set(46, 1, 21, 'barrel[facing=up]').set(41, 1, 23, 'stripped_birch_log[axis=x]').set(43, 1, 25, 'stripped_birch_log[axis=x]').set(44, 1, 25, 'stripped_birch_log[axis=x]')
    k.fill(22, 1, 24, 22, 5, 24, 'stripped_birch_log[axis=y]').fill(22, 1, 30, 22, 5, 30, 'stripped_birch_log[axis=y]')
    for z in range(25, 30):
        k.set(22, 5, z, 'iron_chain[axis=z]')
        if z != 27:
            k.set(22, 4, z, ('white_wool', 'light_blue_wool', 'red_wool', FELT)[(z - 25) % 4]).set(22, 3, z, 'white_wool' if z in (25, 29) else 'air')
    for x, z in ((33, 40), (26, 32), (44, 33), (32, 19), (41, 24), (37, 38)):
        h = field.get((x, z)) or 0
        y = int(h) - 1
        while y > 4 and not k.empty(x, y, z):
            y -= 1
        if y > 5 and not k.empty(x, y + 1, z):
            k.fill(x, max(6, y - 2), z, x, y, z, 'iron_chain[axis=y]').set(x, max(5, y - 3), z, 'lantern[hanging=true]')
    # The last hole, sewn shut from the inside. There is a buttonhole at the back of it.
    cx, cz = 23, 20
    for x in range(cx - 5, cx + 6):
        for y in range(1, 7):
            for z in range(cz - 5, cz + 6):
                d = math.sqrt(((x - cx) / 4.4) ** 2 + ((y - 1) / 5.0) ** 2 + ((z - cz) / 4.4) ** 2)
                if d <= 1.05:
                    a = math.degrees(math.atan2(z - cz, x - cx)) % 360
                    seam = abs((a - 45 + 180) % 360 - 180) * d * 4.4 / 57 < 1.5
                    k.set(x, y, z, 'air' if d < 0.8 else (THREAD if y % 2 else 'black_wool') if seam else {FELT: 4, 'light_gray_wool': 1})
    k.fill(cx - 5, 1, cz, cx - 3, 2, cz, 'air').set(cx, 1, cz + 2, 'lantern')
    k.loot(cx + 1, 1, cz - 2, 'south', kind='barrel')
    k.stand(cx + 2, 1, cz + 1, yaw=90, look='patchwork')
    k.note(29, 1, 24, 'Crew Log', 'Day 40.\nThread: two spools.\nHoles: more than yesterday.', 'Day 52.\nThread: none.\nWe are using our own sleeves now. Marta says it holds better than you would think.',
           'Day 60.\nWe sewed the last one shut from the inside.', facing='south')
    ex, ez = needle.mid(46)
    k.loot(round(ex + 3), 47, round(ez) + 1, 'west', kind='chest')
    k.note(round(ex + 2), 47, round(ez) + 3, 'In the Eye', 'From up here you can see every seam we ever did. They are straight as far as the river.\nAfter the river you can see where we started sewing at night.',
           'We never found out who had been using the needle before us. It was still warm.', facing='north')
    unpit(k, 0, 0, 67, 61, FELT)
    return k.close()


# 2. The Spool Yard

WOOD = {'stripped_oak_wood': 5, 'oak_planks': 3}
RIM = {'oak_planks': 4, 'stripped_oak_wood': 2, 'birch_planks': 1}


def reel(k, x, z, h, rim, core, thick=2, bore=1.4):
    """A cotton reel as big as a house, standing on its end: two wooden rims with a rounded edge and a core between them."""
    for y in range(1, h + 1):
        far = min(y - 1, h - y)
        if far < thick:
            w = rim - (0.7 if y in (1, h) else 0)
            k.disc(x, y, z, w, RIM)
            for a in range(0, 360, 2):
                q = math.radians(a)
                if y not in (1, h):
                    k.set(x + (w - 0.2) * math.cos(q), y, z + (w - 0.2) * math.sin(q), 'spruce_planks')
        else:
            k.disc(x, y, z, core, WOOD)
            for a in range(0, 360, 4):
                q = math.radians(a)
                if (y * 0.9 + a / 360 * 6) % 6 < 1.1:
                    k.set(x + (core - 0.3) * math.cos(q), y, z + (core - 0.3) * math.sin(q), 'stripped_spruce_wood')
    k.disc(x, h, z, bore, 'black_concrete')
    return k


def small_reel(k, x, y, z, wool=None):
    """One of the two hundred. Most of them are bare."""
    k.disc(x, y, z, 1.5, 'oak_planks').fill(x, y + 1, z, x, y + 2, z, 'stripped_oak_log[axis=y]').disc(x, y + 3, z, 1.5, 'oak_planks')
    if wool:
        k.fill(x - 1, y + 1, z, x + 1, y + 2, z, wool).fill(x, y + 1, z - 1, x, y + 2, z + 1, wool)


def span(k, a, b, y, deck, rail, wide=1.4, sag=0):
    """A thread you can walk along between two places on one level, with a line to hold on either side."""
    n = math.hypot(b[0] - a[0], b[1] - a[1])
    dx, dz = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    for x in range(int(min(a[0], b[0])) - 4, int(max(a[0], b[0])) + 5):
        for z in range(int(min(a[1], b[1])) - 4, int(max(a[1], b[1])) + 5):
            t, w = (x - a[0]) * dx + (z - a[1]) * dz, (z - a[1]) * dx - (x - a[0]) * dz
            if -0.6 <= t <= n + 0.6 and abs(w) <= wide + 0.9:
                j = y - round(sag * math.sin(math.pi * max(0, min(1, t / n))))
                if abs(w) <= wide:
                    k.set(x, j, z, deck).air(x, j + 1, z, x, j + 3, z)
                elif k.empty(x, j + 1, z) and k.empty(x, j, z):
                    k.set(x, j, z, deck).set(x, j + 1, z, rail)


def spool_yard(c):
    k = Stopped(c.build('worn_spool_yard', (74, 58, 66), 'the yard where the crew kept its thread, four cotton reels as big as houses. The red one has just enough left on it to walk up, the storekeeper lives in the '
                        'blue one, the tall one is bare and the white one rolled away and let its thread out across the yard'), grain=(2.4, 1.6))
    r = random.Random(214)
    k.ground(GROUND, reach=lambda x, z: math.hypot((x - 37) / 36.5, (z - 33) / 33.0) * 0.55 + max(abs(x - 37) / 36.5, abs(z - 33) / 33.0) * 0.45, edge=6)
    ax, az, bx, bz, cx, cz, dz = 20, 24, 53, 19, 38, 48, 49
    k.disc(ax, 0, az, 12.5, 'oak_planks').disc(bx, 0, bz, 11.5, 'oak_planks').disc(cx, 0, cz, 10, 'oak_planks')
    # The white thread that ran out, from the gate to where the reel stopped.
    lane = spline([(28, 0, 65), (27, 0, 56), (24, 0, 44), (31, 0, 36), (42, 0, 34), (51, 0, 35), (58, 0, 40), (61, 0, 45)], 90)
    for x, _, z in lane:
        for i in range(-2, 3):
            for j in range(-2, 3):
                if math.hypot(i, j) < 1.8 and not k.empty(x + i, 0, z + j):
                    k.set(x + i, 0, z + j, 'white_wool' if (int(x + i) + int(z + j)) % 4 else 'light_gray_wool')

    # The red reel. What is left on it goes round the core three times and is the way up.
    A = 34
    reel(k, ax, az, A, 11.4, 4.6)
    k.disc(ax, A, az, 8.2, 'white_concrete', inner=1.6).disc(ax, A, az, 8.2, 'gold_block', inner=7.6)
    for i, ch in enumerate('40'):
        for j, row in enumerate(LETTERS[ch].split()):
            for n, dot in enumerate(row):
                if dot == '#':
                    k.set(ax - 3 + i * 4 + n, A, az + 2 + j, 'black_concrete')
    k.fill(ax - 1, 1, az + 13, ax + 2, 1, az + 13, 'oak_stairs[facing=north]').fill(ax - 1, 1, az + 11, ax + 2, 2, az + 12, 'oak_planks').fill(ax - 1, 2, az + 12, ax + 2, 2, az + 12, 'oak_stairs[facing=north]')
    core = Lean((ax, az), 0, 0)
    round_the(k, core, 5.3, 8.6, 3, A, 'mangrove_slab', 12, turn=0.18)
    for x in range(ax - 10, ax + 11):
        for z in range(az - 10, az + 11):
            for y in range(3, A):
                if k.get(x, y, z) == 'mangrove_slab':
                    if k.empty(x, y - 1, z):
                        k.set(x, y - 1, z, THREAD)
                    if k.empty(x, y - 2, z) and math.hypot(x - ax, z - az) < 8:
                        k.set(x, y - 2, z, THREAD)
    return yard_reels(k, r, ax, az, bx, bz, cx, cz, dz, A)


def yard_reels(k, r, ax, az, bx, bz, cx, cz, dz, A):
    """The blue reel somebody lives in, the bare one with the lookout, the one that rolled away and the rest of the stock."""
    # The blue reel: three floors inside the thread, round a stair where the core was.
    B = 22
    reel(k, bx, bz, B, 10.4, 3)
    wound = lambda y: 8.5 + 1.1 * math.sin(math.pi * (y - 2) / (B - 3))  # noqa: E731
    for x in range(bx - 11, bx + 12):
        for z in range(bz - 11, bz + 12):
            d, a = math.hypot(x - bx, z - bz), math.degrees(math.atan2(z - bz, x - bx)) % 360
            for y in range(3, B - 1):
                w = wound(y)
                if d > w:
                    continue
                if d > w - 1.7:
                    glass = (y in (5, 6, 11, 12, 17, 18)) and min(abs((a - m + 180) % 360 - 180) for m in (20, 70, 120, 250, 300, 340)) * d / 57 < 1.3
                    k.set(x, y, z, 'light_blue_stained_glass' if glass else 'light_blue_wool' if y % 3 == 0 else {'blue_wool': 6, 'light_blue_wool': 1})
                else:
                    k.set(x, y, z, DECK if y in (9, 15) else 'air')
    k.disc(bx, 2, bz, 7.4, DECK)
    k.spiral(bx, bz, 3, B, 'birch_slab', 'stripped_oak_log[axis=y]', r=2, turn=0.4)
    for y in (6, 12, 18):
        k.set(bx, y, bz, 'shroomlight')
    # Its door, in the side that looks at the red reel, with a strand pulled aside.
    k.air(bx - 10, 3, bz + 3, bx - 6, 5, bz + 5)
    for z in range(bz + 2, bz + 7):
        for y in range(3, 8):
            if z in (bz + 2, bz + 6) or y > 5:
                for x in range(bx - 10, bx - 6):
                    if not k.empty(x, y, z):
                        k.set(x, y, z, 'white_wool')
                        break
    for i in range(3):
        k.fill(bx - 11 - i, 1, bz + 3, bx - 11 - i, 2 - i if i < 2 else 1, bz + 5, 'oak_stairs[facing=east]' if i else 'oak_planks')
    k.fill(bx - 12, 2, bz + 3, bx - 12, 2, bz + 5, 'oak_stairs[facing=east]').fill(bx - 12, 1, bz + 3, bx - 12, 1, bz + 5, 'oak_planks').fill(bx - 13, 1, bz + 3, bx - 13, 1, bz + 5, 'oak_stairs[facing=east]')
    p = lambda deg, far: (round(bx + far * math.cos(math.radians(deg))), round(bz + far * math.sin(math.radians(deg))))  # noqa: E731
    for deg, y, block, over in ((95, 3, 'birch_planks', 'lantern'), (110, 3, 'birch_planks', None), (45, 3, 'barrel[facing=up]', 'barrel[facing=up]'), (30, 3, 'barrel[facing=up]', None), (0, 3, 'bookshelf', 'bookshelf'), (345, 3, 'bookshelf', 'bookshelf'), (330, 3, 'bookshelf', 'lantern'),
                                (270, 3, 'loom[facing=south]', None), (285, 3, 'white_wool', 'red_carpet'), (90, 10, 'smoker[facing=north,lit=true]', None), (105, 10, 'cauldron', None), (120, 10, 'barrel[facing=up]', 'decorated_pot'), (45, 10, 'birch_planks', 'candle[candles=3,lit=true]'),
                                (0, 10, 'bookshelf', 'bookshelf'), (225, 10, 'birch_planks', 'lantern'), (300, 16, 'white_wool', 'white_wool'), (320, 16, 'light_blue_wool', 'red_wool'), (340, 16, 'yellow_wool', None), (30, 16, 'barrel[facing=up]', 'lantern'), (60, 16, 'red_wool', 'white_wool')):
        x, z = p(deg, 6.2)
        k.set(x, y, z, block)
        if over:
            k.set(x, y + 1, z, over)
    x, z = p(265, 5.6)
    k.bed(x, 10, z, 'west', 'blue')
    for y, one, two in ((3, 'light_blue_carpet', 'white_carpet'), (10, 'red_carpet', 'yellow_carpet')):
        for i in range(bx - 5, bx + 6):
            for j in range(bz - 5, bz + 6):
                d = math.hypot(i - bx, j - bz)
                if 3.2 < d < 5.2 and k.empty(i, y, j) and not k.empty(i, y - 1, j) and k.get(i, y - 1, j) != 'birch_slab':
                    k.set(i, y, j, two if d > 4.5 else one)
    for y in (8, 14, 20):
        for i, j in ((4, 1), (-4, -1), (1, -4)):
            if not k.empty(bx + i, y + 1, bz + j):
                k.set(bx + i, y, bz + j, 'lantern[hanging=true]')
    x, z = p(110, 4.9)
    k.set(x, 3, z, 'birch_stairs[facing=north]')
    x, z = p(100, 6.2)
    k.note(*p(80, 5.4)[:1], 3, p(80, 5.4)[1], 'Stock Book', 'Spools: 214.\nThread on them: none.\n\nCloth: one sail, two tents, my coat.',
           'The coat is going on the big rip by the needle tomorrow. I would like it back after. I do not expect it.', facing='north')
    x, z = p(100, 6)
    k.loot(x, 16, z, 'north', kind='barrel')
    k.fill(bx + 6, 3, bz - 3, bx + 6, 4, bz - 3, 'bookshelf')
    # On its roof the last sail is hung up to dry.
    k.fill(bx + 5, B + 1, bz - 6, bx + 5, B + 8, bz - 6, 'stripped_spruce_log[axis=y]').fill(bx + 5, B + 1, bz + 6, bx + 5, B + 8, bz + 6, 'stripped_spruce_log[axis=y]')
    for z in range(bz - 5, bz + 6):
        k.set(bx + 5, B + 8, z, 'iron_chain[axis=z]')
        low = B + 3 + round(1.2 * math.sin((z - bz) * 0.55))
        for y in range(low, B + 8):
            k.set(bx + 5 + (1 if y < B + 6 and abs(z - bz) < 4 else 0), y, z, 'white_wool' if (z + 40) % 5 else 'light_gray_wool')
    for x, z in cells_round(bx, bz, 9):
        if (x + z) % 2 == 0:
            k.set(x, B + 1, z, 'oak_fence')

    # The tall reel. There is one band of yellow left, high up, and a stair in the core.
    C = 46
    reel(k, cx, cz, C, 8.6, 4.4)
    for y in range(3, C - 1):
        k.disc(cx, y, cz, 3.2, 'air')
    k.fill(cx - 2, 2, cz - 2, cx + 2, 2, cz + 2, DECK)
    k.spiral(cx, cz, 3, C, 'birch_slab', 'stripped_oak_log[axis=y]', r=2, turn=0.0)
    for y in range(7, C, 8):
        k.set(cx, y, cz, 'shroomlight')
    for y in range(8, C - 4, 6):
        for ddx, ddz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for d in (3, 4):
                k.set(cx + ddx * d, y, cz + ddz * d, 'glass_pane' if d == 4 else 'air').set(cx + ddx * d, y + 1, cz + ddz * d, 'glass_pane' if d == 4 else 'air')
    for y in (A - 1, A):
        k.disc(cx, y, cz, 6.9 if y == A else 6.2, {'yellow_wool': 6, 'yellow_terracotta': 1}, inner=4.6)
    for y in (A - 3, A - 2, A + 4, A + 5):
        k.disc(cx, y, cz, 5.3, 'yellow_wool', inner=4.6)
    for x, z in cells_round(cx, cz, 7):
        if not k.empty(x, A, z):
            k.set(x, A + 1, z, 'oak_fence')
    # Its door at the foot and the one on to the thread.
    k.air(cx - 1, 3, cz - 5, cx + 1, 5, cz - 3).fill(cx - 1, 2, cz - 9, cx + 1, 2, cz - 9, 'air').fill(cx - 1, 1, cz - 9, cx + 1, 1, cz - 9, 'oak_stairs[facing=south]').fill(cx - 1, 2, cz - 8, cx + 1, 2, cz - 8, 'oak_stairs[facing=south]')
    q = math.atan2(az - cz, ax - cx)
    for i in range(6, 16):
        x, z = cx + i / 2 * math.cos(q), cz + i / 2 * math.sin(q)
        for w in (-0.7, 0, 0.7):
            k.air(x - w * math.sin(q), A + 1, z + w * math.cos(q), x - w * math.sin(q), A + 3, z + w * math.cos(q))
    span(k, (ax - 11.0 * math.cos(q), az - 11.0 * math.sin(q)), (cx + 6.6 * math.cos(q), cz + 6.6 * math.sin(q)), A, THREAD, 'mangrove_fence', 1.3)
    for i in range(16, 26):
        x, z = ax - i / 2 * math.cos(q), az - i / 2 * math.sin(q)
        k.air(x, A + 1, z, x, A + 3, z)
    # The lookout on top: a hoist, a chest and the edge of everything.
    for x, z in cells_round(cx, cz, 8):
        k.set(x, C + 1, z, 'oak_fence')
    # A button for a roof, with the mast of the hoist through the middle of it.
    k.fill(cx, C + 1, cz, cx, C + 11, cz, 'stripped_spruce_log[axis=y]')
    for x, z in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
        k.fill(cx + x, C + 1, cz + z, cx + x, C + 5, cz + z, 'stripped_oak_log[axis=y]')
    k.disc(cx, C + 6, cz, 6.8, {'red_concrete': 8, 'red_terracotta': 1}).disc(cx, C + 7, cz, 6.8, 'red_concrete', inner=5.2)
    for x, z in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        k.set(cx + x, C + 6, cz + z, 'air')
    with k.held():
        limb(k, [(cx - 5, C + 9, cz), (cx + 16, C + 10, cz)], 0.6, 0.5, 'stripped_spruce_wood')
        k.fill(cx - 5, C + 8, cz, cx - 4, C + 8, cz, 'smooth_stone')
        k.cable((cx, C + 11, cz), (cx + 14, C + 11, cz), 0, 'iron_chain[axis=x]')
        k.fill(cx + 15, C - 8, cz, cx + 15, C + 9, cz, 'iron_chain[axis=y]')
        small_reel(k, cx + 15, C - 12, cz, 'yellow_wool')
    k.bed(cx - 5, C + 1, cz - 2, 'north', 'red')
    k.loot(cx + 5, C + 1, cz + 2, 'west', kind='chest').set(cx + 5, C + 1, cz, 'barrel[facing=up]').set(cx + 5, C + 2, cz, 'lantern').set(cx - 5, C + 1, cz + 2, 'barrel[facing=up]').set(cx - 5, C + 2, cz + 2, 'candle[candles=2,lit=true]')
    k.note(cx + 3, C + 1, cz - 5, 'Lookout', 'Duty: watch for thread. If you see any thread that is not holding something together, note where it is and go and get it.\nThere is none. I have looked every day.',
           'Do not go and get the red one. That one is holding me up.', facing='south')
    return yard_rest(k, r, bx, bz, cx, cz, dz)


def yard_rest(k, r, bx, bz, cx, cz, dz):
    """The reel that rolled away with its room in the core, the racks, the cart and the gate."""
    x0, x1, R, Y = 53, 70, 9.6, 10
    for x in range(x0, x1 + 1):
        rim = x < x0 + 2 or x > x1 - 2
        for y in range(1, 21):
            for z in range(dz - 10, dz + 11):
                d = math.hypot(y - Y, z - dz)
                if rim and d <= R + 0.2 - (0.6 if x in (x0, x1) else 0):
                    k.set(x, y, z, 'air' if d < 3.6 else 'spruce_planks' if d > R - 0.8 else RIM)
                elif not rim and d <= 7.2 - 0.6 * abs(x - 61.5) / 7:
                    k.set(x, y, z, 'air' if d < 3.6 else WOOD if d < 4.7 else ('white_wool' if x % 3 else 'light_gray_wool'))
        k.fill(x, Y - 4, dz - 2, x, Y - 4, dz + 2, WOOD).fill(x, Y - 3, dz - 2, x, Y - 3, dz + 2, DECK)
    limb(k, [(61.5, 16.6, dz - 2), (61, 12, dz - 8.5), (61, 5, dz - 8.8), (61, 0, dz - 6)], 1.2, 1.2, 'white_wool')
    k.flight(x0 - 7, 1, dz - 1, 'east', 7, 3, 'oak_stairs', under='oak_planks', rail='oak_fence', head=4)
    k.fill(x1, Y - 2, dz - 3, x1, Y + 3, dz + 3, 'glass')
    for y in range(1, 21):
        for z in range(dz - 10, dz + 11):
            d = math.hypot(y - Y, z - dz)
            if 8.0 < d <= R - 0.4 or 3.6 <= d < 4.7 and k.get(x1, y, z) != 'glass':
                k.set(x1 + 1, y, z, 'spruce_planks')
            elif 4.7 <= d <= 8.0:
                k.set(x1, y, z, 'white_concrete' if d < 7.2 else 'gold_block')
    k.bed(x1 - 3, Y - 2, dz - 2, 'east', 'white').set(x1 - 1, Y - 2, dz + 2, 'barrel[facing=up]').set(x1 - 1, Y - 1, dz + 2, 'lantern').set(x1 - 4, Y - 2, dz + 2, 'oak_stairs[facing=south]').set(x1 - 5, Y - 2, dz + 2, 'oak_planks').set(x1 - 5, Y - 1, dz + 2, 'candle[candles=2,lit=true]')
    k.set(60, Y + 3, dz, 'lantern[hanging=true]').set(66, Y + 3, dz, 'lantern[hanging=true]')
    for x in (x0 - 1, x1 + 1):
        k.fill(x, 1, dz - 5, x, 2, dz - 4, 'stripped_oak_wood').fill(x, 1, dz + 4, x, 2, dz + 5, 'stripped_oak_wood')
    # The racks: two hundred pegs and nothing on them but wood.
    k.fill(27, 0, 3, 42, 0, 6, 'oak_planks')
    for x in range(27, 43):
        for y in range(1, 9):
            post = (x - 27) % 5 == 0
            k.set(x, y, 3, 'spruce_planks').set(x, y, 4, 'stripped_spruce_log[axis=y]' if post else 'spruce_planks' if y % 2 == 0 else ('red_wool' if (x * y) % 37 == 5 else 'stripped_oak_log[axis=z]'))
            if post:
                k.set(x, y, 5, 'spruce_fence' if y > 1 else 'stripped_spruce_log[axis=y]')
        k.set(x, 9, 3, 'spruce_planks').set(x, 9, 4, 'spruce_planks').set(x, 9, 5, 'spruce_stairs[facing=north]').set(x, 8, 6, 'spruce_stairs[facing=north]')
    for x in (27, 32, 37, 42):
        k.fill(x, 1, 2, x, 9, 2, 'stripped_spruce_log[axis=y]').set(x, 1, 1, 'spruce_stairs[facing=south]').set(x, 10, 2, 'spruce_slab').set(x, 10, 3, 'spruce_slab')
    for x in range(28, 42):
        if (x - 27) % 5:
            k.set(x, 5, 2, 'spruce_stairs[facing=south,half=top]').set(x, 9, 2, 'spruce_stairs[facing=south,half=top]').set(x, 1, 2, 'spruce_stairs[facing=south]')
    k.fill(33, 1, 6, 33, 4, 6, 'air').ladder(34, 5, 1, 7, 'south')
    for x, z, wool in ((30, 10, None), (34, 11, None), (38, 9, None), (6, 40, None), (9, 43, 'yellow_wool'), (12, 47, None), (7, 46, None), (47, 31, None), (66, 30, None), (69, 33, 'red_wool'), (65, 34, None), (44, 60, None), (48, 58, None)):
        small_reel(k, x, 1, z, wool)
        if (x + z) % 3 == 0:
            small_reel(k, x, 5, z)
    # The cart with the last of the cloth on it.
    k.fill(12, 2, 52, 18, 2, 55, 'spruce_planks').fill(11, 2, 53, 11, 2, 54, 'spruce_fence')
    for x in (13, 17):
        for z in (51, 56):
            for i in range(-1, 2):
                for j in range(-1, 2):
                    if abs(i) + abs(j) < 2:
                        k.set(x + i, 2 + j, z, 'spruce_trapdoor[open=true,facing=%s]' % ('north' if z == 51 else 'south') if i or j else 'stripped_spruce_log[axis=z]')
    k.fill(13, 3, 53, 16, 3, 54, 'white_wool').fill(14, 4, 53, 16, 4, 54, 'light_gray_wool').set(13, 4, 53, 'brown_wool').set(17, 3, 54, 'barrel[facing=up]').set(17, 4, 54, 'lantern')
    # The gate: two bobbins and what is left of a zip between them.
    for x in (22, 34):
        k.disc(x, 1, 60, 2.4, 'iron_block').drum(x, 2, 9, 60, 1.4, STEEL, inside='iron_block').disc(x, 10, 60, 2.4, 'iron_block').disc(x, 5, 60, 1.9, THREAD).disc(x, 6, 60, 1.9, THREAD).set(x, 11, 60, 'lantern')
    with k.held():
        for x in range(24, 33):
            y = 10 - round(1.6 * math.sin(math.pi * (x - 22) / 12))
            k.set(x, y, 60, 'iron_chain[axis=x]')
            if x % 2 == 0:
                rag = ('red_wool', 'yellow_wool', 'light_blue_wool', 'white_wool', 'lime_wool')[(x - 24) // 2 % 5]
                k.fill(x, y - 2, 60, x, y - 1, 60, rag)
    unpit(k, 0, 0, 73, 65, FELT)
    return k.close()


# 3. The Thimble House

BALCONY = {'spruce_planks': 5, 'stripped_spruce_wood': 1}


def button(k, x, y, z, r, block, dark='gray_concrete', rim=True):
    """A button that lies flat, with four holes and a raised edge when there is room for one."""
    k.disc(x, y, z, r, block)
    e = max(1, round(r * 0.32))
    for i, j in ((-e, -e), (e, -e), (-e, e), (e, e)):
        k.set(x + i, y, z + j, dark)
    if rim:
        k.disc(x, y + 1, z, r, block, inner=r - 1.2)


def inked(text):
    """A line of letters as columns: for each the rows, from the top, that have ink in them."""
    out = []
    for ch in text:
        rows = LETTERS[ch].split() if ch != ' ' else ['']
        out += [[j for j, row in enumerate(rows) if row[n:n + 1] == '#'] for n in range(max(map(len, rows)) or 2)] + [[]]
    return out


class Thimble:
    """A thimble on its side. A point is t along it from the mouth, r from its axis and a round it, 0 being east and 90 the top."""
    M, T, CAP, SHELL = (31.0, 17.5, 46.0), (31.0, 11.0, 4.0), 9.5, 2.7

    def __init__(self):
        self.long = math.dist(self.M, self.T)
        self.n = tuple((self.T[i] - self.M[i]) / self.long for i in range(3))
        self.up = 0.0, -self.n[2], self.n[1]
        self.neck = self.long - self.CAP
        self.word = inked('A STITCH IN TIME')

    def outer(self, t):
        return 20.6 - 5.2 * t / self.neck

    def spot(self, x, y, z):
        dx, dy, dz = x - self.M[0], y - self.M[1], z - self.M[2]
        t, v = dy * self.n[1] + dz * self.n[2], dy * self.up[1] + dz * self.up[2]
        return t, math.hypot(dx, v), math.degrees(math.atan2(v, dx)) % 360

    def at(self, t, r, a):
        c, v = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        return self.M[0] + c, self.M[1] + self.n[1] * t + self.up[1] * v, self.M[2] + self.n[2] * t + self.up[2] * v

    def deep(self, x, y, z):
        """How far a point lies under the outer face; less than nothing outside."""
        t, r, _ = self.spot(x, y, z)
        if t < 0:
            return -1
        if t <= self.neck:
            return self.outer(t) - r
        e = math.hypot((t - self.neck) / self.CAP, r / self.outer(self.neck))
        return (1 - e) * 12.5

    def inside(self, x, y, z):
        return self.deep(x, y, z) >= self.SHELL

    def face(self, x, y, z, d):
        """What the metal looks like at a point d under its face, or None for a dimple."""
        t, r, a = self.spot(x, y, z)
        if t < 2.2 or 10.3 < t < 11.5:
            return 'gold_block' if d < 1.6 else 'iron_block'
        if t < 10.4:
            wide = 360 / math.tau / self.outer(t)
            i, j = int((90 + len(self.word) / 2 * wide - a) // wide), 8 - int(t)
            return 'gray_concrete' if d < 1.1 and 0 <= i < len(self.word) and j in self.word[i] else 'iron_block'
        if t <= self.neck:
            row = int((t - 11.5) / 5.4)
            along, ring = t - 11.5 - 5.4 * (row + 0.5), self.outer(t)
        else:
            q = math.degrees(math.asin(min(1.0, (t - self.neck) / self.CAP)))
            row = int(q / 22.5)
            along, ring = math.radians(q - 22.5 * (row + 0.5)) * 12.5, self.outer(self.neck) * math.cos(math.radians(22.5 * (row + 0.5)))
        n = max(1, round(math.tau * ring / 6.2))
        step = 360 / n
        off = ((a / step + row % 2 / 2) % 1 - 0.5) * step
        far = math.hypot(along, math.radians(off) * ring)
        return 'iron_block' if far > 1.9 or d > 2 else None if d < 1.0 else 'light_gray_concrete'


FLOORS = (6, 12, 18, 24)
FRONT, BACK_WALL = 37, 21
PAINT = ('mangrove', 'warped', 'bamboo', 'mangrove')


def thimble_house(c):
    k = Stopped(c.build('worn_thimble_house', (62, 54, 70), 'a thimble that fell off somebody\'s finger and lay down in the cloth. A family built its house in the open end, four floors one above the other like a doll\'s '
                        'house, and it is the only thing here that has not worn through'), grain=(2.4, 1.6))
    r, m = random.Random(9), Thimble()
    k.ground(GROUND, reach=lambda x, z: math.hypot((x - 31) / 30.5, (z - 36) / 35.0), edge=6)
    # The cloth has sunk under it and stands up in folds round it.
    for x in range(62):
        for z in range(2, 47):
            half = math.sqrt(max(0, m.outer(max(0, min(m.neck, 46 - z))) ** 2 - (17.5 - 0.155 * (46 - z)) ** 2)) if z > 9 else max(0.0, 9 - (9 - z) * 3)
            d = max(0.0, abs(x - 31) - half) + max(0, 9 - z) * 0.7
            a = math.atan2(z - 26, x - 31)
            h = 3.6 * math.exp(-d / 4.5) * (0.8 + 0.45 * math.cos(a * 15)) * min(1, (47 - z) / 7)
            for y in range(1, round(h) + 1):
                if not k.empty(x, 0, z):
                    k.set(x, y, z, FELT if y < round(h) else GROUND)
    # The thimble: a rolled rim of gold, a band with a line engraved on it, and dimples to the tip.
    for x in range(62):
        for y in range(0, 42):
            for z in range(0, 50):
                t, rr, _ = m.spot(x, y, z)
                if math.hypot(t, rr - 20.3) <= 1.75:
                    k.set(x, y, z, 'gold_block')
                    continue
                d = m.deep(x, y, z)
                if d < 0:
                    continue
                if d >= m.SHELL:
                    k.set(x, y, z, DECK if y == 0 and z <= FRONT + 5 else {'light_gray_concrete': 1} if y == 0 else 'air')
                else:
                    k.set(x, y, z, m.face(x, y, z, d) or ('air' if y else FELT))
    # Two threads over it with their ends pinned down, so that it does not roll.
    for t in (16.0, 29.5):
        R = m.outer(t) + 0.5
        pts = [m.at(t, R, a) for a in range(196, -17, -8)]
        zz = m.at(t, 0, 0)[2]
        limb(k, [(31 - R - 4, 0, zz + 1)] + pts + [(31 + R + 4, 0, zz + 1)], 0.85, 0.85, THREAD)
        for side, head in ((-1, 'red_concrete'), (1, 'light_blue_concrete')):
            pin(k, 31 + side * (R + 4.6), zz + 1.5, 6.5, head if t < 20 else 'yellow_concrete', (side * 1.6, 0), 1.5)
    return thimble_rooms(k, r, m)


def thimble_rooms(k, r, m):
    """The house in the mouth: floors, a front with balconies and the stairs that go to and fro over it."""
    wall = ({'bricks': 7, 'granite': 1}, {'white_wool': 6, 'calcite': 1}, {'light_blue_wool': 6, 'light_blue_terracotta': 1}, {'yellow_wool': 6, 'yellow_terracotta': 1})
    paint = ('green', 'red', 'blue', 'green')
    for x in range(8, 55):
        for y in FLOORS:
            f = FLOORS.index(y)
            for z in range(BACK_WALL, FRONT + 5):
                if m.inside(x, y, z) and (z <= FRONT or 19 <= x <= 43 or f == 3):
                    k.set(x, y, z, DECK if z < FRONT + 4 else PAINT[f] + '_planks')
                    if z == FRONT + 4 or z > FRONT and x in (19, 43) and f < 3:
                        k.set(x, y, z, PAINT[f] + '_planks').set(x, y + 1, z, PAINT[f] + '_fence')
        for y in range(1, 34):
            if m.inside(x, y, BACK_WALL):
                k.set(x, y, BACK_WALL, 'spruce_planks' if y not in FLOORS else 'stripped_spruce_log[axis=x]')
            if y < FLOORS[3] and y not in FLOORS and m.inside(x, y, FRONT):
                s = y // 6
                off = abs(x - 31)
                post = off % 6 == 3
                k.set(x, y, FRONT, 'stripped_birch_log[axis=y]' if post else wall[s] if y % 6 != 5 else 'stripped_birch_log[axis=x]')
                if post:
                    k.set(x, y, FRONT + 1, 'stripped_birch_log[axis=y]')
                elif y % 6 == 5:
                    k.set(x, y, FRONT + 1, 'birch_stairs[facing=north,half=top]')
    # Windows between the posts, two of them made from buttons.
    for s in range(4):
        y0 = s * 6
        for bay in (-12, -6, 0, 6, 12):
            x = 31 + bay
            if not all(m.inside(x + i, y0 + j, FRONT) for i in (-3, 3) for j in (1, 4)) and s < 3 and not (s == 0 and bay == 0):
                continue
            if s == 0 and bay == 0:
                k.fill(x - 1, 1, FRONT, x + 1, 3, FRONT, 'air').fill(x - 1, 4, FRONT, x + 1, 4, FRONT, 'stripped_birch_log[axis=x]')
            elif (s, bay) in ((1, -6), (2, 6), (3, -6)):
                k.fill(x - 1, y0 + 4, FRONT, x + 1, y0 + 4, FRONT, 'glass').door(x, y0 + 1, FRONT, 'south', 'birch_door').fill(x - 1, y0 + 3, FRONT, x + 1, y0 + 3, FRONT, 'stripped_birch_log[axis=x]')
            elif s and bay == 0:
                for i in range(-2, 3):
                    for j in range(5):
                        d = math.hypot(i, j - 2)
                        if d < 2.5:
                            k.set(x + i, y0 + 1 + j if y0 + 1 + j < y0 + 5 else y0 + 5, FRONT, ('red_concrete', 'light_blue_concrete', 'yellow_concrete')[s - 1] if d > 1.6 else 'glass')
            else:
                k.fill(x - 1, y0 + 2, FRONT, x + 1, y0 + 4, FRONT, 'air').fill(x - 1, y0 + 2, FRONT - 1, x + 1, y0 + 4, FRONT - 1, 'glass_pane')
                for i in (-2, 2):
                    k.fill(x + i, y0 + 2, FRONT + 1, x + i, y0 + 4, FRONT + 1, '%s_trapdoor[facing=south,open=true]' % {'red': 'mangrove', 'blue': 'warped', 'green': 'jungle'}[paint[s]])
                if (s + bay // 6) % 2:
                    k.fill(x - 1, y0 + 1, FRONT + 1, x + 1, y0 + 1, FRONT + 1, 'composter' if s == 0 else 'rooted_dirt').fill(x - 1, y0 + 2, FRONT + 1, x + 1, y0 + 2, FRONT + 1, 'air' if s == 0 else ('red_tulip', 'azure_bluet', 'dandelion', 'poppy')[s])
    # To and fro over the front, from the grass to the loft.
    for y, x, way in ((1, 31, 'east'), (7, 27, 'west'), (13, 35, 'east'), (19, 27, 'west')):
        k.flight(x, y, FRONT + 3 if way == 'east' else FRONT + 4, way, 6, 2, 'birch_stairs', under='birch_planks', head=4)
    # The loft: a half round of glass set back from a terrace.
    for x in range(12, 51):
        for y in range(25, 34):
            if m.inside(x, y, 33):
                a = math.degrees(math.atan2(y - 24.5, x - 31))
                spoke = min(abs(a - q) for q in (0, 36, 72, 108, 144, 180)) * math.hypot(x - 31, y - 24.5) / 57.3 < 0.62
                k.set(x, y, 33, 'stripped_birch_log[axis=y]' if spoke or not m.inside(x + (1 if x > 31 else -1), y + 1, 33) else 'glass')
    k.air(30, 25, 31, 32, 27, 33).fill(29, 25, 33, 29, 28, 33, 'stripped_birch_log[axis=y]').fill(33, 25, 33, 33, 28, 33, 'stripped_birch_log[axis=y]').fill(29, 28, 33, 33, 28, 33, 'stripped_birch_log[axis=x]')
    # A lamp under every balcony, beside each post.
    for f, y in enumerate(FLOORS):
        for x in (22, 28, 34, 40):
            if k.empty(x, y - 1, FRONT + 2) and not k.empty(x, y, FRONT + 2):
                k.set(x, y - 1, FRONT + 2, 'lantern[hanging=true]')
    return thimble_life(k, r, m)


def thimble_life(k, r, m):
    """What is in the rooms, the stove pipe, the room at the tip, the garden and the way up on to the rim."""
    # Every floor is two rooms with a door between them.
    for y in (7, 13, 19):
        for z in range(BACK_WALL + 1, FRONT):
            k.fill(31, y, z, 31, y + 4, z, 'stripped_birch_log[axis=y]' if z in (BACK_WALL + 1, 27, 30, FRONT - 1) else {'birch_planks': 4, 'white_terracotta': 1})
        k.air(31, y, 28, 31, y + 2, 29).fill(31, y + 3, 28, 31, y + 3, 29, 'stripped_birch_log[axis=z]')
        for x in (23, 39):
            k.set(x, y + 4, 28, 'lantern[hanging=true]')
    # First floor: the kitchen and the good room.
    k.set(21, 7, 36, 'smoker[facing=north,lit=true]').set(22, 7, 36, 'furnace[facing=north]').set(20, 7, 36, 'barrel[facing=up]')
    limb(k, [(21, 8, 36), (21, 11, 36), (21, 11, 43), (21, 27, 43), (20, 29, 45.5), (19, 30.5, 48.5), (19, 36, 49)], 0.55, 0.55, 'waxed_copper_block')
    k.disc(19, 37, 49, 1.5, 'waxed_cut_copper').set(19, 37, 49, 'campfire[lit=true]')
    for i, block in enumerate(('cauldron', 'birch_planks', 'birch_planks', 'crafting_table', 'barrel[facing=up]', 'barrel[facing=up]')):
        k.set(24 + i, 7, 22, block)
        if i in (1, 2, 4, 5):
            k.set(24 + i, 8, 22, ('flower_pot', 'candle[candles=2,lit=true]', None, 'decorated_pot', 'potted_red_tulip')[i - 1])
    k.fill(24, 10, 22, 29, 10, 22, 'birch_slab[type=top]').set(25, 11, 22, 'decorated_pot').set(27, 11, 22, 'flower_pot').set(28, 11, 22, 'decorated_pot')
    k.table(22, 7, 26, 4, 2, 'birch', ('candle[candles=3,lit=true]', 'cake'), chairs='birch_stairs')
    k.bench(37, 7, 22, 'south', 4, 'mangrove_stairs').shelves(32, 7, 27, 'east', 1, 1, 0).fill(32, 7, 23, 32, 9, 26, 'bookshelf').set(32, 7, 27, 'barrel[facing=east]').set(32, 8, 27, 'lantern')
    k.rug(35, 24, 41, 28, 7, 'red', 'white').set(38, 7, 26, 'stripped_birch_log[axis=y]').set(38, 8, 26, 'yellow_carpet').set(42, 7, 32, 'jukebox').set(42, 7, 34, 'decorated_pot')
    k.chair(36, 7, 35, 'north', 'mangrove_stairs').set(35, 7, 35, 'birch_planks').set(35, 8, 35, 'potted_dandelion')
    # Second floor: two big ones and three small ones asleep.
    k.bed(24, 13, 23, 'north', 'white').bed(25, 13, 23, 'north', 'white').set(23, 13, 22, 'birch_planks').set(23, 14, 22, 'candle[candles=1,lit=true]').set(26, 13, 22, 'birch_planks').set(26, 14, 22, 'potted_azure_bluet')
    k.fill(29, 13, 22, 30, 15, 22, 'barrel[facing=south]').rug(22, 26, 27, 30, 13, 'light_blue', 'white').set(19, 13, 32, 'birch_stairs[facing=west]').set(18, 13, 27, 'cauldron')
    for i, colour in enumerate(('red', 'yellow', 'lime')):
        k.bed(36 + i * 2, 13, 23, 'north', colour)
        if i < 2:
            k.set(37 + i * 2, 13, 22, 'birch_planks').set(37 + i * 2, 14, 22, 'candle[candles=1,lit=true]')
    k.set(42, 13, 29, 'red_wool').set(43, 13, 29, 'yellow_wool').set(42, 14, 29, 'light_blue_wool').rug(35, 26, 40, 29, 13, 'yellow', 'orange')
    # Third floor: the work room, and the lesson.
    k.set(24, 19, 22, 'loom[facing=south]').set(25, 19, 22, 'loom[facing=south]').fill(27, 19, 22, 29, 19, 22, 'barrel[facing=south]').fill(27, 20, 22, 28, 20, 22, 'red_wool').set(29, 20, 22, 'white_wool').set(28, 21, 22, 'yellow_wool')
    k.fill(22, 19, 26, 26, 19, 27, 'birch_slab[type=top]').fill(22, 20, 26, 23, 20, 27, 'light_blue_carpet').set(25, 20, 26, 'lantern').set(24, 19, 29, 'birch_stairs[facing=south]').set(26, 19, 32, 'crafting_table').set(27, 19, 33, 'anvil[facing=west]')
    k.fill(36, 20, 21, 40, 22, 21, 'black_concrete').set(37, 21, 21, 'white_concrete').set(39, 21, 21, 'white_concrete').set(38, 20, 21, 'white_concrete').fill(35, 19, 21, 41, 19, 21, 'stripped_birch_log[axis=x]')
    for i in range(3):
        for j in range(2):
            k.set(35 + i * 3, 19, 25 + j * 4, 'birch_slab[type=top]').set(36 + i * 3, 19, 25 + j * 4, 'birch_slab[type=top]').set(35 + i * 3, 19, 26 + j * 4, 'birch_stairs[facing=south]')
    k.set(42, 19, 23, 'bookshelf').set(42, 20, 23, 'candle[candles=2,lit=true]')
    # What stands along the metal, where it curves too much for a cupboard.
    def against(y, side, z, block, over=None):
        x = 31
        while m.inside(x + side, y, z) and m.inside(x + side, y + (1 if over else 0), z):
            x += side
        k.set(x, y, z, block)
        if over:
            k.set(x, y + 1, z, over)

    sides = {7: (('barrel[facing=up]', 'decorated_pot'), ('birch_planks', 'lantern'), ('hay_block', None), ('barrel[facing=up]', None), ('composter', None), ('bookshelf', 'potted_blue_orchid'), ('mangrove_stairs[facing=east]', None), ('mangrove_stairs[facing=east]', None),
                 ('bookshelf', 'candle[candles=3,lit=true]'), ('stripped_oak_log[axis=y]', 'decorated_pot')),
             13: (('barrel[facing=up]', 'white_wool'), ('birch_stairs[facing=west]', None), ('birch_planks', 'lantern'), ('birch_stairs[facing=west]', None), ('red_wool', None), ('bookshelf', 'lantern'), ('oak_planks', 'stripped_oak_log[axis=y]'), ('oak_planks', None), ('white_wool', 'red_carpet'), ('barrel[facing=up]', None)),
             19: (('stripped_oak_log[axis=y]', 'oak_planks'), ('oak_planks', 'stripped_oak_log[axis=y]'), ('barrel[facing=up]', 'lantern'), ('light_blue_wool', 'white_wool'), ('red_wool', None), ('bookshelf', None), ('bookshelf', 'lantern'), ('birch_planks', 'flower_pot'), ('birch_planks', 'decorated_pot'), ('bookshelf', None))}
    for y, things in sides.items():
        for i, (block, over) in enumerate(things):
            against(y, -1 if i < 5 else 1, 23 + i % 5 * 3 - (i % 5 > 2), block, over)
    k.rug(24, 32, 28, 34, 7, 'white', 'light_gray').set(35, 7, 24, 'mangrove_stairs[facing=west]').set(35, 7, 28, 'mangrove_stairs[facing=west]')
    # The children's tent, and the bell they were given to play with.
    for z in range(31, 35):
        k.set(37, 13, z, 'red_wool').set(38, 14, z, 'white_wool').set(39, 15, z, 'red_wool').set(40, 14, z, 'white_wool').set(41, 13, z, 'red_wool').air(38, 13, z, 40, 13, z).set(39, 14, z, 'air')
    k.set(39, 13, 33, 'lantern').set(35, 13, 32, 'bell[attachment=floor,facing=north]')
    # The loft.
    k.crates(25, 25, 23, 6).crates(35, 25, 23, 5).set(31, 25, 23, 'hay_block').set(30, 25, 23, 'hay_block').set(31, 26, 23, 'hay_block').set(31, 28, 27, 'lantern[hanging=true]')
    with k.held():
        for x in range(22, 28):
            k.set(x, 28, 38, 'iron_chain[axis=x]')
            if x in (22, 23, 25, 27):
                k.fill(x, 26, 38, x, 27, 38, ('white_wool', 'light_blue_wool', 'red_wool', 'white_wool')[(x - 22) // 2 % 4])
        k.fill(21, 25, 38, 21, 28, 38, 'birch_fence').fill(28, 25, 38, 28, 28, 38, 'birch_fence')
    # Under it all: the stores, and the way through to the tip.
    k.set(26, 1, 35, 'barrel[facing=up]').set(26, 1, 36, 'barrel[facing=up]').set(26, 2, 36, 'pumpkin').set(36, 1, 36, 'hay_block').set(36, 2, 36, 'hay_block').set(36, 1, 35, 'composter').set(26, 1, 25, 'barrel[facing=east]').set(26, 1, 26, 'barrel[facing=east]').set(36, 1, 26, 'melon').set(36, 1, 25, 'pumpkin').set(36, 1, 23, 'barrel[facing=west]').set(26, 1, 23, 'hay_block')
    for z in (24, 30):
        k.set(31, 5, z, 'lantern[hanging=true]')
    k.air(30, 1, BACK_WALL, 32, 3, BACK_WALL).fill(29, 1, BACK_WALL, 29, 4, BACK_WALL, 'stripped_spruce_log[axis=y]').fill(33, 1, BACK_WALL, 33, 4, BACK_WALL, 'stripped_spruce_log[axis=y]').fill(29, 4, BACK_WALL, 33, 4, BACK_WALL, 'stripped_spruce_log[axis=x]')
    k.note(35, 1, 43, 'Written Inside the Rim', 'We moved in when the ground went thin. It is cold in here and it rings when it rains.', 'Nothing gets through it. Nothing has worn it through. We stay in.\n\nIt was somebody\'s. One day they will want it back.', facing='south')
    return thimble_tip(k, r, m)


def thimble_tip(k, r, m):
    """The room at the tip, where the bells are, then the garden and the pin with the ladder."""
    for x in range(26, 37):
        for z in range(8, 20):
            if m.inside(x, 1, z):
                k.set(x, 0, z, 'white_wool' if 28 < x < 34 and 11 < z < 16 else 'pink_terracotta' if (x + z) % 4 or not (x % 2) else 'terracotta')
    near = lambda x, z, d: z > BACK_WALL - 1 - d or not (m.inside(x + d, 12, z) and m.inside(x - d, 12, z) and m.inside(x, 12, z - d))  # noqa: E731
    for x in range(14, 49):
        for z in range(5, BACK_WALL):
            if m.inside(x, 12, z) and near(x, z, 4):
                k.set(x, 12, z, BALCONY)
                if not near(x, z, 3):
                    k.set(x, 13, z, 'spruce_fence')
    k.air(34, 13, BACK_WALL, 35, 15, BACK_WALL).fill(33, 13, BACK_WALL, 33, 16, BACK_WALL, 'stripped_spruce_log[axis=y]').fill(36, 13, BACK_WALL, 36, 16, BACK_WALL, 'stripped_spruce_log[axis=y]').fill(33, 16, BACK_WALL, 36, 16, BACK_WALL, 'stripped_spruce_log[axis=x]')
    for x in (20, 25, 29, 33, 37, 42):
        for y in range(1, 32):
            if m.inside(x, y, BACK_WALL - 1) and k.empty(x, y, BACK_WALL - 1) and not k.empty(x, y, BACK_WALL):
                k.set(x, y, BACK_WALL - 1, 'stripped_spruce_log[axis=y]')
    for y in (6, 18, 24):
        for x in range(14, 49):
            if m.inside(x, y, BACK_WALL - 1) and k.empty(x, y, BACK_WALL - 1):
                k.set(x, y, BACK_WALL - 1, 'spruce_stairs[facing=south,half=top]')
    with k.held():
        # The dinner gong: a pin that hangs by its point.
        top = next(y for y in range(30, 10, -1) if m.inside(31, y, 14))
        k.fill(31, 19, 14, 31, top, 14, 'iron_chain[axis=y]')
        k.fill(31, 8, 14, 31, 18, 14, 'iron_block')
        k.ball(31, 6.6, 14, 2.3, 'red_concrete')
        for i, (x, z) in enumerate(((24, 15), (27, 10), (35, 10), (38, 15), (26, 18), (36, 18), (31, 9))):
            top = next((y for y in range(30, 10, -1) if m.inside(x, y, z)), 20)
            low = 17 + i % 3
            k.fill(x, low + 1, z, x, top, z, 'iron_chain[axis=y]').set(x, low, z, 'bell[attachment=ceiling,facing=%s]' % ('north' if i % 2 else 'east') if i % 3 != 2 else 'lantern[hanging=true]')
    k.loot(31, 13, 7, 'south', kind='chest')
    k.note(29, 13, 7, 'Rain Book', 'Light rain: like spoons.\nHeavy rain: like a church.\nHail: we go and stand outside.', 'The night the big hole opened there was no rain at all. It rang anyway, one time, very low.\nThe children thought it was dinner.', facing='south')
    # The garden: buttons to walk on, a patch of greens and a table that was on somebody's coat.
    for i, (x, z) in enumerate(((31, 51), (29, 57), (32, 62), (30, 67))):
        button(k, x, 0, z, 2.4, ('light_blue_concrete', 'yellow_concrete', 'red_concrete', 'white_concrete')[i], rim=False)
    for x in range(8, 25):
        for z in range(52, 65):
            edge = x in (8, 24) or z in (52, 64)
            if not k.empty(x, 0, z):
                k.set(x, 0, z, (THREAD if (x + z) % 4 < 2 else FELT) if edge else 'water' if z == 58 and 10 < x < 22 else 'farmland[moisture=7]' if z % 3 != 1 else 'moss_block')
                if not edge and z != 58 and z % 3 != 1:
                    k.set(x, 1, z, ('carrots[age=7]', 'beetroots[age=3]', 'potatoes[age=7]', 'wheat[age=6]')[(z - 52) // 3 % 4])
    for i, (x, z) in enumerate(((7, 51), (25, 51), (25, 65), (7, 65), (16, 66))):
        if not k.empty(x, 0, z):
            k.fill(x, 1, z, x, 2 + i % 2, z, 'iron_bars').set(x, 3 + i % 2, z, HEADS[i])
    k.disc(45, 1, 60, 1, 'stripped_oak_log[axis=y]')
    button(k, 45, 2, 60, 2.6, 'yellow_concrete', rim=False)
    for x, z in ((41, 60), (49, 60), (45, 56), (45, 64)):
        k.set(x, 1, z, 'stripped_oak_log[axis=y]').set(x, 2, z, 'red_carpet')
    k.set(45, 3, 60, 'lantern')
    # The pin with the ladder, from the terrace to the top of the rim.
    pin(k, 40, 49, 47, 'red_concrete', (0, 0), 2.6, thick=0.5)
    k.fill(39, 24, 42, 41, 24, 48, DECK).air(39, 25, 41, 41, 27, 48)
    for z in range(42, 49):
        k.set(38, 25, z, 'air').set(38, 24, z, 'mangrove_planks').set(42, 24, z, 'mangrove_planks').set(38, 25, z, 'mangrove_fence').set(42, 25, z, 'mangrove_fence')
    k.ladder(40, 48, 25, 40, 'north')
    for x in range(30, 43):
        for z in range(37, 49):
            if math.hypot(x - 36.5, z - 42.5) < 5.6 or 39 <= x <= 41 and 42 < z < 48:
                k.set(x, 40, z, DECK)
                if math.hypot(x - 36.5, z - 42.5) > 4.6 and not (39 <= x <= 41 and z > 44):
                    k.set(x, 40, z, 'mangrove_planks').set(x, 41, z, 'mangrove_fence')
    for x, z in ((33, 39), (39, 39), (33, 42), (40, 42), (36, 42)):
        y = 39
        while y > 30 and k.empty(x, y, z):
            k.set(x, y, z, 'stripped_birch_log[axis=y]')
            y -= 1
    k.set(39, 41, 47, 'mangrove_fence').set(41, 41, 47, 'mangrove_fence')
    k.bench(35, 41, 39, 'south', 3, 'spruce_stairs').set(34, 41, 40, 'barrel[facing=up]').set(34, 42, 40, 'lantern')
    k.loot(33, 41, 43, 'east', kind='barrel')
    unpit(k, 0, 0, 61, 69, FELT)
    return k.close()


# 5. The Cutting Floor

MX, MZ, HALF = 52, 50, 27
SHELLAC = {'polished_blackstone': 6, 'blackstone': 1}


def say(k, x, z, text, block, look='north', y=0, skip=1):
    """Letters laid flat in a floor for somebody who looks that way. x, z is the middle of the line at its near edge."""
    cols = []
    for ch in text:
        rows = LETTERS[ch].split() if ch != ' ' else ['']
        cols += [[row[n:n + 1] == '#' for row in rows] for n in range(max(map(len, rows)) or 2)] + [[]] * skip
    cols = cols[:-skip]
    for i, col in enumerate(cols):
        for j, ink in enumerate(col):
            if ink:
                a, b = i - len(cols) // 2, 4 - j
                dx, dz = {'north': (a, -b), 'south': (-a, b), 'east': (b, a), 'west': (-b, -a)}[look]
                k.set(x + dx, y, z + dz, block)
    return k


def sheet(dx, dz):
    """What is printed on the pattern at a place counted from its middle: a whole small world, the line to cut along and what is to be let go."""
    d, a = math.hypot(dx, dz), math.atan2(dz, dx)
    fold = 'cut_sandstone' if dx in (-13, 13) or dz in (-13, 13) else 'smooth_sandstone'
    if abs(d - 15.5) < 0.72:
        return 'red_concrete' if int(math.degrees(a) % 360 / 9) % 3 else fold
    coast = 21.5 + 1.8 * math.sin(3 * a + 0.6) + 1.2 * math.sin(7 * a)
    if d > coast + 0.6:
        return 'light_blue_terracotta' if (dx + 2 * (dz // 2)) % 6 < 2 and dz % 4 == 0 else fold
    if d > coast - 0.6:
        return 'brown_terracotta'
    stream = 3.2 * math.sin(dz * 0.24) + 4
    if abs(dx - stream) < 1.1:
        return 'light_blue_concrete' if d < 15 else 'light_blue_terracotta'
    if min(abs(dx + dz * 0.2 + 1), abs(dz - dx * 0.25 - 1)) < 0.75 and d > 2:
        return 'white_terracotta'
    if d < 9 and dx % 4 in (0, 1) and dz % 4 in (0, 1):
        return 'red_terracotta'
    wood = math.sin(dx * 0.5 + 1) * math.cos(dz * 0.43) + 0.4 * math.sin(dx * 0.21 - dz * 0.33)
    if d > 8 and wood > 0.55:
        return 'green_terracotta' if (dx + dz) % 2 else 'lime_terracotta'
    if d > 16.5 and (dx - dz) % 7 == 0:
        return 'pink_terracotta'
    return fold


def cutting_floor(c):
    k = Stopped(c.build('worn_cutting_floor', (104, 74, 104), 'the Seamstress\'s cutting table with a small world pinned out on it and the line to cut along drawn round its middle. Her shears stand open over the '
                        'road in, because somebody wedged a house between the blades, and the way down is inside the great spool'), grain=(2.6, 1.6))
    r = random.Random(29)
    k.ground(GROUND, reach=lambda x, z: (abs((x - 51.5) / 51.5) ** 3.2 + abs((z - 51.5) / 51.5) ** 3.2) ** (1 / 3.2), edge=6)
    # The table: long boards, a hem of thread and the pattern flat in the middle of it.
    for x in range(MX - HALF - 2, MX + HALF + 3):
        for z in range(MZ - HALF - 2, MZ + HALF + 3):
            dx, dz = x - MX, z - MZ
            far = max(abs(dx), abs(dz))
            if far > HALF:
                k.set(x, 0, z, 'dark_oak_planks' if far == HALF + 2 else THREAD if (x + z) % 5 < 3 else 'dark_oak_planks')
            elif abs(dx) <= 24.4 + 0.8 * math.sin(dz * 0.5) and abs(dz) <= 24.4 + 0.8 * math.sin(dx * 0.4 + 1):
                k.set(x, 0, z, sheet(dx, dz))
            else:
                k.set(x, 0, z, 'stripped_spruce_wood' if z % 6 == 0 else {'spruce_planks': 7, 'stripped_spruce_wood': 1})
    k.fill(MX - 21, 0, MZ + 16, MX + 21, 0, MZ + 22, 'smooth_sandstone')
    say(k, MX, MZ + 17, 'CUT HERE', 'red_concrete', 'south')
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for i in range(-2, 3):
            for j in (-1, 1):
                k.set(MX + sx * 20 + i, 0, MZ + sz * 20 + i * j, 'red_concrete')
    # The tape measure along two sides of it.
    for i in range(MX - HALF - 6, MX + HALF + 9):
        for w in range(4):
            n = i - (MX - HALF - 6)
            long = 4 if n % 10 == 0 else 2 if n % 2 == 0 else 1
            k.set(i, 0, MZ - HALF - 6 + w, 'black_concrete' if n % 2 == 0 and w < long else 'yellow_concrete')
            k.set(i, 0, MZ + HALF + 6 - w, 'black_concrete' if n % 2 == 0 and w < long else 'yellow_concrete')
    # The road in is a seam.
    for z in range(0, MZ - HALF - 6):
        for x in range(MX - 3, MX + 4):
            if not k.empty(x, 0, z):
                k.set(x, 0, z, {'white_wool': 4, 'light_gray_wool': 1, FELT: 1} if abs(x - MX) < 3 else THREAD)
    for side in (-1, 1):
        for i in range(2):
            stitch(k, (MX + side * 7, 1 + i * 6), (MX + side * 7, 5.6 + i * 6), 3.0, 0.95)
    shears(k)
    return cutting_things(k, r)


FOOT, PIVOT, SZ = 22.0, 38.0, 17


def shears(k):
    """Two blades that stand on their points, the screw they turn on and the two bows somebody's hand went through."""
    L = math.hypot(FOOT, PIVOT + 1)
    ux, uy = FOOT / L, (PIVOT + 1) / L
    for side in (-1, 1):
        px, zs = MX + side * FOOT, (SZ - 2, SZ - 1, SZ) if side < 0 else (SZ + 1, SZ + 2, SZ + 3)
        for x in range(MX - 26, MX + 27):
            for y in range(0, 73):
                dx, dy = x - px, y + 1
                s, w = -side * dx * ux + dy * uy, -side * dx * uy - dy * ux  # up the blade, and across it: more than nothing on the side of the cutting edge
                if 0 <= s <= L + 4:
                    back = 0.8 + 5.4 * min(1.0, s / (L - 8)) ** 0.75
                    if -back <= w <= 1.1:
                        k.set(x, y, zs[1], 'iron_block').set(x, y, zs[2] if side < 0 else zs[0], 'white_concrete' if w > 0.0 else 'iron_block')
                        if -back + 0.9 <= w <= 0.1:
                            k.set(x, y, zs[0] if side < 0 else zs[2], 'light_gray_concrete' if w < -back + 2.1 else 'iron_block')
                if s > L + 3:
                    e = (math.hypot((s - L - 21) / 9.0, (w + 0.4) / 7.4) - 1) * 8.0
                    bar = abs(w + 0.4) <= 2.3 and s < L + 12.5
                    for z in zs:
                        if bar or math.hypot(e, (z - zs[1]) * 1.05) <= 1.75:
                            k.set(x, y, z, SHELLAC)
    for x in range(MX - 5, MX + 6):
        for y in range(int(PIVOT) - 5, int(PIVOT) + 6):
            d = math.hypot(x - MX, y - PIVOT)
            if d <= 3.6:
                k.fill(x, y, SZ - 4, x, y, SZ + 5, 'gold_block')
                for z in (SZ - 4, SZ + 5):
                    k.set(x, y, z, 'air' if d > 2.7 else 'gray_concrete' if abs((x - MX) - (y - PIVOT) * 0.6) < 0.7 else 'gold_block')


def gap(y):
    """Half the way between the cutting edges at a height."""
    return FOOT * (1 - (y + 1) / (PIVOT + 1)) - 1.6


def cutting_things(k, r):
    """What stands round the table: the house in the shears, the spool, the bolt of meadow, the pincushion and the tin."""
    wedge(k, r)
    great_spool(k, r)
    bolt(k, r)
    cushion(k, r)
    tin(k, r)
    # Pins with a light in their heads, all round the edge.
    glow = ('orange_stained_glass', 'light_blue_stained_glass', 'yellow_stained_glass', 'red_stained_glass', 'lime_stained_glass')
    for i, (x, z) in enumerate(((22, 60), (22, 75), (30, 81), (74, 81), (82, 22), (22, 30), (82, 79))):
        h = 9 + i % 3 * 2
        k.fill(x, 0, z, x, h, z, 'iron_block').ball(x, h + 2, z, 1.8, glow[i % 5]).set(x, h + 2, z, 'sea_lantern').set(x, h + 1, z, 'sea_lantern')
    k.note(MX + 5, 1, MZ - HALF - 1, 'Pinned to the Pattern', 'Cut on the fold.\nAllow for shrinkage.\n\nThere is not enough cloth for the whole pattern. Cut the middle. Let the edges go.', facing='north')
    k.lair((MX, 1, MZ), (MX, 1, 89))
    unpit(k, 0, 0, 103, 103, FELT)
    return k.close()


def wedge(k, r):
    """The house somebody wedged between the blades, so that they can not close."""
    base = 12
    # A deck through both blades, on struts that lean out from them.
    for x in range(MX - 19, MX + 20):
        for z in range(SZ - 8, SZ + 9):
            if k.empty(x, base, z):
                rim = abs(x - MX) == 19 or z in (SZ - 8, SZ + 8)
                k.set(x, base, z, 'mangrove_planks' if rim else DECK)
                if rim and not (x < MX - 16 and z < SZ - 4):
                    k.set(x, base + 1, z, 'mangrove_fence')
    for side in (-1, 1):
        for z in (SZ - 6, SZ + 6):
            limb(k, [(MX + side * (gap(4) + 3), 3, z), (MX + side * 12, base - 0.6, z)], 0.55, 0.55, 'stripped_birch_wood', soft=True)
            k.fill(MX + side * round(gap(4) + 3), 0, z, MX + side * round(gap(4) + 3), 3, z, 'stripped_birch_log[axis=y]')
    k.flight(MX - 31, 1, SZ - 8, 'east', 12, 3, 'birch_stairs', under=None, rail='birch_fence', head=4)
    k.air(MX - 19, base + 1, SZ - 8, MX - 17, base + 3, SZ - 5)
    N, S = SZ - 5, SZ + 6
    top = 34
    for y in range(base + 1, top + 1):
        w = gap(y)
        for x in range(MX - 20, MX + 21):
            off = abs(x - MX)
            if off > w + 1.4:
                continue
            for z in range(N, S + 1):
                if off > w - 0.6:
                    if k.empty(x, y, z):
                        k.set(x, y, z, THREAD if y % 6 == 0 else {FELT: 6, 'light_gray_wool': 1})
                elif z in (N, S):
                    k.set(x, y, z, 'stripped_birch_log[axis=x]' if y % 6 == 0 else 'stripped_birch_log[axis=y]' if off % 4 == 2 else {'birch_planks': 5, 'white_wool': 2})
                elif y in (18, 24, 30):
                    k.set(x, y, z, DECK)
                elif not k.get(x, y, z) in ('iron_block', 'white_concrete', 'gold_block', 'light_gray_concrete'):
                    k.set(x, y, z, 'air' if y < 30 else FELT)
    # Windows, a big one like a button on both sides, and the doors.
    for z, out in ((N, 'north'), (S, 'south')):
        for x in (MX - 8, MX - 4, MX + 4, MX + 8):
            k.fill(x - 1, 14, z, x + 1, 16, z, 'glass_pane').fill(x - 1, 13, z + (-1 if z == N else 1), x + 1, 13, z + (-1 if z == N else 1), 'mangrove_trapdoor[facing=%s,open=false,half=top]' % out)
        for x in range(MX - 3, MX + 4):
            for y in range(19, 25):
                d = math.hypot(x - MX, y - 21.5)
                if d < 3.4:
                    k.set(x, y, z, 'red_concrete' if d > 2.3 else 'glass')
        for x in (MX - 7, MX + 7):
            k.fill(x, 20, z, x, 22, z, 'glass_pane')
        k.fill(MX - 2, 26, z, MX - 2, 27, z, 'glass_pane').fill(MX + 2, 26, z, MX + 2, 27, z, 'glass_pane')
        k.set(MX, 32, z, 'glass')
        k.door(MX, 13, z, out, 'birch_door')
    # Up inside, first one way and then the other.
    k.flight(MX - 1, 13, S - 1, 'west', 6, 2, 'birch_stairs', under=None, head=4)
    k.flight(MX - 4, 19, S - 4, 'east', 6, 2, 'birch_stairs', under=None, head=4)
    return wedge_life(k, N, S)


def wedge_life(k, N, S):
    """Its three floors, the ladder on the outside and the nest between the bows."""
    # First: they eat here.
    k.table(MX + 3, 13, N + 3, 4, 2, 'birch', ('candle[candles=3,lit=true]', 'flower_pot'), chairs='birch_stairs')
    k.set(MX - 9, 13, N + 1, 'smoker[facing=south,lit=true]').set(MX - 8, 13, N + 1, 'barrel[facing=up]').set(MX - 7, 13, N + 1, 'cauldron').set(MX - 6, 13, N + 1, 'crafting_table').set(MX - 10, 13, N + 1, 'barrel[facing=up]').set(MX - 10, 14, N + 1, 'decorated_pot')
    k.set(MX + 9, 13, S - 1, 'barrel[facing=up]').set(MX + 10, 13, S - 1, 'barrel[facing=up]').set(MX + 9, 14, S - 1, 'white_wool').set(MX + 8, 13, S - 1, 'red_wool').set(MX + 8, 14, S - 1, 'candle[candles=2,lit=true]')
    k.rug(MX - 5, N + 3, MX - 1, N + 6, 13, 'red', 'white')
    for x in (MX - 6, MX + 5):
        k.set(x, 17, SZ - 3, 'lantern[hanging=true]')
    k.stand(MX + 10, 13, N + 2, yaw=90, look='patchwork')
    # Second: they sleep here, feet to the blades.
    for x, colour in ((MX - 6, 'red'), (MX - 4, 'yellow'), (MX + 4, 'light_blue'), (MX + 6, 'white')):
        k.bed(x, 19, N + 2, 'north', colour)
    k.set(MX - 5, 19, N + 1, 'birch_planks').set(MX - 5, 20, N + 1, 'candle[candles=1,lit=true]').set(MX + 5, 19, N + 1, 'birch_planks').set(MX + 5, 20, N + 1, 'candle[candles=1,lit=true]').set(MX, 19, N + 1, 'barrel[facing=south]').set(MX, 23, SZ - 2, 'lantern[hanging=true]')
    # Third: the plan of it.
    k.set(MX - 3, 25, N + 1, 'cartography_table').set(MX - 2, 25, N + 1, 'birch_planks').set(MX - 2, 26, N + 1, 'white_carpet').set(MX - 1, 25, N + 1, 'birch_planks').set(MX + 2, 25, N + 1, 'barrel[facing=up]').set(MX + 3, 25, N + 1, 'bookshelf').set(MX, 29, SZ - 2, 'lantern[hanging=true]')
    k.note(MX - 1, 25, N + 3, 'The Wedge', 'We built it between the blades so that they can not close. It was Marta\'s idea. She measured twice.', 'At night you can feel them try.\n\nIf you go out, shut the door. If the house gets thinner, do not stay for your things.', facing='south')
    # Out on the south side a ladder goes up to where the bows start.
    k.fill(MX - 1, 24, S + 1, MX + 8, 24, S + 3, DECK).air(MX + 1, 25, S, MX + 2, 26, S)
    for x in range(MX - 1, MX + 9):
        for z in range(S + 1, S + 4):
            if x in (MX - 1, MX + 8) or z == S + 3:
                k.set(x, 24, z, 'mangrove_planks').set(x, 25, z, 'mangrove_fence')
    k.fill(MX + 7, 24, S + 1, MX + 7, 48, S + 1, 'stripped_birch_log[axis=y]').ladder(MX + 7, S + 2, 25, 46, 'south')
    for x in (MX, MX + 5):
        limb(k, [(x, 20, S + 1), (x, 23.5, S + 3)], 0.4, 0.4, 'stripped_birch_wood', soft=True)
    for x in range(MX - 8, MX + 10):
        for z in range(SZ - 5, S + 4):
            if k.empty(x, 46, z) and not (x == MX + 7 and z == S + 2):
                rim = x in (MX - 8, MX + 9) or z in (SZ - 5, S + 3)
                k.set(x, 46, z, 'mangrove_planks' if rim else DECK)
                if rim:
                    k.set(x, 47, z, 'mangrove_fence')
    for x in (MX - 7, MX + 8):
        for z in (SZ - 4, S + 2):
            limb(k, [(x, 45.4, z), (MX + (x - MX) * 0.3, 40, SZ + (z - SZ) * 0.5)], 0.45, 0.45, 'stripped_birch_wood', soft=True)
    k.loot(MX, 47, SZ - 3, 'south', kind='chest').set(MX - 2, 47, SZ - 3, 'barrel[facing=up]').set(MX - 2, 48, SZ - 3, 'lantern').set(MX + 2, 47, SZ - 3, 'barrel[facing=up]').set(MX + 2, 48, SZ - 3, 'lantern')


def great_spool(k, r):
    """The spool that stands over the way down, with a stair to the top of it."""
    x, z, H = MX, 90, 32
    reel(k, x, z, H, 12.2, 7.0, thick=3)
    for y in range(4, 16):
        k.disc(x, y, z, 9.4 - 0.25 * abs(y - 9), THREAD, inner=7.4)
    # Hollow, with a high door to the table.
    for y in range(1, 13):
        k.disc(x, y, z, 5.6, 'air')
    k.disc(x, 0, z, 6.2, 'dark_oak_planks').disc(x, 0, z, 6.2, THREAD, inner=5.0).disc(x, 13, z, 6.4, DECK)
    for y in range(1, 9):
        w = 3 if y < 6 else 2 if y < 8 else 1
        k.fill(x - w, y, z - 13, x + w, y, z - 4, 'air')
        for i in (-w - 1, w + 1):
            for zz in range(z - 12, z - 5):
                if not k.empty(x + i, y, zz):
                    k.set(x + i, y, zz, 'stripped_birch_log[axis=y]')
    k.fill(x - 3, 0, z - 13, x + 3, 0, z - 5, 'dark_oak_planks').fill(x - 1, 0, z - 13, x + 1, 0, z - 5, THREAD)
    for i in range(6):
        a = i * TAU / 6 + 0.52
        k.set(x + 4.9 * math.cos(a), 1, z + 4.9 * math.sin(a), 'stripped_birch_log[axis=y]').set(x + 4.9 * math.cos(a), 2, z + 4.9 * math.sin(a), 'lantern')
    k.set(x, 12, z, 'lantern[hanging=true]')


def bolt(k, r):
    """A bolt of meadow with its end on the table. The crew sleeps in the roll."""
    X, Y, R = 93, 10.4, 10.3
    print_ = lambda u, v: {(0, 0): 'yellow_wool', (1, 0): 'pink_wool', (-1, 0): 'pink_wool', (0, 1): 'pink_wool', (0, -1): 'pink_wool', (4, 4): 'white_wool'}.get(((u + 1) % 8 - 1, (v + 1) % 8 - 1))  # noqa: E731
    lawn = {'moss_block': 6, 'green_wool': 2, 'lime_wool': 1}
    for z in range(26, 75):
        end = min(z - 26, 74 - z)
        for x in range(X - 11, X + 12):
            for y in range(0, 22):
                d, a = math.hypot(x - X, y - Y), math.atan2(y - Y, x - X)
                if d > R - (0.8 if end == 0 else 0):
                    continue
                wound = (d - a / TAU * 2.6) % 2.6
                if d < 4.7:
                    k.set(x, y, z, DECK if y == 7 else 'air' if y > 7 else FELT)
                elif end < 2 and d < R - 1:
                    k.set(x, y, z, FELT if wound < 1.4 else 'moss_block')
                elif d > R - 1.2:
                    k.set(x, y, z, 'white_wool' if end == 1 else (THREAD if int(a * 10) % 3 else 'white_wool') if end == 2 else print_(z, round(a * R)) or lawn)
                else:
                    k.set(x, y, z, FELT if d > 5.7 else {FELT: 3, LINT: 1})
    for x in range(MX + HALF + 3, X):
        for z in range(28, 73):
            k.set(x, 0, z, 'white_wool' if z in (28, 72) else print_(z, x) or lawn)
            if x == 85 and k.empty(x, 1, z):
                k.set(x, 1, z, lawn)
    # A step up into it at either end, and beds along both sides.
    k.flight(X - 2, 1, 81, 'north', 7, 4, 'birch_stairs', under='birch_planks', rail='birch_fence', head=4)
    k.flight(X + 1, 1, 19, 'south', 7, 4, 'birch_stairs', under='birch_planks', rail='birch_fence', head=4)
    for z in (26, 74):
        k.air(X - 2, 8, z, X + 1, 10, z)
    for i, z in enumerate((29, 33, 37, 41, 45, 54, 58, 62, 66, 70)):
        for side in (-1, 1):
            colour = ('red', 'white', 'yellow', 'light_blue', 'lime', 'orange', 'white', 'pink')[(i * 2 + (side > 0) * 3) % 8]
            if (i, side) in ((3, 1), (7, -1)):
                k.set(X + side * 3, 8, z, 'barrel[facing=up]').set(X + side * 3, 8, z + 1, 'barrel[facing=up]').set(X + side * 3, 9, z, 'white_wool')
                continue
            k.bed(X + side * 3, 8, z, 'south', colour)
            if z + 2 < 74:
                k.set(X + side * 3, 8, z + 2, 'birch_planks').set(X + side * 3, 9, z + 2, 'candle[candles=1,lit=true]' if (i + side) % 3 else 'potted_poppy')
    for z in (31, 43, 57, 69):
        k.set(X, 15, z, 'lantern[hanging=true]')
    k.fill(X + 3, 8, 49, X + 3, 9, 52, 'bookshelf').loot(X - 3, 8, 50, 'east', kind='chest').set(X - 3, 8, 51, 'barrel[facing=up]').set(X - 3, 9, 51, 'lantern')
    # The ticket on it.
    for z in range(38, 63):
        for y in range(3, 19):
            rim = z in (38, 62) or y in (3, 18)
            k.set(82, y, z, 'birch_planks' if rim else 'white_concrete')
            if rim:
                k.set(81, y, z, 'birch_planks')
    for line, top in (('LAST', 16), ('ROLL', 9)):
        cols = inked(line)[:-1]
        for i, col in enumerate(cols):
            for j in col:
                k.set(82, top - j, 50 - len(cols) // 2 + i, 'black_concrete').set(81, top - j, 50 - len(cols) // 2 + i, 'black_concrete')
    for z in (41, 59):
        limb(k, [(82, 18, z), (86, 18.5, z), (93, 21.5, z)], 0.5, 0.5, THREAD)


def cushion(k, r):
    """A pincushion like a tomato. A mouse, or somebody with the same idea, went in at the side."""
    X, Z, R, Y, H = 12, 42, 11.8, 6.6, 9.2
    seam = lambda a: abs((math.degrees(a) + 22.5) % 45 - 22.5)  # noqa: E731
    for x in range(0, 25):
        for z in range(29, 56):
            a, far = math.atan2(z - Z, x - X), math.hypot(x - X, z - Z)
            for y in range(0, 18):
                e = math.hypot(far / (R * (1 - 0.13 * math.exp(-(seam(a) / 6) ** 2))), (y - Y + 1.4 * math.exp(-(far / 3.5) ** 2)) / H)
                if e > 1:
                    continue
                if e < 0.76:
                    k.set(x, y, z, {'smooth_sandstone': 3, 'packed_mud': 1, 'birch_planks': 1} if y < 1 + 0.9 * math.sin(x * 0.7) * math.cos(z * 0.6) else 'air')
                else:
                    k.set(x, y, z, 'green_terracotta' if seam(a) * far / 57 < 0.75 and e > 0.86 else {'red_wool': 7, 'red_concrete': 1} if e > 0.88 else {'smooth_sandstone': 2, 'birch_planks': 1})
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        limb(k, [(X, 15.2, Z), (X + 3.5 * math.cos(a), 16.2, Z + 3.5 * math.sin(a)), (X + 7 * math.cos(a), 14.4, Z + 7 * math.sin(a))], 1.0, 0.5, {'green_wool': 5, 'moss_block': 1})
    for deg, far, h, lean, head, size in ((10, 6, 21, 2, 'yellow_concrete', 2.0), (70, 7, 17, 4, 'light_blue_concrete', 1.8), (125, 6, 23, 3, 'white_concrete', 2.2), (180, 7, 18, 4, 'lime_concrete', 1.8), (235, 6, 25, 2, 'orange_concrete', 2.2),
                                          (300, 7, 19, 4, 'light_blue_concrete', 1.9), (330, 2, 28, 0.5, 'white_concrete', 2.3)):
        q = math.radians(deg)
        pin(k, X + far * math.cos(q), Z + far * math.sin(q), h, head, (lean * math.cos(q), lean * math.sin(q)), size, y=7, thick=0.75)
    # The way in, gnawed, and what is inside.
    for x in range(X + 6, X + 13):
        for z in range(Z - 2, Z + 3):
            for y in range(1, 5):
                if math.hypot(z - Z, y - 1.6) < 2.5 + 0.4 * math.sin(x * 2 + z):
                    k.set(x, y, z, 'air')
        k.fill(x, 0, Z - 1, x, 0, Z + 1, {'smooth_sandstone': 2, 'birch_planks': 1})
    k.bed(6, 1, 39, 'north', 'white').bed(6, 1, 46, 'south', 'brown').set(7, 1, 37, 'barrel[facing=up]').set(7, 2, 37, 'lantern').set(5, 1, 42, 'birch_planks').set(5, 2, 42, 'candle[candles=3,lit=true]').set(14, 1, 49, 'hay_block').set(13, 1, 49, 'barrel[facing=up]')
    k.loot(10, 1, 49, 'north', kind='barrel')
    k.note(9, 1, 36, 'Not the Middle', 'Do not sleep in the middle. She puts the pins back in the evening.\nShe never looks where.', 'It is warm in here and it smells of sawdust. We have had worse.\nIf she picks it up, hold on to a seam.', facing='south')


def tin(k, r):
    """A tin of buttons with the lid beside it, and a pile of folded places on the other side."""
    X, Z = 13, 83
    k.drum(X, 1, 7, Z, 11.2, {'cyan_terracotta': 6, 'light_blue_terracotta': 1}, inside='gray_concrete').disc(X, 8, Z, 11.4, 'gold_block', inner=10.2).disc(X, 1, Z, 11.6, 'gold_block', inner=10.2)
    for y in (4, 5):
        for a in range(0, 360, 3):
            q = math.radians(a)
            if a // 9 % 2 == (y == 5):
                k.set(X + 11 * math.cos(q), y, Z + 11 * math.sin(q), 'white_concrete')
    colours = ('red_concrete', 'yellow_concrete', 'light_blue_concrete', 'white_concrete', 'lime_concrete', 'orange_concrete', 'blue_concrete', 'pink_concrete')
    for y, reach, n in ((7, 7.4, 26), (8, 6.6, 18), (9, 4.6, 8), (10, 2.4, 3)):
        for i in range(n):
            a, d = r.uniform(0, TAU), reach * math.sqrt(r.random())
            size = r.choice((1.6, 2.4, 2.4, 3.2))
            if d + size < 10:
                button(k, round(X + d * math.cos(a)), y, round(Z + d * math.sin(a)), size, r.choice(colours), rim=False)
    # Some of them are on the floor, and make a stair up to the rest.
    for i, (x, z, y) in enumerate(((27, 93, 1), (25, 90, 2), (24, 87, 3), (25, 84, 4), (25, 81, 5), (24, 78, 6), (22, 76, 7))):
        k.disc(x, 0, z, 2.4, FELT)
        for h in range(1, y + 1):
            button(k, x, h, z, 2.4, colours[(i * 3 + h) % 8], rim=False)
    for i in range(-4, 5):
        for j in range(-4, 5):
            if math.hypot(i, j) <= 4.3:
                hole = abs(i) == 1 and abs(j) == 1
                k.set(X + i, 4.3 + j * 0.93, 69.3 + j * 0.36, 'gray_concrete' if hole else 'orange_concrete')
    k.disc(36, 0, 95, 7.6, 'cyan_terracotta').disc(36, 1, 95, 7.6, 'gold_block', inner=6.4).disc(36, 1, 95, 6.4, 'water')
    # Folded: a lawn, a beach, a field under snow and somebody's wall.
    for i in range(6):
        x0, z0 = 82 + i + r.randint(0, 1), 85 + r.randint(0, 1)
        x1, z1 = 100 - r.randint(0, 1), 98 - r.randint(0, 1)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (x == x1 and z in (z0, z1)):
                    k.set(x, 2 * i + 1, z, PLACES[i]).set(x, 2 * i + 2, z, FELT if x == x1 else PLACES[i])
        for z in range(z0, z1 + 1, 3):
            k.set(x0, 2 * i + 2, z, THREAD)
        k.fill(x0 - 1, 2 * i + 1, 90, x0 - 1, 2 * i + 1, 92, 'birch_slab')
    k.fill(76, 1, 92, 80, 1, 97, 'light_blue_concrete').fill(77, 2, 93, 80, 2, 96, 'light_blue_concrete')


# 4. The Worn Patch

WET = {'obsidian': 3, 'smooth_basalt': 4, 'polished_basalt': 1}


def worn_patch(c):
    """The one hole that closed by itself. The ground went up in a crown the way milk does when something falls in it, and set like that."""
    k = Stopped(c.build('worn_patch', (58, 46, 58), 'the one hole that closed over by itself. The ground went up round it like milk round a drop, stood there and turned to dark glass, and it still keeps a pale '
                        'cold light. Through its floor you see the lamps of whatever is on the other side'), grain=(2.2, 1.4))
    C, r = 28.5, random.Random(1406)
    polar = lambda deg, far: (C + far * math.cos(math.radians(deg)), C + far * math.sin(math.radians(deg)))  # noqa: E731
    gate = lambda a: min(abs((a - g + 180) % 360 - 180) for g in (135, 315))  # noqa: E731
    k.ground(GROUND, reach=lambda x, z: math.hypot(x - C, z - C) / 28.5, edge=6)
    # The land rises to the lip, burnt nearer to it, and two trodden ways go up through the gaps.
    for x in range(58):
        for z in range(58):
            d, a = math.hypot(x - C, z - C), math.degrees(math.atan2(z - C, x - C)) % 360
            if d < 13.2:
                town = (x // 5 + z // 5) % 3
                street = x % 5 == 0 or z % 5 == 0
                k.set(x, 0, z, ('sea_lantern' if x % 10 == 0 and z % 10 == 5 else 'gray_concrete') if street else 'black_concrete')
                k.set(x, 1, z, 'air' if street else ('shroomlight' if (x * 7 + z * 3) % 11 == 0 else ('red_terracotta', 'brown_terracotta', 'gray_terracotta')[town]) if (x % 5 != 4 or town) else 'air')
                wave = math.cos(d * 1.45)
                k.set(x, 2, z, 'tinted_glass' if wave > 0.8 else 'gray_stained_glass' if wave > 0.45 else 'light_blue_stained_glass' if wave > -0.4 else 'glass').air(x, 3, z, x, 8, z)
                continue
            if k.empty(x, 0, z):
                continue
            way = gate(a) * d / 57.3
            h = 5.2 - abs(d - 15.6) * (0.5 if d > 15.6 else 1.4) + 0.5 * math.sin(a * 0.21)
            if way < 3.2:
                h = min(h, 2.45, (27.5 - d) * 0.27)
            for y in range(1, round(h) + 1):
                k.set(x, y, z, {'coarse_dirt': 4, 'rooted_dirt': 2, FELT: 2} if way < 2.4 else WET if d < 18 + r.random() * 2.5 else {'coarse_dirt': 2, FELT: 5, LINT: 1})
            if way < 2.4 and h < 0.5:
                k.set(x, 0, z, {'coarse_dirt': 4, 'rooted_dirt': 2, FELT: 2})
    # The crown: a thin wall that leans out, higher where a finger leaves it.
    N = 14
    skin = lambda y: 'obsidian' if y < 6 else 'tinted_glass' if y < 11 else 'gray_stained_glass' if y < 13.5 else 'light_gray_stained_glass'  # noqa: E731
    for y in range(3, 18):
        far = 15.6 + 4.6 * (max(0, y - 4) / 10) ** 1.7
        for x in range(58):
            for z in range(58):
                d, a = math.hypot(x - C, z - C), math.degrees(math.atan2(z - C, x - C)) % 360
                if abs(d - far) > 0.95 or gate(a) * d / 57.3 < 3.3 + (y - 3) * 0.12:
                    continue
                if y <= 9.5 + 5.5 * abs(math.cos(math.radians(a - 135) * N / 2 + math.pi / 2)) ** 3 + 0.8 * math.sin(a * 0.11):
                    k.set(x, y, z, skin(y + r.uniform(-0.8, 0.8)))
    for i in range(N):
        deg = 135 + (i + 0.5) * 360 / N
        out, high, size = r.uniform(4.6, 6.6), r.uniform(17.5, 22.5), r.uniform(1.5, 2.2)
        a0, a1, a2 = polar(deg, 19.4), polar(deg + r.uniform(-2, 2), 19.4 + out * 0.62), polar(deg + r.uniform(-3, 3), 19.4 + out)
        limb(k, spline([(a0[0], 12.5, a0[1]), (a1[0], high - 2.6, a1[1]), (a2[0], high, a2[1])], 14), 1.3, 0.75, 'light_gray_stained_glass')
        k.ball(a2[0], high + 0.6, a2[1], size, 'light_blue_stained_glass').set(a2[0], high + 0.6, a2[1], 'sea_lantern')
    return patch_jet(k, r, C, polar, skin)


def patch_jet(k, r, C, polar, skin):
    """The middle came up last and highest. The crew put steps round it and found something in the drop at the top."""
    core = Lean((C - 0.5, C - 0.5), 0, 0)
    X = Z = int(C - 0.5)
    for y in range(1, 26):
        k.disc(X, y, Z, 3.3 - (y - 2) * 0.35 if y < 5 else 2.3 - 0.03 * y, skin(y * 0.62))
    limb(k, [(X, 5, Z), (X, 24, Z)], 0.4, 0.4, 'sea_lantern')
    k.ball(X, 29, Z, 5.0, 'light_blue_stained_glass', hollow=False)
    for x in range(X - 5, X + 6):
        for y in range(24, 35):
            for z in range(Z - 5, Z + 6):
                d = math.dist((x, y, z), (X, 29, Z))
                if d < 5.2:
                    k.set(x, y, z, 'tinted_glass' if y < 26 else 'gray_stained_glass' if y == 26 else 'air' if d < 4.1 else 'light_blue_stained_glass' if (x + y + z) % 7 else 'light_gray_stained_glass')
    round_the(k, core, 2.5, 4.7, 3, 26, 'dark_oak_slab', 8, turn=0.375, rail='dark_oak_fence')
    with k.held():
        k.ball(X, 38, Z, 1.9, 'light_blue_stained_glass').set(X, 38, Z, 'sea_lantern').ball(X, 43, Z, 1.1, 'light_blue_stained_glass')
    k.loot(X, 27, Z - 2, 'south', kind='chest').set(X + 2, 27, Z - 2, 'soul_lantern')
    # What the ground had on it when it went up.
    for deg, y, far, block in ((20, 8, 16.4, 'barrel[facing=up]'), (24, 11, 18.0, 'barrel[facing=east]'), (62, 7, 16.0, 'crafting_table'), (170, 9, 16.8, 'barrel[facing=south]'), (205, 7, 16.0, 'lantern'), (212, 12, 19.0, 'birch_stairs[facing=west,half=top]'), (260, 10, 17.4, 'loom[facing=south]'), (285, 8, 16.4, 'birch_planks')):
        x, z = polar(deg, far)
        k.set(x, y, z, block if block != 'lantern' else 'shroomlight')
    a, b = polar(100, 14.6), polar(103, 20.5)
    limb(k, [(a[0], 6, a[1]), (b[0], 15.5, b[1])], 0.5, 0.5, 'stripped_spruce_wood')
    k.set(b[0], 16.5, b[1], 'shroomlight').set(b[0], 17.5, b[1], 'spruce_slab')
    a, b = polar(238, 15.0), polar(236, 19.0)
    limb(k, [(a[0], 6.5, a[1]), (b[0], 10.5, b[1])], 1.0, 1.0, 'birch_planks')
    for t in (0.15, 0.85):
        for side in (-1, 1):
            x, z = a[0] + (b[0] - a[0]) * t + side * 1.6, a[1] + (b[1] - a[1]) * t - side * 0.9
            k.set(x, 6.5 + 4 * t, z, 'stripped_spruce_log[axis=x]')
    # Drops that flew off and four long shards.
    for deg, far, size in ((8, 24, 1.8), (48, 25, 2.3), (92, 24.5, 1.4), (178, 25, 2.2), (226, 25.5, 1.5), (268, 24, 2.0), (350, 26, 1.2)):
        x, z = polar(deg, far)
        k.ball(x, size * 0.55, z, size, 'tinted_glass').set(x, max(1, round(size * 0.55)), z, 'sea_lantern')
    for deg in (30, 110, 200, 290):
        x, z = polar(deg, 22.5)
        x2, z2 = polar(deg + 4, 25.2)
        limb(k, [(x, 0, z), (x2, 7.5, z2)], 0.95, 0.4, 'tinted_glass')
    for deg in (120, 150, 300, 330, 75, 255):
        x, z = polar(deg, 14.2 if deg in (75, 255) else 15.6)
        y = 9
        while y > 1 and k.empty(x, y - 1, z):
            y -= 1
        k.set(x, y, z, 'soul_lantern')
    x, z = polar(143, 21.5)
    y = 5
    while y > 1 and k.empty(x, y - 1, z):
        y -= 1
    k.note(round(x), y, round(z), 'The One We Did Not Sew', 'This one closed by itself. We had the thread out and everything.\nThe ground went up like soup, stood there and never came down.', 'You can see their lamps through the floor. They can see ours.\n\nPlease do not jump on it.', facing='south')
    unpit(k, 0, 0, 57, 57, FELT)
    return k.close()


def draw(c):
    repair_tent(c)
    spool_yard(c)
    thimble_house(c)
    worn_patch(c)
    cutting_floor(c)
