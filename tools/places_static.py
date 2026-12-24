"""The places of Static (D8), the last thing on this channel to answer. The land is a picture that will not hold, so everything somebody built on it came through the same
way: as big as it looked, torn along its lines and with a pale copy standing a little too far over.

The Relay Mast is a tower that was torn into slices, with its ghost beside it. The door at the top leads from the one into the other.
The Listening Hut is a pair of headphones as big as a chapel. The one who listens sits in one cup, the voice sits in the other and the way between them goes over the band.
The Studio is a microphone as high as a church that leans over one small chair. The sign says it is live and the switch says it is not.
The Kite is the first aerial. The wind stopped, it stayed up and its tail is the way to it.
The Transmitter Floor is the inside of the transmitter: valves as high as towers round a tuning dial, with the tuning itself tied down under the deck.
"""

import math

import numpy as np

import sculpt as s
from places_forms import letters, pixels, winding
from places_local import helix
from places_rustsea import Drift, grit
from places_surface import sweep

TAU = math.tau
SNOW, ROCK, SCAN = 'cc:static_snow', 'cc:raster_rock', 'cc:scan_block'
SEVEN = ('white', 'yellow', 'cyan', 'lime', 'magenta', 'red', 'blue')
WALL = {'white_concrete': 4, 'light_gray_concrete': 1, 'cc:static_snow': 2}
LINE = {'light_gray_concrete': 5, 'smooth_stone': 2}
GREY = {'gray_concrete': 6, 'cc:raster_rock': 1}
FLOOR = {'gray_concrete': 5, 'polished_deepslate': 2}
BLACK = 'black_concrete'
PALE = {'white_stained_glass': 5, 'light_gray_stained_glass': 2}
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
LIT = 'redstone_lamp[lit=true]'
RAIL = 'iron_bars'


class Raster(Drift):
    """A drawing in the grain. Whatever is laid while loose is on may hang on nothing, for a picture needs no ground."""

    def __init__(self, build, level=0, grain=(2.6, 2.0)):
        self.loose, self.adrift = False, set()
        super().__init__(build, level, grain)
        self.thrift = True

    def set(self, x, y, z, block):
        if self.loose:
            self.adrift.add((round(x), round(y), round(z)))
        return super().set(x, y, z, block)

    def earth(self, x, y, z):
        return SNOW if y > self.level - 3 or (y + (x >> 3)) % 7 == 0 else ROCK

    def dune(self, cx, cz, rx, rz, h, turn=0.0, ripple=0.2, paint=None):
        return super().dune(cx, cz, rx, rz, h, turn, ripple, paint or SNOW)

    def settle(self, root=6, block=ROCK):
        """The end of a drawing: crumbs go unless they were let loose, the ground closes over what lies in it and what stands on the land gets a footing."""
        grid = self.b.grid
        seen = {p for p, r in grid.items() if r != 'air' and (p[1] <= self.level or p in self.adrift)}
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
        crumbs = [p for p, r in grid.items() if r != 'air' and p not in seen]
        if len(crumbs) > 20:
            print('  %s: %d blocks hung on nothing and are gone, one of them at %s' % (self.b.name, len(crumbs), crumbs[0]))
        for p in crumbs:
            grid[p] = 'air'
        low = {}
        for (x, y, z), r in grid.items():
            if r != 'air' and (x, y, z) not in self.adrift:
                low[x, z] = min(y, low.get((x, z), 999))
        for (x, z), y0 in low.items():
            if y0 <= self.level + 2:
                for y in range(max(0, min(y0, self.level - root)), self.level + 1 if y0 <= self.level else y0):
                    if (x, y, z) not in grid:
                        super().set(x, y, z, self.earth(x, y, z))
        low = {}
        for (x, y, z), r in grid.items():
            if r != 'air':
                low[x, z] = min(y, low.get((x, z), 999))
        for p in [p for p, r in grid.items() if r == 'air' and p[1] > low.get((p[0], p[2]), 999)]:
            del grid[p]
        self.core(block)
        return self.done()

    def yard(self, cx, cz, r, wave=2.2, paint=None, seed=0.0):
        """Trodden ground with a ragged edge."""
        for x in range(max(0, int(cx - r - wave) - 1), min(self.size[0], int(cx + r + wave) + 2)):
            for z in range(max(0, int(cz - r - wave) - 1), min(self.size[2], int(cz + r + wave) + 2)):
                a = math.atan2(z - cz, x - cx)
                if math.hypot(x - cx, z - cz) < r + wave * (0.6 * math.sin(3 * a + seed) + 0.4 * math.sin(7 * a + 2 * seed)) and (x, self.level, z) not in self.b.grid:
                    self.set(x, self.level, z, paint(x, self.level, z) if callable(paint) else paint or {SNOW: 9, 'light_gray_concrete_powder': 1})
        return self


def slip(P, shift):
    """The same space with every row pushed sideways. shift(y) says by how much."""
    y0 = int(P[1][0, 0, 0])
    push = np.array([shift(y0 + i) for i in range(P[1].shape[1])], dtype=np.float32).reshape(1, -1, 1)
    return [P[0] - push, P[1], P[2]]


def echo(k, P, d, dx, rows, paint=None, skin=1.0, keep=None):
    """The ghost of a shape: its skin a little too far over, on the rows that came through. It hangs on nothing."""
    k.loose = True
    x0, y0, z0 = int(P[0][0, 0, 0]), int(P[1][0, 0, 0]), int(P[2][0, 0, 0])
    for a, b, c in np.argwhere((d <= 0) & (d > -skin)):
        x, y, z = int(a) + x0 + dx, int(b) + y0, int(c) + z0
        if rows(y) and k.empty(x, y, z) and (keep is None or keep(x, y, z)):
            k.set(x, y, z, paint or PALE)
    k.loose = False


def fringe(k, rows, x0, x1, z0, z1, plain=('white_concrete', 'light_gray_concrete', 'static_snow', 'smooth_stone', 'gray_concrete', 'raster_rock')):
    """The colours that run out of a bad picture: the first block of a row goes cyan and the last one magenta."""
    for y in rows:
        for z in range(z0, z1 + 1):
            row = [x for x in range(x0, x1 + 1) if not k.empty(x, y, z)]
            if len(row) > 2:
                for x, tint in ((row[0], 'cyan_concrete'), (row[-1], 'magenta_concrete')):
                    if k.get(x, y, z) in plain:
                        k.set(x, y, z, tint)


def snowy(x, y, z):
    """What an empty channel shows."""
    v = (x * 73856093 ^ y * 19349663 ^ z * 83492791) & 0xffff
    return ('white_concrete', 'light_gray_concrete', 'gray_concrete', 'black_concrete', 'cc:static_snow', 'white_concrete', 'light_gray_concrete')[v % 7]


def free(k, x, y, z, block):
    """Sets a block where nothing stands yet and something is under it."""
    if k.empty(x, y, z) and not k.empty(x, y - 1, z):
        k.set(x, y, z, block)
    return k


# the Relay Mast

SLICES = ((0, 9, 0), (10, 17, 3), (18, 26, -2), (27, 33, 2), (34, 56, -1), (57, 76, -7), (77, 81, -9), (82, 86, -6), (87, 91, -8), (92, 120, -7))
OVER = 27  # how far the ghost stands beside it


def torn(h):
    """How far the picture slipped at a height over the ground."""
    for a, b, d in SLICES:
        if a <= h <= b:
            return d
    return 0


GLITCH = {7: 1, 15: -1, 24: 2, 32: -1, 42: 1, 47: -2, 61: 2, 66: -1, 73: 1}


def relay_mast(c):
    k = Raster(c.build('static_relay_mast', (67, 110, 45), 'the relay that passed the last broadcast on to the next relay and went on passing it after the next relay was gone. The tower came through '
                       'torn into slices, with a ghost of itself beside it, and the ghost is who has been answering'), 6)
    X, Z, S = 24, 22, 6
    f = S + 1
    P = s.space(0, S, 0, 40, 109, 44)
    Q = slip(P, lambda y: torn(y - S) + GLITCH.get(y - S, 0))
    x, y, z = Q
    h = y - S
    r = np.interp(h, (0, 2, 5, 10, 44), (10.6, 9.6, 8.5, 7.8, 7.3))
    off = np.hypot(x - X, z - Z)
    shaft = s.both(off - r, h - 50, -h)
    globe = s.ball(Q, (X, S + 57, Z), 13.2)
    collar = s.both(off - np.interp(h, (38, 45), (7.3, 10.0)), 38 - h, h - 46)
    cap = s.join(s.both(off - 5.4, np.abs(h - 70) - 0.4), s.both(off - 1.5, 57 - h, h - 81), s.both(off - 1.2, 81 - h, h - 91), s.both(off - 0.6, 91 - h, h - 100))
    body = s.join(shaft, globe, collar, cap)

    def paint(a, b, d):
        v = b - S
        u, w = a - X - torn(v) - GLITCH.get(v, 0), d - Z
        if v >= 71:
            return 'red_concrete' if (v // 5) % 2 else 'white_concrete'
        if 44 <= v:
            stripe = SEVEN[int((math.atan2(w, u) / TAU % 1.0) * 14) % 7]
            edge = (math.atan2(w, u) / TAU * 14) % 1.0
            if 60 <= v <= 66:
                return 'light_gray_concrete' if edge < 0.16 and math.hypot(u, w) > 8 else '%s_stained_glass' % stripe
            return '%s_concrete' % stripe
        if v % 3 == 0:
            return 'light_gray_concrete'
        return SNOW if grit(a, b, d, 4.0, 2) > 0.55 - 0.02 * max(0, 8 - v) else 'white_concrete'
    s.put(k, P, body, paint, skin=1.7)
    s.put(k, P, s.both(cap, off - 1.5), paint)
    s.put(k, P, s.both(cap, np.abs(h - 70) - 0.4), GREY)
    return relay_rest(k, P, Q, body, X, Z, S, f)


def relay_rest(k, P, Q, body, X, Z, S, f):
    x, y, z = P
    # The plates between the slices. Each is as wide as what stands on it and what it stands on.
    edges = [(b, SLICES[i][2], SLICES[i + 1][2]) for i, (a, b, d) in enumerate(SLICES[:5])]
    for i, (top, one, two) in enumerate(edges):
        v = top + 1
        r1, r2 = (7.7, 7.6) if i < 4 else (13.2, 13.2)
        if i == 0:
            r1 = 7.9
        d = s.join(np.hypot(x - X - one, z - Z) - r1, np.hypot(x - X - two, z - Z) - r2)
        s.put(k, P, s.both(d, np.abs(y - S - v) - 0.4), lambda a, b, e: FLOOR)
        s.put(k, P, s.both(d, -d - 1.0, np.abs(y - S - v) - 0.4), SCAN)
        # A rail where the one below looks out from under it.
        way = 1 if one > two else -1
        for a in range(X - 24, X + 24):
            for b in range(0, 45):
                if a < 0:
                    continue
                p, q = math.hypot(a - X - one, b - Z), math.hypot(a - X - two, b - Z)
                if r1 - 1.0 < p <= r1 and q > r2 and (i < 4 or math.hypot(a - X - OVER + 7, b - Z) > 12.6):
                    k.soft(a, S + v + 1, b, RAIL)
    # The floor of the first room and of the room in the ball.
    s.put(k, P, s.both(np.hypot(x - X, z - Z) - 9.4, np.abs(y - S) - 0.4), FLOOR)
    s.put(k, P, s.both(np.hypot(x - X + 1, z - Z) - 10.6, np.abs(y - S - 50) - 0.4), FLOOR)
    relay_front(k, P, Q, X, Z, S, f)
    dish = relay_dishes(k, P, X, Z, S)
    wires = relay_wires(k, X, Z, S)
    relay_climb(k, X, Z, S, f)
    echo(k, P, s.join(body, dish), OVER, lambda v: (v - S) % 2 == 1, keep=lambda a, b, e: a > X + 13 or not S + 57 < b < S + 61)
    k.loose = True
    for a, b, d in wires:
        if (b - S) % 2 and a + OVER < 66 and k.empty(a + OVER, b, d):
            k.set(a + OVER, b, d, PALE)
    # The floor of the hall in the ghost.
    for a in range(X + 6, 66):
        for b in range(Z - 14, Z + 15):
            if math.hypot(a - X - OVER + 7, b - Z) <= 12.6 and k.empty(a, S + 57, b):
                k.set(a, S + 57, b, PALE)
    k.loose = False
    relay_rooms(k, X, Z, S, f)
    relay_ball(k, X, Z, S, f)
    relay_ghost(k, X, Z, S, f)
    relay_top(k, X, Z, S)
    relay_yard(k, X, Z, S, f)
    return k.settle()


def relay_front(k, P, Q, X, Z, S, f):
    """The door, the number and the windows."""
    lit, wide = pixels('7')
    for u in range(-3, 3):
        for v in range(10):
            if (int(math.floor(u / 2 + 1.5)), v // 2) in set(lit):
                b = S + 16 - v
                a = X + torn(b - S) + GLITCH.get(b - S, 0) + u
                for w in range(14, -1, -1):
                    if not k.empty(a, b, Z + w):
                        k.set(a, b, Z + w, BLACK)
                        break
    for i, (a, b, d) in enumerate(SLICES[1:5]):
        for u, w, way in ((0, 1, 'z'), (0, -1, 'z'), (-1, 0, 'x'), (1, 0, 'x')):
            for v in range(a + 3, a + 6 if i < 3 else a + 7):
                if (u and i == 3) or (w == 1 and v < 17):
                    continue
                for n in (-1, 0, 1):
                    for r in (6, 7, 8):
                        q = (X + d + GLITCH.get(v, 0) * 0 + u * r + (n if w else 0), S + v, Z + w * r + (n if u else 0))
                        if not k.empty(*q):
                            k.set(*q, 'light_blue_stained_glass' if n == 0 or v != a + 3 else 'light_gray_concrete')
    # The way in goes through the thick foot of the tower.
    k.air(X - 1, f, Z + 5, X, f + 2, Z + 11)
    for a in (X - 2, X + 1):
        k.fill(a, f, Z + 9, a, f + 2, Z + 11, GREY)
    k.fill(X - 2, f + 3, Z + 9, X + 1, f + 3, Z + 11, GREY).fill(X - 1, f + 3, Z + 11, X, f + 3, Z + 11, LIT)
    k.fill(X - 2, S, Z + 9, X + 1, S, Z + 11, FLOOR)
    k.door(X - 1, f, Z + 8, 'south', 'spruce_door', double=True)
    k.set(X - 2, f, Z + 8, GREY).set(X - 2, f + 1, Z + 8, GREY).set(X + 1, f, Z + 8, GREY).set(X + 1, f + 1, Z + 8, GREY).fill(X - 2, f + 2, Z + 8, X + 1, f + 2, Z + 8, GREY)


def relay_dishes(k, P, X, Z, S):
    """The one that was already pointed, and three smaller ones."""
    whole = None
    for c, n, r in (((X + 9.4, S + 40, Z), (1, 0.06, 0), 5.6), ((X - 9.0, S + 38, Z + 1), (-1, 0.3, 0.2), 3.4), ((X + 1, S + 30, Z - 10.2), (0.15, 0.25, -1), 3.6), ((X - 3, S + 21, Z + 10.0), (-0.2, 0.3, 1), 3.2)):
        m = math.sqrt(sum(v * v for v in n))
        n = [v / m for v in n]
        D = [P[i] - c[i] for i in range(3)]
        t = sum(D[i] * n[i] for i in range(3))
        off = np.sqrt(np.maximum(sum(v * v for v in D) - t * t, 0))
        deep = off * off / (r * 2.6)
        d = s.both(np.abs(t - deep) - 0.75, off - r)
        s.put(k, P, d, lambda a, b, e: 'white_concrete' if (b + a) % 5 else 'light_gray_concrete')
        s.put(k, P, s.both(d, r - 1.0 - off), LINE)
        tip = tuple(c[i] + n[i] * r * 0.95 for i in range(3))
        s.put(k, P, s.limb(P, c, tip, 0.5), 'iron_block')
        k.set(*(round(v) for v in tip), LIT)
        s.put(k, P, s.limb(P, c, tuple(c[i] - n[i] * 3.0 for i in range(3)), 0.9), GREY, soft=True)
        whole = d if whole is None else np.minimum(whole, d)
    return whole


def relay_wires(k, X, Z, S):
    """The wires that hold the tower up. They came through torn where the tower did."""
    laid = []
    for a in (118, 200, 242, 304):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        one, two = (X + 6.6 * dx, S + 44, Z + 6.6 * dz), (X + 21 * dx, S + 1, Z + 21 * dz)
        last = None
        for i in range(181):
            t = i / 180
            p = [one[n] + (two[n] - one[n]) * t for n in range(3)]
            q = round(p[0] + torn(round(p[1]) - S)), round(p[1]), round(p[2])
            if q != last and k.empty(*q):
                k.set(*q, CHAIN)
                laid.append(q)
            last = q
        q = round(two[0]), round(two[2])
        k.fill(q[0] - 1, S - 1, q[1] - 1, q[0] + 1, S, q[1] + 1, ROCK).set(q[0], S + 1, q[1], 'iron_block').set(q[0], S + 2, q[1], 'lightning_rod')
    return laid


def relay_climb(k, X, Z, S, f):
    """One stair from slice to slice. Each stands where the two rooms still meet."""
    for i, (x, z, a, b, last) in enumerate(((X + 2, Z - 3, 0, 10, 2), (X + 1, Z + 3, 10, 18, 6), (X, Z - 3, 18, 27, 2), (X + 1, Z + 3, 27, 34, 6), (X - 1, Z - 3, 34, 50, 2), (X - 4, Z - 6, 50, 57, 2))):
        y0, y1 = S + a + 1, S + b
        n = 2 * (y1 + 1 - y0)
        winding(k, x, z, y0, y1, 'smooth_stone', 'light_gray_concrete', (last - (n - 1)) % 8)
        k.set(x, y1 + 2, z, LAMP)


def relay_rooms(k, X, Z, S, f):
    """The five rooms of the shaft."""
    # Where one comes in: a desk, a board of days and the boots of somebody who is upstairs.
    y = f
    k.desk(X - 5, y, Z + 1, 'west', 3, 'dark_oak', ('lantern',))
    for i, (a, b, block) in enumerate(((-5, -2, 'barrel[facing=up]'), (-4, -4, 'barrel[facing=up]'), (5, 3, 'cauldron'), (5, -1, 'dark_oak_stairs[facing=east]'), (5, 0, 'dark_oak_stairs[facing=east]'), (4, 4, 'spruce_fence'))):
        k.set(X + a, y, Z + b, block)
    k.set(X + 4, y + 1, Z + 4, 'spruce_fence').set(X - 5, y + 1, Z - 2, 'spruce_trapdoor[facing=east,half=bottom,open=true]')
    for a in range(-3, 4):
        for v in range(1, 5):
            for w in range(5, 10):
                if not k.empty(X + a, y + v, Z - w):
                    if abs(a) == 3 or v in (1, 4):
                        k.set(X + a, y + v, Z - w, 'dark_oak_planks')
                    else:
                        k.set(X + a, y + v, Z - w, 'white_terracotta' if (a + v) % 2 else 'white_concrete')
                    break
    k.set(X, y + 7, Z + 2, HANG).set(X, y + 8, Z + 2, CHAIN).set(X - 3, y + 7, Z - 1, HANG).set(X - 3, y + 8, Z - 1, CHAIN)
    k.note(X - 4, y, Z + 3, 'Relay 7, Daily Check', 'Day 1. Received from Relay 6. Passed to Relay 8. They told us it was the easy post.\nDay 2. Same.',
           'Day 400. Relay 8 has stopped answering. We are passing it on anyway. Somebody further down may be listening.', facing='east')
    # The store: cable on reels, valves in crates and the order nobody signed.
    x, y = X + 3, S + 11
    for a, b, h in ((-4, -1, 2), (-4, 0, 1), (3, -4, 2), (4, -3, 1), (5, 0, 3), (5, 1, 2), (4, 3, 1)):
        for v in range(h):
            k.set(x + a, y + v, Z + b, 'barrel[facing=%s]' % ('west' if a > 0 else 'east') if (a + v) % 2 else 'spruce_planks' if v else 'waxed_copper_block')
    for a, b in ((-1, 4), (1, 4), (3, 3)):
        k.set(x + a + 1, y, Z + b, 'dried_kelp_block' if a > 0 else 'coal_block').set(x + a + 1, y + 1, Z + b, 'smooth_stone_slab[type=bottom]')
    k.set(x + 2, y + 6, Z, HANG).set(x - 3, y + 6, Z - 1, HANG)
    k.loot(x + 4, y, Z + 1, 'west', kind='barrel')
    k.note(x + 1, y, Z - 5, 'Works Order', 'The mast arrived in slices. The copying did that. The stairs still meet if you step sideways.',
           'Request: one straight mast.\nAnswer: the one we sent you was straight.', facing='south')
    # The kitchen, with two cups.
    x, y = X - 2, S + 19
    k.stove(x - 5, y, Z, 'east', 5, 'smoker')
    k.set(x - 5, y, Z + 1, 'cauldron').set(x - 5, y, Z - 1, 'spruce_planks').set(x - 5, y + 1, Z - 1, 'flower_pot').shelves(x - 4, y, Z - 3, 'east', 1, 3, 0.2)
    k.table(x - 1, y, Z - 1, 2, 2, 'spruce', ('candle[candles=1,lit=true]', 'decorated_pot'))
    k.set(x - 2, y, Z, 'spruce_stairs[facing=west]').set(x + 1, y, Z - 1, 'spruce_stairs[facing=east]')
    k.set(x, y + 7, Z, HANG).set(x, y, Z + 5, 'barrel[facing=north]').set(x - 1, y, Z + 5, 'barrel[facing=north]').set(x - 1, y + 1, Z + 5, 'cake')
    k.note(x + 4, y, Z - 2, 'Rota', 'Nights: me.\nDays: me.\nWeekends: see nights.', 'I still put out two cups. It is no more washing up than one.', facing='west')
    # The bunks.
    x, y = X + 2, S + 28
    k.bed(x + 3, y, Z - 3, 'north', 'gray').bed(x + 4, y, Z + 1, 'south', 'light_blue')
    k.set(x + 5, y, Z, 'barrel[facing=up]').set(x + 5, y + 1, Z, 'candle[candles=2,lit=true]').set(x - 4, y, Z + 2, 'bookshelf').set(x - 4, y + 1, Z + 2, 'bookshelf').set(x - 5, y, Z + 1, 'bookshelf')
    k.rug(x - 2, Z - 1, x + 2, Z + 1, y, 'light_gray', 'gray').set(x, y + 5, Z, HANG).set(x - 4, y, Z - 3, 'spruce_trapdoor[facing=south,half=bottom,open=true]')
    # The valves. They are as high as a man on another man's shoulders and one of them is out.
    x, y = X - 1, S + 35
    for i, (a, b) in enumerate(((-4, 2), (-1, 4), (4, -2), (-4, -2))):
        for v in range(9):
            for u, w in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + a + u, y + v, Z + b + w
                if v == 0:
                    k.soft(*q, 'waxed_cut_copper')
                elif v == 8:
                    if u == w == 0:
                        k.soft(*q, 'waxed_copper_block')
                elif u == w == 0:
                    k.set(*q, 'iron_bars' if v in (1, 7) else 'black_concrete' if i == 2 else 'shroomlight' if v in (3, 5) else 'orange_stained_glass')
                else:
                    k.soft(*q, 'light_gray_stained_glass' if i == 2 else 'white_stained_glass')
    k.set(x, y + 12, Z, HANG).set(x, y + 13, Z, CHAIN).set(x, y + 14, Z, CHAIN)


def boards(k, x, y, z, way, digit, block):
    """A board with one number on it, seven wide."""
    lit, wide = pixels(digit)
    for u in range(5):
        for v in range(6):
            dx, dz = k.way(way, 0, u - 2)
            on = (u - 1, v - 1) in set(lit)
            k.set(x + dx, y + 5 - v, z + dz, block if on else BLACK)


def console(k, x, y, z, way, n, screens=True):
    """A bench of switches n long with its screens behind it. way is where the one who sits at it has his back."""
    for i in range(n):
        dx, dz = k.way(way, 0, i)
        k.set(x + dx, y, z + dz, 'gray_concrete' if i % 2 else 'note_block')
        bx, bz = k.way(way, -1, i)
        k.set(x + bx, y, z + bz, GREY)
        for v in (1, 2):
            k.set(x + bx, y + v, z + bz, snowy(x + bx, y + v, z + bz) if screens and i % 4 != 3 else 'lime_concrete' if v == 1 and i % 4 == 3 and screens else GREY)
        k.set(x + dx, y + 1, z + dz, ('light_gray_carpet', 'stone_button[face=floor,facing=north]', 'lever[face=floor,facing=north]', 'stone_button[face=floor,facing=east]')[i % 4])


def relay_ball(k, X, Z, S, f):
    # The room where it comes in on one side and goes out on the other.
    x, y = X - 1, S + 51
    boards(k, x - 10, y, Z, 'west', '6', 'lime_concrete')
    boards(k, x + 10, y, Z, 'east', '8', 'red_concrete')
    for side, at, way in ((-1, -7, 'east'), (1, 7, 'west')):
        for i in range(-2, 3):
            k.set(x + at, y, Z + i, 'note_block' if i % 2 == 0 else GREY).set(x + at, y + 1, Z + i, ('lever[face=floor,facing=north]', 'light_gray_carpet', 'stone_button[face=floor,facing=east]')[(i + 2) % 3])
        k.set(x + at - side, y, Z, 'dark_oak_stairs[facing=%s]' % ('east' if side < 0 else 'west'))
    for i in range(-5, 6):
        k.soft(x + i, y, Z, 'black_carpet')
    for a in range(-4, 5):
        q = round(math.sqrt(9.9 ** 2 - a * a))
        k.set(x + a, y, Z + q, GREY).set(x + a, y + 1, Z + q, snowy(a, y + 1, q) if a % 3 else GREY).set(x + a, y + 2, Z + q, snowy(a, y + 2, q) if a % 3 else 'lime_concrete' if a else 'redstone_block').set(x + a, y + 3, Z + q, GREY)
    k.table(x + 3, y, Z + 3, 2, 2, 'dark_oak', ('lantern',)).table(x - 5, y, Z + 3, 2, 2, 'dark_oak', ())
    for a, b in ((-6, -5), (6, 5), (5, -6), (-6, 5)):
        k.set(x + a, y + 5, Z + b, HANG) if k.empty(x + a, y + 5, Z + b) else None
    k.loot(x + 6, y, Z - 6, 'west')
    k.note(x + 4, y, Z - 1, 'Reply From Relay 8', 'Day 700. Relay 8 is answering again. It says what we say and a little later. We are very pleased.',
           'Day 701. We asked who is on duty there. They asked who is on duty there.', facing='west')
    # The hall under the coloured glass.
    x, y = X - 7, S + 58
    for i in range(14):
        a = TAU * (i + 0.5) / 14
        q = round(x + 9.6 * math.cos(a)), round(Z + 9.6 * math.sin(a))
        if i in (0, 13, 6, 7):
            continue
        way = 'east' if abs(math.cos(a)) > 0.7 and math.cos(a) > 0 else 'west' if abs(math.cos(a)) > 0.7 else 'south' if math.sin(a) > 0 else 'north'
        k.soft(q[0], y, q[1], 'dark_oak_stairs[facing=%s]' % {'east': 'west', 'west': 'east', 'north': 'south', 'south': 'north'}[way])
    k.table(x - 5, y, Z + 4, 3, 2, 'dark_oak', ('lantern', 'decorated_pot')).chair(x - 6, y, Z + 5, 'west', 'dark_oak_stairs')
    k.bed(x + 3, y, Z + 6, 'east', 'light_gray').set(x + 6, y, Z + 6, 'barrel[facing=up]').set(x + 6, y + 1, Z + 6, 'candle[candles=1,lit=true]')
    k.shelves(x - 2, y, Z - 8, 'north', 4, 3, 0.15)
    k.set(x - 7, y, Z - 1, 'dark_oak_fence').set(x - 7, y + 1, Z - 1, 'lightning_rod[facing=west]').set(x - 8, y + 1, Z - 1, 'lightning_rod[facing=west]')
    k.loot(x + 5, y, Z - 6, 'south')
    k.stand(x + 5, y, Z + 3, yaw=90, look='scanline')
    for a, b in ((-5, -4), (-5, 4), (5, -4), (5, 4), (0, 7), (0, -7)):
        v = next((v for v in range(y + 3, y + 13) if not k.empty(x + a, v + 1, Z + b)), None)
        if v:
            k.set(x + a, v, Z + b, HANG)
            for w in range(max(y + 6, v - 2), v):
                k.set(x + a, w, Z + b, HANG if w == max(y + 6, v - 2) else CHAIN)
                k.set(x + a, v, Z + b, CHAIN)
    # The door between the picture and the ghost.
    e = X - 7 + 12
    k.air(e - 1, y, Z, e + 2, y + 1, Z)
    k.door(e, y, Z, 'east', 'dark_oak_door')
    for b in (-1, 1):
        for v in (0, 1, 2):
            k.set(e, y + v, Z + b, 'light_gray_concrete')
    k.set(e, y + 2, Z, 'light_gray_concrete')


PALED = (('_stairs', 'quartz_stairs'), ('_slab', 'smooth_quartz_slab'), ('_fence', 'pale_oak_fence'), ('_door', None), ('_carpet', 'white_carpet'), ('_bed', 'white_bed'), ('lantern', 'soul_lantern'), ('barrel', 'pale_oak_planks'), ('candle', 'white_candle'),
         ('_rod', None), ('chest', None), ('decorated_pot', None), ('bookshelf', 'chiseled_quartz_block'), ('_planks', 'pale_oak_planks'), ('_button', None), ('chain', None))


def relay_ghost(k, X, Z, S, f):
    """The same hall a little too far over. Everything in it is where it is next door."""
    x, y = X - 7, S + 58
    k.loose = True
    for (a, b, d), role in sorted(k.b.grid.items()):
        if role == 'air' or not y <= b <= y + 3 or math.hypot(a - x, d - Z) > 10.4 or a > x + 9 and abs(d - Z) < 3:
            continue
        full = k.b.palette[role].split(':')[-1]
        name, _, state = full.partition('[')
        if math.hypot(a - x, d - Z) < 3.2:
            continue
        for tail, pale in PALED:
            if tail in name:
                if pale and k.empty(a + OVER, b, d):
                    k.set(a + OVER, b, d, pale + ('[' + state if state and tail not in ('barrel', 'bookshelf', '_planks', '_carpet') else ''))
                break
    # A lamp whose shelf did not come across is not there either.
    for (a, b, d), role in list(k.b.grid.items()):
        if k.b.palette.get(role, '').split(':')[-1] == 'soul_lantern' and k.empty(a, b - 1, d):
            k.set(a, b, d, 'air')
    for v in range(-1, 11):
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if v % 2 == 0:
                k.soft(x + OVER + a, y + v, Z + b, 'white_stained_glass')
    k.loose = False
    k.loot(x + OVER + 5, y, Z - 6, 'south')
    k.note(x + OVER - 6, y, Z + 3, 'Relay 7, Daily Check', 'Day 1. Received from Relay 6. Passed to Relay 8. They told us it was the easy post.\nDay 2. Same.',
           'Day 400. Relay 8 has stopped answering. We are passing it on anyway. Somebody further down is listening.', facing='north')


def relay_top(k, X, Z, S):
    """The deck over the ball with the radio nobody turned off."""
    x, y = X - 7, S + 71
    for a, b in s.circle(x, Z, 4.6):
        k.soft(a, y, b, RAIL)
    k.air(x + 2, S + 58, Z, x + 2, S + 72, Z)
    k.ladder(x + 2, Z, S + 58, S + 71, 'east')
    for v in range(58, 72):
        k.set(x + 1, S + v, Z, 'light_gray_concrete')
    # The radio.
    a, b = x - 2, Z + 2
    k.set(a, y, b, 'dark_oak_planks').set(a - 1, y, b, 'dark_oak_planks').set(a, y + 1, b, 'jukebox').set(a - 1, y + 1, b, 'note_block').set(a - 1, y + 2, b, 'lightning_rod')
    k.set(a + 1, y, b + 1, 'spruce_fence').set(a + 1, y + 1, b + 1, 'spruce_fence').set(a + 1, y + 2, b + 1, 'spruce_fence').set(a + 1, y + 3, b + 1, 'spruce_fence')
    for u in range(-2, 2):
        for w in range(-2, 2):
            if (u, w) not in ((1, 1), (-2, -2), (1, -2)):
                k.set(a + 1 + u, y + 4 if abs(u + 0.5) + abs(w + 0.5) > 1.5 else y + 4, b + w + 1, 'light_gray_wool' if (u + w) % 2 else 'cyan_wool')
    k.set(a - 1, y, b - 1, 'dark_oak_stairs[facing=north]').zone('subject', a, y, b - 1, a, y, b - 1)
    k.note(x + 1, y, Z - 3, 'Do Not Turn This Off', 'It was on when we came. It has no plug and no cells and it plays the storm.', 'If you listen for long enough there is somebody under it, waiting for the storm to finish.', facing='south')
    k.set(a, y, b + 1, 'barrel[facing=up]')
    # Aerials.
    for h, n in ((80, 3), (85, 4), (90, 3), (96, 2)):
        d = torn(h)
        for u in range(-n, n + 1):
            k.soft(X + d + u, S + h, Z, RAIL)
        for u in (-n, n):
            k.soft(X + d + u, S + h + 1, Z, 'lightning_rod')
    k.set(X + torn(100), S + 101, Z, LIT).set(X + torn(100), S + 102, Z, 'lightning_rod')


def relay_yard(k, X, Z, S, f):
    # A path of seven colours to the door, worn in the middle.
    for i in range(9):
        for a in range(-3, 3):
            if k.rng.random() < 1.05 - i * 0.09 - (0.22 if a in (-3, 2) else 0):
                k.set(X + a, S, Z + 12 + i, '%s_concrete' % SEVEN[i % 7]) if Z + 12 + i < 45 else None
    k.yard(X, Z, 13.5, 1.6).yard(X + OVER, Z, 10.5, 1.4, seed=2.0).yard(X + 13, Z + 9, 8, 1.2, seed=1.0)
    for a, b in ((-6, 12), (4, 13)):
        k.lamp(X + a, f, Z + b, 4, 'iron_bars', 'east' if a < 0 else 'west', LAMP, GREY)
    # What was left at the door of Relay 8.
    g = X + OVER
    k.air(g - 1, f, Z + 7, g, f + 2, Z + 11)
    k.set(g - 1, f, Z + 12, 'light_gray_carpet').set(g, f, Z + 12, 'light_gray_carpet')
    k.set(g + 2, f, Z + 12, 'barrel[facing=up]').set(g + 3, f, Z + 12, 'hay_block[axis=x]').set(g + 2, f + 1, Z + 12, 'cake').set(g - 3, f, Z + 12, 'potted_white_tulip').set(g - 3, f, Z + 13, 'lantern')
    k.note(g - 2, f, Z + 13, 'To the Next Relay', 'We are sending you everything we get. If you are there please say so.', 'If you are not there we will go on sending. It is no trouble. The dish was already pointed.', facing='south')
    # In the ghost there is a desk that is only its own mark on the floor.
    for a in range(-3, 4):
        for b in range(-2, 2):
            k.soft(g + a, f, Z + b, 'white_carpet' if (a + b) % 2 else 'light_gray_carpet')
    k.dune(X - 15, Z - 8, 6, 5, 3).dune(X + 12, Z - 12, 7, 5, 2.4, 20).dune(X + OVER + 10, Z + 9, 5, 5, 2)


# the Listening Hut

LEATHER = {'brown_terracotta': 5, 'brown_wool': 3}
SHELL = {'gray_concrete': 7, 'polished_deepslate': 1}
STEEL = 'iron_block'


def listening_hut(c):
    k = Raster(c.build('static_listening_hut', (74, 60, 58), 'a pair of headphones as big as a chapel. One operator sat in the left cup and tuned across the whole band every night to find out if anything was left, '
                       'and found one voice, and kept finding it, and never walked over to the right cup to look who it was'), 6)
    S, Z, M = 6, 17, 35
    f = S + 1
    P = s.space(0, 0, 0, 73, 59, 40)
    x, y, z = P
    H = S + 11.5
    one = {}
    for side, X in ((-1, 12.5), (1, 57.5)):
        # A cup is a shell that bulges away from the head and a soft ring on the side of the ear.
        a = (x - X) * side
        off = np.hypot(y - H, z - Z)
        shell = s.both(off - np.interp(a, (-5, 1, 4, 6), (12.2, 12.2, 11.2, 8.8)), a - 6, -5 - a)
        s.put(k, P, shell, SHELL, skin=1.8)
        s.put(k, P, s.both(shell, np.abs(off - 12.2) - 0.9, np.abs(a - 0.5) - 1.2), STEEL)
        s.put(k, P, s.both(np.abs(a - 6) - 0.6, off - 7.4), {'light_gray_concrete': 5, 'smooth_stone': 1})
        s.put(k, P, s.both(np.abs(a - 6) - 0.6, np.abs(off - 7.4) - 0.8), STEEL)
        ring = np.sqrt((off - 9.0) ** 2 + ((a + 6.4) / 1.1) ** 2) - 3.3
        s.put(k, P, ring, LEATHER)
        # The letter on the outside. Everybody knows which one is which and puts them on the wrong way round.
        lit, wide = pixels('L' if side < 0 else 'R')
        for u in range(-3, 3):
            for v in range(10):
                if (int(math.floor(u / 2 + 1.5)), v // 2) in set(lit):
                    q = round(X + 6 * side)
                    k.set(q, round(H + 5 - v), Z + (u if side < 0 else -1 - u), 'light_blue_concrete' if side < 0 else 'red_concrete')
        one[side] = (X, ring, a, off)
    phones_band(k, P, S, Z, M)
    phones_left(k, S, Z, f)
    phones_right(k, S, Z, f)
    phones_yard(k, S, Z, M, f)
    return k.settle()


def arch(x, M=35):
    """The height of the band over the ground at a place along it."""
    return 38.5 + 10.5 * (1 - (abs(x - M) / 19.0) ** 2)


def phones_band(k, P, S, Z, M):
    x, y, z = P
    # The two boxes the band slides in, with the marks for the size.
    for side, X in ((-1, 14), (1, 56)):
        d = s.box(P, (X, S + 29, Z), (3.6, 9.5, 4.4), 1.0)
        s.put(k, P, d, SHELL)
        s.put(k, P, s.both(d, np.abs(y - S - 38) - 0.6), STEEL)
        for i, v in enumerate(range(22, 38, 3)):
            q = X + 4 * side if not k.empty(X + 4 * side, S + v, Z) else X + 3 * side
            for w in range(-1, 2 if i % 2 else 1):
                k.set(q, S + v, Z + w + (0 if i % 2 else 0), 'white_concrete')
        # The fork that holds the cup by its two sides.
        cx = 12.5 if side < 0 else 57.5
        for w in (-1, 1):
            s.put(k, P, s.bent(P, [(X, S + 24, Z + 3 * w), (cx, S + 23, Z + 10 * w), (cx, S + 18, Z + 13.4 * w), (cx, S + 11.5, Z + 13.6 * w)], 1.3), STEEL)
            s.put(k, P, s.drum(P, (cx, S + 11.5, Z + 11.5 * w), (cx, S + 11.5, Z + 15.6 * w), 2.3), 'light_gray_concrete')
    # The band is a road of half steps with leather under it.
    for a in range(M - 18, M + 19):
        h = arch(a)
        for b in range(-3, 4):
            top = round(h * 2) / 2
            v = int(math.floor(top))
            if abs(b) == 3:
                k.set(a, S + v, Z + b, 'black_concrete').set(a, S + v + 1, Z + b, RAIL).set(a, S + v - 1, Z + b, 'black_concrete')
                continue
            k.set(a, S + v - 1, Z + b, 'black_concrete')
            k.set(a, S + v, Z + b, 'smooth_stone_slab[type=%s]' % ('top' if top - v >= 0.5 else 'bottom'))
        if abs(a - M) < 15:
            for b in range(-4, 5):
                for v in range(2, 5 if abs(b) < 4 and abs(a - M) < 13 else 4):
                    k.soft(a, S + int(h) - v, Z + b, LEATHER)


def phones_stair(k, X, Z, y0, y1, last):
    n = 2 * (y1 + 1 - y0)
    winding(k, X, Z, y0, y1, 'smooth_stone', 'light_gray_concrete', (last - (n - 1)) % 8)


def membrane(k, x, S, Z, side):
    """What speaks. A round of cloth on the outer wall with its rings, and it moves a little."""
    for u in range(-7, 8):
        for v in range(-6, 8):
            r = math.hypot(u, v)
            if r < 7.2:
                k.set(x, S + 11 + v, Z + u, STEEL if r > 6.3 else 'gray_wool' if int(r) % 2 else 'black_wool' if r > 1.6 else 'light_gray_wool')
                if r < 1.6:
                    k.set(x + side, S + 11 + v, Z + u, 'light_gray_wool')


def ear_room(k, x0, x1, S, Z, f, side):
    """The floors of a cup and the air in it. x0 is the wall that speaks."""
    lo, hi = min(x0, x1), max(x0, x1)
    for a in range(lo, hi + 1):
        thick = float(np.interp((a - (12.5 if side > 0 else 57.5)) * -side, (-5, 1, 4, 6), (10.4, 10.4, 9.5, 7.6)))
        for b in range(-11, 12):
            for v in range(-10, 13):
                if math.hypot(v - 0.5, b) < thick:
                    k.set(a, S + 11 + v, Z + b, 'air')
            if math.hypot(4.5 - 11.5, b) < 10.6:
                k.set(a, S + 4, Z + b, {'dark_oak_planks': 4, 'spruce_planks': 1})
            if math.hypot(3.5 - 11.5, b) < 10.6:
                k.set(a, S + 3, Z + b, 'dark_oak_planks')


def phones_left(k, S, Z, f):
    """The cup of the one who listens."""
    ear_room(k, 8, 16, S, Z, f, 1)
    membrane(k, 8, S, Z, 1)
    y = S + 5
    # In through the ear.
    for a in range(16, 24):
        for b in range(-2, 3):
            for v in range(5, 9):
                k.set(a, S + v, Z + b, 'air')
        for b in range(-3, 4):
            if a < 21 and abs(b) < 3:
                k.set(a, S + 4, Z + b, 'dark_oak_planks')
    for b in range(-6, 7):
        for v in range(5, 18):
            r = math.hypot(b, v - 11.5)
            if r < 6.4 and not (abs(b) < 3 and v < 9):
                for a in (16, 17, 18, 19):
                    k.set(a, S + v, Z + b, 'air')
                k.set(17, S + v, Z + b, 'black_wool' if (b + v) % 5 else 'gray_wool')
    for b in (-2, 2):
        k.set(17, S + 7, Z + b, 'black_wool').set(17, S + 8, Z + b, 'black_wool')
    k.set(17, S + 8, Z - 1, 'black_wool').set(17, S + 8, Z + 1, 'black_wool').set(17, S + 8, Z, 'black_wool')
    k.flight(24, f, Z - 1, 'west', 4, 3, 'dark_oak_stairs', 'dark_oak_planks', None, 5)
    for b in (-2, 2):
        k.set(21, S + 4, Z + b, 'dark_oak_planks').set(20, S + 5, Z + b, 'dark_oak_fence').set(20, S + 6, Z + b, LAMP)
    # The desk under what speaks: four sets and forty channels.
    for b in range(-6, 7):
        k.set(9, y, Z + b, 'dark_oak_planks' if b % 3 else 'note_block').set(10, y, Z + b, 'dark_oak_slab[type=top]' if abs(b) < 6 else 'dark_oak_planks')
        if abs(b) > 2 or b == 0:
            k.set(9, y + 1, Z + b, ('jukebox', LIT, 'note_block', 'gray_concrete')[b % 4])
        if abs(b) > 3:
            k.set(9, y + 2, Z + b, ('gray_concrete', 'note_block', 'lime_concrete', 'jukebox')[b % 4])
        if b % 2 == 0:
            k.set(10, y + 1, Z + b, ('lever[face=floor,facing=east]', 'stone_button[face=floor,facing=east]', 'light_gray_carpet')[b % 3])
    k.set(11, y, Z, 'dark_oak_stairs[facing=east]').set(10, y + 1, Z + 1, 'candle[candles=2,lit=true]')
    k.note(12, y, Z + 2, "Operator's Book", "Day 12. Went across the whole band. On 41 there was a voice. It read out our names and then tomorrow's weather. We have not had tomorrow yet.",
           'Day 90. It only reads one name now. I will not say whose. I leave the set on in case it gets to the end.', facing='east')
    k.stove(14, y, Z + 6, 'north', 6).set(13, y, Z + 6, 'cauldron').set(12, y, Z + 6, 'barrel[facing=up]').set(12, y + 1, Z + 6, 'decorated_pot')
    k.bed(14, y, Z - 5, 'west', 'gray').set(15, y, Z - 5, 'barrel[facing=up]').set(15, y + 1, Z - 5, LAMP).set(15, y, Z - 4, 'barrel[facing=up]')
    k.loot(11, y, Z - 6, 'south', kind='barrel')
    k.stand(15, y, Z + 4, yaw=-90, look='scanline')
    # A loft over the desk, and the stair to the band.
    for a in range(9, 17):
        for b in range(-10, 11):
            if math.hypot(17 - 11.5, b) < 10.4 and (b < -2 or b > 3 or a > 14):
                k.set(a, S + 17, Z + b, 'dark_oak_planks')
    phones_stair(k, 14, Z - 3 + 5, S + 5, S + 17, 4)
    k.shelves(9, S + 18, Z - 7, 'east', 4, 2, 0.2).set(10, S + 18, Z + 6, 'chiseled_bookshelf[facing=east]')
    k.set(9, S + 18, Z + 5, 'barrel[facing=east]').set(9, S + 18, Z + 6, 'barrel[facing=up]').set(9, S + 19, Z + 6, 'candle[candles=1,lit=true]')
    phones_stair(k, 14, Z - 2, S + 18, S + 38, 0)
    for b in (-8, 8):
        k.set(12, S + 16, Z + b, HANG) if k.empty(12, S + 16, Z + b) and not k.empty(12, S + 17, Z + b) else None


def phones_right(k, S, Z, f):
    """The cup of the one who speaks. There is no door to it from below."""
    ear_room(k, 54, 62, S, Z, f, -1)
    membrane(k, 62, S, Z, -1)
    y = S + 5
    for b in range(-6, 7):
        for v in range(5, 18):
            r = math.hypot(b, v - 11.5)
            if r < 6.4:
                for a in (51, 52, 54):
                    k.set(a, S + v, Z + b, 'air')
                k.set(53, S + v, Z + b, 'black_wool' if (b + v) % 5 else 'gray_wool')
    k.set(52, S + 7, Z, 'air').set(53, S + 7, Z - 3, 'air')
    # One chair with its back to the door, one lamp, one microphone and the list.
    k.set(60, y, Z, 'dark_oak_stairs[facing=west]').set(61, y, Z, 'dark_oak_planks').set(61, y, Z - 1, 'dark_oak_slab[type=top]').set(61, y, Z + 1, 'dark_oak_slab[type=top]')
    k.set(61, y + 1, Z, 'end_rod[facing=up]').set(61, y + 1, Z + 1, LAMP).set(61, y + 1, Z - 1, 'light_gray_carpet')
    for b in range(-8, 9):
        q = 11.5 - math.sqrt(max(0, 10.2 ** 2 - b * b))
        if abs(b) > 3 and k.empty(55, y, Z + b) and not k.empty(55, y - 1, Z + b):
            k.set(55, y, Z + b, 'bookshelf' if b % 2 else 'barrel[facing=east]')
    k.loot(58, y, Z + 6, 'north')
    k.note(59, y, Z - 3, 'The List', 'Read the names. Then the weather. Then the names again. Somebody may be listening.',
           'Cross out the ones who have gone home.\nThere is one left. He is the one who listens. I read him every night so that he knows.', facing='south')
    for a in range(54, 63):
        for b in range(-10, 11):
            if math.hypot(17 - 11.5, b) < 10.4 and (b < -2 or b > 3 or a < 56):
                k.set(a, S + 17, Z + b, 'dark_oak_planks')
    phones_stair(k, 56, Z + 2, S + 5, S + 17, 0)
    phones_stair(k, 56, Z - 2, S + 18, S + 38, 4)
    k.bed(60, S + 18, Z - 5, 'north', 'light_gray').set(61, S + 18, Z - 5, 'barrel[facing=up]').set(61, S + 19, Z - 5, 'candle[candles=1]')
    k.set(60, S + 18, Z + 6, 'cartography_table').set(61, S + 18, Z + 6, 'barrel[facing=west]').set(61, S + 18, Z + 7, 'bookshelf')
    k.note(59, S + 18, Z + 6, "Tomorrow's Weather", 'Grey. Later the same. Snow that does not settle. A light wind from the side it always comes from.', 'I have read this every night. It has been right every night. He must think I am very good at it.', facing='north')
    for b in (-8, 8):
        k.set(58, S + 16, Z + b, HANG) if k.empty(58, S + 16, Z + b) and not k.empty(58, S + 17, Z + b) else None


def phones_yard(k, S, Z, M, f):
    # The seat at the top of the band.
    v = S + round(arch(M))
    k.set(M, v + 1, Z - 2, 'dark_oak_stairs[facing=north]').set(M + 1, v + 1, Z - 2, 'barrel[facing=up]').set(M + 1, v + 2, Z - 2, LAMP)
    k.note(M - 2, v + 1, Z - 2, 'Half Way', 'From here one can see both lamps. Mine and the other.', 'It is forty steps from one to the other. I have not been across. I would not know what to say.', facing='south')
    # The lead: it leaves the left cup, curls over the snow and ends in a plug that is not in.
    road = s.spline([(9, S + 3, Z + 9), (8, S + 3.5, 31), (15, S + 3, 40), (25, S + 3, 41), (33, S + 3, 45), (40, S + 3, 47)], 0.35)
    gone, last, points = 0.0, road[0], []
    for i, p in enumerate(road):
        gone += math.dist(p, last)
        last = p
        ahead = road[min(i + 1, len(road) - 1)]
        back = road[max(i - 1, 0)]
        t = math.atan2(ahead[2] - back[2], ahead[0] - back[0])
        w = min(1, gone / 6, (len(road) - i) / 14)
        a = gone * TAU / 3.4
        points.append((p[0] - math.sin(t) * 2.3 * w * math.cos(a), p[1] + 2.3 * w * math.sin(a), p[2] + math.cos(t) * 2.3 * w * math.cos(a)))
    Q = s.space(0, 0, 20, 73, 20, 57)
    d = s.along(Q, points)[0] - 0.85
    s.put(k, Q, d, 'black_concrete')
    c = S + 3.2
    s.put(k, Q, s.lathe(Q, (40, c, 47), (50, c, 47), [(0, 1.6), (0.12, 2.8), (0.9, 3.2), (1, 2.6)]), SHELL)
    s.put(k, Q, s.lathe(Q, (50, c - 0.3, 47), (63, c - 0.3, 47), [(0, 2.5), (0.1, 2.5), (0.12, 1.9), (0.82, 1.9), (0.86, 1.2), (0.93, 1.9), (1, 0.6)]), 'gold_block')
    for a in (54.5, 58.5):
        s.put(k, Q, s.both(np.abs(Q[0] - a) - 0.6, np.hypot(Q[1] - c + 0.3, Q[2] - 47) - 1.95), 'black_concrete')
    # The set it belongs to.
    s.put(k, Q, s.box(Q, (70, S + 7, 47), (3.4, 7.4, 9.4), 0.8), {'dark_oak_planks': 4, 'spruce_planks': 1})
    s.put(k, Q, s.both(np.abs(Q[0] - 67) - 0.6, np.abs(Q[1] - S - 7) - 6.0, np.abs(Q[2] - 47) - 8.0), 'light_gray_concrete')
    s.put(k, Q, s.both(np.hypot(Q[1] - c + 0.3, Q[2] - 47) - 3.2, np.abs(Q[0] - 67) - 0.6), 'gold_block')
    s.put(k, Q, s.both(np.hypot(Q[1] - c + 0.3, Q[2] - 47) - 2.3, Q[0] - 71, 66 - Q[0]), 'air')
    k.fill(68, f - 1, 45, 71, f - 1, 49, 'dark_oak_planks')
    lit, wide = pixels('41')
    for u in range(-1, wide + 1):
        for v in range(7):
            k.set(67, S + 13 - v, 47 + u + 1, 'lime_concrete' if (u, v - 1) in set(lit) else BLACK)
    for b, tint in ((-5.5, 'red_concrete'), (-1.5, 'light_gray_concrete')):
        s.put(k, Q, s.drum(Q, (65, S + 10.5, 47 + b), (67, S + 10.5, 47 + b), 1.7), tint)
        k.set(65, S + 11, round(47 + b), 'white_concrete')
    # Its back has slots for the heat, a screw in every corner and a plate nobody reads. It has a handle too, in case somebody wants to carry it home.
    for v in (4, 6, 8, 10):
        for b in range(-7, 8):
            if b % 5:
                k.set(73, S + v, 47 + b, 'air').set(72, S + v, 47 + b, BLACK)
    for v, b in ((2, -8), (2, 8), (12, -8), (12, 8)):
        k.set(73, S + v, 47 + b, STEEL)
    k.fill(73, S + 12, 45, 73, S + 13, 49, STEEL)
    H = s.space(66, S + 12, 38, 73, S + 22, 56)
    s.put(k, H, s.bent(H, [(70, S + 14, 41), (70, S + 18, 41.6), (70, S + 18.6, 47), (70, S + 18, 52.4), (70, S + 14, 53)], 0.8), STEEL)
    s.put(k, H, s.drum(H, (70, S + 18.4, 44), (70, S + 18.4, 50), 1.5), LEATHER)
    k.loot(71, f, 47, 'west', kind='barrel')
    k.note(64, f, 43, 'Fault Report', 'No sound on either side. Looked at the valves. Looked at the wire.', 'Looked at the plug. It is not in. It has not been in since we came.\nI would sooner not say what I have been listening to.', facing='west')
    # Twenty steps from the left cup towards the right one, and then the marks of somebody turning round.
    for i in range(6):
        for b in (0, 1):
            if (i + b) % 2 == 0:
                k.set(26 + i * 2, S, Z - 1 + b, 'polished_andesite').set(26 + i * 2, S, Z + b, 'polished_andesite')
    k.set(37, S, Z - 1, 'polished_andesite').set(37, S, Z + 1, 'polished_andesite').set(38, S, Z, 'polished_andesite')
    k.lamp(38, f, Z + 2, 3, 'dark_oak_fence', 'west', LAMP)
    for a, b, r, seed in ((12, Z, 12, 0), (58, Z, 12, 1), (28, Z, 9, 2), (45, 46, 8, 3), (18, 38, 9, 4), (63, 47, 8, 5), (40, Z, 6, 6)):
        k.yard(a, b, r, 1.6, seed=seed)
    k.dune(4, 8, 5, 6, 3).dune(66, 10, 6, 7, 3.4, 30).dune(20, 30, 5, 4, 1.8).dune(52, 40, 6, 4, 2).dune(57, 30, 7, 4, 2.6)


# the Studio

CHROME = 'iron_block'
DULL = {'smooth_stone': 9, 'polished_andesite': 1}
ENAMEL = 'red_concrete'
LEAN = -20


def studio(c):
    k = Raster(c.build('static_studio', (61, 80, 67), 'a microphone as high as a church that leans over one small chair. It is where the programme was told to hold, so it held, and the sign over the way in still says it is live'), 6)
    S, X, Z = 6, 30, 17
    f = S + 1
    P = s.space(4, 0, 0, 56, 79, 50)
    x, y, z = P
    O = (X, S + 53, 26)
    A, U, R = s.turned(P, O, 90, LEAN)
    # The foot and the stand.
    foot = s.lathe(P, (X, S - 0.5, Z), (X, S + 12.5, Z), [(0, 16.6), (0.2, 16.8), (0.24, 15.4), (0.42, 14.6), (0.56, 11.0), (0.68, 6.4), (0.8, 4.6), (1, 4.2)])

    def rim(a, b, d):
        q = math.hypot(a - X, d - Z)
        return ENAMEL if b == S + 3 and q > 15 else CHROME if b < S + 3 or (q > 6 and int(q) % 4 == 0) else DULL
    s.put(k, P, foot, rim, skin=2.9)
    s.put(k, P, s.both(s.lathe(P, (X, S + 10, Z), (X, S + 35, Z), [(0, 4.2), (0.1, 3.4), (0.9, 3.4), (1, 4.6)]), np.hypot(x - X, z - Z) - 6), lambda a, b, d: CHROME if b % 6 == 0 else DULL)
    s.put(k, P, s.ball(P, (X, S + 35.5, Z + 1), 5.0), CHROME)
    # The head is a pill of bars that leans over whoever is to speak.
    head = s.box([A, U, R], (0, 0, 0), (9.2, 18.4, 11.8), 8.6)
    for a, b, d in s.put(k, P, head, CHROME, skin=2.0):
        u, r, h = (float(q[a - 4, b, d]) for q in (U, R, A))
        if abs(u) < 2.6:
            k.set(a, b, d, ENAMEL if abs(u) < 1.8 else CHROME)
        elif abs(r) < 1.6 and h > 0:
            k.set(a, b, d, 'smooth_quartz')
        elif abs(u) < 14.5:
            slot = (abs(r) + 0.3) % 4 < 1.45 if abs(r) < 9.2 else (h + 21.7) % 4 < 1.5
            if slot:
                k.set(a, b, d, 'gray_stained_glass')
    # The bow it hangs in, with a wing nut at each side.
    bow = s.both(s.hoop([A, U, R], (0, 0, 0), (1, 0, 0), 14.6, 1.3, 2.0), U - 1.0)
    s.put(k, P, bow, DULL)
    s.put(k, P, s.both(np.hypot(A, U) - 2.8, np.abs(np.abs(R) - 14.6) - 2.2), CHROME)
    s.put(k, P, s.both(np.abs(A) - 0.8, np.abs(U) - 3.6, np.abs(np.abs(R) - 17.2) - 0.9), CHROME)
    # The number of the channel.
    lit, wide = pixels('41')
    F = s.basis(90, LEAN)
    for u in range(-1, wide + 1):
        for v in range(-1, 6):
            for t in range(28, 0, -1):
                p = [round(O[i] + F[0][i] * t * 0.5 + F[1][i] * (9.5 - v) + F[2][i] * -(u - wide / 2 + 0.5)) for i in range(3)]
                if not k.empty(*p):
                    k.set(*p, BLACK if (u, v) in set(lit) else 'smooth_quartz')
                    break
    inner = s.box([A, U, R], (0, 0, 0), (7.4, 16.6, 10.0), 7.4)
    studio_head(k, P, inner, O, S, X, Z)
    studio_foot(k, P, S, X, Z, f)
    studio_stage(k, S, X, f)
    studio_sign(k, S, X, f)
    studio_lead(k, P, S, X, Z, f)
    return k.settle()


def studio_head(k, P, inner, O, S, X, Z):
    x, y, z = P
    s.put(k, P, inner, 'air')
    for h in (40, 46, 53, 65):
        s.put(k, P, s.both(inner, np.abs(y - S - h) - 0.4), {'dark_oak_planks': 4, 'spruce_planks': 1} if h != 53 else FLOOR)
    zs = {h: 26 + (h - 53) * math.tan(math.radians(-LEAN)) for h in (40, 46, 53, 65)}

    def climb(cx, cz, a, b, last):
        n = 2 * (b - a)
        winding(k, cx, cz, S + a + 1, S + b, 'smooth_stone', 'light_gray_concrete', (last - (n - 1)) % 8)
    # The cellar of the head: wire on reels and a box of what the guest might like.
    y0, q = S + 41, round(zs[40])
    climb(X, Z, 0, 40, 2)
    climb(X + 5, q + 1, 40, 46, 4)
    for a, b, h in ((-6, 0, 2), (-7, 1, 1), (-6, 3, 1), (-4, 5, 1)):
        for v in range(h):
            free(k, X + a, y0 + v, q + b, 'barrel[facing=up]' if v == 0 else 'spruce_planks')
    for a, b in ((-3, -5), (3, 6), (-1, 6)):
        free(k, X + a, y0, q + b, 'coal_block')
        free(k, X + a, y0 + 1, q + b, 'smooth_stone_slab[type=bottom]')
    k.set(X - 3, y0 + 4, q, HANG)
    # Where the programme was run from. The desk looks down through the bars at the chair.
    y0, q = S + 47, round(zs[46])
    climb(X - 6, q - 2, 46, 53, 0)
    for a in range(-6, 8):
        free(k, X + a, y0, q + 6, 'note_block' if a % 3 else GREY)
        free(k, X + a, y0, q + 7, GREY)
        if a % 2:
            free(k, X + a, y0 + 1, q + 6, ('lever[face=floor,facing=north]', 'stone_button[face=floor,facing=north]', 'light_gray_carpet')[a % 3])
        if a in (-5, -4, 5, 6):
            free(k, X + a, y0 + 1, q + 7, snowy(a, 1, 7))
            free(k, X + a, y0 + 2, q + 7, 'lime_concrete' if a in (-4, 6) else snowy(a, 2, 7))
    for a in (-3, 1, 4):
        free(k, X + a, y0, q + 4, 'dark_oak_stairs[facing=north]')
    k.set(X + 1, y0 + 5, q + 2, HANG).set(X - 4, y0 + 5, q + 3, HANG)
    k.table(X, y0, q - 1, 3, 2, 'dark_oak', ('candle[candles=2,lit=true]', 'light_gray_carpet', 'decorated_pot')).set(X + 3, y0, q - 1, 'dark_oak_stairs[facing=east]').set(X - 1, y0, q, 'dark_oak_stairs[facing=west]')
    for a in range(-3, 6):
        for b in range(-9, -4):
            if not k.empty(X + a, y0, q + b - 1) and k.empty(X + a, y0, q + b):
                k.set(X + a, y0, q + b, 'bookshelf' if a % 3 else 'barrel[facing=south]')
                free(k, X + a, y0 + 1, q + b, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]' if a % 2 else 'jukebox')
                break
    k.loot(X + 7, y0, q - 2, 'west')
    k.note(X + 2, y0, q - 3, 'Control Room Log', 'The floor manager said hold. We held. The floor manager has gone and we are still holding.',
           'The ON AIR light is lit. We checked the switch and the switch is off. Somebody should tell the light.', facing='south')
    # The part that listens: a gold skin as wide as a barn door in a steel ring.
    y0, q = S + 54, round(zs[53])
    climb(X + 7, q + 2, 53, 65, 4)
    M = (X, S + 59.4, q + 2.4)
    D = np.hypot(x - M[0], y - M[1])
    s.put(k, P, s.both(np.abs(z - M[2]) - 0.6, D - 4.4), 'gold_block')
    s.put(k, P, s.both(np.abs(z - M[2]) - 0.6, D - 2.4, 1.4 - D), 'raw_gold_block')
    s.put(k, P, s.both(np.abs(z - M[2]) - 1.1, np.abs(D - 4.9) - 0.7), CHROME)
    for a in (-3, 3):
        for v in range(int(M[1]) + 4, S + 65):
            k.soft(X + a, v, round(M[2]), CHAIN)
    for a in (-1, 0, 1):
        k.soft(X + a, y0, round(M[2]), CHROME)
    for a, b in ((-6, 3), (-7, 4), (-6, 5)):
        free(k, X + a, y0, q + b, 'dark_oak_stairs[facing=west]')
    for a, b in ((-4, -4), (4, -5), (-4, 7), (4, 7)):
        free(k, X + a, y0, q + b, 'iron_block')
        free(k, X + a, y0 + 1, q + b, LAMP)
    k.stand(X - 7, y0, q - 2, yaw=-90, look='scanline')
    k.note(X - 3, y0, q - 3, 'Quiet Please', 'This part hears everything. It is still listening for the guest.', 'We take our boots off up here.\nIt has a very good recording of a man taking his boots off.', facing='south')
    # Under the crown: the place of the one who said hold.
    y0, q = S + 66, round(zs[65])
    k.set(X, y0, q + 4, 'dark_oak_stairs[facing=north]').set(X - 1, y0, q + 4, 'barrel[facing=up]').set(X - 1, y0 + 1, q + 4, LAMP).set(X + 1, y0, q + 4, 'spruce_fence').set(X + 1, y0 + 1, q + 4, 'white_concrete').set(X + 1, y0 + 2, q + 4, ENAMEL)
    k.loot(X - 5, y0, q, 'east')
    k.note(X - 3, y0, q + 3, 'Cue Card', 'HOLD', 'STILL HOLD', 'I have gone to look for the guest. Nobody move until I am back.', facing='east')
    k.set(X - 3, y0 + 3, q - 1, HANG) if k.empty(X - 3, y0 + 3, q - 1) and not k.empty(X - 3, y0 + 4, q - 1) else None


def studio_foot(k, P, S, X, Z, f):
    """The green room, in the foot. One waits here."""
    x, y, z = P
    room = s.both(s.lathe(P, (X, S - 0.5, Z), (X, S + 12.5, Z), [(0, 14.2), (0.24, 13.4), (0.38, 12.4), (0.46, 10.4), (0.56, 6.0), (0.62, 3.0), (1, 1)]), S + 0.6 - y)
    s.put(k, P, s.cut(room, np.hypot(x - X, z - Z) - 3.4), 'air')
    s.put(k, P, s.both(np.hypot(x - X, z - Z) - 14.8, np.abs(y - S) - 0.4), {'gray_wool': 0, 'green_terracotta': 6, 'green_wool': 1})
    s.put(k, P, s.both(np.hypot(x - X, z - Z) - 3.6, np.abs(y - S - 4) - 3.6), DULL, soft=True)
    # The door of the stair, on the far side from the way in.
    k.air(X - 1, f, Z - 4, X + 1, f + 2, Z - 2).air(X - 1, f, Z - 1, X + 1, f + 2, Z - 1)
    winding(k, X, Z, f, S + 40, 'smooth_stone', 'light_gray_concrete', (2 - (2 * (S + 41 - f) - 1)) % 8)
    for v in range(S + 14, S + 34, 6):
        for a, b in ((3, 0), (-3, 0), (0, -3), (0, 3)):
            k.set(X + a, v, Z + b, 'white_stained_glass').set(X + a, v + 1, Z + b, 'white_stained_glass')
    # In from the stage.
    k.air(X - 1, f, Z + 11, X + 1, f + 2, Z + 17)
    for a in (-2, 2):
        k.fill(X + a, f, Z + 13, X + a, f + 3, Z + 16, CHROME)
    k.fill(X - 2, f + 3, Z + 13, X + 2, f + 3, Z + 16, CHROME)
    # Three tables with a mirror each, lamps round every mirror and powder in every colour.
    for i, (u, w) in enumerate(((-1, -1), (-1, 0), (1, -1))):
        a, b = X + u * (11 if w == 0 else 8), Z + w * 8 + (4 if w == 0 else 0)
        way = 'east' if u < 0 else 'west'
        for n in range(-1, 2):
            k.set(a, f, b + n, 'dark_oak_planks' if n else 'dark_oak_slab[type=top]')
            free(k, a, f + 1, b + n, ('candle[candles=3,lit=true]', 'pink_candle[candles=2]', 'decorated_pot')[(n + i) % 3])
            for v in (1, 2, 3):
                if not k.empty(a - u * 0 + u, f + v, b + n) or v < 3:
                    k.set(a + u, f + v, b + n, 'light_blue_stained_glass' if n == 0 and v < 3 else LIT if (n + v) % 2 else 'dark_oak_planks')
        k.set(a - u, f, b, 'dark_oak_stairs[facing=%s]' % way)
    for n in range(4):
        k.set(X + 11, f, Z + 2 + n, 'lime_wool' if n % 3 == 0 else 'dark_oak_stairs[facing=east]')
    k.table(X + 8, f, Z + 4, 2, 2, 'dark_oak', ('cake', 'decorated_pot')).zone('post', X + 5, f, Z + 3, X + 5, f, Z + 3)
    for n in range(5):
        a, b = X - 2 + n, Z - 12
        k.set(a, f + 2, b, 'dark_oak_fence')
        if n % 2 == 0:
            k.set(a, f, b, ('red_wool', 'blue_wool', 'yellow_wool')[n // 2]).set(a, f + 1, b, ('red_wool', 'blue_wool', 'yellow_wool')[n // 2])
    k.bed(X + 10, f, Z + 7, 'east', 'light_gray')
    for u, w in ((-6, 6), (6, 7), (-6, -6), (6, -6), (0, -8)):
        v = next((v for v in range(f + 2, f + 8) if not k.empty(X + u, v + 1, Z + w)), None)
        if v and k.empty(X + u, v, Z + w):
            k.set(X + u, v, Z + w, HANG)
    k.loot(X - 9, f, Z + 9, 'east', kind='barrel')
    k.note(X - 5, f, Z + 10, 'Make-up', 'Guest: hair? Guest: face? Nobody will say.', 'We have put out powder in every colour and a comb.', facing='south')


def studio_stage(k, S, X, f):
    """One chair on a round of red with the rows in front of it."""
    cz = 41
    for a in range(-9, 10):
        for b in range(-8, 9):
            r = math.hypot(a, b)
            if r < 8.4:
                k.set(X + a, S, cz + b, {'dark_oak_planks': 3, 'spruce_planks': 1})
            if r < 7.6:
                k.set(X + a, f, cz + b, 'dark_oak_slab[type=bottom]' if r > 6.6 else 'dark_oak_planks')
            if r < 5.2:
                k.set(X + a, f + 1, cz + b, 'red_carpet' if r > 1.2 else 'air')
    k.set(X, f + 1, cz, 'red_wool').set(X, f + 1, cz, 'crimson_stairs[facing=south]')
    for a, b, block in ((-1, 0, 'air'), (2, 1, 'dark_oak_fence'), (2, 0, 'air')):
        k.set(X + a, f + 1, cz + b, block)
    k.set(X + 2, f + 2, cz + 1, 'light_gray_carpet').set(X - 2, f + 1, cz + 1, 'dark_oak_fence').set(X - 2, f + 2, cz + 1, 'dark_oak_fence').set(X - 2, f + 3, cz + 1, LAMP)
    k.note(X + 3, f + 1, cz + 1, 'Running Order', '19:00 Titles. 19:02 Welcome. 19:03 Guest. 19:30 Goodnight.\nWe got as far as the guest.',
           'Nobody could say who the guest was. The chair is still warm.', facing='north')
    seats = set()
    for r, n in ((11.5, 15), (14, 19), (16.5, 23)):
        for i in range(n):
            t = math.radians(22 + 136 * i / (n - 1))
            if abs(t - math.pi / 2) < 1.9 / r:
                continue
            q = round(X + r * math.cos(t)), round(cz - 2 + r * math.sin(t))
            way = 'south' if abs(math.sin(t)) > 0.72 else 'east' if math.cos(t) > 0 else 'west'
            if q in seats or q[1] > 57:
                continue
            seats.add(q)
            k.soft(q[0], f, q[1], '%s_stairs[facing=%s]' % ('spruce' if k.rng.random() > 0.08 else 'dark_oak', way)).set(q[0], S, q[1], 'gray_concrete')
    k.yard(X, cz + 4, 19, 1.8, seed=3)
    for b in range(cz + 8, 67):
        for a in range(-2, 3):
            if k.rng.random() < (0.95 if abs(a) < 2 else 0.5) - max(0, b - 60) * 0.08:
                k.set(X + a, S, b, 'red_terracotta' if (a + b) % 4 else 'red_concrete')
    for a, b in ((-13, 30), (13, 30)):
        for v in range(0, 9):
            k.set(X + a, f + v, b, RAIL if v else GREY)
        side = 1 if a < 0 else -1
        k.set(X + a, f + 9, b, GREY).set(X + a + side, f + 9, b + 1, BLACK).set(X + a, f + 9, b + 1, BLACK).set(X + a + side, f + 9, b + 2, LIT).set(X + a, f + 10, b, BLACK)


def studio_sign(k, S, X, f):
    """ON AIR, twice as high as the trees and lit. One goes in under it."""
    z0, z1, lo = 58, 63, S + 9
    lit, wide = set(), 0
    for glyph in (('.XX.', 'X..X', 'X..X', 'X..X', '.XX.'), ('X..X', 'XX.X', 'X.XX', 'X..X', 'X..X'), None, ('.XX.', 'X..X', 'XXXX', 'X..X', 'X..X'), ('XXX', '.X.', '.X.', '.X.', 'XXX'), ('XXX.', 'X..X', 'XXX.', 'X.X.', 'X..X')):
        if glyph is None:
            wide += 2
            continue
        lit |= {(wide + i, j) for j, row in enumerate(glyph) for i, q in enumerate(row) if q == 'X'}
        wide += len(glyph[0]) + 1
    wide -= 1
    w = wide * 2
    x0 = X - (w + 6) // 2 + 1
    x1 = x0 + w + 5
    k.fill(x0, lo, z0, x1, lo + 15, z1, GREY).fill(x0 + 1, lo + 1, z0 + 1, x1 - 1, lo + 14, z1 - 1, 'air')
    k.fill(x0, lo, z0, x1, lo, z1, STEEL).fill(x0, lo + 15, z0, x1, lo + 15, z1, STEEL)
    for a in (x0, x1):
        k.fill(a, lo, z0, a, lo + 15, z1, STEEL)
    k.fill(x0 + 1, lo + 1, z1, x1 - 1, lo + 14, z1, BLACK).fill(x0 + 1, lo + 1, z0, x1 - 1, lo + 14, z0, BLACK)
    for i, j in lit:
        for a in (0, 1):
            for b in (0, 1):
                k.set(x0 + 3 + i * 2 + a, lo + 12 - j * 2 - b, z1, LIT)
                k.set(x1 - 3 - i * 2 - a, lo + 12 - j * 2 - b, z0, LIT)
    # Lamps run round the frame. A few are out.
    for a in range(x0, x1 + 1, 2):
        for v in (lo, lo + 15):
            for d in (z0, z1):
                k.set(a, v, d, LIT if k.rng.random() > 0.12 else 'redstone_lamp')
    for v in range(lo + 1, lo + 15, 2):
        for a in (x0, x1):
            for d in (z0, z1):
                k.set(a, v, d, LIT if k.rng.random() > 0.12 else 'redstone_lamp')
    # Four legs. The one on the left has the way up in it.
    for a in (x0 + 2, x1 - 5):
        k.fill(a, S - 2, z0 + 1, a + 3, S, z1 - 1, ROCK).fill(a, f, z0 + 1, a + 3, lo - 1, z1 - 1, GREY)
        for v in range(f, lo, 3):
            k.fill(a, v, z0 + 1, a + 3, v, z1 - 1, STEEL)
    a = x0 + 2
    k.air(a + 1, f, z0 + 2, a + 2, lo + 1, z1 - 2).air(a + 3, f, z0 + 2, a + 3, f + 1, z0 + 3)
    k.ladder(a + 1, z0 + 3, f, lo + 1, 'east').fill(a, f, z0 + 3, a, lo - 1, z0 + 3, GREY).fill(a, lo, z0 + 3, a, lo + 1, z0 + 3, GREY)
    k.set(a + 2, lo, z0 + 3, GREY).set(a + 2, lo, z0 + 2, GREY).set(a + 1, lo, z0 + 2, GREY).set(a + 1, lo, z0 + 4, GREY).set(a + 2, lo, z0 + 4, GREY)
    # Inside it lives the one who changes the lamps, in case one goes out.
    y = lo + 1
    k.bed(x0 + 12, y, z1 - 1, 'east', 'red').set(x0 + 14, y, z1 - 1, 'barrel[facing=up]').set(x0 + 14, y + 1, z1 - 1, 'candle[candles=1,lit=true]')
    for i in range(6):
        k.set(x0 + 18 + i, y, z1 - 1, 'barrel[facing=north]' if i % 2 else 'spruce_planks').set(x0 + 18 + i, y + 1, z1 - 1, 'redstone_lamp') if i != 3 else None
    k.table(x0 + 28, y, z1 - 2, 2, 2, 'spruce', ('lantern', 'cake')).chair(x0 + 30, y, z1 - 1, 'east', 'spruce_stairs')
    for i in range(x0 + 34, x1 - 3, 3):
        k.set(i, y, z1 - 1, 'spruce_planks').set(i, y + 1, z1 - 1, 'redstone_lamp')
    k.loot(x1 - 3, y, z0 + 3, 'west', kind='barrel')
    k.note(x0 + 26, y, z0 + 2, 'Lamps', 'Lamps in the sign: 202.\nLamps changed since we came: none.', 'It has no wire. I have looked. I keep the spare ones dusted.', facing='south')
    for i in range(x0 + 8, x1 - 2, 9):
        k.set(i, lo + 14, z0 + 2, HANG)
    # The switch is under it. It is off.
    a0, off = X + 5, set(pixels('OFF')[0])
    k.fill(a0, f, z0 + 2, a0 + 16, f + 7, z0 + 3, 'white_concrete').fill(a0, S, z0 + 2, a0 + 16, S, z0 + 3, ROCK).fill(a0, f + 8, z0 + 2, a0 + 16, f + 8, z0 + 3, 'iron_block')
    for u, v in off:
        k.set(a0 + 5 + u, f + 6 - v, z0 + 3, BLACK).set(a0 + 15 - u, f + 6 - v, z0 + 2, BLACK)
    k.fill(a0 + 1, f + 1, z0 + 3, a0 + 3, f + 6, z0 + 3, 'light_gray_concrete').fill(a0 + 1, f + 1, z0 + 4, a0 + 3, f + 2, z0 + 4, 'smooth_quartz').fill(a0 + 1, f + 3, z0 + 4, a0 + 3, f + 3, z0 + 4, 'smooth_quartz_stairs[facing=north]')


def studio_lead(k, P, S, X, Z, f):
    road = s.spline([(X - 12, S + 1.6, Z - 5), (X - 19, S + 1, Z - 9), (X - 24, S + 1, Z), (X - 21, S + 1, Z + 14), (X - 25, S + 1, Z + 26)], 0.5)
    Q = s.space(0, 0, 0, 30, 14, 50)
    s.put(k, Q, s.along(Q, road)[0] - 1.35, BLACK, soft=True)
    k.yard(X, Z, 18, 1.6, seed=1).yard(X - 20, Z + 8, 7, 1.4, seed=5)
    k.dune(8, 8, 7, 6, 3).dune(52, 12, 6, 8, 3.6, 20).dune(53, 44, 5, 7, 2.6).dune(7, 48, 5, 5, 2)


# the Transmitter Floor

COPPER = 'waxed_copper_block'
GLOW = {'shroomlight': 3, 'ochre_froglight[axis=y]': 1}
TALL = [(0, 0.74), (0.06, 0.9), (0.16, 1.0), (0.48, 1.0), (0.58, 0.93), (0.68, 0.70), (0.82, 0.62), (0.91, 0.52), (0.97, 0.34), (1, 0.12)]
ROUND = [(0, 0.66), (0.08, 0.80), (0.22, 0.97), (0.42, 1.0), (0.58, 0.97), (0.74, 0.82), (0.87, 0.58), (0.95, 0.34), (1, 0.1)]
PAST = 13 / 360  # how far the tuning stands beside 41, in turns


def husk(k, d, x0, y0, z0, paint):
    """The outermost block of a shape and nothing behind it. It has no holes however steep the shape is."""
    full = np.pad(d <= 0, 1)
    deep = full.copy()
    for axis in range(3):
        deep &= np.roll(full, 1, axis) & np.roll(full, -1, axis)
    for a, b, c in np.argwhere((full & ~deep)[1:-1, 1:-1, 1:-1]):
        x, y, z = int(a) + x0, int(b) + y0, int(c) + z0
        block = paint(x, y, z) if callable(paint) else paint
        if block:
            k.set(x, y, z, block)


def towards(turn):
    return math.cos(TAU * turn), math.sin(TAU * turn)


class Hole:
    """A way through a wall that looks in any direction. side is half its width."""

    def __init__(self, cx, cz, turn, side, low, high, near=2.0):
        self.cx, self.cz, self.side, self.low, self.high, self.near = cx, cz, side, low, high, near
        self.dx, self.dz = towards(turn)

    def __call__(self, x, y, z):
        a = (x - self.cx) * self.dx + (z - self.cz) * self.dz
        b = abs((x - self.cx) * self.dz - (z - self.cz) * self.dx)
        sides = [b - self.side, y - self.high, self.low - y, self.near - a]
        return np.maximum.reduce(sides) if hasattr(b, 'shape') and np.ndim(b) else max(sides)


def valve(k, cx, cz, r, h, y0, foot, shape, digit, face, rise=2, lit=True, works=True, shift=None, silver=0.80, holes=(), bite=None):
    """A valve as high as a tower: a black foot, a bulb of glass that is silver at the top, its number and what glows in it. face is the turn it looks to and rise is how high over the foot the works begin."""
    x0, z0 = max(0, int(cx - r) - 6), max(0, int(cz - r) - 3)
    P = s.space(x0, y0, z0, min(104, int(cx + r) + 6), y0 + h + 3, min(104, int(cz + r) + 3))
    Q = slip(P, shift) if shift else P
    x, y, z = Q
    off = np.hypot(x - cx, z - cz)
    bulb = s.lathe(Q, (cx, y0 + foot, cz), (cx, y0 + h, cz), [(u, v * r) for u, v in shape])
    top = y0 + foot + (h - foot) * silver
    a, b = y0 + foot + rise, y0 + foot + (h - foot) * 0.62
    number, wide = pixels(digit)
    number = set(number)
    dx, dz = towards(face)
    high = round((a + b) / 2) + 6

    def glass(p, q, v):
        o = shift(q) if shift else 0
        u, w = p - cx - o, v - cz
        edge = min([m(p, q, v) for m in holes] + [9])
        if edge <= 0:
            return None
        if edge <= 1.2:
            return 'iron_block'
        if bite:
            e = bite(p, q, v)
            if e <= 0:
                return None
            if e < 1.1:
                return 'white_stained_glass'
        if u * dx + w * dz > 0 and q <= high and (math.floor((u * dz - w * dx) / 2 + wide / 2), (high - q) // 2) in number:
            return 'white_concrete'
        if q > top + 1.6 * math.sin(p * 1.3 + v) + 1.2 * math.sin(v * 1.9):
            return 'iron_block' if q > top + 2 else 'light_gray_stained_glass'
        return 'glass'
    husk(k, bulb, x0, y0, z0, glass)
    if foot:
        s.put(k, P, s.both(off - r * 0.86, y - y0 - foot, y0 - y), 'black_concrete')
        s.put(k, P, s.both(np.abs(y - y0 - max(0.6, foot - 1.4)) - 0.6, np.abs(off - r * 0.90) - 0.9), 'gold_block')
    s.put(k, P, s.both(off - 1.3, y - y0 - h - 2, y0 + h - 1.5 - y), 'iron_block')
    if works:
        w = r * 0.60
        for v in (a, b):
            s.put(k, P, s.both(off - w - 0.6, np.abs(y - round(v)) - 0.4), 'smooth_quartz')
        turn = (np.arctan2(z - cz, x - cx) / TAU - face) * 4
        gap = np.abs((turn + 0.5) % 1.0 - 0.5)
        s.put(k, P, s.both(np.abs(off - w * 0.86) - 0.6, y - b + 1, a + 1 - y, 0.27 - gap), lambda p, q, v: 'polished_deepslate' if (q - y0) % 4 == 0 else 'gray_concrete')
        s.put(k, P, s.both(off - w * 0.44, y - b + 1, a + 1 - y), GLOW if lit else 'coal_block', skin=1.2)
        for i in range(4):
            t = TAU * (face + (i + 0.5) / 4)
            for v in range(y0 + (foot or 1), int(y0 + h * 0.86)):
                k.soft(cx + (shift(v) if shift else 0) + w * 0.86 * math.cos(t), v, cz + w * 0.86 * math.sin(t), CHAIN)
    return P, bulb


def transmitter_floor(c):
    k = Raster(c.build('static_transmitter_floor', (105, 72, 105), 'the inside of the transmitter: a deck as wide as a field with valves on it as high as towers, still warm. The floor in the middle is the tuning dial and its needle '
                       'stands a hair past 41. The way down is under the biggest valve'), 14)
    C, S = 52, 14
    t_deck(k, C, S)
    t_under(k, C, S)
    t_gate(k, C, 92, S)
    t_wash(k, C + 30, C + 29, S)
    t_kitchen(k, C + 29, C - 30, S)
    t_dead(k, C - 29, C - 30, S)
    t_torn(k, C - 29, C + 30, S)
    t_coil(k, C + 40, C, S)
    t_plates(k, C, 15, S)
    t_iron(k, 12, C, S)
    t_leads(k, C, S)
    t_small(k, C, S)
    k.lair((C, S + 1, C), (C, S + 1, 92))
    return k.settle()


def t_deck(k, C, S):
    """The deck. Its middle is the dial: rings, a scale with the channels on it and a red needle."""
    ringed = ('white_concrete', 'gray_concrete', 'black_concrete', 'gray_concrete')
    marks = {}
    for text, turn in (('41', 0.25), ('42', 0.5), ('43', 0.75), ('40', 0.0)):
        lit, wide = pixels(text)
        dx, dz = towards(turn)
        for i, j in lit:
            u = i - (wide - 1) / 2
            marks[round(C + dx * (25.6 - j) - dz * u), round(C + dz * (25.6 - j) + dx * u)] = BLACK
    nx, nz = towards(0.25 + PAST)
    for x in range(105):
        for z in range(105):
            r = math.hypot(x - C, z - C)
            a = math.atan2(z - C, x - C) / TAU % 1.0
            if r < 29.6:
                along, beside = (x - C) * nx + (z - C) * nz, abs((x - C) * nz - (z - C) * nx)
                tick = min(a * 80 % 1.0, 1 - a * 80 % 1.0) * TAU / 80 * r < 0.5
                long = min(a * 16 % 1.0, 1 - a * 16 % 1.0) * TAU / 16 * r < 0.6
                if along > 5.6 and beside < (0.8 if along < 25.5 else 0.5) and r < 27.4:
                    block = 'red_concrete'
                elif r < 18.4:
                    block = 'iron_block' if r < 2.5 or 4.6 < r < 5.6 else BLACK if r < 4.7 else ringed[int(r // 3) % 4]
                elif r < 27.6:
                    block = marks.get((x, z)) or (BLACK if tick and r < 19.6 or long and r < 21.4 else 'white_concrete')
                else:
                    block = 'cyan_concrete'
            elif r < 50.5 + 1.4 * math.sin(TAU * 5 * a) + 0.9 * math.sin(TAU * 11 * a + 2):
                block = 'smooth_stone' if r < 30.8 else 'iron_block' if x % 8 == 0 and z % 8 == 0 else 'polished_deepslate' if (x // 8 + z // 8) % 2 else 'gray_concrete'
            else:
                continue
            k.set(x, S, z, block).set(x, S - 1, z, GREY if r > 48 else ROCK).set(x, S - 2, z, 'gray_concrete')


def t_under(k, C, S):
    """What is on the other side of the deck: the tuning, tied down, and four beds in resistors."""
    P = s.space(8, 2, 28, 100, 11, 96)
    x, y, z = P
    off = np.hypot(x - C, z - C)
    ax, az, bx, bz = C - 29.0, C + 30.0, C - 10.0, C + 10.0
    t = np.clip(((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)
    west = np.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az)) - 2.6
    east = np.maximum(np.abs(z - C) - 2.4, np.abs(x - C - 26) - 12)
    ends = np.minimum(np.hypot(x - ax, z - az) - 4.4, np.hypot(x - C - 40, z - C) - 5.4)
    plan = np.minimum.reduce([off - 19.6, west, east, ends])
    s.put(k, P, s.both(plan - 1.2, 2.5 - y), lambda a, b, d: 'polished_deepslate' if b == 3 else {'gray_concrete': 5, 'light_gray_concrete': 1} if b % 4 else 'light_gray_concrete')
    s.put(k, P, s.both(plan, 3.5 - y), 'air')
    # The knob hangs on the shaft of the needle.
    ang = np.arctan2(z - C, x - C) / TAU
    rim = 6.3 + 0.5 * np.sign(np.sin(TAU * 20 * ang))
    s.put(k, P, s.both(off - rim, y - 8.4, 4.6 - y), BLACK)
    s.put(k, P, s.both(off - 4.4, y - 9.4, 8 - y), 'gold_block')
    s.put(k, P, s.both(off - 1.3, 8 - y), 'iron_block')
    nx, nz = towards(0.25 + PAST)
    for i in range(3, 15):
        q = i * 0.5
        a, b = round(C + nx * q), round(C + nz * q)
        for v in range(4, 10):
            if not k.empty(a, v, b) and k.empty(a, v + 1, b) or q > 5.6 and not k.empty(a, v, b):
                k.set(a, v, b, 'white_concrete')
    for i, j in pixels('41')[0]:
        k.set(C - 3 + i, 3, C + 14 - j, 'white_concrete')
    k.fill(C, 3, C + 8, C, 3, C + 9, 'white_concrete')
    for a in (-1, 1):
        for b in (-1, 1):
            X, Z = C + a * 10, C + b * 10
            k.fill(X, 4, Z, X, 11, Z, 'iron_block').set(X, 3, Z, 'light_gray_concrete')
            for v in (5, 7):
                s.thread(k, [(X - a, v, Z), (C + a * 5, v, C + b * 5)], CHAIN)
    # The beds. The bands on the wall say whose is whose.
    for i, turn in enumerate((0.54, 0.68, 0.82, 0.95)):
        dx, dz = towards(turn)
        M = (C + dx * 15.4, 5.6, C + dz * 15.4)
        a, b = [(M[0] - dz * q, M[1], M[2] + dx * q) for q in (-5.2, 5.2)]
        bands = {2: 'yellow_concrete', 3: 'brown_concrete' if i != 2 else 'red_concrete', 5: BLACK, 8: 'gold_block'}
        s.put(k, P, s.both(s.lathe(P, a, b, [(0, 3.0), (0.12, 3.7), (0.25, 3.7), (0.35, 3.3), (0.65, 3.3), (0.75, 3.7), (0.88, 3.7), (1, 3.0)]), 3.5 - y),
              lambda p, q, v: bands.get(int(math.floor((p - M[0]) * -dz + (v - M[2]) * dx + 5.2)), 'white_terracotta'))
        s.put(k, P, s.both(s.lathe(P, a, b, [(0, 0), (0.1, 0), (0.1, 2.4), (0.9, 2.4), (0.9, 0), (1, 0)]), 3.5 - y), 'air')
        s.put(k, P, np.maximum(Hole(C, C, turn, 1.3, 3.5, 6.6, 8)(x, y, z), off - 15.4), 'air')
        long = abs(dx) > abs(dz)
        k.bed(round(M[0] + dx - (0 if long else 2)), 4, round(M[2] + dz - (2 if long else 0)), 'south' if long else 'east', ('yellow', 'orange', 'red', 'yellow')[i])
        n = round(M[0] - dz * 3.2), round(M[2] + dx * 3.2)
        free(k, n[0], 4, n[1], 'barrel[facing=up]')
        free(k, n[0], 5, n[1], 'candle[candles=2,lit=true]')
    # Looms along the ceiling and the wall, in the colours they were drawn in.
    for tint, turn in (('red', 0.05), ('yellow', 0.13), ('blue', 0.2), ('lime', 0.28), ('white', 0.46), ('magenta', 0.33)):
        dx, dz = towards(turn)
        line = s.spline([(C + dx * 20, 10.4, C + dz * 20), (C + dx * 13 + dz * 3, 10.6, C + dz * 13 - dx * 3), (C + dx * 7 - dz * 2, 10.3, C + dz * 7 + dx * 2), (C + dx * 1.5, 10.8, C + dz * 1.5)], 0.6)
        s.put(k, P, s.along(P, line)[0] - 0.8, tint + '_concrete', soft=True)
    for i, tint in enumerate(('red', 'white', 'blue')):
        for a in range(C + 19, C + 35):
            k.set(a, 5 + i, C - 3, tint + '_concrete')
    for a, b in ((14, 6), (14, -6), (-8, 15), (6, 16), (-15, 6), (0, -9), (-20, 21), (26, 0), (33, 0)):
        k.soft(C + a, 11, C + b, HANG)
    for a, b in ((8, 0), (-8, 0), (4, -8), (-4, -8), (5, 9), (-5, 10), (14, 0), (-14, 0), (0, 16), (11, -13), (-11, -13), (20, 0), (30, 0), (-16, 17), (-24, 25), (13, 12), (-13, 9)):
        k.set(C + a, 12, C + b, LIT)
    k.loot(C - 8, 4, C, 'east')
    k.note(C + 3, 4, C + 9, 'Tuning', 'It moved. Only a hair. We tied it down and have not breathed near it since.', 'Nobody says who knocked it. Everything that comes twice comes from here.', facing='south')


def t_gate(k, X, Z, S):
    """The biggest of them. One goes down in it, or up."""
    f = S + 1
    valve(k, X, Z, 11.4, 50, S, 0, TALL, '1', 0.75, 13, holes=[Hole(X, Z, 0.75, 3.3, S - 1, S + 7.3)])
    for x in range(X - 13, X + 14):
        for z in range(Z - 13, min(105, Z + 13)):
            r, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X) / TAU
            if r < 10.6 and not k.empty(x, S, z):
                k.set(x, S, z, 'gold_block' if 7.4 < r < 9.6 and a * 9 % 1.0 < 0.22 else 'smooth_quartz' if r > 7.4 else 'polished_deepslate' if (x + z) % 2 else 'gray_concrete')
    k.fill(X - 2, S, Z - 12, X + 2, S, Z - 6, 'cyan_concrete')
    sweep(k, X, Z, 0.90, 1.62, lambda t: 6.3 + 2.1 * min(1, t * 4), f, S + 14, 1.9, 'smooth_stone_slab', RAIL, clear=3)
    # Between the plates, beside the heater.
    y = S + 14
    k.ladder(X + 3, Z + 4, y, S + 31, 'west', 'gray_concrete')
    k.set(X - 4, y, Z - 3, 'dark_oak_stairs[facing=west]').set(X - 4, y, Z + 3, 'barrel[facing=up]').set(X - 4, y + 1, Z + 3, 'decorated_pot')
    k.note(X + 4, y, Z - 3, 'Valve 1', 'Warm. Do not lean on it.', 'Somebody leaned on it. See the other side.', facing='north')
    k.set(X + 1, y + 1, Z + 3, 'black_wool').set(X + 1, y, Z + 3, 'black_wool').set(X, y + 1, Z + 3, 'black_wool')
    # Under the silver.
    y = S + 32
    k.set(X, y, Z - 3, 'dark_oak_stairs[facing=south]').set(X + 1, y, Z - 3, 'barrel[facing=up]').set(X + 1, y + 1, Z - 3, 'candle[candles=1,lit=true]')
    k.loot(X - 4, y, Z + 1, 'east')
    k.note(X - 2, y, Z - 3, 'The Silver', 'They burnt the last of the air off in here, so that nothing would stand between the signal and the wire. That is what the silver is.', 'It is very quiet. I can hear the carrier hold.', facing='south')
    # By the way down.
    k.loot(X - 6, f, Z + 1, 'east').loot(X, f, Z + 6, 'north')
    k.stand(X - 5, f, Z - 4, yaw=180, look='scanline')
    k.note(X - 6, f, Z - 2, 'Please Stand By', 'We are the last thing on this channel. We said please stand by and then there was nobody left to be asked.',
           'We have said it so often that it is the programme now. The carrier is the part that holds still while the rest of us talk. Nobody is talking. It holds anyway.', facing='east')


def t_wash(k, X, Z, S):
    """A valve to dry the washing in, with the spare ones in its foot."""
    f, y = S + 1, S + 6
    valve(k, X, Z, 9.0, 40, S, 5, ROUND, '3', 0.62, 9, holes=[Hole(X, Z, 0.75, 1.6, S + 5.5, S + 9.4)])
    k.flight(X - 1, f, Z - 13, 'south', 5, 3, 'polished_blackstone_stairs', GREY)
    k.fill(X - 1, S + 5, Z - 8, X + 1, S + 5, Z - 6, BLACK)
    for a in range(-5, 6):
        for b in range(-5, 6):
            if math.hypot(a, b) < 5.4 and k.empty(X + a, y, Z + b):
                k.set(X + a, S + 5, Z + b, 'white_concrete' if (a + b) % 2 else 'light_gray_concrete')
    for b, row in ((-2, ('white', 'white', None, 'light_blue')), (1, ('red', None, 'gray', 'gray')), (4, ('yellow', 'white', None))):
        for a in range(-5, 6):
            if k.empty(X + a, y + 5, Z + b):
                k.set(X + a, y + 5, Z + b, 'iron_chain[axis=x]')
        for i, tint in enumerate(row):
            if tint:
                k.set(X - 3 + i * 2, y + 4, Z + b, tint + '_wool')
                if tint in ('white', 'gray'):
                    k.set(X - 3 + i * 2, y + 3, Z + b, tint + '_wool')
    k.set(X - 4, y, Z + 1, 'barrel[facing=up]').set(X + 4, y, Z, 'water_cauldron[level=2]')
    k.note(X + 2, y, Z - 4, 'Drying Room', 'Socks left. Shirts right. Nothing on the glass.', 'Whoever dried a fish in here has until Friday to say so.', facing='north')
    # The store.
    k.disc(X, S, Z, 6.4, 'smooth_stone')
    k.drum(X, f, S + 4, Z, 6.0, BLACK, inside='air')
    k.air(X - 9, f, Z - 1, X - 5, f + 2, Z + 1)
    for a, b in ((-4, -4), (-2, -5), (0, -5), (2, -5), (4, -4), (5, -2), (5, 0), (5, 2), (4, 4), (2, 5), (0, 5), (-2, 5), (-4, 4)):
        if k.empty(X + a, f, Z + b):
            k.set(X + a, f, Z + b, 'dark_oak_planks').set(X + a, f + 1, Z + b, ('decorated_pot', 'lantern', 'soul_lantern', 'lantern')[(a * 3 + b) % 4])
    k.set(X, f + 3, Z, HANG)


def t_kitchen(k, X, Z, S):
    """Valve 2 heats the soup."""
    y = S + 2
    valve(k, X, Z, 10.0, 34, S, 1, ROUND, '2', 0.372, 9, holes=[Hole(X, Z, 0.372, 2.1, S + 1.5, S + 5.6)])
    for a in range(-8, 9):
        for b in range(-8, 9):
            r = math.hypot(a, b)
            if r < 7.6 and not k.empty(X + a, S + 1, Z + b):
                k.set(X + a, S + 1, Z + b, 'bricks' if r < 2.4 else 'white_concrete' if (a + b) % 2 else 'light_gray_concrete')
            if 4.7 < r < 6.6 and k.empty(X + a, y, Z + b) and not (a < 1 and b > -1):
                i = (a * 5 + b * 3) % 7
                k.set(X + a, y, Z + b, ('smoker[facing=west]', 'barrel[facing=up]', 'smooth_stone', 'smooth_stone', 'crafting_table', 'smooth_stone', 'barrel[facing=up]')[i])
                if i not in (0, 4):
                    free(k, X + a, y + 1, Z + b, ('decorated_pot', 'cake', 'light_gray_carpet', 'flower_pot', 'brown_carpet', 'potted_red_mushroom', 'candle[candles=3,lit=true]')[(a + b * 2) % 7])
    # The heater comes down through the plate as far as the pot.
    for v in range(S + 6, S + 11):
        k.set(X, v, Z, 'shroomlight')
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if v > S + 7 and (v + a + 2 * b) % 2:
                k.set(X + a, v, Z + b, 'shroomlight')
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        k.fill(X + a, y + 1, Z + b, X + a, S + 9, Z + b, CHAIN).set(X + a, y, Z + b, 'dark_oak_planks')
    k.fill(X - 1, y + 1, Z, X + 1, y + 1, Z, 'iron_block').fill(X, y + 1, Z - 1, X, y + 1, Z + 1, 'iron_block').set(X, y + 1, Z, 'water_cauldron[level=3]').set(X, y + 2, Z, 'light[level=12]')
    for a, b, way in ((-3, -3, 'west'), (-4, 0, 'west'), (0, 4, 'south'), (3, 3, 'south')):
        k.set(X + a, y, Z + b, 'spruce_stairs[facing=%s]' % way)
    k.loot(X + 3, y, Z - 3, 'west', kind='barrel')
    k.note(X - 1, y, Z - 4, 'Soup', 'Valve 2 is at its best from six to eight. Put the pot under it and wait for the orange to go yellow.', 'When the carrier drops, so does the boil. Eat on the beat.', facing='south')


def t_dead(k, X, Z, S):
    """The one that went. Four of them moved in."""
    hits = ((4.5, 9, 7.5, 5.4), (8, 14, 3.5, 5.0), (1.5, 18.5, 8.5, 4.2), (7.5, 5.5, 6.5, 3.6))

    def bite(p, q, v):
        n = 0.9 * math.sin(p * 1.7 + q) + 0.9 * math.sin(v * 1.9 - q * 0.8)
        return min(math.dist((p - X, q - S, v - Z), h[:3]) - h[3] for h in hits) + n
    valve(k, X, Z, 10.0, 32, S, 1, ROUND, '4', 0.128, works=False, silver=0.92, bite=bite)
    y = S + 2
    P = s.space(X - 12, S, Z - 12, X + 12, S + 32, Z + 12)
    px, py, pz = P
    bulb = s.lathe(P, (X, S + 1, Z), (X, S + 32, Z), [(u, v * 10.0) for u, v in ROUND])
    k.disc(X, S + 1, Z, 6.4, 'spruce_planks')
    for v in (8, 15):
        s.put(k, P, s.both(bulb + 1.2, np.abs(py - S - v) - 0.4, (px - X) * 0.62 + (pz - Z) * 0.78 - 3.4), 'spruce_planks')
        for a in range(-9, 10):
            for b in range(-9, 10):
                if 2.4 < a * 0.62 + b * 0.78 <= 3.4 and k.get(X + a, S + v, Z + b) == 'spruce_planks':
                    k.set(X + a, S + v + 1, Z + b, 'spruce_fence')
    k.ladder(X - 3, Z - 5, y, S + 16, 'south', 'spruce_planks')
    # A patch on the draughty side.
    for a in range(-10, -3):
        for v in range(17, 26):
            for b in range(-10, 11):
                wide = 5 - abs(v - 21) * 0.4
                if k.get(X + a, S + v, Z + b) == 'glass' and abs(b - 1) < wide:
                    k.set(X + a, S + v, Z + b, 'black_wool' if abs(b - 1) > wide - 1.6 and v % 2 else 'white_wool')
    for a, b, v, tint in ((-5, -1, 9, 'cyan'), (-5, 2, 9, 'red'), (-4, -2, 16, 'yellow'), (-4, 2, 16, 'white')):
        k.bed(X + a, S + v, Z + b, 'west', tint)
        free(k, X + a - 1, S + v, Z + b + 1, 'barrel[facing=up]')
        free(k, X + a - 1, S + v + 1, Z + b + 1, 'candle[candles=1,lit=true]')
    k.table(X - 1, y, Z - 1, 2, 2, 'spruce', ('lantern', 'cake')).chair(X - 2, y, Z - 1, 'west', 'spruce_stairs').chair(X + 1, y, Z, 'east', 'spruce_stairs')
    k.stove(X - 5, y, Z + 1, 'east', 5)
    for a, b in ((-4, -3), (-4, 3), (0, -5), (3, -4)):
        free(k, X + a, y, Z + b, ('barrel[facing=up]', 'crafting_table', 'barrel[facing=south]')[(a + b) % 3])
    k.set(X - 1, S + 7, Z - 2, HANG).set(X - 2, S + 14, Z - 2, HANG)
    k.loot(X - 3, S + 16, Z + 5, 'north', kind='barrel')
    k.note(X + 1, y, Z - 4, 'Valve 4', 'It went in the second week with a noise like a spoon. We swept for two days. Then we moved in.', 'It is the only one that is not hot. It is also the only one with a draught.', facing='south')
    # What nobody swept.
    for a, b, h in ((11, 9, 3), (13, 5, 2), (8, 13, 2), (14, 11, 4), (5, 12, 1), (12, 14, 1), (16, 8, 1), (10, 16, 2)):
        for v in range(h):
            k.soft(X + a, S + 1 + v, Z + b, 'white_stained_glass' if v < h - 1 else 'glass_pane')


def t_torn(k, X, Z, S):
    """The one that came through twice. The stair to the other side of the deck is in its foot."""
    f = S + 1

    def rows(v):
        h = v - S
        return 0 if h < 11 else 4 if h < 17 else -2 if h < 24 else 5 if h < 29 else -1 if h < 37 else 3
    P, bulb = valve(k, X, Z, 8.4, 42, S, 5, TALL, '5', 0.88, 2, shift=rows)
    x, y, z = P
    echo(k, P, s.join(bulb, s.both(np.hypot(x - X, z - Z) - 7.2, y - S - 5, S - y)), -13, lambda v: v % 2 == 0 and v > S, keep=lambda a, b, d: a >= 0)
    k.disc(X, S, Z, 6.2, 'smooth_stone').drum(X, f, S + 4, Z, 6.0, BLACK, inside='air')
    k.air(X - 1, f, Z - 9, X + 1, f + 2, Z - 5).fill(X - 2, f, Z - 7, X - 2, f + 3, Z - 7, 'gold_block').fill(X + 2, f, Z - 7, X + 2, f + 3, Z - 7, 'gold_block').fill(X - 2, f + 3, Z - 7, X + 2, f + 3, Z - 7, 'gold_block')
    winding(k, X, Z, 4, S, 'smooth_stone', 'light_gray_concrete', (6 - 21) % 8)
    for a, b in ((-4, -2), (-4, -1), (4, -2), (4, 1), (3, 3), (-3, 3)):
        free(k, X + a, f, Z + b, 'barrel[facing=up]' if (a + b) % 2 else 'gray_concrete')
        free(k, X + a, f + 1, Z + b, 'lantern' if a > 0 else 'soul_lantern')
    k.note(X - 3, f, Z - 4, 'Valve 5', 'It is in two places. We put one lamp on it and it shows twice.', 'Do not use the stair in the other one.', facing='south')


def t_coil(k, X, Z, S):
    """The coil. The stair goes up inside it from under the deck to the lead that goes out."""
    top = S + 42
    P = s.space(X - 14, S - 11, Z - 14, 104, S + 50, Z + 14)
    x, y, z = P
    off, ang = np.hypot(x - X, z - Z), np.arctan2(z - Z, x - X) / TAU
    s.put(k, P, s.both(off - 7.0, y - top + 0.5, S + 0.5 - y), lambda a, b, d: 'dark_oak_planks' if (b - S) % 6 == 0 else 'brown_terracotta', skin=1.7)
    s.put(k, P, s.both(off - 5.4, y - top - 1, 3.5 - y), 'air')
    turn = ((y - S) / 3.0 - ang) % 1.0
    s.put(k, P, s.both(np.abs(off - 7.8) - 1.0, np.abs(turn - 0.5) - 0.32, y - S - 39, S + 3.5 - y), COPPER)
    s.put(k, P, s.both(np.abs(off - 7.6) - 2.3, np.abs(y - S - 1.9) - 1.0), 'dark_oak_planks')
    s.put(k, P, s.both(np.abs(off - 7.6) - 2.3, np.abs(y - top + 0.9) - 1.3), lambda a, b, d: 'dark_oak_planks' if b < top else 'spruce_planks')
    s.put(k, P, s.both(off - 1.3, y - top - 13, 3.5 - y), BLACK)
    s.put(k, P, s.both(off - 2.0, np.abs(np.abs(y - top - 9.5) - 3.5) - 1.0), 'gold_block')
    helix(k, X, Z, 2.0, 5.0, 4, top + 0.99, 'dark_oak_slab', 0.84, 8)
    door = Hole(X, Z, 0.5, 1.6, S + 0.5, S + 4.4, 4.6)(x, y, z)
    s.put(k, P, s.both(door - 1.1, off - 9.9, 5.2 - off), 'iron_block')
    s.put(k, P, np.maximum(door, off - 11), 'air')
    k.fill(X - 9, S, Z - 1, X - 5, S, Z + 1, 'smooth_stone')
    for v in range(6, top - 2, 6):
        a, b = towards(v * 0.173)
        if v < S - 3 or v > S + 4:
            k.set(round(X + a * 5.9), v + 2, round(Z + b * 5.9), LIT)
    # The gallery.
    for a in range(-10, 11):
        for b in range(-10, 11):
            r = math.hypot(a, b)
            if not 0 <= X + a < 105 or k.empty(X + a, top, Z + b):
                continue
            if r > 8.9 or 5.3 < r < 6.2 and not (abs(a) < 2 and b < 0):
                k.set(X + a, top + 1, Z + b, 'dark_oak_fence')
    k.set(X + 8, top + 1, Z - 2, 'barrel[facing=up]').set(X + 8, top + 2, Z - 2, LAMP).set(X - 7, top + 1, Z + 2, 'dark_oak_stairs[facing=east]').set(X - 7, top + 1, Z + 4, 'barrel[facing=up]').set(X - 7, top + 2, Z + 4, LAMP)
    k.loot(X + 7, top + 1, Z + 3, 'west')
    k.note(X - 7, top + 1, Z - 2, 'Lead Out', 'This is where it leaves. Twelve turns of copper, then the wire, then everybody.', 'I counted the turns again today. Thirteen.', facing='east')


def t_plates(k, X, Z, S):
    """The condenser: one row of half rounds that stands still and one that turns between them. What they sent is kept in the gaps."""
    f = S + 1
    P = s.space(X - 18, S, 0, X + 18, S + 34, 34)
    x, y, z = P
    ay, az = S + 14.5, Z
    r, a = np.hypot(y - ay, z - az), np.degrees(np.arctan2(y - ay, z - az))
    for i in range(-3, 4):
        at = X + i * 4
        s.put(k, P, s.both(r - 13.4, y - ay - 0.5, np.abs(x - at) - 0.4), lambda p, q, v: 'light_gray_concrete' if (q + v) % 5 else 'smooth_stone')
        if i < 3:
            lean = np.abs((a - 118 + 180) % 360 - 180) - 90
            s.put(k, P, s.both(r - 12.4, lean * r / 57.3, np.abs(x - at - 2) - 0.4), COPPER)
    s.put(k, P, s.both(r - 1.6, np.abs(x - X) - 15.4), 'iron_block')
    for side in (-1, 1):
        half = 11.5 - 0.35 * np.maximum(0, y - S - 4)
        s.put(k, P, s.both(np.abs(x - X - 14.6 * side) - 1.0, np.abs(z - az) - half, y - S - 18), 'gray_concrete')
        s.put(k, P, s.both(np.abs(x - X - 14.6 * side) - 1.2, np.abs(np.abs(z - az) - half) - 0.8, y - S - 18), 'polished_deepslate')
    k.air(X - 16, f, Z - 1, X + 16, f + 3, Z + 1)
    for i in range(-3, 3):
        a = X + i * 4 + 2
        for b in range(-5, 6):
            for v in range(4 if i and abs(b) > 1 else 0):
                if k.empty(a, f + v, Z + b):
                    k.set(a, f + v, Z + b, 'dark_oak_planks' if abs(b) == 5 and v % 2 else 'bookshelf' if (v + b + i) % 5 else 'barrel[facing=%s]' % ('south' if b < 0 else 'north'))
        if i % 2:
            k.set(a, f + 5, Z, LIT)
    k.note(X + 1, f, Z - 3, 'Kept Programmes', 'Everything we sent is kept between the plates, so that it stays flat.', 'This gap is for what we will send next. It is very clean.', facing='south')
    k.loot(X + 3, f, Z + 4, 'north', kind='barrel')


def t_iron(k, X, Z, S):
    """The transformer: a black block of sheets with copper round its waist. The crew lived in the hum."""
    f = S + 1
    P = s.space(0, S, Z - 16, X + 14, S + 32, Z + 16)
    s.put(k, P, s.box(P, (X, S + 13, Z), (8.4, 13.4, 12.4), 0.4), lambda a, b, d: BLACK if d % 2 else 'polished_blackstone')
    s.put(k, P, s.box(P, (X, S + 13, Z), (10.4, 7.4, 7.0), 2.0) + 1.1 * (np.round(P[1]) % 2), COPPER)
    for v0, v1 in ((1, 5), (7, 12), (14, 24)):
        k.air(X - 6, S + v0, Z - 10, X + 6, S + v1, Z + 10)
    k.fill(X - 6, S, Z - 10, X + 6, S, Z + 10, 'spruce_planks').fill(X - 6, S + 6, Z - 10, X + 6, S + 6, Z + 10, 'dark_oak_planks').fill(X - 6, S + 13, Z - 10, X + 6, S + 13, Z + 10, 'dark_oak_planks')
    # The way in is under the copper.
    k.air(X + 6, f, Z - 1, X + 11, f + 2, Z + 1).fill(X + 7, S, Z - 1, X + 10, S, Z + 1, 'smooth_stone')
    for b in (-2, 2):
        k.fill(X + 9, f, Z + b, X + 9, f + 3, Z + b, 'waxed_cut_copper').set(X + 10, f + 3, Z + b, 'waxed_cut_copper').set(X + 10, f + 2, Z + b, HANG)
    k.fill(X + 9, f + 3, Z - 1, X + 9, f + 3, Z + 1, 'waxed_cut_copper')
    for rows, bs in (((3, 4, 9, 10, 16, 17, 18, 22, 23), (-9, -8, 8, 9)), ((22, 23), (-4, 0, 4))):
        for b in bs:
            for v in rows:
                for a in (-1, 1):
                    k.set(X + a * 8, S + v, Z + b, 'yellow_stained_glass').set(X + a * 7, S + v, Z + b, 'air')
    # The stairs.
    winding(k, X - 5, Z - 9, f, S + 6, 'dark_oak', 'dark_oak_wood[axis=y]', (1 - 11) % 8)
    winding(k, X - 5, Z + 9, S + 7, S + 13, 'dark_oak', 'dark_oak_wood[axis=y]', (0 - 13) % 8)
    # Eight sat here.
    k.table(X - 2, f, Z - 1, 3, 7, 'spruce', ('lantern', 'cake', 'light_gray_carpet', 'decorated_pot'))
    for i in range(4):
        k.set(X - 3, f, Z - 1 + i * 2, 'spruce_stairs[facing=west]').set(X + 1, f, Z - 1 + i * 2, 'spruce_stairs[facing=east]')
    k.stove(X + 5, f, Z - 8, 'west', 4)
    for b in range(-6, -2):
        k.set(X - 6, f, Z + b, 'barrel[facing=east]' if b % 2 else 'smooth_stone').set(X - 6, f + 2, Z + b, 'dark_oak_slab[type=top]')
        free(k, X - 6, f + 1, Z + b, ('decorated_pot', 'candle[candles=2,lit=true]', 'flower_pot')[b % 3])
    for b in range(3, 10):
        k.set(X + 6, f + 2, Z + b, 'dark_oak_fence')
        if b % 2 == 0:
            k.set(X + 6, f + 1, Z + b, ('blue_wool', 'gray_wool', 'yellow_wool')[b % 3])
    k.note(X + 4, f, Z + 4, 'House Rules', 'It hums. After a week you will hum too. Please hum the same note.', 'Beds one to four are in Valve 4. Beds five to eight are under the deck. The bands on the wall say which is yours.', facing='west')
    k.loot(X - 6, f, Z + 8, 'east', kind='barrel')
    # The desk.
    y = S + 7
    k.desk(X + 4, y, Z + 3, 'west', 3, 'dark_oak', ('lantern', 'light_gray_carpet'))
    for b in (-6, -4, -2, 0, 6):
        k.fill(X + 6, y, Z + b, X + 6, y + 2, Z + b, 'bookshelf').set(X + 6, y + 3, Z + b, 'dark_oak_slab[type=bottom]')
    for b in range(-5, 4, 2):
        k.set(X - 6, y, Z + b, 'note_block').set(X - 6, y + 1, Z + b, 'lever[face=floor,facing=east]').set(X - 6, y + 2, Z + b, 'iron_block').set(X - 6, y + 3, Z + b, 'lime_concrete' if b != -1 else 'red_concrete')
    k.note(X + 1, y, Z - 1, 'Transmitter Log', 'Power up 06:00.\nPower down: see tomorrow.', 'See tomorrow.', 'See tomorrow.', facing='west')
    # The core, where it comes from.
    y = S + 14
    k.fill(X - 1, y, Z - 2, X + 1, y + 10, Z + 2, 'polished_blackstone')
    for v in range(1, 9):
        k.ring(X - 2, y + v, Z - 3, X + 2, y + v, Z + 3, COPPER if v % 3 else 'waxed_cut_copper')
    for a, b in ((-5, -8), (4, -8), (4, 7)):
        free(k, X + a, y, Z + b, 'white_wool')
        free(k, X + a + 1, y, Z + b, 'white_wool')
        free(k, X + a, y, Z + b + 1, 'light_gray_wool')
    k.loot(X + 5, y, Z, 'west', kind='barrel')
    for v, a, b in ((5, 0, -6), (5, 3, 8), (12, 0, -7), (12, 1, 6), (24, 0, -6), (24, 0, 6)):
        k.soft(X + a, S + v, Z + b, HANG)
    for v in (6, 13):
        for a, b in ((-4, -4), (4, -4), (-4, 4), (4, 4), (3, 9)):
            k.set(X + a, S + v, Z + b, LIT)
    k.ladder(X + 6, Z - 6, y, S + 27, 'west', BLACK)
    for a in range(-8, 9):
        for b in range(-12, 13):
            if (abs(a) == 8 or abs(b) == 12) and (a + b) % 2 == 0 and not k.empty(X + a, S + 26, Z + b):
                k.set(X + a, S + 27, Z + b, 'polished_blackstone_wall')


def t_leads(k, C, S):
    """The leads from cap to cap, as thick as a man."""
    caps = [((C, S + 51, 92), (C + 30, S + 41, C + 29), 'red'), ((C + 30, S + 41, C + 29), (C + 40, S + 55, C), 'yellow'), ((C + 40, S + 55, C), (C + 29, S + 35, C - 30), 'blue'), ((C + 29, S + 35, C - 30), (C + 14, S + 18, 15), 'lime'),
            ((C - 14, S + 18, 15), (C - 29, S + 33, C - 30), 'magenta'), ((C - 29, S + 33, C - 30), (12, S + 27, C - 9), 'white'), ((12, S + 27, C + 9), (C - 26, S + 43, C + 30), 'cyan'), ((C - 26, S + 43, C + 30), (C, S + 51, 92), 'black')]
    for a, b, tint in caps:
        line = s.sag(a, b, 7, 24)
        Q = s.span(line, 2, (105, 72, 105))
        s.put(k, Q, s.along(Q, line)[0] - 0.95, tint + '_concrete', soft=True)


def t_small(k, C, S):
    """What stands between the big ones: resistors one walks in under, cans and the snow that blew in."""
    f = S + 1
    for turn, r, half in ((0.068, 42, 4.6), (0.932, 42, 4.6), (0.428, 43, 5.2), (0.572, 43, 5.2)):
        dx, dz = towards(turn)
        M = (C + dx * r, S + 10.0, C + dz * r)
        a, b = [(M[0] - dz * q, M[1], M[2] + dx * q) for q in (-half, half)]
        Q = s.space(max(0, int(M[0]) - 12), S, int(M[2]) - 12, min(104, int(M[0]) + 12), S + 14, int(M[2]) + 12)
        for e in (a, b):
            s.put(k, Q, s.limb(Q, (e[0], S, e[2]), e, 0.75), 'light_gray_concrete')
        s.put(k, Q, s.limb(Q, a, b, 0.75), 'light_gray_concrete')
        n = half - 1.0
        u, v = [(M[0] - dz * q, M[1], M[2] + dx * q) for q in (-n, n)]
        bands = {1: 'yellow_concrete', 2: 'brown_concrete', 4: BLACK, 6: 'gold_block'}
        s.put(k, Q, s.lathe(Q, u, v, [(0, 1.6), (0.14, 2.5), (0.28, 2.5), (0.38, 2.1), (0.62, 2.1), (0.72, 2.5), (0.86, 2.5), (1, 1.6)]), lambda p, q, w: bands.get(int(math.floor(((p - M[0]) * -dz + (w - M[2]) * dx + n) * 7.6 / (2 * n))), 'white_terracotta'))
    for i, (x, z, r, h) in enumerate(((71, 95, 2.4, 9), (74, 92, 1.8, 6), (32, 95, 2.4, 11), (37, 92, 1.6, 5), (33, 33, 1.7, 5), (70, 31, 1.8, 6), (96, 38, 2.4, 8), (97, 66, 2.6, 7), (8, 34, 2.2, 7), (7, 69, 2.5, 10))):
        Q = s.space(int(x - r) - 2, S, int(z - r) - 2, min(104, int(x + r) + 2), S + h + 2, min(104, int(z + r) + 2))
        qx, qy, qz = Q
        s.put(k, Q, s.both(np.hypot(qx - x, qz - z) - r, qy - S - h), lambda p, q, w: 'iron_block' if q == S + h else 'white_concrete' if p == x + int(r) or q == S + h - 1 else ('blue_concrete', 'cyan_concrete', 'blue_concrete')[i % 3])
    # The wash house is in the widest one.
    x, z = 97, 66
    k.air(x - 1, f, z - 1, x + 1, f + 3, z + 1).air(x - 3, f, z, x - 2, f + 1, z).set(x + 1, f, z, 'water_cauldron[level=3]').set(x, f, z - 1, 'barrel[facing=up]').set(x, f + 3, z, HANG)
    for x, z, rx, rz, h, turn in ((9, 20, 7, 4, 3, 40), (96, 22, 5, 6, 3, 10), (92, 92, 7, 5, 3.4, -40), (12, 92, 6, 5, 3, 40), (2, 52, 3, 9, 4, 0), (52, 3, 12, 3, 2.6, 0), (68, 101, 6, 3, 2.4, 0), (38, 101, 6, 3, 2.8, 0), (102, 52, 3, 8, 3, 0), (74, 12, 4, 5, 2.4, 20), (30, 9, 6, 4, 2.6, 0)):
        k.dune(x, z, rx, rz, h, turn)


# the Kite

POLE = 'stripped_spruce_log'
CROSS, TIP = 28, 40  # how far up its back the spars cross and how long it is


def slid(v):
    """The rows of the sail that came through too far over."""
    return 3 if 13 <= v <= 17 else -2 if 18 <= v <= 20 else 1 if v == 33 else 0


def width(v):
    return max(1.7, 17.4 * v / CROSS) if v <= CROSS else 17.4 * (1 - (v - CROSS) / (TIP - CROSS + 1.2))


def kite(c):
    k = Raster(c.build('static_kite', (45, 80, 86), 'the first aerial: a kite as big as a house in the seven bars. The wind stopped and it stayed where it was. The tail is the way up'), 6)
    S, X, Z = 6, 22, 60  # Z is the row of its lower tip
    f, low = S + 1, S + 26
    kite_tail(k, X, Z + 8, S, f, low)
    k.air(X - 2, low + 1, Z - 3, X + 2, low + 4, Z + 1)
    kite_sail(k, X, Z, low)
    kite_box(k, X, Z, low)
    kite_line(k, X, Z, S, low)
    kite_winder(k, X, 9, S, f)
    kite_ground(k, X, Z, S, f)
    return k.settle()


def bow(k, at, turn, tint, wing=6.0, over=1.9, up=0.32):
    """A bow on a string that runs across the direction turn. Whoever walks on the string has room over the knot."""
    dx, dz = towards(turn)
    lo, hi = [max(0, int(at[i] - 9)) for i in range(3)], [min(k.size[i] - 1, int(at[i] + 9)) for i in range(3)]
    P = s.space(*lo, *hi)
    x, y, z = P[0] - at[0], P[1] - at[1], P[2] - at[2]
    a, b = np.abs(x * dx + z * dz), x * dz - z * dx
    fold = np.abs(y - up * a)
    wings = s.both(a - wing, over - a, fold - (0.5 + 0.42 * a), np.abs(b) - 1.0)
    s.put(k, P, wings, tint + '_wool', soft=True)
    s.put(k, P, s.both(a - wing - 0.6, a * -1 + wing - 0.6, fold - (0.3 + 0.42 * a), np.abs(b) - 1.6), tint + '_concrete', soft=True)
    s.put(k, P, s.both(np.hypot(np.hypot(x, z), y + 0.6) - 2.3, y + 0.4), 'white_wool', soft=True)
    for side in (-1, 1):
        s.put(k, P, s.limb(P, (at[0], at[1] - 1, at[2]), (at[0] + side * dx * 3.4, at[1] - 6, at[2] + side * dz * 3.4), 0.9, 1.3), tint + '_wool', soft=True)


def kite_tail(k, X, Z, S, f, low):
    """A white ribbon that curls down to the snow, with a bow for every bar but one."""
    a0, a1 = 0.30, 1.75

    def reach(t):
        return 13.2 - 6.2 * t
    for u, v in ((0, 0.62), (0.62, 1)):
        sweep(k, X, Z, a0 + (a1 - a0) * u, a0 + (a1 - a0) * v, lambda t: reach(u + (v - u) * t), f + (low + 1 - f) * u, f + (low + 1 - f) * v, 2.4, 'smooth_quartz_slab', 'glass_pane', clear=3)
    for i, t in enumerate((0.13, 0.27, 0.41, 0.54, 0.66, None, 0.80)):
        if t:
            turn = a0 + (a1 - a0) * t
            dx, dz = towards(turn)
            bow(k, (X + dx * reach(t), f + t * (low + 1 - f) - 1, Z + dz * reach(t)), turn, SEVEN[i])


def kite_sail(k, X, Z, low):
    for v in range(TIP + 1):
        y, z, half, push = low + v, Z - v, width(v), slid(v)
        for u in range(-18, 19):
            if abs(u) <= half:
                tint = SEVEN[min(6, max(0, (u + 17) // 5))]
                hem = abs(u) > half - 1.1 and v > 2
                for q in (0, 1) if v < TIP else (0,):
                    k.set(X + u + push, y, z - q, 'light_gray_wool' if hem else tint + '_wool')
        # The spar under it and the steps on it.
        k.soft(X + push, y - 1, z, POLE + '[axis=y]')
        for u in (-1, 0, 1):
            if 0 < v < TIP and v != CROSS and abs(u) <= half:
                k.set(X + u + push, y + 1, z, 'spruce_stairs[facing=north]')
    y, z = low + CROSS, Z - CROSS
    for u in range(-19, 20):
        k.set(X + u, y - 1, z, POLE + '[axis=x]')
        if abs(u) > 16:
            k.set(X + u, y, z, POLE + '[axis=x]')
    # Tassels at the wing tips, with a lamp for whoever might fly into it.
    for side in (-1, 1):
        for i, (d, n) in enumerate(((0, 9), (1, 6), (-1, 7))):
            for v in range(n):
                k.soft(X + side * 18, y - 2 - v, z + d, ('red_wool', 'white_wool', 'red_wool')[i] if (v + i) % 3 else 'white_wool')
        k.set(X + side * 19, y, z, 'redstone_lamp[lit=true]')
    # Patches. Somebody was up here with a needle.
    for u, v, w, h, tint in ((-9, 20, 5, 3, 'blue'), (8, 30, 4, 3, 'white'), (6, 12, 3, 3, 'yellow'), (-12, 29, 4, 2, 'lime')):
        for i in range(w):
            for j in range(h):
                a = X + u + i + slid(v + j)
                if not k.empty(a, low + v + j, Z - v - j) and k.get(a, low + v + j, Z - v - j).endswith('wool'):
                    k.set(a, low + v + j, Z - v - j, 'black_wool' if (i in (0, w - 1) or j in (0, h - 1)) and (i + j) % 2 else tint + '_wool')
    # The nest at the tip.
    y, z = low + TIP, Z - TIP - 2
    k.fill(X - 2, y, z - 2, X + 2, y, z + 2, 'spruce_planks')
    for a in range(-2, 3):
        for b in range(-2, 3):
            if max(abs(a), abs(b)) == 2 and not (abs(a) < 2 and b == 2):
                k.set(X + a, y + 1, z + b, 'spruce_fence')
    k.fill(X, y + 1, z - 2, X, y + 9, z - 2, POLE + '[axis=y]').set(X, y + 10, z - 2, 'lightning_rod[facing=up]').set(X - 1, y + 7, z - 2, 'spruce_fence').set(X + 1, y + 7, z - 2, 'spruce_fence').set(X - 2, y + 7, z - 2, 'spruce_fence').set(X + 2, y + 7, z - 2, 'spruce_fence')
    k.set(X + 1, y + 5, z - 2, 'spruce_fence').set(X + 1, y + 4, z - 2, HANG)
    k.loot(X - 1, y + 1, z - 1, 'south')
    k.note(X + 1, y + 1, z - 1, 'Aerial No 1', 'The first thing it ever brought in was a voice that said please stand by.', 'It was ours. It had been all the way round.', facing='south')


def kite_box(k, X, Z, low):
    """The box under the crossing, where the one who listened sat."""
    y, z = low + 15, Z - CROSS
    x0, x1, z0, z1 = X - 3, X + 6, z - 3, z + 4
    k.fill(x0, y, z0, x1, y, z1, 'spruce_planks').fill(x0, y + 5, z0, x1, y + 5, z1, 'dark_oak_planks')
    for v in range(1, 5):
        k.ring(x0, y + v, z0, x1, y + v, z1, 'spruce_planks')
    for a in (x0, x1):
        for b in (z0, z1):
            k.fill(a, y - 1, b, a, y + 6, b, POLE + '[axis=y]')
            for v in range(y + 7, low + TIP):
                if not k.empty(a, v, b):
                    break
                k.set(a, v, b, CHAIN)
    k.fill(x0, y - 1, z0, x1, y - 1, z0, POLE + '[axis=x]').fill(x0, y - 1, z1, x1, y - 1, z1, POLE + '[axis=x]')
    for v in (2, 3):
        k.fill(x0 + 2, y + v, z0, x1 - 2, y + v, z0, 'glass').fill(x0 + 2, y + v, z1, x1 - 2, y + v, z1, 'glass')
        for a in (x0, x1):
            k.fill(a, y + v, z - 1, a, y + v, z + 2, 'glass')
    k.fill(X, y, z + 1, X + 1, y, z + 2, 'glass')
    k.air(x0 + 1, y + 1, z0 + 1, x1 - 1, y + 4, z1 - 1)
    # Down through a hole in the sail.
    for v in (0, 1):
        k.set(X + 5, low + CROSS, z - v, 'air')
    k.ladder(X + 5, z, y + 1, low + CROSS + 1, 'south', POLE + '[axis=y]')
    # The set and what else one needs in the air.
    for i, a in enumerate(range(x0 + 1, x0 + 5)):
        k.set(a, y + 1, z0 + 1, 'spruce_slab[type=top]' if i % 3 else 'note_block')
    k.set(x0 + 1, y + 2, z0 + 1, 'jukebox').set(x0 + 2, y + 2, z0 + 1, 'lever[face=floor,facing=south]').set(x0 + 3, y + 2, z0 + 1, 'light_gray_carpet').set(x0 + 4, y + 2, z0 + 1, LAMP)
    k.set(x0 + 2, y + 1, z0 + 3, 'spruce_stairs[facing=south]')
    k.bed(x0 + 2, y + 1, z1 - 1, 'west', 'light_blue').set(x0 + 1, y + 1, z1 - 2, 'barrel[facing=up]').set(x0 + 1, y + 2, z1 - 2, 'decorated_pot')
    k.set(X, y + 4, z, HANG)
    k.loot(x1 - 1, y + 1, z1 - 1, 'west')
    k.note(X + 3, y + 1, z1 - 1, 'Up Here', 'He said he would wind me in at six. I can see him from here. He has not looked up since the wind stopped.', 'It did not come down. Nothing here comes down. It stays on.', facing='north')


def kite_line(k, X, Z, S, low):
    y, z = low + CROSS - 1, Z - CROSS
    knot = (X, low + 9, z - 13)
    for a, b in (((X - 12, y, z), knot), ((X + 12, y, z), knot), (knot, (X, S + 17, 9))):
        line = [tuple(p + (q - p) * i / 40 for p, q in zip(a, b)) for i in range(41)]
        Q = s.span(line, 2, k.size)
        s.put(k, Q, s.along(Q, line)[0] - 0.6, 'white_wool', soft=True)
    k.ball(knot[0], knot[1], knot[2], 1.4, 'red_wool')


def kite_winder(k, X, Z, S, f):
    """The winder, stuck in the snow like a spade. There is a room in what is still wound on it."""
    P = s.space(X - 14, S - 4, 0, X + 14, S + 24, Z + 9)
    x, y, z = P
    s.put(k, P, s.box(P, (X, S + 8, Z), (7.0, 5.4, 5.2), 2.6), lambda a, b, d: 'white_wool' if (b + (a + d) // 6) % 2 else 'light_gray_wool')
    for side in (-1, 1):
        s.put(k, P, s.both(s.box(P, (X + side * 8.5, S + 8, Z), (1.4, 12.4, 2.4), 1.0)), {POLE + '[axis=y]': 5, 'spruce_planks': 1})
    for v in (2, 14):
        s.put(k, P, s.box(P, (X, S + v, Z), (7.6, 0.9, 2.2), 0.2), POLE + '[axis=x]')
    s.put(k, P, s.box(P, (X, S + 8.4, Z), (5.6, 4.4, 3.9), 1.4), 'air')
    k.fill(X - 5, S + 3, Z - 3, X + 5, S + 3, Z + 3, 'spruce_planks')
    # In by three steps.
    k.air(X - 1, S + 4, Z + 3, X + 1, S + 6, Z + 6)
    for i in range(3):
        k.fill(X - 1, S + 3 - i, Z + 5 + i, X + 1, S + 3 - i, Z + 5 + i, 'spruce_stairs[facing=north]')
        if S + 2 - i > S:
            k.fill(X - 1, S + 1, Z + 5 + i, X + 1, S + 2 - i, Z + 5 + i, 'spruce_planks')
    k.fill(X - 1, S + 3, Z + 4, X + 1, S + 3, Z + 4, 'spruce_planks')
    y = S + 4
    k.stove(X - 5, y, Z, 'east', 4)
    k.set(X + 5, y, Z - 1, 'spruce_planks').set(X + 5, y, Z, 'note_block').set(X + 5, y, Z + 1, 'spruce_planks').set(X + 5, y + 1, Z - 1, 'jukebox').set(X + 5, y + 1, Z, 'lever[face=floor,facing=west]').set(X + 5, y + 1, Z + 1, LAMP).set(X + 3, y, Z, 'spruce_stairs[facing=west]')
    k.set(X - 3, y, Z - 3, 'barrel[facing=up]').set(X - 2, y, Z - 3, 'barrel[facing=south]').set(X - 3, y + 1, Z - 3, 'candle[candles=2,lit=true]')
    k.fill(X - 5, y + 4, Z - 3, X + 1, y + 4, Z + 1, 'spruce_slab[type=bottom]')
    k.ladder(X + 2, Z - 3, y, S + 16, 'south', POLE + '[axis=y]')
    k.set(X + 2, S + 14, Z - 3, 'ladder[facing=south]').set(X + 2, S + 13, Z - 3, 'ladder[facing=south]')
    k.bed(X - 3, y + 5, Z - 1, 'west', 'red')
    k.set(X, y + 3, Z + 1, HANG)
    k.loot(X, y, Z - 3, 'south')
    k.note(X + 3, y, Z + 2, 'Kite Log', '20 up: nothing.\n40 up: nothing.\n60 up: somebody breathing.', 'I held mine. It stopped.', facing='north')
    # The bar on top is where he stood to look at it.
    k.fill(X - 6, S + 15, Z - 2, X + 6, S + 15, Z + 2, 'spruce_planks').air(X + 2, S + 14, Z - 3, X + 2, S + 15, Z - 3).fill(X + 1, S + 15, Z - 3, X + 3, S + 15, Z - 3, 'spruce_planks')
    k.set(X + 2, S + 15, Z - 3, 'ladder[facing=south]').set(X + 2, S + 14, Z - 3, 'ladder[facing=south]').set(X + 2, S + 16, Z - 3, 'ladder[facing=south]')
    k.fill(X + 2, S + 13, Z - 4, X + 2, S + 16, Z - 4, POLE + '[axis=y]')
    for a in range(-6, 7):
        for b in (-2, 2):
            if not (b == -2 and 1 <= a <= 3):
                k.soft(X + a, S + 16, Z + b, 'spruce_fence')
    k.set(X - 4, S + 16, Z, 'spruce_stairs[facing=north]').set(X - 5, S + 16, Z, 'barrel[facing=up]').set(X - 5, S + 17, Z, LAMP)


def kite_ground(k, X, Z, S, f):
    """The red bow that came down, the kite they tried first and the way that was trodden between them."""
    B = (9.0, S + 2.2, 40.0)
    bow(k, (B[0], B[1], B[2]), 0.12, 'red', 7.0, 0.8, 0.5)
    k.set(8, f, 43, 'spruce_stairs[facing=west]').set(8, f, 44, 'spruce_stairs[facing=west]')
    k.loot(12, f, 43, 'west', kind='barrel')
    k.note(10, f, 45, 'Seven Bows', 'One for every bar. The red one came down on a Friday.', 'It is the only thing here that ever did.', facing='south')
    for v in range(8):
        w = v * 0.62 if v < 5 else (8 - v) * 1.0
        for u in range(-4, 5):
            if abs(u) <= w:
                k.set(35 + u, f - 1 + v, 32 - (v + 1) // 3, ('yellow', 'cyan', 'magenta')[(u + 5) // 3 % 3] + '_wool' if u else POLE + '[axis=y]')
    for i, p in enumerate(((36, 34), (37, 36), (36, 38), (34, 40), (33, 42))):
        k.set(p[0], f, p[1], ('lime_carpet', 'white_carpet')[i % 2])
        k.set(p[0], S, p[1], SNOW)
    k.note(32, f, 34, 'Aerial No 0', 'Too small. It brought in the shipping forecast and there is no sea.', facing='south')
    line = s.spline([(X, 18), (X - 4, 26), (13, 36), (12, 48), (10, 60), (13, 72), (X - 4, 80)], 1.0)
    for a, b in line[::3]:
        k.yard(a, b, 2.2, 0.8, seed=a)
    k.yard(X, 10, 11, 1.8, seed=2).yard(X - 3, 78, 6, 1.4, seed=4).yard(10, 41, 7, 1.4, seed=1).yard(35, 34, 5, 1.2, seed=6)
    k.dune(9, 5, 7, 4, 3, 10).dune(37, 8, 5, 6, 3.4).dune(4, 34, 4, 6, 2.4).dune(31, 77, 6, 5, 2.6, 20).dune(38, 26, 5, 4, 2)


def draw(c):
    relay_mast(c)
    listening_hut(c)
    studio(c)
    transmitter_floor(c)
    kite(c)
