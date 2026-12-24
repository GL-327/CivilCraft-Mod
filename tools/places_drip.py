"""What stands in The Drip (F3), on the skin of one drop that has not landed yet. It is all of it something that somebody put out for it to fall into, or
brought along against the wet. None of it has been needed so far. copy_f3.py calls draw(c).

The front of every drawing is its south side. Nothing is built up under a place here, it floats, so whatever is drawn has to hold by itself."""

import math

from places_forms import pixels
from places_giant import TAU, Giant, brick, cells, grain, inside, lerp, outof, rod, seed, smooth, spun, turned, twine

SKIN, LENS, SPLASH, BEAD = 'cc:drip_skin', 'cc:drip_lens', 'cc:drip_splash', 'cc:drip_bead'
DARK, LAMP, HANG, CHAIN = 'black_concrete', 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
PLANK, CHROME = 'spruce_planks', 'iron_block'
YARD = {SKIN: 7, SPLASH: 1}


def draw(c):
    for place in (drop, gauge, tumbler, pan, wand, sponge, tap, mask):
        place(c)


def floor(k, reach, edge=6, block=None):
    return k.lawn(block or YARD, reach, edge=edge)


def rings(k, cx, cz, marks, y=0):
    """The rings that will run out from where it lands, drawn on the skin beforehand."""
    for r, wide in marks:
        for x in range(math.floor(cx - r - 2), math.ceil(cx + r + 3)):
            for z in range(math.floor(cz - r - 2), math.ceil(cz + r + 3)):
                if abs(math.hypot(x - cx, z - cz) - r) <= wide and k.get(x, y, z) is not None:
                    k.set(x, y, z, SPLASH)


def tube(k, path, r, skin, inner=None, fill=None, hollow=0.0):
    """A pipe along some marks, hollow when asked. Returns its cells."""
    line = smooth(path, 8)
    out = {}
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        lo = [math.floor(min(a[n], b[n]) - r) for n in range(3)]
        hi = [math.ceil(max(a[n], b[n]) + r) for n in range(3)]
        for p in cells((*lo, *hi), lambda *p: rod(p, a, b, r) <= 0):
            out[p] = min(out.get(p, 9), rod(p, a, b, r))
    for p, d in out.items():
        if hollow and d < -(r - hollow):
            k.set(*p, 'air') if fill is None else k.set(*p, fill)
        else:
            k.set(*p, skin(*p) if callable(skin) else skin)
    return out


# the drop

def window(k, x, y, z, w, h, lit):
    """A sash window of a guest house in a wall that looks south at z."""
    k.fill(x - 1, y - 2, z + 1, x + w, y - 1, z + 2, 'smooth_quartz').fill(x - 1, y + h, z + 1, x + w, y + h + 1, z + 1, 'smooth_quartz')
    for a in range(w):
        for b in range(h):
            bar = a in (0, w - 1) or b in (0, h - 1, h // 2) or a == w // 2
            k.set(x + a, y + b, z, 'smooth_quartz' if bar else 'glass').set(x + a, y + b, z - 1, 'smooth_quartz' if bar else ('white_wool' if a < 3 or a > w - 4 else 'yellow_stained_glass') if lit else 'gray_wool')
            if not bar and lit and 3 <= a <= w - 4:
                k.set(x + a, y + b, z - 2, 'shroomlight' if (a + b) % 5 == 0 else 'yellow_terracotta')


def drop(c):
    k = seed(Giant(c.build('drip_the_drop', (100, 100, 72), 'the drop itself, on the lip of a gutter. It has been about to let go for as long as anybody has watched it. The guest house it hangs from is in it as well, the other way up, with a light on. The rings are drawn '
                           'already for where it will land, and a sign has been put out')), 'drop')
    F, CX, CZ, GY = 14, 44, 27, 86
    floor(k, lambda x, z: max(abs(x - 49.5) / 51, abs(z - 38) / 37))
    # The front of the house, from the pavement up to the gutter.
    for x in range(4, 96):
        for y in range(1, 98):
            if y > 95 + 1.6 * math.sin(x * 0.3) or y > 88 and (x + y) % 3 == 0 and x % 7 > 4:
                continue
            quoin = x < 9 + (y // 4) % 2 * 3 or x > 90 - (y // 4) % 2 * 3
            band = y in (30, 31, 58, 59)
            k.fill(x, y, F - 3, x, y, F - 1, PLANK if y % 9 == 0 else 'light_gray_terracotta')
            k.set(x, y, F, 'smooth_quartz' if quoin or band else 'white_terracotta' if grain(x, y, 0, 2.5) > -0.6 else 'light_gray_terracotta')
    for y in (8, 36, 64):
        for n, x in enumerate((14, 38, 74)):
            if (y, n) != (8, 1):
                window(k, x, y, F, 11, 17, (y, n) in ((36, 1), (64, 2)))
    k.fill(37, 1, F - 1, 50, 24, F, 'smooth_quartz').fill(39, 1, F, 48, 22, F, 'cyan_terracotta').fill(39, 1, F + 1, 48, 1, F + 5, 'smooth_quartz').set(46, 11, F + 1, 'gold_block')
    lit, wide = pixels('VACANCY')
    for i, j in lit:
        k.set(63 - wide // 2 + i, 34 - j, F + 1, DARK)
    # The gutter: half a pipe on brackets, with the downpipe at its far end.
    for x in range(2, 98):
        for y in range(GY - 5, GY + 1):
            for z in range(F + 1, F + 14):
                d = math.hypot(z - F - 7, y - GY)
                if 4.6 <= d <= 6.2 and y <= GY:
                    k.set(x, y, z, 'polished_deepslate' if x % 16 else 'deepslate_tiles')
                elif d < 4.6 and y == GY - 4:
                    k.set(x, y, z, 'water' if 6 < x < 86 else 'polished_deepslate')
                elif d < 4.6 and x in (2, 97):
                    k.set(x, y, z, 'polished_deepslate')
        k.set(x, GY + 1, F + 1, 'polished_deepslate')
    k.fill(90, 1, F + 4, 94, GY - 5, F + 8, 'polished_deepslate').air(91, 1, F + 5, 93, GY + 3, F + 7)
    for y in range(6, GY - 6, 16):
        k.fill(89, y, F + 1, 95, y + 1, F + 9, 'deepslate_tiles').air(91, y, F + 5, 93, y + 1, F + 7)
    k.air(91, 1, F + 8, 93, 4, F + 9).ladder(91, F + 6, 1, GY - 4, 'east', None).air(90, GY - 3, F + 6, 90, GY - 1, F + 6)
    # The drop: a neck at the lip, and a round belly with the evening in it.
    hang = [(38, 0.6), (39, 7.0), (42, 12.0), (47, 15.4), (53, 16.6), (59, 15.2), (65, 11.6), (70, 7.8), (75, 5.2), (80, 4.4), (84, 4.4)]
    out = lambda y: CZ + 6.5 * max(0.0, min(1.0, (76 - y) / 22)) ** 1.4
    belly = lambda x, y, z: spun((x - CX, y, z - out(y)), hang)

    def glass(x, y, z):
        a = math.atan2(z - out(y), x - CX)
        if abs(a - 2.1) < 0.2 and 46 < y < 66 or abs(a - 2.1) < 0.25 and 42 < y < 45:
            return 'white_stained_glass'
        return 'light_blue_stained_glass' if y < 52 or grain(x, y, z, 3) > 0 else 'glass'
    body = k.solid((CX - 18, 38, CZ - 14, CX + 18, 84, CZ + 26), belly, [glass], 'air')
    for x, y, z in body:
        if y <= 42 and k.empty(x, y, z):
            k.set(x, y, z, 'light_blue_stained_glass')
    # The house in the house, on its head.
    TOP, HZ = 63, CZ + 6
    for x in range(CX - 7, CX + 8):
        for z in range(HZ - 5, HZ + 4):
            for y in range(TOP - 12, TOP + 1):
                if x in (CX - 7, CX + 7) or z in (HZ - 5, HZ + 3) or y == TOP:
                    win = z == HZ + 3 and (x - CX) % 4 in (1, 2) and (TOP - y) % 5 in (1, 2)
                    k.set(x, y, z, 'yellow_stained_glass' if win else 'white_terracotta')
            for y in range(TOP - 12 - max(0, 4 - abs(x - CX) // 2), TOP - 12):
                k.set(x, y, z, 'polished_deepslate')
    k.set(CX - 2, TOP - 1, HZ - 1, HANG).set(CX + 3, TOP - 1, HZ, HANG)
    k.fill(CX - 1, TOP + 1, HZ - 1, CX - 1, TOP + 5, HZ - 1, 'bricks').fill(CX - 5, TOP - 19, HZ - 1, CX - 5, TOP - 14, HZ - 1, 'bricks')
    # In by the lip: down the neck, over the little house and round it to the bottom.
    lx, lz = CX - 1, CZ - 1
    for y in range(TOP + 1, GY + 1):
        k.fill(lx, y, lz - 1, lx, y, lz - 1, 'light_blue_stained_glass' if y < GY - 5 else 'polished_deepslate').air(lx, y, lz, lx, y, lz)
        if (lx + 1, y, lz) in body and belly(lx + 1, y, lz) < -1.0:
            k.air(lx + 1, y, lz, lx + 1, y, lz)
    k.ladder(lx, lz, TOP + 1, GY, 'south', None)
    # Wet leaves have gathered where it hangs. One gets over the edge on them.
    for i in range(4):
        k.fill(lx - 2, GY - 3, lz - 5 + i, lx + 2, GY - 3 + i, lz - 5 + i, 'moss_block')
    k.air(lx - 2, GY + 1, lz - 4, lx + 2, GY + 5, lz + 1)
    for p in body:
        if p[1] == TOP and k.empty(*p) and belly(*p) < -1.0:
            k.set(*p, 'light_blue_stained_glass')
    k.fill(CX + 9, 44, HZ - 1, CX + 9, TOP, HZ - 1, 'light_blue_stained_glass').air(CX + 9, 44, HZ, CX + 9, TOP, HZ).ladder(CX + 9, HZ, 44, TOP, 'south', None).air(CX + 9, TOP + 1, HZ, CX + 9, TOP + 3, HZ)
    for p in body:
        if p[1] == 43 and k.empty(*p):
            k.set(*p, 'light_blue_stained_glass')
    k.loot(CX - 5, 44, HZ + 5, 'north', table='drip_high').set(CX - 8, 44, HZ + 3, LAMP).set(CX + 6, 44, HZ - 6, LAMP)
    k.note(CX + 2, 44, HZ + 7, 'Vacancy', 'There is a guest house in it. Every room in it is taken. In every window somebody is getting ready for bed on the ceiling.',
           'We knocked on the roof, which is the floor. A light went on.', facing='north')
    k.loot(CX + 4, TOP + 1, HZ - 1, 'west', kind='barrel')
    # The board over the door has room on it, and the sign has been put out for what has not happened.
    SX, SZ = 78, 52
    for i in range(22):
        w = 8 - i // 5
        for s_ in (-1, 1):
            z = SZ + s_ * round((22 - i) * 0.36)
            k.fill(SX - w, 1 + i, z, SX + w, 1 + i, z, 'yellow_concrete')
    for s_ in (-1, 1):
        for x, y in ((0, 17), (0, 16), (1, 16), (-1, 14), (0, 14), (1, 13), (2, 12), (3, 11), (-2, 13), (-3, 12), (1, 11), (0, 10), (-1, 9), (-2, 8), (2, 9), (3, 8), (4, 8), (-3, 5), (-2, 5), (-1, 5), (0, 5), (1, 5), (2, 5), (3, 5)):
            z = SZ + s_ * round((22 - y) * 0.36)
            k.set(SX + x * s_, 1 + y, z, DARK)
    k.loot(SX, 1, SZ, 'east', kind='barrel').set(SX + 3, 1, SZ, LAMP).crates(SX - 4, 1, SZ, 3, spread=1)
    rings(k, CX, HZ + 6, ((6, 0.8), (13, 0.7), (20, 0.6)))
    k.note(CX - 16, 1, 58, 'Subject Record', 'Copy F-3. Subject: one drop, falling from E-3. Not yet landed.\nIt was on the lip of a gutter on the front of a guest house. It had been there a while. The contractor said it was the one thing nearest the mouth that was still deciding.',
           'It has not let go. We have walked round it. It is the same size as it was.', 'The rings on the ground are not ours. They were here when we came and they are drawn for something that has not happened.', facing='south')
    k.loot(20, 1, 20, 'south')
    k.zone('subject', CX, 1, 56, CX, 1, 56)
    k.finish(ground=SKIN)


# the glass they read every morning

def gauge(c):
    k = seed(Giant(c.build('drip_gauge', (74, 104, 74), 'the glass they read every morning. It was put out to measure what comes down and nothing has. The figures on it run from 480 to nought, and nought is at the top')), 'gauge')
    C = 36.5
    floor(k, lambda x, z: math.hypot(x - C, z - C) / 38)
    # A foot with six sides, a tall glass, a funnel as wide as a barn.
    six = lambda x, z: max(abs(x - C), abs(x - C) * 0.5 + abs(z - C) * 0.866)
    for x, y, z in cells((12, 1, 12, 62, 5, 62), lambda x, y, z: six(x, z) <= 22 - (y > 2) * 1.4 - (y > 4) * 4):
        k.set(x, y, z, 'white_concrete' if y < 5 else 'light_gray_concrete')
    k.solid((22, 6, 22, 51, 77, 51), lambda x, y, z: math.hypot(x - C, z - C) - 13.4, [lambda x, y, z: 'white_stained_glass' if abs(abs(math.degrees(math.atan2(x - C, z - C))) - 130) < 5 else 'light_blue_stained_glass' if grain(x, y, z, 4) > 0.2 else 'glass'], 'air')
    for x, y, z in cells((22, 6, 22, 51, 77, 51), lambda x, y, z: y in (6, 77) and math.hypot(x - C, z - C) <= 12.0):
        k.air(x, y, z, x, y, z)
    # The scale is a board on its front. Nought is at the top.
    k.fill(28, 13, 49, 45, 75, 50, 'white_concrete').frame(28, 13, 50, 45, 75, 50, 'light_gray_concrete')
    for n in range(15):
        y = 15 + n * 4
        k.fill(42 if n % 3 else 40, y, 51, 44, y, 51, DARK)
    for n, text in enumerate(('480', '360', '240', '120', '0')):
        lit, wide = pixels(text)
        for i, j in lit:
            k.set(29 + (11 - wide) + i, 17 + n * 12 - j, 51, 'red_concrete')
    table = [(76, 13.4), (79, 13.8), (94, 32.0), (97, 32.6), (100, 32.6)]
    for x, y, z in cells((2, 76, 2, 72, 100, 72), lambda x, y, z: lerp(table, y) - 2.4 <= math.hypot(x - C, z - C) <= lerp(table, y)):
        k.set(x, y, z, 'light_blue_concrete' if y >= 97 else 'white_concrete' if math.hypot(x - C, z - C) > lerp(table, y) - 1.2 else 'smooth_quartz')
    for x, y, z in cells((2, 93, 2, 72, 100, 72), lambda x, y, z: math.hypot(x - C, z - C) < lerp(table, y) - 1.2):
        k.air(x, y, z, x, y, z)
    # In at the front, round and round inside, and out by the funnel.
    k.fill(33, 5, 48, 40, 5, 58, 'light_gray_concrete').air(34, 6, 47, 39, 10, 52)
    for i in range(5):
        k.fill(33, 1, 59 + i, 40, 5 - i, 59 + i, 'white_concrete').fill(33, 5 - i, 59 + i, 40, 5 - i, 59 + i, 'smooth_quartz_stairs[facing=north]').air(33, 6 - i, 59 + i, 40, 9 - i, 59 + i)
    for x, y, z in cells((22, 5, 22, 51, 5, 51), lambda x, y, z: math.hypot(x - C, z - C) <= 12.4):
        k.set(x, y, z, 'light_blue_stained_glass' if math.hypot(x - C, z - C) > 6 else 'smooth_quartz')
    twine(k, lambda h: (C, C), 7.6, 11.6, 6, 77, 22, 0.9, 'spruce_slab')
    k.fill(36, 12, 36, 37, 12, 37, 'gold_block').solid((32, 6, 32, 41, 14, 41), lambda x, y, z: spun((x - C, y, z - C), [(7, 0.6), (10, 2.6), (13, 2.0)]), ['gold_block'], 'gold_block')
    k.fill(36, 14, 36, 36, 77, 36, CHAIN).fill(30, 78, 36, 43, 78, 37, 'spruce_planks').fill(24, 78, 36, 30, 78, 37, 'spruce_planks').fill(43, 78, 36, 49, 78, 37, 'spruce_planks')
    for x in range(25, 33):
        for z in range(38, 43):
            if math.hypot(x - C, z - C) < 11.6 and k.empty(x, 77, z) and k.empty(x, 76, z):
                k.set(x, 77, z, PLANK)
    for a in (0.6, 2.7, 4.7):
        x, z = C + math.cos(a) * 27.8, C + math.sin(a) * 27.8
        x, z = round(x), round(z)
        k.set(x, max(y for y in range(80, 100) if not k.empty(x, y, z)) + 1, z, LAMP)
    k.loot(36, 93, 9, 'south', table='drip_high').set(38, 93, 9, 'barrel[facing=up]')
    k.note(34, 93, 9, 'Pole Rules', 'Read it before breakfast. Read it again after. If the two numbers are the same you are not looking at the right glass.',
           'The marks are one metre apart. There are more marks than there were.', facing='south')
    k.note(44, 6, 41, 'Daily Log', 'Distance to the surface, in metres, read off the glass each morning.\nDay 1: 480. Day 2: 478. Day 3: 476. Day 4: 474.',
           'Day 238: 4. Day 239: 2. Day 240: 0.\nThe pencil is on the page. Nothing is written after it.', facing='west')
    k.loot(29, 6, 33, 'east', kind='barrel').set(29, 6, 40, LAMP).chair(43, 6, 42, 'south')
    # Where they had their breakfast in the meantime.
    k.table(56, 1, 60, 4, 2, 'spruce', ('candle[candles=2,lit=true]', 'cake')).chair(57, 1, 62, 'south').chair(58, 1, 59, 'north').crates(63, 1, 54, 4, spread=1).loot(14, 1, 60, 'south', kind='barrel')
    k.finish(ground=SKIN)


# the store under the tumbler

STORE_SUNK = 40


def tumbler(c):
    k = seed(Giant(c.build('drip_bubble_store', (60, 50, 60), 'the store they hung under the skin: a tumbler pushed under upside down, so that the air has stayed in it. It is dry to the top shelf. From above one looks down through the bottom of the glass and sees '
                           'the lamps')), 'tumbler')
    k.sunk = STORE_SUNK
    C, TOP = 29.5, STORE_SUNK
    wall = lambda y: 25.6 - 3.4 * y / TOP
    for y in range(0, TOP + 1):
        r = wall(y)
        for x in range(60):
            for z in range(60):
                d = math.hypot(x - C, z - C)
                if d > r:
                    continue
                facet = round(math.degrees(math.atan2(z - C, x - C)) / 6) % 5 == 0
                if y >= TOP - 5:
                    k.set(x, y, z, 'white_stained_glass' if d > r - 1.2 or facet and d > 12 or abs(d - 9) < 0.8 else 'light_blue_stained_glass')
                elif d > r - 1.3:
                    k.set(x, y, z, 'white_stained_glass' if facet or y in (0, 1) else 'light_blue_stained_glass' if grain(x, y, z, 5) > 0.3 else 'glass')
                else:
                    k.set(x, y, z, 'water' if y <= 3 else 'air')
    # A floor over the water with a hole to come up by, and two rounds of shelves.
    for x in range(60):
        for z in range(60):
            d = math.hypot(x - C, z - C)
            if 7.6 < d <= wall(4) - 1.3:
                k.set(x, 4, z, PLANK if (x // 5 + z) % 7 else 'dark_oak_planks')
            for y in (14, 24):
                if 15.4 < d <= wall(y) - 1.3:
                    k.set(x, y, z, PLANK if (x + z // 4) % 6 else 'dark_oak_planks')
                if 15.4 < d <= 16.4:
                    k.set(x, y + 1, z, 'spruce_fence')
    for i in range(12):
        a = TAU * i / 12 + 0.13
        x, z = round(C + math.cos(a) * 16.2), round(C + math.sin(a) * 16.2)
        k.fill(x, 5, z, x, 23, z, 'stripped_spruce_log[axis=y]')
    for y, a, b in ((5, 14, 3.6), (15, 24, 0.5)):
        x, z = round(C + math.cos(b) * 18.4), round(C + math.sin(b) * 18.4)
        k.fill(x, y, z, x, a + 1, z, 'stripped_spruce_log[axis=y]').air(x + 1, y, z, x + 1, a + 4, z).ladder(x + 1, z, y, a, 'east', None)
    # Everything they had for a year.
    for n in range(64):
        a, lev = k.rng.uniform(0, TAU), k.rng.choice((5, 15, 25))
        r = wall(lev) - 3.0
        x, z = round(C + math.cos(a) * r), round(C + math.sin(a) * r)
        for up in range(k.rng.randint(1, 4)):
            if k.empty(x, lev + up, z) and not k.empty(x, lev + up - 1, z) and k.name(x, lev + up - 1, z) not in ('ladder', 'water'):
                k.set(x, lev + up, z, k.rng.choice(('barrel[facing=up]', 'barrel[facing=south]', 'hay_block[axis=y]', 'spruce_planks', 'composter', 'white_wool', 'iron_block')))
    k.lamps(TOP - 10, (22, 22), (37, 22), (22, 37), (37, 37)).lamps(TOP - 16, (29, 29))
    k.loot(29, 5, 47, 'north').loot(45, 15, 36, 'west', kind='barrel').loot(16, 25, 22, 'east', table='drip_high')
    k.note(36, 5, 40, 'Store Book', 'Dry stores. Do not take them up to the skin. They go flat.\nBread, forty. Tins, sixty. Lamp oil, six drums. Spare air, one glass.',
           'We hung it under the skin because nothing stays on top. The first night the whole camp went out through a hole we had made by sitting down.', facing='north')
    # The way in from above: somebody has drilled the bottom of the glass.
    hx, hz = 29, 11
    k.air(hx - 2, 25, hz - 2, hx + 2, 28, hz + 2)
    k.air(hx, 25, hz, hx, TOP + 4, hz).fill(hx, 25, hz - 1, hx, TOP + 1, hz - 1, 'stripped_spruce_log[axis=y]').ladder(hx, hz, 25, TOP + 1, 'south', None)
    for x, z in ((hx - 3, hz - 3), (hx + 3, hz - 3), (hx - 3, hz + 3), (hx + 3, hz + 3)):
        k.fill(x, TOP + 1, z, x, TOP + 5, z, 'stripped_spruce_log[axis=y]')
    k.fill(hx - 4, TOP + 6, hz - 4, hx + 4, TOP + 6, hz + 4, 'orange_wool').fill(hx - 3, TOP + 7, hz - 3, hx + 3, TOP + 7, hz + 3, 'orange_wool').set(hx, TOP + 5, hz, HANG)
    k.crates(hx + 7, TOP + 1, hz + 2, 4, spread=1).set(hx - 2, TOP + 1, hz + 5, 'barrel[facing=up]')
    k.note(hx + 1, TOP + 1, hz + 4, 'Mind the Hole', 'Close it behind you. It is a glass with the air in it. It is not our air.', facing='south')
    # The glass is wider below than above. Over its shoulder is water, and over that the skin, or there would be a dry gap all round it.
    for x in range(60):
        for z in range(60):
            low = next((y for y in range(TOP + 1) if k.b.grid.get((x, y, z)) is not None), None)
            for y in range(low if low is not None else TOP + 1, TOP + 1):
                if k.b.grid.get((x, y, z)) is None:
                    k.set(x, y, z, 'water' if y < TOP else SKIN)
    k.finish(ground=None)


# the pan

def pan(c):
    k = seed(Giant(c.build('drip_landing', (108, 48, 108), 'what was put out to catch it: a saucepan as wide as a market place, with a spoon left in it. The flat dark surface comes down over the doorway in here, and the only dry spot is the foot of the jet in the middle')), 'pan')
    CX, CZ, R = 50, 56, 45
    floor(k, lambda x, z: math.hypot((x - 53.5) / 56, (z - 53.5) / 56))

    def enamel(x, y, z):
        return 'white_concrete' if (x * 7 + y * 13 + z * 11) % 29 == 0 else 'blue_concrete'
    for x in range(108):
        for z in range(108):
            d = math.hypot(x - CX, z - CZ)
            if d > R:
                continue
            k.set(x, 0, z, 'white_concrete' if grain(x, 0, z, 3) > -0.7 else 'light_gray_concrete')
            for y in range(1, 15):
                if d > R - 3.4 + (y < 4) * (0.5 * (y - 3)):
                    k.set(x, y, z, ('light_blue_concrete' if y >= 13 else enamel(x, y, z)) if d > R - 1.4 or y >= 13 else 'white_concrete')
    rings(k, CX, CZ, ((8, 0.7), (17, 0.7), (27, 0.7), (36, 0.6)))
    for x, y, z in cells((44, 0, 50, 56, 1, 62), lambda x, y, z: math.hypot(x - CX, z - CZ) <= 4.4):
        k.set(x, 0, z, 'smooth_quartz' if math.hypot(x - CX, z - CZ) < 3.4 else 'gray_concrete')
    # The enamel has come off at the front and the iron behind it has gone.
    for x in range(40, 61):
        for y in range(1, 13):
            for z in range(CZ + R - 6, 106):
                e = math.hypot((x - CX) / 7.4, (y - 3) / 6.4)
                if e <= 1 and not k.empty(x, y, z):
                    k.set(x, y, z, 'air')
                elif e <= 1.5 + 0.2 * math.sin(x * 1.3 + y) and not k.empty(x, y, z):
                    k.set(x, y, z, 'orange_terracotta' if (x + y + z) % 3 else 'brown_terracotta')
    # The handle goes up and out over the corner.
    a = math.radians(-42)
    hx, hz = CX + math.cos(a) * (R - 1), CZ + math.sin(a) * (R - 1)
    for i in range(30):
        t = i / 29
        x, y, z = hx + math.cos(a) * 26 * t, 11 + 11 * t, hz + math.sin(a) * 26 * t
        for p in cells((math.floor(x - 5), math.floor(y - 2), math.floor(z - 5), math.ceil(x + 5), math.ceil(y + 2), math.ceil(z + 5)), lambda *p: abs((p[0] - x) * math.sin(a) - (p[2] - z) * math.cos(a)) <= 3.4 and abs((p[0] - x) * math.cos(a) + (p[2] - z) * math.sin(a)) <= 1.2 and abs(p[1] - y) <= 1.1):
            hole = t > 0.86 and abs((p[0] - x) * math.sin(a) - (p[2] - z) * math.cos(a)) < 1.2 and t < 0.95
            k.set(*p, 'light_blue_concrete' if t > 0.95 else 'air' if hole else enamel(*p))
    ex, ez = hx + math.cos(a) * 20, hz + math.sin(a) * 20
    # The spoon. It is the way up to the rim.
    s0, s1 = (30, 1.6, 74), (13, 16.6, 34)
    for i in range(61):
        t = i / 60
        p = [s0[n] + (s1[n] - s0[n]) * (t * 1.12) for n in range(3)]
        r = 1.9 + 0.5 * (t > 0.95)
        for q in cells(tuple(math.floor(v - 3) for v in p) + tuple(math.ceil(v + 3) for v in p), lambda *q: math.dist(q, p) <= r):
            if q[1] >= 1:
                k.set(*q, 'stripped_spruce_wood')
    for q in cells((22, 1, 68, 44, 6, 92), lambda x, y, z: ((x - 34) / 7) ** 2 + ((y - 1) / 3.4) ** 2 + ((z - 81) / 9) ** 2 <= 1 and not ((x - 34) / 5.4) ** 2 + ((y - 4.4) / 3.0) ** 2 + ((z - 81) / 7.4) ** 2 <= 1):
        k.set(*q, 'spruce_planks')
    y = max(y for y in range(8, 30) if not k.empty(round(ex), y, round(ez)))
    k.loot(round(ex), y + 1, round(ez), 'south', table='drip_high').set(round(ex) - 2, max(q for q in range(6, 30) if not k.empty(round(ex) - 2, q, round(ez) + 1)) + 1, round(ez) + 1, LAMP)
    k.loot(24, 1, 82, 'east').loot(76, 1, 80, 'west', kind='barrel').set(24, 1, 80, LAMP).set(76, 1, 82, LAMP).set(20, 1, 40, LAMP).set(80, 1, 40, LAMP)
    k.note(58, 1, 96, 'Landing Log', 'It comes down over the doorway a little at a time, and only when it is looked at. We measured it. It is not rude about it.',
           'The only dry place is the foot of the jet in the middle. Stand there when it lands and it goes over you. Stay out of the rings when it sends them out.', facing='south')
    k.zone('floor', 24, 1, 30, 76, 1, 82).lair((50, 1, 60), (50, 1, 24))
    k.finish(ground=SKIN)


# the ring for blowing bubbles

def soap(k, x, y, z, r, turn=0.0, room=False):
    """A bubble that rests on the skin, in the colours of soap."""
    tones = ('light_blue_stained_glass', 'pink_stained_glass', 'glass', 'yellow_stained_glass', 'white_stained_glass', 'lime_stained_glass', 'light_blue_stained_glass', 'magenta_stained_glass')
    body = cells((math.floor(x - r), max(1, math.floor(y - r)), math.floor(z - r), math.ceil(x + r), math.ceil(y + r), math.ceil(z + r)), lambda *p: math.dist(p, (x, y, z)) <= r)
    for p in body:
        d = math.dist(p, (x, y, z))
        if d > r - 1.05:
            band = (p[1] - y) / r * 3.2 + 1.3 * math.sin(math.atan2(p[2] - z, p[0] - x) * 2 + turn) + 4
            shine = math.dist(p, (x - r * 0.45, y + r * 0.6, z + r * 0.62)) < r * 0.26
            k.set(*p, 'white_stained_glass' if shine else tones[int(band) % 8])
        else:
            k.air(*p, *p)
    return body


def wand(c):
    k = seed(Giant(c.build('drip_open_ring', (104, 92, 76), 'the place where the water does not close. Somebody was blowing bubbles, and the ring they blew them with stands here with nothing across it. Its shadow lies on the skin before it, and that is the hole: the '
                           'size of a doorway and as round as one')), 'wand')
    floor(k, lambda x, z: max(abs(x - 51.5) / 53, abs(z - 38) / 39))
    WX, WZ, WY, R = 54, 26, 58, 24
    TONE, DEEP = 'pink_concrete', 'magenta_concrete'
    # The ring on its stick, with teeth along the inside that nothing hangs from.
    for x, y, z in cells((WX - R - 5, WY - R - 5, WZ - 5, WX + R + 5, WY + R + 5, WZ + 5), lambda x, y, z: math.hypot(math.hypot(x - WX, y - WY) - R, z - WZ) <= 3.0):
        k.set(x, y, z, DEEP if round(math.degrees(math.atan2(y - WY, x - WX))) % 12 < 4 and math.hypot(x - WX, y - WY) < R - 0.6 else TONE)
    for i in range(30):
        a = TAU * i / 30
        for q in range(3):
            x, y = WX + math.cos(a) * (R - 3 - q), WY + math.sin(a) * (R - 3 - q)
            k.fill(round(x), round(y), WZ - 1, round(x), round(y), WZ + 1, TONE)
    k.solid((WX - 5, 1, WZ - 5, WX + 5, WY - R + 2, WZ + 5), lambda x, y, z: math.hypot(x - WX, z - WZ) - (2.6 if y > 4 else 4.4) - (0.8 if y % 6 < 2 and 10 < y < 28 else 0), [TONE], TONE)
    # The hole: what the ring throws on the skin.
    HX, HZ = WX, 52
    for x in range(HX - 16, HX + 17):
        for z in range(HZ - 16, HZ + 17):
            d = math.hypot(x - HX, z - HZ)
            if d <= 14 and k.get(x, 0, z) is not None:
                k.set(x, 0, z, SPLASH if d < 4.8 else DARK if d < 9.0 else SPLASH if d < 10.4 else LENS if d < 11.6 else SKIN)
    for i in range(12):
        a = TAU * i / 12
        if i != 3:
            x, z = round(HX + math.cos(a) * 13), round(HZ + math.sin(a) * 13)
            k.fill(x, 1, z, x, 3, z, 'stripped_spruce_wood').set(x, 4, z, LAMP if i % 3 == 0 else 'spruce_fence')
    # The bottle, with its cap beside it.
    BX, BZ = 20, 22
    k.solid((BX - 14, 1, BZ - 14, BX + 14, 40, BZ + 14), lambda x, y, z: spun((x - BX, y, z - BZ), [(1, 11.4), (3, 12.4), (22, 12.4), (27, 9.0), (30, 6.0), (38, 6.0)]), [lambda x, y, z: 'white_concrete' if 7 <= y <= 19 and z > BZ and abs(x - BX) < 9 else 'light_blue_concrete' if y < 28 else 'blue_concrete' if y % 3 else 'light_blue_concrete', 'light_blue_concrete'], 'air')
    lit, wide = pixels('POP')
    for i, j in lit:
        x = BX - wide // 2 + i
        z = BZ + 12
        k.set(x, 16 - j, max(q for q in range(BZ, BZ + 15) if not k.empty(x, 16 - j, q)) + 1, 'pink_concrete')
    k.solid((34, 1, 6, 50, 10, 22), lambda x, y, z: math.hypot(x - 42, z - 13) - 7.0 if y <= 8 else 1, [lambda x, y, z: 'pink_concrete' if round(math.degrees(math.atan2(z - 13, x - 42)) / 9) % 2 else 'magenta_concrete'], 'air')
    for x, y, z in cells((BX - 11, 2, BZ - 11, BX + 11, 2, BZ + 11), lambda x, y, z: math.hypot(x - BX, z - BZ) <= 10.4):
        k.set(x, 1, z, 'light_blue_concrete')
    k.air(BX - 1, 2, BZ + 9, BX + 1, 5, BZ + 14)
    for x, y, z in cells((BX - 11, 24, BZ - 11, BX + 11, 24, BZ + 11), lambda x, y, z: math.hypot(x - BX, z - BZ) <= 9.4):
        if k.empty(x, y, z):
            k.set(x, y, z, 'light_blue_stained_glass')
    k.fill(BX, 2, BZ - 5, BX, 38, BZ - 5, 'stripped_birch_log[axis=y]').air(BX, 2, BZ - 4, BX, 41, BZ - 4).ladder(BX, BZ - 4, 2, 38, 'south', None)
    k.crates(BX - 5, 2, BZ + 2, 5, spread=2).loot(BX + 7, 2, BZ + 2, 'west', kind='barrel').set(BX + 6, 2, BZ - 5, LAMP).set(BX - 6, 25, BZ + 2, LAMP).bed(BX + 5, 25, BZ + 3, 'east', 'pink').loot(BX - 6, 25, BZ - 1, 'east')
    k.note(BX + 3, 25, BZ + 6, 'Soap Water', 'It is nearly full. Whoever it was got as far as the seventh one.', facing='north')
    # Those that have not burst. The largest can be gone into if one breathes in first.
    big = soap(k, 86, 13.4, 54, 13.4, 0.4)
    soap(k, 20, 9.2, 58, 9.2, 1.7), soap(k, 92, 6.4, 26, 6.4, 2.6), soap(k, 36, 4.4, 66, 4.4, 0.9), soap(k, 76, 5.4, 34, 5.4, 3.3)
    for x, y, z in big:
        if y <= 3:
            k.set(x, y, z, 'white_stained_glass' if y == 3 else 'light_blue_stained_glass')
    k.air(74, 4, 52, 79, 7, 56)
    for i in range(3):
        k.fill(76 - i, 1, 52, 76 - i, 3 - i, 56, 'white_stained_glass')
    k.fill(77, 1, 52, 77, 3, 56, 'white_stained_glass')
    k.loot(92, 4, 54, 'west').set(90, 4, 48, LAMP).set(90, 4, 60, LAMP)
    k.note(86, 4, 62, 'The Seventh', 'We went in and it did not mind. Please do not touch the sides.', facing='north')
    # A ladder has been put up in the ring, to see what becomes of whoever goes through it.
    k.fill(WX, 1, WZ + 6, WX, WY - R + 6, WZ + 6, 'stripped_birch_log[axis=y]').fill(WX - 1, 1, WZ + 6, WX - 1, 2, WZ + 6, TONE)
    k.ladder(WX, WZ + 7, 1, WY - R + 6, 'south', None).fill(WX - 1, WY - R + 5, WZ + 1, WX + 1, WY - R + 5, WZ + 5, PLANK).fill(WX, WY - R + 6, WZ + 6, WX, WY - R + 6, WZ + 6, 'stripped_birch_log[axis=y]').air(WX - 1, WY - R + 6, WZ - 1, WX + 1, WY - R + 9, WZ + 5)
    top = WY + R - 5
    k.fill(WX + 1, WY - R + 5, WZ - 2, WX + 1, top, WZ - 2, 'stripped_birch_log[axis=y]').fill(WX + 1, WY - R + 5, WZ - 3, WX + 1, top + 9, WZ - 4, 'stripped_birch_log[axis=y]')
    k.air(WX + 1, WY - R + 6, WZ - 1, WX + 1, top, WZ - 1).ladder(WX + 1, WZ - 1, WY - R + 6, top, 'south', None)
    k.fill(WX - 2, top - 1, WZ - 1, WX, top - 1, WZ + 1, PLANK).fill(WX + 1, top - 1, WZ, WX + 3, top - 1, WZ + 1, PLANK).air(WX - 2, top, WZ - 1, WX, top + 2, WZ + 1).air(WX + 2, top, WZ, WX + 3, top + 2, WZ + 1)
    k.loot(WX - 2, top, WZ, 'east', table='drip_high').set(WX + 3, top, WZ + 1, LAMP)
    k.note(WX - 1, WY - R + 6, WZ + 2, 'The Ring', 'Number four went through from this side and came out on the other. We asked what it had been like. Number four said, like what?', facing='south')
    k.note(HX - 4, 1, 70, 'Thin Point', 'The ring throws a shadow and the water does not close where it lies. Whatever was here was taken whole. What is left is the hole and the posts we put round it so nobody stepped in.',
           'If you are reading this you know what the next copy is made of. It is the doorway, and nothing else. It is the same hole every time and every copy is that hole a little further on.', facing='south')
    k.zone('thin', HX - 4, 1, HZ - 4, HX + 4, 3, HZ + 4)
    k.finish(ground=SKIN)


# the sponge

def sponge(c):
    k = seed(Giant(c.build('drip_post', (92, 44, 66), 'the camp MFLUX left in the sponge it had brought along to be on the safe side. It is as dry as on the day it was bought. Every hole in it leads to the next')), 'sponge')
    floor(k, lambda x, z: max(abs(x - 45.5) / 47, abs(z - 32.5) / 34))
    CX, CY, CZ, A, B, D = 45, 16, 32, 38, 15, 24
    k.solid((4, 1, 5, 87, 34, 60), lambda x, y, z: brick((x - CX, y - CY, z - CZ), A, B, D, 5) + 0.7 * math.sin(x * 0.5 + z * 0.3) * math.sin(y * 0.6), [lambda x, y, z: ('green_wool' if grain(x, y, z, 1.2) > -0.4 else 'green_terracotta') if y >= 27 else 'sponge'], 'sponge')
    # Holes of every size, all over.
    for n in range(210):
        side = k.rng.randrange(5)
        r = k.rng.choice((0.8, 1.2, 1.2, 1.8, 2.4))
        x, y, z = k.rng.uniform(8, 82), k.rng.uniform(3, 25), k.rng.uniform(9, 55)
        if side < 2:
            z = 8 if side else 56
        elif side < 4:
            x = 7 if side == 2 else 83
        for p in cells((math.floor(x - r), max(2, math.floor(y - r)), math.floor(z - r), math.ceil(x + r), math.ceil(y + r), math.ceil(z + r)), lambda *p: math.dist(p, (x, y, z)) <= r):
            if not k.empty(*p):
                k.set(*p, 'air')
        for p in cells((math.floor(x - r - 1), max(2, math.floor(y - r - 1)), math.floor(z - r - 1), math.ceil(x + r + 1), math.ceil(y + r + 1), math.ceil(z + r + 1)), lambda *p: r < math.dist(p, (x, y, z)) <= r + 0.8):
            if k.name(*p) == 'sponge' and r > 1:
                k.set(*p, 'yellow_terracotta')
    # The large ones, which are rooms, and what joins them up.
    def bore(a, b, r, r2=None):
        lo = [math.floor(min(a[i], b[i]) - max(r, r2 or r) - 1) for i in range(3)]
        hi = [math.ceil(max(a[i], b[i]) + max(r, r2 or r) + 1) for i in range(3)]
        for p in cells((*lo, *hi), lambda *p: rod(p, a, b, r, r2) <= 1.0):
            if k.empty(*p) and rod(p, a, b, r, r2) > 0 or p[1] < 3 or k.get(*p) is None:
                continue
            k.set(*p, 'air' if rod(p, a, b, r, r2) <= 0 else 'yellow_terracotta' if k.name(*p) == 'sponge' else k.name(*p))
    rooms = ((22, 9, 30, 8.4), (46, 10, 26, 9.4), (68, 9, 34, 8.0), (44, 9, 47, 6.4))
    for x, y, z, r in rooms:
        bore((x - 2, y, z), (x + 2, y, z), r)
    bore((22, 6.4, 30), (46, 6.4, 26), 3.6), bore((46, 6.4, 26), (68, 6.4, 34), 3.6), bore((44, 6.4, 47), (46, 6.4, 28), 3.4), bore((44, 6.4, 47), (44, 5.6, 64), 3.6), bore((68, 6.4, 34), (90, 6.0, 38), 3.0), bore((22, 6.4, 30), (14, 6.0, 6), 2.8)
    for x in range(4, 91):
        for z in range(4, 64):
            if k.b.grid.get((x, 4, z)) == 'air':
                k.fill(x, 1, z, x, 3, z, 'yellow_terracotta')
    # Three steps at every way in.
    for q in range(3):
        k.fill(41, 1, 56 + q, 47, 3 - q, 56 + q, 'yellow_terracotta').fill(83 + q, 1, 36, 83 + q, 3 - q, 40, 'yellow_terracotta').fill(12, 1, 8 - q, 16, 3 - q, 8 - q, 'yellow_terracotta')
        k.air(41, 4 - q, 56 + q, 47, 8, 56 + q).air(83 + q, 4 - q, 36, 83 + q, 7, 40).air(12, 4 - q, 8 - q, 16, 7, 8 - q)
    F = 4
    for x, z, way, tone in ((17, 27, 'east', 'light_blue'), (17, 33, 'east', 'white'), (24, 36, 'east', 'lime'), (23, 24, 'east', 'yellow')):
        k.bed(x, F, z, way, tone)
    k.set(16, F, 30, 'barrel[facing=up]').set(16, F + 1, 30, LAMP).rug(20, 28, 25, 32, F, 'light_blue', 'white')
    k.fill(64, F, 28, 69, F, 28, 'barrel[facing=up]').fill(65, F + 1, 28, 68, F + 1, 28, 'barrel[facing=south]').loot(63, F, 30, 'east').loot(72, F, 31, 'west', kind='barrel').set(73, F, 36, LAMP)
    k.set(41, F, 20, 'smithing_table').set(42, F, 20, 'crafting_table').set(43, F, 19, 'grindstone[face=floor,facing=south]').set(47, F, 19, 'smoker[facing=south,lit=true]').set(48, F, 19, 'barrel[facing=up]').set(48, F + 1, 19, LAMP)
    k.table(48, F, 26, 3, 3, 'birch', ('candle[candles=3,lit=true]', 'flower_pot')).chair(49, F, 25, 'north', 'birch_stairs').chair(49, F, 29, 'south', 'birch_stairs').set(41, F, 48, LAMP)
    # Up through it to the rough side, where they kept their washing.
    k.fill(52, F, 22, 52, 34, 22, 'stripped_spruce_log[axis=y]').air(51, F, 22, 51, 36, 22).ladder(51, 22, F, 32, 'west', None).air(50, 31, 21, 53, 36, 24).fill(50, 30, 21, 53, 30, 24, 'green_wool').set(51, 30, 22, 'air').ladder(51, 22, F, 31, 'west', None).fill(52, F, 22, 52, 31, 22, 'stripped_spruce_log[axis=y]')
    top = lambda x, z: max(y for y in range(20, 40) if not k.empty(x, y, z)) + 1
    for x in (30, 60):
        k.fill(x, top(x, 40), 40, x, 38, 40, 'stripped_spruce_wood')
    for x in range(30, 61):
        k.set(x, 38, 40, 'stripped_spruce_wood')
        if x % 7 in (2, 3, 4, 5) and 31 < x < 59:
            k.fill(x, 34, 40, x, 37, 40, ('white_wool', 'orange_wool', 'light_blue_wool', 'red_wool')[(x // 7) % 4])
    k.loot(70, top(70, 24), 24, 'west', table='drip_high').set(70, top(70, 27), 27, LAMP)
    k.note(66, top(66, 22), 22, 'Dry', 'The one thing we were sent with that does what it says. It could take up the whole of this and it has not had to.', 'We try not to think about who is holding it.', facing='south')
    k.note(47, F, 52, 'Field Post, F3', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.', 'Please walk. Please do not run. We have lost two bunks and a stove to the second thing.', facing='south')
    k.zone('post', 44, F, 44, 44, F, 44).zone('bed', 17, F, 27, 18, F, 27).zone('store', 64, F, 28, 69, F + 1, 28).zone('bench', 41, F, 20, 43, F, 20)
    k.finish(ground=SKIN)


# the tap

def tap(c):
    k = seed(Giant(c.build('drip_tap', (100, 92, 64), 'a kitchen tap as high as a church that does not shut. It has been turned off as far as it goes and somebody has lain down next to it with the spanner. The washer it needs is on the floor. It has a hole in it the size of a doorway')), 'tap')
    floor(k, lambda x, z: max(abs(x - 49.5) / 51, abs(z - 32) / 33))
    TX, Z = 32, 28

    def chrome(x, y, z):
        a = math.sin((x - z) * 0.35 + y * 0.12)
        return 'white_concrete' if a > 0.82 else 'light_gray_concrete' if a < -0.62 else CHROME
    # Its foot, its neck and the long bend.
    k.solid((TX - 14, 1, Z - 14, TX + 14, 60, Z + 14), lambda x, y, z: spun((x - TX, y, z - Z), [(1, 12.6), (4, 12.6), (6, 9.0), (10, 7.4), (40, 7.0), (44, 8.4), (52, 8.4), (56, 5.0), (60, 3.0)]), [chrome, 'light_gray_concrete'], 'air')
    bend = [(TX, 47, Z), (TX + 12, 54, Z), (TX + 28, 59, Z), (TX + 42, 56, Z), (TX + 50, 46, Z), (TX + 51, 34, Z)]
    pipe = tube(k, bend, 5.6, chrome, hollow=4.2)
    k.solid((TX + 43, 26, Z - 9, TX + 60, 36, Z + 9), lambda x, y, z: math.hypot(x - TX - 51, z - Z) - (6.6 if y > 27 else 5.6), [chrome, 'light_gray_concrete'], 'air')
    for x, y, z in cells((TX + 45, 26, Z - 6, TX + 57, 36, Z + 6), lambda x, y, z: math.hypot(x - TX - 51, z - Z) <= 4.2):
        k.air(x, y, z, x, y, z)
    # The cross on top with a cold cap.
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.solid((TX - 24, 56, Z - 24, TX + 24, 72, Z + 24), lambda x, y, z, a=a, b=b: rod((x, y, z), (TX, 64, Z), (TX + a * 17, 64, Z + b * 17), 2.6, 3.4), [chrome], CHROME)
    k.solid((TX - 7, 58, Z - 7, TX + 7, 72, Z + 7), lambda x, y, z: spun((x - TX, y, z - Z), [(58, 3.0), (61, 5.2), (67, 5.2), (69, 4.4)]), [lambda x, y, z: 'light_blue_concrete' if y >= 68 else chrome(x, y, z)], CHROME)
    # What it is about to do.
    for x, y, z in cells((TX + 44, 14, Z - 7, TX + 58, 27, Z + 7), lambda x, y, z: spun((x - TX - 51, y, z - Z), [(15, 0.8), (16, 3.4), (18, 4.6), (21, 4.4), (24, 2.8), (26, 2.0), (27, 2.0)]) <= 0):
        k.set(x, y, z, 'white_stained_glass' if x < TX + 49 and y > 17 else 'light_blue_stained_glass')
    for x, y, z in cells((TX + 45, 26, Z - 6, TX + 57, 28, Z + 6), lambda x, y, z: math.hypot(x - TX - 51, z - Z) <= 4.6):
        k.set(x, y, z, 'light_blue_stained_glass')
    rings(k, TX + 51, Z + 3, ((6, 0.7), (12, 0.6)))
    # In where the water goes in, up inside and along the bend to the place where the washer is missing.
    for x, y, z in cells((TX - 6, 2, Z - 6, TX + 6, 56, Z + 6), lambda x, y, z: math.hypot(x - TX, z - Z) <= 5.6):
        k.air(x, y, z, x, y, z)
    for x, y, z in cells((TX - 6, 2, Z - 6, TX + 6, 49, Z + 6), lambda x, y, z: math.hypot(x - TX, z - Z) <= 6.2 and y in (22, 49)):
        k.set(x, y, z, 'light_gray_concrete')
    k.air(TX - 2, 2, Z + 4, TX + 2, 5, Z + 14).fill(TX - 2, 1, Z + 4, TX + 2, 1, Z + 15, 'light_gray_concrete')
    k.fill(TX - 3, 2, Z, TX - 3, 51, Z, 'copper_block').air(TX - 2, 2, Z, TX - 2, 53, Z).ladder(TX - 2, Z, 2, 49, 'east', None)
    k.fill(TX - 4, 23, Z - 3, TX - 4, 48, Z - 3, 'copper_block').fill(TX + 4, 2, Z - 2, TX + 4, 48, Z - 2, 'copper_block').set(TX + 3, 23, Z + 2, LAMP).set(TX, 23, Z - 4, 'barrel[facing=south]').loot(TX + 1, 23, Z - 4, 'south', kind='barrel').set(TX, 50, Z - 4, LAMP)
    for x, y, z in cells((TX + 4, 44, Z - 4, TX + 14, 58, Z + 4), lambda x, y, z: rod((x, y, z), (TX, 50, Z), (TX + 13, 54, Z), 4.2) <= 0):
        if y >= 50:
            k.air(x, y, z, x, y, z)
    k.note(TX + 3, 50, Z + 3, 'Turned Off', 'It is off. It has been off since before we came. We turned it further and it was more off and it went on.', facing='west')
    lx = TX + 47
    for x in range(lx - 7, lx + 1):
        for z in range(Z - 3, Z + 4):
            for y in range(44, 51):
                if (x, y, z) in pipe and k.empty(x, y, z):
                    k.set(x, y, z, 'light_gray_concrete')
    k.fill(lx, 30, Z, lx, 50, Z, 'copper_block').air(lx + 1, 30, Z, lx + 1, 54, Z).ladder(lx + 1, Z, 30, 50, 'east', None)
    for x, y, z in cells((TX + 45, 29, Z - 6, TX + 57, 29, Z + 6), lambda x, y, z: math.hypot(x - TX - 51, z - Z) <= 4.6):
        k.set(x, y, z, 'light_gray_concrete')
    k.loot(TX + 54, 30, Z - 1, 'west', table='drip_high').set(TX + 53, 30, Z + 2, LAMP)
    # The washer lies on the floor, and the spanner beside it, and somebody's mat.
    for x, y, z in cells((56, 1, 42, 84, 4, 63), lambda x, y, z: 3.8 <= math.hypot(x - 68, z - 52) <= 9.6 and y <= 3):
        k.set(x, y, z, 'black_concrete' if math.hypot(x - 68, z - 52) < 8.8 or y < 3 else 'gray_concrete')
    k.loot(68, 1, 52, 'south', kind='barrel').air(67, 1, 55, 69, 3, 62)
    into = turned((26, 1, 54), 14)
    for x, y, z in cells((2, 1, 40, 54, 3, 63), lambda *p: True):
        u, v, w = into(x, y, z)
        jaw = math.hypot(u + 19, w) <= 6.4 and not (u < -18 and abs(w) < 2.6)
        if jaw or -14 <= u <= 22 and abs(w) <= 2.4 or math.hypot(u - 22, w) <= 3.4 and math.hypot(u - 22, w) > 1.4:
            k.set(x, y, z, CHROME if y < 3 or (x + z) % 5 else 'light_gray_concrete')
    k.bed(50, 1, 46, 'east', 'orange').set(49, 1, 48, 'barrel[facing=up]').set(49, 2, 48, LAMP).crates(56, 1, 40, 3, spread=1)
    k.note(46, 1, 49, 'Size of Washer', 'We measured it. It is the size of the doorway. We have been trying to think what it was that this was meant to keep shut.', facing='south')
    k.finish(ground=SKIN)


# the mask

def mask(c):
    k = seed(Giant(c.build('drip_mask', (104, 84, 70), 'a diving mask with its snorkel, put down where somebody meant to go in. It stands up by itself. Whoever looks out of it from inside sees the skin from under it, though they are standing on top')), 'mask')
    floor(k, lambda x, z: max(abs(x - 51.5) / 53, abs(z - 35) / 36))
    CX, CY, ZF, A, B = 44, 21, 46, 34, 19
    RUBBER, EDGE = 'black_concrete', 'light_blue_concrete'

    def outline(x, y, grow=0.0):
        """How far outside the shape of the mask a dot is: two rounds and a dent for the nose."""
        l = math.hypot((x - CX + 14) / 1.12, y - CY - 1) - B + 1
        r = math.hypot((x - CX - 14) / 1.12, y - CY - 1) - B + 1
        m = max(abs(x - CX) - 15, abs(y - CY - 5) - 13)
        nose = math.hypot((x - CX) / 0.8, (y - 1) / 1.7) - 8
        return max(min(l, r, m), -nose) - grow
    for x, y, z in cells((CX - A - 6, 1, ZF - 18, CX + A + 6, 42, ZF + 4), lambda *p: outline(p[0], p[1]) <= 1.6):
        d = outline(x, y)
        if z > ZF:
            if d > -2.6:
                k.set(x, y, z, EDGE if z > ZF + 1 or d > 0.4 else RUBBER)
            elif z == ZF + 2:
                k.set(x, y, z, 'light_blue_stained_glass' if (x + y) % 11 in (0, 1) else 'glass')
        elif d > -1.4 - (ZF - z) * 0.12:
            k.set(x, y, z, RUBBER if (z % 5 or d < -0.6) else 'gray_concrete')
        else:
            k.set(x, y, z, 'spruce_planks' if y == 8 else RUBBER if y < 8 else 'air')
    # The pocket for the nose sticks out in the middle.
    k.solid((CX - 9, 1, ZF - 4, CX + 9, 20, ZF + 12), lambda x, y, z: math.sqrt(((x - CX) / 6.8) ** 2 + ((y - 4) / 12.5) ** 2 + ((z - ZF - 1) / 8.5) ** 2) - 1, [RUBBER], 'air')
    # The strap goes round behind and is done up there.
    for i in range(121):
        a = math.pi * i / 120
        x, z = CX - math.cos(a) * (A + 4), ZF - 12 - math.sin(a) * 27
        for w in (0, 1):
            k.fill(round(x), 18, round(z) + w, round(x), 26, round(z) + w, RUBBER if i % 9 else 'gray_concrete').set(round(x), 22, round(z) + w, EDGE)
    for x in (CX - 28, CX - 10, CX + 10, CX + 28):
        z = round(ZF - 12 - math.sqrt(max(0, 1 - ((x - CX) / (A + 4)) ** 2)) * 27)
        k.fill(x, 1, z, x + 1, 17, z + 1, 'stripped_spruce_log[axis=y]')
    k.fill(CX - 5, 16, ZF - 41, CX + 5, 28, ZF - 38, 'light_gray_concrete').fill(CX - 3, 18, ZF - 41, CX + 3, 26, ZF - 41, EDGE)
    # The snorkel: a tube one can stand in, with a mouthpiece below and a red band above.
    SX, SZ = 90, 38
    pipe = [(SX - 14, 8, SZ + 14), (SX - 6, 5.6, SZ + 9), (SX, 8, SZ + 2), (SX, 22, SZ), (SX, 50, SZ), (SX, 68, SZ), (SX - 3, 77, SZ)]
    tube(k, pipe, 5.2, lambda x, y, z: 'red_concrete' if 62 <= y <= 68 else 'orange_concrete' if y > 74 else EDGE if y % 14 < 2 and y > 12 else RUBBER, hollow=3.8)
    # Steps up into it from behind, and a row to sit in.
    for x in range(CX - 24, CX - 8):
        for q in range(8):
            k.fill(x, 1, ZF - 19 - q, x, 8 - q, ZF - 19 - q, PLANK).fill(x, 8 - q, ZF - 19 - q, x, 8 - q, ZF - 19 - q, 'spruce_stairs[facing=south]')
        k.fill(x, 8, ZF - 18, x, 8, ZF - 14, PLANK).air(x, 9, ZF - 18, x, 12, ZF - 12)
    for x in range(CX - 9, CX + 25):
        for z in range(ZF - 12, ZF - 1):
            for y in range(9, 13):
                if outline(x, y) < 3 and y > 8:
                    k.air(x, y, z, x, y, z)
            k.set(x, 8, z, PLANK)
    for x0 in (CX - 22, CX + 8):
        k.fill(x0, 9, ZF - 5, x0 + 13, 9, ZF - 5, 'spruce_stairs[facing=north]').set(x0 - 2, 9, ZF - 7, LAMP).rug(x0 + 1, ZF - 11, x0 + 11, ZF - 7, 9, 'light_blue', 'white')
    k.crates(CX + 18, 9, ZF - 10, 4, spread=1).loot(CX + 23, 9, ZF - 8, 'west').loot(CX - 23, 9, ZF - 9, 'east', kind='barrel').set(CX + 23, 9, ZF - 6, LAMP)
    k.note(CX - 14, 9, ZF - 3, 'First Row', 'From in here you see the skin from below, and somebody standing on it. We waved. They were rather slow to wave back.', facing='north')
    # The nose is a small room that smells of rubber.
    k.air(CX - 3, 1, ZF - 18, CX + 3, 5, ZF + 1)
    k.loot(CX, 1, ZF + 5, 'north', kind='barrel').set(CX + 3, 1, ZF + 3, LAMP)
    # In by the mouthpiece and up the tube.
    for q in range(4):
        k.fill(SX - 20 - q, 1, SZ + 12, SX - 20 - q, 4 - q, SZ + 16, RUBBER)
    k.air(SX - 23, 5, SZ + 11, SX - 13, 9, SZ + 17).fill(SX - 19, 1, SZ + 12, SX - 14, 4, SZ + 16, RUBBER)
    k.fill(SX - 2, 4, SZ, SX - 2, 74, SZ, 'light_gray_concrete').air(SX - 1, 4, SZ, SX - 1, 76, SZ).ladder(SX - 1, SZ, 4, 74, 'east', None)
    for x, y, z in cells((SX - 9, 72, SZ - 6, SX + 6, 72, SZ + 6), lambda x, y, z: math.hypot(x - SX + 1.4, z - SZ) <= 4.2):
        if (x, z) != (SX - 1, SZ):
            k.set(x, y, z, 'light_gray_concrete')
    k.air(SX - 9, 74, SZ - 3, SX - 5, 78, SZ + 3).fill(SX - 9, 73, SZ - 3, SX - 5, 73, SZ + 3, 'orange_concrete')
    k.loot(SX + 1, 73, SZ + 2, 'west', table='drip_high').set(SX + 1, 73, SZ - 2, LAMP)
    k.note(SX - 3, 73, SZ + 2, 'Out Here', 'It comes out above everything. There is air. We were so pleased about it that it took a while until anybody asked what we had thought we were under.', facing='north')
    k.note(CX + 10, 1, 58, 'Going In', 'Somebody put this down to go and look for the other one. There is no other one. It is the one with two.', facing='south')
    k.finish(ground=SKIN)


