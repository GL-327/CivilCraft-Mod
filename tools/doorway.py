"""The pictures doorways show, made from the photographs DoorPhotosTest takes.

    python tools/doorway.py <folder with door-*.png and door-*.near> [name ...]     writes the sprites, models and item files
    python tools/doorway.py --look <name> out.png                                   draws a doorway from three spots the way the shader does

A sprite is 256 wide and 384 high. The top 256 are the half of the world ahead of somebody who has just stepped through, pressed
flat: what lies in direction (x right, y up, z ahead) is at (x, y). Under it, 128 square, is how near each thing is, 255 / (1 + blocks / 6)
and 0 for the sky. The corners of the picture hold no picture: they carry the marks the shader knows a doorway by
(assets/minecraft/shaders/core/item.vsh). Without the shader a doorway still shows the picture.
"""

import glob
import json
import os
import re
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'civilcraft')
SIZE, HALF = 256, 128
FACES = 'frlud'


def ways(n):
    """The direction of each texel of an n by n half sphere: right, up and ahead."""
    c = ((np.arange(n) + 0.5) / n - 0.5) / 0.49
    x, y = np.meshgrid(c, -c)
    flat = np.hypot(x, y)
    k = np.where(flat > 0.9995, 0.9995 / np.maximum(flat, 1e-6), 1.0)
    x, y = x * k, y * k
    return x, y, np.sqrt(np.maximum(0.0, 1 - x * x - y * y))


def flatten(shots):
    """One flat half sphere from the five square photographs ahead, right, left, up and down, four samples a texel."""
    n = SIZE * 2
    x, y, z = ways(n)
    ax, ay = np.abs(x), np.abs(y)
    out = np.zeros((n, n, 3), np.float32)
    ahead = (z >= ax) & (z >= ay)
    side = ~ahead & (ax >= ay)
    for face, mask, u, v in (('f', ahead, x / np.maximum(z, 1e-6), y / np.maximum(z, 1e-6)), ('r', side & (x > 0), -z / np.maximum(ax, 1e-6), y / np.maximum(ax, 1e-6)),
                             ('l', side & (x <= 0), z / np.maximum(ax, 1e-6), y / np.maximum(ax, 1e-6)), ('u', ~ahead & ~side & (y > 0), x / np.maximum(ay, 1e-6), -z / np.maximum(ay, 1e-6)),
                             ('d', ~ahead & ~side & (y <= 0), x / np.maximum(ay, 1e-6), z / np.maximum(ay, 1e-6))):
        shot = shots[face]
        h, w = shot.shape[:2]
        px = np.clip(((u * 0.5 + 0.5) * w).astype(int), 0, w - 1)
        py = np.clip(((0.5 - v * 0.5) * h).astype(int), 0, h - 1)
        out[mask] = shot[py[mask], px[mask]]
    return out.reshape(SIZE, 2, SIZE, 2, 3).mean((1, 3))


def exposed(picture):
    """The picture as eyes that have got used to the dark would see it. One that is bright enough stays as it is."""
    light = picture / 255
    bright = max(float(np.percentile(light @ np.array([0.2126, 0.7152, 0.0722], np.float32), 95)), 0.02)
    return picture if bright >= 0.36 else 255 * light ** max(0.45, np.log(0.36) / np.log(bright))


def heard(picture, near):
    """The picture of Unlit, where no light works and the ground is drawn by what it hears: rings of one shout over what they run across."""
    near = np.asarray(Image.fromarray(near).resize((SIZE, SIZE), Image.BILINEAR), np.float32)
    far = 6 * (255 / np.maximum(near, 1) - 1)
    rings = sum(np.exp(-((far - r) / (0.1 + r * 0.035)) ** 2) for r in (2.1, 3, 4.3, 6, 8.5, 12, 17, 24, 34))
    out = picture * np.array([0.10, 0.13, 0.22]) + (rings / (1 + far / 26))[..., None] * np.array([168, 184, 216])
    return np.where(near[..., None] > 3, out, 0).astype(np.float32)


def sprite(picture, near):
    im = np.zeros((SIZE + HALF, SIZE, 3), np.uint8)
    im[:SIZE] = np.clip(picture, 0, 255)
    im[SIZE:, :HALF] = near[..., None]
    for corner in range(4):
        x0, y0 = (corner & 1) * (SIZE - 8), (corner >> 1) * (SIZE - 8)
        im[y0:y0 + 8, x0:x0 + 8] = (211, 37, 40 + corner)
        x1, y1 = (corner & 1) * (SIZE - 3), (corner >> 1) * (SIZE - 3)
        im[y1:y1 + 3, x1:x1 + 3] = (211, 37, 44 + corner)
    return Image.fromarray(im)


def write(name, image):
    """The sprite with a model for a doorway with corners and one for a round one."""
    folder = os.path.join(ASSETS, 'textures', 'item', 'door')
    os.makedirs(folder, exist_ok=True)
    image.save(os.path.join(folder, name + '.png'), optimize=True)
    for tail, inset in (('', 4.5), ('_round', 1.5)):
        u = [inset * 16 / SIZE, inset * 16 / (SIZE + HALF), (SIZE - inset) * 16 / SIZE, (SIZE - inset) * 16 / (SIZE + HALF)]
        model = {'textures': {'0': 'civilcraft:item/door/' + name, 'particle': 'civilcraft:item/door/' + name}, 'elements': [
            {'from': [0, 0, 8], 'to': [16, 16, 8], 'shade': False, 'faces': {'south': {'uv': [round(q, 5) for q in u], 'texture': '#0', 'tintindex': 0}}}]}
        item = {'model': {'type': 'minecraft:model', 'model': 'civilcraft:item/door/' + name + tail, 'tints': [{'type': 'minecraft:custom_model_data', 'index': 0, 'default': 16777215}]}}
        for kind, data in (('models/item/door', model), ('items/door', item)):
            path = os.path.join(ASSETS, *kind.split('/'), name + tail + '.json')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(data, f, indent=1)
                f.write('\n')


def unknown():
    """For a copy nobody has photographed: a throat of rings that goes down into the dark."""
    x, y, z = ways(SIZE)
    a = np.arctan2(y, x)
    depth = 1 / np.maximum(0.06, np.hypot(x, y))
    ring = 0.5 + 0.5 * np.sin(depth * 5 + a * 3)
    rib = 0.5 + 0.5 * np.sin(a * 11 + depth * 1.4)
    light = np.clip(np.hypot(x, y) * 1.1, 0, 1) ** 1.3 * (0.35 + 0.45 * ring + 0.2 * rib)
    rng = np.random.default_rng(5)
    stars = (rng.random((SIZE, SIZE)) > 0.992) * (1 - np.hypot(x, y)) * 200
    picture = np.stack([light * 120 + 14 + stars, light * 132 + 14 + stars, light * 168 + 26 + stars], -1)
    c = np.hypot(*ways(HALF)[:2])
    near = np.clip(255 / (1 + (3.2 / np.maximum(c, 0.05)) / 6), 1, 255).astype(np.uint8)
    write('unknown', sprite(picture, near))


def make(folder, only):
    found = {}
    for path in sorted(glob.glob(os.path.join(folder, '*door-*.png'))):
        m = re.search(r'door-(.+)-([frlud])(?:_\d+)?\.png$', os.path.basename(path))
        if m:
            found.setdefault(m.group(1), {})[m.group(2)] = path
    for name, faces in sorted(found.items()):
        if only and name not in only:
            continue
        if len(faces) < 5:
            print(name, 'lacks', set(FACES) - set(faces))
            continue
        shots = {f: np.asarray(Image.open(p).convert('RGB'), np.float32) for f, p in faces.items()}
        near = np.frombuffer(open(os.path.join(folder, 'door-%s.near' % name), 'rb').read(), np.uint8).reshape(HALF, HALF)
        picture = exposed(flatten(shots))
        write(name, sprite(heard(picture, near) if name == 'copy_f10' else picture, near))
        print(name)


# the shader over again, to look at a doorway without the game

def look(name, eyes, wide=5.0, high=6.0, px=420):
    """A doorway wide by high seen by eyes, each (across, up, back) in blocks from the middle of its foot."""
    im = np.asarray(Image.open(os.path.join(ASSETS, 'textures', 'item', 'door', name + '.png')).convert('RGB'), np.float32)
    picture, near = im[:SIZE], im[SIZE:, :HALF, 0] / 255
    out = []
    for ex, ey, ez in eyes:
        gx, gy = np.meshgrid((np.arange(px) + 0.5) / px - 0.5, 0.5 - (np.arange(int(px * high / wide)) + 0.5) / (px * high / wide))
        px_, py_ = gx * wide, gy * high + high / 2
        d = np.stack([px_ - ex, py_ - ey, np.full_like(px_, ez)], -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        p = np.stack([px_, py_ - 1.62, np.zeros_like(px_)], -1)

        def reach(w):
            i = np.clip((0.5 + 0.49 * w[..., 0]) * HALF, 0, HALF - 1).astype(int)
            j = np.clip((0.5 - 0.49 * w[..., 1]) * HALF, 0, HALF - 1).astype(int)
            v = near[j, i]
            return np.where(v < 0.002, 1e6, 6 * (1 / np.maximum(v, 0.002) - 1))
        steps, before = 44, 0.0
        meets, done = d.copy(), np.zeros(px_.shape, bool)
        for i in range(1, steps):
            at = 3.0 * (steps / (steps - i) - 1)
            q = p + d * at
            r = np.linalg.norm(q, axis=-1)
            past = r - reach(q / r[..., None])
            hit = ~done & (past > 0) & (past < 0.6 + (at - before) * 1.6)
            if hit.any():
                a, b = np.full(px_.shape, before), np.full(px_.shape, at)
                for _ in range(5):
                    m = (a + b) / 2
                    q = p + d * m[..., None]
                    r = np.linalg.norm(q, axis=-1)
                    over = r > reach(q / r[..., None])
                    b, a = np.where(over, m, b), np.where(over, a, m)
                q = p + d * b[..., None]
                meets[hit] = (q / np.linalg.norm(q, axis=-1, keepdims=True))[hit]
                done |= hit
            before = at
        i = np.clip((0.5 + 0.49 * meets[..., 0]) * SIZE, 0, SIZE - 1).astype(int)
        j = np.clip((0.5 - 0.49 * meets[..., 1]) * SIZE, 0, SIZE - 1).astype(int)
        out.append(picture[j, i])
    sheet = np.concatenate([np.pad(o, ((6, 6), (6, 6), (0, 0)), constant_values=20) for o in out], 1)
    return Image.fromarray(sheet.astype(np.uint8))


def main():
    if sys.argv[1] == '--unknown':
        unknown()
    elif sys.argv[1] == '--look':
        look(sys.argv[2], [(0, 1.62, 5), (-4, 1.62, 4), (4, 1.62, 3), (0, 1.62, 1.5)]).save(sys.argv[3])
    else:
        make(sys.argv[1], sys.argv[2:])


if __name__ == '__main__':
    main()
