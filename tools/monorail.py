"""The trains of the Capitol: a cab, a tail, the car between them and one sliding door.

    python tools/monorail.py             writes the textures, the models and the item files
    python tools/monorail.py out.png     and draws a train on a sheet

A car is set out in cells of one model pixel, which is three sixteenths of a block once Monorail.java shows it three times as large, so
every cell carries three pixels of texture and matches the blocks round it. The skin of the cells is cut into as few faces as will do.
The front looks to +z, the floor lies on y 0 and the doors are at the middle of both sides.
"""

import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'src', 'main', 'resources', 'assets', 'civilcraft')
T = 3                                                   # texture pixels on a cell
X0, X1, Y0, Y1, Z0, Z1 = -2, 18, -5, 20, -16, 32
MID = 8
DOOR = (4, 12)                                          # z of the opening, 13 cells high
SHEET, GLASS_SHEET = 512, 256

WHITE, SHADE, LINE = (238, 238, 232), (221, 223, 219), (190, 195, 193)
GREEN, GREEN_HI, GREEN_LO, GREEN_LINE = (84, 164, 135), (110, 190, 158), (62, 131, 106), (43, 97, 80)
GOLD, GOLD_HI, GOLD_LO = (238, 190, 66), (255, 226, 122), (186, 126, 36)
DARK, DARK_HI, DARK_LO = (52, 57, 66), (74, 80, 91), (34, 37, 44)
WOOD, WOOD_LO, CREAM = (150, 104, 66), (118, 79, 49), (232, 224, 204)

# Where each picture lies on the sheet: left, top. The first three are laid against the car by its own coordinates.
SIDE, FRONT, TOP = (0, 0), (150, 0), (0, 80)
IN_SIDE, IN_END, FLOOR, CEILING = (0, 160), (150, 160), (0, 240), (0, 310)
SWATCH = {name: (220 + 50 * (i % 5), 50 * (i // 5)) for i, name in enumerate(('white', 'seat', 'metal', 'gold', 'rubber', 'lamp', 'head', 'tail', 'dark', 'cream', 'vent', 'sign'))}


# the shape

WINDOWS = {'car': ((-12, -6), (-5, 2), (14, 21), (22, 28)), 'cab': ((-12, -6), (-5, 2), (14, 19))}


def half(y):
    """Half the width at a height: rounded off at the roof and drawn in at the foot."""
    return {-5: 9, 16: 9, 17: 8, 18: 6}.get(y, 10 if y < 16 else 0)


def nose(y):
    """How far forward the nose reaches at a height."""
    if y < 0:
        return 32 - {-5: 4, -4: 2.4, -3: 1.2, -2: 0.6}.get(y, 0)
    return 32 - max(0, (y - 4) / 14) ** 1.9 * 11.5


def width(y, z, cab):
    w = half(y)
    if cab and z >= 18:
        t = (z + 0.5 - 18) / (nose(y) - 18)
        w = min(w, 10 * (1 - t ** 2.7) ** (1 / 2.7)) if t < 1 else 0
    return w


def cells(kind):
    """The car as a map from a cell to what it is made of, and the cells people move about in."""
    cab = kind != 'car'
    lo, hi = -14, 32 if cab else 30
    inside = {(x, y, z) for z in range(lo, hi) for y in range(-5, 19) for x in range(X0, X1) if abs(x + 0.5 - MID) < width(y, z, cab)}
    grid, room = {}, set()
    for x, y, z in inside:
        rim = any(n not in inside for n in ((x - 1, y, z), (x + 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z - 1), (x, y, z + 1)))
        if y < 0:
            grid[(x, y, z)] = 'skirt' if y < -1 else 'body'
        elif not rim:
            room.add((x, y, z))
        else:
            grid[(x, y, z)] = 'roof' if y >= 15 else 'body'
    side = lambda x, y, z: grid.get((x, y, z)) == 'body' and 6 <= y <= 13
    for x, y, z in list(grid):
        flank = abs(x + 0.5 - MID) > 9
        if side(x, y, z) and flank and any(a <= z < b for a, b in WINDOWS['cab' if cab else 'car']):
            grid[(x, y, z)] = 'glass'
        # The front is one wide screen without a post in it.
        if cab and z >= 20 and 6 <= y <= 14 and grid[(x, y, z)] in ('body', 'roof'):
            grid[(x, y, z)] = 'glass'
        if flank and DOOR[0] <= z < DOOR[1] and 0 <= y < 13:
            del grid[(x, y, z)]
        if cab and y in (1, 2) and z >= 27 and 3.4 < abs(x + 0.5 - MID) < 6 and (x, y, z + 1) not in inside:
            grid[(x, y, z)] = 'head' if kind == 'cab' else 'tail'
    # The soft joint to the next car, and the door that leads through it.
    for z in (-16, -15) + (() if cab else (30, 31)):
        for x in range(1, 15):
            for y in range(-2, 16):
                if x in (1, 14) or y in (-2, -1, 15):
                    grid[(x, y, z)] = 'rubber'
    for z in (-14,) + (() if cab else (29,)):
        for x in range(3, 13):
            for y in range(0, 14):
                grid[(x, y, z)] = 'glass' if 4 <= x <= 11 and 5 <= y <= 12 and x not in (7, 8) else 'metal'
    # A box for the air on the roof, two of them on the middle car.
    for z0 in (-9,) + (() if cab else (17,)):
        for z in range(z0, z0 + 8):
            for x in range(4, 12):
                grid[(x, 19, z)] = 'vent' if z0 < z < z0 + 7 and 4 < x < 11 else 'dark'
    # Inside: seats two and two, rails, and a strip of light along the ceiling.
    for z0 in (-11, -4, 16, 22):
        for x0 in (-1, 12):
            for z in range(z0 - 1, z0 + 5):
                for x in range(x0, x0 + 5):
                    if (x, 1, z) in room or (x, 1, z) not in grid:
                        if z == z0 - 1:
                            for y in range(1, 9):
                                grid[(x, y, z)] = 'gold' if y == 8 else 'seat'
                        else:
                            grid[(x, 1, z)] = 'dark'
                            grid[(x, 2, z)] = 'seat'
                        if x in (x0 + 1, x0 + 3) and z in (z0, z0 + 3):
                            grid[(x, 0, z)] = 'metal'
    for x in (3, 12):
        for z in (2, 13):
            for y in range(0, 17):
                if (x, y, z) in room:
                    grid[(x, y, z)] = 'gold'
    for z in range(-12, 19 if cab else 28):
        for x in (7, 8):
            grid[(x, 17, z)] = 'lamp'
    if cab:
        # The board stands upright on the forehead under a small hood.
        for x in range(2, 14):
            for z in range(20, 26):
                for y in (15, 16, 17):
                    grid[(x, y, z)] = 'roof' if y == 17 or z < 25 or x in (2, 13) else 'sign'
        # A sill with dials for whoever sits at the front.
        for x in range(X0, X1):
            for z in range(27, 32):
                for y in (3, 4):
                    if (x, y, z) in room:
                        grid[(x, y, z)] = 'dark' if y == 3 or (x + z) % 5 else 'gold'
    return grid, room


def leaf():
    """One sliding door. It fills the opening on the -x side."""
    grid = {}
    for z in range(*DOOR):
        for y in range(0, 13):
            grid[(-2, y, z)] = 'glass' if 5 <= y <= 11 and DOOR[0] < z < DOOR[1] - 1 else 'body'
    return grid, {(-1, y, z) for z in range(*DOOR) for y in range(0, 13)}


# the pictures

def noise(rng, colour, much=5):
    d = rng.choice((-much, 0, 0, 0, much))
    return tuple(max(0, min(255, c + d)) for c in colour)


def paint(rng):
    sheet = Image.new('RGBA', (SHEET, SHEET), DARK + (255,))
    px = sheet.load()

    def rows(at, wide, along):
        """The outside of the car seen from a side: what a place looks like follows from its height."""
        for u in range(wide):
            for v in range((Y1 - Y0) * T):
                y = Y1 - (v + 0.5) / T                      # height in cells
                w = along(u)
                colour = WHITE
                if y >= 15:
                    colour = GREEN_HI if (u // T) % 6 == 0 else GREEN_LO if (u // T) % 6 == 5 and u % T == 2 else GREEN
                    if y < 15.4:
                        colour = GOLD_LO if y < 15.34 and y < 15.1 else GOLD
                elif y < -1:
                    slat = v % 4
                    vent = 4 < (w + 100) % 12 < 11
                    colour = (DARK_LO if slat == 0 else DARK_HI if slat == 1 else DARK) if vent and -4.2 < y < -1.8 else DARK
                    if y > -1.35:
                        colour = GOLD
                elif 2 <= y < 4.67:
                    colour = GREEN_HI if y > 4.3 else GREEN_LO if y < 2.34 else GREEN
                elif 1.33 <= y < 1.67:
                    colour = GOLD
                elif y < 0.34 and y > 0:
                    colour = LINE
                elif y > 13.9:
                    colour = SHADE
                if 0 < y < 15 and round((w + 160) * T) % 27 == 0 and colour in (WHITE, SHADE):
                    colour = LINE
                px[at[0] + u, at[1] + v] = noise(rng, colour) + (255,)

    rows(SIDE, (Z1 - Z0) * T, lambda u: Z0 + u / T)
    rows(FRONT, (X1 - X0) * T, lambda u: X0 + u / T)
    d = ImageDraw.Draw(sheet)

    def spot(z, y):
        return SIDE[0] + round((z - Z0) * T), SIDE[1] + round((Y1 - y) * T)
    # Dark rims round the windows and the doorway, and the city's octagon beside it.
    for a, b in ((-12, -6), (-5, 2), (14, 21), (22, 28)):
        d.rectangle((spot(a, 14)[0] - 1, spot(a, 14)[1] - 1, spot(b, 6)[0], spot(b, 6)[1]), outline=DARK)
    x0, y0 = spot(DOOR[0], 13)
    x1, y1 = spot(DOOR[1], 0)
    d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=LINE)
    d.rectangle((x0 + 2, y0 + 2, x1 - 3, spot(4, 5)[1]), outline=DARK)
    d.rectangle((x1 - 3, spot(4, 4.6)[1], x1 - 3, spot(4, 1.7)[1]), fill=GOLD)
    d.rectangle((x0 - 2, y0 - 2, x1 + 1, y1), outline=DARK)
    cx, cy = spot(2.7, 3.4)
    for a, b in ((-2, -1), (-2, 0), (-2, 1), (2, -1), (2, 0), (2, 1), (-1, -2), (0, -2), (1, -2), (-1, 2), (0, 2), (1, 2)):
        px[cx + a, cy + b] = GOLD_HI + (255,)

    def tile(at, wide, high, colour_of):
        for u in range(wide):
            for v in range(high):
                px[at[0] + u, at[1] + v] = noise(rng, colour_of(u, v)) + (255,)

    def roof(u, v):
        seam = u % 18
        across = min(v, 59 - v)
        return GREEN_LINE if seam == 0 else GREEN_HI if seam == 1 else GREEN_LO if across % 12 == 11 else (GREEN if (u // 18 + across // 12) % 3 else (96, 174, 142))
    tile(TOP, 144, 60, roof)

    def inner(u, v):
        y = Y1 - (v + 0.5) / T
        if y >= 14.7:
            return CREAM if y > 15 else GOLD
        if y > 5.7:
            return CREAM
        if y > 5.3:
            return GOLD
        return WOOD_LO if (u % 9) == 0 else WOOD if v % 5 else (160, 113, 73)
    tile(IN_SIDE, 144, 75, inner)
    tile(IN_END, 60, 75, inner)
    # The plan of the line over the doors: a figure of eight with its stops.
    mx, my = IN_SIDE[0] + round((8 - Z0) * T), IN_SIDE[1] + round((Y1 - 14.3) * T)
    d.rectangle((mx - 11, my - 2, mx + 11, my + 4), fill=(246, 244, 236), outline=DARK_HI)
    for s in (-1, 1):
        d.ellipse((mx + (s * 5 if s > 0 else -9), my - 1, mx + (9 if s > 0 else -s * -5), my + 3), outline=GREEN_LO)
    d.point([(mx, my + 1), (mx - 9, my + 1), (mx + 9, my + 1)], fill=(214, 70, 52))
    tile(FLOOR, 144, 60, lambda u, v: DARK_HI if u % 6 == v % 6 else (92, 98, 108) if 18 < v < 41 else (70, 75, 84))
    tile(CEILING, 144, 60, lambda u, v: LINE if u % 27 == 0 else (244, 242, 234))

    def swatch(name, colour_of):
        tile(SWATCH[name], 48, 48, colour_of)
    swatch('white', lambda u, v: LINE if u % 27 == 26 else WHITE)
    swatch('seat', lambda u, v: GREEN_LINE if v % 8 == 7 or u % 15 in (0, 14) else GREEN_HI if v % 8 == 0 else GREEN_LO if (u + v) % 4 == 0 else (72, 148, 121))
    swatch('metal', lambda u, v: (206, 211, 214) if v % 6 == 0 else (150, 157, 163) if v % 6 == 5 else (180, 186, 191))
    swatch('gold', lambda u, v: GOLD_HI if u % 3 == 0 else GOLD_LO if u % 3 == 2 else GOLD)
    swatch('rubber', lambda u, v: DARK_LO if u % 3 == 0 else (48, 52, 60) if u % 3 == 1 else DARK)
    swatch('lamp', lambda u, v: (255, 250, 226) if 1 <= v % 6 <= 4 else (246, 224, 168))
    swatch('head', lambda u, v: (255, 255, 240) if 1 <= u % 6 <= 4 and 1 <= v % 6 <= 4 else (255, 226, 140))
    swatch('tail', lambda u, v: (255, 96, 74) if 1 <= u % 6 <= 4 and 1 <= v % 6 <= 4 else (190, 34, 34))
    swatch('dark', lambda u, v: DARK if (u + v) % 7 else DARK_HI)
    swatch('cream', lambda u, v: CREAM)
    swatch('vent', lambda u, v: DARK_LO if v % 3 == 0 else (150, 157, 163) if v % 3 == 1 else (118, 125, 133))
    swatch('sign', lambda u, v: (24, 22, 26))
    # The board on the forehead says where the line belongs, in dots.
    glyphs = {'C': '111100100100111', 'A': '111101111101101', 'P': '111101111100100', 'I': '111010010010111', 'T': '111010010010010', 'O': '111101101101111', 'L': '100100100100111'}
    gx, gy = SWATCH['sign'][0] + 2, SWATCH['sign'][1]
    for i, letter in enumerate('CAPITOL'):
        for n, bit in enumerate(glyphs[letter]):
            if bit == '1':
                px[gx + i * 4 + n % 3, gy + n // 3] = (255, 176, 58, 255)
    glass = Image.new('RGBA', (GLASS_SHEET, GLASS_SHEET), (0, 0, 0, 0))
    gp = glass.load()
    for u in range(GLASS_SHEET):
        for v in range(GLASS_SHEET):
            slant = (u + v) % 34
            colour, alpha = ((206, 240, 248), 118) if slant in (0, 1, 2, 5) else ((126, 186, 206), 74)
            gp[u, v] = noise(rng, colour, 3) + (alpha,)
    return sheet, glass


# the faces

SIDES = {'west': (-1, 0, 0), 'east': (1, 0, 0), 'down': (0, -1, 0), 'up': (0, 1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1)}
LAID = ('body', 'roof', 'skirt')
LIT = ('lamp', 'head', 'tail', 'sign')


def picture(what, side, inner):
    """The name of the picture a face shows."""
    flat = side in ('up', 'down')
    if what in LAID:
        if inner:
            return 'floor' if side == 'up' else 'ceiling' if side == 'down' else 'in_side' if side in ('east', 'west') else 'in_end'
        if flat:
            return 'top' if what == 'roof' and side == 'up' else 'white' if what == 'body' else 'dark'
        return 'side' if side in ('east', 'west') else 'front'
    return what


def uv(name, side, x0, y0, z0, x1, y1, z1):
    """The piece of the sheet for a rectangle, as left, top, right and bottom in pixels. A side with its front to the left is read backwards."""
    if name == 'glass':
        a0, a1, b0, b1 = (z0 - Z0, z1 - Z0, Y1 - y1, Y1 - y0) if side in ('east', 'west') else (x0 - X0, x1 - X0, Y1 - y1, Y1 - y0) if side in ('north', 'south') else (z0 - Z0, z1 - Z0, x0 - X0, x1 - X0)
        return a0 * T, b0 * T, a1 * T, b1 * T
    if name in ('side', 'in_side', 'front', 'in_end'):
        at = {'side': SIDE, 'in_side': IN_SIDE, 'front': FRONT, 'in_end': IN_END}[name]
        a0, a1 = (z0 - Z0, z1 - Z0) if side in ('east', 'west') else (x0 - X0, x1 - X0)
        if side in ('east', 'north'):
            a0, a1 = a1, a0
        return at[0] + a0 * T, at[1] + (Y1 - y1) * T, at[0] + a1 * T, at[1] + (Y1 - y0) * T
    if name in ('top', 'floor', 'ceiling'):
        at = {'top': TOP, 'floor': FLOOR, 'ceiling': CEILING}[name]
        return at[0] + (z0 - Z0) * T, at[1] + (x0 - X0) * T, at[0] + (z1 - Z0) * T, at[1] + (x1 - X0) * T
    at = SWATCH[name]
    if name == 'sign' and side == 'south':
        return at[0] + (x0 - 3) * T, at[1] + (17 - y1) * T, at[0] + (x1 - 3) * T, at[1] + (17 - y0) * T
    w, h = (z1 - z0, y1 - y0) if side in ('east', 'west') else (x1 - x0, y1 - y0) if side in ('north', 'south') else (x1 - x0, z1 - z0)
    return at[0], at[1], at[0] + w * T, at[1] + h * T


def mesh(grid, room):
    """The skin of the cells as elements with one face each. Equal neighbours in a plane become one rectangle."""
    planes = {}
    for (x, y, z), what in grid.items():
        for side, (dx, dy, dz) in SIDES.items():
            n = (x + dx, y + dy, z + dz)
            other = grid.get(n)
            if other is not None and not (other == 'glass' and what != 'glass'):
                continue
            name = picture(what, side, n in room)
            axis = 0 if dx else 1 if dy else 2
            u, v = [(x, y, z)[i] for i in range(3) if i != axis]
            planes.setdefault((side, axis, (x, y, z)[axis], name, what in LIT), set()).add((u, v))
    out = []
    for (side, axis, at, name, lit), todo in sorted(planes.items(), key=lambda e: str(e[0])):
        longest = 48 if name in ('side', 'in_side', 'front', 'in_end', 'top', 'floor', 'ceiling', 'glass') else 16
        while todo:
            u, v = min(todo)
            w = 1
            while (u + w, v) in todo and w < longest:
                w += 1
            h = 1
            while h < longest and all((u + i, v + h) in todo for i in range(w)):
                h += 1
            todo -= {(u + i, v + j) for i in range(w) for j in range(h)}
            lo, hi = [0, 0, 0], [0, 0, 0]
            others = [i for i in range(3) if i != axis]
            face = at + (1 if sum(SIDES[side]) > 0 else 0)
            lo[axis] = hi[axis] = face
            lo[others[0]], hi[others[0]], lo[others[1]], hi[others[1]] = u, u + w, v, v + h
            size = GLASS_SHEET if name == 'glass' else SHEET
            row = {'from': lo, 'to': hi, 'faces': {side: {'uv': [round(c / size * 16, 4) for c in uv(name, side, *lo, *hi)], 'texture': '#glass' if name == 'glass' else '#sheet'}}}
            if side in ('up', 'down') and name in ('top', 'floor', 'ceiling', 'glass'):
                row['faces'][side]['rotation'] = 90 if side == 'up' else 270
            if lit:
                row['light_emission'] = 15
            out.append(row)
    return out


def write(name, elements):
    model = {'textures': {'sheet': 'civilcraft:item/rail/monorail', 'glass': 'civilcraft:item/rail/monorail_glass', 'particle': 'civilcraft:item/rail/monorail'}, 'elements': elements}
    for folder, body in (('models/item/rail', model), ('items/rail', {'model': {'type': 'minecraft:model', 'model': 'civilcraft:item/rail/' + name}})):
        path = os.path.join(ASSETS, folder)
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(body, f, separators=(',', ':'))
            f.write('\n')
    print(name, len(elements), 'faces')
    return model


def look(models, out):
    """A train and its parts from a few sides."""
    from preview import Textures, display_matrix, model_quads, render, sheet as contact
    textures = Textures()

    def turned(model, back=False, shift=0.0):
        # The preview does not know about turned pictures on a face, which only matter for the grain of the roof and the floor.
        quads = []
        for points, uv_, texture, normal in model_quads(model, textures):
            p = np.array(points, dtype=float)
            n = np.array(normal, dtype=float)
            if back:
                p[:, 0], p[:, 2] = 16 - p[:, 0], 16 - p[:, 2]
                n = n * np.array([-1, 1, -1])
            p[:, 2] += shift
            quads.append((p, uv_, texture, n))
        return quads
    step = 9.6 / 3 * 16
    train = turned(models['cab'], shift=step) + turned(models['car']) + turned(models['tail'], True, -step)
    for s in (step, 0, -step):
        train += turned(models['door'], shift=s) + turned(models['door'], True, s)
    single = turned(models['cab']) + turned(models['door']) + turned(models['door'], True)
    shots = [render(train, display_matrix((18, 58, 0)), 1500), render(train, display_matrix((12, 118, 0)), 1500), render(single, display_matrix((14, 28, 0)), 900), render(single, display_matrix((10, 0, 0)), 900)]
    crop = [im.crop(im.getbbox()) for im in shots]
    wide = max(crop[0].width, crop[2].width + crop[3].width + 40)
    high = crop[0].height + crop[1].height + max(crop[2].height, crop[3].height) + 60
    board = Image.new('RGBA', (wide + 40, high + 20), (128, 160, 196, 255))
    y = 20
    for im in crop[:2]:
        board.alpha_composite(im, (20, y))
        y += im.height + 20
    board.alpha_composite(crop[2], (20, y))
    board.alpha_composite(crop[3], (crop[2].width + 60, y))
    board.convert('RGB').save(out)


def main():
    sheet, glass = paint(random.Random(7))
    folder = os.path.join(ASSETS, 'textures', 'item', 'rail')
    os.makedirs(folder, exist_ok=True)
    sheet.save(os.path.join(folder, 'monorail.png'), optimize=True)
    glass.save(os.path.join(folder, 'monorail_glass.png'), optimize=True)
    models = {kind: write(kind, mesh(*cells(kind))) for kind in ('cab', 'car', 'tail')}
    models['door'] = write('door', mesh(*leaf()))
    if len(sys.argv) > 1:
        look(models, sys.argv[1])


if __name__ == '__main__':
    main()
