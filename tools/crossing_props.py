"""What E12 shows that is no block, no elephant and no item of anybody's: the bell of the Painted Bull with the tower it hangs in, the hole a
feather left at the last turn, one bare foot in the snow and the two tusks on the shoulders of whoever wears the hide.

    python tools/crossing_props.py                 writes them
    python tools/crossing_props.py --look DIR      also puts the pictures on one sheet to judge them by"""

import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from crossing_elephant import NS, PLACED, picture, save  # noqa: E402
from crossing_paint import noise, rgb  # noqa: E402

SIDES = ('north', 'south', 'east', 'west')


def mix(tones, v):
    """A colour from a ramp, stepped, the way everything the sign painter did is."""
    v = np.clip(v, 0, 0.9999) * len(tones)
    return np.array([rgb(t) for t in tones], float)[v.astype(int)]


def box(x0, y0, z0, x1, y1, z1, texture, uv=None, turn=None, faces=('north', 'south', 'east', 'west', 'up', 'down'), tint=None):
    e = {'from': [x0, y0, z0], 'to': [x1, y1, z1], 'faces': {}}
    for side in faces:
        w = x1 - x0 if side in ('north', 'south', 'up', 'down') else z1 - z0
        h = y1 - y0 if side in SIDES else z1 - z0
        e['faces'][side] = {'uv': uv if uv else [0, 0, round(min(16, w * 2), 3), round(min(16, h * 2), 3)], 'texture': '#' + texture}
        if tint is not None:
            e['faces'][side]['tintindex'] = tint
    if turn is not None:
        e['rotation'] = {'origin': [8, 8, 8], 'axis': 'y', 'angle': turn}
    return e


def model(name, textures, elements, **more):
    save('models/item/crossing', name, {'textures': {**textures, 'particle': next(iter(textures.values()))}, 'elements': elements, 'display': PLACED, **more})
    save('items/crossing', name, {'model': {'type': 'minecraft:model', 'model': NS + name}})


# the bell

BRONZE = (0x4A2C10, 0x6B4218, 0x8E5C22, 0xB07A30, 0xCF9A44, 0xE8BC68, 0xFAE2A4)


def bell_picture():
    n = 64
    y, x = np.mgrid[0:n, 0:n] / n
    # It goes once round, so the light on it is left to the game.
    v = 0.52 + 0.05 * np.cos((x * 8 - 0.4) * math.tau) + 0.10 * noise((n, n), 7, 3) + 0.06 * noise((n, n), 3, 4)
    v = v - 0.12 * (y < 0.10) + 0.10 * (y > 0.88)
    for at, wide in ((0.16, 0.014), (0.22, 0.014), (0.66, 0.016), (0.80, 0.016)):
        v = np.where(np.abs(y - at) < wide, v + 0.28, np.where(np.abs(y - at - 2 * wide) < wide, v - 0.22, v))
    # A row of small elephants goes round it, nose to tail. They are the only ones that have ever got all the way round.
    for i in range(4):
        cx = 0.125 + i * 0.25
        body = ((x - cx) / 0.075) ** 2 + ((y - 0.44) / 0.055) ** 2 < 1
        head = ((x - cx - 0.075) / 0.036) ** 2 + ((y - 0.415) / 0.045) ** 2 < 1
        legs = (np.abs(np.abs(x - cx) - 0.045) < 0.014) & (y > 0.44) & (y < 0.55)
        trunk = (np.abs(x - cx - 0.108) < 0.011) & (y > 0.42) & (y < 0.54)
        keep = (np.abs(x - cx + 0.005) < 0.04) & (y > 0.335) & (y < 0.40)
        there = body | head | legs | trunk | keep
        v = np.where(there, v + 0.26, v)
        v = np.where(~there & np.roll(there, 1, 0), v - 0.24, v)
    im = np.zeros((n, n, 4), np.uint8)
    im[..., :3] = mix(BRONZE, v)
    im[..., 3] = 255
    return Image.fromarray(im)


def bell():
    pic = picture('bell', bell_picture())
    parts = []
    # From the loop it hangs by down to the rim, eight sided at every height.
    line = [(7.4, 1.0, 0.0, 0.04), (6.6, 2.4, 0.04, 0.10), (5.4, 3.2, 0.10, 0.18), (2.4, 3.6, 0.18, 0.36), (-0.6, 3.9, 0.36, 0.55), (-3.0, 4.4, 0.55, 0.70), (-5.0, 5.2, 0.70, 0.84), (-6.4, 6.0, 0.84, 0.94), (-7.2, 6.4, 0.94, 1.0)]
    top = 8.0
    for y, r, v0, v1 in line:
        k = r * math.tan(math.pi / 8)
        for turn in (None, 45):
            for i, side in enumerate(('west', 'south', 'east', 'north')):
                u = i * 4 + (2 if turn else 0)
                wide = (r, k) if side in ('west', 'east') else (k, r)
                parts.append(box(8 - wide[0], 8 + y, 8 - wide[1], 8 + wide[0], 8 + top, 8 + wide[1], '0', [u, v0 * 16, u + 2, v1 * 16], turn, (side,)))
            parts.append(box(8 - r, 8 + y, 8 - k, 8 + r, 8 + top, 8 + k, '0', [4, 12, 12, 15], turn, ('up', 'down')))
            parts.append(box(8 - k, 8 + y, 8 - r, 8 + k, 8 + top, 8 + r, '0', [4, 12, 12, 15], turn, ('up', 'down')))
        top = y
    parts.append(box(7.4, -0.6, 7.4, 8.6, 6, 8.6, '0', [0, 0, 1, 6]))
    parts.append(box(6.4, -2.6, 6.4, 9.6, 0.4, 9.6, '0', [12, 10, 15, 13]))
    model('bell', {'0': pic}, parts)


# the tower it hangs in

def shingles():
    n = 64
    y, x = np.mgrid[0:n, 0:n]
    row = y // 8
    u = (x + (row % 2) * 4) % 8
    v = 0.62 - 0.40 * (y % 8) / 8 - 0.35 * (u == 0) - 0.30 * (y % 8 == 7) + 0.16 * noise((n, n), 5, 11) + 0.18 * (((x + (row % 2) * 4) // 8 * 5 + row * 3) % 4 == 0)
    im = np.zeros((n, n, 4), np.uint8)
    im[..., :3] = mix((0x3E100E, 0x5E1814, 0x82221C, 0xA83026, 0xC64A38), v)
    im[..., 3] = 255
    return Image.fromarray(im)


def belfry():
    tex = {'0': NS + 'planks_up', '1': NS + 'planks', '2': picture('shingles', shingles()), '3': NS + 'gold'}
    parts = [box(3.8, 7.4, 5.4, 12.2, 8.4, 10.6, '1')]
    for x in (4.2, 10.8):
        for z in (5.8, 9.2):
            parts.append(box(x, 8.4, z, x + 1.0, 16.6, z + 1.0, '0', [0, 0, 1.4, 12]))
            parts.append(box(x - 0.2, 8.4, z - 0.2, x + 1.2, 9.2, z + 1.2, '3', [0, 0, 1, 1]))
            parts.append(box(x - 0.2, 15.6, z - 0.2, x + 1.2, 16.4, z + 1.2, '3', [0, 0, 1, 1]))
    parts.append(box(3.6, 16.4, 5.2, 12.4, 17.4, 10.8, '1'))
    parts.append(box(4.0, 15.0, 7.5, 12.0, 15.9, 8.5, '1'))
    for i in range(6):
        w, d = 5.2 - i * 0.86, 3.6 - i * 0.58
        parts.append(box(8 - w, 17.4 + i * 0.95, 8 - d, 8 + w, 18.35 + i * 0.95, 8 + d, '2', [0, (i % 4) * 2, min(16, w * 2.6), (i % 4) * 2 + 2]))
    parts.append(box(7.6, 23.1, 7.6, 8.4, 25.4, 8.4, '3', [0, 0, 1, 3]))
    parts.append(box(7.2, 24.0, 7.2, 8.8, 25.0, 8.8, '3', [2, 2, 4, 4]))
    model('belfry', tex, parts)


# the hole

def outline(t):
    """The left and the right edge of the feather at a height from 0, where the quill is, to 1, from the middle of the picture in halves of its width."""
    mid = 0.16 * math.sin((t - 0.12) * math.pi * 0.9) - 0.03
    if t < 0.15:
        w = 0.035 + 0.03 * t / 0.15
        return mid - w, mid + w
    k = (t - 0.15) / 0.85
    grow, tip = min(1.0, k / 0.16) ** 0.6, max(0.0, 1 - max(0.0, (k - 0.80) / 0.20) ** 2.2) ** 0.5
    left, right = 0.20 * grow * tip * (1 - 0.18 * k), 0.40 * grow * tip * (1 - 0.30 * k)
    # Here and there it has parted.
    for at, side, deep in ((0.36, 1, 0.20), (0.61, 1, 0.16), (0.50, -1, 0.09)):
        d = (k - at) / 0.055
        if 0 <= d < 1:
            if side > 0:
                right -= deep * (1 - d)
            else:
                left -= deep * (1 - d)
    return mid - max(0.03, left), mid + max(0.03, right)


def feather_picture(frames=8):
    w, h = 96, 192
    out = np.zeros((h * frames, w, 4), np.uint8)
    edges = [outline(1 - (y + 0.5) / h) for y in range(h)]
    x = (np.arange(w) + 0.5 - w / 2) / (w / 2)
    left, right = np.array([e[0] for e in edges])[:, None], np.array([e[1] for e in edges])[:, None]
    inside = (x[None, :] > left) & (x[None, :] < right)
    depth = np.minimum(x[None, :] - left, right - x[None, :]) * w / 2
    ys = np.arange(h)[:, None] / h
    clouds, drift = noise((h, w), 26, 21), noise((h, w), 9, 22)
    for f in range(frames):
        turn = f / frames * math.tau
        # A pale sky over a grey sea. The horizon is a little lower than one would like.
        sky = 0.70 - 0.22 * ys + 0.10 * np.roll(clouds, f * 2, 1) + 0.05 * drift
        c = mix((0x8E9AA4, 0xA3AEB6, 0xB7C0C6, 0xC9D0D4, 0xDADFE0), sky)
        far = np.clip((ys - 0.52) / 0.48, 0, 1)
        phase = 46 / (far + 0.10) + 1.4 * noise((h, w), 12, 23)
        wave = np.sin(phase * 1.5 - turn + 2.2 * np.sin(x[None, :] * 3 + ys * 9 + turn))
        sea = 0.34 + 0.20 * wave + 0.10 * drift + 0.12 * (1 - far)
        water = mix((0x26323C, 0x33424E, 0x435462, 0x566978, 0x6E8290, 0x8A9CA8), sea)
        crest = (wave > 0.86) & (noise((h, w), 6, 24 + f % 2) > -0.1)
        water = np.where(crest[..., None], rgb(0xE6ECEE), water)
        c = np.where((ys > 0.52)[..., None] & np.ones((h, w, 1), bool), water, c)
        c = np.where((np.abs(ys - 0.52) < 0.004)[..., None] & np.ones((h, w, 1), bool), rgb(0x5E707C), c)
        # The edge of the hole has a thickness, blue where the snow is in shade and white where it is broken.
        c = np.where((depth < 3.0)[..., None], rgb(0x6E90B4), c)
        c = np.where((depth < 1.4)[..., None], rgb(0xA9C4DE), c)
        frame = np.zeros((h, w, 4), np.uint8)
        frame[..., :3] = np.clip(c, 0, 255)
        frame[..., 3] = np.where(inside, 255, 0)
        wide = np.pad(inside, 1)
        rim = ~inside & (wide[1:-1, :-2] | wide[1:-1, 2:] | wide[:-2, 1:-1] | wide[2:, 1:-1])
        frame[rim] = (250, 253, 255, 255)
        out[f * h:(f + 1) * h] = frame
    return Image.fromarray(out)


def feather():
    pic = picture('feather', feather_picture(), {'width': 96, 'height': 192, 'frametime': 5, 'interpolate': True})
    # Another sky is as bright from here as it is there. Both sides lie back so far that the game gives them the light of a top. FeatherHole sets them up.
    sides = (('south', -60, [0, 0, 16, 16]), ('north', 60, [16, 0, 0, 16]))
    model('feather', {'0': pic}, [{'from': [4, 0, 8], 'to': [12, 16, 8], 'faces': {side: {'uv': uv, 'texture': '#0'}},
                                   'rotation': {'origin': [8, 8, 8], 'axis': 'x', 'angle': angle}} for side, angle, uv in sides])


# the foot

def footprint():
    n = 32
    y, x = np.mgrid[0:n, 0:n] + 0.5
    v = np.zeros((n, n), bool)
    # Heel, the outer edge, the ball and five toes, the big one on the near side.
    v |= ((x - 6.0) / 4.2) ** 2 + ((y - 17.0) / 3.7) ** 2 < 1
    v |= (x > 6) & (x < 18) & (y > 17.0 - (x - 6) * 0.12) & (y < 20.6 + 0.02 * (x - 6))
    v |= ((x - 17.6) / 4.6) ** 2 + ((y - 15.8) / 5.6) ** 2 < 1
    for tx, ty, r in ((25.6, 10.2, 2.3), (27.2, 14.4, 1.5), (26.6, 18.0, 1.4), (25.0, 21.2, 1.3), (22.6, 23.8, 1.2)):
        v |= ((x - tx) / (r * 1.1)) ** 2 + ((y - ty) / r) ** 2 < 1
    im = np.zeros((n, n, 4), np.uint8)
    deep = v & np.roll(v, 1, 0) & np.roll(v, 1, 1)
    im[v] = (0xB6, 0xCB, 0xE0, 255)
    im[deep] = (0x93, 0xAE, 0xCB, 255)
    im[deep & np.roll(deep, 2, 0) & np.roll(deep, 2, 1)] = (0xA6, 0xBF, 0xD8, 255)
    lip = ~v & (np.roll(v, -1, 0) | np.roll(v, -1, 1))
    im[lip] = (0xFC, 0xFE, 0xFF, 255)
    pic = picture('footprint', Image.fromarray(im))
    model('footprint', {'0': pic}, [{'from': [0, 8, 0], 'to': [16, 8, 16], 'faces': {'up': {'uv': [0, 0, 16, 16], 'texture': '#0'}}}])


# the tusks of the hide

IVORY = (0x9A8458, 0xC4AC7A, 0xE0CC9C, 0xF2E4C0, 0xFFF8E6)


def tusk_picture():
    n = 32
    y, x = np.mgrid[0:n, 0:n] / n
    # The grain runs along it. A third of the picture is the gold it is held by.
    v = 0.62 + 0.16 * np.sin(x * 9 + 2.2 * np.sin(y * 7)) + 0.14 * noise((n, n), 5, 11) - 0.20 * (np.abs(y - 0.30 - 0.05 * np.sin(x * 11)) < 0.02)
    out = mix(IVORY, v)
    gold = mix(BRONZE[2:], 0.45 + 0.35 * np.cos(x * math.tau * 2) + 0.12 * noise((n, n), 3, 12))
    return np.dstack([np.where((y > 0.68)[..., None], gold, out), np.full((n, n), 255.0)]).astype(np.uint8)


def tusk():
    """A short tusk that points north and turns up at its end, with a ring of gold where it is sewn on."""
    picture('hide_tusk', Image.fromarray(tusk_picture()))
    held = [0, 11.5, 8, 16]
    model('hide_tusk', {'t': NS + 'hide_tusk'}, [
        box(5.8, 5.8, 7.0, 10.2, 10.2, 9.2, 't', held), box(6.4, 6.4, 1.6, 9.6, 9.6, 7.0, 't', [0, 0, 6, 8]), box(6.7, 6.2, -3.4, 9.3, 8.8, 1.6, 't', [6, 0, 11, 7]),
        box(7.0, 6.8, -7.8, 9.0, 8.8, -3.4, 't', [0, 2, 6, 8]), box(7.2, 7.9, -11.0, 8.8, 9.5, -7.8, 't', [8, 1, 13, 6]), box(7.5, 9.3, -13.2, 8.5, 10.4, -10.4, 't', [3, 0, 7, 4])])


def main():
    bell()
    belfry()
    feather()
    footprint()
    tusk()
    if '--look' in sys.argv:
        folder = sys.argv[sys.argv.index('--look') + 1]
        board = Image.new('RGBA', (900, 420), (104, 120, 140, 255))
        x = 10
        for name, size in (('bell', 5), ('shingles', 4), ('footprint', 8), ('hide_tusk', 8), ('feather', 2)):
            im = Image.open(os.path.join(os.path.dirname(HERE), 'src/main/resources/assets/civilcraft/textures/item/crossing', name + '.png')).convert('RGBA')
            im = im.crop((0, 0, im.width, min(im.height, im.width * 2)))
            im = im.resize((im.width * size, im.height * size), 0)
            board.alpha_composite(im, (x, 10))
            x += im.width + 14
        board.save(os.path.join(folder, 'props.png'))


if __name__ == '__main__':
    main()
