"""The places of the Rust Sea (D7), where Division 13 walked its armour down and the armour would not come off. Every one of them is a frame that stopped in the middle of
something: iron men as high as a church, with one red lamp where a face goes and somebody still inside.

The Cockpit sat down to wait for the sand to stop and went fishing. He has hooked his own boot.
The Engine Room fell on its back and its legs have gone on walking.
The Leg Gantry was built to get them out of their legs. Two legs stand in it. The third has left.
The Thirteenth Hull is the mess table. Twelve sit round it and one chair is empty.
"""

import math

import numpy as np

import sculpt as s
from places_forms import gear, letters, pixels, winding
from places_local import helix
from places_surface import Easel

TAU = math.tau
RUST = {'cc:rust_scale': 6, 'cc:hull_plate': 3, 'raw_copper_block': 1}
PLATE = {'cc:hull_plate': 6, 'cc:rust_scale': 2}
FLAKE = {'cc:flake_sand': 8, 'cc:rust_scale': 1}
IRON = {'iron_block': 4, 'smooth_stone': 1}
RAW = {'waxed_exposed_copper': 5, 'waxed_exposed_cut_copper': 1}
DECK = {'cc:hull_plate': 5, 'polished_blackstone': 1}
TOE = {'smooth_stone': 4, 'polished_andesite': 2, 'cc:rust_scale': 1}
DARK = 'polished_blackstone'
RED = 'red_stained_glass'
ON = 'redstone_lamp[lit=true]'
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
CREAM = {'white_terracotta': 7, 'smooth_sandstone': 1}
BELLY = {'polished_andesite': 5, 'smooth_stone': 2, 'cc:rust_scale': 1}


def grit(x, y, z, size=5.0, seed=0.0):
    """Soft bumps at one point, from about -1 to 1."""
    x, y, z, q = x / size, y / size, z / size, seed * 1.7
    return (math.sin(x * 2.1 + 1.3 * math.sin(z * 1.7 + q) + q) + math.sin(y * 1.9 + 1.1 * math.sin(x * 1.3 - q) + 2 * q) + math.sin(z * 2.3 + 1.2 * math.sin(y * 1.5 + q) - q)) / 3


def coat(main, foot, high, worn=0.0, seed=0.0):
    """Enamel that is coming off. It holds at the top, the flakes have rubbed it away from below and rust runs down it in streaks. foot is the height it stands at."""
    def paint(x, y, z):
        w = (y - foot) / high
        v = worn + 0.42 * grit(x, y, z, 5.5, seed) + 0.30 * grit(x * 1.6, y * 0.22, z * 1.6, 3.6, seed + 3) - 0.55 * w
        if v > 0.10:
            return RUST
        return 'terracotta' if v > 0.02 else main
    return paint


class Drift(Easel):
    """A drawing in the flakes. level is the top of the ground and level + 1 is where people stand, so whatever lies lower is under the sand."""

    def __init__(self, build, level=0, grain=(2.6, 2.0)):
        super().__init__(build, grain)
        self.level, self.floor, self.thrift = level, level + 1, False

    def dune(self, cx, cz, rx, rz, h, turn=0.0, ripple=0.35, paint=None):
        """Flakes that blew up against something. turn is in degrees. Its foot runs out in a ragged edge. Rooms that were hollowed out before it stay free."""
        a = math.radians(turn)
        n = int(max(rx, rz)) + 2
        for x in range(max(0, int(cx) - n), min(self.size[0], int(cx) + n + 1)):
            for z in range(max(0, int(cz) - n), min(self.size[2], int(cz) + n + 1)):
                u, v = (x - cx) * math.cos(a) + (z - cz) * math.sin(a), -(x - cx) * math.sin(a) + (z - cz) * math.cos(a)
                d = math.hypot(u / rx, v / rz) + 0.07 * math.sin(3 * math.atan2(v, u) + cx) + 0.05 * math.sin(7 * math.atan2(v, u) + cz)
                if d < 1:
                    top = h * (1 - d * d) ** 1.2 + ripple * math.sin(u * 1.3) * (1 - d)
                    for y in range(self.level, self.level + max(0, round(top)) + 1):
                        if (x, y, z) not in self.b.grid:
                            self.set(x, y, z, paint or FLAKE)
        return self

    def earth(self, x, y, z):
        return FLAKE if y > self.level - 4 else 'cc:rust_scale' if (y >> 1) % 5 else 'cc:hull_plate'

    def settle(self, root=6):
        """The end of a drawing: crumbs go, the ground closes over whatever lies in it and everything that stands on the land gets a footing."""
        grid = self.b.grid
        seen = {p for p, r in grid.items() if r != 'air' and p[1] <= self.level}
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
        for p in [p for p, r in grid.items() if r != 'air' and p not in seen]:
            grid[p] = 'air'
        low = {}
        for (x, y, z), r in grid.items():
            if r != 'air':
                low[x, z] = min(y, low.get((x, z), 999))
        for (x, z), y0 in low.items():
            if y0 <= self.level + 2:
                for y in range(max(0, min(y0, self.level - root)), self.level + 1 if y0 <= self.level else y0):
                    if (x, y, z) not in grid:
                        super().set(x, y, z, self.earth(x, y, z))
                low[x, z] = min(y0, max(0, self.level - root))
        for p in [p for p, r in grid.items() if r == 'air' and p[1] > low.get((p[0], p[2]), 999)]:
            del grid[p]
        if self.thrift:
            self.core()
        return self.done()

    def core(self, block='cc:hull_plate'):
        """What nobody can see is all one block. It keeps the file of a big drawing small."""
        grid, name = self.b.grid, {}
        for role, block_ in self.b.palette.items():
            name[role] = block_.split(':')[-1].split('[')[0]
        clear = ('glass', 'lamp', 'lantern', 'slab', 'stairs', 'bars', 'fence', 'wall', 'chain', 'ladder', 'carpet', 'leaves', 'torch', 'candle', 'campfire', 'barrel', 'chest', 'light', 'door', 'bulb', 'pot', 'bed', 'button', 'lever', 'cake', 'bookshelf',
                 'lectern', 'cauldron', 'anvil', 'grindstone', 'bell', 'smoker', 'furnace')
        dense = {p for p, r in grid.items() if r != 'air' and not any(w in name.get(r, '') for w in clear)}
        for x, y, z in [p for p in dense if all(q in dense for q in ((p[0] + 1, p[1], p[2]), (p[0] - 1, p[1], p[2]), (p[0], p[1] + 1, p[2]), (p[0], p[1] - 1, p[2]), (p[0], p[1], p[2] + 1), (p[0], p[1], p[2] - 1)))]:
            self.set(x, y, z, block)


# iron men

def ring_of(P, c, n, R, r, r2, bolts=12):
    return s.hoop(P, c, n, R, r, r2)


def boot(k, P, ankle, yaw, pitch, paint, z=1.0, sole='black_concrete', roll=0.0):
    """A boot as long as a cart. ankle is where the leg goes into it and pitch over 0 lifts the toe."""
    Q = s.turned(P, ankle, yaw, pitch, roll, z)
    up = s.both(s.melt(s.egg(Q, (3.4, -2.2, 0), (7.4, 3.9, 4.6)), s.egg(Q, (0, 0, 0), (4.4, 4.6, 4.2)), 2.0), -4.6 - Q[1]) * z
    toe = Q[0]

    def skin(x, y, w):
        a = s.value(P, toe, x, y, w)
        return TOE if a > 7.4 else DARK if 6.3 < a <= 7.4 or 1.2 < a < 2.3 else paint(x, y, w)
    s.put(k, P, up, skin)
    tread = s.join(s.box(Q, (2.8, -5.4, 0), (8.4, 1.0, 4.9), 0.9), s.box(Q, (7.4, -6.3, 0), (3.4, 1.0, 4.6), 0.6), s.box(Q, (-3.0, -6.8, 0), (2.6, 1.5, 4.7), 0.5))
    s.put(k, P, tread * z, lambda x, y, w: sole if (x + y + w) % 3 else DARK)
    s.put(k, P, s.hoop(Q, (0, 3.4, 0), (0, 1, 0), 3.9, 0.9, 1.0) * z, RAW)
    return Q


def leg(k, P, hip, knee, ankle, paint, z=1.0, side=None):
    """Thigh, knee and shin. side is a direction across the knee for the bolt it turns on."""
    s.put(k, P, s.limb(P, hip, ankle if math.dist(hip, knee) < 1 else knee, 2.6 * z), DARK)
    s.put(k, P, s.limb(P, knee, ankle, 2.6 * z), DARK)
    s.put(k, P, s.lathe(P, hip, knee, [(0, 4.7 * z), (0.5, 4.5 * z), (0.78, 4.0 * z), (0.8, 0), (1, 0)]), paint)
    s.put(k, P, s.lathe(P, knee, ankle, [(0, 0), (0.18, 0), (0.2, 3.9 * z), (0.4, 4.7 * z), (0.65, 4.6 * z), (0.95, 3.6 * z), (1, 3.6 * z)]), paint)
    s.put(k, P, s.ball(P, knee, 4.0 * z), RAW)
    v = np.array(side if side is not None else np.cross(np.subtract(knee, hip), np.subtract(ankle, knee)), float)
    v /= max(1e-6, np.linalg.norm(v))
    a, b = tuple(np.array(knee) - v * 5.2 * z), tuple(np.array(knee) + v * 5.2 * z)
    s.put(k, P, s.drum(P, a, b, 2.5 * z), PLATE)
    s.put(k, P, s.drum(P, a, b, 1.5 * z), TOE)


def arm(k, P, shoulder, elbow, wrist, paint, z=1.0):
    s.put(k, P, s.limb(P, shoulder, elbow, 2.0 * z), DARK)
    s.put(k, P, s.limb(P, elbow, wrist, 2.0 * z), DARK)
    s.put(k, P, s.lathe(P, shoulder, elbow, [(0, 3.2 * z), (0.7, 3.0 * z), (0.75, 0), (1, 0)]), paint)
    s.put(k, P, s.lathe(P, elbow, wrist, [(0, 0), (0.2, 0), (0.22, 2.9 * z), (0.6, 3.7 * z), (0.9, 3.9 * z), (0.92, 0), (1, 0)]), paint)
    s.put(k, P, s.lathe(P, elbow, wrist, [(0, 0), (0.74, 0), (0.75, 4.2 * z), (0.88, 4.2 * z), (0.89, 0), (1, 0)]), RAW)
    s.put(k, P, s.ball(P, elbow, 3.2 * z), RAW)
    s.put(k, P, s.ball(P, shoulder, 4.9 * z), paint)


def torso(k, P, base, yaw, pitch, paint, z=1.0, tall=21.0, trim=RAW, roll=0.0):
    """A boiler. base is the middle of its waist. Returns its frame and a shape for what is inside it, which has no bottom."""
    Q = s.turned(P, base, yaw, pitch, roll, z)
    R = [Q[0] / 0.9, Q[1], Q[2] / 1.08]
    rings = [(0, 7.6), (0.1, 8.7), (0.4, 9.4), (0.72, 10.0), (0.88, 9.0), (0.97, 7.4), (1, 6.0)]
    d = s.lathe(R, (0, 0, 0), (0, tall, 0), rings) * z
    s.put(k, P, d, paint)
    for u in (1.6, 8.4, 15.2):
        r = float(np.interp(u / tall, [a for a, _ in rings], [b for _, b in rings]))
        s.put(k, P, s.hoop(R, (0, u, 0), (0, 1, 0), r + 0.1, 0.75, 0.55) * z, trim)
    return Q, np.maximum(s.lathe(R, (0, 0, 0), (0, tall, 0), rings, flat=False), Q[1] - tall) * z


FACES = {'flat': (0.0, 0.0), 'sad': (0.0, -0.32), 'up': (1.2, 0.0), 'sleepy': (-1.6, 0.0)}


def head(k, P, neck, yaw, pitch, paint, z=1.0, lit=True, brow=0.0, roll=0.0, hollow=True, trim=RAW, lens=RED):
    """A dome with one lamp in it. brow lifts the shade over the lamp, which is all the face it has: under 0 it is tired and over 0 it is surprised."""
    Q = s.turned(P, neck, yaw, pitch, roll, z)
    dome = s.both(s.egg(Q, (0, 4.2, 0), (7.6, 7.6, 7.8)), -1.4 - Q[1]) * z
    s.put(k, P, dome, paint)
    s.put(k, P, s.hoop(Q, (0, -1.0, 0), (0, 1, 0), 7.6, 1.2, 1.1) * z, trim)
    for m in (-1, 1):
        s.put(k, P, s.drum(Q, (0, 4.4, m * 6.6), (0, 4.4, m * 9.0), 2.7) * z, trim)
        s.put(k, P, s.drum(Q, (0, 4.4, m * 8.0), (0, 4.4, m * 9.8), 1.2) * z, IRON)
    s.put(k, P, s.drum(Q, (4.6, 4.6, 0), (9.0, 4.6, 0), 4.4) * z, IRON)
    s.put(k, P, s.drum(Q, (7.4, 4.6, 0), (9.6, 4.6, 0), 3.3) * z, 'air')
    s.put(k, P, s.drum(Q, (6.6, 4.6, 0), (7.9, 4.6, 0), 3.4) * z, lens)
    if lit:
        s.put(k, P, s.drum(Q, (5.2, 4.6, 0), (6.7, 4.6, 0), 2.7) * z, ON)
    # The shade.
    a = math.radians(-14)
    U = [Q[0], Q[1] - (9.0 + brow) - (Q[0] - 8) * math.tan(a), Q[2]]
    s.put(k, P, s.both(s.drum(U, (7.0, -0.7, 0), (7.0, 0.7, 0), 6.0), 4.0 - U[0]) * z, trim)
    # A grille for the mouth.
    for m in (-2, 0, 2) if z > 0.8 else (-3.0, 0, 3.0):
        s.put(k, P, s.box(Q, (7.4, -0.4, m), (1.4, 0.9, 0.45 / min(z, 0.8) * 0.8)) * z, 'black_concrete')
    if hollow:
        s.put(k, P, s.both(s.egg(Q, (0, 4.2, 0), (6.1, 6.1, 6.3)), 0.4 - Q[1], Q[0] - 5.6) * z, 'air')
    return Q


def plates(k, P, d, levels, block=DECK, thin=0.8):
    """Floors inside a shape, one at each height."""
    for y in levels:
        s.put(k, P, s.both(d + thin, np.abs(P[1] - y) - 0.4), block)
    return k


def guard(k, x0, z0, x1, z1, y0, y1, block, skip=()):
    """A rail along every edge one could fall from, on whatever floor there is between two heights."""
    tops = {}
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y1, y0 - 1, -1):
                if not k.empty(x, y - 1, z) and k.empty(x, y, z):
                    tops[x, z] = y
                    break
    for (x, z), y in tops.items():
        if (x, z) not in skip and any(tops.get((x + a, z + b), -9) < y - 2 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            k.set(x, y, z, block)
    return k


def scoop(k, P, c, yaw, paint, z=1.0, load=None):
    """A digging bucket on its back with its teeth out and something in it. c is the middle of the round part."""
    Q = s.turned(P, c, yaw, 0, 0, z)
    r = np.sqrt(Q[0] ** 2 + Q[1] ** 2)
    wide = np.abs(Q[2])
    body = s.both(s.join(s.both(r - 6.2, Q[0] - 1.0), s.box(Q, (3.6, -2.0, 0), (3.6, 4.2, 9))), wide - 6.2)
    hole = s.both(s.join(s.both(r - 5.0, Q[0] - 1.0), s.box(Q, (4.6, 0.2, 0), (5.2, 5.0, 9))), wide - 5.0)
    mouth = s.both(3.6 - Q[1] + 0.35 * Q[0], 1.0 - Q[0])
    shape = s.cut(body, hole, s.both(4.2 - Q[1], -2.0 - Q[0]), mouth) * z
    s.put(k, P, shape, paint)
    for m in (-4.8, -1.6, 1.6, 4.8):
        s.put(k, P, s.limb(Q, (6.6, -5.4, m), (9.6, -5.0, m), 1.05, 0.6) * z, IRON)
    s.put(k, P, s.drum(Q, (-2.4, 4.6, -6.9), (-2.4, 4.6, 6.9), 1.5) * z, IRON)
    if load:
        s.put(k, P, s.both(s.join(Q[1] + 0.6 + 0.25 * np.abs(Q[0]), s.egg(Q, (1.0, -1.6, 0), (5.2, 4.8, 4.6))), hole, Q[0] - 7) * z, load)
    return Q


def cockpit(c):
    S = 14
    k = Drift(c.build('rustsea_cockpit', (62, S + 54, 86), 'a frame that sat down to wait for the sand to stop and went fishing, sunk to the belt, with its line out and one light on; what it has hooked is its own boot'), S)
    X, f, Z = 29, S + 1, 23
    P = s.space(0, 0, 0, k.size[0] - 1, k.size[1] - 1, k.size[2] - 1)
    cream = coat(CREAM, f, 34)
    south = 90

    def at(x, u, z):
        return X + x, f + u, Z + z
    # He sits with one leg out and one knee up.
    leg(k, P, at(-5.5, 2.5, 3), at(-8.5, 5.0, 17), at(-9.5, 5.0, 31), cream, side=(1, 0, 0))
    boot(k, P, at(-9.5, 5.0, 31), south, 80, cream)
    leg(k, P, at(5.5, 2.5, 3), at(9.5, 14, 14.5), at(10.5, 3.5, 25.5), cream, side=(1, 0, 0))
    boot(k, P, at(10.5, 3.5, 25.5), south, 4, cream)
    Q, body = torso(k, P, at(0, 0, 0), south, -9, cream)

    def on(a, u, r):
        return s.out(at(0, 0, 0), south, -9, 0, (a, u, r))
    H = head(k, P, on(0, 20.8, 0), south, -12, cream, brow=-0.8)
    # One arm to hold with and one to dig with.
    arm(k, P, on(0, 16.0, -12.4), at(18, 10, 5), at(15.5, 17.0, 12.5), cream)
    s.put(k, P, s.melt(s.egg(P, at(13.6, 19.0, 16.6), (3.0, 3.0, 3.4)), s.limb(P, at(13.6, 20.6, 15), at(12.2, 22.8, 17.5), 1.5, 1.1), 1.0), cream)
    for z in (15, 17.4, 19.8):
        s.put(k, P, s.bent(P, [at(14.2, 17.4, z), at(10.6, 16.0, z), at(7.4, 17.6, z)], 1.2, 1.0), cream)
    arm(k, P, on(0, 16.0, 12.4), at(-19, 10.5, -3), at(-20.5, 7.5, 4.5), cream)
    scoop(k, P, at(-20.5, 4.6, 11.0), south, coat({'yellow_terracotta': 6, 'terracotta': 1}, f - 6, 20, worn=0.05), load={'clay': 9, 'light_gray_terracotta': 1})
    # A boiler on his back with two chimneys, one of them bent.
    s.put(k, P, s.both(s.egg(Q, (-9.5, 9.5, 0), (4.6, 8.0, 6.4)), -6.0 - Q[0]), {'waxed_copper_block': 4, 'waxed_exposed_copper': 2, 'terracotta': 1})
    for m, high in ((-3.2, 24.5), (3.2, 20.0)):
        s.put(k, P, s.drum(Q, (-10.5, 14, m), (-10.5, high, m), 1.6), PLATE)
        s.put(k, P, s.drum(Q, (-10.5, high, m), (-10.5, high + 1.4, m), 2.2), DARK)
    # The chest: a round hatch that is dogged down.
    s.put(k, P, s.both(s.drum(Q, (7.0, 12.4, 0), (9.9, 12.4, 0), 4.4), -s.drum(Q, (9.3, 12.4, 0), (11, 12.4, 0), 3.2)), RAW)
    for i in range(8):
        a = TAU * i / 8
        s.put(k, P, s.ball(Q, (9.9, 12.4 + 3.8 * math.sin(a), 3.8 * math.cos(a)), 0.75), 'iron_block')
    s.put(k, P, s.hoop(Q, (9.7, 12.4, 0), (1, 0, 0), 1.9, 0.6, 0.6), 'black_concrete')
    s.put(k, P, s.ball(Q, (9.7, 12.4, 0), 0.8), 'iron_block')
    cockpit_rod(k, X, Z, f)
    cockpit_inside(k, P, X, Z, S, f, body, H)
    # What blew up round him.
    k.dune(X + 1, Z - 13, 17, 10, 11, 8).dune(X + 12, Z - 8, 9, 8, 7).dune(X - 13, Z - 10, 8, 7, 5)
    k.dune(X, Z + 13, 7, 9, 3.4).dune(X + 13, Z + 21, 6, 8, 2.6).dune(X - 21, Z + 4, 7, 6, 3).dune(X - 15, Z + 22, 5, 7, 2.2)
    k.dune(X + 10, Z + 32, 8, 5, 2.2)
    k.settle()


def cockpit_rod(k, X, Z, f):
    """A jib for a rod: a stair of plate between two rails with a truss under it, leaning out to one side. The line goes down from its tip and comes up somewhere else."""
    n = 27
    side = {'cc:hull_plate': 5, 'cc:rust_scale': 1}
    k.disc(X + 9, f + 18, Z + 15, 3.4, DECK)
    for i in range(n):
        y, z, w = f + 19 + i, Z + 18 + i, X + 9 + max(0, i - 2) // 3
        k.air(w, y + 1, z, w + 1, y + 4, z)
        for x in (w, w + 1):
            k.set(x, y, z, 'waxed_cut_copper_stairs[facing=south]').set(x, y - 1, z, 'waxed_cut_copper_stairs[facing=north,half=top]')
        for x in (w - 1, w + 2):
            k.set(x, y, z, side).set(x, y - 1, z, side).set(x, y + 1, z, 'iron_bars')
        d = 1 + round(4 * (1 - i / n))
        for x in (w, w + 1):
            k.soft(x, y - 1 - d, z, side)
        for u in range(2, d + 1):
            if (i + u) % 3 == 0 or i % 6 == 0:
                k.soft(w, y - u, z, 'iron_bars').soft(w + 1, y - u, z, 'iron_bars')
        if i % 9 == 4:
            k.set(w - 1, y + 2, z, LAMP).set(w + 2, y + 2, z, LAMP)
    # The butt, along the thigh, and the reel.
    for i in range(9):
        k.soft(X + 9, f + 17 - i, Z + 16 - i, side).soft(X + 10, f + 17 - i, Z + 16 - i, side).soft(X + 9, f + 16 - i, Z + 16 - i, side).soft(X + 10, f + 16 - i, Z + 16 - i, side)
    y, z = f + 25, Z + 24
    for x, r, block in ((X + 8, 3, 'waxed_copper_block'), (X + 7, 2, 'iron_chain[axis=y]'), (X + 6, 2, 'iron_chain[axis=z]'), (X + 5, 3, 'waxed_copper_block')):
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if math.hypot(a, b) <= r + 0.3:
                    k.set(x, y + a, z + b, block)
    k.set(X + 4, y, z, 'iron_block').set(X + 4, y + 1, z, 'iron_block').set(X + 4, y + 2, z, 'iron_block').set(X + 3, y + 2, z, 'stripped_spruce_wood')
    # The tip: a floor for two with a bell, and the wheel the line runs over.
    y, z, w = f + 18 + n, Z + 18 + n, X + 9 + (n - 3) // 3
    k.fill(w - 2, y, z, w + 3, y, z + 4, DECK).fill(w - 1, y - 1, z, w + 2, y - 1, z + 3, side)
    for x in range(w - 2, w + 4):
        for v in range(z, z + 5):
            if x in (w - 2, w + 3) or v == z + 4 or v == z and x not in (w, w + 1):
                k.set(x, y + 1, v, 'iron_bars')
    for x in (w - 2, w + 3):
        k.fill(x, y + 1, z + 4, x, y + 4, z + 4, 'cc:hull_plate')
    k.fill(w - 2, y + 5, z + 4, w + 3, y + 5, z + 4, 'cc:hull_plate').set(w + 2, y + 4, z + 4, HANG).set(w - 1, y + 4, z + 4, 'bell[attachment=ceiling,facing=north]')
    k.fill(w, y, z + 5, w + 1, y, z + 6, side)
    gear(k, w, y - 1, z + 6, 2, 'x', 'waxed_copper_block', 'waxed_copper_block', holes=0)
    k.fill(w, f + 3, z + 7, w, y - 1, z + 7, CHAIN)
    k.note(w + 2, y + 1, z + 2, 'Fishing Log', 'Day 40. We sat down to wait for the sand to stop. I put the line out so that it would count as work.\nDay 41. A bite. A big one.',
           'Day 44. It pulls whenever I pull. It is exactly as strong as we are.\nDay 90. I have started to respect it.', 'Day 91. There is a hole in the left boot. It was not there before.', facing='west')
    k.loot(w - 1, y + 1, z + 3, 'east', kind='barrel')
    # The float, red over white, and the rings it made.
    a, b = w, z + 7
    for dx in range(-2, 3):
        for dy in range(-2, 4):
            for dz in range(-2, 3):
                if math.hypot(dx, dy * 0.8, dz) <= 2.3:
                    k.set(a + dx, f + dy, b + dz, 'red_concrete' if dy > 0 else 'white_concrete')
    for r in (5.0, 8.4):
        for i, (x, v) in enumerate(s.circle(a, b, r)):
            if i % (7 if r < 6 else 6) and 0 <= x < k.size[0] and 0 <= v < k.size[2]:
                k.soft(x, f, v, FLAKE).soft(x, f - 1, v, FLAKE)
    # The other end of the line: up out of the flakes, a hook as long as a man and the sole of his own boot.
    x, z = X - 9.5, Z + 36
    G = s.space(int(x) - 5, f, z - 2, int(x) + 6, f + 14, z + 14)
    s.put(k, G, s.bent(G, [(x, f + 11, z + 8.5), (x, f + 11, z + 3.4), (x, f + 9.6, z + 0.8), (x, f + 7.6, z + 0.2), (x, f + 6.2, z + 2.0), (x, f + 7.4, z + 4.0)], 1.0, 0.8), IRON)
    s.put(k, G, s.hoop(G, (x, f + 11, z + 10.2), (1, 0, 0), 1.7, 0.7), IRON)
    s.thread(k, s.sag((x, f + 9.6, z + 11.4), (x + 9, f - 1, z + 13), 1.0), 'iron_chain[axis=y]')
    # It shows once more on its way.
    s.thread(k, s.sag((x + 13, f - 1, z + 14), (x + 19, f - 1, z + 14.6), -1.6), 'iron_chain[axis=x]')


def lunch(k, X, Z, S):
    """What he has been looking for since the ninth day. He is sitting on it."""
    x0, x1, z0, z1 = X - 8, X + 8, Z - 4, Z + 8
    tin = {'iron_block': 5, 'smooth_stone': 2, 'cc:rust_scale': 1}
    k.fill(x0, 1, z0, x1, 11, z1, tin)
    k.fill(x0, 6, z0, x1, 6, z1, 'light_blue_concrete').fill(x0, 5, z0, x1, 5, z1, 'light_blue_concrete')
    k.air(x0 + 1, 2, z0 + 1, x1 - 1, 10, z1 - 1)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            k.set(x, 1, z, 'red_wool' if (x // 2 + z // 2) % 2 else 'white_wool')
    for x in (x0 + 1, x1 - 1):
        for z in (z0 + 1, z1 - 1):
            k.fill(x, 2, z, x, 10, z, tin)
    # The sandwich, with a bite out of it big enough to sit in.
    a0, a1, b0, b1 = X - 6, X + 3, Z + 1, Z + 6
    for x in range(a0, a1 + 1):
        for z in range(b0, b1 + 1):
            bite = min(math.hypot(x - a1 - 0.5, z - b0 + 0.5), math.hypot(x - a1 + 1.5, z - b0 + 0.6) + 0.6) < 4.2
            if bite:
                continue
            edge = x in (a0, a1) or z in (b0, b1)
            for y, block in ((2, 'smooth_sandstone'), (3, 'smooth_sandstone'), (4, 'moss_block'), (5, 'red_terracotta' if (x + z) % 4 else 'pink_terracotta'), (6, 'yellow_concrete'), (7, 'smooth_sandstone'), (8, 'smooth_sandstone')):
                if edge and block == 'smooth_sandstone':
                    block = 'brown_terracotta' if y in (2, 8) else 'terracotta'
                if y == 8 and (x in (a0, a1) and z in (b0, b1)):
                    continue
                k.set(x, y, z, block)
    # An apple that went the way of everything here, and a flask.
    P = s.space(x0, 1, z0, x1, 10, z1)
    s.put(k, P, s.ball(P, (X + 5.2, 4.0, Z + 5.0), 2.4), {'cc:rust_scale': 3, 'red_concrete': 3})
    k.set(X + 5, 7, Z + 5, 'spruce_fence').set(X + 6, 7, Z + 5, 'azalea_leaves[persistent=true]')
    s.put(k, P, s.drum(P, (X - 6.4, 3.4, Z - 1.6), (X + 0.6, 3.4, Z - 1.6), 1.7), lambda x, y, z: 'cyan_terracotta' if x < X - 1 else 'white_concrete')
    k.set(X + 3, 10, Z + 3, HANG).set(X - 3, 10, Z, HANG)
    k.set(X + 1, 2, Z + 2, 'campfire[lit=true]').set(X + 3, 2, Z + 2, 'spruce_stairs[facing=east]')
    k.loot(X, 2, Z + 3, 'east')
    k.note(X + 6, 2, Z + 1, 'Packed Lunch', 'Day 9. Cannot find the lunch. Looked under the seat, in the locker and in both boots.', 'Day 60. Asked Drius where the lunch is.\nDRIUS: Seating position nominal.',
           'Day 61. Asked him again. He said it slower.', facing='west')
    k.fill(X + 4, 2, Z - 4, X + 4, S - 1, Z - 4, 'cc:hull_plate').air(X + 4, 11, Z - 3, X + 4, S + 2, Z - 3)
    for y in range(2, S + 1):
        k.set(X + 4, y, Z - 3, 'ladder[facing=south]')
    for y in range(12, S):
        for a, b in ((-1, 0), (1, 0), (0, 1)):
            k.soft(X + 4 + a, y, Z - 3 + b, 'cc:hull_plate')


def cockpit_inside(k, P, X, Z, S, f, body, H):
    top = P[1] - f
    s.put(k, P, s.both(body + 1.7, -top - 0.4), 'air')
    plates(k, P, body, (S, f + 6, f + 13))
    # In through the heel, along the leg.
    s.put(k, P, s.limb(P, (X - 9.4, f + 4.6, Z + 32), (X - 5.5, f + 4.2, Z + 6), 4.2), coat(CREAM, f, 34), soft=True)
    s.put(k, P, s.limb(P, (X - 9.5, f + 4.6, Z + 35), (X - 5.5, f + 4.2, Z + 5), 3.1), 'air')
    s.put(k, P, s.both(s.limb(P, (X - 9.5, f + 4.6, Z + 35), (X - 5.5, f + 4.2, Z + 5), 3.6), np.abs(top - 1) - 0.4), DECK)
    k.air(X - 11, f + 2, Z + 33, X - 8, f + 5, Z + 37).fill(X - 11, f + 1, Z + 33, X - 8, f + 1, Z + 36, DECK)
    for x in range(X - 11, X - 7):
        k.set(x, f, Z + 38, 'spruce_stairs[facing=north]').set(x, f + 1, Z + 37, 'spruce_stairs[facing=north]').set(x, f, Z + 37, 'spruce_planks')
        k.set(x, f + 1, Z + 5, 'waxed_cut_copper_stairs[facing=south]').set(x, f, Z + 4, 'waxed_cut_copper_stairs[facing=south]').set(x, f, Z + 5, DECK)
        k.air(x, f + 1, Z + 4, x, f + 4, Z + 4).air(x, f + 2, Z + 5, x, f + 5, Z + 5)
    k.set(X - 11, f + 5, Z + 35, HANG).set(X - 8, f + 7, Z + 27, HANG).set(X - 8, f + 7, Z + 17, HANG)
    k.set(X - 11, f + 2, Z + 31, 'barrel[facing=up]').set(X - 11, f + 3, Z + 31, 'brown_carpet')
    # Up through three rooms, then a ladder into the head and out at the top of it.
    winding(k, X - 3, Z - 2, f, f + 13, 'waxed_cut_copper', 'cc:hull_plate', turn=2)
    s.put(k, P, s.both(s.egg(H, (0, 4.2, 0), (6.2, 6.2, 6.4)), 20.6 - top, H[0] - 5.0), 'air')
    s.put(k, P, s.both(s.join(s.egg(H, (0, 4.2, 0), (7.4, 7.4, 7.6)), body), np.abs(top - 20) - 0.4), DECK)
    k.fill(X + 3, f + 14, Z, X + 3, f + 31, Z, 'cc:hull_plate').disc(X + 2, f + 31, Z + 3, 3.2, DECK)
    for y in range(f + 14, f + 32):
        k.set(X + 3, y, Z + 1, 'ladder[facing=south]')
    k.air(X + 3, f + 32, Z, X + 3, f + 34, Z + 1)
    for x, z in ((X + 5, Z + 2), (X + 5, Z + 3), (X + 5, Z + 4), (X + 4, Z + 6), (X + 2, Z + 6), (X, Z + 6), (X - 1, Z + 5), (X - 1, Z + 3), (X - 1, Z + 1), (X, Z), (X + 1, Z)):
        k.set(x, f + 31, z, DECK).set(x, f + 32, z, 'iron_bars')
    k.set(X + 3, f + 31, Z + 6, DECK).set(X + 3, f + 32, Z + 6, 'iron_bars').set(X + 1, f + 31, Z + 6, DECK).set(X + 1, f + 32, Z + 6, 'iron_bars').set(X - 1, f + 31, Z + 4, DECK).set(X - 1, f + 32, Z + 4, 'iron_bars').set(X - 1, f + 31, Z + 2, DECK).set(X - 1, f + 32, Z + 2, 'iron_bars')
    k.fill(X - 1, f + 32, Z + 3, X - 1, f + 36, Z + 3, 'iron_bars').set(X - 1, f + 37, Z + 3, ON)
    # The belly: the galley.
    k.set(X + 5, f, Z - 1, 'smoker[facing=west,lit=true]').fill(X + 5, f + 1, Z - 1, X + 5, f + 5, Z - 1, 'polished_blackstone_wall').set(X + 5, f, Z, 'barrel[facing=up]').set(X + 5, f + 1, Z, 'decorated_pot').set(X + 5, f, Z + 1, 'cauldron')
    k.table(X, f, Z + 3, 3, 2, 'spruce', ('cake', 'candle[candles=2,lit=true]')).chair(X - 1, f, Z + 3, 'east').chair(X, f, Z + 5, 'north').chair(X + 2, f, Z + 5, 'north').set(X + 1, f + 5, Z + 2, HANG)
    k.set(X, f, Z - 5, 'barrel[facing=up]').set(X + 1, f, Z - 5, 'barrel[facing=south]').set(X + 1, f + 1, Z - 5, 'barrel[facing=south]')
    # The raised thigh is a stair to the knee, and the knee has a lid.
    for i in range(12):
        x = X + 5 + round(i * 0.32)
        k.air(x, f + i + 1, Z + 3 + i, x + 1, f + i + 4, Z + 3 + i)
        k.set(x, f + i, Z + 3 + i, 'waxed_cut_copper_stairs[facing=south]').set(x + 1, f + i, Z + 3 + i, 'waxed_cut_copper_stairs[facing=south]')
        k.set(x, f + i - 1, Z + 3 + i, DECK).set(x + 1, f + i - 1, Z + 3 + i, DECK)
    s.put(k, P, s.both(s.ball(P, (X + 9.4, f + 14.4, Z + 14.6), 3.1), 11.6 - top), 'air')
    k.fill(X + 8, f + 11, Z + 14, X + 10, f + 11, Z + 17, DECK).air(X + 8, f + 12, Z + 13, X + 10, f + 15, Z + 15)
    k.air(X + 9, f + 12, Z + 16, X + 9, f + 17, Z + 16).fill(X + 9, f + 12, Z + 17, X + 9, f + 18, Z + 17, 'cc:hull_plate')
    for y in range(f + 12, f + 19):
        k.set(X + 9, y, Z + 16, 'ladder[facing=north]')
    k.air(X + 8, f + 19, Z + 13, X + 10, f + 22, Z + 17).set(X + 11, f + 15, Z + 14, HANG)
    k.set(X + 7, f + 19, Z + 13, LAMP)
    # Bunks, with the lockers they came down with.
    v = f + 7
    k.bed(X + 5, v, Z + 1, 'south', 'brown').bed(X + 2, v, Z + 7, 'west', 'brown').bed(X - 3, v, Z + 6, 'west', 'red')
    k.set(X + 5, v, Z, 'barrel[facing=up]').set(X + 5, v + 1, Z, 'candle[candles=2,lit=true]').set(X + 3, v, Z + 7, 'barrel[facing=up]').set(X + 3, v + 1, Z + 7, 'flower_pot').set(X - 2, v, Z + 7, 'barrel[facing=up]')
    k.set(X + 2, v, Z - 4, 'chiseled_bookshelf[facing=south]').set(X + 3, v, Z - 4, 'chiseled_bookshelf[facing=south]').set(X + 1, f + 12, Z + 3, HANG)
    k.stand(X + 2, v, Z + 3, yaw=200, look='walker_frame')
    # The tackle room: spools, floats and what they tried for bait.
    v = f + 14
    for x, z, one in ((X + 6, Z + 3, 'red_concrete'), (X + 6, Z + 5, 'white_concrete'), (X - 6, Z + 5, 'red_concrete')):
        k.set(x, v, z, 'barrel[facing=up]').set(x, v + 1, z, one)
    k.fill(X - 1, v, Z + 8, X + 1, v, Z + 8, 'spruce_slab[type=top]').set(X - 1, v + 1, Z + 8, 'grindstone[face=floor,facing=south]').set(X + 1, v + 1, Z + 8, 'lantern').set(X, v, Z + 7, 'spruce_stairs[facing=north]')
    k.set(X - 7, v, Z + 2, 'fletching_table').set(X - 7, v, Z + 3, 'loom[facing=east]').set(X + 5, v, Z - 1, 'smithing_table').set(X, v + 5, Z + 3, HANG)
    k.loot(X + 6, v, Z + 1, 'west', kind='barrel')
    # The head: a seat, a console and the one lamp.
    v = f + 21
    k.chair(X, v, Z + 4, 'south', 'polished_blackstone_stairs').set(X - 1, v, Z + 4, 'polished_blackstone_wall').set(X + 1, v, Z + 4, 'polished_blackstone_wall').fill(X, v, Z + 3, X, v + 2, Z + 3, 'brown_terracotta')
    for x in range(-3, 4):
        k.set(X + x, v, Z + 7, 'polished_blackstone_stairs[facing=south,half=top]' if abs(x) < 3 else 'polished_blackstone')
        k.set(X + x, v, Z + 8, 'polished_blackstone')
        if x in (-2, 0, 2):
            k.set(X + x, v + 1, Z + 8, 'lever[face=floor,facing=south]')
    k.set(X - 1, v + 1, Z + 8, 'redstone_block').set(X + 1, v + 1, Z + 8, 'polished_blackstone_button[face=floor,facing=south]').set(X + 3, v + 1, Z + 8, 'observer[facing=north]')
    k.loot(X - 4, v, Z + 2, 'east')
    k.note(X - 4, v, Z + 5, "Pilot's Log", 'Day 2. The frame walks better than I do. Drius calls the steps out and all I have to do is agree.\nDay 11. Nothing to report. The sand is the report.',
           'Day 30. The paint is coming off the legs in sheets. The lamp is fine. The lamp is always fine.\nDay 31. I tested the latches. The latches are green. I am still in it.', facing='east')
    lunch(k, X, Z, S)
    # What he dug before he was a soldier.
    k.note(X - 15, f, Z + 20, 'What It Was', 'One machine that dug clay. It was read on a working day with the engine on.',
           'The system copied what it saw. It saw something large that would not stop.', facing='west')
    k.zone('subject', X - 16, f, Z + 20, X - 16, f, Z + 20)


# the Engine Room

GREEN = {'waxed_weathered_copper': 6, 'waxed_weathered_cut_copper': 1}


def washing(k, a, b, things, sag=2.0):
    """A line between two points with what the crew owns on it. Every thing is a colour, or a colour with + for trousers."""
    line = s.sag(a, b, sag, 24)
    axis = 'x' if abs(b[0] - a[0]) > abs(b[2] - a[2]) else 'z'
    s.thread(k, line, 'iron_chain[axis=%s]' % axis)
    for i, one in enumerate(things):
        x, y, z = line[round((i + 0.8) * 24 / (len(things) + 0.6))]
        x, y, z = round(x), round(y), round(z)
        shape = ((0, -1), (0, 0), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1), (3, -1), (3, 1)) if one.endswith('+') else ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (1, -2), (1, -1), (1, 0), (1, 1), (1, 2), (2, -1), (2, 0), (2, 1), (3, -1), (3, 0), (3, 1))
        for u, v in shape:
            p = (x + v, y - 1 - u, z) if axis == 'x' else (x, y - 1 - u, z + v)
            k.soft(*p, one.rstrip('+') + '_wool')
    return k


def engine_room(c):
    S = 5
    k = Drift(c.build('rustsea_engine_room', (100, S + 62, 62), 'a carrier that fell on its back; it stopped needing fuel a while ago and went on running, so its legs still walk and the crew hang the washing on them'), S)
    f, cx, cz = S + 1, 48, 30
    cy = f + 7
    deck = cy + 9
    P = s.space(0, 0, 0, k.size[0] - 1, k.size[1] - 1, k.size[2] - 1)
    enamel = coat(GREEN, f - 5, 30, worn=0.02, seed=4)
    lit, wide = pixels('THIS WAY UP')
    # The hull: a tub with a round back to lie on and a flat belly to the sky.
    long = np.abs(P[0] - cx)
    r = np.interp(P[1], [cy - 11, cy - 9, cy - 5, cy + 1, cy + 7, cy + 9], [6.0, 9.4, 12.6, 14.0, 13.6, 12.6])
    pull = np.interp(long, [0, 20, 27, 30], [0, 0, 1.6, 4.2])
    hull = s.both(np.abs(P[2] - cz) - (r - pull), long - 30, P[1] - deck, cy - 11 + pull * 1.2 - P[1])
    ribs = s.both(np.abs(P[2] - cz) - (r - pull) - 1.0, long - 28, P[1] - deck - 0.4, cy - 12 + pull * 1.2 - P[1], np.abs((P[0] - cx + 3) % 12 - 6) - 0.8)

    def skin(x, y, z):
        if y == deck:
            return BELLY if (x - cx) % 8 and (z - cz) % 9 else 'cc:hull_plate'
        return enamel(x, y, z)
    s.put(k, P, hull, skin)
    s.put(k, P, ribs, {'cc:hull_plate': 4, 'cc:rust_scale': 2})
    inside = s.both(np.abs(P[2] - cz) - (r - pull) + 1.7, long - 28.4, P[1] - deck + 1.6, cy - 9.6 + pull * 1.2 - P[1])
    s.put(k, P, inside, 'air')
    s.put(k, P, s.both(inside, np.abs((P[0] - cx + 3) % 12 - 6) - 0.8, -(np.abs(P[2] - cz) - (r - pull) + 2.6)), {'cc:hull_plate': 4, 'cc:rust_scale': 2})
    # Six legs, each somewhere else in the same step, with their knees out like a beetle's.
    steps = {(-1, 0): (30, 4, 12), (1, 0): (44, -46, -26), (-1, 1): (-26, -54, -34), (1, 1): (0, 0, 0), (-1, 2): (40, -40, -20), (1, 2): (-24, -48, -30)}
    top = None
    for (m, i), (thigh, shin, toe) in steps.items():
        z, still = 0.86, (m, i) == (1, 1)
        hip = (cx - 20 + 20 * i, deck - 2, cz + m * 11.5)
        s.put(k, P, s.drum(P, (hip[0], hip[1], cz + m * 9.0), (hip[0], hip[1], cz + m * 15.0), 4.6), RAW)
        s.put(k, P, s.drum(P, (hip[0], hip[1], cz + m * 15.0), (hip[0], hip[1], cz + m * 16.4), 2.6), PLATE)
        a, b = math.radians(thigh), math.radians(shin)
        knee = (hip[0] + 16 * math.sin(a), hip[1] + 16 * math.cos(a), cz + m * (13.0 if still else 20.0))
        ankle = (knee[0] + 15 * math.sin(b), knee[1] + 15 * math.cos(b), cz + m * (13.0 if still else 17.0))
        leg(k, P, (hip[0], hip[1], cz + m * 12.5), knee, ankle, enamel, z, side=(0, 0, 1))
        boot(k, P, ankle, 0, toe, enamel, z, roll=180)
        if still:
            top = ankle
    # The face, the wrong way up, with one lamp still lit.
    head(k, P, (cx + 30.5, cy + 5.2, cz), 0, 0, enamel, 1.25, brow=1.6, roll=180)
    # Words on the side of it, which are on their heads now, and an arrow that is right about the way and wrong about everything else.
    for x in range(cx - 30, cx + 28):
        for y in range(cy - 5, cy + 3):
            word = (cx + 23 - x, y - (cy - 3)) in lit
            arrow = abs(x - cx + 26) <= (y - cy + 4 if y < cy - 1 else 1) and y > cy - 5
            z = next((z for z in range(cz + 17, cz + 7, -1) if not k.empty(x, y, z)), None)
            if z and (word or arrow):
                k.set(x, y, z, 'white_concrete')
    engine(k, P, cx, cy, cz, f, deck)
    engine_crew(k, P, cx, cy, cz, S, f, deck, top)
    # The wind has been piling flakes against the side it comes from.
    k.dune(cx - 8, cz - 16, 24, 9, 9, 3).dune(cx + 20, cz - 14, 10, 8, 5).dune(cx - 27, cz - 12, 9, 8, 5).dune(cx + 33, cz + 9, 9, 7, 3.2).dune(cx + 4, cz + 17, 16, 6, 2.4).dune(cx - 22, cz + 18, 8, 5, 2)
    evidence(k, cx - 43, cz + 14, f)
    k.settle()


def evidence(k, x, z, f):
    """What he fell over."""
    for a in range(-3, 4):
        for b in range(-3, 4):
            if abs(a) + abs(b) < 6:
                k.set(x + a, f - 1, z + b, FLAKE if abs(a) + abs(b) > 1 else 'cc:rust_scale')
    k.set(x, f, z, 'stone_brick_slab[type=bottom]')
    for a, b in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        k.set(x + a, f, z + b, 'spruce_fence').set(x + a, f + 1, z + b, LAMP)
    for a in (-1, 0, 1):
        k.set(x + a, f, z - 2, 'iron_chain[axis=x]').set(x + a, f, z + 2, 'iron_chain[axis=x]').set(x - 2, f, z + a, 'iron_chain[axis=z]')
    k.note(x + 2, f, z, 'Exhibit One', 'This is what he fell over. It has been measured twice. It comes up to the ankle of a man.\nDRIUS: Obstacle negligible.',
           'Please do not move it. If we ever stand up again we want to go round it.', facing='east')
    for i, (a, b) in enumerate(((6, -3), (9, -5), (5, 3))):
        k.set(x + a, f, z + b, ('cc:hull_plate', 'iron_bars', 'cc:rust_scale')[i])


def engine(k, P, cx, cy, cz, f, deck):
    """It hangs over your head, because this is the ceiling only since it fell."""
    x0, y0 = cx - 3, f + 10
    # The hatch over it, with its two doors standing open.
    k.air(x0 - 9, deck - 1, cz - 5, x0 + 9, deck, cz + 5)
    for z in (cz - 6, cz + 6):
        m = 1 if z > cz else -1
        for x in range(x0 - 10, x0 + 11):
            for u in range(0, 8):
                k.set(x, deck + u, z + m * (u // 3), 'cc:hull_plate' if x in (x0 - 10, x0 + 10) or u in (0, 7) or (x - x0) % 5 == 0 else BELLY)
    k.fill(x0 - 10, deck, cz - 5, x0 - 10, deck, cz + 5, 'cc:hull_plate').fill(x0 + 10, deck, cz - 5, x0 + 10, deck, cz + 5, 'cc:hull_plate')
    # The axle runs from side to side and a shaft along each wall takes the turning to the legs.
    s.put(k, P, s.drum(P, (x0, y0, cz - 12), (x0, y0, cz + 12), 1.1), IRON)
    for m in (-1, 1):
        s.put(k, P, s.drum(P, (cx - 22, y0 + 1, cz + m * 10.4), (cx + 20, y0 + 1, cz + m * 10.4), 0.8), 'waxed_copper_block')
        gear(k, x0, y0, cz + m * 9, 3, 'z', 'waxed_exposed_copper', 'waxed_exposed_copper', holes=0)
        for i in range(3):
            gear(k, cx - 20 + 19 * i, y0 + 2, cz + m * 10, 2, 'x', 'cc:hull_plate', 'cc:hull_plate', holes=0)
    # The flywheel.
    s.put(k, P, s.hoop(P, (x0, y0, cz), (0, 0, 1), 7.2, 1.2, 1.4), {'waxed_copper_block': 5, 'waxed_cut_copper': 1})
    for i in range(6):
        a = TAU * (i + 0.3) / 6
        s.put(k, P, s.limb(P, (x0, y0, cz), (x0 + 6.4 * math.cos(a), y0 + 6.4 * math.sin(a), cz), 0.7), 'cc:hull_plate')
    s.put(k, P, s.drum(P, (x0, y0, cz - 2), (x0, y0, cz + 2), 2.0), IRON)
    # Rod and cylinder.
    s.put(k, P, s.limb(P, (x0 + 3.2, y0 + 3.0, cz + 2), (x0 + 11, y0, cz + 2), 0.8), IRON)
    s.put(k, P, s.limb(P, (x0 + 11, y0, cz + 1), (x0 + 15, y0, cz + 1), 0.7), 'iron_block')
    s.put(k, P, s.drum(P, (x0 + 14, y0, cz + 0.5), (x0 + 23, y0, cz + 0.5), 3.0), {'waxed_copper_block': 4, 'waxed_exposed_copper': 2})
    for x in (x0 + 14, x0 + 18.5, x0 + 23):
        s.put(k, P, s.hoop(P, (x, y0, cz + 0.5), (1, 0, 0), 3.1, 0.7, 0.6), 'cc:hull_plate')
        k.fill(round(x), y0 + 3, cz, round(x), deck - 1, cz, 'cc:hull_plate')
    # The boiler, over the way in, with its fire door hanging open and the coal on the floor.
    s.put(k, P, s.drum(P, (cx - 25, y0 + 0.4, cz), (cx - 13.5, y0 + 0.4, cz), 4.2), {'cc:rust_scale': 3, 'terracotta': 2, 'waxed_copper_block': 1})
    for x in (cx - 25, cx - 21, cx - 17, cx - 13.4):
        s.put(k, P, s.hoop(P, (x, y0 + 0.4, cz), (1, 0, 0), 4.2, 0.7, 0.6), DARK)
    k.fill(cx - 24, y0 + 4, cz, cx - 14, deck - 1, cz, 'cc:hull_plate')
    k.air(cx - 20, y0 - 4, cz - 1, cx - 18, y0 - 1, cz + 1).fill(cx - 20, y0 - 1, cz - 1, cx - 18, y0 - 1, cz + 1, 'black_concrete')
    k.fill(cx - 17, y0 - 7, cz - 1, cx - 17, y0 - 5, cz + 1, 'cc:hull_plate')
    for x in range(cx - 22, cx - 15):
        for z in range(cz - 3, cz + 4):
            d = math.hypot(x - cx + 19, z - cz)
            if d < 3.3:
                k.fill(x, f, z, x, f + (1 if d < 1.6 else 0), z, 'coal_block')
    # Steam, still.
    k.set(x0 + 5, deck - 2, cz - 4, 'cc:hull_plate').set(x0 + 5, deck - 1, cz - 4, 'campfire[lit=true]')
    k.fill(x0 - 9, deck - 2, cz + 5, x0 + 9, deck - 2, cz + 5, 'cc:hull_plate').fill(x0 - 9, deck - 2, cz - 5, x0 + 9, deck - 2, cz - 5, 'cc:hull_plate')


def engine_crew(k, P, cx, cy, cz, S, f, deck, top):
    # A floor laid over the pipes of the old ceiling.
    for x in range(cx - 28, cx + 29):
        for z in range(cz - 12, cz + 13):
            if k.b.grid.get((x, S, z)) == 'air' or k.b.grid.get((x, S + 1, z)) == 'air':
                k.set(x, S, z, 'spruce_planks' if (x // 5 + z // 3) % 4 else DECK)
    # In at the tail, under the ramp. The ramp was hinged at the bottom, so now it is an awning.
    k.air(cx - 31, f, cz - 4, cx - 27, f + 6, cz + 4).air(cx - 31, f + 7, cz - 3, cx - 27, f + 7, cz + 3)
    for y in range(f, f + 8):
        for z in (cz - 5, cz + 5):
            k.set(cx - 30, y, z, 'cc:hull_plate').set(cx - 29, y, z, 'cc:hull_plate')
    k.fill(cx - 30, f + 8, cz - 5, cx - 29, f + 8, cz + 5, 'cc:hull_plate').fill(cx - 31, S, cz - 4, cx - 28, S, cz + 4, 'spruce_planks')
    for i in range(10):
        for z in range(cz - 5, cz + 6):
            k.set(cx - 31 - i, f + 8 - (i + 1) // 6, z, 'cc:hull_plate' if abs(z - cz) == 5 or i in (0, 9) or i % 3 == 0 else {'yellow_terracotta': 3, 'cc:rust_scale': 1})
    for z in (cz - 5, cz + 5):
        k.fill(cx - 39, f, z, cx - 39, f + 6, z, 'stripped_spruce_log[axis=y]')
        k.set(cx - 39, S, z, 'cc:hull_plate')
    k.set(cx - 38, f + 6, cz, HANG).set(cx - 33, f + 7, cz - 3, HANG)
    k.set(cx - 37, f, cz + 4, 'barrel[facing=up]').set(cx - 36, f, cz + 4, 'barrel[facing=east]').set(cx - 36, f + 1, cz + 4, 'decorated_pot').set(cx - 38, f, cz - 4, 'spruce_stairs[facing=north]').set(cx - 37, f, cz - 4, 'spruce_stairs[facing=north]')
    # The catwalk on the south side. It is made of plates that look like floor.
    y = f + 6
    for x in range(cx - 23, cx + 21):
        for z in range(cz + 7, cz + 12):
            if k.b.grid.get((x, y, z)) == 'air' or k.b.grid.get((x, y + 1, z)) == 'air':
                if z == cz + 7:
                    k.set(x, y, z, 'cc:hull_plate').set(x, y + 1, z, 'iron_bars')
                else:
                    k.set(x, y, z, 'cc:thin_plate' if (x * 3 + z) % 7 == 0 else DECK)
    for x in range(cx - 22, cx + 21, 7):
        k.set(x, y - 1, cz + 7, HANG if x % 2 else 'cc:hull_plate').set(x, y + 2, cz + 7, 'iron_chain[axis=y]').set(x, y + 3, cz + 7, 'iron_chain[axis=y]')
    # One stair from the floor to the catwalk and out on the belly.
    winding(k, cx + 23, cz + 7, f, deck, 'waxed_cut_copper', 'cc:hull_plate', turn=5)
    for x in range(cx + 20, cx + 27):
        for z in range(cz + 4, cz + 11):
            if max(abs(x - cx - 23), abs(z - cz - 7)) == 2 and k.get(x, deck, z) not in (None, 'air') and (x, z) not in ((cx + 21, cz + 6), (cx + 21, cz + 7), (cx + 21, cz + 8)):
                k.set(x, deck + 1, z, 'iron_bars')
    for x in (cx + 19, cx + 20, cx + 21):
        k.set(x, y, cz + 7, DECK).air(x, y + 1, cz + 7, x, y + 3, cz + 7).set(x, y, cz + 8, DECK)
    # Bunks on the north side with the sand behind them.
    for i in range(5):
        x = cx - 9 + i * 5
        k.bed(x, f, cz - 7, 'north', ('red', 'brown', 'brown', 'light_gray', 'red')[i]).set(x + 1, f, cz - 8, 'barrel[facing=up]').set(x + 1, f + 1, cz - 8, LAMP if i % 2 else 'decorated_pot')
        k.set(x + 2, f, cz - 8, 'chiseled_bookshelf[facing=south]' if i in (1, 3) else 'barrel[facing=south]')
    # The table where they wait for it to stop.
    k.table(cx + 14, f, cz - 1, 5, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake')).bench(cx + 14, f, cz - 2, 'south', 3).bench(cx + 18, f, cz + 1, 'north', 3)
    k.set(cx + 24, f, cz - 6, 'smoker[facing=west,lit=true]').set(cx + 24, f, cz - 5, 'barrel[facing=up]').set(cx + 24, f + 1, cz - 5, 'flower_pot').set(cx + 24, f, cz - 4, 'cauldron')
    # Tools under the catwalk.
    k.set(cx + 2, f, cz + 9, 'anvil[facing=east]').set(cx + 5, f, cz + 9, 'smithing_table').set(cx + 6, f, cz + 9, 'grindstone[face=floor,facing=north]').set(cx - 5, f, cz + 9, 'barrel[facing=up]').set(cx - 4, f, cz + 9, 'barrel[facing=north]').set(cx - 4, f + 1, cz + 9, 'barrel[facing=north]')
    k.set(cx - 12, f, cz + 9, 'blast_furnace[facing=north]').set(cx - 13, f, cz + 9, 'coal_block').set(cx + 11, f, cz + 9, 'barrel[facing=up]').set(cx + 11, f + 1, cz + 9, LAMP)
    k.stand(cx - 9, f, cz + 8, yaw=180, look='walker_frame')
    k.loot(cx + 8, f, cz + 9, 'north').loot(cx - 21, y + 1, cz + 9, 'east', kind='barrel')
    k.note(cx + 9, y + 1, cz + 10, 'Coolant Board', "Coolant low. Coolant is always low. I have written it on the board so that it is somebody's problem.",
           'Entry 40. The engine stopped needing fuel a while ago. It still runs. Nobody wants to be the one who asks what on.', facing='north')
    # Through the neck into the head, where the seat is on the ceiling.
    k.air(cx + 20, f, cz - 2, cx + 32, f + 6, cz + 2).fill(cx + 20, S, cz - 2, cx + 26, S, cz + 2, 'spruce_planks')
    for x in range(cx + 25, cx + 39):
        for z in range(cz - 8, cz + 9):
            if x > cx + 25 and (k.b.grid.get((x, f, z)) == 'air' or k.b.grid.get((x, f + 1, z)) == 'air'):
                k.set(x, f, z, 'spruce_planks' if (x + z) % 5 else DECK)
    k.fill(cx + 25, f, cz - 2, cx + 25, f, cz + 2, 'spruce_stairs[facing=east]')
    v = cy + 4
    k.set(cx + 31, v, cz, 'polished_blackstone_stairs[facing=west,half=top]').set(cx + 30, v, cz, 'brown_terracotta').set(cx + 30, v - 1, cz, 'brown_terracotta').set(cx + 30, v - 2, cz, 'brown_terracotta')
    for x in (cx + 30, cx + 31):
        for y0 in range(v + 1, v + 6):
            if k.b.grid.get((x, y0, cz)) == 'air':
                k.set(x, y0, cz, 'cc:hull_plate')
    k.set(cx + 31, v - 1, cz - 1, 'iron_chain[axis=y]').set(cx + 31, v, cz - 1, 'cc:hull_plate').set(cx + 31, v - 2, cz - 1, 'iron_chain[axis=y]').set(cx + 31, v - 1, cz + 1, 'iron_chain[axis=y]').set(cx + 31, v, cz + 1, 'cc:hull_plate')
    k.loot(cx + 34, f + 1, cz + 4, 'north')
    k.note(cx + 34, f + 1, cz - 4, 'Day One', 'Fell over at ten past two.\nDRIUS: Pace excellent. The ground is no longer in the way.', 'Day 8. We have told him. He says that nobody has ever walked this far without arriving.', facing='south')
    k.set(cx + 35, f + 1, cz + 2, 'barrel[facing=up]').set(cx + 35, f + 2, cz + 2, LAMP).set(cx + 29, f + 1, cz + 5, 'spruce_stairs[facing=south]').set(cx + 30, f + 1, cz + 5, 'barrel[facing=up]').set(cx + 30, f + 2, cz + 5, 'candle[candles=3,lit=true]')
    k.set(cx + 29, f + 1, cz - 5, 'barrel[facing=up]').set(cx + 30, f + 1, cz - 5, 'chiseled_bookshelf[facing=south]')
    # The belly: washing, a table in the lee of a hatch door and the leg that never moved, which is a tower.
    d = deck + 1
    x, z = round(top[0]), round(top[2])
    k.air(x - 1, d, cz + 8, x + 1, d + 2, cz + 10)
    winding(k, x, z, d, round(top[1]) + 5, 'waxed_cut_copper', 'cc:hull_plate', turn=6)
    k.air(x - 1, d, z - 4, x + 1, d + 2, z - 2)
    k.fill(x - 1, deck, z - 4, x + 1, deck, z - 2, DECK).set(x, d + 3, z - 4, HANG)
    washing(k, (cx - 12, d + 10, cz - 16), (cx - 9, d + 9, cz + 16), ('white', 'light_gray+', 'red', 'brown+', 'white'), sag=1.6)
    washing(k, (cx + 28, d + 10, cz - 16), (cx + 14, d + 12, cz + 16), ('brown', 'white+', 'white', 'light_gray', 'red+'), sag=1.6)
    k.table(cx + 13, d, cz - 4, 3, 2, 'spruce', ('candle[candles=2,lit=true]',)).chair(cx + 12, d, cz - 4, 'east').chair(cx + 16, d, cz - 3, 'west').set(cx + 14, d + 1, cz - 3, 'cake')
    k.set(cx + 19, d, cz - 5, 'campfire[lit=true]').set(cx + 20, d, cz - 7, 'barrel[facing=up]').set(cx + 21, d, cz - 7, 'barrel[facing=south]').set(cx + 20, d + 1, cz - 7, 'decorated_pot')
    k.set(cx - 20, d, cz - 3, 'cauldron').set(cx - 20, d, cz - 2, 'barrel[facing=up]').set(cx - 20, d + 1, cz - 2, 'white_wool').set(cx - 21, d, cz + 2, 'spruce_stairs[facing=west]').set(cx - 21, d, cz + 3, 'spruce_stairs[facing=west]')
    k.soft(cx + 26, deck - 1, cz - 12, 'cc:hull_plate')
    for x0 in (cx - 26, cx + 26):
        for z0 in (cz - 7, cz + 7):
            k.lamp(x0, d, z0, 3, 'spruce_fence', None, LAMP, 'cc:hull_plate')
    # On the sole of it.
    y = round(top[1]) + 6
    guard(k, x - 9, z - 6, x + 11, z + 6, y - 2, y + 3, 'iron_bars', skip={(x + a, z + b) for a in range(-2, 3) for b in range(-2, 3)})
    k.fill(x + 9, y + 1, z, x + 9, y + 4, z, 'iron_bars').set(x + 9, y + 5, z, ON)
    k.set(x + 6, y + 1, z + 2, 'spruce_stairs[facing=west]').set(x + 6, y + 1, z + 3, 'barrel[facing=up]').set(x + 6, y + 2, z + 3, 'candle[candles=2,lit=true]')
    k.loot(x + 7, y + 1, z - 3, 'south')
    k.note(x + 4, y + 1, z - 2, 'Legs, Timetable', 'Leg 1: Tuesday.\nLeg 2: Tuesday, later.\nLeg 3: does not say.\nLeg 4: Friday. Mind your head.\nLeg 5: has not moved. We live in it.\nLeg 6: when you are not looking.',
           'Please do not hang washing on leg 4. It has a good drying wind and it leaves with it.', facing='south')


# the Leg Gantry

TEAL = {'waxed_oxidized_copper': 6, 'waxed_oxidized_cut_copper': 1}
BLUE = {'light_blue_terracotta': 8, 'light_gray_terracotta': 1}
OCHRE = {'yellow_terracotta': 8, 'orange_terracotta': 1}
STEEL = {'smooth_stone': 5, 'iron_block': 2, 'polished_andesite': 2}
INSIDE = ((2, 0), (6.9, 3.0), (7.8, 3.1), (12.6, 4.4), (16.6, 4.5), (19.6, 3.4), (20.5, 2.9), (23, 3.6), (25.8, 2.9), (26.6, 3.5), (31, 4.3), (40, 4.6))


def big_boots(k, P, x, z, f, paint, bare=None):
    """A leg that is only a leg: boot, shin, knee and thigh up to an open hip, hollow all the way. bare is where its plate is off. Returns the shape of the room in it."""
    n = 1.25

    def skin(a, b, c):
        return PLATE if bare and bare[0] < b < bare[1] else paint(a, b, c)
    leg(k, P, (x, f + 39, z), (x, f + 23, z), (x, f + 7, z), skin, n, side=(1, 0, 0))
    r = np.sqrt((P[0] - x) ** 2 + (P[2] - z) ** 2)
    s.put(k, P, s.both(r - 4.3, np.abs(P[1] - f - 23) - 5), RAW, soft=True)
    Q = boot(k, P, (x, f + 7, z), 90, 0, paint, n)
    s.put(k, P, s.hoop(P, (x, f + 39, z), (0, 1, 0), 5.5, 0.9, 1.0), RAW)
    s.put(k, P, s.both(r - 7, f + 39.6 - P[1], P[1] - f - 44), 'air')
    tube = np.maximum(r - np.interp(P[1] - f, [u for u, _ in INSIDE], [v for _, v in INSIDE]), np.abs(P[1] - f - 25) - 18)
    foot = s.both(s.melt(s.egg(Q, (3.4, -2.2, 0), (6.3, 2.9, 3.5)), s.egg(Q, (0, 0, 0), (3.3, 3.6, 3.1)), 2.0) * n, f + 1.5 - P[1])
    s.put(k, P, np.minimum(tube, foot), 'air')
    return tube


def footprint(k, x, z, S, deep=2):
    """Where a boot has been, going south. z is its ankle."""
    for a in range(-8, 9):
        for b in range(-9, 17):
            d = min(math.hypot(max(0, abs(b - 6) - 3.5) / 5.0, a / 6.0), math.hypot(max(0, abs(b + 2) - 1.5) / 3.2, a / 5.0))
            if d < 1:
                tread = b % 4 == 0 and -4 < b < 13
                k.air(x + a, S - deep + 1 + tread, z + b, x + a, S, z + b).set(x + a, S - deep + tread, z + b, 'cc:rust_scale' if tread else FLAKE)
            elif d < 1.28 and (a * 7 + b * 3) % 5:
                k.soft(x + a, S + 1, z + b, FLAKE)


def leg_gantry(c):
    S = 5
    k = Drift(c.build('rustsea_leg_gantry', (76, S + 66, 84), 'a crane as high as a cathedral with two legs of iron men standing in it up to the hip, the tools for getting somebody out of them still stuck in, and the third leg walking off over the fence'), S)
    f, zc, one, two, three = S + 1, 17, 17, 37, 57
    P = s.space(0, 0, 0, k.size[0] - 1, k.size[1] - 1, k.size[2] - 1)
    ochre = coat(OCHRE, f + 4, 60, worn=-0.02, seed=9)

    def hazard(x, y, z):
        return ('black_concrete' if (x + y + z) // 2 % 2 else 'yellow_terracotta') if y < f + 9 else ochre(x, y, z)
    # The crane: two trestles on wheels and a box of girders across.
    for x in (5, 69):
        for m in (-1, 1):
            s.put(k, P, s.box(P, (x, f + 2.6, zc + m * 15), (1.6, 1.1, 4.6), 0.4), hazard)
            for u in (-3, 3):
                s.put(k, P, s.drum(P, (x - 0.6, f + 1.2, zc + m * 15 + u), (x + 0.6, f + 1.2, zc + m * 15 + u), 1.9), IRON)
                s.put(k, P, s.drum(P, (x - 1.6, f + 1.2, zc + m * 15 + u), (x + 1.6, f + 1.2, zc + m * 15 + u), 0.6), DARK)
            s.put(k, P, s.limb(P, (x, f + 3, zc + m * 15), (x, f + 48, zc + m * 4.5), 1.7, 1.5), hazard)
        for u, w in ((15, 11.8), (31, 8.2)):
            s.put(k, P, s.limb(P, (x, f + u, zc - w), (x, f + u, zc + w), 1.1), ochre)
        for (u0, w0), (u1, w1) in (((4, 14), (15, 11)), ((16, 11), (31, 7.5)), ((32, 7.5), (47, 4))):
            for m in (-1, 1):
                k.line((x, f + u0, zc - m * w0), (x, f + u1, zc + m * w1), 'cc:hull_plate')
        for z in range(0, 62):
            k.set(x, S, z, 'smooth_stone')
            if z % 3 == 0:
                k.fill(x - 2, S, z, x - 1, S, z, 'spruce_planks').fill(x + 1, S, z, x + 2, S, z, 'spruce_planks')
    b0, b1 = f + 47, f + 53
    for x in range(1, 75):
        for z in range(zc - 3, zc + 4):
            k.set(x, b0, z, 'cc:hull_plate' if x % 6 == 0 or z in (zc - 3, zc + 3) else DECK)
        for y in range(b0, b1 + 1):
            k.set(x, y, zc + 4, ochre(x, y, zc + 4) if y in (b0, b1) else OCHRE)
            if y in (b0, b1):
                k.set(x, y, zc - 4, ochre(x, y, zc - 4))
        u = x % 12
        k.set(x, b0 + 1 + (u if u < 6 else 11 - u) * 5 // 6, zc - 4, OCHRE)
        if x % 6 == 1:
            k.fill(x, b0, zc - 4, x, b1, zc - 4, OCHRE).fill(x, b1, zc - 4, x, b1, zc + 4, OCHRE)
    for x in (1, 74):
        k.fill(x, b0 + 1, zc - 3, x, b0 + 1, zc + 3, 'iron_bars')
    letters(k, 'VERY GOOD GANTRY', 38, b1 - 1, zc + 4, 'south', 'black_concrete')
    # Bays with their numbers. They were very sure that there would be three.
    for i, x in enumerate((one, two, three)):
        for a in range(-9, 10):
            for z in range(4, 37):
                edge = abs(a) > 7 or z in (4, 5)
                if grit(x + a, 3, z, 4.0, 8) < (0.5 if edge else 0.62):
                    k.set(x + a, S, z, ('black_concrete' if (a + z) // 2 % 2 else 'yellow_terracotta') if edge else DECK)
        lit, _ = pixels(str(i + 1))
        for u, v in lit:
            k.set(x - 1 + u, S, 32 + v, 'white_concrete')
    room = big_boots(k, P, one, zc, f, coat(TEAL, f - 6, 46, worn=0.0, seed=2), bare=(f + 8, f + 20))
    dark = big_boots(k, P, two, zc, f, coat(BLUE, f - 6, 46, worn=0.0, seed=6))
    s.put(k, P, s.both(s.hoop(P, (one, f + 9, zc), (0, 1, 0), 4.9, 0.9, 1.0), -room), RAW)
    first_leg(k, P, one, zc, f, room)
    second_leg(k, P, two, zc, f, dark)
    third_bay(k, P, three, zc, f, S, b0, b1, ochre)
    gantry_cabin(k, zc, f, b0)
    walking_leg(k, P, three, f, S)
    shin_shed(k, P, f, S)
    # Between it and the world, a fence for legs.
    for x in range(0, 76):
        if x not in (4, 5, 6, 68, 69, 70) and abs(x - 26) > 3 and grit(x, 1, 37, 6, 3) < 0.72:
            k.set(x, f, 38, 'spruce_fence')
            if x % 9 == 0:
                k.set(x, f + 1, 38, 'red_concrete' if x % 2 else 'white_concrete')
    k.note(31, f, 38, 'Notice', 'Legs are asked to wait inside the fence.', 'Legs will be let out one at a time and only without the man in them.', facing='south')
    k.dune(5, 1, 9, 6, 3).dune(40, 0, 18, 5, 4).dune(72, 24, 6, 12, 3).dune(2, 44, 6, 9, 3.4).dune(30, 74, 12, 8, 3).dune(72, 72, 7, 8, 4).dune(10, 78, 12, 6, 2.6).dune(46, 58, 6, 5, 2)
    k.settle()


def first_leg(k, P, x, z, f, room):
    """The one they live in, because nobody is in it."""
    plates(k, P, room, (f + 9, f + 16, f + 23, f + 30, f + 39), thin=-0.5)
    winding(k, x, z - 1, f + 2, f + 39, 'waxed_cut_copper', 'cc:hull_plate', turn=2)
    # In at the toe cap.
    k.air(x - 1, f + 2, z + 8, x + 1, f + 4, z + 16)
    for y in range(f + 2, f + 6):
        for a in (-2, 2):
            k.set(x + a, y, z + 12, 'waxed_exposed_copper')
    k.fill(x - 2, f + 5, z + 12, x + 2, f + 5, z + 12, 'waxed_exposed_copper').set(x - 2, f + 4, z + 13, 'wall_torch[facing=south]').set(x + 2, f + 4, z + 13, 'wall_torch[facing=south]')
    for i, y in enumerate((f + 1, f)):
        k.fill(x - 1, y, z + 14 + i, x + 1, y, z + 14 + i, 'waxed_cut_copper_stairs[facing=north]')
    k.fill(x - 1, f, z + 14, x + 1, f, z + 14, 'cc:hull_plate').air(x - 1, f + 1, z + 15, x + 1, f + 4, z + 16)
    k.set(x - 3, f, z + 16, 'barrel[facing=up]').set(x - 3, f + 1, z + 16, 'potted_dead_bush').set(x + 3, f, z + 16, 'spruce_stairs[facing=south]')
    # The toes: where they eat.
    k.table(x, f + 2, z + 5, 1, 4, 'spruce', ('candle[candles=3,lit=true]', 'cake', 'decorated_pot'))
    k.chair(x - 1, f + 2, z + 5, 'east').chair(x - 1, f + 2, z + 7, 'east').chair(x + 1, f + 2, z + 6, 'west').chair(x + 1, f + 2, z + 8, 'west')
    k.set(x + 3, f + 2, z + 4, 'smoker[facing=west,lit=true]').set(x + 3, f + 2, z + 5, 'cauldron').set(x + 3, f + 2, z + 6, 'barrel[facing=west]').set(x - 3, f + 2, z + 5, 'barrel[facing=east]').set(x - 3, f + 3, z + 5, LAMP).set(x, f + 7, z + 5, HANG)
    # Two bunk rooms in the shin that has no plate on it.
    for y, left, right in ((f + 10, 'red', 'brown'), (f + 17, 'light_gray', 'brown')):
        k.bed(x - 1, y, z + 3, 'west', left).bed(x + 1, y, z + 3, 'east', right).set(x, y, z + 4, 'barrel[facing=up]').set(x, y + 1, z + 4, LAMP).set(x - 3, y, z + 2, 'chiseled_bookshelf[facing=east]').set(x + 3, y, z + 2, 'barrel[facing=west]')
        for a in (-1, 0, 1):
            porthole(k, (x + a, y + 2, z + 4), (0, 0, 1))
    # The knee: one of them mends the small things here.
    k.set(x, f + 24, z + 3, 'smithing_table').set(x + 1, f + 24, z + 3, 'grindstone[face=floor,facing=north]').set(x - 1, f + 24, z + 3, 'barrel[facing=up]').set(x - 1, f + 25, z + 3, 'candle[candles=2,lit=true]')
    # The thigh: a sitting room with a view of the other one.
    y = f + 31
    k.chair(x - 1, y, z + 3, 'east', 'polished_blackstone_stairs').chair(x + 1, y, z + 3, 'west', 'polished_blackstone_stairs').set(x, y, z + 3, 'barrel[facing=up]').set(x, y + 1, z + 3, 'lantern')
    k.set(x - 3, y, z + 1, 'chiseled_bookshelf[facing=east]').set(x - 3, y + 1, z + 1, 'chiseled_bookshelf[facing=east]').set(x + 3, y, z - 2, 'barrel[facing=west]').set(x + 3, y + 1, z - 2, 'flower_pot')
    for u in (-1, 0, 1):
        for v in (1, 2, 3):
            porthole(k, (x + u, y + v, z + 4), (0, 0, 1))
            porthole(k, (x + 4, y + v, z + u), (1, 0, 0))
    # The hip: a roof terrace and the shoehorn. It did not help.
    y = f + 40
    line = [(f + 38, z - 4.6), (f + 43, z - 5.6), (f + 49, z - 9.0), (f + 55, z - 13.4), (f + 59, z - 15.2)]
    for i in range(80):
        q = i / 79 * (len(line) - 1)
        j = min(int(q), len(line) - 2)
        a, b = line[j], line[j + 1]
        v, w = a[0] + (b[0] - a[0]) * (q - j), a[1] + (b[1] - a[1]) * (q - j)
        wide = np.interp(i / 79, [0, 0.12, 0.35, 0.7, 0.9, 1], [3.6, 4.2, 3.4, 2.4, 2.4, 1.2])
        for u in np.arange(-wide, wide + 0.01, 0.5):
            p = (round(x + u), round(v), round(w - 1.6 + 1.6 * (u / 4.0) ** 2))
            if 0 <= p[2] and not (i in range(68, 74) and abs(u) < 0.8):
                k.set(*p, {'waxed_copper_block': 6, 'waxed_cut_copper': 1})
    k.set(x + 3, y, z + 2, 'spruce_stairs[facing=east]').set(x + 3, y, z + 3, 'barrel[facing=up]').set(x - 3, y, z + 3, 'spruce_stairs[facing=south]').set(x - 4, y, z + 1, 'barrel[facing=up]').set(x - 4, y + 1, z + 1, LAMP)
    for a in range(-6, 7):
        for b in range(-3, 7):
            if 5.2 < math.hypot(a, b) < 6.2 and not (a > 3 and abs(b) < 3) and not k.empty(x + a, y - 1, z + b):
                k.soft(x + a, y, z + b, 'iron_bars')
    k.loot(x - 2, y, z + 4, 'north', kind='barrel')


def porthole(k, p, way, glass='gray_stained_glass'):
    """Glass in the skin of something round: from a cell in the room outward, the last block becomes glass and the ones before it go."""
    x, y, z = p
    walls = []
    for i in range(6):
        q = (x + way[0] * i, y, z + way[2] * i)
        if k.empty(*q):
            if walls:
                break
            continue
        walls.append(q)
    for q in walls[:-1]:
        k.set(*q, 'air')
    if walls:
        k.set(*walls[-1], glass)
    return k


def second_leg(k, P, x, z, f, dark):
    """The one that would not open. It has been open since the Thursday."""
    # The lid, two thirds of it cut and rolled back over the far rim.
    for a in range(-5, 6):
        for b in range(-5, 6):
            if math.hypot(a, b) < 5.2 and a > 2:
                k.set(x + a, f + 39, z + b, STEEL)
    turn = [(2.5, 39.6), (4.3, 41.6), (4.4, 43.8), (2.9, 45.2), (0.9, 45.0), (0.1, 43.6), (1.0, 42.6)]
    gone = 0.0
    for p, q in zip(turn, turn[1:]):
        n = math.dist(p, q)
        for i in range(int(n * 3) + 1):
            g = i / (n * 3)
            u, v = p[0] + (q[0] - p[0]) * g, p[1] + (q[1] - p[1]) * g
            far = 2.5 - (gone + n * g)
            wide = math.sqrt(max(0.0, 29 - far * far))
            for b in range(-int(wide), int(wide) + 1):
                k.set(round(x + u), round(f + v), z + b, STEEL)
        gone += n
    # The opener, still biting.
    C = (x - 1, f + 40.5, z + 5.6)
    for m in (-1, 1):
        end = (C[0] + m * 5.0, C[1] + 1.0, C[2] + 14)
        s.put(k, P, s.limb(P, (C[0] - m * 1.4, C[1], C[2] - 2.6), end, 0.95), STEEL)
        s.put(k, P, s.limb(P, tuple(C[i] + (end[i] - C[i]) * 0.5 for i in range(3)), end, 1.35), 'red_concrete')
    s.put(k, P, s.drum(P, (C[0], C[1] - 1.6, C[2]), (C[0], C[1] + 1.8, C[2]), 1.8), DARK)
    s.put(k, P, s.drum(P, (C[0], C[1] - 2.2, C[2] - 0.2), (C[0], C[1] - 1.4, C[2] - 0.2), 2.6), STEEL)
    s.put(k, P, s.limb(P, (C[0] - 3.2, C[1] + 2.8, C[2]), (C[0] + 3.2, C[1] + 2.8, C[2]), 1.0), STEEL)
    # All the way down on a ladder, past what was let down to him.
    s.put(k, P, s.both(dark - 0.6, P[0] - x + 2.6), PLATE)
    for y in range(f + 2, f + 40):
        k.set(x - 3, y, z, 'cc:hull_plate').set(x - 2, y, z, 'ladder[facing=east]').soft(x - 3, y, z - 1, 'cc:hull_plate').soft(x - 3, y, z + 1, 'cc:hull_plate')
    k.air(x - 2, f + 40, z, x - 1, f + 42, z)
    for y in (f + 10, f + 17, f + 24, f + 31):
        s.put(k, P, s.both(dark - 0.5, np.abs(P[1] - y + 1) - 0.4, x - 1.5 - P[0]), DECK)
    k.set(x + 1, f + 31, z - 2, 'decorated_pot').set(x + 2, f + 31, z - 1, 'decorated_pot').set(x + 2, f + 31, z, 'flower_pot').set(x + 1, f + 31, z + 2, LAMP)
    k.set(x + 1, f + 24, z - 1, 'barrel[facing=up]').set(x + 1, f + 25, z - 1, 'candle[candles=1,lit=true]').set(x + 1, f + 17, z + 2, 'brown_wool').set(x + 2, f + 17, z + 1, 'red_wool').set(x + 2, f + 10, z - 1, LAMP)
    # The crowbar, over a tower for it to turn on, with ropes for five men and one weight.
    bar = {'polished_blackstone': 4, 'black_concrete': 2}
    a, b = (x, f + 22.6, z + 2.4), (x, f + 33.0, z + 33)
    s.put(k, P, s.limb(P, a, b, 1.15), bar)
    s.put(k, P, s.bent(P, [b, (x, f + 34.6, z + 35.4), (x, f + 34.2, z + 37.6), (x, f + 32.6, z + 38.6)], 1.15, 0.9), bar)
    t0, t1, top = z + 16, z + 20, f + 26
    for u in (x - 2, x + 2):
        for w in (t0, t1):
            k.fill(u, f, w, u, top, w, 'stripped_spruce_log[axis=y]').set(u, f - 1, w, 'cc:hull_plate')
    for y in range(f + 5, top + 1, 7):
        k.fill(x - 2, y, t0, x + 2, y, t0, 'stripped_spruce_log[axis=x]').fill(x - 2, y, t1, x + 2, y, t1, 'stripped_spruce_log[axis=x]').fill(x - 2, y, t0, x - 2, y, t1, 'stripped_spruce_log[axis=z]').fill(x + 2, y, t0, x + 2, y, t1, 'stripped_spruce_log[axis=z]')
        k.fill(x - 1, y, t0 + 1, x + 1, y, t1 - 1, 'spruce_planks')
    for i, y0 in enumerate(range(f - 2, top, 7)):
        u = x - 1 if i % 2 else x + 1
        for y in range(max(f, y0 + 1), y0 + 8):
            k.set(u, y, t0 + 1, 'ladder[facing=south]').set(u, y, t0, 'stripped_spruce_log[axis=y]')
    k.set(x - 1, top + 1, t1, 'spruce_fence').set(x + 1, top + 1, t1, 'spruce_fence').set(x - 2, top + 1, t0 + 2, 'spruce_fence').set(x + 2, top + 1, t0 + 2, 'spruce_fence').set(x + 2, top + 1, t1, LAMP)
    k.fill(x - 1, top + 1, t0, x + 1, top + 1, t0, 'spruce_fence')
    for i in range(5):
        w = z + 24 + i * 3
        y = round(f + 22.6 + (w - z - 2.4) * 10.4 / 30.6) - 2
        low = f + (2 if i < 4 else 3) + i % 2
        k.fill(x, low, w, x, y, w, CHAIN).set(x - 1, low, w, 'spruce_fence').set(x + 1, low, w, 'spruce_fence').set(x, low, w, 'spruce_fence')
    k.fill(x, f + 9, z + 38, x, f + 31, z + 38, CHAIN).fill(x - 1, f + 6, z + 37, x + 1, f + 8, z + 39, {'cc:hull_plate': 3, 'iron_block': 2}).set(x, f + 9, z + 38, 'iron_block')
    # The boot, and the door in the heel of it that nobody on the tower ever looked at.
    k.door(x, f + 2, z - 5, 'north', 'spruce_door').air(x, f + 2, z - 4, x, f + 3, z - 3).air(x - 1, f + 2, z - 9, x + 1, f + 5, z - 6)
    for u in (-1, 1):
        k.fill(x + u, f + 2, z - 5, x + u, f + 4, z - 5, 'spruce_planks')
    k.set(x, f + 4, z - 5, 'spruce_planks').fill(x - 1, f + 1, z - 7, x + 1, f + 1, z - 6, 'spruce_planks').set(x, f + 2, z - 6, 'red_carpet').set(x + 1, f + 4, z - 6, 'wall_torch[facing=north]').set(x - 1, f + 2, z - 6, 'potted_red_tulip')
    k.set(x, f + 1, z - 8, 'spruce_stairs[facing=south]').set(x, f, z - 9, 'spruce_stairs[facing=south]').set(x, f, z - 8, 'spruce_planks').set(x + 1, f + 1, z - 8, 'spruce_planks').set(x - 1, f + 1, z - 8, 'spruce_planks').set(x + 1, f + 2, z - 7, 'barrel[facing=up]')
    k.rug(x - 1, z + 3, x + 1, z + 9, f + 2, 'red', 'white')
    k.set(x + 2, f + 2, z + 7, 'spruce_stairs[facing=east]').set(x + 2, f + 2, z + 8, 'barrel[facing=up]').set(x + 2, f + 3, z + 8, 'candle[candles=3,lit=true]').set(x - 2, f + 2, z + 7, 'chiseled_bookshelf[facing=east]').set(x - 2, f + 2, z + 8, 'chiseled_bookshelf[facing=east]').set(x - 2, f + 3, z + 8, 'potted_azalea_bush')
    k.set(x + 3, f + 2, z + 4, 'smoker[facing=west,lit=true]').set(x + 3, f + 2, z + 5, 'barrel[facing=west]').set(x + 3, f + 3, z + 5, 'flower_pot').set(x, f + 7, z + 6, HANG)
    k.bed(x - 3, f + 2, z + 4, 'south', 'light_blue')
    k.loot(x, f + 2, z + 11, 'north')
    k.note(x + 1, f + 2, z + 10, 'Out', 'Got out on the Thursday. Through the back of the heel. It was not hard once nobody was helping.',
           'They were all up on the tower with the big bar and they looked so busy. I did not like to say anything. They let soup down to me at noon. I have had worse.', facing='north')


def third_bay(k, P, x, z, f, S, b0, b1, ochre):
    """Nobody is in it. That was the mistake."""
    footprint(k, x, z - 1, S, 2)
    k.air(x - 2, b0, z - 2, x + 2, b0, z + 2)
    for a in range(-2, 3):
        k.set(x - 3, b0 + 1, z + a, 'iron_bars').set(x + 3, b0 + 1, z + a, 'iron_bars')
    # The crab on top: a drum between two cheeks.
    for u in (-6, 6):
        k.fill(x + u, b1 + 1, z - 4, x + u, b1 + 1, z + 4, 'cc:hull_plate')
        s.put(k, P, s.both(s.drum(P, (x + u - 0.5, b1 + 5, z), (x + u + 0.5, b1 + 5, z), 4.0), b1 + 0.5 - P[1]), ochre)
    s.put(k, P, s.drum(P, (x - 5, b1 + 5, z), (x + 5, b1 + 5, z), 2.6), {'polished_blackstone': 3, 'gray_concrete': 3})
    for u in (-5, 5):
        s.put(k, P, s.drum(P, (x + u - 0.4, b1 + 5, z), (x + u + 0.4, b1 + 5, z), 3.4), RAW)
    k.fill(x + 7, b1 + 1, z - 2, x + 9, b1 + 3, z + 2, PLATE).fill(x + 7, b1 + 4, z - 2, x + 9, b1 + 4, z + 2, DARK).set(x + 8, b1 + 5, z, ON).fill(x + 9, b1 + 5, z - 2, x + 9, b1 + 7, z - 2, 'polished_blackstone_wall')
    # Its hook, and what the leg left of the chains.
    for u in (-1, 1):
        k.fill(x + u, f + 32, z, x + u, b1 + 2, z, CHAIN)
    s.put(k, P, s.box(P, (x, f + 30, z), (2.4, 2.4, 1.4), 0.6), ochre)
    s.put(k, P, s.drum(P, (x, f + 30, z - 2), (x, f + 30, z + 2), 1.5), IRON)
    s.put(k, P, s.bent(P, [(x, f + 27.5, z), (x, f + 25.4, z), (x + 1.8, f + 23.6, z), (x + 1.2, f + 21.4, z), (x - 0.8, f + 21.0, z), (x - 2.0, f + 22.6, z)], 1.0, 0.7), STEEL)
    k.fill(x - 1, f + 16, z, x - 1, f + 20, z, CHAIN).fill(x + 1, f + 18, z, x + 1, f + 20, z, CHAIN)
    s.thread(k, [(x - 7 + i // 3, f, z + 3 + i) for i in range(8)], 'iron_chain[axis=z]')
    s.thread(k, [(x + 5 + i, f, z + 11 + i // 3) for i in range(5)], 'iron_chain[axis=x]')
    k.set(x + 8, f, z - 5, 'spruce_stairs[facing=east]').set(x + 8, f, z - 4, 'barrel[facing=up]').set(x + 8, f + 1, z - 4, 'decorated_pot').set(x + 8, f, z - 6, 'barrel[facing=up]').set(x + 8, f + 1, z - 6, LAMP)


def gantry_cabin(k, z, f, b0):
    x0, x1, z0, z1, y = 24, 30, z - 3, z + 3, f + 39
    k.fill(x0, y, z0, x1, y, z1, 'cc:hull_plate').fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'spruce_planks')
    for x in range(x0, x1 + 1):
        for w in range(z0, z1 + 1):
            if x in (x0, x1) or w in (z0, z1):
                post = x in (x0, x1) and w in (z0, z1) or x == 27
                k.set(x, y + 1, w, RAW).set(x, y + 5, w, RAW)
                for v in (2, 3, 4):
                    k.set(x, y + v, w, 'waxed_exposed_copper' if post else 'gray_stained_glass')
    k.fill(x0 - 1, y + 6, z0 - 1, x1 + 1, y + 6, z1 + 1, PLATE)
    for x in (x0, x1):
        for w in (z0, z1):
            k.fill(x, y + 7, w, x, b0 - 1, w, 'cc:hull_plate')
        k.air(x, y + 1, z - 1, x, y + 3, z)
    k.fill(x0 - 1, y, z - 1, x0 - 1, y, z, DECK).fill(x1 + 1, y, z - 1, x1 + 4, y, z, DECK)
    k.air(22, y + 1, z - 1, 23, y + 3, z).air(31, y + 1, z - 1, 34, y + 3, z).set(27, y + 5, z, HANG)
    # Up through the roof to the girders.
    for v in range(y + 1, b0 + 1):
        k.set(28, v, z0 + 1, 'ladder[facing=south]').set(28, v, z0, 'cc:hull_plate')
    k.air(28, b0 + 1, z0, 28, b0 + 3, z0 + 1)
    # Where the driver sits. He has a view of all three.
    k.chair(27, y + 1, z + 1, 'south', 'polished_blackstone_stairs')
    for x in (26, 27, 28):
        k.set(x, y + 1, z + 2, 'polished_blackstone')
    k.set(26, y + 2, z + 2, 'lever[face=floor,facing=south]').set(27, y + 2, z + 2, 'lever[face=floor,facing=south]').set(28, y + 2, z + 2, 'polished_blackstone_button[face=floor,facing=south]')
    k.set(25, y + 1, z + 2, 'barrel[facing=up]').set(25, y + 2, z + 2, 'potted_cactus').set(29, y + 1, z + 2, 'barrel[facing=up]').set(29, y + 2, z + 2, 'candle[candles=2,lit=true]')
    k.note(29, y + 1, z - 2, 'Fitting List', 'Leg 1 fitted. Leg 2 fitted. Leg 3 was a mistake. It is the one that is still walking.',
           'We built the gantry to get them out of the legs. The legs are the part that would not open. We built it anyway. It is a very good gantry.',
           'DRIUS: Gantry exceeds requirement. Requirement: get men out. Men out: none. Gantry: excellent.', facing='west')
    # The girders are a long room with a wind in it.
    k.loot(72, b0 + 1, z, 'west', kind='barrel').set(72, b0 + 1, z + 1, 'spruce_stairs[facing=east]').set(72, b0 + 1, z - 1, 'barrel[facing=up]').set(72, b0 + 2, z - 1, LAMP)
    for x in range(1, 75, 12):
        k.set(x, b0 + 5, z, HANG)


def walking_leg(k, P, x, f, S):
    """Number three. It stepped over the fence with its heel up and nobody has told it to stop, because nobody is in it to be told."""
    cream = coat(CREAM, f - 4, 46, worn=0.0, seed=12)
    ankle, knee, hip, n = (x, f + 14, 60), (x, f + 26, 72), (x, f + 41, 69), 1.25
    footprint(k, x, 46, S, 2)
    leg(k, P, hip, knee, ankle, cream, n, side=(1, 0, 0))
    boot(k, P, ankle, 90, -42, cream, n)
    s.put(k, P, s.hoop(P, hip, (0, 15, -3), 5.5, 0.9, 1.0), RAW)
    s.put(k, P, s.both(s.lathe(P, hip, knee, [(0, 7), (1, 7)], flat=False), f + 41.4 - P[1]), 'air')
    # In at the back of the heel, up the shin, round the knee and out at the top.
    s.put(k, P, s.both(s.limb(P, (x, f + 15.5, 58), (x, f + 28.0, 71), 2.8), np.abs(P[0] - x) - 1.6), 'air')
    s.put(k, P, s.both(s.ball(P, knee, 3.7), f + 25.5 - P[1]), 'air')
    s.put(k, P, s.both(s.lathe(P, hip, knee, [(0, 4.5), (0.5, 4.3), (0.78, 3.4), (1, 2.9)], flat=False), P[1] - f - 60, f + 26.5 - P[1]), 'air')
    s.put(k, P, s.both(s.lathe(P, hip, knee, [(0, 5.4), (1, 5.4)], flat=False), np.abs(P[1] - f - 40) - 0.4), DECK)
    k.air(x - 1, f + 15, 52, x + 1, f + 17, 58).fill(x - 1, f + 14, 52, x + 1, f + 14, 58, DECK)
    for i in range(12):
        k.air(x - 1, f + 16 + i, 59 + i, x + 1, f + 18 + i, 59 + i)
        k.fill(x - 1, f + 15 + i, 59 + i, x + 1, f + 15 + i, 59 + i, 'waxed_cut_copper_stairs[facing=south]').fill(x - 1, f + 14 + i, 59 + i, x + 1, f + 14 + i, 59 + i, DECK)
    s.put(k, P, s.both(s.ball(P, knee, 4.2), np.abs(P[1] - f - 26) - 0.4), DECK)
    k.air(x - 1, f + 27, 71, x + 1, f + 29, 73).air(x - 1, f + 26, 66, x + 1, f + 26, 69)
    for y in range(f + 27, f + 41):
        k.set(x + 2, y, 71, 'ladder[facing=west]').set(x + 3, y, 71, 'cc:hull_plate')
    k.air(x + 2, f + 41, 71, x + 2, f + 43, 71)
    k.set(x - 2, f + 27, 73, 'barrel[facing=up]').set(x - 2, f + 28, 73, LAMP).set(x, f + 31, 72, 'cc:hull_plate').set(x, f + 30, 72, HANG)
    # The stair they push after it.
    k.fill(x - 2, f + 14, 45, x + 2, f + 14, 51, DECK).fill(x - 2, f + 15, 45, x + 2, f + 15, 45, 'iron_bars').fill(x - 2, f + 15, 46, x - 2, f + 15, 51, 'iron_bars').fill(x + 2, f + 15, 48, x + 2, f + 15, 51, 'iron_bars')
    k.air(x - 1, f + 15, 46, x + 1, f + 17, 52).fill(x - 2, f + 13, 45, x + 2, f + 13, 45, OCHRE)
    for i in range(15):
        X, y = x + 3 + i, f + 14 - i
        if X > 75:
            break
        k.fill(X, y, 46, X, y, 47, 'waxed_cut_copper_stairs[facing=west]').fill(X, y - 1, 46, X, y - 1, 47, 'cc:hull_plate')
        for w in (45, 48):
            k.set(X, y, w, OCHRE).set(X, y + 1, w, 'iron_bars').set(X, y - 1, w, OCHRE)
    for X, low in ((x + 7, f + 9), (x + 13, f + 3)):
        for w in (45, 48):
            k.fill(X, f + 1, w, X, low, w, OCHRE)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    k.set(X + a, f + 1 + b, w, 'black_concrete' if a or b else 'smooth_stone')
    for w in (45, 48):
        k.line((x + 7, f + 5, w), (x + 1, f + 12, w), OCHRE).line((x + 13, f + 2, w), (x + 7, f + 6, w), OCHRE)
    # Somebody has tried to ride it.
    y = f + 41
    k.chair(x, y, 69, 'south', 'polished_blackstone_stairs').set(x, y, 68, 'brown_terracotta').set(x, y + 1, 68, 'brown_terracotta')
    k.fill(x, y, 72, x, y + 1, 72, 'cc:hull_plate')
    for a, b in ((-1, 1), (0, 1), (1, 1), (-1, 2), (1, 2), (-1, 3), (0, 3), (1, 3)):
        k.set(x + a, y + b, 71, 'stripped_spruce_wood')
    k.set(x, y + 2, 71, 'iron_block').set(x, y + 2, 72, 'cc:hull_plate')
    k.set(x - 3, y, 71, 'spruce_fence').set(x - 3, y + 1, 71, 'spruce_fence').set(x - 3, y + 2, 71, 'spruce_planks').set(x - 3, y + 2, 70, 'spruce_planks').set(x - 3, y + 1, 70, 'bell[attachment=ceiling,facing=south]')
    k.fill(x + 3, y, 73, x + 3, y + 2, 73, 'iron_bars').set(x + 3, y + 3, 73, 'light_gray_stained_glass_pane').set(x + 3, y + 4, 73, 'iron_bars')
    k.fill(x - 1, y, 65, x - 1, y + 5, 65, 'spruce_fence').set(x - 1, y + 6, 65, ON)
    for i in range(4):
        k.set(x + i, y + 5 - i % 2, 65, 'red_wool' if i < 3 else 'white_wool').set(x + i, y + 4 - i % 2, 65, 'red_wool')
    guard(k, x - 6, 62, x + 6, 76, y, y + 1, 'iron_bars', skip={(x + 2, 71)})
    k.loot(x + 3, y, 68, 'west', kind='barrel')
    k.note(x - 3, y, 68, 'Steering', 'Day 3. It does not answer to left. It does not answer to right. It answers to forward, but it was going there anyway.',
           'Day 9. I have put a wheel in. The wheel turns very nicely. The leg does not.\nDay 20. We passed the gantry today. It is a very good gantry.', facing='east')


def shin_shed(k, P, f, S):
    """The one plate they got off, lying on its face with a workshop under it."""
    teal = coat(TEAL, f - 4, 22, worn=0.02, seed=5)
    x0, x1, z = 8, 27, 54
    r = np.sqrt((P[2] - z) ** 2 + (P[1] - f + 0.5) ** 2)
    R = np.interp(P[0], [x0, x0 + 6, x0 + 12, x1], [6.4, 7.6, 7.4, 6.0])
    along = np.abs(P[0] - (x0 + x1) / 2) - (x1 - x0) / 2
    s.put(k, P, s.both(r - R, along, f - 0.5 - P[1]), teal)
    for x in (x0, x1):
        s.put(k, P, s.both(r - (7.0 if x == x0 else 6.6), np.abs(P[0] - x) - 0.6, f - 0.5 - P[1]), RAW)
    s.put(k, P, s.both(r - R + 1.3, along - 1, f - 0.5 - P[1]), 'air')
    free = {(x, y, w) for x in range(x0, x1 + 1) for w in range(z - 7, z + 8) for y in range(f, f + 9) if k.b.grid.get((x, y, w)) == 'air'}
    for x, y, w in sorted(free):
        if y == f:
            k.set(x, S, w, 'spruce_planks' if (x // 4 + w // 3) % 4 else DECK)
        # The far end is boarded up and the near one is not finished.
        if x == x0 + 1 or x == x1 - 1 and (abs(w - z) > 2 or y > f + 3):
            k.set(x, y, w, 'spruce_planks' if (w * 3 + y) % 11 else 'cc:hull_plate')
    k.set(x1, f + 4, z, HANG).set(x0 + 1, f + 3, z, 'gray_stained_glass').set(x0 + 1, f + 3, z + 1, 'gray_stained_glass').set(x0 + 1, f + 3, z - 1, 'gray_stained_glass')
    # Forge, bench, rack.
    k.set(x0 + 3, f, z - 4, 'blast_furnace[facing=south,lit=true]').set(x0 + 4, f, z - 4, 'blast_furnace[facing=south]').set(x0 + 5, f, z - 4, 'cauldron').fill(x0 + 3, f + 1, z - 4, x0 + 3, f + 9, z - 4, 'polished_blackstone_wall').set(x0 + 3, f + 10, z - 4, 'campfire[lit=true]')
    k.set(x0 + 5, f, z, 'anvil[facing=north]').set(x0 + 7, f, z + 1, 'anvil[facing=east]').set(x0 + 9, f, z - 4, 'smithing_table').set(x0 + 10, f, z - 4, 'crafting_table').set(x0 + 11, f, z - 4, 'grindstone[face=floor,facing=south]')
    for i in range(6):
        k.set(x0 + 8 + i, f, z + 4, 'spruce_slab[type=top]')
    k.set(x0 + 8, f, z + 4, 'barrel[facing=north]').set(x0 + 13, f, z + 4, 'barrel[facing=north]').set(x0 + 9, f + 1, z + 4, 'candle[candles=3,lit=true]').set(x0 + 11, f + 1, z + 4, 'decorated_pot').set(x0 + 10, f, z + 3, 'spruce_stairs[facing=south]')
    for x in (x0 + 7, x0 + 13):
        y = next(y for y in range(f + 3, f + 9) if not k.empty(x, y + 1, z))
        k.set(x, y, z, HANG)
    k.stand(x0 + 15, f, z - 3, yaw=20, look='walker_frame')
    k.loot(x0 + 3, f, z + 3, 'east')
    # Outside: a bolt as thick as a man and a spanner that fits it.
    s.put(k, P, s.drum(P, (31, f + 1, 60), (36, f + 1, 62), 1.2), STEEL)
    s.put(k, P, s.drum(P, (30, f + 1.2, 59.6), (31.2, f + 1.2, 60), 2.4), PLATE)
    s.put(k, P, s.limb(P, (13, f + 0.6, 65), (24, f + 0.6, 69), 0.9), STEEL)
    for a, b in ((13, 65), (24, 69)):
        s.put(k, P, s.both(s.hoop(P, (a, f + 0.6, b), (0, 1, 0), 2.0, 1.1, 0.9), -s.box(P, (a - 2.6 if a < 20 else a + 2.6, f + 0.6, b), (1.6, 2, 0.9))), STEEL)


# the Thirteenth Hull

MIDDLE, TABLE, RING = 52, 34, 41.0
SEATS = 13
BOARD = {'spruce_planks': 8, 'stripped_spruce_wood[axis=z]': 1}
SEAM, STAIN = 'dark_oak_planks', 'gray_terracotta'
TIN = {'smooth_quartz': 6, 'calcite': 1}
ENAMELS = (CREAM, GREEN, BLUE, OCHRE, {'red_terracotta': 5, 'red_concrete': 3}, TEAL, {'calcite': 6, 'smooth_quartz': 1}, {'gray_concrete': 6, 'cyan_terracotta': 1},
           {'cherry_planks': 6, 'stripped_cherry_wood[axis=y]': 1}, {'lime_terracotta': 7, 'green_terracotta': 1}, {'magenta_terracotta': 6, 'purple_terracotta': 1}, {'polished_tuff': 5, 'light_gray_concrete': 3})
REST = ((4.5, 7.2, 6.4), (10.0, 6.9, 3.9), (12.2, 6.4, 2.8))
LAP = ((2.6, 3.8, 7.6), (6.6, 0.8, 4.8), (7.6, 0.2, 4.0))


class Seat:
    """One place at the table. ahead is towards the middle, up counts from the belt and right is his right hand side."""

    def __init__(self, k, number, S, ring=RING):
        self.k, self.number, self.S = k, number, S
        self.angle = 90 + 360 * number / SEATS
        a = math.radians(self.angle)
        self.base = (MIDDLE + ring * math.cos(a), S - 4, MIDDLE + ring * math.sin(a))
        self.yaw = self.angle + 180
        x0, z0 = (max(0, int(self.base[i]) - 20) for i in (0, 2))
        x1, z1 = min(k.size[0] - 1, int(self.base[0]) + 20), min(k.size[2] - 1, int(self.base[2]) + 20)
        self.P = s.space(x0, 0, z0, x1, k.size[1] - 1, z1)

    def at(self, a, u, b):
        return s.out(self.base, self.yaw, 0, 0, (a, u, b))

    def cell(self, a, u, b):
        return tuple(int(math.floor(v + 0.5)) for v in self.at(a, u, b))

    def put(self, d, paint, **more):
        return s.put(self.k, self.P, d, paint, **more)


GLOW = {'ochre_froglight[axis=y]': 3, 'shroomlight': 1}


def diner(seat, paint, main, lean=-4, turn=0, nod=-6, brow=0.0, lit=True, right=REST, left=REST, face=True, toes=(0, 0), hollow=False):
    """An iron man at table. right and left are elbow, wrist and hand. turn over 0 looks to his right. Returns the inside of his chest and the frame of his head."""
    k, P, n = seat.k, seat.P, 0.68
    Q, body = torso(k, P, seat.base, seat.yaw, lean, paint, n)
    for m, toe in ((1, toes[0]), (-1, toes[1])):
        ankle = seat.at(8.6, -11.0, 3.9 * m)
        leg(k, P, seat.at(1, -1.5, 3.4 * m), seat.at(8.4, -1.7, 3.8 * m), ankle, main, n)
        boot(k, P, ankle, seat.yaw + toe, 0, main, 0.62)
    for m, pose in ((1, right), (-1, left)):
        if pose:
            shoulder = s.out(seat.base, seat.yaw, lean, 0, (0, 10.9, 7.3 * m))
            elbow, wrist, hand = (p if len(p) == 4 else seat.at(p[0], p[1], p[2] * m) for p in pose)
            elbow, wrist, hand = elbow[:3], wrist[:3], hand[:3]
            arm(k, P, shoulder, elbow, wrist, paint, n)
            seat.put(s.melt(s.ball(P, hand, 2.2), s.limb(P, wrist, hand, 1.9), 1.0), paint)
    H = None
    if face:
        neck = s.out(seat.base, seat.yaw, lean, 0, (0, 14.0, 0))
        H = head(k, P, neck, seat.yaw + turn, lean + nod, paint, n, lit=lit, brow=brow, hollow=hollow, lens=GLOW if lit else 'gray_stained_glass')
    return body, H


def thirteenth_hull(c):
    S = 22
    k = Drift(c.build('rustsea_thirteenth_hull', (105, S + 34, 105), 'the mess table of Division 13: twelve iron men as high as houses sit round it, shoulder to shoulder, and wait with their lamps on, because nobody gets up before the thirteenth has sat down'), S)
    k.thrift = True
    M, top = MIDDLE, S
    P = s.space(0, 0, 0, 104, k.size[1] - 1, 104)
    r = np.sqrt((P[0] - M) ** 2 + (P[2] - M) ** 2)
    y = P[1]
    # Under the table: a hall as wide as it, with a floor and a wall. Then the top with its boards, its rim and the beams it lies on.
    wide = np.where(y < 13, 37.6, np.maximum(33.4, 37.6 - (y - 13) * 1.1))
    s.put(k, P, s.both(r - wide - 1.8, 0.5 - y, y - S + 1.5), lambda a, b, d: 'cc:hull_plate' if b % 5 == 0 else 'cc:rust_scale' if b > 3 else DARK)
    s.put(k, P, s.both(r - 37.4, np.abs(y - 1) - 0.4), lambda a, b, d: DECK if grit(a, 0, d, 6, 4) < 0.35 else 'cc:rust_scale')
    s.put(k, P, s.both(r - wide, 1.5 - y, y - S + 1.5), 'air')
    for i in range(SEATS):
        a = math.radians(90 + 360 * (i + 0.5) / SEATS)
        k.line((M + 6 * math.cos(a), S - 2, M + 6 * math.sin(a)), (M + 33 * math.cos(a), S - 2, M + 33 * math.sin(a)), 'stripped_dark_oak_wood[axis=y]')
    s.put(k, P, s.both(r - 34.4, np.abs(y - S + 0.5) - 0.9), lambda a, b, d: SEAM if (a + 2) % 5 == 0 else BOARD)
    s.put(k, P, s.both(r - 34.8, 33.4 - r, np.abs(y - S + 1) - 1.4), RAW)
    # The ground round it, trodden flat by chairs.
    s.put(k, P, s.both(r - 50.5 - 1.6 * np.sin(5 * np.arctan2(P[2] - M, P[0] - M)), 34.8 - r, np.abs(y - S) - 0.4), lambda a, b, d: 'cc:rust_scale' if grit(a, 0, d, 5, 2) > 0.45 else FLAKE)
    table_top(k, M, S)
    seats = [Seat(k, i, S) for i in range(SEATS)]
    coats = [coat(main, S - 5, 30, worn=0.0, seed=20 + i) for i, main in enumerate(ENAMELS)]
    under_the_table(k, P, M, S, r)
    the_twelve(k, seats, coats, S)
    for i in range(1, SEATS):
        boiler(seats[i], S, i)
        chair_back(seats[i], S, str(i))
    the_empty_one(k, P, M, S)
    seventh_man(seats[7], S)
    eighth_man(seats[8], S)
    for i, (rx, rz, h) in enumerate(((8, 6, 3), (10, 6, 4), (9, 6, 3), (11, 7, 5), (8, 6, 3), (10, 7, 5), (9, 6, 3), (8, 6, 4), (10, 6, 4), (7, 6, 3), (9, 6, 4))):
        a = math.radians(90 + 360 * (i + 1.5) / SEATS)
        k.dune(M + 51 * math.cos(a), M + 51 * math.sin(a), rx, rz, h, turn=math.degrees(a) + 90)
    k.zone('boss', M, S + 1, M - 7, M, S + 1, M - 7)
    k.lair((M, S + 1, M - 7), (M, S + 1, M + 40))
    k.settle()


def table_top(k, M, S):
    """What twelve mugs and a long wait leave on a table. All of it is flush, because people fight on it."""
    for x, z, R in ((-17, 6, 4), (-12, 10, 4), (16, 9, 4), (4, 19, 4), (-4, 16, 4), (20, -6, 4), (-22, -8, 4)):
        for a in range(-6, 7):
            for b in range(-6, 7):
                if abs(math.hypot(a, b) - R) < 0.62 and (a * 5 + b * 3 + x) % 9:
                    k.set(M + x + a, S, M + z + b, STAIN)

    def cut(text, x, z, scale, block):
        lit, wide = pixels(text)
        for i, j in lit:
            for a in range(scale):
                for b in range(scale):
                    k.set(M + x - wide * scale // 2 + i * scale + a, S, M + z + j * scale + b, block)
        return wide * scale
    cut('DIV 13', 0, -17, 2, STAIN)
    n = cut('WAS HERE', 0, -2, 1, STAIN)
    for i in range(-1, 12):
        k.set(M - n // 2 + i, S, M - i // 5 + 1, 'red_terracotta')
    cut('IS', -10, 4, 1, 'red_terracotta')
    for R, n in ((13, 8), (24, 12)):
        for i in range(n):
            a = TAU * (i + 0.5) / n
            k.set(round(M + R * math.cos(a)), S, round(M + R * math.sin(a)), 'waxed_copper_bulb[lit=true]')


def mug(k, P, c, paint, z=1.0, full=FLAKE, tip=(0, 0), handle=(1, 0)):
    """A tin mug. c is the middle of its foot. tip leans it, handle is the way its ear points."""
    top = (c[0] + tip[0], c[1] + 4.6 * z, c[2] + tip[1])
    s.put(k, P, s.drum(P, c, top, 2.3 * z), paint)
    lip = tuple(c[i] + (top[i] - c[i]) * 1.12 for i in range(3))
    low = tuple(c[i] + (top[i] - c[i]) * 0.8 for i in range(3))
    s.put(k, P, s.drum(P, low, lip, 1.35 * z), 'air')
    s.put(k, P, s.drum(P, tuple(c[i] + (top[i] - c[i]) * 0.5 for i in range(3)), low, 1.35 * z), full)
    ear = (c[0] + tip[0] / 2 + handle[0] * 2.5 * z, c[1] + 2.4 * z, c[2] + tip[1] / 2 + handle[1] * 2.5 * z)
    s.put(k, P, s.both(s.hoop(P, ear, (-handle[1], 0, handle[0]), 1.5 * z, 0.55 * z, 0.6), -s.drum(P, c, top, 2.2 * z)), STEEL)


def place(seat, paint, cup=1, food=None):
    """A plate let into the board and a mug beside it."""
    k = seat.k
    x, _, z = seat.at(11.2, 0, 0)
    for a in range(-5, 6):
        for b in range(-5, 6):
            d = math.hypot(round(x) + a - x, round(z) + b - z)
            if d < 3.6:
                k.set(round(x) + a, seat.S, round(z) + b, TIN if d < 2.6 else 'light_gray_concrete')
            if food and d < 1.9:
                k.set(round(x) + a, seat.S + 1, round(z) + b, food)
    if cup:
        c = seat.at(10.6, 4.5, 5.9 * cup)
        w = seat.at(10.6, 4.5, 5.9 * cup + 1)
        mug(k, seat.P, c, paint, 0.85, handle=(w[0] - c[0], w[2] - c[2]))


def cards(seat, c, tilt=0, n=4, spots='red_concrete'):
    """A hand of cards as big as doors. c is where they are held, in the frame of the seat."""
    P = seat.P
    for i in range(n):
        roll = (i - (n - 1) / 2) * 17
        Q = s.turned(P, seat.at(c[0] - 0.7 * i + 1, c[1], c[2]), seat.yaw + tilt, 0, roll)
        seat.put(s.box(Q, (0, 3.6, 0), (0.55, 2.9, 1.7)), 'white_concrete')
        seat.put(s.box(Q, (0, 3.6, 0), (0.55, 0.9, 0.7)), spots if i % 2 else 'black_concrete')


def the_twelve(k, seats, coats, S):
    P = [seat.P for seat in seats]
    legs = [coat(main, -26, 30, worn=-0.06, seed=60 + i) for i, main in enumerate(ENAMELS)]
    # One points at the chair.
    diner(seats[1], coats[0], legs[0], turn=38, brow=0.4, right=((4.0, 9.0, 10.0), (8.4, 9.6, 12.4), (9.8, 9.9, 13.6)), left=LAP)
    a, b = seats[1].at(10.2, 10.0, 14.6), seats[1].at(11.6, 10.4, 18.2)
    s.put(k, P[1], s.limb(P[1], a, b, 1.1, 0.8), coats[0])
    place(seats[1], coats[0], -1)
    # Two holds his mug up. He has been about to say something for years.
    diner(seats[2], coats[1], legs[1], turn=20, nod=2, left=((4.6, 13.0, 8.6), (7.6, 19.4, 7.2), (8.6, 21.4, 6.8)))
    x, y, z = seats[2].at(8.8, 22.0, -5.6)
    mug(k, P[2], (x, y, z), coats[1], 0.95, handle=(0, 1))
    place(seats[2], coats[1], 0, food=FLAKE)
    # Three, Four and Five are at cards. Four wins.
    diner(seats[3], coats[2], legs[2], turn=-22, nod=-14, right=LAP, left=((5.0, 7.6, 7.0), (9.0, 11.0, 4.6), (10.0, 12.4, 3.8)))
    cards(seats[3], (10.6, 12.0, -3.4), tilt=10)
    place(seats[3], coats[2], 1)
    diner(seats[4], coats[3], legs[3], turn=16, nod=-6, brow=-0.6, right=((5.0, 7.6, 7.0), (9.0, 11.0, 4.4), (10.0, 12.4, 3.6)), left=LAP, toes=(0, 10))
    cards(seats[4], (10.6, 12.0, 3.2), tilt=-8, n=3)
    place(seats[4], coats[3], -1)
    diner(seats[5], coats[4], legs[4], turn=24, nod=0, brow=1.6, right=((5.0, 7.6, 7.0), (9.0, 11.0, 4.6), (10.0, 12.4, 3.8)))
    cards(seats[5], (10.6, 12.0, 3.4), tilt=-6, n=5)
    place(seats[5], coats[4], 0)
    for seat, a, b in ((seats[4], 13.4, -5.4), (seats[4], 14.4, -8.2), (seats[5], 14.2, 5.2)):
        x, _, z = seat.cell(a, 0, b)
        k.fill(x - 1, S, z - 1, x + 1, S, z + 2, 'white_concrete').set(x, S, z, 'red_concrete').set(x, S, z + 1, 'red_concrete')
    # Six is asleep on his arm with his lamp off.
    six = seats[6]
    diner(six, coats[5], legs[5], lean=-16, face=False, right=((5.4, 7.0, 7.4), (11.6, 6.8, 5.6), (13.0, 6.6, 3.4)), left=LAP)
    head(k, P[6], six.at(9.6, 9.8, -4.6), six.yaw, -6, coats[5], 0.68, lit=False, brow=-1.6, roll=74, hollow=False, lens='gray_stained_glass')
    place(six, coats[5], 0)
    s.put(k, P[6], s.both(s.drum(P[6], six.at(13.2, 6.1, -7.4), six.at(9.6, 6.1, -8.8), 2.0), -s.drum(P[6], six.at(13.8, 6.1, -7.2), six.at(10.2, 6.1, -8.6), 1.1)), coats[5])
    # Seven sits up straight and calls the roll.
    seven = seats[7]
    diner(seven, coats[6], legs[6], nod=-2, right=((4.6, 7.2, 7.4), (9.8, 6.9, 7.0), (12.0, 6.6, 6.0)), left=((4.6, 7.2, 7.4), (9.8, 6.9, 7.0), (12.0, 6.6, 6.0)), hollow=True)
    c = seven.at(13.6, 4.5, 8.2)
    mug(k, P[7], c, coats[6], 0.8, handle=(1, 0))
    Q = s.turned(P[7], seven.base, seven.yaw)
    book = s.both(np.abs(Q[0] - 8.6) - 3.0, np.abs(Q[2]) - 3.4)

    def page(x, y, z):
        a, b = s.value(P[7], Q[0], x, y, z), abs(s.value(P[7], Q[2], x, y, z))
        return 'red_terracotta' if a < 6.4 or a > 10.8 else 'light_gray_concrete' if b < 0.5 else 'gray_concrete' if 0.9 < b < 2.7 and round(a * 1.0) % 2 else 'white_concrete'
    seven.put(s.both(book, np.abs(P[7][1] - S - 1) - 0.4), page)
    # Eight has put his head next to his plate, to rest it.
    eight = seats[8]
    diner(eight, coats[7], legs[7], face=False, right=((4.5, 7.2, 7.8), (10.0, 6.9, 7.2), (12.2, 6.4, 6.8)), left=LAP)
    head(k, P[8], eight.at(9.2, 5.6, -5.6), eight.yaw - 14, 0, coats[7], 0.62, brow=0.6, hollow=False, lens=GLOW)
    place(eight, coats[7], 0, food='brown_concrete')
    # Nine is still at the soup.
    nine = seats[9]
    diner(nine, coats[8], legs[8], nod=-16, right=((5.6, 8.0, 8.4), (9.8, 12.4, 6.0), (10.4, 14.0, 4.6)), left=LAP)
    a, b = nine.at(11.0, 14.6, 5.6), nine.at(11.0, 13.4, -1.0)
    s.put(k, P[9], s.limb(P[9], a, b, 0.6), STEEL)
    s.put(k, P[9], s.egg(P[9], nine.at(11.0, 13.2, -2.4), (2.3, 1.4, 2.3)), STEEL)
    place(nine, coats[8], -1, food='brown_concrete')
    # Ten and Eleven are finding out who is stronger. It is a draw so far.
    ten, eleven = seats[10], seats[11]
    a = math.radians((ten.angle + eleven.angle) / 2)
    hands = (MIDDLE + 29.6 * math.cos(a), S + 8.6, MIDDLE + 29.6 * math.sin(a), 0)
    for seat, paint, m in ((ten, coats[9], -1), (eleven, coats[10], 1)):
        elbow = seat.at(9.4, 6.8, 4.0 * m) + (0,)
        near = tuple(elbow[i] + (hands[i] - elbow[i]) * 0.72 for i in range(3)) + (0,)
        diner(seat, paint, legs[9 if m < 0 else 10], turn=32 * m, nod=-8, brow=-1.0, right=(elbow, near, hands) if m > 0 else REST, left=(elbow, near, hands) if m < 0 else LAP)
        place(seat, paint, 0)
    # Twelve cannot look at the chair.
    twelve = seats[12]
    face = ((8.6, 7.0, 4.6), (8.8, 12.4, 3.4), (8.6, 14.8, 2.2))
    diner(twelve, coats[11], legs[11], lean=-10, nod=-20, right=face, left=face)
    place(twelve, coats[11], 1)


def chair_back(seat, S, number):
    """The back of his chair with his number on it. It is the side people see first."""
    k, P = seat.k, seat.P
    Q = s.turned(P, seat.base, seat.yaw)
    wood = {'stripped_dark_oak_wood[axis=y]': 5, 'dark_oak_planks': 2}
    seat.put(s.box(Q, (-7.6, 7.2, 0), (0.75, 4.2, 5.2)), wood, soft=True)
    for m in (-1, 1):
        seat.put(s.box(Q, (-7.6, 6, 5.4 * m), (1.0, 8.6, 0.9)), 'dark_oak_wood[axis=y]', soft=True)
        seat.put(s.ball(P, seat.at(-7.6, 15.0, 5.4 * m), 1.3), RAW, soft=True)


def paint_on(seat, text, top, a0, a1, scale, block='white_concrete', way=1):
    """Writes on whatever stands between a0 and a1 of him. way is 1 when it is read from behind him."""
    k = seat.k
    lit, wide = pixels(text)
    Q = s.turned(seat.P, seat.base, seat.yaw)
    i = np.floor(Q[2] * way / scale + wide / 2).astype(int)
    j = np.floor((top - Q[1]) / scale).astype(int)
    on = np.zeros(i.shape, bool)
    for a, b in lit:
        on |= (i == a) & (j == b)
    on &= (Q[0] > a0) & (Q[0] < a1)
    x0, y0, z0 = (int(v.flat[0]) for v in seat.P)
    for x, y, z in np.argwhere(on):
        if not k.empty(int(x) + x0, int(y) + y0, int(z) + z0):
            k.set(int(x) + x0, int(y) + y0, int(z) + z0, block)


def boiler(seat, S, i):
    """What keeps him warm. It stands on the back of his chair and it has not gone out."""
    k, P = seat.k, seat.P
    Q = s.turned(P, seat.base, seat.yaw)
    seat.put(s.both(s.egg(Q, (-6.2, 12.6, 0), (4.2, 5.8, 5.4)), Q[0] + 3.6), {'waxed_copper_block': 4, 'waxed_exposed_copper': 2})
    seat.put(s.both(s.hoop(Q, (-6.8, 12.6, 0), (1, 0, 0), 5.2, 0.8, 0.8), Q[0] + 5.0), DARK)
    stacks = ((-2.4, 27 + i * 5 % 4), (2.4, 22 + i * 3 % 5)) if i % 3 else ((0.0, 29 + i % 3),)
    for b, high in stacks:
        lean = 1.6 if i % 4 == 1 and b > 0 else 0
        x, y, z = seat.at(-6.4 - lean, high, b)
        seat.put(s.limb(P, seat.at(-6.4, 17, b), (x, y, z), 1.25), PLATE)
        seat.put(s.drum(P, seat.at(-6.4 - lean * 0.9, high - 0.4, b), (x, y + 1.2, z), 1.9), DARK)
        x, z = round(x), round(z)
        top = next(u for u in range(k.size[1] - 2, 0, -1) if not k.empty(x, u, z))
        k.set(x, top, z, 'campfire[lit=true]').set(x, top - 1, z, 'cc:hull_plate')
    z = 1.3 if i < 10 else 1.0
    paint_on(seat, str(i), 12.6 + 2.5 * z, -11.5, -4.4, z)


def the_empty_one(k, P, M, S):
    """His mug is full, his napkin is folded and the way he went is behind the chair."""
    z = M + 30
    for a in range(-4, 5):
        for b in range(-4, 5):
            d = math.hypot(a, b)
            if d < 3.6:
                k.set(M + a, S, z + b, TIN if d < 2.6 else 'light_gray_concrete')
    for b in range(-3, 4):
        k.set(M - 5, S, z + b, 'iron_block').set(M + 5, S, z + b, 'iron_block')
    k.set(M - 6, S, z - 3, 'iron_block').set(M - 4, S, z - 3, 'iron_block').set(M - 6, S, z - 2, 'iron_block').set(M - 4, S, z - 2, 'iron_block')
    mug(k, P, (M + 9, S + 0.5, z), {'white_terracotta': 5, 'cc:rust_scale': 1}, 1.0, full='brown_concrete', handle=(1, 0))
    k.set(M + 9, S + 4, z, 'campfire[lit=true]')
    # A napkin folded into a hat, and a card so that nobody else sits down.
    for y0, w in enumerate((3, 3, 2, 2, 1, 1)):
        for b in range(-w, w + 1):
            k.set(M - 10 + b, S + 1 + y0, z - abs(b) // 2, 'red_wool' if (b + y0) % 4 == 0 else 'white_wool')
    lit, wide = pixels('13')
    # The deck his chair stood on, scraped where it was pushed back.
    for x in range(M - 11, M + 12):
        for w in range(M + 34, M + 47):
            if math.hypot(x - M, w - M) > 34.6 and grit(x, 0, w, 4, 7) < 0.6:
                k.set(x, S, w, 'cc:hull_plate' if abs(x - M) in (6, 7) else BOARD if (x + 2) % 5 else SEAM)
    wood = {'stripped_dark_oak_wood[axis=y]': 5, 'dark_oak_planks': 2}
    z = M + 46
    for x in range(-9, 10):
        for y in range(1, 19):
            post = abs(x) > 7
            if y > (19 if post else 16 + round(1.6 * math.cos(x / 8 * math.pi / 2))) or not post and y < 3:
                continue
            if post or y != 5:
                k.set(M + x, S + y, z, 'dark_oak_wood[axis=y]' if post else wood).set(M + x, S + y, z + 1, 'dark_oak_wood[axis=y]' if post else wood)
    for m in (-1, 1):
        s.put(k, P, s.ball(P, (M + 8.5 * m, S + 20, z + 0.5), 1.7), RAW)
        k.set(M + 7 * m, S + 13, z - 1, 'wall_torch[facing=north]')
        # Arms of the chair, for somebody who took his with him.
        k.fill(M + 8 * m, S + 1, z - 7, M + 9 * m, S + 1, z - 1, wood).fill(M + 8 * m, S + 2, z - 8, M + 9 * m, S + 2, z - 1, 'dark_oak_wood[axis=z]')
    for i, j in lit:
        for a in (0, 1):
            for b in (0, 1):
                k.set(M - wide + i * 2 + a, S + 16 - j * 2 - b, z + 1, 'white_concrete')
                k.set(M + wide - 1 - i * 2 - a, S + 16 - j * 2 - b, z, 'white_concrete')
    # The twelve frames, six on each side, for whoever comes in.
    for i in range(6):
        k.stand(M - 5, S + 1, M + 35 + 2 * i, yaw=-90, look='walker_frame').stand(M + 5, S + 1, M + 35 + 2 * i, yaw=90, look='walker_frame')
    k.loot(M - 3, S + 1, M + 34, 'north')
    k.note(M + 3, S + 1, M + 34, 'Last Entry', 'Division 13, last entry. We came down thirteen. We had twelve frames. The thirteenth was walked down by whoever was nearest and it would not come off him.',
           'DRIUS: Mission continues. Frame integrity full. Occupant status: occupied.\nWe asked it to open the hatch. It opened every hatch there was. The walker was not one of them.',
           'He got up from the table to see to the door. We have kept his tea warm.', facing='north')
    # The stair down between his chair and Twelve.
    for i in range(21):
        y, w = S - i, M + 42 - i
        k.air(M + 11, y + 1, w, M + 13, min(S + 4, y + 5) if w > M + 33 else min(S - 3, y + 5), w)
        k.fill(M + 11, y, w, M + 13, y, w, 'spruce_stairs[facing=south]')
        if i:
            k.fill(M + 11, y - 1, w, M + 13, y - 1, w, 'dark_oak_planks')
        for x in (M + 10, M + 14):
            if w > M + 30:
                k.fill(x, y - 1, w, x, S, w, PLATE)
            else:
                k.set(x, y, w, 'dark_oak_planks').set(x, y + 1, w, 'spruce_fence').set(x, y - 1, w, 'dark_oak_planks')
                if i % 5 == 0:
                    k.fill(x, 2, w, x, y - 2, w, 'dark_oak_log[axis=y]')
        if w > M + 33:
            k.set(M + 10, S + 1, w, 'spruce_fence').set(M + 14, S + 1, w, 'spruce_fence')
    k.set(M + 10, S + 2, M + 42, LAMP).set(M + 14, S + 2, M + 42, LAMP)


def under_the_table(k, P, M, S, r):
    """Where everything goes that was ever dropped."""
    s.put(k, P, s.lathe(P, (M, 1.5, M), (M, S - 1.6, M), [(0, 7.4), (0.1, 7.0), (0.18, 4.4), (0.5, 3.4), (0.82, 4.4), (0.93, 7.0), (1, 9.0)]), lambda a, b, d: 'stripped_dark_oak_wood[axis=y]' if (a + d) % 4 else 'dark_oak_planks')
    for i in range(4):
        a = TAU * (i + 0.5) / 4
        s.put(k, P, s.limb(P, (M + 5 * math.cos(a), 3.4, M + 5 * math.sin(a)), (M + 13 * math.cos(a), 1.8, M + 13 * math.sin(a)), 2.0, 1.4), 'stripped_dark_oak_wood[axis=y]')
    for i in range(10):
        a = TAU * i / 10
        x, z = round(M + 17 * math.cos(a)), round(M + 17 * math.sin(a))
        k.fill(x, S - 6 - i % 3, z, x, S - 2, z, CHAIN).set(x, S - 7 - i % 3, z, HANG)
    for i in range(SEATS):
        a = math.radians(90 + 360 * (i + 0.5) / SEATS)
        x, z = round(M + 26 * math.cos(a)), round(M + 26 * math.sin(a))
        k.fill(x, 9, z, x, S - 2, z, CHAIN).set(x, 8, z, HANG)
        a = math.radians(90 + 360 * i / SEATS)
        k.soft(round(M + 21 * math.cos(a)), 7, round(M + 21 * math.sin(a)), 'light[level=13]')
    # A fork for a ridge pole and a napkin for a tent.
    x0, x1, z, ridge = M - 21, M - 8, M + 11, 9
    for x in range(x0, x1 + 1):
        for w in range(z - 7, z + 8):
            y = ridge - round(abs(w - z) * 1.15 + 0.5 * math.sin(x * 0.9 + w))
            if y >= 2:
                block = 'red_wool' if (x // 2 + (w + 40) // 2) % 2 else 'white_wool'
                k.set(x, y, w, block)
                if abs(w - z) > 1:
                    k.set(x, y - 1, w, block) if y > 2 else None
    s.put(k, P, s.limb(P, (x0 - 7, ridge + 1.2, z), (x1 + 5, ridge + 1.6, z), 0.9), STEEL)
    s.put(k, P, s.box(P, (x0 - 8, ridge + 1.2, z), (1.4, 0.8, 3.2)), STEEL)
    for w in (-3, -1, 1, 3):
        s.put(k, P, s.limb(P, (x0 - 9, ridge + 1.2, z + w), (x0 - 14, ridge + 0.6, z + w), 0.6), STEEL)
    s.put(k, P, s.ball(P, (x0 - 5, 4.0, z), 4.4), {'smooth_sandstone': 4, 'terracotta': 2, 'cut_sandstone': 1})
    s.put(k, P, s.egg(P, (x1 + 4, 4.0, z), (3.4, 5.6, 3.4)), {'smooth_sandstone': 4, 'terracotta': 2, 'cut_sandstone': 1})
    k.air(x0, 2, z - 1, x0, 5, z + 1)
    k.bed(x0 + 2, 2, z - 3, 'east', 'brown').bed(x0 + 2, 2, z + 3, 'east', 'red').set(x0 + 5, 2, z - 3, 'barrel[facing=up]').set(x0 + 5, 3, z - 3, LAMP).set(x0 + 5, 2, z + 3, 'barrel[facing=up]').set(x0 + 5, 3, z + 3, 'candle[candles=3,lit=true]')
    k.table(x0 + 8, 2, z + 1, 2, 2, 'spruce', ('cake',)).chair(x0 + 7, 2, z + 1, 'east').loot(x0 + 10, 2, z - 3, 'west')
    y = next(y for y in range(5, 12) if not k.empty(x0 + 9, y + 1, z))
    k.set(x0 + 9, y, z, HANG)
    k.set(x1 + 1, 2, z - 5, 'campfire[lit=true]').set(x1 + 2, 2, z - 7, 'spruce_stairs[facing=north]').set(x1 + 3, 2, z - 7, 'spruce_stairs[facing=north]').set(x1, 2, z - 7, 'barrel[facing=up]')
    # Peas, crumbs, a spoon and a button.
    for x, w, q in ((M + 9, M - 15, 1.7), (M + 14, M - 12, 1.7), (M - 6, M - 19, 1.7)):
        s.put(k, P, s.ball(P, (x, 1.5 + q, w), q), {'lime_terracotta': 3, 'moss_block': 1})
    for x, w, q in ((M - 17, M - 12, 3.0), (M - 13, M - 15, 1.8), (M + 19, M + 4, 2.4), (M + 3, M + 18, 1.6), (M - 21, M - 4, 1.8)):
        s.put(k, P, s.both(s.egg(P, (x, 1.4, w), (q, q * 0.9, q * 1.2)), 1.5 - P[1]), {'smooth_sandstone': 4, 'terracotta': 2, 'cut_sandstone': 1})
    s.put(k, P, s.limb(P, (M + 10, 2.4, M + 3), (M + 21, 2.2, M - 7), 0.8), STEEL)
    s.put(k, P, s.both(s.egg(P, (M + 8, 2.6, M + 5), (3.6, 1.8, 3.6)), -s.egg(P, (M + 8, 4.2, M + 5), (2.6, 1.8, 2.6))), STEEL)
    s.put(k, P, s.both(s.drum(P, (M - 2, 1.5, M + 22), (M - 2, 2.4, M + 22), 2.8), -s.drum(P, (M - 3, 1, M + 22), (M - 3, 3, M + 22), 0.5), -s.drum(P, (M - 1, 1, M + 22), (M - 1, 3, M + 22), 0.5)), 'waxed_copper_block')
    # Gum. Everybody says it was somebody else.
    for a, R, q, one in ((28, 24, 3.4, 'pink_concrete'), (34, 28, 2.4, 'pink_terracotta'), (151, 25, 3.0, 'light_blue_wool'), (238, 22, 3.2, 'pink_concrete'), (301, 27, 2.6, 'lime_wool')):
        a = math.radians(a)
        c = (M + R * math.cos(a), S - 1.4, M + R * math.sin(a))
        s.put(k, P, s.both(s.egg(P, c, (q, q * 0.72, q * 0.9)), P[1] - S + 1.5), one, soft=True)
        s.put(k, P, s.ball(P, (c[0], c[1] - q * 0.72, c[2]), 0.8), one, soft=True)
    # The ace that Four keeps under his boot.
    a = math.radians(90 + 360 * 4 / SEATS - 6)
    c = (M + 23.4 * math.cos(a), 4.6, M + 23.4 * math.sin(a))
    Q = s.turned(P, c, math.degrees(a) + 180, 34)
    s.put(k, P, s.both(s.box(Q, (0, 0, 0), (0.6, 4.4, 2.7)), 1.5 - P[1]), 'white_concrete')
    s.put(k, P, s.both(np.abs(Q[1]) * 0.75 + np.abs(Q[2]) - 1.9, np.abs(Q[0]) - 0.6), 'red_concrete')
    k.note(M, 2, M - 8, 'Mess Rules', '1. Nobody starts before everybody sits.\n2. Nobody gets up before everybody has finished.\n3. The seat by the door is his.\n4. No gum.',
           'DRIUS: Attendance twelve of thirteen. Dinner is held.', facing='north')


def seventh_man(seat, S):
    """The one who calls the roll has a door in his back and a window in his face."""
    k, P = seat.k, seat.P
    Q = s.turned(P, seat.base, seat.yaw, -4, 0, 0.68)
    R = [Q[0] / 0.9, Q[1], Q[2] / 1.08]
    rings = [(0, 6.0), (0.1, 7.0), (0.4, 7.7), (0.72, 8.3), (0.88, 7.3), (0.97, 5.6), (1, 4.4)]
    room = np.maximum(s.lathe(R, (0, 0, 0), (0, 21, 0), rings, flat=False), np.abs(Q[1] - 10) - 12) * 0.68
    y = P[1]
    seat.put(s.both(room, S + 0.5 - y), 'air')
    for u in (S, S + 6, S + 11):
        seat.put(s.both(room - 0.4, np.abs(y - u) - 0.4), DECK if u != S + 6 else 'spruce_planks')
    seat.put(s.both(s.egg(Q, (0, 24.8, 0), (5.8, 5.8, 6.0)) * 0.68, S + 11.5 - y, (Q[0] - 5.2) * 0.68), 'air')
    # In through the chair.
    Z = s.turned(P, seat.base, seat.yaw)
    seat.put(s.both(s.box(Z, (-7.0, 6.5, 0), (3.4, 1.9, 1.3)), S + 0.5 - y), 'air')
    # A ladder up the side.
    x, _, z = seat.cell(0, 0, 3.4)
    for u in range(S + 1, S + 13):
        k.set(x + 1, u, z, 'cc:hull_plate').set(x, u, z, 'ladder[facing=west]')
    k.air(x, S + 13, z, x, S + 14, z)
    q = seat.cell(1.6, 0, -2.6)
    k.set(q[0], S + 1, q[2], 'lectern[facing=north]')
    for a, b, one in ((3.0, -1.0, 'spruce_stairs[facing=north]'), (-2.6, -3.2, 'barrel[facing=up]'), (3.6, 1.6, 'chiseled_bookshelf[facing=north]')):
        q = seat.cell(a, 0, b)
        k.set(q[0], S + 1, q[2], one)
    q = seat.cell(-2.6, 0, -3.2)
    k.set(q[0], S + 2, q[2], LAMP)
    q = seat.cell(0.4, 0, -3.8)
    k.note(q[0], S + 1, q[2], 'Roll Call', 'One, here. Two, here. Three, here. Four, cheating. Five, here. Six, asleep. Seven, calling the roll. Eight, mostly here. Nine, here. Ten and Eleven, still at it. Twelve, sorry about it.',
           'Thirteen.', 'Thirteen?', facing='east')
    q = seat.cell(1.0, 0, -1.4)
    k.bed(q[0], S + 7, q[2], 'west', 'white')
    q = seat.cell(2.6, 0, 0.6)
    k.set(q[0], S + 7, q[2], 'barrel[facing=up]').set(q[0], S + 8, q[2], 'candle[candles=2,lit=true]')
    q = seat.cell(-1.6, 0, 1.0)
    k.loot(q[0], S + 12, q[2], 'south', kind='barrel')


def eighth_man(seat, S):
    """Where his head was there is a hatch. It is the long way down."""
    k, P = seat.k, seat.P
    Q = s.turned(P, seat.base, seat.yaw, -4, 0, 0.68)
    R = [Q[0] / 0.9, Q[1], Q[2] / 1.08]
    rings = [(0, 6.0), (0.1, 7.0), (0.4, 7.7), (0.72, 8.3), (0.88, 7.3), (0.97, 4.6), (1, 4.2)]
    room = np.maximum(s.lathe(R, (0, 0, 0), (0, 21, 0), rings, flat=False), np.abs(Q[1] - 11) - 11.5) * 0.68
    y = P[1]
    seat.put(room, 'air')
    seat.put(s.both(room - 0.4, np.abs(y - S - 3) - 0.4), DECK)
    # Along the thigh and down the shin to the boot.
    hip, knee, ankle = seat.at(1, -1.5, 3.4), seat.at(8.4, -1.7, 3.8), seat.at(8.6, -11.0, 3.9)
    seat.put(s.limb(P, seat.at(0, -1.0, 2.6), knee, 1.75), 'air')
    seat.put(s.both(s.limb(P, seat.at(0, -1.0, 2.6), knee, 2.4), np.abs(y - S + 7) - 0.4), DECK)
    x, z = round(ankle[0]), round(ankle[2])
    for u in range(S - 18, S - 3):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                k.set(x + a, u, z + b, 'air')
        k.set(x + 1, u, z, 'cc:hull_plate').set(x, u, z, 'ladder[facing=west]')
    seat.put(s.both(s.limb(P, seat.at(8.6, -13.2, 3.9), seat.at(16.5, -13.2, 3.9), 1.7), S - 18.5 - y), 'air')
    seat.put(s.both(s.limb(P, seat.at(8.6, -15.2, 3.9), seat.at(14.4, -15.2, 3.9), 2.2), np.abs(y - S + 19) - 0.4), DECK)
    for i, a in enumerate((15.4, 16.6, 17.8)):
        for b in (3.0, 3.9, 4.8):
            q = seat.cell(a, 0, b)
            k.air(q[0], S - 19 + (1 - min(i, 1)), q[2], q[0], S - 15, q[2])
            if i < 1:
                k.set(q[0], S - 19, q[2], 'cc:hull_plate')
    # The ladder down from the collar.
    q = seat.cell(-1.0, 0, -2.4)
    for u in range(S - 6, S + 11):
        k.set(q[0] + 1, u, q[2], 'cc:hull_plate').set(q[0], u, q[2], 'ladder[facing=west]')
    k.air(q[0], S + 11, q[2], q[0], S + 13, q[2])
    # His cabin.
    for a, b, one in ((2.6, 1.4, 'barrel[facing=up]'), (1.4, 3.4, 'chiseled_bookshelf[facing=west]')):
        p = seat.cell(a, 0, b)
        k.set(p[0], S + 4, p[2], one)
    p = seat.cell(2.6, 0, 1.4)
    k.set(p[0], S + 5, p[2], LAMP)
    p = seat.cell(-2.4, 0, 2.4)
    k.loot(p[0], S + 4, p[2], 'west')
    k.bed(77, S + 4, 19, 'west', 'gray').set(80, S + 4, 25, 'cartography_table').set(81, S + 4, 25, 'barrel[facing=up]').set(81, S + 5, 25, LAMP).set(80, S + 4, 23, 'spruce_stairs[facing=north]')
    # A plank up the arm that he still has on the table.
    path = [(13.6, 4.5, 8.6), (10.4, 9.0, 7.2), (4.5, 9.6, 7.6), (1.2, 14.0, 6.4), (0.4, 14.6, 3.0)]
    for p, q in zip(path, path[1:]):
        n = int(math.dist(p, q) * 3)
        for i in range(n + 1):
            v = [p[j] + (q[j] - p[j]) * i / n for j in range(3)]
            for b in (-0.5, 0.5):
                c = seat.cell(v[0], v[1], v[2] + b)
                k.set(*c, 'spruce_planks').air(c[0], c[1] + 1, c[2], c[0], c[1] + 3, c[2])


def draw(c):
    cockpit(c)
    engine_room(c)
    leg_gantry(c)
    thirteenth_hull(c)
