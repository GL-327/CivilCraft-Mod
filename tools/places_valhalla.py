"""What stands on the fells round the hall of Valhalla (G2). The copy grew out of a pub sign and was told what a hall of the slain is by somebody at closing time, so the
things out there are half from the tale and half from the pub: the yard where they fight is the board on the wall, laid flat, with the darts still in it, the meadsman lives in
his own barrel, the stones show what was told and get it wrong and the ship walked up the shore on its oars. copy_g2.py calls draw(c)."""

import math
import random

from joinery import LETTERS, curve, field, laid, letters, ragged, winding
from places_kilnworld import Potter, finish
from places_stoppedstorm import limb

ASH, TURF, HALL, SHIELD = 'cc:valhalla_ash', 'cc:valhalla_turf', 'cc:valhalla_hallstone', 'cc:valhalla_shield'
LAND = {TURF: 5, ASH: 2, 'coarse_dirt': 1}
OAK = {'dark_oak_planks': 5, 'stripped_dark_oak_wood[axis=x]': 2}
STAVE = {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 2}
IRON = {'polished_deepslate': 5, 'deepslate_tiles': 1}
BRASS = {'waxed_copper_block': 5, 'waxed_cut_copper': 1}
BLACK, CREAM = {'black_concrete': 5, 'polished_blackstone': 1}, {'smooth_sandstone': 6, 'cut_sandstone': 1}
ROCK = {'stone': 3, 'andesite': 2, 'tuff': 2, 'mossy_cobblestone': 1}
GOLD = 'gold_block'


def fell(k, seed=0.4, depth=5, mix=LAND):
    return field(k, lambda x, z: None if ragged(k, x, z, depth, seed) < 0 else (0, mix))


def shield(k, x, y, z, r, axis, rim='polished_deepslate', a='red_terracotta', b='white_terracotta'):
    """A round shield seen from the front, the same as all the others."""
    for u in range(-r, r + 1):
        for v in range(-r, r + 1):
            d = math.hypot(u, v)
            if d <= r + 0.3:
                what = rim if d > r - 0.8 else GOLD if d < 1 else a if (u > 0) == (v > 0) else b
                k.set(*((x + u, y + v, z) if axis == 'z' else (x, y + v, z + u)), what)
    return k


# the board


def dart(k, tip, way, cloth, lean=1.0):
    """A dart that stands where it hit: point, brass barrel, shaft and four flights. way is its direction from the tip up and back."""
    n = math.sqrt(sum(v * v for v in way))
    d = [v / n for v in way]
    at = lambda t: tuple(tip[i] + d[i] * t for i in range(3))
    limb(k, [at(-2), at(8)], 0.5, 1.0, 'iron_block'), limb(k, [at(8), at(12), at(20), at(23)], 1.9, 1.9, BRASS), limb(k, [at(12), at(13)], 2.4, 2.4, IRON), limb(k, [at(17), at(18)], 2.4, 2.4, IRON)
    limb(k, [at(23), at(44)], 1.0, 0.8, 'stripped_dark_oak_wood[axis=y]')
    s = (d[2], 0.0, -d[0]) if abs(d[1]) < 0.99 else (1.0, 0.0, 0.0)
    m = math.sqrt(sum(v * v for v in s))
    s = [v / m for v in s]
    u = [s[1] * d[2] - s[2] * d[1], s[2] * d[0] - s[0] * d[2], s[0] * d[1] - s[1] * d[0]]
    for i in range(0, 60):
        t = 33 + i * 0.25
        w = 7.0 * min(1, (t - 32.5) / 5) * (1 if t < 45 else max(0, (48.2 - t) / 3.2))
        for q in range(2, int(w * 2) + 1):
            for vec in (s, u):
                for sign in (-1, 1):
                    p = [at(t)[j] + vec[j] * sign * q / 2 for j in range(3)]
                    k.set(*p, 'black_wool' if q / 2 > w - 0.9 else 'white_wool' if int(t) % 5 == 0 else cloth)
    return k


def fighting_yard(c):
    W, H, D = 99, 64, 99
    b = c.build('valhalla_fighting_yard', (W, H, D), 'the board from the wall of a pub laid flat on a fell with its numbers round the edge: the same bout is fought on it every noon, and three darts as long '
                'as masts stand where somebody threw them')
    k = Potter(b)
    fell(k, 1.3)
    cx = cz = 49
    order = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
    for x in range(W):
        for z in range(D):
            dx, dz = x - cx, z - cz
            r = math.hypot(dx, dz)
            if r > 40.4:
                continue
            a = (math.degrees(math.atan2(dx, -dz)) + 9) % 360
            sec = int(a // 18)
            dark = sec % 2 == 0
            wire = a % 18 < 1.1 * 26 / max(6, r) and 4 < r < 30
            if r <= 2.2:
                what = 'red_concrete'
            elif r <= 4.4:
                what = 'green_concrete'
            elif 16 <= r < 18.4 or 27.4 <= r < 30:
                what = 'red_concrete' if dark else 'green_concrete'
            elif r < 30:
                what = BLACK if dark else CREAM
            else:
                what = BLACK if r < 39 else IRON
            if wire or 29.9 <= r < 30.7:
                what = 'iron_block' if r > 29.8 else 'light_gray_concrete'
            k.set(x, 0, z, what)
    # numbers in wire, every one the right way up for whoever comes in from the south
    for i, n in enumerate(order):
        a = math.radians(i * 18)
        px, pz = cx + 34.6 * math.sin(a), cz - 34.6 * math.cos(a)
        text = str(n)
        wide = sum(len(LETTERS[ch].split()[0]) + 1 for ch in text) - 1
        u = round(px - wide / 2)
        for ch in text:
            glyph = LETTERS[ch].split()
            for j, line in enumerate(glyph):
                for q, dot in enumerate(line):
                    if dot == '#':
                        k.set(u + q, 0, round(pz) - 2 + j, GOLD if n == 20 else 'iron_block')
            u += len(glyph[0]) + 1
    # the wall of shields round it, open on four sides
    count = 44
    for i in range(count):
        a = math.tau * (i + 0.5) / count
        deg = math.degrees(a)
        if min(abs((deg - g + 180) % 360 - 180) for g in (0, 90, 180, 270)) < 9:
            continue
        x, z = cx + 42.0 * math.cos(a), cz + 42.0 * math.sin(a)
        for t in range(-3, 4):
            px, pz = x - t * math.sin(a), z + t * math.cos(a)
            for y in range(1, 9):
                d = math.hypot(t, y - 4.4)
                if d <= 3.7:
                    k.set(px, y, pz, IRON if d > 2.9 else GOLD if d < 1 else SHIELD if (t > 0) == (y > 4) else 'red_terracotta')
                elif y < 3:
                    k.set(px, y, pz, HALL)
        px, pz = cx + 42.0 * math.cos(a + math.pi / count), cz + 42.0 * math.sin(a + math.pi / count)
        k.fill(px, 1, pz, px, 9, pz, 'stripped_dark_oak_log[axis=y]').set(px, 10, pz, 'dark_oak_slab[type=bottom]')
        if i % 4 == 0:
            k.set(px, 10, pz, 'stripped_dark_oak_log[axis=y]').set(px, 11, pz, 'lantern')
    for g in (0, 90, 180, 270):
        a = math.radians(g)
        for s in (-1, 1):
            x, z = cx + 42 * math.cos(a) - s * 6 * math.sin(a), cz + 42 * math.sin(a) + s * 6 * math.cos(a)
            k.fill(x - 1, 0, z - 1, x + 1, 11, z + 1, HALL).fill(x - 1, 12, z - 1, x + 1, 12, z + 1, GOLD).set(x, 13, z, 'lantern')
    # a gate house on the south, and behind it the way down
    for x in range(cx - 7, cx + 8):
        for z in range(cz + 40, cz + 49):
            k.set(x, 0, z, HALL)
            if x in (cx - 7, cx + 7) or z == cz + 48:
                k.fill(x, 1, z, x, 9, z, HALL if (x + z) % 5 else 'polished_deepslate')
            k.set(x, 10, z, OAK)
    for i in range(6):
        k.fill(cx - 8 + i, 11 + i, cz + 39, cx - 8 + i, 11 + i, cz + 48, SHIELD).fill(cx + 8 - i, 11 + i, cz + 39, cx + 8 - i, 11 + i, cz + 48, SHIELD)
        k.fill(cx - 7 + i, 11 + i, cz + 48, cx + 7 - i, 11 + i, cz + 48, OAK).fill(cx - 7 + i, 11 + i, cz + 40, cx + 7 - i, 11 + i, cz + 40, OAK)
    k.fill(cx - 2, 16, cz + 39, cx + 2, 17, cz + 48, GOLD)
    k.air(cx - 6, 1, cz + 38, cx + 6, 9, cz + 47).fill(cx - 6, 9, cz + 40, cx + 6, 9, cz + 40, OAK)
    for s in (-1, 1):
        k.air(cx + s * 7, 1, cz + 43, cx + s * 7, 4, cz + 45).set(cx + s * 5, 9, cz + 44, 'lantern[hanging=true]')
        k.fill(cx + s * 6, 1, cz + 46, cx + s * 6, 2, cz + 47, 'barrel[facing=up]')
    # the darts. Two are in the numbers and one took a shield with it
    dart(k, (cx - 34.0, 0.5, cz - 7.0), (-0.42, 1.0, -0.30), 'red_wool')
    dart(k, (cx + 33.0, 0.5, cz - 15.0), (0.40, 1.0, 0.10), 'green_wool')
    dart(k, (cx + 22.0, 0.5, cz - 33.0), (0.22, 1.0, -0.36), 'blue_wool')
    # tankards for whoever lost, on four stumps along the inside
    for a in (25, 65, 115, 155, 205, 245, 295, 335):
        x, z = cx + 38 * math.cos(math.radians(a)), cz + 38 * math.sin(math.radians(a))
        k.soft(x, 1, z, 'barrel[facing=up]' if a % 20 else 'stripped_dark_oak_log[axis=y]')
    k.loot(cx + 5, 1, cz + 46, 'west'), k.loot(cx - 37, 1, cz + 12, 'east', kind='barrel')
    b.note(cx, 1, cz + 34, 'The Yard', 'The bout is fought at noon. There is a winner. By the next noon nobody remembers who, so the bout is fought again. The two of them say it is a good arrangement.',
           'One of them has been down so often that he has stopped being the same size. Do not let him get up angry. He gets up every time.', facing='north')
    k.lair((cx, 1, cz), (cx, 1, cz + 44))
    return finish(k)


# the barrel


def meadsmans_hut(c):
    W, H, D = 85, 42, 57
    b = c.build('valhalla_meadsmans_hut', (W, H, D), 'a barrel on its cradle as long as a hall, with the tap in the end still dripping into a tankard as high as a house: the meadsman lives inside it with his '
                'vats, his bees and a bung for a chimney')
    k = Potter(b)
    fell(k, 2.2)
    cy, cz, x0, x1 = 15.5, 26, 10, 56
    # the cradle
    for x in (16, 32, 48):
        k.fill(x - 1, 0, cz - 12, x + 1, 3, cz + 12, OAK)
        for s in (-1, 1):
            for i in range(7):
                k.fill(x - 1, 1, cz + s * (12 - i), x + 1, 6 - i, cz + s * (12 - i), OAK)
    # staves with a belly, hoops, two heads set in a little
    for x in range(x0, x1 + 1):
        t = (x - x0) / (x1 - x0)
        r = 11.0 + 2.6 * math.sin(t * math.pi)
        hoop = x - x0 in (1, 2, 9, 10, 17) or x1 - x in (1, 2, 9, 10, 17)
        for y in range(1, 32):
            for z in range(cz - 15, cz + 16):
                d = math.hypot(y - cy, z - cz)
                if d > r + (0.6 if hoop else 0):
                    continue
                if d > r - 1.5:
                    stave = int(math.degrees(math.atan2(y - cy, z - cz)) // 12) % 2
                    k.set(x, y, z, IRON if hoop and d > r - 0.6 else 'spruce_planks' if stave else 'stripped_spruce_wood[axis=x]')
                elif x in (x0 + 2, x0 + 3, x1 - 2, x1 - 3):
                    k.set(x, y, z, 'dark_oak_planks' if (z - cz) % 5 == 0 else 'spruce_planks')
                elif x0 + 3 < x < x1 - 3:
                    k.set(x, y, z, 'air')
    # a brand on the head at the front
    glyph = LETTERS['X'].split()
    for n, dz in enumerate((-6, -1, 4)):
        for j, line in enumerate(glyph):
            for i, dot in enumerate(line):
                if dot == '#':
                    k.set(x1 - 2, 20 - j, cz + dz - i + 2 - 0, 'black_concrete')
    # the tap, and the tankard it fills
    limb(k, [(x1 - 2, 9, cz), (x1 + 8, 9, cz)], 2.0, 2.0, BRASS), limb(k, [(x1 + 8, 9, cz), (x1 + 11, 8, cz), (x1 + 12, 6, cz)], 2.0, 1.7, BRASS), limb(k, [(x1 + 5, 11, cz), (x1 + 5, 15, cz)], 0.9, 0.9, BRASS)
    k.fill(x1 + 5, 16, cz - 3, x1 + 5, 16, cz + 3, BRASS)
    for y in range(1, 6):
        k.fill(x1 + 12, y, cz, x1 + 12, y, cz, 'orange_stained_glass')
    k.disc(x1 + 12, 0, cz, 3.4, 'honeycomb_block')
    # the tankard stands beside the drip, full, with a head on it
    tx, tz = 72, 42
    for y in range(1, 19):
        r = 7.6 - (0.5 if 4 < y < 16 else 0)
        for x in range(tx - 9, tx + 10):
            for z in range(tz - 9, tz + 10):
                d = math.hypot(x - tx, z - tz)
                if d <= r:
                    band = y in (1, 2, 3, 16, 17, 18)
                    if d > r - 1.4:
                        k.set(x, y, z, IRON if band else 'stripped_oak_wood[axis=y]' if int(math.degrees(math.atan2(z - tz, x - tx)) // 15) % 2 else 'oak_planks')
                    elif y > 14:
                        k.set(x, y, z, 'orange_stained_glass' if y < 17 else 'white_wool')
                    elif y == 1:
                        k.set(x, y, z, 'spruce_planks')
                    else:
                        k.set(x, y, z, 'air')
    for x, y, z, r in ((tx - 3, 19, tz + 2, 3.0), (tx + 3, 19, tz - 1, 3.4), (tx, 19, tz - 4, 2.6), (tx - 6, 17, tz + 5, 1.8), (tx + 2, 20, tz + 4, 2.2)):
        k.ball(x, y, z, r, 'white_wool')
    curve(k, [(tx + 7, 15, tz), (tx + 12, 14, tz), (tx + 12, 5, tz), (tx + 7, 4, tz)], 'stripped_dark_oak_wood[axis=y]', 1.0)
    k.air(tx - 8, 2, tz - 1, tx - 5, 4, tz + 1).fill(tx - 8, 1, tz - 1, tx - 6, 1, tz + 1, 'spruce_planks').fill(tx - 8, 5, tz - 2, tx - 7, 5, tz + 2, IRON)
    k.set(tx - 9, 1, tz, 'spruce_stairs[facing=east]').set(tx - 9, 1, tz + 1, 'spruce_stairs[facing=east]').set(tx - 9, 1, tz - 1, 'spruce_stairs[facing=east]')
    k.set(tx, 2, tz + 4, 'barrel[facing=up]').set(tx + 1, 2, tz + 4, 'barrel[facing=up]').set(tx, 3, tz + 4, 'lantern').bed(tx + 3, 2, tz - 2, 'north', 'yellow')
    k.loot(tx - 1, 2, tz - 4, 'south', kind='barrel')
    # -- in the barrel: a floor, a loft over the back half, vats in a row, a fire, a table, bees
    fy = 6
    for x in range(x0 + 4, x1 - 3):
        for z in range(cz - 13, cz + 14):
            r = 11.0 + 2.6 * math.sin((x - x0) / (x1 - x0) * math.pi)
            if math.hypot(fy - cy, z - cz) <= r - 1.0:
                k.set(x, fy, z, {'spruce_planks': 4, 'dark_oak_planks': 1})
            if x < x0 + 24 and math.hypot(16 - cy, z - cz) <= r - 1.0:
                k.set(x, 16, z, {'spruce_planks': 4, 'dark_oak_planks': 1})
                if x == x0 + 23:
                    k.set(x, 17, z, 'dark_oak_fence')
    # the door is cut in the head at the back, with a ramp of planks up to it
    k.air(x0 + 2, fy + 1, cz - 2, x0 + 3, fy + 4, cz + 2).air(x0 + 2, fy + 5, cz - 1, x0 + 3, fy + 5, cz + 1)
    for i in range(6):
        for z in range(cz - 2, cz + 3):
            k.fill(x0 + 1 - i, 0, z, x0 + 1 - i, 6 - i - 1, z, OAK).set(x0 + 1 - i, 6 - i, z, 'dark_oak_stairs[facing=east]') if x0 + 1 - i >= 0 else None
        for z in (cz - 3, cz + 3):
            k.fill(x0 + 1 - i, 0, z, x0 + 1 - i, 7 - i, z, OAK) if x0 + 1 - i >= 0 else None
    for x in (x0 + 1, x0):
        k.air(x, fy + 1, cz - 2, x, fy + 4, cz + 2)
    for i, x in enumerate((x0 + 27, x0 + 33, x0 + 39)):
        for y in range(fy + 1, fy + 7):
            k.disc(x, y, cz - 7, 2.6, IRON if y in (fy + 2, fy + 6) else 'stripped_oak_wood[axis=y]', inner=1.4)
        k.disc(x, fy + 5, cz - 7, 1.5, ('honeycomb_block', 'orange_stained_glass', 'yellow_stained_glass')[i]).disc(x, fy + 1, cz - 7, 1.5, 'spruce_planks')
        k.fill(x - 2, fy + 1, cz - 4, x + 2, fy + 1, cz - 4, 'spruce_slab[type=bottom]')
    k.fill(x0 + 29, fy, cz + 2, x0 + 32, fy, cz + 5, 'cobblestone').set(x0 + 30, fy + 1, cz + 3, 'campfire[facing=north,lit=true]').set(x0 + 31, fy + 1, cz + 4, 'campfire[facing=north,lit=true]').set(x0 + 31, fy + 1, cz + 3, 'campfire[facing=north,lit=true]').set(x0 + 30, fy + 1, cz + 4, 'campfire[facing=north,lit=true]')
    for y in range(26, 34):
        k.disc(x0 + 30.5, y, cz + 0.5, 2.0, 'air' if y < 30 else 'dark_oak_planks', inner=0 if y < 30 else 1.2)
    k.fill(x0 + 38, fy + 1, cz + 3, x0 + 41, fy + 1, cz + 4, 'spruce_slab[type=top]').set(x0 + 38, fy + 2, cz + 3, 'candle[candles=3,lit=true]').set(x0 + 40, fy + 2, cz + 4, 'orange_carpet').set(x0 + 41, fy + 2, cz + 3, 'flower_pot')
    k.chair(x0 + 39, fy + 1, cz + 2, 'north').chair(x0 + 40, fy + 1, cz + 5, 'south')
    for i in range(10):
        for z in (cz + 6, cz + 7):
            k.air(x0 + 24 - i, fy + 2 + i, z, x0 + 24 - i, fy + 5 + i, z).set(x0 + 24 - i, fy + 1 + i, z, 'spruce_stairs[facing=west]')
            k.set(x0 + 24 - i, fy + i, z, 'spruce_stairs[facing=east,half=top]') if i else None
    k.bed(x0 + 8, 17, cz - 5, 'north', 'red').set(x0 + 10, 17, cz - 6, 'barrel[facing=up]').set(x0 + 10, 18, cz - 6, 'lantern').fill(x0 + 6, 17, cz + 4, x0 + 8, 18, cz + 6, 'hay_block[axis=y]').set(x0 + 18, 17, cz - 6, 'bee_nest[facing=south,honey_level=5]').set(x0 + 20, 17, cz - 6, 'bee_nest[facing=south,honey_level=3]')
    k.loot(x0 + 6, 17, cz, 'east')
    for x, z in ((x0 + 8, cz - 5), (x0 + 16, cz + 7), (x0 + 24, cz - 6), (x0 + 42, cz - 4)):
        k.set(x, fy + 1, z, 'lantern' if x % 4 else 'barrel[facing=up]')
    k.fill(x0 + 6, fy + 1, cz - 8, x0 + 7, fy + 2, cz - 7, 'hay_block[axis=x]').set(x0 + 12, 15, cz, 'lantern[hanging=true]').set(x0 + 20, 15, cz + 3, 'lantern[hanging=true]').set(x0 + 36, fy + 1, cz + 7, 'lantern')
    b.note(x0 + 26, fy + 1, cz, "The Meadsman's Note", 'Barley in. Honey in. Wait. Honey in. Wait. I was told the hall drinks a hundred horns a night. It is a long walk and I have not been, but they come for the barrels and I never see them leave.',
           'They say the mead does not make anybody drunk in the hall. Only here. I have decided not to think about what that means.', facing='west')
    # his field, his hives and the next barrels, of the usual size
    for x in range(14, 50):
        for z in range(46, 54):
            if k.get(x, 0, z):
                k.set(x, 0, z, 'water' if x % 9 == 4 else 'farmland[moisture=7]')
                if x % 9 != 4:
                    k.set(x, 1, z, 'wheat[age=7]')
    for x, z in ((8, 44), (8, 47), (8, 50)):
        k.fill(x, 1, z, x, 1, z, 'stripped_dark_oak_log[axis=y]').set(x, 2, z, 'beehive[facing=east,honey_level=5]')
    for x, z in ((60, 8), (64, 7), (67, 11), (61, 13)):
        k.disc(x, 1, z, 1.4, IRON).disc(x, 2, z, 1.6, STAVE).disc(x, 3, z, 1.4, IRON)
    for x, z in ((6, 14), (52, 48), (62, 34)):
        k.lamp(x, 1, z, h=4, post='dark_oak_fence')
    return finish(k)


# the stones


TOLD = {
    'hall': ['......#......', '.....###.....', '....#####....', '...#######...', '..#########..', '.###########.', '#############', '.#.##.#.##.#.', '.#.##.#.##.#.', '.#.##.#.##.#.', '.###########.'],
    'shields': ['.###..###.', '#####.####', '#.###.#.##', '#####.####', '.###..###.', '..........', '.###..###.', '#####.####', '#.###.#.##', '#####.####', '.###..###.'],
    'horn': ['##.........', '###........', '.###.......', '.####......', '..####.....', '..#####....', '...######..', '....#######', '.....######', '.......####', '........###'],
    'boar': ['..........#..', '.########.##.', '#############', '#############', '.############', '.##########.#', '.##.##..##...', '.##.##..##...', '.#...#...#...'],
    'coat': ['...###...', '...###...', '..#####..', '.#######.', '##.###.##', '#..###..#', '...###...', '..#####..', '..#####..', '..##.##..', '..##.##..', '.###.###.'],
    'raven': ['..###......', '.#####.....', '##.####....', '..#######..', '...########', '....######.', '.....####..', '......#.#..', '.....##.##.']}


def standing(k, x, z, w, d, h, picture=None, lean=0.0, out=1, axis='x'):
    """A rough stone set on end with a picture cut into its face and filled with gold. axis is the way its face runs."""
    rows = TOLD.get(picture, [])
    pw, ph = (max(len(r) for r in rows), len(rows)) if rows else (0, 0)
    for y in range(0, h + 1):
        t = y / h
        half = w / 2 * (1 - 0.10 * t - max(0, t - 0.80) * 1.7) + 0.35 * math.sin(y * 0.9 + x)
        dep = d / 2 * (1 - 0.18 * t)
        sh = lean * t * h * 0.12
        for u in range(-w, w + 1):
            for v in range(-d, d + 1):
                if abs(u) <= half and abs(v) <= dep:
                    face = v * out >= dep - 1.0
                    j, i = (h - 5) - y, u + pw // 2
                    cut = rows and face and 0 <= j < ph and 0 <= i < len(rows[j]) and rows[j][i] == '#'
                    what = GOLD if cut else ROCK
                    k.set(*((x + u + sh, y, z + v) if axis == 'x' else (x + v, y, z + u + sh)), what)
    return k


def rune_ring(c):
    W, H, D = 89, 38, 89
    b = c.build('valhalla_rune_ring', (W, H, D), 'sixteen stones in three heaps of five, five and six, because the man who told them could not decide, round six tall ones with pictures of the hall as they '
                'understood it, and a roof of shields somebody began to build to see how it would look')
    k = Potter(b)
    fell(k, 3.7)
    cx = cz = 44
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - cz)
            if k.get(x, 0, z) and (r < 9 or 27 < r < 30):
                k.set(x, 0, z, {HALL: 2, 'gravel': 2, 'coarse_dirt': 1} if r > 9 else {HALL: 3, 'polished_deepslate': 1})
    # three groups by count
    for g, (n, a0, a1) in enumerate(((5, 100, 170), (5, 190, 260), (6, 290, 430))):
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / (n - 1)) if g < 2 else math.radians(a0 + (a1 - a0) * (i / (n - 1)) * 0.62)
            x, z = round(cx + 38 * math.cos(a)), round(cz + 38 * math.sin(a))
            axis = 'x' if abs(math.sin(a)) > 0.7 else 'z'
            standing(k, x, z, 4, 3, 9 + (i * 5 + g * 3) % 4, None, lean=(-1) ** i * 0.6, axis=axis)
            k.set(x, 13, z, 'air')
    # six tall ones with what was told, facing the middle
    for i, name in enumerate(('hall', 'shields', 'horn', 'coat', 'boar', 'raven')):
        a = math.radians(-90 + i * 60 + 30)
        x, z = round(cx + 21 * math.cos(a)), round(cz + 21 * math.sin(a))
        axis = 'x' if abs(math.sin(a)) > 0.6 else 'z'
        out = -1 if (math.sin(a) > 0 if axis == 'x' else math.cos(a) > 0) else 1
        standing(k, x, z, 15, 4, 22 + (i * 7) % 5, name, lean=0.35 * (-1) ** i, out=out, axis=axis)
        for s in (-1, 1):
            k.soft(x - round(6 * math.cos(a)) + (s * 4 if axis == 'x' else 0), 1, z - round(6 * math.sin(a)) + (s * 4 if axis == 'z' else 0), 'lantern')
    # the one in the middle fell. It is a table now, with a stair in its broken end and a box under it
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 3, cz + 4):
            for y in range(1, 5):
                if abs(z - cz) <= 3.2 - (y == 4) * 0.6 and (x < cx + 7 or y < 3):
                    k.set(x, y, z, ROCK if y < 4 or abs(z - cz) > 1 or (x + 40) % 5 in (0, 1) else GOLD)
    k.air(cx - 3, 1, cz - 1, cx + 2, 2, cz + 4).fill(cx - 3, 3, cz - 1, cx + 2, 3, cz + 3, 'stone')
    for i, x in enumerate((cx + 11, cx + 10, cx + 9)):
        k.fill(x, 0, cz - 1, x, i, cz + 1, 'andesite')
        for z in (cz - 1, cz, cz + 1):
            k.set(x, 1 + i, z, 'andesite_stairs[facing=west]')
    k.fill(cx + 7, 1, cz - 1, cx + 8, 3, cz + 1, 'andesite').set(cx + 7, 4, cz, 'andesite_stairs[facing=west]').set(cx + 7, 4, cz - 1, 'andesite_stairs[facing=west]').set(cx + 7, 4, cz + 1, 'andesite_stairs[facing=west]').air(cx + 8, 4, cz - 1, cx + 8, 7, cz + 1)
    k.loot(cx - 3, 1, cz, 'south').set(cx + 2, 1, cz, 'lantern')
    k.set(cx - 5, 5, cz, 'candle[candles=3,lit=true]').set(cx, 5, cz + 1, 'candle[candles=2,lit=true]').set(cx + 3, 5, cz - 1, 'candle[candles=1,lit=true]')
    # the roof of shields: a frame on eight posts, half covered, all in rows
    rx0, rx1, rz0, rz1 = cx - 11, cx + 11, 68, 84
    for x in (rx0, (rx0 + rx1) // 2 - 4, (rx0 + rx1) // 2 + 4, rx1):
        for z in (rz0, rz1):
            k.fill(x, 0, z, x, 8, z, 'stripped_dark_oak_log[axis=y]')
        for i in range(9):
            k.set(x, 9 + i, rz0 + i, 'stripped_dark_oak_wood[axis=y]').set(x, 9 + i, rz1 - i, 'stripped_dark_oak_wood[axis=y]').set(x, 8 + i, rz0 + i, 'stripped_dark_oak_wood[axis=y]').set(x, 8 + i, rz1 - i, 'stripped_dark_oak_wood[axis=y]')
    for z in (rz0, rz1):
        k.fill(rx0, 8, z, rx1, 8, z, 'stripped_dark_oak_log[axis=x]')
    k.fill(rx0, 17, (rz0 + rz1) // 2, rx1, 17, (rz0 + rz1) // 2, 'stripped_dark_oak_log[axis=x]')
    for side in (0, 1):
        for row in range(2):
            for col in range(4):
                if side and (row + col) % 3 == 0 or side and col > 2:
                    continue
                sx, sv = rx0 + 3 + col * 5.6, 2.2 + row * 4.3
                for u in range(-3, 4):
                    for v in range(-3, 4):
                        d = math.hypot(u, v)
                        if d <= 2.7:
                            q = sv + v * 0.75
                            z = rz0 + q if side == 0 else rz1 - q
                            k.set(sx + u, 10 + q, z, IRON if d > 2.0 else GOLD if d < 0.8 else SHIELD if (u > 0) == (v > 0) else 'red_terracotta')
    for i in range(5):
        shield(k, rx1 + 4, 3, 70 + i * 3, 2, 'x') if i % 2 == 0 else None
        k.fill(rx1 + 5, 1, 70 + i * 3, rx1 + 5, 4, 70 + i * 3, 'stripped_dark_oak_log[axis=y]') if i % 2 == 0 else None
    k.fill(rx0 + 4, 1, 75, rx0 + 9, 1, 76, 'spruce_slab[type=top]').set(rx0 + 5, 2, 75, 'candle[candles=3,lit=true]').set(rx0 + 8, 2, 76, 'white_carpet').set(rx1 - 3, 1, 80, 'barrel[facing=up]').set(rx1 - 3, 2, 80, 'lantern').set(rx1 - 4, 1, 81, 'smithing_table')
    k.loot(rx0 + 2, 1, 82, 'north', kind='barrel')
    b.note(cx, 1, cz + 12, 'The Stones', 'We put these up to remember what we were told. A hall. A very big hall. The roof is made of shields, all the same, all in rows. The man who told us was sure about the shields.',
           'He said the doors were five on one side and five on the other. Then he said six. Then he went to find his coat. We have set a stone for each number we were given.',
           'It stands on flat grass where the rows are. If you hear singing you are close. If it is always the same line, you are very close.', facing='south')
    return finish(k)


# the ship


def ship_grave(c):
    W, H, D = 101, 58, 57
    b = c.build('valhalla_ship_grave', (W, H, D), 'a longship that came up from the fjord by itself: it stands on its oars like something with twenty legs, a shield on the rail for everybody who ought to have '
                'been rowing, and there is a rope up to it')
    k = Potter(b)
    fell(k, 4.9)
    cz, x0, x1, keel = 28, 12, 86, 10
    rail = {}
    # the hull: clinker boards, a keel that curves up at both ends
    for x in range(x0, x1 + 1):
        t = (x - (x0 + x1) / 2) / ((x1 - x0) / 2)
        half = 8.4 * max(0, 1 - abs(t) ** 2.5) ** 0.75
        low = keel + 11.0 * abs(t) ** 3.4
        high = keel + 8.5 + 9.0 * abs(t) ** 3.0
        rail[x] = (half, high)
        for y in range(int(low), int(high) + 1):
            q = max(0, min(1, (y - low) / 5.5))
            w = half * (q ** 0.55)
            for z in range(cz - 10, cz + 11):
                d = abs(z - cz)
                if d <= w + 0.3:
                    if d > w - 1.1 or y == int(low):
                        k.set(x, y, z, 'dark_oak_planks' if int(y - low) % 2 else 'spruce_planks')
                    elif y <= keel + 3 and abs(t) < 0.86:
                        k.set(x, y, z, 'spruce_planks' if y == keel + 3 else 'dark_oak_planks')
                    elif y == int(high) - 4 and abs(t) > 0.78:
                        k.set(x, y, z, 'spruce_planks')
        for d in (0, 1):
            k.set(x, low - d, cz, 'stripped_dark_oak_wood[axis=x]')
    deck = keel + 3
    # the head and the tail
    head = [(x1 - 2, 27, cz), (x1 + 4, 33, cz), (x1 + 6, 40, cz), (x1 + 4, 46, cz), (x1 + 6, 50, cz)]
    limb(k, head, 1.7, 1.4, 'dark_oak_planks')
    limb(k, [(x1 + 4, 50, cz), (x1 + 11, 49, cz)], 2.4, 1.4, 'dark_oak_planks'), limb(k, [(x1 + 5, 47.4, cz), (x1 + 10, 46.2, cz)], 1.2, 0.8, 'red_terracotta')
    for s in (-1, 1):
        k.set(x1 + 6, 51, cz + s * 2, GOLD).line((x1 + 3, 52, cz + s * 1), (x1 - 1, 55, cz + s * 2), GOLD)
        for i in range(4):
            k.set(x1 + 3 - i % 2, 38 + i * 3, cz, 'red_terracotta')
    for i in range(6):
        k.set(x1 + 1 - i // 3, 30 + i * 3, cz, GOLD) if i < 5 else None
    limb(k, [(x0 + 2, 27, cz), (x0 - 3, 33, cz), (x0 - 3, 40, cz), (x0 + 2, 44, cz), (x0 + 6, 42, cz), (x0 + 5, 38, cz)], 1.6, 0.9, 'dark_oak_planks')
    k.ball(x0 + 5, 37.6, cz, 1.3, GOLD)
    # oars, ten to a side, bent at the knee, with their blades set down on the grass
    for i in range(10):
        x = x0 + 14 + i * 5.4
        half, high = rail[round(x)]
        for s in (-1, 1):
            step = 3.0 * math.sin(i * 1.9 + (0 if s > 0 else 1.6))
            a, m, e = (x, high - 2.0, cz + s * (half - 0.5)), (x + step * 0.5, high - 3.4, cz + s * (half + 7)), (x + step, 1.2, cz + s * (half + 13))
            limb(k, [a, m], 0.75, 0.75, 'stripped_oak_wood[axis=z]'), limb(k, [m, e], 0.75, 0.75, 'stripped_oak_wood[axis=y]')
            limb(k, [(e[0], 1, e[2]), (e[0], 6, e[2] - s * 2.0)], 1.5, 0.9, 'oak_planks')
            for q in (-1, 0, 1):
                k.set(e[0] + q, 0, e[2] + s, 'coarse_dirt') if k.get(round(e[0] + q), 0, round(e[2] + s)) else None
    # shields all along the rail, every one the same
    for i in range(12):
        x = round(x0 + 10 + i * 4.9)
        half, high = rail[x]
        for s in (-1, 1):
            for u in range(-2, 3):
                for v in range(-2, 3):
                    d = math.hypot(u, v)
                    if d <= 2.3:
                        h2 = rail[x + u][0]
                        k.set(x + u, round(high) - 1 + v, cz + s * round(h2 + 1), IRON if d > 1.8 else GOLD if d == 0 else 'red_terracotta' if (u > 0) == (v > 0) else 'white_terracotta')
    # the mast, the yard and a sail with two holes in it
    mx = (x0 + x1) // 2 - 2
    k.fill(mx, keel, cz, mx, 54, cz, 'stripped_spruce_log[axis=y]').fill(mx - 1, deck, cz - 1, mx + 1, deck + 2, cz + 1, OAK).set(mx, 55, cz, GOLD)
    k.fill(mx + 1, 50, cz - 17, mx + 1, 50, cz + 17, 'stripped_spruce_log[axis=z]')
    for y in range(28, 50):
        for z in range(cz - 16, cz + 17):
            belly = 4.4 * math.sin((y - 27) / 23 * math.pi) * (1 - ((z - cz) / 20) ** 2)
            if (z - cz + 8) ** 2 + (y - 35) ** 2 < 9 or (z - cz - 10) ** 2 * 0.6 + (y - 42) ** 2 < 6 or y < 28 + 1.6 * abs(math.sin(z * 0.7)):
                continue
            k.set(mx + 1 + belly, y, z, 'red_wool' if ((z - cz + 40) // 5) % 2 else 'white_wool')
    # on deck: benches for nobody, a tent over the one it was set down for and what they gave them
    for i in range(10):
        x = round(x0 + 14 + i * 5.4)
        if abs(x - mx) > 4 and not 26 <= x <= 40:
            for s in (-1, 1):
                k.set(x, deck + 1, cz + s * 5, 'spruce_slab[type=top]').set(x, deck + 1, cz + s * 4, 'spruce_slab[type=top]').set(x + 1, deck + 1, cz + s * (6 if not k.empty(x + 1, deck, cz + s * 6) else 5), 'barrel[facing=up]') if i % 3 == 0 else k.set(x, deck + 1, cz + s * 5, 'spruce_slab[type=top]').set(x, deck + 1, cz + s * 4, 'spruce_slab[type=top]')
    for x in range(27, 40):
        for i in range(6):
            for s in (-1, 1):
                k.set(x, deck + 1 + i, cz + s * (6 - i), 'white_wool' if x % 4 else 'red_wool')
        k.set(x, deck + 7, cz, 'stripped_dark_oak_log[axis=x]')
    for s in (-1, 1):
        for x in (26, 40):
            k.line((x, deck + 1, cz + s * 6), (x, deck + 8, cz - s * 1), 'stripped_dark_oak_wood[axis=y]')
    k.fill(30, deck + 1, cz - 1, 35, deck + 1, cz + 1, 'dark_oak_planks').fill(31, deck + 2, cz, 34, deck + 2, cz, 'red_carpet').set(30, deck + 2, cz, 'candle[candles=3,lit=true]').set(35, deck + 2, cz, 'candle[candles=3,lit=true]')
    k.set(28, deck + 1, cz - 2, 'lantern').set(37, deck + 1, cz + 2, 'lantern').set(mx + 3, deck + 1, cz - 3, 'lantern').set(x1 - 22, deck + 1, cz + 2, 'lantern').set(x0 + 14, deck + 1, cz + 2, 'lantern')
    k.loot(37, deck + 1, cz - 2, 'west'), k.loot(x1 - 20, deck + 1, cz - 3, 'south', kind='barrel')
    b.note(mx + 6, deck + 1, cz + 1, 'The Ship', 'It came up the fjord on its own. There was nobody to steer. We pulled it up out of the water and set it down and put a shield on the rail for each person who ought to have been rowing.',
           'The shields are the same on every side. We made them the same. A grave should look like somebody cared how it looked.', 'It was nearer the water when we set it down.', facing='east')
    # the way up: a ladder on the anchor post under the stern, and its track behind it, all the way from the shore
    k.fill(24, 0, cz + 1, 24, deck + 1, cz + 1, 'stripped_dark_oak_log[axis=y]').fill(24, 1, cz + 2, 24, deck, cz + 2, 'ladder[facing=south]').air(24, deck + 1, cz + 1, 25, deck + 3, cz + 3).set(24, deck, cz + 1, 'spruce_planks').fill(23, deck, cz + 3, 25, deck, cz + 3, 'spruce_planks')
    for i in range(7):
        for s in (-1, 1):
            x = 3 + i * 3
            z = cz + s * (19 + (i % 2) * 3)
            if k.get(x, 0, z):
                k.set(x, 0, z, 'mud').set(x + 1, 0, z, 'mud')
    for x, z in ((8, 10), (8, 46), (92, 44), (90, 12)):
        k.lamp(x, 1, z, h=4, post='dark_oak_fence')
    for x, z, r in ((58, 6, 2.4), (30, 52, 2.0), (94, 28, 2.2), (4, 28, 1.8)):
        k.rock(x, 1, z, r, ROCK)
    return finish(k)


def draw(c):
    rune_ring(c)
    ship_grave(c)
    meadsmans_hut(c)
    fighting_yard(c)
