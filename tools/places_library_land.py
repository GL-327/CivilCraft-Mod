"""What stands in the gardens round The Library (D11), away from its hall, its quay and its town: somebody was reading out here and has only got up for a moment. A pair of
spectacles lies on two books with a reading room under each glass, an inkwell holds forty clerks and the quill they share, a book lies open with a garden planted in lines on
its pages and the keeper's room is a ring of books that stand on their ends. copy_d11.py calls draw(c)."""

import math
import random

from joinery import LETTERS, curve, field, letters, ragged, winding
from places_kilnworld import Potter, finish
from places_stoppedstorm import limb

LAND = {'grass_block': 6, 'coarse_dirt': 1, 'moss_block': 1}
PAGE, LEAF = {'smooth_sandstone': 7, 'white_terracotta': 2}, 'white_terracotta'
INKY, GOLD = 'black_concrete', 'gold_block'
WOOD = {'spruce_planks': 6, 'oak_planks': 1}
STONE = {'smooth_sandstone': 5, 'cut_sandstone': 2}
HOLE = 'chiseled_bookshelf[facing=%s]'


def lawn(k, seed=0.4, depth=5):
    return field(k, lambda x, z: None if ragged(k, x, z, depth, seed) < 0 else (0, LAND))


def book(k, x0, y0, z0, x1, y1, z1, cover, spine='north', hollow=False, band='yellow_terracotta'):
    """A shut book lying flat: two boards, a spine and the edges of its leaves."""
    k.fill(x0, y0, z0, x1, y0, z1, cover).fill(x0, y1, z0, x1, y1, z1, cover)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            back = z == z0 if spine == 'north' else z == z1 if spine == 'south' else x == x0 if spine == 'west' else x == x1
            rim = x in (x0, x1) or z in (z0, z1)
            for y in range(y0 + 1, y1):
                if back:
                    k.set(x, y, z, cover if (x if spine in ('north', 'south') else z) % 14 not in (3, 4) else band)
                elif not rim:
                    edge = x in (x0 + 1, x1 - 1) or z in (z0 + 1, z1 - 1)
                    if edge or not hollow:
                        k.set(x, y, z, LEAF if y % 2 else 'smooth_sandstone')
                    else:
                        k.set(x, y, z, 'air')
    return k


# the spectacles


def reading_lodge(c):
    W, H, D = 87, 44, 73
    b = c.build('library_reading_lodge', (W, H, D), 'a pair of spectacles laid down on two books in the grass: there is a round reading room under each glass, the arms are the way up and the long table '
                'stands inside the upper book')
    k = Potter(b)
    lawn(k, 1.9)
    book(k, 8, 1, 10, 78, 10, 46, 'blue_terracotta', hollow=True)
    book(k, 14, 11, 8, 72, 20, 42, 'red_terracotta', hollow=True)
    k.fill(8, 0, 10, 78, 0, 46, STONE)
    # -- in the lower book: a passage of shelves, the way in cut through the edges of its leaves
    k.fill(10, 1, 12, 76, 1, 44, WOOD)
    k.air(39, 2, 43, 47, 6, 46)
    for x in (38, 48):
        k.fill(x, 1, 46, x, 7, 47, GOLD)
    k.fill(38, 7, 46, 48, 7, 47, GOLD).fill(39, 1, 46, 47, 1, 46, WOOD)
    for x in range(39, 48):
        k.set(x, 1, 47, 'spruce_stairs[facing=north]')
    for z in (18, 24, 30, 36):
        for x in range(14, 74):
            if x % 14 in (6, 7, 8) or 40 <= x <= 46 or x > 70:
                continue
            k.fill(x, 2, z, x, 5, z, HOLE % ('south' if x % 3 else 'north') if (x + z) % 4 else 'bookshelf')
    for x in range(14, 76, 12):
        for z in (21, 33):
            k.set(x, 9, z, 'lantern[hanging=true]')
            k.set(x, 2, z, 'light[level=11]')
    # a stair from it into the upper one
    k.air(64, 8, 38, 73, 12, 40)
    k.flight(62, 2, 38, 'east', 9, 3, 'spruce_stairs')
    k.fill(71, 10, 38, 71, 11, 40, WOOD)
    k.air(62, 10, 38, 70, 11, 40)
    # -- in the upper one: the long table and the short one, windows between the leaves
    k.fill(16, 11, 10, 61, 11, 40, WOOD).fill(62, 11, 10, 70, 11, 37, WOOD)
    k.fill(20, 12, 24, 58, 12, 25, 'spruce_slab[type=top]')
    for x in range(20, 59):
        if x % 3 == 0:
            k.chair(x, 12, 23, 'north').chair(x, 12, 26, 'south')
        if x % 6 == 2:
            k.set(x, 13, 24, 'candle[candles=3,lit=true]')
        elif x % 5 == 1:
            k.set(x, 13, 25, 'white_carpet')
        elif x % 7 == 3:
            k.set(x, 13, 24, 'decorated_pot[facing=north]')
    for x in range(26, 50):
        k.set(x, 13, 25, 'white_carpet') if x % 2 else None
    k.fill(64, 12, 14, 65, 12, 14, 'spruce_slab[type=top]').set(64, 13, 14, 'candle[candles=1,lit=true]').chair(65, 12, 15, 'south')
    for x in range(18, 70, 9):
        for w in (0, 1, 2):
            for z in (40, 41, 42):
                k.fill(x + w, 14, z, x + w, 17, z, 'glass_pane' if z == 41 else 'air')
        k.set(x + 5, 19, 17, 'lantern[hanging=true]').set(x + 5, 19, 33, 'lantern[hanging=true]')
    for x in range(18, 62):
        if x % 11 not in (0, 1):
            k.fill(x, 12, 10, x, 15, 10, HOLE % 'south' if x % 3 else 'bookshelf')
    b.note(44, 12, 29, 'Reading Lodge Rules', 'Reading is allowed. Taking away is not allowed. Leaving things lying is noticed, and the thing that notices puts them back, and then it notices you.',
           'The long table is for the long scrolls. The short table is for the short scrolls. The shortest scroll is on the short table and says see the long table.', facing='south')
    # -- the glasses: two rims of gold, a dome of glass over each, a nose piece between them
    for gx in (28, 58):
        gz = 26
        for x in range(gx - 14, gx + 15):
            for z in range(gz - 14, gz + 15):
                r = math.hypot(x - gx, z - gz)
                if r <= 12.6:
                    k.set(x, 20, z, 'red_terracotta' if r > 11 else {'smooth_sandstone': 2, 'cut_sandstone': 1} if int(r) % 4 else 'honeycomb_block')
                if 10.8 < r <= 12.8:
                    k.set(x, 21, z, GOLD).set(x, 22, z, GOLD)
                elif r <= 10.8:
                    top = 22 + 7.5 * math.sqrt(max(0, 1 - (r / 11.2) ** 2))
                    k.air(x, 21, z, x, int(top), z)
                    below = 22 + 7.5 * math.sqrt(max(0, 1 - (min(11.1, r + 1.0) / 11.2) ** 2))
                    k.fill(x, int(below), z, x, int(top), z, 'glass')
        k.fill(gx - 2, 21, gz + 10, gx + 2, 23, gz + 13, 'air').fill(gx - 3, 21, gz + 11, gx - 3, 24, gz + 12, GOLD).fill(gx + 3, 21, gz + 11, gx + 3, 24, gz + 12, GOLD).fill(gx - 3, 24, gz + 11, gx + 3, 24, gz + 12, GOLD)
        for a in range(100, 430, 24):
            x, z = gx + 9.2 * math.cos(math.radians(a)), gz + 9.2 * math.sin(math.radians(a))
            if not (60 < a % 360 < 120):
                k.fill(x, 21, z, x, 23 if a % 48 else 22, z, 'bookshelf' if a % 48 else HOLE % 'south')
        k.set(gx, 21, gz, 'spruce_slab[type=top]').set(gx + 1, 21, gz, 'spruce_slab[type=top]').set(gx, 22, gz, 'candle[candles=3,lit=true]').set(gx + 1, 22, gz, 'white_carpet').chair(gx, 21, gz - 1, 'north').chair(gx + 1, 21, gz + 1, 'south')
        k.set(gx - 5, 21, gz + 5, 'lantern').set(gx + 5, 21, gz - 5, 'lantern')
    for i in range(40):
        a = math.pi * i / 39
        k.ball(43 - 4.6 * math.cos(a), 21.5 + 5.0 * math.sin(a), 26, 0.8, GOLD)
    k.loot(28, 21, 18, 'south'), k.loot(64, 21, 22, 'west', kind='barrel')
    # a ladder up through the cover into the left glass
    k.fill(24, 12, 31, 24, 20, 31, 'ladder[facing=north]').fill(24, 12, 32, 24, 20, 32, 'stripped_spruce_log[axis=y]').air(24, 21, 31, 24, 22, 31)
    # the arms: hinged at the outer rims, down over the edge of the books to the grass, and hooked at the ends
    for s, hx in ((-1, 14), (1, 72)):
        k.ball(hx + s * 1, 22, 26, 1.8, GOLD)
        for i in range(0, 83):
            t = i / 82
            z = 26 + 41 * t
            y = 21.0 - 20.0 * t
            half = math.floor(y * 2) / 2
            cell = math.floor(half)
            for w in range(3):
                x = hx + s * (1 + w)
                k.air(x, cell + 1, z, x, cell + 4, z)
                k.set(x, cell, z, GOLD if w != 1 and half > cell else 'smooth_sandstone_slab[type=bottom]' if half == cell else 'cut_sandstone')
                if cell > 1 and i % 2 == 0:
                    k.soft(x, cell - 1, z, GOLD)
        for i in range(10):
            a = i / 9 * math.pi * 0.7
            k.ball(hx + s * (2 - 5 * math.sin(a) * 0.9), 1, 67 + 3.4 * math.sin(a * 0.8), 1.1, GOLD) if i > 2 else None
    k.path([(43, 72), (43, 48)], 5, {'gravel': 3, 'dirt_path': 3})
    for x, z in ((34, 60), (52, 60), (6, 30), (82, 30)):
        k.lamp(x, 1, z, h=4)
    for x, z in ((26, 58), (60, 60)):
        k.tree(x, 1, z, h=8, log='oak_log', leaves='azalea_leaves', r=3, kind='round')
    k.scatter(2, 48, 84, 71, 1, ['short_grass', 'fern', 'poppy', 'azure_bluet'], 0.12, on=('grass_block', 'moss_block'))
    return finish(k)


# the inkwell


def copying_house(c):
    W, H, D = 79, 86, 83
    b = c.build('library_copying_house', (W, H, D), 'an inkwell with the quill still standing in it, on the edge of the sheet it was writing: the clerks sit in a ring round the ink inside, each one copying '
                'the next, and the last line on the sheet stops in the middle of a word')
    k = Potter(b)
    lawn(k, 3.1)
    cx, cz = 39, 27
    glaze = {'blue_terracotta': 7, 'cyan_terracotta': 1}
    prof = [(0, 19.0), (2, 20.0), (4, 19.4), (14, 20.0), (20, 18.6), (25, 13.6), (28, 9.4), (31, 8.2), (33, 9.6), (35, 10.2)]

    def wide(y):
        for (a, ra), (q, rq) in zip(prof, prof[1:]):
            if y <= q:
                return ra + (rq - ra) * (y - a) / (q - a)
        return prof[-1][1]
    for y in range(0, 36):
        r = wide(y)
        for x in range(cx - 21, cx + 22):
            for z in range(cz - 21, cz + 22):
                d = math.hypot(x - cx, z - cz)
                if d > r + 0.3:
                    continue
                a = math.degrees(math.atan2(z - cz, x - cx)) % 360
                if d > r - 1.7:
                    wave = 10 < y < 15 and abs((a / 7.5) % 2 - 1) * 4 > y - 10.5
                    k.set(x, y, z, 'white_terracotta' if y in (3, 9, 16) or wave else GOLD if y in (34, 35) else glaze)
                elif y == 0:
                    k.set(x, 0, z, STONE)
                else:
                    k.set(x, y, z, 'air')
    # the ink: a round well in the middle, black to the brim, and a walk round it on two floors
    for x in range(cx - 19, cx + 20):
        for z in range(cz - 19, cz + 20):
            d = math.hypot(x - cx, z - cz)
            if d <= 7.4:
                k.set(x, 1, z, 'black_stained_glass' if d <= 6.4 else GOLD).set(x, 0, z, INKY)
                if d > 6.4:
                    k.set(x, 2, z, 'cut_sandstone_slab[type=bottom]')
            elif d < wide(1) - 1.7:
                k.set(x, 1, z, WOOD if int(d) % 5 else 'dark_oak_planks')
            if 11.4 < d < wide(11) - 1.6:
                k.set(x, 11, z, WOOD)
                if d < 12.4:
                    k.set(x, 12, z, 'spruce_fence')
    # desks in two rings. On every one lies what lies on the next
    for ring, (r, y) in enumerate(((13.5, 2), (15.4, 12))):
        n = 16 if ring == 0 else 18
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            if ring == 0 and abs(math.degrees(a) - 90) < 14 or ring == 1 and abs(math.degrees(a) - 200) < 16:
                continue
            x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
            out = 'east' if abs(math.cos(a)) > 0.7 and math.cos(a) > 0 else 'west' if abs(math.cos(a)) > 0.7 else 'south' if math.sin(a) > 0 else 'north'
            k.set(x, y, z, 'lectern[facing=%s]' % {'east': 'west', 'west': 'east', 'south': 'north', 'north': 'south'}[out]) if i % 3 == 0 else k.set(x, y, z, 'spruce_slab[type=top]').set(x, y + 1, z, 'white_carpet' if i % 3 == 1 else 'candle[candles=2,lit=true]')
    winding(k, cx, cz, 15.4, 17.6, 2, 11, 'spruce_slab', per=22, turn=0.36, clear=3)
    for a in range(0, 360, 45):
        x, z = cx + 9.4 * math.cos(math.radians(a)), cz + 9.4 * math.sin(math.radians(a))
        k.set(x, 2, z, 'lantern')
    for a in (30, 75, 120, 165, 255, 300, 345):
        x, z = cx + 16.4 * math.cos(math.radians(a)), cz + 16.4 * math.sin(math.radians(a))
        k.soft(x, 12, z, 'lantern')
    # round windows and a door in the glaze
    for a in (0, 45, 135, 180, 225, 270, 315):
        for d in range(-2, 3):
            for y in range(5, 9):
                if abs(d) == 2 and y in (5, 8):
                    continue
                for q in (17.6, 18.6, 19.6, 20.2):
                    t = math.radians(a) + d / 19.0
                    k.set(cx + q * math.cos(t), y, cz + q * math.sin(t), 'glass' if q == 18.6 else 'air')
    k.air(cx - 2, 2, cz + 16, cx + 2, 5, cz + 21).fill(cx - 3, 1, cz + 19, cx - 3, 6, cz + 20, GOLD).fill(cx + 3, 1, cz + 19, cx + 3, 6, cz + 20, GOLD).fill(cx - 3, 6, cz + 19, cx + 3, 6, cz + 20, GOLD).fill(cx - 2, 1, cz + 17, cx + 2, 1, cz + 20, WOOD)
    for x in range(cx - 2, cx + 3):
        k.set(x, 1, cz + 21, 'spruce_stairs[facing=north]')
    # the quill: its shaft goes through the neck and far up, with a vane that is torn in two places
    a, e = (cx - 1.0, 2.0, cz + 0.0), (cx + 24.0, 82.0, cz - 4.0)
    limb(k, [a, (cx + 7.0, 30.0, cz - 1.0), (cx + 15.0, 56.0, cz - 3.0), e], 1.1, 0.6, 'white_terracotta')
    pts = [(cx + 5.8, 27.0, cz - 1.0), (cx + 15.0, 56.0, cz - 3.0), e]
    n = 160
    for i in range(n + 1):
        t = i / n
        y = 40 + 42 * t
        q = (y - 30) / 52
        x = cx + 7 + 17 * q ** 0.94
        z = cz - 1 - 3 * q
        w = 8.6 * math.sin(min(1.0, t * 1.7 + 0.12) * math.pi / 2) * (1 - t) ** 0.45
        for s in (-1, 1):
            m = w * (1.0 if s < 0 else 0.72)
            for j in range(1, int(m * 2) + 1):
                d = j / 2
                if (0.30 < t < 0.33 and s < 0 or 0.55 < t < 0.575 and s > 0) and d > 1.5:
                    continue
                k.soft(x + s * d * 0.94, y + d * 0.52, z + s * 0.2 * d * 0.2, 'light_blue_terracotta' if int(y + d * 0.2) % 9 == 0 else 'light_gray_wool' if d > m - 0.8 else {'white_wool': 7, 'smooth_sandstone': 1})
    # -- the sheet: four lines written, the fifth begun, and the roll of what is still to come
    for x in range(8, 71):
        for z in range(50, 79):
            if k.get(x, 0, z) or ragged(k, x, z, 5, 3.1) > -2:
                k.set(x, 0, z, 'smooth_sandstone' if (x * 3 + z) % 11 else 'white_terracotta')
    for row, text in enumerate(('EVERY WORD IS', 'FROM THE ONE', 'NEXT TO IT AN')):
        u = 12
        for ch in text:
            glyph = LETTERS[ch].split()
            for j, line in enumerate(glyph):
                for i, dot in enumerate(line):
                    if dot == '#' and u + i < 68:
                        k.set(u + i, 0, 54 + row * 8 + j, INKY)
            u += len(glyph[0]) + 1
    for i, (x, z, r) in enumerate(((58, 72, 1.6), (55, 66, 1.0), (52, 59, 1.4), (49, 53, 0.9), (47, 48, 1.2))):
        k.disc(x, 0, z, r, INKY)
    for z in range(50, 79):
        for i in range(0, 360, 8):
            k.set(5.5 + 3.4 * math.cos(math.radians(i)), max(0, 3.4 + 3.4 * math.sin(math.radians(i))), z, 'smooth_sandstone' if z % 9 else 'white_terracotta')
    k.fill(5, 3, 49, 5, 3, 79, 'stripped_spruce_log[axis=z]').ball(5, 3, 49, 1.4, GOLD).ball(5, 3, 79, 1.4, GOLD)
    k.loot(cx + 13, 12, cz - 9, 'west'), k.loot(cx - 11, 2, cz + 12, 'north', kind='barrel')
    b.note(cx + 5, 2, cz + 11, 'The Copying House', 'Every desk is copying the scroll on the next desk. The first desk is copying the last. The pages come out the same and nobody has found the original.',
           'The ink is blue because the ink was always blue. The clerk who mixed it has gone to see about a pot of green.', facing='north')
    for x, z in ((12, 44), (66, 44), (10, 14), (70, 18)):
        k.lamp(x, 1, z, h=4)
    k.scatter(2, 4, 76, 48, 1, ['short_grass', 'fern', 'poppy', 'azure_bluet'], 0.10, on=('grass_block', 'moss_block'))
    return finish(k)


# the planted page


def garden_court(c):
    W, H, D = 97, 44, 71
    b = c.build('library_garden_court', (W, H, D), 'a book lying open in the grass with a garden planted on it in lines: beds for words, a hedge cut into the first letter, a pond where the picture is and '
                'one leaf half turned over all of it, so that somebody can sit in the shade of the next page')
    k = Potter(b)
    lawn(k, 4.6)
    x0, x1, z0, z1, cx, h = 9, 87, 10, 60, 48, 4
    k.fill(x0 - 2, 1, z0 - 2, x1 + 2, 1, z1 + 2, 'green_terracotta').fill(x0 - 2, 0, z0 - 2, x1 + 2, 0, z1 + 2, STONE)
    for x in range(x0, x1 + 1):
        d = abs(x - cx)
        top = h - (2 if d < 1 else 1 if d < 3 else 0)
        for z in range(z0, z1 + 1):
            for y in range(2, top + 1):
                k.set(x, y, z, PAGE if y == top else LEAF if y % 2 else 'smooth_sandstone')
    for z in range(z0 - 2, z1 + 5):
        k.set(cx, 3 if z0 <= z <= z1 else 2 if z <= z1 + 2 else 1, z, 'red_carpet').set(cx, 2, z, 'red_wool') if z0 <= z <= z1 else None
    # lines of planting on both pages. Every bed is a word and there is a step between two of them
    plants = ['poppy', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy', 'dandelion', 'red_tulip', 'white_tulip', 'orange_tulip', 'pink_tulip', 'lily_of_the_valley', 'fern']
    rnd = random.Random(7)
    lines = 0
    for left, right in ((x0 + 5, cx - 7), (cx + 7, x1 - 5)):
        for z in range(z0 + 5, z1 - 4, 5):
            x = left
            if left < cx and z < z0 + 21:
                x = left + 15
            if left > cx and z0 + 14 < z < z0 + 36:
                continue
            while x < right - 2:
                n = rnd.choice((3, 4, 5, 7, 8))
                n = min(n, right - x)
                kind = plants[rnd.randrange(len(plants))]
                for i in range(n):
                    for w in (0, 1):
                        k.set(x + i, h, z + w, 'rooted_dirt' if (x + i) % 3 else 'coarse_dirt').set(x + i, h + 1, z + w, kind if (i + w) % 4 or kind == 'fern' else 'short_grass')
                x += n + 1
            lines += 1
    # the first letter: a hedge three high to walk about in, on a gold ground
    lx, lz = x0 + 5, z0 + 4
    for x in range(lx, lx + 14):
        for z in range(lz, lz + 16):
            e = min(x - lx, lx + 13 - x, z - lz, lz + 15 - z)
            k.set(x, h, z, GOLD if e == 0 else 'red_terracotta' if (x + z) % 2 else 'orange_terracotta')
    glyph = LETTERS['A'].split()
    for j, line in enumerate(glyph):
        for i, dot in enumerate(line):
            if dot == '#':
                for p in range(4):
                    for q in range(3 if j < 4 else 2):
                        k.set(lx + 1 + i * 4 + p, h, lz + 1 + j * 3 + q, 'moss_block').fill(lx + 1 + i * 4 + p, h + 1, lz + 1 + j * 3 + q, lx + 1 + i * 4 + p, h + 3, lz + 1 + j * 3 + q, 'oak_leaves[persistent=true]')
    # the picture on the other page: a pond in a gilt frame with reeds and a heron made of one white line
    px0, px1, pz0, pz1 = cx + 8, x1 - 6, z0 + 14, z0 + 35
    for x in range(px0, px1 + 1):
        for z in range(pz0, pz1 + 1):
            e = min(x - px0, px1 - x, z - pz0, pz1 - z)
            if e == 0:
                k.set(x, h, z, GOLD).set(x, h + 1, z, 'cut_sandstone_slab[type=bottom]')
            elif e == 1:
                k.set(x, h, z, 'moss_block')
            else:
                k.set(x, h, z, 'water').set(x, h - 1, z, 'cyan_terracotta')
                if (x * 7 + z * 5) % 23 == 0:
                    k.set(x, h + 1, z, 'lily_pad')
    for x in range(px0 + 3, px1 - 1, 2):
        k.fill(x, h + 1, pz0 + 1, x, h + 1 + x % 3, pz0 + 1, 'sugar_cane')
    hx, hz = (px0 + px1) // 2, (pz0 + pz1) // 2
    curve(k, [(hx, h, hz), (hx, h + 4, hz), (hx - 3, h + 6, hz), (hx + 3, h + 8, hz), (hx + 1, h + 11, hz), (hx + 3, h + 13, hz), (hx + 6, h + 12, hz)], 'calcite')
    for i in range(4):
        k.set(hx - 3 - i, h + 6 - i // 2, hz, 'calcite').set(hx - 2 - i, h + 7 - i // 2, hz, 'calcite')
    # -- the leaf that is being turned: it stands up out of the fold and bends over to the right, with writing on it
    m = 120
    for i in range(m + 1):
        t = i / m
        a = math.radians(96 - 118 * t ** 1.5)
        if i == 0:
            x, y = cx + 0.5, h - 1.0
        else:
            x, y = x + math.cos(a) * 42 / m, y + math.sin(a) * 42 / m
        along = t * 42
        for z in range(z0 + 1, z1):
            if t > 0.90 and abs(z - z1 + 1) < (t - 0.90) * 60:
                continue
            row = (z - z0 - 4) % 5
            ink = 4 < along < 38 and row in (0, 1) and (int(along) * 5 + (z // 5) * 7) % 9 > 1 and z0 + 4 < z < z1 - 4
            k.set(x, y, z, 'gray_terracotta' if ink else PAGE)
    # benches in its shade, a table with the plate, paths and steps up on to the page
    for z in (20, 32, 44):
        k.set(cx + 5, h + 1, z, 'spruce_stairs[facing=west]').set(cx + 5, h + 1, z + 1, 'spruce_stairs[facing=west]')
        k.set(cx + 4, h, z + 3, 'smooth_sandstone').set(cx + 4, h + 1, z + 3, 'lantern')
    b.note(cx - 5, h + 1, z1 - 3, 'Plate on the Bed', 'Each bed has a plate with its plant on it and where it came from. The plate on this bed says it came from the plate on the next bed.',
           'Please do not pick the plants. They are the catalogue. If you pick one the catalogue will be a plant short and will have to be started again.', facing='south')
    for s, x in ((-1, x0 + 18), (1, x1 - 18), (0, cx)):
        for w in range(-2, 3):
            for i in range(h):
                z = z1 + h - i
                k.fill(x + w, 0, z, x + w, i, z, STONE).set(x + w, 1 + i, z, 'smooth_sandstone_stairs[facing=north]').air(x + w, 2 + i, z, x + w, 5 + i, z)
    for x in range(x0 + 2, x1 - 1, 17):
        for z in (z0 + 1, z1 - 1):
            if k.b.empty(x, h + 1, z) and abs(x - cx) > 3:
                k.set(x, h + 1, z, 'sandstone_wall').set(x, h + 2, z, 'lantern')
    k.tree(x0 + 12, h + 1, z1 - 6, h=9, log='oak_log', leaves='flowering_azalea_leaves', r=4, kind='wide')
    k.loot(x1 - 3, h + 1, z0 + 3, 'south'), k.loot(x0 + 9, h + 1, z0 + 12, 'south', kind='barrel')
    k.path([(cx, 70), (cx, z1 + 5)], 5, {'gravel': 3, 'dirt_path': 3})
    k.scatter(2, 2, 94, 69, 1, ['short_grass', 'fern', 'poppy', 'azure_bluet'], 0.10, on=('grass_block',))
    return finish(k)


# the keeper's room


def stacks_room(c):
    W, H, D = 93, 60, 93
    b = c.build('library_stacks_room', (W, H, D), 'a ring of thirty books that stand on their ends, the tallest fifty high, with pigeonholes cut into them on the inside, three walks and four long ladders on '
                'rails: one book lies across the way in and one has been taken out')
    k = Potter(b)
    lawn(k, 5.8)
    cx = cz = 46
    R = 26.0
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - cz)
            if r <= R + 9.6:
                k.set(x, 0, z, STONE if r > R else 'honeycomb_block' if int(r) in (9, 17, 25) else 'cut_sandstone' if int(r) % 8 > 5 else 'smooth_sandstone')
    n = 30
    rnd = random.Random(11)
    colours = [('red_terracotta', 'yellow_terracotta'), ('blue_terracotta', 'white_terracotta'), ('green_terracotta', 'yellow_terracotta'), ('brown_terracotta', 'orange_terracotta'), ('cyan_terracotta', 'white_terracotta'),
               ('black_terracotta', 'yellow_terracotta'), ('purple_terracotta', 'white_terracotta'), ('orange_terracotta', 'brown_terracotta'), ('gray_terracotta', 'red_terracotta')]
    tall = [30 + rnd.randrange(0, 21) for _ in range(n)]
    pick = [rnd.randrange(len(colours)) for _ in range(n)]
    deep = [rnd.choice((7.4, 8.4, 9.4)) for _ in range(n)]
    for i in range(1, n):
        if pick[i] == pick[i - 1]:
            pick[i] = (pick[i] + 1) % len(colours)
    gone = {n * 3 // 4: 'north', n * 3 // 4 - 1: 'north', n // 4: 'south', n // 4 - 1: 'south'}
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - cz)
            if not R < r <= R + 10:
                continue
            a = math.atan2(z - cz, x - cx) / math.tau % 1.0 * n
            i = int(a)
            f = abs(a - i - 0.5) * 2                 # 0 in the middle of a back, 1 at its edges
            if i in gone or r > R + deep[i]:
                continue
            cover, band = colours[pick[i]]
            out = r > R + deep[i] - 1.2
            board = f > 0.74
            for y in range(1, tall[i] + 1):
                if out or board:
                    ring = y in (4, 5, tall[i] - 5, tall[i] - 4) or tall[i] // 2 - 3 < y < tall[i] // 2 + 4 and out and f < 0.6
                    k.set(x, y, z, band if ring and out else cover)
                elif r < R + 1.4 and y <= 34:
                    side = 'west' if math.cos(math.atan2(z - cz, x - cx)) > 0.7 else 'east' if math.cos(math.atan2(z - cz, x - cx)) < -0.7 else 'north' if z > cz else 'south'
                    k.set(x, y, z, 'smooth_sandstone' if y % 4 == 0 else HOLE % side if (x * 3 + y * 5 + z) % 7 else 'white_wool' if (x + y) % 2 else 'bookshelf')
                else:
                    k.set(x, y, z, LEAF if y == tall[i] or (x + z) % 2 else 'smooth_sandstone') if y > tall[i] - 2 or r > R + 1.4 else None
    # three walks round the inside, with a stair between them at the west
    for y in (10, 20, 30):
        for x in range(W):
            for z in range(D):
                r = math.hypot(x - cx, z - cz)
                a = math.atan2(z - cz, x - cx) / math.tau % 1.0 * n
                if R - 4.6 < r <= R + 0.6 and int(a) not in gone:
                    k.set(x, y, z, 'waxed_cut_copper' if r < R - 3.6 else WOOD)
                    if r < R - 3.6:
                        k.set(x, y + 1, z, 'spruce_fence')
    for lv, a in ((0, 200), (10, 160), (20, 200), (0, 340), (10, 20), (20, 340)):
        t = math.radians(a)
        x, z = round(cx + (R - 0.4) * math.cos(t)), round(cz + (R - 0.4) * math.sin(t))
        s = 1 if a > 270 or a < 90 else -1
        k.fill(x, lv + 1, z, x, lv + 10, z, 'ladder[facing=%s]' % ('west' if s > 0 else 'east')).fill(x + s, lv + 1, z, x + s, lv + 10, z, 'stripped_spruce_log[axis=y]').air(x, lv + 11, z, x, lv + 12, z)
    # four ladders on wheels, as long as the shelves are high
    for a in (20, 70, 110, 330):
        t = math.radians(a)
        for w in (-1.4, 1.4):
            foot = (cx + (R - 6.5) * math.cos(t) - w * math.sin(t), 1, cz + (R - 6.5) * math.sin(t) + w * math.cos(t))
            head = (cx + (R - 3.4) * math.cos(t) - w * math.sin(t), 38, cz + (R - 3.4) * math.sin(t) + w * math.cos(t))
            k.line(foot, head, 'stripped_oak_wood[axis=y]')
            k.ball(*foot, 0.8, 'polished_deepslate')
        for i in range(2, 38, 2):
            q = i / 37
            r = R - 6.5 + 3.1 * q
            k.line((cx + r * math.cos(t) + 1.2 * math.sin(t), 1 + i, cz + r * math.sin(t) - 1.2 * math.cos(t)), (cx + r * math.cos(t) - 1.2 * math.sin(t), 1 + i, cz + r * math.sin(t) + 1.2 * math.cos(t)), 'spruce_fence')
    # the way in on the south: a book has fallen across the gap and stayed there
    book(k, cx - 15, 14, cz + 27, cx + 15, 21, cz + 39, 'red_terracotta', spine='south', band='yellow_terracotta')
    for x in (cx - 8, cx + 8):
        k.fill(x - 1, 1, cz + 29, x + 1, 13, cz + 35, STONE)
        k.set(x - 2 if x > cx else x + 2, 5, cz + 32, 'lantern')
        k.set(x - 2 if x > cx else x + 2, 4, cz + 32, 'cut_sandstone')
    for x in range(cx - 6, cx + 7):
        for z in range(cz + 26, 91):
            if k.get(x, 0, z):
                k.set(x, 0, z, STONE)
    # the one that was taken out, on the north: its place is a room with nothing in it, and the way down
    k.fill(cx - 7, 1, cz - 37, cx + 7, 16, cz - 36, WOOD)
    for x in (cx - 7, cx + 7):
        k.fill(x, 1, cz - 36, x, 16, cz - 27, 'smooth_sandstone')
    k.fill(cx - 7, 16, cz - 36, cx + 7, 16, cz - 27, WOOD)
    k.air(cx - 6, 1, cz - 35, cx + 6, 15, cz - 24)
    for x in (cx - 5, cx + 5):
        k.set(x, 15, cz - 31, 'lantern[hanging=true]')
    k.air(cx - 7, 1, cz - 33, cx - 7, 4, cz - 31)
    for a in range(0, 360, 24):
        if 60 < a < 120 or 240 < a < 300:
            continue
        x, z = cx + (R - 1.5) * math.cos(math.radians(a + 6)), cz + (R - 1.5) * math.sin(math.radians(a + 6))
        k.soft(x, 1, z, 'lantern'), k.soft(x, 11, z, 'lantern'), k.soft(x, 21, z, 'lantern'), k.soft(x, 31, z, 'lantern')
    t = math.radians(8)
    k.loot(round(cx + (R - 1) * math.cos(t)), 31, round(cz + (R - 1) * math.sin(t)), 'west'), k.loot(cx - 5, 1, cz - 34, 'east', kind='barrel')
    b.note(cx + 9, 1, cz + 21, 'The Shelver', 'It puts back whatever is out of place. It does not mind that you read. It minds that you left it open.',
           'It rolls its ladders along the floor, slides the shelves in turn and later writes the catalogue of the catalogue in rings. After the last ring it stops to enter the line. That is the time to hit it.', facing='north')
    k.lair((cx, 1, cz), (cx, 1, cz - 31))
    return finish(k)


def draw(c):
    reading_lodge(c)
    copying_house(c)
    garden_court(c)
    stacks_room(c)
