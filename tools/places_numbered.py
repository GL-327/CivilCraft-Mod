"""The places of Numbered (E5). copy_e5.py calls draw(c).

One thought holds them together: count anything twice and there is one more. So every place is something people count with or something people count, as large as a house, and in each of them
there is one too many: a card in the wheel that nobody wrote, a domino with a seven on it, a chair, a sixth stroke, a sheep. The one too many is the red one or the one without a number, and
what is worth having is there.

It is all paper, board, slate and chalk, on ground that is ruled in squares."""

import math

import numpy as np

import craft
from craft import BACK, DIRS, LEFT, RIGHT  # noqa: F401
from places_flashbulb import on_ground
from places_deep import CHAIN, HANGING, Body, Deep, Pose, art, ball, bar, bent, box, join, last, lathe, meet, melt, outline, plate, pockets, ring, rod, sketch, string, turned, waves, words  # noqa: F401

TAU = math.tau
RULED, CHALK, BOARD, STAMP = 'cc:numbered_ruled_stone', 'cc:numbered_chalk', 'cc:numbered_board', 'cc:numbered_stamp'
BLACK, WHITE, RED = 'black_concrete', 'white_concrete', 'red_concrete'
PAPER, PAPER2, LINE = 'white_terracotta', 'smooth_sandstone', 'light_blue_concrete'
ENAMEL, STEEL, BRASS = 'dark_prismarine', 'iron_block', 'waxed_copper_block'


def squared(k, seed=0.0, keep=None, step=8):
    """The ground round a place, ruled in squares like the paper of an exercise book, with a rim that wanders."""
    sx, _, sz = k.size
    for x in range(sx):
        for z in range(sz):
            e = min(x, sx - 1 - x, z, sz - 1 - z) + 2.4 * math.sin(x * 0.27 + seed) * math.cos(z * 0.23 + seed * 1.7) + 1.1 * math.sin((x + z) * 0.41 + seed) - 1.4
            if e > 0 and (keep is None or keep(x, z)) and k.b.grid.get((x, 0, z)) is None:
                k.set(x, 0, z, CHALK if x % step == 0 or z % step == 0 else {RULED: 12, BOARD: 1})
    return k


def fives(k, x, z, n, high=5, gap=2):
    """Tally marks on the ground, in fives, running east."""
    for i in range(n):
        if i % 5 < 4:
            k.fill(x, 0, z, x, 0, z + high - 1, WHITE)
            x += gap
        else:
            for j in range(8):
                k.set(x - 8 + j, 0, z + high - 1 - (j * high) // 8, RED)
            x += gap
    return k


# the gatehouse


def gatehouse(c):
    W, H, D = 80, 48, 66
    b = c.build('numbered_gatehouse', (W, H, D), 'the gate where everybody was counted in. It is one turnstile, the kind with three arms, and one arm reaches over the whole road. Its drums say two hundred and twelve '
                'and the last one is moving. The side for going out was never fitted: it is a door that somebody painted on, and the only way into it is along the arm')
    k = Deep(b)
    ax0, ax1, az0, az1, ah = 10, 33, 16, 44, 37
    case = lambda p, x0, x1, z0, z1, h, r: box((p[0] - (x0 + x1) / 2, p[1] - h / 2 + 4, p[2] - (z0 + z1) / 2), (x1 - x0) / 2, h / 2 + 4, (z1 - z0) / 2, r)
    skin = ENAMEL
    one = k.lay(lambda p: case(p, ax0, ax1, az0, az1, ah, 3.4), skin)
    two = k.lay(lambda p: case(p, 53, 65, 20, 40, 31, 3.0), skin)
    # bands of brass and a heavy foot
    for (x0, x1, z0, z1), ys in (((ax0, ax1, az0, az1), (0, 1, 11, 22)), ((53, 65, 20, 40), (0, 1, 11, 20))):
        for y in ys:
            for x in range(x0 - 1, x1 + 2):
                for z in range(z0 - 1, z1 + 2):
                    edge = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
                    if edge and not (x in (x0 - 1, x1 + 1) and z in (z0 - 1, z1 + 1)) and (y < 2 or 1 < x - x0 + 1 < x1 - x0 + 1 or 2 < z - z0 < z1 - z0 - 2):
                        k.soft(x, y, z, 'polished_blackstone' if y < 2 else BRASS)
    # sunk panels between the bands
    for (x0, x1, z0, z1), floors in (((ax0, ax1, az0, az1), ((3, 9), (13, 20), (24, 33))), ((53, 65, 20, 40), ((3, 9), (13, 18), (22, 27)))):
        for y0, y1 in floors:
            for plane, a0, a1, way in ((x0, z0 + 4, z1 - 4, 'west'), (x1, z0 + 4, z1 - 4, 'east'), (z0, x0 + 4, x1 - 4, 'north'), (z1, x0 + 4, x1 - 4, 'south')):
                for a in range(a0, a1 + 1):
                    for y in range(y0, y1 + 1):
                        if (a - a0) % 7 == 6 or way == 'south' and x0 == ax0 and y > 12:
                            continue
                        at = (plane, y, a) if way in ('west', 'east') else (a, y, plane)
                        ox, oz = DIRS[BACK[way]]
                        k.set(*at, 'air').set(at[0] + ox, y, at[2] + oz, 'cyan_terracotta')
    # rooms of the counting side: a booth, the works, the drums
    in1 = one.deep(2)
    for y0, y1 in ((1, 10), (12, 21), (23, 34)):
        k.room((ax0 + 2, y0, az0 + 2, ax1 - 2, y1, az1 - 2), within=in1, floor='spruce_planks', wall='polished_andesite')
    k.flight(ax0 + 3, 1, az0 + 3, 'east', 11, 2, 'spruce_stairs').flight(ax1 - 4, 12, az0 + 6, 'west', 11, 2, 'spruce_stairs')
    # the drums with the figures, behind a long window
    wy, wz = 29, az1 - 7
    k.air(ax0 + 2, wy - 5, az1 - 2, ax1 - 2, wy + 5, az1)
    for y in (wy - 6, wy + 6):
        k.fill(ax0 + 1, y, az1 + 1, ax1 - 1, y, az1 + 1, BRASS)
    digits = {ch: words(ch, BLACK) for ch in '0123456789'}
    for i, (ch, off) in enumerate(zip('0212', (0, 0, 0, 3))):
        mx = ax0 + 2 + i * 5
        k.fill(mx + 4, wy - 5, az1 - 1, mx + 4, wy + 5, az1, 'polished_andesite') if i < 3 else None
        k.lay(lambda p, mx=mx: np.maximum(np.maximum(np.hypot(p[1] - wy, p[2] - wz) - 6.2, 3.6 - np.hypot(p[1] - wy, p[2] - wz)), np.abs(p[0] - mx - 1.5) - 1.6), WHITE)
        k.lay(lambda p, mx=mx: np.maximum(np.maximum(np.hypot(p[1] - wy, p[2] - wz) - 3.7, np.minimum(np.abs(p[1] - wy), np.abs(p[2] - wz)) - 0.6), np.abs(p[0] - mx - 1.5) - 1.6), 'polished_andesite')
        nxt = str((int(ch) + 1) % 10)
        for x in range(mx, mx + 4):
            for y in range(wy - 5, wy + 6):
                z = next((z for z in range(az1 + 1, wz, -1) if k.block(x, y, z)), None)
                u, v = x - mx - 1.5, y - wy + 0.5
                what = z is not None and (digits[ch](u, v + 2.5 - off) or off and digits[nxt](u, v + 2.5 - off + 7))
                if what:
                    k.set(x, y, z, RED if off else BLACK)
    for x in (ax0 + 1, ax1 - 1):
        k.fill(x, wy - 6, az1 + 1, x, wy + 6, az1 + 1, BRASS)
    k.fill(ax0 + 2, wy, wz, ax1 - 2, wy, wz, BRASS)
    # the hub and its three arms
    hx, hy, hz = ax1 + 3, 19, 30
    k.lay(lambda p: join(bar(p, (ax1 - 6, hy + 2.4, hz), (hx, hy, hz), 3.6), ball((p[0] - hx, p[1] - hy, p[2] - hz), 4.6)), STEEL)
    for d in ((1, 0, 0), (0, -0.707, 0.707), (0, -0.707, -0.707)):
        n = 18.5 if d[0] else 15.5
        k.lay(lambda p, d=d, n=n: rod(p, (hx, hy, hz), tuple(o + v * n for o, v in zip((hx, hy, hz), d)), 1.75), STEEL)
        k.lay(lambda p, d=d, n=n: rod(p, tuple(o + v * (n - 5) for o, v in zip((hx, hy, hz), d)), tuple(o + v * n for o, v in zip((hx, hy, hz), d)), 1.95), BLACK)
    # the works: a ratchet and two cogs on the same axle
    k.wheel(20, 16, 30, 4, 'x', BRASS, 'polished_andesite', teeth=12, tooth=BRASS, thick=1).wheel(24, 17, 37, 4, 'x', 'waxed_weathered_copper', STEEL, teeth=10, tooth='waxed_weathered_copper')
    k.fill(17, 16, 30, 29, 16, 30, 'polished_andesite').fill(17, 17, 37, 28, 17, 37, 'polished_andesite')
    for x in (17, 28):
        for z, y in ((30, 16), (37, 17)):
            k.fill(x, 12, z, x, y, z, 'stripped_spruce_log[axis=y]')
    # the way: out by the hub and along the arm to the other side
    top = hy + 2
    k.fill(ax1 - 5, top - 1, hz + 5, ax1 - 1, top - 1, hz + 7, 'spruce_planks').rungs(ax1 - 5, hz + 8, 12, top - 1, 'south', 'stripped_spruce_log[axis=y]').air(ax1 - 5, top, hz + 8, ax1 - 5, top + 2, hz + 8)
    k.air(ax1 - 5, top, hz + 5, ax1 + 1, top + 2, hz + 7).fill(ax1 - 1, top - 1, hz + 5, ax1 + 5, top - 1, hz + 6, 'spruce_planks')
    k.trail([(ax1 + 4, top, hz + 5.5), (hx + 3, top, hz + 3), (hx + 5, top, hz), (54, top, hz)], 2.2, 'smooth_stone_slab', full='smooth_stone', clear=3)
    in2 = two.deep(2)
    k.room((55, top, 22, 63, 29, 38), within=in2, floor='spruce_planks', wall='polished_andesite')
    k.air(53, top, hz - 1, 55, top + 2, hz).fill(53, top - 1, hz - 1, 54, top - 1, hz, 'smooth_stone')
    # what was never fitted: arms in their paper, and the chest
    for x, z in ((61, 26), (62, 34)):
        k.lay(lambda p, x=x, z=z: rod(p, (x, top + 1.4, z - 3), (x, top + 1.4, z + 3), 1.6), PAPER2)
    k.loot(56, top, 36, 'north').set(57, top, 36, 'barrel[facing=up]').set(57, top + 1, 36, 'lantern').set(63, 28, hz, 'light[level=12]')
    k.note(56, top, 24, 'Out', 'Three arms, one hub, one set of drums. Not fitted. We were told nobody would be going out.', 'Somebody painted a door on the front so that it would not look unfinished. People still try the handle.', facing='south')
    # the booth, with its window on the road
    k.pierce(ax1 - 1, 2, 24, 'east', w=5, h=3, glass='glass', far=4, trim=BRASS).fill(ax1 + 1, 1, 22, ax1 + 2, 1, 26, BRASS)
    k.pierce(22, 1, az1 - 1, 'south', w=3, h=4, far=4, trim=BRASS).fill(20, 6, az1 + 1, 24, 6, az1 + 2, BRASS)
    k.show(words('IN', WHITE), 17, 14, az1, 'south')
    k.show(art('..#..|.###.|#####|.###.|.###.', {'#': WHITE}), 26, 14, az1, 'south')
    k.table(27, 1, 23, 2, 3, 'spruce', things=('white_candle[candles=2,lit=true]', None, None, 'flower_pot')).chair(26, 1, 24, 'west')
    k.bed(15, 1, 40, 'north', 'red').bed(17, 1, 40, 'north', 'white').set(16, 1, 38, 'barrel[facing=up]').set(16, 2, 38, 'lantern').loot(15, 1, 34, 'east', kind='barrel').set(15, 1, 33, 'barrel[facing=up]').set(30, 1, 40, 'lantern')
    k.note(29, 1, 41, 'Turnstile Tally', 'In: 211. Out: 0. The out side was never fitted. We assumed they would use the other door.', 'In: 212. We did not let anybody through today. The turnstile went round once on its own.', facing='north')
    k.note(30, 23, 20, 'Drums', 'Hundreds, tens, units. The one on the far left has never moved. We have put our ear to it.', 'It is trying to.', facing='west')
    for x, y, z in ((22, 10, 34), (22, 10, 24), (22, 21, 26), (22, 21, 36), (22, 35, 26), (18, 35, 32)):
        if k.block(x, y + 1, z) and k.empty(x, y, z):
            k.set(x, y, z, HANGING)
    # the painted door
    k.show(words('OUT', RED), 59, 14, 40, 'south')
    k.fill(56, 1, 40, 62, 10, 40, BOARD).fill(57, 1, 40, 61, 9, 40, 'spruce_planks').fill(58, 2, 40, 60, 4, 40, BOARD).fill(58, 6, 40, 60, 8, 40, BOARD).set(61, 5, 40, 'gold_block').fill(55, 1, 40, 55, 11, 40, WHITE).fill(63, 1, 40, 63, 11, 40, WHITE).fill(55, 11, 40, 63, 11, 40, WHITE)
    # the queue: rails that go to and fro, each post with a number
    n = 0
    for i, z in enumerate((48, 52, 56, 60)):
        x0, x1 = (34, 52) if i % 2 else (38, 56)
        for x in range(x0, x1 + 1):
            k.set(x, 1, z, 'iron_bars')
        for x in (x0, x1):
            k.fill(x, 1, z, x, 2, z, 'polished_blackstone_wall').set(x, 3, z, 'gold_block')
    k.fill(34, 1, 45, 34, 1, 60, 'iron_bars').fill(56, 1, 45, 56, 1, 57, 'iron_bars')
    k.air(34, 1, 57, 34, 1, 59)
    for z in range(44, 63, 2):
        for x in range(35, 56, 3):
            if k.empty(x, 1, z) and (x + z) % 4 == 0 and k.empty(x, 0, z):
                k.set(x, 0, z, 'brown_terracotta')
    # the road through
    for x in range(35, 53):
        for z in range(6, 47):
            if k.empty(x, 0, z):
                k.set(x, 0, z, 'polished_andesite' if (x - 35) % 9 in (0, 8) else {RULED: 5, CHALK: 1})
    fives(k, 4, 53, 12, 5)
    squared(k, 0.5)
    b = last(k)
    pockets(k, 'polished_andesite')
    return b


# the roll hall


def roll_hall(c):
    W, H, D = 76, 64, 62
    b = c.build('numbered_roll_hall', (W, H, D), 'the hall where the roll was called, with the roll on top of it: a wheel of cards as high as a church, one card for everybody. One gets about in it by way of the axle. '
                'There are twenty one cards in their hand and one that is red and has nothing on it')
    k = Deep(b)
    cy, cz, x0, x1 = 35, 31, 17, 57
    X, Y, Z = k.places
    # the box it stands on, which is the hall
    k.lay(lambda p: box((p[0] - 37, p[1] - 3.5, p[2] - cz), 33, 5.5, 23, 2.4), 'gray_concrete')
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[0] - 37) - 34, np.abs(p[2] - cz) - 24), np.abs(p[1]) - 1), 'polished_blackstone')
    k.room((6, 1, cz - 21, 68, 7, cz + 21), floor='spruce_planks', wall=BOARD, roof='stripped_spruce_wood')
    # two brackets and the axle between them, with a knob at each end
    for x in (12, 62):
        k.lay(lambda p, x=x: np.maximum(np.maximum(np.abs(p[0] - x) - 1.6, np.abs(p[2] - cz) - (19 - (p[1] - 8) * 0.5)), np.maximum(8 - p[1], p[1] - 37)), 'gray_concrete')
        k.lay(lambda p, x=x: np.maximum(np.maximum(np.abs(p[0] - x) - 2.4, np.abs(np.abs(p[2] - cz) - (19 - (p[1] - 8) * 0.5)) - 1.1), np.maximum(8 - p[1], p[1] - 37)), STEEL)
    k.lay(lambda p: bar(p, (6, cy, cz), (69, cy, cz), 5.2), STEEL)
    for x, s in ((4, -1), (70, 1)):
        k.lay(lambda p, x=x: np.maximum(np.hypot(p[1] - cy, p[2] - cz) - 9.4 - 0.8 * (np.cos(np.arctan2(p[1] - cy, p[2] - cz) * 18) > 0), np.abs(p[0] - x) - 3.4), 'gray_concrete')
        k.lay(lambda p, x=x + s * 3: np.maximum(np.hypot(p[1] - cy, p[2] - cz) - 5.5, np.abs(p[0] - x) - 1.4), STEEL)
    # the cards
    angles = [80 + i * 14.3 for i in range(22)]
    sheets = []
    for i, a in enumerate(angles):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        red = i == 16
        tab = x0 + 3 + (i * 7) % 33

        def rule(p, ca=ca, sa=sa, tab=tab):
            out, off = (p[1] - cy) * sa + (p[2] - cz) * ca, (p[1] - cy) * ca - (p[2] - cz) * sa
            card = np.maximum(np.maximum(5 - out, out - 22.6), np.maximum(x0 - p[0], p[0] - x1))
            ear = np.maximum(np.maximum(21 - out, out - 25.6), np.abs(p[0] - tab) - 3.4)
            return np.maximum(np.minimum(card, ear), np.abs(off) - 0.82)
        skin = (STAMP if red else (PAPER, BOARD, PAPER2, 'quartz_block')[i % 4])
        sheets.append(k.lay(rule, skin))
    # what is written on the one that lies open
    ca, sa = math.cos(math.radians(angles[0])), math.sin(math.radians(angles[0]))
    name = words('NO. 43', BLACK)
    for x in range(x0, x1 + 1):
        for y in range(cy + 6, cy + 24):
            z = next((z for z in range(D - 1, 0, -1) if sheets[0].has(x, y, z)), None)
            if z is None:
                continue
            v = y - cy - 6
            what = WHITE
            if v == 14:
                what = RED
            elif v % 3 == 2:
                what = LINE
            if 6 <= v <= 11 and x < x0 + 27:
                what = name(x - x0 - 13.5 + 0.0, v - 6 + 0.01) or what
            if x > x1 - 11 and 2 < v < 13:
                what = BLACK if x in (x1 - 10, x1) or v in (3, 12) else 'light_gray_concrete' if math.hypot(x - x1 + 5, v - 9) < 2.4 or v < 6 and abs(x - x1 + 5) < 4 else WHITE
            k.set(x, y, z, what)
    for v, seed in ((0, 1), (3, 5)):
        for x in range(x0 + 2, x0 + 27):
            y = cy + 6 + v
            z = next((z for z in range(D - 1, 0, -1) if sheets[0].has(x, y, z)), None)
            if z and math.sin(x * 1.9 + seed) + math.sin(x * 0.7 + seed * 2.3) > -0.9:
                k.set(x, y, z, 'blue_concrete')
    # numbers on the ears
    for i, a in enumerate(angles[1:], 1):
        if i == 16:
            continue
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        tab = x0 + 3 + (i * 7) % 33
        for x in range(tab - 2, tab + 3):
            if (x * 3 + i) % 4 and not k.empty(x, round(cy + sa * 24.6), round(cz + ca * 24.6)):
                k.set(x, round(cy + sa * 24.6), round(cz + ca * 24.6), BLACK)
    # the axle is hollow: up from the hall into it, out of it between the cards
    fy = cy - 2
    k.room(lambda p: np.maximum(bar(p, (4, cy, cz), (70, cy, cz), 3.4), fy - 0.5 - p[1]), floor='polished_andesite')
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[1] - fy + 1) - 0.4, np.abs(p[2] - cz) - 2.4), np.maximum(5 - p[0], p[0] - 69)), 'polished_andesite', soft=True)
    lx = 8
    for y in range(8, fy):
        for x, z in ((lx - 1, cz - 2), (lx, cz - 3), (lx, cz - 1)):
            k.soft(x, y, z, 'polished_andesite')
    k.fill(lx + 1, 1, cz - 2, lx + 1, fy - 1, cz - 2, 'stripped_dark_oak_log[axis=y]').air(lx, 1, cz - 2, lx, fy + 2, cz - 2).rungs(lx, cz - 2, 1, fy - 1, 'west', 'stripped_dark_oak_log[axis=y]')
    for x in range(12, 66, 9):
        k.set(x, cy + 2, cz, 'light[level=13]')

    def between(i, x, wide=1.3, to=14):
        """A way from the axle out between card i and the one after it."""
        a = math.radians((angles[i] + angles[i + 1]) / 2)
        ca, sa = math.cos(a), math.sin(a)
        k.cut(lambda p: np.maximum(np.maximum(np.abs(p[0] - x) - wide, np.abs((p[1] - cy) * ca - (p[2] - cz) * sa) - 1.8), np.maximum(3 - ((p[1] - cy) * sa + (p[2] - cz) * ca), ((p[1] - cy) * sa + (p[2] - cz) * ca) - to)))
        lay_ = math.cos(math.radians(angles[i])) > 0
        low = angles[i] if lay_ else angles[i + 1]
        for r in np.arange(3.5, to, 0.5):
            z = round(cz + r * math.cos(math.radians(low)))
            y = round(cy + r * math.sin(math.radians(low)))
            y = min(max(y, fy - 1 - int(r / 2)), fy - 1 + int(r / 2)) if r < 8 else y
            for q in range(round(x - wide), round(x + wide) + 1):
                if k.empty(q, y, z):
                    k.set(q, y, z, BOARD)
                for j in (1, 2):
                    if not k.empty(q, y + j, z) and r < 10:
                        k.set(q, y + j, z, 'air')

    def on(i, x, r):
        """The place on top of a card that lies nearly flat, r away from the axle."""
        z = round(cz + r * math.cos(math.radians(angles[i])))
        y = max(y for y in range(H) if sheets[i].has(x, y, z))
        return x, y + 1, z
    for i, x in ((20, 28), (19, 48), (18, 24), (5, 50), (6, 26), (7, 44)):
        between(i, x)
    # front bunks and a table on the one that lies open under the sky
    for i, spots in ((19, ((22, 'red'), (26, 'white'), (30, 'gray'))), (20, ((44, 'white'), (48, 'light_gray')))):
        for x, colour in spots:
            k.bed(*on(i, x, 18), 'east', colour)
            q = on(i, x + 2, 18)
            k.set(*q, 'barrel[facing=up]').set(q[0], q[1] + 1, q[2], 'white_candle[candles=2,lit=true]')
    q = on(21, 36, 17)
    k.table(q[0], q[1], q[2], 4, 1, 'birch', things=(None, 'white_candle[candles=3,lit=true]', 'cake', None))
    for x in (36, 38):
        w = on(21, x, 19)
        k.chair(*w, 'south', 'birch_stairs')
    k.fill(40, fy + 3, cz + 4, 42, cy + 6, cz + 5, 'air')
    # from the axle on to the open one
    k.cut(lambda p: np.maximum(np.maximum(np.abs(p[0] - 52) - 1.3, np.abs(p[1] - fy - 1) - 1.2), np.maximum(cz - p[2], p[2] - cz - 9)))
    for z in range(cz + 3, cz + 10):
        for x in (51, 52, 53):
            y = max([y for y in range(fy - 1, H) if sheets[21].has(x, y, z)] or [fy - 1])
            step = min(y, fy - 1 + (z - cz - 2))
            k.set(x, step, z, BOARD).air(x, step + 1, z, x, step + 3, z)
    # back bunks
    for i, spots in ((6, ((36, 'gray'), (40, 'white'))), (7, ((24, 'red'), (30, 'white')))):
        for x, colour in spots:
            q = on(i + 1, x, 18)
            k.bed(*q, 'east', colour)
            q = on(i + 1, x + 2, 18)
            k.set(*q, 'barrel[facing=up]').set(q[0], q[1] + 1, q[2], 'lantern')
    # up between the first cards to the ridge
    k.air(33, fy, cz - 3, 33, 58, cz - 3).fill(33, fy, cz - 4, 33, 57, cz - 4, BOARD).rungs(33, cz - 3, fy, 57, 'south', BOARD).air(32, fy, cz - 2, 34, fy + 2, cz - 2)
    # the red one: down a stair that was cut into the cards by hand
    k.flight(36, fy - 11, cz + 14, 'north', 11, 2, 'spruce_stairs', head=3)
    k.air(36, fy, cz + 2, 37, fy + 2, cz + 4).fill(36, fy - 1, cz + 2, 37, fy - 1, cz + 3, BOARD)
    for x in range(33, 42):
        for z in range(cz + 15, cz + 18):
            if k.empty(x, fy - 12, z):
                k.set(x, fy - 12, z, STAMP)
            for y in range(fy - 11, fy - 8):
                if k.says(x, y, z) and not sheets[16].has(x, y, z):
                    k.set(x, y, z, 'air')
    k.loot(40, fy - 11, cz + 16, 'west').set(33, fy - 11, cz + 16, 'lantern')
    k.note(35, fy - 11, cz + 17, 'Card 22', 'Blank. Red. We did not order red.', 'It has been in the wheel since before the first name. If the hand gets as far as this one it will have to write something.', facing='north')
    # the hall
    k.pierce(37, 1, cz + 20, 'south', w=3, h=4, far=8, trim='polished_andesite').pierce(67, 1, cz, 'east', w=3, h=4, far=8, trim='polished_andesite')
    for x in (16, 26, 48, 58):
        k.pierce(x, 3, cz + 20, 'south', w=5, h=2, glass='glass', far=8, trim='polished_andesite')
        k.pierce(x, 3, cz - 20, 'north', w=5, h=2, glass='glass', far=8, trim='polished_andesite')
    for x in (16, 28, 46, 58):
        for z in (cz - 13, cz, cz + 13):
            k.fill(x, 1, z, x, 7, z, 'stripped_spruce_log[axis=y]')
            for ox, oz in DIRS.values():
                k.soft(x + ox, 7, z + oz, 'spruce_planks')
    n = 0
    for z in (cz - 9, cz - 4, cz + 5, cz + 10):
        for x in (24, 32, 40, 52):
            n += 1
            if n > 15:
                break
            k.table(x, 1, z, 1, 2, 'birch', things=('white_carpet' if n < 15 else 'red_carpet', None)).chair(x + 1, 1, z, 'east', 'birch_stairs')
    k.fill(6, 2, cz + 4, 6, 6, cz + 16, BLACK).fill(6, 1, cz + 4, 6, 1, cz + 16, 'stripped_spruce_log[axis=z]')
    for i in range(14):
        z = cz + 15 - i
        if i % 5 < 4:
            k.fill(6, 3, z, 6, 5, z, WHITE) if i % 2 == 0 else None
    k.table(10, 1, cz + 8, 2, 4, 'spruce', things=('white_candle[candles=2,lit=true]', None, None, 'flower_pot')).chair(9, 1, cz + 10, 'west')
    k.note(13, 1, cz + 7, 'Roll Book', 'Roll called at eight. Present, all. Count: 14.', 'Roll called at eight. Present, all. Count: 15. We went down the list twice and could not find who. All the names are in the same hand.', facing='east')
    k.loot(66, 1, cz - 18, 'west', kind='barrel').set(66, 1, cz - 17, 'barrel[facing=up]').shelves(60, 1, cz - 20, 'south', 5, 4)
    for x in (12, 22, 37, 52, 64):
        for z in (cz - 14, cz + 1, cz + 15):
            if k.empty(x, 7, z) and k.block(x, 8, z):
                k.set(x, 7, z, HANGING)
    squared(k, 1.4)
    b = last(k)
    pockets(k, BOARD)
    return b


# the stone yard


PIPS = {0: (), 1: ((0, 0),), 2: ((-1, -1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)), 4: ((-1, -1), (1, 1), (-1, 1), (1, -1)), 5: ((-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)), 6: ((-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)),
        7: ((-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1), (0, 0))}


def stone_yard(c):
    W, H, D = 106, 50, 66
    b = c.build('numbered_stone_yard', (W, H, D), 'the yard where every stone got its number before it was allowed to lie anywhere. They are dominoes, each a third larger than the one before, and somebody has touched the '
                'smallest. Six have gone over and lean on each other, so one can walk up them. The last one stands and has a seven on it, and there is no seven')
    k = Deep(b)
    cz = 30
    high = [6.5, 8.5, 11.0, 14.5, 19.0, 25.0, 33.0, 44.0]
    size = [(h, h / 2, max(2.0, h / 5)) for h in high]
    gaps = [q * high[i] + size[i + 1][2] for i, q in enumerate((0.55, 0.55, 0.55, 0.56, 0.62, 0.72))]
    at_x = [24 + sum(gaps[i:]) for i in range(6)] + [24.0, 6.0]
    # how far over each has gone before it met the next
    lean = [0.0] * 8
    for i in range(5, -1, -1):
        h, t2, a2 = high[i], size[i + 1][2], math.radians(lean[i + 1])
        for a in np.arange(5, 86, 0.5):
            r = math.radians(a)
            if h * math.sin(r) >= gaps[i] + h * math.cos(r) * math.tan(a2) - t2 / math.cos(a2):
                break
        lean[i] = float(a)
    faces = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 6), (6, 7))
    stones = []
    for i, ((h, w, t), x, (low, up)) in enumerate(zip(size, at_x, faces)):
        pose = Pose((x, 0.2, cz), 90, 0, -lean[i])
        rule = lambda p: box((pose(p)[0], pose(p)[1] - h / 2, pose(p)[2] + t / 2), w / 2, h / 2, t / 2, min(1.2, t / 4))
        pr = max(0.8, w / 9.2)

        def skin(x, y, z, h=h, w=w, t=t, pose=pose, low=low, up=up, pr=pr):
            u, v, d = pose((x, y, z))
            if not (d > -1.2 or d < -t + 1.2):
                return 'polished_blackstone'
            if abs(v - h / 2) < max(0.55, h / 60) and abs(u) < w / 2 - w / 8:
                return CHALK
            for n, mid_ in ((low, h * 0.25), (up, h * 0.75)):
                for a, b_ in PIPS[n]:
                    if math.hypot(u - a * w * 0.27, v - mid_ - b_ * h * 0.135) < pr:
                        return STAMP if n == 7 and (a, b_) == (0, 0) else CHALK
            return BLACK
        stones.append(k.lay(lambda p: np.maximum(rule(p), -p[1] - 0.45), skin))
        on_ground(k, words(str(37 + i) if i < 7 else '43', RED if i == 7 else WHITE), round(x + (t / 2 if i > 5 else -h / 3)), round(cz + w / 2 + 9), 'south')
    # the last two are hollow. Their pips are windows
    for n, (x0, x1, z0, z1), floors in ((6, (26, 29, 24, 36), (0, 7, 13, 20, 27)), (7, (8, 13, 21, 39), (0, 8, 15, 25, 32))):
        h, w, t = size[n]
        for y, up_ in zip(floors, floors[1:] + (round(h) - 2,)):
            if n == 7 and y == 15:
                up_ = 22
            k.room((x0, y + 1, z0, x1, up_ - 1, z1), within=stones[n], floor=BOARD)
        pr = w / 9.2 - 0.3
        for half_, mid_ in zip(faces[n], (h * 0.25, h * 0.75)):
            for a, b_ in PIPS[half_]:
                if half_ == 7 and (a, b_) == (0, 0):
                    continue
                mz, my = cz + a * w * 0.27, mid_ + b_ * h * 0.135
                for z in range(int(mz - pr) - 1, int(mz + pr) + 2):
                    for y in range(int(my - pr) - 1, int(my + pr) + 2):
                        if math.hypot(z - mz, y - my) < pr:
                            for xa, out in ((x1 + 1, 1), (x0 - 1, -1)):
                                line = [x for x in range(xa, xa + 4 * out, out) if not k.empty(x, y, z)]
                                if line and k.empty(xa - out, y, z):
                                    for x in line:
                                        k.set(x, y, z, 'air')
                                    k.set(line[-1], y, z, 'white_stained_glass')
    # up in the seventh, from the ground of it to the top
    k.fill(26, 1, 35, 26, 27, 35, 'stripped_spruce_log[axis=y]').rungs(27, 35, 1, 27, 'east', 'stripped_spruce_log[axis=y]').air(27, 28, 35, 27, 30, 35)
    # in over the back of the sixth
    k.air(29, 21, cz - 1, 38, 25, cz + 1).fill(30, 20, cz - 1, 36, 20, cz + 1, 'spruce_planks')
    # boards where the step from one stone to the next is too high
    for z in (cz - 1, cz, cz + 1):
        tops = {x: next((y for y in range(30, 0, -1) if not k.empty(x, y, z)), 0) for x in range(36, 104)}
        want = dict(tops)
        for _ in range(12):
            for x in range(36, 103):
                want[x], want[x + 1] = max(want[x], want[x + 1] - 1), max(want[x + 1], want[x] - 1)
        for x, y in want.items():
            for q in range(tops[x] + 1, y + 1):
                k.set(x, q, z, 'spruce_planks')
    # and out again through a pip, along a plank to the eighth
    pz = round(cz - 0.27 * size[6][1])
    k.air(23, 28, pz - 1, 26, 31, pz + 1).fill(24, 27, pz - 1, 25, 27, pz + 1, BOARD)
    k.trail([(26, 28, pz), (23, 28, pz), (15, 26, pz - 1), (12, 26, pz - 1)], 1.9, 'spruce_slab', full='spruce_planks', clear=3)
    k.fill(8, 26, 38, 8, 32, 38, 'stripped_spruce_log[axis=y]').rungs(9, 38, 26, 32, 'east', 'stripped_spruce_log[axis=y]').air(9, 33, 38, 9, 35, 38)
    # the ground floor of the eighth, which has nothing to do with the rest of it
    k.pierce(8, 1, cz, 'west', w=3, h=3, far=5, trim=CHALK)
    k.fill(13, 1, 22, 13, 15, 22, 'stripped_spruce_log[axis=y]').rungs(12, 22, 1, 15, 'west', 'stripped_spruce_log[axis=y]').air(12, 16, 22, 12, 18, 22)
    k.bed(10, 1, 38, 'south', 'gray').bed(12, 1, 38, 'south', 'white').set(11, 1, 39, 'barrel[facing=up]').set(11, 2, 39, 'lantern').set(13, 1, 26, 'crafting_table').set(13, 1, 27, 'smoker[facing=west,lit=true]').set(13, 1, 28, 'barrel[facing=up]')
    k.table(10, 9, 32, 2, 4, 'spruce', things=('white_candle[candles=3,lit=true]', None, None, None, None, None, 'flower_pot')).chair(9, 9, 33, 'west').chair(12, 9, 34, 'east')
    k.loot(9, 16, 38, 'north', kind='barrel').set(10, 16, 38, 'barrel[facing=up]').shelves(8, 16, 28, 'east', 5, 3)
    k.note(11, 16, 34, 'Stair', 'It goes to six and stops. There is something over us. We hear it being counted.', facing='west')
    for x, y, z in ((10, 7, cz), (10, 14, cz), (10, 21, cz), (10, 31, cz + 4), (10, 41, cz - 5), (10, 41, cz + 5), (28, 6, cz), (28, 12, cz), (28, 19, cz), (28, 26, cz + 3), (28, 30, cz + 3)):
        if k.empty(x, y, z) and k.block(x, y + 1, z):
            k.set(x, y, z, HANGING)
    k.loot(13, 33, cz, 'west').set(13, 33, cz - 1, 'red_candle[candles=4,lit=true]').set(13, 33, cz + 1, 'red_candle[candles=3,lit=true]')
    k.note(11, 33, cz + 3, 'Seven', 'A set goes from nought to six. We have the box. It says so on the box.', 'This one came with the others. It was the first thing we painted and the paint on this one spot has never dried.', facing='north')
    k.bed(28, 21, 25, 'north', 'red').set(27, 21, 25, 'barrel[facing=up]').set(27, 22, 25, 'white_candle[candles=2,lit=true]').set(28, 21, 36, 'barrel[facing=up]')
    # the yard: the ledger, pots of paint and the outline of the one that has not come yet
    k.note(at_x[0] + 2, 1, cz + 6, 'Yard Ledger', 'Stone 41. Stone 42. Stone 43. Stone 43. We painted the second one over and it came up through the paint.', 'We have stopped numbering. There are still numbers going on.', facing='east')
    for x, z, what in ((18, 48, 'cauldron'), (20, 49, 'water_cauldron[level=3]'), (17, 50, 'white_concrete_powder'), (18, 51, 'white_concrete_powder'), (21, 47, 'red_concrete_powder')):
        k.set(x, 1, z, what)
    k.bench(19, 1, 53, 'north', 3)
    for x in range(34, 100):
        for z in (cz - 13, cz + 13):
            if x % 7 == 0:
                k.fill(x, 1, z, x, 2, z, 'birch_fence')
            elif x % 7 != 3:
                k.set(x, 1, z, 'birch_fence')
    squared(k, 2.2)
    return last(k)


# the subject


def the_count(c):
    W, H, D = 106, 70, 58
    b = c.build('numbered_the_count', (W, H, D), 'the subject: the count itself, as it was found. Four strokes and one across, in chalk, on a board as large as a street. One can walk up the stroke that goes across '
                'and into each of the others. Everything that was counted before has been wiped off, and somebody has begun the next stroke and left the chalk standing on it')
    k = Deep(b)
    zb, zf = 13, 17
    X, Y, Z = k.places
    # the board with what was wiped off it
    ghosts = {}
    rng = k.rng
    for _ in range(46):
        gx, gy, s_ = rng.randint(8, 92), rng.randint(9, 58), rng.choice((3, 4, 5))
        for i in range(4):
            for j in range(s_ + 1):
                ghosts[gx + i * 2, gy + j] = 1
        for j in range(8):
            ghosts[gx - 1 + j, gy + (j * s_) // 7] = 1

    def slate(x, y, z):
        w = waves(x * 0.7, y * 1.4, 2, 3.4)
        if (x, y) in ghosts:
            return 'gray_concrete' if w < 0.45 else 'gray_concrete_powder'
        return 'gray_concrete_powder' if w > 0.72 else 'black_concrete_powder' if w > 0.3 else 'polished_blackstone' if w < -0.75 else BLACK
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[0] - 52) - 47, np.abs(p[1] - 34) - 28), np.abs(p[2] - 15) - 2), slate)
    k.write(k.body(lambda p: np.maximum(np.maximum(np.abs(p[0] - 52) - 46, np.abs(p[1] - 34) - 27), np.abs(p[2] - 14) - 1)).m, 'stripped_spruce_wood')
    frame = lambda p: np.maximum(np.maximum(np.maximum(np.abs(p[0] - 52) - 50, np.abs(p[1] - 34) - 31), np.abs(p[2] - 15) - 3), np.minimum(46 - np.abs(p[0] - 52), 27 - np.abs(p[1] - 34)))
    k.lay(frame, {'stripped_oak_wood': 4, BOARD: 1})
    for x in (6, 34, 70, 98):
        k.lay(lambda p, x=x: join(np.maximum(np.maximum(np.abs(p[0] - x) - 1.4, np.abs(p[2] - 11) - 1.4), np.maximum(p[1] - 64, -p[1] - 1)), rod(p, (x, 40, 10), (x, 0, 2), 1.2)), 'stripped_oak_wood')
    # the tray at the foot of it
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[0] - 52) - 50, np.abs(p[1] - 2) - 2.2), np.abs(p[2] - 21) - 5.4), {'stripped_oak_wood': 4, BOARD: 1})
    # the strokes
    dust = {CHALK: 5, 'calcite': 2, WHITE: 2}
    posts = ((15, 60, 0.5), (29, 57, -0.8), (43, 61, 0.3), (57, 58, 1.1))
    strokes = []
    for i, (x, top, tilt) in enumerate(posts):
        rough = lambda p, i=i: 0.7 * np.sin(p[1] * 0.9 + i * 2) * np.cos(p[2] * 1.3 + p[1] * 0.4) + 0.5 * np.sin(p[1] * 0.31 + i)
        strokes.append(k.lay(lambda p, x=x, top=top, tilt=tilt, rough=rough: np.maximum(np.maximum(np.abs(p[0] - x - tilt * np.sin(p[1] * 0.07)) - 3.9 + rough(p), np.abs(p[2] - 20.4) - 4.2 + 0.4 * rough(p)), np.maximum(p[1] - top + np.abs(np.sin(p[0] * 1.7)) * 1.6, 3.5 - p[1])), dust))
    # the one across, from the ground to nearly the top
    slope = 0.47
    line = lambda x: 3.0 + (x - 3) * slope
    across = k.lay(lambda p: np.maximum(np.maximum(np.abs(p[1] - line(p[0]) + 3.2) - 3.4 + 0.5 * np.sin(p[0] * 0.8) * np.cos(p[2]), np.abs(p[2] - 27.4) - 4.0 + 0.4 * np.sin(p[0] * 1.3 + p[1])), np.maximum(np.maximum(2 - p[0], p[0] - 78), -p[1] - 0.4)), dust)
    k.trail([(3, 1, 27), (3 + 1 / slope, 1.5, 27), (77, 1 + round((77 - 3) * slope * 2) / 2, 27)], 4.2, 'diorite_slab', full=CHALK, under=CHALK, deep=1, clear=4)
    level = lambda x: 1 + (x - 3) * slope
    # each of the four has a door where the one across goes by, and in it as many things as it stands for
    for n, (x, top, _) in enumerate(posts, 1):
        y = round(level(x))
        body = strokes[n - 1].deep(1)
        k.air(x - 1, y, 21, x, y + 2, 25)
        k.room((x - 2, y, 15, x + 2, min(top - 4, y + 7), 23), within=Body(body.m | k.body(lambda p: np.maximum(np.maximum(np.abs(p[0] - x) - 2.4, np.abs(p[2] - 17) - 2.4), np.abs(p[1] - y - 3) - 4)).m), floor=BOARD, wall=None)
        k.fill(x - 1, y - 1, 23, x, y - 1, 25, BOARD)
        if n == 1:
            k.chair(x + 1, y, 17, 'east').set(x - 2, y, 16, 'lantern')
        elif n == 2:
            k.bed(x - 2, y, 17, 'north', 'white').bed(x + 2, y, 17, 'north', 'gray').set(x, y, 15, 'barrel[facing=up]').set(x, y + 1, 15, 'lantern')
        elif n == 3:
            k.set(x - 2, y, 16, 'barrel[facing=up]').set(x - 2, y, 17, 'barrel[facing=up]').loot(x - 2, y, 18, 'east', kind='barrel').set(x + 2, y, 16, 'lantern')
        else:
            for q in range(4):
                k.set(x - 2 + q + (q > 1), y, 15, 'white_candle[candles=%d,lit=true]' % (q + 1))
        # and a ladder to the top of it
        lx, lz = x + 2, 20
        k.fill(lx + 1, y, lz, lx + 1, top - 3, lz, CHALK).air(lx, y, lz, lx, top + 3, lz).rungs(lx, lz, y, top - 4, 'west', CHALK)
        for q in range(x - 3, x + 4):
            for z in range(17, 25):
                if (q, z) != (lx, lz) and strokes[n - 1].has(q, top - 8, z):
                    k.set(q, top - 4, z, CHALK).air(q, top - 3, z, q, top + 2, z)
        k.set(x - 1, y + 5, 19, 'light[level=12]')
    # the sixth: begun, with the chalk still on it
    sx = 87
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[0] - sx) - 3.7 + 0.8 * np.sin(p[1] * 1.1) * np.cos(p[2] * 1.2), np.abs(p[2] - 20.4) - 4), np.maximum(p[1] - 17 + 1.4 * np.abs(np.sin(p[0] * 1.3)), 3.5 - p[1])), dust)
    a, e = (sx + 0.5, 15, 22), (sx + 10.5, 49, 22)
    stick = k.lay(lambda p: join(bar(p, a, e, 4.6), rod(p, (sx - 0.5, 13, 21.6), a, 2.6, 4.4)), {WHITE: 5, CHALK: 2})
    fy = 41
    hollow = k.room(lambda p: np.maximum(bar(p, a, tuple(q - d * 0.04 for q, d in zip(e, (10, 34, 0))), 3.1), np.abs(p[1] - fy - 3) - 2.6), floor=BOARD)
    # an underline that runs from the end of the one across to the stick: a ledge two steps deep
    ey = round(level(77))
    k.fill(76, ey - 1, 18, sx + 7, ey - 1, 19, CHALK).fill(76, ey - 2, 18, sx + 6, ey - 2, 18, CHALK)
    k.fill(74, ey - 1, 20, 77, ey - 1, 25, CHALK).air(74, ey, 18, 77, ey + 3, 25)
    k.air(76, ey, 18, sx + 7, ey + 2, 19)
    for x in range(sx + 3, sx + 9):
        for z in range(18, 23):
            k.air(x, fy, z, x, fy + 2, z) if stick.has(x, fy, z) and z < 21 else None
    k.trail([(sx + 3, ey, 18.5), (sx + 5, (ey + fy) / 2, 18.5), (sx + 7, fy, 19), (sx + 8, fy, 21)], 1.9, 'diorite_slab', full=CHALK, clear=3)
    k.loot(sx + 9, fy, 23, 'north').set(sx + 7, fy, 23, 'white_candle[candles=4,lit=true]')
    k.note(sx + 9, fy, 21, 'The Next One', 'Somebody has put the chalk down in the middle of a stroke. The chalk is warm.', 'It is a long way up for anybody. The strokes were fifty yards high when we came. We had not thought about the hand.', facing='west')
    # the duster, which is the camp
    k.lay(lambda p: box((p[0] - 72, p[1] - 3, p[2] - 45), 13, 3.6, 6.4, 1.2), {'light_blue_wool': 2, 'light_gray_wool': 3, 'white_wool': 1})
    k.lay(lambda p: box((p[0] - 72, p[1] - 8, p[2] - 45), 13, 2.2, 6.4, 1.6), 'stripped_oak_wood')
    k.lay(lambda p: box((p[0] - 72, p[1] - 11.4, p[2] - 45), 8, 1.6, 2.4, 1.2), 'stripped_oak_wood')
    k.room((61, 1, 40, 83, 5, 50), floor='spruce_planks', wall=None)
    k.pierce(72, 1, 50, 'south', w=3, h=3, far=4).pierce(83, 1, 45, 'east', w=1, h=3, far=4)
    k.bed(63, 1, 41, 'west', 'light_blue').bed(63, 1, 43, 'west', 'white').set(62, 1, 42, 'barrel[facing=up]').set(62, 2, 42, 'lantern').table(66, 1, 47, 3, 2, 'spruce', things=(None, 'white_candle[candles=2,lit=true]', None, 'flower_pot')).chair(67, 1, 46, 'north').chair(67, 1, 49, 'south')
    k.set(79, 1, 41, 'crafting_table').set(80, 1, 41, 'smoker[facing=south,lit=true]').loot(82, 1, 41, 'west', kind='barrel').set(81, 1, 41, 'barrel[facing=up]').shelves(69, 1, 40, 'south', 4, 3)
    for x in (66, 72, 78):
        k.set(x, 5, 45, HANGING)
    k.note(76, 1, 49, 'Subject Record', 'Copy E-5. Subject: the count of D-5. Last figure not recorded.', 'There is one more stroke than the number of times anybody has drawn one. We drew one, to check. There are two more.',
           'The fourth stroke will not stay put. It moves whenever nobody is looking at it and it is never where we left it.', facing='north')
    # dust under every stroke
    for x, _, _ in posts + ((sx, 0, 0),):
        k.lay(lambda p, x=x: np.maximum(ball((p[0] - x, p[1] - 0.6, p[2] - 30), 6.5, 2.4 if x != 15 else 1.6, 4.5) + 0.5 * np.sin(p[0] * 1.3), 0.5 - p[1]) + 60 * (np.abs(p[2] - 27.4) < 4.4) * (np.abs(p[1] - line(p[0]) + 1) < 6), {'white_concrete_powder': 1}, soft=True)
    for (x, y, z), role in list(k.b.grid.items()):
        if role != 'air' and k.says(x, y, z) == 'white_concrete_powder' and y > 0 and not k.block(x, y - 1, z):
            k.set(x, y, z, CHALK)
    k.zone('subject', 40, round(level(43)), 25, 47, round(level(43)) + 5, 30)
    fives(k, 8, 45, 15, 5)
    fives(k, 8, 38, 20, 4)
    squared(k, 3.0)
    return last(k)


# the thin point


def counter_hole(c):
    W, H, D = 88, 66, 82
    b = c.build('numbered_counter_hole', (W, H, D), 'the case the counter was kept in, open, as large as a market place. Its shape is pressed into the velvet down to the ground, with the button in. The lid says to press once. '
                'Next to the first shape a second one has begun, smaller and not deep yet, and the way to what is hidden goes up behind the lining of the lid, to the O')
    k = Deep(b)
    cx, cz, top = 43, 45, 11
    hide, brass, velvet, seam = {'brown_terracotta': 12, 'granite': 1}, 'waxed_copper_block', 'blue_wool', 'blue_terracotta'
    X, Y, Z = k.places
    # the case
    k.lay(lambda p: box((p[0] - cx, p[1] - 5, p[2] - cz), 39, 8.6, 25, 2.6), hide)
    k.cut(lambda p: np.maximum(np.maximum(np.abs(p[0] - cx) - 35.4, np.abs(p[2] - cz) - 21.4), 1 - p[1]))
    puff = lambda x, z: 0.55 * abs(math.sin((x + z) * math.pi / 9) * math.sin((x - z) * math.pi / 9))
    for x in range(cx - 35, cx + 36):
        for z in range(cz - 21, cz + 22):
            hems = (x + z) % 9 == 0 or (x - z) % 9 == 0
            k.fill(x, 1, z, x, top, z, velvet).set(x, top, z, seam if hems else velvet)
            if hems and (x + z) % 9 == 0 and (x - z) % 9 == 0:
                k.set(x, top, z, 'gold_block')
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.paint(k.body(lambda p: np.maximum(box((p[0] - cx, p[1] - 5, p[2] - cz), 39.6, 9.2, 25.6, 2.8), np.maximum(33 - sx * (p[0] - cx), 19 - sz * (p[2] - cz)))), 'up', lambda x, y, z: brass if y > 11 else None)
            k.lay(lambda p: np.maximum(np.maximum(box((p[0] - cx, p[1] - 5, p[2] - cz), 39.7, 9.4, 25.7, 2.6), -box((p[0] - cx, p[1] - 5, p[2] - cz), 38.8, 8.5, 24.8, 2.6)), np.maximum(np.maximum(34 - sx * (p[0] - cx), 20 - sz * (p[2] - cz)), 0.5 - p[1])), brass)
    # two catches and the handle on the front
    for x in (cx - 20, cx + 20):
        k.lay(lambda p, x=x: box((p[0] - x, p[1] - 10, p[2] - 70.6), 3.4, 4.4, 1.2, 0.5), brass)
        k.lay(lambda p, x=x: box((p[0] - x, p[1] - 8, p[2] - 72.4), 1.6, 2.4, 1.0, 0.4), STEEL)
    k.lay(lambda p: string(p, [(cx + 7, 9, 70), (cx + 7, 8, 74), (cx + 15, 7, 75), (cx + 15, 7, 75)], 1.0), 'polished_blackstone')
    # the shape of the counter
    def shape(x, z, mx, mz, q):
        u, v = (x - mx) / q, (z - mz) / q
        body = np.hypot(u, v) - 13
        knob = np.maximum(np.abs(v) - 2.8, np.abs(u - 15) - 3.8)
        neck = np.maximum(np.abs(u) - 4.2, np.abs(v + 13.4) - 2.2)
        loop = np.maximum(np.hypot(u, v - 17) - 6.6, 3.1 - np.hypot(u, v - 17))
        return np.minimum(np.minimum(body, knob), np.minimum(neck, loop)) * q, np.maximum(np.abs(u) - 3.1, np.abs(v + 17) - 2.4) * q
    gx, gz = np.mgrid[0:W, 0:D].astype(float)
    mx, mz = 31, 42
    first, button = shape(gx, gz, mx, mz, 1.0)
    second, button2 = shape(gx, gz, 65, 43, 0.56)
    for x in range(W):
        for z in range(D):
            if first[x, z] <= 0:
                k.air(x, 2, z, x, top + 1, z).set(x, 1, z, seam if (x + z) % 2 or (x - z) % 5 else velvet)
            elif button[x, z] <= 0:
                k.air(x, 1, z, x, top + 1, z).set(x, 0, z, 'polished_blackstone')
            elif second[x, z] <= 0:
                k.air(x, top - 1, z, x, top + 1, z).set(x, top - 2, z, STAMP)
            elif button2[x, z] <= 0:
                k.air(x, top, z, x, top + 1, z).set(x, top - 1, z, STAMP)
    for x in range(1, W - 1):
        for z in range(1, D - 1):
            if min(first[x, z], button[x, z]) > 0 and min(first[x - 1:x + 2, z - 1:z + 2].min(), button[x - 1:x + 2, z - 1:z + 2].min()) <= 0:
                k.fill(x, 1, z, x, top, z, 'blue_concrete')
    # what its window said is pressed in backwards
    said = words('9998', 'light_blue_terracotta')
    for x in range(mx - 9, mx + 10):
        for z in range(mz - 4, mz + 5):
            edge = abs(x - mx) == 9 or abs(z - mz) == 4
            k.set(x, 1, z, 'light_gray_concrete' if edge else said(-(x - mx) + 0.01, mz + 2.5 - z) or 'blue_concrete')
    # the lid
    hinge = Pose((cx, 13.5, 19.5), 0, -7, 0)
    lid = k.lay(lambda p: box((hinge(p)[0], hinge(p)[1] - 22, hinge(p)[2] + 4.2), 39, 25, 4.6, 2.4), hide)
    k.cut(lambda p: np.maximum(np.maximum(np.abs(hinge(p)[0]) - 35.4, np.abs(hinge(p)[1] - 22) - 21.4), np.abs(hinge(p)[2]) - 1.3))
    lining = k.body(lambda p: np.maximum(np.maximum(np.abs(hinge(p)[0]) - 35.6, np.abs(hinge(p)[1] - 22) - 21.6), np.abs(hinge(p)[2] + 2.0) - 0.75))
    k.write(lining.m, lambda x, y, z: seam if (x + y) % 9 == 0 or (x - y) % 9 == 0 else velvet)
    press, once = words('PRESS', 'gold_block', 2), words('ONCE', 'gold_block', 2)
    k.paint(lining, 'south', lambda x, y, z: press(x - cx + 0.5, y - 42 + 0.5) or once(x - cx + 0.5, y - 28 + 0.5))
    for x in (cx - 26, cx, cx + 26):
        k.lay(lambda p, x=x: bar(p, (x - 5, 13.4, 19.6), (x + 5, 13.4, 19.6), 2.3), brass)
    for sx in (-1, 1):
        k.lay(lambda p, sx=sx: string(p, [(cx + sx * 37, 14, 60), (cx + sx * 37.4, 30, 38), (cx + sx * 37, 44, 17)], 0.7), 'polished_blackstone', soft=True)
        k.lay(lambda p, sx=sx: np.maximum(box((hinge(p)[0], hinge(p)[1] - 22, hinge(p)[2] + 4.2), 39.8, 25.8, 5.4, 2.4), np.maximum(34 - sx * hinge(p)[0], 41 - hinge(p)[1])), brass)
    # behind the lining
    hollow = k.room(lambda p: np.maximum(np.maximum(np.abs(hinge(p)[0]) - 34.4, np.abs(hinge(p)[1] - 14.5) - 14.0), np.abs(hinge(p)[2] + 5.0) - 2.2))
    for y in (13, 20, 27):
        for x in range(cx - 35, cx + 36):
            for z in range(4, 20):
                if hollow.has(x, y, z):
                    k.set(x, y, z, 'spruce_planks')
    for y0, y1, x in ((14, 20, 16), (21, 27, 10)):
        z = next(z for z in range(20, 4, -1) if hollow.has(x, y0, z) and hollow.has(x, y1, z)) - 1
        k.fill(x - 1, y0, z, x - 1, y1, z, 'stripped_spruce_log[axis=y]').rungs(x, z, y0, y1, 'east', 'stripped_spruce_log[axis=y]').air(x, y1 + 1, z, x, y1 + 3, z)
    # the tear one gets in by, and the O
    for x in range(cx + 20, cx + 25):
        for y in range(12, 18):
            if (x - cx - 22) ** 2 * 0.6 + (y - 14) ** 2 * 0.35 < 3.6:
                for z in range(14, 24):
                    if not k.empty(x, y, z) and (lining.has(x, y, z) or z > 16):
                        k.set(x, y, z, 'air')
    k.fill(cx + 21, 13, 17, cx + 23, 13, 19, 'spruce_planks')
    ox = cx - 13
    for x in range(ox, ox + 2):
        for y in range(30, 36):
            for z in range(4, 24):
                if lining.has(x, y, z):
                    k.set(x, y, z, 'air')
    zz = next(z for z in range(20, 4, -1) if hollow.has(ox + 6, 28, z))
    k.loot(ox + 6, 28, zz - 2, 'south').set(ox + 7, 28, zz - 2, 'lantern')
    k.note(ox + 4, 28, zz - 2, 'Behind the Lining', 'Whoever made this left room for one. It says so in gold.', 'When we came there was one shape. There are two now. The second is the size of a hand and it is getting on.', facing='south')
    for y, x in ((14, cx + 10), (14, cx - 20), (21, cx - 10), (21, cx + 14), (28, cx + 8)):
        z = next((z for z in range(20, 4, -1) if hollow.has(x, y, z)), None)
        if z:
            k.set(x, y, z - 1, 'lantern')
    k.bed(cx + 2, 14, 15, 'east', 'white') if k.empty(cx + 2, 14, 15) and k.empty(cx + 3, 14, 15) else None
    # ways in: through the front of it at the ring, and a stair up to the velvet
    k.air(mx - 1, 2, 62, mx + 1, 4, 72)
    for z in range(62, 72):
        for x in (mx - 1, mx, mx + 1):
            if k.block(x, 2, z) or z < 70:
                k.set(x, 1, z, 'spruce_planks')
    for y in (2, 3, 4):
        k.set(mx - 2, y, 71, 'spruce_log[axis=y]').set(mx + 2, y, 71, 'spruce_log[axis=y]')
    k.fill(mx - 2, 5, 71, mx + 2, 5, 71, 'spruce_log[axis=x]').fill(mx - 1, 0, 71, mx + 1, 0, 73, 'spruce_planks')
    k.flight(76, 1, 72, 'west', 13, 2, 'spruce_stairs', under='spruce_planks')
    k.fill(61, 13, 70, 63, 13, 73, 'spruce_planks').air(61, 14, 66, 63, 17, 73).fill(61, 13, 66, 63, 13, 70, 'spruce_planks').air(61, 12, 64, 63, 15, 65)
    k.fill(61, 12, 66, 63, 12, 66, 'spruce_planks').air(61, 13, 66, 63, 15, 66)
    # down into the first shape
    dx, dz = next((x, mz + 5) for x in range(mx - 14, mx) if first[x, mz + 5] <= 0)
    k.rungs(dx, dz, 2, top, 'east', 'blue_concrete')
    # a camp by the wall of the case
    k.loot(74, 1, 77, 'north', kind='barrel').set(75, 1, 77, 'barrel[facing=up]').set(75, 2, 77, 'lantern').bench(64, 1, 77, 'north', 3).set(68, 1, 77, 'campfire').bed(78, 1, 74, 'east', 'light_gray')
    k.note(mx + 9, 2, mz + 6, 'Hole', 'The counter is gone and the hole is its shape exactly. The button socket is deeper than the rest. Somebody pressed it as it came out.', 'The edges are clean. Nobody cut this. It was already the right size.', facing='west')
    k.zone('thin', mx - 7, 2, mz - 7, mx + 7, 6, mz + 7)
    squared(k, 0.8)
    b = last(k)
    pockets(k, velvet)
    return b


# the post


def sheep(k, x, z, yaw, q, text=None, y=0.0, ink=BLACK):
    """A sheep lying down with its number on its side. q is its size, one for about sixteen long."""
    pose = Pose((x, y, z), yaw, 0, 0)
    fleece = lambda p: join(*[ball(tuple(v - w * q for v, w in zip(pose(p), o)), r * q) for o, r in (((0, 4.2, 0), 4.6), ((0, 4.6, -4), 4.2), ((0, 4.4, 3.4), 4.3), ((-2.4, 4.0, -1), 3.7), ((2.4, 4.0, 1), 3.7), ((0, 6.6, -1), 3.4), ((0, 5.0, -7), 2.0))])
    k.lay(lambda p: np.maximum(fleece(p), -p[1] - 0.4), {'white_wool': 6, 'white_concrete_powder': 1}, soft=True)
    k.lay(lambda p: join(ball(tuple(v - w * q for v, w in zip(pose(p), (0, 6.2, 8.2))), 2.0 * q, 2.1 * q, 2.7 * q), rod(tuple(v - w * q for v, w in zip(pose(p), (0, 7.2, 7.4))), (-3.4 * q, -0.4 * q, 0), (3.4 * q, -0.4 * q, 0), 0.8 * q)), BLACK, soft=True)
    k.lay(lambda p: np.maximum(join(*[rod(tuple(v - w * q for v, w in zip(pose(p), (s * 2.6, 0.7, 4.6))), (0, 0, 0), (0, 0, 3.4 * q), 0.95 * q) for s in (-1, 1)]), -p[1] - 0.4), BLACK, soft=True)
    return k


def post(c):
    W, H, D = 88, 52, 66
    b = c.build('numbered_post', (W, H, D), 'the camp in this copy, behind a fence. They could not sleep, so they counted sheep, and this is the one that was over. It is in the middle of its jump and has been since. The beds are '
                'in its wool, the store and the bench too, and its number is the number of the one before it')
    k = Deep(b)
    fx, cz, oy = 42, 31, 24
    # the fence it is jumping over, with a number on every post
    for i, z in enumerate(range(5, 62, 8)):
        k.fill(fx - 1, 0, z - 1, fx + 1, 13 if abs(z - cz) > 9 else 12, z + 1, BOARD).fill(fx - 1, 14 if abs(z - cz) > 9 else 13, z, fx + 1, 14 if abs(z - cz) > 9 else 13, z, BOARD)
        k.show(words(str(39 + i)[-1], BLACK), fx + 1, 6, z, 'east')
    for y in (3, 9):
        k.fill(fx, y, 4, fx, y + 1, 62, BOARD).fill(fx + 1, y, 4, fx + 1, y, 62, BOARD)
    # the sheep: head to the west, fore legs over, hind legs just off the ground on the last of its spring
    pose = Pose((fx + 3, oy, cz), 90, 0, 14)
    hf = 34
    own = lambda p, o: tuple(v - w for v, w in zip(pose(p), o))
    lumps = (((0, 0, 0), 11.6), ((0, 0.6, -10), 10.6), ((0, 0.4, 9), 10.4), ((-4.5, 0, -4), 9.6), ((4.5, 0, 4), 9.6), ((0, 5.6, -5), 8.2), ((0, 5.8, 5), 8.0), ((0, 2, -17), 7.2), ((0, 3.2, 14.6), 7.4), ((-5, 3, 6), 7.4), ((5, 3, -8), 7.6))
    wool = lambda p: join(*[ball(own(p, o), r) for o, r in lumps])
    curl = lambda p: 0.8 * np.sin(p[0] * 1.1 + np.sin(p[2] * 0.7) * 1.4) * np.sin(p[1] * 1.0 + 0.6) * np.cos(p[2] * 1.05)
    body = k.lay(lambda p: wool(p) + curl(p), {'white_wool': 7, 'white_concrete_powder': 1, 'bone_block[axis=y]': 1})
    face = {BLACK: 5, 'black_wool': 1}
    head = k.lay(lambda p: join(ball(own(p, (0, 7.4, 23)), 5.0, 5.2, 6.8), ball(own(p, (0, 5.6, 28)), 3.6, 3.6, 4.0)), face)
    for s in (-1, 1):
        k.lay(lambda p, s=s: rod(own(p, (0, 0, 0)), (s * 4.4, 10.4, 20.6), (s * 10.8, 8.2, 19.4), 1.9, 1.2), face)
        k.lay(lambda p, s=s: ball(own(p, (s * 4.2, 8.8, 26)), 1.6), WHITE)
        k.lay(lambda p, s=s: ball(own(p, (s * 5.0, 8.6, 27)), 0.9), BLACK)
        k.lay(lambda p, s=s: join(rod(own(p, (0, 0, 0)), (s * 5, -7, 9), (s * 5, -11, 17.4), 2.1, 1.7), rod(own(p, (0, 0, 0)), (s * 5, -11, 17.4), (s * 5, -17, 14.6), 1.7, 1.5)), BLACK)
        k.lay(lambda p, s=s: join(rod(own(p, (0, 0, 0)), (s * 5, -6, -14), (s * 5, -12, -20.6), 2.3, 1.8), rod(own(p, (0, 0, 0)), (s * 5, -12, -20.6), (s * 5, -19, -26), 1.8, 1.5)), BLACK)
    k.lay(lambda p: ball(own(p, (0, 11.6, 19.6)), 5.0, 3.4, 4.0) + 0.7 * np.sin(p[0] * 1.4) * np.cos(p[2] * 1.3), 'white_wool')
    k.lay(lambda p: rod(own(p, (0, 0, 0)), (0, 4, -23), (0, 1.4, -26), 3.0, 2.0), 'white_wool')
    # its number, on a label at the ear
    ex, ey, ez = (round(v) for v in pose.out(10.8, 8.2, 19.4))
    k.tag(ex, ey - 8, ez + 1, 'south', '43', w=9, h=7, ink=RED, card=PAPER)
    # what holds it: the fence under its belly, and the hoof that has not left the ground yet
    k.fill(fx - 1, 13, cz - 4, fx + 1, 17, cz + 4, BOARD)
    for s in (-1, 1):
        hx, hy, hz = pose.out(s * 5, -19, -26)
        k.lay(lambda p, q=(hx, hy, hz): bar(p, (q[0], 0, q[2]), (q[0], q[1] + 1, q[2]), 1.6), BLACK)
        k.lay(lambda p, q=(hx, hy, hz): np.maximum(np.hypot(p[0] - q[0], p[2] - q[2]) - 2.6, np.abs(p[1]) - 1), 'polished_blackstone')
    # rooms in the wool
    for fy, h in ((18, 6), (26, 8)):
        k.room(lambda p, fy=fy, h=h: np.maximum(wool(p) + 1.9, np.abs(p[1] - fy - h / 2 - 0.5) - h / 2), floor='birch_planks')
    k.cut(lambda p: np.maximum(np.maximum(ball(own(p, (0, 7.4, 23)), 3.7, 3.9, 5.4), 0 * p[0]), hf + 0.5 - p[1]))
    for x in range(12, 30):
        for z in range(cz - 4, cz + 5):
            if head.has(x, hf, z) and k.empty(x, hf + 1, z) and k.block(x, hf, z):
                k.set(x, hf, z, 'birch_planks')
    # up the post of the fence and in by the belly
    k.air(44, 1, cz - 2, 44, 21, cz - 2).fill(43, 0, cz - 2, 43, 18, cz - 2, BOARD).rungs(44, cz - 2, 1, 18, 'east', BOARD)
    # from the lower floor to the upper one, and up the neck into the head
    k.flight(52, 19, cz + 6, 'west', 8, 2, 'birch_stairs').air(42, 27, cz + 5, 44, 29, cz + 6)
    k.flight(37, 27, cz + 1, 'west', 8, 2, 'birch_stairs', under='white_wool').air(25, hf + 1, cz, 30, hf + 3, cz + 1)
    for x in range(24, 30):
        for z in (cz, cz + 1):
            if k.empty(x, hf, z):
                k.set(x, hf, z, 'birch_planks')
    for s in (-1, 1):
        k.lay(lambda p, s=s: ball(own(p, (s * 4.2, 8.8, 26)), 1.7), 'white_stained_glass')
        k.lay(lambda p, s=s: ball(own(p, (s * 5.0, 8.6, 27)), 0.95), 'black_stained_glass')
    hx = next(x for x in range(8, 34) if k.empty(x, hf + 1, cz) and k.block(x, hf, cz) and k.block(x - 1, hf + 1, cz))
    k.loot(hx, hf + 1, cz, 'east').set(hx + 1, hf + 1, cz + 2, 'lantern')
    k.note(hx + 2, hf + 1, cz - 2, 'Counting', 'One, two, three. It works. By forty two everybody was asleep and there was nobody left to count.', 'Then this one came over by itself.', facing='east')
    # a home in the wool
    f = 19
    for x, z, colour in ((57, cz - 4, 'white'), (57, cz - 1, 'light_gray'), (57, cz + 2, 'gray')):
        k.bed(x, f, z, 'east', colour)
    k.set(58, f, cz - 2, 'barrel[facing=up]').set(58, f + 1, cz - 2, 'lantern')
    k.set(34, f, cz - 7, 'crafting_table').set(35, f, cz - 7, 'smoker[facing=south,lit=true]').set(36, f, cz - 7, 'barrel[facing=up]').loot(38, f, cz - 8, 'south', kind='barrel').set(39, f, cz - 8, 'barrel[facing=up]').set(39, f + 1, cz - 8, 'lantern')
    k.table(33, f, cz + 2, 4, 2, 'birch', things=('white_candle[candles=2,lit=true]', None, None, 'flower_pot', None, 'cake')).chair(34, f, cz + 1, 'north', 'birch_stairs').chair(35, f, cz + 4, 'south', 'birch_stairs')
    k.note(47, f, cz - 4, 'Roll Book, Post E5', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
           'Count in order. Mine a vein from its lowest number up and each block pays more than the one before. Break the order and it starts again. The hand counter reads the best runs out. Do not read them all.',
           'The roll book has every name in the same hand. The last four lines are names none of us had.', facing='south')
    k.shelves(40, 27, cz - 8, 'south', 5, 3).rug(48, cz - 2, 54, cz + 2, 27, 'light_blue', edge='white').chair(50, 27, cz, 'west', 'birch_stairs').chair(50, 27, cz - 1, 'west', 'birch_stairs')
    for x, y, z in ((40, 24, cz), (52, 24, cz - 2), (34, 24, cz - 1), (38, 34, cz), (52, 34, cz), (60, 33, cz)):
        q = next((q for q in range(y - 3, y + 6) if k.block(x, q, z)), None)
        if q and k.empty(x, q - 1, z):
            k.set(x, q - 1, z, HANGING)
    # two holes in the wool to look out of
    for z, way in ((cz + 9, 'south'), (cz - 9, 'north')):
        k.pierce(48, 28, z, way, w=3, h=3, glass='glass', far=9)
        k.pierce(41, 20, z, way, w=2, h=2, glass='glass', far=9)
    k.zone('post', 30, f, cz - 8, 60, f + 4, cz + 8).zone('bed', 57, f, cz - 4, 58, f + 1, cz + 2).zone('store', 36, f, cz - 8, 39, f + 1, cz - 7).zone('bench', 34, f, cz - 7, 35, f + 1, cz - 7)
    # the ones that went over before it, asleep
    for x, z, yaw, q, n in ((13, 11, 60, 0.8, '39'), (26, 53, 200, 0.85, '40'), (11, 50, -30, 0.75, '41'), (30, 9, 120, 0.7, '42')):
        sheep(k, x, z, yaw, q)
        on_ground(k, words(n, WHITE), x + (9 if x < 20 else -10), z + 3, 'south')
    on_ground(k, words('43', RED), 72, 52, 'south')
    for i in range(7):
        for s in (-1, 1):
            k.set(82 - i * 3, 0, cz + s * 5 + (i % 2), 'brown_terracotta').set(83 - i * 3, 0, cz + s * 5 + (i % 2), 'brown_terracotta')
    squared(k, 1.7)
    b = last(k)
    pockets(k, 'white_wool')
    return b


# the roll room, the keeper's


def seat(k, x, z, yaw, kind, hw=2.7, tall=18.0):
    """A chair as high as a house that looks along its own front. Returns how high somebody would sit on it."""
    pose = Pose((x, 0, z), yaw, 0, 0)
    own = lambda p: pose(p)
    slab_ = lambda p, a, b_, y, h, w0, w1: np.maximum(np.maximum(np.abs(own(p)[0]) - a, np.abs(own(p)[1] - y) - h), np.maximum(w0 - own(p)[2], own(p)[2] - w1))
    legs = lambda p, y, r: join(*[np.maximum(np.maximum(np.abs(own(p)[0] - sx * (hw - r)), np.abs(own(p)[2] - sz * 2.8)) - r, np.maximum(own(p)[1] - y, -own(p)[1] - 0.4)) for sx in (-1, 1) for sz in (-1, 1)])
    if kind == 0:
        # a kitchen chair
        y = 7
        k.lay(lambda p: join(legs(p, y, 0.75), slab_(p, hw + 0.2, 0, y, 0.7, -3.6, 3.7), np.maximum(np.maximum(np.abs(np.abs(own(p)[0]) - hw + 0.7) - 0.75, np.abs(own(p)[1] - tall / 2) - tall / 2), np.abs(own(p)[2] + 3.0) - 0.75), *[slab_(p, hw, 0, q, 0.8, -3.6, -2.4) for q in (tall - 1, tall - 4.6, tall - 8.2)], slab_(p, hw - 0.5, 0, 3.4, 0.4, -2.9, -2.0)), {BOARD: 5, 'birch_planks': 1})
    elif kind == 1:
        # one from a school
        y = 6
        k.lay(lambda p: join(legs(p, y, 0.62), np.maximum(np.maximum(np.abs(np.abs(own(p)[0]) - hw + 0.6) - 0.62, np.abs(own(p)[1] - (tall - 2) / 2) - (tall - 2) / 2), np.abs(own(p)[2] + 3.0) - 0.62)), STEEL)
        k.lay(lambda p: join(slab_(p, hw + 0.3, 0, y, 0.7, -3.4, 3.8), slab_(p, hw + 0.3, 0, tall - 4, 2.6, -3.4, -2.1)), 'stripped_oak_wood')
    elif kind == 2:
        # one somebody was important in
        y = 8
        k.lay(lambda p: join(legs(p, y, 0.95), slab_(p, hw + 0.4, 0, y, 0.8, -3.8, 3.8), np.maximum(np.maximum(np.abs(own(p)[0]) - hw - 0.4, np.abs(own(p)[2] + 3.1) - 0.8), np.maximum(y - own(p)[1], own(p)[1] - tall - 3 + 0.9 * np.abs(own(p)[0]) ** 1.2)), *[np.maximum(np.maximum(np.abs(own(p)[0] - sx * hw) - 0.7, np.abs(own(p)[2] - 0.3) - 3.4), np.abs(own(p)[1] - y - 3.6) - 0.6) for sx in (-1, 1)], *[np.maximum(np.maximum(np.abs(own(p)[0] - sx * hw) - 0.6, np.abs(own(p)[2] - 3.0) - 0.6), np.abs(own(p)[1] - y - 2) - 2) for sx in (-1, 1)]), {'dark_oak_planks': 3, 'stripped_dark_oak_wood[axis=y]': 2})
        k.lay(lambda p: join(slab_(p, hw - 0.9, 0, y + 1.1, 0.6, -2.4, 3.2), slab_(p, hw - 1.0, 0, tall - 3.6, 3.4, -2.6, -1.6)), 'blue_wool')
    elif kind == 3:
        # a stool
        y = 9
        k.lay(lambda p: join(np.maximum(np.hypot(own(p)[0], own(p)[2]) - 3.4, np.abs(own(p)[1] - y) - 0.8), *[rod(own(p), (0, y, 0), (sx * 3.0, 0, sz * 3.0), 0.8) for sx in (-1, 1) for sz in (-1, 1)], np.maximum(np.abs(np.hypot(own(p)[0], own(p)[2]) - 2.6) - 0.6, np.abs(own(p)[1] - 3.6) - 0.5)), {'spruce_planks': 4, 'stripped_spruce_wood': 1})
    else:
        # one that was comfortable
        y = 5
        k.lay(lambda p: join(box((own(p)[0], own(p)[1] - 3, own(p)[2]), hw + 0.5, 2.6, 4.0, 1.0), box((own(p)[0], own(p)[1] - 8, own(p)[2] + 2.8), hw + 0.5, 6.4, 1.7, 1.4), *[box((own(p)[0] - sx * (hw - 0.1), own(p)[1] - 5.6, own(p)[2] - 0.2), 0.95, 2.8, 3.9, 0.8) for sx in (-1, 1)]), {'light_gray_wool': 4, 'gray_wool': 1, 'white_wool': 1})
        k.lay(lambda p: legs(p, 1, 0.6), 'dark_oak_planks', soft=True)
    return y


def roll_room(c):
    W, H, D = 108, 62, 108
    b = c.build('numbered_roll_room', (W, H, D), 'the room where the roll was last called. The walls of it are chairs, as high as houses and all looking at the same spot. There are thirty two of them and there are thirty '
                'three, and the last is the red one under the list. On the floor in the middle there is one more, but somebody has only drawn it')
    k = Deep(b)
    cx, cz, R = 53, 53, 38.0
    # the floor: ruled like a page, a stroke for every chair, and the drawing in the middle
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - cz)
            if r < 32.6:
                k.set(x, 0, z, CHALK if r > 31.6 or abs(r - 24) < 0.55 else LINE if z % 4 == 1 else {RULED: 1} if x > 34 or r > 32 else {RULED: 1})
                if x == 32:
                    k.set(x, 0, z, STAMP)
    pic = sketch(19, 25, (WHITE, (3, 0), (3, 24)), (WHITE, (15, 0), (15, 14), (15, 24)), (WHITE, (3, 1), (15, 1)), (WHITE, (3, 5), (15, 5)), (WHITE, (3, 9), (15, 9)), (WHITE, (3, 14), (15, 14)), (WHITE, (1, 17), (3, 14)), (WHITE, (17, 17), (15, 14)), (WHITE, (1, 17), (17, 17)),
                 (WHITE, (1, 17), (1, 24)), (WHITE, (17, 17), (17, 24)))
    on_ground(k, pic, cx, cz + 9, 'south')
    # thirty two chairs in two rows, and the way out between the first and the last
    half_s, half_n = 9.2, 13.4
    step = (180 - half_s - half_n) / 16
    spots = [90 + half_s + step * (i + 0.5) for i in range(16)] + [270 + half_n + step * (i + 0.5) for i in range(16)]
    kinds = (0, 1, 4, 2, 3, 0, 1, 2, 0, 4, 1, 3, 2, 0, 1, 4)
    chairs = []
    for i, a in enumerate(spots):
        t = math.radians(a)
        x, z = cx + math.cos(t) * R, cz + math.sin(t) * R
        yaw = math.degrees(math.atan2(math.cos(t), -math.sin(t)))
        kind = kinds[i % 16] if i < 16 else kinds[(i * 5 + 3) % 16]
        y = seat(k, x, z, yaw, kind, tall=17 + (i * 7) % 5)
        chairs.append((x, z, yaw, kind, y))
        # its stroke on the floor
        for r in np.arange(27.5, 30.6, 0.5):
            k.set(cx + math.cos(t) * r, 0, cz + math.sin(t) * r, WHITE)
        if i % 5 == 4:
            back = math.radians(a - step * 4.4 if (i // 16) == ((i - 4) // 16) else a)
            for q in np.linspace(0, 1, 40):
                w = back + (t - back) * q
                k.set(cx + math.cos(w) * (30.5 - 3 * q), 0, cz + math.sin(w) * (30.5 - 3 * q), WHITE)
    # the thirty third
    rz = cz - 40
    red = {STAMP: 5, 'red_concrete': 1}
    s33 = lambda p: join(*[np.maximum(np.maximum(np.abs(p[0] - cx - sx * 4.2) - 1.1, np.abs(p[2] - rz - sz * 4.2) - 1.1), np.abs(p[1] - 5) - 5.4) for sx in (-1, 1) for sz in (-1, 1)], np.maximum(np.maximum(np.abs(p[0] - cx) - 5.6, np.abs(p[1] - 10.4) - 1), np.abs(p[2] - rz) - 5.6),
                         *[np.maximum(np.maximum(np.abs(p[0] - cx - sx * 4.4) - 1.1, np.abs(p[1] - 19) - 9.4), np.abs(p[2] - rz + 4.4) - 1.1) for sx in (-1, 1)], *[np.maximum(np.maximum(np.abs(p[0] - cx) - 4.4, np.abs(p[1] - q) - 1.3), np.abs(p[2] - rz + 4.4) - 0.7) for q in (15.5, 20.5, 26.6)])
    k.lay(s33, red)
    # the roll itself, hung up behind it, two rows of names and the last one still wet
    pz = 4
    for x in (cx - 19, cx + 19):
        k.fill(x - 1, 0, pz - 1, x + 1, 57, pz + 1, 'stripped_dark_oak_wood[axis=y]').set(x, 58, pz, 'gold_block')
        k.lay(lambda p, x=x: rod(p, (x, 30, pz - 1), (x + (4 if x > cx else -4), 0, pz + 9), 0.9), 'stripped_dark_oak_wood[axis=y]', soft=True)
    k.lay(lambda p: bar(p, (cx - 21, 55, pz), (cx + 21, 55, pz), 1.7), 'stripped_dark_oak_wood[axis=x]')
    sag = lambda x, y: 0.8 * math.sin(x * 0.23) * (1 - y / 60)
    title = words('ROLL', BLACK, 2)
    for x in range(cx - 16, cx + 17):
        for y in range(2, 55):
            z = round(pz + 1 + sag(x, y))
            u, col = x - cx + 0.5, (x - cx + 16) // 17
            row = (43 - y) // 2
            what = PAPER if (x * 3 + y) % 11 else 'smooth_sandstone'
            if title(u, y - 44 + 0.5):
                what = BLACK
            elif 7 <= y <= 43 and (43 - y) % 2 == 0 and row < 17:
                n = row + 17 * col
                i = (x - cx + 16) % 17
                if n < 33 and 1 <= i <= 2:
                    what = RED if n == 32 else 'blue_concrete'
                elif n < 33 and 4 <= i <= 14 and math.sin(i * 1.9 + n) + math.sin(i * 0.8 + n * 1.7) > -0.8 and i < 9 + (n * 5) % 7:
                    what = RED if n == 32 else 'blue_concrete'
            elif x == cx:
                what = LINE
            k.set(x, y, z, what).set(x, y, z - 1, PAPER)
    k.lay(lambda p: np.maximum(np.abs(np.hypot(p[1] - 2.4, p[2] - pz - 2.2) - 1.9) - 0.6, np.abs(p[0] - cx) - 16.4), PAPER, soft=True)
    # behind the roll: a ladder, a board, and the hole where the last name was written with too much force
    hy, hx = 11 + 15, cx + 4
    k.fill(cx + 12, 0, pz - 3, cx + 12, 28, pz - 3, 'stripped_spruce_log[axis=y]').rungs(cx + 12, pz - 2, 1, 28, 'south', 'stripped_spruce_log[axis=y]')
    k.fill(cx - 2, 28, pz - 3, cx + 11, 28, pz - 1, 'spruce_planks').air(cx + 12, 29, pz - 2, cx + 12, 31, pz - 2)
    for x in range(cx - 2, cx + 12, 4):
        k.soft(x, 29, pz - 3, 'spruce_fence')
    k.fill(cx - 2, 0, pz - 3, cx - 2, 28, pz - 3, 'stripped_spruce_log[axis=y]')
    k.air(cx - 1, 29, pz - 1, cx + 1, 31, pz + 3).fill(cx - 1, 28, pz, cx + 1, 28, rz - 5, 'spruce_planks')
    k.air(cx - 1, 29, pz + 2, cx + 1, 31, rz - 3)
    # down the back of the chair to the seat
    k.fill(cx, 12, rz - 4, cx, 28, rz - 4, STAMP).rungs(cx, rz - 3, 12, 28, 'south', STAMP).air(cx, 29, rz - 3, cx, 31, rz - 3)
    k.loot(cx + 2, 12, rz + 2, 'south').set(cx - 2, 12, rz + 2, 'red_candle[candles=4,lit=true]')
    k.note(cx - 3, 12, rz - 1, 'The Thirty Third', 'Nobody sat here. The cushion is warm and there is a dent in it.', 'It has the best view of the list. You can read every name from here except your own.', facing='east')
    # who lives under the chairs
    n = 0
    for i, (x, z, yaw, kind, y) in enumerate(chairs):
        if kind not in (0, 2) or i % 3 == 1:
            continue
        x, z = round(x), round(z)
        n += 1
        if n % 4 == 1:
            k.bed(x, 1, z, 'north', ('white', 'gray', 'light_blue')[n // 4 % 3]).set(x + 1, 1, z, 'barrel[facing=up]').set(x + 1, 2, z, 'lantern')
        elif n % 4 == 2:
            k.table(x - 1, 1, z, 3, 1, 'spruce', things=('white_candle[candles=2,lit=true]', None, 'flower_pot')).set(x, 1, z + 1, 'spruce_stairs[facing=south]')
        elif n % 4 == 3:
            k.set(x, 1, z, 'crafting_table').set(x + 1, 1, z, 'smoker[facing=south,lit=true]').set(x, 1, z - 1, 'barrel[facing=up]')
        else:
            k.set(x, 1, z, 'campfire')
    x, z, *_ = chairs[4]
    k.loot(chairs[7][0], 1, chairs[7][1], 'east', kind='barrel')
    k.note(cx - 7, 1, cz + 33, 'Last Roll', 'Thirty two seated. Thirty three counted. We counted the chairs. There are thirty three chairs.', 'We did not bring in the red one. We have asked who did. The answer was a number.', facing='north')
    k.lair((cx, 1, cz), (cx, 1, cz + 42))
    for x in range(cx - 7, cx + 8):
        for z in range(cz + 32, cz + 52):
            if k.empty(x, 0, z):
                k.set(x, 0, z, CHALK if abs(x - cx) == 7 else {RULED: 6, BOARD: 1})
    squared(k, 2.9)
    b = last(k)
    pockets(k, BOARD)
    return b


# the ball cage


def numbered_ball(k, x, y, z, r, colour, text, ways=('south',), ink=BLACK, soft=False):
    """A ball with its number on a white spot. Returns its Body."""
    body = k.lay(lambda p: np.maximum(ball((p[0] - x, p[1] - y, p[2] - z), r), -p[1] - 0.4), colour, soft=soft)
    look = words(text, ink)
    for way in ways:
        rx, rz = DIRS[RIGHT[BACK[way]]]

        def spot(a, b_, c_, rx=rx, rz=rz):
            u, v = (a - x) * rx + (c_ - z) * rz, b_ - y
            if math.hypot(u, v) > r * 0.84:
                return None
            return look(u + 0.01, v + 2.5) or WHITE
        k.paint(body, way, spot)
    return body


def ball_cage(c):
    W, H, D = 90, 74, 86
    b = c.build('numbered_ball_cage', (W, H, D), 'the cage they drew the numbers from, with its crank, its chute and the board that shows what has been called. There are ninety balls to a cage and ninety lamps on the board. There '
                'is a ninety first ball. It does not come out of the cage, it sits on it, and the board has a lamp for it at the end of a row of its own')
    k = Deep(b)
    cx, cy, cz, R = 42, 34, 38, 20.0
    # the board with the lamps
    x0, x1, zb = 17, 67, 8
    k.fill(x0, 8, zb, x1, 60, zb + 2, 'polished_blackstone').fill(x0 + 1, 9, zb + 3, x1 - 1, 59, zb + 3, BLACK)
    k.fill(x0, 8, zb + 3, x1, 8, zb + 3, BRASS).fill(x0, 60, zb + 3, x1, 60, zb + 3, BRASS).fill(x0, 8, zb + 3, x0, 60, zb + 3, BRASS).fill(x1, 8, zb + 3, x1, 60, zb + 3, BRASS)
    k.show(words('HOUSE', 'ochre_froglight', 2), cx, 47, zb + 3, 'south')
    n = 0
    for row in range(9):
        for col in range(10):
            n += 1
            on = (n * 37 + row * 11) % 10 < 6
            k.fill(x0 + 6 + col * 4, 41 - row * 3, zb + 3, x0 + 8 + col * 4, 42 - row * 3, zb + 3, 'yellow_concrete' if on else 'gray_concrete')
    k.fill(x0 + 42, 12, zb + 3, x0 + 44, 14, zb + 3, RED)
    for x in (x0 + 3, x1 - 3):
        k.fill(x - 1, 0, zb - 1, x + 1, 60, zb + 1, 'stripped_dark_oak_wood[axis=y]')
        k.lay(lambda p, x=x: rod(p, (x, 36, zb - 1), (x, 0, 1), 1.1), 'stripped_dark_oak_wood[axis=y]', soft=True)
    # behind it a ladder, and on top of it a walk with a plank to the cage
    k.fill(cx + 12, 1, zb - 1, cx + 12, 60, zb - 1, 'stripped_spruce_log[axis=y]').rungs(cx + 12, zb - 2, 1, 60, 'north', 'stripped_spruce_log[axis=y]')
    k.fill(cx + 11, 0, zb - 1, cx + 13, 7, zb - 1, 'stripped_spruce_log[axis=y]').fill(x0, 60, zb - 1, x1, 60, zb + 3, 'spruce_planks').air(cx + 12, 60, zb - 2, cx + 12, 63, zb - 2)
    for x in range(x0, x1 + 1):
        k.soft(x, 61, zb - 1, 'iron_bars' if abs(x - cx - 12) > 1 else 'air').soft(x, 61, zb + 3, 'iron_bars' if abs(x - cx) > 1 else 'air')
    k.air(cx + 11, 61, zb - 1, cx + 13, 63, zb - 1).air(cx - 1, 61, zb + 3, cx + 1, 63, zb + 3)
    # the cage
    wire = lambda p: np.abs(np.sqrt((p[0] - cx) ** 2 + (p[1] - cy) ** 2 + (p[2] - cz) ** 2) - R) - 0.75
    turn = lambda p: np.arctan2(p[1] - cy, p[2] - cz)
    k.lay(lambda p: np.maximum(wire(p), np.minimum(np.abs(np.sin(turn(p) * 7)) * np.hypot(p[1] - cy, p[2] - cz) / 7 - 0.62, join(*[np.abs(p[0] - cx - o) - 0.6 for o in (-15, -9, -3, 3, 9, 15)], np.hypot(p[1] - cy, p[2] - cz) - 5))), BRASS)
    k.lay(lambda p: bar(p, (cx - 27, cy, cz), (cx + 31, cy, cz), 1.5), STEEL)
    for s in (-1, 1):
        x = cx + s * 24
        for dz in (-1, 1):
            k.lay(lambda p, x=x, dz=dz: rod(p, (x, cy + 1, cz), (x, 0, cz + dz * 17), 1.9, 2.2), ENAMEL)
        k.lay(lambda p, x=x: join(bar(p, (x - 2, cy, cz), (x + 2, cy, cz), 4.0), np.maximum(np.maximum(np.abs(p[0] - x) - 1.2, np.abs(p[1] - 10) - 1.2), np.abs(p[2] - cz) - 13)), ENAMEL)
        k.fill(x - 3, 0, cz - 20, x + 3, 1, cz + 20, 'polished_blackstone')
    k.lay(lambda p: join(rod(p, (cx + 31, cy, cz), (cx + 31, cy - 11, cz + 6), 1.5), rod(p, (cx + 31, cy - 11, cz + 6), (cx + 38, cy - 11, cz + 6), 1.3), rod(p, (cx + 34, cy - 11, cz + 6), (cx + 40, cy - 11, cz + 6), 2.2)), STEEL)
    # the balls in it, as they came to rest
    colours = ('orange_concrete', 'light_blue_concrete', 'lime_concrete', 'magenta_concrete', 'yellow_concrete', 'cyan_concrete', 'pink_concrete')
    rb, put = 4.7, []
    grid_ = np.array([(a, e, o) for a in np.arange(-15, 15.1, 1.5) for e in np.arange(-15, 1, 0.75) for o in np.arange(-15, 15.1, 1.5) if a * a + e * e + o * o <= (R - rb - 1.2) ** 2 and not (abs(a) < 6 and 4 < o < 16 and e < -4)])
    for i in range(13):
        free = np.ones(len(grid_), bool)
        for q in put:
            free &= ((grid_ - q) ** 2).sum(1) >= (2 * rb - 0.6) ** 2
        if not free.any():
            break
        left = grid_[free]
        put.append(left[np.argmin(left[:, 1] + 0.02 * np.abs(left[:, 0] + 3))])
    numbers = ('7', '22', '5', '11', '88', '3', '64', '9', '31', '45', '17', '2', '76')
    for i, (a, e, o) in enumerate(put):
        numbered_ball(k, cx + a, cy + e, cz + o, rb, colours[i % 7], numbers[i], ways=('south', 'north'))
    # the chute and the tray, where those lie that were called
    fall = lambda z: np.interp(z, [44, 64], [16.6, 0.8])
    k.lay(lambda p: np.maximum(np.maximum(np.abs(np.hypot(p[0] - cx, (p[1] - 5 - fall(p[2])) * 0.9) - 5.4) - 0.8, p[1] - 4 - fall(p[2])), np.maximum(46 - p[2], p[2] - 65)), {'stripped_oak_wood': 4, BOARD: 1})
    k.cut(lambda p: np.maximum(np.maximum(np.abs(p[0] - cx) - 2.6, np.abs(p[1] - 20.4) - 3.0), np.maximum(41 - p[2], p[2] - 54)))
    k.trail([(cx, 1, 66), (cx, 1.5, 64), (cx, 17.5, 44.5), (cx, 18.5, 42.6)], 3.2, 'oak_slab', full='oak_planks', under='oak_planks', deep=1, clear=4)
    for y in (3, 10):
        z = 60 if y == 3 else 51
        k.fill(cx - 6, 0, z, cx - 6, y + 2, z, 'stripped_oak_log[axis=y]').fill(cx + 6, 0, z, cx + 6, y + 2, z, 'stripped_oak_log[axis=y]')
    k.fill(6, 0, 65, 80, 0, 77, 'stripped_oak_wood')
    for x in range(6, 81):
        for z in (65, 77):
            if abs(x - cx) > 4 or z == 77:
                k.set(x, 1, z, 'stripped_oak_wood')
    for z in range(65, 78):
        for x in (6, 80):
            k.set(x, 1, z, 'stripped_oak_wood')
    called = []
    for i, (x, n_) in enumerate(((12.5, '4'), (24, '13'), (35.5, '27'), (54, '60'), (65.5, '72'), (74.8, '8'))):
        r = 5.6 if i < 5 else 4.6
        called.append((x, r, numbered_ball(k, x, r, 71, r, colours[(i * 3 + 1) % 7], n_)))
    # the lowest ball in the cage has its door to the chute
    a, e, o = put[0]
    bx, by, bz = cx + a, cy + e, cz + o
    k.room(lambda p: np.maximum(ball((p[0] - bx, p[1] - by, p[2] - bz), 3.7), by - 2.4 - p[1]), floor='spruce_planks')
    fy = math.ceil(by - 2.4)
    k.air(cx - 1, fy, round(bz) + 2, cx, fy + 2, 44).fill(cx - 1, fy - 1, round(bz) + 2, cx, fy - 1, 43, 'oak_planks')
    k.loot(round(bx), fy, round(bz) - 2, 'south', kind='barrel').set(round(bx) + 1, fy, round(bz) - 2, 'lantern')
    # three of those are lived in
    for i, what in ((1, 'beds'), (3, 'store'), (4, 'talk')):
        x, r, body = called[i]
        x = round(x)
        k.room(lambda p, x=x, r=r: np.maximum(ball((p[0] - x, p[1] - r, p[2] - 71), r - 1.1), 1.5 - p[1]), floor='spruce_planks')
        k.air(x, 2, 63, x + 1, 3, 68).set(x, 1, 65, 'stripped_oak_wood').set(x + 1, 1, 65, 'stripped_oak_wood').fill(x, 1, 64, x + 1, 1, 64, 'oak_stairs[facing=south]')
        if what == 'beds':
            k.bed(x - 2, 2, 71, 'south', 'white').bed(x + 2, 2, 71, 'south', 'light_gray').set(x, 2, 73, 'barrel[facing=up]').set(x, 3, 73, 'lantern')
        elif what == 'store':
            k.set(x, 2, 74, 'barrel[facing=up]').set(x + 1, 2, 74, 'barrel[facing=up]').set(x - 2, 2, 72, 'crafting_table').set(x + 1, 3, 74, 'lantern')
        else:
            k.chair(x - 2, 2, 71, 'west').chair(x + 2, 2, 71, 'east').set(x, 2, 73, 'barrel[facing=up]').set(x, 3, 73, 'white_candle[candles=3,lit=true]')
            k.note(x + 1, 2, 74, 'Caller', 'I call them and they go on the board. Ninety is the last. I have called ninety.', 'It rolled out again this morning, all by itself. I said it before I had looked.', facing='north')
    # the ninety first
    top = cy + R + 5.0
    red_ = numbered_ball(k, cx, top, cz, 6.4, STAMP, '91', ways=('south', 'north'), ink=RED)
    k.room(lambda p: np.maximum(ball((p[0] - cx, p[1] - top, p[2] - cz), 5.1), 60.5 - 2 - p[1]), floor='spruce_planks')
    k.trail([(cx, 61, zb + 2), (cx, 60, 22), (cx, 59, cz - 7), (cx, 59, cz - 4)], 1.9, 'spruce_slab', full='spruce_planks', clear=3)
    k.air(cx - 1, 59, cz - 7, cx, 61, cz - 4)
    k.loot(cx + 2, 59, cz + 2, 'north').set(cx - 2, 59, cz + 2, 'red_candle[candles=4,lit=true]').set(cx, 62, cz, 'light[level=13]')
    k.note(cx + 3, 59, cz - 1, 'Ninety One', 'It was on top this morning. The cage was shut and all the others were in it.', 'If you are holding a card with this number, please do not shout.', facing='west')
    k.note(cx + 9, 1, 63, 'Rules', 'Ninety balls to a cage. One turn of the crank to a ball. A ball that has been out is not put back.', 'The cage turns at night. We have put wedges under it. It turns the other way now.', facing='south')
    k.bench(cx + 14, 1, 82, 'north', 4).bench(cx - 18, 1, 82, 'north', 4)
    squared(k, 2.4)
    b = last(k)
    pockets(k, 'stripped_oak_wood')
    return b


def draw(c):
    gatehouse(c)
    roll_hall(c)
    stone_yard(c)
    the_count(c)
    counter_hole(c)
    post(c)
    roll_room(c)
    ball_cage(c)
