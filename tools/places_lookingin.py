"""What stands in Looking In (F2), on the white of an eye. Whatever anybody put down here has been looked at for so long that it looks back: every place has a pupil
somewhere in it and it is turned to whoever comes. copy_f2.py calls draw(c).

The front of every drawing is its south side."""

import math

from places_forms import pixels
from places_giant import TAU, Giant, brick, cells, grain, inside, lerp, outof, rod, rounded, seed, smooth, spun, turned

WHITE, FLESH, SALT, LASH = 'cc:lookingin_sclera', 'cc:lookingin_conjunctiva', 'cc:lookingin_salt_crust', 'cc:lookingin_lash'
DARK, BRASS, LAMP, HANG = 'black_concrete', 'gold_block', 'lantern', 'lantern[hanging=true]'
YARD = {WHITE: 9, FLESH: 1}


def draw(c):
    for place in (eye, lid, blind, duct, above, post, chart, glasses):
        place(c)


# what an eye is made of

def iris(u, v, r, pupil=0.36):
    """What a dot of an iris is: u and v from its middle, r how far it goes. None outside."""
    d, a = math.hypot(u, v) / r, math.atan2(v, u)
    if d > 1:
        return None
    if d < pupil:
        return DARK
    fibre = math.sin(a * 21 + 2.2 * math.sin(a * 5)) + 0.8 * math.sin(a * 34 + d * 7)
    if d > 0.93:
        return 'brown_terracotta' if fibre > -0.7 else 'gray_terracotta'
    if d < pupil + 0.12 + 0.05 * fibre:
        return 'orange_terracotta' if fibre > 0 else 'yellow_terracotta'
    if d > 0.78:
        return 'green_terracotta' if fibre > 0.2 else 'brown_terracotta'
    return 'lime_terracotta' if fibre > 0.9 else 'moss_block' if fibre > 0 else 'green_terracotta'


def lash(k, a, b, bend, r=1.5, n=26, up=(0, 1, 0)):
    """One hair from a to b, bent by so much along up, thick at its root and thin at its tip."""
    for i in range(n * 2 + 1):
        t = i / (n * 2)
        p = [a[j] + (b[j] - a[j]) * t + up[j] * bend * math.sin(math.pi * t * 0.5) ** 2 * t for j in range(3)]
        q = r * (1 - t) ** 0.7 + 0.35
        for x, y, z in cells(tuple(math.floor(v - q) for v in p) + tuple(math.ceil(v + q) for v in p), lambda *c: math.dist(c, p) <= q):
            k.set(x, y, z, LASH)
    return k


def vessels(k, points, r0, r1, block='red_nether_bricks', soft=False):
    """A blood vessel along some marks, wide where it begins."""
    path = smooth(points, 10)
    for i, p in enumerate(path):
        q = r0 + (r1 - r0) * i / max(1, len(path) - 1)
        for x, y, z in cells(tuple(math.floor(v - q) for v in p) + tuple(math.ceil(v + q) for v in p), lambda *c: math.dist(c, p) <= q):
            if not soft or k.empty(x, y, z):
                k.set(x, y, z, block)
    return k


def floor(k, reach, edge=6, block=None):
    return k.lawn(block or YARD, reach, edge=edge)


# the eye at the spyhole

def street(u, v):
    """What it is looking at: the front garden, the path and whoever stands on the step. Right side up here."""
    if math.hypot(u, (v - 6) * 0.9) < 3.4:
        return 'white_terracotta' if v < 6.6 or abs(u) > 2.4 else 'black_wool'
    if 8.6 < v < 10 and abs(u) < 6 or 9 < v < 15 and abs(u) < 3.6:
        return 'black_wool'
    if abs(u) < 5.4 and -16 < v <= 3:
        return 'gray_wool' if abs(u) > 0.7 or v > 0 else 'black_wool'
    if v > 8:
        return 'light_blue_terracotta' if (u // 9 + v // 5) % 3 else 'white_terracotta'
    if v > -6:
        return 'bricks' if abs(u) > 9 and (u // 3) % 5 else 'green_terracotta'
    return 'light_gray_terracotta' if abs(u) < 7 - v * 0.2 else 'moss_block'


def eye(c):
    k = seed(Giant(c.build('lookingin_the_eye', (92, 94, 104), 'the eye at the other side of the spyhole. The front door stands in the white with nothing round it, and behind it somebody as large as a hill has laid their eye to the hole. '
                           'What they see is in the back of it, upside down: a path, a hedge and whoever is standing on the step')), 'eye')
    floor(k, lambda x, z: max(abs(x - 45.5) / 47, abs(z - 52) / 53))
    MX, SY, R, ZD, CZ = 45, 57, 27, 66, 34
    # The door: painted once a year for sixty years.
    X0, X1, TOP = 17, 73, 86
    PAINT, EDGE = 'dark_prismarine', 'prismarine_bricks'

    def panel(x, y):
        return any(a <= x <= b and c0 <= y <= c1 for a, b in ((23, 40), (50, 67)) for c0, c1 in ((7, 22), (37, 47), (64, 79)))
    for x in range(X0, X1 + 1):
        for y in range(1, TOP + 1):
            if math.hypot(x - MX, y - SY) <= 4.4:
                continue
            deep = panel(x, y)
            rim = deep and not (panel(x - 1, y) and panel(x + 1, y) and panel(x, y - 1) and panel(x, y + 1))
            k.fill(x, y, ZD - 5, x, y, ZD - (1 if deep and not rim else 0), EDGE if rim or x in (X0, X1) or y in (1, TOP) else PAINT)
    # The letter box, with the paper still in it, a knocker, a number.
    k.fill(MX - 12, 26, ZD, MX + 12, 33, ZD + 1, BRASS).air(MX - 9, 28, ZD - 5, MX + 9, 31, ZD + 1).fill(MX - 10, 32, ZD + 2, MX + 10, 32, ZD + 2, BRASS)
    k.fill(MX - 9, 27, ZD - 5, MX + 9, 27, ZD + 1, BRASS)
    lit, wide = pixels('2')
    for i, j in lit:
        k.fill(MX - 4 + i * 3, 74 - j * 2 + 2, ZD + 1, MX - 2 + i * 3, 75 - j * 2 + 2, ZD + 1, BRASS)
    for x, y, z in cells((MX - 7, 36, ZD, MX + 7, 51, ZD + 4), lambda x, y, z: abs(math.hypot(x - MX, y - 42) - 5) <= 1.1 and abs(z - ZD - 2) < 1.1 or math.dist((x, y, z), (MX, 48, ZD + 1)) <= 2.6):
        k.set(x, y, z, BRASS)
    # The spyhole. It has a glass at the front and an eye at the back.
    for x, y, z in cells((MX - 7, SY - 7, ZD - 6, MX + 7, SY + 7, ZD + 2), lambda x, y, z: 3.5 < math.hypot(x - MX, y - SY) <= (6.4 if z in (ZD + 1, ZD + 2) else 4.6)):
        k.set(x, y, z, BRASS)
    for x, y, z in cells((MX - 4, SY - 4, ZD, MX + 4, SY + 4, ZD + 3), lambda x, y, z: math.hypot(x - MX, y - SY) <= 3.5 and z == ZD + 1 + (math.hypot(x - MX, y - SY) < 2.2)):
        k.set(x, y, z, 'light_blue_stained_glass')
    # Whoever it is: a cheek, a lid below, a lid above, all pressed to the door.
    def skin(x, y, z):
        return FLESH if grain(x, y, z, 2.6) > -0.55 else 'pink_terracotta'

    def head(x, y, z):
        d = math.sqrt(((x - MX) / 38) ** 2 + ((y - 10) / 26) ** 2 + ((z - CZ - 2) / 26) ** 2) - 1
        return d * 26
    k.solid((4, 1, 5, 87, 44, ZD - 6), lambda *p: head(*p) if p[2] <= ZD - 6 else 1, [skin, skin], FLESH)
    ball = k.solid((MX - R, SY - R, CZ - R, MX + R, SY + R, CZ + R), lambda x, y, z: math.dist((x, y, z), (MX, SY, CZ)) - R, [
        lambda x, y, z: (iris(x - MX, y - SY, 14.5) if z > CZ + 10 else None) or ('red_nether_bricks' if grain(x * 1.7, y * 0.6, z * 1.4, 1.6) > 0.72 and z < CZ + 18 else WHITE),
        lambda x, y, z: street(-(x - MX), -(y - SY)) if z < CZ - 6 else 'red_terracotta' if grain(x, y, z, 2.4) > -0.2 else 'red_nether_bricks'], 'air')
    # The lids lie round it like a sleeve with a slit in it.
    slit = lambda x, y: abs(y - SY) <= 17.5 * math.sqrt(max(0, 1 - ((x - MX) / 27.5) ** 2))

    def lid(x, y, z):
        d = math.dist((x, y, z), (MX, SY, CZ))
        if d <= R or z > ZD - 6 or z < CZ - 10 + abs(y - SY) * 0.2:
            return 1
        if slit(x, y) and z > CZ:
            return 1
        return max(d - R - 4.4, -99)
    k.solid((MX - R - 6, SY - R - 6, CZ - 12, MX + R + 6, SY + R + 6, ZD - 6), lid, [skin], FLESH)
    for i in range(15):
        t = -1 + i / 7
        x = MX + t * 25
        y = SY + 18.5 * math.sqrt(max(0, 1 - t * t)) + 0.5
        z = CZ + math.sqrt(max(0, (R + 2) ** 2 - (x - MX) ** 2 - (y - SY) ** 2))
        lash(k, (x, y, min(z, ZD - 9)), (x + t * 8, y + 13, ZD - 7), 3, 1.3)
        if i % 2 == 0:
            y = SY - 18.5 * math.sqrt(max(0, 1 - t * t)) - 0.5
            lash(k, (x, y, min(z, ZD - 9)), (x + t * 6, y - 8, ZD - 7), -2, 1.0)
    # The nerve it hangs on goes into the ground.
    for i, p in enumerate(smooth([(MX, SY, 9), (MX, SY - 8, 5), (MX, 34, 4), (MX, 14, 4), (MX, 0, 6)], 14)):
        for x, y, z in cells(tuple(math.floor(v - 4) for v in p) + tuple(math.ceil(v + 4) for v in p), lambda *c: math.dist(c, p) <= 3.4):
            if y >= 1:
                k.soft(x, y, z, 'yellow_terracotta' if (y + round(math.atan2(x - p[0], z - p[2] + 0.1) * 2)) % 5 else 'red_nether_bricks')
    # The way in: the evening paper sticks in the letter box, and it bears somebody who is quick.
    for i in range(27):
        y, z = 27 - i, ZD + 1 + i
        for x in range(MX - 8, MX + 9):
            line = i > 6 and i % 2 == 0 and x % 6 and (x * 7 + i * 5) % 11 > 1
            k.fill(x, max(1, y - 2), z, x, y, z, 'white_concrete' if not line else 'gray_concrete')
        if y >= 1:
            k.fill(MX - 1, y, z, MX + 1, y, z, 'smooth_quartz_stairs[facing=north]').air(MX - 1, y + 1, z, MX + 1, y + 4, z)
    for i, j in pixels('LATE')[0]:
        k.set(MX - 7 + i, 25 - j, ZD + 3 + j, 'red_concrete')
    for x, y, z in cells((MX - 13, 14, ZD - 20, MX + 13, 27, ZD - 6), lambda x, y, z: ((x - MX) / 13) ** 2 + ((y - 19) / 8.6) ** 2 + ((z - 56) / 9) ** 2 <= 1):
        k.set(x, y, z, FLESH)
    k.air(MX - 6, 28, 53, MX + 6, 33, ZD - 6)
    lx = MX - 4
    k.ladder(lx, ZD - 6, 28, SY - 1, 'north', PAINT).air(lx, SY, ZD - 6, lx, SY + 2, ZD - 6)
    for x, y, z in cells((MX - 5, SY - 5, ZD - 11, MX + 5, SY + 5, ZD - 5), lambda x, y, z: math.hypot(x - MX, y - SY) <= 4.5):
        k.air(x, y, z, x, y, z)
    k.fill(MX - 5, SY - 4, ZD - 11, MX + 3, SY - 4, ZD - 6, DARK).air(lx, SY - 4, ZD - 6, lx, SY - 4, ZD - 6).ladder(lx, ZD - 6, SY - 5, SY - 3, 'north', PAINT)
    # The lens hangs behind the hole, and light comes through it and falls on the back wall the wrong way up. One can walk on it.
    for x, y, z in cells((MX - 11, SY - 11, 44, MX + 11, SY + 11, 56), lambda x, y, z: abs(math.sqrt(((x - MX) / 10) ** 2 + ((y - SY) / 10) ** 2 + ((z - 50) / 4.6) ** 2) - 0.93) < 0.09):
        k.soft(x, y, z, 'light_blue_stained_glass')
    for z in range(11, ZD - 10):
        h = SY - 4 - round((ZD - 11 - z) * 0.27)
        w = 2 if z > 30 else 2 + (31 - z) // 5
        k.air(MX - w, h + 1, z, MX + w, h + 4, z)
        for x in range(MX - w, MX + w + 1):
            if (x, h, z) in ball and math.dist((x, h, z), (MX, SY, CZ)) < R - 1.4:
                k.set(x, h, z, 'yellow_stained_glass' if abs(x - MX) == w else 'white_stained_glass')
    end = SY - 4 - round((ZD - 11 - 14) * 0.27)
    for x, y, z in ball:
        if y <= 34 and math.dist((x, y, z), (MX, SY, CZ)) < R - 1.2:
            k.set(x, y, z, 'red_terracotta' if (x + z) % 5 else 'red_nether_bricks')
    k.fill(MX + 3, 35, 24, MX + 3, 46, 24, 'red_nether_bricks').ladder(MX + 3, 25, 35, SY - 4 - round((ZD - 11 - 25) * 0.27), 'south', None)
    k.loot(MX, end + 1, 13, 'south', table='lookingin_high').set(MX - 2, end + 1, 14, LAMP).set(MX + 2, end + 1, 14, LAMP)
    k.note(MX - 2, end + 1, 18, 'On the Back Wall', 'It is upside down. A path, a hedge, and somebody on the step in a hat, waiting for the door to be opened.', 'We held up a hand in front of the door and went round to look. The one in the picture held up a hand.', facing='south')
    k.crates(MX - 5, 35, 36, 5, spread=2).set(MX + 5, 35, 38, 'white_concrete').set(MX + 5, 36, 38, 'glass').loot(MX - 7, 35, 30, 'east', kind='barrel').set(MX, 35, 42, LAMP).set(MX + 6, 35, 30, LAMP)
    k.note(MX + 1, 35, 30, 'What Stays', 'One bottle of milk. One parcel. A ball that came over the hedge. It has seen them all and has not blinked them away.', facing='north')
    # Before the door: a mat, two bottles and the mark of where they all stood.
    k.fill(MX - 17, 0, ZD + 2, MX + 17, 0, ZD + 16, 'brown_wool').ring(MX - 17, 0, ZD + 2, MX + 17, 0, ZD + 16, 'black_wool')
    lit, wide = pixels('WHO')
    for i, j in lit:
        k.fill(MX - wide + i * 2, 0, ZD + 4 + j * 2, MX - wide + i * 2 + 1, 0, ZD + 5 + j * 2, 'black_wool')
    for x, z, full in ((80, 74, 1.0), (80, 86, 0.3)):
        k.solid((x - 5, 1, z - 5, x + 5, 19, z + 5), lambda px, py, pz: spun((px - x, py, pz - z), [(1, 4.3), (10, 4.3), (13, 2.6), (17, 2.6), (18, 3.0), (19, 3.0)]), [lambda px, py, pz: 'red_concrete' if py >= 18 and full > 0.5 else 'white_concrete' if py < 1 + 16 * full else 'glass'], 'white_concrete' if full > 0.5 else 'air')
    k.air(79, 2, 88, 81, 4, 92).loot(80, 2, 86, 'south', kind='barrel').set(79, 2, 84, LAMP)
    k.note(66, 1, 74, 'Subject Record', 'Copy F-2. Subject: the eye at the other side of the spyhole, E-2. Owner not identified.', 'There is a door. There is nothing behind the door but whoever is looking out.',
           'We knocked. Something behind it breathed in and stood very still.', facing='south')
    for path in ([(10, 98), (18, 88), (14, 76), (6, 66)], [(18, 88), (28, 96), (34, 103)], [(86, 60), (78, 52), (84, 40), (90, 34)], [(4, 40), (9, 30), (6, 16)]):
        k.path(path, 1.6, {'red_nether_bricks': 2, 'red_concrete': 3})
    k.zone('subject', MX, 1, ZD + 32, MX, 1, ZD + 32)
    k.finish(ground=WHITE)


# the lid

def lid(c):
    k = seed(Giant(c.build('lookingin_lid_room', (108, 62, 104), 'the lid itself, half shut over the doorway: a wall of flesh that comes up out of the ground, bends over as high as a church and ends in a row of lashes. The floor before it is '
                           'the eye that belongs to it. It is open at the moment')), 'lid')
    CX, CZ, A, B = 53.5, 56, 51, 40
    out = lambda x, z: ((x - CX) / A) ** 2 + ((z - CZ) / B) ** 2 * (1 + 0.32 * ((x - CX) / A) ** 2)
    # The floor: white with a few red threads, and in the middle what it sees with.
    for x in range(108):
        for z in range(104):
            d = out(x, z)
            if d <= 1.02:
                k.set(x, 0, z, iris(x - CX, z - CZ, 24, 0.33) or WHITE)
            elif d <= 1.62 + 0.1 * math.sin(x * 0.7) + 0.08 * math.sin(z * 0.9 + x * 0.3):
                k.set(x, 0, z, FLESH)
    for path in ([(6, 58), (14, 54), (22, 57), (28, 53)], [(14, 54), (20, 48), (26, 47)], [(102, 60), (94, 56), (86, 60), (80, 58)], [(94, 56), (88, 50), (82, 50)], [(96, 66), (88, 68), (80, 66)], [(12, 66), (20, 66), (27, 63)]):
        k.path(path, 0.9, 'red_concrete')

    def skin(x, y, z):
        return 'pink_terracotta' if grain(x, y, z, 2.4) < -0.62 else FLESH
    # The lower lid: a round bank with a gap where the corner has dried.
    for x, y, z in cells((0, 1, int(CZ) - 6, 107, 9, 103), lambda x, y, z: z > CZ - 4 and abs(math.sqrt(out(x, z)) - 1.10) * 40 <= math.sqrt(max(0, 34 - (y * 0.92) ** 2)) * 0.9 and y < 7):
        if not 47 <= x <= 60:
            k.set(x, y, z, skin(x, y, z))
    for i in range(13):
        a = math.radians(24 + i * 11)
        if abs(math.cos(a)) > 0.16:
            x, z = CX + math.cos(a) * A * 1.12, CZ + math.sin(a) * B * 1.1
            lash(k, (x, 4, z), (x + math.cos(a) * 9, 3, z + math.sin(a) * 9), 4, 1.2, 14)
    # The upper lid: from the far rim up and over.
    AX, AY, AZ = 53, 45, 42

    def shell(x, y, z, grow=0.0):
        d = math.sqrt(((x - CX) / (AX + grow)) ** 2 + (y / (AY + grow)) ** 2 + ((z - CZ) / (AZ + grow)) ** 2)
        return d

    def upper(x, y, z):
        d = shell(x, y, z)
        if z > CZ - 2:
            return 1
        rise = math.degrees(math.atan2(y / AY, (CZ - z) / AZ))
        edge = 66 - 26 * abs((x - CX) / AX) ** 2.4
        if rise > edge:
            return 1
        thick = 4.6 if rise < edge - 6 else 3.2 + (edge - rise) * 0.24
        return max(d * AY - AY, AY - thick - d * AY)

    def paint(x, y, z):
        rise = math.degrees(math.atan2(y / AY, (CZ - z) / AZ))
        edge = 66 - 26 * abs((x - CX) / AX) ** 2.4
        inner = shell(x, y, z) * AY < AY - 2.4
        if inner:
            return 'red_terracotta' if grain(x, y, z, 1.8) > 0.5 else 'pink_terracotta'
        if rise > edge - 3.4:
            return 'pink_terracotta'
        if abs(rise - edge * 0.62) < 1.6 or abs(rise - edge * 0.36) < 0.9:
            return 'red_terracotta'
        return skin(x, y, z)
    k.solid((0, 1, 10, 107, 50, int(CZ)), upper, [paint, paint, paint], FLESH)
    tips = []
    for i in range(19):
        t = -0.94 + 1.88 * i / 18
        x = CX + t * (AX - 2)
        edge = math.radians(66 - 26 * abs(t) ** 2.4)
        ring = math.sqrt(max(0.02, 1 - t * t * 0.96))
        y, z = math.sin(edge) * (AY - 1.5) * ring, CZ - math.cos(edge) * (AZ - 1.5) * ring
        long = 27 - 13 * abs(t)
        lash(k, (x, y, z), (x + t * 12, y - 6 + 3 * abs(t), z + long), 12, 2.2 if i == 9 else 1.5, 30)
        tips.append((x, y, z, long))
    # Up its back by the folds of the skin, along the edge and out on the longest lash.
    surface = lambda y: math.ceil(CZ - AZ * math.sqrt(max(0, 1 - (y / AY) ** 2)))
    foot = 1
    for top in (17, 28):
        z = surface(top) - 4
        for x in range(50, 58):
            for y in range(1 if foot == 1 else foot - 2, top + 1):
                for q in range(z, surface(min(y + 1, 40)) + 4):
                    if k.empty(x, y, q):
                        k.set(x, y, q, FLESH if x not in (50, 57) else 'red_terracotta')
        k.air(53, foot, z - 1, 53, top + 4, z - 1).ladder(53, z - 1, foot, top, 'north', None).air(50, top + 1, z, 57, top + 4, z + 3)
        foot = top + 1
    # Out on the longest lash.
    for z in range(38, 58):
        ys = [y for y in range(30, 58) if not k.empty(54, y, z)]
        if ys:
            k.air(53, max(ys) + 1, z, 55, max(ys) + 3, z)
            if z < 54:
                k.set(53, max(ys), z, LASH).set(55, max(ys), z, LASH)
    y = max(y for y in range(30, 58) if not k.empty(54, y, 53))
    k.loot(54, y + 1, 53, 'north', table='lookingin_high').set(55, y + 1, 53, LAMP)
    k.note(56, 39, surface(38) + 1, 'On the Lid', 'It is thinner up here. When it is about to come down you can feel it think about it.', facing='south')
    k.note(62, 1, 78, 'Lid Log', 'It comes down on its own. There is no warning and it does not hurry. Everything goes dark and when it goes light again you are standing somewhere else.',
           'Hit it between blinks. Nobody who tried it during one got anywhere. It was never a person. It is the part of the eye that keeps the rest of it wet.', facing='south')
    k.loot(24, 1, 40, 'south').loot(83, 1, 40, 'south', kind='barrel').set(22, 1, 40, LAMP).set(85, 1, 40, LAMP)
    k.zone('floor', 24, 1, 34, 84, 1, 86).lair((54, 1, 60), (54, 1, 26))
    k.finish(ground=FLESH)


# the blind spot

def blind(c):
    k = seed(Giant(c.build('lookingin_ring_hole', (106, 48, 106), 'the ring in the white where the next copy took its subject from. The pupil never looks here because it cannot: this is where the vessels come up out of the back of the eye, and an eye has never '
                           'seen the place where it is fixed on')), 'blind')
    C = 52.5
    floor(k, lambda x, z: math.hypot(x - C, z - C) / 54)
    for x in range(106):
        for z in range(106):
            d, a = math.hypot(x - C, z - C), math.atan2(z - C, x - C)
            if d <= 17 + 1.2 * math.sin(a * 5):
                k.set(x, 0, z, 'white_concrete' if d < 4.6 else DARK if d < 8.6 else 'sandstone' if d < 10 else 'smooth_sandstone' if d < 15.4 else 'yellow_terracotta')
    # A low bank round it, and out of it the vessels: four that bring and four that take away.
    for x, y, z in cells((30, 1, 30, 75, 4, 75), lambda x, y, z: 10.6 + y * 0.7 <= math.hypot(x - C, z - C) <= 16.6 - y * 0.9):
        a = math.degrees(math.atan2(z - C, x - C)) % 360
        if not 78 <= a <= 102:
            k.set(x, y, z, 'smooth_sandstone' if y < 3 else 'sandstone')
    roots = [(35, 24, 46, 'red_concrete', 2.6), (118, 14, 42, 'red_nether_bricks', 3.6), (158, 26, 47, 'red_concrete', 2.6), (205, 32, 48, 'red_nether_bricks', 4.4), (250, 18, 45, 'red_concrete', 2.6), (292, 34, 47, 'red_nether_bricks', 3.6), (332, 16, 46, 'red_concrete', 2.6)]
    k.roots = []
    for deg, high, far, tone, r in roots:
        a = math.radians(deg)
        at = lambda d, y, off=0.0: (C + math.cos(a + off) * d, y, C + math.sin(a + off) * d)
        line = [at(13, 0), at(15, high * 0.55), at(20, high * 0.92, 0.04), at(28, high, 0.1), at(37, high * 0.62, 0.06), at(far, -1, 0.0)]
        vessels(k, line, r, r * 0.7, tone)
        vessels(k, [at(26, high * 0.98, 0.08), at(33, high * 0.7, 0.36), at(40, high * 0.3, 0.5), at(45, -1, 0.56)], r * 0.62, 1.0, tone)
        vessels(k, [at(31, high * 0.9, 0.08), at(37, high * 0.72, -0.16), at(43, high * 0.2, -0.3), at(47, -1, -0.32)], r * 0.5, 0.8, tone)
        k.roots.append(line)
    # Somebody put up a scaffold to look at one of them from above.
    a = math.radians(205)
    sx, sz = round(C + math.cos(a) * 31 - math.sin(a) * 8), round(C + math.sin(a) * 31 + math.cos(a) * 8)
    peak = max(y for y in range(10, 47) for x in range(20, 32) for z in range(34, 46) if not k.empty(x, y, z))
    px, pz = next((x, z) for x in range(20, 34) for z in range(34, 48) if not k.empty(x, peak, z))
    for x in range(sx - 1, sx + 2):
        for z in range(sz - 1, sz + 2):
            k.air(x, 1, z, x, peak + 4, z).fill(x, 1, z, x, peak, z, 'scaffolding[bottom=false,distance=0]')
    n = max(abs(px - sx), abs(pz - sz))
    for q in range(n + 1):
        x, z = round(sx + (px - sx) * q / n), round(sz + (pz - sz) * q / n)
        for dx in (0, 1):
            if q > 1:
                k.set(x + dx, peak, z, 'spruce_planks').air(x + dx, peak + 1, z, x + dx, peak + 3, z)
    k.fill(px - 1, peak, pz - 1, px + 2, peak, pz + 2, 'spruce_planks').loot(px, peak + 1, pz, 'east', table='lookingin_high').set(px, peak + 1, pz + 2, LAMP)
    k.note(px + 2, peak + 1, pz - 1, 'From Above', 'From up here the whole white looks at you, and in the middle of it there is one place that does not.', facing='south')
    # The card they tested themselves with. Close one eye, look at the cross and walk towards it.
    k.fill(34, 1, 91, 35, 16, 91, 'stripped_birch_log[axis=y]').fill(70, 1, 91, 71, 16, 91, 'stripped_birch_log[axis=y]').fill(33, 5, 92, 72, 18, 92, 'white_concrete').ring(33, 5, 92, 72, 18, 92, 'light_gray_concrete')
    k.fill(40, 11, 93, 46, 12, 93, DARK).fill(42, 9, 93, 44, 14, 93, DARK)
    for x, y, _ in cells((56, 7, 92, 68, 17, 92), lambda x, y, z: 2.6 < math.hypot(x - 62, y - 11.5) <= 3.6):
        k.set(x, y, 92, 'light_gray_concrete')
    k.fill(51, 0, 98, 54, 0, 101, 'yellow_concrete')
    k.note(49, 1, 95, 'Thin Point', 'Stand on the yellow. Close one eye and look at the cross. Now walk towards it until the dot is gone.', 'It was gone before we started. Something has taken it off the card.',
           'The ring is the same size as the doorway. The pupil does not rest on this spot. It goes round it.', facing='south')
    k.crates(76, 1, 88, 5, spread=2).loot(80, 1, 84, 'west', kind='barrel').loot(24, 1, 74, 'east').set(60, 1, 96, LAMP)
    k.zone('thin', 48, 1, 48, 57, 3, 57)
    k.finish(ground=WHITE)


# the tear

def duct(c):
    k = seed(Giant(c.build('lookingin_duct', (92, 90, 92), 'the place where the tears drain, and one that has not gone yet. It stands on the rim as high as a church, and whoever goes in by the salt steps gets as far as what it is about')), 'duct')
    C = 45.5
    floor(k, lambda x, z: math.hypot(x - C, z - C) / 47, block={WHITE: 5, SALT: 4})
    drop = [(1, 9.0), (4, 16.0), (10, 22.0), (18, 25.4), (26, 25.8), (34, 23.6), (44, 18.4), (54, 12.6), (64, 7.6), (74, 3.8), (82, 1.4), (86, 0.4)]
    lean = lambda y: 3.4 * (y / 86) ** 2 * math.sin(y * 0.05)
    k.drop, k.lean = drop, lean

    def tear(x, y, z):
        return spun((x - C - lean(y), y, z - C), drop)

    def glass(x, y, z):
        a = math.atan2(z - C, x - C)
        # One long light down its side and a small one under it, as on every tear anybody ever drew.
        if abs(a - 2.2) < 0.17 and 24 < y < 60 or abs(a - 2.2) < 0.2 and 15 < y < 20:
            return 'white_stained_glass'
        return 'blue_stained_glass' if y < 7 else 'light_blue_stained_glass' if grain(x, y, z, 4) > -0.5 else 'glass'
    body = k.solid((16, 1, 16, 76, 88, 76), tear, [glass], 'air')
    # It is wet round it, and the salt has made steps.
    for x in range(92):
        for z in range(92):
            d = math.hypot(x - C, z - C)
            if 22 < d <= 27.5 + math.sin(math.atan2(z - C, x - C) * 6) and k.get(x, 0, z) is not None and not (abs(x - C) < 7 and z > C):
                k.set(x, 0, z, 'water')
            if d <= 22:
                k.set(x, 0, z, SALT)
    for x, y, z in body:
        if y <= 7:
            k.set(x, y, z, SALT if y > 5 or (x + z) % 3 else 'blue_stained_glass') if tear(x, y, z) < -1.2 else None
    for i in range(8):
        k.fill(40 - (7 - i) // 2, 1, 80 - i * 2, 51 + (7 - i) // 2, i + 1, 82 - i * 2, SALT).fill(43, i + 1, 81 - i * 2, 48, i + 1, 82 - i * 2, SALT)
    k.air(43, 8, 60, 48, 12, 74).fill(43, 7, 62, 48, 7, 68, SALT)
    # What it is about: a table laid for two, a lamp, and one plate that nobody has used.
    k.rug(36, 36, 55, 54, 8, 'red', 'white')
    k.fill(41, 8, 43, 50, 8, 47, 'stripped_dark_oak_log[axis=y]').air(42, 8, 44, 49, 8, 46).fill(41, 9, 43, 50, 9, 47, 'white_wool').ring(41, 9, 43, 50, 9, 47, 'white_wool')
    k.fill(37, 8, 43, 39, 10, 47, 'dark_oak_planks').fill(37, 11, 43, 37, 18, 47, 'dark_oak_planks').air(37, 13, 44, 37, 15, 46)
    k.fill(56, 8, 46, 58, 10, 50, 'dark_oak_planks').fill(58, 11, 46, 58, 18, 50, 'dark_oak_planks').air(58, 13, 47, 58, 15, 49)
    for x, used in ((43, True), (48, False)):
        k.fill(x - 1, 10, 44, x + 1, 10, 46, 'smooth_quartz_slab[type=bottom]')
        k.set(x, 10, 45, 'cake[bites=5]' if used else 'smooth_quartz_slab[type=bottom]')
    k.fill(45, 10, 47, 46, 10, 47, 'candle[candles=4,lit=true]').set(45, 10, 43, 'potted_red_tulip')
    k.note(50, 8, 50, 'What It Is About', 'We went in to see. There is a table laid for two. The soup is still warm. One of the chairs has been pushed back.', 'It has been that evening in here for as long as anybody has been able to work out.', facing='south')
    # Up the inside of it to where it began.
    n = 0
    y = 8.0
    ang = -0.9
    steps = {}
    while y < 63:
        r = lerp(drop, y + 1) - 2.0
        ang += 2.3 / max(4, r)
        y += 0.8
        cx = C + lean(y)
        for q in range(-2, 9):
            for w in range(6):
                b = ang + q * 0.4 / max(4, r)
                x, z = round(cx + math.cos(b) * (r - w * 0.6)), round(C + math.sin(b) * (r - w * 0.6))
                h = math.floor(y)
                if (x, h, z) in body and tear(x, h, z) < -0.9 and k.empty(x, h, z) and not any((x, h - d, z) in steps for d in (1, 2, 3)):
                    steps[x, h, z] = n
                    k.set(x, h, z, 'white_stained_glass' if n % 2 else 'light_blue_stained_glass')
        last = h
        n += 1
    for x, y, z in body:
        if y == last and tear(x, y, z) < -0.6 and not any((x, y - d, z) in steps for d in (1, 2, 3)):
            k.set(x, y, z, 'white_stained_glass')
    k.loot(round(C + lean(last)), last + 1, 45, 'south', table='lookingin_high').set(round(C + lean(last)) - 2, last, 45, 'white_stained_glass').set(round(C + lean(last)) - 2, last + 1, 45, LAMP)
    k.loot(30, 8, 44, 'east', kind='barrel').set(30, 8, 47, LAMP).set(60, 8, 40, LAMP)
    # Where it will go when it goes.
    for x, y, z in cells((30, 1, 2, 62, 9, 16), lambda x, y, z: ((x - C) / 13) ** 2 + ((y - 1) / 6.4) ** 2 + ((z - 9) / 6) ** 2 <= 1):
        k.set(x, y, z, FLESH if math.hypot(x - C, y - 4) > 3.2 or z < 7 else 'red_nether_bricks' if math.hypot(x - C, y - 4) > 2.2 else DARK)
    k.note(58, 1, 80, 'Duct Record', 'Everything in it is clear and everything in it is salt. It has not gone yet. When one of them goes it goes over the white ground as one thing and leaves a crust.',
           'Somebody said it looked like it was crying. Nobody wrote down who.', facing='south')
    k.finish(ground=SALT)


# the camp as the sky sees it

def above(c):
    k = seed(Giant(c.build('lookingin_camp_above', (106, 90, 34), 'a camp drawn out the way it looks from straight above, and then stood up on its edge so that one can see it: four tents round a fire, five mats, one shadow with nobody at the end of it, and the pole with '
                           'the lens that was put up to find out who was looking')), 'above')
    F = 8
    floor(k, lambda x, z: max(abs(x - 52.5) / 54, abs(z - 14) / 21))
    reach = lambda x, y: max(abs(x - 52.5) / 50, abs(y - 44) / 43) + 0.04 * math.sin(x * 0.5) + 0.03 * math.sin(y * 0.7 + 1)
    river = lambda x, y: abs(x - 84 - 6 * math.sin(y * 0.07) - y * 0.05) <= 3.2
    # The ground, standing up. Behind it are the props that hold it.
    for x in range(1, 105):
        for y in range(1, 89):
            r = reach(x, y)
            if r > 1 and y > 6:
                continue
            what = 'red_nether_bricks' if river(x, y) else FLESH if grain(x, y, 3, 2.2) > 0.62 else WHITE
            k.fill(x, y, F - 2, x, y, F, what)
    for x in (18, 36, 54, 72, 90):
        k.fill(x, 1, F - 3, x + 1, 74, F - 3, 'stripped_spruce_log[axis=y]')
        for i in range(6):
            k.fill(x, 1 + i * 6, F - 3 - (5 - i), x + 1, 6 + i * 6, F - 3 - (5 - i), 'stripped_spruce_log[axis=y]')
        k.fill(x, 1, 0, x + 1, 2, F - 3, 'spruce_planks')
    for x in range(20, 90):
        for q in (0, 1):
            y = 8 + round(((x - 20) % 18) * 26 / 18) + 28 * q
            k.soft(x, y, F - 3, 'stripped_spruce_wood')

    def tent(x0, y0, x1, y1, tone, trim):
        """A tent whose ridge runs along x. It stands out towards whoever looks, so its upper slope is a roof and its ends are doors."""
        mid = (y0 + y1) / 2
        half = (y1 - y0) / 2
        for x in range(x0, x1 + 1):
            for d in range(0, 12):
                w = half * (1 - d / 11.5)
                lo, hi = round(mid - w), round(mid + w)
                stripe = trim if (x - x0) % 6 < 2 else tone
                for y in range(lo, hi + 1):
                    shell = y in (lo, lo + 1) or y in (hi, hi - 1) or d > 9
                    k.set(x, y, F + 1 + d, stripe if shell else 'air')
        for x in (x0, x1):
            for d in range(0, 9):
                w = half * (1 - d / 11.5)
                for y in range(round(mid - w) + 2, round(mid + w) - 1):
                    k.set(x, y, F + 1 + d, 'air')
        k.fill(x0 + 1, round(mid - half) + 2, F + 1, x1 - 1, round(mid - half) + 2, F + 6, 'white_wool')
        # Pegs and guys.
        for x in (x0 - 3, x1 + 3):
            for y in (y0 - 3, y1 + 3):
                k.fill(x, y, F + 1, x, y, F + 2, 'stripped_spruce_wood')
        return round(mid - half) + 3
    homes = [tent(8, 6, 34, 24, 'orange_wool', 'white_wool'), tent(50, 10, 76, 28, 'yellow_wool', 'white_wool'), tent(10, 48, 36, 66, 'yellow_wool', 'orange_wool'), tent(56, 56, 80, 74, 'orange_wool', 'white_wool')]
    k.homes = homes
    # The fire: five logs laid in a star, stones round it, and the flames come straight at you.
    fx, fy = 44, 40
    for i in range(5):
        a = TAU * i / 5 + 0.3
        for t in range(1, 9):
            k.fill(round(fx + math.cos(a) * t), round(fy + math.sin(a) * t), F + 1, round(fx + math.cos(a) * t), round(fy + math.sin(a) * t), F + 3 - t // 4, 'stripped_dark_oak_wood')
    for i in range(18):
        a = TAU * i / 18
        k.set(round(fx + math.cos(a) * 9.4), round(fy + math.sin(a) * 9.4), F + 1, 'stone')
    for x, y, z in cells((fx - 6, fy - 6, F + 2, fx + 6, fy + 6, F + 13), lambda x, y, z: math.hypot(x - fx, y - fy) <= 5.4 * (1 - (z - F - 2) / 11.5) * (1 + 0.18 * math.sin(math.atan2(y - fy, x - fx) * 5))):
        d = math.hypot(x - fx, y - fy)
        k.set(x, y, z, 'shroomlight' if d < 1.6 else 'yellow_wool' if d < 3 else 'orange_wool')
    # The lens on its pole. It is ours.
    lx, ly = 44, 40
    lx, ly = 90, 46
    k.fill(lx - 1, ly - 1, F + 1, lx + 1, ly + 1, F + 13, 'polished_blackstone')
    for x, y, z in cells((80, 36, F + 13, 100, 56, 33), lambda x, y, z: math.sqrt((x - lx) ** 2 + (y - ly) ** 2 + ((z - F - 16) * 1.35) ** 2) <= 8.6):
        d = math.sqrt((x - lx) ** 2 + (y - ly) ** 2 + ((z - F - 16) * 1.35) ** 2)
        face = iris(x - lx, y - ly, 6.4) if z >= F + 18 else None
        k.set(x, y, z, face or ('polished_blackstone' if z < F + 16 else 'white_concrete') if d > 7.0 else 'air')
    # Five mats, four of them slept on, and the long shadow of somebody at the edge of the picture.
    for i, (x, y) in enumerate(((28, 34), (24, 40), (58, 38), (63, 44), (60, 50))):
        k.fill(x, y, F + 1, x + 9, y + 3, F + 1, ('blue_wool', 'red_wool', 'green_wool', 'gray_wool', 'brown_wool')[i]).fill(x, y, F + 2, x + 1, y + 3, F + 2, 'white_wool')
    sx, sy = 82, 24
    for t in range(0, 34):
        w = 1.4 if t < 9 else 3.4 if t < 22 else 1.2 if t < 24 else 2.6 if t < 30 else 0
        for q in range(-4, 5):
            if abs(q) <= w and not (t < 9 and abs(q) < 0.6):
                x, y = round(sx - 6 + t * 0.52 - q * 0.8), round(sy - 20 + t * 0.92 + q * 0.5)
                if y > 1 and not k.empty(x, y, F):
                    k.set(x, y, F, DARK)
    # Whoever wants to walk about in the picture does it on boards.
    def board(x0, y, x1, deep=3):
        k.fill(x0, y, F + 1, x1, y, F + deep, 'spruce_planks').air(x0, y + 1, F + 1, x1, y + 3, F + deep)

    def rungs(x, y0, y1):
        k.fill(x, y0, F, x, y1, F, WHITE).air(x, y0, F + 1, x, y1 + 3, F + 1).ladder(x, F + 1, y0, y1, 'south', None)
    for x0, y, x1 in ((35, 8, 43), (42, 12, 49), (77, 12, 82), (79, 46, 88), (4, 8, 7), (4, 50, 9), (37, 50, 47), (45, 58, 55), (81, 58, 87)):
        board(x0, y, x1)
    for x, y0, y1 in ((39, 1, 8), (43, 9, 12), (81, 13, 46), (5, 9, 50), (46, 51, 58)):
        rungs(x, y0, y1)
    top = max(y for y in range(70, 90) if not k.empty(85, y, F))
    k.fill(85, 59, F, 85, top, F, WHITE).air(85, 59, F + 1, 85, top + 3, F + 1).ladder(85, F + 1, 59, top, 'south', None)
    for (x0, x1), y, tone, what in zip(((8, 34), (50, 76), (10, 36), (56, 80)), homes, ('orange', 'yellow', 'white', 'red'), range(4)):
        k.bed(x0 + 8, y, F + 2, 'west', tone).set(x0 + 12, y, F + 1, 'barrel[facing=up]').set(x0 + 12, y + 1, F + 1, LAMP).set(x1 - 6, y, F + 1, 'barrel[facing=south]')
        k.loot(x1 - 9, y, F + 1, 'south', kind='chest' if what in (1, 2) else 'barrel').set(x1 - 3, y, F + 1, LAMP)
    k.note(58, homes[1], F + 1, 'Camp Log', 'Day 4. The ground is soft and white and it is wet all the way down. The rivers are red. The sky is watching the north end.',
           'Day 9. We have been looking at the camp from above for some time now. It is a good camp. There are four tents and a pole and the fire has not been lit. Whoever is writing this should not be.', facing='south')
    k.note(34, 1, 22, 'Which Way Up', 'This is the camp. We drew it as it looks from there, and then it would not lie down again.', 'The fire is burning. It burns towards you.', facing='south')
    k.note(84, 59, F + 2, 'Day 10', 'The lens on the pole is ours. We put it up to see who was looking.', facing='west')
    # Inside the lens.
    k.air(lx - 3, ly, F + 11, lx + 1, ly + 4, F + 14).fill(lx - 2, ly + 1, F + 1, lx + 1, ly + 1, F + 12, 'polished_blackstone')
    k.air(lx - 1, ly + 2, F + 10, lx + 1, ly + 4, F + 15)
    for x, y, z in cells((80, 36, F + 13, 100, 56, 33), lambda x, y, z: math.sqrt((x - lx) ** 2 + (y - ly) ** 2 + ((z - F - 16) * 1.35) ** 2) <= 7.0):
        if y == ly - 1:
            k.set(x, y, z, 'polished_blackstone')
        elif y == ly and z > F + 14:
            k.air(x, y, z, x, y, z)
    k.loot(lx + 3, ly, F + 16, 'west', table='lookingin_high').set(lx - 3, ly, F + 17, LAMP)
    k.zone('floor', 30, 1, 22, 76, 1, 28)
    k.finish(ground=WHITE)


# the pots somebody keeps their lenses in

def post(c):
    k = seed(Giant(c.build('lookingin_post', (98, 38, 60), 'the camp MFLUX left in a box for contact lenses. Whoever wore them has gone to bed. The left one is put away with its lid on and has bunks in it. The right one lies in its pot like a bowl '
                           'turned over and looks straight up')), 'post')
    floor(k, lambda x, z: max(abs(x - 48.5) / 50, abs(z - 29.5) / 31))
    LX, RX, Z, R = 26, 71, 28, 18
    # The box: two pots and the plate between them.
    for x in range(LX, RX + 1):
        for z in range(Z - 9, Z + 10):
            k.fill(x, 1, z, x, 4, z, 'white_concrete' if abs(z - Z) < 9 else 'light_gray_concrete')
    for cx, tone in ((LX, 'lime_concrete'), (RX, 'white_concrete')):
        for x, y, z in cells((cx - R - 1, 1, Z - R - 1, cx + R + 1, 11, Z + R + 1), lambda x, y, z: math.hypot(x - cx, z - Z) <= R):
            d = math.hypot(x - cx, z - Z)
            k.set(x, y, z, 'white_concrete' if y <= 2 or d > R - 2 and y < 10 else 'smooth_quartz' if d > R - 1.2 or y == 9 and d > R - 2 else 'air')
            if d > R - 1.0 and 5 <= y <= 9 and round(math.degrees(math.atan2(z - Z, x - cx)) / 6) % 2:
                k.set(x, y, z, 'light_gray_concrete')
    # The left lid is on, green, with its letter.
    for x, y, z in cells((LX - R - 2, 10, Z - R - 2, LX + R + 2, 17, Z + R + 2), lambda x, y, z: math.hypot(x - LX, z - Z) <= R + 1.4 and (y < 16 or math.hypot(x - LX, z - Z) <= R)):
        d = math.hypot(x - LX, z - Z)
        k.set(x, y, z, ('lime_concrete' if round(math.degrees(math.atan2(z - Z, x - LX)) / 5) % 2 or y > 15 else 'green_concrete') if d > R - 1 or y > 14 else 'air')
    for i, j in pixels('L')[0]:
        k.fill(LX - 6 + i * 4, 17, Z - 10 + j * 4, LX - 3 + i * 4, 17, Z - 7 + j * 4, 'white_concrete')
    # The right one leans on the box where it was put down.
    o = (RX + 2, 1 + 17, Z + R + 7)
    into = turned(o, 0, -22)
    for x, y, z in cells((RX - 20, 1, Z + R - 6, RX + 24, 38, 59), lambda *p: math.hypot(into(*p)[0], into(*p)[1]) <= R + 0.4 and -2.6 <= into(*p)[2] <= 3.4):
        u, v, w = into(x, y, z)
        d = math.hypot(u, v)
        if w > 1.6 or d > R - 1.6:
            k.set(x, y, z, 'white_concrete' if w > 1.6 and (math.floor(u / 3.4 + 1.5), math.floor(2.5 - v / 3.4)) in {(i, j) for i, j in pixels('R')[0]} and abs(u) < 5.4 else 'light_blue_concrete')
    # The lens in the right pot: a dome with a coloured ring in it.
    for x, y, z in cells((RX - R, 9, Z - R, RX + R, 34, Z + R), lambda x, y, z: abs(math.sqrt((x - RX) ** 2 + ((y - 9) * 0.86) ** 2 + (z - Z) ** 2) - 17.2) <= 0.62):
        d, a = math.hypot(x - RX, z - Z), math.atan2(z - Z, x - RX)
        fibre = math.sin(a * 17 + d)
        k.set(x, y, z, 'white_stained_glass' if d > 16 else 'gray_stained_glass' if d > 14.6 else ('lime_stained_glass' if fibre > 0.3 else 'green_stained_glass' if fibre > -0.5 else 'brown_stained_glass') if d > 6.4 else 'orange_stained_glass' if d > 5 else 'black_stained_glass')
    # Doors in both pots, and a way through the plate from one to the other.
    k.air(LX - 2, 3, Z + R - 4, LX + 2, 6, Z + R + 1).air(LX + R - 3, 3, Z - 2, RX - R + 3, 6, Z + 2).fill(LX + R - 3, 2, Z - 3, RX - R + 3, 2, Z + 3, 'light_gray_concrete')
    for x in range(LX + R - 1, RX - R + 2):
        k.fill(x, 3, Z - 3, x, 7, Z - 3, 'white_concrete').fill(x, 3, Z + 3, x, 7, Z + 3, 'white_concrete').fill(x, 7, Z - 2, x, 7, Z + 2, 'glass')
    k.fill(LX - 2, 1, Z + R + 1, LX + 2, 1, Z + R + 2, 'smooth_quartz').fill(LX - 2, 2, Z + R - 1, LX + 2, 2, Z + R, 'white_concrete').fill(LX - 2, 2, Z + R + 1, LX + 2, 2, Z + R + 1, 'smooth_quartz_stairs[facing=north]').air(LX - 2, 3, Z + R + 1, LX + 2, 6, Z + R + 3)
    k.fill(LX - 2, 1, Z + R + 2, LX + 2, 1, Z + R + 2, 'smooth_quartz_stairs[facing=north]')
    for i, a in enumerate((150, 185, 220, 255)):
        x, z = round(LX + math.cos(math.radians(a)) * 12), round(Z + math.sin(math.radians(a)) * 12)
        k.bed(x, 3, z, 'east', ('white', 'red', 'light_blue', 'white')[i]).set(x + 1, 3, z - 1 if i > 1 else z + 1, 'barrel[facing=up]')
    k.table(LX + 3, 3, Z - 2, 4, 3, 'birch', ('candle[candles=3,lit=true]', 'flower_pot')).chair(LX + 4, 3, Z - 3, 'north', 'birch_stairs').chair(LX + 5, 3, Z + 1, 'south', 'birch_stairs')
    k.lamps(14, (LX - 6, Z), (LX + 6, Z - 7), (LX + 6, Z + 7))
    k.fill(LX + 4, 3, Z + 12, LX + 8, 3, Z + 12, 'barrel[facing=up]').fill(LX + 5, 4, Z + 12, LX + 7, 4, Z + 12, 'barrel[facing=north]').loot(LX + 3, 3, Z + 12, 'north', kind='barrel').loot(LX + 9, 3, Z + 10, 'west')
    k.set(RX - 5, 3, Z - 12, 'smithing_table').set(RX - 4, 3, Z - 12, 'crafting_table').set(RX - 3, 3, Z - 12, 'grindstone[face=floor,facing=south]').set(RX - 1, 3, Z - 13, 'smoker[facing=south,lit=true]').set(RX, 3, Z - 13, 'barrel[facing=up]').set(RX, 4, Z - 13, LAMP)
    k.rug(RX - 5, Z - 5, RX + 5, Z + 5, 3, 'black', 'orange').set(RX + 11, 3, Z + 4, LAMP).set(RX - 10, 3, Z + 8, LAMP).loot(RX + 12, 3, Z - 3, 'west')
    k.note(RX + 8, 3, Z - 9, 'Field Post, F2', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
           'Do not sit with your back to the north. The sky has a middle and the middle is black. Wear a hat. It helps and nobody knows why.', facing='south')
    # A bottle for the drops, as tall as a mill, with the last one on its way down.
    k.solid((84, 1, 2, 98, 37, 16), lambda x, y, z: spun((x - 91, y, z - 9), [(1, 5.4), (16, 5.4), (18, 3.0), (22, 3.0), (23, 3.8), (28, 3.4), (29, 1.6), (34, 1.0)]), [lambda x, y, z: 'light_blue_concrete' if 5 <= y <= 13 and z > 9 and abs(x - 91) < 4 else 'white_concrete' if y < 18 else 'light_blue_concrete'], 'white_concrete')
    k.zone('post', RX, 3, Z + 8, RX, 3, Z + 8).zone('bed', LX - 10, 3, Z, LX - 10, 3, Z).zone('store', LX + 3, 3, Z + 12, LX + 9, 4, Z + 12).zone('bench', RX - 5, 3, Z - 12, RX - 3, 3, Z - 12)
    k.finish(ground=WHITE)


# the card with the letters

ROWS = (('IT', 4), ('SEES', 3), ('YOUREAD', 2), ('THISAND', 2), ('NOWLOOKBEHINDYOU', 1))


def chart(c):
    k = seed(Giant(c.build('lookingin_chart', (94, 104, 56), 'the card with the letters, lit from behind, with a chair in front of it that is far too close. Every line is smaller than the one over it. Whoever can read the last one has read it too late')), 'chart')
    floor(k, lambda x, z: max(abs(x - 46.5) / 48, abs(z - 27) / 29))
    X0, X1, F, TOP = 12, 81, 16, 98
    # The box it is lit in: a back, a frame, floors for whoever changes the lamps.
    k.fill(X0, 1, F - 7, X1, TOP, F, 'light_gray_concrete').air(X0 + 2, 1, F - 6, X1 - 2, TOP - 2, F - 2)
    k.fill(X0 + 3, 5, F, X1 - 3, TOP - 3, F, 'white_concrete').frame(X0 + 2, 4, F, X1 - 2, TOP - 2, F, 'gray_concrete')
    y = TOP - 8
    tops = []
    for n, (text, size) in enumerate(ROWS):
        lit, wide = pixels(text)
        x0, y0 = round(46.5 - wide * size / 2), y - 5 * size
        for i in range(wide):
            for j in range(5):
                if (i, j) in lit:
                    k.fill(x0 + i * size, y0 + (4 - j) * size, F + 1, x0 + i * size + size - 1, y0 + (4 - j) * size + size - 1, F + (4 if size > 2 else 3 if size == 2 else 1), DARK)
        first = [i for i in range(wide) if (i, 0) in lit]
        tops.append((y0 + 5 * size, x0 + first[0] * size, x0 + (first[-1] + 1) * size - 1))
        y = y0 - (8 if n < 2 else 7)
        if n == 2:
            # For the ones who only get that far.
            k.fill(X0 + 8, y + 3, F + 1, X1 - 8, y + 3, F + 1, 'lime_concrete').fill(X0 + 8, y + 1, F + 1, X1 - 8, y + 1, F + 1, 'red_concrete')
            y -= 3
    # Behind it: a floor at the head of every line, a ladder to the next and a gap one can step out by on to the letters.
    k.air(44, 1, F - 7, 49, 4, F - 7)
    last, side = 0, 0
    for n, (t, xa, xb) in enumerate(reversed(tops)):
        if n == 0:
            continue
        k.fill(X0 + 2, t - 1, F - 6, X1 - 2, t - 1, F - 2, 'spruce_planks')
        x = X0 + 6 if side == 0 else X1 - 6
        k.fill(x, last + 1, F - 7, x, t + 1, F - 7, 'light_gray_concrete').air(x, t - 1, F - 6, x, t - 1, F - 6).ladder(x, F - 6, last + 1, t - 1, 'south', None)
        for q in (xa + 1, xb - 2):
            k.air(q, t, F - 1, q + 1, t + 2, F).fill(q, t - 1, F - 1, q + 1, t - 1, F, 'spruce_planks')
        k.set(46, t, F - 5, 'barrel[facing=up]').set(46, t + 1, F - 5, LAMP).set(X0 + 12, t, F - 4, LAMP).set(X1 - 12, t, F - 4, LAMP)
        last, side = t - 1, 1 - side
    for y in range(12, TOP - 6, 6):
        for x in range(X0 + 8, X1 - 6, 8):
            if k.empty(x, y, F - 1) and not any(t - 1 <= y <= t + 2 for t, _, _ in tops):
                k.set(x, y, F - 1, 'sea_lantern')
    t, xa, xb = tops[0]
    k.loot(xb - 1, t, F + 2, 'south', table='lookingin_high').set(xb - 1, t, F + 3, LAMP)
    t2 = tops[1][0]
    k.loot(60, t2, F - 5, 'south', kind='barrel')
    k.note(52, t2, F - 5, 'For the Lamps', 'Change them from below. When you are up at the first line do not turn round to see how high it is.', facing='south')
    # The chair. What it has on its back is for whoever has read the last line.
    CX, CZ = 46, 42
    k.solid((CX - 10, 1, CZ - 10, CX + 10, 3, CZ + 10), lambda x, y, z: math.hypot(x - CX, z - CZ) - 9.4 + y * 0.6, ['light_gray_concrete'], 'light_gray_concrete')
    k.solid((CX - 3, 3, CZ - 3, CX + 3, 11, CZ + 3), lambda x, y, z: math.hypot(x - CX, z - CZ) - 2.4, ['iron_block'], 'iron_block')
    k.solid((CX - 9, 11, CZ - 9, CX + 9, 15, CZ + 7), lambda x, y, z: brick((x - CX, y - 13, z - CZ + 1), 8.4, 2.2, 7.6, 1.6), ['black_wool'], 'black_wool')
    k.solid((CX - 9, 12, CZ + 4, CX + 9, 37, CZ + 9), lambda x, y, z: brick((x - CX, y - 25, z - CZ - 6), 8.2, 11.6, 1.8, 1.4), ['black_wool'], 'black_wool')
    k.fill(CX - 4, 38, CZ + 5, CX + 4, 42, CZ + 7, 'black_wool').fill(CX - 1, 37, CZ + 6, CX + 1, 38, CZ + 6, 'iron_block')
    for x in range(CX - 7, CX + 8):
        for y in range(18, 34):
            got = iris(x - CX, y - 26, 6.6)
            if got:
                k.set(x, y, CZ + 8, got)
    for s_ in (-1, 1):
        k.fill(CX + s_ * 10, 13, CZ - 6, CX + s_ * 10, 20, CZ - 5, 'iron_block').fill(CX + s_ * 10 - 1, 20, CZ - 8, CX + s_ * 10 + 1, 21, CZ + 5, 'black_wool').fill(CX + s_ * 10, 13, CZ - 6, CX + s_ * 8, 13, CZ - 5, 'iron_block')
    for i in range(14):
        k.fill(CX - 3, max(1, i), CZ - 23 + i, CX + 3, i + 1, CZ - 23 + i, 'light_gray_concrete').fill(CX - 1, i + 1, CZ - 23 + i, CX + 1, i + 1, CZ - 23 + i, 'smooth_quartz_stairs[facing=south]').air(CX - 3, i + 2, CZ - 23 + i, CX + 3, i + 5, CZ - 23 + i)
    k.fill(CX - 3, 15, CZ - 9, CX + 3, 15, CZ - 8, 'black_wool')
    k.loot(CX + 5, 16, CZ + 2, 'north').set(CX - 5, 16, CZ + 2, LAMP)
    k.note(CX, 16, CZ - 5, 'Please Sit', 'Cover one eye and read from the top. Slower. Now the last line.', 'Good. That is everybody.', facing='north')
    # The spoon one covers the other eye with.
    into = turned((78, 1, 36), 0, -18, 10)
    for x, y, z in cells((66, 1, 16, 93, 48, 46), lambda *p: True):
        u, v, w = into(x, y, z)
        if abs(w) <= 1.0 and (math.hypot(u, v - 34) <= 9.2 or abs(u) <= 1.8 and -1 <= v <= 27):
            k.soft(x, y, z, DARK if v < 26 or math.hypot(u, v - 34) > 7.6 else 'black_wool')
    k.loot(20, 1, 40, 'east', kind='barrel').set(20, 1, 43, LAMP)
    k.finish(ground=WHITE)


# the glasses

def glasses(c):
    k = seed(Giant(c.build('lookingin_glasses', (110, 46, 78), 'a pair of glasses somebody took off and laid down, and both eyes that were behind them have stayed where they were. One of the glasses is cracked. The eyes do not look at whoever comes. They look at '
                           'whoever is behind that one')), 'glasses')
    floor(k, lambda x, z: max(abs(x - 54.5) / 56, abs(z - 38) / 40))
    AX, BX, CY, Z, R = 28, 81, 21, 60, 20
    HORN = 'brown_terracotta'
    # The rims, the bridge and the glass.
    for x, y, z in cells((AX - R - 3, 1, Z - 2, BX + R + 3, 44, Z + 2), lambda *p: True):
        a, b = math.hypot(x - AX, (y - CY) * 1.04), math.hypot(x - BX, (y - CY) * 1.04)
        d = min(a, b)
        if R - 2.6 <= d <= R + 0.5:
            k.set(x, y, z, HORN if (x + y) % 7 else 'orange_terracotta')
        elif d < R - 2.6 and z == Z:
            crack = b < a and any(abs((x - BX - 4) * math.sin(t) - (y - CY - 3) * math.cos(t)) < 0.6 and ((x - BX - 4) * math.cos(t) + (y - CY - 3) * math.sin(t)) > 0 for t in (0.4, 1.5, 2.7, 3.6, 5.1))
            k.set(x, y, z, 'white_stained_glass' if crack else 'light_blue_stained_glass' if (x - y) % 13 in (0, 1) else 'glass')
    for i in range(29):
        t = i / 28
        x, y = AX + R - 1 + (BX - AX - 2 * R + 2) * t, CY + 8 + 5 * math.sin(math.pi * t)
        k.fill(round(x), round(y) - 1, Z - 2, round(x), round(y) + 1, Z + 2, HORN)
    # The arms go back a long way and bend down where the ears would be.
    for x, s_ in ((AX - R - 1, -1), (BX + R + 1, 1)):
        k.fill(x - 1, CY + 5, Z - 3, x + 1, CY + 10, Z + 1, BRASS)
        for z in range(14, Z - 2):
            k.fill(x - 1, CY + 7, z, x + 1, CY + 8, z, HORN)
        for i in range(24):
            t = i / 23
            y, z = CY + 8 - (CY + 6) * t ** 1.5, 14 - 9 * math.sin(t * math.pi * 0.5)
            k.fill(x - 1, max(1, round(y) - 1), max(0, round(z) - 1), x + 1, round(y), round(z) + 1, HORN)
    # Both eyes.
    eyes = []
    for x, spot in ((AX + 1, (3.0, 1.5)), (BX - 1, (3.0, 1.5))):
        o = (x, 17, 36)

        def white(px, py, pz, o=o, spot=spot):
            u, v = px - o[0] - spot[0], py - o[1] - spot[1]
            got = iris(u, v, 8.6) if pz > o[2] + 5 else None
            return ('black_stained_glass' if got == DARK else got) if got else 'red_concrete' if grain(px * 1.6, py * 0.5, pz * 1.5, 1.5) > 0.78 else WHITE

        def lining(px, py, pz, o=o, spot=spot):
            u, v = px - o[0] - spot[0], py - o[1] - spot[1]
            return 'air' if pz > o[2] + 5 and math.hypot(u, v) < 3.4 else 'red_terracotta'
        eyes.append((o, k.solid((x - 18, 1, 18, x + 18, 34, 54), lambda *p, o=o: math.dist(p, o) - 16.5, [white, lining], 'air')))
    # The left one is lived in. One goes up the arm, over a board and in from above, and looks out of it.
    (ex, ey, ez), room = eyes[0]
    for x, y, z in room:
        if y in (4, 13) and k.empty(x, y, z):
            k.set(x, y, z, 'birch_planks')
    k.fill(ex, 5, ez, ex, 34, ez, 'stripped_birch_log[axis=y]').air(ex - 1, 5, ez, ex - 1, 37, ez).ladder(ex - 1, ez, 5, 34, 'west', None)
    for x in range(AX - R - 1, ex - 1):
        for z in range(ez - 1, ez + 2):
            if x > AX - R:
                k.air(x, 31, z, x, 37, z) if (x, 31, z) not in room else None
                if (x, 30, z) not in room or math.dist((x, 30, z), (ex, ey, ez)) > 15:
                    k.set(x, 30, z, 'birch_planks')
    for x in range(ex - 6, ex + 1):
        for z in range(ez - 1, ez + 2):
            for y in range(31, 38):
                if (x, z) != (ex, ez) and not (x == ex - 1 and z == ez):
                    k.air(x, y, z, x, y, z)
            if (x, z) != (ex, ez) and (x, z) != (ex - 1, ez):
                k.set(x, 30, z, 'birch_planks')
    # Rungs up the bend of the arm.
    ax = AX - R - 1
    k.fill(ax - 1, 1, 2, ax + 1, 29, 6, HORN).ladder(ax, 7, 1, 29, 'south', None).air(ax, 30, 7, ax, 33, 7)
    for z in range(7, 16):
        for y in range(1, 29):
            if z > 7:
                k.air(ax - 1, y, z, ax + 1, y, z)
        k.fill(ax - 1, 28, z, ax + 1, 29, z, HORN) if z > 7 else None
        k.air(ax - 1, 30, z, ax + 1, 34, z)
    k.fill(ax - 1, 28, 7, ax - 1, 29, 7, HORN).fill(ax + 1, 28, 7, ax + 1, 29, 7, HORN)
    k.rug(ex - 6, ez + 3, ex + 6, ez + 8, 14, 'red', 'white').chair(ex + 3, 14, ez + 7, 'north', 'birch_stairs').set(ex + 6, 14, ez + 4, 'barrel[facing=up]').set(ex + 6, 15, ez + 4, LAMP).bed(ex - 7, 14, ez - 5, 'west', 'white').set(ex + 7, 14, ez - 4, LAMP)
    k.loot(ex + 5, 5, ez + 4, 'west', table='lookingin_high').set(ex + 4, 5, ez - 4, LAMP).crates(ex - 5, 5, ez - 3, 4, spread=1)
    k.note(ex - 5, 14, ez + 7, 'Room With a View', 'From in here one sees what it sees. It is clearer through the glass.', 'It has been looking at the other one the whole time.', facing='north')
    # The right one can be got into where the nerve came out.
    (ex, ey, ez), room = eyes[1]
    for z in range(8, 26):
        for x in range(ex - 4, ex + 5):
            for y in range(1, 9):
                d = math.hypot(x - ex, y - 4)
                if d <= 4.4 and (d > 2.9 or z < 22):
                    k.set(x, y, z, 'yellow_terracotta' if d > 2.9 and (z + round(math.atan2(y - 4, x - ex) * 2)) % 4 else 'red_nether_bricks' if d > 2.9 else 'air')
        k.fill(ex - 2, 2, z, ex + 2, 2, z, 'red_terracotta')
    k.fill(ex - 1, 1, 7, ex + 1, 1, 7, 'red_nether_bricks')
    for x, y, z in room:
        if y <= 5 and k.empty(x, y, z):
            k.set(x, y, z, 'red_terracotta')
    for z in range(20, 33):
        y = min(5, 2 + max(0, z - 20) // 2)
        k.fill(ex - 2, 2, z, ex + 2, y, z, 'red_terracotta').air(ex - 2, y + 1, z, ex + 2, y + 4, z)
    k.loot(ex + 7, 6, ez + 2, 'west').loot(ex - 7, 6, ez + 2, 'east', kind='barrel').set(ex + 5, 6, ez - 6, LAMP).set(ex - 5, 6, ez - 6, LAMP).set(ex, 6, ez + 6, LAMP)
    k.note(ex + 3, 6, ez + 5, 'The Cracked Side', 'It is dark in this one. It has decided not to see something and it is holding on to that.', facing='north')
    k.note(54, 1, 70, 'Left Behind', 'One pair of glasses, reading. We put them on for a joke. Everything was very clear and it was standing right behind us.', facing='south')
    k.crates(60, 1, 66, 4, spread=1).loot(48, 1, 66, 'south', kind='barrel').set(51, 1, 66, LAMP)
    k.finish(ground=WHITE)


