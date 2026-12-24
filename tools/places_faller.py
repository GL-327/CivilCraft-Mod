"""The six places of the Faller (C2), the end of a street that ran off a cliff, where a man has been falling since 1998 and comes past every four minutes.

Whoever came after him built things to catch him with. The Net Station holds a landing net as big as a house. The Winch House is a windlass whose crew lived in the drum. The
Rope Walk is a coil of the rope they made. The Last Ledge is a hand. The Four Minute Clock says when he is due and the Billy is there in case he has time for tea.
The shelves of this copy are 50 to 68 deep, so everything here is narrow on the ground and goes up.
"""

import math

import numpy as np

import sculpt as s
from places_forms import gear, winding
from places_kilnworld import Potter, finish
from places_local import helix

TAU = math.tau
ROCK = {'cc:cliffrock': 6, 'cobbled_deepslate': 2, 'tuff': 1}
DARK = {'cc:cliffrock': 3, 'deepslate_bricks': 3, 'cobbled_deepslate': 1}
FLAG = {'cc:ledge_flag': 6, 'polished_andesite': 1, 'andesite': 1}
PLANK = {'spruce_planks': 5, 'stripped_spruce_wood': 1, 'dark_oak_planks': 1}
WOOD = {'stripped_spruce_wood': 4, 'spruce_wood': 1}
HOOP = {'stripped_dark_oak_wood': 4, 'dark_oak_wood': 1}
ROPE = 'cc:hawser_weave'
TAR = {'packed_mud': 3, 'brown_terracotta': 1}
LAY = 'brown_terracotta'
CHALK = {'cc:cloud_chalk': 6, 'calcite': 1}
LAMP = 'lantern'
HANG = 'lantern[hanging=true]'
CHAIN = 'iron_chain[axis=y]'

# The hole he leaves in whatever he goes through, seen from above, his head to the north.
MAN = ('...###...',
       '...###...',
       '#...#...#',
       '##.###.##',
       '.#######.',
       '...###...',
       '...###...',
       '..#####..',
       '..##.##..',
       '.##...##.',
       '.##...##.')


def man(x, z):
    return [(x + i - 4, z + j - 5) for j, row in enumerate(MAN) for i, ch in enumerate(row) if ch == '#']


def polar(x, z, turn, r):
    """A cell r blocks from x, z at an angle in turns: 0 is east, a quarter south, a half west and three quarters north."""
    return round(x + r * math.cos(turn * TAU)), round(z + r * math.sin(turn * TAU))


def look(turn, inward=True):
    """The side somebody at that angle looks to when he looks at the middle."""
    return ('west', 'north', 'east', 'south')[round(turn * 4) % 4] if inward else ('east', 'south', 'west', 'north')[round(turn * 4) % 4]


def turn_of(x, z, cx, cz):
    return math.atan2(z - cz, x - cx) / TAU % 1.0


def near(a, b):
    return abs((a - b + 0.5) % 1.0 - 0.5)


def skin(f):
    """A field turned into about the distance from its zero."""
    g = np.gradient(f)
    return f / (np.sqrt(sum(v * v for v in g)) + 1e-6)


def crew_room(k, x, y, z, way):
    """A bunk of two with its lamp: the foot at x, z."""
    dx, dz = k.way(way, 1)
    k.bed(x, y, z, way, 'orange')
    k.set(x, y + 2, z, 'spruce_slab[type=bottom]').set(x + dx, y + 2, z + dz, 'spruce_slab[type=bottom]')
    k.bed(x, y + 3, z, way, 'orange')
    return k


def net_station(c):
    k = Potter(c.build('faller_net_station', (37, 50, 37), 'the catch post: a landing net as big as a house on a mast that turns, built to be quicker than a man who goes past about every four minutes'),
               grain=(3.2, 2.0))
    X, Z, M = 18, 13, 30
    size = k.size

    # The podium the net hangs over, two courses of flag for a foot, rock with piers and a deck on top.
    for x in range(size[0]):
        for z in range(27):
            r, a = math.hypot(x - X, z - Z), turn_of(x, z, X, Z)
            if r > 13.45:
                continue
            pier = near(a * 12 % 1.0, 0.5) < 0.17
            k.set(x, 0, z, FLAG if r > 11 else PLANK)
            if r > 11:
                for y in range(1, 6):
                    if r <= 12.6 or pier or y == 1 or y == 5:
                        k.set(x, y, z, FLAG if pier and r > 12.6 or y in (1, 5) and r > 12.6 else ROCK)
            k.set(x, 6, z, FLAG if r > 12.3 else PLANK)
    # Windows between the piers, deep in the wall, with a lamp behind each.
    for i in range(12):
        a = i / 12
        if i in (3, 9):
            continue
        for w in (-0.012, 0.012):
            for r in (11.2, 12.2, 13.1):
                x, z = polar(X, Z, a + w, r)
                k.fill(x, 2, z, x, 3, z, 'air')
            x, z = polar(X, Z, a + w, 11.9)
            k.fill(x, 2, z, x, 3, z, 'iron_bars')
    # Beams under the deck, from the wall to a ring round the hole.
    for i in range(12):
        a = i / 12 + 1 / 24
        for r in np.arange(6.6, 11.4, 0.5):
            x, z = polar(X, Z, a, r)
            k.set(x, 5, z, 'stripped_spruce_wood')
    for x, z in s.circle(X, Z, 6.6):
        k.set(x, 5, z, 'stripped_spruce_wood')
    for i in (0, 2, 4, 6, 8, 10):
        x, z = polar(X, Z, i / 12 + 1 / 24, 6.6)
        k.fill(x, 1, z, x, 4, z, 'stripped_spruce_log[axis=y]')
        k.set(*polar(X, Z, i / 12 + 1 / 24, 8.6)[:1], 4, polar(X, Z, i / 12 + 1 / 24, 8.6)[1], HANG)

    # The way in on the ground, three wide in the north, and the arch over it.
    k.air(X - 1, 1, 0, X + 1, 3, 3)
    for side in (-2, 2):
        k.fill(X + side, 1, 0, X + side, 4, 1, 'polished_deepslate')
        k.set(X + side, 5, 0, LAMP)
    k.fill(X - 2, 4, 0, X + 2, 4, 1, 'polished_deepslate')
    k.set(X - 1, 3, 0, 'deepslate_brick_stairs[facing=west,half=top]').set(X + 1, 3, 0, 'deepslate_brick_stairs[facing=east,half=top]')

    # The two stairs to the deck, each up to a bastion on the podium's shoulder.
    for x0, x1, lo in ((2, 6, 2), (30, 34, 32)):
        for x in range(x0, x1 + 1):
            for z in range(14, 21):
                if k.empty(x, 3, z) and k.empty(x, 6, z):
                    edge = x in (2, 34) or z in (14, 20)
                    k.fill(x, 0, z, x, 5, z, ROCK if not edge else DARK).set(x, 6, z, FLAG)
        k.flight(lo, 1, 26, 'north', 6, 3, 'deepslate_brick_stairs', under=ROCK, rail=None)
        side = x0 - 1 if x0 < 10 else x1 + 1
        for i in range(6):
            for w in (lo - 1, lo + 3):
                k.fill(w, 0, 26 - i, w, 1 + i, 26 - i, DARK).set(w, 2 + i, 26 - i, 'spruce_fence')
        k.fill(min(x0, side), 0, 27, max(x1, side) - (2 if x0 < 10 else 0), 0, 28, FLAG)
        for z in range(14, 20):
            k.set(2 if x0 < 10 else 34, 7, z, 'spruce_fence')
        k.set(3 if x0 < 10 else 33, 7, 14, 'spruce_fence').set(2 if x0 < 10 else 34, 8, 14, LAMP).set(4 if x0 < 10 else 32, 7, 14, 'spruce_fence')
    # The rail of the deck, open where the stairs come up and where the mast house stands.
    for x, z in s.circle(X, Z, 13):
        a = turn_of(x, z, X, Z)
        if near(a, 0.25) < 0.085 or (z in range(15, 21)) or k.get(x, 6, z) in (None, 'air'):
            continue
        k.soft(x, 7, z, 'spruce_fence')
        if near(a * 12 % 1.0, 0.5) < 0.05:
            k.set(x, 7, z, 'stripped_spruce_log[axis=y]').set(x, 8, z, LAMP)

    # The mast house: rock below, boards above, and a flat roof one can stand on.
    for x in range(X - 7, X + 8):
        for z in range(M - 7, size[2]):
            r, a = math.hypot(x - X, z - M), turn_of(x, z, X, M)
            if r > 6.9:
                continue
            pier = near(a * 8 % 1.0, 0.5) < 0.16
            k.set(x, 0, z, FLAG)
            for y in range(1, 13):
                if r <= 5:
                    if y == 6:
                        k.set(x, 6, z, PLANK)
                    else:
                        k.set(x, y, z, 'air')
                elif r <= 6.2 or pier and r <= 6.9 or y in (6, 12):
                    k.set(x, y, z, FLAG if y in (6, 12) and r > 6.2 else 'spruce_log[axis=y]' if pier and y > 6 else ROCK if y < 6 else PLANK)
            k.set(x, 13, z, 'spruce_slab[type=bottom]' if r > 6.2 else PLANK)
    for x, z in s.circle(X, M, 6.2):
        k.set(x, 13, z, 'stripped_spruce_wood').soft(x, 14, z, 'spruce_fence')
    for i in range(4):
        x, z = polar(X, M, i / 4 + 1 / 8, 6.2)
        k.set(x, 14, z, 'stripped_spruce_wood').set(x, 15, z, LAMP)
    # Doors: under the deck, on to the deck, and out to the yard behind.
    k.air(X - 1, 1, 22, X + 1, 3, 25).air(X - 1, 7, 23, X + 1, 9, 25).air(X - 1, 1, 34, X + 1, 3, 36)
    k.fill(X - 1, 0, 34, X + 1, 0, 36, FLAG)
    k.fill(X - 1, 4, 36, X + 1, 4, 36, 'polished_deepslate')
    k.fill(X - 1, 10, 24, X + 1, 10, 24, 'stripped_spruce_wood')
    for i in (0, 4):
        for y in (3, 9):
            for w in (-0.03, 0.03):
                for r in (5.2, 6, 6.8):
                    x, z = polar(X, M, i / 8 + w, r)
                    k.set(x, y, z, 'air')
                x, z = polar(X, M, i / 8 + w, 6)
                k.set(x, y, z, 'glass_pane')

    # The mast. Three by three to the hoop, then a cross, with a lashing every few blocks.
    for y in range(1, 48):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if y > 33 and dx and dz:
                    continue
                k.set(X + dx, y, M + dz, ROPE if y in (11, 12, 20, 21, 27, 31, 32, 39, 40) else 'stripped_spruce_log[axis=y]')
    # What turns it: a crown wheel in the ground floor with six bars to push, and the ring worn into the flags.
    k.disc(X, 1, M, 2.4, 'polished_deepslate', inner=1.6)
    for i in range(6):
        for r in (2, 3, 4):
            x, z = polar(X, M, i / 6 + 1 / 12, r)
            k.set(x, 2, z, 'spruce_log[axis=x]' if i in (0, 2, 3, 5) and False else 'stripped_spruce_wood' if r < 3.5 else 'spruce_fence')
    k.disc(X, 3, M, 2.3, 'spruce_trapdoor[half=bottom]', inner=1.6)
    # The stair round the mast: from the deck to the hoop, and from the hoop to the nest.
    helix(k, X, M, 2.2, 4.2, 7, 31, 'spruce_slab', turn=0.25, per=8, rail='spruce_fence')

    # The handle and the hoop, bound with rope, and the boards on top that let you walk all the way round.
    k.fill(X - 1, 28, 24, X + 1, 29, 28, 'stripped_spruce_log[axis=z]')
    k.fill(X - 1, 30, 24, X + 1, 30, 28, PLANK)
    k.fill(X - 1, 28, 26, X + 1, 29, 26, ROPE)
    P = s.space(4, 26, 0, 32, 31, 27)
    ring = s.hoop(P, (X, 28.6, Z), (0, 1, 0), 11.7, 1.7)

    def bound(x, y, z):
        a = turn_of(x, z, X, Z) * 16 % 1.0
        return ROPE if a < 0.32 else HOOP
    s.put(k, P, s.both(ring, P[1] - 29.5), bound)
    for x in range(size[0]):
        for z in range(27):
            r = math.hypot(x - X, z - Z)
            if 10.4 <= r <= 12.95:
                k.set(x, 30, z, PLANK).air(x, 31, z, x, 33, z)
    for x, z in s.circle(X, Z, 12.9):
        if near(turn_of(x, z, X, Z), 0.25) > 0.03:
            k.soft(x, 31, z, 'spruce_fence')
    for x, z in s.circle(X, Z, 10.4):
        a = turn_of(x, z, X, Z)
        if near(a, 0.75) > 0.04:
            k.soft(x, 31, z, 'spruce_fence')
    for i in range(8):
        x, z = polar(X, Z, i / 8 + 1 / 16, 12.9)
        k.set(x, 31, z, 'stripped_spruce_log[axis=y]').set(x, 32, z, LAMP)

    # The net: two sets of ropes that wind down against each other, a knot where they cross, and its bottom drawn so thick that it shows where he went out.
    P = s.space(4, 8, 0, 32, 29, 27)
    rad = np.sqrt((P[0] - X) ** 2 + (P[2] - Z) ** 2)
    deep = np.maximum(28.5 - P[1], 0)
    d = skin((((rad / 11.3) ** 2.7 + (deep / 17.6) ** 2.7) ** (1 / 2.7) - 1) * 12)
    turn = np.arctan2(P[2] - Z, P[0] - X) / TAU
    fall = np.arctan2(deep / 17.6, rad / 11.3) / (math.pi / 2)
    hole = set(man(X, Z))
    for i, j, m in np.argwhere(np.abs(d) <= 0.62):
        x, y, z = int(i) + 4, int(j) + 8, int(m)
        r, t, f = float(rad[i, j, m]), float(turn[i, j, m]), float(fall[i, j, m])
        if (x, z) in hole and y < 14:
            continue
        wide = 10 / (TAU * max(r, 1.5)) * 1.1
        one, two = (t * 10 + f * 3.7) % 1.0 < wide, (t * 10 - f * 3.7) % 1.0 < wide
        if y < 12:
            continue
        if one and two:
            k.soft(x, y, z, 'stripped_dark_oak_wood')
        elif one or two:
            k.soft(x, y, z, ROPE)
        elif k.rng.random() < 0.05:
            k.soft(x, y, z, 'cobweb')
    # The bottom of it, drawn tight, with the hole he left and its frayed edge.
    for x in range(X - 9, X + 10):
        for z in range(Z - 9, Z + 10):
            r = math.hypot(x - X, z - Z)
            if r <= 8.6 and (x, z) not in hole:
                edge = any((x + a, z + b) in hole for a in (-1, 0, 1) for b in (-1, 0, 1))
                k.set(x, 12 if r > 7.4 else 11, z, 'stripped_dark_oak_wood' if edge else ROPE)
    for x, z in hole:
        k.set(x, 6, z, 'air').set(x, 5, z, 'air').set(x, 0, z, 'black_concrete')
    # Lamps at the corners of his hole, and the target they had painted for him, which he missed.
    for x, z in ((X - 6, Z - 7), (X + 3, Z - 8), (X - 6, Z + 7), (X + 6, Z + 7)):
        k.set(x, 7, z, 'spruce_fence').set(x, 8, z, LAMP)
    for r, block in ((3.6, 'white_concrete'), (2.6, 'orange_concrete'), (1.6, 'white_concrete'), (0.6, 'orange_concrete')):
        for x in range(X + 4, X + 13):
            for z in range(Z - 10, Z):
                if math.hypot(x - X - 7.5, z - Z + 6) <= r and k.get(x, 6, z) not in (None, 'air'):
                    k.set(x, 6, z, block)

    # The stays: from the head of the mast to the far rim, and back to the yard.
    for to in ((X, 31, 1), (X - 11, 31, Z - 3), (X + 11, 31, Z - 3)):
        s.thread(k, [(X, 47, M - 1), to], ROPE)
    for side in (-1, 1):
        s.thread(k, [(X + side, 47, M + 1), (X + side * 14, 1, 34)], ROPE)
        k.fill(X + side * 14 - 1, 0, 33, X + side * 14 + 1, 0, 35, FLAG).set(X + side * 14, 1, 34, 'polished_deepslate').set(X + side * 14, 1, 35, 'polished_deepslate_wall')

    # The nest, a tub on the head of the mast, with its bell and its hat.
    for x in range(X - 6, X + 7):
        for z in range(M - 6, size[2]):
            r, a = math.hypot(x - X, z - M), turn_of(x, z, X, M)
            if r > 5.4:
                continue
            if r > 1.5:
                k.set(x, 42, z, PLANK)
            if r > 4.5:
                k.set(x, 43, z, ROPE).set(x, 44, z, 'stripped_spruce_wood' if int(a * 24) % 2 else 'spruce_planks')
                k.set(x, 41, z, 'spruce_stairs[facing=%s,half=top]' % look(a))
                k.set(x, 42, z, ROPE)
    k.set(X, 48, M, 'stripped_spruce_log[axis=y]').set(X, 49, M, LAMP)
    for i in range(4):
        x, z = polar(X, M, i / 4 + 1 / 8, 4.6)
        k.fill(x, 45, z, x, 46, z, 'spruce_fence')
    for y, r, inner in ((47, 5.8, 4.4), (47, 4.4, 2.9), (48, 3.2, 1.5), (49, 1.5, 0.5)):
        k.disc(X, y, M, r, 'white_wool' if r > 5 else 'orange_wool', inner=inner)
    helix(k, X, M, 2.2, 4.2, 31, 43, 'spruce_slab', turn=0.25, per=8, rail='spruce_fence')
    k.set(X - 3, 46, M, 'bell[attachment=ceiling,facing=north]')
    return k, X, Z, M


def net_station_inside(k, X, Z, M):
    # Under the deck. He went through the table while they ate, so half of it stands on each side of him.
    k.fill(X - 6, 1, Z - 2, X - 5, 1, Z + 3, 'spruce_slab[type=top]').fill(X + 5, 1, Z - 2, X + 6, 1, Z + 3, 'spruce_slab[type=top]')
    for z in (Z - 2, Z + 3):
        k.set(X - 4, 1, z, 'spruce_slab[type=top]').set(X + 4, 1, z, 'spruce_slab[type=top]')
    for z, a, b in ((Z - 1, 'candle[candles=2,lit=true]', 'flower_pot'), (Z + 1, 'decorated_pot', 'cake'), (Z + 2, 'flower_pot', 'candle[candles=3,lit=true]')):
        k.set(X - 5, 2, z, a).set(X + 5, 2, z, b)
    for z in (Z - 2, Z, Z + 2):
        k.chair(X - 7, 1, z, 'east').chair(X + 7, 1, z, 'west')
    # Three bunks for two along the west, the sea chest of each at its foot.
    for turn, way in ((0.44, 'west'), (0.5, 'west'), (0.56, 'west')):
        x, z = polar(X, Z, turn, 9.6)
        crew_room(k, x + 1, 1, z, way)
        k.set(x + 2, 1, z, 'barrel[facing=east]')
    # The kitchen in the east.
    for i, z in enumerate(range(Z - 3, Z + 4)):
        x = X + 10
        if not k.empty(x, 1, z):
            x = X + 9
        k.set(x, 1, z, ('barrel[facing=up]', 'smoker[facing=west,lit=true]', 'cauldron', 'furnace[facing=west]', 'spruce_slab[type=top]', 'spruce_slab[type=top]', 'barrel[facing=up]')[i])
    k.set(X + 10, 2, Z + 1, 'flower_pot').set(X + 10, 2, Z - 3, 'decorated_pot')
    # The tally in the north east, in fives, and the old nets in the north west.
    for i, turn in enumerate(np.arange(0.84, 0.925, 0.0125)):
        x, z = polar(X, Z, turn, 11)
        k.fill(x, 1, z, x, 4, z, 'black_concrete')
        if i % 2 == 0:
            k.fill(x, 2, z, x, 3, z, 'white_concrete')
    for i, turn in enumerate((0.58, 0.61, 0.64, 0.67, 0.7)):
        x, z = polar(X, Z, turn, 10)
        k.fill(x, 1, z, x, 1 + (i * 7) % 3, z, 'hay_block[axis=x]' if i % 2 else ROPE)
    k.set(*polar(X, Z, 0.66, 9)[:1], 1, polar(X, Z, 0.66, 9)[1], 'loom[facing=south]')
    # Desk of the catch book and the spare suit that is kept for him.
    x, z = polar(X, Z, 0.36, 9)
    k.set(x, 1, z, 'cartography_table').set(x + 1, 1, z, 'spruce_slab[type=top]').set(x + 1, 2, z, 'candle[candles=1,lit=true]').chair(x + 1, 1, z - 1, 'south')
    x, z = polar(X, Z, 0.14, 9)
    k.stand(x, 1, z, yaw=135, look='belayer')
    k.loot(*polar(X, Z, 0.3, 9)[:1], 1, polar(X, Z, 0.3, 9)[1], 'west', kind='barrel')
    k.note(X + 3, 7, Z - 7, 'Catch Book', 'Day 1. Caught him. The net held and so did he. He thanked it and asked which way was down.\nDay 1. We said down. He said that was what he had thought.',
           'Catch 14. We have stopped asking if he is all right. He says he is. He says sorry about the net.\nThe net is the fourth we have strung. The first three were fine. They were in the wrong place, which was every place he was not.',
           'Catch 15. He went out through the bottom of the fourth net, the deck, the supper and the floor.\nHe said sorry four times. We counted. The hole in the floor is filled in now. It seemed rude to leave it open.', facing='south')
    # On the deck: a bench to look up from, a net being mended, the boat hook.
    k.bench(X - 9, 7, Z - 4, 'east', 3).bench(X + 9, 7, Z + 4, 'west', 3)
    k.set(X - 9, 7, Z + 4, 'loom[facing=east]').set(X - 9, 7, Z + 5, ROPE).set(X - 10, 7, Z + 3, 'barrel[facing=up]').set(X - 10, 8, Z + 3, LAMP)
    k.fill(X + 10, 7, Z - 1, X + 11, 7, Z, 'hay_block[axis=z]').set(X + 11, 8, Z, 'hay_block[axis=z]')
    # In the mast house by the stair: lockers.
    for turn in (0.02, 0.47, 0.53):
        x, z = polar(X, M, turn, 4.9)
        k.soft(x, 7, z, 'barrel[facing=up]')
    k.set(X - 4, 3, M - 2, 'spruce_fence').set(X - 4, 4, M - 2, 'spruce_fence').set(X + 4, 5, M, HANG).set(X - 4, 5, M, HANG).set(X, 5, M + 4, HANG)
    # The nest: the watch, the bell, the last chest.
    k.loot(X + 3, 41, M - 1, 'west')
    k.set(X + 3, 43, M + 1, 'barrel[facing=up]').set(X + 3, 44, M + 1, 'candle[candles=2,lit=true]')
    k.note(X - 2, 43, M - 3, 'Spotter\'s Log', 'You see the boots first. Then you hear the word sorry. Then you ring the bell. By then it is no use, but it is polite.',
           'He is due every four minutes. We have pushed the mast round for him 112 thousand times. He has been on the other side of it 112 thousand times less fifteen.', facing='south')
    # The yard: coils, crates and the first three nets, folded.
    for x, z in ((6, 31), (30, 30)):
        for y, r in ((1, 2.4), (2, 1.8)):
            k.disc(x, y, z, r, ROPE)
        k.set(x, 3, z, 'stripped_spruce_wood').set(x, 4, z, LAMP)
        k.disc(x, 0, z, 2.6, FLAG)
    k.crates(26, 1, 33, n=5)
    k.path([(X, 36), (X, 34)], 3, FLAG)
    k.path([(3, 28), (8, 32), (14, 34), (X, 35)], 2, {'cc:ledge_flag': 3, 'gravel': 2, 'cc:cliffrock': 1})
    k.path([(33, 28), (28, 32), (22, 34), (X, 35)], 2, {'cc:ledge_flag': 3, 'gravel': 2, 'cc:cliffrock': 1})
    finish(k)


def station(c):
    net_station_inside(*net_station(c))


def winch_house(c):
    k = Potter(c.build('faller_winch_house', (37, 50, 36), 'the windlass on the ledge: a drum so big that its crew lived inside it, until it stopped half a turn out with their beds on the ceiling'), grain=(3.0, 2.0))
    X, Y, Z = 18, 16, 13
    size = k.size

    # The drum lies on its side. Rope on the outside, boards, and a hollow one can live in.
    P = s.space(5, 3, 0, 31, 29, 26)
    rad = np.sqrt((P[1] - Y) ** 2 + (P[2] - Z) ** 2)
    for i, j, m in np.argwhere((rad <= 9.6) & (P[0] >= 9) & (P[0] <= 27)):
        x, y, z = int(i) + 5, int(j) + 3, int(m)
        r = float(rad[i, j, m])
        lay = (x + turn_of(y, z, Y, Z)) % 3
        if r <= 7.5:
            k.set(x, y, z, 'air')
        elif r <= 8.5:
            k.set(x, y, z, PLANK)
        elif lay >= 1 or r <= 9.05:
            k.set(x, y, z, ROPE if lay >= 1 else TAR)
    # Its two cheeks: a rim, eight spokes that stand proud, boards between them and a round window in each.
    for side, x0 in ((-1, 8), (1, 28)):
        for i, j, m in np.argwhere(rad[0] [None] <= 11.6):
            y, z = int(j) + 3, int(m)
            r, a = float(rad[0, j, m]), turn_of(z, y, Z, Y)
            spoke = near((a + 1 / 16) * 8 % 1.0, 0) < 0.10 * 6 / max(2.5, r)
            k.set(x0, y, z, 'dark_oak_wood' if r > 10.4 else 'dark_oak_planks')
            if r > 10.4 or spoke or r < 2.6:
                k.set(x0 + side, y, z, 'dark_oak_wood' if r > 10.4 else 'stripped_dark_oak_wood')
        for i in range(8):
            a = i / 8
            z, y = Z + 5.2 * math.cos(a * TAU), Y + 5.2 * math.sin(a * TAU)
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if abs(dy) + abs(dz) < 2:
                        k.set(x0, round(y) + dy, round(z) + dz, 'orange_stained_glass' if not (dy or dz) else 'glass')
    # The axle, its bearings and two trestles on stone feet.
    for x in list(range(1, 9)) + list(range(28, 36)):
        for y in range(Y - 1, Y + 2):
            for z in range(Z - 1, Z + 2):
                if abs(y - Y) + abs(z - Z) < 2:
                    k.set(x, y, z, 'polished_deepslate' if x in (4, 5, 6, 30, 31, 32) else 'stripped_dark_oak_log[axis=x]')
    for x in (5, 31):
        for lo in (2, 24):
            P2 = s.span([(x, 0, lo), (x, Y, Z)], 3, size)
            s.put(k, P2, s.both(s.box(P2, (x, Y / 2, Z), (1.2, Y / 2 + 0.6, 14)), s.limb(P2, (x, 0, lo), (x, Y, Z + (1 if lo > Z else -1)), 1.35)), WOOD, soft=True)
            k.fill(x - 2, 0, lo - 2 if lo > 5 else 0, x + 2, 1, lo + 2 if lo < 20 else lo + 1, ROCK)
            k.fill(x - 1, 2, lo - 1, x + 1, 2, lo + 1, FLAG)
        k.fill(x, 6, 5, x, 7, 21, 'stripped_spruce_log[axis=z]')
        for z in (6, 20):
            k.fill(x - 1, 6, z, x + 1, 7, z, ROPE)
        k.ball(x, Y, Z, 2.3, 'polished_deepslate').set(x, Y + 3, Z, LAMP)
    # A crank at each end, half a turn apart, as high as a tree.
    for x, way in ((2, -1), (34, 1)):
        k.fill(x - 0, min(Y, Y + way * 9), Z - 1, x, max(Y, Y + way * 9), Z + 1, 'dark_oak_planks')
        k.fill(x, min(Y + way, Y + way * 9), Z, x, max(Y + way, Y + way * 9), Z, 'iron_block')
        k.fill(0 if x < 9 else x, Y + way * 9, Z - 1, x if x < 9 else 36, Y + way * 9 + 1, Z, ROPE)
        k.fill(x - 1, Y - 1, Z - 1, x + 1, Y + 1, Z + 1, 'polished_deepslate')

    # The head frame: four legs from the corners of the yard to a deck over the edge, braced twice.
    top = 36
    legs = {(-1, -1): ((1, 0, 2), (13, top, 23)), (1, -1): ((35, 0, 2), (23, top, 23)), (-1, 1): ((7, 0, 34), (13, top, 33)), (1, 1): ((29, 0, 34), (23, top, 33))}

    def at(leg, y):
        a, b = legs[leg]
        t = y / top
        return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    for leg, (a, b) in legs.items():
        P2 = s.span([a, b], 3, size)
        s.put(k, P2, s.limb(P2, a, b, 1.25), WOOD)
        k.fill(max(0, a[0] - 2), 0, max(0, a[2] - 2), min(36, a[0] + 2), 1, min(35, a[2] + 2), ROCK)
        for y in (9, 18, 27):
            p = at(leg, y)
            P2 = s.span([p, at(leg, y + 1.6)], 3, size)
            s.put(k, P2, s.limb(P2, p, at(leg, y + 1.6), 1.7), ROPE)
    for y in (28, 32):
        for a, b in (((-1, 1), (1, 1)), ((-1, -1), (1, -1)), ((-1, -1), (-1, 1)), ((1, -1), (1, 1))):
            k.line(tuple(round(v) for v in at(a, y)), tuple(round(v) for v in at(b, y)), 'stripped_spruce_wood')
    for a, b in (((-1, 1), (1, 1)),):
        s.thread(k, [at(a, 14), at(b, 27)], 'stripped_spruce_wood')
        s.thread(k, [at(b, 14), at(a, 27)], 'stripped_spruce_wood')
    for x in range(10, 27):
        for z in range(20, size[2]):
            if (x, z) in ((10, 20), (26, 20), (10, 35), (26, 35)):
                continue
            k.set(x, top + 1, z, PLANK if x not in (10, 26) and z not in (20, 35) else 'stripped_spruce_wood')
            if x in (10, 26) or z in (20, 35):
                k.set(x, top + 2, z, 'spruce_fence')
            if (x - 10) % 4 == 0:
                k.set(x, top, z, 'stripped_spruce_log[axis=z]')
    for x, z in ((10, 21), (26, 21), (10, 34), (26, 34)):
        k.set(x, top + 2, z, 'stripped_spruce_wood').set(x, top + 3, z, LAMP)
    # The wheel over the edge, on two bearings, with the rope up from the drum, over it and down to the cage.
    W = (X, top + 6, 27)
    for x in (X - 2, X + 2):
        for dz in (-3, 3):
            s.thread(k, [(x, top + 2, W[2] + dz), (x, W[1], W[2])], 'stripped_dark_oak_wood', soft=False)
        k.set(x, W[1], W[2], 'polished_deepslate')
    k.fill(X - 3, W[1], W[2], X + 3, W[1], W[2], 'polished_deepslate')
    k.wheel(X, W[1], W[2], 4.6, 'x', 'dark_oak_wood', 'stripped_dark_oak_wood', hub='polished_deepslate')
    line = [(X, Y + 9, Z)] + [(X, W[1] + 5.4 * math.sin(a), W[2] - 5.4 * math.cos(a)) for a in np.linspace(0.6, math.pi, 12)] + [(X, 28, W[2] + 5.2)]
    P2 = s.span(line, 2, size)
    d, along, _ = s.along(P2, line)
    s.put(k, P2, d - 0.9, lambda x, y, z: ROPE if int(along[x - int(P2[0][0, 0, 0]), y - int(P2[1][0, 0, 0]), z - int(P2[2][0, 0, 0])] / 2.2) % 2 else TAR)
    return k, X, Y, Z, top


def winch_house_inside(k, X, Y, Z, top):
    # What is under foot now is the old ceiling: new boards on the round of the drum, and a gallery along the north.
    lo, up = Y - 6, Y
    for x in range(9, 28):
        for z in range(Z - 7, Z + 8):
            for y in (lo, up, Y + 6):
                if math.hypot(y - Y, z - Z) <= 7.5:
                    if y == up and (z > Z - 1 and x < 23 or z > Z + 3):
                        continue
                    k.set(x, y, z, PLANK if y != Y + 6 else 'orange_wool' if 12 <= x <= 20 and abs(z - Z) <= 2 and not (x in (12, 20) or abs(z - Z) == 2) else 'red_wool' if 12 <= x <= 20 and abs(z - Z) <= 2 else PLANK)
    # Ribs of the drum.
    for x in (9, 15, 21, 27):
        for y in range(lo + 1, Y + 8):
            for z in range(Z - 8, Z + 9):
                r = math.hypot(y - Y, z - Z)
                if 6.5 < r <= 7.5 and k.get(x, y, z) in (None, 'air'):
                    k.set(x, y, z, 'stripped_spruce_wood')
    # The room they had, still on the ceiling: rug, table, chairs, two made beds, a shelf and a stove.
    c = Y + 5
    k.set(15, c, Z, 'spruce_fence').set(17, c, Z, 'spruce_fence').fill(14, c - 1, Z - 1, 18, c - 1, Z + 1, 'spruce_slab[type=top]')
    for x in (14, 16, 18):
        k.set(x, c, Z - 2, 'spruce_stairs[facing=north,half=top]').set(x, c, Z + 2, 'spruce_stairs[facing=south,half=top]')
    for x in (10, 12):
        k.set(x, c, Z - 2, 'white_wool').set(x, c, Z - 1, 'orange_wool').set(x, c, Z, 'orange_wool')
    k.fill(24, c - 1, Z - 1, 26, c, Z - 1, 'bookshelf').set(26, c, Z + 1, 'smoker[facing=west,lit=false]').set(24, c, Z + 2, 'barrel[facing=down]')
    # Up here lives nobody: the lamps they hung since, from what was the floor.
    for x in (11, 20, 25):
        k.fill(x, c - 1, Z + 3 if x != 25 else Z + 1, x, c, Z + 3 if x != 25 else Z + 1, CHAIN).set(x, c - 2, Z + 3 if x != 25 else Z + 1, HANG)
    # Below, where they live now: a stair to the gallery, a table on two barrels, hammocks, a stove that has to stand on its side of the room.
    k.flight(17, lo + 1, Z + 1, 'east', 6, 2, 'spruce_stairs')
    for x in range(9, 23):
        if k.get(x, up, Z - 1) not in (None, 'air') and k.get(x, up + 1, Z - 1) in (None, 'air'):
            k.set(x, up + 1, Z - 1, 'spruce_fence')
    for x in (23, 24, 25, 26):
        if k.get(x, up + 1, Z + 3) in (None, 'air'):
            k.set(x, up + 1, Z + 3, 'spruce_fence')
    k.set(22, up + 1, Z, 'spruce_fence').set(22, up + 1, Z - 1, 'spruce_fence')
    k.set(14, lo + 1, Z - 1, 'barrel[facing=up]').set(16, lo + 1, Z - 1, 'barrel[facing=up]')
    k.fill(13, lo + 2, Z - 1, 17, lo + 2, Z - 1, 'spruce_slab[type=bottom]').set(14, lo + 3, Z - 1, 'candle[candles=3,lit=true]').set(16, lo + 3, Z - 1, 'flower_pot')
    k.chair(13, lo + 1, Z - 2, 'south').chair(15, lo + 1, Z - 2, 'south').chair(17, lo + 1, Z - 2, 'south')
    for x in (20, 24):
        k.set(x, lo + 2, Z - 4, 'orange_wool').set(x + 1, lo + 1, Z - 4, 'white_wool_slab[type=top]').set(x + 2, lo + 2, Z - 4, 'orange_wool')
    k.set(26, lo + 1, Z, 'smoker[facing=west,lit=true]').set(26, lo + 1, Z + 1, 'barrel[facing=up]').set(26, lo + 1, Z - 1, 'cauldron').set(26, lo + 2, Z + 1, LAMP)
    k.fill(9, lo + 1, Z - 3, 9, lo + 2, Z - 2, 'barrel[facing=east]').set(9, lo + 1, Z - 1, 'cartography_table').set(9, lo + 1, Z + 3, ROPE)
    k.loot(26, lo + 1, Z + 3, 'west', kind='barrel')
    k.set(20, up - 1, Z - 2, HANG).set(12, up - 1, Z - 2, HANG)
    k.note(12, lo + 1, Z + 1, 'Winch Rota', 'Two turns up. One turn down. Never on the quarter hour: he comes past about then. Somebody has worked out it is a little under four minutes. The handle is worn on that side.',
           'The drum stopped half a turn out while we slept in it. Nobody was hurt. The beds are on the ceiling and so is the front door. We have hung hammocks. The rug was always good to look at.',
           'The cage is the last thing we hoisted. It does not come down and it does not go up. It has our dinner in it.', facing='south')
    # The gallery: the drawing table under the round window, and the ladder that was the hall floor, up to what was the front step.
    k.desk(12, up + 1, Z - 4, 'south', w=3, wood='spruce', things=('candle[candles=2,lit=true]', 'decorated_pot', 'flower_pot'))
    k.shelves(19, up + 1, Z - 5, 'south', 3, 2)
    k.stand(9, up + 1, Z - 2, yaw=270, look='belayer')
    for y in range(up + 1, Y + 11):
        k.set(27, y, Z, 'ladder[facing=west]')
        for z in (Z - 1, Z + 1):
            if y > Y + 6:
                k.soft(27, y, z, 'spruce_planks')
    # The front step on top of the drum, with the mat and the letter box, and a gangway along the rope.
    for x in range(9, 28):
        for z in (Z - 1, Z, Z + 1):
            if (x, z) != (27, Z):
                k.set(x, Y + 10, z, PLANK).soft(x, Y + 9, z, 'spruce_planks')
        if x not in (20, 21):
            k.soft(x, Y + 11, Z + 1, 'spruce_fence')
        k.soft(x, Y + 11, Z - 1, 'spruce_fence')
    k.set(26, Y + 11, Z, 'orange_carpet').set(9, Y + 11, Z, 'barrel[facing=east]').set(9, Y + 12, Z, LAMP)
    s.stair(k, 21, Y + 11, Z + 2, 'south', 11, 2, 'spruce_stairs')
    k.air(20, top + 1, Z + 8, 21, top + 1, Z + 12)
    for z in range(20, 26):
        k.soft(22, top + 2, z, 'spruce_fence')
    # The cage, all the way up, with the last load.
    zc = 32
    for x in range(16, 21):
        for z in range(zc - 2, zc + 3):
            edge = x in (16, 20) or z in (zc - 2, zc + 2)
            post = x in (16, 20) and z in (zc - 2, zc + 2)
            k.set(x, 20, z, 'polished_deepslate' if edge else PLANK)
            if edge:
                k.fill(x, 21, z, x, 25, z, 'stripped_dark_oak_log[axis=y]' if post else 'iron_bars')
            k.set(x, 26, z, 'polished_deepslate' if edge else 'dark_oak_planks')
            if not edge:
                k.set(x, 27, z, 'dark_oak_slab[type=bottom]')
    k.fill(X, 21, zc, X, 30, zc, ROPE).air(X + 1, 21, zc, X + 1, top + 3, zc)
    for y in range(21, top + 2):
        k.set(X + 1, y, zc, 'ladder[facing=east]')
    k.loot(17, 21, zc + 1, 'north').set(19, 21, zc + 1, 'barrel[facing=up]').set(19, 22, zc + 1, 'cake').set(17, 25, zc - 1, HANG)
    k.set(X, 19, zc, CHAIN).set(X, 18, zc, HANG)
    for x in (X - 2, X + 2):
        k.fill(x, top + 2, zc, x, top + 2, zc + 1, 'spruce_fence')
    k.note(12, top + 2, 24, 'Cage Slip', 'Load 212. Supper for six, one cake, one lamp post, the good boots.\nStuck two yards short at ten past one. Nobody can wind it, because the crank is on the wrong side now and so are we.',
           'You can climb down to it. Somebody did, on the Sunday, and took a slice.', facing='south')
    k.set(24, top + 2, 22, 'barrel[facing=up]').set(24, top + 2, 33, 'barrel[facing=up]').set(23, top + 2, 33, ROPE).set(12, top + 2, 33, 'bell[attachment=floor,facing=north]')
    # The door in the flank of the drum, its porch and its stair.
    k.fill(10, lo, 19, 14, lo, 24, PLANK)
    for x, w in ((10, 'stripped_spruce_wood'), (14, 'stripped_spruce_wood')):
        k.fill(x, lo + 1, 18, x, lo + 4, 23, w)
    k.air(11, lo + 1, 17, 13, lo + 3, 24)
    k.fill(10, lo + 4, 18, 14, lo + 4, 23, 'stripped_spruce_wood')
    k.gable(10, 20, 14, 23, lo + 5, 'dark_oak_stairs', 'spruce_planks', axis='z', over=1)
    k.fill(10, lo + 1, 24, 10, lo + 1, 24, 'spruce_fence').set(14, lo + 1, 24, 'spruce_fence').set(10, lo + 2, 24, LAMP).set(14, lo + 2, 24, LAMP)
    s.stair(k, 11, 1, 34, 'north', 10, 3, 'spruce_stairs', posts='stripped_spruce_log[axis=y]')
    k.set(12, lo + 3, 20, HANG)
    # The yard: flags with a path worn round under each crank, stores under the drum, the spot the cage never came down to.
    for x in range(size_x(k)):
        for z in range(36):
            r = math.hypot((x - 18) / 1.12, z - 17) + 1.6 * math.sin(x * 0.7) + 1.3 * math.sin(z * 0.9 + x * 0.2)
            if r < 15 and k.get(x, 0, z) in (None,):
                k.set(x, 0, z, {'cc:ledge_flag': 6, 'cc:cliffrock': 2, 'gravel': 1} if r < 13.6 or k.rng.random() < 0.5 else 'gravel')
    for r, block in ((3.4, 'white_concrete'), (2.4, 'orange_concrete'), (1.4, 'white_concrete')):
        k.disc(X, 0, zc - 1, r, block)
    for x, z in ((16, 8), (21, 17)):
        for y, r in ((1, 2.3), (2, 2.3), (3, 1.6)):
            k.disc(x, y, z, r, ROPE if y != 2 else TAR)
    k.fill(23, 1, 7, 27, 1, 9, 'spruce_log[axis=x]').fill(23, 2, 8, 27, 2, 8, 'spruce_log[axis=x]')
    k.crates(11, 1, 15, n=7).set(9, 1, 9, 'grindstone[face=floor,facing=north]').set(10, 1, 9, 'barrel[facing=up]').set(26, 1, 14, 'smithing_table').set(27, 1, 14, 'anvil[facing=north]')
    k.set(18, 1, 13, 'campfire[lit=true]').bench(20, 1, 12, 'west', 2).bench(16, 1, 14, 'east', 2)
    for x, z in ((14, 21), (22, 21), (14, 5), (22, 5)):
        k.fill(x, 5, z, x, 5, z, 'spruce_fence').set(x, 4, z, HANG) if k.get(x, 6, z) not in (None, 'air') else None
    return k


def size_x(k):
    return k.size[0]


def winch(c):
    k, X, Y, Z, top = winch_house(c)
    winch_house_inside(k, X, Y, Z, top)
    finish(k)


def rope_walk(c):
    k = Potter(c.build('faller_rope_walk', (37, 53, 37), 'four hundred fathom of rope in one coil, the walk that made it running round inside, and the end of it standing straight up into the sky with nobody holding it'),
               grain=(3.0, 2.0))
    X = Z = 18
    size, a0, T, thick = k.size, 0.312, 3.95, 3.3

    def R(t):
        return 14.2 - 2.7 * t

    def H(t):
        return 3.1 + 5.6 * t
    n = int(T * 60)
    coil = [(X + R(t) * math.cos((a0 + t) * TAU), H(t), Z + R(t) * math.sin((a0 + t) * TAU)) for t in np.linspace(0, T, n)]
    for i in range(0, n - 1, 24):
        part = coil[max(0, i - 1):i + 26]
        P = s.span(part, thick + 1, size)
        d, far, a = s.along(P, part, up=(0, 1, 0))
        done = sum(math.dist(u, v) for u, v in zip(coil[:max(0, i - 1)], coil[1:max(0, i - 1) + 1]))
        f = (a * 3 + (far + done) / 19.0) % 1.0
        deep = np.abs(f - 0.5) * 2
        x0, y0, z0 = int(P[0][0, 0, 0]), int(P[1][0, 0, 0]), int(P[2][0, 0, 0])
        for u, v, w in np.argwhere(d <= thick - 0.4 * (deep > 0.72)):
            k.set(int(u) + x0, int(v) + y0, int(w) + z0, LAY if deep[u, v, w] > 0.74 else ROPE)
    # The first end of it, whipped with cord so that it does not come undone.
    for x in range(size[0]):
        for z in range(size[2]):
            r, t = math.hypot(x - X, z - Z), (turn_of(x, z, X, Z) - a0) % 1.0
            if t < 0.024 and abs(r - R(0)) < 3.6:
                for y in range(0, 7):
                    if k.get(x, y, z) not in (None, 'air'):
                        k.set(x, y, z, 'stripped_dark_oak_wood')
    # What the second turn rests on where the first has not begun: cribs of rock and timber, and the door between them and the end.
    for x in range(size[0]):
        for z in range(size[2]):
            r, t = math.hypot(x - X, z - Z), (turn_of(x, z, X, Z) - a0) % 1.0
            if r <= R(t) - 0.4 and r < 14:
                k.soft(x, 0, z, PLANK if r < 11.2 else FLAG)
            if t > 0.2 and abs(r - R(t)) <= 1.8:
                for y in range(0, int(H(t) - 1.8)):
                    k.soft(x, y, z, 'spruce_log[axis=y]' if int(t * 40) % 4 == 0 else ROCK)
    for x in range(X - 1, X + 2):
        for z in range(27, 37):
            k.set(x, 0, z, FLAG).air(x, 1, z, x, 3, z)
    for x in (X - 2, X + 2):
        for z in range(28, 35):
            k.fill(x, 0, z, x, 4, z, 'stripped_spruce_wood')
        k.set(x, 4, 35, LAMP).set(x, 3, 35, 'spruce_stairs[facing=north,half=top]')
    k.fill(X - 1, 4, 28, X + 1, 4, 34, 'stripped_spruce_wood')

    # Boards along the top of every turn, a little over the edge, with a rail: the way up.
    top = {}
    for x in range(size[0]):
        for z in range(size[2]):
            r, t = math.hypot(x - X, z - Z), (turn_of(x, z, X, Z) - a0) % 1.0
            while t <= T:
                off = r - R(t)
                if 0.75 <= off <= 3.05:
                    h = int((H(t) + thick) * 2) / 2
                    for y in range(int(h + 0.5), int(h + 0.5) + 3):
                        if k.get(x, y, z) not in (None, 'air') and off > 0.9:
                            k.set(x, y, z, 'air')
                    k.set(x, int(h) - 1, z, PLANK)
                    if h != int(h):
                        k.set(x, int(h), z, 'spruce_slab[type=bottom]')
                    elif off > 2.2:
                        top[round((t * 40) // 1), int(t)] = x, int(h), z
                t += 1
    # A lamp on a post at the edge every little while. Whoever steps off lands on the turn below.
    for i, q in enumerate(sorted(top)):
        if i % 4 == 0:
            x, y, z = top[q]
            k.set(x, y, z, 'spruce_fence').set(x, y + 1, z, LAMP)
    return k, X, Z, R, H, T, a0


def rope_walk_inside(k, X, Z, R, H, T, a0):
    # The top of the heap, and the rope that comes up through it.
    crown = int(H(T) + 2.5)
    for y in range(8, crown + 6):
        for x in range(X - 3, X + 4):
            for z in range(Z - 3, Z + 4):
                if math.hypot(x - X, z - Z) <= 2.7 and k.get(x, y, z) is not None:
                    k.set(x, y, z, 'air')
    k.disc(X, crown - 1, Z, 5.4, PLANK)
    s.rope(k, [(X, 9, Z), (X, 51, Z)], 1.75, ROPE, LAY, lay=11.0)
    for i in range(3):
        a = i / 3
        s.thread(k, [(X, 50, Z)] + [(X + r * math.cos((a + r / 30) * TAU), 50 + h, Z + r * math.sin((a + r / 30) * TAU)) for r, h in ((1.5, 1), (2.5, 2), (3.5, 1.6), (4.3, 0))], ROPE)
    # A ladder up it to a board with a lamp, as far as anybody has gone.
    up = 43
    for y in range(crown, up + 1):
        k.set(X, y, Z + 2, 'ladder[facing=south]')
    for x in range(X - 5, X + 6):
        for z in range(Z - 5, Z + 6):
            r = math.hypot(x - X, z - Z)
            if 1.9 <= r <= 4.4 and (x, z) != (X, Z + 2):
                k.set(x, up, z, PLANK)
            if 1.9 <= r <= 3.2 and (x, z) != (X, Z + 2) and k.get(x, up - 1, z) in (None, 'air'):
                k.set(x, up - 1, z, 'spruce_stairs[facing=%s,half=top]' % look(turn_of(x, z, X, Z)))
    for x, z in s.circle(X, Z, 4.2):
        k.set(x, up + 1, z, 'spruce_fence')
    for i in range(4):
        x, z = polar(X, Z, i / 4 + 1 / 8, 4.2)
        k.fill(x, up + 1, z, x, up + 2, z, 'stripped_spruce_wood').set(x, up + 3, z, LAMP)
    k.loot(X - 3, up + 1, Z - 1, 'east').set(X - 3, up + 1, Z + 1, 'barrel[facing=up]')
    k.note(X + 3, up + 1, Z, 'Pinned to the Rope', 'We climbed it to see who holds the other end. There is no other end. It goes on up and gets thin.',
           'If you pull it, something up there pulls back, about as hard. We have stopped pulling. It felt like asking.', facing='west')

    # The hall. The walk goes round it: posts with hooks and the three strands that run along them to the wheel.
    f1 = 9
    for i in range(16):
        a = i / 16
        if near(a, 0.25) < 0.07:
            continue
        x, z = polar(X, Z, a, 10)
        k.fill(x, 1, z, x, 3, z, 'stripped_spruce_log[axis=y]')
    for x, z in s.circle(X, Z, 10):
        if near(turn_of(x, z, X, Z), 0.25) > 0.09 and near(turn_of(x, z, X, Z) * 4 % 1.0, 0) > 0.14:
            k.soft(x, 3, z, 'bamboo_fence').soft(x, 2, z, 'bamboo_fence')
    k.wheel(X - 5, 3, Z + 6, 2.2, 'z', 'stripped_dark_oak_wood', 'spruce_fence', hub='polished_deepslate')
    # In the middle the top, the cone the strands are laid on, and the rope as it leaves it.
    for y in range(1, 9):
        k.disc(X, y, Z, 2.4 - 0.22 * y, 'stripped_dark_oak_wood')
    for i in range(3):
        pts = [(X + (3.6 - 0.36 * h) * math.cos((i / 3 + h * 0.07) * TAU), 0.6 + h, Z + (3.6 - 0.36 * h) * math.sin((i / 3 + h * 0.07) * TAU)) for h in np.linspace(0, 8.6, 16)]
        P = s.span(pts, 2, k.size)
        s.put(k, P, s.along(P, pts)[0] - 0.8, ROPE)
        x, z = polar(X, Z, i / 3, 4.2)
        k.set(x, 1, z, 'polished_deepslate')
    # The first floor, a ring with a rail round the rope, and the loft over it.
    inner = {f1: 7.8}
    for y, r1 in inner.items():
        for x in range(X - 11, X + 12):
            for z in range(Z - 11, Z + 12):
                r = math.hypot(x - X, z - Z)
                if (3.6 if y == f1 else 2.2) <= r <= r1 + 1.2:
                    k.soft(x, y, z, PLANK)
                    if y == f1 and int(turn_of(x, z, X, Z) * 24) % 3 == 0:
                        k.soft(x, y - 1, z, 'stripped_spruce_wood')
        if y == f1:
            for x, z in s.circle(X, Z, 4):
                k.soft(x, y + 1, z, 'spruce_fence')
    helix(k, X, Z, 5.4, 7.2, 1, f1 + 1, 'spruce_slab', turn=-0.42, per=15, rail='spruce_fence')
    # The tar kettle and its fire, the bales, the combs, the loom.
    kx, kz = X + 7, Z + 1
    k.disc(kx, 1, kz, 1.5, 'polished_blackstone_bricks').set(kx, 1, kz, 'campfire[lit=true]')
    for x, z in s.circle(kx, kz, 1.5):
        k.fill(x, 2, z, x, 3, z, 'polished_blackstone')
    k.set(kx, 2, kz, 'black_concrete')
    for x, z, h in ((X - 8, Z - 2, 2), (X - 8, Z - 1, 3), (X - 8, Z, 1), (X - 7, Z - 2, 1), (X - 7, Z - 3, 2)):
        k.fill(x, 1, z, x, h, z, 'hay_block[axis=x]')
    k.set(X + 1, 1, Z - 8, 'loom[facing=south]').set(X + 2, 1, Z - 8, 'loom[facing=south]').set(X + 4, 1, Z - 7, 'barrel[facing=up]').set(X, 1, Z - 8, 'composter')
    k.loot(X - 2, 1, Z - 8, 'south', kind='barrel')
    for x, z in ((X - 6, Z - 6), (X + 6, Z - 6), (X + 6, Z + 6), (X - 7, Z + 4)):
        k.set(x, f1 - 2, z, HANG).soft(x, f1 - 1, z, 'stripped_spruce_wood')
    # Up on the first floor the office and the beds, over it the loft with the good rope.
    k.stand(X + 6, f1 + 1, Z - 3, yaw=90, look='belayer')
    k.desk(X - 6, f1 + 1, Z - 3, 'west', w=3, wood='spruce', things=('candle[candles=3,lit=true]', 'flower_pot', 'decorated_pot'))
    k.note(X - 6, f1 + 1, Z + 2, 'Order Book', 'Four hundred fathom. Delivered. Four hundred more. Delivered.\nWe asked what the rope was for. The answer was "down". He has not asked again.',
           'Some of it came up with nobody on the end. Some of it came up with somebody. We coil it the same.', facing='east')
    k.bed(X + 1, f1 + 1, Z - 6, 'east', 'orange').bed(X + 4, f1 + 1, Z + 5, 'west', 'orange').set(X, f1 + 1, Z - 6, 'barrel[facing=up]').set(X, f1 + 2, Z - 6, LAMP)
    k.stove(X - 3, f1 + 1, Z + 6, 'north', kind='smoker')
    for y in range(16, 25, 4):
        for i in range(3):
            x, z = polar(X, Z, i / 3 + y / 11, 2.6)
            k.soft(x, y, z, 'spruce_fence').soft(x, y - 1, z, HANG)
    # Outside: a ladder to the first turn, bales and a cart track to the door.
    lx, lz = polar(X, Z, a0 - 0.014, 15.8)
    for y in range(1, 7):
        k.set(lx, y, lz, 'ladder[facing=east]').set(lx - 1, y, lz, 'stripped_dark_oak_wood' if y < 6 else 'spruce_slab[type=bottom]')
    k.air(lx, 7, lz, lx, 9, lz).air(lx - 1, 7, lz, lx - 1, 9, lz)
    k.path([(X, 36), (X, 33)], 3, FLAG)
    k.crates(29, 1, 32, n=6).fill(3, 1, 32, 5, 1, 34, 'hay_block[axis=x]').fill(4, 2, 32, 5, 2, 33, 'hay_block[axis=z]')
    k.path([(X, 35), (28, 34), (33, 30)], 2, {'cc:ledge_flag': 3, 'gravel': 2, 'cc:cliffrock': 1}).path([(X, 35), (8, 34), (4, 31)], 2, {'cc:ledge_flag': 3, 'gravel': 2, 'cc:cliffrock': 1})
    return k


def ropes(c):
    finish(rope_walk_inside(*rope_walk(c)))


# Where the fingers of the last ledge stand, how high they are, half their width and depth, and how far from the middle their foot, their knuckle and their tip are.
FINGERS = {'thumb': (0.445, 28, 4.8, 3.4, 25.8, 26.8, 24.8), 'index': (0.615, 39, 4.3, 3.1, 25.6, 27.4, 25.0), 'middle': (0.72, 46, 4.9, 3.4, 24.5, 24.5, 24.5),
           'ring': (0.825, 41, 4.3, 3.1, 25.2, 26.6, 24.9), 'little': (0.925, 33, 3.8, 2.9, 25.4, 27.0, 25.0)}
PAD = {'cc:ledge_flag': 5, 'andesite': 1, 'tuff': 1}


def last_ledge(c):
    k = Potter(c.build('faller_last_ledge', (55, 58, 55), 'the landing: a stone hand as wide as the ledge, held out under the place he goes past, big enough that he could not miss it, and he has not hit it yet'),
               grain=(3.4, 2.2))
    C, size = 27, k.size
    P = s.space(0, 0, 0, 54, 57, 54)
    dx, hy, dz = P[0] - C, P[1], P[2] - C
    rad = np.sqrt(dx * dx + dz * dz)
    turn = np.arctan2(dz, dx) / TAU % 1.0

    # The palm: boards, and the target they painted on it with its two worn lines.
    for x in range(55):
        for z in range(55):
            r = math.hypot(x - C, z - C)
            if r <= 23.4:
                ring = int(r / 3.02)
                k.set(x, 0, z, ('orange_concrete', 'white_concrete', 'orange_concrete', 'white_concrete', 'orange_concrete')[ring] if ring < 5 else PLANK if r < 20.6 else FLAG)
    for line in (((9, 21), (18, 19), (28, 21), (38, 26), (44, 31)), ((10, 25), (20, 24), (30, 28), (38, 36), (41, 40)), ((11, 19), (15, 27), (18, 35), (20, 46))):
        for x, y, z in s.spline([(u, 0, v) for u, v in line], 0.3):
            k.set(x, 0, z, 'deepslate_tiles')

    # The mounds of the heel, and the web of skin between the fingers, which leaves three ways in.
    mass = s.egg(P, (9, -1, 44), (9.5, 13.5, 9.5))
    for e in (s.egg(P, (45.5, -1, 44), (9.3, 11.5, 9.3)), s.egg(P, (18, -1, 48), (7, 11, 6.6)), s.egg(P, (36, -1, 48), (7, 10, 6.6))):
        mass = s.melt(mass, e, 3)
    order = [(0.445, 0.615, 0.53, 1), (0.615, 0.72, 0.668, 0), (0.72, 0.825, 0.772, 1), (0.825, 0.925, 0.875, 0), (0.925, 1.09, 0.002, 1), (0.36, 0.445, 0.40, 0)]
    tall = np.zeros_like(rad)
    for a, b, mid, open_ in order:
        half = (b - a) / 2 * TAU * 24.6
        off = np.abs((turn - mid + 0.5) % 1.0 - 0.5) * TAU * 24.6
        h = np.where(off <= half, 9.0 * np.clip((off - (2.4 if open_ else -3)) / half, 0, 1) ** 1.5, 0)
        tall = np.maximum(tall, h)
    web = s.both(np.abs(rad - 24.6) - 1.9 - 0.12 * np.maximum(8 - hy, 0), hy - tall)
    web = np.where(tall <= 0.4, 5.0, web)
    mass = s.join(mass, web)
    fields = {}
    for name, (a, h, w0, e0, r0, r1, r2) in FINGERS.items():
        ca, sa = math.cos(a * TAU), math.sin(a * TAU)
        fwd, side = dx * ca + dz * sa, -dx * sa + dz * ca
        t = hy / h
        mid = np.interp(t, [0, 0.38, 0.72, 1], [r0, r1, r1 - 0.3, r2])
        w = w0 * np.interp(t, [0, 0.12, 0.33, 0.39, 0.45, 0.66, 0.72, 0.78, 0.9, 1], [1.16, 1.0, 0.95, 1.05, 0.94, 0.9, 1.0, 0.92, 0.97, 0.9])
        e = e0 * np.interp(t, [0, 0.12, 0.33, 0.39, 0.45, 0.66, 0.72, 0.78, 1], [1.1, 1.0, 0.95, 1.04, 0.95, 0.93, 1.0, 0.94, 0.94])
        cap = np.sqrt(np.clip(1 - np.clip((hy - (h - 4.5)) / 4.7, 0, 1) ** 2, 0.02, 1))
        d = (((np.abs(side) / (w * cap)) ** 2.5 + (np.abs(fwd - mid) / (e * cap)) ** 2.5) ** 0.4 - 1) * e0
        d = np.where(hy > h, 5.0, d)
        fields[name] = (d, fwd - mid, side, t, h, w, e)
    d = mass
    for f in fields.values():
        d = s.melt(d, f[0], 1.6)
    d = np.where(rad < 21.4, 5.0, d)
    names = list(fields)
    which = np.argmin(np.stack([fields[n][0] for n in names]), axis=0)
    for i, j, m in np.argwhere(d <= 0):
        x, y, z = int(i), int(j), int(m)
        name = names[which[i, j, m]]
        fd, f, u, t, h, w, e = fields[name]
        fd, f, u, t, w, e = float(fd[i, j, m]), float(f[i, j, m]), float(u[i, j, m]), float(t[i, j, m]), float(w[i, j, m]), float(e[i, j, m])
        block = ROCK
        if fd <= 0.4:
            if name == 'little' and t > 0.62:
                # The little finger was never finished: over the second joint there is only the frame.
                if fd > -1.05 and (y % 4 == 1 or abs(abs(u) - 2) < 0.6 and abs(f) > 1.3 or abs(f) < 0.6):
                    k.set(x, y, z, 'stripped_spruce_wood')
                continue
            if f < -0.7:
                block = PAD
            for joint in (0.39, 0.72):
                if abs(y - joint * h) < 0.6 and f < 0.5:
                    block = 'deepslate_tiles'
                elif f > 0.6 and abs(abs(y - joint * h) - 1.6) < 0.5:
                    block = 'cobbled_deepslate'
            if f > e * 0.5 and h - 9.5 < y < h - 1.5 and abs(u) < w * 0.66 and name != 'little':
                block = 'calcite' if abs(u) > w * 0.66 - 1 or y > h - 3 or y < h - 8.4 else 'cc:cloud_chalk'
        k.set(x, y, z, block)
    # Lashings round every finger, and boards on both sides of the one he broke.
    for name, bands in (('thumb', (7, 17)), ('index', (9, 22)), ('middle', (8, 25)), ('ring', (7, 12, 20, 25)), ('little', (6, 17))):
        fd, f, u, t, h, w, e = fields[name]
        for y0 in bands:
            for i, j, m in np.argwhere((fd <= 0.75) & (fd > -1.2) & (hy >= y0) & (hy < y0 + 2) & (rad >= 21.2)):
                k.set(int(i), int(j), int(m), ROPE)
        if name == 'ring':
            for i, j, m in np.argwhere((np.abs(u) > w - 0.2) & (np.abs(u) <= w + 0.95) & (np.abs(f) < 1.7) & (hy >= 5) & (hy < 28) & (rad >= 21.2)):
                if k.get(int(i), int(j), int(m)) != ROPE:
                    k.set(int(i), int(j), int(m), 'spruce_planks')
    return k, C, fields


def last_ledge_inside(k, C, fields):
    k.lair((C, 1, C), (C, 1, 51))

    def hollow(name, y0, y1, thick=1.15, only=None):
        d = fields[name][0]
        for i, j, m in np.argwhere(d <= -thick):
            x, y, z = int(i), int(j), int(m)
            if y0 <= y <= y1 and (only is None or only(x, z)):
                k.set(x, y, z, 'air')
            elif y == y0 - 1 and (only is None or only(x, z)):
                k.set(x, y, z, PLANK)
    # The middle finger: a stair inside from a door in the palm to a room in the tip, with a door to each neighbour on the way.
    X, Z = 22, 3
    hollow('middle', 38, 42)
    hollow('middle', 14, 16, 0.6, lambda x, z: x <= X - 2 and abs(z - Z) < 2)
    hollow('middle', 16, 18, 0.6, lambda x, z: x >= X + 2 and abs(z - Z) < 2)
    winding(k, X, Z, 1, 37, 'spruce', 'stripped_spruce_log[axis=y]', turn=3)
    k.set(X, 37, Z + 1, 'air')
    for x in range(X - 4, X + 5):
        for z in range(Z - 2, Z + 4):
            if k.get(x, 38, z) == 'air' and k.get(x, 37, z) in (None, 'air') and abs(x - X) > 1:
                k.set(x, 37, z, PLANK)
    k.air(X - 1, 1, Z + 1, X + 1, 3, Z + 5)
    k.fill(X - 2, 1, Z + 3, X - 2, 4, Z + 4, 'stripped_spruce_wood').fill(X + 2, 1, Z + 3, X + 2, 4, Z + 4, 'stripped_spruce_wood').fill(X - 1, 4, Z + 3, X + 1, 4, Z + 4, 'stripped_spruce_wood')
    k.set(X, 1, Z + 1, 'air').set(X, 5, Z + 5, 'air')
    winding_foot = [(X - 1, Z + 1)]
    for y in (6, 11, 20, 25, 30):
        k.set(X, y, Z - 2, 'white_stained_glass').set(X, y, Z - 3, 'white_stained_glass')
        k.set(X, y + 1, Z - 2, 'white_stained_glass').set(X, y + 1, Z - 3, 'white_stained_glass')
    # The nail is its window. From the other side one looks down on the target.
    for x in range(X - 1, X + 2):
        for y in range(38, 42):
            for z in (0, 1):
                if k.get(x, y, z) not in (None, 'air'):
                    k.set(x, y, z, 'white_stained_glass')
        for z in (5, 6, 7):
            for y in (39, 40):
                if k.get(x, y, z) not in (None, 'air'):
                    k.set(x, y, z, 'air')
        k.set(x, 39, 6, 'iron_bars').set(x, 40, 6, 'iron_bars')
    k.loot(X - 3, 38, Z - 1, 'south').set(X - 3, 38, Z + 1, 'barrel[facing=up]').set(X - 3, 39, Z + 1, 'candle[candles=3,lit=true]')
    k.set(X + 3, 38, Z - 1, 'spruce_slab[type=top]').set(X + 3, 39, Z - 1, LAMP)
    k.note(X + 3, 38, Z + 1, 'The Fingertip', 'From here you can see what he sees, for as long as he sees it.',
           'It is a left hand. The man who drew it held up his own to copy, and he was drawing with the other one.', facing='west')
    # Bridges to the fingers beside it, and the rooms in their knuckles.
    hollow('index', 14, 17)
    hollow('ring', 16, 19)
    s.bridge(k, (X - 4, 14, Z), (8, 14, 7), sag=0.6, wide=2)
    s.bridge(k, (X + 4, 16, Z), (37, 16, 3), sag=0.8, wide=2)
    k.set(5, 14, 10, 'cartography_table').set(4, 14, 9, 'spruce_slab[type=top]').set(4, 15, 9, 'candle[candles=2,lit=true]').set(7, 14, 11, 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_3_occupied=true]')
    k.set(6, 17, 9, HANG)
    k.note(5, 14, 8, 'Drawings, Sheet 9', 'Four fingers and a thumb. The wall puts out a hand for everybody else who falls here. It has never put one out for him.\nWe asked it to. Then we built our own.',
           'He came through between the ring finger and the little one. Then between the thumb and the first. Sheet 10 closes the gaps.', facing='east')
    k.set(40, 19, 3, HANG).set(41, 16, 5, 'stonecutter[facing=west]').set(41, 16, 3, 'barrel[facing=up]').set(39, 16, 5, ROPE).set(41, 17, 3, 'candle[candles=1,lit=true]')
    # On to the little finger, which has rock as far as the second joint and a frame over that, with the hoist still up.
    s.bridge(k, (42, 16, 5), (50, 21, 13), sag=0.9, wide=2)
    k.air(41, 16, 4, 43, 18, 5)
    fd = fields['little'][0]
    for i, j, m in np.argwhere(fd <= 0):
        if int(j) == 20:
            k.set(int(i), 20, int(m), PLANK)
        elif 21 <= int(j) <= 23 and fd[i, j, m] < -1:
            k.set(int(i), int(j), int(m), 'air')
    k.air(49, 21, 11, 50, 23, 14)
    k.fill(50, 21, 15, 50, 36, 15, 'stripped_spruce_log[axis=y]').fill(46, 36, 15, 52, 36, 15, 'stripped_spruce_log[axis=x]').line((50, 33, 15), (47, 36, 15), 'stripped_spruce_wood')
    k.fill(46, 33, 15, 46, 35, 15, CHAIN).set(46, 32, 15, 'cc:cliffrock').set(46, 31, 15, 'cc:cliffrock').set(50, 37, 15, LAMP)
    k.loot(52, 21, 16, 'west').set(51, 21, 13, 'stonecutter[facing=west]').set(52, 21, 14, 'barrel[facing=up]')
    # Rooms in the two mounds of the heel: bunks and a stove under the thumb, the stores on the other side.
    P = s.space(0, 0, 0, 54, 12, 54)
    for mid, door in (((9, 2.2, 44), (15.5, 2.0, 38)), ((45.5, 2.2, 44), (39, 2.0, 38))):
        room = s.join(s.box(P, (mid[0], 2.5, mid[2]), (4.6, 2.1, 4.6), 1.5), s.box(P, (mid[0], 1.4, mid[2]), (4.4, 1.0, 4.4)), s.limb(P, mid, door, 1.7))
        room = s.both(room, 0.6 - P[1])
        s.put(k, P, np.where(np.hypot(P[0] - C, P[2] - C) < 21.3, 5.0, room), 'air')
        s.put(k, P, s.both(np.minimum(np.maximum(np.abs(P[0] - mid[0]), np.abs(P[2] - mid[2])) - 5.0, s.limb(P, (mid[0], 0, mid[2]), (door[0], 0, door[2]), 1.8)), P[1] - 0.4), PLANK, soft=False,
              keep=21.4 - np.hypot(P[0] - C, P[2] - C))
    crew_room(k, 6, 1, 42, 'north')
    crew_room(k, 6, 1, 46, 'south')
    k.stove(9, 1, 48, 'north', kind='smoker').set(10, 1, 48, 'barrel[facing=up]').set(12, 1, 46, 'spruce_slab[type=top]').set(12, 2, 46, LAMP).chair(12, 1, 47, 'north').set(8, 1, 40, 'barrel[facing=up]')
    k.crates(42, 1, 45, n=8, spread=3).crates(47, 1, 46, n=5).set(48, 1, 42, 'loom[facing=west]').set(48, 1, 43, 'smithing_table').set(46, 4, 44, HANG)
    k.stand(43, 1, 42, yaw=45, look='belayer')
    # The gate house at the wrist, where the way down is.
    k.air(23, 1, 47, 31, 7, 53).fill(22, 0, 48, 32, 0, 54, FLAG)
    for x in (22, 32):
        k.fill(x, 1, 48, x, 7, 53, PLANK)
        for z in (48, 51, 54):
            k.fill(x, 1, z, x, 7, z, 'stripped_spruce_log[axis=y]')
    k.fill(23, 1, 53, 31, 7, 53, DARK).fill(22, 8, 48, 32, 8, 48, 'stripped_spruce_log[axis=x]').fill(22, 8, 54, 32, 8, 54, 'stripped_spruce_log[axis=x]').fill(22, 4, 54, 32, 4, 54, 'stripped_spruce_log[axis=x]')
    for x in (25, 29):
        k.fill(x, 1, 54, x, 7, 54, 'stripped_spruce_log[axis=y]')
    for x in (24, 30):
        k.set(x, 7, 54, 'spruce_stairs[facing=%s,half=top]' % ('east' if x == 24 else 'west'))
    for x in (26, 28):
        k.set(x, 7, 54, 'spruce_stairs[facing=%s,half=top]' % ('west' if x == 26 else 'east'))
    for x in (23, 31):
        k.fill(x, 7, 48, x, 7, 48, 'spruce_stairs[facing=%s,half=top]' % ('west' if x == 23 else 'east'))
        k.set(x, 6, 49, HANG).set(x, 7, 49, 'stripped_spruce_wood')
    k.fill(22, 6, 48, 22, 7, 48, ROPE).fill(32, 6, 48, 32, 7, 48, ROPE)
    k.gable(22, 48, 32, 54, 8, 'dark_oak_stairs', 'spruce_planks', axis='z', over=1)
    k.note(33, 1, 45, 'Last Page', 'We built the last ledge under the one he goes past. If he hits it, he stops. It is very wide. He is very good at missing it.',
           'Hold on to something. He has been falling since 1998 and has never once touched down. Whatever he lands on will not be glad.', facing='north')
    # Lamps round the edge of the palm, the paths in, and the yard with the small hand they copied.
    for a in (0.045, 0.1, 0.155, 0.35, 0.4, 0.475, 0.5, 0.56, 0.655, 0.685, 0.745, 0.8, 0.86, 0.89, 0.965):
        x, z = polar(C, C, a, 22.1)
        if k.get(x, 1, z) in (None, 'air') and k.get(x, 0, z) not in (None, 'air'):
            k.set(x, 1, z, 'spruce_fence').set(x, 2, z, 'spruce_fence').set(x, 3, z, LAMP)
    dirt = {'cc:ledge_flag': 4, 'cc:cliffrock': 2, 'gravel': 2}
    for a in (0.53, 0.772, 0.002):
        k.path([polar(C, C, a, 22), polar(C, C, a, 27)], 4, dirt)
    k.path([polar(C, C, 0.772, 26), (34, 1), (46, 2), (50, 6)], 2, dirt).path([(50, 6), (53, 9)], 2, dirt)
    k.disc(49, 0, 4, 3.6, dirt)
    k.fill(47, 1, 2, 50, 1, 4, 'polished_deepslate').fill(47, 2, 2, 50, 2, 3, 'andesite')
    for x, h in ((47, 5), (48, 6), (49, 6), (50, 4)):
        k.fill(x, 3, 2, x, h, 2, 'andesite_wall')
    k.set(46, 2, 3, 'andesite_wall').set(46, 3, 3, 'andesite_wall').set(46, 1, 3, 'polished_deepslate').set(48, 3, 3, 'candle[candles=2,lit=true]')
    k.set(52, 1, 3, 'stonecutter[facing=south]').set(53, 1, 4, 'andesite').set(53, 1, 5, 'cc:cliffrock').set(53, 2, 5, 'cc:cliffrock').set(52, 1, 6, 'barrel[facing=up]').set(52, 2, 6, LAMP)
    k.fill(1, 1, 1, 6, 1, 2, 'spruce_log[axis=x]').fill(2, 2, 1, 5, 2, 1, 'spruce_log[axis=x]').disc(3, 0, 2, 3, dirt)
    return k


def ledge(c):
    finish(last_ledge_inside(*last_ledge(c)))


def doll(k, x, y, z, way):
    """A wooden man on his way down, arms out, his head towards way: x, y, z is the middle of his belly."""
    def lay(f, r, u, block):
        dx, dz = k.way(way, f, r)
        k.set(x + dx, y + u, z + dz, block)
    for f in (-1, 0, 1):
        for r in (-1, 0, 1):
            lay(f, r, 0, 'orange_wool')
            lay(f, r, 1, 'orange_wool' if abs(r) or f else 'white_wool')
    for side in (-1, 1):
        for f, r in ((1, 2), (1, 3), (2, 3), (2, 4)):
            lay(f, side * r, 1, 'orange_wool')
        lay(3, side * 4, 1, 'white_terracotta')
        for f in (-2, -3, -4):
            lay(f, side, 0, 'blue_wool')
            lay(f, side, 1, 'blue_wool') if f == -2 else None
        lay(-4, side, 1, 'blue_wool')
        lay(-5, side, 0, 'black_wool')
        lay(-5, side, 1, 'black_wool')
    for f in (2, 3):
        for r in (-1, 0, 1):
            lay(f, r, 0, 'white_terracotta' if f == 3 or not r else 'orange_wool')
            lay(f, r, 1, 'white_terracotta' if f == 3 and abs(r) != 5 else 'red_concrete')
            lay(f, r, 2, 'red_concrete')
    lay(4, 0, 0, 'white_terracotta')
    lay(3, -1, 1, 'black_concrete')
    lay(3, 1, 1, 'black_concrete')
    return k


def clock(c):
    k = Potter(c.build('faller_four_minute_clock', (29, 54, 30), 'a cuckoo clock as big as a church, hung on a piece of the wall to say when he is due, which is every four minutes'), grain=(3.0, 2.2))
    X, size = 14, k.size
    # The piece of the wall it hangs on: thick at the foot, broken off at the top.
    P = s.space(0, 0, 0, 28, 53, 12)
    grow = np.interp(P[1], [0, 3, 10, 30, 53], [2.6, 1.0, 0.2, 0, -1.4])
    crown = 45 + 4 * np.sin(P[0] * 0.55 + 1) + 2.4 * np.sin(P[0] * 1.3)
    slab = s.both(np.abs(P[0] - X) - 11.0 - grow - 1.1 * np.sin(P[1] * 0.35 + 1), P[2] - 6.0 - grow * 1.1 - 0.5 * s.noise(P, 5, 2), 0.6 - P[2] - 1.3 * s.noise(P, 6, 4) - np.interp(P[1], [0, 53], [0.6, -0.8]), P[1] - crown)
    s.put(k, P, slab, ROCK)
    # The house of the clock: corner posts, boards, a belt under each floor, and a roof as steep as they come.
    x0, x1, z0, z1, lo, hi = 5, 23, 7, 17, 19, 36
    for y in range(lo, hi + 1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                corner = x in (x0, x1) and z in (z0, z1)
                if y in (20, 28, 36) and not edge:
                    k.set(x, y, z, PLANK)
                elif edge:
                    k.set(x, y, z, 'dark_oak_log[axis=y]' if corner or x in (x0, x1) and z == 12 else 'dark_oak_wood' if y in (lo, 28, hi) else 'spruce_planks' if (x + z) % 4 else 'stripped_spruce_wood')
                elif y > lo:
                    k.set(x, y, z, 'air')
    # Carved ledges under and over it, out over the yard.
    for x in range(x0 - 1, x1 + 2):
        k.set(x, lo, z1 + 1, 'dark_oak_stairs[facing=north,half=top]').set(x, lo - 1, z1, 'dark_oak_stairs[facing=north,half=top]')
        k.set(x, hi, z1 + 1, 'dark_oak_stairs[facing=north,half=top]')
    for z in range(z0, z1 + 1):
        for x, way in ((x0 - 1, 'east'), (x1 + 1, 'west')):
            k.set(x, lo, z, 'dark_oak_stairs[facing=%s,half=top]' % way)
            if z % 5 == 2:
                k.fill(x, lo + 1, z, x, hi - 1, z, 'stripped_dark_oak_log[axis=y]')
    ridge = k.gable(x0, z0, x1, z1, hi, 'dark_oak_stairs', 'spruce_planks', axis='z', over=3, trim='spruce_stairs')
    k.fill(X, ridge + 1, z0 - 3, X, ridge + 1, z1 + 3, 'dark_oak_slab[type=bottom]')
    # Cut leaves along the edge of the gable and a coil of rope on its point.
    for i in range(1, 12, 2):
        for side in (-1, 1):
            k.set(X + side * (13 - i), hi - 1 + i - 1, z1 + 3, 'spruce_trapdoor[facing=south,half=top,open=true]')
    for u, v in ((0, 0), (1, 1), (0, 2), (-1, 1)):
        k.set(X + u, ridge + 1 + v, z1 + 3, ROPE)
    # The nail it hangs by.
    k.fill(X, ridge + 2, 4, X, ridge + 2, 9, 'iron_block')
    for u in (-1, 0, 1):
        for v in (-1, 0, 1):
            k.set(X + u, ridge + 2 + v, 10, 'polished_deepslate')
    k.fill(X - 1, ridge + 1, 8, X + 1, ridge + 1, 8, 'polished_deepslate')
    # The dial. It has four marks, and one hand that says he is nearly here.
    cy, z = 27, z1 + 1
    for u in range(-8, 9):
        for v in range(-8, 9):
            r = math.hypot(u, v)
            if r <= 7.4:
                k.set(X + u, cy + v, z, 'dark_oak_wood' if r > 6.3 else 'cc:cloud_chalk' if r > 4.4 else 'white_stained_glass')
            if r <= 4.4 and cy + v != 28:
                k.set(X + u, cy + v, z - 1, 'air')
            if 6.3 < r <= 7.4:
                k.set(X + u, cy + v, z + 1, 'dark_oak_wood' if (abs(u) + abs(v)) % 3 else 'gold_block')
    for n, (u, v) in enumerate(((5, 0), (0, -5), (-5, 0), (0, 5))):
        for i in range(n + 1):
            q = 2 * i - n
            k.set(X + (u if u else q), cy + (v if v else q), z, 'black_concrete')
    s.thread(k, [(X, cy, z + 1), (X - 3, cy + 5, z + 1)], 'black_concrete', soft=False)
    k.set(X, cy, z + 1, 'gold_block').set(X, cy, z + 2, 'polished_deepslate').set(X - 1, cy, z + 1, 'black_concrete').set(X, cy - 1, z + 1, 'black_concrete')
    # Over it the little doors, open, and the arm that runs him out.
    k.air(X - 2, 38, z1 - 1, X + 2, 42, z1)
    for side in (-1, 1):
        for y in range(38, 43):
            k.set(X + side * 3, y, z1 + 1, 'orange_concrete').set(X + side * 4, y, z1 + 2, 'orange_concrete')
        k.set(X + side * 4, 40, z1 + 3, 'gold_block')
    k.fill(X - 1, 37, z1, X + 1, 37, 26, 'dark_oak_planks')
    for zz in range(z1 + 1, 26, 2):
        k.fill(X - 1, 36, zz, X + 1, 36, zz, 'iron_block')
    k.set(X - 1, 38, z1 + 1, 'spruce_fence').set(X + 1, 38, z1 + 1, 'spruce_fence')
    doll(k, X, 38, 25, 'south')
    # Two weights like fir cones on their chains, one nearly down, and the pendulum, which stopped on its way to the left.
    for x, low, wz in ((X - 6, 9, 14), (X + 6, 3, 14)):
        k.fill(x, low + 9, wz, x, lo, wz, CHAIN)
        P = s.space(x - 4, low, wz - 4, x + 4, low + 9, wz + 4)
        cone = s.lathe(P, (x, low, wz), (x, low + 9, wz), [(0, 0.4), (0.12, 1.6), (0.4, 3.0), (0.7, 2.9), (0.9, 1.8), (1, 0.8)])
        s.put(k, P, cone, lambda a, b, d, x=x: 'stripped_dark_oak_wood' if (b + int(turn_of(a, d, x, 14) * 10)) % 2 else 'dark_oak_wood')
        for yy in range(low + 1, low + 9, 2):
            for i in range(5):
                a, d = polar(x, wz, i / 5 + yy / 10, 3.2)
                k.soft(a, yy, d, 'dark_oak_slab[type=top]')
    end = (X - 4, 7, 10)
    s.thread(k, [(X, lo, 10), end], 'stripped_spruce_wood', soft=False)
    k.wheel(end[0], end[1], end[2], 2.6, 'z', 'gold_block', 'gold_block', hub='gold_block')
    for u in range(-3, 4):
        for v in range(-3, 4):
            if math.hypot(u, v) <= 3.2:
                k.set(end[0] + u, end[1] + v, end[2], 'gold_block' if math.hypot(u, v) > 2.1 or not (u or v) else 'cut_copper')
    return k, X, lo, hi, ridge


def clock_inside(k, X, lo, hi, ridge):
    # The stair in the rock, with a door at its foot and one into each floor of the clock.
    winding(k, X, 3, 1, 36, 'spruce', 'stripped_spruce_log[axis=y]', turn=3)
    k.set(X, 1, 4, 'air')
    k.air(X - 1, 1, 5, X + 1, 3, 10)
    for x in (X - 2, X + 2):
        k.fill(x, 1, 6, x, 4, 9, 'stripped_spruce_wood')
        k.set(x, 3, 10, 'spruce_stairs[facing=north,half=top]').set(x, 4, 10, LAMP)
    k.fill(X - 2, 4, 6, X + 2, 4, 9, 'stripped_spruce_wood')
    for y in (21, 29, 37):
        k.air(X, y, 5, X, y + 1, 7)
        for z in (5, 6, 7):
            k.set(X, y - 1, z, PLANK)
    for y in (9, 15, 25, 33):
        k.air(X, y, 0, X, y + 1, 1)
        k.set(X, y, 1, 'iron_bars').set(X, y + 1, 1, 'iron_bars')
    # The works. Two drums for the chains, three wheels, the bench of the man who oils them.
    f = 21
    gear(k, X, f + 3, 13, 3, 'z', 'waxed_copper_block', 'waxed_cut_copper')
    gear(k, X + 5, f + 4, 13, 2, 'z', 'waxed_exposed_copper', 'waxed_exposed_cut_copper')
    gear(k, X - 5, f + 2, 13, 2, 'z', 'waxed_exposed_copper', 'waxed_exposed_cut_copper')
    for x in (X - 5, X, X + 5):
        k.soft(x, f, 13, 'polished_deepslate')
    for x in (X - 6, X + 6):
        k.fill(x - 1, f, 15, x + 1, f + 1, 16, ROPE).set(x, f + 2, 15, 'iron_block')
    k.set(6, f, 8, 'smithing_table').set(7, f, 8, 'barrel[facing=up]').set(7, f + 1, 8, 'candle[candles=2,lit=true]').set(6, f, 9, 'grindstone[face=floor,facing=east]')
    k.set(22, f, 8, 'barrel[facing=up]').set(21, f, 8, 'barrel[facing=south]').set(22, f + 1, 8, 'decorated_pot')
    for x in (8, 20):
        k.set(x, 27, 10, HANG)
    # Behind the dial: the two bellows that say his word for him, the bed, the lamp that lights the face.
    f = 29
    for x, block, h in ((X - 5, 'orange_wool', 2), (X + 5, 'orange_wool', 2)):
        k.fill(x - 1, f, 14, x + 1, f, 15, 'spruce_planks').fill(x - 1, f + 1, 14, x + 1, f + h, 15, block).fill(x - 1, f + h + 1, 14, x + 1, f + h + 1, 15, 'spruce_slab[type=bottom]')
        for i, d in enumerate((-1, 0, 1)):
            k.fill(x + d, f + h + 1, 16, x + d, f + h + 3 - i % 2 - (x > X), 16, 'waxed_cut_copper')
    k.set(X - 2, 35, 13, HANG).set(X + 2, 35, 13, HANG)
    k.bed(8, f, 9, 'west', 'orange').set(7, f, 10, 'barrel[facing=up]').set(7, f + 1, 10, LAMP)
    k.desk(19, f, 9, 'north', w=3, wood='dark_oak', things=('candle[candles=3,lit=true]', 'flower_pot', 'decorated_pot'))
    k.loot(21, f, 12, 'west', kind='barrel')
    k.note(X, f, 15, 'Rules of the Clock', 'It strikes every four minutes. There is no bird. There is a little man on a spring and what he says is sorry.\nThe left bellows says SOR. The right one says RY. Oil them on Sundays or he sounds as if he means it.',
           'We set it by him. Then he looked at it on the way past and set himself by it. Now nobody can say which of the two is right.', facing='north')
    # Under the roof: the spring, and out through the little doors along the arm.
    f = 37
    for z in range(8, 17):
        k.set(X - 3, f + 2 + (z % 2), z, 'iron_block').set(X + 3, f + 2 + (z % 2), z, 'iron_block')
    for x in (X - 3, X + 3):
        k.fill(x, f, 8, x, f + 1, 8, 'polished_deepslate').fill(x, f, 16, x, f + 1, 16, 'polished_deepslate')
    k.loot(X + 6, f, 10, 'west').set(X + 6, f, 11, 'barrel[facing=up]').set(X + 6, f + 1, 11, 'candle[candles=2,lit=true]').set(X - 6, f, 10, ROPE).set(X - 6, f, 11, 'barrel[facing=up]').set(X - 6, f + 1, 11, LAMP)
    k.stand(X - 5, f, 13, yaw=270, look='belayer')
    k.set(X, ridge - 2, 12, HANG).set(X, ridge - 1, 12, CHAIN)
    # The yard: benches to wait on, a brazier, the flags worn where people looked up.
    dirt = {'cc:ledge_flag': 5, 'cc:cliffrock': 1, 'gravel': 2}
    for x in range(29):
        for z in range(7, 30):
            r = math.hypot((x - X) / 1.05, (z - 15) / 1.0) + 1.5 * math.sin(x * 0.9 + z * 0.35)
            if r < 12.4:
                k.soft(x, 0, z, dirt)
    k.path([(X, 9), (X, 29)], 3, FLAG)
    for x in (X - 7, X - 4, X + 3, X + 6):
        k.bench(x + 1, 1, 24, 'north', 2)
    k.set(X - 1, 1, 21, 'polished_deepslate').set(X - 1, 2, 21, 'campfire[lit=true]')
    k.lamp(4, 1, 21, h=4).lamp(24, 1, 21, h=4)
    k.crates(20, 1, 9, n=5).set(6, 1, 10, ROPE).set(6, 1, 11, ROPE).set(7, 1, 10, ROPE).set(6, 2, 10, ROPE)
    return k


def cuckoo(c):
    finish(clock_inside(*clock(c)))


def billy(c):
    k = Potter(c.build('faller_billy', (39, 50, 38), 'a billy can as big as a house over a fire that never went out, kept hot by the crew that lives in it, in case he has time for a cup'), grain=(3.0, 2.0))
    X, Z, size = 19, 20, k.size
    lo, rim, R, top = 8, 23, 8.4, 45

    def tin(x, y, z):
        """Clean at the rim and black at the bottom, with the soot in tongues."""
        a = math.atan2(z - Z, x - X)
        soot = y - lo - 5.5 + 2.4 * math.sin(a * 5) + 1.2 * math.sin(a * 11 + 1)
        if soot < -2:
            return 'black_concrete' if (x + y + z) % 5 else 'coal_block'
        if soot < 1.4:
            return 'gray_concrete' if (x * 3 + y + z) % 4 else 'black_concrete'
        return 'smooth_stone' if (x + 2 * y + z) % 7 else 'light_gray_concrete'
    # The can: a flat bottom, a rolled rim, two ears for the wire.
    for x in range(size[0]):
        for z in range(size[2]):
            r = math.hypot(x - X, z - Z)
            if r > R + 1.2:
                continue
            for y in range(lo, rim + 1):
                if r <= R - 1.1:
                    k.set(x, y, z, PLANK if y in (lo, 15, 22) else 'air')
                elif r <= R or y == rim or y == lo + 1:
                    k.set(x, y, z, 'polished_andesite' if y == rim else tin(x, y, z))
            if r <= R - 0.6:
                k.set(x, lo - 1, z, 'black_concrete')
    for side in (-1, 1):
        x = X + side * 9
        k.fill(x, 18, Z - 1, x, 21, Z + 1, 'polished_andesite').set(x + side, 20, Z, 'iron_block')
    wire = [(X + 10 * math.cos(a), 20 + 18 * math.sin(a), Z) for a in np.linspace(0, math.pi, 30)]
    s.thread(k, wire, 'polished_deepslate', soft=False)
    # Three poles that meet over it, lashed at the head, and the hook.
    head = (X, top, Z)
    for foot in ((X, 0, 1), (1, 0, 32), (37, 0, 32)):
        far = tuple(head[i] + (head[i] - foot[i]) * 0.08 for i in range(3))
        P = s.span([foot, far], 2, size)
        s.put(k, P, s.limb(P, foot, far, 1.4, 1.05), 'spruce_log[axis=y]')
        k.disc(foot[0], 0, foot[2], 2.4, ROCK)
        for y0 in (12, 30):
            a, b = [tuple(foot[i] + (far[i] - foot[i]) * (y0 + d) / far[1] for i in range(3)) for d in (0, 1.5)]
            P = s.span([a, b], 3, size)
            s.put(k, P, s.limb(P, a, b, 1.7), ROPE)
    k.ball(X, top, Z, 2.4, ROPE)
    k.fill(X, 38, Z, X, top - 2, Z, 'polished_deepslate')
    # The fire: a ring of stones, five logs with their ends together, and the flames as high as the can.
    for x in range(size[0]):
        for z in range(size[2]):
            r = math.hypot(x - X, z - Z) + 1.5 * math.sin(x * 0.8 + z * 0.3) + 1.1 * math.sin(z * 0.9)
            if r < 17.5:
                k.soft(x, 0, z, {'coarse_dirt': 2, 'black_concrete_powder': 2, 'gravel': 2, 'cc:cliffrock': 1} if r < 11 else {'cc:ledge_flag': 4, 'coarse_dirt': 2, 'gravel': 2, 'cc:cliffrock': 1})
    for i in range(18):
        a = i / 18
        if near(a, 0.25) < 0.05:
            continue
        x, z = polar(X, Z, a, 11)
        k.rock(x, 0, z, 1.5 + 0.5 * math.sin(i * 2.3), ROCK)
    for i in range(5):
        a = i / 5 + 0.05
        A, B = (X + 9.6 * math.cos(a * TAU), 1.0, Z + 9.6 * math.sin(a * TAU)), (X + 2.0 * math.cos(a * TAU), 2.0, Z + 2.0 * math.sin(a * TAU))
        P = s.span([A, B], 3, size)
        s.put(k, P, s.drum(P, A, B, 1.6, 1.4), lambda x, y, z: 'black_concrete' if math.hypot(x - X, z - Z) < 4.5 else 'spruce_log[axis=y]' if math.hypot(x - X, z - Z) < 8.8 else 'stripped_spruce_wood')
    k.disc(X, 1, Z, 4.6, {'black_concrete_powder': 3, 'coal_block': 1, 'shroomlight': 1}).disc(X, 2, Z, 2.6, {'coal_block': 2, 'shroomlight': 1})
    for i in range(9):
        a, r, h = i / 9 + 0.03, 0 if i == 8 else 3.2 + (i % 3) * 0.8, 7 if i == 8 else 4 + (i * 5) % 4
        x, z = X + r * math.cos(a * TAU), Z + r * math.sin(a * TAU)
        P = s.span([(x, 1, z), (x, h, z)], 3, size)
        body = s.lathe(P, (x, 0.5, z), (x + 0.8 * math.sin(i), min(h, 7.4), z + 0.8 * math.cos(i)), [(0, 1.8), (0.35, 1.6), (0.7, 0.9), (1, 0.3)])
        s.put(k, P, body, lambda u, y, w: 'shroomlight' if y < 3 else 'yellow_stained_glass' if y < 5 else 'orange_stained_glass', soft=True)
    return k, X, Z, lo, rim, R


def billy_inside(k, X, Z, lo, rim, R):
    # The way up to the door through the smoke, and the door.
    s.stair(k, X - 1, 1, 37, 'north', 8, 3, 'spruce_stairs', posts='stripped_spruce_log[axis=y]')
    k.air(X - 1, 9, 26, X + 1, 11, 30)
    for x in (X - 2, X + 2):
        k.fill(x, 9, 27, x, 12, 29, 'stripped_spruce_wood')
        k.set(x, 13, 29, LAMP)
    k.fill(X - 2, 8, 27, X + 2, 8, 29, PLANK).fill(X - 1, 12, 27, X + 1, 12, 29, 'stripped_spruce_wood')
    # Portholes, and the stair that goes up round the inside of the tin.
    for f in (10, 17):
        for a in (0.0, 0.12, 0.38, 0.5, 0.63, 0.75, 0.87):
            for w in (-0.02, 0.0, 0.02):
                for r in (R - 0.9, R - 0.2):
                    x, z = polar(X, Z, a + w, r)
                    for y in (f, f + 1, f + 2):
                        if (w == 0.0 or y == f + 1) and k.get(x, y, z) not in (None, 'air'):
                            k.set(x, y, z, 'orange_stained_glass_pane' if r > R - 0.5 else 'air')
    helix(k, X, Z, 5.0, 6.8, 9, 16, 'spruce_slab', turn=-0.36, per=14, rail='spruce_fence')
    helix(k, X, Z, 5.0, 6.8, 16, 23, 'spruce_slab', turn=0.14, per=14, rail='spruce_fence')
    # The mess. The floor is warm. Nobody has ever had to light a stove.
    for u in range(-2, 3):
        for v in range(-2, 3):
            if math.hypot(u, v) <= 2.3:
                k.set(X + u, lo, Z + v, 'orange_stained_glass').set(X + u, lo - 1, Z + v, 'shroomlight')
    f = lo + 1
    k.fill(X + 3, f, Z - 3, X + 3, f, Z + 2, 'spruce_slab[type=top]').set(X + 3, f + 1, Z - 3, 'flower_pot').set(X + 3, f + 1, Z - 1, 'flower_pot').set(X + 3, f + 1, Z + 1, 'candle[candles=3,lit=true]').set(X + 3, f + 1, Z + 2, 'flower_pot')
    for z in (Z - 3, Z - 1, Z + 1):
        k.chair(X + 4, f, z, 'west')
    for a, block in ((0.02, 'barrel[facing=up]'), (0.06, 'barrel[facing=up]'), (0.93, 'cauldron'), (0.97, 'furnace[facing=west]')):
        x, z = polar(X, Z, a, 6.4)
        k.soft(x, f, z, block)
    for x in range(X - 2, X + 3):
        if k.get(x, f, Z - 6) in (None, 'air'):
            k.set(x, f, Z - 6, 'barrel[facing=south]').set(x, f + 1, Z - 6, 'decorated_pot' if x % 2 else 'flower_pot')
    k.loot(X - 4, f, Z - 4, 'south', kind='barrel')
    k.note(X + 1, f, Z + 4, 'The Tea Rule', 'Somebody must always have a cup ready. He has had 31 so far. He takes two sugars and cannot stop to say so.\nWe know because he says it over five laps.',
           'Lap one: "Two."\nLap two: "Sugars."\nLap three: "If it is no."\nLap four: "Trouble."\nLap five: "Sorry."', facing='north')
    k.fill(X, 13, Z, X, 14, Z, CHAIN).set(X, 12, Z, HANG)
    # The bunks, feet to the middle.
    f = 16
    for a, way in ((0.75, 'north'), (0.0, 'east'), (0.5, 'west')):
        x, z = polar(X, Z, a, 5)
        dx, dz = k.way(way, 1)
        if k.get(x, f, z) in (None, 'air') and k.get(x + dx, f, z + dz) in (None, 'air') and k.get(x, f - 1, z) not in (None, 'air') and k.get(x + dx, f - 1, z + dz) not in (None, 'air'):
            k.bed(x, f, z, way, 'orange')
            sx, sz = k.way(way, 0, 1)
            k.soft(x + sx, f, z + sz, 'barrel[facing=up]')
    k.disc(X, f, Z, 1.6, 'orange_carpet').set(X, 21, Z, HANG)
    k.stand(X + 1, f, Z + 4, yaw=180, look='belayer')
    k.set(X - 3, f, Z - 3, 'spruce_slab[type=top]').set(X - 3, f + 1, Z - 3, 'candle[candles=2,lit=true]')
    # The rim: benches in the steam, the kettle bell, and the arm that holds his cup out over the edge.
    f = 23
    for a in (0.6, 0.68, 0.76, 0.32):
        x, z = polar(X, Z, a, 6.2)
        if k.get(x, f, z) in (None, 'air') and k.get(x, f - 1, z) not in (None, 'air'):
            k.chair(x, f, z, look(a))
    k.set(X, f, Z, 'stripped_spruce_wood').set(X, f + 1, Z, 'bell[attachment=floor,facing=north]')
    k.set(X - 1, f, Z - 3, 'barrel[facing=up]').set(X - 1, f + 1, Z - 3, 'decorated_pot').set(X - 2, f, Z - 3, 'barrel[facing=up]').set(X - 2, f + 1, Z - 3, LAMP)
    z0 = Z - 4
    k.air(X + 5, 23, z0, X + 9, 26, z0 + 1).fill(X + 5, 22, z0, X + 6, 22, z0 + 1, PLANK)
    k.fill(X + 5, 23, z0, X + 5, 23, z0 + 1, 'spruce_slab[type=bottom]').fill(X + 6, 23, z0, X + 13, 23, z0 + 1, PLANK)
    for x in range(X + 7, X + 13):
        for z in (z0 - 1, z0 + 2):
            k.set(x, 23, z, 'stripped_spruce_wood').set(x, 24, z, 'spruce_fence')
    for z in (z0 - 1, z0 + 2):
        s.thread(k, [(X + 8, 15, z), (X + 12, 22, z)], 'stripped_spruce_wood')
    cx, cz = X + 15.5, z0 + 0.5
    for x in range(X + 11, X + 20):
        for z in range(z0 - 4, z0 + 6):
            r = math.hypot(x - cx, z - cz)
            if r <= 4.0:
                k.set(x, 18, z, 'white_concrete')
                for y in range(19, 28):
                    if r > 2.9:
                        k.set(x, y, z, 'blue_concrete' if y == 27 else 'white_concrete')
                    else:
                        k.set(x, y, z, 'white_concrete' if y < 20 else 'brown_concrete' if y < 24 else 'air')
    k.air(X + 11, 24, z0, X + 13, 27, z0 + 1).fill(X + 11, 23, z0, X + 13, 23, z0 + 1, 'white_concrete')
    for y, z in ((21, 5), (21, 6), (22, 6), (23, 6), (24, 6), (25, 6), (25, 5)):
        k.set(X + 15, y, z0 + z, 'white_concrete').set(X + 16, y, z0 + z, 'white_concrete')
    k.loot(X + 17, 24, z0 + 1, 'west').set(X + 16, 24, z0 - 1, 'candle[candles=1,lit=true]')
    # The lid, leaning on a pole with the firewood dry under it, and the yard.
    P = s.space(0, 0, 0, 16, 22, 36)
    lid = s.drum(P, (6.2, 7.8, 19.0), (7.2, 8.2, 19.0), 8.6)
    s.put(k, P, lid, lambda x, y, z: 'polished_andesite' if math.hypot(y - 7.8, z - 19) > 7.2 else 'spruce_planks' if math.hypot(y - 7.8, z - 19) < 1.5 else 'smooth_stone', soft=True)
    for y, n in ((1, 4), (2, 3), (3, 2)):
        for i in range(n):
            k.fill(1, y, 14 + i * 2 + (y - 1), 4, y, 14 + i * 2 + (y - 1), 'spruce_log[axis=x]')
    k.crates(31, 1, 28, n=6).set(32, 1, 24, 'spruce_log[axis=y]').set(32, 1, 22, 'spruce_log[axis=y]').set(33, 1, 23, 'spruce_slab[type=bottom]')
    k.path([(X, 37), (X, 31)], 3, FLAG)
    k.lamp(X + 5, 1, 35, h=4).lamp(X - 5, 1, 35, h=4)
    return k


def tea(c):
    finish(billy_inside(*billy(c)))


def draw(c):
    station(c)
    winch(c)
    ropes(c)
    ledge(c)
    cuckoo(c)
    tea(c)
