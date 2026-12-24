"""What The First Flight (F12) shows that is no block and no item of anybody's: a propeller, the big dune and the machine as they look from far
off, the streaks and turns of sand the keeper is made of and the shafts of the rib bow.

    python tools/flight_props.py               writes models/item/flight, items/flight and textures/item/flight
    python tools/flight_props.py --look DIR    also draws the pictures large

A part is only ever shown by a display. Its middle, 8 8 8, is where the display stands, sixteen units are a block at scale 1 and its front is
+Z, since the client turns an item in a display half round and the transform turns it back. All pictures lie in item/flight, for a model may not
take one from there and another from the blocks.
"""

import json
import math
import os
import random
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), 'src', 'main', 'resources', 'assets', 'civilcraft')
PLACED = {'fixed': {'rotation': [0, 180, 0]}}
HAZE = (0xC8, 0xD0, 0xD4)


def rgb(v):
    return v >> 16 & 255, v >> 8 & 255, v & 255


def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def save(kind, name, data):
    path = os.path.join(ASSETS, *kind.split('/'), name + '.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, separators=(',', ':'))
        f.write('\n')


def picture(name, image):
    path = os.path.join(ASSETS, 'textures', 'item', 'flight', name + '.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.save(path, optimize=True)
    return 'civilcraft:item/flight/' + name


def model(name, textures, elements, tinted=False):
    save('models/item/flight', name, {'textures': {**textures, 'particle': next(iter(textures.values()))}, 'elements': elements, 'display': PLACED})
    shown = {'type': 'minecraft:model', 'model': 'civilcraft:item/flight/' + name}
    if tinted:
        shown['tints'] = [{'type': 'minecraft:custom_model_data', 'index': 0, 'default': -1}]
    save('items/flight', name, {'model': shown})


def step(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# the propeller

# As in MachineWorks: how long a blade is, and sixteen units of the model are 21 blocks.
BLADE, BLOCKS = 29.0, 21.0
WOODS = tuple(map(rgb, (0x5E4022, 0x7C5830, 0x9A7242, 0xB68C56, 0xD0A870)))
CLOTH = tuple(map(rgb, (0xA89C82, 0xC8BDA4, 0xE2D8C2, 0xF2EBD9)))
BRASS = tuple(map(rgb, (0x7A5A1C, 0xB08430, 0xDCAE50, 0xF6DC94)))


def boards():
    """Boards glued one over the other, seen from the face: long lines of the grain, and towards the end linen under brass."""
    r = random.Random(3)
    im = Image.new('RGBA', (32, 64))
    for y in range(64):
        for x in range(32):
            far = 1 - y / 63
            if far > 0.62:
                c = CLOTH[min(3, max(0, int(2 + 1.2 * math.sin(x / 32 * math.pi * 6) + r.random() - 0.4)))]
                if x > 26 or far > 0.965:
                    c = BRASS[(x + y) % 3 + (1 if x == 28 else 0)]
            else:
                line = math.sin((x + 1.6 * math.sin(y / 11)) * 1.25)
                c = WOODS[min(4, max(0, int(2.2 + 1.3 * line + (r.random() - 0.5) * 0.9)))]
            if 0.6 < far < 0.64:
                c = rgb(0xB4402C)
            im.putpixel((x, y), c + (255,))
    return im


def metal():
    im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            v = 0.5 + 0.4 * math.cos((x - 5) / 16 * math.tau) - 0.1 * (y % 4 == 3)
            im.putpixel((x, y), mix(rgb(0x3A3E46), rgb(0xB8C2CC), v) + (255,))
    return im


def airscrew():
    look = {'0': picture('airscrew', boards()), '1': picture('airscrew_hub', metal())}
    unit = 16 / BLOCKS
    parts = []
    rows = 13
    for end in (1, -1):
        for i in range(rows):
            r0, r1 = 2.4 + (BLADE - 2.4) * i / rows, 2.4 + (BLADE - 2.4) * (i + 1) / rows
            k = (r0 + r1) / 2 / BLADE
            wide = 1.5 + 2.5 * math.sin(math.pi * min(1, k ** 1.35)) + (-2.2 * (k - 0.93) / 0.07 if k > 0.93 else 0)
            pitch = 62 - 44 * k ** 0.7
            y0, y1 = sorted((8 + end * r0 * unit, 8 + end * r1 * unit))
            v0, v1 = 16 * (1 - r1 / BLADE), 16 * (1 - r0 / BLADE)
            thick = 0.62 - 0.36 * k
            face = {'uv': [0, v0, 16, v1] if end > 0 else [16, v1, 0, v0], 'texture': '#0'}
            edge = {'uv': [12, v0, 16, v1], 'texture': '#0'}
            half = wide * unit
            parts.append({'from': [round(8 - half, 3), round(y0 - 0.02, 3), round(8 - thick, 3)], 'to': [round(8 + half, 3), round(y1 + 0.02, 3), round(8 + thick, 3)],
                          'rotation': {'origin': [8, 8, 8], 'axis': 'y', 'angle': round(-end * pitch, 2)},
                          'faces': {'north': face, 'south': face, 'east': edge, 'west': edge, 'up': edge, 'down': edge}})
    for a, b in ((2.9, 1.9), (1.9, 2.9), (2.5, 2.5)):
        side = {'uv': [0, 0, 16, 16], 'texture': '#1'}
        parts.append({'from': [round(8 - a * unit, 3), round(8 - b * unit, 3), round(8 - 1.9 * unit, 3)], 'to': [round(8 + a * unit, 3), round(8 + b * unit, 3), round(8 + 1.9 * unit, 3)], 'faces': {s: side for s in ('north', 'south', 'east', 'west', 'up', 'down')}})
    model('airscrew', look, parts)


# the big dune from far off

HIGH, NEAR, FAR = 180, -44, 404


def dune_high(c):
    return HIGH * step(97, 152, c) * (1 - 0.86 * step(300, 690, c)) * (1 - step(690, 760, c))


def dune_slice(c):
    """The outline of one slice across the rail, as in FlightDune: from its foot up the face, round the hollow and down its back."""
    high, crest = dune_high(c), 30 + 104 * (1 - step(97, 166, c)) ** 1.3 + 78 * step(300, 690, c)
    curl, q = step(116, 164, c) * (1 - step(322, 505, c)), dune_high(c) / HIGH
    if high < 1:
        return []
    wide, foot, back = q ** 0.75, max(crest - 0.8 * high, min(crest - 1, 12)), 335 * q ** 0.6
    out = []
    for i in range(121):
        t = i / 120
        ps, ph = crest - (crest - foot) * (1 - t), high * t
        if t < 0.6:
            a = math.radians(-90 + 258 * t / 0.6)
            ws, wh = crest - 10 * wide + 50 * wide * math.cos(a), 74 * q + 76 * q * math.sin(a)
        else:
            a = math.radians(180 - 90 * (t - 0.6) / 0.4)
            ws, wh = crest + 62 * wide * math.cos(a), 88 * q + 92 * q * math.sin(a)
        out.append((ps + (ws - ps) * curl, ph + (wh - ph) * curl))
    for i in range(1, 61):
        t = i / 60
        s = crest + back * t
        later = 104 * (max(0, s - 70) / 330) ** 1.5
        out.append((s, HIGH * (1 - 0.86 * step(300, 690, c)) * (1 - step(690, 760, c)) * step(97, 152, c - later) * (1 - t) ** 1.35 * (1 + 0.35 * t)))
    return out


def far_dune(strips=4):
    """What somebody sees of it who stands on the rail a long way up the wind: the wave from its open end, pale in the haze, with the lines running up
    it, and through its hollow the beach. 192 high and 448 wide, two and a third blocks to a pixel."""
    wide, high = 192, 82
    im = Image.new('RGBA', (wide, high), (0, 0, 0, 0))
    sand, pale, shade = rgb(0xB9B4A9), rgb(0xE6E1D6), rgb(0x7E8186)
    nearest = {}
    for c in range(700, 99, -8):
        line = dune_slice(c + 0.5)
        for x in range(wide):
            s = NEAR + (FAR - NEAR) * (x + 0.5) / wide
            cross = sorted(p[1] + (q[1] - p[1]) * (s - p[0]) / (q[0] - p[0]) for p, q in zip(line, line[1:]) if (p[0] - s) * (q[0] - s) < 0)
            if not cross:
                continue
            spans = [(0, cross[0])] if len(cross) % 2 else []
            rest = cross[1:] if len(cross) % 2 else cross
            spans += [(rest[i], rest[i + 1]) for i in range(0, len(rest) - 1, 2)]
            for y in range(high):
                h = 192 * (1 - (y + 0.5) / high)
                if any(a <= h <= b for a, b in spans):
                    nearest[x, y] = c
    r = random.Random(8)
    for (x, y), c in nearest.items():
        s, h = NEAR + (FAR - NEAR) * (x + 0.5) / wide, 192 * (1 - (y + 0.5) / high)
        f = (s * 1.3 + h * 0.75) / 15 % 1
        tone = mix(sand, pale, 0.6) if f < 0.2 else mix(sand, shade, 0.3) if f < 0.36 else sand
        # Whatever lies far inside the hollow is in its shade.
        deep = step(176, 330, c) * (1 if s < 90 else 0)
        tone = mix(tone, shade, 0.62 * deep)
        im.putpixel((x, y), mix(tone, HAZE, 0.40 + 0.14 * step(100, 500, c) + 0.05 * r.random()) + (255,))
    for i in range(strips):
        part = im.crop((wide * i // strips, 0, wide * (i + 1) // strips, high))
        sheet('far_dune_%d' % i, square(part))
    return im


def far_machine(strips=2):
    """The machine from in front, as wide as it is, against the haze: two wings that droop a little, eight pairs of uprights with wire crossed between
    them, the small planes ahead of it, the engine on one side and the two discs of the propellers."""
    wide, high = 208, 50
    im = Image.new('RGBA', (wide, high), (0, 0, 0, 0))
    cloth, under, wood, iron = rgb(0xE6DFCC), rgb(0xB7AE98), rgb(0x86663C), rgb(0x54585E)

    def put(s, h, c, haze=0.34):
        x, y = int((s + 156) / 312 * wide), int((79 - h) / 74 * high)
        if 0 <= x < wide and 0 <= y < high:
            im.putpixel((x, y), mix(c, HAZE, haze) + (255,))

    def droop(s):
        return 7 * (abs(s) / 150) ** 2
    for a in (10, 51, 92):
        b = {10: 51, 51: 92, 92: 133}[a]
        for sign in (-1, 1):
            for i in range(160):
                t = i / 159
                s = sign * (a + (b - a) * t)
                put(s, 17 - droop(s) + 44 * t, iron, 0.5)
                put(s, 61 - droop(s) - 44 * t, iron, 0.5)
    for at in (10, 51, 92, 133):
        for sign in (-1, 1):
            for i in range(120):
                h = 16 + 46 * i / 119
                for o in (-0.7, 0.7):
                    put(sign * at + o, h - droop(at), wood, 0.3)
    for low in (15, 61):
        for i in range(1200):
            s = -150 + 300 * i / 1199
            thick = 3.4 * max(0.0, 1 - (abs(s) / 150) ** 8) + 1
            for k in range(9):
                h = low - droop(s) + thick * k / 8
                put(s, h, rgb(0x5C6674) if abs(s) > 138 else cloth if k > 3 else under)
    for sign in (-1, 1):
        for i in range(300):
            a = math.tau * i / 300
            put(sign * 38 + 28.5 * math.cos(a), 37 + 28.5 * math.sin(a), wood, 0.72)
        for i in range(120):
            t = i / 119 * 2 - 1
            put(sign * 38 + 27 * t * math.cos(0.7 * sign + 0.4), 37 + 27 * t * math.sin(0.7 * sign + 0.4), wood, 0.3)
    for low in (27, 45):
        for i in range(400):
            s = -44 + 88 * i / 399
            for k in range(4):
                put(s, low + k * 0.8, rgb(0x5C6674) if abs(s) > 39 else cloth if k > 1 else under, 0.24)
    for s in (-40, -24, -8, 8, 24, 40):
        for i in range(40):
            put(s, 28 + 18 * i / 39, wood, 0.24)
    for sign in (-1, 1):
        for i in range(60):
            t = i / 59
            put(sign * 17, 6 + 24 * t * t, wood, 0.24)
    for s in range(-26, -11):
        for h in range(21, 31):
            put(s, h, iron, 0.26)
    for i in range(strips):
        part = im.crop((wide * i // strips, 0, wide * (i + 1) // strips, high))
        sheet('far_machine_%d' % i, square(part))
    return im


def square(part):
    """A picture in an item's sheet has to be square, or the game takes it for an animation. So it is drawn on one that is, from its foot up."""
    side = 16
    while side < max(part.size):
        side *= 2
    return part.resize((side, side), Image.NEAREST)


def sheet(name, image):
    """A flat piece of a block by a block, seen from both sides, with its foot at the middle."""
    texture = picture(name, image)
    full = {'uv': [0, 0, 16, 16], 'texture': '#0'}
    back = {'uv': [16, 0, 0, 16], 'texture': '#0'}
    model(name, {'0': texture}, [{'from': [8, 8, 8], 'to': [24, 24, 8], 'faces': {'south': full, 'north': back}, 'shade_direction_override': 'up'}])


# sand in the wind

def streak():
    """A barb of blown sand a block long and a block wide, along +Z: many thin lines close together at the root that part towards the end."""
    r = random.Random(21)
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    for line in range(15):
        y0 = 16 + (line - 7) * 0.7
        end = 16 + (line - 7) * 2.1 + r.uniform(-1.2, 1.2)
        run = r.randint(20, 32)
        for x in range(run):
            t = x / 31
            y = int(y0 + (end - y0) * t ** 1.6)
            if 0 <= y < 32 and (t < 0.7 or r.random() > (t - 0.7) * 1.6):
                v = 232 - 22 * (line % 3) - int(18 * r.random())
                im.putpixel((x, y), (v, v, v, 255))
    texture = picture('streak', im)
    along = {'uv': [0, 0, 16, 16], 'texture': '#0', 'tintindex': 0}
    flat = {'from': [0, 8, 0], 'to': [16, 8, 16], 'shade': False, 'faces': {'up': {**along, 'rotation': 90}, 'down': {**along, 'rotation': 270}}}
    side = {'from': [8, 3, 0], 'to': [8, 13, 16], 'shade': False, 'faces': {'east': {**along, 'uv': [16, 3, 0, 13]}, 'west': {**along, 'uv': [0, 3, 16, 13]}}}
    model('streak', {'0': texture}, [flat, side], True)


def whorl():
    """One turn of sand round a middle where nothing is, two blocks across and lying flat."""
    r = random.Random(22)
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    for ring in range(9):
        radius, start, long = 19 + ring * 1.35, r.uniform(0, math.tau), r.uniform(2.4, 5.2)
        for i in range(260):
            t = i / 259
            a = start + long * t
            q = radius + 2.2 * t
            x, y = int(32 + q * math.cos(a)), int(32 + q * math.sin(a))
            if 0 <= x < 64 and 0 <= y < 64 and (t < 0.75 or r.random() > (t - 0.75) * 3):
                v = 236 - 20 * (ring % 3) - int(16 * r.random())
                im.putpixel((x, y), (v, v, v, 255))
    texture = picture('whorl', im)
    full = {'uv': [0, 0, 16, 16], 'texture': '#0', 'tintindex': 0}
    parts = [{'from': [-8, 8, -8], 'to': [24, 8, 24], 'shade': False, 'faces': {'up': full, 'down': full}}]
    # The same turn once more a little higher and turned on, so that it has some height from the side.
    parts.append({'from': [-6, 11, -6], 'to': [22, 11, 22], 'shade': False, 'rotation': {'origin': [8, 11, 8], 'axis': 'y', 'angle': 45}, 'faces': {'up': full, 'down': full}})
    model('whorl', {'0': texture}, parts, True)


def shaft():
    """A shaft of spruce with a steel point and three barbs of pale vane, a block and a quarter long, along +Z."""
    im = Image.new('RGBA', (16, 16))
    rows = (WOODS[3], WOODS[2], WOODS[1], CLOTH[3], CLOTH[2], CLOTH[1], rgb(0xE8F0F6), rgb(0x9AA6B4))
    for y in range(16):
        for x in range(16):
            c = rows[y // 2]
            im.putpixel((x, y), (mix(c, (0, 0, 0), 0.12) if (x + y) % 5 == 0 else c) + (255,))
    look = {'0': picture('shaft', im)}

    def box(x0, y0, z0, x1, y1, z1, row, turn=0):
        uv = {'uv': [0, row, 16, row + 1], 'texture': '#0'}
        one = {'from': [x0, y0, z0], 'to': [x1, y1, z1], 'faces': {s: uv for s in ('north', 'south', 'east', 'west', 'up', 'down')}}
        if turn:
            one['rotation'] = {'origin': [8, 8, 8], 'axis': 'z', 'angle': turn}
        return one
    parts = [box(7.5, 7.5, -2, 8.5, 8.5, 15, 1), box(7.1, 7.1, 15, 8.9, 8.9, 17, 7), box(7.5, 7.5, 17, 8.5, 8.5, 19, 6)]
    for turn in (0, 120, 240):
        parts.append(box(7.8, 8.4, -2.4, 8.2, 11, 3.6, 3, turn))
        parts.append(box(7.8, 8.4, 3.6, 8.2, 9.8, 5.2, 4, turn))
    model('shaft', look, parts)


def main():
    airscrew()
    pictures = {'far_dune': far_dune(), 'far_machine': far_machine()}
    streak()
    whorl()
    shaft()
    if '--look' in sys.argv:
        out = sys.argv[sys.argv.index('--look') + 1]
        os.makedirs(out, exist_ok=True)
        for name, image in pictures.items():
            base = Image.new('RGBA', image.size, (0x9D, 0xB0, 0xBF, 255))
            base.alpha_composite(image)
            base.resize((image.width * 5, image.height * 5), Image.NEAREST).save(os.path.join(out, name + '.png'))
        for name in ('streak', 'whorl', 'airscrew'):
            image = Image.open(os.path.join(ASSETS, 'textures', 'item', 'flight', name + '.png'))
            image.resize((image.width * 8, image.height * 8), Image.NEAREST).save(os.path.join(out, name + '.png'))


if __name__ == '__main__':
    main()
