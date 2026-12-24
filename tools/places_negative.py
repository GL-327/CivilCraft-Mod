"""The places of Negative (D4), a world that is one photograph. A photographer went in and only the film came back. copy_085.py calls draw(c).

Whatever he brought with him has grown to the size the picture gives it: his camera, his films, the pegs and the prints. The people MFLUX sent after him live in it. Block light over 8
burns whoever stays in it here, so every room somebody lives in has a safelight and no more, and wherever it is bright there is a reason to be quick.

Wood is teal here and grass is magenta, because the film has them the wrong way round. Everything else is black, white and what lies between."""

import math

from craft import BACK, DIRS
from places_forms import pixels
from places_sculpt import RIGHT, TAU, Potter, capsule, carve, cells, finish, hung, lerp, melt, oval, pipe, smooth, under_spiral

BLACK = {'black_concrete': 9, 'black_wool': 1}
WOOD = {'warped_planks': 8, 'stripped_warped_hyphae[axis=y]': 1}
STEEL = {'smooth_stone': 12, 'iron_block': 1}               # looks like plate and is worth nothing, so nobody mines a camera for its iron
PAPER = {'white_concrete': 7, 'snow_block': 1}
SAFE = 'waxed_weathered_copper_bulb[lit=true]'               # 8 and no more
EMBER = 'red_candle[candles=2,lit=true]'
GREYS = ((10, 'black_concrete'), (57, 'gray_concrete'), (90, 'cyan_terracotta'), (124, 'light_gray_concrete'), (166, 'clay'), (212, 'white_concrete'), (246, 'snow_block'))
GLASS = ((20, 'black_stained_glass'), (80, 'gray_stained_glass'), (150, 'light_gray_stained_glass'), (235, 'white_stained_glass'))


# pictures

def disc(cx, cy, r, ry=None):
    ry = ry or r
    return lambda u, v: ((u - cx) / r) ** 2 + ((v - cy) / ry) ** 2 <= 1


def box(x0, y0, x1, y1):
    return lambda u, v: x0 <= u <= x1 and y0 <= v <= y1


def poly(*points):
    """Inside a shape given by its corners."""
    def test(u, v):
        inside = False
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            if (y0 > v) != (y1 > v) and u < (x1 - x0) * (v - y0) / (y1 - y0) + x0:
                inside = not inside
        return inside
    return test


def below(line):
    return lambda u, v: v <= line(u)


def scene(back, *things):
    """A picture as a rule: the tone (0 black to 1 white) at u, v, where v runs from 0 at the foot to 1 at the top and u by the same measure. Later things lie over earlier ones."""
    def look(u, v):
        tone = back(u, v) if callable(back) else back
        for test, shade in things:
            if test(u, v):
                tone = shade(u, v) if callable(shade) else shade
        return tone
    return look


def photo(w, h, look, ramp=GREYS, negative=True, turned=False):
    """A scene in blocks: (column from the left, row from the foot) to a block. Every block is the mean of nine looks. turned puts it on its head, as a lens does."""
    out = {}
    for i in range(w):
        for j in range(h):
            tone = sum(look((i + (a + 0.5) / 3) / h, (j + (b + 0.5) / 3) / h) for a in range(3) for b in range(3)) / 9
            tone = min(1.0, max(0.0, 1 - tone if negative else tone)) * 255
            out[(w - 1 - i, h - 1 - j) if turned else (i, j)] = min(ramp, key=lambda q: abs(q[0] - tone))[1]
    return out


def put(k, x, y, z, way, pic, back=None):
    """Hangs a picture up: x, y, z is its lower left corner for somebody who looks at it and way is where it faces. back is laid one block behind."""
    fx, fz = DIRS[way]
    for (i, j), block in pic.items():
        k.set(x + fz * i, y + j, z - fx * i, block)
        if back:
            k.set(x + fz * i - fx, y + j, z - fx * i - fz, back)
    return k


def lay(k, x, y, z, pic, way='south'):
    """Lays a picture on a floor. x, z is its lower left corner for somebody who stands at its foot and looks along BACK of way."""
    fx, fz = DIRS[way]
    for (i, j), block in pic.items():
        k.set(x + fz * i - fx * j, y, z - fx * i - fz * j, block)
    return k


def lettering(k, x, y, z, way, text, block, gap=1):
    """Letters five high on a wall that faces way. x, y, z is the foot of the first one's left edge."""
    fx, fz = DIRS[way]
    at = 0
    for ch in text:
        got, wide = pixels(ch)
        if ch == 'M':
            got, wide = {(0, v) for v in range(5)} | {(4, v) for v in range(5)} | {(1, 1), (2, 2), (3, 1)}, 5
        for u, v in got:
            k.set(x + fz * (at + u), y + 4 - v, z - fx * (at + u), block)
        at += wide + gap if ch != ' ' else 3
    return at


def bleach(k, reach, edge=8, y=0):
    """The ground round a place: white where the most light fell, then print, then the grain of the stone. The rim is eaten the way a burn eats film."""
    sx, _, sz = k.size
    for x in range(sx):
        for z in range(sz):
            t = reach(x, z)
            wave = 0.10 * math.sin(x * 0.31 + z * 0.17) + 0.08 * math.sin(z * 0.43 - x * 0.12) + 0.07 * math.sin((x + z) * 0.71)
            t += wave * edge / 8
            if t > 1:
                continue
            fleck = math.sin(x * 12.9898 + z * 78.233) * 43758.5453 % 1
            what = 'cc:ghost_print' if t < 0.62 + 0.12 * fleck else 'cc:grain_stone' if t < 0.9 or fleck < 0.5 else 'cc:blue_earth'
            if t < 0.35 and fleck < 0.12:
                what = 'white_concrete'
            k.soft(x, y, z, what)
    return k


def leg(k, a, b, block, r=1.0, shoe=BLACK):
    """One leg of a stand from a joint to the ground, with a rubber foot."""
    pipe(k, [a, b], r, block)
    k.ball(b[0], b[1], b[2], r + 0.8, shoe)
    return k


# 1. The Studio

SITTER = scene(lambda u, v: 0.62 + 0.2 * v,
               (box(0, 0, 1, 0.12), 0.9), (box(0.2, 0.34, 0.8, 0.9), 0.36), (box(0.26, 0.4, 0.74, 0.84), 0.48), (box(0.17, 0.0, 0.25, 0.94), 0.22), (box(0.75, 0.0, 0.83, 0.94), 0.22), (box(0.17, 0.3, 0.83, 0.38), 0.22),
               (poly((0.24, 0.3), (0.76, 0.3), (0.68, 0.62), (0.58, 0.66), (0.42, 0.66), (0.32, 0.62)), 0.0), (box(0.3, 0.06, 0.45, 0.4), 0.0), (box(0.55, 0.06, 0.7, 0.4), 0.0),
               (poly((0.42, 0.66), (0.58, 0.66), (0.5, 0.46)), 1.0), (disc(0.5, 0.75, 0.125, 0.125), 1.0), (box(0.31, 0.83, 0.69, 0.885), 0.0), (box(0.375, 0.88, 0.625, 1.0), 0.0),
               (box(0.415, 0.74, 0.465, 0.79), 0.0), (box(0.535, 0.74, 0.585, 0.79), 0.0))


def studio(c):
    """A view camera on a tripod with the photographer still under the cloth. He is not in his clothes. The picture on the glass has somebody in the chair."""
    k = Potter(c.build('negative_studio', (92, 56, 60), 'the photographer set up one shot and went under the cloth and never came out from under it. His shoes are there, his trousers are there. '
                       'The stair goes up one leg. Somebody sits in the chair on the glass at the back of the camera. The chair is empty'), grain=(3.2, 2.6))
    CZ, FL, AY = 29, 21, 33                                 # the line he shot along, the deck under the cloth and the height of the lens

    # the tripod and the bed of the camera
    for b in ((24, 1, CZ), (55, 1, CZ - 15), (55, 1, CZ + 15)):
        a = (39, 19, CZ + (b[2] - CZ) * 0.14)
        leg(k, a, b, WOOD, 1.3)
        mid = [a[i] + (b[i] - a[i]) * 0.45 for i in range(3)]
        k.ball(*mid, 2.0, STEEL)
    k.drum(39, 16, 19, CZ, 4, BLACK, inside=None).disc(39, 17, CZ, 5, STEEL, 4.4)
    k.fill(27, 19, CZ - 6, 51, 20, CZ + 6, WOOD)
    for z in (CZ - 7, CZ + 7):                              # the rack it runs on
        for x in range(27, 53):
            k.set(x, 20, z, STEEL if x % 2 else BLACK).set(x, 19, z, STEEL)
    k.fill(52, 19, CZ - 7, 53, 21, CZ + 7, STEEL)
    for z in (CZ - 9, CZ + 9):
        k.disc(44, 19, z, 0, STEEL)
        for a in range(0, 360, 15):                         # and the knob that moves it
            k.set(44 + round(2.4 * math.cos(math.radians(a))), 20 + round(2.4 * math.sin(math.radians(a))), z, BLACK)
        k.fill(43, 19, z, 45, 21, z, BLACK).set(44, 20, z + (1 if z > CZ else -1), STEEL)

    # the back standard with the glass, the bellows and the front
    k.fill(28, 21, CZ - 12, 31, 45, CZ + 12, WOOD).fill(27, 22, CZ - 11, 27, 44, CZ + 11, BLACK)
    for y, z in ((21, -12), (21, 12), (45, -12), (45, 12)):
        k.fill(28, y, CZ + z, 31, y, CZ + z, STEEL)
    bell = lambda x: lerp(((32, 10.4), (47, 6.4)), x)
    for x in range(32, 48):
        r = bell(x) + (0.9 if x % 3 == 0 else 0 if x % 3 == 1 else 0.3)
        for y in range(21, 46):
            for z in range(CZ - 12, CZ + 13):
                d = max(abs(y - AY), abs(z - CZ))
                if d <= r and abs(y - AY) + abs(z - CZ) < r * 1.86:
                    k.set(x, y, z, 'air' if d <= bell(x) - 1.6 and abs(y - AY) + abs(z - CZ) < r * 1.86 - 2 else 'gray_wool' if x % 3 == 0 else 'black_wool')
    k.fill(48, 21, CZ - 9, 50, 42, CZ + 9, WOOD).fill(51, 25, CZ - 7, 51, 41, CZ + 7, BLACK)
    k.fill(48, 43, CZ - 2, 50, 44, CZ + 2, STEEL)
    for x in range(48, 59):                                 # the lens
        r = 6.2 if x in (52, 57, 58) else 5.5
        for y in range(AY - 7, AY + 8):
            for z in range(CZ - 7, CZ + 8):
                d = math.hypot(y - AY, z - CZ)
                if d <= r and (x > 51 or d <= 4.4):
                    k.set(x, y, z, 'air' if d <= 4.4 else STEEL if x in (52, 55, 58) else BLACK)
    for y in range(AY - 5, AY + 6):
        for z in range(CZ - 5, CZ + 6):
            d = math.hypot(y - AY, z - CZ)
            if d <= 4.4:
                k.set(56, y, z, 'white_stained_glass' if d < 1.5 and y > AY and z < CZ else 'light_blue_stained_glass' if d < 3.3 else 'blue_stained_glass')
    # Inside it: a floor that climbs a little as the cloth gets narrower.
    for x in range(28, 56):
        f = 21 if x < 32 else 23 if x < 38 else 24 if x < 43 else 26 if x < 48 else 28
        w = 1 if x < 32 else 5 if x < 43 else 3
        for z in range(CZ - w, CZ + w + 1):
            k.set(x, f, z, WOOD)
            for y in range(f + 1, f + 4):
                if x < 32 or k.get(x, y, z):
                    k.set(x, y, z, 'air')
    for x, f in ((32, 22), (33, 23), (38, 24), (42, 25), (43, 26), (47, 27), (48, 28)):      # single steps
        w = 1 if x < 34 else 2
        k.fill(x, f, CZ - w, x, f, CZ + w, 'warped_stairs[facing=east]').air(x, f + 1, CZ - w, x, f + 3, CZ + w)
        for y in range(f - 1, 20, -1):
            for z in range(CZ - w, CZ + w + 1):
                if k.empty(x, y, z):
                    k.set(x, y, z, WOOD)

    for x in range(32, 56):                                 # nothing hollow under it
        for z in range(CZ - 11, CZ + 12):
            for y in range(28, 20, -1):
                if k.b.grid.get((x, y, z)) == 'air' and not any(k.get(x, j, z) and 'warped' in k.get(x, j, z) for j in range(y - 1, 20, -1)):
                    k.set(x, y, z, 'black_wool')

    # what the lens sees, upside down on the glass: the chair, the curtain and somebody
    put(k, 27, 25, CZ - 8, 'west', photo(17, 17, SITTER, negative=False, turned=True))
    for i in range(-9, 10):                                 # a bright rim, so the glass is seen
        k.set(27, 24, CZ + i, STEEL).set(27, 42, CZ + i, STEEL)
    for y in range(24, 43):
        k.set(27, y, CZ - 9, STEEL).set(27, y, CZ + 9, STEEL)
    k.air(26, 22, CZ - 1, 31, 24, CZ + 1).fill(26, FL, CZ - 1, 31, FL, CZ + 1, WOOD).fill(27, 22, CZ - 2, 27, 24, CZ - 2, STEEL).fill(27, 22, CZ + 2, 27, 24, CZ + 2, STEEL)

    # the photographer: two shoes, two trouser legs and a black cloth
    for s in (-1, 1):
        z = CZ + s * 6.5
        shoe = lambda x, y, q: min(((x - 13) / 6.4) ** 2 + ((y - 1.2) / 5.0) ** 2 + ((q - z) / 3.9) ** 2, ((x - 20.5) / 5.2) ** 2 + ((y - 0.8) / 3.7) ** 2 + ((q - z) / 3.7) ** 2) - 1
        carve(k, cells((4, 0, z - 6, 28, 8, z + 6), lambda x, y, q: shoe(x, y, q) <= 0), [lambda x, y, q: 'gray_concrete' if y < 1 else BLACK], BLACK)
        for i in range(4):
            k.line((16 + i * 1.6, 5.6 - i * 0.55, z - 1.6), (16.8 + i * 1.6, 5.6 - i * 0.55, z + 1.6), 'white_concrete')
        k.fill(8, 0, round(z) - 3, 24, 0, round(z) + 3, 'gray_concrete')
    trouser = lambda x, y, z: min(math.hypot(x - (12 - 0.02 * y), abs(z - CZ) - 6.5 + 0.06 * max(0, y - 6)) - (4.9 if y < 6 else 4.5 if y < 9 else 4.35 + 0.02 * y), 99)
    for x in range(4, 22):
        for y in range(4, 25):
            for z in range(CZ - 15, CZ + 16):
                d = trouser(x, y, z)
                if d <= 0:
                    k.set(x, y, z, 'light_gray_wool' if (x + z) % 4 == 0 else 'gray_wool')
    # The cloth hangs from the camera and from his back. Its hem ends over the turn-ups.
    tops = {}
    for x in range(2, 36):
        for z in range(0, 60):
            q = z - CZ
            h = 0
            if 24 <= x <= 32 and abs(q) <= 12:
                h = 47
            r = (x - 21) ** 2 + q ** 2
            if r < 40:
                h = max(h, 38 + math.sqrt(40 - r))
            back = capsule((x, 0, z), (10, 0, CZ), (20, 0, CZ), 8.6, 7.4)
            if back < 0:
                h = max(h, 27 + (x - 8) * 0.9 + min(3.0, -back * 0.8))
            if h:
                tops[x, z] = h
    hang = {}
    for x in range(1, 36):
        for z in range(0, 60):
            best = max(h - 4.2 * max(0.0, math.hypot(x - a, z - b) - 0.5) for (a, b), h in tops.items() if abs(a - x) < 8 and abs(b - z) < 8) if any(abs(a - x) < 8 and abs(b - z) < 8 for a, b in tops) else 0
            hem = 17 + 1.6 * math.sin(x * 0.9) + 1.4 * math.sin(z * 0.8 + x * 0.3)
            if best > hem + 1 and x < 33:
                hang[x, z] = (hem, best + 0.5 * math.sin(x * 0.7 + z * 0.9))
    body = {(x, y, z) for (x, z), (lo, hi) in hang.items() for y in range(math.ceil(lo), math.floor(hi) + 1)}
    solid = {p for p in body if p[0] >= 27 and abs(p[2] - CZ) <= 12 and p[1] <= 45}
    carve(k, body, [lambda x, y, z: 'gray_wool' if (x + abs(z - CZ) + (y > 34)) % 6 == 0 else 'black_wool'], keep=lambda x, y, z: (x, y, z) not in solid)
    # The deck under it, on his belt.
    for (x, z), (lo, hi) in hang.items():
        if x < 27 and hi > FL + 3 and k.b.grid.get((x, FL + 1, z)) == 'air':
            k.set(x, FL, z, WOOD)
    for x in range(26, 28):
        for z in range(CZ - 11, CZ + 12):
            if k.b.grid.get((x, FL + 1, z)) == 'air':
                k.set(x, FL, z, WOOD)
    LZ = CZ + 7                                             # the leg with the stair in it
    k.spiral(12, LZ, 1, FL, 'warped_slab', 'stripped_warped_hyphae[axis=y]', 2, 0.55)
    under_spiral(k, 12, LZ, 1, 'gray_wool', 2)
    k.fill(9, 0, LZ - 3, 15, 0, LZ + 3, 'gray_concrete')
    k.air(4, 1, LZ - 1, 9, 3, LZ + 1).air(5, 4, LZ, 8, 4, LZ).fill(4, 0, LZ - 1, 9, 0, LZ + 1, 'gray_concrete')
    k.set(9, 4, LZ + 2, SAFE)
    for z in (LZ - 3, LZ + 3):
        k.set(12, FL, z, WOOD)

    # under the cloth: the crew that came to fetch him
    k.bed(9, FL + 1, CZ - 6, 'west', 'black').bed(13, FL + 1, CZ - 6, 'west', 'black').bed(13, FL + 1, CZ - 3, 'west', 'gray')
    k.table(18, FL + 1, CZ - 8, 3, 2, 'warped', ('red_candle[candles=2,lit=true]', 'cake[bites=3]'), None).set(17, FL + 1, CZ - 8, 'warped_stairs[facing=west]')
    k.loot(21, FL + 1, CZ + 8, 'west').set(20, FL + 1, CZ + 9, 'barrel[facing=up]').set(20, FL + 2, CZ + 9, EMBER)
    k.note(23, FL + 1, CZ + 3, 'Sitting Notes', 'One chair, one sitter, one hundred and forty shots. In none of them is anyone in the chair.',
           'The sitter on the last shot is the chair. I checked. I then turned the lights off and the chair was still there, lit.', facing='west')
    k.note(23, FL + 1, CZ - 4, 'Under the Cloth', 'We found him by his shoes. The cloth was still warm. We went up to tell him to come home.',
           'There is nobody in the clothes. There is nobody in the chair. There is somebody on the glass.', facing='west')
    for x, y, z in ((14, 27, CZ), (24, 25, CZ - 10), (24, 25, CZ + 10), (24, 34, CZ - 10), (24, 34, CZ + 10)):
        hung(k, x, y, z, SAFE)
    for y in (29, 37):                                      # the glass glows, too high up to burn anybody
        for z in (CZ - 5, CZ, CZ + 5):
            k.set(26, y, z, 'light[level=12]')
    # In the camera: what he left loaded.
    k.loot(50, 29, CZ - 3, 'south', kind='barrel').set(50, 29, CZ + 3, 'warped_stairs[facing=south]').set(40, 25, CZ - 4, 'barrel[facing=up]').set(40, 26, CZ - 4, EMBER)
    k.note(53, 29, CZ + 2, 'Shot 141', 'I waited behind the lens for a whole day to see who sits down.', 'Nobody did. When I looked round there was a dent in the cushion.', facing='north')

    # the chair and what it stands before
    SX, SY = 72, 10
    for x in (SX - 5, SX + 4):
        for z in (CZ - 5, CZ + 4):
            for y in range(1, SY - 1):
                fat = y in (2, 5, 7)
                k.fill(x, y, z, x + 1, y, z + 1, WOOD)
                if fat:
                    k.ring(x - 1, y, z - 1, x + 2, y, z + 2, WOOD)
    k.fill(SX - 6, SY - 1, CZ - 6, SX + 6, SY - 1, CZ + 6, WOOD)
    for x in range(SX - 6, SX + 7):                         # a cushion with a dent in it
        for z in range(CZ - 6, CZ + 7):
            dent = math.hypot((x - SX + 1) / 3.6, (z - CZ) / 3.8) < 1
            if abs(x - SX) + abs(z - CZ) < 12:
                k.set(x, SY, z, 'magenta_wool')
                if not dent and abs(x - SX) < 6 and abs(z - CZ) < 6:
                    k.set(x, SY + 1, z, 'magenta_wool' if (x + z) % 6 else 'pink_wool')
    for z in (CZ - 6, CZ + 6):
        k.fill(SX + 5, SY, z, SX + 6, 28, z, WOOD).ball(SX + 5.5, 30, z, 1.6, STEEL)
    for y in range(SY + 3, 29):
        for z in range(CZ - 5, CZ + 6):
            top = 26 + 3.4 * math.sqrt(max(0, 1 - ((z - CZ) / 6.5) ** 2))
            if y <= top:
                rim = y > top - 2 or y < SY + 5 or abs(z - CZ) == 5
                tuft = (y + (z - CZ)) % 4 == 0 and (y - (z - CZ)) % 4 == 0
                k.set(SX + 6, y, z, WOOD).set(SX + 5, y, z, WOOD if rim else 'pink_wool' if tuft else 'magenta_wool')
    for z in (CZ - 7, CZ + 6):                              # arms
        k.fill(SX - 5, SY + 5, z, SX + 5, SY + 6, z + 1, WOOD).fill(SX - 5, SY, z, SX - 4, SY + 4, z + 1, WOOD).ball(SX - 5.5, SY + 5.6, z + 0.5, 1.7, STEEL)
    k.set(SX - 1, SY + 1, CZ, 'light[level=15]').set(SX - 1, SY + 6, CZ, 'light[level=15]').set(SX - 9, 2, CZ, 'light[level=15]')
    k.stand(SX + 2, SY + 1, CZ, 90, 'lightproof')
    k.loot(SX - 1, SY + 1, CZ - 2, 'west', kind='barrel')
    k.flight(SX + 1, 1, CZ - 18, 'south', SY + 1, 3, 'warped_stairs', under='white_concrete', head=5)     # posing steps
    k.air(SX - 1, SY + 2, CZ - 7, SX + 1, SY + 4, CZ - 6).fill(SX - 1, SY + 1, CZ - 7, SX + 1, SY + 1, CZ - 6, WOOD)

    # The painted cloth behind it, pulled down off its roller and out over the floor.
    clouds = lambda u, v: 0.58 + 0.13 * math.sin(u * 5.1 + 1.3 * math.sin(v * 4)) + 0.11 * math.sin(v * 7.3 - u * 3.1) + 0.05 * math.sin(u * 17 + v * 11)
    rail_ = [(box(0.02 + i * 0.125, 0.2, 0.075 + i * 0.125, 0.33), 0.9) for i in range(8)]
    cloth = scene(clouds, (disc(0.72, 0.8, 0.09), 0.95), (below(lambda u: 0.30 + 0.05 * math.sin(u * 6)), 0.35), (box(0, 0.33, 1.2, 0.37), 0.95), (box(0, 0.15, 1.2, 0.2), 0.95), *rail_, (box(0.0, 0.0, 1.2, 0.15), 0.55),
                  (box(0.06, 0.15, 0.2, 1.0), lambda u, v: 0.95 - 0.35 * (((u * 31) % 1) > 0.6)), (box(0.03, 0.13, 0.23, 0.2), 0.95))
    put(k, 87, 4, CZ - 17, 'west', photo(35, 34, cloth), back='white_concrete')
    for i, ch in enumerate('SKY'):                          # what is written on the back of it
        for u, v in pixels(ch)[0]:
            for q in range(4):
                k.set(88, 21 + 2 * (4 - v) + q // 2, CZ + 12 - i * 9 - 2 * u - q % 2, 'light_gray_concrete')
    for z0, y0, w, h in ((CZ - 13, 9, 5, 4), (CZ + 6, 12, 4, 6)):      # and where it was mended
        k.fill(88, y0, z0, 88, y0 + h, z0 + w, 'clay')
    for z in range(CZ - 17, CZ + 18):
        rag = 58 + 2.5 * math.sin(z * 0.5) + 1.8 * math.sin(z * 1.3)
        for x in range(56, 87):
            t = (86 - x) / 7
            y = round(3.6 * (1 - math.sqrt(max(0, 1 - (1 - t) ** 2)))) if t < 1 else 0
            if x >= rag:
                shade = clouds((z - CZ) / 34, (x - 56) / 34)
                k.set(x, y, z, 'light_gray_concrete' if shade > 0.68 else 'white_concrete' if shade > 0.46 else 'clay')
                for j in range(0, y):
                    k.set(x, j, z, 'white_concrete')
    pipe(k, [(87, 39, CZ - 19), (87, 39, CZ + 19)], 1.6, PAPER)
    for s in (-1, 1):
        z = CZ + s * 21
        k.fill(87, 2, z, 87, 41, z, STEEL).fill(87, 39, z - s, 87, 39, z, STEEL).ball(87, 41, z, 1.0, BLACK)
        for a, b in ((82, z), (91, z + s * 4), (91, z - s * 1)):
            k.line((87, 7, z), (a, 1, b), BLACK)

    # the lights: a soft box and an umbrella. The box is on
    LX, LZ2 = 66, CZ - 25
    k.line((LX, 24, LZ2), (LX, 1, LZ2), STEEL)
    for a, b in ((LX - 5, LZ2 - 2), (LX + 5, LZ2 - 2), (LX, LZ2 + 5)):
        k.line((LX, 8, LZ2), (a, 1, b), BLACK)
    for j in range(5):
        r = 3 + j
        k.ring(LX - r, 30 - r, LZ2 - 1 + j, LX + r, 30 - r, LZ2 - 1 + j, BLACK)
        for y in range(30 - r, 31 + r):
            for x in range(LX - r, LX + r + 1):
                if y in (30 - r, 30 + r) or x in (LX - r, LX + r) or j == 0:
                    k.set(x, y, LZ2 - 1 + j, BLACK)
    k.fill(LX - 6, 24, LZ2 + 3, LX + 6, 36, LZ2 + 3, 'white_stained_glass')
    for x in range(LX - 5, LX + 6, 5):
        for y in range(25, 36, 5):
            k.set(x, y, LZ2 + 2, 'sea_lantern')
    UX, UZ = 64, CZ + 24                                    # the umbrella, turned to throw it back
    k.fill(UX, 1, UZ, UX, 26, UZ, STEEL)
    for a, b in ((UX - 5, UZ + 3), (UX + 5, UZ + 3), (UX, UZ - 5)):
        k.line((UX, 7, UZ), (a, 1, b), BLACK)
    tilt = (0.25, 0.42, -0.87)
    for x in range(UX - 13, UX + 14):
        for y in range(16, 45):
            for z in range(UZ - 13, UZ + 7):
                p = (x - UX, y - 28, z - UZ + 1)
                t = sum(p[i] * tilt[i] for i in range(3))
                off = math.sqrt(max(0, sum(v * v for v in p) - t * t))
                shell = 0.052 * off * off
                if off < 10.6 and 0 <= t - shell < 1.35:
                    turn = math.degrees(math.atan2(p[1], p[0])) % 45
                    k.set(x, y, z, BLACK if off > 9.6 or turn < 5 else 'white_wool')
    k.line((UX, 28, UZ), (UX + 2, 33, UZ - 9), STEEL)

    # the bulb he squeezed, on its hose
    hose = smooth([(52, 27, CZ + 6), (54, 14, CZ + 10), (47, 3, CZ + 13), (36, 0.6, CZ + 17), (27, 0.6, CZ + 14)], 14)
    for a, b in zip(hose, hose[1:]):
        k.line(a, b, 'black_wool')
    k.ball(24, 2.4, CZ + 14, 3.1, 'cyan_concrete', squash=0.8).fill(27, 2, CZ + 14, 27, 2, CZ + 14, STEEL)

    # his trunk, stood on end and opened like a book. One half has clothes in it
    TX, TZ = 34, CZ + 20
    for x0, x1, z0, z1 in ((TX - 2, TX + 8, TZ + 2, TZ + 8), (TX + 9, TX + 14, TZ - 6, TZ + 8)):
        k.fill(x0, 1, z0, x1, 15, z1, BLACK)
        for x in (x0, x1):
            for z in (z0, z1):
                k.fill(x, 1, z, x, 15, z, STEEL)
    for x, y, w, h, colour in ((TX - 1, 9, 3, 2, 'orange_concrete'), (TX + 3, 4, 2, 3, 'magenta_concrete'), (TX + 5, 10, 2, 2, 'cyan_concrete')):
        k.fill(x, y, TZ + 8, x + w, y + h, TZ + 8, colour).fill(x + 1, y + 1, TZ + 8, x + w - 1, y + h - 1, TZ + 8, 'white_concrete')
    for z, y, w, h, colour in ((TZ - 4, 8, 3, 3, 'yellow_concrete'), (TZ + 1, 4, 4, 2, 'orange_concrete'), (TZ + 3, 10, 3, 3, 'lime_concrete')):
        k.fill(TX + 14, y, z, TX + 14, y + h, z + w, colour).fill(TX + 14, y + 1, z + 1, TX + 14, y + h - 1, z + w - 1, 'white_concrete')
    k.air(TX - 1, 2, TZ + 2, TX + 7, 14, TZ + 7).fill(TX - 1, 1, TZ + 2, TX + 7, 1, TZ + 7, WOOD).fill(TX - 1, 2, TZ + 7, TX + 7, 14, TZ + 7, 'magenta_wool')
    k.air(TX + 9, 2, TZ - 5, TX + 13, 14, TZ + 1).fill(TX + 9, 1, TZ - 5, TX + 13, 1, TZ + 1, WOOD).fill(TX + 13, 2, TZ - 5, TX + 13, 14, TZ + 1, 'magenta_wool')
    k.fill(TX - 1, 12, TZ + 5, TX + 7, 12, TZ + 5, STEEL)
    for i, cloth_ in enumerate(('white_wool', 'cyan_wool', 'black_wool', 'light_gray_wool')):   # on the rail
        x = TX + i * 2
        k.fill(x, 6 + i % 2, TZ + 5, x, 11, TZ + 6, cloth_).set(x, 11, TZ + 4, cloth_)
    for y in (4, 8, 12):                                    # drawers in the other half
        k.fill(TX + 11, y, TZ - 5, TX + 12, y, TZ - 2, WOOD).fill(TX + 11, y - 2, TZ - 5, TX + 12, y - 1, TZ - 2, 'barrel[facing=west]')
    k.set(TX + 12, 2, TZ + 1, 'barrel[facing=up]').set(TX + 12, 3, TZ + 1, EMBER)
    k.note(TX + 3, 2, TZ + 4, 'Dressing Room', 'Hats on the left. He wore a different one for every sitting, so that they would look at the hat.', 'All the hats are here. He must have gone in without one.', facing='north')
    k.loot(TX + 7, 2, TZ + 6, 'west', kind='barrel')
    k.path([(9, CZ + 8), (3, CZ + 8), (1, CZ + 9)], 4, 'cc:grain_stone', 0)
    bleach(k, oval(46, CZ, 47, 30, 2.6), 9)
    finish(k)


# 2. The Darkroom

def wrapped(k, cx, cz, r, y, turn, text, block, big=2, gap=2):
    """Letters round a drum of radius r, 5 big high, for somebody who walks round it with the drum on their right hand side. turn is where the first one starts, in degrees from the
    east by the south."""
    at = 0.0
    for ch in text:
        if ch == ' ':
            at += 3 * big
            continue
        got, wide = pixels(ch)
        if ch == 'M':
            got, wide = {(0, v) for v in range(5)} | {(4, v) for v in range(5)} | {(1, 1), (2, 2), (3, 1)}, 5
        for u, v in got:
            for i in range(big * 2):
                a = math.radians(turn) - (at + u * big + i / 2 + 0.25) / r
                for d in (0.0, -0.45):
                    x, z = round(cx + (r + d) * math.cos(a)), round(cz + (r + d) * math.sin(a))
                    if math.hypot(x - cx, z - cz) > r - 0.62:
                        for j in range(big):
                            k.set(x, y + (4 - v) * big + j, z, block)
        at += wide * big + gap
    return at


def standing(points):
    """The cells of a wall that follows a line on the ground, each touching the next by a side, so that a picture on it has no holes."""
    out = []
    for (x0, z0), (x1, z1) in zip(points, points[1:]):
        n = int(max(abs(x1 - x0), abs(z1 - z0)) * 6) + 1
        for i in range(n):
            p = (round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n))
            if not out:
                out.append(p)
            elif p != out[-1]:
                q = out[-1]
                if p[0] != q[0] and p[1] != q[1]:
                    out.append((p[0], q[1]))
                out.append(p)
    return out


def curve(points, n=12):
    return [(p[0], p[2]) for p in smooth([(x, 0, z) for x, z in points], n)]


def film(k, line, y, high, frames, wide, bar=2, edge=3, holes=4, lead=0):
    """Film on its edge along a line of cells: black with holes down both edges and pictures in glass between. frames are rules for photo(), wide how long each picture is and bar what
    lies between two. lead cells at the end are the tongue, cut to half height."""
    inner = high - 2 * edge
    shots = [photo(wide, inner, f, ramp=GLASS) if f else None for f in frames]
    n = len(line)
    for i, (x, z) in enumerate(line):
        j, at = divmod(i, wide + bar)
        cut = 0
        if lead and i >= n - lead:
            t = (i - (n - lead)) / 5
            cut = round(high * 0.52 * min(1.0, t * t * (3 - 2 * min(1.0, t))))
        for v in range(high - cut):
            rim = v < edge or v >= high - edge
            if cut:
                what = 'air' if v in (1, 2) and i % holes < 2 else 'black_concrete'
            elif rim:
                q = v if v < edge else high - 1 - v
                what = 'air' if q in ((1,) if edge < 3 else (1, 2)) and i % holes < 2 else 'black_concrete'
            elif at < wide and j < len(shots) and shots[j]:
                what = shots[j][at, v - edge]
            else:
                what = 'black_concrete'
            k.set(x, y + v, z, what)
    return k


HILL = scene(lambda u, v: 0.8 + 0.2 * v, (disc(0.28, 0.76, 0.1), 0.35), (below(lambda u: 0.36 + 0.12 * math.sin(u * 3.2 + 0.4)), 0.42), (below(lambda u: 0.2 + 0.07 * math.sin(u * 5 + 2)), 0.12),
             (box(0.82, 0.2, 0.87, 0.5), 0.05), (disc(0.845, 0.66, 0.17, 0.18), 0.05), (disc(0.73, 0.57, 0.1), 0.1), (disc(0.96, 0.57, 0.1), 0.1))
ROLL = scene(0.95, (box(0, 0, 2, 0.16), 0.45), (box(0.5, 0.14, 0.95, 0.86), 0.12), (box(0.46, 0.8, 0.99, 0.87), 0.5), (box(0.46, 0.13, 0.99, 0.19), 0.5), (box(0.63, 0.87, 0.82, 0.98), 0.2),
             (box(0.95, 0.19, 1.45, 0.8), 0.3), (box(1.0, 0.3, 1.2, 0.7), 0.75), (box(1.26, 0.3, 1.45, 0.7), 0.75), (box(0.24, 0.1, 0.30, 0.3), 0.0), (disc(0.27, 0.36, 0.055, 0.06), 0.3))
ROOM = scene(0.35, (poly((0, 0), (1.5, 0), (1.1, 0.3), (0.4, 0.3)), 0.7), (box(0.4, 0.3, 1.1, 0.85), 0.55), (poly((0, 1), (1.5, 1), (1.1, 0.85), (0.4, 0.85)), 0.2), (box(0.84, 0.3, 1.02, 0.72), 0.95),
             (box(0.55, 0.0, 0.86, 0.42), 0.0), (disc(0.705, 0.55, 0.12, 0.15), 0.0), (box(0.63, 0.55, 0.68, 0.6), 1.0), (box(0.73, 0.55, 0.78, 0.6), 1.0))


def darkroom(c):
    """A film in its tin case as high as a house. The film comes out of the slot and stands about in the grass, and the way in follows it round the spool."""
    k = Potter(c.build('negative_darkroom', (88, 44, 62), 'the case one film came in, stood on end and lived in. The only way in is the slot the film comes out of and it follows the film once round before there is a room, '
                       'which is what keeps the light out. Up the spool: the wet side, the dry side, the beds and a look-out in the knob'), grain=(3.4, 3.0))
    CX, CZ, R, TOP = 22, 28, 14, 32
    ang = lambda x, z: math.degrees(math.atan2(z - CZ, x - CX)) % 360
    SHELL = 'black_concrete'

    # the case
    for x in range(CX - 17, CX + 18):
        for z in range(CZ - 17, CZ + 18):
            d = math.hypot(x - CX, z - CZ)
            if d <= 15.4:
                k.set(x, 0, z, STEEL if d > 12.6 else 'gray_concrete')
                for y in (1, TOP + 1):
                    if d > 13.2 and (y > 1 or d > 14.4):
                        k.set(x, y, z, STEEL)
                k.set(x, TOP, z, STEEL if d > 11 else BLACK)
                if 14.4 < d:
                    k.set(x, TOP - 1, z, STEEL)
            if d <= R + 0.4:
                for y in range(1, TOP):
                    band = y in (9, 10, 24, 25)
                    k.set(x, y, z, ('orange_concrete' if band else SHELL) if d > R - 0.75 else ('gray_concrete' if (ang(x, z) % 30 < 5) else 'light_gray_concrete') if d > R - 1.6 else 'air')
    for y0 in (3, 6):                                       # the squares a camera reads the speed from
        for i, on in enumerate((1, 0, 1, 1, 0, 1) if y0 == 3 else (0, 1, 1, 0, 1, 0)):
            for q in range(5):
                a = math.radians(200 + i * 13 + q * 2.4)
                x, z = round(CX + R * math.cos(a)), round(CZ + R * math.sin(a))
                k.fill(x, y0, z, x, y0 + 1, z, STEEL if on else 'gray_concrete')
    wrapped(k, CX, CZ, R, 12, 28, 'MFLUX 400', 'white_concrete')

    # the slot: two lips of tin lined with velvet
    LX = CX + 24
    k.fill(CX, 1, CZ + 13, LX, TOP - 1, CZ + 14, SHELL).fill(CX + 10, 1, CZ + 8, LX, TOP - 1, CZ + 9, SHELL)
    for x in range(CX, LX + 1):
        for z in range(CZ + 9, CZ + 13):
            inside = math.hypot(x - CX, z - CZ) <= R - 1.6
            for y in range(1, TOP):
                if not inside or y < 8:
                    k.set(x, y, z, 'air' if y < 6 or x > LX - 3 else 'black_wool')
            k.set(x, 0, z, 'black_wool')
    k.fill(LX - 1, 1, CZ + 7, LX, TOP - 1, CZ + 8, STEEL).fill(LX - 1, 1, CZ + 13, LX, TOP - 1, CZ + 15, STEEL).fill(LX - 2, TOP, CZ + 7, LX, TOP, CZ + 15, STEEL)
    k.fill(CX + 6, TOP, CZ + 8, LX - 2, TOP, CZ + 14, SHELL)
    k.air(LX - 2, 1, CZ + 9, LX, TOP - 1, CZ + 12)
    for y in (9, 10, 24, 25):
        k.fill(CX + 1, y, CZ + 14, LX - 2, y, CZ + 14, 'orange_concrete').fill(CX + 13, y, CZ + 8, LX - 2, y, CZ + 8, 'orange_concrete')
    for i, ch in enumerate('36'):
        for u, v in pixels(ch)[0]:
            k.fill(CX + 5 + i * 8 + 2 * u, 12 + 2 * (4 - v), CZ + 14, CX + 6 + i * 8 + 2 * u, 13 + 2 * (4 - v), CZ + 14, 'white_concrete')

    # the film. Outside it stands in a bend with a door in it, inside it goes twice round the spool
    out = standing(curve([(LX - 2, CZ + 12), (LX + 6, CZ + 13), (LX + 16, CZ + 9), (LX + 26, CZ + 1), (LX + 32, CZ - 9), (LX + 27, CZ - 17), (LX + 16, CZ - 18), (LX + 7, CZ - 13), (LX + 6, CZ - 6), (LX + 11, CZ - 3)]))
    film(k, out, 1, TOP - 2, (None, HILL, ROLL, ROOM), 25, bar=3, edge=4, lead=20)
    for i in range(41, 45):                                 # the door in the middle of frame eight
        x, z = out[i + 25]
        k.air(x, 1, z, x, 5, z)
        k.set(x, 6, z, 'black_wool')
    for i in (40 + 25, 45 + 25):
        x, z = out[i]
        k.fill(x, 1, z, x, 6, z, WOOD)
    turns = []
    for q in range(0, 720, 2):
        a, r = math.radians(q), 12.2 - 4.0 * q / 360
        turns.append((CX - r * math.sin(a), CZ + r * math.cos(a)))
    line = standing([(LX, CZ + 12), (CX, CZ + 12)] + turns)
    keep = {}
    look = (HILL, ROLL, ROOM, None)
    shots = [photo(10, 5, f, ramp=GLASS) if f else None for f in look]
    for i, (x, z) in enumerate(line):
        if x >= LX - 1:
            continue
        j, at = divmod(i, 12)
        for y in range(1, 8):
            q = y - 2
            what = 'black_concrete' if y in (1, 7) or at > 9 or not shots[j % 4] else shots[j % 4][at, q]
            keep[x, y, z] = what if y < 6 or math.hypot(x - CX, z - CZ) < R - 1 else 'black_concrete'
    for p, what in keep.items():
        k.set(*p, what)

    # floors round the spool
    F = (8, 16, 24)
    for x in range(CX - 13, CX + 14):
        for z in range(CZ - 13, CZ + 14):
            d = math.hypot(x - CX, z - CZ)
            if d <= R - 1.6:
                for f in F:
                    k.set(x, f, z, WOOD if d < 12 else BLACK)
                    if int(d) % 5 == 0 and d > 4:
                        k.set(x, f - 1, z, BLACK) if f > 8 else None
    for i, y0 in enumerate((1, 9, 17, 25)):
        k.spiral(CX, CZ, y0, y0 + 7, 'warped_slab', STEEL, 2, 0.75)
    under_spiral(k, CX, CZ, 1, 'black_concrete', 2)
    for x in range(CX - 4, CX + 5):
        for z in range(CZ - 4, CZ + 5):
            d = math.hypot(x - CX, z - CZ)
            if 2.5 < d <= 3.7:
                for y in range(1, TOP + 6):                 # white, with a dark ring at every floor
                    k.set(x, y, z, 'white_concrete' if y % 8 in (2, 3, 4, 5, 6) else 'black_concrete')
    for y0 in (1, 9, 17, 25):
        k.air(CX - 1, y0, CZ + 3, CX + 1, y0 + 2, CZ + 4)
    # The end of the film is held on the spool by a clip.
    k.fill(CX - 1, 0, CZ + 3, CX + 1, 0, CZ + 4, 'gray_concrete')

    # the knob, which is where one can see out
    for x in range(CX - 7, CX + 8):
        for z in range(CZ - 7, CZ + 8):
            d = math.hypot(x - CX, z - CZ)
            if d <= 6.4:
                for y in range(TOP + 1, TOP + 7):
                    a = ang(x, z)
                    if d > 5.2:
                        k.set(x, y, z, 'air' if y in (TOP + 3, TOP + 4) and a % 45 > 20 else STEEL if y == TOP + 6 or y == TOP + 1 else BLACK)
                    elif d > 3.7 or y > TOP + 3:
                        k.set(x, y, z, 'air')
                    if y == TOP + 1:
                        k.set(x, TOP, z, k.get(x, TOP, z) or WOOD) if d > 2.4 else None
    for z in range(CZ - 5, CZ + 6):
        k.set(CX, TOP + 6, z, STEEL)
    for y in range(TOP + 1, TOP + 4):                       # the stair comes up under the bar
        for x in range(CX - 4, CX + 5):
            for z in range(CZ - 4, CZ + 5):
                d = math.hypot(x - CX, z - CZ)
                if 2.5 < d <= 3.7 and not (abs(x - CX) <= 1 and z > CZ):
                    k.set(x, y, z, 'warped_fence' if y == TOP + 1 else 'air')
                if d <= 2.4 and y > TOP + 1 and (x, z) != (CX, CZ):
                    k.set(x, y, z, 'air')
    k.air(CX - 1, TOP + 1, CZ + 3, CX + 1, TOP + 3, CZ + 4)
    k.loot(CX - 4, TOP + 1, CZ - 2, 'east', kind='barrel').set(CX - 4, TOP + 1, CZ + 2, EMBER)

    # the ground floor: what is left of the light, and a bench to load film on in the dark
    for q in (60, 170, 280):
        a, r = math.radians(q), 12.2 - 4.0 * q / 360 - 2
        k.set(CX - r * math.sin(a), 7, CZ + r * math.cos(a), 'waxed_oxidized_copper_bulb[lit=true]')
    hung(k, CX + 3, 5, CZ + 6, SAFE)
    k.set(CX - 3, 1, CZ + 6, 'barrel[facing=up]').set(CX - 3, 2, CZ + 6, EMBER)
    k.note(CX + 3, 1, CZ + 5, 'Light Lock', 'Keep a hand on the film and walk. Once round and you are in. Do not bring a lamp.',
           'If you count the frames on the way in and again on the way out you will get two numbers.', facing='west')

    # the wet side: three baths, each with a print lying in it
    f = F[0]
    prints = (scene(lambda u, v: 0.04 + 0.1 * v, (disc(0.4, 0.6, 0.2), 0.16)), scene(0.3, (box(0.1, 0.0, 0.7, 0.4), 0.05), (disc(0.4, 0.62, 0.19, 0.24), 0.05), (box(0, 0, 0.8, 0.08), 0.5)),
              scene(0.95, (box(0.1, 0.0, 0.7, 0.42), 0.0), (disc(0.4, 0.62, 0.2, 0.25), 0.0), (box(0.26, 0.6, 0.36, 0.7), 1.0), (box(0.46, 0.6, 0.56, 0.7), 1.0)))
    for (x, z, w, d), shot in zip(((CX - 12, CZ - 4, 6, 8), (CX - 4, CZ - 12, 8, 6), (CX + 6, CZ - 4, 6, 8)), prints):
        k.fill(x, f + 1, z, x + w, f + 1, z + d, BLACK).fill(x + 1, f + 1, z + 1, x + w - 1, f + 1, z + d - 1, 'water')
        pic = photo(w - 1, d - 1, shot, negative=False)
        for (i, j), block in pic.items():
            k.set(x + 1 + i, f, z + d - 1 - j, block)
        for a, b in ((x, z), (x + w, z), (x, z + d), (x + w, z + d)):
            k.set(a, f + 1, b, STEEL)
        hung(k, x + w // 2, f + 5, z + d // 2, SAFE)
    for x, z in ((CX - 9, CZ + 6), (CX + 9, CZ + 6)):
        k.set(x, f + 1, z, 'cauldron')
    k.fill(CX - 7, f + 1, CZ + 9, CX - 4, f + 1, CZ + 9, WOOD).set(CX - 7, f + 2, CZ + 9, 'brewing_stand').set(CX - 5, f + 2, CZ + 9, EMBER).set(CX - 4, f + 1, CZ + 8, 'warped_stairs[facing=south]')
    k.note(CX + 5, f + 1, CZ + 8, 'Developing Log', 'Frame 1. Nothing came up in the tray. Left it the full time.\nFrame 2. Left it twice as long. Nothing.',
           'Frame 9. It came up all at once and it was this room with me in it, seen from the wrong side.\nI have stopped looking at the prints. I am not sure who started.', facing='north')
    k.stand(CX + 9, f + 1, CZ + 8, 135, 'lightproof')

    # the dry side: the enlarger, prints on a cord, a guillotine and paper
    f = F[1]
    k.fill(CX - 11, f + 1, CZ - 3, CX - 7, f + 1, CZ + 3, WOOD).fill(CX - 10, f + 1, CZ - 2, CX - 7, f + 1, CZ + 2, 'white_concrete')
    k.fill(CX - 11, f + 2, CZ, CX - 11, f + 7, CZ, STEEL).fill(CX - 10, f + 6, CZ, CX - 9, f + 6, CZ, STEEL).fill(CX - 9, f + 5, CZ - 1, CX - 7, f + 7, CZ + 1, BLACK).set(CX - 8, f + 4, CZ, 'waxed_weathered_copper_bulb[lit=true]')
    for i, x in enumerate(range(CX - 6, CX + 8)):           # a cord from wall to wall with prints on it
        k.set(x, f + 6, CZ - 9, 'iron_bars')
        if i % 3 != 2:
            k.fill(x, f + 3, CZ - 9, x, f + 5, CZ - 9, 'white_concrete' if i // 3 % 2 else 'black_concrete')
    k.fill(CX + 7, f + 1, CZ - 4, CX + 10, f + 1, CZ - 1, WOOD).set(CX + 8, f + 2, CZ - 3, 'stonecutter[facing=east]').set(CX + 9, f + 2, CZ - 1, 'white_carpet').set(CX + 7, f + 2, CZ - 1, EMBER)
    k.shelves(CX - 3, f + 1, CZ + 11, 'north', 7, 4).loot(CX + 11, f + 1, CZ + 2, 'west').set(CX + 10, f + 1, CZ + 5, 'barrel[facing=up]').set(CX + 10, f + 2, CZ + 5, 'barrel[facing=up]')
    k.note(CX - 6, f + 1, CZ + 6, 'The Door', 'We cut a door in frame 8. There was no other way round to the slot and we had crates.', 'It was the only one he was in.', facing='north')

    # the beds, with the table where the film boxes used to be
    f = F[2]
    for q, colour in ((160, 'cyan'), (200, 'magenta'), (240, 'black'), (300, 'cyan'), (340, 'light_gray')):
        a = math.radians(q)
        x, z = round(CX + 9 * math.cos(a)), round(CZ + 9 * math.sin(a))
        way = 'west' if abs(math.cos(a)) > 0.72 and math.cos(a) < 0 else 'east' if abs(math.cos(a)) > 0.72 else 'north'
        k.bed(x, f + 1, z, way, colour)
        ex, ez = DIRS[RIGHT[way]]
        k.set(x + ex, f + 1, z + ez, 'barrel[facing=up]')
    k.table(CX - 1, f + 1, CZ + 7, 3, 2, 'warped', ('red_candle[candles=2,lit=true]', 'cake[bites=2]'), None).set(CX - 2, f + 1, CZ + 7, 'warped_stairs[facing=west]').set(CX + 2, f + 1, CZ + 8, 'warped_stairs[facing=east]')
    k.set(CX + 7, f + 1, CZ + 8, 'smoker[facing=north]').set(CX + 8, f + 1, CZ + 7, 'cauldron')
    for f in F:
        for q in range(0, 360, 45):                         # green safelights, not one of them bright enough to hurt
            hung(k, CX + 8.4 * math.cos(math.radians(q + f * 5)), f + 5, CZ + 8.4 * math.sin(math.radians(q + f * 5)), SAFE)
    k.path([(LX + 4, CZ + 10), (LX + 9, CZ + 4), (LX + 8, CZ - 1)], 3, 'cc:grain_stone', 0)
    bleach(k, oval(43, 29, 46, 31, 2.6), 9)
    finish(k)


# 3. The Drying Line

def homestead(near, who, a, door=0.0):
    """The same hut on the same hill from nearer and nearer. near is how big it is, who (u, v, size) is somebody on the path or None and door how far it stands open, 0 to 1."""
    cx, by, s = a * 0.52, 0.34 - 0.1 * (near - 1) / 4, near * 0.055
    ridge = lambda u: by + 0.03 * math.sin(u * 5 + near) + 0.02 * near * math.cos((u - cx) * 2.2) - 0.02 * near
    things = [(disc(a * 0.24, 0.82, 0.075), 0.3), (below(lambda u: by + 0.16 + 0.05 * math.sin(u * 4.1 + 1.0)), 0.55), (below(ridge), 0.2)]
    tx = cx - 3.4 * s
    things += [(box(tx - 0.22 * s, by - 0.1 * s, tx + 0.22 * s, by + 2.6 * s), 0.05), (disc(tx, by + 3.6 * s, 1.5 * s, 1.7 * s), 0.04)]
    things += [(box(cx - 1.7 * s, by - 0.2 * s, cx + 1.7 * s, by + 2.0 * s), 0.12), (poly((cx - 2.2 * s, by + 1.9 * s), (cx + 2.2 * s, by + 1.9 * s), (cx, by + 4.1 * s)), 0.72),
               (box(cx + 0.9 * s, by + 3.0 * s, cx + 1.4 * s, by + 4.4 * s), 0.72), (box(cx - 0.45 * s, by - 0.2 * s, cx + 0.45 * s, by + 1.4 * s), 0.95 if not door else 0.6),
               (box(cx + 0.8 * s, by + 0.6 * s, cx + 1.4 * s, by + 1.3 * s), 0.0), (box(cx - 1.4 * s, by + 0.6 * s, cx - 0.8 * s, by + 1.3 * s), 0.0)]
    if door:
        things.append((box(cx - 0.45 * s, by - 0.2 * s, cx - 0.45 * s + 0.9 * s * door, by + 1.4 * s), 0.0))
    things.append((lambda u, v: v < by - 0.15 * s and abs(u - cx - 0.10 * math.sin((by - v) * 9)) < 0.03 * near ** 0.6 + (by - v) * 0.16, 0.62))
    if who:
        x, y, h = who
        things += [(box(x - 0.13 * h, y, x + 0.13 * h, y + 0.72 * h), 0.98), (disc(x, y + 0.86 * h, 0.13 * h), 0.98)]
    return scene(lambda u, v: 0.78 + 0.22 * v, *things)


def peg(k, x, y, z, way, high=8):
    """A clothes peg over the line. x, y, z is the middle of the line at its place and way where the print faces."""
    fx, fz = DIRS[way]
    sx, sz = fz, -fx
    for d in (-1, 1):
        for j in range(-high + 3, 4):
            out = d * (2 if j > 0 else 1)
            for w in (0, 1):
                k.set(x + fx * out + sx * w, y + j, z + fz * out + sz * w, WOOD)
    for w in (0, 1):
        k.set(x + sx * w, y + 1, z + sz * w, STEEL)
        for d in (-3, 3):
            k.set(x + fx * d + sx * w, y + 1, z + fz * d + sz * w, STEEL)
    return k


def hung_print(k, x, y, z, way, w, h, look, rim=1, curl=True):
    """A print on white paper with its lower edge curled towards whoever looks at it. x, y, z is the lower left corner."""
    fx, fz = DIRS[way]
    shot = photo(w - 2 * rim, h - 2 * rim, look)
    for i in range(w):
        for j in range(h):
            what = shot.get((i - rim, j - rim), 'white_concrete')
            out = (2 if j == 0 else 1 if j < 3 else 0) if curl else 0
            k.set(x + fz * i + fx * out, y + j, z - fx * i + fz * out, what)
            if curl and j in (0, 2):
                k.set(x + fz * i + fx * (out - 1), y + j, z - fx * i + fz * (out - 1), 'white_concrete')
    return k


def drying_line(c):
    """Four prints of the same hut, each nearer than the last, and a fifth that nobody hung up. The hill has run out of that one over the yard and the door of the hut opens."""
    k = Potter(c.build('negative_drying_line', (108, 52, 66), 'four prints were hung up to dry and they have grown, each one more than the last. There is a fifth on the line now. The hill comes out of it and down to the ground '
                       'and the crew has moved into the hut that is on it'), grain=(3.0, 2.4))
    ZL, XL = 9, 94                                          # the long leg runs along z 9 and the short one along x 94

    # the posts, each a good deal higher than the last, and the line
    posts = ((4, ZL, 18), (36, ZL, 26), (XL, ZL, 43), (XL, 60, 47))
    for i, (x, z, h) in enumerate(posts):
        w = 1 + (i > 1)
        for y in range(1, h + 1):
            k.fill(x, y, z, x + w, y, z + w, 'black_concrete' if y // 5 % 2 else 'white_concrete')
        k.ball(x + w / 2, h + 1.4, z + w / 2, 1.6 + 0.3 * i, STEEL)
        for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            q = 4 + i
            k.line((x + a, 5 + i * 2, z + b), (x + a * q, 0, z + b * q), BLACK)
    rope = {}
    for (x0, z0, h0), (x1, z1, h1) in zip(posts, posts[1:]):
        n = max(abs(x1 - x0), abs(z1 - z0))
        for i in range(n + 1):
            t = i / n
            y = h0 - 1 + (h1 - h0) * t - 9.0 * t * (1 - t) * (0.6 + n / 80)
            rope[round(x0 + (x1 - x0) * t), round(z0 + (z1 - z0) * t)] = y
    last = None
    for (x, z), y in rope.items():
        if last and abs(round(y) - last) > 1:
            k.fill(x, min(round(y), last), z, x, max(round(y), last), z, 'black_wool')
        k.set(x, y, z, 'black_wool')
        last = round(y)

    # the four that were hung
    shots = ((8, 10, 13, homestead(1.0, (0.36, 0.05, 0.14), 0.77)), (20, 13, 16, homestead(1.7, (0.52, 0.09, 0.17), 0.81)), (41, 18, 21, homestead(2.9, (0.56, 0.06, 0.25), 0.86)),
             (64, 25, 28, homestead(4.6, None, 0.89, 0.45)))
    for x, w, h, look in shots:
        top = min(round(rope[x + i, ZL]) for i in (1, w - 2)) - 2
        hung_print(k, x, top - h + 1, ZL, 'south', w, h, look, rim=1 + (w > 15))
        for i in (max(1, w // 5), w - 2 - max(1, w // 5)):
            y = round(rope[x + i, ZL])
            for j in range(top, y):
                k.set(x + i, j, ZL, 'white_concrete').set(x + i + 1, j, ZL, 'white_concrete')
            peg(k, x + i, y, ZL, 'south')
        # They are still dripping.
        k.disc(x + w / 2, 0, ZL + 2, w * 0.36, 'orange_concrete')
        for i in range(2, w - 1, 5):
            for j in range(1, 1 + (i * 7 + w) % 4):
                k.set(x + i, top - h + 1 - j, ZL + 2, 'orange_stained_glass')
    for i, (x, w, h, look) in enumerate(shots):             # pencil on the back
        lettering(k, x + w // 2 + 5, max(5, 4 + i * 2), ZL, 'north', '%d OF 4' % (i + 1), 'gray_concrete') if w > 16 else None

    # the fifth. Flat at the top, then the hill comes out of the paper
    PZ, PW, PH = 14, 41, 42                                 # it runs from z 14 and stands on the ground
    a = PW / PH
    far = scene(lambda u, v: 0.74 + 0.26 * v, (disc(a * 0.22, 0.86, 0.06), 0.3), (disc(a * 0.8, 0.9, 0.11, 0.03), 0.5), (disc(a * 0.7, 0.87, 0.09, 0.025), 0.5),
                (below(lambda u: 0.56 + 0.05 * math.sin(u * 6.1 + 1.0)), 0.6), (below(lambda u: 0.47 + 0.05 * math.sin(u * 4.3 + 0.2)), 0.42), (below(lambda u: 0.36 + 0.03 * math.sin(u * 7)), 0.2))
    shot = photo(PW - 4, PH - 4, far)
    for i in range(PW):
        for j in range(PH):
            k.set(XL, 1 + j, PZ + i, shot.get((i - 2, j - 2), 'white_concrete')).set(XL + 1, 1 + j, PZ + i, 'white_concrete')
    for i in (8, PW - 10):
        y = round(rope[XL, PZ + i])
        for j in range(PH, y):
            k.set(XL, j, PZ + i, 'white_concrete').set(XL, j, PZ + i + 1, 'white_concrete')
        peg(k, XL, y, PZ + i, 'west', 9)
    for i, ch in enumerate('5 OF 4'):                       # in pencil, twice the size of the others
        for u, v in pixels(ch)[0] if ch != ' ' else ():
            z = PZ + 36 - (0, 0, 11, 19, 0, 30)[i] - 2 * u
            k.fill(XL + 1, 24 + 2 * (4 - v), z - 1, XL + 1, 25 + 2 * (4 - v), z, 'gray_concrete')
    lettering(k, XL + 1, 9, PZ + 27, 'east', 'MFLUX', 'orange_concrete')
    k.fill(XL + 1, 7, PZ + 5, XL + 1, 7, PZ + 29, 'orange_concrete').fill(XL + 1, 15, PZ + 5, XL + 1, 15, PZ + 29, 'orange_concrete').fill(XL + 1, 7, PZ + 5, XL + 1, 15, PZ + 5, 'orange_concrete').fill(XL + 1, 7, PZ + 29, XL + 1, 15, PZ + 29, 'orange_concrete')

    MZ = PZ + PW // 2
    out_ = lambda z: 30 + 6 * math.sin(z * 0.16) + 3 * math.sin(z * 0.37 + 1) - 0.02 * (z - MZ) ** 2

    def hill(x, z):
        """How high the ground stands that has come out of the picture."""
        s, reach = XL - x, out_(z)
        edge = min(z - PZ - 1, PZ + PW - 2 - z)
        if s < 1 or s > reach or edge < 0:
            return 0
        t = s / reach
        h = 14 + 1.6 * math.sin(z * 0.3 + 0.5) + 1.2 * math.sin(z * 0.17 + s * 0.2)
        h = 9.0 + (h - 9.0) * max(0, 1 - s / 5) if s < 17 and abs(z - MZ) < 11 else h * (1 - 0.25 * min(1, s / 12))
        fall = max(0.0, (t - 0.55) / 0.45)
        return h * (1 - fall * fall * (3 - 2 * fall)) * min(1, 0.45 + edge / 6)
    land = {(x, z): hill(x, z) for x in range(XL - 42, XL) for z in range(PZ, PZ + PW)}
    for (x, z), h in land.items():
        t = round(h)
        if t >= 1:
            k.fill(x, 0, z, x, t - 1, z, 'cc:blue_earth').set(x, t, z, 'cc:inverted_turf')
        elif h > 0:
            k.set(x, 0, z, 'cc:inverted_turf')

    # the hut on it. Its front stands in the yard and its back is still paper
    HX0, HX1, HZ0, HZ1, G = XL - 13, XL - 1, MZ - 8, MZ + 8, 9
    k.fill(HX0 - 3, 0, HZ0 - 1, HX1, G - 1, HZ1 + 1, 'cc:blue_earth')
    for x in range(HX0 - 3, HX1 + 1):
        for z in range(HZ0 - 1, HZ1 + 2):
            k.set(x, G, z, 'cc:inverted_turf')
            k.air(x, G + 1, z, x, G + 8, z)
    k.fill(HX0, 1, HZ0, HX1, G - 1, HZ1, 'cc:grain_stone').fill(HX0, G, HZ0, HX1, G, HZ1, WOOD)
    for y in range(G + 1, G + 10):
        for x in range(HX0, HX1 + 1):
            for z in (HZ0, HZ1):
                beam_ = x in (HX0, HX0 + 6) or y in (G + 1, G + 9)
                k.set(x, y, z, WOOD if beam_ else 'white_concrete')
        for z in range(HZ0, HZ1 + 1):
            beam_ = z in (HZ0, HZ0 + 5, HZ1 - 5, HZ1) or y in (G + 1, G + 9) or y == G + 5 and not HZ0 + 5 < z < HZ1 - 5
            k.set(HX0, y, z, WOOD if beam_ else 'white_concrete')
        k.air(HX0 + 1, y, HZ0 + 1, HX1, y, HZ1 - 1)
    for j in range(10):                                     # the roof, darker than the sky behind it
        z0, z1 = HZ0 - 2 + j, HZ1 + 2 - j
        y = G + 9 + j
        for x in range(HX0 - 2, HX1 + 1):
            k.set(x, y, z0, 'polished_blackstone_brick_stairs[facing=south]' if z0 < z1 else 'polished_blackstone_bricks').set(x, y, z1, 'polished_blackstone_brick_stairs[facing=north]' if z0 < z1 else 'polished_blackstone_bricks')
        for z in range(z0 + 1, z1):
            k.set(HX0, y, z, 'white_concrete' if (z - MZ) % 5 else WOOD)
            for x in range(HX0 + 1, HX1 + 1):
                k.set(x, y, z, 'air')
        for z in (z0, z1):
            k.set(HX0 - 2, y, z, WOOD)
    k.fill(HX0 + 3, G + 12, HZ0 + 2, HX0 + 5, G + 21, HZ0 + 4, 'polished_blackstone_bricks').ring(HX0 + 2, G + 21, HZ0 + 1, HX0 + 6, G + 21, HZ0 + 5, 'white_concrete').set(HX0 + 4, G + 22, HZ0 + 3, 'campfire[lit=true,signal_fire=true]')
    k.fill(HX0 + 4, G + 12, HZ0 + 3, HX0 + 4, G + 20, HZ0 + 3, 'polished_blackstone_bricks')
    for z in (HZ0 + 2, HZ1 - 3):                            # windows and the door
        k.fill(HX0, G + 3, z, HX0, G + 4, z + 1, 'white_stained_glass').fill(HX0, G + 6, z, HX0, G + 7, z + 1, 'white_stained_glass')
    k.air(HX0, G + 1, MZ - 1, HX0, G + 4, MZ + 1).fill(HX0, G + 5, MZ - 2, HX0, G + 5, MZ + 2, WOOD).fill(HX0 - 1, G + 6, MZ - 3, HX0 - 1, G + 6, MZ + 3, 'polished_blackstone_brick_slab[type=bottom]')
    k.fill(HX0 + 1, G + 1, MZ + 2, HX0 + 3, G + 4, MZ + 2, WOOD).set(HX0 + 3, G + 2, MZ + 1, 'lever[face=wall,facing=north]')
    for y in (G + 14, G + 15):
        k.fill(HX0, y, MZ - 1, HX0, y, MZ + 1, 'white_stained_glass')
    # Inside: half a room. The other half is on the paper.
    k.fill(HX0 + 1, G + 9, HZ0 + 1, HX1, G + 9, HZ1 - 1, WOOD)
    k.ladder(HX1 - 3, HZ0 + 1, G + 1, G + 9, 'south', WOOD).air(HX1 - 3, G + 10, HZ0 + 1, HX1 - 3, G + 11, HZ0 + 1)
    inside = scene(0.7, (box(0, 0, 3, 0.2), 0.4), (box(1.05, 0.2, 1.55, 0.85), 0.9), (box(1.12, 0.26, 1.48, 0.78), 0.15), (box(0.3, 0.1, 0.95, 0.42), 0.15), (box(0.36, 0.0, 0.42, 0.12), 0.15), (box(0.83, 0.0, 0.89, 0.12), 0.15),
                   (disc(0.6, 0.62, 0.1, 0.13), 0.0), (box(0.45, 0.4, 0.76, 0.52), 0.0))
    for (i, j), block in photo(15, 8, inside).items():
        k.set(XL, G + 1 + j, HZ0 + 1 + i, block)
    k.table(HX1 - 5, G + 1, MZ - 3, 2, 3, 'warped', ('red_candle[candles=2,lit=true]', 'flower_pot', 'flower_pot'), None).set(HX1 - 6, G + 1, MZ - 2, 'warped_stairs[facing=west]').set(HX1 - 3, G + 1, MZ - 2, 'warped_stairs[facing=east]')
    k.set(HX0 + 4, G + 1, HZ0 + 1, 'smoker[facing=south]').set(HX0 + 5, G + 1, HZ0 + 1, 'cauldron').shelves(HX0 + 7, G + 1, HZ1 - 1, 'north', 4, 4)
    k.set(HX0 + 1, G + 1, MZ - 3, 'black_carpet').loot(HX1 - 1, G + 1, HZ1 - 2, 'west')
    k.note(HX1 - 4, G + 1, MZ + 2, 'Two Cups', 'The door in the last one opens. There were two cups on the table and both were warm.', 'We sit on this side of the table. On the other side it is paper. Somebody is drawn there.', facing='west')
    for z, colour in ((MZ - 4, 'black'), (MZ - 1, 'cyan'), (MZ + 2, 'magenta')):
        k.bed(HX1 - 2, G + 10, z, 'east', colour)
    k.set(HX1 - 2, G + 10, MZ + 4, 'barrel[facing=up]').set(HX1 - 2, G + 11, MZ + 4, EMBER)
    k.loot(HX0 + 2, G + 10, MZ + 3, 'east', kind='barrel')
    for x, y, z in ((HX0 + 4, G + 6, MZ - 4), (HX0 + 7, G + 6, MZ + 4), (HX0 + 5, G + 14, MZ)):
        hung(k, x, y, z, SAFE)

    # the tree that came out with it and the path down
    TX, TZ = XL - 16, PZ + 6
    ty = round(land[TX, TZ])
    k.fill(TX, ty, TZ, TX + 1, ty + 11, TZ + 1, 'cyan_terracotta').line((TX, ty + 7, TZ), (TX - 4, ty + 11, TZ - 2), 'cyan_terracotta').line((TX + 1, ty + 8, TZ + 1), (TX + 4, ty + 12, TZ + 3), 'cyan_terracotta')
    for q in ((0, 15, 0, 5.2), (-4, 13, -2, 3.8), (4, 14, 3, 3.6), (1, 18, 1, 3.6)):
        k.ball(TX + q[0], ty + q[1], TZ + q[2], q[3], {'magenta_concrete': 5, 'magenta_wool': 1, 'purple_concrete': 1}, rough=0.25)
    way_ = smooth([(HX0 - 1, 0, MZ), (HX0 - 7, 0, MZ + 2), (HX0 - 14, 0, MZ - 3), (HX0 - 22, 0, MZ + 1), (HX0 - 31, 0, MZ + 3), (HX0 - 42, 0, MZ - 4)], 24)
    done = set()
    for x, _, z in way_:
        for dz in (-1, 0, 1):
            for dx in (0, 1):
                p = (round(x) + dx, round(z) + dz)
                if p in done:
                    continue
                done.add(p)
                t = next((y for y in range(14, -1, -1) if k.get(p[0], y, p[1])), None)
                if t is not None and p[0] < HX0:
                    k.set(p[0], t, p[1], 'cc:ghost_print')
                elif t is None:
                    k.set(p[0], 0, p[1], 'cc:ghost_print')
    for i in range(0, len(way_) - 10, 14):                  # somebody's tracks, up and not down
        x, _, z = way_[i]
        p = (round(x), round(z) + (i // 14) % 2)
        t = next((y for y in range(14, -1, -1) if k.get(p[0], y, p[1])), None)
        if t is not None and p[0] < HX0 - 1:
            k.set(p[0], t, p[1], 'black_concrete')

    # the yard: the keeper's booth, the washing bath, a basket of pegs and his rule
    BX, BZ = 10, 34
    k.fill(BX, 0, BZ, BX + 10, 0, BZ + 8, WOOD)
    for y in range(1, 8):
        for x in range(BX, BX + 11):
            for z in range(BZ, BZ + 9):
                if x in (BX, BX + 10) or z in (BZ, BZ + 8):
                    post = x in (BX, BX + 10) and z in (BZ, BZ + 8)
                    pane = y in (3, 4) and (z == BZ and BX + 6 <= x <= BX + 8 or x == BX + 10 and BZ + 3 <= z <= BZ + 5)
                    k.set(x, y, z, WOOD if post or y in (1, 7) else 'black_stained_glass' if pane else BLACK)
                else:
                    k.set(x, y, z, 'air')
    for j in range(6):                                      # a roof with one slope
        k.fill(BX - 1, 8 + j // 2, BZ - 1 + j * 2, BX + 11, 8 + j // 2, BZ + j * 2, 'white_concrete' if j % 2 else 'light_gray_concrete')
        for x in (BX, BX + 10):
            k.fill(x, 7, min(BZ + 8, BZ + j * 2), x, 7 + j // 2, min(BZ + 8, BZ + j * 2), BLACK).fill(x, 7, min(BZ + 8, BZ - 1 + j * 2), x, 7 + j // 2, min(BZ + 8, BZ - 1 + j * 2), BLACK)
    k.fill(BX, 7, BZ + 8, BX + 10, 9, BZ + 8, BLACK)
    k.air(BX + 2, 1, BZ, BX + 3, 3, BZ)
    k.fill(BX + 6, 1, BZ + 1, BX + 8, 1, BZ + 1, WOOD).set(BX + 6, 2, BZ + 1, EMBER).set(BX + 8, 2, BZ + 1, 'white_carpet').set(BX + 7, 1, BZ + 2, 'warped_stairs[facing=south]')
    k.bed(BX + 3, 1, BZ + 7, 'west', 'light_gray').loot(BX + 9, 1, BZ + 6, 'west').set(BX + 9, 1, BZ + 7, 'barrel[facing=up]').shelves(BX + 5, 1, BZ + 7, 'north', 3, 4)
    k.note(BX + 1, 1, BZ + 3, 'Line Keeper', 'The prints were hung to dry. They are still drying. They are not getting drier. They are getting larger.',
           'I measured one in spring and one in autumn. I did not write down which. The hills in the picture have been moving. They were not hills I took.', facing='east')
    k.note(BX + 5, 1, BZ + 4, 'Count', 'Morning count: four prints, eight pegs. Evening count: four prints, eight pegs.', 'This morning there were five. I do not own that many pegs.', facing='west')
    hung(k, BX + 5, 5, BZ + 4, SAFE)
    k.stand(BX + 13, 1, BZ + 2, 0, 'lightproof')
    # The bath they were washed in.
    for x in range(32, 51):
        for z in range(36, 48):
            rim = x in (32, 33, 49, 50) or z in (36, 37, 46, 47)
            k.set(x, 0, z, 'white_concrete')
            k.set(x, 1, z, 'white_concrete' if rim else 'water')
            if (x in (32, 50) or z in (36, 47)) and (x + z) % 9:
                k.set(x, 2, z, 'smooth_quartz_slab[type=bottom]')
    lay(k, 35, 0, 45, photo(11, 7, homestead(2.0, None, 1.5)), 'south')
    for x0, z0 in ((38, 50), (41, 51)):                     # tongs, leaning on it
        k.line((x0, 1, z0 + 4), (x0 + 4, 3, z0 - 5), WOOD)
    k.drum(27, 1, 6, 54, 5, {'warped_planks': 2, 'stripped_warped_hyphae[axis=x]': 1, 'cyan_terracotta': 1}, inside=WOOD).disc(27, 0, 54, 5, WOOD).disc(27, 4, 54, 4, WOOD)
    peg(k, 25, 11, 53, 'south', 9)
    peg(k, 29, 13, 55, 'west', 9)
    for i in range(24):                                     # his folding rule, open against the third print
        k.fill(58, 1 + i, ZL + 8 - i // 3, 60, 1 + i, ZL + 8 - i // 3, 'yellow_concrete' if i % 4 else 'black_concrete')
    bleach(k, oval(52, 32, 56, 34, 2.8), 9)
    finish(k)


# 4. The Light Table, the keeper's place

def seat_(a, sitter=0.0):
    """The studio's chair from the front, and somebody in it who has come nearer by so much."""
    things = [(box(0, 0, 2, 0.16), 0.8), (box(0.24, 0.3, 0.76, 0.9), 0.35), (box(0.31, 0.38, 0.69, 0.82), 0.55), (box(0.18, 0.04, 0.26, 0.95), 0.1), (box(0.74, 0.04, 0.82, 0.95), 0.1), (box(0.18, 0.3, 0.82, 0.4), 0.1)]
    if sitter:
        things += [(poly((0.27, 0.34), (0.73, 0.34), (0.68, 0.6), (0.32, 0.6)), 0.0), (box(0.3, 0.05, 0.44, 0.4), 0.0), (box(0.56, 0.05, 0.7, 0.4), 0.0), (box(0.38, 0.6, 0.62, 0.84), 0.0)]
    return scene(0.7, *things)


def eyes_(near):
    """A dark head with two eyes, from nearer and nearer."""
    s = near
    return scene(0.85, (disc(0.5, 0.12 - 0.2 * s, 0.42 * s + 0.1, 0.4 * s), 0.02), (disc(0.5, 0.56, 0.17 * s + 0.08, 0.2 * s + 0.1), 0.02),
                 (disc(0.5 - 0.09 * s, 0.58, 0.05 * s + 0.01), 1.0), (disc(0.5 + 0.09 * s, 0.58, 0.05 * s + 0.01), 1.0), (disc(0.5 - 0.09 * s, 0.58, 0.018 * s), 0.0), (disc(0.5 + 0.09 * s, 0.58, 0.018 * s), 0.0))


SHEET = (scene(0.9, (below(lambda u: 0.34 + 0.05 * math.sin(u * 6)), 0.5), (disc(0.5, 0.5, 0.34), 0.05), (disc(0.5, 0.5, 0.23), 0.98), (box(0, 0, 1, 0.16), 0.3)),      # the way in
         scene(0.9, (box(0, 0, 1, 0.14), 0.45), (box(0.26, 0.52, 0.66, 0.86), 0.03), (box(0.66, 0.6, 0.84, 0.78), 0.03), (disc(0.8, 0.69, 0.05), 0.9), (poly((0.44, 0.54), (0.5, 0.54), (0.24, 0.05), (0.16, 0.05)), 0.03),
               (poly((0.44, 0.54), (0.5, 0.54), (0.84, 0.05), (0.76, 0.05)), 0.03), (box(0.44, 0.08, 0.5, 0.54), 0.03)),                                                       # the camera
         seat_(1.0),
         seat_(1.0, 1.0),
         None,                                                                                                                                                              # the plate
         scene(0.85, (box(0, 0, 1, 0.12), 0.5), (box(0.36, 0.1, 0.48, 0.45), 0.02), (box(0.53, 0.1, 0.65, 0.45), 0.02), (box(0.32, 0.36, 0.69, 0.7), 0.02), (disc(0.505, 0.8, 0.12, 0.13), 0.02),
               (box(0.42, 0.78, 0.47, 0.83), 1.0), (box(0.54, 0.78, 0.59, 0.83), 1.0)),
         eyes_(1.0),
         eyes_(2.1),
         scene(0.02, (disc(0.5, 0.5, 0.46, 0.3), 1.0), (disc(0.5, 0.5, 0.24), 0.35), (disc(0.5, 0.5, 0.12), 0.0)))


def light_table(c):
    """A sheet of nine pictures on a table lit from below, the enlarger over it and what lay about: a loupe, a glove, a red pencil and the pot the film came in."""
    k = Potter(c.build('negative_light_table', (108, 66, 110), 'nine pictures lie on the table and in each of them something is nearer than in the last. The plate in the middle is the only one that shows nothing yet. '
                       'It lies under the enlarger, somebody has drawn a ring round it and the lamp is on'), grain=(3.2, 2.6))
    CX, CZ, HALF = 54, 54, 31

    # the table and the sheet on it
    for x in range(CX - HALF - 4, CX + HALF + 5):
        for z in range(CZ - HALF - 4, CZ + HALF + 5):
            u, v = abs(x - CX), abs(z - CZ)
            d = max(u, v)
            corner = math.hypot(max(0, u - HALF + 4), max(0, v - HALF + 4))
            if corner > 7.6:
                continue
            if d <= HALF and corner <= 4.4:
                k.set(x, 0, z, 'white_concrete' if d > 27 else 'black_concrete')
            else:
                k.set(x, 0, z, STEEL).set(x, 1, z, 'smooth_quartz_slab[type=bottom]' if d > HALF + 3 or corner > 6.6 else STEEL)
    for i in range(-26, 27):                                # holes down the four sides of the sheet
        if i % 4 in (0, 1):
            for w in (24, 25):
                k.set(CX + i, 0, CZ - w, 'white_concrete').set(CX + i, 0, CZ + w, 'white_concrete')
    for n, look in enumerate(SHEET):
        x0, z0 = CX - 20 + (n % 3) * 14, CZ - 20 + (n // 3) * 14
        if look:
            for (i, j), block in photo(13, 13, look).items():
                k.set(x0 + i, 0, z0 + 12 - j, block)
        else:
            for i in range(13):
                for j in range(13):
                    rim = i in (0, 12) or j in (0, 12)
                    k.set(x0 + i, 0, z0 + j, 'sea_lantern' if rim and (i + j) % 3 == 0 else 'snow_block' if rim or math.hypot(i - 6, j - 6) > 4.4 else 'white_concrete' if (i * 5 + j * 3) % 7 else 'light_gray_concrete')
    for i in range(420):                                    # the ring, in red pencil, by hand
        a = i / 420 * TAU * 1.12
        r = 9.0 + 0.5 * math.sin(a * 2.3) + 0.5 * a / TAU
        k.set(CX + r * math.cos(a - 2.2), 0, CZ + r * math.sin(a - 2.2), 'red_concrete')

    # the enlarger. A stair winds up inside its column and a bridge runs out to the head
    EZ, ARM = 10, 45
    k.fill(CX - 12, 0, EZ - 7, CX + 12, 1, EZ + 7, BLACK).fill(CX - 11, 2, EZ - 6, CX + 11, 2, EZ + 6, BLACK)
    for w in range(-2, 3):
        k.set(CX + w, 1, EZ + 7, 'polished_blackstone_brick_stairs[facing=north]').set(CX + w, 2, EZ + 6, 'polished_blackstone_brick_stairs[facing=north]')
    for x in range(CX - 5, CX + 6):
        for z in range(EZ - 5, EZ + 6):
            d = max(abs(x - CX), abs(z - EZ))
            for y in range(3, 62):
                if abs(x - CX) in (4, 5) and abs(z - EZ) in (4, 5) and not (abs(x - CX) == 5 and abs(z - EZ) == 5):
                    k.set(x, y, z, BLACK if y % 10 else 'white_concrete')
                elif d == 4 and y % 6 == 3 and y > 6:
                    k.set(x, y, z, STEEL)
    for y in range(7, 58):                                  # braces, and the scale that says how large the print will be
        t = y % 12
        w = -3 + t if t < 7 else 9 - t
        for s in (-1, 1):
            if abs(w) <= 3:
                k.soft(CX + s * 4, y, EZ + w, 'iron_bars').soft(CX + w, y, EZ - 4, 'iron_bars')
        if y % 4 == 0:
            k.set(CX + 5, y, EZ + 3, 'orange_concrete')
    k.fill(CX - 5, 60, EZ - 5, CX + 5, 62, EZ + 5, BLACK).fill(CX - 4, 63, EZ - 4, CX + 4, 63, EZ + 4, STEEL)
    k.fill(CX - 4, ARM, EZ - 4, CX + 4, ARM, EZ + 4, STEEL)
    k.spiral(CX, EZ, 3, ARM, 'smooth_quartz_slab', STEEL, 2, 0.75)
    under_spiral(k, CX, EZ, 3, BLACK, 2)
    k.air(CX - 2, ARM + 1, EZ + 3, CX + 2, ARM + 3, EZ + 5)
    for z in range(EZ + 4, CZ - 7):                         # the arm: a girder with a walk in it
        k.fill(CX - 3, ARM, z, CX + 3, ARM, z, STEEL if abs(z % 8) < 1 else BLACK)
        for s in (-3, 3):
            k.set(CX + s, ARM - 5, z, BLACK).set(CX + s, ARM + 1, z, 'iron_bars').set(CX + s, ARM + 6, z, BLACK)
            t = z % 10
            h = t if t < 5 else 10 - t
            k.set(CX + s, ARM - 5 + h, z, BLACK)
            if z % 10 == 0:
                k.fill(CX + s, ARM + 1, z, CX + s, ARM + 6, z, BLACK)
        if z % 10 == 0:
            k.fill(CX - 3, ARM + 6, z, CX + 3, ARM + 6, z, BLACK).fill(CX - 3, ARM - 5, z, CX + 3, ARM - 5, z, BLACK)
            hung(k, CX, ARM + 5, z, SAFE)
    for z in range(EZ + 4, CZ - 7):
        for s in (-2, 2):
            k.soft(CX + s, ARM + 1, z, 'air')
    # The head: a plate for the negative, the lamp house over it, bellows and lens under it.
    for x in range(CX - 12, CX + 13):
        for z in range(CZ - 12, CZ + 13):
            u, v = x - CX, z - CZ
            d = math.hypot(u, v)
            for y in range(ARM + 1, 65):
                t = y - ARM - 1
                r = lerp(((0, 9.6), (5, 10.4), (10, 8.6), (14, 5.0), (17, 3.4), (18, 0)), t)
                if d <= r:
                    k.set(x, y, z, 'air' if d <= r - 1.5 and t < 13 else 'white_concrete' if t in (6, 7) else STEEL if t > 14 else BLACK)
            if max(abs(u), abs(v)) <= 10 and abs(u) + abs(v) < 17:
                k.set(x, ARM, z, STEEL).set(x, ARM - 1, z, BLACK)
            for y in range(ARM - 9, ARM - 1):
                r = lerp(((ARM - 9, 4.6), (ARM - 2, 7.6)), y) + (0.8 if y % 2 else 0)
                if d <= r:
                    k.set(x, y, z, 'air' if d <= r - 1.7 else 'gray_wool' if y % 2 else 'black_wool')
            for y in range(ARM - 14, ARM - 9):
                if d <= (5.4 if y == ARM - 10 else 3.7):
                    k.set(x, y, z, 'white_stained_glass' if y == ARM - 14 and d < 2.8 else 'air' if d < 2.6 and y > ARM - 13 else 'sea_lantern' if y == ARM - 13 and d < 2.6 else STEEL if y in (ARM - 10, ARM - 13) else BLACK)
    for a in range(0, 360, 30):                             # vents
        q = math.radians(a)
        k.set(CX + 9.4 * math.cos(q), ARM + 11, CZ + 9.4 * math.sin(q), 'iron_bars')
    k.air(CX - 1, ARM + 1, CZ - 11, CX + 1, ARM + 3, CZ - 8)
    # In it: the negative in its plate, that one can look through, and whoever minded the lamp.
    neg = photo(9, 7, eyes_(1.0), ramp=GLASS)
    for (i, j), block in neg.items():
        k.set(CX - 4 + i, ARM, CZ - 3 + j, block).set(CX - 4 + i, ARM - 1, CZ - 3 + j, 'air')
    k.loot(CX + 7, ARM + 1, CZ + 3, 'west').set(CX + 6, ARM + 1, CZ + 5, 'barrel[facing=up]').set(CX + 6, ARM + 2, CZ + 5, EMBER).bed(CX - 6, ARM + 1, CZ + 3, 'south', 'black').set(CX - 7, ARM + 1, CZ - 2, 'barrel[facing=up]')
    k.shelves(CX - 2, ARM + 1, CZ + 8, 'north', 5, 4).table(CX + 5, ARM + 1, CZ - 4, 2, 2, 'warped', ('white_carpet', 'red_candle[candles=2,lit=true]'), None).set(CX + 4, ARM + 1, CZ - 4, 'warped_stairs[facing=west]')
    k.note(CX - 6, ARM + 1, CZ, 'The Lamp', 'I put in the wrong negative to see what it would do. It printed the right one.', 'Stand here and look down through the glass. If it looks up you have waited too long.', facing='east')
    for a in (45, 135, 225, 315):
        hung(k, CX + 6 * math.cos(math.radians(a)), ARM + 6, CZ + 6 * math.sin(math.radians(a)), SAFE)

    # the film pot. The way down is in it
    PZ = 98
    for x in range(CX - 12, CX + 13):
        for z in range(PZ - 11, PZ + 12):
            d = math.hypot(x - CX, z - PZ)
            if d <= 10.4:
                k.set(x, 0, z, 'black_concrete')
                for y in range(1, 19):
                    front = z < PZ - 3 and abs(x - CX) <= 6 - max(0, y - 8) and y < 13
                    if d > 9 and not front:
                        k.set(x, y, z, 'light_gray_concrete' if y in (15, 17) else BLACK)
                    elif d <= 9 or front:
                        k.set(x, y, z, 'air')
            if d <= 11.3 and d > 9:
                k.set(x, 18, z, 'light_gray_concrete')
            if d <= 9:
                k.set(x, 14, z, BLACK if (x + z) % 2 else 'black_concrete')
    for x in range(CX + 4, CX + 26):                        # its lid, leaning on it
        for y in range(0, 24):
            for z in range(PZ - 11, PZ + 12):
                p = (x - CX - 14, y - 9.5, z - PZ)
                t = p[0] * 0.86 + p[1] * 0.5
                off = math.sqrt(max(0, sum(v * v for v in p) - t * t))
                if off <= 11 and abs(t) < (2.3 if off > 9.6 else 1.0):
                    k.soft(x, y, z, 'light_gray_concrete' if off > 9.6 or off < 6 else 'gray_concrete')
    k.set(CX - 7, 1, PZ - 2, 'barrel[facing=up]').set(CX - 7, 2, PZ - 2, EMBER).set(CX + 7, 1, PZ + 1, 'barrel[facing=up]').set(CX + 7, 2, PZ + 1, EMBER)
    hung(k, CX, 11, PZ + 5, SAFE)

    # the loupe
    LX, LZ = 92, 22
    for x in range(LX - 13, LX + 14):
        for z in range(LZ - 13, LZ + 14):
            d = math.hypot(x - LX, z - LZ)
            a = math.degrees(math.atan2(z - LZ, x - LX)) % 360
            if d <= 11.4:
                k.set(x, 0, z, 'white_concrete' if d < 10 else 'gray_concrete')
            for y in range(1, 27):
                r = 11.0 - y * 0.16 if y < 10 else 9.6 if y < 20 else 10.4 if y < 22 else 8.6 if y < 24 else 7.4
                if d <= r + 0.3:
                    if d > r - 1.2:
                        what = ('air' if 112 < a < 142 and y < 5 else STEEL if a % 45 < 6 else 'white_stained_glass') if y < 10 else BLACK if y < 20 else STEEL if y in (20, 21) else BLACK
                        if y in (12, 13, 17) and a % 6 < 3 and y != 12:
                            what = 'gray_concrete'
                        if y in (15, 16) and 120 < a < 175:
                            what = 'black_stained_glass'
                        k.set(x, y, z, what)
                    else:
                        k.set(x, y, z, 'air')
            if d <= 8.6:
                k.set(x, 11, z, WOOD).set(x, 23, z, 'light_blue_stained_glass' if d < 7 else BLACK).set(x, 24, z, 'light_blue_stained_glass' if d < 4.6 else 'air' if d < 6 else k.get(x, 24, z) or BLACK)
    spot = photo(13, 13, scene(0.9, (disc(0.5, 0.5, 0.42), 0.5), (box(0.3, 0.2, 0.7, 0.62), 0.02), (disc(0.5, 0.72, 0.13), 0.02), (box(0.42, 0.7, 0.47, 0.75), 1.0), (box(0.53, 0.7, 0.58, 0.75), 1.0)))
    for (i, j), block in spot.items():                      # what lies under it: somebody small, who looks up
        if math.hypot(i - 6, j - 6) < 6.6:
            k.set(LX - 6 + i, 0, LZ + 6 - j, block)
    k.ladder(LX + 7, LZ, 1, 11, 'west', STEEL).air(LX + 7, 12, LZ, LX + 7, 13, LZ)
    k.loot(LX - 2, 12, LZ - 7, 'south', kind='barrel').set(LX + 1, 12, LZ - 7, 'barrel[facing=up]').set(LX + 1, 13, LZ - 7, EMBER).set(LX - 6, 12, LZ + 2, 'warped_stairs[facing=south]')
    k.disc(LX, 11, LZ, 3.4, 'glass').bed(LX + 2, 12, LZ + 5, 'east', 'light_gray').shelves(LX - 3, 12, LZ + 7, 'north', 4, 4)
    for q in range(0, 360, 20):                             # a rail round the glass one looks down through, with a gap
        if q not in (160, 180, 200):
            k.set(LX + 4.2 * math.cos(math.radians(q)), 12, LZ + 4.2 * math.sin(math.radians(q)), 'warped_fence')
    k.table(LX - 7, 12, LZ - 2, 2, 3, 'warped', ('white_carpet', 'red_candle[candles=2,lit=true]', 'white_carpet'), None)
    k.note(LX - 4, 12, LZ - 3, 'Nine Frames', 'One is the way in. Two is the camera. Three is the chair and four is the chair with somebody in it.', 'Then it stands up. I have looked at nine through the glass and I do not want to do it again.', facing='south')
    for x, z in ((LX - 4, LZ), (LX + 4, LZ + 2)):
        hung(k, x, 17, z, SAFE)

    # a cotton glove, so that nobody leaves a finger mark. Five of them sleep in it, one to a finger
    GX, GZ = 12, 82
    fingers = [((x, z0), (x1, z1), r) for x, z0, x1, z1, r in ((3.2, 74, 2.6, 59, 2.5), (8.8, 72, 8.4, 53, 2.6), (14.6, 72, 14.8, 50, 2.7), (20.4, 73, 21.4, 54, 2.6), (20, 86, 29, 73, 2.7))]
    hand = {}
    for x in range(0, 36):
        for y in range(0, 12):
            for z in range(44, 104):
                p = (x, y, z)
                d = max(abs(y - 2.6) / 4.6, math.sqrt(((x - GX) / 11.2) ** 2 + ((z - GZ) / 11.5) ** 2 + ((y - 2.6) / 5.0) ** 2)) * 5 - 5
                for a, b, r in fingers:
                    d = melt(d, capsule(p, (a[0], 2.2, a[1]), (b[0], 2.0, b[1]), r + 0.4, r), 0.7)
                hand[p] = melt(d, capsule(p, (GX, 2.8, GZ + 4), (GX, 2.8, GZ + 30), 6.8, 8.6), 1.4)
    for p, d in hand.items():
        x, y, z = p
        hem = z in (98, 99)
        if d > (0.9 if hem else 0) or z > 99:
            continue
        if y == 0:
            k.set(x, 0, z, 'white_wool')
        elif d <= -1.0:
            k.set(x, y, z, 'air')
        else:
            k.set(x, y, z, 'light_gray_wool' if hem or z == 96 else 'white_wool')
    for x, z1 in ((8, 86), (12, 89), (16, 86)):             # three seams on the back of the hand
        for z in range(72, z1):
            top = next((y for y in range(11, 2, -1) if (k.get(x, y, z) or 'air') != 'air'), None)
            if top:
                k.set(x, top + 1, z, 'light_gray_wool')
    for (x0, z0), (x1, z1), r in fingers:                   # each finger is open to the palm
        dx, dz = (GX - x0) * 0.35, 9 if x0 != 20 or z0 != 86 else 0
        for i in range(60):
            t = i / 59
            x, z = x0 + dx + (x1 - x0 - dx) * t, z0 + dz + (z1 - z0 - dz) * t
            for a in (-1, 0, 1):
                for y in (1, 2):
                    if hand.get((round(x) + a, y, round(z)), 9) < -0.4:
                        k.set(round(x) + a, y, round(z), 'air')
    for (x, z), way, colour in (((3, 63), 'north', 'cyan'), ((8, 58), 'north', 'black'), ((15, 56), 'north', 'magenta'), ((21, 59), 'north', 'light_gray'), ((26, 77), 'north', 'black')):
        k.bed(x, 1, z, way, colour)
        if k.get(x, 1, z - 2) == 'air':
            k.set(x, 1, z - 2, 'white_candle[candles=1,lit=true]')
    k.table(GX - 1, 1, GZ - 2, 2, 2, 'warped', ('red_candle[candles=2,lit=true]', 'cake[bites=4]'), None).loot(GX - 7, 1, GZ + 1, 'east').set(GX - 6, 1, GZ + 4, 'barrel[facing=up]')
    k.note(GX + 4, 1, GZ + 4, 'Cotton Gloves', 'The gloves are so that nobody leaves a finger mark. We sleep in the left one. There are five of us and it has five fingers.', 'We have not found the right one. We have found its marks.', facing='west')
    hung(k, GX, 6, GZ + 2, SAFE)
    hung(k, GX + 3, 6, GZ - 6, SAFE)

    # the red pencil, put down by whoever drew the ring
    a, b = (71, 3.4, 92), (101, 3.2, 72)
    axis = (b[0] - a[0], b[2] - a[2])
    n = math.hypot(*axis)
    for x in range(64, 107):
        for y in range(0, 9):
            for z in range(66, 99):
                t = ((x - a[0]) * axis[0] + (z - a[2]) * axis[1]) / n
                side = ((x - a[0]) * axis[1] - (z - a[2]) * axis[0]) / n
                r = 3.1 if t > 0 else 3.1 + t * 0.42
                hexed = max(abs(y - 3.3), abs(y - 3.3) * 0.5 + abs(side) * 0.87)
                if -7 < t < n and hexed <= r and r > 0.4:
                    k.set(x, y, z, 'red_concrete' if t < -4 or 0 < t < n - 4 else 'birch_planks' if t <= 0 else 'yellow_concrete' if t < n - 2 else 'black_concrete')

    # two lengths of film stood round the table, and the filters
    for bend, looks in (([(15, 42), (13, 33), (18, 24), (26, 17), (28, 9), (22, 5)], (SHEET[1], SHEET[2], SHEET[3])),
                        ([(95, 39), (99, 45), (96, 53), (99, 61), (105, 62), (106, 54)], (SHEET[5], SHEET[6], SHEET[7]))):
        film(k, standing(curve(bend)), 1, 16, looks, 13, bar=2, edge=3)
    for i, tint in enumerate(('yellow', 'orange', 'pink', 'magenta', 'purple')):        # grades one to five
        x = 68 + i * 4
        for y in range(0, 10):
            for z in range(4, 14):
                rim = y in (0, 9) or z in (4, 13)
                k.set(x + y // 3, y, z + i % 2, 'white_concrete' if rim else tint + '_stained_glass')
    k.stand(CX + 9, 3, EZ + 2, 0, 'lightproof')
    k.loot(CX - 8, 3, EZ + 2, 'east', kind='barrel')
    k.set(CX - 9, 1, CZ + 37, 'barrel[facing=up]').set(CX - 9, 2, CZ + 37, EMBER)
    k.note(CX - 7, 1, CZ + 37, 'Last Exposure', 'The plate was set down in the light and left for the full time. It was left for a longer time than that.',
           'It should have come up by now. Whatever is on it has not decided. We stopped asking what it would be. We started asking it to hurry.', facing='north')
    k.lair((CX, 1, CZ), (CX, 1, PZ + 1))
    bleach(k, oval(CX, 55, 56, 57, 3.4), 10)
    finish(k)


# 5. The Photo Booth

def bigger(k, x, y, z, way, text, block, big=2, gap=2):
    """Letters of big blocks to a dot. x, y, z is the lower left corner for whoever reads them."""
    fx, fz = DIRS[way]
    at = 0
    for ch in text:
        if ch == ' ':
            at += 2 * big
            continue
        for u, v in pixels(ch)[0]:
            for i in range(big):
                for j in range(big):
                    q = at + u * big + i
                    k.set(x + fz * q, y + (4 - v) * big + j, z - fx * q, block)
        at += 3 * big + gap
    return at - gap


# Four poses, eleven wide and twelve high. The numbers are steps of TONES, dots are the curtain behind.
POSES = (("...55555...",                                    # he smiled
          "..5555555..",
          "..5111115..",
          "..5111115..",
          "..1061601..",
          "..1111111..",
          "..1110111..",
          "..1411141..",
          "..1400041..",
          "...14441...",
          "..4411144..",
          ".444404444."),
         ("...55555...",                                    # he blinked
          "..5555555..",
          "..5111115..",
          "..5111115..",
          "..1441441..",
          "..1111111..",
          "..1110111..",
          "..1111111..",
          "..1144411..",
          "...11111...",
          "..4411144..",
          ".444404444."),
         ("...........",                                    # there are two of them
          ".55555.000.",
          "555555500 0",
          "51111150000",
          "51111156060",
          "10616010000",
          "11111110000",
          "11101110000",
          "1144411000.",
          ".11111.000.",
          "44111440000",
          "44404440000"),
         ("...........",                                    # and nobody
          "...........",
          "...........",
          "...........",
          "...........",
          "...........",
          "...........",
          "...........",
          "...........",
          "...00000...",
          "..0000000..",
          "....060...."),
         ("...55555...",                                    # he had turned round
          "..5555555..",
          "..5555555..",
          "..5545455..",
          "..5555555..",
          "..5554555..",
          "..5555555..",
          "..5455545..",
          "..5555555..",
          "...11111...",
          "..4444444..",
          ".444444444."),
         ("...55555...",                                    # what a pass picture should look like
          "..5555555..",
          "..5111115..",
          "..5111115..",
          "..1111111..",
          "..1111111..",
          "..1111111..",
          "..1111111..",
          "..1111111..",
          "...11111...",
          "..4411144..",
          ".444404444."))


TONES = ('black_concrete', 'gray_concrete', 'cyan_terracotta', 'light_gray_concrete', 'clay', 'white_concrete', 'snow_block')


def pose(n, stamp=None):
    """One picture of the strip: {(column, row from the foot): block}."""
    out = {}
    for v, row in enumerate(POSES[n]):
        for u, ch in enumerate(row):
            out[u, 11 - v] = TONES[(3, 3, 2)[u % 3] if ch == '.' else 0 if ch == ' ' else int(ch)]
    if stamp == 'no':
        for i in range(5):
            out[6 + i, i], out[10 - i, i] = 'red_concrete', 'red_concrete'
    elif stamp:
        for u, v in ((5, 2), (6, 1), (7, 0), (8, 1), (8, 2), (9, 3), (9, 4), (10, 5)):
            out[u, v] = 'lime_concrete'
    return out


def photo_booth(c):
    """A booth for pass pictures. One coin, four poses. The strip has come out of the slot and nobody took it."""
    k = Potter(c.build('negative_photo_booth', (68, 46, 78), 'everybody who worked here needed a picture for the pass. The booth took four of each and MFLUX kept one. The strip in the slot has been hanging there since the last one '
                       'sat down, the cable is not plugged in and the crew that looks after it lives behind the sign'), grain=(3.0, 2.6))
    X0, X1, Z0, Z1, F, TOP = 6, 58, 15, 41, 2, 29
    BLUE, DEEP, TRIM = {'light_blue_concrete': 9, 'light_blue_wool': 1}, {'cyan_concrete': 7, 'cyan_wool': 1}, STEEL

    def plan(x, z, r=5):
        u, v = max(X0 + r - x, x - X1 + r, 0), max(Z0 + r - z, z - Z1 + r, 0)
        return math.hypot(u, v) - r if u or v else max(X0 - x, x - X1, Z0 - z, z - Z1)

    # the body
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            d = plan(x, z)
            if d <= 0.9:
                k.set(x, 0, z, 'black_concrete')
            if d > 0.4:
                continue
            for y in range(1, TOP + 1):
                skin = d > -0.6
                if y <= F:
                    what = 'black_concrete' if skin else 'gray_concrete'
                elif y >= TOP - 1:
                    what = None if d > -0.6 and y == TOP else TRIM if d > -1.6 else 'gray_concrete'
                elif skin:
                    what = DEEP if y < 7 or y > 24 else TRIM if y in (7, 24) else BLUE
                elif d > -1.6:
                    what = 'white_concrete' if y > 7 else 'light_gray_concrete'
                else:
                    what = 'air'
                if what:
                    k.set(x, y, z, what)
    WALL = 33                                               # the partition between whoever sits and whatever looks
    k.fill(WALL, F + 1, Z0 + 1, WALL + 1, TOP - 2, Z1 - 1, 'white_concrete')

    # the cabin: the front is open, with a curtain that somebody pulled half way
    for x in range(9, 31):
        for y in range(F + 1, 26):
            off = max(0, 13 - x, x - 26)
            if y < 26 - off * 0.8:
                k.air(x, y, Z1 - 1, x, y, Z1)
    k.fill(8, 26, Z1 + 1, 31, 26, Z1 + 1, STEEL)
    for x in list(range(8, 12)) + list(range(19, 32)):
        foot = 4 if x < 12 else 8
        fold = (x * 2) % 5 < 2
        for y in range(foot, 26):
            k.set(x, y, Z1 + (2 if fold else 1), 'orange_wool' if fold else 'orange_concrete' if x % 2 else 'red_wool')
        k.set(x, foot, Z1 + (2 if fold else 1), 'yellow_wool')
        k.set(x, 26, Z1 + 2, STEEL)
    for x in range(8, 32):
        k.set(x, 1, Z1 + 2, 'black_concrete').set(x, 1, Z1 + 1, 'black_concrete').set(x, 2, Z1 + 1, 'polished_blackstone_brick_stairs[facing=north]')
        k.set(x, 1, Z1 + 3, 'polished_blackstone_brick_stairs[facing=north]')
        k.set(x, 2, Z1 + 2, 'air')
    for z in range(Z0 + 2, Z1 - 1):                         # the curtain one sits in front of
        fold = z % 4 < 2
        k.fill(X0 + 2, F + 1, z, X0 + (3 if fold else 2), 25, z, 'light_gray_wool' if fold else 'gray_wool')
    k.fill(X0 + 2, 26, Z0 + 2, X0 + 3, 26, Z1 - 2, STEEL)
    SX, SZ, SEAT = 17, 28, 13                               # the stool, on a screw as thick as a tree
    k.disc(SX, F + 1, SZ, 4.4, STEEL).disc(SX, F + 2, SZ, 2.4, STEEL)
    k.disc(SX, SEAT - 1, SZ, 5.0, 'gray_concrete').disc(SX, SEAT, SZ, 6.2, 'red_wool')
    k.ring(SX - 1, SEAT, SZ - 1, SX + 1, SEAT, SZ + 1, 'red_concrete')
    k.spiral(SX, SZ, F + 1, SEAT, 'smooth_quartz_slab', STEEL, 2, 0.25)
    under_spiral(k, SX, SZ, F + 1, STEEL, 2)
    # The pane, the lens behind it and four lamps. It is no good idea to stand close to them.
    PZ, PY = 28, 15
    k.fill(WALL - 1, PY - 6, PZ - 9, WALL - 1, PY + 6, PZ + 9, 'black_concrete')
    k.fill(WALL - 1, PY - 4, PZ - 4, WALL + 1, PY + 4, PZ + 4, 'air').fill(WALL, PY - 4, PZ - 4, WALL, PY + 4, PZ + 4, 'tinted_glass')
    for z0 in (PZ - 8, PZ + 6):
        for y0 in (PY - 5, PY + 1):
            k.fill(WALL, y0, z0, WALL, y0 + 4, z0 + 2, 'sea_lantern').fill(WALL - 1, y0, z0, WALL - 1, y0 + 4, z0 + 2, 'white_stained_glass')
    for u, v, what in [(u, v, 'white_concrete') for u, v in ((0, 3), (1, 2), (2, 1), (3, 1), (4, 1), (5, 1), (6, 2), (7, 3), (1, 5), (6, 5))] + [(i, 6 - i, 'red_concrete') for i in range(7)]:
        k.set(WALL - 1, 19 + v, PZ - 4 + u, what)
    k.fill(12, 9, Z0 + 2, 27, 21, Z0 + 2, STEEL).fill(13, 10, Z0 + 2, 26, 20, Z0 + 2, 'light_blue_stained_glass').fill(13, 10, Z0 + 1, 26, 20, Z0 + 1, 'white_concrete')     # a mirror
    k.fill(14, 8, Z0 + 2, 25, 8, Z0 + 3, WOOD).set(16, 9, Z0 + 3, EMBER).set(23, 9, Z0 + 3, 'flower_pot')
    for x, z in ((12, 20), (24, 22), (24, 34), (11, 36)):
        hung(k, x, 22, z, SAFE)
    k.note(28, F + 1, 20, 'Pass Photos', 'One coin. Four poses. Look at the glass. Do not smile. Do not stand close to the lamps.',
           'The booth keeps the coin. We opened the box once. There were more coins in it than there are people here.', facing='south')

    # the slot and the strip
    S0, SY = 38, 23
    k.fill(S0 - 2, SY - 3, Z1 + 1, S0 + 14, SY + 2, Z1 + 1, STEEL).fill(S0, SY - 1, Z1 - 2, S0 + 12, SY, Z1 + 1, 'black_concrete')
    rows, cells_ = [], []
    for n, stamp in ((0, 'no'), (1, 'no'), (2, 'no'), (3, 'ok')):
        pic = pose(n, stamp)
        rows.append(['white_concrete'] * 13)
        for v in range(11, -1, -1):
            rows.append(['white_concrete'] + [pic[u, v] for u in range(11)] + ['white_concrete'])
    rows.append(['white_concrete'] * 13)
    way_ = [(y, Z1 + 2) for y in range(SY - 1, 3, -1)] + [(3, Z1 + 3), (2, Z1 + 3), (1, Z1 + 4), (1, Z1 + 5)]
    way_ += [(0, z) for z in range(Z1 + 6, Z1 + 6 + len(rows) - len(way_) - 4)]
    last = way_[-1][1]
    way_ += [(1, last + 1), (2, last + 2), (3, last + 2), (4, last + 1)]
    before = None
    for (y, z), row in zip(way_, rows):
        for u, block in enumerate(row):
            k.set(S0 + u, y, z, block)
            if before and before[1] != z and before[0] != y:
                k.soft(S0 + u, before[0], z, 'white_concrete')
        before = (y, z)

    # the front of the machine: the coin slot, a returned coin and the examples
    k.fill(53, 9, Z1 + 1, 56, 21, Z1 + 1, STEEL).fill(54, 13, Z1 + 1, 54, 17, Z1 + 1, 'black_concrete').fill(55, 19, Z1 + 1, 55, 19, Z1 + 1, 'red_concrete')
    k.fill(53, 10, Z1 + 1, 55, 11, Z1 + 1, 'black_concrete')
    for u in range(-4, 5):
        for v in range(-4, 5):
            if math.hypot(u, v) <= 4.3:
                k.set(58 + u, 5 + v, Z1 + 5, 'yellow_concrete' if math.hypot(u, v) > 3.3 else 'black_concrete' if (u, v) in ((0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-1, 1), (-1, -2), (1, -2)) else 'yellow_terracotta')

    # the machine: tanks in a ring and a wheel that walks the strips from one to the next
    MX, MZ = 44, 28
    k.fill(MX, F + 1, MZ, MX, TOP - 2, MZ, STEEL).disc(MX, 20, MZ, 2.0, STEEL).disc(MX, 19, MZ, 1.2, STEEL)
    baths = ('yellow_stained_glass', 'orange_stained_glass', 'white_stained_glass', 'light_blue_stained_glass', 'yellow_stained_glass', 'orange_stained_glass', 'magenta_stained_glass', 'light_blue_stained_glass')
    for i, tint in enumerate(baths):
        a = TAU * i / 8
        x, z = round(MX + 6.6 * math.cos(a)), round(MZ + 6.6 * math.sin(a))
        k.line((MX, 20, MZ), (x, 20, z), STEEL)
        for j in range(8):
            k.set(x, 19 - j, z, 'white_concrete' if j % 4 == 0 else TONES[(i + j) % 3])
        if i == 6:                                          # one tank has been taken out for good. Its strip still hangs there
            continue
        for u in (-1, 0, 1):
            for w in (-1, 0, 1):
                for y in range(F + 1, 10):
                    rim = abs(u) + abs(w) == 2
                    k.set(x + u, y, z + w, STEEL if rim or y in (F + 1, 9) and (u or w) else tint if u or w else 'air' if y > 8 else tint)
    # The camera on its bracket, looking out through the pane
    k.fill(WALL + 2, PY - 3, PZ - 3, WALL + 6, PY + 3, PZ + 3, WOOD).fill(WALL + 2, PY - 2, PZ - 2, WALL + 2, PY + 2, PZ + 2, STEEL).fill(WALL + 1, PY - 1, PZ - 1, WALL + 2, PY + 1, PZ + 1, 'black_concrete').set(WALL + 1, PY, PZ, 'light_blue_stained_glass')
    k.fill(WALL + 2, PY - 5, PZ - 1, WALL + 4, PY - 4, PZ + 1, STEEL).fill(WALL + 4, F + 1, PZ, WALL + 4, PY - 5, PZ, STEEL)
    # The door in its side, open, with the wiring on the inside of it
    k.air(X1 - 1, F + 1, 25, X1, 12, 31)
    lettering(k, X1 + 1, 15, 37, 'east', 'STAFF', 'white_concrete')
    k.fill(X1 + 1, 21, 19, X1 + 1, 21, 37, 'white_concrete')
    for u in range(8):
        for y in range(1, 14):
            rim = u in (0, 7) or y in (1, 13)
            k.set(X1 + 1 + u, y, 24, TRIM if rim else BLUE).set(X1 + 1 + u, y, 25, TRIM if rim else 'light_gray_concrete')
    for a, b, block in (((X1 + 3, 3, 26), (X1 + 3, 10, 26), 'red_wool'), ((X1 + 5, 4, 26), (X1 + 5, 12, 26), 'yellow_wool')):
        k.line(a, b, block)
    for z in range(25, 32):
        k.set(X1 + 1, 1, z, 'black_concrete').set(X1 + 1, 2, z, 'polished_blackstone_brick_stairs[facing=west]').set(X1 + 2, 1, z, 'polished_blackstone_brick_stairs[facing=west]')
    k.set(X1 + 1, 2, 25, TRIM)
    k.spiral(53, 19, F + 1, TOP, 'smooth_quartz_slab', STEEL, 2, 0.5)
    under_spiral(k, 53, 19, F + 1, STEEL, 2)
    k.air(52, TOP + 1, 21, 54, TOP + 3, 22)
    k.fill(36, F + 1, Z0 + 2, 41, F + 1, Z0 + 2, WOOD).set(36, F + 2, Z0 + 2, EMBER).set(38, F + 2, Z0 + 2, 'cake[bites=5]').set(38, F + 1, Z0 + 3, 'warped_stairs[facing=south]').set(41, F + 2, Z0 + 2, 'lantern')
    k.set(41, F + 2, Z0 + 2, 'white_carpet').loot(X1 - 2, F + 1, 36, 'west').set(X1 - 2, F + 1, 37, 'barrel[facing=up]').set(X1 - 2, F + 1, 34, 'barrel[facing=up]').set(X1 - 2, F + 2, 34, 'barrel[facing=up]')
    k.note(37, F + 1, 21, 'Rejected', 'Pose one. Smiled.\nPose two. Blinked.\nPose three. Two persons in the picture. One person in the booth.',
           'Pose four. Nobody in the picture. One person in the booth. Pass issued.', facing='south')
    for x, z in ((38, 21), (50, 34), (38, 36), (50, 23)):
        hung(k, x, 23, z, SAFE)

    # the roof and the sign. It is hollow
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            d = plan(x, z)
            if -1.6 < d <= -0.6 and k.get(x, TOP + 1, z) in (None, 'air'):
                k.set(x, TOP + 1, z, 'iron_bars')
    A0, A1, B0, B1, G = 11, 53, 25, 31, TOP
    for x in range(A0, A1 + 1):
        for y in range(G + 1, G + 16):
            off = max(0, 3 - (x - A0), 3 - (A1 - x))
            up = max(0, y - (G + 12))
            if math.hypot(off, up) > 3.4:
                continue
            for z in range(B0, B1 + 1):
                end = x in (A0, A1) or y == G + 15 or math.hypot(off, up) > 2.4 and off and up
                face = z in (B0, B1)
                k.set(x, y, z, 'black_concrete' if end or face else 'air')
                if end and z in (B0, B1):
                    k.set(x, y, z, STEEL)
    bigger(k, A0 + 3, G + 4, B1, 'south', 'PHOTO', 'white_stained_glass')
    bigger(k, A1 - 3, G + 4, B0, 'north', 'PHOTO', 'white_stained_glass')
    for x in range(A0 + 1, A1, 3):                          # bulbs. Two of them still work
        for y in (G + 2, G + 15):
            if abs(x - (A0 + A1) / 2) < 19 or y == G + 2:
                for z in (B0 - 1, B1 + 1):
                    k.set(x, y, z, 'waxed_weathered_copper_bulb[lit=%s]' % ('true' if x in (A0 + 7, A0 + 28) else 'false'))
    k.air(45, G + 1, B0, 47, G + 3, B0)
    for i, (x, colour) in enumerate(((14, 'orange'), (19, 'light_blue'), (24, 'orange'), (29, 'light_gray'))):
        k.bed(x, G + 1, B1 - 1, 'east', colour).set(x + 2, G + 1, B1 - 1, 'barrel[facing=up]')
        if i % 2 == 0:
            k.set(x + 2, G + 2, B1 - 1, EMBER)
    k.table(36, G + 1, B1 - 2, 3, 2, 'warped', ('red_candle[candles=2,lit=true]', 'cake[bites=1]', 'flower_pot'), None).set(35, G + 1, B1 - 2, 'warped_stairs[facing=west]').set(39, G + 1, B1 - 1, 'warped_stairs[facing=east]')
    k.loot(A0 + 1, G + 1, B0 + 2, 'east').set(A0 + 1, G + 1, B0 + 4, 'barrel[facing=up]')
    k.note(41, G + 1, B1 - 1, 'Night Shift', 'We live behind the sign because the booth works at night. It wants no coin for that and it is not plugged in. We checked the plug.',
           'The curtain closes. Four flashes. In the morning there is a strip in the slot. We have stopped picking it up.', facing='north')
    for x in (17, 32, 44):
        hung(k, x, G + 10, 28, SAFE)

    # behind it: the vent, the cable and the plug
    for y in range(8, 24):
        for x in range(13, 28):
            k.set(x, y, Z0 - 1, 'gray_concrete' if y % 3 == 0 or x in (13, 27) or y in (8, 23) else 'black_concrete') if y % 3 != 1 or x in (13, 27) or y in (8, 23) else None
    lettering(k, 52, 14, Z0 - 1, 'north', 'MFLUX', 'white_concrete')
    k.fill(33, 11, Z0 - 1, 53, 11, Z0 - 1, 'white_concrete').fill(33, 21, Z0 - 1, 53, 21, Z0 - 1, 'white_concrete')
    cable_ = smooth([(44, 1, Z0 - 1), (44, 1, 11), (38, 1, 7), (30, 1, 9), (24, 1, 4), (15, 1, 6), (12, 1, 6)], 14)
    for x, _, z in cable_:
        k.fill(round(x), 0, round(z), round(x) + 1, 1, round(z) + 1, 'black_wool')
    k.fill(43, 1, Z0 - 2, 46, 4, Z0 - 1, 'black_concrete')
    k.fill(6, 1, 4, 11, 6, 9, 'black_concrete').fill(5, 2, 5, 5, 5, 8, 'gray_concrete').fill(7, 0, 5, 10, 0, 8, 'black_concrete')
    for a, b in ((6, 4), (6, 9), (11, 4), (11, 9)):
        for y in (1, 6):
            k.set(a, y, b, 'air')
    for z in (5, 8):
        k.fill(1, 3, z, 4, 4, z, STEEL)
        k.set(1, 3, z, 'air')

    # the queue
    for i, (x, z) in enumerate(((12, 50), (12, 56), (12, 62), (18, 62), (18, 56), (18, 50))):
        k.fill(x, 1, z, x, 2, z, 'polished_blackstone_wall').set(x, 3, z, STEEL).set(x, 0, z, STEEL)
    for x in (12, 18):
        for z in list(range(51, 56)) + list(range(57, 62)):
            k.set(x, 2, z, 'iron_chain[axis=z]')
    k.stand(15, 1, 58, 180, 'lightproof')
    k.fill(23, 1, 52, 29, 1, 53, WOOD).set(24, 2, 52, EMBER).fill(26, 2, 52, 27, 2, 53, 'white_carpet').set(26, 1, 54, 'warped_stairs[facing=north]').loot(30, 1, 53, 'south', kind='barrel')
    k.note(22, 1, 53, 'Counter', 'Wait behind the line. Have one coin ready. If you are already in the picture, tell the clerk.', 'The clerk has been told eleven times today. There are four of us.', facing='south')
    framed = lambda n, stamp=None: {**{(u, v): 'white_concrete' for u in range(13) for v in range(14)}, **{(u + 1, v + 1): b for (u, v), b in pose(n, stamp).items()}}
    lay(k, 22, 0, 72, framed(4), 'south')                   # one that nobody would have
    put(k, X0 - 1, 8, 21, 'west', framed(5, 'ok'))          # and on the side wall what it ought to look like
    for z in (18, 38):
        k.fill(X0 - 1, 3, z, X0 - 1, 26, z, STEEL)
    for z in (18, 38):
        k.fill(X1 + 1, 3, z, X1 + 1, 26, z, STEEL)
    bleach(k, oval(34, 40, 37, 42, 3.0), 9)
    finish(k)


# 6. The Slide Evening

PAINTS = {'R': {'red_concrete': 6, 'red_wool': 1}, 'B': 'bricks', 'W': 'white_concrete', 'y': 'yellow_concrete', 'D': 'brown_concrete', 'T': 'brown_concrete', 'F': {'moss_block': 3, 'green_wool': 2},
          'f': 'lime_wool', 'h': 'brown_wool', 's': 'pink_terracotta', 'b': 'blue_concrete', 'k': 'gray_concrete', 'c': 'white_wool'}
HOUSE = ("...........BB..", "...........BB..", ".......R...BB..", "......RRR..BB..", ".....RRRRR.BB..", "....RRRRRRRBB..", "...RRRRyRRRRR..", "..RRRRRRRRRRR..", ".RRRRRRRRRRRRR.",
         "..WWWWWWWWWWW..", "..WyyWWDDWyyW..", "..WyyWWDDWyyW..", "..WWWWWDDWWWW..", "..WWWWWDDWWWW..")
TREE = ("...fffff...", "..fFFfFff..", ".fFFFFFFFf.", "fFFFFFFfFFf", "FFFfFFFFFFF", "FFFFFFFFFFF", ".FFFFFFFFF.", "..FFFFFFF..", "....TTT....", "....TT.....", "....TT.....", "....TT.....", "...TTTT....")
SOMEBODY = (".....s", "..hh.b", "..ss.b", ".bbbbb", ".bbbb.", ".sbb..", "..kk..", "..kk..")


def postcard():
    """The one picture in this world that is not a negative, 35 wide and 25 high: a house on a hill with somebody in front of it who waves."""
    out = {}
    for i in range(35):
        for j in range(25):
            what = 'light_blue_concrete'
            if math.hypot(i - 29.5, j - 20.5) < 2.7:
                what = 'yellow_concrete'
            if j <= 10.5 + 2.2 * math.sin(i * 0.21 + 0.9):
                what = {'green_concrete': 4, 'green_wool': 1}
            if j <= 7.2 + 1.6 * math.sin(i * 0.16 + 2.6):
                what = {'moss_block': 5, 'green_wool': 1}
            if j <= 4.4 + 0.9 * math.sin(i * 0.3 + 0.4):
                what = {'lime_concrete': 5, 'lime_wool': 2}
            if j < 6 and abs(i - 12 - 2.4 * math.sin((6 - j) * 0.55)) < 0.6 + (6 - j) * 0.28:
                what = {'smooth_sandstone': 4, 'birch_planks': 1}
            if j < 5 and (i * 7 + j * 11) % 17 == 0:
                what = ('red_concrete', 'pink_concrete', 'yellow_concrete')[(i + j) % 3]
            out[i, j] = what
    for i, j, n in ((3, 21, 6), (4, 22, 4), (15, 22, 7), (17, 23, 4), (16, 21, 3)):
        for q in range(n):
            out[i + q, j] = 'white_wool'
    for art, x, y in ((HOUSE, 5, 6), (TREE, 23, 5), (SOMEBODY, 18, 3)):
        for v, row in enumerate(art):
            for u, ch in enumerate(row):
                if ch != '.':
                    out[x + u, y + len(art) - 1 - v] = PAINTS[ch]
    return out


def slide_evening(c):
    """A slide projector on a folding table, chairs in rows and a screen. The lamp is off and the picture has stayed."""
    k = Potter(c.build('negative_slide_evening', (110, 46, 64), 'they came here to look at green. The lamp burned two of them, so somebody switched it off and the picture stayed on the screen. It is the only thing in this '
                       'world in its right colours. The crew lives in the projector and there is one slide too few in the tray'), grain=(3.0, 2.6))
    CZ, T = 30, 13                                          # the middle of everything and the top of the table

    # the table, folded out
    for x in range(3, 41):
        for z in range(15, 46):
            u, v = max(3 + 3 - x, x - 40 + 3, 0), max(15 + 3 - z, z - 45 + 3, 0)
            if math.hypot(u, v) <= 3.4:
                edge = math.hypot(u, v) > 2.4 or x in (3, 40) or z in (15, 45)
                k.set(x, T, z, STEEL if edge else 'black_concrete').set(x, T - 1, z, STEEL)
    for z in (18, 42):
        k.line((6, T - 1, z), (37, 0, z), STEEL, 1.6).line((37, T - 1, z), (6, 0, z), STEEL, 1.6)
        k.ball(21.5, 6, z, 1.6, 'black_concrete')
        for x in (6, 37):
            k.disc(x, 0, z, 1.8, 'black_concrete')
    for x, y in ((6, 1), (37, 1), (21, 6)):
        k.fill(x, y, 18, x, y, 42, STEEL)

    # the projector
    BODY = {'gray_concrete': 9, 'gray_wool': 1}
    X0, X1, Z0, Z1, F, G, TOP = 8, 34, 18, 42, 15, 21, 28
    for x, z in ((11, 21), (31, 21), (11, 39), (31, 39)):
        k.disc(x, T + 1, z, 1.8, 'black_concrete')
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            u, v = max(X0 + 3 - x, x - X1 + 3, 0), max(Z0 + 3 - z, z - Z1 + 3, 0)
            d = math.hypot(u, v) - 3 if u or v else max(X0 - x, x - X1, Z0 - z, z - Z1)
            if d > 0.4:
                continue
            for y in range(F, TOP + 1):
                skin = d > -0.6
                if y == F or y == TOP:
                    what = 'black_concrete'
                elif skin:
                    what = STEEL if y in (F + 1, TOP - 2) else 'black_concrete' if y == TOP - 1 else BODY
                elif y == G:
                    what = WOOD
                else:
                    what = 'air'
                k.set(x, y, z, what)
    for z in (Z0, Z1):                                      # the slits the warm air came out of
        for y in (17, 19, 23, 25):
            for x in range(11, 20):
                k.set(x, y, z, 'iron_bars')
    k.air(23, F + 1, Z0, 25, F + 4, Z0)                     # the way in is where the lamp was changed
    for i in range(5):
        k.fill(26 + i, F + 1, Z0 - 1, 26 + i, F + 5, Z0 - 1, STEEL if i in (0, 4) else BODY)
    for x in range(23, 26):
        k.set(x, T + 1, Z0 - 1, 'black_concrete').set(x, T + 2, Z0 - 1, 'polished_blackstone_brick_stairs[facing=south]').set(x, T + 1, Z0 - 2, 'polished_blackstone_brick_stairs[facing=south]')
    k.fill(24, 18, Z1 + 1, 31, 23, Z1 + 1, 'white_concrete')       # the switch, which stands at nought
    for u, v in ((0, 0), (0, 1), (0, 2), (0, 3), (2, 0), (2, 1), (2, 2), (2, 3), (1, 0), (1, 3)):
        k.set(25 + u, 19 + v, Z1 + 1, 'black_concrete')
    k.fill(30, 19, Z1 + 1, 30, 22, Z1 + 1, 'light_gray_concrete').fill(25, 19, Z1 + 2, 27, 20, Z1 + 2, 'red_concrete')
    for y in range(F + 1, G):                               # the fan
        for z in range(CZ - 2, CZ + 3):
            if math.hypot(y - 18, z - CZ) < 2.6:
                k.set(X0, y, z, STEEL if y == 18 and z == CZ else 'iron_bars' if (y == 18 or z == CZ) else 'air')

    # The tray, with sixteen slides standing in it. The place at the front is empty
    TX = 21
    k.disc(TX, TOP + 1, CZ, 11.6, 'black_concrete')
    for x in range(TX - 12, TX + 13):
        for z in range(CZ - 12, CZ + 13):
            r = math.hypot(x - TX, z - CZ)
            a = math.degrees(math.atan2(z - CZ, x - TX)) % 360
            if 10.6 < r <= 11.7:
                for y in range(TOP + 2, TOP + 5):
                    k.set(x, y, z, 'white_concrete' if y == TOP + 3 and a % 22.5 < 5 else BODY if y < TOP + 4 else STEEL)
            n = round(a / 22.5) % 16
            off = abs((a - n * 22.5 + 180) % 360 - 180) * math.pi / 180 * r
            if 4.2 < r <= 8.5 and off < 0.62 and n:
                for y in range(TOP + 2, TOP + 9):
                    rim = r < 5.2 or r > 7.6 or y in (TOP + 2, TOP + 8)
                    k.set(x, y, z, 'white_concrete' if rim else ('gray_stained_glass', 'black_stained_glass', 'light_gray_stained_glass')[(n + y // 2) % 3])
            if 2.4 < r <= 3.6:
                for y in range(TOP + 1, TOP + 9):
                    k.set(x, y, z, 'black_concrete')
    k.disc(TX, TOP + 9, CZ, 5.0, STEEL).disc(TX, TOP + 9, CZ, 3.4, 'black_concrete')
    for q in range(0, 360, 5):
        k.set(TX + 4.9 * math.cos(math.radians(q)), TOP + 10, CZ + 4.9 * math.sin(math.radians(q)), 'iron_bars')
    k.spiral(TX, CZ, F + 1, TOP + 9, 'warped_slab', STEEL, 2, 0.5)
    k.air(TX + 3, TOP + 2, CZ - 1, TX + 4, TOP + 4, CZ + 1)     # out into the tray, where the slide is missing
    under_spiral(k, TX, CZ, F + 1, 'black_concrete', 2)
    k.set(TX, TOP + 10, CZ, STEEL).note(TX - 3, TOP + 10, CZ - 2, 'Slide 80', 'There are eighty places in the tray and seventy nine slides.', 'The one with the house was never in it. We looked under the table as well.', facing='south')

    # The lens. One walks through the gate where the slide should be, down the tube and up to the glass
    for x in range(X1, 49):
        r = 5.6 if x < 38 else 4.9 if x < 45 else 5.4
        for y in range(18, 31):
            for z in range(CZ - 6, CZ + 7):
                d = math.hypot(y - 24, z - CZ)
                if d > r + 0.1 or x == 48 and d < 4.2:
                    continue
                if d > r - 1.3 or y <= G:
                    k.set(x, y, z, STEEL if x in (38, 45, 48) else ('black_concrete' if x % 2 else 'gray_concrete') if 39 <= x <= 42 else 'black_concrete')
                else:
                    k.set(x, y, z, 'light_blue_stained_glass' if x == 47 else 'air')
    k.fill(X1 - 1, G + 1, CZ - 4, X1 - 1, G + 6, CZ + 4, 'white_concrete').air(X1 - 1, G + 1, CZ - 1, X1, G + 4, CZ + 1)
    k.fill(X1, G + 1, CZ - 4, X1, G + 6, CZ - 2, 'black_concrete').fill(X1, G + 1, CZ + 2, X1, G + 6, CZ + 4, 'black_concrete').fill(X1, G + 5, CZ - 1, X1, G + 6, CZ + 1, 'black_concrete')
    k.loot(45, G + 1, CZ - 2, 'south').set(45, G + 1, CZ + 2, EMBER).set(43, G + 1, CZ + 2, 'warped_stairs[facing=west]')
    # The lamp and the mirror behind it
    k.ball(14, 25, CZ, 2.7, 'white_stained_glass', hollow=True).fill(13, G + 1, CZ - 1, 15, G + 1, CZ + 1, STEEL).set(14, 24, CZ, 'iron_bars').set(14, 25, CZ, 'iron_bars').set(14, 23, CZ, 'iron_bars')
    for z in range(CZ - 4, CZ + 5):
        x = 10 if abs(z - CZ) < 3 else 11 if abs(z - CZ) < 4 else 12
        k.fill(x, G + 1, z, x, G + 6, z, STEEL)
    k.note(17, G + 1, CZ - 5, 'Switched Off', 'The lamp burned two of us and somebody switched it off. The picture stayed where it was.', 'That was the second winter. I still go up and check the switch.', facing='south')
    k.shelves(12, G + 1, Z1 - 1, 'north', 6, 4).table(24, G + 1, Z1 - 4, 4, 2, 'warped', ('white_carpet', 'red_candle[candles=2,lit=true]', 'white_carpet'), None).set(25, G + 1, Z1 - 5, 'warped_stairs[facing=north]')
    k.set(28, G + 1, Z0 + 2, 'barrel[facing=up]').set(28, G + 2, Z0 + 2, 'barrel[facing=up]').set(29, G + 1, Z0 + 2, 'barrel[facing=up]')
    # Downstairs they live
    for z, colour in ((21, 'cyan'), (24, 'black'), (36, 'magenta'), (39, 'light_gray')):
        k.bed(11, F + 1, z, 'west', colour)
    k.set(10, F + 1, 22, 'barrel[facing=up]').set(10, F + 2, 22, EMBER).set(10, F + 1, 37, 'barrel[facing=up]').set(10, F + 2, 37, EMBER)
    k.set(31, F + 1, Z0 + 3, 'smoker[facing=west]').set(31, F + 1, Z0 + 4, 'cauldron').set(31, F + 1, Z0 + 5, 'barrel[facing=up]')
    k.table(27, F + 1, 35, 3, 3, 'warped', ('cake[bites=2]', 'red_candle[candles=2,lit=true]', 'flower_pot'), None).set(26, F + 1, 36, 'warped_stairs[facing=west]').set(30, F + 1, 36, 'warped_stairs[facing=east]').set(28, F + 1, 38, 'warped_stairs[facing=south]')
    k.loot(32, F + 1, 32, 'west', kind='barrel')
    for x, y, z in ((14, 20, 23), (28, 20, 25), (15, 20, 37), (28, 20, 36), (26, 27, 24), (26, 27, 36), (15, 27, 23), (40, 28, CZ)):
        hung(k, x, y, z, SAFE)
    # A stair that the crew put up beside it
    k.flight(38, 1, 13, 'west', T, 2, 'warped_stairs', rail='warped_fence')
    k.fill(22, T, 12, 25, T, 14, WOOD)
    for x in (22, 25, 31):
        k.fill(x, 1, 12, x, T - 1 if x < 26 else 6, 12, 'stripped_warped_stem')
    k.set(22, T + 1, 12, 'warped_fence').set(22, T + 1, 13, 'warped_fence').set(22, T + 1, 14, 'warped_fence').set(23, T + 1, 12, 'warped_fence').set(24, T + 1, 12, 'warped_fence').set(25, T + 1, 12, 'warped_fence')

    # the screen on its tripod
    SX, LOW = 95, 11
    for (i, j), block in postcard().items():
        k.set(SX, LOW + j, CZ - 17 + i, block)
    k.fill(SX, LOW - 1, CZ - 19, SX, LOW + 26, CZ - 18, 'black_concrete').fill(SX, LOW - 1, CZ + 18, SX, LOW + 26, CZ + 19, 'black_concrete').fill(SX, LOW + 25, CZ - 19, SX, LOW + 26, CZ + 19, 'black_concrete').fill(SX, LOW - 1, CZ - 19, SX, LOW - 1, CZ + 19, 'black_concrete')
    k.fill(SX + 1, LOW - 1, CZ - 19, SX + 1, LOW + 26, CZ + 19, 'light_gray_wool')
    for z in range(CZ - 20, CZ + 21):                       # the case it rolls up into, and the bar
        end = abs(z - CZ) == 20
        for u in range(-1, 3):
            for v in range(-2, 2):
                if (u in (-1, 2)) + (v in (-2, 1)) < 2:
                    k.set(SX + u, LOW - 3 + v, z, 'black_concrete' if end else STEEL)
        k.set(SX, LOW + 27, z, STEEL).set(SX + 1, LOW + 27, z, STEEL)
    k.fill(SX + 2, 0, CZ, SX + 3, LOW + 30, CZ + 1, 'black_concrete').fill(SX, LOW + 28, CZ, SX + 3, LOW + 28, CZ + 1, STEEL).fill(SX + 1, LOW + 31, CZ - 1, SX + 4, LOW + 31, CZ + 2, STEEL)
    for b in ((SX + 11, 0, CZ - 11), (SX + 11, 0, CZ + 12), (SX - 6, 0, CZ)):
        k.line((SX + 3 if b[0] > SX else SX + 2, 13 if b[0] > SX else 6, CZ), b, 'black_concrete', 1.7).disc(b[0], 0, b[2], 1.6, STEEL)
    lettering(k, SX + 2, 24, CZ + 13, 'east', 'MF', 'black_concrete')
    lettering(k, SX + 2, 24, CZ - 3, 'east', 'LUX', 'black_concrete')

    # the chairs, on boards, each row a step under the one behind it
    for r in range(6):
        x0, h = 56 + 3 * r, 5 - r
        for x in range(x0, x0 + 3):
            for z in range(12, 49):
                k.set(x, h, z, WOOD if h else {'warped_planks': 3, 'cc:grain_stone': 2})
                for y in range(1 if h else 0, h):
                    shut = z in (12, 48) or x == 56 or x == x0 + 2 and y == h - 1
                    k.set(x, y, z, WOOD if shut else 'air')
                if h:
                    k.set(x, 0, z, 'cc:grain_stone')
        for z in range(13, 48):
            if abs(z - CZ) <= 1:
                if r:
                    k.set(x0, h + 1, z, 'warped_stairs[facing=west]')
            elif (z + r) % 2 and (z * 5 + r * 3) % 11:
                k.set(x0 + (1 if r else 0), h + 1, z, 'warped_stairs[facing=west]')
        for z in (12, 48):
            k.fill(x0, h + 1, z, x0 + 2, h + 1, z, 'warped_fence')
    k.fill(56, 6, 12, 56, 6, 48, 'warped_fence').air(56, 1, CZ - 1, 56, 3, CZ + 1)
    for z in (12, 18, 23, 28, 32, 37, 42, 48):              # what holds the boards up
        k.fill(55, 0, z, 55, 5, z, 'stripped_warped_stem').line((55, 0, z), (53, 0, z), 'stripped_warped_stem').line((53, 1, z), (55, 4, z), 'stripped_warped_stem')
    k.set(59, 1, 24, 'barrel[facing=up]').set(59, 2, 24, EMBER).loot(58, 1, 20, 'east', kind='barrel').set(58, 1, 38, 'cauldron').table(58, 1, 40, 2, 3, 'warped', ('cake[bites=3]', 'flower_pot', 'white_carpet'), None).set(58, 1, 22, 'barrel[facing=up]')
    k.set(61, 1, 36, 'jukebox')
    k.note(74, 1, 26, 'Slide Evening', 'We come here to look at green. Bring your own chair. Do not stand in front of the picture.', 'Nobody knows whose house it is. We all say it is ours.', facing='east')
    # In the front row sits a tree.
    k.set(77, 1, CZ, 'warped_stairs[facing=west]').set(78, 1, CZ, 'barrel[facing=up]').set(78, 2, CZ, 'potted_oak_sapling')
    k.note(77, 1, CZ + 2, 'Front Row', 'The sapling sits in front so that it can see how it is done.', 'It has one new leaf since spring. The leaf came out black. We clapped.', facing='east')
    k.stand(80, 1, CZ + 5, 270, 'lightproof')

    # what lies about: the box of slides, one that fell out and the remote control
    for x in range(12, 34):
        for z in range(50, 61):
            for y in range(0, 7):
                rim = x in (12, 33) or z in (50, 60)
                if y == 0 or rim:
                    k.set(x, y, z, 'white_concrete' if y in (0, 6) else {'light_gray_concrete': 6, 'white_concrete': 1})
    for i, x in enumerate(range(14, 32, 2)):
        if i in (3, 6):
            continue
        lean = i % 3 == 1
        for z in range(51, 60):
            for y in range(1, 10):
                rim = z in (51, 59) or y in (1, 9)
                k.set(x + (1 if lean and y > 5 else 0), y, z, 'white_concrete' if rim else ('gray_stained_glass', 'black_stained_glass')[(i + z // 3) % 2])
    look = photo(11, 11, HILL)
    lay(k, 44, 0, 17, {**{(u, v): 'white_concrete' for u in range(15) for v in range(15)}, **{(u + 2, v + 2): b for (u, v), b in look.items()}}, 'south')
    rope = smooth([(30, 16, 43), (31, 15, 46), (32, 7, 47), (34, 1, 48), (42, 1, 51), (48, 1, 48), (52, 1, 52)], 16)
    for x, y, z in rope:
        k.set(round(x), max(0, round(y)), round(z), 'black_wool')
    k.fill(51, 0, 52, 55, 2, 61, 'black_concrete').fill(52, 3, 54, 54, 3, 55, 'white_concrete').fill(52, 3, 58, 54, 3, 59, 'light_gray_concrete')
    for z in (52, 61):
        for x in (51, 55):
            k.set(x, 2, z, 'air')
    bleach(k, oval(55, 31, 57, 34, 3.0), 9)
    finish(k)


def draw(c):
    """All the places of the copy."""
    studio(c)
    darkroom(c)
    drying_line(c)
    light_table(c)
    photo_booth(c)
    slide_evening(c)
