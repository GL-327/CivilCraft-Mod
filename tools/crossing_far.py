"""The great wall of E12 for somebody who stands too far off to be sent its blocks, and the painted mountains round the edge of what they see.

    python tools/crossing_far.py               writes models/item/crossing/far_*, range_* and their pictures
    python tools/crossing_far.py --look DIR    also puts both together to judge them by

What the wall is made of was written down by CrossingPictureTest: tools/crossing_wall.png has a pixel for every block that is seen from the south,
and tools/crossing_wall.txt says which part of it each sheet shows."""

import io
import math
import os
import random
import sys
import zipfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from crossing_elephant import ASSETS, NS, PLACED, picture, save  # noqa: E402
from crossing_paint import BAYER, bleed, noise, rgb, soften  # noqa: E402

LOW, HIGH, WEST = -62, 318, -790
SKY = rgb(0xBFD6EC)
CLIENT = os.path.join(os.path.expanduser('~'), '.gradle', 'caches', 'fabric-loom', '26.4', 'minecraft-client.jar')


def tone(block):
    """What colour a block is from far away."""
    path = os.path.join(ASSETS, 'textures', 'block', block + '.png')
    if os.path.exists(path):
        im = Image.open(path)
    else:
        im = Image.open(io.BytesIO(zipfile.ZipFile(CLIENT).read('assets/minecraft/textures/block/%s.png' % block)))
    return np.asarray(im.convert('RGB').crop((0, 0, 16, 16)), float).mean((0, 1))


def wall():
    seen = np.asarray(Image.open(os.path.join(HERE, 'crossing_wall.png')).convert('RGB')).astype(int)
    kind, storey, back = seen[..., 0], seen[..., 1], seen[..., 2] * 400 / 255
    tones = [np.zeros(3)] + [tone(b) for b in ('crossing_granite', 'crossing_slate', 'crossing_gneiss', 'crossing_rime', 'snow', 'packed_ice', 'blue_ice', 'crossing_firn', 'crossing_trod', 'packed_ice', 'snow')]
    c = np.array(tones)[kind]
    there = kind > 0
    # A face gets four fifths of the light. Where the rock above lies further back the top of the block is seen as well, and what hangs over is dark.
    up = np.zeros_like(back)
    up[1:] = np.clip(back[:-1] - back[1:], -3, 4) * (there[:-1] & there[1:])
    down = np.zeros_like(back)
    down[:-1] = np.clip(back[1:] - back[:-1], -3, 3) * (there[1:] & there[:-1])
    side = np.zeros_like(back)
    side[:, 1:] = np.clip(back[:, 1:] - back[:, :-1], -3, 3) * (there[:, 1:] & there[:, :-1])
    v = 0.80 + 0.05 * np.clip(up, 0, 4) - 0.05 * np.clip(-down, 0, 3) - 0.045 * np.clip(side, 0, 3) + 0.02 * np.clip(-side, 0, 3) + 0.05 * (np.random.default_rng(5).random(back.shape) - 0.5)
    c = c * v[..., None]
    # Air lies between, and it is blue. A lamp shines through it, on its post.
    c = c + (SKY - c) * 0.10
    lamp = kind == 11
    for (dx, dy), share in (((1, 0), 0.35), ((-1, 0), 0.35), ((0, -1), 0.35)):
        near = np.roll(lamp, (dy, dx), (0, 1)) & there & ~lamp
        c[near] += (rgb(0xFFC66A) - c[near]) * share
    for d in (1, 2, 3, 4):
        post = np.roll(lamp, d, 0) & there & ~lamp
        c[post] = rgb(0x3A2A20)
    c[lamp] = rgb(0xFFE3A0)
    out = []
    for half in range(2):
        im = np.zeros((*kind.shape, 4), np.uint8)
        im[..., :3] = np.clip(c, 0, 255)
        im[..., 3] = np.where(there & ((storey - 1) % 2 == half), 255, 0)
        wide, high = -(-im.shape[1] // 64) * 64, -(-im.shape[0] // 64) * 64
        full = np.zeros((high, wide, 4), np.uint8)
        full[:im.shape[0], :im.shape[1]] = im
        out.append(bleed(Image.fromarray(full), 2))
    return out


def sheets(pics, sizes):
    for line in open(os.path.join(HERE, 'crossing_wall.txt'), encoding='utf-8'):
        n, half, x0, y0, x1, y1 = (int(v) for v in line.split())
        w, h = sizes[half]
        uv = [round((x0 - WEST) * 16 / w, 5), round((HIGH - y1) * 16 / h, 5), round((x1 - WEST) * 16 / w, 5), round((HIGH - y0) * 16 / h, 5)]
        sheet('far_%d' % n, pics[half], uv)


def sheet(name, texture, uv):
    """A flat piece of a block by a block with its low left corner at the middle. It lies so far back that the game gives it all the light of a top, and
    CrossingFar.upright sets it up again. One that stood up would get between a half and the whole of it, by how the rock leans there."""
    faces = {'south': {'uv': uv, 'texture': '#0'}, 'north': {'uv': [uv[2], uv[1], uv[0], uv[3]], 'texture': '#0'}}
    save('models/item/crossing', name, {'textures': {'0': texture, 'particle': texture}, 'elements': [{'from': [8, 8, 8], 'to': [24, 24, 8], 'faces': faces, 'rotation': {'origin': [8, 8, 8], 'axis': 'x', 'angle': -60}}], 'display': PLACED})
    save('items/crossing', name, {'model': {'type': 'minecraft:model', 'model': NS + name}})


# the painted mountains

ROUND, WIDE, TALL = 16, 128, 160
UP, DOWN = 0.30, 0.16


def ridge(n, seed, rough, low, high):
    """The line of a range of mountains that closes on itself."""
    r = random.Random(seed)
    y = np.zeros(n)
    x = np.arange(n)
    for k in range(1, 40):
        y += r.uniform(-1, 1) / k ** rough * np.sin(x * k * math.tau / n + r.uniform(0, math.tau))
    peaks = np.zeros(n)
    for _ in range(int(n / 90)):
        at, wide, tall = r.uniform(0, n), r.uniform(30, 90), r.uniform(0.4, 1.0)
        d = np.abs((x - at + n / 2) % n - n / 2)
        lean = np.where(((x - at) % n) < n / 2, 1.0, r.uniform(0.6, 1.6))
        peaks = np.maximum(peaks, tall * np.clip(1 - d * lean / wide, 0, 1))
    y = (y - y.min()) / (y.max() - y.min())
    y = 0.45 * y + 0.75 * peaks + 0.03 * np.random.default_rng(seed).random(n)
    return low + (high - low) * y


def mountains():
    """Three ranges, one behind the other and each paler than the one before it, with the sun on one side of every edge and mist about their feet."""
    n = ROUND * WIDE
    im = np.zeros((TALL, n, 4))
    level = TALL * UP / (UP + DOWN)
    ys = np.arange(TALL)[:, None]
    for depth, (low, high, rock, snow) in enumerate(((0.10, 0.92, 0x9DB6D2, 0xDCE8F4), (0.04, 0.72, 0x7F9BBE, 0xE6EFF8), (0.00, 0.50, 0x64809F, 0xF1F6FB))):
        top = level - ridge(n, 40 + depth * 7, 1.05, low, high) * level * 0.92
        m = ys >= top[None, :]
        slope = np.roll(top, -2) - np.roll(top, 2)
        # Snow lies in the gullies and on whatever looks away from the sun. The edges between are drawn down from each peak.
        far = ys - top[None, :]
        wild = noise((TALL, n), 9, 60 + depth) + 0.6 * noise((TALL, n), 4, 70 + depth)
        rib = np.sin(np.arange(n)[None, :] * 0.42 + 2.2 * wild + far * 0.10 * np.sign(slope)[None, :])
        bare = (rib + 0.5 * wild - 0.35 + 0.012 * far > 0.28)
        lit = np.clip(0.5 - slope[None, :] * 0.10 + 0.12 * wild, 0, 1)
        white = rgb(snow) * (0.86 + 0.14 * lit[..., None])
        stone = rgb(rock) * (0.80 + 0.26 * lit[..., None])
        c = np.where(bare[..., None], stone, white)
        # The outline a sign painter would give them.
        c = np.where((far < 1.6)[..., None], rgb(rock) * 0.82, c)
        mist = np.clip((ys - level * (0.62 + 0.10 * depth)) / (level * 0.34), 0, 1)
        c = c + (SKY * np.array([1.05, 1.03, 1.0]) - c) * np.clip(mist, 0, 1)[..., None]
        im[..., :3] = np.where(m[..., None], c, im[..., :3])
        im[..., 3] = np.where(m, 255, im[..., 3])
    # Below the eye there is only mist, and it ends in dots and not in a line.
    under = np.clip((ys - level) / (TALL - level), 0, 1)
    im[..., :3] = np.where((ys > level)[..., None], rgb(0xD6E5F2), im[..., :3])
    im[..., 3] = np.where((ys > level) & (under + 0.5 * np.tile(BAYER, (TALL // 4 + 1, n // 4 + 1))[:TALL, :n] > 0.72), 0, im[..., 3])
    tones_ = np.round(np.clip(im[..., :3], 0, 255) / 6) * 6
    im[..., :3] = np.clip(tones_, 0, 255)
    return Image.fromarray(im.astype(np.uint8))


def main():
    halves = wall()
    pics = [picture('wall_%d' % i, im) for i, im in enumerate(halves)]
    sheets(pics, [im.size for im in halves])
    painted = mountains()
    texture = picture('range', painted)
    for i in range(ROUND):
        sheet('range_%d' % i, texture, [i * 16 / ROUND, 0, (i + 1) * 16 / ROUND, 16])
    if '--look' in sys.argv:
        folder = sys.argv[sys.argv.index('--look') + 1]
        w = Image.new('RGBA', (halves[0].width, halves[0].height + painted.height), (110, 165, 220, 255))
        for im in halves:
            w.alpha_composite(im, (0, 0))
        w.alpha_composite(painted.crop((0, 0, w.width, painted.height)), (0, halves[0].height))
        w.save(os.path.join(folder, 'far.png'))


if __name__ == '__main__':
    main()
