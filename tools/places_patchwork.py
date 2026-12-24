"""The places of Patchwork, copy A9.

The thought they all belong to: whoever is making this has not stopped. The land is one quilt, half made, and every place in it is a thing that sews or a thing that was sewn, caught in the middle of
its one job on the spot where that job had to be done. The needle is still in the cloth, the machine is still threaded, the pot is still warm under its cosy. Only the hands are not here, and people
have moved into the pause between two stitches.

  patchwork_scrap_cottage  a pot of tea under a cosy that is a cottage. No two of its walls match and there is a loft between the pot and the wool
  patchwork_thimble_tower  the needle on its way through the land, four hills of quilt gathered on it, and the thimble that pushed. One walks up the thread and through the eye
  patchwork_first_quilt    the quilt in its hoop. Forty-one squares are sewn and the forty-second is pinned beside the hole it was cut for. The tacking stitches are a stair
  patchwork_worn_patch     a bear that has been mended more often than it was made. It is worn through and open and somebody has moved into it
  patchwork_mending_post   the camp of the survey in the tin where the thread is kept. It says biscuits
  patchwork_cutting_floor  the machine that sews the land and the mat before it. The way down is under the cloth
  patchwork_safety_pin     new: where the land has torn, and the pin that holds both sides of it for the time being
"""

import math

import numpy as np

from craft import DIRS  # noqa: F401
from places_forms import letters, pixels, stand_on, winding  # noqa: F401
from places_local import helix  # noqa: F401
from places_outlook import around
from places_titan import CHAIN, HANGING, LANTERN, TAU, Pose, Titan, bar, bend, chain_of, cube, cutout, egg, fuse, hoop, lathe, noise, rod  # noqa: F401

FLANNEL, DENIM, WADDING, THREAD = 'cc:flannel_patch', 'cc:denim_patch', 'cc:wadding', 'cc:hem_thread'
CREAM, RUST, TEAL, MUSTARD = 'white_wool', 'red_terracotta', 'cyan_wool', 'yellow_wool'
FIELD = {FLANNEL: 3, DENIM: 3, WADDING: 2}
WHITE_ = 'white_concrete'


def draw(c):
    for place in (scrap_cottage, thimble, first_quilt, worn_patch, mending_post, cutting_floor, safety_pin):
        place(c)


def cloth(i, j, a, b, s):
    """What a place in a square of the quilt is made of. i, j say which square it is and a, b where in it, from 0 to s - 1. No two squares that touch are cut from the same cloth."""
    n = (i * 5 + j * 7 + (i * j) % 3 + (i // 3) * 2) % 10
    m = s // 2
    if n == 0:
        return FLANNEL
    if n == 1:
        return DENIM
    if n == 2:
        return (TEAL, 'light_blue_wool', CREAM)[(a // 2) % 2 + (b // 2) % 2]
    if n == 3:
        return MUSTARD if (a + b) % 4 < 2 else CREAM
    if n == 4:
        return 'red_wool' if a % 3 == 1 and b % 3 == 1 else CREAM
    if n == 5:
        return RUST if a % 4 < 3 else 'orange_wool'
    if n == 6:
        return 'white_wool' if abs(a - m) + abs(b - m) == 2 else 'red_wool' if (a, b) == (m, m) else 'pink_wool'
    if n == 7:
        return ('green_wool', 'lime_terracotta', 'yellow_terracotta')[(a // 2) % 2 + (b // 2) % 2]
    if n == 8:
        return 'cyan_terracotta' if abs(a - m) == abs(b - m) else TEAL
    return 'brown_wool' if b % 3 else 'orange_terracotta'


def patch(u, v, s=8, seam=THREAD):
    """The same for a place on a whole cloth, u to the side and v up: squares of s with a seam of thread round each and its stitches on both sides."""
    u, v = round(u), round(v)
    i, a, j, b = u // (s + 1), u % (s + 1), v // (s + 1), v % (s + 1)
    if a == s or b == s:
        return seam
    if (a in (0, s - 1) and b % 3 == 1) or (b in (0, s - 1) and a % 3 == 1):
        return 'white_wool' if cloth(i, j, a, b, s) not in ('white_wool',) else 'brown_wool'
    return cloth(i, j, a, b, s)


# the pot under its cosy

CHINA = {'smooth_quartz': 6, 'white_concrete': 2}


def scrap_cottage(c):
    k = Titan(c.build('patchwork_scrap_cottage', (98, 64, 62), 'a pot of tea under a cosy, and the cosy is a cottage put up out of what was left once the big pieces were cut. No two walls match and nobody was asked to mind. '
                      'The tea is hot. It was made for whoever is sewing this'))
    cx, cz = 47, 31
    k.disc(cx, 0, cz, 30, WADDING)
    # Under everything a mat of rings, as they are plaited out of rags.
    for x in range(cx - 30, cx + 31):
        for z in range(cz - 30, cz + 31):
            d = math.hypot((x - cx), (z - cz) * 1.1)
            if d <= 31:
                k.set(x, 0, z, (FLANNEL, 'white_wool', DENIM, 'yellow_wool')[int(d / 2.6) % 4])
    pot = lambda p, g: egg((p[0] - cx, p[1] - 14, p[2] - cz), 21 - g, 17 - g, 16.5 - g)  # noqa: E731

    def glaze(x, y, z):
        return 'blue_concrete' if y in (22, 24) or y == 5 else 'light_blue_concrete' if y == 23 and (x + z) % 3 else CHINA
    # The spout and the handle look out where the seams were left open.
    spout = [(cx + 16, 10, cz), (cx + 25, 13, cz), (cx + 32, 21, cz), (cx + 38, 32, cz), (cx + 43, 36, cz)]
    k.body((cx + 10, 1, cz - 9, 97, 46, cz + 9), lambda p: chain_of(p, spout, 7.4, 3.8), glaze, fill=CHINA)
    grip = bend([(cx - 18, 25, cz), (cx - 30, 28, cz), (cx - 38, 23, cz), (cx - 38, 14, cz), (cx - 31, 7, cz), (cx - 19, 7, cz)], 4, closed=False)
    k.body((0, 1, cz - 6, cx - 14, 36, cz + 6), lambda p: chain_of(p, grip, 3.7), lambda x, y, z: 'blue_concrete' if abs(z - cz) < 1 and (x + y) % 5 else CHINA, fill=CHINA)
    # The cosy: two pieces sewn together over the top, walls below and a roof of knitted tiles above.
    def cosy(p, a, b, d):
        x, y, z = np.abs(p[0] - cx) / a, np.maximum(p[1], 0) / b, np.abs(p[2] - cz) / d
        return ((x ** 2.6 + y ** 2.6) ** (2 / 2.6) + z ** 2.2) ** (1 / 2.1) * d - d

    def wool(x, y, z):
        s = 1 if z >= cz else -1
        if abs(z - cz) <= 1:
            return THREAD if (y // 2) % 2 else 'red_wool'
        if y <= 2:
            return ('red_wool', 'white_wool')[(x + z) % 2]
        if y >= 24:
            row = (y - 24) // 3
            a = (x + (2 if row % 2 else 0)) % 5
            deep = (y - 24) % 3
            tone = ('brown_wool', 'orange_terracotta', 'orange_wool')[(row * 2 + (x // 5) * 3) % 3]
            return 'brown_terracotta' if deep == 0 and a in (0, 4) or deep == 1 and a == 0 else tone
        if y in (22, 23):
            return THREAD
        return patch(x - cx + 90 + (0 if s > 0 else 33), y + 24, 8)
    outer, inner = (30, 47, 24), (26.6, 43.6, 20.6)
    k.body((cx - 32, 1, cz - 26, cx + 32, 50, cz + 26), lambda p: np.maximum(cosy(p, *outer), -cosy(p, *inner)), [wool, WADDING], fill=WADDING)
    k.hole((cx - 27, 1, cz - 21, cx + 27, 44, cz + 21), lambda p: np.maximum(cosy(p, *inner), -np.minimum(np.minimum(chain_of(p, spout, 7.4, 3.8), chain_of(p, grip, 3.7)), pot(p, 0))))
    k.body((cx - 23, 1, cz - 18, cx + 23, 32, cz + 18), lambda p: pot(p, 0), glaze, fill=CHINA)
    # Two floors in the pot, and a stair in the middle of them.
    k.room((cx - 20, 5, cz - 16, cx + 20, 14, cz + 16), lambda p: pot(p, 2.4), floor='oak_planks', wall='white_terracotta', roof='oak_planks')
    k.room((cx - 20, 16, cz - 16, cx + 20, 30, cz + 16), lambda p: pot(p, 2.4), floor='birch_planks', wall='white_terracotta', roof='white_terracotta')
    k.spiral(cx - 9, cz - 4, 5, 15, 'spruce', 'spruce_fence')
    k.set(cx - 9, 17, cz - 4, LANTERN)
    # In by the door, under the wool, over to the pot and up through the hole in it.
    for y in range(1, 17):
        for x in range(-5, 6):
            d = math.hypot(x, max(0, y - 11))
            if d <= 5.4:
                z = max(z for z in range(cz + 10, cz + 28) if not k.empty(cx + x, y, z))
                k.set(cx + x, y, z, THREAD if d > 4.3 or y == 1 else ('red_wool' if x % 4 else 'red_concrete'))
    for x, y in ((3, 7), (2, 7), (3, 8), (2, 8)):
        k.set(cx + x, y, max(z for z in range(cz + 10, cz + 28) if not k.empty(cx + x, y, z)) + 1, 'yellow_concrete')
    k.air(cx - 1, 1, cz + 17, cx, 3, cz + 26).fill(cx - 1, 3, cz + 22, cx, 3, cz + 25, 'red_wool')
    for half in ('lower', 'upper'):
        k.set(cx - 1, 1 + (half == 'upper'), cz + 23, 'spruce_door[facing=north,half=%s,hinge=left,open=false]' % half).set(cx, 1 + (half == 'upper'), cz + 23, 'spruce_door[facing=north,half=%s,hinge=right,open=false]' % half)
    k.flight(cx - 2, 1, cz + 17, 'north', 4, 4, 'spruce_stairs', under='spruce_planks').air(cx - 2, 5, cz + 10, cx + 1, 8, cz + 14).fill(cx - 2, 4, cz + 9, cx + 1, 4, cz + 13, 'spruce_planks')
    # Windows that were sewn on. They are cut through as well.
    for x, y in ((-18, 12), (18, 12), (-13, 27), (13, 27)):
        for a in range(-4, 5):
            for b in range(-4, 5):
                near = [z for z in range(cz + 5, cz + 28) if not k.empty(cx + x + a, y + b, z)]
                if not near:
                    continue
                z = max(near)
                if max(abs(a), abs(b)) == 4 or a == 0 or b == 0:
                    k.set(cx + x + a, y + b, z, 'white_wool' if max(abs(a), abs(b)) == 4 else 'spruce_planks')
                else:
                    k.set(cx + x + a, y + b, z, 'yellow_stained_glass')
                    for d in range(1, 6):
                        if k.get(cx + x + a, y + b, z - d) in ('wadding',) or d < 4 and y > 20:
                            k.set(cx + x + a, y + b, z - d, 'air')
        k.fill(cx + x - 4, y - 5, max(z for z in range(cz + 5, cz + 28) if not k.empty(cx + x, y - 5, z)) + 1, cx + x + 4, y - 5, max(z for z in range(cz + 5, cz + 28) if not k.empty(cx + x, y - 5, z)) + 1, 'lime_wool')
        for a in (-3, 0, 3):
            k.set(cx + x + a, y - 4, max(z for z in range(cz + 5, cz + 28) if not k.empty(cx + x, y - 5, z)), ('red_wool', 'yellow_wool', 'pink_wool')[(a + x) % 3])
    k.pierce(cx - 12, 8, cz + 6, 'south', 3, 3, 'glass_pane', back=1, far=8).pierce(cx + 11, 8, cz + 6, 'south', 3, 3, 'glass_pane', back=1, far=8).pierce(cx, 20, cz + 10, 'south', 5, 4, 'glass_pane', back=1, far=6)
    # Behind the pot, between the china and the wool, somebody has laid boards up to the top.
    ways = {}
    for i in range(400):
        t = i / 399
        q, y = math.radians(196 + 146 * t), 1 + 32 * t
        lim = (1 - (min(y + 1.5, 42) / 43.6) ** 2.6) ** (1 / 2.6)
        for w in np.arange(0.6, 3.5, 0.45):
            x, z = round(cx + math.cos(q) * (26.6 * lim - w)), round(cz + math.sin(q) * (20.6 * lim ** 0.8 - w))
            ways.setdefault((x, z), y)
    for (x, z), y in ways.items():
        h = round(y * 2)
        low = (h - 1) // 2 if h % 2 == 0 else h // 2
        k.air(x, low + 1, z, x, low + 3, z)
    for (x, z), y in ways.items():
        h = round(y * 2)
        k.set(x, h // 2 if h % 2 else h // 2 - 1, z, 'oak_slab[type=bottom]' if h % 2 else 'oak_planks')
    # The loft under the pompom.
    loft = lambda p: np.maximum(cosy(p, *inner), 33 - p[1])  # noqa: E731
    top = {(x, z) for x, y, z in k.mask((cx - 26, 33, cz - 20, cx + 26, 33, cz + 20), loft).cells()}
    keep = {(x, z) for (x, z), y in ways.items() if y > 28.6}
    for x, z in top:
        if (x, z) not in keep and k.empty(x, 32, z):
            k.set(x, 32, z, 'oak_planks')
    # The spout is a stair with the weather at the end of it.
    k.hole((cx + 8, 3, cz - 8, 97, 46, cz + 8), lambda p: chain_of(p, [(cx + 14, 10, cz)] + spout[1:] + [(cx + 47, 39.4, cz)], 5.6, 2.3))
    k.trail([(cx + 12, 6, cz), (cx + 33, 15, cz)], 3, 'smooth_quartz_slab', full='smooth_quartz', under=('smooth_quartz', 2), clear=4)
    k.trail([(cx + 36, 29, cz), (cx + 42, 33, cz)], 3, 'smooth_quartz_slab', full='smooth_quartz', under=('smooth_quartz', 2), clear=4)
    k.fill(cx + 35, 14, cz - 1, cx + 35, 28, cz + 1, 'smooth_quartz').air(cx + 33, 15, cz - 1, cx + 34, 32, cz + 1).ladder(cx + 34, cz, 15, 28, 'west', back='smooth_quartz').fill(cx + 33, 14, cz - 1, cx + 34, 14, cz + 1, 'smooth_quartz')
    k.room((cx + 6, 5, cz - 3, cx + 14, 9, cz + 3), floor='oak_planks')
    # The pompom nobody can walk past.
    k.body((cx - 9, 44, cz - 9, cx + 9, 63, cz + 9), lambda p: np.sqrt((p[0] - cx) ** 2 + (p[1] - 53) ** 2 + (p[2] - cz) ** 2) - 7.4 - 0.9 * np.sin(p[0] * 2.3 + p[1] * 1.1) * np.sin(p[2] * 2.1 - p[1] * 1.7), {'red_wool': 4, 'white_wool': 2, 'pink_wool': 1}, fill='red_wool')
    # The kitchen.
    k.table(cx - 3, 5, cz + 2, 5, 3, 'spruce', ('cake', 'candle[candles=3,lit=true]', 'flower_pot', 'white_carpet'), chairs='spruce_stairs').stove(cx + 1, 5, cz - 9, 'south', pipe=0).set(cx + 2, 5, cz - 9, 'cauldron').set(cx + 3, 5, cz - 9, 'spruce_slab[type=top]').set(cx + 4, 5, cz - 9, 'barrel[facing=up]').set(cx + 4, 6, cz - 9, 'potted_fern')
    k.shelves(cx - 6, 5, cz - 9, 'south', 5, 3).rug(cx - 10, cz + 3, cx - 7, cz + 7, 5, 'red', 'white').set(cx + 5, 13, cz + 3, HANGING).set(cx - 5, 13, cz + 3, HANGING).set(cx - 12, 5, cz + 2, 'loom[facing=east]').set(cx - 12, 5, cz + 3, 'barrel[facing=east]')
    k.note(cx - 5, 5, cz + 8, 'Not Finished', 'This was meant to be a shed. We ran out of the right colour on the east wall. We did not run out of the wrong colours.',
           'Nobody has asked for a different one. We think it is the nicest wall.', facing='north').loot(cx - 11, 5, cz - 3, 'east', kind='barrel')
    # The bedroom, where it is warmest.
    k.bed(cx + 8, 16, cz - 7, 'north', 'red').bed(cx + 10, 16, cz - 7, 'north', 'cyan').set(cx + 9, 16, cz - 8, 'spruce_slab[type=top]').set(cx + 9, 17, cz - 8, 'candle[candles=2,lit=true]').rug(cx + 3, cz - 2, cx + 11, cz + 3, 16, 'yellow', 'white').chair(cx + 13, 16, cz + 3, 'west', 'spruce_stairs')
    k.shelves(cx - 3, 16, cz - 12, 'south', 5, 3).desk(cx - 11, 16, cz + 6, 'east', 3, 'spruce').stand(cx - 13, 16, cz + 1, yaw=270, look='eiderdown').set(cx, 28, cz, 'iron_chain[axis=y]').set(cx, 27, cz, HANGING)
    k.note(cx + 6, 16, cz + 7, 'By The Bed', 'It is still warm to the wall. We moved in when it had gone down to the second blue band.', 'It has not gone down since. Somebody is going to want this tea.\nWe have agreed to say that we are the leaves.', facing='north')
    # The loft: the box with the pieces that are left.
    y = 33
    k.loot(cx + 8, y, cz - 6, 'south').set(cx + 9, y, cz - 6, 'barrel[facing=up]').set(cx + 9, y + 1, cz - 6, LANTERN).set(cx - 9, y, cz + 5, 'loom[facing=north]').set(cx - 8, y, cz + 5, 'spruce_slab[type=top]').set(cx - 8, y + 1, cz + 5, 'candle[candles=2,lit=true]').chair(cx - 8, y, cz + 3, 'south', 'spruce_stairs')
    for x, z, what in ((3, -8, 'red_wool'), (4, -8, 'yellow_wool'), (3, -7, 'cyan_wool'), (-3, -8, FLANNEL), (-4, -8, DENIM), (-4, -7, 'white_wool')):
        k.set(cx + x, y, cz + z, what)
    k.set(cx + 3, y + 1, cz - 8, 'white_wool').set(cx - 4, y + 1, cz - 8, 'orange_wool').bed(cx + 1, y, cz + 6, 'east', 'orange').rug(cx - 3, cz - 2, cx + 2, cz + 2, y, 'cyan', 'yellow')
    k.note(cx + 6, y, cz + 4, 'What Is Left', 'Forty-one squares went into the big one. This is what they were cut out of, the edges and the corners.', 'We have made a house of it. We would like to know what she is making of the rest.', facing='north')
    for x, z in ((-20, 8), (-14, 14), (18, 13), (14, -16), (-10, -18)):
        k.soft(cx + x, 1, cz + z, 'barrel[facing=up]')
    return k.finish(ground=WADDING)


def thimble(c):
    k = Titan(c.build('patchwork_thimble_tower', (104, 96, 64), 'a needle halfway through its stitch, with the thimble still pushing it. The cloth has been gathered up for it into a hill, and the thread runs off along the seam as far as anybody has walked'))
    cz = 31
    foot, eye = np.array((78.0, -6.0, cz)), np.array((42.0, 60.0, cz))
    long = float(np.linalg.norm(eye - foot))
    way = (eye - foot) / long
    lean = Pose(tuple(foot), roll=-math.degrees(math.atan2(foot[0] - eye[0], eye[1] - foot[1])))
    axis = lambda y: (float(foot[0] + (eye[0] - foot[0]) * (y - foot[1]) / (eye[1] - foot[1])), float(cz))  # noqa: E731
    # The hill is the cloth, gathered in the fingers. Squares run over it and it bears people.
    def hill(p):
        x, y, z = np.broadcast_arrays(*p)
        fold = 15.5 * np.exp(-((x - 66 - 5 * np.sin(z * 0.09)) / 12.5) ** 2) + 9 * np.exp(-((x - 32 + 6 * np.sin(z * 0.07 + 1)) / 11) ** 2) + 1.5 * np.sin(z * 0.24 + x * 0.05)
        edge = np.maximum(np.abs(x - 52) / 50, np.abs(z - cz) / 30)
        return y - 1 - np.maximum(0, fold) * np.clip((1 - edge) * 4, 0, 1)
    top = {}
    got = k.mask((1, 0, 0, 102, 26, 63), hill)
    for x, y, z in got.cells():
        top[x, z] = max(y, top.get((x, z), 0))
    k.write(got.o, got.m, lambda x, y, z: patch(x + 4, z + 3, 8) if y >= top[x, z] - 1 else WADDING)
    # The needle: steel, with an eye one can stand in.
    steel = {'light_gray_concrete': 5, 'iron_block': 1, 'white_concrete': 2}

    def needle(p):
        u, v, w = lean.into(p)
        r = np.interp(v, [0, 6, 60, long - 14, long - 8, long], [0.8, 3.3, 3.3, 3.6, 4.6, 3.8])
        d = np.maximum(np.hypot(u, w * np.where(v > long - 17, 1.0, 1.0)) - r, np.maximum(-v, v - long))
        slot = np.maximum(np.hypot(u, np.maximum(0, np.abs(v - long + 9) - 4.2)) - 1.7, 0 * w - 1)
        return np.maximum(d, -slot)
    k.body((20, 0, cz - 8, 100, 72, cz + 8), needle, steel, fill='light_gray_concrete')
    # The thimble, pressed on the end. Its pits are in rows and its rim is rolled.
    def tin(p, g=0.0):
        u, v, w = lean.into(p)
        v = v - long + 2
        return np.maximum(np.hypot(u, w) - np.interp(v, [0, 2, 5, 30, 31, 33], [9.6, 11.4, 12.2, 14.6, 16, 16]) + g, np.maximum(g * 1.2 - v, v - 33))

    def pits(x, y, z):
        u, v, w = lean.into((x, y, z))
        v = v - long + 2
        a = math.atan2(w, u) / TAU
        if v > 29:
            return 'light_gray_concrete'
        if 23 < v <= 25:
            return 'yellow_concrete' if int(a * 30) % 2 else 'light_gray_concrete'
        n = int(v // 3)
        return 'gray_concrete' if v < 23 and v % 3 < 1.7 and (a * 26 + n * 0.5) % 1 < 0.45 else {'light_gray_concrete': 5, 'white_concrete': 1}
    k.body((2, 40, cz - 18, 62, 95, cz + 18), tin, [pits, 'light_gray_concrete'], fill='light_gray_concrete')
    bowl = lambda p: (lambda q: np.maximum(np.hypot(q[0], q[2]) - np.interp(q[1] - long + 2, [0, 5, 30, 40], [9.4, 10.2, 12.6, 13.2]), 2.6 - (q[1] - long + 2)))(lean.into(p))  # noqa: E731
    k.hole((2, 40, cz - 18, 62, 95, cz + 18), bowl)
    # The thread. It is as thick as a road and goes through the eye the way a road goes through a gate.
    ex, ey = float(foot[0] + way[0] * (long - 9)), float(foot[1] + way[1] * (long - 9))
    red = {'red_wool': 5, 'red_concrete': 1}
    front = bend([(101, 2, 47), (94, 5, 56), (82, 13, 59), (69, 22, 56), (58, 32, 50), (51, 41, 43), (ex + 1, ey - 5, 37), (ex, ey - 4, cz)], 4, closed=False)
    k.lump((38, 0, cz - 4, 103, 60, 63), lambda p: chain_of(p, [(x, y - 2, z) for x, y, z in front], 2.0), red)
    tail = bend([(ex, ey - 4, cz), (ex - 2, ey - 7, 24), (ex - 7, 34, 15), (30, 18, 9), (22, 6, 8), (12, 3.4, 12), (5, 3.4, 20)], 4, closed=False)
    k.lump((1, 0, 0, 52, 60, cz + 4), lambda p: chain_of(p, [(x, y - 2, z) for x, y, z in tail], 1.8, 1.2), red)
    k.trail(front, 2.6, 'mangrove_slab', full='red_wool', clear=3)
    k.air(math.floor(ex) - 1, round(ey) - 4, cz - 2, math.floor(ex) + 1, round(ey) - 1, cz + 3)
    # The stitches it has made so far, up and down along the seam.
    for n in range(3):
        x = 92 - n * 13
        k.lump((x - 8, 0, 0, x + 8, 12, 12), lambda p, x=x: np.maximum(np.abs(np.hypot(p[0] - x, (p[1] - 1.5) * 1.15) - 5.4) - 1.2, np.maximum(np.abs(p[2] - 7) - 1.4, -p[1])), red, soft=False)
    # From the eye into the thimble, and two floors in it.
    lx = round(axis(58)[0])
    k.fill(lx - 1, round(ey) - 3, cz - 2, lx + 1, 65, cz - 1, 'light_gray_concrete').air(lx, round(ey) - 4, cz, lx, 67, cz)
    low = round(ey) - 4
    k.fill(lx - 1, low - 1, cz - 1, math.floor(ex) + 1, low - 1, cz + 1, 'red_wool').fill(lx - 1, low - 2, cz, math.floor(ex), low - 2, cz, 'red_wool').air(lx, low, cz, math.floor(ex) + 1, low + 2, cz + 1)
    k.ladder(lx, cz, low, 65, 'south', back='light_gray_concrete')
    for y, what in ((65, 'spruce_planks'), (77, 'oak_planks')):
        for x, _, z in k.mask((2, y, cz - 18, 62, y, cz + 18), bowl).cells():
            if (x, z) != (lx, cz):
                k.set(x, y, z, what)
    for x, y, z in k.mask((2, 58, cz - 18, 62, 65, cz + 18), bowl).cells():
        if y < 65 and (x, z) != (lx, cz):
            k.set(x, y, z, 'light_gray_concrete')
    sx = round(axis(72)[0])
    k.spiral(sx, cz + 6, 66, 77, 'spruce', 'spruce_fence')
    k.set(sx, 79, cz + 6, LANTERN)
    for a in range(0, 360, 40):
        for y in (68, 72):
            q = math.radians(a + (y == 72) * 20)
            x = round(axis(y)[0] + math.cos(q) * 10)
            z = round(cz + math.sin(q) * 9)
            way_ = 'east' if abs(math.cos(q)) > 0.7 and math.cos(q) > 0 else 'west' if abs(math.cos(q)) > 0.7 else 'south' if math.sin(q) > 0 else 'north'
            k.pierce(x, y, z, way_, 2, 2, 'light_blue_stained_glass', back=1, far=7)
    for z in (18, 44):
        for i in range(3):
            k.fill(37 - i, 84 + i, z, 37 - i, 85 + i, z, 'light_gray_concrete')
    mx = round(axis(66)[0])
    k.table(mx - 1, 66, cz - 3, 3, 2, 'spruce', ('candle[candles=3,lit=true]', 'white_carpet', 'flower_pot'), chairs='spruce_stairs').bed(mx - 5, 66, cz - 5, 'north', 'red').set(mx - 6, 66, cz - 5, 'barrel[facing=up]').set(mx - 6, 67, cz - 5, LANTERN)
    k.shelves(mx + 1, 66, cz - 8, 'south', 4, 2).loot(mx - 7, 66, cz + 1, 'east', kind='barrel').set(mx - 7, 66, cz + 2, 'loom[facing=east]').rug(mx - 5, cz + 3, mx - 2, cz + 6, 66, 'red', 'yellow')
    k.note(mx + 5, 66, cz - 4, 'Pushing', 'There ought to be a finger in here.', 'It is still pushing. You can put your hand flat on the floor and feel it. It gives about a stitch a year.', facing='west')
    dx = round(axis(78)[0])
    k.loot(dx - 8, 78, cz - 2, 'east').set(dx - 8, 78, cz - 1, 'barrel[facing=up]').set(dx - 8, 79, cz - 1, LANTERN).chair(dx - 7, 78, cz + 3, 'west', 'spruce_stairs').chair(dx - 7, 78, cz + 5, 'west', 'spruce_stairs')
    k.fill(dx + 5, 78, cz - 5, dx + 5, 82, cz - 5, 'spruce_fence').set(dx + 5, 83, cz - 5, 'red_wool').set(dx + 4, 83, cz - 5, 'red_wool').set(dx + 4, 82, cz - 5, 'white_wool')
    k.note(dx - 6, 78, cz - 4, 'Lookout', 'It is a thimble. We know it is a thimble. We use it as a tower because the plan said tower and the plan was wrong in the best way.',
           'From the top you can see six fields and a seam. All of them are in the right place. It is a comfort and nobody likes to say so.', facing='south')
    # Under the fold it is quiet, and one can see where the point comes through.
    hollow = lambda p: np.minimum(np.maximum(np.hypot(p[2] - 43, np.maximum(0, p[1] - 5)) - 2.6, 2 - p[1]), np.maximum(egg((p[0] - 64, p[1] - 3, p[2] - 41), 9, 7.4, 7), 2 - p[1])) + 0 * p[0]  # noqa: E731
    k.room((40, 2, 32, 92, 11, 52), hollow, within=got, floor='spruce_planks', wall=WADDING, roof=WADDING)
    k.bed(60, 2, 38, 'west', 'yellow').set(64, 2, 36, 'crafting_table').set(65, 2, 36, 'barrel[facing=up]').set(65, 3, 36, LANTERN).loot(68, 2, 38, 'west', kind='barrel').set(67, 2, 45, 'spruce_slab[type=top]').set(67, 3, 45, 'candle[candles=3,lit=true]').rug(61, 41, 65, 44, 2, 'cyan', 'white')
    k.note(61, 2, 46, 'Under The Fold', 'Mind the needle. It has come a hand further since we put the bed in.', 'We have worked out where it will be when we are old. We have put the bed on the other side.', facing='north')
    return k.finish(ground=WADDING)


def first_quilt(c):
    k = Titan(c.build('patchwork_first_quilt', (92, 86, 68), 'the quilt itself in its hoop, forty-one squares sewn and the forty-second pinned beside the place it was cut for. What does not fit in the hoop lies on the ground. '
                      'In front of it is the corner of the spare room where it was begun, in the size it was, with the kettle on'))
    cx, cy, cz = 45, 42, 24
    frame = Pose((cx, cy, cz), pitch=-8)
    face = lambda y: cz - (y - cy) * math.tan(math.radians(8))  # noqa: E731
    wood = {'stripped_oak_wood[axis=y]': 4, 'oak_planks': 2}
    # What hangs out of the hoop and lies in folds. It is the road up to it.
    top = {}

    def lie(p):
        x, y, z = np.broadcast_arrays(*p)
        folds = 1.7 * np.sin(x * 0.33 + z * 0.12) * np.clip((z - 30) / 12, 0, 1) + 1.2 * np.sin(z * 0.45 - x * 0.09) * np.clip((z - 34) / 10, 0, 1)
        h = 1.4 + 9.5 * np.exp(-(np.maximum(0, z - 27) / 7.5) ** 1.3) + np.maximum(0, folds)
        edge = np.maximum(np.abs(x - cx) - 36 + 2.2 * np.sin(z * 0.5), z - 63 + 2.4 * np.sin(x * 0.4))
        return np.maximum(np.maximum(y - h, edge), 26 - z)
    got = k.mask((2, 0, 24, 90, 14, 67), lie)
    for x, y, z in got.cells():
        top[x, z] = max(y, top.get((x, z), 0))
    k.write(got.o, got.m, lambda x, y, z: patch(x + 5, 64 - z, 8) if y >= top[x, z] - 1 else WADDING)
    # The hoop, its screw and the two feet it stands on.
    for s in (-1, 1):
        for z in (7, 41):
            k.lump((0, 0, 2, 91, 48, 48), lambda p, s=s, z=z: bar(p, (cx + s * 38, 0, z), (cx + s * 38.5, cy + 2, cz - (z - 24) * 0.05), 1.7), wood)
        k.lump((0, 0, 0, 91, 6, 50), lambda p, s=s: bar(p, (cx + s * 38, 2.4, 3), (cx + s * 38, 2.4, 45), 2.2), wood)

    def rings(p):
        u, v, w = frame.into(p)
        r = np.hypot(u, v)
        return np.minimum(np.maximum(np.abs(r - 34.6) - 1.5, np.abs(w) - 2.8), np.maximum(np.abs(r - 38) - 1.4, np.abs(w) - 2.1))
    box = 2, 1, 10, 90, 85, 38

    def sewn(p):
        u, v, w = frame.into(p)
        gone = np.maximum(np.maximum(9.5 - u, u - 18.5), np.maximum(9.5 - v, v - 18.5))
        return np.maximum(np.maximum(np.hypot(u, v) - 34, np.abs(w) - 1.5), -gone)

    def front(x, y, z):
        u, v, w = frame.into((x, y, z))
        if w > -0.5:
            if 8.4 <= u <= 19.6 and 8.4 <= v <= 19.6:
                return THREAD
            return patch(u + 100, v + 100, 9)
        return 'pink_wool' if (round(u) + round(v)) % 6 == 0 else 'white_wool' if (round(u) - round(v)) % 6 == 0 else FLANNEL
    k.body(box, sewn, front, fill=WADDING)
    k.lump(box, rings, wood)
    k.fill(cx - 4, 79, 16, cx + 4, 83, 20, 'light_gray_concrete').fill(cx - 7, 80, 17, cx + 7, 82, 19, 'light_gray_concrete').fill(cx + 7, 78, 18, cx + 8, 84, 18, 'light_gray_concrete').fill(cx - 1, 79, 15, cx, 83, 21, 'oak_planks')
    # The forty-second. It is the right size and never goes in.
    tag = Pose((cx + 24, cy + 1, face(cy) + 4), pitch=-8, roll=12)
    k.body((50, 28, 18, 90, 56, 40), lambda p: (lambda q: np.maximum(np.maximum(np.abs(q[0]) - 4.6, np.abs(q[1]) - 4.6), np.abs(q[2]) - 0.8))(tag.into(p)),
           lambda x, y, z: (lambda q: 'white_wool' if max(abs(q[0]), abs(q[1])) > 3.8 else 'yellow_concrete' if math.hypot(q[0], q[1]) < 1.6 else 'light_blue_wool' if (round(q[0]) + round(q[1])) % 2 else 'light_blue_concrete')(tag.into((x, y, z))))
    a, b = tag.out(-7, 5.6, 2.2), tag.out(6, 1.5, 1.2)
    k.lump((50, 28, 18, 91, 60, 44), lambda p: bar(p, a, b, 0.8), 'light_gray_concrete')
    k.lump((50, 28, 18, 91, 60, 44), lambda p: np.sqrt(sum((p[i] - a[i]) ** 2 for i in range(3))) - 2.7, {'red_concrete': 6, 'red_wool': 1})
    # The tacking thread runs up across the squares in long stitches, and it bears people.
    n = 0
    y, x = 9, 13
    while y <= 51:
        z = round(face(y)) + 2
        for d in (0, 1):
            k.set(x, y, z + d, 'smooth_quartz_stairs[facing=east]').air(x, y + 1, z + d, x, y + 3, z + d)
            k.set(x, y - 1, z + d, 'white_wool' if n % 7 else 'red_wool')
        x, y, n = x + 1, y + 1, n + 1
    z = round(face(51)) + 2
    k.fill(x - 1, 51, z - 3, 63, 51, z + 1, 'white_wool').air(x - 1, 52, z - 1, 63, 55, z + 1).fill(x, 52, z + 1, 63, 52, z + 1, 'white_carpet')
    # Behind the empty square somebody has sewn a pocket on. It is off a pair of work trousers.
    k.body((48, 44, 2, 70, 68, 24), lambda p: np.maximum(cube((p[0] - 59, p[1] - 56, p[2] - 14), 9.4, 8.6, 7.4, 2.4), p[2] - face(p[1]) + 1.4), lambda i, j, m: 'orange_terracotta' if m < 9 and (abs(i - 59) == 7 or j in (50, 62) or abs(j - 58 - abs(i - 59) * 0.5) < 0.6) else 'waxed_copper_block' if m < 8 and abs(i - 59) == 8 and j == 63 else DENIM, fill=DENIM)
    k.room((51, 52, 8, 67, 62, 24), lambda p: np.maximum(np.maximum(np.abs(p[0] - 59) - 7.4, 8.4 - p[2]), p[2] - face(p[1]) + 1.2), floor='birch_planks', wall='white_wool', roof='white_wool')
    k.hole((54, 52, 14, 63, 61, 30), lambda p: np.maximum(np.maximum(np.abs(p[0] - 59) - 4.6, 51.6 - p[1]), np.abs(p[2] - face(p[1])) - 3))
    k.bed(53, 52, 11, 'north', 'light_blue').set(54, 52, 10, 'birch_slab[type=top]').set(54, 53, 10, 'candle[candles=3,lit=true]').loot(65, 52, 11, 'west').set(65, 52, 12, 'barrel[facing=west]').set(65, 53, 12, LANTERN).set(59, 52, 9, 'loom[facing=south]').set(60, 52, 9, 'birch_slab[type=top]').set(60, 53, 9, 'flower_pot')
    k.rug(57, 12, 61, 15, 52, 'yellow', 'white').set(59, 62, 13, HANGING).note(64, 52, 16, 'The Forty-Second', 'We have measured the hole and we have measured the square. They are the same.', 'We held it up. It fitted. We let go and it was pinned to the side again.\nIt is not for us to put in.', facing='west')
    # The corner of the spare room, on a Thursday.
    x0, z0, y = 60, 43, 4
    k.fill(x0, 1, z0, x0 + 14, y - 1, z0 + 12, 'spruce_planks').air(x0, y, z0, x0 + 14, 12, z0 + 12)
    ragged = [6, 6, 7, 6, 6, 5, 6, 6, 5, 4, 4, 3, 2, 2, 1]
    for i in range(15):
        for j in range(ragged[14 - i]):
            k.set(x0 + i, y + j, z0, 'white_concrete' if j == 0 else 'pink_terracotta' if i % 3 == 0 else 'white_terracotta')
        if i < 13:
            for j in range(ragged[i]):
                k.set(x0 + 14, y + j, z0 + i, 'white_concrete' if j == 0 else 'pink_terracotta' if i % 3 == 0 else 'white_terracotta')
    k.fill(x0 + 9, y + 2, z0, x0 + 11, y + 3, z0, 'glass_pane').set(x0 + 8, y + 3, z0 + 1, 'yellow_wool').set(x0 + 12, y + 3, z0 + 1, 'yellow_wool').set(x0 + 8, y + 2, z0 + 1, 'yellow_wool').set(x0 + 12, y + 2, z0 + 1, 'yellow_wool')
    k.bed(x0 + 11, y, z0 + 3, 'east', 'white')
    for dx, dz in ((10, 2), (11, 2), (12, 2), (10, 4), (11, 4), (12, 4), (10, 3)):
        k.soft(x0 + dx, y, z0 + dz, 'birch_fence')
    k.rug(x0 + 4, z0 + 4, x0 + 9, z0 + 8, y, 'red', 'white').chair(x0 + 6, y, z0 + 9, 'north', 'spruce_stairs').set(x0 + 5, y, z0 + 9, 'spruce_slab[type=top]').set(x0 + 5, y + 1, z0 + 9, 'candle[candles=1,lit=true]').set(x0 + 7, y, z0 + 9, 'cyan_wool')
    k.set(x0 + 2, y, z0 + 1, 'smoker[facing=south,lit=true]').set(x0 + 2, y + 1, z0 + 1, 'decorated_pot[facing=south]').set(x0 + 3, y, z0 + 1, 'barrel[facing=up]').set(x0 + 4, y, z0 + 1, 'cauldron').loot(x0 + 5, y, z0 + 1, 'south', kind='barrel').set(x0 + 3, y + 1, z0 + 1, LANTERN)
    k.fill(x0 + 12, y, z0 + 9, x0 + 12, y + 3, z0 + 9, 'spruce_fence').set(x0 + 12, y + 4, z0 + 9, 'shroomlight').set(x0 + 12, y + 5, z0 + 9, 'yellow_carpet')
    k.note(x0 + 7, y, z0 + 5, 'Left on the Frame', 'It was meant to be a cot cover. Forty-one squares are sewn and the forty-second is pinned. It is cut to the right size and never goes in.',
           'The kettle is hot. The tea on the table is hot. There is a cardigan on the chair and it is warm. Nobody is in the house.', facing='south')
    for n in range(3):
        k.fill(x0 + 3 + n * 2, y - 2 + (n == 0) * 0, z0 + 13 + n, x0 + 6 + n, y - 1 - n, z0 + 13 + n, 'spruce_planks')
    k.zone('subject', x0 + 6, y, z0 + 7, x0 + 6, y, z0 + 7)
    return k.finish(ground=WADDING)


def worn_patch(c):
    k = Titan(c.build('patchwork_worn_patch', (92, 76, 84), 'the bear the quilt was for. It has been held so much that it wore through in the middle, and whatever the next copy was made from was lifted out of it there. '
                      'What was left of the stuffing lies in its lap'))
    cx = 45
    fur = {'packed_mud': 4, 'brown_mushroom_block': 4, 'terracotta': 1}
    head = Pose((cx + 1, 52, 31), pitch=7, roll=8)
    trunk = lambda p, g=0.0: egg((p[0] - cx, p[1] - 22, p[2] - 29), 20 - g, 22.5 - g, 17 - g)  # noqa: E731
    skull = lambda p, g=0.0: egg(head.into(p), 16 - g, 14.4 - g, 14 - g)  # noqa: E731
    # Trunk first, then arms and legs, each cut from what there was.
    k.body((cx - 22, 1, 8, cx + 22, 46, 50), lambda p: np.maximum(trunk(p), 0.6 - p[1]), [lambda x, y, z: patch(x - cx + (94 if z > 29 else 121), y + 4, 8), WADDING], fill=WADDING)
    limbs = (([(cx - 17, 36, 31), (cx - 28, 25, 40), (cx - 23, 14, 50)], 6.6, 5.8, lambda x, y, z: FLANNEL if (y + z // 2) % 9 else THREAD),
             ([(cx + 17, 36, 31), (cx + 30, 24, 35), (cx + 34, 7.5, 42)], 6.6, 5.8, lambda x, y, z: (MUSTARD if (y + x // 3) % 4 < 2 else 'white_wool') if y > 9 else fur),
             ([(cx - 11, 9, 34), (cx - 17, 8.4, 68)], 9.4, 8.6, lambda x, y, z: DENIM if z % 11 else THREAD),
             ([(cx + 12, 9, 34), (cx + 20, 8.4, 66)], 9.4, 8.6, lambda x, y, z: (TEAL, 'light_blue_wool', 'white_wool')[(z // 3) % 2 + (y // 3) % 2] if z % 13 else THREAD))
    for points, r0, r1, skin in limbs:
        k.body((0, 1, 20, 91, 48, 82), lambda p, points=points, r0=r0, r1=r1: np.maximum(np.maximum(chain_of(p, points, r0, r1), 0.6 - p[1]), -trunk(p, 1.0)), skin, fill=WADDING)
    for fx, fz in ((cx - 17.6, 72), (cx + 20.8, 70)):
        k.body((0, 1, 60, 91, 24, 83), lambda p, fx=fx, fz=fz: np.maximum(egg((p[0] - fx, p[1] - 9.6, p[2] - fz), 9.4, 10.6, 5), 0.6 - p[1]),
               lambda x, y, z, fx=fx, fz=fz: ('white_wool' if math.hypot(x - fx, y - 8.6) > 5.6 else 'pink_wool') if z > fz + 1 and (math.hypot(x - fx, y - 8.6) < 6.6 or min(math.hypot(x - fx - a, y - 16.4 + abs(a) * 0.3) for a in (-4.6, 0, 4.6)) < 1.7) else fur, fill=WADDING)
    # The head hangs a little. It has two ears, a muzzle and one eye that still holds.
    def face(p):
        q = head.into(p)
        d = np.minimum(skull(p), egg((q[0], q[1] + 4.4, q[2] - 12.6), 7, 5.8, 5.6))
        for s in (-1, 1):
            d = np.minimum(d, egg((q[0] - s * 12.6, q[1] - 11, q[2] + 0.6), 6.4, 6.4, 4.2))
        return d
    sew = lambda a, b: abs(a) < 0.6 and round(b) % 3 != 0  # noqa: E731

    def looks(x, y, z):
        u, v, w = head.into((x, y, z))
        if min(math.hypot(u - s * 12.6, v - 11) for s in (-1, 1)) < 4 and w > 1.4 and v > 6:
            return 'pink_wool'
        if w > 8:
            if math.hypot(u, v + 4.4) < 7 and w > 11:
                if v > -2.6 and abs(u) < 3.2 - max(0, -v - 1) * 0.2 and v < 1.6 and w > 14.4:
                    return 'brown_terracotta'
                return 'brown_concrete' if sew(u, v) and v < -2 or v < -6 and abs(abs(u) - (v + 9.4) * 1.1) < 0.8 else 'white_terracotta'
            if math.hypot(u + 6.4, v - 3.4) < 3.3:
                return 'black_concrete' if math.hypot(u + 6.4, v - 3.4) > 2.3 or (abs(u + 6.4) < 0.6 or abs(v - 3.4) < 0.6) else 'gray_concrete'
        if u > 3 and v > 6 and u < 12:
            return patch(u + 40, v + 40, 5)
        return THREAD if sew(u, v) and v > -1 else fur
    k.body((cx - 24, 34, 8, cx + 28, 75, 56), face, looks, fill=WADDING)
    # It is hollow. The seam in front has gone, and in the back there is a place one can see through.
    k.room((cx - 20, 9, 10, cx + 20, 42, 46), lambda p: trunk(p, 3.2), floor='white_wool', wall=WADDING, roof=WADDING)
    torn = lambda p, g=0.0: np.maximum(np.abs(p[0] - cx - 1.3 * np.sin(p[1] * 0.9)) - np.maximum(0, 6.2 * (1 - ((p[1] - 19) / 13) ** 2)) - g, 32 - p[2])  # noqa: E731
    k.lump((cx - 9, 7, 32, cx + 9, 33, 50), lambda p: np.maximum(np.maximum(torn(p, 1.4), trunk(p)), -trunk(p, 1.2)), lambda x, y, z: 'red_wool' if y % 4 < 2 else WADDING)
    k.hole((cx - 8, 9, 32, cx + 8, 32, 50), torn)
    k.hole((cx - 6, 20, 8, cx + 6, 28, 18), lambda p: np.hypot((p[0] - cx) / 6.2, (p[1] - 24) / 4.2) - 1 + 0 * p[2])
    back = min(z for z in range(6, 26) if not k.empty(cx + 8, 24, z)) + 1
    for x in range(cx - 6, cx + 7):
        for y in range(19, 30):
            if math.hypot((x - cx) / 6.2, (y - 24) / 4.2) <= 1:
                if math.hypot((x - cx) / 6.2, (y - 24) / 4.2) > 0.72:
                    k.set(x, y, back, 'white_stained_glass')
                elif x % 3 == 0:
                    k.set(x, y, back, CHAIN)
                elif y % 3 == 0:
                    k.set(x, y, back, 'iron_chain[axis=x]')
    # The stuffing has run out over its lap.
    lap = lambda p: np.minimum(np.minimum(egg((p[0] - cx, p[1] - 1, p[2] - 47), 8.5, 8.2, 9), egg((p[0] - cx - 1, p[1] - 0.5, p[2] - 57), 9.5, 5.6, 8.5)), egg((p[0] - cx + 1, p[1], p[2] - 67), 7, 2.8, 6)) + 0.6 * np.sin(p[0] * 0.9 + p[2] * 0.7)  # noqa: E731
    k.lump((cx - 14, 0, 38, cx + 14, 11, 76), lap, {WADDING: 5, 'white_wool': 2, 'snow_block': 1}, soft=True)
    for x in range(cx - 9, cx + 12):
        for z in range(44, 58):
            for y in (1, 2, 3):
                k.soft(x, y, z, WADDING)
    k.trail([(cx, 1, 74), (cx + 1, 3.5, 66), (cx - 1, 6.5, 56), (cx, 9, 46), (cx, 9, 36)], 4, 'smooth_quartz_slab', full=WADDING, under=(WADDING, 3), clear=4)
    # Up the thread it was to be mended with, into the head.
    k.spiral(cx, 25, 9, 45, 'birch', 'red_wool')
    k.room((cx - 14, 46, 16, cx + 18, 66, 46), lambda p: skull(p, 3.2), floor='birch_planks', wall='white_wool', roof='white_wool')
    k.fill(cx, 46, 25, cx, 47, 25, 'red_wool').set(cx, 48, 25, LANTERN)
    for y in range(46, 49):
        k.air(cx - 2, y, 23, cx - 1, y, 27)
    # Behind the button one sees nothing. Where the other was there is a window, and the button hangs by its thread.
    hx, hy, hz = (round(q) for q in head.out(6.4, 3.4, 9))
    k.hole((hx - 4, hy - 4, hz - 5, hx + 4, hy + 4, hz + 12), lambda p: (lambda q: np.maximum(np.hypot(q[0] - 6.4, q[1] - 3.4) - 2.7, 4 - q[2]))(head.into(p)))
    bz = max(z for z in range(hz - 4, hz + 12) if not k.empty(hx, hy + 4, z)) + 1
    k.fill(hx, hy - 7, bz, hx, hy + 3, bz, CHAIN).set(hx, hy + 4, bz, 'red_wool')
    k.lump((hx - 4, hy - 16, bz - 1, hx + 4, hy - 5, bz + 2), lambda p: np.maximum(np.hypot(p[0] - hx, p[1] - hy + 10.4) - 3.4, np.abs(p[2] - bz - 0.5) - 0.6), lambda x, y, z: 'gray_concrete' if math.hypot(x - hx, y - hy + 10.4) < 2.4 and not (x == hx or y == round(hy - 10.4)) else 'black_concrete')
    # The ear, and what was said into it.
    ax, ay, az = (round(q) for q in head.out(12.6, 11.4, -0.8))
    k.room((ax - 5, ay - 4, az - 3, ax + 5, ay + 5, az + 3), lambda p: (lambda q: egg((q[0] - 12.6, q[1] - 11.4, q[2] + 0.8), 4.8, 4.8, 2.8))(head.into(p)), floor='pink_wool', wall='pink_wool', roof='pink_wool')
    lx = ax - 3
    k.fill(lx - 1, 46, az, lx - 1, ay - 2, az, 'birch_planks').air(lx, 46, az, lx, ay - 1, az).ladder(lx, az, 46, ay - 3, 'east', back='birch_planks').air(lx, ay - 2, az, lx + 1, ay, az)
    floor = lambda x, z, y0, y1: next(y for y in range(y0, y1) if k.empty(x, y, z) and not k.empty(x, y - 1, z))  # noqa: E731
    k.loot(ax + 2, floor(ax + 2, az, ay - 5, ay + 3), az, 'west')
    k.note(ax, floor(ax, az, ay - 5, ay + 3), az, 'In The Ear', 'What was said to it is all still in here.', 'None of it is worth anything to anybody else. We have left it where it was.\nBe quiet on the way down.', facing='west')
    # By the leg one can come in as well. Somebody sleeps in it.
    leg = [(cx - 11.4, 9.4, 36), (cx - 17, 8.8, 72)]
    k.room((cx - 26, 5, 33, cx - 4, 16, 73), lambda p: chain_of(p, leg, 6.6, 6.2), floor='oak_planks', wall='white_wool', roof='white_wool')
    dx = cx - 18
    k.air(dx, 5, 70, dx + 1, 7, 82).flight(dx + 1, 1, 81, 'north', 4, 2, 'birch_stairs', under=WADDING).fill(dx, 4, 74, dx + 1, 4, 77, 'birch_planks')
    for half in ('lower', 'upper'):
        k.set(dx, 5 + (half == 'upper'), 74, 'birch_door[facing=north,half=%s,hinge=left,open=false]' % half).set(dx + 1, 5 + (half == 'upper'), 74, 'birch_door[facing=north,half=%s,hinge=right,open=false]' % half)
    k.set(dx, 7, 74, 'pink_wool').set(dx + 1, 7, 74, 'pink_wool')
    k.flight(cx - 11, 5, 39, 'north', 4, 2, 'birch_stairs', under='birch_planks').air(cx - 12, 9, 33, cx - 11, 12, 37)
    k.bed(cx - 17, 5, 57, 'south', 'cyan').set(cx - 18, 5, 56, 'birch_slab[type=top]').set(cx - 18, 6, 56, 'candle[candles=3,lit=true]').rug(cx - 16, 61, cx - 13, 66, 5, 'red', 'yellow').set(cx - 11, 5, 60, 'loom[facing=west]').set(cx - 11, 5, 61, 'barrel[facing=west]').loot(cx - 20, 5, 64, 'east', kind='barrel').chair(cx - 12, 5, 64, 'west', 'birch_stairs').set(cx - 15, 15, 60, HANGING)
    # What the survey says about it.
    k.set(cx - 9, 9, 32, 'crafting_table').set(cx - 9, 9, 31, 'barrel[facing=up]').set(cx - 9, 10, 31, LANTERN).rug(cx + 5, 26, cx + 9, 31, 9, 'white')
    k.note(cx + 4, 9, 34, 'Survey Stake 9', 'Hole: eleven by seven. Edges good. Middle gone. Whatever lay here was taken by the next copy down the line and it took the weave with it.',
           'The glass is not glass. It is cloth that has been looked at for too long. Do not stand on the middle and do not ask us how we know.', facing='south')
    k.bed(cx - 6, 46, 30, 'north', 'white').set(cx + 7, 46, 28, 'barrel[facing=up]').set(cx + 7, 47, 28, LANTERN).rug(cx + 2, 30, cx + 7, 34, 46, 'red', 'white').chair(cx + 5, 46, 36, 'south', 'birch_stairs')
    k.zone('thin', cx, 9, 31, cx, 9, 31)
    return k.finish(ground=WADDING)


def _spool(k, x, z, y, h, r, thread, slab=None, turn=0.0):
    """A reel of thread that stands on its end. With a slab the thread is a stair to the top of it."""
    wood = {'stripped_birch_wood[axis=y]': 5, 'birch_planks': 1}
    k.body((x - r - 3, y, z - r - 3, x + r + 3, y + h, z + r + 3), lambda p: lathe((p[0] - x, p[1] - y, p[2] - z), [(0, r + 1.6), (1.4, r + 1.6), (2.6, r - 0.2), (h - 3, r - 0.2), (h - 1.8, r + 1.6), (h, r + 1.6)]),
           lambda i, j, m: wood if j < y + 2 or j > y + h - 3 else thread[(j + int((math.atan2(m - z, i - x) / TAU + 1) * 4)) % len(thread)], fill='birch_planks')
    if slab:
        helix(k, x, z, r - 0.2, r + 1.9, y, y + h, slab, turn=turn, per=11)
        k.disc(x, y + h - 1, z, r - 0.4, 'birch_planks').disc(x, y + h, z, r - 0.4, 'birch_planks')
    return k


def _button(k, x, y, z, r, paint, turn=0.0):
    """A button with four holes and a rim."""
    for i in range(-math.ceil(r), math.ceil(r) + 1):
        for j in range(-math.ceil(r), math.ceil(r) + 1):
            d = math.hypot(i, j)
            if d <= r + 0.2:
                k.set(x + i, y, z + j, paint)
    return k


def mending_post(c):
    k = Titan(c.build('patchwork_mending_post', (76, 52, 84), 'the camp the survey left to mend what it found, in the tin the thread is kept in. It says biscuits on it. It has never had any in it, and everybody has always looked'))
    cx, cz, r = 36, 43, 23.4
    blue = {'blue_concrete': 8, 'blue_wool': 1}
    said = pixels('BISCUITS')[0]

    def tin(x, y, z):
        a = math.atan2(z - cz, x - cx)
        if y in (3, 15):
            return 'yellow_concrete' if int((a / TAU + 1) * 60) % 2 else 'white_concrete'
        if y in (1, 16):
            return 'light_gray_concrete'
        i, j = round((TAU / 4 - a) * r + 15), (13 - y) // 2
        if z > cz and 4 <= y <= 13 and (i, j) in said:
            return 'white_concrete'
        if z < cz + 8 and y in (8, 9) and int((a / TAU + 1) * 24) % 2:
            return 'white_concrete'
        return blue
    k.body((cx - 25, 1, cz - 25, cx + 25, 16, cz + 25), lambda p: np.maximum(np.maximum(np.hypot(p[0] - cx, p[2] - cz) - r - (p[1] > 14.5) * 0.7, 21.4 - np.hypot(p[0] - cx, p[2] - cz)), 0 * p[1]), tin)
    k.disc(cx, 1, cz, 22, 'light_gray_concrete').disc(cx, 2, cz, 21.5, {'light_gray_concrete': 5, 'smooth_stone': 1})
    # The lid stands behind it, picture to the front.
    lid = Pose((cx, 25.4, 12.5), pitch=75)

    def picture(x, y, z):
        u, v, w = lid.into((x, y, z))
        u, w = -u, -w
        d = math.hypot(u, w)
        if v < 0.4:
            return 'light_gray_concrete'
        if d > 22.4:
            return 'yellow_concrete'
        if 20.6 < d <= 21.6:
            return 'white_concrete'
        for bx, bz, kind in ((-9.5, 8, 0), (9.5, 8, 1), (-9.5, -9, 2), (9.5, -9, 0), (0, 0, 3)):
            a, b = u - bx, w - bz
            q = math.hypot(a, b)
            if kind == 0 and q < 6.6:
                return 'orange_terracotta' if q > 5.4 or (abs(a) % 3 < 1 and abs(b) % 3 < 1 and q < 4.4) else 'smooth_sandstone'
            if kind == 1 and 2.2 < q < 6.8:
                return 'white_concrete' if (round(a * 2 + b * 3)) % 7 == 0 else 'brown_terracotta' if q > 5.8 or q < 3 else 'terracotta'
            if kind == 2 and max(abs(a), abs(b)) < 5.8:
                return 'yellow_terracotta' if max(abs(a), abs(b)) > 4.8 or (round(a) % 3 == 0 and round(b) % 3 == 0) else 'smooth_sandstone'
            if kind == 3 and (abs(a) / 5.2) ** 2 + ((b - abs(a) * 0.75 + 0.5) / 4.8) ** 2 < 1:
                return 'red_concrete'
        return blue
    k.body((6, 0, 0, 66, 51, 30), lambda p: (lambda q: np.maximum(np.maximum(np.hypot(q[0], q[2]) - 24, np.abs(q[1]) - 1.5), -np.maximum(np.hypot(q[0], q[2]) - 21.5, q[1] + 0.4)))(lid.into(p)), picture, fill='light_gray_concrete')
    # Reels, and the way up round the red one.
    _spool(k, 25, 35, 3, 26, 5.4, ('red_wool', 'red_wool', 'red_concrete'), 'mangrove_slab', turn=0.67)
    _spool(k, 45, 32, 3, 15, 5.4, ('cyan_wool', 'cyan_wool', 'light_blue_wool'))
    k.lump((38, 3, 46, 53, 16, 58), lambda p: np.minimum(bar(p, (46, 7.6, 48), (46, 7.6, 56), 4), np.minimum(bar(p, (46, 7.6, 46.4), (46, 7.6, 48), 5.2), bar(p, (46, 7.6, 55), (46, 7.6, 56.6), 5.2))), lambda x, y, z: 'birch_planks' if z < 49 or z > 54 else ('yellow_wool', 'orange_wool')[z % 3 == 0])
    # The cushion is a tomato, as it always is.
    px, pz = 26, 52
    k.body((px - 10, 3, pz - 10, px + 10, 17, pz + 10), lambda p: np.maximum(egg((p[0] - px, p[1] - 8, p[2] - pz), 7.8, 5.9, 7.8) + 0.7 * np.cos(np.arctan2(p[2] - pz, p[0] - px) * 8), 2.6 - p[1]),
           lambda x, y, z: 'green_wool' if y > 12 and abs((math.atan2(z - pz, x - px) / TAU * 5) % 1 - 0.5) > 0.25 + math.hypot(x - px, z - pz) * 0.035 else 'red_concrete' if abs((math.atan2(z - pz, x - px) / TAU * 8) % 1 - 0.5) > 0.42 else 'red_wool', fill='red_wool')
    k.room((px - 8, 3, pz - 8, px + 8, 12, pz + 8), lambda p: egg((p[0] - px, p[1] - 7, p[2] - pz), 6.6, 5.4, 6.6), floor='birch_planks', wall='white_wool', roof='white_wool')
    k.pierce(px + 5, 3, pz - 2, 'east', 2, 3)
    for a, b, h, tone in ((3, 3, 12, 'yellow_concrete'), (-4, 2, 15, 'white_concrete'), (0, -4, 13, 'light_blue_concrete'), (-2, 5, 10, 'lime_concrete'), (5, -2, 9, 'pink_concrete')):
        foot = max(y for y in range(6, 17) if not k.empty(px + a, y, pz + b))
        k.line((px + a, foot, pz + b), (px + a * 1.8, foot + h, pz + b * 1.8), 'light_gray_concrete')
        k.ball(px + a * 1.8, foot + h + 1, pz + b * 1.8, 1.5, tone)
    # The buttons have slipped and lie one on the other up to the rim.
    tones = 'red_concrete', 'yellow_concrete', 'cyan_concrete', 'white_concrete', 'orange_concrete', 'lime_concrete', 'pink_concrete', 'light_blue_concrete'
    for n in range(16):
        _button(k, round(66 - n * 1.15), 1 + n, round(79 - n * 0.96), 4, tones[(n * 3) % 8])
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        k.set(49 + a, 16, 65 + b, 'black_concrete')
    for x, z, y in ((60, 62, 1), (12, 72, 1)):
        _button(k, x, y, z, 5, 'orange_concrete' if x > 40 else 'cyan_concrete')
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            k.set(x + a, y, z + b, 'black_concrete')
    # The damp got in at the back, and so can anybody.
    k.pierce(46, 3, 25, 'north', 2, 3, far=8)
    for x in range(44, 50):
        for y in range(2, 8):
            for z in range(18, 26):
                if k.get(x, y, z) in ('blue_concrete', 'blue_wool', 'white_concrete', 'light_gray_concrete') and k.rng.random() < 0.7:
                    k.set(x, y, z, 'waxed_exposed_copper' if (x + y) % 3 else 'orange_terracotta')
    k.flight(47, 1, 20, 'south', 2, 2, 'waxed_exposed_cut_copper_stairs', under='waxed_exposed_cut_copper')
    # The camp, on the bottom of the tin.
    k.rug(34, 42, 39, 46, 3, 'cyan', 'white').set(36, 3, 48, 'campfire[lit=true,facing=south]').bench(38, 3, 50, 'north', 3, 'spruce_stairs').set(35, 3, 50, 'cauldron')
    k.bed(39, 3, 38, 'north', 'red').bed(37, 3, 38, 'north', 'yellow').set(38, 3, 37, 'spruce_slab[type=top]').set(38, 4, 37, 'candle[candles=3,lit=true]')
    for i, what in enumerate(('loom[facing=east]', 'crafting_table', 'smithing_table', 'spruce_slab[type=top]')):
        k.set(32, 3, 42 + i, what)
    k.set(32, 4, 45, 'flower_pot').set(41, 3, 43, 'barrel[facing=west]').set(41, 3, 44, 'barrel[facing=up]').set(41, 4, 44, LANTERN).set(42, 3, 43, 'barrel[facing=up]').set(42, 3, 44, 'white_wool').set(42, 4, 43, 'red_wool').loot(41, 3, 42, 'west', kind='barrel')
    k.set(34, 3, 56, 'spruce_fence').set(34, 4, 56, 'spruce_fence').set(34, 5, 56, LANTERN).set(36, 3, 32, 'spruce_fence').set(36, 4, 32, 'spruce_fence').set(36, 5, 32, LANTERN)
    k.note(35, 3, 41, 'Post Rules', 'Mend what you can reach. A bed, a store and a bench are the three that matter. The rest of this is only thread.',
           'We were sent to repair the quilt. We stayed to repair the camp. Nobody has been able to tell the two jobs apart.', facing='south')
    # In the tomato it is dark and soft. Mind the points.
    k.bed(px - 2, 3, pz + 3, 'south', 'lime').set(px - 4, 3, pz, 'barrel[facing=up]').set(px - 4, 4, pz, 'candle[candles=2,lit=true]').set(px, 3, pz - 4, 'spruce_slab[type=top]')
    # On top of the red reel.
    k.loot(23, 30, 34, 'east').set(23, 30, 35, 'barrel[facing=up]').set(23, 31, 35, LANTERN).chair(26, 30, 37, 'south', 'birch_stairs').note(27, 30, 33, 'It Says Biscuits', 'It says biscuits on the side and there are biscuits on the lid. Nobody has ever opened one of these and found a biscuit.', 'We opened it anyway. Everybody does.', facing='south')
    k.zone('bed', 37, 3, 37, 39, 3, 38).zone('storage', 41, 3, 42, 42, 4, 44).zone('bench', 32, 3, 42, 32, 3, 45).zone('post', 36, 3, 44, 36, 3, 44)
    return k.finish(ground=WADDING)


BLACK = {'black_concrete': 9, 'polished_blackstone': 1}
SILVER = {'light_gray_concrete': 5, 'white_concrete': 1}


def cutting_floor(c):
    k = Titan(c.build('patchwork_cutting_floor', (108, 78, 108), 'the machine that is sewing the land together, as large as it has to be for that, and the cutting mat in front of it where the pieces are measured. '
                      'It is threaded and warm. The last piece has run under the needle as far as the middle and the way down is under the cloth'))
    gold, silver = 'yellow_concrete', 'light_gray_concrete'
    # The mat: a green one with its lines and numbers, for measuring twice.
    x0, x1, z0, z1 = 6, 101, 36, 105
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) and z in (z0, z1):
                continue
            u, v = x - x0 - 8, z1 - 7 - z
            what = {'green_concrete': 12, 'green_wool': 1}
            if 0 <= u <= 80 and 0 <= v <= 56:
                if u % 16 == 0 or v % 16 == 0 or v == 56:
                    what = gold
                elif u % 8 == 0 or v % 8 == 0:
                    what = 'lime_terracotta'
            k.set(x, 0, z, what)
    for n in range(6):
        for i, j in pixels('%d' % n)[0]:
            k.set(x0 + 7 + n * 16 + i, 0, z1 - 5 + j, WHITE_)
    for n in range(1, 4):
        for i, j in pixels('%d' % n)[0]:
            k.set(x0 + 2 + i, 0, z1 - 9 - n * 16 + j, WHITE_)
    # In the middle of it the last square is drawn in chalk, and round it lies every colour that has been tried.
    bx, bz = 54, 74
    for a in range(-7, 8):
        for s in (-7, 7):
            if (a + 7) % 4 < 3:
                k.set(bx + a, 0, bz + s, WHITE_).set(bx + s, 0, bz + a, WHITE_)
    for a in range(-3, 4):
        k.set(bx + a, 0, bz + a, WHITE_).set(bx + a, 0, bz - a, WHITE_)
    k.dice('squares')
    for n, (x, z) in enumerate(((42, 58), (58, 57), (74, 63), (70, 77), (72, 92), (55, 90), (38, 91), (24, 84), (25, 69), (87, 80), (90, 96), (12, 94))):
        for a in range(7):
            for b in range(7):
                q = (x + a, z + b) if n % 3 else (x + a + (b > 3), z + b)
                k.set(q[0], 0, q[1], WHITE_ if (a in (0, 6) or b in (0, 6)) and (a + b) % 2 else cloth(n, 3, a, b, 7))
    # The case it stands on.
    k.fill(5, 1, 5, 102, 10, 34, {'dark_oak_planks': 5, 'stripped_dark_oak_wood[axis=x]': 1}).fill(4, 1, 4, 103, 2, 35, 'spruce_planks').fill(4, 10, 4, 103, 10, 35, 'spruce_planks').fill(5, 0, 5, 102, 0, 35, 'dark_oak_planks')
    k.fill(62, 4, 35, 74, 8, 35, 'spruce_planks').fill(63, 5, 35, 73, 7, 35, 'dark_oak_planks').set(68, 6, 36, 'end_rod[facing=south]').fill(80, 4, 35, 98, 8, 35, 'spruce_planks').fill(81, 5, 35, 97, 7, 35, 'dark_oak_planks')
    said = pixels('ONE MORE ROW')[0]

    def lacquer(x, y, z):
        if z >= 26 and 41 <= y <= 51:
            i, j = x - 33, 48 - y
            if (i, j) in said:
                return 'ochre_froglight[axis=z]'
            if y in (42, 50) and 30 < x < 82 and x % 9:
                return gold
        if y == 12 and z > 28 or y in (17, 18) and x > 76 and (x + y) % 2:
            return gold
        if z >= 27 and x > 76 and 22 < y < 40 and abs(math.hypot(x - 86, y - 31) - 6.6) < 0.7:
            return gold
        if x < 15.6 and y > 26 and (abs(math.hypot(y - 45, z - 20) - 3.6) < 0.7 or abs(math.hypot(y - 35, z - 20) - 3.6) < 0.7):
            return gold
        return BLACK

    def iron(p):
        x, y, z = p
        plate = cube((x - 54, y - 12, z - 20), 45, 2.45, 11, 1.6)
        t = np.clip((y - 14) / 38, 0, 1)
        pillar = np.maximum(np.maximum(cube((np.abs(x - 86) + t * 1.4, 0 * y, z - 20), 10, 60, 9.4, 4), 13 - y), y - 53.4)
        arm = cube((x - 55, y - 46.4, z - 20), 36, 7.6, 7.4, 3.4)
        nose = cube((x - 21, y - 40, z - 20), 7.4, 15.4, 7.4, 3)
        return fuse(fuse(plate, pillar, 3), fuse(arm, nose, 3), 2.5)
    k.body((4, 10, 6, 102, 57, 34), iron, [lacquer, 'black_concrete'], fill='black_concrete')
    # The hand wheel. It is a road for whoever does not look down.
    wy = 45
    k.lump((92, 30, 4, 107, 62, 36), lambda p: np.minimum(np.minimum(np.maximum(np.abs(np.hypot(p[1] - wy, p[2] - 20) - 10.6) - 1.7, np.abs(p[0] - 99.5) - 2), bar(p, (94, wy, 20), (103, wy, 20), 3.2)),
           np.maximum(np.maximum(np.abs(p[0] - 99.5) - 1, np.hypot(p[1] - wy, p[2] - 20) - 10), np.minimum(np.abs(p[1] - wy), np.abs(p[2] - 20)) - 1.1)), lambda x, y, z: silver if math.hypot(y - wy, z - 20) > 11 or x > 101 else 'gray_concrete')
    # Plate, needle, foot, thread and the little lamp.
    k.fill(12, 14, 12, 31, 14, 28, SILVER).fill(31, 14, 12, 31, 14, 28, 'gray_concrete')
    k.lump((14, 10, 13, 28, 27, 27), lambda p: np.minimum(bar(p, (21, 27, 20), (21, 21, 20), 1.9), bar(p, (21, 21, 20), (21, 9, 20), 0.9, 0.5)), SILVER)
    k.fill(24, 17, 19, 25, 26, 20, silver).fill(18, 16, 17, 25, 16, 26, silver).air(21, 16, 19, 22, 16, 26)
    k.lump((14, 26, 24, 28, 42, 31), lambda p: np.maximum(np.hypot(p[0] - 21, p[1] - 36) - 3.4, np.abs(p[2] - 28.4) - 1.6), lambda x, y, z: silver if math.hypot(x - 21, y - 36) > 1.4 else 'red_concrete')
    k.lump((78, 24, 26, 94, 38, 33), lambda p: np.maximum(np.hypot(p[0] - 86, p[1] - 31) - 4, np.abs(p[2] - 29.6) - 1.6), lambda x, y, z: 'red_concrete' if x == 86 and y > 31 else silver)
    k.fill(17, 23, 22, 19, 24, 24, 'ochre_froglight[axis=y]')

    # The quilt: done behind the needle, not done before it.
    def lie(p):
        x, y, z = np.broadcast_arrays(*p)
        top = np.where(z < 32, 15.4, 15.4 - 0.6 * (z - 31.4)) + np.where(z > 34, 0.8 * np.sin(x * 0.42 + z * 0.05) - 0.6 + np.where(z > 52, 0.9 * np.sin(z * 0.5 + x * 0.11), 0), 0)
        top = np.maximum(top, np.where(z > 50, 1.2 + 0.9 * np.sin(z * 0.62 + x * 0.17), -9))
        top = np.where(z < 8, np.where(z < 4, 15.4, 15.4), top)
        thick = np.where((z >= 8) & (z < 32), 0.9, 2.1)
        slab = np.maximum(y - top, top - thick - y)
        back = np.maximum(np.maximum(np.abs(z - 2.4 - 0.7 * np.sin(x * 0.6)) - 1.1, y - 15.4), -y)
        edge = np.maximum(np.abs(x - 23) - 13 - np.where(z > 40, 1.2 * np.sin(z * 0.45), 0), z - 66 - 1.6 * np.sin(x * 0.5))
        return np.maximum(np.minimum(np.maximum(slab, 2 - z), np.where(z < 5, back, 9)), edge)
    got = k.mask((6, 0, 0, 40, 18, 70), lie)
    k.write(got.o, got.m, lambda x, y, z: None if (z > 4 and y < 15 and not k.empty(x, y, z) and y > 0) else 'white_wool' if x in (22, 23) and z < 20 and z % 3 else patch(x + 3, 66 - z if z > 4 else 62 + 15 - y, 8))

    # The reel on its pin, and the thread from it over the arm, through the disc and down into the needle.
    rx, rz = 62, 20
    _spool(k, rx, rz, 55, 19, 6, ('red_wool', 'red_wool', 'red_concrete'), 'mangrove_slab')
    k.fill(rx, 75, rz, rx, 77, rz, silver)
    red = 'red_wool'
    for a, b in (((rx - 6, 66, 24), (30, 56, 25)), ((30, 56, 25), (22, 51, 29)), ((22, 51, 29), (21, 40, 30)), ((21, 32, 30), (21, 22, 22))):
        k.line(a, b, red)

    # The belly of the machine: store, shop and the foot of the stair.
    hall = k.room((35, 2, 8, 97, 9, 31), floor='spruce_planks', wall='stripped_dark_oak_wood[axis=y]', roof='dark_oak_planks')  # noqa: F841
    for x in (47, 60, 74):
        for z in (8, 20, 31):
            k.fill(x, 2, z, x, 9, z, 'stripped_spruce_wood[axis=y]')
        k.fill(x, 9, 8, x, 9, 31, 'stripped_spruce_wood[axis=z]')
    tones = 'red_wool', 'yellow_wool', 'cyan_wool', 'white_wool', 'orange_wool', 'pink_wool', 'lime_wool', 'light_blue_wool', 'brown_wool', 'purple_wool', 'green_wool', 'magenta_wool'
    k.dice('store')
    for x in range(36, 74):
        if x in (47, 60):
            continue
        for y in range(2, 9):
            k.set(x, y, 8, 'spruce_planks' if y in (4, 7) or (x - 35) % 4 == 0 else k.rng.choice(tones) if y != 2 else 'barrel[facing=south]')
    k.air(57, 2, 9, 59, 2, 9)
    # The drawer that is open, and who lives in it.
    k.fill(40, 1, 32, 57, 8, 52, 'spruce_planks').air(41, 2, 32, 56, 8, 50).fill(39, 1, 51, 58, 9, 52, 'spruce_planks').fill(40, 2, 52, 57, 8, 52, 'dark_oak_planks').fill(41, 1, 32, 56, 1, 50, 'birch_planks')
    for x in range(40, 58):
        k.set(x, 9, 33, 'spruce_planks')
    k.air(41, 2, 30, 56, 8, 36)
    k.lump((44, 1, 51, 54, 10, 58), lambda p: np.minimum(np.sqrt((p[0] - 48.5) ** 2 + (p[1] - 5.5) ** 2 + (p[2] - 55) ** 2) - 2, bar(p, (48.5, 5.5, 52), (48.5, 5.5, 55), 0.9)), 'white_concrete')
    k.air(53, 2, 50, 54, 4, 52).fill(53, 1, 51, 54, 1, 52, 'spruce_planks').set(53, 1, 53, 'spruce_slab[type=bottom]').set(54, 1, 53, 'spruce_slab[type=bottom]')
    k.bed(43, 2, 46, 'west', 'yellow').bed(43, 2, 44, 'west', 'red').bed(43, 2, 42, 'west', 'cyan').set(41, 2, 45, 'spruce_slab[type=top]').set(41, 3, 45, 'candle[candles=3,lit=true]').set(41, 2, 43, 'barrel[facing=east]').set(41, 3, 43, LANTERN)
    _button(k, 51, 2, 42, 2, 'orange_concrete')
    for a, b in ((-1, 0), (1, 0), (0, 1), (0, -1)):
        k.set(51 + a, 2, 42 + b, 'orange_terracotta')
    k.set(51, 3, 42, 'candle[candles=4,lit=true]').set(52, 3, 43, 'flower_pot').chair(51, 2, 45, 'north', 'birch_stairs').chair(51, 2, 39, 'south', 'birch_stairs').chair(48, 2, 42, 'east', 'birch_stairs').chair(54, 2, 42, 'west', 'birch_stairs')
    k.set(41, 2, 49, 'smoker[facing=east,lit=true]').set(41, 2, 48, 'cauldron').set(42, 2, 50, 'barrel[facing=up]').set(43, 2, 50, 'crafting_table').set(42, 3, 50, 'decorated_pot[facing=north]').loot(56, 2, 47, 'west', kind='barrel').set(56, 2, 46, 'barrel[facing=up]').set(56, 3, 46, LANTERN)
    for x in range(41, 57):
        k.set(x, 7, 38, 'iron_chain[axis=x]')
        if x % 3 == 0:
            k.set(x, 6, 38, ('red_wool', 'white_wool', 'yellow_wool', 'light_blue_wool', 'pink_wool')[x // 3 % 5])
    k.note(47, 2, 48, 'House Rules', 'When it shuts, we shut with it. Keep your elbows in.', 'It has not shut in nine years. Keep them in anyway.', facing='north')
    # The rest of the hall: where the tried cloth is folded, and a table to be tired at.
    for x in range(75, 97):
        for y in range(2, 9):
            k.set(x, y, 8, 'spruce_planks' if (x - 75) % 5 == 0 or y in (4, 7) else tones[(x // 5 + y * 5) % 12])
    k.table(63, 2, 26, 8, 3, 'birch', ('candle[candles=3,lit=true]', 'flower_pot', 'white_carpet', LANTERN, 'red_carpet'), chairs='birch_stairs')
    k.set(62, 2, 30, 'loom[facing=north]').set(63, 2, 30, 'loom[facing=north]').set(65, 2, 30, 'barrel[facing=up]').set(66, 2, 30, 'crafting_table').set(67, 2, 30, 'cartography_table').set(65, 3, 30, LANTERN)
    k.rug(62, 12, 72, 21, 2, 'brown', 'orange')
    for x in (47, 60, 74):
        k.set(x, 8, 14, HANGING).set(x, 8, 26, HANGING)
    for x, z, tone in ((64, 14, 'red_wool'), (69, 18, 'cyan_wool')):
        k.set(x, 2, z, 'birch_planks').set(x, 3, z, tone).set(x, 4, z, 'birch_slab[type=bottom]')
    # Under the needle: the hook, the bobbin with the lower thread, and room for what comes up there.
    k.room((13, 1, 14, 31, 9, 36), floor='polished_deepslate', wall={'polished_tuff': 4, 'tuff_bricks': 1}, roof='polished_deepslate')
    k.lump((13, 1, 12, 31, 9, 24), lambda p: np.maximum(np.hypot(p[0] - 22, p[1] - 5) - 3.4, np.abs(p[2] - 17) - 1.5), red)
    k.lump((13, 1, 12, 31, 9, 24), lambda p: np.minimum(np.maximum(np.minimum(np.maximum(np.hypot(p[0] - 22, p[1] - 5) - 4.3, 3.2 - np.hypot(p[0] - 22, p[1] - 5)), np.hypot(p[0] - 22, p[1] - 5) - 1.2), np.abs(np.abs(p[2] - 17) - 2.4) - 0.6),
           np.maximum(np.maximum(np.abs(np.hypot(p[0] - 22, p[1] - 5) - 5.6) - 0.7, np.abs(p[2] - 21) - 0.8), np.minimum(p[1] - 6, 26 - p[0]) * 0 - np.where((p[0] > 24) & (p[1] > 6), -9, 1))), silver)
    k.line((21, 9, 20), (22, 5, 19), red)
    k.air(19, 1, 25, 25, 6, 34).loot(13, 1, 15, 'east', kind='barrel').set(13, 1, 16, 'barrel[facing=up]').set(13, 2, 16, LANTERN)
    k.air(31, 2, 24, 36, 4, 25).fill(32, 1, 24, 35, 1, 25, 'spruce_planks').set(31, 1, 24, 'polished_deepslate_slab[type=bottom]').set(31, 1, 25, 'polished_deepslate_slab[type=bottom]')
    # The post is hollow and the drive goes up it, and the stair round the drive.
    iron_ = {'polished_tuff': 5, 'tuff_bricks': 1}
    k.room((77, 9, 11, 95, 51, 29), lambda p: np.maximum(np.hypot(p[0] - 86, p[2] - 20) - 7.3, 0 * p[1]), wall=iron_, roof='polished_deepslate')
    k.room((29, 41, 15, 80, 51, 25), floor='dark_oak_planks', wall=iron_, roof='polished_deepslate')
    k.room((16, 27, 15, 26, 52, 25), floor='polished_deepslate', wall=iron_, roof='polished_deepslate')
    k.air(27, 41, 16, 29, 51, 24)
    k.lump((82, 1, 16, 90, 50, 24), lambda p: bar(p, (86, 1, 20), (86, 46, 20), 1.6), silver)
    helix(k, 86, 20, 2.5, 6.7, 2, 41, 'waxed_cut_copper_slab', per=26 / 3)
    k.fill(76, 40, 16, 79, 40, 24, 'dark_oak_planks')
    brass = {'yellow_concrete': 3, 'yellow_terracotta': 1}

    def gear(p, x, y, z, r, axis, thick=0.8, teeth=12):
        q = p[0] - x, p[1] - y, p[2] - z
        u, v, w = {'x': (q[1], q[2], q[0]), 'y': (q[0], q[2], q[1])}[axis]
        return np.maximum(np.hypot(u, v) - r - 0.7 * np.sign(np.sin(np.arctan2(v, u) * teeth)), np.abs(w) - thick)
    k.lump((28, 40, 12, 98, 53, 28), lambda p: np.minimum(bar(p, (28, 48, 20), (90, 48, 20), 1), bar(p, (90, 45, 20), (97, 45, 20), 1)), silver)
    for x, r in ((82, 3.4), (74, 2.8), (52, 2.8), (40, 2.8)):
        k.lump((28, 40, 12, 98, 53, 28), lambda p, x=x, r=r: gear(p, x, 48, 20, r, 'x'), brass)
    k.lump((78, 40, 12, 96, 53, 28), lambda p: gear(p, 86, 44.4, 20, 4.2, 'y', 0.8, 14), brass)
    k.lump((26, 40, 12, 30, 53, 28), lambda p: np.maximum(np.hypot(p[1] - 48, p[2] - 20) - 3.6, np.abs(p[0] - 28) - 0.8), silver)
    # Ways out of it: to the bed, to the wheel, to the roof.
    k.pierce(80, 15, 20, 'west', 3, 3, far=9).fill(73, 15, 18, 74, 18, 18, gold).fill(73, 15, 22, 74, 18, 22, gold).fill(73, 18, 18, 74, 18, 22, gold)
    k.pierce(92, 37, 20, 'east', 3, 3, far=6).fill(92, 36, 19, 97, 36, 21, silver).air(94, 37, 19, 98, 39, 21)
    k.pierce(86, 31, 26, 'south', 3, 3, glass='light_gray_stained_glass', far=8)
    k.ladder(98, 28, 40, 46, 'north').air(99, 47, 22, 100, 50, 28)
    k.ladder(99, 22, 48, 57, 'south').air(99, 58, 22, 99, 60, 22).loot(100, 58, 19, 'south', kind='barrel').set(99, 58, 18, 'spruce_fence').set(99, 59, 18, 'spruce_fence').set(99, 60, 18, 'red_wool').set(99, 60, 17, 'red_wool')
    k.ladder(74, 15, 41, 54, 'south', 'polished_deepslate').air(74, 55, 15, 74, 58, 15)
    # Down the needle and out by the foot.
    k.lump((16, 26, 15, 27, 53, 26), lambda p: bar(p, (21, 26, 20), (21, 50, 20), 1.7), silver)
    helix(k, 21, 20, 2.4, 4.6, 27, 41, 'waxed_cut_copper_slab', per=7)
    k.fill(18, 49, 17, 27, 50, 23, silver)
    k.ladder(26, 20, 16, 26, 'east', 'light_gray_concrete')
    # The long room in the arm. It is a workshop, as far as one can work on something that does not stop.
    for x in (36, 46, 56, 66):
        k.pierce(x, 43, 14, 'north', 4, 3, glass='glass', back=0, far=6)
    k.desk(60, 41, 15, 'south', 4, 'dark_oak').set(63, 41, 15, 'smithing_table').set(64, 41, 15, 'grindstone[face=floor,facing=south]').set(66, 41, 15, 'crafting_table')
    k.loot(35, 41, 25, 'north').stand(39, 41, 24, 180, 'eiderdown').set(37, 41, 25, 'loom[facing=north]').set(41, 41, 25, 'loom[facing=north]')
    for x in range(45, 56, 5):
        k.set(x, 41, 25, 'spruce_planks').set(x + 1, 41, 25, 'barrel[facing=north]').set(x + 2, 41, 25, 'barrel[facing=north]').set(x + 3, 41, 25, 'spruce_planks').fill(x, 42, 25, x + 3, 42, 25, 'spruce_slab[type=bottom]')
        k.set(x + 1, 41, 24, 'air').set(x, 43, 25, 'air')
    for x, tone in ((46, 'red'), (51, 'yellow'), (52, 'cyan')):
        k.set(x, 41, 25, tone + '_wool')
    k.set(60, 41, 25, 'cauldron').set(61, 41, 25, 'barrel[facing=up]').set(62, 41, 25, 'barrel[facing=north]').set(61, 42, 25, LANTERN).set(64, 41, 25, 'smoker[facing=north,lit=true]').set(65, 41, 25, 'spruce_slab[type=top]').set(65, 42, 25, 'flower_pot')
    k.bed(70, 41, 24, 'east', 'brown').set(71, 41, 25, 'barrel[facing=up]').set(71, 42, 25, 'candle[candles=2,lit=true]')
    k.note(33, 41, 24, 'Tacking Notes', 'Everything laid out here was measured twice. The second measurement is always different and we have started to trust it.',
           'The quilt is nearly done. There is one square left and we have tried every colour. The frame will not close until it is filled.', facing='north')
    # In the reel sits whoever minds the thread.
    k.room((57, 62, 15, 67, 70, 25), lambda p: np.maximum(np.hypot(p[0] - rx, p[2] - rz) - 3.9, 0 * p[1]), floor='birch_planks', wall='stripped_birch_wood[axis=y]', roof='birch_planks')
    k.ladder(65, 20, 62, 74, 'west').air(65, 75, 20, 65, 77, 20)
    k.loot(59, 62, 20, 'east').bed(62, 62, 23, 'west', 'red').set(63, 62, 23, 'barrel[facing=up]').set(63, 63, 23, LANTERN).set(62, 70, 20, HANGING).set(60, 62, 17, 'birch_slab[type=top]').set(60, 63, 17, 'candle[candles=4,lit=true]').chair(61, 62, 18, 'west', 'birch_stairs')
    k.note(64, 62, 17, 'From the Manual', 'Oil it once a day if it runs all day.\n\nIt runs all day.', 'If the thread breaks, thread it again. If the cloth breaks, sew it again. There is no page for when it is finished.', facing='south')
    # A tape to walk up on.
    tape, mark = 'polished_sulfur', 'black_concrete'
    middle = lambda z: 69 + 14 * (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (z - 60) / 30)))  # noqa: E731
    for z in range(57, 106):
        m = middle(z)
        for x in range(60, 100):
            if abs(x - m) <= 2.6:
                side = abs(x - m) > 1.5 and x > m
                k.set(x, 0, z, mark if (z - 57) % 10 == 0 or (side and z % 2) else tape)
    k.trail([(69, 1, 58), (69, 15, 31), (69, 15, 26)], 5, 'polished_sulfur_slab', 'polished_sulfur')
    for z in range(26, 58):
        for x in range(66, 73):
            for y in range(1, 16):
                if str(k.get(x, y, z)).startswith('polished_sulfur') and ((z - 57) % 10 == 0 or (x >= 71 and z % 2)):
                    k.set(x, y, z, 'polished_blackstone_slab[type=bottom]' if 'slab' in k.get(x, y, z) else mark)
    for x in range(66, 73):
        if k.get(x, 14, 25):
            k.set(x, 15, 25, 'light_gray_carpet')
    k.lair((bx, 1, bz), (22, 1, 29))
    # Pins, so that nothing slips while nobody is looking.
    for (x, y, z), (a, b), tone in (((11, 0, 97), (-4, 5), 'red_concrete'), ((97, 0, 43), (5, 4), 'light_blue_concrete'), ((33, 0, 61), (6, 6), 'yellow_concrete'), ((13, 5, 45), (-6, 5), 'white_concrete')):
        top = x + a, y + 19, z + b
        k.lump((0, 0, 30, 107, 30, 107), lambda p, a=(x, y, z), b=top: rod(p, a, b, 0.9), silver, soft=True)
        k.ball(*top, 2.6, tone)
    # The round knife lies where it was put down. Its handle is hollow and has a hole to hang it up by.
    hx, hz = 95, 76

    def handle(p):
        q = p[0] - hx, p[1] - 3.2, p[2] - hz
        return cube(q, 4.6 - 0.9 * np.clip(-q[2] / 15, 0, 1), 3.4, 17, 2.6)
    k.body((86, 1, 54, 104, 9, 98), handle, lambda x, y, z: 'black_concrete' if (z - 60) % 4 < 2 and 68 < z < 88 and abs(x - hx) > 2 else 'orange_concrete' if z < 64 or z > 90 else 'yellow_concrete', fill='yellow_concrete')
    k.lump((84, 1, 44, 106, 9, 66), lambda p: np.minimum(np.maximum(np.hypot(p[0] - hx, p[2] - 56) - 7.6, np.abs(p[1] - 2) - 0.6), np.maximum(np.hypot(p[0] - hx, p[2] - 56) - 2.4, np.abs(p[1] - 4) - 2.4)),
           lambda x, y, z: 'white_concrete' if y == 2 and math.hypot(x - hx, z - 56) > 6.4 else 'red_concrete' if y > 5 else silver)
    k.room((93, 1, 68, 97, 4, 89), floor='yellow_terracotta', wall='orange_terracotta', roof='orange_terracotta')
    k.pierce(hx, 1, 89, 'south', 2, 3, far=9)
    k.bed(97, 1, 71, 'north', 'orange').loot(93, 1, 68, 'south', kind='barrel').set(94, 1, 68, 'barrel[facing=up]').set(94, 2, 68, LANTERN).note(96, 1, 76, 'Blade Card', 'Changed on the first of the month. Sharp.', 'It is the first of the month.\n\nIt has been the first for some time. The blade is still sharp.', facing='south')
    # What is done goes over the back.
    for x in range(10, 37):
        for y in range(0, 15):
            for z in range(1, 5):
                if k.empty(x, y, z) and not k.empty(x, y, max(0, z - 1)) and z > 1:
                    k.set(x, y, z, WADDING)
    return k.finish(ground=WADDING)


# the safety pin

def safety_pin(c):
    k = Titan(c.build('patchwork_safety_pin', (109, 60, 64), 'the place where the land has torn, and the safety pin somebody has put through both sides of it until it can be sewn. It is only for the time being. People have settled on it'))
    cz = 31
    X, Z = np.meshgrid(np.arange(109), np.arange(64), indexing='ij')
    X, Z = X.astype(float), Z.astype(float)
    rag = 2.2 * np.sin(Z * 0.41) + 1.3 * np.sin(Z * 0.93 + 1)
    left = 31 * np.exp(-np.abs((X - 36) / 21) ** 2.6 - np.abs((Z - cz) / 21) ** 2.8) * (X < 47 + rag)
    right = 30 * np.exp(-np.abs((X - 72) / 21) ** 2.6 - np.abs((Z - cz) / 21) ** 2.8) * (X > 60 + rag * 0.8)
    folds = 0.8 * np.sin(X * 0.3 + Z * 0.2) + 0.7 * np.sin(Z * 0.35 - X * 0.12)
    high = np.maximum(left, right)
    high = np.where(high > 1.4, high + folds, high)
    for x in range(1, 108):
        for z in range(1, 63):
            if ((x - 54) / 54) ** 4 + ((z - cz) / 31) ** 4 > 1:
                continue
            y = max(0, int(round(high[x, z])))
            torn = 47 + rag[x, z] <= x <= 60 + rag[x, z] * 0.8
            for j in range(0, y + 1):
                near = y - j < 2 or min(high[max(0, x - 1), z], high[min(108, x + 1), z], high[x, max(0, z - 1)], high[x, min(63, z + 1)]) < j
                k.set(x, j, z, (patch(x + 4, z + 3, 8) if x < 53 else (DENIM if (x // 9 + z // 9) % 2 else 'blue_terracotta') if x % 9 and z % 9 else 'orange_terracotta' if (x + z) % 2 else DENIM) if near and not torn else WADDING)
            if torn:
                k.set(x, 0, z, {'brown_wool': 3, 'coarse_dirt': 2, 'packed_mud': 1})
    # The pin: a ring that is a spring, two arms and a cap that keeps the point where it is.
    steel = {'light_gray_concrete': 5, 'white_concrete': 2}
    ring = 14, 31, cz

    def pin(p):
        x, y, z = p
        r = np.hypot(x - ring[0], y - ring[1])
        coil = np.minimum(np.hypot(r - 8.5, z - cz + 2.6) - 2.6, np.hypot(r - 8.5, z - cz - 2.6) - 2.6)
        up = rod(p, (14, 39.5, cz - 2.4), (92, 39.5, cz), 2.6)
        low = rod(p, (14, 22.5, cz + 2.4), (97, 26, cz), 2.3, 1.5)
        return np.minimum(coil, np.minimum(up, low))
    k.lump((0, 14, cz - 8, 104, 48, cz + 8), pin, steel)

    def cap(p, g=0.0):
        x, y, z = p
        half = np.interp(x, [82, 86, 96, 104, 106], [8, 13, 14, 10, 4]) - g
        return np.maximum(np.maximum(np.abs(y - 32) - half, np.abs(z - cz) - 7 + g), np.maximum(82 + g - x, x - 106 + g))
    k.body((80, 14, cz - 9, 108, 50, cz + 9), cap, lambda x, y, z: 'white_concrete' if abs(z - cz) > 6 and abs(math.hypot(x - 94, (y - 32) * 0.9) - 8) < 1 else 'light_gray_concrete' if (x + y) % 11 else 'white_concrete', fill='gray_concrete')
    # In at the side of the first hill. It is warm and there is a bar of steel across the room.
    plank = 'birch_planks'
    k.trail([(10, 1, 58), (34, 15, 56), (37, 17, 52), (37, 17, 46)], 3, 'birch_slab', plank, under=(WADDING, 3))
    k.room((24, 17, 19, 47, 30, 43), lambda p: np.maximum(egg((p[0] - 35, p[1] - 17, p[2] - cz), 10.4, 11.5, 11), 16.6 - p[1]), floor=plank, wall='white_wool', roof='white_wool')
    k.pierce(37, 17, cz + 9, 'south', 2, 3, far=16)
    k.lump((18, 14, cz - 8, 100, 48, cz + 8), lambda p: rod(p, (14, 22.5, cz + 2.4), (97, 26, cz), 2.3, 1.5), steel)
    k.flight(28, 17, cz + 5, 'east', 9, 2, 'birch_stairs', under=plank)
    k.fill(37, 25, cz + 1, 46, 25, cz + 6, plank).air(37, 26, cz - 1, 50, 28, cz + 6)
    k.bed(29, 17, cz - 5, 'west', 'red').bed(30, 17, cz - 7, 'west', 'light_blue').set(28, 17, cz - 4, 'birch_slab[type=top]').set(28, 18, cz - 4, 'candle[candles=3,lit=true]').rug(32, cz - 7, 38, cz - 3, 17, 'yellow', 'white').set(40, 17, cz - 6, 'smoker[facing=west,lit=true]').set(40, 17, cz - 5, 'cauldron').loot(36, 17, cz - 9, 'south', kind='barrel').set(37, 17, cz - 9, 'barrel[facing=up]').set(37, 18, cz - 9, LANTERN)
    # Up on top, and up again on to the arm.
    winding(k, 30, cz - 1, 17, 30, 'birch', 'stripped_birch_wood[axis=y]', turn=1)
    k.fill(29, 29, cz + 1, 37, 30, cz + 2, plank).air(29, 31, cz - 2, 38, 34, cz + 3)
    k.fill(36, 26, cz + 2, 36, 41, cz + 2, 'stripped_birch_wood[axis=y]').ladder(36, cz + 3, 31, 41, 'south', 'stripped_birch_wood[axis=y]').air(36, 42, cz + 2, 36, 45, cz + 3).set(36, 41, cz + 1, plank)
    # The second hill, and the room in the cap where the point is.
    k.room((61, 17, 19, 84, 30, 43), lambda p: np.maximum(egg((p[0] - 73, p[1] - 17, p[2] - cz), 10.4, 11.5, 11), 16.6 - p[1]), floor=plank, wall='light_blue_wool', roof='light_blue_wool')
    k.lump((18, 14, cz - 8, 100, 48, cz + 8), lambda p: np.maximum(rod(p, (14, 22.5, cz + 2.4), (97, 26, cz), 2.3, 1.5), 58 - p[0]), steel)
    k.flight(80, 17, cz - 5, 'west', 9, 2, 'birch_stairs', under=plank)
    k.fill(62, 25, cz - 6, 71, 25, cz - 1, plank).air(58, 26, cz - 6, 71, 28, cz + 1)
    k.bed(80, 17, cz + 5, 'east', 'green').bed(80, 17, cz + 2, 'east', 'white').set(81, 17, cz + 4, 'birch_slab[type=top]').set(81, 18, cz + 4, 'flower_pot').table(70, 17, cz + 5, 4, 2, 'birch', ('candle[candles=2,lit=true]', LANTERN, 'white_carpet'), chairs='birch_stairs').loot(66, 17, cz + 6, 'north', kind='barrel').set(67, 17, cz + 7, 'loom[facing=north]')
    k.room((85, 22, cz - 5, 103, 31, cz + 5), lambda p: cap(p, 1.8), floor=plank, wall='gray_concrete', roof='gray_concrete')
    k.room((85, 33, cz - 5, 102, 43, cz + 5), lambda p: cap(p, 1.8), floor=plank, wall='gray_concrete', roof='gray_concrete')
    k.lump((78, 14, cz - 8, 100, 48, cz + 8), lambda p: np.maximum(rod(p, (14, 22.5, cz + 2.4), (97, 26, cz), 2.3, 1.5), 78 - p[0]), steel)
    winding(k, 89, cz - 3, 22, 32, 'birch', 'stripped_birch_wood[axis=y]', turn=1)
    k.air(80, 42, cz - 1, 87, 44, cz + 1).fill(82, 41, cz - 1, 86, 41, cz + 1, 'light_gray_concrete').fill(86, 33, cz, 86, 41, cz, 'gray_concrete').ladder(87, cz, 33, 41, 'east', 'gray_concrete')
    k.air(76, 28, cz - 1, 87, 30, cz + 1)
    k.fill(100, 33, cz + 4, 100, 46, cz + 4, 'stripped_birch_wood[axis=y]').ladder(100, cz + 3, 33, 45, 'north', 'stripped_birch_wood[axis=y]')
    k.loot(101, 22, cz, 'west').set(101, 22, cz + 1, 'barrel[facing=up]').set(101, 23, cz + 1, LANTERN).set(101, 22, cz - 1, 'light_gray_wool')
    k.note(98, 22, cz + 3, 'The Point', 'This is the point of it. It is kept in here so that nobody is hurt.', 'It is only for the time being. Then it will be sewn.', facing='west')
    k.bed(95, 33, cz + 3, 'east', 'light_gray').set(97, 33, cz + 3, 'barrel[facing=up]').set(93, 33, cz - 4, 'bookshelf').set(94, 33, cz - 4, 'bookshelf').set(93, 34, cz - 4, LANTERN).chair(91, 33, cz + 3, 'north', 'birch_stairs')
    over = lambda x, z: max(q for q in range(24, 58) if not k.empty(x, q, z)) + 1  # noqa: E731
    k.loot(13, over(13, cz - 2), cz - 2, 'east', kind='barrel').set(13, over(13, cz + 2), cz + 2, 'barrel[facing=up]').set(13, over(13, cz + 2), cz + 2, LANTERN)
    # In the tear itself.
    k.set(54, 1, 40, 'campfire[lit=true,facing=south]').chair(52, 1, 42, 'north', 'birch_stairs').chair(55, 1, 42, 'north', 'birch_stairs').set(56, 1, 38, 'barrel[facing=up]').set(56, 2, 38, LANTERN)
    k.note(53, 1, 50, 'For the Time Being', 'It has torn here. Somebody has put a pin through both sides of it until it can be sewn.', 'That was some time ago. The children think it is a bridge.', facing='south')
    return k.finish(ground=WADDING)
