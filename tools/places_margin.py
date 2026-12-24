"""The places of Margin, copy A4. It is a page somebody read with a pen in the hand, so all of this is what lies on a desk or what gets drawn beside paragraph four when the meeting goes on.

  margin_footnote       a foot with a note on it, and on the foot its twenty four pages
  margin_paperclip      a clip that still holds three sheets of somebody else's report. The lines of print are the windows
  margin_doodle         the doodle, stood up: a house, a sun, smoke that goes from one to the other and a figure larger than the house
  margin_clean_square   where paragraph five was cut out along the dotted line. The scissors are still in the paper
  margin_desk_post      the Division's camp in a pencil sharpener
  margin_review_floor   the page under review in its ring binder, under the lamp, with the way down in the third hole
  margin_mug            somebody's tea, gone cold on the report. It has a name on it and that has not helped
  margin_cradle         five steel balls on strings, to look at when the meeting goes on. It has gone on so long that one of them has stopped in the air
"""

import math

from places_giant import TAU, Giant, brick, cells, grain, inside, lerp, letters, pipe, pixels, rod, rounded, seed, smooth, turned, twine, winding  # noqa: F401

PAGE, LEAD, CRUST, CRUMB = 'cc:ruled_page', 'cc:pencil_shade', 'cc:ink_crust', 'cc:eraser_crumb'
WHITE, GREY, DARK, BIRO, RED, RULE = 'white_concrete', 'light_gray_concrete', 'gray_concrete', 'blue_concrete', 'red_concrete', 'light_blue_concrete'
GHOST = 'light_gray_stained_glass'
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
SHEET = {WHITE: 5, 'smooth_quartz': 1}


def draw(c):
    for place in (footnote, paperclip, doodle, clean_square, desk_post, review_floor, mug, cradle):
        place(c)


def desk(k, reach, margin=None, y=0):
    """The page it all lies on: a blue rule every eighth row, a red one down the side, crumbs where somebody rubbed something out."""
    k.ground(PAGE, reach, 6, y)
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            if k.name(x, y, z) == 'ruled_page':
                if margin is not None and x == margin:
                    k.set(x, y, z, RED)
                elif z % 8 == 3:
                    k.set(x, y, z, RULE)
                elif grain(x, 0, z, 1.6) > 0.84:
                    k.set(x, y, z, CRUMB)
                if k.empty(x, y + 1, z) and k.b.grid.get((x, y + 1, z)) is None and k.rng.random() < 0.004:
                    k.set(x, y + 1, z, k.rng.choice(['pink_carpet', 'white_carpet', 'light_gray_carpet']))
    return k


def stroke(k, points, r, block, wobble=0.0, soft=False):
    """A line drawn by hand in the air."""
    points = [tuple(p) for p in points]
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        n = max(2, int(math.dist(a, b) * 1.4))
        for j in range(n + 1):
            t = j / n
            p = [a[q] + (b[q] - a[q]) * t for q in range(3)]
            w = wobble * math.sin(j * 0.21 + i * 1.7 + a[0])
            c = (p[0] + w * 0.6, p[1] + w * 0.6, p[2])
            for x in range(math.floor(c[0] - r), math.ceil(c[0] + r) + 1):
                for y in range(max(0, math.floor(c[1] - r)), math.ceil(c[1] + r) + 1):
                    for z in range(math.floor(c[2] - r), math.ceil(c[2] + r) + 1):
                        if math.dist((x, y, z), c) <= r:
                            (k.soft if soft else k.set)(x, y, z, block)
    return k


# the footnote

def footnote(c):
    k = Giant(c.build('margin_footnote', (68, 80, 104), 'the tallest footnote anyone wrote: a foot, because somebody had been told to put a note on one, and on the foot the twenty four pages it went on for'))
    S, X = 1.25, 32
    wide = [(5, 0.5), (7, 5), (12, 8), (20, 8.6), (30, 8.8), (40, 10.2), (48, 11.8), (54, 12), (58, 11.4), (62, 9)]
    high = [(5, 0.5), (7, 8), (12, 12.5), (18, 21), (24, 25), (30, 21), (38, 15.5), (46, 11.5), (54, 8.4), (58, 7), (62, 5)]
    mid = [(5, 0), (30, 0.5), (45, -0.5), (58, -1.4), (62, -1.6)]
    TOES = [((-9.6, 4.8, 55), (-10.4, 4.7, 66.4), 4.7), ((-2.4, 3.8, 57), (-2.6, 3.7, 68.6), 3.5), ((3.4, 3.6, 56), (3.8, 3.5, 66.2), 3.25), ((8.8, 3.4, 54), (9.6, 3.3, 62.6), 3.05), ((13.0, 3.2, 50), (14.8, 3.1, 57.4), 3.0)]
    CUT = 30

    def flesh(x, y, z):
        """Below 0 inside the foot, in blocks."""
        u, v, w = (x - X) / S, y / S, z / S
        best = 9.0
        if 5 < w < 62:
            a, h = lerp(wide, w), lerp(high, w)
            best = ((abs(u - lerp(mid, w)) / a) ** 2.6 + (max(0, v) / h) ** 2.3) ** 0.42 - 1
            best *= min(a, h)
        if v > 10:
            best = min(best, math.hypot(u, w - 20) - 8.6)
        for s in (-1, 1):
            best = min(best, math.dist((u, v, w), (s * 7.6, 15.5, 21)) - 3.2)
        for a, b, r in TOES:
            best = min(best, rod((u, v, w), a, b, r))
        if y <= 6:
            # The arch of it, on the side of the large toe.
            hole = max(math.hypot((w - 37) / 10.5, (v + 0.3) / 3.7) - 1, (u + 2.5) / 4)
            best = max(best, -hole * 3.4)
        return best * S
    box = (12, 0, 4, 54, CUT, 92)
    body = [p for p in cells(box, lambda x, y, z: flesh(x, y, z) <= 0)]

    def skin(p):
        x, y, z = p
        g = grain(x, y, z, 1.5)
        if (x + y * 2 + z) % 7 == 0 and (y < 7 and z < 74 or x < X - 8 and y < 20):
            return GREY
        return 'pink_terracotta' if z > 78 and g > 0.62 and y < 6 else 'white_terracotta'
    for p in body:
        k.set(*p, skin(p))
    # A nail on every toe is a window.
    for a, b, r in TOES:
        ex, ey, ez = X + b[0] * S, b[1] * S, b[2] * S
        for p in body:
            u, v, w = (p[0] - ex) / (r * S), (p[1] - ey) / (r * S), (p[2] - ez) / (r * S)
            if v > 0.2 and abs(u) < 0.62 and -0.35 < w < 1.0 and flesh(*p) > -1.3:
                k.set(*p, 'white_stained_glass' if w > 0.72 else 'pink_stained_glass')
    # What is inside: a hall, five small rooms, a heel and a floor over it.
    inner = [p for p in body if flesh(*p) < -2.1 and p[1] > 0]
    for p in inner:
        k.set(*p, 'birch_planks' if p[1] == 12 and p[2] < 62 else 'air')
    for a, b, r in TOES:
        for p in cells((12, 1, 60, 54, 12, 90), lambda x, y, z: rod(((x - X) / S, y / S, (z) / S), (a[0], a[1], a[2] - 5), b, r) * S < -1.5):
            k.set(*p, 'air')
    for p in body:
        if p[1] == 0 and flesh(p[0], 2, p[2]) < -1:
            k.set(*p, 'birch_planks' if p[2] < 68 else 'pink_wool')
    k.fill(X - 3, 12, 56, X + 9, 12, 61, 'air').fill(X - 8, 13, 55, X + 10, 13, 55, 'birch_fence')
    for x in range(X - 14, X + 15):
        if k.empty(x, 12, 55):
            k.unset(x, 13, 55, x, 13, 55)

    # In by the arch, or by a door in the heel where the plaster has come off.
    k.air(14, 1, 43, 24, 3, 48)
    k.air(X - 1, 1, 4, X + 1, 3, 13).fill(X - 1, 0, 6, X + 1, 0, 12, 'birch_planks')
    for p in body:
        x, y, z = p
        if 3 < y < 12 and flesh(*p) > -1.3 and z < 24 and abs(x - X - 5) < 9 and (y - 7.5) ** 2 < 16:
            k.set(*p, 'light_gray_wool' if abs(x - X - 5) < 3 and abs(y - 7.5) < 2.6 else 'terracotta' if (x + y) % 3 else 'brown_terracotta')

    # the pages: twenty four, each a little off the one below
    PZ, y = 25, CUT
    tops = []
    for i in range(24):
        ox, oz = round(1.7 * math.sin(i * 1.9)), round(1.6 * math.cos(i * 1.3))
        thick = 2 if i % 2 else 1
        w = 9
        for x in range(X - 15, X + 16):
            for z in range(PZ - 15, PZ + 16):
                if z < 0:
                    continue
                u, v = x - X - ox, z - PZ - oz
                if abs(u) <= w and abs(v) <= w + 1.4:
                    edge = abs(u) > w - 1.2 or abs(v) > w + 0.2
                    for q in range(thick):
                        k.set(x, y + q, z, GREY if q == 0 and thick == 2 else RED if u == -w + 3 else WHITE if edge or round(v) % 3 else RULE)
        y += thick
        tops.append(y - 1)
    top = y - 1
    floors = [CUT + 1, tops[6], tops[12], tops[18]]
    for i, f in enumerate(floors):
        ceil = (floors + [top])[i + 1]
        k.air(X - 6, f + 1, PZ - 6, X + 6, ceil - 2, PZ + 6).fill(X - 6, f, PZ - 6, X + 6, f, PZ + 6, 'birch_planks')
        for s in (-1, 1):
            for w in range(-4, 5, 2):
                for d in range(7, 16):
                    for h in (f + 2, f + 3):
                        for q in ((X + s * d, h, PZ + w), (X + w, h, PZ + s * d)):
                            if q[2] >= 0 and not k.empty(*q):
                                k.set(*q, 'white_stained_glass')
        k.lamps(ceil - 2, (X - 4, PZ - 4), (X + 4, PZ + 4), (X + 4, PZ - 4), (X - 4, PZ + 4))
    # Up through all of it. Every page has something of its own to read or to sleep on.
    k.fill(X - 2, 12, PZ - 2, X + 2, 12, PZ + 2, 'birch_planks')
    k.spiral(X, 48, 1, 12, 'birch_slab', 'stripped_birch_log[axis=y]', r=2, turn=0.25)
    k.spiral(X, PZ, 13, top, 'birch_slab', 'stripped_birch_log[axis=y]', r=2, turn=((top - 12) / 4 - 0.25) % 1)
    f = floors[0]
    k.shelves(X - 2, f + 1, PZ - 6, 'south', 5, 3).desk(X - 5, f + 1, PZ + 2, 'east', 3, 'birch').set(X + 6, f + 1, PZ - 3, 'lectern[facing=west]').set(X + 6, f + 1, PZ + 3, 'lectern[facing=west]')
    f = floors[1]
    k.set(X - 6, f + 1, PZ - 2, 'lectern[facing=east]').set(X - 6, f + 1, PZ + 2, 'lectern[facing=east]').bed(X + 5, f + 1, PZ - 5, 'east', 'white').set(X + 6, f + 1, PZ - 4, 'barrel[facing=up]').shelves(X, f + 1, PZ + 6, 'north', 5, 3)
    f = floors[2]
    for i in range(5):
        k.fill(X - 6, f + 1, PZ - 4 + i, X - 6 + (i % 2), f + 1 + (i * 7) % 4, PZ - 4 + i, WHITE if i % 2 else 'white_wool')
    k.set(X + 5, f + 1, PZ + 5, 'barrel[facing=up]').set(X + 6, f + 1, PZ + 5, 'barrel[facing=west]').set(X + 5, f + 2, PZ + 5, 'candle[candles=3,lit=true]').set(X + 5, f + 1, PZ - 5, 'cartography_table')
    f = floors[3]
    k.set(X, f + 1, PZ - 6, 'lectern[facing=south]').set(X - 5, f + 1, PZ + 5, 'white_wool').set(X - 4, f + 1, PZ + 5, 'white_wool').set(X - 5, f + 2, PZ + 5, 'white_wool')
    # The last page, and an arrow, because it says: see above.
    k.fill(X - 1, top + 1, PZ - 7, X + 1, top + 8, PZ - 6, RED)
    for i in range(5):
        k.fill(X - 4 + i, top + 8 + i, PZ - 7, X + 4 - i, top + 8 + i, PZ - 6, RED)
    for x in range(X - 13, X + 14):
        for z in range(PZ - 13, PZ + 14):
            if z >= 0 and not k.empty(x, top, z) and k.empty(x, top + 1, z) and any(k.empty(x + a, top, z + b) and max(abs(x + a - X), abs(z + b - PZ)) > 4 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                k.set(x, top + 1, z, 'birch_fence')

    # the rooms in the foot
    k.table(X + 3, 1, 36, 2, 3, 'birch', ('cake', 'candle[candles=3,lit=true]')).bench(X + 6, 1, 36, 'west', 3, 'birch_stairs').shelves(X + 9, 1, 28, 'west', 5, 3)
    k.set(X - 4, 1, 20, 'smoker[facing=east,lit=true]').set(X - 4, 1, 21, 'barrel[facing=up]').set(X - 4, 1, 22, 'cauldron').set(X + 5, 1, 19, 'crafting_table').set(X + 5, 1, 20, 'barrel[facing=up]').set(X + 5, 2, 20, LAMP)
    for i, (a, b, r) in enumerate(TOES):
        bx, bz = round(X + b[0] * S), round(b[2] * S) - (0 if i else 1)
        if i in (0, 2, 4):
            k.bed(bx, 1, bz, 'south', ('pink', 'white', 'red', 'white', 'light_blue')[i])
        else:
            k.set(bx, 1, bz + 1, 'barrel[facing=up]').set(bx, 2, bz + 1, 'candle[candles=2,lit=true]')
        k.set(bx, 4, round(a[2] * S) + 3, 'light[level=12]')
    k.lamps(10, (X - 5, 40), (X + 5, 44), (X - 3, 58), (X, 24), (X + 6, 58)).lamps(22, (X - 4, 36), (X + 4, 40))
    k.crates(X - 5, 13, 40, 5, ('barrel[facing=up]', 'white_wool', 'birch_planks')).set(X + 6, 13, 36, 'white_wool').set(X + 6, 13, 37, 'white_wool').set(X + 5, 13, 37, 'pink_carpet')

    # the note: a label on a string, tied to the large toe
    tx, tz = X - 13, 76
    for p in cells((8, 0, 72, 34, 14, 82), lambda x, y, z: abs(z - tz) < 1 and 0 < rod(((x - X) / S, y / S, z / S), *TOES[0]) * S < 1.3):
        k.set(*p, 'brown_wool')
    for q in smooth([(X - 13, 12.6, tz), (X - 15, 13, 82), (X - 18, 10, 89), (X - 18, 9, 93)], 14):
        k.set(round(q[0]), round(q[1]), round(q[2]), 'brown_wool')
    lx, lz = 14, 94
    for y in range(0, 15):
        cut = max(0, y - 11)
        k.fill(lx - 9 + cut, y, lz, lx + 13 - cut, y, lz + 1, 'birch_planks')
    k.air(lx - 3, 12, lz, lx - 3, 12, lz + 1).fill(lx - 8, 1, lz + 1, lx + 12, 1, lz + 1, RED).fill(lx - 8, 1, lz + 1, lx - 8, 10, lz + 1, RED).fill(lx + 12, 1, lz + 1, lx + 12, 10, lz + 1, RED)
    k.print_('NOTE', lx, 3, lz + 2, 'south', BIRO).print_('1', lx + 9, 7, lz + 2, 'south', RED)
    desk(k, lambda x, z: max(abs(x - 33.5) / 34.5, abs(z - 51.5) / 52.5), margin=6)
    for x, z in ((8, 60), (56, 74), (56, 30), (9, 20), (40, 96)):
        k.lamp(x, 1, z, 4, 'birch_fence', foot='birch_fence')
    k.loot(X, top + 1, PZ - 5, 'south').loot(X - 6, floors[2] + 1, PZ + 2, 'east', kind='barrel').loot(round(X + TOES[1][1][0] * S), 1, round(TOES[1][1][2] * S), 'north', kind='barrel')
    k.note(X + 3, 1, 52, 'Footnote 1', 'It said to see the appendix. We went to the appendix. It said to see the footnote.',
           'There are twenty four pages of this. We have read every one and it all says the same in different words.', facing='south')
    k.note(X + 3, top + 1, PZ + 3, 'Footnote 24', 'The last page is a single line. It says: see above.',
           'We went up to see above. This is above.', facing='north')
    k.finish(ground=PAGE)


# the paperclip

def paperclip(c):
    k = Giant(c.build('margin_paperclip', (62, 76, 46), 'a clip that went on holding a stack after the stack was gone. The three sheets in it are from some other report and do not refer to this one. Page three is missing a corner and page four is missing its point'))
    SH = [(14, 7, 54, 54, 0.0), (22, 9, 56, 58, 1.9), (30, 6, 53, 56, 3.6)]

    def bend(x, i):
        return round(SH[i][0] + 1.2 * math.sin(x * 0.075 + SH[i][4]))
    # Three sheets on their edges. A word is a row of black, and every third word is a window.
    for i, (z0, x0, x1, h, _) in enumerate(SH):
        seed(k, 'sheet%d' % i)
        for x in range(x0, x1 + 1):
            z = bend(x, i)
            for y in range(0, h + 1):
                k.set(x, y, z, RED if x == x0 + 5 else WHITE if y % 9 or i else 'white_wool').set(x, y, z + 1, WHITE if y % 9 else RULE)
        for n, y in enumerate(range(h - 9, 3, -4)):
            x = x0 + 8 + (4 if n % 5 == 0 else 0)
            while x < x1 - 5:
                w = k.rng.randint(2, 7)
                if n % 5 == 4 and x > x0 + 24:
                    break
                what = 'white_stained_glass' if k.rng.random() < 0.34 else 'black_concrete'
                for q in range(x, min(x1 - 3, x + w)):
                    z = bend(q, i)
                    for d in (0, 1):
                        k.set(q, y, z + d, what).set(q, y + 1, z + d, what)
                x += w + 2
    for i, t in enumerate(('3', '4', '5')):
        z = bend(SH[i][2] - 5, i)
        k.print_(t, SH[i][2] - 5, SH[i][3] - 6, z - 1, 'north', BIRO)
    # The corner of the first is folded down, which makes a place to sit.
    z0, x0, x1, h, _ = SH[0]
    for i in range(13):
        for j in range(13 - i):
            x, y = x0 + i, h - j
            for d in (-1, 0, 1):
                k.set(x, y, bend(x, 0) + d, 'air')
    for i in range(14):
        k.fill(x0 + i, h - 13 + i, bend(x0 + i, 0) - 4 + 1, x0 + i, h - 13 + i, bend(x0 + i, 0), SHEET)
    # Floors between them, five and a roof to walk along the edges of.
    F = [0, 9, 18, 27, 36, 45]
    for f in F[1:]:
        for x in range(10, 53):
            k.fill(x, f, bend(x, 0) + 2, x, f, bend(x, 1) - 1, 'birch_planks').fill(x, f, bend(x, 1) + 2, x, f, bend(x, 2) - 1, 'spruce_planks')
    for f in F[:-1]:
        for z in range(16, 33):
            for x in (10, 52):
                if z not in (bend(x, 1), bend(x, 1) + 1) and bend(x, 0) + 1 < z < bend(x, 2):
                    k.fill(x, f + 1, z, x, f + 1, z, 'birch_fence')
    for z in range(16, 33):
        for x in (10, 52):
            if bend(x, 0) + 1 < z < bend(x, 2) and z not in (bend(x, 1), bend(x, 1) + 1):
                k.set(x, 46, z, 'birch_fence')
    # A punch went through the lot, twice, and somebody small has been using the holes as doors.
    for f in F:
        for cx in (18, 44):
            for x in range(cx - 3, cx + 4):
                z = bend(x, 1)
                for y in range(f + 1, f + 6):
                    if math.hypot(x - cx, y - f - 2.8) < 2.7:
                        k.air(x, y, z, x, y, z + 1)
    for cx in (18, 44):
        for i in (0, 2):
            for x in range(cx - 3, cx + 4):
                z = bend(x, i)
                for y in range(1, 6):
                    if math.hypot(x - cx, y - 2.8) < 2.7:
                        k.air(x, y, z, x, y, z + 1)
    # Stairs from floor to floor, first in front and then behind.
    for n, f in enumerate(F[:-1]):
        back = n % 2
        x = 24 if back else 38
        z = bend(x, 1) + 2 if back else bend(x, 1) - 1
        if back:
            for i in range(9):
                k.air(x + i, f + i + 2, z, x + i, f + 12, z + 1).fill(x + i, f + 1 + i, z, x + i, f + 1 + i, z + 1, 'spruce_stairs[facing=east]')
                k.fill(x + i, f + i, z, x + i, f + i, z + 1, 'spruce_planks') if i else None
        else:
            for i in range(9):
                k.air(x - i, f + i + 2, z - 1, x - i, f + 12, z).fill(x - i, f + 1 + i, z - 1, x - i, f + 1 + i, z, 'birch_stairs[facing=west]')
                k.fill(x - i, f + i, z - 1, x - i, f + i, z, 'birch_planks') if i else None
    # A ladder from the top floor to the upper edge of page four.
    x = 14
    z = bend(x, 1)
    k.ladder(x, z - 1, 46, 58, 'north', None).air(x, 59, z - 1, x, 61, z + 1)

    # the clip: one wire, bent three times
    def wire(points, r=1.75):
        for p in smooth(points, 12):
            for x in range(math.floor(p[0] - r), math.ceil(p[0] + r) + 1):
                for y in range(max(1, math.floor(p[1] - r)), math.ceil(p[1] + r) + 1):
                    for z in range(math.floor(p[2] - r), math.ceil(p[2] + r) + 1):
                        if math.dist((x, y, z), p) <= r and 0 <= z < 46:
                            k.set(x, y, z, 'iron_block' if (x + y) % 9 else 'smooth_quartz')

    def half(cx, y, r, z0, z1, up):
        return [(cx - r * math.cos(math.pi * i / 8), y + (1 if up else -1) * r * math.sin(math.pi * i / 8), z0 + (z1 - z0) * i / 8) for i in range(9)]
    fz, bz = 10.5, 34.5
    small = half(33, 25, 5.5, fz, fz, False)
    wire([(38.5, 47, fz), (38.5, 40, fz), (38.5, 32, fz)] + small[::-1] + [(27.5, 34, fz), (27.5, 46, fz), (27.5, 56, fz)])
    over = half(35, 60, 7.5, fz, bz, True)
    wire([(27.5, 54, fz)] + over + [(42.5, 54, bz)])
    large = half(33, 18, 9.5, bz, bz, False)
    wire([(42.5, 56, bz), (42.5, 40, bz), (42.5, 26, bz)] + large[::-1] + [(23.5, 26, bz), (23.5, 40, bz), (23.5, 53, bz)])
    # what other people kept in it
    k.table(20, 1, 18, 3, 1, 'birch', ('candle[candles=3,lit=true]', '', 'white_carpet')).set(26, 1, 18, 'lectern[facing=west]')
    for f, x, what in ((0, 30, 'barrel[facing=up]'), (9, 15, 'barrel[facing=up]'), (18, 47, 'cartography_table'), (27, 14, 'loom[facing=south]'), (36, 46, 'barrel[facing=up]')):
        k.set(x, f + 1, bend(x, 0) + 2, what)
    for i in range(5):
        k.shelves(44 + (i % 2) * 3, F[i] + 1, bend(45, 2) - 1, 'north', 4, 3) if i % 2 == 0 else None
    # Page four is a chart. It goes up and then it stops being about anything.
    for i, h in enumerate((1, 2, 2, 3, 4, 1)):
        x = 30 + i * 2
        k.fill(x, 28, bend(x, 1) + 2, x, 27 + h, bend(x, 1) + 2, (RED, BIRO, 'yellow_concrete', 'lime_concrete', 'orange_concrete', DARK)[i])
    k.bed(13, 37, bend(13, 1) + 3, 'west', 'white').bed(13, 37, bend(13, 1) + 5, 'west', 'light_gray').set(48, 37, bend(48, 2) - 1, 'white_wool').set(47, 37, bend(47, 2) - 1, 'white_wool').set(48, 38, bend(48, 2) - 1, 'white_wool')
    for f in F:
        for x in (15, 30, 47):
            k.set(x, f + 7, bend(x, 0) + 4, 'lantern[hanging=true]') if f < 45 else None
            k.set(x + 3, f + 7, bend(x + 3, 1) + 4, 'lantern[hanging=true]') if f < 45 else None
            if f < 45:
                k.set(x, f + 8, bend(x, 0) + 4, CHAIN).set(x + 3, f + 8, bend(x + 3, 1) + 4, CHAIN)
    # Somebody else's paper lies about.
    seed(k, 'loose')
    for x, z, w, d in ((8, 5, 7, 5), (44, 4, 6, 4), (30, 40, 8, 4), (6, 38, 5, 5)):
        k.fill(x, 1, z, x + w, 1, z + d, 'white_carpet')
        k.fill(x + 1, 1, z + 1, x + w - 1, 1, z + 1, 'light_gray_carpet')
    desk(k, lambda x, z: max(abs(x - 30.5) / 31.5, abs(z - 22.5) / 23.5), margin=4)
    for x, z in ((8, 10), (54, 8), (55, 38), (5, 32)):
        k.lamp(x, 1, z, 4, 'birch_fence', foot='birch_fence')
    k.stand(30, 1, 5, yaw=180, look='foolscap')
    # A marker hangs down from the top of the wire to the edge of the page, as wide as a foot is long.
    x = 35
    k.fill(x, 59, 22, x, 69, 23, 'red_wool').fill(x - 1, 69, 21, x + 2, 69, 24, 'iron_block').air(x - 1, 69, 22, x - 1, 72, 22).ladder(x - 1, 22, 59, 69, 'west', None)
    k.loot(x + 1, 70, 23, 'west').loot(12, 28, bend(12, 0) + 2, 'south', kind='barrel')
    k.note(33, 1, 18, 'Clipped Together', 'We found it holding nothing. We checked the stack for something to hold and the stack was not ours.',
           'Page 3 of 9 says: as discussed. Nobody remembers discussing it.', facing='south')
    k.note(40, 46, bend(40, 1) + 3, 'Page 5 of 9', 'It says that the way on is over the top and that somebody ought to have a look at it.',
           'That is the only useful line in the report. We looked. It is a wire and it is as wide as a person.', facing='south')
    k.finish(ground=PAGE)


# the doodle

def doodle(c):
    k = Giant(c.build('margin_doodle', (106, 78, 66), 'the doodle itself, stood up: a house with smoke, a sun and a figure that is bigger than the house, all in biro and none of it joined up properly. The smoke goes all the way to the sun, which is how it was drawn'))
    seed(k, 'biro')
    LINE = {BIRO: 5, 'lapis_block': 1}
    # the house. Its walls are paper and its corners are where two lines meant to meet.
    X0, X1, Z0, Z1, H = 40, 70, 12, 34, 22
    mid = (X0 + X1) // 2
    k.fill(X0, 0, Z0, X1, 0, Z1, 'birch_planks')
    k.fill(X0, 1, Z0, X1, H, Z1, WHITE).air(X0 + 2, 1, Z0 + 2, X1 - 2, H, Z1 - 2)
    for x in range(X0 - 2, X1 + 3):
        top = H + 17 - abs(x - mid) * 17 / 17
        for z in range(Z0, Z1 + 1):
            for y in range(H + 1, round(top) + 1):
                k.set(x, y, z, WHITE if z in (Z0, Z0 + 1, Z1 - 1, Z1) or y > top - 2 else 'air')
            if k.empty(x, round(top), z):
                k.set(x, round(top), z, WHITE)
        # The roof is coloured in, more or less, with a crayon.
        for z in range(Z0 - 1, Z1 + 2):
            if (x + z * 2) % 11 not in (0, 1) and top >= H:
                k.set(x, round(top) + 1, z, RED if (x + z) % 3 else 'red_terracotta')
    k.fill(X0 + 2, 11, Z0 + 2, X1 - 2, 11, Z1 - 2, 'birch_planks').fill(X0 + 2, H, Z0 + 2, X1 - 2, H, Z1 - 2, 'spruce_planks')
    zf = Z1 + 1
    corners = [((X0 - 1, 0, zf), (X0 - 1, H + 2.5, zf)), ((X1 + 1, 1, zf), (X1 + 0.4, H + 3, zf)), ((X0 - 4, H + 0.6, zf), (X1 + 3, H, zf)), ((X0 - 4, H - 1.4, zf), (mid + 1.5, H + 19, zf)), ((X1 + 4.6, H - 2, zf), (mid - 1.4, H + 18.6, zf))]
    for a, b in corners:
        stroke(k, [a, b], 0.95, LINE, 0.7)
    zb = Z0 - 1
    for a, b in corners:
        stroke(k, [(a[0], a[1], zb), (b[0], b[1], zb)], 0.95, LINE, 0.6)
    for x, y in ((X0 - 1, 1), (X1 + 1, 1)):
        stroke(k, [(x, y, zb), (x, y, zf + 2)], 0.7, LINE, 0.4)
    # On the sides somebody began something else in pencil. It is faint until one goes near.
    for x in (X0 - 1, X1 + 1):
        stroke(k, [(x, 1, 24), (x, 7, 23.4), (x, 11, 24)], 0.5, GHOST)
        for i in range(24):
            a = TAU * i / 24
            r = 3.4 + 1.5 * abs(math.sin(a * 2.5))
            k.set(x, 14.5 + r * math.sin(a), 24 + r * math.cos(a), GHOST)
        stroke(k, [(x, 4, 24), (x, 7, 28), (x, 5, 29), (x, 3.6, 24)], 0.5, GHOST)
    # A door with no road to it, a knob drawn far too large and two windows with a cross in each.
    k.air(mid - 3, 1, Z1 - 1, mid + 2, 8, Z1).fill(mid - 3, 0, Z1 - 1, mid + 2, 0, Z1 + 1, 'birch_planks')
    k.air(mid - 3, 1, zf, mid + 2, 8, zf)
    stroke(k, [(mid - 4, 0, zf), (mid - 4.4, 9.6, zf), (mid + 3.4, 9, zf), (mid + 3, 0, zf)], 0.9, LINE, 0.3)
    k.fill(mid + 1, 1, Z1 + 2, mid + 2, 7, Z1 + 5, 'stripped_birch_wood[axis=y]').ball(mid + 0.4, 4, Z1 + 5, 1.2, 'yellow_concrete')
    for wx in (X0 + 6, X1 - 6):
        for wy, r in ((7, 3), (16, 3)):
            for z in (Z0, Z0 + 1, Z1 - 1, Z1):
                k.fill(wx - r, wy - r + 1, z, wx + r, wy + r, z, 'glass' if z in (Z0, Z1) else 'air')
            for z in (Z0, Z1):
                k.fill(wx, wy - r + 1, z, wx, wy + r, z, BIRO).fill(wx - r, wy, z, wx + r, wy, z, BIRO)
            for z in (zb, zf):
                stroke(k, [(wx - r - 1, wy - r - 0.6, z), (wx - r - 0.7, wy + r + 1.6, z), (wx + r + 1.4, wy + r + 1, z), (wx + r + 1, wy - r, z), (wx - r - 1.8, wy - r + 0.3, z)], 0.6, LINE, 0.2)
    for z in (Z0, Z1):
        for x in range(mid - 3, mid + 4):
            for y in range(H + 4, H + 11):
                if math.hypot(x - mid, y - H - 7) < 3.2:
                    k.set(x, y, z, 'yellow_stained_glass').set(x, y, z + (1 if z == Z0 else -1), 'air')
    # Rooms: what somebody bored could think of a house having.
    k.flight(X0 + 4, 1, Z0 + 5, 'east', 11, 3, 'birch_stairs', under='birch_planks').flight(X1 - 4, 12, Z0 + 7, 'west', 11, 3, 'spruce_stairs', under='birch_planks')
    k.table(mid + 2, 1, Z0 + 13, 4, 2, 'birch', ('cake', '', 'candle[candles=3,lit=true]')).bench(mid + 2, 1, Z0 + 15, 'north', 4, 'birch_stairs').set(X1 - 3, 1, Z0 + 3, 'smoker[facing=west,lit=true]').set(X1 - 3, 1, Z0 + 4, 'barrel[facing=up]').set(X1 - 3, 1, Z0 + 5, 'cauldron')
    k.shelves(X0 + 2, 1, Z1 - 8, 'east', 4, 3).bed(X1 - 4, 12, Z1 - 5, 'east', 'red').bed(X1 - 4, 12, Z1 - 8, 'east', 'yellow').set(X1 - 2, 12, Z1 - 6, 'barrel[facing=up]').set(X1 - 2, 13, Z1 - 6, LAMP).desk(X0 + 6, 12, Z1 - 4, 'north', 3, 'birch').set(X0 + 2, 12, Z1 - 9, 'loom[facing=east]')
    k.lamps(9, (X0 + 7, Z0 + 14), (X1 - 7, Z0 + 14), (mid, Z0 + 9)).lamps(20, (X0 + 7, Z0 + 15), (X1 - 7, Z0 + 15), (mid, Z0 + 4)).lamps(H + 9, (mid - 5, Z0 + 11), (mid + 5, Z0 + 11))
    k.crates(X0 + 5, H + 1, Z1 - 5, 5, ('barrel[facing=up]', 'white_wool', 'birch_planks'))

    # the chimney and the smoke, which is one line that goes round and round until it is at the sun
    cx, cz = X1 - 7, 23
    base = H + 6
    k.fill(cx - 3, base, cz - 3, cx + 3, H + 17, cz + 3, WHITE).air(cx - 1, H + 1, cz - 1, cx + 1, H + 19, cz + 1)
    for dx, dz in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        stroke(k, [(cx + dx, base, cz + dz), (cx + dx + 0.4, H + 18.6, cz + dz)], 0.7, LINE, 0.3)
    k.fill(cx - 3, H + 17, cz - 3, cx + 3, H + 17, cz + 3, BIRO).air(cx - 1, H + 17, cz - 1, cx + 1, H + 17, cz + 1)
    k.fill(cx - 1, H + 1, cz - 2, cx + 1, H + 16, cz - 2, WHITE).ladder(cx, cz - 1, H + 1, H + 17, 'south', None).fill(cx - 2, H, cz - 2, cx + 2, H, cz + 2, 'spruce_planks').air(cx - 1, H + 1, cz + 2, cx + 1, H + 3, cz + 5)
    sun = (92, 62, 23)
    y = H + 18.0
    path = []
    turns, r0 = 2.25, 6.5
    for i in range(int(turns * 40) + 1):
        t = i / (turns * 40)
        a = -math.pi / 2 + t * turns * TAU
        r = r0 + 2.4 * t
        px, pz = cx + (sun[0] - 19 - cx) * t * t + r * math.cos(a), cz + r * math.sin(a)
        path.append((px, y + (sun[1] - 5 - y) * t, pz))
    path = [(cx, y - 0.2, cz - 2.5), (cx, y, cz - 4.5)] + path + [(sun[0] - 9, sun[1] - 5, sun[2])]
    last = None
    for p in smooth(path, 5):
        for x in range(math.floor(p[0]) - 2, math.floor(p[0]) + 4):
            for z in range(math.floor(p[2]) - 2, math.floor(p[2]) + 4):
                d = math.hypot(x - p[0], z - p[2])
                if d < 1.75:
                    f = p[1]
                    q = math.floor(f)
                    if k.name(x, q + 1, z) in (None, '') or k.empty(x, q + 1, z):
                        k.soft(x, q, z, GREY if d > 1.2 else 'white_wool')
                        if f - q > 0.5:
                            k.soft(x, q + 1, z, 'smooth_quartz_slab[type=bottom]')
    # the sun, which has a face, a door and a very good floor
    SUN = 'yellow_concrete'
    disc = cells((sun[0] - 9, sun[1] - 9, sun[2] - 5, min(105, sun[0] + 9), sun[1] + 9, sun[2] + 5), lambda x, y, z: math.hypot(x - sun[0], y - sun[1]) <= 8.4 and abs(z - sun[2]) <= 4)
    for p in disc:
        r = math.hypot(p[0] - sun[0], p[1] - sun[1])
        k.set(*p, 'orange_concrete' if r > 7.6 and abs(p[2] - sun[2]) > 3 else SUN if r > 7 or abs(p[2] - sun[2]) > 3 else 'birch_planks' if p[1] == sun[1] - 5 else SUN if p[1] < sun[1] - 5 else 'air')
    for z in (sun[2] - 4, sun[2] + 4):
        for ex in (-3, 3):
            k.fill(sun[0] + ex - 1, sun[1] + 1, z, sun[0] + ex, sun[1] + 3, z, 'glass')
        for i in range(-4, 5):
            k.set(sun[0] + i, sun[1] - 3 + round(abs(i) ** 1.6 * 0.22), z, BIRO)
    k.air(sun[0] - 10, sun[1] - 4, sun[2] - 1, sun[0] - 6, sun[1] - 2, sun[2] + 1).fill(sun[0] - 9, sun[1] - 5, sun[2] - 1, sun[0] - 7, sun[1] - 5, sun[2] + 1, 'birch_planks')
    for i in range(10):
        a = TAU * i / 10 + 0.31
        if abs(math.cos(a) + 1) < 0.12:
            continue
        g = 8.9
        a0, a1 = (sun[0] + g * math.cos(a), sun[1] + g * math.sin(a), sun[2]), (sun[0] + (g + 3.6) * math.cos(a + 0.06), sun[1] + (g + 3.6) * math.sin(a + 0.06), sun[2])
        stroke(k, [a0, a1], 0.95, 'orange_concrete')
    k.lamps(sun[1] + 5, (sun[0] - 3, sun[2]), (sun[0] + 3, sun[2])).set(sun[0] + 5, sun[1] - 4, sun[2] - 2, 'barrel[facing=up]').set(sun[0] + 5, sun[1] - 3, sun[2] - 2, LAMP).chair(sun[0] + 3, sun[1] - 4, sun[2] + 2, 'west', 'birch_stairs')
    k.loot(sun[0] + 6, sun[1] - 4, sun[2], 'west')

    # the figure. It is larger than the house and it is waving
    fx, fz = 19, 26
    hip, neck = (fx, 25, fz), (fx + 0.6, 45, fz)
    stroke(k, [hip, (fx - 5, 12, fz), (fx - 9.6, 1, fz), (fx - 14, 0.6, fz)], 1.5, LINE, 0.5)
    stroke(k, [hip, (fx + 5, 12.6, fz), (fx + 8.6, 1, fz), (fx + 12.4, 0.8, fz)], 1.5, LINE, 0.5)
    k.solid((fx - 4, 24, fz - 4, fx + 5, 47, fz + 4), lambda x, y, z: math.hypot(x - fx - 0.4, z - fz) - 2.9, [LINE], 'air')
    stroke(k, [(fx, 40, fz), (fx - 8, 35, fz), (fx - 15, 27, fz)], 1.3, LINE, 0.5)
    # The arm that waves is as near to the roof as somebody could make it without looking.
    arm = [(fx + 1, 39, fz), (fx + 9, 33.5, fz), (fx + 17, 34.4, fz), (X0 + 1.4, H + 6.6, fz)]
    for p in smooth(arm, 16):
        k.lump((round(p[0]) - 2, round(p[1]) - 2, fz - 2, round(p[0]) + 2, round(p[1]) + 2, fz + 2), lambda x, y, z: math.hypot(math.hypot(x - p[0], y - p[1]) * 1.1, z - p[2]) - 1.7, LINE)
    head = (fx + 0.6, 56, fz)
    for p in cells((fx - 12, 44, fz - 5, fx + 13, 68, fz + 5), lambda x, y, z: math.hypot(x - head[0], (y - head[1]) * 1.02) <= 10.6 and abs(z - fz) <= 4):
        r = math.hypot(p[0] - head[0], (p[1] - head[1]) * 1.02)
        face = abs(p[2] - fz) > 3
        k.set(*p, BIRO if r > 9.4 else WHITE if face or r > 8.6 else 'birch_planks' if p[1] == 49 else WHITE if p[1] < 49 else 'air')
    for z in (fz - 4, fz + 4):
        for ex in (-4, 3):
            k.fill(fx + ex, 57, z, fx + ex + 2, 60, z, 'glass').set(fx + ex + 1, 57, z, 'black_concrete').set(fx + ex + 1, 58, z, 'black_concrete')
        for i in range(-5, 7):
            k.set(fx + i, round(51 + (i - 0.6) ** 2 * 0.09), z, RED)
    for i, (dx, h) in enumerate(((-5, 5), (-2, 7), (1, 6), (4, 7.4), (7, 4.6))):
        stroke(k, [(fx + dx, 65.5 - abs(dx) * 0.18, fz), (fx + dx + math.sin(i) * 1.6, 66 + h, fz)], 0.7, LINE, 0.6)
    k.air(fx - 1, 26, fz - 1, fx + 1, 52, fz + 1).fill(fx - 1, 25, fz - 1, fx + 1, 25, fz + 1, BIRO).fill(fx - 1, 26, fz - 2, fx + 1, 48, fz - 2, BIRO).ladder(fx, fz - 1, 26, 49, 'south', None)
    k.fill(fx - 1, 49, fz, fx + 1, 49, fz + 1, 'birch_planks').set(fx - 1, 49, fz - 1, 'birch_planks').set(fx + 1, 49, fz - 1, 'birch_planks')
    k.air(fx + 1, 40, fz - 1, fx + 5, 42, fz + 1).fill(fx, 39, fz, fx + 5, 39, fz + 1, BIRO).set(fx + 1, 39, fz - 1, BIRO)
    k.bed(fx - 4, 50, fz + 2, 'west', 'light_blue').set(fx + 7, 50, fz - 1, 'barrel[facing=up]').set(fx + 7, 51, fz - 1, LAMP).lamps(62, (fx - 3, fz), (fx + 4, fz)).set(fx + 6, 50, fz + 2, 'cartography_table')
    k.loot(fx + 7, 50, fz + 1, 'west', kind='barrel')
    for y in (28, 34, 45):
        k.set(fx + 1, y, fz + 1, 'light[level=12]')

    # paragraph four, which it is drawn beside. A word is a wall
    seed(k, 'paragraph')
    k.print_('4.', 12, 1, 47, 'south', 'black_concrete', 2)
    for n, z in enumerate((45, 51, 57)):
        x = 26 if n == 0 else 8
        while x < 96:
            w = k.rng.randint(3, 9)
            tall = k.rng.randint(0, 3)
            if not (n == 0 and mid - 7 < x + w and x < mid + 7) and (x + w) < 100:
                k.fill(x, 1, z, x + w - 1, 2, z + 1, 'black_concrete')
                for i in range(tall):
                    q = x + k.rng.randrange(w)
                    k.fill(q, 3, z, q, 4, z + 1, 'black_concrete') if i % 2 else k.fill(q, 1, z + 2, q, 1, z + 2, 'black_concrete')
            x += w + 3
        k.fill(8, 0, z + 3, 98, 0, z + 3, RULE)
    stroke(k, [(40, 0.4, 62), (60, 0.8, 61), (74, 0.4, 63), (90, 0.6, 62)], 0.8, RED, 0.5)
    k.bench(80, 1, 41, 'north', 4, 'birch_stairs')
    desk(k, lambda x, z: max(abs(x - 52.5) / 53.5, abs(z - 32.5) / 33.5), margin=5)
    for x, z in ((36, 40), (74, 40), (98, 48), (4, 56), (30, 8), (84, 12)):
        k.lamp(x, 1, z, 4, 'birch_fence', foot='birch_fence')
    k.zone('subject', mid - 10, 1, 36, mid + 10, 12, 44)
    k.note(mid + 5, 1, Z1 + 4, 'In the Margin', 'Drawn during item four by someone who was bored and then was not. The house has a door and no road to it.',
           'The figure is bigger than the house. We think it is the meeting.', facing='south')
    k.note(sun[0], sun[1] - 4, sun[2] + 2, 'On the Back', 'It was all done in one line and the pen was only lifted twice. We have followed it from the chimney with a finger.',
           'It ends up here. There was nothing on the agenda about this.', facing='north')
    k.finish(ground=PAGE)


# where paragraph five was

def flat_text(k, text, x, y, z, block, size=1):
    """Letters lying on the page, read from the south. x is the middle of the line and z its upper edge."""
    from places_forms import pixels
    dots, _ = pixels(text)
    wide = (len(text) * 4 - 1) * size
    for u, v in dots:
        for i in range(size):
            for j in range(size):
                k.set(x - wide // 2 + u * size + i, y, z + v * size + j, block)
    return k


def clean_square(c):
    k = Giant(c.build('margin_clean_square', (106, 80, 106), 'where the page beside the doodle was: paragraph five was cut out of it whole and what is left is the shape of it, bare, with no rules on it and none on the ground that touches it. The scissors were left standing in the paper'))
    C, T, HALF = 52, 7, 19
    seed(k, 'cut')
    lean = [(round(k.rng.uniform(-1.4, 1.4)), round(k.rng.uniform(-1.4, 1.4))) for _ in range(T + 1)]
    lean[T] = (0, 0)

    def on(x, z, y):
        """Whether the sheet at height y reaches this far. Its corners are round and one has been turned up."""
        dx, dz = abs(x - C - lean[y][0]) - 41, abs(z - C - lean[y][1]) - 41
        return math.hypot(max(0, dx), max(0, dz)) <= 6

    def slit(x, z):
        """The line the scissors came in by, from the edge of the page to the corner of the square."""
        return x > C + HALF and abs(z - (C + HALF - 2)) <= 2
    for x in range(106):
        for z in range(106):
            hole = abs(x - C) <= HALF and abs(z - C) <= HALF
            if hole:
                k.set(x, 0, z, 'smooth_quartz' if max(abs(x - C), abs(z - C)) == HALF else WHITE)
                continue
            for y in range(0, T + 1):
                if on(x, z, y) and not (slit(x, z) and y > 0):
                    k.set(x, y, z, (GREY if y % 2 else WHITE) if y < T else RED if x == 16 else RULE if z % 8 == 3 else PAGE)
            if slit(x, z) and on(x, z, 0):
                k.set(x, 0, z, GREY)
    # Dashes, which are where to cut, and the paragraphs on either side of it, which nobody wanted.
    for i in range(-HALF - 2, HALF + 3):
        if (i // 3) % 2:
            for x, z in ((C + i, C - HALF - 2), (C + i, C + HALF + 2), (C - HALF - 2, C + i), (C + HALF + 2, C + i)):
                if k.name(x, T, z):
                    k.set(x, T, z, 'black_concrete')
    for x in range(C + HALF + 3, 98):
        if (x // 3) % 2:
            for z in (C + HALF - 5, C + HALF + 1):
                k.set(x, T, z, 'black_concrete')
    for z in list(range(10, 32, 5)) + list(range(75, 96, 5)):
        x = 21
        while x < 90:
            w = k.rng.randint(3, 9)
            for q in range(x, min(92, x + w)):
                if k.name(q, T, z) and k.name(q, T, z + 1):
                    k.set(q, T, z, 'black_concrete').set(q, T, z + 1, 'black_concrete')
            x += w + 2
    flat_text(k, '4.', 11, T, 9, 'black_concrete').set(11, T, 9, PAGE)
    flat_text(k, '5.', 25, T, 34, 'black_concrete', 2)
    flat_text(k, '6.', 11, T, 75, 'black_concrete')
    # Ways up onto the page, by the sheets that slipped, and down again into the square.
    k.flight(C - 2, 1, 105, 'north', T, 6, 'smooth_quartz_stairs', under=WHITE).flight(0, 1, C - 2, 'east', T, 6, 'smooth_quartz_stairs', under=WHITE)
    k.flight(C - HALF + 5, 1, C + HALF - 6, 'south', T, 5, 'smooth_quartz_stairs', under=WHITE)
    k.fill(C - HALF + 1, T, C + HALF + 1, C - HALF + 5, T, C + HALF + 2, PAGE)

    # the scissors, open, with their points through all the pages
    P = (C, 40)
    SKEW = 0.40
    STEEL = 'iron_block'

    def blade(s, zc):
        """One half: s is 1 for the one that leans to the right going up."""
        def mid(y):
            return P[0] + s * (y - P[1]) * SKEW
        def half(y):
            return lerp([(0, 1.0), (T + 1, 3.6), (24, 4.6), (P[1], 5.2), (P[1] + 8, 4.2), (P[1] + 14, 4.0)], y)
        top = P[1] + 14
        for y in range(0, top + 1):
            for x in range(math.floor(mid(y) - 7), math.ceil(mid(y) + 7) + 1):
                d = abs(x - mid(y))
                if d > half(y):
                    continue
                sharp = (x - mid(y)) * s < -half(y) + 1.3
                for z in range(zc - 2, zc + 3):
                    skin = d > half(y) - 1.15 or abs(z - zc) == 2 or y < T + 1
                    what = 'orange_concrete' if y > P[1] + 6 else 'smooth_quartz' if sharp else 'light_gray_concrete' if abs(d - 1) < 0.6 and y % 9 == 4 else STEEL
                    k.set(x, y, z, what if skin else 'air')
        # Rungs, five at a time, and a floor to stand on where they move over.
        base = T + 1
        n = 0
        y = base
        while y < top - 1:
            y2 = min(y + 5, top)
            lx = round(mid(y2 + 0.5)) + s
            for x in range(math.floor(mid(y - 1) - 5), math.ceil(mid(y - 1) + 5) + 1):
                for z in range(zc - 1, zc + 2):
                    if abs(x - mid(y - 1)) <= half(y - 1) - 1.1:
                        k.set(x, y - 1, z, 'spruce_planks')
            y, n = y2, n + 1
        y = base
        while y < top - 1:
            y2 = min(y + 5, top)
            lx = round((mid(y) + mid(y2)) / 2 + s * 0.6)
            for q in range(y, y2):
                k.set(lx, q, zc - 1, 'ladder[facing=south]')
                if k.empty(lx, q, zc - 2):
                    k.set(lx, q, zc - 2, STEEL)
            y = y2
        for y in range(base + 2, top, 6):
            k.set(round(mid(y)), y + 1, zc + 2, 'sea_lantern')
        # The bow: a round room behind glass, in a ring of orange.
        cx, cy = P[0] + s * 21, P[1] + 25
        for p in cells((cx - 14, cy - 14, zc - 3, cx + 14, cy + 14, zc + 3), lambda x, y, z: math.hypot((x - cx) * 0.96, (y - cy) * 0.92) <= 13.2):
            r = math.hypot((p[0] - cx) * 0.96, (p[1] - cy) * 0.92)
            if r > 9.6:
                if math.hypot(r - 11.4, p[2] - zc) < 3.3:
                    k.set(*p, 'orange_concrete')
            elif abs(p[2] - zc) == 2:
                k.set(*p, 'glass')
            elif abs(p[2] - zc) < 2:
                k.set(*p, 'spruce_planks' if p[1] in (cy - 6, cy + 2) else 'air' if p[1] > cy - 6 else 'orange_concrete')
        # From the shank up into it.
        lx = round(mid(top) + s * 0.6)
        for q in range(top - 1, cy - 5):
            for x in (lx - 1, lx, lx + 1):
                for z in (zc - 1, zc, zc + 1):
                    k.set(x, q, z, 'air')
            for x in range(lx - 2, lx + 3):
                for z in (zc - 2, zc + 2):
                    if k.empty(x, q, z):
                        k.set(x, q, z, 'orange_concrete')
            for x in (lx - 2, lx + 2):
                for z in (zc - 1, zc, zc + 1):
                    if k.empty(x, q, z) and q < cy - 6:
                        k.set(x, q, z, 'orange_concrete')
        for q in range(top - 1, cy - 5):
            k.set(lx, q, zc - 1, 'ladder[facing=south]')
        for x in (lx - 1, lx + 1):
            for z in (zc - 1, zc, zc + 1):
                k.set(x, cy - 6, z, 'spruce_planks')
        k.set(lx, cy - 6, zc, 'spruce_planks').set(lx, cy - 6, zc + 1, 'spruce_planks')
        for x in range(lx + s, cx - s * 7, s):
            for z in range(zc - 2, zc + 3):
                for q in range(cy - 6, cy - 1):
                    edge = abs(z - zc) == 2 or q == cy - 2
                    if not edge:
                        k.set(x, q, z, 'spruce_planks' if q == cy - 6 else 'air')
                    elif k.empty(x, q, z) or k.name(x, q, z) == 'glass':
                        k.set(x, q, z, 'orange_concrete')
        ux = cx + s * 5
        for q in range(cy - 5, cy + 3):
            k.set(ux, q, zc - 1, 'ladder[facing=south]')
        k.lamps(cy + 1, (cx - 3, zc), (cx + 3, zc)).lamps(cy + 8, (cx, zc))
        return cx, cy
    ZA, ZB = 15, 21
    right = blade(1, ZA)
    left = blade(-1, ZB)
    # The screw, and behind it the only place where one can cross from the one half to the other.
    for z in (ZA - 4, ZA - 3, ZB + 3, ZB + 4):
        k.solid((P[0] - 6, P[1] - 6, z, P[0] + 6, P[1] + 6, z), lambda x, y, zz: math.hypot(x - P[0], y - P[1]) - (3.6 if z in (ZA - 4, ZB + 4) else 4.6), ['gold_block'], 'gold_block')
    k.fill(P[0] - 3, P[1], ZA - 4, P[0] + 3, P[1], ZA - 4, 'raw_gold_block').fill(P[0], P[1] - 3, ZB + 4, P[0], P[1] + 3, ZB + 4, 'raw_gold_block')
    for y in range(T + 1, P[1] + 15):
        for x in range(P[0] - 6, P[0] + 7):
            if P[1] - 7 < y < P[1] + 6 and math.hypot(x - P[0], y - P[1]) < 5.4 and k.empty(x, y, 18) and k.b.grid.get((x, y, 18)) is None:
                k.set(x, y, 18, STEEL)
    fy = T + 1 + 5 * 6
    k.air(P[0], fy, ZA + 1, P[0] + 1, fy + 2, ZB - 1).fill(P[0], fy - 1, ZA + 2, P[0] + 1, fy - 1, ZB - 2, 'spruce_planks')
    for s, zc, way in ((1, ZA, 1), (-1, ZB, 1)):
        x = round(P[0] + s * (T + 2 - P[1]) * SKEW)
        z = zc + way * 2
        k.air(x - 1, T + 1, min(z, z + way), x + 1, T + 3, max(z, z + way))
    # What is kept in the bows, a long way from where anybody would cut anything.
    cx, cy = right
    k.loot(cx + 6, cy + 3, ZA, 'west').set(cx - 6, cy + 3, ZA, 'barrel[facing=up]').set(cx - 6, cy + 4, ZA, LAMP)
    k.table(cx - 4, cy - 5, ZA + 1, 2, 1, 'birch', ('candle[candles=3,lit=true]',)).chair(cx - 2, cy - 5, ZA + 1, 'west', 'birch_stairs')
    cx, cy = left
    k.bed(cx - 4, cy + 3, ZB, 'west', 'orange').set(cx + 4, cy + 3, ZB + 1, 'loom[facing=north]').set(cx + 3, cy - 5, ZB + 1, 'crafting_table').set(cx + 4, cy - 5, ZB + 1, 'barrel[facing=up]')

    # a card folded in two, which is the hut of whoever keeps the square open
    hx, hz = 24, 60
    for i in range(9):
        for z in range(hz - 7, hz + 8):
            for d in (0, 1):
                k.set(hx - 8 + i + d, T + 1 + i, z, 'yellow_concrete' if (T + i) % 3 else 'yellow_terracotta').set(hx + 8 - i - d, T + 1 + i, z, 'yellow_concrete' if (T + i) % 3 else 'yellow_terracotta')
    k.bed(hx - 4, T + 1, hz - 4, 'north', 'yellow').set(hx + 4, T + 1, hz - 4, 'barrel[facing=up]').set(hx + 4, T + 2, hz - 4, LAMP).desk(hx + 3, T + 1, hz + 2, 'west', 3, 'birch').lamps(T + 6, (hx, hz - 3), (hx, hz + 4))
    k.loot(hx - 5, T + 1, hz + 3, 'east', kind='barrel')
    # Offcuts.
    for x, z, w, d in ((80, 40, 6, 3), (84, 30, 4, 4), (30, 84, 5, 3), (70, 86, 7, 3)):
        k.fill(x, T + 1, z, x + w, T + 1, z + d, 'white_carpet')
    for x, z in ((20, 40), (84, 54), (84, 84), (30, 96), (66, 24), (36, 24)):
        k.lamp(x, T + 1, z, 4, 'birch_fence', foot='birch_fence')
    for x in range(106):
        for z in range(106):
            if k.b.grid.get((x, 0, z)) is None and math.hypot(max(0, abs(x - C) - 44), max(0, abs(z - C) - 44)) < 8:
                k.set(x, 0, z, WHITE)
    k.zone('thin', C - 9, 1, C - 9, C + 9, 7, C + 9)
    k.note(C + 14, 1, C - 14, 'Paragraph Five', 'Taken whole, margins and all. The edges are very clean. Nothing was torn.',
           'We keep the square open. Whatever was written on it, somebody else has it now and is making something of it.', facing='south')
    k.note(hx + 2, T + 1, hz + 6, 'To Whoever Has the Page', 'You left your scissors. They are quite safe and nobody has touched them, apart from the two of us who live in the handles.',
           'If it is any use to you, paragraph six begins with the word however.', facing='south')
    k.finish(ground=WHITE)


# the camp in the sharpener

def desk_post(c):
    k = Giant(c.build('margin_desk_post', (66, 32, 46), 'the post MFLUX set up at the edge of the page, in a pencil sharpener that still has the end of a pencil in it. It is dry, it has one way in and the shavings keep the sun off'))
    CX, CZ = 31, 16
    BODY, SIDE = 'red_concrete', 'red_terracotta'

    def case(x, y, z):
        """A block with a waist to hold it by."""
        u = (x - CX) / 12.0
        waist = 9.6 - 2.6 * max(0.0, 1 - u * u) if y < 16 else 9.6
        return max(abs(x - CX) - 12, abs(z - CZ) - waist, y - (15 - max(0, z - CZ) * 0.18))
    k.solid((CX - 13, 0, CZ - 11, CX + 13, 17, CZ + 11), case, [lambda x, y, z: SIDE if abs(z - CZ) > 5 and (x - CX) % 3 == 0 and abs(x - CX) < 9 and 1 < y < 13 else BODY], BODY)
    k.hollow((CX - 11, 1, CZ - 8, CX + 10, 11, CZ + 8), lambda x, y, z: max(case(x, y, z) + 1.6, y - 10))
    for p in cells((CX - 11, 0, CZ - 8, CX + 10, 0, CZ + 8), lambda x, y, z: case(x, 2, z) < -1.4):
        k.set(*p, 'birch_planks')
    for p in cells((CX - 12, 1, CZ - 9, CX + 11, 3, CZ + 9), lambda x, y, z: -2.6 < case(x, y, z) < -0.9 and not k.empty(x, y, z)):
        k.set(*p, 'stripped_birch_wood[axis=y]')
    # The blade on top of it, held by one screw, with the slot the shavings come out of.
    k.solid((CX - 10, 14, CZ - 7, CX + 10, 17, CZ + 9), lambda x, y, z: max(abs(x - CX) - 9, abs(z - CZ - 1) - 6.4, abs(y - (15.6 - max(0, z - CZ) * 0.18)) - 0.7), ['iron_block'], 'iron_block')
    k.fill(CX - 9, 15, CZ + 7, CX + 9, 15, CZ + 8, 'smooth_quartz')
    k.disc(CX, 17, CZ - 1, 3.2, 'light_gray_concrete').fill(CX - 2, 17, CZ - 1, CX + 2, 17, CZ - 1, DARK)
    # What was being sharpened: six sides of yellow, a ring of tin and an end to rub things out with.
    for p in cells((CX + 8, 0, CZ - 8, 65, 16, CZ + 8), lambda x, y, z: max(abs(y - 7), abs(y - 7) * 0.5 + abs(z - CZ) * 0.866) <= 5.6):
        x, y, z = p
        r = max(abs(y - 7), abs(y - 7) * 0.5 + abs(z - CZ) * 0.866)
        if x < CX + 12 and r > 4.6:
            continue
        k.set(*p, 'pink_concrete' if x > 58 else ('iron_block' if x % 2 else 'light_gray_concrete') if x > 53 else 'yellow_concrete' if (y - 7) * (1 if z > CZ else -1) < 2 else 'yellow_terracotta')
    for p in cells((CX + 13, 0, CZ - 8, 52, 16, CZ + 8), lambda x, y, z: max(abs(y - 7), abs(y - 7) * 0.5 + abs(z - CZ) * 0.866) <= 4.2):
        k.set(*p, 'air' if p[1] > 3 else 'spruce_planks')
    k.fill(CX + 11, 3, CZ - 2, CX + 13, 3, CZ + 2, 'spruce_planks').air(CX + 8, 2, CZ - 1, CX + 10, 8, CZ + 1).air(CX + 8, 4, CZ - 2, CX + 13, 8, CZ + 2)
    for z in (CZ - 1, CZ, CZ + 1):
        k.set(CX + 10, 3, z, 'spruce_stairs[facing=east]').set(CX + 9, 2, z, 'spruce_stairs[facing=east]').set(CX + 10, 2, z, 'spruce_planks').set(CX + 8, 1, z, 'spruce_stairs[facing=east]').fill(CX + 9, 1, z, CX + 10, 1, z, 'spruce_planks').air(CX + 8, 2, z, CX + 8, 5, z)
    k.fill(46, 8, CZ - 6, 48, 9, CZ - 4, 'glass').fill(46, 8, CZ + 4, 48, 9, CZ + 6, 'glass')
    # The way in, and over it the last shaving, which came out in one piece.
    k.air(CX - 3, 1, CZ + 5, CX + 2, 5, CZ + 11).fill(CX - 3, 0, CZ + 6, CX + 2, 0, CZ + 11, 'spruce_planks')
    for i in range(300):
        t = i / 299
        a = math.radians(96 - 400 * t)
        for j in range(0, 27):
            v = j / 26
            r = (3.4 + 5.4 * t) * (0.55 + 0.6 * v)
            wave = 0.9 * abs(math.sin(t * 24)) if j > 23 else 0
            x = CX - 11 + v * 21 - 3 * t
            y = 16.4 + r * math.sin(a) * 0.86 - 2.0 * t
            z = CZ + 11.4 + 5.6 * t + r * math.cos(a)
            if y < 6 and abs(x - CX) < 5 or y < 1:
                continue
            k.soft(x + wave, y, z, 'yellow_concrete' if j >= 25 else DARK if j == 24 else 'birch_planks' if (i // 9) % 2 else 'stripped_birch_wood[axis=x]')
    # Bed, bin, bench, and a crate of what people leave behind on a desk.
    k.bed(CX - 9, 1, CZ - 4, 'west', 'light_gray').bed(CX - 9, 1, CZ + 3, 'west', 'light_blue').set(CX - 10, 1, CZ - 1, 'barrel[facing=up]').set(CX - 10, 2, CZ - 1, LAMP).set(CX - 10, 1, CZ, 'barrel[facing=east]')
    k.set(CX - 3, 1, CZ - 6, 'smithing_table').set(CX - 2, 1, CZ - 6, 'crafting_table').set(CX - 1, 1, CZ - 6, 'stonecutter[facing=south]').set(CX + 1, 1, CZ - 6, 'barrel[facing=up]').set(CX + 1, 2, CZ - 6, LAMP).set(CX + 2, 1, CZ - 6, 'barrel[facing=south]').set(CX + 3, 1, CZ - 6, 'white_wool')
    k.table(CX - 4, 1, CZ - 1, 3, 2, 'birch', ('cake', '', 'candle[candles=2,lit=true]')).chair(CX - 5, 1, CZ - 1, 'east', 'birch_stairs').chair(CX - 1, 1, CZ, 'west', 'birch_stairs')
    k.lamps(8, (CX - 7, CZ), (CX + 1, CZ + 2), (CX + 5, CZ - 3)).lamps(9, (CX + 16, CZ))
    k.bed(48, 4, CZ - 2, 'east', 'yellow').set(49, 4, CZ + 2, 'barrel[facing=up]').set(50, 4, CZ, 'loom[facing=west]')
    # Shavings lie where they fell and the lead with them.
    seed(k, 'dust')
    for x, z, r in ((12, 34, 5), (8, 14, 4), (46, 36, 4.4)):
        for i in range(90):
            t = i / 89
            a = t * TAU * 0.9 + x
            for j in range(9):
                v = 0.35 + j / 12
                k.soft(x + r * v * math.cos(a), 1 + 2.2 * v * abs(math.sin(a * 0.5)), z + r * v * math.sin(a), 'yellow_concrete' if j == 8 else 'birch_planks')
    for i in range(70):
        x, z = k.rng.randrange(3, 62), k.rng.randrange(26, 45)
        if k.b.grid.get((x, 1, z)) is None:
            k.set(x, 1, z, 'gray_carpet' if i % 3 else 'black_carpet')
    k.set(CX + 9, 1, CZ + 17, 'campfire[lit=true]').bench(CX + 7, 1, CZ + 21, 'north', 3, 'birch_stairs')
    desk(k, lambda x, z: max(abs(x - 32.5) / 33.5, abs(z - 22.5) / 23.5), margin=3)
    for x, z in ((6, 26), (58, 28), (20, 40), (6, 6)):
        k.lamp(x, 1, z, 4, 'birch_fence', foot='birch_fence')
    k.zone('post', CX - 8, 1, CZ - 6, CX + 6, 8, CZ + 6)
    k.loot(50, 4, CZ + 1, 'west').loot(CX + 4, 1, CZ - 6, 'south', kind='barrel')
    k.note(CX + 5, 1, CZ + 4, 'Post A4', 'MFLUX camp. Sleep, store, mend. Please leave it as you found it. We found it as we left it.',
           'The bench only works here. We tried carrying it out. It was a bench the whole way and then it was a plank.', facing='north')
    k.finish(ground=PAGE)


# the page under review

def review_floor(c):
    k = Giant(c.build('margin_review_floor', (110, 72, 106), 'the page under review, ruled, margined and marked up in red, in the ring binder it was handed in with. Two rings are shut and the third was left open. The lamp is on, so somebody is still reading'))
    CX, CZ, F = 66, 52, 3
    COVER, EDGE = 'blue_concrete', 'black_concrete'
    X0, X1, Z0, Z1 = 32, 100, 18, 86
    # The back of the binder and three sheets on it, each a little smaller than the one below.
    for x in range(26, 107):
        for z in range(12, 93):
            if math.hypot(max(0, abs(x - 66.5) - 36), max(0, abs(z - 52) - 36)) <= 4.6:
                k.set(x, 0, z, EDGE if max(abs(x - 66.5) - 38, abs(z - 52) - 38) > 0 else COVER)
    for y in (1, 2, 3):
        e = (3 - y) * 2
        k.fill(X0 - 2, y, Z0 - e, X1 + e, y, Z1 + e, GREY if y == 2 else WHITE)
    for x in range(X0 - 2, X1 + 1):
        for z in range(Z0, Z1 + 1):
            k.set(x, F, z, RED if x == X0 + 11 else RULE if (z - Z0) % 6 == 5 else WHITE)
    # What it says. Every line of it has been gone over in red.
    seed(k, 'review')
    for n, z in enumerate(range(Z0 + 9, Z1 - 16, 6)):
        x = X0 + 14
        while x < X1 - 3:
            w = k.rng.randint(3, 8)
            what = 'black_concrete' if k.rng.random() < 0.8 else DARK
            for q in range(x, min(X1 - 1, x + w)):
                k.set(q, F, z, what).set(q, F, z + 1, what)
            if k.rng.random() < 0.2:
                r1, r2, mx = w / 2 + 2.2, 2.7, x + w / 2 - 0.5
                for i in range(64):
                    a = TAU * i / 58
                    k.set(mx + r1 * math.cos(a), F, z + 0.5 + r2 * math.sin(a), RED)
            elif k.rng.random() < 0.3:
                k.fill(x, F, z + 2, min(X1 - 1, x + w), F, z + 2, RED)
            x += w + 2
    flat_text(k, 'SEE ME', X0 + 38, F, Z1 - 13, RED, 2)
    k.fill(X0 + 15, F, Z1 - 1, X1 - 6, F, Z1 - 1, RED)

    # the cover, thrown back, with the space behind it that every binder has
    def cover(x, y, z):
        return (x - 27) * 0.80 + (y - 1) * 0.60
    for z in range(12, 93):
        for x in range(0, 30):
            for y in range(0, 44):
                d = cover(x, y, z)
                t = (27 - x) * 0.60 + (y - 1) * 0.80
                if abs(d) <= 1.1 and 0 <= t <= 47:
                    round_ = math.hypot(max(0, t - 42), max(0, abs(z - 52) - 36))
                    if round_ <= 4.6:
                        k.set(x, y, z, 'iron_block' if t > 41 and abs(z - 52) > 34 else EDGE if t > 45 or abs(z - 52) > 38.5 else COVER)
    # A label on the outside for whoever comes from there, and a pocket on the inside with what was never read.
    for z in range(34, 71):
        for x in range(0, 30):
            for y in range(0, 44):
                t = (27 - x) * 0.60 + (y - 1) * 0.80
                d = cover(x, y, z)
                if -2.2 <= d < -1.1 and 18 < t < 36:
                    k.set(x, y, z, WHITE if 19.4 < t < 34.6 and 35 < z < 69 else RED)
                if 1.1 < d <= 2.2 and 6 < t < 24 and 20 < z - (t - 6) * 0.3 and z < 66:
                    k.set(x, y, z, 'light_blue_concrete' if abs(t - 23) > 1 else WHITE)
    # Behind the cover: a lean-to with a floor and a loft in it.
    for z in range(16, 89):
        for x in range(0, 27):
            if cover(x, 1, z) < -1.4:
                k.set(x, 0, z, 'spruce_planks' if x > 1 and 18 < z < 86 else PAGE)
    for z in list(range(22, 83, 12)):
        for y in range(1, 26):
            for x in range(2, 27):
                if cover(x, y, z) < -1.1 and (x == 3 and y < 27):
                    k.set(x, y, z, 'stripped_spruce_log[axis=y]')
        for x in range(3, 24):
            if cover(x, 12, z) < -1.0:
                k.set(x, 12, z, 'stripped_spruce_log[axis=x]')
    for z in range(22, 59):
        for x in range(3, 20):
            if cover(x, 13, z) < -1.0:
                k.set(x, 13, z, 'spruce_planks')
    for z in range(22, 59):
        k.set(3, 14, z, 'spruce_fence')
    k.fill(4, 13, 60, 18, 13, 60, 'air')
    k.flight(6, 1, 71, 'north', 13, 3, 'spruce_stairs', under='spruce_planks')
    for x in range(6, 9):
        k.set(x, 13, 59, 'spruce_planks')
    k.shelves(6, 14, 24, 'south', 5, 4).bed(5, 14, 30, 'north', 'white').set(6, 14, 29, 'barrel[facing=up]').set(6, 15, 29, LAMP).desk(8, 14, 38, 'south', 3, 'birch').crates(8, 14, 50, 6, ('barrel[facing=up]', 'white_wool', 'birch_planks'))
    k.shelves(14, 1, 24, 'south', 5, 3).table(10, 1, 34, 3, 4, 'birch', ('cake', '', 'candle[candles=3,lit=true]')).set(16, 1, 44, 'lectern[facing=west]').set(16, 1, 48, 'lectern[facing=west]').set(8, 1, 80, 'smoker[facing=north,lit=true]').set(9, 1, 80, 'barrel[facing=up]').set(10, 1, 80, 'cauldron').bed(18, 1, 80, 'south', 'red')
    k.lamps(10, (10, 30), (12, 46), (12, 76)).lamps(18, (6, 34), (6, 48)).lamps(11, (7, 82))
    # Through it by a tear that somebody mended badly, twice.
    for z0 in (39, 63):
        for z in range(z0, z0 + 5):
            for x in range(16, 32):
                for y in range(1, 7):
                    if y < 6 or z0 < z < z0 + 4:
                        if y > F or x < 27:
                            k.set(x, y, z, 'air')
                k.set(x, 0, z, 'spruce_planks' if x < 26 else COVER)
        k.fill(24, 1, z0, 24, 1, z0 + 4, 'spruce_stairs[facing=east]').fill(25, 1, z0, 25, 1, z0 + 4, 'spruce_planks').fill(25, 2, z0, 25, 2, z0 + 4, 'spruce_stairs[facing=east]').fill(26, 1, z0, 28, 2, z0 + 4, 'spruce_planks').fill(26, 3, z0, 26, 3, z0 + 4, 'spruce_stairs[facing=east]').fill(27, 3, z0, 29, 3, z0 + 4, 'spruce_planks')

    # three holes and what goes through them
    for i, hz in enumerate((26, 52, 80)):
        k.disc(X0 + 5, F, hz, 4.3, 'light_gray_concrete').disc(X0 + 5, F, hz, 3.4, 'black_concrete' if i < 2 else CRUST)
        mx = 29.5
        for x in range(16, 44):
            for y in range(F, F + 16):
                for z in range(hz - 2, hz + 3):
                    d = math.hypot(math.hypot((x - mx) * 0.95, y - F) - 8.4, z - hz)
                    if d <= 1.65 and (i < 2 or y < F + 4 and x < mx or y < F + 1):
                        k.set(x, y, z, 'iron_block' if y % 5 else 'light_gray_concrete')
    k.disc(X0 + 5, F, 80, 3.4, CRUST)

    # the lamp. It stands at the corner of the page and looks at the last line but one
    LX, LZ = 98, 14
    ENAMEL, JOINT = 'green_concrete', 'iron_block'
    k.solid((LX - 11, 0, LZ - 11, min(109, LX + 11), 8, LZ + 11), lambda x, y, z: math.hypot(x - LX, z - LZ) - lerp([(0, 10.4), (3, 10.4), (5, 7.5), (6, 4.6), (8, 3.8)], y), [ENAMEL], ENAMEL)
    k.solid((LX - 5, 6, LZ - 5, LX + 5, 42, LZ + 5), lambda x, y, z: max(abs(x - LX), abs(z - LZ)) - 3.4 if abs(x - LX) + abs(z - LZ) < 6 else 9, [lambda x, y, z: JOINT if y % 8 == 0 else ENAMEL], 'air')
    k.fill(LX - 2, 0, LZ - 2, LX + 2, 0, LZ + 2, 'spruce_planks').air(LX - 2, 1, LZ - 2, LX + 2, 41, LZ + 2)
    k.air(LX - 1, 1, LZ + 2, LX + 1, 3, LZ + 11).fill(LX - 1, 0, LZ + 3, LX + 1, 0, LZ + 11, 'spruce_planks')
    k.solid((LX - 7, 38, LZ - 7, LX + 7, 52, LZ + 7), lambda x, y, z: math.dist((x, y, z), (LX, 45, LZ)) - 6.4, [JOINT], 'air')
    for p in cells((LX - 6, 40, LZ - 6, LX + 6, 42, LZ + 6), lambda x, y, z: math.dist((x, y, z), (LX, 45, LZ)) <= 5.4):
        k.set(*p, 'spruce_planks')
    k.spiral(LX, LZ, 1, 42, 'spruce_slab', 'iron_block', r=2, turn=(42 / 4 - 0.5) % 1)
    for y in (8, 16, 24, 32):
        k.set(LX, y, LZ, 'sea_lantern')
    for y in range(9, 40, 8):
        k.fill(LX - 3, y, LZ - 1, LX - 3, y + 2, LZ + 1, 'glass').fill(LX - 1, y, LZ + 3, LX + 1, y + 2, LZ + 3, 'glass')
    k.lamps(49, (LX + 2, LZ + 2)).set(LX + 3, 43, LZ - 2, 'barrel[facing=up]').set(LX + 3, 43, LZ - 1, 'cartography_table')
    # The upper arm: two bars, a spring and a plank that is as wide as two boots.
    a, b = (LX - 4, 43, LZ + 2), (74, 55, 21)
    for t in range(0, 101):
        q = [a[i] + (b[i] - a[i]) * t / 100 for i in range(3)]
        for s in (-2, 3):
            k.lump((round(q[0]) - 2, round(q[1]) - 2, round(q[2]) + s - 2, round(q[0]) + 2, round(q[1]) + 2, round(q[2]) + s + 2), lambda x, y, z: math.dist((x, y, z), (q[0], q[1], q[2] + s)) - 1.05, ENAMEL)
        f = q[1] - 1
        for w in (0, 1):
            k.set(round(q[0]), math.floor(f), round(q[2]) + w, 'spruce_planks')
            if f - math.floor(f) >= 0.5:
                k.set(round(q[0]), math.floor(f) + 1, round(q[2]) + w, 'spruce_slab[type=bottom]')
            else:
                k.set(round(q[0]), math.floor(f) + 1, round(q[2]) + w, 'air')
            for h in (2, 3):
                k.set(round(q[0]), math.floor(f) + h, round(q[2]) + w, 'air')
    k.air(LX - 7, 43, LZ + 1, LX - 3, 45, LZ + 3).fill(LX - 6, 42, LZ + 1, LX - 4, 42, LZ + 3, 'spruce_planks')
    # The shade, and in it a walk round the bulb.
    H = (70, 53, 22)
    AX = (-0.10, -0.95, 0.30)
    def bell(x, y, z):
        q = (x - H[0], y - H[1], z - H[2])
        t = sum(q[i] * AX[i] for i in range(3))
        return t, math.sqrt(max(0.0, sum(v * v for v in q) - t * t))
    for p in cells((H[0] - 16, 34, 6, H[0] + 16, 68, 40), lambda x, y, z: bell(x, y, z)[1] <= lerp([(-9, 1.0), (-8, 4.4), (-3, 6.4), (0, 8.0), (6, 10.6), (11, 13.6)], bell(x, y, z)[0]) and -9 <= bell(x, y, z)[0] <= 11):
        t, r = bell(*p)
        out = lerp([(-9, 1.0), (-8, 4.4), (-3, 6.4), (0, 8.0), (6, 10.6), (11, 13.6)], t)
        k.set(*p, ('white_concrete' if r < out - 1.0 and t > -4 else ENAMEL) if r > out - 2.0 or t < -6 else 'air')
    k.ball(H[0] - 0.8, 48, H[2] + 1.8, 4.2, 'ochre_froglight').ball(H[0] - 0.8, 48, H[2] + 1.8, 2.6, 'shroomlight')
    for p in cells((H[0] - 12, 50, 8, H[0] + 12, 50, 36), lambda x, y, z: bell(x, y, z)[1] < lerp([(-9, 1.0), (-8, 4.4), (-3, 6.4), (0, 8.0), (6, 10.6), (11, 13.6)], bell(x, y, z)[0]) - 1.6):
        if math.hypot(p[0] - H[0] + 0.8, p[2] - H[2] - 1.8) > 4:
            k.set(*p, 'iron_block' if (p[0] + p[2]) % 3 else 'light_gray_concrete')
    k.air(72, 55, 20, 80, 57, 22).fill(72, 54, 21, 77, 54, 22, 'spruce_planks').fill(72, 51, 21, 75, 53, 22, 'spruce_planks')
    k.air(73, 51, 20, 73, 56, 20).ladder(73, 20, 51, 54, 'north', None)
    k.set(65, 51, 20, 'barrel[facing=up]').set(65, 52, 20, LAMP)

    # the cap of the pen, which rolled as far as the table let it
    for p in cells((58, 0, 94, 92, 11, 105), lambda x, y, z: math.hypot(y - 5, z - 99.6) <= 5.4 - max(0, 62 - x) * 0.7):
        r = math.hypot(p[1] - 5, p[2] - 99.6)
        k.set(*p, RED if r > 4.1 - max(0, 62 - p[0]) * 0.7 or p[0] < 61 else 'spruce_planks' if p[1] < 2 else 'air')
    k.fill(66, 11, 99, 90, 11, 100, 'gold_block').fill(66, 10, 99, 67, 10, 100, 'gold_block').ball(89, 10.6, 99.5, 1.2, 'gold_block')
    k.fill(93, 1, 98, 93, 1, 101, 'spruce_stairs[facing=west]').fill(92, 1, 97, 92, 1, 102, 'spruce_planks').air(92, 2, 97, 93, 6, 102)
    k.bed(63, 2, 98, 'west', 'red').set(63, 2, 101, 'barrel[facing=up]').set(63, 3, 101, LAMP).lamps(7, (72, 99), (82, 100)).set(70, 2, 97, 'loom[facing=south]')
    k.loot(66, 2, 102, 'north', kind='barrel')
    desk(k, lambda x, z: max(abs(x - 54.5) / 55.5, abs(z - 52.5) / 53.5))
    for x, z in ((104, 40), (104, 70), (50, 96), (50, 8), (74, 6), (30, 96), (30, 8)):
        k.lamp(x, 1, z, 5, 'birch_fence', foot='birch_fence')
    k.lair((CX, F + 1, CZ), (X0 + 5, F + 1, 80))
    k.stand(CX + 16, F + 1, CZ + 3, yaw=270, look='foolscap')
    k.loot(64, 51, 23, 'east').loot(6, 14, 57, 'south')
    k.note(X0 + 12, F + 1, 60, 'See Me', 'Every line of this page has been circled in red. Under the circles, in pencil, it says: good.',
           'The red is much newer than the pencil. We think the pen is still working.', facing='east')
    k.note(LX + 1, 43, LZ + 3, 'Do Not Switch Off', 'This lamp has been on since before we came. Somebody is still reading.',
           'The bulb wants dusting every other week. Go out along the arm, hold on to the spring and do not look at the page.', facing='west')
    k.finish(ground=PAGE)


# the mug

def mug(c):
    k = Giant(c.build('margin_mug', (106, 72, 96), 'a mug of tea that went cold on the report. It is marked, and somebody has drunk it all the same and from below, so there is only a skin of tea across it and a hall under that. The way in is through the handle, off a stack of biscuits, and the bag still hangs on its string with a room in it'))
    seed(k, 'tea')
    X, Z, R, TOP, TEA = 42, 46, 23, 55, 43
    TEAS = {'brown_mushroom_block': 6, 'packed_mud': 2}

    def said(text, u, v, size=1):
        lit, wide = pixels(text)
        return (math.floor(u / size + wide / 2), 4 - math.floor(v / size)) in lit
    # the mug, and round the inside of it a ring for every day somebody has been at it
    for y in range(1, TOP + 1):
        r = R - (1.6 if y == 1 else 0.6 if y == 2 else 0) - (0.5 if y == TOP else 0)
        for x in range(X - 24, X + 25):
            for z in range(Z - 24, Z + 25):
                d, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
                if d > r + 0.2:
                    continue
                if y < 5:
                    k.set(x, y, z, 'white_concrete' if d > r - 1 or y < 4 else 'smooth_quartz' if grain(x, 0, z, 5) < 0.6 else 'light_gray_terracotta')
                elif d > r - 2.6:
                    u = (1.95 - a) * R
                    i, j = math.floor((u + 18) / 2), 4 - (y - 26) // 2
                    mark = 0 <= i < 18 and 0 <= j < 5 and ('#...#.###.#..#.###', '##.##..#..##.#.#..', '#.#.#..#..#.##.##.', '#...#..#..#..#.#..', '#...#.###.#..#.###')[j][i] == '#'
                    ring = min(abs(y - q - 0.6 * math.sin(a * 5 + q)) for q in (39, 33, 26, 17, 10)) < 0.8 and d < r - 1.4
                    k.set(x, y, z, 'red_concrete' if d > r - 1.2 and mark else BIRO if d > r - 1.2 and y in (5, 6, 50, 51) else ('brown_terracotta' if math.sin(a * 9 + y) > -0.7 else 'packed_mud') if ring else WHITE)
                elif y in (TEA, TEA - 1):
                    swirl = math.sin(a * 2 + d * 0.62) > 0.72 and 3 < d < 17
                    k.set(x, y, z, 'white_terracotta' if swirl and y == TEA else 'brown_terracotta' if d > r - 4 and y == TEA and math.sin(a * 13) > 0 else TEAS)
                else:
                    k.set(x, y, z, 'air')
    # the handle. It is hollow and it goes from the hall to the skin
    HX, HY, BIG, TUBE = X + 23, 29, 15.5, 4.7
    for p in cells((X + 19, 6, Z - 6, X + 46, 54, Z + 6), lambda x, y, z: math.hypot(math.hypot(x - HX, y - HY) - BIG, z - Z) <= TUBE and x > X + 19):
        x, y, z = p
        if math.hypot(x - X, z - Z) <= R + 0.2 and x < X + 21:
            continue
        core = math.hypot(math.hypot(x - HX, y - HY) - BIG, z - Z) < TUBE - 1.25
        k.set(*p, 'air' if core else 'white_concrete')
    low = {X + 19 + i: v for i, v in enumerate([11, 11, 11, 11, 11, 11, 11, 11, 11, 12, 12, 13, 14, 15, 16, 16, 16])}
    high = {X + 19 + i: v for i, v in enumerate([41, 41, 41, 41, 41, 41, 41, 41, 41, 40, 40, 39, 38, 38, 37, 36, 35])}
    for steps in (low, high):
        for x, y in steps.items():
            for z in (Z - 1, Z, Z + 1):
                k.air(x, y + 1, z, x, y + 3, z).set(x, y, z, 'smooth_quartz')
                if k.empty(x, y - 1, z):
                    k.set(x, y - 1, z, WHITE)
    lx = X + 36
    k.fill(lx, 17, Z, lx, 37, Z, WHITE).air(lx - 1, 17, Z, lx - 1, 39, Z).ladder(lx - 1, Z, 17, 35, 'west', None)
    k.set(lx - 2, 16, Z, 'smooth_quartz')
    # From the hall up to the handle along the wall, and from the handle up on to the tea.
    twine(k, lambda y: (X, Z), 15.4, 20.2, 5, 11.5, 40, -6.5 / 40 * TAU - 0.05, 'quartz_slab', 'white_concrete')
    for i in range(3):
        for z in (Z - 1, Z, Z + 1):
            k.air(X + 18 - i, 42 + i, z, X + 18 - i, 46, z).set(X + 18 - i, 41 + i, z, 'quartz_stairs[facing=west]' if i < 2 else 'brown_mushroom_block').set(X + 18 - i, 40 + i, z, WHITE)

    # biscuits, as high as the handle. One leans against the others
    RUSK = {'stripped_oak_wood': 6, 'oak_planks': 1}

    def rusk(rule, along):
        """A biscuit with holes in it in rows and a thicker edge."""
        return lambda x, y, z: 'spruce_planks' if rule(x, y, z) < -2 and (along(x, y, z)[0] % 5 < 1 and along(x, y, z)[1] % 5 < 1) else RUSK
    for i, (bx, bz, r) in enumerate(((91, 47, 13), (90, 45, 12.6), (91, 47, 12.4), (90, 46, 11.9))):
        k.lump((bx - 14, 1 + i * 4, bz - 14, min(105, bx + 14), 4 + i * 4, bz + 14), lambda x, y, z: math.hypot(x - bx, z - bz) - r + (0.7 if y % 4 == 0 else 0) + 0.3 * abs(math.sin(math.atan2(z - bz, x - bx) * 16)),
               rusk(lambda x, y, z: math.hypot(x - bx, z - bz) - r, lambda x, y, z: (x - bx + 40, z - bz + 40)))
    lean = turned((91, 8.4, 66.6), 0, -45, 0)
    k.lump((78, 1, 54, 104, 20, 80), lambda x, y, z: max(math.hypot(lean(x, y, z)[0], lean(x, y, z)[1]) - 12, abs(lean(x, y, z)[2]) - 1.7), rusk(lambda x, y, z: math.hypot(lean(x, y, z)[0], lean(x, y, z)[1]) - 12, lambda x, y, z: (lean(x, y, z)[0] + 40, lean(x, y, z)[1] + 40)))
    for i in range(17):
        z = next((z for z in range(82, 54, -1) if not k.empty(91, i, z) and k.empty(91, i + 1, z)), None) if i else None
        if z:
            for x in (90, 91, 92):
                k.set(x, i, z, 'oak_stairs[facing=north]').air(x, i + 1, z, x, i + 3, z)
    k.air(79, 17, 43, 84, 20, 49)
    for x in range(77, 83):
        for z in range(43, 50):
            if k.name(x, 17, z) in ('white_concrete', '') and x != lx:
                k.air(x, 17, z, x, 19, z)
            if k.empty(x, 16, z) and x < 82:
                k.set(x, 16, z, WHITE)
    k.fill(lx, 17, Z, lx, 37, Z, WHITE)

    # the string. Outside it goes down to its tag, inside it goes down to the bag
    SX, SZ = X + 17, Z + 19

    def twist(i):
        return 'white_wool' if (i // 2) % 2 else 'light_gray_wool'
    for y in range(1, 57):
        k.set(SX, y, SZ, twist(y))
    k.air(SX, 1, SZ - 1, SX, 59, SZ - 1).ladder(SX, SZ - 1, 1, 55, 'north', None)
    for x in range(SX - 9, SX + 10):
        for y in range(1, 24):
            ink = said('TEA', x - SX, y - 13) or 5 <= y <= 9 and abs(math.hypot((x - SX) / 1.6, y - 7) - 2.2) < 0.7
            k.set(x, y, SZ, 'green_concrete' if ink or y in (1, 23) or abs(x - SX) == 9 else 'smooth_quartz')
    k.fill(SX - 1, 24, SZ, SX + 1, 24, SZ, 'iron_block')
    for i in range(0, 47):
        t = i / 46
        r = 25.5 - 24 * t
        x, z = X + r * (SX - X) / 25.5, Z + r * (SZ - Z) / 25.5
        half = round(2 * (56 - max(0, t - 0.16) / 0.84 * 12.5))
        for w in (-1, 0, 1):
            a, b = round(x - w * 0.74), round(z + w * 0.66)
            if (a, b) == (SX, SZ - 1):
                continue
            y = (half - 1) // 2
            k.set(a, y, b, twist(i // 2)).air(a, y + 1, b, a, y + 3, b)
            if half % 2 == 0:
                k.set(a, y + 1, b, 'smooth_quartz_slab')
    for y in range(35, TEA + 2):
        k.set(X, y, Z, twist(y))
    k.air(X + 1, 34, Z, X + 1, TEA + 2, Z)

    def bag(x, y, z):
        u, v = (x - X) / 9.6, (y - 25.5) / 11
        return 1 if abs(u) >= 1 or abs(v) >= 1 else abs(z - Z) - 5.4 * math.sqrt(1 - u * u) * (1 - v * v) ** 0.35 - 0.5
    k.solid((X - 10, 14, Z - 7, X + 10, 37, Z + 7), bag, [lambda x, y, z: 'brown_wool' if y < 21 + 2 * grain(x, 0, z, 3) and (x + y) % 2 else 'light_gray_wool' if (x + y * 2) % 5 == 0 else 'white_wool'], 'air')
    for p in cells((X - 9, 15, Z - 6, X + 9, 19, Z + 6), lambda x, y, z: k.empty(x, y, z) and bag(x, y, z) <= 0):
        k.set(*p, 'podzol' if p[1] == 19 else 'coarse_dirt')
    k.fill(X, 20, Z, X, 37, Z, 'white_wool').air(X + 1, 20, Z, X + 1, TEA + 2, Z).ladder(X + 1, Z, 20, TEA, 'east', None)
    k.loot(X - 6, 20, Z, 'east').set(X - 6, 20, Z + 2, LAMP).set(X + 5, 20, Z - 2, 'brown_wool').set(X + 6, 20, Z - 1, 'brown_wool').set(X + 5, 21, Z - 2, 'brown_wool')
    k.note(X - 4, 20, Z - 2, 'In the Bag', 'It was left in for the whole of the meeting. By item nine one could have stood a spoon up in it.',
           'I have put the strong stuff where nobody stirs.', facing='south')

    # the hall, for those who take it without sugar and those who do not
    k.lamps(36, (X - 11, Z - 8), (X + 9, Z - 11), (X - 9, Z + 11), (X + 6, Z + 13)).lamps(24, (X - 14, Z + 2), (X + 3, Z - 15), (X - 2, Z + 15))
    for x, z, h in ((X - 14, Z - 6, 3), (X - 11, Z - 10, 3), (X - 14, Z - 9, 6), (X + 6, Z + 12, 3), (X - 3, Z - 14, 3)):
        k.fill(x - 1, h - 3 + 5, z - 1, x + 1, h + 4, z + 1, {'snow_block': 4, 'calcite': 1})
    k.table(X - 3, 5, Z + 6, 5, 3, 'birch', ('cake', '', 'candle[candles=3,lit=true]', '', 'flower_pot')).chair(X - 4, 5, Z + 7, 'east', 'birch_stairs').chair(X + 2, 5, Z + 7, 'west', 'birch_stairs')
    k.bed(X - 12, 5, Z + 8, 'west', 'light_gray').bed(X - 12, 5, Z + 11, 'west', 'blue').set(X - 13, 5, Z + 10, 'barrel[facing=up]').set(X - 13, 6, Z + 10, LAMP).set(X + 11, 5, Z + 12, 'smoker[facing=north]').set(X + 12, 5, Z + 11, 'crafting_table').set(X + 13, 5, Z + 9, 'barrel[facing=west]').set(X + 3, 5, Z - 3, 'water_cauldron[level=2]')
    k.loot(X - 16, 5, Z, 'east', kind='barrel')

    # what is on the report: the rings of other days, and a yellow note
    desk(k, lambda x, z: max(abs(x - 52.5) / 54, abs(z - 47.5) / 49), margin=8)
    for x0, z0, r in ((16, 80, 12.5), (31, 84, 11.6)):
        for x in range(106):
            for z in range(96):
                d, a = math.hypot(x - x0, z - z0), math.atan2(z - z0, x - x0)
                if abs(d - r) < 0.9 + 0.5 * math.sin(a * 3 + r) and k.name(x, 0, z) and math.sin(a * 7 + x0) > -0.93:
                    k.set(x, 0, z, 'brown_terracotta' if (x + z) % 3 else 'packed_mud')
    for u in range(-13, 14):
        for i in range(0, 60):
            t = i / 59
            y, z = 1 + 25 * t ** 1.35, 88 - 9 * math.sin(t * 1.9) + 3.5 * t * t
            v = 27 * t
            ink = any(said(line, u, v - at) for line, at in (('WHO', 20), ('DRANK', 13), ('MY TEA', 6)))
            k.set(76 + u, y, z, 'gray_concrete' if ink else 'yellow_concrete')
    k.set(72, 1, 74, 'campfire[lit=true]').bench(70, 1, 70, 'south', 3, 'birch_stairs')
    k.note(84, 1, 82, 'On the Mug', 'It is marked. It was marked twice. Somebody has drunk out of it every day all the same, and from below.',
           'There is a skin on it one can stand on. We have stood on it. It gives a little.', facing='south')
    k.finish(ground=PAGE)


# the cradle

def cradle(c):
    k = Giant(c.build('margin_cradle', (108, 78, 60), 'five steel balls on strings that somebody keeps on a desk to look at. The meeting has gone on for so long that the first of them has stopped in the air. The four that hang are rooms one can walk through, and the way to the fifth is up the frame and down its string'))
    seed(k, 'cradle')
    STEEL, SHINE, CORD = 'iron_block', 'smooth_quartz', 'light_gray_wool'
    X0, X1, Z0, Z1, TOP, M, B = 26, 103, 10, 50, 64, 30, 8
    R, LOW, GAP = 7.7, 24, 15
    # the board it stands on, and what it says
    lit, wide = pixels('ANY OTHER BUSINESS')
    for x in range(17, 108):
        for z in range(3, 58):
            e = max(abs(x - 62.5) - 45, abs(z - M) - 27)
            for y in range(0, B):
                if e <= (0 if y < B - 1 else -1):
                    k.set(x, y, z, 'black_concrete' if e > -1.5 else 'polished_blackstone')
    for u, v in lit:
        k.set(63 - wide // 2 + u, 6 - v, 57, 'gold_block')
    # the frame: two bows of bright pipe with a rail along the top on either side
    for z in (Z0, Z1):
        path = smooth([(X0, B, z), (X0, 22, z), (X0, 42, z), (X0, 56, z), (X0 + 3, TOP - 2, z), (X0 + 10, TOP, z), (X0 + 24, TOP, z), (X1 - 24, TOP, z), (X1 - 10, TOP, z), (X1 - 3, TOP - 2, z), (X1, 56, z), (X1, 42, z), (X1, 22, z), (X1, B, z)], 20)
        for q in path:
            k.lump((round(q[0]) - 3, max(1, round(q[1]) - 3), z - 3, round(q[0]) + 3, round(q[1]) + 3, z + 3), lambda x, y, w: math.dist((x, y, w), q) - 2.2, lambda x, y, w: SHINE if (x - q[0]) - (w - z) < -1.6 else STEEL)
    # the balls. Four hang where they should, the fifth is as far out as somebody pulled it
    spots = [(95 - i * GAP, LOW, M) for i in range(4)]
    PIVOT, a = 95 - 4 * GAP, math.radians(44)
    long_ = TOP - LOW
    spots.append((PIVOT - long_ * math.sin(a), TOP - long_ * math.cos(a), M))
    for i, (bx, by, bz) in enumerate(spots):
        def skin(x, y, z):
            u, v, w = x - bx, y - by, z - bz
            glint = min(math.dist((u, v, w), (-3.0, 4.6, s_ * 5.6)) for s_ in (-1, 1)) < 2.9
            return SHINE if glint else 'gray_concrete' if v < -5.6 else 'light_gray_concrete' if v < -3.4 or -1.4 < v < -0.4 else STEEL
        k.solid((max(0, round(bx) - 9), max(B + 1, round(by) - 9), bz - 9, round(bx) + 9, round(by) + 9, bz + 9), lambda x, y, z: math.dist((x, y, z), (bx, by, bz)) - R, [skin], 'air')
        for x in range(round(bx) - 8, round(bx) + 9):
            for z in range(bz - 8, bz + 9):
                y = round(by) - 4
                if x >= 0 and k.empty(x, y, z) and math.dist((x, y, z), (bx, by, bz)) < R - 1:
                    k.set(x, y, z, 'birch_planks')
        # Two strings to every ball, one from either rail.
        x1 = PIVOT if i == 4 else bx
        for z in (Z0, Z1):
            if not (i == 4 and z == Z1):
                k.line((round(bx), round(by + R), bz), (x1, TOP, z), CORD)
    # Where two of them touch one can go through.
    for i in range(3):
        x0 = 95 - i * GAP - GAP // 2
        for x in range(x0 - 2, x0 + 3):
            for y in range(LOW - 5, LOW + 2):
                for z in range(M - 3, M + 4):
                    d = math.hypot(y - LOW + 1.6, z - M)
                    if d < 3.4:
                        k.set(x, y, z, 'air' if abs(z - M) < 2 and LOW - 4 < y < LOW else 'birch_planks' if y == LOW - 4 and abs(z - M) < 2 else 'gray_concrete' if k.empty(x, y, z) or d > 2.2 else 'air')
    # What it looked like on the way, the way one draws that.
    for t in (15, 29):
        b = math.radians(t)
        gx, gy = PIVOT - long_ * math.sin(b), TOP - long_ * math.cos(b)
        for i in range(56):
            q = TAU * i / 56
            if i % 7 < 5 and math.dist((gx + R * math.cos(q), gy + R * math.sin(q)), spots[4][:2]) > R + 0.6:
                k.soft(gx + R * math.cos(q), gy + R * math.sin(q), M, GHOST)

    # in by the first of them, up a stair of old reports
    for i in range(7):
        k.fill(10 + i, 0, 26 - (i // 2) % 2, 10 + i, i, 34 + (i // 2) % 2, ('red_concrete', 'light_blue_concrete', 'yellow_concrete', 'light_gray_concrete')[i // 2] if i % 2 else WHITE)
        for z in (29, 30, 31):
            k.set(10 + i, i + 1, z, 'quartz_stairs[facing=east]')
    k.fill(17, 0, 28, 18, B - 1, 32, 'polished_blackstone')
    for i in range(12):
        k.fill(91 - (i // 3) % 2, B, 50 - i, 99, B + i, 50 - i, ('light_blue_concrete', 'red_concrete', 'yellow_concrete', 'light_gray_concrete')[i // 3] if i % 3 != 1 else WHITE)
        for x in (94, 95, 96):
            k.set(x, B + i, 50 - i, 'quartz_stairs[facing=north]')
    for z in range(M + 4, 40):
        for x in (94, 95, 96):
            k.air(x, LOW - 3, z, x, LOW - 1, z)
            if k.empty(x, LOW - 4, z):
                k.set(x, LOW - 4, z, SHINE)

    # up a cord to the rail, along that and down the string to the one in the air
    cx = 66
    k.fill(cx, B, Z1 + 3, cx, TOP + 2, Z1 + 3, CORD).ladder(cx, Z1 + 4, B, TOP + 2, 'south', None)
    k.fill(cx - 1, TOP + 2, Z1 + 1, cx + 1, TOP + 2, Z1 + 3, SHINE)
    for x in range(PIVOT - 2, cx + 2):
        for z in (Z1 - 1, Z1, Z1 + 1):
            k.set(x, TOP + 2, z, 'light_gray_concrete' if x % 4 == 0 else SHINE).air(x, TOP + 3, z, x, TOP + 5, z)
    bx, by, bz = spots[4]
    ty = round(by + R)
    n = 2 * (TOP + 2 - ty)
    for i in range(n + 1):
        t = i / n
        half = 2 * (TOP + 3) - i
        for q in (0, 0.5):
            t = min(1, (i + q) / n)
            x, z = PIVOT - 1 + (bx + 2 - PIVOT + 1) * t, Z1 - 2 + (bz + 1 - Z1 + 2) * t
            for w in (-0.6, 0.4):
                px, pz = round(x + w * 0.55), round(z - w * 0.82)
                y = half // 2 - 1
                k.set(px, y, pz, CORD if (i // 4) % 2 else 'white_wool').air(px, y + 1, pz, px, y + 4, pz)
                if half % 2:
                    k.set(px, y + 1, pz, 'smooth_quartz_slab')
    fx, fl = round(bx), round(by) - 4
    k.fill(fx - 1, fl, bz, fx - 1, ty - 1, bz, 'stripped_birch_log[axis=y]').air(fx, fl + 1, bz, fx, ty + 3, bz).ladder(fx, bz, fl + 1, ty, 'east', None)
    k.set(fx - 1, ty, bz, STEEL)

    # the rooms. In the second the meeting is still going on
    f = LOW - 3
    b1, b2, b3, b4 = [q[0] for q in spots[:4]]
    for q in (b1, b2, b3, b4):
        k.lamps(LOW + 4, (q - 3, M + 2), (q + 3, M - 2))
    k.set(b1 + 5, f, M - 2, 'barrel[facing=west]').set(b1 + 5, f, M + 1, 'barrel[facing=up]').set(b1 + 5, f + 1, M + 1, LAMP).set(b1 - 1, f, M - 5, 'crafting_table').set(b1, f, M - 5, 'cartography_table')
    k.fill(b2 - 1, f, M - 5, b2 + 1, f, M - 3, 'birch_planks').fill(b2 - 1, f, M + 3, b2 + 1, f, M + 5, 'birch_planks')
    for x, z, way in ((b2 - 2, M - 4, 'east'), (b2 + 2, M - 4, 'west'), (b2 - 2, M + 4, 'east'), (b2 + 2, M + 4, 'west')):
        k.chair(x, f, z, way, 'birch_stairs')
    k.set(b2, f + 1, M - 4, 'candle[candles=3,lit=true]').set(b2, f + 1, M + 4, 'cake').set(b2 + 1, f + 1, M + 3, 'flower_pot')
    k.bed(b3 - 2, f, M - 4, 'north', 'light_gray').bed(b3 + 1, f, M - 4, 'north', 'blue').set(b3, f, M - 5, 'barrel[facing=up]').set(b3, f + 1, M - 5, LAMP).bed(b3 - 2, f, M + 4, 'south', 'white').set(b3 + 1, f, M + 5, 'barrel[facing=up]')
    k.set(b4 - 5, f, M, 'smoker[facing=east]').set(b4 - 5, f, M - 1, 'water_cauldron[level=2]').set(b4 - 5, f, M + 1, 'barrel[facing=east]').table(b4 - 1, f, M + 3, 3, 2, 'birch', ('cake', '', 'candle[candles=2,lit=true]'))
    k.loot(b4 + 1, f, M - 5, 'south', kind='barrel')
    k.note(b2, f, M - 2, 'Item Nine', 'Any other business. There was some. It was four minutes past three when it was raised.',
           'We are still on it. Nobody has looked at the clock for a while, because then one would have to say something.', facing='south')
    k.loot(fx + 4, fl + 1, bz, 'west').set(fx + 3, fl + 1, bz + 3, LAMP).set(fx + 2, fl + 1, bz - 4, 'white_wool').set(fx + 1, fl + 1, bz - 4, 'white_wool')
    k.note(fx + 2, fl + 1, bz + 4, 'Left the Room', 'I said I would only be a moment. As long as this one is up here it is still that moment.',
           'If it comes down they will all have to go home.', facing='north')
    desk(k, lambda x, z: max(abs(x - 53.5) / 55, abs(z - 29.5) / 31), margin=8)
    for x, z in ((8, 50), (8, 12), (14, 30)):
        k.lamp(x, 1, z, 4, 'birch_fence')
    k.finish(ground=PAGE)
