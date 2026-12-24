"""The four places of the Kiln (C7), a world that went through a firing with everything on it.

The Clay Party's Camp stands round a pit that something put its hand up out of. The Drying Shed has one piece of a broken pot for a roof. The
Glaze Mill was built inside a teapot. The Bottle Kiln is where it was all fired, and what came out wrong went out through the wall.
"""

import math

from craft import DIRS
from joinery import cart, cup, laid
from places_hangingsea import Mason, bezier, tidy

TAU = math.tau
BISQUE = {'cc:bisque': 7, 'white_terracotta': 2}
DUST = {'cc:bisque': 5, 'white_terracotta': 2, 'packed_mud': 1, 'terracotta': 1}
SPOIL = {'clay': 4, 'packed_mud': 3, 'light_gray_terracotta': 2, 'terracotta': 1}
BRICK = {'bricks': 5, 'cc:oven_brick': 3, 'mud_bricks': 2, 'granite': 1}
DECK = {'spruce_planks': 5, 'stripped_spruce_wood': 1, 'oak_planks': 1}
POST = 'stripped_spruce_log[axis=y]'


class Potter(Mason):
    """A Mason whose mixes lie in patches and not in single blocks, so wear reads as stains and the file stays small."""

    def __init__(self, build, grain=(2.7, 1.7)):
        super().__init__(build)
        self.wide, self.high = grain
        self.salt = sum(ord(ch) * (i + 3) for i, ch in enumerate(build.name))

    def pick(self, x, y, z, roles):
        a = int((x + 1.2 * math.sin(y * 0.9 + z * 0.61 + self.salt)) // self.wide)
        b = int((y + 0.7 * math.sin(x * 0.7 + z * 0.45)) // self.high)
        c = int((z + 1.2 * math.sin(y * 1.1 + x * 0.57 + self.salt)) // self.wide)
        n = (a * 73856093 ^ b * 19349663 ^ c * 83492791 ^ self.salt * 2654435761) & 0xffffffff
        n = (n ^ n >> 15) * 2246822519 & 0xffffffff
        n = (n ^ n >> 13) * 3266489917 & 0xffffffff
        return roles[(n ^ n >> 16) * len(roles) >> 32]

    def set(self, x, y, z, block):
        role = self.r(block)
        if not isinstance(role, str):
            role = self.pick(round(x), round(y), round(z), role)
        self.b.set(x, y, z, role)
        return self

    def fill(self, x0, y0, z0, x1, y1, z1, block):
        role = self.r(block)
        x0, y0, z0, x1, y1, z1 = (int(round(v)) for v in (x0, y0, z0, x1, y1, z1))
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.b.set(x, y, z, role if isinstance(role, str) else self.pick(x, y, z, role))
        return self


def finish(k):
    """Drops what hangs loose and the air that need not be written: over the lowest block of a column the game clears everything a drawing leaves open."""
    tidy(k)
    grid, low = k.b.grid, {}
    for (x, y, z), role in grid.items():
        if role != 'air':
            low[x, z] = min(y, low.get((x, z), 999))
    for x, y, z in [p for p, role in grid.items() if role == 'air' and p[1] > low.get((p[0], p[2]), 999)]:
        del grid[x, y, z]
    return k.done()


def capsule(p, a, b, ra, rb):
    """How far a point is from a limb that runs from a to b and thins from ra to rb. Under 0 is inside."""
    ab = [b[i] - a[i] for i in range(3)]
    ap = [p[i] - a[i] for i in range(3)]
    t = max(0.0, min(1.0, sum(ab[i] * ap[i] for i in range(3)) / sum(v * v for v in ab)))
    return math.sqrt(sum((ap[i] - ab[i] * t) ** 2 for i in range(3))) - ra - (rb - ra) * t


def melt(d, e, k=1.2):
    """Two distances joined the way wet clay joins."""
    h = max(0.0, min(1.0, 0.5 + 0.5 * (e - d) / k))
    return e + (d - e) * h - k * h * (1 - h)


CLAYS = {'red': ('terracotta', 'granite_stairs', 'orange_terracotta', 'granite_slab', 'brown_terracotta'),
         'white': ('white_terracotta', 'smooth_sandstone_stairs', 'calcite', 'smooth_sandstone_slab', 'cc:cobalt_glaze'),
         'brown': ('packed_mud', 'mud_brick_stairs', 'brown_terracotta', 'mud_brick_slab', 'terracotta'),
         'green': ('cc:celadon_glaze', 'waxed_oxidized_cut_copper_stairs', 'cyan_terracotta', 'waxed_oxidized_cut_copper_slab', 'cyan_terracotta'),
         'blue': ('calcite', 'diorite_stairs', 'cc:cobalt_glaze', 'diorite_slab', 'cc:cobalt_glaze')}


def potman(k, x, y, z, angle, clay='red', arms='both', hat='brim', grow=0):
    """One of the clay party as the firing left them: a jar with two handles, which is what somebody who stands with their hands on their hips comes to. angle is where they
    look, in degrees from the east by the south, y their first free block and grow how much taller than the others they are."""
    body, _, trim, slab, mark = CLAYS[clay]
    a = math.radians(angle)
    f, s = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))

    def at(fwd, side):
        return x + f[0] * fwd + s[0] * side, z + f[1] * fwd + s[1] * side
    rings = [1.0, 1.6] + [2.0] * (2 + grow) + [1.6]
    for j, r in enumerate(rings):
        k.disc(x, y + j, z, r, trim if j == 0 or j == 2 + grow else body)
    neck = y + len(rings)
    k.set(x, neck, z, trim)
    k.disc(x, neck + 1, z, 1.6, body).disc(x, neck + 2, z, 1.6, body).disc(x, neck + 3, z, 1.0, body)
    # A face, such as it is: two holes and a line.
    for side in (-1, 1):
        k.set(at(1.3, side)[0], neck + 2, at(1.3, side)[1], 'black_terracotta')
    k.set(at(1.2, 0)[0], neck + 1, at(1.2, 0)[1], mark)
    if hat == 'brim':
        k.disc(x, neck + 3, z, 2.0, slab + '[type=bottom]').disc(x, neck + 3, z, 1.0, trim).set(x, neck + 4, z, trim)
    elif hat == 'lid':
        k.disc(x, neck + 3, z, 1.6, trim).set(x, neck + 4, z, slab + '[type=bottom]')
    for side in (-1, 1):
        if arms == 'both' or arms == ('right' if side > 0 else 'left'):
            top, low = y + 3 + grow, y + 1 + grow
            for h, out in ((top, 3), (top, 4), (top - 1, 4), (low, 4), (low, 3)):
                k.set(at(0, side * out)[0], h, at(0, side * out)[1], trim if out == 4 else body)
        else:
            # Where the arm was there is a stump, raw inside.
            k.set(at(0, side * 2.6)[0], y + 3 + grow, at(0, side * 2.6)[1], 'cc:bisque')
    return k


def tent(k, x0, z0, x1, z1, y, open_, inside=None):
    """A ridge tent whose canvas came out of the firing as porcelain: cloth at the foot, glazed from there up. open_ is the end that is tied back."""
    axis = 'x' if open_ in ('east', 'west') else 'z'
    k.ring(x0, y, z0, x1, y, z1, 'white_wool')
    k.gable(x0, z0, x1, z1, y + 1, 'smooth_quartz_stairs', {'white_wool': 1, 'calcite': 2}, axis=axis, ridge='smooth_quartz_slab[type=bottom]')
    mid = (z0 + z1) // 2 if axis == 'x' else (x0 + x1) // 2
    top = y + 1 + ((z1 - z0) if axis == 'x' else (x1 - x0)) // 2
    for end in ('low', 'high'):
        e = {'x': (x0, x1), 'z': (z0, z1)}[axis][end == 'high']
        if (end == 'high') == (open_ in ('east', 'south')):
            for h in range(y, top + 1):
                for w in range(-2, 3):
                    if abs(w) <= (top - h) * 0.9 and abs(w) < 2:
                        k.set(*((e, h, mid + w) if axis == 'x' else (mid + w, h, e)), 'air')
        for h in range(y, top + 1):
            out = e + (1 if end == 'high' else -1)
            k.set(*((out, h, mid) if axis == 'x' else (mid, h, out)), 'spruce_fence' if h > y or (end == 'high') != (open_ in ('east', 'south')) else 'spruce_fence')
    return k


# the pit and what came up out of it

def clay_camp(c):
    k = Potter(c.build('kilnworld_clay_camp', (62, 50, 62), 'a clay party came for the clay and dug a pit, and on the ninth day a hand came up out of it that had the nick in its thumb that Denny has. '
                       'They built a scaffold round it to measure it. The canvas has gone to porcelain and the party are standing round the rim, fired where they stood'))
    X, Z, G = 31, 24, 3
    START, TURNS = math.radians(90), 1.35

    def lie(x, z):
        """The height of the ground at a column, in halves where the ramp climbs, and whether it is the ramp."""
        r, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
        wave = 0.7 * math.sin(3 * a + 1) + 0.4 * math.sin(7 * a + 2)
        if r < 15.3:
            for n in (0, 1):
                t = ((a - START) % TAU + n * TAU) / (TURNS * TAU)
                if t <= 1 and abs(r - (14.4 - 7.2 * t)) < 1.55:
                    return round(16 * (1 - t)) / 2, True
            return max(0, min(8, round((r - 6.6) * 8 / 8.6))), False
        if r < 18.6 + wave:
            return 8, False
        return max(G, round(8 - (r - 18.6 - wave) * 1.05)), False
    beds = ({'mud': 2, 'clay': 3}, {'clay': 5, 'mud': 1}, 'clay', 'light_gray_terracotta', 'terracotta', 'orange_terracotta', 'terracotta', {'cc:bisque': 3, 'white_terracotta': 1}, SPOIL)
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            r = math.hypot(x - X, z - Z)
            if r > 25:
                continue
            h, ramp = lie(x, z)
            if h <= G and r > 15.3:
                continue
            n = int(h)
            if r < 16:
                for y in range(n + 1):
                    k.set(x, y, z, beds[y])
                if ramp:
                    k.set(x, n, z, 'packed_mud')
                    if h > n:
                        k.set(x, n + 1, z, 'mud_brick_slab[type=bottom]')
            else:
                k.fill(x, 0, z, x, n - 1, z, 'packed_mud').set(x, n, z, SPOIL)
    k.ground(DUST, edge=4, y=G, keep=lambda x, z: math.hypot(x - X, z - Z) > 15)
    # The way in from the south, up over the spoil and down round the pit.
    k.path([(X + 3, 61), (X - 2, 54), (X, 47)], 4, {'packed_mud': 3, 'mud_bricks': 1}, y=G)
    for z in range(Z + 16, 49):
        for x in range(X - 2, X + 3):
            h = next((y for y in range(9, 2, -1) if not k.empty(x, y, z)), None)
            if h:
                k.set(x, h, z, 'packed_mud')
    k.disc(X, 0, Z, 5.4, {'mud': 3, 'clay': 2})

    # The hand. Wet at the wrist, dry at the palm and glazed at the tips, because the top of it was done before the bottom had set.
    limbs = [[((-2.2, -3, -1), (-2, 9, -1), 3.3, 3.1), ((2.2, -3, -1), (2, 9, -1), 3.3, 3.1), ((-2, 9, -1), (-6.4, 20.5, -.6), 3.1, 2.4), ((-.8, 9, -1), (-2.2, 21.6, -1), 3.1, 2.4),
              ((.8, 9, -1), (2.2, 21, -1), 3.1, 2.4), ((2, 9, -1), (6.2, 19.2, -.6), 3.1, 2.3)],
             [((-3, 9, 0), (-9, 14, 1.2), 3.1, 2.6), ((-9, 14, 1.2), (-14.2, 20, 2), 2.4, 1.9), ((-14.2, 20, 2), (-16, 26.8, 1.2), 1.9, 1.4)],
             [((-6.4, 20.5, -.6), (-9.8, 30, -1), 2.1, 1.8), ((-9.8, 30, -1), (-11.6, 37, .6), 1.8, 1.6), ((-11.6, 37, .6), (-12, 41.6, 3.2), 1.6, 1.3)],
             [((-2.2, 21.6, -1), (-3.2, 32, -1.6), 2.2, 1.9), ((-3.2, 32, -1.6), (-3.6, 40, 0), 1.9, 1.6), ((-3.6, 40, 0), (-3.4, 45.4, 2.8), 1.6, 1.3)],
             [((2.2, 21, -1), (4, 31, -1.4), 2.1, 1.8), ((4, 31, -1.4), (5.2, 38.4, .3), 1.8, 1.5), ((5.2, 38.4, .3), (5.6, 43, 3), 1.5, 1.3)],
             [((6.2, 19.2, -.6), (10, 27, -.8), 2.0, 1.6), ((10, 27, -.8), (12.6, 33, .4), 1.6, 1.4), ((12.6, 33, .4), (13.6, 37, 2.8), 1.4, 1.2)]]
    tips = {1: 26.8, 2: 41.6, 3: 45.4, 4: 43, 5: 37}
    hand = {}
    for x in range(-19, 17):
        for y in range(0, 49):
            for z in range(-6, 8):
                p, best, whose = (x, y, z), 99.0, 0
                for i, chain in enumerate(limbs):
                    d = 99.0
                    for limb in chain:
                        d = melt(d, capsule(p, *limb), 1.4)
                    if d < best:
                        whose = i
                    best = melt(best, d, 0.5)
                if best > 0.12 or math.dist(p, (-.5, 15.5, 7.2)) < 5.6:
                    continue
                hand[p] = whose
    for (x, y, z), i in hand.items():
        inner = all((x + a, y + b, z + d) in hand for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
        drip = tips.get(i, 99) - 3.6 - 3.4 * abs(math.sin(x * 1.9 + z * 2.3)) - (2 if (x * 7 + z * 5) % 4 == 0 else 0)
        crease = i and any(abs(y - q) < 0.6 for q in {1: (20,), 2: (30, 37), 3: (32, 40), 4: (31, 38), 5: (27, 33)}[i])
        nail = i and y > tips[i] - 3.4 and (x, y, z - 1) not in hand and (x - 1, y, z) in hand and (x + 1, y, z) in hand
        k.set(X + x, y, Z + z, 'packed_mud' if inner else 'calcite' if nail else 'cc:celadon_glaze' if y > drip else 'terracotta' if crease else {'clay': 3, 'mud': 2} if y < 4 else {'clay': 5, 'light_gray_terracotta': 1}
              if y < 8 else {'clay': 2, 'light_gray_terracotta': 2, 'packed_mud': 1} if y < 11 else {'light_gray_terracotta': 1, 'terracotta': 1, 'cc:bisque': 1} if y < 14 else BISQUE)
    # The lines of the palm, and the nick in the thumb that they knew him by.
    for line in (((7, 17, 0), (4, 18, 0), (0, 17.5, 0), (-3, 21, 0)), ((-7, 17.5, 0), (-3, 17, 0), (1, 15, 0), (5, 12.5, 0)), ((-7, 17.5, 0), (-1.5, 17, 0), (.5, 12.5, 0), (-2.2, 8.5, 0))):
        for _, (x, y, _z) in bezier(*line, 30):
            z = max((q for q in range(-6, 8) if (round(x), round(y), q) in hand), default=None)
            if z is not None:
                k.set(X + round(x), round(y), Z + z, 'brown_terracotta')
    k.air(X - 18, 24, Z, X - 17, 24, Z + 4).set(X - 16, 24, Z + 3, 'brown_terracotta').set(X - 16, 24, Z + 2, 'brown_terracotta')

    # The scaffold they put up behind it to measure it: two lifts, a landing at each end and a gangway along the back of the hand.
    tall, west, east = (8, 16, 24), (X - 10, X - 8), (X + 1, X + 4)
    for x in (X - 11, X - 3, X + 5):
        for z in (Z - 13, Z - 5) if x != X - 3 else (Z - 13,):
            k.fill(x, 0, z, x, 27, z, POST)
    for i, y in enumerate(tall):
        for x0, x1 in (west, east):
            if y > 8 or x0 == west[0]:
                k.fill(x0, y, Z - 12, x1, y, Z - 6, DECK)
        k.fill(X - 11, y, Z - 13, X + 5, y, Z - 13, 'stripped_spruce_log[axis=x]')
        if i:
            k.fill(X - 11, y, Z - 8, X + 5, y, Z - 6, DECK).fill(X - 11, y, Z - 5, X + 5, y, Z - 5, 'stripped_spruce_log[axis=x]')
        for x in (X - 11, X + 5):
            k.fill(x, y, Z - 12, x, y, Z - 6, 'stripped_spruce_log[axis=z]')
    k.flight(X - 7, 9, Z - 12, 'east', 8, 2, 'spruce_stairs').flight(X, 17, Z - 9, 'west', 8, 2, 'spruce_stairs')
    for y0, y1 in zip(tall, tall[1:]):
        k.line((X - 11, y0 + 1, Z - 13), (X - 3, y1 - 1, Z - 13), 'stripped_spruce_wood').line((X + 5, y0 + 1, Z - 13), (X - 3, y1 - 1, Z - 13), 'stripped_spruce_wood')
    # Rails, and sheets that were hung against the wind and set.
    for y in tall[1:]:
        for x in range(X - 11, X + 6):
            k.soft(x, y + 1, Z - 13, 'spruce_fence')
            if not any((x - X, y + 1, q) in hand for q in (-5, -4)) and not (y == 16 and X - 10 <= x <= X - 8):
                k.soft(x, y + 1, Z - 5, 'spruce_fence')
        for z in range(Z - 12, Z - 5):
            k.soft(X - 11, y + 1, z, 'spruce_fence').soft(X + 5, y + 1, z, 'spruce_fence')
    for x0, x1, y0, y1 in ((X - 10, X - 5, 18, 22), (X - 1, X + 4, 10, 14)):
        k.fill(x0, y0, Z - 14, x1, y1, Z - 14, {'white_wool': 2, 'calcite': 3})
    for x in (X - 9, X + 3):
        for y in tall[1:]:
            k.set(x, y - 1, Z - 7, 'lantern[hanging=true]')
    # On the top lift a sighting glass, a tally board and the staff they held against it. It is off the top of the staff.
    for y in range(9, 41):
        k.set(X + 7, y, Z - 5, 'red_concrete' if y // 3 % 2 else 'white_concrete')
    k.fill(X + 6, 24, Z - 5, X + 6, 24, Z - 5, 'stripped_spruce_log[axis=x]').fill(X + 6, 16, Z - 5, X + 6, 16, Z - 5, 'stripped_spruce_log[axis=x]')
    k.set(X + 3, 25, Z - 7, 'spruce_fence').set(X + 3, 26, Z - 7, 'observer[facing=south]').set(X + 1, 25, Z - 12, 'barrel[facing=up]').set(X + 1, 26, Z - 12, 'white_candle[candles=3,lit=true]')
    # The crook of the thumb, where somebody sat with it, and a plank across the palm.
    k.fill(X - 10, 16, Z - 5, X - 8, 16, Z - 4, DECK)
    for x in range(X - 10, X - 7):
        for z in range(Z - 4, Z + 5):
            if k.empty(x, 16, z):
                k.set(x, 16, z, DECK)
            k.air(x, 17, z, x, 20, z)
    k.set(X - 10, 17, Z + 1, 'brown_wool').set(X - 10, 17, Z + 2, 'flower_pot').set(X - 10, 17, Z, 'white_candle[candles=2,lit=true]')
    k.note(X - 10, 17, Z + 4, 'Measurements', 'Height from the floor of the pit, forty six. Across the knuckles, nineteen. It grew two in the night.',
           'There is a nick in the thumb. Denny did that on a tin the first day. He put his hand in the clay to cool it.', 'It has the skip. We have asked for it back.', facing='north')
    # It took the skip off the crane on the eighth day and has it still, on its chain over one finger.
    sx, sz = X - 2, Z + 6
    k.fill(X - 7, 16, Z + 3, X - 4, 16, Z + 4, DECK).air(X - 7, 17, Z + 3, X - 4, 19, Z + 4)
    k.fill(sx - 1, 15, sz - 1, sx + 1, 15, sz + 1, 'waxed_weathered_cut_copper').ring(sx - 1, 16, sz - 1, sx + 1, 17, sz + 1, 'waxed_weathered_copper').air(sx, 16, sz, sx, 20, sz)
    k.set(sx - 1, 17, sz - 1, 'air').set(sx - 1, 16, sz - 1, 'spruce_planks').set(X - 4, 16, Z + 5, 'spruce_planks').set(X - 4, 17, Z + 5, 'air')
    k.set(sx + 1, 18, sz, 'clay').set(sx + 1, 18, sz + 1, 'clay').set(sx, 18, sz + 1, 'clay')
    k.fill(sx - 1, 18, sz + 1, sx - 1, 43, sz + 1, 'iron_chain[axis=y]').fill(sx - 1, 44, sz, sx - 1, 44, sz + 1, 'iron_block')
    k.loot(sx, 16, sz, 'north')
    # The crane it took it off. There is a stump where the jib was and the chain still runs across.
    bx, bz = X + 17, Z - 4
    k.fill(bx - 2, 8, bz - 2, bx + 2, 8, bz + 2, 'spruce_planks')
    for dx, dz in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
        k.line((bx + dx, 9, bz + dz), (bx + dx * 0.2, 27, bz + dz * 0.2), POST)
    for y in (13, 18, 23):
        w = round(2 - y * 0.055)
        k.ring(bx - w, y, bz - w, bx + w, y, bz + w, 'spruce_planks')
    k.fill(bx, 26, bz, bx, 31, bz, 'stripped_dark_oak_log[axis=y]').set(bx, 32, bz, 'lantern')
    k.line((bx + 3, 25, bz), (bx - 4, 30, bz), 'stripped_dark_oak_wood').fill(bx + 2, 22, bz - 1, bx + 4, 24, bz + 1, 'clay').set(bx - 5, 31, bz, 'spruce_fence')
    k.cable((bx - 1, 31, bz), (sx - 1, 45, sz + 1), 5, 'iron_chain[axis=x]')
    # The other half of the jib, where it came down.
    k.line((bx + 1, 8, bz + 12), (bx - 4, 7, bz + 22), 'stripped_dark_oak_wood')

    # The party. Eleven were sent.
    for angle, clay, hat, grow in ((18, 'white', 'brim', 1), (52, 'red', 'lid', 0), (125, 'green', 'brim', 1), (193, 'blue', 'lid', 1), (226, 'brown', 'brim', 0), (306, 'red', 'brim', 1)):
        a = math.radians(angle)
        x, z = X + 17 * math.cos(a), Z + 17 * math.sin(a)
        potman(k, round(x), 9, round(z), angle + 180, clay, 'both', hat, grow)
    x, z = X + 17 * math.cos(math.radians(158)), Z + 17 * math.sin(math.radians(158))
    potman(k, round(x), 9, round(z), 338, 'brown', 'left', 'none', 2)
    potman(k, bx - 1, 9, bz + 8, 200, 'white', 'both', 'lid', 0)
    # One had not come out of his tent. He came out through it.
    tent(k, 4, 50, 11, 56, 4, 'east')
    k.breach(7.5, 9.5, 53, 3.4)
    potman(k, 7, 4, 53, 350, 'green', 'both', 'lid', 2)
    for x, z in ((3, 58), (6, 59), (12, 58), (13, 55), (2, 49)):
        k.soft(x, 4, z, 'smooth_quartz_slab[type=bottom]')
    # The tent the log was kept in.
    tent(k, 3, 40, 10, 46, 4, 'east')
    k.bed(4, 4, 42, 'west', 'white').set(4, 4, 44, 'barrel[facing=up]').set(4, 5, 44, 'lantern').rug(5, 41, 9, 45, 4, 'light_gray', None)
    k.note(7, 4, 42, 'Clay Party Log', 'Day 3.\nThe clay is the best any of us have seen. It takes a shape and holds it.\n\nIt is warm in the pit.',
           'Day 9.\nDenny did not come up out of the pit for supper. He is standing at the edge and he will not turn round.\n\nHe is very hard to the touch.',
           'Day 10.\nDenny is taller than the tent pole this morning. So is Marta. Nobody has said anything about it.\n\nWe set the table for eleven.',
           'Day 11.\nIt is warm everywhere now. The tent has gone stiff.\n\nWe have enough clay. We have enough. Tell them we have enough.', facing='south')
    # Two more, one trodden flat on a side like an egg.
    tent(k, 2, 4, 8, 11, 4, 'south')
    k.breach(7.5, 6.5, 7, 2.6, {'smooth_quartz_slab[type=bottom]': 2, 'calcite': 1}).bed(3, 4, 6, 'north', 'white').set(3, 4, 8, 'spruce_trapdoor[facing=north,half=bottom,open=false]')
    tent(k, 53, 3, 59, 10, 4, 'south')
    k.bed(54, 4, 5, 'north', 'white').bed(58, 4, 5, 'north', 'white').set(56, 4, 4, 'barrel[facing=south]').set(56, 5, 4, 'lantern').rug(55, 5, 57, 9, 4, 'light_gray', None)
    # Supper. The table is laid for eleven and one of them came.
    for x in (42, 48, 54):
        for z in (47, 55):
            k.fill(x, 4, z, x, 10, z, POST)
    for x in range(41, 56):
        for z in range(46, 57):
            # The cloth hangs from a ridge and dips between the poles. One corner has dropped off it like the edge of a plate.
            h = 12.6 - 0.085 * (z - 51) ** 2 - 0.9 * math.sin((x - 42) / 6 * math.pi) ** 2
            if (x - 56) + (z - 57) * 1.3 > -6.5 + 0.8 * math.sin(x * 2.1):
                continue
            n = int(h)
            k.set(x, n, z, {'white_wool': 3, 'calcite': 2})
            if h - n > 0.5:
                k.set(x, n + 1, z, 'smooth_quartz_slab[type=bottom]')
            if z in (46, 56) and (x // 2) % 2:
                k.set(x, n - 1, z, 'smooth_quartz_slab[type=top]')
    for x, z in ((53, 56), (55, 54), (56, 57), (54, 58), (57, 55)):
        k.soft(x, 4, z, 'smooth_quartz_slab[type=bottom]')
    for x in (42, 48, 54):
        k.fill(x, 11, 51, x, 12, 51, 'air')
    k.fill(41, 11, 51, 55, 11, 51, 'stripped_spruce_log[axis=x]').fill(42, 4, 57, 42, 4, 57, 'air')
    laid(k, 43, 4, 51, 10, 2, 'spruce', 'spruce_stairs', 'ccecpcccecccecpccecc', 'white')
    k.set(48, 10, 51, 'lantern[hanging=true]').set(45, 10, 51, 'iron_chain[axis=y]').set(45, 9, 51, 'lantern[hanging=true]').set(52, 10, 51, 'lantern[hanging=true]')
    potman(k, 38, 4, 52, 0, 'blue', 'both', 'none', 0)
    k.set(41, 4, 51, 'spruce_slab[type=top]').set(42, 4, 51, 'spruce_slab[type=top]').set(41, 5, 51, 'white_candle[candles=1,lit=false]').set(41, 4, 52, 'spruce_slab[type=top]').set(42, 4, 52, 'spruce_slab[type=top]')
    k.set(52, 4, 58, 'campfire[lit=true]').fill(51, 4, 58, 51, 6, 58, 'spruce_fence').fill(53, 4, 58, 53, 6, 58, 'spruce_fence').set(52, 6, 58, 'spruce_fence').set(52, 5, 58, 'cauldron')
    k.crates(55, 4, 49, 5).set(57, 4, 54, 'water_cauldron[level=2]')
    # What they had already dug, cut and wrapped to go home. They had enough.
    for i, x in enumerate(range(14, 26, 3)):
        for j, z in enumerate((49, 52, 55, 58)):
            if x > 23 and z > 54:
                continue
            for y in range(1 + (i * 3 + j * 5) % 3 // 2 + (j == 0)):
                k.fill(x, 4 + y * 2, z, x + 1, 5 + y * 2, z + 1, 'white_wool' if (i + j * 2 + y) % 5 == 0 else 'clay')
    cart(k, 30, 4, 50, 'south', 'spruce', ('clay', 'clay', 'mud'))
    for x, z, h in ((26, 60, 5), (37, 47, 5), (26, 46, 5)):
        k.lamp(x, 4, z, h, arm='east' if x < X else 'west', foot='mud_brick_wall')
    k.loot(X + 5, 1, Z - 2, 'west', kind='barrel').set(X + 5, 1, Z - 3, 'barrel[facing=up]').set(X + 5, 1, Z - 1, 'lantern')
    k.fill(X - 6, 1, Z + 3, X - 6, 2, Z + 3, 'lightning_rod[facing=up]')
    # The eleventh rolled off the rim, down the spoil and through the tent, and broke across the middle.
    k.disc(13, 4, 12, 1.6, 'packed_mud').disc(13, 5, 12, 2, 'packed_mud', inner=1).disc(13, 6, 12, 2, 'brown_terracotta', inner=1).air(13, 5, 12, 13, 6, 12).set(12, 6, 10, 'air').set(13, 6, 10, 'air')
    cup(k, 10, 6, 7, 2, 'east', 'packed_mud')
    for x, z, block in ((16, 9, 'mud_brick_slab[type=bottom]'), (15, 6, 'mud_brick_slab[type=bottom]'), (14, 8, 'packed_mud'), (11, 15, 'mud_brick_slab[type=bottom]'), (16, 13, 'mud_brick_slab[type=bottom]')):
        k.soft(x, 4, z, block)
    k.scatter(0, 0, 61, 61, 4, {'dead_bush': 3, 'decorated_pot': 1, 'terracotta': 1}, 0.012, on=('bisque', 'white_terracotta', 'packed_mud'))
    # Something under the flat ground, so it does not hang in the air where the land falls away.
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            if not k.empty(x, G, z) and k.empty(x, G - 1, z):
                k.fill(x, 0, z, x, G - 1, z, 'packed_mud')
    return finish(k)


# the shed with one piece of a pot for a roof

WET = ('clay', 'andesite_stairs', 'andesite_slab', 'gray_terracotta', 'andesite_wall')
LEATHER = ('packed_mud', 'mud_brick_stairs', 'mud_brick_slab', 'brown_terracotta', 'mud_brick_wall')
RED = ('terracotta', 'granite_stairs', 'granite_slab', 'brown_terracotta', 'granite_wall')
DRY = ('white_terracotta', 'smooth_sandstone_stairs', 'smooth_sandstone_slab', 'brown_terracotta', 'sandstone_wall')
BACKWARD = {'south': 'north', 'north': 'south', 'east': 'west', 'west': 'east'}


def head(k, x, y, z, way, clay, hair='', upto=8, awake=0):
    """A head seven wide and eight high that looks way, its middle at x, z and its chin at y. hair is any of top, beard, brow, bun and fringe. upto leaves it unfinished from
    there up, and awake opens its eyes and has them look 1 to its left or -1 to its right."""
    body, stairs, slab, dark, wall = clay
    back = BACKWARD[way]

    def put(d, j, w, block):
        dx, dz = k.way(way, d, w)
        k.set(x + dx, y + j, z + dz, block)
    for j in range(min(8, upto)):
        for d in range(-3, 3):
            for w in range(-3, 4):
                deep, wide = max(-2 - d, d - 1), abs(w) - 2
                if deep > 0 and wide > 0 or j == 7 and (deep > 0 or wide > 0) or j == 0 and (wide > 0 or deep > 0 and abs(w) > 1):
                    continue
                front = d == 2 or d == 1 and abs(w) == 3
                tress = 'top' in hair and (j >= 6 or j >= 3 and d < 0 or j >= 5 and d < 2 and abs(w) == 3) or 'fringe' in hair and j >= 5 and (w < 2 or j > 5) or 'beard' in hair and j < 3 and (d > -1) and not (j == 1 and abs(w) < 2)
                put(d, j, w, dark if tress else body)
    if upto > 4:
        for w in (-2, -1, 1, 2):
            # A lid with the line of the lashes under it, or an eye.
            put(1, 4, w, 'black_terracotta')
            put(2, 4, w, slab + '[type=top]' if not awake else 'black_terracotta' if w * awake in (1, -2) else 'calcite')
            if upto > 5:
                put(3, 5, w, (slab if 'brow' not in hair else 'dark_oak_slab') + '[type=bottom]')
    if upto > 3:
        put(3, 3, 0, '%s[facing=%s]' % (stairs, back))
        put(3, 2, 0, slab + '[type=top]')
        for w in (-4, 4):
            put(0, 3, w, wall)
        if upto > 4:
            put(3, 4, 0, wall)
            for w in (-4, 4):
                put(0, 4, w, wall)
    for w in (-1, 0, 1):
        put(1, 1, w, 'black_terracotta')
        put(2, 1, w, slab + '[type=bottom]')
    if 'bun' in hair:
        for d, j, w in ((-1, 8, 0), (-2, 8, 0), (-1, 8, 1), (-2, 8, 1), (-1, 8, -1), (-2, 8, -1), (-1, 9, 0)):
            put(d, j, w, dark)
    return k


def jar(k, x, y, z, rings, clay, trim):
    """A jar thrown in one piece: its radius for each course."""
    for j, r in enumerate(rings):
        k.disc(x, y + j, z, r, trim if j in (0, len(rings) - 1) or r == max(rings) and j % 3 == 1 else clay)
    return k


def drying_shed(c):
    k = Potter(c.build('kilnworld_drying_shed', (60, 48, 54), 'one piece of a broken pot, sixty blocks from side to side and forty high, propped on timber with three floors of racks under it. The racks at one end are '
                       'full of pots. On the racks at the other end the pots have faces, and one of the faces has its eyes open'))
    CX, CY, CZ, RX, RY, RZ = 24, -8, 40, 62, 50, 36
    rng = k.rng

    def tri(v):
        return abs(v % 2 - 1) * 2 - 1

    def back(x, y):
        """The first free z behind which the roof has come down to a height."""
        return math.ceil(CZ - RZ * math.sqrt(max(0.0, 1 - ((x - CX) / RX) ** 2 - ((y - CY) / RY) ** 2)) + 1.6)
    k.ground(DUST, edge=4)
    k.path([(4, 36), (2, 20), (4, 6), (16, 2), (34, 2)], 2.6, {'packed_mud': 4, 'mud_bricks': 1}).path([(30, 53), (31, 44), (31, 36)], 5, {'packed_mud': 4, 'mud_bricks': 1}).path([(6, 38), (54, 38)], 7, {'packed_mud': 4, 'mud_bricks': 1})
    # The roof: blue and white outside, with waves on it and a row of people walking along its foot. Bare clay inside, with the marks of the wheel.
    folk = ('.#.', '###', '.#.', '.#.', '#.#')
    for x in range(1, 59):
        for y in range(0, 45):
            for z in range(1, 52):
                q = math.sqrt(((x - CX) / RX) ** 2 + ((y - CY) / RY) ** 2 + ((z - CZ) / RZ) ** 2)
                off = (q - 1) * (36 + 12 * ((y - CY) / RY) ** 2)
                if not -1.15 < off <= 1.05:
                    continue
                a = math.degrees(math.atan2((y - CY) / RY, (CZ - z) / RZ))
                v = math.radians(a) * 43
                if a > 88 + 8 * tri(x * 0.11 + 0.25) + 4 * tri(x * 0.37) + 1.5 * tri(x * 0.9) or abs(x - 30) > 27 - 2.4 * tri(v * 0.07) - 1.6 * tri(v * 0.27 + (0.7 if x > CX else 0)):
                    continue
                crack = abs(x - (17 + 2.6 * math.sin(v * 0.17) + 1.5 * tri(v * 0.31)))
                if off > 0:
                    blue = y in (1, 3, 12, 14)
                    if 4 < y < 11:
                        i, w = divmod(x - 8, 4)
                        blue = 5 <= y < 10 and 0 <= i < 11 and w < 3 and folk[9 - y][w] == '#'
                    elif y > 15:
                        # Waves the way they are painted on a bowl, each row in front of the one over it.
                        for j in range(int((v - 23) // 6) - 2, int((v - 23) // 6) + 1):
                            u = (x + (12 if j % 2 else 0)) % 24 - 12
                            d = math.hypot(u, v - 23 - 6 * j)
                            if d <= 12.3:
                                blue = d > 10.9 or 6.9 < d <= 8.4 or d < 3
                                break
                    k.set(x, y, z, 'gold_block' if crack < 0.6 else 'cc:cobalt_glaze' if blue else 'calcite')
                else:
                    k.set(x, y, z, 'terracotta' if int(v) % 7 == 0 else BISQUE)

    # Timber holds it up: a tall row in front, a second row behind it and struts from both to the edge.
    def roof(x, z, low=1):
        return next((y for y in range(low, 47) if not k.empty(x, y, z)), 47)
    bents = (5, 16, 27, 34, 42, 50, 57)
    for x in bents:
        for z in (26, 35):
            top = roof(x, z)
            k.fill(x, 1, z, x, top - 1 if top < 47 else 24, z, POST)
            for h, r in ((1, 1), (2, 0)):
                k.fill(x - r, h, z - r, x + r, h, z + r, {'mud_bricks': 3, 'bricks': 1})
        rear = back(x, 9) + 1
        k.fill(x, 1, rear, x, min(roof(x, rear) - 1, 40), rear, POST)
        far = next((z for z in range(49, 36, -1) if roof(x, z) < 47), None)
        if far:
            k.line((x, 26, 35), (x, roof(x, far) - 1, far), 'stripped_spruce_wood')
        k.fill(x, 10, rear, x, 10, 26, 'stripped_spruce_log[axis=z]').fill(x, 20, back(x, 20), x, 20, 35, 'stripped_spruce_log[axis=z]')
        for z, y in ((26, 9), (35, 19)):
            for i in (1, 2, 3):
                k.set(x - i, y - (3 - i), z, 'spruce_stairs[facing=west,half=top]').set(x + i, y - (3 - i), z, 'spruce_stairs[facing=east,half=top]')
    # Two floors of planks over the ground, with a rail where they look out.
    for x in range(4, 58):
        for y, z1 in ((10, 25), (20, 34)):
            z0 = back(x, y) - 1 if y == 10 else max(back(x, y), back(x, 29) - 3)
            for z in range(z0, z1 + 1):
                if k.empty(x, y, z):
                    k.set(x, y, z, DECK)
            if x not in bents:
                k.set(x, y, z1 + 1, 'stripped_spruce_log[axis=x]')
            k.soft(x, y + 1, z1 + 1, 'spruce_fence')
    # Up from the yard in the middle, then along the front of the gallery through a well in the floor over it.
    k.air(29, 11, 26, 32, 12, 26).flight(29, 1, 35, 'north', 10, 4, 'spruce_stairs', head=5).fill(29, 10, 25, 32, 10, 25, DECK)
    for z in range(26, 36):
        for x in (28, 33):
            k.fill(x, 1, z, x, 36 - z, z, 'spruce_planks').set(x, 37 - z, z, 'spruce_fence')
    k.air(17, 20, 24, 26, 20, 25).flight(26, 11, 25, 'west', 10, 2, 'spruce_stairs')
    for x in range(17, 28):
        k.set(x, 21, 26, 'spruce_fence').set(x, 21, 23, 'spruce_fence')
    k.set(27, 21, 24, 'spruce_fence').set(27, 21, 25, 'spruce_fence')

    # The west end is pots. Big ones on the ground, still wet, then leather, then dry under the roof.
    shapes = ((1.0, 1.6, 2.0, 2.0, 1.6, 0.0, 1.0), (1.6, 2.0, 2.0, 2.0, 1.0), (1.0, 1.6, 2.0, 1.6, 1.0, 1.0, 1.6), (1.6, 1.6, 1.0, 0.0, 1.0))
    for i, (x, dz) in enumerate(((8, 2), (13, 3), (20, 2), (24, 5), (9, 9), (20, 9))):
        clay = (WET, LEATHER, WET, RED, LEATHER, WET)[i]
        jar(k, x, 1, back(x, 7) + dz, shapes[i % 4], clay[0], clay[3])
    small = (('decorated_pot',), ('mud_brick_wall', 'flower_pot'), ('packed_mud',), ('granite_wall', 'mud_brick_wall'), ('flower_pot',), ('light_gray_terracotta', 'mud_brick_slab[type=bottom]'), ('terracotta', 'granite_wall'),
             ('mud_brick_wall', 'mud_brick_slab[type=bottom]'))
    pale = (('decorated_pot',), ('sandstone_wall', 'flower_pot'), ('white_terracotta',), ('diorite_wall', 'sandstone_wall'), ('flower_pot',), ('calcite', 'smooth_sandstone_slab[type=bottom]'), ('cc:bisque', 'sandstone_wall'),
            ('sandstone_wall', 'smooth_sandstone_slab[type=bottom]'))
    for floor, wares in ((10, small), (20, pale)):
        for x in range(6, 27):
            z = back(x, floor + 8)
            if x in (6, 11, 16, 21, 26):
                k.fill(x, floor + 1, z, x, floor + 7, z + 1, 'stripped_oak_log[axis=y]')
                continue
            for n in range(3):
                y = floor + 1 + n * 3
                k.set(x, y, z, 'oak_slab[type=top]').set(x, y, z + 1, 'oak_slab[type=top]')
                if n < 2 and rng.random() < 0.86 or n == 2 and rng.random() < 0.4:
                    for j, part in enumerate(rng.choice(wares)[:2 if n < 2 else 1]):
                        k.soft(x, y + 1 + j, z + (x + n) % 2, part)
    # The east end is the party, or eleven heads that have the look of them. All of them are asleep but one.
    looks = ('top', 'beard', '', 'top brow', 'bun top', 'fringe', '', 'beard top', 'brow')
    for n in range(9):
        floor, i = (n // 3) * 10, n % 3
        x = 38 + i * 8
        y, z = floor + 1, back(min(56, x + 3), floor + 8) + 4
        k.fill(x - 4, y, z - 3, x + 3 + (i == 2), y, z + 1, 'oak_planks').fill(x - 4, y, z + 2, x + 3 + (i == 2), y, z + 2, 'stripped_oak_log[axis=x]')
        head(k, x, y + 1, z - 1, 'south' if n != 8 else 'west', (WET, LEATHER, DRY)[n // 3] if n != 4 else RED, looks[n], awake=1 if n == 8 else 0)
        if n % 2 == 0:
            k.soft(x - 4, y + 1, z + 2, 'white_candle[candles=2,lit=true]')
    # Somebody kept count on the inside of the roof, in fives.
    def scratch(x, y):
        z = next((q for q in range(38, 5, -1) if not k.empty(x, y, q) and 'log' not in k.get(x, y, q) and 'wood' not in k.get(x, y, q)), None)
        if z:
            k.set(x, y, z, 'black_terracotta')
    for row, y in enumerate((30, 36)):
        for g in range(5 - row * 2):
            x = 8 + g * 9
            for i in range(4):
                for h in range(4):
                    scratch(x + i * 2, y + h)
            if (row, g) != (1, 2):
                for i in range(-1, 8):
                    scratch(x + i, y + round(0.2 + i * 0.42))
    for x in range(8, 56, 8):
        z = back(x - 2, 28) + 2
        k.set(x + 1, 9, 24, 'lantern[hanging=true]').set(x - 1, 19, 31, 'lantern[hanging=true]').soft(x - 2, roof(x - 2, z, 22) - 1, z, 'lantern[hanging=true]')

    # The tenth is on its way up, in a sling from the edge of the roof.
    hx = 22
    hz = next(z for z in range(50, 34, -1) if all(roof(hx + d, z, 30) < 47 for d in (-1, 0, 1))) - 1
    head(k, hx, 22, hz, 'south', LEATHER, 'fringe')
    for x in (hx - 4, hx + 4):
        k.fill(x, 21, hz - 1, x, 30, hz - 1, 'iron_chain[axis=y]').line((x, 31, hz - 1), (hx, 34, hz - 1), 'iron_chain[axis=x]')
    k.fill(hx - 4, 21, hz - 1, hx + 4, 21, hz - 1, 'stripped_dark_oak_log[axis=x]').fill(hx - 4, 21, hz + 1, hx + 4, 21, hz + 1, 'stripped_dark_oak_log[axis=x]').fill(hx - 3, 21, hz - 3, hx + 3, 21, hz + 2, 'dark_oak_planks')
    k.fill(hx, 34, hz - 1, hx, roof(hx, hz - 1, 32) - 1, hz - 1, 'iron_chain[axis=y]')
    k.fill(hx - 3, 1, hz - 2, hx + 3, 1, hz + 2, {'hay_block[axis=x]': 2, 'hay_block[axis=z]': 1}).fill(hx - 2, 2, hz - 1, hx + 1, 2, hz + 1, 'hay_block[axis=x]')
    # The eleventh was dropped. It is hollow.
    head(k, 9, 1, 47, 'east', DRY, '', upto=6)
    k.air(7, 1, 45, 10, 6, 49).fill(7, 1, 45, 10, 1, 49, 'white_terracotta')
    for x, y, z in ((6, 5, 45), (6, 5, 46), (7, 5, 44), (8, 5, 44), (6, 4, 45), (7, 5, 50), (8, 5, 50), (9, 5, 50), (10, 5, 50), (10, 4, 50)):
        k.set(x, y, z, 'air')
    cup(k, 14, 2, 50, 3, 'north', 'white_terracotta')
    k.air(11, 4, 46, 17, 6, 53)
    for x, z in ((12, 45), (5, 43), (12, 48), (17, 47), (10, 43), (15, 45)):
        k.soft(x, 1, z, 'smooth_sandstone_slab[type=bottom]')
    k.set(8, 2, 47, 'hay_block[axis=x]').set(8, 2, 46, 'white_candle[candles=1,lit=false]')

    # The twelfth is on the wheel. They got as far as the nose.
    wx, wz = 47, 45
    k.disc(wx, 1, wz, 5, 'smooth_stone', inner=4).disc(wx, 1, wz, 3.4, 'stripped_spruce_wood').disc(wx, 2, wz, 4.4, 'smooth_stone_slab[type=bottom]')
    k.disc(wx, 2, wz, 3.6, 'polished_andesite')
    head(k, wx, 3, wz, 'south', WET, '', upto=4)
    for x, z in ((wx - 2, wz - 2), (wx - 1, wz - 2), (wx + 2, wz - 1), (wx - 3, wz), (wx, wz - 3), (wx + 1, wz - 1)):
        k.soft(x, 7, z, 'clay')
    k.set(wx + 2, 7, wz - 2, 'andesite_slab[type=bottom]').set(wx - 2, 7, wz, 'andesite_slab[type=bottom]')
    k.set(wx, 1, wz + 7, 'spruce_stairs[facing=south]').fill(wx + 4, 1, wz + 5, wx + 6, 1, wz + 5, 'spruce_slab[type=top]').set(wx + 4, 2, wz + 5, 'flower_pot').set(wx + 5, 2, wz + 5, 'white_candle[candles=3,lit=true]').set(wx + 6, 2, wz + 5, 'decorated_pot')
    k.set(wx - 3, 1, wz + 6, 'water_cauldron[level=3]').lamp(wx + 6, 1, wz - 4, 6, arm='west', foot='mud_brick_wall').lamp(wx - 7, 1, wz + 3, 5, arm='east', foot='mud_brick_wall')
    k.note(wx - 2, 1, wz + 7, 'On the Wheel', 'Left off at the nose. It is nobody we know.\n\nWhoever comes next, stand by the wheel a while so it can get the eyes right.', facing='south')
    # Where the clay was trodden, with the sweep they walked round.
    px, pz = 12, 39
    k.path([(px + 4 * math.cos(i * 0.5), pz + 3.4 * math.sin(i * 0.5)) for i in range(14)], 2, 'packed_mud')
    k.drum(px, 1, 3, pz, 1.6, 'spruce_planks', inside='mud').drum(px, 2, 2, pz, 1.6, 'stripped_dark_oak_wood', inside=None).fill(px, 1, pz, px, 6, pz, 'stripped_dark_oak_log[axis=y]')
    k.fill(px - 5, 6, pz, px + 2, 6, pz, 'stripped_dark_oak_log[axis=x]').set(px - 5, 5, pz, 'spruce_fence').set(px - 5, 4, pz, 'iron_chain[axis=y]')
    for i, stuff in enumerate(('clay', 'mud', {'clay': 1, 'light_gray_terracotta': 1})):
        x = 34 + i * 4
        k.ring(x, 1, 47, x + 4, 2, 51, 'mud_bricks').fill(x + 1, 1, 48, x + 3, 1 + i % 2, 50, stuff)
    k.set(35, 2, 48, 'clay').set(36, 3, 51, 'mud_brick_slab[type=bottom]')
    # Trestles of small ware put out in the sun, and what they were carried on.
    for z in (43, 46):
        k.fill(24, 1, z + 5, 29, 1, z + 5, 'air')
    for x0, z in ((20, 47), (20, 50)):
        k.fill(x0, 1, z, x0 + 6, 1, z, 'spruce_slab[type=top]').set(x0, 1, z, 'spruce_fence').set(x0 + 6, 1, z, 'spruce_fence')
        for i in range(7):
            part = small[(i * 3 + z) % len(small)]
            k.set(x0 + i, 2, z, part[0])
            if len(part) > 1 and i % 2:
                k.set(x0 + i, 3, z, part[1])
    cart(k, 35, 1, 41, 'west', 'spruce', ('decorated_pot', 'packed_mud'))
    k.note(28, 1, 38, 'Chalked on the Rack', 'Turn the pots a quarter every morning so they dry even.\n\nDo not turn the ones on the end rack. They turn on their own.',
           'Counted 212 pots. Counted 215 this morning.\n\nThe new ones have our faces.', 'Dropped one bringing it in. It was hollow. I do not know what I expected.', facing='south')
    k.note(30, 1, 1, 'Painted on the Outside', 'There is a row of people painted round the foot of it. Eleven of them, walking.\n\nThe glaze over them is older than anything we can put a date to. We got here on Tuesday.', facing='north')
    k.loot(56, 21, 33, 'west').loot(30, 1, 22, 'south', kind='barrel')

    # A ladder at the end of the pots goes out through the roof, to where you can see over everything.
    lx, lz = 9, 33
    top = roof(lx, lz, 22)
    k.fill(lx, 21, lz + 1, lx, top + 2, lz + 1, POST).ladder(lx, lz, 21, top + 2, 'north', POST)
    for y in range(top, top + 5):
        k.air(lx, max(y, top + 3), lz, lx, top + 5, lz)
    k.set(lx, 21, lz + 1, POST)

    def crown(x, z):
        return next((y for y in range(46, 20, -1) if not k.empty(x, y, z) and k.get(x, y, z) in ('calcite', 'cobalt_glaze', 'gold_block')), None)
    trail = [(lx, lz - 1), (12, 36), (17, 39), (21, 43)]
    for (xa, za), (xb, zb) in zip(trail, trail[1:]):
        for i in range(21):
            x, z = round(xa + (xb - xa) * i / 20), round(za + (zb - za) * i / 20)
            for dx, dz in ((0, 0), (1, 0), (0, 1)):
                h = crown(x + dx, z + dz)
                if h and k.empty(x + dx, h + 1, z + dz):
                    k.set(x + dx, h + 1, z + dz, 'spruce_slab[type=bottom]')
    return finish(k)


# the mill in the teapot that never stopped pouring

HEAVY = 'stripped_dark_oak_wood'


def glaze_mill(c):
    k = Potter(c.build('kilnworld_glaze_mill', (69, 50, 54), 'a teapot as big as a house stands on its warmer, hauled over by the handle with a treadwheel. What it was pouring set on the way down. The party ground '
                       'their glaze between the feet of the warmer and rowed out on what is still in the pot to stir it'))
    PX, PY, PZ, RH, RV = 29, 24, 23, 12.6, 10.6
    LEVEL, LEAN = 22, math.radians(28)
    cos, sin = math.cos(LEAN), math.sin(LEAN)

    def local(x, y):
        """Along the pot towards its spout and up from the middle of it, as it stood before it was tipped."""
        return (x - PX) * cos - (y - PY) * sin, (x - PX) * sin + (y - PY) * cos

    def world(u, v):
        return PX + u * cos + v * sin, PY - u * sin + v * cos
    spout = ((9, -3.8, 15.5, -2.6, 3.9, 3.3), (15.5, -2.6, 19.6, 4.2, 3.3, 2.7), (19.6, 4.2, 24.4, 11.6, 2.7, 2.2))
    grip = ((-10.4, 6.4, -16.6, 8.4, 1.8, 1.7), (-16.6, 8.4, -21, 3, 1.7, 1.7), (-21, 3, -18.8, -5, 1.7, 1.6), (-18.8, -5, -10.6, -7.6, 1.6, 1.9))

    def limb(u, v, w, chain, thin=0.0):
        d = 99.0
        for a, b, e, f, r, q in chain:
            d = melt(d, capsule((u, v, w), (a, b, 0), (e, f, 0), r - thin, q - thin), 0.8)
        return d

    def paint(u, v, w):
        """What is painted on the pot: white petals round the shoulder, a flower by the spout and the handle and a white round with hills and a sun in it on both of its faces."""
        a = math.degrees(math.atan2(w, u))
        if w > 0 and abs(a - 47 - 7 * math.sin(v * 0.55) - 3 * math.sin(v * 1.7)) < 3.2 and v < 9:
            return 'gold_block'
        if v > 7:
            return 'calcite' if abs(a % 45 - 22.5) / 22.5 < 0.95 - (v - 7) / 3.8 else 'cc:cobalt_glaze'
        if 5.4 < v < 6.7 or -7.6 < v < -6.3:
            return 'calcite'
        e = math.hypot(u / 8.4, (v + 0.4) / 5.2)
        if e < 1:
            hills = v < -2.0 + 1.9 * math.cos((u + 3) * 0.55) or v < -3 + 2.2 * math.cos((u - 4) * 0.6)
            return 'lapis_block' if hills or math.hypot(u - 3, v - 2) < 1.5 else 'calcite'
        for ca in (38, 142):
            q = math.hypot((abs(a) - ca) * math.pi / 180 * RH, v + 0.4)
            if 0.9 < q < 2.4:
                return 'calcite'
        return 'cc:cobalt_glaze'
    pot = {}
    for x in range(8, 60):
        for y in range(8, 46):
            for z in range(PZ - 14, PZ + 15):
                (u, v), w = local(x, y), z - PZ
                r = math.hypot(u, w)
                body = (math.sqrt((u / RH) ** 2 + (v / RV) ** 2 + (w / RH) ** 2) - 1) * 11.6
                nose, hand = limb(u, v, w, spout), limb(u, v, w, grip)
                if u > 15 and (u - 24.4) * 0.5 + (v - 11.6) * 0.86 > 0.4:
                    continue
                if 8.6 < v < 11.8 and 5.6 < r < 7.4:
                    pot[x, y, z] = 'lip'
                elif body < -1.7 or limb(u, v, w, spout, 1.3) < 0 and u > 10 or r < 5.6 and 6 < v < 11.8:
                    pot[x, y, z] = 'in'
                elif -13 < v < -8 and 5.2 < r < 7.0 + 0.25 * max(0, -v - 9):
                    pot[x, y, z] = 'foot'
                elif min(body, nose, hand) <= 0:
                    pot[x, y, z] = 'body' if body <= min(nose, hand) + 0.4 else 'nose' if nose < hand else 'grip'
    for (x, y, z), part in pot.items():
        (u, v), w = local(x, y), z - PZ
        out = any((x + d, y + e, z + f) not in pot for d, e, f in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
        if part == 'in':
            if y <= LEVEL:
                k.set(x, y, z, 'cc:celadon_glaze')
        elif part == 'lip':
            k.set(x, y, z, 'calcite' if v > 10.4 else 'cc:cobalt_glaze')
        elif part == 'foot':
            k.set(x, y, z, 'cc:bisque' if v < -10.8 else 'calcite')
        elif not out:
            k.set(x, y, z, 'cc:celadon_glaze' if LEVEL < y < LEVEL + 2.2 + math.sin(x * 0.9 + z * 0.7) else 'calcite')
        elif part == 'nose':
            k.set(x, y, z, 'calcite' if (u * 0.75 + v) % 6 < 2.4 or u + v > 33.4 else 'cc:cobalt_glaze')
        elif part == 'grip':
            k.set(x, y, z, 'calcite' if math.degrees(math.atan2(v - 1, u + 14)) % 45 < 15 else 'cc:cobalt_glaze')
        else:
            k.set(x, y, z, paint(u, v, w))

    # The warmer it stands on, with eight mouths for the fire. The heel is off it and stands on props.
    WX = PX - 1
    for x in range(WX - 13, WX + 14):
        for z in range(PZ - 13, PZ + 14):
            r, a = math.hypot(x - WX, z - PZ), math.degrees(math.atan2(z - PZ, x - WX))
            s = abs((a + 22.5) % 45 - 22.5) * math.pi / 180 * r
            for y in range(1, 12):
                if y in (10, 11) and 7.8 < r <= 11.6 or 8.2 < r <= 10.7 and not (s < 2.5 and y < 6 or s < 1.5 and y < 7) or 10.7 < r <= 11.6 and (y < 3 and s > 3 or s > 4 and y < 9):
                    if k.empty(x, y, z):
                        k.set(x, y, z, 'terracotta' if y in (3, 8) else 'cc:oven_brick' if y == 11 or 1.5 <= s < 3.4 and 5 < y < 8 else BRICK)
    for i in range(20):
        a = math.tau * i / 20
        x, z = round(WX + 9.6 * math.cos(a)), round(PZ + 9.6 * math.sin(a))
        top = next((y for y in range(12, 24) if not k.empty(x, y, z)), None)
        if top and top > 12:
            k.fill(x, 12, z, x, top - 1, z, HEAVY if i % 2 else POST)
    k.ground(DUST, edge=4)
    mud = {'packed_mud': 4, 'mud_bricks': 1}
    k.path([(36, 53), (34, 44), (WX, 32), (WX, PZ)], 4, mud).path([(34, 44), (22, 44)], 3, mud).path([(36, 47), (46, 40), (50, 24), (46, 6)], 3, mud).path([(WX, PZ), (8, PZ), (8, 34), (20, 44)], 3, mud)

    # What it pours: a rope of glaze that set in the air, and the bowl it was meant for.
    BX, BZ = 59, PZ
    stream = [p for _, p in bezier((55.4, 22.6, PZ), (58.4, 23.4, PZ), (59.4, 18, PZ), (BX + .4, 8, BZ), 60)]
    for i, (x, y, z) in enumerate(stream):
        r = 1.7 - 0.55 * i / len(stream)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                for dz in range(-2, 3):
                    if math.sqrt(dx * dx + dy * dy * 0.6 + dz * dz) <= r and round(y) + dy > 7:
                        k.soft(round(x) + dx, round(y) + dy, round(z) + dz, 'cc:cobalt_glaze' if (math.atan2(dz, dx) + y * 0.35) % TAU < 1.1 else 'cc:celadon_glaze')
    for y, r in ((8, 3.4), (9, 2.6), (10, 2.0)):
        k.disc(BX, y, BZ, r, 'cc:celadon_glaze' if y != 9 else {'cc:celadon_glaze': 2, 'cc:cobalt_glaze': 1})
    for x, z, n in ((57, PZ + 2, 3), (55, PZ + 2, 2), (56, PZ - 2, 4), (54, PZ - 2, 2)):
        y = next((y for y in range(16, 26) if not k.empty(x, y, z)), None)
        if y:
            k.fill(x, y - n, z, x, y - 1, z, 'cc:celadon_glaze').set(x, y - n - 1, z, 'pointed_dripstone[thickness=tip,vertical_direction=down]' if n > 2 else 'cc:celadon_glaze')
    for x in range(BX - 10, 69):
        for z in range(BZ - 10, BZ + 11):
            r, a = math.hypot(x - BX, z - BZ), math.degrees(math.atan2(z - BZ, x - BX))
            for y in range(0, 10):
                edge = 4.6 if y < 2 else 4.4 + 4.7 * ((y - 1) / 8) ** 0.55
                chip = 62 < a < 104 and y > 8 - abs(a - 83) * 0.06
                if r <= edge - 1.35 and y > 1:
                    if y <= 7:
                        k.set(x, y, z, 'cc:celadon_glaze')
                elif r <= edge and not chip:
                    leaf = abs(a % 40 - 20) / 20
                    t = (y - 3) / 5
                    k.set(x, y, z, 'cc:bisque' if y == 0 else 'cc:cobalt_glaze' if y in (2, 9) or 0 <= t <= 1 and abs(leaf - (1 - t) * 0.85) < 0.24 else 'calcite')
                elif r <= edge and y == 7:
                    k.set(x, y, z, 'cc:celadon_glaze')
    # It has run over the lip at the low side, down the front and on into three tanks to settle: the green goes on and the blue stays behind.
    for z in range(BZ + 6, BZ + 13):
        for x in range(BX - 1, BX + 3):
            y = next((y for y in range(9, 0, -1) if not k.empty(x, y, z)), 0)
            if z < BZ + 11:
                k.set(x, max(1, min(8, y + 1)) if y < 7 else 8, z, 'cc:celadon_glaze')
            top = 8 - (z - BZ - 7) * 1.5
            for h in range(1, max(2, round(top)) + 1):
                k.soft(x, h, z, 'cc:celadon_glaze' if (x + h) % 5 else 'cc:cobalt_glaze')
    for i, (z0, z1, h, stuff) in enumerate(((36, 41, 3, 'cc:celadon_glaze'), (42, 46, 2, {'cc:celadon_glaze': 1, 'cc:cobalt_glaze': 2}), (47, 51, 1, 'cc:cobalt_glaze'))):
        k.fill(54 + i, 1, z0, 65 - i, h, z1, {'mud_bricks': 3, 'packed_mud': 2}).fill(55 + i, h, z0 + 1, 64 - i, h, z1 - 1, stuff)
        k.ring(54 + i, h + 1, z0, 65 - i, h + 1, z1, 'mud_brick_slab[type=bottom]')
        k.fill(59, h, z1, 61, h, z1, stuff).air(59, h + 1, z0, 61, h + 1, z1)
    for x, z, y in ((57, 38, 4), (63, 44, 3)):
        k.line((x, y, z), (x - 2, y + 4, z + 1), 'spruce_fence')
    k.set(53, 1, 38, 'cauldron').set(53, 1, 40, 'cauldron').set(52, 1, 39, 'spruce_fence').set(66, 1, 45, 'water_cauldron[level=3]').set(56, 1, 52, 'spruce_slab[type=top]').set(57, 1, 52, 'spruce_slab[type=top]').set(56, 2, 52, 'flower_pot').set(57, 2, 52, 'decorated_pot')

    # The hoist at the back: two pairs of legs with a treadwheel between their feet, and a chain to the handle.
    for x in (1, 7):
        for side in (-1, 1):
            for t in range(120):
                y = 1 + 44 * t / 119
                z = PZ + side * (12.5 - 11.2 * t / 119)
                k.set(x, y, z, HEAVY).set(x, y, z + side, HEAVY)
        for y in (18, 29, 38):
            w = int(12.5 - 11.2 * (y - 1) / 44)
            k.fill(x, y, PZ - w, x, y, PZ + w, 'stripped_dark_oak_log[axis=z]')
    for y in (18, 29, 38, 44):
        w = int(12.5 - 11.2 * (y - 1) / 44)
        for z in (PZ - w, PZ + w):
            k.fill(1, y, z, 7, y, z, 'stripped_dark_oak_log[axis=x]')
    for z in (PZ - 1, PZ + 1):
        k.fill(0, 45, z, 21, 45, z, 'stripped_dark_oak_log[axis=x]').line((7, 38, z), (15, 44, z), HEAVY)
    k.fill(1, 46, PZ - 2, 1, 46, PZ + 2, 'stripped_dark_oak_log[axis=z]').fill(7, 46, PZ - 2, 7, 46, PZ + 2, 'stripped_dark_oak_log[axis=z]')
    top = next(y for y in range(43, 30, -1) if not k.empty(18, y, PZ))
    k.wheel(18, 45, PZ, 2, 'z', 'iron_block', 'iron_bars', hub='polished_blackstone').fill(18, top + 1, PZ, 18, 42, PZ, 'iron_chain[axis=y]')
    for y in range(top - 5, top + 1):
        for z in range(PZ - 3, PZ + 4):
            if not k.empty(18, y, z):
                k.set(18, y, z, 'iron_block')
    k.fill(8, 11, PZ, 8, 45, PZ, 'iron_chain[axis=y]').fill(8, 46, PZ, 16, 46, PZ, 'iron_chain[axis=x]').set(8, 46, PZ, 'iron_block')
    # The wheel they walked in, and its axle in to the stones.
    for x in range(2, 7):
        for i in range(160):
            a = TAU * i / 160
            k.set(x, 9 + 8 * math.sin(a), PZ + 8 * math.cos(a), HEAVY if x in (2, 6) else 'spruce_planks')
        if x in (2, 6):
            for i in range(8):
                a = TAU * i / 8 + 0.2
                k.line((x, 9 + 1.5 * math.sin(a), PZ + 1.5 * math.cos(a)), (x, 9 + 7.4 * math.sin(a), PZ + 7.4 * math.cos(a)), 'stripped_spruce_wood')
        k.fill(x, 8, PZ - 1, x, 10, PZ + 1, HEAVY)
    k.fill(0, 9, PZ, WX, 9, PZ, 'stripped_dark_oak_log[axis=x]')
    for x in (8, 9, 10):
        k.ring(x, 8, PZ - 1, x, 10, PZ + 1, 'iron_chain[axis=z]').set(x, 9, PZ, 'stripped_dark_oak_log[axis=x]')
    k.fill(13, 1, PZ, 13, 8, PZ, POST).fill(13, 10, PZ, 13, 10, PZ, 'iron_block')

    # A landing in the hoist and a gangway past the handle to a hole in the side of the pot.
    k.fill(1, 29, 18, 8, 29, 30, DECK).set(8, 29, PZ, 'iron_chain[axis=y]').ring(1, 30, 18, 8, 30, 30, 'spruce_fence').air(8, 30, 27, 8, 30, 29)
    k.fill(9, 29, 26, 19, 29, 30, DECK).fill(9, 30, 26, 18, 30, 26, 'spruce_fence').fill(9, 30, 30, 18, 30, 30, 'spruce_fence')
    for x in (13, 17):
        for z in (26, 30):
            k.fill(x, 0 if x == 13 else 12, z, x, 28, z, POST).soft(x, 31, z, 'lantern')
        k.fill(x, 28, 26, x, 28, 30, 'stripped_spruce_log[axis=z]')
    k.line((13, 14, 26), (13, 27, 30), 'stripped_spruce_wood').line((13, 1, 30), (13, 13, 26), 'stripped_spruce_wood').breach(20, 31.4, 28, 2.7)
    k.fill(17, 29, 26, 23, 29, 30, DECK).air(17, 30, 27, 21, 32, 29)
    k.flight(30, 23, 29, 'west', 7, 3, 'spruce_stairs', rail='spruce_fence')
    for x, z in ((23, 30), (23, 26)):
        k.fill(x, 23, z, x, 28, z, POST)
    k.fill(8, 1, 31, 8, 31, 31, POST).ladder(8, 30, 1, 29, 'north', POST).set(8, 30, 30, 'air').set(8, 30, 29, 'air')
    k.fill(5, 17, 27, 9, 17, 32, DECK).set(8, 17, 30, 'ladder[facing=north]')

    # In the pot. The glaze is hard enough to stand on. The raft set into it where it lay, and there are two paddles where they left one.
    k.fill(31, 22, 16, 35, 22, 19, 'barrel[facing=south]').fill(30, 23, 16, 36, 23, 19, DECK).fill(30, 24, 16, 30, 25, 16, 'spruce_fence').set(30, 26, 16, 'lantern')
    k.set(36, 24, 16, 'barrel[facing=up]').set(36, 25, 16, 'white_candle[candles=3,lit=true]').set(35, 24, 19, 'white_carpet').set(32, 24, 16, 'cauldron')
    k.fill(29, 23, 16, 29, 23, 19, 'spruce_slab[type=bottom]')
    k.fill(33, 23, PZ, 33, 37, PZ, POST).fill(30, 36, PZ - 2, 35, 36, PZ + 2, DECK).ladder(34, PZ, 23, 36, 'east', POST).set(33, 38, PZ, 'lantern')
    k.ring(30, 37, PZ - 2, 35, 37, PZ + 2, 'spruce_fence').air(30, 37, PZ - 1, 30, 37, PZ + 1)
    for x, blade, way in ((25, 'spruce_planks', 1), (22, 'cc:celadon_glaze', -1)):
        if way > 0:
            k.fill(x, 23, 17, x, 30, 17, 'spruce_fence').fill(x - 1, 30, 17, x + 1, 30, 17, 'spruce_fence').fill(x - 1, 21, 17, x + 1, 22, 17, blade)
        else:
            k.fill(x, 23, 17, x, 27, 17, blade).fill(x - 1, 27, 17, x + 1, 30, 17, blade)
    for x, z in ((26, 31), (39, 26), (22, 23)):
        k.set(x, 23, z, 'white_candle[candles=2,lit=true]')
    k.breach(29, 24.6, 11, 2.5).air(28, 23, 9, 30, 25, 12)
    k.loot(34, 24, 16, 'south').note(32, 24, 18, 'Stirring', 'We row out every hour and turn it so the skin does not set. One of us stirs and one holds the lamp.\n\nLeft the paddle in it for the night.',
                                     'There were two paddles this morning.\n\nOurs has the handle up. The other one has the handle down.', 'Whoever is on the other end of it keeps better time than we do.', facing='south')

    # The way up to it from the yard behind, in two flights, and a gallery along the pot.
    k.flight(43, 1, 3, 'west', 11, 2, 'spruce_stairs', rail='spruce_fence').fill(29, 11, 2, 32, 11, 6, DECK).flight(33, 12, 5, 'east', 11, 2, 'spruce_stairs', rail='spruce_fence')
    k.fill(44, 22, 5, 47, 22, 9, DECK).fill(20, 22, 7, 43, 22, 9, DECK)
    for x in range(19, 49):
        k.soft(x, 23, 10, 'spruce_fence' if k.empty(x, 22, 10) and x < 44 else 'air').soft(x, 23, 4, 'spruce_fence' if x > 43 else 'air')
    k.fill(48, 23, 4, 48, 23, 10, 'spruce_fence').fill(44, 23, 10, 48, 23, 10, 'spruce_fence').fill(19, 23, 7, 19, 23, 10, 'spruce_fence').fill(20, 23, 6, 32, 23, 6, 'spruce_fence').fill(28, 12, 2, 28, 12, 7, 'spruce_fence').fill(28, 12, 7, 32, 12, 7, 'spruce_fence')
    for x in range(20, 44):
        k.soft(x, 22, 10, 'stripped_spruce_log[axis=x]')
    for x, z in ((29, 2), (29, 6), (32, 2), (44, 5), (47, 5), (47, 9), (44, 9), (38, 9), (32, 9), (26, 9), (20, 9), (26, 7), (20, 7), (38, 4)):
        y = next((y for y in range(21, 0, -1) if not k.empty(x, y, z)), 0)
        k.fill(x, y + 1, z, x, 21 if k.empty(x, 11, z) or z > 6 else 10, z, POST) if y < 21 else None
    for x in (20, 26, 32, 38):
        k.line((x, 14, 9), (x + 5, 21, 9), 'stripped_spruce_wood')

    # The stones, on the hearth of the warmer where it is dry: two runners on one arm in a round trough.
    k.disc(WX, 0, PZ, 8.4, {'polished_andesite': 3, 'andesite': 1}).disc(WX, 0, PZ, 5.6, 'smooth_stone').disc(WX, 1, PZ, 6.3, 'smooth_stone_slab[type=bottom]', inner=5.6)
    for x in range(WX - 5, WX + 6):
        for z in range(PZ - 5, PZ + 6):
            if 2 < math.hypot(x - WX, z - PZ) <= 5 and (x * 5 + z * 3) % 7 < 5:
                k.soft(x, 1, z, 'cyan_carpet' if z < PZ + 1 else 'blue_carpet')
    for x in (WX - 4, WX - 3, WX + 3, WX + 4):
        for dy in range(-3, 4):
            for dz in range(-3, 4):
                if math.hypot(dy, dz) < 2.7:
                    k.set(x, 3 + dy, PZ + dz, 'smooth_stone' if math.hypot(dy, dz) > 1.3 or abs(x - WX) == 3 else 'polished_andesite')
    k.fill(WX - 6, 3, PZ, WX + 6, 3, PZ, 'stripped_dark_oak_log[axis=x]').fill(WX, 1, PZ, WX, 9, PZ, 'stripped_dark_oak_log[axis=y]').disc(WX, 6, PZ, 2.4, 'spruce_planks')
    for i in range(8):
        k.set(WX + 3 * math.cos(i * TAU / 8), 6, PZ + 3 * math.sin(i * TAU / 8), 'stripped_spruce_wood')
    k.disc(WX, 8, PZ, 1, 'iron_block').set(WX, 9, PZ, 'stripped_dark_oak_log[axis=x]')
    for i in range(8):
        a = TAU * i / 8
        k.soft(WX + 9.4 * math.cos(a), 6, PZ + 9.4 * math.sin(a), 'lantern[hanging=true]')
    for i, stuff in enumerate(({'blue_wool': 2, 'lapis_block': 1}, {'calcite': 2, 'diorite': 1}, {'gray_concrete_powder': 2, 'light_gray_concrete_powder': 1}, {'cc:bisque': 2, 'terracotta': 1})):
        a = math.radians(22.5 + 45 * (2 * i + (i > 1)))
        x, z = WX + 7 * math.cos(a), PZ + 7 * math.sin(a)
        k.disc(x, 1, z, 1.2, stuff).set(x, 2, z, stuff)
    k.loot(WX + 5, 1, PZ - 5, 'south', kind='barrel').set(WX - 6, 1, PZ + 4, 'cauldron').set(WX + 6, 1, PZ + 4, 'composter')

    # The lid came off when it went over. They put it up on posts and lived under it.
    LX, LZ = 17, 43
    k.disc(LX, 0, LZ, 7.2, DECK)
    for x in range(LX - 7, LX + 8):
        for z in range(LZ - 7, LZ + 8):
            r, a = math.hypot(x - LX, z - LZ), math.degrees(math.atan2(z - LZ, x - LX))
            if 5.5 < r <= 6.5:
                k.set(x, 6, z, 'spruce_planks')
                if abs(a) > 48 and not 72 < a < 108:
                    k.fill(x, 1, z, x, 3, z, {'mud_bricks': 3, 'packed_mud': 2}).set(x, 4, z, 'mud_brick_slab[type=bottom]')
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        k.fill(LX + 6 * math.cos(a), 1, LZ + 6 * math.sin(a), LX + 6 * math.cos(a), 6, LZ + 6 * math.sin(a), POST)
    for y, r in ((7, 8.2), (8, 7.8), (9, 7.0), (10, 5.8), (11, 4.2), (12, 2.4)):
        for x in range(LX - 9, LX + 10):
            for z in range(LZ - 9, LZ + 10):
                q, a = math.hypot(x - LX, z - LZ), math.degrees(math.atan2(z - LZ, x - LX))
                if (6.6 if y == 7 else {8: 5.9, 9: 4.6, 10: 3, 11: 1.3, 12: 0}[y]) <= q <= r:
                    k.set(x, y, z, 'gold_block' if abs(a + 100 - 5 * math.sin(q * 1.7)) < 6 and q > 1 else 'calcite' if y == 7 or abs(a % 45 - 22.5) / 22.5 < 0.95 - (8 - q) / 6 else 'cc:cobalt_glaze')
    k.disc(LX, 13, LZ, 1, 'calcite').disc(LX, 14, LZ, 1.6, 'cc:cobalt_glaze').disc(LX, 15, LZ, 1.6, 'cc:cobalt_glaze').disc(LX, 16, LZ, 1, 'calcite').set(LX, 17, LZ, 'gold_block')
    k.fill(LX, 9, LZ, LX, 11, LZ, 'iron_chain[axis=y]').set(LX, 8, LZ, 'lantern[hanging=true]').rug(LX - 2, LZ - 2, LX + 2, LZ + 2, 1, 'light_blue', 'blue')
    k.desk(LX - 5, 1, LZ, 'east', 3, 'spruce').note(LX - 3, 1, LZ, 'Glaze Book', 'Celadon:\nash of the hut, ten parts.\nfeldspar, eight.\na little iron.\nstarve the kiln of air.',
                                                'Cobalt:\nas above, and blue.\n\nWe ran out of ash on the ninth. Used the hut.\nWe ran out of hut.', 'Do not stir the vat after dark. It stirs back.',
                                                'We tipped it to see if there was any left in it.\n\nIt has been pouring since before we came. It had only stopped to look at us.', facing='east')
    k.bed(LX - 2, 1, LZ - 4, 'north', 'white').bed(LX, 1, LZ - 4, 'north', 'light_blue').bed(LX + 2, 1, LZ - 4, 'north', 'white').set(LX + 1, 1, LZ - 5, 'barrel[facing=up]').set(LX + 1, 2, LZ - 5, 'white_candle[candles=2,lit=true]')
    k.stove(LX - 3, 1, LZ + 4, 'north', pipe=4).crates(LX + 2, 1, LZ + 3, 4)
    k.set(LX + 7, 1, LZ - 4, 'mud_brick_wall').set(LX + 7, 2, LZ - 4, 'lantern').set(LX + 7, 1, LZ + 4, 'mud_brick_wall').set(LX + 7, 2, LZ + 4, 'lantern')

    # Every glaze they tried, fired as a tile and hung on a board, with a gap for the one they never got.
    tiles = ('white_terracotta', 'light_gray_terracotta', 'cc:celadon_glaze', 'green_terracotta', 'cyan_terracotta', 'light_blue_terracotta', 'blue_terracotta', 'waxed_oxidized_copper', 'cc:celadon_glaze', 'prismarine', 'dark_prismarine',
             'cc:cobalt_glaze', 'lapis_block', 'blue_concrete', 'calcite', 'cc:bisque', 'orange_terracotta', 'red_terracotta', 'cc:cobalt_glaze', 'black_terracotta')
    k.fill(40, 1, 50, 40, 6, 50, POST).fill(48, 1, 50, 48, 6, 50, POST).fill(39, 6, 50, 49, 6, 50, 'stripped_spruce_log[axis=x]').fill(41, 1, 50, 47, 1, 50, 'stripped_spruce_log[axis=x]')
    for i in range(21):
        k.set(41 + i % 7, 5 - i // 7, 50, 'spruce_trapdoor[facing=south,half=bottom,open=true]' if i == 17 else tiles[i - (i > 17)])
    for x in range(39, 50):
        k.set(x, 7, 50, 'spruce_slab[type=bottom]')

    # The hut. There is the door, the stove and the ash.
    for x in range(52, 66):
        for z in range(1, 12):
            e = math.hypot((x - 58.5) / 7, (z - 6) / 5.2) + 0.12 * math.sin(x * 1.3 + z * 0.8)
            if e < 1:
                k.set(x, 0, z, {'gray_concrete_powder': 5, 'light_gray_concrete_powder': 2, 'coal_block': 1} if e < 0.8 else {'light_gray_concrete_powder': 2, 'cc:bisque': 3})
    for x, z in ((54, 2), (56, 2), (57, 2), (63, 4), (63, 8), (62, 10), (60, 10), (56, 10), (54, 10)):
        k.soft(x, 1, z, 'mud_brick_slab[type=bottom]')
    k.fill(54, 1, 5, 54, 3, 5, 'stripped_oak_log[axis=y]').fill(54, 1, 7, 54, 3, 7, 'stripped_oak_log[axis=y]').fill(54, 4, 4, 54, 4, 8, 'stripped_oak_log[axis=z]').door(54, 1, 6, 'west', 'oak_door')
    k.set(53, 1, 6, 'light_blue_carpet').set(53, 3, 5, 'wall_torch[facing=west]').set(63, 1, 10, 'stripped_dark_oak_log[axis=y]').set(63, 2, 10, 'dark_oak_fence')
    k.fill(60, 1, 2, 62, 3, 3, {'mud_bricks': 2, 'bricks': 1}).fill(61, 4, 2, 61, 9, 2, {'mud_bricks': 2, 'bricks': 1}).set(61, 10, 2, 'mud_brick_wall').set(61, 1, 3, 'campfire[lit=true]').set(61, 2, 3, 'air').set(60, 4, 3, 'mud_brick_slab[type=bottom]').set(60, 4, 2, 'decorated_pot')
    k.set(58, 1, 5, 'composter').set(59, 1, 8, 'barrel[facing=up]').set(60, 1, 8, 'barrel[facing=up]').set(59, 2, 8, 'light_gray_carpet').disc(61, 1, 6, 1.2, 'gray_concrete_powder').set(61, 2, 6, 'light_gray_concrete_powder')
    k.note(52, 1, 7, 'Pinned to the Door', 'Please knock.\n\nDo not take the door for ash. It is all the hut there is and a person has to have somewhere to come home to.', facing='west')
    # A jetty to skim the bowl from.
    k.flight(50, 1, 12, 'east', 8, 2, 'spruce_stairs', rail='spruce_fence').fill(58, 8, 11, 61, 8, 14, DECK).fill(58, 9, 11, 61, 9, 11, 'spruce_fence').fill(61, 9, 11, 61, 9, 14, 'spruce_fence')
    for x, z in ((58, 11), (61, 11), (61, 13)):
        k.fill(x, 1, z, x, 7, z, POST)
    k.line((60, 9, 13), (60, 13, 10), 'spruce_fence').set(60, 9, 14, 'spruce_trapdoor[facing=north,half=bottom,open=false]').set(61, 10, 11, 'lantern')
    for x, z, h in ((38, 48, 5), (47, 33, 5), (45, 12, 5), (25, 50, 5)):
        k.lamp(x, 1, z, h, arm='west' if x > 40 else 'east', foot='mud_brick_wall')
    cart(k, 39, 1, 37, 'west', 'spruce', ('cc:bisque', 'terracotta', 'cc:cobalt_glaze'))
    k.crates(9, 1, 7, 6).crates(14, 1, 10, 5).scatter(0, 0, 68, 53, 0, {'dead_bush': 3, 'decorated_pot': 1, 'terracotta': 1}, 0.01, on=('bisque', 'white_terracotta', 'packed_mud'))
    return finish(k)


# the oven it was all fired in

def bottle_kiln(c):
    k = Potter(c.build('kilnworld_bottle_kiln', (101, 100, 101), 'the bottle oven everything was fired in, tall as a hill, with a stair wound round it to the top of its neck. The one pot that came out wrong left through '
                       'the wall and the hole still has its outline. It went once round the yard and came home by the door'), grain=(17, 9))
    X = Z = 50
    LOW, HIGH, MOUTH, TOP = 9, 62, 78, 83
    rng = k.rng

    def girth(y):
        """The outer radius of the bottle at a height, in courses two high."""
        if y <= LOW:
            return 33.0
        y -= (y - LOW - 1) % 2
        if y <= HIGH:
            return 10.4 + 22.6 * (0.5 + 0.5 * math.cos(math.pi * ((y - LOW) / (HIGH - LOW)) ** 0.93))
        return 10.4 - 0.9 * (y - HIGH) / (MOUTH - HIGH) if y <= MOUTH else 9.5 + 2.8 * ((y - MOUTH) / (TOP - MOUTH)) ** 0.7

    def turn(a, b):
        """How far apart two bearings are, in degrees with a sign."""
        return (a - b + 180) % 360 - 180

    def slip(s, y):
        """The outline of what went out through the wall, s blocks along it from the middle: a fat pot sagging to one side on two feet, with its neck gone over."""
        body = math.hypot((s - 0.8) / (7.6 + 0.12 * (12 - y)), (y - 8.4) / 6.6) < 1 or math.hypot((s - 5.4) / 5.2, (y - 6.2) / 4.4) < 1
        neck = min(math.hypot(s - a, y - b) for a, b in ((-0.5, 14), (0, 15.5), (0.8, 17), (2, 18.2), (3.6, 18.9), (5.4, 18.8))) < 2.3
        lip = abs(s - 8 - (y - 18) * 0.2) < 1.5 and abs(y - 17.6) < 3.7
        feet = y < 4 and (-6.6 < s < -1.4 or 2.6 < s < 7.8)
        return body or neck or lip or feet
    GAP, DOOR, WAY = 157, 90, -90
    brick = {'bricks': 5, 'mud_bricks': 2, 'cc:oven_brick': 2}
    sooty = {'bricks': 3, 'black_terracotta': 2}
    black = {'black_terracotta': 3, 'polished_blackstone_bricks': 2}
    for y in range(1, TOP + 1):
        out = girth(y)
        thin = 3 if y <= LOW + 4 else 2.4
        for x in range(int(X - out) - 1, int(X + out) + 2):
            for z in range(int(Z - out) - 1, int(Z + out) + 2):
                r = math.hypot(x - X, z - Z)
                if not out - thin < r <= out:
                    continue
                a = math.degrees(math.atan2(z - Z, x - X))
                if slip(math.radians(turn(GAP, a)) * r, y):
                    continue
                if (y - LOW) % 12 in (1, 2) and y > LOW or y == 1:
                    block = 'terracotta'
                elif y <= LOW + 4:
                    block = brick if out - 1 < r else 'cc:oven_brick'
                else:
                    block = brick if y < 46 else sooty if y < 66 else black
                k.set(x, y, z, block)

    def spot(a, r):
        return X + r * math.cos(math.radians(a)), Z + r * math.sin(math.radians(a))

    def around(r0, r1, inner=False):
        """Every column between two radii with its radius and bearing."""
        for x in range(int(X - r1) - 1, int(X + r1) + 2):
            for z in range(int(Z - r1) - 1, int(Z + r1) + 2):
                r = math.hypot(x - X, z - Z)
                if r0 < r <= r1:
                    yield x, z, r, math.degrees(math.atan2(z - Z, x - X))
    MOUTHS = (22, -14, -48, -132, -166, 122)
    FIRE = {'cc:oven_brick': 3, 'bricks': 1}
    # The fire mouths round the foot, each with a brick hood outside and an arch into the oven. Buttresses stand between them.
    for x, z, r, a in around(29.6, 39):
        near = min(MOUTHS, key=lambda m: abs(turn(m, a)))
        s = math.radians(turn(near, a)) * r
        if abs(s) <= 3.6:
            roof = 6 if r < 36.6 else 5
            for y in range(1, roof + 1):
                if abs(s) < 1.7 and y < 4 or abs(s) < 0.9 and y < 5:
                    k.set(x, y, z, 'air')
                elif r > 32.6:
                    k.set(x, y, z, 'terracotta' if y == roof else FIRE if abs(s) < 2.6 else brick)
            if abs(s) < 1.7:
                k.set(x, 0, z, 'magma_block' if 31 < r < 36 else 'coal_block')
                if 32 < r <= 33:
                    k.fill(x, 1, z, x, 3, z, 'iron_bars')
                elif 33.4 < r < 35.6 and abs(s) < 1.2:
                    k.set(x, 1, z, 'campfire[lit=true]' if abs(s) < 0.6 else 'coal_block')
    for b in (4, 38, -31, -70, -113, -149, 178, 138, 106, 72):
        for x, z, r, a in around(32.6, 36):
            s = math.radians(turn(b, a)) * r
            if abs(s) < 1.7:
                top = 14 - int(max(0, r - 33) * 4.2)
                if k.empty(x, 1, z):
                    k.fill(x, 1, z, x, top, z, 'bricks').set(x, top + 1, z, 'terracotta')
    # The one at the back is the oven's own, tall enough to walk into. That is where the way down is.
    for x, z, r, a in around(29.6, 47):
        s = math.radians(turn(WAY, a)) * r
        if abs(s) > 9.6:
            continue
        crown = 15 - 0.075 * s * s
        for y in range(1, 17):
            rib = 0.9 if int(r) in (34, 44) else 0
            void = abs(s) < 5.6 - rib and y < 12.2 - rib - 0.16 * s * s and r < 45
            if void:
                k.set(x, y, z, 'air')
            elif r > 32.6 and y <= crown and abs(s) <= 8.4 and r <= 46 or r > 34 and abs(s) > 8 and int(r) % 5 < 2 and y < 8:
                k.set(x, y, z, 'terracotta' if y in (1, 10) and r > 33 and not abs(s) < 6.6 else FIRE if abs(s) < 6.8 and r < 45.4 else brick)
            elif r <= 32.6 and abs(s) < 7.2 and y < 14 - 0.16 * s * s:
                k.set(x, y, z, 'cc:cobalt_glaze')
        if abs(s) < 5.6 and r < 44.4:
            k.set(x, 0, z, 'magma_block' if abs(s) > 4.3 or r > 43.2 else 'cc:oven_brick')
    # The door, where the bricks were taken down each time and built up again. It came home through it and took the side with it.
    for x, z, r, a in around(29, 34):
        s = math.radians(turn(DOOR, a)) * r
        for y in range(1, 15):
            if math.hypot(s / 4.6, max(0, y - 6) / 7.2) < 1 or math.hypot((s - 4) / 4.2, (y - 5) / 5.4) < 1:
                k.set(x, y, z, 'air')

    # Hoops of iron, as on a barrel.
    for y in (7, 20, 34, 48):
        for x, z, r, a in around(girth(y) - 0.2, girth(y) + 1):
            if y > 14 or not any(abs(turn(m, a)) < 9 for m in MOUTHS + (WAY,)) and abs(turn(DOOR, a)) > 14:
                if not slip(math.radians(turn(GAP, a)) * r, y) and k.empty(x, y, z):
                    k.set(x, y, z, 'polished_blackstone')

    # The stair, half a step to a block, with a wall on its outer side. It winds up to the gallery and from there to the top of the neck.
    FLOOR = 34

    def climb(a, y, end, wide=3.0):
        """Winds up the outside from a bearing and a height to another height and returns the bearing it comes out at."""
        cells = {}
        while y < end:
            rc = girth(int(y)) + 0.4 + wide / 2
            for i in range(int(wide * 3) + 4):
                r = girth(int(y)) + 0.15 + i / 3
                x, z = spot(math.degrees(a), r)
                cells.setdefault((round(x), round(z)), (y, r - girth(int(y))))
            a -= 0.3 / rc
            y += 0.15
        for (x, z), (h, off) in cells.items():
            n, half = int(h), h % 1 >= 0.5
            k.air(x, n + (1 if half else 0), z, x, n + 4, z)
            rim, b = off > wide - 0.2, math.degrees(math.atan2(z - Z, x - X))
            if rim:
                k.fill(x, n, z, x, n + 1, z, 'mud_brick_wall')
            else:
                k.set(x, n, z, 'mud_brick_slab[type=%s]' % ('top' if half else 'bottom'))
            deep = n if n < 11 else 4 - int(off) if b % 14 < 180 / girth(n) else 1
            for y0 in range(n - 1, max(0, n - 1 - deep), -1):
                if not k.empty(x, y0, z):
                    break
                k.set(x, y0, z, 'mud_bricks')
        return a
    end = climb(math.radians(58), 1.0, FLOOR + 1)
    door = math.degrees(end) % 360 - 360
    peak = climb(end - 0.13, FLOOR + 1.0, TOP + 1)
    for y in range(76, TOP):
        for x, z, r, a in around(girth(y) - 2.4, girth(y) - 1.2):
            k.soft(x, y, z, black).soft(x, y, z, 'black_terracotta')
    # The gallery inside, on beams out of the wall, and the way through to it.
    for x, z, r, a in around(15.4, girth(FLOOR) - 1.6):
        if r < 16.3:
            k.set(x, FLOOR, z, 'polished_blackstone').set(x, FLOOR + 1, z, 'iron_bars')
        elif k.empty(x, FLOOR, z):
            k.set(x, FLOOR, z, 'spruce_planks')
    for i in range(18):
        for r in range(15, 22):
            x, z = spot(i * 20 + 7, r)
            k.soft(x, FLOOR - 1, z, HEAVY)
            if r > 18:
                k.soft(x, FLOOR - 1 - (r - 18), z, HEAVY)
    for x, z, r, a in around(girth(FLOOR) - 5, girth(FLOOR) + 4):
        s = math.radians(turn(door, a)) * r
        if abs(s) < 1.7:
            k.air(x, FLOOR + 1, z, x, FLOOR + (4 if abs(s) < 0.9 else 3), z)
            k.set(x, FLOOR, z, 'mud_bricks' if r > girth(FLOOR) - 2.6 else 'spruce_planks')
    # The top of the neck is wide enough to walk round.
    for x, z, r, a in around(7.6, 12.6):
        k.set(x, TOP, z, 'polished_blackstone_bricks' if r < 11.4 else 'terracotta')
        if r < 8.4:
            k.set(x, TOP + 1, z, 'polished_blackstone_wall')
        elif r > 11.5 and k.empty(x, TOP + 1, z) and abs(turn(math.degrees(peak), a)) > 16:
            k.set(x, TOP + 1, z, 'mud_bricks' if int((a + 360) / 15) % 2 else 'mud_brick_slab[type=bottom]')

    # The floor is a plate, broken once and put together again with gold. Eleven people hold hands round its rim and in the middle is the one that came out wrong, with flowers round it.
    seams = set()
    for i, bearing in enumerate((4, 62, 118, 176, 236, 292)):
        x, z = 61.5, 38.5
        for _ in range(80):
            if math.hypot(x - X, z - Z) > 29.4:
                break
            seams.add((round(x), round(z)))
            wander = math.radians(bearing) + 0.75 * math.sin(math.hypot(x - 61, z - 39) * 0.42 + i * 1.9)
            x, z = x + 0.7 * math.cos(wander), z + 0.7 * math.sin(wander)

    def plate(x, z, r, a):
        if (x, z) in seams:
            return 'gold_block'
        if r > 28.6 or 25.4 < r <= 26.4 or 14.2 < r <= 15.2:
            return 'cc:cobalt_glaze'
        b = (a % 360) / 360 * 11
        s, t = (b % 1 - 0.5) * TAU / 11 * r, 24.8 - r
        if 15.2 < r < 25 and min(math.hypot(s, t - 6.6) - 1.35, capsule((s, t, 0), (0, 5, 0), (0, 2.8, 0), 0.7, 1.0), capsule((s, t, 0), (0, 4.7, 0), (6, 3.6, 0), 0.55, 0.5), capsule((s, t, 0), (0, 4.7, 0), (-6, 3.6, 0), 0.55, 0.5),
                                 capsule((s, t, 0), (0, 2.8, 0), (1.9, 0, 0), 0.65, 0.6), capsule((s, t, 0), (0, 2.8, 0), (-1.9, 0, 0), 0.65, 0.6)) <= 0:
            return 'lapis_block'
        if 9.8 < r <= 13.2:
            petal = math.hypot(r - 11.5, ((a % 360) / 30 % 1 - 0.5) * TAU / 12 * 11.5)
            return 'gold_block' if petal < 0.6 else 'cc:cobalt_glaze' if petal < 1.75 else 'cc:celadon_glaze' if abs(r - 11.5) < 0.6 else 'calcite'
        s, t = (x - X) / 0.7 + 1.4, (Z + 7 - z) / 0.7
        if r <= 9.8 and slip(s, t):
            if t > 14 and s > 5.4 or 11.4 < t < 13.2 or t < 1.5:
                return 'cc:cobalt_glaze'
            if t > 7.6 and t < 9.4 and (-3.6 < s < -2 or 2 < s < 3.6) or 3.6 < t < 5 and -2.2 < s < 2.2 or 5 < t < 6.2 and (-3.8 < s < -2.2 or 2.2 < s < 3.8):
                return 'lapis_block'
            return 'cc:celadon_glaze'
        return 'calcite'
    for x, z, r, a in around(-1, 30.4):
        if k.empty(x, 0, z):
            k.set(x, 0, z, plate(x, z, r, a))
    for x, z, r, a in around(29.4, 33.4):
        if k.empty(x, 1, z):
            k.soft(x, 0, z, FIRE)
    # The walls still have fire in them. It shows where the brick has crazed.
    for i, b in enumerate((14, 46, 66, 112, 136, 214, 243, 285, 318, 344)):
        for y in range(1, 15 + i * 5 % 13):
            w = b + 3.2 * math.sin(y * 0.55 + i) + 1.6 * math.sin(y * 1.7 + i * 2)
            r = girth(y) - (3 if y <= LOW + 4 else 2.4)
            for q in (0.35, 0.9, 1.3):
                x, z = spot(w, r + q)
                if not k.empty(x, y, z):
                    k.set(x, y, z, 'shroomlight' if y % 4 else 'magma_block')
                    break
    # Bungs of saggers stand round the wall with whatever was fired in them, glazed drips and all.
    for i, b in enumerate(range(0, 360, 8)):
        if abs(turn(b, DOOR)) < 14 or abs(turn(b, GAP)) < 22 or abs(turn(b, WAY)) < 15 or any(abs(turn(b, m)) < 7 for m in MOUTHS):
            continue
        x, z = (round(v) for v in spot(b, 28.3))
        tall = 5 + i * 7 % 13
        for y in range(1, tall + 1, 3):
            k.fill(x - 1, y, z, x + 1, min(tall, y + 2), z, 'terracotta' if (i + y) % 2 else 'cc:bisque').fill(x, y, z - 1, x, min(tall, y + 2), z + 1, 'terracotta' if (i + y) % 2 else 'cc:bisque')
        k.set(x, tall + 1, z, ('decorated_pot', 'mud_brick_slab[type=bottom]', 'cc:celadon_glaze', 'flower_pot')[i % 4])

    # The damper stands open on the lip like the lid of a tankard, with a chain down the middle to pull it shut by.
    lean = math.radians(42)
    for x in range(36, 58):
        for y in range(TOP, 100):
            u, off = (x - 38.6) * math.cos(lean) + (y - TOP - 1.6) * math.sin(lean) - 9.8, abs((y - TOP - 1.6) * math.cos(lean) - (x - 38.6) * math.sin(lean))
            if off > 0.72:
                continue
            for z in range(Z - 10, Z + 11):
                r = math.hypot(u, z - Z)
                if r <= 9.9:
                    k.soft(x, y, z, 'polished_blackstone' if r > 8.9 or abs(z - Z) == 4 else 'waxed_weathered_cut_copper')
    for z in (Z - 4, Z + 4):
        k.fill(47, TOP + 1, z, 47, TOP + 8, z, 'polished_blackstone_wall')
    k.fill(39, TOP + 1, Z - 5, 39, TOP + 1, Z + 5, 'polished_blackstone')
    hang = next((y for y in range(99, TOP, -1) if not k.empty(51, y, Z)), TOP + 10)
    k.fill(51, 47, Z, 51, hang - 1, Z, 'iron_chain[axis=y]').fill(50, 44, Z - 1, 52, 46, Z + 1, 'polished_blackstone').set(51, 43, Z, 'iron_block')
    # What there is to do on the gallery: a hole to look at the fire through and a row of cones that go over when it is hot enough.
    for x, z, r, a in around(18, girth(FLOOR) + 1):
        if abs(math.radians(turn(100, a)) * r) < 0.6 and r > girth(FLOOR) - 2.8:
            k.set(x, FLOOR + 2, z, 'iron_bars')
    for i, b in enumerate((62, 70, 78, 122, 130)):
        x, z = spot(b, 18.6)
        k.set(x, FLOOR + 1, z, 'mud_brick_wall').set(x, FLOOR + 2, z, 'pointed_dripstone[thickness=tip,vertical_direction=up]' if i % 2 else 'white_candle[candles=2,lit=true]')
    k.set(48, FLOOR + 1, 68, 'barrel[facing=up]').set(49, FLOOR + 1, 68, 'barrel[facing=up]').set(48, FLOOR + 2, 68, 'lantern')
    k.note(50, FLOOR + 1, 67, 'Seen From the Gallery', 'You can only see what is painted on the floor from up here. I did it the week it came home.\n\nIt likes to stand in the middle of it. I do not think it knows why.', facing='north')
    # The back mouth has a flue of its own and still burns at the far end.
    k.ring(48, 14, 7, 52, 27, 9, 'bricks').ring(48, 28, 7, 52, 28, 9, 'terracotta').fill(49, 26, 8, 51, 26, 8, 'campfire[lit=true]').fill(49, 25, 8, 51, 25, 8, 'bricks')
    for x in range(45, 56):
        for y in range(1, 9):
            z = next((z for z in range(11, 3, -1) if not k.empty(x, y, z)), None)
            if z and (x * 3 + y * 5) % 7 < 2:
                k.set(x, y, z, 'shroomlight')
    # Its end wall has the stoke hole in it, with a grate on both sides of the fire.
    for x in range(41, 60):
        for y in range(1, int(16 - 0.09 * (x - X) ** 2)):
            k.set(x, y, 3, brick)
            k.set(x, y, 4, brick)
            if abs(x - X) < 6:
                k.set(x, y, 5, FIRE)
        if x in (41, 42, 58, 59) or x in (46, 54):
            k.fill(x, 1, 2, x, 8 if abs(x - X) > 5 else 9, 2, 'bricks').set(x, 9 if abs(x - X) > 5 else 10, 2, 'mud_brick_slab[type=bottom]')
    k.fill(47, 1, 2, 53, 7, 2, 'polished_blackstone').fill(48, 2, 2, 52, 5, 2, 'air').fill(48, 2, 3, 52, 5, 3, 'iron_bars').fill(48, 1, 4, 52, 6, 5, {'magma_block': 2, 'shroomlight': 1}).fill(47, 1, 6, 53, 6, 6, 'iron_bars')
    k.fill(47, 9, 2, 53, 9, 2, 'cc:cobalt_glaze').fill(48, 1, 1, 52, 1, 1, 'polished_blackstone_slab[type=bottom]')
    for x, z, h in ((56, 1, 2), (57, 1, 1), (56, 0, 1), (55, 1, 1), (44, 1, 1)):
        k.fill(x, 1, z, x, h, z, 'coal_block')
    for x in (44, 56):
        k.lamp(x, 1, 24, 3, foot='mud_brick_wall', post='mud_brick_wall')
    k.loot(43, 1, 23, 'south').loot(57, 1, 23, 'south')
    # How tall it was, scored on the wall inside the door.
    for h, w in ((3, 1), (5, 1), (8, 2), (12, 2)):
        for i in range(-w, w + 1):
            x, z = spot(73 + i * 2, 30.5)
            for dx, dz in ((0, 0), (1, 0), (0, 1)):
                if not k.empty(x + dx, h, z + dz):
                    k.set(x + dx, h, z + dz, 'calcite')
                    break
    k.note(57, 1, 77, 'The Potter\'s Firing Book', 'Fired: the downs, the steps, the dunes, the flats.\nAll came out true.\n\nFired: the clay party, eleven.\nAll came out true.',
           'One came out wrong. It slumped and it ran and its neck went over and it got up.\n\nI have tried to love it. It is the only thing here I did not mean.', facing='north')
    k.note(61, 1, 74, 'Scored on the Wall', 'First night, up to my knee.\nSecond night, up to my belt.\nFifth night, over my head and out through the bricks.', 'It has gone down since. They all do when they cool.', facing='north')

    # The yard. It went out at the side, round by the front and in again, and every step is a ring of glaze.
    for x, z, r, a in around(32, 37.6):
        k.soft(x, 0, z, 'packed_mud')
    k.ground('cc:bisque', edge=5)
    for i in range(34):
        x, z = spot(i * 137.5, 41 + i * 7 % 24)
        for x0, z0, r in ((x, z, 2.2 + i % 3), (x + 2, z + 1.5, 1.6 + i % 2)):
            for dx in range(-5, 6):
                for dz in range(-5, 6):
                    if math.hypot(dx * 0.7, dz) < r and k.get(round(x0) + dx, 0, round(z0) + dz) == 'bisque':
                        k.set(round(x0) + dx, 0, round(z0) + dz, ('white_terracotta', 'terracotta', 'packed_mud')[i % 3])
    for i, b in enumerate((157, 152, 143, 133, 123, 113, 103, 94)):
        r = (37.5, 43.5, 46, 46.5, 46, 45, 42.5, 37)[i]
        x, z = (round(v) for v in spot(b, r))
        k.disc(x, 0, z, 3.2, 'cc:celadon_glaze', inner=1.9)
    for b in range(94, 158):
        x, z = spot(b, 45.4 - ((b - 126) / 31) ** 4 * 9)
        if b % 7 < 3:
            k.set(x, 0, z, 'cc:celadon_glaze')
    for b, r, size in ((166, 40, 2.6), (174, 45, 1.8), (150, 38, 1.6), (182, 41, 1.7)):
        x, z = spot(b, r)
        k.rock(round(x), 1, round(z), size, 'bricks')
    k.path([(50, 100), (50, 84)], 7, {'packed_mud': 3, 'mud_bricks': 2})

    def small(cx, cz, way):
        """An oven for one shelf, six across, with its door that way."""
        for y in range(0, 21):
            h = y - y % 2
            r = 6.4 if h < 6 else 2.2 + 4.2 * (0.5 + 0.5 * math.cos(math.pi * (h - 6) / 10)) if h < 16 else 2.2 if y < 19 else 2.9
            k.disc(cx, y, cz, r, 'mud_bricks' if y == 0 else 'terracotta' if y in (5, 11, 20) else 'bricks' if y < 16 else 'black_terracotta', inner=0 if y == 0 else r - 1.5)
        for w in (-1, 0, 1):
            for d in range(3, 8):
                dx, dz = k.way(way, d, w)
                k.fill(cx + dx, 1, cz + dz, cx + dx, 4 if w == 0 else 3, cz + dz, 'air').soft(cx + dx, 0, cz + dz, 'mud_bricks')
    # It was given a small oven of its own to sleep in, next to the Potter's bed.
    small(88, 88, 'west')
    k.fill(89, 1, 86, 91, 1, 88, {'light_blue_wool': 1, 'white_wool': 1}).fill(91, 2, 86, 91, 2, 88, 'white_wool').bed(88, 1, 91, 'east', 'brown').set(88, 1, 84, 'barrel[facing=up]').set(88, 2, 84, 'white_candle[candles=2,lit=true]')
    k.set(87, 1, 84, 'flower_pot').set(88, 9, 88, 'iron_chain[axis=y]').fill(88, 8, 88, 88, 12, 88, 'iron_chain[axis=y]').set(88, 7, 88, 'lantern[hanging=true]')
    k.fill(86, 13, 88, 90, 13, 88, 'mud_bricks')
    k.note(86, 1, 90, 'Pinned Over the Bed', 'It does not sleep. It sits on the bed because I put it there.\n\nI leave the lamp for it all the same.', facing='west')
    # And company, that was bent on purpose and never got up.
    small(13, 13, 'south')
    for x, z in ((10, 11), (13, 9), (16, 11), (10, 14), (16, 14)):
        k.set(x, 1, z, 'cc:celadon_glaze').set(x, 2, z, 'mud_brick_wall').set(x + (1 if x < 13 else -1 if x > 13 else 0), 2, z, 'mud_brick_slab[type=top]')
    k.set(13, 1, 10, 'lantern').note(15, 1, 18, 'Company', 'Bent these on purpose so that it would have somebody.\n\nThey came out bent. None of them got up.', facing='south')
    # Coal and the barrows it came on.
    k.mound(86, 15, 7, 6, {'coal_block': 3, 'black_concrete_powder': 1}, rough=0.4)
    cart(k, 78, 1, 22, 'west', 'spruce', ('coal_block', 'coal_block'))
    for x, z in ((44, 92), (56, 92), (22, 24), (80, 40), (82, 70), (17, 45)):
        k.lamp(x, 1, z, 5, arm='east' if x < 50 else 'west', foot='mud_brick_wall')
    k.lair((X, 1, Z), (X, 1, 11))
    return finish(k)


def draw(c):
    clay_camp(c)
    drying_shed(c)
    glaze_mill(c)
    bottle_kiln(c)
