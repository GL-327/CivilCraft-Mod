"""What stands in Nightlight (F1): a bedroom at night, seen from the floor. Everything is what it is and also what it looks like, so every thing here throws a shadow
of something else. The night-light is the only lamp in the house and all the shadows lie away from it. copy_f1.py calls draw(c).

The front of every drawing is its south side."""

import math

from places_forms import pixels
from places_giant import TAU, Giant, brick, cells, grain, inside, lerp, outof, rod, rounded, seed, smooth, spun, turned

FLOOR, QUILT, WOOD = 'cc:nightlight_floor', 'cc:nightlight_quilt', 'cc:nightlight_wardrobe'
PANEL, PLANK, DARK = 'dark_oak_planks', 'spruce_planks', 'black_concrete'
SHADE = {'black_concrete': 5, 'black_wool': 1}
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
CREAM, BRASS = 'smooth_sandstone', 'gold_block'
YARD = {FLOOR: 7, QUILT: 1}


def draw(c):
    for place in (light, door, gap, post, rail, dresser, cot):
        place(c)


# the room everything stands in

def paper(u, v):
    """The wallpaper: dusty blue with a stripe, and small moons and stars that somebody chose for a child."""
    if u % 16 in (0, 1):
        return 'blue_terracotta'
    row = v // 14
    i, j = (u - 2 + 8 * (row % 2)) % 16 - 7, v % 14 - 6
    if (u // 16 + row) % 2:
        if math.hypot(i, j) <= 2.4 and math.hypot(i - 1.5, j - 0.8) > 1.9:
            return 'yellow_terracotta'
    elif (i, j) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        return 'white_terracotta'
    return 'light_blue_terracotta'


def skirting(k, x0, x1, z, high=11, deep=3, keep=None):
    """The board along the foot of a wall, with a round upper edge."""
    for x in range(x0, x1 + 1):
        for y in range(1, high + 1):
            for d in range(deep if y < high - 1 else deep - 1 if y < high else 1):
                if keep is None or keep(x, y):
                    k.set(x, y, z + d, 'birch_planks' if y == high - 3 else CREAM)


def shade(k, outline, block=None, y=0):
    """A shadow on the floor: whatever lies inside the outline of (x, z) points."""
    xs, zs = [p[0] for p in outline], [p[1] for p in outline]
    for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
        for z in range(math.floor(min(zs)), math.ceil(max(zs)) + 1):
            if inside(outline, x + 1e-4, z + 1e-4):
                k.set(x, y, z, block or SHADE)


def floor(k, reach, edge=6):
    return k.lawn(YARD, reach, edge=edge)


def bathe(k, step=9):
    """Light that cannot be seen, before everything that stands here, strong at the floor and weaker the higher it gets: the glow comes from low down. Without it
    nobody would see from outside what it is they are standing in front of."""
    sx, sy, sz = k.size
    ways = ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0), (0, 1, 0))
    for y in range(3, sy, step - 1):
        level = max(9, 15 - y // 16)
        for x in range(step // 2, sx, step):
            for z in range(step // 2, sz, step):
                if not k.empty(x, y, z):
                    continue
                near = [q for a, b, c in ways for q in range(1, 8) if y + b * q > 0 and not k.empty(x + a * q, y + b * q, z + c * q)]
                if near and min(near) > 1:
                    k.set(x, y, z, 'light[level=%d]' % level)
    return k


def ball(k, x, y, z, r, block, over=True):
    """A round thing. Keeps to the box and to what is there when over is not set."""
    for p in cells((math.floor(x - r), math.floor(y - r), math.floor(z - r), math.ceil(x + r), math.ceil(y + r), math.ceil(z + r)), lambda *p: math.dist(p, (x, y, z)) <= r):
        if over or k.empty(*p):
            k.set(*p, block)


def slipper(k, x, z, yaw, colour, tone, room=True):
    """A slipper with ears, as long as a bus. x, z is the middle of its sole and its nose points north before it is turned. The heel is open and the toe is a room."""
    o = (x, 0, z)
    into, out = turned(o, yaw), outof(o, yaw)

    def body(p):
        u, v, w = into(*p)
        r = math.hypot(u / 6.4, (v - 0.5) / 8.4) if w > -5 else math.sqrt((u / 6.4) ** 2 + ((v - 0.5) / 8.4) ** 2 + ((w + 5) / 8.6) ** 2)
        return r - 1 if w <= 2 + v * 0.4 else 1

    def sole(p):
        u, v, w = into(*p)
        return math.hypot(u / 6.4, (max(0, abs(w - 0.5) - 6.5)) / 7.4) - 1
    box = (math.floor(x - 17), 1, math.floor(z - 17), math.ceil(x + 17), 22, math.ceil(z + 17))
    flat = cells((box[0], 1, box[2], box[3], 1, box[5]), lambda *p: sole(p) <= 0)
    solid = cells(box, lambda *p: body(p) <= 0)
    for p in flat:
        u, v, w = into(*p)
        k.set(*p, tone if all((p[0] + a, 1, p[2] + b) in flat for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) else 'brown_wool')
    for p in sorted(solid):
        u, v, w = into(*p)
        if p[1] <= 1:
            if p not in flat:
                k.set(*p, colour)
            continue
        shell = any((p[0] + d[0], p[1] + d[1], p[2] + d[2]) not in solid for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)))
        mouth = w > 0.6 + v * 0.4
        if shell and not (mouth and abs(u) < 5.4 - v * 0.3 and v < 7):
            k.set(*p, tone if mouth else colour)
        else:
            k.air(*p, *p) if room else k.set(*p, colour)
    # The ears lie back, the eyes are buttons and the nose is a bobble.
    for s_ in (-1, 1):
        for p in cells(box, lambda *p: True):
            u, v, w = into(*p)
            t = (v - 6.5) * 0.93 + (w + 3) * 0.36
            f, g = u - s_ * (2.6 + t * 0.12), (w + 3) * 0.93 - (v - 6.5) * 0.36
            if 0 <= t <= 13 and (f / (2.3 * math.sin(math.pi * min(1, (t + 2.5) / 15.5)) + 0.2)) ** 2 + (g / 1.3) ** 2 <= 1:
                k.set(*p, tone if g > 0.45 and abs(f) < 1.2 and 2 < t < 11 else colour)
        ex, ey, ez = out(s_ * 3.1, 6.2, -10.6)
        ball(k, ex, ey, ez, 1.1, DARK)
    ball(k, *out(0, 4.4, -13.4), 1.3, 'pink_wool')
    return into, out


# the night-light

def light(c):
    k = seed(Giant(c.build('nightlight_the_light', (96, 82, 66), 'the night-light itself: a moon in a nightcap, plugged into the wall over the skirting and left on with the bulb low. Whoever lives in the wall '
                           'goes in and out by the holes of the other socket. The whole copy is the shape of the dark it makes')), 'light')
    F, X1 = 17, 95
    floor(k, lambda x, z: max(abs(x - 47.5) / 49, abs(z - 26) / 41))
    top = [round(72 + 3 * math.sin(x * 0.13) + 2.2 * math.sin(x * 0.41 + 1)) for x in range(96)]
    hole = lambda x, y: 74 <= x <= 81 and (y <= 4 or math.hypot(x - 77.5, y - 4) <= 3.9)
    MX, MY, R, MZ = 42, 37, 25, 32
    # The wall: paper, plaster and laths, with room between them for whoever is thin.
    for x in range(96):
        for y in range(1, top[x] + 1):
            if not hole(x, y):
                k.set(x, y, F, paper(x, y)).set(x, y, F - 1, 'white_terracotta')
            if y % 4 != 0:
                k.set(x, y, 9, PLANK)
        k.fill(x, 0, 9, x, 0, F, 'packed_mud').set(x, top[x], 9, PLANK)
        for z in range(9, F + 1):
            k.set(x, top[x], z, 'white_terracotta' if z > 14 else PLANK)
    LEVELS = (1, 14, 30, 46, 62)
    lived = {(5, 0), (6, 0), (7, 0), (4, 1), (5, 1), (6, 1), (7, 1), (3, 2), (4, 2), (5, 2), (6, 2), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3)} | {(b, 4) for b in range(1, 8)}
    for x in [*range(0, 96, 12), X1]:
        k.fill(x, 1, 10, x, top[x], F - 2, 'stripped_spruce_log[axis=y]')
    for bay in range(8):
        x0, x1 = bay * 12 + 1, min(bay * 12 + 11, X1 - 1)
        for n, y in enumerate(LEVELS):
            high = LEVELS[n + 1] - 2 if n < 4 else 99
            for x in range(x0, x1 + 1):
                if n:
                    k.fill(x, y - 1, 10, x, y - 1, F - 2, PLANK)
                if (bay, n) not in lived:
                    k.fill(x, y, 10, x, min(high, top[x] - 1), F - 2, {'yellow_wool': 3, 'white_wool': 1})
    skirting(k, 0, X1, F + 1, keep=lambda x, y: not hole(x, y))
    for x in range(72, 84):
        for y in range(1, 9):
            if hole(x, y):
                k.air(x, y, F - 1, x, y, F + 4)
            elif any(hole(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0)):
                k.set(x, y, F + 4, 'birch_planks')
    k.fill(74, 0, F - 1, 81, 0, F + 5, 'packed_mud')
    # Doors through the studs, where the cable goes, and the ladders between the floors.
    for x, n in ((72, 0), (84, 0), (84, 1), (72, 1), (60, 1), (48, 2), (60, 2), (72, 2), (60, 3), (48, 3), (36, 3), (24, 3), *((x, 4) for x in range(24, 96, 12))):
        k.air(x, LEVELS[n], 12, x, LEVELS[n] + 2, 13)
    for x, n in ((90, 0), (50, 1), (62, 2), (14, 3)):
        k.fill(x, LEVELS[n], 9, x, LEVELS[n + 1] + 1, 9, PLANK).air(x, LEVELS[n + 1] - 1, 10, x, LEVELS[n + 1] - 1, 10).ladder(x, 10, LEVELS[n], LEVELS[n + 1] - 1, 'south', None)
    k.fill(92, 62, 9, 92, top[92], 9, PLANK).air(92, top[92], 10, 92, top[92] + 3, 10).ladder(92, 10, 62, top[92], 'south', None)
    CABLE = 'gray_concrete'
    k.fill(78, 36, F - 2, 78, top[78] - 1, F - 2, CABLE).fill(MX, 43, F - 2, MX, top[MX] - 1, F - 2, CABLE).fill(MX, 43, F - 2, 78, 43, F - 2, CABLE)
    # The double socket: a plate with two screws, two switches, and three holes that nobody has put anything into.
    PX0, PX1, PY0, PY1, SX, SY = 24, 92, 19, 55, 78, 34

    def plate(x, y):
        a, b = max(0, max(PX0 + 3 - x, x - PX1 + 3)), max(0, max(PY0 + 3 - y, y - PY1 + 3))
        return math.hypot(a, b) <= 3.2
    slots = lambda x, y: abs(x - SX) <= 1 and SY + 3 <= y <= SY + 8 or SY - 4 <= y <= SY - 1 and 3 <= abs(x - SX) <= 5
    for x in range(PX0, PX1 + 1):
        for y in range(PY0, PY1 + 1):
            if plate(x, y):
                rim = not all(plate(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if slots(x, y):
                    k.air(x, y, F - 1, x, y, F + 2)
                else:
                    k.set(x, y, F + 1, 'smooth_quartz' if rim else 'white_concrete')
                    if not rim:
                        k.set(x, y, F + 2, 'light_gray_concrete' if any(slots(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) else 'white_concrete')
    for x in (28, 88):
        for y in range(34, 41):
            for i in range(-3, 4):
                if math.hypot(i, y - 37) <= 2.6:
                    k.set(x + i, y, F + 3, 'gray_concrete' if i + y - 37 == 0 else 'iron_block')
    for x in (SX, MX):
        k.fill(x - 4, 47, F + 3, x + 4, 52, F + 3, 'smooth_quartz').fill(x - 4, 47, F + 4, x + 4, 49, F + 4, 'smooth_quartz').fill(x - 3, 51, F + 3, x + 3, 51, F + 3, 'red_concrete')
    # The moon.
    ix, iy, ir = MX + 15.5, MY + 4.5, 19.5

    def edge(x, y):
        """How far a dot is inside the outline of the moon."""
        return min(R - math.hypot(x - MX, y - MY), math.hypot(x - ix, y - iy) - ir)

    def moon(x, y, z):
        e = edge(x, y)
        return 1 if e < 0 else abs(z - MZ) - 7.5 * math.sqrt(1 - (1 - min(1.0, (e + 0.4) / 8)) ** 2)
    nose = lambda x, y, z: math.dist((x, y, z), (MX - 2.6, MY - 1, MZ)) - 3.6

    def face(x, y, z):
        if z - MZ > 2.4:
            u, v = x - (MX - 12), y - (MY + 5)
            if abs(math.hypot(u, v + 1.5) - 4) < 0.75 and v < 0.3 or -6.4 + abs(u) * 0.2 < v <= -3 and any(abs(u - a * (1 + (-v - 3) * 0.25)) < 0.6 for a in (-3.4, 0, 3.4)):
                return 'brown_concrete'
            if math.hypot(x - (MX - 9), y - (MY - 7)) < 2.7:
                return 'pink_terracotta'
            if abs(math.hypot(x - (MX - 6), y - (MY - 8)) - 4.6) < 0.7 and y < MY - 9.5 and x > MX - 8:
                return 'brown_concrete'
        e = edge(x, y)
        return 'orange_terracotta' if e < 1.2 else 'orange_concrete' if e < 2.6 and (x + y) % 2 else 'shroomlight' if grain(x, y, z, 3) > -0.45 else 'ochre_froglight'
    body = k.solid((MX - R - 1, MY - R - 1, MZ - 9, MX + R + 1, MY + R + 1, MZ + 9), lambda x, y, z: min(moon(x, y, z), nose(x, y, z)), [face, 'orange_terracotta'], 'air')
    room = {p for p in body if k.empty(*p)}
    # Its plug, which is the way in from the wall.
    k.fill(MX - 5, 28, F + 3, MX + 6, 42, MZ - 6, 'smooth_quartz').air(MX - 3, 30, F - 1, MX + 4, 39, MZ - 7).fill(MX - 3, 29, F - 1, MX + 4, 29, MZ - 7, PLANK)
    k.air(MX - 4, 30, MZ - 7, MX - 2, 33, MZ - 3).fill(MX - 4, 29, MZ - 7, MX - 2, 29, MZ - 3, 'birch_planks')
    # Floors in it, and one ladder through all of them.
    for p in room:
        if p[1] < 17:
            k.set(*p, 'shroomlight')
    for y in (17, 23, 29, 35, 41, 47, 53):
        for p in room:
            if p[1] == y and (p[0], p[1] + 1, p[2]) in room:
                k.set(*p, 'birch_planks')
    lx = MX - 15
    k.fill(lx, 18, MZ, lx, 55, MZ, 'stripped_birch_log[axis=y]').ladder(lx + 1, MZ, 18, 54, 'east', None)
    for y in (36, 42, 48):
        # Windows in the hollow of its back.
        for z in range(MZ - 2, MZ + 3):
            for x in range(MX - 8, MX + 2):
                if (x, y + 1, z) not in room and (x - 1, y + 1, z) in room | {(x - 1, y + 1, z)} and edge(x, y + 1) <= 2.6 and edge(x, y + 1) >= 0:
                    k.set(x, y + 1, z, 'orange_stained_glass').set(x, y + 2, z, 'orange_stained_glass') if edge(x, y + 2) >= 0 else None
    # The nightcap: it has slid over one ear and there is room for a bed in it.
    path = smooth([(MX, 61, 0), (MX - 4, 69, 0), (MX - 13, 74, 0), (MX - 23, 72, 0), (MX - 29, 64, 0), (MX - 31, 55, 0)], 8)
    wide = [(0, 9.4), (0.35, 8.0), (0.6, 5.8), (0.8, 4.2), (1, 2.6)]
    where = {}

    def cap(x, y, z):
        if (x, y, z) not in where:
            where[x, y, z] = min((rod((x, y, (z - MZ) * 1.1), path[i], path[i + 1], lerp(wide, i / (len(path) - 2))), i) for i in range(len(path) - 1))
        return where[x, y, z]

    def stripe(x, y, z):
        i = cap(x, y, z)[1]
        return 'white_wool' if i % 6 < 2 else 'blue_wool' if i % 12 < 6 else 'light_blue_wool'
    k.solid((0, 46, MZ - 11, MX + 13, 81, MZ + 11), lambda x, y, z: max(cap(x, y, z)[0], 59.4 - y if x > MX - 15 else -1), [stripe], 'air')
    k.solid((MX - 13, 55, MZ - 13, MX + 13, 64, MZ + 13), lambda x, y, z: max(abs(math.hypot(x - MX, (z - MZ) * 1.05) - 9.4) - 1.7, abs(y - 60) - 2.4), ['white_wool'], 'white_wool')
    k.ball(MX - 31, 51, MZ, 4.4, 'white_wool', rough=0.6)
    for x in range(0, MX - 21):
        for y in range(48, 76):
            for z in range(MZ - 8, MZ + 9):
                if cap(x, y, z)[0] <= 0 and k.empty(x, y, z):
                    k.set(x, y, z, 'white_wool')
    k.fill(MX - 5, 54, MZ, MX - 5, 60, MZ, 'stripped_birch_log[axis=y]').air(MX - 4, 57, MZ, MX - 4, 63, MZ).ladder(MX - 4, MZ, 54, 60, 'east', None)
    for i, z0 in ((0, 3), (1, 3)):
        k.fill(MX - 7 + i, 61, MZ - z0, MX - 7 + i, 62 - i, MZ + z0, 'white_wool')
    k.bed(MX - 16, 69, MZ - 2, 'west', 'light_blue').loot(MX - 19, 69, MZ + 1, 'east', table='nightlight_high').set(MX - 18, 69, MZ - 3, LAMP)
    k.note(MX - 14, 68, MZ + 2, 'Inside the Cap', 'It is the warmest place in the copy. You can hear it breathe out. We have not heard it breathe in.', facing='north')
    # The rooms of the moon from the chin upwards.
    k.ball(MX - 3, 20.4, MZ, 2.5, 'glass').ball(MX - 3, 20.4, MZ, 1.3, 'shroomlight').fill(MX + 1, 19, MZ - 1, MX + 3, 21, MZ + 1, 'waxed_cut_copper').fill(MX + 4, 20, MZ, MX + 9, 20, MZ, 'copper_block').fill(MX + 9, 18, MZ, MX + 9, 19, MZ, 'copper_block')
    k.note(MX - 9, 18, MZ + 3, 'Bulb Low', 'Copy F-1. Subject: one night-light, plugged in and on. Bulb low.', 'We turned it up. The dial turned and the light did not. Something to the left of us said thank you.', facing='west')
    k.crates(MX - 11, 24, MZ + 2, 5, spread=2).set(MX - 7, 24, MZ - 3, 'smithing_table').set(MX - 6, 24, MZ - 3, 'crafting_table').loot(MX - 1, 24, MZ, 'west', kind='barrel')
    k.rug(MX - 12, MZ - 2, MX - 7, MZ + 2, 30, 'orange', 'white').table(MX - 10, 36, MZ - 1, 3, 2, 'birch', ('candle[candles=3,lit=true]', 'cake')).chair(MX - 9, 36, MZ + 1, 'south', 'birch_stairs').chair(MX - 9, 36, MZ - 2, 'north', 'birch_stairs')
    k.set(MX - 19, 36, MZ + 2, 'barrel[facing=up]').set(MX - 19, 37, MZ + 2, LAMP).bed(MX - 19, 42, MZ + 3, 'east', 'orange').bed(MX - 19, 42, MZ - 3, 'east', 'white')
    k.shelves(MX - 18, 48, MZ - 4, 'south', 5, 3).desk(MX - 10, 48, MZ + 3, 'north', wood='birch')
    k.set(MX - 12, 54, MZ + 2, 'barrel[facing=up]').set(MX - 12, 55, MZ + 2, LAMP).loot(MX - 13, 54, MZ - 3, 'south')
    # Whoever lives in the wall has carried home a button, a thimble and half a biscuit.
    k.fill(74, 1, 10, 77, 1, 11, 'red_concrete').fill(75, 1, 10, 77, 1, 11, 'white_wool').set(74, 2, 10, 'white_carpet').set(74, 2, 11, 'white_carpet').fill(75, 2, 10, 77, 2, 11, 'light_blue_carpet')
    k.set(80, 1, 10, 'stripped_birch_log[axis=y]').set(80, 2, 10, 'cake').set(82, 1, 14, 'cauldron').loot(83, 1, 11, 'west', kind='barrel').set(74, 1, 15, LAMP)
    k.note(82, 1, 11, 'Behind the Skirting', 'Subject Record, continued. Somebody lives in the wall. They are about as tall as a hand and they have never once been seen.',
           'They leave the light on for us as well. We think that is what it is for.', facing='west')
    k.crates(66, 14, 11, 4, spread=1).set(54, 14, 10, 'barrel[facing=up]').set(54, 15, 10, LAMP).set(88, 14, 14, LAMP).chair(78, 30, 11, 'north').set(75, 30, 14, LAMP).set(56, 30, 10, 'barrel[facing=up]').set(56, 31, 10, LAMP)
    k.set(66, 46, 14, LAMP).shelves(38, 46, 10, 'south', 6, 3).set(44, 46, 14, LAMP).chair(20, 46, 14, 'south').set(22, 46, 14, LAMP).set(30, 62, 14, LAMP).set(66, 62, 14, LAMP).loot(80, 62, 10, 'south')
    # What lies before it on the floor: a pair of slippers with ears. Their shadow has teeth.
    slipper(k, 64, 46, 20, 'light_gray_wool', 'white_wool')
    slipper(k, 82, 49, 33, 'light_gray_wool', 'white_wool')
    k.bed(62, 2, 40, 'north', 'pink').set(66, 2, 38, LAMP).loot(80, 2, 43, 'south', kind='barrel').set(77, 2, 45, LAMP)
    k.note(MX + 5, 1, 44, 'Subject Record', 'Copy F-1. Subject: one night-light, plugged in and on. Bulb low. Beside it a wall and a switch that is not the one for it.',
           'It has been on for as long as it has been here. It has never been bright. Everything in the copy is the shape the dark makes round it.', facing='south')
    k.zone('subject', MX, 1, 42, MX, 1, 42)
    bathe(k)
    k.finish(ground=FLOOR)


# the door

def brick_of(k, x, y, z, n, colour, letter=None):
    """A wooden block out of a toy box, n on a side, with a letter on the two faces one sees first."""
    k.fill(x, y, z, x + n - 1, y + n - 1, z + n - 1, 'birch_planks')
    for a in range(n):
        for b in range(n):
            if a in (0, n - 1) or b in (0, n - 1):
                for q in ((x + a, y + b, z), (x + a, y + b, z + n - 1), (x, y + a, z + b), (x + n - 1, y + a, z + b)):
                    k.set(*q, colour)
    if letter:
        lit, wide = pixels(letter)
        for i, j in lit:
            u, v = (n - wide) // 2 + i, (n - 5) // 2 + 4 - j
            k.set(x + u, y + v, z + n - 1, colour).set(x + n - 1, y + v, z + n - 1 - u, colour)


def man(t, w):
    """Whether a spot belongs to the shadow of somebody in a coat and a hat: t along it from the feet, w across."""
    a = abs(w)
    if t < 0 or t > 62:
        return False
    if t < 21:
        return 1.2 <= a <= 4.6 - t * 0.02 or t < 3 and a <= 6.4
    if t < 47:
        return a <= lerp([(21, 8.6), (30, 6.6), (42, 8.4), (45, 7.6), (47, 3.0)], t) or 24 < t < 44 and a <= 10.2 - (44 - t) * 0.02 and a > 7.6
    if t < 54:
        return a <= 4.2 * math.sqrt(max(0.05, 1 - ((t - 51) / 5.0) ** 2)) or t < 49 and a <= 5.4
    return a <= 9.4 if t < 56.4 else a <= 5.2 - (t - 56) * 0.12


def door(c):
    k = seed(Giant(c.build('nightlight_the_door', (104, 88, 104), 'the bedroom door, left open a hand. A coat hangs on the back of it with a hat over it, and in the light that falls in from the landing '
                           'lies the shadow of somebody in a coat and a hat. Nobody is standing there')), 'door')
    F, DX0, DX1, DH = 22, 31, 69, 72
    floor(k, lambda x, z: max(abs(x - 51.5) / 53, abs(z - 51.5) / 53))
    top = [round(79 + 2.4 * math.sin(x * 0.17 + 2) + 1.8 * math.sin(x * 0.53)) for x in range(104)]
    # The wall with the opening in it.
    for x in range(2, 102):
        for y in range(1, top[x] + 1):
            if DX0 <= x <= DX1 and y <= DH:
                continue
            k.set(x, y, F, paper(x, y)).fill(x, y, F - 3, x, y, F - 1, 'white_terracotta').set(x, y, F - 4, 'white_terracotta' if y > 26 else 'lime_terracotta' if y < 25 else CREAM)
    gap = lambda x, y: not DX0 - 5 <= x <= DX1 + 5
    skirting(k, 2, 101, F + 1, keep=gap)
    for x in range(DX0 - 5, DX1 + 6):
        for y in range(1, DH + 6):
            if not (DX0 <= x <= DX1 and y <= DH):
                k.fill(x, y, F + 1, x, y, F + 2, CREAM).fill(x, y, F - 6, x, y, F - 5, CREAM)
                if min(abs(x - DX0 + 1), abs(x - DX1 - 1)) < 1 and y <= DH or y == DH + 1:
                    k.set(x, y, F + 2, 'birch_planks')
    # The landing behind it, where the light is on.
    for x in range(8, 96):
        for z in range(1, F + 3):
            if z < F - 4 or DX0 <= x <= DX1:
                k.set(x, 0, z, PLANK if (x // 5 + z) % 9 else 'dark_oak_planks')
    for x in range(10, 95, 6):
        k.fill(x, 1, 3, x, 15, 3, 'stripped_birch_log[axis=y]')
        k.fill(x, 5, 2, x, 6, 4, CREAM).fill(x, 11, 2, x, 11, 4, CREAM)
    k.fill(8, 16, 2, 95, 17, 4, 'dark_oak_planks').fill(8, 1, 3, 95, 1, 3, 'dark_oak_planks')
    for x in (9, 94):
        k.fill(x - 1, 1, 2, x + 1, 19, 4, 'dark_oak_planks')
        ball(k, x, 21.5, 3, 2.6, 'dark_oak_planks')
    k.fill(61, 74, 8, 63, 75, F - 5, 'dark_oak_planks').fill(62, 47, 9, 62, 73, 9, 'white_concrete').fill(60, 44, 7, 64, 46, 11, 'gold_block')
    ball(k, 62, 40, 9, 4.6, 'shroomlight')
    # The door itself.
    o, yaw, LONG = (DX0, 1, F + 2), 27.0, 38
    into, out = turned(o, yaw), outof(o, yaw)

    def leaf(x, y, z):
        u, v, w = into(x, y, z)
        return max(abs(u - LONG / 2) - LONG / 2, abs(v - (DH - 1) / 2) - (DH - 1) / 2, abs(w - 1) - 1.6)

    def panel(u, v):
        return any(abs(u - a) <= 6.6 and b0 <= v <= b1 for a in (LONG / 2 - 8.6, LONG / 2 + 8.6) for b0, b1 in ((5, 29), (38, 67)))
    boards = cells((DX0 - 3, 1, F, DX1 + 3, DH + 1, 48), lambda x, y, z: leaf(x, y, z) <= 0)
    keyhole = lambda u, v: abs(u - 34) <= 0.9 and 25 <= v <= 27 or math.hypot(u - 34, v - 28) <= 1.4
    for x, y, z in boards:
        u, v, w = into(x, y, z)
        if keyhole(u, v):
            continue
        deep = panel(u, v)
        if deep and not -0.2 <= w <= 2.0:
            continue
        frame = deep and not panel(u - 1.2, v) or deep and not panel(u + 1.2, v) or deep and not (panel(u, v - 1.2) and panel(u, v + 1.2))
        k.set(x, y, z, 'birch_planks' if frame else 'white_concrete' if deep else CREAM)
    for s_ in (-1, 1):
        for p in cells((40, 24, 20, 78, 46, 60), lambda *p: math.dist(into(*p), (34, 35, 1 + s_ * 5.4)) <= 2.9 or rod(into(*p), (34, 35, 1), (34, 35, 1 + s_ * 5), 1.3) <= 0 and leaf(*p) > 0):
            k.set(*p, BRASS)
        for p in cells((40, 20, 20, 78, 46, 60), lambda *p: abs(into(*p)[2] - 1 - s_ * 2.0) <= 0.75 and abs(into(*p)[0] - 34) <= 2.4 and 22 <= into(*p)[1] <= 38 and not keyhole(*into(*p)[:2])):
            if leaf(*p) > 0:
                k.set(*p, 'waxed_cut_copper')
    for v in (12, 58):
        for p in cells((26, v - 3, F, 36, v + 5, F + 8), lambda *p: rod(into(*p), (-0.4, v - 2, 3), (-0.4, v + 3, 3), 1.3) <= 0):
            k.set(*p, 'waxed_cut_copper')
    # The coat on its hook, with the collar up, and the hat over it.
    HU, W0 = 18.0, 2.6
    wide = [(11, 9.6), (24, 8.4), (33, 7.4), (36, 7.6), (47, 9.4), (52, 8.8), (55, 5.6), (57, 4.6), (61, 5.2)]
    thick = [(11, 4.6), (33, 3.7), (46, 4.4), (52, 4.0), (56, 3.4), (61, 3.8)]

    def coat(x, y, z):
        u, v, w = into(x, y, z)
        if not 10.5 <= v <= 61:
            return 1
        a, b = lerp(wide, v), lerp(thick, v)
        if v < 33:
            a += 0.7 * math.sin(math.atan2(w - W0 - 4.4, u - HU) * 7)
        d = math.hypot((u - HU) / a, (w - W0 - 4.4) / b) - 1
        s_ = 1 if u > HU else -1
        arm = rod((u, v, w), (HU + s_ * 8.4, 49, W0 + 4.2), (HU + s_ * 12.2, 24, W0 + 5.2), 3.0, 2.5) / 3
        return min(d, arm)

    def cloth(x, y, z):
        u, v, w = into(x, y, z)
        front, off = w > W0 + 4.6, u - HU
        if front and abs(off - 2.2) < 0.75 and v % 7 < 1.5 and 14 < v < 52:
            return BRASS
        if 33.6 <= v <= 36.2 and abs(off) < 9:
            return DARK if abs(off - 3.4) > 1.6 or not front else BRASS
        if front and abs(off + 0.4) < 0.6 and v < 50:
            return DARK
        if front and 47 < v < 57 and abs(off) < (57 - v) * 0.5:
            return DARK
        if v > 56.5 or abs(off) > 9.6 and v < 27:
            return 'cyan_terracotta'
        if front and 26 <= v <= 27.4 and 3.6 < abs(off) < 7.4:
            return DARK
        return 'gray_wool' if grain(x, y * 0.4, z, 2) > -0.35 else 'gray_concrete'
    body = k.solid((28, 10, F, 72, 63, 60), coat, [cloth], 'air', keep=lambda x, y, z: leaf(x, y, z) > 0.5)
    k.solid((28, 58, F, 72, 74, 60), lambda x, y, z: (lambda u, v, w: max(math.hypot(u - HU, (w - W0 - 4.4) * 1.12) - 9.6, abs(v - 61.6) - 1.0))(*into(x, y, z)), ['black_wool'], 'black_wool', keep=lambda x, y, z: leaf(x, y, z) > 0.5)
    k.solid((28, 61, F, 72, 74, 60), lambda x, y, z: (lambda u, v, w: max(math.hypot(u - HU, (w - W0 - 4.4) * 1.12) - (5.8 - (v - 62) * 0.1 - (0.9 if v > 68 and abs(u - HU) < 2 else 0)), abs(v - 65.4) - (4.4 if abs(u - HU) > 1.4 else 3.6)))(*into(x, y, z)),
            [lambda x, y, z: 'red_wool' if into(x, y, z)[1] < 64.4 else 'black_wool'], 'air', keep=lambda x, y, z: leaf(x, y, z) > 0.5)
    # What falls in from the landing: a wedge of light, and in it the shadow of somebody.
    ex, _, ez = out(LONG, 0, 1)
    lx, lz = 62, 9
    ax, az = 0.33, 0.944
    for x in range(104):
        for z in range(F - 3, 104):
            if k.get(x, 0, z) is None or z > F + 2 and (x - lx) * (ez - lz) < (ex - lx) * (z - lz) or (x - lx) * (F - lz) > (DX1 - lx) * (z - lz):
                continue
            t, w = (x - 68.5) * ax + (z - 30) * az, (x - 68.5) * az - (z - 30) * ax
            k.set(x, 0, z, SHADE if man(t, w) else {'yellow_terracotta': 4, 'orange_terracotta': 1} if z < 66 else {'yellow_terracotta': 2, 'orange_terracotta': 3} if z < 86 else {'orange_terracotta': 3, FLOOR: 2})
    # A round rug that has seen this before, and the blocks somebody left lying round it.
    for x in range(104):
        for z in range(104):
            d = math.hypot(x - 41, z - 71)
            if d <= 26 and k.name(x, 0, z) in ('nightlight_floor', 'nightlight_quilt'):
                k.set(x, 0, z, 'blue_wool' if d > 24.6 else 'white_wool' if 21 < d <= 22 else 'gray_wool' if d > 16 else QUILT if d > 9.4 else 'blue_wool' if d > 8.2 else 'light_gray_wool' if (math.atan2(z - 71, x - 41) * 5 / math.pi) % 2 < 1 else QUILT)
    for x, z, n, colour, letter in ((8, 42, 7, 'red_concrete', 'F'), (13, 50, 5, 'light_blue_concrete', '1'), (6, 88, 7, 'yellow_concrete', 'A'), (72, 94, 6, 'lime_concrete', 'Z'), (90, 52, 7, 'light_blue_concrete', 'M'), (84, 38, 5, 'red_concrete', 'B')):
        brick_of(k, x, 1, z, n, colour, letter)
    k.zone('floor', 20, 1, 50, 62, 1, 92)
    k.lair((44, 1, 66), (50, 1, 10))
    # Up the scarf, in at the pocket, up inside to the hat and from there over the top of the door.
    room = {p for p in body if k.name(*p) == '' and leaf(*p) > 0.5}
    for y in (28, 38, 48):
        for x, y_, z in room:
            if y_ == y:
                k.set(x, y, z, 'gray_wool')
    for x in range(46, 50):
        for y in range(1, 34):
            k.set(x, y, 45, 'red_wool' if y % 6 else 'white_wool')
    k.fill(46, 1, 46, 49, 1, 47, 'red_wool').fill(46, 0, 48, 49, 0, 51, 'red_wool').air(47, 1, 46, 47, 1, 46).ladder(47, 46, 1, 28, 'south', None)
    k.air(47, 29, 40, 48, 31, 46).fill(47, 28, 40, 48, 28, 45, 'gray_wool')
    px, pz = 44, 39
    k.fill(px, 29, pz, px, 64, pz, 'stripped_spruce_log[axis=y]').air(px - 1, 29, pz, px - 1, 66, pz).ladder(px - 1, pz, 29, 64, 'west', None)
    # The hat. One comes out of it by a moth hole at the back and stands on the brim, high over the room.
    hx, hz = (v for i, v in enumerate(out(HU + 6, 0, W0 + 4.4)) if i != 1)
    for x in range(math.floor(hx) - 1, math.ceil(hx) + 2):
        for z in range(math.floor(hz) - 1, math.ceil(hz) + 2):
            if math.hypot(x - hx, z - hz) < 1.6:
                k.air(x, 65, z, x, 67, z)
    col = max(range(48, 58), key=lambda x: (abs(into(x, 66, 38)[0] - 26) < 1, -abs(into(x, 66, 38)[0] - 26)))
    face = max(z for z in range(20, 60) if not k.empty(col, 68, z) and leaf(col, 68, z) <= 0)
    k.air(col, 65, face + 1, col, 76, face + 1).ladder(col, face + 1, 65, DH, 'south', None).air(col, DH + 1, face, col, DH + 3, face)
    x, _, z = out(3, 0, 1)
    k.loot(round(x), DH + 1, round(z), 'east', table='nightlight_high').set(round(x) + 1, DH + 1, round(z) + 2, LAMP) if leaf(round(x) + 1, DH, round(z) + 2) <= 0 else k.loot(round(x), DH + 1, round(z), 'east', table='nightlight_high')
    k.fill(29, 60, 26, 30, 70, 27, 'waxed_cut_copper').set(48, 69, 31, CREAM)
    k.note(41, 29, 37, 'Left Pocket', 'One ticket, one glove, one very old mint. No keys.', 'We looked for the hands as well. The sleeves go on for a good deal longer than the arms would.', facing='south')
    k.loot(46, 39, 38, 'west', kind='barrel').loot(12, 1, 60, 'east', kind='barrel').loot(12, 1, 10, 'east')
    k.note(62, 1, 58, 'Door Log', 'The door was left open a hand. There is a coat on the back of it. In the light it is a coat.',
           'Somebody is standing in the light on the landing. You can see the shadow come in under the door. There is nobody on the landing.',
           'We kept a candle going and stood in it to work. When the candle went down we did not look at the coat.', facing='south')
    bathe(k)
    k.finish(ground=FLOOR)


# the ring none of them will stand in

def chair(k, x, z, yaw, wood, dress, high=16, seat=8.0, back=22):
    """A chair somebody has laid their clothes over, seen by whoever lies in bed. It looks the way of its frame's +w. Returns the way out of its frame."""
    o = (x, 1, z)
    into, out = turned(o, yaw), outof(o, yaw)
    r = math.ceil(seat * 1.6) + 3

    def frame(u, v, w):
        a, b = abs(u), abs(w)
        if a <= seat and b <= seat and high - 1.6 <= v <= high:
            return wood
        if max(abs(a - seat + 1.1), abs(w - seat + 1.1)) <= 1.1 and v < high:
            return wood
        if max(abs(a - seat + 1.1), abs(w + seat - 1.1 + max(0, v - high) * 0.12)) <= 1.1 and v <= high + back:
            return wood
        lean = w + seat - 1.1 + max(0, v - high) * 0.12
        if a <= seat - 1 and abs(lean) <= 0.8 and any(v0 <= v <= v0 + 3 for v0 in (high + 5, high + 11, high + back - 4)):
            return wood
        if 4 <= v <= 5.4 and (abs(a - seat + 1.1) <= 0.7 and b <= seat or abs(w - seat + 1.1) <= 0.7 and a <= seat):
            return wood
        return None
    for p in sorted(cells((math.floor(x - r), 1, math.floor(z - r), math.ceil(x + r), 1 + high + back + 8, math.ceil(z + r)), lambda *p: True)):
        u, v, w = into(*p)
        what = dress(u, v - high, w + seat - 1.1 + max(0, v - high) * 0.12, v) or frame(u, v, w)
        if what:
            k.set(*p, what)
    return into, out


def shirt(colour, trim, seat, back, hat=None):
    """What hangs over the back of a chair: h over the seat, d out from the back, and what makes it look like somebody from behind."""
    def dress(u, h, d, v):
        a = abs(u)
        if hat and h > back + 0.5:
            if h <= back + 1.5 and math.hypot(u, d - 1) <= seat * 0.9:
                return hat
            if h <= back + 7 and math.hypot(u, d - 1) <= seat * 0.55:
                return hat if h > back + 3.6 else trim
            return None
        # The shoulders lie on the top rail and the sleeves hang down.
        if back - 3 <= h <= back + 0.8 and a <= seat + 2.4 and abs(d) <= 2.6 - max(0, h - back + 1.5):
            return colour
        if seat < a <= seat + 2.8 and h > back - 17 + (3 if u > 0 else 0) and h < back - 1 and abs(d) <= 1.7:
            return trim if h < back - 14.4 + (3 if u > 0 else 0) else colour
        wave = 0.5 * math.sin(u * 1.1)
        if a <= seat + 0.6 and back - 19 + wave <= h < back - 1 and (1.0 <= d <= 2.0 + 0.4 * wave or -2.0 + 0.4 * wave <= d <= -1.0):
            return trim if h < back - 17.4 + wave or a < 0.7 and d > 0 else colour
        return None
    return dress


def heap(colours, seat):
    """Everything that was worn this week, on the seat."""
    def dress(u, h, d, v):
        if h < 0 or v < 4:
            return None
        r = math.hypot(u / (seat + 1.5), (d - seat + 1) / (seat + 0.5), h / 15)
        if r <= 1 + 0.07 * math.sin(u * 0.9 + h) + 0.05 * math.sin(d * 1.3):
            return colours[int((h * 0.45 + math.sin(u * 0.4) * 0.8 + math.cos(d * 0.5) * 0.7) % len(colours))]
        return None
    return dress


def gap(c):
    k = seed(Giant(c.build('nightlight_the_gap', (104, 60, 104), 'the ring none of the shapes will stand in: nine chairs with clothes over them, drawn up round it with their backs to it, and the shadows of all nine stop at its edge. '
                           'It is the size of a doorway and as round as one')), 'gap')
    C, RING, OUT = 52, 13.5, 36
    floor(k, lambda x, z: math.hypot(x - C, z - C) / 53)
    seats = []
    for i in range(9):
        a = TAU * i / 9 + 0.18
        seats.append((a, C + math.cos(a) * OUT, C + math.sin(a) * OUT))
    # Nine shadows run in towards the middle and stop as if they had been cut off with scissors.
    for a, x, z in seats:
        for t10 in range(0, 330):
            t = t10 / 10
            for w10 in range(-110, 111, 5):
                w = w10 / 10
                half = 6.8 + 0.5 * math.sin(t * 0.8) if t < 8 else 7.6 if t < 14 else 3.4 if t < 16 else 4.6
                if abs(w) <= half:
                    px, pz = x - math.cos(a) * (t + 6) - math.sin(a) * w, z - math.sin(a) * (t + 6) + math.cos(a) * w
                    if RING + 1.2 < math.hypot(px - C, pz - C) < OUT + 4:
                        k.set(round(px), 0, round(pz), SHADE)
    for x in range(104):
        for z in range(104):
            d = math.hypot(x - C, z - C)
            if d <= RING + 1.2:
                k.set(x, 0, z, 'smooth_quartz' if d > RING else 'white_concrete' if d > 9.2 else 'light_gray_concrete' if d > 8.2 else DARK if d > 4.6 else 'white_concrete')
    woods = ('dark_oak_planks', 'spruce_planks', 'birch_planks', 'stripped_dark_oak_wood')
    looks = [('gray_wool', 'light_gray_wool', 'black_wool'), ('blue_wool', 'light_blue_wool', None), ('light_gray_wool', 'white_wool', 'brown_wool'), ('brown_wool', 'black_wool', None), ('red_wool', 'white_wool', 'gray_wool'),
             ('black_wool', 'gray_wool', 'black_wool'), None, ('cyan_wool', 'white_wool', None), ('white_wool', 'light_blue_wool', 'blue_wool')]
    ways, tops = [], []
    for i, (a, x, z) in enumerate(seats):
        high, top = (13, 15, 14)[i % 3], 34 + (i * 2) % 3 // 2
        dress = shirt(*looks[i][:2], 7.0, top - high, looks[i][2]) if looks[i] else heap(('white_wool', 'blue_wool', 'gray_wool', 'red_wool', 'light_gray_wool'), 7.0)
        ways.append(chair(k, x, z, math.degrees(a) - 90, woods[i % 4], dress, high, 7.0, top - high)[1])
        tops.append((top, high))
    # They hold each other by the sleeves, all the way round, and it bears somebody who walks on it.
    for i in range(9):
        j = (i + 1) % 9
        ends = []
        for n, s_ in ((i, -1), (j, 1)):
            t, high = tops[n]
            ends.append(ways[n](s_ * (8.4 if looks[n] else 6.4), t - 0.6, -5.9 - (t - high) * 0.12))
        for q in range(41):
            v = q / 40
            x, y, z = (ends[0][n] + (ends[1][n] - ends[0][n]) * v for n in range(3))
            y -= 0.9 * math.sin(math.pi * v)
            own = looks[i if v < 0.5 else j] or ('birch_planks',) * 3
            for a in range(-2, 3):
                for b in range(-2, 3):
                    for d in (0, -1):
                        if math.hypot(round(x) + a - x, round(z) + b - z) <= 1.9:
                            k.soft(round(x) + a, round(y) + d, round(z) + b, own[1] if abs(v - 0.5) < 0.2 else own[0])
    # One tie hangs down as far as the seat, and a leg of that chair has rungs.
    x, z = 52, 88
    t, high = tops[2]
    zb = max(q for q in range(76, 90) if not k.empty(x, t - 4, q))
    k.fill(x - 1, high + 2, zb + 1, x + 1, t + 1, zb + 1, 'red_wool').set(x - 1, high + 2, zb + 1, 'air').set(x + 1, high + 2, zb + 1, 'air').ladder(x, zb + 2, high + 2, t + 1, 'south', None)
    k.air(x - 1, t + 2, zb - 2, x + 1, t + 6, zb + 5)
    lz = max(q for q in range(88, 100) if not k.empty(46, 8, q))
    k.fill(46, 1, lz, 46, high + 1, lz, 'birch_planks').air(46, high + 2, lz - 1, 46, high + 4, lz + 1).ladder(46, lz + 1, 1, high + 1, 'south', None)
    k.set(57, high + 2, 90, 'barrel[facing=up]').set(57, high + 3, 90, LAMP).loot(57, high + 2, 86, 'west', kind='barrel')
    k.note(48, high + 2, 86, 'Musical Chairs', 'Nine chairs and nobody has sat down. The music stopped before we came.', 'We moved one a foot closer to the ring to see what it would do. In the morning it was back, and the clothes on it had been folded.', facing='south')
    # The best of it stands on the back of the one chair with nothing on.
    x, y, z = ways[6](0, tops[6][0] + 1.6, -5.9 - (tops[6][0] - tops[6][1]) * 0.12)
    x, z = round(x), round(z)
    while k.empty(x, round(y) - 1, z) and y > 20:
        y -= 1
    k.loot(x, round(y), z, 'south', table='nightlight_high')
    k.note(C, 1, C + 19, 'Ring Log', 'None of them will stand in it. We put a coat in the middle to see. It was still there in the morning and it was the coat.',
           'The hole is the shape of the doorway. We did not need to measure it.', facing='south')
    k.loot(84, 1, 78, 'west', kind='barrel')
    k.zone('thin', C - 4, 1, C - 4, C + 4, 3, C + 4)
    bathe(k)
    k.finish(ground=FLOOR)


# the torch that went out

def post(c):
    k = seed(Giant(c.build('nightlight_post', (92, 42, 60), 'the camp MFLUX left, in the torch it brought along: it lies where somebody dropped it and its two batteries have rolled out. They kept it on the whole time '
                           'and did well until the batteries went')), 'post')
    floor(k, lambda x, z: max(abs(x - 45.5) / 47, abs(z - 29.5) / 31))
    CZ, CY, R = 21, 11.4, 10.4
    BODY, RIB, HEAD = 'red_concrete', 'polished_blackstone', 'black_concrete'
    # A round case with ribs to hold it by, a head that gets wider and a glass in front.
    table = [(16, 10.4), (60, 10.4), (62, 11.0), (68, 14.6), (76, 15.4), (79, 15.4)]

    def case(x, y, z):
        if x < 16 or x > 79:
            return 1
        r = lerp(table, x)
        return math.hypot(y - CY - max(0, r - 10.4), z - CZ) - r

    def skin(x, y, z):
        if x > 76:
            return 'smooth_quartz' if x > 77 else HEAD
        if x > 60:
            return HEAD
        if 22 <= x <= 54:
            a = math.degrees(math.atan2(y - CY, z - CZ))
            return RIB if x % 4 < 2 else BODY
        return BODY if x > 18 else 'gray_concrete'
    body = k.solid((14, 0, 2, 82, 41, 42), case, [skin, 'light_gray_concrete'], 'air')
    mirror = [(61, 3.0), (64, 6.4), (69, 10.4), (74, 12.8), (77, 13.6)]
    for x, y, z in sorted(body):
        r = math.hypot(y - CY - max(0, lerp(table, x) - 10.4), z - CZ)
        if x <= 18 and r < 8.6:
            k.air(x, y, z, x, y, z)
        elif x >= 77 and r < 13.8:
            k.set(x, y, z, 'glass' if x == 78 else 'air')
        elif x >= 61 and r < lerp(table, x) - 1.4:
            inner = lerp(mirror, min(77, x))
            k.set(x, y, z, 'air' if r < inner - 1.1 else 'iron_block' if r < inner + 0.6 else 'light_gray_concrete')
    # The bulb. It has gone.
    k.solid((60, 6, CZ - 4, 74, 18, CZ + 4), lambda x, y, z: math.hypot(math.hypot(y - CY - 1, z - CZ), max(0, x - 68)) - (3.3 if x > 65 else 2.2) if 61 <= x <= 72 else 1, [lambda x, y, z: 'gold_block' if x < 65 else 'gray_stained_glass'], 'air')
    k.line((66, 12, CZ - 1), (69, 14, CZ), 'iron_bars').line((66, 12, CZ + 1), (69, 14, CZ), 'iron_bars')
    # Inside: a floor, four bunks, the store, the bench, and a door through the back of the mirror.
    for x in range(16, 61):
        for z in range(CZ - 8, CZ + 9):
            if (x, 4, z) in body and (k.empty(x, 5, z) or k.empty(x, 4, z)):
                k.set(x, 4, z, PLANK if x % 6 else 'dark_oak_planks')
            for y in (2, 3):
                if (x, y, z) in body and k.empty(x, y, z):
                    k.set(x, y, z, 'light_gray_concrete')
    for i in range(4):
        k.fill(16 - i, 1, CZ - 3, 16 - i, 4 - i, CZ + 3, PLANK if i else 'light_gray_concrete')
    for i in range(1, 4):
        k.fill(16 - i, 4 - i + 1, CZ - 3, 16 - i, 4 - i + 1, CZ + 3, 'spruce_stairs[facing=east]')
    k.air(59, 5, CZ + 4, 64, 7, CZ + 5).fill(59, 4, CZ + 4, 64, 4, CZ + 5, 'iron_block')
    for x, side in ((22, -1), (30, -1), (22, 1), (30, 1)):
        k.bed(x, 5, CZ + side * 6, 'east', ('gray', 'blue', 'light_gray', 'red')[(x // 8 + side) % 4]).fill(x, 9, CZ + side * 7, x + 3, 9, CZ + side * 7, 'spruce_slab[type=top]')
    k.fill(37, 5, CZ - 7, 41, 5, CZ - 7, 'barrel[facing=up]').fill(38, 6, CZ - 7, 40, 6, CZ - 7, 'barrel[facing=south]').set(42, 5, CZ - 7, 'chest[facing=south]').loot(37, 6, CZ - 7, 'south')
    k.set(37, 5, CZ + 7, 'smithing_table').set(38, 5, CZ + 7, 'crafting_table').set(39, 5, CZ + 7, 'grindstone[face=floor,facing=north]').set(41, 5, CZ + 7, 'smoker[facing=north,lit=true]').set(42, 5, CZ + 7, 'barrel[facing=up]').set(42, 6, CZ + 7, LAMP)
    k.table(47, 5, CZ - 2, 4, 3, 'spruce', ('candle[candles=3,lit=true]', 'flower_pot')).chair(48, 5, CZ - 3, 'north').chair(48, 5, CZ + 1, 'south').chair(51, 5, CZ - 1, 'east')
    k.lamps(17, (26, CZ), (40, CZ), (54, CZ))
    k.note(45, 5, CZ + 5, 'Field Post, F1', 'MFLUX field post. Bed, store, bench. Mend the lamps and all of it works here and nowhere else. The lamps are out. Do not leave them so.',
           'The torches were for the shapes and not for us. We learned the difference when the batteries went.', facing='north')
    # The switch says ON. It is also the hatch.
    k.fill(34, 21, CZ - 3, 47, 22, CZ + 3, 'gray_concrete').fill(35, 23, CZ - 2, 40, 23, CZ + 2, 'light_gray_concrete').fill(44, 22, CZ - 1, 45, 22, CZ + 1, 'red_concrete')
    k.fill(33, 5, CZ - 3, 33, 22, CZ - 3, 'stripped_spruce_log[axis=y]').air(34, 21, CZ - 3, 34, 24, CZ - 3).ladder(34, CZ - 3, 5, 22, 'east', None)
    k.chair(46, 23, CZ, 'west').set(47, 23, CZ - 2, 'barrel[facing=up]').set(47, 24, CZ - 2, LAMP).loot(47, 23, CZ + 2, 'west', kind='barrel')
    # The cap from its end, with the spring in it, and the two batteries that rolled out.
    k.solid((0, 0, 0, 14, 24, 20), lambda x, y, z: max(math.hypot(x - 6.5, z - 8) - 6.2, abs(y - 2.5) - 2.4), [{'gray_concrete': 1}, 'light_gray_concrete'], 'air')
    k.air(2, 4, 4, 11, 5, 12)
    for n in range(150):
        a = n * 0.2
        k.soft(round(6.5 + math.cos(a) * 3.2), 4 + int(n / 14), round(8 + math.sin(a) * 3.2), 'iron_block')
    CELL = 7.6
    for (ox, oz), yaw, dead in (((26, 46), 8.0, False), ((64, 49), -14.0, True)):
        into, out = turned((ox, 1 + CELL - 0.4, oz), yaw), outof((ox, 1 + CELL - 0.4, oz), yaw)

        def cell(x, y, z):
            u, v, w = into(x, y, z)
            r = math.hypot(v, w)
            return max(r - CELL, abs(u) - 13) if r > 2.6 or u < 0 else max(r - 2.6, abs(u) - 15.4)

        def label(x, y, z):
            u, v, w = into(x, y, z)
            if u > 13:
                return 'iron_block'
            if u > 12.2:
                return 'iron_block' if math.hypot(v, w) < 6 else 'waxed_cut_copper'
            if u < -12.2:
                return 'iron_block'
            if 7 < u <= 12.2:
                return 'waxed_cut_copper'
            if abs(u - 6.4) < 0.7:
                return 'white_concrete'
            if abs(math.atan2(v, w) - 0.6) < 0.34 and (abs(u + 3) < 4.6 and abs(v - w * 0.7) < 1.1 or abs(u + 3) < 1.1):
                return 'white_concrete'
            return DARK if dead is False or grain(x, y, z, 2) > -0.6 else 'green_terracotta'
        k.solid((ox - 19, 0, oz - 13, ox + 19, 18, oz + 12), cell, [label], DARK if not dead else 'air')
        if dead:
            # This one is empty in every way. It has leaked and somebody keeps their spare things in it.
            for p in cells((ox - 19, 1, oz - 12, ox + 19, 18, oz + 11), lambda *p: cell(*p) <= 0):
                u, v, w = into(*p)
                if u < -11.6 and math.hypot(v, w) < 6.2:
                    k.air(*p, *p)
                elif p[1] <= 2 and math.hypot(v, w) < CELL - 0.9:
                    k.set(*p, 'gray_concrete')
            for n in range(60):
                a, r = k.rng.uniform(0, TAU), k.rng.uniform(0, 6)
                k.soft(round(ox - 16 + math.cos(a) * r), 1, round(oz + 4 + math.sin(a) * r * 0.8), {'white_carpet': 3, 'light_gray_carpet': 1})
            k.fill(ox - 15, 1, oz + 2, ox - 14, 1, oz + 5, 'calcite').fill(ox - 13, 1, oz + 1, ox - 12, 2, oz + 5, 'calcite').air(ox - 15, 3, oz + 1, ox - 11, 5, oz + 5)
            k.crates(ox - 3, 3, oz, 6, spread=2).loot(ox + 8, 3, oz - 1, 'west', table='nightlight_high').set(ox + 7, 3, oz + 2, LAMP).set(ox - 9, 3, oz + 3, LAMP)
            k.note(ox + 2, 3, oz + 3, 'Best Before', 'The date on it is a good one. It is not a year anybody has had yet.', facing='north')
    k.zone('post', 40, 5, CZ - 2, 40, 5, CZ - 2).zone('bed', 22, 5, CZ - 6, 23, 5, CZ - 6).zone('store', 37, 5, CZ - 7, 42, 6, CZ - 7).zone('bench', 37, 5, CZ + 7, 39, 5, CZ + 7)
    bathe(k)
    k.finish(ground=FLOOR)


# the coats in the hall

def hanging(k, x, y0, y1, z, wide, deep, colour, lining, trim, belt=None, buttons=BRASS, sleeves=True, hood=False, room=True):
    """A coat on a hook, hollow, with its shoulders at y1 and its hem at y0. It hangs with its back to the wall, which is to the north."""
    H = y1 - y0
    shape = [(0, 1.0), (0.3, 0.9), (0.52, 0.8), (0.6, 0.82), (0.85, 0.98), (0.95, 0.86), (1.0, 0.5)]
    depth = [(0, 1.0), (0.5, 0.86), (0.85, 1.0), (1.0, 0.7)]

    def rule(px, py, pz):
        t = (py - y0) / H
        if t < 0 or t > 1.1:
            return 1
        a, b = wide * lerp(shape, min(1, t)), deep * lerp(depth, min(1, t))
        if t < 0.55:
            a += (0.55 - t) * 2.4 * math.sin(math.atan2(pz - z, px - x) * 9)
        d = math.hypot((px - x) / a, (pz - z) / b) - 1 if t <= 1 else 1
        if t > 0.93:
            d = min(d, math.hypot((px - x) / (wide * 0.46), (pz - z) / (deep * 0.8)) - 1)
        if sleeves:
            for s_ in (-1, 1):
                d = min(d, rod((px, py, pz), (x + s_ * wide * 0.82, y1 - H * 0.12, z), (x + s_ * wide * 1.16, y0 + H * 0.36, z + 1), 3.1, 2.7) / 3)
        if hood:
            d = min(d, (math.dist((px, py, pz), (x, y1 + 2, z - 1)) - wide * 0.5) / 4)
        return d

    def cloth(px, py, pz):
        off, front, t = px - x, pz > z + deep * 0.3, (py - y0) / H
        if sleeves and abs(off) > wide * 0.94 and t < 0.44:
            return trim
        if belt and abs(t - 0.55) < 0.028:
            return belt if abs(off) > 1.6 or not front else BRASS
        if front and abs(off) < 0.6 and t < 0.86:
            return DARK
        if front and buttons and round(off) == 2 and (py - y0) % 7 in (3, 4) and t < 0.84:
            return buttons
        if t > 0.84 and front and abs(off) < (1.02 - t) * wide * 1.6:
            return lining
        if t > 0.97 or (py - y0) < 1.4:
            return trim
        return colour
    box = (math.floor(x - wide * 1.6 - 4), y0, math.floor(z - deep - 4), math.ceil(x + wide * 1.6 + 4), y1 + 12, math.ceil(z + deep + 4))
    return k.solid(box, rule, [cloth], 'air' if room else colour)


def bowler(k, x, y, z, r, tone, band):
    """A hat, hollow, with a brim one can walk on."""
    k.solid((math.floor(x - r * 1.9), y, math.floor(z - r * 1.9), math.ceil(x + r * 1.9), y + 14, math.ceil(z + r * 1.9)), lambda px, py, pz: max(math.hypot(px - x, pz - z) - r * 1.9, abs(py - y) - 0.4), [tone], tone)
    k.solid((math.floor(x - r - 1), y, math.floor(z - r - 1), math.ceil(x + r + 1), y + 16, math.ceil(z + r + 1)), lambda px, py, pz: math.hypot(math.hypot(px - x, pz - z), max(0, py - y - 3) * 1.15) - r if py >= y else 1,
            [lambda px, py, pz: band if py <= y + 2 else tone], 'air')


def wellington(k, x, z, colour, sole, h=20):
    """A rubber boot, its toe to the south, with a room in it."""
    def rule(px, py, pz):
        u, w, v = px - x, pz - z, py - 1
        leg = max(math.hypot(u / 5.2, w / 5.6) * 5.4 - 5.4, v - h) if v > 5 else 99
        foot = max(math.hypot(u / 5.4, (w - 5) / 11.4) * 6 - 6, v - 9.6 + max(0, w - 4) * 0.42)
        return min(leg, foot)

    def skin(px, py, pz):
        return sole if py <= 2 else 'white_concrete' if h - 2 <= py <= h - 1 else colour
    body = k.solid((x - 8, 1, z - 9, x + 8, h + 1, z + 19), rule, [skin], 'air')
    for p in body:
        if p[1] == h + 1 or p[1] == h and math.hypot((p[0] - x) / 5.2, (p[2] - z) / 5.6) < 0.8:
            k.air(*p, *p)
        elif p[1] <= 2:
            k.set(*p, sole)
    return body


def rail(c):
    k = seed(Giant(c.build('nightlight_coat_rail', (108, 78, 48), 'the coat rail in the hall: a board with six hooks and a coat with a hat on each of five of them. The sixth coat hangs on nothing. It has shoes on')), 'rail')
    F, HY = 9, 62
    floor(k, lambda x, z: max(abs(x - 53.5) / 55, abs(z - 20) / 29))
    top = [round(70 + 2.6 * math.sin(x * 0.11 + 4) + 1.6 * math.sin(x * 0.47)) for x in range(108)]
    for x in range(2, 106):
        for y in range(1, top[x] + 1):
            stripe = 'brown_terracotta' if x % 10 < 5 else 'terracotta'
            k.set(x, y, F, 'dark_oak_planks' if y <= 28 and (x % 9 == 0 or y in (1, 2, 27, 28)) else WOOD if y <= 28 else stripe).fill(x, y, F - 2, x, y, F - 1, 'white_terracotta')
            if y % 13 == 0 or x in (2, 105):
                k.set(x, y, F - 3, PLANK)
    k.fill(2, 29, F + 1, 105, 29, F + 2, 'dark_oak_planks')
    # The board with its hooks.
    k.fill(4, HY - 3, F + 1, 103, HY + 4, F + 2, 'dark_oak_planks').fill(4, HY - 2, F + 2, 103, HY + 3, F + 2, WOOD)
    xs = (15, 33, 51, 69, 87)
    for x in (*xs, 100):
        k.fill(x - 1, HY - 2, F + 3, x + 1, HY + 2, F + 3, 'waxed_cut_copper').fill(x, HY - 1, F + 4, x, HY - 1, F + 8, BRASS).fill(x, HY - 1, F + 9, x, HY + 2, F + 9, BRASS).fill(x, HY + 1, F + 4, x, HY + 1, F + 6, BRASS)
        ball(k, x, HY + 3, F + 9, 1.4, BRASS)
    Z = F + 10
    coats = [(17, 'gray_wool', 'black_wool', 'light_gray_wool', 'black_concrete', BRASS, 'black_wool', 'red_wool'), (22, 'blue_wool', 'light_blue_wool', 'light_blue_wool', None, 'white_concrete', 'blue_wool', 'white_wool'),
             (12, 'black_wool', 'red_wool', 'gray_wool', None, BRASS, 'black_wool', 'gray_wool'), (26, 'light_gray_wool', 'white_wool', 'brown_wool', 'brown_wool', 'brown_concrete', 'brown_wool', 'black_wool'),
             (15, 'green_wool', 'black_wool', 'lime_wool', 'black_concrete', None, 'green_wool', 'black_wool')]
    for n, (x, (low, colour, lining, trim, belt, buttons, hat, band)) in enumerate(zip(xs, coats)):
        body = hanging(k, x, low, HY - 4, Z, 7.4, 5.4, colour, lining, trim, belt, buttons)
        k.fill(x, HY - 6, Z - 1, x, HY - 1, Z - 1, BRASS)
        bowler(k, x, HY + 4, Z - 1, 4.8, hat, band)
        # A floor at the height of the pocket, a pole to climb and a way out of the hat on both sides.
        f = (30, 38, 34, 42, 40)[n]
        for px, py, pz in body:
            if py == f and k.empty(px, py, pz) or py == low and k.empty(px, py, pz):
                k.set(px, py, pz, colour)
        foot = f + 1 if n else low + 1
        k.fill(x - 3, foot, Z, x - 3, HY + 4, Z, 'stripped_spruce_log[axis=y]').air(x - 2, foot, Z, x - 2, HY + 7, Z).ladder(x - 2, Z, foot, HY + 4, 'east', None)
        for q in (-1, 1):
            k.air(x + q * 4, HY + 5, Z - 1, x + q * 6, HY + 6, Z)
        k.set(x + 3, f + 1, Z - 3, LAMP)
        if n == 0:
            k.note(x + 3, f + 1, Z + 1, 'Hall Rail', 'Every hook has a coat. We counted them twice. The second count was one more than the first.',
                   'Nobody has hung one up since we arrived. We have checked the sleeves for hands.', facing='west')
        elif n == 1:
            k.bed(x + 2, f + 1, Z - 2, 'west', 'blue').loot(x + 4, f + 1, Z + 1, 'west', kind='barrel')
        elif n == 2:
            k.table(x, f + 1, Z + 1, 3, 1, 'dark_oak', ('candle[candles=3,lit=true]', 'flower_pot')).set(x + 4, f + 1, Z - 1, 'barrel[facing=up]')
        elif n == 3:
            k.loot(x + 3, f + 1, Z + 1, 'west').set(x + 1, f + 1, Z - 3, 'loom[facing=south]')
        else:
            k.crates(x + 2, f + 1, Z, 4, spread=1).loot(x + 1, HY + 5, Z - 3, 'south', table='nightlight_high')
            k.note(x + 2, HY + 5, Z + 1, 'Under the Last Hat', 'There is a sixth hook. It has been polished lately, by a sleeve.', facing='north')
    # The way up: a scarf out of the first coat, and a slit in the hem behind it.
    for y in range(1, 19):
        k.fill(12, y, Z + 6, 16, y, Z + 6, 'red_wool' if y // 3 % 2 else 'white_wool')
    k.fill(12, 1, Z + 7, 16, 1, Z + 11, 'red_wool').fill(12, 0, Z + 12, 16, 0, Z + 17, 'white_wool').air(14, 1, Z + 7, 14, 1, Z + 7).ladder(14, Z + 7, 1, 18, 'south', None)
    k.air(13, 19, Z + 2, 15, 21, Z + 8)
    # The one more. It has no hook and it has shoes on.
    SX, SZ = 96, 33
    for s_ in (-1, 1):
        for p in cells((SX + s_ * 4 - 5, 1, SZ - 8, SX + s_ * 4 + 5, 8, SZ + 14), lambda *p: math.hypot((p[0] - SX - s_ * 4) / 3.4, max(0, abs(p[2] - SZ - 2) - 5) / 4.2, (p[1] - 1) / (6.4 - max(0, p[2] - SZ) * 0.28)) <= 1):
            k.set(*p, 'brown_concrete' if p[1] == 1 else DARK)
        k.fill(SX + s_ * 4 - 1, 5, SZ - 3, SX + s_ * 4 + 1, 13, SZ - 1, 'gray_wool')
    body = hanging(k, SX, 10, 56, SZ, 7.6, 5.6, 'brown_wool', 'white_wool', 'black_wool', 'black_concrete', BRASS)
    bowler(k, SX, 60, SZ, 4.8, 'gray_wool', 'black_wool')
    for px, py, pz in body:
        if py in (10, 38) and k.empty(px, py, pz):
            k.set(px, py, pz, 'brown_wool')
    k.fill(SX, 2, SZ, SX, 39, SZ, 'stripped_spruce_log[axis=y]').air(SX, 1, SZ + 1, SX, 41, SZ + 1).ladder(SX, SZ + 1, 1, 38, 'south', None).air(SX, 39, SZ, SX, 39, SZ)
    k.set(SX, 1, SZ, 'stripped_spruce_log[axis=y]').set(SX - 4, 39, SZ - 1, LAMP).loot(SX + 4, 39, SZ - 1, 'west', kind='barrel')
    k.note(SX + 3, 39, SZ + 2, 'The One More', 'This one is not hanging. We looked for what holds it up and there was a floor in the way.', 'It was on the other side of the hall yesterday.', facing='west')
    # A pair of boots by the door, and what has been put into the pot.
    for x, z, colour in ((26, 31, 'red_concrete'), (40, 34, 'red_concrete')):
        wellington(k, x, z, colour, DARK)
        k.air(x + 3, 3, z - 1, x + 7, 6, z + 1).fill(x + 3, 2, z - 1, x + 5, 2, z + 1, DARK).fill(x + 6, 1, z - 1, x + 7, 1, z + 1, DARK)
        k.set(x, 3, z + 11, LAMP)
    k.bed(25, 3, 34, 'south', 'red').set(28, 3, 37, 'barrel[facing=up]').loot(40, 3, 43, 'north', kind='barrel').crates(39, 3, 34, 3, spread=1)
    pot = [(1, 4.6), (6, 5.8), (14, 5.2), (19, 6.4), (21, 6.6)]
    k.solid((62, 1, 25, 80, 22, 43), lambda x, y, z: spun((x - 71, y, z - 34), pot), [lambda x, y, z: 'white_terracotta' if y in (3, 18) else 'blue_terracotta' if (y - 6) * (y - 14) < 0 and math.sin(math.atan2(z - 34, x - 71) * 6) > math.cos(y * 0.8) else 'white_concrete'], 'air')
    k.air(66, 21, 29, 76, 22, 39)
    for x in range(65, 78):
        for z in range(28, 41):
            if math.hypot(x - 71, z - 34) <= 5.6 and k.empty(x, 2, z):
                k.set(x, 2, z, 'brown_terracotta')
    # It has been knocked over once. The piece that came out lies before it.
    k.air(69, 3, 38, 71, 5, 42).set(72, 3, 40, 'air').set(70, 6, 40, 'air').fill(69, 2, 39, 72, 2, 40, 'white_concrete').fill(69, 1, 41, 72, 1, 42, 'white_concrete').fill(66, 1, 43, 68, 1, 45, 'blue_terracotta')
    path = [(71, 3, 34), (72, 40, 31)]
    k.solid((64, 3, 24, 82, 60, 40), lambda x, y, z: rod((x, y, z), path[0], path[1], 1.4, 3.6) + 0.5 * math.sin(math.atan2(z - 32, x - 71) * 5 + y * 0.25), [lambda x, y, z: DARK if (x + z + y // 3) % 4 else 'gray_concrete'], DARK)
    for a in range(0, 200, 8):
        t = math.radians(a)
        ball(k, 72.5 - 4 + 4 * math.cos(t), 46 + 4.4 * math.sin(t), 31, 1.2, 'stripped_oak_wood')
    k.line((72, 40, 31), (72, 46, 31), 'stripped_oak_wood', 1)
    k.loot(84, 1, 40, 'south', kind='barrel')
    bathe(k)
    k.finish(ground=FLOOR)


def teddy(k, x, y, z, fur='brown_wool', size=1.0):
    """A bear that sits with its legs out in front, its seat at y, looking south. One of its eyes has come off. Returns every cell of it."""
    o = (x, y, z)

    def soft(p):
        u, v, w = ((p[i] - o[i]) / size for i in range(3))
        d = (math.sqrt((u / 9.0) ** 2 + ((v - 10) / 10.6) ** 2 + (w / 8.0) ** 2) - 1) * 8
        d = min(d, (math.sqrt((u / 8.6) ** 2 + ((v - 25.5) / 7.8) ** 2 + ((w - 1) / 7.6) ** 2) - 1) * 8)
        for s_ in (-1, 1):
            d = min(d, max(math.dist((u, v, w * 1.4), (s_ * 7.2, 32, 0)) - 3.7, 0.0) if math.dist((u, v, w * 1.4), (s_ * 7.2, 32, 0)) > 3.7 else -1)
            d = min(d, rod((u, v, w), (s_ * 7.6, 16, 1), (s_ * 10.4, 7.5, 7), 3.2, 3.5), rod((u, v, w), (s_ * 5.6, 3.6, 4), (s_ * 8.0, 3.6, 14), 3.9, 4.2))
        return min(d, math.sqrt((u / 3.9) ** 2 + ((v - 23.6) / 3.2) ** 2 + ((w - 8) / 3.4) ** 2) * 3.4 - 3.4)

    def coat(*p):
        u, v, w = ((p[i] - o[i]) / size for i in range(3))
        if math.sqrt((u / 3.9) ** 2 + ((v - 23.6) / 3.2) ** 2 + ((w - 8) / 3.4) ** 2) <= 1.08:
            return DARK if v > 24.4 and w > 9.8 and abs(u) < 1.7 else 'white_terracotta'
        if w > 15.6 and any(math.hypot(u - s_ * 8.0, v - 3.6) < 2.9 for s_ in (-1, 1)):
            return 'pink_terracotta'
        if any(math.hypot(u - s_ * 7.2, v - 32) < 2.0 and w > 0.6 for s_ in (-1, 1)):
            return 'pink_terracotta'
        if w > 6 and math.hypot(u - 3.4, v - 27.6) < 1.5:
            return DARK
        if w > 5 and v < 19 and math.hypot(u / 5.4, (v - 10) / 6.6) < 1:
            return 'white_terracotta' if math.hypot(u / 5.4, (v - 10) / 6.6) < 0.86 else 'brown_terracotta'
        return fur if grain(*p, 2.2) > -0.5 else 'brown_terracotta'
    r = math.ceil(18 * size)
    return k.solid((math.floor(x - 15 * size), math.floor(y), math.floor(z - 10 * size), math.ceil(x + 15 * size), math.ceil(y + 37 * size), math.ceil(z + 20 * size)), lambda *p: soft(p), [coat, 'white_wool'], 'air')


def dresser(c):
    k = seed(Giant(c.build('nightlight_dresser', (98, 102, 84), 'the chest of drawers, with every drawer pulled out a little less than the one under it, so that it is a stair for somebody. Each holds a room of folded clothes and nobody remembers folding '
                           'them. The third goes back further than the dresser does. A bear sits on top and looks over the edge')), 'dresser')
    floor(k, lambda x, z: max(abs(x - 48.5) / 50, abs(z - 42) / 43))
    X0, X1, Z0, Z1, TOP, M = 17, 80, 20, 48, 63, 48
    BODY, FRONT = 'birch_planks', CREAM
    rows = [(7 + 11 * i, (24, 19, 14, 9, 4)[i]) for i in range(5)]
    # The case: two sides, a back, rails between the drawers, a top that sticks out and four turned feet.
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            edge = x <= X0 + 1 or x >= X1 - 1 or z == Z0
            if edge:
                k.fill(x, 6, z, x, TOP - 1, z, BODY)
            k.set(x, 6, z, BODY)
    for y, _ in rows:
        k.fill(X0 + 2, y - 1, Z1 - 3, X1 - 2, y - 1, Z1, BODY)
    k.fill(X0 - 2, TOP - 1, Z0 - 1, X1 + 2, TOP - 1, Z1 + 2, 'stripped_birch_wood').fill(X0 - 3, TOP, Z0 - 2, X1 + 3, TOP, Z1 + 3, BODY)
    for x in (X0 + 4, X1 - 4):
        for z in (Z0 + 4, Z1 - 4):
            k.solid((x - 5, 1, z - 5, x + 5, 6, z + 5), lambda px, py, pz: spun((px - x, py, pz - z), [(1, 2.2), (3, 3.8), (5, 4.2), (6, 3.6)]), ['stripped_birch_wood'], BODY)
    KNOBS = ('red_concrete', 'yellow_concrete', 'lime_concrete', 'light_blue_concrete', 'pink_concrete')
    boxes = []
    for i, (y, pull) in enumerate(rows):
        zf, zb = Z1 + pull, Z0 + 1 if i != 2 else 5
        k.fill(X0 + 2, y, zb, X1 - 2, y, zf, PLANK).air(X0 + 3, y + 1, zb + 1, X1 - 3, y + 9, zf - 2)
        k.fill(X0 + 2, y + 1, zb, X0 + 2, y + 8, zf, PLANK).fill(X1 - 2, y + 1, zb, X1 - 2, y + 8, zf, PLANK).fill(X0 + 2, y + 1, zb, X1 - 2, y + 8, zb, PLANK)
        for x in range(X0 + 1, X1):
            for h in range(10):
                rim = x in (X0 + 1, X1 - 1) or h in (0, 9)
                star = any((x - a, h - 5) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) for a in (M, X0 + 6, X1 - 6))
                k.set(x, y + h, zf - 1, BODY).set(x, y + h, zf, BODY if rim else KNOBS[i] if star else FRONT)
        for x in (M - 16, M + 16):
            k.fill(x, y + 5, zf + 1, x, y + 5, zf + 2, 'iron_block')
            ball(k, x, y + 5, zf + 4, 2.5, KNOBS[i])
        boxes.append((y, zb + 1, zf - 2))
    # The third one comes out at the back as well.
    y = rows[2][0]
    k.air(X0 + 3, y + 1, Z0 - 2, X1 - 3, y + 8, Z0 + 1)
    k.fill(X0 + 2, y + 9, 5, X1 - 2, y + 9, Z0 - 1, PLANK)
    bear = teddy(k, M, TOP + 1, 42)

    def folded(x0, z0, x1, z1, y, colours):
        """A pile of folded things, each three high, with the fold to the front."""
        for n, (colour, trim) in enumerate(colours):
            h = y + 3 * n
            k.fill(x0, h, z0, x1, h + 2, z1, colour).fill(x0, h + 1, z1, x1, h + 1, z1, trim)
            for x in (x0, x1):
                k.set(x, h + 2, z1, 'air' if n == len(colours) - 1 else trim).set(x, h, z1, 'air' if n == 0 else trim)
        return y + 3 * len(colours)

    def garment(x, zf, y0, y1, what, over=True):
        """Something that hangs out of a drawer over its front and has rungs on it, outside and in."""
        for y in range(y0, y1 + 1):
            wide = 2 if what != 'tie' else 1 + (y < y0 + 9)
            for u in range(-wide, wide + 1):
                tone = {'sock': 'red_wool' if (y // 2) % 2 else 'white_wool', 'tie': 'purple_wool' if (y + u) % 5 else 'yellow_wool', 'sleeve': 'white_wool' if y < y0 + 3 else 'blue_wool',
                        'scarf': ('orange_wool', 'yellow_wool', 'brown_wool')[(y // 3) % 3], 'stocking': 'lime_wool' if y > y0 + 2 else 'green_wool'}[what]
                k.set(x + u, y, zf + 1, tone)
        if over:
            k.fill(x - 2, y1 + 1, zf - 2, x + 2, y1 + 1, zf + 1, {'sock': 'red_wool', 'tie': 'purple_wool', 'sleeve': 'blue_wool', 'scarf': 'orange_wool', 'stocking': 'lime_wool'}[what])
        k.air(x, y0, zf + 2, x, y1 + 4, zf + 2).ladder(x, zf + 2, y0, y1 + over, 'south', None)
        k.fill(x - 2, y1 - 1, zf - 2, x + 2, y1, zf - 2, {'sock': 'red_wool', 'tie': 'purple_wool', 'sleeve': 'blue_wool', 'scarf': 'orange_wool', 'stocking': 'lime_wool'}[what])
        k.air(x - 1, y1 - 7, zf - 2, x - 1, y1 + 4, zf - 2).ladder(x - 1, zf - 2, y1 - 7, y1, 'north', None).air(x - 1, y1 + 1, zf - 2, x - 1, y1 + 1, zf - 2)
    # First: jumpers, piled up into a street. A button lies on one of them.
    y = rows[0][0] + 1
    W = [('red_wool', 'white_wool'), ('blue_wool', 'light_blue_wool'), ('white_wool', 'light_gray_wool'), ('green_wool', 'lime_wool'), ('gray_wool', 'light_gray_wool'), ('orange_wool', 'yellow_wool'), ('light_blue_wool', 'white_wool'),
         ('purple_wool', 'magenta_wool'), ('brown_wool', 'orange_wool'), ('yellow_wool', 'white_wool'), ('cyan_wool', 'light_blue_wool'), ('pink_wool', 'white_wool')]
    n = 0
    for ax, bx in ((20, 30), (34, 45), (50, 61), (66, 77)):
        for az, bz in ((23, 33), (37, 47), (51, 61)):
            folded(ax, az, bx, bz, y, [W[(n * 5 + q) % 12] for q in range(1 + (n * 7) % 3 if bz < 60 else 1 + n % 2)])
            n += 1
    for x in range(52, 60):
        for z in range(52, 60):
            if math.hypot(x - 55.5, z - 55.5) < 3.7 and k.empty(x, y + 6, z) and not k.empty(x, y + 5, z):
                k.set(x, y + 6, z, 'light_gray_concrete' if x in (54, 57) and z in (54, 57) else DARK)
    k.note(47, y, 63, 'Bottom Drawer', 'There is an eye in here, on top of the green one. It has four holes and a bit of thread in it.', 'We have not told the bear.', facing='north')
    k.loot(32, y, 35, 'south', kind='barrel').bed(63, y, 30, 'south', 'red').set(64, y, 34, LAMP).set(47, y, 40, LAMP)
    # Second: socks, rolled into pairs. One of them is alone.
    y = rows[1][0] + 1
    n = 0
    for x in range(25, 76, 11):
        for z in range(28, 60, 11):
            n += 1
            tone, cuff = W[n % 12]
            for s_ in ((-1, 1) if n != 8 else (0, )):
                for p in cells((x - 9, y, z - 5, x + 9, y + 8, z + 5), lambda *p: math.dist(p, (x + s_ * 2.6, y + 2.4, z)) <= 3.1):
                    k.set(*p, cuff if (p[0] + p[1]) % 4 == 0 else tone)
    k.note(36, y, 61, 'Second Drawer', 'Socks, paired. Socks, paired. Socks, paired. We did not do this.', 'One of them has nobody. We left it a light.', facing='north')
    k.set(63, y, 34, LAMP).loot(30, y, 34, 'east', kind='barrel').set(52, y, 45, LAMP)
    # Third: shirts, and a way on behind them. At the end of it stands a chest of drawers with every drawer pulled out.
    y = rows[2][0] + 1
    for x0, z0, tone in ((21, 40, 'white_wool'), (36, 40, 'light_blue_wool'), (63, 40, 'white_wool'), (21, 22, 'light_gray_wool'), (63, 22, 'light_blue_wool')):
        k.fill(x0, y, z0, x0 + 11, y + 2, z0 + 13, tone).fill(x0 + 3, y + 3, z0 + 11, x0 + 8, y + 3, z0 + 13, tone).fill(x0 + 4, y + 3, z0 + 12, x0 + 7, y + 3, z0 + 12, 'white_wool')
        for q in range(4):
            k.set(x0 + 5, y + 3, z0 + 1 + q * 3, 'smooth_quartz_slab[type=bottom]')
    for z in range(8, 56):
        k.fill(51 + round(2 * math.sin(z * 0.11)), y - 1, z, 57 + round(2 * math.sin(z * 0.11)), y - 1, z, 'purple_wool' if z % 7 < 5 else 'yellow_wool')
    k.fill(44, y, 7, 60, y + 5, 9, BODY)
    for q in range(3):
        k.fill(45, y + 1 + q * 2, 10, 59, y + 1 + q * 2, 12 - q, 'birch_slab[type=top]').fill(46, y + 1 + q * 2, 9, 58, y + 1 + q * 2, 9, PLANK)
    k.set(52, y + 6, 8, 'brown_wool').set(52, y + 7, 8, 'brown_terracotta')
    k.loot(64, y, 8, 'west').set(40, y, 8, LAMP).set(66, y, 14, LAMP).set(38, y, 26, LAMP)
    k.note(47, y, 14, 'Third Drawer', 'This is the one that goes back further than the dresser does. We walked for a minute and came to a chest of drawers with every drawer pulled out.',
           'A bear sits on it. We did not open the third one.', facing='north')
    # Fourth: letters with a ribbon round them, and the box that plays when somebody lifts the lid.
    y = rows[3][0] + 1
    for x0, z0, h in ((22, 26, 4), (24, 40, 3), (68, 26, 5)):
        for q in range(h):
            k.fill(x0, y + q, z0, x0 + 8, y + q, z0 + 11, 'white_concrete' if q % 2 else 'smooth_sandstone')
        k.fill(x0 + 4, y, z0, x0 + 4, y + h, z0 + 11, 'pink_wool').fill(x0, y + h, z0 + 5, x0 + 8, y + h, z0 + 5, 'pink_wool')
    k.fill(40, y, 26, 58, y + 3, 38, 'red_nether_bricks').air(42, y + 1, 28, 56, y + 3, 36).fill(42, y, 28, 56, y, 36, 'red_wool').fill(40, y + 4, 25, 58, y + 7, 25, 'red_nether_bricks').fill(41, y + 4, 26, 57, y + 7, 26, 'pink_wool')
    for z in range(29, 36):
        for u in range(-2, 3):
            for v in range(-2, 3):
                if math.hypot(u, v) <= 2.3:
                    k.set(45 + u, y + 3 + v, z, BRASS if (u * 3 + v * 5 + z * 7) % 6 else 'iron_block') if y + 3 + v > y else None
    k.fill(48, y + 1, 30, 48, y + 2, 35, 'iron_block').set(53, y + 1, 32, 'smooth_quartz').set(53, y + 2, 32, 'pink_wool').set(53, y + 3, 32, 'white_wool').fill(52, y + 2, 32, 54, y + 2, 32, 'pink_wool')
    k.note(61, y, 30, 'Fourth Drawer', 'A box that plays when the lid goes up. The lid is up.', 'It is wound right to the end. Something wound it.', facing='west')
    k.loot(36, y, 30, 'east', kind='barrel').set(60, y, 44, LAMP).set(38, y, 44, LAMP)
    # Fifth: buttons, marbles, a key for something.
    y = rows[4][0] + 1
    for x, z, tone in ((24, 28, 'red_concrete'), (32, 36, 'light_blue_concrete'), (40, 26, 'yellow_concrete'), (66, 40, 'lime_concrete'), (73, 28, 'pink_concrete')):
        for px, py, pz in cells((x - 4, y, z - 4, x + 4, y, z + 4), lambda *p: math.hypot(p[0] - x, p[2] - z) <= 3.7):
            if (abs(px - x), abs(pz - z)) != (1, 1):
                k.set(px, y, pz, tone)
    for x, z, r, tone in ((50, 38, 3.4, 'light_blue_stained_glass'), (57, 30, 3.0, 'lime_stained_glass'), (29, 44, 2.7, 'orange_stained_glass')):
        ball(k, x, y + r - 0.6, z, r, tone)
        ball(k, x, y + r - 0.6, z, 1.2, 'white_wool')
    for x in range(58, 74):
        k.set(x, y, 46, BRASS)
    k.fill(59, y, 44, 60, y, 45, BRASS).fill(63, y, 44, 63, y, 45, BRASS)
    for px, py, pz in cells((70, y, 42, 77, y, 50), lambda *p: 1.8 < math.hypot(p[0] - 75, p[2] - 46) <= 3.6):
        if px < 78:
            k.set(px, y, pz, BRASS)
    k.note(45, y, 45, 'Top Drawer', 'Everything that has come off something. We think it is waiting to be sewn on again.', facing='north')
    k.set(36, y, 24, LAMP).set(62, y, 24, LAMP).loot(20, y, 40, 'east', kind='barrel')
    for (y0, pull), x, what, low in zip(rows, (24, 72, 26, 70, 28), ('sock', 'tie', 'sleeve', 'scarf', 'stocking'), (1, 8, 19, 30, 41)):
        garment(x, Z1 + pull, low, y0 + 9, what, what != 'stocking')
    # The last step on to the top, with the end of the bear's own scarf.
    k.fill(68, 61, 50, 72, 62, 51, BODY).air(70, 61, 52, 70, 67, 52).ladder(70, 52, 61, 63, 'south', None).air(70, 64, 50, 70, 66, 52)
    # The bear is open at the back. Somebody has taken out a good deal of what was in it.
    k.air(M - 1, TOP + 2, 32, M + 1, TOP + 6, 40).fill(M - 1, TOP + 1, 32, M + 1, TOP + 1, 40, 'white_wool').fill(M - 1, TOP + 2, 37, M + 1, TOP + 2, 40, 'white_wool').fill(M - 1, TOP + 3, 39, M + 1, TOP + 3, 40, 'white_wool')
    for i in range(3):
        k.set(M - 2, TOP + 2 + i * 2, 33, DARK) if not k.empty(M - 2, TOP + 2 + i * 2, 33) else None
    k.fill(M - 3, TOP + 3, 41, M - 3, TOP + 24, 41, 'stripped_birch_log[axis=y]').air(M - 2, TOP + 3, 41, M - 2, TOP + 27, 41).ladder(M - 2, 41, TOP + 3, TOP + 23, 'east', None)
    room = {p for p in bear if k.empty(*p) or k.name(*p) in ('ladder', 'stripped_birch_log')}
    for px, py, pz in sorted(room):
        if py == TOP + 21 and k.empty(px, py, pz) and (px, pz) != (M - 2, 41) or py == TOP + 3 and k.empty(px, py - 1, pz) and k.empty(px, py, pz):
            k.set(px, py, pz, 'white_wool')
    for p in cells((M - 6, TOP + 24, 42, M - 1, TOP + 32, 54), lambda *p: math.hypot(p[0] - (M - 3.4), p[1] - (TOP + 28.6)) < 1.3):
        k.air(*p, *p)
    k.loot(M + 3, TOP + 22, 42, 'west', table='nightlight_high').set(M + 3, TOP + 22, 39, LAMP).set(M + 4, TOP + 4, 42, LAMP) if (M + 3, TOP + 22, 42) in room else None
    k.note(M + 1, TOP + 22, 38, 'Behind the Eye', 'It has seen everybody who came to this house go to sleep.', 'It has seen the coat move. It was looking at the coat when we climbed up here and it is looking at us now.', facing='south')
    bathe(k)
    k.finish(ground=FLOOR)


# the cot and what hangs over it

def felt(k, x, y, z, outline, thick, block, rim=None):
    """Something cut out of felt that hangs flat, its outline in (u, v) round its middle, looking south."""
    us, vs = [p[0] for p in outline], [p[1] for p in outline]
    for u in range(math.floor(min(us)), math.ceil(max(us)) + 1):
        for v in range(math.floor(min(vs)), math.ceil(max(vs)) + 1):
            if inside(outline, u + 1e-4, v + 1e-4):
                edge = not all(inside(outline, u + a + 1e-4, v + b + 1e-4) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                what = block(u, v) if callable(block) else block
                k.fill(round(x + u), round(y + v), z, round(x + u), round(y + v), z + thick - 1, rim if edge and rim else what)
    return k


def cot(c):
    k = seed(Giant(c.build('nightlight_cot', (106, 104, 74), 'the cot with its bars, and over it on five threads the moon, a star, a sheep, a rocket and one that was cut off. Nobody is in it. The cover has been turned back and it is still warm. '
                           'What the sheep throws on the sheet is not the shadow of a sheep')), 'cot')
    floor(k, lambda x, z: max(abs(x - 52.5) / 54, abs(z - 36.5) / 38))
    X0, X1, Z0, Z1, BED = 14, 91, 14, 58, 22
    PAINT, WOODEN = CREAM, 'birch_planks'
    # Four legs on castors, slats, a mattress with a sheet on it.
    for x in (X0 + 1, X1 - 1):
        for z in (Z0 + 1, Z1 - 1):
            k.fill(x - 1, 5, z - 1, x + 1, 62 if x < 40 else 54, z + 1, WOODEN)
            ball(k, x, 3, z, 2.6, 'iron_block')
            ball(k, x, (62 if x < 40 else 54) + 2, z, 2.4, 'red_concrete')
    for x in range(X0, X1 + 1):
        k.fill(x, 11, Z0, x, 13, Z0, WOODEN).fill(x, 11, Z1, x, 13, Z1, WOODEN)
        if x % 5 < 3:
            k.fill(x, 13, Z0, x, 13, Z1, PLANK)
        k.fill(x, 50, Z0, x, 52, Z0, WOODEN).fill(x, 50, Z1, x, 52, Z1, WOODEN)
    for x in range(X0 + 2, X1 - 1):
        for z in range(Z0 + 1, Z1):
            k.fill(x, 14, z, x, BED - 1, z, 'white_wool' if 15 < x < X1 - 3 and Z0 + 2 < z < Z1 - 2 else 'light_blue_wool' if (x + z) % 4 else 'white_wool').set(x, BED, z, 'white_wool')
    for x in range(X0 + 6, X1 - 3, 6):
        for z in (Z0, Z1):
            k.fill(x, 14, z, x, 49, z, PAINT).fill(x, 30, z, x, 31, z, 'red_concrete' if x % 12 else 'light_blue_concrete')
    # The two ends: boards with a heart cut out of one and a moon out of the other.
    heart = lambda u, v: (u * u / 30 + (v - 0.62 * math.sqrt(abs(u) * 5.4)) ** 2 / 34) <= 1
    for z in range(Z0 + 1, Z1):
        for y in range(11, 61):
            u, v = z - 36, y - 42
            arch = 60 - ((z - 36) / 22) ** 2 * 6
            if y <= arch and not heart(u, v):
                rim = heart(u * 0.82, v * 0.82) or y > arch - 2
                k.fill(X0, y, z, X0 + 1, y, z, 'red_concrete' if heart(u * 0.82, v * 0.82) else WOODEN if rim else PAINT)
            if y <= arch - 8 and not (math.hypot(u, y - 38) < 6.5 and math.hypot(u - 3, y - 39) > 5.2):
                k.fill(X1 - 1, y, z, X1, y, z, WOODEN if y > arch - 10 else PAINT)
    # The pillow with the dent of a head in it, and the cover that somebody has turned back.
    for x, y, z in cells((X0 + 2, BED + 1, Z0 + 4, 34, BED + 10, Z1 - 4), lambda x, y, z: (abs((x - 25) / 8.6) ** 2.6 + abs((y - BED - 2) / 6.4) ** 2 + abs((z - 36) / 16.5) ** 2.6) <= 1 and math.dist((x, y * 1.2, z), (25, (BED + 10) * 1.2, 36)) > 6.4):
        k.set(x, y, z, 'white_wool' if (z - 20) % 9 else 'light_gray_wool')
    fold = lambda x, z: 3.0 + 1.6 * math.sin(z * 0.24 + x * 0.05) + 1.2 * math.sin(x * 0.31) + 5.5 * math.exp(-((x - 78) / 7.5) ** 2 - ((z - 34) / 9) ** 2)
    for x in range(58, X1 - 1):
        for z in range(Z0 + 1, Z1):
            h = fold(x, z) * min(1, (x - 55) / 5)
            for y in range(round(h) + 1):
                k.set(x, BED + 1 + y, z, ('blue_wool' if x < 62 else QUILT if ((x // 6) + (z // 6)) % 2 else 'cyan_wool') if y > h - 1.6 or x < 60 else 'white_wool')
    # Under it one can get as far as where the feet were.
    for x in range(57, 86):
        for z in range(31, 38):
            for y in range(BED + 1, BED + 4 + (x > 72) + (x > 75)):
                k.air(x, y, z, x, y, z)
            t = BED + 4 + (x > 72) + (x > 75)
            if x > 58 and k.empty(x, t, z):
                k.set(x, t, z, QUILT)
        for z in (30, 38):
            for y in range(BED + 1, BED + 6):
                if x > 58 and k.empty(x, y, z):
                    k.set(x, y, z, 'cyan_wool')
    k.fill(86, BED + 1, 30, 86, BED + 6, 38, 'cyan_wool')
    # What hangs over it: a post on the head of the cot, an arm, and two sticks crossed.
    HX, HZ, UP = 53, 36, 88
    k.fill(X0 - 3, 40, HZ - 1, X0 - 1, 96, HZ + 1, WOODEN).fill(X0 - 4, 48, HZ - 3, X0 + 3, 53, HZ - 2, 'iron_block').fill(X0 - 4, 48, HZ + 2, X0 + 3, 53, HZ + 3, 'iron_block').fill(X0 - 5, 48, HZ - 3, X0 - 4, 53, HZ + 3, 'iron_block')
    k.fill(X0 - 3, 94, HZ - 1, HX + 1, 96, HZ + 1, WOODEN).set(X0 - 3, 96, HZ - 1, 'air').set(X0 - 3, 96, HZ + 1, 'air').fill(X0 - 3, 96, HZ, X0 - 3, 96, HZ, 'air')
    ball(k, HX, 95, HZ, 3.0, 'red_concrete')
    k.fill(HX, UP + 1, HZ, HX, 93, HZ, 'white_wool')
    for d in range(-21, 22):
        k.fill(HX + d, UP - 1, HZ - 1, HX + d, UP, HZ + 1, WOODEN if abs(d) < 20 else 'red_concrete')
        if abs(d) < 19:
            k.fill(HX - 1, UP - 1, HZ + d, HX + 1, UP, HZ + d, WOODEN if abs(d) < 18 else 'red_concrete')
    # From the arm down to the cross and on down the threads.
    k.fill(HX - 1, UP + 1, HZ, HX - 1, 96, HZ, 'stripped_birch_log[axis=y]').air(HX - 2, UP + 1, HZ, HX - 2, 99, HZ).ladder(HX - 2, HZ, UP + 1, 96, 'west', None)

    def thread(x, z, low, rungs=True):
        k.fill(x, low, z, x, UP - 2, z, 'white_wool')
        if rungs:
            k.air(x + 1, low, z, x + 1, UP + 2, z).ladder(x + 1, z, low, UP, 'east', None)
    star = [(math.sin(TAU * i / 10) * (10.5 if i % 2 == 0 else 4.4), math.cos(TAU * i / 10) * (10.5 if i % 2 == 0 else 4.4)) for i in range(10)]
    felt(k, HX - 20, 68, HZ - 1, star, 3, 'yellow_wool', 'orange_wool')
    k.fill(HX - 20, 78, HZ, HX - 20, UP - 2, HZ, 'white_wool')
    for u in range(-11, 12):
        for v in range(-11, 12):
            if math.hypot(u, v) <= 10.4 and math.hypot(u - 5, v - 2) > 8.6:
                k.fill(HX + u, 66 + v, HZ + 17, HX + u, 66 + v, HZ + 19, 'light_blue_wool' if math.hypot(u, v) > 9.2 or math.hypot(u - 5, v - 2) < 9.6 else 'white_wool')
    k.fill(HX - 3, 76, HZ + 18, HX - 3, 83, HZ + 18, 'white_wool').fill(HX - 3, 83, HZ + 18, HX, 83, HZ + 18, 'white_wool').fill(HX, 83, HZ + 18, HX, UP - 2, HZ + 18, 'white_wool')
    k.fill(HX, 79, HZ - 18, HX, UP - 2, HZ - 18, 'white_wool').set(HX + 1, 79, HZ - 18, 'white_wool').set(HX - 1, 78, HZ - 18, 'white_wool').set(HX, 78, HZ - 18, 'white_wool')
    # The sheep.
    SY = 62

    def wool(x, y, z):
        u, v, w = x - HX, y - SY, z - HZ
        d = math.sqrt((u / 11.5) ** 2 + (v / 8.4) ** 2 + (w / 8.0) ** 2) - 1
        return d - 0.07 * math.sin(u * 1.0) * math.sin(v * 1.1 + 1) * math.cos(w * 1.0)
    k.solid((HX - 14, SY - 11, HZ - 11, HX + 14, SY + 11, HZ + 11), wool, [{'white_wool': 6, 'light_gray_wool': 1}, 'white_wool'], 'air')
    for x, y, z in cells((HX - 22, SY - 8, HZ - 7, HX - 6, SY + 10, HZ + 7), lambda x, y, z: math.sqrt(((x - HX + 13.5) / 5.4) ** 2 + ((y - SY - 1.5) / 5.6) ** 2 + ((z - HZ) / 4.0) ** 2) <= 1 or math.sqrt(((x - HX + 11.5) / 1.6) ** 2 + ((y - SY - 4) / 1.8) ** 2 + ((abs(z - HZ) - 5.4) / 3) ** 2) <= 1):
        k.set(x, y, z, 'white_concrete' if abs(z - HZ) in (3, 4) and (x - HX, y - SY) in ((-16, 3), (-15, 3)) else DARK)
    for dx in (-6, 6):
        for dz in (-4, 4):
            k.fill(HX + dx - 1, SY - 12, HZ + dz - 1, HX + dx + 1, SY - 6, HZ + dz + 1, DARK)
    thread(HX, HZ, SY + 7)
    k.fill(HX, SY - 5, HZ, HX, SY + 8, HZ, 'stripped_birch_log[axis=y]').air(HX + 1, SY - 5, HZ, HX + 1, SY + 9, HZ).ladder(HX + 1, HZ, SY - 5, SY + 9, 'east', None)
    for x in range(HX - 9, HX + 10):
        for z in range(HZ - 6, HZ + 7):
            if wool(x, SY - 6, z) < -0.18 and k.empty(x, SY - 6, z):
                k.set(x, SY - 6, z, 'white_wool')
    k.bed(HX - 5, SY - 5, HZ - 2, 'west', 'white').set(HX + 5, SY - 5, HZ - 3, 'barrel[facing=up]').set(HX + 5, SY - 4, HZ - 3, LAMP).loot(HX - 4, SY - 5, HZ + 3, 'north', kind='barrel')
    k.note(HX + 4, SY - 5, HZ + 3, 'In the Sheep', 'One. Two. Three.', 'You have to stop somewhere. We stopped when it was looking at us.', facing='north')
    # The rocket.
    RX = HX + 20
    hull = [(48, 3.6), (52, 5.4), (62, 6.0), (70, 5.0), (76, 3.0), (80, 0.8)]
    k.solid((RX - 8, 48, HZ - 8, RX + 8, 81, HZ + 8), lambda x, y, z: spun((x - RX, y, z - HZ), hull),
            [lambda x, y, z: 'red_wool' if y >= 71 or y <= 50 else 'light_blue_wool' if y in (57, 58) else 'light_blue_stained_glass' if math.hypot(y - 65, x - RX) < 2.2 and z > HZ else 'light_gray_wool' if math.hypot(y - 65, x - RX) < 3.3 and z > HZ else 'white_wool'], 'air')
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for i in range(6):
            k.fill(RX + a * (4 + i), 46 - i // 2, HZ + b * (4 + i), RX + a * (4 + i), 56 - i * 2, HZ + b * (4 + i), 'red_wool')
    for i, tone in enumerate(('yellow_wool', 'orange_wool', 'red_wool')):
        for x, y, z in cells((RX - 4, 38, HZ - 4, RX + 4, 48, HZ + 4), lambda x, y, z: math.hypot(x - RX, z - HZ) <= (3.4 - i) * (y - 38 - i) / 10 and y < 48):
            k.set(x, y, z, tone)
    thread(RX, HZ, 80)
    k.fill(RX, 52, HZ, RX, 80, HZ, 'stripped_birch_log[axis=y]').air(RX + 1, 52, HZ, RX + 1, 80, HZ).ladder(RX + 1, HZ, 52, 80, 'east', None)
    for y in (51, 61):
        for x, _, z in cells((RX - 6, y, HZ - 6, RX + 6, y, HZ + 6), lambda x, y, z: math.hypot(x - RX, z - HZ) <= lerp(hull, y) - 0.9):
            if k.empty(x, y, z):
                k.set(x, y, z, 'light_gray_wool')
    k.loot(RX - 3, 52, HZ + 1, 'east', table='nightlight_high').set(RX - 2, 52, HZ - 2, LAMP).chair(RX, 62, HZ + 3, 'south').set(RX - 3, 62, HZ - 2, LAMP)
    k.note(RX - 2, 62, HZ + 2, 'Flight Log', 'Day 1. Left the cot. Day 2. Passed the sheep. Day 3. Passed the sheep.', 'Day 9. The fifth thread has been cut. Whatever was on it is down there on the sheet somewhere. It is not on the sheet.', facing='east')
    # What the sheep throws on the sheet.
    wolf = [(0, 2), (0, 14), (6, 16), (8, 22), (12, 16.4), (16, 16), (22, 13), (31, 11.4), (36, 10.4), (37, 8), (33, 7.2), (31.6, 5.6), (30, 7.6), (28.4, 5.4), (26, 7.6), (24, 5.6), (21, 7), (25, 3.6), (27, 5.4), (29, 3.4), (31, 4.6), (32, 2.2), (28, 0.2), (18, 0), (10, -1)]
    for x in range(35, 58):
        for z in range(Z0 + 1, Z1):
            if inside(wolf, z - 17 + 1e-4, (x - 35.6) * 0.98 + 1e-4) and math.hypot(z - 34, x - 48.2) > 1.3:
                k.set(x, BED, z, 'black_wool' if (x * 5 + z * 3) % 7 else 'gray_wool')
    # Up the corner of the cover that hangs out between the bars, over the head of the cot, up the post and along the arm.
    k.fill(75, 1, Z1 + 1, 79, BED + 3, Z1 + 1, 'cyan_wool').fill(75, BED + 3, Z1 - 2, 79, BED + 3, Z1, 'cyan_wool').air(75, BED + 4, Z1 - 3, 79, BED + 8, Z1 + 2)
    for y in range(1, BED + 4):
        for x in range(75, 80):
            if (x // 3 + y // 4) % 2:
                k.set(x, y, Z1 + 1, QUILT)
    k.fill(75, 0, Z1 + 2, 79, 0, Z1 + 6, 'cyan_wool').ladder(77, Z1 + 2, 1, BED + 3, 'south', None)
    top = max(y for y in range(40, 62) if not k.empty(X0 + 1, y, 23))
    k.ladder(X0 + 2, 23, BED + 1, top, 'east', None).air(X0 + 2, top + 1, 23, X0 + 2, top + 3, 23)
    k.ladder(X0 - 1, HZ - 2, 54, 96, 'north', None).air(X0 - 1, 97, HZ - 2, X0 - 1, 99, HZ - 2)
    k.note(X0 + 5, BED + 1, 46, 'Under the Rocket', 'Nobody is in it. The cover has been turned back and it is still warm.', 'There are bars on both sides. We could not work out which side they are for.', facing='east')
    k.loot(83, BED + 1, 34, 'west').set(80, BED + 1, 32, LAMP).set(66, BED + 1, 32, LAMP)
    k.note(70, BED + 1, 36, 'Under the Cover', 'It is quiet in here and one can hear oneself being somewhere else.', facing='north')
    # What rolled out from under it.
    ball(k, 30, 4.6, 66, 4.2, 'red_concrete')
    for x, y, z in cells((25, 1, 61, 35, 9, 71), lambda *p: math.dist(p, (30, 4.6, 66)) <= 4.2 and abs(p[1] - 4.6) < 1.2):
        k.set(x, y, z, 'white_concrete')
    brick_of(k, 40, 1, 64, 7, 'light_blue_concrete', 'E')
    k.loot(60, 1, 34, 'south', kind='barrel').set(58, 1, 34, LAMP)
    bathe(k)
    k.finish(ground=FLOOR)


