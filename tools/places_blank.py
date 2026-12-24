"""The places of Blank (B4), a page that is drawing itself and was left alone with the pencils. A house that has half come out of its picture, a recorder that ran until
the line went flat, a tower that is stone at the foot and pencil at the top, the desk under the lamp where the First Draft got up, a waste basket full of houses that
came out wrong and the last reading, folded and thrown. copy_013.py calls draw(c).

White paper, black ink, grey pencil, dark desk wood and one red pencil. cc:pencil_mark goes over to ink by itself when somebody comes near, so it is kept for lines."""

import math
import random

from craft import BACK, DIRS
from joinery import cart
from places_forms import gear, pixels
from places_kilnworld import Potter, finish
from places_stoppedstorm import limb

TAU = math.tau
PAPER = {'cc:blank_paper': 5, 'smooth_quartz': 2}
SHEET = 'cc:blank_paper'
INK, LEAD, HATCH = 'cc:drawn_ink', 'cc:pencil_mark', 'cc:cross_hatch'
RED = 'red_concrete'
OAK = {'dark_oak_planks': 5, 'stripped_dark_oak_wood[axis=y]': 2}
BEAM = 'stripped_dark_oak_wood[axis=y]'
BLACK = {'black_concrete': 5, 'cc:drawn_ink': 2, 'polished_blackstone': 1}
LAID = {'cc:blank_paper': 8, 'smooth_quartz': 1, 'cc:pencil_mark': 1}


def rod(k, a, b, r, fn):
    """Everything within r of a line from a to b: fn(along, off, turn) names the block, along and off in blocks and turn from 0 to 1 round the line, or None."""
    long = math.dist(a, b)
    d = [(b[i] - a[i]) / long for i in range(3)]
    side = (d[2], 0.0, -d[0]) if abs(d[1]) < 0.99 else (d[1], -d[0], 0.0)
    n = math.sqrt(sum(v * v for v in side))
    side = [v / n for v in side]
    up = [side[1] * d[2] - side[2] * d[1], side[2] * d[0] - side[0] * d[2], side[0] * d[1] - side[1] * d[0]]
    lo = [math.floor(min(a[i], b[i]) - r - 1) for i in range(3)]
    hi = [math.ceil(max(a[i], b[i]) + r + 1) for i in range(3)]
    for x in range(lo[0], hi[0] + 1):
        for y in range(max(0, lo[1]), hi[1] + 1):
            for z in range(lo[2], hi[2] + 1):
                p = (x - a[0], y - a[1], z - a[2])
                t = sum(p[i] * d[i] for i in range(3))
                if not -0.5 <= t <= long + 0.5:
                    continue
                u, v = sum(p[i] * side[i] for i in range(3)), sum(p[i] * up[i] for i in range(3))
                off = math.hypot(u, v)
                if off <= r + 0.5:
                    block = fn(t, off, math.atan2(v, u) / TAU % 1.0)
                    if block:
                        k.set(x, y, z, block)
    return k


def pencil(k, tip, end, r=1.6, body=('black_concrete', 'polished_blackstone'), lead=INK, band='iron_block', rubber='red_wool', cone=7):
    """A pencil that lies from its tip to its end: lead, bare wood, a painted body with six sides, a tin band and a rubber."""
    long = math.dist(tip, end)

    def part(t, off, turn):
        if t < cone:
            if off > r * t / cone + 0.35:
                return None
            return lead if t < cone * 0.35 else 'stripped_birch_wood[axis=y]' if (t < cone - 1 or int(turn * 12) % 2) else body[0]
        if off > r + 0.2:
            return None
        if t > long - 2.2:
            return rubber
        if t > long - 4.4:
            return band
        return body[int(turn * 6) % len(body)]
    return rod(k, tip, end, r, part)


def folded(k, cx, cy, cz, r, block, crease, seed, hollow=None, clip=None):
    """A crumpled ball of paper: flat facets with a crease where two of them meet. hollow leaves a room with walls that thick and gives back its cells. clip(x, y, z) is how far
    a place is outside of whatever the ball is pressed into."""
    rnd = random.Random(seed)
    faces, inside = [], set()
    for i in range(26):
        t = 1 - 2 * (i + 0.5) / 26
        a = i * 2.399963 + rnd.uniform(-0.35, 0.35)
        s = math.sqrt(1 - t * t)
        faces.append((s * math.cos(a), t, s * math.sin(a), rnd.uniform(0.8, 1.0) * r))
    for x in range(max(0, int(cx - r) - 1), int(cx + r) + 2):
        for y in range(max(0, int(cy - r) - 1), int(cy + r) + 2):
            for z in range(max(0, int(cz - r) - 1), int(cz + r) + 2):
                p = x - cx, y - cy, z - cz
                over = sorted((p[0] * f[0] + p[1] * f[1] + p[2] * f[2] - f[3] for f in faces), reverse=True)
                out = max(over[0], clip(x, y, z)) if clip else over[0]
                if out > 0:
                    continue
                if hollow is not None and out < -hollow:
                    k.set(x, y, z, 'air')
                    inside.add((x, y, z))
                else:
                    k.set(x, y, z, crease if over[0] - over[1] < (0.42 if r > 4 else 0.16) and over[0] > -1.1 else block)
    return inside


def scribble(k, cx, cy, cz, r, block, seed=0, loops=5, trunk=None):
    """A crown that is one line gone round and round, on a trunk of the same line when trunk is the height it starts at."""
    rnd = random.Random(seed)
    for _ in range(loops):
        a, b = rnd.uniform(0, TAU), rnd.uniform(-0.9, 0.9)
        rr = r * rnd.uniform(0.72, 1.0)
        off = [rnd.uniform(-0.18, 0.18) * r for _ in range(3)]
        for j in range(int(rr * 10)):
            t = TAU * j / int(rr * 10)
            u, v = math.cos(t) * rr, math.sin(t) * rr * 0.86
            k.soft(cx + off[0] + u * math.cos(a) - v * math.sin(b) * math.sin(a), cy + off[1] + v * math.cos(b), cz + off[2] + u * math.sin(a) + v * math.sin(b) * math.cos(a), block)
    if trunk is not None:
        for y in range(trunk, int(cy) + 1):
            k.set(cx + 0.7 * math.sin(y * 0.6 + seed), y, cz + 0.6 * math.cos(y * 0.5 + seed), block)
    return k


def askew(k, middle, along, up, half, fn):
    """A box that lies any way it likes: along and up are the directions of its first two sides and half its three half sizes. fn(u, v, w) names the block in the box's own
    frame, or None."""
    def unit(v):
        n = math.sqrt(sum(q * q for q in v))
        return [q / n for q in v]
    a = unit(along)
    dot = sum(a[i] * up[i] for i in range(3))
    b = unit([up[i] - a[i] * dot for i in range(3)])
    e = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    far = [sum(abs((a, b, e)[j][i]) * half[j] for j in range(3)) + 1 for i in range(3)]
    for x in range(math.floor(middle[0] - far[0]), math.ceil(middle[0] + far[0]) + 1):
        for y in range(max(0, math.floor(middle[1] - far[1])), math.ceil(middle[1] + far[1]) + 1):
            for z in range(math.floor(middle[2] - far[2]), math.ceil(middle[2] + far[2]) + 1):
                p = x - middle[0], y - middle[1], z - middle[2]
                q = [sum(p[i] * f[i] for i in range(3)) for f in (a, b, e)]
                if all(abs(q[i]) <= half[i] + 0.05 for i in range(3)):
                    block = fn(*q)
                    if block:
                        k.set(x, y, z, block)
    return k


def carton(k, x, y, z, w=3, h=3, d=3, tag=None):
    """A box of files with its lid on and, with tag, a red label on the side that looks there."""
    k.fill(x, y, z, x + w - 1, y + h - 2, z + d - 1, {'white_concrete': 3, 'cc:blank_paper': 2}).fill(x, y + h - 1, z, x + w - 1, y + h - 1, z + d - 1, 'light_gray_concrete')
    if tag:
        dx, dz = DIRS[tag]
        k.set(x + w // 2 + dx * (w // 2), y + (h - 1) // 2, z + d // 2 + dz * (d // 2), RED)
    return k


def figure(k, x, y, z, rows, block, way='x'):
    """Something flat drawn in rows from the top down, its lower left corner at x, y, z, standing by itself."""
    for j, row in enumerate(reversed(rows)):
        for i, ch in enumerate(row):
            if ch != '.':
                k.set(*((x + i, y + j, z) if way == 'x' else (x, y + j, z + i)), block if ch == '#' else {'r': RED, 'w': 'white_concrete', 'g': LEAD, 'k': INK}[ch])
    return k


# 1. The Sketched House

def sketch_house(c):
    """An easel with a picture of a house on it. The left half is still a drawing. The right half has come out."""
    k = Potter(c.build('blank_sketch_house', (58, 58, 46), 'a house the page drew for itself and never finished. It stands on an easel and the left half of it is still on the paper. The right half '
                       'has come out, down to the hooks for the coats. The people it drew for it were never filled in at all, and the one who was looked for a kitchen, found none and drew his own on the back'))
    M, E, F = 29, 46, 31                                  # the cut, the east wall and the front wall

    def face(y):
        """Where the front of the sheet is at a height: it leans back a little."""
        return 17 - (y - 6) // 9

    # The easel: two legs in front of the light, one behind and a head that holds the sheet.
    for x0, x1 in ((7, 26), (51, 32)):
        rod(k, (x0, 0, 17), (x1, 56, 10), 1.3, lambda t, off, turn: BEAM)
    rod(k, (29, 0, 1), (29, 54, 10), 1.3, lambda t, off, turn: BEAM)
    k.fill(23, 53, 9, 35, 55, 11, OAK).fill(27, 56, 9, 31, 57, 11, 'black_concrete').set(29, 56, 12, 'iron_block')
    # The sheet.
    for y in range(6, 50):
        z = face(y)
        k.fill(4, y, z - 1, 53, y, z, SHEET)
    for x in range(5, 53):
        k.set(x, 7, face(7), LEAD).set(x, 48, face(48), LEAD)
    for y in range(8, 48):
        k.set(5, y, face(y), LEAD).set(52, y, face(y), LEAD)
    # One corner has come loose and curls forward.
    for y in range(41, 50):
        for x in range(4, 54):
            d = (x - 53) + (y - 49)
            if d > -7:
                k.air(x, y, face(y) - 1, x, y, face(y))
    for x in range(46, 54):
        for y in range(41, 50):
            if x + y <= 95:
                edge = x + y == 95 or x == 46 or y == 41
                k.set(x, y, face(y) + 1, 'light_gray_concrete' if edge else 'white_concrete')
    # The clip that holds it.
    k.fill(26, 48, 13, 32, 51, 14, 'black_concrete').fill(27, 51, 12, 31, 52, 13, 'iron_block')

    # The tray.
    k.fill(1, 4, 13, 56, 5, 22, OAK).fill(1, 4, 23, 56, 4, 23, 'dark_oak_stairs[facing=north,half=top]').fill(1, 6, 22, 28, 6, 22, 'dark_oak_slab[type=bottom]')
    for x in (3, 15, 27, 42, 54):
        for j in range(4):
            k.fill(x, 3 - j, 15 + 0, x, 3 - j, 21 - j * 2, BEAM)

    # what is on the paper
    def draw(points, block=INK, wide=1):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
            for i in range(n + 1):
                x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
                for w in range(wide):
                    if not k.empty(x, y + w, face(y + w)):
                        k.set(x, y + w, face(y + w), block)

    def ring(cx, cy, r, block=INK, a0=0.0, a1=1.0):
        draw([(cx + math.cos(TAU * (a0 + (a1 - a0) * i / 40)) * r, cy + math.sin(TAU * (a0 + (a1 - a0) * i / 40)) * r) for i in range(41)], block)
    # The line of the hills goes behind the house and comes out on the other side of it.
    hills = [(x, 13 + 3 * math.sin(x * 0.21) + 1.6 * math.sin(x * 0.5 + 1)) for x in range(6, 52)]
    draw([p for p in hills if p[0] < 11], LEAD)
    draw([p for p in hills if p[0] > 45], LEAD)
    # A sun, in the one red there is.
    ring(13, 40, 4, RED)
    for i in range(10):
        a = TAU * i / 10 + 0.2
        draw([(13 + math.cos(a) * 5.6, 40 + math.sin(a) * 5.6), (13 + math.cos(a) * 7.4, 40 + math.sin(a) * 7.4)], RED)
    # The left half of the house: its wall, its roof in two lines, the hatching under the eaves and its windows.
    draw([(12, 6), (12, 18)])
    draw([(10, 17), (M, 36)], INK, 2)
    draw([(14, 19), (M - 1, 33)], LEAD)
    draw([(12, 6), (M, 6)])
    for x in range(14, M):
        for y in range(x + 1, x + 5):
            if (x + y) % 3 == 0:
                draw([(x, y), (x, y)], LEAD)
    for x0, y0, x1, y1 in ((15, 8, 20, 12), (23, 8, 27, 12), (15, 14, 19, 16), (23, 20, 27, 25)):
        draw([(x0, y0), (x0, y1), (x1, y1), (x1, y0), (x0, y0)])
        draw([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)])
        draw([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)])
        for x in range(x0 + 1, x1):
            for y in range(y0 + 1, y1):
                if k.get(x, y, face(y)) not in ('drawn_ink',):
                    k.set(x, y, face(y), 'white_concrete')
    # Its chimney and a scribble of smoke that is pencil already and nothing further on.
    draw([(17, 25), (17, 32), (21, 32), (21, 29)])
    draw([(19 + 2.4 * math.sin(i * 0.8), 33 + i * 0.45) for i in range(18)], LEAD)
    # A tree that was one line and never let go of the paper.
    draw([(8, 8), (8, 16)], INK)
    draw([(8 + (1.0 + 1.9 * math.sin(i * 0.33)) * math.cos(i * 0.9), 19 + (1.2 + 2.6 * math.sin(i * 0.33)) * math.sin(i * 0.9)) for i in range(22)], INK)
    for x, y in ((24, 43), (28, 45), (33, 42)):
        draw([(x - 2, y + 1), (x - 1, y), (x, y + 1)], INK)
        draw([(x, y + 1), (x + 1, y), (x + 2, y + 1)], INK)

    draw([(35, 38), (36, 40), (38, 41), (39, 43), (41, 44), (43, 43), (45, 43), (46, 41), (48, 40), (48, 38), (46, 37), (43, 38), (40, 37), (37, 37), (35, 38)], INK)
    # The wrong side of it: two battens, and somebody practising. A kettle, a fork and a knife, none of them ever seen by the one who drew them.
    for y in (11, 12, 44, 45):
        k.fill(6, y, face(y) - 2, 51, y, face(y) - 2, OAK)

    def behind(points, block=INK):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
            for i in range(n + 1):
                x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
                k.set(x, y, face(y) - 1, block)
    behind([(6, 24), (7, 22), (13, 22), (14, 24), (13, 28), (11, 30), (9, 30), (7, 28), (6, 24)])
    behind([(14, 25), (16, 28), (17, 28)])
    behind([(8, 31), (9, 34), (12, 34), (13, 31)])
    behind([(10, 31), (10, 32)], RED)
    behind([(46, 16), (46, 25)])
    behind([(44, 31), (44, 27), (46, 25), (48, 27), (48, 31)])
    behind([(46, 26), (46, 31)])
    behind([(50, 16), (50, 32), (52, 29), (52, 24), (50, 23)])

    # what has come out of it: sketch books for a footing, five courses high
    for y, (x0, z0, x1, z1), cover in ((1, (28, 21, 50, 35), 'black_concrete'), (3, (29, 20, 49, 33), RED)):
        k.fill(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, {'smooth_quartz': 3, 'calcite': 1})
        k.fill(x0, y + 1, z0, x1, y + 1, z1, cover).fill(x0, y, z0, x0, y, z1, cover)
        k.fill(x0, 0, z0, x1, 0, z1, 'black_concrete' if y == 1 else SHEET)
    k.fill(30, 5, 18, 48, 5, 32, PAPER)

    WALL = PAPER
    top = lambda x: 17 + (48 - x)  # noqa: E731  the roof over a column

    def boards(x):
        """The floor is paper at the cut and wood by the time it reaches the hearth."""
        return {'cc:blank_paper': 4, 'cc:pencil_mark': 1} if x < 34 else {'birch_planks': 3, 'cc:blank_paper': 2} if x < 38 else {'birch_planks': 6, 'stripped_birch_wood[axis=x]': 1}
    for y in (5, 11, 17):
        for x in range(M + 1, E):
            k.fill(x, y, face(y) + 1, x, y, F - 1, boards(x))
        if y > 5:
            for z in range(20, F, 3):
                k.fill(M + 1, y - 1, z, E - 1, y - 1, z, 'cc:drawn_ink')
                k.air(M + 4, y - 1, z, E - 4, y - 1, z)
                k.fill(M + 1, y - 1, z, M + 3, y - 1, z, LEAD).fill(E - 3, y - 1, z, E - 1, y - 1, z, 'stripped_birch_log[axis=x]')
    # The front, two deep, with ink along every edge.
    for x in range(M, E + 1):
        for y in range(6, top(x)):
            k.set(x, y, F, WALL if y < 18 else HATCH if y > top(x) - 4 else WALL)
        k.set(x, 6, F + 1, 'polished_blackstone').set(x, 7, F + 1, 'black_concrete_slab[type=bottom]')
        k.set(x, 11, F + 1, 'white_concrete_slab[type=top]').set(x, 17, F + 1, 'black_concrete_stairs[facing=north,half=top]')
    for x in (E,):
        k.fill(x, 6, F + 1, x, 17, F + 1, INK)
    k.fill(M, 6, F, M, 35, F, INK).fill(M, 6, F + 1, M, 11, F + 1, INK)
    # The side in the shade.
    for z in range(17, F + 1):
        for y in range(6, 19):
            if z > face(y):
                k.set(E, y, z, HATCH if (y > 8 or z < 22) else WALL)
        if z > 17:
            k.set(E + 1, 6, z, 'polished_blackstone').set(E + 1, 7, z, 'black_concrete_slab[type=bottom]')
            k.set(E + 1, 11, z, 'white_concrete_slab[type=top]')
    for z in (18, F):
        k.fill(E + 1, 6, z, E + 1, 17, z, INK)
    # Windows with frames of ink, sills and red curtains.
    for x in (39, 43):
        for y in (8, 13):
            k.window(x, y, F, 'south', 2, 3, 'glass_pane', 'white_concrete_stairs', None)
            k.fill(x - 1, y + 3, F + 1, x + 2, y + 3, F + 1, 'black_concrete_slab[type=bottom]')
            for u in (x - 1, x + 2):
                k.fill(u, y, F + 1, u, y + 2, F + 1, 'dark_oak_trapdoor[facing=south,half=bottom,open=true]')
    k.window(34, 13, F, 'south', 2, 3, 'glass_pane', 'white_concrete_stairs', None).fill(33, 16, F + 1, 36, 16, F + 1, 'black_concrete_slab[type=bottom]')
    for x, y in ((33, 21), (34, 20), (35, 20), (36, 21), (36, 22), (35, 23), (34, 23), (33, 22)):
        k.set(x, y, F + 1, 'black_concrete')
    k.fill(34, 21, F, 35, 22, F, 'glass_pane')
    for z in (20, 28):
        for y in (8, 13):
            for w in (0, 1):
                k.fill(E, y, z + w, E, y + 2, z + w, 'glass_pane')
                k.set(E + 1, y - 1, z + w, 'white_concrete_stairs[facing=west,half=top]')
            k.fill(E + 1, y + 3, z - 1, E + 1, y + 3, z + 2, 'black_concrete_slab[type=bottom]')
    # The door is the only thing on the front that was coloured in.
    k.fill(32, 6, F, 37, 10, F, INK).fill(33, 6, F + 1, 36, 6, F + 1, 'air')
    k.air(33, 6, F, 36, 9, F).fill(33, 6, F, 33, 9, F, RED).fill(36, 6, F, 36, 9, F, RED).fill(34, 8, F, 35, 9, F, RED)
    k.door(35, 6, F, 'south', 'mangrove_door', double=True, opened=True)
    k.fill(32, 10, F + 1, 37, 10, F + 2, 'red_concrete_stairs[facing=north,half=top]').fill(32, 11, F + 1, 37, 11, F + 1, 'black_concrete_slab[type=bottom]')
    k.set(32, 6, F + 1, 'potted_red_tulip').set(37, 6, F + 1, 'potted_red_tulip')
    # The roof: tiles as far as the pen got, then only the rafters.
    for x in range(M, 49):
        y = top(x)
        back = face(y) + 1
        for z in range(back, F + 3):
            if y < 29:
                k.set(x, y, z, ('polished_blackstone_brick_stairs' if (x + z // 3) % 3 else 'black_concrete_stairs') + '[facing=west]')
                if x < 46:
                    k.set(x, y - 1, z, 'black_concrete_stairs[facing=east,half=top]')
            elif z in (back, F, F + 1, F + 2) or (z - 17) % 4 == 0:
                k.set(x, y, z, INK if z >= F else LEAD).set(x, y - 1, z, INK if z >= F else LEAD)
        if y in (33,):
            k.fill(x, y - 1, back, x, y - 1, F, LEAD)
    for z in range(face(36) + 1, F + 3):
        k.set(M, 36, z, INK)
    k.fill(47, 16, 18, 48, 16, F + 1, 'black_concrete_slab[type=top]')
    # A chimney with red in its brick, up the side that has a side.
    BRICK = {'red_terracotta': 4, 'bricks': 3, 'red_concrete': 1}
    k.fill(47, 6, 23, 49, 15, 26, BRICK).fill(47, 16, 23, 49, 17, 26, 'polished_blackstone').fill(47, 18, 24, 49, 32, 26, BRICK)
    k.fill(46, 31, 23, 50, 31, 27, 'polished_blackstone_slab[type=top]').fill(46, 32, 23, 50, 32, 27, 'polished_blackstone').fill(48, 32, 25, 48, 33, 25, 'air').set(48, 32, 25, 'campfire[lit=true,signal_fire=true]')
    k.fill(50, 5, 22, 50, 5, 27, 'polished_blackstone')
    k.fill(47, 5, 22, 50, 5, 27, 'polished_blackstone')

    # the rooms, which are better finished the further east they are
    k.flight(31, 6, 18, 'east', 6, 2, 'birch_stairs', under='birch_planks')
    k.air(31, 11, 18, 36, 11, 19).air(33, 12, 18, 36, 15, 19)
    for x in range(31, 37):
        k.set(x, 12, 20, 'dark_oak_fence')
    k.set(30, 12, 20, 'dark_oak_fence').fill(30, 12, 18, 30, 12, 19, 'dark_oak_fence')
    # The sitting room.
    k.hearth(E, 6, 25, 'west', 'polished_blackstone_bricks', 'birch_slab[type=bottom]', 4, 4)
    k.rug(39, 22, 43, 27, 6, 'white', 'red')
    k.chair(41, 6, 22, 'south', 'red_wool_stairs').chair(40, 6, 28, 'north', 'red_wool_stairs').chair(39, 6, 25, 'east', 'red_wool_stairs')
    k.set(43, 6, 21, 'dark_oak_fence').set(43, 7, 21, 'lantern')
    k.shelves(45, 6, 18, 'south', 1, 4).shelves(44, 6, 18, 'south', 1, 4).shelves(43, 6, 18, 'south', 1, 4)
    k.table(41, 6, 29, 4, 1, 'birch', ()).set(41, 7, 29, 'potted_poppy').set(43, 7, 29, 'candle[candles=2,lit=true]')
    # Hooks for the coats, and nearer the cut a table that is only its lines.
    k.set(37, 8, 30, 'tripwire_hook[facing=north]').set(38, 8, 30, 'tripwire_hook[facing=north]')
    for x in (31, 34):
        for z in (24, 26):
            k.set(x, 6, z, LEAD)
    k.fill(31, 7, 24, 34, 7, 24, LEAD).fill(31, 7, 26, 34, 7, 26, LEAD).set(31, 7, 25, LEAD).set(34, 7, 25, LEAD)
    # Upstairs: a bed that is there, a bed that is a line round nothing and a mirror.
    k.bed(43, 12, 23, 'east', 'red').set(45, 12, 23, 'red_bed[facing=east,part=head]').set(44, 12, 23, 'red_bed[facing=east,part=foot]').air(43, 12, 23, 43, 12, 23)
    k.set(45, 12, 24, 'birch_planks').set(45, 13, 24, 'candle[candles=2,lit=true]').set(45, 12, 22, 'barrel[facing=west]')
    k.rug(41, 22, 43, 26, 12, 'red', 'white')
    k.fill(45, 12, 27, 45, 14, 27, 'birch_planks').fill(45, 12, 30, 45, 14, 30, 'birch_planks')
    k.set(40, 12, 30, 'dark_oak_stairs[facing=south]')
    k.shelves(41, 12, 30, 'north', 1, 1)
    k.fill(31, 12, 26, 34, 12, 26, LEAD).fill(31, 12, 28, 34, 12, 28, LEAD).set(34, 12, 27, LEAD).fill(31, 12, 26, 31, 13, 28, LEAD)
    k.fill(37, 12, 30, 38, 14, 30, 'light_gray_stained_glass_pane').set(36, 12, 30, INK).fill(36, 12, 30, 36, 15, 30, INK).fill(39, 12, 30, 39, 15, 30, INK).fill(37, 15, 30, 38, 15, 30, INK)
    k.note(42, 12, 22, 'Pinned Over the Bed', 'Somebody drew this house and put me in it. I would like to say thank you.',
           'They did not draw a kitchen. I have looked.\n\nThey did not draw a face on me either. I have asked the mirror and it does not know.',
           'There is a lot of paper behind the paper. I have found the scissors.', facing='west')
    # Up to the attic along the sheet.
    k.flight(44, 12, 18, 'west', 6, 2, 'birch_stairs', under='birch_planks')
    k.air(39, 17, 18, 44, 17, 19).air(38, 18, 17, 42, 20, 19)
    k.fill(39, 12, 17, 44, 16, 17, 'birch_planks')
    for x in range(39, 43):
        k.set(x, 18, 20, 'dark_oak_fence')
    # The attic is open where the pen stopped. Boxes, a line of washing that is a line, and practice.
    k.crates(31, 18, 27, 7, ('barrel[facing=up]', 'white_concrete', 'barrel[facing=south]', 'birch_planks'), 2)
    k.set(37, 18, 28, 'cartography_table').chair(37, 18, 27, 'south', 'dark_oak_stairs').set(38, 18, 28, 'birch_planks').set(38, 19, 28, 'lantern')
    k.fill(M, 18, 18, M, 18, 30, 'iron_bars')
    k.fill(M, 12, 20, M, 12, 30, 'iron_bars')
    for x, z in ((33, 24), (35, 26), (32, 22), (36, 23), (34, 21)):
        k.set(x, 18, z, 'white_carpet')

    # the back of the sheet. The kitchen he drew himself, with the wrong hand and no idea
    k.air(33, 18, 14, 34, 20, 16)
    k.fill(35, 18, 13, 35, 20, 14, 'white_concrete').set(35, 21, 14, 'white_concrete').set(32, 21, 17, INK).set(35, 21, 17, INK).fill(33, 21, 17, 34, 21, 17, INK).fill(32, 18, 17, 32, 21, 17, INK).fill(35, 18, 17, 35, 21, 17, INK)
    KW = PAPER
    k.fill(22, 17, 4, 37, 17, 14, {'cc:blank_paper': 3, 'birch_planks': 2, 'cc:pencil_mark': 1})
    for x in range(22, 38):
        h = 23 + round((x - 22) * 0.2)
        k.fill(x, 18, 4, x, h, 4, KW).set(x, h + 1, 4, INK).set(x, h + 1, 5, INK)
        for z in range(4, 15):
            k.set(x, h + 1 + round((z - 4) * 0.35), z, INK if x in (22, 37) or z in (4, 14) or (x + z * 2) % 9 == 0 else KW)
    for z in range(4, 15):
        for x, h in ((22, 23), (37, 26)):
            k.fill(x, 18, z, x, h + round((z - 4) * 0.35), z, KW)
    for x, z in ((22, 4), (37, 4), (22, 14), (37, 14)):
        k.fill(x, 17, z, x, 23, z, LEAD)
    # Two windows, neither of them square, and a sun in the corner because there is always one.
    for x, y in ((25, 20), (26, 20), (27, 20), (25, 21), (26, 21), (27, 21), (26, 22), (27, 22), (27, 23)):
        k.set(x, y, 4, 'white_stained_glass')
    for z, y in ((8, 20), (9, 20), (10, 20), (9, 21), (10, 21), (10, 22), (9, 22)):
        k.set(22, y, z, 'white_stained_glass')
    for x, y in ((33, 23), (34, 23), (32, 22), (35, 22), (32, 21), (35, 21), (33, 20), (34, 20)):
        k.set(x, y, 4, RED)
    # The stove: three drawers with a fire in it. The pan is as wide as the door. The tap is where he thinks a tap goes.
    k.fill(24, 18, 5, 27, 18, 6, 'black_concrete').set(25, 18, 6, 'smoker[facing=south,lit=true]').set(26, 18, 6, 'smoker[facing=south,lit=true]').set(27, 18, 6, 'blast_furnace[facing=south,lit=true]')
    k.fill(24, 19, 5, 26, 19, 6, 'polished_blackstone_slab[type=bottom]').set(27, 19, 6, 'cauldron').set(27, 19, 5, 'polished_blackstone_slab[type=bottom]')
    k.fill(23, 18, 9, 23, 18, 12, 'birch_planks').set(23, 18, 11, 'water_cauldron[level=2]').set(23, 22, 11, 'iron_block').set(23, 21, 11, 'iron_chain[axis=y]').set(23, 20, 11, 'tripwire_hook[facing=east]').air(23, 20, 11, 23, 20, 11)
    k.set(23, 19, 9, 'flower_pot').set(23, 19, 10, 'flower_pot').set(23, 19, 12, 'candle[candles=3,lit=true]')
    # A table for four that came out at two heights, one chair as tall as a man and one a cat could use.
    k.fill(29, 18, 9, 29, 18, 9, LEAD).set(32, 18, 9, LEAD).set(29, 18, 11, LEAD).set(32, 18, 11, LEAD)
    k.fill(29, 19, 9, 30, 19, 11, 'birch_slab[type=bottom]').fill(31, 19, 9, 32, 19, 11, 'birch_slab[type=top]')
    k.set(31, 20, 10, 'cake[bites=2]').set(29, 20, 10, 'air')
    k.set(27, 18, 10, 'birch_stairs[facing=west]').fill(26, 18, 10, 26, 20, 10, 'birch_planks').air(26, 18, 10, 26, 18, 10).set(26, 18, 10, 'birch_planks')
    k.set(30, 22, 9, 'lantern[hanging=true]')
    for y in range(23, 30):
        if k.empty(30, y, 9):
            k.set(30, y, 9, 'iron_chain[axis=y]')
        else:
            break
    # He had the pencil in his hand, so he tried a face.
    for z, y in ((7, 23), (8, 23), (9, 23), (6, 22), (10, 22), (6, 21), (10, 21), (6, 20), (10, 20), (7, 19), (8, 19), (9, 19)):
        k.set(37, y, z, RED)
    k.set(37, 22, 7, INK).set(37, 21, 9, INK).set(37, 20, 8, RED)
    k.stand(35, 18, 8, -90, 'linework')
    k.loot(36, 18, 13, 'west')
    k.note(28, 18, 13, 'On the Back of the Sheet', 'This is the kitchen. I did it from memory and I have never seen one.',
           'The tap is where I think a tap goes. The oven is three drawers with a fire in the middle one. I sit in the big chair. The small one was going to be a cat.',
           'I still had the pencil after that. I have drawn a face on the wall. I am standing in front of it to see if it takes.', facing='north')
    # Struts to the leg, and a ladder somebody drew in a hurry down to the ground.
    for x in (23, 36):
        k.line((x, 16, 13), (29, 6, 3), INK)
        k.fill(x, 16, 4, x, 16, 14, 'stripped_dark_oak_log[axis=z]')
    k.air(35, 17, 6, 35, 17, 6)
    k.fill(35, 0, 5, 35, 17, 5, BEAM).ladder(35, 6, 1, 17, 'south')
    k.set(35, 18, 6, 'birch_trapdoor[facing=south,half=bottom,open=true]').air(35, 18, 6, 35, 18, 6).set(34, 18, 5, 'dark_oak_fence').set(36, 18, 5, 'dark_oak_fence').set(35, 18, 5, 'dark_oak_fence')

    # the family: lines that stand by themselves on the tray and get no further
    MAN = ('.###.', '.#.#.', '.###.', '..#..', '#####', '..#..', '..#..', '.#.#.', '.#.#.')
    WOMAN = ('.###.', '.#.#.', '.###.', '#.#.#', '.###.', '.###.', '#####', '.#.#.')
    CHILD = ('.##.', '.##.', '####', '.##.', '#..#')
    figure(k, 8, 6, 19, MAN, INK)
    figure(k, 14, 6, 20, WOMAN, LEAD)
    figure(k, 20, 6, 19, CHILD, LEAD)

    # the garden path comes down off the easel, and the pencil that did all this stands against its last line
    for i in range(6):
        k.fill(33, 0, 40 - i, 36, i, 40 - i, PAPER)
    for i in range(5):
        for x in range(33, 37):
            k.air(x, i + 1, 40 - i, x, i + 6, 40 - i).set(x, i + 1, 40 - i, 'white_concrete_stairs[facing=north]')
        for x in (32, 37):
            k.fill(x, 0, 40 - i, x, i + 1, 40 - i, INK)
    k.fill(33, 5, F + 1, 36, 5, 35, PAPER).fill(32, 5, F + 2, 32, 5, 35, INK).fill(37, 5, F + 2, 37, 5, 35, INK)
    k.set(33, 5, 35, 'white_concrete').air(33, 6, F + 1, 36, 9, 38)
    pencil(k, (16, 24, 17), (3, 1, 41), 1.7)
    k.path([(34, 41), (35, 45)], 4, {'cc:blank_paper': 3, 'white_concrete': 2})

    def in_yard(x, z):
        return max(abs(x - 29) / 29, abs(z - 22) / 24) + 0.05 * math.sin(x * 0.7) * math.cos(z * 0.6)
    k.ground(LAID, in_yard, 5)
    # The fence was finished on one side of the path. On the other it is a line on the ground.
    for x in range(39, 56):
        z = 42 - max(0, x - 50)
        if in_yard(x, z) < 0.93 and x != 46:
            k.set(x, 1, z, 'calcite_wall').set(x, 0, z, PAPER)
            if x % 3 == 0:
                k.set(x, 2, z, 'polished_calcite_slab[type=bottom]')
    for x in range(10, 32):
        k.set(x, 0, 42, INK if x % 3 else LEAD)
        if x % 3 == 0:
            k.set(x, 0, 41, INK).set(x, 0, 43, INK)
    scribble(k, 50, 15, 6, 5.6, INK, 4, 4, trunk=1)
    scribble(k, 7, 11, 8, 4.0, INK, 2, 3, trunk=1)
    k.set(51, 1, 38, 'dark_oak_fence').set(51, 2, 38, 'barrel[facing=south]').set(51, 3, 38, 'red_carpet')
    for x, z in ((8, 36), (13, 39), (20, 34), (44, 41), (52, 33), (50, 38), (11, 28), (22, 41), (9, 6), (47, 8), (52, 14)):
        k.set(x, 1, z, k.rng.choice(['pink_carpet', 'light_gray_carpet', 'red_carpet', 'birch_trapdoor[facing=north,half=bottom,open=false]', 'birch_trapdoor[facing=east,half=bottom,open=false]']))
    for x, z, r, s in ((44, 8, 2.4, 1), (48, 4, 1.8, 2), (12, 7, 2.2, 3), (17, 4, 1.7, 4), (41, 3, 1.6, 5)):
        folded(k, x, r * 0.8, z, r, SHEET, 'light_gray_concrete', s)
    finish(k)


# 2. The Reading Room

def reading_room(c):
    """A chart recorder as big as a mill. The paper it wrote on is the road to the door and the line on it runs from mountains to nothing."""
    k = Potter(c.build('blank_reading_room', (64, 57, 60), 'the listening post that went blank. It is a recorder with a drum of paper as big as a mill and the clerks lived inside the drum. The instruments ran on until '
                       'there was nothing left to read, the line went flat on Day 11 and the clerks kept filing the empty pages. The road to the door is what it wrote'))
    CY, CZ, R, X0, X1, P0, P1, M = 20, 24, 13, 17, 46, 22, 41, 32     # the axis of the drum, its length, the width of the paper and where the pen is
    WOOD = {'birch_planks': 6, 'stripped_birch_wood[axis=x]': 2}
    IRON = {'black_concrete': 4, 'polished_blackstone': 2, 'cc:drawn_ink': 1}

    # How far the pen swung, from Day 1 at the end of the road to nothing on the ramp.
    SWING = ((59, 0), (57, 6), (54.4, -7), (52, 4), (50.4, -2), (48, 7), (45.6, -6), (44, 3), (43, -2), (42, 2), (41, -1), (40, 1), (39, 0), (30, 0))

    # The drum: staves where it is bare, paper where it is not.
    for x in range(X0, X1 + 1):
        bare = x < P0 or x > P1
        for y in range(CY - R - 2, CY + R + 3):
            for z in range(CZ - R - 2, CZ + R + 3):
                d, a = math.hypot(y - CY, z - CZ), math.degrees(math.atan2(y - CY, z - CZ))
                if d <= R - 0.7:
                    if x in (X0, X1):
                        k.set(x, y, z, 'dark_oak_planks' if int(d) % 4 else BEAM)
                    else:
                        k.set(x, y, z, 'air' if y > 11 else OAK)
                elif d <= R + 0.4:
                    k.set(x, y, z, ('iron_block' if x in (X0 + 2, X1 - 2) else IRON) if bare else WOOD)
                elif d <= R + 1.4 and not bare and (a > -48 or a < -118):
                    along = int((a if a > -90 else a + 360) * 0.245)
                    hole = x in (P0 + 1, P1 - 1) and along % 3 == 0
                    k.set(x, y, z, INK if hole else 'white_concrete' if along % 6 == 0 or (x - M) % 6 == 0 else SHEET)
    # Rims with six spokes, and light between them.
    for x, out in ((X0 - 1, -1), (X1 + 1, 1)):
        for y in range(CY - 17, CY + 18):
            for z in range(CZ - 17, CZ + 18):
                d, a = math.hypot(y - CY, z - CZ), math.atan2(y - CY, z - CZ)
                spoke = abs((a / TAU * 6 + 0.25) % 1 - 0.5) * TAU / 6 * d > d * TAU / 12 - 1.1
                if 14.4 < d <= 16.4:
                    k.set(x, y, z, 'iron_block' if d > 15.5 else 'black_concrete')
                elif 11.6 < d <= 14.4 or d <= 3.4 or d <= 11.6 and spoke:
                    k.set(x, y, z, 'black_concrete' if d > 3.4 else 'iron_block')
                elif d <= 11.6 and y > 12 and 5.4 < d < 10.4:
                    k.set(X0 if out < 0 else X1, y, z, 'white_stained_glass')
    # The frame it turns in.
    for x in (13, 50):
        for z in (CZ - 13, CZ + 13):
            rod(k, (x, 0, z), (x, CY + 5, CZ + (2 if z > CZ else -2)), 1.6, lambda t, off, turn: BEAM)
        k.fill(x - 2, CY + 3, CZ - 3, x + 1, 37, CZ + 3, OAK).fill(x - 2, CY - 4, CZ - 4, x + 1, CY + 4, CZ + 4, OAK)
        k.fill(x - 1, 7, CZ - 12, x, 8, CZ + 12, OAK)
        for z in (CZ - 3, CZ + 3):
            k.fill(x - 2, 30, z, x + 1, 31, z, 'iron_block')
        for z in (CZ - 14, CZ + 14):
            k.fill(x - 3, 0, z - 2, x + 2, 1, z + 2, 'polished_blackstone_bricks')
    # A girder over the top of it, which is the way along to the head.
    k.fill(11, 37, CZ - 3, 52, 37, CZ + 3, OAK)
    for z in (CZ - 3, CZ + 3):
        k.truss((11, 37, z), (52, 37, z), BEAM, 4, 'dark_oak_planks', 4)
        k.fill(11, 38, z, 11, 41, z, BEAM).fill(52, 38, z, 52, 41, z, BEAM)
    for x in (11, 52):
        k.fill(x, 38, CZ - 2, x, 38, CZ + 2, 'dark_oak_fence')
    # The roll it was fed from.
    for x in range(P0 - 1, P1 + 2):
        for y in range(1, 13):
            for z in range(3, 14):
                d = math.hypot(y - 6, z - 8)
                if d <= (5.3 if P0 <= x <= P1 else 2.2):
                    k.set(x, y, z, 'dark_oak_planks' if d <= 1.5 else 'white_concrete' if int(d * 1.3) % 2 and x in (P0, P1) else SHEET)
    for x in (P0 - 2, P1 + 2):
        k.fill(x, 0, 7, x, 7, 9, BEAM).fill(x, 6, 7, x, 7, 20, OAK)
    for x in range(P0, P1 + 1):
        for y in range(9, 14):
            k.soft(x, y, 12 - (y - 9) // 3, SHEET)

    # The paper comes off the front of the drum and lies down for a road.
    TOP = 34
    for z in range(TOP - 3, 60):
        y = max(1, 1 + (43 - z))
        for x in range(P0, P1 + 1):
            if z > 56 and x + z * 0.5 > 65 + 2 * math.sin(x * 1.3):
                continue
            edge = x in (P0, P1)
            what = 'white_concrete' if (z % 6 == 0 or (x - M) % 6 == 0) else SHEET
            if x in (P0 + 1, P1 - 1) and z % 3 == 0:
                what = INK
            if y > 1:
                if z >= TOP:
                    k.set(x, y - 1, z, SHEET).set(x, y, z, 'smooth_quartz_stairs[facing=north]')
            else:
                k.set(x, 1, z, what).set(x, 0, z, SHEET)
                if edge:
                    k.set(x, 0, z, 'light_gray_concrete')
    # What it wrote.
    for (z0, x0), (z1, x1) in zip(SWING, SWING[1:]):
        n = int(max(abs(x1 - x0), z0 - z1) * 3)
        for j in range(n + 1):
            x, z = round(M + x0 + (x1 - x0) * j / n), round(z0 + (z1 - z0) * j / n)
            y = max(1, 44 - z)
            if not k.empty(x, y, z):
                k.set(x, y, z, INK if y == 1 else 'black_concrete_stairs[facing=north]')
    for day, x, z in (('1', P1 - 5, 57), ('6', P0 + 2, 52)):
        for u, v in pixels(day)[0]:
            k.set(x + u, 1, z - 4 + v, RED)
    # On the drum the line is flat, but for once, when somebody sneezed.
    for y in range(11, 30):
        z = round(CZ + math.sqrt(max(0, (R + 1) ** 2 - (y - CY) ** 2)))
        k.set(M + {24: 1, 25: -1}.get(y, 0), y, z, INK).set(M + {24: 1, 25: -1}.get(y, 0), y, z - 1, INK)
        if y in (24, 25):
            k.set(M, y, z, INK)
    for u, v in pixels('14')[0]:
        y = 27 - v
        k.set(M + 2 + u, y, round(CZ + math.sqrt((R + 1) ** 2 - (y - CY) ** 2)), RED)

    # The door. The page drew it and it has got it wrong. They use it.
    k.air(M - 5, 11, TOP - 4, M - 2, 15, TOP + 1)
    for z in range(TOP - 4, TOP):
        k.fill(M - 5, 11, z, M - 2, 11, z, WOOD)
    k.air(M - 5, 12, 30, M - 2, 14, 38)
    for y in range(11, 17):
        lean = (y - 11) // 2
        for x in (M - 7 + lean, M - 1 + lean):
            k.set(x, y, 35 if y > 11 else 34, INK).set(x, y, 34, INK)
            for z in range(30, 34):
                if y > 11:
                    k.soft(x, y, z, SHEET)
    for x in range(M - 5, M + 2):
        k.set(x, 16 if x < M - 1 else 17, 35, INK).set(x, 16, 34, INK).set(x, 16, 33, SHEET)
    k.set(M - 1, 13, 36, RED)

    # inside. The first floor: four instruments, and a clerk for each
    k.fill(X0 + 1, 11, CZ - 8, X1 - 1, 11, CZ + 8, WOOD)
    for i, x in enumerate((21, 27, 36, 42)):
        z = CZ - 7
        k.fill(x - 2, 12, z - 1, x + 2, 15, z - 1, 'dark_oak_planks').fill(x - 1, 13, z - 1, x + 1, 15, z - 1, 'white_concrete')
        k.set(x - 1, 13, z - 1, RED).fill(x - 2, 16, z - 1, x + 2, 16, z - 1, 'dark_oak_slab[type=bottom]')
        for u in range(-1, 2):
            k.set(x + u, 12, z, 'polished_blackstone_stairs[facing=north]')
        k.set(x - 2, 12, z, 'birch_planks').set(x - 2, 13, z, 'white_carpet').set(x + 2, 12, z, 'birch_planks').set(x + 2, 13, z, 'candle[candles=%d,lit=true]' % (i % 3 + 1) if i < 3 else 'candle[candles=1,lit=false]')
        k.chair(x, 12, z + 2, 'north', 'dark_oak_stairs')
    # Whoever had Signal has not stood up yet.
    k.stand(42, 12, CZ - 4, 180, 'linework')
    k.table(35, 12, CZ + 3, 6, 2, 'birch').set(35, 13, CZ + 3, 'white_carpet').set(36, 13, CZ + 4, 'white_carpet').set(38, 13, CZ + 3, 'flower_pot').set(39, 13, CZ + 4, 'white_carpet').set(40, 13, CZ + 3, 'candle[candles=3,lit=true]')
    for x in (35, 38, 40):
        k.chair(x, 12, CZ + 5, 'north', 'dark_oak_stairs')
    k.note(33, 12, CZ + 6, 'Reading Log', 'Day 1. Ground, sky, weather, signal. All normal.\nDay 6. Signal low.\nDay 9. Weather none. Sky white.',
           'Day 11. Ground none.\nDay 12. Filed the page as read. It was blank. They want everything filed.',
           'Day 14. The page is drawing the hut. It has got the door wrong. We use its door now.', facing='north')

    # The second floor: everything they filed. It is all the same page.
    k.fill(X0 + 1, 17, CZ - 11, X1 - 1, 17, CZ + 11, WOOD).air(18, 17, CZ - 1, 19, 17, CZ + 4)
    k.flight(19, 12, CZ - 1, 'south', 6, 2, 'birch_stairs', under='birch_planks')
    for x in (23, 27, 31, 35, 39):
        for z0, z1 in ((CZ - 10, CZ - 3), (CZ + 3, CZ + 10)):
            for z in range(z0, z1 + 1):
                for y in range(18, 22):
                    k.set(x, y, z, 'dark_oak_planks' if z in (z0, z1) or y == 21 and (z + x) % 5 == 0 else k.rng.choice(['chiseled_quartz_block', 'smooth_quartz', 'white_wool', 'smooth_quartz', 'white_wool', 'chiseled_bookshelf[facing=west]']))
    for x, z, h in ((25, CZ - 6, 2), (29, CZ + 5, 3), (33, CZ - 8, 2), (37, CZ + 7, 3), (33, CZ + 9, 1), (25, CZ + 8, 2)):
        k.fill(x, 18, z, x, 17 + h, z, 'white_wool').set(x, 18 + h, z, 'white_carpet')
    k.set(41, 18, CZ - 5, 'birch_planks').set(41, 19, CZ - 5, 'red_candle[candles=1,lit=false]').set(41, 18, CZ - 4, 'birch_planks').set(41, 19, CZ - 4, 'white_carpet').chair(42, 18, CZ - 4, 'west', 'dark_oak_stairs')
    k.loot(37, 18, CZ - 9, 'south', kind='barrel')

    # The third: where they slept, under the turn of the drum.
    k.fill(X0 + 1, 24, CZ - 11, X1 - 1, 24, CZ + 11, WOOD)
    k.air(44, 24, CZ - 1, 45, 24, CZ + 5)
    k.flight(45, 18, CZ - 1, 'south', 7, 2, 'birch_stairs', under='birch_planks')
    for x in range(X0 + 1, X1, 4):
        for a in range(-90, 91, 3):
            y, z = CY + math.cos(math.radians(a)) * 12, CZ + math.sin(math.radians(a)) * 12
            if y > 24:
                k.set(x, y, z, 'stripped_dark_oak_wood[axis=y]')
    for i, x in enumerate((20, 24, 28)):
        k.bed(x, 25, CZ - 7, 'north', ('white', 'white', 'red')[i]).set(x + 1, 25, CZ - 8, 'barrel[facing=up]').set(x + 1, 26, CZ - 8, ('candle[candles=1,lit=true]', 'flower_pot', 'candle[candles=2,lit=false]')[i])
    k.table(20, 25, CZ + 5, 5, 2, 'birch').set(20, 26, CZ + 5, 'flower_pot').set(22, 26, CZ + 6, 'candle[candles=2,lit=true]').set(24, 26, CZ + 5, 'flower_pot')
    for x, z, way in ((20, CZ + 4, 'south'), (22, CZ + 4, 'south'), (24, CZ + 7, 'north'), (21, CZ + 7, 'north')):
        k.chair(x, 25, z, way, 'dark_oak_stairs')
    k.set(34, 25, CZ + 8, 'smoker[facing=north,lit=true]').set(35, 25, CZ + 8, 'cauldron').set(33, 25, CZ + 8, 'birch_planks').set(33, 26, CZ + 8, 'potted_white_tulip')
    k.rug(26, CZ - 2, 38, CZ + 2, 25, 'white', 'light_gray')
    k.shelves(36, 25, CZ - 8, 'south', 5, 2)
    for x, z in ((24, CZ), (36, CZ)):
        k.fill(x, 31, z, x, 32, z, 'iron_chain[axis=y]').set(x, 30, z, 'lantern[hanging=true]')
    for x, z in ((24, CZ + 5), (33, CZ), (41, CZ + 2)):
        k.set(x, 23, z, 'lantern[hanging=true]').set(x - 4 if x > 24 else x, 16, z, 'lantern[hanging=true]')

    # the head over it: a dial with its needle on the stop, and the arm that holds the pen
    k.fill(25, 37, CZ - 6, 39, 37, CZ + 5, OAK)
    HW = {'dark_oak_planks': 4, 'spruce_planks': 1}
    k.ring(25, 38, CZ - 6, 39, 46, CZ + 5, HW).air(26, 38, CZ - 5, 38, 46, CZ + 4)
    for x in (25, 39):
        for z in (CZ - 6, CZ + 5):
            k.fill(x, 37, z, x, 47, z, BEAM)
    k.gable(25, CZ - 6, 39, CZ + 5, 47, 'black_concrete_stairs', HW, axis='x', ridge='polished_blackstone_slab[type=bottom]')
    face_z = CZ + 6
    for u in range(-7, 8):
        for v in range(-7, 8):
            d = math.hypot(u, v)
            if d <= 6.4:
                k.set(M + u, 43 + v, face_z, 'black_concrete' if d > 5.4 else SHEET)
                k.set(M + u, 43 + v, face_z - 1, HW)
            if 5.4 < d <= 6.4:
                k.set(M + u, 43 + v, face_z + 1, 'iron_block')
    for i in range(9):
        a = math.radians(200 - i * 27.5)
        k.set(M + math.cos(a) * 4.6, 43 + math.sin(a) * 4.6, face_z, INK)
    k.line((M, 42, face_z + 1), (M - 4, 41, face_z + 1), RED).set(M, 42, face_z + 1, 'iron_block')
    # The arm, the well of ink on it and the nib that is still down.
    k.fill(M - 1, 38, CZ + 5, M + 1, 39, CZ + 7, 'iron_block')
    limb(k, [(M, 38, CZ + 7), (M, 40, CZ + 14), (M, 38, CZ + 17), (M, 33, CZ + 16)], 1.2, 1.0, 'black_concrete')
    limb(k, [(M, 33, CZ + 16), (M, 28, CZ + 13)], 0.9, 0.1, 'iron_block')
    k.set(M, 28, CZ + 13, INK).set(M, 29, CZ + 13, INK)
    k.fill(M - 1, 40, CZ + 12, M + 1, 42, CZ + 14, 'tinted_glass').set(M, 41, CZ + 13, INK).set(M, 40, CZ + 13, INK).set(M, 43, CZ + 13, 'iron_block')
    # In the head: the coils, the last watch and a chair that looks at the wrong side of the needle.
    for x in (28, 36):
        k.fill(x, 38, CZ + 3, x, 42, CZ + 3, RED if x == 28 else 'red_wool').set(x, 43, CZ + 3, 'iron_block').set(x, 38, CZ + 2, 'polished_blackstone_slab[type=bottom]')
    k.fill(29, 42, CZ + 4, 35, 42, CZ + 4, 'iron_block').chair(M, 38, CZ - 1, 'south', 'dark_oak_stairs').set(M + 1, 38, CZ - 1, 'birch_planks').set(M + 1, 39, CZ - 1, 'flower_pot')
    k.set(M, 45, CZ, 'lantern[hanging=true]').set(M, 46, CZ, 'iron_chain[axis=y]')
    for yy in range(47, 53):
        if k.empty(M, yy, CZ):
            k.set(M, yy, CZ, 'iron_chain[axis=y]')
        else:
            break
    k.loot(37, 38, CZ - 4, 'west')
    k.note(27, 38, CZ - 4, 'Day 15', 'Somebody has to sit with the needle in case it moves.',
           'Day 20. It moved. I had sneezed.\n\nI have filed the sneeze.',
           'The paper still comes. It is very good paper. I have started to write on the back of it so that something is.', facing='east')
    # One ladder from the bunks to the head, out over the top of the drum on the way.
    k.ladder(28, CZ, 25, 37, 'east', back=BEAM)
    k.air(28, 38, CZ, 28, 39, CZ).air(29, 35, CZ - 1, 29, 36, CZ + 1)
    for x in range(X0, X1 + 1, 1):
        if (x < 24 or x > 33) and x % 2:
            for z in (CZ - 5, CZ + 5):
                k.set(x, 34, z, 'iron_bars') if x < P0 or x > P1 else k.set(x, 34 if k.empty(x, 34, z) else 35, z, 'iron_bars')
    # Out along the girder on both sides: a seat at one end and a glass at the other, neither of them any use.
    for x, way in ((25, 'west'), (39, 'east')):
        k.door(x, 38, CZ, way, 'dark_oak_door')
    k.chair(13, 38, CZ, 'east', 'dark_oak_stairs').set(13, 38, CZ + 1, 'birch_planks').set(13, 39, CZ + 1, 'candle[candles=2,lit=true]')
    k.set(51, 38, CZ - 1, 'polished_blackstone_wall').set(51, 39, CZ - 1, 'waxed_lightning_rod[facing=east]').set(50, 39, CZ - 1, 'waxed_lightning_rod[facing=east]')
    k.set(50, 38, CZ - 1, 'dark_oak_fence').set(48, 38, CZ + 1, 'lantern')

    # the clockwork, with the key that nobody has turned since
    gear(k, 53, CY, CZ, 8, 'x', 'gray_concrete', 'iron_block')
    gear(k, 54, CY - 11, CZ + 7, 5, 'x', {'polished_blackstone': 1}, 'iron_block')
    gear(k, 54, CY + 9, CZ - 6, 4, 'x', {'polished_blackstone': 1}, 'iron_block')
    k.fill(47, CY, CZ, 61, CY, CZ, 'iron_block')
    for a, b in ((CY - 11, CZ + 7), (CY + 9, CZ - 6)):
        k.fill(51, a, b, 55, a, b, 'iron_block')
    for side in (-1, 1):
        for u in range(-5, 6):
            for v in range(-6, 7):
                if math.hypot(u / 4.4, v / 5.4) <= 1 and math.hypot(u / 1.9, (v + side * 0.4) / 2.5) > 1:
                    k.fill(59, CY + side * 5.6 + v, CZ + u, 60, CY + side * 5.6 + v, CZ + u, RED)
    k.fill(57, CY - 1, CZ - 1, 61, CY + 1, CZ + 1, 'iron_block')

    # the yard: rolls that were never put on, and what dripped
    def roll(x0, x1, y, z, r):
        for x in range(x0, x1 + 1):
            for yy in range(0, y + r + 2):
                for zz in range(z - r - 1, z + r + 2):
                    d = math.hypot(yy - y, zz - z)
                    if d <= r + 0.3:
                        k.set(x, yy, zz, 'dark_oak_planks' if d < 1 else ('white_concrete' if int(d) % 2 else SHEET) if x in (x0, x1) else 'red_concrete' if x == (x0 + x1) // 2 and d > r - 0.7 else SHEET)
    roll(3, 12, 4, 46, 3)
    roll(3, 12, 4, 53, 3)
    roll(4, 13, 10, 49, 3)
    for y in range(1, 9):
        k.disc(17, y, 45, 2.6, 'dark_oak_planks' if y in (1, 8) else SHEET)
    k.disc(17, 8, 45, 1.0, 'dark_oak_planks')
    k.disc(M + 1, 0, 29, 3.4, INK).disc(M + 4, 0, 26, 2.0, INK)

    def yard(x, z):
        return max(abs(x - 31) / 32, abs(z - 29) / 31) + 0.05 * math.sin(x * 0.5) * math.cos(z * 0.6)
    k.ground(LAID, yard, 6)
    for x, z in ((47, 45), (52, 41), (45, 52), (55, 36), (50, 48), (8, 40), (15, 57)):
        k.set(x, 1, z, k.rng.choice(['white_carpet', 'light_gray_carpet', 'white_carpet']))
    # The shelves were full by Day 13.
    for x, y, z in ((50, 1, 46), (50, 4, 46), (51, 7, 46), (53, 1, 47), (53, 4, 47), (56, 1, 45), (50, 1, 50), (50, 4, 50), (54, 1, 51), (57, 1, 49), (47, 1, 48), (53, 7, 48)):
        carton(k, x, y, z, 3, 3, 3, ('south', 'east')[(x + y) % 2])
    askew(k, (59, 2, 42), (1, 0.5, 0.3), (-0.4, 1, 0), (1.4, 1.4, 1.4), lambda u, v, w: 'light_gray_concrete' if v > 0.6 else 'white_concrete')
    cart(k, 46, 1, 42, 'east', 'dark_oak', ('white_concrete', 'cc:blank_paper'), 'dark_oak_trapdoor')
    k.lamp(46, 1, 55, 5, 'dark_oak_fence', 'west', foot='polished_blackstone_bricks').lamp(18, 1, 57, 5, 'dark_oak_fence', 'east', foot='polished_blackstone_bricks')
    finish(k)


# 3. The Half Drawn Tower

def wire(k, x0, y0, z0, x1, y1, z1, block):
    """The twelve edges of a box."""
    for y in (y0, y1):
        k.ring(x0, y, z0, x1, y, z1, block)
    for x in (x0, x1):
        for z in (z0, z1):
            k.fill(x, y0, z, x, y1, z, block)
    return k


def pencil_tower(c):
    """Stone at the foot, ink half way up, pencil at the top, and the rubber has started on the roof."""
    k = Potter(c.build('blank_pencil_tower', (52, 70, 48), 'a watch tower drawn from the ground up. The bottom is stone, the middle is only its lines and the top is pencil nobody has gone over yet. The rubber is on '
                       'the roof already. Whoever kept watch came down a floor each time a floor went, and left a chair on every one'))
    X, Z, H = 27, 25, 7                                    # the middle and how far the walls are from it
    STONE = {'quartz_bricks': 5, 'calcite': 2, 'smooth_quartz': 2}
    SHADE = {'cc:cross_hatch': 5, 'quartz_bricks': 2}
    F = (7, 13, 19, 25, 31, 37)                            # the floors
    A, B, C, D = X - H, X + H, Z - H, Z + H
    TOP = 43

    def drawn(x, z):
        """How high the stone goes at a place on the wall."""
        return 18 + 3.0 * math.sin(x * 0.55 + 1) + 2.2 * math.sin(z * 0.7) + (2 if x < X else -1)

    def line(y):
        return INK if y < 32 else LEAD

    # The foot: a plinth that leans in and a buttress on each corner, with a line of ink down every edge that catches the light.
    for y in range(0, 7):
        w = H + (3 if y < 2 else 2 if y < 4 else 1)
        k.ring(X - w, y, Z - w, X + w, y, Z + w, 'polished_blackstone_bricks' if y < 2 else STONE)
        if w > H + 1:
            k.ring(X - w + 1, y, Z - w + 1, X + w - 1, y, Z + w - 1, STONE)
        k.ring(A, y, C, B, y, D, STONE)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x0, z0 = X + sx * (H - 1), Z + sz * (H - 1)
            for y in range(0, 17):
                w = 5 if y < 6 else 4 if y < 11 else 3
                k.fill(x0, y, z0, x0 + sx * w, y, z0 + sz * w, 'polished_blackstone_bricks' if y < 2 else SHADE if sx > 0 else STONE)
                k.set(x0 + sx * w, y, z0 + sz * w, INK)
                if y in (5, 10, 16):
                    k.fill(x0, y, z0 + sz * w, x0 + sx * w, y, z0 + sz * w, INK).fill(x0 + sx * w, y, z0, x0 + sx * w, y, z0 + sz * w, INK)
    # The walls, as high as they were gone over. Over the last course a few stones are only their outlines.
    for x in range(A, B + 1):
        for z in range(C, D + 1):
            if x in (A, B) or z in (C, D):
                top = int(drawn(x, z))
                for y in range(6, top + 1):
                    k.set(x, y, z, SHADE if x == B and y > 7 else STONE)
                for y in range(top + 1, top + 4):
                    if y % 3 == 0 and (x + z + y) % 6 < 4 or y % 3 and (x + z + y // 3 * 3) % 6 == 0:
                        k.set(x, y, z, INK)
    # Every edge and every floor.
    for y in range(6, TOP):
        for x in (A, B):
            for z in (C, D):
                k.set(x, y, z, line(y))
    for y in F:
        w = int(y < 16)
        k.ring(A - w, y, C - w, B + w, y, D + w, line(y))
    # Windows: glazed, then ruled, then guessed at.
    for y in (9, 15, 21, 33):
        for way, (dx, dz) in DIRS.items():
            x, z = X + dx * H, Z + dz * H
            for u in range(-2, 3):
                for v in range(4):
                    px, pz = x + (u if dz else 0), z + (u if dx else 0)
                    solid = y + v <= drawn(px, pz)
                    if abs(u) == 2 and v < 3 or v == 3 and abs(u) < 2:
                        k.set(px, y + v, pz, line(y + v))
                    elif abs(u) < 2:
                        k.set(px, y + v, pz, 'glass_pane' if solid else 'air')
    # One was in the wrong place and has been told so.
    for i in range(-4, 5):
        for s in (1, -1):
            k.fill(B + 1, 11 + i, Z + s * i, B + 2, 11 + i, Z + s * i, RED)

    # The gallery stands out over the wall and the roof stands on that, all of it pencil.
    G = H + 3
    k.fill(X - G, TOP, Z - G, X + G, TOP, Z + G, LEAD).ring(X - G, TOP + 3, Z - G, X + G, TOP + 3, Z + G, LEAD)
    for q in range(-G, G + 1, 5):
        for s in (-1, 1):
            for x, z, ix, iz in ((X + q, Z + s * G, X + max(-H, min(H, q)), Z + s * H), (X + s * G, Z + q, X + s * H, Z + max(-H, min(H, q)))):
                k.fill(x, TOP, z, x, TOP + 3, z, LEAD).line((x, TOP - 1, z), (ix, TOP - 5, iz), LEAD)
    R, E = H + 2, TOP + 6
    k.ring(X - R, E, Z - R, X + R, E, Z + R, LEAD)
    for sx, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
        k.fill(X + sx * R, TOP + 1, Z + sz * R, X + sx * R, E, Z + sz * R, LEAD)
        for i in range(8 if (sx, sz) == (1, -1) else 35):
            t = i / 34
            k.set(X + sx * R * (1 - t), E + 17 * t, Z + sz * R * (1 - t), LEAD)
    for y, r in ((E + 5, 6), (E + 10, 4)):
        for i in range(-r, r + 1):
            for x, z in ((X + i, Z - r), (X - r, Z + i), (X + i, Z + r), (X + r, Z + i)):
                if (x - X) - (z - Z) < r:
                    k.set(x, y, z, LEAD)
    k.fill(X, E + 17, Z, X, E + 20, Z, INK)
    for i in range(1, 7):
        for j in range(3):
            if j != 1 or i < 5:
                k.set(X - i, E + 18 + j, Z, RED)

    # The rubber, at work on the side that is gone, with the lines it has not got to yet still under it.
    def rubber(u, v, w):
        if u > 7.6 and v < 1.2 - (10.4 - u) * 1.9:
            return None
        if u < -4.4:
            return 'gray_concrete'
        if u < 3.2:
            return INK if -3.4 < u < -2.2 or 1 < u < 2.2 else 'white_concrete'
        return RED if u < 9 else 'red_terracotta'
    askew(k, (X + 9.5, E + 11.5, Z - 9.5), (-0.58, -0.55, 0.58), (-0.36, 0.86, 0.36), (10.4, 3.2, 4.8), rubber)
    k.line((X, E + 17, Z), (X + 5, E + 8, Z - 5), LEAD)

    # inside
    k.fill(A + 1, 0, C + 1, B - 1, 0, D - 1, {'smooth_quartz': 3, 'cc:blank_paper': 2})
    BOARD = {'birch_planks': 5, 'stripped_birch_wood[axis=x]': 1}
    for y in F[:3]:
        k.fill(A + 1, y, C + 1, B - 1, y, D - 1, BOARD)
        for z in range(C + 3, D, 3):
            k.fill(A + 1, y - 1, z, B - 1, y - 1, z, 'stripped_dark_oak_log[axis=x]')
    # Where there is only ink he laid planks. Higher up he stopped laying anything and stood on the lines.
    k.fill(A + 1, F[3], C + 1, B - 1, F[3], D - 1, BOARD).fill(A + 1, F[4], C + 1, B - 1, F[4], D - 1, INK).fill(A + 1, F[5], C + 1, B - 1, F[5], D - 1, LEAD)
    k.air(X + 1, F[3], Z - 2, B - 4, F[3], Z + 2).air(X - 3, F[4], Z - 1, X + 1, F[4], Z + 2).air(X - 1, F[5], Z - 1, X + 3, F[5], Z + 2)

    def stair(x, y, z, way, n, block, soft=False):
        """n steps, two wide, with a way through the floor over them. soft ones are whole blocks, for the part that was never gone over."""
        for i in range(n):
            for w in (0, 1):
                dx, dz = k.way(way, i, w)
                k.air(x + dx, y + i + 1, z + dz, x + dx, y + i + 4, z + dz)
                k.set(x + dx, y + i, z + dz, block if soft else '%s[facing=%s]' % (block, way))
                if i and not soft:
                    k.set(x + dx, y + i - 1, z + dz, '%s[facing=%s,half=top]' % (block, BACK[way]))
    stair(A + 1, 1, D - 2, 'north', 7, 'birch_stairs')
    stair(A + 3, F[0] + 1, C + 1, 'east', 6, 'birch_stairs')
    stair(B - 1, F[1] + 1, C + 3, 'south', 6, 'birch_stairs')
    stair(B - 3, F[2] + 1, D - 1, 'west', 6, 'black_concrete_stairs')
    stair(A + 1, F[3] + 1, D - 3, 'north', 6, 'black_concrete_stairs')
    stair(A + 3, F[4] + 1, C + 1, 'east', 6, LEAD, True)
    stair(B - 1, F[5] + 1, C + 3, 'south', 6, LEAD, True)
    for y, x0, z0, x1, z1 in ((F[0], A + 3, Z - 1, A + 3, D - 3), (F[0], A + 1, D - 3, A + 2, D - 3), (F[1], A + 3, C + 3, A + 9, C + 3), (F[2], B - 3, C + 3, B - 3, C + 9)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                k.soft(x, y + 1, z, 'dark_oak_fence')

    # The ground floor. The last chair is by the door, where you can see out without there having to be a tower.
    for z in range(D, D + 7):
        k.air(X - 1, 1, z, X + 1, 3, z)
    for u in (-2, 2):
        k.fill(X + u, 1, D + 1, X + u, 3, D + 3, 'polished_blackstone_bricks')
    k.fill(X - 2, 4, D + 1, X + 2, 4, D + 3, 'polished_blackstone_bricks').set(X, 4, D + 4, RED)
    for x in (X - 1, X + 1):
        k.set(x, 3, D + 3, 'polished_blackstone_brick_stairs[facing=%s,half=top]' % ('west' if x < X else 'east'))
    k.door(X, 1, D, 'south', 'dark_oak_door', opened=True).fill(X - 1, 1, D, X - 1, 3, D, STONE).fill(X + 1, 1, D, X + 1, 3, D, STONE).set(X, 3, D, STONE)
    k.chair(X + 3, 1, D - 2, 'south', 'dark_oak_stairs').set(X + 4, 1, D - 2, 'birch_planks').set(X + 4, 2, D - 2, 'candle[candles=2,lit=true]')
    for z in range(D, D + 4):
        k.fill(X + 3, 2, z, X + 3, 3, z, 'glass_pane' if z == D else 'air')
    k.note(X + 2, 1, D - 4, 'Watch Book', 'Kept watch from the top until the top was not there. Came down a floor.',
           'Kept watch from the middle until the middle was only lines. You can see a long way through lines. There is nothing out there to see.',
           'Watching from the door now.', facing='north')
    k.stove(B - 1, 1, Z, 'west', 5).set(B - 1, 1, Z + 1, 'barrel[facing=up]').set(B - 1, 2, Z + 1, 'flower_pot').set(B - 1, 1, Z - 1, 'cauldron')
    k.table(X + 1, 1, C + 2, 4, 2, 'birch').set(X + 2, 2, C + 2, 'flower_pot').set(X + 4, 2, C + 3, 'candle[candles=1,lit=false]').chair(X + 2, 1, C + 4, 'north', 'dark_oak_stairs')
    # Bunks, and the last box he carried down.
    for z in (Z - 3, Z + 1):
        k.bed(B - 2, F[0] + 1, z, 'east', 'white').set(B - 1, F[0] + 1, z + 1, 'barrel[facing=up]')
    k.loot(X + 4, F[0] + 1, D - 1, 'north')
    k.rug(X - 2, Z - 1, X + 2, Z + 3, F[0] + 1, 'light_gray', 'white')
    # The drawing office: the whole tower on a table, finished, the size of a cat.
    y = F[1] + 1
    k.table(X - 3, y, Z, 6, 4, 'birch')
    k.fill(X - 1, y + 1, Z + 1, X, y + 1, Z + 2, 'quartz_bricks').fill(X - 1, y + 2, Z + 1, X, y + 2, Z + 2, 'quartz_pillar[axis=y]').fill(X - 1, y + 3, Z + 1, X, y + 3, Z + 2, 'polished_blackstone_slab[type=bottom]')
    k.set(X + 2, y + 1, Z + 1, 'white_carpet').set(X - 3, y + 1, Z + 3, 'white_carpet').set(X + 2, y + 1, Z + 3, 'candle[candles=3,lit=true]')
    k.chair(X - 4, y, Z + 1, 'east', 'dark_oak_stairs').set(A + 1, y, D - 1, 'cartography_table')
    for y in F[:3]:
        k.set(X, y - 1, Z - 1, 'stripped_dark_oak_log[axis=x]').set(X, y - 2, Z - 1, 'lantern[hanging=true]')

    def seat(x, y, z, way, rug):
        """A chair, a blanket and a glass on a stand. He left one on every floor."""
        dx, dz = DIRS[way]
        k.chair(x, y, z, way, 'dark_oak_stairs').set(x + dx, y, z + dz, 'polished_blackstone_wall').set(x + dx, y + 1, z + dz, 'waxed_lightning_rod[facing=%s]' % way)
        sx, sz = k.way(way, 0, 1)
        k.set(x + sx, y, z + sz, rug + '_carpet')
    seat(X - 3, F[2] + 1, Z, 'west', 'red')
    seat(X - 1, F[3] + 1, C + 3, 'north', 'red')
    seat(B - 2, F[4] + 1, Z, 'east', 'light_gray')
    seat(X - 4, F[5] + 1, Z + 4, 'west', 'white')
    k.set(X - 3, F[3] + 1, C + 3, 'barrel[facing=up]').set(X - 3, F[3] + 2, C + 3, 'candle[candles=1,lit=false]')
    # The first chair and the first box, at the top, under what is left of the roof.
    k.chair(X - G + 3, TOP + 1, Z + G - 2, 'south', 'dark_oak_stairs').loot(X - G + 1, TOP + 1, Z + G - 1, 'east')
    k.stand(X - 5, TOP + 1, Z + 3, 180, 'linework')
    k.note(X - G + 5, TOP + 1, Z + G - 2, 'First Page of the Watch Book', 'First night. It is a fine tower. I can see the edge of the paper from here and there is a lamp behind it.',
           'Something has sat down on the roof. It is red at one end.\n\nIt moves when I do not look and there is less roof after.',
           'I have asked for a ladder. They have sent me a pencil.', facing='north')

    # round it: what a drawing has round it. Middle lines, a measure up the side and stones that are still boxes
    for i in range(52):
        if i % 7 not in (4, 6):
            k.set(i, 0, Z, LEAD)
            if i < 48:
                k.set(X, 0, i, LEAD)
    for i in range(300):
        k.set(X + math.cos(TAU * i / 300) * 19, 0, Z + math.sin(TAU * i / 300) * 19, INK)
    MX, HIGH = 6, E + 17
    k.fill(MX, 1, Z, MX, HIGH, Z, INK)
    for y in range(8, HIGH - 4, 7):
        k.fill(MX - 1, y, Z, MX + 1, y, Z, INK)
    for s, y in ((1, 1), (-1, HIGH)):
        for j in range(1, 4):
            k.set(MX - j, y + s * j, Z, INK).set(MX + j, y + s * j, Z, INK)
    for y, x1 in ((19, A - 1), (TOP, X - G), (HIGH, X - 1)):
        for x in range(MX - 3, x1 + 1):
            if y < 60 or x % 5 != 3:
                k.set(x, y, Z, line(y))
    k.fill(MX - 5, 0, Z, A - 4, 0, Z, INK)
    for digit, y in (('6', 38), ('0', 32)):
        for u, v in pixels(digit)[0]:
            k.set(MX - 5 + u, y - v, Z, RED)
        k.fill(MX - 2, y - 2, Z, MX, y - 2, Z, INK)
    for x, z in ((40, 38), (9, 39)):
        wire(k, x, 1, z, x + 4, 5, z + 4, INK if x > 20 else LEAD)
    k.fill(35, 1, 41, 38, 3, 44, STONE).fill(36, 4, 42, 38, 6, 44, STONE).fill(16, 1, 41, 19, 3, 44, STONE).fill(46, 1, 30, 48, 2, 32, STONE)
    for x, z, r in ((46, 20, 1.6), (40, 34, 1.3), (47, 36, 1.0), (40, 10, 1.4), (33, 38, 0.8), (44, 13, 1.0)):
        k.ball(x, 1, z, r, {'red_terracotta': 3, 'gray_concrete': 1}, squash=0.5)
    for x, z in ((X + 4, Z - 9), (X + 8, Z - 5), (X + 5, Z - 2), (X + 2, Z - 7), (X + 9, Z)):
        if not k.empty(x, TOP, z):
            k.soft(x, TOP + 1, z, 'red_carpet')
    k.path([(X, D + 6), (X, 47)], 3, {'smooth_quartz': 2, 'cc:blank_paper': 2, 'quartz_bricks': 1})

    def yard(x, z):
        far = math.hypot(x - X, (z - Z) * 1.05) / 25 + 0.05 * math.sin(math.atan2(z - Z, x - X) * 7)
        return min(far, max(abs(x - MX) / 7, abs(z - Z) / 5))
    k.ground(LAID, yard, 4)
    finish(k)


# 4. The Drafting Table

def written(k, text, x, y, z, block):
    """Words that lie on the ground, read by somebody who looks north."""
    for u, v in pixels(text)[0]:
        k.set(x + u, y, z + v, block)
    return k


def seg(x, y, x0, y0, x1, y1):
    """How far a point of the page is from a line on it."""
    t = max(0.0, min(1.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2)))
    return math.hypot(x - x0 - t * (x1 - x0), y - y0 - t * (y1 - y0))


def book(k, cx, cz, deg, long, wide, y0, y1, cover, spine=-1):
    """A closed book that lies flat, long and wide being half its sides. Its covers stand out over the pages on three sides. spine is the side it is bound on: with deg 90 it
    is -1 for the east."""
    a = math.radians(deg)

    def part(u, v, w):
        if abs(v) > (y1 - y0) / 2 - 0.6 or w * spine > wide - 0.9:
            return cover
        if abs(u) > long - 0.9 or w * spine < 0.9 - wide:
            return None
        return ('cc:blank_paper', 'smooth_quartz', 'cc:blank_paper', 'white_concrete')[round(v + 40) % 4]
    return askew(k, (cx, (y0 + y1) / 2, cz), (math.cos(a), 0, math.sin(a)), (0, 1, 0), (long, (y1 - y0) / 2, wide), part)


def shaving(k, cx, cz, r, start=0.0, sweep=0.8, high=0.7, wood='stripped_birch_wood[axis=y]', fold='birch_planks', rim=RED):
    """What comes out of a sharpener: a thin frill of wood with a painted rim, wound up like a snail so that one end of it lies over the other."""
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            d = math.hypot(x - cx, z - cz)
            a = (math.atan2(z - cz, x - cx) / TAU - start) % 1.0
            rr = r - 1.2 * a + 0.7 * abs(math.sin(a * TAU * 4))
            if d <= rr and a <= sweep:
                y = 1 + (rr - d) * high + 2.4 * a / sweep
                k.fill(x, y, z, x, y + high, z, rim if d > rr - 1.2 else fold if (a * 16) % 1 < 0.22 else wood)
    return k


def drafting_table(c):
    """The desk of whoever draws this place, with the instruments where they were put down and the figure gone from the middle of the sheet."""
    k = Potter(c.build('blank_drafting_table', (104, 66, 102), 'the drafting board where the First Draft was drawn. The instruments are still lying where they were put down, the lamp is on although nobody ever plugged it in and the '
                       'way down is in the sharpener. In the middle of the sheet is the place where he got up'), grain=(3.4, 2.2))
    MX, MZ = 53, 52                                        # the middle of the sheet

    # the desk and everything flat on it
    sheets = ((74, 26, 9, 25, 20, 'grid'), (32, 74, 17, 24, 18, 'cross'), (78, 76, -13, 20, 20, 'lines'), (28, 26, -9, 22, 20, 'lines'))

    def on_main(x, z):
        u, v = x - MX, z - MZ
        edge = 32 - max(abs(u), abs(v))
        if edge < 0:
            return None
        fold = (32 - u) + (32 - v)
        if fold < 13:                                      # the corner that has turned over
            return None if fold < 11 else INK
        if edge == 2:
            return INK
        # The place where he lay: paper in the shape of him, a line round it and the shading that was put in behind him.
        off = min(math.hypot(u, v + 17) - 5.4, seg(u, v, 0, -11, 0, 7) - 1.5, seg(u, v, 0, -6, -11, 3) - 1.4, seg(u, v, 0, -6, 12, -13) - 1.4, seg(u, v, 0, 7, -8, 23) - 1.5, seg(u, v, 0, 7, 8, 23) - 1.5)
        if off <= 0.5:
            return SHEET
        if off <= 1.6:
            return INK
        blob = math.hypot(u / 17, v / 27) + 0.07 * math.sin(math.atan2(v, u) * 9)
        if blob < 0.92 or blob < 1.12 and (u + v) % 4 < 2:
            return HATCH
        if abs(math.hypot(u, v) - 29) < 0.5 and int(math.degrees(math.atan2(v, u)) + 180) % 12 < 8 or (u == 0 or v == 0) and (u + v) % 7 not in (2, 4):
            return LEAD
        return 'smooth_quartz' if u % 8 == 0 or v % 8 == 0 else SHEET

    def under(x, z):
        for cx, cz, deg, hu, hv, kind in sheets:
            a = math.radians(deg)
            u, v = (x - cx) * math.cos(a) + (z - cz) * math.sin(a), (z - cz) * math.cos(a) - (x - cx) * math.sin(a)
            if abs(u) <= hu and abs(v) <= hv:
                if hu - abs(u) < 1 or hv - abs(v) < 1:
                    return INK
                if kind == 'lines' and round(v) % 4 == 0 and abs(u) < hu - 3 or kind == 'grid' and (round(u) % 6 == 0 or round(v) % 6 == 0):
                    return LEAD
                if kind == 'cross' and abs(abs(u) - abs(v) * hu / hv) < 1.2:
                    return RED
                return SHEET
        r = max(abs(x - 52) / 52, abs(z - 51) / 51) * 0.55 + math.hypot((x - 52) / 52, (z - 51) / 51) * 0.5
        if r + 0.06 * math.sin(math.atan2(z - 51, x - 52) * 11) + 0.03 * math.sin(x * 0.9 + z * 0.5) < 0.98:
            return 'dark_oak_planks' if z % 5 else 'dark_oak_wood[axis=x]'
        return None
    for x in range(104):
        for z in range(102):
            block = on_main(x, z) or under(x, z)
            if block:
                k.set(x, 0, z, block)
    # The turned corner, face down.
    for i in range(12):
        for j in range(12 - i):
            if i + j:
                k.set(MX + 21 + i, 0, MZ + 21 + j, 'light_gray_concrete')
    # What was written on it, and the ones before him.
    written(k, 'FACE', MX - 7, 0, MZ - 29, RED)
    k.line((MX + 10, 0, MZ - 27), (MX + 13, 0, MZ - 24), RED)
    written(k, 'NO', MX - 29, 0, MZ - 29, RED)
    written(k, 'AGAIN', MX - 29, 0, MZ + 25, RED)
    written(k, 'NO', MX + 21, 0, MZ + 13, RED)
    small = ('..###..', '..#.#..', '..###..', '...#...', '.#####.', '#..#..#', '...#...', '..#.#..', '.#...#.', '.#...#.')
    for n, (x, z) in enumerate(((MX - 29, MZ - 19), (MX - 29, MZ - 3), (MX - 28, MZ + 11), (MX + 21, MZ - 20), (MX + 22, MZ - 3))):
        for j, row in enumerate(small):
            for i, ch in enumerate(row):
                if ch == '#':
                    k.set(x + i + (n % 3 - 1) * (j < 3), 0, z + j, INK if n % 2 else LEAD)
        for i in range(-1, 9):
            k.set(x + i, 0, z + 9 - i, RED)
            if n % 2:
                k.set(x + i, 0, z + 1 + i, RED)
    # Where he went.
    for x, z in ((62, 78), (57, 80), (61, 83), (55, 85)):
        k.fill(x, 0, z, x + 1, 0, z + 2, INK)
    for x, z in ((MX - 30, MZ - 30), (MX - 30, MZ + 30)):
        k.disc(x, 1, z, 3.2, RED).disc(x, 2, z, 2.4, RED).disc(x, 3, z, 1, 'iron_block')
    k.disc(93, 1, 76, 1, 'iron_block').ball(94, 2, 76, 2.2, RED).line((92, 3, 75), (87, 6, 73), 'iron_block')

    # the lamp. It is as high as a steeple and it has never been off
    k.disc(46, 1, 9, 8, 'black_concrete').disc(46, 2, 9, 8, BLACK).disc(46, 3, 9, 6.6, BLACK).disc(46, 4, 9, 3, 'polished_blackstone')
    k.fill(51, 4, 12, 52, 4, 13, RED).fill(46, 4, 9, 46, 9, 9, 'iron_block')
    ELBOW, NECK, MOUTH = (22, 41, 7), (44, 59, 17), (52, 44, 29)

    def spring(t, off, turn):
        return 'iron_block' if int(t) % 2 else 'light_gray_concrete'
    for dz in (-2, 2):
        rod(k, (46, 6, 9 + dz), (ELBOW[0], ELBOW[1], ELBOW[2] + dz), 0.7, lambda t, off, turn: 'black_concrete')
        rod(k, (ELBOW[0], ELBOW[1], ELBOW[2] + dz), (NECK[0], NECK[1], NECK[2] + dz), 0.7, lambda t, off, turn: 'black_concrete')
    rod(k, (42, 7, 9), (31, 27, 8), 1.0, spring)
    rod(k, (26, 43, 8), (37, 52, 13), 1.0, spring)
    rod(k, (46, 7, 5), (46, 7, 13), 1.6, lambda t, off, turn: BLACK)
    rod(k, (22, 41, 3), (22, 41, 11), 2.0, lambda t, off, turn: RED if t < 1 or t > 7 else BLACK)
    rod(k, (44, 59, 13), (44, 59, 21), 1.8, lambda t, off, turn: BLACK)

    def shade(t, off, turn):
        rr = 3.2 + 9.2 * max(0.0, (t - 2) / 17.5) ** 0.75 if t > 2 else 3.2
        if off > rr + 0.4:
            return None
        if t < 2 or off > rr - 0.75:
            return 'black_concrete' if t < 18.4 else 'iron_block'
        if off > rr - 1.9:
            return 'white_concrete'
        if 5 < t < 7.5 and off < 2.2:
            return 'iron_block'
        return 'sea_lantern' if t > 7 and math.hypot(t - 11, off) < 4.2 else None
    rod(k, (45, 58.5, 18), MOUTH, 13, shade)
    # Its wire, and what is at the end of its wire.
    wire_at = [(46, 1), (40, 2), (34, 1), (29, 3), (25, 1), (23, 2)]
    for a, b in zip(wire_at, wire_at[1:]):
        k.line((a[0], 1, a[1]), (b[0], 1, b[1]), 'black_wool')
    for x in range(17, 27):
        for z in range(0, 7):
            k.soft(x, 0, z, 'dark_oak_planks')
    k.fill(20, 1, 1, 22, 2, 3, 'white_concrete').set(19, 1, 1, 'iron_bars').set(19, 1, 3, 'iron_bars')
    k.note(21, 1, 5, 'On the Plug', 'DO NOT SWITCH OFF.', 'We followed the wire to see what the lamp runs on. This is the end of the wire.\n\nWe have not told anybody. We have taken to walking round it.', facing='south')

    # the critic: three books in a heap and a pair of spectacles on top of them
    book(k, 9, 55, 90, 27, 9, 0, 9, 'black_concrete')
    book(k, 7.5, 49, 93, 20, 7, 10, 16, 'red_concrete')
    book(k, 8, 44, 88, 16.5, 7, 17, 20, 'gray_concrete', spine=1)
    for u, v in pixels('REMARKS')[0]:
        k.set(19, 8 - v, 69 - u, 'white_concrete')
    for u, v in pixels('FACES')[0]:
        x = next((x for x in range(18, 8, -1) if not k.empty(x, 14 - v, 58 - u)), None)
        if x:
            k.set(x + 1, 14 - v, 58 - u, 'white_concrete')
    for z in (32, 40, 71, 81):
        k.fill(19, 0, z, 19, 9, z, 'polished_blackstone')
    for i, z in enumerate((31, 37, 44, 52, 57, 63, 70, 77)):
        k.fill(0, 6 - i % 3 * 2, z, 0, 7 - i % 3 * 2, z + 2, (RED, 'light_gray_concrete', 'black_concrete')[i % 3])
    # In the lowest: the door in the back of it, a hall, the office where the remarks were made and the place for what was sent back.
    k.air(3, 1, 66, 15, 7, 79).air(3, 1, 47, 15, 7, 62).air(3, 1, 32, 15, 7, 43)
    k.air(8, 1, 63, 9, 3, 65).air(8, 1, 44, 9, 3, 46).air(16, 1, 75, 19, 3, 76)
    k.fill(19, 1, 74, 19, 4, 74, 'white_concrete').fill(19, 1, 77, 19, 4, 77, 'white_concrete').fill(19, 4, 75, 19, 4, 76, 'white_concrete')
    k.door(18, 1, 76, 'east', 'dark_oak_door', opened=True).door(18, 1, 75, 'east', 'dark_oak_door', opened=True)
    k.fill(3, 0, 32, 15, 0, 79, {'dark_oak_planks': 4, 'spruce_planks': 1})
    for z in (33, 40, 48, 55, 61, 67, 73):
        k.fill(3, 8, z, 15, 8, z, 'stripped_dark_oak_wood[axis=x]')
    k.flight(3, 1, 67, 'south', 9, 2, 'dark_oak_stairs')
    k.air(3, 9, 71, 4, 12, 77)
    for z in range(70, 77):
        k.soft(5, 10, z, 'iron_bars')
    k.soft(3, 10, 70, 'iron_bars').soft(4, 10, 70, 'iron_bars')
    for x, z in ((9, 73), (9, 55), (9, 40)):
        k.set(x, 7, z, 'lantern[hanging=true]')
    k.bench(15, 1, 68, 'west', 4, 'dark_oak_stairs').set(15, 1, 72, 'potted_dead_bush')
    k.rug(8, 67, 11, 74, 1, 'light_gray', 'white')
    # The office: three desks, a red pot on each and the drawing pinned up on the wall for everybody to be unhappy with.
    for x in (4, 9, 14):
        k.fill(x - 1, 1, 56, x + 1, 1, 56, 'dark_oak_slab[type=top]').set(x, 1, 57, 'dark_oak_stairs[facing=south]').set(x - 1, 2, 56, 'red_candle[candles=2,lit=true]').set(x + 1, 2, 56, 'white_carpet')
    k.set(9, 2, 56, 'decorated_pot').set(4, 2, 56, 'red_carpet')
    k.fill(3, 1, 47, 15, 6, 47, SHEET)
    for i, row in enumerate(small[:6]):
        for j, ch in enumerate(row):
            if ch == '#':
                k.set(5 + j, 6 - i, 47, INK)
    for x, y in ((3, 6), (15, 6), (3, 1), (15, 1), (12, 5), (13, 4), (14, 3), (12, 3), (14, 5)):
        k.set(x, y, 47, RED)
    k.air(8, 1, 46, 9, 3, 47)
    for z in range(49, 54):
        for y in range(1, 5):
            k.set(3, y, z, 'bookshelf' if (y * 3 + z) % 5 else 'barrel[facing=east]')
    k.stove(15, 1, 50, 'west', 6).set(15, 1, 51, 'cauldron').set(15, 1, 52, 'barrel[facing=west]')
    k.note(12, 1, 61, 'Remarks', 'Sent back: no face.\nSent back: a face, but whose.\nSent back: the arms are where the arms were last time.',
           'He has asked who we are. We have sent that back as well. The question was not on the form.', facing='north')
    # What was sent back. It is all still here, in order, and it has turned to the wall.
    for z in (34, 37, 40):
        for x in (3, 13):
            k.fill(x, 1, z, x + 2, 3, z, 'birch_planks').fill(x, 1, z + 1, x + 2, 3, z + 1, SHEET)
            k.set(x + 1, 3, z + 1, LEAD).set(x + 1, 2, z + 1, LEAD)
    k.rug(8, 34, 9, 42, 1, 'red').chair(7, 1, 34, 'south', 'dark_oak_stairs').set(10, 1, 33, 'barrel[facing=up]').set(10, 2, 33, 'candle[candles=1,lit=false]')

    # The second: four bunks, a stove and a cupboard with a lock. Up a ladder to the seats.
    k.air(4, 11, 34, 11, 15, 63).air(12, 11, 60, 16, 12, 61)
    for z in (60, 61):
        k.air(13, 10, z, 17, 13, z).set(12, 10, z, 'dark_oak_stairs[facing=west]')
    k.door(13, 10, 61, 'east', 'dark_oak_door', opened=True).door(13, 10, 60, 'east', 'dark_oak_door', opened=True)
    for z in (59, 62):
        k.fill(14, 10, z, 14, 12, z, 'white_concrete')
    k.fill(14, 13, 59, 14, 13, 62, 'white_concrete')
    k.fill(4, 10, 34, 11, 10, 63, {'dark_oak_planks': 4, 'spruce_planks': 1})
    for z in (36, 41):
        k.bed(5, 11, z, 'west', 'white').bed(10, 11, z, 'east', 'red')
        k.set(4, 11, z + 1, 'barrel[facing=up]').set(11, 11, z + 1, 'barrel[facing=up]').set(4, 12, z + 1, 'candle[candles=2,lit=true]')
    k.fill(4, 11, 45, 6, 14, 45, 'birch_planks').fill(9, 11, 45, 11, 14, 45, 'birch_planks').fill(4, 15, 45, 11, 15, 45, 'birch_planks')
    k.table(6, 11, 49, 3, 5, 'dark_oak').set(6, 12, 49, 'flower_pot').set(8, 12, 51, 'candle[candles=3,lit=true]').set(7, 12, 52, 'white_carpet').set(7, 12, 53, 'red_carpet')
    for z in (50, 52):
        k.chair(5, 11, z, 'east', 'dark_oak_stairs').chair(9, 11, z, 'west', 'dark_oak_stairs')
    k.stove(4, 11, 57, 'east', 0).set(4, 11, 58, 'barrel[facing=up]')
    k.loot(8, 11, 34, 'south')
    k.set(7, 15, 40, 'lantern[hanging=true]').set(7, 15, 56, 'lantern[hanging=true]')
    k.ladder(4, 63, 11, 16, 'north', 'red_concrete').air(4, 17, 63, 4, 19, 63)
    # The top one is a stand for whoever had an opinion. They looked at him through the glass.
    for i in range(4):
        for x in (6, 7):
            k.air(x, 18 + i, 64 - i, x, 21 + i, 64 - i)
            k.set(x, 17 + i, 64 - i, 'dark_oak_stairs[facing=north]')
            if i:
                k.fill(x, 17, 64 - i, x, 16 + i, 64 - i, 'gray_concrete')
    for cz in (37, 52):
        for y in range(21, 36):
            for z in range(cz - 8, cz + 9):
                d = math.hypot(y - 28, z - cz)
                if d <= 7.6:
                    k.fill(13, y, z, 14 if d > 6.2 else 13, y, z, 'black_concrete' if d > 6.2 else 'light_gray_stained_glass' if (y + z) % 9 > 1 else 'white_stained_glass')
        for z in (cz - 4, cz, cz + 4):
            k.chair(9, 21, z, 'east', 'dark_oak_stairs')
        k.set(10, 21, cz - 2, 'dark_oak_fence').set(10, 22, cz - 2, 'candle[candles=1,lit=true]')
    for i in range(-3, 4):
        y = 30 + round(1.4 - i * i * 0.15)
        k.fill(13, y, 44.5 + i, 14, y + 1, 44.5 + i, 'black_concrete')
    for z in (29, 60):
        k.line((13, 30, z), (3, 30, z), 'black_concrete').line((3, 30, z), (0, 24, z), 'black_concrete')
    k.set(9, 21, 45, 'dark_oak_fence').set(9, 22, 45, 'decorated_pot').set(8, 21, 45, 'red_carpet')
    k.note(6, 21, 46, 'Seat Three', 'It has presence. I will give it that. I would not give it a face.', 'He stood up in the middle of my sentence.\n\nI have put that down as a fault of the drawing.', facing='west')
    # The rule is how you get up from outside.
    for i in range(27):
        s = 1 + i * 0.5
        for x in range(8, 14):
            tick = x in ((11, 12, 13) if i % 9 == 1 else (13,)) and i % 3 == 1
            slab = 'black_concrete_slab' if tick else 'birch_slab' if x > 8 else 'cut_copper_slab'
            if s != int(s):
                k.set(x, int(s), 100 - i, slab + '[type=bottom]')
            elif i:
                k.set(x, int(s) - 1, 100 - i, slab + '[type=top]')

    # the ink bottle and the pen that was left in it
    for y in range(0, 14):
        k.disc(13, y, 13, 9, 'black_concrete' if y < 10 else 'light_gray_stained_glass').disc(13, y, 13, 7.6, 'cc:drawn_ink' if y in (0, 8, 9) else 'air')
    for y, r in ((14, 8.4), (15, 7.2), (16, 5.6)):
        k.disc(13, y, 13, r, 'light_gray_stained_glass').disc(13, y, 13, r - 1.6, 'air')
    for y in (17, 18, 19):
        k.disc(13, y, 13, 4.6 if y < 19 else 5.8, 'white_stained_glass' if y < 19 else 'light_gray_concrete').disc(13, y, 13, 3.2, 'air')
    for u in range(-7, 8):
        z = 13 + round(math.sqrt(9.4 ** 2 - u * u))
        for y in range(1, 9):
            k.set(13 + u, y, z, INK if abs(u) == 7 or y in (1, 8) else SHEET)
            if abs(u) > 4:
                k.set(13 + u, y, z - 1, 'black_concrete')
    for u, v in pixels('INK')[0]:
        k.set(8 + u, 7 - v, 13 + round(math.sqrt(9.4 ** 2 - (u - 5) ** 2)), INK)
    k.air(12, 1, 20, 12, 2, 25).door(12, 1, 22, 'south', 'dark_oak_door')
    for a in range(5):
        x, z = 13 + round(5.6 * math.cos(a * 1.1 - 2.6)), 13 + round(5.6 * math.sin(a * 1.1 - 2.6))
        k.set(x, 1, z, 'cauldron' if a % 2 else 'barrel[facing=up]')
        if a % 2 == 0:
            k.set(x, 2, z, 'black_candle[candles=3,lit=true]')
    k.ladder(15, 6, 1, 9, 'south', 'black_concrete').set(13, 7, 13, 'soul_lantern[hanging=true]')
    k.fill(17, 1, 15, 18, 1, 16, 'black_wool').set(17, 2, 15, 'black_carpet').set(16, 1, 17, 'decorated_pot')
    rod(k, (9, 10, 16), (27, 39, 3), 1.2, lambda t, off, turn: 'iron_block' if t < 5 else BLACK if t < 9 else RED if t < 31 else 'black_concrete')
    k.set(17, 10, 10, 'barrel[facing=up]').set(17, 11, 10, 'lantern').set(16, 10, 17, 'dark_oak_stairs[facing=south]')
    askew(k, (25, 4, 13), (1, 0.4, 0), (-0.4, 1, 0), (2.2, 4.4, 4.4), lambda u, v, w: ('black_concrete' if abs(u) > 1.2 else RED) if math.hypot(v, w) < 4.6 else None)

    # the pot the pencils stand in
    PX, PZ = 81, 12
    k.drum(PX, 1, 20, PZ, 10, 'white_concrete', inside='air')
    k.drum(PX, 1, 20, PZ, 9, {'smooth_quartz': 3, 'white_concrete': 2}, inside='air')
    for y in (1, 2, 19, 20):
        k.disc(PX, y, PZ, 10.4, 'black_concrete', inner=8.8)
    for u, v in pixels('MFLUX')[0]:
        k.set(PX - 9 + u, 14 - v, PZ + round(math.sqrt(10.9 ** 2 - (u - 9) ** 2)), INK)
    k.disc(PX, 0, PZ, 9, 'dark_oak_planks').disc(PX, 8, PZ, 8.4, 'birch_planks').disc(PX, 16, PZ, 8.4, 'birch_planks')
    k.air(PX - 1, 1, PZ + 7, PX, 3, PZ + 11).door(PX - 1, 1, PZ + 10, 'south', 'dark_oak_door', opened=True).door(PX, 1, PZ + 10, 'south', 'dark_oak_door', opened=True)
    for x in (PX - 2, PX + 1):
        k.fill(x, 1, PZ + 11, x, 3, PZ + 11, 'black_concrete')
    k.fill(PX - 2, 4, PZ + 11, PX + 1, 4, PZ + 11, 'black_concrete')
    k.spiral(PX, PZ, 1, 8, 'birch_slab', BEAM).spiral(PX, PZ, 9, 16, 'birch_slab', BEAM)
    # Stubs, stacked like logs, and the bench where the next one was being sharpened.
    for i, (x, z) in enumerate(((PX - 6, PZ - 3), (PX - 6, PZ - 1), (PX - 6, PZ + 1))):
        k.fill(x, 1, z, x + 1, 1, z, 'stripped_birch_log[axis=x]').set(x + 2, 1, z, 'black_concrete')
        if i < 2:
            k.fill(x, 2, z, x + 1, 2, z, 'stripped_birch_log[axis=x]')
    k.fill(PX + 4, 1, PZ - 4, PX + 5, 1, PZ - 2, 'barrel[facing=up]').set(PX + 4, 2, PZ - 3, 'lantern').set(PX + 5, 1, PZ + 2, 'grindstone[face=floor]').set(PX + 5, 1, PZ + 3, 'crafting_table')
    k.set(PX, 7, PZ + 4, 'lantern[hanging=true]').set(PX, 15, PZ + 4, 'lantern[hanging=true]')
    k.bed(PX - 5, 9, PZ - 2, 'north', 'white').desk(PX + 4, 9, PZ - 3, 'south', 3, 'dark_oak').set(PX - 5, 9, PZ + 3, 'barrel[facing=up]').set(PX + 4, 9, PZ + 4, 'loom[facing=west]')
    k.rug(PX - 4, PZ + 3, PX - 1, PZ + 5, 9, 'light_gray', 'white')
    for x, z, dx, dz, top, body in ((PX - 5, PZ - 3, -5, -4, 50, ('black_concrete', 'polished_blackstone')), (PX + 1, PZ - 6, 1, -4, 45, ('white_concrete', 'light_gray_concrete')),
                                    (PX + 5, PZ - 1, 5, -3, 53, ('gray_concrete', 'black_concrete')), (PX - 4, PZ + 4, -7, 1, 42, ('light_gray_concrete', 'white_concrete'))):
        pencil(k, (x + dx, top, z + dz), (x, 17, z), 1.5, body)
    # A brush among them.
    rod(k, (PX + 5, 17, PZ + 4), (PX + 10, 38, PZ + 7), 0.9, lambda t, off, turn: 'dark_oak_wood[axis=y]')
    rod(k, (PX + 10, 38, PZ + 7), (PX + 11.4, 44, PZ + 7.8), 1.4, lambda t, off, turn: 'iron_block')
    rod(k, (PX + 11.4, 44, PZ + 7.8), (PX + 13.2, 52, PZ + 8.8), 2.2, lambda t, off, turn: None if off > 2.4 - max(0, t - 3) * 0.42 else 'white_wool' if t < 5 else 'black_wool')
    k.loot(PX - 1, 17, PZ - 5, 'south').set(PX + 1, 17, PZ + 6, 'lantern')
    k.note(PX + 1, 17, PZ + 3, 'Inventory of the Pot', 'Pencils, black: four.\nBrush: one.\nPencil, red: one.', 'Pencil, red: none. The place where it stood is still warm.',
           'It has been seen going round by itself. On looking closer there was somebody on the end of it.', facing='north')

    # the set square, stood in the crack along the edge of the board. The hole in it is the gate
    for z in range(28, 69):
        top = 1 + 35 * (68 - z) / 40
        for y in range(1, int(top) + 1):
            if z > 36 and y < top - 11.5:
                continue
            hyp = (top - y) * 0.75
            edge = z == 28 or hyp < 1.0 or z == 36 and y < 18 or 0 <= 11.5 - (top - y) < 1.4 and z > 36
            tick = 1 <= hyp < 3 and z % 4 == 0 or z in (29, 30) and y % 3 == 0
            k.fill(90, y, z, 91, y, z, 'black_concrete' if edge else INK if tick else 'light_gray_stained_glass')
    k.fill(88, 1, 25, 93, 3, 30, BLACK).fill(88, 4, 25, 93, 4, 30, 'white_concrete').fill(90, 1, 28, 91, 4, 30, 'black_concrete')
    k.fill(88, 1, 66, 93, 2, 69, BLACK).fill(90, 1, 66, 91, 2, 69, 'black_concrete')
    for z in (38, 57):
        k.set(93, 1, z, 'dark_oak_fence').set(93, 2, z, 'dark_oak_fence').set(93, 3, z, 'lantern')

    # a mug, with the ring it left the time before
    TX, TZ = 93, 89
    k.drum(TX, 1, 10, TZ, 7, 'white_concrete', inside='brown_terracotta').disc(TX, 11, TZ, 7, 'white_concrete', inner=5.7).disc(TX, 10, TZ, 5.6, 'brown_terracotta')
    for y in (1, 9):
        k.disc(TX, y, TZ, 7.4, 'black_concrete', inner=6)
    for i in range(40):
        a = -1.7 + 3.4 * i / 39
        x, y = TX - 6 - 4 * math.cos(a), 6 + 3.4 * math.sin(a)
        k.fill(x, y, TZ, x + 1, y, TZ + 1, 'white_concrete')
    rod(k, (TX + 2, 10, TZ), (TX + 7, 19, TZ - 5), 0.6, lambda t, off, turn: 'iron_block')
    k.fill(TX + 8, 6, TZ + 1, TX + 8, 11, TZ + 1, 'white_wool').fill(TX + 8, 3, TZ, TX + 8, 5, TZ + 2, RED).set(TX + 8, 4, TZ + 1, 'white_concrete')
    for i in range(200):
        a = TAU * i / 200
        x, z = round(80 + 7.5 * math.cos(a)), round(92 + 7.5 * math.sin(a))
        if (i // 9) % 7 and z < 102 and not k.empty(x, 0, z) and z > MZ + 32:
            k.set(x, 0, z, 'brown_terracotta')

    # the sharpener. Whatever goes in comes out shorter
    SX, SZ = 53, 87
    for z in range(SZ, 102):
        d = z - SZ
        top = 14 - round(d * 0.42)
        for x in range(SX - 10, SX + 11):
            grip = 3 < d < 12
            if grip and abs(x - SX) > 9.5:
                continue
            for y in range(1, top + 1):
                k.set(x, y, z, 'iron_block' if grip and abs(x - SX) >= 9 and z % 2 else 'polished_blackstone' if y == top else 'black_concrete' if y == 1 else 'gray_concrete')
        # The hole, round as a tunnel and flat to walk on.
        if d <= 11:
            r = 7.0 - max(0, d - 8) * 1.4
            for x in range(SX - 8, SX + 9):
                for y in range(1, 14):
                    e = math.hypot(x - SX, y - 5.4)
                    if e <= r:
                        k.set(x, y, z, 'air')
                    elif e <= r + 1 and y < top:
                        k.set(x, y, z, 'iron_block' if (int((math.atan2(y - 5.4, x - SX) / TAU) * 24) + d) % 4 == 0 else 'polished_blackstone')
                    if e <= r and y == 1:
                        k.set(x, 0, z, 'polished_blackstone_bricks')
        # The blade along the top of it, with its slot and its screw.
        if 1 <= d <= 12:
            k.fill(SX - 5, top + 1, z, SX + 4, top + 1, z, 'smooth_quartz' if d < 12 else 'iron_block').set(SX + 5, top + 1, z, 'iron_block')
            k.set(SX - 6, top, z, 'black_concrete').set(SX - 7, top, z, 'black_concrete')
        if 4 <= d <= 8:
            for x in range(SX - 2, SX + 3):
                if math.hypot(x - SX, d - 6) < 2.4:
                    k.set(x, top + 2, z, 'black_concrete' if d - 6 == x - SX else 'iron_block')
    for u, v in pixels('MFLUX')[0]:
        k.set(SX - 9 + u, 7 - v, 101, 'iron_block')
    k.set(SX - 5, 1, SZ + 1, 'lantern').set(SX + 5, 1, SZ + 1, 'lantern')
    k.note(SX - 7, 1, SZ - 2, 'Tied to the Sharpener', 'A pencil goes in long and comes out short. We went in after one to see where the rest of it goes.', 'It goes a long way.\n\nBring a coat.', facing='north')
    k.note(MX + 6, 1, MZ - 32, 'In the Margin, in Red', 'Too stiff. Arms wrong. Where is the face.\n\nAgain.', 'Better. Still no face.\n\nAgain.', 'Leave it. It is starting to draw back.', facing='south')
    k.stand(MX - 3, 1, MZ - 33, 0, 'linework')
    # The shavings. Somebody has slept in the biggest.
    shaving(k, 33, 92, 7, 0.55, 0.78)
    shaving(k, 72, 94, 6, 0.8, 0.7, wood='stripped_oak_wood[axis=y]', fold='oak_planks', rim='black_concrete')
    shaving(k, 22, 95, 4, 0.2, 0.6)
    k.bed(33, 1, 93, 'east', 'light_gray').set(32, 1, 91, 'barrel[facing=up]').set(32, 2, 91, 'candle[candles=1,lit=true]')
    # Two he threw away himself.
    folded(k, 98, 5, 14, 5, PAPER, LEAD, 3)
    folded(k, 100, 2, 47, 2.6, PAPER, LEAD, 5)
    for x in range(MX - 24, MX + 25, 8):
        for z in range(MZ - 24, MZ + 25, 8):
            k.set(x, 5, z, 'light[level=15]')
    k.lair((MX, 1, MZ), (SX, 1, SZ + 6))
    finish(k)


# 5. The Waste Basket

def waste_basket(c):
    """A wire basket on its side with the drafts of a house in it, crumpled up. Each of them has one room and each of the rooms has one thing wrong with it."""
    k = Potter(c.build('blank_waste_basket', (68, 44, 62), 'the basket under the desk, kicked over. Every house that was drawn here and thrown away is still in it, and whoever crumpled them up did not look whether '
                       'there was anybody at home. The one at the top has nothing wrong with it'), grain=(3.1, 1.9))
    Z = 27                                                 # the middle line of the basket
    lived = set()                                          # what is inside a room, where no wire goes

    def wide(x):
        return 15 + 5 * (x - 3) / 35

    def clip(x, y, z):
        return -99.0 if x > 38 else max(math.hypot(y - wide(x) + 1, z - Z) - wide(x) + 0.7, 3.6 - x)

    def room(cx, cy, cz, r, seed, floor, planks='birch_planks'):
        """A ball with a room in it: gives the cells of its floor somebody can stand on."""
        inside = folded(k, cx, cy, cz, r, PAPER, LEAD, seed, 1.6, clip)
        lived.update(inside)
        for x, y, z in inside:
            if y <= floor:
                k.set(x, y, z, planks if y == floor else SHEET)
        return {(x, z) for x, y, z in inside if y == floor + 1 and (x, y + 1, z) in inside}

    def lantern(x, y, z):
        """One that hangs from whatever is over a place."""
        while k.get(x, y + 1, z) in (None, 'air') and y < 42:
            y += 1
        k.set(x, y, z, 'lantern[hanging=true]')

    # what is in it
    folded(k, 9, 11, 27, 8.5, PAPER, LEAD, 41, None, clip)
    folded(k, 8, 8, 15, 6, PAPER, LEAD, 42, None, clip)
    folded(k, 8, 8, 39, 6.5, PAPER, LEAD, 43, None, clip)
    folded(k, 33, 5, 40, 5, PAPER, LEAD, 44, None, clip)
    folded(k, 32, 17, 37, 5, PAPER, LEAD, 45, None, clip)
    folded(k, 13, 12, 32, 5, PAPER, LEAD, 46, None, clip)
    folded(k, 13, 12, 22, 5, PAPER, LEAD, 47, None, clip)
    room(22, 10, 18, 9.4, 2, 4)
    hall = room(22, 10, 36, 9.4, 3, 4)
    room(41, 8, 19, 9.6, 4, 2, 'dark_oak_planks')
    room(20, 23, 27, 9.4, 7, 18, 'dark_oak_planks')
    # The floor between them, trodden flat, and the way up to it from the mouth.
    k.air(16, 5, 25, 31, 9, 29).air(31, 1, 26, 40, 6, 29)
    k.fill(15, 1, 24, 27, 4, 30, PAPER)
    for i in range(4):
        k.fill(28 + i, 1, 26, 28 + i, 3 - i, 28, PAPER)
        for z in (26, 27, 28):
            k.set(28 + i, 4 - i, z, 'smooth_quartz_stairs[facing=west]')
    for x, y, z in ((30, 1, 25), (31, 1, 25), (29, 1, 29), (30, 1, 29), (33, 1, 30)):
        k.fill(x, y, z, x, y + 1, z, PAPER)

    # The first, in the mouth: a kitchen somebody drew with the sheet the wrong way up. The lamp stands on the floor and the table does not.
    k.air(40, 3, 23, 41, 5, 31).fill(40, 1, 23, 41, 2, 27, SHEET)
    for y in range(3, 7):
        for x in (39, 42):
            k.set(x, y, 27, INK)
        k.set(39 + y - 3, 6, 27, INK)
    for i in range(2):
        k.fill(40, 0, 28 + i, 41, 1 - i, 28 + i, SHEET).fill(40, 2 - i, 28 + i, 41, 2 - i, 28 + i, 'smooth_quartz_stairs[facing=north]')
    TOP = 12
    for x in range(33, 50):
        for z in range(11, 28):
            if k.get(x, TOP - 1, z) == 'air' and math.hypot(x - 41, z - 19) < 8.4:
                k.set(x, TOP, z, 'spruce_planks')
    k.fill(39, TOP - 2, 18, 42, TOP - 2, 19, 'dark_oak_slab[type=bottom]')
    for x, z in ((39, 18), (42, 18), (39, 19), (42, 19)):
        k.set(x, TOP - 1, z, 'dark_oak_fence').set(x, TOP - 2, z, 'dark_oak_planks')
    for x, z, way in ((40, 17, 'south'), (41, 17, 'south'), (40, 20, 'north'), (41, 20, 'north')):
        k.set(x, TOP - 1, z, 'dark_oak_stairs[facing=%s,half=top]' % BACK[way])
    k.fill(46, TOP - 1, 17, 46, TOP - 1, 20, 'smoker[facing=west,lit=true]').set(46, TOP - 1, 18, 'barrel[facing=west]').set(46, TOP - 1, 20, 'barrel[facing=down]')
    k.fill(41, 3, 14, 41, 4, 14, 'dark_oak_fence').set(41, 5, 14, 'lantern')
    for dx, dz in ((1, 0), (-1, 0), (0, -1)):
        k.set(41 + dx, 4, 14 + dz, 'dark_oak_fence').set(41 + dx, 5, 14 + dz, 'lantern')
    k.note(45, 3, 22, 'Draft 7', 'Kitchen. Table for four. Rejected.', 'The soup stayed in the pan for as long as nobody looked at it.', facing='west')

    # The second has stairs in it and no reason for them. One goes on through the lid of it.
    k.air(21, 5, 22, 22, 7, 26)
    for y in range(5, 9):
        for x in (20, 23):
            k.soft(x, y, 25, INK)
    k.fill(20, 8, 25, 23, 8, 25, INK)
    for i in range(14):
        for x in (24, 25):
            k.air(x, 6 + i, 15 + i, x, 8 + i, 15 + i)
            k.set(x, 5 + i, 15 + i, 'dark_oak_stairs[facing=south]' if i < 13 else 'dark_oak_planks')
            if 0 < i < 13:
                k.set(x, 4 + i, 15 + i, 'dark_oak_stairs[facing=north,half=top]')
    for x0, y0, z0, dx, dz, n, up in ((21, 5, 15, -1, 0, 4, 1), (17, 5, 18, 0, 1, 4, 1), (17, 13, 20, 1, 0, 5, -1), (22, 14, 14, 0, 1, 5, -1), (19, 9, 21, 0, -1, 4, 1)):
        way = next(w for w, d in DIRS.items() if d == ((dx, dz) if up > 0 else (-dx, -dz)))
        for i in range(n):
            for j in (0, 1):
                x, y, z = x0 + dx * i + j * abs(dz), y0 + up * i, z0 + dz * i + j * abs(dx)
                if k.get(x, y, z) == 'air':
                    k.set(x, y, z, 'birch_stairs[facing=%s%s]' % (way, '' if up > 0 else ',half=top'))
    k.set(20, 5, 20, 'lantern')

    # The third is all doors. Behind one of them there is a cupboard and behind the others there is paper.
    k.air(21, 5, 28, 22, 7, 32)
    for y in range(5, 9):
        for x in (20, 23):
            k.soft(x, y, 29, INK)
    k.fill(20, 8, 29, 23, 8, 29, INK)
    wides, deeps = sorted({u for u, v in hall}), sorted({v for u, v in hall})
    doors = [(min(u for u, v in hall if v == z), z, 'east') for z in deeps[2:-2:2]] + [(max(u for u, v in hall if v == z), z, 'west') for z in deeps[2:-2:2]]
    doors += [(x, max(v for u, v in hall if u == x), 'north') for x in wides[2:-2:2]]
    for n, (x, z, way) in enumerate(doors):
        dx, dz = DIRS[way]
        k.fill(x, 4, z, x - dx, 4, z - dz, 'birch_planks').fill(x - dx, 5, z - dz, x - dx, 7, z - dz, SHEET).set(x, 7, z, SHEET)
        k.door(x, 5, z, way, ('dark_oak_door', 'birch_door', 'spruce_door')[n % 3], opened=n == 1)
        if n == 1:
            k.fill(x - 3, 4, z - 1, x - 1, 7, z + 1, SHEET).air(x - 1, 5, z, x - 1, 6, z).loot(x - 2, 5, z, 'east', kind='barrel')
    k.set(22, 5, 35, 'lantern')
    k.note(20, 5, 34, 'Draft 12', 'Hall. Doors: yes. Rejected.', 'We asked which was the front door. He said he had wanted to give them the choice.', facing='north')

    # The one on top is a good room. There is a bed and a lamp and a view, and it went in with the rest.
    k.air(24, 19, 28, 25, 21, 29)
    k.air(26, 20, 26, 31, 22, 28)
    for z in (25, 29):
        k.fill(28, 19, z, 28, 23, z, 'dark_oak_planks')
    k.fill(28, 19, 26, 28, 19, 28, 'dark_oak_planks').fill(28, 23, 26, 28, 23, 28, 'dark_oak_planks').fill(28, 20, 26, 28, 22, 28, 'glass_pane')
    k.bed(16, 19, 24, 'west', 'red').set(15, 19, 25, 'barrel[facing=up]').set(15, 20, 25, 'candle[candles=3,lit=true]')
    k.rug(17, 26, 22, 30, 19, 'red', 'white')
    k.set(16, 19, 31, 'bookshelf').set(17, 19, 32, 'bookshelf').set(18, 19, 32, 'bookshelf').set(16, 20, 31, 'bookshelf').set(17, 20, 32, 'bookshelf').set(18, 20, 32, 'flower_pot')
    k.fill(22, 19, 32, 24, 19, 32, 'dark_oak_slab[type=top]').set(23, 19, 31, 'dark_oak_stairs[facing=north]').set(22, 20, 32, 'candle[candles=1,lit=true]').set(24, 20, 32, 'white_carpet')
    k.loot(15, 19, 28, 'east').stand(15, 19, 30, -90, 'linework')
    lantern(20, 20, 28)
    k.note(20, 19, 23, 'Draft 31', 'Bedroom. Bed, lamp, books, window. Rejected.', 'We have been over it for two days with a rule and a square. There is nothing wrong with this one.',
           'He said that was what was wrong with it.\n\nWe have moved in.', facing='south')

    # the basket itself
    def wire_at(x, y, z, block='black_concrete'):
        now = k.get(x, y, z)
        if 0 <= y and (now is None or now == 'air' or y == 0) and (x, y, z) not in lived:
            if not (28 <= x <= 42 and y < 7 and 25 <= z <= 30):
                k.set(x, y, z, block)
    for i in range(22):
        a = TAU * (i + 0.5) / 22
        for x in range(3, 41):
            wire_at(x, round(wide(x) - 1 + wide(x) * math.sin(a)), round(Z + wide(x) * math.cos(a)))
    for x in (3, 12, 21, 30):
        for i in range(260):
            a = TAU * i / 260
            wire_at(x, round(wide(x) - 1 + wide(x) * math.sin(a)), round(Z + wide(x) * math.cos(a)), 'polished_blackstone')
    for i in range(420):
        a = TAU * i / 420
        for x, r in ((39, 20.4), (39, 21.2), (40, 20.4), (40, 21.2), (41, 20.8)):
            wire_at(x, round(19 + r * math.sin(a)), round(Z + r * math.cos(a)))
    for r in (6, 11):
        for i in range(100):
            wire_at(3, round(14 + r * math.sin(TAU * i / 100)), round(Z + r * math.cos(TAU * i / 100)))
    for i in range(12):
        for r in range(16):
            wire_at(3, round(14 + r * math.sin(TAU * i / 12)), round(Z + r * math.cos(TAU * i / 12)))

    # what rolled out. Somebody had an apple with it
    AX, AY, AZ = 50, 5, 50
    for x in range(AX - 11, AX + 12):
        t = abs(x - AX) / 11
        r = 4.4 + 2.9 * t ** 2.2 - (1.6 if t > 0.95 else 0)
        for y in range(0, 15):
            for z in range(AZ - 8, AZ + 9):
                e = math.hypot(y - AY, z - AZ)
                if e > r + 0.3 or y < 1:
                    continue
                skin = t > 0.62 + 0.09 * math.sin(math.atan2(y - AY, z - AZ) * 5) and (e > r - 1.2 or t > 0.9)
                if skin:
                    k.set(x, y, z, 'red_concrete' if (x + y) % 5 else 'red_terracotta')
                elif t < 0.72 and e < r - 1.3 and y > 2:
                    k.set(x, y, z, 'air')
                else:
                    k.set(x, y, z, {'smooth_sandstone': 3, 'birch_planks': 1})
    for x, y, s in ((AX - 4, 7, -1), (AX + 3, 7, -1), (AX - 2, 7, 1), (AX + 3, 6, 1)):
        k.set(x, y, AZ + s * 4, 'dark_oak_planks').set(x, y - 1, AZ + s * 4, 'dark_oak_planks')
    k.line((AX + 11, AY, AZ), (AX + 15, AY + 4, AZ - 2), 'dark_oak_wood[axis=y]')
    # The hole a worm made. It goes in here and it does not come out on the other side.
    k.air(AX - 1, 3, AZ - 6, AX, 5, AZ - 2)
    for i in range(3):
        k.fill(AX - 1, 0, AZ - 4 - i, AX, 1 - i if i < 2 else 0, AZ - 4 - i, 'smooth_sandstone')
        k.fill(AX - 1, 2 - i, AZ - 4 - i, AX, 2 - i, AZ - 4 - i, 'smooth_sandstone_stairs[facing=south]' if i < 2 else 'smooth_sandstone')
    k.bed(AX + 4, 3, AZ + 1, 'east', 'red').set(AX + 5, 3, AZ - 1, 'barrel[facing=up]').set(AX + 5, 4, AZ - 1, 'candle[candles=2,lit=true]').set(AX - 5, 3, AZ + 1, 'crafting_table').set(AX - 5, 3, AZ - 1, 'barrel[facing=east]')
    lantern(AX + 1, 5, AZ)
    k.set(AX - 3, 3, AZ + 2, 'dark_oak_stairs[facing=south]')
    k.note(AX + 2, 3, AZ + 2, 'Written with a Pip', 'I found the hole the first week. A worm made it. You go in at one end and you are somewhere else.',
           'I told the firm. They asked for the hole. Then they asked for the worm.\n\nI said there was only ever the apple.', facing='north')
    for x, y, z, r, seed in ((57, 5, 12, 5.6, 51), (63, 2, 22, 3.2, 52), (28, 4, 54, 5.0, 53), (13, 2, 55, 3.4, 54), (48, 2, 7, 2.6, 55), (36, 2, 57, 2.4, 57)):
        folded(k, x, y, z, r, PAPER, LEAD, seed)
    # The last one was smoothed out again and looked at for a long time.
    front = ('.....##.....', '....#..#..#.', '...#....#.#.', '..#......##.', '.##########.', '.#........#.', '.#.##..##.#.', '.#.##..##.#.', '.#........#.', '.#...##...#.', '.#...##...#.', '.##########.')
    for x in range(43, 67):
        for z in range(19, 42):
            u, v = x - 54, z - 30
            edge = max(abs(u + 0.12 * v) / 11.4, abs(v - 0.1 * u) / 10.4)
            if edge > 1:
                continue
            crease = min(abs(u * 0.6 + v - 2), abs(u - v * 0.7 + 3), abs(u + v * 0.3 - 7), abs(v - u * 0.2 + 7)) < 0.5
            i, j = u + 9, v + 7
            drawn = 0 <= j < 12 and 0 <= i < 12 and front[j][i] == '#'
            k.set(x, 0, z, INK if drawn else LEAD if crease or edge > 0.93 else SHEET)
            if edge > 0.86 and (x * 3 + z) % 7 < 3 and not 44 <= x <= 48:
                k.soft(x, 1, z, 'smooth_quartz_slab[type=bottom]')
    written(k, 'NO', 58, 0, 27, RED)
    k.set(46, 1, 31, 'dark_oak_fence').set(46, 2, 31, 'dark_oak_fence').set(46, 3, 31, 'lantern')
    pencil(k, (60, 2, 38), (65, 2, 47), 1.0, ('black_concrete', 'polished_blackstone'), cone=4)

    def yard(x, z):
        d = min(max(abs(x - 22) / 24, abs(z - 27) / 24), math.hypot((x - 52) / 18, (z - 30) / 27), math.hypot((x - 30) / 24, (z - 48) / 13))
        return d + 0.08 * math.sin(x * 0.5) * math.cos(z * 0.6)
    k.ground(LAID, yard, 4)
    finish(k)


# 6. The Paper Plane

def dart(k, x, y, z, way, n=4, fin=INK):
    """A paper plane somebody could carry: x, y, z is its nose and way where it was going."""
    for i in range(n):
        wide = (i + 1) * 2 // 3
        for w in range(-wide, wide + 1):
            dx, dz = k.way(way, -i, w)
            k.soft(x + dx, y, z + dz, 'smooth_quartz_slab[type=bottom]' if w else SHEET if i else 'smooth_quartz_slab[type=bottom]')
    dx, dz = k.way(way, -(n - 1), 0)
    return k.set(x + dx, y, z + dz, fin)


def paper_plane(c):
    """The last reading, folded into a plane as long as a street, with its nose in the page eleven metres from where they let go of it."""
    k = Potter(c.build('blank_paper_plane', (68, 36, 64), 'the last reading they ever took, folded into a plane for six and shot off with a rubber band. It was meant to get to the edge of the page. It is fifty metres long and '
                       'it flew eleven, so most of it never left'), grain=(3.3, 2.1))
    NOSE, Z = 57, 31

    def top(x, w):
        return 2.5 + 0.42 * (NOSE - x) + 0.13 * abs(w) - 0.1 * w

    def lay(x, z, t, full, slab):
        """The top of something thin at any half height."""
        if t - math.floor(t) >= 0.5:
            k.set(x, math.floor(t), z, slab + '[type=bottom]')
        else:
            k.set(x, math.floor(t) - 1, z, full)

    # the plane: two wings off a fold, and the fold is deep enough to sit in
    lit = {(u, v) for u, v in pixels('MFLUX')[0]}
    for x in range(7, NOSE - 1):
        s = NOSE - x
        g, deep, span = 0.1 * s, 0.2 * s, 0.42 * s + 0.8
        for z in range(Z - 24, Z + 25):
            w = z - Z
            a = abs(w)
            if a < g - 0.4 or a > span:
                continue
            u, v = x - 11, w - 9
            if a > span - 1.1 or x == 7:
                full, slab = INK, 'black_concrete_slab'
            elif (a > span - 3 and s // 3 % 2 or x < 10 and z // 3 % 2) and s > 12:      # the edge a letter has when it goes by air
                full, slab = RED, 'red_concrete_slab'
            elif w > 0 and 9 <= x <= 31 and 7 <= w <= 15:
                full, slab = (INK, 'black_concrete_slab') if (u, v) in lit else (SHEET, 'smooth_quartz_slab')
            elif a < g + 0.7 or round(s * 0.55 + a) % 6 == 0 and (w < 0 or x > 33):
                full, slab = LEAD, 'smooth_quartz_slab'
            else:
                full, slab = SHEET, 'smooth_quartz_slab'
            lay(x, z, top(x, w), full, slab)
        # The fold itself, and what is packed into the bottom of it.
        for side in (-1, 1):
            high = top(x, side * g)
            for y in range(math.ceil(high - deep), math.floor(high)):
                a = g * (1 - (high - y - 0.5) / deep)
                k.set(x, y, Z + side * round(a), SHEET if y % 3 else 'smooth_quartz')
                for w in range(0, round(a)):
                    if y < 5.5 + 0.22 * s:
                        k.set(x, y, Z + side * w, SHEET)
        if 21 <= s <= 49:
            for w in range(-2, 3):
                lay(x, Z + w, 6.5 + 0.22 * s, 'birch_planks', 'birch_slab')
    # The nose, which took all of it.
    folded(k, NOSE + 1, 3, Z, 4.6, PAPER, LEAD, 71)
    for x, y, z, along, up, half in ((61, 2, 26, (1, 0.5, -0.7), (-0.5, 1, 0.3), (3.4, 0.6, 2.6)), (62, 2, 34, (1, 0.6, 0.5), (-0.6, 1, -0.3), (3.6, 0.6, 2.4)),
                                     (55, 2, 25, (0.2, 0.7, -1), (0, 1, 0.7), (3, 0.6, 2.6)), (54, 2, 37, (0.1, 0.7, 1), (0, 1, -0.7), (3, 0.6, 2.8)), (64, 1, 30, (1, 0.35, 0), (-0.35, 1, 0), (2.6, 0.6, 2.4))):
        askew(k, (x, y, z), along, up, half, lambda u, v, w: LEAD if abs(w) > 2 else SHEET)
    # The scar it made: through the page and down to the wood.
    for x in range(46, 57):
        for z in range(Z - 5, Z + 6):
            a = abs(z - Z) + 0.8 * math.sin(x * 1.7 + z)
            if a < 3 and k.empty(x, 1, z):
                k.set(x, 0, z, 'dark_oak_planks' if x % 4 else 'dark_oak_wood[axis=z]')
            elif 3 <= a < 5 and k.empty(x, 1, z):
                k.set(x, 1, z, SHEET if (x + z) % 3 else 'smooth_quartz_slab[type=bottom]')

    # the cabin. Six seats, a rack for the luggage and the last box of all in the tail
    def deck(x):
        return math.floor(6.5 + 0.22 * (NOSE - x) + 0.49)
    for x in (26, 23, 20):
        y = deck(x)
        for w in (-2, 2):
            k.fill(x, y - 1, Z + w, x, y - 1, Z + w, 'birch_planks')
            k.chair(x, y, Z + w, 'east', 'dark_oak_stairs')
    y = deck(11)
    for x in (9, 10, 11):
        for w in (-2, 2):
            k.fill(x, y - 1, Z + w, x, y - 1, Z + w, 'birch_planks')
    k.loot(9, y, Z - 2, 'south').set(10, y, Z - 2, 'barrel[facing=up]').set(10, y + 1, Z - 2, 'barrel[facing=south]').set(9, y, Z + 2, 'barrel[facing=up]').set(10, y, Z + 2, 'light_gray_wool').set(11, y, Z + 2, 'red_wool')
    k.set(11, y + 1, Z + 2, 'candle[candles=2,lit=true]')
    for w in range(-2, 3):
        k.set(8, y - 1, Z + w, 'birch_planks').set(8, y, Z + w, 'dark_oak_fence')
    k.stand(11, y, Z - 1, 90, 'linework')
    # Lamps along both edges of the fold, so that they would find the way back to their seats.
    for x in (12, 19, 26, 33):
        for w in (-1, 1):
            z = Z + w * math.ceil(0.1 * (NOSE - x) + 1.4)
            y = next(q for q in range(33, 1, -1) if not k.empty(x, q, z))
            if '_slab' in str(k.get(x, y, z)):
                k.set(x, y, z, SHEET)
            k.set(x, y + 1, z, 'polished_blackstone_wall').set(x, y + 2, z, 'lantern')

    # the stairs they had made for it, on wheels, although it was never going to need them twice
    DX = 16
    y = deck(DX)
    n = y - 1
    k.air(DX, y, Z + 1, DX + 1, y + 2, Z + 6)
    k.flight(DX, 1, Z + 4 + n, 'north', n, 2, 'dark_oak_stairs', rail='dark_oak_fence')
    k.fill(DX - 1, y - 1, Z + 2, DX + 2, y - 1, Z + 4, 'dark_oak_planks').fill(DX, y - 1, Z + 1, DX + 1, y - 1, Z + 2, 'birch_planks')
    for x in (DX - 1, DX + 2):
        k.fill(x, y, Z + 4, x, y, Z + 5, 'dark_oak_fence')
        for z in (Z + 4, Z + 9, Z + 13):
            k.fill(x, 1, z, x, y - 1 - max(0, z - Z - 4), z, BEAM)
        k.line((x, 2, Z + 4), (x, y - 6, Z + 9), 'stripped_dark_oak_wood[axis=z]')
        for z in (Z + 5, Z + 13):
            for a in range(-1, 2):
                for b in range(3):
                    k.set(x + (1 if x > DX else -1), b, z + a, 'black_concrete' if (a, b) != (0, 1) else RED)
    k.note(DX + 3, 1, Z + 18, 'Boarding Card', 'Flight 1. To anywhere.\nSeats: six.\nLuggage: one pencil each.', 'IN CASE OF RAIN\n\nGet out. It is paper.', facing='south')
    k.note(21, deck(21), Z - 1, 'Flight Log', 'We flew for two seconds. Everybody agreed that they were the best two seconds we had had here.',
           'It is fifty metres long and it went eleven. Most of it never left.\n\nWe are counting it.', facing='east')

    # what threw it: two pencils and a rubber band
    for s in (-1, 1):
        pencil(k, (46, 0, Z + s * 13), (44, 15, Z + s * 15), 1.3, cone=4)
    for i in range(200):
        t = i / 199 * 2 - 1
        y = max(1, 13 * abs(t) ** 1.6 - 2.5 * (1 - t * t))
        k.soft(45 + 3.4 * (1 - t * t), y, Z + t * 13.6, 'red_wool')
    for z in range(8, 56):
        if k.empty(45, 1, z):
            k.set(45, 0, z, RED if z % 4 else 'white_concrete')
    # And how far that was, on the ground.
    for i in range(12):
        k.fill(45 + i, 0, Z + 14, 45 + i, 0, Z + 15, INK if i % 2 else 'white_concrete')
    written(k, '11', 58, 0, Z + 12, RED)

    # under the other wing: the place where it was folded and the six beds
    for i in range(6):
        k.bed(10 + i * 2, 1, 17, 'north', ('white', 'light_gray', 'red', 'white', 'light_gray', 'white')[i])
    k.table(12, 1, 22, 6, 2, 'birch').bench(12, 1, 21, 'south', 5, 'dark_oak_stairs').set(17, 2, 23, 'candle[candles=3,lit=true]').set(12, 2, 22, 'white_carpet').set(14, 2, 23, 'smooth_quartz_slab[type=bottom]')
    k.stove(24, 1, 20, 'south', 3).set(25, 1, 20, 'barrel[facing=up]').set(25, 2, 20, 'flower_pot').set(26, 1, 20, 'cauldron')
    k.crates(27, 1, 23, 5, ('barrel[facing=up]', 'white_concrete', 'barrel[facing=south]', 'birch_planks'), 2)
    k.note(20, 1, 24, 'Trials', 'Plane 1: one metre.\nPlane 2: four metres.\nPlane 3: came back.', 'Plane 3 came back with writing on it. It said NO REPLY NEEDED.\n\nWe had not asked anything yet.', facing='south')
    for x, z in ((12, 24), (20, 18), (30, 24)):
        y = next(q for q in range(3, 34) if not k.empty(x, q, z))
        k.set(x, y, z, SHEET).set(x, y - 1, z, 'iron_chain[axis=y]').set(x, y - 2, z, 'lantern[hanging=true]')
    # How it is done, for whoever comes next.
    for n, x0 in enumerate((22, 34, 46)):
        for i in range(10):
            for j in range(10):
                x, z = x0 + i, 1 + j
                if n == 0:
                    line = i in (0, 9) or j in (0, 9)
                    fold = i == 5
                elif n == 1:
                    line = j == 9 or i in (0, 9) and j > 4 or abs(i - 4.5) == j + 0.5 and j < 5
                    fold = i == 5 or j == 5
                else:
                    line = j == 9 and 1 <= i <= 8 or abs(abs(i - 4.5) - (j + 1) * 0.42) < 0.5
                    fold = i in (4, 5) and j > 2
                if line or fold and j % 3:
                    k.set(x, 0, z, INK if line else LEAD)
                elif 0 < j < 9:
                    k.set(x, 0, z, SHEET)
        written(k, str(n + 1), x0 + 4, 0, 12, RED)
    for x, y, z, way in ((38, 1, 20, 'east'), (33, 1, 47, 'south'), (62, 1, 45, 'north'), (28, 1, 55, 'east'), (6, 1, 56, 'west')):
        dart(k, x, y, z, way, 4 + (x + z) % 2, RED if x == 62 else INK)
    # A wind sock. There has never been any wind.
    k.fill(61, 1, 53, 61, 13, 53, 'dark_oak_fence').set(61, 0, 53, 'polished_blackstone')
    for i in range(9):
        r = 1.6 - i * 0.12
        for a in range(-2, 3):
            for b in range(-2, 3):
                if math.hypot(a, b) <= r:
                    k.set(60 - i * 0.35 + 1.4, 12 - i, 53 + a, RED if (i // 2) % 2 == 0 else 'white_concrete') if b == 0 else k.set(61 + b, 12 - i, 53 + a, RED if (i // 2) % 2 == 0 else 'white_concrete')
    k.fill(61, 3, 53, 61, 13, 53, 'dark_oak_fence').set(61, 13, 53, 'iron_block')

    # Trees, as far as anybody got with them.
    scribble(k, 8, 9, 7, 5, INK, 5, 3, 1)
    scribble(k, 6, 7, 46, 4, INK, 8, 3, 1)
    scribble(k, 32, 7, 58, 4, INK, 11, 3, 1)

    def yard(x, z):
        d = min(math.hypot((x - 26) / 27, (z - Z) / 27), math.hypot((x - 48) / 20, (z - 28) / 25), math.hypot((x - 40) / 24, (z - 8) / 10), math.hypot(x - 61, z - 52) / 7, math.hypot(x - 7, z - 46) / 8,
                math.hypot(x - 9, z - 8) / 9)
        return d + 0.08 * math.sin(x * 0.6 + 1) * math.cos(z * 0.45)
    k.ground(LAID, yard, 4)
    finish(k)


def draw(c):
    sketch_house(c)
    reading_room(c)
    pencil_tower(c)
    drafting_table(c)
    waste_basket(c)
    paper_plane(c)
