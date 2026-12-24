"""What comes out of the goods of the city when somebody uses them: the rail car and its beam, the paper bird, the dome of the pocket sky, the bones
of Old Marrow, the glass cell, the chalk lines and the rest. The things themselves are in models_city.py.

    python tools/city_props.py                  writes models/item/city, items/city, textures/item/city and the picture behind a chalk door
    python tools/city_props.py --look OUT.png   also draws every part from three sides

A part is only ever shown by a display (Parts.java), so it has one transform, and its front is +Z: the client turns an item in a display half
round and that transform turns it back. The middle of the grid, 8 8 8, is where the display stands, and sixteen units are a block at scale 1.
Where a part swings or folds, its hinge is at that middle.
"""

import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import doorway  # noqa: E402
import mats  # noqa: E402
import models  # noqa: E402
from models_city import drum, turned_on_lathe  # noqa: E402

ASSETS = os.path.join(os.path.dirname(HERE), 'src', 'main', 'resources', 'assets', 'civilcraft')
PLACED = {'fixed': {'rotation': [0, 180, 0]}}
C = 8.0
PARTS = {}
SHEETS = {}


def part(name, tinted=False):
    """Registers a part built from boxes in the materials of tools/mats.py."""
    def wrap(build):
        PARTS[name] = (build, tinted)
        return build
    return wrap


def rgb(value):
    return np.array([(value >> 16) & 255, (value >> 8) & 255, value & 255], dtype=float)


# files


def boxes(name, build, tinted):
    """A part as a model: its boxes in materials, or whole elements it hands back itself."""
    m = models.Model(name, 'block', {})
    own = build(m)
    if own is not None:
        elements, textures = own
        return {'textures': {**textures, 'particle': next(iter(textures.values()))}, 'elements': elements, 'display': PLACED}
    slots, rows = {}, []
    for e in m.elements:
        lo, hi = [round(v, 3) for v in e['from']], [round(v, 3) for v in e['to']]
        if min(lo + hi) < -16 or max(lo + hi) > 32:
            raise ValueError('%s: a box leaves the grid: %s %s' % (name, lo, hi))
        dx, dy, dz = (b - a for a, b in zip(lo, hi))
        slot = slots.setdefault(models.skin(e['tex']), 't%d' % len(slots))
        faces = {}
        for face, (w, h) in {'north': (dx, dy), 'south': (dx, dy), 'east': (dz, dy), 'west': (dz, dy), 'up': (dx, dz), 'down': (dx, dz)}.items():
            faces[face] = {'uv': [round(v, 3) for v in models._face_uv(w, h, e['uv'])], 'texture': '#' + slot}
            if tinted:
                faces[face]['tintindex'] = 0
        row = {'from': lo, 'to': hi, 'faces': faces}
        if e['turn']:
            axis, angle, origin = e['turn']
            row['rotation'] = {'origin': [round(v, 3) for v in origin], 'axis': axis, 'angle': round(angle, 3)}
        if e['glow']:
            row['light_emission'] = 15
        rows.append(row)
    textures = {slot: 'civilcraft:item/mat/' + material for material, slot in slots.items()}
    return {'textures': {**textures, 'particle': textures['t0']}, 'elements': rows, 'display': PLACED}


def save(kind, name, data):
    path = os.path.join(ASSETS, *kind.split('/'), name + '.json')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, separators=(',', ':'))
        f.write('\n')


def sheet(name, image):
    SHEETS[name] = np.clip(image, 0, 255).astype(np.uint8)
    return 'civilcraft:item/city/' + name


def quad(lo, hi, faces, turn=None, lit=True, tint=False):
    """One element. faces: side -> uv. Lit parts take their shade from above, so every side of them is as bright as the next."""
    row = {'from': lo, 'to': hi, 'faces': {side: {'uv': [round(v, 4) for v in uv], 'texture': '#0', **({'tintindex': 0} if tint else {})} for side, uv in faces.items()}}
    if turn:
        row['rotation'] = turn
    if lit:
        row['light_emission'] = 15
        row['shade_direction_override'] = 'up'
    return row


# door chalk


@part('chalk_line', tinted=True)
def chalk_line(m):
    """A stroke a block long that starts at the middle and runs to +X. Scaled along X it grows out of its own end."""
    rng = np.random.default_rng(11)
    image = np.zeros((6, 32, 4))
    grain = rng.random((6, 32))
    edge = np.convolve(rng.random(40), np.ones(4) / 4, 'valid')[:32]
    for x in range(32):
        half = 1.5 + 1.5 * edge[x]
        for y in range(6):
            d = abs(y - 2.5 + 0.4 * math.sin(x * 0.6))
            if d < half and grain[y, x] > 0.1 + 0.5 * (d > half - 1.0):
                tone = 205 + 50 * grain[y, x]
                image[y, x] = (tone, tone, tone, 255)
    return [quad([8, 6.5, 8], [24, 9.5, 8], {'south': [0, 0, 16, 16], 'north': [16, 0, 0, 16]}, tint=True)], {'0': sheet('chalk_line', image)}


def chalked(name, size, inside, seed):
    """A small chalk drawing on a square, given by how far each point is from a line (inside, 1 on it and 0 away from it)."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size]
    u, v = (x + 0.5) / size * 2 - 1, 1 - (y + 0.5) / size * 2
    grain = rng.random((size, size))
    on = inside(u, v) > 0.18 + grain * 0.5
    image = np.zeros((size, size, 4))
    tone = 200 + 55 * rng.random((size, size))
    image[on] = np.stack([tone, tone, tone, np.full_like(tone, 255)], -1)[on]
    return [quad([0, 0, 8], [16, 16, 8], {'south': [0, 0, 16, 16], 'north': [16, 0, 0, 16]}, tint=True)], {'0': sheet(name, image)}


@part('chalk_ring', tinted=True)
def chalk_ring(m):
    return chalked('chalk_ring', 16, lambda u, v: 1 - np.abs(np.hypot(u, v) - 0.74) / 0.24, 5)


STAR = """
.......#........
.......#........
......###.......
..#...###...#...
...#..###..#....
....#.####......
.....######.....
..############..
.##############.
....########....
.....#####......
....#.###..#....
...#..###...#...
......###.......
.......#........
.......#........
"""


@part('chalk_star', tinted=True)
def chalk_star(m):
    rng = np.random.default_rng(8)
    rows = STAR.split()
    image = np.zeros((16, 16, 4))
    for y, x in np.ndindex(16, 16):
        if rows[y][x] == '#':
            image[y, x] = (*[200 + 55 * rng.random()] * 3, 255)
    return [quad([0, 0, 8], [16, 16, 8], {'south': [0, 0, 16, 16], 'north': [16, 0, 0, 16]}, tint=True)], {'0': sheet('chalk_star', image)}


@part('chalk_swirl', tinted=True)
def chalk_swirl(m):
    def swirl(u, v):
        a, r = np.arctan2(v, u), np.hypot(u, v)
        turn = (r - 0.12) / 0.27 - a / (2 * math.pi)
        return np.where(r < 0.95, 1 - np.abs((turn % 1) - 0.5) * 2 / 0.62, 0)
    return chalked('chalk_swirl', 32, swirl, 13)


def chalk_hall():
    """The picture behind a chalk door: a hall that somebody drew on a blackboard, seen by an eye that has just stepped in."""
    def look(n):
        x, y, z = doorway.ways(n)
        half, floor, roof, end = 2.3, -1.62, 2.2, 13.0
        reach = np.stack([np.where(np.abs(x) > 1e-6, half / np.maximum(np.abs(x), 1e-6), 1e9), np.where(y < 0, floor / np.minimum(y, -1e-6), roof / np.maximum(y, 1e-6)), end / np.maximum(z, 1e-6)])
        which = reach.argmin(0)
        t = reach.min(0)
        return x * t, y * t, z * t, which, t, (half, floor, roof, end)

    px, py, pz, which, t, (half, floor, roof, end) = look(doorway.SIZE)
    n = doorway.SIZE
    rng = np.random.default_rng(3)
    grain = rng.random((n, n))
    wear = np.kron(rng.random((32, 32)), np.ones((8, 8)))
    board = rgb(0x123B46) + (wear[..., None] - 0.5) * 9
    board += np.where((which == 1)[..., None], -8, 0) + np.where((which == 2)[..., None], 10, 0)

    def line(value, period, wide, shift=0.0):
        d = np.abs(((value + shift) / period + 0.5) % 1 - 0.5) * period
        return np.clip(1.5 - d / (wide * (0.55 + 0.05 * t)), 0, 1)

    ink = np.zeros((n, n))
    side, flat, far = which == 0, which == 1, which == 2
    # Boards on the floor, panels on the walls, beams across the roof.
    ink = np.where(flat & (py < 0), np.maximum(line(px, 0.92, 0.035), line(pz, 1.8, 0.035) * (np.floor(px / 0.92) % 2 == np.floor(pz / 1.8) % 2)), ink)
    ink = np.where(flat & (py > 0), np.maximum(line(pz, 1.8, 0.05, 0.4), line(px, 4.6, 0.05, 2.3)), ink)
    panel = np.minimum(np.abs(((pz / 1.8 + 0.22) % 1) - 0.5) * 1.8, np.abs(py + 0.1) * 0.9 / 1.5)
    ink = np.where(side, np.maximum(line(py, 9, 0.04, 1.1), np.clip(1.4 - np.abs(np.maximum(np.abs(((pz / 1.8) % 1) - 0.5) * 1.8 / 0.62, np.abs(py + 0.1) / 1.25) - 1) / 0.05, 0, 1)), ink)
    # At the far end a door stands ajar with a light behind it.
    r = np.maximum(np.abs(px) / 0.85, np.where(py < 0.2, np.abs(py + 0.7) / 0.95, np.hypot(px / 0.85, (py - 0.2) / 0.75)))
    ink = np.where(far, np.clip(1.5 - np.abs(r - 1.12) / 0.07, 0, 1), ink)
    glow = np.where(far, np.clip(1.05 - r, 0, 1) ** 0.5, 0)
    chalk = ink * (grain > 0.22) * (0.75 + 0.25 * grain)
    picture = board * (1 - chalk[..., None]) + rgb(0xE9F3F0) * chalk[..., None]
    picture = picture * (1 - glow[..., None]) + rgb(0xFFF3C4) * glow[..., None]
    picture += (rgb(0xFFE9A8) * 0.5) * (np.clip(1 - np.hypot(px, np.minimum(py + 0.4, 0) * 0.5) / 3.2, 0, 1) * np.clip((pz - 5) / 9, 0, 1))[..., None]
    # Stars, drawn on the walls and the roof by the same hand.
    near = 255 / (1 + look(doorway.HALF)[4] / 6)
    bx, by, _ = doorway.ways(n)
    for i in range(22):
        a, rr = rng.random() * 2 * math.pi, 0.2 + 0.6 * rng.random() ** 0.8
        cx, cy, size = rr * math.cos(a), abs(rr * math.sin(a)) * 0.9 - 0.12, 0.02 + 0.03 * rng.random()
        d = np.minimum(np.abs(bx - cx) + np.abs(by - cy) * 0.24, np.abs(by - cy) + np.abs(bx - cx) * 0.24)
        hit = (d < size * 0.36) & (np.hypot(bx - cx, by - cy) < size)
        picture[hit] = rgb((0xFFFFFF, 0xFFE27A, 0x8FF3EA)[i % 3]) * 0.96
    doorway.write('chalk', doorway.sprite(np.clip(picture, 0, 255), np.clip(near, 1, 255).astype(np.uint8)))


# handcar whistle


@part('handcar')
def handcar(m):
    """An open car of the monorail, three blocks shorter than the ones that carry people: white with a green line and gilt at both ends."""
    m.box(1.5, 4.0, -5.0, 14.5, 5.6, 21.0, 'enamel_white', uv=(2, 2))
    m.box(2.2, 3.0, -4.0, 13.8, 4.1, 20.0, 'dark_iron')
    for x0, x1 in ((0.6, 1.9), (14.1, 15.4)):
        m.box(x0, 4.4, -4.6, x1, 9.2, 20.4, 'enamel_white', uv=(2, 2))
        m.box(x0 - 0.1, 5.6, -4.7, x1 + 0.1, 6.8, 20.5, 'enamel_green', uv=(3, 3))
        m.box(x0 - 0.2, 9.0, -4.8, x1 + 0.2, 9.8, 20.6, 'gold')
    # The nose is cut back in three steps and carries the lamp. The tail is a rail to lean on.
    for i, (inset, y1) in enumerate(((0.8, 9.2), (2.0, 8.0), (3.6, 6.8))):
        m.box(0.6 + inset, 4.2, 20.4 + i * 1.3, 15.4 - inset, y1, 21.8 + i * 1.3, 'enamel_white', uv=(2, 2))
        m.box(0.5 + inset, 5.6, 20.5 + i * 1.3, 15.5 - inset, 6.6, 21.9 + i * 1.3, 'enamel_green', uv=(3, 3))
    m.box(3.0, 3.4, 23.8, 13.0, 4.6, 25.4, 'gold')
    drum(m, 8, 7.6, 23.0, 1.9, 1.8, 'gold', 8)
    drum(m, 8, 7.6, 23.6, 1.4, 1.2, 'lens_glow', 8, glow=True)
    m.box(0.8, 9.6, -5.4, 15.2, 10.4, -4.4, 'gold')
    for x in (1.0, 14.2):
        m.box(x, 5.0, -5.4, x + 0.8, 10.0, -4.4, 'gold')
    m.box(4.0, 5.4, -2.4, 12.0, 8.2, 3.4, 'enamel_green', uv=(3, 3))
    m.box(3.6, 8.0, -2.8, 12.4, 9.0, 3.8, 'leather_brown')
    m.box(3.6, 8.6, -4.2, 12.4, 14.4, -2.6, 'leather_brown', turn=('x', -8, (8, 9, -3)))
    m.box(3.2, 14.0, -4.8, 12.8, 14.9, -3.0, 'gold', turn=('x', -8, (8, 9, -3)))
    # Two bogies that hold the beam from both sides.
    for z in (0.5, 13.5):
        for x in (2.6, 11.6):
            m.box(x, -1.0, z, x + 1.8, 3.4, z + 4.4, 'dark_iron')
            drum(m, x + 0.9, 1.0, z + 2.2, 1.7, 2.2, 'steel', 8, 'x')
        m.box(4.2, 1.9, z + 0.4, 11.8, 3.2, z + 4.0, 'blued_steel')
    drum(m, 8, 7.0, 13.4, 1.9, 3.2, 'dark_iron', 8, 'y')


@part('handcar_lever')
def handcar_lever(m):
    """The pump lever. It rocks about the middle, which sits on the post in front of the bench."""
    m.box(7.3, 7.4, 1.6, 8.7, 8.6, 14.4, 'gold')
    drum(m, 8, 8, 8, 1.3, 2.2, 'brass', 8, 'x')
    for z in (1.6, 14.4):
        m.box(3.6, 7.5, z - 0.6, 12.4, 8.7, z + 0.6, 'wood_dark_oak')
        for x in (3.0, 11.8):
            m.box(x, 7.2, z - 0.9, x + 1.2, 9.0, z + 0.9, 'gold')


@part('rail_beam')
def rail_beam(m):
    """A length of the beam, one block and a hair so that two of them meet."""
    m.box(5.4, 2.6, -0.3, 10.6, 8.0, 16.3, 'enamel_white', uv=(2, 2))
    m.box(5.2, 4.6, -0.3, 10.8, 5.8, 16.3, 'enamel_green', uv=(3, 3))
    m.box(6.2, 7.8, -0.3, 9.8, 8.5, 16.3, 'steel', uv=(2, 2))
    m.box(4.9, 2.2, 7.0, 11.1, 8.2, 9.0, 'gold')


# overdue book


def written(name, w, h, seed, red=False):
    """A page: cream paper with lines of writing that nobody can quite read."""
    rng = np.random.default_rng(seed)
    image = np.zeros((h, w, 4))
    paper = rgb(0xF3E8CC) + (rng.random((h, w)) - 0.5)[..., None] * 10
    image[..., :3], image[..., 3] = paper, 255
    image[0, :, :3] = image[-1, :, :3] = image[:, 0, :3] = image[:, -1, :3] = rgb(0xCDB88C)
    for y in range(3, h - 2, 2):
        x = 2 + (2 if y == 3 else 0)
        stop = w - 3 - (int(rng.integers(0, 5)) if rng.random() < 0.5 else 0)
        while x < stop:
            run = int(rng.integers(1, 4))
            image[y, x:min(stop, x + run), :3] = rgb(0x5B4A3A if rng.random() < 0.75 else 0x8A7458)
            x += run + 1
    if red:
        image[h // 2 - 2:h // 2 + 2, w // 2 - 4:w // 2 + 4, :3] = image[h // 2 - 2:h // 2 + 2, w // 2 - 4:w // 2 + 4, :3] * 0.4 + rgb(0xC83A34) * 0.6
    return sheet(name, image)


@part('book_half')
def book_half(m):
    """One half of the open book, lying flat with its spine at the middle. Turned half round it is the other half."""
    page = written('page', 24, 32, 21)
    side = {'0': page, '1': 'civilcraft:item/mat/cloth_blue', '2': 'civilcraft:item/mat/gold', '3': 'civilcraft:item/mat/paper'}

    def block(lo, hi, tex, top=None):
        faces = {}
        dx, dy, dz = (b - a for a, b in zip(lo, hi))
        for face, (w, h) in {'north': (dx, dy), 'south': (dx, dy), 'east': (dz, dy), 'west': (dz, dy), 'up': (dx, dz), 'down': (dx, dz)}.items():
            faces[face] = {'uv': [round(v, 3) for v in models._face_uv(w, h, (1.5, 1.5))], 'texture': '#' + tex}
        if top:
            faces['up'] = {'uv': [0, 0, 16, 16], 'texture': '#0'}
        return {'from': lo, 'to': hi, 'faces': faces}
    rows = [block([8, 7.0, -1], [20.4, 7.8, 17], '1'), block([8, 7.8, -0.2], [19.4, 9.0, 16.2], '3', True), block([8, 9.0, 0.2], [17.6, 9.7, 15.8], '3', True)]
    for z in (-1.2, 15.6):
        rows.append(block([18.8, 6.8, z], [20.6, 8.0, z + 1.6], '2'))
    for z in (2.6, 7.4, 12.2):
        rows.append(block([7.6, 6.7, z], [10.2, 7.3, z + 1.2], '2'))
    return rows, side


@part('book_page')
def book_page(m):
    """A loose leaf, bent once across the middle."""
    page = written('page_loose', 24, 32, 34, red=True)
    out = []
    for y0, y1, angle, v0, v1 in ((8, 16, 16, 0, 8), (0, 8, -14, 8, 16)):
        out.append(quad([2, y0, 8], [14, y1, 8], {'south': [0, v0, 16, v1], 'north': [16, v0, 0, v1]}, {'origin': [8, 8, 8], 'axis': 'x', 'angle': angle}))
    return out, {'0': page}


# pocket sky


SIDES, BANDS, R = 16, 5, 23.6


def dome(paint, name, r):
    """A half sphere of flat facets with the seams cut into the picture, so that nothing overlaps. Seen from both sides."""
    n, cell_w, cell_h = 8, 20, 16
    image = np.zeros((cell_h * BANDS, cell_w * n, 4))
    elements = []
    step = math.pi / 2 / (BANDS + 0.45)
    for band in range(BANDS):
        e0, e1 = band * step, (band + 1) * step
        mid = (e0 + e1) / 2
        apothem = r * math.cos(step / 2)
        w0, w1 = (2 * r * math.cos(e) * math.tan(math.pi / SIDES) for e in (e0, e1))
        h = 2 * r * math.sin(step / 2)
        for k in range(n):
            v = (np.arange(cell_h) + 0.5) / cell_h
            half = (w1 + (w0 - w1) * v) / w0 / 2
            u = (np.arange(cell_w) + 0.5) / cell_w - 0.5
            inside = np.abs(u)[None, :] <= half[:, None] + 0.5 / cell_w
            patch = paint(band, k, e1 + (e0 - e1) * v[:, None] * np.ones((1, cell_w)), (k + 0.5 + u[None, :] / (half[:, None] * 2)) / n)
            patch[~inside] = 0
            image[band * cell_h:(band + 1) * cell_h, k * cell_w:(k + 1) * cell_w] = patch
        for i in range(SIDES):
            k = i % n
            uv = [k * 16 / n, band * 16 / BANDS, (k + 1) * 16 / n, (band + 1) * 16 / BANDS]
            elements.append(quad([C - w0 / 2, C - h / 2, C + apothem], [C + w0 / 2, C + h / 2, C + apothem], {'south': uv, 'north': [uv[2], uv[1], uv[0], uv[3]]},
                                 {'origin': [C, C, C], 'x': round(-math.degrees(mid), 4), 'y': round(360 / SIDES * i, 4), 'z': 0}))
    top = r * math.sin(BANDS * step)
    cap = r * math.cos(BANDS * step) * 1.04
    elements.append(quad([C - cap, C + top, C - cap], [C + cap, C + top, C + cap], {'up': [0.2, 0.2, 1.8, 2.6], 'down': [0.2, 0.2, 1.8, 2.6]}))
    return elements, {'0': sheet(name, image)}


@part('sky_dome')
def sky_dome(m):
    rng = np.random.default_rng(2)
    deep, blue, dusk = rgb(0x0C1238), rgb(0x1D2F78), rgb(0x5A4FA8)

    def paint(band, k, up, around):
        t = up / (math.pi / 2)
        haze = np.clip(1 - np.abs(np.sin(around * 2 * math.pi) * 0.45 + 0.5 - t) * 3.2, 0, 1)
        colour = dusk * np.clip(1 - t * 3.4, 0, 1)[..., None] + blue * np.clip(1 - np.abs(t - 0.3) * 2.4, 0, 1)[..., None] + deep * np.clip(t * 1.6, 0.35, 1)[..., None]
        colour = np.minimum(colour, 150) + haze[..., None] * rgb(0x2A3C86) * 0.55
        colour = np.round(colour / 11) * 11
        alpha = 118 + 116 * np.clip(t * 1.7, 0, 1)
        out = np.concatenate([colour, alpha[..., None]], -1)
        for _ in range(4):
            y, x = int(rng.integers(1, up.shape[0] - 1)), int(rng.integers(4, up.shape[1] - 4))
            out[y, x] = (*rgb(0x93A8F2), 255)
        return out
    return dome(paint, 'sky_dome', R)


@part('sky_stars')
def sky_stars(m):
    rng = np.random.default_rng(9)

    def paint(band, k, up, around):
        out = np.zeros((*up.shape, 4))
        for i in range(5 - band // 2):
            y, x = int(rng.integers(2, up.shape[0] - 2)), int(rng.integers(5, up.shape[1] - 5))
            colour = rgb((0xFFFFFF, 0xFFE9A6, 0xBFE4FF)[int(rng.integers(0, 3))])
            out[y, x] = (*colour, 255)
            if i % 2 == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    out[y + dy, x + dx] = (*(colour * 0.62), 235)
        return out
    return dome(paint, 'sky_stars', R - 1.7)


@part('sky_rim')
def sky_rim(m):
    """The brass horizon that the sky stands on, with a mark for every hour. Twenty units from the middle to the line."""
    m.ring(C, 8.2, 20.0, 1.2, 1.0, 'brass', segs=32, zc=C, plane='xz')
    for i in range(12):
        a = math.radians(30 * i + 15)
        m.rbox(C + 20.0 * math.cos(a), 8.8, C + 20.0 * math.sin(a), 0.8, 1.2, 1.7 if i % 3 else 2.4, 'gold', 'y', 90 - (30 * i + 15))


@part('sky_moon')
def sky_moon(m):
    """A thin moon: thick in the middle of its back and pointed at both horns."""
    for way in (-1, 1):
        for i in range(7):
            a0, a1 = math.radians(180 + way * 18 * i), math.radians(180 + way * 18 * (i + 1))
            w = 3.3 * math.cos((i + 0.5) / 7 * math.pi / 2) + 0.35
            r = 6.4 - w / 2
            m.beam((8 + r * math.cos(a0), 8 + r * math.sin(a0), 8), (8 + r * math.cos(a1), 8 + r * math.sin(a1), 8), w, 1.9 - 0.1 * i, 'starlight', over=0.35, glow=True)


@part('sky_star')
def sky_star(m):
    """A star that comes down: four long points, four short ones and a bright middle."""
    for a in (0, 90, 180, 270):
        for reach, turn, wide in ((7.6, 0, 3.0), (4.6, 45, 2.2)):
            t = math.radians(a + turn)
            m.spike(8, 8, 8 + reach * math.cos(t), 8 + reach * math.sin(t), wide, 'starlight', depth=2.2, steps=3, glow=True)
    m.gem(8, 8, 3.6, 3.0, 'starlight', glow=True).rbox(8, 8, 8, 3.4, 3.4, 3.2, 'starlight', glow=True)


# going, going, gone


LETTERS = {'S': ('0111', '1000', '0110', '0001', '1110'), 'O': ('0110', '1001', '1001', '1001', '0110'), 'L': ('1000', '1000', '1000', '1000', '1111'), 'D': ('1110', '1001', '1001', '1001', '1110')}


@part('sold_tag')
def sold_tag(m):
    """A lot ticket on a loop of string with SOLD stamped across it."""
    w, h = 32, 18
    image = np.zeros((h, w, 4))
    rng = np.random.default_rng(6)
    image[..., :3], image[..., 3] = rgb(0xF1E3BE) + (rng.random((h, w)) - 0.5)[..., None] * 9, 255
    red = rgb(0xC4332C)
    image[[1, -2], 1:-1, :3] = red
    image[1:-1, [1, -2], :3] = red
    x = 5
    for letter in 'SOLD':
        for j, row in enumerate(LETTERS[letter]):
            for i, bit in enumerate(row):
                if bit == '1':
                    image[5 + j * 2:7 + j * 2 - (j == 4), x + i:x + i + 1, :3] = red
                    image[4 + j * 2:6 + j * 2, x + i:x + i + 1, :3] = red
        x += 6
    texture = {'0': sheet('sold_tag', image), '1': 'civilcraft:item/mat/paper', '2': 'civilcraft:item/mat/wrap_red', '3': 'civilcraft:item/mat/gold'}
    front = [0, 0, 16, 16]
    rows = [{'from': [-4, 1, 7.4], 'to': [20, 14.5, 8.6], 'faces': {'south': {'uv': front, 'texture': '#0'}, 'north': {'uv': front, 'texture': '#0'}, **{f: {'uv': [2, 2, 14, 3], 'texture': '#1'} for f in ('up', 'down', 'east', 'west')}}}]
    for x0, a in ((6.6, 24), (9.4, -24)):
        rows.append({'from': [x0 - 0.35, 14, 7.6], 'to': [x0 + 0.35, 20, 8.4], 'faces': {f: {'uv': [6, 2, 7, 8], 'texture': '#2'} for f in ('north', 'south', 'east', 'west')}, 'rotation': {'origin': [8, 20, 8], 'axis': 'z', 'angle': a}})
    rows.append({'from': [6.9, 12.4, 7.1], 'to': [9.1, 14.6, 8.9], 'faces': {f: {'uv': [4, 4, 6, 6], 'texture': '#3'} for f in ('north', 'south', 'up', 'down', 'east', 'west')}})
    return rows, texture


# second wind


@part('flag_pole')
def flag_pole(m):
    """Stands on the middle and goes up two and a half blocks at scale 2."""
    m.rod(8, 6.0, 27.4, 1.1, 'wood_oak')
    m.rod(8, 27.0, 28.0, 1.9, 'gold')
    m.rbox(8, 28.9, 8, 1.7, 1.7, 1.7, 'gold', 'y', 45)
    for y in (16.4, 25.4):
        m.rod(8, y, y + 0.7, 1.7, 'brass')
    for a in (0, 60, 120):
        m.rbox(8, 8.3, 8, 6.4, 0.9, 1.3, 'stone', 'y', a)


def cloth(name, x0):
    """A third of the flag, hung from the hinge at its left edge, with its share of the white curl."""
    def build(m):
        w, h = 12, 36
        whole = np.zeros((h, w * 3, 4))
        y, x = np.mgrid[0:h, 0:w * 3]
        weave = ((x + y) % 2) * 6
        whole[..., :3], whole[..., 3] = rgb(0x2F63C8) + weave[..., None] - (y > h - 6)[..., None] * 14, 255
        white = (y < 4) | (y >= h - 4)
        a, r = np.arctan2(17.5 - y, x - 18.0), np.hypot(x - 18.0, 17.5 - y)
        curl = (np.abs(r - 9.2) < 1.7) & ~((a > -0.9) & (a < 0.15)) | (np.abs(r - 4.4) < 1.5) & ~((a > 0.5) & (a < 1.9)) | (np.hypot(x - 23, y - 19) < 1.9)
        whole[white | curl, :3] = rgb(0xF2F4F8)
        whole[[0, -1], :, :3] = rgb(0xB9C3D8)
        whole[2, ::3, :3] = rgb(0xD5DCEA)
        strip = whole[:, x0 * w:(x0 + 1) * w]
        if x0 == 2:
            strip[:, -1, :3] = rgb(0x1F4796)
        return [quad([8, -1.0, 8], [14.2, 17.0, 8], {'south': [0, 0, 16, 16], 'north': [16, 0, 0, 16]}, lit=False)], {'0': sheet(name, strip)}
    return build


for _i in range(3):
    part('flag_cloth_%d' % _i)(cloth('flag_cloth_%d' % _i, _i))


# visitor's pass


@part('cell_half')
def cell_half(m):
    """Half of a glass cell, open to -X. The two halves are the same part, one of them turned half round."""
    for y0, y1 in ((0.0, 1.2), (14.8, 16.0)):
        m.box(8, y0, 0, 16, y1, 1.2, 'brass').box(8, y0, 14.8, 16, y1, 16, 'brass').box(14.8, y0, 1.2, 16, y1, 14.8, 'brass')
        m.box(8, y0 + 0.3, 1.2, 14.8, y1 - 0.3, 14.8, 'steel' if y0 == 0 else 'glass_green')
    for z0 in (0.0, 14.8):
        m.box(14.8, 1.2, z0, 16, 14.8, z0 + 1.2, 'brass')
    m.box(15.2, 1.2, 1.2, 15.6, 14.8, 14.8, 'glass_green')
    for z in (0.4, 15.2):
        m.box(8, 1.2, z, 14.8, 14.8, z + 0.4, 'glass_green')
    for x, z in ((15.0, 7.2), (11.0, -0.2), (11.0, 15.0)):
        m.box(x, 7.2, z, x + 1.2, 8.8, z + (1.6 if x > 14 else 1.2), 'gold')


# old marrow


BONE, SHADE = 'light_bone', 'light_bone_deep'


@part('marrow_body')
def marrow_body(m):
    """Her back from the shoulders to the hips. The saddle is still on."""
    line = [(-13, 9.6), (-9, 11.2), (-5, 12.4), (-1, 13.0), (3, 13.2), (7, 13.0), (11, 12.8), (15, 13.4), (19, 14.6), (23, 16.4), (27, 18.4)]
    for i, ((z0, y0), (z1, y1)) in enumerate(zip(line, line[1:])):
        m.beam((8, y0, z0), (8, y1, z1), 2.3, 2.6, BONE, 'yz', over=-0.35)
        tall = 1.6 + 2.2 * math.exp(-((i - 7.2) / 2.0) ** 2)
        m.box(7.4, (y0 + y1) / 2 + 0.8, (z0 + z1) / 2 - 0.8, 8.6, (y0 + y1) / 2 + 1.0 + tall, (z0 + z1) / 2 + 0.8, BONE)
    # Five pairs of ribs, the widest behind the shoulders.
    for z, r, drop in ((17.0, 6.6, 230), (12.6, 7.4, 226), (8.2, 7.6, 214), (3.8, 7.0, 200), (-0.6, 6.0, 188)):
        for s in (-1, 1):
            a0, a1 = (90, 90 - (drop - 90)) if s > 0 else (90, 90 + (drop - 90))
            m.arc(8, 12.8 - r, r, a0, a1, 1.5, 1.5, BONE, segs=7, zc=z, taper=0.55)
    m.box(7.2, 0.4, 7.4, 8.8, 1.8, 18.0, BONE)
    for s in (-1, 1):
        m.box(8 + s * 2.0, 8.0, 17.6, 8 + s * 5.6, 14.0, 21.4, BONE, turn=('x', -16, (8, 12, 19)))
        m.box(8 + s * 1.2, 6.4, -12.4, 8 + s * 5.2, 12.0, -7.4, BONE, turn=('x', 18, (8, 10, -10)))
        m.box(8 + s * 2.4, 7.6, -11.6, 8 + s * 5.5, 9.8, -8.6, SHADE)
    # A blanket and a saddle that have been out in the rain for a long time.
    m.box(3.4, 12.6, 0.4, 12.6, 14.6, 10.6, 'cloth_red')
    for x in (2.4, 11.8):
        m.box(x, 6.4, 0.8, x + 1.8, 14.2, 10.2, 'cloth_red').box(x - 0.1, 6.0, 0.7, x + 1.9, 7.2, 10.3, 'cloth_yellow')
    m.box(4.6, 14.4, 1.8, 11.4, 15.8, 9.2, 'leather_brown')
    m.box(5.0, 15.6, 1.6, 11.0, 18.4, 3.0, 'leather_brown').box(6.8, 15.4, 8.0, 9.2, 18.0, 9.4, 'leather_brown')
    m.box(6.6, 17.6, 7.8, 9.4, 18.4, 9.6, 'brass')


@part('marrow_skull')
def marrow_skull(m):
    """A stag's skull the size of a cart. It hangs from the neck at the middle and looks to +Z."""
    m.box(4.4, 4.6, 6.6, 11.6, 12.0, 14.6, BONE)
    m.box(5.2, 3.4, 13.6, 10.8, 9.4, 19.4, BONE)
    m.box(5.9, 3.0, 18.8, 10.1, 7.8, 24.0, BONE)
    m.box(6.6, 7.4, 17.6, 9.4, 8.6, 22.6, BONE)
    m.box(6.5, 5.4, 23.6, 7.6, 7.0, 24.3, 'wood_charred').box(8.4, 5.4, 23.6, 9.5, 7.0, 24.3, 'wood_charred')
    for s in (-1, 1):
        x = 8 + s * 3.7
        m.box(x - 0.45, 7.2, 10.6, x + 0.45, 10.0, 13.8, 'wood_charred')
        m.box(x - 0.55, 8.0, 11.5, x + 0.55, 9.2, 12.8, 'energy_amber', glow=True)
        m.box(8 + s * 2.8, 9.8, 10.0, 8 + s * 4.6, 11.2, 14.6, BONE)
        m.box(8 + s * 2.2, 1.6, 9.4, 8 + s * 3.6, 4.8, 21.0, SHADE)
        for z in (15.2, 17.2, 19.2):
            m.box(8 + s * 2.1, 2.6, z, 8 + s * 3.0, 3.8, z + 1.1, 'quartz')
        # The antlers: a beam that goes back and out, and four points on it.
        points = [(3.0, 11.6), (5.4, 14.8), (8.6, 18.4), (10.2, 23.4), (9.4, 28.6)]
        for i, ((a, y0), (b, y1)) in enumerate(zip(points, points[1:])):
            m.bar(8 + s * a, y0, 8 + s * b, y1, 1.9 - 0.3 * i, 1.7 - 0.25 * i, BONE, zc=9.4 - i * 0.9, over=0.4)
        for (a, y0, z0), (b, y1, z1) in (((5.0, 14.4, 9.4), (5.2, 18.2, 14.2)), ((8.2, 18.0, 8.4), (8.4, 21.8, 13.0)), ((10.0, 22.6, 7.2), (10.0, 26.6, 10.8))):
            m.beam((8 + s * (a + b) / 2, y0, z0), (8 + s * (a + b) / 2, y1, z1), 1.1, 1.1, BONE, 'yz', over=0.3)
    for z0, y0, z1, y1 in ((6.8, 8.4, 3.2, 7.6), (3.2, 7.6, -0.4, 5.6), (-0.4, 5.6, -3.6, 3.0)):
        m.beam((8, y0, z0), (8, y1, z1), 2.6, 2.8, BONE, 'yz', over=-0.2)
        m.box(7.4, (y0 + y1) / 2 + 0.8, (z0 + z1) / 2 - 0.7, 8.6, (y0 + y1) / 2 + 2.6, (z0 + z1) / 2 + 0.7, BONE)
    # The bell of the shop, where she always wore it.
    m.box(6.0, -1.4, -2.2, 10.0, 2.6, 1.4, 'bronze').box(5.6, -2.0, -2.6, 10.4, -1.2, 1.8, 'brass').box(7.4, 2.4, -1.2, 8.6, 4.4, 0.6, 'leather_brown')


def leg(m, bend):
    """A leg from the hip at the middle down to a cloven hoof. bend is which way the knee goes, forward or back."""
    m.box(6.4, 6.4, 6.4, 9.6, 9.6, 9.6, BONE)
    m.beam((8, 8.0, 8.0), (8, -1.6, 8 + bend * 2.6), 2.4, 2.6, BONE, 'yz')
    m.box(6.6, -3.2, 8 + bend * 2.7 - 1.6, 9.4, -0.6, 8 + bend * 2.7 + 1.6, SHADE)
    m.beam((8, -2.0, 8 + bend * 2.6), (8, -12.0, 8 - bend * 0.6), 1.7, 1.8, BONE, 'yz')
    for x in (6.2, 8.3):
        m.box(x, -14.4, 7.0 - bend * 0.6, x + 1.5, -11.6, 10.2 - bend * 0.6, 'blackstone')
    m.box(6.8, -12.4, 6.8 - bend * 0.6, 9.2, -10.8, 9.0 - bend * 0.6, BONE)


@part('marrow_foreleg')
def marrow_foreleg(m):
    leg(m, 0.8)


@part('marrow_hindleg')
def marrow_hindleg(m):
    leg(m, -1.2)
    m.box(5.8, 3.0, 7.0, 10.2, 8.6, 10.4, BONE, turn=('x', 14, (8, 8, 8)))


@part('marrow_tail')
def marrow_tail(m):
    """Hangs from the middle and goes back to -Z."""
    points = [(8.0, 8.0), (5.4, 7.0), (2.6, 5.2), (0.0, 2.6), (-2.2, -0.8), (-3.6, -4.6), (-4.0, -8.4)]
    for i, ((z0, y0), (z1, y1)) in enumerate(zip(points, points[1:])):
        w = 2.4 - 0.3 * i
        m.beam((8, y0, z0), (8, y1, z1), w, w, BONE, 'yz', over=-0.25)


# warming pan, last post, key


@part('hearth')
def hearth(m):
    """A small fire with a pan on it and an egg in the pan."""
    for i in range(9):
        a = math.radians(40 * i)
        m.rbox(8 + 6.6 * math.cos(a), 8.9, 8 + 6.6 * math.sin(a), 2.6, 1.9 + (i % 3) * 0.4, 3.4, 'cobble', 'y', -40 * i + (i % 2) * 14)
    for i, a in enumerate((20, 80, 140)):
        m.rbox(8, 9.0 + i * 0.7, 8, 10.4, 1.7, 1.7, 'wood_dark_oak', 'y', a)
    m.rbox(8, 8.9, 8, 7.0, 0.8, 7.0, 'energy_amber', 'y', 45, glow=True)
    for s in (-1, 1):
        m.box(8 + s * 6.2 - 0.5, 8, 7.5, 8 + s * 6.2 + 0.5, 14.6, 8.5, 'dark_iron')
    m.box(1.4, 14.0, 7.6, 14.6, 14.7, 8.4, 'dark_iron')
    drum(m, 8, 15.0, 8, 4.4, 0.8, 'dark_iron', 8, 'y')
    m.ring(8, 15.5, 4.3, 0.7, 1.3, 'dark_iron', segs=10, zc=8, plane='xz')
    m.box(7.4, 15.2, 12.2, 8.6, 16.0, 19.0, 'wood_oak')
    m.rbox(7.6, 15.5, 7.6, 4.2, 0.4, 3.6, 'quartz', 'y', 20).rbox(8.6, 15.5, 8.6, 2.6, 0.38, 3.2, 'quartz', 'y', -30)
    m.rbox(7.8, 15.9, 7.9, 1.6, 0.8, 1.6, 'enamel_yellow', 'y', 30)


@part('bird_body')
def bird_body(m):
    """The paper bird without its wings, looking to +Z."""
    m.box(6.8, 6.2, 4.6, 9.2, 8.0, 12.4, 'paper', turn=('x', -8, (8, 7, 8)))
    m.box(7.2, 7.4, 11.4, 8.8, 10.2, 13.8, 'paper', turn=('x', 32, (8, 8, 12)))
    m.box(7.3, 10.0, 12.4, 8.7, 11.6, 15.4, 'paper', turn=('x', -10, (8, 10.6, 14)))
    m.box(7.6, 10.1, 15.2, 8.4, 10.9, 17.2, 'enamel_orange', turn=('x', -10, (8, 10.6, 14)))
    for x in (7.1, 8.5):
        m.box(x, 10.7, 13.8, x + 0.4, 11.2, 14.4, 'blackstone')
    m.box(7.0, 7.3, 0.6, 9.0, 8.0, 5.4, 'paper', turn=('x', -24, (8, 7.6, 5)))
    m.box(6.2, 7.4, 0.0, 9.8, 7.9, 2.6, 'paper', turn=('x', -24, (8, 7.6, 5)))


@part('bird_wing')
def bird_wing(m):
    """A wing out to +X, hinged at the middle. The other one is the same part flipped over."""
    for z0, z1, tex, reach in ((10.0, 11.8, 'paper', 8.6), (9.0, 10.0, 'cloth_red', 8.2), (7.8, 9.0, 'paper', 8.0), (6.8, 7.8, 'cloth_blue', 7.0), (5.4, 6.8, 'paper', 6.4)):
        m.box(8.4, 7.75, z0, 8.4 + reach, 8.25, z1, tex)


@part('gate_post')
def gate_post(m):
    """One side of the doorway the key opens, two and a half blocks high at scale 1.6. It stands on the middle."""
    m.box(6.2, 8.0, 5.6, 9.8, 10.0, 10.4, 'gold').box(6.8, 10.0, 6.4, 9.2, 30.0, 9.6, 'brass')
    for y in (13.4, 18.8, 24.2):
        m.box(6.5, y, 6.0, 9.5, y + 1.0, 10.0, 'gold')
    m.box(6.2, 29.6, 5.6, 9.8, 31.6, 10.4, 'gold')
    for y in (16.4, 21.8, 27.2):
        for z in (6.3, 9.7):
            m.gem(8, y, 1.4, 0.5, 'crystal_blue', zc=z, glow=True)


@part('gate_arch')
def gate_arch(m):
    """The head of that doorway. Its middle is the hinge, and at scale 1.6 it spans the two posts."""
    m.arc(8, 7.4, 8.4, 0, 180, 2.6, 3.4, 'brass', segs=9)
    m.arc(8, 7.4, 9.9, 4, 176, 0.9, 4.0, 'gold', segs=9)
    m.box(-2.2, 6.0, 5.8, 2.4, 8.2, 10.2, 'gold').box(13.6, 6.0, 5.8, 18.2, 8.2, 10.2, 'gold')
    drum(m, 8, 17.6, 8, 2.9, 3.6, 'gold', 8)
    for z in (6.1, 9.9):
        drum(m, 8, 18.2, z, 1.2, 0.5, 'wood_charred', 8)
        m.box(7.4, 15.6, z - 0.25, 8.6, 18.0, z + 0.25, 'wood_charred')
    for i in (30, 60, 120, 150):
        a = math.radians(i)
        for z in (6.2, 9.8):
            m.gem(8 + 8.4 * math.cos(a), 7.4 + 8.4 * math.sin(a), 1.4, 0.5, 'crystal_blue', zc=z, glow=True)


# everything


def build_all():
    out = {}
    for name, (build, tinted) in PARTS.items():
        out[name] = boxes(name, build, tinted)
        save('models/item/city', name, out[name])
        item = {'type': 'minecraft:model', 'model': 'civilcraft:item/city/' + name}
        if tinted:
            item['tints'] = [{'type': 'minecraft:custom_model_data', 'index': 0, 'default': 16777215}]
        save('items/city', name, {'model': item})
    folder = os.path.join(ASSETS, 'textures', 'item', 'city')
    os.makedirs(folder, exist_ok=True)
    for name, image in SHEETS.items():
        Image.fromarray(image, 'RGBA').save(os.path.join(folder, name + '.png'), optimize=True)
    for material in (BONE, SHADE, 'starlight'):
        Image.fromarray(mats.render(material), 'RGBA').save(os.path.join(mats.OUT, material + '.png'))
    chalk_hall()
    print('%d parts, %d elements, %d pictures' % (len(out), sum(len(p['elements']) for p in out.values()), len(SHEETS)))
    return out


if __name__ == '__main__':
    build_all()
