"""The isles of The Maiden Voyage (B12). The brochure promised every comfort and showed each one large, so on the sandbars stand the comforts as the brochure drew them: a
gramophone with a dance floor for a record, a hurricane lantern as high as a tower with somebody's log book in its tank, a cigar box with the smoking room in it and the
purser's safe with every key on the ship on one ring over the door. copy_b12.py calls draw(c)."""

import math

from joinery import LETTERS, curve, field, letters, ragged, winding
from places_forms import gear
from places_kilnworld import Potter, finish
from places_stoppedstorm import limb

SHOAL, TEAK, BALLAST = 'cc:voyage_shoal', 'cc:voyage_teak', 'cc:voyage_ballast'
LAND = {SHOAL: 6, 'sand': 2, 'grass_block': 1}
BRASS = {'waxed_copper_block': 5, 'waxed_cut_copper': 1}
WOOD = {'dark_oak_planks': 6, 'stripped_dark_oak_wood[axis=y]': 1}
CEDAR = {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 2}
NAVY, RED, WHITE, BLACK, GOLD = 'blue_concrete', 'red_concrete', 'white_concrete', 'black_concrete', 'gold_block'
DARK = {'polished_deepslate': 5, 'deepslate_tiles': 1}


def isle(k, seed=0.4, depth=6):
    return field(k, lambda x, z: None if ragged(k, x, z, depth, seed) < 0 else (0, LAND if ragged(k, x, z, depth, seed) > 2 else SHOAL))


def palm(k, x, z, h, lean=(1, 0)):
    """A palm that leans the way the wind in the brochure blows."""
    pts = [(x, 0, z), (x + lean[0] * h * 0.12, h * 0.5, z + lean[1] * h * 0.12), (x + lean[0] * h * 0.32, h, z + lean[1] * h * 0.32)]
    limb(k, pts, 0.75, 0.6, 'stripped_jungle_wood[axis=y]')
    tx, ty, tz = pts[-1]
    for i in range(8):
        a = i * math.pi / 4 + 0.3
        for t in range(1, 7):
            y = ty + 1 + 1.2 * math.sin(t / 6 * math.pi) - (t / 6) ** 2 * 3.2
            k.set(tx + t * math.cos(a), y, tz + t * math.sin(a), 'jungle_leaves[persistent=true]')
            if t < 5:
                k.soft(tx + t * math.cos(a) + 0.7 * math.sin(a), y, tz + t * math.sin(a) - 0.7 * math.cos(a), 'jungle_leaves[persistent=true]')
    k.set(tx, ty + 1, tz, 'jungle_leaves[persistent=true]').set(tx + 1, ty - 1, tz, 'brown_terracotta').set(tx - 1, ty - 1, tz + 1, 'brown_terracotta')
    return k


def torus(k, c, r, thick, block, axis='z', a0=0, a1=360):
    """A ring of round metal in the plane that faces an axis."""
    n = int(r * abs(a1 - a0) / 24) + 8
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        u, v = r * math.cos(a), r * math.sin(a)
        p = (c[0] + u, c[1] + v, c[2]) if axis == 'z' else (c[0], c[1] + v, c[2] + u) if axis == 'x' else (c[0] + u, c[1], c[2] + v)
        k.ball(*p, thick, block)
    return k


# the gramophone


def bandstand(c):
    W, H, D = 83, 66, 79
    b = c.build('voyage_bandstand', (W, H, D), 'a gramophone on a sandbar: the record is a dance floor with the band\'s chairs round the label, the horn over it is wide enough for a ballroom and in '
                'the case under it are the wheels, a spring and the rest of the records')
    k = Potter(b)
    isle(k, 1.4)
    x0, x1, z0, z1, top = 16, 58, 26, 68, 15
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    # the case: a plinth, panels between pilasters, a moulding
    k.fill(x0 - 1, 0, z0 - 1, x1 + 1, 1, z1 + 1, WOOD).fill(x0, 2, z0, x1, top, z1, WOOD).air(x0 + 2, 2, z0 + 2, x1 - 2, top - 2, z1 - 2)
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            pil = (x - x0) % 14 < 3
            for y in range(2, top):
                panel = 3 < (x - x0) % 14 < 13 and 4 <= y <= 12
                k.set(x, y, z, 'stripped_dark_oak_wood[axis=y]' if pil else 'spruce_planks' if panel else 'dark_oak_planks')
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            pil = (z - z0) % 14 < 3
            for y in range(2, top):
                panel = 3 < (z - z0) % 14 < 13 and 4 <= y <= 12
                k.set(x, y, z, 'stripped_dark_oak_wood[axis=y]' if pil else 'spruce_planks' if panel else 'dark_oak_planks')
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                k.set(x, top, z, 'dark_oak_slab[type=top]').set(x, 2, z, 'dark_oak_slab[type=bottom]')
    # the front has a grille with a sun in it, and the doors under that
    for x in range(cx - 6, cx + 7):
        for y in range(3, 14):
            r = math.hypot(x - cx, y - 3)
            if r <= 10.4 and abs(x - cx) <= 6:
                ray = int((math.degrees(math.atan2(y - 3, x - cx)) + 7) // 15) % 2
                k.set(x, y, z1, GOLD if r > 9.4 or r < 3 else 'waxed_cut_copper' if ray else 'black_concrete')
    k.air(cx - 2, 2, z1 - 1, cx + 2, 6, z1 + 1).fill(cx - 3, 2, z1, cx - 3, 7, z1, GOLD).fill(cx + 3, 2, z1, cx + 3, 7, z1, GOLD).fill(cx - 3, 7, z1, cx + 3, 7, z1, GOLD)
    k.fill(cx - 2, 1, z1, cx + 2, 1, z1 + 1, WOOD)
    for x in range(cx - 2, cx + 3):
        k.set(x, 1, z1 + 2, 'dark_oak_stairs[facing=north]')
    # the record: grooves and a label with its name on it
    r0 = 18
    for x in range(cx - r0 - 2, cx + r0 + 3):
        for z in range(cz - r0 - 2, cz + r0 + 3):
            r = math.hypot(x - cx, z - cz)
            if r <= r0 + 1.4:
                k.set(x, top, z, 'polished_blackstone')
            if r <= r0:
                k.set(x, top + 1, z, GOLD if r < 1 else RED if r < 6.4 else 'yellow_concrete' if r < 7.2 else 'black_concrete' if int(r) % 3 or 14 < r < 15.2 else 'gray_concrete')
    k.set(cx, top + 2, cz, GOLD).set(cx, top + 3, cz, GOLD)
    for i in range(0, 360, 36):
        a = math.radians(i)
        x, z = cx + 9.4 * math.cos(a), cz + 9.4 * math.sin(a)
        way = 'south' if math.sin(a) > 0.7 else 'north' if math.sin(a) < -0.7 else 'east' if math.cos(a) > 0 else 'west'
        if i != 288:
            k.chair(round(x), top + 2, round(z), way, 'dark_oak_stairs')
            k.set(cx + 7.4 * math.cos(a), top + 2, cz + 7.4 * math.sin(a), 'note_block' if i % 72 else 'jukebox')
    for a in range(20, 380, 45):
        k.set(cx + 16.6 * math.cos(math.radians(a)), top + 2, cz + 16.6 * math.sin(math.radians(a)), 'lantern')
    k.fill(cx + 1, top + 1, cz + 7, cx + 1, top + 1, cz + 7, 'black_concrete')
    # a rail round the deck
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x in (x0, x1) or z in (z0, z1)) and not (x < x0 + 1 and 52 <= z <= 55):
                k.set(x, top + 1, z, 'dark_oak_fence' if (x + z) % 7 else 'dark_oak_planks')
                if (x + z) % 14 == 0:
                    k.set(x, top + 2, z, 'lantern')
    # stairs up its west side
    for i in range(15):
        for x in (x0 - 3, x0 - 2):
            z = 38 + i
            k.fill(x, 0, z, x, i, z, WOOD).set(x, 1 + i, z, 'dark_oak_stairs[facing=south]').air(x, 2 + i, z, x, 5 + i, z)
        k.fill(x0 - 4, 0, 38 + i, x0 - 4, 1 + i, 38 + i, WOOD).set(x0 - 4, 2 + i, 38 + i, 'dark_oak_fence')
    for z in range(53, 56):
        k.fill(x0 - 3, 0, z, x0 - 1, top, z, WOOD).set(x0 - 4, top, z, WOOD).set(x0 - 4, top + 1, z, 'dark_oak_fence')
    k.fill(x0 - 4, 0, 56, x0 - 1, top, 56, WOOD)
    for x in range(x0 - 4, x0):
        k.set(x, top + 1, 56, 'dark_oak_fence')
    k.air(x0, top + 1, 53, x0, top + 2, 55)

    # the arm, from its post at the back corner to the needle on the record
    px, pz = x1 - 5, z0 + 5
    k.disc(px, top + 1, pz, 4.4, GOLD).disc(px, top + 2, pz, 3.6, BRASS).fill(px - 1, top + 3, pz - 1, px + 1, top + 6, pz + 1, BRASS)
    limb(k, [(px, top + 7, pz), (px - 5, top + 9, pz + 5), (px - 12, top + 8, pz + 12)], 1.7, 1.3, BRASS)
    k.disc(px - 13, top + 5, pz + 13, 2.6, 'iron_block').disc(px - 13, top + 6, pz + 13, 3.0, GOLD).disc(px - 13, top + 7, pz + 13, 2.4, 'iron_block')
    k.fill(px - 14, top + 2, pz + 14, px - 14, top + 4, pz + 14, 'iron_block')
    # the horn: a neck that goes up behind and a flower that opens to the south over the record
    path = [(px, top + 7, pz), (px + 1, 28, pz - 4), (px - 2, 36, pz - 9), (px - 8, 42, pz - 9), (px - 13, 45, pz - 3), (cx + 1, 46, pz + 8), (cx - 1, 46.5, pz + 17)]
    path = [(float(x), float(y), float(z)) for x, y, z in path]
    limb(k, path[:4], 1.6, 3.0, BRASS)
    a, e = path[3], path[-1]
    ctrl = path[4]
    m = 90
    for i in range(m + 1):
        t = i / m
        p = [(1 - t) ** 2 * a[j] + 2 * t * (1 - t) * ctrl[j] + t * t * e[j] for j in range(3)]
        d = [2 * (1 - t) * (ctrl[j] - a[j]) + 2 * t * (e[j] - ctrl[j]) for j in range(3)]
        n = math.sqrt(sum(v * v for v in d))
        d = [v / n for v in d]
        wide = 3.0 + 2.4 * t + 12.6 * t ** 3.6
        s = (d[2], 0.0, -d[0])
        q = math.hypot(s[0], s[2]) or 1
        s = (s[0] / q, 0.0, s[2] / q)
        up = (s[1] * d[2] - s[2] * d[1], s[2] * d[0] - s[0] * d[2], s[0] * d[1] - s[1] * d[0])
        for deg in range(0, 360, 2):
            g = math.radians(deg)
            petal = abs(math.sin(g * 4.5))
            w = wide * (1 + (0.10 * petal if t > 0.7 else 0) * (t - 0.7) / 0.3)
            for skin in (0.0, 0.8):
                x, y, z = (p[j] + (w - skin) * (math.cos(g) * s[j] + math.sin(g) * up[j]) for j in range(3))
                rib = petal < 0.16
                k.set(x, y, z, GOLD if t > 0.985 or rib and t > 0.25 else 'waxed_copper_block' if skin == 0 else 'waxed_cut_copper')
    # the crank on the east side, waiting for a hand
    limb(k, [(x1 + 1, 8, 44), (x1 + 8, 8, 44)], 1.1, 1.1, 'iron_block'), limb(k, [(x1 + 8, 8, 44), (x1 + 8, 16, 50)], 1.0, 1.0, 'iron_block'), limb(k, [(x1 + 8, 16, 50), (x1 + 14, 16, 50)], 1.6, 1.6, 'dark_oak_planks')

    # -- in the case: the wheels on the east, the records on the west, a bunk for whoever changes them
    k.fill(x0 + 2, 1, z0 + 2, x1 - 2, 1, z1 - 2, TEAK)
    for x in range(x0 + 7, x1 - 4, 8):
        k.fill(x, top - 2, z0 + 2, x, top - 2, z1 - 2, 'stripped_dark_oak_log[axis=z]')
        for z in (z0 + 9, z1 - 9):
            k.set(x, top - 3, z, 'lantern[hanging=true]')
    k.drum(x1 - 9, 2, 6, 42, 5.0, BRASS, inside='iron_block').disc(x1 - 9, 7, 42, 5.2, GOLD, inner=4).disc(x1 - 9, 7, 42, 4, 'iron_block')
    gear(k, x1 - 16, 7, 34, 5, 'y', BRASS, 'waxed_cut_copper', hub=GOLD)
    gear(k, x1 - 9, 8, 32, 3, 'y', BRASS, 'waxed_cut_copper', hub='iron_block')
    for x, z in ((x1 - 16, 34), (x1 - 9, 32)):
        k.fill(x, 2, z, x, 9, z, 'iron_block')
    k.fill(cx, 2, cz, cx, top, cz, 'iron_block').disc(cx, 2, cz, 2.4, BRASS)
    for i, z in enumerate(range(z0 + 5, z0 + 24, 3)):
        # records in their rack, standing on edge
        k.fill(x0 + 3, 2, z, x0 + 13, 2, z, 'spruce_planks')
        for x in range(x0 + 3, x0 + 14):
            for y in range(3, 13):
                q = math.hypot(x - x0 - 8, y - 7.6)
                if q <= 4.9:
                    k.set(x, y, z, ('red_concrete', 'blue_concrete', 'yellow_concrete', 'green_concrete')[i % 4] if q < 1.7 else 'black_concrete' if int(q) % 2 else 'gray_concrete')
    k.bed(x0 + 5, 2, z1 - 5, 'south', 'red').set(x0 + 4, 2, z1 - 3, 'barrel[facing=up]').set(x0 + 4, 3, z1 - 3, 'lantern').fill(x0 + 9, 2, z1 - 3, x0 + 12, 4, z1 - 3, 'bookshelf').set(x0 + 14, 2, z1 - 6, 'dark_oak_slab[type=top]').set(x0 + 14, 3, z1 - 6, 'candle[candles=3,lit=true]').chair(x0 + 14, 2, z1 - 5, 'south')
    k.fill(x1 - 6, 2, z1 - 4, x1 - 3, 2, z1 - 3, 'barrel[facing=up]').set(x1 - 4, 3, z1 - 3, 'lantern').set(x1 - 5, 2, z1 - 8, 'anvil[facing=north]').set(x1 - 4, 2, z1 - 10, 'smithing_table')
    k.loot(x0 + 15, 2, z0 + 3, 'south', kind='barrel'), k.loot(x1 - 3, top + 1, z1 - 3, 'west')
    b.note(cx + 7, top + 2, cz - 13, 'The Programme', 'Seven to eight. Selections from the season. Eight to nine. Selections from the season, again.',
           'The band has not stopped. It has only got quieter. If you listen at the rail you will find it is still on the same bar. The needle has not moved since we came aboard.', facing='south')
    palm(k, 8, 14, 15, (1, 0.3)), palm(k, 72, 66, 14, (-1, 0.2)), palm(k, 70, 14, 17, (-0.4, 1)), palm(k, 24, 12, 12, (0.2, -0.6))
    k.path([(cx, 78), (cx, 71)], 5, TEAK)
    for x, z in ((cx - 6, 75), (cx + 6, 75)):
        k.lamp(x, 1, z, h=4, post='dark_oak_fence')
    return finish(k)


# the lantern


def harbour_light(c):
    W, H, D = 59, 92, 59
    b = c.build('voyage_harbour_light', (W, H, D), 'a hurricane lantern ninety high set down on the last rock before the open sea: the keeper lives in the tank, a stair goes up through the burner and '
                'round the flame inside the glass, and the handle stands over it as if somebody had just let go')
    k = Potter(b)
    isle(k, 2.7)
    cx = cz = 29
    for x, z, r in ((12, 18, 3.4), (47, 44, 3.0), (44, 12, 2.6), (10, 42, 2.8), (52, 28, 2.2)):
        k.rock(x, 1, z, r, {BALLAST: 4, 'stone': 2, 'andesite': 1})
    paint = {'blue_terracotta': 7, 'cyan_terracotta': 1}
    # the tank
    prof = [(1, 17.0), (2, 17.6), (4, 17.0), (12, 16.6), (15, 14.8), (17, 11.0), (18, 9.0)]

    def wide(y, prof=prof):
        for (a, ra), (q, rq) in zip(prof, prof[1:]):
            if y <= q:
                return ra + (rq - ra) * (y - a) / (q - a)
        return prof[-1][1]
    for y in range(1, 19):
        r = wide(y)
        for x in range(cx - 19, cx + 20):
            for z in range(cz - 19, cz + 20):
                d = math.hypot(x - cx, z - cz)
                if d <= r:
                    k.set(x, y, z, ('iron_block' if y in (2, 13) else paint) if d > r - 1.7 or y == 1 else 'air')
    for y in (8, 14):
        for x in range(cx - 16, cx + 17):
            for z in range(cz - 16, cz + 17):
                if math.hypot(x - cx, z - cz) <= wide(y) - 1.7:
                    k.set(x, y, z, {'dark_oak_planks': 2, TEAK: 3} if y == 8 else BRASS)
    k.disc(cx, 1, cz, 15.2, TEAK)
    # the filler cap, a gauge in a round glass and the door between them
    k.disc(cx + 11, 15, cz - 4, 2.6, BRASS).disc(cx + 11, 16, cz - 4, 2.2, GOLD).disc(cx + 11, 17, cz - 4, 1.4, BRASS)
    k.air(cx - 1, 2, cz + 14, cx + 1, 4, cz + 18).fill(cx - 2, 2, cz + 16, cx - 2, 5, cz + 16, GOLD).fill(cx + 2, 2, cz + 16, cx + 2, 5, cz + 16, GOLD).fill(cx - 2, 5, cz + 16, cx + 2, 5, cz + 16, GOLD)
    k.fill(cx - 1, 0, cz + 17, cx + 1, 0, 58, TEAK).fill(cx - 1, 1, cz + 17, cx + 1, 1, cz + 17, 'dark_oak_stairs[facing=north]')
    for a in (30, 60, 120, 150, 210, 330):
        x, z = cx + 16.4 * math.cos(math.radians(a)), cz + 16.4 * math.sin(math.radians(a))
        for y in (4, 5, 10, 11):
            for d in (-0.05, 0.05):
                for q in (15.4, 16.4, 17.0):
                    k.set(cx + q * math.cos(math.radians(a) + d), y, cz + q * math.sin(math.radians(a) + d), 'glass' if q == 16.4 else 'air')
    # the burner: a brass crown full of holes, with the little wheel that turns the wick
    for y in range(18, 25):
        r = 8.6 - (y - 18) * 0.25
        for x in range(cx - 10, cx + 11):
            for z in range(cz - 10, cz + 11):
                d = math.hypot(x - cx, z - cz)
                if d <= r:
                    a = math.degrees(math.atan2(z - cz, x - cx)) % 360
                    k.set(x, y, z, ('air' if y in (20, 22) and a % 24 < 8 and d > r - 1.4 else GOLD if y in (18, 24) else BRASS) if d > r - 1.4 else 'air')
    limb(k, [(cx + 8, 21, cz + 3), (cx + 16, 21, cz + 6)], 0.6, 0.6, 'iron_block')
    k.wheel(round(cx + 16), 21, round(cz + 6), 3, 'x', GOLD, BRASS, hub='iron_block', thick=1)
    # the glass: round in the middle, narrow at both ends
    glass = [(25, 8.0), (28, 10.8), (33, 13.2), (38, 13.8), (43, 12.8), (48, 9.8), (53, 7.4), (56, 7.0)]
    for y in range(25, 57):
        r = wide(y, glass)
        for x in range(cx - 15, cx + 16):
            for z in range(cz - 15, cz + 16):
                d = math.hypot(x - cx, z - cz)
                if d <= r:
                    k.set(x, y, z, 'glass' if d > r - 1.15 else 'air')
    # the walk round the flame, and the flame
    for x in range(cx - 14, cx + 15):
        for z in range(cz - 14, cz + 15):
            d = math.hypot(x - cx, z - cz)
            if d <= 7.0:
                k.set(x, 24, z, BRASS if d > 3.6 else 'black_concrete')
            for y, inner in ((33, 8.8), (43, 7.0)):
                if inner < d <= wide(y, glass) - 1.1:
                    k.set(x, y, z, 'waxed_copper_grate')
                    if d < inner + 1.1:
                        k.set(x, y + 1, z, 'iron_bars')
    for y in range(25, 50):
        t = (y - 25) / 25
        r = 4.8 * math.sin(min(1, t * 1.7 + 0.18) * math.pi / 2) * (1 - t) ** 0.62 + 0.4
        ox, oz = cx + 0.9 * math.sin(t * 5), cz + 0.7 * math.cos(t * 4)
        for x in range(cx - 7, cx + 8):
            for z in range(cz - 7, cz + 8):
                d = math.hypot(x - ox, z - oz)
                if d <= r:
                    k.set(x, y, z, 'shroomlight' if d < r * 0.45 and t < 0.7 else 'ochre_froglight[axis=y]' if d < r * 0.72 else 'orange_stained_glass' if t < 0.75 else 'yellow_stained_glass')
    # the wire that keeps the glass from the world
    for a in range(0, 360, 45):
        prev = None
        for y in range(24, 58, 1):
            r = wide(max(25, min(56, y)), glass) + 1.6
            p = (cx + r * math.cos(math.radians(a + 22.5)), y, cz + r * math.sin(math.radians(a + 22.5)))
            if prev:
                k.line(prev, p, 'iron_block')
            prev = p
    for y in (31, 38, 46):
        torus(k, (cx, y, cz), wide(y, glass) + 1.7, 0, 'iron_block', axis='y')
    # the chimney with its vents, and the two tubes that bring the air down again
    cap = [(57, 8.6), (59, 9.4), (61, 9.0), (66, 6.8), (70, 6.0), (72, 7.4), (74, 7.0), (76, 4.0), (77, 1.4)]
    for y in range(57, 78):
        r = wide(y, cap)
        for x in range(cx - 11, cx + 12):
            for z in range(cz - 11, cz + 12):
                d = math.hypot(x - cx, z - cz)
                if d <= r:
                    a = math.degrees(math.atan2(z - cz, x - cx)) % 360
                    vent = y in (68, 69, 70) and a % 30 < 14
                    k.set(x, y, z, ('iron_bars' if vent else 'iron_block' if y in (57, 59, 72) else paint) if d > r - 1.6 or y > 75 else 'air')
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            if math.hypot(x - cx, z - cz) <= 7.0:
                k.set(x, 59, z, {'dark_oak_planks': 2, TEAK: 2})
    for s in (-1, 1):
        limb(k, [(cx + s * 15, 13, cz), (cx + s * 20, 18, cz), (cx + s * 20, 58, cz), (cx + s * 15, 65, cz), (cx + s * 6, 66, cz)], 1.9, 1.9, paint)
        k.ball(cx + s * 20, 60, cz, 2.6, 'iron_block')
    # the handle, straight up
    torus(k, (cx, 62, cz), 24, 0.7, 'iron_block', a0=12, a1=168)
    limb(k, [(cx - 7, 86, cz), (cx + 7, 86, cz)], 1.6, 1.6, 'dark_oak_planks')
    for s in (-1, 1):
        k.line((cx + s * 21, 60, cz), (cx + s * 24, 66, cz), 'iron_block')

    # -- the way up: round the wall of the tank, through the burner, up a ladder in the glass and on into the chimney
    winding(k, cx, cz, 10.2, 12.6, 2, 8, 'dark_oak_slab', per=14, turn=0.62, clear=3)
    winding(k, cx, cz, 6.4, 8.4, 9, 14, 'dark_oak_slab', per=14, turn=0.12, clear=4)
    k.fill(cx, 15, cz + 6, cx, 24, cz + 6, 'ladder[facing=north]').fill(cx, 15, cz + 7, cx, 24, cz + 7, BRASS).set(cx, 25, cz + 6, 'air')
    # a ladder on the wire inside the glass, from walk to walk
    for ya, yb, a in ((25, 33, 200), (34, 43, 20), (44, 59, 250)):
        rr = min(wide(y, glass) for y in range(max(25, ya), min(56, yb) + 1)) - 2.4
        if ya == 25:
            rr = 6.0
        x, z = round(cx + rr * math.cos(math.radians(a))), round(cz + rr * math.sin(math.radians(a)))
        for y in range(ya, yb + 1):
            k.set(x, y, z, 'ladder[facing=south]').set(x, y, z - 1, 'iron_block')
        k.air(x, yb + 1, z, x, yb + 2, z)
        for y in (33, 43):
            if ya < y <= yb or ya == y + 1:
                for i in range(-2, 3):
                    for j in range(-1, 4):
                        if k.b.empty(x + i, y, z + j) and math.hypot(x + i - cx, z + j - cz) < wide(y, glass) - 1.1:
                            k.set(x + i, y, z + j, 'waxed_copper_grate')
                # a gap in the bars where the ladder comes up
                for i in range(-5, 6):
                    for j in range(-5, 6):
                        if k.get(x + i, y + 1, z + j) == 'iron_bars' and math.hypot(i, j) < 4.6:
                            k.set(x + i, y + 1, z + j, 'air')
    # -- what is in it. Below, stores and oil; above, the keeper's room with his log; in the chimney a chair and the view
    for x, z in ((cx - 8, cz - 8), (cx - 6, cz - 10), (cx + 8, cz - 8), (cx + 10, cz - 6)):
        k.set(x, 2, z, 'barrel[facing=up]')
    k.set(cx - 8, 3, cz - 8, 'lantern').set(cx + 8, 3, cz - 8, 'lantern').set(cx - 9, 2, cz + 7, 'lantern').set(cx + 6, 2, cz + 9, 'lantern')
    k.drum(cx, 2, 5, cz, 4.2, 'glass', inside='orange_stained_glass').disc(cx, 6, cz, 4.4, GOLD, inner=3.4)
    k.bed(cx - 9, 9, cz - 6, 'north', 'blue').set(cx - 7, 9, cz - 8, 'barrel[facing=up]').set(cx - 7, 10, cz - 8, 'lantern').fill(cx + 9, 9, cz - 8, cx + 11, 11, cz - 8, 'bookshelf').set(cx + 11, 9, cz - 3, 'cartography_table').stove(cx - 11, 9, cz + 2, 'east')
    k.fill(cx - 2, 9, cz + 11, cx + 1, 9, cz + 11, 'dark_oak_slab[type=top]').set(cx - 1, 10, cz + 11, 'candle[candles=2,lit=true]').chair(cx, 9, cz + 10, 'north').set(cx + 7, 9, cz + 9, 'lantern').set(cx - 10, 9, cz + 7, 'lantern')
    b.note(cx + 3, 9, cz + 9, 'The Log', 'Lit at dusk. The lamp is lit. Visibility good. The ship in view is the same ship.',
           'Entered by the keeper: it is a very good light and it has never been needed.', facing='north')
    k.chair(cx + 2, 60, cz + 3, 'south').set(cx - 3, 60, cz + 3, 'lantern').set(cx + 4, 60, cz - 2, 'barrel[facing=up]')
    k.loot(cx - 4, 60, cz - 2, 'east'), k.loot(cx + 7, 2, cz + 8, 'north', kind='barrel')
    for y in (60, 61):
        for a in range(0, 360, 40):
            for q in (7.6, 8.6, 9.4):
                k.set(cx + q * math.cos(math.radians(a)), y + 1, cz + q * math.sin(math.radians(a)), 'glass' if q == 8.6 else 'air')
    for x, z in ((cx - 4, 54), (cx + 4, 54)):
        k.lamp(x, 1, z, h=3, post='dark_oak_fence')
    return finish(k)


# the cigar box


def liner(u, v):
    """The ship inside the lid, sixty wide and thirty high: a night sky, the moon, a white liner with four funnels on a painted sea."""
    if v < 5:
        return 'light_blue_terracotta' if (u + v * 3) % 11 < 4 and v in (1, 3) else 'cyan_terracotta'
    if v < 10 and 7 + (9 - v) * 0.9 <= u <= 53 - (9 - v) * 1.3:
        return 'red_concrete' if v == 5 else 'yellow_concrete' if v == 8 and u % 3 == 0 else 'black_concrete'
    if v < 14 and 12 + (v - 10) <= u <= 48 - (v - 10) * 2:
        return 'yellow_concrete' if v in (11, 13) and u % 2 else 'white_concrete'
    for f in (17, 25, 33, 41):
        if 14 <= v < 21 and f - 2 + (v - 14) * 0.15 <= u <= f + 1 + (v - 14) * 0.15:
            return 'black_concrete' if v > 18 else 'orange_concrete'
    if v < 25 and u in (10, 50) and v >= 10:
        return 'brown_terracotta'
    if (u - 50) ** 2 + (v - 23) ** 2 < 8:
        return 'yellow_concrete'
    if v > 20 and any((u - f - 4 - (v - 20) * 1.6) ** 2 / 9 + (v - 22) ** 2 / 4 < 1 for f in (17, 25, 33)):
        return 'gray_concrete'
    if (u * 7 + v * 13) % 53 == 0 and v > 14:
        return 'white_concrete'
    return NAVY


def smoking_room(c):
    W, H, D = 87, 56, 71
    b = c.build('voyage_smoking_room', (W, H, D), 'a cigar box on the beach with its lid thrown back and the ship painted inside it: the smoking room lies under a ceiling of cigars, one more burns on the '
                'edge of the box and the ash tray in front has a match in it as long as a mast')
    k = Potter(b)
    isle(k, 3.9)
    x0, x1, z0, z1, h = 10, 74, 16, 52, 14
    # the box: cedar, a paper edge with gold stamped into it
    k.fill(x0, 0, z0, x1, h, z1, CEDAR).air(x0 + 2, 1, z0 + 2, x1 - 2, h, z1 - 2)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                k.set(x, 1, z, RED).set(x, h, z, RED).set(x, 2, z, GOLD if (x + z) % 4 else RED).set(x, h - 1, z, GOLD if (x + z) % 4 else RED)
    for z in range(z0, z1 + 1, z1 - z0):
        for x in (x0, x1):
            k.fill(x, 1, z, x, h, z, RED)
    k.fill(x0 + 2, 0, z0 + 2, x1 - 2, 0, z1 - 2, TEAK)
    # the lid, leaning back a little, with the picture in it
    for v in range(37):
        z = z0 - round(v * 0.16)
        y = h + 1 + v
        for x in range(x0, x1 + 1):
            e = min(x - x0, x1 - x, v, 36 - v)
            k.set(x, y, z, RED if e < 2 else GOLD if e == 2 else liner(x - x0 - 3, v - 3))
            k.set(x, y, z - 1, CEDAR)
    for x in (x0 + 10, (x0 + x1) // 2, x1 - 10):
        k.fill(x - 2, h - 1, z0 - 1, x + 2, h + 2, z0 - 1, 'waxed_copper_block')
    # windows in the front and a door with a paper seal across it, slit
    mx = (x0 + x1) // 2
    for x in range(x0 + 5, x1 - 4, 8):
        if abs(x + 1 - mx) > 5:
            k.fill(x, 4, z1 - 1, x + 3, 10, z1, 'glass_pane').air(x, 4, z1 - 1, x + 3, 10, z1 - 1)
            k.fill(x - 1, 11, z1 + 1, x + 4, 11, z1 + 1, 'waxed_cut_copper_slab[type=bottom]')
    k.air(mx - 2, 1, z1 - 1, mx + 2, 6, z1).fill(mx - 3, 1, z1 + 1, mx - 3, 7, z1 + 1, 'waxed_copper_block').fill(mx + 3, 1, z1 + 1, mx + 3, 7, z1 + 1, 'waxed_copper_block').fill(mx - 3, 7, z1 + 1, mx + 3, 7, z1 + 1, 'waxed_copper_block')
    for y in range(8, 14):
        k.fill(mx - 4, y, z1 + 1, mx + 4, y, z1 + 1, 'light_blue_concrete' if y in (8, 13) else WHITE)
    # the cigars. They are the ceiling, and one is missing over the middle for the light
    leaf = {'brown_terracotta': 6, 'packed_mud': 1, 'brown_wool': 1}
    for i, z in enumerate((21, 27.5, 41, 47.5)):
        a, e = (x0 + 3, h + 1.6, z), (x1 - 3, h + 1.6, z)
        for x in range(int(a[0]), int(e[0]) + 1):
            end = min(x - a[0], e[0] - x)
            r = 3.5 if end > 4 else 2.0 + end * 0.38
            band = 14 < x - a[0] < 20
            for y in range(int(a[1] - 5), int(a[1] + 6)):
                for q in range(int(z - 5), int(z + 6)):
                    d = math.hypot(y - a[1], q - z)
                    if d <= r and z0 + 1 < q < z1 - 1 + 1:
                        k.set(x, y, q, (GOLD if (x - a[0]) in (15, 19) else RED) if band else leaf)
    for x in range(x0 + 2, x1 - 1, 12):
        k.fill(x, h - 1, z0 + 2, x, h - 1, z1 - 2, 'stripped_spruce_log[axis=z]')
        for z in (24, 44):
            k.set(x, h - 2, z, 'lantern[hanging=true]') if 14 < x < 72 else None
    # glass over the gap
    for x in range(x0 + 3, x1 - 2):
        for z in range(32, 38):
            k.set(x, h + 1, z, 'glass' if (x - x0) % 6 else 'waxed_copper_block')
    # one that is lit, on the corner of the box, with its smoke
    p, q = (x0 - 6, 6.5, z1 + 9), (x0 + 16, h + 6.2, z1 - 7)
    limb(k, [p, q], 3.3, 3.3, leaf)
    ux = [(q[i] - p[i]) / math.dist(p, q) for i in range(3)]
    for i in range(14):
        t = i * 0.5
        k.ball(p[0] - ux[0] * t + ux[0] * 5, p[1] - ux[1] * t + ux[1] * 5, p[2] - ux[2] * t + ux[2] * 5, 3.4, {'light_gray_wool': 3, 'gray_wool': 2})
    k.ball(p[0] + ux[0] * 6, p[1] + ux[1] * 6, p[2] + ux[2] * 6, 3.5, {'magma_block': 2, 'shroomlight': 1})
    for i in range(60):
        t = i / 59
        r = 1.0 + 2.6 * t
        k.ball(p[0] + 4 + 3.2 * math.sin(t * 7) + t * 6, 12 + t * 40, p[2] - 3 - t * 9 + 2 * math.cos(t * 5), r * (0.7 if i % 4 else 1), 'white_stained_glass' if i % 3 else 'light_gray_stained_glass')
    # -- the room: a fire at the west end, a bar at the east, chairs in fours, a table for cards
    k.fill(x0 + 2, 1, 27, x0 + 3, 10, 41, 'bricks').air(x0 + 3, 1, 32, x0 + 3, 4, 36).fill(x0 + 2, 1, 32, x0 + 2, 4, 36, 'polished_blackstone')
    for z in (33, 34, 35):
        k.set(x0 + 3, 1, z, 'campfire[facing=east,lit=true]')
    k.fill(x0 + 4, 5, 30, x0 + 4, 5, 38, 'smooth_quartz_slab[type=top]').set(x0 + 4, 6, 31, 'candle[candles=2,lit=true]').set(x0 + 4, 6, 37, 'candle[candles=2,lit=true]').set(x0 + 4, 6, 34, 'flower_pot')
    for x in range(x0 + 5, x1 - 12):
        for z in range(26, 43):
            k.set(x, 1, z, 'red_carpet' if x in (x0 + 5, x1 - 13) or z in (26, 42) else 'green_carpet' if (x // 3 + z // 3) % 2 else 'green_carpet')
    for gx in (x0 + 12, x0 + 26, x0 + 40):
        for gz in (30, 38):
            k.set(gx, 1, gz, 'dark_oak_slab[type=top]').set(gx + 1, 1, gz, 'dark_oak_slab[type=top]').set(gx, 2, gz, 'candle[candles=1,lit=true]').set(gx + 1, 2, gz, 'flower_pot')
            for dx, dz, w in ((-2, 0, 'west'), (3, 0, 'east')):
                k.set(gx + dx, 1, gz, 'dark_oak_stairs[facing=%s]' % w)
            k.chair(gx, 1, gz - 2, 'north', 'dark_oak_stairs').chair(gx + 1, 1, gz + 2, 'south', 'dark_oak_stairs')
    k.fill(x1 - 10, 1, 22, x1 - 10, 2, 46, 'dark_oak_planks').fill(x1 - 10, 3, 22, x1 - 10, 3, 46, 'smooth_quartz_slab[type=bottom]').air(x1 - 10, 1, 34, x1 - 10, 3, 35)
    k.fill(x1 - 3, 1, 21, x1 - 3, 8, 47, 'bookshelf')
    for z in range(21, 48):
        for y in (3, 6):
            k.set(x1 - 3, y, z, ('green_stained_glass', 'brown_stained_glass', 'orange_stained_glass', 'white_stained_glass')[(z + y) % 4])
    for z in range(24, 46, 3):
        k.set(x1 - 12, 1, z, 'dark_oak_fence').set(x1 - 12, 2, z, 'dark_oak_pressure_plate')
    for x, z in ((x0 + 6, 20), (x0 + 6, 48), (x0 + 30, 20), (x0 + 52, 20), (x0 + 22, 48)):
        k.set(x, 1, z, 'potted_fern' if (x + z) % 2 else 'lantern')
    k.fill(x0 + 16, 1, 19, x0 + 24, 4, 19, 'bookshelf').fill(x0 + 36, 1, 19, x0 + 44, 4, 19, 'chiseled_bookshelf[facing=south]')
    k.loot(x0 + 4, 1, 22, 'east', kind='barrel'), k.loot(x1 - 5, 1, 48, 'west')
    b.note(mx + 5, 1, 47, 'Smoking Room', 'Gentlemen are requested to smoke here and to enjoy it. Ladies may sit where they please and say what they like.',
           'The ash trays are emptied every hour on the hour. They are always full again. This is a compliment to the room.', facing='north')
    # up to the cigars: a stair on the east side and a walk between them
    for i in range(14):
        k.fill(x1 + 1, 0, 50 - i, x1 + 2, i, 50 - i, CEDAR)
        for x in (x1 + 1, x1 + 2):
            k.set(x, 1 + i, 50 - i, 'spruce_stairs[facing=north]').air(x, 2 + i, 50 - i, x, 5 + i, 50 - i)
        k.set(x1 + 3, 1 + i, 50 - i, 'spruce_planks').set(x1 + 3, 2 + i, 50 - i, 'spruce_fence')
    k.fill(x1 + 1, h, 33, x1 + 3, h, 36, 'spruce_planks').set(x1 + 3, h + 1, 33, 'spruce_fence').set(x1 + 3, h + 1, 34, 'spruce_fence').set(x1 + 3, h + 1, 35, 'spruce_fence').set(x1 + 3, h + 1, 36, 'spruce_fence')
    # the ash tray and the match
    ax, az = 60, 62
    for y, r in ((1, 5.4), (2, 6.4), (3, 7.2)):
        k.disc(ax, y, az, r, 'cyan_terracotta', inner=0 if y == 1 else r - 1.6)
    k.disc(ax, 2, az, 4.4, {'light_gray_wool': 3, 'gray_wool': 2}).ball(ax - 1, 2, az, 1.6, {'light_gray_wool': 3, 'gray_wool': 2})
    limb(k, [(ax + 3, 4, az - 1), (ax - 19, 2, az + 1)], 0.9, 0.9, 'stripped_oak_wood[axis=x]')
    k.ball(ax + 4, 4.4, az - 1, 1.5, 'black_concrete').ball(ax + 1, 4, az - 1, 1.1, 'gray_concrete')
    palm(k, 6, 34, 16, (0.4, -1)), palm(k, 82, 20, 15, (-0.6, 0.6)), palm(k, 30, 64, 11, (1, 0.2))
    k.path([(mx, 70), (mx, z1 + 2)], 5, TEAK)
    return finish(k)


# the safe


def key(k, x, y, z, length, side):
    """A key that hangs by its bow: bow, shaft, collar and bit."""
    torus(k, (x, y - 3, z), 3, 0.9, GOLD)
    k.fill(x, y - 6 - length, z, x, y - 6, z, GOLD).fill(x + side, y - 6 - length, z, x + side, y - 7, z, 'waxed_copper_block')
    k.fill(x - 1, y - 8, z, x + 1, y - 7, z, GOLD)
    for i, n in enumerate((3, 4, 2, 4, 3)):
        k.fill(x + side, y - 6 - length + i, z, x + side * n, y - 6 - length + i, z, GOLD)
    return k


def strongroom(c):
    W, H, D = 95, 72, 91
    b = c.build('voyage_strongroom', (W, H, D), 'the purser\'s safe, set down on a sandbar with its round door open and every key on the ship on one ring over it: before it lies the floor of his office '
                'in three classes of tile, with his counter on one side and a wall of pigeonholes on the other')
    k = Potter(b)
    isle(k, 5.2)
    cx = 47
    # -- the floor: grey for third, navy for second, red for first, in brass lines
    fx0, fx1, fz0, fz1 = 21, 73, 38, 84
    k.fill(fx0 - 2, 0, fz0 - 2, fx1 + 2, 0, fz1 + 2, TEAK)
    for x in range(fx0, fx1 + 1):
        for z in range(fz0, fz1 + 1):
            band = min(2, (x - fx0) * 3 // (fx1 - fx0 + 1))
            line = x in (fx0, fx1, fx0 + 17, fx0 + 35) or z in (fz0, fz1)
            tile = (('light_gray_concrete', 'white_terracotta'), (NAVY, 'light_blue_terracotta'), (RED, 'white_concrete'))[band]
            k.set(x, 0, z, 'waxed_cut_copper' if line else tile[0] if (x // 2 + z // 2) % 2 or band == 1 and (x + z) % 5 else tile[1])
    # -- the safe
    sx0, sx1, sz0, sz1, top = 21, 73, 4, 35, 41
    k.fill(sx0, 0, sz0, sx1, top, sz1, DARK)
    for x in range(sx0, sx1 + 1):
        for y in range(1, top + 1):
            for z in (sz0, sz1):
                e = min(x - sx0, sx1 - x, y - 1, top - y)
                if e in (0, 3):
                    k.set(x, y, z, 'gold_block' if z == sz1 and e == 3 else 'iron_block')
                if e == 1 and (x + y) % 4 == 0:
                    k.set(x, y, z, 'waxed_copper_block')
    for z in range(sz0, sz1 + 1):
        for y in range(1, top + 1):
            for x in (sx0, sx1):
                if min(z - sz0, sz1 - z, y - 1, top - y) in (0, 3):
                    k.set(x, y, z, 'iron_block')
    for x in (sx0 + 4, sx1 - 4):
        for z in (sz0 + 4, sz1 - 4):
            k.disc(x, top + 1, z, 2.6, 'iron_block')
    # a round way in, thirty across, cut off by the floor
    r, cy = 13.4, 12
    for x in range(cx - 16, cx + 17):
        for y in range(1, 30):
            d = math.hypot(x - cx, y - cy)
            if d <= r + 2.4:
                for z in range(sz1 - 5, sz1 + 1):
                    k.set(x, y, z, 'air' if d <= r - (sz1 - z) * 0.35 else 'iron_block' if d <= r + 1.2 else GOLD if z == sz1 else DARK)
                if d > r + 1.2:
                    a = math.degrees(math.atan2(y - cy, x - cx)) % 360
                    k.set(x, y, sz1 + 1, 'waxed_copper_block' if a % 20 < 7 else GOLD)
    # the inside, and what is locked away in it
    k.air(sx0 + 5, 1, sz0 + 4, sx1 - 5, 30, sz1 - 6)
    for x in range(sx0 + 5, sx1 - 4):
        for z in range(sz0 + 4, sz1 - 4):
            k.set(x, 0, z, 'waxed_cut_copper' if (x + z) % 6 == 0 else 'polished_deepslate')
        for y in range(1, 31):
            box = 'gold_block' if (x * 5 + y * 3) % 17 == 0 else 'iron_block' if (x + y // 3) % 4 else 'waxed_copper_block'
            k.set(x, y, sz0 + 3, 'polished_deepslate' if y % 3 == 0 or x % 4 == 1 else box)
    for z in range(sz0 + 4, sz1 - 5):
        for y in range(1, 31):
            for x in (sx0 + 4, sx1 - 4):
                box = 'gold_block' if (z * 5 + y * 3) % 17 == 0 else 'iron_block' if (z + y // 3) % 4 else 'waxed_copper_block'
                k.set(x, y, z, 'polished_deepslate' if y % 3 == 0 or z % 4 == 1 else box)
    for s in (-1, 1):
        for y in (9, 18):
            for z in range(sz0 + 4, sz1 - 6):
                for w in range(4):
                    k.set(cx + s * (21 - w), y, z, 'waxed_copper_grate')
                k.set(cx + s * 17, y + 1, z, 'iron_bars')
        lx = cx + s * 21
        k.fill(lx, 1, sz0 + 4, lx, 18, sz0 + 4, 'ladder[facing=south]').set(lx, 19, sz0 + 4, 'air').set(lx, 10, sz0 + 4, 'ladder[facing=south]')
        for y in (10, 19):
            k.set(cx + s * 21, y, sz1 - 8, 'lantern')
        k.set(cx + s * 20, 19, sz0 + 9, 'barrel[facing=up]')
    k.ball(cx - 13, 1, sz0 + 8, 3.0, 'gold_block').ball(cx - 9, 0, sz0 + 7, 2.0, 'gold_block').fill(cx + 9, 1, sz0 + 6, cx + 14, 3, sz0 + 9, 'brown_terracotta').fill(cx + 9, 2, sz0 + 10, cx + 14, 2, sz0 + 10, GOLD).fill(cx + 9, 4, sz0 + 6, cx + 14, 4, sz0 + 9, 'dark_oak_planks')
    for x in (cx - 12, cx, cx + 12):
        k.fill(x, 27, sz0 + 14, x, 30, sz0 + 14, 'iron_chain[axis=y]').set(x, 26, sz0 + 14, 'lantern[hanging=true]')
    k.loot(cx + 21, 19, sz0 + 12, 'west'), k.loot(cx - 21, 10, sz0 + 12, 'east', kind='barrel'), k.loot(cx - 6, 1, sz0 + 5, 'south', kind='barrel')
    # the door: a plug of steel five thick swung out to the east, with a wheel and its bolts
    dx = sx1 - 6
    for z in range(sz1 + 2, sz1 + 32):
        for y in range(1, 30):
            d = math.hypot(z - (sz1 + 16.5), y - 14.5)
            if d <= 14.2:
                for i in range(5):
                    q = 14.2 if i < 2 else 13.0
                    if d <= q:
                        k.set(dx + 12 + i - 5, y, z, 'iron_block' if d > q - 1.6 or i == 0 and d < 3 else 'light_gray_concrete' if i in (0,) and int(d) % 4 == 0 else DARK)
    door = dx + 7
    for a in range(0, 360, 30):
        y, z = 14.5 + 12.6 * math.sin(math.radians(a)), sz1 + 16.5 + 12.6 * math.cos(math.radians(a))
        k.fill(door - 2, y, z, door - 1, y, z, GOLD)
    for a in range(0, 180, 45):
        co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.line((door - 2, 14.5 - 6 * si, sz1 + 16.5 - 6 * co), (door - 2, 14.5 + 6 * si, sz1 + 16.5 + 6 * co), GOLD)
    torus(k, (door - 2, 14.5, sz1 + 16.5), 6, 0.4, GOLD, axis='x')
    k.fill(sx1 - 1, 6, sz1 + 1, sx1 + 2, 9, sz1 + 3, 'iron_block').fill(sx1 - 1, 20, sz1 + 1, sx1 + 2, 23, sz1 + 3, 'iron_block')
    # -- the ring, on a hook in the roof of the safe, and the keys that hang from it down the front
    k.fill(cx - 1, top + 1, sz1 - 3, cx + 1, top + 4, sz1 - 1, 'iron_block')
    ring = (cx, top + 15, sz1 + 2)
    torus(k, ring, 12, 1.0, 'iron_block')
    limb(k, [(cx, top + 4, sz1 - 2), (cx, top + 4, sz1 + 2)], 1.0, 1.0, 'iron_block')
    for x, y, n, s in ((cx - 12, top + 13, 17, 1), (cx - 17, top + 9, 19, -1), (cx + 12, top + 13, 17, -1), (cx + 17, top + 9, 19, 1), (cx - 6, top + 6, 4, -1), (cx + 6, top + 6, 4, 1)):
        key(k, x, y, sz1 + 2 + (1 if abs(x - cx) > 14 else 0), n, s)
        k.line((x, y - 1, sz1 + 2), (cx + (x - cx) * 0.72, top + 8 if abs(x - cx) > 8 else top + 5, sz1 + 2), 'iron_block')
    # -- his counter on the west with its grille, and behind it a wall of pigeonholes with a hook for every cabin
    px = 10
    for z in range(42, 81):
        for y in range(1, 22):
            hole = y % 3 and (z - 42) % 4
            k.set(px, y, z, 'dark_oak_planks' if not hole else 'chiseled_bookshelf[facing=east]' if (z * 3 + y) % 5 else 'waxed_copper_block')
            k.set(px - 1, y, z, WOOD)
        k.set(px, 22, z, 'smooth_quartz').set(px - 1, 22, z, 'smooth_quartz').set(px + 1, 22, z, 'smooth_quartz_slab[type=top]')
    for y in range(23, 33):
        for z in range(56, 67):
            d = math.hypot(y - 27.5, z - 61)
            if d <= 4.8:
                k.set(px, y, z, GOLD if d > 3.9 else WHITE).set(px - 1, y, z, 'dark_oak_planks')
    k.fill(px + 1, 28, 61, px + 1, 30, 61, BLACK).fill(px + 1, 28, 61, px + 1, 28, 63, BLACK)
    for z in range(44, 79):
        k.fill(17, 1, z, 17, 2, z, 'dark_oak_planks').set(17, 3, z, 'smooth_quartz_slab[type=bottom]')
        if (z - 44) % 12 not in (5, 6):
            k.fill(17, 4, z, 17, 5, z, 'iron_bars')
            k.set(17, 6, z, 'waxed_cut_copper_slab[type=bottom]')
        k.set(px + 2, 0, z, TEAK), k.fill(px + 1, 0, z, 18, 0, z, TEAK)
    for z in (48, 54, 60, 66, 72):
        k.set(14, 1, z, 'dark_oak_stairs[facing=west]').set(12, 1, z, 'barrel[facing=up]').set(12, 2, z, 'lantern' if z % 12 == 0 else 'flower_pot')
    b.note(18, 1, 62, 'The Purser', 'Every key on the ship is on the one ring. It is not heavy. It has never been put down.',
           'Your ticket is for the cabin it says on it. Please go to it. It will be shown to you, door by door.', facing='east')
    b.note(cx, 1, 82, 'Class', 'Third class to the left. Second class in the middle. First class to the right. Nobody is to stand in the wrong one. It is only polite.', facing='north')
    # palms in tubs along the edge, trunks that were never called for
    for x, z in ((fx0 - 1, fz1 + 1), (fx1 + 1, fz1 + 1), (cx, fz1 + 1)):
        k.fill(x - 1, 1, z - 1, x + 1, 1, z + 1, 'waxed_cut_copper') if x != cx else None
    for x, z, w, colour in ((78, 70, 5, 'brown_terracotta'), (79, 77, 4, 'red_terracotta'), (84, 72, 4, 'green_terracotta')):
        k.fill(x, 1, z, x + w, 4, z + 3, colour)
        for q in (x, x + w):
            k.fill(q, 1, z, q, 4, z, 'waxed_copper_block').fill(q, 1, z + 3, q, 4, z + 3, 'waxed_copper_block')
        k.fill(x, 3, z, x + w, 3, z, 'dark_oak_planks').fill(x, 3, z + 3, x + w, 3, z + 3, 'dark_oak_planks')
    for x, z in ((fx0 - 1, 50), (fx0 - 1, 76), (fx1 + 1, 76), (fx0 + 10, fz1 + 1), (fx1 - 10, fz1 + 1)):
        k.lamp(x, 1, z, h=5, post='dark_oak_fence') if x > 20 else k.lamp(x, 1, z + 5, h=5, post='dark_oak_fence')
    palm(k, 84, 60, 17, (0.4, 0.4)), palm(k, 88, 26, 15, (-0.3, 1)), palm(k, 9, 34, 14, (-0.2, -1)), palm(k, 12, 86, 12, (-0.5, 0))
    k.lair((cx, 1, 60), (cx, 1, 15))
    return finish(k)


def draw(c):
    smoking_room(c)
    bandstand(c)
    harbour_light(c)
    strongroom(c)
