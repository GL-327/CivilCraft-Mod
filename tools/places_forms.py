"""Forms the mason's kit has none of: a skin round any shape, lettering in blocks, mirror images, canvas, strings of bulbs and the small
things people leave lying about. Used by the places of Fairground, Dry Sea, Bonewood, Cold Fire, Doors and The Bottom."""

import math
import re

from craft import BACK, DIRS, LEFT, RIGHT, whole

SIX = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
FONT = {'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110', 'E': '111100110100111', 'F': '111100110100100', 'G': '011100101101011', 'H': '101101111101101',
        'I': '111010010010111', 'J': '001001001101010', 'K': '101101110101101', 'L': '100100100100111', 'M': '101111111101101', 'N': '110101101101101', 'O': '010101101101010', 'P': '110101110100100',
        'Q': '010101101110011', 'R': '110101110101101', 'S': '011100010001110', 'T': '111010010010010', 'U': '101101101101111', 'V': '101101101101010', 'W': '101101111111101', 'X': '101101010101101',
        'Y': '101101010010010', 'Z': '111001010100111', '0': '111101101101111', '1': '010110010010111', '2': '110001010100111', '3': '110001010001110', '4': '101101111001001', '5': '111100110001110',
        '6': '011100111101111', '7': '111001010010010', '8': '111101111101111', '9': '111101111001110', ' ': '000000000000000', '-': '000000111000000', '.': '000000000000010', '/': '001001010100100'}


def shell(k, box, inside, block, fill='air'):
    """A skin one block thick round every cell inside(x, y, z) says yes to. block may be a function of the place, fill None leaves the middle. Returns the cells."""
    x0, y0, z0, x1, y1, z1 = box
    cells = {(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1) if inside(x, y, z)}
    for x, y, z in sorted(cells):
        rim = any((x + a, y + b, z + c) not in cells for a, b, c in SIX)
        what = (block(x, y, z) if callable(block) else block) if rim else fill
        if what is not None:
            k.set(x, y, z, what)
    return cells


def each(k, box, fn):
    """Asks fn(x, y, z) for every cell of a box and sets what it answers. None leaves the cell alone."""
    x0, y0, z0, x1, y1, z1 = box
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                what = fn(x, y, z)
                if what is not None:
                    k.set(x, y, z, what)
    return k


def pixels(text):
    """The lit cells (column, row from the top) of a line of letters three wide and five high, and how wide it is."""
    return {(n * 4 + q % 3, q // 3) for n, ch in enumerate(text) for q, bit in enumerate(FONT[ch]) if bit == '1'}, len(text) * 4 - 1


def letters(k, text, x, y, z, way, block, board=None, middle=True):
    """Letters on a face that looks way, their top row at y. x, z is the middle of the line, or its left end as a reader sees it. board fills what is round them."""
    lit, wide = pixels(text)
    dx, dz = DIRS[RIGHT[BACK[way]]]
    off = -(wide // 2) if middle else 0
    for i in range(-1 if board else 0, wide + (1 if board else 0)):
        for j in range(-1 if board else 0, 6 if board else 5):
            what = block if (i, j) in lit else board
            if what:
                k.set(x + dx * (i + off), y - j, z + dz * (i + off), what)
    return k


def flipped(block):
    """A block as its reflection in water shows it."""
    swap = {'top': 'bottom', 'bottom': 'top', 'upper': 'lower', 'lower': 'upper', 'up': 'down', 'down': 'up'}
    block = re.sub(r'(half|type|facing)=(top|bottom|upper|lower|up|down)\b', lambda m: m.group(1) + '=' + swap[m.group(2)], block)
    return re.sub(r'hanging=(true|false)', lambda m: 'hanging=' + ('false' if m.group(1) == 'true' else 'true'), block)


def reflect(k, plane, lowest=0, keep=lambda name: True):
    """Hangs the image of everything over a level under it."""
    for (x, y, z), role in sorted(k.b.grid.items()):
        to = 2 * plane - y
        if y > plane and to >= lowest and role != 'air':
            block = k.b.palette[role].replace('minecraft:', '').replace('civilcraft:', 'cc:')
            if keep(block.split('[')[0]):
                k.set(x, to, z, flipped(block))
    return k


def sheet(k, box, height, block, floor=1, thick=1):
    """Cloth or skin over a plan: height(x, z) is its top or None, and it hangs down far enough at every step to let no light through."""
    x0, z0, x1, z1 = box
    tops = {(x, z): height(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}
    for (x, z), h in tops.items():
        if h is None:
            continue
        low = min([tops.get((x + dx, z + dz)) for dx, dz in DIRS.values() if tops.get((x + dx, z + dz)) is not None] or [h])
        for y in range(max(floor, min(round(h) - thick + 1, round(low) + 1)), round(h) + 1):
            k.set(x, y, z, block(x, y, z) if callable(block) else block)
    return tops


def festoon(k, a, b, sag=2, bulb='shroomlight', every=4, flags=None):
    """A string of bulbs between two points, with cloth flags under it when some are given."""
    n = int(max(abs(b[0] - a[0]), abs(b[2] - a[2]), 1))
    axis = 'x' if abs(b[0] - a[0]) >= abs(b[2] - a[2]) else 'z'
    for i in range(n + 1):
        t = i / n
        p = (round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t - math.sin(t * math.pi) * sag), round(a[2] + (b[2] - a[2]) * t))
        k.soft(*p, bulb if i % every == every // 2 else 'iron_chain[axis=%s]' % axis)
        if flags and i % 2 and i % every != every // 2:
            k.soft(p[0], p[1] - 1, p[2], flags[(i // 2) % len(flags)])
    return k


def plush(k, x, y, z, way, colour, ears='button'):
    """A prize: a stuffed something two high with a face."""
    k.set(x, y, z, colour + '_wool').set(x, y + 1, z, colour + '_wool')
    dx, dz = DIRS[way]
    if k.empty(x + dx, y + 1, z + dz):
        k.set(x + dx, y + 1, z + dz, 'polished_blackstone_button[face=wall,facing=%s]' % way)
    return k


def gear(k, cx, cy, cz, r, axis, block, tooth, hub='iron_block', holes=5):
    """A solid cog with teeth and round holes in it."""
    for u in range(-r - 1, r + 2):
        for v in range(-r - 1, r + 2):
            d, a = math.hypot(u, v), math.atan2(v, u)
            p = (cx, cy + v, cz + u) if axis == 'x' else (cx + u, cy + v, cz) if axis == 'z' else (cx + u, cy, cz + v)
            hole = r > 3 and any(math.hypot(u - math.cos(q) * r * 0.55, v - math.sin(q) * r * 0.55) < r * 0.2 for q in (math.tau * i / holes for i in range(holes)))
            if d <= 0.8:
                k.set(*p, hub)
            elif d <= r + 0.2 and not hole:
                k.set(*p, block)
            elif r < d <= r + 1.25 and math.cos(a * round(r * 1.7)) > 0.1:
                k.set(*p, tooth)
    return k


def stand_on(k, x, z, top=60, low=1):
    """The first free block over whatever stands highest at a column under top."""
    for y in range(top, low - 1, -1):
        if not k.empty(x, y - 1, z) and whole(k.get(x, y - 1, z) or ''):
            return y
    return low


def winding(k, cx, cz, y0, y1, slab, post, turn=0):
    """A square stair three by three round a post, half a step to a cell. The first step is at y0 and the last is level with a floor whose blocks are at y1."""
    ring = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    k.air(cx - 1, y0, cz - 1, cx + 1, y1 + 3, cz + 1).fill(cx, y0, cz, cx, y1 + 1, cz, post)
    for i in range(2 * (y1 + 1 - y0)):
        dx, dz = ring[(i + turn) % 8]
        k.set(cx + dx, y0 + i // 2, cz + dz, '%s_slab[type=%s]' % (slab, 'top' if i % 2 else 'bottom'))
    return k


def footing(k, block):
    """Ground under whatever stands at y 1 with nothing below it."""
    for (x, y, z), role in sorted(k.b.grid.items()):
        if y == 1 and role != 'air' and k.b.grid.get((x, 0, z)) is None:
            k.set(x, 0, z, block)
    return k


def wagon(k, x, z, axis, body, trim, roof, cage=False, n=9):
    """A show wagon n long on four wheels with a bowed roof, closed or with bars to look through. x, z is its low corner, five deep."""
    def at(u, y, v):
        return (x + u, y, z + v) if axis == 'x' else (x + v, y, z + u)
    for u in range(n):
        for v in range(1, 4):
            k.set(*at(u, 2, v), trim)
            for y in range(3, 7):
                side, end = v in (1, 3), u in (0, n - 1)
                k.set(*at(u, y, v), trim if (side and end) or y == 6 and (side or end) else 'iron_bars' if cage and side else body if side or end else 'air')
        for v in range(0, 5):
            k.set(*at(u, 7 if v in (1, 2, 3) else 6, v), roof if v in (1, 2, 3) or u % 2 == 0 else trim)
        k.set(*at(u, 8, 2), roof)
    for u in (1, n - 2):
        for v in (0, 4):
            for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k.set(*at(u + a, 2 + b, v), 'stripped_dark_oak_log[axis=%s]' % ('z' if axis == 'x' else 'x') if a == b == 0 else 'dark_oak_planks')
    k.set(*at(-1, 2, 2), 'dark_oak_fence').set(*at(-2, 2, 2), 'dark_oak_fence').set(*at(-2, 1, 2), 'dark_oak_fence')
    if not cage:
        for u in (n // 2 - 1, n // 2, n // 2 + 1):
            k.set(*at(u, 4, 3), 'glass_pane').set(*at(u, 4, 1), 'glass_pane')
        k.set(*at(1, 3, 2), 'barrel[facing=up]').set(*at(1, 4, 2), 'lantern').set(*at(n - 2, 3, 2), 'red_wool')
    else:
        k.set(*at(2, 3, 2), 'hay_block').set(*at(n - 3, 3, 2), 'hay_block').set(*at(4, 3, 2), 'cauldron')
    return k
