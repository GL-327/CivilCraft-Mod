"""The joiner's bench: shapes the mason's kit in craft.py does not have. Every one takes the Craft first.

Used by the places_*.py of the older copies. Blocks and mixes are written as craft.py writes them.
"""

import math

from craft import BACK, DIRS, LEFT, RIGHT, full, kin  # noqa: F401


def arc(k, cx, cy, cz, r, a0, a1, block, axis='z', thick=0, squash=1.0):
    """A curve in the plane that faces an axis, in degrees from the right going up."""
    n = max(4, int(r * abs(a1 - a0) / 40))
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        u, v = math.cos(a) * r, math.sin(a) * r * squash
        p = (cx + u, cy + v, cz) if axis == 'z' else (cx, cy + v, cz + u) if axis == 'x' else (cx + u, cy, cz + v)
        if thick:
            k.ball(*p, thick, block)
        else:
            k.set(*p, block)
    return k


def curve(k, points, block, thick=0):
    """A line through several points."""
    for a, b in zip(points, points[1:]):
        k.line(a, b, block, thick)
    return k


def picture(k, x, y, z, rows, key, axis='x', flip=False, deep=1):
    """Something flat drawn in rows from the top down, a letter for each block, with its lower left corner at x, y, z."""
    for j, row in enumerate(reversed(rows)):
        for i, ch in enumerate(row[::-1] if flip else row):
            if ch in key:
                for d in range(deep):
                    k.set(*((x + i, y + j, z + d) if axis == 'x' else (x + d, y + j, z + i)), key[ch])
    return k


LETTERS = {
    'A': '.#. #.# ### #.# #.#', 'B': '##. #.# ##. #.# ##.', 'C': '### #.. #.. #.. ###', 'D': '##. #.# #.# #.# ##.', 'E': '### #.. ##. #.. ###', 'F': '### #.. ##. #.. #..',
    'G': '### #.. #.# #.# ###', 'H': '#.# #.# ### #.# #.#', 'I': '### .#. .#. .#. ###', 'J': '..# ..# ..# #.# ###', 'K': '#.# #.# ##. #.# #.#', 'L': '#.. #.. #.. #.. ###',
    'M': '#...# ##.## #.#.# #...# #...#', 'N': '#..# ##.# #.## #..# #..#', 'O': '### #.# #.# #.# ###', 'P': '### #.# ### #.. #..', 'R': '##. #.# ##. #.# #.#', 'S': '### #.. ### ..# ###',
    'T': '### .#. .#. .#. .#.', 'U': '#.# #.# #.# #.# ###', 'V': '#.# #.# #.# #.# .#.', 'W': '#...# #...# #.#.# ##.## #...#', 'X': '#.# #.# .#. #.# #.#', 'Y': '#.# #.# .#. .#. .#.',
    'Z': '### ..# .#. #.. ###', '0': '### #.# #.# #.# ###', '1': '.#. ##. .#. .#. ###', '2': '### ..# ### #.. ###', '3': '### ..# .## ..# ###', '4': '#.# #.# ### ..# ..#', '5': '### #.. ### ..# ###',
    '6': '### #.. ### #.# ###', '7': '### ..# ..# .#. .#.', '8': '### #.# ### #.# ###', '9': '### #.# ### ..# ###', ' ': '.. .. .. .. ..', '.': '. . . . #'}


def letters(k, x, y, z, text, block, way='south', back=None):
    """Block letters five high for a sign that looks way, its left end at x, z as a reader sees it. Returns how wide it came out."""
    u = 0
    for ch in text:
        rows = LETTERS[ch].split()
        for j, row in enumerate(rows):
            for i, dot in enumerate(row):
                dx, dz = k.way(BACK[way], 0, u + i)
                if dot == '#':
                    k.set(x + dx, y + 4 - j, z + dz, block)
                elif back:
                    k.set(x + dx, y + 4 - j, z + dz, back)
        u += len(rows[0])
        if back:
            dx, dz = k.way(BACK[way], 0, u)
            k.fill(x + dx, y, z + dz, x + dx, y + 4, z + dz, back)
        u += 1
    return u - 1


def recess(k, x, y, z, out, w=2, h=3, glass='glass_pane', deep=1, sill=None, lintel=None, jamb=None, shutters=None):
    """A window set back in a thick wall: x, z is its middle on the face, the glass stands deep blocks in and the way to it is clear."""
    a0 = -((w - 1) // 2)
    for i in range(a0, a0 + w):
        for d in range(deep):
            dx, dz = k.way(out, -d, i)
            k.air(x + dx, y, z + dz, x + dx, y + h - 1, z + dz)
        dx, dz = k.way(out, -deep, i)
        k.fill(x + dx, y, z + dz, x + dx, y + h - 1, z + dz, glass)
        ox, oz = k.way(out, 1, i)
        if sill:
            k.set(x + ox, y - 1, z + oz, '%s[facing=%s,half=top]' % (sill, BACK[out]) if sill.endswith('_stairs') else sill)
        if lintel:
            k.set(x + ox, y + h, z + oz, '%s[facing=%s,half=top]' % (lintel, BACK[out]) if lintel.endswith('_stairs') else lintel)
    for i, d in ((a0 - 1, LEFT[out]), (a0 + w, RIGHT[out])):
        if jamb:
            ox, oz = k.way(out, 1, i)
            k.fill(x + ox, y - 1, z + oz, x + ox, y + h, z + oz, jamb)
        if shutters:
            ox, oz = k.way(out, 1, i)
            k.fill(x + ox, y, z + oz, x + ox, y + h - 1, z + oz, '%s[facing=%s,half=bottom,open=true]' % (shutters, out))
    return k


def hole(k, x, y, z, out, w, h, deep=2):
    """A plain way through a wall, its middle at x, z on the face."""
    a0 = -((w - 1) // 2)
    for i in range(a0, a0 + w):
        for d in range(deep):
            dx, dz = k.way(out, -d, i)
            k.air(x + dx, y, z + dz, x + dx, y + h - 1, z + dz)
    return k


def winding(k, cx, cz, r0, r1, y0, y1, slab, per=10, turn=0.0, rail=None, under=None, clear=3, stringer=None):
    """A stair of half steps round something wide. The first step is at y0 and the last is level with a floor whose blocks are at y1. per is how far one turn climbs,
    turn where the foot is, 0 to 1 from the east by the south. rail stands on the outer edge, stringer is a block under each step."""
    kind = kin(slab, 'slab')
    for x in range(int(cx - r1) - 1, int(cx + r1) + 2):
        for z in range(int(cz - r1) - 1, int(cz + r1) + 2):
            d = math.hypot(x - cx, z - cz)
            if not r0 - 0.35 <= d <= r1 + 0.35:
                continue
            a, n = (math.atan2(z - cz, x - cx) / math.tau - turn) % 1.0, 0
            while (a + n) * per < y1 - y0 + 1:
                half = int((a + n) * per * 2)
                y = y0 + half // 2
                k.air(x, y + 1, z, x, y + clear, z)
                k.set(x, y, z, '%s[type=%s]' % (kind, 'top' if half % 2 else 'bottom'))
                if stringer and half > 1:
                    k.set(x, y - 1, z, stringer)
                if under:
                    k.fill(x, 0, z, x, y - 1, z, under)
                if rail and d > r1 - 0.65:
                    k.set(x, y, z, full(slab)).set(x, y + 1, z, rail)
                n += 1
    return k


def cup(k, x, y, z, r, opens, block, inside='air'):
    """Half a hollow ball with its mouth towards a direction."""
    ox, oz = DIRS[opens]
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            for n in range(-r, r + 1):
                d = math.sqrt(i * i + j * j + n * n)
                if d <= r + 0.3 and i * ox + n * oz <= 0:
                    k.set(x + i, y + j, z + n, block if d > r - 0.75 else inside)
    return k


def sides_hip(k, x0, z0, x1, z1, y, kinds, over=1, stop=None, cap=None, end='stone_bricks'):
    """A roof from four sides with its own stairs on each: kinds maps north, east, south and west to them. Returns the height of its top."""
    s = 0
    while True:
        a, b, c, d = x0 - over + s, x1 + over - s, z0 - over + s, z1 + over - s
        if a > b or c > d:
            return y + s - 1
        if stop is not None and s >= stop or a == b or c == d:
            k.fill(a, y + s, c, b, y + s, d, cap or full(kinds['north']))
            return y + s
        for x in range(a, b + 1):
            k.set(x, y + s, c, kinds['north'] + '[facing=south]').set(x, y + s, d, kinds['south'] + '[facing=north]')
        for z in range(c + 1, d):
            k.set(a, y + s, z, kinds['west'] + '[facing=east]').set(b, y + s, z, kinds['east'] + '[facing=west]')
        if s < over:
            k.ring(x0, y + s, z0, x1, y + s, z1, end)
        s += 1


def corbel(k, x0, z0, x1, z1, y, stairs):
    """A course of stairs upside down one block outside a box, to carry what stands out over it."""
    x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
    for x in range(x0, x1 + 1):
        k.set(x, y, z0 - 1, stairs + '[facing=south,half=top]').set(x, y, z1 + 1, stairs + '[facing=north,half=top]')
    for z in range(z0, z1 + 1):
        k.set(x0 - 1, y, z, stairs + '[facing=east,half=top]').set(x1 + 1, y, z, stairs + '[facing=west,half=top]')
    return k


def umbrella(k, x, y, z, h, r, one, two=None, post='spruce_fence', tip='lightning_rod', ribs=8, dome=0.55):
    """An open umbrella on its stick, its cloth in two colours of wedge."""
    top = y + h + int(r * dome)
    k.fill(x, y, z, x, top, z, post)
    for i in range(-r - 1, r + 2):
        for j in range(-r - 1, r + 2):
            d = math.hypot(i, j)
            if d <= r + 0.35:
                yy = round(y + h + r * dome * (1 - (d / r) ** 2))
                wedge = int((math.atan2(j, i) / math.tau * ribs) % ribs) % 2
                k.set(x + i, yy, z + j, two if two and wedge else one)
                if d > 0.5 and yy < top and d < r - 0.5 and round(y + h + r * dome * (1 - ((d + 1) / r) ** 2)) < yy - 1:
                    k.set(x + i, yy - 1, z + j, two if two and wedge else one)
    if tip:
        k.set(x, top + 1, z, tip)
    return k


def slope(k, x0, z0, x1, z1, y0, y1, block, axis='x', top=None):
    """A solid bank that climbs from y0 at its first edge to y1 at its last along an axis, half steps on its top when top is a slab."""
    n = abs(x1 - x0) if axis == 'x' else abs(z1 - z0)
    for i in range(n + 1):
        h = y0 + (y1 - y0) * i / max(1, n)
        for w in range(min(z0, z1), max(z0, z1) + 1) if axis == 'x' else range(min(x0, x1), max(x0, x1) + 1):
            x, z = (x0 + (i if x1 >= x0 else -i), w) if axis == 'x' else (w, z0 + (i if z1 >= z0 else -i))
            k.fill(x, 0, z, x, int(h), z, block)
            if top and h - int(h) >= 0.5:
                k.set(x, int(h) + 1, z, kin(top, 'slab') + '[type=bottom]')
    return k


def field(k, shape, y=0, keep=None):
    """Ground that rises and falls: shape(x, z) gives (height, block) or None for each column, height 0 being the ground course."""
    sx, _, sz = k.size
    for x in range(sx):
        for z in range(sz):
            got = shape(x, z)
            if got and (keep is None or keep(x, z)):
                h, block = got
                under = block[1] if isinstance(block, tuple) else block
                k.fill(x, y, z, x, y + h, z, under)
                if isinstance(block, tuple):
                    k.set(x, y + h, z, block[0])
    return k


def ragged(k, x, z, depth=5.0, seed=0.0):
    """How far a column is inside a yard with a wandering rim: over 0 is in."""
    sx, _, sz = k.size
    ex, ez = min(x, sx - 1 - x), min(z, sz - 1 - z)
    d = min(ex, ez) if max(ex, ez) > depth * 2 and min(ex, ez) > depth * 2 else min(ex, ez, depth * 2 - math.hypot(max(0, depth * 2 - ex), max(0, depth * 2 - ez)))
    return d - depth * 0.45 + depth * 0.4 * math.sin(x * 0.31 + seed) * math.cos(z * 0.27 + seed * 2) + depth * 0.25 * math.sin((x + z) * 0.53 + seed)


def candles(k, x, y, z, n=3, colour=''):
    return k.set(x, y, z, '%scandle[candles=%d,lit=true]' % (colour + '_' if colour else '', n))


def laid(k, x, y, z, w, d, wood, chairs, places, colour=''):
    """A table with chairs at some of its places and a cup or a candle for each: places is a string with a letter for each seat, north side first. c is laid with a cup, p a pot,
    e an empty chair pushed back, . nothing."""
    k.table(x, y, z, w, d, wood)
    for i, ch in enumerate(places):
        side, u = divmod(i, w)
        if ch == '.':
            continue
        cz, tz, way = (z - 1, z, 'south') if side == 0 else (z + d, z + d - 1, 'north')
        k.chair(x + u, y, cz, way, chairs)
        if ch == 'c':
            k.set(x + u, y + 1, tz, (colour + '_' if colour else '') + 'candle[candles=1,lit=false]')
        elif ch == 'p':
            k.set(x + u, y + 1, tz, 'flower_pot')
    return k


def cart(k, x, y, z, way, wood='spruce', load=(), wheel='spruce_trapdoor'):
    """A hand cart three long: its bed, wheels of trapdoors on both sides, shafts in front and a load."""
    for i in range(3):
        for j in range(2):
            dx, dz = k.way(way, -i, j)
            k.set(x + dx, y, z + dz, wood + '_slab[type=top]')
            if load and k.rng.random() < 0.8:
                k.set(x + dx, y + 1, z + dz, k.rng.choice(load))
    for i in (0, 2):
        for j, side in ((-1, LEFT[way]), (2, RIGHT[way])):
            dx, dz = k.way(way, -i, j)
            k.set(x + dx, y, z + dz, '%s[facing=%s,half=bottom,open=true]' % (wheel, side))
    for j in (0, 1):
        dx, dz = k.way(way, 1, j)
        k.set(x + dx, y, z + dz, wood + '_fence')
    return k
