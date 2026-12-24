"""The places of Under the Bed (E1). copy_e1.py calls draw(c).

One thought holds them together: somebody lost each of these things, somebody else tidied, and the tidy ones moved in. Every place is one lost thing at its true size with a paper label on a
red cord, and inside it people live the way mice do. The labels count on from the shoebox to the wall. The last drawer of the matchboxes is labelled with their own names and the one after it is
empty, with a label that is already written.

It is dark down here and the only light of its own comes from a door left open, so every place carries lamps and is brighter inside than out."""

import math

import numpy as np

from craft import BACK, DIRS, LEFT, RIGHT  # noqa: F401
from joinery import cart, laid  # noqa: F401
from places_deep import CHAIN, HANGING, Body, Deep, Pose, art, ball, bar, bent, box, join, last, lathe, meet, melt, outline, plate, pockets, ring, rod, sketch, string, turned, waves, words

TAU = math.tau
DUST, PLANK, QUILT, GLOW, SHELF = 'cc:underbed_dust', 'cc:underbed_plank', 'cc:underbed_quilt', 'cc:underbed_light', 'cc:underbed_shelf'
LAND = {DUST: 7, PLANK: 2}
FLUFF = {'light_gray_wool': 3, 'gray_wool': 1, DUST: 2}
CARD = {'packed_mud': 6, 'brown_mushroom_block': 2}
PAPER, INK, CORD = 'white_concrete', 'black_concrete', 'red_wool'
BOARD = {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1}
BRASS = 'waxed_copper_block'
MARBLES = ('light_blue_stained_glass', 'orange_stained_glass', 'lime_stained_glass', 'magenta_stained_glass')


def fluff(k, *spots):
    """Balls of dust: (x, z, r) each, sunk a little into the floor."""
    for x, z, r in spots:
        k.ball(x, r * 0.45, z, r, FLUFF, squash=0.75, rough=0.5)
        for i in range(5):
            a = i * 1.3 + x
            k.soft(x + math.cos(a) * (r + 1), 1 + i % 2, z + math.sin(a) * (r + 1), 'light_gray_carpet' if i % 2 == 0 else FLUFF)
    return k


def marble(k, x, y, z, r, glass, twist='white_wool', other='yellow_concrete'):
    """A glass marble with a twist of colour in it. y is where it lies."""
    c = (x, y + r - 0.4, z)
    k.lay(lambda p: ball((p[0] - c[0], p[1] - c[1], p[2] - c[2]), r), glass)

    def swirl(px, py, pz):
        u, v, w = px - c[0], py - c[1], pz - c[2]
        a = v * 0.9 / max(1.0, r / 4)
        across = u * math.cos(a) + w * math.sin(a)
        if math.hypot(u, w) < r * 0.62 * math.sqrt(max(0, 1 - (v / r) ** 2)) + 0.3 and abs(across) < max(0.6, r * 0.16):
            return twist if (-u * math.sin(a) + w * math.cos(a)) > 0 else other
        return None
    k.lay(lambda p: ball((p[0] - c[0], p[1] - c[1], p[2] - c[2]), r - 1.0), swirl)
    return k


def number(k, x, y, z, way, text, w=None, drop=3, card=PAPER):
    """A label that hangs on its cord: x, y, z is where the cord is tied, the card hangs drop blocks under that and looks way."""
    w = w or len(text) * 4 + 5
    dx, dz = DIRS[RIGHT[BACK[way]]]
    k.fill(x, y - drop, z, x, y, z, CORD)
    for i in range(w):
        for j in range(8):
            u = i - w // 2
            if j == 7 and abs(u) > w // 2 - 2 or j == 6 and abs(u) > w // 2 - 1:
                continue
            k.set(x + dx * u, y - drop - 8 + j, z + dz * u, CORD if (u, j) == (0, 7) else card)
    look = words(text, INK)
    k.show(look, x, y - drop - 7, z, way)
    return k


# the post


def shoebox(c):
    W, H, D = 66, 46, 58
    b = c.build('underbed_shoebox', (W, H, D), 'the camp MFLUX left in a shoebox. It was standing upside down with one side propped on a pencil when they found it, with a string tied to the pencil and a '
                'biscuit in the middle. They moved in all the same: beds in match trays, a ruler for an upper floor and four shelves for what they sorted')
    k = Deep(b)
    X, ZB, tilt = 32, 17, 30
    P = Pose((X, 0.6, ZB), pitch=-tilt)
    s, co = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))

    def roof(z):
        """How high the box's bottom, which is now its roof, lies over a line across it."""
        return 0.6 + 18.6 * co + (z - ZB + 18.6 * s) * s / co
    # the floor under it: boards, and dust that was swept out of the way
    k.land(LAND, seed=1.3)
    for x in range(9, 56):
        for z in range(ZB - 1, 45):
            k.set(x, 0, z, PLANK if (x + z // 9 * 5) % 11 else 'dark_oak_planks')
    # the box: printed outside, bare card inside, upside down with its long side to the front
    whole = k.lay(lambda p: box((P(p)[0], P(p)[1] - 9.1, P(p)[2] - 15.2), 23.6, 9.5, 15.6), CARD)
    k.cut(lambda p: box((P(p)[0], P(p)[1] - 7.0, P(p)[2] - 15.2), 21.2, 9.8, 13.3))
    arrow = turned(art('.....#.....|....###....|...#####...|..#######..|.#########.|###########|....###....|....###....|....###....|....###....|....###....|....###....', {'#': PAPER}))
    up, mine = turned(words('UP', PAPER, 2)), turned(words('MINE', 'red_concrete', 2))
    shoe = turned(art('...####.............|...#####............|...###o##...........|...####o###.........|...###########......|..#################.|.###################|.###################|####################|oooooooooooooooooooo',
                      {'#': 'cyan_concrete', 'o': 'gray_concrete'}))
    three = turned(words('3', INK, 2))
    blue = 'light_blue_concrete'
    drawing = sketch(44, 18, ('yellow_concrete', (38, 3, 2.4)), ('yellow_concrete', (38, 3, 1)), ('blue_concrete', (5, 1), (5, 13)), ('blue_concrete', (6, 7), (31, 7)), ('blue_concrete', (5, 6), (32, 6)), ('blue_concrete', (32, 3), (32, 13)),
                     ('red_concrete', (12, 5), (15, 4), (18, 5), (21, 4), (24, 5), (27, 4), (31, 5)), ('orange_concrete', (9, 3, 1.6)), (INK, (9, 3)), (PAPER, (13, 9), (24, 9), (24, 14), (13, 14), (13, 9)),
                     *((ink, (x, 11), (x, 13)) for ink, x in (('red_concrete', 15), ('lime_concrete', 17), ('yellow_concrete', 20), ('magenta_concrete', 22))),
                     (INK, (28, 8), (28, 14)), (INK, (26, 10), (30, 10)), (INK, (27, 8), (29, 8)), ('lime_concrete', (1, 16), (6, 15), (14, 16), (22, 15), (30, 16), (38, 15), (42, 16)))

    def front(x, y, z):
        if y < 18 or y > 30:
            return PAPER
        return up(x + 0.0 - X, y - 19) or arrow(x - X - 16, y - 18) or arrow(x - X + 16, y - 18) or blue

    def ends(x, y, z):
        u, v, w = P((x, y, z))
        e = min(v - 1.2, 17 - v, w - 1.4, 29 - w)
        if e < 0:
            return PAPER if v < 2.4 else blue
        side = (w - 15.2) * (1 if u > 0 else -1)
        return PAPER if e < 1.2 else shoe(side + 3.6, v - 3.4) or three(side - 9.6, v - 3.4) or PAPER
    k.paint(whole, 'up', lambda x, y, z: blue if z < 9 or z > 33 or abs(x - X) > 22 else drawing(x + 0.5 - X, 27.5 - z) if 9 <= z <= 26 else None)
    k.paint(whole, 'south', front)
    k.paint(whole, 'north', lambda x, y, z: None if y > 16 else PAPER if y < 3 else mine(x + 0.5 - X, y - 4 + 0.5) or blue)
    k.paint(whole, 'east', ends).paint(whole, 'west', ends)
    for u, v in ((-19, 5.5), (-19, 11.5), (19, 5.5), (19, 11.5)):
        x, y, z = P.out(u, v, 0.5)
        k.cut(lambda p: bar((p[0] - x, p[1] - y, p[2] - z), (0, 0, -3), (0, 0, 2.6), 1.6))
        k.soft(x, y, z, 'iron_bars').soft(x - 1, y, z, 'iron_bars').soft(x + 1, y, z, 'iron_bars').soft(x, y + 1, z, 'iron_bars').soft(x, y - 1, z, 'iron_bars')
    # a ruler pushed in at one side and out at the other makes the upper floor
    RY, R0, R1 = 13, 25, 30
    for x in range(2, 63):
        for z in range(R0, R1 + 1):
            tick = z == R1 and (x - 2) % 2 == 0 or z >= R1 - 1 and (x - 2) % 10 == 0 or z == R1 - 1 and (x - 2) % 5 == 0
            k.set(x, RY, z, INK if tick else {'birch_planks': 6, 'stripped_birch_wood[axis=x]': 1})
            k.air(x, RY + 1, z, x, RY + 3, z)
    k.fill(2, RY + 1, R0, 62, RY + 1, R0, 'birch_fence')
    k.fill(2, RY + 1, R1, 20, RY + 1, R1, 'birch_fence').fill(37, RY + 1, R1, 62, RY + 1, R1, 'birch_fence')
    for x in (10, 11, 53, 54):
        k.set(x, RY + 1, R0, 'air').set(x, RY + 1, R1, 'air')
    for x in (2, 62):
        k.fill(x, RY + 1, R0, x, RY + 1, R1, 'birch_fence')
    # up to it by a stair along the back
    k.flight(15, 1, 22, 'east', RY, 3, 'birch_stairs')
    k.fill(28, RY, 22, 31, RY, 24, 'birch_planks').air(28, RY + 1, 22, 31, RY + 4, 25)
    k.fill(29, 1, 23, 29, RY - 1, 23, 'stripped_birch_log[axis=y]').fill(22, 1, 23, 22, 6, 23, 'stripped_birch_log[axis=y]')
    k.fill(28, RY + 1, 21, 31, RY + 1, 21, 'birch_fence')
    # from the end of the ruler, out in the open, a ladder up the end of the box to a strip of tape, and along that to somebody's watch on the edge
    top = round(roof(29))
    k.fill(X - 23, top, 28, X + 23, top, 30, 'smooth_sandstone').air(X - 23, top + 1, 28, X + 23, top + 4, 30)
    k.rungs(56, 29, RY + 1, top, 'east', CARD)
    for x in (X - 23, X + 23):
        k.fill(x, top - 3, 28, x, top - 1, 30, 'smooth_sandstone')
    lx, lz = 32, 33
    ly = round(roof(lz)) + 1
    k.fill(lx - 4, ly - 1, lz - 1, lx + 4, ly - 1, lz + 2, 'smooth_sandstone').air(lx - 4, ly, lz - 2, lx + 4, ly + 4, lz + 2)
    k.fill(lx - 1, ly - 2, 31, lx + 1, ly - 2, 31, 'smooth_sandstone')
    k.fill(lx - 4, ly, lz + 2, lx + 4, ly, lz + 2, 'birch_fence').fill(lx - 4, ly, lz, lx - 4, ly, lz + 2, 'birch_fence').fill(lx + 4, ly, lz, lx + 4, ly, lz + 2, 'birch_fence')
    k.chair(lx + 2, ly, lz + 1, 'south', 'birch_stairs').set(lx - 4, ly + 1, lz + 2, 'lantern').set(lx + 4, ly + 1, lz + 2, 'lantern').set(lx - 3, ly, lz + 1, 'barrel[facing=up]')
    # a match stuck through the edge with a button on it is the crow's nest
    ny = ly + 7
    k.disc(lx, ny, lz + 1, 3.7, 'pink_concrete').disc(lx, ny + 1, lz + 1, 3.7, 'pink_concrete', inner=2.7)
    k.fill(lx, ly - 2, lz + 1, lx, ny + 4, lz + 1, 'stripped_birch_log[axis=y]').ball(lx, ny + 5.6, lz + 1, 1.5, 'red_concrete')
    k.rungs(lx, lz, ly, ny, 'north').air(lx, ny + 1, lz, lx, ny + 2, lz)
    k.loot(lx - 2, ny + 1, lz + 1, 'east').set(lx + 2, ny + 1, lz + 2, 'lantern')
    number(k, 13, 15, 43, 'south', '21', drop=2)

    # the pencil, on its point, with the rubber under the rim, and the string
    a, e = (X + 9, 0.0, 48.5), (X + 6, 16.2, 43.6)
    k.lay(lambda p: bar(p, a, e, 2.3), lambda x, y, z: pencil((x, y, z), a, e))
    k.lay(lambda p: ring((p[0] - X - 7.4, p[1] - 8, p[2] - 46.1), 2.6, 0.75), CORD)
    k.rope((X + 10, 8, 46), (W - 6, 1, 47), 1.5, CORD)
    for i in range(12):
        k.set(W - 6 + i, 1 if i < 3 else 0, 47 - round(1.4 * math.sin(i * 0.7)), CORD)

    # under the box. The bait, which is the table
    bx, bz = 31, 36
    k.lay(lambda p: meet(bar((p[0] - bx, p[1] - 1, p[2] - bz), (0, -0.5, 0), (0, 0.6, 0), 4.7), -bar((p[0] - bx - 5, p[1] - 1, p[2] - bz + 3), (0, -2, 0), (0, 2, 0), 2.4)),
          lambda x, y, z: 'orange_terracotta' if math.hypot(x - bx, z - bz) > 3.8 else 'brown_terracotta' if (x * 2 + z) % 5 == 0 else 'yellow_terracotta')
    for x, z, way in ((bx - 6, bz - 1, 'east'), (bx - 6, bz + 1, 'east'), (bx - 2, bz + 6, 'north'), (bx + 1, bz + 6, 'north'), (bx - 1, bz - 6, 'south'), (bx + 6, bz + 2, 'west')):
        k.chair(x, 1, z, way, 'spruce_stairs')
    for x, z, what in ((bx - 4, bz - 1, 'candle[candles=1,lit=false]'), (bx - 3, bz + 1, 'white_candle[candles=2,lit=true]'), (bx - 1, bz + 3, 'flower_pot'), (bx + 2, bz + 3, 'candle[candles=1,lit=false]'), (bx, bz - 3, 'potted_dead_bush')):
        k.set(x, 2, z, what)
    # beds in four match trays, a paper sheet between them
    for i, (z, colour, tray) in enumerate(((22, 'gray', 'red_concrete'), (27, 'light_gray', 'yellow_concrete'), (32, 'gray', 'blue_concrete'), (37, 'white', 'red_concrete'))):
        for x in range(11, 17):
            for q in range(z - 1, z + 3):
                if x in (11, 16) or q in (z - 1, z + 2):
                    k.set(x, 1, q, PAPER if x == 16 and q in (z, z + 1) else tray)
        k.air(16, 1, z, 16, 1, z + 1)
        k.bed(14, 1, z, 'west', colour).set(12, 1, z, 'barrel[facing=up]').set(12, 2, z, 'candle[candles=2,lit=true]').set(12, 1, z + 1, 'spruce_slab[type=bottom]')
        if i < 3:
            k.fill(11, 1, z + 3, 15, 3, z + 3, 'white_wool' if i % 2 else PAPER).set(15, 3, z + 3, 'white_wool_slab[type=bottom]')
    # four shelves, a label over each and one of the kind on top of it
    for i in range(4):
        x = 34 + i * 5
        k.fill(x, 1, 20, x + 3, 2, 20, SHELF).fill(x, 3, 20, x + 3, 3, 20, PAPER).fill(x + 1, 3, 20, x + 2, 3, 20, INK)
        k.fill(x - 1, 1, 20, x - 1, 4, 20, 'stripped_spruce_log[axis=y]').fill(x, 1, 19, x + 3, 3, 19, 'spruce_planks')
    k.fill(53, 1, 20, 53, 4, 20, 'stripped_spruce_log[axis=y]')
    k.fill(33, 4, 19, 53, 4, 20, 'spruce_slab[type=top]')
    marble(k, 35.5, 5, 20, 1.7, 'light_blue_stained_glass')
    for x, y, what in ((40, 5, 'cyan_wool'), (41, 5, 'white_wool'), (42, 5, 'cyan_wool'), (40, 6, 'white_wool'), (40, 7, 'cyan_wool')):
        k.set(x, y, 20, what)
    k.show(art('.###.|#####|#.#.#|#####|#.#.#|#####|.###.', {'#': 'pink_concrete', '.': None}), 45, 5, 20, 'south')
    k.show(art('.###.|#ooo#|#o#o#|#ooo#|.###.', {'#': 'yellow_terracotta', 'o': 'gold_block'}), 50, 5, 20, 'south')
    # stores, a bench and a stove made of a thimble
    k.fill(48, 1, 25, 53, 1, 26, 'barrel[facing=up]').fill(50, 2, 25, 53, 2, 26, 'barrel[facing=west]').set(49, 2, 26, 'white_wool').set(48, 2, 25, 'lantern')
    k.set(53, 1, 24, 'composter').set(52, 1, 24, 'barrel[facing=up]')
    k.set(50, 1, 33, 'smithing_table').set(51, 1, 33, 'crafting_table').set(52, 1, 33, 'grindstone[face=floor,facing=north]').set(53, 1, 33, 'barrel[facing=up]').set(53, 2, 33, 'lantern').set(51, 1, 35, 'spruce_stairs[facing=south]')
    k.lay(lambda p: lathe((p[0] - 21, p[1], p[2] - 32), [(0.6, 2.5), (4.6, 2.0), (5.4, 0.4)]), lambda x, y, z: 'polished_andesite' if (x + y * 2 + z) % 3 else 'light_gray_concrete')
    k.set(21, 1, 34, 'smoker[facing=south,lit=true]').set(21, 2, 34, 'iron_trapdoor[facing=south,half=bottom,open=true]')
    k.fill(21, 6, 32, 21, round(roof(32)) + 3, 32, 'polished_blackstone_wall').set(21, round(roof(32)) + 4, 32, 'campfire[lit=true,signal_fire=false]')
    # the watch over the string
    k.table(43, 1, 40, 3, 2, 'spruce').chair(44, 1, 42, 'north', 'spruce_stairs').set(43, 2, 40, 'lantern').set(45, 2, 41, 'flower_pot').set(47, 1, 41, 'stripped_spruce_log[axis=y]').set(47, 2, 41, 'bell[attachment=floor,facing=south]')
    # lamps on thread
    for x, z, y in ((19, 27, 9), (31, 35, 9), (44, 30, 9), (39, 22, 9), (52, 38, 7), (24, 41, 8), (15, 35, 9)):
        k.set(x, y, z, HANGING)
    for x in (8, 58):
        k.set(x, RY + 2, R0, 'lantern')
    k.set(29, RY + 1, 24, 'barrel[facing=up]').set(40, RY + 1, 26, 'barrel[facing=up]').set(41, RY + 1, 26, 'barrel[facing=west]').set(40, RY + 2, 26, 'lantern')
    k.bed(46, RY + 1, 26, 'east', 'light_gray').set(48, RY + 1, 26, 'barrel[facing=up]')
    fluff(k, (5, 12, 2.6), (60, 14, 2.2), (6, 47, 2.0), (22, 52, 2.4), (58, 53, 1.8), (14, 6, 1.8))
    marble(k, 13, 1, 51, 2.6, 'orange_stained_glass', other='red_concrete')
    k.zone('post', 27, 1, 42, 35, 3, 44).zone('bed', 13, 1, 22, 14, 1, 23).zone('storage', 48, 1, 25, 53, 2, 26).zone('bench', 50, 1, 33, 52, 1, 33)
    k.loot(52, 1, 28, 'west', kind='barrel').loot(12, 1, 41, 'east')
    k.note(37, 1, 23, 'Shelf Rules', 'Bring us what you dig out of the dust. One kind to a shelf. A full shelf is a good shelf and we will pay for it.',
           'We have left space for more kinds than we found. Some labels are blank because we did not know what to call them yet.', facing='south')
    k.note(46, 1, 39, 'String Log', 'Day 1. The box was already up on the pencil when we got here. It keeps the dust out. There is a string on the pencil that goes off into the dark. Nobody has pulled it.',
           'Day 3. Nobody has cut it either. We could not agree on what that would do.',
           'Day 9. There was a biscuit under the middle of the box. We took it for a table. Pim says you do not put a biscuit under a box and a string on a stick unless you want something to come and stand under it.',
           'Day 10. We have put a bell on the string.', facing='south')
    k.note(lx + 2, ny + 1, lz, 'From Up Here', 'The roof has been drawn on. You cannot tell from the ground but from this button it is the right way up. It is a bed and there is a box under the bed and there are four of us in the box. That is correct.',
           'We have asked each other who the tall one next to the box is. We have stopped asking.', 'You can follow the string for about a mile with the glass. It is quite straight. Then there is a knee.', facing='west')
    return last(k)


# the matchboxes


def label_row(c):
    W, H, D = 70, 64, 56
    b = c.build('underbed_label_row', (W, H, D), 'fifteen matchboxes glued into a chest of drawers by the ones who tidied. Marbles, buttons, coins, teeth: one kind to a drawer, a number on every drawer, the matches it took '
                'left lying about. The fifteenth drawer is where they slept. The sixteenth is shut and they turned its label round so that nobody would read it from the front')
    k = Deep(b)
    X0, Z0, Z1 = 7, 6, 27
    k.land(LAND, seed=4.1)
    pull = {(0, 0): 17, (1, 0): 6, (2, 0): 14, (0, 1): 12, (1, 1): 13, (2, 1): 4, (0, 2): 5, (1, 2): 8, (2, 2): 9, (0, 3): 2, (1, 3): 3, (2, 3): 5, (0, 4): 0, (1, 4): 3, (2, 4): 0}
    inks = ('red_concrete', 'yellow_concrete', 'cyan_concrete', 'orange_concrete', 'light_gray_concrete')
    tray, wood = {'birch_planks': 5, 'stripped_birch_wood[axis=x]': 1}, 'stripped_birch_log[axis=y]'
    strip = {'brown_terracotta': 4, 'brown_concrete_powder': 2, 'granite': 1}
    for (c_, r), d in pull.items():
        x0, y0, zf, ink = X0 + 14 * c_, 9 * r, Z1 + d, inks[(c_ * 2 + r) % 5]
        # the sleeve, with the strip you strike on along its sides and dust where the drawer was
        k.fill(x0, y0, Z0, x0 + 13, y0 + 8, Z1, ink)
        for x in (x0, x0 + 13):
            k.fill(x, y0 + 2, Z0 + 1, x, y0 + 6, Z1 - 1, strip)
        k.fill(x0 + 1, y0 + 1, Z0, x0 + 12, y0 + 7, Z1, FLUFF)
        # the drawer
        k.fill(x0 + 1, y0 + 1, zf - 20, x0 + 12, y0 + 5, zf, tray).fill(x0 + 1, y0 + 6, zf, x0 + 12, y0 + 7, zf, tray)
        k.air(x0 + 1, y0 + 6, zf - 20, x0 + 12, y0 + 7, zf - 1)
        k.fill(x0 + 1, y0 + 6, zf - 20, x0 + 12, y0 + 7, zf - 20, tray)
        k.air(x0 + 2, y0 + 2, zf - 19, x0 + 11, y0 + 7, zf - 1)
        # its number, a brass stud and the hole somebody small has gnawed
        n = 2 + c_ + r * 3
        k.fill(x0 + 1, y0 + 1, zf + 1, x0 + 9, y0 + 7, zf + 1, PAPER)
        for x, y in ((x0 + 1, y0 + 1), (x0 + 1, y0 + 7), (x0 + 9, y0 + 1), (x0 + 9, y0 + 7)):
            k.set(x, y, zf + 1, 'air')
        if n < 16:
            k.show(words(str(n), INK), x0 + 5, y0 + 2, zf + 1, 'south')
        k.fill(x0 + 11, y0 + 6, zf + 1, x0 + 12, y0 + 6, zf + 1, 'gold_block')
        if n not in (14, 15, 16):
            k.air(x0 + 10, y0 + 2, zf, x0 + 11, y0 + 4, zf + 1).air(x0 + 10, y0 + 5, zf, x0 + 10, y0 + 5, zf + 1)
        for z in range(zf - 17, Z1 + 1, 6):
            if z >= Z0 + 1 and n != 14:
                k.set(x0 + 6, y0 + 7, z, HANGING)

    def inside(n):
        c_, r = (n - 2) % 3, (n - 2) // 3
        return X0 + 14 * c_ + 2, 9 * r + 2, Z1 + pull[c_, r] - 1
    # the ways up: a match under the edge of the drawer above with rungs on it
    for low, high in ((2, 5), (5, 8), (8, 11), (6, 9), (9, 12), (4, 7), (10, 13), (13, 16)):
        x, y, _ = inside(low)
        _, top, z = inside(high)
        k.fill(x + 8, y, z + 1, x + 8, top - 2, z + 1, wood)
        if high == 16:
            k.fill(x + 8, y, z + 1, x + 8, top + 5, z + 1, wood)
        k.rungs(x + 8, z + 2, y, top - 1 if high < 16 else top + 6, 'south')
    k.set(X0 + 28 + 10, 45, Z1 + 1, 'air')
    # planks from drawer to drawer
    for n, z in ((5, 34), (9, 31)):
        x, y, _ = inside(n)
        k.air(x + 10, y, z, x + 13, y + 3, z + 1).fill(x + 10, y - 1, z, x + 13, y - 1, z + 1, 'spruce_planks')
    # 2 marbles
    x, y, z = inside(2)
    for i, q, r_, glass in ((3, 3, 2.3, 0), (2, 8, 1.8, 1), (3, 13, 2.4, 2), (2, 17, 1.5, 3)):
        marble(k, x + i, y, z - q, r_, MARBLES[glass])
    # 3 buttons, on their edges like plates in a rack
    x, y, z = inside(3)
    for i, colour in enumerate(('pink', 'white', 'light_blue', 'yellow', 'red')):
        k.show(art('.###.|#.#.#|#####|#.#.#|.###.', {'#': colour + '_concrete'}), x + 3, y, z - 2 - i * 3, 'south')
    k.loot(x + 3, y, z - 17, 'south')
    # 4 coins
    x, y, z = inside(4)
    for i, (a, q, h) in enumerate(((2, 2, 3), (5, 4, 1), (2, 7, 5), (4, 11, 2), (2, 14, 4), (4, 17, 3))):
        for j in range(h):
            k.disc(x + a + (j * 7 % 3 == 1) * 0.4, y + j, z - q, 1.5, ('gold_block', 'waxed_copper_block', 'iron_block')[(i + (j == h - 1)) % 3])
    # 5 hairpins, stuck in like hoops on a lawn
    x, y, z = inside(5)
    for q in range(3, 19, 3):
        for a in (1, 6):
            k.fill(x + a, y, z - q, x + a, y + 3, z - q, 'blackstone_wall')
        k.fill(x + 1, y + 4, z - q, x + 6, y + 4, z - q, 'blackstone_wall')
    # 6 milk teeth
    x, y, z = inside(6)
    for a, q in ((1, 2), (4, 5), (1, 8), (4, 11), (1, 14), (3, 17)):
        for i, e in ((0, 0), (2, 0), (0, 1), (2, 1)):
            k.set(x + a + i, y, z - q - e, 'bone_block[axis=y]').set(x + a + i, y + 3, z - q - e, 'smooth_quartz')
        k.fill(x + a, y + 1, z - q - 1, x + a + 2, y + 2, z - q, 'smooth_quartz')
    k.note(x + 7, y, z - 17, 'Drawer 6', 'Milk teeth. Twenty of them, which is all there are. Each one had a coin next to it. The coins are in 4.', 'Somebody paid for these and then left them here.', facing='south')
    # 7 one of every sock
    x, y, z = inside(7)
    for i, (one, two) in enumerate((('red', 'white'), ('blue', 'yellow'), ('lime', 'black'), ('purple', 'pink'), ('orange', 'light_blue'))):
        k.show(art('ab.|ab.|cd.|abbb|cddd'.replace('b', 'a').replace('d', 'c'), {'a': one + '_wool', 'c': two + '_wool'}), x + 3, y, z - 3 - i * 3, 'south')
        k.set(x + 2, y + 5, z - 3 - i * 3, 'spruce_fence').set(x + 3, y + 5, z - 3 - i * 3, 'spruce_fence')
    k.fill(x, y + 5, z - 16, x, y + 5, z - 3, 'spruce_fence').fill(x + 1, y + 5, z - 16, x + 1, y + 5, z - 3, 'spruce_fence')
    # 8 beads on their threads
    x, y, z = inside(8)
    beads = ('red_concrete', 'yellow_concrete', 'light_blue_concrete', 'white_concrete', 'lime_concrete', 'magenta_concrete')
    for s, q in enumerate((5, 9, 13, 17)):
        for i in range(10):
            k.set(x + i, y + 4 - round(1.6 * math.sin(math.pi * i / 9)), z - q, beads[(i * (s + 1) + s) % 6])
    for i, (a, q) in enumerate(((1, 2), (4, 7), (2, 11), (5, 15))):
        k.ball(x + a, y + 0.6, z - q, 1.4, beads[i])
    # 9 keys
    x, y, z = inside(9)
    key = '.###...........|#...#..........|#...##########.|#...#.....#.##.|.###......#..#.'
    k.show(art(key, {'#': 'gold_block'}), x, y, z - 9, 'east').show(art(key[::-1], {'#': 'waxed_weathered_copper'}), x + 1, y, z - 9, 'east')
    k.loot(x + 4, y, z - 17, 'south', kind='barrel')
    # 10 dolls' eyes, all of them on the hole in the front
    x, y, z = inside(10)
    for i, (a, q, colour) in enumerate(((1, 5, 'light_blue'), (4, 8, 'brown'), (1, 11, 'green'), (5, 13, 'light_blue'), (2, 16, 'blue'))):
        k.ball(x + a, y + 1, z - q, 1.8, 'white_concrete')
        if i != 3:
            k.set(x + a, y + 1, z - q + 2, INK).set(x + a, y + 2, z - q + 1, colour + '_concrete').set(x + a + 1, y + 1, z - q + 1, colour + '_concrete').set(x + a - 1, y + 1, z - q + 1, colour + '_concrete')
        else:
            k.fill(x + a - 1, y + 1, z - q + 1, x + a + 1, y + 2, z - q + 1, 'pink_terracotta').fill(x + a - 1, y + 1, z - q + 2, x + a + 1, y + 1, z - q + 2, 'pink_terracotta')
    # 11 crumbs, which is the kitchen
    x, y, z = inside(11)
    for a, q, r_ in ((1, 3, 1.5), (2, 6, 2.0), (1, 9, 1.2)):
        k.ball(x + a, y + 0.5, z - q, r_, {'orange_terracotta': 3, 'yellow_terracotta': 2, 'brown_terracotta': 1}, rough=0.5)
    k.set(x, y, z - 12, 'smoker[facing=east,lit=true]').set(x, y, z - 13, 'crafting_table').set(x, y, z - 14, 'barrel[facing=up]').set(x, y + 1, z - 14, 'cake[bites=2]').set(x, y, z - 15, 'water_cauldron[level=3]')
    k.table(x + 3, y, z - 17, 3, 2, 'spruce', things=('candle[candles=2,lit=true]',)).chair(x + 3, y, z - 15, 'north').chair(x + 5, y, z - 15, 'north')
    # 12 pencils, too long for it, and somebody's desk
    x, y, z = inside(12)
    for (a, e, colour) in (((1.5, 1, -9), (3, 8.6, 9), 'yellow'), ((5, 1, -7), (0, 7.6, 7), 'red'), ((3, 1, -8), (6, 9.5, 5.5), 'lime')):
        p0, p1 = tuple(v + w for v, w in zip((x, y, z), a)), tuple(v + w for v, w in zip((x, y, z), e))
        k.lay(lambda p: bar(p, p0, p1, 0.8), lambda px, py, pz: ink_of(pencil((px, py, pz), p1, p0, tail=False), colour))
    k.desk(x + 3, y, z - 17, 'north', 3, 'spruce').chair(x + 4, y, z - 15, 'north')
    # 13 something with a cloth over it. It is warm
    x, y, z = inside(13)
    k.lay(lambda p: lathe((p[0] - x - 3, p[1] - y, p[2] - z + 9), [(-0.5, 3.0), (1.5, 2.6), (3.2, 2.0), (4.4, 0.6)]), 'white_wool')
    k.ball(x + 3, y + 1, z - 9, 1.2, 'air').set(x + 3, y, z - 9, 'light[level=15]')
    for i in range(12):
        a = i * TAU / 12
        k.soft(x + 3 + 3.6 * math.cos(a), y, z - 9 + 3.6 * math.sin(a), 'white_carpet')
    k.set(x + 3, y, z - 6, 'orange_stained_glass')
    k.note(x + 7, y, z - 16, 'Drawer 13', 'We do not know what this is. It was under the bed with the rest so it gets a number like the rest.', 'It is warm and it does not mind the cloth. Whoever takes the cloth off can write the label.', facing='south')
    # 14 dust, pressed down
    x, y, z = inside(14)
    k.fill(x - 1, y, z - 19, x + 10, y + 5, z, FLUFF)
    # 15 us
    x, y, z = inside(15)
    for i, colour in enumerate(('gray', 'light_gray', 'white', 'gray', 'red')):
        q = 2 + i * 3
        k.bed(x + 1, y, z - q, 'west', colour).set(x - 1, y + 1, z - q, PAPER).set(x, y, z - q - 1, 'spruce_slab[type=top]').set(x, y + 1, z - q - 1, 'candle[candles=1,lit=%s]' % ('false' if i == 3 else 'true'))
    k.set(x + 1, y, z - 17, 'barrel[facing=up]').set(x + 1, y, z - 18, 'barrel[facing=east]')
    k.rug(x + 4, z - 14, x + 7, z - 4, y, 'gray', edge='red')
    k.fill(x + 5, y, z - 12, x + 6, y, z - 6, 'spruce_slab[type=top]').set(x + 5, y + 1, z - 7, 'candle[candles=3,lit=true]').set(x + 6, y + 1, z - 10, 'flower_pot').set(x + 5, y + 1, z - 11, 'cake[bites=4]')
    for q in (6, 8, 10, 12):
        k.chair(x + 7, y, z - q, 'west')
    k.chair(x + 5, y, z - 13, 'south')
    k.note(x + 4, y, z - 17, 'Drawer 15', 'There were labels left over when everything had one. So we wrote ours.', 'One bed each and a number on a string for the wrist. It is easier. When one of us goes missing we know which one.',
           'It is Pim we do not know about. The bed is his. The label on it is not in his hand.', facing='south')
    k.air(x + 9, y + 6, z - 14, x + 9, y + 6, z - 14).rungs(x + 9, z - 14, y, y + 6, 'west', wood)
    # and through the dust behind the beds into 16
    k.air(x + 7, y, z - 20, x + 9, y + 1, z - 19).air(x + 7, y, z - 21, x + 15, y + 1, z - 21).air(x + 7, y, z - 20, x + 7, y + 1, z - 20)
    x, y, z = inside(16)
    k.air(x - 4, y, z - 18, x, y + 1, z - 17).fill(x - 4, y - 1, z - 18, x - 1, y - 1, z - 17, tray)
    k.bed(x + 4, y, z - 4, 'south', 'white').set(x + 3, y, z - 3, 'spruce_slab[type=top]').set(x + 3, y + 1, z - 3, 'white_candle[candles=1,lit=true]').set(x + 5, y, z - 3, 'barrel[facing=up]')
    k.rug(x + 3, z - 9, x + 6, z - 6, y, 'white', edge='red')
    k.loot(x + 8, y, z - 2, 'west')
    k.note(x + 1, y, z - 3, 'Drawer 16', 'This one had its label when we found it, before we had written any. It is a name. It is not one of ours.', 'We made up the bed. We turned the label round, so that you would not have to read it from down there.', facing='north')
    # pictures on the lids of the three on top
    for c_, look in enumerate((art('...........|..oooo.....|.o####o..k.|o##oo##o..k|o#o##o#o.kk|o#o#oo#okkk|o##o###okk.|.o####okkk.|kkkkkkkkk..|...........', {'o': 'brown_concrete', '#': 'orange_concrete', 'k': 'yellow_concrete'}),
                               art('.....#.....|...#####...|..#######..|.#########.|###########|#..#.#.#..#|.....#.....|.....#.....|.....#..#..|.....####..', {'#': 'white_concrete'}),
                               art('....##.....|...####....|..######...|..######.##|########.#.|#.######.#.|#.######.#.|#.########.|.#######...|..######...', {'#': 'white_concrete'}))):
        x0, field = X0 + 14 * c_, ('light_blue_concrete', 'blue_concrete', 'red_concrete')[c_]
        for x in range(x0 + 1, x0 + 13):
            for z in range(Z0 + 1, Z1):
                k.set(x, 44, z, look(x - x0 - 6, 21.5 - z) or field)
    # on the roof: the hatch, the wash and one match that is lit
    x, y, z = inside(15)
    k.air(x + 9, 44, z - 14, x + 9, 44, z - 14).set(x + 9, 44, z - 14, 'ladder[facing=west]').set(x + 10, 44, z - 14, 'red_concrete')
    fx, fz = X0 + 7, 11
    k.disc(fx, 45, fz, 3.2, 'light_blue_concrete').disc(fx, 46, fz, 2.2, 'light_blue_concrete')
    k.fill(fx, 45, fz, fx, 55, fz, wood).fill(fx + 1, 45, fz, fx + 1, 55, fz, wood).fill(fx, 45, fz + 1, fx, 55, fz + 1, wood).fill(fx + 1, 45, fz + 1, fx + 1, 55, fz + 1, wood)
    k.lay(lambda p: ball((p[0] - fx - 0.5, p[1] - 56, p[2] - fz - 0.5), 1.9), {'black_concrete': 1, 'red_concrete': 2})
    k.lay(lambda p: lathe((p[0] - fx - 0.5, p[1] - 55.5, p[2] - fz - 0.5), [(0, 1.0), (2, 2.7), (4, 2.0), (6, 0.9), (8, 0.2)]), 'orange_stained_glass', soft=True)
    k.lay(lambda p: lathe((p[0] - fx - 0.5, p[1] - 56.5, p[2] - fz - 0.5), [(0, 0.5), (1.6, 1.4), (3.4, 0.5)]), 'shroomlight')
    for a, colour in ((0, 'white'), (2, 'gray'), (3, 'light_gray'), (6, 'red'), (8, 'white')):
        k.fill(X0 + 16 + a, 46, Z0 + 3, X0 + 16 + a, 47 - (a % 3 == 0), Z0 + 3, colour + '_wool')
    k.fill(X0 + 15, 48, Z0 + 3, X0 + 26, 48, Z0 + 3, 'spruce_fence').fill(X0 + 15, 45, Z0 + 3, X0 + 15, 48, Z0 + 3, 'spruce_fence').fill(X0 + 26, 45, Z0 + 3, X0 + 26, 48, Z0 + 3, 'spruce_fence')
    k.air(X0 + 16, 45, Z0 + 3, X0 + 25, 45, Z0 + 3)
    for a in (0, 2, 3, 6, 8):
        k.soft(X0 + 16 + a, 47, Z0 + 3, 'white_wool')
    k.set(X0 + 30, 45, Z1 - 1, 'lantern').set(X0 + 40, 45, Z1 - 1, 'lantern').set(X0 + 13, 45, Z1 - 1, 'lantern')

    # one box stands on its end: the office, with the watch in the drawer that sticks out of its top
    tx, tz = 53, 22
    k.fill(tx, 0, tz, tx + 8, 21, tz + 13, 'lime_concrete')
    k.fill(tx + 2, 1, tz, tx + 6, 20, tz + 13, strip).fill(tx, 1, tz + 1, tx + 8, 20, tz + 12, 'lime_concrete')
    k.fill(tx + 1, 0, tz + 1, tx + 7, 27, tz + 12, tray)
    k.air(tx + 2, 1, tz + 2, tx + 6, 7, tz + 11).air(tx + 2, 9, tz + 2, tx + 6, 14, tz + 11).air(tx + 2, 16, tz + 2, tx + 6, 26, tz + 11)
    k.air(tx + 7, 23, tz + 3, tx + 8, 26, tz + 10)
    k.fill(tx + 2, 21, tz + 2, tx + 6, 21, tz + 11, 'spruce_planks')
    k.show(art('..####.....|.##..##....|.#.##.#....|.##..##.#..|..####..#..|...##..##..|..#######..|.#..##.....|#...##.....', {'#': 'white_concrete'}), tx + 8, 9, tz + 6, 'east')
    k.door(tx + 4, 1, tz + 13, 'south', 'spruce_door').air(tx + 4, 1, tz + 12, tx + 4, 2, tz + 12).set(tx + 4, 0, tz + 14, 'spruce_planks')
    k.rungs(tx + 2, tz + 3, 1, 21, 'east').air(tx + 2, 22, tz + 3, tx + 2, 23, tz + 3)
    k.fill(tx + 3, 8, tz + 2, tx + 6, 8, tz + 11, 'spruce_planks').fill(tx + 3, 15, tz + 2, tx + 6, 15, tz + 11, 'spruce_planks')
    k.pierce(tx + 6, 3, tz + 7, 'east', 3, 3, 'glass_pane').pierce(tx + 6, 17, tz + 7, 'east', 3, 2, 'glass_pane').pierce(tx + 4, 10, tz + 11, 'south', 3, 3, 'glass_pane')
    k.desk(tx + 5, 1, tz + 3, 'north', 2, 'spruce').chair(tx + 5, 1, tz + 5, 'north').shelves(tx + 2, 1, tz + 6, 'east', 4, 4)
    k.note(tx + 6, 1, tz + 10, 'Row 1', 'Row 1. Marbles, buttons, coins and one of every sock. Each has a label and each label has a number.',
           'We started at the wall. The numbers go up each time we turn round. We have stopped turning round.', facing='west')
    for q in range(3):
        k.fill(tx + 6, 9 + q, tz + 2 + q, tx + 6, 9 + q, tz + 4 + q, 'white_wool')
    k.fill(tx + 3, 9, tz + 9, tx + 6, 10, tz + 10, 'barrel[facing=west]').set(tx + 4, 11, tz + 9, 'lantern').set(tx + 6, 9, tz + 7, 'chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=true,slot_4_occupied=false,slot_5_occupied=true]')
    k.bed(tx + 5, 16, tz + 6, 'south', 'light_gray').set(tx + 6, 16, tz + 6, 'barrel[facing=up]').set(tx + 6, 17, tz + 6, 'lantern')
    k.chair(tx + 5, 22, tz + 6, 'east', 'spruce_stairs').set(tx + 6, 22, tz + 9, 'spruce_fence').set(tx + 6, 23, tz + 9, 'lantern').loot(tx + 4, 22, tz + 10, 'north', kind='barrel')
    for y, q in ((7, 6), (14, 6), (20, 6)):
        k.set(tx + 4, y, tz + q, HANGING)
    # matches that were used
    for a, e, dead in (((55, 1, 45), (36, 1, 50), True), ((4, 1, 50), (20, 1.4, 52), True), ((63, 1, 12), (52, 1, 5), False)):
        k.lay(lambda p: bar(p, a, e, 0.9), lambda px, py, pz: match_ink((px, py, pz), a, e, dead))
        k.lay(lambda p: ball(tuple(p[i] - e[i] - (0, 0.4, 0)[i] for i in range(3)), 1.6), 'black_concrete' if dead else 'red_concrete')
    for x0, zf, colour in ((X0, Z1 + 17, 'yellow'), (X0 + 14, Z1 + 6, 'white'), (X0 + 28, Z1 + 14, 'light_blue')):
        k.disc(x0 + 10.5, 1, zf + 3, 2.2, colour + '_concrete')
    fluff(k, (24, 47, 2.2), (4, 30, 2.4), (47, 50, 1.7), (64, 40, 2.4), (30, 3, 2.2))
    return last(k)


# the sock


def sock_tent(c):
    W, H, D = 86, 58, 52
    b = c.build('underbed_sock_tent', (W, H, D), 'one sock, standing up. They live in it on floors made of buttons, they have darned it in the wrong colour because that was the wool there was, and they stood a mirror '
                'at its toe so that it would stop asking after the other one. A thread runs from its top to a needle and in the eye of the needle is what they would not leave lying about')
    k = Deep(b)
    zc = 20
    k.land(LAND, seed=2.2)

    def sock(p, more=0.0):
        q = (p[0], p[1], zc + (p[2] - zc) * 1.1)
        leg = rod(q, (22, 62, zc), (25, 10, zc), 9.8, 8.9)
        foot = rod(q, (25, 5.2, zc), (59, 5.0, zc), 8.9, 8.4)
        d = melt(melt(leg, foot, 6.0), ball((q[0] - 21.5, q[1] - 5.4, q[2] - zc), 9.2), 3.0)
        fold = np.exp(-((q[1] - 19) / 5.0) ** 2) * np.sin(q[1] * 1.35 + (q[0] - 25) * 0.12) * 0.7
        cuff = np.where(np.abs(q[1] - 48.6) < 2.3, -0.9, 0.0)
        return meet(d - fold + cuff + more, q[1] - 50.4)
    three = ('cyan_wool', 'white_wool', 'light_gray_wool')

    def stripes(x, y, z):
        if y > 44:
            return 'cyan_wool' if (x + z) % 2 or y > 47 else 'cyan_terracotta'
        if (x - 17) ** 2 + (y - 5) ** 2 < 52 or x > 59:
            return 'cyan_wool'
        s = 19 - y if y > 19 else 22 + x - 37 if x > 37 else math.atan2(19 - y, 37 - x) * 14
        return three[math.floor(s / 3) % 3]
    k.lay(sock, stripes)
    inner = k.body(lambda p: meet(sock(p, 2.1), 0.6 - p[1]))
    k.cut(inner)
    lx, lz, floors = 19, 21, ((13, 'red'), (21, 'light_blue'), (29, 'yellow'), (37, 'pink'), (45, 'white'))
    for y, colour in floors:
        for x, _, z in Body(inner.m & (np.indices(inner.m.shape)[1] == y)).cells():
            if x > 33:
                continue
            hole = x in (19, 20, 25, 26) and z in (17, 18, 22, 23)
            k.set(x, y, z, 'light_gray_stained_glass' if hole else colour + '_concrete')
        k.air(lx, y, 22, lx + 1, y, 23)
    k.fill(lx - 1, 1, 22, lx - 1, 45, 22, 'stripped_birch_log[axis=y]').rungs(lx, 22, 1, 45, 'east')
    k.fill(lx - 1, 46, 22, lx - 1, 48, 22, 'stripped_birch_log[axis=y]')
    # a hole worn in the toe is the door, and there are moth holes for windows
    k.cut(lambda p: ball((p[0] - 66, p[1] - 2.4, p[2] - zc), 5.0, 3.8, 2.9))
    k.fill(63, 0, zc - 2, 69, 0, zc + 2, PLANK).disc(70, 0, zc, 2.6, 'red_concrete')
    for y, z in ((7, zc - 2), (6, zc + 2), (6, zc)):
        k.fill(66, y - 1, z, 66, y + 1, z, 'cyan_wool')
    for x, y, way in ((22, 16, 'south'), (28, 24, 'north'), (29, 24, 'south'), (25, 32, 'north'), (41, 6, 'north'), (52, 6, 'north'), (33, 6, 'north')):
        k.pierce(x, y, zc, way, 2, 2, 'white_stained_glass_pane', back=1)
    for y, z in ((16, zc - 2), (24, zc - 3), (32, zc - 2), (40, zc - 3)):
        k.pierce(24, y, z, 'west', 2, 2, 'white_stained_glass_pane', back=1)
    # the darn, in the wrong wool
    def darn(x, y, z):
        if abs(x - 24) + abs(y - 30) > 9 or abs(x - 24) > 6 or abs(y - 30) > 6:
            return None
        return ('orange_wool' if (x + y) % 2 else 'yellow_wool') if (x // 1 + y // 1) % 4 else 'orange_terracotta'
    k.paint(k.body(sock), 'south', darn)
    # the ball it came from, with the needles still in it
    bx, by, bz = 13, 7.0, 38

    def wool(x, y, z):
        a = (x - bx, y - by, z - bz)
        i = max(range(3), key=lambda n: abs(a[n]))
        s = a[(i + 1) % 3] + a[(i + 2) % 3] * (0.4 if a[i] > 0 else -0.6)
        return ('orange_wool', 'orange_wool', 'yellow_wool', 'orange_wool', 'orange_terracotta')[math.floor(s) % 5]
    k.lay(lambda p: ball((p[0] - bx, p[1] - by, p[2] - bz), 8.4), wool)
    for a, e, end in (((11, 9, 40), (4, 40, 34), 'red_concrete'), ((15, 9, 36), (27, 38, 43), 'yellow_concrete')):
        k.lay(lambda p: bar(p, a, e, 0.9), {'light_gray_concrete': 3, 'iron_block': 2})
        k.lay(lambda p: ball(tuple(p[i] - e[i] for i in range(3)), 2.0), end)
    den = k.body(lambda p: meet(ball((p[0] - bx, p[1] - by, p[2] - bz), 6.3), 0.6 - p[1]))
    k.cut(den)
    for x, _, z in Body(den.m & (np.indices(den.m.shape)[1] == 1)).cells():
        k.set(x, 0, z, PLANK)
    k.air(bx - 1, 1, bz + 3, bx + 1, 3, bz + 9).fill(bx - 1, 0, bz + 5, bx + 1, 0, bz + 9, PLANK)
    k.fill(bx - 2, 4, bz + 7, bx + 2, 4, bz + 7, 'orange_wool')
    for j, row in enumerate(('....oo', '....oy', '...ooy', 'ooooyy', 'oooyyy')):
        for i, ch in enumerate(row):
            if ch != '.':
                k.fill(bx - 3 + i, 5 - j, bz - 3, bx - 3 + i, 5 - j, bz - 2, 'orange_wool' if ch == 'o' else 'yellow_wool')
    k.set(bx + 1, 6, bz - 2, 'end_rod[facing=up]').set(bx + 2, 6, bz - 3, 'end_rod[facing=up]')
    k.chair(bx + 4, 1, bz, 'west').set(bx - 4, 1, bz + 1, 'loom[facing=east]').set(bx - 4, 1, bz, 'barrel[facing=up]').set(bx - 4, 2, bz, 'orange_wool')
    k.set(bx + 4, 1, bz + 2, 'barrel[facing=up]').set(bx + 4, 2, bz + 2, 'lantern').set(bx, 12, bz, HANGING)
    k.note(bx - 3, 1, bz + 3, 'Knitting', 'The left one is coming on. We only have the orange. We hope it will not look too closely.', 'Heel done. It has asked twice this week whether we have heard anything. We said we had written.', facing='east')
    # and its thread, over the floor and up to the darn
    k.rope((bx + 7, 1, bz - 3), (26, 1, 36), 0, 'orange_wool').rope((26, 1, 36), (31, 1, 32), 0, 'orange_wool').rope((31, 1, 32), (27, 25, 29.4), 1.2, 'orange_wool')
    # in the foot: beds in a row, one long table, a thimble for a stove
    for i, colour in enumerate(('gray', 'light_gray', 'white', 'gray')):
        x = 52 - i * 4
        k.bed(x, 1, zc - 4, 'north', colour).set(x + 1, 1, zc - 5, 'barrel[facing=up]').set(x + 1, 2, zc - 5, 'candle[candles=2,lit=true]' if i % 2 == 0 else 'candle[candles=1,lit=false]')
    k.fill(39, 1, zc + 2, 47, 1, zc + 3, 'spruce_slab[type=top]')
    for x in range(39, 48, 2):
        k.chair(x, 1, zc + 1, 'south').set(x, 2, zc + 2, 'candle[candles=1,lit=%s]' % ('true' if x % 4 == 3 else 'false'))
    k.set(46, 2, zc + 3, 'flower_pot').set(42, 2, zc + 3, 'cake[bites=3]')
    k.lay(lambda p: lathe((p[0] - 32, p[1], p[2] - zc - 3), [(0.6, 2.3), (4.4, 1.8), (5.2, 0.4)]), lambda x, y, z: 'polished_andesite' if (x + y * 2 + z) % 3 else 'light_gray_concrete')
    k.set(32, 1, zc + 1, 'smoker[facing=north,lit=true]').fill(32, 6, zc + 3, 32, 24, zc + 3, 'polished_blackstone_wall').set(32, 25, zc + 3, 'campfire[lit=true,signal_fire=false]')
    for x in (36, 45, 55, 27):
        k.set(x, 10, zc, HANGING)
    k.fill(15, 1, zc - 2, 15, 2, zc + 1, 'barrel[facing=east]').set(16, 1, zc - 4, 'composter').set(24, 1, zc - 5, 'barrel[facing=up]').set(25, 1, zc - 5, 'white_wool').set(25, 2, zc - 5, 'light_gray_wool')
    k.loot(27, 1, zc - 5, 'south', kind='barrel')
    # in the leg, a button to a floor
    k.desk(27, 14, zc - 3, 'north', 3, 'spruce').chair(28, 14, zc - 1, 'north')
    k.note(24, 14, zc - 4, 'Tent Log', 'We were told to find the other one. There is no other one. The first is very well looked after and keeps asking after it.',
           'Stripes run teal, white, grey. They have run that way the whole time. Do not count them twice.', 'We have put a mirror in front of the toe. It was awake all night. This morning it was quiet and it has been quiet since. Nobody is to move the mirror.', facing='south')
    k.set(30, 14, zc + 3, 'barrel[facing=west]').set(30, 15, zc + 3, 'lantern')
    k.bed(27, 22, zc - 3, 'north', 'white').bed(24, 22, zc - 3, 'north', 'light_gray').set(25, 22, zc - 5, 'barrel[facing=up]').set(25, 23, zc - 5, 'lantern').shelves(30, 22, zc - 1, 'west', 3, 3)
    for i, colour in enumerate(('cyan', 'white', 'light_gray', 'orange', 'red', 'yellow')):
        x, z = ((29, 17), (29, 19), (29, 21), (26, 25), (23, 25), (24, 15))[i]
        k.set(x, 30, z, 'spruce_fence').fill(x, 31, z, x, 32, z, colour + '_wool').set(x, 33, z, 'spruce_fence')
    k.table(24, 30, zc - 1, 2, 2, 'spruce', things=('candle[candles=3,lit=true]',))
    k.set(28, 38, zc + 2, 'smithing_table').set(28, 38, zc + 3, 'loom[facing=west]').set(27, 38, zc - 4, 'barrel[facing=up]').set(28, 38, zc - 3, 'barrel[facing=west]').set(28, 39, zc - 3, 'lantern').chair(26, 38, zc + 2, 'east')
    k.lay(lambda p: rod(p, (22, 38, zc - 4), (24, 42, zc - 5), 0.7), 'iron_block')
    for y in (20, 28, 36, 44):
        k.set(24, y, zc, HANGING)
    # the cuff, the thread and the needle
    k.air(29, 46, zc - 1, 34, 50, zc + 1)
    k.chair(23, 46, zc - 3, 'south').set(27, 46, zc - 4, 'barrel[facing=up]').set(27, 47, zc - 4, 'lantern').set(24, 46, zc + 5, 'lantern')
    nx, nz = 70, 32
    k.trail([(27, 46, zc), (31, 46.5, zc), (40, 43, 22), (55, 37, 27), (nx - 1, 32, nz)], 1.3, 'red_wool_slab', full='red_wool', clear=3)
    k.lay(lambda p: lathe((p[0] - nx, p[1], p[2] - nz), [(0, 0.8), (6, 1.3), (31, 1.5)]), {'light_gray_concrete': 3, 'iron_block': 2})
    k.lay(lambda p: meet(np.sqrt((p[2] - nz) ** 2 + np.maximum(np.abs(p[1] - 36) - 4.5, 0) ** 2) - 3.4, np.abs(p[0] - nx) - 1.2, -(np.sqrt((p[2] - nz) ** 2 + np.maximum(np.abs(p[1] - 36) - 4.0, 0) ** 2) - 1.7)),
          {'light_gray_concrete': 3, 'iron_block': 2})
    k.fill(nx - 1, 31, nz - 1, nx + 1, 31, nz + 1, 'iron_block').air(nx - 1, 32, nz - 1, nx + 1, 39, nz + 1)
    k.disc(nx + 4, 31, nz, 3.4, 'light_blue_concrete').disc(nx + 4, 32, nz, 3.4, 'light_blue_concrete', inner=2.4)
    k.air(nx - 1, 32, nz - 1, nx + 2, 34, nz + 1)
    k.loot(nx + 5, 32, nz, 'west').set(nx + 4, 32, nz + 2, 'lantern')
    k.note(nx + 4, 32, nz - 2, 'Needle', 'You came along the thread. So did the others, one at a time and not looking down.', 'From here it looks like one sock and a mirror. From the sock it looks like two. That is all we were able to do for it.', facing='south')
    k.rope((nx, 30, nz + 2), (nx - 3, 12, nz + 6), 2, CORD).rope((nx - 3, 12, nz + 6), (nx + 2, 1, nz + 9), 0, CORD)
    # the mirror
    mx = 81
    k.lay(lambda p: meet(bar(p, (mx, 9, zc), (mx + 1.4, 9, zc), 7.4), 0.6 - p[1]), 'waxed_exposed_copper')
    k.fill(mx, 0, zc - 1, mx + 1, 4, zc + 1, 'waxed_exposed_copper').fill(mx - 1, 0, zc - 2, mx + 2, 0, zc + 2, 'waxed_exposed_copper').fill(mx + 2, 1, zc - 1, mx + 3, 1, zc + 1, 'waxed_exposed_copper').fill(mx + 2, 2, zc, mx + 2, 5, zc, 'waxed_exposed_copper')
    other = art('.......ccc.|.......cbc.|.......ccc.|.......www.|.......ggg.|.......ccc.|......cwww.|cwwgcccggc.|cwwgccwwcc.|.wwgccwwc..', {'c': 'cyan_wool', 'w': 'white_wool', 'g': 'light_gray_wool', 'b': INK})
    k.lay(lambda p: bar(p, (mx, 9, zc), (mx + 0.4, 9, zc), 5.9), lambda x, y, z: other(z - zc + 0.5, y - 4) or ('light_blue_concrete' if (y + z) % 7 else 'white_concrete'))
    number(k, 34, 46, zc + 6, 'south', '17', drop=2)
    fluff(k, (40, 38, 2.4), (52, 44, 1.9), (6, 14, 2.6), (74, 8, 2.1), (60, 6, 1.7))
    return last(k)


# the hair clip


def tortoise(x, y, z):
    """Amber with dark clouds in it."""
    n = waves(x, y * 0.7, z, 1.7) + 0.6 * waves(z + 40, x, y, 0.95)
    return 'black_concrete' if n > 0.78 else 'brown_concrete' if n > 0.34 else 'brown_stained_glass' if n > 0.16 else 'honeycomb_block' if n < -1.0 else 'orange_stained_glass'


def clip_bridge(c):
    W, H, D = 70, 60, 58
    b = c.build('underbed_clip_bridge', (W, H, D), 'a hair clip somebody took out in the dark. It came down open across the crack between two boards and has stood there on its teeth since, as big as a church and lit '
                'like one. The road goes through the crack below and they hung combs in it for gates. The label on it says where to hold and somebody has')
    k = Deep(b)
    cx, cz, top = 34, 28, 5
    k.land({DUST: 5, PLANK: 1}, seed=0.9)
    # two loose boards with splintered ends and the crack between them
    for x in range(W):
        for z in range(D):
            side = x < cx
            q = z // 3 * 7 + (0 if side else 5)
            end = 2 + (q * q + 3 * q) % 7
            d = (x if side else W - 1 - x) - end
            edge = 1 + (x // 5 * 3 + (0 if side else 1)) % 3
            if abs(x - cx + 0.5) < 5 or d < -3 or z < edge or z > D - 1 - edge:
                continue
            h = top if d >= 0 else 3 if d == -1 else 2 if d == -2 else 1
            for y in range(h + 1):
                grain = (z + round(1.6 * math.sin(x * 0.11 + z * 0.3))) % 6
                k.set(x, y, z, 'dark_oak_planks' if grain == 0 or y in (0, 3) and h == top else PLANK if y != top else {PLANK: 8, 'stripped_spruce_wood[axis=x]': 1})
    for x, z in ((12, 8), (57, 8), (12, 47), (57, 47)):
        k.disc(x, top + 1, z, 2.4, 'light_gray_concrete').disc(x, top + 1, z, 1.2, 'iron_block')
    # steps out of the crack, cut into both boards
    for x, dx, z in ((28, -1, 11), (39, 1, 42)):
        for i in range(5):
            k.air(x + dx * i, 1 + i, z, x + dx * i, top + 1, z + 2).fill(x + dx * i, 1 + i, z, x + dx * i, 1 + i, z + 2, 'spruce_stairs[facing=%s]' % ('west' if dx < 0 else 'east'))

    # the clip. Half of its section, from the hinge out and down to the points it stands on
    bow = bent([(1.0, 36.5), (7.0, 35.6), (12.4, 31.5), (15.2, 25.0), (14.8, 17.5), (12.6, 11.0), (10.2, 5.2)], 5)

    def half(p, s, thick=1.25):
        w = (p[2] - cz) * s
        flat = (w, p[1], np.zeros((1, 1, 1)))
        d = string(flat, [(a, y, 0.0) for a, y in bow], thick, 0.95)
        x = np.abs(p[0] - cx + 0.5)
        ends = x - (23.6 - np.maximum(0, p[1] - 30) * 0.7)
        pitch, off = 6.6, 0 if s > 0 else 3.3
        t = np.abs((p[0] - cx + 0.5 + off + pitch * 20) % pitch - pitch / 2)
        teeth = np.where(p[1] < 22.5, t - (0.95 + np.maximum(0, p[1] - 5) * 0.095), np.where(p[1] < 24.4, t - 2.75, -1.0))
        return meet(d, ends, teeth, 4.4 - p[1])

    def wing(p, s):
        a, e = (1.6, 37.0), (16.0, 57.0)
        w = (p[2] - cz) * s
        d = [e[0] - a[0], e[1] - a[1]]
        n = math.hypot(*d)
        t = ((w - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / n
        off = np.abs(((w - a[0]) * d[1] - (p[1] - a[1]) * d[0]) / n)
        x = np.abs(p[0] - cx + 0.5)
        r = 5.0
        corner = np.hypot(np.maximum(0, x - (15.6 - t * 0.14 - r)), np.maximum(0, t - (n - r))) - r
        return meet(off - 1.15, -t, t - n, corner)

    def worn(x, y, z):
        """Where a thumb and a finger were."""
        t = math.hypot(z - cz, y - 37) - 13.5
        e = math.hypot((x - cx + 0.5) / 7.4, t / 6.6)
        if e < 1 and y > 40:
            return 'white_stained_glass' if math.floor(e * 6.3 + 0.35 * math.sin(math.atan2(t, x - cx) * 2)) % 2 else 'pink_terracotta'
        return tortoise(x, y, z)
    for s in (1, -1):
        k.lay(lambda p: half(p, s), tortoise)
        k.lay(lambda p: wing(p, s), tortoise)
        k.paint(k.body(lambda p: wing(p, s)), 'south' if s > 0 else 'north', lambda x, y, z: worn(x, y, z) if y > 40 else None)
    # the pin and the spring on it. The crown is open round the spring
    k.cut(lambda p: box((p[0] - cx + 0.5, p[1] - 37, p[2] - cz), 8.5, 4.2, 4.6))
    steel = {'light_gray_concrete': 3, 'iron_block': 2}
    k.lay(lambda p: bar(p, (6, 37, cz), (62, 37, cz), 1.1), steel)
    for x in (6, 62):
        k.lay(lambda p: ball((p[0] - x, p[1] - 37, p[2] - cz), 1.9), 'iron_block')
    coil = [(cx - 9 + i * 0.30, 37 + 4.4 * math.cos(i * TAU / 10), cz + 4.4 * math.sin(i * TAU / 10)) for i in range(59)]
    k.lay(lambda p: string(p, coil, 0.72), steel)
    k.rope((cx - 9, 41, cz), (cx - 14, 44, cz + 6), 0, 'light_gray_concrete').rope((cx + 8, 41, cz), (cx + 13, 44, cz - 6), 0, 'light_gray_concrete')

    # inside: a lolly stick over the crack, two galleries, a pin with rungs up into the spring
    k.fill(27, top, cz - 4, 40, top, cz + 3, {'birch_planks': 5, 'stripped_birch_wood[axis=x]': 1})
    for z in (cz - 4, cz + 3):
        k.fill(28, top + 1, z, 39, top + 1, z, 'birch_fence')
    for y, sides in ((14, (1, -1)), (23, (1, -1))):
        for s in sides:
            near, out = (8, 13) if y == 14 else (9, 14)
            for x in range(14, 54):
                for d in range(near, out):
                    z = cz + s * d - (s < 0)
                    if k.empty(x, y, z):
                        k.set(x, y, z, 'spruce_planks')
                k.soft(x, y + 1, cz + s * near - (s < 0), 'spruce_fence')
            for x in (14, 53):
                for d in range(near, 13):
                    k.soft(x, y + 1, cz + s * d - (s < 0), 'spruce_fence')
        k.fill(cx - 2, y, cz - near, cx + 1, y, cz + near - 1, 'spruce_planks')
        for x in (cx - 2, cx + 1):
            k.fill(x, y + 1, cz - near, x, y + 1, cz + near - 1, 'spruce_fence')
        k.air(cx - 1, y + 1, cz - near - 1, cx, y + 3, cz + near)
    # up to the first on the north side, from there over the bridge and up on the south side
    k.flight(17, 6, cz - 8, 'east', 9, 2, 'spruce_stairs').fill(26, 14, cz - 8, 28, 14, cz - 7, 'spruce_planks').fill(26, 15, cz - 6, 28, 15, cz - 6, 'air')
    k.fill(26, 15, cz - 7, 28, 15, cz - 7, 'spruce_fence').fill(29, 15, cz - 8, 29, 15, cz - 8, 'spruce_fence').fill(29, 14, cz - 8, 29, 14, cz - 8, 'spruce_planks').air(26, 15, cz - 9, 28, 17, cz - 8)
    k.flight(50, 15, cz + 6, 'west', 9, 2, 'spruce_stairs').fill(51, 14, cz + 5, 53, 14, cz + 7, 'spruce_planks').air(51, 15, cz + 5, 52, 17, cz + 8).fill(51, 15, cz + 4, 53, 15, cz + 4, 'air')
    k.fill(53, 15, cz + 5, 53, 15, cz + 7, 'spruce_fence')
    k.fill(38, 23, cz + 5, 41, 23, cz + 8, 'spruce_planks').fill(38, 24, cz + 5, 38, 24, cz + 8, 'spruce_fence').fill(38, 24, cz + 5, 41, 24, cz + 5, 'spruce_fence').air(39, 24, cz + 6, 41, 26, cz + 9)
    k.air(cx - 7, 35, cz - 2, cx + 6, 39, cz + 2).fill(cx - 7, 34, cz - 2, cx + 6, 34, cz + 2, 'spruce_slab[type=top]').set(cx, 34, cz - 1, 'air')
    k.fill(cx - 1, 6, cz - 1, cx - 1, 44, cz - 1, 'iron_block')
    k.chair(cx + 5, 35, cz, 'east').chair(cx - 6, 35, cz, 'west').set(cx + 5, 35, cz + 2, 'barrel[facing=up]').set(cx + 5, 36, cz + 2, 'lantern').set(cx - 6, 35, cz - 2, 'barrel[facing=up]').set(cx - 6, 36, cz - 2, 'lantern')
    # out of the spring and along the south wing to its edge
    lean = lambda y: 1.6 + (y - 37) * 0.72
    k.air(cx - 10, 43, cz - 2, cx + 3, 46, cz + 4).fill(cx - 10, 42, cz - 2, cx + 2, 42, cz + 4, 'spruce_planks').rungs(cx, cz - 1, 24, 42, 'east').air(cx, 43, cz - 1, cx, 44, cz - 1)
    k.fill(cx - 10, 43, cz - 2, cx + 2, 43, cz - 2, 'spruce_fence').fill(cx - 10, 43, cz - 1, cx - 10, 43, cz + 3, 'spruce_fence').fill(cx + 2, 43, cz - 2, cx + 2, 43, cz + 2, 'spruce_fence')
    for i in range(13):
        x, y, z = cx - 8 + i, 43 + i, cz + round(lean(43 + i)) - 3
        k.air(x, y + 1, z - 1, x, y + 3, z + 1).fill(x, y, z - 1, x, y, z + 1, 'spruce_stairs[facing=east]').fill(x, y - 1, z, x, y - 1, z + 2, 'spruce_planks')
    ez = cz + 11
    k.fill(cx + 5, 55, ez - 2, cx + 10, 55, ez + 2, 'spruce_planks').air(cx + 5, 56, ez - 2, cx + 10, 59, ez + 1).fill(cx + 5, 56, ez - 3, cx + 11, 56, ez - 3, 'air')
    k.fill(cx + 5, 56, ez - 2, cx + 10, 56, ez - 2, 'spruce_fence').fill(cx + 10, 56, ez - 2, cx + 10, 56, ez + 1, 'spruce_fence').set(cx + 5, 56, ez - 2, 'air')
    k.loot(cx + 9, 56, ez, 'west').set(cx + 10, 57, ez + 1, 'lantern').set(cx + 10, 57, ez - 2, 'lantern')
    k.note(cx + 8, 56, ez - 1, 'Hold Here', 'You are standing where the thumb goes. There is a place for the finger on the other one. Both of them are worn.', 'We have worked out how far apart the hand must be. We have not written that down.', facing='south')
    # the label
    lx, lz, ly = cx - 13, cz + 17, 34
    k.rope((lx + 3, 53, cz + 14), (lx, 49, lz), 0, CORD).fill(lx, ly + 1, lz, lx, 49, lz, CORD)
    for x in range(-11, 12):
        for y in range(15):
            if abs(x) + max(0, y - 9) * 0.9 < 12.4:
                k.set(lx + x, ly - 14 + y, lz, PAPER)
    k.show(words('HOLD', INK), lx, ly - 7, lz, 'south').show(words('HERE', INK), lx, ly - 13, lz, 'south').set(lx, ly, lz, CORD)
    # the combs in the crack
    for z, gone in ((cz - 9, 0), (cz + 8, 1)):
        for x in range(26, 42):
            k.fill(x, 8, z, x, 9, z, 'red_terracotta' if x in (26, 41) else 'red_concrete')
            if 28 <= x <= 39:
                k.fill(x, 5 if x % 2 else 8, z, x, 7, z, 'red_concrete')
        k.fill(25, 6, z, 25, 9, z, 'red_concrete').fill(42, 6, z, 42, 9, z, 'red_concrete')
    k.air(31, 5, cz + 8, 31, 7, cz + 8).fill(31, 1, cz + 10, 33, 1, cz + 10, 'red_concrete')
    for x in (27, 40):
        k.wheel(x, 8, cz, 1.6, 'x', 'spruce_planks', 'spruce_planks', hub='spruce_planks').set(x, 6, cz, 'spruce_fence').rope((x, 9, cz + 1), (x, 9, cz + 8), 0, 'black_wool').rope((x, 9, cz - 1), (x, 9, cz - 9), 0, 'black_wool')
    # the people at the gate: a table, beds in the west end, a stove in the east end
    k.table(20, 6, cz - 2, 3, 2, 'spruce', things=('candle[candles=3,lit=true]', 'flower_pot')).chair(20, 6, cz, 'north').chair(22, 6, cz, 'north').chair(21, 6, cz - 3, 'south')
    k.desk(23, 6, cz + 4, 'south', 3, 'spruce').chair(24, 6, cz + 2, 'south')
    k.note(21, 6, cz + 4, 'Gate Book', 'The gate is open. It was open when we got here and it opens the other way as well.', 'Somebody tied a label to the wire in a neat hand. It says Hold Here. It does not say what for.',
           'It does not close when we close it. It is not the sort of thing that is closed from in here.', facing='north')
    for z, colour in ((cz - 5, 'gray'), (cz, 'light_gray'), (cz + 4, 'gray')):
        k.bed(15, 6, z, 'west', colour).set(14, 6, z + 1, 'barrel[facing=up]').set(14, 7, z + 1, 'candle[candles=2,lit=true]')
    k.lay(lambda p: lathe((p[0] - 48, p[1] - 5, p[2] - cz - 3), [(0.6, 2.5), (4.6, 2.0), (5.4, 0.4)]), lambda x, y, z: 'polished_andesite' if (x + y * 2 + z) % 3 else 'light_gray_concrete')
    k.set(46, 6, cz + 3, 'smoker[facing=west,lit=true]').fill(48, 11, cz + 3, 48, 40, cz + 3, 'polished_blackstone_wall').set(48, 41, cz + 3, 'campfire[lit=true,signal_fire=false]')
    k.fill(51, 6, cz - 4, 53, 6, cz - 3, 'barrel[facing=up]').set(52, 7, cz - 3, 'barrel[facing=west]').set(51, 7, cz - 3, 'lantern').set(53, 6, cz + 2, 'composter').set(52, 6, cz + 4, 'crafting_table').set(53, 6, cz + 4, 'barrel[facing=west]')
    k.loot(52, 15, cz - 11, 'west', kind='barrel').set(16, 15, cz + 10, 'barrel[facing=up]').set(16, 16, cz + 10, 'lantern').set(16, 24, cz - 11, 'barrel[facing=up]').set(16, 25, cz - 11, 'lantern').bed(20, 24, cz - 11, 'west', 'white')
    for x, y, z in ((22, 12, cz), (46, 21, cz), (22, 27, cz + 3), (46, 27, cz - 3), (34, 20, cz + 3), (28, 18, cz - 3), (40, 13, cz - 3)):
        k.set(x, y, z, HANGING)
    # what a worm has eaten: a way from the crack through the west board to a room of its own
    for a, e in (((28, 2.2, 20), (22, 2.2, 18)), ((22, 2.2, 18), (18, 2.2, 22)), ((18, 2.2, 22), (13, 2.2, 21))):
        k.lay(lambda p: meet(rod(p, a, e, 1.4), 0.6 - p[1], p[1] - 3.4), 'air')
    k.room((8, 1, 18, 13, 3, 24), wall={PLANK: 3, 'packed_mud': 1})
    k.loot(9, 1, 22, 'east').set(9, 1, 20, 'light[level=9]').set(12, 1, 18, 'brown_mushroom').set(8, 1, 18, 'packed_mud').fill(8, 1, 24, 9, 1, 24, 'sandstone')
    k.note(10, 1, 24, 'Toll', 'A penny to go through and a penny to come back. In the first week nobody came so we paid it ourselves.', 'In the second week there were more pennies in the box than we had paid.', facing='north')
    # hair
    for marks, r in (([(50, 6, 40), (58, 26, 48), (64, 30, 40), (62, 14, 32), (66, 2, 27)], 0.8), ([(18, 12, 14), (10, 34, 6), (3, 38, 14), (5, 18, 22), (2, 2, 30)], 0.8), ([(44, 34, 20), (52, 48, 8), (62, 40, 5), (64, 16, 10), (60, 2, 3)], 0.75)):
        k.lay(lambda p: string(p, bent(marks, 7), r), 'black_wool', soft=True)
    fluff(k, (34, 6, 1.8), (31, 50, 1.6), (4, 44, 2.0), (66, 36, 1.7))
    b = last(k)
    pockets(k, lambda x, y, z: k.says(x, y - 1, z) or DUST)
    return b


# where it looks in


LEG = [(0, 6.2), (3, 6.4), (5, 5.2), (7, 6.6), (13, 7.4), (22, 6.4), (29, 5.0), (31, 6.4), (34, 6.4), (36, 5.4), (44, 7.0)]
SKIN = {'pink_terracotta': 5, 'terracotta': 1}


def torch_floor(c):
    W, H, D = 104, 62, 106
    b = c.build('underbed_torch_floor', (W, H, D), 'where the face looks in. The edge of the bed, the cloth that hangs from it and the hand that has lifted the cloth, with the light of the torch lying across the boards. '
                'Marbles, a die and a coin are what there is to stand behind. A picture book somebody dropped is the tent at the other end and its title is the only rule anybody was given')
    k = Deep(b)
    cx, wall = 52, 12
    # the boards, six wide, each as long as it likes, and lighter where the light of the torch lies on them
    for x in range(W):
        n = x // 6
        z0, z1 = 2 + (n * n * 3 + n) % 5, D - 3 - (n * 5 + n * n) % 7
        if x < 2 or x > W - 3:
            continue
        for z in range(z0, z1):
            far = math.hypot(x - cx, z - 4)
            a = abs(math.atan2(x - cx, z - 4))
            lit = a < 0.36 + 0.012 * math.sin(z * 0.8) and 8 < z and far < 70
            rim = lit and a > 0.36 - 1.1 / max(8, far)
            nail = x % 6 in (1, 4) and (z + n * 7) % 17 == 0
            k.set(x, 0, z, 'polished_basalt[axis=y]' if nail else GLOW if rim and z % 3 else 'stripped_dark_oak_log[axis=z]' if x % 6 == 0 and not lit else 'stripped_oak_log[axis=z]' if x % 6 == 0
                  else {'birch_planks': 4, 'bamboo_planks': 3} if lit and far < 46 else {'birch_planks': 4, 'oak_planks': 3} if lit else {PLANK: 9, 'dark_oak_planks': 1, 'spruce_planks': 1})
    # the edge of the bed
    red, teal = {'stripped_mangrove_log[axis=y]': 4, 'mangrove_planks': 1}, {'warped_planks': 5, 'stripped_warped_hyphae[axis=x]': 1}
    for lx in (13, 91):
        k.lay(lambda p: lathe((p[0] - lx, p[1], p[2] - 14), LEG), red)
        for y in (5, 30, 35):
            k.lay(lambda p: ring((p[0] - lx, p[1] - y, p[2] - 14), 5.0, 1.1), 'gold_block' if y == 5 else 'mangrove_planks')
    k.lay(lambda p: box((p[0] - cx + 0.5, p[1] - 47.5, p[2] - 14), 49.0, 3.9, 4.6, 1.2), teal)
    k.lay(lambda p: box((p[0] - cx + 0.5, p[1] - 56, p[2] - 12), 50.5, 5.0, 9.0, 4.2) + 0.5 * np.cos((p[0] - cx) * 0.52) * (np.abs(p[1] - 56) < 6), QUILT)
    for i in range(9):
        k.ball(8 + i * 11, 60.6, 12, 1.5, 'light_gray_wool')
    # the ledge the slats lay on, and what is left of the slats
    k.fill(18, 43, 18, 86, 43, 21, 'stripped_warped_hyphae[axis=x]')
    for x, n in ((21, 9), (33, 14), (46, 8), (59, 17), (71, 11), (81, 8)):
        for i in range(6):
            k.fill(x + i, 44, 18, x + i, 45, 18 + n + (i * 5 + x) % 4, {'bamboo_planks': 5, 'stripped_bamboo_block[axis=z]': 1})
    # the cloth, in folds, and how high it is lifted
    def hem(x):
        return 1 + 20.5 * math.exp(-abs((x - cx) / 17.5) ** 3.2)

    def fold(x, y):
        pull = math.exp(-((x - cx) / 22.0) ** 2) * max(0, 1 - abs(y - 24) / 26)
        return wall + 1.7 * math.sin(x * 0.72 + 0.5 * math.sin(y * 0.09)) * (1 - 0.75 * pull) + 0.6 * math.sin(x * 0.23 + y * 0.05) + 1.4 * pull
    for x in range(20, 85):
        low = hem(x)
        for y in range(math.floor(low), 44):
            z = fold(x, y)
            up = y - low
            check = (math.floor((x + 0.6 * math.sin(y * 0.2)) / 4) + math.floor((y + 40) / 4)) % 2
            both = math.floor(x / 4) % 2 + math.floor((y + 40) / 4) % 2
            what = 'white_wool' if up < 2 else 'red_wool' if up < 3 else 'white_wool' if both == 0 else 'pink_wool' if both == 1 else 'red_wool'
            k.set(x, y, math.floor(z), what).set(x, y, math.floor(z) - 1, what)
            nxt = fold(x + 1, y)
            for q in range(min(math.floor(z), math.floor(nxt)), max(math.floor(z), math.floor(nxt))):
                k.set(x, y, q, what)
        if low < 2:
            k.set(x, 0, math.floor(fold(x, 1)), PLANK)
    # the light behind it, which is all there is to see of the room
    k.lay(lambda p: meet(np.abs(ball((p[0] - cx + 0.5, p[1] - 1, p[2] - 10), 32, 29, 8.5)) - 0.75, p[2] - 9.4, 0.4 - p[1]), lambda x, y, z: GLOW if (x * 3 + y * 5) % 4 else 'yellow_concrete', soft=True)
    k.fill(24, 0, 4, 80, 0, 9, GLOW)
    # the hand. Four fingers under the hem and up the inside of the cloth, nails to the room
    for i, (x, tip, lean, r) in enumerate(((42.5, 33, -1.8, 2.7), (49.2, 36, -0.4, 2.9), (56.0, 35, 0.7, 2.8), (62.4, 30.5, 2.2, 2.4))):
        base = hem(x)
        marks = bent([(x - lean * 0.4, base - 4.5, 7.5), (x - lean * 0.2, base - 2.6, 12.5), (x, base + 2.5, 17.2), (x + lean * 0.5, (base + tip) / 2 + 1, 18.2), (x + lean, tip, 17.4)], 5)

        def skin(px, py, pz):
            t = py - base
            return 'terracotta' if abs(t - 4) < 0.6 or abs(t - 8.6) < 0.6 or abs(px - x) > r - 0.3 else SKIN
        k.lay(lambda p: string(p, marks, r, r * 0.86), skin)
        nail = k.body(lambda p: string(p, marks, r, r * 0.86))
        nx = x + lean

        def paint(px, py, pz):
            e = math.hypot((px - nx + 0.0) / (r * 0.72), (py - tip + 1.6) / 2.7)
            return ('white_concrete' if py > tip + 0.2 else 'white_terracotta' if py > tip - 3 else 'smooth_sandstone') if e < 1 and py < tip + 1.4 else None
        k.paint(nail, 'south', paint)
    # up through the west leg to the ledge, along it, and down the cloth to the back of a finger
    k.cut(lambda p: meet(np.hypot(p[0] - 13, p[2] - 14) - 3.5, 0.6 - p[1], p[1] - 46.4))
    k.fill(13, 0, 14, 13, 43, 14, 'stripped_mangrove_log[axis=y]')
    turn = [(13 + 2.3 * math.cos((i + 4) * TAU / 12), 1 + i * 0.5, 14 + 2.3 * math.sin((i + 4) * TAU / 12)) for i in range(1, 87)]
    for x, y, z in turn:
        for a in np.linspace(-0.27, 0.27, 5):
            for q in (1.3, 2.2, 3.1):
                an = math.atan2(z - 14, x - 13) + a
                h = round((y - 1) * 2)
                k.set(13 + q * math.cos(an), (h + 1) // 2 if h % 2 else h // 2, 14 + q * math.sin(an), 'mangrove_slab[type=%s]' % ('bottom' if h % 2 else 'top'))
    k.cut(lambda p: meet(np.abs(p[0] - 13) - 1.2, np.abs(p[1] - 2.0) - 1.6, 14 - p[2]))
    for y in (12, 20, 27, 34):
        k.pierce(13, y, 14, 'south', 1, 2, 'orange_stained_glass_pane').pierce(13, y - 3, 14, 'east', 1, 2, 'orange_stained_glass_pane')
    k.air(11, 44, 11, 15, 47, 20).fill(10, 43, 15, 13, 43, 17, 'mangrove_planks').fill(10, 43, 14, 11, 43, 14, 'mangrove_planks').fill(11, 43, 17, 20, 43, 21, 'stripped_warped_hyphae[axis=x]').air(14, 44, 18, 86, 46, 21)
    for x, n in ((21, 9), (33, 14), (46, 8), (59, 17), (71, 11), (81, 8)):
        for i in range(6):
            k.fill(x + i, 44, 22, x + i, 45, 18 + n + (i * 5 + x) % 4, {'bamboo_planks': 5, 'stripped_bamboo_block[axis=z]': 1}).fill(x + i, 43, 22, x + i, 43, 23, 'stripped_warped_hyphae[axis=x]')
    for x in range(11, 87):
        if not k.block(x, 44, 22):
            k.set(x, 44, 21, 'warped_fence')
    # the slat you can walk out on
    for i in range(6):
        k.air(59 + i, 44, 22, 59 + i, 48, 38)
        for z in range(22, 36 + (i * 5) % 4):
            k.set(59 + i, 43, z, {'bamboo_planks': 5, 'stripped_bamboo_block[axis=z]': 1})
    k.fill(59, 44, 22, 59, 44, 33, 'bamboo_fence').fill(64, 44, 22, 64, 44, 31, 'bamboo_fence')
    k.air(60, 44, 21, 63, 46, 21)
    tx, ty, tz = 49, 0, 0
    ty = max(y for y in range(30, 43) if not k.empty(tx, y, 18))
    k.air(tx, 43, 18, tx, 46, 18)
    for y in range(ty + 1, 44):
        k.set(tx, y, 17, 'white_wool').set(tx, y, 18, 'ladder[facing=south]')
    k.fill(tx - 2, ty, 18, tx + 3, ty, 21, SKIN).air(tx - 2, ty + 1, 19, tx + 3, ty + 4, 21).air(tx - 2, ty + 1, 18, tx - 1, ty + 3, 18).air(tx + 1, ty + 1, 18, tx + 3, ty + 3, 18)
    k.loot(tx + 2, ty + 1, 19, 'west')
    k.note(tx - 2, ty + 1, 19, 'On the Hand', 'We have been up here twice. It is warm and there is a pulse in it, one beat to about nine of ours.', 'It does not mind. We do not think it can feel us. We think that is the kindest way to put it.', facing='east')
    k.set(tx + 3, ty + 1, 21, 'lantern')
    # what there is to stand behind
    marble(k, 26, 1, 34, 5.2, 'light_blue_stained_glass')
    marble(k, 80, 1, 32, 4.8, 'orange_stained_glass', other='red_concrete')
    marble(k, 36, 1, 67, 3.6, 'lime_stained_glass', other='blue_concrete')
    die(k, 76, 50)
    P = Pose((25, 1, 56), yaw=24, pitch=0, roll=0)
    k.lay(lambda p: bar(tuple(q - w for q, w in zip(P(p), (0, 6.4, 0))), (0, 0, -1.2), (0, 0, 1.2), 7.0), lambda x, y, z: coin(*P((x, y, z))))
    k.disc(30, 1, 60, 3.4, 'gold_block').disc(30.4, 2, 60.3, 3.4, 'waxed_copper_block')
    for x0, x1, r in ((64, 65.2, 4.6), (65.2, 72, 3.0), (72, 73.2, 4.6)):
        k.lay(lambda p: bar(p, (x0, 5, 70), (x1, 5, 70), r), 'birch_planks' if r > 4 else lambda x, y, z: 'red_wool' if x % 2 else 'red_concrete')
    k.rope((69, 1, 66), (60, 1, 60), 0, CORD).rope((60, 1, 60), (57, 1, 52), 0, CORD)
    a, e = (9, 3.2, 38), (14, 3.2, 100)
    k.lay(lambda p: bar(p, a, e, 3.1), lambda x, y, z: pencil((x, y, z), a, e))
    a2, e2 = (95, 2.9, 40), (90, 2.9, 88)
    k.lay(lambda p: bar(p, a2, e2, 2.9), lambda x, y, z: 'black_concrete' if any(abs(z - q) < 1 for q in (47, 84)) else 'light_blue_concrete' if 47 < z < 84 else 'blue_concrete')
    # the book, face down, spine up
    bx, z0, z1, ridge = cx, 72, 101, 27
    slope = math.atan2(ridge - 1, 22)
    co, si = math.cos(slope), math.sin(slope)

    def leaf(p, s, over, thick):
        """A layer of the book on one side, over blocks in from its cover."""
        u, v = (p[0] - bx) * s, ridge - p[1]
        off = u * si - v * co
        run = u * co + v * si
        return meet(np.abs(off + over + thick / 2) - thick / 2, -run - 1.5, 0.0 * p[2])
    def ends(p, more):
        return meet(z0 + more - p[2], p[2] - z1 + more, 0.4 - p[1])
    cover = {}
    for s in (1, -1):
        cover[s] = k.lay(lambda p: meet(leaf(p, s, 0, 1.5), ends(p, 0)), 'red_concrete')
        k.lay(lambda p: meet(leaf(p, s, 1.5, 3.4), ends(p, 1.6), 2.2 - (p[0] - bx) * s), lambda x, y, z: 'white_concrete' if (x * s + y) % 2 else 'smooth_quartz')
    k.lay(lambda p: meet(np.hypot(p[0] - bx, p[1] - ridge + 1.5) - 3.0, ridge - 2.5 - p[1], ends(p, 0)), 'red_terracotta')
    title = [(words(text, 'yellow_concrete'), low) for text, low in (('HIDE', 18), ('AND', 11), ('SEEK', 4))]
    mid = (z0 + z1) / 2
    for s in (1, -1):
        def show(x, y, z):
            e = min(z - z0, z1 - z, y - 1, ridge - 1 - y)
            return 'yellow_concrete' if e == 1 else next((what for look, low in title for what in (look((mid - z) * s, y - low + 0.5),) if what), None)
        k.paint(cover[s], 'east' if s > 0 else 'west', show)
    # what is on its two pages
    page = k.body(lambda p: join(*(meet(leaf(p, s, 1.5, 3.4), ends(p, 1.6)) for s in (1, -1))))
    pic = sketch(24, 15, ('blue_concrete', (2, 4), (2, 12)), ('blue_concrete', (2, 7), (21, 7)), ('blue_concrete', (21, 5), (21, 12)), ('red_concrete', (4, 6), (20, 6)), ('orange_concrete', (5, 4), (6, 4)), ('orange_concrete', (5, 5), (6, 5)),
                 (INK, (8, 11), (9, 11)), (INK, (13, 11), (14, 11)), ('yellow_concrete', (17, 12), (23, 9)), ('yellow_concrete', (17, 12), (23, 14)))
    inside = np.zeros(k.size, bool)
    for (x, y, z), role in list(k.b.grid.items()):
        if page.has(x, y, z) and 4 < y < 20:
            s = 1 if x > bx else -1
            if k.empty(x - s, y, z) or k.empty(x, y - 1, z):
                if s > 0:
                    what = pic((z - mid) * 1.0, y - 5)
                else:
                    what = 'gray_concrete' if y % 3 == 0 and z0 + 4 < z < z1 - 4 - (y * 7 % 9 if y % 6 == 0 else 0) and (z * 5 + y * 3) % 11 else None
                if what:
                    k.set(x, y, z, what)
    # the ribbon that keeps the page
    for z in range(56, z0 + 12):
        k.set(bx + 4 + round(1.6 * math.sin(z * 0.4)), 1, z, 'blue_carpet').set(bx + 5 + round(1.6 * math.sin(z * 0.4)), 1, z, 'blue_carpet')
    # the ones who wait in it
    for i, (z, colour) in enumerate(((78, 'gray'), (81, 'light_gray'), (84, 'gray'))):
        k.bed(bx - 12, 1, z, 'west', colour).set(bx - 13, 1, z + 1, 'barrel[facing=up]').set(bx - 13, 2, z + 1, 'candle[candles=2,lit=true]')
    k.table(bx + 9, 1, 78, 2, 4, 'spruce', things=('candle[candles=3,lit=true]', 'flower_pot')).chair(bx + 8, 1, 79, 'east').chair(bx + 8, 1, 81, 'east').chair(bx + 11, 1, 80, 'west')
    k.fill(bx + 10, 1, 86, bx + 13, 1, 88, 'barrel[facing=up]').fill(bx + 12, 2, 86, bx + 13, 2, 87, 'barrel[facing=west]').set(bx + 11, 2, 87, 'lantern').set(bx - 12, 1, 88, 'crafting_table').set(bx - 12, 1, 89, 'smithing_table').set(bx - 12, 2, 89, 'lantern')
    k.set(bx - 12, 1, 92, 'smoker[facing=east,lit=true]').fill(bx - 12, 2, 92, bx - 12, 14, 92, 'polished_blackstone_wall')
    for z in (76, 84, 92, 98):
        k.set(bx - 6, 12, z, HANGING).set(bx + 6, 12, z, HANGING)
    k.loot(bx - 12, 1, 94, 'east').loot(bx + 12, 1, 90, 'west', kind='barrel')
    k.note(bx - 7, 1, 76, 'Floor Log', 'There is a slot of light along the foot of the wall and some of us thought it was the door. Doors do not blink.', 'It does not blink and it does not hurry. Stay out of the light. If you cannot, stand behind something.',
           'It counts first. You can hear it if you put your ear to the boards. It has never yet got to a hundred.', facing='north')
    k.note(bx + 7, 1, 76, 'The Rules', 'The tent is a book. We have read all of it. It is eight pages and most of that is pictures.', 'One hides. One seeks. It does not say what happens to the one who is found.', 'On the last page they are both having their tea. There is one cup.', facing='north')
    # and the ones who keep an eye on it from the other leg
    k.cut(lambda p: meet(np.hypot(p[0] - 91, p[2] - 14) - 4.2, 0.6 - p[1], p[1] - 9.4))
    k.cut(lambda p: meet(np.abs(p[0] - 91) - 1.2, np.abs(p[1] - 2.0) - 1.6, 14 - p[2]))
    k.set(88, 1, 14, 'barrel[facing=up]').set(88, 2, 14, 'lantern').bed(92, 1, 11, 'east', 'gray').set(94, 1, 14, 'barrel[facing=west]')
    k.pierce(91, 5, 14, 'west', 1, 1).pierce(91, 5, 14, 'south', 1, 1, 'orange_stained_glass_pane')
    k.loot(89, 1, 12, 'south', kind='barrel')
    fluff(k, (8, 26, 2.4), (99, 24, 2.2), (20, 82, 2.6), (84, 97, 2.4), (86, 66, 1.8), (22, 96, 1.8))
    k.lair((cx, 1, 22), (cx, 1, 95))
    return last(k)


def die(k, x, z, a=4.6):
    """A die nine blocks high with a room behind its one."""
    k.lay(lambda p: box((p[0] - x, p[1] - a - 0.4, p[2] - z), a, a, a, 1.3), 'white_concrete')
    top = round(2 * a) + 1
    for u, w in ((-2, -2), (2, 2), (0, 0), (-2, 2), (2, -2)):
        k.fill(x + u, top - 1, z + w, x + u, top, z + w, INK)
    for u, v in ((-2, 2), (-2, 5), (-2, 8), (2, 2), (2, 5), (2, 8)):
        k.set(x + u, v, z + 5, INK).set(x + u, v, z + 4, INK)
    for u, v in ((-2, 3), (2, 7), (0, 5)):
        k.set(x + 5, v, z + u, INK).set(x + 4, v, z + u, INK)
    k.air(x - 3, 1, z - 3, x + 3, 7, z + 3).air(x - 5, 1, z - 1, x - 4, 3, z + 1)
    k.set(x + 2, 1, z + 2, 'barrel[facing=up]').set(x + 2, 2, z + 2, 'lantern').set(x + 2, 1, z - 2, 'spruce_stairs[facing=east]')
    return k


def coin(u, v, w):
    """An old penny: a rim, a head that has been rubbed smooth and a date nobody can read."""
    r = math.hypot(u, v - 6.4)
    if r > 5.7:
        return 'waxed_copper_block'
    head = math.hypot((u + 0.6) / 2.4, (v - 7.6) / 2.8) < 1 or 3.0 < 9.4 - v and abs(u + 0.6) < 3.4 - (v - 3) * 0.5 and v > 2.6
    return 'waxed_cut_copper' if head else 'waxed_copper_block' if (round(u) + round(v)) % 5 else 'gold_block'


# the bed itself


PATCH = ('light_blue', 'white', 'pink', 'white', 'yellow', 'light_blue', 'white', 'pink', 'light_blue', 'white')


def patchwork(u, v, size=11):
    """A quilt out of squares, seen from above: across, along."""
    a, b = math.floor(u / size), math.floor(v / size)
    i, j = math.floor(u - a * size), math.floor(v - b * size)
    if i == 0 or j == 0:
        return 'light_gray_wool' if (i + j) % 2 else 'white_wool'
    n = (a * 7 + b * 5 + a * b * 3) % 10
    one, two = PATCH[n] + '_wool', PATCH[(n + 3 + a % 3) % 10] + '_wool'
    if one == two:
        two = 'red_wool' if one == 'white_wool' else 'white_wool'
    kind = (a * 3 + b * 7) % 5
    m, mid = size - 1, size // 2
    hit = kind == 0 and i % 4 == 2 and j % 4 == 2 or kind == 1 and i in (3, 4, 7, 8) or kind == 2 and abs(i - mid) + abs(j - mid) < 3 or kind == 3 and (i in (1, m) or j in (1, m))
    return two if hit else one


def the_gap(c):
    W, H, D = 104, 64, 78
    b = c.build('underbed_the_gap', (W, H, D), 'the subject: the space under the bed in the Nursery, pegged out and strung in squares. In the middle of it stands a smaller bed, and under that a smaller one. They looked under '
                'it for eleven weeks. Then one of them looked on it and somebody is lying there with their knees up, except that there is only the blanket')
    k = Deep(b)
    cz, base = 34, 2
    red, teal = {'stripped_mangrove_log[axis=y]': 4, 'mangrove_planks': 1}, {'warped_planks': 5, 'stripped_warped_hyphae[axis=x]': 1}
    # the dust, two deep and dead level, and running out round the edges
    for x in range(W):
        for z in range(D):
            e = min(x - 2, W - 3 - x, z - 1, D - 2 - z) + 2.4 * math.sin(x * 0.27 + 1) * math.cos(z * 0.31) + 1.2 * math.sin((x - z) * 0.5)
            for y in range(3):
                if e > y * 2.2:
                    k.set(x, y, z, {DUST: 9, 'light_gray_wool': 1} if y else {DUST: 3, PLANK: 1})

    def sag(x, z):
        return 5.6 * math.exp(-((x - 50) / 24) ** 2 - ((z - cz) / 14) ** 2)
    # posts, boards and rails
    for x, z, tall in ((9, 10, 52), (9, 58, 52), (93, 10, 38), (93, 58, 38)):
        rows = [(0, 3.6), (4, 3.8), (6, 2.9), (9, 4.0), (16, 4.3), (22, 4.0), (tall - 8, 4.0), (tall - 6, 3.0), (tall - 3, 3.6), (tall - 1, 2.2)]
        k.lay(lambda p: lathe((p[0] - x, p[1], p[2] - z), rows), red)
        k.lay(lambda p: ball((p[0] - x, p[1] - tall - 2.6, p[2] - z), 4.0), {'gold_block': 5, 'waxed_copper_block': 1})
        for y in (5, tall - 7):
            k.lay(lambda p: ring((p[0] - x, p[1] - y, p[2] - z), 3.6, 0.9), 'gold_block')
    for z in (9.5, 58.5):
        k.lay(lambda p: box((p[0] - 51, p[1] - 24.5, p[2] - z), 41, 3.6, 1.9, 0.8), teal)
    for x, top, low in ((9, 46, 14), (93, 33, 14)):
        def board(p):
            arch = top + 6 * np.cos(np.clip((p[2] - cz) / 24, -1, 1) * math.pi / 2)
            return meet(np.abs(p[0] - x) - 1.4, np.abs(p[2] - cz) - 22.5, low - p[1], p[1] - arch)
        k.lay(board, lambda px, y, z: 'mangrove_planks' if y > top + 6 * math.cos(max(-1, min(1, (z - cz) / 24)) * math.pi / 2) - 2.2 or y < low + 2 else 'warped_planks' if (z - cz) % 8 else 'dark_prismarine')
    k.cut(lambda p: meet(np.hypot(p[1] - 41, p[2] - cz) - 7.4, 6.4 - np.hypot(p[1] - 43, p[2] - cz + 3.4), np.abs(p[0] - 9) - 3))
    for y, z in ((44, cz - 14), (40, cz + 15), (47, cz + 11)):
        k.cut(lambda p: meet(np.abs(p[1] - y) + np.abs(p[2] - z) - 1.6, np.abs(p[0] - 9) - 3))
    # slats that have given in the middle, and the mattress with them
    for x in range(12, 91):
        for z in range(11, 58):
            d = sag(x, z)
            if (x - 12) % 8 < 5:
                y = round(22 - d)
                k.set(x, y, z, {'bamboo_planks': 6, 'stripped_bamboo_block[axis=z]': 1}).set(x, y - 1, z, 'bamboo_planks')
            low = round(23.4 - d + (0 if (x - 12) % 8 < 5 else -0.9))
            for y in range(low, 35):
                e = min(x - 11, 91 - x, z - 11, 57 - z)
                if e > 0 or 25 < y < 33:
                    k.set(x, y, z, QUILT if y in (low, low + 1, 33) or e < 2 or 27 < y < 31 else 'white_wool')
            if 12 < x < 90 and 12 < z < 56:
                k.set(x, 34, z, 'white_wool')
    for i in range(5):
        k.ball(20 + i * 15, 22 - sag(20 + i * 15, cz) - 0.4, cz + (-9 if i % 2 else 9), 1.3, 'light_gray_wool')
    # the pillow, with the dent a head makes
    pil = lambda p: meet((np.abs((p[0] - 17.4) / 6.6) ** 3 + np.abs((p[1] - 37.5) / 4.8) ** 2.4 + np.abs((p[2] - cz) / 18) ** 4 - 1) * 4.5, 5.2 - np.sqrt((p[0] - 18.6) ** 2 + ((p[1] - 44.6) * 1.0) ** 2 + ((p[2] - cz) * 0.8) ** 2))
    k.lay(pil, lambda x, y, z: 'light_blue_wool' if z % 6 == 0 else 'white_wool')

    # the blanket. Somebody lies under it on their side
    def sleeper(p, more=0.0):
        q = (p[0], (p[1] - 34), p[2])
        parts = [ball((q[0] - 38, q[1], q[2] - cz + 1), 10.5, 17.0, 11.5), ball((q[0] - 54, q[1], q[2] - cz + 2), 11, 14.6, 11.0), rod(q, (56, 1, cz - 3), (70, 1, cz + 9), 9.4, 9.0), rod(q, (70, 0, cz + 9), (81, 0, cz - 4), 7.8, 7.2)]
        d = parts[0]
        for one in parts[1:]:
            d = melt(d, one, 4.0)
        return meet(d + more, 34.4 - p[1], 28.5 - p[0])

    def cloth(p):
        wave = 1.1 * np.sin(p[0] * 0.33 + p[2] * 0.21) + 0.8 * np.sin(p[2] * 0.47 - p[0] * 0.13)
        flat = meet(p[1] - 35.8 - np.maximum(0, wave) * 0.9, 34.4 - p[1], 28.5 - p[0], p[0] - 90.5, 9.5 - p[2], p[2] - 60.5)
        return melt(flat, sleeper(p), 2.0)

    def quilted(x, y, z):
        if x < 31 and y < 40 or x < 30:
            return 'white_wool' if x < 30 else 'light_blue_wool'
        return patchwork(x - 31, z)
    over = k.lay(cloth, quilted)
    hem0, hem1 = (86, 4.0), (30, 36.5)

    def hem(x):
        t = (hem0[0] - x) / (hem0[0] - hem1[0])
        return max(3, hem0[1] + (hem1[1] - hem0[1]) * min(1, t))
    for x in range(29, 91):
        for far in (False, True):
            low = 26 + 2 * math.sin(x * 0.4) if far else hem(x) - 1
            for y in range(math.floor(low), 36):
                f = 0.9 + 0.9 * math.sin(x * 0.62 + (0.4 if far else 0) + y * 0.05) + max(0, (30 - y)) * 0.05
                z = 9 - f if far else 60 + f
                side = 36 - y
                what = patchwork(x - 31, 60 + side if not far else 9 - side)
                k.set(x, y, z, what).set(x, y, z + (1 if far else -1), what)
                if y > 27:
                    k.fill(x, y, min(z, 10) if far else 57, x, y, 11 if far else max(z, 57), what)
    # its hem has slid down to the floor and makes the way up
    k.trail([(94, 3, 70), (88, 3.5, 67), (hem0[0], 4.5, 65.4), (58, 20.8, 64.6), (hem1[0], 37, 63.4), (27, 36.2, 60.5), (26, 35, 56)], 2.7, 'light_blue_wool_slab', full='light_blue_wool', under='light_blue_wool', deep=1, clear=3)
    k.fill(24, 34, 55, 29, 34, 61, 'white_wool')
    # inside: the room somebody's shape makes
    den = k.body(lambda p: meet(sleeper(p, 2.0), 34.6 - p[1]))
    k.cut(den)
    k.write(k.body(lambda p: meet(sleeper(p, 1.0), 34.6 - p[1])).m & ~den.m, lambda x, y, z: 'white_wool' if (x // 2 + y) % 5 else 'light_gray_wool')
    k.cut(lambda p: meet(np.hypot((p[2] - cz + 1) / 4.2, (p[1] - 34) / 5.4) - 1, np.abs(p[0] - 29) - 4, 34.6 - p[1]))
    for x, y, z in den.cells():
        if y == 35 and not k.empty(x, 34, z):
            k.set(x, 34, z, 'white_wool' if (x + z) % 9 else 'light_gray_wool')
    # a torch that is on and a book that is open
    k.lay(lambda p: bar(p, (36, 36.4, 40), (44, 36.4, 41), 1.4), 'gray_concrete')
    k.lay(lambda p: bar(p, (44, 36.4, 41), (47, 36.4, 41.4), 2.1), lambda x, y, z: 'light_gray_concrete' if x < 46 else 'sea_lantern')
    for x in range(48, 57):
        for z in range(30, 36):
            k.set(x, 35, z, 'red_concrete' if x in (48, 56) or z in (30, 35) else 'gray_concrete' if z % 2 == 0 and x not in (52,) else 'white_concrete')
    k.fill(33, 35, 28, 34, 35, 28, 'barrel[facing=up]').set(33, 36, 28, 'lantern').bed(40, 35, 27, 'west', 'light_gray').set(52, 35, 27, 'cake[bites=2]')
    k.set(38, 45, 33, HANGING).set(57, 44, 32, HANGING).set(70, 40, 42, HANGING)
    k.loot(82, 35, 31, 'west').set(81, 35, 29, 'lantern')
    k.note(79, 35, 34, 'On Its Side', 'It is somebody with their knees up. There is nobody in it. It is warm from about here to about there.', 'We have each lain down in it, to see. It is a good fit. It should not be.', facing='west')
    k.note(26, 35, 36, 'On It', 'We were asked to look under the bed. We looked under the bed for eleven weeks.', 'Then one of us looked on it.', facing='west')
    k.loot(25, 35, 14, 'south', kind='barrel')
    # under it: pegs and string in squares, a trench, the ones who measure
    for x in range(14, 91, 9):
        for z in range(14, 57, 9):
            k.set(x, 3, z, 'birch_fence').set(x, 4, z, 'white_candle[candles=1,lit=%s]' % ('true' if (x + z) % 2 else 'false'))
    for x in range(14, 87):
        for z in range(14, 51):
            if (x - 14) % 9 == 0 or (z - 14) % 9 == 0:
                if not 34 < x < 68 or not 24 < z < 44:
                    k.soft(x, 3, z, 'red_carpet')
    for x0, z0, deep in ((15, 24, 2), (78, 33, 2), (69, 15, 1)):
        k.air(x0, 3 - deep, z0, x0 + 7, 3, z0 + 7)
        for x in range(x0, x0 + 8):
            for z in range(z0, z0 + 8):
                k.set(x, 2 - deep, z, {'gray_wool': 2, 'light_gray_wool': 2, DUST: 1} if deep == 2 else 'light_gray_wool')
        k.fill(x0, 1, z0 + 6, x0 + 1, 1, z0 + 7, DUST).set(x0 + 3, 3 - deep, z0 + 3, 'white_candle[candles=1,lit=true]').set(x0 + 4, 3 - deep, z0 + 3, 'flower_pot')
    k.fill(18, 3, 16, 21, 3, 16, 'barrel[facing=up]').set(18, 4, 16, 'lantern').desk(24, 3, 17, 'north', 3, 'spruce').chair(25, 3, 19, 'north')
    k.note(29, 3, 18, 'Subject Record', 'Copy E-1. Subject: the space under the bed in the Nursery. Dust present.',
           'Nothing else came through. We checked under the dust. We checked under that. The dust is level to the millimetre and not one grain is ours.', 'It is a very ordinary place. That is why it is so hard to stand in.', facing='south')
    for x, z in ((20, 20), (30, 48), (74, 22), (80, 46), (50, 50), (50, 17)):
        y = next(y for y in range(8, 24) if not k.empty(x, y, z))
        k.fill(x, 11, z, x, y - 1, z, 'iron_chain[axis=y]').set(x, 10, z, HANGING)
    # the smaller bed under it, the smaller one under that and the last one
    X0, X1, Z0, Z1 = 36, 65, 25, 43
    for x, z, tall in ((X0, Z0, 15), (X0, Z1 - 1, 15), (X1 - 1, Z0, 12), (X1 - 1, Z1 - 1, 12)):
        k.fill(x, 3, z, x + 1, tall, z + 1, 'stripped_mangrove_log[axis=y]').fill(x, tall + 1, z, x + 1, tall + 1, z + 1, 'gold_block')
    k.fill(X0, 7, Z0 + 2, X0, 13, Z1 - 2, 'warped_planks').fill(X0, 14, Z0 + 5, X0, 14, Z1 - 5, 'warped_planks').fill(X1, 7, Z0 + 2, X1, 10, Z1 - 2, 'warped_planks')
    k.fill(X0 + 2, 8, Z0, X1 - 2, 9, Z0, 'warped_planks').fill(X0 + 2, 8, Z1, X1 - 2, 9, Z1, 'warped_planks')
    k.fill(X0 + 1, 9, Z0 + 1, X1 - 1, 9, Z1 - 1, QUILT)
    for x in range(X0 + 2, X1 - 1):
        for z in range(Z0 + 1, Z1):
            if x % 4 < 3:
                k.set(x, 8, z, 'bamboo_slab[type=top]')
    k.fill(X0 + 1, 10, Z0 + 1, X1 - 1, 10, Z1 - 1, 'white_wool').fill(X0 + 2, 11, Z0 + 4, X0 + 5, 11, Z1 - 4, 'white_wool').fill(X0 + 3, 12, Z0 + 5, X0 + 4, 12, Z1 - 5, 'white_wool_slab[type=bottom]')
    for x in range(X0 + 7, X1):
        for z in range(Z0, Z1 + 1):
            t = max(0, 1 - math.hypot((x - 50) / 9.0, (z - cz) / 4.5))
            h = 11 + (1 if t > 0.12 else 0) + (1 if t > 0.5 else 0)
            what = patchwork(x * 3 - 20, z * 3, 9)
            k.fill(x, 11, z, x, h, z, what)
            if z == Z1:
                k.fill(x, 7 + (x * 5) % 2, z + 1, x, 11, z + 1, what)
    x0, x1, z0, z1 = 45, 55, 31, 37
    for x, z, tall in ((x0, z0, 7), (x0, z1, 7), (x1, z0, 6), (x1, z1, 6)):
        k.fill(x, 3, z, x, tall, z, 'mangrove_fence')
    k.fill(x0 + 1, 5, z0, x1 - 1, 5, z1, QUILT).fill(x0, 5, z0 + 1, x0, 6, z1 - 1, 'warped_planks').fill(x1, 5, z0 + 1, x1, 5, z1 - 1, 'warped_planks')
    k.fill(x0 + 1, 6, z0 + 1, x0 + 2, 6, z1 - 1, 'white_carpet').fill(x0 + 3, 6, z0, x1 - 1, 6, z1, 'light_blue_carpet').fill(x0 + 3, 6, z0 + 2, x0 + 6, 6, z1 - 2, 'light_blue_wool_slab[type=bottom]')
    k.bed(50, 3, 34, 'west', 'light_blue').loot(52, 3, 34, 'west', kind='barrel').set(47, 3, 32, 'light[level=9]')
    k.note(43, 3, 38, 'Under That', 'There is a smaller bed under the bed. It has the same blanket. There is a smaller one under that.', 'We got as far as one that would fit us. We did not look under it. There is no room to look and we would rather not hear that there is.', facing='south')
    number(k, 93, 36, 64, 'south', '20', drop=2)
    k.fill(93, 36, 62, 93, 36, 64, CORD)
    k.zone('subject', 47, 3, 45, 53, 5, 48)
    fluff(k, (100, 30, 2.2), (4, 40, 2.4), (60, 4, 2.0), (30, 72, 1.8))
    return last(k)


# the hole


def paper(x, y):
    """The wallpaper: stripes, small stars and small moons, and paler where a cord hung for years."""
    a, b = math.floor(x / 9), math.floor(y / 9)
    i, j = math.floor(x - a * 9), math.floor(y - b * 9)
    motif = ('..#..|.###.|#####|.###.|..#..', '.##..|##...|##...|##..#|.###.')[(a + b) % 2].split('|')
    if 2 <= i <= 6 and 2 <= j <= 6 and motif[6 - j][i - 2] == '#':
        return 'light_blue_terracotta' if (a + b) % 2 == 0 else 'yellow_terracotta'
    return 'white_terracotta' if i == 0 else 'smooth_sandstone'


def plug_hole(c):
    W, H, D = 84, 56, 74
    b = c.build('underbed_plug_hole', (W, H, D), 'the thin point: a hole in the dust in the exact shape of a night-light, a moon on a stand, with the orange still in it. Its cord has left a ditch the length of the room and '
                'the ditch goes to a wall of which there is only the paper. Behind the paper are the box, the wires and the ones who started counting here')
    k = Deep(b)
    base = 2
    # the dust, and the drift the thing lies in
    dx0, dz0 = 20, 48

    def drift(x, z):
        a = math.hypot((x - dx0) / 15.5, (z - dz0) / 17.5)
        crest = 24 * math.exp(-a ** 2.4)
        return crest + 1.4 * math.sin(x * 0.4 + z * 0.23) * math.exp(-a) + 2.6 * math.exp(-((x - 66) / 9) ** 2 - ((z - 56) / 7) ** 2)
    for x in range(W):
        for z in range(D):
            e = min(x - 1, W - 2 - x, z - 1, D - 2 - z) + 2.4 * math.sin(x * 0.29 + 2) * math.cos(z * 0.27) + 1.2 * math.sin((x - z) * 0.47)
            if e <= 0:
                continue
            for y in range(int(min(base + drift(x, z), e * 1.1)) + 1):
                k.set(x, y, z, {DUST: 12, 'light_gray_wool': 1} if y else {DUST: 2, PLANK: 1})
    # the hole. n looks out of the drift, u across it and v up it
    n = np.array([0.66, 0.62, 0.42])
    n = n / np.linalg.norm(n)
    u = np.array([n[2], 0, -n[0]]) / math.hypot(n[0], n[2])
    v = np.cross(n, u)
    v = v if v[1] > 0 else -v
    o = np.array([31.0, 14.0, 54.5])

    def own(p):
        q = [p[i] - o[i] for i in range(3)]
        return tuple(sum(q[i] * e[i] for i in range(3)) for e in (u, v, n))

    def shape(p):
        a, h, w = own(p)
        moon = meet(np.hypot(a, h) - 11.4, 9.2 - np.hypot(a - 5.2, h - 2.4))
        stand = np.maximum(np.abs(a + 0.6) - 3.4, np.abs(h + 12.6) - 2.6)
        return np.minimum(moon, stand)
    pit = k.body(lambda p: meet(shape(p), -7.5 - own(p)[2]))
    k.cut(pit)
    lining = k.body(lambda p: meet(shape(p) - 1.1, -9.4 - own(p)[2], own(p)[2] + 6.4))
    for x, y, z in lining.cells():
        if not k.empty(x, y, z) and y > 0:
            w = float(own((x, y, z))[2])
            k.set(x, y, z, 'shroomlight' if w < -8.4 else 'orange_stained_glass' if w < -7.0 else 'orange_concrete_powder')
    # where its cord lay, from the stand down the drift and over the floor to the wall
    foot = o + v * -15.2 + n * -4.0
    cord = bent([tuple(o + v * -13 + n * -4.5), tuple(foot), (47, 2.4, 63), (57, 2.4, 60), (58, 2.4, 50), (47, 2.4, 45), (45, 2.4, 36), (56, 2.4, 31), (62, 2.4, 25), (57, 2.4, 19), (53, 2.4, 16)], 7)
    ditch = k.body(lambda p: meet(string(p, cord, 1.75), 0.6 - p[1]))
    k.cut(ditch)
    for x, y, z in ditch.cells():
        if y == 1:
            k.set(x, 0, z, 'orange_concrete_powder' if (x * 3 + z * 5) % 4 else 'orange_terracotta')
            if (x * 7 + z * 11) % 23 == 0:
                k.set(x, 1, z, 'light[level=11]')
    # the wall of which there is only the paper
    wz, x0, x1 = 14, 26, 78
    for x in range(x0, x1 + 1):
        top = 41 if x < 44 else 49 - (x * 7 % 3) - max(0, x - 70) * 2 - (2 if x % 11 < 3 else 0)
        for y in range(3, top):
            z = wz + round(0.8 * math.sin(x * 0.18) * max(0, y - 30) / 18)
            k.set(x, y, z, paper(x - x0, y))
        if x < 44:
            for i in range(26):
                a = i * TAU / 16
                r = 3.4 - i * 0.07
                k.set(x, 41 - r + r * math.cos(a) + 1.4, wz + r * 0.8 + r * math.sin(a), 'white_terracotta' if i % 4 else 'smooth_sandstone')
    line = bent([(53, 12), (52, 16), (55, 19), (58, 22), (56, 25)], 6)
    for x in range(48, 62):
        for y in range(11, 27):
            if min(math.dist((x, y), q) for q in line) < 1.1:
                k.set(x, y, wz, 'white_concrete')
    # the skirting board, with the kind of hole that is always in one
    for x in range(x0 - 3, x1 + 3):
        for y in range(0, 13):
            deep = 4 if y < 7 else 3 if y < 10 else 2
            if x < x0 or x > x1:
                deep = deep if (x + y * 3) % 5 else 0
            for z in range(wz + 1, wz + 1 + deep):
                k.set(x, y, z, 'white_concrete' if y not in (3, 7, 10) else 'light_gray_concrete')
    k.cut(lambda p: meet(np.where(p[1] > 6, np.hypot(p[0] - 34, p[1] - 6) - 3.4, np.abs(p[0] - 34) - 3.4), 2.6 - p[1], wz - 1.6 - p[2], p[2] - wz - 6))
    # the socket: a plate with three ways in
    sx, sy = 57, 26
    k.lay(lambda p: box((p[0] - sx, p[1] - sy, p[2] - wz - 1.5), 10.4, 10.4, 1.4, 1.0), 'white_concrete')
    k.lay(lambda p: box((p[0] - sx, p[1] - sy, p[2] - wz - 3), 8.4, 8.4, 0.6, 0.5), 'smooth_quartz')
    for a, y0, y1, w in ((-5, 25, 31, 1), (5, 25, 31, 1), (0, 18, 22, 2)):
        k.air(sx + a - w, y0, wz - 1, sx + a + w, y1, wz + 4)
        k.fill(sx + a - w - 1, y0, wz + 3, sx + a - w - 1, y1, wz + 3, 'light_gray_concrete').fill(sx + a + w + 1, y0, wz + 3, sx + a + w + 1, y1, wz + 3, 'light_gray_concrete')
    k.air(sx - 1, 23, wz - 1, sx + 1, 23, wz + 4)
    for y in (sy - 9, sy + 9):
        k.set(sx, y, wz + 3, 'iron_block')
    # behind the paper: the box, its wires and a pipe up to where the ceiling was
    metal = {'waxed_weathered_cut_copper': 3, 'waxed_exposed_cut_copper': 1}
    k.fill(sx - 11, 15, 3, sx + 11, 36, wz - 1, metal).air(sx - 10, 17, 4, sx + 10, 24, wz - 1).air(sx - 10, 26, 4, sx + 10, 35, wz - 1)
    k.fill(sx - 10, 16, 4, sx + 10, 16, wz - 1, 'spruce_planks').fill(sx - 10, 25, 4, sx + 10, 25, wz - 1, 'spruce_planks')
    for a, y0, y1, w in ((-5, 25, 31, 1), (5, 25, 31, 1), (0, 18, 23, 1)):
        k.air(sx + a - w, max(y0, 26) if a else y0, wz, sx + a + w, y1, wz)
        for d in (-w - 1, w + 1):
            k.fill(sx + a + d, y0 + 1, wz - 3, sx + a + d, y1 - 1, wz - 1, 'gold_block')
    for x, y in ((sx - 6, 20), (sx + 6, 20), (sx - 6, 31), (sx + 6, 31)):
        for a in range(16):
            k.set(x + 2.3 * math.cos(a * TAU / 16), y + 2.3 * math.sin(a * TAU / 16), 3, 'waxed_oxidized_copper')
    k.fill(sx - 7, 19, 3, sx - 5, 21, 3, 'orange_stained_glass').fill(sx + 5, 30, 3, sx + 7, 32, 3, 'orange_stained_glass')
    wires = (('red_concrete', 'red_concrete', [(sx - 7, 27, 9), (sx - 8, 33, 7), (sx - 3, 36, 7), (sx - 2, 48, 6), (sx - 6, 53, 5), (sx - 13, 53, 7), (sx - 15, 48, 9)]),
             ('blue_concrete', 'blue_concrete', [(sx + 7, 27, 9), (sx + 8, 33, 7), (sx + 3, 36, 7), (sx + 2, 48, 6), (sx + 7, 53, 5), (sx + 13, 51, 6), (sx + 14, 45, 6)]),
             ('lime_concrete', 'yellow_concrete', [(sx + 3, 18, 9), (sx + 8, 21, 8), (sx + 9, 30, 6), (sx + 1, 37, 8), (sx, 48, 9), (sx + 2, 54, 11), (sx + 3, 53, 17)]))
    k.lay(lambda p: bar(p, (sx, 36, 7), (sx, 48, 7), 4.6), {'light_gray_concrete': 1, 'gray_concrete': 2})
    k.cut(lambda p: bar(p, (sx, 35, 7), (sx, 49, 7), 3.5))
    for one, two, marks in wires:
        marks = bent(marks, 6)
        k.lay(lambda p: string(p, marks[:-3], 1.15), lambda x, y, z: one if (x + y + z) % 4 < 2 else two)
        k.lay(lambda p: string(p, marks[-5:], 0.7), 'waxed_copper_block')
    # rungs from the floor behind the skirting through both rooms and up the pipe
    lx, lz = sx - 3, 7
    k.fill(lx - 1, 3, lz, lx - 1, 48, lz, 'stripped_birch_log[axis=y]').rungs(lx, lz, 3, 48, 'east').air(lx + 1, 26, lz, lx + 1, 34, lz)
    k.fill(sx - 3, 48, 4, sx + 3, 48, 10, 'spruce_planks').set(lx, 48, lz, 'ladder[facing=east]').set(lx - 1, 48, lz, 'stripped_birch_log[axis=y]').air(sx - 2, 49, 5, sx + 2, 51, 9)
    for a in range(-3, 4):
        for z, x in ((4, sx + a), (10, sx + a)):
            k.soft(x, 49, z, 'spruce_fence')
        k.soft(sx - 3, 49, 7 + a, 'spruce_fence').soft(sx + 3, 49, 7 + a, 'spruce_fence')
    k.loot(sx + 2, 49, 9, 'west').set(sx + 2, 49, 5, 'lantern')
    k.note(sx, 49, 9, 'Where the Ceiling Was', 'The wires come up here and stop. They are live. We do not know what they are live from.', 'From here you can see the whole of the cord. It is a moon on a stand. It would have been about as tall as we are, once.', facing='north')
    # lower room, upper room
    k.table(sx + 4, 17, 6, 3, 2, 'spruce', things=('candle[candles=3,lit=true]', 'flower_pot')).chair(sx + 5, 17, 5, 'south').chair(sx + 4, 17, 8, 'north').set(sx + 9, 17, 5, 'barrel[facing=up]').set(sx + 9, 18, 5, 'lantern').set(sx + 9, 17, 6, 'barrel[facing=west]')
    k.set(sx - 9, 17, 5, 'smoker[facing=east,lit=true]').set(sx - 9, 17, 6, 'crafting_table').set(sx - 9, 17, 8, 'barrel[facing=up]')
    k.bed(sx - 8, 26, 5, 'west', 'light_gray').bed(sx + 9, 26, 5, 'east', 'gray').set(sx - 9, 26, 6, 'barrel[facing=up]').set(sx - 9, 27, 6, 'lantern').set(sx + 10, 26, 6, 'barrel[facing=up]').set(sx + 10, 27, 6, 'lantern')
    for x, y in ((sx - 6, 23), (sx + 6, 23), (sx - 1, 34), (sx + 5, 34)):
        k.set(x, y, 8, HANGING)
    k.loot(sx - 9, 17, 10, 'east', kind='barrel')
    # studs, laths and a home between them
    for x in (28, 42, 71):
        k.fill(x, 0, 6, x + 1, 45 if x != 71 else 39, 8, 'stripped_spruce_log[axis=y]')
    for y in range(5, 42, 3):
        for x in range(27, 46 if y > 36 else 47 if y > 14 else 73):
            if (x * 7 + y * 5) % 31 > 2 and not 53 <= x <= 58:
                k.soft(x, y, wz - 1, 'spruce_slab[type=%s]' % ('top' if y % 2 else 'bottom'))
    for y in (14, 23, 32):
        k.fill(30, y, 5, 41, y, wz - 1, 'spruce_planks').fill(30, y + 1, 5, 41, y + 1, 5, 'spruce_fence')
    k.fill(40, 3, 10, 40, 32, 10, 'spruce_planks').rungs(39, 10, 3, 32, 'west')
    k.fill(43, 14, 9, 46, 14, 11, 'spruce_planks').air(42, 15, 9, 46, 17, 11).fill(42, 14, 9, 42, 14, 11, 'spruce_planks').air(sx - 11, 17, 9, sx - 11, 19, 10).fill(43, 15, 9, 44, 15, 11, 'spruce_slab[type=bottom]').fill(45, 15, 9, 46, 15, 11, 'spruce_planks').air(45, 16, 9, 46, 19, 11).air(41, 15, 9, 42, 17, 11).fill(sx - 11, 16, 9, sx - 11, 16, 10, 'spruce_planks')
    k.bed(32, 15, 7, 'north', 'white').bed(34, 15, 7, 'north', 'gray').set(33, 15, 6, 'barrel[facing=up]').set(33, 16, 6, 'lantern').shelves(37, 24, 6, 'south', 3, 3).desk(32, 24, 7, 'north', 3, 'spruce').chair(33, 24, 9, 'north')
    k.table(32, 33, 8, 3, 2, 'spruce', things=('candle[candles=2,lit=true]',)).chair(33, 33, 10, 'north').set(37, 33, 7, 'barrel[facing=up]').set(37, 34, 7, 'lantern')
    k.note(36, 24, 11, 'Number One', 'We started at the wall. This is the wall. We gave it number one and went on to the next thing.', 'It was some weeks before anybody looked behind the paper.', facing='west')
    for x, y, z in ((36, 21, 9), (36, 30, 9), (35, 11, 9), (48, 11, 9), (62, 11, 9), (36, 38, 9)):
        k.set(x, y, z, HANGING)
    k.fill(30, 41, 6, 41, 41, wz - 1, 'spruce_slab[type=top]')
    number(k, 72, 12, wz + 5, 'south', '1', w=9, drop=0)
    k.fill(72, 11, wz + 3, 72, 12, wz + 5, CORD)
    # in the drift, round the back of the light: a mine propped with matches
    k.lay(lambda p: rod(p, (41, 4.4, 55), (30, 4.4, 45), 1.9), 'air')
    k.lay(lambda p: rod(p, (30, 4.4, 45), (22, 4.4, 42), 1.9), 'air')
    k.room((13, 3, 38, 23, 7, 48), floor='spruce_planks', wall={DUST: 3, 'light_gray_wool': 1})
    for x, z in ((13, 38), (23, 38), (13, 48), (18, 38), (18, 48), (13, 43)):
        k.fill(x, 3, z, x, 7, z, 'stripped_birch_log[axis=y]').set(x, 7, z, 'red_concrete')
    for z in (38, 43, 48):
        k.fill(14, 7, z, 22, 7, z, 'stripped_birch_log[axis=x]')
    for x, z in ((38, 52), (33, 48), (27, 43)):
        k.fill(x - 1, 3, z + 1, x - 1, 6, z + 1, 'stripped_birch_log[axis=y]').fill(x + 1, 3, z - 1, x + 1, 6, z - 1, 'stripped_birch_log[axis=y]')
    k.fill(20, 3, 46, 21, 6, 47, 'orange_stained_glass').set(21, 4, 48, 'shroomlight').set(22, 4, 47, 'shroomlight')
    k.bed(15, 3, 40, 'west', 'gray').bed(15, 3, 42, 'west', 'light_gray').set(14, 3, 41, 'barrel[facing=up]').set(14, 4, 41, 'lantern').desk(16, 3, 46, 'west', 2, 'spruce').set(20, 3, 39, 'barrel[facing=up]').set(21, 3, 39, 'barrel[facing=south]').set(20, 4, 39, 'lantern')
    k.loot(14, 3, 46, 'east', kind='barrel')
    k.note(18, 3, 41, 'Plug Record', 'The hole is the exact shape of a night-light with its cord. The cord goes the length of the room and stops at a wall that is not there.',
           'There is a glow in the bottom of it. It is the warm, orange kind that children are allowed to keep. Do not put your hand in.', 'We dug round behind it to see what the glow comes from. From behind it is dark.', facing='east')
    k.set(18, 6, 42, HANGING).set(18, 6, 46, HANGING)
    k.zone('thin', 44, 3, 55, 50, 5, 58)
    fluff(k, (66, 66, 2.2), (74, 40, 2.4), (8, 24, 2.4), (36, 28, 1.6), (70, 30, 1.7), (52, 69, 1.6))
    return last(k)


def ink_of(what, colour):
    return what.replace('yellow', colour) if what.startswith('yellow') else what


def match_ink(p, a, e, dead):
    n = math.dist(a, e)
    t = math.dist(p, a) / n
    return 'black_concrete' if dead and t > 0.62 + 0.1 * math.sin(p[0] * 2.3 + p[1]) else 'stripped_birch_wood[axis=x]' if t < 0.95 else 'gray_concrete' if dead else 'red_concrete'


def pencil(p, a, e, tail=True):
    """What a pencil is made of at a place, a being its point and e the end with the rubber."""
    d = [e[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    t = sum((p[i] - a[i]) * d[i] for i in range(3)) / n
    if tail and t > n - 2.2:
        return 'pink_concrete'
    if tail and t > n - 4.2:
        return 'iron_block' if int(t * 2) % 2 else 'light_gray_concrete'
    if t < 1.6:
        return INK
    if t < 4:
        return 'stripped_birch_wood[axis=y]'
    ang = math.atan2(p[2] - a[2] - d[2] * t / n, p[0] - a[0] - d[0] * t / n)
    return 'yellow_concrete' if math.floor(ang / TAU * 6 + 0.5) % 2 else 'yellow_terracotta'


# the card house


SUITS = {'heart': '.##.##.|#######|#######|.#####.|..###..|...#...', 'spade': '...#...|..###..|.#####.|#######|#######|...#...|..###..', 'diamond': '...#...|..###..|.#####.|#######|.#####.|..###..|...#...',
         'club': '..###..|..###..|###.###|#######|###.###|...#...|..###..'}


def playing_card(sign, suit):
    """The face of a playing card, sixteen across and twenty two high, as a picture."""
    ink = 'red_concrete' if suit in ('heart', 'diamond') else INK
    big, small, tiny = art(SUITS[suit], {'#': ink}), words(sign, ink), art('.#.|###|.#.' if suit != 'heart' else '#.#|###|.#.', {'#': ink})

    def look(u, v):
        if abs(u) > 8 or not 0 <= v < 22:
            return None
        for a, b in ((u, v), (-u, 22 - v)):
            what = small(a + 5.5, b - 16) or tiny(a + 5.5, b - 12)
            if what:
                return what
        return big(u, v - 7.5) or PAPER
    look.wide, look.high = 16, 22
    return look


def card_back(u, v):
    """The back of one."""
    if abs(u) > 6.6 or v < 1.4 or v > 20.6:
        return PAPER
    a, b = math.floor(u + v), math.floor(u - v)
    return PAPER if a % 5 == 0 or b % 5 == 0 else 'blue_concrete' if (a // 5 + b // 5) % 2 else 'blue_terracotta'


def card_house(c):
    W, H, D = 84, 80, 46
    b = c.build('underbed_card_house', (W, H, D), 'a house of cards that somebody finished and nobody was called to see. It has stood since, three floors of it, and the tidy ones live in it because it is tidy. They have counted the '
                'cards. There is one missing, and whoever reads that at the top has walked past it at the bottom')
    k = Deep(b)
    k.land(LAND, seed=5.3)
    zc, lean, long_ = 21, 20.0, 22.0
    rise, foot = long_ * math.cos(math.radians(lean)), long_ * math.sin(math.radians(lean))
    pitch = 20
    c0 = (21, 41, 61)
    tiers = ((1, c0), (24, (31, 51)), (47, (41,)))
    signs = iter((('7', 'heart'), ('9', 'spade'), ('K', 'diamond'), ('A', 'spade'), ('4', 'club'), ('J', 'heart'), ('2', 'diamond'), ('5', 'club'), ('A', 'heart'), ('8', 'spade'), ('3', 'heart'), ('6', 'diamond'), ('7', 'club'), ('9', 'diamond'), ('K', 'club')))

    def lay_card(o, roll, face, side):
        """One card that leans: o is the middle of its foot, roll how far it leans along x, face its picture for whoever looks from the side way side."""
        P = Pose(o, 0, 0, roll)
        body = k.lay(lambda p: np.maximum(np.maximum(np.abs(P(p)[0]) - 1.15, np.abs(p[2] - zc) - 8.4), np.maximum(-P(p)[1], P(p)[1] - long_)), PAPER)
        for way, look in ((side, face), ({'east': 'west', 'west': 'east'}[side], card_back)):
            flip = -1 if way == 'east' else 1
            k.paint(body, way, lambda x, y, z, look=look, flip=flip: look(flip * (z - zc) + 0.01, P((x, y, z))[1]))
        return body
    for y0, centres in tiers:
        for x in centres:
            lay_card((x - foot - 0.6, y0, zc), lean, playing_card(*next(signs)), 'west')
            lay_card((x + foot + 0.6, y0, zc), -lean, playing_card(*next(signs)), 'east')
    # the ones that lie across
    for y, ends in ((22, ((20, 41), (41, 62))), (45, ((30, 52),))):
        for n, (xa, xe) in enumerate(ends):
            k.fill(xa, y, zc - 8, xe, y + 1, zc + 8, PAPER)
            look = playing_card(*next(signs))
            for x in range(xa, xe + 1):
                for z in range(zc - 8, zc + 9):
                    k.set(x, y + 1, z, look(z - zc + 0.01, x - xa + 0.5) or PAPER)
                    k.set(x, y, z, card_back(z - zc + 0.01, x - xa + 0.5))
    # the ways up: a match in each gap, a hole in the card over it in the shape of what is printed on it
    def match_up(x, z, y0, y1, face, shape):
        cut = art(SUITS[shape], {'#': 1})
        for i in range(-4, 5):
            for j in range(-4, 5):
                if cut(j + 0.01, i + 3.5):
                    k.air(x + i, y1 - 1, z + j, x + i, y1 + 2, z + j)
        ox, oz = DIRS[BACK[face]]
        k.fill(x + ox, y0, z + oz, x + ox, y1, z + oz, 'stripped_birch_log[axis=y]').rungs(x, z, y0, y1, face, 'stripped_birch_log[axis=y]').set(x + ox, y1 + 1, z + oz, 'red_concrete').air(x, y1 + 1, z, x, y1 + 3, z)
        k.fill(x + 1, y1, z, x + 4, y1, z, BOARD).air(x + 1, y1 + 1, z, x + 4, y1 + 3, z)
    match_up(31, zc + 3, 1, 23, 'south', 'heart')
    match_up(41, zc - 5, 24, 46, 'north', 'spade')

    def gnawed(x, y, z, r=2.1):
        """A hole at the foot of a card, as a mouse would make it."""
        k.cut(lambda p: np.maximum(np.maximum(np.hypot(p[2] - z, p[1] - y - 1.4) - r, y - p[1]), np.abs(p[0] - x) - 4))
    gnawed(38, 24, zc)
    gnawed(44, 24, zc)
    # a pip in the uppermost card is a window, and the ledge before it the best seat in the house
    k.cut(lambda p: np.maximum(np.maximum(np.hypot(p[2] - zc, p[1] - 57) - 2.4, 41 - p[0]), p[0] - 52))
    k.fill(37, 54, zc - 3, 45, 54, zc + 3, BOARD).fill(46, 54, zc - 1, 50, 54, zc + 1, BOARD)
    k.fill(41, 47, zc + 4, 41, 54, zc + 4, 'stripped_birch_log[axis=y]').rungs(41, zc + 3, 47, 54, 'north', 'stripped_birch_log[axis=y]').air(41, 55, zc + 3, 41, 57, zc + 3)
    k.loot(38, 55, zc - 2, 'east', kind='barrel').set(38, 55, zc + 2, 'lantern')
    k.note(43, 55, zc - 2, 'Card House', 'We have counted the walls, the floors and what is left in the box. There are fifty one.', 'We have looked for the other one behind everything. It has not fallen. We think somebody needed it for something.', facing='west')
    # homes in the tents: a room each
    y = 1
    for x, colour in ((17, 'white'), (19, 'light_blue'), (23, 'gray'), (25, 'pink')):
        k.bed(x, y, zc - 4, 'north', colour)
    k.set(21, y, zc - 5, 'barrel[facing=up]').set(21, y + 1, zc - 5, 'lantern').bench(20, y, zc + 5, 'south', 3)
    k.table(39, y, zc - 1, 5, 3, 'spruce', things=('white_candle[candles=3,lit=true]', None, 'cake', None, 'flower_pot')).chair(40, y, zc - 2, 'north').chair(42, y, zc - 2, 'north').chair(40, y, zc + 2, 'south').chair(42, y, zc + 2, 'south')
    k.set(57, y, zc - 6, 'crafting_table').set(58, y, zc - 6, 'smoker[facing=south,lit=true]').set(65, y, zc - 6, 'barrel[facing=up]').set(64, y, zc - 6, 'barrel[facing=up]').set(64, y + 1, zc - 6, 'lantern').shelves(59, y, zc - 7, 'south', 4, 4)
    k.rug(28, zc - 5, 34, zc - 1, 24, 'red', edge='white').set(28, 24, zc + 6, 'barrel[facing=up]').set(28, 25, zc + 6, 'lantern').bed(27, 24, zc - 3, 'north', 'red')
    k.shelves(48, 24, zc - 7, 'south', 6, 3).chair(51, 24, zc - 4, 'north').set(53, 24, zc - 4, 'barrel[facing=up]').set(53, 25, zc - 4, 'lantern')
    for x, y1 in ((21, 14), (41, 14), (61, 14), (31, 37), (51, 37)):
        q = next((q for q in range(y1, y1 + 12) if k.block(x, q, zc)), None)
        if q:
            k.fill(x, q - 3, zc, x, q - 1, zc, CHAIN).set(x, q - 4, zc, HANGING)
    # the missing one: folded in four and pushed under the foot that was too short
    fx0, fx1, fz0, fz1 = 4, 13, zc - 8, zc + 1
    for i, y in enumerate((0, 1, 2, 3, 4)):
        k.fill(fx0 - (i % 2), y, fz0, fx1, y, fz1, PAPER if y != 4 else 'white_concrete')
    for x in range(fx0, fx1 + 1):
        for z in range(fz0, fz1 + 1):
            what = playing_card('10', 'heart')(z - fz0 - 3.5, x - fx0 + 0.5)
            if what:
                k.set(x, 4, z, what)
    k.fill(fx0 - 1, 1, fz0, fx1, 1, fz1, 'light_gray_concrete').fill(fx0 - 1, 3, fz0, fx1, 3, fz1, 'light_gray_concrete')
    k.fill(12, 1, zc - 7, 13, 4, zc + 7, PAPER)
    k.air(fx0 + 1, 1, fz0 + 1, fx1 - 2, 2, fz1 - 1).air(fx0 + 5, 1, fz0 - 1, fx0 + 5, 2, fz0)
    k.loot(fx0 + 1, 1, fz1 - 1, 'east').set(fx0 + 1, 1, fz1 - 2, 'candle[candles=2,lit=true]')
    k.note(fx1 - 2, 1, fz1 - 1, 'Ten of Hearts', 'You are standing in it. Please do not lean on anything.', facing='north')
    # some that were not used, a die and dust
    for (x0, z0), (sign, suit), turn_ in (((62, 36), ('J', 'spade'), 0), ((30, 39), ('6', 'club'), 1)):
        look = playing_card(sign, suit)
        for i in range(22):
            for j in range(-7, 8):
                x, z = (x0 + i, z0 + j) if turn_ == 0 else (x0 + i, z0 + j)
                if 0 < x < W - 1 and 0 < z < D - 1:
                    k.set(x, 0, z, look(j + 0.01, i + 0.5) or PAPER)
    number(k, 61, 21, zc + 9, 'south', '51')
    fluff(k, (76, 10, 4), (8, 38, 5), (56, 41, 3), (44, 6, 3))
    return last(k)


def draw(c):
    shoebox(c)
    label_row(c)
    sock_tent(c)
    clip_bridge(c)
    torch_floor(c)
    the_gap(c)
    plug_hole(c)
    card_house(c)
