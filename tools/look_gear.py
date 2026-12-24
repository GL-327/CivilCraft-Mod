"""Bows, crossbows, the fishing rod, shears, flint and steel and the buckets of the look pack.

A bow is upright with its belly to the left, where the arrow points, and the string on the right. A crossbow points up, with its deck
towards +z. Both keep every step of the vanilla draw: the limbs bend and the string goes back with it.
"""

import math
import os

from look_kit import (BOW, CROSSBOW, HANDHELD, ROD, RAMPS, VANILLA_CROSSBOW, VANILLA_HOLD, VANILLA_ROD, Model, board, close_up, first_person, grain,
                      hands, item_definition, legend, model_sheet, plain, quads_of, rgb, rng, swapped, third_person, vanilla_tree, wound)

RAMPS.update({k: [rgb(c) for c in v.split()] for k, v in {
    'steel': 'f6f6f6 dcdcdc c0c0c0 a5a5a5 8a8a8a 6d6d6d 4e4e4e 363636',
    'shear': 'd1786a b05848 924838 74382c 5e2e21 482218 331711 1f0d0a',
    'water': '86a8ff 5f87f5 4a72ea 3a61dc 2f56cf 2650c4 1f43a8 183488',
    'lava': 'fff0a0 f2d95a eea23c e3802f d65a28 c24324 932f1c 5f2115',
    'milk': 'ffffff f7fbfb e8f3f5 d6e8ed bfd9e2 a6c4d0 8aa9b6 6d8b98',
    'powder': 'ffffff effcfc d9f5f6 bfe9ec a2dbe0 84c8d0 66b0ba 4c8f99',
    'murk': '4f9c8c 3b8575 2f7365 266256 1f5248 19433b 13342e 0d2521',
    'cod': 'e2c9a0 cfae80 ba9466 a17b50 86643f 6b4e31 513a25 382819',
    'salmon': 'd98d84 c8584c b0302c 7f8f78 5d7264 495c50 37473e 26322c',
    'puffer': 'fff3c2 ffdc5a f5b72c e29a1c c47d14 9d620f 754810 4d2f0b',
    'fin': '9ad8ea 6cbdd6 4ea3c0 3c88a5 2f6d87 245569 1a3f4e 112a35',
    'tropic': 'fff4ea ffb27a fb8236 ee651d d04e14 a83c10 7e2c0d 561d09',
    'axolotl': 'ffe6f2 fccde4 f6aed2 ee8bbd dd5fa0 c03f80 962c61 6b1e45',
    'tadpole': '8a6546 6f4f35 5b3f2a 4a3222 3b271a 2d1d13 20140d 140c08',
    'sulfur': 'fffbd2 f8f0a8 ece186 dccb67 c0a94c 94803a 6a5b2b 443a1c',
    'shell': 'c39a7e a97d62 8f664d 78533d 62422f 4c3224 37241a 241710',
}.items()})


def string(m, x0, y0, x1, y1, z=8.0):
    m.beam(x0, y0, x1, y1, 0.5, 0.5, 'string', zc=z, tone=3)


# bow

def bow(name, bend, nock=None):
    """bend: 0 at rest to 1 at full draw. nock: where the string is held, or None when it is straight."""
    m = Model(name)
    wood, back = grain(RAMPS['stick'], 1, 'limb'), grain(RAMPS['stick'], 3, 'back')
    tip = (8.2 + 1.9 * bend, 9.2 - 1.6 * bend)
    for s in (1, -1):
        pts = [(2.0, 2.0), (2.5 + 0.2 * bend, 5.0), (4.4 + 0.6 * bend, 7.7 - 0.6 * bend), tip]
        for i, (wide, deep) in enumerate(((2.3, 2.2), (2.0, 1.9), (1.6, 1.5))):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            m.beam(x0, 8 + s * y0, x1, 8 + s * y1, wide, deep, wood, over=0.35)
            # A darker strip on the side of the string, as the belly of a bow is.
            nx, ny = (y1 - y0), -(x1 - x0)
            n = math.hypot(nx, ny)
            o = wide / 2 - 0.1
            m.beam(x0 + nx / n * o, 8 + s * (y0 + ny / n * o), x1 + nx / n * o, 8 + s * (y1 + ny / n * o), 0.6, deep * 0.7, back)
        # The nock turns forward past the string.
        m.beam(tip[0] - 0.5, 8 + s * (tip[1] - 0.2), tip[0] + 0.2, 8 + s * (tip[1] + 1.5), 1.1, 1.2, 'stick', tone=4)
        m.beam(tip[0] - 0.2, 8 + s * (tip[1] - 0.35), tip[0] + 0.1, 8 + s * (tip[1] + 0.35), 1.4, 1.6, 'steel', tone=4)
        m.beam(2.05, 8 + s * 2.2, 2.2, 8 + s * 3.0, 2.8, 2.7, 'steel', tone=4)      # binding above and below the grip
    m.rod(5.8, 10.2, 2.5, wound(RAMPS['leather'], 2, 1, 0), cx=2.0, deep=2.6)
    if nock is None:
        string(m, tip[0], 8 - tip[1], tip[0], 8 + tip[1])
    else:
        string(m, tip[0], 8 - tip[1], nock, 8)
        string(m, tip[0], 8 + tip[1], nock, 8)
        z, tail, head = 8.7, nock + 0.3, nock - 14.6
        m.box(head + 2, 7.55, z - 0.45, tail, 8.45, z + 0.45, grain(RAMPS['stick'], 0, 'arrow'))
        m.box(head + 1, 7.0, z - 0.35, head + 2.6, 9.0, z + 0.35, 'iron', tone=2)
        m.box(head, 7.5, z - 0.3, head + 1.1, 8.5, z + 0.3, 'iron', tone=1)
        m.box(tail - 3.4, 6.7, z - 0.15, tail - 0.8, 9.3, z + 0.15, 'white', tone=1)
        m.box(tail - 3.4, 7.85, z - 1.3, tail - 0.8, 8.15, z + 1.3, 'white', tone=2)
    m.display = BOW
    return m


# crossbow

def crossbow(name, bend, back, load=None):
    """bend: how far the limbs are drawn. back: how far the string is pulled along the deck."""
    m = Model(name)
    oak = RAMPS['oak']
    m.box(6.4, -0.5, 6.4, 9.6, 14.0, 8.9, grain(oak, 3, 'tiller'))
    m.box(6.0, -5.2, 5.0, 10.0, -0.4, 9.1, grain(oak, 4, 'butt'))
    m.box(6.3, -1.4, 5.6, 9.7, 1.4, 6.6, grain(oak, 4, 'neck'))
    m.box(5.8, -6.0, 4.8, 10.2, -5.0, 9.3, 'steel', tone=5)
    for x in (6.7, 8.6):                                                         # the two rails the bolt lies between
        m.box(x, 0.8, 8.9, x + 0.7, 14.6, 9.6, grain(oak, 1, 'rail'))
    m.box(7.6, 2.2, 4.4, 8.4, 3.0, 6.6, 'steel', tone=4)                         # trigger
    m.box(7.6, 1.0, 4.2, 8.4, 5.2, 4.8, 'steel', tone=5)
    m.box(7.6, 4.6, 4.8, 8.4, 5.2, 6.6, 'steel', tone=5)
    m.box(7.1, 2.6, 8.8, 8.9, 4.0, 10.0, 'steel', tone=3)                        # the nut that holds the string
    m.box(5.5, 11.6, 6.9, 10.5, 14.4, 9.3, 'steel', tone=4)                      # where the limbs are bound in
    m.stud(6.3, 13, 4.0, 'steel', 0.9, 1)
    m.stud(9.7, 13, 4.0, 'steel', 0.9, 1)
    for x in (6.2, 9.0):                                                         # stirrup
        m.box(x, 14.4, 7.5, x + 0.8, 16.6, 8.5, 'steel', tone=4)
    m.box(6.2, 16.0, 7.5, 9.8, 16.8, 8.5, 'steel', tone=3)
    tip = (-0.6 + 1.5 * bend, 10.8 - 1.7 * bend)
    for s in (1, -1):
        def at(x):
            return 8 + s * (8 - x)
        pts = [(6.0, 13.0), (2.6 + 0.3 * bend, 12.6 - 0.4 * bend), tip]
        for i, (wide, deep) in enumerate(((2.1, 1.8), (1.6, 1.5))):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            m.beam(at(x0), y0, at(x1), y1, wide, deep, grain(oak, 1, 'arm'), zc=8.4, over=0.3)
        m.beam(at(tip[0] + 0.5), tip[1] + 0.3, at(tip[0] - 0.5), tip[1] - 0.3, 2.0, 1.9, 'steel', zc=8.4, tone=3)
        string(m, at(tip[0]), tip[1], 8, back, 9.3)
    if load == 'arrow':
        m.box(7.55, back, 9.3, 8.45, 16.2, 10.2, grain(RAMPS['stick'], 0, 'bolt'))
        m.box(7.0, 15.6, 9.4, 9.0, 17.2, 10.1, 'iron', tone=2)
        m.box(7.5, 17.0, 9.45, 8.5, 18.2, 10.05, 'iron', tone=1)
        m.box(6.7, back + 0.8, 9.6, 9.3, back + 3.4, 9.9, 'white', tone=1)
        m.box(7.85, back + 0.8, 9.6, 8.15, back + 3.4, 11.1, 'white', tone=2)
    elif load == 'rocket':
        def paper(side, w, h):
            r = RAMPS['red']
            return [[r[2 + (x == w - 1) - (x == 0)] if y % 4 < 3 else RAMPS['white'][1 + (x == w - 1)] for x in range(w)] for y in range(h)]
        m.box(6.6, back + 1.6, 9.2, 9.4, back + 9.6, 12.0, paper)
        m.box(6.9, back + 9.6, 9.5, 9.1, back + 10.8, 11.7, 'red', tone=1)
        m.box(7.4, back + 10.8, 10.0, 8.6, back + 12.0, 11.2, 'red', tone=0)
        m.box(7.8, back - 0.4, 10.4, 8.2, back + 1.6, 10.8, 'cord', tone=3)
    m.display = CROSSBOW
    return m


# fishing rod

def fishing_rod(name, line):
    m = Model(name)
    m.rod(-1.6, 3.2, 2.1, grain(RAMPS['cork'], 1, 'cork'))
    m.rod(-2.4, -1.4, 2.5, 'dark', tone=2)
    m.rod(3.0, 3.8, 2.5, 'steel', tone=4)
    m.rod(3.6, 10.0, 1.6, grain(RAMPS['stick'], 1, 'butt'))
    m.rod(9.8, 14.6, 1.2, grain(RAMPS['stick'], 1, 'middle'))
    m.rod(14.4, 18.8, 0.8, grain(RAMPS['stick'], 0, 'tip'))
    for y, w in ((6.0, 2.0), (9.6, 1.9), (14.2, 1.5)):
        m.rod(y, y + 0.7, w, wound(RAMPS['red'], 3))
    # The reel hangs under the grip: a drum between two plates, with its crank.
    m.box(8.9, 4.2, 7.0, 10.0, 5.2, 9.0, 'steel', tone=4)
    m.box(9.4, 3.2, 7.1, 12.2, 6.0, 8.9, wound(RAMPS['string'], 2, 1, 0))
    for z in (6.6, 8.9):
        m.box(9.1, 2.9, z, 12.5, 6.3, z + 0.5, 'steel', tone=2)
    m.box(10.5, 4.3, 9.4, 11.1, 4.9, 10.4, 'steel', tone=5)
    m.box(10.5, 4.3, 10.0, 13.0, 4.9, 10.5, 'steel', tone=3)
    m.box(12.3, 4.1, 10.4, 13.1, 5.1, 11.6, grain(RAMPS['oak'], 2, 'knob'))
    for y, s in ((8.2, 1.1), (12.4, 0.9), (16.4, 0.7), (18.5, 0.7)):              # eyes for the line
        m.box(8.2, y - s / 2, 7.7, 8.8 + s, y + s / 2, 8.3, 'steel', tone=2)
    string(m, 9.6, 5.8, 9.2, 8.2)
    string(m, 9.2, 8.2, 9.1, 12.4)
    string(m, 9.1, 12.4, 8.9, 18.5)
    if line:
        string(m, 9.0, 18.5, 14.4, 11.6)
        m.rbox(14.9, 11.0, 8, 1.7, 1.7, 1.7, lambda side, w, h: [[RAMPS['red'][1 + x] if y < (h + 1) // 2 else RAMPS['white'][1 + x] for x in range(w)] for y in range(h)], 'z', 38)
        string(m, 15.3, 10.4, 16.4, 8.9)
        m.beam(16.3, 9.2, 16.9, 8.0, 0.5, 0.5, 'steel', tone=2)
        m.beam(16.9, 8.1, 16.0, 7.5, 0.5, 0.5, 'steel', tone=2)
        m.beam(16.0, 7.4, 15.7, 8.3, 0.5, 0.5, 'steel', tone=1)
    m.display = ROD
    return m


# shears, flint and steel

LAID = hands(((0, 0, -45), (0, 3, 1), 0.55), ((0, -90, -20), (1.13, 3.2, 1.13), 0.68))
SMALL = hands(((0, 0, 0), (0, 3, 1), 0.55), ((0, -90, 25), (1.13, 3.2, 1.13), 0.68))


def shears(name):
    m = Model(name)
    key = legend('shear', 'steel')
    for s, z in ((1, 8.45), (-1, 7.55)):
        def at(x):
            return 8 + s * x

        def blade(side, w, h, s=s):
            """Bright along the ground edge, darker towards the back."""
            tones = (0, 2, 3) if s > 0 else (3, 2, 0)
            return [[RAMPS['steel'][min(7, tones[min(2, x * 3 // max(1, w - 1) if w > 1 else 1)] + (side in ('north', 'east')))] for x in range(w)] for _ in range(h)]
        m.beam(at(-1.0), 7.0, at(0.5), 13.4, 2.6, 0.8, blade, zc=z)
        m.beam(at(0.45), 13.2, at(0.95), 15.6, 1.9, 0.7, blade, zc=z)
        m.beam(at(0.95), 15.4, at(1.25), 17.0, 1.0, 0.6, 'steel', zc=z, tone=1)
        m.beam(at(-0.9), 7.6, at(-2.2), 5.4, 1.9, 1.4, 'shear', zc=z, tone=2)
        m.relief('''
.123.
12.34
2...4
2...5
3...5
34.56
.456.''', '3', key, x0=2.2 if s > 0 else 8.8, top=6.4, zc=8.0 + s * 0.2)
    m.stud(8, 9.6, 2.3, 'steel', 1.6, 4)
    m.stud(8, 9.6, 2.7, 'steel', 0.7, 1)
    m.display = LAID
    return m


def flint_and_steel(name):
    m = Model(name)
    m.relief('''
.1223.
012334
12..45
12....
23....
23..45
234455
.3455.''', '4', legend('steel'), x0=1.0, top=15.6)
    m.relief('''
..12.
.1234''', '5', legend('steel'), x0=1.2, top=16.2)
    m.relief('''
...12...
..1235..
.112346.
11224567
12334567
.2345667
..34567.''', '''
...22...
..4664..
.468864.
46899864
46899864
.4688864
..46664.''', legend('dark'), x0=6.4, top=9.2, zc=8.2)
    m.rbox(9.2, 6.6, 9.8, 1.6, 1.2, 0.8, 'dark', 'z', 25, tone=0)                                  # a fresh flake scar
    m.rbox(11.4, 4.6, 9.7, 1.4, 1.0, 0.8, 'dark', 'z', -30, tone=1)
    m.display = SMALL
    return m


# buckets

# In the hand the bail is in the fist and the bucket hangs straight down from it. In the first person it is tipped so that one sees into it.
CARRIED = hands(((72, 25, 0), (0, -4.0, -6.2), 0.62), ((30, 24, -5), (1.4, 2.9, 0.4), 0.52))
ROUND = (4, 2, 1, 1, 2, 3, 3, 4, 5, 6)


def staves(shift=0, hoop=()):
    """The side of a bucket: columns that run from lit to shaded so that a square one looks round, with a hoop or two."""
    def paint(side, w, h):
        base = shift + {'north': 1, 'east': 1}.get(side, 0)
        ramp = RAMPS['steel']
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                t = ROUND[min(9, int((x + 0.5) * 10 / w))] + base
                if y in hoop:
                    t -= 1
                elif y - 1 in hoop:
                    t += 1
                row.append(ramp[max(0, min(7, t))])
            out.append(row)
        return out
    return paint


def pool(ramp, seed, low=1, high=4):
    """A still liquid: soft patches of a few tones with a bright fleck or two."""
    def paint(side, w, h):
        r = rng('pool', seed, side)
        waves = [(r.random() * 6, r.random() * 6, 0.7 + r.random() * 0.5) for _ in range(3)]
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                v = sum(math.sin(x * f + a) + math.cos(y * f + b) for a, b, f in waves) / 6
                row.append(RAMPS[ramp][max(0, min(7, int(round(low + (high - low) * (0.5 + v * 0.8)))))])
            out.append(row)
        for _ in range(2):
            out[r.randrange(h)][r.randrange(w)] = RAMPS[ramp][max(0, low - 1)]
        return out
    return paint


def dots(ramp, tone, marks):
    """A plain box face with single pixels set: {side: {(x, y): colour}}."""
    base = plain(RAMPS[ramp], tone)

    def paint(side, w, h):
        rows = [list(r) for r in base(side, w, h)]
        for (x, y), c in marks.get(side, {}).items():
            if y < h and x < w:
                rows[y][x] = rgb(c)
        return rows
    return paint


EYE = '101014'


def filling(m, kind):
    level = 12.5
    if kind == 'water' or kind in ('cod', 'salmon', 'pufferfish', 'tropical_fish', 'axolotl'):
        m.box(4.4, 10.4, 4.4, 11.6, level, 11.6, pool('water', kind), skip=('north', 'south', 'east', 'west', 'down'))
    elif kind == 'lava':
        m.box(4.4, 10.4, 4.4, 11.6, level, 11.6, pool('lava', kind, 1, 5), glow=True, skip=('north', 'south', 'east', 'west', 'down'))
        m.box(5.4, 9.0, 12.3, 6.4, 13.9, 13.4, 'lava', tone=4, glow=True)                         # a run over the lip
        m.box(5.4, 7.4, 12.3, 6.4, 8.2, 13.0, 'lava', tone=5, glow=True)
    elif kind == 'milk':
        m.box(4.4, 10.8, 4.4, 11.6, level, 11.6, pool('milk', kind, 0, 2), skip=('north', 'south', 'east', 'west', 'down'))
    elif kind == 'powder_snow':
        m.box(4.0, 11.0, 4.0, 12.0, 14.2, 12.0, pool('powder', kind, 0, 3))
        m.box(4.9, 14.2, 5.1, 11.2, 15.5, 11.0, pool('powder', 'b', 0, 3))
        m.box(6.2, 15.5, 6.4, 9.8, 16.4, 9.8, pool('powder', 'c', 0, 2))
        m.box(8.6, 10.6, 12.3, 9.8, 13.9, 13.5, 'powder', tone=2)
    elif kind == 'tadpole':
        m.box(4.4, 10.4, 4.4, 11.6, level, 11.6, pool('murk', kind, 1, 4), skip=('north', 'south', 'east', 'west', 'down'))
        m.rbox(7.4, 12.7, 8.4, 2.6, 1.8, 2.4, dots('tadpole', 1, {'south': {(0, 0): EYE}, 'west': {(0, 0): EYE, (1, 0): EYE}}), 'y', 30)
        m.rbox(9.6, 12.6, 7.2, 2.6, 1.2, 0.4, 'tadpole', 'y', 30, tone=3)
    if kind in ('cod', 'salmon', 'tropical_fish'):
        ramp = {'cod': 'cod', 'salmon': 'salmon', 'tropical_fish': 'tropic'}[kind]

        def scales(side, w, h):
            t = RAMPS[ramp]
            out = []
            for y in range(h):
                row = []
                for x in range(w):
                    if kind == 'tropical_fish':
                        row.append(t[0] if x in (2, 5) and side != 'down' else t[3 + (y > h // 2)])
                    elif kind == 'salmon':
                        row.append(t[4 + (y == 0) - (side == 'down') * 3] if y < h - 1 else t[1 + x % 2])
                    else:
                        row.append(t[(3 if y == 0 else 2 if y < h - 1 else 0) + ((x * 5 + y * 3) % 7 == 0)])
                out.append(row)
            return out
        turn = 24
        o = (8.0, 12.6, 8.0)

        def part(x0, y0, z0, x1, y1, z1, paint, **more):
            m.box(x0, y0, z0, x1, y1, z1, paint, turn=('z', -turn, o), **more)
        part(4.6, 10.8, 6.4, 11.4, 14.6, 9.6, scales)
        part(2.8, 11.1, 6.7, 4.8, 14.2, 9.3, dots(ramp, 2 if kind != 'salmon' else 4, {'south': {(1, 0): EYE}, 'north': {(0, 0): EYE}}))
        part(5.8, 14.4, 7.8, 9.4, 15.8, 8.2, ramp, tone=4)
        part(11.2, 11.0, 7.8, 13.2, 14.4, 8.2, ramp, tone=3 if kind != 'salmon' else 2)
        part(6.0, 10.6, 9.5, 7.8, 11.8, 10.6, ramp, tone=4)
    elif kind == 'pufferfish':
        m.box(5.2, 10.8, 5.2, 10.8, 15.8, 10.8, lambda side, w, h: [[RAMPS['puffer'][(0 if y > h - 3 else 2) + ((x * 3 + y * 5) % 4 == 0) + (side in ('north', 'east'))]
                                                                    for x in range(w)] for y in range(h)])
        for z in (10.7, 5.1):
            for x in (6.0, 9.0):
                m.box(x, 13.4, z, x + 1.0, 14.6, z + 0.25, EYE)
        m.box(7.2, 12.0, 10.7, 8.8, 12.9, 11.1, 'puffer', tone=5)
        for x, y, z in ((5.6, 15.8, 5.6), (10.0, 15.8, 5.6), (5.6, 15.8, 10.0), (10.0, 15.8, 10.0), (7.7, 15.8, 7.7), (4.6, 14.6, 7.7), (10.8, 14.6, 7.7), (7.7, 14.9, 10.8)):
            m.box(x, y, z, x + 0.6, y + 0.8, z + 0.6, 'puffer', tone=4)
        for x0, x1 in ((3.4, 5.2), (10.8, 12.6)):
            m.box(x0, 13.0, 7.8, x1, 14.8, 8.2, 'fin', tone=2)
    elif kind == 'axolotl':
        m.box(4.8, 11.0, 5.4, 11.2, 14.8, 10.6, dots('axolotl', 1, {'south': {(0, 1): '5a2f86', (5, 1): '5a2f86', (2, 2): 'dd5fa0', (3, 2): 'dd5fa0'}}))
        for s in (-1, 1):
            for y, up in ((14.6, 38), (13.2, 5), (12.0, -25)):
                m.rbox(8 + s * 4.3, y, 7.4, 2.4, 0.7, 0.6, 'axolotl', 'z', s * up, tone=5)
        m.box(5.0, 11.4, 11.8, 6.4, 14.1, 13.4, 'axolotl', tone=3)                                 # its hands over the rim
        m.box(9.6, 11.4, 11.8, 11.0, 14.1, 13.4, 'axolotl', tone=3)
        m.box(7.6, 14.8, 5.4, 8.4, 15.7, 9.6, 'axolotl', tone=5)
    elif kind == 'sulfur_cube':
        def pits(side, w, h):
            r = rng('sulfur', side)
            rows = [[RAMPS['sulfur'][1 + (y > h // 2) + (side in ('north', 'east'))] for _ in range(w)] for y in range(h)]
            for _ in range(5):
                x, y = r.randrange(w), r.randrange(h)
                rows[y][x] = RAMPS['sulfur'][4]
                rows[y - 1][x] = RAMPS['sulfur'][0]
            return rows
        m.box(4.7, 10.2, 4.7, 11.3, 15.8, 11.3, pits)
        for x in (4.5, 10.4):
            for z in (4.5, 10.4):
                m.box(x, 13.4, z, x + 1.2, 16.2, z + 1.2, 'shell', tone=1)
        m.box(6.0, 13.2, 11.2, 7.2, 14.4, 11.6, 'shell', tone=3)
        m.box(8.8, 13.2, 11.2, 10.0, 14.4, 11.6, 'shell', tone=3)
        m.box(8.6, 9.4, 12.3, 9.6, 13.9, 13.4, 'sulfur', tone=2)


def bucket(name, kind=None):
    m = Model(name)
    m.box(4.8, 2.0, 4.8, 11.2, 3.0, 11.2, staves(2))
    for lo, hi, y0, y1, hoop in ((4.2, 11.8, 2.8, 6.6, (0,)), (3.7, 12.3, 6.4, 12.6, (4,))):
        paint = staves(0, hoop)
        for z0, z1, inner in ((lo, lo + 1, 'south'), (hi - 1, hi, 'north')):
            m.box(lo, y0, z0, hi, y1, z1, lambda side, w, h, inner=inner, paint=paint: paint(side, w, h) if side != inner else [[RAMPS['steel'][5]] * w for _ in range(h)])
        for x0, x1, inner in ((lo, lo + 1, 'east'), (hi - 1, hi, 'west')):
            m.box(x0, y0, lo + 1, x1, y1, hi - 1, lambda side, w, h, inner=inner, paint=paint: paint(side, w, h) if side != inner else [[RAMPS['steel'][5]] * w for _ in range(h)])
    for z0, z1 in ((3.2, 4.6), (11.4, 12.8)):
        m.box(3.2, 12.4, z0, 12.8, 13.6, z1, 'steel', tone=1)
    for x0, x1 in ((3.2, 4.6), (11.4, 12.8)):
        m.box(x0, 12.4, 4.6, x1, 13.6, 11.4, 'steel', tone=1)
    # The bail: two ears, a bent wire and a turned wooden grip.
    for s in (-1, 1):
        def at(x):
            return 8 + s * x
        m.box(at(4.5), 11.6, 7.2, at(5.6), 14.4, 8.8, 'steel', tone=4)
        m.beam(at(5.1), 13.6, at(4.2), 17.4, 0.6, 0.6, 'steel', tone=5, over=0.1)
        m.beam(at(4.2), 17.4, at(1.8), 19.2, 0.6, 0.6, 'steel', tone=5, over=0.15)
    m.box(5.8, 18.6, 7.4, 10.2, 19.8, 8.6, grain(RAMPS['stick'], 1, 'bail'))
    if kind:
        filling(m, kind)
    else:
        m.box(4.6, 3.0, 4.6, 11.4, 3.4, 11.4, 'steel', tone=5, skip=('north', 'south', 'east', 'west', 'down'))
    m.display = CARRIED
    return m


BUCKETS = {'bucket': None, 'water_bucket': 'water', 'lava_bucket': 'lava', 'milk_bucket': 'milk', 'powder_snow_bucket': 'powder_snow', 'cod_bucket': 'cod',
           'salmon_bucket': 'salmon', 'pufferfish_bucket': 'pufferfish', 'tropical_fish_bucket': 'tropical_fish', 'axolotl_bucket': 'axolotl',
           'tadpole_bucket': 'tadpole', 'sulfur_cube_bucket': 'sulfur_cube'}


def build(only=None):
    out = {}

    def want(kind):
        return not only or only in kind
    if want('bow') and only != 'crossbow':
        out['bow'] = [(bow('bow', 0).write(), 'bow'), (bow('bow_pulling_0', 0.35, 11.4).write(), 'bow_pulling_0'),
                      (bow('bow_pulling_1', 0.7, 13.4).write(), 'bow_pulling_1'), (bow('bow_pulling_2', 1.0, 15.2).write(), 'bow_pulling_2')]
        item_definition('bow', swapped(vanilla_tree('bow'), {m.name: m.name for m, _ in out['bow']}))
    if want('crossbow'):
        states = (('crossbow', 0, 10.2, None, 'crossbow_standby'), ('crossbow_pulling_0', 0.35, 8.0, None, 'crossbow_pulling_0'),
                  ('crossbow_pulling_1', 0.7, 5.9, None, 'crossbow_pulling_1'), ('crossbow_pulling_2', 1.0, 4.0, None, 'crossbow_pulling_2'),
                  ('crossbow_arrow', 1.0, 4.0, 'arrow', 'crossbow_arrow'), ('crossbow_firework', 1.0, 4.0, 'rocket', 'crossbow_firework'))
        out['crossbow'] = [(crossbow(n, bend, back, load).write(), flat) for n, bend, back, load, flat in states]
        item_definition('crossbow', swapped(vanilla_tree('crossbow'), {m.name: m.name for m, _ in out['crossbow']}))
    if want('fishing_rod'):
        out['fishing_rod'] = [(fishing_rod('fishing_rod', True).write(), 'fishing_rod'), (fishing_rod('fishing_rod_cast', False).write(), 'fishing_rod_cast')]
        item_definition('fishing_rod', swapped(vanilla_tree('fishing_rod'), {m.name: m.name for m, _ in out['fishing_rod']}))
    if want('small'):
        out['small'] = [(shears('shears').write(), 'shears'), (flint_and_steel('flint_and_steel').write(), 'flint_and_steel')]
        for m, _ in out['small']:
            item_definition(m.name, m.name)
    if want('bucket'):
        out['bucket'] = [(bucket(n, k).write(), n) for n, k in BUCKETS.items()]
        for m, _ in out['bucket']:
            item_definition(m.name, m.name)
    return out


def sheets(built, folder):
    for kind, pairs in built.items():
        hold = {'crossbow': VANILLA_CROSSBOW, 'fishing_rod': VANILLA_ROD}.get(kind, VANILLA_HOLD)
        models, flats = [m for m, _ in pairs], [f for _, f in pairs]
        for i in range(0, len(models), 6):
            model_sheet(models[i:i + 6], flats[i:i + 6], os.path.join(folder, kind + ('' if not i else '_%d' % (i // 6 + 1)) + '.png'), size=180, vanilla_hold=hold)
