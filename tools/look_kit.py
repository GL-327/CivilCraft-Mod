"""The shared half of the optional look pack: colour ramps, a model builder that paints its own texture, the writers and a renderer.

A held item is drawn the way a pixel artist draws a sprite, but upright and with a second drawing for the thickness. relief() turns
the two into boxes: every cell of the drawing is one unit of the model, as one pixel of a vanilla sprite is, and the cells of one
thickness are joined into as few boxes as possible. Bevels, collars and guards are steps in the second drawing. Round and leaning
things (strings, gems, bow limbs) are added with box().

Models are upright. The game's own sprites lie on the diagonal, so a hold here is the vanilla one with 45 degrees taken off its last
turn: 'item/handheld' turns 0, -90, 55 and an upright model turns 0, -90, 10 and lands in the same place.
"""

import hashlib
import io
import json
import math
import os
import random
import zipfile

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, 'look')
MC = os.path.join(PACK, 'assets', 'minecraft')
LOOM = os.path.join(os.path.expanduser('~'), '.gradle', 'caches', 'fabric-loom', '26.4', 'minecraft-client.jar')
WRITTEN = set()
_jar = []


def jar():
    if not _jar:
        _jar.append(zipfile.ZipFile(LOOM))
    return _jar[0]


def vanilla(path):
    """A texture of the game, only ever looked at: for its average colour and to put beside ours on a sheet."""
    return Image.open(io.BytesIO(jar().read('assets/minecraft/textures/%s.png' % path))).convert('RGBA')


def rng(*key):
    return random.Random(int(hashlib.md5('|'.join(map(str, key)).encode()).hexdigest()[:12], 16))


def rgb(v):
    if isinstance(v, (tuple, list)):
        return tuple(int(c) for c in v[:3])
    v = v.lstrip('#')
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def mixed(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(rgb(a), rgb(b)))


def times(c, k):
    return tuple(max(0, min(255, int(round(v * k)))) for v in rgb(c))


# colours, eight tones from light to dark

RAMPS = {
    'wooden': 'a98342 977230 846424 6d5120 574119 443213 32240e 20180a',
    'stone': 'c0beba a4a19d 8b8988 757474 616162 4c4c4e 363638 212124',
    'copper': 'ffdace fcab95 ee8c72 d66d48 b35637 8a3e25 632d1c 421c11',
    'iron': 'ffffff e2e3e3 cbcccd aaabac 828384 5e5f61 424345 1e1e20',
    'golden': 'fffbd0 fdf678 f6dc4b e9b115 cc8a12 9d6a15 6c4c13 3f2e0e',
    'diamond': 'd0fff7 86f8e5 40e9ce 2bc7ac 1f9d88 176e60 0f463c 082520',
    'netherite': '9a8e98 7f747e 675e67 544a53 44393f 372b33 2a1c23 1a0d11',
    'stick': 'a17b35 8c6a29 785a21 664c1c 554017 443211 33250d 251b09',
    'char': '8a5a57 764745 623735 513033 41292c 332023 27161a 1a0d10',
    'leather': 'd17a4c ba5f34 a34b22 8a3f1d 712f13 58220c 411805 2b0f03',
    'cord': 'efe4c4 d8caa2 bcac82 9c8c66 7c6d4d 5e5238 433a27 2b2518',
    'dark': '6b6b70 58585d 47474c 38383d 2b2b30 212126 17171b 0e0e11',
    'red': 'ff9c86 f0553f d2302a a91f22 80161c 5d1017 3f0a10 29060a',
    'patina': 'a9e3c8 7fcaac 5fae92 4a9079 3b7462 2d5b4d 204239 152c26',
    'white': 'ffffff f3f4f6 e3e6ea cfd3d8 b2b7bf 9096a0 6c727c 4a4f58',
    'oak': 'd9a55b c4924c b5733a 90581f 6d4218 4d2e11 36200b 1f1206',
    'cork': 'dcb184 c89a6b b08355 936a42 755233 583c25 3d2919 27190e',
    'string': 'ffffff e9e9e9 cfcfcf aeaeae 8a8a8a 696969 4b4b4b 303030',
}
RAMPS = {k: [rgb(c) for c in v.split()] for k, v in RAMPS.items()}
SHORES = {'x': rgb('7fcaac'), 'y': rgb('4a9079')}    # the two verdigris tones a copper drawing may use


def legend(main, handle='stick', accent='leather', **more):
    """What the characters of a drawing mean: 0 to 7 the metal, a to h the handle, A to H the binding, light to dark."""
    out = {}
    for keys, name in (('01234567', main), ('abcdefgh', handle), ('ABCDEFGH', accent)):
        for key, colour in zip(keys, RAMPS[name]):
            out[key] = colour
    out.update(SHORES)
    out.update({k: rgb(v) for k, v in more.items()})
    return out


THICK = dict(zip('0123456789', (0.3, 0.5, 0.8, 1.2, 1.6, 2.0, 2.4, 2.8, 3.4, 4.0)))


def lines(art):
    return art.strip('\n').split('\n') if isinstance(art, str) else list(art)


# texture sheet of one model

class Sheet:
    def __init__(self):
        self.tiles, self.known = [], {}

    def add(self, rows):
        """rows: a list of rows of colours (None is clear). The number of the tile, the same one for the same pixels."""
        key = tuple(tuple(r) for r in rows)
        if key not in self.known:
            self.known[key] = len(self.tiles)
            self.tiles.append(rows)
        return self.known[key]

    def pack(self):
        """Shelves, tallest first, with a one pixel rim of repeated colour round every tile."""
        order = sorted(range(len(self.tiles)), key=lambda i: (-len(self.tiles[i]), -len(self.tiles[i][0])))
        for size in (16, 32, 64, 128):
            at, x, y, shelf = {}, 0, 0, 0
            for i in order:
                h, w = len(self.tiles[i]) + 2, len(self.tiles[i][0]) + 2
                if x + w > size:
                    x, y, shelf = 0, y + shelf, 0
                if y + h > size or w > size:
                    break
                at[i] = (x + 1, y + 1)
                x, shelf = x + w, max(shelf, h)
            else:
                break
        else:
            raise ValueError('too much paint for one texture')
        image = np.zeros((size, size, 4), dtype=np.uint8)
        for i, (x, y) in at.items():
            rows = self.tiles[i]
            h, w = len(rows), len(rows[0])
            for dy in range(-1, h + 1):
                for dx in range(-1, w + 1):
                    c = rows[min(h - 1, max(0, dy))][min(w - 1, max(0, dx))]
                    if c is not None:
                        image[y + dy, x + dx] = tuple(c[:3]) + (c[3] if len(c) > 3 else 255,)
        return image, at, size


SIDES = {'up': 1.05, 'west': 1.0, 'east': 0.88, 'down': 0.76, 'south': 1.0, 'north': 1.0}


class Model:
    def __init__(self, name):
        self.name, self.sheet, self.elements, self.display = name, Sheet(), [], {}

    # drawn parts

    def relief(self, art, depth, key, x0=None, top=16.0, cx=8.0, zc=8.0, plane='xy', px=1.0):
        """Boxes from a drawing and its thickness drawing. The left edge is x0, or the drawing is centred on cx. top is the height of
        its upper edge. plane 'zy' turns it a quarter so the flat faces along x, as the blade of a hoe does."""
        art, depth = lines(art), lines(depth) if '\n' in depth or len(depth) > 1 else depth
        h, w = len(art), max(len(r) for r in art)
        art = [r.ljust(w, '.') for r in art]
        if isinstance(depth, str):
            depth = [''.join('.' if c == '.' else depth for c in r) for r in art]
        depth = [r.ljust(w, '.') for r in depth]
        if len(depth) != h:
            raise ValueError('%s: %d rows drawn, %d thick' % (self.name, h, len(depth)))
        if x0 is None:
            x0 = cx - w * px / 2
        cell, thick = {}, {}
        for r in range(h):
            for c in range(w):
                if art[r][c] != '.':
                    if art[r][c] not in key:
                        raise ValueError('%s: %r is not a colour' % (self.name, art[r][c]))
                    if depth[r][c] not in THICK:
                        raise ValueError('%s: no thickness at row %d column %d' % (self.name, r, c))
                    cell[c, r] = key[art[r][c]]
                    thick[c, r] = THICK[depth[r][c]]
        face = self.sheet.add([[cell.get((c, r)) for c in range(w)] for r in range(h)])
        open_runs, boxes = {}, []
        for r in range(h + 1):
            runs, c = {}, 0
            while c < w and r < h:
                if (c, r) in thick:
                    a = c
                    while (c + 1, r) in thick and thick[c + 1, r] == thick[a, r]:
                        c += 1
                    runs[a, c + 1, thick[a, r]] = r
                c += 1
            for run in list(open_runs):
                if run not in runs:
                    boxes.append((run[0], open_runs.pop(run), run[1], r, run[2]))
            for run in runs:
                open_runs.setdefault(run, r)
        for c0, r0, c1, r1, t in boxes:
            faces = {'south': (face, c0, r0, c1, r1), 'north': (face, c1, r0, c0, r1)}
            deep = max(1, int(round(t)))

            def strip(cells, side, across):
                """The colours along an edge, over the thickness. A thick edge is a little darker towards the two flats."""
                out = []
                for q in cells:
                    row = []
                    for i in range(deep):
                        rim = 0.93 if deep >= 2 and i in (0, deep - 1) else 1.0
                        row.append(times(cell[q], SIDES[side] * rim))
                    out.append(row)
                if across:
                    out = [list(r) for r in zip(*out)]
                return self.sheet.add(out), 0, 0, len(out[0]), len(out)

            for side, cells, beyond, across in (
                    ('east', [(c1 - 1, r) for r in range(r0, r1)], (1, 0), False), ('west', [(c0, r) for r in range(r0, r1)], (-1, 0), False),
                    ('up', [(c, r0) for c in range(c0, c1)], (0, -1), True), ('down', [(c, r1 - 1) for c in range(c0, c1)], (0, 1), True)):
                if not all(thick.get((q[0] + beyond[0], q[1] + beyond[1]), 0) >= t for q in cells):
                    faces[side] = strip(cells, side, across)
            lo = [x0 + c0 * px, top - r1 * px, zc - t / 2]
            hi = [x0 + c1 * px, top - r0 * px, zc + t / 2]
            if plane == 'zy':
                # A quarter turn about the upright through the middle of the model: x goes to -z and z to x.
                lo, hi = [8 + lo[2] - 8, lo[1], 16 - hi[0]], [8 + hi[2] - 8, hi[1], 16 - lo[0]]
                turned = {}
                for a, b in (('south', 'east'), ('north', 'west'), ('east', 'north'), ('west', 'south')):
                    if a in faces:
                        turned[b] = faces[a]
                for side in ('up', 'down'):
                    if side in faces:
                        tile, _, _, tw, th = faces[side]
                        rows = [list(r) for r in zip(*self.sheet.tiles[tile])][::-1]
                        turned[side] = (self.sheet.add(rows), 0, 0, th, tw)
                faces = turned
            self.elements.append({'from': lo, 'to': hi, 'faces': faces, 'turn': None})
        return self

    # plain boxes

    def box(self, x0, y0, z0, x1, y1, z1, paint, tone=2, turn=None, glow=False, skip=()):
        """A box. paint is a ramp name, a colour, or a function (side, wide, high) that gives rows of colours."""
        lo, hi = [min(x0, x1), min(y0, y1), min(z0, z1)], [max(x0, x1), max(y0, y1), max(z0, z1)]
        dx, dy, dz = (hi[i] - lo[i] for i in range(3))
        faces = {}
        for side, (w, h) in {'north': (dx, dy), 'south': (dx, dy), 'east': (dz, dy), 'west': (dz, dy), 'up': (dx, dz), 'down': (dx, dz)}.items():
            if side in skip:
                continue
            tw, th = max(1, int(round(w))), max(1, int(round(h)))
            if callable(paint):
                rows = paint(side, tw, th)
            elif isinstance(paint, str) and paint in RAMPS:
                rows = plain(RAMPS[paint], tone)(side, tw, th)
            else:
                rows = [[times(paint, SIDES[side])] * tw for _ in range(th)]
            faces[side] = (self.sheet.add(rows), 0, 0, len(rows[0]), len(rows))
        element = {'from': lo, 'to': hi, 'faces': faces, 'turn': turn}
        if glow:
            element['glow'] = True
        self.elements.append(element)
        return self

    def rbox(self, cx, cy, cz, sx, sy, sz, paint, axis='z', angle=0.0, **more):
        turn = (axis, round(angle, 3), (cx, cy, cz)) if abs(angle) > 0.01 else None
        return self.box(cx - sx / 2, cy - sy / 2, cz - sz / 2, cx + sx / 2, cy + sy / 2, cz + sz / 2, paint, turn=turn, **more)

    def rod(self, y0, y1, width, paint, cx=8.0, zc=8.0, deep=None, **more):
        deep = width if deep is None else deep
        return self.box(cx - width / 2, y0, zc - deep / 2, cx + width / 2, y1, zc + deep / 2, paint, **more)

    def beam(self, x0, y0, x1, y1, width, deep, paint, zc=8.0, over=0.0, **more):
        """A bar from one point to another in the flat of the item."""
        long = math.hypot(x1 - x0, y1 - y0) + over * 2
        angle = math.degrees(math.atan2(y1 - y0, x1 - x0)) - 90
        angle = (angle + 90) % 180 - 90
        return self.rbox((x0 + x1) / 2, (y0 + y1) / 2, zc, width, long, deep, paint, 'z', angle, **more)

    def stud(self, x, y, thick, paint, size=0.8, tone=1):
        """A rivet that goes through and shows on both flats."""
        return self.box(x - size / 2, y - size / 2, 8 - thick / 2, x + size / 2, y + size / 2, 8 + thick / 2, paint, tone=tone)

    def gem(self, cx, cy, size, deep, paint, zc=8.0, tone=2, **more):
        return self.rbox(cx, cy, zc, size, size, deep, paint, 'z', 45, tone=tone, **more)

    # out

    def finish(self):
        self.image, at, self.size = self.sheet.pack()
        rows = []
        k = 16 / self.size
        for e in self.elements:
            for v in e['from'] + e['to']:
                if v < -16 or v > 32:
                    raise ValueError('%s leaves the -16 to 32 range: %s %s' % (self.name, e['from'], e['to']))
            faces = {}
            for side, (tile, u0, v0, u1, v1) in e['faces'].items():
                x, y = at[tile]
                faces[side] = {'uv': [round((x + u0) * k, 4), round((y + v0) * k, 4), round((x + u1) * k, 4), round((y + v1) * k, 4)], 'texture': '#0'}
            row = {'from': [round(v, 3) for v in e['from']], 'to': [round(v, 3) for v in e['to']]}
            if e['turn']:
                axis, angle, origin = e['turn']
                row['rotation'] = {'origin': [round(v, 3) for v in origin], 'axis': axis, 'angle': angle}
            if e.get('glow'):
                row['light_emission'] = 12
            row['faces'] = faces
            rows.append(row)
        ref = 'minecraft:item/look/' + self.name
        self.data = {'textures': {'0': ref, 'particle': ref}, 'elements': rows, 'display': self.display}
        return self

    def write(self):
        self.finish()
        save_png(self.image, 'textures/item/look/%s.png' % self.name)
        d = self.data
        body = ',\n'.join('\t\t' + json.dumps(e) for e in d['elements'])
        text = '{\n\t"textures": %s,\n\t"elements": [\n%s\n\t],\n\t"display": {\n%s\n\t}\n}\n' % (
            json.dumps(d['textures']), body, ',\n'.join('\t\t"%s": %s' % (k, json.dumps(v)) for k, v in d['display'].items()))
        save_text(text, 'models/item/look/%s.json' % self.name)
        return self


def plain(ramp, tone=2):
    """One colour with a lit upper left rim and a dark lower right one, a shade lighter on top and darker below."""
    def paint(side, w, h):
        base = tone + {'up': -1, 'down': 2, 'east': 1}.get(side, 0)
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                t = base
                if w >= 3 and h >= 3:
                    t += -1 if (x == 0 or y == 0) and x < w - 1 and y < h - 1 else 1 if x == w - 1 or y == h - 1 else 0
                elif max(w, h) >= 3:
                    along = y if h > w else x
                    t += -1 if along == 0 else 1 if along == max(w, h) - 1 else 0
                row.append(ramp[max(0, min(7, t))])
            out.append(row)
        return out
    return paint


def grain(ramp, tone=2, seed='', knots=0.06):
    """Wood with the grain along the longer side."""
    def paint(side, w, h):
        r = rng('grain', seed, side, w, h)
        flip = w > h
        a, b = (h, w) if flip else (w, h)
        base = tone + {'up': 1, 'down': 2, 'east': 1}.get(side, 0)
        rows = [[0] * a for _ in range(b)]
        for x in range(a):
            y, t = 0, base + (x + 1) * 2 // (a + 1)
            while y < b:
                n = r.choice((1, 2, 2, 3, 4))
                k = max(0, min(7, t + r.choice((-1, 0, 0, 1))))
                for i in range(y, min(b, y + n)):
                    rows[i][x] = mixed(ramp[min(7, t)], ramp[k], 0.6)
                y += n
        if r.random() < knots * a * b and b > 4:
            rows[r.randrange(1, b - 1)][r.randrange(a)] = ramp[min(7, base + 3)]
        return [list(q) for q in zip(*rows)] if flip else rows
    return paint


def wound(ramp, tone=2, pitch=2, lean=1):
    """Cord or leather wound round: slanting turns with a dark line between them."""
    def paint(side, w, h):
        out = []
        for y in range(h):
            row = []
            for x in range(w):
                k = (y + (x * lean if side in ('north', 'south', 'east', 'west') else 0)) % (pitch + 1)
                t = tone + (2 if k == pitch else 0 if k else -1) + (1 if side in ('east', 'down') else 0)
                row.append(ramp[max(0, min(7, t))])
            out.append(row)
        return out
    return paint


# holds

def hands(third, first, third_left=None, first_left=None):
    """The four hand transforms. Each is (turn, shift, size). The game negates the Y and Z turns of what is written for a left hand."""
    out = {}
    for key, right, left in (('thirdperson_', third, third_left), ('firstperson_', first, first_left)):
        turn, shift, size = right
        size = [size] * 3 if isinstance(size, (int, float)) else list(size)
        out[key + 'righthand'] = {'rotation': list(turn), 'translation': list(shift), 'scale': size}
        out[key + 'lefthand'] = {'rotation': list(left) if left else [turn[0], -turn[1], -turn[2]], 'translation': list(shift), 'scale': size}
    return out


HANDHELD = hands(((0, -90, 10), (0, 4.0, 0.5), 0.85), ((0, -90, -20), (1.13, 3.2, 1.13), 0.68))
SPEAR = hands(((5, 270, 5), (0, 2, 2), 0.85), ((-20, 90, 10), (3.13, 2.0, 0.13), 0.68))
BOW = hands(((-80, 260, -85), (-1, -2, 2.5), 0.9), ((0, -90, -20), (1.13, 3.2, 1.13), 0.68), (-80, -280, 85))
CROSSBOW = hands(((-90, 0, -15), (2, 0.1, -3), 0.9), ((-90, 0, -10), (1.13, 3.2, 1.13), 0.68), (-90, 0, -15), (-90, 0, -10))
ROD = hands(((0, 90, 10), (0, 4.0, 2.5), 0.85), ((0, 90, -20), (0, 1.6, 0.8), 0.68))


# writing

def _path(rel):
    path = os.path.join(MC, *rel.split('/'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    WRITTEN.add(os.path.normpath(path))
    return path


def save_text(text, rel):
    with open(_path(rel), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def save_json(data, rel):
    save_text(json.dumps(data, indent=2) + '\n', rel)


def save_png(image, rel):
    if isinstance(image, np.ndarray):
        image = Image.fromarray(image, 'RGBA')
    image.save(_path(rel), optimize=True)


def model_ref(name):
    return {'type': 'minecraft:model', 'model': 'minecraft:item/look/' + name}


FLAT = ['gui', 'ground', 'fixed', 'on_shelf']


def item_definition(item, held):
    """The item's own definition for the flat places and the 3D model for the hands. held is a model name or a whole model tree. Whatever
    else the vanilla definition says (the way a spear swaps in the hand) is kept."""
    data = json.loads(jar().read('assets/minecraft/items/%s.json' % item))
    flat = data['model']
    if flat.get('property') == 'minecraft:display_context':
        flat = flat['cases'][0]['model']
    data['model'] = {'type': 'minecraft:select', 'property': 'minecraft:display_context', 'cases': [{'when': FLAT, 'model': flat}],
                     'fallback': model_ref(held) if isinstance(held, str) else held}
    save_json(data, 'items/%s.json' % item)


def swapped(tree, names):
    """A vanilla definition's tree with its models replaced: names maps the vanilla model to one of ours."""
    if isinstance(tree, dict):
        if tree.get('type') == 'minecraft:model':
            return dict(tree, model='minecraft:item/look/' + names[tree['model'].split('/')[-1]])
        return {k: swapped(v, names) for k, v in tree.items()}
    if isinstance(tree, list):
        return [swapped(v, names) for v in tree]
    return tree


def vanilla_tree(item):
    return json.loads(jar().read('assets/minecraft/items/%s.json' % item))['model']


# looking at it

def rot(axis, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    if axis == 'x':
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'y':
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def turn3(r):
    return rot('x', r[0]) @ rot('y', r[1]) @ rot('z', r[2])


CORNERS = {
    'north': ([(1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)], (0, 0, -1)), 'south': ([(0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)], (0, 0, 1)),
    'east': ([(1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)], (1, 0, 0)), 'west': ([(0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)], (-1, 0, 0)),
    'up': ([(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)], (0, 1, 0)), 'down': ([(0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0)], (0, -1, 0)),
}


def quads_of(data, texture):
    out = []
    size = texture.shape[1] / 16
    for e in data['elements']:
        pick = (e['from'], e['to'])
        m, o = np.eye(3), np.zeros(3)
        if e.get('rotation'):
            m, o = rot(e['rotation']['axis'], e['rotation']['angle']), np.array(e['rotation']['origin'], dtype=float)
        for side, f in e['faces'].items():
            corners, normal = CORNERS[side]
            p = np.array([[pick[c[i]][i] for i in range(3)] for c in corners], dtype=float)
            u0, v0, u1, v1 = [v * size for v in f['uv']]
            out.append(((m @ (p - o).T).T + o, np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]), texture, m @ np.array(normal, dtype=float)))
    return out


def sprite_quads(image):
    """A flat sprite the way the game gives it thickness."""
    a = np.asarray(image.convert('RGBA'), dtype=np.float32)
    n = a.shape[0]
    k = 16 / n
    solid = a[..., 3] > 10
    elements = []
    for y in range(n):
        for x in range(n):
            if not solid[y, x]:
                continue
            uv = [x * k, y * k, (x + 1) * k, (y + 1) * k]
            faces = {'north': {'uv': uv}, 'south': {'uv': uv}}
            for side, dx, dy in (('east', 1, 0), ('west', -1, 0), ('up', 0, -1), ('down', 0, 1)):
                if not (0 <= x + dx < n and 0 <= y + dy < n and solid[y + dy, x + dx]):
                    faces[side] = {'uv': uv}
            elements.append({'from': [x * k, 16 - (y + 1) * k, 7.5], 'to': [(x + 1) * k, 16 - y * k, 8.5], 'faces': faces})
    return quads_of({'elements': elements}, a)


LIGHTS = [np.array(v) / np.linalg.norm(v) for v in ((0.2, 1.0, -0.7), (-0.2, 1.0, 0.7))]


def draw(quads, size, window, perspective=True, background=(112, 142, 178, 255), lift=0.0, samples=2):
    """quads are in eye space (x right, y up, looking along -z). window is (left, bottom, width) on the picture plane."""
    side = size * samples
    colour = np.zeros((side, side, 4), dtype=np.float32)
    colour[:] = background
    depth = np.full((side, side), -1e9)
    left, low, wide = window
    for points, uv, texture, normal in quads:
        z = points[:, 2]
        if perspective:
            if (z > -0.05).any():
                continue
            w = -1.0 / z
            f = 1 / math.tan(math.radians(35))
            sx, sy = points[:, 0] * w * f, points[:, 1] * w * f
        else:
            w = np.ones(4)
            sx, sy = points[:, 0], points[:, 1]
        sx, sy = (sx - left) / wide * side, side - (sy - low) / wide * side
        shade = min(1.0, 0.42 + lift + sum(0.6 * max(0.0, float(normal @ v)) for v in LIGHTS))
        for t in ((0, 1, 2), (0, 2, 3)):
            t = list(t)
            _triangle(colour, depth, sx[t], sy[t], z[t], w[t], uv[t], texture, shade)
    image = Image.fromarray(np.clip(colour, 0, 255).astype(np.uint8), 'RGBA')
    return image.resize((size, size), Image.BOX) if samples > 1 else image


def _triangle(colour, depth, xs, ys, zs, ws, uv, texture, shade):
    side = colour.shape[0]
    area = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0])
    if area <= 1e-7:
        return    # turned away
    x0, x1 = max(0, int(xs.min())), min(side - 1, int(xs.max()) + 1)
    y0, y1 = max(0, int(ys.min())), min(side - 1, int(ys.max()) + 1)
    if x0 > x1 or y0 > y1:
        return
    px, py = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    a = ((xs[1] - px) * (ys[2] - py) - (xs[2] - px) * (ys[1] - py)) / area
    b = ((xs[2] - px) * (ys[0] - py) - (xs[0] - px) * (ys[2] - py)) / area
    c = 1 - a - b
    inside = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
    w = a * ws[0] + b * ws[1] + c * ws[2]
    z = (a * zs[0] * ws[0] + b * zs[1] * ws[1] + c * zs[2] * ws[2]) / w
    area_z = depth[y0:y1 + 1, x0:x1 + 1]
    inside &= z > area_z
    if not inside.any():
        return
    u = (a * uv[0, 0] * ws[0] + b * uv[1, 0] * ws[1] + c * uv[2, 0] * ws[2]) / w
    v = (a * uv[0, 1] * ws[0] + b * uv[1, 1] * ws[1] + c * uv[2, 1] * ws[2]) / w
    lo_u, hi_u, lo_v, hi_v = uv[:, 0].min(), uv[:, 0].max(), uv[:, 1].min(), uv[:, 1].max()
    u = np.clip(u, lo_u + 1e-3, hi_u - 1e-3).astype(int)
    v = np.clip(v, lo_v + 1e-3, hi_v - 1e-3).astype(int)
    texel = texture[np.clip(v, 0, texture.shape[0] - 1), np.clip(u, 0, texture.shape[1] - 1)]
    inside &= texel[..., 3] > 10
    target = colour[y0:y1 + 1, x0:x1 + 1]
    alpha = texel[..., 3:4] / 255
    lit = np.concatenate([texel[..., :3] * shade * alpha + target[..., :3] * (1 - alpha), np.full(texel.shape[:2] + (1,), 255.0)], axis=-1)
    target[inside] = lit[inside]
    area_z[inside] = z[inside]


def placed(quads, hold, mirror=False):
    """The quads after a hand transform, in units about the hand."""
    m = turn3(hold['rotation'])
    s, t = np.array(hold['scale'], dtype=float), np.array(hold['translation'], dtype=float)
    out = []
    for p, uv, texture, normal in quads:
        n = m @ (normal / s)
        out.append(((m @ ((p - 8) * s).T).T + t, uv, texture, n / np.linalg.norm(n)))
    return out


def first_person(quads, display, size=150):
    at = np.array([0.56, -0.52, -0.72])
    q = [(p / 16 + at, uv, t, n) for p, uv, t, n in placed(quads, display['firstperson_righthand'])]
    return draw(q, size, (0.12, -1.0, 1.66))


SKIN = np.zeros((1, 1, 4), dtype=np.float32)
SKIN[:] = (198, 150, 120, 255)


def third_person(quads, display, size=150, spin=-28, wide=34):
    """From the right side of the player and a little ahead, with the arm for scale."""
    arm = {'elements': [{'from': [-2, -4, 0], 'to': [2, 0, 12], 'faces': {s: {'uv': [0, 0, 16, 16]} for s in CORNERS}}]}
    q = placed(quads, display['thirdperson_righthand']) + quads_of(arm, SKIN)
    turn = rot('x', 8) @ rot('y', spin) @ np.array([[0.0, 1, 0], [0, 0, 1], [1, 0, 0]])
    return draw([((turn @ p.T).T, uv, t, turn @ n) for p, uv, t, n in q], size, (-wide * 0.36, -wide * 0.42, wide), False)


def close_up(quads, size=150, turn=(14, -38, -20), pad=1.06):
    m = turn3(turn)
    q = [((m @ (p - 8).T).T, uv, t, m @ n) for p, uv, t, n in quads]
    every = np.concatenate([p for p, _, _, _ in q])
    lo, hi = every.min(axis=0), every.max(axis=0)
    wide = max(hi[0] - lo[0], hi[1] - lo[1]) * pad
    mid = (lo + hi) / 2
    return draw(q, size, (mid[0] - wide / 2, mid[1] - wide / 2, wide), False, background=(70, 74, 86, 255), lift=0.1)


def board(rows, labels=None, pad=4, background=(40, 42, 50, 255)):
    """Rows of pictures on one board."""
    w = max(sum(i.width + pad for i in r) for r in rows) + pad
    h = sum(max(i.height for i in r) + pad for r in rows) + pad + (12 if labels else 0)
    out = Image.new('RGBA', (w, h), background)
    y = pad
    if labels:
        d = ImageDraw.Draw(out)
        x = pad
        for i, label in zip(rows[0], labels):
            d.text((x + 2, 1), label, fill=(220, 220, 230, 255))
            x += i.width + pad
        y += 12
    for r in rows:
        x = pad
        for i in r:
            out.paste(i, (x, y))
            x += i.width + pad
        y += max(i.height for i in r) + pad
    return out


def model_sheet(models, flats, path, size=150, vanilla_hold=None, wide=34):
    """For each model: the vanilla item in the first person, ours there, ours in the third person and ours close up."""
    rows = [[], [], [], []]
    for m, flat in zip(models, flats):
        q = quads_of(m.data, m.image.astype(np.float32))
        if flat:
            rows[0].append(first_person(sprite_quads(vanilla('item/' + flat)), vanilla_hold or VANILLA_HOLD, size))
        else:
            rows[0].append(Image.new('RGBA', (size, size), (60, 60, 60, 255)))
        rows[1].append(first_person(q, m.display, size))
        rows[2].append(third_person(q, m.display, size, wide=wide))
        rows[3].append(close_up(q, size))
    board(rows, [m.name for m in models]).save(path)


VANILLA_HOLD = hands(((0, -90, 55), (0, 4.0, 0.5), 0.85), ((0, -90, 25), (1.13, 3.2, 1.13), 0.68))
VANILLA_SPEAR = hands(((5, 270, -40), (0, 2, 2), (1.7, 1.7, 0.85)), ((-20, 90, -35), (3.13, 2.0, 0.13), (1.36, 1.36, 0.68)))
VANILLA_CROSSBOW = hands(((-90, 0, -60), (2, 0.1, -3), 0.9), ((-90, 0, -55), (1.13, 3.2, 1.13), 0.68))
VANILLA_ROD = hands(((0, 90, 55), (0, 4.0, 2.5), 0.85), ((0, 90, 25), (0, 1.6, 0.8), 0.68))
