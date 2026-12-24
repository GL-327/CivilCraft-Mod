"""Draws the flat inventory picture of every item whose model is made of boxes.

A box model is for the hands and the head. In the inventory, on the ground, in item frames and on shelves the item shows as a 16x16
picture in the manner of a vanilla icon, the way a trident does. This is the last pass over the models: it reads what the other
tools wrote and draws

    textures/item/icon/<model>.png    the picture
    models/item/icon/<model>.json     the flat model over it

for every model under models/item that an item can show, and for the set heads under models/item/head. Nothing else has to be told.
The item definitions are not files: com.civilcraft.items.Pack makes them when the pack is built, and it sends every display context
but the hands and the head to the picture whenever there is one. So no other tool can undo this, but a model that was changed needs
its picture drawn again. models.py, armor.py and copykit.py do that themselves for what they write (refresh). Run it by hand after
anything else that touches a model, a material or this file:

    python tools/icons.py                 every picture, and removes those whose model is gone. Same bytes every run
    python tools/icons.py --only a,b      only names that contain one of these
    python tools/icons.py --sheet DIR     also draws contact sheets of 100 on the slot grey, beside ten vanilla icons
    python tools/icons.py --dry           writes nothing into the project

How a picture is made. Tools and weapons are not looked at box by box: at this size that gives lumps. icon_shapes.py holds hand drawn
heads, blades, hilts and limbs on vanilla's own grid. The model says which of them comes nearest and which material goes where, and the
tones and the two outlines follow vanilla's. Trinkets have a whole drawing each. Everything else is looked at along one of a few
straight views (VIEWS): a plate from its written side, a lump from the front three quarter. Its textures become paints of five tones and
the boxes only decide which paint a pixel belongs to. When one picture is wrong, first see whether its whole group is. Only then name
it in VIEW_OF, or its word in WORDS.
"""

import argparse
import io
import json
import math
import os
import sys
import zlib

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icon_city  # noqa: E402
import icon_campus  # noqa: E402
import icon_crossing  # noqa: E402,F401
import icon_finds  # noqa: E402
import icon_flight  # noqa: E402,F401
import icon_pyramid  # noqa: E402,F401
import icon_shapes  # noqa: E402
import preview  # noqa: E402
import icon_ranks  # noqa: E402,F401

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'civilcraft')
MODELS = os.path.join(ASSETS, 'models', 'item')
ICON_MODELS = os.path.join(MODELS, 'icon')
ICON_TEXTURES = os.path.join(ASSETS, 'textures', 'item', 'icon')

SIZE = 16           # pixels along each side of a picture, as in the game itself
GRID = 4            # samples along each side of a pixel
LUMA = np.array([0.299, 0.587, 0.114])
LEAST, THIN = 2.1, 1.0      # in pixels: the thinnest a part is drawn and the thinnest a hair is

rot = preview.rot
FACES = preview.FACES


# colours

def shade(rgb, factor):
    """Darker and a little cooler below 1, lighter and a little warmer above it."""
    rgb = np.asarray(rgb, dtype=float)
    if factor <= 1:
        cool = np.array([0.97, 0.97, 1.05]) ** ((1 - factor) * 2)
        return np.clip(rgb * factor * cool, 0, 255)
    return np.clip(rgb + (np.array([255, 252, 240]) - rgb) * (factor - 1), 0, 255)


def luma(rgb):
    return float(np.asarray(rgb, dtype=float) @ LUMA)


class Paint:
    """What a texture becomes in pixel art: five tones from light to dark and two outline tones."""

    def __init__(self, image, lit=False, sheer=False):
        pixels = image.reshape(-1, 4)
        solid = pixels[pixels[:, 3] > 8][:, :3].astype(float)
        if len(solid) == 0:
            solid = np.array([[200.0, 200.0, 210.0]])
        light = solid @ LUMA
        order = np.argsort(light, kind='stable')
        ranked = solid[order]

        def at(low, high):
            a, b = int(low * len(ranked)), max(int(low * len(ranked)) + 1, int(high * len(ranked)))
            return ranked[a:b].mean(axis=0)
        mid = at(0.35, 0.65)
        bright, dim = at(0.75, 0.92), at(0.08, 0.28)
        top = at(0.94, 1.0)
        m = luma(mid)
        # The texture's own tones, pushed apart until each step shows at this size.
        if luma(bright) < m * 1.13 + 9:
            bright = shade(mid, 1.0 + 0.16 + 0.10 * (1 - m / 255))
        if luma(top) < luma(bright) * 1.10 + 9:
            top = shade(bright, 1.38 if m > 40 else 1.22)
        if luma(dim) > m * 0.76:
            dim = shade(mid, 0.70)
        elif luma(dim) < m * 0.45:
            dim = shade(mid, 0.52)
        deep = shade(dim, 0.68)
        self.tones = [top, bright, mid, dim, deep]
        edge = shade(mid, 0.30 if m > 150 else 0.33)
        if luma(edge) < 14:
            edge = edge + (14 - luma(edge))
        self.edge = [shade(edge, 1.10) if luma(edge) > 70 else edge * 1.22, edge]
        self.lit = lit
        self.sheer = sheer
        if lit:
            hot = shade(mid if luma(mid) > luma(bright) else bright, 1.55)
            self.tones = [hot, bright, mid, shade(mid, 0.82), shade(mid, 0.62)]
            self.edge = [shade(mid, 0.50), shade(mid, 0.40)]
        side = image.shape[1]
        lum = image[..., :3] @ LUMA
        lum = np.where(image[..., 3] > 8, lum, light.mean())
        # How far each texel is from the middle tone, smoothed so only patches show and no single specks.
        reach = max(1, side // 16)
        soft = sum(np.roll(np.roll(lum, dy, axis=0), dx, axis=1) for dy in range(-reach, reach + 1) for dx in range(-reach, reach + 1))
        soft = soft / (2 * reach + 1) ** 2
        self.off = (soft - np.median(lum)) / max(14.0, light.std() * 1.6)


class Library:
    """Textures of the project and the client jar, and the paint made from each."""

    def __init__(self, jar=None):
        self.source = preview.Textures(jar)
        self.images = {}
        self.paints = {}

    def image(self, ref):
        if ref not in self.images:
            space, _, path = ref.rpartition(':')
            if space == 'civilcraft':
                file = os.path.join(ASSETS, 'textures', path + '.png')
                image = np.asarray(Image.open(file).convert('RGBA'), dtype=np.float32)
                if os.path.exists(file + '.mcmeta'):
                    image = image[:image.shape[1]]
            else:
                image = self.source.get(ref)
            self.images[ref] = image
        return self.images[ref]

    def paint(self, ref, lit):
        key = (ref, lit)
        if key not in self.paints:
            image = self.image(ref)
            name = ref.rsplit('/', 1)[-1]
            sheer = 'glass' in name and image[..., 3].mean() < 200
            self.paints[key] = Paint(image, lit or name.startswith('energy_'), sheer)
        return self.paints[key]


# boxes to samples

class Shape:
    """The boxes of a model as arrays: a middle, half sizes, axes and what covers each side."""

    def __init__(self, data):
        names = data['textures']
        self.boxes = []
        self.keys = []
        for element in data['elements']:
            lo, hi = np.array(element['from'], dtype=float), np.array(element['to'], dtype=float)
            turn = np.eye(3)
            middle = (lo + hi) / 2
            r = element.get('rotation')
            if r:
                turn = rot(r['axis'], r['angle'])
                origin = np.array(r['origin'], dtype=float)
                middle = turn @ (middle - origin) + origin
            sides = {}
            for face, spec in element['faces'].items():
                ref = spec['texture']
                while ref.startswith('#'):
                    ref = names[ref[1:]]
                key = (ref, bool(element.get('light_emission')))
                if key not in self.keys:
                    self.keys.append(key)
                sides[face] = (self.keys.index(key), spec.get('uv') or [0, 0, 16, 16])
            self.boxes.append((middle, (hi - lo) / 2, turn, sides))
        # Bow strings and fishing lines: a clean line of single pixels, as vanilla draws them.
        self.hairs = [i for i, (_, half, _, _) in enumerate(self.boxes) if sorted(half)[1] <= 0.225 and max(half) >= 2.4]

    def hang(self):
        """Lets the line of a fishing rod and what is on its end hang straight down once the rod is laid corner to corner."""
        top = self.corners()[:, 1].max()
        for i in self.hairs:
            middle, half, turn, _ = self.boxes[i]
            if turn[1, 1] < 0.99 or half[1] < 2.4 or middle[1] + half[1] < top - 6:
                continue
            pivot, foot = middle + (0, half[1], 0), middle[1] - half[1]
            lean = rot('z', 45)
            for k, (m, h, t, sides) in enumerate(self.boxes):
                near = abs(m[0] - middle[0]) < 1.7 and foot - 4.5 < m[1] < foot + 1.2 and max(h[0], h[1]) < 2.2
                if k == i or near:
                    self.boxes[k] = (lean @ (m - pivot) + pivot, h, lean @ t, sides)
            return

    def corners(self, halves=None):
        out = []
        for i, (middle, half, turn, _) in enumerate(self.boxes):
            half = half if halves is None else halves[i]
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        out.append(turn @ (half * (sx, sy, sz)) + middle)
        return np.array(out)


def thickened(shape, view, scale):
    """Half sizes with every box that would be thinner than a clean line on the picture brought up to one. Only the breadth it is seen
    by counts, so a label keeps lying flat on what it is stuck to."""
    halves = []
    for middle, half, turn, _ in shape.boxes:
        half = half.copy()
        across = view @ turn
        seen = np.hypot(across[0], across[1])
        size = 2 * half * seen * scale
        for axis in np.argsort(size)[1:]:
            want = THIN if size[axis] < THIN * 0.45 else LEAST
            if size[axis] < want and seen[axis] > 0.05:
                half[axis] = want / (2 * seen[axis] * scale)
        halves.append(half)
    return halves


def sample(shape, halves, view, scale, shift, side, paints):
    """Looks at the boxes along -Z and says for each sample what is in front: which paint, how near, which way it faces and how
    light the texture is there. See-through paints go in a second set, in front of the solid one."""
    layers = []
    for _ in range(2):
        layers.append({'near': np.full((side, side), -1e9), 'paint': np.full((side, side), -1, dtype=np.int32),
                       'nx': np.zeros((side, side)), 'ny': np.zeros((side, side)), 'off': np.zeros((side, side))})
    for index, (middle, _, turn, sides) in enumerate(shape.boxes):
        if index in shape.hairs:
            continue
        half = halves[index]
        across = view @ turn
        base = view @ (middle - 8.0)
        for face, (key, uv) in sides.items():
            corners, normal = FACES[face]
            n = across @ np.array(normal, dtype=float)
            tl, tr, _, bl = [across @ (half * (np.array(c) * 2 - 1.0)) + base for c in corners]
            to = np.array([scale, -scale, scale])
            p, a, b = tl * to + (shift[0], shift[1], 0), (tr - tl) * to, (bl - tl) * to
            # The corners run clockwise when the side is seen from outside. This also holds for a sheared view, where the normal lies.
            det = a[0] * b[1] - a[1] * b[0]
            if det < 0.3:
                continue
            xs, ys = [p[0], p[0] + a[0], p[0] + b[0], p[0] + a[0] + b[0]], [p[1], p[1] + a[1], p[1] + b[1], p[1] + a[1] + b[1]]
            x0, x1 = max(0, int(math.floor(min(xs)))), min(side, int(math.ceil(max(xs))) + 1)
            y0, y1 = max(0, int(math.floor(min(ys)))), min(side, int(math.ceil(max(ys))) + 1)
            if x0 >= x1 or y0 >= y1:
                continue
            gx, gy = np.arange(x0, x1) + 0.5 - p[0], (np.arange(y0, y1) + 0.5 - p[1])[:, None]
            s = (gx * b[1] - gy * b[0]) / det
            t = (gy * a[0] - gx * a[1]) / det
            inside = (s >= -1e-7) & (s <= 1 + 1e-7) & (t >= -1e-7) & (t <= 1 + 1e-7)
            if not inside.any():
                continue
            paint = paints[key]
            layer = layers[1 if paint.sheer else 0]
            z = p[2] + s * a[2] + t * b[2]
            window = (slice(y0, y1), slice(x0, x1))
            inside &= z > layer['near'][window] + 1e-6
            h, w = paint.off.shape
            u = np.clip(((uv[0] + (uv[2] - uv[0]) * s) / 16 * w).astype(int), 0, w - 1)
            v = np.clip(((uv[1] + (uv[3] - uv[1]) * t) / 16 * h).astype(int), 0, h - 1)
            if not inside.any():
                continue
            layer['near'][window][inside] = z[inside]
            layer['paint'][window][inside] = key
            layer['nx'][window][inside], layer['ny'][window][inside] = n[:2]
            layer['off'][window][inside] = paint.off[v, u][inside]
    return layers


# samples to pixels

def blocks(data, n):
    """The samples of each pixel side by side in the last axis."""
    return data.reshape(n, GRID, n, GRID).transpose(0, 2, 1, 3).reshape(n, n, GRID * GRID)


def moved(data, dy, dx, fill):
    """The grid shifted so each cell holds its neighbour dy down and dx right."""
    out = np.full_like(data, fill)
    n, m = data.shape
    ys, xs = slice(max(0, -dy), n - max(0, dy)), slice(max(0, -dx), m - max(0, dx))
    yt, xt = slice(max(0, dy), n + min(0, dy)), slice(max(0, dx), m + min(0, dx))
    out[ys, xs] = data[yt, xt]
    return out


UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)


def pixels(layers, n, paints):
    """Which pixels are part of the item, and the paint, depth, side and texture tone of each."""
    solid, glass = layers
    sp, gp = blocks(solid['paint'], n), blocks(glass['paint'], n)
    ahead = blocks(glass['near'], n) > blocks(solid['near'], n)
    gp = np.where(ahead, gp, -1)
    on = ((sp >= 0) | (gp >= 0)).mean(axis=2) >= 0.5
    count = len(paints)

    def vote(which):
        best, winner = np.zeros((n, n)), np.full((n, n), -1, dtype=np.int32)
        for key in range(count):
            score = (which == key).sum(axis=2) * (1.5 if paints[key].lit else 1.0)
            better = score > best
            winner[better] = key
            best = np.maximum(best, score)
        return winner
    paint = vote(sp)
    pane = vote(gp)
    solid_share = (sp >= 0).mean(axis=2)
    pane_share = (gp >= 0).mean(axis=2)
    pane = np.where(on & (pane_share >= 0.4), pane, -1)
    paint = np.where(on & ((solid_share >= 0.35) | (pane < 0)), paint, -1)
    show = np.where((paint >= 0), paint, pane)
    out = {'on': on & (show >= 0), 'paint': paint, 'pane': pane}
    mask = np.where((paint >= 0)[..., None], sp == paint[..., None], gp == pane[..., None])
    weight = np.maximum(1, mask.sum(axis=2))
    for name in ('near', 'nx', 'ny', 'off'):
        a, b = blocks(solid[name], n), blocks(glass[name], n)
        value = np.where((paint >= 0)[..., None], a, b)
        out[name] = np.where(mask, value, 0).sum(axis=2) / weight
    return out


def tidy(px, paints):
    """Fills pinholes, drops stray pixels and gives a lone pixel of a dull paint to its neighbours."""
    on, paint, pane = px['on'], px['paint'], px['pane']
    n = on.shape[0]
    around = sum(moved(on, dy, dx, False).astype(int) for dy, dx in (UP, DOWN, LEFT, RIGHT))
    corners = sum(moved(on, dy, dx, False).astype(int) for dy in (-1, 1) for dx in (-1, 1))
    lone = on & (around == 0) & (corners == 0)
    on = on & ~lone
    hole = ~on & (around == 4)
    code = np.where(pane >= 0, (pane + 1) * 1000, 0) + paint + 1
    for y, x in zip(*np.nonzero(hole)):
        source = (y - 1, x)
        for name in px:
            if name != 'on':
                px[name][y, x] = px[name][source]
        code[y, x] = code[source]
    on = on | hole
    for y in range(n):
        for x in range(n):
            if not on[y, x]:
                continue
            near = [code[y + dy, x + dx] for dy, dx in (UP, DOWN, LEFT, RIGHT) if 0 <= y + dy < n and 0 <= x + dx < n and on[y + dy, x + dx]]
            if len(near) < 3 or code[y, x] in near or paints[max(paint[y, x], pane[y, x])].lit:
                continue
            diagonal = [code[y + dy, x + dx] for dy in (-1, 1) for dx in (-1, 1) if 0 <= y + dy < n and 0 <= x + dx < n and on[y + dy, x + dx]]
            if code[y, x] in diagonal:
                continue
            top = max(set(near), key=lambda c: (near.count(c), c))
            if near.count(top) >= 3:
                for dy, dx in (UP, DOWN, LEFT, RIGHT):
                    if 0 <= y + dy < n and 0 <= x + dx < n and on[y + dy, x + dx] and code[y + dy, x + dx] == top:
                        for name in px:
                            if name != 'on':
                                px[name][y, x] = px[name][y + dy, x + dx]
                        code[y, x] = top
                        break
    px['on'] = on
    px['code'] = np.where(on, code, 0)
    return px


def reach(px, dy, dx, gap):
    """How many pixels of the same part lie on this side before it ends. A part that goes on under a nearer one does not end."""
    on, code, near = px['on'], px['code'], px['near']
    n = on.shape[0]
    steps = np.zeros((n, n), dtype=np.int32)
    alive = on.copy()
    for step in range(1, 9):
        there, what = moved(on, dy * step, dx * step, False), moved(code, dy * step, dx * step, 0)
        depth = moved(near, dy * step, dx * step, -1e9)
        same = there & (what == code) & (np.abs(depth - near) < gap)
        over = there & ~same & (depth > near + 0.4)
        steps[alive & over] += 3
        alive = alive & same
        steps[alive] += 1
        if not alive.any():
            break
    return steps


def draw(px, paints, n, flat=True, gap=1.1):
    """The picture: each part in its paint's tones, lit from the top left, with a dark line round the whole."""
    on, code, near = px['on'], px['code'], px['near']
    up, down, left, right = (reach(px, dy, dx, gap) for dy, dx in (UP, DOWN, LEFT, RIGHT))
    lit_side, dark_side = np.minimum(up, left), np.minimum(down, right)
    wide = lit_side + dark_side
    tone = np.full((n, n), 2.0)
    if not flat:
        # The way a side faces sets its tone: tops light, fronts plain, the far side dark.
        tone = (2.25 - 1.15 * np.clip(px['ny'], 0, 1) + 0.9 * np.clip(px['nx'], 0, 1) - 0.35 * np.clip(-px['nx'], 0, 1)
                + 2.0 * np.clip(-px['ny'] - 0.5, 0, 1))
    else:
        tone = tone - 0.6 * np.clip(px['ny'] - px['nx'], -1, 1)
    bright = (lit_side < np.maximum(1, 0.24 * wide)) & (dark_side > 0)
    dark = (dark_side < np.maximum(1, 0.30 * wide)) & ~bright & (lit_side > 0)
    tone = tone - np.where(bright, 1.0, 0) + np.where(dark, 1.0, 0)
    tone = tone - np.clip(px['off'], -1, 1) * 0.75
    # A nearer part above or to the left throws a line of shade on what is under it.
    cast = np.zeros((n, n), dtype=bool)
    for dy, dx in (UP, LEFT):
        cast |= on & moved(on, dy, dx, False) & (moved(near, dy, dx, -1e9) > near + 0.7) & (moved(code, dy, dx, 0) != code)
    tone = tone + np.where(cast, 0.8, 0)
    out = np.zeros((n, n, 4), dtype=np.uint8)
    for y, x in zip(*np.nonzero(on)):
        key, pane = px['paint'][y, x], px['pane'][y, x]
        paint = paints[key if key >= 0 else pane]
        if paint.lit:
            inner = min(lit_side[y, x], dark_side[y, x])
            level = 0 if inner >= 1 else (1 if bright[y, x] or wide[y, x] == 0 else 2)
        else:
            level = int(np.clip(math.floor(tone[y, x] + 0.5), 0, 4))
        colour = paint.tones[level]
        if key >= 0 and pane >= 0:
            over = paints[pane].tones[min(level, 3)]
            colour = colour * 0.58 + over * 0.42
        out[y, x] = (*np.clip(np.round(colour), 0, 255).astype(int), 255)
    for y in range(n):
        for x in range(n):
            if on[y, x]:
                continue
            best = None
            for dy, dx, side in ((1, 0, 0), (0, 1, 0), (0, -1, 1), (-1, 0, 1)):
                if 0 <= y + dy < n and 0 <= x + dx < n and on[y + dy, x + dx]:
                    key = px['paint'][y + dy, x + dx]
                    paint = paints[key if key >= 0 else px['pane'][y + dy, x + dx]]
                    colour = paint.edge[side]
                    if best is None or side > best[0] or (side == best[0] and luma(colour) < luma(best[1])):
                        best = (side, colour)
            if best is not None:
                out[y, x] = (*np.clip(np.round(best[1]), 0, 255).astype(int), 255)
    return out


def strung(out, shape, view, scale, shift, paints, n):
    """Draws the strings and lines over the empty pixels, one pixel wide."""
    for i in shape.hairs:
        middle, half, turn, sides = shape.boxes[i]
        axis = int(np.argmax(half))
        arm = turn[:, axis] * half[axis]
        paint = paints[next(iter(sides.values()))[0]]
        colour = paint.tones[1] if paint.lit else shade(paint.tones[3], 0.62)
        ends = [view @ (middle + sign * arm - 8.0) for sign in (-1, 1)]
        (x0, y0), (x1, y1) = [(e[0] * scale + shift[0] - 0.5, -e[1] * scale + shift[1] - 0.5) for e in ends]
        steps = max(1, int(round(max(abs(x1 - x0), abs(y1 - y0)))))
        for step in range(steps + 1):
            x, y = int(math.floor(x0 + (x1 - x0) * step / steps + 0.5)), int(math.floor(y0 + (y1 - y0) * step / steps + 0.5))
            if 0 <= x < n and 0 <= y < n and out[y, x, 3] == 0:
                out[y, x] = (*np.clip(np.round(colour), 0, 255).astype(int), 255)
    return out


def few(picture, most=16, near=9.0):
    """Merges the closest colours until there are few enough, the commoner of each two staying."""
    solid = picture[..., 3] > 0
    colours, inverse, counts = np.unique(picture[solid][:, :3], axis=0, return_inverse=True, return_counts=True)
    inverse = inverse.reshape(-1)
    colours, counts = colours.astype(float), counts.astype(float)
    alive = np.ones(len(colours), dtype=bool)
    parent = np.arange(len(colours))
    weigh = np.array([1.3, 1.7, 1.0])
    gap = np.sqrt((((colours[:, None] - colours[None]) * weigh) ** 2).sum(axis=2))
    np.fill_diagonal(gap, 1e9)
    while alive.sum() > 1:
        cost = gap.copy()
        cost[~alive] = 1e9
        cost[:, ~alive] = 1e9
        weight = np.minimum(counts[:, None], counts[None]) ** 0.35
        at = np.unravel_index(np.argmin(cost * weight if alive.sum() > most else cost), cost.shape)
        if alive.sum() <= most and cost[at] > near:
            break
        a, b = at
        if counts[a] < counts[b]:
            a, b = b, a
        parent[parent == b] = a
        counts[a] += counts[b]
        alive[b] = False
    picture = picture.copy()
    picture[solid, :3] = colours[parent[inverse]].astype(np.uint8)
    return picture


def lifted(picture, floor):
    """No black: the darkest tones rise to this brightness in the item's own hue and keep their order, the rest hardly move."""
    solid = picture[..., 3] > 0
    colours = picture[solid][:, :3].astype(float)
    light = colours @ LUMA
    rise = np.sqrt(light ** 2 + floor ** 2) - light
    own = (colours * light[:, None]).sum(axis=0) / max(1.0, light.sum())
    hue = 0.55 * own / max(1.0, luma(own)) + 0.45 * np.array([0.93, 0.95, 1.30])
    picture = picture.copy()
    picture[solid, :3] = np.clip(np.round(colours + rise[:, None] * hue / luma(hue)), 0, 255).astype(np.uint8)
    return picture


# one icon

def fitted(shape, view, n):
    """Scale, shift and half sizes that make the item fill the picture with a pixel left for its outline."""
    room = n - 2.0
    halves = None
    scale = 1.0
    for _ in range(3):
        points = (view @ (shape.corners(halves) - 8.0).T).T
        lo, hi = points.min(axis=0), points.max(axis=0)
        scale = room / max(hi[0] - lo[0], hi[1] - lo[1])
        halves = thickened(shape, view, scale)
    points = (view @ (shape.corners(halves) - 8.0).T).T
    lo, hi = points.min(axis=0), points.max(axis=0)
    scale = min(scale, room / max(hi[0] - lo[0], hi[1] - lo[1]))
    shift = [n / 2 - (lo[0] + hi[0]) / 2 * scale, n / 2 + (lo[1] + hi[1]) / 2 * scale]
    return scale, shift, halves


def outlined(out, n):
    """A dark line round what is painted, each pixel of it the dark of the darkest colour it touches."""
    on = out[..., 3] > 0
    ring = out.copy()
    for y in range(n):
        for x in range(n):
            if on[y, x]:
                continue
            near = [out[y + dy, x + dx, :3].astype(float) for dy, dx in (DOWN, RIGHT, LEFT, UP) if 0 <= y + dy < n and 0 <= x + dx < n and on[y + dy, x + dx]]
            if near:
                dark = shade(min(near, key=luma), 0.40)
                ring[y, x] = (*np.clip(np.round(dark + max(0.0, 16 - luma(dark))), 0, 255).astype(int), 255)
    return ring


def head_icon(name, library):
    """A set's head, square from the front like a vanilla helmet: its own face texel by texel with the outer layer over it, the front
    edge of its top as the lit row above and the corners taken off."""
    with open(os.path.join(MODELS, name + '.json'), encoding='utf-8') as f:
        data = json.load(f)
    sheet = library.image(data['textures']['0'])
    out = np.zeros((SIZE, SIZE, 4), dtype=np.uint8)
    for over in (0, 32):
        front, top = sheet[8:16, 8 + over:16 + over], sheet[0:8, 8 + over:16 + over]
        for y in range(9):
            for x in range(8):
                texel = front[y - 1, x] if y else top[7, x]
                if texel[3] > 100 and not (y == 0 and x in (0, 7)):
                    colour = shade(texel[:3], 1.12 if y == 0 else 0.86 if x == 7 else 1.0)
                    out[3 + y, 4 + x] = (*np.clip(np.round(colour), 0, 255).astype(int), 255)
    return few(outlined(out, SIZE), 14)


# held things, put together from hand drawn parts

SHAPES = icon_shapes.shapes()
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon_kinds.json'), encoding='utf-8') as _f:
    KIND_OF = {name: kind for kind, names in json.load(_f).items() for name in names}
ENDINGS = (('_pickaxe', 'PICKAXE'), ('_sword', 'SWORD'), ('_axe', 'TOOL_AXE'), ('_shovel', 'SHOVEL'), ('_hoe', 'HOE'), ('_spear', 'SPEAR'),
           ('_dagger', 'DAGGER'), ('_mace', 'MACE'), ('_staff', 'STAFF'), ('_bow', 'BOW'), ('_rod', 'FISHING_ROD'))


def kind_of(name):
    """What kind of held thing a model is, or None. New items not yet in icon_kinds.json go by how their name ends."""
    return KIND_OF.get(name) or next((kind for end, kind in ENDINGS if name.endswith(end)), None)


class Ramp:
    """The colours of one material in a hand drawn part: four tones and the two outlines, the lit one and the one in shade."""

    def __init__(self, paint):
        top, bright, mid, dim, _ = paint.tones
        m = luma(mid)
        if luma(top) < m + 62:
            top = shade(top, 1 + min(0.75, (m + 62 - luma(top)) / max(1.0, 250 - luma(top))))
        if luma(bright) < m + 24:
            bright = shade(bright, 1 + min(0.5, (m + 24 - luma(bright)) / max(1.0, 250 - luma(bright))))
        self.tones = [top, bright, mid, dim]
        self.edges = [self.at(mid, 20 + 0.24 * m), self.at(mid, 10 + 0.09 * m)]
        self.lit = paint.lit
        if paint.lit:
            self.edges = [self.at(mid, 0.62 * m), self.at(mid, 0.45 * m)]

    @staticmethod
    def at(rgb, light):
        """This colour that dark, and a little richer for it."""
        rgb = np.asarray(rgb, dtype=float)
        m = max(1.0, luma(rgb))
        rich = np.clip(m + (rgb - m) * 1.18, 0, 255)
        return np.clip(rich * light / max(1.0, luma(rich)), 0, 255)


RARE = {'saw', 'crystal', 'lance', 'plain'}      # taken only when nothing else comes near


# What a name says outright decides the shape, wherever its kind has one like it.
WORDS = (('scythe', 'scythe'), ('sickle', 'sickle'), ('rake', 'rake'), ('trident', 'trident'), ('halberd', 'halberd'), ('cleaver', 'cleaver'),
         ('katana', 'sabre'), ('sabre', 'sabre'), ('scimitar', 'sabre'), ('cutlass', 'sabre'), ('rapier', 'thin'), ('foil', 'thin'),
         ('needle', 'needle'), ('greatsword', 'broad'), ('claymore', 'broad'), ('mattock', 'mattock'), ('hatchet', 'hatchet'),
         ('mjolnir', 'hammer'), ('gavel', 'gavel'), ('hammer', 'hammer'), ('mallet', 'hammer'), ('maul', 'maul'), ('glaive', 'glaive'),
         ('harpoon', 'barbed'), ('lance', 'lance'), ('pike', 'pike'), ('fork', 'fork'), ('spade', 'pointed'), ('trowel', 'pointed'),
         ('scoop', 'ladle'), ('ladle', 'ladle'), ('saw', 'saw'), ('lantern', 'lantern'), ('lamp', 'lantern'), ('orb', 'orb'), ('crystal', 'crystal'),
         ('moon', 'crescent'), ('crescent', 'crescent'), ('star', 'star'), ('eye', 'eye'), ('cane', 'cane'), ('crook', 'cane'), ('fan', 'fan'),
         ('ember', 'flame'), ('torch', 'flame'), ('flame', 'flame'), ('claw', 'claw'), ('branch', 'sprig'), ('broad', 'broad'), ('double', 'double'))


def matched(kind, seen, name):
    """The shape of this kind that covers the model's own outline best. Where several do about as well the name picks, always the same
    one, so a shelf of axes is not one axe in many colours."""
    wide = seen.copy()
    for dy, dx in (UP, DOWN, LEFT, RIGHT):
        wide |= moved(seen, dy, dx, False)
    ys, xs = np.mgrid[0:SIZE, 0:SIZE]
    # The head tells tools apart, a sword is all of it.
    care = np.ones((SIZE, SIZE)) if kind in ('SWORD', 'DAGGER', 'BOW', 'FISHING_ROD') else np.where(xs + 15 - ys >= 13, 1.0, 0.0)
    said = [shape for word, shape in WORDS if word in name.split('_') or (len(word) > 5 and word in name)]
    fitting = [shape for shape in SHAPES[kind] if set(said) & set(shape.split('_'))]
    scores = {}
    for shape in fitting or SHAPES[kind]:
        mask = np.zeros((SIZE, SIZE), dtype=bool)
        for x, y in SHAPES[kind][shape]:
            mask[y, x] = True
        both, more, less = ((what * care).sum() for what in (mask & wide, mask & ~wide, wide & ~mask))
        # A shape that covers what is not there is worse than one that leaves a corner out, or every head ends as the roundest.
        scores[shape] = both / (both + 1.1 * more + 0.8 * less) * (0.9 if RARE & set(shape.split('_')) else 1.0)
    best = max(scores.values())
    near = sorted(shape for shape, score in scores.items() if score >= best * 0.93)
    return near[zlib.crc32(name.encode()) % len(near)]


def slots(shape, px, paints):
    """Which paint each letter of the shape takes: what the model has most of in that place."""
    counts = {}
    paint = np.where(px['paint'] >= 0, px['paint'], px['pane'])
    whole = np.bincount(paint[px['on']], minlength=len(paints)).astype(float)
    for (x, y), letter in shape.items():
        tally = counts.setdefault(letter, np.zeros(len(paints)))
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if 0 <= y + dy < SIZE and 0 <= x + dx < SIZE and px['on'][y + dy, x + dx]:
                    tally[paint[y + dy, x + dx]] += 2.0 if dy == dx == 0 else 0.4
    taken = {}
    for letter in 'HSGJL':
        if letter not in counts:
            continue
        tally = counts[letter] + whole * 1e-3
        if letter in 'GJ':
            for other in taken.values():
                tally[other] *= 0.12
        if letter == 'J':
            for key, p in enumerate(paints):
                vivid = max(p.tones[1]) - min(p.tones[1])
                tally[key] = (tally[key] + whole[key] * 0.3) * (3.0 if p.lit else 1.0) * (0.4 + vivid / 120)
        if letter == 'S' and 'H' in taken:
            tally[taken['H']] *= 0.6
        taken[letter] = int(np.argmax(tally))
    return taken


def toned(shape, ramps, line):
    """The picture: outlines light along the top left and dark along the bottom right, a bright edge and three tones inside."""
    out = np.zeros((SIZE, SIZE, 4), dtype=np.uint8)

    def solid(x, y):
        return shape.get((x, y), 'L') != 'L'
    edge = {p for p in shape if solid(*p) and not (solid(p[0] + 1, p[1]) and solid(p[0] - 1, p[1]) and solid(p[0], p[1] + 1) and solid(p[0], p[1] - 1))}

    def run(x, y, dx, dy):
        steps, letter = 0, shape[x, y]
        while (x + dx, y + dy) not in edge and shape.get((x + dx, y + dy)) == letter:
            x, y, steps = x + dx, y + dy, steps + 1
        return steps
    for (x, y), letter in shape.items():
        if letter == 'L':
            colour = line
        elif (x, y) in edge:
            ramp = ramps[letter]
            right, down = not solid(x + 1, y), not solid(x, y + 1)
            left, up = not solid(x - 1, y), not solid(x, y - 1)
            thin = (up and down) or (left and right)
            colour = ramp.edges[1 if (right and down if thin else right or down) else 0]
        else:
            ramp = ramps[letter]
            a, b = min(run(x, y, -1, 0), run(x, y, 0, -1)), min(run(x, y, 1, 0), run(x, y, 0, 1))
            if a + b == 0:
                level = (0 if (x - y) % 5 == 0 else 1) if letter != 'S' else (1 if (x + 2 * y) % 3 else 2)
            elif a == 0:
                level = 0 if letter != 'S' else 1
            elif b == 0:
                level = 3 if a + b > 1 and letter != 'S' else 2
            else:
                level = 1 if a < b else 2
            colour = ramp.tones[level]
        out[y, x] = (*np.clip(np.round(colour), 0, 255).astype(int), 255)
    return out


def trinket(name, library):
    """A small thing with a drawing of its own. Its model is cut from the same drawing, so each letter finds its material behind it."""
    with open(os.path.join(MODELS, name + '.json'), encoding='utf-8') as f:
        shape = Shape(json.load(f))
    paints = [library.paint(ref, lit) for ref, lit in shape.keys]
    halves = [half for _, half, _, _ in shape.boxes]
    shape.hairs = []
    px = pixels(sample(shape, halves, FACE, GRID, [SIZE * GRID / 2] * 2, SIZE * GRID, paints), SIZE, paints)
    chosen = icon_shapes.TRINKETS[name]
    ramps = {letter: Ramp(paints[key]) for letter, key in slots(chosen, px, paints).items()}
    line = ramps['L'].tones[3] if 'L' in ramps else None
    return toned(chosen, ramps, line)


def held(name, kind, library):
    """A tool or weapon: the hand drawn shape nearest to its model, in the colours the model has in those places."""
    with open(os.path.join(MODELS, name + '.json'), encoding='utf-8') as f:
        shape = Shape(json.load(f))
    paints = [library.paint(ref, lit) for ref, lit in shape.keys]
    if kind == 'FISHING_ROD':
        shape.hang()
    view = SLANT
    scale, shift, halves = fitted(shape, view, SIZE)
    px = pixels(sample(shape, halves, view, scale * GRID, [v * GRID for v in shift], SIZE * GRID, paints), SIZE, paints)
    chosen = SHAPES[kind][matched(kind, px['on'], name)]
    keys = slots(chosen, px, paints)
    ramps = {letter: Ramp(paints[key]) for letter, key in keys.items()}
    string = next((paints[next(iter(shape.boxes[i][3].values()))[0]] for i in shape.hairs), None)
    line = shade(string.tones[2], 0.55) if string else np.array([68.0, 68.0, 68.0])
    return toned(chosen, ramps, line)


def icon(name, library, view=None, flat=True):
    """The picture of one model as an RGBA array."""
    if name.startswith('head/') and icon_city.picture(name) is not None:
        return icon_city.picture(name)
    n = SIZE
    if name.startswith('head/'):
        return head_icon(name, library)
    for own in (icon_city, icon_finds, icon_campus):
        if own.picture(name) is not None:
            return own.picture(name)
    if name in icon_shapes.TRINKETS:
        return trinket(name, library)
    if kind_of(name) and view is None:
        return held(name, kind_of(name), library)
    with open(os.path.join(MODELS, name + '.json'), encoding='utf-8') as f:
        data = json.load(f)
    shape = Shape(data)
    paints = [library.paint(ref, lit) for ref, lit in shape.keys]
    if view is None:
        view, flat = best_view(name, data, shape, paints)
    scale, shift, halves = fitted(shape, view, n)
    if flat and abs(view[0, 1]) > 0.5:
        # A slanted item: put its middle line through the middle of the pixels, so both sides come out the same.
        lean = shift[0] - shift[1]
        shift[0] += (round(lean) - lean) / 2
        shift[1] -= (round(lean) - lean) / 2
    layers = sample(shape, halves, view, scale * GRID, [v * GRID for v in shift], n * GRID, paints)
    px = tidy(pixels(layers, n, paints), paints)
    return few(lifted(strung(draw(px, paints, n, flat), shape, view, scale, shift, paints, n), 12))


# The views. A held thing lies corner to corner with its grip at the bottom left. A thing that lies flat is seen from above, an
# upright plate from the front, something slender from the front and tipped over like a vanilla bone or key, and a lump from the
# front three quarter.
SLANT = rot('z', -45)
FACE = rot('y', 180)
BACK = np.eye(3)
SIDE = rot('y', 90)
VIEWS = {'slant': (SLANT, True), 'above': (rot('x', 60) @ FACE, False), 'corner': (rot('x', 28) @ rot('y', 210), False),
         'face': (FACE, True), 'back': (BACK, True), 'side': (SIDE, True), 'far_side': (rot('y', -90), True),
         'tipped': (SLANT @ FACE, True), 'tipped_back': (SLANT @ BACK, True), 'tipped_side': (SLANT @ SIDE, True),
         'longways': (rot('z', 45) @ FACE, True), 'tipped_top': (SLANT @ rot('x', 90) @ FACE, True)}
OTHER = {'face': 'back', 'tipped': 'tipped_back', 'side': 'far_side'}

# Items whose best side is not the one their proportions suggest.
VIEW_OF = {
    'almanac_of_seasons': 'corner', 'borrowed_name': 'corner', 'cracked_bell': 'corner', 'dayb_oil_lamp': 'corner',
    'galecrest_plume': 'tipped_top', 'half_brick': 'corner', 'hollow_brick': 'corner', 'lamp_test': 'corner', 'last_eraser': 'corner',
    'last_reel': 'corner', 'party_wall': 'corner', 'propped_brick': 'corner', 'rubber_crumb': 'corner', 'soul_ash': 'corner',
}


def busy(shape, view, paints):
    """How much there is to see from this side: the number of places where one paint meets another."""
    scale, shift, halves = fitted(shape, view, SIZE)
    px = pixels(sample(shape, halves, view, scale * GRID, [v * GRID for v in shift], SIZE * GRID, paints), SIZE, paints)
    seen = np.where(px['on'], np.maximum(px['paint'], px['pane']), -1)
    return int((seen[1:] != seen[:-1]).sum() + (seen[:, 1:] != seen[:, :-1]).sum())


def best_view(name, data, shape, paints):
    """The view and whether it is square on. A plate is seen from the side its writing is on."""
    if name in VIEW_OF:
        return VIEWS[VIEW_OF[name]]
    view = proportioned(name, data, shape)
    if view in OTHER:
        here, there = busy(shape, VIEWS[view][0], paints), busy(shape, VIEWS[OTHER[view]][0], paints)
        points = shape.corners() @ VIEWS[view][0].T
        lean = np.corrcoef(points[:, 0], points[:, 1])[0, 1] if view == 'face' else 0
        if there > here * 1.35 or lean < -0.6:
            view = OTHER[view]
    return VIEWS[view]


def proportioned(name, data, shape):
    """Which view suits an item of this build."""
    if abs(data['display'].get('gui', {}).get('rotation', [30, 225, 0])[2]) > 20:
        shape.hang() if 'bow' not in name else None
        return 'slant'
    points = shape.corners()
    wide, tall, deep = points.max(axis=0) - points.min(axis=0)
    if name.endswith('_helmet') or 'head' in data['display']:
        return 'corner'
    if tall > 1.9 * max(wide, deep):
        front = 'face' if wide >= deep * 0.8 else 'side'
        if tall < 2.2 * max(wide, deep) or standing(shape, 0 if front == 'face' else 2):
            return front
        return 'tipped' if front == 'face' else 'tipped_side'
    if max(wide, deep) > 1.9 * tall and min(wide, deep) > 0.45 * max(wide, deep):
        return 'above'
    if wide > 2.2 * max(tall, deep):
        return 'longways'
    if deep < 0.5 * min(wide, tall):
        return 'face'
    if wide < 0.5 * min(deep, tall):
        return 'side'
    return 'corner'


def standing(shape, axis):
    """Whether an upright thing has a foot: wider at the bottom than it is for most of its height."""
    points = shape.corners().reshape(len(shape.boxes), 8, 3)
    low, high = points[..., 1].min(), points[..., 1].max()
    widths = []
    for at in np.linspace(low + 0.02 * (high - low), high - 0.02 * (high - low), 24):
        inside = [p for p in points if p[:, 1].min() <= at <= p[:, 1].max()]
        widths.append(max(p[:, axis].max() for p in inside) - min(p[:, axis].min() for p in inside) if inside else 0)
    return max(widths[:4]) > 1.35 * float(np.median(widths))


# everything

BODY = ('_chestplate', '_leggings', '_boots')
# Armour pieces with names of their own. Like every chestplate, leggings and boots they show as dyed leather.
BODY_NAMES = {'garden_heart_overalls', 'hermes_shoes', 'skyglider_cloak', 'understudy_carapace', 'understudy_greaves', 'understudy_treads'}
# Machines that stand in the world as their own item model. They stay boxes everywhere, as a vanilla block does.
BLOCKS = {'laser_drill'}


def drawn_names():
    """The models the pack can show in the inventory (Look.shownModel). Body armour shows as dyed leather there (Look.iconDye), so its
    own box models need no picture. A helmet is its set's head or a hat of its own. Only the mod knows which, so both are drawn."""
    heads = {f[:-5] for f in os.listdir(os.path.join(MODELS, 'head')) if f.endswith('.json')}
    names = []
    for file in os.listdir(MODELS):
        name = file[:-5]
        if not file.endswith('.json') or name.endswith(BODY) or name in BODY_NAMES or name in BLOCKS:
            continue
        with open(os.path.join(MODELS, file), encoding='utf-8') as f:
            if '"elements"' in f.read():
                names.append(name)
    return sorted(names) + sorted('head/' + name for name in heads)


def write(name, picture):
    texture, model = (os.path.join(folder, *(name + end).split('/')) for folder, end in ((ICON_TEXTURES, '.png'), (ICON_MODELS, '.json')))
    for path in (texture, model):
        os.makedirs(os.path.dirname(path), exist_ok=True)
    buffer = io.BytesIO()
    Image.fromarray(picture, 'RGBA').save(buffer, 'PNG', optimize=True)
    text = json.dumps({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'civilcraft:item/icon/' + name}}, indent='\t') + '\n'
    for path, data in ((texture, buffer.getvalue()), (model, text.encode('utf-8'))):
        if os.path.exists(path):
            with open(path, 'rb') as f:
                if f.read() == data:
                    continue
        with open(path, 'wb') as f:
            f.write(data)


def clear_stale(names):
    """Removes the icons of models that are gone."""
    count = 0
    for folder, end in ((ICON_TEXTURES, '.png'), (ICON_MODELS, '.json')):
        for path, _, files in os.walk(folder):
            for file in files:
                name = os.path.relpath(os.path.join(path, file), folder).replace(os.sep, '/')
                if not name.endswith(end) or name[:-len(end)] not in names:
                    os.remove(os.path.join(path, file))
                    count += 1
    return count


VANILLA = ('iron_sword', 'diamond_pickaxe', 'bow', 'netherite_axe', 'fishing_rod', 'mace', 'diamond_helmet', 'clock_00', 'trial_key', 'bucket')


def sheets(pictures, folder, library, scale=5, columns=16, page=134):
    """Contact sheets on the slot grey: ten vanilla icons, then a hundred of ours with their names."""
    from PIL import ImageDraw
    os.makedirs(folder, exist_ok=True)
    vanilla = [(name, Image.fromarray(library.source.get('minecraft:item/' + name).astype(np.uint8), 'RGBA')) for name in VANILLA]
    side, paths = SIZE * scale, []
    for start in range(0, len(pictures), page):
        tiles = vanilla + [(name, Image.fromarray(picture, 'RGBA')) for name, picture in pictures[start:start + page]]
        rows = (len(tiles) + columns - 1) // columns
        board = Image.new('RGBA', (columns * (side + 4), rows * (side + 14)), (139, 139, 139, 255))
        pen = ImageDraw.Draw(board)
        for i, (name, image) in enumerate(tiles):
            x, y = i % columns * (side + 4), i // columns * (side + 14)
            board.alpha_composite(image.resize((side, side), Image.NEAREST), (x, y))
            pen.text((x, y + side), name.replace('head/', 'h/')[:side // 6], fill=(255, 255, 255, 255))
        path = os.path.join(folder, 'icons_%02d.png' % (start // page))
        board.save(path)
        paths.append(path)
    return paths


def refresh(names, say=print):
    """Draws the pictures of these models again. The other tools call it with what they wrote; names that need none are passed over."""
    wanted = sorted(set(names) & set(drawn_names()))
    library = Library()
    for name in wanted:
        write(name, icon(name, library))
    say('%d flat pictures' % len(wanted))


def draw_all(only=None, sheet=None, dry=False, jar=None, say=print):
    library = Library(jar)
    names = drawn_names()
    wanted = [name for name in names if not only or any(part in name for part in only)]
    pictures = []
    for name in wanted:
        picture = icon(name, library)
        pictures.append((name, picture))
        if not dry:
            write(name, picture)
    stale = 0 if dry else clear_stale(set(names))
    say('%d icons, %d stale files removed' % (len(wanted), stale))
    if sheet:
        for path in sheets(pictures, sheet, library):
            say(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--only', help='only names that contain one of these, comma separated')
    parser.add_argument('--sheet', metavar='DIR', help='also draw contact sheets into this folder')
    parser.add_argument('--dry', action='store_true', help='write nothing into the project')
    parser.add_argument('--jar', help='the Minecraft client jar (default: the Loom cache)')
    args = parser.parse_args()
    draw_all(args.only.split(',') if args.only else None, args.sheet, args.dry, args.jar)
