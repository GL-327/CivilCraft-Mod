"""The places of Nursery (D1), a playroom seen from the height of a toy. After dark a hand puts away whatever is left out, so every place here is something with a lid, a roof or a
belly. copy_074.py calls draw(c).

Painted wood does the work: red mangrove, teal warped, yellow bamboo, pink cherry and white pale oak. Letters and toys have the loud colours and the ground is coloured in by hand,
outside the lines."""

import math

from craft import BACK, DIRS
from places_forms import festoon, pixels, plush
from places_sculpt import RIGHT, TAU, Potter, capsule, cells, finish, hung, lamps, lerp, melt, oval, pipe, smooth, under_spiral

RED = {'mangrove_planks': 8, 'stripped_mangrove_wood[axis=y]': 1}
WHITE = {'pale_oak_planks': 8, 'stripped_pale_oak_wood[axis=y]': 1}
TEAL = {'warped_planks': 8, 'stripped_warped_hyphae[axis=y]': 1}
GOLD = {'bamboo_planks': 8, 'stripped_bamboo_block[axis=y]': 1}
PINK = {'cherry_planks': 8, 'stripped_cherry_wood[axis=y]': 1}
BEECH = {'birch_planks': 8, 'stripped_birch_wood[axis=y]': 1}
BOARD = {'cc:floorboard': 3, 'oak_planks': 1}
PLUSH = {'white_wool': 7, 'light_gray_wool': 1}
BRASS = 'waxed_copper_block'
LAMP = 'lantern[hanging=true]'
LOUD = ('red_concrete', 'yellow_concrete', 'blue_concrete', 'lime_concrete', 'orange_concrete')


def scribble(k, reach, edge=9, y=0):
    """The ground coloured in by hand: slanting strokes of green that end where the hand was lifted, so the rim is a comb and never a line."""
    sx, _, sz = k.size
    for x in range(sx):
        for z in range(sz):
            f = reach(x, z)
            if f > 1.25 or not k.empty(x, y, z):
                continue
            s = x * 0.7 + z * 0.7 + 1.6 * math.sin(x * 0.11 - z * 0.13)
            n = math.floor(s)
            stop = 1 - (0.5 + 0.5 * math.sin(n * 12.9898 + 4.1)) * edge / min(sx, sz) * 2
            if f <= stop and not (f > 0.8 and n % 6 == 5):
                k.set(x, y, z, ('green_wool', 'green_wool', 'cc:crayon_turf', 'cc:crayon_turf', 'lime_wool', 'cc:crayon_turf')[n % 6])
    return k


def beads(k, x, y, z, r, colours, cap='white_concrete'):
    """A ball in six segments with a cap, the kind that is always under something."""
    for i in range(math.floor(-r), math.ceil(r) + 1):
        for j in range(math.floor(-r), math.ceil(r) + 1):
            for m in range(math.floor(-r), math.ceil(r) + 1):
                if i * i + j * j + m * m <= r * r + 0.4:
                    seg = int((math.atan2(m, i) + math.pi) / TAU * 6) % 6
                    k.set(x + i, y + j, z + m, cap if abs(j) > r * 0.8 else colours[seg % len(colours)])
    return k


def glyph(k, x, y, z, way, sign, ink, scale=1):
    """One letter on a face that looks way. x, z is its middle and y its foot."""
    dx, dz = DIRS[RIGHT[BACK[way]]]
    for u, v in pixels(sign)[0]:
        for i in range(scale):
            for j in range(scale):
                q = (u - 1) * scale + i - (scale - 1) // 2
                k.set(x + dx * q, y + (4 - v) * scale + j, z + dz * q, ink)
    return k


def cube(k, x, y, z, s, colour, sign=None, ways=('south',), wood=BEECH, ink=None):
    """An alphabet block: wood at the edges, paint in the fields and a letter on the faces somebody can see."""
    for i in range(s):
        for j in range(s):
            for m in range(s):
                rim = sum(v in (0, s - 1) for v in (i, j, m))
                if rim:
                    k.set(x + i, y + j, z + m, wood if rim >= 2 else colour)
                else:
                    k.set(x + i, y + j, z + m, colour)
    if sign:
        h, f = s // 2, (s - 5) // 2
        for way in ways:
            dx, dz = DIRS[way]
            glyph(k, x + h + dx * (h if dx < 0 else s - 1 - h), y + f, z + h + dz * (h if dz < 0 else s - 1 - h), way, sign, ink or 'white_concrete')
    return k


def tin_man(k, x, y, z, way, coat='red_concrete', base=True):
    """A tin soldier fourteen high on his green foot. x, z is his middle and way where he looks."""
    fx, fz = DIRS[way]
    rx, rz = DIRS[RIGHT[way]]

    def put(a, j, b, block):
        """a to his right, j up, b ahead."""
        k.set(x + rx * a + fx * b, y + j, z + rz * a + fz * b, block)
    if base:
        for a in range(-2, 3):
            for b in range(-1, 2):
                put(a, 0, b, 'green_concrete')
    for a in (-1, 1):
        for j in range(1, 6):
            put(a, j, 0, 'black_concrete' if j < 3 else 'blue_concrete')
    put(0, 5, 0, 'blue_concrete')
    for a in range(-1, 2):
        for j in range(6, 10):
            put(a, j, 0, coat)
            put(a, j, -1, coat if j > 6 else 'black_concrete')
        put(a, 6, 0, 'black_concrete')
    put(0, 6, 0, BRASS)
    for i in range(4):                                      # the white straps cross on his chest
        put(-1 + round(i * 0.67), 9 - i, 0, 'white_concrete')
        put(1 - round(i * 0.67), 9 - i, 0, 'white_concrete')
    for a in (-2, 2):
        put(a, 9, 0, BRASS)
        for j in range(5, 9):
            put(a, j, 0, coat if j > 5 else 'white_terracotta')
    for a in range(-1, 2):
        for b in range(-1, 1):
            put(a, 10, b, 'white_terracotta')
            put(a, 11, b, 'white_terracotta')
            for j in (12, 13, 14):
                put(a, j, b, 'black_concrete')
    put(0, 10, 0, 'red_terracotta')
    for a in (-1, 1):
        put(a, 11, 0, 'black_concrete')
    put(0, 13, 0, BRASS)
    put(0, 15, 0, coat)
    # His gun, which is a stick with paint on it.
    for j in range(4, 15):
        put(3, j, 0, 'spruce_fence' if j > 9 else 'stripped_spruce_wood[axis=y]')
    return k


# 1. The Toy Box

def toy_box(c):
    """A chest of toys with its lid held open by a pencil. The way in is the letter O."""
    k = Potter(c.build('nursery_toy_box', (68, 56, 60), 'whatever is in the box is already put away, so the hand never looks in it. The camp moved in under the toys. A pencil holds the lid and nobody touches the pencil. '
                       'The way in is through the O'), grain=(2.8, 2.2))
    X0, X1, Z0, Z1, H = 12, 53, 14, 39, 20
    CX = (X0 + X1) / 2

    # the chest: red frame, white boards, a band of stars
    k.fill(X0, 0, Z0, X1, 0, Z1, RED)
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            deep = min(x - X0, X1 - x, z - Z0, Z1 - z)
            if deep > 1:
                k.set(x, 1, z, BOARD)
                continue
            for y in range(1, H + 1):
                k.set(x, y, z, WHITE)
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            deep = min(x - X0 + 1, X1 + 1 - x, z - Z0 + 1, Z1 + 1 - z)
            corner = min(x - X0 + 1, X1 + 1 - x) < 4 and min(z - Z0 + 1, Z1 + 1 - z) < 4
            if deep == 0:
                for y in range(0, H + 1):
                    if y < 3 or y > H - 2 or corner:
                        k.set(x, y, z, RED)
            if corner and deep < 2:
                for y in (2, H - 1):
                    k.set(x, y, z, BRASS)
            if deep < 3:
                k.set(x, H + 1, z, RED if deep else 'mangrove_slab[type=bottom]')
    for i, x in enumerate(range(X0 + 6, X1 - 3, 5)):        # stars round the top
        for z, dz in ((Z1, 1), (Z0, -1)):
            k.set(x, H - 3, z, 'yellow_concrete').set(x - 1, H - 3, z, 'yellow_terracotta').set(x + 1, H - 3, z, 'yellow_terracotta').set(x, H - 2, z, 'yellow_terracotta').set(x, H - 4, z, 'yellow_terracotta')
    # Painted diamonds stand out from the plain sides, and a train somebody added below them.
    def lozenge(at, y, wide, high, inside):
        for a in range(-wide, wide + 1):
            for b in range(-high, high + 1):
                d = abs(a) / (wide + 0.01) + abs(b) / (high + 0.01)
                if d <= 1:
                    k.set(*at(a, y + b), 'yellow_concrete' if d > 0.72 else inside if d > 0.3 else 'white_concrete' if d > 0.14 else 'yellow_concrete')
    for z0, colour in ((20, 'red_concrete'), (26, 'blue_concrete'), (32, 'lime_concrete')):
        for x in (X0 - 1, X1 + 1):
            lozenge(lambda a, b, x=x, z0=z0: (x, b, z0 + a), 10, 2, 5, colour)
    for x0, colour in zip(range(X0 + 6, X1 - 3, 6), LOUD + LOUD[1:3]):
        lozenge(lambda a, b, x0=x0: (x0 + a, b, Z0 - 1), 10, 2, 5, colour)
    for s, x in ((-1, X0 - 2), (1, X1 + 2)):                # rope handles
        for i in range(13):
            t = i / 12
            k.ball(x + s * 0.4, 15 - 4.6 * math.sin(t * math.pi), 20 + t * 13, 0.8, {'stripped_birch_wood[axis=z]': 2, 'white_terracotta': 1})
        for z in (20, 33):
            k.fill(x, 14, z, x, 16, z, BRASS)

    # the letters. The O came off one nail and hangs low enough to walk through
    for sign, x, y, colour in (('T', X0 + 6, 4, 'red_concrete'), ('O', X0 + 15, 0, 'blue_concrete'), ('Y', X0 + 25, 5, 'yellow_concrete'), ('S', X0 + 34, 4, 'lime_concrete')):
        for u in range(-1, 8):
            for v in range(-1, 12):
                if (u, v) in ((-1, -1), (7, -1), (-1, 11), (7, 11)):
                    continue
                k.set(x + u - 1, y + v, Z1 + 1, 'white_concrete') if y + v > 0 or sign != 'O' else None
        if sign == 'O':
            continue
        for u, v in pixels(sign)[0]:
            for i in range(2):
                for j in range(2):
                    k.set(x + u * 2 + i, y + (4 - v) * 2 + j, Z1 + 1, colour).set(x + u * 2 + i, y + (4 - v) * 2 + j, Z1 + 2, colour)
    ox = X0 + 18                                            # the middle of the O, three wide
    for x in range(ox - 5, ox + 6):
        for y in range(0, 13):
            f = (abs(x - ox) / 4.6) ** 2.6 + (abs(y - 5.5) / 6.2) ** 2.6
            if f <= 1:
                k.set(x, y, Z1 + 1, 'blue_concrete').set(x, y, Z1 + 2, 'blue_concrete')
    k.air(ox - 1, 2, Z1 - 1, ox + 1, 8, Z1 + 2).fill(ox - 1, 1, Z1 - 1, ox + 1, 1, Z1, RED)
    k.fill(ox - 1, 1, Z1 + 3, ox + 1, 1, Z1 + 3, 'blue_concrete_stairs[facing=north]').fill(ox - 1, 1, Z1 - 2, ox + 1, 1, Z1 - 2, BOARD)

    # the lid, a barrel top with gold hoops
    A = math.radians(40)
    CA, SA = math.cos(A), math.sin(A)
    for x in range(X0 - 2, X1 + 3):
        for y in range(H + 1, 56):
            for z in range(Z0 - 8, Z1 + 3):
                dy, dz = y - H - 1.6, z - Z0
                u, v = dz * CA + dy * SA, -dz * SA + dy * CA
                if not -0.6 <= u <= 28.6 or v < -0.4:
                    continue
                top = 1.6 + 6.2 * math.sqrt(max(0.0, 1 - ((u - 14) / 14.8) ** 2))
                if v > top:
                    continue
                side = x in (X0 - 2, X0 - 1, X1 + 1, X1 + 2)
                hoop = (x - X0 + 2) % 15 < 2 or side
                if v > top - 1.7 or side and x in (X0 - 1, X1 + 1) or (u < 0.8 or u > 27.4) and v < top:
                    k.set(x, y, z, BRASS if hoop and v > top - 1.7 and u > 27 else GOLD if hoop else RED)
    # What is stuck inside the lid: a sky, with a moon somebody drew on.
    for x in range(X0, X1 + 1):
        for i in range(120):
            u = 1 + i * 0.22
            top = 1.6 + 6.2 * math.sqrt(max(0.0, 1 - ((u - 14) / 14.8) ** 2)) - 1.45
            z, y = Z0 + u * CA - top * SA, H + 1.6 + u * SA + top * CA
            if k.get(round(x), round(y), round(z)) and u < 27:
                moon = math.hypot(x - 40, (u - 17) * 1.0) < 3.6 and math.hypot(x - 41.6, u - 18) > 3
                star = (x * 7 + int(u) * 13) % 41 == 0
                k.set(x, y, z, 'yellow_concrete' if moon else 'white_concrete' if star else {'light_blue_wool': 3, 'light_blue_concrete': 2})
    for x in (X0, X1):                                      # brass stays that gave up
        k.line((x, H + 1, Z0 + 12), (x, H + 13, Z0 + 14), 'iron_chain[axis=y]')
    # The pencil.
    px, pz = X1 - 3, Z1 - 2
    for y in range(H + 1, 49):
        r = 1.5 if y < 42 else 1.5 - (y - 42) * 0.24
        k.disc(px, y, pz, max(0.0, r), 'pink_concrete' if y < H + 4 else BRASS if y < H + 6 else 'gray_concrete' if y > 46 else BEECH if y > 42 else {'yellow_concrete': 5, 'yellow_terracotta': 1})

    # a rabbit against the back wall. It was here before the camp and it takes up a third of the box
    def egg(x, y, z, c, r):
        return (math.sqrt(sum(((v - m) / q) ** 2 for v, m, q in zip((x, y, z), c, r))) - 1) * min(r)

    def rabbit(x, y, z):
        d = melt(egg(x, y, z, (21, 7.5, 21.5), (6.4, 7.4, 5.6)), egg(x, y, z, (21.4, 18.6, 22.4), (4.9, 4.7, 4.5)), 1.6)
        for s in (-1, 1):
            d = min(d, egg(x, y, z, (21 + s * 4.6, 3, 27.5), (2.5, 2.3, 4.6)), egg(x, y, z, (21 + s * 6.4, 9.6, 25), (1.9, 4.2, 2.2)))
        return d
    for x in range(X0 + 2, 32):
        for y in range(1, 26):
            for z in range(Z0 + 2, 35):
                if rabbit(x, y, z) <= 0:
                    belly = math.hypot((x - 21) / 3.9, (y - 7) / 4.8) < 1 and z > 24
                    patch = 23 <= x <= 25 and 9 <= y <= 11 and z > 22
                    k.set(x, y, z, 'light_blue_wool' if patch else 'pink_wool' if belly else PLUSH)
    for pts in (((18.6, 22, 21), (16.8, 28, 22), (15.4, 31.5, 26), (14.4, 30, 32), (14, 25, 39), (14, 20.5, 42.5)), ((24, 22, 21), (25.5, 28, 21), (26.4, 32.4, 20.4), (27, 35, 22.4))):
        line = smooth(pts, 8)
        for i, (x, y, z) in enumerate(line):
            t = i / len(line)
            k.ball(x, y, z, 0.9 + 1.25 * math.sin(math.pi * min(1, t * 0.9 + 0.08)), PLUSH)
            if t > 0.15:
                k.set(x, y + 0.2, z + 1.5, 'pink_wool') if k.get(x, y + 0.2, z + 1.5) else None
    for dx in (-2, 2):                                      # eyes that do not match
        k.set(21 + dx, 19, 26, 'black_concrete').set(21 + dx, 20, 26, 'black_concrete')
        k.set(21 + dx + (1 if dx > 0 else -1), 19, 26, 'black_concrete' if dx < 0 else 'blue_concrete')
    k.set(21, 17, 27, 'pink_concrete').set(22, 17, 27, 'pink_concrete').set(21, 16, 26, 'black_wool').set(20, 15, 26, 'black_wool').set(22, 15, 26, 'black_wool')

    # the box in the box. He is up
    JX, JZ = 34, 20
    cube(k, JX - 4, 1, JZ - 3, 9, 'blue_concrete', wood=GOLD)
    k.air(JX - 3, 2, JZ - 2, JX + 3, 8, JZ + 4).fill(JX - 3, 1, JZ - 2, JX + 3, 1, JZ + 4, BOARD)
    for x in range(JX - 4, JX + 5):
        for y in range(2, 9):
            if (x + y) % 4 == 0 and k.get(x, y, JZ + 5) and x not in (JX - 4, JX + 4):
                k.set(x, y, JZ + 5, 'yellow_concrete')
    k.air(JX - 1, 2, JZ + 5, JX, 4, JZ + 5).set(JX - 1, 5, JZ + 5, 'air').set(JX, 5, JZ + 5, 'air')
    for x in range(JX - 4, JX + 5):                         # his lid, thrown back
        for i in range(9):
            k.set(x, 10 + i * 0.94, JZ - 4 - i * 0.2, GOLD if x in (JX - 4, JX + 4) or i in (0, 8) else 'blue_concrete')
    for i in range(150):                                    # the spring
        t = i / 149
        a = t * TAU * 4.5
        k.ball(JX + 2.4 * math.cos(a) + t * 1.5, 10 + t * 10, JZ + 1 + 2.4 * math.sin(a) + t * 3, 0.6, 'light_gray_concrete')
    hx, hy, hz = JX + 1.5, 23.6, JZ + 4.6
    k.ball(hx, hy - 4, hz - 0.4, 3.4, {'yellow_concrete': 3, 'red_concrete': 3}, squash=0.5)      # a ruff
    k.ball(hx, hy, hz, 4.0, {'white_concrete': 8, 'white_terracotta': 1})
    for s in (-1, 1):
        k.ball(hx + s * 4, hy + 0.6, hz - 0.8, 1.7, {'orange_wool': 3, 'orange_concrete': 1})
        k.fill(hx + s * 2, hy + 1, hz + 3.6, hx + s * 2, hy + 2, hz + 3.6, 'blue_concrete').set(hx + s * 2, hy + 1, hz + 4, 'black_concrete')
        k.set(hx + s * 3, hy - 1, hz + 3, 'pink_concrete')
    k.ball(hx, hy + 0.2, hz + 4, 1.1, 'red_concrete')
    for a in range(-2, 3):
        k.set(hx + a, hy - 2 - (abs(a) < 2), hz + 3.3 - (abs(a) < 2) * 0.4, 'red_concrete')
    for j in range(8):                                      # a paper hat
        k.disc(hx + j * 0.25, hy + 3.4 + j, hz - j * 0.2, max(0, 2.9 - j * 0.4), ('red_concrete', 'yellow_concrete')[j // 2 % 2])
    k.ball(hx + 2.1, hy + 11.4, hz - 1.6, 1.0, 'white_wool')
    k.fill(JX + 5, 5, JZ + 1, JX + 6, 5, JZ + 1, BRASS).fill(JX + 6, 5, JZ + 1, JX + 6, 5, JZ + 4, BRASS).set(JX + 7, 5, JZ + 4, 'red_concrete').set(JX + 8, 5, JZ + 4, 'red_concrete')      # the handle
    k.loot(JX + 2, 2, JZ - 2, 'south')
    k.set(JX - 3, 2, JZ - 2, 'barrel[facing=up]').set(JX - 3, 3, JZ - 2, 'lantern').set(JX - 3, 2, JZ - 1, 'spruce_stairs[facing=west]')
    k.note(JX + 3, 2, JZ + 2, 'Jack', 'He comes up when you turn the handle. We all know he will. Marta still drops her cup.', facing='west')

    # the drum, the dominoes up to it and the rainbow from there to the rim
    DX, DZ = 46, 22
    for y in range(1, 9):
        for x in range(DX - 6, DX + 7):
            for z in range(DZ - 6, DZ + 7):
                r = math.hypot(x - DX, z - DZ)
                if r > 5.7:
                    continue
                a = math.degrees(math.atan2(z - DZ, x - DX)) % 45
                cord = abs((a / 45) - (abs(((y - 1) / 7) - 0.5) * 2) * 0.5 - 0.25) < 0.1
                k.set(x, y, z, WHITE if y == 8 and r < 4.8 else GOLD if y in (1, 8) else 'white_concrete' if r > 4.7 and cord else 'red_concrete' if r > 4.7 else 'air')
    k.air(DX - 6, 2, DZ, DX - 4, 4, DZ + 1).fill(DX - 6, 1, DZ, DX - 4, 1, DZ + 1, BOARD).fill(DX - 4, 1, DZ - 3, DX + 3, 1, DZ + 3, BOARD)
    k.bed(DX + 2, 2, DZ - 2, 'east', 'blue').bed(DX + 2, 2, DZ, 'east', 'red').bed(DX + 2, 2, DZ + 2, 'east', 'white').set(DX + 1, 2, DZ - 3, 'barrel[facing=up]').set(DX - 1, 2, DZ + 3, 'crafting_table')
    hung(k, DX - 1, 5, DZ, LAMP)
    k.flight(37, 1, DZ + 7, 'east', 8, 3, 'polished_blackstone_stairs', under='black_concrete')
    for i in range(1, 8):                                   # pips
        if i % 2:
            k.set(37 + i, max(1, i - 1), DZ + 7, 'white_concrete').set(37 + i, max(1, i - 1), DZ + 9, 'white_concrete')
    k.fill(45, 8, DZ + 4, 47, 8, DZ + 9, WHITE)
    bars = ('red', 'orange', 'yellow', 'lime', 'light_blue', 'blue', 'purple', 'magenta', 'pink', 'red', 'orange', 'yellow')
    for i in range(12):
        z, y = DZ + 5 + i, 9 + i
        if z > Z1 - 2:
            break
        half = 5 - i // 3
        for x in range(DX - half, DX + half + 1):
            if X0 + 2 <= x <= X1 - 2:
                k.set(x, y, z, '%s_concrete_stairs[facing=south]' % bars[i]).air(x, y + 1, z, x, y + 4, z)
        for x in (DX - half + 1, DX + half - 1):
            k.set(x, y - 1, z, 'stripped_spruce_wood[axis=z]')
    k.fill(DX - 4, H, Z1 - 3, DX + 4, H, Z1 - 1, WHITE).fill(DX - 4, H + 1, Z1 - 3, DX + 1, H + 4, Z1 - 2, 'air')
    k.stand(DX, 9, DZ - 2, 180, 'windup_guard')

    # blocks on the other side, to climb and to sit on
    cube(k, 14, 2, 32, 5, 'yellow_concrete', 'B', ('east',), ink='blue_concrete')
    cube(k, 14, 7, 33, 5, 'red_concrete', 'A', ('east',))
    cube(k, 24, 2, 17, 4, 'lime_concrete')
    beads(k, 41, 4, 34, 2.6, ('red_concrete', 'white_concrete'), 'blue_concrete')
    cube(k, 15, 12, 34, 4, 'blue_concrete')
    # The table in the middle is a cotton reel, and the seats are buttons on corks.
    TX, TZ = 31, 31
    k.disc(TX, 2, TZ, 1.4, 'light_blue_wool').disc(TX, 3, TZ, 2.3, 'birch_slab[type=bottom]')
    k.set(TX, 3, TZ, BEECH).set(TX, 4, TZ, 'candle[candles=4,lit=true]')
    for dx, dz, colour in ((-4, 0, 'red'), (4, 1, 'yellow'), (0, 4, 'blue'), (-1, -4, 'lime')):
        k.set(TX + dx, 2, TZ + dz, 'stripped_oak_wood[axis=y]').set(TX + dx, 3, TZ + dz, colour + '_carpet')
    k.bed(26, 2, 36, 'east', 'white')
    k.set(25, 2, 36, 'barrel[facing=up]').set(25, 3, 36, 'candle[candles=1,lit=true]')      # Garrick's
    k.loot(20, 2, 36, 'north', kind='barrel')
    k.note(28, 2, 33, 'Night Orders', 'Rule one. Be in the box when the lamp goes out. Rule two. Do not sit near the edge. Things near the edge get tidied.',
           'Garrick sat near the edge on Tuesday. We kept his bed made. It is the one thing in here the hand has not touched. We have started to take that personally.', facing='south')
    k.note(DX - 2, H + 1, Z1 - 3, 'The Pencil', 'The pencil holds the lid. Nobody touches the pencil.', 'There was a longer note about the pencil. Somebody needed something to write it with.', facing='north')
    glow = ('ochre_froglight[axis=y]', 'pearlescent_froglight[axis=y]', 'verdant_froglight[axis=y]')
    for i, (a, b) in enumerate((((14, 20, 35), (50, 20, 33)), ((14, 22, 28), (51, 22, 25)), ((26, 13, 32), (51, 17, 31)), ((14, 13, 36), (36, 14, 37)), ((38, 14, 17), (51, 18, 17)))):
        festoon(k, a, b, 3, glow[i % 3], 5)
    for x, y, z in ((14, 2, 29), (15, 2, 29), (14, 2, 30), (14, 2, 31), (14, 3, 30)) + tuple((14, y, z) for y in range(12, 17) for z in (35, 36, 37)):
        k.soft(x, y, z, 'orange_wool')

    # what hangs over the edge and what fell out
    for i, (x, y, z) in enumerate(smooth([(25, 14, 35), (25.5, 24, 36.5), (26, 33, 40), (26, 39, 43)], 10)):      # a giraffe having a look
        k.ball(x, y, z, 1.75 - i * 0.012, 'brown_terracotta' if (i * 3) % 7 < 2 else {'yellow_terracotta': 4, 'yellow_concrete': 3})
    k.ball(26, 40.4, 45, 2.0, 'yellow_terracotta')
    for i in range(4):
        k.ball(26, 40 - i * 0.35, 46.4 + i, 1.45, {'yellow_terracotta': 4, 'white_terracotta': 1} if i < 2 else 'white_terracotta')
    for s in (-1, 1):
        k.set(26 + s * 2, 41, 46, 'black_concrete').set(26 + s, 43, 44, 'yellow_terracotta').set(26 + s, 44, 44, 'brown_concrete').ball(26 + s * 2.6, 41, 43.6, 0.8, 'yellow_terracotta')
    # The ruler.
    RX = 46
    for i in range(20):
        z, y = Z1 + 20 - i, 1 + i
        for w in range(4):
            k.set(RX + w, y, z, 'birch_stairs[facing=north]').set(RX + w, y - 1, z, BEECH) if y > 1 else k.set(RX + w, y, z, 'birch_stairs[facing=north]')
            k.air(RX + w, y + 1, z, RX + w, y + 4, z)
        k.set(RX + 4, y, z, 'black_concrete' if i % 5 == 0 else 'birch_slab[type=bottom]' if i % 2 else BEECH)
        k.set(RX + 4, y - 1, z, BEECH) if y > 1 else None
    k.fill(RX, H, Z1 + 1, RX + 4, H, Z1 + 1, BEECH).fill(RX, H + 1, Z1 - 1, RX + 3, H + 4, Z1 + 2, 'air').fill(RX, H, Z1 - 1, RX + 3, H, Z1, RED)
    cube(k, 5, 1, 45, 6, 'orange_concrete', 'C', ('south', 'east'))
    beads(k, 60, 4, 34, 3.7, ('red_concrete', 'white_concrete', 'blue_concrete', 'white_concrete', 'yellow_concrete', 'white_concrete'))
    tin_man(k, 24, 1, 50, 'south')
    k.path([(ox, 59), (ox + 0.6, 50), (ox, 43)], 3, 'cc:rug_weave', 0)
    scribble(k, oval(32, 29, 33, 30, 2.6), 12)
    finish(k)


# 2. The Low Shelf

COVERS = ('red_wool', 'blue_wool', 'green_wool', 'yellow_wool', 'purple_wool', 'light_blue_wool', 'orange_wool', 'brown_wool')
GLOW = ('ochre_froglight[axis=y]', 'pearlescent_froglight[axis=y]', 'verdant_froglight[axis=y]')


def lights(k, x0, x1, y, z, sag=2, spans=3):
    """A string of coloured bulbs along the lip of a board, nailed up where nobody dusts."""
    step = (x1 - x0) / spans
    for i in range(spans):
        festoon(k, (round(x0 + i * step), y, z), (round(x0 + (i + 1) * step), y, z), sag, GLOW[i % 3], 5)
    return k


def crayon(k, at, points, colour, thick=0.5):
    """A line somebody pressed hard on. at(u, v) gives the place on the wall."""
    for a, b in zip(points, points[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 2) + 1
        for i in range(n + 1):
            u, v = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            for du in ((0,) if thick < 1 else (0, 1)):
                for dv in ((0,) if thick < 1 else (0, 1)):
                    k.set(*at(u + du, v + dv), colour)
    return k


def family_picture(k, at):
    """A house, three people and a bear, by somebody who had a wall to themselves. fifty four wide and forty high."""
    def ring(u, v, a, b, colour, thick=0.5, full=False):
        crayon(k, at, [(u + a * math.cos(q * TAU / 28), v + b * math.sin(q * TAU / 28)) for q in range(29)], colour, thick)
        if full:
            for i in range(math.floor(-a), math.ceil(a) + 1):
                for j in range(math.floor(-b), math.ceil(b) + 1):
                    if (i / a) ** 2 + (j / b) ** 2 < 1 and (i + j) % 4 != 3:
                        k.set(*at(u + i, v + j), colour)
    for i in range(27):                                     # grass, in one go
        crayon(k, at, [(i * 2, 0), (i * 2 + 1, 2 + (i * 7) % 3), (i * 2 + 2, 0)], 'green_wool' if i % 5 else 'lime_wool')
    ring(5, 36, 4.5, 4.5, 'yellow_wool', full=True)         # the sun is always in the corner
    for q in range(7):
        a = math.radians(-100 + q * 24)
        crayon(k, at, [(5 + 6 * math.cos(a), 36 + 6 * math.sin(a)), (5 + 10 * math.cos(a), 36 + 10 * math.sin(a))], 'orange_wool')
    crayon(k, at, [(17 + i * 3, 40 if i % 2 else 36.5 + (i % 3)) for i in range(13)], 'light_blue_wool')
    crayon(k, at, [(6, 2), (6, 14), (18, 14), (18, 2)], 'red_wool')
    crayon(k, at, [(4, 14), (12, 23), (20, 14), (4, 14)], 'brown_wool')
    crayon(k, at, [(15, 19), (15, 24), (17, 24), (17, 17)], 'red_wool')
    crayon(k, at, [(16, 26), (18, 27), (17, 29), (15, 28), (16, 31), (19, 31), (20, 33)], 'gray_wool')
    crayon(k, at, [(8, 2), (8, 7), (11, 7), (11, 2)], 'blue_wool')
    crayon(k, at, [(13, 7), (13, 11), (17, 11), (17, 7), (13, 7)], 'blue_wool')
    crayon(k, at, [(15, 7), (15, 11)], 'blue_wool')
    # Two tall ones, a small one and the bear. The hands all reach.
    def person(u, high, colour, hair, skirt):
        head = high * 0.17
        ring(u, high - head, head, head, 'pink_wool')
        crayon(k, at, [(u - head, high), (u + head, high)], hair, 1)
        if high > 14:
            k.set(*at(u - 1, high - head + 0.4), 'black_wool').set(*at(u + 1, high - head + 0.4), 'black_wool')
        crayon(k, at, [(u, high - head * 2), (u, high * 0.36)], colour, 1)
        if skirt:
            for q in range(4):
                crayon(k, at, [(u - q, high * 0.44 - q), (u + q + 1, high * 0.44 - q)], colour)
        crayon(k, at, [(u, high * 0.38), (u - 2, 1.4)], colour)
        crayon(k, at, [(u + 1, high * 0.38), (u + 3, 1.4)], colour)
    person(24, 19, 'blue_wool', 'brown_wool', False)
    person(31, 17, 'purple_wool', 'orange_wool', True)
    person(37, 11, 'red_wool', 'brown_wool', True)
    crayon(k, at, [(21, 8), (24, 12), (27.5, 8.5), (31, 11.5), (34, 7), (37, 7.5), (41, 9)], 'pink_wool')
    ring(47, 9, 5.4, 7.4, 'yellow_wool', full=True)         # coloured in until the crayon was gone
    ring(47, 20, 4.4, 4.2, 'yellow_wool', full=True)
    for d in (-4, 4):
        ring(47 + d, 24, 1.6, 1.6, 'yellow_wool', full=True)
        ring(47 + d * 0.8, 1.6, 2.4, 1.6, 'orange_wool', full=True)
        k.set(*at(47 + d / 2, 21), 'black_wool')
    crayon(k, at, [(42, 12), (40.6, 9)], 'yellow_wool', 1)
    crayon(k, at, [(52, 13), (54, 17)], 'yellow_wool', 1)
    crayon(k, at, [(45, 18), (46, 17), (48, 17), (49, 18)], 'red_wool')
    k.set(*at(47, 19), 'black_wool')
    crayon(k, at, [(44, 28), (47, 31.5), (50, 28), (47, 31.5), (47, 33.5)], 'red_wool')      # a hat, or a heart
    return k


def matryoshka(k, x, y, z, h, r, shawl, dress, hollow=False):
    """A doll that has had other dolls in it. Her face looks south."""
    line = [(0, 0.74), (0.12, 0.92), (0.3, 1.0), (0.48, 0.92), (0.6, 0.72), (0.66, 0.66), (0.78, 0.74), (0.9, 0.58), (1.0, 0.18)]
    for j in range(h + 1):
        t = j / h
        rr = r * lerp(line, t)
        for i in range(math.floor(-rr), math.ceil(rr) + 1):
            for m in range(math.floor(-rr), math.ceil(rr) + 1):
                d = math.hypot(i, m)
                if d > rr + 0.15:
                    continue
                face = t > 0.62 and m > 0 and math.hypot(i / (rr * 0.72 + 0.01), (t - 0.77) / 0.12) < 1
                apron = t < 0.52 and m > 0 and abs(i) < rr * (0.62 - 0.2 * t)
                waist = 0.55 < t < 0.6
                inside = hollow and d < rr - 1.1 and 0 < j < h * 0.55
                k.set(x + i, y + j, z + m, 'air' if inside else 'white_terracotta' if face else 'yellow_concrete' if waist else 'white_concrete' if apron else shawl if t > 0.5 else dress)
    e = max(1, round(r * 0.3))
    fy = y + round(h * 0.79)
    fz = z + round(r * 0.74)
    for s in (-1, 1):
        k.set(x + s * e, fy, z + r * 0.72, 'black_concrete')
        if r > 3:
            k.set(x + s * (e + 1), fy - 1, z + r * 0.68, 'pink_concrete')
    k.set(x, fy - (2 if r > 3 else 1), z + r * 0.74, 'red_concrete')
    if r > 2.4:                                             # a flower on the apron
        q = round(h * 0.28)
        front = z + r * 0.99
        for dx, dy, c_ in ((0, 0, 'yellow_concrete'), (1, 0, 'red_concrete'), (-1, 0, 'red_concrete'), (0, 1, 'red_concrete'), (0, -1, 'red_concrete'), (0, -2, 'green_concrete')):
            k.set(x + dx, y + q + dy, round(front), c_) if not hollow or q + dy > 4 else None
    return fz


def low_shelf(c):
    """A painted shelf with everything on it that is never picked up, only dusted."""
    k = Potter(c.build('nursery_shelf', (72, 67, 40), 'nothing on a shelf is ever picked up. It is only dusted. The camp filed its records up there behind a row of books and moved in between the ornaments. The dolls are at the bottom, '
                       'the soldiers are in the middle and the paper is on top'), grain=(2.8, 2.2))
    X0, X1, Z0, Z1 = 7, 62, 9, 23
    B1, B2, B3, TOP = 2, 16, 34, 47                         # the top course of each board

    # the case
    k.fill(X0, 0, Z0, X1, TOP, Z0, WHITE).fill(X0 + 2, 0, Z0 - 1, X1 - 2, 1, Z0 - 1, TEAL)
    for x in (X0, X1 - 2):
        k.fill(x, 0, Z0, x + 2, TOP, Z1, TEAL)
    for y in (B2, B3, TOP):
        k.fill(X0, y - 1, Z0, X1, y, Z1, TEAL).fill(X0, y, Z1 + 1, X1, y, Z1 + 1, 'warped_slab[type=bottom]').fill(X0 + 3, y - 1, Z1, X1 - 3, y - 1, Z1, 'stripped_warped_hyphae[axis=x]')
    k.fill(X0, 0, Z0, X1, B1, Z1, TEAL)
    for x in range(X0 - 1, X1 + 2):                         # a scalloped cornice with a heart in it, and a skirt like it
        q = abs(math.sin((x - X0) / (X1 - X0) * math.pi * 8))
        k.set(x, TOP + 1, Z1 + 1, TEAL).set(x, TOP, Z1 + 1, TEAL).set(x, TOP - 1, Z1 + 1, TEAL if q > 0.35 else 'air').set(x, TOP - 2, Z1 + 1, TEAL if q > 0.8 else 'air')
        k.set(x, 2, Z1 + 1, TEAL).set(x, 1, Z1 + 1, TEAL if q > 0.35 else 'air').set(x, 0, Z1 + 1, TEAL if q > 0.8 else 'cc:crayon_turf')
        for z in range(Z0 - 1, Z1 + 1):
            if x in (X0 - 1, X1 + 1):
                k.set(x, TOP + 1, z, TEAL).set(x, TOP, z, TEAL).set(x, 2, z, TEAL)
        up = 5.5 * math.cos(min(1.0, abs(x - (X0 + X1) / 2) / 15) * math.pi / 2)
        for j in range(round(up)):
            heart = math.hypot(abs(x - 34.5) - 1.2, j - 2.6) < 1.5 or abs(x - 34.5) + abs(j - 1.6) < 1.8
            k.set(x, TOP + 2 + j, Z1 + 1, 'pink_concrete' if heart else TEAL)
    for x in range(X0 + 3, X1 - 2):                         # stars on the back board
        for y in range(3, TOP - 1):
            if (x * 5 + y * 3) % 43 == 0 and y not in (B2, B2 - 1, B3, B3 - 1):
                k.set(x, y, Z0, 'yellow_terracotta')
    family_picture(k, lambda u, v: (X1 - u - 0.6, v + 3, Z0 - 1))
    for x in (X0 - 1, X1 + 1):                              # painted panels on the ends
        for y0, y1 in ((4, 14), (18, 32), (36, 44)):
            for y in range(y0, y1 + 1):
                for z in range(Z0 + 2, Z1 - 1):
                    edge = y in (y0, y1) or z in (Z0 + 2, Z1 - 2)
                    mid = math.hypot((y - (y0 + y1) / 2), (z - 16) * 1.0)
                    if edge or mid < 3 and mid > 1.4 or mid < 0.8:
                        k.set(x, y, z, 'warped_trapdoor[facing=%s,half=bottom,open=true]' % ('west' if x < X0 else 'east') if edge else 'yellow_terracotta' if mid < 0.8 else 'pink_terracotta')
    # Steps up to it: three building bricks.
    k.flight(33, 1, Z1 + 4, 'north', 2, 4, 'birch_stairs', under=BEECH)
    k.fill(33, 0, Z1 + 1, 36, 2, Z1 + 2, 'yellow_concrete').air(33, 3, Z1 + 1, 36, 6, Z1 + 3)

    # the bottom board: five dolls. The biggest is open and somebody sleeps in her
    matryoshka(k, 17, 3, 15, 11, 5.4, 'red_concrete', 'blue_concrete', True)
    matryoshka(k, 28, 3, 14, 9, 4.1, 'orange_concrete', 'green_concrete')
    matryoshka(k, 37, 3, 15, 7, 3.2, 'magenta_concrete', 'cyan_concrete')
    matryoshka(k, 43, 3, 14, 6, 2.5, 'lime_concrete', 'purple_concrete')
    matryoshka(k, 47, 3, 17, 4, 1.8, 'yellow_concrete', 'red_concrete')
    k.air(16, 3, 19, 18, 5, 21).fill(16, 2, 19, 18, 2, 21, BOARD).fill(14, 2, 12, 20, 2, 18, BOARD)
    k.bed(19, 3, 13, 'west', 'red').set(20, 3, 15, 'barrel[facing=up]').set(20, 4, 15, 'candle[candles=2,lit=true]').set(14, 3, 13, 'red_carpet').set(14, 3, 14, 'red_carpet')
    k.loot(14, 3, 15, 'east')
    hung(k, 17, 7, 14, LAMP)

    # books for stairs, up through a hole somebody sawed
    def pile(x, z0, z1, top, seed):
        for y in range(3, top + 1):
            n = (y - 3) // 3 + seed
            page = (y - 3) % 3 == 1
            for z in range(z0, z1 + 1):
                k.set(x, y, z, 'white_terracotta' if page else COVERS[n % 8])
    for i in range(7):
        x, y = 51 + i, 3 + i
        pile(x, 19, 21, y - 1, 1)
        for z in (19, 20, 21):
            k.set(x, y, z, 'birch_stairs[facing=east]').air(x, y + 1, z, x, y + 4, z)
    for x in (58, 59):
        pile(x, 15, 21, 9, 1)
        for z in range(15, 22):
            k.set(x, 9, z, COVERS[3]).air(x, 10, z, x, 14, z)
    for i in range(7):
        x, y = 57 - i, 10 + i
        pile(x, 15, 17, y - 1, 1)
        for z in (15, 16, 17):
            k.air(x, y + 1, z, x, y + 4, z).set(x, y, z, 'birch_stairs[facing=west]')
    k.air(51, B2 + 1, 15, 59, B2 + 4, 17).air(52, B2 - 1, 15, 59, B2, 17).air(56, B2 - 1, 18, 59, B2, 21)
    for i in range(6):
        x, y = 57 - i, 10 + i
        for z in (15, 16, 17):
            k.set(x, y, z, 'birch_stairs[facing=west]')
    for z in (15, 16, 17):
        k.set(51, B2, z, 'birch_stairs[facing=west]').set(59, B2 - 1, z, 'air')
    k.rail([(52, 18), (55, 18), (55, 22), (59, 22)], B2 + 1, 'spruce_fence').rail([(52, 14), (59, 14)], B2 + 1, 'spruce_fence')

    # the middle board: a globe with weather in it, a clock and three who stand guard for somebody
    GX, GZ, GY = 17, 16, B2 + 1
    k.disc(GX, GY, GZ, 5.2, 'dark_oak_planks').disc(GX, GY + 1, GZ, 4.6, 'stripped_dark_oak_wood[axis=x]').disc(GX, GY + 2, GZ, 4.9, BRASS, inner=3.9)
    for x in range(GX - 7, GX + 8):
        for y in range(GY + 2, GY + 15):
            for z in range(GZ - 7, GZ + 8):
                r = math.sqrt((x - GX) ** 2 + (y - GY - 7.4) ** 2 + (z - GZ) ** 2)
                if r <= 6.1:
                    crack = z > GZ + 1 and abs(x - GX + 1 - (y - GY - 5) * 0.4) < 1.6 and y < GY + 8
                    k.set(x, y, z, {'snow_block': 5, 'white_wool': 1} if y <= GY + 3 and r <= 5.2 else 'air' if r <= 5.1 or crack else 'light_blue_stained_glass' if (x * 3 + y * 5 + z) % 11 == 0 else 'glass')
    k.fill(GX - 3, GY + 4, GZ - 3, GX, GY + 6, GZ - 1, RED).set(GX - 2, GY + 4, GZ - 1, 'black_concrete').set(GX - 1, GY + 5, GZ - 1, 'yellow_concrete')
    for i in range(3):
        for z in range(GZ - 4 + i, GZ + 1 - i):
            for x in range(GX - 3, GX + 1):
                k.set(x, GY + 7 + i, z, 'snow_block')
    k.fill(GX + 3, GY + 4, GZ - 2, GX + 3, GY + 5, GZ - 2, 'spruce_log[axis=y]')
    for j, r in ((6, 1.5), (7, 1.5), (8, 1.0), (9, 0)):
        k.disc(GX + 3, GY + j, GZ - 2, r, 'spruce_leaves[persistent=true]')
    k.set(GX + 1, GY + 4, GZ + 1, 'snow_block').set(GX + 1, GY + 5, GZ + 1, 'carved_pumpkin[facing=south]').set(GX - 3, GY + 4, GZ + 1, 'lantern')
    for i in range(3):                                      # up over the foot of it
        for x in (GX - 1, GX):
            k.set(x, GY + i, GZ + 6 - i, 'dark_oak_stairs[facing=north]').air(x, GY + 1 + i, GZ + 6 - i, x, GY + 4 + i, GZ + 6 - i)
    k.fill(GX - 1, GY + 3, GZ + 3, GX, GY + 3, GZ + 3, 'snow_block').air(GX - 1, GY + 4, GZ + 3, GX, GY + 6, GZ + 5)
    k.note(GX + 3, GY + 4, GZ + 1, 'Weather', 'It is always the same evening in here. Nobody has to be anywhere.', 'When it gets dusted we hold on to the tree.', facing='west')
    AX, AZ, AY = 32, 14, B2 + 7
    for x in range(AX - 6, AX + 7):
        for y in range(AY - 6, AY + 7):
            r = math.hypot(x - AX, y - AY)
            if r <= 5.6:
                for z in range(AZ - 3, AZ + 4):
                    k.set(x, y, z, BRASS if r > 4.5 else 'white_concrete' if z == AZ + 3 else 'waxed_exposed_cut_copper' if z == AZ - 3 else BOARD if y <= AY - 4 else 'air')
                if r > 4.5:
                    k.set(x, y, AZ + 4, BRASS)
    for a in range(0, 360, 30):
        q = math.radians(a)
        k.set(AX + round(3.8 * math.cos(q)), AY + round(3.8 * math.sin(q)), AZ + 3, 'red_concrete' if a % 90 == 0 else 'black_concrete')
    k.line((AX, AY, AZ + 4), (AX + 3, AY + 2, AZ + 4), 'black_concrete').line((AX, AY, AZ + 4), (AX - 2, AY + 1, AZ + 4), 'black_concrete').set(AX, AY, AZ + 4, 'red_concrete')
    # It has never been wound. Somebody lives in it.
    k.air(AX + 4, AY - 3, AZ - 1, AX + 6, AY - 1, AZ + 1).fill(AX + 3, AY - 4, AZ - 1, AX + 4, AY - 4, AZ + 1, BOARD)
    for i in range(3):
        k.fill(AX + 5 + i, AY - 4 - i, AZ - 1, AX + 5 + i, AY - 4 - i, AZ + 1, 'waxed_cut_copper_stairs[facing=west]')
        if i < 2:
            k.fill(AX + 5 + i, B2 + 1, AZ - 1, AX + 5 + i, AY - 5 - i, AZ + 1, BRASS)
    k.bed(AX - 3, AY - 3, AZ - 1, 'south', 'orange').loot(AX, AY - 3, AZ - 2, 'south')
    k.disc(AX - 2, AY + 1, AZ - 2, 0, 'waxed_copper_bulb[lit=true,powered=false]').set(AX + 2, AY + 2, AZ - 2, 'waxed_copper_bulb[lit=true,powered=false]')
    for dx, dy in ((-1, 3), (0, 2), (1, 3), (0, 3), (3, 0), (2, 0), (3, 1), (-3, 0), (-3, 1), (-1, 1)):
        k.soft(AX + dx, AY + dy, AZ - 2, 'waxed_copper_grate')
    k.note(AX + 1, AY - 3, AZ + 2, 'Ten Past Ten', 'It says ten past ten. They all do, until somebody winds them.', 'We took a vote. The clock is right.', facing='north')
    for s in (-1, 1):
        k.ball(AX + s * 3.4, AY + 7, AZ, 2.2, BRASS, squash=0.7).line((AX + s * 3, AY - 5, AZ), (AX + s * 4, AY - 7, AZ + 1), BRASS)
    k.fill(AX, AY + 6, AZ, AX, AY + 8, AZ, 'iron_block').set(AX - 1, AY + 8, AZ, 'iron_block').set(AX + 1, AY + 8, AZ, 'iron_block')
    for x in (43, 49, 55):
        tin_man(k, x, B2 + 1, 11, 'south', ('red_concrete', 'red_concrete', 'blue_concrete')[(x - 43) // 6])
    k.stand(46, B2 + 1, 18, 180, 'windup_guard')
    # A ladder made of a comb, up to the paper.
    k.fill(24, B2 + 1, 11, 24, B3, 11, {'orange_terracotta': 1}).ladder(24, 12, B2 + 1, B3, 'south').air(24, B3 + 1, 12, 24, B3 + 3, 12)
    for y in range(B2 + 1, B3 - 1):
        k.set(23, y, 11, 'orange_terracotta').set(25, y, 11, 'orange_terracotta')
        if y % 2:
            k.set(23, y, 12, 'orange_terracotta').set(25, y, 12, 'orange_terracotta')

    # the top board: books, and behind the books the files
    y = B3 + 1
    x = X0 + 3
    plan = [(4, 11, 'A'), (3, 10, None), (5, 12, 'B'), (4, 11, None), (3, 9, None), (5, 11, 'C'), (4, 12, None), (3, 10, None)]
    for i, (w, h, sign) in enumerate(plan):
        if sign == 'C':                                     # this one was taken out, and the gap is the door
            x += w
            continue
        for a in range(w):
            for j in range(h):
                k.set(x + a, y + j, 18, BRASS if j in (1, h - 2) else COVERS[i % 8]).set(x + a, y + j, 17, COVERS[i % 8] if a in (0, w - 1) else 'white_terracotta')
        if sign:
            glyph(k, x + w // 2, y + 3, 18, 'south', sign, 'yellow_concrete')
        x += w
    gap = X0 + 3 + 4 + 3 + 5 + 4 + 3
    k.air(gap, y, 17, gap + 4, y + 9, 19)
    k.fill(x, y, Z0 + 1, x, y + 10, 18, COVERS[6])          # the end of the row
    for i in range(3):                                      # what lies flat beside it
        k.fill(gap + 6, y + i, 20, gap + 13, y + i, 22, 'white_terracotta' if i == 1 else COVERS[5])
    for fx in (X0 + 4, X0 + 12, X0 + 22):
        k.set(fx, y + 6, Z0 + 1, GLOW[0])
    k.fill(X0 + 3, y, Z0 + 1, X0 + 18, y + 4, Z0 + 1, {'bookshelf': 4, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]': 2, 'barrel[facing=south]': 1})
    k.set(24, y, 11, 'air').set(24, y, 12, 'air')
    k.set(23, y, 11, 'spruce_fence').set(25, y, 11, 'spruce_fence').set(23, y, 12, 'spruce_fence').set(25, y, 12, 'spruce_fence').set(24, y, 11, 'spruce_fence')
    k.ladder(27, Z0 + 1, y, TOP, 'south').air(27, TOP + 1, Z0 + 1, 27, TOP + 3, Z0 + 1)      # up through the lid
    for x_, y_ in ((X0 + 3, B2 - 3), (X0 + 3, B3 - 3), (X0 + 3, TOP - 3)):
        lights(k, x_, X1 - 3, y_, Z1 - 1)
    k.desk(12, y, 14, 'south', 3, 'spruce', ('candle[candles=3,lit=true]', 'flower_pot')).set(18, y, 15, 'barrel[facing=up]')
    k.loot(X0 + 3, y, 14, 'east')
    k.note(16, y, 13, 'Filing', 'We were told shelf things are safe. They are safe. They are also dusted. A dusted thing is moved an inch to the left and put back facing a different way.',
           'Order of the shelf. Dolls on the bottom row for company. Records on top where we cannot reach them. Soldiers in the middle. Nobody has asked who the middle is for.', facing='south')
    # A box that plays one tune, and the one who turns to it.
    MX = 50
    k.fill(MX - 6, y, 12, MX + 6, y + 2, 20, PINK).fill(MX - 5, y + 2, 13, MX + 5, y + 2, 19, 'pink_wool').fill(MX - 4, y, 12, MX - 4, y, 20, PINK)
    for i in range(8):
        k.fill(MX - 6, y + 3 + i, 11, MX + 6, y + 3 + i, 11, PINK).fill(MX - 5, y + 3 + i, 12, MX + 5, y + 3 + i, 12, 'light_blue_stained_glass' if 0 < i < 7 else PINK)
    k.ball(MX, y + 4, 16, 1.0, 'white_concrete').fill(MX, y + 3, 16, MX, y + 3, 16, BRASS)
    for j, r in ((4, 2.6), (5, 1.7)):
        k.disc(MX, y + j, 16, r, {'white_wool': 3, 'pink_wool': 1})
    k.fill(MX, y + 6, 16, MX, y + 7, 16, 'pink_concrete').set(MX, y + 8, 16, 'white_terracotta').set(MX, y + 9, 16, 'brown_wool').set(MX - 1, y + 8, 16, 'white_terracotta').set(MX + 1, y + 8, 16, 'white_terracotta').set(MX - 1, y + 9, 16, 'white_terracotta').set(MX + 1, y + 9, 16, 'white_terracotta')
    k.fill(MX + 7, y + 1, 16, MX + 8, y + 1, 16, BRASS).set(MX + 8, y + 2, 16, BRASS)
    for lx, lz, ly in ((13, 20, 11), (24, 20, 11), (33, 20, 12), (44, 20, 11), (27, 20, 29), (38, 20, 29), (47, 17, 29), (12, 20, 43), (34, 20, 43), (43, 21, 43), (56, 21, 43), (57, 12, 29)):
        hung(k, lx, ly, lz, LAMP)

    # on top: an elephant that could not be put anywhere else, and a plant nobody waters
    EX, EZ, EY = 19, 15, TOP + 1

    def egg(p, q, r):
        return (math.sqrt(sum(((v - m) / w) ** 2 for v, m, w in zip(p, q, r))) - 1) * min(r)

    def elephant(*p):
        d = melt(egg(p, (EX, EY + 4.2, EZ), (4.8, 4.6, 4.4)), egg(p, (EX, EY + 9.4, EZ + 2.4), (3.7, 3.5, 3.5)), 1.2)
        for s in (-1, 1):
            d = min(d, egg(p, (EX + s * 3, EY + 1.4, EZ + 6), (1.9, 1.7, 4.4)), egg(p, (EX + s * 3, EY - 1.2, EZ + 10), (1.8, 3.4, 1.8)), egg(p, (EX + s * 5.4, EY + 10, EZ + 1.4), (3.2, 3.5, 0.95)), egg(p, (EX + s * 5, EY + 4.4, EZ + 3), (1.4, 3, 1.5)))
        return d
    for px in range(EX - 10, EX + 11):
        for py in range(EY - 5, EY + 15):
            for pz in range(EZ - 6, EZ + 14):
                if elephant(px, py, pz) <= 0 and not (py <= TOP and pz <= Z1 + 1):
                    ear = abs(px - EX) > 4 and py > EY + 7 and pz > EZ + 1.6
                    k.set(px, py, pz, 'pink_wool' if ear else 'magenta_wool' if (EX + 1 <= px <= EX + 3 and EY + 4 <= py <= EY + 6 and pz > EZ + 2) else {'light_gray_wool': 6, 'gray_wool': 1})
    for i, (px, py, pz) in enumerate(smooth([(EX, EY + 8.6, EZ + 5), (EX, EY + 6.4, EZ + 8.6), (EX + 0.4, EY + 7.6, EZ + 12.4), (EX + 0.8, EY + 11.6, EZ + 13.6), (EX + 1, EY + 14, EZ + 11.8)], 8)):
        k.ball(px, py, pz, 1.35 - i * 0.018, 'light_gray_wool')
    for s in (-1, 1):
        k.line((EX + s * 2, EY + 7.4, EZ + 5), (EX + s * 2.6, EY + 6.4, EZ + 8.4), 'white_concrete').set(EX + s * 3, EY + 7, EZ + 9, 'white_concrete')
        k.set(EX + s * 2, EY + 10, EZ + 5, 'black_concrete').set(EX + s * 2, EY + 11, EZ + 5, 'black_concrete')
    PX, PZ = 52, 15
    for j in range(7):
        k.disc(PX, TOP + 1 + j, PZ, 3.6 + j * 0.28 + (0.7 if j > 4 else 0), {'terracotta': 5, 'orange_terracotta': 1}, inner=2.6 + j * 0.28 if j > 4 else 0)
    k.disc(PX, TOP + 6, PZ, 4, 'rooted_dirt')
    leaf = {'azalea_leaves[persistent=true]': 5, 'flowering_azalea_leaves[persistent=true]': 1, 'moss_block': 1}
    k.ball(PX, TOP + 8.4, PZ, 4.4, leaf, squash=0.6)
    for pts in (((PX + 3, TOP + 8, PZ + 2), (PX + 8, TOP + 7, PZ + 3), (X1 + 3, TOP + 1, 18), (X1 + 2.6, 34, 19), (X1 + 3.4, 20, 18), (X1 + 2.6, 9, 20)), ((PX - 1, TOP + 8, PZ + 4), (PX - 2, TOP + 6, PZ + 9), (PX - 3, TOP - 3, Z1 + 3), (PX - 2, TOP - 12, Z1 + 3)),
                ((PX + 4, TOP + 8, PZ - 1), (X1 + 2.5, TOP + 3, 12), (X1 + 3, TOP - 8, 12), (X1 + 2.4, 27, 13))):
        line = smooth(pts, 12)
        for i, q in enumerate(line):
            k.ball(*q, 0.75 + 0.6 * abs(math.sin(i * 0.55)), leaf) if (i * 7) % 5 else None

    # the duster, left leaning on the end of the shelf
    line = [(4.5 + i * 0.03, i, 31 - i * 0.18) for i in range(0, 46)]
    for i, q in enumerate(line):
        if i > 18:
            k.ball(*q, 0.8, 'red_concrete' if i < 21 or i > 43 else GOLD)
        else:
            r = 1.2 + 2.6 * math.sin(min(1.0, (i + 2) / 20) * math.pi)
            for a in range(0, 360, 20):
                g = math.radians(a + i * 25)
                k.set(q[0] + r * math.cos(g), i, q[2] + r * math.sin(g), {'white_wool': 3, 'pink_wool': 2, 'light_gray_wool': 1})
            k.ball(q[0], i, q[2], r - 1.1, 'pink_wool') if r > 2 else None
    # The book that was taken out. It lies on its face and somebody has pitched camp in it.
    for i in range(9):
        for z in range(27, 37):
            for s in (-1, 1):
                edge = z in (27, 36) or i == 8
                k.set(53 + s * (8 - i) + (s > 0), 1 + i, z, COVERS[5])
                if i < 8 and not edge:
                    k.set(53 + s * (7 - i) + (s > 0), 1 + i, z, 'white_terracotta')
    k.bed(52, 1, 30, 'north', 'cyan').set(55, 1, 29, 'barrel[facing=up]').set(55, 2, 29, 'lantern')
    # Two cotton reels and a view.
    for rx in (33, 37):
        k.disc(rx, TOP + 1, 14, 1.0, 'pink_wool' if rx < 35 else 'lime_wool').disc(rx, TOP + 2, 14, 1.4, 'birch_slab[type=bottom]')
    k.set(35, TOP + 1, 14, 'barrel[facing=up]').set(35, TOP + 2, 14, 'lantern')
    k.note(40, TOP + 1, 15, 'The View', 'You can see the lamp from up here. It is further off than it was last week.', 'Nobody has moved it. We asked.', facing='south')
    k.note(33, 1, Z0 - 4, 'The Back', 'Nobody dusts the back. Somebody drew on it a long time ago and nobody has said a word about it since.', 'There is a house, three people and a bear. The bear is the biggest. It has been coloured in the most.', facing='north')
    k.path([(35, 39), (35, 28)], 4, 'cc:rug_weave', 0)
    scribble(k, oval(35, 20, 36, 20, 2.6), 10)
    finish(k)


# 3. The Doll's House

ROSE = {'cherry_planks': 9, 'pink_terracotta': 1}
CRIMSON = {'crimson_planks': 6, 'stripped_crimson_hyphae[axis=y]': 1}
PLY = {'birch_planks': 7, 'stripped_birch_wood[axis=x]': 1}
ICING = 'pale_oak_planks'
BUTTONS = ('red', 'yellow', 'lime', 'light_blue', 'pink', 'orange', 'white', 'purple')


def button_stair(k, cx, cz, y0, y1, r=2, turn=0.0):
    """A winding stair of coloured buttons threaded on a knitting needle, four blocks to a turn. The last button is level with the floor whose blocks are at y1."""
    for y in range(y0, y1 + 4):
        k.disc(cx, y, cz, r, 'air')
    k.fill(cx, y0, cz, cx, y1 + 1, cz, 'light_gray_concrete')
    for x in range(cx - r - 1, cx + r + 2):
        for z in range(cz - r - 1, cz + r + 2):
            if (x, z) == (cx, cz) or math.hypot(x - cx, z - cz) > r + 0.35:
                continue
            a = (math.atan2(z - cz, x - cx) / TAU + turn) % 1.0
            i = 0
            while (a + i) * 4 < y1 - y0 + 1:
                half = int((a + i) * 8)
                k.set(x, y0 + half // 2, z, '%s_concrete_slab[type=%s]' % (BUTTONS[half % 8], 'top' if half % 2 else 'bottom'))
                i += 1
    return k


def button(k, x, y, z, r, colour):
    """A button flat on the ground, sewn on with nothing."""
    k.disc(x, y, z, r, colour)
    if r > 1.9:
        for dx, dz in ((-1, -1), (1, 1), (1, -1), (-1, 1)):
            k.set(x + dx, y, z + dz, 'black_concrete')
    return k


def big_chair(k, x, y, z, way, wood, cushion):
    """A chair for somebody eight high. x, z is the middle of the seat, y where its legs stand."""
    fx, fz = DIRS[way]
    rx, rz = DIRS[RIGHT[way]]
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            px, pz = x + rx * a + fx * b, z + rz * a + fz * b
            if a and b:
                k.set(px, y, pz, wood + '_fence')
            k.set(px, y + 1, pz, wood + '_planks')
            if b >= 0:
                k.set(px, y + 2, pz, cushion + '_carpet')
                continue
            for j in range(2, 8):
                if a or j in (3, 6, 7):
                    k.set(px, y + j, pz, wood + ('_planks' if j in (3, 7) or not a else '_fence'))
    return k


def sitter(k, x, y, z, way, dress, hair, skirt=False):
    """A wooden doll on a chair of big_chair. Her hands are on the table and her face is painted on."""
    fx, fz = DIRS[way]
    rx, rz = DIRS[RIGHT[way]]

    def put(a, j, b, block):
        k.set(x + rx * a + fx * b, y + j, z + rz * a + fz * b, block)
    for a in (-1, 0, 1):
        for j in (2, 3, 4):
            put(a, j, 0, dress if a or j != 4 else 'white_concrete')
        if a:
            put(a, 2, 1, dress if skirt else 'blue_concrete')
            put(a, 1, 2, dress if skirt else 'blue_concrete')
            put(a, 0, 2, 'black_concrete')
        for b in (0, 1):
            for j in (5, 6, 7):
                put(a, j, b, 'white_terracotta')
            put(a, 8, b, hair)
        put(a, 7, 0, hair)
        put(a, 6, 0, hair)
    for a in (-2, 2):
        put(a, 4, 0, dress)
        put(a, 3, 1, 'white_terracotta')
        put(a, 7, 0, hair)
    for a in (-1, 1):
        put(a, 5, 1, 'pink_terracotta')
        put(a, 6, 2, 'polished_blackstone_button[face=wall,facing=%s]' % way)
    put(0, 5, 2, 'mangrove_button[face=wall,facing=%s]' % way)
    return k


def dolls_house(c):
    """A house with its front swung open. Everything in it is painted on but the camp in the attic."""
    k = Potter(c.build('nursery_dolls_house', (78, 66, 54), 'a house where everything is painted on: the fire, the bathwater, the stairs. The whole front stands open and one man still waits at the door. '
                       'The camp is under the roof and the way up is a stair of buttons round a knitting needle'), grain=(2.8, 2.2))
    X0, X1, Z0, Z1 = 18, 51, 8, 25
    MX, F1, F2 = 34.5, 12, 23                               # the middle, and the two boards over the ground floor
    TX, TZ = 57, 16
    PAPER = Z0 + 1                                          # the back wall is plywood outside and paper inside

    def slope(x):
        return F2 + 18 - abs(x - MX)

    # the board it stands on, the floors and the walls
    k.fill(X0 - 2, 0, Z0 - 1, X1 + 1, 1, Z1 + 1, BEECH)
    for y in (F1, F2):
        k.fill(X0, y, Z0, X1, y, Z1, BEECH)
    for x in range(X0, X1 + 1):
        for y in range(2, int(slope(x)) + 1):
            k.set(x, y, Z0, PLY)
            if y not in (F1, F2):
                k.set(x, y, PAPER, BOARD)
    for x in (X0, X1):
        for y in range(2, F2 + 1):
            for z in range(Z0, Z1 + 1):
                k.set(x, y, z, ICING if z in (Z0, Z1) or y in (F1, F2) else 'stripped_cherry_wood[axis=z]' if y % 3 == 0 else ROSE)

    def room(x0, x1, y0, y1, paper, floor):
        """Paper on three walls and something on the floor. paper(a, j) gives the block, a runs along the wall and j up it."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                k.set(x, y, PAPER, paper(x - x0, y - y0))
            for z in range(Z0 + 2, Z1 + 1):
                j = y - y0
                for x, lining in ((x0 - 1, x0), (x1 + 1, x1)):
                    if X0 < x < X1:
                        k.set(x, y, z, paper(z, j) if z < Z1 else ICING)
                    elif z < Z1 and not (21 <= z <= 23 and 3 <= j <= 7 and (x == X0 or y0 > F1)):
                        k.set(lining, y, z, paper(z, j))
        for x in range(x0, x1 + 1):
            for z in range(Z0 + 2, Z1 + 1):
                k.set(x, y0 - 1, z, floor(x, z))
    room(19, 28, 2, F1 - 1, lambda a, j: ('white_concrete' if (a // 2 + j // 2) % 2 else 'light_blue_concrete') if j < 4 else 'spruce_planks' if j == 4 else 'yellow_terracotta' if a % 3 else 'yellow_concrete',
         lambda x, z: 'red_concrete' if (x // 2 + z // 2) % 2 else 'white_concrete')
    room(30, 40, 2, F1 - 1, lambda a, j: 'dark_oak_planks' if j < 3 else 'lime_terracotta' if a % 2 else 'green_terracotta', lambda x, z: 'spruce_planks' if (x + z) % 4 else 'dark_oak_planks')
    room(42, 50, 2, F1 - 1, lambda a, j: 'red_terracotta' if (a + j) % 4 else 'orange_terracotta', lambda x, z: 'black_concrete' if (x + z) % 2 else 'white_concrete')
    room(19, 29, F1 + 1, F2 - 1, lambda a, j: 'white_wool' if math.sin(a * 0.9 + 1) + math.sin(j * 1.3) > 1.1 else 'light_blue_wool', lambda x, z: 'birch_planks')
    room(31, 40, F1 + 1, F2 - 1, lambda a, j: 'pink_wool' if a // 2 % 2 else 'white_wool', lambda x, z: 'cherry_planks')
    room(42, 50, F1 + 1, F2 - 1, lambda a, j: ('white_concrete' if (a + j) % 2 else 'light_blue_concrete') if j < 5 else 'white_concrete', lambda x, z: 'light_gray_concrete' if (x + z) % 2 else 'white_concrete')
    for x, y in ((29, 2), (41, 2), (30, F1 + 1), (41, F1 + 1)):      # doorways
        k.fill(x, y, 19, x, y + 6, 24, ICING).air(x, y, 20, x, y + 5, 23)

    # the roof, striped, with a ridge like icing
    for z in range(Z0 - 1, Z1 + 2):
        for x in range(X0 - 2, X1 + 3):
            y = int(slope(x) + 0.5)
            way = 'east' if x < MX else 'west'
            stripe = (x if x < MX else 69 - x) % 4 == 0
            k.set(x, y + 1, z, '%s_stairs[facing=%s]' % ('mangrove' if stripe else 'crimson', way)).set(x, y, z, RED if stripe else CRIMSON)
            if z in (Z0 - 1, Z1 + 1):
                k.set(x, y, z, ICING).set(x, y - 1, z, ICING if x % 3 else 'pale_oak_stairs[facing=%s,half=top]' % BACK[way])
                if x % 3 == 0:
                    k.set(x, y - 2, z, 'pale_oak_fence')
        k.fill(34, F2 + 19, z, 35, F2 + 19, z, ICING)
        if z % 3 == 0:
            k.fill(34, F2 + 20, z, 35, F2 + 20, z, 'pale_oak_fence')
    for z in (Z0 - 1, Z1 + 1):
        k.fill(34, F2 + 19, z, 35, F2 + 21, z, ICING).fill(34, F2 + 22, z, 35, F2 + 22, z, BRASS)
    for z in range(Z0 + 2, Z1 + 1, 5):                      # rafters
        for x in range(X0 + 1, X1):
            y = int(slope(x) + 0.5) - 1
            if y > F2:
                k.set(x, y, z, 'stripped_spruce_wood[axis=x]')
    for u in range(-3, 4):                                  # a round window in the back gable
        for v in range(-3, 4):
            r = math.hypot(u, v)
            if r < 3.5:
                k.set(35 + u, 34 + v, Z0, ICING if r > 2.4 or not u or not v else 'yellow_stained_glass').set(35 + u, 34 + v, PAPER, ICING if r > 2.4 else 'air')

    for y in (5, 16):                                       # windows in the sides
        for x, out in ((X0, 'west'), (X1, 'east')):
            if x == X0 or y > F1:
                k.fill(x, y - 1, 20, x, y + 5, 24, ICING).fill(x, y, 21, x, y + 4, 23, 'light_blue_stained_glass').fill(x, y, 22, x, y + 4, 22, ICING).fill(x, y + 2, 21, x, y + 2, 23, ICING)
                out_x = x + DIRS[out][0]
                for j in range(5):
                    for z in (20, 24):
                        k.set(out_x, y + j, z, 'warped_trapdoor[facing=%s,half=%s,open=true]' % (out, 'top' if j == 4 else 'bottom'))
                k.fill(out_x, y - 1, 21, out_x, y - 1, 23, 'warped_planks').set(out_x, y, 21, 'yellow_wool').set(out_x, y, 22, 'moss_block').set(out_x, y, 23, 'red_wool')

    # the chimney, on the outside where chimneys go, and its smoke
    k.fill(X0 - 3, 0, 13, X0 - 1, 24, 19, 'bricks').fill(X0 - 2, 25, 14, X0 - 1, 28, 18, 'bricks').fill(X0 - 2, 29, 15, X0 - 1, 43, 17, 'bricks').fill(X0 - 3, 42, 14, X0, 43, 18, 'bricks').fill(X0 - 2, 44, 15, X0 - 1, 45, 17, 'terracotta')
    for y in range(0, 25, 3):
        for z in (13, 19):
            k.set(X0 - 3, y, z, 'white_terracotta')
    for q in smooth([(16.5, 45, 16), (15, 49, 16.4), (12, 54, 17), (8.6, 58.6, 18.2)], 8):      # cotton wool on a wire
        k.ball(*q, 0.55, 'light_gray_concrete')
    for x, y, z, r in ((15, 49, 16.4, 1.6), (13, 52.4, 16.8, 2.1), (10.6, 56, 17.6, 2.6), (8, 60, 18.4, 2.2)):
        k.ball(x, y, z, r, PLUSH)

    # the front, in two halves that swing. One has the door
    windows = {-1: ((2.4, 5), (10.4, 5), (2.4, 16), (10.4, 16)), 1: ((2.4, 5), (2.4, 16), (10.4, 16))}

    def wing(s):
        """s is -1 for the left half and 1 for the right. u runs from the hinge, w from the paper to the paint."""
        hx = X0 - 0.5 if s < 0 else X1 + 0.5

        def spot(u, w):
            return round(hx + s * (u * 0.2 + w * 0.98)), round(26.5 + u * 0.98 - w * 0.2)
        for x in range(0, 78):
            for z in range(24, 48):
                dx, dz = s * (x - hx), z - 26.5
                u, w = dx * 0.2 + dz * 0.98, dx * 0.98 - dz * 0.2
                if not (-0.5 <= u <= 17.4 and -0.5 <= w <= 2.6):
                    continue
                top = F2 + u + 1.5
                for y in range(1, int(top) + 1):
                    hole = next(((a, b) for a, b in windows[s] if a <= u <= a + 3.6 and b <= y <= b + 5), None)
                    frame = next(((a, b) for a, b in windows[s] if a - 1 <= u <= a + 4.6 and b - 1 <= y <= b + 6), None)
                    rose = math.hypot(u - 17.6, y - 31)
                    trim = u < 0.8 or u > 16.6 or y in (1, F1, F2) or y > top - 2
                    if w > 1.5:                             # what stands out from the wall
                        if y > top - 2 or y in (1, F1, F2) or frame and y in (frame[1] - 1, frame[1] + 6) or y > top - 3 and round(u) % 3 == 0:
                            k.set(x, y, z, ICING)
                    elif rose < 4.5:
                        k.set(x, y, z, ICING if rose > 3.3 or y == 31 else 'yellow_stained_glass')
                    elif hole:
                        if w > 0.5:
                            k.set(x, y, z, ICING if abs(u - 1.8 - hole[0]) < 0.6 or y == hole[1] + 3 else 'light_blue_stained_glass')
                    elif w > 0.5:
                        k.set(x, y, z, ICING if trim or frame else 'stripped_cherry_wood[axis=z]' if y % 3 == 0 else ROSE)
                    elif trim or frame or s > 0 and 9.6 <= u <= 14.8 and 2 <= y <= 9 and not (10.6 <= u <= 13.8 and y < 9):
                        k.set(x, y, z, ICING)
                    elif s > 0 and 10.6 <= u <= 13.8 and 2 <= y < 9:
                        k.set(x, y, z, 'yellow_concrete')
                    elif y > F2:
                        k.set(x, y, z, BOARD)
                    else:
                        k.set(x, y, z, (('yellow_terracotta', 'light_blue_wool'), ('red_terracotta', 'white_concrete'))[s > 0][y > F1])
        for a, b in windows[s]:                             # shutters and a box of flowers
            for e in (-1.4, 5.0):
                for y in range(b, b + 6):
                    x, z = spot(a + e, 1.9)
                    k.set(x, y, z, 'warped_trapdoor[facing=%s,half=%s,open=true]' % ('west' if s < 0 else 'east', 'top' if y == b + 5 else 'bottom'))
            for i in range(5):
                x, z = spot(a - 0.2 + i, 2.6)
                k.set(x, b - 1, z, 'warped_planks').set(x, b, z, ('red_wool', 'yellow_wool', 'white_wool')[i % 3] if i % 2 == 0 else 'moss_block')
        for y in (4, 9, 15, 20):                            # hinges
            x, z = spot(-0.4, 0.4)
            k.set(x, y, z, BRASS)
        return spot
    wing(-1)
    spot = wing(1)
    # The door, shut, and the man who wants to go in by it.
    for i in range(5):
        for y in range(2, 10):
            x, z = spot(10.2 + i, 1.2)
            k.set(x, y, z, ICING if i in (0, 4) or y == 9 else 'yellow_stained_glass' if y in (7, 8) else 'yellow_concrete')
    x, z = spot(13.0, 2.0)
    k.set(x, 5, z, BRASS)
    for u in range(8, 18):
        for w in range(2, 7):
            x, z = spot(u, w)
            k.fill(x, 0, z, x, 1, z, BEECH)
            for j in range(3):
                if w <= 6 - j:
                    k.set(x, 10 + j, z, RED if u % 4 == 0 else CRIMSON)
            if w == 6 or u in (8, 17):
                k.set(x, 10, z, ICING)
    for u in (8, 17):
        x, z = spot(u, 6)
        k.fill(x, 2, z, x, 9, z, 'stripped_pale_oak_wood[axis=y]')
    for u in range(11, 15):
        x, z = spot(u, 7)
        k.set(x, 1, z, 'birch_stairs[facing=west]').set(x, 0, z, BEECH)
    x, z = spot(15.6, 5)
    k.set(x, 2, z, 'barrel[facing=up]').set(x, 3, z, 'lantern')
    x, z = spot(12.4, 4)
    k.stand(x, 2, z, 90, 'windup_guard')
    x, z = spot(9.6, 4)
    k.note(x, 2, z, 'The Porch', 'The whole front of the house is open. We have told him that.', 'He says he was here first and he will wait for the door.', facing='east')

    # the tower and the needle
    for x in range(TX - 7, TX + 8):
        for z in range(TZ - 7, TZ + 8):
            r = math.hypot(x - TX, z - TZ)
            if r > 6.9 or x <= X1:
                continue
            q = (math.degrees(math.atan2(z - TZ, x - TX)) + 360) % 60
            for y in range(0, 41):
                band = y in (1, F1, F2, 34, 40)
                if r > (6.9 if band else 6.3):
                    continue
                if y < 2 or y in (F1, F2, 34):
                    k.set(x, y, z, ICING if r > 5.3 else BEECH)
                elif r <= 5.3:
                    k.set(x, y, z, 'air')
                elif y > 34:
                    k.set(x, y, z, ICING if y == 40 or 22 < q < 38 else 'pale_oak_fence' if y == 35 else 'air')
                else:
                    lancet = 20 < q < 40 and (y - 2) % 11 in (2, 3, 4, 5, 6)
                    k.set(x, y, z, 'light_blue_stained_glass' if lancet else 'stripped_cherry_wood[axis=y]' if y % 3 == 0 else ROSE)
    for j in range(17):                                     # its hat
        rr = 7.4 * (1 - j / 17) + 0.8 * max(0, 1 - j / 4)
        k.disc(TX, 41 + j, TZ, max(0.4, rr), RED if j % 4 == 0 else CRIMSON, inner=0 if j in (0, 16) else max(0.0, rr - 1.5))
    for y0, y1 in ((2, F1), (F1 + 1, F2), (F2 + 1, 34)):
        button_stair(k, TX, TZ, y0, y1, 2, 0.5)
    under_spiral(k, TX, TZ, 2, 'yellow_wool')
    k.fill(TX, 35, TZ, TX, 60, TZ, 'light_gray_concrete').ball(TX, 62, TZ, 2.0, 'red_concrete')
    for y in (2, F1 + 1):                                   # out of the house and into the tower
        k.fill(X1, y - 1, 14, X1 + 1, y - 1, 18, BEECH).fill(X1, y, 14, X1 + 1, y + 5, 18, ICING).air(X1 - 1, y, 15, X1 + 1, y + 3, 17)
    for i in range(4):                                      # from the attic there is a passage with a roof of its own
        for x in range(45 + i // 2, X1 + 1):
            for z in (13 + i, 19 - i):
                k.set(x, F2 + 7 + i, z, 'crimson_stairs[facing=%s]' % ('south' if z < 16 else 'north') if i < 3 else ICING)
                if i:
                    k.fill(x, F2 + 7, z, x, F2 + 6 + i, z, CRIMSON)
    k.fill(46, F2 + 1, 13, X1 + 1, F2 + 6, 19, ROSE).fill(46, F2 + 1, 14, X1 + 1, F2 + 5, 18, ICING).air(42, F2 + 1, 15, X1 + 1, F2 + 4, 17)
    k.set(TX + 3, 35, TZ - 3, 'barrel[facing=up]').set(TX + 3, 36, TZ - 3, 'lantern')
    for y in (F1 - 2, F2 - 2, 32):
        hung(k, TX - 3, y, TZ + 3, LAMP)

    # the kitchen
    k.fill(20, 2, 10, 24, 6, 13, 'black_concrete').fill(20, 6, 14, 24, 6, 14, 'polished_blackstone_slab[type=top]').fill(21, 3, 13, 23, 4, 13, 'orange_concrete').set(22, 4, 13, 'yellow_concrete').set(21, 3, 13, 'red_concrete').set(23, 3, 13, 'red_concrete').set(22, 3, 13, 'yellow_concrete')
    k.fill(22, 7, 10, 22, 11, 11, 'black_concrete').set(20, 7, 12, 'cauldron').set(24, 7, 12, 'cauldron').set(24, 5, 14, BRASS).set(20, 5, 14, BRASS)
    k.fill(26, 2, 10, 28, 4, 12, 'white_concrete').fill(26, 5, 10, 28, 5, 12, 'smooth_quartz').set(27, 5, 11, 'light_blue_concrete').set(27, 7, 10, BRASS).set(27, 6, 10, BRASS).set(27, 7, 11, BRASS)
    for x in (21, 26):
        for z in (17, 21):
            k.fill(x, 2, z, x, 3, z, 'birch_fence')
    k.fill(20, 4, 16, 26, 4, 21, BEECH)
    k.ball(22.4, 5.6, 18.4, 1.6, 'pink_terracotta').set(24, 6, 18, 'white_concrete').set(25, 6, 18, 'white_concrete').set(22, 6, 20, 'red_terracotta').set(24, 5, 20, 'orange_terracotta').set(25, 5, 20, 'orange_terracotta').set(25, 5, 21, 'orange_terracotta').set(24, 5, 21, 'orange_terracotta')
    k.note(27, 2, 15, 'Kitchen', 'The ham is plaster. The bread is plaster. The fire is orange paint and it is a very good fire.', 'Somebody had bitten the ham before we came.', facing='south')

    # supper
    k.fill(33, 5, 15, 37, 5, 18, 'white_concrete').fill(34, 2, 16, 36, 4, 17, 'dark_oak_planks')
    for x in (33, 37):
        for z in (15, 18):
            k.set(x, 4, z, 'white_wool')
    for x, z in ((34, 15), (36, 17), (34, 18)):
        k.set(x, 6, z, 'white_carpet')
    k.set(35, 6, 16, 'candle[candles=4,lit=true]')
    big_chair(k, 31, 2, 16, 'east', 'spruce', 'red')
    sitter(k, 31, 2, 16, 'east', 'green_concrete', 'brown_wool')
    big_chair(k, 39, 2, 17, 'west', 'spruce', 'red')
    sitter(k, 39, 2, 17, 'west', 'purple_concrete', 'orange_wool', True)
    big_chair(k, 35, 2, 12, 'south', 'spruce', 'red')
    sitter(k, 35, 2, 12, 'south', 'blue_concrete', 'light_gray_wool', True)
    big_chair(k, 36, 2, 22, 'west', 'spruce', 'yellow')      # and one that nobody sits in
    k.note(33, 2, 23, 'Supper', 'It has been on the table since we came. There are four chairs.', 'Three of them have a doll in. We do not sit in the fourth. It is always a little further from the table than it was.', facing='south')
    for u in range(-2, 3):                                  # who they have on the wall
        for v in range(-3, 4):
            k.set(38 + u, 8 + v, PAPER, BRASS if abs(u) == 2 or abs(v) == 3 else 'light_blue_concrete' if v == 2 else 'yellow_concrete')
    k.set(37, 9, PAPER, 'black_concrete').set(39, 9, PAPER, 'black_concrete').set(38, 7, PAPER, 'red_concrete').set(38, 8, PAPER, 'brown_concrete')

    # the hall, with a stair on the wall and the shape of somebody in it
    for x in range(42, 51):
        for y in range(2, F1):
            step = x - 40
            if y <= step:
                k.set(x, y, PAPER, 'birch_planks' if y < step else 'white_concrete')
            elif y == step + 3:
                k.set(x, y, PAPER, 'dark_oak_planks')
            elif y < step + 3 and x % 2:
                k.set(x, y, PAPER, 'white_terracotta')
    for x, y in ((46, 8), (46, 7), (45, 6), (46, 6), (47, 6), (44, 7), (48, 7), (43, 8), (49, 8), (45, 5), (46, 5), (47, 5), (45, 4), (47, 4), (45, 3), (47, 3), (44, 2), (48, 2)):
        k.set(x, y, PAPER, 'air').set(x, y, Z0, 'dark_oak_planks').set(x, y, Z0 - 1, 'stripped_birch_wood[axis=y]')
    k.disc(46, 1, 20, 2.6, 'light_blue_wool').disc(46, 1, 20, 1.4, 'white_wool')
    k.fill(43, 2, 13, 43, 4, 13, 'spruce_fence').set(43, 5, 13, 'red_wool')

    # upstairs: a nursery with a smaller one in it
    k.fill(20, 13, 11, 25, 14, 13, WHITE)
    for x in (21, 23, 25):
        k.set(x, 14, 14, 'birch_button[face=wall,facing=south]')
    for x in range(20, 26):
        top = 22 - abs(x - 22.5)
        for y in range(15, int(top) + 1):
            k.set(x, y, 11, CRIMSON if y > top - 1 else 'pink_wool')
            k.set(x, y, 12, CRIMSON if y > top - 1 else 'cherry_planks' if x in (20, 25) or y in (15, 18) else 'air')
    k.set(21, 16, 12, 'yellow_candle[candles=1,lit=true]').set(23, 16, 12, 'red_carpet').set(24, 16, 12, 'potted_dandelion').set(22, 19, 12, 'candle[candles=1,lit=true]').set(23, 19, 12, 'yellow_carpet')
    for r, colour in ((3.4, 'red'), (2.4, 'orange'), (1.4, 'white')):
        k.disc(24, 13, 19, r, colour + '_carpet')
    plush(k, 24, 13, 19, 'south', 'yellow')
    for dx, dz, colour in ((-4, -2, 'white'), (3, -4, 'light_gray'), (4, 1, 'red')):
        plush(k, 24 + dx, 13, 19 + dz, 'south', colour)
    k.fill(27, 13, 11, 29, 13, 15, 'birch_planks').fill(27, 14, 11, 29, 14, 15, 'white_wool').rail([(27, 11), (27, 15), (29, 15)], 15, 'birch_fence').rail([(27, 11), (29, 11)], 15, 'birch_fence')
    k.note(21, 13, 16, 'The Smaller One', 'There is a doll house in the doll house. We looked in. It has a rug in it and a bear on the rug.', 'There was somebody very small at the window. We looked behind us.', facing='east')

    # a bed one can hide under
    k.fill(33, 15, 10, 38, 15, 19, 'dark_oak_planks').fill(33, 16, 10, 38, 16, 19, 'white_wool').fill(34, 17, 10, 37, 17, 11, 'white_wool')
    for x in range(33, 39):
        for z in range(13, 20):
            k.set(x, 17, z, ('red_wool', 'light_blue_wool', 'yellow_wool')[(x + z) // 2 % 3] if (x // 2 + z // 2) % 2 else 'pink_wool')
    for x in (32, 39):
        for z in (10, 20):
            k.fill(x, 13, z, x, 21, z, 'stripped_dark_oak_wood[axis=y]')
        k.fill(x, 15, 10, x, 15, 20, 'dark_oak_planks')
    k.fill(32, 15, 20, 39, 16, 20, 'dark_oak_planks').fill(32, 21, 10, 39, 21, 20, 'pink_wool').fill(32, 20, 20, 39, 20, 20, 'white_wool')
    for x in range(32, 40):
        k.set(x, 20, 20, 'white_wool' if x % 2 else 'air')
    for z in range(11, 20):
        for x in (32, 39):
            k.set(x, 20, z, 'white_wool' if z % 2 else 'air')
    k.loot(35, 13, 11, 'south').set(33, 13, 11, 'barrel[facing=up]').set(33, 14, 11, 'candle[candles=2,lit=true]').set(37, 13, 12, 'red_carpet').set(37, 13, 13, 'red_carpet').set(36, 13, 12, 'red_carpet')

    # the bath
    k.fill(43, 14, 10, 49, 16, 13, 'white_concrete').fill(44, 16, 11, 48, 16, 12, 'light_blue_concrete').fill(43, 17, 10, 49, 17, 10, 'white_concrete_slab[type=bottom]')
    for x in (43, 49):
        for z in (10, 13):
            k.set(x, 13, z, BRASS)
    k.fill(49, 17, 11, 49, 18, 11, BRASS).set(48, 18, 11, BRASS).set(45, 17, 12, 'yellow_wool').set(45, 18, 12, 'orange_carpet')
    k.fill(43, 13, 20, 44, 14, 21, 'white_concrete').fill(43, 15, 20, 43, 17, 21, 'white_concrete').fill(44, 15, 20, 44, 15, 21, 'white_concrete_slab[type=bottom]')
    k.disc(47, F1, 18, 1.6, 'pink_wool')
    k.note(46, 13, 14, 'Bathroom', 'The bath is full. The water is paint.', 'Two of us found out, one after the other.', facing='south')

    # the camp under the roof
    k.fill(27, 32, 10, 42, 32, 17, 'spruce_planks')
    for x0, x1 in ((27, 33), (37, 42)):
        k.fill(x0, 32, 18, x1, 32, 18, 'stripped_spruce_wood[axis=x]').fill(x0, 33, 17, x1, 33, 17, 'spruce_fence')
    k.fill(35, F2 + 1, 17, 35, 32, 17, 'stripped_spruce_wood[axis=y]').ladder(35, 18, F2 + 1, 32, 'south').air(35, 33, 16, 35, 35, 18)
    k.loot(30, 33, 12, 'east').bed(39, 33, 12, 'north', 'purple').set(40, 33, 11, 'barrel[facing=up]').set(40, 34, 11, 'lantern')
    k.bed(24, F2 + 1, 13, 'west', 'yellow').bed(24, F2 + 1, 16, 'west', 'green').bed(24, F2 + 1, 19, 'west', 'red')
    k.set(23, F2 + 1, 14, 'barrel[facing=up]').set(23, F2 + 1, 18, 'barrel[facing=up]').set(23, F2 + 2, 18, 'candle[candles=2,lit=true]')
    k.table(29, F2 + 1, 13, 3, 2, 'spruce', ('lantern', 'cake'), None).crates(40, F2 + 1, 12, 7)
    k.loot(41, F2 + 1, 21, 'west')
    k.note(31, F2 + 1, 21, 'House Rules', 'The stairs are painted on. We found this out on the first night, in the dark, at speed.',
           'The door shuts. Last week it shut with someone on the porch. We think it is still shut and that the someone is fine. The someone does not think so.', facing='south')
    for y in (F1 - 2, F2 - 2):
        lights(k, 19, 50, y, Z1 - 1, 1)
    for a, b in (((23, 27, 24), (46, 27, 24)), ((29, 33, 23), (40, 33, 23)), ((23, 27, 11), (33, 31, 11))):
        festoon(k, a, b, 3, GLOW[0], 5)
    for x0, x1, y in ((23, 27, F1 - 2), (32, 38, F1 - 1), (44, 48, F1 - 2), (22, 27, F2 - 2), (36, 36, F2 - 1), (44, 48, F2 - 2)):      # a bulb in every ceiling, all on one wire
        for x in (x0, x1):
            for z in (13, 20):
                if k.empty(x, y, z):
                    hung(k, x, y, z, GLOW[0])

    # behind it: what it runs on and what it cost
    for x in range(24, 41):
        for z in range(0, 8):
            for y in range(1, 9):
                if math.hypot(y - 4, z - 3.4) <= 3.4:
                    k.set(x, y, z, BRASS if x > 35 else 'yellow_concrete' if x > 33 else 'light_gray_concrete' if x == 24 else 'black_concrete')
    k.fill(41, 3, 3, 41, 5, 4, 'light_gray_concrete')
    for pts, colour in ((((42, 4, 4), (44, 3, 5), (45, 8, 7), (45, 10, 7)), 'red_wool'), (((23, 4, 4), (21, 3, 5), (21, 8, 7), (21, 10, 7)), 'black_wool')):
        for q in smooth(pts, 6):
            k.set(*q, colour)
    k.note(20, 1, 3, 'Battery', 'The lights run off this. We do not know how much is in it.', 'When it stops we will have to be very quiet.', facing='north')
    for x in (23, 46):
        k.fill(x, 2, Z0 - 1, x, int(slope(x)) - 2, Z0 - 1, 'stripped_birch_wood[axis=y]')
    for x in (19, 27, 42, 50):                              # screws
        for y in (3, 13, 23):
            k.set(x, y, Z0 - 1, 'iron_trapdoor[facing=north,half=bottom,open=true]')
    for i, ch in enumerate('SOLD'):                         # a ticket on a string
        k.fill(40 - i * 4, 14, Z0 - 1, 44 - i * 4, 20, Z0 - 1, 'white_concrete')
    for i, ch in enumerate('SOLD'):
        glyph(k, 42 - i * 4, 15, Z0 - 1, 'north', ch, 'red_concrete')
    k.line((44, 21, Z0 - 1), (48, 26, Z0 - 1), 'white_wool')

    # the garden: a fence with the gate open, trees that stand on their own feet and buttons to step on
    for x in range(15, 56):
        if 31 <= x <= 38:
            continue
        k.set(x, 0, 47, 'cc:crayon_turf').set(x, 1, 47, ICING if x % 2 else 'pale_oak_fence').set(x, 2, 47, ICING)
        if x % 2:
            k.set(x, 3, 47, 'pale_oak_slab[type=bottom]')
    for x in (30, 39):
        k.fill(x, 0, 47, x, 4, 47, ICING).set(x, 5, 47, 'lantern')
    for x, z, h in ((9, 36, 13), (66, 28, 11), (9, 11, 10)):
        k.disc(x, 1, z, 2.2, RED).fill(x, 2, z, x, 3, z, 'stripped_oak_wood[axis=y]')
        for j in range(h - 3):
            k.disc(x, 4 + j, z, 3.6 * (1 - j / (h - 2)) + 0.3, {'green_wool': 4, 'lime_wool': 1})
    for x, z, colour in ((34, 51, 'red'), (36, 45, 'yellow'), (33, 40, 'light_blue'), (36, 35, 'white'), (34, 30, 'pink'), (73, 40, 'orange'), (68, 38, 'purple')):
        button(k, x, 0, z, 2, colour + '_concrete')
    scribble(k, oval(38, 27, 39, 27.5, 2.6), 9)
    finish(k)


# 4. The Playroom Rug, where the Favourite sits

def ell(c, r):
    """An egg. c is its middle and r its three half widths."""
    return lambda p: (math.sqrt(sum(((v - m) / w) ** 2 for v, m, w in zip(p, c, r))) - 1) * min(r)


def rod_(a, b, ra, rb=None):
    """A limb from a to b."""
    return lambda p: capsule(p, a, b, ra, ra if rb is None else rb)


def slab_(c, h, q=0.0):
    """A block with half widths h and corners rounded by q."""
    def far(p):
        d = [abs(v - m) - w + q for v, m, w in zip(p, c, h)]
        return math.sqrt(sum(max(v, 0) ** 2 for v in d)) + min(max(d), 0) - q
    return far


def both(make):
    """The same thing left and right."""
    return [make(-1), make(1)]


class Toy:
    """Something sewn or screwed together, that stands turned by any angle. a runs to its right, y up and b ahead. parts are (shape, colour) and the nearest part gives the colour."""

    def __init__(self, k, cx, cz, turn, parts, blend=1.0, stuff='white_wool', reach=15, high=34):
        self.k, self.cx, self.cz = k, cx, cz
        t = math.radians(turn)
        self.f, self.r = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))
        self.cells = set()
        for x in range(math.floor(cx - reach), math.ceil(cx + reach) + 1):
            for z in range(math.floor(cz - reach), math.ceil(cz + reach) + 1):
                if not (0 <= x < k.size[0] and 0 <= z < k.size[2]):
                    continue
                dx, dz = x - cx, z - cz
                a, b = dx * self.r[0] + dz * self.r[1], dx * self.f[0] + dz * self.f[1]
                for y in range(1, min(high, k.size[1] - 1)):
                    best, near, colour = 99.0, 99.0, None
                    for shape, paint in parts:
                        d = shape((a, y, b))
                        near = melt(near, d, blend) if blend else min(near, d)
                        if d < best:
                            best, colour = d, paint
                    if near <= 0:
                        if callable(colour):
                            colour = colour(a, y, b)
                        k.set(x, y, z, stuff if near < -1.9 else colour)
                        self.cells.add((x, y, z))

    def at(self, a, y, b):
        return round(self.cx + a * self.r[0] + b * self.f[0]), round(y), round(self.cz + a * self.r[1] + b * self.f[1])

    def dot(self, a, y, colour, size=0.0, out=0, start=15.0):
        """Paints the first cell that somebody in front would see at (a, y). out lays it on top."""
        n = math.ceil(size)
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                if math.hypot(i, j) > size + 0.2:
                    continue
                b = start
                while b > -15 and self.at(a + i, y + j, b) not in self.cells:
                    b -= 0.4
                if b > -15:
                    self.k.set(*self.at(a + i, y + j, b + out), colour)
        return self

    def line(self, points, colour):
        for (a0, y0), (a1, y1) in zip(points, points[1:]):
            n = int(max(abs(a1 - a0), abs(y1 - y0)) * 1.5) + 1
            for i in range(n + 1):
                self.dot(a0 + (a1 - a0) * i / n, y0 + (y1 - y0) * i / n, colour)
        return self

    def patch(self, a, y, w, h, colour='yellow_wool', thread='brown_wool'):
        """A square of somebody else's cloth with stitches round it."""
        for i in range(w):
            for j in range(h):
                self.dot(a + i, y + j, colour)
        for i in range(-1, w + 1, 2):
            self.dot(a + i, y - 1, thread).dot(a + i, y + h, thread)
        return self


def seated(body, limbs, soles, belly=None):
    """The shape everything stuffed takes when it is sat down."""
    out = [(ell((0, 7, 0), (6.2, 7.0, 5.4)), body), (ell((0, 6.4, 3.0), (4.2, 5.0, 3.0)), belly or body)]
    out += both(lambda s: (rod_((s * 3.2, 2.6, 2), (s * 5, 2.6, 7.6), 2.6, 2.3), limbs))
    out += both(lambda s: (ell((s * 5.2, 3.0, 8.9), (2.4, 3.2, 1.7)), soles))
    return out


def playroom_rug(c):
    """The corner of a room, copied as far as somebody could remember it. Six mended toys sit round a rag rug and look at the one in the middle."""
    k = Potter(c.build('nursery_playroom_rug', (106, 66, 104), 'the corner of the playroom. Six mended toys sit round the rug and every one of them has a yellow patch. It is his cloth: he was won at a fair and he has given away most of himself. '
                       'The way down is in the mouse hole behind him'), grain=(3.0, 2.4))
    CX, CZ, R = 53, 54, 28
    WALL = 14                                               # the paper of the north wall, the west wall lies at 9

    # the walls stop where nobody could remember the rest
    def tall(t, north=True):
        """How high the wall still is t blocks from the corner."""
        gone = 0.06 * t + 0.4 * max(0, t - 87) ** 2 if north else 0.0052 * t * t
        return 50 - gone + 2.4 * math.sin(t * 0.55) + 1.6 * math.sin(t * 1.7 + 1)

    def paper(t, y):
        if y > 41:
            return 'white_concrete'
        if y in (40, 41):
            return WHITE
        if (t * 7 + y * 5) % 61 == 0 or (t + y * 9) % 73 == 0:
            return 'yellow_concrete'
        return 'white_wool' if t % 9 in (0, 1) else 'light_blue_wool'
    for t in range(0, 97):
        x = 7 + t
        top = tall(t)
        for y in range(1, int(top) + 1):
            k.set(x, y, WALL, paper(t, y))
            if y < top - 2 - 2 * math.sin(t * 0.9):
                k.set(x, y, WALL - 1, 'spruce_planks' if y % 3 else 'dark_oak_planks')
        for y in range(1, int(top + 3 + 2 * math.sin(t * 2.1)) + 1):      # the outside is what is left of the inside: studs and laths
            if t % 8 in (3, 4):
                k.set(x, y, 5, 'stripped_spruce_wood[axis=y]')
            elif y % 4 == 1 and (t * 13 + y * 7) % 17 > 2 and y < top:
                k.set(x, y, 5, 'spruce_planks')
            elif y < 4 or (t * 5 + y * 3) % 29 == 0 and y < top - 6:
                k.set(x, y, 5, 'white_terracotta')
        k.set(x, 0, WALL, 'oak_planks')
        for z in range(5, WALL):
            k.set(x, 0, z, BOARD)
        if t % 24 == 3:
            for y in range(12, int(top) - 6, 13):
                k.fill(x, y, 6, x, y, WALL - 2, 'stripped_spruce_wood[axis=z]')
        for y in range(1, 12):                              # skirting
            k.set(x, y, WALL + 1, ICING)
        k.set(x, 12, WALL + 1, 'pale_oak_slab[type=bottom]').set(x, 10, WALL + 2, 'pale_oak_stairs[facing=north]').set(x, 9, WALL + 2, 'pale_oak_slab[type=top]').set(x, 1, WALL + 2, ICING).set(x, 2, WALL + 2, 'pale_oak_slab[type=bottom]').set(x, 0, WALL + 2, BOARD).set(x, 0, WALL + 1, BOARD)
        if y < top and top > 41:
            k.set(x, 41, WALL + 1, ICING).set(x, 42, WALL + 1, 'pale_oak_slab[type=bottom]')
    for t in range(1, 78):
        z = WALL + t
        top = tall(t + 4, False)
        for y in range(1, int(top) + 1):
            pane = 24 <= z <= 45 and 16 <= y <= 37
            if not pane:
                k.set(9, y, z, paper(t + 3, y))
                if y < top - 2 - 2 * math.sin(t * 0.9):
                    k.set(8, y, z, 'spruce_planks' if y % 3 else 'dark_oak_planks')
                if t % 8 in (3, 4):
                    k.set(7, y, z, 'stripped_spruce_wood[axis=y]')
        for y in range(1, 12):
            k.set(10, y, z, ICING)
        k.set(10, 12, z, 'pale_oak_slab[type=bottom]').set(11, 10, z, 'pale_oak_stairs[facing=west]').set(11, 9, z, 'pale_oak_slab[type=top]').set(11, 1, z, ICING).set(11, 2, z, 'pale_oak_slab[type=bottom]')
        for x in range(7, 12):
            k.set(x, 0, z, BOARD)
        if top > 41:
            k.set(10, 41, z, ICING).set(10, 42, z, 'pale_oak_slab[type=bottom]')
    k.fill(7, 0, 5, 9, 0, WALL + 1, BOARD)
    for y in range(1, 52):                                  # the corner post
        k.set(8, y, WALL - 1, 'stripped_spruce_wood[axis=y]').set(9, y, WALL, 'white_wool' if 12 < y < 40 else 'white_concrete')

    # a window with the moon in it, which is a night light
    for z in range(23, 47):
        for y in range(15, 39):
            rim = z in (23, 46) or y in (15, 38)
            bar = z in (34, 35) or y in (26, 27)
            k.set(9, y, z, ICING if rim or bar else 'blue_stained_glass' if math.hypot(z - 40, y - 33) > 3.4 else 'pearlescent_froglight[axis=x]')
            if rim:
                k.set(10, y, z, ICING)
            elif bar:
                k.set(8, y, z, ICING)
            else:
                k.set(8, y, z, 'air')
    k.fill(10, 14, 21, 12, 14, 48, ICING)
    for z in range(17, 53):                                 # curtains on a brass rail
        k.set(11, 40, z, BRASS)
        gap = abs(z - 34.5)
        if gap > 9:
            wave = round(1.1 * math.sin(z * 1.25))
            for y in range(13, 40):
                k.set(11 + (wave > 0), y, z, 'red_wool' if (y + z) % 7 else 'orange_wool')
    for z in (17, 52):
        k.ball(11, 40, z, 1.3, BRASS)

    # the picture of the day he was won
    px, py, pw, ph = 40, 17, 27, 21
    for u in range(-1, pw + 1):
        for v in range(-1, ph + 1):
            x, y = px + u, py + v
            edge = u in (-1, pw) or v in (-1, ph)
            if edge or u in (0, pw - 1) or v in (0, ph - 1):
                k.set(x, y, WALL + 1, BRASS if not edge else 'yellow_concrete')
                if edge:
                    k.set(x, y, WALL + 2, BRASS)
                continue
            sky = 'light_blue_concrete' if v > 7 else 'lime_concrete' if v > 3 else 'green_concrete'
            k.set(x, y, WALL + 1, sky)
            tent = 3 <= u <= 12 and 5 <= v <= 11 or v > 11 and abs(u - 7.5) < 7 - (v - 11) * 1.1
            if tent:
                k.set(x, y, WALL + 1, 'red_concrete' if (u // 2) % 2 else 'white_concrete')
            if 6 <= u <= 9 and 4 <= v <= 8:
                k.set(x, y, WALL + 1, 'brown_concrete')
    for (u, v), colour in {(7, 19): 'yellow_concrete', (8, 19): 'yellow_concrete'}.items():
        k.set(px + u, py + v, WALL + 1, colour)
    for u in range(pw):
        for v in range(ph):
            head, body = math.hypot(u - 19, v - 11.4), math.hypot((u - 19) / 3.6, (v - 5.8) / 4.2)
            ears = min(math.hypot(u - 16.4, v - 14.2), math.hypot(u - 21.6, v - 14.2))
            if head < 3.3 or body < 1 or ears < 1.5:
                k.set(px + u, py + v, WALL + 1, 'orange_concrete' if ears < 0.8 or math.hypot(u - 19, v - 5.4) < 1.8 else 'yellow_concrete')
    for u, v, colour in ((18, 12, 'black_concrete'), (20, 12, 'black_concrete'), (19, 11, 'brown_concrete'), (19, 10, 'red_concrete'),
                         (14, 2, 'blue_concrete'), (14, 3, 'blue_concrete'), (14, 4, 'red_concrete'), (14, 5, 'red_concrete'), (15, 5, 'white_terracotta'), (13, 4, 'red_concrete'), (14, 6, 'white_terracotta'), (14, 7, 'brown_concrete'), (13, 6, 'brown_concrete')):
        k.set(px + u, py + v, WALL + 1, colour)             # and the one who could just reach his paw

    # a lady in an oval frame. Her eyes are holes
    ox, oy = 86, 27
    for u in range(-9, 10):
        for v in range(-12, 13):
            f = math.hypot(u / 8.6, v / 11.6)
            if f > 1:
                continue
            x, y = ox + u, oy + v
            hair, face, dress = math.hypot(u / 4.9, (v - 3) / 5.6), math.hypot(u / 3.3, (v - 2) / 4.2), v < -4 and abs(u) < 3 - (v + 4) * 0.9
            colour = BRASS if f > 0.86 else 'white_terracotta' if face < 1 else 'gray_wool' if hair < 1 else 'purple_wool' if dress else 'green_terracotta'
            k.set(x, y, WALL + 1, colour)
            if f > 0.86:
                k.set(x, y, WALL + 2, BRASS)
    for u, v, colour in ((-1, -1, 'red_terracotta'), (0, -1, 'red_terracotta'), (1, -1, 'red_terracotta'), (0, 1, 'pink_terracotta'), (0, -6, 'yellow_concrete'), (-1, -5, 'white_concrete'), (1, -5, 'white_concrete')):
        k.set(ox + u, oy + v, WALL + 1, colour)
    for u in (-2, 2):
        k.fill(ox + u, oy + 2, WALL + 1, ox + u, oy + 3, WALL + 1, 'air')
        k.set(ox + u, oy + 5, WALL + 1, 'gray_wool')

    # the mouse hole, and whose it was
    for x in range(CX - 8, CX + 9):
        for y in range(1, 12):
            f = math.hypot((x - CX) / 6.4, max(0, y - 4) / 6.4)
            if f <= 1:
                k.air(x, y, WALL - 2, x, y, WALL + 3)
            elif f < 1.25 and y < 12:
                k.set(x, y, WALL + 1, {'pale_oak_planks': 3, 'spruce_planks': 2})      # gnawed
    k.fill(CX - 10, 1, 6, CX + 11, 11, WALL - 2, 'air')
    k.fill(CX - 11, 1, 6, CX - 11, 12, WALL - 2, 'spruce_planks').fill(CX + 12, 1, 6, CX + 12, 12, WALL - 2, 'spruce_planks').fill(CX - 11, 12, 6, CX + 12, 12, WALL - 2, 'spruce_planks').fill(CX - 11, 1, 5, CX + 12, 12, 5, {'spruce_planks': 4, 'white_terracotta': 1})
    k.disc(CX, 0, 10, 4.2, 'red_wool').disc(CX, 0, 10, 2.4, 'cc:rug_weave')
    k.fill(CX - 10, 1, 7, CX - 7, 1, 7, 'stripped_birch_wood[axis=x]').bed(CX - 9, 1, 8, 'west', 'red').set(CX - 8, 1, 9, 'barrel[facing=up]').set(CX - 8, 2, 9, 'candle[candles=3,lit=true]')
    for u in range(3):                                      # a stamp, for a picture
        for v in range(4):
            k.set(CX - 9 + u, 5 + v, 6, 'white_concrete' if u in (0, 2) or v in (0, 3) else 'blue_concrete')
    k.set(CX + 9, 1, 8, 'stripped_birch_wood[axis=y]').set(CX + 9, 2, 8, 'birch_slab[type=bottom]').set(CX + 9, 1, 10, 'birch_stairs[facing=south]')
    k.loot(CX + 10, 1, 11, 'west')
    for x in (CX - 7, CX + 8):
        hung(k, x, 9, 10, LAMP)
    # The way up, between two studs, and along a pipe to behind the eyes.
    k.air(CX + 12, 1, 7, CX + 12, 3, 9)
    k.fill(CX + 13, 1, 6, CX + 24, 11, WALL - 2, 'air')
    for y, x0, x1 in ((12, CX + 13, 103), (23, CX + 18, 100)):
        k.fill(x0, y, 7, x1, y, 11, 'spruce_planks')
        for x in range(x0, x1 + 1):
            if x % 4 == 0:
                k.set(x, y, 7, 'stripped_spruce_wood[axis=z]').set(x, y, 11, 'stripped_spruce_wood[axis=z]')
    k.fill(CX + 16, 1, 12, CX + 16, 13, 12, 'stripped_spruce_wood[axis=y]').ladder(CX + 16, 11, 1, 12, 'north').air(CX + 16, 13, 10, CX + 16, 16, 11)
    k.fill(82, 13, 12, 82, 24, 12, 'stripped_spruce_wood[axis=y]').ladder(82, 11, 13, 23, 'north').air(82, 24, 10, 82, 27, 11)
    k.air(ox - 3, 28, 10, ox + 3, 32, WALL).fill(ox - 3, 24, 11, ox + 3, 27, WALL, 'birch_planks').fill(ox - 3, 28, 13, ox + 3, 28, WALL, 'birch_slab[type=bottom]')
    k.flight(ox + 7, 24, 12, 'west', 4, 2, 'birch_stairs', under='birch_planks')
    k.rail([(CX + 14, 7), (103, 7)], 13, 'spruce_fence').rail([(CX + 18, 7), (100, 7)], 24, 'spruce_fence')
    k.loot(96, 24, 9, 'west').bed(92, 24, 8, 'east', 'blue').set(94, 24, 10, 'barrel[facing=up]').set(94, 25, 10, 'lantern')
    k.note(90, 24, 10, 'Behind Her Eyes', 'You can see the whole rug from here. He looks up about once an hour.', 'He has never looked at the picture. We would like to keep it that way. Do not blink. She does not.', facing='north')
    for x, y in ((72, 16), (84, 16), (96, 16), (88, 29), (98, 27), (70, 9), (76, 27)):
        k.set(x, y, 8, 'stripped_spruce_wood[axis=z]').set(x, y - 1, 8, LAMP)
        for z in (6, 7):
            k.soft(x, y, z, 'stripped_spruce_wood[axis=z]')
    # A second way in, where a pipe came through the wall.
    k.air(CX + 21, 1, 4, CX + 23, 3, 6).fill(CX + 20, 1, 4, CX + 20, 4, 5, 'waxed_copper_block').fill(CX + 24, 1, 4, CX + 24, 4, 5, 'waxed_copper_block').fill(CX + 20, 4, 4, CX + 24, 4, 5, 'waxed_copper_block').fill(CX + 20, 0, 3, CX + 24, 0, 5, BOARD)

    # the lamp somebody left on
    lx, lz = 24, 24
    for y, r in ((1, 7.4), (2, 6.6), (3, 3.0), (4, 2.0)):
        k.disc(lx, y, lz, r, RED if y < 3 else BRASS)
    k.fill(lx, 5, lz, lx, 57, lz, BRASS)
    for y in (12, 22, 32):
        k.ball(lx, y, lz, 1.6, GOLD)
    for j in range(17):
        r = 13.4 - j * 0.36
        k.disc(lx, 40 + j, lz, r, 'white_wool' if j in (0, 16) else 'yellow_wool' if j % 5 else 'orange_wool', inner=r - 1.5)
    for x in range(lx - 14, lx + 15):
        for z in range(lz - 14, lz + 15):
            r = math.hypot(x - lx, z - lz)
            if 12.4 < r < 13.7:
                k.set(x, 39, z, 'white_wool' if (x + z) % 2 else 'air')
    for a in range(0, 360, 45):
        q = math.radians(a)
        k.line((lx, 47, lz), (lx + 9 * math.cos(q), 45, lz + 9 * math.sin(q)), BRASS).ball(lx + 9 * math.cos(q), 43, lz + 9 * math.sin(q), 1.5, 'ochre_froglight[axis=y]')
    k.ball(lx, 58, lz, 1.6, BRASS)
    k.fill(lx + 5, 30, lz + 2, lx + 5, 42, lz + 2, 'iron_chain[axis=y]').ball(lx + 5, 29, lz + 2, 1.2, 'red_concrete')

    # the rug: rags plaited into one long rope and wound up
    ropes = (('yellow_wool', 'orange_wool'), ('red_wool', 'red_wool'), ('white_wool', 'light_gray_wool'), ('blue_wool', 'light_blue_wool'), ('orange_wool', 'yellow_wool'), ('white_wool', 'light_gray_wool'), ('green_wool', 'lime_wool'), ('red_wool', 'pink_wool'),
             ('white_wool', 'light_gray_wool'), ('purple_wool', 'magenta_wool'), ('yellow_wool', 'orange_wool'), ('white_wool', 'light_gray_wool'), ('blue_wool', 'light_blue_wool'), ('red_wool', 'orange_wool'), ('white_wool', 'light_gray_wool'))
    for x in range(CX - R - 3, CX + R + 4):
        for z in range(CZ - R - 3, CZ + R + 4):
            r, a = math.hypot(x - CX, z - CZ), math.atan2(z - CZ, x - CX)
            if r <= R + 0.6:
                turn = r + a / TAU * 2
                i = int(turn // 2)
                k.set(x, 0, z, ropes[i % len(ropes)][int((a * max(r, 1) * 0.5 + i) % 4 < 1)])
            elif r <= R + 2 and int(a / TAU * 96) % 2:
                k.set(x, 0, z, 'white_wool')
    for r, n in ((0, 1), (9, 6), (18, 12), (26.6, 18)):      # beads with a light in them, so the hand leaves the rug alone
        for i in range(n):
            a = TAU * (i + 0.5) / n
            k.set(CX + r * math.cos(a), 0, CZ + r * math.sin(a), GLOW[0])
    for x in range(12, 98):                                 # boards under the rest of the room
        for z in range(WALL + 3, 90):
            f = math.hypot((x - 12) / 62, (z - WALL) / 56) + 0.05 * math.sin(x * 0.4 + z * 0.3)
            if f < 1 and k.empty(x, 0, z):
                k.set(x, 0, z, 'cc:floorboard' if (z // 4 * 11 + x) % 23 else 'oak_planks')

    # the guests
    def seat(turn, r=39):
        q = math.radians(turn)
        return k, CX + r * math.cos(q), CZ + r * math.sin(q), turn + 180
    # A cat made of two odd socks.
    stripe = lambda a, y, b: 'red_wool' if int(y + 40) // 2 % 2 else 'white_wool'
    legs = lambda a, y, b: 'cyan_wool' if int(abs(b) + 40) // 2 % 2 else 'light_gray_wool'
    cat = seated(stripe, legs, 'cyan_wool', stripe)
    cat += [(ell((0, 17.6, 0.8), (6.0, 4.9, 4.6)), 'red_wool'), (ell((0, 16.2, 4.4), (2.6, 1.9, 1.6)), 'white_wool')]
    cat += both(lambda s: (rod_((s * 4.2, 20.6, 0), (s * 5.4, 25.4, 0), 2.2, 0.5), 'red_wool'))
    cat += both(lambda s: (rod_((s * 5.4, 11.4, 0.5), (s * 7.2, 5, 4.5), 1.9, 1.8), legs))
    cat += [(rod_((-3, 2.4, -4), (-9, 2.4, -6), 1.6), stripe), (rod_((-9, 2.4, -6), (-11, 10, -5), 1.6, 1.3), stripe)]
    t = Toy(*seat(152), cat)
    t.dot(-2.6, 18.6, 'black_concrete', 1).dot(2.6, 18.6, 'white_concrete', 1).dot(2.6, 18.6, 'blue_concrete').dot(0, 17, 'pink_concrete').line([(-2, 15.4), (0, 16), (2, 15.4)], 'black_wool').patch(-1, 6, 4, 4)
    for s in (-1, 1):
        for q in (16, 17.4):
            t.k.line(t.at(s * 3, q - 0.4, 5.4), t.at(s * 8, q + 0.4, 5), 'black_wool')
    # A robot. Its spring ran down with one arm up.
    tin = {'light_gray_concrete': 5, 'light_gray_terracotta': 1}
    robot = [(slab_((0, 8.5, 0), (5.6, 5.5, 4.4), 0.6), 'cyan_concrete'), (slab_((0, 18.4, 0.4), (4.6, 3.5, 3.9), 0.4), tin), (rod_((0, 13, 0), (0, 16, 0), 2.0), 'gray_concrete')]
    robot += both(lambda s: (slab_((s * 3, 2, 0.6), (1.9, 2.4, 2.8), 0.2), tin)) + both(lambda s: (slab_((s * 3.2, 1.2, 2.6), (2.3, 1.2, 4.4), 0.2), 'red_concrete'))
    robot += [(rod_((-6.6, 12, 0), (-8, 19, 2.5), 1.6), tin), (ell((-8.2, 21.2, 3.2), (2.3, 2.2, 2.3)), 'red_concrete'), (rod_((6.6, 12, 0), (8, 5.6, 1.5), 1.6), tin), (ell((8.2, 4, 1.8), (2.2, 2.2, 2.2)), 'red_concrete')]
    robot += both(lambda s: (rod_((s * 4.4, 18.6, 0), (s * 6.2, 18.6, 0), 1.3), 'red_concrete')) + [(rod_((0, 21, 0), (0, 26, 0), 0.7), 'gray_concrete'), (ell((0, 27, 0), (1.6, 1.6, 1.6)), 'ochre_froglight[axis=y]')]
    robot += [(rod_((0, 9, -4), (0, 9, -8), 0.8), BRASS), (ell((-2.4, 9, -9), (2.4, 2.4, 0.9)), BRASS), (ell((2.4, 9, -9), (2.4, 2.4, 0.9)), BRASS)]
    t = Toy(*seat(118), robot, 0.0, 'smooth_stone')
    for s in (-1, 1):
        t.dot(s * 2, 19.4, 'yellow_concrete', 1).dot(s * 2, 19.4, 'black_concrete')
    t.line([(-2.4, 16.4), (2.4, 16.4)], 'black_concrete')
    for q in range(-2, 3):
        t.dot(q, 16.4, 'white_concrete' if q % 2 else 'black_concrete')
    for u in range(-3, 4):
        for v in range(3):
            t.dot(u, 8 + v, 'white_concrete' if v == 1 else 'gray_concrete')
    t.dot(-2, 9, 'red_concrete').dot(0, 9, 'yellow_concrete').dot(2, 9, 'lime_concrete').patch(1, 4, 3, 3, thread='gray_concrete')
    # A rag doll with wool for hair.
    dots = lambda a, y, b: 'white_wool' if (int(a * 1.0 + 40) % 4 == 0 and int(y) % 4 == 0) else 'blue_wool'
    hose = lambda a, y, b: 'white_wool' if int(b + 40) // 2 % 2 else 'red_wool'
    doll = [(ell((0, 8.4, 0), (4.6, 6.6, 4.0)), dots), (rod_((0, 6, 0.6), (0, 2.6, 1.8), 5.4, 7.6), dots), (ell((0, 18.2, 0.8), (5.0, 4.9, 4.5)), 'white_terracotta'), (ell((0, 13.2, 0.6), (3.8, 0.9, 3.4)), 'white_wool')]
    doll += both(lambda s: (rod_((s * 2.8, 2.4, 4), (s * 4.2, 2.4, 8), 1.9), hose)) + both(lambda s: (ell((s * 4.4, 2.8, 9), (2.0, 2.8, 1.7)), 'black_wool'))
    doll += both(lambda s: (rod_((s * 4.6, 12, 0.4), (s * 7.6, 5.4, 4), 1.7), dots)) + both(lambda s: (ell((s * 7.9, 4.4, 4.6), (1.9, 1.9, 1.9)), 'white_terracotta'))
    doll += [(ell((0, 19.6, -1.2), (5.6, 5.2, 4.6)), 'orange_wool'), (ell((0, 22.6, 1.4), (4.4, 1.8, 3.4)), 'orange_wool')]
    doll += both(lambda s: (rod_((s * 5, 20, 0), (s * 7.4, 13.4, 1), 1.9, 1.6), 'orange_wool')) + both(lambda s: (ell((s * 5.6, 21, 0), (1.5, 1.5, 1.5)), 'red_wool'))
    t = Toy(*seat(62), doll, 0.6)
    t.dot(-2, 18.6, 'black_concrete', 1).dot(2, 18.6, 'black_concrete').dot(-3, 16.6, 'pink_wool').dot(3, 16.6, 'pink_wool').line([(-2, 16), (0, 15.2), (2, 16)], 'red_wool').dot(0, 17.2, 'orange_wool').patch(-3, 6, 4, 3)
    # A duck on wheels. The string is still tied to it.
    wood = {'yellow_concrete': 6, 'yellow_terracotta': 1}
    duck = [(ell((0, 9.2, -1), (5.4, 4.9, 8.4)), wood), (ell((0, 12, -9), (2.6, 2.4, 3.2)), wood), (rod_((0, 12, 4), (0, 17, 5.4), 3.0, 2.8), wood), (ell((0, 19.6, 5.8), (4.3, 4.1, 4.4)), wood), (ell((0, 18.4, 11), (2.6, 1.0, 3.0)), 'orange_concrete'),
            (ell((0, 13.8, 4.6), (3.5, 1.0, 3.5)), 'red_concrete'), (slab_((0, 3.6, -0.6), (3.6, 0.9, 9.4)), 'mangrove_planks'), (rod_((0, 4, 0), (0, 6, 0), 1.4), 'mangrove_planks')]
    duck += both(lambda s: (ell((s * 5.0, 9.8, -1.6), (1.6, 3.2, 5.2)), 'orange_wool'))
    t = Toy(*seat(28, 41), duck, 0.0, 'birch_planks')
    for s in (-1, 1):
        for b in (-7, 5.6):
            for q in range(-4, 5):
                for v in range(-4, 5):
                    r = math.hypot(q, v)
                    if r <= 3.4:
                        x, y, z = t.at(s * 4.8, 4 + v, b + q)
                        k.set(x, y, z, 'white_concrete' if r < 0.8 else 'red_concrete' if r < 2.6 else 'blue_concrete')
        t.k.set(*t.at(s * 3.6, 20.6, 8.6), 'black_concrete').set(*t.at(s * 3.6, 21.4, 8.6), 'white_concrete')
    t.patch(-1, 8, 3, 3)
    for q in smooth([t.at(0, 4, 9.4), t.at(2, 1.6, 10), t.at(7, 1, 7.6), t.at(10, 1, 2), t.at(13, 1, -2)], 10):
        k.soft(*q, 'white_wool')
    # Something with spikes that somebody knitted without a pattern.
    knit = lambda a, y, b: 'lime_wool' if int(y + b * 0.3 + 40) % 5 == 0 else 'green_wool'
    dino = seated(knit, knit, 'orange_wool', 'yellow_terracotta')
    dino += [(rod_((0, 12, 0), (0, 18, 1.6), 3.8, 3.4), knit), (ell((0, 20.4, 2.6), (4.2, 3.7, 4.2)), knit), (ell((0, 19, 7.2), (3.2, 2.5, 3.6)), knit)]
    dino += both(lambda s: (rod_((s * 5, 11, 2), (s * 5.6, 8.4, 5.4), 1.4, 1.2), knit))
    dino += [(rod_((0, 3.6, -4), (-3, 2.6, -9), 3.2, 2.4), knit), (rod_((-3, 2.6, -9), (-9, 2, -12), 2.4, 1.2), knit)]
    for y, b, r in ((25, 0.6, 1.4), (22.4, -1.8, 1.7), (18.6, -2.8, 1.9), (14.4, -4.4, 2.1), (9.6, -5.8, 2.1), (5.6, -7.2, 1.8)):
        dino.append((ell((0, y, b), (0.9, r, r)), 'orange_wool'))
    t = Toy(*seat(1), dino, 0.8)
    for s in (-1, 1):
        t.dot(s * 2.4, 22, 'white_concrete', 1).dot(s * 2.4, 22, 'black_concrete').dot(s * 1.2, 20, 'black_wool')
    t.line([(-2.6, 17.6), (0, 17), (2.6, 17.6)], 'black_wool').patch(-2, 4, 4, 4)
    # A monkey who used to clap.
    fur = {'brown_wool': 6, 'brown_terracotta': 1}
    ape = seated('red_wool', fur, 'white_terracotta', 'red_wool')
    ape += [(ell((0, 17.6, 0.4), (5.0, 4.8, 4.5)), fur), (ell((0, 16, 3.8), (3.7, 2.9, 2.2)), 'white_terracotta'), (ell((0, 13, 0.6), (3.6, 0.9, 3.4)), 'yellow_wool')]
    ape += both(lambda s: (ell((s * 5.6, 17.8, 0), (1.9, 2.4, 1.3)), 'white_terracotta'))
    ape += both(lambda s: (rod_((s * 5.4, 11, 0.8), (s * 8, 10, 3.4), 1.9, 1.7), 'red_wool')) + both(lambda s: (ell((s * 7.4, 10, 5.4), (1.8, 1.8, 1.8)), fur))
    ape += [(rod_((0, 21.8, 0), (0, 24.6, -0.6), 2.4, 2.4), 'red_wool'), (ell((0, 26.4, -0.8), (1.2, 1.2, 1.2)), 'yellow_wool')]
    t = Toy(*seat(331), ape, 0.6)
    for s in (-1, 1):
        for q in range(-5, 6):
            for v in range(-5, 6):
                if math.hypot(q, v) <= 4.2:
                    k.set(*t.at(s * (5.0 + 0.16 * q), 10.2 + v, 6.6 + q), BRASS if math.hypot(q, v) > 1.4 else 'yellow_concrete')
        t.dot(s * 1.8, 18.6, 'white_concrete', 1).dot(s * 1.8, 18.6, 'black_concrete')
    t.line([(-2.4, 15), (0, 14.4), (2.4, 15)], 'red_concrete').patch(-1, 4, 3, 3)

    # four blocks somebody laid in a row, and the crayon that drew the lawn
    for x, z, ch, colour in ((23, 94, 'S', 'red_concrete'), (33, 96, 'T', 'blue_concrete'), (64, 96, 'A', 'orange_concrete'), (74, 94, 'Y', 'lime_concrete')):
        cube(k, x, 1, z, 7, colour, ch, ('south', 'north'))
    for i in range(27):
        x, z = 90 - i * 0.62, 77 + i * 0.75
        k.ball(x, 2.6, z, 2.4 if i < 21 else 2.4 - (i - 20) * 0.34, 'black_wool' if i in (3, 4, 17, 18) else 'green_wool' if i < 21 else 'green_concrete')
    k.loot(92, 1, 82, 'west')
    k.note(41, 1, 88, 'Patches', 'Every one of them has a yellow patch. It is all the same cloth.', 'We found out where it was cut from. He was sitting in the middle.', facing='south')
    k.note(CX + 9, 1, WALL + 6, 'Last Entry', 'It does not mean harm. That is the part we cannot get past. It holds on because it was held on to. It has been mended so many times that none of it is the first of it.',
           'If you go through the hole, go quietly. It is only trying to keep what it has left. It would like to keep you too. It will say so with both arms.', facing='south')
    k.note(CX - 9, 1, WALL + 6, 'The Picture', 'Won at a fair on the third try by a father who said the rings were bent. They were.', 'He was the biggest prize they had. Nobody asked how he would get home. He sat in the front.', facing='south')
    k.stand(CX + 30, 1, 30, 135, 'windup_guard').stand(CX - 25, 1, 84, 315, 'windup_guard')
    k.path([(CX, 103), (CX - 0.5, 92), (CX, 84)], 5, 'cc:rug_weave', 0)
    scribble(k, oval(53, 54, 53, 51, 3.0), 12)
    k.lair((CX, 1, CZ), (CX, 1, 9))
    finish(k)


# 5. The Rocking Horse

def rocking_horse(c):
    """A dapple grey on red rockers. Steps are cut in one of its legs and there is a camp in its belly."""
    k = Potter(c.build('nursery_rocking_horse', (78, 64, 42), 'they came into the nursery hiding in it and thought they would be carried in with the toys. Nobody carried them in. Somebody cut steps in the leg, the camp is in the belly '
                       'and one can look out through the eyes'), grain=(2.8, 2.2))
    CX, CZ, BY, WIDE = 37, 20, 29, 11                       # middle, the height of the belly and how far the rockers stand out

    def top(x):
        return 1.5 + (x - CX) ** 2 / 114

    # the rockers. The middle has sunk into the lawn
    for x in range(CX - 33, CX + 34):
        t = top(x)
        for s in (-1, 1):
            for w in (-1, 0, 1):
                z = CZ + s * WIDE + w
                full = int(t)
                k.fill(x, max(0, full - 3), z, x, full - 1, z, RED)
                if t - full >= 0.5:
                    k.set(x, full, z, 'mangrove_slab[type=bottom]')
                if w == s:
                    k.set(x, max(0, full - 2), z, 'yellow_concrete')
    for s in (-1, 1):
        for x in (CX - 33, CX + 33):
            e = 1 if x > CX else -1
            k.ball(x + e, top(x) - 0.5, CZ + s * WIDE, 2.3, RED).ball(x + e * 1.4, top(x) - 0.5, CZ + s * (WIDE + 1.6), 0.9, BRASS)
    for x in (CX - 26, CX - 17, CX + 17, CX + 26):          # and the boards between them
        y = int(top(x)) - 1
        k.fill(x - 1, y, CZ - WIDE + 1, x + 1, y, CZ + WIDE - 1, TEAL)
    k.fill(CX - 6, 1, CZ - WIDE + 1, CX + 6, 1, CZ + WIDE - 1, {'warped_slab[type=bottom]': 1})

    # the horse itself
    P = lambda x, y, z=0.0: (CX + x, y, CZ + z)
    coat, parts = 'white_concrete', []
    barrel = rod_(P(-12, BY), P(7, BY + 0.5), 8.6, 8.6)
    rump, chest = ell(P(-13, BY + 0.6), (8.6, 9.0, 8.8)), ell(P(8, BY + 1.4), (8.0, 9.4, 8.2))
    neck = rod_(P(11, 34), P(20.6, 47), 6.6, 4.5)
    head, muzzle = rod_(P(20.4, 49.4), P(27, 45.4), 4.5, 3.4), rod_(P(27, 45.4), P(31.6, 42.4), 3.2, 2.7)
    legs = both(lambda s: rod_(P(8, 22.6, s * 5), P(22, 9.6, s * 10.4), 3.9, 2.2)) + both(lambda s: rod_(P(-14, 25, s * 5), P(-22, 16.6, s * 8.6), 4.8, 2.4)) + both(lambda s: rod_(P(-22, 16.6, s * 8.6), P(-25, 9.4, s * 10.6), 2.4, 2.1))
    hooves = both(lambda s: rod_(P(23, 8.4, s * 10.8), P(24.4, 6.6, s * 11), 2.4, 2.8)) + both(lambda s: rod_(P(-25, 8.6, s * 10.8), P(-25.8, 6.8, s * 11), 2.3, 2.7))
    ears = both(lambda s: rod_(P(19.4, 52.4, s * 2.4), P(18.8, 57.4, s * 3), 1.5, 0.5))
    spots = [(-18, 33, 1.9), (-14, 36, 1.5), (-20, 28, 1.7), (-15, 29, 1.3), (-10, 33, 1.7), (-16, 24, 1.6), (-8, 28, 1.4), (-5, 24, 1.6), (4, 26, 1.6), (9, 23, 1.4), (12, 28, 1.7), (13, 33, 1.5), (15, 38, 1.6), (17, 43, 1.3), (10, 36, 1.3), (-11, 24, 1.2), (1, 22, 1.3), (-22, 20, 1.3), (17, 15, 1.2), (24, 47, 1.0)]

    def skin(x, y, z):
        dapple = any(math.hypot(x - CX - a, y - b) < r for a, b, r in spots)
        return 'light_gray_concrete' if dapple else coat
    belly = {}
    for x in range(CX - 33, CX + 38):
        for y in range(5, 60):
            for z in range(CZ - 15, CZ + 16):
                p = (x, y, z)
                b = min(barrel(p), rump(p), chest(p))
                n = melt(b, neck(p), 2.4)
                h = melt(head(p), muzzle(p), 1.0)
                trunk = melt(n, h, 1.6)
                leg = melt(min(q(p) for q in legs), trunk, 1.4)
                hoof = min(q(p) for q in hooves)
                d = min(trunk, leg)
                if min(d, hoof) > 0 and min(q(p) for q in ears) > 0:
                    if b < 1.6:
                        belly[p] = b
                    continue
                if hoof <= 0:
                    k.set(x, y, z, 'black_concrete' if y > 6 else BRASS)
                elif trunk < -1.9 and x < CX + 26 and not (y < 23 and b < 0):
                    k.set(x, y, z, 'air')
                elif trunk < -1.3:
                    k.set(x, y, z, 'birch_planks')
                else:
                    k.set(x, y, z, 'pink_concrete' if muzzle(p) < head(p) and x > CX + 31 and y < 42 else skin(x, y, z))

    # what it wears
    for (x, y, z), d in belly.items():
        u = x - CX
        if -9 <= u <= 4 and y > BY + 1 and d < 1.3:         # a cloth with a fringe
            fringe = y < BY + 3
            k.set(x, y, z, ('yellow_wool' if (x + z) % 2 else 'air') if fringe else 'yellow_wool' if u in (-9, 4) or y < BY + 4 else 'blue_wool')
        elif -3 <= u <= -1 and d < 1.0:
            k.set(x, y, z, 'brown_terracotta')
    for x in range(CX - 7, CX + 3):                         # the saddle, high at both ends
        u = x - CX
        lift = max(0, abs(u + 2.5) - 1.6) ** 1.6 * 0.42
        for z in range(CZ - 5, CZ + 6):
            q = abs(z - CZ)
            for y in range(36, int(39 + lift - (q / 3.4) ** 2) + 1):
                k.set(x, y, z, 'red_wool' if q < 5 else 'mangrove_planks')
    for z in range(CZ - 3, CZ + 4):
        k.set(CX - 8, 42, z, BRASS).set(CX + 3, 42, z, BRASS)
    for s in (-1, 1):                                       # leathers and stirrups
        z = CZ + s * 10
        k.fill(CX - 2, 23, z, CX - 2, 33, z, 'brown_terracotta')
        for u, v in ((-2, 22), (-3, 21), (-1, 21), (-4, 20), (0, 20), (-4, 19), (0, 19), (-4, 18), (-3, 18), (-2, 18), (-1, 18), (0, 18)):
            k.set(CX + u, v, z, BRASS)
    # Bells on the breast strap, a bridle and reins.
    for y in range(26, 40):
        for z in range(CZ - 11, CZ + 12):
            front = next((x for x in range(CX + 22, CX, -1) if k.get(x, y, z)), None)
            if front and abs(y - (30 + abs(z - CZ) * 0.7)) < 0.8 and abs(z - CZ) < 9:
                k.set(front + 1, y, z, 'red_concrete')
                if (z - CZ) % 3 == 0:
                    k.set(front + 2, y - 1, z, BRASS)
    for x in range(CX + 14, CX + 36):
        for y in range(38, 56):
            for z in range(CZ - 7, CZ + 8):
                p = (x, y, z)
                d = min(head(p), muzzle(p))
                if 0 < d < 1.0 and k.empty(x, y, z):
                    along = (x - CX - 20.4) * 0.855 - (y - 49.4) * 0.518
                    if abs(along - 7.6) < 0.7 or abs(along - 1.0) < 0.6:
                        k.set(x, y, z, 'red_concrete')
    for s in (-1, 1):
        for q in smooth([(CX + 28.4, 43.6, CZ + s * 4), (CX + 22, 39, CZ + s * 7), (CX + 12, 40, CZ + s * 7.4), (CX + 5, 41.6, CZ + s * 2)], 14):
            k.soft(*q, 'red_wool')
        k.ball(CX + 28.6, 44.4, CZ + s * 4, 0.9, BRASS)
        k.set(CX + 32, 43, CZ + s * 2, 'black_concrete')
    k.line((CX + 29.6, 41, CZ - 2), (CX + 29.6, 41, CZ + 2), 'black_concrete')
    # Wool for a mane, a forelock and a tail.
    wool = {'brown_wool': 5, 'brown_terracotta': 1, 'orange_wool': 1}
    for i, q in enumerate(smooth([(CX + 20, 55, CZ), (CX + 15.4, 52, CZ), (CX + 11.6, 46, CZ), (CX + 8.4, 41, CZ), (CX + 6, 38.6, CZ)], 12)):
        k.ball(q[0], q[1], q[2], 1.9 + 0.5 * math.sin(i * 1.1), wool)
        for s in (-1, 1):
            if i % 3 == 0:
                k.line((q[0], q[1], CZ + s * 1.6), (q[0] - 1.6, q[1] - 5, CZ + s * 5.4), wool, 1.5)
    k.line((CX + 20, 55, CZ), (CX + 24.6, 52, CZ), wool, 2)
    for i, q in enumerate(smooth([(CX - 21, 33, CZ), (CX - 26, 36, CZ), (CX - 30, 33, CZ + 0.6), (CX - 31.6, 26, CZ + 1), (CX - 30, 19, CZ + 0.4), (CX - 32, 13, CZ + 1)], 12)):
        k.ball(*q, 1.5 + 1.5 * math.sin(min(1.0, i / 58) * math.pi) + 0.3 * math.sin(i * 1.3), wool)

    # the stair in the leg, up from the rocker and through the shoulder
    k.air(CX + 25, 7, CZ + 10, CX + 27, 10, CZ + 13).fill(CX + 25, 6, CZ + 10, CX + 27, 6, CZ + 12, 'black_concrete')
    for i, colour in enumerate(('red', 'yellow', 'blue', 'lime', 'orange', 'white')):      # building bricks up to the hoof
        z = CZ + 18 - i
        for x in range(CX + 25, CX + 28):
            k.air(x, i + 2, z, x, i + 5, z).set(x, i + 1, z, colour + '_concrete_stairs[facing=north]')
            for y in range(1, i + 1):
                k.set(x, y, z, colour + '_concrete')
    for i in range(18):
        x, y, zc = CX + 24 - i, 7 + i, CZ + 11 - i * 0.42
        for w in (-1, 0, 1):
            z = round(zc) + w
            k.air(x, y + 1, z, x, y + 4, z).set(x, y, z, 'mangrove_stairs[facing=west]')
            for j in (1, 2):
                if k.empty(x, y - j, z):
                    k.set(x, y - j, z, coat)
    FL = 24
    for x in range(CX - 20, CX + 8):                        # a floor in the belly
        for z in range(CZ - 7, CZ + 8):
            if k.b.grid.get((x, FL + 1, z)) == 'air' or k.b.grid.get((x, FL, z)) == 'air':
                k.set(x, FL, z, BOARD)
                for y in range(20, FL):
                    if k.b.grid.get((x, y, z)) == 'air':
                        k.set(x, y, z, 'birch_planks')
    k.air(CX + 6, FL + 1, CZ + 2, CX + 8, FL + 4, CZ + 5)
    for x in range(CX - 18, CX + 8, 5):                     # ribs
        for y in range(FL + 1, 38):
            for z in range(CZ - 8, CZ + 9):
                if k.b.grid.get((x, y, z)) == 'air' and -2.7 < min(barrel((x, y, z)), rump((x, y, z)), chest((x, y, z))) and abs(z - CZ) > 3 and y > 28:
                    k.set(x, y, z, 'stripped_spruce_wood[axis=y]')
    k.bed(CX - 12, FL + 1, CZ - 5, 'west', 'red').bed(CX - 8, FL + 1, CZ - 5, 'west', 'cyan').bed(CX - 12, FL + 1, CZ + 5, 'west', 'yellow').bed(CX - 4, FL + 1, CZ - 5, 'west', 'green')
    k.table(CX - 6, FL + 1, CZ + 3, 3, 2, 'birch', ('candle[candles=3,lit=true]', 'flower_pot'), None).set(CX - 2, FL + 1, CZ + 4, 'birch_stairs[facing=east]').set(CX - 8, FL + 1, CZ + 4, 'birch_stairs[facing=west]')
    k.crates(CX + 2, FL + 1, CZ - 3, 5)
    for z in range(CZ - 6, CZ + 7):                         # a blanket hung across the far end
        for y in range(FL + 1, 37):
            if k.b.grid.get((CX - 15, y, z)) == 'air' and not (abs(z - CZ) <= 1 and y < FL + 4):
                k.set(CX - 15, y, z, 'light_blue_wool' if (y + z) % 5 else 'white_wool')
    k.loot(CX - 18, FL + 1, CZ, 'east').set(CX - 17, FL + 1, CZ - 3, 'barrel[facing=up]').set(CX - 17, FL + 2, CZ - 3, 'lantern')
    for x, z in ((CX - 10, CZ), (CX - 3, CZ - 1), (CX + 4, CZ - 1), (CX - 17, CZ + 2)):
        hung(k, x, 33, z, LAMP)
    k.note(CX + 1, FL + 1, CZ + 4, 'The First Night', 'We came in it on the first night. We thought we would be brought in with the toys.', 'Nobody brought us in. The horse had been left out too.', facing='west')
    k.note(CX - 11, FL + 1, CZ + 1, 'Rocking', 'It rocks when the hand goes by. We tie the cups down and wait.', 'You sleep better for it after a while. Nobody likes to say so.', facing='east')
    # Out on its back, behind the saddle.
    k.ladder(CX - 12, CZ, FL + 1, 38, 'east', 'stripped_spruce_wood[axis=y]').air(CX - 12, 39, CZ, CX - 11, 41, CZ)
    k.set(CX + 3, 43, CZ, 'lantern')
    # Up the neck in two goes, to where it does its thinking.
    k.fill(CX + 10, 30, CZ - 2, CX + 13, 30, CZ + 2, BOARD)
    for i in range(6):                                      # from the floor to the foot of the neck
        x, y = CX + 4 + i, FL + 1 + i
        for z in (CZ - 1, CZ):
            k.air(x, y + 1, z, x, y + 4, z).set(x, y, z, 'birch_stairs[facing=east]')
            for j in range(FL + 1, y):
                k.set(x, j, z, 'birch_planks')
    k.air(CX + 10, 31, CZ - 1, CX + 13, 34, CZ + 1)
    k.fill(CX + 14, 31, CZ, CX + 14, 38, CZ, 'stripped_spruce_wood[axis=y]').ladder(CX + 13, CZ, 31, 38, 'west').air(CX + 12, 39, CZ - 1, CX + 16, 41, CZ + 1).fill(CX + 14, 38, CZ - 1, CX + 16, 38, CZ + 1, BOARD).fill(CX + 12, 38, CZ - 1, CX + 12, 38, CZ + 1, BOARD).set(CX + 13, 38, CZ - 1, BOARD).set(CX + 13, 38, CZ + 1, BOARD)
    k.fill(CX + 18, 39, CZ, CX + 18, 46, CZ, 'stripped_spruce_wood[axis=y]').ladder(CX + 17, CZ, 39, 46, 'west').air(CX + 17, 39, CZ - 1, CX + 17, 41, CZ - 1)
    k.fill(CX + 18, 46, CZ - 2, CX + 23, 46, CZ + 2, BOARD).set(CX + 17, 46, CZ - 1, BOARD).set(CX + 17, 46, CZ + 1, BOARD).air(CX + 17, 47, CZ - 1, CX + 23, 49, CZ + 1)
    k.air(CX + 17, 47, CZ - 1, CX + 25, 50, CZ + 1).fill(CX + 24, 46, CZ - 1, CX + 25, 46, CZ + 1, BOARD)
    for s in (-1, 1):                                       # its eyes
        for u, v, what in ((22, 48, 'black_stained_glass'), (22, 49, 'black_stained_glass'), (23, 48, 'black_stained_glass'), (23, 49, 'black_stained_glass'), (23, 50, 'white_stained_glass'), (24, 48, 'black_stained_glass'), (24, 49, 'black_stained_glass'),
                           (24, 50, 'black_stained_glass'), (21, 50, 'gray_concrete'), (22, 51, 'gray_concrete'), (23, 51, 'gray_concrete'), (24, 51, 'gray_concrete'), (25, 50, 'gray_concrete'), (22, 50, 'black_stained_glass')):
            z = CZ + s * 8
            while z != CZ + s and not k.get(CX + u, v, z):
                z -= s
            k.set(CX + u, v, z, what)
            if 'glass' in what:
                for q in range(CZ + s, z, s):
                    k.set(CX + u, v, q, 'air')
    k.loot(CX + 18, 47, CZ + 1, 'east', kind='barrel').set(CX + 19, 47, CZ - 2, 'lantern')

    # what was left out with it
    for i in range(17):                                     # a carrot, made of felt
        x, z = CX + 34 - i * 0.2, CZ - 10 + i * 0.95
        k.ball(x, 2.0, z, 0.5 + i * 0.13, 'orange_wool' if i % 4 else 'orange_terracotta')
    for q in ((33, 13, 5), (29, 14, 3), (35, 13.4, 2)):
        k.line((CX + 30.6, 3, CZ + 6.4), (CX + q[0] - 1, 1 + q[2], CZ + q[1]), 'green_wool', 1.4)
    k.disc(8, 1, CZ - 15, 3.4, 'blue_concrete')             # a bucket on its side with sand in it
    beads(k, 13, 3.6, CZ + 17, 3.0, ('yellow_concrete', 'blue_concrete', 'white_concrete'), 'red_concrete')
    cube(k, 48, 1, 1, 5, 'red_concrete', 'B', ('south', 'east'))
    k.note(CX - 4, 1, CZ + 14, 'The Name', 'There was a name on this rocker. Somebody sanded it off before they gave the horse away.', 'You can still feel it with your thumb. It began with a B.', facing='south')
    k.path([(CX + 26, 41), (CX + 26, 39)], 4, 'cc:rug_weave', 0)
    scribble(k, oval(38, 20, 39, 21, 2.6), 9)
    finish(k)


# 6. The Train Set

def disc_z(k, cx, cy, z, r, block, hub=None, inner=0.0):
    """A wheel that stands across z."""
    for u in range(-math.ceil(r), math.ceil(r) + 1):
        for v in range(-math.ceil(r), math.ceil(r) + 1):
            d = math.hypot(u, v)
            if inner <= d <= r + 0.3:
                k.set(cx + u, cy + v, z, hub if hub and d < 1.2 else block)
    return k


def toy_tree(k, x, z, h, round_=False, y=1):
    """A tree that stands on a wooden foot. Nothing grows here, it is put down."""
    k.disc(x, y, z, 1.8, RED).fill(x, y + 1, z, x, y + 3, z, 'stripped_oak_wood[axis=y]')
    leaf = {'green_wool': 4, 'lime_wool': 1}
    if round_:
        return k.ball(x, y + 3 + h / 2, z, h / 2, leaf)
    for j in range(h):
        k.disc(x, y + 3 + j, z, 3.2 * (1 - j / (h + 1)) + 0.3, leaf)
    return k


def sheep(k, x, y, z, way):
    """Six long, on four pegs."""
    fx, fz = DIRS[way]
    rx, rz = DIRS[RIGHT[way]]
    for b in range(-3, 2):
        for a in range(-1, 2):
            for j in range(2, 5):
                if not (abs(a) == 1 and j == 4 and b in (-3, 1)):
                    k.set(x + rx * a + fx * b, y + j, z + rz * a + fz * b, PLUSH)
    for a in (-1, 1):
        for b in (-3, 1):
            k.set(x + rx * a + fx * b, y, z + rz * a + fz * b, 'dark_oak_fence').set(x + rx * a + fx * b, y + 1, z + rz * a + fz * b, 'dark_oak_fence')
    for j in (3, 4):
        k.set(x + fx * 2, y + j, z + fz * 2, 'black_wool').set(x + fx * 3, y + j, z + fz * 3, 'black_wool')
    k.set(x + fx * 2, y + 5, z + fz * 2, 'white_wool')
    return k


def train_set(c):
    """A wooden train on a loop with one station. It goes from Home to Home."""
    k = Potter(c.build('nursery_train_set', (108, 46, 72), 'a wooden train on a loop with a bridge, a shoe box for a tunnel and one station. The station is called HOME. It leaves there and it arrives there. '
                       'The crew sleeps in the coach and the spring of the engine has the last of the stores behind it'), grain=(2.8, 2.2))
    CX, CZ, L, R, HALF = 54, 34, 26, 19, 5.5
    ZT = CZ + R                                             # the train stands on the south side
    EDGE = 'dark_oak_planks'

    def rise(x):
        return 10.0 * max(0.0, math.cos(math.pi * (x - CX) / 52)) ** 1.35 if abs(x - CX) < 26 else 0.0

    # the track: beech with two grooves, in pieces that hook into each other
    way = {}
    for x in range(0, 108):
        for z in range(0, 72):
            if abs(x - CX) <= L:
                w, s = (abs(z - CZ) - R), (x - CX) * (1 if z > CZ else -1) + (0 if z > CZ else 200)
            else:
                e = CX + L if x > CX else CX - L
                w = math.hypot(x - e, z - CZ) - R
                s = 60 + math.atan2(z - CZ, x - e) * R if x > e else 300 + math.atan2(z - CZ, e - x) * R
            if abs(w) <= HALF:
                way[x, z] = (w, s)
    for (x, z), (w, s) in way.items():
        up = rise(x) if z < CZ else 0.0
        top = 1.5 + up if up else 2.0                       # the height somebody stands at
        full = int(top + 0.02)
        groove = 2.5 <= abs(w) < 3.6
        near = min((abs(s - q), s - q) for q in (-26, 0, 26, 45, 75, 174, 200, 226, 285, 315))[1]
        knob = 1.2 <= math.hypot(near - 1.8, w) < 2.1 and near > 0.4 or abs(near) < 0.55 and abs(w) > 1.2
        for y in range(0 if not up else max(0, full - 2), full):
            k.set(x, y, z, BEECH)
        if groove:
            k.set(x, full - 1, z, 'air') if full - 1 > 0 else None
        elif knob:
            k.set(x, full - 1, z, EDGE)
        if up and top - full >= 0.48 and not groove:
            k.set(x, full, z, 'birch_slab[type=bottom]')
    # The bridge is made of whatever bricks there were.
    for x in range(CX - 25, CX + 26):
        top = int(1.5 + rise(x) + 0.02)
        for z in range(CZ - R - 5, CZ - R + 6):
            for y in range(0, top - 2):
                arch = math.hypot((x - CX) / 7.4, max(0, y - 2) / 5.4) < 1 and y > 0
                if arch:
                    k.set(x, y, z, 'air')
                elif y == 0 and abs(x - CX) < 7:
                    continue
                else:
                    k.set(x, y, z, LOUD[((x + (y // 2 % 2) * 2) // 4 * 3 + y // 2 * 2) % 5])
        for z in (CZ - R - 6, CZ - R + 6):                  # rails with a stud on every post
            t = int(1.5 + rise(x) + 0.5)
            k.set(x, t, z, RED).set(x, t - 1, z, RED).set(x, t - 2, z, RED) if t > 2 else k.set(x, 1, z, RED)
            if x % 4 == 2:
                k.set(x, t + 1, z, GOLD)

    # the engine. It runs on a spring, and the key takes four people
    EX = 60                                                 # the back of the cab
    k.fill(EX, 4, ZT - 4, EX + 22, 5, ZT + 4, 'black_concrete').fill(EX + 22, 3, ZT - 5, EX + 23, 6, ZT + 5, RED)
    for x in range(EX + 8, EX + 22):                        # boiler
        for u in range(-6, 7):
            for v in range(-6, 7):
                r = math.hypot(u, v)
                if r <= 5.5:
                    k.set(x, 11 + v, ZT + u, 'air' if r < 4.2 and EX + 8 <= x < EX + 20 else BRASS if x in (EX + 11, EX + 16, EX + 21) else RED)
    for u in range(-6, 7):                                  # its round front
        for v in range(-6, 7):
            r = math.hypot(u, v)
            if r <= 4.4:
                k.set(EX + 22, 11 + v, ZT + u, 'black_concrete' if r > 3.2 else 'yellow_concrete' if r > 1.6 else BRASS)
    for x in range(EX + 8, EX + 20):
        for u in range(-4, 5):
            if k.b.grid.get((x, 7, ZT + u)) == 'air' or k.b.grid.get((x, 8, ZT + u)) == 'air':
                k.set(x, 7, ZT + u, BOARD)
    k.disc(EX + 19, 16, ZT, 2.4, 'black_concrete').disc(EX + 19, 17, ZT, 1.8, TEAL)
    for j in range(6):
        k.disc(EX + 19, 18 + j, ZT, 1.8 + max(0, j - 2) * 0.6, TEAL if j < 5 else BRASS, inner=0 if j < 4 else 1.4)
    k.ball(EX + 13, 17, ZT, 2.6, GOLD).fill(EX + 13, 20, ZT, EX + 13, 21, ZT, BRASS)
    for y in range(6, 19):                                  # the cab
        for x in range(EX - 1, EX + 8):
            for z in range(ZT - 5, ZT + 6):
                side, end = z in (ZT - 5, ZT + 5), x in (EX - 1, EX + 7)
                if not (side or end):
                    k.set(x, y, z, 'air')
                    continue
                post = x in (EX - 1, EX + 7) and side
                open_ = z == ZT - 5 and EX + 1 <= x <= EX + 5 and 6 <= y <= 9 or 12 <= y <= 15 and not post and (side and EX + 1 <= x <= EX + 5 or x == EX - 1 and abs(z - ZT) in (2, 3))
                k.set(x, y, z, 'air' if open_ else ICING if y in (11, 16) or post else TEAL)
    k.air(EX + 7, 8, ZT - 1, EX + 8, 11, ZT + 1).fill(EX, 5, ZT - 5, EX + 6, 5, ZT + 5, BOARD)
    for i in range(2):
        k.fill(EX + 5 + i, 6 + i, ZT - 1, EX + 5 + i, 6 + i, ZT + 1, 'birch_stairs[facing=east]').air(EX + 5 + i, 7 + i, ZT - 1, EX + 5 + i, 10 + i, ZT + 1)
    k.fill(EX + 6, 6, ZT - 1, EX + 7, 6, ZT + 1, 'birch_planks').fill(EX + 7, 7, ZT - 1, EX + 7, 7, ZT + 1, BOARD)
    for z in range(ZT - 7, ZT + 8):                         # its roof
        y = 19 + round(2.2 * math.sqrt(max(0, 1 - ((z - ZT) / 7.6) ** 2)))
        k.fill(EX - 3, y, z, EX + 9, y, z, RED).set(EX - 3, y, z, GOLD).set(EX + 9, y, z, GOLD)
        if abs(z - ZT) < 6:
            for x in range(EX - 1, EX + 8):
                if abs(z - ZT) == 5 or x in (EX - 1, EX + 7):
                    k.fill(x, 19, z, x, y - 1, z, TEAL)
    for cx, r in ((EX + 3, 3), (EX + 12, 4), (EX + 19, 3)):
        for z in (ZT - 6, ZT + 6):
            if cx == EX + 3 and z < ZT:                     # the door is here
                continue
            disc_z(k, cx, 2 + r, z, r, 'yellow_concrete', 'red_concrete')
            for a in range(0, 360, 60):
                q = math.radians(a)
                k.set(cx + round(1.9 * math.cos(q)), 2 + r + round(1.9 * math.sin(q)), z, 'orange_concrete')
    k.fill(EX + 4, 6, ZT + 7, EX + 12, 6, ZT + 7, BRASS)
    # The key.
    k.fill(EX + 16, 11, ZT + 5, EX + 16, 11, ZT + 10, BRASS)
    for s in (-1, 1):
        disc_z(k, EX + 16, 11 + s * 4, ZT + 10, 3.2, BRASS, None, 1.7)
        disc_z(k, EX + 16, 11 + s * 4, ZT + 11, 3.2, BRASS, None, 1.7)
    k.fill(EX + 15, 10, ZT + 10, EX + 17, 12, ZT + 11, BRASS)
    # The cab: something was being cooked. In the boiler: the spring and what is behind it.
    k.set(EX, 6, ZT - 3, 'furnace[facing=east,lit=true]').set(EX, 7, ZT - 3, 'cauldron').set(EX, 6, ZT - 2, 'barrel[facing=up]').set(EX, 7, ZT - 2, 'cake[bites=2]')
    k.note(EX + 1, 6, ZT + 3, 'Winding', 'It takes four of us to turn the key. Eleven turns is once round.', 'It stopped when somebody got off. Nobody had seen anybody on it.', facing='east')
    for i in range(170):
        t = i / 169
        a = t * TAU * 5
        x, y, z = EX + 10 + t * 6, 11 + 3.4 * math.sin(a), ZT + 3.4 * math.cos(a)
        k.set(x, y, z, 'waxed_exposed_copper')
    for x in range(EX + 8, EX + 20):                        # but there is a way along the middle of it
        k.air(x, 8, ZT - 1, x, 10, ZT + 1)
    k.loot(EX + 19, 8, ZT, 'west').set(EX + 18, 8, ZT - 2, 'barrel[facing=up]').set(EX + 18, 9, ZT - 2, 'lantern').crates(EX + 17, 8, ZT + 2, 2)
    for x, y in ((EX + 3, 15), (EX + 9, 12), (EX + 15, 12)):
        hung(k, x, y, ZT, LAMP)

    # the coach, where they sleep
    BX = 40
    k.fill(BX, 4, ZT - 4, BX + 15, 4, ZT + 4, 'black_concrete')
    for y in range(5, 15):
        for x in range(BX - 1, BX + 17):
            for z in range(ZT - 5, ZT + 6):
                side, end = z in (ZT - 5, ZT + 5), x in (BX - 1, BX + 16)
                if y == 5:
                    k.set(x, y, z, ICING if side or end else BOARD)
                elif not (side or end):
                    k.set(x, y, z, 'air')
                else:
                    pane = side and 9 <= y <= 12 and x - BX in (1, 2, 3, 12, 13, 14) or end and 9 <= y <= 12 and abs(z - ZT) in (2, 3)
                    door = side and BX + 6 <= x <= BX + 9 and y <= 10
                    k.set(x, y, z, 'air' if door else 'light_blue_stained_glass' if pane else ICING if y in (8, 13) or x in (BX - 1, BX + 16) and side else GOLD)
    for z in range(ZT - 6, ZT + 7):
        y = 15 + round(2.4 * math.sqrt(max(0, 1 - ((z - ZT) / 6.6) ** 2)))
        k.fill(BX - 2, y, z, BX + 17, y, z, RED).set(BX - 2, y, z, GOLD).set(BX + 17, y, z, GOLD)
        if abs(z - ZT) < 6:
            for x in range(BX - 1, BX + 17):
                if abs(z - ZT) == 5 or x in (BX - 1, BX + 16):
                    k.fill(x, 15, z, x, y - 1, z, ICING if x % 3 else GOLD)
    for cx in (BX + 2, BX + 13):
        for z in (ZT - 6, ZT + 6):
            disc_z(k, cx, 5, z, 3, 'blue_concrete', 'yellow_concrete')
    for i, (x, colour) in enumerate(((BX + 1, 'red'), (BX + 11, 'blue'))):      # berths and one seat
        k.bed(x + 1, 6, ZT - 4, 'west', colour).bed(x + 1, 6, ZT + 4, 'west', ('white', 'green')[i])
        k.fill(x, 8, ZT - 4, x + 2, 8, ZT - 4, 'birch_slab[type=top]').fill(x, 9, ZT - 4, x + 2, 9, ZT - 4, colour + '_carpet')
    k.set(BX + 14, 6, ZT, 'spruce_stairs[facing=east]').set(BX + 14, 6, ZT + 1, 'red_carpet').set(BX + 1, 6, ZT, 'barrel[facing=up]').set(BX + 1, 7, ZT, 'lantern')
    k.note(BX + 13, 6, ZT - 2, 'Coach Two', 'There are five berths and one seat. We sleep in the berths.', 'The seat is always warm.', facing='west')
    k.loot(BX + 1, 6, ZT + 2, 'east', kind='barrel')
    hung(k, BX + 7, 12, ZT, LAMP)
    k.flight(BX + 6, 1, ZT + 10, 'north', 5, 4, 'birch_stairs', under=BEECH, head=5)

    # the last wagon, with a load that was never meant for it
    WX = 24
    k.fill(WX, 4, ZT - 4, WX + 12, 5, ZT + 4, BEECH)
    for x in range(WX - 1, WX + 14):
        for z in (ZT - 5, ZT + 5):
            k.fill(x, 5, z, x, 8 if x % 4 else 9, z, PINK)
    for z in range(ZT - 5, ZT + 6):
        k.fill(WX - 1, 5, z, WX - 1, 8, z, PINK).fill(WX + 13, 5, z, WX + 13, 8, z, PINK)
    for cx in (WX + 1, WX + 11):
        for z in (ZT - 6, ZT + 6):
            disc_z(k, cx, 5, z, 3, 'lime_concrete', 'white_concrete')
    cube(k, WX, 6, ZT - 2, 5, 'red_concrete', 'A', ('south', 'north'))
    cube(k, WX + 6, 6, ZT - 3, 5, 'blue_concrete', 'B', ('south', 'north'))
    cube(k, WX + 3, 11, ZT - 2, 5, 'yellow_concrete', 'C', ('south', 'north'), ink='red_concrete')
    k.air(WX + 5, 6, ZT + 5, WX + 7, 9, ZT + 5).flight(WX + 5, 1, ZT + 10, 'north', 5, 3, 'cherry_stairs', under=PINK, head=4)
    for x, a, b in ((WX + 14, 'red_concrete', 'light_gray_concrete'), (BX + 17, 'light_gray_concrete', 'red_concrete')):      # they hold on by magnets
        k.fill(x, 5, ZT - 1, x, 6, ZT + 1, a).fill(x + 1, 5, ZT - 1, x + 1, 6, ZT + 1, b)

    # the station. There is only one
    PZ = ZT - 7                                             # the edge of the platform
    for x in range(BX - 4, EX + 9):
        for z in range(PZ - 8, PZ + 1):
            k.fill(x, 0, z, x, 5, z, WHITE if z < PZ else ICING).set(x, 5, z, 'yellow_concrete' if z == PZ - 1 and x % 3 else BOARD if z < PZ - 1 else ICING)
    for x in range(BX + 5, BX + 11):                        # planks over the gap to the coach and to the cab
        k.set(x, 5, ZT - 6, BEECH)
    for x in range(EX + 1, EX + 6):
        k.set(x, 5, ZT - 6, BEECH)
    k.flight(BX - 9, 1, PZ - 5, 'east', 5, 4, 'birch_stairs', under=BEECH)
    k.flight(EX + 13, 1, PZ - 2, 'west', 5, 4, 'birch_stairs', under=BEECH)
    HX0, HX1, HZ0, HZ1 = BX + 6, EX + 2, PZ - 18, PZ - 8      # the house
    k.fill(HX0, 0, HZ0, HX1, 4, HZ1, 'mangrove_planks').fill(HX0, 5, HZ0, HX1, 5, HZ1, BOARD)
    for y in range(6, 16):
        for x in range(HX0, HX1 + 1):
            for z in range(HZ0, HZ1 + 1):
                if x in (HX0, HX1) or z in (HZ0, HZ1):
                    corner = x in (HX0, HX1) and z in (HZ0, HZ1)
                    window = 8 <= y <= 12 and (z in (HZ0, HZ1) and (HX0 + 3 <= x <= HX0 + 4 or HX1 - 4 <= x <= HX1 - 3) or x in (HX0, HX1) and HZ0 + 4 <= z <= HZ0 + 6)
                    k.set(x, y, z, 'yellow_stained_glass' if window else ICING if corner or y == 15 or y == 6 else BEECH)
                else:
                    k.set(x, y, z, 'air')
    mid = (HX0 + HX1) // 2
    k.air(mid - 1, 6, HZ1, mid + 1, 9, HZ1).fill(mid - 2, 6, HZ1, mid - 2, 10, HZ1, RED).fill(mid + 2, 6, HZ1, mid + 2, 10, HZ1, RED).fill(mid - 2, 10, HZ1, mid + 2, 10, HZ1, RED)
    for j in range(9):                                      # roof
        z0, z1 = HZ0 - 2 + j, HZ1 + 2 - j
        if z0 > z1:
            break
        for x in range(HX0 - 2, HX1 + 3):
            k.set(x, 15 + j, z0, 'warped_stairs[facing=south]' if z0 < z1 else TEAL).set(x, 15 + j, z1, 'warped_stairs[facing=north]' if z0 < z1 else TEAL)
        for x in (HX0, HX1):
            for z in range(z0 + 1, z1):
                k.set(x, 15 + j, z, BEECH)
        for x in (HX0 - 2, HX1 + 2):
            k.set(x, 15 + j, z0, ICING).set(x, 15 + j, z1, ICING)
    top = 23
    k.fill(mid - 10, top - 1, HZ1 - 5, mid + 10, top + 7, HZ1 - 5, ICING).fill(mid - 9, top, HZ1 - 4, mid + 9, top + 6, HZ1 - 4, 'blue_concrete')
    for x in range(mid - 10, mid + 11):
        for y in (top - 1, top + 7):
            k.set(x, y, HZ1 - 4, 'yellow_concrete' if x % 2 else ICING)
    for y in range(top - 1, top + 8):
        for x in (mid - 10, mid + 10):
            k.set(x, y, HZ1 - 4, 'yellow_concrete' if y % 2 else ICING)
    for i, ch in enumerate('HOME'):                         # M is five wide
        wide = [0, 4, 8, 14]
        for u, v in pixels(ch)[0] if ch != 'M' else {(0, v) for v in range(5)} | {(4, v) for v in range(5)} | {(1, 1), (2, 2), (3, 1)}:
            k.set(mid - 8 + wide[i] + u, top + 1 + 4 - v, HZ1 - 4, 'white_concrete')
    for x in (mid - 8, mid + 8):
        k.fill(x, 17, HZ1 - 5, x, top - 1, HZ1 - 5, 'stripped_spruce_wood[axis=y]')
    # Inside: a counter, a bench and a very short timetable.
    k.fill(HX0 + 1, 6, HZ0 + 4, HX0 + 5, 6, HZ0 + 4, 'spruce_planks').set(HX0 + 2, 7, HZ0 + 4, 'lantern').set(HX0 + 4, 7, HZ0 + 4, 'red_candle[candles=2,lit=true]')
    k.shelves(HX0 + 1, 6, HZ0 + 1, 'south', 5, 3).loot(HX1 - 2, 6, HZ0 + 1, 'south').set(HX1 - 1, 6, HZ0 + 1, 'barrel[facing=up]')
    k.fill(HX1 - 5, 6, HZ1 - 1, HX1 - 2, 6, HZ1 - 1, 'birch_stairs[facing=south]')
    k.note(HX0 + 5, 6, HZ0 + 5, 'Timetable', 'Leaves Home at eight. Arrives at Home at four minutes past.', 'Change here for Home.', facing='south')
    TX, TZ = mid + 1, HZ0 + 4                               # and a table with a smaller one on it
    for x in range(TX, TX + 6):
        for z in range(TZ, TZ + 4):
            east, west, north, south = x == TX + 5, x == TX, z == TZ, z == TZ + 3
            k.set(x, 6, z, 'lime_wool' if not (east or west) or not (north or south) else 'green_wool')
            if east or west or north or south:
                bend = 'south_east' if north and west else 'south_west' if north and east else 'north_east' if south and west else 'north_west' if south and east else 'east_west' if north or south else 'north_south'
                k.set(x, 7, z, 'rail[shape=%s]' % bend)
    k.set(TX + 2, 7, TZ + 1, 'birch_planks').set(TX + 2, 8, TZ + 1, 'warped_slab[type=bottom]').set(TX + 3, 7, TZ + 1, 'potted_oak_sapling').set(TX + 1, 7, TZ + 2, 'potted_oak_sapling').set(TX + 4, 7, TZ + 2, 'light_blue_carpet')
    k.note(TX - 1, 6, TZ + 3, 'Waiting Room', 'There is a smaller one on the table for people who are waiting. It has a station too.', 'You can see somebody in there. They are looking at a table.', facing='west')
    for x in (HX0 + 4, HX1 - 4):
        hung(k, x, 11, HZ0 + 5, LAMP)
    for x in (BX - 2, EX + 6):                              # lamps on the platform and somebody's luggage
        k.fill(x, 6, PZ - 6, x, 10, PZ - 6, BRASS).set(x, 11, PZ - 6, GLOW[0]).set(x, 12, PZ - 6, BRASS)
    for x, colour in ((EX + 4, 'red'), (EX + 5, 'brown'), (BX + 2, 'blue')):
        k.set(x, 6, PZ - 6, colour + '_wool').set(x, 7, PZ - 6, 'spruce_trapdoor[facing=north,half=bottom,open=false]')
    k.stand(BX + 1, 6, PZ - 4, 0, 'windup_guard')

    # a shoe box with two holes in it, for a tunnel
    X0, X1, Z0, Z1, H = 2, 27, CZ - 13, CZ + 13, 17
    card = {'brown_terracotta': 1, 'stripped_oak_wood[axis=x]': 6}
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if x in (X0, X1) or z in (Z0, Z1):
                for y in range(1, H):
                    hole = z in (Z0, Z1) and math.hypot((x - 13.5) / 7.6, max(0, y - 8) / 6.4) < 1 + 0.05 * math.sin(x * 2.1 + y)
                    k.set(x, y, z, 'air' if hole else card)
    for x in range(X0 - 1, X1 + 2):                         # the lid has slipped
        for z in range(Z0 - 1, Z1 + 2):
            px, pz = x + 3 + (z - CZ) * 0.12, z - 2 - (x - 14) * 0.12
            y = H if x < 18 else H + (x - 18) // 5
            rim = x in (X0 - 1, X1 + 1) or z in (Z0 - 1, Z1 + 1)
            if 0 <= round(px) and (x * 5 + z * 7) % 47 == 0 and not rim:
                k.set(px, y, pz, 'yellow_stained_glass')    # stars, made with a pencil
            else:
                k.set(px, y, pz, {'orange_terracotta': 6, 'orange_wool': 1})
                k.set(px, y - 1, pz, {'orange_terracotta': 6, 'orange_wool': 1}) if rim else None
    k.fill(X1 + 1, 5, CZ - 9, X1 + 1, 14, CZ + 9, 'white_concrete')      # the label on the short side
    glyph(k, X1 + 2, 7, CZ - 5, 'east', '4', 'black_concrete')
    for u, v in ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1), (0, 2), (1, 2), (2, 2), (3, 2), (0, 3), (1, 3), (2, 3), (0, 4)):
        k.set(X1 + 2, 7 + v, CZ + 7 - u, 'red_concrete' if v else 'white_terracotta')
    k.disc(20, 0, CZ, 4.6, 'purple_wool').disc(20, 0, CZ, 3, 'pink_wool')      # who lives in it
    k.bed(24, 1, CZ - 4, 'east', 'purple').bed(24, 1, CZ + 3, 'east', 'pink').set(25, 1, CZ - 1, 'barrel[facing=up]').set(25, 2, CZ - 1, 'candle[candles=3,lit=true]')
    k.loot(25, 1, CZ + 1, 'west')
    k.note(21, 1, CZ - 2, 'The Tunnel', 'It is a shoe box. Somebody cut the holes with blunt scissors and somebody else held the box.', 'There are stars in the lid. They were made with a pencil, one for every time round.', facing='west')
    for x, z in ((8, CZ - 6), (8, CZ + 6), (21, CZ - 8), (21, CZ + 8)):
        hung(k, x, 12, z, LAMP)

    # the rest of the country: a mirror for a lake, trees on feet, sheep
    for x in range(72, 98):
        for z in range(20, 50):
            r = math.hypot((x - 84), (z - 34))
            if r < 7.6 and (x, z) not in way:
                k.set(x, 0, z, BRASS if r > 6.2 else 'light_blue_concrete' if (x + z) % 9 else 'white_concrete')
                if r > 6.2:
                    k.set(x, 1, z, 'waxed_cut_copper_slab[type=bottom]')
    k.fill(75, 0, 33, 77, 0, 35, BRASS)
    for x, z in ((82, 32), (86, 36)):                       # two swans who were part of something else
        k.set(x, 1, z, 'white_wool').set(x + 1, 1, z, 'white_wool').set(x - 1, 1, z, 'white_wool').set(x - 1, 2, z, 'white_wool').set(x - 1, 3, z, 'white_wool').set(x - 2, 3, z, 'orange_terracotta')
    for x, z, h, ball in ((38, 26, 9, False), (76, 24, 8, True), (43, 20, 8, True), (4, 64, 9, False), (100, 60, 10, False), (101, 8, 8, True), (7, 6, 9, False), (76, 45, 8, False)):
        if (x, z) not in way:
            toy_tree(k, x, z, h, ball)
    sheep(k, 36, 1, 34, 'east')
    sheep(k, 70, 1, 29, 'south')
    sheep(k, 93, 2, 48, 'south')                            # and one on the line
    k.disc(98, 1, 64, 1.6, RED).fill(98, 2, 64, 98, 17, 64, 'white_concrete').fill(98, 8, 64, 98, 9, 64, 'black_concrete').fill(93, 15, 64, 98, 16, 64, 'red_concrete').fill(94, 15, 64, 94, 16, 64, 'white_concrete').set(98, 14, 65, 'red_stained_glass').set(98, 18, 64, BRASS)
    k.path([(BX + 8, 71), (BX + 8, 66)], 4, 'cc:rug_weave', 0)
    k.path([(CX, 0), (CX, 6), (CX, 20), (CX + 1, 26)], 5, 'cc:rug_weave', 0)
    scribble(k, oval(53, 35, 54, 36, 2.8), 9)
    finish(k)


def draw(c):
    toy_box(c)
    low_shelf(c)
    dolls_house(c)
    playroom_rug(c)
    rocking_horse(c)
    train_set(c)
