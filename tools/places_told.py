"""Four places of The Crossing (E12) that are there because somebody talked. places_crossing.py puts them on its list.

Under the sign in D-12 sat a man who had been over the pass, or so he said. He had lost a boot on the way and a glove, and at the top there was an inn
where he had not finished his beer. The copy took the sign and it took the talk under it as well. So the inn is the sign, and what he left up here is
as large as he told it."""

import math

from craft import BACK, Craft
from crossing_mason import (ART, BEAM_X, BEAM_Z, BOARD, DARK, FIRN, PACKED, PANE, PLANK, POST, SNOW, STONE, TROD, WOOL, fir, glow, hang, lamp, layer, lights, lit, snowed, stake, top_of)
from places_kilnworld import capsule

HIDE = {'dead_brain_coral_block': 5, 'dead_tube_coral_block': 3, 'dead_horn_coral_block': 2}
PALE = {'light_gray_wool': 3, 'dead_horn_coral_block': 2}
SHADE = {'cyan_terracotta': 3, 'gray_concrete_powder': 3, 'tuff': 1}
LINE = 'gray_wool'
FLESH = {'pink_terracotta': 2, 'stripped_cherry_wood': 1}
CLOTH, GOLD = 'red_wool', 'yellow_terracotta'
WALLS = {'diorite': 3, 'calcite': 3, 'polished_diorite': 2}
IRON = {'polished_blackstone': 3, 'polished_deepslate': 1}
WOOD = {'stripped_spruce_wood': 2, 'spruce_planks': 1}


def wave(*of):
    """Something between 0 and 1 that is the same every time for the same numbers."""
    v = math.sin(sum(n * f for n, f in zip(of, (127.1, 311.7, 74.7, 19.3)))) * 43758.5453
    return v - math.floor(v)


# the inn

WIDE, HIGH = 62, 35


def egg(u, v, cu, cv, a, b):
    """How far inside an oval a point is: 1 in the middle, 0 on the line and less outside."""
    return 1 - math.hypot((u - cu) / a, (v - cv) / b)


def limb(u, v, a, b, ra, rb):
    """The same for something that runs from a to b and thins on the way."""
    t = max(0.0, min(1.0, ((u - a[0]) * (b[0] - a[0]) + (v - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)))
    return 1 - math.hypot(u - a[0] - (b[0] - a[0]) * t, v - a[1] - (b[1] - a[1]) * t) / (ra + (rb - ra) * t)


def hill(u):
    """The mountains behind him, as high as the painter thought mountains are."""
    return max(17 - abs(u - 3) * 1.15, 12 - abs(u + 9 - 24) * 0.8, 19 - abs(u - 60) * 1.3, 13.5 - abs(u - 49) * 0.9, 7)


def picture():
    """What is on the board: for every place on it a block and how far it stands out. u runs from the left, v from below."""
    art = {}

    def put(u, v, block, out=0):
        art[u, v] = (block, out)
    for u in range(WIDE):
        for v in range(HIGH):
            x, y, n = u + 0.5, v + 0.5, wave(u, v)
            # Sky, paler where it comes down to the snow.
            put(u, v, BOARD if y > 29 + 4 * n or y > 22 and n > 0.93 else 'light_blue_wool' if y > 23 + 5 * n else 'light_blue_concrete_powder' if y > 15 + 5 * n else 'white_concrete_powder')
            for cu, cv, a, b in ((9, 20.6, 6.5, 1.3), (13, 22, 3, 1.3), (57.5, 25.4, 5.5, 1.2), (55, 26.8, 2.8, 1.4), (4, 33, 5, 1.2)):
                if egg(x, y, cu, cv, a, b) > 0:
                    put(u, v, 'white_wool')
            top = hill(x)
            if y < top:
                # Lit from the left and blue on the right, with snow as far down as a third.
                lit = hill(x - 1) < hill(x)
                put(u, v, 'calcite' if y > top - 4 - 2 * n else 'white_terracotta' if lit and n > 0.25 else 'light_blue_terracotta' if not lit or n > 0.12 else 'diorite')
            if y < 5.6 + 0.8 * math.sin(x * 0.21 + 1):
                put(u, v, 'white_concrete_powder' if n > 0.18 else 'snow_block')
    # The road, in two bends, and on it the others, very small.
    for a, b in (((0, 1.2), (30, 2.6)), ((30, 2.6), (61, 4.4)), ((61, 4.4), (44, 6.4))):
        for i in range(120):
            t = i / 119
            u, v = int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t)
            if (u, v) in art:
                put(u, v, 'light_gray_terracotta')
    for cu, cv, r in ((5.5, 27.5, 2.9),):
        for u in range(WIDE):
            for v in range(HIGH):
                d = egg(u + 0.5, v + 0.5, cu, cv, r + 0.4, r + 0.4)
                if d > 0.27:
                    put(u, v, 'SUN')
                elif d > 0:
                    put(u, v, 'honeycomb_block', 1)
    for i in range(12):
        a = math.tau * i / 12
        for r in (4.6, 5.5) if i % 2 else (4.6,):
            u, v = int(5.5 + math.cos(a) * r), int(27.5 + math.sin(a) * r)
            if (u, v) in art:
                put(u, v, GOLD)

    def shape(inside, block, out, edge=LINE, low=None):
        """Paints whatever inside() says is inside, rounder towards its middle, with a dark line round it."""
        for u in range(WIDE):
            for v in range(HIGH):
                d = inside(u + 0.5, v + 0.5)
                if d <= 0:
                    continue
                rim = min(inside(u + 1.5, v + 0.5), inside(u - 0.5, v + 0.5), inside(u + 0.5, v + 1.5), inside(u + 0.5, v - 0.5)) <= 0
                up = round(out * math.sqrt(max(0.0, 1 - (1 - min(1.0, d)) ** 2)))
                put(u, v, edge if rim and edge else block(u, v, d) if callable(block) else block, up)
    hide = lambda u, v, d: 'SHADE' if v < 11.5 - 1.5 * wave(u, v) and d < 0.5 else 'PALE' if v > 18 and wave(v, u) > 0.45 else 'HIDE'  # noqa: E731
    dark = lambda u, v, d: 'SHADE'  # noqa: E731
    # The two legs that are further off, the tail, the body, the near hind leg. The near fore leg is not in the picture any more.
    shape(lambda x, y: limb(x, y, (20, 11), (23, 1.6), 3.5, 3.1), dark, 1)
    shape(lambda x, y: limb(x, y, (36, 11), (33.5, 1.6), 3.4, 3.0), dark, 1)
    shape(lambda x, y: max(limb(x, y, (8.6, 18), (5.2, 13), 1.0, 0.8), limb(x, y, (5.2, 13), (4.6, 9.5), 0.8, 0.8), egg(x, y, 4.4, 8.4, 1.5, 1.9)), 'HIDE', 1)
    body = lambda x, y: max(egg(x, y, 27, 15.2, 19.6, 7.4), egg(x, y, 14.5, 14.4, 8.2, 7.6), egg(x, y, 40, 15.6, 8, 7.2))  # noqa: E731
    shape(body, hide, 3)
    shape(lambda x, y: max(limb(x, y, (13.5, 12.5), (12.4, 4), 5.0, 3.9), limb(x, y, (12.4, 4), (12.4, 1.5), 3.9, 4.1)), hide, 4)
    for u in range(9, 17):
        # His toe nails.
        if art[u, 0][0] != 'white_concrete_powder' and u % 2:
            put(u, 0, 'calcite', art[u, 0][1])
    # The cloth over his back, with gold laid across it, and a hem of bells.
    for u in range(14, 40):
        hem = 9.6 + 1.1 * abs(math.sin((u - 14) / 26 * math.pi * 5))
        for v in range(8, 24):
            if hem <= v + 0.5 and body(u + 0.5, min(v + 0.5, 15)) > 0:
                p, q = (u + v) % 6, (u - v) % 6
                put(u, v, GOLD if u in (14, 39) or v + 0.5 < hem + 1 or v > 21 else GOLD if p == 0 or q == 0 else 'LOZENGE' if (p, q) in ((3, 3), (2, 2), (3, 2), (2, 3), (4, 4), (4, 2), (2, 4)) and v < 18 else CLOTH, 4)
    # His head with the ear and the eye.
    head = lambda x, y: max(egg(x, y, 48.2, 17.6, 6.6, 6.8), egg(x, y, 50, 21.6, 4.6, 3.4), egg(x, y, 53, 15.2, 3.6, 3.8))  # noqa: E731
    shape(head, lambda u, v, d: 'FLESH' if egg(u + 0.5, v + 0.5, 51.4, 15.2, 2.4, 1.8) > 0 else 'PALE' if v > 20 and wave(u, v) > 0.5 else 'HIDE', 5)
    ear = lambda x, y: max(egg(x, y, 42.6, 17.2, 4.7, 5.6), egg(x, y, 41.8, 12.8, 2.9, 3.4))  # noqa: E731
    shape(ear, lambda u, v, d: 'FLESH' if d > 0.32 else 'HIDE', 0)
    for (u, v), (block, out) in list(art.items()):
        if ear(u + 0.5, v + 0.5) > 0:
            put(u, v, block, 6)
    put(44, 20, GOLD, 7)
    for v, line in ((22, ' WWWW '), (21, 'WWIPPW'), (20, 'WWIPPW'), (19, ' WWWW ')):
        for i, ch in enumerate(line):
            if ch != ' ':
                put(48 + i, v, {'W': 'white_concrete', 'I': 'orange_terracotta', 'P': 'PUPIL'}[ch], 4)
    for u in range(47, 54):
        put(u, 23, LINE, 5)
    return art


S = 12
X0, X1, Z0, Z1 = 17, 82, 20, 33
FLOORS = (-5, 0, 6, 14, 20, 26)
BEDS = ('red', 'blue', 'green', 'orange', 'purple', 'black', 'cyan', 'yellow', 'white')


def inn(c):
    """The inn the sign was made for. The sign says what it looks like, so that is what it looks like: a board sixty six long and forty high and one room deep, hung by two
    chains from an arm of oak over a hole in the ground. He has been walking in it for so long that a leg and his trunk have come out of the picture."""
    W, H, D = 96, S + 49, 72
    k = Craft(c.build('crossing_inn', (W, H, D), 'the inn at the end of the road. It had to be there, or the sign would have been a sign for nothing. All anybody knew of it was the sign, so the sign is what was built.'))
    k.b.level = S
    k.ground(PACKED, edge=7, y=S)
    pit(k)
    board(k)
    castle(k)
    comes_out(k)
    rooms(k)
    behind(k)
    bracket(k)
    yard(k)
    snowed(k, skip=('spruce_planks', 'red_wool', 'gray_wool', 'light_blue_wool', 'yellow_terracotta') + tuple(HIDE) + tuple(PALE), share=0.8)
    # The yard goes down as far as the hole does, or it would lie on nothing.
    for x in range(W):
        for z in range(D):
            if not k.empty(x, S, z) and all(k.empty(x, y, z) for y in range(S)):
                k.fill(x, 0, z, x, S - 1, z, 'cc:crossing_granite')
    return lit(k)


def pit(k):
    """What it hangs over: a hole as long as the board, twelve deep, with whatever fell off while it was painted."""
    for x in range(12, 89):
        for z in range(12, 40):
            ex, ez = min(x - 12, 88 - x), min(z - 12, 39 - z)
            ragged = 1.1 * math.sin(x * 0.45) + 0.9 * math.sin(z * 0.6 + x * 0.2) + 0.8
            d = min(ex, ez + 0.0) - (ragged if z < 34 else 0) * 0.8
            if d < 0:
                continue
            k.unset(x, 0, z, x, S, z)
            step = 1 if d > 2.2 else S - 5 + int(2 * wave(x // 3, z // 3)) if d > 1.1 else S - 2
            for y in range(0 if step > 2 else 0, step):
                k.set(x, y, z, STONE)
            k.set(x, step, z, SNOW if wave(x, z) > 0.12 else FIRN)
            if step == 1 and wave(z, x) > 0.5:
                k.set(x, 2, z, layer(1 + int(5 * wave(x * 3, z))))
    # He let go of a brush and two pots, and somebody goes round under it all with a lamp in the evening.
    k.fill(24, 2, 18, 36, 2, 18, 'stripped_spruce_wood[axis=x]').fill(37, 2, 17, 38, 3, 19, 'polished_blackstone').fill(39, 2, 17, 43, 3, 19, 'brown_wool').fill(44, 2, 17, 45, 2, 19, 'red_wool')
    for x, z, colour in ((52, 17, 'red'), (74, 21, 'light_blue')):
        k.drum(x, 2, 4, z, 2.4, 'light_gray_concrete', inside=colour + '_concrete')
        for i in range(9):
            for j in range(-2, 3):
                if wave(i, j, x) > i / 9 - 0.15 and abs(j) < 3 - i * 0.2:
                    k.set(x + 3 + i, 1, z + j, colour + '_concrete_powder').unset(x + 3 + i, 2, z + j, x + 3 + i, 2, z + j)
    k.fill(49, 2, 13, 55, 3, 15, SNOW).fill(14, 2, 14, 17, 3, 16, SNOW)
    for x in range(20, 86, 7):
        for z in (17, 27, 36):
            if x not in (48, 69) or z != 36:
                k.set(x, 2, z, 'cobbled_deepslate_wall').set(x, 3, z, 'lantern')
    # No crack in its sides that somebody could slip into and not climb out of again.
    top = lambda x, z: max((y for y in range(S + 1) if not k.empty(x, y, z)), default=0)  # noqa: E731
    for x, z in [(x, z) for x in range(12, 89) for z in range(12, 40) if k.empty(x, S, z)]:
        round_it = min(top(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if round_it >= top(x, z) + 2:
            k.fill(x, top(x, z), z, x, round_it - 1, z, STONE).set(x, round_it, z, SNOW)


def board(k):
    """The board itself: a frame two thick, the picture in front, bare planks behind."""
    lo, hi = S - 6, S + 32
    k.fill(X0, lo, Z0, X1, hi, Z1, PLANK).air(X0 + 2, lo + 2, Z0 + 1, X1 - 2, hi - 2, Z1 - 1)
    for u in range(X0 + 2, X1 - 1):
        for y in range(lo + 2, hi - 1):
            k.set(u, y, Z0, 'dark_oak_log[axis=y]' if (u - X0) % 9 == 4 else 'spruce_planks' if wave(u // 2, 5) > 0.45 else 'stripped_spruce_wood')
    for f in FLOORS[1:]:
        k.fill(X0 + 2, S + f, Z0 + 1, X1 - 2, S + f, Z1 - 1, PLANK)
    names = {'HIDE': HIDE, 'PALE': PALE, 'SHADE': SHADE, 'FLESH': FLESH, 'LOZENGE': 'red_stained_glass', 'SUN': 'yellow_stained_glass', 'PUPIL': 'black_stained_glass'}
    for (u, v), (block, out) in picture().items():
        if not (0 <= u < WIDE and 0 <= v < HIGH):
            continue
        x, y = X0 + 2 + u, lo + 2 + v
        if block in ('LOZENGE', 'PUPIL') and y - S not in FLOORS:
            k.air(x, y, Z1, x, y, Z1 + out - 1).set(x, y, Z1 + out, names[block])
        elif block == 'LOZENGE':
            k.fill(x, y, Z1, x, y, Z1 + out, CLOTH)
        else:
            k.fill(x, y, Z1, x, y, Z1 + out, names.get(block, block))
    # Where the paint has come up in blisters the board shows, and in the middle of some of them somebody has cut a window.
    for u, v, r, open_ in ((3, 13, 2.2, 1), (57, 11.5, 2.4, 1), (18.5, 6.3, 1.4, 0), (59.5, 21, 2.2, 1), (9.5, 14.2, 1.7, 1), (47.5, 11.6, 1.3, 0), (3.5, 5.8, 1.6, 1), (28.5, 5.6, 1.2, 0), (56.5, 30.5, 2.1, 1), (52.5, 5.8, 2.2, 1), (3.6, 20.4, 1.5, 0), (56, 1.6, 1.3, 1), (6, 1.3, 1.2, 1)):
        for du in range(-3, 4):
            for dv in range(-3, 4):
                d = math.hypot(du, dv * 1.15) + 0.7 * wave(du + u, dv + v) - 0.35
                x, y = int(X0 + 2 + u) + du, int(lo + 2 + v) + dv
                if d > r or y <= lo + 1 or y >= hi - 1 or not X0 + 2 <= x <= X1 - 2:
                    continue
                front = next((z for z in range(Z1 + 8, Z1 - 1, -1) if not k.empty(x, y, z)), Z1)
                if open_ and d <= r - 1.05 and y - S not in FLOORS:
                    k.air(x, y, Z1 + 1, x, y, front) if front > Z1 else None
                    k.set(x, y, Z1, 'yellow_stained_glass_pane')
                else:
                    k.set(x, y, front, WOOD)
    # The frame, a hand further out than everything, with iron on its corners.
    for x0, y0, x1, y1, log in ((X0, lo, X1, lo + 1, BEAM_X), (X0, hi - 1, X1, hi, BEAM_X), (X0, lo + 2, X0 + 1, hi - 2, POST), (X1 - 1, lo + 2, X1, hi - 2, POST)):
        for z in (Z0 - 1, Z0, Z1, Z1 + 1):
            k.fill(x0, y0, z, x1, y1, z, log)
        k.fill(x0, y0, Z0 + 1, x1, y1, Z1 - 1, log)
    for x in (X0, X1 - 2):
        for y in (lo, hi - 2):
            for z in (Z0 - 2, Z1 + 2):
                k.fill(x, y, z, x + 2, y + 2, z, IRON)
                k.set(x + 1, y + 1, z, 'gray_concrete')
    k.fill(X0, lo + 1, Z1 + 2, X1, lo + 1, Z1 + 2, 'yellow_terracotta').fill(X0, hi - 1, Z1 + 2, X1, hi - 1, Z1 + 2, 'yellow_terracotta')
    k.fill(X0 + 1, lo, Z1 + 2, X0 + 1, hi, Z1 + 2, 'yellow_terracotta').fill(X1 - 1, lo, Z1 + 2, X1 - 1, hi, Z1 + 2, 'yellow_terracotta')
    for x in (X0, X1 - 2):
        for y in (lo, hi - 2):
            k.fill(x, y, Z1 + 2, x + 2, y + 2, Z1 + 2, IRON).set(x + 1, y + 1, Z1 + 3, 'polished_blackstone_button[face=wall,facing=south]')


def castle(k):
    """The castle on his back. It is higher than the picture, so its towers go on over the frame, and one can go up in them."""
    base, top = S + 19, S + 34
    k.fill(29, S + 18, Z1 + 1, 63, S + 18, Z1 + 5, BEAM_X).fill(28, S + 19, Z1 + 1, 64, S + 19, Z1 + 5, 'dark_oak_planks')
    for x in range(28, 65, 3):
        k.set(x, S + 19, Z1 + 5, GOLD).set(x + 1, S + 17, Z1 + 5, 'dark_oak_stairs[facing=north,half=top]')
    k.fill(31, base + 1, Z1 + 1, 61, top - 1, Z1 + 3, WALLS)
    for x in range(31, 62):
        for z in (Z1 + 1, Z1 + 3):
            if x % 2:
                k.set(x, top, z, 'stone_brick_wall' if z == Z1 + 1 else WALLS)
        k.set(x, base + 7, Z1 + 3, 'stone_bricks')
    for x in (39, 40, 52, 53):
        for y in (S + 22, S + 28):
            k.air(x, y, Z1, x, y + 1, Z1 + 3).fill(x, y, Z1 + 2, x, y + 1, Z1 + 2, PANE)
    for x in (39, 52):
        for y in (S + 22, S + 28):
            k.set(x, y + 2, Z1 + 3, 'stone_brick_stairs[facing=east,half=top]').set(x + 1, y + 2, Z1 + 3, 'stone_brick_stairs[facing=west,half=top]')
            k.set(x, y - 1, Z1 + 4, 'stone_brick_slab[type=top]').set(x + 1, y - 1, Z1 + 4, 'stone_brick_slab[type=top]')
    # The gatehouse with a balcony over the cloth.
    k.fill(42, base + 1, Z1 + 1, 50, top + 1, Z1 + 5, WALLS)
    for y in range(base + 1, top + 2):
        for x in (42, 50):
            k.set(x, y, Z1 + 5, 'stone_bricks')
    for x in range(42, 51, 2):
        k.set(x, top + 2, Z1 + 5, WALLS).set(x, top + 2, Z1 + 1, WALLS)
    for z in (Z1 + 3,):
        k.set(42, top + 2, z, WALLS).set(50, top + 2, z, WALLS)
    k.air(44, S + 21, Z1, 48, S + 24, Z1 + 5).air(45, S + 25, Z1, 47, S + 25, Z1 + 5)
    for x, face in ((44, 'west'), (48, 'east')):
        k.set(x, S + 25, Z1 + 5, 'stone_brick_stairs[facing=%s,half=top]' % face)
    k.fill(43, S + 20, Z1 + 1, 49, S + 20, Z1 + 8, 'dark_oak_planks')
    k.rail([(43, Z1 + 6), (43, Z1 + 8), (49, Z1 + 8), (49, Z1 + 6)], S + 21, 'dark_oak_fence')
    for x in (43, 49):
        k.set(x, S + 22, Z1 + 8, 'lantern').set(x, S + 19, Z1 + 6, 'dark_oak_stairs[facing=north,half=top]').set(x, S + 19, Z1 + 7, 'dark_oak_stairs[facing=north,half=top]')
    k.fill(45, S + 28, Z1 + 5, 47, S + 30, Z1 + 5, 'red_wool').set(46, S + 29, Z1 + 5, GOLD).set(46, S + 27, Z1 + 5, 'red_wool')
    # The two towers.
    for cx, cloth in ((34, 'blue'), (58, 'red')):
        cz = Z1
        for y in range(S + 20, S + 39):
            for x in range(cx - 6, cx + 7):
                for z in range(cz - 6, cz + 7):
                    d = math.hypot(x - cx, z - cz)
                    over = y > S + 32
                    r = 4.7 if y < S + 37 else 5.4
                    if d <= r and (over or z > Z1):
                        k.set(x, y, z, 'air' if d <= 3.6 and over and y != S + 37 else 'stone_bricks' if y in (S + 26, S + 33, S + 37) else WALLS)
        for a in range(16):
            t = math.tau * a / 16
            if a % 2 == 0:
                k.set(cx + round(5.1 * math.cos(t)), S + 38, cz + round(5.1 * math.sin(t)), WALLS).set(cx + round(5.1 * math.cos(t)), S + 39, cz + round(5.1 * math.sin(t)), 'stone_brick_wall')
        for y in (S + 22, S + 28, S + 34):
            k.fill(cx, y, cz + 4, cx, y + 2, cz + 4, PANE if y > S + 32 else 'black_concrete').set(cx, y + 3, cz + 5, 'stone_brick_slab[type=bottom]').set(cx, y - 1, cz + 5, 'stone_brick_slab[type=top]')
        for x in (cx - 4, cx + 4):
            k.fill(x, S + 34, cz, x, S + 36, cz, PANE)
        k.fill(cx, S + 34, cz - 4, cx, S + 35, cz - 4, PANE)
        for j, y in enumerate(range(S + 31, S + 22, -1)):
            for i in (-1, 0, 1):
                if (j < 8 or i == 0) and i:
                    k.set(cx + i * 2, y, cz + 5, cloth + '_wool' if (j + i) % 4 else GOLD)
        k.fill(cx, S + 38, cz, cx, S + 41, cz, 'dark_oak_fence')
        way = 1 if cx < 46 else -1
        for i in range(1, 5):
            k.fill(cx + way * i, S + 41 - (i > 2), cz, cx + way * i, S + 41, cz, cloth + '_wool')
        k.set(cx, S + 36, cz, 'lantern[hanging=true]')


def comes_out(k):
    """His near fore leg has stepped down into the yard and has the door in it, in the middle nail. The trunk came after it, to see who is there."""
    a, b = (60.5, S + 9.2, Z1 + 2), (60.5, S + 3.4, Z1 + 14)
    for x in range(52, 70):
        for y in range(S + 1, S + 17):
            for z in range(Z1 + 1, Z1 + 24):
                p = (x + 0.5, y + 0.5, z + 0.5)
                leg = min(capsule(p, a, b, 5.3, 4.6), math.dist(p, (60.5, S + 9.6, Z1 + 1)) - 6.4)
                foot = math.hypot(p[0] - 60.5, p[2] - (Z1 + 15.5)) - (5.9 if y < S + 3 else 5.5 if y < S + 5 else 4.9)
                if min(leg, foot if y < S + 6 else 9) < 0:
                    k.set(x, y, z, SHADE if y < S + 4 and wave(x, y, z) > 0.62 or z < Z1 + 5 and y < S + 7 else HIDE)
    # Wrinkles over the foot, and a rivet of gold at the knee as all of them have it.
    for t in range(0, 360, 4):
        x, z = 60.5 + math.cos(math.radians(t)) * 5.0, Z1 + 15.5 + math.sin(math.radians(t)) * 5.0
        if not k.empty(int(x), S + 6, int(z)):
            k.set(int(x), S + 6, int(z), LINE)
    for i, deg in enumerate((18, 52, 90, 128, 162)):
        t = math.radians(deg)
        for w in (-1, 0, 1) if deg != 90 else ():
            x, z = 60.5 + math.cos(t) * 6.2 - math.sin(t) * w, Z1 + 15.5 + math.sin(t) * 6.2 + math.cos(t) * w
            for y in range(S + 1, S + 4 - (abs(w) == 1)):
                k.set(int(x), y, int(z), 'calcite')
    # The way in: a hall in his foot and a stair up the inside of the leg to the taproom.
    zf = Z1 + 21
    k.fill(58, S + 1, zf - 1, 62, S + 4, zf - 1, 'calcite').fill(59, S + 5, zf - 1, 61, S + 5, zf - 1, 'calcite')
    k.fill(58, S + 1, zf, 58, S + 4, zf, 'calcite').fill(62, S + 1, zf, 62, S + 4, zf, 'calcite').fill(59, S + 5, zf, 61, S + 5, zf, 'calcite')
    k.fill(57, S, Z1 + 11, 63, S, zf + 1, 'spruce_planks')
    for x in range(57, 64):
        for z in range(Z1 + 11, zf - 1):
            if math.hypot(x + 0.5 - 60.5, z + 0.5 - (Z1 + 15.5)) < 4.2:
                k.air(x, S + 1, z, x, S + 4, z)
    k.air(59, S + 1, zf - 1, 61, S + 3, zf)
    k.set(59, S + 4, zf, 'smooth_quartz_stairs[facing=west,half=top]').set(61, S + 4, zf, 'smooth_quartz_stairs[facing=east,half=top]').set(60, S + 4, zf, 'lantern[hanging=true]')
    k.fill(59, S + 4, zf - 1, 61, S + 4, zf - 1, 'calcite')
    k.door(59, S + 1, zf - 1, 'south', 'dark_oak_door', opened=True).door(61, S + 1, zf - 1, 'south', 'dark_oak_door', opened=True)
    k.set(61, S + 1, zf - 1, 'dark_oak_door[facing=north,half=lower,hinge=right,open=true]').set(61, S + 2, zf - 1, 'dark_oak_door[facing=north,half=upper,hinge=right,open=true]')
    k.set(59, S + 1, zf - 1, 'dark_oak_door[facing=north,half=lower,hinge=left,open=true]').set(59, S + 2, zf - 1, 'dark_oak_door[facing=north,half=upper,hinge=left,open=true]')
    k.fill(59, S + 3, zf - 1, 61, S + 3, zf - 1, PANE)
    for i in range(12):
        # Six steps up and flat ground after them, through his knee and his shoulder.
        z = Z1 + 11 - i
        y = S + 1 + min(i, 5)
        k.air(59, y + 1 if i < 6 else S + 7, z, 61, (y + 4) if i < 6 else S + 10, z)
        if i < 6:
            for x in (59, 60, 61):
                k.fill(x, S, z, x, y - 1, z, PLANK).set(x, y, z, 'spruce_stairs[facing=north]')
        else:
            k.fill(59, S + 6, z, 61, S + 6, z, 'spruce_planks')
    k.air(59, S + 7, Z1, 61, S + 9, Z1)
    k.set(60, S + 10, Z1 + 3, 'lantern[hanging=true]').set(60, S + 11, Z1 + 3, 'dark_oak_planks').set(61, S + 4, Z1 + 17, 'lantern[hanging=true]')
    k.fill(58, S + 1, Z1 + 13, 58, S + 1, Z1 + 16, 'dark_oak_stairs[facing=west]').set(63, S + 1, Z1 + 15, 'barrel[facing=up]').set(63, S + 2, Z1 + 15, 'candle[candles=2,lit=true]')
    # The trunk: out of the board, down to the snow and up again at its end, with the lamp for the door in it.
    path = [(72.5, S + 11.5, Z1 + 3, 3.4), (75, S + 11.5, Z1 + 8, 3.1), (76.8, S + 8.5, Z1 + 13, 2.7), (76.5, S + 5, Z1 + 17, 2.4), (74.5, S + 3.0, Z1 + 20.5, 2.1), (71.5, S + 3.4, Z1 + 23, 1.8), (69.2, S + 5.8, Z1 + 24, 1.5), (68.6, S + 8.6, Z1 + 24, 1.35)]
    for x in range(64, 82):
        for y in range(S + 1, S + 17):
            for z in range(Z1 + 1, Z1 + 28):
                p = (x + 0.5, y + 0.5, z + 0.5)
                d, at = min((capsule(p, m[:3], n[:3], m[3], n[3]), i) for i, (m, n) in enumerate(zip(path, path[1:])))
                if d < 0 and k.empty(x, y, z):
                    k.set(x, y, z, FLESH if at == 6 and y > S + 7 else LINE if (y * 2 + z) % 7 == 0 and at < 6 else HIDE)
    k.set(68, S + 10, Z1 + 24, 'lantern')
    # The tusk on this side. It came out as well.
    for i in range(40):
        t = i / 39
        x, y, z = 70.5 + 9.5 * t, S + 8.2 - 3.0 * math.sin(t * math.pi * 0.62) + 6.5 * t ** 2.4, Z1 + 5 + 9 * math.sin(t * math.pi * 0.5)
        k.ball(x, y, z, 1.1 * (1 - t) + 0.2, 'bone_block')


def rooms(k):
    """Six floors in a board fourteen thick. The stairs go up along the back of it."""
    in0, in1 = 21, 32
    brick = {'bricks': 4, 'granite': 1}
    # -- in the snow the painter put under his feet: the cellar
    y = S - 4
    for x in (40, 62):
        k.fill(x, y, in0, x, y + 3, in1, PLANK).air(x, y, 25, x, y + 2, 26)
    for x in (43, 48, 53):
        # Ale for thirty seven, by the elephant.
        for z in (22, 28):
            k.fill(x, y, z, x + 3, y + 2, z + 3, 'spruce_planks').fill(x, y + 1, z, x + 3, y + 1, z + 3, 'polished_blackstone')
            k.set(x + 1, y + 1, z + (3 if z == 22 else 0), 'barrel[facing=%s]' % ('south' if z == 22 else 'north'))
    k.crates(20, y, 24, 14, spread=7).crates(30, y, 28, 14, spread=4)
    k.fill(31, y, 30, 38, y + 1, 32, 'spruce_wood[axis=z]').fill(33, y + 2, 31, 37, y + 2, 32, 'spruce_wood[axis=z]')
    k.fill(72, y, 21, 80, y, 24, 'hay_block').fill(74, y + 1, 21, 80, y + 1, 22, 'hay_block').fill(76, y, 30, 80, y + 1, 32, 'packed_ice').set(75, y, 32, 'cauldron')
    k.loot(79, y, 27, 'west', 'crossing_inn', kind='barrel')
    k.set(66, S - 5, 27, 'air').fill(66, 1, 28, 66, S - 5, 28, POST)
    k.ladder(66, 27, 2, S - 5, 'north')
    k.fill(65, y, 26, 67, y, 26, 'spruce_fence').set(65, y, 27, 'spruce_fence').set(65, y, 28, 'spruce_fence')
    lights(k, S - 1, 26, 22, 29, 36, 43, 51, 58, 65, 72, 78)
    lights(k, S - 1, 30, 25, 58, 68)
    lights(k, S - 1, 22, 36, 58, 68)
    k.flight(24, y, 21, 'east', 5, 2, 'spruce_stairs')
    # -- between his legs: the gate for goods, the pegs and the kitchen
    y = S + 1
    k.rail([(23, 21), (23, 23), (28, 23)], y, 'spruce_fence')
    for x in (39, 53):
        k.fill(x, y, in0, x, y + 4, in1, PLANK).air(x, y, 25, x, y + 2, 26)
    # Thirty seven pegs: two rows with a window in the lower one, and over them the peg of the one who walks in front.
    for x in range(20, 39):
        for row in (S + 4, S + 3):
            if row == S + 4 or x not in (33, 34):
                k.set(x, row, in0, 'tripwire_hook[facing=south]')
    k.set(29, S + 5, in0, 'tripwire_hook[facing=south]')
    k.fill(31, y, 31, 37, y, 32, 'dark_oak_slab[type=top]').set(32, y + 1, 32, 'candle[candles=2,lit=true]').set(34, y + 1, 32, 'flower_pot')
    k.fill(20, y, 31, 27, y, 32, 'red_wool').fill(20, y + 1, 32, 25, y + 1, 32, 'blue_wool').fill(29, y, 25, 34, y, 25, 'spruce_stairs[facing=south]')
    k.note(36, y, 30, 'Pegs', 'Thirty seven, numbered from the left. One each. Cloth, bells, ladder, castle.', 'They have written that the castles stay on at night. I have left the pegs. Somebody may change their mind.',
           'One rack each in the yard, eleven by seven. That is the measure on the sign and I have built to the sign.', facing='north')
    k.air(43, y, Z1, 47, y + 3, Z1 + 8).fill(42, y, Z1, 42, y + 4, Z1, POST).fill(48, y, Z1, 48, y + 4, Z1, POST).fill(42, y + 4, Z1, 48, y + 4, Z1, BEAM_X)
    k.fill(43, S, Z1 + 1, 47, S, Z1 + 7, 'spruce_planks').fill(43, S - 1, Z1 + 2, 43, S - 1, Z1 + 7, BEAM_Z).fill(47, S - 1, Z1 + 2, 47, S - 1, Z1 + 7, BEAM_Z)
    for x in (42, 48):
        k.fill(x, S, Z1 + 1, x, S, Z1 + 6, BEAM_Z).fill(x, y, Z1 + 1, x, y, Z1 + 6, 'dark_oak_fence').fill(x, y + 1, Z1 + 6, x, y + 4, Z1 + 6, 'iron_chain[axis=y]')
        k.fill(x, y + 5, Z1 + 1, x, y + 5, Z1 + 6, BEAM_Z).set(x, y + 3, Z1 + 1, 'wall_torch[facing=south]' if k.empty(x, y + 3, Z1 + 1) else k.b.grid.get((x, y + 3, Z1 + 1), 'air'))
    k.flight(40, y, 21, 'east', 6, 2, 'spruce_stairs')
    k.crates(49, y, 28, 9, spread=3)
    k.hearth(72, y, 21, 'south', brick, top='brick_slab[type=bottom]', w=7, h=4)
    for x in (62, 64, 66, 78, 80):
        k.set(x, y, 21, 'smoker[facing=south,lit=true]' if x % 4 else 'water_cauldron[level=3]')
    k.fill(56, y, 21, 60, y + 2, 21, 'barrel[facing=south]')
    k.table(60, y, 27, 14, 2, 'spruce', things=('cake', 'flower_pot', 'cake', 'candle[candles=2,lit=true]', 'cake', 'flower_pot', 'cake'))
    k.shelves(80, y, 31, 'west', 7, 3, extra=('barrel', 'decorated_pot'))
    k.fill(56, y, 31, 59, y, 32, 'hay_block').set(57, y + 1, 32, 'hay_block').crates(64, y, 30, 6, spread=2).crates(72, y, 30, 6, spread=2)
    lights(k, S + 5, 26, 22, 30, 37, 45, 51, 57, 65, 71, 78)
    lights(k, S + 5, 22, 33, 48, 58)
    lights(k, y + 3, Z1 + 1, 43, 47)
    # -- in the middle of him: the taproom, with the table
    y = S + 7
    k.rail([(40, 21), (40, 23), (45, 23)], y, 'spruce_fence')
    for x in range(24, 63):
        for z in (27, 28):
            k.set(x, y, z, 'dark_oak_stairs[facing=%s,half=top]' % ('west' if x == 24 else 'east') if x in (24, 62) else 'dark_oak_slab[type=top]')
        if 25 <= x <= 61:
            # All of them on one side, as in the pictures of large dinners.
            k.set(x, y, 26, 'dark_oak_stairs[facing=north]').set(x, y + 1, 27, 'flower_pot')
        if x % 6 == 1:
            k.set(x, y + 1, 28, 'candle[candles=4,lit=true]')
    k.hearth(19, y, 27, 'east', brick, top='brick_slab[type=bottom]', w=7, h=5)
    k.fill(19, y + 5, 24, 19, y + 6, 30, brick)
    for x in (30, 38, 46, 54, 66):
        for z in (21, 32):
            if k.empty(x, y, z):
                k.fill(x, y, z, x, y + 6, z, POST)
        k.fill(x, y + 6, 21, x, y + 6, 32, BEAM_Z)
    for x in (26, 34, 42, 50, 58):
        k.chandelier(x, y + 6, 27, drop=2, r=2, arm='dark_oak_fence')
    # Sideboards along the back, and over them the mugs, one for each and one that is missing.
    mugs = 0
    for a, b in ((22, 29), (31, 37), (48, 53)):
        for x in range(a, b + 1):
            k.set(x, y, 21, 'dark_oak_stairs[facing=%s,half=top]' % ('west' if x == a else 'east') if x in (a, b) else 'barrel[facing=south]' if x % 3 == 1 else 'dark_oak_slab[type=top]')
            if x % 3 != 1 and wave(x, 3) > 0.35:
                k.set(x, y + 1, 21, ('candle[candles=3,lit=true]', 'flower_pot', 'cake', 'decorated_pot')[x % 4])
            k.set(x, y + 3, 21, 'spruce_slab[type=top]')
            if mugs < 36 and k.empty(x, y + 4, 21):
                k.set(x, y + 4, 21, 'flower_pot')
                mugs += 1
    k.fill(70, y, 24, 70, y, 32, 'dark_oak_planks').set(70, y, 24, 'dark_oak_fence_gate[facing=north,open=true]').set(70, y + 1, 26, 'flower_pot').set(70, y + 1, 29, 'candle[candles=3,lit=true]').set(70, y + 1, 31, 'flower_pot')
    for z in range(25, 32, 2):
        k.set(69, y, z, 'dark_oak_stairs[facing=west]')
    k.fill(79, y, 23, 80, y + 2, 32, ['barrel[facing=west]', 'barrel[facing=west]', 'spruce_planks']).fill(75, y, 21, 78, y + 3, 21, 'chiseled_bookshelf[facing=south,slot_1_occupied=true,slot_4_occupied=true]')
    lights(k, y + 6, 27, 67, 73, 78)
    lights(k, y + 6, 23, 26, 34, 42, 50, 62)
    lights(k, y + 6, 31, 22, 50, 57)
    k.set(73, y, 30, 'water_cauldron[level=2]').loot(76, y, 32, 'north', 'crossing_inn')
    k.fill(56, y, 31, 57, y, 31, 'dark_oak_slab[type=top]').set(56, y + 1, 31, 'bell[attachment=floor,facing=south]')
    k.note(55, y, 31, 'Guest Book', 'Rooms: 9. Racks: 37. All of it is booked and none of it is taken.',
           'A party of thirty seven, travelling together. Coming up from the lake. They wrote ahead. They said by evening.',
           'Evening. Table laid, racks swept, fires lit. It is snowing a little on the road.', 'Evening. Lit the lamps along the road again, every fourth post, so they can see the way.', 'Evening.',
           'Evening. I went down as far as the last bend. One can hear the bells from there. They cannot be long.', facing='north')
    k.rug(58, 29, 62, 32, y, 'red', edge='black')
    k.flight(66, y, 22, 'west', 8, 2, 'spruce_stairs')
    # -- along his back: nine rooms and a passage
    y = S + 15
    k.rail([(64, 21), (64, 23), (59, 23)], y, 'spruce_fence')
    k.fill(19, y, 25, 80, y + 4, 25, PLASTER_IN)
    for i in range(9):
        a = 19 + 7 * i
        if i:
            k.fill(a - 1, y, 26, a - 1, y + 4, in1, PLASTER_IN)
        k.door(a + 4, y, 25, 'north', 'spruce_door')
        k.bed(a, y, 30, 'south', BEDS[i]).set(a + 1, y, 31, 'barrel[facing=up]').set(a + 1, y + 1, 31, 'candle[lit=true]')
        k.rug(a + 2, 27, a + 5, 30, y, BEDS[i], edge='light_gray')
        k.set(a + 3, y + 4, 28, 'lantern[hanging=true]')
        if i != 7:
            k.set(a + 5, y, 32, ('decorated_pot', 'spruce_stairs[facing=south]', 'cauldron', 'chiseled_bookshelf[facing=north,slot_2_occupied=true]')[i % 4])
    k.set(70, y, 31, 'spruce_stairs[facing=north]').set(71, y, 31, 'spruce_stairs[facing=north]')
    k.note(73, y, 31, 'Room 8', 'The best room. It has the eye. A guest who sits here can see everybody who comes to the door and the guest\'s own bed at the same time.',
           'Please do not wave. It moves him.', facing='north')
    lights(k, y + 4, 23, 22, 38, 46, 54, 68, 76)
    k.fill(20, y, 24, 57, y, 24, 'red_carpet').fill(66, y, 24, 79, y, 24, 'red_carpet')
    k.flight(30, y, 21, 'east', 6, 2, 'spruce_stairs')
    # -- the castle: the counting room behind the sun, the painter, and what has been left behind
    y = S + 21
    k.rail([(30, 21), (30, 23), (35, 23)], y, 'spruce_fence')
    for x in (29, 64):
        k.fill(x, y, in0, x, y + 4, in1, PLASTER_IN).air(x, y, 25, x, y + 2, 26)
    k.fill(22, y, 27, 26, y, 27, 'dark_oak_slab[type=top]').set(23, y + 1, 27, 'candle[candles=3,lit=true]').set(25, y + 1, 27, 'flower_pot').set(24, y, 28, 'dark_oak_stairs[facing=south]')
    k.shelves(19, y, 24, 'east', 6, 3).loot(28, y, 31, 'west', 'crossing_inn').rug(21, 28, 27, 31, y, 'yellow', edge='orange')
    lights(k, y + 4, 25, 23)
    for x, art in ((36, ('gg.', 'ggr', '.g.')), (51, ('.c.', 'rr.', 'gg.')), (56, ('...', '.k.', '...'))):
        # Three that were not good enough. In the last of them he has gone too far away.
        k.fill(x, y, 24, x, y, 24, 'dark_oak_fence').fill(x + 2, y, 24, x + 2, y, 24, 'dark_oak_fence')
        for row, line in enumerate(art):
            for col, ch in enumerate(line):
                k.set(x + col, y + 3 - row, 24, WOOL.get(ch, 'light_blue_wool'))
    for x, colour in ((39, 'red'), (41, 'light_blue'), (52, 'gray'), (54, 'pink')):
        k.fill(x, y, 30, x, y, 31, colour + '_concrete').set(x, y + 1, 30, 'spruce_trapdoor[facing=north,half=bottom,open=false]').set(x + 1, y, 31, colour + '_carpet')
    k.fill(31, y, 29, 31, y, 32, 'dark_oak_slab[type=top]').set(31, y + 1, 29, 'red_candle[candles=3]').set(31, y + 1, 30, 'flower_pot').set(31, y + 1, 32, 'light_gray_candle[candles=2]')
    k.note(33, y, 30, 'The Painter\'s Bill', 'To one sign for an inn, oil on board, eleven by seven. An elephant with a castle. The customer says he has never seen one. Nor have I.',
           'To doing the legs again. The customer says they look as if they were walking. I said that is what legs look like.', 'To doing the eye again. It follows you to the door.',
           'To thirty six more of them. The customer says one will do. I said they do not like to be alone up there.', 'To a road for them. No charge. It was hardly any trouble once I had begun.',
           'To one more, large, for people who come from the other side. The leg is not my fault.', facing='north')
    k.bed(60, y, 30, 'south', 'white').loot(62, y, 32, 'north', 'crossing_inn').set(61, y, 31, 'barrel[facing=up]').set(61, y + 1, 31, 'candle[candles=2,lit=true]')
    lights(k, y + 4, 27, 33, 40, 46, 52, 60)
    lights(k, y + 4, 22, 40, 48, 55)
    k.flight(62, y, 22, 'west', 6, 2, 'spruce_stairs')
    k.shelves(80, y, 31, 'west', 8, 3, gaps=0.6, extra=('barrel', 'decorated_pot', 'spruce_planks'))
    k.fill(66, y, 32, 74, y, 32, 'barrel[facing=north]').fill(67, y + 1, 32, 73, y + 1, 32, ['barrel[facing=north]', 'light_gray_wool', 'brown_wool'])
    k.fill(70, y, 27, 74, y, 28, 'dark_oak_slab[type=top]').set(70, y + 1, 27, 'flower_pot').set(74, y + 1, 28, 'candle[candles=2,lit=true]')
    k.note(72, y, 29, 'Lost Property', 'One boot, left. Handed in by nobody. It is where he said he lost it. It would not go through the door.',
           'One glove, left, red. The same. Some people have put up in it, I hear. I have told them it belongs to somebody.', 'One mug, not finished. The same.',
           'The owner has been written to. He writes that they are his and that he told us so. He does not write how he means to carry them.', facing='south')
    lights(k, y + 4, 26, 68, 76)
    # -- under the edge of the frame: blankets for thirty seven
    y = S + 27
    k.rail([(62, 21), (62, 23), (57, 23)], y, 'spruce_fence')
    n = 0
    for x in range(21, 80, 4):
        for z in (26, 29, 32):
            if n < 37 and k.empty(x, y, z) and not 32 <= x <= 36 and not 56 <= x <= 60:
                k.fill(x, y, z, x + 1, y, z, ('red_carpet', 'light_gray_carpet', 'brown_carpet')[(x + z) % 3])
                n += 1
    for cx in (34, 58):
        k.fill(cx, y, 29, cx, y + 5, 29, POST).air(cx, S + 31, 30, cx, S + 33, 30)
        k.ladder(cx, 30, y, S + 33, 'south').air(cx, S + 37, 36, cx, S + 37, 36)
        k.ladder(cx + 2, 36, S + 33, S + 37, 'north')
    k.loot(20, y, 23, 'east', 'crossing_inn').loot(79, y, 24, 'west', 'crossing_inn', kind='barrel')
    k.crates(66, y, 21, 9, spread=3).crates(24, y, 21, 9, spread=3)
    lights(k, y + 3, 27, 23, 30, 38, 46, 54, 62, 70, 77)
    lights(k, y + 3, 23, 33, 46, 53, 70)
    lights(k, y + 3, 31, 26, 42, 50, 66, 74)
    for f in (-4, 1, 7, 15, 21, 27):
        for z in (23, 30):
            glow(k, 21, z, 79, z, S + f + 2)
    for z in (Z1 + 3, Z1 + 8):
        glow(k, 60, z, 60, z, S + (9 if z == Z1 + 3 else 6))


PLASTER_IN = {'white_terracotta': 6, 'calcite': 1}


def behind(k):
    """The side nobody was meant to see: planks, two galleries, washing, chimneys and a hoist."""
    brick = {'bricks': 4, 'granite': 1}
    for y, xs in ((S - 3, (30, 50, 70)), (S + 2, (33, 57, 68)), (S + 9, (27, 35, 52, 74)), (S + 16, (22, 38, 47, 56, 68, 77)), (S + 22, (23, 33, 52, 70, 77)), (S + 28, (28, 41, 49, 70))):
        for x in xs:
            k.window(x, y, Z0, 'north', w=2, h=2, glass=PANE, sill='dark_oak_stairs', shutters='dark_oak_trapdoor')
    for f, door in ((6, 60), (20, 42)):
        k.fill(28, S + f, Z0 - 4, 73, S + f, Z0 - 1, 'spruce_planks').fill(28, S + f, Z0 - 4, 73, S + f, Z0 - 4, BEAM_X)
        k.rail([(28, Z0 - 1), (28, Z0 - 4), (73, Z0 - 4), (73, Z0 - 1)], S + f + 1, 'dark_oak_fence')
        for x in range(30, 74, 7):
            k.line((x, S + f - 4, Z0 - 1), (x, S + f - 1, Z0 - 4), 'dark_oak_log[axis=z]')
            k.fill(x, S + f + 2, Z0 - 4, x, S + f + 3, Z0 - 4, 'dark_oak_fence').set(x, S + f + 4, Z0 - 4, 'lantern') if (x - 30) % 14 == 0 else None
        k.air(door, S + f + 1, Z0, door, S + f + 2, Z0).door(door, S + f + 1, Z0, 'north', 'spruce_door')
    # The washing of nobody, thirty seven sheets less the ones there was no room for.
    for x in range(34, 66):
        if x % 4:
            k.set(x, S + 25, Z0 - 4, 'white_wool' if x % 8 < 4 else 'light_gray_wool').set(x, S + 24, Z0 - 4, 'white_wool' if x % 8 < 4 else 'light_gray_wool')
        k.set(x, S + 26, Z0 - 4, 'spruce_fence')
    for x in (34, 65):
        k.fill(x, S + 21, Z0 - 4, x, S + 26, Z0 - 4, 'dark_oak_fence')
    for x, low in ((20, S + 7), (71, S + 1)):
        k.fill(x, low - 2, Z0 - 3, x + 2, S + 35, Z0 - 1, brick)
        for i in range(-1, 4):
            for j in range(-1, 4):
                if i in (-1, 3) or j in (-1, 3):
                    k.set(x + i, S + 34, Z0 - 3 + j, 'brick_stairs[facing=%s,half=top]' % ('east' if i == -1 else 'west' if i == 3 else 'south' if j == -1 else 'north'))
        k.set(x + 1, S + 36, Z0 - 2, 'campfire[lit=true,signal_fire=true]')
        for i in range(3):
            k.set(x + i, low - 3, Z0 - 1, 'brick_stairs[facing=south,half=top]')
    k.fill(77, S + 30, Z0 - 7, 77, S + 30, Z0 - 1, BEAM_Z).fill(77, S + 18, Z0 - 7, 77, S + 29, Z0 - 7, 'iron_chain[axis=y]').fill(76, S + 15, Z0 - 8, 78, S + 17, Z0 - 6, ['spruce_planks', 'barrel[facing=up]'])
    k.line((77, S + 26, Z0 - 1), (77, S + 29, Z0 - 4), 'dark_oak_log[axis=z]')


def original(k, x, y, z):
    """The sign from D-12, hung along the yard with its low left corner at x, y, z. It is painted on the side that looks east."""
    for i in range(11):
        for j in range(7):
            k.set(x, y + j, z - i, 'dark_oak_planks' if i in (0, 10) or j in (0, 6) else BOARD if (i, j) in ((1, 4), (9, 2), (8, 5)) else 'light_blue_wool')
    for row, line in enumerate(ART):
        for col, ch in enumerate(line):
            if ch in WOOL:
                k.set(x + 1, y + 5 - row, z - col, WOOL[ch])
    k.set(x + 1, y + 4, z - 5, 'pink_wool').set(x + 1, y + 4, z - 6, 'pink_wool')
    return k


def bracket(k):
    """The arm all of it hangs from, and the two chains."""
    k.fill(1, S - 1, 22, 10, S + 2, 31, STONE).fill(2, S + 3, 23, 9, S + 4, 30, DARK)
    for x in range(1, 11):
        for z in range(22, 32):
            if (x in (1, 10) or z in (22, 31)) and (x + z) % 3 == 0:
                k.set(x, S + 3, z, 'cobbled_deepslate_slab[type=bottom]')
    k.fill(4, S + 3, 25, 7, S + 47, 28, POST)
    for y in (S + 5, S + 14, S + 23, S + 32, S + 41):
        k.fill(3, y, 24, 8, y, 29, IRON).fill(4, y, 25, 7, y, 28, POST)
    k.fill(0, S + 42, 25, 91, S + 45, 28, BEAM_X)
    for x in (12, 24, 40, 58, 75, 88):
        k.fill(x, S + 41, 24, x, S + 46, 29, IRON).fill(x, S + 42, 25, x, S + 45, 28, BEAM_X)
    # Iron below it, rolled up at both ends as a smith does it.
    for a in range(0, 100, 2):
        t = math.radians(a)
        k.set(8 + 9 * (1 - math.cos(t)), S + 32 + 9 * math.sin(t), 26, IRON).set(8 + 9 * (1 - math.cos(t)), S + 32 + 9 * math.sin(t), 27, IRON)
    for a in range(0, 560, 6):
        t, r = math.radians(a), 3.6 - a / 230
        for z in (26, 27):
            k.set(93 + r * math.cos(t) * 0.7 - 0.5, S + 38.4 + r * math.sin(t), z, IRON)
    k.ball(6, S + 47, 26.5, 2.2, 'waxed_cut_copper', squash=0.6)
    k.fill(92, S + 42, 25, 92, S + 45, 28, IRON)
    for x in (25, 74):
        # One link lies the other way in the next, as thick as a man.
        for y, flat in ((S + 33, True), (S + 37, False)):
            for i in range(-2, 3):
                for j in range(5):
                    if abs(i) == 2 or j in (0, 4):
                        a, b = (x + i, 26) if flat else (x, 26 + i)
                        k.set(a, y + j - (0 if flat else 1), b, IRON).set(a + (0 if flat else 1), y + j - (0 if flat else 1), b + (1 if flat else 0), IRON)
        k.fill(x, S + 41, 25, x + 1, S + 41, 28, IRON)


def yard(k):
    """In front of it: racks for thirty seven boards eleven by seven, and by itself on its own little arm the sign that began it."""
    for side, x0, x1, count, first in (('east', 1, 11, 19, 32), ('west', 84, 94, 18, 34)):
        face, last = (x1 if side == 'east' else x0), first + count * 2
        k.fill(x0, S, first, x1, S, last, 'spruce_planks')
        k.fill(x0, S + 1, first, x1, S + 8, last, {'spruce_planks': 5, 'stripped_spruce_wood': 1})
        k.ring(x0, S + 1, first, x1, S + 1, last, DARK)
        for i in range(count):
            z = first + 1 + i * 2
            k.air(x0 if side == 'west' else x0 + 1, S + 1, z, x1 if side == 'east' else x1 - 1, S + 7, z)
            back = x0 + 1 if side == 'east' else x1 - 1
            glow(k, (x0 + x1) // 2, z, (x0 + x1) // 2, z, S + 4)
            k.set(back, S + 1, z, 'hay_block').set(face, S, z, 'polished_deepslate').set(face, S + 7, z, 'iron_chain[axis=y]')
        for i in range(count + 1):
            k.fill(face, S + 1, first + i * 2, face, S + 8, first + i * 2, POST)
        k.fill(face, S + 8, first, face, S + 8, last, BEAM_Z)
        out = face + (1 if side == 'east' else -1)
        for i in range(0, count + 1, 6):
            k.set(out, S + 6, first + i * 2, 'dark_oak_fence').set(out, S + 5, first + i * 2, 'lantern[hanging=true]')
        # A roof of one slope, up from the yard, so that the snow goes the other way.
        for i in range(12):
            x = (x1 + 1 - i) if side == 'east' else (x0 - 1 + i)
            for z in range(first - 1, last + 2):
                if 0 <= x < k.size[0]:
                    k.set(x, S + 12 - i // 3, z, 'dark_oak_planks').set(x, S + 13 - i // 3, z, SNOW if first - 1 < z < last + 1 else 'dark_oak_slab[type=bottom]')
                    if x0 <= x <= x1 and z in (first, last):
                        k.fill(x, S + 9, z, x, S + 11 - i // 3, z, {'spruce_planks': 5, 'stripped_spruce_wood': 1})
        for z in range(first, last + 1, 6):
            k.fill(face, S + 9, z, face, S + 11, z, POST)
    # Somebody has put something away in the seventh from the house. Nobody sweeps that one.
    k.loot(3, S + 1, 45, 'east', 'crossing_inn', kind='barrel')
    # The sign, by itself, as it hung in the lane. Whoever comes in at the gate has it on his left and sees no more of it than its edge.
    x, z = 21, 62
    k.fill(x - 1, S + 1, z - 1, x + 1, S + 1, z + 1, STONE).fill(x, S + 1, z, x, S + 15, z, POST).fill(x, S + 13, z + 1, x, S + 13, z - 15, BEAM_Z)
    for a in range(0, 95, 6):
        t = math.radians(a)
        k.set(x, S + 8 + 4.6 * math.sin(t), z - 5 * (1 - math.cos(t)), 'polished_blackstone_wall' if a % 12 else IRON)
    k.set(x, S + 16, z, 'lantern').set(x, S + 13, z - 16, IRON)
    original(k, x, S + 4, z - 3)
    for at in (4, 12):
        k.fill(x, S + 11, z - at, x, S + 12, z - at, 'iron_chain[axis=y]')
    k.fill(x, S + 14, z + 1, x, S + 14, z - 16, 'dark_oak_slab[type=bottom]')
    for at in (2, 14):
        k.set(x, S + 12, z - at, 'lantern[hanging=true]')
    k.disc(x + 3, S, z - 8, 3.2, DARK)
    k.zone('subject', x + 2, S + 1, z - 8, x + 2, S + 1, z - 8)
    # A trough the length of a trunk, benches, wood, a stump with an axe, a sledge.
    k.fill(76, S + 1, 58, 81, S + 2, 60, STONE).fill(77, S + 2, 59, 80, S + 2, 59, 'packed_ice')
    k.fill(30, S + 1, 41, 36, S + 1, 41, 'spruce_stairs[facing=north]').fill(50, S + 1, 41, 53, S + 1, 41, 'spruce_stairs[facing=north]')
    k.fill(14, S + 1, 41, 19, S + 2, 43, 'spruce_wood[axis=x]').fill(14, S + 3, 42, 19, S + 3, 42, 'spruce_wood[axis=x]').set(22, S + 1, 43, 'stripped_spruce_log')
    for x, z in ((40, 46), (52, 52), (40, 62), (54, 64), (72, 66)):
        lamp(k, x, S + 1, z, h=5)
    for x in (42, 54):
        k.fill(x, S, 69, x + 1, S + 6, 70, STONE).fill(x, S + 7, 69, x + 1, S + 7, 70, DARK).set(x, S + 8, 69, 'lantern').set(x + 1, S + 8, 70, 'lantern')
    for a, b in ((14, 41), (56, 82)):
        k.fill(a, S, 70, b, S, 70, DARK).fill(a, S + 1, 70, b, S + 1, 70, STONE)
        for x in range(a, b + 1, 4):
            k.set(x, S + 2, 70, 'cobbled_deepslate_wall')
    for i, x in enumerate((45, 51)):
        stake(k, x, S + 1, 70, 2)
    fir(k, 15, S + 1, 67, 9, 2)
    fir(k, 80, S + 1, 66, 11)
    fir(k, 6, S + 1, 6, 15)
    fir(k, 90, S + 1, 22, 13)
    fir(k, 84, S + 1, 6, 11)
    glow(k, 74, 43, 80, 48, S + 3)
    # The edge of the hole has a rope along it. It is there for guests.
    for x in range(15, 83):
        if not 41 < x < 49 and not 55 <= x <= 66 and x % 5:
            k.soft(x, S + 1, 40, 'spruce_fence' if x % 5 in (0, 2) else 'air')


# the boot

NEAR = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if 0 < abs(a) + abs(b) + abs(c) < 3]


def hull(k, mask, paint, floor=0):
    """Makes walls of the outermost blocks of a shape and empties the rest. What is under floor counts as shape. Gives back what is inside."""
    inner = set()
    for x, y, z in sorted(mask):
        if any((x + a, y + b, z + c) not in mask and (y + b >= floor or (x + a, floor, z + c) not in mask) for a, b, c in NEAR):
            k.set(x, y, z, paint(x, y, z))
        else:
            inner.add((x, y, z))
            k.set(x, y, z, 'air')
    return inner


def ramp(x, *points):
    """A line through points, smooth at each of them."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x <= x1:
            t = max(0.0, min(1.0, (x - x0) / (x1 - x0)))
            return y0 + (y1 - y0) * t * t * (3 - 2 * t)
    return points[-1][1]


def boot(c):
    """The lengthsman lives in a boot. It was lost up here by a man who said it was a big one. Wool round the top, laces as thick as an arm, the stove in the toe,
    where one wants it, and on a mast beside it the sock, which tells him the wind."""
    W, H, D = 68, 46, 50
    k = Craft(c.build('crossing_lengthsman', (W, H, D), 'where the man lives who looks after the stakes and the lamps. He was given two miles of road and one shovel. The boot was already there and nobody has come back for it.'))
    k.ground(PACKED, edge=7)
    cz = 25.0
    wide = lambda x: ramp(x, (10, 0), (13, 5.6), (18, 7.9), (30, 7.0), (43, 9.6), (49, 8.8), (54, 5.6), (57, 0)) if 10 <= x <= 57 else 0  # noqa: E731
    high = lambda x: ramp(x, (10, 20), (28, 19), (37, 12.4), (44, 10.6), (50, 10), (57, 5))  # noqa: E731
    mask, sole = set(), set()
    for x in range(8, 60):
        w = wide(x + 0.5)
        for z in range(10, 41):
            off = abs(z + 0.5 - cz)
            if w > 0 and off < w + 1.4:
                sole.add((x, z))
            for y in range(4, 38):
                foot = w > 0 and (off / w) ** 2.5 + ((y + 0.5 - 4) / high(x + 0.5)) ** 2.5 < 1
                mid, rx, rz = 20.4 - 0.05 * (y - 18), ramp(y, (4, 9.4), (15, 8.0), (24, 8.4), (36, 10.0)), ramp(y, (4, 8.0), (15, 7.2), (24, 7.8), (36, 9.2))
                if foot or ((x + 0.5 - mid) / rx) ** 2 + ((z + 0.5 - cz) / rz) ** 2 < 1:
                    mask.add((x, y, z))

    def leather(x, y, z):
        n = wave(x, y, z)
        if x > 45 + 1.5 * math.sin(z * 0.7) and y < 14:
            return 'brown_terracotta' if n > 0.2 else 'brown_concrete'
        if 27 < x < 31 and y < 9 or x < 14 and y < 18:
            return 'brown_terracotta' if n > 0.3 else 'brown_wool'
        return 'brown_wool' if n > 0.55 else 'brown_concrete_powder' if n > 0.12 else 'packed_mud'
    inner = hull(k, mask, leather, 4)
    face = {}
    for x, y, z in mask:
        face[y, z] = max(face.get((y, z), 0), x)
    side = {}
    for x, y, z in mask:
        side[x, y] = max(side.get((x, y), 0), z)
    # The sole, with a heel and an arch one can crawl through, and a white seam all round.
    for x, z in sole:
        for y in (1, 2, 3):
            if y == 3 or x < 26 or x > 31:
                k.set(x, y, z, 'dark_oak_planks' if y == 3 else 'black_terracotta')
        if any((x + a, z + b) not in sole for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and (x + z) % 3:
            k.set(x, 3, z, 'white_terracotta')
    # A patch where it has been mended, sewn on with string.
    for x in range(36, 45):
        for y in range(6, 12):
            z = next((z for z in range(8, 26) if (x, y, z) in mask), None)
            if z:
                rim = x in (36, 44) or y in (6, 11)
                k.set(x, y, z, ('white_wool' if (x + y) % 2 else 'terracotta') if rim else {'terracotta': 3, 'packed_mud': 1})
    # The tongue and the laces over it. Each eye has a pane of glass in it.
    for y in range(13, 37):
        for z in range(21, 29):
            if (y, z) in face:
                k.set(face[y, z], y, z, 'brown_terracotta')
    rows = (15, 20, 25, 30)
    for y in rows:
        for z in (19, 30):
            x = face[y, z]
            for b, d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                k.set(face.get((y + b, z + d), x), y + b, z + d, 'waxed_copper_block')
            k.set(x, y, z, PANE)
    for a, b in zip(rows, rows[1:]):
        for lo, hi in ((19, 30), (30, 19)):
            for i in range(24):
                t = i / 23
                y, z = round(a + (b - a) * t), round(lo + (hi - lo) * t)
                k.set(max(face.get((y, z), 0), face.get((y, z + 1), 0) if lo < hi else 0) + 1, y, z, 'red_wool')
    top = face[32, 25] + 1
    for s in (-1, 1):
        # The bow, and its two ends down over the toe.
        for i in range(64):
            t = math.tau * i / 64
            y, z = 32 - 2.4 * math.sin(t) - 1.6 * (1 - math.cos(t)), 24.5 + s * (3.6 * (1 - math.cos(t)) + 0.6)
            k.set(top + 0.8 * (1 - math.cos(t)), y, z, 'red_wool')
        end = [(top + 1, 31, 24.5 + s * 2), (top + 2, 24, 24.5 + s * 4), (top + 5, 17, 24.5 + s * 5), (top + 12, 13, 24.5 + s * 6), (top + 18, 11, 24.5 + s * 8.4), (top + 20, 6, 24.5 + s * 10.4), (top + 23, 1, 24.5 + s * 12.4)]
        for m, n in zip(end, end[1:]):
            for i in range(20):
                t = i / 19
                x, y, z = (round(m[j] + (n[j] - m[j]) * t) for j in range(3))
                while (x, y, z) in mask:
                    y += 1
                k.set(x, y, z, 'red_wool')
        k.fill(round(end[-1][0]), 1, round(end[-1][2]), round(end[-1][0]) + 1, 1, round(end[-1][2]), 'waxed_copper_block')
    k.fill(top, 31, 23, top + 1, 33, 26, 'red_wool')
    # The wool round the top of it. It has snowed on that as well.
    for a in range(0, 360, 3):
        t = math.radians(a)
        for y, r in ((34, 1.2), (35, 1.7), (36, 1.7), (37, 1.0)):
            for back in (0, 1, 2):
                n = 0.7 * math.sin(a * 0.11 + y) + r - back
                k.set(19.6 + math.cos(t) * (9.8 + n), y - (1 if math.sin(a * 0.2) > 0.6 else 0), 24.5 + math.sin(t) * (9.0 + n), 'white_wool' if (a // 3 + y) % 4 else 'light_gray_wool')
    # The tongue hangs out over the bow. One can stand on it.
    for i in range(9):
        y, half = 34 - round(i * i / 22), 4 if i < 7 else 3
        k.fill(top - 3 + i, y, 25 - half, top - 3 + i, y, 24 + half, 'brown_terracotta').air(top - 3 + i, y + 1, 25 - half + 1, top - 3 + i, 38, 24 + half - 1)
        k.set(top - 3 + i, y + 1, 25 - half, 'dark_oak_fence').set(top - 3 + i, y + 1, 24 + half, 'dark_oak_fence')
    k.fill(top + 5, 32, 22, top + 5, 32, 27, 'dark_oak_fence')
    # -- floors
    for f in (3, 10, 17, 25, 33):
        for x, y, z in inner:
            if y == max(4, f):
                k.set(x, f, z, PLANK)
    k.air(12, 34, 18, 26, 37, 31)
    for x in range(10, 31):
        for z in range(15, 36):
            if (x, 33, z) in inner:
                k.set(x, 33, z, PLANK)
    k.spiral(16, 24, 4, 33, 'spruce_slab', 'dark_oak_log[axis=y]')
    # -- the way in: where the seam had gone there is a door now
    dx, edge = 33, side[33, 5]
    for x in (dx, dx + 1):
        k.air(x, 4, edge - 2, x, 6, edge + 2)
        for i in range(3):
            k.set(x, 3 - i, edge + 2 + i, 'dark_oak_stairs[facing=north]').air(x, 4 - i, edge + 2 + i, x, 6, edge + 2 + i)
            if i < 2:
                k.fill(x, 1, edge + 2 + i, x, 2 - i, edge + 2 + i, 'dark_oak_planks')
    for x in (dx - 1, dx + 2):
        k.fill(x, 4, edge, x, 7, edge, POST).set(x, 6, edge + 1, 'wall_torch[facing=south]')
    k.fill(dx - 1, 7, edge, dx + 2, 7, edge, BEAM_X).fill(dx - 1, 8, edge, dx + 2, 8, edge + 1, 'white_wool')
    for x, hinge in ((dx, 'left'), (dx + 1, 'right')):
        for half, y in (('lower', 4), ('upper', 5)):
            k.set(x, y, edge, 'dark_oak_door[facing=north,half=%s,hinge=%s,open=true]' % (half, hinge))
        k.set(x, 6, edge, PANE)
    # -- downstairs, from the heel to the toe
    for x in (28, 40):
        k.fill(x, 4, 18, x, 9, 18, POST).fill(x, 4, 31, x, 9, 31, POST).fill(x, 9, 18, x, 9, 31, BEAM_Z)
    k.fill(49, 4, 22, 52, 7, 27, {'bricks': 4, 'granite': 1}).air(49, 5, 24, 50, 6, 25).fill(49, 4, 24, 50, 4, 25, 'bricks').fill(50, 5, 24, 50, 5, 25, 'campfire[lit=true]').set(49, 7, 24, 'brick_slab[type=bottom]').set(49, 7, 25, 'brick_slab[type=bottom]')
    k.fill(51, 8, 24, 52, 19, 25, {'bricks': 4, 'granite': 1})
    for a, b, f in ((50, 24, 'east'), (50, 25, 'east'), (53, 24, 'west'), (53, 25, 'west'), (51, 23, 'south'), (52, 23, 'south'), (51, 26, 'north'), (52, 26, 'north')):
        k.set(a, 18, b, 'brick_stairs[facing=%s,half=top]' % f)
    k.set(51, 20, 24, 'campfire[lit=true,signal_fire=true]')
    k.set(48, 4, 21, 'smoker[facing=west,lit=true]').set(48, 4, 28, 'water_cauldron[level=2]').fill(44, 4, 21, 46, 4, 21, 'spruce_stairs[facing=north]').fill(44, 4, 29, 46, 4, 29, 'spruce_stairs[facing=south]')
    k.rug(43, 23, 47, 26, 4, 'red', edge='white')
    k.table(36, 4, 21, 4, 2, 'spruce', things=('flower_pot', 'candle[candles=2,lit=true]')).set(37, 4, 23, 'spruce_stairs[facing=south]').set(35, 4, 21, 'spruce_stairs[facing=west]')
    k.shelves(30, 4, 19, 'south', 4, 3, extra=('barrel', 'decorated_pot'))
    k.fill(22, 4, 19, 26, 4, 19, 'barrel[facing=south]').fill(22, 5, 19, 25, 5, 19, 'red_nether_brick_wall').fill(22, 4, 30, 26, 5, 31, 'stripped_spruce_wood[axis=x]').fill(23, 6, 30, 25, 6, 31, 'stripped_spruce_wood[axis=x]')
    k.loot(27, 4, 21, 'south', kind='barrel')
    hang(k, 4, (22, 25), (31, 25), (38, 26), (45, 25), over=4)
    # -- over the instep: the lamps he mends, a gallery that looks down at the fire
    k.air(41, 9, 19, 46, 12, 31)
    k.rail([(40, 20), (40, 30)], 11, 'dark_oak_fence')
    k.fill(23, 11, 19, 27, 11, 19, 'spruce_slab[type=top]').set(23, 12, 19, 'lantern').set(25, 12, 19, 'lantern').set(27, 12, 19, 'soul_lantern')
    k.fill(22, 11, 31, 26, 11, 31, 'spruce_slab[type=top]').set(22, 12, 31, 'lantern').set(24, 12, 31, 'lantern').set(26, 12, 31, 'flower_pot')
    k.fill(31, 11, 20, 34, 11, 21, 'white_wool').fill(31, 12, 20, 33, 12, 20, 'light_gray_wool').crates(31, 11, 27, 6, spread=2)
    k.loot(36, 11, 28, 'west')
    hang(k, 11, (22, 25), (29, 25), (36, 24), over=4)
    # -- up the leg of it: where he sleeps, where he counts, and the top
    k.bed(23, 18, 20, 'north', 'brown').set(24, 18, 19, 'barrel[facing=up]').set(24, 19, 19, 'candle[candles=2,lit=true]').rug(20, 22, 25, 27, 18, 'gray', edge='brown')
    k.fill(20, 18, 30, 22, 20, 30, 'bookshelf').set(24, 18, 28, 'spruce_stairs[facing=east]')
    k.note(26, 18, 26, 'The Length', 'Stakes: 240. Lamps: 98. All standing this morning but the nine at the second gully.', 'Stakes: 240. The nine are back. They were in their places with the snow still on them. I had not got as far as that.',
           'The laces were tied this morning. I do not tie them. I have never been able to get round the knot.',
           'I asked at the inn whether they had anybody else for the lower length. They looked in the book. They say there is one, and he has my name.', facing='west')
    hang(k, 18, (22, 25), (18, 29), over=4)
    k.fill(20, 26, 19, 24, 26, 19, 'dark_oak_slab[type=top]').set(20, 27, 19, 'candle[candles=3,lit=true]').set(22, 27, 19, 'flower_pot').set(24, 27, 19, 'flower_pot').set(22, 26, 20, 'spruce_stairs[facing=south]')
    k.shelves(26, 26, 22, 'west', 3, 3).shelves(20, 26, 31, 'north', 1, 3)
    k.note(24, 26, 30, 'Prints', 'One boot, left, laced to the top. It is the only thing up here that is not mine to look after, and I live in it.',
           'There are prints from it. A bare foot every third day, always the left, always going down. I follow it as far as the next stake. It is a long step.',
           'He will be cold. I have put the sock where he can see it.', facing='north')
    hang(k, 26, (22, 25), (18, 29), over=4)
    k.set(20, 34, 31, 'barrel[facing=up]').set(20, 35, 31, 'lantern').set(24, 34, 18, 'barrel[facing=up]').set(24, 35, 18, 'lantern').fill(21, 34, 31, 23, 34, 31, 'spruce_stairs[facing=south]')
    k.loot(22, 34, 18, 'south')
    for x, y, out in ((22, 12, 'south'), (20, 19, 'south'), (20, 27, 'south'), (22, 19, 'north'), (22, 28, 'north'), (43, 6, 'south'), (24, 5, 'south'), (33, 12, 'south')):
        for a in (0, 1):
            zs = [z for z in range(8, 42) if (x + a, y, z) in mask]
            z = max(zs) if out == 'south' else min(zs)
            for b in (0, 1):
                k.fill(x + a, y + b, z - 1, x + a, y + b, z + 1, 'air').set(x + a, y + b, z, PANE)
            k.set(x + a, y - 1, z + (1 if out == 'south' else -1), 'dark_oak_stairs[facing=%s,half=top]' % BACK[out]).set(x + a, y + 2, z, BEAM_X)
    for f in (4, 11, 18, 26):
        for x in ((14, 20, 26, 31, 37, 43) if f == 4 else (14, 21, 27, 34) if f == 11 else (14, 21, 26)):
            for z in (20, 29):
                glow(k, x, z, x, z, f + 2)
    for x, y, z in ((15, 7, 18), (15, 7, 31), (26, 7, 17), (26, 7, 32), (13, 7, 25), (14, 13, 29), (15, 13, 18), (28, 20, 22), (13, 20, 24)):
        glow(k, x, z, x, z, y)
    # -- outside: the drift that came against the heel, the sock on its mast and the stakes he has spare
    for x in range(0, 24):
        for z in range(8, 44):
            n = 13 * math.exp(-((x - 7) / 6.5) ** 2 - ((z - 23) / 10.5) ** 2) + 0.7 * math.sin(x * 0.8 + z * 0.5) - 0.6
            for y in range(1, int(n) + 1):
                if (x, y, z) not in mask:
                    k.soft(x, y, z, SNOW if y < int(n) or wave(x, z) > 0.3 else FIRN)
    k.fill(48, 1, 8, 49, 2, 9, STONE).fill(48, 3, 8, 48, 27, 8, POST).set(48, 28, 8, 'lantern')
    path = [(50, 24, 8.5, 3.2), (56, 23.2, 8.5, 3.0), (60, 21.4, 8.5, 3.1), (62.6, 17.5, 8.5, 2.7), (63.4, 14.2, 8.5, 2.2)]
    knit = {(x, y, z) for x in range(48, 68) for y in range(9, 30) for z in range(3, 15)
            if min(capsule((x + 0.5, y + 0.5, z + 0.5), m[:3], n[:3], m[3], n[3]) for m, n in zip(path, path[1:])) < 0 and x >= 50}
    for x, y, z in knit:
        shell = any((x + a, y + b, z + d) not in knit for a, b, d in NEAR)
        if shell and not (x == 50 and math.hypot(y + 0.5 - 24, z + 0.5 - 8.5) < 2.2):
            at = x - 50 if x < 60 else 10 + (23 - y)
            k.set(x, y, z, 'white_wool' if at > 17 or 9 < at < 12 and y > 21 else 'red_wool' if at // 2 % 2 == 0 else 'white_wool')
    k.fill(49, 27, 8, 50, 27, 8, 'iron_chain[axis=x]').fill(49, 21, 8, 50, 21, 8, 'iron_chain[axis=x]')
    for i in range(7):
        k.fill(24, 1 + i // 4, 42 + i % 4, 30, 1 + i // 4, 42 + i % 4, 'stripped_spruce_log[axis=x]').set(31, 1 + i // 4, 42 + i % 4, 'red_nether_bricks')
    k.fill(18, 1, 42, 21, 2, 44, 'spruce_wood[axis=x]').set(16, 1, 43, 'stripped_spruce_log')
    # A bare foot has gone from here, the left one, down towards the road.
    for px, pz in ((56, 41), (38, 45)):
        for x in range(-8, 8):
            for z in range(-4, 5):
                heel, ball = math.hypot((x - 5) / 2.3, (z + 0.4) / 1.9), math.hypot((x + 2) / 2.7, z / 2.9)
                toe = any(math.hypot(x - tx, z - tz) < r for tx, tz, r in ((-6.6, 2.2, 1.35), (-7, -0.2, 0.9), (-6, -2, 0.9), (-4.8, -3.8, 0.9)))
                if min(heel, ball) < 1 or -0.6 < z + 0.6 < 1.7 and 0 < x < 5 or toe:
                    if 0 <= px + x < W and 0 <= pz + z < D:
                        k.unset(px + x, 0, pz + z, px + x, 3, pz + z).set(px + x, 0, pz + z, 'light_blue_concrete_powder' if toe or min(heel, ball) < 0.6 else 'packed_ice')
    k.fill(dx - 1, 0, edge + 5, dx + 2, 0, 47, TROD)
    for i in range(4):
        stake(k, 8 + i * 14, 1, 48, 2)
    lamp(k, 38, 1, 38, h=5)
    fir(k, 63, 1, 26, 11)
    fir(k, 4, 1, 44, 8, 2)
    snowed(k, skip=('spruce_planks', 'stripped_spruce_log', 'packed_ice', 'red_wool', 'brown_terracotta', 'black_terracotta'), share=0.55)
    return lit(k)


# the mug

ALE = {'orange_stained_glass': 6, 'yellow_stained_glass': 1, 'honeycomb_block': 2}
FOAM = {'snow_block': 5, 'white_wool': 3, 'white_concrete_powder': 2}


def mug(c):
    """The mug he had not finished. It has frozen, foam and all, and the ice for the inn is cut from it: they have taken the side out and gone in by steps four high.
    What they have cut themselves rooms in is ale."""
    W, H, D = 70, 50, 62
    k = Craft(c.build('crossing_ice_works', (W, H, D), 'the ice works. They cut from what a guest had left standing. It was meant to do for one summer and there is as much of it as there was.'))
    cx, cz = 29.5, 31.5
    k.ground(PACKED, edge=7)
    # It stands on a mat, as it should, and has left a ring on it.
    for x in range(W):
        for z in range(D):
            d = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
            if d < 23.4:
                k.set(x, 0, z, 'red_terracotta' if 21.6 < d or 19.4 < d < 20.2 else 'orange_terracotta' if 16.4 < d < 17.6 and wave(x, z) > 0.2 else {'stripped_birch_wood': 2, 'birch_planks': 1})
    body = lambda y: 14.2 + 1.5 * math.sin(math.pi * min(1, y / 36))  # noqa: E731
    way = math.radians(90)

    def cut(x, z, y):
        """Whether the men have been here already. They have come as high as the second hoop and go a step further in with every four."""
        along, off = (x - cx) * math.cos(way) + (z - cz) * math.sin(way), abs((x - cx) * math.sin(way) - (z - cz) * math.cos(way))
        return y < 21 and off < 7.4 and along > 11.5 - 2.7 * ((y - 1) // 4)

    def spot(along, off):
        """A place so far out from the middle on the open side and so far to the left of it."""
        return math.floor(cx + math.cos(way) * along + math.sin(way) * off), math.floor(cz + math.sin(way) * along - math.cos(way) * off)
    for y in range(1, 34):
        r = body(y)
        hoop = y in (3, 4, 17, 18, 30, 31)
        for x in range(8, 52):
            for z in range(10, 54):
                px, pz = x + 0.5, z + 0.5
                d, a = math.hypot(px - cx, pz - cz), math.atan2(pz - cz, px - cx)
                if d > r + (1 if hoop else 0):
                    continue
                gone = cut(px, pz, y)
                if d > r - 1.35:
                    if gone:
                        continue
                    stave = (a / math.tau * 26) % 1
                    k.set(x, y, z, IRON if hoop and d > r - 0.4 else 'dark_oak_planks' if stave < 0.22 else 'stripped_spruce_wood' if int(a / math.tau * 26) % 2 else 'spruce_planks')
                elif not gone and y < 30:
                    n = wave(int(px // 4), (y - 1) // 4, int(pz // 4))
                    joint = (y - 1) % 4 == 3 and wave(x, y, z) > 0.6
                    k.set(x, y, z, 'honeycomb_block' if joint or n > 0.86 else 'yellow_stained_glass' if n > 0.72 else 'orange_stained_glass')
    # Foam: it had just been poured. It hangs over the edge all round and has run down in five places.
    lumps = [(cx + math.cos(a) * r, 34.5 + up, cz + math.sin(a) * r, size) for a, r, up, size in (
        [(math.tau * i / 11 + 0.2 * math.sin(i * 7), 11.6, 0.8 * math.sin(i * 3.3), 5.4 + 0.9 * math.sin(i * 5.1)) for i in range(11)]
        + [(math.tau * i / 6 + 0.4, 6, 4.0 + math.sin(i * 2.1), 5.8) for i in range(6)] + [(0.8, 1.5, 7.2, 6.2)])]
    foam = set()
    for x in range(6, 54):
        for z in range(8, 56):
            for y in range(29, 49):
                if min(math.dist((x + 0.5, (y + 0.5 - 34.5) * 1.12 + 34.5, z + 0.5), m[:3]) - m[3] for m in lumps) < 0:
                    foam.add((x, y, z))
    for deg, low, broad in ((-8, 19, 2.6), (38, 24, 2.0), (172, 15, 3.0), (222, 22, 2.2), (268, 12, 2.7), (318, 21, 2.0)):
        a = math.radians(deg)
        for y in range(low, 34):
            t = (y - low) / (33 - low)
            half = broad * (0.75 + 0.25 * t) if y > low + 2 else broad * (0.35 + 0.2 * (y - low))
            for i in range(-12, 13):
                w = i / 3
                if abs(w) > half:
                    continue
                b = a + w / body(y)
                for out in (0.2, 1.1, 1.9) if abs(w) < half - 0.8 else (0.2, 1.1):
                    x, z = int(cx + math.cos(b) * (body(y) + out)), int(cz + math.sin(b) * (body(y) + out))
                    k.set(x, y, z, FOAM)
            if y == low:
                for j in range(1, 5):
                    k.set(int(cx + math.cos(a) * (body(y) + 1.1)), y - j, int(cz + math.sin(a) * (body(y) + 1.1)), 'packed_ice')
    for x, y, z in foam:
        k.set(x, y, z, FOAM)
    # A hall inside the foam, with a floor of ale.
    for x in range(8, 52):
        for z in range(10, 54):
            d = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
            for y in range(30, 42):
                if (d / 10.6) ** 2 + ((y + 0.5 - 30) / (8.8 + 0.8 * math.sin(x * 0.9 + z * 0.7))) ** 2 < 1:
                    k.set(x, y, z, 'air')
            if d < 11.4:
                k.set(x, 29, z, {'orange_stained_glass': 3, 'honeycomb_block': 2})
    # -- boards up one side of the steps they have cut, and on into the room where they sleep
    for i in range(19):
        for w in range(3):
            x, z = spot(15.6 - i, -4.4 - w)
            k.air(x, i + 2, z, x, i + 5, z).set(x, i + 1, z, 'spruce_stairs[facing=north]')
            k.fill(x, max(1, i - 2), z, x, i, z, 'spruce_planks') if i else None
        if i % 5 == 3:
            x, z = spot(15.6 - i, -3.4)
            foot = next(y for y in range(i + 1, -1, -1) if not k.empty(x, y, z))
            k.fill(x, foot + 1, z, x, i + 3, z, 'dark_oak_fence').set(x, i + 4, z, 'lantern')
    # -- the rooms
    for f, r, h in ((1, 8.6, 6), (11, 8.4, 6), (20, 7.8, 6)):
        ox, oz = cx - math.cos(way) * (2.2 + f * 0.16), cz - math.sin(way) * (2.2 + f * 0.16)
        for x in range(8, 52):
            for z in range(10, 54):
                d = math.hypot(x + 0.5 - ox, z + 0.5 - oz)
                if d < r + 1.2:
                    for y in range(f - 1, f + h + 1):
                        up = (y - f) / h
                        lim = r - 1.6 * max(0, up - 0.55) * 2
                        if y == f - 1:
                            if d < r + 0.6 and f > 1:
                                k.set(x, y, z, PLANK if (x + z) % 9 else 'spruce_planks')
                            elif d < r and f == 1:
                                k.set(x, 0, z, PLANK)
                        elif d < lim and y < f + h:
                            k.set(x, y, z, 'air')
                        elif d < lim + 1.2 and not k.empty(x, y, z) and wave(x * 2, y, z) > 0.93:
                            k.set(x, y, z, 'ochre_froglight')
    sx, sz = round(cx - math.cos(way) * 7.6), round(cz - math.sin(way) * 7.6)
    k.spiral(sx, sz, 1, 29, 'spruce_slab', 'dark_oak_log[axis=y]')
    # The way in, straight through the lowest step.
    for i in range(16):
        along = 15 - i
        for w in (-1, 0, 1):
            x, z = spot(along, w)
            k.air(x, 1, z, x, 3, z).set(x, 0, z, 'spruce_planks')
    for w in range(-2, 3):
        x, z = spot(11.6, w)
        k.fill(x, 1 if abs(w) == 2 else 4, z, x, 4, z, POST if abs(w) == 2 else BEAM_X)
    x, z = spot(11.6, 0)
    k.set(x, 3, z, 'lantern[hanging=true]')
    handle(k, cx, cz, body)
    furnish_mug(k, cx, cz, way)
    # -- outside: a tripod with one more hanging from it, sledges, a saw that has got stuck, straw
    tip = (15, 21, 51)
    for fx, fz in ((9, 46), (21, 56), (10, 56)):
        k.line((fx, 1, fz), tip, 'spruce_log[axis=y]').line((fx + 1, 1, fz), (tip[0] + 1, tip[1], tip[2]), 'spruce_log[axis=y]')
    k.fill(14, 21, 50, 17, 22, 52, IRON).fill(15, 13, 51, 15, 20, 51, 'iron_chain[axis=y]')
    k.fill(13, 8, 49, 17, 11, 53, 'orange_stained_glass').fill(14, 12, 50, 16, 12, 52, IRON).set(15, 9, 51, 'red_wool').set(15, 10, 51, 'red_wool').set(14, 9, 51, 'red_wool')
    for x, z in ((26, 53), (38, 55)):
        for i in range(9):
            for w in (0, 4):
                k.set(x + i, 1 if i < 7 else i - 5, z + w, 'stripped_spruce_log[axis=x]')
        k.fill(x, 2, z, x + 6, 2, z + 4, 'spruce_planks').fill(x + 1, 3, z, x + 4, 6, z + 3, ALE)
    k.fill(57, 1, 46, 62, 4, 50, ALE)
    for y in range(3, 12):
        k.set(59, y, 47, 'iron_bars').set(59, y, 48, 'iron_bars').set(59, y, 49, 'iron_bars')
    k.fill(59, 12, 46, 59, 12, 50, 'spruce_planks')
    k.fill(4, 1, 36, 7, 1, 40, 'hay_block').fill(5, 2, 37, 6, 2, 39, 'hay_block')
    k.loot(8, 1, 38, 'east', 'crossing_ice_works')
    k.fill(35, 1, 33, 38, 2, 34, 'spruce_planks').fill(26, 1, 43, 26, 4, 43, 'hay_block').set(26, 1, 44, 'hay_block')
    for x, z in ((22, 47), (52, 52), (6, 30), (58, 20)):
        lamp(k, x, 1, z, h=5)
    fir(k, 6, 1, 8, 12)
    fir(k, 62, 1, 56, 9, 2)
    fir(k, 13, 1, 5, 8, 2)
    snowed(k, skip=('spruce_planks', 'polished_blackstone', 'orange_stained_glass', 'yellow_stained_glass', 'honeycomb_block', 'packed_ice', 'red_wool', 'spruce_log', 'stripped_spruce_log', 'white_wool', 'snow_block', 'white_concrete_powder'), share=0.6)
    return lit(k)


def handle(k, cx, cz, body):
    """The handle, five thick, with a stair in it. It is the way up for people who do not care for heights."""
    z0, x0 = int(cz), int(cx + body(18)) - 1
    path = [(x0 + 1, 7.5), (x0 + 8, 6.5), (x0 + 13, 9.5), (x0 + 14.5, 16), (x0 + 14.5, 24), (x0 + 13, 30), (x0 + 8, 32.5), (x0 - 1, 32.5)]
    for x in range(x0 - 1, x0 + 22):
        for y in range(1, 40):
            for z in range(z0 - 4, z0 + 5):
                off = abs(z - z0)
                d = min(capsule((x + 0.5, y + 0.5, 0), (a[0], a[1], 0), (b[0], b[1], 0), 0, 0) for a, b in zip(path, path[1:]))
                if d < 3.6 - (0.9 if off == 3 else 0) and off < 4 and (x + 0.5 - cx > body(y) - 0.2):
                    k.set(x, y, z, 'stripped_dark_oak_wood' if off == 3 or wave(x, y, z) > 0.25 else 'dark_oak_wood')
    # Straps where it is joined to the mug.
    for y in (7, 32):
        for x in (x0 + 3, x0 + 4):
            for z in range(z0 - 4, z0 + 5):
                for up in range(-4, 5):
                    if abs(z - z0) == 4 and abs(up) < 4 or abs(up) == 4 and abs(z - z0) < 4:
                        k.set(x, y + up, z, IRON)
    sx = x0 + 14
    k.air(sx - 1, 6, z0 - 1, sx + 1, 33, z0 + 1).fill(sx - 1, 5, z0 - 1, sx + 1, 5, z0 + 1, 'spruce_planks').fill(sx, 5, z0, sx, 34, z0, 'dark_oak_log[axis=y]')
    corners, way = ((-1, -1), (1, -1), (1, 1), (-1, 1)), ('east', 'south', 'west', 'north')
    for i in range(24):
        # A step in the middle of each side and a flat place in each corner: four up in every turn.
        (a, b), (c, d) = corners[i % 4], corners[(i + 1) % 4]
        k.set(sx + (a + c) // 2, 6 + i, z0 + (b + d) // 2, 'spruce_stairs[facing=%s]' % way[i % 4]).set(sx + c, 6 + i, z0 + d, 'spruce_planks')
        if i % 4 == 1:
            glow(k, sx + c, z0 + d, sx + c, z0 + d, 8 + i, level=12)
        if i % 8 == 1:
            k.fill(sx + 2, 8 + i, z0, sx + 5, 9 + i, z0, 'air').set(sx + 2, 8 + i, z0, PANE).set(sx + 2, 9 + i, z0, PANE)
    # The two arms of it: from the hall downstairs and to the hall in the foam.
    k.flight(34, 1, z0 - 1, 'east', 5, 3, 'spruce_stairs')
    k.fill(39, 5, z0 - 1, sx - 2, 5, z0 + 1, 'spruce_planks').air(39, 6, z0 - 1, sx - 2, 8, z0 + 1)
    k.fill(37, 29, z0 - 1, sx - 2, 29, z0 + 1, 'spruce_planks').air(37, 30, z0 - 1, sx - 2, 32, z0 + 1)
    k.set(sx - 5, 8, z0, 'lantern[hanging=true]').set(sx - 5, 32, z0, 'lantern[hanging=true]').set(44, 32, z0, 'lantern[hanging=true]').set(43, 8, z0, 'lantern[hanging=true]')
    return k


def furnish_mug(k, cx, cz, way):
    """What the ice men have put in the rooms they cut."""
    def at(f, r, deg):
        a = math.radians(deg) + way
        ox, oz = cx - math.cos(way) * (2.2 + f * 0.16), cz - math.sin(way) * (2.2 + f * 0.16)
        return int(ox + math.cos(a) * r), int(oz + math.sin(a) * r)

    def put(f, r, deg, block, up=0):
        x, z = at(f, r, deg)
        if k.empty(x, f + up, z) and not k.empty(x, f + up - 1, z):
            k.set(x, f + up, z, block)
        return x, z
    # Downstairs: tools, straw, blocks that have been sawn small.
    for deg in (40, 52, 64, -40, -52, -64, -76):
        put(1, 7.2, deg, 'hay_block' if deg % 3 else 'honeycomb_block')
        put(1, 7.2, deg, 'honeycomb_block' if deg % 3 else 'hay_block', 1)
    for deg, block in ((85, 'crafting_table'), (97, 'grindstone[face=floor,facing=north]'), (-92, 'stonecutter[facing=south]'), (-104, 'barrel[facing=up]'), (-116, 'barrel[facing=up]')):
        put(1, 7.0, deg, block)
    x, z = at(1, 2.5, 60)
    k.fill(x, 1, z, x + 2, 1, z + 1, ALE).set(x, 2, z, 'candle[candles=2,lit=true]')
    x, z = at(1, 6.0, -60)
    k.note(x, 1, z, 'Order Book', 'For the inn: forty blocks, for the cellar. They ask whether it is fresh. It was fresh when it froze.', 'For the party of thirty seven, who will want something cold: forty more.',
           'Forty more. There is a glove in one of these, a small one. Somebody ask round.', 'Forty more. There is a man in one of these. He says he is all right. He says he will wait until it gets warm like everybody else.',
           'Forty more. We are as deep as the second hoop and it does not get less.', facing='south')
    x, z = at(1, 7, 100)
    k.loot(x, 1, z, 'south', 'crossing_ice_works', kind='barrel')
    # The first floor: what was found in it, each in the block it was found in.
    things = (('red_wool', 'red_wool'), ('gray_wool', 'blue_wool', 'white_terracotta'), ('gold_block',), ('spruce_planks', 'jack_o_lantern[facing=south]'), ('iron_bars', 'iron_bars'), ('moss_block', 'azalea'), ('white_wool',))
    for i, stack in enumerate(things):
        x, z = at(11, 7.4, 30 + i * 36)
        for up in range(4):
            for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
                k.set(x + a, 11 + up, z + b, 'orange_stained_glass' if up < 3 or i == 1 else 'yellow_stained_glass')
        for up, block in enumerate(stack):
            k.set(x, 11 + up, z, block)
    x, z = at(11, 3.5, 20)
    k.note(x, 11, z, 'Found In It', 'One: a mitten, red, knitted, for a hand like yours. Two: a man. He does not mind being looked at. Three: what he paid with.', 'Four: a lamp, still lit. Five: half a comb. Six: a leaf. Seven: nothing. That is only a very white piece.',
           'The guest who left it has been asked whether any of this is his. He says he never said anything about a man.', facing='south')
    # The second: six bunks and a stove, and upstairs in the foam a long table.
    for i, colour in enumerate(('red', 'orange', 'yellow', 'brown', 'white', 'light_gray')):
        x, z = at(20, 5.6, 40 + i * 26)
        if k.empty(x, 20, z) and k.empty(x, 20, z - 1) and not k.empty(x, 19, z - 1):
            k.bed(x, 20, z, 'north', colour)
    x, z = at(20, 5.8, -70)
    k.fill(x, 20, z, x + 1, 21, z + 1, 'bricks').set(x, 20, z + 1, 'smoker[facing=south,lit=true]').set(x + 1, 20, z + 1, 'smoker[facing=south,lit=true]')
    x, z = at(20, 6.2, -30)
    k.loot(x, 20, z, 'north', 'crossing_ice_works')
    for f, over in ((1, 4), (11, 4), (20, 4)):
        spots = [at(f, 4.6, deg) for deg in (0, 72, 144, 216, 288)] + [at(f, 0.5, 0)]
        hang(k, f, *spots, over=over)
        for deg in range(0, 360, 60):
            x, z = at(f, 6.2, deg)
            glow(k, x, z, x, z, f + 2)
    x, z = int(cx) - 4, int(cz) - 1
    for i in range(9):
        k.set(x + i, 30, z, 'dark_oak_slab[type=top]').set(x + i, 30, z + 1, 'dark_oak_slab[type=top]')
        if i % 2:
            k.set(x + i, 30, z - 1, 'spruce_stairs[facing=north]').set(x + i, 30, z + 2, 'spruce_stairs[facing=south]')
        k.set(x + i, 31, z, ('flower_pot', 'candle[candles=3,lit=true]', 'flower_pot')[i % 3])
    for deg in range(0, 360, 30):
        x, z = int(cx + math.cos(math.radians(deg)) * 8.4), int(cz + math.sin(math.radians(deg)) * 8.4)
        glow(k, x, z, x, z, 31)
    hang(k, 30, (int(cx) - 5, int(cz)), (int(cx) + 5, int(cz)), (int(cx), int(cz) - 6), over=4)
    k.loot(int(cx) - 7, 30, int(cz) - 4, 'east', 'crossing_ice_works')
    # Holes in the foam to look out of.
    for deg in (20, 75, 200, 250, 300):
        a = math.radians(deg)
        for i in range(24):
            r = 6 + i * 0.5
            for up in (0, 1):
                for w in (-0.5, 0.5):
                    k.set(cx + math.cos(a) * r - math.sin(a) * w, 32 + up, cz + math.sin(a) * r + math.cos(a) * w, 'air')


# the glove

def glove(c):
    """The camp of the people who were sent. In the middle of the third turning place lay a glove, red, knitted, for the left hand, and they left their tents on the
    sledge and moved in: two to a finger, the mess in the palm, the stores in the thumb. It is pegged down all round, because it is a glove and there is wind."""
    W, H, D = 78, 27, 78
    k = Craft(c.build('crossing_camp', (W, H, D), 'the last camp of the party that was sent to see where the column goes. Seven people, nine days up. They could see the top from here.'))
    mid = 39.0
    k.ground(PACKED, reach=lambda x, z: min(1.0, math.hypot(x + 0.5 - mid, z + 0.5 - mid) / 40.5), edge=5, keep=lambda x, z: math.hypot(x + 0.5 - mid, z + 0.5 - mid) < 38.8)
    px, pz = 39.5, 45.0
    fingers = [((29.8, 35), (21.8, 15.5), 3.45), ((36.2, 33), (33.2, 8.4), 3.65), ((43.0, 33), (45.0, 9.6), 3.55), ((49.4, 35), (56.4, 17.2), 3.3)]
    thumb = ((52, 49), (67.4, 39.6), 4.2)
    mask, part = set(), {}
    for x in range(12, 76):
        for z in range(3, 74):
            u, w = x + 0.5, z + 0.5
            for y in range(1, 13):
                v = y + 0.5
                p = None
                for n, (a, b, r) in enumerate(fingers + [thumb]):
                    if capsule((u, (v - 3.7) * 1.02, w), (a[0], 0, a[1]), (b[0], 0, b[1]), r + 0.5, r) < 0:
                        p = n
                if (abs(u - px) / 14.4) ** 3.2 + (abs(w - pz) / 13.4) ** 3.2 + ((v - 1) / 10.4) ** 2.4 < 1:
                    p = 5
                rib = 0.45 * math.cos(math.atan2((v - 1) * 1.2, u - px) * 22)
                fold = 1.2 if w > 65 else 0
                if 54 < w < 72 and (abs(u - px) / (11.4 + rib + fold)) ** 2.6 + ((v - 1) / (9.0 + rib + fold)) ** 2.6 < 1:
                    p = 6 if w > 57.5 else 5 if p == 5 else 6
                if p is not None:
                    mask.add((x, y, z))
                    part[x, y, z] = p
    star = ('.....#.....', '..#..#..#..', '...#.#.#...', '.#..###..#.', '..#.###.#..', '#####.#####', '..#.###.#..', '.#..###..#.', '...#.#.#...', '..#..#..#..', '.....#.....')

    def knit(x, y, z):
        p = part[x, y, z]
        if p == 6:
            return ('white_wool' if z in (59, 60, 63) else 'red_concrete' if (x + y) % 2 else 'red_wool') if z < 65 else 'white_wool' if (x + y) % 3 else 'light_gray_wool'
        if p == 5 and y > 7:
            i, j = x - 34, z - 38
            if 0 <= i < 11 and 0 <= j < 11 and star[j][i] == '#':
                return 'white_wool'
            if z in (52, 54) or z == 53 and x % 2:
                return 'white_wool'
        # Down one side of each stitch and up the other.
        return 'red_wool' if (x + (z // 2) % 2) % 2 else 'red_concrete_powder'
    inner = hull(k, mask, knit, 1)
    for x, y, z in inner:
        if y == 1:
            k.set(x, 0, z, 'spruce_planks' if part[x, y, z] in (5, 6) else 'light_gray_wool')
    # The way in is the way a hand goes in.
    for x, y, z in list(inner):
        if z == 70:
            k.air(x, y, 70, x, y, 72)
    for x in (32, 46):
        for y in range(1, 9):
            if (x, y, 69) in inner:
                for a in (0, 1):
                    k.set(x + a, y, 70, 'gray_wool')
    k.fill(33, 0, 70, 45, 0, 74, TROD)
    # Pegs and lines. They had enough of both, since the tents are still on the sledge.
    rim = {(x, z) for x, y, z in mask if y == 1}
    pegs = []
    for a in range(0, 360, 2):
        t = math.radians(a)
        r = next((r / 2 for r in range(76, 8, -1) if (int(px + math.cos(t) * r / 2), int(42 + math.sin(t) * r / 2)) in rim), 0)
        x, z = int(px + math.cos(t) * (r + 2.6)), int(42 + math.sin(t) * (r + 2.6))
        if math.hypot(x - mid, z - mid) < 37 and all(math.hypot(x - i, z - j) > 5.5 for i, j in pegs) and not (z > 68 and 30 < x < 49):
            pegs.append((x, z))
            k.set(x, 1, z, 'spruce_fence').set(int(px + math.cos(t) * (r + 1.3)), 1, int(42 + math.sin(t) * (r + 1.3)), 'spruce_fence')
    # -- the mess, in the palm, round the stove
    k.fill(38, 1, 40, 40, 1, 42, 'cobbled_deepslate').set(39, 2, 41, 'campfire[lit=true]')
    for x, z in ((38, 40), (40, 40), (38, 42), (40, 42)):
        k.fill(x, 2, z, x, 4, z, 'polished_blackstone_wall')
    k.fill(38, 5, 40, 40, 5, 42, 'polished_blackstone').fill(39, 6, 41, 39, 13, 41, 'polished_blackstone').set(39, 14, 41, 'campfire[lit=true,signal_fire=true]')
    k.table(30, 1, 45, 8, 2, 'spruce', things=('flower_pot', 'candle[candles=2,lit=true]', 'cake', 'flower_pot'), chairs='spruce_stairs')
    k.table(43, 1, 36, 5, 2, 'spruce', things=('candle[candles=3,lit=true]', 'flower_pot')).set(45, 1, 38, 'spruce_stairs[facing=south]')
    k.set(48, 1, 43, 'crafting_table').set(49, 1, 44, 'barrel[facing=up]').set(49, 2, 44, 'barrel[facing=west]').set(49, 1, 45, 'barrel[facing=up]').set(48, 1, 41, 'smoker[facing=west,lit=true]')
    k.crates(28, 1, 37, 6, spread=2).crates(44, 1, 50, 5, spread=2)
    k.loot(30, 1, 41, 'east', 'crossing_camp', kind='barrel')
    k.note(46, 1, 48, 'Report 9', 'Day 9. Third turning place, 177 over the lake. All well, one frostbitten nose. There is a glove lying here. We have put up in it. It is wool and warmer than the tents and there is a finger for every two of us and one over.',
           'The column passes on both sides of us and pays us no attention. They are painted. It is oil on board and quite good. From in front there is nearly nothing. When one turns the bend there is a moment when he is a line, and then he is an elephant again.',
           'None of them comes back down. We have counted for three days. They go up, and at the last bend but one they are thinner every time, and then there are thirty six, and somebody at the lake says there is a new one on the ice.',
           'The top is drawn on the board outside, with what we take to be a chimney. We go up tomorrow. It will take the morning. We shall leave the fire in.', facing='west')
    k.fill(47, 1, 49, 47, 1, 50, 'spruce_slab[type=top]').set(47, 2, 49, 'candle[candles=3,lit=true]')
    k.zone('post', 43, 1, 46, 43, 1, 46)
    hang(k, 1, (34, 46), (45, 46), (33, 38), (45, 38), (39, 52), over=5)
    hang(k, 1, (39, 60), (39, 67), over=5)
    for z in (36, 43, 51, 58, 66):
        glow(k, 29, z, 50, z, 3)
    # -- the fingers: two beds in each. One of the eight is not slept in, and the seventh has been made.
    colours = ('gray', 'red', 'blue', 'green')
    for n, (a, b, r) in enumerate(fingers):
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uz = (b[0] - a[0]) / length, (b[1] - a[1]) / length

        def along(t, s):
            return math.floor(a[0] + ux * t - uz * s), math.floor(a[1] + uz * t + ux * s)
        for s in (-1.6, 1.6):
            x, z = along(length - 1.4, s)
            if n == 3 and s > 0:
                k.set(x, 1, z, 'barrel[facing=up]').set(x, 2, z, 'candle[lit=true]')
            elif (x, 1, z - 1) in inner and (x, 1, z) in inner:
                k.bed(x, 1, z, 'north', colours[n])
        hang(k, 1, along(length - 3.5, 0), along(5, 0), over=5)
        for t in (3, 9, 14):
            x, z = along(t, 0)
            glow(k, x, z, x, z, 3)
            for s in (-2, 2):
                x, z = along(t, s)
                if (x, 1, z) in inner and k.empty(x, 1, z) and wave(x, z) > 0.45:
                    k.set(x, 1, z, ('barrel[facing=up]', 'gray_carpet', 'flower_pot', 'spruce_slab[type=bottom]')[int(wave(z, x) * 4)])
    # The thumb holds the stores, and in the end of it they have cut a door of their own.
    for x, y, z in ((56, 1, 43), (57, 1, 42), (57, 2, 42), (58, 1, 41), (60, 1, 44), (61, 1, 43), (61, 2, 43)):
        if (x, y, z) in inner:
            k.set(x, y, z, ('barrel[facing=up]', 'spruce_planks', 'hay_block')[(x + y + z) % 3])
    k.loot(59, 1, 41, 'south', 'crossing_camp')
    hang(k, 1, (58, 43), (63, 40), over=5)
    for x in range(65, 73):
        for z in range(35, 41):
            if (x, 1, z) in mask and capsule((x + 0.5, 0, z + 0.5), (64, 0, 39.6), (72, 0, 34.2), 1.3, 1.3) < 0:
                k.air(x, 1, z, x, 3, z)
    # -- outside: cut snow against the wind from the north, the sledge with the tents, the mast, seven pegs for ice axes
    for a in range(196, 345, 2):
        t = math.radians(a)
        for r in (35.4, 36.2):
            x, z = mid + math.cos(t) * r, mid + math.sin(t) * r
            for y in range(1, 4 + (a // 6) % 2):
                k.set(x, y, z, SNOW if (a // 6 + y) % 5 else FIRN)
    # The drawing on its easel, turned so that one has the real thing behind it.
    for x in (13, 19):
        k.fill(x, 1, 55, x, 7, 55, 'spruce_fence')
    k.fill(12, 3, 54, 20, 3, 54, 'stripped_spruce_log[axis=x]')
    art = ('wwwwwwwww', 'wwwwrwwww', 'wwwgkgwww', 'wwggwggww', 'wgwgwwggw', 'ggwwwgwwg')
    for row, line in enumerate(art):
        for col, ch in enumerate(line):
            k.set(12 + col, 9 - row, 54, {'w': 'white_wool', 'g': 'gray_wool', 'k': 'black_wool', 'r': 'red_wool'}[ch])
    k.set(14, 1, 52, 'barrel[facing=up]').set(14, 2, 52, 'black_candle[candles=3]').set(17, 1, 51, 'spruce_stairs[facing=south]')
    k.mast(61, 56, 1, 20, block='iron_bars', leg='iron_block', w=3, rings=5, light='redstone_lamp[lit=true]')
    for i, y in enumerate((9, 13, 17)):
        k.fill(62, y, 56, 64 - i, y, 56, 'red_wool')
    for i in range(12):
        for z in (61, 65):
            k.set(12 + i, 1 if i < 10 else i - 8, z, 'stripped_spruce_log[axis=x]')
    k.fill(12, 2, 61, 21, 2, 65, 'spruce_planks').fill(13, 3, 62, 15, 4, 64, ['orange_wool', 'yellow_wool', 'white_wool']).fill(17, 3, 62, 19, 3, 64, 'orange_wool')
    k.loot(17, 1, 59, 'north', 'crossing_camp')
    # Seven ice axes in a row beside the way up. There are pegs for seven and six are gone.
    k.fill(51, 1, 65, 57, 1, 65, 'spruce_fence').set(57, 2, 65, 'lightning_rod[facing=up]')
    for x in (51, 54):
        k.set(x, 2, 65, 'spruce_fence')
    for x, z in ((49, 72), (29, 72), (12, 40), (67, 48)):
        lamp(k, x, 1, z, h=4)
    snowed(k, skip=('spruce_planks', 'gray_wool', 'red_wool', 'iron_block', 'red_concrete_powder', 'red_concrete', 'polished_blackstone', 'orange_wool', 'yellow_wool', 'white_wool'), share=0.5, most=2)
    # A little snow has settled on the wool, not so much that one could not see what it is.
    for x, z in {(x, z) for x, y, z in mask}:
        y = top_of(k, x, z)
        if wave(x // 4, z // 4) > 0.84 and wave(x, z) > 0.25 and k.get(x, y, z).startswith('red_'):
            k.set(x, y + 1, z, layer(1))
    return lit(k)
