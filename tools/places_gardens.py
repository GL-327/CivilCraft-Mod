"""The places round The Hanging Gardens (C11). The copy grew out of one piece of stage scenery, so everything here is whole from the front and canvas on battens from behind,
with a brace and a weight to hold it up: a watering can as big as a barn with a greenhouse in it, the screw that lifts the water with nobody at the crank, a toy theatre with
all its scenery standing and the fly loft where the Flyman keeps the rest. copy_c11.py calls draw(c)."""

import math
import random

from craft import BACK
from joinery import LETTERS, curve, field, letters, ragged, winding
from places_kilnworld import Potter, finish
from places_stoppedstorm import limb

LAND = {'grass_block': 6, 'moss_block': 2, 'cc:gardens_loam': 1}
BRICK = {'stone_bricks': 5, 'mossy_stone_bricks': 3}
BOARD = {'spruce_planks': 6, 'dark_oak_planks': 1}
LATH = 'stripped_spruce_wood[axis=y]'
CANVAS = {'white_wool': 6, 'light_gray_wool': 1}
TIN, RIM = 'light_gray_concrete', 'iron_block'
RED = {'red_wool': 7, 'red_concrete': 1}
GOLD = 'gold_block'
ROPE = 'iron_chain[axis=y]'


def ground(k, mix=LAND, depth=5, seed=0.4):
    return field(k, lambda x, z: None if ragged(k, x, z, depth, seed) < 0 else (0, mix))


def flat(k, x0, y0, z, rows, key, back=-1, scale=1, brace=True):
    """A piece of scenery: painted on one side, canvas on battens on the other. rows from the top, a letter for each block or a dot. back is the side of z its battens are on."""
    h, w = len(rows), max(len(r) for r in rows)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch not in key:
                continue
            for p in range(scale):
                for q in range(scale):
                    x, y = x0 + i * scale + p, y0 + (h - 1 - j) * scale + q
                    k.set(x, y, z, key[ch])
                    lath = (x - x0) % 5 == 0 or (y - y0) % 5 == 0
                    k.set(x, y, z + back, LATH if lath else 'white_wool')
    if brace:
        for x in (x0 + w * scale // 4, x0 + 3 * w * scale // 4):
            n = min(h * scale - 2, 7)
            for i in range(n):
                if k.b.empty(x, y0 + n - 1 - i, z + back * (2 + i // 2)):
                    k.set(x, y0 + n - 1 - i, z + back * (2 + i // 2), 'spruce_fence')
            k.set(x, y0, z + back * (2 + (n - 1) // 2), 'iron_block')
    return k


def behind(k, x0, x1, y0, y1, z, inside, out=-1):
    """The back of a big piece of scenery: canvas where inside(x, y) says, a lattice of battens on it, braces to the ground and a word for whoever sets it up."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if inside(x, y):
                k.set(x, y, z, 'white_wool')
                if (x - x0) % 6 == 0 or (y - y0) % 6 == 0:
                    k.set(x, y, z + out, LATH)
    for x in range(x0 + 6, x1 - 2, 12):
        high = max([y for y in range(y0, y1 + 1) if inside(x, y)] or [0]) - 3
        n = min(high, 14)
        for i in range(n):
            k.set(x, n - i, z + out * (2 + i // 2), LATH)
        k.fill(x - 1, 1, z + out * (2 + n // 2), x + 1, 1, z + out * (3 + n // 2), 'iron_block')
    return k


# the can


def potting_shed(c):
    W, H, D = 89, 46, 57
    b = c.build('gardens_potting_shed', (W, H, D), 'a watering can as big as a barn with the potting shed inside it, tipped just enough to pour: from the front it is tin and glass and from behind it is '
                'canvas on battens with a brace to stop it falling over')
    k = Potter(b)
    ground(k, seed=1.1)
    cx, cz, r, cut = 30, 27, 15, 19
    k.disc(cx, 0, cz, r + 1, BRICK)
    # the body: a tin foot, a belt of glass between ribs, a tin shoulder. Behind the line it was sawn along there is nothing
    for y in range(1, 27):
        for x in range(cx - r - 1, cx + r + 2):
            for z in range(cut, cz + r + 2):
                d = math.hypot(x - cx, z - cz)
                if d > r + 0.35:
                    continue
                if d > r - 0.75:
                    a = math.degrees(math.atan2(z - cz, x - cx)) % 360
                    rib = a % 18 < 4.5
                    what = RIM if y in (1, 5, 20, 26) else TIN if y < 5 or y > 20 or rib else 'glass'
                    k.set(x, y, z, what)
                else:
                    k.set(x, y, z, 'air')
    for a in range(0, 360, 3):
        x, z = cx + (r + 0.9) * math.cos(math.radians(a)), cz + (r + 0.9) * math.sin(math.radians(a))
        if z >= cut:
            k.set(x, 26, z, RIM).set(x, 5, z, RIM)
    # half a lid, a big handle over it and one behind
    for x in range(cx - r, cx + r + 1):
        for z in range(cut, cz + r + 1):
            if math.hypot(x - cx, z - cz) <= r and x > cx - 2:
                k.set(x, 26, z, TIN).set(x, 27, z, 'iron_trapdoor[facing=north,half=bottom,open=false]') if (x + z) % 5 else k.set(x, 26, z, TIN)
    for w in (-1, 0, 1):
        curve(k, [(cx - 13, 26, cz + w), (cx - 12, 33, cz + w), (cx - 5, 39, cz + w), (cx + 5, 39, cz + w), (cx + 12, 33, cz + w), (cx + 13, 26, cz + w)], 'spruce_planks' if w else 'dark_oak_planks', 1 if w == 0 else 0)
        curve(k, [(cx - r, 23, cz + w), (cx - r - 6, 20, cz + w), (cx - r - 7, 12, cz + w), (cx - r, 6, cz + w)], RIM if w else 'light_gray_concrete', 1 if w == 0 else 0)
    # the spout, with a stair on its back, and the rose at the end of it
    limb(k, [(cx + r - 1, 6, cz + 2), (cx + r + 8, 11, cz + 2), (cx + r + 25, 27, cz + 2)], 3.4, 2.2, TIN)
    ex, ey = cx + r + 26, 28
    for i in range(6):
        rr = 2.6 + i * 1.0
        ox, oy = ex + i * 0.75, ey + i * 0.75
        for x in range(int(ox - rr - 1), int(ox + rr + 2)):
            for y in range(int(oy - rr - 1), int(oy + rr + 2)):
                for z in range(int(cz + 2 - rr - 1), int(cz + 2 + rr + 2)):
                    ax, ay, az = x - ox, y - oy, z - cz - 2
                    along = (ax + ay) * 0.7071
                    if abs(along) < 0.75 and ax * ax + ay * ay + az * az - along * along <= rr * rr:
                        k.set(x, y, z, 'black_concrete' if i == 5 and (x + y + z) % 3 == 0 else RIM if i == 5 else TIN)
    # what comes out of it, in glass, and the bed it falls on
    rnd = random.Random(3)
    bx0, bx1, bz0, bz1 = 66, 86, 18, 42
    for x in range(bx0, bx1 + 1):
        for z in range(bz0, bz1 + 1):
            e = min(x - bx0, bx1 - x, z - bz0, bz1 - z)
            k.set(x, 0, z, {'rooted_dirt': 3, 'coarse_dirt': 2, 'moss_block': 1} if e else BRICK)
            if e == 0:
                k.set(x, 1, z, 'spruce_planks')
    for n in range(26):
        z = cz + 2 + rnd.uniform(-5, 5)
        reach = 8 + rnd.random() * 9
        pts = [(ex + 4 + t * reach / 8, ey + 4 + t * 0.55 - (t * t) * (33 / 64) * (0.9 + 0.1 * (n % 3)), z + (z - cz - 2) * 0.05 * t) for t in range(9)]
        for a, q in zip(pts, pts[1:]):
            m = max(1, int(math.dist(a, q)))
            for i in range(m):
                p = [a[j] + (q[j] - a[j]) * i / m for j in range(3)]
                if p[1] >= 1 and p[0] < W - 1 and k.b.empty(round(p[0]), round(p[1]), round(p[2])) and (n + i) % 5:
                    k.set(*p, 'light_blue_stained_glass')
    k.fill(76, 0, 26, 82, 0, 32, 'water')
    for x in range(bx0 + 1, bx1):
        for z in range(bz0 + 1, bz1):
            if str(k.get(x, 0, z)).split(':')[-1] in ('rooted_dirt', 'coarse_dirt', 'moss_block') and k.b.empty(x, 1, z):
                pick = (x // 3 * 5 + z // 4) % 6
                if pick == 0:
                    k.set(x, 1, z, 'sunflower[half=lower]').set(x, 2, z, 'sunflower[half=upper]') if (x + z) % 2 and k.b.empty(x, 2, z) else None
                elif pick == 1:
                    k.set(x, 1, z, 'lilac[half=lower]').set(x, 2, z, 'lilac[half=upper]') if (x + z) % 2 and k.b.empty(x, 2, z) else None
                elif (x + 2 * z) % 3:
                    k.set(x, 1, z, ('allium', 'poppy', 'cornflower', 'oxeye_daisy')[pick - 2])
    # the back
    behind(k, cx - r, cx + r, 1, 26, cut - 1, lambda x, y: True)
    for i, ch in enumerate('BACK'):
        letters(k, cx + 8 - i * 4, 14, cut - 2, ch, 'red_terracotta', 'north')
    k.air(cx - 9, 1, cut - 2, cx - 7, 3, cut).fill(cx - 10, 1, cut - 2, cx - 10, 4, cut - 2, LATH).fill(cx - 6, 1, cut - 2, cx - 6, 4, cut - 2, LATH).fill(cx - 10, 4, cut - 2, cx - 6, 4, cut - 2, LATH)
    # -- inside: benches with every pot labelled, a gallery half way up, a tree that came up through it
    k.air(cx - 2, 1, cz + r - 2, cx + 2, 4, cz + r + 1).fill(cx - 3, 1, cz + r, cx - 3, 5, cz + r, RIM).fill(cx + 3, 1, cz + r, cx + 3, 5, cz + r, RIM).fill(cx - 3, 5, cz + r, cx + 3, 5, cz + r, RIM)
    k.path([(cx, 56), (cx, cz + r)], 4, {'gravel': 3, 'dirt_path': 3})
    for x in range(cx - r + 1, cx + r):
        for z in range(cut, cz + r):
            d = math.hypot(x - cx, z - cz)
            if d < r - 0.8:
                k.set(x, 0, z, {'terracotta': 5, 'gravel': 1} if abs(x - cx) > 2 else {'gravel': 3, 'dirt_path': 3})
                if d > r - 5 or z < cut + 4:
                    k.set(x, 11, z, BOARD)
                    if (r - 5 < d < r - 4 and z >= cut + 4) or z == cut + 4 and d <= r - 4:
                        k.set(x, 12, z, 'spruce_fence')
    pots = ['potted_fern', 'potted_azalea_bush', 'potted_cornflower', 'potted_red_tulip', 'potted_allium', 'potted_oxeye_daisy', 'potted_lily_of_the_valley', 'potted_bamboo']
    for a in range(-40, 221, 5):
        if 66 < a < 114:
            continue
        for y in (1, 12):
            x, z = round(cx + (r - 1.9) * math.cos(math.radians(a))), round(cz + (r - 1.9) * math.sin(math.radians(a)))
            if z > cut + 1:
                k.set(x, y, z, 'spruce_slab[type=top]').set(x, y + 1, z, pots[(a // 5) % 8])
    for x in range(cx - 11, cx + 12, 3):
        if abs(x - cx + 8) > 2:
            k.set(x, 1, cut + 1, 'spruce_slab[type=top]').set(x, 2, cut + 1, pots[(x * 3) % 8])
    # a trough with its own tap, a fig in a tub, sacks and the tools
    k.fill(cx + 4, 1, cz - 4, cx + 9, 1, cz - 4, 'water_cauldron[level=3]')
    k.disc(cx - 5, 1, cz + 3, 2.4, 'terracotta', inner=1.4).disc(cx - 5, 1, cz + 3, 1.4, 'rooted_dirt').tree(cx - 5, 2, cz + 3, h=17, log='oak_log', leaves='flowering_azalea_leaves', r=4, kind='round')
    k.set(cx + 8, 1, cz + 4, 'composter').set(cx + 9, 1, cz + 3, 'barrel[facing=up]').set(cx + 7, 1, cz + 5, 'smithing_table').set(cx + 9, 2, cz + 3, 'lantern')
    for x in range(cx + 3, cx + 14):
        for z in range(cut + 1, cz + 4):
            if math.hypot(x - cx, z - cz) < r - 0.8:
                k.set(x, 11, z, BOARD).air(x, 12, z, x, 13, z)
                if x == cx + 3 or z == cz + 3:
                    k.set(x, 12, z, 'spruce_fence')
    k.set(cx + 3, 12, cut + 2, 'air').set(cx + 3, 12, cut + 3, 'air')
    winding(k, cx + 8, cz - 1, 0.8, 2.4, 1, 11, 'spruce_slab', per=8, turn=0.5, clear=3)
    for x in range(cx + 5, cx + 12):
        for z in range(cz - 4, cz + 3):
            part = (math.atan2(z - cz + 1, x - cx - 8) / math.tau - 0.5) % 1.0
            if 0.7 < math.hypot(x - cx - 8, z - cz + 1) <= 2.8 and part < 3.2 / 8 and k.get(x, 11, z) == 'spruce_planks':
                k.set(x, 11, z, 'air')
    k.fill(cx + 8, 1, cz - 1, cx + 8, 13, cz - 1, LATH)
    for x, z in ((cx - 6, cut + 2), (cx + 6, cut + 2)):
        k.set(x, 12, z, 'lantern')
    for x, y, z in ((cx - 8, 1, cz - 2), (cx - 3, 1, cz - 5), (cx + 3, 1, cz + 8), (cx - 3, 1, cz + 9)):
        k.soft(x, y, z, 'lantern')
    k.loot(cx - 11, 12, cut + 1, 'south'), k.loot(cx + 10, 1, cut + 2, 'south', kind='barrel')
    b.note(cx + 2, 1, cz - 2, "The Gardener's Notebook", 'Day one. Fennel, mint, three kinds of thyme. Everything is labelled in a hand I do not know.',
           'The labels are right. Every one of them. The sage is sage. I did not plant it.',
           'Day nine. I have not watered a thing. The soil is damp when I put my finger in it. It is damp when I take my finger out.', facing='west')
    for x, z in ((20, 52), (40, 52), (62, 46), (62, 14), (10, 44)):
        k.lamp(x, 1, z, h=4)
    k.scatter(3, 44, 60, 55, 1, ['short_grass', 'fern', 'dandelion', 'allium'], 0.14, on=('grass_block', 'moss_block'))
    return finish(k)


# the screw


def pump_house(c):
    W, H, D = 87, 58, 49
    b = c.build('gardens_pump_house', (W, H, D), 'the screw that lifts the water: a drum fifty long that leans on a tower with a blade wound round inside it, a pool under one end and a basin over the '
                'other that pours it all back, and nobody at the crank')
    k = Potter(b)
    ground(k, seed=3.3)
    # the pool it stands in
    for x in range(3, 36):
        for z in range(8, 42):
            r = math.hypot((x - 19) / 16.0, (z - 25) / 16.0)
            if r <= 1:
                k.set(x, 0, z, 'water' if r < 0.86 else BRICK).set(x, 1, z, BRICK if 0.86 <= r else 'air')
                if 0.86 <= r:
                    k.set(x, 1, z, 'stone_brick_slab[type=bottom]' if (x + z) % 5 else BRICK)
    # -- the tower: brick in front, battens behind
    tx, tz, tr, cut, top = 68, 25, 11, 18, 40
    k.disc(tx, 0, tz, tr + 1, BRICK)
    for y in range(1, top + 1):
        for x in range(tx - tr - 1, tx + tr + 2):
            for z in range(cut, tz + tr + 2):
                d = math.hypot(x - tx, z - tz)
                if d <= tr + 0.35:
                    a = math.degrees(math.atan2(z - tz, x - tx)) % 360
                    pier = a % 30 < 6
                    slot = 13 < a % 30 < 20 and y % 9 in (4, 5, 6, 7)
                    k.set(x, y, z, ('polished_andesite' if y % 9 == 0 or pier else 'glass' if slot else BRICK) if d > tr - 1 else 'air')
                elif d <= tr + 1.2 and (y in (1, 2, top) or y % 9 == 0):
                    k.set(x, y, z, 'polished_andesite')
    for y in (9, 18, 27, top):
        for x in range(tx - tr, tx + tr + 1):
            for z in range(cut, tz + tr + 1):
                if math.hypot(x - tx, z - tz) <= tr - 1:
                    k.set(x, y, z, BOARD if y < top else BRICK)
    behind(k, tx - tr, tx + tr, 1, top, cut - 1, lambda x, y: True)
    letters(k, tx + 7, 22, cut - 2, 'BACK', 'red_terracotta', 'north')
    # the basin on top and the falls down its front into a channel that runs back to the pool
    for x in range(tx - tr - 3, tx + tr + 4):
        for z in range(cut - 1, tz + tr + 4):
            d = math.hypot(x - tx, z - tz)
            if d <= tr + 3:
                k.set(x, top + 1, z, BRICK)
                if d > tr + 1.8 or z == cut - 1:
                    k.fill(x, top + 2, z, x, top + 3, z, 'polished_andesite')
                else:
                    k.set(x, top + 2, z, 'water').set(x, top + 3, z, 'water')
    for x in (tx - 6, tx, tx + 6):
        for w in (-1, 0, 1):
            zz = round(tz + math.sqrt(max(0, (tr + 2.6) ** 2 - (x + w - tx) ** 2)))
            k.set(x + w, top + 3, zz, 'water')
            for y in range(1, top + 3):
                k.set(x + w, y, zz + 1, 'light_blue_stained_glass' if (x + w + y) % 7 else 'white_stained_glass')
                k.soft(x + w, y, zz, 'light_blue_stained_glass') if y > top else None
            k.set(x + w, top + 3, zz + 1, 'light_blue_stained_glass')
            k.fill(x + w, 0, zz, x + w, 0, zz + 3, 'water')
    for x in range(20, tx + 9):
        for z in (39, 40, 41):
            k.set(x, 0, z, 'water')
        k.set(x, 1, 38, BRICK if x % 6 == 0 else 'stone_brick_slab[type=bottom]').set(x, 0, 38, BRICK).set(x, 1, 42, BRICK if x % 6 == 0 else 'stone_brick_slab[type=bottom]').set(x, 0, 42, BRICK)
    for x in range(tx - 8, tx + 9):
        k.set(x, 1, 38, 'air')
    for x in (44, 45, 46):
        k.fill(x, 1, 38, x, 1, 42, 'spruce_slab[type=top]')
    for z in range(34, 40):
        for x in (18, 19, 20):
            k.set(x, 0, z, 'water').set(x, 1, z, 'air')

    # -- the screw itself: its axle goes from under the pool to over the basin
    a, e, r = (12.0, 1.0, 25.0), (59.5, 44.0, 25.0), 6.4
    n = math.dist(a, e)
    d = [(e[i] - a[i]) / n for i in range(3)]
    up = [-d[1], d[0], 0.0]                      # square to the axle, in the picture
    for x in range(3, 68):
        for y in range(0, H):
            for z in range(17, 34):
                p = (x - a[0], y - a[1], z - a[2])
                t = sum(p[i] * d[i] for i in range(3))
                if not 0 <= t <= n:
                    continue
                u, v = sum(p[i] * up[i] for i in range(3)), p[2]
                q = math.hypot(u, v)
                if q > r + 0.6:
                    continue
                ang = math.atan2(v, u)
                blade = (t / 9.0 + ang / math.tau) % 1.0
                if q <= 0.9:
                    k.set(x, y, z, 'stripped_dark_oak_wood[axis=x]')
                elif q > r - 0.45:
                    hoop = t % 9 < 1.3 or t < 1.4 or t > n - 1.4
                    if u < -1.6 or hoop:        # the lower side is planked, the upper open between its hoops
                        k.set(x, y, z, 'iron_block' if hoop else BOARD)
                elif blade < 0.13:
                    k.set(x, y, z, {'oak_planks': 5, 'spruce_planks': 1})
                elif blade < 0.42 and u < -0.5 - (blade - 0.13) * 6:
                    k.set(x, y, z, 'light_blue_stained_glass')
    # the crank at the lower end, as high as two people, and nobody
    for i in range(8):
        ang = i * math.pi / 4 + 0.2
        limb(k, [(9.5, 3, 25), (9.5, 3 + 6 * math.sin(ang), 25 + 6 * math.cos(ang))], 0.6, 0.6, 'stripped_oak_wood[axis=y]') if 3 + 6 * math.sin(ang) > 1 else None
    # trestles under it, and a stair beside it on the south, all the way from the pool to the basin
    for x in (24, 36, 48):
        t = (x - a[0]) / (e[0] - a[0])
        y = a[1] + (e[1] - a[1]) * t - r - 2
        for z in (19, 31):
            k.fill(x, 0, z, x, y, z, 'stripped_spruce_log[axis=y]').fill(x + 1, 0, z, x + 1, y, z, 'stripped_spruce_log[axis=y]')
        k.fill(x, y, 19, x + 1, y, 31, 'stripped_spruce_log[axis=z]').line((x, 2, 20), (x, y - 1, 30), LATH) if y > 5 else None
    sx, sy, sz = 24, 1, 35
    while sy <= top + 1:
        for z in (sz, sz + 1):
            if x < W:
                k.air(sx, sy + 1, z, sx, sy + 4, z)
                k.set(sx, sy, z, 'spruce_stairs[facing=east]')
                if sy > 1:
                    k.set(sx, sy - 1, z, 'spruce_stairs[facing=west,half=top]')
        k.set(sx, sy + 1, sz + 2, 'spruce_fence').set(sx, sy, sz + 2, 'spruce_planks')
        if sx % 8 == 0 and sy > 3:
            k.fill(sx, 0, sz + 2, sx, sy - 1, sz + 2, 'stripped_spruce_log[axis=y]').set(sx, sy + 2, sz + 2, 'lantern')
        sx, sy = sx + 1, sy + 1
        if sx > 54:
            break
    # the stair ends at a deck on the tower's shoulder, and a door
    k.fill(sx - 1, sy - 1, sz - 6, sx + 3, sy - 1, sz + 1, BOARD)
    for x in range(sx, sx + 4):
        k.set(x, sy, sz + 1, 'spruce_fence')
    dy = sy
    for x in range(tx - tr - 2, tx - tr + 3):
        k.air(x, dy, 29, x, dy + 2, 31).fill(x, dy - 1, 29, x, dy - 1, 31, BOARD)
    k.fill(tx - tr + 1, dy - 1, 24, tx - tr + 6, dy - 1, 33, BOARD)
    # -- in the tower: a shaft of glass with water that climbs and takes people along, a stair for the way down
    k.fill(tx - 1, 0, tz - 1, tx + 1, 0, tz + 1, 'soul_sand')
    for y in range(1, top + 1):
        for x in range(tx - 2, tx + 3):
            for z in range(tz - 2, tz + 3):
                rim = x in (tx - 2, tx + 2) or z in (tz - 2, tz + 2)
                k.set(x, y, z, 'glass' if rim else 'bubble_column[drag=false]')
    k.fill(tx - 1, top + 1, tz - 1, tx + 1, top + 1, tz + 1, 'bubble_column[drag=false]')
    k.door(tx, 1, tz + 2, 'south', 'spruce_door')
    k.air(tx - 1, 1, tz + tr - 2, tx + 1, 3, tz + tr + 2).fill(tx - 1, 0, tz + tr, tx + 1, 0, tz + tr + 3, BRICK)
    winding(k, tx, tz, 5.0, 7.4, 1, dy - 1, 'stone_brick_slab', per=16, turn=0.62, clear=3)
    k.fill(tx - 2, dy, 32, tx - 2, dy, 33, 'air')
    for y in (1, 10, 19, 28):
        for x, z in ((tx - 8, tz - 4), (tx + 8, tz - 4)):
            k.soft(x, y, z, 'lantern')
    # from the deck round the shaft to the other side
    for x in range(tx - 5, tx + 10):
        for z in (tz + 3, tz + 4):
            k.set(x, dy - 1, z, BOARD).air(x, dy, z, x, dy + 2, z)
    # the way on to the basin is by water
    for x in range(tx + 2, tx + 10):
        k.set(x, dy - 1, tz + 1, BOARD).set(x, dy - 1, tz, BOARD).set(x, dy - 1, tz + 2, BOARD)
    k.set(tx - 7, 1, tz + 4, 'barrel[facing=up]').set(tx - 6, 1, tz + 5, 'water_cauldron[level=3]').set(tx + 6, 1, tz + 5, 'smithing_table')
    k.loot(tx - 7, 1, tz - 5, 'south'), k.loot(tx + 7, dy, tz + 1, 'west', kind='barrel')
    b.note(tx + 3, 1, tz + 7, 'The Pump Log', 'The water comes up the middle. Nobody pushes it. It was coming up when we arrived and it is coming up now.',
           'We went down to look for the pump. The floor is soul sand and under it there is more soul sand. We stopped digging.',
           'It lifts people too. We have all been up and we have all come down by the stairs. The big screw outside turns nothing. It was painted to look wet and it is wet.', facing='west')
    for x, z in ((8, 45), (40, 45), (80, 44), (6, 6)):
        k.lamp(x, 1, z, h=4)
    k.scatter(3, 43, 84, 47, 1, ['short_grass', 'fern', 'dandelion', 'allium'], 0.14, on=('grass_block', 'moss_block'))
    return finish(k)


# the toy theatre


WAVES = ['..#.....#.....#.....#.....#.....#.....#..', '.###...###...###...###...###...###...###.', '#####.#####.#####.#####.#####.#####.#####', '#########################################', '#########################################']
SHIP = ['......m......', '.....wmw.....', '....wwmww....', '...wwwmwww...', '..wwwwmwwww..', '......m......', 'b.....m.....b', 'bbbbbbbbbbbbb', '.bbbbbbbbbbb.', '..bbbbbbbbb..']
CASTLE = ['g.g.g.....g.g.g', 'ggggg.....ggggg', '.ggg.......ggg.', '.gkg..ggg..gkg.', '.ggg.ggggg.ggg.', '.ggggggggggggg.', '.gkgggkkkgggkg.', '.gggggkkkggggg.', '.gkgggkkkgggkg.', '.gggggkkkggggg.']
TREE = ['....lll....', '..lllllgg..', '.llllgggggg', 'lllgggggggg', '.gggggggggg', '..gggggggg.', '.....bb....', '.....bb....', '.....bb....', '....bbbb...']
HILLS = ['..............ll.......................', '...........llllllll...........lllll....', '....lll..lllllllllllll....llllllllllll.', '.lllllllllllllllllllllllllllllllllllll.', 'lllllllgggggllllllllllgggggglllllllllll', 'lllgggggggggggglllllggggggggggggglllll', 'ggggggggggggggggggggggggggggggggggggggg']
SUN = ['.....y.....', '.y...y...y.', '..y.ooo.y..', '...ooooo...', '..ooooooo..', 'yyoookoooyy', '..ooooooo..', '...ooooo...', '..y.ooo.y..', '.y...y...y.', '.....y.....']
MOON = ['....www...', '..wwww....', '.wwww.....', '.www......', 'wwww......', 'wwww......', '.www......', '.wwww.....', '..wwww....', '....www...']
CLOUD = ['....www.......', '..wwwwwww.ww..', '.wwwwwwwwwwww.', 'wwwwwwwwwwwwww', '.wwwwwwwwwwww.']
KEY = {'#': 'blue_wool', 'w': 'white_concrete', 'm': 'brown_terracotta', 'b': 'brown_wool', 'g': 'green_wool', 'l': 'lime_wool', 'k': 'black_concrete', 'y': 'yellow_wool', 'o': 'orange_wool'}
STONEKEY = dict(KEY, g='light_gray_wool')


def fruit(k, x, y, z, r, colour, stalk='brown_terracotta', leaf='green_wool'):
    """A piece of fruit made of wool."""
    k.ball(x, y + r, z, r, colour)
    k.set(x, y + 2 * r + 1, z, stalk).set(x + 1, y + 2 * r + 1, z, leaf)
    return k


def prop_store(c):
    W, H, D = 77, 58, 73
    b = c.build('gardens_prop_store', (W, H, D), 'a toy theatre for a child as big as a church: a red curtain half open, a sea, a castle, hills and a sun standing one behind the other with room to walk '
                'between them, the props in the cellar under the boards and four benches with nobody on them')
    k = Potter(b)
    ground(k, seed=4.4)
    cx, st, zf = 38, 5, 44                       # middle, the height of the boards, the line of the curtain
    x0, x1, z0 = 8, 68, 8
    # foot and boards
    k.fill(x0, 0, z0, x1, 0, zf + 3, BRICK)
    for x in range(x0, x1 + 1):
        for z in range(z0, zf + 8):
            apron = zf + 3 + 4.4 * math.sqrt(max(0, 1 - ((x - cx) / 25) ** 2))
            if z <= zf or z <= apron and abs(x - cx) < 25:
                edge = x in (x0, x1) or z == z0 or z > zf and z > apron - 1
                k.fill(x, 1, z, x, st - 1, z, BRICK if edge else 'air')
                k.set(x, 0, z, BRICK if edge else {'packed_mud': 3, 'coarse_dirt': 1})
                k.set(x, st, z, {'spruce_planks': 6, 'oak_planks': 1} if x % 6 else 'dark_oak_planks')
    # the frame: gilt pillars, a red board across and two masks at the top
    high = 33
    for s in (-1, 1):
        px = cx + s * 27
        k.fill(px - 3, 1, zf - 1, px + 3, high, zf + 1, 'red_concrete')
        for w in (-3, 0, 3):
            k.fill(px + w, 1, zf + 2, px + w, high, zf + 2, GOLD if w else 'yellow_concrete')
        for y in (1, 2, st + 1, high - 1, high):
            k.fill(px - 4, y, zf + 1, px + 4, y, zf + 2, GOLD)
        for y in range(st + 5, high - 3, 6):
            k.fill(px - 2, y, zf + 2, px + 2, y + 2, zf + 2, 'yellow_concrete')
    k.fill(cx - 31, high + 1, zf - 1, cx + 31, high + 7, zf + 1, 'red_concrete')
    for x in range(cx - 31, cx + 32):
        k.set(x, high + 1, zf + 2, GOLD).set(x, high + 7, zf + 2, GOLD).set(x, high + 8, zf + 1, GOLD if x % 4 else 'air')
        arch = high + 8 + round(6 * math.sqrt(max(0, 1 - ((x - cx) / 18) ** 2)))
        if abs(x - cx) <= 18:
            k.fill(x, high + 8, zf, x, arch, zf, 'red_concrete').set(x, arch + 1, zf, GOLD).set(x, arch, zf + 1, GOLD)
    for s, smile in ((-1, 1), (1, -1)):
        mx, my = cx + s * 9, high + 4
        for x in range(-3, 4):
            for y in range(-3, 5):
                if (x / 3.4) ** 2 + ((y - 0.5) / 4.0) ** 2 <= 1:
                    k.set(mx + x, my + y, zf + 2, 'white_concrete')
        for x in (-1, 1):
            k.set(mx + x, my + 2, zf + 2, 'black_concrete')
        for x in (-1, 0, 1):
            k.set(mx + x, my - 1 + (abs(x) if smile > 0 else 0 if x else 1), zf + 2, 'black_concrete')
    # the curtain: folds of red, drawn aside to both hands, and a fringe over the opening
    for x in range(cx - 24, cx + 25):
        away = 24 - abs(x - cx)
        fold = round(1.0 * math.sin(x * 1.3))
        if away < 9:
            low = st + 1
            pinch = round(3 * math.exp(-((away - 8) ** 2) / 8))
            for y in range(low, high + 1):
                if away - (8 - abs(y - 14) * 0.32) <= 0 or y > 26:
                    k.set(x, y, zf - 1 + fold, RED if y != 14 else GOLD)
        drop = 4 + round(2.4 * abs(math.sin((x - cx) * 0.26)))
        k.fill(x, high - drop, zf - 1 + fold, x, high, zf - 1 + fold, RED).set(x, high - drop - 1, zf - 1 + fold, GOLD)
    # footlights
    for x in range(cx - 21, cx + 22, 6):
        z = zf + 3 + int(4.4 * math.sqrt(max(0, 1 - ((x - cx) / 25) ** 2)))
        k.set(x, st + 1, z - 1, 'lantern')

    # -- the scenery, five pieces deep. Each is painted on the side of the benches
    y = st + 1
    flat(k, cx - 20, y, 38, WAVES, KEY)
    flat(k, cx - 17, y + 3, 35, SHIP, KEY, brace=False)
    k.fill(cx - 11, y, 34, cx - 11, y + 4, 34, LATH)
    flat(k, cx + 6, y, 32, CASTLE, STONEKEY)
    flat(k, cx - 23, y, 29, TREE, KEY)
    flat(k, cx - 19, y, 24, HILLS, KEY)
    for x in range(cx - 25, cx + 26):
        for yy in range(y, 34):
            sky = 'light_blue_wool' if yy > 13 + 2 * math.sin(x * 0.2) else 'white_wool'
            k.set(x, yy, 16, sky).set(x, yy, 15, LATH if (x - cx) % 6 == 0 or (yy - y) % 6 == 0 else 'light_gray_wool')
    # what hangs from above: a sun, a moon and two clouds, on ropes with a bag of sand each
    grid = 41
    for (x, yy, z, rows, key) in ((cx + 7, 19, 21, SUN, KEY), (cx - 20, 24, 27, MOON, KEY), (cx - 14, 20, 34, CLOUD, KEY), (cx + 5, 26, 30, CLOUD, KEY)):
        flat(k, x, yy, z, rows, key, brace=False)
        w = max(len(q) for q in rows)
        for px in (x + 2, x + w - 3):
            tops = [q for q in range(yy, yy + len(rows) + 1) if not k.empty(px, q, z)]
            if tops:
                k.fill(px, max(tops) + 1, z, px, grid - 1, z, ROPE)
    # -- the house round it: posts and boards, a gridiron, a roof
    for x in (x0, x1):
        for z in range(z0, zf):
            for yy in range(1, high + 8):
                post = (z - z0) % 7 == 0 or yy in (st, 18, high)
                k.set(x, yy, z, 'stripped_spruce_log[axis=y]' if (z - z0) % 7 == 0 else 'dark_oak_planks' if post else BOARD)
    for x in range(x0, x1 + 1):
        for yy in range(1, high + 8):
            post = (x - x0) % 6 == 0
            k.set(x, yy, z0, 'stripped_spruce_log[axis=y]' if post else 'dark_oak_planks' if yy in (st, 18, high) else BOARD)
    for z in range(z0 + 3, zf - 1, 4):
        k.fill(x0, grid, z, x1, grid, z, 'stripped_spruce_log[axis=x]')
    for x in range(x0 + 4, x1, 8):
        k.fill(x, grid, z0, x, grid, zf - 1, 'stripped_spruce_log[axis=z]')
    k.gable(x0, z0, x1, zf - 1, high + 8, 'dark_oak_stairs', BOARD, axis='x', over=1, ridge='dark_oak_slab[type=bottom]')
    # fly floors along both sides, with the ropes tied off on their rails
    for s in (-1, 1):
        gx = x0 + 1 if s < 0 else x1 - 1
        for z in range(z0 + 1, zf - 2):
            for w in range(4):
                k.set(gx + (w if s < 0 else -w), 18, z, BOARD)
            rx = gx + (3 if s < 0 else -3)
            k.set(rx, 19, z, 'spruce_fence')
            if z % 4 == 2:
                k.fill(rx, 20, z, rx, grid - 1, z, ROPE)
                k.set(rx, 21, z, 'white_wool').set(rx, 22, z, 'white_wool') if z % 8 == 2 else None
        lx = gx + (1 if s < 0 else -1)
        k.fill(lx, st + 1, z0 + 1, lx, 18, z0 + 1, 'ladder[facing=south]').set(lx, 19, z0 + 1, 'air')
        k.set(gx, 19, zf - 5, 'lantern').set(gx, 19, z0 + 14, 'lantern')
    k.loot(x1 - 1, 19, z0 + 6, 'west')
    # a door at the back for those who carry things, with steps
    k.air(cx + 18, st + 1, z0, cx + 20, st + 4, z0).fill(cx + 17, st + 1, z0 - 1, cx + 17, st + 5, z0 - 1, 'dark_oak_planks').fill(cx + 21, st + 1, z0 - 1, cx + 21, st + 5, z0 - 1, 'dark_oak_planks').fill(cx + 17, st + 5, z0 - 1, cx + 21, st + 5, z0 - 1, 'dark_oak_planks')
    k.fill(cx + 18, 1, z0 - 1, cx + 20, st, z0 - 1, BRICK)
    for i in range(st):
        k.fill(cx + 18, 0, z0 - 2 - i, cx + 20, st - 1 - i, z0 - 2 - i, BRICK) if z0 - 2 - i >= 0 else None
        if z0 - 2 - i >= 0:
            for x in (cx + 18, cx + 19, cx + 20):
                k.set(x, st - i, z0 - 2 - i, 'stone_brick_stairs[facing=south]')
    # steps from the benches up to the boards on both sides of the apron
    for s in (-1, 1):
        for i in range(5):
            for w in range(3):
                x = cx + s * (15 + w)
                zz = zf + 12 - i
                k.fill(x, 0, zz, x, i, zz, 'spruce_planks').set(x, 1 + i, zz, 'spruce_stairs[facing=north]')
        for w in range(3):
            k.fill(cx + s * (15 + w), 1, zf + 4, cx + s * (15 + w), st, zf + 7, BOARD)

    # -- the cellar under the boards: the store. Shelves of wool fruit, sandbags, half a horse
    k.air(cx - 2, 1, zf + 4, cx + 2, 3, zf + 9)
    k.fill(cx - 3, 1, zf + 7, cx - 3, 4, zf + 7, GOLD).fill(cx + 3, 1, zf + 7, cx + 3, 4, zf + 7, GOLD).fill(cx - 3, 4, zf + 7, cx + 3, 4, zf + 7, GOLD)
    for x in range(x0 + 6, x1 - 4, 8):
        for z in range(z0 + 6, zf, 8):
            k.fill(x, 1, z, x, st - 1, z, 'stripped_spruce_log[axis=y]')
            if (x + z) % 16 == 4:
                k.set(x + 1, st - 1, z, 'lantern[hanging=true]')
            else:
                k.set(x + 1, 1, z, 'lantern')
    fruit(k, cx - 14, 1, 38, 1, 'red_wool'), fruit(k, cx - 10, 1, 38, 1, 'orange_wool'), fruit(k, cx - 14, 1, 33, 1, 'lime_wool'), fruit(k, cx - 10, 1, 33, 1, 'purple_wool')
    for x in range(cx + 6, cx + 20):
        k.set(x, 1, 36, 'spruce_slab[type=top]').set(x, 2, 36, ('red_wool', 'orange_wool', 'lime_concrete', 'purple_wool', 'yellow_wool')[(x * 2) % 5] if x % 2 else 'air')
        k.set(x, 1, 30, 'spruce_slab[type=top]').set(x, 2, 30, ('white_wool', 'decorated_pot[facing=south]', 'candle[candles=2,lit=false]')[x % 3])
    for x, z in ((cx - 20, 20), (cx - 19, 21), (cx - 20, 21), (cx - 18, 20)):
        k.set(x, 1, z, 'white_wool')
    k.fill(cx - 24, 1, 12, cx - 20, 3, 13, 'chiseled_bookshelf[facing=south]').fill(cx + 22, 1, 12, cx + 26, 3, 12, 'chiseled_bookshelf[facing=south]')
    # a trap in the boards with a ladder, right behind the waves
    k.air(cx + 1, st, 36, cx + 2, st, 36).fill(cx + 1, 1, 35, cx + 1, st, 35, 'spruce_planks').fill(cx + 1, 1, 36, cx + 1, st, 36, 'ladder[facing=south]')
    k.loot(cx - 22, 1, 18, 'south', kind='barrel')
    b.note(cx + 4, 1, 33, 'Props List', 'One apple, red. One apple, red, with a bite. One apple, red, with a bite and a worm, on a string. They are all the same apple and they are all on the shelf.',
           'One tree, in leaf. One tree, bare. One tree, in leaf, with the bare one behind it. The painters say it saves time.', 'Do not eat the fruit. It is wool. It does not stop anyone.', facing='south')
    # the benches, the aisle and two lamps
    k.path([(cx, 72), (cx, zf + 8)], 5, {'gravel': 3, 'dirt_path': 3})
    for z in (60, 63, 66, 69):
        for s in (-1, 1):
            k.bench(cx + (4 if s > 0 else -13), 1, z, 'south', 10, 'spruce_stairs')
    for x, z in ((cx - 22, 58), (cx + 22, 58), (cx - 18, 70), (cx + 18, 70)):
        k.lamp(x, 1, z, h=4)
    k.scatter(3, 54, 73, 71, 1, ['short_grass', 'fern', 'dandelion', 'allium'], 0.12, on=('grass_block', 'moss_block'))
    return finish(k)


# the keeper's loft


def fly_loft(c):
    W, H, D = 97, 78, 97
    b = c.build('gardens_fly_loft', (W, H, D), 'a stage without a house round it: a turning floor under a gridiron fifty high, half a ring of painted sky behind it, fly floors on both sides with every '
                'rope in the copy tied off on their rails and all the scenery of the world hanging ready in the air')
    k = Potter(b)
    ground(k, seed=5.6)
    cx = cz = 48
    # the floor: a disc in a disc, as they turn
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - cz)
            if r <= 34:
                ring = 'dark_oak_planks' if int(r) in (26, 14) else {'spruce_planks': 6, 'oak_planks': 1} if (x if int(r) < 14 else z) % 5 else 'spruce_planks'
                k.set(x, 0, z, 'cc:gardens_slate' if r > 33 else ring)
            elif abs(x - cx) <= 38 and 20 <= z <= 82 and r > 34:
                k.set(x, 0, z, BRICK if abs(x - cx) > 30 or z > 74 else 'cc:gardens_slate')
    # the sky: half a ring forty high, painted inside, with hills at its foot and trees in front of them. Behind it are battens
    for i in range(1440):
        a = math.pi + math.pi * i / 1440
        x, z = cx + 32.4 * math.cos(a), cz + 32.4 * math.sin(a)
        bx, bz = cx + 33.6 * math.cos(a), cz + 33.6 * math.sin(a)
        door = abs(x - cx) < 4.5 and z < cz
        along = i / 1440 * 102
        hill = 9 + 3.2 * math.sin(along * 0.17) + 2.0 * math.sin(along * 0.41 + 1)
        far = 14 + 3.0 * math.sin(along * 0.12 + 2) + 1.4 * math.sin(along * 0.5)
        for y in range(1, 41):
            if door and y < 9:
                continue
            cloud = math.sin(along * 0.33 + 1.3) * math.cos(y * 0.35) + 0.5 * math.sin(along * 0.71 + y * 0.2) > 0.95 and y > 20
            what = 'white_wool' if cloud else 'light_blue_wool' if y > 24 or y > far and (y + int(along)) % 9 else 'white_wool' if y > far else 'lime_wool' if y > hill else 'green_wool'
            if y <= hill and (int(along) * 7 + y * 3) % 19 == 0:
                what = ('pink_wool', 'yellow_wool', 'red_wool')[(int(along) + y) % 3]
            k.set(x, y, z, what)
            lath = i % 48 < 9 or y % 8 == 0
            k.soft(bx, y, bz, LATH if lath else 'light_gray_wool')
        if i % 90 == 45 and not door:
            for y in range(16):
                q = 34.6 + (15 - y) * 0.5
                k.set(cx + q * math.cos(a), y + 1, cz + q * math.sin(a), LATH)
            k.set(cx + 42.6 * math.cos(a), 1, cz + 42.6 * math.sin(a), 'iron_block')
    # the gate in the painted hills, the way the scenery is carried in, and a dock behind it
    k.fill(cx - 6, 1, cz - 45, cx + 6, 10, cz - 35, 'air')
    for z in range(cz - 45, cz - 33):
        for x in (cx - 7, cx + 7):
            k.fill(x, 1, z, x, 11, z, 'stripped_spruce_log[axis=y]' if (z - cz) % 4 == 0 else BOARD)
        k.fill(cx - 7, 11, z, cx + 7, 11, z, BOARD).fill(cx - 6, 0, z, cx + 6, 0, z, BOARD)
    k.fill(cx - 6, 1, cz - 46, cx + 6, 10, cz - 46, BOARD).fill(cx - 7, 1, cz - 46, cx - 7, 11, cz - 46, LATH).fill(cx + 7, 1, cz - 46, cx + 7, 11, cz - 46, LATH)
    k.air(cx - 7, 1, cz - 42, cx - 7, 4, cz - 40).set(cx - 6, 1, cz - 44, 'white_wool').set(cx - 5, 1, cz - 44, 'white_wool').set(cx - 6, 2, cz - 44, 'white_wool').set(cx + 6, 1, cz - 44, 'barrel[facing=up]').set(cx + 6, 2, cz - 44, 'lantern').set(cx - 6, 1, cz - 36, 'lantern')
    for x in (cx - 5, cx + 5):
        k.set(x, 9, cz - 33, 'lantern[hanging=true]').set(x, 10, cz - 33, 'stripped_spruce_log[axis=x]')

    # -- fly floors: two towers of posts on the west and the east with three decks, a stair in each and a rail to tie ropes to
    grid = 52
    for s in (-1, 1):
        xa, xb = (cx + s * 36, cx + s * 43)
        lo, hi = min(xa, xb), max(xa, xb)
        for x in (lo, hi):
            for z in range(cz - 14, cz + 23, 9):
                k.fill(x, 0, z, x, grid + 4, z, 'stripped_spruce_log[axis=y]')
                k.line((x, 2, z), (x, 14, min(cz + 22, z + 9)), LATH) if x == (hi if s > 0 else lo) and z < cz + 22 else None
        for n, y in enumerate((14, 27, 40)):
            for x in range(lo, hi + 1):
                for z in range(cz - 14, cz + 23):
                    k.set(x, y, z, BOARD)
            inner, outer = (lo, hi) if s > 0 else (hi, lo)
            for z in range(cz - 14, cz + 23):
                k.set(inner, y + 1, z, 'spruce_fence').set(outer, y + 1, z, 'spruce_fence')
                if z % 3 == 0 and z % 9:
                    top = y + 12 if y < 40 else grid
                    k.fill(inner, y + 2, z, inner, min(top, grid - 1), z, ROPE)
                    if z % 6 == 0:
                        k.set(inner, y + 3 + (z % 4), z, 'white_wool').set(inner, y + 4 + (z % 4), z, 'light_gray_wool')
            for x in range(lo, hi + 1):
                k.set(x, y + 1, cz - 14, 'spruce_fence').set(x, y + 1, cz + 22, 'spruce_fence')
            k.set(outer - s, y + 1, cz - 12, 'lantern').set(outer - s, y + 1, cz + 20, 'lantern').set(outer - s, y + 1, cz + 4, 'barrel[facing=up]')
        # stairs, one flight over the other but never boxed in
        for n, (ya, yb) in enumerate(((0, 14), (14, 27), (27, 40))):
            zs = cz - 11 if n % 2 == 0 else cz + 19
            d = 1 if n % 2 == 0 else -1
            for i in range(yb - ya):
                z = zs + d * i
                for x in (lo + 3, lo + 4):
                    k.air(x, ya + 2 + i, z, x, ya + 5 + i, z)
                    k.set(x, ya + 1 + i, z, 'spruce_stairs[facing=%s]' % ('south' if d > 0 else 'north'))
                    if i:
                        k.set(x, ya + i, z, 'spruce_stairs[facing=%s,half=top]' % ('north' if d > 0 else 'south'))
    # the gridiron, open between its beams, and a walk across it
    for x in range(cx - 43, cx + 44):
        for z in range(cz - 14, cz + 23, 4):
            k.set(x, grid, z, 'stripped_spruce_log[axis=x]')
    for x in range(cx - 42, cx + 43, 7):
        k.fill(x, grid, cz - 14, x, grid, cz + 22, 'stripped_spruce_log[axis=z]')
    for x in range(cx - 43, cx + 44):
        for z in (cz + 3, cz + 4, cz + 5):
            k.set(x, grid + 1, z, BOARD)
        k.set(x, grid + 2, cz + 2, 'spruce_fence').set(x, grid + 2, cz + 6, 'spruce_fence')
    for s in (-1, 1):
        x = cx + s * 40
        k.fill(x, 41, cz + 4, x, grid + 1, cz + 4, 'ladder[facing=%s]' % ('west' if s > 0 else 'east')).fill(x + s, 41, cz + 4, x + s, grid + 1, cz + 4, 'stripped_spruce_log[axis=y]').set(x, grid + 2, cz + 4, 'air')
    # trusses over it against the sky, so it reads as a house from far off
    for z in (cz - 14, cz + 4, cz + 22):
        for s in (-1, 1):
            k.line((cx + s * 43, grid + 4, z), (cx, grid + 20, z), 'stripped_dark_oak_wood[axis=y]')
            k.line((cx + s * 43, grid + 5, z), (cx, grid + 21, z), 'stripped_dark_oak_wood[axis=y]')
            for i in (12, 24, 36):
                yy = grid + 4 + 16 * (43 - i) / 43
                k.fill(cx + s * i, grid + 1, z, cx + s * i, yy, z, LATH)
        k.fill(cx - 43, grid + 4, z, cx + 43, grid + 4, z, 'stripped_dark_oak_wood[axis=x]')
        k.fill(cx, grid + 5, z, cx, grid + 20, z, LATH)
    for z in range(cz - 14, cz + 23):
        k.set(cx, grid + 21, z, 'dark_oak_planks').set(cx, grid + 22, z, 'dark_oak_slab[type=bottom]')
        for s in (-1, 1):
            k.set(cx + s * 21, grid + 13, z, 'stripped_dark_oak_wood[axis=z]')
            k.set(cx + s * 43, grid + 5, z, 'stripped_dark_oak_wood[axis=z]')
    # everything that can come down: hills, a castle, trees, a sea, a sun, a moon and clouds, each on its two ropes
    for (x, y, z, rows, key, scale) in ((cx - 26, 30, cz - 10, TREE, KEY, 2), (cx + 4, 33, cz - 10, CASTLE, STONEKEY, 1), (cx - 12, 24, cz - 2, MOON, KEY, 2), (cx + 12, 26, cz + 2, SUN, KEY, 1), (cx - 20, 38, cz + 6, WAVES, KEY, 1),
                                        (cx - 28, 26, cz + 10, CLOUD, KEY, 1), (cx + 14, 36, cz + 10, CLOUD, KEY, 1), (cx - 16, 30, cz + 14, SHIP, KEY, 1), (cx + 2, 28, cz + 18, HILLS[:4], KEY, 1)):
        flat(k, x, y, z, rows, key, brace=False, scale=scale)
        w = max(len(q) for q in rows) * scale
        for px in (x + max(2, w // 5), x + w - 1 - max(2, w // 5)):
            tops = [q for q in range(y, y + len(rows) * scale + 1) if not k.empty(px, q, z)]
            if tops:
                k.fill(px, max(tops) + 1, z, px, grid - 1, z, ROPE)
    # sandbags that hang alone, low enough to look at and too high to touch
    r = random.Random(9)
    for i in range(16):
        x, z = cx + r.randrange(-28, 29), cz - 14 + 4 * r.randrange(0, 10)
        n = r.randrange(16, 30)
        if all(k.b.empty(x, y, z) for y in range(grid - n - 2, grid)):
            k.fill(x, grid - n, z, x, grid - 1, z, ROPE).fill(x, grid - n - 2, z, x, grid - n - 1, z, 'white_wool')

    # -- the front: two gilt pillars and a board with nothing behind them, a curtain drawn right back and steps down to the grass
    zf = cz + 30
    for s in (-1, 1):
        px = cx + s * 33
        k.fill(px - 4, 1, zf - 1, px + 4, 44, zf + 1, 'red_concrete')
        for w in (-4, 0, 4):
            k.fill(px + w, 1, zf + 2, px + w, 44, zf + 2, GOLD if w else 'yellow_concrete')
        for y in (1, 2, 22, 43, 44):
            k.fill(px - 5, y, zf + 1, px + 5, y, zf + 2, GOLD)
        for x in range(px - 4, px + 5):
            for y in range(1, 45):
                k.set(x, y, zf - 2, LATH if (x - px) % 4 == 0 or y % 7 == 0 else 'white_wool')
        for i in range(8):
            x = cx + s * (28 - i)
            fold = round(1.1 * math.sin(i * 1.7))
            for y in range(1, 41):
                if i <= 7 - (3 if 10 < y < 17 else 0):
                    k.set(x, y, zf - 1 + fold, RED if y != 13 else GOLD)
    k.fill(cx - 37, 45, zf - 1, cx + 37, 51, zf + 1, 'red_concrete')
    for x in range(cx - 37, cx + 38):
        k.set(x, 45, zf + 2, GOLD).set(x, 51, zf + 2, GOLD)
        drop = 3 + round(2.2 * abs(math.sin((x - cx) * 0.21)))
        if abs(x - cx) < 29:
            k.fill(x, 44 - drop, zf, x, 44, zf, RED).set(x, 43 - drop, zf, GOLD)
    for i in range(3):
        k.fill(cx - 24 + i, 0, zf + 2 + i, cx + 24 - i, 0, zf + 2 + i, BRICK)
    for x in range(cx - 24, cx + 25, 8):
        k.set(x, 1, zf + 1, 'lantern')
    for n in range(12):
        a = math.tau * (n + 0.5) / 12
        x, z = cx + 28.5 * math.cos(a), cz + 28.5 * math.sin(a)
        k.soft(x, 1, z, 'lantern') if z < zf - 4 else None
    k.loot(cx + 41, 41, cz - 10, 'west'), k.loot(cx - 6, 1, cz - 40, 'east', kind='barrel')
    b.note(cx - 26, 1, zf + 3, 'The Flyman', 'He is the last man on the fly floor. He was told to hold the line till the call and nobody has called.',
           'Every rope in the house runs through his hands. When he lets one go the scenery comes down. Mind your head.', 'When he is tangled in his own lines you have a few seconds. Make them count.', facing='south')
    k.lair((cx, 1, cz), (cx, 1, cz - 40))
    return finish(k)


def draw(c):
    potting_shed(c)
    pump_house(c)
    prop_store(c)
    fly_loft(c)
