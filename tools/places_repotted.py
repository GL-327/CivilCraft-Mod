"""The places of Repotted, copy F6. copy_f6.py calls draw(c).

The thought they all belong to: they repotted whatever grew toward them. When the pots ran out they used what there was, a tin, a barrow, a sink, a bedstead. By now it is no longer clear who is looking
after whom. Every place is a plant of bone in something that was never a pot, and in every one of them somebody has been potted up who is not a plant.

  repotted_bench       the potting bench, from a finger in an eggcup to an arm in a bucket. The arm is setting out the crew's hut in the last pot
  repotted_last_pot    a wheelbarrow. What is in it has taken hold of the handles and is off to look for a bigger pot
  repotted_tap_room    a stem tapped like a maple. The bucket under the spout is a public house
  repotted_big_pot     the keeper's: the pot was broken off the roots with a hammer and stands open like a flower
  repotted_the_seed    the subject: a stone on three sticks over a glass. In the stone is the window it remembers
  repotted_ring_soil   the thin point: the biggest bed of soil there is, so it has a head end, a foot end and pillows
  repotted_post        the camp under the lid of a propagator, everybody in a cell with a label
  repotted_cactus      new: the only one that never leaned toward anybody. They gave it a hat and a scarf
  repotted_high_chair  new: the one they fed

The front of every drawing is its south side. Water is red in this copy."""

import math

import numpy as np

from craft import DIRS  # noqa: F401
from places_forms import letters, pixels, winding  # noqa: F401
from places_local import helix  # noqa: F401
from places_outlook import around
from places_titan import outline as outline_
from places_titan import CHAIN, HANGING, LANTERN, TAU, Pose, Titan, bar, bend, chain_of, cube, cutout, egg, fuse, hoop, lathe, noise, rod  # noqa: F401

SHERD, BONE, SOIL, PITH = 'cc:repotted_sherd', 'cc:repotted_bone', 'cc:repotted_soil', 'cc:repotted_pith'
WHITEBONE = {BONE: 7, 'calcite': 1}
KNUCKLE = {PITH: 3, 'smooth_quartz': 1}
CLAY = {SHERD: 6, 'terracotta': 2, 'orange_terracotta': 1}
LIP = {'terracotta': 3, SHERD: 2}
EARTH = {SOIL: 7, 'mud': 1}
BED = {SOIL: 15, 'mud': 2, SHERD: 2}
SAP, BUD = 'red_stained_glass', {'red_concrete': 2, 'red_wool': 1}
ENAMEL, BLUE = 'white_concrete', 'blue_concrete'
TIN = {'iron_block': 3, 'smooth_stone': 1}
STEEL = {'light_gray_concrete': 6, 'smooth_stone': 1}
WOOD, LOG = 'spruce_planks', 'stripped_spruce_wood[axis=y]'
PALE = 'birch_planks'


def draw(c):
    for place in (bench, last_pot, tap_room, big_pot, the_seed, ring_soil, post, cactus, high_chair):
        place(c)


class Grower(Titan):
    """The titan's workbench, where one solid can be put down after the other in one breath. Ladders and openings are remembered and made last, so that nothing drawn later stands in them."""

    def __init__(self, *a, **how):
        super().__init__(*a, **how)
        self.last = []

    def lump(self, *a, **how):
        super().lump(*a, **how)
        return self

    def hole(self, *a, **how):
        super().hole(*a, **how)
        return self

    def climb(self, x, z, y0, y1, facing, back=LOG, clear=2):
        """A ladder from the first free block y0 up through the floor whose blocks are at y1, with back behind all of it. One steps off it at y1 + 1."""
        self.last.append((x, z, y0, y1, facing, back, clear))
        return self

    def cut(self, x0, y0, z0, x1, y1, z1):
        """An opening that stays one."""
        self.last.append((x0, y0, z0, x1, y1, z1))
        return self

    def vessel(self, cx, y, cz, rows, skin, soil=None, wall=1.6, bottom=2, what=EARTH):
        """Something round that is open at the top: rows give (height, radius) from its foot at y. soil is how high what is in it stands, over the foot. Without it the thing is empty."""
        hs, rs = [q[0] for q in rows], [q[1] for q in rows]
        big, top = max(rs) + 2, y + hs[-1]
        box = cx - big, y, cz - big, cx + big, top, cz + big

        def wide(p):
            return np.interp(p[1] - y, hs, rs)
        self.lump(box, lambda p: np.hypot(p[0] - cx, p[2] - cz) - wide(p), skin)
        level = y + bottom - 1 if soil is None else y + soil
        if soil is not None:
            self.lump((box[0], y + bottom, box[2], box[3], level, box[5]), lambda p: np.hypot(p[0] - cx, p[2] - cz) - wide(p) + wall, what)
        return self.hole((box[0], level + 1, box[2], box[3], top, box[5]), lambda p: np.hypot(p[0] - cx, p[2] - cz) - wide(p) + wall)

    def finish(self, *a, **how):
        for each in self.last:
            if len(each) == 6:
                self.air(*each)
        for x, z, y0, y1, facing, back, clear in (each for each in self.last if len(each) == 7):
            dx, dz = self.way(facing, -1)
            self.fill(x + dx, y0, z + dz, x + dx, y1, z + dz, back).ladder(x, z, y0, y1, facing)
            self.air(x, y1 + 1, z, x, y1 + clear, z).air(x + dx, y1 + 1, z + dz, x + dx, y1 + clear, z + dz)
        self.last = []
        return super().finish(*a, **how)


# what everything here grows out of and in

def ground(k, reach, what=BED, edge=6):
    """The yard of a place with a ragged rim. reach(x, z) is 0 in the middle and 1 at the rim."""
    return k.ground(what, lambda x, z: reach(x, z), edge, 0)


def oval(cx, cz, a, b, e=2.4):
    return lambda x, z: (abs((x - cx) / a) ** e + abs((z - cz) / b) ** e) ** (1 / e)


def limbs(p, parts):
    """Many round bars at once: parts are (a, b, ra, rb)."""
    best = None
    for a, b, ra, rb in parts:
        d = rod(p, a, b, ra, rb)
        best = d if best is None else np.minimum(best, d)
    return best


def reach_of(parts, more=1.0):
    """The box round some limbs."""
    lo = [min(min(a[i], b[i]) - max(ra, rb) for a, b, ra, rb in parts) - more for i in range(3)]
    hi = [max(max(a[i], b[i]) + max(ra, rb) for a, b, ra, rb in parts) + more for i in range(3)]
    return (*lo, *hi)


def bone(p, a, b, r, knob=1.5, turn=(0, 0, 1)):
    """A long bone from a to b: thin in the middle, with a double knuckle at both ends. turn is about the way the two knobs of an end lie from each other."""
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    d = [v / n for v in d]
    s = [turn[i] - d[i] * sum(turn[j] * d[j] for j in range(3)) for i in range(3)]
    m = math.sqrt(sum(v * v for v in s)) or 1
    s = [v / m for v in s]
    t = np.clip(sum((p[i] - a[i]) * d[i] for i in range(3)) / n, 0, 1)
    far = np.sqrt(sum((p[i] - a[i] - d[i] * t * n) ** 2 for i in range(3)))
    out = far - r * (0.82 + 0.5 * np.abs(2 * t - 1) ** 5)
    for end in (a, b):
        for side in (-1, 1):
            q = [end[i] + s[i] * side * r * 0.95 for i in range(3)]
            out = fuse(out, np.sqrt(sum((p[i] - q[i]) ** 2 for i in range(3))) - r * knob * 0.86, r * 0.5)
    return out


def hand(pose, s=1.0, curl=((8, 14, 10),) * 4, spread=(-11, -3, 5, 14), thumb=(48, 20, 14), palm=1.0, left=False):
    """The bones of a hand in the frame of a pose: the wrist at its foot, the fingers up and the palm looking the way of its w. curl bends each finger at its three joints toward the palm, in degrees, index
    finger first. Returns the limbs, the joints as (place, size) and the tips."""
    m = -1 if left else 1
    parts, joints, tips = [], [], []
    base = (((-2.6, 2.4), (-5.0, 13.0), (7.0, 4.6, 3.4)), ((-0.9, 2.9), (-1.7, 13.8), (7.8, 5.2, 3.7)), ((0.9, 2.8), (1.7, 13.0), (7.2, 4.8, 3.5)), ((2.5, 2.2), (4.8, 11.6), (5.6, 3.7, 3.0)))

    def at(u, v, w):
        return pose.out(u * s * m, v * s, w * s)
    for n, ((u0, v0), (u1, v1), longs) in enumerate(base):
        a, b = (u0, v0, 0), (u1, v1 * palm, 0.6 if n in (1, 2) else 0)
        parts.append((at(*a), at(*b), 1.1 * s, 1.0 * s))
        joints.append((at(*b), 1.75 * s))
        side, c = math.radians(spread[n]), 0
        for j, long in enumerate(longs):
            c += math.radians(curl[n][j])
            e = b[0] + math.sin(side) * math.cos(c) * long, b[1] + math.cos(side) * math.cos(c) * long, b[2] + math.sin(c) * long
            parts.append((at(*b), at(*e), (1.25, 1.1, 0.95)[j] * s, (1.05, 0.95, 0.8)[j] * s))
            if j < 2:
                joints.append((at(*e), (1.55, 1.35)[j] * s))
            b = e
        tips.append(at(*b))
    if thumb:
        b, side, c = (-2.6, 1.6, 0.4), math.radians(-thumb[0]), math.radians(8)
        for j, long in enumerate((7.6, 5.6, 4.4)):
            if j:
                c += math.radians(thumb[j])
                side += math.radians(9)
            e = b[0] + math.sin(side) * math.cos(c) * long, b[1] + math.cos(side) * math.cos(c) * long, b[2] + math.sin(c) * long
            parts.append((at(*b), at(*e), (1.35, 1.25, 1.05)[j] * s, (1.2, 1.05, 0.85)[j] * s))
            joints.append((at(*e), (1.75, 1.45, 0)[j] * s)) if j < 2 else tips.append(at(*e))
            b = e
    for u in (-2.2, 0, 2.2):
        joints.append((at(u, 1.0, 0), 1.9 * s))
        joints.append((at(u * 0.8, -1.4, 0), 1.8 * s))
    return parts, joints, tips


def lay_hand(k, parts, joints, tips=(), nail=1.0, block=WHITEBONE):
    """Lays the bones of a hand down, their joints in another white and a red bud on every tip."""
    k.lump(reach_of(parts), lambda p: limbs(p, parts), block)
    for at, r in joints:
        if r > 0.8:
            k.lump((*(v - r - 1 for v in at), *(v + r + 1 for v in at)), lambda p: np.sqrt(sum((p[i] - at[i]) ** 2 for i in range(3))) - r, KNUCKLE)
    for at in tips:
        k.lump((*(v - nail - 2 for v in at), *(v + nail + 2 for v in at)), lambda p: np.sqrt(sum((p[i] - at[i]) ** 2 for i in range(3))) - nail - 0.25, BUD)
    return k


def finger(o, yaw, longs, r, bends, lean=0.0):
    """One finger that grows out of the soil at o: joint after joint, each bent a little more toward yaw. Gives limbs, joints and the tip like hand()."""
    a, c = math.radians(yaw), math.radians(lean)
    parts, joints, at = [], [], o
    for j, long in enumerate(longs):
        c += math.radians(bends[j])
        q = r * (1 - 0.13 * j)
        e = at[0] + math.cos(a) * math.sin(c) * long, at[1] + math.cos(c) * long, at[2] + math.sin(a) * math.sin(c) * long
        parts.append((at, e, q, q * 0.86))
        joints.append((e, q * 1.28 if j < len(longs) - 1 else 0))
        at = e
    return parts, joints, [at]


def pot(k, cx, y, cz, r0, r1, h, clay=CLAY, lip=LIP, wall=2.0, soil=2, fill=EARTH, rim=None):
    """A flower pot: r0 at its foot, r1 at the top and h high, with a rim and soil up to soil courses under it. Returns the course the soil's top lies on."""
    rim = rim or max(3, round(h * 0.2))

    def out(p):
        t = np.clip((p[1] - y) / h, 0, 1)
        r = r0 + (r1 - r0) * t + np.where(p[1] > y + h - rim, 1.3, 0)
        return np.maximum(np.hypot(p[0] - cx, p[2] - cz) - r, np.maximum(y - p[1], p[1] - y - h + 1))
    big = r1 + 3
    k.lump((cx - big, y, cz - big, cx + big, y + h, cz + big), out, lambda x, h_, z: lip if h_ > y + h - rim else clay)
    top = y + h - 1 - soil
    k.lump((cx - big, y + 1, cz - big, cx + big, y + h, cz + big), lambda p: np.maximum(out(p) + wall + np.where(p[1] > y + h - rim, 1.0, 0), p[1] - top), fill)
    k.hole((cx - big, top + 1, cz - big, cx + big, y + h, cz + big), lambda p: out(p) + wall + np.where(p[1] > y + h - rim, 1.0, 0))
    return top


def tag(k, text, x, y, z, way='south', ink='black_concrete', board=ENAMEL, deep=1, hook=None, long=0):
    """A white plant label with a word on it, flat against whatever is behind it. x is its middle, y the foot of the letters."""
    lit, wide = pixels(text)
    dx, dz = DIRS[{'south': 'east', 'north': 'west', 'east': 'north', 'west': 'south'}[way]]
    ix, iz = DIRS[{'south': 'north', 'north': 'south', 'east': 'west', 'west': 'east'}[way]]
    for i in range(-2 - long, wide + 2):
        for j in range(-1, 6):
            if i in (-2 - long, wide + 1) and j in (-1, 5):
                continue
            u = i - wide // 2
            for d in range(deep):
                k.set(x + dx * u + ix * d, y + 4 - j, z + dz * u + iz * d, ink if d == 0 and (i, j) in lit else board)
    return k


# the potting bench

def bench(c):
    k = Grower(c.build('repotted_bench', (108, 98, 97), 'the potting bench, as long as a street. There is a finger in the eggcup, there are three in the tin and a hand in the saucepan, and the labels say how long each of them took. '
                      'What was in the bucket has reached over the edge and is setting out the last pot itself. It has put the crew in it, hut and all, and pressed the soil down round them'))
    ground(k, oval(53, 50, 55, 48, 3.4))
    T = 26  # the course of the bench top
    X0, X1, Z0, Z1 = 3, 104, 9, 44

    def board(x, y, z):
        return 'dark_oak_planks' if (z - Z0) % 7 == 6 else 'stripped_spruce_wood[axis=x]' if ((x + (z - Z0) // 7 * 37) // 30) % 3 == 1 else WOOD
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            for y in (T - 2, T - 1, T):
                k.set(x, y, z, board(x, y, z))
    k.fill(X0 - 1, T - 2, Z1 + 1, X1 + 1, T, Z1 + 1, 'stripped_spruce_wood[axis=x]').fill(X0, T - 9, Z1 - 1, X1, T - 3, Z1, WOOD).fill(X0, T - 9, Z0, X1, T - 3, Z0 + 1, WOOD)
    for x in (X0 + 1, X1 - 6):
        for z in (Z0 + 1, Z1 - 6):
            k.fill(x, 1, z, x + 5, T - 3, z + 5, LOG).fill(x - 1, 0, z - 1, x + 6, 1, z + 6, 'spruce_planks')
    # The shelf under it: sacks, a tower of pots and somebody's boots.
    k.fill(X0 + 1, 8, Z0 + 3, X1 - 1, 9, Z1 - 3, WOOD)
    # The board at the back with a ledge, where the tools hang.
    for x in range(X0, X1 + 1):
        top = 53 + round(1.4 * math.sin(x * 0.7) + 0.8 * math.sin(x * 1.9))
        for y in range(T + 1, top + 1):
            for z in (Z0 - 2, Z0 - 1):
                k.set(x, y, z, 'dark_oak_planks' if (x - X0) % 9 == 8 and z == Z0 - 1 else 'stripped_spruce_wood[axis=y]' if (x - X0) // 9 % 3 == 1 else WOOD)
    for x in (X0, X1 - 3):
        k.fill(x, T - 9, Z0 - 4, x + 3, 57, Z0 - 3, LOG).fill(x, 57, Z0 - 4, x + 3, 58, Z0 - 1, WOOD)
    for y in (33, 47):
        k.fill(X0, y, Z0 - 4, X1, y + 2, Z0 - 3, 'stripped_spruce_wood[axis=x]')
    k.fill(X0 + 4, 45, Z0, X1 - 4, 46, Z0 + 5, 'stripped_spruce_wood[axis=x]')
    for x in range(X0 + 12, X1 - 6, 19):
        k.fill(x, 42, Z0, x + 1, 44, Z0 + 1, LOG).fill(x, 43, Z0 + 2, x + 1, 44, Z0 + 3, LOG)

    # One: an eggcup, and the tip of something.
    ex, ez = 13, 28
    k.vessel(ex, T + 1, ez, [(0, 4.4), (1, 3.8), (2, 1.9), (4, 1.9), (5.4, 3.6), (8, 4.8), (11, 5.2)], lambda x, y, z: BLUE if (y - T) in (2, 9, 12) else ENAMEL, 10, 1.2, 7)
    parts, joints, tips = finger((ex, T + 10, ez), 90, (4.6,), 1.7, (6,))
    lay_hand(k, parts, joints, tips, 1.5)
    # Two: a cup on its saucer, and a finger.
    tx, tz = 30, 28
    k.vessel(tx, T + 1, tz, [(0, 6.4), (1, 9), (2, 11)], lambda x, y, z: BLUE if math.hypot(x - tx, z - tz) > 9.6 else ENAMEL, None, 2.4, 1)
    k.vessel(tx, T + 2, tz, [(0, 4.2), (2, 5.4), (5, 7.0), (12, 8.0)], lambda x, y, z: BLUE if y in (T + 14, T + 7) else ENAMEL, 10, 1.5)
    k.lump((14, T + 4, 26, 24, 40, 30), lambda p: np.hypot(np.hypot(p[0] - tx + 8.6, p[1] - T - 8.5) - 3.6, p[2] - tz) - 1.25, ENAMEL)
    parts, joints, tips = finger((tx, T + 11, tz - 1), 80, (8.4, 6.4, 5.0), 2.0, (-4, 12, 22))
    lay_hand(k, parts, joints, tips, 1.35)
    # Three: a tin with its lid still on it by a hair, and three of them.
    cx, cz, ch = 50, 27, 19

    def tin(x, y, z):
        h, a = y - T, math.atan2(z - cz, x - cx)
        if not 4 <= h <= 15:
            return 'smooth_stone' if h % 3 == 1 else 'iron_block'
        u, v = (x - cx), h - 9.5
        if z > cz and math.hypot(u, v * 1.1) < 4.6:
            return 'red_concrete' if v < 3 or abs(u) > 1.6 else 'green_concrete'
        return 'yellow_concrete' if h in (4, 15) else 'white_terracotta' if abs(a - TAU / 4) < 0.62 else 'red_concrete'
    k.lump((40, T, 17, 60, T + ch + 1, 37), lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 8.6, np.abs(p[1] - T - ch / 2 - 0.5) - ch / 2), tin)
    lid = Pose((cx, T + ch, cz - 8), pitch=-68)
    k.lump((38, T + ch - 1, 6, 62, T + ch + 22, 24), lambda p: (lambda q: np.maximum(np.hypot(q[0], q[2] - 8.4) - 8.4, np.abs(q[1] - 0.8) - 0.8))(lid.into(p)), lambda x, y, z: 'iron_block' if int(math.hypot(lid.into((x, y, z))[0], lid.into((x, y, z))[2] - 8.4)) % 3 else 'smooth_stone')
    k.room((41, T + 1, 18, 59, T + ch - 4, 36), lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 7.4, 0 * p[1]), floor=WOOD)
    k.lump((40, T + ch - 2, 17, 60, T + ch - 1, 37), lambda p: np.hypot(p[0] - cx, p[2] - cz) + 0 * p[1] - 7.4, EARTH).hole((40, T + ch, 17, 60, T + ch, 37), lambda p: np.hypot(p[0] - cx, p[2] - cz) - 7.4)
    for x, z, yaw, longs, bends in ((46, 26, 120, (8.6, 6.4, 5.0), (8, 6, 12)), (50.4, 25, 90, (9.8, 7.2, 5.4), (3, 5, 14)), (54.4, 26.4, 60, (8.8, 6.6, 5.0), (8, 8, 14))):
        parts, joints, tips = finger((x, T + ch - 1, z), yaw, longs, 1.95, bends)
        lay_hand(k, parts, joints, tips, 1.3)
    # Four: a saucepan, and a hand that is held up as if somebody had asked who wants to go.
    px, pz = 66, 27
    k.vessel(px, T + 1, pz, [(0, 8.4), (1, 9.4), (12, 9.8), (13, 10.6), (14, 10.6)], lambda x, y, z: BLUE if y >= T + 14 else ENAMEL, 12, 1.7)
    k.lump((48, T + 6, 28, 70, T + 18, 60), lambda p: np.minimum(rod(p, (62, T + 12, 36), (54, T + 13, 55), 1.5, 1.9), rod(p, (62, T + 12, 36), (63, T + 12, 33), 1.9)), lambda x, y, z: BLUE if z > 52 else ENAMEL)
    palm = Pose((px, T + 15, pz - 1), yaw=-6, pitch=4)
    parts, joints, tips = hand(palm, 1.06, ((4, 6, 5), (2, 4, 4), (4, 7, 5), (6, 8, 6)), (-15, -4, 7, 19), (56, 6, 6))
    lay_hand(k, parts, joints, tips, 1.2)
    k.lump((58, T + 12, 20, 74, T + 18, 34), lambda p: np.minimum(rod(p, (px - 1.6, T + 11, pz - 1), (px - 1.6, T + 15, pz - 1), 1.7), rod(p, (px + 1.8, T + 11, pz - 1), (px + 1.8, T + 15, pz - 1), 1.5)), WHITEBONE)
    # Five: a bucket, and an arm.
    bx, bz, bh = 91, 27, 23
    k.vessel(bx, T + 1, bz, [(0, 9.8), (bh - 2, 12.6), (bh - 1, 13.4), (bh, 13.4)], lambda x, y, z: 'light_gray_concrete' if (y - T) in (1, 6, 17) or y >= T + bh else TIN, bh - 2, 1.8)
    bail = [(bx + 13.8 * math.cos(math.radians(a)), T + bh - 2 - 15 * math.sin(math.radians(a)), bz + 2 + 12.4 * math.sin(math.radians(a)) ** 0.7) for a in range(0, 181, 12)]
    k.lump((72, T + 2, 24, 106, T + bh + 2, 46), lambda p: chain_of(p, bail, 0.9), 'gray_concrete').lump((82, T + 4, 36, 96, T + 12, 46), lambda p: rod(p, (bx - 3.4, T + bh - 17, bz + 14.4), (bx + 3.4, T + bh - 17, bz + 14.4), 1.5), 'red_concrete')
    S = T + bh  # the first free course over its soil
    root, elbow, wrist = (bx, S - 3, bz - 2), (bx + 1, 83, 19), (83, 52, 64)
    k.lump((82, S - 4, 8, 102, 92, 34), lambda p: bone(p, root, elbow, 3.0, 1.45, (1, 0, 0)), WHITEBONE)
    for s_ in (-1, 1):
        a, b = (elbow[0] + s_ * 2.3, elbow[1] + 0.5, elbow[2] + 1.5), (wrist[0] + s_ * 2.6, wrist[1], wrist[2])
        k.lump((74, 44, 12, 104, 92, 70), lambda p: bone(p, a, b, 1.7, 1.35, (1, 0, 0)), WHITEBONE)
    k.lump((bx - 6, 76, 12, bx + 8, 90, 26), lambda p: np.sqrt((p[0] - elbow[0]) ** 2 + (p[1] - elbow[1] - 1) ** 2 + (p[2] - elbow[2]) ** 2) - 4.4, KNUCKLE)
    over = Pose(wrist, pitch=97)
    parts, joints, tips = hand(over, 1.42, ((62, 18, 10), (58, 20, 8), (62, 18, 10), (70, 18, 10)), (-9, -2, 4, 12), (40, 52, 24), palm=1.0)
    lay_hand(k, parts, joints, tips, 1.5)
    # The last pot. It is on the floor, and what is in it is the hut they lived in.
    qx, qz = 83, 79
    low = pot(k, qx, 0, qz, 11.5, 16.0, 19, soil=2)
    for x in range(qx - 14, qx + 15):
        for z in range(qz - 14, qz + 15):
            d = max(abs(x - qx), abs(z - qz))
            if math.hypot(x - qx, z - qz) < 13.6 and 6 < d < 10:
                k.fill(x, low + 1, z, x, low + max(0, round(3.6 - (d - 6) * 1.1 + 0.6 * math.sin(x * 1.3 + z))), z, EARTH)
    hx0, hx1, hz0, hz1, F = qx - 6, qx + 6, qz - 6, qz + 6, low - 2
    k.fill(hx0, F, hz0, hx1, low + 8, hz1, {'spruce_planks': 4, 'stripped_spruce_wood[axis=x]': 1}).air(hx0 + 1, F + 1, hz0 + 1, hx1 - 1, low + 8, hz1 - 1)
    for x in (hx0, hx1):
        for z in (hz0, hz1):
            k.fill(x, F, z, x, low + 8, z, 'spruce_log[axis=y]')
    k.gable(hx0, hz0, hx1, hz1, low + 9, 'dark_prismarine_stairs', WOOD, axis='x', over=1)
    for x in (qx - 3, qx + 3):
        k.fill(x, low + 4, hz1, x + 1, low + 6, hz1, 'glass_pane').fill(x, low + 4, hz0, x + 1, low + 6, hz0, 'glass_pane')
    k.door(qx, F + 1, hz1, 'south', 'spruce_door')
    k.chimney(hx1 - 2, hz0 + 2, F + 1, low + 19, 'bricks', smoke=False).set(hx1 - 2, low + 20, hz0 + 2, 'campfire[lit=true,signal_fire=false]')

    # how one gets about. A tower of pots stands upside down beside the bench, and all of them have a hole in the middle.
    sx, sz = 17, 60
    for n in range(4):
        y0, r = n * 7, 11.0 - n * 0.7
        k.lump((sx - 14, y0, sz - 14, sx + 14, y0 + 11, sz + 14), lambda p: np.maximum(np.hypot(p[0] - sx, p[2] - sz) - np.where(p[1] < y0 + 3, r + 1.2, r - (p[1] - y0) * 0.22), np.maximum(y0 - p[1], p[1] - y0 - 7)), lambda x, y, z: LIP if y < y0 + 3 else CLAY)
    k.hole((sx - 12, 1, sz - 12, sx + 12, 26, sz + 12), lambda p: np.hypot(p[0] - sx, p[2] - sz) - np.where(p[1] % 7 == 0, -1, 6.6 - (p[1] // 7) * 0.5))
    k.air(sx - 1, 1, sz + 5, sx + 1, 3, sz + 13).fill(sx - 1, 0, sz + 5, sx + 1, 0, sz + 13, SHERD)
    k.climb(sx, sz - 1, 1, 28, 'south')
    k.trail([(sx, T + 3, sz - 4), (sx, T + 3, sz - 9), (sx, T + 1, Z1 - 1)], 3.2, 'spruce_slab', WOOD)
    k.trail([(56, 1, 58), (56, 10, 42)], 3.2, 'spruce_slab', WOOD, under=WOOD)
    k.set(sx - 4, 1, sz + 2, 'barrel[facing=up]').set(sx - 4, 2, sz + 2, LANTERN).set(sx + 4, 1, sz - 1, 'barrel[facing=up]').set(sx + 4, 1, sz, 'composter')
    k.bed(sx - 3, 8, sz + 2, 'east', 'orange').bed(sx + 3, 8, sz - 1, 'south', 'white').set(sx - 4, 8, sz, 'barrel[facing=up]').set(sx - 4, 9, sz, LANTERN)
    k.table(sx - 1, 15, sz + 2, 2, 2, 'spruce', ('candle[candles=2,lit=true]', 'flower_pot')).chair(sx + 2, 15, sz + 2, 'west').chair(sx - 2, 15, sz + 3, 'east').set(sx + 3, 15, sz - 2, LANTERN)
    k.set(sx - 3, 22, sz + 1, 'barrel[facing=up]').set(sx - 3, 22, sz, 'barrel[facing=east]').set(sx - 3, 23, sz + 1, LANTERN)

    # Into the tin by the back of its label.
    k.air(cx - 9, T + 1, cz - 1, cx - 7, T + 3, cz).set(cx - 9, T + 1, cz + 1, 'white_terracotta').set(cx - 10, T + 1, cz + 1, 'red_concrete').set(cx - 10, T + 2, cz + 1, 'red_concrete').set(cx - 10, T + 3, cz + 1, 'white_terracotta')
    k.shelves(cx - 3, T + 1, cz - 6, 'south', 6, 3).desk(cx + 1, T + 1, cz + 5, 'north', wood='spruce').loot(cx + 6, T + 1, cz + 1, 'west', kind='barrel')
    k.climb(cx - 4, cz + 4, T + 1, T + ch - 1, 'east')
    k.note(cx + 3, T + 1, cz - 1, 'Bench Tally', 'Pot one, a finger wide. Pot two, a hand. Pot three, a fist. They were not slow plants. They were never once small enough.',
           'The labels are in the order we used them. The last label is on the floor. The last pot is not on the bench.', facing='west')
    # Planks from the tin to the pan and from the pan to the bucket.
    k.trail([(cx + 6, T + ch, cz + 2), (cx + 12, T + ch - 1, cz + 3), (px - 8, T + 15, pz + 3)], 2.6, 'spruce_slab', WOOD)
    k.trail([(px + 3, T + 14, pz + 7), (bx - 9, S, bz + 5)], 2.6, 'spruce_slab', WOOD)
    # Up the arm, over the elbow and down to where it is busy.
    along = lambda y: (root[0] + (elbow[0] - root[0]) * (y - root[1]) / (elbow[1] - root[1]), root[2] + (elbow[2] - root[2]) * (y - root[1]) / (elbow[1] - root[1]))  # noqa: E731
    end = around(k, along, lambda y: 5.6, S, 87, 0.30, lambda y: 0.066, 2.6, 'birch_slab', under=None)
    e = bx + 1
    k.disc(e, 87, 19, 5.4, PALE).disc(e, 87, 19, 3.6, KNUCKLE)
    for a in range(0, 360, 20):
        x, z = round(e + 5.2 * math.cos(math.radians(a))), round(19 + 5.2 * math.sin(math.radians(a)))
        if not (z > 22 and abs(x - e + 1) < 4) and math.hypot(x - end[0], z - end[2]) > 3.4:
            k.set(x, 88, z, 'birch_fence')
    k.air(round(end[0]) - 1, 88, round(end[2]) - 1, round(end[0]) + 1, 90, round(end[2]) + 1)
    k.set(e - 3, 88, 16, 'barrel[facing=up]').set(e - 3, 89, 16, LANTERN).loot(e + 3, 88, 17, 'west', kind='barrel')
    k.note(e, 88, 16, 'From the Elbow', 'One can see all of them from up here. They stand in a row and every one of them is turned to the last pot.',
           'We thought at first that it was waving.', facing='south')
    k.trail([(e, 88, 22), (e - 0.6, 86, 27), (84, 57, 61), (83, 56, 64)], 3.0, 'birch_slab', PALE)
    k.trail([(83, 56, 63), (83, 55.5, 82)], 5.0, 'birch_slab', PALE)
    k.climb(83, 79, F + 1, 54, 'south', 'stripped_birch_wood[axis=y]')
    for x, z in ((81, 65), (85, 71), (81, 77)):
        k.set(x, 56, z, 'birch_fence').set(x, 57, z, LANTERN)
    # In the hut they are at home. They have been since the soil came up to the window.
    y = F + 1
    k.bed(hx0 + 2, y, hz0 + 1, 'west', 'red').bed(hx0 + 2, y, hz0 + 3, 'west', 'white').set(hx0 + 1, y, hz0 + 2, 'barrel[facing=up]').set(hx0 + 1, y + 1, hz0 + 2, LANTERN)
    k.table(qx - 4, y, qz + 2, 3, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake')).chair(qx - 1, y, qz + 2, 'west').chair(qx - 1, y, qz + 3, 'west').chair(qx - 3, y, qz + 1, 'south')
    k.rug(qx - 2, qz - 3, qx + 2, qz, y, 'red', 'white')
    k.set(hx1 - 2, y, hz0 + 3, 'smoker[facing=south,lit=true]').set(hx1 - 1, y, hz0 + 1, 'barrel[facing=up]').set(hx1 - 1, y + 1, hz0 + 1, LANTERN).loot(hx1 - 1, y, hz1 - 1, 'west', table='repotted_high').set(hx1 - 1, y, hz1 - 2, 'barrel[facing=west]')
    for z in (qz + 1, qz + 2, qz + 3):
        k.set(hx1, y, z, 'mangrove_roots') if z != qz + 1 else k.set(hx1, y + 1, z, 'mangrove_roots')
    k.note(hx1 - 1, y, qz, 'Household Book', 'It is quite comfortable. The soil keeps the draught out and somebody waters us on Sundays.',
           'We tried the door. It opens inwards and so does the soil.', 'We have been turned a quarter to the left so that we grow straight.', facing='west')
    # The labels: how long each of them took. The last one lies on the floor.
    for text, x in (('A WEEK', 17), ('3 DAYS', 47), ('2 H', 69), ('NOW', 90)):
        tag(k, text, x, T - 8, Z1 + 1, deep=1)
    lit, wide = pixels('PEOPLE')
    for i in range(-3, wide + 6):
        for j in range(-2, 7):
            if i > wide + 1 and abs(j - 2) > (wide + 6 - i):
                continue
            k.set(44 + i, 0, 82 + j, 'black_concrete' if (i, j) in lit else ENAMEL)
    # The board says something to them as well. Nobody has told them how to read.
    k.print_('DO NOT LEAN', 53, 35, Z0 - 3, 'north', ENAMEL, 2)
    # On the ledge and on the shelf below.
    for x, block in ((22, 'red_wool'), (36, 'yellow_wool'), (60, 'lime_wool')):
        k.lump((x - 4, 46, Z0, x + 4, 56, Z0 + 6), lambda p: np.maximum(np.hypot(p[0] - x, p[2] - Z0 - 2.5) - 2.6, np.abs(p[1] - 50.5) - 3.6), lambda a, b, d: 'iron_block' if b > 53 else 'glass')
        k.fill(x - 1, 47, Z0 + 2, x + 1, 50, Z0 + 3, block)
    k.lump((68, 46, Z0 - 1, 84, 58, Z0 + 8), lambda p: np.sqrt((p[0] - 76) ** 2 + (p[1] - 51.5) ** 2 + (p[2] - Z0 - 3) ** 2) - 4.8, lambda x, y, z: 'yellow_terracotta' if (x + 2 * y - z) % 4 else 'packed_mud', soft=True)
    k.lump((20, 9, 14, 52, 24, 40), lambda p: fuse(cube((p[0] - 36, p[1] - 14, p[2] - 27), 13, 5, 8, 4), egg((p[0] - 30, p[1] - 16, p[2] - 27), 9, 6, 8), 3), {'light_gray_wool': 1, 'white_wool': 5})
    for i, j in pixels('SOIL')[0]:
        k.set(29 + i, 16 - j, 36, 'red_wool') if k.get(29 + i, 16 - j, 35) else None
    for n in range(3):
        k.lump((58, 9, 16, 84, 26, 40), lambda p: np.maximum(np.maximum(np.hypot(p[0] - 70, p[2] - 28) - 7.4 - (p[1] - 10 - n * 4) * 0.25 - np.where(p[1] > 14 + n * 4, 1, 0), 10 + n * 4 - p[1]), p[1] - 17 - n * 4 + 0.5), lambda x, y, z: LIP if y > 14 + n * 4 else CLAY, soft=True)
    k.note(62, 1, 66, 'Left on the Bench', 'Everything that grows toward you wants a bigger pot. That is in the book.', 'It does not say in the book what it wants when the pot is big enough.', facing='south')
    k.loot(6, 10, 26, 'east', kind='barrel').set(6, 10, 27, 'barrel[facing=up]')
    k.zone('bench', 40, T + 1, 20, 60, T + 8, 34)
    return k.finish(ground=SOIL)


# the barrow

PAINT = {'waxed_oxidized_copper': 9, 'waxed_weathered_copper': 2}


def last_pot(c):
    k = Grower(c.build('repotted_last_pot', (108, 116, 64), 'the last pot they used, which was the barrow. They only wanted to wheel it over to where a bigger one would be. What is in it sits with its back to where it is going, has taken '
                       'hold of the handles and lifted, and has been under way ever since. The crew dug a bunk room into the side of the tub and rides along'))
    M = 31  # the middle of it, from left to right
    ground(k, oval(53, M, 55, 32, 3.6))
    for x in range(0, 93):
        for z in range(M - 3, M + 4):
            if k.get(x, 0, z):
                k.set(x, 0, z, 'mud' if abs(z - M) == 3 or (x + abs(z - M)) % 4 else 'coarse_dirt')
    for x in range(4, 70, 22):
        for z in (M - 14, M + 14):
            k.disc(x, 0, z, 2, 'mud')
    lie = Pose((92, 14, M), roll=5)
    # The wheel.
    def wheel(p):
        u, v, w = lie.into(p)
        return np.hypot(u, v), np.abs(w), np.arctan2(v, u)
    k.lump((76, 0, M - 6, 107, 30, M + 6), lambda p: (lambda r, w, a: np.maximum(np.hypot(np.maximum(r, 9) - 11.4, w) - 3.0, 9.6 - r))(*wheel(p)), lambda x, y, z: 'gray_concrete' if (x * 3 + y * 5) % 7 < 2 and abs(z - M) > 1 else 'black_concrete')
    k.lump((76, 0, M - 6, 107, 30, M + 6), lambda p: (lambda r, w, a: np.maximum(np.abs(r - 9.4) - 1.1, w - 1.6))(*wheel(p)), PAINT)
    k.lump((76, 0, M - 6, 107, 30, M + 6), lambda p: (lambda r, w, a: np.maximum(np.minimum(np.where(np.abs((a / TAU * 8) % 1 - 0.5) > 0.44, r - 9, 9), r - 2.6), w - 0.6))(*wheel(p)), STEEL)
    k.lump((86, 8, M - 8, 98, 20, M + 8), lambda p: (lambda r, w, a: np.maximum(r - 1.4, w - 7))(*wheel(p)), 'polished_deepslate')
    # The two shafts and the legs, which are off the ground.
    grips = []
    for s_ in (-1, 1):
        a, b, e = lie.out(3, -0.5, s_ * 6.4), lie.out(-74, 11, s_ * 15), lie.out(-88, 13, s_ * 15.8)
        k.lump((8, 8, 8, 100, 40, 56), lambda p: rod(p, a, b, 2.0, 2.3), {'stripped_spruce_wood[axis=x]': 4, WOOD: 1})
        k.lump((0, 22, 6, 24, 46, 58), lambda p: bar(p, b, e, 4.6), lambda x, y, z: 'red_concrete' if (x // 2) % 3 else 'red_terracotta')
        grips.append((b, e))
        top, foot = lie.out(-52, 7.5, s_ * 12.4), lie.out(-56, -14, s_ * 14.5)
        k.lump((26, 0, 8, 50, 30, 56), lambda p: np.minimum(rod(p, top, foot, 1.5), rod(p, foot, (foot[0] - 4, foot[1], foot[2]), 1.5)), 'polished_deepslate')
        k.lump((26, 0, 8, 60, 30, 56), lambda p: rod(p, lie.out(-54, -4, s_ * 13.4), lie.out(-38, 6.5, s_ * 11), 1.1), 'polished_deepslate')
    k.lump((30, 2, 10, 46, 24, 52), lambda p: rod(p, lie.out(-55, -6, -13), lie.out(-55, -6, 13), 1.1), 'polished_deepslate')
    # The tub.
    side = [(-60, 9), (-24, 7), (-7, 28), (-72, 31)]
    inner = [(-58.4, 10.8), (-24.8, 8.8), (-9.6, 32), (-70, 34)]

    def tub(p, points=side, less=0.0):
        u, v, w = lie.into(p)
        return np.maximum(np.where(outline_(points, u, v), -1.0, 1.0), np.abs(w) - (11.6 + (v - 8) * 0.34 - less))
    box = (14, 14, 8, 90, 52, 54)
    k.lump(box, tub, lambda x, y, z: 'orange_terracotta' if noise(x, y * 1.6, z, 1.5) > 0.74 else PAINT)
    k.lump(box, lambda p: tub(p, inner, 1.8), 'air')
    k.lump(box, lambda p: np.maximum(tub(p, inner, 1.8), lie.into(p)[1] - 25.5 - 0.7 * np.sin(p[0] * 0.5) * np.cos(p[2] * 0.4)), EARTH)
    rim = [lie.out(-71.4, 30.4, -19.4), lie.out(-7.6, 27.6, -18.2), lie.out(-7.6, 27.6, 18.2), lie.out(-71.4, 30.4, 19.4)]
    k.lump((10, 34, 6, 92, 56, 56), lambda p: limbs(p, [(rim[i], rim[(i + 1) % 4], 1.4, 1.4) for i in range(4)]), 'waxed_oxidized_cut_copper')
    # What is in it: a back, ribs like the leaves of a palm, two arms and a bud.
    SX, S0, S1 = 57, 38, 92

    def back(p):
        t = (p[1] - S0) % 5
        return np.maximum(np.hypot(p[0] - SX, p[2] - M) - np.where(t < 3.4, 4.3, 3.3), np.maximum(S0 - p[1], p[1] - S1))
    k.lump((SX - 6, S0, M - 6, SX + 6, S1, M + 6), back, lambda x, y, z: WHITEBONE if (y - S0) % 5 < 3.4 else 'pink_terracotta')
    for n in range(10):
        y = S0 + 1 + n * 5
        k.lump((SX, y - 6, M - 9, SX + 13, y + 6, M + 9), lambda p: np.minimum(rod(p, (SX + 3, y, M), (SX + 9.4, y - 2.6, M), 1.5, 0.9), np.minimum(rod(p, (SX + 1, y, M - 3), (SX + 3, y - 0.6, M - 7.6), 1.3, 0.8), rod(p, (SX + 1, y, M + 3), (SX + 3, y - 0.6, M + 7.6), 1.3, 0.8))), WHITEBONE)
    for n in range(7):
        y, wide = 77 - n * 5, (10.5, 13.5, 15.4, 16.4, 16.4, 15.2, 13)[n]
        for s_ in (-1, 1):
            line = [(SX - wide * 0.72 + wide * 0.86 * math.cos(math.radians(t)), y + 1 - (t / 150) ** 1.6 * 8.5, M + s_ * wide * math.sin(math.radians(t)) ** 0.9) for t in range(14, 151, 17)]
            k.lump((SX - 32, y - 12, M - 20, SX + 6, y + 4, M + 20), lambda p: chain_of(p, line, 1.35, 0.85), WHITEBONE, soft=True)
            e = line[-1]
            k.ball(*e, 1.3, BUD)
    hands = []
    for s_, (a, b) in zip((-1, 1), grips):
        g = [(a[i] + b[i]) / 2 for i in range(3)]
        shoulder, elbow, wrist = (SX - 1, 82, M + s_ * 13), (37, 60, M + s_ * 21.5), (g[0] + 6.5, g[1] + 6, g[2] + s_ * 0.6)
        k.lump((SX - 9, 74, 8, SX + 9, 90, 56), lambda p: np.minimum(rod(p, (SX, 84, M), shoulder, 1.9, 2.1), cutout([(SX + 4, 86), (SX - 5, 84), (SX + 3, 68)], p[0], p[1], p[2] - M - s_ * (8.5 + 0 * p[1]), 1.1)), WHITEBONE, soft=True)
        k.lump((28, 50, 4, 66, 92, 60), lambda p: bone(p, shoulder, elbow, 2.7, 1.45, (0, 0, 1)), WHITEBONE)
        for d in (-1, 1):
            k.lump((8, 28, 4, 48, 70, 60), lambda p: bone(p, (elbow[0], elbow[1], elbow[2] + d * 2.1), (wrist[0], wrist[1], wrist[2] + d * 1.9), 1.55, 1.35, (0, 0, 1)), WHITEBONE)
        k.lump((28, 52, 4, 46, 68, 60), lambda p: np.sqrt((p[0] - elbow[0]) ** 2 + (p[1] - elbow[1]) ** 2 + (p[2] - elbow[2]) ** 2) - 3.6, KNUCKLE)
        # Four fingers over the grip and a thumb under it.
        d = [(b[i] - a[i]) for i in range(3)]
        for q in range(5):
            f = 0.2 + q * 0.17
            m = [a[i] + d[i] * f for i in range(3)]
            turn = range(-10, 226, 26) if q < 4 else range(200, 90, -20)
            line = [(m[0] + (0.8 if q < 4 else 0), m[1] + 5.6 * math.sin(math.radians(90 - t)), m[2] + s_ * 5.6 * math.cos(math.radians(90 - t))) for t in turn]
            k.lump((0, 20, 0, 34, 50, 63), lambda p: chain_of(p, [wrist] + line if q < 4 else line, 1.5, 1.15), WHITEBONE, soft=True)
            for t in line[2::3]:
                k.ball(*t, 1.6, KNUCKLE)
            k.ball(*line[-1], 1.35, BUD)
        k.ball(*wrist, 2.9, KNUCKLE)
        hands.append((shoulder, elbow, wrist, a, b))
    # The bud, with four sepals of bone.
    by = 102

    def bud(p):
        r, h = np.hypot(p[0] - SX, p[2] - M), p[1] - by
        a = np.arctan2(p[2] - M, p[0] - SX)
        return r - np.interp(h, [-11, -8, -2, 4, 9, 12], [2.6, 6.8, 9.2, 8.4, 5.4, 2.2]) - 0.8 * np.cos(a * 5 + h * 0.22)
    k.lump((SX - 12, by - 11, M - 12, SX + 12, by + 12, M + 12), bud, lambda x, y, z: 'red_stained_glass' if noise(x, y * 0.5, z, 1.3) > 0.45 else 'red_concrete' if math.cos(math.atan2(z - M, x - SX) * 5 + (y - by) * 0.22) > -0.35 else 'nether_wart_block')
    k.hole((SX - 12, by - 6, M - 12, SX + 12, by + 8, M + 12), lambda p: np.maximum(bud(p) + 2.0, 0 * p[1]))
    for q in range(5):
        t = q / 5 * TAU + 0.6
        line = [(SX + math.cos(t) * r, by + h, M + math.sin(t) * r) for r, h in ((3, -11), (8.2, -8), (10.4, -3), (10.8, 1.5), (13, 5))]
        k.lump((SX - 16, by - 13, M - 16, SX + 16, by + 8, M + 16), lambda p: chain_of(p, line, 2.3, 0.9), WHITEBONE)

    # the way. Steps on wheels, which the crew pushes along beside it, up to a hole in the side of the tub.
    F = 30  # the floor of the bunk room
    dx = 48
    door = next(z for z in range(56, 20, -1) if k.get(dx, F + 2, z))
    k.trail([(dx + 37, 1, door + 6), (dx + 1, F + 1, door + 6), (dx, F + 1, door + 5)], 3.4, 'birch_slab', PALE, under=(PALE, 1))
    k.fill(dx - 2, F, door, dx + 1, F, door + 7, PALE)
    for x in (dx + 18, dx - 1):
        for z in (door + 4, door + 8):
            h = F - 1 if x < dx + 5 else 14
            k.fill(x, 3, z, x, h, z, 'stripped_birch_wood[axis=y]')
            k.lump((x - 3, 0, z - 1, x + 3, 5, z + 1), lambda p: np.maximum(np.hypot(p[0] - x, p[1] - 2.4) - 2.3, np.abs(p[2] - z) - 0.5), 'gray_concrete')
    k.fill(dx - 1, 6, door + 4, dx + 18, 6, door + 4, 'stripped_birch_wood[axis=x]').fill(dx - 1, 6, door + 8, dx + 18, 6, door + 8, 'stripped_birch_wood[axis=x]')
    k.room((40, F + 1, 22, 66, F + 7, 41), floor=WOOD, wall={WOOD: 4, 'packed_mud': 1}, roof=WOOD)
    k.cut(dx - 1, F + 1, 40, dx, F + 3, door + 2)
    for x in (43, 55, 61):
        k.pierce(x, F + 3, 41, 'south', 2, 2, 'glass', far=9)
    for x in (41, 53):
        k.fill(x, F + 1, 22, x, F + 7, 22, 'stripped_spruce_wood[axis=y]').fill(x, F + 1, 41, x, F + 7, 41, 'stripped_spruce_wood[axis=y]')
    for n, (x, colour) in enumerate(((42, 'red'), (45, 'white'), (48, 'orange'))):
        k.bed(x, F + 1, 24, 'north', colour).fill(x - 1 if n else 41, F + 1, 22, x - 1 if n else 41, F + 1, 23, 'barrel[facing=up]')
    k.set(44, F + 2, 22, LANTERN).set(50, F + 1, 22, 'barrel[facing=up]').set(50, F + 2, 22, LANTERN)
    k.table(57, F + 1, 27, 3, 2, 'spruce', ('candle[candles=3,lit=true]', 'flower_pot'), 'spruce_stairs').rug(55, 31, 62, 36, F + 1, 'red', 'white').set(65, F + 1, 23, 'smoker[facing=west,lit=true]').set(65, F + 1, 24, 'crafting_table').set(65, F + 1, 25, 'cauldron')
    k.set(46, F + 7, 31, HANGING).set(62, F + 7, 34, HANGING)
    k.shelves(54, F + 1, 22, 'south', 7, 3).crates(43, F + 1, 35, 7, spread=3).crates(62, F + 1, 38, 5, spread=2)
    k.loot(41, F + 1, 40, 'east').set(42, F + 1, 40, 'barrel[facing=up]').set(42, F + 2, 40, LANTERN)
    k.note(56, F + 1, 40, 'Bunk Book', 'We said it would fit. It was a very good barrow. It was the last thing we had that holds soil.',
           'We left it at the end of the row for the night. In the morning it had gone a little way by itself.', 'We are not being carried off. We have asked it to stop and we think that it has not got the word.', facing='north')
    # Up through the soil and inside the backbone, where the cord was.
    k.hole((SX - 3, 46, M - 3, SX + 3, 92, M + 3), lambda p: np.maximum(np.hypot(p[0] - SX, p[2] - M) - 2.2, 0 * p[1]))
    k.climb(SX, M, F + 1, by - 7, 'east', 'stripped_spruce_wood[axis=y]', 3)
    k.cut(SX + 1, 43, M, SX + 7, 44, M)
    # Out at the shoulder and down the left arm to the hand.
    shoulder, elbow, wrist, a, b = hands[1]
    k.cut(SX + 1, 86, M, SX + 2, 88, M)
    k.trail([(SX + 2, 86, M + 1), (SX + 2, 86, M + 6), (SX - 1, 86, shoulder[2]), (elbow[0] + 1, 64.5, elbow[2]), (elbow[0] - 3, 63, elbow[2]), (wrist[0] + 1, wrist[1] + 3.5, wrist[2]), (a[0] - 4, wrist[1] + 3.5, a[2] + 0.4)], 2.8, 'birch_slab', PALE)
    gx, gy, gz = round(a[0] - 4), round((a[1] + b[1]) / 2 - 2.6), round(a[2] + 0.4)
    k.hole((2, 24, gz - 6, 20, 44, gz + 6), lambda p: np.maximum(bar(p, a, b, 3.3), gy - p[1]))
    k.fill(4, gy - 1, gz - 2, 17, gy - 1, gz + 2, WOOD)
    k.climb(gx, gz, gy, round(wrist[1] + 2), 'east', 'stripped_birch_wood[axis=y]')
    k.loot(6, gy, gz - 1, 'east', table='repotted_high').set(6, gy, gz + 1, 'barrel[facing=up]').set(6, gy + 1, gz + 1, LANTERN)
    for y in range(gy, gy + 3):
        for z in range(gz - 1, gz + 2):
            for x in range(2, 6):
                if k.get(x, y, z):
                    k.set(x, y, z, 'glass')
    k.note(12, gy, gz - 2, 'In Its Hand', 'One feels it here. It does not hold on tight. It holds on the way one holds a tray.', 'It has been stopping for the night. We think it does that for us.', facing='south')
    # Inside the bud there is one chair.
    fy = by - 6
    k.disc(SX, fy, M, 7.2, PALE)
    k.chair(SX + 3, fy + 1, M + 2, 'south', 'cherry_stairs').loot(SX - 3, fy + 1, M - 3, 'south', kind='barrel').set(SX - 4, fy + 1, M - 1, LANTERN).set(SX + 3, fy + 1, M - 3, 'potted_red_tulip')
    k.note(SX + 4, fy + 1, M, 'Up in the Bud', 'It is red in here and warm. It is always about to open.', 'From up here one sees that there is no bigger pot. There is no end of pots, but there is no bigger one.', facing='west')
    # The label that came with it has been stuck in at the front.
    k.fill(76, 40, 46, 77, 52, 46, 'white_concrete')
    tag(k, 'LAST', 76, 54, 46, 'south')
    k.note(100, 1, 50, 'Lost and Found', 'One barrow, green, with contents. Last seen going east at about the speed of a snail.', 'If found, do not stand in front of it.', facing='south')
    return k.finish(ground=SOIL)


# the tap room

BRASS = {'gold_block': 3, 'waxed_copper_block': 1}


def plaster(k, at, yaw, tilt, r, long=17, wide=1.9):
    """Two strips of sticking plaster crossed over a hole in something round. at is the middle on the axis, r how far out the skin lies, yaw where it looks in degrees from the east by the south."""
    a = math.radians(yaw)
    for n, turn in enumerate((tilt, tilt + 74)):
        t = math.radians(turn)
        box = (at[0] - r - 3, at[1] - long, at[2] - r - 3, at[0] + r + 3, at[1] + long, at[2] + r + 3)

        def strip(p):
            b = (np.arctan2(p[2] - at[2], p[0] - at[0]) - a + math.pi) % TAU - math.pi
            u, v = b * r, p[1] - at[1]
            f, g = u * math.cos(t) + v * math.sin(t), -u * math.sin(t) + v * math.cos(t)
            return np.maximum(np.maximum(np.abs(f) - long / 2, np.abs(g) - wide), np.maximum(np.abs(np.hypot(p[0] - at[0], p[2] - at[2]) - r - 0.5) - 0.62, np.abs(b) - 1.4))

        def look(x, y, z):
            b = (math.atan2(z - at[2], x - at[0]) - a + math.pi) % TAU - math.pi
            u, v = b * r, y - at[1]
            f, g = u * math.cos(t) + v * math.sin(t), -u * math.sin(t) + v * math.cos(t)
            return 'white_wool' if n and abs(f) < 2.2 and abs(g) < 1.5 else 'pink_terracotta' if n and abs(f) < 3.2 and abs(g) < 1.5 else 'white_terracotta'
        k.lump(box, strip, look)
    return k


def tap_room(c):
    k = Grower(c.build('repotted_tap_room', (106, 114, 84), 'a sink on two piers with a stem in it as thick as a tower. They tapped it for the sap, the way one taps a maple, and hung a bucket under the spout. In the second week there was a bar in the bucket. '
                       'It has been tapped a little higher every week, and somebody has put a plaster on each of the old places'))
    ground(k, oval(52, 40, 54, 43, 3.2))
    TX, TZ = 36, 32

    def axis(y):
        t = max(0.0, (y - 40) / 60)
        return TX + 7 * t * t, TZ + 0.0 * y
    # The sink on its piers, and the waste pipe that was never joined to anything.
    for x0 in (10, 51):
        k.fill(x0, 1, 16, x0 + 11, 17, 48, 'bricks').fill(x0 - 1, 0, 15, x0 + 12, 1, 49, 'smooth_stone').fill(x0 - 1, 16, 15, x0 + 12, 17, 49, 'smooth_stone')
    sink = lambda p, g=0.0: cube((p[0] - 36, p[1] - 30, p[2] - 32), 30 - g, 12.5, 21 - g, 3.2)  # noqa: E731
    k.lump((4, 16, 9, 68, 44, 55), sink, lambda x, y, z: 'smooth_quartz' if noise(x, y, z, 2.4) > 0.62 else ENAMEL)
    k.lump((8, 21, 13, 64, 44, 51), lambda p: np.maximum(cube((p[0] - 36, p[1] - 36, p[2] - 32), 26, 15, 17, 3), p[1] - 39), EARTH)
    k.hole((8, 40, 13, 64, 44, 51), lambda p: np.maximum(np.abs(p[0] - 36) - 26, np.abs(p[2] - 32) - 17))
    k.print_('NOT A POT', 36, 27, 53, 'south', BLUE)
    for i in range(-22, 23, 4):
        k.fill(36 + i, 34, 11, 37 + i, 36, 11, 'light_gray_concrete')
    k.lump((30, 4, 26, 42, 20, 38), lambda p: np.maximum(np.hypot(p[0] - 36, p[2] - 32) - np.where((p[1] > 13) & (p[1] < 16), 4.9, 4.0), np.maximum(5 - p[1], p[1] - 19)), STEEL)
    # A plug on its chain, over the edge.
    for i, (x, y, z) in enumerate([(14, 43, 48), (14, 43, 50), (14, 43, 52), (14, 42, 54), (14, 40, 54), (14, 38, 54), (14, 36, 54), (14, 34, 54), (14, 32, 54)]):
        k.set(x, y, z, 'iron_block').set(x, y - 1 if z == 54 else y, z, 'smooth_stone')
    k.lump((8, 22, 52, 20, 33, 58), lambda p: np.maximum(np.hypot(p[0] - 14, p[1] - 27) - np.where(p[2] < 55, 4.6, 3.8), np.abs(p[2] - 55) - 1.4), 'black_concrete')
    # The stem, with a joint every so often, and what it holds up.
    hs, rs = (38, 42, 47, 60, 104), (14.5, 12.2, 11.0, 10.4, 8.8)

    def stem(p):
        t = np.maximum(0.0, (p[1] - 40) / 60)
        knot = np.maximum(0, 1.3 - np.abs((p[1] - 41) % 17 - 8.5) * 0.62)
        a = np.arctan2(p[2] - TZ, p[0] - TX - 7 * t * t)
        return np.hypot(p[0] - TX - 7 * t * t, p[2] - TZ) - np.interp(p[1], hs, rs) - knot - np.where(p[1] < 46, (46 - p[1]) * 0.35 * np.maximum(0, np.cos(a * 5 + 1)), 0)
    k.lump((14, 38, 10, 60, 104, 54), lambda p: np.maximum(stem(p), np.maximum(38 - p[1], p[1] - 104)), lambda x, y, z: KNUCKLE if abs((y - 41) % 17 - 8.5) < 1.1 else WHITEBONE)
    cx, cz = axis(104)
    crown = []
    for q in range(7):
        t = q / 7 * TAU + 0.35
        out, up = 17 + 5 * (q % 2), 3 + 3.4 * (q % 3)
        line = bend([(cx, 98, cz), (cx + math.cos(t) * 7, 103, cz + math.sin(t) * 7), (cx + math.cos(t) * out * 0.8, 104 + up, cz + math.sin(t) * out * 0.8), (cx + math.cos(t) * out * 1.18, 100 + up * 0.6, cz + math.sin(t) * out * 1.18), (cx + math.cos(t) * out * 1.3, 92 + up * 0.5, cz + math.sin(t) * out * 1.3)], 4, False)
        k.lump(reach_of([(line[i], line[i + 1], 4, 4) for i in range(len(line) - 1)]), lambda p: chain_of(p, line, 3.0, 1.0), WHITEBONE)
        # Ribs along both sides of it, like a leaf.
        for i in range(5, len(line) - 1, 2):
            o, n = line[i], line[i + 1]
            d = math.hypot(n[0] - o[0], n[2] - o[2]) or 1
            sx, sz = -(n[2] - o[2]) / d, (n[0] - o[0]) / d
            long = 8.4 - abs(i - 8) * 0.7
            for m in (-1, 1):
                k.lump(reach_of([(o, (o[0] + sx * m * long, o[1] - 3.5, o[2] + sz * m * long), 1.4, 1)]), lambda p: rod(p, o, (o[0] + sx * m * long, o[1] - 3.5, o[2] + sz * m * long), 1.05, 0.7), WHITEBONE)
        k.ball(*line[-1], 2.6, BUD)
        crown.append(line)
    for y, yaw, tilt in ((52, 118, 20), (71, 62, 50), (80, 130, 10), (88, 40, 35), (71, 235, 30), (52, 200, 45)):
        plaster(k, (axis(y)[0], y, TZ), yaw, tilt, float(np.interp(y, hs, rs)) + 0.4)

    # The spout, the hook on it and the bucket on the hook.
    SY, BX, BZ, B0, BH = 63, 74, 32, 20, 32
    a, b = (TX + 7, SY + 0.6, TZ), (66, SY - 2, TZ)
    k.lump((40, 54, 24, 74, 72, 40), lambda p: np.minimum(bar(p, a, b, 4.1), np.minimum(bar(p, (48, SY, TZ), (50.5, SY - 0.3, TZ), 5.4), bar(p, (64, SY - 1.8, TZ), (66, SY - 2, TZ), 5.0))), BRASS)
    k.lump((52, SY, 28, 64, 80, 36), lambda p: np.minimum(rod(p, (57, SY + 2, TZ), (57, SY + 9, TZ), 1.6), rod(p, (57, SY + 9, TZ - 5), (57, SY + 9, TZ + 5), 1.7)), lambda x, y, z: 'red_concrete' if y > SY + 6 and abs(z - TZ) > 2 else 'gold_block')
    rows = [(0, 13), (1, 13.6), (BH - 2, 17.6), (BH - 1, 18.6), (BH, 18.6)]
    tap = pixels('TAP')[0]

    def pail(x, y, z):
        h, r = y - B0, math.hypot(x - BX, z - BZ)
        t = (math.atan2(z - BZ, x - BX) - 1.22) * r
        i, j = math.floor(-t / 2.3 + 5.5), 4 - math.floor((h - 12) / 2.3)
        if (i, j) in tap and abs(t) < 15:
            return 'red_concrete'
        return 'light_gray_concrete' if h in (1, 2, 8, 9, 25, 26) or h >= BH - 1 else TIN
    k.vessel(BX, B0, BZ, rows, pail, None, 1.7, 2)
    ears = [(BX, B0 + BH - 3, BZ - 19), (BX, B0 + BH - 3, BZ + 19)]
    top = (BX - 8, SY - 7, BZ)
    k.lump((BX - 12, B0 + BH - 6, BZ - 22, BX + 6, SY + 2, BZ + 22), lambda p: np.minimum(chain_of(p, bend([ears[0], (BX - 2, SY - 13, BZ - 15), (BX - 6.5, SY - 8, BZ - 6), top, (BX - 6.5, SY - 8, BZ + 6), (BX - 2, SY - 13, BZ + 15), ears[1]], 4, False), 1.1), np.minimum(rod(p, ears[0], ears[0], 2.2), rod(p, ears[1], ears[1], 2.2))), 'gray_concrete')
    k.lump((BX - 12, SY - 10, BZ - 4, BX - 4, SY + 6, BZ + 4), lambda p: np.hypot(np.hypot(p[0] - top[0], (p[1] - SY + 3.2) * 0.9) - 5.2, p[2] - BZ) - 1.0, 'polished_deepslate', soft=True)
    # Its lid stands open, the way they left it for the light.
    lid = Pose((BX, B0 + BH + 1, BZ - 18.5), pitch=-66)
    k.lump((52, B0 + BH - 2, 0, 98, 96, 24), lambda p: (lambda q: np.maximum(np.hypot(q[0], q[2] - 18.4) - 19.0, np.abs(q[1] - 1) - 1.0))(lid.into(p)), lambda x, y, z: 'light_gray_concrete' if int(math.hypot(lid.into((x, y, z))[0], lid.into((x, y, z))[2] - 18.4)) in (6, 12, 17, 18, 19) else TIN)
    # The sap: one red thread out of the spout, down through the middle of the house.
    k.fill(67, B0 + 4, BZ, 67, SY - 5, BZ, SAP).fill(67, B0 + 4, BZ + 1, 67, SY - 5, BZ + 1, SAP).set(66, SY - 5, BZ, SAP)

    # the way. In by the waste pipe and round the sap to the top.
    k.hole((32, 5, 28, 40, 40, 36), lambda p: np.hypot(p[0] - 36, p[2] - 32) - 2.6)
    k.hole((20, 40, 16, 60, 101, 48), lambda p: np.maximum(stem(p) + 2.2 + np.maximum(0, 1.3 - np.abs((p[1] - 41) % 17 - 8.5) * 0.62) + np.where(p[1] < 46, 3, 0), np.maximum(40 - p[1], p[1] - 101)))
    k.lump((20, 36, 16, 60, 104, 48), lambda p: np.hypot(p[0] - TX - 7 * np.maximum(0, (p[1] - 40) / 60) ** 2, p[2] - TZ) - 1.7 + np.where((p[1] < 39) | (p[1] > 98), 9, 0), lambda x, y, z: 'shroomlight' if (y * 3 + x + z) % 11 == 0 else SAP)
    k.climb(36, 34, 5, 39, 'north', STEEL)
    k.fill(35, 1, 35, 37, 4, 35, 'bricks').climb(36, 34, 1, 39, 'north', STEEL)
    tx, tz = axis(100)
    k.lump((26, 101, 16, 62, 101, 48), lambda p: np.hypot(p[0] - tx, p[2] - tz) - 7.6, PALE).hole((26, 102, 16, 62, 106, 48), lambda p: np.hypot(p[0] - tx, p[2] - tz) - 7.0)
    inner = lambda y: float(np.interp(y, hs, rs)) - 2.3 - (3 if y < 46 else 0)  # noqa: E731
    around(k, lambda y: axis(y), lambda y: max(6.6, inner(y)), 40, 101, 0.125, lambda y: 0.34 / max(5.4, inner(y)), 2.7, 'birch_slab', under='birch_slab[type=top]')
    # A door from the stair into the spout and through it on to the hook.
    k.hole((40, 56, 26, 68, 70, 38), lambda p: np.maximum(bar(p, (38, SY + 0.8, TZ), (70, SY - 2.6, TZ), 2.9), SY - 2.5 - p[1]))
    for x in range(46, 68):
        k.fill(x, SY - 3, TZ - 2, x, SY - 3, TZ + 2, 'waxed_cut_copper')
    # The house in the bucket: the bar below, the beds above.
    F, L = B0 + 1, B0 + 13
    disc = lambda p, y: np.hypot(p[0] - BX, p[2] - BZ) - np.interp(y - B0, [r[0] for r in rows], [r[1] for r in rows]) + 1.6  # noqa: E731
    k.lump((54, F, 12, 94, F, 52), lambda p: disc(p, F), {'spruce_planks': 4, 'dark_oak_planks': 1})
    k.lump((54, L, 12, 94, L, 52), lambda p: np.maximum(disc(p, L), 7.4 - np.hypot(p[0] - 69, p[2] - BZ)), WOOD)
    for q in range(28):
        t = q / 28 * TAU
        k.soft(69 + 8.2 * math.cos(t), L + 1, BZ + 8.2 * math.sin(t), 'spruce_fence')
    for q in range(12):
        t = (q + 0.5) / 12 * TAU
        x, z = BX + 13.0 * math.cos(t), BZ + 13.0 * math.sin(t)
        k.fill(x, F + 1, z, x, L - 1, z, 'stripped_spruce_wood[axis=y]')
    for q in range(12):
        t = q / 12 * TAU
        if q in (1, 2):
            continue
        for y in (F + 4, L + 4):
            r = float(np.interp(y - B0, [e[0] for e in rows], [e[1] for e in rows]))
            for d in (-1, 0, 1):
                for h in range(3 if d == 0 else 2):
                    for out in (0, -1, -2):
                        x, z = round(BX + (r + out) * math.cos(t) - d * math.sin(t)), round(BZ + (r + out) * math.sin(t) + d * math.cos(t))
                        if k.get(x, y + h, z):
                            k.set(x, y + h, z, 'yellow_stained_glass')
    # The bar goes round the barrel the sap falls into.
    k.lump((58, F + 1, 22, 80, F + 1, 42), lambda p: np.maximum(np.abs(np.hypot(p[0] - 68, p[2] - BZ - 0.5) - 5.4) - 0.72, p[0] - 74.5), 'spruce_planks')
    k.lump((58, F + 2, 22, 80, F + 2, 42), lambda p: np.maximum(np.abs(np.hypot(p[0] - 68, p[2] - BZ - 0.5) - 5.4) - 0.72, p[0] - 74.5), 'dark_oak_slab[type=bottom]')
    k.lump((64, F + 1, 29, 71, F + 3, 36), lambda p: np.maximum(np.hypot(p[0] - 67, p[2] - BZ - 0.5) - 2.6, p[1] - F - 3), {'stripped_dark_oak_wood[axis=y]': 3, 'polished_deepslate': 1})
    k.fill(67, F + 3, BZ, 67, F + 3, BZ + 1, SAP)
    for t in (105, 135, 165, 195, 225, 255):
        x, z = 68 + 7.6 * math.cos(math.radians(t)), BZ + 0.5 + 7.6 * math.sin(math.radians(t))
        k.soft(x, F + 1, z, 'spruce_stairs[facing=%s]' % ('east' if x < 64 else 'south' if z < BZ else 'north'))
    k.set(66, F + 3, 27, LANTERN).set(66, F + 3, 38, LANTERN).set(66, F + 2, 27, 'dark_oak_planks').set(66, F + 2, 38, 'dark_oak_planks')
    for x, z in ((80, 24), (82, 36)):
        k.table(x, F + 1, z, 2, 2, 'spruce', ('candle[candles=2,lit=true]', 'flower_pot'), 'spruce_stairs')
    k.fill(76, F + 1, 45, 79, F + 1, 45, 'barrel[facing=north]').fill(77, F + 2, 45, 79, F + 2, 45, 'barrel[facing=north]').set(76, F + 2, 45, LANTERN).set(72, F + 1, 45, 'jukebox')
    k.loot(75, F + 1, 45, 'north', kind='barrel')
    k.note(80, F + 1, 31, 'Tap Log', 'Every can is full. We checked each one and then we checked the ones we had emptied. The ones we had emptied were full.',
           'So we stopped carrying and put some chairs out.', 'It is red and it is sweet and nobody has been ill. Nobody has been quite well either. We are very fond of it.', facing='west')
    k.climb(85, 40, F + 1, L, 'west', 'stripped_spruce_wood[axis=y]')
    for n, (x, z, way, colour) in enumerate(((80, 22, 'south', 'red'), (83, 24, 'south', 'white'), (86, 27, 'east', 'orange'), (78, 43, 'north', 'red'))):
        k.bed(x, L + 1, z, way, colour)
    k.set(82, L + 1, 22, 'barrel[facing=up]').set(82, L + 2, 22, LANTERN).set(80, L + 1, 43, 'barrel[facing=up]').set(80, L + 2, 43, LANTERN)
    k.loot(76, L + 1, 44, 'north').note(84, L + 1, 34, 'House Rules', 'Mugs are to be brought back.', 'Nobody is to thank it. It takes that as an order.', facing='west')
    # From the hook one gets down to the rim and to the beds, and from the yard up a stair to the door.
    k.fill(66, SY - 6, BZ - 3, 66, SY - 3, BZ - 3, 'stripped_spruce_wood[axis=y]')
    k.climb(66, BZ - 2, L + 1, SY - 3, 'south', 'stripped_spruce_wood[axis=y]')
    k.fill(65, L, BZ - 4, 68, L, BZ - 1, WOOD)
    k.trail([(BX + 2, 1, 81), (BX + 2, F + 1, 54), (BX + 2, F + 1, 46)], 3.6, 'spruce_slab', WOOD, under=(WOOD, 1), rail='spruce_fence', every=2)
    k.cut(BX + 1, F + 1, 43, BX + 3, F + 3, 51)
    for x, z in ((BX, 53), (BX + 4, 53), (BX, 62), (BX + 4, 62), (BX, 71), (BX + 4, 71)):
        y = next((y for y in range(1, F + 1) if k.get(x, y, z)), 1)
        k.fill(x, 1, z, x, y - 1, z, LOG) if y > 1 else None
    # The sign, on an iron arm over the stair, and tables in the yard.
    k.fill(BX - 6, 48, 44, BX - 6, 48, 63, 'polished_deepslate').fill(BX - 6, 46, 52, BX - 6, 47, 52, CHAIN).fill(BX - 6, 46, 61, BX - 6, 47, 61, CHAIN)
    mug = ('.######...', '.######...', '.wwwwww##.', '.rrrrrr..#', '.rwrrrr..#', '.rwrrrr..#', '.rwrrrr##.', '.rrrrrr...')
    k.fill(BX - 6, 35, 50, BX - 6, 45, 63, 'dark_oak_planks')
    for j, row in enumerate(reversed(mug)):
        for i, ch in enumerate(row):
            if ch != '.':
                k.set(BX - 6, 36 + j, 61 - i, {'#': 'light_gray_concrete', 'w': 'white_wool', 'r': 'red_concrete'}[ch])
    for x, z in ((40, 62), (54, 68), (34, 72), (22, 64)):
        k.table(x, 1, z, 4, 2, 'spruce', ('candle[candles=2,lit=true]', 'flower_pot'), 'spruce_stairs')
    for x, z in ((30, 60), (48, 60), (64, 70), (44, 76), (18, 72)):
        k.lamp(x, 1, z, 6, 'spruce_fence', foot='cobblestone_wall')
    k.note(46, 1, 58, 'The Tap Room', 'Open.', 'Please go in by the front. Those who go in by the waste pipe have to come out by the spout, and then everybody looks up.', facing='south')
    # At the top there is the newest hole, and what comes out of it is a cup a day.
    k.loot(round(tx) - 4, 102, round(tz) - 3, 'east', table='repotted_high').set(round(tx) - 5, 102, round(tz) - 1, 'barrel[facing=up]').set(round(tx) - 5, 103, round(tz) - 1, LANTERN)
    k.set(round(tx) + 5, 102, round(tz), 'water_cauldron[level=1]').chair(round(tx) + 4, 102, round(tz) + 3, 'west', 'birch_stairs')
    k.note(round(tx) - 2, 102, round(tz) + 5, 'Week Thirty One', 'It heals up behind us, so we have to go a little higher every week. This is as high as there is.',
           'It gives a cup a day up here. We come up in turns and drink it, and then we sit with it for a while.', facing='north')
    return k.finish(ground=SOIL)


# the biggest pot

class Shards:
    """A pot that has been broken off its roots: every piece leans outwards from the line it stood on. pieces are (angle, half its width, how far it leans, how high it still is), the angles in degrees
    from the east by the south."""

    def __init__(self, cx, cz, r0, r1, high, wall, rim, pieces):
        self.cx, self.cz, self.r0, self.r1, self.high, self.wall, self.rim, self.pieces = cx, cz, r0, r1, high, wall, rim, pieces

    def place(self, i, x, y, z, m=np):
        """A place of the world in the pot as it was: the angle from the middle of the piece, the height and the distance from the axis."""
        t, _, lean, _ = self.pieces[i]
        t, d = math.radians(t), math.radians(lean)
        out, side = (x - self.cx) * math.cos(t) + (z - self.cz) * math.sin(t) - self.r0, -(x - self.cx) * math.sin(t) + (z - self.cz) * math.cos(t)
        a, h = out * math.cos(d) - y * math.sin(d) + self.r0, out * math.sin(d) + y * math.cos(d)
        return m.arctan2(side, a) if m is np else math.atan2(side, a), h, m.hypot(a, side)

    def out(self, i, a, h, r):
        """The way back."""
        t, _, lean, _ = self.pieces[i]
        t, d, a = math.radians(t), math.radians(lean), math.radians(a)
        o, side = r * math.cos(a) - self.r0, r * math.sin(a)
        far, y = o * math.cos(d) + h * math.sin(d) + self.r0, -o * math.sin(d) + h * math.cos(d)
        return self.cx + far * math.cos(t) - side * math.sin(t), y, self.cz + far * math.sin(t) + side * math.cos(t)

    def wide(self, h, m=np):
        return self.r0 + (self.r1 - self.r0) * h / self.high

    def rule(self, i):
        _, half, _, tall = self.pieces[i]
        half = math.radians(half)

        def inside(p):
            a, h, r = self.place(i, *p)
            edge = half + 0.05 * np.sin(h * 0.42 + i * 2.1) + 0.035 * np.sin(h * 1.13 + i) * np.sign(a)
            top = tall + (0 if tall >= self.high else 3.2 * np.sin(a * 13 + i * 1.7) + 1.8 * np.sin(a * 31 + i))
            thick = np.where(h > self.high - self.rim, 2.4, 0.0)
            far = r - self.wide(h)
            return np.maximum(np.maximum(far - thick, -far - self.wall), np.maximum((np.abs(a) - edge) * 30, np.maximum(-h - 6, h - top)))
        return inside


def big_pot(c):
    k = Grower(c.build('repotted_big_pot', (109, 104, 109), 'the biggest pot there was. It had to be broken to get out what was in it, which is how it is done, and it stands open like a flower with the hammer still leaning on it. In the soil is the print of the roots, '
                       'round and round and round. What left the print would like a bigger one'))
    C = 54
    pot_ = Shards(C, C, 28, 38, 50, 3.4, 9, [(140, 31, 7, 50), (204, 25, 13, 36), (259, 24, 5, 50), (312, 22, 13, 50), (0, 20, 9, 33), (45, 17, 14, 24)])
    ground(k, lambda x, z: math.hypot(x - C, z - C) / 55.5)

    def look(i):
        def skin(x, y, z):
            a, h, r = pot_.place(i, x, y, z, math)
            far = r - pot_.wide(h)
            if abs(a) > math.radians(pot_.pieces[i][1]) - 0.03 or h > pot_.pieces[i][3] - 1.5 and pot_.pieces[i][3] < pot_.high:
                return 'orange_terracotta'
            if far < -pot_.wall + 1.2:
                # The roots have lain against the inside of it for a long time.
                b = a + math.radians(pot_.pieces[i][0])
                line = min(abs(math.sin(b * 9 + math.sin(h * 0.21 + i) * 1.4)), abs(math.sin(h * 0.33 + b * 5 + 1.2 * math.sin(b * 11))))
                return PITH if line < 0.13 else {'packed_mud': 3, 'brown_terracotta': 1}
            if h > pot_.high - pot_.rim:
                return LIP
            return 'terracotta' if int(h) % 16 in (9, 10) else CLAY
        return skin
    for i in range(6):
        k.lump((0, 0, 0, 108, 60, 108), pot_.rule(i), look(i))

    # The floor: soil with the print of the roots, which had gone round until there was no more round to go.
    for x in range(109):
        for z in range(109):
            r, a = math.hypot(x - C, z - C), math.atan2(z - C, x - C)
            if r > 28.4:
                continue
            what = EARTH
            for n, (r0, r1, t0, t1) in enumerate(((8, 24, 0.2, 9.4), (11, 26, 2.3, 10.2), (7, 21, 4.1, 11.5))):
                for turn in range(3):
                    t = a % TAU + turn * TAU
                    if t0 <= t <= t1 and abs(r - (r0 + (r1 - r0) * (t - t0) / (t1 - t0)) - 0.7 * math.sin(t * 5 + n)) < 0.95 - 0.35 * (t - t0) / (t1 - t0):
                        what = PITH if n == 1 else BONE
            if r < 6.6:
                what = CLAY if r > 5.2 else 'terracotta' if r > 3.8 else 'black_concrete'
            elif abs(r - 27.4) < 1.1:
                what = CLAY
            k.set(x, 0, z, what)
    # Roots that broke off when it was lifted out, along the foot of the walls.
    k.dice('roots')
    for q in range(26):
        t = q / 26 * TAU + k.rng.uniform(-0.08, 0.08)
        if abs((math.degrees(t) - 88 + 180) % 360 - 180) < 26:
            continue
        r = 26.0
        line = bend([(C + math.cos(t) * r, 0, C + math.sin(t) * r), (C + math.cos(t + 0.05) * (r - 1.5), k.rng.uniform(2, 5), C + math.sin(t + 0.05) * (r - 1.5)), (C + math.cos(t + 0.16) * (r + 0.6), k.rng.uniform(4, 10), C + math.sin(t + 0.16) * (r + 0.6))], 3, False)
        k.lump(reach_of([(line[0], line[-1], 3, 3)], 2), lambda p: chain_of(p, line, 1.0, 0.55), WHITEBONE, soft=True)

    # The hammer. Its head lies in the corner and its handle leans on the rim.
    foot = (15.5, 8, 93.5)
    ham = Pose(foot, yaw=45, pitch=-15.5, roll=15.5)
    edge = {'polished_deepslate': 5, 'deepslate_tiles': 1}

    def head(p):
        u, v, w = ham.into(p)
        body = cube((u, v, w), 6.4, 6.4, 6.0, 1.2)
        face = np.minimum(cube((u - 9, v, w), 4, 4.6, 4.6, 1.5), cube((u - 13.4, v, w), 2.6, 6.2, 6.2, 1.6))
        t = np.clip((-u - 5) / 13, 0, 1)
        claw = np.maximum(np.maximum(np.abs(v + 6.0 * t ** 2) - 4.6 * (1 - t) - 0.9, np.abs(w) - 5.4 - t * 1.6), np.maximum(u + 5, -u - 17))
        claw = np.maximum(claw, -(np.abs(w) - 1.6 * np.maximum(0, t - 0.25) * 2.2))
        return np.minimum(body, np.minimum(face, claw))
    k.lump((0, 0, 74, 34, 24, 108), head, edge)
    L = 98

    def shaft(p):
        u, v, w = ham.into(p)
        r = np.interp(v, [0, 6, 20, 60, 86, 93, L], [3.6, 4.0, 4.2, 3.7, 4.2, 5.2, 4.4])
        return np.maximum(np.hypot(u, w) - r, np.maximum(-v - 7, v - L))
    k.lump((4, 0, 40, 60, 103, 104), shaft, lambda x, y, z: 'red_concrete' if ham.into((x, y, z))[1] > 66 and int(ham.into((x, y, z))[1]) % 9 > 1 else 'stripped_dark_oak_wood[axis=y]' if ham.into((x, y, z))[1] > 66 else {'stripped_oak_wood[axis=y]': 4, 'oak_planks': 1})

    def along(y):
        """The middle of the handle at a height."""
        lo, hi = 0.0, float(L)
        for _ in range(24):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if ham.out(0, mid, 0)[1] < y else (lo, mid)
        o = ham.out(0, lo, 0)
        return o[0], o[2]

    # the way up: a stair somebody nailed round the handle, off it on to the rim and once round the pot.
    thick = lambda y: float(np.interp(y, [0, 60, 90], [4.4, 3.9, 4.6])) + 2.5  # noqa: E731
    top = ham.out(0, L, 0)
    k.disc(top[0], round(top[1]) + 1, top[2], 5.6, 'spruce_planks')
    q = along(14)
    k.lump((q[0] - 9, 14, q[1] - 9, q[0] + 9, 14, q[1] + 9), lambda p: np.hypot(p[0] - q[0], p[2] - q[1]) - 7.6, 'spruce_planks', soft=True)
    end = around(k, along, thick, 15, round(top[1]) + 1.5, 0.19, lambda y: 0.066, 2.6, 'spruce_slab')
    ty = round(top[1]) + 2
    for q in range(16):
        t = q / 16 * TAU
        x, z = round(top[0] + 5.4 * math.cos(t)), round(top[2] + 5.4 * math.sin(t))
        if math.hypot(x - end[0], z - end[2]) > 3.2 and k.get(x, ty - 1, z):
            k.set(x, ty, z, 'spruce_fence')
    hx, hz = round(top[0]), round(top[2])
    k.loot(hx - 2, ty, hz - 2, 'south', table='repotted_high').set(hx + 2, ty, hz - 3, 'barrel[facing=up]').set(hx + 2, ty + 1, hz - 3, LANTERN)
    k.note(hx + 1, ty, hz + 3, 'At the Wrong End', 'One tap would have done. That is what it says in the book, one tap on the rim and it slides out.', 'We gave it one tap. It slid out. It has been out ever since.', facing='north')
    # From the ground into the head and up on it.
    k.trail([(33, 1, 76), (26, 8, 80), (19.5, 15, 86.5)], 3.0, 'spruce_slab', WOOD, under=(WOOD, 1))
    k.room((4, 4, 80, 28, 11, 108), lambda p: (lambda q: np.maximum(np.abs(q[0] + 0.3) - 5.6, np.abs(q[2]) - 4.4))(Pose((foot[0], 0, foot[2]), yaw=45).into(p)), floor='spruce_planks', wall='spruce_planks')
    k.trail([(30, 1, 93), (23.5, 4, 90.5), (20.5, 4, 91)], 2.6, 'spruce_slab', WOOD)
    k.hole((14, 4, 84, 28, 6, 98), lambda p: (lambda q: np.maximum(np.abs(q[0] - 3.2) - 1.1, np.maximum(q[2] + 3.4, -q[2] - 11)))(Pose((foot[0], 0, foot[2]), yaw=45).into(p)))
    k.bed(14, 4, 95, 'west', 'red').bed(16, 4, 98, 'west', 'white').set(12, 4, 91, 'barrel[facing=up]').set(12, 5, 91, LANTERN).set(20, 4, 96, 'smithing_table').set(19, 4, 98, 'barrel[facing=up]').set(19, 5, 98, LANTERN).loot(13, 4, 93, 'east', kind='barrel')
    k.note(17, 4, 95, 'Inside the Hammer', 'It is the only thing here that is not looking for more room.', facing='north')
    # Planks from piece to piece along the top.
    mid = pot_.wall * -0.5 + 0.8

    def rim(i, a, up=1.4):
        h = pot_.pieces[i][3]
        o = pot_.out(i, a, h, pot_.wide(h) + mid)
        return o[0], o[1] + up, o[2]
    walk = [rim(0, a) for a in (-6, 6, 18, 27)] + [rim(1, a) for a in (-19, -8, 4, 16)] + [rim(2, a) for a in (-20, -8, 6, 18)] + [rim(3, a) for a in (-17, -4, 9)]
    k.trail(walk, 3.0, 'spruce_slab', WOOD, clear=3)
    q = along(walk[0][1])
    k.trail([(q[0], walk[0][1], q[1]), walk[0]], 3.0, 'spruce_slab', WOOD, clear=3)
    x, y, z = (round(v) for v in walk[-1])
    k.fill(x - 1, y - 1, z - 1, x + 1, y - 1, z + 1, WOOD).loot(x + 1, y, z - 1, 'west')
    k.set(x + 1, y, z, 'barrel[facing=up]').set(x + 1, y + 1, z, LANTERN)
    x, y, z = (round(v) for v in walk[9])
    k.note(x, y, z - 1, 'From the Rim', 'It was looking at the hole it left. We could see that from up here.', 'We have measured it since, from where it stands. It has grown by a rim.', facing='south')
    # The piece of the rim that fell in the gate lies on two others. The way down is under it.
    G = 88
    for s_ in (-1, 1):
        k.lump((C + s_ * 7 - 4, 0, G - 5, C + s_ * 7 + 4, 12, G + 5), lambda p: np.maximum(cube((p[0] - C - s_ * 7.6, p[1] - 4, p[2] - G), 2.6, 5.4 + (s_ > 0), 3.6, 0.8), p[1] - 8.4 - 0.5 * np.sin(p[0] * 1.9 + p[2])), CLAY)
    k.lump((C - 14, 7, G - 7, C + 14, 18, G + 7), lambda p: np.maximum(np.abs(np.hypot(p[0] - C, p[2] - G + 34) - 34) - 3.2, np.maximum(np.abs(p[1] - 11.6 - (p[0] - C) * 0.06) - 3.4, np.abs(p[0] - C) - 11.5 - 0.8 * np.sin(p[1] * 1.7))), lambda x, y, z: 'orange_terracotta' if abs(x - C) > 10.4 else LIP)
    k.fill(C - 4, 0, G - 6, C + 4, 0, G + 8, CLAY)
    # What it says on the label. It has been stuck in beside the gate.
    k.fill(90, 1, 98, 91, 30, 98, ENAMEL)
    for j, text in enumerate(('TOO', 'SMALL')):
        tag(k, text, 90, 30 - j * 7, 98, 'south')
    k.dice('sherds')
    for q in range(34):
        t, r = k.rng.random() * TAU, k.rng.uniform(44, 53)
        x, z = C + math.cos(t) * r, C + math.sin(t) * r
        if k.empty(x, 1, z) and k.get(x, 0, z):
            k.lump((x - 4, 0, z - 4, x + 4, 6, z + 4), lambda p: np.maximum(np.abs((p[0] - x) * math.cos(t) + (p[2] - z) * math.sin(t) + (p[1] - 1) * 0.5) - 0.7, np.sqrt((p[0] - x) ** 2 + (p[1] * 1.2) ** 2 + (p[2] - z) ** 2) - k.rng.uniform(1.6, 3.6)), CLAY, soft=True)
    for i, a in ((0, -24), (0, 24), (1, -14), (1, 15), (2, -16), (2, 14), (3, -12), (3, 12), (4, -12), (4, 11), (5, 0)):
        o = pot_.out(i, a, 7, pot_.wide(7) - pot_.wall - 1.4)
        x, y, z = (round(v) for v in o)
        k.set(x, 1, z, 'cobblestone_wall').set(x, 2, z, LANTERN) if k.empty(x, 1, z) else None
    k.loot(C - 24, 1, C - 8, 'east').loot(C + 22, 1, C - 12, 'west')
    k.note(C + 8, 1, 82, 'Pot Log', 'It came out whole, in the shape of the pot, and stood up. We think it was looking at the hole it left. We think it is going to want a bigger one.',
           'Do not stand in the hole. Do not stand at the rim. The ground is not as deep as it looks, and then it is.', facing='north')
    k.lair((C, 1, C), (C, 1, G))
    return k.finish(ground=SOIL)


# the stone over the glass

HUSK = {'packed_mud': 5, 'brown_mushroom_block': 2, 'stripped_spruce_wood[axis=y]': 1}


def leaf(k, foot, tip, wide, droop, mid=1.3, block=WHITEBONE, vein=KNUCKLE):
    """A leaf from its foot to its tip, wide in the middle and hanging a little at the edges, with a rib down the middle and veins off it."""
    d = [tip[i] - foot[i] for i in range(3)]
    n = math.sqrt(d[0] ** 2 + d[2] ** 2)
    f, s = (d[0] / n, d[2] / n), (-d[2] / n, d[0] / n)
    box = (min(foot[0], tip[0]) - wide, min(foot[1], tip[1]) - droop - 3, min(foot[2], tip[2]) - wide, max(foot[0], tip[0]) + wide, max(foot[1], tip[1]) + droop + 6, max(foot[2], tip[2]) + wide)

    def at(x, y, z, m):
        a, b = ((x - foot[0]) * f[0] + (z - foot[2]) * f[1]) / n, (x - foot[0]) * s[0] + (z - foot[2]) * s[1]
        return a, b, y - (foot[1] + d[1] * a + math.pi * droop * 0.45 * a * (1 - a)) + droop * (abs(b) / wide if m is math else np.abs(b) / wide) ** 1.6

    def rule(p):
        a, b, h = at(*p, np)
        edge = wide * np.sin(np.clip(a, 0, 1) * math.pi) ** 0.72 * (1 - 0.25 * np.clip(a, 0, 1))
        return np.maximum(np.maximum(np.abs(b) - edge, np.abs(h) - 0.75), np.maximum(-a, a - 1) * n)

    def look(x, y, z):
        a, b, h = at(x, y, z, math)
        return vein if abs(b) < 0.9 or abs((a * n - abs(b) * 0.9) % 6) < 1.0 else block
    k.lump(box, rule, look)
    k.lump(box, lambda p: (lambda a, b, h: np.maximum(np.sqrt(b ** 2 + (h + 0.6) ** 2) - mid * (1.25 - np.clip(a, 0, 1)), np.maximum(-a, a - 1) * n))(*at(*p, np)), vein)
    return k


def the_seed(c):
    k = Grower(c.build('repotted_the_seed', (109, 112, 88), 'the one seed from the marrow, on three sticks over a glass of water, the way one does it with the stone of a fruit. It has taken. The label it came with leans on the glass and is the stair. '
                       'Whoever gets as far as the kernel finds out what it dreams of'))
    X, Z, RIM = 31, 44, 50
    ground(k, oval(54, Z, 56, 44, 3.0))
    k.disc(X, 0, Z, 30, {'packed_mud': 5, 'stripped_oak_wood[axis=x]': 1}).disc(X, 0, Z, 30, 'brown_terracotta', inner=29)
    wide = lambda y: 22.0 + 3.6 * y / RIM  # noqa: E731

    def glass(x, y, z):
        a = math.atan2(z - Z, x - X)
        return 'white_stained_glass' if y > RIM - 2 or y < 5 or (a / TAU * 12) % 1 < 0.13 and y > 8 else 'glass'
    k.lump((X - 27, 1, Z - 27, X + 27, RIM, Z + 27), lambda p: np.hypot(p[0] - X, p[2] - Z) - wide(p[1]), glass)
    k.hole((X - 27, 6, Z - 27, X + 27, RIM, Z + 27), lambda p: np.hypot(p[0] - X, p[2] - Z) - wide(p[1]) + 1.7)
    W = 49
    k.lump((X - 27, 6, Z - 27, X + 27, W, Z + 27), lambda p: np.hypot(p[0] - X, p[2] - Z) - wide(p[1]) + 1.7, 'water')
    # The stone, with its skin coming off in flakes, and the split at the top.
    SY, A, B = 60, 16.6, 19.4

    def stone(p):
        y = p[1] - SY
        return (np.sqrt((np.hypot(p[0] - X, p[2] - Z) / (A - y * 0.10)) ** 2 + (y / B) ** 2) - 1) * A
    k.lump((X - 21, SY - 21, Z - 21, X + 21, SY + 21, Z + 21), stone, HUSK)
    k.lump((X - 21, SY - 21, Z - 21, X + 21, SY + 21, Z + 21), lambda p: np.maximum(np.maximum(stone(p) - 1.1, -stone(p) - 0.2), 0.42 - noise(p[0], p[1] * 0.6, p[2], 2.2)), {'stripped_dark_oak_wood[axis=y]': 2, 'brown_terracotta': 1}, soft=True)
    split = lambda p: np.abs(p[0] - X - 1.5 * np.sin(p[1] * 0.45)) - np.maximum(0, p[1] - SY - 3) * 0.17  # noqa: E731
    k.lump((X - 8, SY + 2, Z - 20, X + 8, SY + 21, Z + 20), lambda p: np.maximum(np.maximum(stone(p), -stone(p) - 1.2), split(p)), 'smooth_sandstone')
    # Three sticks that rest on the rim.
    ends = []
    for t in (12, 130, 252):
        c_, s_ = math.cos(math.radians(t)), math.sin(math.radians(t))
        a, b = (X + c_ * 12, SY - 4.4, Z + s_ * 12), (X + c_ * 34, RIM - 0.4, Z + s_ * 34)
        k.lump(reach_of([(a, b, 3, 3)]), lambda p: bar(p, a, b, 2.2), {'stripped_birch_wood[axis=x]': 3, PALE: 2})
        q = (b[0] + c_ * 6, b[1] - 1.3, b[2] + s_ * 6)
        k.lump(reach_of([(b, q, 3, 3)]), lambda p: bar(p, b, q, 2.1, 0.5), PALE)
        ends.append((a, b, c_, s_))
    # What it has let down into the water.
    k.dice('roots')
    knot = (X + 7, 17, Z + 6)
    for q in range(9):
        t = q / 9 * TAU + 0.3
        r = k.rng.uniform(8, 17)
        low = k.rng.uniform(8, 16)
        line = bend([(X + math.cos(t) * 4, SY - 17, Z + math.sin(t) * 4), (X + math.cos(t) * r * 0.8, SY - 27, Z + math.sin(t) * r * 0.8), (X + math.cos(t + 0.5) * r, 24, Z + math.sin(t + 0.5) * r), (X + math.cos(t + 1.3) * r * 1.05, low, Z + math.sin(t + 1.3) * r * 1.05), (X + math.cos(t + 2.4) * (r + 2), 7.5, Z + math.sin(t + 2.4) * (r + 2))], 5, False)
        k.lump(reach_of([(line[i], line[i + 1], 3, 3) for i in range(len(line) - 1)]), lambda p: chain_of(p, line, 2.0, 0.7), WHITEBONE)
        for i in range(3, len(line) - 3, 4):
            k.ball(*line[i], 1.9 - i * 0.05, KNUCKLE)
    line = bend([(X + 1, SY - 17, Z), (X + 3, 34, Z + 3), knot], 6, False)
    k.lump(reach_of([(line[0], line[-1], 5, 5)]), lambda p: chain_of(p, line, 2.6, 1.8), WHITEBONE)
    k.lump((knot[0] - 9, 7, knot[2] - 9, knot[0] + 9, 28, knot[2] + 9), lambda p: egg((p[0] - knot[0], p[1] - knot[1], p[2] - knot[2]), 7, 7.6, 7), WHITEBONE)
    k.hole((knot[0] - 9, 12, knot[2] - 9, knot[0] + 9, 28, knot[2] + 9), lambda p: egg((p[0] - knot[0], p[1] - knot[1], p[2] - knot[2]), 5.4, 6, 5.4))
    k.lump((knot[0] - 9, 7, knot[2] - 9, knot[0] + 9, 13, knot[2] + 9), lambda p: np.maximum(egg((p[0] - knot[0], p[1] - knot[1], p[2] - knot[2]), 5.4, 6, 5.4), p[1] - 12.5), KNUCKLE)
    k.fill(knot[0] - 1, 7, knot[2] - 1, knot[0] + 1, 12, knot[2] + 1, 'water')
    # What it has let up: a stem, two seed leaves and the first of the real ones, still shut.
    T0, T1 = SY + 15, 101
    k.lump((X - 5, T0, Z - 5, X + 5, T1 + 4, Z + 5), lambda p: np.hypot(p[0] - X, p[2] - Z) - np.interp(p[1], [T0, T0 + 6, T1 - 3, T1 + 4], [4.4, 3.4, 3.0, 1.2]), WHITEBONE)
    leaf(k, (X + 2, 93, Z + 1), (X + 36, 99, Z + 13), 12.0, 3.0)
    leaf(k, (X - 2, 93, Z - 1), (X - 30, 101, Z - 11), 12.0, 3.0)
    k.lump((X - 5, T1, Z - 5, X + 5, 111, Z + 5), lambda p: egg((p[0] - X, p[1] - 105, p[2] - Z), 3.2, 5.6, 3.2), BUD)

    # the label leans on the rim and one goes up beside what it says.
    F0, F1 = X + 27, X + 77
    for i in range(1, 51):
        x = F1 - i
        for z in range(Z - 7, Z + 8):
            step = -6 <= z - Z <= -4
            k.fill(x, max(1, i - 2), z, x, i - 1, z, ENAMEL).set(x, i, z, 'smooth_quartz_stairs[facing=west]' if step else ENAMEL if abs(z - Z) < 7 else 'light_gray_concrete')
    lit, long = pixels('WEEKLY')
    for i in range(long):
        for q in range(5):
            if (i, q) in lit:
                for u in range(2):
                    for v in range(2):
                        x = F0 + 2 + 2 * i + u
                        k.set(x, F1 - x, Z - 3 + 2 * q + v, 'black_concrete')
    # Round the rim and out on a stick, which is as wide as one is brave.
    for t in range(-60, 61):
        for q in range(9):
            k.set(X + (23.6 + q * 0.4) * math.cos(math.radians(t * 0.8)), RIM, Z + (23.6 + q * 0.4) * math.sin(math.radians(t * 0.8)), PALE)
    a, b, c_, s_ = ends[0]
    k.trail([(X + 25.6 * math.cos(math.radians(-10)), RIM + 1, Z + 25.6 * math.sin(math.radians(-10))), (X + 25.4, RIM + 2.4, Z + 1), (X + c_ * 23, RIM + 4.6, Z + s_ * 23), (X + c_ * 11, SY - 3, Z + s_ * 11)], 1.6, 'birch_slab', PALE)
    # In the stone: the party that looks after it lives round the kernel.
    F = SY - 4
    inner = lambda p: stone(p) + 2.0  # noqa: E731
    k.room((X - 18, F + 1, Z - 18, X + 18, F + 9, Z + 18), inner, floor=PALE, wall={'smooth_sandstone': 3, 'birch_planks': 1}, roof=PALE)
    KR = 8.6
    kern = lambda p: np.sqrt((p[0] - X) ** 2 + (p[1] - F - 4.5) ** 2 * 0.8 + (p[2] - Z) ** 2) - KR  # noqa: E731
    k.lump((X - 10, F + 1, Z - 10, X + 10, F + 9, Z + 10), kern, {'stripped_pale_oak_wood[axis=y]': 3, 'smooth_quartz': 1})
    k.room((X - 14, F + 11, Z - 14, X + 14, F + 18, Z + 14), lambda p: np.maximum(inner(p), p[1] - F - 18), floor=PALE, wall={'smooth_sandstone': 3, 'birch_planks': 1})
    k.lump((X - 4, F + 10, Z - 4, X + 4, F + 24, Z + 4), lambda p: np.hypot(p[0] - X, p[2] - Z) - 3.2, WHITEBONE)
    x = round(X + c_ * 15)
    k.cut(x - 5, F + 1, Z + 2, x + 4, F + 3, Z + 4)
    # Beds, a table and their books in the round; a ladder at the far side.
    for n, (dx, dz, way, colour) in enumerate(((-11, 4, 'west', 'red'), (-11, 7, 'west', 'white'), (-9, -9, 'west', 'orange'), (-6, 11, 'south', 'light_gray'))):
        k.bed(X + dx, F + 1, Z + dz, way, colour)
    k.set(X - 12, F + 1, Z + 1, 'barrel[facing=up]').set(X - 12, F + 2, Z + 1, LANTERN).shelves(X - 4, F + 1, Z - 14, 'south', 8, 3).set(X + 5, F + 1, Z - 12, 'barrel[facing=up]').set(X + 5, F + 2, Z - 12, LANTERN)
    k.table(X + 4, F + 1, Z + 10, 3, 2, 'birch', ('candle[candles=3,lit=true]', 'flower_pot'), 'birch_stairs').set(X + 11, F + 1, Z - 6, 'crafting_table').set(X + 11, F + 1, Z - 7, 'smoker[facing=west,lit=true]').set(X + 11, F + 1, Z - 5, 'barrel[facing=up]').set(X + 11, F + 2, Z - 5, LANTERN)
    k.note(X + 10, F + 1, Z + 7, 'Germination Book', 'Day 1. Three sticks, one glass, water up to a third of it. That is how everybody does it.',
           'Day 9. It has split.', 'Day 10. We have moved in. It is warm, and somebody ought to be there when it wakes up.', facing='west')
    k.loot(X - 13, F + 1, Z - 5, 'east')
    k.climb(X - 11, Z - 3, F + 1, F + 10, 'east', 'stripped_birch_wood[axis=y]')
    # Upstairs one stands on the kernel. There is a hatch in it, and a ladder up the stem.
    G = F + 11
    k.climb(X + 1, Z, G, 95, 'east', WHITEBONE)
    k.cut(X + 1, G, Z, X + 4, G + 1, Z).cut(X + 1, 96, Z, X + 4, 98, Z)
    k.set(X + 6, G, Z + 5, 'barrel[facing=up]').set(X + 6, G + 1, Z + 5, LANTERN).set(X - 6, G, Z - 5, 'barrel[facing=up]').set(X - 6, G + 1, Z - 5, LANTERN).crates(X + 5, G, Z - 7, 5, spread=2)
    k.note(X - 6, G, Z + 5, 'On the Kernel', 'It is hollow. One can hear that. When one lays an ear to it there is traffic, a long way down, and rain on a window.',
           'There is a lid. We have not opened it. It is asleep in there.', facing='north')
    k.climb(X - 5, Z + 3, F + 3, F + 10, 'south', 'stripped_pale_oak_wood[axis=y]')
    # Inside it is the window it comes from, in the size it was, with the plant that somebody left on the sill.
    k.hole((X - 7, F + 3, Z - 6, X + 7, F + 8, Z + 6), lambda p: np.maximum(np.abs(p[0] - X) - 5.4, np.abs(p[2] - Z) - 4.4))
    k.fill(X - 5, F + 2, Z - 4, X + 5, F + 2, Z + 4, 'oak_planks').fill(X - 5, F + 9, Z - 4, X + 5, F + 9, Z + 4, 'white_concrete')
    k.fill(X - 6, F + 3, Z - 5, X + 6, F + 8, Z - 5, 'white_terracotta').fill(X - 6, F + 3, Z + 5, X + 6, F + 8, Z + 5, 'white_terracotta').fill(X - 6, F + 3, Z - 4, X - 6, F + 8, Z + 4, 'white_terracotta').fill(X + 6, F + 3, Z - 4, X + 6, F + 8, Z + 4, 'white_terracotta')
    k.fill(X - 3, F + 5, Z - 5, X + 3, F + 8, Z - 5, 'glass').fill(X - 3, F + 5, Z - 6, X + 3, F + 8, Z - 6, 'light_blue_concrete').fill(X - 3, F + 5, Z - 6, X + 3, F + 5, Z - 6, 'moss_block').set(X - 2, F + 6, Z - 6, 'oak_leaves[persistent=true]').set(X + 1, F + 6, Z - 6, 'bricks').set(X + 2, F + 6, Z - 6, 'bricks').set(X + 1, F + 7, Z - 6, 'red_nether_bricks').set(X + 2, F + 7, Z - 6, 'red_nether_bricks').set(X - 2, F + 8, Z - 6, 'white_wool').set(X - 1, F + 8, Z - 6, 'white_wool')
    k.fill(X - 4, F + 4, Z - 4, X + 4, F + 4, Z - 4, 'smooth_quartz_slab[type=top]').set(X, F + 5, Z - 4, 'potted_fern').set(X - 2, F + 5, Z - 4, 'potted_azure_bluet').set(X + 3, F + 5, Z - 4, 'candle[candles=1,lit=true]')
    for x in (X - 4, X + 4):
        k.fill(x, F + 6, Z - 4, x, F + 8, Z - 4, 'yellow_wool')
    k.rug(X - 2, Z - 1, X + 2, Z + 2, F + 3, 'light_gray', 'white').chair(X + 1, F + 3, Z - 2, 'south', 'oak_stairs').loot(X + 4, F + 3, Z + 2, 'west', table='repotted_high').set(X + 4, F + 3, Z + 4, 'water_cauldron[level=2]').set(X + 4, F + 3, Z + 3, 'barrel[facing=up]').set(X + 4, F + 4, Z + 3, LANTERN)
    k.note(X - 4, F + 3, Z - 2, 'What It Dreams Of', 'A window. Rain, and a street with one car in it. A plant on a sill in a pot that is large enough.', 'The soil is damp. Somebody has watered it today.', facing='east')
    # The knot on the root is full of breath. One has to swim for it.
    k.loot(knot[0] + 3, 13, knot[2], 'west', kind='barrel').set(knot[0] - 3, 13, knot[2] + 2, 'sea_lantern')
    k.note(knot[0], 13, knot[2] + 4, 'Held Breath', 'There is air in here. It is not ours. It has been breathed before and it has been kept for somebody.', facing='north')
    # On the leaf, for whoever goes all the way.
    k.trail([(X + 3, 96, Z), (X + 12, 98, Z + 4), (X + 24, 101, Z + 9)], 3.2, 'smooth_quartz_slab', 'smooth_quartz')
    k.fill(X + 19, 100, Z + 5, X + 25, 100, Z + 11, 'smooth_quartz').cut(X + 19, 101, Z + 5, X + 25, 103, Z + 11).chair(X + 22, 101, Z + 9, 'south', 'birch_stairs').note(X + 23, 101, Z + 7, 'The First Leaf', 'It turned while we were asleep. It is turned to us now. There is nobody else here.', facing='south')
    # The trowel is on the far side of the glass.
    blade = Pose((15, 4, 16), yaw=20, pitch=80, roll=0)
    k.lump((0, 0, 0, 44, 14, 40), lambda p: (lambda q: np.minimum(np.maximum(np.maximum(np.abs(q[2] - 0.09 * q[0] ** 2 / 2) - 0.8, np.abs(q[0]) - 5.6 * np.clip((q[1] + 14) / 9, 0, 1)), np.abs(q[1] + 1) - 13), np.minimum(rod(q, (0, 11, 0), (0, 17, 1.5), 1.0), rod(q, (0, 17, 1.5), (0, 27, 1.5), 1.9, 2.3))))(blade.into(p)), lambda x, y, z: 'red_concrete' if blade.into((x, y, z))[1] > 16.6 else TIN)
    k.note(72, 1, 62, 'Subject Record', 'Copy F-6. Subject: one seed found in the marrow of E-6. Species as A-6.',
           'It is the same plant. We have the label from the first one. Water weekly. Do not move. We have done neither, and it has done everything else.',
           'The trowel on the far side of the glass is the trowel from the first pot. Nobody carried it here.', facing='south')
    k.loot(8, 1, 76, 'north', kind='barrel')
    k.zone('subject', 66, 1, 64, 66, 1, 64)
    return k.finish(ground=SOIL)


# the bed of soil

QUILT = ('red_wool', 'white_wool', 'orange_terracotta', 'red_terracotta', 'light_gray_wool', 'brown_terracotta', 'white_terracotta')


def patch(x, y, z):
    """A quilt out of whatever was left: squares of seven with a pale seam."""
    if x % 7 == 0 or z % 7 == 0:
        return 'white_wool' if (x + z) % 3 else 'light_gray_wool'
    return QUILT[(x // 7 * 3 + z // 7 * 5) % len(QUILT)]


def fiddle(k, x, y, z, high, turn, r=5.0):
    """A shoot that is still rolled up. It leans the way turn says, in turns, and has a bud in the eye of it."""
    c_, s_ = math.cos(turn * TAU), math.sin(turn * TAU)
    flat = [(high * 0.30 * (i / 6) ** 2, high * i / 6) for i in range(7)]
    mid = flat[-1][0] + r, flat[-1][1]
    for i in range(1, 17):
        a, q = math.pi - i / 16 * TAU * 1.4, r * (1 - 0.72 * i / 16)
        flat.append((mid[0] + q * math.cos(a), mid[1] + q * math.sin(a)))
    line = [(x + c_ * u, y + v, z + s_ * u) for u, v in flat]
    k.lump(reach_of([(line[i], line[i + 1], 3, 3) for i in range(len(line) - 1)]), lambda p: chain_of(p, line, 2.1, 0.9), WHITEBONE)
    k.ball(x + c_ * mid[0], y + mid[1], z + s_ * mid[0], 1.7, BUD)
    return k


def ring_soil(c):
    k = Grower(c.build('repotted_ring_soil', (107, 68, 107), 'the biggest bed of soil they had, so it got a head end, a foot end, pillows and a quilt. There are feet in it. Whoever follows the legs up comes to the ring and that is '
                       'where they stop. Up over the pillow and down behind it lies the tooth that was put there for a coin'))
    HX, FX, Z0, Z1, TOP, Z = 5, 100, 13, 75, 24, 44
    ground(k, oval(53, 55, 56, 54, 3.0))
    k.lump((8, 10, 12, 98, TOP, 76), lambda p: cube((p[0] - 53, p[1] - 17.4, p[2] - Z), 45.4, 7.0, 30.4, 2.2),
           lambda x, y, z: BED if y >= TOP - 1 and abs(z - Z) < 29 else 'light_gray_wool' if x % 9 == 4 or y == 17 else 'white_wool')

    # The brass. A head end one can see from the next bed and a foot end to lean on.
    def board(x, h, more, knob, low):
        for z in (Z0, Z1):
            k.lump((x - 4, 0, z - 4, x + 4, h + knob * 2 + 2, z + 4), lambda p: np.minimum(bar(p, (x, 0, z), (x, h, z), 2.3), np.minimum(egg((p[0] - x, p[1] - h - knob + 0.5, p[2] - z), knob, knob, knob), egg((p[0] - x, p[1] - 1.6, p[2] - z), 3.6, 2.4, 3.6))), BRASS)
        line = bend([(x, h - 3, Z0), (x, h + more * 0.55, Z0 + 9), (x, h + more, Z), (x, h + more * 0.55, Z1 - 9), (x, h - 3, Z1)], 6, False)
        k.lump((x - 4, h - 7, Z0 - 2, x + 4, h + more + 3, Z1 + 2), lambda p: chain_of(p, line, 1.9), BRASS)
        k.lump((x - 3, low - 3, Z0, x + 3, low + 3, Z1), lambda p: bar(p, (x, low, Z0), (x, low, Z1), 1.5), BRASS)
        tops = {round(q[2]): q[1] for q in line}
        for z in range(Z0 + 8, Z1 - 3, 9):
            top = min(tops.items(), key=lambda q: abs(q[0] - z))[1]
            k.lump((x - 3, low, z - 3, x + 3, top + 1, z + 3), lambda p: np.minimum(bar(p, (x, low, z), (x, top, z), 0.9), egg((p[0] - x, p[1] - (low * 0.42 + top * 0.58), p[2] - z), 2.0, 2.6, 2.0)), BRASS)
    board(HX, 43, 17, 5.0, 26)
    board(FX, 25, 9, 4.2, 27)
    for z in (Z0, Z1):
        k.lump((HX, 6, z - 3, FX, 12, z + 3), lambda p: bar(p, (HX, 9, z), (FX, 9, z), 1.8), BRASS)

    # Two pillows against the head end. There is room behind them.
    co, si = math.cos(math.radians(43)), math.sin(math.radians(43))
    for z in (29, 59):
        def lies(p):
            dx, dy, w = p[0] - 17.5, p[1] - 34.5, np.abs(p[2] - z) / 14.3
            u, v = np.abs(dx * co - dy * si) / 12.2, dx * si + dy * co
            return np.abs(v) - 5.3 * np.sqrt(np.maximum(0, (1 - np.minimum(u, 1) ** 4) * (1 - np.minimum(w, 1) ** 4))) + np.maximum(0, np.maximum(u, w) - 1) * 40
        k.lump((4, TOP + 1, z - 15, 32, 52, z + 15), lies, lambda x, y, q: 'light_gray_wool' if (q - z) % 5 == 0 else 'white_wool')
    seam = lambda p: (p[0] - 17.5) * si + (p[1] - 34.5) * co  # noqa: E731
    k.lump((7, TOP + 1, 42, 28, 48, 46), lambda p: np.abs(seam(p) + 0.5) - 1.6, 'white_wool', soft=True)
    for z in (15, 73):
        k.lump((6, TOP + 1, z - 1, 28, 46, z), lambda p: seam(p), 'light_gray_wool', soft=True)

    # The quilt, over a pair of legs that nobody can find the rest of.
    LEGS = (33, 55)

    def over(x, z, m=math):
        s_ = min(1.0, max(0.0, (x - 60) / 8)) if m is math else np.clip((x - 60) / 8, 0, 1)
        return TOP + 1.6 + sum(8.6 * m.exp(-((z - q) / 5.8) ** 2) for q in LEGS) * s_ + 0.5 * m.sin(x * 0.5 + z * 0.21)
    k.lump((62, TOP + 1, Z0, 91, 38, Z1), lambda p: np.maximum(p[1] - over(p[0], p[2], np), np.abs(p[2] - Z) - 30.4), patch)
    k.lump((62, 9, Z0 - 3, 91, TOP + 3, Z1 + 3), lambda p: np.maximum(np.abs(np.abs(p[2] - Z) - 31.4 - 0.6 * np.sin(p[0] * 0.8)) - 1.1, 11.5 + 2.2 * np.sin(p[0] * 0.33) - p[1]), patch)
    k.lump((60, TOP + 1, Z0 - 2, 66, 37, Z1 + 2), lambda p: np.maximum(np.abs(p[0] - 63.0) - 2.6, p[1] - over(p[0] + 2, p[2], np) - 1.0), 'white_wool')
    for z in LEGS:
        side = 1 if z < Z else -1
        o = 91.5
        k.lump((82, TOP + 1, z - 12, 99, 56, z + 12), lambda p: fuse(fuse(egg((p[0] - o + 1, p[1] - 31, p[2] - z), 6.0, 6.2, 5.8), egg((p[0] - o - 0.5, p[1] - 45, p[2] - z), 3.9, 7.0, 7.8), 6.0), rod(p, (80, 30, z), (o, 32, z), 5.2), 3.0), WHITEBONE)
        for dz, h, r in ((-6.0, 56.5, 3.2), (-1.6, 56.0, 2.2), (2.0, 54.6, 2.1), (5.2, 52.8, 2.0), (7.9, 50.4, 1.8)):
            a, b = (o + 0.5, 46, z + dz * side * 0.85), (o + 1.6, h, z + dz * side * 1.08)
            k.lump(reach_of([(a, b, r, r)]), lambda p: rod(p, a, b, r * 0.92, r), WHITEBONE)
            k.lump((o - 5, h - 2.6, b[2] - 3.6, o + 2, h + 3, b[2] + 3.6), lambda p: np.maximum(egg((p[0] - b[0] + r * 0.8, p[1] - b[1] - 0.5, p[2] - b[2]), 1.7, 2.3, r * 0.75), p[0] - b[0] + 0.2), 'red_concrete')

    # The ring. Everything that is up leans away from it.
    k.disc(48, TOP, Z, 11, {'calcite': 3, 'smooth_quartz': 1}).disc(48, TOP, Z, 11, KNUCKLE, inner=9.8)
    k.disc(48, TOP, Z, 5, 'smooth_quartz', inner=4.0)
    for x, z, h, t in ((36, 24, 15, -0.31), (57, 22, 11, -0.2), (37, 66, 12, 0.33), (57, 68, 16, 0.2), (31, 45, 9, 0.5)):
        fiddle(k, x, TOP + 1, z, h, t, 4.6 if h > 11 else 3.8)
    tag(k, 'ASLEEP', 45, TOP + 1, 71, 'south')
    k.zone('thin', 46, TOP + 1, Z - 2, 50, TOP + 7, Z + 2)
    k.note(39, TOP + 1, 52, 'Bed Note', 'Nothing will root in the ring. We tried a seed. It lay there a week and did not so much as split.',
           'There is somebody in the bed. We found the feet and we followed the legs up as far as the ring. That is where they stop. The rest of it must be on the other side.', facing='west')
    k.loot(56, TOP + 1, 36, 'west', kind='barrel')

    # A corner of the quilt has slipped off. It is the way up.
    marks = [(97, 1, 104), (72, TOP + 2.5, 77), (66, TOP + 2.5, 72), (58, TOP + 1, 66)]

    def slip(p):
        dx, dz = 97 - 72, 104 - 77
        n = math.hypot(dx, dz)
        a, b = ((p[0] - 72) * dx + (p[2] - 77) * dz) / n, ((p[2] - 77) * dx - (p[0] - 72) * dz) / n
        h = TOP + 1.2 - (TOP + 1.2) * np.clip(a / n, 0, 1)
        return np.maximum(np.maximum(np.abs(p[1] - h - 0.7 * np.sin(b * 0.9) * (np.abs(b) > 2.5)) - 1.1, np.abs(b) - 9 - 2 * np.sin(a * 0.25)), np.maximum(-a, a - n))
    k.lump((55, 1, 68, 106, TOP + 3, 106), slip, patch, soft=True)
    k.trail(marks, 4.2, 'smooth_quartz_slab', 'white_wool', under=('white_wool', 1))

    # Up over the near pillow and down behind it.
    k.trail([(38, TOP + 1, 58), (28.5, 32.5, 54), (15, 45, 68), (11, 45, 69)], 3.2, 'smooth_quartz_slab', 'white_wool', under=('white_wool', 2))
    k.climb(9, 69, TOP + 1, 44, 'east', BRASS, clear=3)
    k.cut(10, 45, 68, 12, 47, 70)
    tooth = lambda p: np.minimum(cube((p[0] - 11, p[1] - 31, p[2] - 33), 3.0, 2.6, 3.4, 1.6), np.minimum(rod(p, (11, 31, 31), (10.6, 24, 30.4), 1.7, 0.8), rod(p, (11, 31, 35), (11.4, 24, 35.8), 1.7, 0.8)))  # noqa: E731
    k.lump((6, TOP + 1, 28, 16, 35, 38), tooth, {'white_concrete': 3, 'smooth_quartz': 1})
    k.loot(9, TOP + 1, 26, 'south', table='repotted_high').note(12, TOP + 1, 39, 'Under the Pillow', 'One puts a tooth under the pillow and in the morning there is a coin. Everybody knows that. We put one there on the first night.',
                                                               'In the morning there was no coin. The tooth had roots.', facing='south')
    k.bed(9, TOP + 1, 58, 'west', 'red').bed(9, TOP + 1, 62, 'west', 'light_gray').crates(12, TOP + 1, 51, 4, spread=2).set(9, TOP + 1, 60, 'barrel[facing=up]').set(9, TOP + 2, 60, LANTERN).set(9, TOP + 1, 48, 'barrel[facing=up]').set(9, TOP + 2, 48, LANTERN).rug(9, 40, 12, 46, TOP + 1, 'red', 'white')
    k.set(9, TOP + 1, 22, 'barrel[facing=up]').set(9, TOP + 2, 22, LANTERN)

    # Under the bed. The only real pot of the lot.
    k.vessel(30, 1, 32, [(0, 5.5), (2, 7), (6, 7.4), (7, 8.0)], lambda x, y, z: BLUE if y == 8 else ENAMEL, wall=1.4, bottom=1)
    k.fill(22, 3, 31, 23, 3, 33, 'air').fill(22, 2, 31, 23, 2, 33, ENAMEL)
    k.crates(44, 1, 40, 6, spread=3).crates(66, 1, 52, 5, spread=3).crates(84, 1, 26, 4, spread=2)
    k.loot(70, 1, 34, 'south', kind='barrel').note(64, 1, 40, 'Under the Bed', 'We looked. There is nobody under it. We look every evening now, because it is the first thing the feet ask.', facing='south')
    for x in range(20, 96, 15):
        for z in (26, 44, 62):
            k.set(x, 10, z, HANGING)

    # And in front of it, side by side, what it put on when it still got up.
    for x, room in ((25, True), (38, False)):
        felt = {'red_wool': 5, 'red_concrete': 1}
        sole = lambda p: np.sqrt(((p[0] - x) / 5.6) ** 2 + (np.abs(p[2] - 94) / 11.4) ** 3) - 1  # noqa: E731
        k.lump((x - 7, 1, 82, x + 7, 1, 106), lambda p: sole(p), lambda a, b, q: 'brown_terracotta' if abs(a - x) > 3 or q > 103 or q < 84 else 'white_wool')
        dome = lambda p, m: np.sqrt(((p[0] - x) / (5.7 - m)) ** 2 + ((p[1] - 1) / (8.6 - m)) ** 2 + (np.maximum(0, p[2] - 94) / (11.6 - m)) ** 2) - 1  # noqa: E731
        k.lump((x - 7, 2, 90, x + 7, 11, 106), lambda p: dome(p, 0), felt).hole((x - 7, 2, 88, x + 7, 11, 106), lambda p: dome(p, 1.3))
        k.lump((x - 7, 2, 88, x + 7, 11, 91), lambda p: np.maximum(np.abs(dome(p, 0.4)) - 0.2, 0 * p[1]), {'white_wool': 3, 'light_gray_wool': 1})
        k.hole((x - 3, 2, 82, x + 3, 5, 92), lambda p: np.abs(p[0] - x) - 3)
        if room:
            k.bed(x - 2, 2, 98, 'south', 'orange').set(x + 3, 2, 97, 'barrel[facing=up]').set(x + 3, 3, 97, LANTERN).loot(x + 1, 2, 101, 'north', kind='barrel').note(x + 3, 2, 93, 'Slipper', 'It is warm in here and it smells of somebody. We drew lots for the left one. Nobody wants the right one. The right one is still warm.', facing='west')
        else:
            k.crates(x, 2, 99, 4, spread=2).set(x, 6, 99, 'light[level=9]')
    return k.finish(ground=SOIL)


# everybody in a cell with a label

PLASTIC = {'green_concrete': 7, 'green_terracotta': 1}
CELL = {'black_concrete': 5, 'gray_concrete': 1}


def ear(k, x, y, z, high, s=1.5, ring=False, left=False):
    """An ear on a stalk that listens to the south."""
    m, v0 = -1 if left else 1, y + high + 4.4 * s
    line = [(x + m * u * s, v0 + v * s, z) for u, v in bend([(-1.0, -4.0), (0.8, -4.6), (1.9, -2.8), (2.6, 0.0), (3.1, 2.8), (1.7, 5.0), (-0.8, 5.2), (-2.6, 3.7), (-2.3, 1.3)], 4, False)]
    flat = [(m * u * s, v * s) for u, v in ((-1.2, -4.0), (0.8, -4.6), (2.0, -2.8), (2.7, 0), (3.1, 2.8), (1.6, 5), (-0.8, 5.2), (-2.6, 3.6), (-2.2, 0.4))]
    box = (x - 4.6 * s, y, z - 4, x + 4.6 * s, v0 + 7 * s, z + 4)
    k.lump(box, lambda p: cutout(flat, p[0] - x, p[1] - v0, p[2] - z + 1, 0.7), KNUCKLE)
    k.lump(box, lambda p: chain_of(p, line, 1.0 * s, 0.7 * s), WHITEBONE)
    k.lump(box, lambda p: chain_of(p, [(x + m * a * s, v0 + b * s, z) for a, b in ((0.1, -2.4), (1.0, -0.6), (1.0, 1.4), (0.1, 3.0))], 0.62 * s), WHITEBONE)
    k.lump(box, lambda p: chain_of(p, [(x + (m if high > 6 else 0) * 2.2, y - 2, z - 1), (x + m * 1.0, y + high * 0.5, z - 0.5), (x, v0 - 4.0 * s, z)], 1.9, 1.3), WHITEBONE)
    k.set(round(x - m * 0.9 * s), round(v0 - 0.6 * s), z, 'black_concrete').set(round(x - m * 0.9 * s), round(v0 + 0.4 * s), z, 'black_concrete')
    if ring:
        k.lump((x - 5, v0 - 12, z - 3, x + 5, v0 - 3 * s, z + 3), lambda p: hoop((p[0] - x, p[2] - z, p[1] - v0 + 6.2 * s), 1.9, 0.75), 'gold_block')
    return k


def post(c):
    k = Grower(c.build('repotted_post', (109, 72, 109), 'the camp MFLUX left. It is a tray with a lid for raising what is too small for a pot, and everybody has a cell with a label. The ears are on the beds. '
                       'An arm that has come up too soon is holding the lid open. One cell is still free, the hole is dug and it goes down to where all their roots meet'))
    ground(k, oval(54, 58, 56, 55, 3.2))
    X0, X1, Z0, Z1, SOIL_, WALL = 7, 102, 17, 76, 15, 16
    wall = lambda i: 9 + 18 * i  # noqa: E731
    row = lambda j: 19 + 18 * j  # noqa: E731
    k.fill(X0 - 1, 12, Z0 - 1, X1 + 1, 13, Z1 + 1, PLASTIC).fill(X0, 0, Z0, X1, 13, Z1, PLASTIC)
    for x in range(X0 + 6, X1, 9):
        for z in (Z0 - 1, Z1 + 1):
            if z < Z0 or x < 30 or x > 78:
                k.fill(x, 0, z, x, 12, z, 'green_terracotta')
    k.fill(9, 6, 18, 100, WALL, 74, CELL)
    for i in range(5):
        for j in range(3):
            k.fill(wall(i) + 2, 7, row(j) + 2, wall(i) + 17, SOIL_, row(j) + 17, EARTH).fill(wall(i) + 2, WALL, row(j) + 2, wall(i) + 17, WALL, row(j) + 17, 'air')
    lit, wide = pixels('CREW')
    for i in range(wide):
        for q in range(5):
            if (i, q) in lit:
                k.fill(39 + 2 * i, 10 - 2 * q, Z1, 40 + 2 * i, 11 - 2 * q, Z1, 'white_concrete')

    def cell(i, j):
        return wall(i) + 9, row(j) + 9

    def says(i, j, text, back=True):
        x, z = cell(i, j)
        z += -7 if back else 8
        k.fill(x - 1, WALL, z, x + 1, WALL, z, ENAMEL)
        tag(k, text, x, WALL + 2, z)

    # The lid. It is hinged at the back and stands open by a third.
    th, WX, HX, DEEP, HIGH = math.radians(34), 48.5, 54.5, 60, 26
    co, si = math.cos(th), math.sin(th)

    def lie(x, y, z):
        dy, dz = y - 14, z - Z0
        return x - HX, dy * co - dz * si, dz * co + dy * si

    def shell(p):
        u, v, w = lie(*p)
        full = cube((u, v, w - DEEP / 2), WX - np.clip(v, 0, HIGH) * 0.10, HIGH, DEEP / 2 - np.clip(v, 0, HIGH) * 0.10, 5)
        return np.maximum(np.maximum(full, -full - 1.25), -v)

    def pane(x, y, z):
        u, v, w = lie(x, y, z)
        if v < 2.4:
            return 'light_gray_concrete'
        if abs((u + 4.5) % 9 - 4.5) < 0.62 and abs(u) < WX - 7 or v > HIGH - 5 and (abs(u) > WX - 8 or w < 5 or w > DEEP - 5) or abs(u) > WX - 7 and (w % 9) < 1.1:
            return 'white_stained_glass'
        return 'light_blue_stained_glass' if noise(x, y * 0.4, z, 1.3) > 0.62 else 'glass'
    k.lump((0, 12, 0, 108, 71, 70), shell, pane)
    for u in (-24, 24):
        k.lump((HX + u - 9, 30, 10, HX + u + 9, 71, 48), lambda p: (lambda q: np.maximum(np.maximum(np.hypot(q[0] - u, q[2] - 30) - 7, np.abs(q[1] - HIGH - 0.4) - 1.0), -np.maximum(np.maximum(np.hypot(q[0] - u, q[2] - 30) - 5.4, 1.6 - np.hypot(q[0] - u, q[2] - 30)), np.abs(np.sin(np.arctan2(q[2] - 30, q[0] - u) * 2 + 0.6)) - 0.45)))(lie(*p)), 'green_concrete')

    # What is up already. They all listen to where the beds are.
    for i, j, h, s_, ring in ((0, 0, 9, 1.5, False), (1, 0, 5, 1.7, True), (2, 0, 11, 1.4, False), (3, 0, 7, 1.7, False), (4, 0, 4, 1.4, False), (1, 1, 4, 1.45, False), (2, 1, 2, 1.1, False), (3, 1, 8, 1.6, False), (4, 1, 3, 1.3, True)):
        x, z = cell(i, j)
        ear(k, x + (i + j) % 2, SOIL_ + 1, z - 1, h, s_, ring, left=(i + 2 * j) % 2 == 0)
    # And the one that could not wait.
    x, z = cell(4, 2)
    wrist = Pose((x, 29, 69), yaw=180)
    parts, joints, tips = hand(wrist, 1.28, ((27, 9, 5), (25, 8, 5), (27, 9, 5), (30, 10, 6)), (-12, -4, 5, 15), (42, 22, 16))
    parts += [((x - 2.6, SOIL_ - 2, z - 1), (x - 1.8, 28, 68.4), 2.3, 1.9), ((x + 2.6, SOIL_ - 2, z - 1), (x + 1.8, 28, 68.4), 2.0, 2.2)]
    lay_hand(k, parts, joints, tips, 1.0)
    k.lump((x - 8, SOIL_, z - 9, x + 8, SOIL_ + 3, z + 8), lambda p: egg((p[0] - x, p[1] - SOIL_, p[2] - z), 7, 2.6, 7), EARTH)
    says(4, 2, 'OUT', back=False)

    # the camp.
    G = SOIL_ + 1
    says(0, 2, 'BED')
    x, z = cell(0, 2)
    for n, (dx, colour) in enumerate(((-5, 'white'), (0, 'orange'), (5, 'light_gray'))):
        k.bed(x + dx, G, z + 1, 'north', colour)
        if n:
            k.set(x + dx - 2, G, z, 'barrel[facing=up]').set(x + dx - 2, G + 1, z, (LANTERN, 'candle[candles=2,lit=true]')[n - 1])
    k.rug(x - 6, z + 4, x + 6, z + 5, G, 'white', 'gray')
    says(1, 2, 'BOX')
    x, z = cell(1, 2)
    k.shelves(x - 7, G, z - 5, 'south', 6, 3).crates(x + 3, G, z - 3, 7, spread=3).set(x - 6, G, z + 1, 'barrel[facing=up]').set(x - 5, G, z + 1, 'barrel[facing=up]').set(x - 6, G + 1, z + 1, LANTERN).set(x - 6, G, z + 2, 'composter')
    k.loot(x - 1, G, z - 5, 'south').loot(x + 6, G, z + 3, 'west', kind='barrel')
    says(3, 2, 'WORK')
    x, z = cell(3, 2)
    k.set(x - 4, G, z - 4, 'smithing_table').set(x - 3, G, z - 4, 'crafting_table').set(x - 2, G, z - 4, 'grindstone[face=floor,facing=south]').set(x - 1, G, z - 4, 'smoker[facing=south,lit=true]').set(x + 1, G, z - 4, 'barrel[facing=up]').set(x + 1, G + 1, z - 4, LANTERN)
    k.table(x + 2, G, z + 1, 3, 2, 'birch', ('candle[candles=3,lit=true]', 'flower_pot'), 'birch_stairs').chair(x - 3, G, z - 2, 'north', 'birch_stairs')
    says(0, 1, 'BED')
    x, z = cell(0, 1)
    k.bed(x - 5, G, z + 1, 'north', 'red').bed(x + 4, G, z + 1, 'north', 'brown').crates(x, G, z + 2, 3, spread=1).set(x - 3, G, z, 'barrel[facing=up]').set(x - 3, G + 1, z, LANTERN)
    k.note(x + 6, G, z + 5, 'Night Rules', 'Do not talk in your sleep. The two in the back row lean in when somebody does.', 'Do not say anybody is getting better. They all want to be next.', facing='west')
    k.note(wall(1), WALL + 1, row(3), 'Field Post, F6', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
           'Do not stand still out of doors. Do not repot anything the plants are leaning toward. We have noticed which way they all lean.', facing='south')
    k.zone('post', 11, G, 57, 80, G + 4, 72).zone('bed', 12, G, 65, 24, G, 67).zone('storage', 30, G, 60, 44, G + 2, 70).zone('bench', 68, G, 61, 74, G + 1, 63)

    # The free cell. The label has been written.
    says(2, 2, 'YOU')
    x, z = cell(2, 2)
    k.lump((x - 8, SOIL_, z - 6, x - 2, SOIL_ + 4, z + 8), lambda p: egg((p[0] - x + 5, p[1] - SOIL_, p[2] - z - 2), 2.8, 3.0, 4.5), EARTH)
    k.fill(x, 7, z - 2, x + 2, SOIL_, z + 3, 'air')
    k.note(x + 4, G, z + 4, 'Planting Depth', 'A cell wants a hole as deep as whatever goes into it. This one has been measured. Somebody did it at night, with a string, and very gently.', facing='west')

    # Under the tray the water used to stand. Now the roots do.
    k.fill(9, 1, 19, 100, 5, 74, 'air').fill(9, 0, 19, 100, 0, 74, {'green_concrete': 4, 'green_terracotta': 2, SOIL: 2})
    k.climb(x + 1, z - 1, 1, SOIL_, 'south')
    k.dice('roots')
    mid = 54, 46
    for i in range(5):
        for j in range(3):
            a, b = cell(i, j)
            if (i, j) == (2, 2):
                continue
            a, b = a + k.rng.randint(-3, 3), b + k.rng.randint(-3, 3)
            d = math.hypot(a - mid[0], b - mid[1]) or 1
            if d < 4:
                a, b, d = a + 5, b - 6, 7
            side = k.rng.choice((-1, 1)) * min(7, d * 0.25)
            nx, nz = (mid[1] - b) / d, (a - mid[0]) / d
            line = bend([(a, 7, b), (a, 3.5, b), (a + (mid[0] - a) * 0.2 + nx * side * 0.5, 1.2, b + (mid[1] - b) * 0.2 + nz * side * 0.5), (a + (mid[0] - a) * 0.6 + nx * side, 0.9, b + (mid[1] - b) * 0.6 + nz * side), (mid[0] + (a - mid[0]) * 4.5 / d, 1.4, mid[1] + (b - mid[1]) * 4.5 / d)], 4, False)
            k.lump(reach_of([(line[q], line[q + 1], 3, 3) for q in range(len(line) - 1)]), lambda p: chain_of(p, line, 1.7, 1.0), WHITEBONE)
            k.ball(*line[4], 1.9, KNUCKLE)
            # They have taken hold of each other.
            for f in (-0.5, 0, 0.5):
                t = math.atan2(b - mid[1], a - mid[0]) + f * 0.5
                k.lump((mid[0] - 8, 0, mid[1] - 8, mid[0] + 8, 6, mid[1] + 8), lambda p: chain_of(p, [(mid[0] + 5 * math.cos(t), 1.6, mid[1] + 5 * math.sin(t)), (mid[0] + 3.4 * math.cos(t), 2.8, mid[1] + 3.4 * math.sin(t)), (mid[0] + 2.0 * math.cos(t + 0.5), 1.6, mid[1] + 2.0 * math.sin(t + 0.5))], 0.75), WHITEBONE)
    k.fill(mid[0] - 1, 1, mid[1] - 1, mid[0] + 1, 1, mid[1] + 1, KNUCKLE).air(mid[0] - 1, 2, mid[1] - 1, mid[0] + 1, 4, mid[1] + 6)
    k.fill(mid[0] - 1, 1, mid[1] + 2, mid[0] + 1, 1, mid[1] + 6, 'air').set(mid[0], 1, mid[1] + 2, 'smooth_quartz_stairs[facing=north]')
    k.loot(mid[0], 2, mid[1], 'south', table='repotted_high')
    for a, b in ((20, 30), (88, 30), (20, 62), (88, 64), (54, 26)):
        k.set(a, 1, b, 'barrel[facing=up]').set(a, 2, b, LANTERN)
    k.crates(24, 1, 66, 5, spread=2).crates(82, 1, 26, 5, spread=2)
    k.note(mid[0] + 4, 1, mid[1] + 9, 'Under the Tray', 'Up there they look like nine strangers. Down here there is only one of it, holding its own hand.', 'It has left a gap. It is the width of one more.', facing='south')

    # A hand fork leans on the edge. The tines are the way up.
    k.lump((8, 0, 86, 30, 16, 110), lambda p: np.minimum(rod(p, (18, -0.6, 108), (18, 7.2, 91.5), 2.6, 2.9), bar(p, (18, 7.0, 92), (18, 8.6, 88.5), 1.9)), lambda x, y, z: 'red_concrete' if z > 91 else STEEL)
    for dx in (-6, 0, 6):
        line = [(18, 8.0, 89.5), (18 + dx * 0.8, 8.6, 88), (18 + dx, 10.4, 85), (18 + dx, 14, 78.5), (18 + dx, 16.2, 73.5)]
        k.lump(reach_of([(line[q], line[q + 1], 2, 2) for q in range(4)]), lambda p: chain_of(p, line, 1.35, 1.1), STEEL)
    k.trail([(18, 1, 108), (18, 10, 91), (18, 11, 88), (18, 17, 75)], 2.4, 'smooth_stone_slab', 'smooth_stone')
    return k.finish(ground=SOIL)


# the one that never leaned

SUGAR = {'white_concrete': 4, 'calcite': 1, 'snow_block': 3}
KNIT, PURL = {'red_wool': 5, 'red_concrete': 1}, 'white_wool'


def cactus(c):
    k = Grower(c.build('repotted_cactus', (108, 112, 109), 'a cactus of bone in a teacup, the only one that never leaned toward anybody. They thought it must be cold and gave it a hat, a scarf and mittens. The party lives in the '
                       'sugar on the saucer. Up through the stem and under the hat is a bobble, and in the bobble is what it gave them back'))
    X, Z = 52, 47
    ground(k, oval(X, 54, 55, 56, 2.8))
    # Saucer, cup and handle.
    far = lambda p: np.hypot(p[0] - X, p[2] - Z)  # noqa: E731
    lift = lambda d: 1.6 + np.clip((d - 22) / 22, 0, 1) ** 1.4 * 5.4  # noqa: E731
    china = lambda x, y, z: BLUE if 38.6 < math.hypot(x - X, z - Z) < 40.2 or math.hypot(x - X, z - Z) > 43.1 else ENAMEL  # noqa: E731
    k.lump((X - 45, 0, Z - 45, X + 45, 9, Z + 45), lambda p: np.maximum(np.maximum(far(p) - 44.3, p[1] - lift(far(p))), lift(far(p)) - 2.6 - p[1]), china)
    RIM = 38

    def flowers(x, y, z):
        if y >= RIM - 1:
            return 'gold_block'
        a = (math.atan2(z - Z, x - X) / TAU * 14) % 1 - 0.5
        u, v = a * 12, y - 25
        if y in (13, 33) or abs(u) < 1.2 and 17 < y < 22 or 1.4 < math.hypot(u, v) < 3.6 and math.sin(math.atan2(v, u) * 5) > -0.2:
            return BLUE
        return 'yellow_concrete' if math.hypot(u, v) <= 1.4 else ENAMEL
    k.lump((X + 22, 8, Z - 4, X + 47, 36, Z + 4), lambda p: np.sqrt((np.hypot(p[0] - X - 30, (p[1] - 22) * 0.94) - 10) ** 2 + (p[2] - Z) ** 2) - 2.9, ENAMEL)
    k.vessel(X, 2, Z, [(0, 15), (3, 15), (4, 17), (8, 22), (16, 26), (26, 28), (36, 29)], flowers, soil=30, wall=2.0, bottom=3)
    S = 32  # the course of the soil's top

    # The cactus. Twelve ribs, and spines on them.
    BX, TOP = 12.0, 88

    def rib(p, x, z, r, n=12, deep=1.0):
        return np.hypot(p[0] - x, p[2] - z) - r - deep * np.cos(np.arctan2(p[2] - z, p[0] - x) * n)

    def trunk(p):
        y = p[1]
        r = np.interp(y, [S - 3, S + 4, 60, 80, 84, 88, 92], [10.6, 11.4, 12.0, 11.2, 9.8, 7.0, 1.0])
        return np.maximum(rib(p, X, Z, r), np.maximum(S - 3 - y, y - 92))
    groove = lambda x, y, z: KNUCKLE if math.cos(math.atan2(z - Z, x - X) * 12) < -0.35 else BONE  # noqa: E731
    k.lump((X - 14, S - 3, Z - 14, X + 14, 93, Z + 14), trunk, groove)
    arms = []
    for m, y0, out, up, r in ((-1, 50, 25, 73, 5.6), (1, 58, 26, 82, 5.6)):
        line = bend([(X + m * 8, y0, Z), (X + m * (out - 7), y0 + 0.5, Z), (X + m * out, y0 + 7, Z), (X + m * (out + 0.5), up, Z)], 5, False)
        k.lump(reach_of([(line[i], line[i + 1], r, r) for i in range(len(line) - 1)]), lambda p: chain_of(p, line, r), lambda x, y, z: KNUCKLE if (x + 2 * z) % 5 == 0 and z % 2 else BONE)
        arms.append((X + m * (out + 0.5), up))
    k.dice('spines')
    for n in range(12):
        a = n / 12 * TAU
        for y in range(S + 7 + (n % 2) * 3, 80, 6):
            for d in range(14, 9, -1):
                x_, z_ = round(X + math.cos(a) * d), round(Z + math.sin(a) * d)
                if not k.empty(x_, y, z_):
                    way = 'east' if abs(math.cos(a)) >= abs(math.sin(a)) and math.cos(a) > 0 else 'west' if abs(math.cos(a)) >= abs(math.sin(a)) else 'south' if math.sin(a) > 0 else 'north'
                    dx, dz = DIRS[way]
                    if k.empty(x_ + dx, y, z_ + dz):
                        k.set(x_ + dx, y, z_ + dz, 'end_rod[facing=%s]' % way)
                    break

    # What they knitted. A hat with a bobble, a scarf and two mittens.
    knit = lambda x, y, z: (PURL if (y // 3) % 4 == 1 else KNIT) if (y + round(math.atan2(z - Z, x - X) * 9)) % 2 or (y // 3) % 4 == 1 else 'red_concrete'  # noqa: E731
    HAT = 80
    k.lump((X - 17, HAT, Z - 17, X + 17, 103, Z + 17), lambda p: np.maximum(np.sqrt((far(p) / 14.6) ** 2 + (np.maximum(0, p[1] - HAT - 4) / 17.0) ** 2) - 1, HAT - p[1]) * 10, knit)
    k.lump((X - 19, HAT - 1, Z - 19, X + 19, HAT + 6, Z + 19), lambda p: np.sqrt((far(p) - 14.0) ** 2 + ((p[1] - HAT - 2.2) * 0.75) ** 2) - 2.5, lambda x, y, z: PURL if round(math.atan2(z - Z, x - X) * 14) % 3 else 'light_gray_wool')
    k.lump((X - 9, 97, Z - 9, X + 9, 112, Z + 9), lambda p: np.sqrt((p[0] - X) ** 2 + (p[1] - 104.4) ** 2 + (p[2] - Z) ** 2) - 6.7 - 0.8 * noise(p[0], p[1], p[2], 0.7), {'white_wool': 5, 'snow_block': 1})
    SC = 68
    stripe = lambda t: PURL if int(t) % 5 < 2 else KNIT  # noqa: E731
    k.lump((X - 19, SC - 5, Z - 19, X + 19, SC + 6, Z + 19), lambda p: np.sqrt((far(p) - 13.2) ** 2 + ((p[1] - SC) * 0.72) ** 2) - 2.9, lambda x, y, z: stripe((math.atan2(z - Z, x - X) + math.pi) * 9))
    k.lump((X - 14, 36, Z + 8, X + 2, SC + 4, Z + 26), lambda p: np.maximum(np.maximum(np.abs(p[0] - X + 6 + (p[1] - 50) * 0.12) - 4.4, np.abs(p[2] - Z - 14.5 - 1.2 * np.sin(p[1] * 0.22)) - 1.0), np.maximum(41 - p[1], p[1] - SC - 2)), lambda x, y, z: stripe(y * 0.72))
    for i in range(-4, 5, 2):
        x_ = round(X - 6 + i + 0.9)
        k.fill(x_, 38, Z + 13, x_, 42, Z + 14, PURL)
    k.lump((X - 12, SC - 5, Z + 11, X - 1, SC + 5, Z + 19), lambda p: egg((p[0] - X + 6, p[1] - SC + 0.4, p[2] - Z - 14.4), 5.0, 4.4, 3.4), KNIT)
    for m, (ax, ay) in zip((-1, 1), arms):
        k.lump((ax - 11, ay - 4, Z - 10, ax + 11, ay + 20, Z + 10), lambda p: np.minimum(np.maximum(egg((p[0] - ax, p[1] - ay - 5, p[2] - Z), 7.6, 11.5, 6.4), ay - 2 - p[1]), rod(p, (ax - m * 5, ay + 2, Z), (ax - m * 9.4, ay + 8, Z), 2.9, 2.5)), lambda x, y, z: PURL if (y - round(ay)) // 3 == 2 else knit(x, y, z) if (y // 3) % 4 != 1 else KNIT)
        k.lump((ax - 9, ay - 4, Z - 9, ax + 9, ay + 1, Z + 9), lambda p: np.maximum(np.hypot(p[0] - ax, p[2] - Z) - 7.2, np.abs(p[1] - ay + 1.8) - 1.6), PURL)
    return cactus_rooms(k, X, Z, S, RIM, HAT, SC, arms)


def cactus_rooms(k, X, Z, S, RIM, HAT, SC, arms):
    """What is in it, and the sugar and the spoon that lead up to it."""
    round_ = lambda r: (lambda p: np.hypot(p[0] - X, p[2] - Z) - r)  # noqa: E731
    pith = {PITH: 5, 'smooth_quartz': 1}
    floors = (S + 1, 43, 53, 63, 73)
    for n, f in enumerate(floors):
        k.room((X - 10, f, Z - 10, X + 10, f + (7 if n else 8), Z + 10), round_(8.9 if n < 4 else 8.3), floor=PALE, wall=pith, roof=PALE)
    k.room((X - 13, HAT + 4, Z - 13, X + 13, HAT + 15, Z + 13), lambda p: np.sqrt((np.hypot(p[0] - X, p[2] - Z) / 12.6) ** 2 + (np.maximum(0, p[1] - HAT - 4) / 14.4) ** 2) - 1, floor=PALE, wall=KNIT, roof=KNIT)
    # The vein in the middle, full of sap, and a lamp in it on every floor.
    for f in floors:
        k.fill(X, f - 1, Z, X, f + 8, Z, 'sea_lantern')
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
            k.fill(X + dx, f, Z + dz, X + dx, f + 7, Z + dz, SAP)
    turn = ('east', 'west', 'east', 'west', 'east')
    for n, (a, b) in enumerate(zip(floors, floors[1:] + (HAT + 4,))):
        m = 1 if turn[n] == 'west' else -1
        k.climb(X + m * (7 if n < 4 else 6), Z - 2, a, b - 1, turn[n], 'stripped_birch_wood[axis=y]')
    # Ground floor: the way in, with everybody's boots.
    k.cut(X - 1, S + 1, Z + 6, X + 1, S + 4, Z + 14)
    k.bench(X + 3, S + 1, Z + 5, 'north', 3, 'birch_stairs').set(X - 4, S + 1, Z + 5, 'barrel[facing=up]').set(X - 4, S + 2, Z + 5, LANTERN).rug(X - 1, Z + 4, X + 1, Z + 6, S + 1, 'red', 'white').crates(X + 5, S + 1, Z - 4, 4, spread=1)
    k.note(X + 6, S + 1, Z + 2, 'Guest Book', 'It has not leaned toward anybody. We went and stood on all four sides of it, one after the other, and then all four at once.', 'We think it is shy.', 'We think it might be cold.', facing='west')
    f = floors[1]
    k.table(X + 3, f, Z + 3, 3, 2, 'birch', ('candle[candles=3,lit=true]', 'cake'), 'birch_stairs').set(X - 6, f, Z + 2, 'smoker[facing=east,lit=true]').set(X - 6, f, Z + 3, 'crafting_table').set(X - 6, f, Z + 4, 'barrel[facing=up]').shelves(X - 2, f, Z - 8, 'south', 4, 3).set(X + 6, f, Z - 4, 'water_cauldron[level=3]')
    f = floors[2]
    for dx, dz, way, colour in ((-7, 2, 'west', 'red'), (5, 4, 'east', 'white'), (-2, 6, 'south', 'pink')):
        k.bed(X + dx + (1 if dx < -5 else 0), f, Z + dz, way, colour)
    k.set(X - 5, f, Z + 4, 'barrel[facing=up]').set(X - 5, f + 1, Z + 4, LANTERN).set(X + 3, f, Z + 6, 'barrel[facing=up]').set(X + 3, f + 1, Z + 6, 'candle[candles=2,lit=true]')
    k.loot(X + 1, f, Z - 7, 'south', kind='barrel')
    # From the fourth floor one gets into the right arm and up into the mitten.
    f = floors[3]
    k.desk(X - 5, f, Z + 5, 'north', 3, 'birch').shelves(X - 2, f, Z - 8, 'south', 4, 3).set(X + 3, f, Z + 6, 'loom[facing=north]').set(X + 4, f, Z + 5, 'red_wool').set(X + 5, f, Z + 5, 'white_wool')
    k.note(X - 6, f, Z + 2, 'Cold Hands', 'Hat, scarf and one mitten are done. Nobody asked us to. We all sit up here in the evening and knit, and nobody says anything, and it is the best part of the day.',
           'It has not said thank you. That is all right. We did not ask it whether it wanted them.', facing='east')
    ax, ay = arms[1]
    ax = round(ax)
    k.fill(X + 7, f - 1, Z - 1, ax + 2, f - 1, Z + 1, PALE).cut(X + 7, f, Z - 1, ax + 1, f + 2, Z + 1)
    k.room((ax - 3, f, Z - 3, ax + 3, ay - 2, Z + 3), lambda p: np.hypot(p[0] - ax, p[2] - Z) - 3.3, floor=PALE, wall=pith)
    k.room((ax - 7, ay, Z - 6, ax + 7, ay + 13, Z + 6), lambda p: egg((p[0] - ax, p[1] - ay - 5, p[2] - Z), 6.2, 10.0, 5.1), floor=PALE, wall=KNIT, roof=KNIT)
    k.fill(ax - 2, ay - 1, Z - 2, ax + 2, ay - 1, Z + 2, PALE)
    k.climb(ax + 2, Z, f, ay - 1, 'west', 'stripped_birch_wood[axis=y]')
    k.bed(ax - 3, ay, Z - 1, 'north', 'white').set(ax - 2, ay, Z - 2, 'barrel[facing=up]').set(ax - 2, ay + 1, Z - 2, LANTERN).rug(ax - 2, Z + 1, ax + 1, Z + 2, ay, 'white').loot(ax, ay, Z - 4, 'south', kind='barrel')
    k.pierce(ax, ay + 1, Z + 3, 'south', 3, 2, 'white_stained_glass')
    # Fifth floor, and out onto the scarf.
    f = floors[4]
    k.set(X - 5, f, Z + 4, 'barrel[facing=up]').set(X - 5, f + 1, Z + 4, LANTERN).chair(X - 3, f, Z + 5, 'north', 'birch_stairs').crates(X + 4, f, Z + 4, 5, spread=2)
    k.cut(X - 1, f, Z + 6, X + 1, f + 2, Z + 14)
    k.fill(X - 1, f - 1, Z + 8, X + 1, f - 1, Z + 14, KNIT)
    # Under the hat it is warm.
    f = HAT + 4
    k.rug(X - 6, Z - 6, X + 6, Z + 6, f, 'white', 'red').table(X - 2, f, Z - 1, 4, 2, 'birch', ('candle[candles=4,lit=true]', 'flower_pot'), 'birch_stairs')
    k.shelves(X - 3, f, Z - 11, 'south', 6, 4).bench(X + 8, f, Z + 4, 'west', 4, 'birch_stairs').bed(X - 9, f, Z + 5, 'west', 'red').bed(X - 9, f, Z + 2, 'west', 'light_gray').set(X - 9, f, Z + 3, 'barrel[facing=up]').set(X - 9, f + 1, Z + 3, LANTERN)
    k.set(X + 9, f, Z - 5, 'barrel[facing=up]').set(X + 9, f + 1, Z - 5, LANTERN)
    # The bobble.
    k.room((X - 5, 101, Z - 5, X + 5, 107, Z + 5), lambda p: np.sqrt((p[0] - X) ** 2 + (p[1] - 103.6) ** 2 + (p[2] - Z) ** 2) - 5.0, floor='white_wool', wall='white_wool', roof='white_wool')
    k.climb(X + 3, Z + 1, f, 100, 'west', 'stripped_birch_wood[axis=y]')
    k.loot(X - 3, 101, Z, 'east', table='repotted_high').set(X, 101, Z - 3, 'barrel[facing=up]').set(X, 102, Z - 3, LANTERN)
    k.note(X, 101, Z + 3, 'In the Bobble', 'There was a hat on the table this morning. It is a small one. It fits me.', 'None of us can knit that well.', facing='north')

    # The sugar. Six lumps, and somebody lives in every one.
    def lump(x, y, z, r=5):
        k.lump((x - r - 1, y, z - r - 1, x + r + 1, y + 11, z + r + 1), lambda p: cube((p[0] - x, p[1] - y - 5, p[2] - z), 5.6, 5.6, 5.6, 1.4), SUGAR)
        return k.room((x - 4, y + 1, z - 4, x + 4, y + 9, z + 4), floor='birch_planks', wall='white_concrete', roof='white_concrete')
    ZS = Z + 36
    for x in (30, 42, 54):
        k.fill(x - 4, 1, ZS - 4, x + 4, 5, ZS + 4, SUGAR)
        lump(x, 5, ZS)
    lump(36, 16, ZS - 1), lump(48, 16, ZS + 1), lump(47, 27, ZS)
    for x in (36, 48):
        k.cut(x - 1, 6, ZS - 1, x + 1, 8, ZS)
    k.cut(42, 17, ZS - 1, 42, 19, ZS).cut(41, 17, ZS - 1, 43, 19, ZS)
    k.cut(53, 6, ZS + 3, 54, 8, ZS + 8).trail([(53.5, 6, ZS + 5), (53.5, 6, ZS + 7), (56, 4.5, ZS + 9)], 2.4, 'birch_slab', PALE)
    k.climb(50, ZS - 3, 6, 16, 'south', 'stripped_birch_wood[axis=y]').climb(51, ZS + 4, 17, 27, 'north', 'stripped_birch_wood[axis=y]').climb(44, ZS + 3, 28, 37, 'north', 'stripped_birch_wood[axis=y]')
    k.trail([(47, 38, ZS - 1), (47.5, 38.4, ZS - 5), (48, 39, Z + 28.5), (49, 36, Z + 22), (50, 33, Z + 18.5)], 2.6, 'birch_slab', PALE)
    for x, y, z in ((30, 9, ZS + 5), (42, 9, ZS + 5), (36, 20, ZS + 4), (48, 20, ZS + 6), (47, 31, ZS + 5)):
        k.pierce(x, y, z - 1, 'south', 3, 3, 'white_stained_glass')
    k.bed(27, 6, ZS + 1, 'west', 'red').bed(27, 6, ZS + 3, 'west', 'orange').set(27, 6, ZS - 3, 'barrel[facing=up]').set(27, 7, ZS - 3, LANTERN).crates(32, 6, ZS - 3, 3, spread=1)
    k.table(40, 6, ZS - 3, 3, 1, 'birch', ('candle[candles=3,lit=true]',), 'birch_stairs').set(39, 6, ZS + 3, 'smoker[facing=north,lit=true]').set(40, 6, ZS + 3, 'barrel[facing=up]').set(40, 7, ZS + 3, LANTERN).set(45, 6, ZS + 3, 'water_cauldron[level=2]')
    k.set(57, 6, ZS - 3, 'barrel[facing=up]').set(57, 7, ZS - 3, LANTERN).shelves(58, 6, ZS - 1, 'west', 3, 3).note(57, 6, ZS + 3, 'Sugar', 'One lump each. It is dry and it is warm, and one licks the wall when nobody is looking. The hall used to be two blocks longer.', facing='west')
    k.crates(34, 17, ZS - 3, 5, spread=1).loot(33, 17, ZS + 2, 'east', kind='barrel').set(39, 17, ZS + 2, 'barrel[facing=up]').set(39, 18, ZS + 2, LANTERN)
    k.bed(45, 17, ZS + 4, 'west', 'white').set(45, 17, ZS - 2, 'barrel[facing=up]').set(45, 18, ZS - 2, LANTERN)
    k.desk(48, 28, ZS - 3, 'south', 3, 'birch').set(50, 28, ZS + 3, 'barrel[facing=up]').set(50, 29, ZS + 3, LANTERN).crates(50, 28, ZS - 1, 2, spread=1)
    # The spoon on the saucer. One walks up its handle.
    sx = 80
    k.lump((sx - 8, 2, Z + 16, sx + 8, 14, Z + 38), lambda p: np.maximum(np.maximum(egg((p[0] - sx + 4, p[1] - 9, p[2] - Z - 24), 6.2, 4.6, 8.4), -egg((p[0] - sx + 4, p[1] - 10, p[2] - Z - 24), 5.2, 4.2, 7.4)), p[1] - 9), TIN)
    k.trail([(sx - 2, 9, Z + 31), (sx, 9.5, Z + 36), (sx + 2, 8.5, Z + 44), (sx + 4, 1, Z + 60)], 3.4, 'smooth_stone_slab', 'iron_block', under=('iron_block', 1))
    k.trail([(sx - 1, 9, Z + 34), (sx - 6, 7, Z + 36), (sx - 9, 5, Z + 34)], 2.6, 'smooth_stone_slab', 'iron_block')
    return k.finish(ground=SOIL)


# the one they fed

FLESH = {'red_concrete': 4, 'red_terracotta': 2, 'red_wool': 2}
OAK, OAKLOG = 'spruce_planks', {'stripped_spruce_wood[axis=y]': 5, 'spruce_planks': 1}


def high_chair(c):
    k = Grower(c.build('repotted_high_chair', (108, 116, 108), 'the one they fed. It sits in a high chair with a bib on and its mouth open, and a spoon is held out to it from a tower. On the spoon stands a table for two. '
                       'Whoever has eaten can go on over the tongue, find what it has been saving for them and climb down its throat into the pot'))
    X, ST, TY, HY, HZ = 54, 34, 49, 86, 16
    ground(k, oval(X, 55, 56, 55, 3.2))
    # The chair.
    for x in (X - 26, X + 20):
        k.fill(x, 0, 52, x + 6, TY - 1, 58, OAKLOG).fill(x, 0, 7, x + 6, 82, 13, OAKLOG).fill(x, TY - 4, 14, x + 6, TY - 1, 51, OAK).fill(x + 1, 14, 14, x + 5, 17, 51, OAK)
        k.ball(x + 3, 85, 10, 4.4, {'red_concrete': 1})
    k.fill(X - 19, 14, 53, X + 19, 17, 57, OAK).fill(X - 19, 14, 8, X + 19, 17, 12, OAK).fill(X - 19, 18, 52, X + 19, 19, 64, OAK)
    k.lump((X - 28, ST - 3, 6, X + 28, ST, 60), lambda p: cube((p[0] - X, p[1] - ST + 1.5, p[2] - 33), 26.5, 1.9, 26.5, 1.0), OAK)
    k.lump((X - 27, 62, 7, X + 27, 98, 13), lambda p: np.maximum(np.maximum(np.abs(p[2] - 10) - 1.6, 64 - p[1]), np.maximum(p[1] - 84 - 11 * np.sqrt(np.maximum(0, 1 - ((p[0] - X) / 27) ** 2)), np.where(np.hypot(np.abs(p[0] - X) - 3.4, p[1] - 88) < 4.4, 1.0, -1.0) * np.where(p[1] > 80, 1, -1))), OAK)
    for x in range(X - 15, X + 16, 6):
        k.fill(x, ST + 1, 9, x + 1, 64, 11, OAKLOG)

    def tray(p, m):
        return cube((p[0] - X, p[1] - TY, p[2] - 59.5), 32.5 - m, 9, 13.5 - m, 7 - m)
    must = {'yellow_terracotta': 6, 'orange_terracotta': 1}
    k.lump((X - 34, TY - 1, 44, X + 34, TY + 2, 74), lambda p: np.maximum(tray(p, 0), p[1] - TY - 1.5), must).hole((X - 34, TY + 1, 44, X + 34, TY + 2, 74), lambda p: tray(p, 1.6))

    # Its pot, on the seat, and what comes out of it.
    pot(k, X, ST + 1, 30, 12, 14.5, 17)
    PZ = 30
    k.lump((X - 7, 48, PZ - 7, X + 7, 80, PZ + 7), lambda p: np.hypot(p[0] - X, p[2] - PZ) - np.interp(p[1], [48, 54, 68, 76], [6.2, 4.6, 4.6, 7.5]), WHITEBONE)
    leaf(k, (X - 5, 51, PZ + 2), (X - 33, 54, 50), 7.5, 3.5), leaf(k, (X + 5, 51, PZ + 2), (X + 33, 56, 48), 7.5, 3.5)

    def jaw(x, y, z, th):
        a, b = math.cos(th), math.sin(th)
        return x - X, (y - HY) * a - (z - HZ) * b, (z - HZ) * a + (y - HY) * b
    hull = lambda q, m: (np.sqrt((q[0] / (24 - m)) ** 2 + (q[1] / (11.5 - m)) ** 2 + ((q[2] - 20.5) / (21.5 - m)) ** 2) - 1) * (11.5 - m)  # noqa: E731
    for th, up in ((math.radians(-12), -1), (math.radians(38), 1)):
        def shell(p):
            q = jaw(*p, th)
            return np.maximum(np.maximum(hull(q, 0), -hull(q, 2.7)), -up * q[1] - 0.8)

        def skin(x, y, z):
            q = jaw(x, y, z, th)
            e = math.sqrt((q[0] / 22.7) ** 2 + (q[1] / 10.2) ** 2 + ((q[2] - 20.5) / 20.2) ** 2)
            return (BONE if (math.atan2(q[0], q[2] + 6) * 15) % 2 < 1.3 else KNUCKLE) if e > 1 else FLESH
        k.lump((X - 25, 60, 0, X + 25, 116, 62), shell, skin)
        if up < 0:
            k.lump((X - 25, 60, 0, X + 25, 90, 62), lambda p: (lambda q: np.maximum(hull(q, 2.5), q[1] + 5.6))(jaw(*p, th)), FLESH)
        out = lambda u, v, w: (X + u, HY + v * math.cos(th) + w * math.sin(th), HZ + w * math.cos(th) - v * math.sin(th))  # noqa: E731
        for i in range(17):
            a = math.radians(-22 + i * 14 + (7 if up > 0 else 0))
            u, w = 22.6 * math.cos(a), 20.5 + 20.2 * math.sin(a)
            if up < 0 and -9 < u - 1 < 10 and w > 20 or w < 6:
                continue
            long = 12.5 if up > 0 else 10
            q0, q1 = out(u, 0, w), out(u * 1.10, -up * long, 20.5 + (w - 20.5) * 1.12)
            k.lump(reach_of([(q0, q1, 2, 1)]), lambda p: rod(p, q0, q1, 1.5, 0.35), {'white_concrete': 3, 'calcite': 1})
    # The bib, with its favourite on it.
    k.lump((X - 14, TY + 2, 44, X + 14, 72, 48), lambda p: np.maximum(np.abs(p[2] - 46) - 0.7, np.maximum(np.maximum(np.abs(p[0] - X) - 12.4, p[1] - 70.4), np.where(p[1] < TY + 9, np.hypot(p[0] - X, (p[1] - TY - 9) * 1.55) - 12.4, -1.0))),
           lambda x, y, z: 'red_wool' if abs(x - X) > 11.4 or y > 69 or y < TY + 10 and math.hypot(x - X, (y - TY - 9) * 1.55) > 10.9 else 'white_wool')
    man = ('..XXX..', '..XXX..', '...X...', 'XXXXXXX', '..XXX..', '..XXX..', '..X.X..', '..X.X..', '.XX.XX.')
    for r_, line in enumerate(man):
        for i, ch in enumerate(line):
            if ch == 'X':
                k.set(X - 3 + i, 66 - r_, 46, 'red_concrete')
    for m in (-1, 1):
        a, b = (X + m * 10, 70, 45.5), (X + m * 4, 66, PZ + 3)
        k.lump(reach_of([(a, b, 1, 1)]), lambda p: rod(p, a, b, 0.9), 'red_wool')
    k.lump((X - 7, 64, PZ - 7, X + 7, 69, PZ + 7), lambda p: hoop((p[0] - X, p[1] - 66.5, p[2] - PZ), 4.9, 1.1), 'red_wool')
    return feed(k, X, ST, TY, PZ, tray)


def feed(k, X, ST, TY, PZ, tray):
    """The tower, the spoon with the table on it, the way through the plant and what stands on the tray."""
    # The tower. A mast with a stair round it between four posts.
    TX, TZ, UP = 14, 95, 87
    for a in (-7, 7):
        for b in (-7, 7):
            k.fill(TX + a, 0, TZ + b, TX + a, UP + 3, TZ + b, LOG)
    for y in range(12, UP, 15):
        for a in (-7, 7):
            k.fill(TX - 7, y, TZ + a, TX + 7, y, TZ + a, 'stripped_spruce_wood[axis=x]').fill(TX + a, y, TZ - 7, TX + a, y, TZ + 7, 'stripped_spruce_wood[axis=z]')
        n = (y - 12) // 15
        for a in (-7, 7):
            k.line((TX - 7 * (-1) ** n, y - 12 if y == 12 else y - 15, TZ + a), (TX + 7 * (-1) ** n, y, TZ + a), OAK).line((TX + a, y - 12 if y == 12 else y - 15, TZ + 7 * (-1) ** n), (TX + a, y, TZ - 7 * (-1) ** n), OAK)
    k.fill(TX - 7, UP - 1, TZ - 7, TX + 7, UP - 1, TZ + 7, OAK)
    k.fill(TX, 1, TZ, TX, UP + 7, TZ, LOG)
    end = around(k, lambda y: (TX, TZ), lambda y: 5.6, 1, UP, 0.25, lambda y: 1 / 14, 4.2, 'spruce_slab')
    for a in range(-7, 8):
        for q in ((TX + a, TZ + 7), (TX - 7, TZ + a), (TX + 7, TZ + a) if a > 0 else (TX - 7, TZ + a)):
            k.soft(q[0], UP, q[1], 'spruce_fence')
    # The spoon.
    tip, d = (56.0, 50.0), (41 / 58, -41 / 58)
    n = math.hypot(*d)
    d = d[0] / n, d[1] / n
    mid = tip[0] - 13 * d[0], tip[1] - 13 * d[1]

    def dish(p, m):
        a, b = (p[0] - mid[0]) * d[0] + (p[2] - mid[1]) * d[1], (p[0] - mid[0]) * -d[1] + (p[2] - mid[1]) * d[0]
        return (np.sqrt((a / (13.6 - m)) ** 2 + (b / (9.8 + 0.12 * a - m)) ** 2 + ((p[1] - 88.4) / (6.6 - m)) ** 2) - 1) * 6.6
    box = mid[0] - 15, 80, mid[1] - 15, mid[0] + 15, 88, mid[1] + 15
    k.lump(box, lambda p: dish(p, 0), TIN).hole((box[0], UP - 1, box[2], box[3], 92, box[5]), lambda p: np.maximum(dish(p, 1.5) - 0.0, 88.4 - 99))
    neck = mid[0] - 12.5 * d[0], mid[1] - 12.5 * d[1]
    k.trail([(TX + 4, UP, TZ - 5), (TX + 10, 89.5, TZ - 11), (neck[0], 88.5, neck[1]), (mid[0] - 6.5 * d[0], UP - 1, mid[1] - 6.5 * d[1])], 4.0, 'smooth_stone_slab', 'iron_block', under=('iron_block', 1))
    k.fill(TX + 7, UP, TZ - 7, TX + 7, UP + 3, TZ - 7, 'air').fill(TX + 7, UP, TZ - 6, TX + 7, UP + 3, TZ - 1, 'air').fill(TX + 1, UP, TZ - 7, TX + 6, UP + 3, TZ - 7, 'air')
    mx, mz = round(mid[0]), round(mid[1])
    k.set(mx, UP - 1, mz, 'smooth_quartz').set(mx + 1, UP - 1, mz, 'smooth_quartz').set(mx, UP, mz, 'candle[candles=3,lit=true]').set(mx + 1, UP, mz, 'potted_red_tulip')
    k.chair(mx - 2, UP - 1, mz, 'west', 'birch_stairs').chair(mx + 3, UP - 1, mz, 'east', 'birch_stairs').set(mx + 1, UP - 1, mz + 5, 'barrel[facing=up]').set(mx + 1, UP, mz + 5, LANTERN)
    k.note(mx - 3, UP - 1, mz + 4, 'Table for Two', 'We draw lots. One sits down and one stays on the handle. There is soup and there is bread, and it watches.', 'It has never closed on anybody. It waits until you have finished. Then it opens a little wider, to be polite.', facing='north')
    # Over the tongue to the back of the mouth.
    k.lump((X - 9, 70, 22, X + 9, 90, 56), lambda p: (lambda h: np.maximum(np.maximum(np.abs(p[0] - X - 1 - 1.2 * np.sin(p[2] * 0.3)) - 6.4 + np.maximum(0, p[2] - 46) ** 1.5 * 0.35, np.abs(p[1] - h + 2.4) - 2.0), 24 - p[2]))(np.interp(p[2], [34, 51, 56], [79, 86, 86.4])), FLESH)
    k.cut(round(tip[0]) - 4, UP - 1, 50, round(tip[0]) + 1, UP + 2, 55)
    k.disc(X, 78, PZ - 2, 9, FLESH).fill(X - 6, 79, PZ - 9, X + 6, 83, PZ + 5, 'air')
    k.trail([(54.5, UP - 1, 54), (55, UP - 1, 50.5), (X, 79, 35), (X, 79, 32)], 3.2, 'mangrove_slab', 'mangrove_planks')
    k.loot(X + 5, 79, PZ - 4, 'west', table='repotted_high').set(X - 5, 79, PZ - 5, 'barrel[facing=up]').set(X - 5, 80, PZ - 5, LANTERN)
    k.note(X - 5, 79, PZ, 'What It Saved', 'It has been putting half of every spoon aside. It is all here behind the teeth, dry and in rows.', 'It has seen how thin we are. It has been trying to feed us.', facing='east')
    k.climb(X, PZ, ST + 3, 78, 'south', FLESH)
    # Its pot is the pantry.
    k.room((X - 11, ST + 3, PZ - 11, X + 11, ST + 11, PZ + 11), lambda p: np.hypot(p[0] - X, p[2] - PZ) - 9.6, floor=OAK, wall='terracotta', roof=OAK)
    k.fill(X, ST + 3, PZ - 1, X, ST + 12, PZ - 1, FLESH)
    k.cut(X - 1, ST + 3, PZ + 9, X + 1, ST + 5, PZ + 16).trail([(X, ST + 3, PZ + 12), (X, ST + 1, PZ + 17)], 2.6, 'spruce_slab', OAK)
    k.shelves(X - 3, ST + 3, PZ - 8, 'south', 6, 4).crates(X + 5, ST + 3, PZ + 3, 6, spread=2).set(X - 7, ST + 3, PZ + 2, 'smoker[facing=east,lit=true]').set(X - 7, ST + 3, PZ + 3, 'water_cauldron[level=3]').set(X - 7, ST + 3, PZ + 4, 'barrel[facing=up]').set(X - 7, ST + 4, PZ + 4, LANTERN)
    k.table(X - 5, ST + 3, PZ - 3, 3, 2, 'spruce', ('candle[candles=2,lit=true]', 'flower_pot')).loot(X + 7, ST + 3, PZ - 2, 'west', kind='barrel')
    k.note(X + 6, ST + 3, PZ + 5, 'Feeding Plan', 'Morning, bone meal. Noon, bone meal. Evening, one of us reads to it.', 'It has stopped growing toward the light. It grows toward the one with the spoon.', facing='west')
    # A ladder in the leg, for the short way. It stops at the seat and goes on to the tray.
    lx = X - 23
    k.climb(lx, 55, 1, TY, 'south').cut(lx, 1, 56, lx, 2, 58).cut(lx + 1, ST + 1, 55, lx + 3, ST + 2, 55).cut(lx + 1, ST + 1, 54, lx + 3, ST + 3, 56)
    k.cut(lx - 1, 1, 56, lx + 1, 3, 58)
    k.fill(lx + 4, ST + 1, 59, X + 19, ST + 1, 59, 'spruce_fence')
    # On the tray: a bowl, a beaker to sleep in, a fork and a milk tooth.
    k.vessel(X + 20, TY + 1, 60, [(0, 5), (2, 7), (6, 9.6), (8, 10.2)], lambda x, y, z: 'red_concrete' if y == TY + 9 else ENAMEL, soil=5, wall=1.5, bottom=1, what='red_concrete')
    bx, bz = X - 12, 62
    k.lump((bx - 8, TY + 1, bz - 8, bx + 8, TY + 17, bz + 8), lambda p: lathe((p[0] - bx, p[1], p[2] - bz), [(TY + 1, 6), (TY + 10, 7), (TY + 10.5, 7.6), (TY + 12, 7.4), (TY + 14, 3.0), (TY + 14.2, 1.9), (TY + 16.4, 1.7)]), lambda x, y, z: 'white_concrete' if y > TY + 10 else 'red_concrete' if (y - TY) % 4 else 'orange_concrete')
    for m in (-1, 1):
        k.lump((bx - 14, TY + 1, bz - 3, bx + 14, TY + 12, bz + 3), lambda p: np.maximum(np.sqrt((np.hypot(p[0] - bx - m * 7.5, p[1] - TY - 6) - 3.8) ** 2 + (p[2] - bz) ** 2) - 1.2, 6.4 - m * (p[0] - bx)), 'white_concrete')
    k.room((bx - 6, TY + 1, bz - 6, bx + 6, TY + 8, bz + 6), lambda p: np.hypot(p[0] - bx, p[2] - bz) - 5.2, floor=OAK, wall='red_concrete', roof='white_concrete')
    k.cut(bx - 1, TY + 1, bz - 8, bx, TY + 3, bz - 5)
    k.bed(bx - 2, TY + 1, bz + 2, 'south', 'white').bed(bx + 2, TY + 1, bz + 2, 'south', 'orange').set(bx, TY + 1, bz + 4, 'barrel[facing=up]').set(bx, TY + 2, bz + 4, LANTERN).set(bx + 4, TY + 1, bz, 'barrel[facing=up]')
    k.lump((X + 1, TY + 1, 62, X + 9, TY + 6, 72), lambda p: np.minimum(rod(p, (X + 5, TY + 2, 65), (X + 6, TY + 2, 70), 2.0, 0.6), rod(p, (X + 3.6, TY + 2.4, 64), (X + 6.4, TY + 2.4, 64.4), 1.9)), {'white_concrete': 3, 'calcite': 1})
    k.note(X + 1, TY + 1, 52, 'Milk Teeth', 'It has lost two at the front. We put one under a pillow for it. We did not know how big the coin ought to be.', facing='south')
    # The field kitchen at the foot of the tower.
    gx0, gz0, gx1, gz1 = 27, 88, 45, 101
    k.fill(gx0, 0, gz0, gx1, 0, gz1, OAK)
    for x in (gx0, gx1):
        for z in (gz0, gz1):
            k.fill(x, 1, z, x, 5, z, 'stripped_spruce_log[axis=y]')
    for i in range(8):
        for x in range(gx0 - 1, gx1 + 2):
            for z in {gz0 - 1 + i, gz1 + 1 - i}:
                k.set(x, 6 + i // 1 * 1 - i // 2, z, 'white_wool' if (x // 2) % 2 else 'red_wool')
    k.set(36, 8, 94, HANGING).set(36, 9, 94, OAK).set(30, 1, 89, 'smoker[facing=south,lit=true]').set(31, 1, 89, 'smoker[facing=south,lit=true]').set(32, 1, 89, 'water_cauldron[level=3]').set(33, 1, 89, 'crafting_table').shelves(35, 1, 88, 'south', 5, 3)
    k.table(33, 1, 94, 5, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake', 'flower_pot'), 'spruce_stairs').crates(43, 1, 91, 5, spread=2).loot(43, 1, 98, 'west').set(29, 1, 99, 'barrel[facing=up]').set(29, 2, 99, LANTERN)
    return k.finish(ground=SOIL)
