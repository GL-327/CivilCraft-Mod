"""The places of Windowsill, copy A6. It is one pot plant and whatever else stood round it on the sill, all of it at the size of hills. Nothing here was built, it was put down.

  windowsill_seed_shelf    five packets of seed in a tray, with their pictures on. In the largest there is a smaller one with the same words on it and in that there is another
  windowsill_jam_jar       a jar with a label, water in it and a cutting in the water. The roots go round it and out over the top
  windowsill_saucer_floor  the saucer the can comes round to, with a plant mister standing by it that nobody has pumped for a long time
  windowsill_the_plant     the one plant, with seven leaves to climb, a flower and the label in its soil
  windowsill_empty_pot     the pot it got out of, broken, with the soil still in the shape of it
  windowsill_post          the Division's camp in a gardening glove
  windowsill_cress_heads   six eggs in their box. Three have faces, cress for hair and somebody living in them, and one has not made up its mind
  windowsill_snow_globe    a globe that somebody brought home. Nobody at the window ever got to spring and in there nobody has got out of winter
"""

import math

from places_giant import TAU, Giant, brick, cells, grain, inside, lerp, letters, pipe, pixels, rod, rounded, seed, smooth, spun, turned, twine, winding  # noqa: F401

CLAY, PAINT, SOIL, PERLITE = 'cc:pot_clay', 'cc:sill_paint', 'cc:potting_soil', 'cc:perlite'
WHITE, BLACK, PLANK = 'white_concrete', 'black_concrete', 'birch_planks'
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
LEAF = {'moss_block': 5, 'green_wool': 2}
VEIN = 'lime_terracotta'


def draw(c):
    for place in (seed_shelf, jam_jar, saucer_floor, the_plant, empty_pot, post, cress_heads, snow_globe):
        place(c)


def sill(k, reach, edge=6, ring=None):
    """Painted boards with the dirt of years in the cracks between them, and where ring says (x, z, r) the mark of a pot that stood there."""
    k.ground(PAINT, reach, edge)
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            if k.name(x, 0, z) == 'sill_paint':
                if x % 14 == 3:
                    k.set(x, 0, z, SOIL)
                elif ring and abs(math.hypot(x - ring[0], z - ring[1]) - ring[2]) < 0.8:
                    k.set(x, 0, z, 'white_terracotta')
    return k


def bar(k, a, b, r, block, soft=False):
    """A straight round bar."""
    lo = [math.floor(min(a[i], b[i]) - r) for i in range(3)]
    hi = [math.ceil(max(a[i], b[i]) + r) for i in range(3)]
    for p in cells((lo[0], max(0, lo[1]), lo[2], hi[0], hi[1], hi[2]), lambda x, y, z: rod((x, y, z), a, b, r) <= 0):
        (k.soft if soft else k.set)(*p, block(*p) if callable(block) else block)
    return k


def words(text, u, v, size=1):
    """Whether a dot of a line of letters lies at u, v. The line stands on 0 and its middle is at 0."""
    lit, wide = pixels(text)
    return (math.floor(u / size + wide / 2), 4 - math.floor(v / size)) in lit


# the seed shelf

def sunflower(u, v):
    """The picture on the largest packet, and on the one in that, and on the one in that. u and v run from -1 to 1 and from 0 to 1 whatever the size."""
    x, y = u * 13, v * 60
    if y > 44:
        return None
    a, d = math.atan2(y - 29, x), math.hypot(x, y - 29)
    if d < 5.6:
        return 'brown_concrete' if (round(x) + round(y)) % 2 or d > 4.6 else BLACK
    if d < 9.4 + 2.2 * math.cos(a * 13):
        return 'yellow_concrete' if d > 7.4 or math.cos(a * 13) > 0 else 'orange_concrete'
    if abs(x) < 1.1 and y < 24:
        return 'green_concrete'
    for s in (-1, 1):
        if math.hypot((x - s * 6) / 5.4, (y - 11 - abs(x) * 0.35) / 2.6) < 1:
            return 'lime_concrete' if abs(y - 11 - abs(x) * 0.35) > 0.6 else 'green_concrete'
    return 'green_concrete' if y < 4 else 'light_blue_concrete'


def poppy(u, v):
    x, y = u * 10, v * 42
    if y > 32:
        return None
    for ox, oy, r in ((-3.6, 21, 4.6), (3.6, 21, 4.6), (0, 24.6, 4.6), (0, 18, 4.4)):
        d = math.hypot(x - ox, y - oy)
        if math.hypot(x, y - 21) < 2.2:
            return BLACK
        if d < r:
            return 'red_concrete' if d < r - 0.9 or (ox, oy) != (0, 24.6) else 'red_terracotta'
    if abs(x - 1.2 * math.sin(y * 0.3)) < 0.8 and y < 15 or abs(x + 5.5 - (12 - y) * 0.2) < 0.6 and 3 < y < 12:
        return 'green_concrete'
    if math.hypot((x + 5.6) / 1.9, (y - 13) / 2.4) < 1:
        return 'lime_concrete'
    return 'lime_concrete' if y < 3 + 1.3 * math.sin(x * 1.7) else WHITE


def melon(u, v):
    x, y = u * 10, v * 42
    if y > 32:
        return None
    px, py = x * math.cos(0.35) - (y - 23) * math.sin(0.35), x * math.sin(0.35) + (y - 23) * math.cos(0.35)
    d = math.hypot(px, py)
    if py < 0.6 and d < 9.2:
        return 'green_concrete' if d > 8.2 else WHITE if d > 7.2 else BLACK if (round(px) % 4 == 0 and round(py) % 3 == 1) and d < 6.2 else 'red_concrete'
    e = math.hypot(x + 1, (y - 6.5) * 1.15)
    if e < 7.4:
        return 'green_concrete' if (round((x + 1) * 0.9 + 0.6 * math.sin(y)) % 3) else 'lime_concrete'
    return 'yellow_concrete'


def beet(u, v):
    x, y = u * 10, v * 44
    if y > 34:
        return None
    if math.hypot(x / 6.0, (y - 11.5) / 5.6) < 1 or abs(x) < (6 - y) * -0.25 + 1.4 and 1 < y < 7:
        return 'magenta_concrete' if math.hypot((x + 2) / 2, (y - 14) / 1.6) >= 1 else 'pink_concrete'
    for s, h in ((-0.42, 27), (0, 31), (0.42, 27)):
        w = x - (y - 16) * s
        if 16 < y < 21 and abs(w) < 0.8:
            return 'red_concrete'
        if 20 <= y < h and abs(w) < 2.7 * math.sin(math.pi * min(1, (y - 19) / (h - 19))):
            return 'red_concrete' if abs(w) < 0.5 else 'green_concrete'
    return 'lime_concrete' if y > 6 else 'brown_concrete'


def cress(u, v):
    x, y = u * 9, v * 34
    if y > 25:
        return None
    if y < 5:
        return 'brown_concrete'
    lean = x - 0.8 * math.sin(y * 0.4 + round(x / 3))
    if abs((lean + 9) % 3 - 1.5) < 0.6 and y < 15 + 3 * math.sin(round(x / 3) * 2.1):
        return 'lime_concrete'
    top = 15 + 3 * math.sin(round(x / 3) * 2.1)
    return 'green_concrete' if abs(y - top - 1) < 1.4 and abs((lean + 9) % 3 - 1.5) < 1.6 else 'light_blue_concrete'


def packet(k, o, w, h, d, picture, names, ink='red_concrete', yaw=0.0, pitch=0.0, roll=0.0, band=WHITE, rip=2.0, size=1):
    """A packet of seed: w wide, h high and d deep, torn open at the top. names are the lines over the picture. Returns the way into its own frame, across, up and out of its front."""
    into = turned(o, yaw, pitch, roll)

    def paper(x, y, z):
        u, v, q = into(x, y, z)
        top = h - rip * (0.5 + 0.5 * math.sin(u * 1.9) * math.cos(u * 0.7)) - (rip * 0.8 if round(u) % 2 else 0)
        puff = 1.2 * math.cos(math.pi * min(0.5, abs(u) / w)) * math.sin(math.pi * min(1, max(0, v / h))) if d > 6 else 0
        return max(abs(u) - w / 2, -v, v - top, abs(q) - d / 2 - puff + 0.6)

    def skin(x, y, z):
        u, v, q = into(x, y, z)
        if abs(u) > w / 2 - 1.05:
            return WHITE if round(v) % 3 else 'light_gray_concrete'
        if q > 0:
            for i, line in enumerate(names):
                foot = h - 4 - (i + 1) * 6 * size - 1
                if foot <= v < foot + 5 * size and words(line, u, v - foot, size):
                    return ink
            dot = picture(u / (w / 2), v / h) or band
            return 'black_stained_glass' if dot == BLACK and d > 6 else dot
        return 'light_gray_concrete' if round(v) % 4 == 0 and 5 < v < h - 8 and abs(u) < w / 2 - 3 - (round(v) * 7 % 5) else WHITE
    span = math.hypot(w, h, d)
    lo = [math.floor(o[i] - span) for i in range(3)]
    hi = [math.ceil(o[i] + span) for i in range(3)]
    k.solid((max(0, lo[0]), max(0, lo[1]), max(0, lo[2]), min(k.size[0] - 1, hi[0]), min(k.size[1] - 1, hi[1]), min(k.size[2] - 1, hi[2])), paper, [skin], 'air')
    # Its mouth is open: what lies over the last course of the wall is taken off it.
    for p in cells((max(0, lo[0]), max(0, lo[1]), max(0, lo[2]), min(k.size[0] - 1, hi[0]), min(k.size[1] - 1, hi[1]), min(k.size[2] - 1, hi[2])), lambda x, y, z: h - rip * 1.9 - 1 < into(x, y, z)[1] <= h + 1):
        u, v, q = into(*p)
        if abs(u) < w / 2 - 1.05 and abs(q) < d / 2 - 1.55 + (1.2 * math.cos(math.pi * min(0.5, abs(u) / w)) * math.sin(math.pi * min(1, v / h)) if d > 6 else 0) and not k.empty(*p):
            k.set(*p, 'air')
    # Shreds that hang on nothing fall off.
    rim = cells((max(0, lo[0]), max(0, lo[1]), max(0, lo[2]), min(k.size[0] - 1, hi[0]), min(k.size[1] - 1, hi[1]), min(k.size[2] - 1, hi[2])),
                lambda x, y, z: abs(into(x, y, z)[0]) < w / 2 + 1 and abs(into(x, y, z)[2]) < d / 2 + 2 and h - rip * 1.9 - 3 < into(x, y, z)[1] <= h + 1 and not k.empty(x, y, z))
    held = [p for p in rim if into(*p)[1] < h - rip * 1.9 - 1.5]
    seen = set(held)
    while held:
        x, y, z = held.pop()
        for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
            if q in rim and q not in seen:
                seen.add(q)
                held.append(q)
    for p in rim - seen:
        k.set(*p, 'air')
    return into


def seed_shelf(c):
    k = Giant(c.build('windowsill_seed_shelf', (108, 68, 64), 'the seeds on the sill in their tray, every packet with its picture on and the same words, sow in spring. Nobody at the window ever reached spring. In the largest is a smaller one with the same picture and that is not empty either'))
    seed(k, 'packets')
    # the tray
    k.fill(1, 0, 6, 106, 0, 38, PLANK)
    for x in range(1, 107):
        for y in range(1, 11):
            back, front = 'birch_planks' if y % 5 else 'stripped_birch_log[axis=x]', 'stripped_birch_log[axis=x]' if y in (1, 10) else PLANK
            k.set(x, y, 6, back)
            k.set(x, y + 10, 6, back)
            k.set(x, y, 38, front)
            if 3 <= y <= 7 and words('SEED SHELF', x - 29, y - 3):
                k.set(x, y, 39, 'green_concrete')
    k.fill(1, 1, 6, 1, 14, 38, 'stripped_birch_log[axis=y]').fill(106, 1, 6, 106, 14, 38, 'stripped_birch_log[axis=y]')

    # the packets
    BX, BZ, PX, MX = 38, 19, 13, 62
    packet(k, (BX, 0, BZ), 27, 62, 17, sunflower, ('SOW IN', 'SPRING'), 'green_concrete', rip=3)
    packet(k, (PX, 0, 20), 21, 42, 10, poppy, ('POPPY',), 'red_concrete')
    packet(k, (MX, 0, 20), 21, 43, 10, melon, ('MELON',), 'green_concrete')
    into = packet(k, (97, 3.6, 20), 17, 43, 10, beet, ('BEET',), 'magenta_concrete', roll=-21.5)
    for p in cells((74, 1, 13, 106, 48, 27), lambda x, y, z: abs(into(x, y, z)[0]) < 7.6 and abs(into(x, y, z)[2]) < 4 and 0.8 < into(x, y, z)[1] < 16 + 1.5 * math.sin(x * 1.3) and grain(x, y, z, 3) > 0.0):
        k.set(*p, 'brown_terracotta' if grain(*p, 3) < 0.7 else 'packed_mud')

    # somebody tore the corner off the largest and looked. There is a smaller one in it
    def tear(x, y):
        return min(x - 34 - 1.4 * math.sin(y * 0.9) - max(0, y - 22) * 1.1, 38 + 1.2 * math.sin(x * 1.7) - y)
    for x in range(BX - 12, BX + 13):
        for y in range(1, 42):
            for z in range(BZ + 7, BZ + 12):
                if tear(x, y) > 0:
                    k.set(x, y, z, 'air')
                elif tear(x, y) > -1.3 and not k.empty(x, y, z):
                    k.set(x, y, z, 'white_wool')
    SX, SZ = 42, 17
    packet(k, (SX, 0, SZ), 17, 37, 10, sunflower, ('SOW',), 'green_concrete', rip=1)
    # The way up in the space beside it, in four flights, and on to a seat at the very top.
    for x0, z0, way, y in ((26, 22, 'north', 1), (32, 14, 'south', 10), (26, 22, 'north', 19), (32, 14, 'south', 28)):
        k.flight(x0, y, z0, way, 9, 3, 'birch_stairs', PLANK)
    for y, z0, z1 in ((9, 12, 13), (18, 23, 26), (27, 12, 13), (36, 23, 26)):
        k.fill(26, y, z0, 32, y, z1, PLANK)
        k.set(29, y + 1, z0 if z0 == 12 else z1, 'birch_fence').set(29, y + 2, z0 if z0 == 12 else z1, LAMP)
    k.fill(33, 36, 22, 34, 36, 24, PLANK).set(33, 37, 24, 'birch_fence').set(34, 37, 24, 'birch_fence')
    k.fill(26, 59, 13, 35, 59, 26, 'white_wool').fill(26, 59, 13, 35, 59, 13, 'light_gray_concrete').fill(35, 59, 13, 35, 59, 26, 'light_gray_concrete')
    for p in cells((26, 58, 13, 35, 58, 26), lambda x, y, z: x in (26, 35) and z % 6 == 1):
        k.soft(*p, 'birch_planks')
    for z in range(13, 27):
        if z % 2:
            k.set(35, 60, z, 'birch_fence')
    k.ladder(26, 25, 37, 59, 'east', PLANK).air(26, 60, 25, 26, 61, 25)
    k.chair(29, 60, 17, 'south', 'birch_stairs').set(28, 60, 17, 'barrel[facing=up]').set(28, 61, 17, LAMP)
    k.loot(32, 60, 15, 'south', kind='barrel')

    # In the smaller one it goes down again, and there stands one more.
    k.ladder(SX - 7, SZ, 1, 36, 'east', WHITE).air(SX - 7, 37, SZ, SX - 7, 39, SZ)
    TX = SX + 2
    packet(k, (TX, 0, SZ), 7, 12, 5.4, sunflower, (), rip=1)
    k.fill(TX - 3, 1, SZ, TX - 3, 11, SZ, WHITE).ladder(TX - 4, SZ, 1, 11, 'west', WHITE).ladder(TX - 2, SZ, 1, 11, 'east', WHITE).air(TX - 4, 12, SZ, TX + 2, 14, SZ)
    k.fill(TX - 2, 0, SZ - 1, TX + 2, 0, SZ + 1, SOIL).set(TX + 2, 1, SZ - 1, 'flowering_azalea').set(TX + 2, 1, SZ + 1, 'fern').set(TX + 1, 1, SZ + 1, 'short_grass')
    for q in ((SX - 5, 1.6, SZ - 3), (SX - 1, 1.8, SZ + 3), (SX + 6, 1.8, SZ - 3), (SX + 6, 1.6, SZ + 3)):
        k.lump((round(q[0]) - 4, 1, round(q[2]) - 3, round(q[0]) + 4, 4, round(q[2]) + 3), lambda x, y, z: math.hypot((x - q[0]) / 2.9, (y - q[1]) / 1.5, (z - q[2]) / 1.5) - 1, lambda x, y, z: WHITE if z % 2 else 'black_wool', soft=True)
    k.lamps(20, (SX + 1, SZ + 2)).lamps(30, (SX + 5, SZ - 2))

    # the poppies: four rooms over one another, and somebody counts in the third
    def storeys(x0, levels, wall, ladder_z):
        for y in levels:
            for x in range(x0 - 9, x0 + 10):
                for z in range(15, 26):
                    if k.empty(x, y, z) and any(not k.empty(x, y, q) for q in range(z - 1, 11, -1)) and any(not k.empty(x, y, q) for q in range(z + 1, 30)):
                        k.set(x, y, z, PLANK)
        at = x0 + wall * 9
        k.ladder(at, ladder_z, 1, max(levels), 'east' if wall < 0 else 'west', WHITE).air(at, max(levels) + 1, ladder_z, at, max(levels) + 2, ladder_z)
    storeys(PX, (0, 9, 18, 27), -1, 20)
    k.fill(23, 18, 22, 25, 18, 24, PLANK).air(23, 19, 22, 25, 21, 24)
    k.air(PX + 5, 1, 23, PX + 7, 3, 28)
    for i in range(16):
        q = (PX - 5 + (i * 5) % 12, 1.4 + (i % 3) * 0.4, 17.5 + (i * 3) % 4)
        k.lump((round(q[0]) - 2, 1, round(q[2]) - 2, round(q[0]) + 2, 4, round(q[2]) + 2), lambda x, y, z: math.dist((x, y, z), q) - 1.7, 'black_wool' if i % 3 else 'gray_wool', soft=True)
    k.air(PX - 9, 1, 19, PX - 7, 4, 21).ladder(PX - 9, 20, 1, 27, 'east', WHITE)
    k.shelves(PX - 4, 10, 16, 'south', 6, 3).set(PX + 5, 10, 17, 'composter').set(PX + 6, 10, 17, 'barrel[facing=up]').set(PX + 6, 11, 17, LAMP).set(PX + 5, 10, 22, 'crafting_table').set(PX - 4, 10, 23, 'barrel[facing=up]')
    k.table(PX - 1, 19, 18, 6, 4, 'birch', ())
    for i in range(20):
        if i != 13:
            k.set(PX - 1 + i % 5 + (i % 5 > 2), 20, 18 + i // 5, 'black_carpet')
    k.chair(PX + 1, 19, 22, 'north', 'birch_stairs').set(PX + 7, 19, 17, 'barrel[facing=up]').set(PX + 7, 20, 17, LAMP)
    k.bed(PX - 3, 28, 17, 'north', 'red').bed(PX, 28, 17, 'north', 'white').set(PX - 1, 28, 16, 'barrel[facing=up]').set(PX - 1, 29, 16, LAMP).rug(PX - 2, 20, PX + 4, 23, 28, 'red', 'black').set(PX + 6, 28, 18, 'flower_pot').set(PX + 6, 28, 23, 'potted_poppy')

    # the melons: their seeds make good beds
    storeys(MX, (0, 12, 24), 1, 20)
    k.air(MX + 2, 1, 23, MX + 4, 3, 28)
    for y, spots in ((1, ((-6, 18), (-6, 22), (-1, 18), (4, 18))), (13, ((-6, 18), (0, 18), (-6, 22))), (25, ((-5, 18), (1, 18)))):
        for x, z in spots:
            k.lump((MX + x - 3, y, z - 2, MX + x + 3, y + 1, z + 2), lambda a, b, c: math.hypot((a - MX - x) / 2.8, (b - y + 0.2) / 1.2, (c - z) / 1.6) - 1, 'black_wool', soft=True)
        k.set(MX + spots[0][0], y + 1, spots[0][1], 'red_carpet').set(MX + spots[1][0], y + 1, spots[1][1], 'red_carpet')
    k.set(MX + 7, 13, 17, 'barrel[facing=up]').set(MX + 7, 14, 17, LAMP).set(MX + 6, 13, 17, 'smoker[facing=south]').table(MX + 1, 13, 22, 3, 2, 'birch', ('melon', '', 'candle[candles=2,lit=true]')).set(MX + 5, 25, 17, 'barrel[facing=up]').set(MX + 5, 26, 17, LAMP).chair(MX - 1, 25, 22, 'south', 'birch_stairs').chair(MX + 1, 25, 22, 'south', 'birch_stairs')

    # the beet has gone over against its neighbour and is still half full
    k.air(91, 2, 17, 97, 5, 28).fill(91, 1, 17, 97, 1, 26, PLANK).bed(92, 2, 18, 'north', 'magenta').set(94, 2, 17, 'barrel[facing=up]').set(94, 3, 17, LAMP).set(96, 2, 18, 'composter')

    # the tray is broken in front of them, and one more packet lies there with what was in it
    k.air(56, 1, 38, 64, 10, 39).fill(56, 1, 38, 64, 1, 38, 'birch_slab').set(55, 9, 38, 'air').set(65, 10, 38, 'air').set(65, 9, 38, 'air')
    OX, OZ = 98, 53
    packet(k, (OX, 5.4, OZ), 19, 34, 9.6, cress, ('CRESS',), 'green_concrete', yaw=-90, roll=-90, rip=3)
    for i, (x, z, r) in enumerate(((66, 50, 1.9), (67, 56, 2.1), (61, 53, 2.0), (57, 47, 1.7), (56, 57, 1.9), (51, 52, 1.6), (47, 58, 1.8), (43, 49, 1.7), (37, 54, 1.6), (72, 49, 2.0), (73, 57, 2.1), (79, 48, 2.0), (83, 58, 2.1), (90, 48, 2.0), (91, 58, 2.0))):
        a = grain(x, 1, z) * 3
        k.lump((x - 4, 1, z - 4, x + 4, 5, z + 4), lambda p, y, q: math.hypot(((p - x) * math.cos(a) + (q - z) * math.sin(a)) / (r * 1.7), (y - r * 0.75) / r, ((q - z) * math.cos(a) - (p - x) * math.sin(a)) / r) - 1, 'brown_terracotta' if i % 3 else 'packed_mud', soft=True)
    k.set(94, 1, 53, 'barrel[facing=up]').set(94, 2, 53, LAMP).set(94, 1, 51, 'cartography_table').set(94, 1, 55, 'barrel[facing=west]').bed(88, 1, 53, 'east', 'lime').lamps(8, (76, 53), (85, 53))

    # what is written there and what is kept
    k.loot(TX + 2, 1, SZ, 'west')
    k.note(33, 1, 25, 'Seed Shelf', 'Packet of twenty. Sow indoors in spring. Keep moist. Do not overwater. Thin to the strongest.',
           'We opened one to check. It held a smaller packet with the same words on it. We did not open that one.', facing='east')
    k.note(PX - 3, 19, 22, 'The count', 'Twenty to a packet. I have counted nineteen of them eleven times.',
           'The one that is not here is in the smallest packet. It went in there because it had read that it was spring.', facing='north')
    sill(k, lambda x, z: max(abs(x - 53.5) / 55.5, abs(z - 32) / 33.0))
    for x, z in ((6, 44), (30, 58), (52, 44), (104, 61)):
        k.lamp(x, 1, z, 4, 'birch_fence', foot='terracotta')
    k.finish(ground=PAINT)


# leaves

def leaf(k, foot, way, long_, wide, rise=0.35, fall=0.55, sag=0.22, skin=None, shape=None, cut=None, thick=1):
    """One leaf from its foot outwards, way in degrees. It rises, bends over and hangs at its tip, and its two halves hang a little from the rib. shape(t) is its half width, 0 to 1, along its length,
    cut(u, v) says where it has holes. Returns where a place t along the rib lies."""
    a = math.radians(way)
    dx, dz = math.cos(a), math.sin(a)
    shape = shape or (lambda t: math.sin(math.pi * min(1, t ** 0.8)) ** 0.8)

    def rib(t):
        return foot[0] + dx * long_ * t, foot[1] + long_ * (rise * t - fall * t * t), foot[2] + dz * long_ * t
    blade = {}
    n = int(long_ * 2.6)
    for i in range(n + 1):
        t = i / n
        x, y, z = rib(t)
        half = wide * shape(t)
        m = int(half * 2.6)
        for j in range(-m, m + 1):
            v = j / 2.6
            u = t * long_
            vein = (u - abs(v) * 0.8) % 5 < 0.9 and abs(v) < half - 1.2
            at = (round(x - dz * v), round(y - sag * v * v / max(1, wide)), round(z + dx * v))
            blade[at] = (skin(u, v) if skin else None) or ('lime_wool' if abs(v) < 0.7 else VEIN if vein else LEAF)
    for (x, y, z), what in blade.items():
        if cut and cut((x - foot[0]) * dx + (z - foot[2]) * dz, (z - foot[2]) * dx - (x - foot[0]) * dz):
            continue
        for q in range(thick):
            k.set(x, y - q, z, what)
    return rib


# the jam jar

def jam_jar(c):
    k = Giant(c.build('windowsill_jam_jar', (100, 92, 100), 'a jam jar on a saucer with a cutting rooting in it. The roots are doing well. They have gone round the jar one and a half times and in over the top again, so they are the way up, and what is worth having lies on the bottom under a thimble that has held its breath'))
    seed(k, 'jam')
    X, Z, R = 45, 46, 19
    ROOT = {'stripped_birch_wood': 6, 'white_terracotta': 1}

    # the saucer it was put on when the first one was too small
    for x in range(100):
        for z in range(100):
            d, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
            chip = abs((a - 0.72 + math.pi) % TAU - math.pi) * d < 5.5 + 1.3 * math.sin(d * 1.9)
            if d <= 34.4:
                top = 1 if d < 27 else round(1 + (d - 27) * 0.62)
                if chip and d > 26:
                    top = 1 if d < 31.5 else 0
                k.fill(x, 0, z, x, top, z, CLAY)
                k.set(x, top, z, 'white_terracotta' if abs(d - 23) < 0.7 or abs(d - 25.5) < 0.5 or d > 33.3 else 'terracotta' if grain(x, 0, z, 5) > 0.4 else CLAY)
    # the jar: a foot of thick glass, straight sides, shoulders, a thread for the lid and a lip
    side = [(2, 17.5), (4, R), (44, R), (48, 17.6), (51, 15.8), (52, 16.8), (53, 15.8), (55, 16.8), (56, 15.8), (58, 17.0)]
    DEEP = 40
    for y in range(2, 59):
        r = lerp(side, y)
        for x in range(X - 21, X + 22):
            for z in range(Z - 21, Z + 22):
                d, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
                if d > r + 0.3:
                    continue
                wall = d > r - 0.8 or y < 4 or y in (52, 55, 58) and d > 14 or y < 58 and d > lerp(side, y + 1) + 0.3
                if wall:
                    shine = abs((a - 2.6 + math.pi) % TAU - math.pi) < 0.12 or abs((a + 0.6 + math.pi) % TAU - math.pi) < 0.07
                    k.set(x, y, z, 'white_stained_glass' if shine or y in (52, 55, 58) else 'light_blue_stained_glass' if y < 4 else 'glass')
                else:
                    k.set(x, y, z, 'water' if y <= DEEP else 'air')
    # The label. Red checks round the rim of it, three letters and a number by hand.
    for y in range(10, 37):
        for i in range(-90, 91):
            a = math.pi / 2 - i / 90 * 0.98
            u, v = i / 90 * 0.98 * (R + 1), y - 23
            if abs(u) > 19 or math.hypot(max(0, abs(u) - 16), max(0, abs(v) - 10)) > 3:
                continue
            x, z = round(X + (R + 0.75) * math.cos(a)), round(Z + (R + 0.75) * math.sin(a))
            edge = abs(v) > 10.5 or abs(u) > 16.5
            berry = min(((u - s * 9) / (3.2 - max(0, -7 - v) * 0.5)) ** 2 + ((v + 7) / 3.4) ** 2 for s in (-1, 1))
            i, j = math.floor((u + 15) / 2), 4 - (y - 23) // 2
            ink = 0 <= j < 5 and 0 <= i < 15 and ('...#..##..#...#', '...#.#..#.##.##', '...#.####.#.#.#', '#..#.#..#.#...#', '.##..#..#.#...#')[j][i] == '#'
            what = ('red_concrete' if (round(u) // 2 + y // 2) % 2 else WHITE) if edge else 'red_concrete' if ink else 'gray_concrete' if words('4', u, y - 14) else \
                'green_concrete' if berry < 1 and v > -5.4 else 'red_concrete' if berry < 1 else 'smooth_quartz'
            k.set(x, y, z, what)

    # the cutting. It stands in the neck and it has done everything it was asked to
    stem = smooth([(X + 1, 19, Z + 1), (X, 30, Z), (X + 3, 44, Z - 1), (X + 8, 56, Z - 3), (X + 10, 66, Z - 4), (X + 8, 76, Z - 5), (X + 4, 83, Z - 5)], 14)
    for i, q in enumerate(stem):
        r = 2.1 - 1.0 * i / len(stem)
        k.lump((round(q[0]) - 3, round(q[1]) - 3, round(q[2]) - 3, round(q[0]) + 3, round(q[1]) + 3, round(q[2]) + 3), lambda x, y, z: math.dist((x, y, z), q) - r, 'lime_terracotta')
    hang = [((X + 9, 62, Z - 4), 20, 27, 8.5, 0.35, 0.75), ((X + 10, 67, Z - 4), 250, 25, 8, 0.45, 0.6), ((X + 9, 72, Z - 5), 135, 26, 8.5, 0.4, 0.6), ((X + 7, 78, Z - 5), 320, 20, 7, 0.5, 0.6), ((X + 4, 83, Z - 5), 200, 17, 6, 0.6, 0.5)]
    ribs = [leaf(k, *each[:4], rise=each[4], fall=each[5]) for each in hang]

    # its roots: a beard of them in the water
    for i in range(13):
        a = TAU * i / 13 + 0.3
        r1, low = 7 + (i * 5) % 8, 5 + (i * 7) % 13
        run = [(X + 1, 21 + i % 3, Z + 1), (X + r1 * 0.55 * math.cos(a), 20 - i % 4, Z + r1 * 0.55 * math.sin(a)), (X + r1 * math.cos(a + 0.3), (20 + low) / 2, Z + r1 * math.sin(a + 0.3)), (X + min(15, r1 + 2) * math.cos(a + 0.9), low, Z + min(15, r1 + 2) * math.sin(a + 0.9))]
        for q in smooth(run, 16):
            k.lump((round(q[0]) - 1, round(q[1]) - 1, round(q[2]) - 1, round(q[0]) + 1, round(q[1]) + 1, round(q[2]) + 1), lambda x, y, z: math.dist((x, y, z), q) - (0.95 if i % 3 == 0 else 0.6), ROOT)

    # and the one that has gone round the jar. One and a half times, and then in over the lip
    A0, A1, TURN = 1.15, 1.15 + 1.5 * TAU, 1
    for i in range(0, int((A1 - A0) * 60) + 1):
        a = A0 + i / 60
        h = 2 + (a - A0) / (A1 - A0) * 56
        inner = max(lerp(side, max(4, min(58, h))) + 0.9, 17.4 if h > 46 else 0)
        half = int(h * 2)
        for j in range(9):
            r = inner + j / 2.4
            x, z = round(X + r * math.cos(a)), round(Z + r * math.sin(a))
            y = half // 2
            k.set(x, y, z, 'stripped_birch_wood')
            k.set(x, y + 1, z, 'birch_slab[type=bottom]' if half % 2 else 'air')
            if j in (2, 3, 4, 5, 6):
                k.set(x, y - 1, z, 'stripped_birch_wood')
            for up in (2, 3):
                if k.name(x, y + up, z) in ('stripped_birch_wood', 'birch_slab', 'white_terracotta') or k.empty(x, y + up, z):
                    k.set(x, y + up, z, 'air')
        r = inner + 4.2
        x, z = round(X + r * math.cos(a)), round(Z + r * math.sin(a))
        k.set(x, half // 2 + 1, z, 'white_terracotta').set(x, half // 2, z, 'stripped_birch_wood')

    # over the lip, on to a stick that lies across the mouth of the jar and up the cane the cutting is tied to
    END = A1 % TAU
    ex, ez = math.cos(END), math.sin(END)
    for x in range(X - 20, X + 21):
        for z in range(Z - 20, Z + 21):
            along, off = (x - X) * ex + (z - Z) * ez, (z - Z) * ex - (x - X) * ez
            if abs(off) <= 3.2 and -17.5 <= along <= 21.5:
                k.set(x, 58, z, 'birch_planks' if along < 17.5 else 'stripped_birch_wood').air(x, 59, z, x, 62, z)
    CX, CZ = X + 4, Z - 1
    k.fill(CX, 4, CZ, CX, 87, CZ, 'bamboo_block[axis=y]').set(CX, 88, CZ, 'bamboo_mosaic')
    k.air(CX - 1, 59, CZ, CX - 1, 85, CZ).ladder(CX - 1, CZ, 59, 83, 'west', None).set(CX - 1, 58, CZ, 'birch_planks')
    for y in (66, 76):
        q = min(stem, key=lambda q: abs(q[1] - y))
        k.line((CX, y, CZ), (round(q[0]), y, round(q[2])), 'white_wool')
    k.fill(CX - 1, 83, CZ - 4, CX + 2, 83, CZ + 1, 'birch_planks').set(CX - 1, 83, CZ, 'ladder[facing=west]').fill(CX, 83, CZ, CX, 87, CZ, 'bamboo_block[axis=y]').air(CX - 1, 84, CZ, CX - 1, 86, CZ)
    k.fill(CX - 2, 83, CZ - 1, CX - 2, 83, CZ + 1, 'birch_planks').fill(CX - 1, 83, CZ + 1, CX + 2, 83, CZ + 1, 'birch_planks')

    # down again: a root along the inside of the glass, all the way to the bottom
    k.fill(X - 5, 4, Z - 13, X - 5, 58, Z - 13, 'stripped_birch_log[axis=y]')
    for y in range(4, 59):
        k.set(X - 5, y, Z - 12, 'ladder[facing=south%s]' % (',waterlogged=true' if y <= DEEP else ''))
    k.air(X - 5, 59, Z - 12, X - 5, 61, Z - 12)

    # the bottom: gravel out of the garden, a marble and the thimble
    for i, (dx, dz, r, what) in enumerate(((-9, 6, 3.2, 'stone'), (-12, -2, 2.6, 'andesite'), (-6, 12, 2.4, 'diorite'), (0, -11, 3.0, 'stone'), (9, -8, 2.6, 'granite'), (13, 1, 2.8, 'andesite'), (-3, 3, 2.0, 'diorite'), (4, -4, 2.2, 'stone'), (-13, 7, 1.9, 'granite'))):
        k.lump((X + dx - 4, 4, Z + dz - 4, X + dx + 4, 8, Z + dz + 4), lambda x, y, z: math.hypot((x - X - dx) / r, (y - 4) / (r * 0.75), (z - Z - dz) / (r * 0.85)) - 1, what)
    k.lump((X - 6, 4, Z - 12, X + 14, 14, Z + 6), lambda x, y, z: math.dist((x, y, z), (X + 9, 7.4, Z - 1)) - 3.6, lambda x, y, z: 'blue_stained_glass' if abs((x - X - 9) + 1.6 * math.sin((y - 7) * 0.9)) < 1.1 else 'light_blue_stained_glass')
    TX, TZ = X + 1, Z + 9
    cup = [(6, 6.5), (8, 6.3), (14, 5.4), (16, 4.4), (17, 2.6)]
    for y in range(4, 18):
        r = lerp(cup, max(6, y))
        for x in range(TX - 7, TX + 8):
            for z in range(TZ - 7, TZ + 8):
                d, a = math.hypot(x - TX, z - TZ), math.atan2(z - TZ, x - TX)
                if d > r:
                    continue
                if y < 6:
                    k.set(x, y, z, 'stone' if min(math.dist((x, z), (TX + 5 * math.cos(b), TZ + 5 * math.sin(b))) for b in (0.4, 2.5, 4.6)) < 1.6 else 'water')
                elif d > r - 1.05 or y == 17 or d > lerp(cup, y + 1):
                    k.set(x, y, z, 'light_gray_concrete' if (round(a * r / 1.5) + y) % 2 and 7 < y < 16 else 'iron_block')
                else:
                    k.set(x, y, z, 'polished_diorite' if y == 7 and x > TX else 'water' if y < 8 else 'air')
    k.loot(TX + 3, 8, TZ, 'west').set(TX + 3, 8, TZ + 2, LAMP)
    k.note(TX + 3, 8, TZ - 2, 'Under the thimble', 'It has held its breath down here since somebody dropped it. So did I, until I came up inside.',
           'The roots have felt round it from every side. They are polite about it. They have not come in.', facing='west')
    # A snail has come as far as this.
    sx, sz = X + 22.6 * math.cos(-0.36), Z + 22.6 * math.sin(-0.36)
    k.lump((round(sx) - 6, 12, round(sz) - 6, round(sx) + 6, 24, round(sz) + 6), lambda x, y, z: math.hypot((y - 18) / 4.6, ((x - sx) * math.sin(-0.36) - (z - sz) * math.cos(-0.36)) / 4.2, ((x - sx) * math.cos(-0.36) + (z - sz) * math.sin(-0.36)) / 2.6) - 1,
           lambda x, y, z: 'brown_terracotta' if (math.atan2(y - 18, (x - sx) * math.sin(-0.36) - (z - sz) * math.cos(-0.36)) / TAU * 3 + math.hypot(y - 18, (x - sx) * math.sin(-0.36) - (z - sz) * math.cos(-0.36))) % 3 < 1.1 else 'white_terracotta')
    bar(k, (sx - 1.6, 12, sz + 0.6), (sx - 1.6, 25, sz + 0.6), 1.2, 'light_gray_terracotta', soft=True)
    for dz in (-1.4, 1.4):
        bar(k, (sx - 1, 25, sz + dz), (sx - 0.5, 28, sz + dz * 1.5), 0.6, 'light_gray_terracotta', soft=True)

    # the lid. It lies on a pebble, so there is a way in on one side
    LX, LZ = 82, 82
    into = turned((LX, 3.4, LZ), 0, 8, 8)
    lid = []
    for p in cells((LX - 18, 0, LZ - 18, 99, 16, 99), lambda x, y, z: math.hypot(into(x, y, z)[0], into(x, y, z)[2]) <= 16.5 and -0.6 <= into(x, y, z)[1] <= 7.6):
        u, v, w = into(*p)
        if v > 6.4 or math.hypot(u, w) > 15.2:
            a, b = math.floor(u / 3 + 100) % 2, math.floor((w if v > 6.4 else v) / 3 + 100) % 2
            k.set(*p, 'light_gray_concrete' if v < 0.6 else 'red_concrete' if a and b else 'pink_concrete' if a or b else WHITE)
        else:
            k.set(*p, 'air')
            lid.append(p)
    k.disc(LX, 0, LZ, 16.4, 'terracotta')
    k.lump((LX - 14, 1, LZ - 18, LX - 4, 7, LZ - 8), lambda x, y, z: math.dist((x, y, z), (LX - 9, 2.4, LZ - 13)) - 3.0, 'andesite')
    k.bed(LX + 6, 1, LZ - 6, 'east', 'red').bed(LX + 6, 1, LZ - 3, 'east', 'pink').set(LX + 8, 1, LZ - 5, 'barrel[facing=up]').set(LX + 8, 2, LZ - 5, LAMP)
    k.set(LX - 2, 1, LZ + 6, 'smoker[facing=north]').set(LX - 1, 1, LZ + 6, 'water_cauldron[level=3]').set(LX, 1, LZ + 6, 'crafting_table').set(LX - 3, 1, LZ + 6, 'barrel[facing=up]').table(LX - 4, 1, LZ - 2, 3, 2, 'birch', ('cake', 'red_candle[candles=3,lit=true]', '')).chair(LX - 5, 1, LZ - 2, 'east', 'birch_stairs').chair(LX - 1, 1, LZ - 1, 'west', 'birch_stairs')
    k.loot(LX + 4, 1, LZ + 5, 'north', kind='barrel')
    k.lamps(7, (LX - 5, LZ - 6), (LX + 1, LZ), (LX - 6, LZ + 3))

    k.note(X + 27, 2, Z + 14, 'Jar Four', 'Rooting in water. Day three. A thread of root.', 'Day nine. The roots are well past the jar. I have put it on a bigger saucer. There is no bigger jar.', facing='east')
    # Light in the water, so that one sees from outside how far they have got.
    for y in range(6, DEEP + 1, 6):
        for x in range(X - 14, X + 15, 7):
            for z in range(Z - 14, Z + 15, 7):
                if k.name(x, y, z) == 'water':
                    k.set(x, y, z, 'light[level=13,waterlogged=true]')
    sill(k, lambda x, z: max(math.hypot(x - 47, z - 48) / 52, 0) if x + z < 128 else math.hypot(x - 78, z - 78) / 24)
    k.finish(ground=PAINT)


# the plant

def heart(t):
    """The outline of a leaf that is broad where its stalk is."""
    return 0.66 + 0.34 * math.sin(math.pi * min(1, t / 0.62)) if t < 0.31 else math.cos(math.pi / 2 * ((t - 0.31) / 0.69)) ** 0.75


def slits(wide):
    """It is torn between its veins from the edge inwards, as such leaves are, and has a notch where the stalk comes in."""
    return lambda u, v: abs(v) > wide * 0.42 and (u - abs(v) * 0.5) % 7 < 2.5 and u > 4 or 2.6 < abs(v) < 4.4 and 3.0 < (u - 0.5) % 7 < 4.8 and u > 7 or u < 4 and 1.6 < abs(v) < 1.6 + (4 - u) * 0.9


def painted(a, y, x, z, lip=29):
    """The outside of the one pot: a wave by hand between two lines, a dab of blue in every bend and limescale where it has stood in the wet."""
    if y > lip:
        return 'terracotta'
    wave = 17 + 3.4 * math.sin(a * 9)
    if abs(y - wave) < 1.0 or abs(y - 24.5) < 0.6 or abs(y - 9.5) < 0.6:
        return WHITE
    if abs(y - wave - 4.5) < 1.1 and math.sin(a * 9) < -0.75 or abs(y - wave + 4.5) < 1.1 and math.sin(a * 9) > 0.75:
        return 'light_blue_terracotta'
    return 'white_terracotta' if grain(x, y, z, 5) > 0.68 and y < 15 else CLAY


def the_plant(c):
    k = Giant(c.build('windowsill_the_plant', (108, 114, 108), 'the one plant everything here was made from, kept the way the person left it. A pot with a hall of potsherds under the soil and an office dug beside the root, a label as high as a house, a bindweed that winds up the stem and is the stair, seven leaves and a flower'))
    seed(k, 'plant')
    C, PX, PZ, EARTH = 54, 58, 50, 33
    pot_ = [(1, 23.5), (4, 24), (29, 29), (30, 31.4), (36, 32.2), (37, 31.6)]

    # the saucer
    for x in range(108):
        for z in range(108):
            d, a = math.hypot(x - C, z - C), math.atan2(z - C, x - C)
            if d <= 45:
                chip = min(abs((a - b + math.pi) % TAU - math.pi) for b in (1.75, -0.7, 3.6)) * d < 4.6 + 1.2 * math.sin(d * 2.1)
                top = 1 if d < 38 else round(1 + (d - 38) * 0.62)
                if chip and d > 37:
                    top = 1 if d < 42 else 0
                k.fill(x, 0, z, x, top, z, CLAY)
                k.set(x, top, z, 'white_terracotta' if abs(d - 33 - math.sin(a * 5)) < 0.7 or abs(d - 36) < 0.5 or d > 43.8 else 'terracotta' if grain(x, 0, z, 6) > 0.45 else CLAY)

    # the pot with its three feet, the soil and the hall under it
    def crust(x, y, z):
        return painted(math.atan2(z - C, x - C), y, x, z)
    feet = (1.57, 3.67, -0.52)
    for y in range(1, 38):
        r = lerp(pot_, y)
        for x in range(C - 33, C + 34):
            for z in range(C - 33, C + 34):
                d = math.hypot(x - C, z - C)
                if d > r:
                    continue
                if d > r - 2.2:
                    k.set(x, y, z, crust(x, y, z) if d > r - 1.1 else CLAY)
                elif y > EARTH:
                    k.set(x, y, z, 'air')
                elif y < 8:
                    k.set(x, y, z, 'air')
                else:
                    k.set(x, y, z, SOIL if y > 10 or grain(x, y, z, 3) > 0 else 'coarse_dirt')
    for a in feet:
        for i in range(17, 30):
            for w in range(-3, 4):
                x, z = round(C + i * math.cos(a) - w * math.sin(a)), round(C + i * math.sin(a) + w * math.cos(a))
                k.air(x, 1, z, x, 5 if abs(w) < 3 else 4, z)

    # the stem. It leans to the light, and a bindweed goes round it all the way up and is the stair
    line = smooth([(PX, 1, PZ), (PX, 20, PZ), (PX, 34, PZ), (PX - 1, 46, PZ), (PX + 1, 58, PZ - 1), (PX + 6, 70, PZ - 1), (PX + 11, 81, PZ), (PX + 14, 91, PZ + 1), (PX + 15, 101, PZ + 1)], 14)
    xs, zs = [(q[1], q[0]) for q in line], [(q[1], q[2]) for q in line]

    def axis(y):
        return lerp(xs, y), lerp(zs, y)
    PER, FOOT = 9.0, 0.7
    for y in range(1, 36):
        k.disc(PX, y, PZ, 6.9 if y < EARTH + 1 else 5.5, 'air')
    heights = [46, 53, 60, 67, 74, 81, 88]

    def turn(h):
        return FOOT + (h - 1) / PER * TAU
    long_ = [34, 35, 33, 32, 29, 26, 21]
    wide = [16, 17, 16, 15, 13.5, 11.5, 9.5]
    ribs = []
    for h, a, b in zip(heights, long_, wide):
        cx, cz = axis(h)
        way = turn(h) + 0.12
        foot = (cx + 5.0 * math.cos(way), h, cz + 5.0 * math.sin(way))
        ribs.append((leaf(k, foot, math.degrees(way), a, b, rise=0.22, fall=0.5, sag=0.2, shape=heart, cut=slits(b)), way))
    for y in range(1, 100):
        cx, cz = axis(y)
        r = lerp([(1, 3.4), (30, 3.0), (60, 2.4), (99, 1.7)], y)
        for x in range(round(cx) - 5, round(cx) + 6):
            for z in range(round(cz) - 5, round(cz) + 6):
                if math.hypot(x - cx, z - cz) <= r:
                    k.set(x, y, z, 'stripped_birch_wood' if y < EARTH else 'lime_terracotta' if grain(x, y, z, 2) < 0.75 else 'green_terracotta')
    # The flower at the end of it, in two rings of petals round a floor one can stand on.
    fx, fz = axis(99)
    for y in range(92, 100):
        k.disc(round(fx), y, round(fz), lerp([(92, 2), (97, 5), (99, 7.6)], y), 'lime_terracotta')
    for ring_, count, size_, broad, up in ((0, 8, 13, 5.2, 0.95), (1, 7, 8, 4.0, 1.75)):
        for i in range(count):
            b = TAU * (i + 0.5 * ring_) / count + 0.2
            r = 6.2 - ring_ * 0.8
            leaf(k, (fx + r * math.cos(b), 99, fz + r * math.sin(b)), math.degrees(b), size_, broad, rise=up, fall=up * 0.33, sag=-0.25, thick=1,
                 skin=lambda u, v: WHITE if u < size_ * 0.3 else 'magenta_concrete' if u > size_ * 0.86 or abs(v) < 0.6 else 'pink_concrete')
    k.disc(round(fx), 99, round(fz), 6.6, 'lime_concrete').disc(round(fx), 99, round(fz), 4.4, 'yellow_concrete')

    # two rooms dug beside the root
    dug = []
    for h, deep, r in ((14, 14, 6.6), (25, 13, 6.2)):
        way = turn(h) + 0.25
        ox, oz = PX + deep * math.cos(way), PZ + deep * math.sin(way)
        dug.append((round(ox), h, round(oz), way))
        k.hollow((round(ox) - 8, h, round(oz) - 8, round(ox) + 8, h + 7, round(oz) + 8), lambda x, y, z: math.hypot((x - ox) / r, (y - h) / 6.2, (z - oz) / r) - 1)
        for i in range(4, round(deep)):
            for w in (-1, 0, 1):
                x, z = round(PX + i * math.cos(way) - w * math.sin(way)), round(PZ + i * math.sin(way) + w * math.cos(way))
                k.air(x, h, z, x, h + 2, z)
        for x in range(round(ox) - 7, round(ox) + 8):
            for z in range(round(oz) - 7, round(oz) + 8):
                if k.empty(x, h, z) and math.hypot(x - PX, z - PZ) > 6.4:
                    k.set(x, h - 1, z, 'spruce_planks')

    turn_of = twine(k, axis, 2.2, 6.0, 1, 99.5, PER, FOOT, 'birch_slab', None)
    for y in range(EARTH + 3, 97):
        cx, cz = axis(y)
        for q in range(4):
            a = turn_of(y + q / 4 + 0.6)
            x, z = round(cx + 6.6 * math.cos(a)), round(cz + 6.6 * math.sin(a))
            k.soft(x, math.floor(y + q / 4 + 0.6), z, 'green_wool')
            if y % 7 == 3 and q == 0:
                k.soft(x, y + 1, z, 'white_wool').soft(x, y + 2, z, 'pink_wool')

    # what the label says
    into = turned((42, 34, 67), 6, -4, 4)
    for p in cells((26, 30, 60, 60, 68, 74), lambda x, y, z: abs(into(x, y, z)[2]) <= 1.0 and abs(into(x, y, z)[0]) <= 12.6 and -3 <= into(x, y, z)[1] <= 31.5):
        u, v, w = into(*p)
        if abs(u) > 11.6 and v > 30.6:
            continue
        ink = any(words(line, u, v - at) for line, at in (('WATER', 23), ('WEEKLY', 16), ('DO NOT', 9), ('MOVE', 2))) and w > -0.4
        k.set(*p, 'green_concrete' if ink or v > 29.6 else WHITE)
    for y in range(EARTH + 1, 66):
        q = min(((x, z) for x in range(40, 45) for z in range(60, 72) if not k.empty(x, y, z)), key=lambda q: (abs(q[0] - 42), q[1]), default=None)
        if q and k.empty(q[0], y, q[1] - 1):
            k.set(q[0], y, q[1] - 1, 'ladder[facing=north]')

    # on the soil: crumbs of perlite, moss and a leaf that has come down
    for x, z, r in ((36, 40, 2.6), (74, 66, 2.4), (44, 32, 2.0), (60, 74, 2.2), (77, 44, 2.7), (30, 54, 2.0), (50, 76, 1.8), (68, 32, 2.2), (80, 58, 1.8), (34, 48, 1.6)):
        k.lump((x - 4, EARTH, z - 4, x + 4, EARTH + 5, z + 4), lambda a, y, b: math.hypot((a - x) / r, (y - EARTH) / (r * 0.8), (b - z) / r) + 0.25 * grain(a, y, b) - 1.1, PERLITE, soft=False)
    for x in range(26, 84):
        for z in range(26, 84):
            if k.name(x, EARTH, z) == 'potting_soil' and k.empty(x, EARTH + 1, z) and grain(x, 0, z, 6) > 0.62:
                k.set(x, EARTH, z, 'moss_block')
                if grain(x, 1, z) > 0.8:
                    k.set(x, EARTH + 1, z, 'fern' if (x + z) % 3 else 'short_grass')
    leaf(k, (64, EARTH + 1, 70), 200, 21, 7, rise=0.85, fall=0.85, sag=0.35, shape=heart, skin=lambda u, v: 'brown_terracotta' if abs(v) < 0.7 or (u - abs(v)) % 5 < 0.9 else 'brown_wool' if (round(u) + round(v)) % 4 else 'orange_terracotta')
    for x, z, y in ((25, 60, 34), (24, 59, 35), (24, 57, 36)):
        k.fill(x, 34, z, x + 1, y, z + 1, PERLITE)

    # who lives on the leaves
    def on(i, t, v=0.0):
        rib, way = ribs[i]
        x, y, z = rib(t)
        return round(x - v * math.sin(way)), round(y - 0.2 * v * v / wide[i]) + 1, round(z + v * math.cos(way))

    def patch(x, y, z, r):
        """A flat place on a leaf to put something on."""
        for q in cells((x - r - 1, 0, z - r - 1, x + r + 1, 1, z + r + 1), lambda a, b, c: b == 0 and math.hypot(a - x, c - z) <= r):
            k.air(q[0], y, q[2], q[0], y + 2, q[2])
            k.set(q[0], y - 1, q[2], LEAF)
    for i, t, v, r in ((0, 0.36, 6, 2.5), (0, 0.6, -5, 3.1), (0, 0.74, 3, 1.9), (3, 0.3, 7, 2.2), (5, 0.45, 3, 2.7), (5, 0.7, -2, 1.7), (2, 0.72, 2, 2.4)):
        x, y, z = on(i, t, v)
        k.solid((x - 4, y - 2, z - 4, x + 4, y + 6, z + 4), lambda a, b, c: math.hypot((a - x) / r, (b - y - r * 0.6) / (r * 0.86), (c - z) / r) - 1, ['light_blue_stained_glass'], 'water')
    # A ladybird. It has let its room.
    x, y, z = on(1, 0.52)
    way = ribs[1][1]
    patch(x, y, z, 6)

    def beetle(a, b, c):
        return (a - x) * math.cos(way) + (c - z) * math.sin(way), b - y, (c - z) * math.cos(way) - (a - x) * math.sin(way)

    def wing(a, b, c):
        u, v, w = beetle(a, b, c)
        return BLACK if abs(w) < 0.6 or u > 5.2 or min(math.dist((u, w), q) for q in ((2.6, 3.4), (2.6, -3.4), (-2.4, 3.8), (-2.4, -3.8), (0, 1.8), (0, -1.8))) < 1.25 and v > 1 else 'red_concrete'
    k.solid((x - 9, y, z - 9, x + 9, y + 7, z + 9), lambda a, b, c: max(-beetle(a, b, c)[1] - 0.4, math.hypot(beetle(a, b, c)[0] / 7.2, beetle(a, b, c)[1] / 6.2, beetle(a, b, c)[2] / 6.4) - 1), [wing], 'air')
    k.lump((x - 12, y, z - 12, x + 12, y + 5, z + 12), lambda a, b, c: math.dist(beetle(a, b, c), (7.6, 1.8, 0)) - 2.6, lambda a, b, c: WHITE if abs(abs(beetle(a, b, c)[2]) - 1.9) < 0.6 and beetle(a, b, c)[1] > 2.4 else BLACK, soft=True)
    for a in range(5, 13):
        step = min(y - 1 + max(0, a - 7), round(ribs[1][0](0.52 - a / long_[1])[1]))
        for w in (-1, 0, 1):
            q = (round(x - a * math.cos(way) - w * math.sin(way)), round(z - a * math.sin(way) + w * math.cos(way)))
            k.air(q[0], step + 1, q[1], q[0], step + 3, q[1]).set(q[0], step, q[1], LEAF)
    k.bed(x + 1, y, z - 2, 'east', 'red').set(x + 1, y, z + 2, 'barrel[facing=up]').set(x + 1, y + 1, z + 2, LAMP).set(x + 2, y, z + 2, 'crafting_table')
    # Somebody had lunch on the third.
    x, y, z = on(2, 0.4)
    patch(x, y, z, 4)
    k.table(x - 1, y, z, 3, 2, 'birch', ('cake', '', 'candle[candles=2,lit=true]')).chair(x - 2, y, z, 'east', 'birch_stairs').chair(x + 2, y, z + 1, 'west', 'birch_stairs')
    # On the fourth one is eating, and it has begun at the edge.
    for i in range(7):
        x, y, z = on(3, 0.42 + i * 0.075, -4 + 2.0 * math.sin(i * 0.9))
        k.ball(x, y + 1.4 + (0.8 if i in (2, 3) else 0), z, 2.4 if i < 6 else 2.7, ('lime_concrete', 'yellow_concrete')[i % 2] if i < 6 else 'brown_terracotta')
        if i == 6:
            for w in (-1, 1):
                k.set(round(x - 2.4 * w * math.sin(ribs[3][1])), y + 4, round(z + 2.4 * w * math.cos(ribs[3][1])), BLACK).set(x - round(1.6 * w * math.sin(ribs[3][1])), y + 5, z + round(1.6 * w * math.cos(ribs[3][1])), 'black_wool')
    for t, v, r in ((0.95, -5, 4.2), (0.86, -10, 3.4), (0.99, 3, 3.0)):
        x, y, z = on(3, t, v)
        for q in cells((x - 5, y - 6, z - 5, x + 5, y + 3, z + 5), lambda a, b, c: math.hypot(a - x, c - z) < r):
            if k.name(*q) in ('moss_block', 'green_wool', 'lime_terracotta', 'lime_wool'):
                k.set(*q, 'air')
    # Under the fifth hangs whoever was eating before that.
    x, y, z = on(4, 0.42)
    pod = (x, y - 9, z)
    patch(x, y, z, 4)
    k.solid((x - 6, y - 17, z - 6, x + 6, y - 2, z + 6), lambda a, b, c: math.hypot((a - x) / 4.9, (b - pod[1]) / 6.8, (c - z) / 4.9) - 1 + 0.05 * math.cos(b * 2.1), [lambda a, b, c: 'gold_block' if b == pod[1] + 2 and (a + c) % 3 == 0 else 'green_terracotta' if b % 3 == 0 else 'lime_terracotta'], 'air')
    k.disc(x, pod[1] - 4, z, 3.4, 'spruce_planks')
    k.fill(x, pod[1] - 4, z, x, y - 1, z, 'stripped_birch_log[axis=y]').air(x + 1, pod[1] - 3, z, x + 1, y + 1, z).ladder(x + 1, z, pod[1] - 3, y - 1, 'east', None)
    k.loot(x - 1, pod[1] - 3, z + 2, 'east', kind='barrel')
    k.set(x - 2, pod[1] - 3, z, 'white_wool').set(x - 2, pod[1] - 3, z - 1, 'white_wool').set(x - 1, pod[1] - 3, z - 2, LAMP)
    x, y, z = on(6, 0.45)
    patch(x, y, z, 3)
    k.bench(x - 1, y, z, 'north', 3, 'birch_stairs').set(x + 2, y, z, LAMP)

    # the hall under the soil, where all the potsherds are, and the office
    for i in range(7):
        a = TAU * i / 7 + 0.35
        px, pz = C - 1 + 14.5 * math.cos(a), C + 1 + 14.5 * math.sin(a)
        if math.hypot(px - PX, pz - PZ) < 9:
            continue
        k.lump((round(px) - 4, 1, round(pz) - 4, round(px) + 4, 8, round(pz) + 4), lambda x, y, z: math.hypot(x - px, z - pz) - 1.7 - 1.0 * abs(math.sin(y * 0.8 + i)), ('stone', 'andesite', 'diorite', 'granite')[i % 4])
        k.lamps(6, (round(C - 1 + 10.5 * math.cos(a + 0.45)), round(C + 1 + 10.5 * math.sin(a + 0.45))), (round(C - 1 + 18 * math.cos(a + 0.45)), round(C + 1 + 18 * math.sin(a + 0.45))))
    for i in range(9):
        a = TAU * i / 9
        for q in smooth([(PX + 3 * math.cos(a), 7.5, PZ + 3 * math.sin(a)), (PX + 10 * math.cos(a + 0.2), 7.2, PZ + 10 * math.sin(a + 0.2)), (PX + 17 * math.cos(a + 0.1), 7.8, PZ + 17 * math.sin(a + 0.1))], 16):
            if math.hypot(q[0] - C, q[2] - C) < 20 and math.hypot(q[0] - PX, q[2] - PZ) > 6.6:
                k.set(round(q[0]), 7, round(q[2]), 'stripped_birch_wood')
    for a, what in ((0.9, 'chiseled_bookshelf'), (2.6, 'bookshelf'), (4.6, 'bookshelf'), (5.5, 'chiseled_bookshelf')):
        for i in range(-3, 4):
            x, z = round(C + 20.2 * math.cos(a + i * 0.05)), round(C + 20.2 * math.sin(a + i * 0.05))
            if k.empty(x, 1, z):
                k.fill(x, 1, z, x, 3, z, 'bookshelf')
    for x, z, w in ((41, 60, 'terracotta'), (39, 57, 'orange_terracotta'), (63, 69, 'white_terracotta'), (70, 60, 'terracotta'), (46, 41, 'orange_terracotta')):
        k.lump((x - 3, 1, z - 3, x + 3, 5, z + 3), lambda a, y, b: max(abs(math.hypot(a - x + 4, b - z) - 5) - 0.6, y - 4 + abs(b - z) * 0.8), w, soft=True)
    k.table(50, 1, 66, 4, 2, 'birch', ('decorated_pot', '', 'candle[candles=3,lit=true]', 'flower_pot')).table(66, 1, 64, 3, 2, 'birch', ('', 'decorated_pot', ''))
    (ox, h, oz, way), (qx, g, qz, _) = dug
    k.lamps(h + 4, (ox, oz)).desk(ox - 2, h, oz - 4, 'south', 3, 'birch').set(ox - 4, h, oz - 2, 'bookshelf').set(ox - 4, h + 1, oz - 2, 'bookshelf').set(ox - 4, h, oz - 1, 'bookshelf').set(ox - 4, h + 1, oz - 1, 'bookshelf').set(ox - 4, h, oz + 1, 'cartography_table').set(ox - 4, h, oz + 2, 'barrel[facing=east]').set(ox - 3, h, oz + 3, 'barrel[facing=up]').set(ox - 3, h + 1, oz + 3, LAMP)
    k.note(ox, h, oz + 3, 'Subject Record', 'Copy A6. Subject: one pot plant, species not recorded. Watered on Thursdays by somebody who is no longer in the house.',
           'It has not grown since it was made. It leans toward the light and the light does not move. We have filed this as stable.',
           'The label in the soil says Water weekly. Do not move. We have done neither.', facing='north')
    k.lamps(g + 4, (qx, qz)).bed(qx - 3, g, qz - 1, 'west', 'lime').bed(qx - 3, g, qz + 2, 'west', 'white').set(qx - 3, g, qz, 'barrel[facing=up]').set(qx - 3, g + 1, qz, LAMP).set(qx, g, qz - 4, 'smoker[facing=south]').set(qx + 1, g, qz - 4, 'crafting_table').set(qx + 3, g, qz - 2, 'barrel[facing=up]')

    # the top
    x, z = round(fx), round(fz)
    for i in range(9):
        a = TAU * i / 9 + 0.1
        q = (round(x + 5.2 * math.cos(a)), round(z + 5.2 * math.sin(a)))
        if k.name(q[0], 99, q[1]) in ('yellow_concrete', 'lime_concrete') and k.empty(q[0], 100, q[1]):
            k.fill(q[0], 100, q[1], q[0], 102, q[1], 'birch_fence').set(q[0], 103, q[1], 'yellow_wool')
    free = [(a, b) for a in range(x - 4, x + 5) for b in range(z - 4, z + 5) if k.name(a, 99, b) == 'yellow_concrete' and k.empty(a, 100, b)]
    a, b = max(free, key=lambda q: math.dist(q, axis(99)) if math.dist(q, axis(99)) < 4.3 else 0)
    k.loot(a, 100, b, 'south' if b < z else 'north')
    e, f = min((q for q in free if 2.5 < math.dist(q, (a, b)) < 4.5), key=lambda q: abs(math.dist(q, (x, z)) - 3))
    k.note(e, 100, f, 'Up here', 'It opened on a Thursday. We had not watered it. We think it had given up waiting.',
           'From here one can see that it does not lean toward the light. It leans toward whoever comes in.', facing='south')
    k.zone('subject', PX - 9, EARTH + 1, PZ - 9, PX + 9, EARTH + 11, PZ + 9)
    sill(k, lambda x, z: math.hypot(x - C, z - C) / 54)
    k.finish(ground=PAINT)


# the saucer the can comes round to

def saucer_floor(c):
    k = Giant(c.build('windowsill_saucer_floor', (110, 72, 110), 'the saucer the can comes round to. It tips a little water on the ring every week and has not noticed that nothing is left to water. Round it stands what else is needed for that: a plant mister that one can climb inside, a ball of twine and three pots put over one another'))
    seed(k, 'saucer')
    C, D, F = 52, 60, 1
    # the dish. Water has dried in it many times and every time it left a ring
    chips = ((1.62, 5.2), (-0.62, 5.6), (3.3, 4.6))
    for x in range(110):
        for z in range(110):
            d, a = math.hypot(x - C, z - D), math.atan2(z - D, x - C)
            if d > 40.4:
                continue
            open_ = any(abs((a - b + math.pi) % TAU - math.pi) * d < w + 1.2 * math.sin(d * 1.7) for b, w in chips)
            top = F if d < 31.5 else F + math.ceil((d - 31.5) * 0.8)
            if d > 38.6:
                top = F + 7
            if open_ and d > 31:
                top = F if d < 38 else 0
            k.fill(x, 0, z, x, top, z, CLAY)
            wet = 1.6 * math.sin(a * 3 + 1) + 0.9 * math.sin(a * 7)
            ring = min(abs(d - r - wet * s) for r, s in ((13.5, 0.0), (18, 0.5), (22.5, 0.8), (26, 0.7), (30, 0.3)))
            k.set(x, top, z, 'terracotta' if d > 38.6 and top > 2 else 'white_terracotta' if ring < 0.62 or d > 36 and grain(x, 0, z, 2) > 0.6 else SOIL if d < 12.6 and grain(x, 0, z, 3) > 0.55 else 'terracotta' if grain(x, 0, z, 7) > 0.5 else CLAY)
    # Beads that ran down the side and stayed.
    for a, r, big in ((0.35, 35, 2.8), (0.75, 34, 2.0), (2.35, 35, 3.1), (2.75, 34.5, 2.1), (4.0, 35, 2.6), (4.5, 34.5, 1.9), (5.15, 35, 2.9), (1.15, 34.5, 2.2)):
        x, z = C + r * math.cos(a), D + r * math.sin(a)
        y = F + 1 + math.ceil((r - 31.5) * 0.8) * 0.6
        k.solid((round(x) - 4, 1, round(z) - 4, round(x) + 4, 12, round(z) + 4), lambda p, q, w: math.hypot((p - x) / big, (q - y - big * 0.4) / (big * 0.85), (w - z) / big) - 1 if k.empty(p, q, w) else 1, ['light_blue_stained_glass'], 'light_blue_stained_glass')

    # the mister. Nobody has pumped it for a long time and it has a crack down its side
    MX, MZ = 92, 17
    flask = [(1, 12.4), (3, 13), (43, 13), (47, 11.4), (50, 8.6), (52, 5.8), (55, 5.4)]
    way = math.atan2(D - MZ, C - MX)
    for y in range(0, 56):
        r = lerp(flask, max(1, y))
        for x in range(MX - 14, MX + 15):
            for z in range(MZ - 14, MZ + 15):
                d, a = math.hypot(x - MX, z - MZ), math.atan2(z - MZ, x - MX)
                if d > r + 0.3 or not (0 <= x < 110 and 0 <= z < 110):
                    continue
                off = ((a - way - 0.5 + math.pi) % TAU - math.pi) * d
                crack = abs(off - 1.4 * math.sin(y * 0.9)) < 2.6 - y * 0.13
                wall = d > r - 0.8 or d > lerp(flask, min(55, y + 1)) + 0.3
                if y == 0:
                    k.set(x, y, z, 'lime_concrete' if wall else 'white_terracotta' if d < 7 or abs(d - 9.5) < 0.6 else 'lime_terracotta')
                elif wall and not (crack and y < 18):
                    k.set(x, y, z, 'lime_concrete' if y in (1, 43) else 'white_stained_glass' if abs((a - way + 1.0 + math.pi) % TAU - math.pi) < 0.1 else 'lime_stained_glass')
                else:
                    k.set(x, y, z, 'air')
    # The tube down the middle and the stair round it.
    for y in range(1, 57):
        k.disc(MX, y, MZ, 2.3, WHITE)
    twine(k, lambda y: (MX, MZ), 2.9, 6.3, 1, 47.5, 8.5, way + 0.6, 'quartz_slab', None)
    for x in range(MX - 9, MX + 10):
        for z in range(MZ - 9, MZ + 10):
            d = math.hypot(x - MX, z - MZ)
            if 2.3 < d < 9.2 and k.empty(x, 47, z) and k.empty(x, 46, z) and ((math.atan2(z - MZ, x - MX) - (way + 0.6 + 46.5 / 8.5 * TAU)) % TAU) < 2.6:
                k.set(x, 47, z, 'smooth_quartz')
    # The head with its trigger. The way goes on through it to the nozzle, and from there one looks down into the saucer.
    into = turned((MX, 55, MZ), math.degrees(way) - 90)

    def head(x, y, z):
        u, v, w = into(x, y, z)
        house = brick((u, v - 6.5, w + 1), 5.2, 6.5, 9.5, 2.2)
        barrel = max(abs(u) - 3.4, abs(v - 7) - 3.4, 6 - w, w - 20)
        return min(house, barrel)

    def shell(x, y, z):
        u, v, w = into(x, y, z)
        return 'red_concrete' if w > 17.2 else 'light_gray_concrete' if abs(v - 1) < 0.6 or abs(abs(u) - 2) < 0.5 and w < -5 else WHITE
    box = (MX - 22, 55, MZ - 17, MX + 17, 69, MZ + 22)
    inner = k.solid(tuple(max(0, v) if i < 3 else min(v, (109, 71, 109)[i - 3]) for i, v in enumerate(box)), head, [shell], 'air')
    for p in inner:
        u, v, w = into(*p)
        if w > 18.4 and abs(u) < 2.4 and abs(v - 7) < 2.4:
            k.set(*p, 'air')
        elif 0.6 < v < 1.6 and k.empty(*p) and w < 9 or 3.6 < v <= 4.6 and k.empty(*p) and w >= 9:
            k.set(*p, 'smooth_quartz')
        elif k.empty(*p) and v <= 0.6:
            k.set(*p, WHITE)
    for i in range(3):
        for u in (-1, 0, 1):
            q = min(((x, z) for x in range(MX - 22, MX + 18) for z in range(max(0, MZ - 17), MZ + 23)), key=lambda q: math.hypot(into(q[0], 0, q[1])[0] - u, into(q[0], 0, q[1])[2] - 6 - i))
            k.fill(q[0], 57, q[1], q[0], 57 + i, q[1], 'smooth_quartz')
    bend = [(0, -1, 9.5), (0, -5, 11.5), (0, -10, 11), (0, -14, 8.6)]
    for q in smooth(bend, 14):
        for u in (-2, -1, 0, 1, 2):
            x, z = MX + (q[2] * math.cos(way)) - u * math.sin(way), MZ + (q[2] * math.sin(way)) + u * math.cos(way)
            k.soft(x, 55 + q[1], z, 'red_concrete').soft(x, 56 + q[1], z, 'red_concrete')
    # Up the tube from the last step.
    side = min(((1, 0), (-1, 0), (0, 1), (0, -1)), key=lambda q: abs(math.atan2(q[1], q[0]) - math.atan2(math.sin(way + 0.6 + 46.5 / 8.5 * TAU + 0.8), math.cos(way + 0.6 + 46.5 / 8.5 * TAU + 0.8))))
    lx, lz = MX + side[0] * 3, MZ + side[1] * 3
    face = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[side]
    k.fill(lx - side[0], 48, lz - side[1], lx - side[0], 56, lz - side[1], WHITE).air(lx, 48, lz, lx, 59, lz).ladder(lx, lz, 48, 56, face, None)

    def seat(w, u=0):
        """The place w along the head and u across it."""
        return round(MX + w * math.cos(way) - u * math.sin(way)), round(MZ + w * math.sin(way) + u * math.cos(way))
    x, z = seat(15, 1)
    k.loot(x, 60, z, 'north')
    x, z = seat(12, -1)
    k.note(x, 60, z, 'The nozzle', 'It has not been pumped since the spring before last. The can does it all now.',
           'From here one sees it come round. It always stops for a moment to see whether anybody is thirsty.', facing='north')
    x, z = seat(-7, 2)
    k.set(x, 57, z, 'barrel[facing=up]').set(x, 58, z, LAMP)
    x, z = seat(-7, -1)
    k.bed(x, 57, z, 'north', 'lime')
    for a in (0.8, 2.4, 4.0, 5.4):
        x, z = round(MX + 9.6 * math.cos(a + way)), round(MZ + 9.6 * math.sin(a + way))
        k.set(x, 1, z, 'barrel[facing=up]' if a < 3 else 'crafting_table').set(x, 2, z, LAMP)

    # a ball of twine. Whoever goes in where the end comes out gets to what it is wound round
    TX, TY, TZ, R = 15, 11, 96, 12.4
    AX = [(1, 0.2, 0.1), (-0.3, 1, 0.4), (0.2, -0.4, 1), (0.7, 0.7, -0.5), (-0.6, 0.5, 0.8), (0.6, -0.6, 0.7)]
    BX = [(0.1, 0.8, 0.6), (0.9, 0.1, 0.5), (0.9, 0.5, 0.1), (-0.6, 0.7, 0.2), (0.7, 0.8, 0.1), (0.7, 0.7, 0.1)]

    def strand(x, y, z):
        p = (x - TX, y - TY, z - TZ)
        i = max(range(6), key=lambda i: abs(sum(a * b for a, b in zip(p, AX[i]))) / math.hypot(*AX[i]))
        return math.floor(sum(a * b for a, b in zip(p, BX[i])) / math.hypot(*BX[i]) / 1.5) % 2
    k.solid((0, 0, 82, 30, 25, 109), lambda x, y, z: math.dist((x, y, z), (TX, TY, TZ)) - R - (0.7 if strand(x, y, z) else 0), [lambda x, y, z: 'stripped_jungle_wood' if strand(x, y, z) else 'jungle_planks'], 'stripped_jungle_wood')
    a0 = math.atan2(D - TZ, C - TX)
    for r in range(3, 15):
        for w in (-1, 0, 1):
            x, z = round(TX + r * math.cos(a0) - w * math.sin(a0)), round(TZ + r * math.sin(a0) + w * math.cos(a0))
            if r > 5:
                k.air(x, 1, z, x, 3, z)
    k.hollow((TX - 5, 12, TZ - 5, TX + 5, 19, TZ + 5), lambda x, y, z: math.hypot((x - TX) / 4.8, (y - 12) / 6, (z - TZ) / 4.8) - 1)
    twine(k, lambda y: (TX, TZ), 5.0, 8.0, 1, 11.5, 9.0, a0, 'jungle_slab', None)
    end = a0 + 10.8 / 9 * TAU
    for r in range(3, 8):
        for w in (-1, 0, 1):
            x, z = round(TX + r * math.cos(end) - w * math.sin(end)), round(TZ + r * math.sin(end) + w * math.cos(end))
            k.air(x, 12, z, x, 14, z)
            if r < 5:
                k.set(x, 11, z, 'jungle_planks')
    k.loot(TX - 3, 12, TZ + 1, 'east').set(TX - 3, 12, TZ - 1, LAMP).set(TX - 2, 12, TZ + 3, 'white_wool').set(TX - 1, 12, TZ + 3, 'white_wool').set(TX - 1, 13, TZ + 3, 'red_wool')
    loose = smooth([(TX + 9, TY + 6, TZ - 6), (TX + 13, TY - 4, TZ - 9), (TX + 13, 1.6, TZ - 11), (22.6, 4, 87.4), (24.2, 9.4, 86.2), (25.4, 8.6, 85), (27.6, 5.4, 82), (29, 3.4, 78.5), (27, 3.2, 75)], 14)
    for i, q in enumerate(loose):
        k.lump((round(q[0]) - 2, max(1, round(q[1]) - 2), round(q[2]) - 2, round(q[0]) + 2, round(q[1]) + 2, round(q[2]) + 2), lambda x, y, z: math.dist((x, y, z), q) - 1.05, 'stripped_jungle_wood' if (i // 3) % 2 else 'jungle_planks', soft=True)

    # three pots over one another, with a cane through their holes
    PX, PZ = 94, 95
    for i, clay in enumerate((CLAY, 'terracotta', 'orange_terracotta')):
        foot = 1 + i * 11
        for y in range(foot, foot + 25):
            v = y - foot
            r = 12.4 if v < 5 else lerp([(5, 11.3), (24, 8.2)], v)
            for x in range(PX - 13, PX + 14):
                for z in range(PZ - 13, PZ + 14):
                    d = math.hypot(x - PX, z - PZ)
                    if d <= r + 0.2:
                        if d > r - 1.3 or v == 24 and d > 1.6:
                            k.set(x, y, z, 'white_terracotta' if grain(x, y, z, 4) > 0.74 else clay)
                        elif d <= r - 1.3 and (i == 0 or v > 13):
                            k.set(x, y, z, 'air')
    k.disc(PX, 0, PZ, 12.4, 'terracotta')
    for y in (10, 36):
        for x in range(PX - 11, PX + 12):
            for z in range(PZ - 11, PZ + 12):
                if k.empty(x, y, z) and math.hypot(x - PX, z - PZ) < (9.6 if y == 10 else 8.2):
                    k.set(x, y, z, PLANK)
    k.fill(PX, 1, PZ, PX, 54, PZ, 'bamboo_block[axis=y]').set(PX, 55, PZ, 'bamboo_mosaic')
    k.air(PX + 1, 1, PZ, PX + 1, 50, PZ).ladder(PX + 1, PZ, 1, 47, 'east', None)
    b0 = math.atan2(D - PZ, C - PX)
    for r in range(8, 16):
        for w in range(-3, 4):
            x, z = round(PX + r * math.cos(b0) - w * math.sin(b0)), round(PZ + r * math.sin(b0) + w * math.cos(b0))
            k.air(x, 1, z, x, 5 - abs(w) // 2, z)
    for x, z in ((74, 88), (75, 88), (76, 87), (75, 89), (76, 89), (77, 88)):
        k.set(x, 1, z, CLAY)
    k.lamps(7, (PX - 5, PZ + 4), (PX + 5, PZ - 4)).lamps(20, (PX - 4, PZ + 4), (PX + 4, PZ - 4)).lamps(31, (PX - 4, PZ + 3)).lamps(43, (PX - 4, PZ + 3))
    k.set(PX + 6, 1, PZ + 5, 'composter').set(PX + 5, 1, PZ + 6, 'crafting_table').set(PX + 7, 1, PZ + 4, 'barrel[facing=up]').table(PX - 3, 1, PZ + 5, 3, 2, 'birch', ('flower_pot', '', 'decorated_pot'))
    k.bed(PX + 4, 11, PZ + 4, 'south', 'orange').bed(PX - 4, 11, PZ + 4, 'south', 'white').set(PX, 11, PZ + 6, 'barrel[facing=up]').set(PX, 12, PZ + 6, LAMP).set(PX - 5, 11, PZ - 4, 'smoker[facing=south]').set(PX - 4, 11, PZ - 5, 'barrel[facing=south]')
    k.shelves(PX - 3, 26, PZ - 5, 'south', 6, 2).set(PX + 4, 26, PZ + 3, 'composter').chair(PX - 2, 37, PZ + 3, 'north', 'birch_stairs').chair(PX + 2, 37, PZ + 3, 'north', 'birch_stairs').set(PX, 37, PZ + 4, 'barrel[facing=up]').set(PX, 38, PZ + 4, LAMP)

    # what is written at the way in
    k.note(C + 5, F + 1, D + 30, 'Saucer Log', 'The can comes round once a week. We do not know which day. It is gentle about it.', 'Stay out of the ring when it tips. Everything stays wet for a while after. Nothing here is thirsty.', facing='south')
    k.lair((C, F + 1, D), (C, F + 1, D - 26))
    sill(k, lambda x, z: max(abs(x - 54.5) / 56, abs(z - 54.5) / 56), ring=(20, 20, 9))
    k.finish(ground=PAINT)


# the pot it got out of

def empty_pot(c):
    k = Giant(c.build('windowsill_empty_pot', (108, 84, 108), 'the pot the plant got out of. It has burst at the front, the soil in it still holds the shape of the roots and in the pane behind it is a hole that is the shape of the rest. Somebody pushed a trowel through that and it is a stair now'))
    seed(k, 'gone')
    C, D, TOP, EARTH, MZ = 54, 60, 35, 29, 24
    wall = [(1, 19.5), (4, 20.2), (28, 25.4), (29, 27.8), (34, 28.4), (35, 28)]

    def burst(x, y, z):
        """How far a place is inside the piece that has fallen out, sideways."""
        a = abs((math.atan2(z - D, x - C) - math.pi / 2 + math.pi) % TAU - math.pi)
        half = lerp([(1, 0.24), (8, 0.36), (16, 0.62), (24, 0.66), (35, 0.98)], y) + 0.07 * math.sin(y * 1.1) + 0.05 * math.sin(y * 2.3 + 1)
        return (half - a) * 25

    # the pane, white with limescale, and the hole in it
    line = smooth([(54, 24, 0), (53, 36, 0), (54, 46, 0), (59, 56, 0), (65, 65, 0), (67, 72, 0)], 12)
    leaves = [((55, 38), 8, 31, 5.6), ((53, 45), 176, 30, 6.0), ((56, 52), 14, 26, 5.2), ((57, 57), 168, 26, 5.4), ((63, 64), 158, 19, 4.4)]

    def hole(x, y):
        for (fx, fy), way, long_, broad in leaves:
            w = math.radians(way)
            u, v = (x - fx) * math.cos(w) + (y - fy) * math.sin(w), -(x - fx) * math.sin(w) + (y - fy) * math.cos(w)
            v += 0.014 * u * u * (1 if math.cos(w) > 0 else -1)
            if 1 < u < long_ and abs(v) < broad * heart(u / long_) and not (abs(v) > broad * 0.55 and u > 6 and (u - abs(v) * 0.5) % 8 < 1.4):
                return True
        a, d = math.atan2(y - 74, x - 67), math.hypot(x - 67, y - 74)
        return min(math.hypot(q[0] - x, q[1] - y) for q in line) < (3.6 if y < 34 else 1.7) or d < 6.6 + 0.9 * math.cos(a * 8) or abs(x - C) < 4 and 24 < y < 35
    for x in range(3, 105):
        edge = 83 - 2.2 * abs(math.sin(x * 0.21)) - (max(0, x - 88) * 1.6) - (max(0, 14 - x) * 1.1)
        for y in range(1, round(edge) + 1):
            if hole(x, y):
                continue
            near = any(hole(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            crackle = abs((x * 0.8 + y * 0.55) % 71 - 7) < 0.7
            k.set(x, y, MZ, 'light_blue_stained_glass' if near else 'glass' if crackle else 'white_stained_glass')
    held, todo = {(3, 1)}, [(3, 1)]
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in held and k.name(q[0], q[1], MZ):
                held.add(q)
                todo.append(q)
    for x in range(3, 105):
        for y in range(1, 84):
            if (x, y) not in held and k.name(x, y, MZ):
                k.set(x, y, MZ, 'air')
    k.fill(2, 0, MZ - 1, 105, 0, MZ + 1, 'smooth_quartz')
    for x in range(2, 106):
        k.set(x, 1, MZ - 1, 'smooth_quartz_slab').set(x, 1, MZ + 1, 'smooth_quartz_slab')
    for x0 in (2, 103):
        k.fill(x0, 1, MZ - 1, x0 + 2, 30 if x0 < 9 else 22, MZ + 1, PAINT)

    # the pot and the soil in it, with the room the roots had
    def roots(x, y, z):
        """How far a place is outside the shape of the root ball."""
        return math.hypot(x - C, z - D) - lerp([(1, 11.6), (6, 12.6), (14, 13.8), (22, 12.4), (27, 10.6), (30, 11.4)], y) - 0.9 * math.sin(math.atan2(z - D, x - C) * 6 + y * 0.35)
    for y in range(0, TOP + 1):
        r = lerp(wall, max(1, y))
        for x in range(C - 29, C + 30):
            for z in range(D - 29, D + 30):
                d, a = math.hypot(x - C, z - D), math.atan2(z - D, x - C)
                if d > r:
                    continue
                if y < 2:
                    k.set(x, y, z, CLAY if d > r - 1.2 or y == 0 else 'terracotta' if d < 10.4 else SOIL)
                elif d > r - 2.1:
                    if burst(x, y, z) <= 0:
                        k.set(x, y, z, painted(a, y, x, z, 28) if d > r - 1.1 else CLAY)
                elif y <= EARTH:
                    slump = 2 + (r - d) * 1.35 + 3 * grain(x, 0, z, 4) if burst(x, y, z) > 0 else 99
                    if roots(x, y, z) > 0 and y <= slump:
                        k.set(x, y, z, SOIL if grain(x, y, z, 3) < 0.8 else PERLITE if grain(x, y, z) > 0.86 else 'coarse_dirt')
                    else:
                        k.set(x, y, z, 'air')
                else:
                    k.set(x, y, z, 'air')
    # The soil that came out with it, and the way in over that.
    for x in range(C - 22, C + 23):
        for z in range(D + 14, 106):
            d = math.hypot((x - C) / 1.1, z - D)
            h = (30 - d) * 0.42 + 2.2 * grain(x, 0, z, 5) - abs(x - C) * 0.12
            for y in range(1, round(h) + 1):
                if k.empty(x, y, z) and y < 8:
                    k.set(x, y, z, SOIL if grain(x, y, z, 2) < 0.8 else PERLITE)
    for z in range(D + 8, 106):
        for w in range(-3, 4):
            x = round(C + 2.0 * math.sin((z - D) * 0.12)) + w
            k.air(x, 2 if z < D + 21 else 1, z, x, 6, z)

    # the trowel: its blade in the sill on the far side, its handle through the hole and over the rim
    for z in range(0, 40):
        y = z + 1
        half = 7.4 if z < 9 else lerp([(9, 7.4), (15, 3.0), (17, 1.4)], z) if z < 17 else 1.4 if z < 20 else 2.4
        for x in range(C - 9, C + 10):
            w = abs(x - C)
            if z < 17:
                if w <= half and z > (w - 5) * 1.6:
                    dip = round(0.06 * w * w)
                    k.set(x, max(0, y - 1 + dip), z, 'iron_block' if w > 1.6 else 'polished_andesite')
                    if y - 2 + dip >= 0:
                        k.set(x, y - 2 + dip, z, 'iron_block')
            else:
                for v in range(-3, 2):
                    if math.hypot(w, v + 0.5) <= half + 0.4 and y + v > 0:
                        k.set(x, y - 1 + v, z, 'polished_andesite' if z < 20 else 'gold_block' if z in (20, 21) else 'stripped_spruce_wood' if z < 38 else 'spruce_wood')
        for x in (C - 1, C, C + 1):
            k.air(x, y, z, x, y + 3, z)
            if y - 1 > 0:
                k.set(x, y - 1, z, ('polished_andesite_stairs' if z < 20 else 'spruce_stairs') + '[facing=south]')
    k.fill(C - 1, 39, 40, C + 1, 39, 41, 'stripped_spruce_wood')
    k.ladder(C, 42, 30, 39, 'south', 'stripped_spruce_wood')
    k.fill(C, 30, 41, C, 38, 41, 'stripped_spruce_wood')

    # the thickest root went round and round. What it left is a way up to the top of the soil
    def turn(h):
        return math.radians(132) + (h - 2) / 27.5 * math.radians(276)
    path = []
    for n in range(0, 57):
        h = 2 + n / 2
        for i in range(12):
            a = turn(h) + i / 12 * (turn(h + 0.5) - turn(h))
            for j in range(9):
                r = 17.2 + j * 0.45
                path.append((round(C + r * math.cos(a)), round(D + r * math.sin(a)), n))
    floor_ = {}
    for x, z, n in path:
        floor_.setdefault((x, z), n)
    for (x, z), n in floor_.items():
        y = 2 + n // 2
        k.air(x, y, z, x, min(EARTH + 4, y + 3), z)
    for (x, z), n in floor_.items():
        y = 2 + n // 2
        if y <= EARTH + 1:
            k.set(x, y - 1, z, 'rooted_dirt' if (x * 3 + z) % 5 else SOIL)
            if n % 2:
                k.set(x, y, z, 'dark_oak_slab')
    for a, y in ((132, 2), (128, 2)):
        for r in range(9, 21):
            for w in (-1, 0, 1):
                q = math.radians(a)
                x, z = round(C + r * math.cos(q) - w * math.sin(q)), round(D + r * math.sin(q) + w * math.cos(q))
                k.air(x, y, z, x, y + 2, z)
    # Thinner ones left holes that look into the middle.
    for deg, w in ((168, 1.7), (205, 1.5), (238, 1.8), (275, 1.4), (312, 1.7), (350, 1.6)):
        h = 2 + (math.radians(deg) - math.radians(132)) / math.radians(276) * 27.5
        for r in range(8, 18):
            q = (C + r * math.cos(math.radians(deg)), h + 1.6 - (17 - r) * 0.15, D + r * math.sin(math.radians(deg)))
            for p in cells((round(q[0]) - 3, max(2, round(q[1]) - 3), round(q[2]) - 3, round(q[0]) + 3, round(q[1]) + 3, round(q[2]) + 3), lambda x, y, z: math.dist((x, y, z), q) <= w):
                if k.name(*p) in ('potting_soil', 'coarse_dirt', 'perlite'):
                    k.set(*p, 'air')

    # What was torn off when it was lifted out still sticks out of the soil.
    for i, (deg, y, long_) in enumerate(((150, 9, 4), (178, 15, 5), (196, 6, 3), (222, 20, 5), (228, 11, 4), (252, 25, 4), (262, 7, 5), (284, 16, 4), (298, 23, 5), (322, 9, 4), (336, 18, 5), (358, 25, 4), (12, 10, 4), (26, 19, 4))):
        a = math.radians(deg)
        r1 = 13.6
        run = [(C + (r1 + 2) * math.cos(a), y, D + (r1 + 2) * math.sin(a)), (C + (r1 - long_ * 0.5) * math.cos(a + 0.05), y - 0.4, D + (r1 - long_ * 0.5) * math.sin(a + 0.05)), (C + (r1 - long_) * math.cos(a + 0.12), y - 2.2, D + (r1 - long_) * math.sin(a + 0.12))]
        for q in smooth(run, 10):
            if math.hypot(q[0] - C, q[2] - D) > 9.4 or y > 14:
                k.lump((round(q[0]) - 1, round(q[1]) - 1, round(q[2]) - 1, round(q[0]) + 1, round(q[1]) + 1, round(q[2]) + 1), lambda x, y, z: math.dist((x, y, z), q) - 0.75, 'stripped_birch_wood', soft=True)
        if y > 9:
            q = [round(v) for v in run[-1]]
            low = next((h for h in range(q[1] - 2, q[1] + 3) if k.name(q[0], h, q[2]) == 'stripped_birch_wood'), None)
            if low and low > 4:
                k.soft(q[0], low - 1, q[2], HANG if i % 3 == 0 else 'hanging_roots')

    # two dens where the tap roots ended, and one high up in the wall that one gets to by a root from the top
    def den(deg, y, r, tall, reach=19.5):
        a = math.radians(deg)
        x, z = round(C + reach * math.cos(a)), round(D + reach * math.sin(a))
        k.hollow((x - 7, y, z - 7, x + 7, y + 8, z + 7), lambda p, q, w: math.hypot((p - x) / r, (q - y) / tall, (w - z) / r) - 1 if k.name(p, q, w) not in ('pot_clay', 'terracotta', 'white_concrete', 'light_blue_terracotta', 'white_terracotta') else 1)
        for i in range(10, round(reach)):
            for w in (-1, 0, 1):
                p, q = round(C + i * math.cos(a) - w * math.sin(a)), round(D + i * math.sin(a) + w * math.cos(a))
                k.air(p, y, q, p, y + 2, q)
        for p in range(x - 6, x + 7):
            for q in range(z - 6, z + 7):
                if k.empty(p, y, q) and k.name(p, y - 1, q) in ('', 'potting_soil', 'coarse_dirt', 'perlite') and math.hypot(p - x, q - z) < r and math.hypot(p - C, q - D) > 13:
                    k.set(p, y - 1, q, PLANK)
        return x, z
    x, z = den(290, 2, 5.4, 6)
    k.lamps(6, (x, z)).bed(x - 1, 2, z - 3, 'east', 'brown').set(x - 3, 2, z - 1, 'barrel[facing=up]').set(x - 3, 3, z - 1, LAMP).set(x + 3, 2, z, 'crafting_table').set(x + 3, 2, z + 1, 'composter')
    x, z = den(15, 2, 5.2, 6)
    k.lamps(6, (x, z)).table(x - 1, 2, z - 3, 3, 2, 'birch', ('flower_pot', 'decorated_pot', 'candle[candles=2,lit=true]')).set(x + 2, 2, z + 2, 'barrel[facing=up]').set(x + 3, 2, z + 1, 'smoker[facing=west]')
    UP = 18
    x, z = den(180, UP, 4.6, 5.4, 19)
    k.lamps(UP + 4, (x, z))
    k.loot(x - 2, UP, z, 'east', kind='barrel').set(x - 2, UP, z + 2, LAMP).set(x - 1, UP, z - 2, 'white_wool').set(x - 1, UP, z - 3, 'white_wool')
    k.fill(C - 13, UP - 1, D - 1, C - 11, UP - 1, D + 1, 'stripped_birch_wood').fill(C - 12, UP - 1, D + 1, C - 12, EARTH + 1, D + 1, 'stripped_birch_log[axis=y]').air(C - 12, UP, D, C - 12, EARTH + 3, D)
    k.ladder(C - 12, D, UP, EARTH, 'north', None)

    # the pieces that fell out. Under the large one it is dry
    def shard(ox, oz, heading, half, y0, y1, up=None):
        """A piece of the wall lying on its two long edges, its painted side up."""
        ch, sh = math.cos(math.radians(heading)), math.sin(math.radians(heading))
        mid = lerp(wall, (y0 + y1) / 2)
        lift = -mid * math.cos(half)
        for p in cells((max(0, ox - 24), 0, max(0, oz - 24), min(107, ox + 24), 12, min(107, oz + 24)), lambda x, y, z: True):
            x, y, z = p
            along, across = (x - ox) * ch + (z - oz) * sh + (y0 + y1) / 2, (z - oz) * ch - (x - ox) * sh
            ragged = 1.2 * math.sin(across * 0.8) + 0.7 * math.sin(across * 2.1)
            if not y0 + ragged <= along <= y1 - 0.8 * ragged:
                continue
            r = lerp(wall, along)
            d, a = math.hypot(across, y - lift), math.atan2(across, y - lift)
            if r - 2.2 < d <= r and abs(a) <= half + 0.05 * math.sin(along * 1.3) and y > 0:
                k.set(x, y, z, painted(a + 1.2, round(along), x, z, 28) if d > r - 1.1 else CLAY)
            elif d <= r - 2.2 and abs(a) < half and y > 0:
                k.set(x, y, z, 'air')
    shard(87, 90, 250, 0.80, 6, 33)
    shard(24, 97, 20, 0.42, 10, 24)
    shard(70, 104, 100, 0.22, 22, 30)
    k.set(88, 1, 86, 'campfire[lit=true]').bench(86, 1, 82, 'south', 3, 'birch_stairs').set(94, 1, 88, 'barrel[facing=up]').set(94, 2, 88, LAMP).bed(80, 1, 90, 'north', 'white')

    # what is written there
    k.note(C + 9, 2, D + 9, 'Pot Two', 'The plant is gone. The soil still holds its shape. Whoever took it took the root ball too and was careful about it.',
           'The hole in the pane is the same shape. Somebody pushed a trowel through it to see. The trowel is on the other side.', facing='north')
    x, z = round(C + 19 * math.cos(math.pi)), D
    k.note(x + 1, UP, z + 3, 'The thickest root', 'I went round and round after it and came out at the top. It must have pulled itself up by this one.',
           'There is no mark of a hand on anything. I do not think it was taken. I think it got tired of the light.', facing='north')
    k.zone('thin', C - 9, 2, D - 9, C + 9, 8, D + 9)
    sill(k, lambda x, z: max(abs(x - 53.5) / 55.5, abs(z - 53.5) / 55.5), ring=(14, 84, 7))
    for x, z in ((8, 60), (100, 60), (12, 12), (96, 10), (42, 104)):
        k.lamp(x, 1, z, 4, 'birch_fence', foot='terracotta')
    k.finish(ground=PAINT)


# the camp in the glove

def post(c):
    k = Giant(c.build('windowsill_post', (78, 32, 72), 'the camp MFLUX left in a gardening glove. It lies there with its cuff open, there is a bed in every finger and the store and the bench are in the palm. Nobody has found the other one'))
    seed(k, 'glove')
    X, Z = 36, 38
    fingers = [((27.0, 5.0, 30), (14.5, 4.6, 12), 4.9), ((32.6, 5.4, 26), (28.0, 4.9, 6.5), 5.1), ((39.4, 5.4, 26), (43.0, 4.9, 6.5), 5.0), ((45.0, 5.0, 30), (56.5, 4.4, 13.5), 4.6)]
    thumb = [((26.0, 5.0, 46), (14.0, 5.0, 39), 5.2), ((14.0, 5.0, 39), (6.6, 4.6, 29), 4.9)]

    def glove(x, y, z):
        palm = brick((x - X, y - 5.6, z - 37), 13.4, 6.4, 13.5, 5.0)
        cuff = max(math.hypot((x - X) / 13.0, (y - 5.4) / 7.6) * 7.6 - 7.6 - 0.25 * (z - 50), 46 - z, z - 63)
        parts = [palm, cuff] + [rod((x, y, z), a, b, r) for a, b, r in fingers + thumb]
        low = min(parts)
        return low - 0.55 * sum(math.exp(-(p - low) * 1.1) for p in parts) + 0.55

    def cloth(x, y, z):
        """Cotton with small flowers on it, the tips dipped in rubber and the cuff knitted."""
        if z > 48:
            return 'yellow_wool' if round(math.degrees(math.atan2(y - 5.4, x - X)) / 9) % 2 else 'orange_wool'
        tip = min(math.dist((x, y, z), b) - r for a, b, r in fingers + thumb[1:])
        if tip < 3.4 or y < 2:
            return 'green_wool'
        if y == 2:
            return 'lime_wool'
        gx, gz = (x + (z // 7) * 3) % 7 - 3, z % 7 - 3
        up = (y // 5) * 3 if k.empty(x, y + 3, z) and abs(x - X) > 11 else 0
        d = math.hypot(gx, gz + up % 2)
        return 'yellow_wool' if d < 0.6 else 'pink_wool' if d < 1.3 else 'lime_wool' if gx == 2 and gz == 1 else 'white_wool'
    body = k.solid((0, 0, 0, 71, 14, 64), glove, [cloth], 'air')
    for p in body:
        if p[1] == 0:
            k.set(*p, 'spruce_planks' if p[2] < 48 else 'yellow_wool')
    k.air(X - 7, 1, 61, X + 7, 9, 66)
    for p in body:
        if p[2] >= 62 and 0 < p[1] and math.hypot((p[0] - X) / 11.6, (p[1] - 5.4) / 6.6) < 1:
            k.set(*p, 'air')
    # The loop it hangs by when somebody hangs it up.
    for q in smooth([(X + 11, 11, 61), (X + 14, 16, 63), (X + 11, 20, 65), (X + 7, 16, 63), (X + 8, 12, 61)], 12):
        k.lump((round(q[0]) - 1, round(q[1]) - 1, round(q[2]) - 1, round(q[0]) + 1, round(q[1]) + 1, round(q[2]) + 1), lambda x, y, z: math.dist((x, y, z), q) - 0.8, 'orange_wool')

    # a bed in every finger
    for i, (a, b, r) in enumerate(fingers):
        x, z = round(b[0]), round(b[2]) + 1
        k.bed(x, 1, z, 'north', ('lime', 'pink', 'light_blue', 'yellow')[i])
        k.set(x + (1 if i < 2 else -1), 1, z - 1, 'barrel[facing=up]').set(x + (1 if i < 2 else -1), 2, z - 1, LAMP)
    # The thumb goes round a corner. What is worth having is at the end of it.
    k.loot(8, 1, 30, 'south').set(6, 1, 31, 'white_wool').set(6, 1, 32, 'white_wool').set(9, 1, 33, LAMP)
    # The palm: the store on one side, the bench on the other and a table for all of them.
    k.lamps(9, (X - 6, 34), (X + 6, 34), (X - 6, 44), (X + 6, 44), (X, 54))
    k.set(X + 11, 1, 36, 'barrel[facing=west]').set(X + 11, 2, 36, 'barrel[facing=west]').set(X + 11, 1, 37, 'barrel[facing=west]').set(X + 11, 1, 38, 'barrel[facing=up]').set(X + 11, 2, 38, LAMP).set(X + 11, 1, 40, 'barrel[facing=west]').set(X + 11, 1, 41, 'composter')
    k.set(X + 10, 1, 46, 'smithing_table').set(X + 9, 1, 46, 'crafting_table').set(X + 10, 1, 45, 'stonecutter[facing=west]').set(X + 7, 1, 46, 'smoker[facing=north]')
    k.table(X - 2, 1, 38, 4, 3, 'spruce', ('flower_pot', 'cake', '', 'candle[candles=3,lit=true]')).chair(X - 3, 1, 38, 'east').chair(X - 3, 1, 40, 'east').chair(X + 2, 1, 39, 'west')
    k.loot(X + 11, 1, 39, 'west', kind='barrel')
    k.note(X - 5, 1, 47, 'Field Post, A6', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
           'Do not water the plant. Do not stand under the saucer when it rains. It rains on a schedule nobody gave us.', facing='south')
    # Up through a seam that has come undone, on to the back of the hand.
    k.ladder(X - 12, 42, 1, 12, 'east', 'white_wool').air(X - 12, 11, 42, X - 11, 15, 42)
    k.chair(X - 2, 13, 36, 'north', 'birch_stairs').chair(X + 1, 13, 36, 'north', 'birch_stairs').set(X, 13, 36, LAMP)
    # A label like the ones in the soil. It is meant for whoever comes round with the can.
    into = turned((64.4, 1, 42), 5, -3, 3)
    for p in cells((50, 0, 34, 77, 24, 50), lambda x, y, z: abs(into(x, y, z)[2]) <= 0.9 and (abs(into(x, y, z)[0]) <= 11.6 and 3.4 < into(x, y, z)[1] <= 20 or abs(into(x, y, z)[0]) < 1.6 and into(x, y, z)[1] <= 4)):
        u, v, w = into(*p)
        ink = words('DO NOT', u, v - 12.6) or words('WATER', u, v - 5.6)
        k.set(*p, 'green_concrete' if ink or v > 18.8 else WHITE)
    k.set(52, 1, 66, 'campfire[lit=true]').bench(50, 1, 69, 'north', 3, 'birch_stairs')
    sill(k, lambda x, z: max(abs(x - 38.5) / 40, abs(z - 35.5) / 37), ring=(64, 60, 6))
    for x, z in ((20, 66), (4, 50), (66, 22), (36, 2)):
        k.lamp(x, 1, z, 4, 'birch_fence', foot='terracotta')
    k.zone('post', X - 10, 1, 26, X + 10, 9, 58).zone('bed', 14, 1, 13, 14, 1, 14).zone('store', X + 11, 1, 36, X + 11, 2, 41).zone('bench', X + 9, 1, 46, X + 10, 1, 46)
    k.finish(ground=PAINT)


# the cress heads

def cress_heads(c):
    k = Giant(c.build('windowsill_cress_heads', (106, 72, 84), 'a box for six eggs with three heads in it. Somebody drew faces on the shells and sowed cress in them for hair, and it has come up. One goes in by a mouth and out by an ear, there is a wood on top of every head and in the row behind there is an egg that nobody drew on and that looks out through its crack'))
    seed(k, 'cress')
    PULP = {'clay': 5, 'light_gray_wool': 1}
    COLS, ROWS = (22, 53, 84), (28, 55)

    # the box: a wall that leans out, a cup for every egg and a post between the cups
    def tray(x, y, z):
        """The top of the pulp at a place, seen from above, or None outside it."""
        lean = (14 - y) * 0.16
        e = max(abs(x - 53) - 47.5 + lean, abs(z - 41.5) - 28 + lean)
        return e
    for x in range(4, 103):
        for z in range(11, 72):
            cup = min(math.hypot(x - a, z - b) for a in COLS for b in ROWS)
            for y in range(0, 20):
                e = tray(x, y, z)
                if e > 0:
                    continue
                bed = math.floor(24 - 17.5 * math.sqrt(max(0, 1 - (cup / 13) ** 2))) if cup < 10.8 else min(18, 14 + (cup - 10.8) * 1.3)
                height = 14 if e > -1.7 else min(bed, 13 if z > ROWS[1] + 2 else 18)
                if y <= height:
                    k.set(x, y, z, PULP if y > height - 1.6 or e > -1.7 or y == 0 else 'clay')
    for x in range(4, 103):
        for y in range(1, 15):
            if words('SPRING', x - 53, y - 2, 2):
                for z in range(74, 60, -1):
                    if not k.empty(x, y, z):
                        k.set(x, y, z, 'green_concrete')
                        break
    # The lid, thrown back. It says when they should have been eaten.
    lid = turned((53, 14, 13), 0, -10, 0)
    for p in cells((4, 12, 0, 102, 71, 16), lambda x, y, z: abs(lid(x, y, z)[0]) <= 47.5 and 0 <= lid(x, y, z)[1] <= 55 and -2.6 <= lid(x, y, z)[2] <= 2.6):
        u, v, w = lid(*p)
        edge = 47.5 - abs(u) < 2.2 or v < 2.2 or v > 52.8
        dent = 0.9 * math.cos((u + 0.5) / 31 * TAU) * math.cos((v - 24) / 24 * math.pi)
        if edge or abs(w + 1.4 - dent) < 1.0:
            ink = words('BEST BEFORE', u, v - 41, 2) and not edge
            k.set(*p, 'green_concrete' if ink else PULP)

    # the heads
    MID, Y0, A, B, CUT = ROWS[1], 24, 13.0, 17.5, 35
    SHELLS = ({'white_terracotta': 12, 'granite': 1}, 'smooth_quartz', {'smooth_sandstone': 12, 'packed_mud': 1})

    def oval(x, y, z, cx, cz, less=0.0):
        return (math.sqrt(((x - cx) / (A - less)) ** 2 + ((y - Y0) / (B - less)) ** 2 + ((z - cz) / (A - less)) ** 2) - 1) * (A - less)

    def face(i, u, y):
        """What the felt pen put on a shell, u across and y up from the middle of it."""
        e = min(math.hypot(u - s * 5, y - 3.5) for s in (-1, 1))
        if i == 0:
            if e < 2.3:
                return 'black_stained_glass' if e < 1.4 else BLACK
            if abs(math.hypot(u, y + 2.2) - 6.2) < 0.85 and y < -4:
                return 'red_concrete'
            if min(math.hypot(u - s * 8.4, y + 2.4) for s in (-1, 1)) < 1.7:
                return 'pink_concrete'
            return BLACK if min(abs(y - 8.2 - 0.12 * (u - s * 5) ** 2 * -1) + (9 if abs(u - s * 5) > 2.6 else 0) for s in (-1, 1)) < 0.6 else None
        if i == 1:
            if e < 2.8:
                return BLACK if e < 1.5 else 'light_blue_stained_glass'
            if min(math.hypot(u - s * 5, y - 3.5) for s in (-1, 1)) < 3.7:
                return BLACK
            return 'red_concrete' if 2.7 < math.hypot(u, y + 6.8) < 3.9 else BLACK if min(abs(y - 10 - 0.35 * s * (u - s * 5)) + (9 if abs(u - s * 5) > 2.4 else 0) for s in (-1, 1)) < 0.6 else None
        if min(abs(math.hypot(u - s * 5, y - 5.4) - 3.0) + (9 if y > 4.6 else 0) for s in (-1, 1)) < 0.7:
            return BLACK
        if min(math.hypot(u - s * 8.2, y + 1.6) for s in (-1, 1)) < 1.7:
            return 'pink_concrete'
        return 'red_concrete' if abs(y + 6 - 0.08 * u) < 0.7 and -2 < u < 4 else None
    for i, cx in enumerate(COLS):
        for p in cells((cx - 14, 6, MID - 14, cx + 14, 38, MID + 14), lambda x, y, z: oval(x, y, z, cx, MID) <= 0 and (oval(x, y, z, cx, MID) < -1.15 or y <= CUT + 1.3 * math.sin(math.atan2(z - MID, x - cx) * 5 + i) + 0.8 * math.sin(math.atan2(z - MID, x - cx) * 12))):
            x, y, z = p
            deep = -oval(x, y, z, cx, MID)
            front = z > MID + 3
            if deep < 1.15:
                k.set(*p, (face(i, x - cx, y - Y0) if front else None) or SHELLS[i])
            elif y >= 33:
                k.set(*p, 'white_wool' if y == 33 else SOIL if y == 34 else 'air')
            elif y in (14, 23):
                k.set(*p, PLANK)
            else:
                k.set(*p, 'air' if y > 14 else SOIL)
        # The hair of it: long and wild, cut short with scissors, or hanging in the eyes.
        for a in range(-9, 10, 2):
            for b in range(-9, 10, 2):
                x, z = cx + a + (b // 2) % 2 + k.rng.randrange(2) - 1, MID + b + k.rng.randrange(2) - 1
                if math.hypot(x - cx, z - MID) > 9.4 or not k.empty(x, 35, z) or k.name(x, 34, z) != 'potting_soil':
                    continue
                tall = (9 + k.rng.randrange(6), 5, 8 + k.rng.randrange(3))[i]
                out = 0.0
                for y in range(35, 35 + tall):
                    t = (y - 35) / tall
                    out = (0.22, 0.0, 0.5 if z > MID - 2 else 0.15)[i] * t * t * 9
                    d = max(1.0, math.hypot(x - cx, z - MID))
                    px, pz = round(x + (x - cx) / d * out), round(z + (z - MID) / d * out)
                    k.set(px, y - (round(6 * max(0, t - 0.6)) if i == 2 and z > MID else 0), pz, 'lime_terracotta' if t < 0.35 else 'lime_concrete')
                y = 35 + tall - (round(6 * 0.35) if i == 2 and z > MID else 0)
                for u, w in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    k.set(px + u, y, pz + w, 'green_wool' if (px + pz) % 3 else 'lime_wool')
                k.set(px + 1, y + 1, pz, 'lime_wool').set(px - 1, y + 1, pz, 'lime_wool')

    # in by the mouth of the one that cannot believe it, and out by an ear
    a1, a2, a3 = COLS
    for p in cells((a2 - 3, 15, MID + 6, a2 + 3, 21, MID + 16), lambda x, y, z: math.hypot(x - a2, y - 17.2) < 2.5):
        k.set(*p, 'air')
    k.fill(a2 - 2, 14, MID + 9, a2 + 2, 14, MID + 13, 'red_wool')
    for x0, x1 in ((a1 + 9, a2 - 9), (a2 + 9, a3 - 9)):
        for x in range(x0, x1 + 1):
            for z in (MID - 1, MID, MID + 1):
                k.air(x, 24, z, x, 26, z)
                if k.empty(x, 23, z):
                    k.set(x, 23, z, PLANK)
                if abs(z - MID) == 1 and min(abs(x - v) for v in COLS) > 13:
                    k.set(x, 24, z, 'birch_fence')
    for i, cx in enumerate(COLS):
        # A post up the middle of every head with rungs on it, from the lower floor to the wood on top.
        far = 23 if i == 1 else 34
        k.fill(cx, 15, MID - 6, cx, far, MID - 6, 'stripped_birch_log[axis=y]').air(cx, 15, MID - 5, cx, far + 3, MID - 5).ladder(cx, MID - 5, 15, far, 'south', None)
        for x in range(cx - 1, cx + 2):
            for z in range(MID - 6, MID - 3):
                if i != 1:
                    for y in range(35, 40):
                        if k.name(x, y, z):
                            k.set(x, y, z, 'air')
        k.lamps(21, (cx - 6, MID), (cx + 6, MID)).lamps(31, (cx - 5, MID + 3), (cx + 5, MID - 3))
    k.set(a2, 33, MID - 6, 'white_wool').set(a2, 34, MID - 6, SOIL)
    # The first keeps house, the second keeps the shop and the third sleeps.
    k.table(a1 - 2, 15, MID + 2, 4, 2, 'birch', ('cake', '', 'candle[candles=3,lit=true]', 'flower_pot')).chair(a1 - 3, 15, MID + 2, 'east', 'birch_stairs').chair(a1 + 2, 15, MID + 3, 'west', 'birch_stairs').set(a1 - 8, 15, MID - 1, 'smoker[facing=east]').set(a1 - 8, 15, MID, 'crafting_table').set(a1 - 8, 15, MID + 1, 'barrel[facing=up]')
    k.bed(a1 - 7, 24, MID - 1, 'west', 'pink').bed(a1 - 7, 24, MID + 2, 'west', 'white').set(a1 - 8, 24, MID + 1, 'barrel[facing=up]').set(a1 - 8, 25, MID + 1, LAMP)
    k.fill(a2 - 6, 15, MID + 4, a2 - 4, 15, MID + 4, PLANK).fill(a2 + 4, 15, MID + 4, a2 + 6, 15, MID + 4, PLANK).set(a2 - 6, 16, MID + 4, 'potted_fern').set(a2 - 4, 16, MID + 4, 'potted_azalea_bush').set(a2 + 4, 16, MID + 4, 'flower_pot').set(a2 + 6, 16, MID + 4, 'potted_fern').set(a2 - 8, 15, MID, 'composter').set(a2 - 8, 15, MID - 2, 'barrel[facing=east]').set(a2 - 8, 16, MID - 2, 'barrel[facing=east]').set(a2 + 8, 15, MID - 2, 'barrel[facing=west]')
    k.set(a2 - 5, 24, MID + 6, 'light_blue_carpet').set(a2 + 5, 24, MID + 6, 'light_blue_carpet').bench(a2 - 1, 24, MID + 5, 'south', 3, 'birch_stairs')
    for j, col in enumerate(('yellow', 'light_blue', 'lime')):
        k.bed(a3 - 4 + j * 4, 15, MID + 4, 'south', col).set(a3 - 3 + j * 4, 15, MID + 5, 'barrel[facing=up]')
    k.set(a3 - 3, 16, MID + 5, LAMP).set(a3 + 5, 16, MID + 5, LAMP)
    k.bed(a3 + 6, 24, MID + 1, 'east', 'gray').set(a3 + 7, 24, MID + 3, 'barrel[facing=up]').set(a3 + 7, 25, MID + 3, LAMP).set(a3 + 6, 24, MID - 4, 'white_wool')

    # the row behind: one that nobody drew on, one that somebody has eaten and a puddle
    BACK_ = ROWS[0]
    bx = COLS[2]
    for p in cells((bx - 14, 6, BACK_ - 14, bx + 14, 42, BACK_ + 14), lambda x, y, z: oval(x, y, z, bx, BACK_) <= 0):
        x, y, z = p
        deep = -oval(x, y, z, bx, BACK_)
        a = math.atan2(z - BACK_, x - bx)
        crack = abs(y - 27 - 2.2 * (1 if math.sin(a * 9) > 0 else -1) * abs(math.sin(a * 4.5))) < 1.3
        k.set(*p, ('black_concrete' if crack else 'smooth_sandstone' if grain(x, y, z) < 0.86 else 'packed_mud') if deep < 1.15 else 'air' if y > 13 else 'yellow_wool')
    k.solid((bx - 9, 14, BACK_ - 9, bx + 9, 34, BACK_ + 10), lambda x, y, z: min(math.hypot((x - bx) / 7.6, (y - 19) / 6.4, (z - BACK_) / 7.4) - 1, math.hypot((x - bx) / 5.0, (y - 27.5) / 4.6, (z - BACK_ - 2) / 5.0) - 1), ['yellow_wool'], 'yellow_wool')
    k.lump((bx - 3, 25, BACK_ + 5, bx + 3, 28, BACK_ + 12), lambda x, y, z: math.hypot(x - bx, (y - 26.4) * 1.2) - 2.2 + (z - BACK_ - 6) * 0.4, 'orange_concrete', soft=True)
    for u in (-3, 3):
        for z in range(BACK_ + 13, BACK_, -1):
            if k.name(bx + u, 28, z) in ('black_concrete', 'smooth_sandstone', 'packed_mud'):
                k.set(bx + u, 28, z, 'air').set(bx + u, 29, z, 'air')
        k.set(bx + u, 28, BACK_ + 7, BLACK).set(bx + u, 29, BACK_ + 7, WHITE).fill(bx + u, 28, BACK_ + 4, bx + u, 29, BACK_ + 6, 'yellow_wool')
    # The one that was eaten: half a shell, and it is dry in there.
    ex = COLS[1]
    for p in cells((ex - 14, 6, BACK_ - 14, ex + 14, 28, BACK_ + 14), lambda x, y, z: oval(x, y, z, ex, BACK_) <= 0 and y <= 21 + 2.4 * math.sin(math.atan2(z - BACK_, x - ex) * 6) + math.sin(math.atan2(z - BACK_, x - ex) * 13)):
        deep = -oval(*p, ex, BACK_)
        k.set(*p, 'smooth_quartz' if deep < 1.15 else 'air' if p[1] > 13 else WHITE)
    for r in range(8, 16):
        for w in (-1, 0, 1):
            k.air(ex + w, 14, BACK_ + r, ex + w, 17, BACK_ + r)
    k.fill(ex - 1, 13, BACK_ + 12, ex + 1, 13, BACK_ + 14, PULP)
    k.set(ex - 4, 14, BACK_ - 2, 'campfire[lit=true]').bench(ex - 5, 14, BACK_ - 6, 'south', 3, 'birch_stairs').set(ex + 5, 14, BACK_ - 3, 'barrel[facing=up]').set(ex + 5, 15, BACK_ - 3, LAMP)
    wx = COLS[0]
    for x in range(wx - 10, wx + 11):
        for z in range(BACK_ - 10, BACK_ + 11):
            for y in (7, 8, 9):
                if math.hypot(x - wx, z - BACK_) < 10 and k.empty(x, y, z):
                    k.set(x, y, z, 'water')

    # the pen it was done with leans on the box, and one can walk up that
    for i in range(0, 65):
        t = i / 64
        x, z, y = 104 - 28 * t, 81 - 9.6 * t, 1.2 + 13 * t
        for w in range(-2, 3):
            for v in range(-2, 2):
                if math.hypot(w, v + 0.5) <= 2.3:
                    k.soft(x, max(1, round(y + v)), z + w, 'green_concrete' if t < 0.06 or 0.93 < t else BLACK if t < 0.9 else 'light_gray_concrete')
    for x in range(76, 105):
        t = (104 - x) / 28
        half = round((1.2 + 13 * t + 1.6) * 2)
        for w in (-1, 0, 1):
            z = round(81 - 9.6 * t) + w
            y = half // 2
            k.air(x, y, z, x, y + 3, z).set(x, y - 1, z, BLACK)
            if half % 2:
                k.set(x, y, z, 'polished_blackstone_slab')
    k.fill(73, 14, 68, 78, 14, 72, PULP)
    # what is kept and what is written
    k.loot(a1 + 3, 35, MID + 2, 'west').loot(a3 - 7, 24, MID - 2, 'east', kind='barrel')
    k.set(a1 + 3, 35, MID + 4, LAMP)
    k.note(a2 - 5, 15, MID - 4, 'Six', 'There were six of them. Three were given faces and sown, one was eaten and one was spilt. That is five.',
           'We have looked at the sixth. It has looked at us. It has asked whether it is spring.', facing='south')
    k.note(a1 - 3, 35, MID, 'In the hair', 'It grows a hand a day when nobody looks. We cut it for them. The one in the middle likes it short.',
           'The one at the end has not woken yet. We go in and out on our toes.', facing='east')
    for x, z in ((a1 + 3, MID + 2), (a1 + 3, MID + 4), (a1 - 3, MID)):
        k.air(x, 36, z, x, 38, z)
    k.set(a1 + 3, 35, MID + 4, LAMP)
    sill(k, lambda x, z: max(abs(x - 52.5) / 54, abs(z - 41.5) / 43))
    k.finish(ground=PAINT)


# the snow globe

def snow_globe(c):
    k = Giant(c.build('windowsill_snow_globe', (88, 78, 88), 'a globe with winter in it that somebody brought home and put on the sill. It was turned over once and the flakes have hung in it ever since. The way in is a hole in its foot, past the works of the music box, and up there is a cottage as large as a cottage is'))
    seed(k, 'globe')
    C, D, Y, R, SNOW = 43, 43, 43, 29, 27
    WOOD, TRIM = {'dark_oak_planks': 6, 'stripped_dark_oak_wood': 1}, 'gold_block'
    # the foot, turned out of one piece, with a plate on it
    foot = [(1, 31), (3, 31), (4, 29.4), (7, 28.4), (13, 28), (15, 29), (17, 29.6), (18, 28.4), (19, 25)]
    for y in range(0, 20):
        r = lerp(foot, max(1, y))
        for x in range(88):
            for z in range(88):
                d = math.hypot(x - C, z - D)
                if d > r + 0.2:
                    continue
                if y == 0:
                    k.set(x, y, z, 'spruce_planks')
                elif d > r - 2.4 or y > 16:
                    k.set(x, y, z, TRIM if y in (3, 17) and d > r - 1 else WOOD)
                else:
                    k.set(x, y, z, 'air')
    for x in range(C - 16, C + 17):
        for y in range(6, 15):
            edge = abs(x - C) == 16 or y in (6, 14)
            for z in range(88 - 1, D, -1):
                if not k.empty(x, y, z):
                    k.set(x, y, z + 1 if edge else z, 'raw_gold_block' if edge else BLACK if words('WINTER', x - C, y - 8) else TRIM)
                    break
    # the glass
    for x in range(C - 30, C + 31):
        for y in range(18, 74):
            for z in range(D - 30, D + 31):
                q = math.dist((x, y, z), (C, Y, D))
                if R - 1.05 < q <= R and y > 18:
                    shine = abs(math.dist((x - C, y - Y, z - D), (-13, 16, 19)) - 6) < 1.6 and y > Y + 8 and x < C - 6 or math.dist((x - C, y - Y, z - D), (-19, 9, 19)) < 2.4
                    k.set(x, y, z, 'white_stained_glass' if shine else 'glass')
                elif q <= R - 1.05 and y > 18:
                    a = math.hypot(x - C, z - D)
                    top = SNOW + 1.7 * math.cos(a * 0.12) + 1.5 * math.sin(x * 0.23) * math.cos(z * 0.27) - 0.6
                    k.set(x, y, z, 'snow_block' if y <= top else 'air')
    ground = {}
    for x in range(C - 26, C + 27):
        for z in range(D - 26, D + 27):
            if math.hypot(x - C, z - D) < 23.4:
                ground[(x, z)] = max((y for y in range(19, 33) if k.name(x, y, z) == 'snow_block'), default=0)

    # the works in the foot: a drum with pins, a comb, a wheel or two and the key at the back
    for x in range(40, 63):
        for y in range(2, 14):
            for z in range(44, 57):
                d, a = math.hypot(y - 7.4, z - 50), math.atan2(y - 7.4, z - 50)
                if d <= 4.6:
                    k.set(x, y, z, TRIM if d > 3.4 or x in (40, 62) else 'raw_gold_block')
                elif d <= 5.6 and x % 2 and math.sin(a * 11 + x * 1.9) > 0.86:
                    k.set(x, y, z, 'iron_block')
    k.fill(39, 1, 49, 39, 7, 51, 'polished_andesite').fill(63, 1, 49, 63, 7, 51, 'polished_andesite').fill(38, 7, 50, 64, 7, 50, 'iron_block')
    for x in range(41, 62, 2):
        k.fill(x, 5, 57, x, 5, 61 - (x - 41) // 7, 'iron_block').set(x, 6, 57, 'iron_block')
    k.fill(40, 1, 59, 62, 4, 60, 'polished_andesite').fill(40, 1, 58, 62, 2, 61, 'polished_andesite')
    k.wheel(36, 8, 26, 6, 'x', TRIM, 'raw_gold_block', 'iron_block', teeth=12, tooth=TRIM).wheel(36, 8, 50, 5, 'x', 'waxed_copper_block', TRIM, 'iron_block', teeth=10, tooth='waxed_copper_block').fill(34, 8, 26, 38, 8, 26, 'iron_block').fill(37, 1, 26, 37, 8, 26, 'polished_andesite').fill(36, 7, 50, 40, 7, 50, 'iron_block')
    k.fill(C, 9, 8, C, 10, 18, 'iron_block').fill(C + 1, 9, 8, C + 1, 10, 18, 'iron_block')
    for s_ in (-1, 1):
        for i in range(40):
            a = TAU * i / 40
            for q in (3.2, 4.2):
                k.soft(C + 0.5 + s_ * 5 + q * math.cos(a), 9.5 + q * math.sin(a), 8, TRIM)
    for i in range(5):
        d = 26 + i
        for w in range(-2, 3):
            x, z = round(C + d * 0.6 - w * 0.8), round(D + d * 0.8 + w * 0.6)
            k.air(x, 1, z, x, 5 - (abs(w) == 2), z)
    for d in range(22, 33):
        for w in (-3, 3):
            x, z = round(C + d * 0.6 - w * 0.8), round(D + d * 0.8 + w * 0.6)
            if not k.empty(x, 3, z):
                k.fill(x, 1, z, x, 4, z, 'stripped_dark_oak_wood')

    # the cottage. The stair comes up in the corner of it
    X0, X1, Z0, Z1 = 33, 49, 32, 43
    G = max(ground[(x, z)] for x in range(X0, X1 + 1) for z in range(Z0, Z1 + 1) if (x, z) in ground)
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            k.fill(x, G - 2, z, x, G, z, 'snow_block').air(x, G + 1, z, x, G + 14, z)
    k.fill(X0, G, Z0, X1, G, Z1, 'spruce_planks')
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if x in (X0, X1) or z in (Z0, Z1):
                for y in range(G + 1, G + 6):
                    corner = x in (X0, X1) and z in (Z0, Z1)
                    k.set(x, y, z, 'spruce_log[axis=y]' if corner else 'stripped_spruce_log[axis=%s]' % ('z' if x in (X0, X1) else 'x') if y == G + 5 else 'spruce_planks' if y > G + 1 else 'cobblestone')
    k.gable(X0, Z0, X1, Z1, G + 6, 'quartz_stairs', 'spruce_planks', axis='x', over=1, ridge='snow_block')
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, Z1):
            k.set(x, G + 6, z, 'spruce_planks')
    k.air(C + 2, G + 1, Z1, C + 2, G + 2, Z1).door(C + 2, G + 1, Z1, 'south', 'spruce_door')
    for x in (X0 + 3, X0 + 4, X1 - 3, X1 - 2):
        k.fill(x, G + 2, Z1, x, G + 3, Z1, 'glass_pane')
    for z in (Z0 + 5, Z0 + 6):
        k.fill(X0, G + 2, z, X0, G + 3, z, 'glass_pane').fill(X1, G + 2, z, X1, G + 3, z, 'glass_pane')
    k.fill(X1 - 2, G + 1, Z0, X1 - 2, G + 13, Z0, 'cobblestone').set(X1 - 2, G + 14, Z0, 'campfire[lit=true]')
    twine(k, lambda y: (X0 + 4, Z0 + 4), 0.9, 3.0, 1, G + 0.5, 5.0, 0.4, 'spruce_slab', clear=3)
    k.fill(X0 + 4, 1, Z0 + 4, X0 + 4, G + 1, Z0 + 4, 'stripped_spruce_log[axis=y]').set(X0 + 4, G + 2, Z0 + 4, LAMP)
    k.set(X1 - 2, G + 1, Z0 + 1, 'smoker[facing=south]').set(X1 - 3, G + 1, Z0 + 1, 'crafting_table').bed(X1 - 2, G + 1, Z0 + 5, 'east', 'red').bed(X1 - 2, G + 1, Z0 + 7, 'east', 'white').set(X1 - 1, G + 1, Z0 + 6, 'barrel[facing=up]').set(X1 - 1, G + 2, Z0 + 6, LAMP)
    k.table(X0 + 8, G + 1, Z0 + 3, 3, 2, 'spruce', ('cake', '', 'candle[candles=3,lit=true]')).chair(X0 + 7, G + 1, Z0 + 4, 'east').chair(X0 + 11, G + 1, Z0 + 3, 'west').rug(X0 + 8, Z0 + 7, X0 + 12, Z0 + 9, G + 1, 'red', 'white')
    k.loot(X0 + 1, G + 1, Z1 - 1, 'north', kind='barrel')
    k.air(X1 - 1, G + 1, Z0 + 4, X1 - 1, G + 8, Z0 + 4).ladder(X1 - 1, Z0 + 4, G + 1, G + 6, 'west', None)
    k.loot(X0 + 3, G + 7, Z0 + 5, 'east').set(X0 + 3, G + 7, Z0 + 7, LAMP).set(X0 + 6, G + 7, Z0 + 4, 'white_wool').set(X0 + 7, G + 7, Z0 + 4, 'light_blue_wool').set(X0 + 9, G + 7, Z0 + 7, 'barrel[facing=up]')
    k.note(X0 + 6, G + 1, Z1 - 1, 'Kept', 'There is wood for one more evening. There has been wood for one more evening since we came.',
           'From the window one can see a very large green thing a long way off. We think it is summer.', facing='north')

    # and winter round it: firs, a pond, somebody made of snow, lamps along the path and the flakes that have not come down
    def lies(x, z):
        return ground.get((round(x), round(z)), 0)
    for x, z, h in ((26, 34, 15), (30, 27, 18), (38, 25, 12), (46, 25, 17), (54, 28, 14), (59, 35, 18), (61, 44, 12), (25, 44, 13), (57, 55, 15), (24, 51, 9), (50, 61, 10), (31, 60, 12)):
        y0 = lies(x, z)
        if not y0:
            continue
        k.fill(x, y0 + 1, z, x, y0 + h - 1, z, 'spruce_log[axis=y]')
        for y in range(3, h + 1):
            r = max(0.4, (h - y) * 0.36 + (0.9 if y % 3 == 0 else -0.2 if y % 3 == 2 else 0.4))
            for a in range(x - 6, x + 7):
                for b in range(z - 6, z + 7):
                    d = math.hypot(a - x, b - z)
                    if d <= r and math.dist((a, y0 + y, b), (C, Y, D)) < R - 1.8 and k.empty(a, y0 + y, b):
                        k.set(a, y0 + y, b, 'snow_block' if y % 3 == 0 and d > r - 1.1 and (a + b) % 2 else 'spruce_leaves[persistent=true]')
    for x in range(26, 41):
        for z in range(46, 60):
            if math.hypot((x - 34) / 6.4, (z - 52) / 4.6) < 1 and lies(x, z):
                y = lies(34, 52)
                k.air(x, y, z, x, y + 3, z).set(x, y - 1, z, 'packed_ice' if grain(x, 0, z, 2) > 0 else 'ice').set(x, y - 2, z, 'packed_ice')
    sx, sz = 54, 48
    y = lies(sx, sz)
    k.ball(sx, y + 2.4, sz, 2.7, 'snow_block').ball(sx, y + 6.2, sz, 2.0, 'snow_block').ball(sx, y + 9.0, sz, 1.5, 'snow_block').disc(sx, y + 10, sz, 2.0, 'black_wool').fill(sx - 1, y + 11, sz - 1, sx + 1, y + 12, sz + 1, 'black_wool')
    k.set(sx, y + 9, sz + 2, 'orange_terracotta').set(sx - 1, y + 10, sz + 1, BLACK).set(sx + 1, y + 10, sz + 1, BLACK).line((sx + 2, y + 6, sz), (sx + 5, y + 8, sz), 'spruce_fence').line((sx - 2, y + 6, sz), (sx - 5, y + 7, sz), 'spruce_fence').fill(sx - 1, y + 7, sz - 1, sx + 1, y + 7, sz + 1, 'red_wool')
    for x, z in ((C - 1, 47), (C + 5, 49), (C - 1, 54), (C + 5, 57)):
        if lies(x, z):
            k.lamp(x, lies(x, z) + 1, z, 3, 'spruce_fence', foot='cobblestone_wall')
    for z in range(Z1 + 1, 63):
        x = round(C + 2 + 1.2 * math.sin(z * 0.3))
        for w in (0, 1):
            if lies(x + w, z):
                k.set(x + w, lies(x + w, z), z, 'packed_mud' if (z + w) % 4 else 'snow_block')
    for i in range(120):
        q = [k.rng.uniform(-25, 25) for _ in range(3)]
        x, y, z = round(C + q[0]), round(Y + q[1]), round(D + q[2])
        if math.hypot(*q) < 25 and y > G + 6 and all(k.empty(x + a, y + b, z + e) for a in (-1, 0, 1) for b in (-1, 0, 1) for e in (-1, 0, 1)):
            k.set(x, y, z, 'snow_block' if i % 3 else 'white_wool')

    # it is cold round it
    k.note(66, 1, 74, 'Do not shake', 'It was turned over once, before the plant was bought. It has been snowing in there ever since and none of it has come down.',
           'It is always cold in front of it. The saucers nearest to it have ice on them.', facing='south')
    sill(k, lambda x, z: math.hypot(x - C, z - D) / 46)
    for x in range(88):
        for z in range(88):
            d = math.hypot(x - C, z - D)
            if d > 30 and k.name(x, 0, z) and k.empty(x, 1, z) and grain(x, 0, z, 4) > -0.5 + (d - 31) * 0.14:
                k.set(x, 0, z, 'snow_block' if grain(x, 1, z, 2) > -0.2 else 'packed_ice')
                if (x * 7 + z * 5) % 9 == 0:
                    k.set(x, 1, z, 'snow[layers=%d]' % (1 + (x + z) % 3))
    k.finish(ground=PAINT)
