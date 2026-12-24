"""What F11 shows that is no block and no item of anybody's: the great bob, the small ones that hang from posts and the sheets the pyramid is
drawn with for somebody too far off to be sent its stone.

    python tools/pyramid_props.py               writes models/item/pyramid, items/pyramid, textures/item/pyramid and textures/block/pyramid
    python tools/pyramid_props.py --look DIR    also draws the pictures large

A part is only ever shown by a display. Its middle, 8 8 8, is where the display stands, sixteen units are a block at scale 1 and its front is
+Z, since the client turns an item in a display half round and the transform turns it back. A sheet is a block wide and a block high, from its
low left corner at the middle to the right and up.
"""

import json
import math
import os
import random
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ASSETS = os.path.join(os.path.dirname(HERE), 'src', 'main', 'resources', 'assets', 'civilcraft')
PLACED = {'fixed': {'rotation': [0, 180, 0]}}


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


def picture(name, image, sheet='item'):
    """A model takes all its pictures from one sheet of the game, its items or its blocks. What goes with a picture of a block lies with those."""
    path = os.path.join(ASSETS, 'textures', sheet, 'pyramid', name + '.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.save(path, optimize=True)
    return 'civilcraft:' + sheet + '/pyramid/' + name


def model(name, textures, elements, tinted=False):
    save('models/item/pyramid', name, {'textures': {**textures, 'particle': next(iter(textures.values()))}, 'elements': elements, 'display': PLACED})
    shown = {'type': 'minecraft:model', 'model': 'civilcraft:item/pyramid/' + name}
    if tinted:
        # Whoever shows it lays a colour over it, which is how a side is in the shade or in the last light.
        shown['tints'] = [{'type': 'minecraft:custom_model_data', 'index': 0, 'default': -1}]
    save('items/pyramid', name, {'model': shown})


# the pyramid from far off

# Eight courses to a sheet, four pixels to a course, and as wide as the sheet is. So only what runs along a course may be drawn, but for a
# little unevenness that is stretched to the length of a street.
CASED = tuple(map(rgb, (0xDAD6CC, 0xE4E1D8, 0xEBE8E0, 0xEEECE5)))
ROUGH = tuple(map(rgb, (0x9A845C, 0xAC956A, 0xBBA479, 0xC4AE82)))
BRICK = tuple(map(rgb, (0x7A5C3A, 0x8E6E48, 0xA07F56, 0xAE8D64)))


def far_side(name, tones, seed, ragged=0.0):
    r = random.Random(seed)
    im = Image.new('RGBA', (32, 32))
    for y in range(32):
        row = y % 4
        for x in range(32):
            c = tones[(2, 3, 2, 0)[row]] if row != 1 or r.random() > 0.2 else tones[2]
            im.putpixel((x, y), mix(c, tones[1], 0.25 * r.random()) + (255,))
    if ragged:
        # The last courses of the casing, which end at a different height wherever one looks.
        level = 0.0
        for x in range(32):
            level = 3.0 + 1.6 * math.sin(x / 32 * math.tau * 2 + 1) + 1.1 * math.sin(x / 32 * math.tau * 5)
            for y in range(32):
                course = 7 - y // 4
                if course < level:
                    row = y % 4
                    im.putpixel((x, y), CASED[(2, 3, 2, 0)[row]] + (255,))
    return im


def far_foot():
    """The lowest courses of the casing, with sand that has drifted against them. Stone that ends in a straight line looks as if it hung in the air."""
    im = far_side('casing', CASED, 1)
    r = random.Random(17)
    waves = [(n, r.uniform(0.4, 1) / n, r.uniform(0, math.tau)) for n in (1, 2, 3, 5, 8)]
    for x in range(im.width):
        drift = 2.6 + sum(k * math.sin(n * x / im.width * math.tau + at) for n, k, at in waves) * 1.5
        for y in range(im.height):
            deep = y - (im.height - drift)
            if deep >= 0:
                im.putpixel((x, y), mix((233, 224, 201), (206, 192, 164), min(1, 0.25 + 0.2 * deep + 0.3 * r.random())) + (255,))
            elif deep > -1.6 and r.random() < 0.5:
                im.putpixel((x, y), mix(im.getpixel((x, y))[:3], (226, 216, 192), 0.6) + (255,))
    return im


def far_sand(fades=0, seed=8):
    """The desert as flat as it is from far off. It gets lost in the haze where it ends, and to the left, -1, or to the right, 1.

    Lines of dunes run across it, the shady side of a step here and there, and they lie the closer together the further off they are: a row at half the
    height is twice as far away as the lowest one. They end at the sides at the height they begin at, so that any two pieces fit together."""
    r = random.Random(seed)
    im = Image.new('RGBA', (64, 64))
    soft = lambda t: t * t * (3 - 2 * t)
    shade = {}
    away = 1.04
    while away < 9:
        row, waves = 64 / away, [(n, r.uniform(-1, 1) / n, r.uniform(0, math.tau)) for n in (1, 2, 3, 5)]
        gaps = [(n, r.uniform(-1, 1), r.uniform(0, math.tau)) for n in (1, 2, 4)]
        for x in range(64):
            t = x / 64 * math.tau
            wave = sum(k * (math.sin(n * t + at) - math.sin(at)) for n, k, at in waves) * row / 64 * 3.4
            if sum(k * math.sin(n * t + at) for n, k, at in gaps) > -0.15:
                y = int(round(row + wave))
                shade[x, y] = max(shade.get((x, y), 0), 0.62 * min(1, row / 40) ** 0.7)
        away *= r.uniform(1.07, 1.2)
    for y in range(64):
        for x in range(64):
            t = 1 if not fades else (x + 0.5) / 64 if fades < 0 else 1 - (x + 0.5) / 64
            c = mix(mix((233, 224, 201), (222, 210, 184), 0.5 * r.random()), (142, 126, 104), shade.get((x, y), 0))
            im.putpixel((x, y), c + (round(255 * soft(t) * soft(min(1, (y + 0.5) / 9))),))
    return im


def far_wall():
    # Brick in two ledges with timber under each, and piers. The game takes most of the light off a sheet that stands upright, so it is painted much lighter.
    im = Image.new('RGBA', (32, 32))
    r = random.Random(5)
    for y in range(32):
        for x in range(32):
            c = BRICK[2] if x % 4 else BRICK[3]
            if y in (0, 1):
                c = BRICK[3]
            elif y in (10, 21):
                c = rgb(0xB89A62)
            elif y in (11, 12, 22, 23):
                c = BRICK[0]
            im.putpixel((x, y), tuple(min(255, round(v * 1.6)) for v in mix(c, BRICK[1], 0.35 * r.random())) + (255,))
    return im


def far_gold():
    # A triangle, so that the sheet needs no other shape.
    im = Image.new('RGBA', (32, 32))
    gold = tuple(map(rgb, (0xB8791C, 0xE0A62C, 0xF6D25A, 0xFFF0A8)))
    for y in range(32):
        wide = (y + 1) / 2
        for x in range(32):
            if abs(x + 0.5 - 16) < wide:
                c = gold[(2, 2, 1, 0)[y % 4]] if x < 18 else gold[(1, 1, 1, 0)[y % 4]]
                if abs(x + 0.5 - 16 + wide * 0.35) < 1.2:
                    c = gold[3]
                im.putpixel((x, y), c + (255,))
    return im


def sheet(name, image, leans=0):
    """A flat piece of a block by a block, seen from both sides, with its foot at the middle. One that leans far back gets the light of a top."""
    texture = picture(name, image)
    full = {'uv': [0, 0, 16, 16], 'texture': '#0', 'tintindex': 0}
    back = {'uv': [16, 0, 0, 16], 'texture': '#0', 'tintindex': 0}
    turned = {'rotation': {'origin': [8, 8, 8], 'axis': 'x', 'angle': -leans}} if leans else {'shade_direction_override': 'up'}
    model(name, {'0': texture}, [{'from': [8, 8, 8], 'to': [24, 24, 8], 'faces': {'south': full, 'north': back}, **turned}], True)


# the bob

BRONZE = tuple(map(rgb, (0x3A2410, 0x5E3C1A, 0x855826, 0xA97434, 0xC9954A, 0xE4BC74, 0xF7E0A8)))


def bronze():
    """Bronze off a lathe: rings, a light down one side of each and the scratches of the tool."""
    r = random.Random(11)
    im = Image.new('RGBA', (32, 32))
    for y in range(32):
        ring = (0.5, 0.75, 0.62, 0.3)[y % 4]
        for x in range(32):
            v = ring + 0.22 * math.cos((x - 9) / 32 * math.tau) + (r.random() - 0.5) * 0.16
            im.putpixel((x, y), BRONZE[min(6, max(0, int(v * 6)))] + (255,))
    return im


def band():
    """The belt of the bob: red paint in a groove, with the masons' level on it all the way round."""
    im = Image.new('RGBA', (32, 32))
    rows = ('................', '.......##.......', '......#..#......', '.....#....#.....', '....########....', '...#...##...#...', '..#....##....#..', '................')
    for y in range(32):
        for x in range(32):
            mark = rows[y % 8][x % 16] == '#'
            c = BRONZE[5] if mark else rgb(0x8C2F1E) if (x + y) % 5 else rgb(0xA83C26)
            im.putpixel((x, y), c + (255,))
    return im


def round_part(rows, texture_of, low=-16.0, step=2.0):
    """A turned piece: for each step up its half width. Three boxes at each make it look round."""
    out = []
    for i, r in enumerate(rows):
        if r <= 0:
            continue
        y0, y1 = low + i * step, low + (i + 1) * step
        for a, b in ((1.0, 0.42), (0.42, 1.0), (0.79, 0.79)):
            w, d = r * a, r * b
            t = texture_of(i)
            faces = {}
            for side, across in (('north', w), ('south', w), ('east', d), ('west', d)):
                u = 8 * across / max(rows)
                faces[side] = {'uv': [8 - u, 16 - (i % 8 + 1) * 2, 8 + u, 16 - (i % 8) * 2], 'texture': t}
            below, above = rows[i - 1] if i else 0, rows[i + 1] if i + 1 < len(rows) else 0
            if above < r:
                faces['up'] = {'uv': [4, 4, 12, 6], 'texture': '#0'}
            if below < r:
                faces['down'] = {'uv': [4, 12, 12, 14], 'texture': '#0'}
            out.append({'from': [round(8 - w, 3), round(y0, 3), round(8 - d, 3)], 'to': [round(8 + w, 3), round(y1, 3), round(8 + d, 3)], 'faces': faces})
    return out


def bobs():
    metal, belt = picture('bob', bronze()), picture('bob_belt', band())
    # From the point up: a cone, a belly, a belt, a shoulder in two steps, a neck and the eye the line goes through.
    rows = [0.8, 1.7, 2.7, 3.8, 4.9, 6.1, 7.3, 8.5, 9.6, 10.6, 11.3, 11.8, 12.0, 12.0, 11.6, 10.4, 8.6, 8.6, 5.6, 3.6, 2.6, 2.6]
    model('bob', {'0': metal, '1': belt}, round_part(rows, lambda i: '#1' if i in (12, 13) else '#0') + [
        {'from': [4.6, 28, 6.8], 'to': [11.4, 32, 9.2], 'faces': {s: {'uv': [2, 2, 14, 8], 'texture': '#0'} for s in ('north', 'south', 'east', 'west', 'up')}}])
    few = [0.7, 1.7, 2.9, 4.0, 4.6, 4.6, 3.4, 1.6]
    model('bob_small', {'0': metal, '1': belt}, round_part(few, lambda i: '#1' if i == 4 else '#0', low=-1.6, step=1.2))


# the stones and what they go on

# A block is five units here, so that a sledge of eight by five by four blocks fits into a model. It is shown at 3.2 times its size.
BLOCK = 5


def tiles(face, wide, high, mark=None):
    """The face of a block as often as it lies there, with the masons' mark on one of them."""
    one = Image.open(os.path.join(ASSETS, 'textures', 'block', face + '.png')).convert('RGBA')
    im = Image.new('RGBA', (wide * 16, high * 16))
    for i in range(wide):
        for j in range(high):
            im.paste(one, (i * 16, j * 16))
    if mark:
        im.paste(Image.open(os.path.join(ASSETS, 'textures', 'block', 'pyramid_marked.png')).convert('RGBA'), (mark[0] * 16, mark[1] * 16))
    return im


def box(x0, y0, z0, x1, y1, z1, sides, **more):
    return {'from': [x0, y0, z0], 'to': [x1, y1, z1], 'faces': sides, **more}


def stone(low, back, face, top, front):
    whole = [0, 0, 16, 16]
    return box(8 - 2.5 * BLOCK, low, back, 8 + 2.5 * BLOCK, low + 3 * BLOCK, back + 5 * BLOCK, {
        'north': {'uv': whole, 'texture': face}, 'east': {'uv': whole, 'texture': face}, 'west': {'uv': whole, 'texture': face},
        'south': {'uv': whole, 'texture': front}, 'up': {'uv': whole, 'texture': top}, 'down': {'uv': whole, 'texture': top}})


def sledges():
    for kind, face in (('', 'pyramid_casing'), ('_rough', 'pyramid_core')):
        side, front, top = (picture('stone' + kind + of, tiles(face, *size), 'block') for of, *size in (('', 5, 3), ('_front', 5, 3, (2, 1)), ('_top', 5, 5)))
        looks = {'0': side, '1': front, '2': top}
        model('stone' + kind, looks, [stone(8, 8 - 2.5 * BLOCK, '#0', '#2', '#1')])
        parts = [stone(8 + BLOCK, 8 - 3 * BLOCK, '#0', '#2', '#1')]
        for x in (8 - 2.5 * BLOCK, 8 + 1.5 * BLOCK):
            for i in range(4):
                z = 8 - 4 * BLOCK + i * 2 * BLOCK
                long, end = {'uv': [0, 0, 16, 16], 'rotation': 90, 'texture': '#3'}, {'uv': [0, 0, 16, 16], 'texture': '#4'}
                # The runners are turned up a little in front.
                up = 2 if i == 3 else 0
                parts.append(box(x, 8, z, x + BLOCK, 8 + BLOCK, z + 2 * BLOCK, {'up': long, 'down': long, 'east': long, 'west': long, 'north': end, 'south': end}))
                if up:
                    parts.append(box(x, 8 + BLOCK, z + BLOCK, x + BLOCK, 8 + BLOCK + up, z + 2 * BLOCK, {'up': long, 'east': long, 'west': long, 'north': end, 'south': end}))
        for z in (8 - 3 * BLOCK, 8 + 2 * BLOCK):
            across = {'uv': [0, 0, 16, 16], 'rotation': 90, 'texture': '#3'}
            parts.append(box(8 - 1.5 * BLOCK, 8, z, 8 + 1.5 * BLOCK, 8 + BLOCK, z + BLOCK, {'up': {'uv': [0, 0, 16, 16], 'texture': '#3'}, 'south': across, 'north': across}))
        # Two turns of rope over the stone, so that it stays on when everything leans.
        for z in (8 - 2 * BLOCK, 8 + 0.4 * BLOCK):
            rope = {'uv': [0, 4, 16, 5.6], 'texture': '#5'}
            up = {'uv': [4, 0, 5.6, 16], 'texture': '#5'}
            parts.append(box(8 - 2.5 * BLOCK - 0.4, 8 + BLOCK, z, 8 + 2.5 * BLOCK + 0.4, 8 + 4 * BLOCK + 0.4, z + 0.9, {'up': rope, 'east': up, 'west': up, 'north': rope}))
            parts[-1]['faces'].pop('north')
        model('sledge' + kind, {**looks, '3': 'minecraft:block/stripped_oak_log', '4': 'minecraft:block/stripped_oak_log_top', '5': 'minecraft:block/brown_wool'}, parts)


def step():
    """The mark of a bare foot in sand."""
    rows = ('..#.#...', '#.#.#.#.', '#.......', '..####..', '.######.', '.######.', '.#####..', '..####..', '..###...', '..###...', '..####..', '..####..', '..####..', '...##...')
    im = Image.new('RGBA', (16, 16))
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == '#':
                im.putpixel((x + 4, y + 1), (0xB9, 0xA5, 0x82, 255) if (x + y) % 3 else (0xA7, 0x92, 0x6F, 255))
    texture = picture('foot', im)
    # The other foot is this one drawn the wrong way round, and what is seen of it then is its underside.
    face, under = {'uv': [0, 0, 16, 16], 'texture': '#0'}, {'uv': [0, 16, 16, 0], 'texture': '#0'}
    model('foot', {'0': texture}, [{'from': [0, 8, 0], 'to': [16, 8, 16], 'faces': {'up': face, 'down': under}, 'shade_direction_override': 'up'}])


def shade():
    """What the pyramid throws over the desert when the sun is low: a triangle that thins out to its tip. Its foot is a block wide."""
    im = Image.new('RGBA', (64, 64))
    for y in range(64):
        wide = (y + 1) / 2
        for x in range(64):
            if abs(x + 0.5 - 32) < wide:
                im.putpixel((x, y), (24, 20, 44, int(70 + 80 * y / 63)))
    texture = picture('shade', im)
    model('shade', {'0': texture}, [{'from': [8, 8, 8], 'to': [24, 24, 8], 'faces': {'south': {'uv': [0, 0, 16, 16], 'texture': '#0'}, 'north': {'uv': [16, 0, 0, 16], 'texture': '#0'}}, 'shade_direction_override': 'up'}])


def main():
    sledges()
    step()
    shade()
    for name, image in (('far_casing', far_side('casing', CASED, 1)), ('far_sand', far_sand()), ('far_sand_b', far_sand(seed=21)), ('far_sand_left', far_sand(-1)), ('far_sand_right', far_sand(1)), ('far_foot', far_foot()), ('far_edge', far_side('edge', ROUGH, 2, 1)), ('far_core', far_side('core', ROUGH, 3)), ('far_wall', far_wall()), ('far_gold', far_gold())):
        sheet(name, image, 60 if 'sand' in name else 0)
    bobs()
    if '--look' in sys.argv:
        folder = sys.argv[sys.argv.index('--look') + 1]
        w = Image.new('RGB', (7 * 200, 200), (90, 130, 180))
        for i, name in enumerate(('far_casing', 'far_edge', 'far_core', 'far_wall', 'far_gold', 'bob', 'bob_belt')):
            im = Image.open(os.path.join(ASSETS, 'textures', 'item', 'pyramid', name + '.png')).resize((192, 192), Image.NEAREST)
            w.paste(im, (i * 200, 0), im)
        w.save(os.path.join(folder, 'props.png'))


if __name__ == '__main__':
    main()
