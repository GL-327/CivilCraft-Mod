"""The four places outside the walls of the town in The Day Before (C12). The keeper's place is the doorstep of a house for somebody forty times as tall as you, and the
dog has got up out of the mosaic. The press fills jars as high as towers, the street of tombs has the names cut and the second number left open, and the villa has the whole
town on one wall of its dining room with one tile missing. c12_town.py calls draw(c).

Everything here was a picture once, so the walls are painted, the light is noon and a white line of grout runs along what broke off."""

import math

from craft import BACK
from joinery import LETTERS, cart, curve, field, laid, letters, picture, ragged, winding
from places_kilnworld import Potter, capsule, finish
from places_sculpt import big_chain, hung, oval, spill
from places_stoppedstorm import limb

RED = {'red_terracotta': 7, 'cc:dayb_glaze': 1}
OCHRE = {'yellow_terracotta': 7, 'orange_terracotta': 1}
PLASTER = {'white_terracotta': 6, 'smooth_sandstone': 2, 'calcite': 1}
TUFF = {'tuff_bricks': 5, 'tuff': 2, 'polished_tuff': 1}
STONE = {'cut_sandstone': 4, 'smooth_sandstone': 3, 'sandstone': 1}
MARBLE = {'calcite': 5, 'smooth_quartz': 3, 'polished_diorite': 1}
WHITE = {'white_concrete': 6, 'calcite': 2, 'smooth_quartz': 1}
BLACK, GROUT = 'black_concrete', 'cc:dayb_grout'
PAVING = 'cc:dayb_paving'
WOOD = {'dark_oak_planks': 4, 'stripped_dark_oak_wood[axis=y]': 2}
IRON = {'polished_deepslate': 5, 'deepslate_tiles': 1}
GRASS = {'grass_block': 6, 'coarse_dirt': 1, 'dirt_path': 1}
TERRA = {'terracotta': 5, 'orange_terracotta': 2, 'granite': 1}

# the dog of the doorstep as limbs in a field forty three wide and twenty seven deep: from, to, half width at both ends
DOG = [((17, 13), (33, 12), 5.0, 4.2), ((16, 13), (17, 13), 6.0, 6.0), ((33, 13), (32, 12), 5.2, 5.0), ((14, 10), (9, 7), 3.8, 3.3), ((8, 7), (2.5, 9.5), 3.2, 1.7),
       ((10, 4), (12.5, 0.6), 1.5, 0.5), ((14, 17), (9.5, 24.5), 2.2, 1.3), ((9.5, 25), (6, 25), 1.3, 1.0), ((18, 18), (18, 25), 2.0, 1.3), ((18, 25.4), (14.5, 25.4), 1.2, 1.0),
       ((34, 16), (37.5, 20.5), 3.2, 1.8), ((37.5, 20.5), (35, 25), 1.7, 1.2), ((35, 25.4), (31.5, 25.4), 1.2, 1.0), ((30.5, 16), (30, 21), 2.6, 1.6), ((30, 21), (27, 25), 1.5, 1.1),
       ((37, 10), (41, 5), 1.4, 1.1), ((41, 5), (39.5, 0.5), 1.1, 0.6)]


def dog(u, v):
    """How far a spot is from the dog, under 0 inside it."""
    return min(capsule((u, v, 0), (*a, 0), (*b, 0), ra, rb) for a, b, ra, rb in DOG)


PICTURES = {
    'loaf': (['....ooooo....', '..ooobooboo..', '.oobooboobo..', '.oboooboooob.', '.ooobooboobo.', '..ooboooboo..', '....ooooo....'], dict(o='orange_terracotta', b='brown_terracotta')),
    'fish': (['......bbb....', 'b...bbwwbbb..', 'bb.bwwwwwwkb.', '.bbbwwwwwwwbb', 'bb.bwwwwwwb..', 'b...bbwwbb...', '......bb.....'],
             dict(b='cyan_terracotta', w='light_blue_concrete', k='black_concrete')),
    'mountain': (['.....w.......', '....www......', '.....w.......', '.....g.......', '....ggg......', '...gggggg....', '.gggggggggg..'], dict(w='white_concrete', g='cyan_terracotta')),
    'figs': (['...g.....g...', '..ppp...ppp..', '.ppppp.ppppp.', '.pppppppppp..', 'yyyyyyyyyyyyy', '.yyyyyyyyyyy.', '...yyyyyyy...'],
             dict(g='green_terracotta', p='purple_terracotta', y='yellow_concrete')),
}


def wall_paint(x, y, w, h):
    """The front of the house, x from its middle: a black foot, tall panels in red and ochre with thin black ones between, a frieze of waves and a white head."""
    if y <= 2:
        return 'polished_blackstone'
    if y <= 7:
        return 'yellow_concrete' if y in (3, 7) or abs(x) % 13 == 0 and y < 7 else BLACK
    if y == 8 or y == h - 8:
        return 'white_concrete'
    if y >= h - 3:
        return PLASTER
    if y > h - 8:
        up = y - (h - 8)
        wave = (x + (up if up < 3 else 5 - up)) % 6
        return 'light_blue_concrete' if wave < 3 and up < 4 else BLACK if up < 4 else 'white_concrete'
    side = (abs(x) - 9) % 17
    if side < 3:
        return 'yellow_concrete' if side == 1 and y % 7 != 3 else BLACK
    if side in (3, 16):
        return 'white_concrete'
    if side in (5, 14) or y in (10, h - 10):
        if 10 <= y <= h - 10 and 5 <= side <= 14:
            return 'yellow_concrete' if (abs(x) - 9) // 17 % 2 == 0 else BLACK
    return RED if (abs(x) - 9) // 17 % 2 == 0 else OCHRE


def threshold(c):
    W, H, D = 87, 58, 91
    b = c.build('dayb_threshold', (W, H, D), 'the doorstep of a house for a giant: a painted front forty high with one leaf of its door ajar, a pair of sandals left beside it, a bowl and a mosaic '
                'that says to beware of the dog, with a bare patch the shape of a dog in the middle')
    k = Potter(b)
    cx, front, high = 43, 16, 40
    # the ground: worn paving round the mosaic, grass at the rim
    field(k, lambda x, z: None if ragged(k, x, z, 5, 1.3) < 0 else (0, GRASS if ragged(k, x, z, 5, 1.3) < 3.5 else PAVING))
    # the mosaic
    x0, x1, z0, z1 = 15, 71, 26, 78
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            e = min(x - x0, x1 - x, z - z0, z1 - z)
            along = x - cx if e in (z - z0, z1 - z) else z - (z0 + z1) // 2
            if e == 0 or e == 5:
                what = BLACK
            elif e < 5:
                what = BLACK if e - 1 < 4 - abs((along + 400) % 8 - 4) else WHITE
            else:
                what = WHITE
                u, v = x - 22, z - 33
                far = dog(u, v)
                if far <= 0:
                    what = {'packed_mud': 6, 'brown_terracotta': 2} if (x * 5 + z * 3) % 17 else 'cc:dayb_loose_tile'
                    if abs(capsule((u, v, 0), (15.5, 5, 0), (10, 12.5, 0), 0, 0)) < 1.1:
                        what = 'red_concrete'
                elif far <= 1.05:
                    what = GROUT
            k.set(x, 0, z, what)
    u = cx - 21
    for ch in 'CAVE CANEM':
        rows = LETTERS[ch].split()
        for j, row in enumerate(rows):
            for i, dot in enumerate(row):
                if dot == '#':
                    k.set(u + i, 0, 64 + j, BLACK)
        u += len(rows[0]) + 1
    # what the dog took along: single tiles that lie about where it got up
    spill(k, 20, 32, 66, 60, 1, ['black_carpet', 'black_carpet', 'white_carpet'], 26, 5)

    # the front of the house, five deep. On the right it breaks off as a tile breaks, on the left somebody was still painting it
    def top(x):
        if x > 68:
            return high - int((x - 68) * 1.9) - (2 if x % 5 < 2 else 0)
        return high
    for x in range(4, 80):
        h = top(x)
        for y in range(1, h + 1):
            for z in range(front - 4, front + 1):
                if z == front:
                    what = wall_paint(x - cx, y, 76, high)
                    if x < 22:
                        # not painted yet: white plaster with the lines somebody drew on it with a brush
                        side = (abs(x - cx) - 9) % 17
                        line = side in (0, 3, 5, 14) or y in (8, 10, high - 10, high - 8)
                        what = 'granite' if line and (x * 7 + y * 3) % 5 else 'smooth_quartz' if y > 7 else PLASTER
                        if x > 17 and y < 8 + (x - 17) * 7:
                            what = wall_paint(x - cx, y, 76, high)
                elif z == front - 4:
                    what = {'bricks': 5, 'tuff_bricks': 2, 'mud_bricks': 2}
                else:
                    what = TUFF
                if h < high and y == h:
                    what = GROUT
                k.set(x, y, z, what)
    for i, (name, y) in enumerate((('mountain', 20), ('loaf', 20), ('fish', 20))):
        x = (cx - 9 - 9 - 6, cx + 9 + 9 - 6, cx + 9 + 17 + 9 - 6)[i]
        if i < 2:
            rows, key = PICTURES[name]
            k.fill(x - 1, y - 2, front, x + 13, y + 8, front, 'white_concrete' if name != 'mountain' else 'light_blue_concrete')
            for (a, y0, c2, y1) in ((x - 1, y - 2, x + 13, y - 2), (x - 1, y + 8, x + 13, y + 8), (x - 1, y - 2, x - 1, y + 8), (x + 13, y - 2, x + 13, y + 8)):
                k.fill(a, y0, front, c2, y1, front, BLACK)
            picture(k, x, y, front, rows, key)
    # a head of stone and four courses of tiles over the painted part
    for x in range(4, 70):
        if top(x) < high:
            continue
        k.set(x, high - 1, front + 1, 'quartz_stairs[facing=north,half=top]').set(x, high, front + 1, 'smooth_quartz')
        for i in range(5):
            k.set(x, high + 1 + i, front + 2 - i, 'brick_stairs[facing=north]')
            k.fill(x, high + 1, front + 1 - i, x, high + i, front + 1 - i, 'bricks')
        if x % 3 == 0:
            for i in range(5):
                k.set(x, high + 2 + i, front + 2 - i, 'terracotta')
        k.fill(x, high + 1, front - 4, x, high + 5, front - 3, 'bricks')
    # the doorway and its posts
    k.air(cx - 8, 1, front - 4, cx + 8, 30, front)
    for s in (-1, 1):
        for i in range(3):
            k.fill(cx + s * (9 + i), 1, front + 1, cx + s * (9 + i), 32, front + 1, 'quartz_pillar[axis=y]' if i == 1 else MARBLE)
        k.fill(cx + s * 8, 1, front + 2, cx + s * 12, 2, front + 2, MARBLE).fill(cx + s * 8, 31, front + 2, cx + s * 12, 32, front + 2, 'chiseled_quartz_block')
        k.fill(cx + s * 8, 1, front - 4, cx + s * 8, 30, front, MARBLE)
    k.fill(cx - 12, 33, front + 1, cx + 12, 35, front + 2, MARBLE).fill(cx - 13, 36, front + 1, cx + 13, 36, front + 3, 'smooth_quartz')
    k.fill(cx - 8, 30, front - 4, cx + 8, 32, front, 'stripped_dark_oak_wood[axis=x]')
    for i in range(-12, 13, 4):
        k.set(cx + i, 34, front + 2, 'red_concrete')

    # the hall behind it, as high as the door
    for x in range(cx - 14, cx + 15):
        for z in range(0, front - 4):
            edge = x in (cx - 14, cx + 14) or z == 0
            k.set(x, 0, z, BLACK if (x // 2 + z // 2) % 2 else WHITE)
            for y in range(1, 34):
                if edge:
                    k.set(x, y, z, {'bricks': 4, 'tuff_bricks': 2, 'mud_bricks': 1})
                elif x in (cx - 13, cx + 13) or z == 1:
                    k.set(x, y, z, BLACK if y < 6 else 'yellow_concrete' if y in (6, 26) else RED if y < 26 else 'light_blue_terracotta')
                else:
                    k.set(x, y, z, 'air')
            k.set(x, 34, z, {'stripped_dark_oak_wood[axis=z]': 3, 'dark_oak_planks': 2} if (x - cx) % 4 else 'stripped_spruce_wood[axis=z]')
            if edge or (x + z) % 7 == 0:
                k.set(x, 35, z, 'bricks')
    for x, z in ((cx - 9, 5), (cx + 1, 4), (cx - 3, 9)):
        for y in range(24, 34):
            k.set(x, y, z, 'iron_chain[axis=y]')
        k.disc(x, 23, z, 1.5, 'waxed_copper_block').set(x, 22, z, 'shroomlight')
    # a coat on a peg and a stick in the corner, both far too large
    k.fill(cx - 12, 20, 6, cx - 11, 20, 6, 'stripped_oak_wood[axis=x]')
    for y in range(4, 21):
        r = 1.2 + (20 - y) * 0.16
        for x in range(cx - 12, cx - 5):
            for z in range(1, 12):
                if math.hypot(x - cx + 12, (z - 6) * 0.8) <= r:
                    k.set(x, y, z, 'blue_wool' if y > 5 else 'yellow_wool')
    k.fill(cx - 13, 1, 1, cx - 13, 26, 1, RED).fill(cx - 13, 1, 2, cx - 13, 26, 11, RED)
    # the door: one leaf shut, one swung in far enough for somebody small

    def leaf(at, n):
        for t in range(n):
            x, z = at(t)
            for y in range(1, 30):
                stud = t % 3 == 1 and y % 5 == 3
                rim = t in (0, n - 1) or y in (1, 2, 28, 29) or y in (14, 15)
                k.set(x, y, z, 'waxed_copper_block' if stud else 'stripped_dark_oak_wood[axis=y]' if rim else WOOD)
    leaf(lambda t: (cx - 7 + t, front - 2), 8)
    leaf(lambda t: (cx + 7 - round(t * 0.42), front - 3 - t), 8)
    for a in range(0, 360, 20):
        k.set(cx - 2 + round(1.8 * math.cos(math.radians(a))), 13 + round(2.4 * math.sin(math.radians(a))), front - 1, 'waxed_copper_block')

    # the step, worn hollow in the middle
    for x in range(cx - 13, cx + 14):
        for z in range(front + 1, front + 5):
            if k.empty(x, 1, z):
                rim = z == front + 4 or x in (cx - 13, cx + 13)
                k.set(x, 1, z, 'quartz_stairs[facing=north]' if z == front + 4 else MARBLE if not (abs(x - cx) < 5 and z > front + 2) else 'quartz_slab[type=bottom]')
    k.air(cx - 6, 1, front - 1, cx + 6, 1, front)

    # its back was never meant to be seen: piers, a course of brick, creepers and a stack of tiles
    for x in (5, 12, 19, 26, 60, 67, 74):
        h = min(top(x) - 1, 33)
        k.fill(x, 1, front - 5, x + 1, h, front - 5, {'tuff_bricks': 5, 'bricks': 2}).set(x, h, front - 5, 'tuff_brick_stairs[facing=south]').set(x + 1, h, front - 5, 'tuff_brick_stairs[facing=south]')
    for x in range(4, 74):
        if k.empty(x, 14, front - 5) and not cx - 15 < x < cx + 15:
            k.set(x, 14, front - 5, 'brick_stairs[facing=south,half=top]')
    for x, z0 in ((cx - 15, 1), (cx + 15, 1)):
        for z in (2, 6, 10):
            k.fill(x, 1, z, x, 30, z, {'tuff_bricks': 5, 'bricks': 2})
    for x in (cx - 10, cx - 4, cx + 4, cx + 10):
        k.fill(x, 1, 0, x, 28, 0, {'tuff_bricks': 5, 'bricks': 2})
    for i, x in enumerate((8, 10, 22, 24, 62, 70)):
        for y in range(1, 9 + i * 3 % 8):
            k.set(x, y, front - 5, 'azalea_leaves[persistent=true]')
    for i in range(5):
        for j in range(3 - i // 2):
            k.set(15 + i, 1 + j, front - 6, 'bricks').set(15 + i, 1 + j, front - 7, 'brick_slab[type=bottom]' if j == 2 - i // 2 else 'bricks')

    # a bay tree in a pot on either side, the pot as high as a house. One has a ladder of roots through its hole
    for s in (-1, 1):
        px, pz = cx + s * 18, front + 6
        for y in range(1, 10):
            r = 3.0 + y * 0.17
            k.disc(px, y, pz, r, TERRA if y < 8 else 'orange_terracotta', inner=0)
        k.disc(px, 9, pz, 5.0, 'orange_terracotta', inner=3.6).disc(px, 9, pz, 3.6, 'rooted_dirt')
        k.fill(px, 10, pz, px, 19, pz, 'stripped_oak_wood[axis=y]')
        k.ball(px, 23, pz, 5.0, {'azalea_leaves[persistent=true]': 4, 'oak_leaves[persistent=true]': 2}, rough=0.12)
        k.ball(px, 30, pz, 3.2, {'azalea_leaves[persistent=true]': 4, 'oak_leaves[persistent=true]': 2}, rough=0.12)
        k.fill(px, 24, pz, px, 29, pz, 'stripped_oak_wood[axis=y]')
        if s > 0:
            # somebody waters it: a ladder up the pot, a can and what they keep out of the rain
            k.fill(px, 1, pz + 4, px, 9, pz + 4, TERRA).fill(px, 1, pz + 5, px, 9, pz + 5, 'ladder[facing=south]')
            k.set(px, 10, pz + 4, 'air').set(px, 10, pz + 5, 'air').set(px, 9, pz + 4, 'orange_terracotta')
            k.set(px - 2, 10, pz + 1, 'water_cauldron[level=3]').set(px + 2, 10, pz + 1, 'lantern')
            k.loot(px + 2, 10, pz - 1, 'south', kind='barrel')

    # the chain, bolted to the post, and the collar at the end of it, open
    k.ball(cx - 13, 12, front + 2, 1.6, IRON)
    big_chain(k, (cx - 13, 11, front + 3), (cx - 23, 1.6, front + 9), IRON)
    big_chain(k, (cx - 23, 1.5, front + 9), (12, 1.5, 34), IRON)
    big_chain(k, (12, 1.5, 34), (11, 1.5, 58), IRON)
    for a in range(20, 341, 4):
        x, z = 8 + 5.4 * math.cos(math.radians(a)), 66 + 5.4 * math.sin(math.radians(a))
        k.fill(x, 1, z, x, 3, z, 'red_concrete' if a % 40 > 8 else 'waxed_copper_block')
    # its bowl, with its name on it and rain in it that was poured
    for y, r in ((1, 5.0), (2, 5.6), (3, 6.0), (4, 6.2)):
        k.disc(7, y, 46, r, {'terracotta': 4, 'orange_terracotta': 2} if y < 4 else 'white_concrete', inner=0 if y == 1 else r - 1.4)
    k.disc(7, 2, 46, 4.3, 'water').disc(7, 3, 46, 4.7, 'water')
    # a bone
    limb(k, [(77, 2.4, 56), (82, 2.4, 70)], 1.3, 1.3, 'calcite')
    for x, z in ((75.6, 55.6), (78.4, 54.6), (80.6, 71.4), (83.4, 70.4)):
        k.ball(x, 2.3, z, 1.8, 'calcite')

    # the sandals: a sole, a thong that splits between the toes and a strap for the heel. Something was put in the toe of one
    for i, sx in enumerate((74, 82)):
        for z in range(23, 47):
            t = (z - 23) / 23
            half = 2.3 + 0.9 * math.sin(t * math.pi * 0.95) + (0.4 if 0.5 < t < 0.85 else 0) - (1.3 if t > 0.96 or t < 0.02 else 0)
            for x in range(math.ceil(sx - half), math.floor(sx + half) + 1):
                rim = abs(x - sx) > half - 1 or t > 0.95 or t < 0.05
                k.set(x, 1, z, 'brown_concrete').set(x, 2, z, 'brown_terracotta' if rim else {'smooth_sandstone': 5, 'packed_mud': 1})
        for s in (-1, 1):
            curve(k, [(sx, 3, 41), (sx, 5, 39), (sx + s * 2, 6, 36), (sx + s * 3, 4, 32), (sx + s * 3, 2, 29)], 'red_concrete')
            curve(k, [(sx, 3, 41), (sx, 5, 38), (sx + s * 2, 6, 35), (sx + s * 3, 4, 31), (sx + s * 3, 2, 28)], 'red_concrete')
        for a in range(0, 181, 6):
            k.set(sx + 3.0 * math.cos(math.radians(a)), 6 + 0.6 * math.sin(math.radians(a)), 28 - 3.2 * math.sin(math.radians(a)), 'red_concrete')
        k.fill(sx - 3, 3, 28, sx - 3, 6, 28, 'red_concrete').fill(sx + 3, 3, 28, sx + 3, 6, 28, 'red_concrete')
        k.set(sx, 6, 38, 'waxed_copper_block')
    k.set(69 + 1, 1, 34, 'mud_brick_slab[type=bottom]').set(78, 1, 34, 'mud_brick_slab[type=bottom]').set(77, 1, 34, 'packed_mud').set(71, 1, 34, 'packed_mud')
    k.loot(74, 3, 44, 'north')
    k.set(75, 3, 44, 'white_wool').set(73, 3, 44, 'white_wool')

    # a broom against the broken end, the right way for a broom, with its brush up
    limb(k, [(76, 1, 24), (72.5, 36, front + 1.5)], 0.9, 0.9, 'stripped_oak_wood[axis=y]')
    for i in range(16):
        t = i / 15
        r = 1.2 + 2.6 * math.sin(min(1, t * 1.2) * math.pi / 2)
        k.disc(72.5 - i * 0.1, 36 + i, front + 1.5 - i * 0.12, r, {'hay_block[axis=y]': 6, 'yellow_terracotta': 1} if i not in (3, 4, 8) else 'red_wool')

    # the painter's scaffold, up to the tiles
    spruce = 'spruce_planks'
    for x in (5, 9, 13, 17, 21):
        for z in (front + 1, front + 4):
            k.fill(x, 0, z, x, 38, z, 'stripped_spruce_log[axis=y]')
    for n, y in enumerate((8, 15, 22, 29, 36)):
        k.fill(4, y, front + 1, 22, y, front + 4, {'spruce_planks': 5, 'oak_planks': 1})
        for x in range(4, 23):
            if x % 4 != 1:
                k.set(x, y + 1, front + 4, 'spruce_fence')
        for z in (front + 2, front + 3):
            k.set(4, y + 1, z, 'spruce_fence').set(22, y + 1, z, 'spruce_fence')
        x = 7 if n % 2 == 0 else 19
        k.fill(x, y - 6 if n else 1, front + 3, x, y, front + 3, 'air')
        for q in range((y - 6) if n else 1, y + 1):
            k.set(x, q, front + 3, 'ladder[facing=north]').set(x, q, front + 4, 'stripped_spruce_wood[axis=y]')
        k.set(x, y + 1, front + 4, 'spruce_fence')
    for x, y, what in ((15, 9, 'red_concrete_powder'), (16, 9, 'yellow_concrete_powder'), (11, 16, 'black_concrete_powder'), (12, 16, 'light_blue_concrete_powder'), (10, 23, 'red_concrete_powder'),
                       (15, 30, 'white_concrete_powder'), (14, 30, 'barrel[facing=up]'), (13, 9, 'barrel[facing=up]')):
        k.set(x, y, front + 1, what)
    for x, y in ((12, 9), (16, 16), (9, 23), (12, 30), (16, 37)):
        k.set(x, y, front + 2, 'lantern')
    k.loot(10, 37, front + 1, 'south')
    k.set(9, 37, front + 1, 'red_concrete_powder').set(11, 37, front + 1, 'yellow_concrete_powder')
    b.note(13, 37, front + 1, 'Pinned to the Scaffold', 'The owner wants it all red up to the frieze. He has not said what is to go in the small pictures. I have done a loaf because I was hungry.',
           'The dog has got up twice while I was at the top. It goes round the yard and lies down again in the same place, so the tiles are fine. I do not go down while it walks.', facing='south')
    b.note(cx + 11, 2, front + 3, 'The Doorstep', 'A dog of tiles, chained to the step. It was laid by a man who owned a dog like it, and the dog could never be told apart from the mosaic. The chain is real.',
           'If you break one tile the dog is smaller. The tiles go back where they came from. Keep it from the walls.', facing='south')

    # the street in front, with its kerb and three stones to cross it dry
    for x in range(2, 85):
        for z in range(80, 90):
            if k.get(x, 0, z) or 4 < x < 82:
                k.set(x, 0, z, 'smooth_basalt' if (x + (z // 4) * 3) % 7 and z % 4 else 'polished_andesite' if z % 4 else 'smooth_basalt')
        if 4 < x < 82:
            k.set(x, 1, 79, STONE).set(x, 0, 79, STONE)
    for x in range(20, 67):
        if x % 23 > 17 or 38 < x < 48:
            k.set(x, 1, 79, 'smooth_sandstone_slab[type=bottom]')
    for sx in (32, 43, 54):
        for x in range(sx - 3, sx + 4):
            for z in range(81, 89):
                if ((x - sx) / 3.2) ** 2 + ((z - 84.5) / 3.8) ** 2 <= 1:
                    k.set(x, 1, z, 'polished_andesite')
    # what fell off the end of the wall
    for x, z, r in ((80, 20, 2.6), (84, 26, 1.8), (83, 14, 2.4), (81, 9, 2.0)):
        for i in range(-3, 4):
            for j in range(-3, 4):
                if abs(i) + abs(j) <= r + 1 and k.b.empty(min(W - 1, x + i), 1, z + j):
                    k.set(min(W - 1, x + i), 1, z + j, RED if (i + j) % 5 else GROUT)
                    if abs(i) + abs(j) < r - 1:
                        k.set(min(W - 1, x + i), 2, z + j, OCHRE)
    k.lair((cx, 1, 52), (cx + 1, 1, 6))
    return finish(k)


JAR = [(0.0, 0.10), (0.05, 0.17), (0.12, 0.42), (0.25, 0.78), (0.40, 0.97), (0.52, 1.0), (0.62, 0.93), (0.68, 0.74), (0.72, 0.46), (0.78, 0.35), (0.93, 0.35), (0.945, 0.48), (1.0, 0.48)]


def girth(t):
    """How wide a wine jar is at a share of its length from the foot up, as a share of its belly."""
    for (a, ra), (b, rb) in zip(JAR, JAR[1:]):
        if t <= b:
            return ra + (rb - ra) * (t - a) / (b - a)
    return JAR[-1][1]


def jar(k, foot, mouth, big, skin, side=(0, 0, 1), handles=None, thick=1.3, keep=None, lid=None):
    """A wine jar from its foot to its mouth: skin(t, turn) names its clay, turn going round from 0 to 1. side is where its handles sit."""
    n = math.dist(foot, mouth)
    d = [(mouth[i] - foot[i]) / n for i in range(3)]
    dot = sum(side[i] * d[i] for i in range(3))
    u = [side[i] - dot * d[i] for i in range(3)]
    m = math.sqrt(sum(v * v for v in u))
    u = [v / m for v in u]
    v = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    lo = [math.floor(min(foot[i], mouth[i]) - big - 1) for i in range(3)]
    hi = [math.ceil(max(foot[i], mouth[i]) + big + 1) for i in range(3)]
    for x in range(max(0, lo[0]), min(k.size[0] - 1, hi[0]) + 1):
        for y in range(max(0, lo[1]), min(k.size[1] - 1, hi[1]) + 1):
            for z in range(max(0, lo[2]), min(k.size[2] - 1, hi[2]) + 1):
                p = (x - foot[0], y - foot[1], z - foot[2])
                t = sum(p[i] * d[i] for i in range(3))
                if not 0 <= t <= n:
                    continue
                a, b = sum(p[i] * u[i] for i in range(3)), sum(p[i] * v[i] for i in range(3))
                r, wide = math.hypot(a, b), girth(t / n) * big
                if r > wide + 0.35 or keep and not keep(x, y, z):
                    continue
                if r > wide - thick or t < n * 0.05:
                    k.set(x, y, z, skin(t / n, math.atan2(b, a) / math.tau % 1.0))
                elif lid and t > n * 0.9:
                    k.set(x, y, z, lid)
                elif y > 0:
                    k.set(x, y, z, 'air')
    if handles:
        for s in (-1, 1):
            pts = []
            for t, off in ((0.665, 0.80), (0.72, 0.98), (0.80, 1.0), (0.88, 0.86), (0.915, 0.40)):
                pts.append(tuple(foot[i] + d[i] * n * t + u[i] * big * off * s for i in range(3)))
            limb(k, pts, 1.15, 0.95, handles)
    return k


def press(c):
    W, H, D = 81, 50, 63
    b = c.build('dayb_press', (W, H, D), 'a press on a hillside farm that fills wine jars as high as towers: one stands open with a stair in its belly, one is sealed and marked with the hour, '
                'and the pressmen live in a third that rolled off its rack', roof='air')
    k = Potter(b)
    k.ground(GRASS, lambda x, z: max(abs(x - 40) / 41, abs(z - 31) / 32) ** 1.0 if min(x, 80 - x, z, 62 - z) > 6 else 1.02 - min(x, 80 - x, z, 62 - z) * 0.02, 6)
    k.path([(40, 62), (40, 50), (44, 40), (40, 32), (52, 26)], 4, {'dirt_path': 5, 'gravel': 2, 'coarse_dirt': 2})
    k.path([(44, 40), (34, 44), (30, 48)], 3, {'dirt_path': 5, 'gravel': 2})
    clay = {'terracotta': 6, 'orange_terracotta': 3, 'granite': 1}
    pale = {'white_terracotta': 6, 'smooth_sandstone': 3, 'calcite': 1}

    # the rack the jars stand in, with a deck all round them as high as their bellies
    ax, az, bx, bz, deck = 63, 18, 63, 42, 14
    for x in (51, 75):
        for z in (6, 18, 30, 42, 54):
            k.fill(x, 0, z, x + 1, deck + 6, z + 1, 'stripped_dark_oak_log[axis=y]').fill(x - 1, 1, z - 1, x + 2, 1, z + 2, 'tuff_bricks')
            k.fill(x, deck + 7, z, x + 1, deck + 7, z + 1, 'dark_oak_slab[type=bottom]')
    for z in range(6, 56):
        for x in (51, 52, 75, 76):
            k.set(x, deck - 1, z, 'stripped_dark_oak_log[axis=z]')
    for z in (6, 7, 18, 19, 30, 31, 42, 43, 54, 55):
        k.fill(51, deck - 1, z, 76, deck - 1, z, 'stripped_dark_oak_log[axis=x]')
    for x in range(50, 78):
        for z in range(5, 57):
            k.set(x, deck, z, {'spruce_planks': 6, 'oak_planks': 1, 'dark_oak_planks': 1})
    for x0, z0, x1, z1 in ((50, 5, 77, 5), (50, 56, 77, 56), (77, 5, 77, 56), (50, 5, 50, 56)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (x == 50 and 22 <= z <= 25):
                    k.set(x, deck + 1, z, 'spruce_fence')
    for x, z in ((50, 5), (77, 5), (50, 30), (77, 30), (50, 56), (77, 56), (50, 21), (50, 26)):
        k.set(x, deck + 2, z, 'lantern')
    # braces, so the rack looks as if it held something
    for z in (6, 54):
        k.line((52, 2, z), (62, deck - 2, z), 'stripped_dark_oak_wood[axis=y]').line((75, 2, z), (65, deck - 2, z), 'stripped_dark_oak_wood[axis=y]')

    # the open jar. Its foot stands in the ground, and the people of the press go in at its belly
    def red(t, turn):
        if 0.655 < t < 0.67 or 0.30 < t < 0.315 or 0.475 < t < 0.49:
            return BLACK
        if 0.49 <= t < 0.56:
            up = (t - 0.49) / 0.07 * 4
            return BLACK if abs((turn * 48) % 4 - 2) > up * 0.55 else 'white_terracotta'
        return clay
    jar(k, (ax, -4, az), (ax, 45, az), 10.5, red, (0, 0, 1), {'orange_terracotta': 3, 'terracotta': 2})
    inner = lambda y: girth((y + 4) / 49) * 10.5 - 1.7
    for y, what in ((deck, {'spruce_planks': 5, 'dark_oak_planks': 1}), (deck - 1, 'dark_oak_planks')):
        for x in range(ax - 10, ax + 11):
            for z in range(az - 10, az + 11):
                if math.hypot(x - ax, z - az) <= inner(y) + 0.6:
                    k.set(x, y, z, what)
    # the wine under the floor, seen through a hatch
    for y in range(3, deck - 2):
        for x in range(ax - 9, ax + 10):
            for z in range(az - 9, az + 10):
                if math.hypot(x - ax, z - az) <= inner(y) + 0.5:
                    k.set(x, y, z, 'red_stained_glass' if y == deck - 3 else 'red_concrete' if y == deck - 4 else 'terracotta')
    for x, z in ((ax - 5, az + 3), (ax - 5, az + 4), (ax - 4, az + 3), (ax - 4, az + 4)):
        k.set(x, deck, z, 'iron_bars').set(x, deck - 1, z, 'air')
    k.set(ax - 6, deck - 1, az + 3, 'shroomlight')
    # its door looks at the press
    for y in range(deck + 1, deck + 5):
        for z in range(az - 1, az + 3):
            if y < deck + 4 or az <= z <= az + 1:
                for x in range(ax - 11, ax - 7):
                    k.set(x, y, z, 'air')
    for z in (az - 2, az + 3):
        k.fill(ax - 11, deck + 1, z, ax - 10, deck + 4, z, 'black_concrete')
    # a stair up the inside, round a post, past the shelves of the small jars
    winding(k, ax, az, 2.0, 4.2, deck + 1, 29, 'spruce_slab', per=11, turn=0.40, clear=3)
    k.fill(ax, deck + 1, az, ax, 30, az, 'stripped_dark_oak_log[axis=y]').fill(ax - 1, deck + 1, az, ax + 1, 28, az, 'stripped_dark_oak_log[axis=y]').fill(ax, deck + 1, az - 1, ax, 28, az + 1, 'stripped_dark_oak_log[axis=y]')
    for y in (deck + 4, deck + 8):
        for a in range(0, 360, 5):
            r = inner(y) + 0.2
            x, z = ax + r * math.cos(math.radians(a)), az + r * math.sin(math.radians(a))
            if 150 < a < 212 or not k.empty(x, y, z):
                continue
            k.set(x, y - 1, z, 'dark_oak_slab[type=top]')
            k.set(x, y, z, 'decorated_pot[facing=north]' if a % 15 == 0 else 'flower_pot' if a % 10 == 0 else 'terracotta')
    for x in range(ax - 8, ax + 9):
        for z in range(az - 8, az + 9):
            r, part = math.hypot(x - ax, z - az), (math.atan2(z - az, x - ax) / math.tau - 0.40) % 1.0
            if 1.5 < r <= inner(29) + 0.5 and k.empty(x, 29, z) and (part >= 0.364 or r > 4.6):
                k.set(x, 29, z, 'spruce_planks')
    k.fill(ax + 2, 30, az - 1, ax + 2, 45, az - 1, 'ladder[facing=west]').fill(ax + 3, 30, az - 1, ax + 3, 45, az - 1, clay)
    k.set(ax - 1, 30, az + 2, 'lantern').set(ax + 5, deck + 1, az + 4, 'lantern').set(ax + 4, deck + 1, az - 5, 'lantern').set(ax + 6, deck + 1, az, 'barrel[facing=up]').set(ax + 6, deck + 2, az, 'lantern')
    for y in (deck + 6, deck + 11):
        for x, z in ((ax + 1, az + 1), (ax - 1, az - 1)):
            k.set(x, y, z, 'light[level=12]')
    # the mouth: a board across it, a cask of what they kept for themselves and the view
    for x in range(ax - 5, ax + 6):
        for z in range(az - 5, az + 6):
            r = math.hypot(x - ax, z - az)
            if r <= 5.4 and not (ax + 1 <= x <= ax + 2 and az - 1 <= z <= az):
                k.set(x, 45, z, 'spruce_planks' if r < 4 else 'orange_terracotta')
            if 4.4 < r <= 5.6 and k.empty(x, 46, z):
                k.set(x, 46, z, 'dark_oak_fence')
    k.loot(ax - 2, 46, az + 1, 'east', kind='barrel')
    k.set(ax - 2, 46, az, 'barrel[facing=up]').set(ax - 2, 47, az, 'lantern').bench(ax - 1, 46, az + 3, 'south', 3)

    # the sealed one leans a little. The hour is painted on it
    def white(t, turn):
        if 0.655 < t < 0.675 or 0.20 < t < 0.215:
            return 'red_terracotta'
        return pale
    jar(k, (bx, -3, bz + 1), (bx - 3, 40, bz - 1), 9.3, white, (0.1, 0, 1), {'white_terracotta': 3, 'smooth_sandstone': 1}, lid='packed_mud')
    k.ball(bx - 3.1, 41, bz - 1, 3.6, {'red_wool': 4, 'red_concrete': 1}, squash=0.55)
    for i, row in enumerate(('#...#.###.###', '.#.#...#...#.', '..#....#...#.', '..#....#...#.', '.#.#...#...#.', '#...#.###.###')):
        for j, dot in enumerate(row):
            if dot == '#':
                for x in range(50, bx):
                    if not k.empty(x, 27 - i, bz - 6 + j) and k.empty(x - 1, 27 - i, bz - 6 + j):
                        k.set(x, 27 - i, bz - 6 + j, 'red_terracotta')
                        break

    # the third rolled off. They cut a door in it and stayed
    def brown(t, turn):
        if 0.655 < t < 0.675 or 0.44 < t < 0.455 or 0.24 < t < 0.255:
            return 'white_terracotta'
        return {'brown_terracotta': 8, 'packed_mud': 2}
    jar(k, (3, 6, 46), (43, 8, 49), 10.2, brown, (0, 0.15, 1), None, keep=lambda x, y, z: y >= 0)
    for s in (-1, 1):
        limb(k, [(29.5, 7.5, 48 + s * 8.4), (32, 7.7, 48.4 + s * 10.4), (36, 7.9, 48.6 + s * 10), (39.6, 8, 48.8 + s * 4.6)], 1.2, 1.0, {'brown_terracotta': 4, 'packed_mud': 1})
    inside = lambda x, z: abs(z - (46 + (x - 3) * 0.075)) <= math.sqrt(max(0, (girth((x - 3) / 40) * 10.2 - 1.5) ** 2 - 25))
    for x in range(7, 32):
        for z in range(34, 60):
            if inside(x, z):
                k.set(x, 0, z, {'spruce_planks': 5, 'oak_planks': 1}).set(x, 1, z, 'air')
    # the door is where it cracked, on the side of the yard
    for x in range(20, 27):
        for y in range(1, 7):
            if y <= 4 - abs(x - 23) * 0.4 + 1.4:
                for z in range(34, 43):
                    k.set(x, y, z, 'air')
    for x, y in ((19, 1), (19, 2), (20, 4), (21, 5), (22, 6), (24, 6), (25, 5), (26, 4), (27, 2), (27, 1)):
        for z in range(34, 42):
            if not k.empty(x, y, z):
                k.set(x, y, z, 'black_concrete' if (x + y) % 3 else 'brown_terracotta')
                break
    k.fill(18, 0, 36, 28, 0, 42, {'dirt_path': 3, 'spruce_planks': 2})
    for x, z, r in ((14, 33, 2), (30, 35, 1.6), (17, 31, 1.4), (27, 32, 1.2)):
        for i in range(-2, 3):
            for j in range(-2, 3):
                if abs(i) + abs(j) <= r + 0.5:
                    k.soft(x + i, 1, z + j, 'brown_terracotta' if (i + j) % 2 else 'terracotta')
    k.chandelier(14, 11, 47, drop=2, r=1).set(22, 12, 48, 'lantern[hanging=true]').set(22, 13, 48, 'iron_chain[axis=y]').set(22, 14, 48, 'iron_chain[axis=y]').set(28, 9, 48, 'lantern[hanging=true]')
    for q in range(10, 16):
        k.soft(28, q, 48, 'iron_chain[axis=y]')
    k.fill(13, 1, 47, 17, 1, 48, 'spruce_slab[type=top]')
    for x in (13, 15, 17):
        k.chair(x, 1, 46, 'north').chair(x, 1, 49, 'south')
    k.set(14, 2, 47, 'candle[candles=3,lit=true]').set(16, 2, 48, 'flower_pot').set(17, 2, 47, 'hay_block[axis=x]')
    for x in (9, 11):
        k.bed(x, 1, 43, 'north', 'red' if x == 9 else 'yellow')
    k.bed(9, 1, 50, 'south', 'white')
    k.stove(20, 1, 53, 'north', kind='smoker').set(21, 1, 53, 'barrel[facing=up]').set(19, 1, 53, 'barrel[facing=up]').set(19, 2, 53, 'decorated_pot[facing=north]')
    k.fill(28, 1, 51, 29, 1, 52, 'barrel[facing=up]').set(28, 2, 52, 'lantern')
    k.loot(6, 1, 46, 'east')
    b.note(24, 1, 52, 'Chalked on the Inside', 'The big one stands. The white one stands and is full. This one rolled down the hill with Marcus in it and he says it is quiet and will not move out.',
           'We tread at noon. It has been noon for a good while and the grapes do not get less. The master wants to know the hour on every jar, so we paint it on. It is always the same two letters of a number.', facing='north')

    # where they tread: a basin as wide as a house with a spout, and what runs out of it
    for x in range(14, 32):
        for z in range(12, 26):
            rim = x in (14, 31) or z in (12, 25)
            k.set(x, 1, z, STONE).set(x, 2, z, STONE if rim else {'purple_concrete_powder': 4, 'purple_wool': 3, 'magenta_terracotta': 2, 'purple_terracotta': 2})
            if rim:
                k.set(x, 3, z, 'smooth_sandstone_slab[type=bottom]' if (x + z) % 5 else 'cut_sandstone')
    for x, z, r in ((19, 16, 3.2), (25, 20, 2.6)):
        for i in range(-4, 5):
            for j in range(-4, 5):
                h = r - math.hypot(i, j)
                for y in range(int(h) + 1 if h > 0 else 0):
                    k.set(x + i, 3 + y, z + j, 'purple_concrete_powder' if (i + j + y) % 3 else 'purple_wool')
    k.flight(20, 1, 28, 'north', 3, 4, 'smooth_sandstone_stairs', under='cut_sandstone')
    k.air(20, 3, 25, 23, 5, 25).fill(20, 2, 25, 23, 2, 25, 'cut_sandstone')
    # poles to hold on to while treading
    for x in (17, 28):
        k.fill(x, 3, 14, x, 8, 14, 'stripped_oak_log[axis=y]').fill(x, 3, 23, x, 8, 23, 'stripped_oak_log[axis=y]')
        k.fill(x, 8, 14, x, 8, 23, 'stripped_oak_log[axis=z]')
    k.fill(17, 9, 18, 28, 9, 18, 'stripped_oak_log[axis=x]')
    for x in (20, 23, 26):
        k.set(x, 8, 18, 'iron_chain[axis=y]').set(x, 7, 18, 'iron_chain[axis=y]')
    for x in range(31, 37):
        k.set(x, 1, 18, 'cut_sandstone').set(x, 1, 20, 'cut_sandstone').set(x, 0, 19, 'red_concrete').set(x, 1, 19, 'red_stained_glass')
    k.set(31, 2, 19, 'red_stained_glass')
    k.disc(39, 0, 19, 3.4, 'red_concrete').disc(39, 1, 19, 3.6, 'cut_sandstone', inner=2.4).disc(39, 1, 19, 2.3, 'red_stained_glass')

    # the press: a beam cut from one tree. It bites on the baskets, and up here it is the way to the deck
    for z in (29, 33):
        k.fill(27, 1, z - 0, 28, 13, z, 'stripped_dark_oak_log[axis=y]')
    k.fill(27, 14, 28, 28, 14, 34, 'stripped_dark_oak_log[axis=z]').fill(27, 7, 29, 28, 7, 33, 'stripped_dark_oak_log[axis=z]')
    a, e = (26, 3.0, 31), (50, 13.2, 24)
    limb(k, [a, e], 1.5, 1.3, 'stripped_dark_oak_wood[axis=x]')
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        x, y, z = a[0] + (e[0] - a[0]) * t, 4.6 + (deck + 0.99 - 4.6) * t, a[2] + (e[2] - a[2]) * t
        half = math.floor(y * 2) / 2
        for w in (-1, 0, 1):
            cell = math.floor(half - 0.5) if half % 1 == 0.5 else math.floor(half) - 1
            k.air(x, cell + 1, z + w, x, cell + 4, z + w)
            k.set(x, cell, z + w, 'dark_oak_slab[type=bottom]' if half % 1 else 'dark_oak_planks')
            if cell > 1 and k.empty(x, cell - 1, z + w):
                k.set(x, cell - 1, z + w, 'stripped_dark_oak_wood[axis=x]')
    k.air(50, deck + 1, 22, 50, deck + 3, 25)
    # the foot of the beam and the step up to it
    k.fill(22, 1, 30, 24, 1, 32, 'dark_oak_planks').fill(21, 1, 30, 21, 1, 32, 'dark_oak_stairs[facing=east]').fill(24, 2, 30, 24, 2, 32, 'dark_oak_stairs[facing=east]').fill(25, 2, 30, 25, 2, 32, 'dark_oak_planks')
    k.fill(25, 3, 30, 25, 3, 32, 'dark_oak_stairs[facing=east]')
    # baskets of skins under it
    for y in range(1, 6):
        k.disc(33, y, 29, 3.2, 'hay_block[axis=y]' if y % 2 else 'purple_terracotta')
    k.disc(33, 0, 29, 4.4, STONE)
    # the weight on its rope, a boulder with a ring
    k.fill(47, 6, 25, 47, 11, 25, 'iron_chain[axis=y]')
    k.ball(47, 3.6, 25, 2.3, {'andesite': 3, 'polished_andesite': 2})

    # the vines, tied up in rows, and the cart that was half loaded
    for z in (3, 6, 9):
        for x in range(8, 47):
            if x % 4 == 0:
                k.fill(x, 1, z, x, 3, z, 'spruce_fence')
            if (x * 7 + z) % 11:
                k.set(x, 2 + (x // 4 + z) % 2, z, 'jungle_leaves[persistent=true]')
                if (x * 5 + z * 3) % 7 == 0:
                    k.soft(x, 1 + (x // 4 + z) % 2, z, 'purple_wool')
            k.set(x, 0, z, 'rooted_dirt')
    cart(k, 36, 1, 55, 'east', load=('hay_block[axis=x]', 'barrel[facing=up]'))
    for x, z in ((5, 30), (8, 21), (46, 58), (7, 14), (32, 58)):
        k.tree(x, 1, z, h=7 + x % 3, log='oak_log', leaves='azalea_leaves', r=3, kind='wide' if x % 2 else 'round')
    for x, z in ((36, 38), (48, 36), (12, 29), (43, 12)):
        k.lamp(x, 1, z, h=4)
    k.scatter(2, 2, 78, 60, 1, ['short_grass', 'short_grass', 'poppy', 'dandelion', 'fern'], 0.10, on=('grass_block',))
    return finish(k)


def cypress(k, x, y, z, h):
    """A dark tree as narrow as a candle."""
    for i in range(h):
        t = i / h
        r = 0.4 + 1.5 * math.sin(min(1.0, t * 2.2) * math.pi / 2) * (1 - max(0, t - 0.45) / 0.56)
        if i > 1:
            k.disc(x, y + i, z, r, 'spruce_leaves[persistent=true]')
    k.fill(x, y, z, x, y + h - 2, z, 'spruce_log[axis=y]')
    return k


def epitaph(k, x, y, z, way, text):
    """A line cut into a face, painted red as they did."""
    return letters(k, x, y, z, text, 'red_terracotta', way)


def tombs(c):
    G = 10                   # the ground: under it lies the gallery
    W, H, D = 97, 50, 55
    b = c.build('dayb_tombs', (W, H, D), 'the road out of the town between monuments nobody lies in yet: a round one with a wood on it, a chapel on legs, a pyramid, a tower, a ship and the tomb of a '
                'baker who still bakes in it, with one low gallery of names under all of them')
    k = Potter(b)
    # ground, road, kerbs
    for x in range(W):
        for z in range(D):
            if ragged(k, x, z, 5, 0.6) >= 0 or 21 <= z <= 33:
                road = 22 <= z <= 32
                k.set(x, G, z, {PAVING: 8, 'smooth_basalt': 1} if road else STONE if z in (21, 33) else GRASS)
    for x in range(W):
        for z in (21, 33):
            k.set(x, G + 1, z, 'smooth_sandstone_slab[type=bottom]' if x % 9 < 7 else 'cut_sandstone')
    for x in range(0, W, 2):
        for z in (25, 29):
            k.set(x, G, z, 'smooth_basalt')
    for sx in (30, 66):
        for z in (24, 27, 30):
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if abs(i) + abs(j) < 2:
                        k.set(sx + i, G + 1, z + j, 'polished_andesite')

    # -- the round one: a drum with half columns and a wood on top
    cx, cz, y0 = 13, 10, G + 1
    k.drum(cx, y0, y0 + 1, cz, 9.4, MARBLE, inside=None)
    k.drum(cx, y0, y0 + 11, cz, 8.6, STONE, inside='air')
    k.drum(cx, y0, y0 + 11, cz, 7.6, {'red_terracotta': 1}, inside='air')
    k.disc(cx, G, cz, 9.4, STONE).disc(cx, G, cz, 6.6, 'black_concrete').disc(cx, G, cz, 5.4, WHITE)
    for a in range(0, 360, 20):
        x, z = cx + 9.3 * math.cos(math.radians(a)), cz + 9.3 * math.sin(math.radians(a))
        if not (70 < a < 110):
            k.fill(x, y0 + 2, z, x, y0 + 9, z, 'quartz_pillar[axis=y]').set(x, y0 + 1, z, 'smooth_quartz').set(x, y0 + 10, z, 'chiseled_quartz_block')
    k.disc(cx, y0 + 11, cz, 9.8, MARBLE).disc(cx, y0 + 12, cz, 9.4, 'smooth_quartz', inner=8.2)
    k.disc(cx, y0 + 12, cz, 8.2, GRASS)
    for i, r in enumerate((6.6, 5.0, 3.2)):
        k.disc(cx, y0 + 13 + i, cz, r, 'grass_block')
    for x, z, h in ((cx - 5, cz - 4, 11), (cx + 5, cz - 3, 12), (cx - 4, cz + 5, 10), (cx + 4, cz + 5, 11), (cx, cz - 6, 13), (cx - 7, cz + 1, 9)):
        cypress(k, x, y0 + 13, z, h)
    # its door, and a stair round the pillar inside up to the wood
    for y in range(y0, y0 + 5):
        for x in range(cx - 1, cx + 2):
            if y < y0 + 4 or x == cx:
                k.air(x, y, cz + 6, x, y, cz + 10)
    for x in (cx - 2, cx + 2):
        k.fill(x, y0, cz + 9, x, y0 + 4, cz + 10, 'smooth_quartz')
    k.fill(cx - 2, y0 + 5, cz + 9, cx + 2, y0 + 5, cz + 10, 'smooth_quartz')
    k.fill(cx - 1, G, cz + 7, cx + 1, G, 21, STONE)
    winding(k, cx, cz, 1.0, 3.3, y0, y0 + 15, 'smooth_quartz_slab', per=13, turn=0.2, clear=4)
    k.fill(cx, y0, cz, cx, y0 + 16, cz, 'quartz_pillar[axis=y]').set(cx, y0 + 17, cz, 'chiseled_quartz_block').set(cx, y0 + 18, cz, 'lantern')
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            r, part = math.hypot(x - cx, z - cz), (math.atan2(z - cz, x - cx) / math.tau - 0.2) % 1.0
            if r <= 3.65 and r > 0.6:
                if part >= 3 / 13 + 0.02 and part < 0.9:
                    k.set(x, y0 + 15, z, STONE)
                else:
                    k.air(x, y0 + 14, z, x, y0 + 18, z) if part < 3 / 13 + 0.02 else k.set(x, y0 + 15, z, STONE)
    for a in range(15, 360, 30):
        x, z = cx + 7.0 * math.cos(math.radians(a)), cz + 7.0 * math.sin(math.radians(a))
        if not (60 < a < 120):
            k.air(x, y0 + 1, z, x, y0 + 2, z).set(x, y0, z, 'smooth_quartz').set(x, y0 + 1, z, 'candle[candles=1,lit=true]' if a % 60 == 15 else 'decorated_pot[facing=north]')
    k.set(cx - 5, y0, cz - 2, 'lantern').set(cx + 5, y0, cz - 2, 'lantern')

    # -- the chapel on legs: a high foot with garlands, four columns a side and a roof that curves up to a pine cone
    cx, cz = 35, 11
    k.fill(cx - 7, G, cz - 7, cx + 7, G, cz + 7, STONE)
    k.fill(cx - 7, y0, cz - 7, cx + 7, y0, cz + 7, MARBLE).fill(cx - 6, y0 + 1, cz - 6, cx + 6, y0 + 9, cz + 6, STONE).fill(cx - 7, y0 + 10, cz - 7, cx + 7, y0 + 10, cz + 7, MARBLE)
    for x in (cx - 6, cx + 6):
        for z in (cz - 6, cz + 6):
            k.fill(x, y0 + 1, z, x, y0 + 9, z, 'smooth_quartz')
    for out, (x0, z0, sx, sz) in {'south': (cx - 5, cz + 7, 1, 0), 'north': (cx - 5, cz - 7, 1, 0), 'west': (cx - 7, cz - 5, 0, 1), 'east': (cx + 7, cz - 5, 0, 1)}.items():
        for i in range(11):
            x, z = x0 + i * sx, z0 + i * sz
            drop = (0, 1, 2, 1, 0)[i % 5]
            k.set(x, y0 + 8 - drop, z, 'oak_leaves[persistent=true]' if i % 5 else 'red_terracotta')
            k.set(x, y0 + 9, z, 'quartz_stairs[facing=%s,half=top]' % BACK[out])
    epitaph(k, cx - 5, y0 + 2, cz + 7, 'south', 'XII')
    top = y0 + 11
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 5, cz + 6):
            if max(abs(x - cx), abs(z - cz)) == 5 and (abs(x - cx) in (5, 2) or abs(z - cz) in (5, 2)) and (abs(x - cx), abs(z - cz)) not in ((5, 4), (4, 5), (5, 3), (3, 5)):
                if (abs(x - cx) in (2, 5)) and (abs(z - cz) in (2, 5)):
                    k.fill(x, top, z, x, top + 7, z, 'quartz_pillar[axis=y]').set(x, top, z, 'smooth_quartz').set(x, top + 7, z, 'chiseled_quartz_block')
    k.fill(cx - 6, top + 8, cz - 6, cx + 6, top + 9, cz + 6, MARBLE).fill(cx - 6, top + 9, cz - 6, cx + 6, top + 9, cz + 6, 'smooth_quartz')
    k.fill(cx - 4, top + 8, cz - 4, cx + 4, top + 8, cz + 4, 'light_blue_terracotta')
    for i in range(13):
        r = 5.6 * (1 - i / 13) ** 1.7 + 0.5
        k.disc(cx, top + 10 + i, cz, r, {'smooth_quartz': 3, 'calcite': 2} if i % 4 else 'red_terracotta')
    k.ball(cx, top + 24, cz, 1.5, 'green_terracotta').set(cx, top + 26, cz, 'green_terracotta')
    # who climbs up to it: footholds the mason left in its back
    k.fill(cx + 3, y0, cz - 8, cx + 3, y0 + 10, cz - 8, 'ladder[facing=north]').fill(cx + 3, y0, cz - 7, cx + 3, y0 + 10, cz - 7, STONE)
    k.set(cx, top, cz, 'smooth_quartz').set(cx, top + 1, cz, 'lantern')
    b.note(cx - 2, top, cz + 1, 'On the Empty Plinth', 'Here stands. He will bring the statue when it is paid for. Until then sit where you like. The wind is better up here than in town.',
           'For Gaius, who sold rope. Lived sixty one years, four months and', facing='south')

    # -- a bench in half a ring with a dial. It shows what it always shows
    cx, cz = 52, 14
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 9, cz + 6):
            r = math.hypot(x - cx, (z - cz))
            if z <= cz and r <= 7.6 or z > cz and abs(x - cx) <= 7.6:
                k.set(x, G, z, WHITE if (x + z) % 2 else 'polished_andesite')
            if z <= cz:
                if 6.5 < r <= 7.6:
                    k.fill(x, y0, z, x, y0 + 2, z, STONE).set(x, y0 + 3, z, 'smooth_quartz')
                elif 5.4 < r <= 6.5:
                    k.set(x, y0, z, 'smooth_quartz_slab[type=top]')
    for s in (-1, 1):
        k.fill(cx + s * 7, y0, cz, cx + s * 6, y0 + 1, cz + 1, 'smooth_quartz').set(cx + s * 7, y0 + 2, cz + 1, 'chiseled_quartz_block').set(cx + s * 7, y0 + 3, cz + 1, 'lantern')
    k.fill(cx, y0, cz - 1, cx, y0 + 1, cz - 1, 'quartz_pillar[axis=y]').set(cx, y0 + 2, cz - 1, 'smooth_quartz_slab[type=bottom]')
    k.disc(cx, G, cz - 1, 3.4, 'yellow_concrete', inner=2.6).fill(cx, G, cz - 4, cx, G, cz - 2, 'black_concrete')
    cypress(k, cx - 5, y0, 4, 15), cypress(k, cx + 5, y0, 3, 14), cypress(k, cx, y0, 3, 17)

    # -- the tower, with doors painted on that do not open and one that does
    cx, cz = 70, 11
    k.fill(cx - 6, G, cz - 6, cx + 6, G, cz + 6, STONE)
    k.fill(cx - 6, y0, cz - 6, cx + 6, y0 + 1, cz + 6, 'tuff_bricks')
    for y in range(y0, y0 + 24):
        half = 5 if y < y0 + 22 else 6
        for x in range(cx - half, cx + half + 1):
            for z in range(cz - half, cz + half + 1):
                edge = max(abs(x - cx), abs(z - cz))
                if edge == half:
                    corner = abs(x - cx) == abs(z - cz)
                    k.set(x, y, z, 'smooth_quartz' if corner or (y - y0) % 11 == 10 else 'red_terracotta' if y > y0 + 1 else 'tuff_bricks')
                elif edge < 5:
                    k.set(x, y, z, 'air')
    for out, (px, pz) in {'south': (cx, cz + 6), 'north': (cx, cz - 6), 'west': (cx - 6, cz), 'east': (cx + 6, cz)}.items():
        for y in (y0 + 3, y0 + 13):
            if out == 'south' and y < y0 + 10:
                continue
            for i in (-2, -1, 0, 1, 2):
                dx, dz = (i, 0) if out in ('south', 'north') else (0, i)
                k.fill(px + dx, y - 1, pz + dz, px + dx, y + 5, pz + dz, 'smooth_quartz' if abs(i) == 2 else 'black_concrete')
            dx, dz = (2, 0) if out in ('south', 'north') else (0, 2)
            k.fill(px - dx, y + 6, pz - dz, px + dx, y + 6, pz + dz, 'smooth_quartz_slab[type=bottom]')
    for y in range(y0, y0 + 5):
        k.air(cx - 1, y, cz + 5, cx + 1, y, cz + 6)
    k.fill(cx - 2, y0, cz + 6, cx - 2, y0 + 5, cz + 6, 'smooth_quartz').fill(cx + 2, y0, cz + 6, cx + 2, y0 + 5, cz + 6, 'smooth_quartz').fill(cx - 2, y0 + 5, cz + 6, cx + 2, y0 + 5, cz + 6, 'smooth_quartz')
    k.fill(cx - 1, G, cz + 7, cx + 1, G, 21, STONE)
    for y in (y0 + 10, y0 + 21):
        k.fill(cx - 4, y, cz - 4, cx + 4, y, cz + 4, {'dark_oak_planks': 4, 'spruce_planks': 1})
    k.spiral(cx - 2, cz - 2, y0, y0 + 10, 'smooth_quartz_slab', 'quartz_pillar[axis=y]', r=2)
    k.spiral(cx + 2, cz - 2, y0 + 11, y0 + 21, 'smooth_quartz_slab', 'quartz_pillar[axis=y]', r=2)
    for y in range(y0 + 2, y0 + 10, 2):
        for z in range(cz - 3, cz + 4, 2):
            k.set(cx + 5, y, z, 'black_concrete').set(cx + 4, y - 1, z, 'smooth_quartz_slab[type=top]') if y % 4 == 0 else None
    k.set(cx + 3, y0, cz + 3, 'lantern').set(cx - 3, y0 + 11, cz + 3, 'lantern').set(cx + 3, y0, cz - 3, 'decorated_pot[facing=north]').set(cx - 3, y0, cz + 3, 'decorated_pot[facing=north]')
    k.bench(cx - 1, y0 + 11, cz + 3, 'south', 3)
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7):
            if max(abs(x - cx), abs(z - cz)) == 6:
                k.set(x, y0 + 24, z, 'smooth_quartz' if (x + z) % 2 == 0 else 'smooth_quartz_slab[type=bottom]')
                k.set(x, y0 + 22, z, 'quartz_stairs[facing=%s,half=top]' % ('south' if z < cz - 5 else 'north' if z > cz + 5 else 'east' if x < cx else 'west'))
    k.fill(cx - 3, y0 + 22, cz + 1, cx - 1, y0 + 22, cz + 1, 'smooth_quartz_slab[type=top]').set(cx - 2, y0 + 23, cz + 1, 'candle[candles=3,lit=true]').chair(cx - 2, y0 + 22, cz + 2, 'south')
    k.set(cx + 4, y0 + 22, cz + 4, 'lantern')
    k.loot(cx - 4, y0 + 22, cz + 4, 'north', kind='barrel')

    # -- the last one is not finished: a crane with a wheel to walk in holds its top stone
    cx, cz = 87, 11
    k.fill(cx - 6, G, cz - 6, cx + 6, G, cz + 6, {'gravel': 3, 'coarse_dirt': 2, 'tuff': 1})
    for i, h in enumerate((4, 3, 2)):
        k.fill(cx - 4 + i, y0 + sum((4, 3, 2)[:i]), cz - 4 + i, cx + 2 - i, y0 + sum((4, 3, 2)[:i]) + h - 1, cz + 2 - i, {'cut_sandstone': 4, 'smooth_sandstone': 2})
    k.air(cx + 1, y0 + 4, cz - 4, cx + 2, y0 + 8, cz + 2)
    for x, z in ((cx - 5, cz + 5), (cx + 5, cz + 5)):
        k.line((x, y0, z), (cx, y0 + 22, cz + 1), 'stripped_oak_wood[axis=y]')
    k.fill(cx - 1, y0 + 20, cz + 1, cx + 1, y0 + 22, cz + 1, 'stripped_oak_wood[axis=x]').wheel(cx, y0 + 19, cz + 1, 1, 'x', 'dark_oak_planks', 'dark_oak_planks')
    k.fill(cx - 1, y0 + 12, cz, cx - 1, y0 + 19, cz, 'iron_chain[axis=y]').fill(cx - 2, y0 + 10, cz - 1, cx, y0 + 11, cz + 1, 'smooth_quartz').set(cx - 1, y0 + 12, cz, 'iron_block')
    k.wheel(cx + 4, y0 + 5, cz + 3, 4, 'z', 'oak_planks', 'stripped_oak_log[axis=y]', hub='iron_block', thick=1)
    k.wheel(cx + 4, y0 + 5, cz + 6, 4, 'z', 'oak_planks', 'stripped_oak_log[axis=y]', hub='iron_block', thick=1)
    for a in range(0, 360, 12):
        for z in (cz + 4, cz + 5):
            k.set(cx + 4 + 4.2 * math.cos(math.radians(a)), y0 + 5 + 4.2 * math.sin(math.radians(a)), z, 'spruce_planks')
    k.fill(cx + 4, y0 + 2, cz + 4, cx + 4, y0 + 2, cz + 5, 'air')
    for x, z, w in ((cx - 5, cz + 3, 2), (cx - 2, cz + 7, 2), (cx - 6, cz - 1, 1)):
        k.fill(x, y0, z, x + w, y0 + 1, z + 1, {'cut_sandstone': 3, 'smooth_quartz': 1})
    b.note(cx - 3, y0, cz + 5, 'The Mason\'s Tally', 'Eight done and one to go. They all want to be next to the road so that people will read them. Nobody has asked me when.',
           'I cut every name as they gave it and left room for the second number. There is a great deal of room.', facing='south')

    # the far side. The pyramid is the widest, white and steep
    cx, cz, half = 14, 44, 10
    for i in range(half * 5 // 2 + 1):
        r = half - i * 0.4
        for x in range(math.ceil(cx - r), math.floor(cx + r) + 1):
            for z in range(math.ceil(cz - r), math.floor(cz + r) + 1):
                if max(abs(x - cx), abs(z - cz)) > r - 1.6 or i > 20:
                    k.set(x, G + i, z, {'calcite': 6, 'smooth_quartz': 3, 'polished_diorite': 1})
                elif i:
                    k.set(x, G + i, z, 'air')
    k.fill(cx - half, G, cz - half, cx + half, G, cz + half, STONE)
    k.set(cx, G + 26, cz, 'waxed_copper_block')
    # its door on the road, a painted room and what is over it
    k.fill(cx - 2, y0, cz - 10, cx + 2, y0 + 5, cz - 6, MARBLE).air(cx - 1, y0, cz - 11, cx + 1, y0 + 3, cz - 5).fill(cx - 2, y0 + 5, cz - 10, cx + 2, y0 + 5, cz - 9, 'smooth_quartz')
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            e = max(abs(x - cx), abs(z - cz))
            if e < 7:
                k.set(x, G, z, 'black_concrete' if e % 2 else WHITE)
            if e == 6 or e == 7:
                for y in range(y0, y0 + 6):
                    if not (abs(x - cx) < 2 and z < cz and y < y0 + 4) and max(abs(x - cx), abs(z - cz)) <= half - (y - G) * 0.4 - 1:
                        k.set(x, y, z, 'white_concrete' if y in (y0 + 1, y0 + 5) else 'red_terracotta' if y > y0 + 1 else 'black_concrete')
            if e <= 6:
                k.set(x, y0 + 6, z, {'dark_oak_planks': 3, 'stripped_dark_oak_wood[axis=x]': 1})
    k.fill(cx - 2, y0, cz + 2, cx - 2, y0 + 12, cz + 2, 'smooth_quartz')
    k.fill(cx - 3, y0 + 12, cz - 3, cx + 3, y0 + 12, cz + 3, 'spruce_planks')
    k.fill(cx - 2, y0, cz + 1, cx - 2, y0 + 12, cz + 1, 'ladder[facing=north]')
    k.set(cx - 1, y0 + 13, cz + 2, 'lantern')
    k.loot(cx + 2, y0 + 13, cz, 'west')
    for y in range(y0 + 14, y0 + 16):
        k.air(cx, y, cz - 6, cx, y, cz - 2)
    k.set(cx - 5, y0, cz - 4, 'lantern').set(cx + 5, y0, cz - 4, 'lantern').set(cx - 3, y0 + 7, cz + 3, 'lantern').set(cx - 4, y0 + 7, cz - 2, 'lantern')
    k.fill(cx - 1, y0, cz + 4, cx + 1, y0, cz + 5, 'smooth_quartz').fill(cx - 1, y0 + 1, cz + 4, cx + 1, y0 + 1, cz + 5, 'red_carpet')

    # -- the baker's, made of the tubs he kneaded in
    cx, cz = 39, 43
    k.fill(cx - 8, G, cz - 7, cx + 8, G, cz + 8, STONE)
    k.fill(cx - 7, y0, cz - 6, cx + 7, y0 + 15, cz + 7, {'smooth_sandstone': 5, 'sandstone': 1}).air(cx - 5, y0, cz - 4, cx + 5, y0 + 8, cz + 5)
    k.fill(cx - 5, y0 + 9, cz - 4, cx + 5, y0 + 9, cz + 5, 'dark_oak_planks').air(cx - 5, y0 + 10, cz - 4, cx + 5, y0 + 14, cz + 5)
    k.fill(cx - 5, G, cz - 4, cx + 5, G, cz + 5, 'terracotta')
    for x in range(cx - 6, cx + 7, 3):
        for z in (cz - 7, cz + 8):
            k.fill(x, y0, z, x + (1 if x < cx + 6 else 0), y0 + 5, z, 'quartz_pillar[axis=y]')
    for z in range(cz - 5, cz + 7, 3):
        for x in (cx - 8, cx + 8):
            k.fill(x, y0, z, x, y0 + 5, z + (1 if z < cz + 6 else 0), 'quartz_pillar[axis=y]')
    k.fill(cx - 8, y0 + 6, cz - 7, cx + 8, y0 + 6, cz - 7, 'smooth_quartz').fill(cx - 8, y0 + 6, cz + 8, cx + 8, y0 + 6, cz + 8, 'smooth_quartz')
    k.fill(cx - 8, y0 + 6, cz - 7, cx - 8, y0 + 6, cz + 8, 'smooth_quartz').fill(cx + 8, y0 + 6, cz - 7, cx + 8, y0 + 6, cz + 8, 'smooth_quartz')
    for y in (y0 + 8, y0 + 12):
        for i in range(-5, 6, 5):
            for z, back in ((cz - 6, cz - 5), (cz + 7, cz + 6)):
                k.fill(cx + i - 1, y - 1, z, cx + i + 1, y + 1, z, 'smooth_quartz')
                for q, w in ((-1, 0), (0, -1), (0, 0), (0, 1), (1, 0)):
                    k.set(cx + i + w, y + q, z, 'black_concrete')
            for x in (cx - 7, cx + 7):
                k.fill(x, y - 1, cz + i - 1, x, y + 1, cz + i + 1, 'smooth_quartz')
                for q, w in ((-1, 0), (0, -1), (0, 0), (0, 1), (1, 0)):
                    k.set(x, y + q, cz + i + w, 'black_concrete')
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 7, cz + 9):
            if x in (cx - 8, cx + 8) or z in (cz - 7, cz + 8):
                k.set(x, y0 + 15, z, 'smooth_quartz').set(x, y0 + 16, z, 'orange_terracotta' if (x + z) % 4 < 2 else 'smooth_quartz_slab[type=bottom]')
    k.fill(cx - 7, y0 + 16, cz - 6, cx + 7, y0 + 16, cz + 7, 'bricks')
    # a loaf on top, cut in eight as he cut them
    for i, r in enumerate((4.6, 4.8, 4.2, 2.8)):
        k.disc(cx, y0 + 17 + i, cz + 0.5, r, {'orange_terracotta': 5, 'terracotta': 2})
    for a in range(0, 8):
        for t in range(2, 6):
            x, z = cx + t * math.cos(a * math.pi / 4 + 0.39), cz + 0.5 + t * math.sin(a * math.pi / 4 + 0.39)
            for y in (y0 + 20, y0 + 19, y0 + 18):
                if not k.empty(x, y, z):
                    k.set(x, y, z, 'brown_terracotta')
                    break
    k.air(cx - 1, y0, cz - 7, cx + 1, y0 + 3, cz - 4).air(cx, y0 + 4, cz - 7, cx, y0 + 4, cz - 4)
    k.fill(cx - 4, y0, cz + 4, cx + 4, y0 + 4, cz + 5, 'bricks').set(cx, y0 + 1, cz + 4, 'air').set(cx - 1, y0 + 1, cz + 4, 'air').set(cx + 1, y0 + 1, cz + 4, 'air').fill(cx - 1, y0 + 1, cz + 5, cx + 1, y0 + 2, cz + 5, 'shroomlight')
    k.set(cx, y0 + 2, cz + 4, 'air').set(cx - 3, y0 + 1, cz + 4, 'furnace[facing=north,lit=true]').set(cx + 3, y0 + 1, cz + 4, 'furnace[facing=north,lit=true]')
    k.fill(cx - 4, y0, cz - 1, cx - 2, y0, cz + 1, 'spruce_slab[type=top]')
    for x, z in ((cx - 4, cz - 1), (cx - 3, cz), (cx - 2, cz + 1), (cx - 4, cz + 1)):
        k.set(x, y0 + 1, z, 'orange_carpet')
    k.set(cx + 4, y0, cz - 3, 'barrel[facing=up]').set(cx + 4, y0, cz - 2, 'barrel[facing=up]').set(cx + 4, y0 + 1, cz - 3, 'lantern').set(cx - 4, y0, cz - 3, 'barrel[facing=up]').set(cx - 4, y0 + 1, cz - 3, 'lantern')
    k.fill(cx + 5, y0, cz + 2, cx + 5, y0 + 9, cz + 2, 'ladder[facing=west]').set(cx + 5, y0 + 10, cz + 2, 'air')
    k.set(cx - 4, y0 + 10, cz + 4, 'hay_block[axis=x]').set(cx - 3, y0 + 10, cz + 4, 'hay_block[axis=x]').bed(cx - 4, y0 + 10, cz + 1, 'north', 'white').set(cx + 3, y0 + 10, cz - 3, 'barrel[facing=up]').set(cx + 3, y0 + 11, cz - 3, 'lantern').set(cx - 1, y0 + 10, cz - 3, 'lantern')
    b.note(cx + 2, y0, cz + 1, 'The Baker\'s Stone', 'This is the monument of a baker and contractor. He had it built while he could still enjoy it. The oven draws well, so he works here on hot days.',
           'The bread is due out at noon.', facing='north')

    # -- a ship in full sail on a foot of stone, for somebody who came home every time
    cx, cz = 64, 44
    k.fill(cx - 13, G, cz - 6, cx + 13, G, cz + 6, STONE).fill(cx - 12, y0, cz - 5, cx + 12, y0, cz + 5, 'tuff_bricks').fill(cx - 11, y0 + 1, cz - 4, cx + 11, y0 + 5, cz + 4, {'cut_sandstone': 5, 'smooth_sandstone': 2}).fill(cx - 12, y0 + 6, cz - 5, cx + 12, y0 + 6, cz + 5, MARBLE)
    for x in range(cx - 11, cx + 12, 4):
        for z in (cz - 5, cz + 5):
            k.fill(x, y0 + 1, z, x, y0 + 5, z, 'smooth_quartz')
    for x in range(cx - 12, cx + 13):
        for z in (cz - 5, cz + 5):
            wave = round(math.sin(x * 0.9) * 0.8)
            k.set(x, y0 + 7 + max(0, wave), z, 'light_blue_terracotta').set(x, y0 + 7, z, 'light_blue_terracotta')
    for x in range(cx - 11, cx + 12):
        t = (x - cx) / 11
        half = 3.4 * math.sqrt(max(0, 1 - abs(t) ** 2.6))
        low = y0 + 7 + round(2.4 * t * t)
        high = y0 + 10 + round(3.6 * t * t * (1.25 if t < 0 else 1.0))
        for y in range(low, high + 1):
            w = half * min(1, 0.55 + (y - low) * 0.2)
            for z in range(cz - 4, cz + 5):
                if abs(z - cz) <= w + 0.2:
                    rim = abs(z - cz) > w - 0.9 or y == low or abs(t) > 0.93
                    if rim or y <= y0 + 8:
                        k.set(x, y, z, 'red_terracotta' if y == high else MARBLE)
    k.fill(cx - 7, y0 + 8, cz - 1, cx + 7, y0 + 8, cz + 1, 'smooth_quartz')
    curve(k, [(cx - 11, y0 + 13, cz), (cx - 13, y0 + 16, cz), (cx - 12, y0 + 19, cz), (cx - 10, y0 + 19, cz)], 'smooth_quartz', 0)
    k.fill(cx, y0 + 9, cz, cx, y0 + 25, cz, 'quartz_pillar[axis=y]').fill(cx, y0 + 23, cz - 7, cx, y0 + 23, cz + 7, 'smooth_quartz').set(cx, y0 + 26, cz, 'waxed_copper_block')
    for y in range(y0 + 12, y0 + 23):
        belly = 2.2 * math.sin((y - y0 - 11) / 12 * math.pi)
        for z in range(cz - 6, cz + 7):
            x = cx + 1 + belly * (1 - ((z - cz) / 7.5) ** 2)
            k.set(x, y, z, 'red_terracotta' if (z - cz) % 5 == 0 else {'white_terracotta': 4, 'calcite': 3})
    k.fill(cx - 12, y0, cz + 6, cx - 12, y0 + 6, cz + 6, 'ladder[facing=south]').fill(cx - 12, y0 + 1, cz + 5, cx - 12, y0 + 5, cz + 5, 'smooth_quartz').set(cx - 12, y0 + 7, cz + 5, 'air').set(cx - 12, y0 + 7, cz + 6, 'air').set(cx - 12, y0 + 8, cz + 5, 'air')
    k.set(cx - 4, y0 + 9, cz, 'lantern').set(cx + 5, y0 + 9, cz, 'lantern')

    # -- a gate post, a well and the shade that is paid for
    for z in (35,):
        k.fill(86, y0, z, 88, y0 + 6, z + 2, STONE).fill(85, y0 + 7, z - 1, 89, y0 + 7, z + 3, 'smooth_quartz').set(87, y0 + 8, z + 1, 'lantern')
        k.fill(86, y0, z - 1, 88, y0, z - 1, 'smooth_quartz_slab[type=bottom]')
    b.note(84, y0, 36, 'On the Gate Post', 'Whoever is reading this has come a long way down a road that was swept this morning. Rest on a bench. The shade is paid for.',
           'Nobody is buried here yet. The stones were put up early because the mason was cheap that year.', facing='west')
    b.zone('post', 84, y0, 36, 84, y0, 36)
    k.disc(88, G, 45, 4.2, STONE).drum(88, y0, y0, 45, 2.2, {'cut_sandstone': 3, 'smooth_sandstone': 1}, inside='water')
    for x, z in ((86, 43), (90, 43), (86, 47), (90, 47)):
        k.fill(x, y0, z, x, y0 + 4, z, 'stripped_oak_log[axis=y]')
    for i, r in enumerate((3, 2, 1)):
        k.fill(88 - r, y0 + 5 + i, 45 - r, 88 + r, y0 + 5 + i, 45 + r, 'brick_slab[type=bottom]' if i == 2 else 'bricks')
    k.set(88, y0 + 4, 45, 'iron_chain[axis=y]').set(88, y0 + 3, 45, 'iron_chain[axis=y]')
    for x, z, h in ((26, 38, 15), (26, 47, 13), (50, 47, 14), (80, 47, 15), (80, 38, 12), (24, 5, 14), (44, 5, 12), (61, 5, 13), (79, 6, 11), (93, 38, 12), (5, 33 + 3, 10)):
        cypress(k, x, y0, z, h)
    for x in (24, 60, 78):
        k.bench(x, y0, 20, 'south', 3, 'quartz_stairs').bench(x, y0, 34, 'north', 3, 'quartz_stairs')
    for x in (28, 48, 82):
        k.lamp(x, y0, 20, h=3, post='tuff_brick_wall').lamp(x, y0, 35, h=3, post='tuff_brick_wall')

    # under it all: one gallery of names from the pyramid to the tower, two rows of niches and a lamp in every one that is taken. None is
    def room(x0, z0, x1, z1, high=5):
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if x0 <= x <= x1 and z0 <= z <= z1:
                    k.set(x, 0, z, {'tuff_bricks': 4, 'polished_tuff': 2})
                    k.air(x, 1, z, x, high, z)
                    k.fill(x, 1 + high, z, x, G - 1, z, TUFF)
                elif k.get(x, 0, z) is None:
                    k.fill(x, 0, z, x, G - 1, z, TUFF)

    def niches(x0, x1, z, dz):
        for x in range(x0, x1 + 1):
            for y in range(0, G):
                k.set(x, y, z + 2 * dz, TUFF)
        for x in range(x0, x1 + 1, 2):
            for y in (2, 4):
                k.set(x, y, z + 2 * dz, 'white_terracotta' if (x // 2 + y) % 3 else 'red_terracotta')
                k.set(x, y, z + dz, ('decorated_pot[facing=north]', 'candle[candles=1,lit=false]', 'flower_pot', 'candle[candles=1,lit=true]')[(x // 2 * 3 + y) % 4])
    # down from the pyramid, along under the road, up into the tower
    room(12, 26, 16, 50), room(17, 25, 71, 28), room(68, 12, 72, 24)
    niches(19, 66, 25, -1), niches(19, 66, 28, 1)
    for x in range(22, 70, 8):
        k.set(x, 5, 26, 'lantern[hanging=true]')
    for x, z in ((14, 30), (14, 36), (14, 43), (70, 15), (70, 21)):
        k.set(x, 5, z, 'lantern[hanging=true]')
    for x in (30, 46, 62):
        for z in (25, 28):
            k.fill(x, 1, z, x, 5, z, 'smooth_quartz')
    # the stair under the pyramid comes up inside it, a ladder goes on into the tower
    for i in range(10):
        k.fill(16, 0, 40 + i, 16, i, 40 + i, 'tuff_bricks').set(16, 1 + i, 40 + i, 'tuff_brick_stairs[facing=south]')
        k.air(16, 2 + i, 40 + i, 16, 5 + i, 40 + i)
    k.air(16, G + 1, 44, 16, G + 3, 50)
    for z in range(43, 50):
        for x in (15, 17):
            k.set(x, G + 1, z, 'tuff_brick_wall')
    k.set(16, G + 1, 43, 'tuff_brick_wall')
    k.fill(72, 1, 14, 72, G, 14, 'ladder[facing=north]').fill(72, 0, 15, 72, G, 15, 'tuff_bricks').air(72, G + 1, 14, 72, G + 2, 14)
    k.loot(17, 1, 25, 'east', kind='barrel')
    b.note(44, 1, 26, 'A Wall of Names', 'Three hundred and sixty places, all sold. Everybody has been down to look at theirs and said it was smaller than they thought.',
           'Take the lamp with you when you go up. Whoever comes next will want to read.', facing='south')
    k.scatter(2, 2, 94, 52, y0, ['short_grass', 'short_grass', 'poppy', 'fern', 'azure_bluet'], 0.12, on=('grass_block',))
    return finish(k)


TOWN = ['sssssssssswsssssssssssssss', 'ssssssssswwwssssssssssssss', 'sssssssssswsssssssssssssss', 'ssssssssssmsssssssssssssss', 'sssssssssmmmssssssssssssss', 'sssssssmmmmmmsssssssttssss',
        'ssssssmmmmmmmmsssstttttsss', 'ttttssmmmmmmmmmttttrrrrtts', 'ttttttmmmmmmmtttttroroortt', 'oooooottttttttrrrroooooooo', 'okokoorrrrrrrrkookokoookok', 'ooooooookookookoogggoooooo',
        'okoookokoooooogggggggokook', 'oooogggggggggggppgggggoooo', 'ggggggggppppppppppppgggggg']
PAINT = {'s': 'light_blue_concrete', 'w': 'white_concrete', 'm': 'cyan_terracotta', 't': 'bricks', 'r': 'red_terracotta', 'o': 'yellow_terracotta', 'k': 'black_concrete', 'g': 'light_gray_concrete',
         'p': 'gray_concrete'}


def fresco(k, box, y, h, base, panels, frieze='light_blue_terracotta'):
    """Paints the walls round a room from inside: a dark foot, tall panels with a line round each and a band under the ceiling. box is the room, its walls one block out."""
    x0, z0, x1, z1 = box
    spots = [(x, z0 - 1, x - x0) for x in range(x0 - 1, x1 + 2)] + [(x, z1 + 1, x - x0) for x in range(x0 - 1, x1 + 2)]
    spots += [(x0 - 1, z, z - z0) for z in range(z0, z1 + 1)] + [(x1 + 1, z, z - z0) for z in range(z0, z1 + 1)]
    for x, z, along in spots:
        for j in range(h):
            part = along % 6
            if j == 0 or j == 1:
                what = BLACK if j == 0 else base[1]
            elif j == h - 1:
                what = frieze
            elif j == h - 2:
                what = 'white_concrete'
            elif part == 0:
                what = 'white_concrete' if j % 3 else 'yellow_concrete'
            elif part in (1, 5) or j == 2 or j == h - 3:
                what = base[1]
            else:
                what = panels[along // 6 % len(panels)]
            k.set(x, y + j, z, what)


def villa(c):
    W, H, D = 89, 47, 71
    b = c.build('dayb_villa', (W, H, D), 'a country house on arches above the vineyards: a stair up to the hall, a garden inside a ring of columns, a table laid for twelve in front of a wall with '
                'the whole town painted on it and one tile of the town missing, jars in the arches and a tower to see who comes')
    k = Potter(b)
    cx, F = 44, 8            # the middle and the course the house stands on
    field(k, lambda x, z: None if ragged(k, x, z, 5, 2.1) < 0 else (0, GRASS))
    walls = {'white_terracotta': 12, 'smooth_sandstone': 1}
    # what it stands on, with arches to the garden and jars behind them
    k.fill(6, 0, 10, 82, F - 1, 50, TUFF).fill(6, F, 10, 82, F, 50, STONE)
    for x in range(6, 83):
        for z in (10, 50):
            k.set(x, 1, z, 'polished_tuff')
        k.set(x, F, 51, 'smooth_sandstone_stairs[facing=north,half=top]')
    k.air(9, 1, 42, 79, 6, 49).fill(9, 0, 42, 79, 0, 50, {'terracotta': 4, 'packed_mud': 2})
    for x in range(9, 80):
        bay = (x - 9) % 7
        for y in range(1, 7):
            solid = bay in (0,) or y == 6 and bay in (1, 6)
            k.set(x, y, 50, STONE if solid or bay == 0 else 'air')
        if bay == 0:
            k.fill(x, 1, 51, x, 7, 51, 'smooth_sandstone').fill(x, 1, 42, x, 6, 43, STONE).set(x, 6, 49, 'smooth_sandstone_stairs[facing=south,half=top]')
        if bay == 3 and not 36 < x < 52:
            k.set(x, 6, 45, 'lantern[hanging=true]')
    for x in range(11, 79, 3):
        if 33 < x < 56:
            continue
        k.set(x, 1, 43, 'cauldron' if x % 2 else 'decorated_pot[facing=south]')
        if x % 4 == 0:
            k.disc(x, 1, 45, 1.0, 'terracotta').set(x, 2, 45, 'orange_terracotta')
    k.loot(10, 1, 45, 'east', kind='barrel')
    # two stairs from the garden up to the terrace
    for s in (-1, 1):
        x = cx + s * 15
        k.fill(x - 3, 1, 51, x + 3, F, 52, STONE)
        for i in range(8):
            for w in range(-2, 3):
                k.fill(x + w, 0, 60 - i, x + w, i, 60 - i, STONE).set(x + w, 1 + i, 60 - i, 'smooth_sandstone_stairs[facing=north]')
            for w in (-3, 3):
                k.fill(x + w, 0, 60 - i, x + w, 2 + i, 60 - i, STONE)
        for z in range(51, 53):
            for w in range(-2, 3):
                k.set(x + w, F, z, STONE)
        for w in (-3, 3):
            k.fill(x + w, F + 1, 51, x + w, F + 1, 52, STONE)
            k.set(x + w, 3, 61, 'lantern').set(x + w, 2, 61, 'cut_sandstone').set(x + w, 1, 61, 'cut_sandstone').set(x + w, 0, 61, STONE)
    # the great stair on the road side
    for i in range(8):
        for x in range(cx - 5, cx + 6):
            k.fill(x, 0, 2 + i, x, i, 2 + i, STONE).set(x, 1 + i, 2 + i, 'smooth_quartz_stairs[facing=south]')
        for x in (cx - 6, cx + 6):
            k.fill(x, 0, 2 + i, x, 2 + i, 2 + i, STONE)
    for x in (cx - 6, cx + 6):
        k.fill(x, 0, 1, x, 3, 1, 'smooth_quartz').set(x, 4, 1, 'lantern')
        k.set(x, F + 2, 10, 'lantern').set(x, F + 1, 10, 'smooth_quartz')
    k.path([(cx, 0), (cx, 2)], 9, {PAVING: 5, 'gravel': 1})

    # -- the house. Its mass first, then the rooms cut out of it
    y0, h = F + 1, 8
    masses = [(8, 12, 28, 48), (60, 12, 80, 48), (28, 12, 60, 28)]
    for x0, z0, x1, z1 in masses:
        k.fill(x0, y0, z0, x1, y0 + h, z1, walls)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    k.set(x, y0, z, 'red_terracotta').set(x, y0 + 1, z, 'red_terracotta').set(x, y0 + 2, z, 'white_concrete')

    def cut(box, base, panels, floor, high=h - 1, ceiling='spruce_planks'):
        x0, z0, x1, z1 = box
        fresco(k, box, y0, high, base, panels)
        k.air(x0, y0, z0, x1, y0 + high - 1, z1).fill(x0, y0 + high, z0, x1, y0 + high, z1, ceiling)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                k.set(x, F, z, floor(x - x0, z - z0, min(x - x0, x1 - x, z - z0, z1 - z)))
        for x in range(x0 + 2, x1, 5):
            k.fill(x, y0 + high - 1, z0, x, y0 + high - 1, z1, 'stripped_dark_oak_log[axis=z]')

    check = lambda a, b2: lambda x, z, e: a if (x + z) % 2 else b2
    frame = lambda a, b2: lambda x, z, e: a if e in (0, 2) else b2
    tiles = lambda x, z, e: BLACK if e == 0 else ('red_concrete' if (x + z) % 4 == 0 else 'yellow_concrete' if (x - z) % 4 == 0 else 'white_concrete')
    red, ochre, green, blue = ('red_terracotta', 'white_concrete'), ('yellow_terracotta', BLACK), ('green_terracotta', 'white_concrete'), ('cyan_terracotta', 'white_concrete')
    cut((34, 13, 54, 26), red, ['red_terracotta', 'yellow_terracotta'], tiles)                                        # the hall
    cut((10, 14, 18, 22), green, ['green_terracotta', 'white_terracotta'], check('white_concrete', 'light_gray_concrete'))       # a bedroom
    cut((21, 14, 31, 25), ochre, ['yellow_terracotta', 'red_terracotta'], lambda x, z, e: 'terracotta')                           # the kitchen
    cut((10, 26, 26, 46), blue, ['light_blue_terracotta', 'white_terracotta'], lambda x, z, e: 'calcite' if (x // 2 + z // 2) % 2 else 'smooth_quartz')   # the bath
    cut((57, 14, 68, 24), ('purple_terracotta', 'white_concrete'), ['red_terracotta', 'black_concrete'], frame(BLACK, 'white_concrete'))                  # the study
    cut((62, 28, 78, 46), red, ['red_terracotta', 'red_terracotta', 'black_concrete'], lambda x, z, e: BLACK if e in (0, 3) else 'red_concrete' if e == 1 else 'white_concrete')  # the dining room

    # the hall: a hole in the roof over a basin
    k.fill(40, F, 16, 48, F, 23, 'smooth_quartz').fill(41, F, 17, 47, F, 22, 'water').fill(41, F - 1, 17, 47, F - 1, 22, 'light_blue_concrete')
    for x in (40, 48):
        for z in (16, 23):
            k.fill(x, y0, z, x, y0 + h - 2, z, 'quartz_pillar[axis=y]').set(x, y0, z, 'smooth_quartz').set(x, y0 + h - 3, z, 'chiseled_quartz_block')
    k.set(44, F, 19, 'smooth_quartz').set(44, y0, 19, 'smooth_quartz').set(44, y0 + 1, 19, 'waxed_copper_block').set(44, y0 + 2, 19, 'candle[candles=1,lit=false]')
    for x in (36, 52):
        for z in (15, 24):
            k.set(x, y0 + h - 3, z, 'lantern[hanging=true]').set(x, y0 + h - 2, z, 'stripped_dark_oak_log[axis=z]')

    def way(x, z, out, w=3, high=5, deep=3):
        for d in range(-1, deep):
            for i in range(-(w // 2), w - w // 2):
                dx, dz = k.way(out, -d, i)
                k.air(x + dx, y0, z + dz, x + dx, y0 + high - 1, z + dz).set(x + dx, F, z + dz, 'smooth_quartz')
    way(cx, 12, 'north', 5, 6, 2)
    for x in (cx - 3, cx + 3):
        k.fill(x, y0, 11, x, y0 + 6, 11, 'quartz_pillar[axis=y]').set(x, y0 + 7, 11, 'chiseled_quartz_block').set(x, y0, 11, 'smooth_quartz')
    k.fill(cx - 4, y0 + 8, 11, cx + 4, y0 + 8, 11, 'smooth_quartz')
    way(cx, 28, 'south', 7, 6, 3)
    way(33, 20, 'east', 3, 5, 3)
    way(19, 18, 'west', 2, 4, 4), way(24, 27, 'south', 2, 4, 3), way(55, 19, 'west', 3, 5, 3)

    # the garden in the middle, columns all round it
    for x in range(29, 60):
        for z in range(29, 50):
            e = min(x - 29, 59 - x)
            k.set(x, F, z, WHITE if (x // 2 + z // 2) % 2 else 'light_gray_concrete')
    k.fill(34, F, 34, 54, F, 46, 'grass_block')
    k.fill(40, F, 37, 48, F, 43, 'smooth_quartz').fill(41, F, 38, 47, F, 42, 'water').fill(41, F - 1, 38, 47, F - 1, 42, 'cyan_terracotta')
    k.set(44, F, 40, 'smooth_quartz').set(44, y0, 40, 'chiseled_quartz_block').set(44, y0 + 1, 40, 'smooth_quartz_slab[type=bottom]')
    cols = [(x, z) for x in range(33, 56, 4) for z in (33, 47)] + [(x, z) for x in (33, 55) for z in range(37, 47, 5)]
    for x, z in cols:
        x = min(x, 55)
        k.fill(x, y0, z, x, y0 + 5, z, 'quartz_pillar[axis=y]').set(x, y0, z, 'red_concrete').set(x, y0 + 1, z, 'red_concrete').set(x, y0 + 6, z, 'chiseled_quartz_block')
    for x0, z0, x1, z1 in ((33, 33, 55, 33), (33, 47, 55, 47), (33, 33, 33, 47), (55, 33, 55, 47)):
        k.fill(x0, y0 + 7, z0, x1, y0 + 7, z1, 'smooth_quartz')
    for x in range(29, 60):
        for z in range(29, 50):
            inner = 34 <= x <= 54 and 34 <= z <= 46
            if not inner:
                d = max(33 - x, x - 55, 33 - z, z - 47)
                k.set(x, y0 + 8 + d // 2, z, 'bricks' if d % 2 else 'brick_slab[type=bottom]')
                if d > 0:
                    k.set(x, y0 + 7 + (d - 1) // 2, z, 'dark_oak_planks')
    for x, z in ((36, 36), (52, 36), (36, 44), (52, 44)):
        k.tree(x, y0, z, h=6, log='oak_log', leaves='flowering_azalea_leaves', r=2, kind='round')
    k.hedge(38, 35, 50, 35, y0, h=1, leaves='azalea_leaves').hedge(38, 45, 50, 45, y0, h=1, leaves='azalea_leaves')
    k.scatter(34, 34, 54, 46, y0, ['poppy', 'azure_bluet', 'lily_of_the_valley', 'short_grass'], 0.35, on=('grass_block',))
    for x, z in ((31, 31), (57, 31), (31, 48), (57, 48)):
        k.set(x, y0, z, 'smooth_quartz').set(x, y0 + 1, z, 'lantern')
    # open to the view on the south: a rail, and in the middle a round place with a roof like half a hat
    for x in range(29, 60):
        if not 39 < x < 49:
            k.set(x, y0, 50, 'smooth_sandstone' if x % 3 == 0 else 'sandstone_wall')
    for x in range(cx - 9, cx + 10):
        for z in range(50, 60):
            r = math.hypot(x - cx, z - 50)
            if r <= 8.4:
                k.fill(x, 0, z, x, F - 1, z, STONE if r > 7.3 else TUFF).set(x, F, z, WHITE if int(r) % 2 else 'red_concrete')
            if 7.3 < r <= 8.4:
                k.set(x, y0, z, 'sandstone_wall')
    for a in (12, 38, 64, 90, 116, 142, 168):
        x, z = cx + 7.6 * math.cos(math.radians(a)), 50 + 7.6 * math.sin(math.radians(a))
        k.fill(x, y0, z, x, y0 + 7, z, 'quartz_pillar[axis=y]').set(x, y0, z, 'smooth_quartz').set(x, y0 + 7, z, 'chiseled_quartz_block')
    for i in range(6):
        r = 8.6 * (1 - i / 6) ** 0.8
        for x in range(cx - 9, cx + 10):
            for z in range(49, 60):
                q = math.hypot(x - cx, z - 49.5)
                if q <= r and (i == 0 or q > r - 2.4 or i == 5):
                    k.set(x, y0 + 8 + i, z, 'smooth_quartz' if i == 0 and q > r - 1.4 else 'bricks' if i else 'light_blue_terracotta')
    k.set(cx, y0 + 7, 53, 'lantern[hanging=true]')
    k.air(cx - 4, y0, 49, cx + 4, y0 + 5, 50)
    k.bench(cx - 4, y0, 56, 'south', 3, 'smooth_quartz_stairs').bench(cx + 2, y0, 56, 'south', 3, 'smooth_quartz_stairs')

    # the dining room: open to the south, couches on three sides of a long table, and the town on its wall
    k.air(64, y0, 47, 76, y0 + 5, 49)
    for x in (64, 68, 72, 76):
        k.fill(x, y0, 48, x, y0 + 5, 48, 'quartz_pillar[axis=y]').set(x, y0, 48, 'smooth_quartz').set(x, y0 + 5, 48, 'chiseled_quartz_block')
    k.fill(62, y0 + h, 28, 78, y0 + h + 5, 30, walls).air(62, y0 + h - 1, 28, 78, y0 + h + 3, 46)
    fresco(k, (62, 28, 78, 46), y0, 12, red, ['red_terracotta', 'red_terracotta', 'black_concrete'])
    for x in range(60, 81):
        for z in range(26, 49):
            if x in (60, 80) or z in (26, 48):
                k.fill(x, y0 + h, z, x, y0 + 12, z, walls)
    for i, row in enumerate(TOWN[2:]):
        for j, ch in enumerate(row[3:20]):
            y = y0 + 12 - i
            if y >= y0 + 1:
                k.set(62 + j, y, 27, PAINT[ch])
    for j in (70, 71):
        for y in (y0 + 5, y0 + 6):
            k.set(j, y, 27, 'packed_mud')
    k.fill(61, y0, 27, 79, y0, 27, BLACK).fill(61, y0 + 1, 27, 61, y0 + 12, 27, BLACK).fill(79, y0 + 1, 27, 79, y0 + 12, 27, BLACK)
    # painted walls are painted right across, so its two ways in are cut last
    k.air(64, y0, 47, 76, y0 + 5, 47).fill(64, F, 47, 76, F, 49, 'smooth_quartz')
    for x in (64, 68, 72, 76):
        k.fill(x, y0, 48, x, y0 + 5, 48, 'quartz_pillar[axis=y]').set(x, y0, 48, 'smooth_quartz').set(x, y0 + 5, 48, 'chiseled_quartz_block')
    way(60, 38, 'west', 3, 5, 3)
    k.fill(68, y0, 33, 72, y0, 42, 'smooth_quartz_slab[type=top]')
    for i, z in enumerate(range(33, 43)):
        k.set(68 + i % 5, y0 + 1, z, ('candle[candles=2,lit=true]', 'flower_pot', 'white_carpet', 'orange_carpet', 'decorated_pot[facing=north]')[i % 5])
        if i % 2 == 0:
            k.set(70, y0 + 1, z, 'candle[candles=3,lit=true]')
    for x, way_ in ((66, 'west'), (74, 'east')):
        for z in range(33, 43, 2):
            k.fill(x, y0, z, x, y0, z + 1, 'red_wool').fill(x + (-1 if way_ == 'west' else 1), y0, z, x + (-1 if way_ == 'west' else 1), y0, z + 1, 'dark_oak_slab[type=top]')
    k.fill(69, y0, 31, 71, y0, 31, 'red_wool')
    for x, z in ((63, 29), (77, 29), (63, 45), (77, 45)):
        k.set(x, y0, z, 'waxed_copper_block').set(x, y0 + 1, z, 'lantern')
    k.fill(63, y0, 38, 63, y0, 41, 'spruce_slab[type=top]').set(63, y0 + 1, 38, 'purple_carpet').set(63, y0 + 1, 39, 'purple_carpet').set(63, y0 + 1, 40, 'purple_carpet').set(63, y0 + 1, 41, 'flower_pot')
    b.note(73, y0, 29, 'The Steward\'s Slate', 'Jars filled. Press cleaned. Fourth room aired. The master sends word from town that he will come out tomorrow to look at the new wine, and that dinner is to be laid for twelve.',
           'There is a row of figs on the sill for the guests. Do not eat the figs. Somebody has had a tile out of the painted street. It is the one with our gate on it.', facing='south')
    b.zone('subject', 73, y0, 29, 73, y0, 29)

    # the bath: a warm pool, a cold one, and a sweating room under a dome
    k.fill(12, F, 29, 18, F, 37, 'smooth_quartz').fill(13, F - 1, 30, 17, F - 1, 36, 'light_blue_concrete').fill(13, F, 30, 17, F, 36, 'water')
    k.fill(21, F, 29, 25, F, 34, 'smooth_quartz').fill(22, F - 1, 30, 24, F - 1, 33, 'cyan_terracotta').fill(22, F, 30, 24, F, 33, 'water')
    dx, dz = 18, 42
    k.air(10, y0 + h - 1, 38, 26, y0 + h - 1, 46)
    k.dome(dx, y0 + h, dz, 8, 'smooth_sandstone', ribs=8, rib='smooth_quartz', eye=1.6, squash=0.8)
    for x in range(8, 29):
        for z in range(33, 49):
            if math.hypot(x - dx, z - dz) > 7.4 and z > 33:
                k.set(x, y0 + h - 1, z, 'smooth_quartz') if 10 <= x <= 26 and 38 <= z <= 46 else None
    for a in range(0, 360, 30):
        x, z = dx + 5.6 * math.cos(math.radians(a)), dz + 3.8 * math.sin(math.radians(a))
        if a % 60 == 0:
            k.set(x, y0, z, 'smooth_quartz_slab[type=top]')
    k.set(dx, y0, dz, 'smooth_quartz').set(dx, y0 + 1, dz, 'lantern')
    for x, z in ((11, 27), (25, 27), (11, 45), (25, 45), (20, 36)):
        k.set(x, y0, z, 'lantern')
    k.fill(10, y0, 39, 10, y0 + 1, 41, 'white_wool').bench(12, y0, 27, 'north', 4, 'smooth_quartz_stairs')
    way(28, 40, 'east', 3, 5, 3)

    # the kitchen, the bedroom and the study
    k.stove(31, y0, 17, 'west').stove(31, y0, 19, 'west', kind='furnace')
    k.fill(31, y0, 14, 31, y0 + 1, 15, 'barrel[facing=up]').fill(22, y0, 14, 25, y0, 14, 'spruce_slab[type=top]').set(22, y0 + 1, 14, 'orange_carpet').set(24, y0 + 1, 14, 'flower_pot').set(21, y0, 24, 'hay_block[axis=y]').set(21, y0, 23, 'barrel[facing=up]').set(21, y0 + 1, 23, 'lantern')
    k.fill(25, y0, 19, 27, y0, 20, 'spruce_slab[type=top]').set(25, y0 + 1, 19, 'candle[candles=2,lit=true]').set(27, y0 + 1, 20, 'melon').set(26, y0 + 1, 19, 'decorated_pot[facing=north]')
    k.set(24, y0 + h - 3, 22, 'lantern[hanging=true]').set(24, y0 + h - 2, 22, 'stripped_dark_oak_log[axis=z]')
    k.bed(12, y0, 15, 'north', 'red', post='spruce_fence').rug(12, 17, 16, 20, y0, 'yellow', 'red').set(17, y0, 15, 'barrel[facing=up]').set(17, y0 + 1, 15, 'lantern').set(11, y0, 21, 'decorated_pot[facing=north]').set(10, y0, 14, 'lantern')
    k.fill(58, y0, 14, 63, y0 + 2, 14, 'bookshelf').fill(60, y0, 18, 62, y0, 18, 'dark_oak_slab[type=top]').chair(61, y0, 17, 'north').set(60, y0 + 1, 18, 'candle[candles=3,lit=true]').set(62, y0 + 1, 18, 'white_carpet').rug(58, 16, 66, 22, y0, 'purple', 'yellow').set(67, y0, 15, 'lantern')
    k.set(60, y0, 18, 'dark_oak_slab[type=top]').set(61, y0, 18, 'dark_oak_slab[type=top]').set(62, y0, 18, 'dark_oak_slab[type=top]').set(61, y0, 17, 'spruce_stairs[facing=north]')

    # -- the tower over the road, one room on the other
    tx, tz = 75, 18
    k.fill(tx - 5, y0, tz - 5, tx + 5, y0 + 27, tz + 5, walls)
    for y in range(y0, y0 + 28):
        for x in range(tx - 5, tx + 6):
            for z in range(tz - 5, tz + 6):
                e = max(abs(x - tx), abs(z - tz))
                if e < 4:
                    k.set(x, y, z, 'air')
                elif e == 4:
                    k.set(x, y, z, 'yellow_terracotta' if (y - y0) % 9 not in (0, 7, 8) else BLACK if (y - y0) % 9 == 0 else 'white_concrete')
                elif abs(x - tx) == abs(z - tz):
                    k.set(x, y, z, 'smooth_quartz')
                elif (y - y0) % 9 == 8:
                    k.set(x, y, z, 'red_terracotta')
    for y in (y0 + 8, y0 + 16, y0 + 26):
        k.fill(tx - 3, y, tz - 3, tx + 3, y, tz + 3, {'spruce_planks': 5, 'dark_oak_planks': 1})
    k.spiral(tx - 1, tz - 1, y0, y0 + 26, 'spruce_slab', 'stripped_dark_oak_log[axis=y]', r=2)
    for y in (y0 + 11, y0 + 20):
        for out, (px, pz) in {'north': (tx, tz - 5), 'east': (tx + 5, tz), 'south': (tx, tz + 5), 'west': (tx - 5, tz)}.items():
            for d in (0, 1):
                qx, qz = k.way(out, -d, 0)
                k.fill(px + qx, y, pz + qz, px + qx, y + 3, pz + qz, 'air' if d else 'iron_bars')
    k.air(tx - 5, y0 + 27, tz - 5, tx + 5, y0 + 33, tz + 5)
    for x in range(tx - 6, tx + 7):
        for z in range(tz - 6, tz + 7):
            if max(abs(x - tx), abs(z - tz)) == 6:
                k.set(x, y0 + 26, z, 'smooth_quartz_slab[type=top]')
            elif max(abs(x - tx), abs(z - tz)) >= 4:
                k.set(x, y0 + 26, z, 'smooth_quartz')
            if max(abs(x - tx), abs(z - tz)) == 5:
                post = (abs(x - tx) in (5, 2)) and (abs(z - tz) in (5, 2))
                k.set(x, y0 + 27, z, 'sandstone_wall' if not post else 'smooth_quartz')
                if post:
                    k.fill(x, y0 + 28, z, x, y0 + 31, z, 'quartz_pillar[axis=y]')
                k.set(x, y0 + 32, z, 'smooth_quartz')
    k.hip(tx - 5, tz - 5, tx + 5, tz + 5, y0 + 33, 'brick_stairs', over=1, end='bricks')
    k.set(tx + 3, y0 + 27, tz + 3, 'lantern').set(tx - 3, y0 + 9, tz + 3, 'lantern').set(tx - 3, y0 + 17, tz + 3, 'lantern').set(tx + 3, y0, tz + 3, 'lantern')
    k.fill(tx + 1, y0 + 9, tz + 3, tx + 3, y0 + 9, tz + 3, 'barrel[facing=up]').bed(tx + 2, y0 + 17, tz + 2, 'south', 'white')
    way(70, 20, 'east', 2, 4, 3)
    k.air(69, y0, 19, 71, y0 + 3, 20)
    k.loot(tx - 3, y0 + 27, tz + 3, 'north')

    # roofs over the wings
    for x0, z0, x1, z1, axis in ((8, 12, 28, 26, 'x'), (28, 12, 60, 28, 'x'), (60, 12, 69, 26, 'z')):
        k.gable(x0, z0, x1, z1, y0 + h + 1, 'brick_stairs', walls, axis=axis, over=1, ridge='brick_slab[type=bottom]')
    k.air(40, y0 + h - 1, 16, 48, y0 + h + 12, 23)
    for x in range(39, 50):
        for z in range(15, 25):
            if x in (39, 49) or z in (15, 24):
                k.fill(x, y0 + h - 1, z, x, y0 + h + 5, z, walls)
    k.gable(60, 26, 80, 48, y0 + 13, 'brick_stairs', walls, axis='x', over=1, ridge='brick_slab[type=bottom]')
    for x in range(8, 29):
        for z in range(27, 49):
            if k.empty(x, y0 + h + 1, z) and math.hypot(x - dx, z - dz) > 8.6:
                k.set(x, y0 + h + 1, z, 'brick_slab[type=bottom]')

    # windows on the outside of the wings
    for z in (18, 30, 34, 44):
        k.window(8, y0 + 3, z, 'west', w=2, h=2, glass='iron_bars')
        k.air(9, y0 + 3, z, 9, y0 + 4, z + 1)
    for z in (32, 37, 42):
        k.window(80, y0 + 3, z, 'east', w=2, h=2, glass='iron_bars')
        k.air(79, y0 + 3, z, 79, y0 + 4, z + 1)
    for x in (14, 24, 62):
        k.window(x, y0 + 3, 12, 'north', w=2, h=2, glass='iron_bars')
        k.air(x, y0 + 3, 13, x + 1, y0 + 4, 13)

    # -- the garden below: a long pool with a fish on its bed, hedges cut to shapes and the rows of the vineyard
    for x in range(26, 63):
        for z in range(61, 70):
            e = min(x - 26, 62 - x, z - 61, 69 - z)
            if ragged(k, x, z, 5, 2.1) >= -3:
                k.set(x, 0, z, 'smooth_quartz' if e == 0 else 'light_blue_concrete')
                if e == 0:
                    k.set(x, 1, z, 'smooth_sandstone_slab[type=bottom]') if x % 6 else k.set(x, 1, z, 'smooth_quartz')
    rows, key = PICTURES['fish']
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in key:
                k.set(38 + i, 0, 62 + j, {'b': BLACK, 'w': 'yellow_concrete', 'k': 'red_concrete'}[ch])
    for x in range(27, 62):
        for z in range(62, 69):
            if k.get(x, 0, z):
                k.set(x, 1, z, 'water')
    for x in (12, 18, 70, 76):
        for i, r in enumerate((1.6, 1.6, 0.6, 1.3, 0.5, 0.9)):
            k.disc(x, 1 + i, 57, r, 'azalea_leaves[persistent=true]')
    for x in range(5, 85, 3):
        for z in (4, 6, 8):
            if abs(x - cx) > 9 and k.get(x, 0, z):
                k.set(x, 0, z, 'rooted_dirt').set(x, 1, z, 'spruce_fence').set(x, 2, z, 'jungle_leaves[persistent=true]')
    for x, z, hh in ((4, 30, 15), (4, 20, 13), (85, 32, 14), (85, 44, 15), (22, 65, 13), (67, 65, 14), (4, 42, 14)):
        cypress(k, x, 1, z, hh)
    for x, z in ((20, 60), (68, 60), (34, 4), (54, 4)):
        k.lamp(x, 1, z, h=3, post='sandstone_wall')
    k.scatter(2, 1, 86, 69, 1, ['short_grass', 'short_grass', 'poppy', 'dandelion', 'azure_bluet'], 0.12, on=('grass_block',))
    return finish(k)


def draw(c):
    threshold(c)
    press(c)
    tombs(c)
    villa(c)
