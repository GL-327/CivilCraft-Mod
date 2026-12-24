"""The places of Inside the Bone, copy E6. Somebody broke this bone, and whoever came to look after it brought things for that. They have the size a bone would see them in.

  insidebone_splint        two planks and a bandage wound round a finger. The finger has been taken out and its shape is still there
"""

import math

from places_bench import (CHAIN, FACE, FLOWER, HANG, HEART, LAMP, SMILE, TAU, Big, around, bar, bent, brick, burrow, bunk, cells, chock, climb, cubes, flip, grain, ground, helix, hung, ink, inside, lay, lerp, letters, lines, outof, over, pipe, pixels, put, rod, rounded, seed,  # noqa: F401
                          sheet, slabs, smooth, soft_box, spill, spun, stool, table, tie, torus, turned, twine, winding, wire, words, yard)

LAT, CORTEX, MARROW, CALLUS, TALLY = 'cc:insidebone_lattice', 'cc:insidebone_cortex', 'cc:insidebone_marrow', 'cc:insidebone_callus', 'cc:insidebone_tally'
BONE = 'bone_block[axis=y]'
FLOOR = {LAT: 6, CORTEX: 2, CALLUS: 1}


def draw(c):
    for place in (dig_face, splint, marrow_press, callus_floor, the_cut_bone, seed_hollow, post, light_box):
        place(c)


# the splint

def splint(c):
    k = Big(c.build('insidebone_splint', (72, 94, 64), 'two planks with a bandage wound round them, for a finger. The finger has been taken out of it and the hollow still has its joints, its nail and the lines of its skin. One goes up on the edge of '
                      'the bandage, or through the inside as far as the second joint'))
    seed(k, 'splint')
    X, Z, FOOT, TOP, PITCH, BAND, TURN = 27, 27, 1.0, 75.0, 20.0, 10, 0.31
    road = around(soft_box(X, Z, 14, 10.5, 7))
    finger = [(0, 6.2), (10, 5.8), (20, 6.0), (25, 6.6), (30, 5.9), (40, 5.4), (47, 5.7), (51, 6.2), (56, 5.6), (64, 5.5), (69, 5.0), (73, 3.8), (76, 1.6), (77, 0)]
    where = {(x, z): road(x, z) for x in range(X - 21, X + 22) for z in range(Z - 21, Z + 22)}

    def turn(t):
        return (t - TURN) % 1.0

    def edges(t):
        """How high the upper edge of the bandage lies on every turn at a place t of the way round."""
        return [FOOT + (turn(t) + n) * PITCH for n in range(0, 5)]

    def cloth(x, y, z, h):
        t = where[(x, z)][0]
        blood = grain(x, y, z, 5)
        if blood > 0.5 and 40 < y < 58:
            return 'pink_terracotta' if blood < 0.72 else 'red_terracotta'
        if h - y < 1.7 or h - y > BAND - 1.5:
            return 'smooth_quartz'
        return 'white_wool' if (round(t * road.long) + y) % 3 else 'calcite'

    def plank(x, z, y):
        bow = 1.3 * math.sin(math.pi * y / 92)
        return 9.6 + bow <= abs(x - X) < 12.6 + bow and abs(z - Z) <= 7.4 and math.hypot(max(0, y - 84), z - Z) <= 7.6

    ways = {}
    for (x, z), (t, out) in where.items():
        mid = math.hypot(x - X, z - Z)
        under = [h for h in edges(t) if h <= TOP + 0.4]
        crown = 81 - (math.hypot((x - X) / 9.5, (z - Z) / 10) ** 2) * 7 + grain(x, 0, z, 2.5)
        for y in range(1, 93):
            r = lerp(finger, y)
            if plank(x, z, y):
                k.set(x, y, z, 'stripped_oak_wood' if (z * 5 + (x > X) * 3) % 7 < 4 else 'oak_planks' if y % 9 else 'stripped_spruce_wood')
            elif out <= -1.2 and mid <= r and y < 78:
                k.set(x, y, z, 'air')
            elif out <= -1.2 and mid <= r + 1.2 and y < 78:
                # The skin's own print: loops at the tip on the side it felt with, creases at the joints and a smooth place where the nail was.
                loops = math.hypot((x - X) * 1.4, y - 66) if z > Z + 1 and y > 56 else None
                nail = z < Z - 2 and abs(x - X) < 4 and 60 < y < 75
                crease = min(abs(y - 25), abs(y - 51)) < 2.6 and y % 2
                k.set(x, y, z, 'smooth_quartz' if nail else 'pink_terracotta' if crease or (loops is not None and loops % 3 < 1.3) else 'white_terracotta')
            elif out <= -1.2 and y <= crown and abs(x - X) < 12 and not (out > -2.3 and grain(x, y, z, 1.6) > 0.35 and not any(-3 < h - y < BAND + 3 for h in under)):
                k.set(x, y, z, {'white_wool': 5, 'snow_block': 3, 'calcite': 1})
        for h in edges(t):
            if h > TOP + 0.4:
                continue
            crease = (round(t * road.long * 0.55) + round(h - turn(t) * PITCH) // 7 + 3) % 8 == 0
            for y in range(max(1, math.ceil(h - BAND)), math.ceil(h)):
                if -1.3 < out <= (1.9 if crease and y < h - 3 else 0.9) or 0.9 < out <= 4.4 and y > h - 1.6 - (4.6 - out) * 0.9:
                    k.set(x, y, z, cloth(x, y, z, h))
            if 0.4 < out <= 4.4 and h > FOOT + 0.4:
                ways.setdefault((x, z), []).append(h)
    # A tear in it on the third turn. Somebody has laid a plank over it, and it is one plank.
    lay(k, ways, 'smooth_quartz', head=5)
    for (x, z), highs in ways.items():
        for h in highs:
            if 44 < h < 60 and abs(turn(where[(x, z)][0]) - 0.62) < 0.03:
                n = round(h * 2)
                for y in range(math.floor(h) - 6, math.floor(h) + 1):
                    k.set(x, y, z, 'air')
                if 2.0 < where[(x, z)][1] <= 3.1:
                    k.set(x, math.ceil(n / 2) - 1, z, slabs('oak', 'bottom' if n % 2 else 'top'))

    # what is left on the roll. The bandage comes off it over the ground and is where one starts. Somebody sleeps in the core
    rx, ry, rz, rr = X + 33, 8, Z + 19, 7.6
    for p in cells((rx - 9, 0, rz - 6, rx + 9, 17, rz + 6), lambda x, y, z: math.hypot(x - rx, y - ry) <= rr and abs(z - rz) <= 5):
        d = math.hypot(p[0] - rx, p[1] - ry)
        a = math.atan2(p[1] - ry, p[0] - rx) / TAU
        k.set(*p, 'air' if d < 3.4 else 'oak_planks' if d < 4.4 else 'smooth_quartz' if abs(p[2] - rz) > 4 and (d + a) % 1.7 < 0.8 else 'white_wool' if (p[0] + p[1] + p[2]) % 3 else 'calcite')
    for x in range(rx - 3, rx + 4):
        for z in range(rz - 5, rz + 6):
            if k.empty(x, 5, z):
                k.set(x, 5, z, 'oak_planks')
    k.bed(rx, 6, rz - 1, 'north', 'white').set(rx - 2, 6, rz - 2, 'barrel[facing=up]').set(rx - 2, 7, rz - 2, LAMP).set(rx + 2, 6, rz - 2, 'white_wool').set(rx + 2, 6, rz + 1, 'oak_stairs[facing=east]')
    for i in range(6):
        for w in (-1, 0, 1):
            k.set(rx + w, 5 - i, rz + 6 + i, 'oak_stairs[facing=north]').fill(rx + w, 0, rz + 6 + i, rx + w, 4 - i, rz + 6 + i, 'oak_planks') if i < 5 else None
    tail = smooth([(rx - 3, 0.6, rz), (X + 21, 0.6, Z + 23), (X + 8, 0.6, Z + 21), (X - 6, 0.6, Z + 19), (X - 11, 0.6, Z + 13)], 12)
    for a, b in zip(tail, tail[1:]):
        q = math.dist(a, b)
        nx, nz = -(b[2] - a[2]) / q, (b[0] - a[0]) / q
        for w in range(-10, 11):
            x, z = round(a[0] + nx * w / 2), round(a[2] + nz * w / 2)
            k.set(x, 0, z, 'smooth_quartz' if abs(w) > 8 else 'white_wool' if (x + z) % 3 else 'calcite')

    # the way in, between the planks, where the padding has been pulled out
    for z in range(Z, Z + 17):
        for x in range(X - 3, X + 4):
            k.set(x, 0, z, 'oak_planks' if abs(x - X) < 3 else 'white_wool')
            if abs(x - X) < 3:
                k.air(x, 1, z, x, 5 if abs(x - X) < 2 else 4, z)
            else:
                for y in range(1, 6):
                    if not k.empty(x, y, z):
                        k.set(x, y, z, 'stripped_oak_wood' if z % 4 == 0 else 'white_wool')
    k.fill(X - 3, 6, Z + 8, X + 3, 6, Z + 9, 'stripped_oak_log[axis=x]')
    spill(k, X + 4, Z + 13, X + 12, Z + 19, 1, ('white_wool', 'snow_block', 'white_carpet'), 9, 'padding')

    # the rooms at the joints. Every floor is half a floor, so from below one sees all the way to the tip
    k.disc(X, 0, Z, 7, 'oak_planks')
    floors = ((13, 1, 5.8), (26, -1, 6.4), (39, 1, 5.4), (51, -1, 6.2))
    for y, side, r in floors:
        for x in range(X - 7, X + 8):
            for z in range(Z - 7, Z + 8):
                if math.hypot(x - X, z - Z) <= r + 0.6 and (x - X) * side >= -1:
                    k.set(x, y, z, 'oak_planks')
        for z in range(Z - 6, Z + 7):
            if k.empty(X - side, y + 1, z):
                k.set(X - side, y + 1, z, 'oak_fence')
    for i, (y0, y1) in enumerate(((1, 13), (14, 26), (27, 39), (40, 51))):
        s = -1 if i % 2 == 0 else 1
        z = Z + 4 * s
        k.air(X - 1, y1 + 1, z, X + 1, y1 + 2, z)
        for y in range(y0, y1 + 1):
            k.set(X, y, z + s, 'stripped_oak_wood').soft(X, y, z + 2 * s, 'white_wool').set(X, y, z, 'ladder[facing=%s]' % ('south' if s < 0 else 'north'))

    # the dressing station at the foot
    k.set(X - 4, 1, Z - 2, 'smoker[facing=east,lit=true]').set(X - 4, 1, Z - 1, 'crafting_table').set(X - 4, 1, Z, 'barrel[facing=up]').set(X - 4, 2, Z, 'white_candle[candles=3,lit=true]').shelves(X - 5, 1, Z + 2, 'east', 1, 2)
    k.bed(X + 4, 1, Z, 'south', 'white').set(X + 5, 1, Z - 1, 'barrel[facing=up]').set(X + 5, 2, Z - 1, LAMP)
    k.loot(X + 2, 1, Z - 4, 'south', kind='barrel').set(X + 3, 1, Z - 4, 'cauldron').set(X - 3, 1, Z - 4, 'white_wool')
    k.note(X - 3, 1, Z + 4, 'Splint Order', 'Fixation, two planks, minimum. Bound at the ends and in the middle. Do not remove until it has set.', 'Nobody wrote down what it was fixing. It has set.', facing='north')
    # sleeping, on the first floor and at the first joint
    k.bed(X + 3, 14, Z + 1, 'east', 'light_gray').set(X + 4, 14, Z - 1, 'barrel[facing=up]').set(X + 4, 15, Z - 1, LAMP).set(X + 3, 14, Z - 3, 'white_wool')
    k.bed(X - 4, 27, Z + 1, 'west', 'white').set(X - 5, 27, Z - 1, 'barrel[facing=up]').set(X - 5, 28, Z - 1, LAMP).set(X - 4, 27, Z - 3, 'oak_slab[type=top]').set(X - 4, 28, Z - 3, 'potted_dead_bush').chair(X - 3, 27, Z - 3, 'west', 'oak_stairs')
    # stores, and at the second joint somebody who listened at the padding
    k.crates(X + 2, 40, Z - 2, 7, spread=2).set(X + 4, 40, Z + 2, 'white_wool').set(X + 4, 41, Z + 2, LAMP)
    k.set(X - 5, 52, Z - 1, 'oak_stairs[facing=west]').set(X - 4, 52, Z + 2, 'barrel[facing=up]').set(X - 4, 53, Z + 2, LAMP).loot(X - 3, 52, Z - 3, 'east', kind='barrel')
    k.note(X - 4, 52, Z - 2, 'What we heard', 'If you put your ear to the padding at the second joint you can hear it try to bend.', 'We have taken the ladder down from here to the tip. Nobody is to sleep above it.', facing='east')

    # the tip. The slit of the nail lets somebody in from the bandage, and the chest is under the nail
    for x in range(X - 6, X + 7):
        for z in range(Z - 6, Z + 7):
            if math.hypot(x - X, z - Z) <= lerp(finger, 68) + 0.5 and not (x > X and z > Z):
                k.set(x, 68, z, 'oak_planks')
    for i in range(0, 6):
        k.soft(X, 69, Z + i, 'oak_fence')
        if i < 3:
            k.soft(X + i, 69, Z, 'oak_fence')
    k.loot(X - 2, 69, Z + 2, 'north').set(X - 4, 69, Z, 'barrel[facing=up]').set(X - 4, 70, Z, LAMP)
    k.note(X + 3, 69, Z - 2, 'Under the nail', 'It is a good clean cut and it was made from the inside.', facing='west')
    door = min(edges(where[(X, Z - 13)][0]), key=lambda h: abs(h - 72))
    for z in range(Z - 14, Z - 3):
        y = round(69 + (math.ceil(door) - 69) * min(1.0, max(0, (Z - 5 - z) / 6)))
        for x in (X - 1, X):
            k.fill(x, y - 1, z, x, y - 1, z, 'smooth_quartz').air(x, y, z, x, y + 2, z)

    # the pin that holds it, brass, as long as a street is wide. Its point goes through the cloth and has come out of its cap
    BRASS = 'waxed_copper_block'
    o, into = outof((X - 2, 42.5, Z + 16), 0, 0, 13.5), turned((X - 2, 42.5, Z + 16), 0, 0, 13.5)
    line = lambda *q: [tuple(o(*p)) for p in q]  # noqa: E731
    wire(k, line((-17, -3, 0), (-8, -3, 0), (-4, -3.6, -4), (6, -4.4, -4), (10, -5, 0), (13, -5.4, 0.4)), 0.8, BRASS)
    wire(k, line((-17, 3, 0), (15, 3, 0)), 0.8, BRASS)
    wire(k, line(*((-17 - 3.4 * math.sin(a), 3.0 * math.cos(a), 0) for a in [i * math.pi / 8 for i in range(9)])), 0.8, BRASS)
    wire(k, line(*((-17 + 2.2 * math.cos(a), 2.2 * math.sin(a), -1.4) for a in [i * TAU / 10 for i in range(11)])), 0.7, BRASS)
    for p in cells((X + 4, 24, Z + 12, X + 24, 54, Z + 20), lambda x, y, z: brick((lambda q: (q[0] - 17, q[1] - 1, q[2]))(into(x, y, z)), 3.0, 5.2, 1.9, 1.6) <= 0):
        k.set(*p, 'waxed_cut_copper')

    # and the ends of it tied in a bow at the very top
    bx, by, bz = X, 70, Z + 13
    for s in (-1, 1):
        def loop(x, y, z):
            u, v = (x - bx) * s - 7.5, y - by - 3 - (x - bx) * s * 0.16
            return abs(math.hypot(u / 1.8, v) - 3.6) < 1.0 and abs(z - bz - 1.0) < 1.6
        for p in cells((bx - 18, by - 12, bz - 3, bx + 18, by + 12, bz + 5), loop):
            k.set(*p, 'smooth_quartz' if p[2] > bz + 1 else 'white_wool')
        for p in cells((bx - 18, by - 2, bz - 1, bx + 18, by + 12, bz + 1), lambda x, y, z: math.hypot(((x - bx) * s - 7.5) / 1.8, y - by - 3 - (x - bx) * s * 0.16) < 3.0):
            k.set(*p, 'light_gray_wool')
        for i in range(28):
            q = i / 2
            for w in range(4):
                k.set(bx + s * (1 + q * 0.5 + w), by - q, bz + (2 if i > 10 else 1), 'smooth_quartz' if w in (0, 3) else 'white_wool')
    k.ball(bx, by + 2.5, bz + 1, 2.8, 'white_wool')
    for s in (-1, 1):
        k.print_('TOP', X + s * 13, 2, Z, 'east' if s > 0 else 'west', 'dark_oak_planks')
    ground(k, FLOOR, lambda x, z: min(math.hypot((x - X) / 27, (z - Z) / 27), math.hypot((x - rx + 5) / 20, (z - rz) / 15)), 4)
    k.finish(ground=LAT)
    return k


# the marrow press

def marrow_press(c):
    k = Big(c.build('insidebone_marrow_press', (90, 80, 54), 'a syringe as long as a street, held at a slant in a timber cradle. The crew drove it with a screw and lived on a raft in the bubble that always stays at the top. The rest of it is '
                      'full of marrow, and there is something in the nose of it'))
    seed(k, 'press')
    Z, OX, OY = 27, 11, 5
    GLASS, RUBBER, WHITE, STEEL = 'glass', {'black_concrete': 4, 'gray_concrete': 1}, 'white_concrete', {'iron_block': 4, 'light_gray_concrete': 1}
    LEVEL = OY + 29
    into = turned((OX, OY, Z), 0, 0, 45)
    cone = [(18, 2.8), (20, 3.6), (24, 4.4), (28.5, 9.6), (61, 9.6)]
    for x in range(OX - 6, 90):
        for y in range(1, 80):
            for z in range(Z - 16, Z + 17):
                u, v, w = into(x, y, z)
                r = math.hypot(u, w)
                a = math.atan2(w, u)
                what = None
                if 0 <= v < 18 and r <= 1.15 and u < v * 0.5:
                    what = STEEL
                elif 18 <= v <= 60.5 and r <= lerp(cone, v):
                    R = lerp(cone, v)
                    inner = r <= R - (1.75 if v < 24 else 2.3 if v < 30 else 1.45)
                    if v < 20 or not inner and v < 24.6:
                        what = 'cyan_concrete' if round(a * 6) % 2 else 'light_blue_concrete'
                    elif not inner:
                        mark = abs(a - 1.57) < 0.5 and v > 30 and round(v) % 3 == 0 and v < 58 and (a > 1.4 or round(v) % 9 == 0)
                        what = 'black_concrete' if mark else 'sea_lantern' if v < 27 and round(a * 5) % 5 == 0 else 'red_stained_glass' if y <= LEVEL and v < 46 else GLASS
                    elif 46 <= v < 50.5:
                        what = 'gray_concrete' if round(v) == 48 and r > 7 else RUBBER
                    elif v >= 50.5:
                        what = WHITE if (abs(u) < 0.9 or abs(w) < 0.9) and r < 7 else 'air'
                    else:
                        what = 'water' if y <= LEVEL else 'air'
                elif 60.5 < v < 77 and (abs(u) < 0.9 or abs(w) < 0.9) and r < 7:
                    what = WHITE
                elif 77 <= v < 80 and r <= 11 - 0.8 * (abs(v - 78.4) > 1):
                    what = WHITE if r > 9.6 or r < 3 or round(a * 8 / TAU * 2) % 2 else 'smooth_quartz'
                elif 80 <= v < 97:
                    turn = (v + a / TAU * 4) % 4
                    what = 'stripped_dark_oak_wood' if r <= 2.1 else 'dark_oak_planks' if r <= 3.1 and turn < 1.7 else None
                if 58.8 <= v < 61 and r > 8.4 and (u / 11.5) ** 2 + (w / 14.5) ** 2 <= 1:
                    what = WHITE
                if what:
                    k.set(x, y, z, what)

    # the timber it lies in: four trestles, and a stair that goes up beside it all the way
    def feet(x):
        return x - OX + 5
    n = 66
    last = None
    for s in (15, 31, 47, 64):
        x = OX + s
        low = OY + s - 14 if s < 60 else OY + s - 5
        for dx in (0, 1):
            at = bent(k, x + dx, Z - 12, Z + 11, Z - 13 - s // 9, Z + 12 + s // 9, feet(x) - 3, max(5, low + 5), every=16)
        for z in range(Z - 14, Z + 12):
            k.soft(x, low - 1, z, 'stripped_spruce_log[axis=z]').soft(x + 1, low - 1, z, 'stripped_spruce_log[axis=z]')
            for dx in (0, 1):
                up = next((y for y in range(low, low + 11) if not k.empty(x + dx, y, z)), None)
                if up and abs(z - Z) < 9:
                    k.fill(x + dx, low, z, x + dx, up - 1, z, 'spruce_planks')
        if last:
            for side in (0, 1):
                for y in range(16, 66, 16):
                    a, b = (last[0] + 1, y, last[1](side, y)), (x, y, at(side, y))
                    if y < (last[2], last[3])[side]:
                        tie(k, a, b, 'stripped_spruce_log[axis=x]')
                    if y < (last[2], last[3])[side] + 12:
                        tie(k, (last[0] + 1, max(1, y - 15), last[1](side, y - 15)), b, 'spruce_planks')
        last = x, at, feet(x) - 3, low + 5
    k.flight(OX - 4, 1, Z - 13, 'east', n, 2, 'spruce_stairs')
    for i in range(n):
        x, y = OX - 4 + i, 1 + i
        k.set(x, y, Z - 14, 'stripped_spruce_log[axis=x]').set(x, y + 1, Z - 14, 'spruce_fence')
        if i > 3:
            k.set(x, y - 2, Z - 14, 'spruce_planks')
        if i % 9 == 4:
            k.set(x, y + 2, Z - 14, 'spruce_fence').set(x, y + 3, Z - 14, LAMP)

    # the hatch and the raft in the bubble
    hx = OX + 29
    hy = feet(hx)
    k.fill(hx, hy - 1, Z - 11, hx + 2, hy - 1, Z - 8, 'spruce_planks').air(hx, hy, Z - 11, hx + 2, hy + 3, Z - 8)
    for x in (hx - 1, hx + 3):
        for y in range(hy - 1, hy + 4):
            if not k.empty(x, y, Z - 9):
                k.set(x, y, Z - 9, WHITE)
    for x in range(OX + 21, OX + 34):
        for z in range(Z - 8, Z + 6):
            if k.name(x, LEVEL, z) == 'water' and (x < OX + 32 or z < Z + 2) and not (x < OX + 24 and z > Z) and math.hypot(x - OX - 27, (z - Z + 1) * 0.9) < 8.4:
                k.set(x, LEVEL, z, 'spruce_planks' if x % 3 else 'stripped_spruce_log[axis=z]')
    y = LEVEL + 1
    rx = OX + 25
    k.bed(rx + 1, y, Z + 2, 'south', 'red').bed(rx + 3, y, Z + 2, 'south', 'white').set(rx + 2, y, Z + 3, 'barrel[facing=up]').set(rx + 2, y + 1, Z + 3, LAMP)
    k.set(rx - 1, y, Z - 1, 'smoker[facing=east,lit=true]').set(rx - 1, y, Z - 2, 'crafting_table').set(rx - 1, y, Z - 3, 'cauldron')
    k.table(rx + 2, y, Z - 1, 2, 1, 'spruce', ('candle[candles=2,lit=true]',)).chair(rx + 4, y, Z - 1, 'west')
    k.loot(rx + 1, y, Z - 5, 'south', kind='barrel')
    k.note(rx + 6, y, Z - 2, 'The Bubble', 'There is always one bubble. We live in it. The raft goes where it goes.', 'Something shines down in the nose. Whoever wants it has to hold their breath, and it is further than it looks.', facing='west')

    # the nose. The chest stands in the hub over the needle
    best = None
    for x in range(OX + 10, OX + 22):
        for y in range(OY + 10, OY + 22):
            u, v, w = into(x, y, Z)
            if abs(u) < 0.8 and 20.4 < v < 22 and k.name(x, y, Z) == 'water':
                best = best or (x, y, Z)
    k.loot(*best, 'east')

    # the wheel at the upper end and the floor one turns it from
    px, py = OX + 60, feet(OX - 4 + n) - 1
    for x in range(px + 1, px + 15):
        for z in range(Z - 13, Z + 11):
            near = math.hypot(x - px - 3, z - Z)
            if near > 5.4 and (x - px < 13 or abs(z - Z) < 9):
                k.soft(x, py, z, 'spruce_planks' if (x + 1) % 5 else 'stripped_spruce_log[axis=z]')
    for x in range(px + 1, px + 16):
        for z in range(Z - 14, Z + 13):
            if k.empty(x, py, z) and math.hypot(x - px - 3, z - Z) > 6.5 and any(k.name(x + a, py, z + b) in ('spruce_planks', 'stripped_spruce_log') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and x > px + 1:
                k.set(x, py, z, 'stripped_spruce_wood').set(x, py + 1, z, 'spruce_fence')
    for z in (Z - 12, Z + 10):
        tie(k, (px + 13, py - 1, z), (OX + 65, py - 9, z), 'spruce_planks')
    k.lamp(px + 12, py + 1, Z - 12, 3, 'spruce_fence', foot='stripped_spruce_wood').lamp(px + 12, py + 1, Z + 9, 3, 'spruce_fence', foot='stripped_spruce_wood')
    v = 90
    k.lump((OX + 40, 40, Z - 14, 89, 79, Z + 14), lambda x, y, z: (lambda q: min(torus((q[0], q[1] - v, q[2]), 7.6, 1.15), min(rod((q[0], q[1] - v, q[2]), (-10.5 * math.cos(a), 0, -10.5 * math.sin(a)), (10.5 * math.cos(a), 0, 10.5 * math.sin(a)), 0.85)
                                                                                                                                   for a in (0.2, 0.985, 1.77, 2.556))))(into(x, y, z)), lambda x, y, z: 'dark_oak_planks' if math.hypot(*into(x, y, z)[::2]) < 9 else 'stripped_dark_oak_wood')
    k.loot(px + 12, py + 1, Z - 9, 'west', kind='barrel').crates(px + 9, py + 1, Z + 7, 6, spread=2)
    k.note(px + 7, py + 1, Z - 13, 'Press Sheet', 'Marrow in, pressed, barrelled. A barrel an hour. Do not put your hand under the screw to check it is clear.',
           'The screw is down. We turned it back up. It was down again in the morning, and the vat was fuller.', facing='south')

    # the vat under the needle and the yard where the barrels were filled
    k.drum(OX, 1, 4, Z, 6, 'spruce_planks', 'water', 8, 'stripped_spruce_log[axis=y]').disc(OX, 1, Z, 5, 'red_terracotta').disc(OX, 0, Z, 6, 'spruce_planks')
    for y in (2, 4):
        for i in range(60):
            a = TAU * i / 60
            if k.name(OX + 6 * math.cos(a), y, Z + 6 * math.sin(a)) == 'spruce_planks':
                k.set(OX + 6 * math.cos(a), y, Z + 6 * math.sin(a), 'polished_deepslate' if y == 2 else 'spruce_planks')
    k.flight(OX - 1, 1, Z + 10, 'north', 3, 2, 'spruce_stairs', 'spruce_planks').fill(OX - 1, 3, Z + 7, OX, 3, Z + 7, 'spruce_planks')
    for x, z, h in ((26, Z + 7, 2), (27, Z + 9, 1), (29, Z + 6, 3), (30, Z + 8, 2), (32, Z + 7, 1), (33, Z + 9, 2), (35, Z + 5, 1), (46, Z - 6, 2), (47, Z - 5, 1), (48, Z - 7, 3), (50, Z - 6, 2), (52, Z - 5, 1)):
        for y in range(h):
            k.soft(x, 1 + y, z, 'barrel[facing=%s]' % k.rng.choice(('up', 'south', 'east')))
    k.table(40, 1, Z - 1, 4, 2, 'spruce', ('lantern', 'red_candle[candles=2,lit=true]')).set(45, 1, Z, 'grindstone[face=floor,facing=east]').set(39, 1, Z + 3, 'crafting_table').set(38, 1, Z + 3, 'smithing_table').chair(42, 1, Z + 2, 'north')
    for x, z in ((24, Z - 2), (36, Z + 8), (54, Z), (64, Z + 6), (58, Z - 8)):
        k.lamp(x, 1, z, 3, 'spruce_fence', foot='stripped_spruce_log[axis=y]')
    for x, z, r in ((19, Z + 9, 3.0), (62, Z - 3, 3.6), (44, Z + 10, 2.4)):
        k.ball(x, r * 0.62, z, r, lambda x, y, z: MARROW if (x + y + z) % 7 == 0 else 'white_wool') if False else k.lump((x - 4, 1, z - 4, x + 4, 7, z + 4), lambda a, b, d, x=x, z=z, r=r: math.dist((a, b, d), (x, r * 0.7, z)) - r + grain(a, b, d, 1.5) * 0.5, lambda a, b, d: 'red_wool' if grain(a, b, d, 2.5) > 0.42 else 'white_wool')
    ground(k, FLOOR, lambda x, z: max(abs(x - 44) / 46, abs(z - Z) / 26), 5)
    for x in range(90):
        for z in range(54):
            if k.name(x, 0, z).startswith('insidebone') and grain(x, 0, z, 6) > 0.45:
                k.set(x, 0, z, MARROW)
    flip(k)
    k.finish(ground=LAT)
    return k


# the dig face

def dig_face(c):
    k = Big(c.build('insidebone_dig_face', (88, 66, 72), 'three marrow bones on a board, as they were sent up when the canteen asked for samples. The tallest has been dug from the top down and the crew lived in it on the way. The spoon still leans on '
                    'it. From the face a crawl goes on through the board, and nobody wrote that down'))
    seed(k, 'dig')
    BX, BZ, TOP = 46, 35, 3
    A, B, C = (28, 23, 12.0, 43), (64, 47, 10.0, 24), (64, 20, 9.0, 16)
    RED = {MARROW: 6, 'nether_wart_block': 2, 'red_concrete': 1}
    CRUMB, CRUST = {'smooth_sandstone': 4, 'birch_planks': 2, 'stripped_birch_wood': 1}, {'brown_terracotta': 4, 'stripped_spruce_wood': 1}
    # the board, with a groove for what runs out and a hole in its handle
    rim, grip = around(soft_box(BX, BZ, 34, 28, 13)), around(soft_box(10, BZ, 9, 7, 5))
    for x in range(88):
        for z in range(72):
            out = min(rim(x, z)[1], grip(x, z)[1])
            hole = 3.4 - math.hypot(x - 7, z - BZ)
            for y in range(TOP + 1):
                if max(out, hole) <= (TOP - y) * 0.75 + (0.6 if y == 0 else 0):
                    w = (z + round(2.4 * math.sin(x * 0.06 + 1))) % 12
                    k.set(x, y, z, 'spruce_planks' if w == 0 else 'stripped_dark_oak_log[axis=x]' if w < 6 else 'dark_oak_planks')
            if -6 < rim(x, z)[1] < -4 and x > 16:
                k.set(x, TOP, z, RED)

    # the bones
    def bone(spot, fill):
        cx, cz, big, top = spot
        for x in range(math.floor(cx - big - 3), math.ceil(cx + big + 4)):
            for z in range(math.floor(cz - big - 3), math.ceil(cz + big + 4)):
                a, r = math.atan2(z - cz, x - cx), math.hypot(x - cx, z - cz)
                for y in range(TOP + 1, top + 1):
                    R = big * (1 + 0.05 * math.sin(2 * a + cx) + 0.035 * math.sin(3 * a + 1)) + 1.1 * math.exp(-(y - TOP - 1) / 2.5) + 0.9 * math.exp(-(top - y) / 2.0)
                    if r > R:
                        continue
                    if r > R - 3.6:
                        g = grain(x, y, z, 3)
                        k.set(x, y, z, (LAT if r < R - 2.6 else CORTEX) if y == top else 'smooth_sandstone' if g > 0.42 and y > top - 9 else 'white_terracotta' if g < -0.6 else {CORTEX: 4, 'calcite': 2, 'bone_block[axis=y]': 1} if r > R - 1.3 else LAT)
                    else:
                        k.set(x, y, z, fill(x, y, z, r, R - 3.6))
    ORES = ('cc:insidebone_trabecite_ore', 'cc:insidebone_haemgold_ore', 'cc:insidebone_splintstone_ore', 'cc:insidebone_knitglass_ore')

    def dug(x, y, z, r, inner):
        if y > 5:
            return 'air'
        return ORES[(x * 3 + z) % 4] if y == 5 and (x * 7 + z * 5) % 11 == 0 else RED
    bone(A, dug)
    bone(B, lambda x, y, z, r, inner: RED)
    bone(C, lambda x, y, z, r, inner: RED)
    for cx, cz, big, top in (B, C):
        k.lump((cx - 9, top - 1, cz - 9, cx + 9, top + 3, cz + 9), lambda x, y, z, cx=cx, cz=cz, big=big, top=top: y - top - 1.9 * (1 - (math.hypot(x - cx, z - cz) / (big - 3.4)) ** 2) - 0.5 * grain(x, 0, z, 2),
               lambda x, y, z, cx=cx, cz=cz, big=big: ({'brown_terracotta': 3, 'red_terracotta': 2, 'nether_wart_block': 2} if math.hypot(x - cx, z - cz) < big - 3.2 else None))

    # the tall one: a stair round the wall, three floors on the way and a crack for a door
    ax, az = A[0], A[1]
    helix(k, ax, az, 5.6, 8.6, 6, 44, 'smooth_sandstone_slab', turn=0.55, per=10, under=LAT)
    for y in (13, 23, 33):
        for x in range(ax - 6, ax + 7):
            for z in range(az - 6, az + 7):
                r = math.hypot(x - ax, z - az)
                if 1.7 < r < 5.5:
                    k.set(x, y, z, 'oak_planks' if (x + y) % 4 else 'stripped_oak_log[axis=z]')
    for x in range(ax - 5, ax + 6):
        for y in range(23, 44):
            for z in range(az + 7, az + 16):
                mid = ax - 1 + 1.3 * math.sin(y * 0.55) - (y - 23) * 0.08
                if abs(x - mid) <= max(0.45, 1.9 - (y - 24) * 0.075) and y > 23:
                    if k.name(x, y, z) != 'smooth_sandstone_slab':
                        k.set(x, y, z, 'air')
    k.fill(ax - 3, 23, az + 5, ax + 1, 23, az + 15, 'oak_planks')
    # at the face
    for x, z in ((ax - 4, az - 3), (ax + 3, az - 4)):
        k.fill(x, 6, z, x, 9, z, 'stripped_oak_log[axis=y]')
    k.fill(ax - 4, 10, az - 4, ax + 3, 10, az - 3, 'stripped_oak_log[axis=x]').set(ax, 9, az - 4, HANG)
    k.note(ax - 2, 6, az + 2, 'Face Log', 'Day 31. Marrow at the face, warm and good. Took six barrels. The tunnel was open at the end of the shift.', 'Day 32. The tunnel was shut at the start of it. Pale and smooth like a scar. We dug through. Day 33. The same.',
           'Day 40. We have stopped going in from the side. We go in from the top now and it lets us.', facing='north')
    k.set(ax - 5, 6, az, 'barrel[facing=up]').set(ax - 5, 7, az, 'barrel[facing=east]').set(ax - 5, 6, az + 1, 'barrel[facing=up]').loot(ax + 1, 6, az - 5, 'south', kind='barrel').set(ax + 4, 6, az + 3, 'crafting_table').set(ax + 4, 7, az + 3, LAMP)
    # the lowest bunks. The wall has grown over them with the blankets still on
    for x, z, way in ((ax - 4, az - 2, 'west'), (ax - 4, az + 1, 'west'), (ax + 3, az - 1, 'east')):
        k.bed(x, 14, z, way, 'white')
        dx = -1 if way == 'west' else 1
        k.lump((x - 5, 13, z - 4, x + 5, 19, z + 4), lambda a, b, d, x=x, z=z, dx=dx: math.dist((a, b * 1.1, d), (x + dx * 2.6, 14.6 * 1.1, z)) - 2.7 - 0.4 * grain(a, b, d, 1.3), {CALLUS: 3, CORTEX: 2}, soft=True)
    k.set(ax + 1, 14, az + 4, 'barrel[facing=up]').set(ax + 1, 15, az + 4, LAMP).set(ax + 2, 14, az - 4, 'white_wool')
    # where one comes in, and the mess over it
    k.shelves(ax - 3, 24, az - 5, 'south', 3, 2).set(ax + 4, 24, az - 1, 'barrel[facing=up]').set(ax + 4, 25, az - 1, LAMP).set(ax + 4, 24, az, 'barrel[facing=west]').set(ax - 5, 24, az + 1, 'crafting_table')
    k.table(ax - 4, 34, az - 3, 2, 2, 'oak', ('candle[candles=3,lit=true]', 'cake')).chair(ax - 4, 34, az - 4, 'south', 'oak_stairs').chair(ax - 3, 34, az - 1, 'north', 'oak_stairs').set(ax + 3, 34, az - 3, 'smoker[facing=west,lit=true]').set(ax + 4, 34, az - 2, 'barrel[facing=up]')
    k.set(ax + 4, 34, az + 1, 'white_wool').set(ax + 4, 34, az + 2, 'barrel[facing=up]').set(ax + 4, 35, az + 2, LAMP)

    # the spoon. Its bowl is in the second bone and its handle lies over the rim of the first and out over the hole
    d = math.hypot(A[0] - B[0], A[1] - B[1])
    ux, uz = (A[0] - B[0]) / d, (A[1] - B[1]) / d
    STEEL = {'iron_block': 5, 'light_gray_concrete': 1}

    def on(s, high):
        return B[0] + ux * s, high, B[1] + uz * s
    high = lambda s: 27.0 + (s - 5) * (45.4 - 27.0) / (d - 10.5 - 5)  # noqa: E731
    for x in range(B[0] - 12, B[0] + 13):
        for z in range(B[1] - 12, B[1] + 13):
            s, w = (x - B[0]) * ux + (z - B[1]) * uz + 0.5, -(x - B[0]) * uz + (z - B[1]) * ux
            e = math.hypot(s / 8.0, w / 4.4)
            if e <= 1.08:
                k.air(x, 24, z, x, 29, z).set(x, 24, z, RED if e < 0.78 else STEEL)
                if e >= 0.78:
                    k.fill(x, 25, z, x, 26 + (s > 3), z, STEEL)
    climb(k, [on(4.5, 26.8), on(d - 10.5, 45.4), on(d + 7, high(d + 7))], 3.0, 'smooth_stone', under='iron_block', head=4)
    ex, ey, ez = on(d + 9, high(d + 7))
    for x in range(int(ex) - 5, int(ex) + 7):
        for z in range(int(ez) - 5, int(ez) + 7):
            r = math.hypot(x - ex, z - ez)
            if r <= 4.3:
                k.set(x, round(ey) - 1, z, 'iron_block' if r > 3.2 else 'smooth_stone')
                k.air(x, round(ey), z, x, round(ey) + 3, z)
                if r > 3.5 and (x - ex) * ux + (z - ez) * uz > -2:
                    k.set(x, round(ey), z, 'smooth_stone_slab[type=bottom]')
    k.set(ex - 1, round(ey), ez - 2, 'oak_stairs[facing=north]').set(ex, round(ey), ez - 2, 'oak_stairs[facing=north]').loot(round(ex) - 3, round(ey), round(ez), 'east', kind='barrel').set(ex - 2, round(ey), ez + 2, LAMP)
    # what the hoist hangs from is the spoon
    top = next(y for y in range(63, 20, -1) if not k.empty(ax, y, az))
    low = next(y for y in range(top - 1, 20, -1) if k.empty(ax, y, az))
    k.fill(ax, 10, az, ax, low, az, CHAIN).set(ax, 9, az, 'cauldron').set(ax, 43, az, 'iron_block')
    k.note(B[0] + 5, over(k, B[0] + 5, B[1] + 2, 20, 12), B[1] + 2, 'Sent up', 'The canteen asked for samples. This is how they went up. Nobody has sent the board back.', 'There is toast. It was put on when we left and it is still warm.', facing='west')
    put(k, B[0] + 3, B[1] + 5, LAMP, 20, 12)
    put(k, B[0] - 3, B[1] + 5, 'white_wool', 20, 12)
    k.air(35, 3, 22, 35, 3, 23)

    # the crawl through the board, and the short one, which looks as if nobody had touched it
    for i, x in enumerate(range(ax + 2, 67)):
        z = 23 - (1 if x > 45 else 0) - (1 if x > 53 else 0)
        for w in (0, -1):
            if i < 5:
                k.set(x, 5 - i, z + w, 'oak_stairs[facing=west]').air(x, 6 - i, z + w, x, 8, z + w)
            else:
                k.set(x, 0, z + w, 'spruce_planks').air(x, 1, z + w, x, 2, z + w)
            if x in (46, 54):
                k.air(x, 1, z + w + 1, x, 2, z + w + 1).set(x, 0, z + w + 1, 'spruce_planks')
    cx, cz = C[0], C[1]
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7):
            r = math.hypot(x - cx, z - cz)
            for y in range(4, 12):
                if r * r + ((y - 4) * 0.72) ** 2 <= 5.3 ** 2:
                    k.set(x, y, z, 'air')
    k.air(66, 1, 21, 66, 3, 21).ladder(66, 21, 1, 3, 'west')
    k.air(cx + 4, 4, cz, cx + 10, 5, cz).set(cx + 8, 4, cz, 'iron_door[facing=east,half=lower]').set(cx + 8, 5, cz, 'iron_door[facing=east,half=upper]').set(cx + 7, 5, cz + 1, 'air')
    k.set(cx + 7, 4, cz + 1, 'air').set(cx + 7, 5, cz + 1, 'stone_button[face=wall,facing=west]').set(cx + 8, 5, cz + 1, CORTEX).set(cx + 8, 4, cz + 1, CORTEX)
    k.bed(cx - 3, 4, cz + 2, 'south', 'red').loot(cx - 4, 4, cz - 1, 'east').set(cx - 2, 4, cz - 4, 'barrel[facing=up]').set(cx - 2, 5, cz - 4, 'candle[candles=2,lit=true]').set(cx - 1, 4, cz + 4, 'white_wool').set(cx, 4, cz - 4, 'oak_stairs[facing=north]')
    k.note(cx + 2, 4, cz + 3, 'Room', 'It shut behind me at six. It has been good to me since. There is room here and it is warm.', 'The door opens from in here. It always did.', facing='north')

    # toast. One slice leans on the tall bone and is the way up, and the crew has made its camp under it
    into = turned((ax - 1, TOP + 1.5, 57), 0, -45, 0)

    def slice_(u, v, w, a=8.0, h=27.5, t=2.0):
        top = h - 2.6 + 2.6 * math.sin(min(1.0, abs(u) / a) * math.pi) - max(0.0, abs(u) - a + 2.4) ** 2 * 0.5
        waist = a - 0.9 * math.exp(-((v - h * 0.66) / 2.6) ** 2)
        return max(abs(u) - waist, -v, v - top, abs(w) - t)
    k.lump((ax - 11, 4, 32, ax + 10, 34, 64), lambda x, y, z: slice_(*into(x, y, z)) if math.hypot(x - ax, z - az) > 12.4 or y > 43 else 9,
           lambda x, y, z: (lambda q: CRUST if slice_(q[0], q[1], 0) > -1.3 else 'terracotta' if grain(x, y, z, 3) > 0.62 else CRUMB)(into(x, y, z)))
    for i in range(20):
        for x in range(ax - 3, ax + 2):
            k.air(x, 5 + i, 59 - i, x, 9 + i, 59 - i).set(x, 4 + i, 59 - i, 'smooth_sandstone_stairs[facing=north]').soft(x, 3 + i, 59 - i, CRUMB)
    k.air(ax - 3, 24, 34, ax + 1, 27, 40)
    y = TOP + 1
    k.bed(ax - 6, y, 41, 'north', 'red').bed(ax - 4, y, 41, 'north', 'white').bed(ax + 4, y, 41, 'north', 'white').set(ax - 5, y, 40, 'barrel[facing=up]').set(ax - 5, y + 1, 40, LAMP).set(ax + 3, y, 40, 'barrel[facing=up]').set(ax + 3, y + 1, 40, 'potted_dead_bush')
    k.table(ax - 1, y, 44, 3, 2, 'oak', ('candle[candles=2,lit=true]', '', 'cake'), 'oak_stairs').set(ax + 6, y, 45, 'smoker[facing=west,lit=true]').set(ax + 6, y, 46, 'crafting_table').set(ax - 7, y, 45, 'barrel[facing=east]').set(ax - 7, y + 1, 45, 'barrel[facing=up]').set(ax - 7, y, 46, 'white_wool')
    k.lamps(12, (ax - 4, 43), (ax + 3, 44)).loot(ax - 7, y, 48, 'east', kind='barrel')
    # and one lies flat, with butter on it and a piece bitten out
    fx, fz = 45, 55
    for x in range(fx - 9, fx + 9):
        for z in range(fz - 9, fz + 7):
            e = slice_(x - fx, z - fz + 8.5, 0, 7.0, 15.0)
            bite = min(math.hypot(x - fx - 7 + i * 2.4, z - fz + 5.5 - i * 2.6) - 2.6 for i in (-1, 0, 1, 2))
            if e <= 0 and bite > 0:
                for y in (4, 5, 6):
                    k.set(x, y, z, CRUST if e > -1.2 else CRUMB)
    k.fill(fx - 5, 7, fz - 2, fx - 1, 8, fz + 2, 'yellow_terracotta').fill(fx - 5, 8, fz - 2, fx - 2, 8, fz + 1, 'yellow_wool')
    for x, z, h in ((fx + 7, fz + 4, 2), (fx + 8, fz + 4, 1), (fx + 5, fz - 7, 1), (fx + 9, fz - 5, 1), (fx + 8, fz - 1, 2)):
        k.fill(x, 4, z, x, 3 + h, z, CRUMB)

    # salt, and something green so that it looks looked after
    cubes(k, ((47, 17, 1.6), (50, 22, 1.1), (44, 30, 1.9), (52, 34, 1.3), (47, 41, 1.0), (74, 36, 1.5), (20, 40, 1.2), (49, 12, 1.2), (74, 30, 1.0), (56, 32, 0.9), (17, 30, 1.4)), {'quartz_block': 3, 'smooth_quartz': 3, 'white_stained_glass': 1}, 4)
    for i, (tx, ty, tz, r) in enumerate(((75, 17, 45, 3.4), (77, 13, 39, 3.0), (71, 21, 37, 3.8), (78, 10, 48, 2.6))):
        root = (74 + i * 0.6, 4, 42 + i * 0.5)
        wire(k, smooth([root, ((root[0] + tx) / 2 + 0.8, ty * 0.55, (root[2] + tz) / 2), (tx, ty, tz)], 6), 0.55, {'moss_block': 2, 'green_terracotta': 1})
        for j in range(7):
            a = TAU * j / 7 + i
            k.lump((tx - 8, 4, tz - 8, min(87, tx + 8), ty + 7, tz + 8), lambda x, y, z, a=a, r=r, tx=tx, ty=ty, tz=tz: math.dist((x, y * 1.2, z), (tx + r * 0.72 * math.cos(a), (ty + 1.4 * math.sin(a * 3)) * 1.2, tz + r * 0.72 * math.sin(a))) - r * 0.52,
                   {'oak_leaves[persistent=true]': 3, 'azalea_leaves[persistent=true]': 2, 'moss_block': 1}, soft=True)

    # a napkin over the edge of the board, which is how one gets up on it
    for x in range(50, 71):
        for z in range(56, 72):
            edge = min(x - 50 + (z % 5 == 0), 70 - x + (z % 4 == 0))
            if edge < 0 or z < 57 + (x % 5 == 0):
                continue
            h = table([(56, 4), (61, 4), (63, 3), (65, 2), (67, 1), (69, 0), (72, 0)], z + 0.6 * math.sin(x * 0.5))
            for y in range(0, round(h) + 1):
                k.set(x, y, z, 'red_wool' if (x // 3 + (z - 56) // 3) % 2 == 0 or edge == 0 else 'white_wool')
    ground(k, FLOOR, lambda x, z: max(abs(x - 44) / 45, abs(z - 36) / 37), 4)
    k.finish(ground=LAT)
    return k


# the callus floor, the keeper's

def callus_floor(c):
    k = Big(c.build('insidebone_callus_floor', (106, 62, 106), 'the break. Two halves of a bone lie with their broken ends over a round floor of new bone, and a frame of steel pins and rods holds them where they have to be. One gets in at the knuckle of the '
                    'first half, up through the marrow, over the rods with the floor far below and down into the other'))
    seed(k, 'break')
    M, Q, OPEN = 53, math.sqrt(0.5), 21.5
    WHITE, RED = {CORTEX: 5, 'calcite': 2, 'bone_block[axis=y]': 1}, {MARROW: 6, 'nether_wart_block': 1, 'red_concrete': 1}
    STEEL, CARBON = {'iron_block': 5, 'light_gray_concrete': 1}, {'gray_concrete': 3, 'black_concrete': 2}

    def at(side, t, w):
        """A place t blocks from the middle along the bone, on the first half (-1) or the second (1), and w across it."""
        return M + (side * t - w) * Q, M + (side * t + w) * Q

    def frame(side, x, z):
        return ((x - M) + (z - M)) * Q * side, ((z - M) - (x - M)) * Q
    axis = lambda t: 11.5 + (48 - t) * 0.5  # noqa: E731
    feet = lambda t: 6 + (54 - t) * 0.5  # noqa: E731

    # the floor. What has healed is ringed like a tree and the seam is still open, with stitches in it
    for x in range(M - 24, M + 25):
        for z in range(M - 24, M + 25):
            r = math.hypot(x - M, z - M)
            if r <= OPEN + 1.5:
                s, w = frame(1, x, z)
                jag = 2.6 * (abs((w * 0.15) % 2 - 1) - 0.5) * 2 + 0.8 * math.sin(w * 1.1)
                vein = min(abs(s - jag - q * 4 * (abs(((w - o) * 0.22) % 2 - 1) - 0.3) - q * abs(w - o) * 0.62) + (0 if abs(w - o) < 15 and s * q > 2 else 9) for q, o in ((1, -9), (1, 8), (-1, 2), (-1, 15), (-1, -14)))
                k.set(x, 0, z, 'black_concrete' if abs(s - jag) < 4.6 and round(w) % 7 == 0 else MARROW if abs(s - jag) < 1.7 or vein < 0.6 else CORTEX if r % 6 < 1 else CALLUS)

    # the two halves
    for side in (-1, 1):
        for x in range(106):
            for z in range(106):
                t, w = frame(side, x, z)
                if t < 16 or abs(w) > 20:
                    continue
                for y in range(1, 40):
                    v, n = (48 - t) * 0.8944 + (y - 11.5) * 0.4472, (t - 48) * 0.4472 + (y - 11.5) * 0.8944
                    r, a = math.hypot(n, w), math.atan2(w, n)
                    big = table([(0, 10.4), (7, 9.4), (16, 8.7), (28, 9.6)], v)
                    if side < 0:
                        knob = min(math.dist((v, n, w), (-2.5, 0.4, q)) - 10.3 for q in (-6.6, 6.6))
                    else:
                        knob = min(math.dist((v, n, w), (-3.5, 0.8, -1.5)) - 11.2, math.dist((v, n, w), (4, 3.5, 9)) - 6.0)
                    end = 24.5 + 5.6 * abs(((a / TAU * 5 + side * 0.21) % 1) * 2 - 1) ** 1.3 + 1.6 * math.sin(a * 2 + side)
                    in_shaft = 0 <= v <= end and r <= big
                    if not in_shaft and knob > 0:
                        continue
                    deep = max(big - r if 0 <= v <= end else -9, -knob)
                    if deep < 1.7:
                        k.set(x, y, z, 'white_terracotta' if grain(x, y, z, 3) > 0.62 else WHITE)
                    elif v > 2 and r < 4.6 or knob < -7:
                        k.set(x, y, z, RED)
                    else:
                        k.set(x, y, z, LAT)

    # new bone: a rim of it round the floor, and more where the ends are
    def grown(x, z):
        r, a = math.hypot(x - M, z - M), math.atan2(z - M, x - M)
        s, w = frame(1, x, z)
        gap = min(abs((a - q + math.pi) % TAU - math.pi) for q in (-TAU / 8, TAU * 3 / 8))
        if r < OPEN + 0.4:
            return 0
        low = min(1.0, max(0.0, (gap - 0.30) / 0.22))
        tall = 5.5 + 3.2 * grain(x, 3, z, 5) + 2.0 * math.cos(a * 7)
        return tall * low * math.sin(math.pi * min(1.0, max(0.0, (r - OPEN) / 10.5))) ** 0.7
    for x in range(M - 34, M + 35):
        for z in range(M - 34, M + 35):
            h = grown(x, z)
            for y in range(1, round(h) + 1):
                k.soft(x, y, z, CORTEX if grain(x, y, z, 2) > 0.3 else 'bone_block[axis=y]' if y == round(h) and (x * 5 + z * 3) % 13 == 0 else CALLUS)
            if h > 0.5:
                k.soft(x, 0, z, CALLUS)

    def slide(side, marks, wide=4.4):
        """A tongue of new bone that comes out of a broken end and has set on its way down."""
        road = [at(side, t, w) + (y,) for t, w, y in marks]
        pts = smooth([(x, y, z) for x, z, y in road], 8)
        for x in range(106):
            for z in range(106):
                best = min(((math.hypot(x - p[0], z - p[2]), p[1]) for p in pts), default=(99, 0))
                if best[0] <= wide / 2 + 0.7:
                    top = round(best[1] - max(0, best[0] - wide / 2 + 0.4) * 1.5) - 1
                    for y in range(1, top + 1):
                        k.soft(x, y, z, CORTEX if grain(x, y, z, 2) > 0.35 else CALLUS)
                    if best[0] <= wide / 2 - 0.5:
                        k.air(x, top + 1, z, x, top + 4, z)
                        k.set(x, top, z, CALLUS)
        return pts
    slide(-1, [(25, 1.0, 20.5), (23.5, 6, 17), (25, 12, 11.5), (24, 18, 5), (22, 23, 1)])
    slide(1, [(25, -1.0, 20.5), (23.5, -6, 17), (25, -12, 11.5), (25, -17, 6.4)])

    # the first half: a door in the notch of the knuckle, a room, a way up through the marrow and a ladder out on its back
    def way(side, *marks):
        return [(at(side, t, w)[0], y, at(side, t, w)[1]) for t, w, y in marks]
    for side in (-1, 1):
        cx, cz = at(side, 51.5, 0)
        for x in range(int(cx) - 9, int(cx) + 10):
            for z in range(int(cz) - 9, int(cz) + 10):
                for y in range(6, 15):
                    if math.sqrt(((x - cx) / 6.7) ** 2 + ((z - cz) / 6.7) ** 2 + ((y - 6) / 8.2) ** 2) <= 1:
                        k.set(x, y, z, 'air')
                if math.hypot(x - cx, z - cz) <= 7:
                    k.set(x, 5, z, 'oak_planks' if (x + z) % 5 else 'stripped_oak_log[axis=x]')
        burrow(k, way(side, (50, 0, 8), (24, 0, 21)), 2.1, 'oak', high=4)
        climb(k, way(side, (54, 0, 6), (24, 0, 21)), 2.6, 'oak', under='oak_planks', head=0)
    burrow(k, way(-1, (68, 0, 1), (66, 0, 1), (56, 0, 6)), 1.6, None, high=4)
    climb(k, way(-1, (66, 0, 1), (56, 0, 6)), 3.0, 'oak', under='oak_planks', head=0, deep=5)

    # the frame: two pins in each half, two rods over all of it and a deck between them that somebody has not finished
    HIGH = 49
    for side in (-1, 1):
        for t in (32, 43):
            x, z = at(side, t, 0)
            bar(k, (round(x), axis(t) + 5, round(z)), (round(x), HIGH + 4, round(z)), 1.0, STEEL)
            for w in (-3.2, 3.2):
                p = at(side, t, w)
                for q in cells((p[0] - 4, HIGH - 4, p[1] - 4, p[0] + 4, HIGH + 3, p[1] + 4), lambda a, b, d, p=p, side=side: brick((lambda f, g: (f[0] - g[0], b - HIGH + 1, f[1] - g[1]))(frame(side, a, d), frame(side, *p)), 1.9, 1.8, 1.6, 0.4) <= 0):
                    k.set(*q, 'light_blue_concrete' if q[1] % 3 else 'cyan_concrete')
    for w in (-3.2, 3.2):
        a, b = at(-1, 48, w), at(1, 48, w)
        bar(k, (a[0], HIGH - 1, a[1]), (b[0], HIGH - 1, b[1]), 1.15, CARBON, soft=True)
    for x in range(106):
        for z in range(106):
            s, w = frame(1, x, z)
            if abs(s) < 47 and abs(w) < 2.5 and (abs(s) > 15 or (round(s) % 7 in (0, 1, 2) and abs(s) > 5) or abs(w - 1.0) < 0.75):
                k.soft(x, HIGH - 1, z, 'oak_planks' if round(s) % 4 else 'spruce_planks')
    # up from the marrow on to the back, and up the pin
    for side in (-1, 1):
        x, z = (round(v) for v in at(side, 37, 0))
        top = next(y for y in range(40, 10, -1) if not k.empty(x, y, z))
        out = 'west' if side < 0 else 'east'
        x += -1 if side < 0 else 1
        for y in range(math.ceil(feet(37)), 40):
            back = x + (1 if side < 0 else -1)
            if y <= top + 2 and (not k.empty(x, y, z) or y <= top):
                k.set(back, y, z, LAT if k.empty(back, y, z) else k.b.palette[k.b.grid[(back, y, z)]].replace('minecraft:', '').replace('civilcraft:', 'cc:')).set(x, y, z, 'ladder[facing=%s]' % out)
        px, pz = (round(v) for v in at(side, 32, 0))
        lx = px + (-1 if side < 0 else 1) * 2
        base = next(y for y in range(44, 10, -1) if not k.empty(lx, y, pz)) + 1
        for y in range(base, HIGH + 1):
            k.set(lx - (-1 if side < 0 else 1), y, pz, 'iron_block').set(lx, y, pz, 'ladder[facing=%s]' % out)
        k.air(lx, HIGH + 1, pz, lx, HIGH + 2, pz)

    # the room of the first shift, in the knuckle
    def put_(side, t, w, y, block):
        x, z = at(side, t, w)
        return k.set(x, y, z, block)
    put_(-1, 50, 4.6, 6, 'smoker[facing=north,lit=true]'), put_(-1, 52, 5.4, 6, 'crafting_table'), put_(-1, 48, 4.4, 6, 'barrel[facing=up]'), put_(-1, 48, 4.4, 7, LAMP), put_(-1, 54, 4.6, 6, 'cauldron')
    x, z = (round(v) for v in at(-1, 52, -4.2))
    k.bed(x, 6, z, 'east', 'white').bed(x - 2, 6, z - 1, 'north', 'red').set(x + 1, 6, z - 1, 'barrel[facing=up]').set(x + 1, 7, z - 1, 'candle[candles=2,lit=true]')
    x, z = (round(v) for v in at(-1, 26, 0))
    k.set(x + 1, round(feet(26)) + 1, z - 2, 'air')
    # the hut on the deck
    hx, hz = at(-1, 41, 0)
    for x in range(int(hx) - 8, int(hx) + 9):
        for z in range(int(hz) - 8, int(hz) + 9):
            t, w = frame(-1, x, z)
            if 35.4 <= t <= 47 and abs(w) <= 5.2:
                k.soft(x, HIGH - 1, z, 'oak_planks')
                wall = abs(w) > 4.3 or t > 46
                k.air(x, HIGH, z, x, HIGH + 5, z) if math.hypot(x - round(at(-1, 43, 0)[0]), z - round(at(-1, 43, 0)[1])) > 1.2 else None
                if wall:
                    k.fill(x, HIGH, z, x, HIGH + 1, z, 'white_wool' if (x + z) % 5 else 'stripped_oak_log[axis=y]')
                    if (x + z) % 5 == 0 or t > 46:
                        k.fill(x, HIGH, z, x, HIGH + 3, z, 'stripped_oak_log[axis=y]')
                h = HIGH + 6 - abs(w) * 0.55
                k.set(x, round(h), z, 'white_wool' if round(t) % 4 else 'red_wool')
                k.set(x, round(h) - 1, z, 'white_wool') if abs(w) > 3.4 else None
    x, z = (round(v) for v in at(-1, 45, -2.6))
    k.bed(x, HIGH, z, 'west', 'white')
    x, z = (round(v) for v in at(-1, 39, 3.0))
    k.set(x, HIGH, z, 'barrel[facing=up]').set(x, HIGH + 1, z, LAMP)
    x, z = (round(v) for v in at(-1, 44.5, 3.0))
    k.loot(x, HIGH, z, 'south', kind='barrel')
    x, z = (round(v) for v in at(-1, 38, -3.4))
    k.note(x, HIGH, z, 'Fixator', 'Four pins, two rods. The bone does the rest. Nobody is to lean on the rods before it has set.', 'We never finished the deck over the middle. Somebody down there looks up when you walk on it.', facing='south')
    # the other half has been grown shut from outside, and has been slept in all the same
    x, z = (round(v) for v in at(1, 54, 0))
    k.loot(x, 6, z, 'north').set(x + 1, 6, z - 2, 'white_wool').set(x - 2, 6, z + 1, 'barrel[facing=up]').set(x - 2, 7, z + 1, LAMP)
    x, z = (round(v) for v in at(1, 52, 4.4))
    k.note(x, 6, z, 'The other half', 'This end was closed when we found it and there was a light on in it.', 'From here it is down. The new bone does not go all the way to the floor yet, so mind the last bit.', facing='north')
    x, z = (round(v) for v in at(1, 50, -4.6))
    k.set(x, 6, z, 'red_wool').set(x - 1, 6, z, 'white_carpet')

    # the door frame on the rim. They hung it to be sure of the opening
    fx, fz = (round(v) for v in (M + 20.5, M - 20.5))
    for i in range(-3, 4):
        k.set(fx + i, 0, fz + i, 'oak_planks').set(fx + i, 7, fz + i, 'stripped_oak_log[axis=x]').set(fx + i, 7, fz + i + 1, 'stripped_oak_log[axis=x]')
    for i in (-3, 3):
        k.fill(fx + i, 1, fz + i, fx + i, 7, fz + i, 'stripped_oak_log[axis=y]')
    k.lump((fx - 8, 1, fz - 8, fx + 4, 12, fz + 2), lambda x, y, z: min(math.dist((x, y, z), (fx - 4, 3, fz - 4)) - 3.4, math.dist((x, y, z), (fx - 3, 7, fz - 3)) - 2.6, math.dist((x, y, z), (fx - 1, 8.4, fz - 1)) - 1.7) - 0.4 * grain(x, y, z, 1.5), {CALLUS: 3, CORTEX: 2}, soft=True)
    k.note(fx + 5, 1, fz + 1, 'Last Entry', 'We hung the frame to be sure of the opening. By the next shift there was a rim of new bone round the post. Then the whole door.', 'It is smooth and it is warm and it is still coming. We have stopped trying to cut it off. It sets what it touches.', facing='west')
    for a in range(16):
        q = TAU * (a + 0.5) / 16
        x, z = round(M + (OPEN + 1.2) * math.cos(q)), round(M + (OPEN + 1.2) * math.sin(q))
        y = over(k, x, z, 1, 14)
        if y < 9:
            k.set(x, y, z, 'cobblestone_wall' if False else 'diorite_wall').set(x, y + 1, z, LAMP)
    k.lair((M, 1, M), (40, 1, 66))
    yard(k, FLOOR, lambda x, z: max(47 - math.hypot(x - M, z - M), 20 - abs(frame(1, x, z)[1]) * 1.1), 5, stains=((MARROW, 5, 0.62), (CALLUS, 4, 0.55)))
    flip(k)
    k.finish(ground=LAT)
    return k


# the cut bone, the subject

def the_cut_bone(c):
    k = Big(c.build('insidebone_the_cut_bone', (68, 92, 68), 'a teaching model of the joint on its stand, with a number on every part and nobody left who knows what the numbers are for. One goes up inside, round the rod it stands on: through the '
                    'lower bone, out between the knuckles, into the upper one, which has been cut open for inspection'))
    seed(k, 'model')
    X, Z = 34, 33
    WHITE, RED = {CORTEX: 5, 'calcite': 2, 'bone_block[axis=y]': 1}, {MARROW: 6, 'nether_wart_block': 1, 'red_concrete': 1}
    BLUE = {'light_blue_concrete': 3, 'light_blue_wool': 1}
    STEEL = {'iron_block': 5, 'light_gray_concrete': 1}
    # the stand, turned out of dark wood
    for y, r in ((0, 27), (1, 26.5), (2, 26), (3, 24), (4, 24.6)):
        for x in range(68):
            for z in range(68):
                q = math.hypot(x - X, z - Z)
                if q <= r and (y == 0 or y < 4 or True):
                    k.set(x, y, z, 'dark_oak_planks' if q > r - 1.6 or y < 3 else 'stripped_dark_oak_wood' if q % 5 < 3.4 else 'dark_oak_planks')

    # the lower bone, with the little one beside it
    def oval(y, marks):
        return table([(m[0], m[1]) for m in marks], y), table([(m[0], m[2]) for m in marks], y)
    shin = [(18, 7.0, 6.6), (26, 7.0, 6.6), (32, 10.0, 8.4), (37, 14.4, 11.0), (40, 13.6, 10.4)]

    def lower(x, y, z):
        if not 18 <= y <= 40:
            return 9
        a, b = oval(y, shin)
        cup = 1.2 * math.exp(-((abs(x - X) - 7.4) ** 2 + (z - Z) ** 2) / 26) if y > 38 else 0
        return max((math.hypot((x - X) / a, (z - Z) / b) - 1) * a, y - 40 + cup)
    k.solid((X - 16, 17, Z - 13, X + 16, 41, Z + 13), lower, [WHITE, WHITE, LAT], LAT)
    k.solid((X + 9, 18, Z - 12, X + 24, 40, Z + 4), lambda x, y, z: min(rod((x, y, z), (X + 14, 19, Z - 5), (X + 15.4, 34, Z - 5), 2.4), math.dist((x, y, z), (X + 15.6, 34.5, Z - 5)) - 3.6) if y >= 19 else 9, [WHITE, LAT], RED)

    # the upper one: two knuckles in blue gristle, and the shaft with a quarter of it taken out
    def upper(x, y, z):
        lobes = min((math.sqrt(((x - X - s * 7.6) / 8.6) ** 2 + ((y - 51) / 9.6) ** 2 + ((z - Z + 1) / 12.0) ** 2) - 1) * 8.6 for s in (-1, 1))
        shaft = 9
        if 52 <= y <= 86:
            r = table([(52, 13.5), (57, 11.0), (63, 9.2), (72, 8.8), (86, 9.8)], y)
            shaft = math.hypot(x - X, (z - Z) * 1.06) - r
        return min(lobes, shaft)

    def out(x, y, z):
        """The quarter that has been cut away."""
        return y > 56 and x > X + 1.4 and z > Z + 1.4
    body = cells((X - 18, 40, Z - 16, X + 18, 86, Z + 16), lambda x, y, z: upper(x, y, z) <= 0)
    for (x, y, z) in sorted(body):
        d, r = upper(x, y, z), math.hypot(x - X, z - Z)
        if out(x, y, z):
            continue
        near = min(x - X if z > Z + 1 else 9, z - Z if x > X + 1 else 9)
        skin = BLUE if y < 50 and d > -1.4 else WHITE if d > -1.8 else RED if r < 4.7 and y > 50 else LAT
        g = math.sin(x * 1.1) * math.cos(y * 1.1) + math.sin(y * 1.1) * math.cos(z * 1.1) + math.sin(z * 1.1) * math.cos(x * 1.1)
        if skin == LAT and y > 56 and g < -0.55 and (out(x + 2, y, z) or out(x, y, z + 2)):
            continue
        k.set(x, y, z, skin)
    # the notch between the knuckles, which is where the two bones meet
    k.hollow((X - 5, 41, Z - 9, X + 5, 52, Z + 12), lambda x, y, z: max(math.hypot((x - X) / 3.9, (y - 41) / 10.0) - 1, abs(z - Z - 1) / 9.5 - 1.2) * 4)
    for s in (-1, 1):
        k.lump((X - 18, 40, Z - 14, X + 18, 43, Z + 14), lambda x, y, z, s=s: max(torus((x - X - s * 7.8, y - 41.4, (z - Z) * 0.86), 6.8, 2.1), (3.2 - (x - X) * s)), 'cyan_concrete', soft=True)
    # ligaments: two that cross in the middle, one down each side, one with the kneecap in it
    for a, b, r, what in (((X - 3.4, 40, Z + 10), (X + 3.8, 50, Z + 6), 0.9, 'red_concrete'), ((X + 3.4, 40, Z - 10), (X - 3.8, 50, Z - 6), 0.9, 'yellow_concrete')):
        bar(k, a, b, r, what)
    for s, what in ((-1, {'yellow_concrete': 3, 'yellow_terracotta': 1}), (1, {'lime_concrete': 3, 'lime_terracotta': 1})):
        line = smooth([(X + s * 12.4, 58, Z - 1), (X + s * 17.4, 50, Z - 1), (X + s * 16.4, 42, Z - 1), (X + s * 13.4, 32, Z - 2), (X + s * 9.4, 27, Z - 2)], 8)
        for p in line:
            for w in range(-3, 4):
                for q in range(9):
                    if q < 2:
                        k.set(p[0] - s * q, p[1], p[2] + w, what)
                    elif k.empty(p[0] - s * q, p[1], p[2] + w) and any(not k.empty(p[0] - s * j, p[1], p[2] + w) for j in range(q + 1, 10)):
                        k.set(p[0] - s * q, p[1], p[2] + w, 'white_terracotta')
    CAP = (X, 54, Z + 17.5)
    k.solid((X - 9, 45, Z + 11, X + 9, 63, Z + 23), lambda x, y, z: (math.sqrt(((x - CAP[0]) / 7.2) ** 2 + ((y - CAP[1]) / 7.8) ** 2 + ((z - CAP[2]) / 4.4) ** 2) - 1) * 5, [WHITE], LAT)
    k.hollow((X - 9, 45, Z + 11, X + 9, 63, Z + 23), lambda x, y, z: (math.sqrt(((x - CAP[0]) / 5.4) ** 2 + ((y - CAP[1] - 0.5) / 5.6) ** 2 + ((z - CAP[2]) / 2.8) ** 2) - 1) * 5 if y > 50 else 9)
    for p in smooth([(X, 48, Z + 18), (X, 42, Z + 15.5), (X, 34, Z + 12), (X, 28, Z + 8)], 10):
        for w in range(-3, 4):
            k.soft(p[0] + w, p[1], p[2], 'light_gray_concrete' if abs(w) == 3 else 'white_concrete').soft(p[0] + w, p[1], p[2] - 1, 'light_gray_concrete')

    # the rod, and the stair that goes round it from the stand to the top
    bar(k, (X, 4, Z), (X, 18, Z), 1.2, STEEL)
    for y in range(18, 87):
        k.set(X, y, Z, 'iron_block')
    for x in range(X - 3, X + 4):
        for z in range(Z - 10, Z + 12):
            k.soft(x, 40, z, WHITE).soft(x, 39, z, WHITE)
    helix(k, X, Z, 1.5, 4.0, 5, 87, 'smooth_stone_slab', turn=0.75, per=6.0)
    k.fill(X + 10, 34, Z - 7, X + 13, 38, Z - 4, WHITE)
    for y in range(19, 87):
        for x in range(X - 6, X + 7):
            for z in range(Z - 6, Z + 7):
                if 4.0 < math.hypot(x - X, z - Z) <= 5.2 and y < 40 and k.name(x, y, z) == 'insidebone_lattice':
                    k.set(x, y, z, RED)
    chock(k, (X - 18, 38, Z - 14, X + 18, 50, Z + 14), 'cyan_concrete', 5, lambda x, z: abs(x - X) < 4.6)
    # a wooden rail along the open quarter, with a gap in it
    for y in range(57, 86, 3):
        k.soft(X + 5, y, Z + 2, 'air')
    # out over the strap into the kneecap
    y0 = 65
    k.air(X - 1, y0, Z + 3, X + 1, y0 + 3, Z + 10)
    for z in range(Z + 3, Z + 10):
        for x in (X - 1, X, X + 1):
            k.set(x, y0 - 1, z, LAT)
    for i, z in enumerate(range(Z + 10, Z + 18)):
        y = max(60, y0 - 1 - max(0, i - 1))
        for w in range(-2, 3):
            if y >= 60:
                k.air(X + w, y + 1, z, X + w, y + 3, z)
            k.set(X + w, y, z, {'red_terracotta': 3, 'white_terracotta': 1}).soft(X + w, y - 1, z, 'red_terracotta')
    k.air(X, 54, Z + 18, X, 63, Z + 18)
    for y in range(51, 62):
        k.set(X, y, Z + 19, LAT if k.empty(X, y, Z + 19) else WHITE).set(X, y, Z + 18, 'ladder[facing=north]')
    for x in range(X - 5, X + 6):
        for z in range(Z + 14, Z + 22):
            if ((x - CAP[0]) / 5.8) ** 2 + ((z - CAP[2]) / 3.4) ** 2 <= 1:
                k.set(x, 50, z, 'oak_planks')
    k.loot(X - 4, 51, Z + 17, 'east', kind='barrel').set(X + 4, 51, Z + 17, 'white_wool').set(X + 3, 51, Z + 18, 'barrel[facing=up]').set(X + 3, 52, Z + 18, LAMP)

    # the top, where it was cut across
    k.disc(X, 86, Z, 3, 'air')
    for x in range(X - 10, X + 11):
        for z in range(Z - 10, Z + 11):
            r = math.hypot(x - X, z - Z)
            if (x, 86, z) in body and not out(x, 86, z):
                if r > 8.6:
                    k.set(x, 87, z, WHITE)
    for z in range(Z + 2, Z + 10):
        k.soft(X + 1, 87, z, 'oak_fence')
    k.loot(X - 6, 87, Z - 3, 'east').set(X - 5, 87, Z - 6, 'barrel[facing=up]').set(X - 5, 88, Z - 6, LAMP).set(X - 6, 87, Z + 3, 'oak_stairs[facing=west]').set(X - 3, 87, Z + 7, 'barrel[facing=up]').set(X - 3, 88, Z + 7, LAMP)
    k.note(X + 5, 87, Z - 5, 'Cut across', 'This is where the saw went through. The face has been filed under unsolved. It has been warm for as long as we have kept it.',
           'From up here one can see more of it in every direction. It is all the same bone.', facing='south')

    # the numbers, and the heart of it
    def label(text, x, y, z, way):
        dx, dz = {'east': (0, 1), 'west': (0, 1), 'south': (1, 0), 'north': (1, 0)}[way]
        for i in range(-3, 4):
            for j in range(-3, 4):
                if i * i + j * j <= 12:
                    k.set(x + dx * i, y + j, z + dz * i, 'white_concrete')
        k.print_(text, x, y - 2, z, way, 'black_concrete')
    label('1', X - 10, 74, Z, 'west')
    label('1', X, 74, Z - 9, 'north')
    label('2', X, 54, Z + 22, 'south')
    label('3', X + 16, 52, Z - 1 + 7, 'east')
    label('4', X + 8, 35, Z + 10, 'south')
    label('7', X + 18, 30, Z - 5, 'east')
    label('9', X - 16, 50, Z + 6, 'west')
    k.fill(X - 2, 40, Z + 5, X + 2, 40, Z + 11, 'white_concrete')
    for i, row in enumerate(('111', '100', '111', '001', '111')):
        for j, on in enumerate(row):
            if on == '1':
                k.set(X - 1 + j, 40, Z + 6 + i, 'black_concrete')
    k.zone('subject', X - 2, 41, Z + 5, X + 2, 44, Z + 10)
    k.note(X - 3, 41, Z - 7, 'Key', '1. The upper bone. 2. The cap. 3 and 9. Gristle. 4. The lower bone. 5. Whoever reads this. 7. The little one.', 'There is no 6 and no 8. Somebody has asked for them back.', facing='south')
    k.set(X + 2, 41, Z - 7, LAMP)
    # the two that are missing lie behind it
    for text, x0, z0 in (('6', X - 9, Z - 17), ('8', X + 4, Z - 19)):
        lit, wide = pixels(text)
        for i in range(-3, 4):
            for j in range(-3, 4):
                if i * i + j * j <= 12:
                    k.set(x0 + i, 5, z0 + j, 'black_concrete' if (i + 1, j + 2) in lit else 'white_concrete')

    # the inspectors' corner on the stand
    k.table(X - 17, 5, Z + 9, 3, 2, 'spruce', ('lantern', 'brewing_stand', 'candle[candles=2,lit=true]')).chair(X - 16, 5, Z + 11, 'north').set(X - 19, 5, Z + 6, 'barrel[facing=up]').set(X - 19, 5, Z + 7, 'barrel[facing=east]').set(X - 20, 5, Z + 4, 'white_wool')
    k.note(X - 12, 5, Z + 12, 'Subject Record', 'Copy E6. Subject: the inside of one bone at the joint in D6, marrow present. Cut across at the widest part for inspection.',
           'The shell is hard and the middle is not. Everything we can stand on here is struts. We have not found the end of them.',
           'The cut face has been filed under unsolved. It has been warm for as long as we have kept it.', facing='south')
    for a in range(10):
        q = TAU * (a + 0.5) / 10
        k.set(X + 22.6 * math.cos(q), 5, Z + 22.6 * math.sin(q), 'dark_oak_fence').set(X + 22.6 * math.cos(q), 6, Z + 22.6 * math.sin(q), LAMP)
    k.flight(X - 2, 1, Z + 29, 'north', 4, 5, 'dark_oak_stairs', 'dark_oak_planks')
    k.fill(X - 2, 4, Z + 23, X + 2, 4, Z + 25, 'dark_oak_planks')
    # the saw that did it, left lying
    k.fill(X + 6, 5, Z + 14, X + 19, 5, Z + 14, 'iron_block').fill(X + 6, 5, Z + 15, X + 19, 5, Z + 15, 'iron_block')
    for x in range(X + 6, X + 20):
        k.set(x, 5, Z + 16, 'light_gray_concrete') if x % 2 else None
    for p in ((X + 2, Z + 13), (X + 3, Z + 13), (X + 4, Z + 13), (X + 5, Z + 13), (X + 2, Z + 14), (X + 2, Z + 15), (X + 2, Z + 16), (X + 3, Z + 17), (X + 4, Z + 17), (X + 5, Z + 16), (X + 5, Z + 14), (X + 5, Z + 15)):
        k.set(p[0], 5, p[1], 'red_concrete')
    yard(k, FLOOR, lambda x, z: 33 - math.hypot(x - X, z - Z), 4, stains=((MARROW, 5, 0.62), (CALLUS, 4, 0.55)))
    k.finish(ground=LAT)
    return k


# the seed hollow, the thin point

def seed_hollow(c):
    k = Big(c.build('insidebone_seed_hollow', (74, 50, 70), 'the two halves of a seed that has opened, a pool of marrow and between them the print of what was in it. The way to the print is the hole its root made. One half stands and has a path up the '
                    'inside of it, the other lies on the edge like a boat and has been slept in'))
    seed(k, 'seed')
    X, Z = 32, 38
    RED, PALE = {MARROW: 5, 'red_concrete': 1, 'nether_wart_block': 1}, {'birch_planks': 3, 'smooth_sandstone': 3, 'stripped_birch_wood': 1}
    HUSK = {'spruce_wood[axis=y]': 3, 'brown_terracotta': 3, 'dark_oak_wood[axis=y]': 2}

    def print_(x, z):
        """How far out of the middle of the print a place lies: 1 is its rim."""
        u = (z - Z) / 13.5
        return math.hypot((x - X) / (7.6 * (1 + 0.24 * max(-1.3, min(1.3, u)))), u)
    # the rim of the pool, the marrow in it and the print, which has stayed dry
    for x in range(74):
        for z in range(70):
            r, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
            wave = 1.4 * math.sin(a * 3 + 1) + 0.9 * math.sin(a * 7)
            e = print_(x, z)
            if e <= 1.32:
                h = 4.6 * min(1.0, e) ** 3.2 if e <= 1 else 5
                for y in range(0, round(h) + 1):
                    line = (abs(x - X) * 1.25 + 0.6 * math.sin(z * 0.6)) % 2.6 < 1
                    k.set(x, y, z, CALLUS if e > 1 else 'dark_oak_planks' if line else 'brown_terracotta')
                k.air(x, round(h) + 1, z, x, 7, z)
            elif r < 19.6 + wave:
                k.set(x, 0, z, RED)
                k.fill(x, 1, z, x, 4, z, 'water')
            elif r < 31 + wave:
                h = 6.4 * math.sin(math.pi * min(1.0, (31 + wave - r) / 10.4 * 0.5 + 0.0)) + 0.5 * grain(x, 0, z, 2)
                h = max(5.0 if r < 21.4 + wave else 0, h)
                for y in range(0, round(h) + 1):
                    k.set(x, y, z, MARROW if r < 21 + wave and y > 3 else CORTEX if grain(x, y, z, 3) > 0.35 else CALLUS if y == round(h) and (x + z) % 3 == 0 else LAT)

    # the hole the root made, from outside the rim to the print
    root = smooth([(X + 10, 1, Z + 31), (X + 9, 1, Z + 26), (X + 3, 1, Z + 20), (X, 1, Z + 14), (X, 1, Z + 8)], 8)
    for x in range(X - 8, X + 18):
        for z in range(Z + 7, 70):
            q = min(math.hypot(x - p[0], z - p[2]) for p in root)
            if q <= 3.4 and not print_(x, z) < 0.8:
                for y in range(1, 7):
                    if k.name(x, y, z) == 'water':
                        k.set(x, y, z, CALLUS)
                k.soft(x, 5, z, CALLUS).soft(x, 4, z, CALLUS) if k.name(x, 3, z) else None
    for x in range(X - 8, X + 18):
        for z in range(Z + 7, 70):
            q = min(math.hypot(x - p[0], z - p[2]) for p in root)
            if q <= 1.8:
                k.air(x, 1, z, x, 3, z).set(x, 0, z, 'pale_oak_planks' if q < 0.8 else CALLUS)
                if not k.empty(x, 4, z) and q > 0.8 and (x * 3 + z) % 4 == 0 and k.block(x, 4, z):
                    k.set(x, 3, z, 'hanging_roots')

    # the half that stands. A path goes up the inside of it from side to side
    TALL = 42
    def wide(v):
        return 11.8 * math.sin(math.pi * min(1.0, max(0.0, v / TALL)) ** 0.82) ** 0.62 if 0 < v < TALL else 0
    into = turned((X, 0, 15), 0, -8, 0)

    def half(u, v, w, grow=0.0):
        """How far outside of the half shell a place is; w runs to the back, and the open side is flat."""
        a = wide(v)
        if a <= 0.4:
            return 9
        return (math.sqrt((u / (a + grow)) ** 2 + (w / (a * 0.82 + grow)) ** 2) - 1) * a
    for x in range(X - 15, X + 16):
        for y in range(0, 48):
            for z in range(0, 24):
                u, v, w = into(x, y, z)
                w = -w
                if w < -0.6 or half(u, v, w) > 0.6:
                    continue
                d = half(u, v, w)
                ridge = (math.atan2(w, u) * 7 + 0.5 * math.sin(v * 0.5)) % 1.6 < 0.7
                if d > 0 and not ridge:
                    continue
                if d > -1.2:
                    k.set(x, y, z, 'stripped_spruce_wood' if w < 1 else HUSK)
                elif d > -3.0:
                    k.set(x, y, z, PALE if d < -2.0 or w >= 1 else 'stripped_spruce_wood')
                elif w > -0.6:
                    k.set(x, y, z, 'air')
    # the path: half steps along the wall, three times across
    marks, level, side = [], 1.0, -1
    k.rng.random()
    while level < TALL - 7.5:
        a = max(1.6, wide(level + 5) - (4.0 if side < 0 else 6.8))
        turns = 14
        for i in range(turns + 1):
            q = math.pi * (0.10 + 0.80 * i / turns)
            q = q if side > 0 else math.pi - q
            marks.append((X + a * math.cos(q), level + 6.6 * i / turns, 15.4 - a * 0.80 * math.sin(q) - level * 0.14))
        level += 6.6
        side = -side
    marks = [m for m in marks if m[1] < TALL - 5.5]
    tops = climb(k, marks, 2.5, 'birch', under='stripped_birch_wood', head=3)
    ex, ey, ez = marks[-1]
    for x in range(X - 5, X + 6):
        for z in range(2, 14):
            u, v, w = into(x, ey, z)
            if half(u, v, -w) < -1.6 and -w > -0.6:
                if max(tops.get((x, z), [0])) <= 30:
                    k.set(x, math.ceil(ey) - 1, z, 'birch_planks')
                for y in range(math.ceil(ey), math.ceil(ey) + 3):
                    if half(*(lambda q: (q[0], q[1], -q[2]))(into(x, y, z))) < -1.6:
                        k.set(x, y, z, 'air')
    y = math.ceil(ey)
    spots = [(x, z) for x in range(X - 4, X + 5) for z in range(3, 13) if k.name(x, y - 1, z) == 'birch_planks' and k.empty(x, y, z)]
    back = min(spots, key=lambda s: (s[1], abs(s[0] - X)))
    k.loot(back[0], y, back[1], 'south').set(back[0] + 1, y, back[1], LAMP)
    k.note(back[0] - 2, y, back[1] + 2, 'From the inside', 'The shell was not broken. It was opened like a door, and from the side that has no handle.', 'It took its time. It folded nothing and it left nothing in here but the warmth.', facing='south')

    # the half that lies, half in the pool and half on the rim
    BX, BZ, BY = X + 25, Z - 1, 5.6
    spin = turned((BX, BY, BZ), 14, 0, -5)
    for x in range(BX - 15, 74):
        for y in range(0, 20):
            for z in range(BZ - 22, BZ + 23):
                u, h, v = spin(x, y, z)
                v, w = v + TALL * 0.5 * 0.86, -(h - 6.2)
                v = v / 0.86
                if w < -0.6 or half(u, v, w * 1.25) > 0.6 or y < 1:
                    continue
                d = half(u, v, w * 1.25)
                ridge = (math.atan2(w, u) * 7 + 0.5 * math.sin(v * 0.5)) % 1.6 < 0.7
                if d > 0 and not ridge:
                    continue
                k.set(x, y, z, 'stripped_spruce_wood' if d > -2.4 and w < 1 else HUSK if d > -1.2 else PALE if d > -2.6 else 'air')
    deck = math.ceil(BY) + 1
    for x in range(BX - 12, BX + 13):
        for z in range(BZ - 17, BZ + 18):
            if k.b.grid.get((x, deck, z)) == 'air':
                low = next((q for q in range(deck, 0, -1) if not k.empty(x, q, z)), 0)
                if low and deck - low <= 4:
                    k.fill(x, low + 1, z, x, deck - 1, z, 'stripped_birch_wood').set(x, deck, z, 'birch_planks' if (z + x // 4) % 4 else 'stripped_birch_log[axis=x]')
    y = deck + 1
    k.bed(BX - 2, y, BZ - 7, 'north', 'red').bed(BX + 1, y, BZ - 7, 'north', 'white').set(BX, y, BZ - 8, 'barrel[facing=up]').set(BX, y + 1, BZ - 8, LAMP)
    k.set(BX + 3, y, BZ - 1, 'smoker[facing=west,lit=true]').set(BX + 3, y, BZ, 'crafting_table').table(BX - 2, y, BZ + 2, 2, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake')).chair(BX - 2, y, BZ + 1, 'south').chair(BX, y, BZ + 3, 'west')
    k.loot(BX - 1, y, BZ + 8, 'north', kind='barrel').set(BX + 1, y, BZ + 8, 'white_wool')
    k.fill(BX, y, BZ - 3, BX, y + 8, BZ - 3, 'stripped_spruce_log[axis=y]').set(BX, y + 9, BZ - 3, LAMP)
    for i in range(6):
        for j in range(6 - i):
            k.set(BX, y + 3 + i, BZ - 2 + j, 'white_wool' if (i + j) % 4 else 'light_gray_wool')
    # a hole cut in its side, and planks over the rim to it
    for i in range(17):
        t = i / 16
        px, pz, py = round(BX - 3 - 6.5 * t), round(BZ + 8 + 8 * t), y - (1 if t > 0.75 else 0)
        for a in (0, 1):
            for b in (0, 1):
                k.set(px + a, py - 1, pz + b, 'spruce_planks').air(px + a, py, pz + b, px + a, py + 2, pz + b)
    k.note(X + 3, 6, Z + 24, 'Print Of A Seed', 'There was a seed here, about the length of a man. The pool is warm round it and bare in the shape of it.', 'It has gone to wherever seeds go. Somebody has left a note on the edge to say the print is still wet.', facing='south')
    for y_ in range(1, 9):
        if k.block(X + 3, y_ - 1, Z + 24) and k.empty(X + 3, y_, Z + 24):
            k.b.notes[-1]['pos'][1] = y_
            break

    # something walked off, on two feet, and did not go far
    for i in range(7):
        s = i * 4.6
        for j, w in ((0, -1.6), (2.2, 1.6)):
            px, pz = X - 24 - (s + j) * 0.62 + w * 0.6, Z + 12 + (s + j) * 0.55 + w * 0.7
            if px < 2 or pz > 68:
                continue
            for a in (0, 1):
                for b in (0, 1):
                    q = over(k, px + a, pz + b, 0, 8) - 1
                    if q >= 0 and k.name(px + a, q, pz + b):
                        k.set(px + a, q, pz + b, MARROW)
                    elif q <= 0:
                        k.set(px + a, 0, pz + b, MARROW)
    for a in range(9):
        q = TAU * a / 9 + 0.5
        x, z = round(X + 22.4 * math.cos(q)), round(Z + 22.4 * math.sin(q))
        h = over(k, x, z, 1, 9)
        if h < 9 and k.empty(x, h, z):
            k.set(x, h, z, 'diorite_wall').set(x, h + 1, z, LAMP)
    k.zone('thin', X - 4, 1, Z - 8, X + 4, 3, Z + 8)
    yard(k, FLOOR, lambda x, z: 34 - math.hypot(x - X - 2, (z - Z + 3) * 0.95), 4, stains=((MARROW, 5, 0.62), (CALLUS, 4, 0.5)))
    k.finish(ground=LAT)
    return k


# the field post

def post(c):
    k = Big(c.build('insidebone_post', (54, 60, 68), 'a leg in plaster with no leg in it, signed by everybody who was here. The Division has its camp in the foot and goes in where the toes were. The heel has begun to grow into the ground'))
    seed(k, 'post')
    X, Z = 24, 18
    PLASTER, PAD = {'white_concrete': 5, 'smooth_quartz': 3, 'calcite': 1}, {'white_wool': 5, 'snow_block': 1}
    calf = [(8, 9.6), (14, 9.2), (22, 9.8), (34, 11.8), (44, 11.4), (48, 11.6)]
    sole = [(6, 9.0), (18, 9.8), (30, 9.2), (42, 11.0), (53, 10.6)]
    back = [(6, 26), (18, 24), (26, 19), (34, 14.6), (44, 11.6), (53, 9.6)]

    def leg(x, y, z, grow=0.0):
        """How far outside of the plaster a place lies."""
        shin = 9
        if 8 <= y <= 48:
            r = table(calf, y) + grow
            shin = math.hypot((x - X) / 1.0, (z - Z + (y - 8) * 0.02) / 1.06) - r
        foot = 9
        if 4 <= z <= 53 and y >= 0:
            a, h = table(sole, z) + grow, table(back, z) + grow
            heel = max(0.0, 12 - z) / 10
            q = ((abs(x - X) / a) ** 3.2 + (max(0.0, y - 1) / h) ** 2.6) ** (1 / 2.8) + heel ** 2.4 * 0.75
            foot = (q - 1) * min(a, h)
        return min(shin, foot)
    for x in range(X - 14, X + 15):
        for y in range(0, 50):
            for z in range(3, 56):
                d = leg(x, y, z)
                if d > 0:
                    continue
                inner = leg(x, y, z, -2.6)
                ribs = (z * 0.45 + y * 0.3 + math.sin(x * 0.3)) % 5 < 0.5 if z > 26 else (y + 0.25 * x + math.sin(z * 0.4)) % 6 < 0.6
                if y == 0:
                    k.set(x, y, z, 'oak_planks' if z % 4 else 'stripped_oak_log[axis=x]')
                elif inner > 0:
                    k.set(x, y, z, 'white_terracotta' if grain(x, y, z, 6) > 0.88 else 'light_gray_concrete' if ribs and d > -1 and grain(x, y, z, 3) > 0.1 else PAD if inner < 0.9 else PLASTER)
                else:
                    k.set(x, y, z, 'air')
    # padding that comes out at both ends
    for i in range(46):
        a = TAU * i / 46
        k.lump((X - 16, 45, Z - 16, X + 16, 53, Z + 16), lambda x, y, z, a=a, i=i: math.dist((x, y * 1.2, z), (X + 10.4 * math.cos(a), (49.2 + 0.7 * math.sin(i * 2.1)) * 1.2, Z - 0.8 + 11.0 * math.sin(a))) - 1.75, PAD, soft=True) if i % 2 == 0 else None
    # where the toes were: five ways in, the largest for the largest
    toes = ((X - 7.5, 2.3, 7.2), (X - 3, 1.3, 5.8), (X + 1, 1.3, 5.2), (X + 4.5, 0.9, 4.3), (X + 7.5, 0.9, 3.4))
    for x in range(X - 13, X + 14):
        for y in range(1, 13):
            for z in range(51, 54):
                near = min(max(abs(x - q[0]) - q[1], 0 if y <= q[2] - q[1] else math.hypot(x - q[0], y - q[2] + q[1]) - q[1] - 0.2) for q in toes)
                if leg(x, y, z) <= 0:
                    k.set(x, y, z, 'air' if near <= 0.3 else PAD if z == 53 and near < 1.5 else PLASTER)
    for z in range(54, 57):
        for x in range(X - 10, X + 11):
            k.set(x, 0, z, 'white_wool' if (x + z) % 3 else 'white_concrete') if (x + z * 3) % 7 else None

    # the heel grows in
    for p, r in (((X - 6, 4, 6), 5.0), ((X + 5, 3, 5), 5.6), ((X + 9, 9, 10), 4.4), ((X - 1, 13, 5), 3.8), ((X + 10, 3, 14), 3.4), ((X - 11, 3, 13), 3.6), ((X + 8, 18, 9), 3.2), ((X + 4, 24, 7), 2.6), ((X + 9, 27, 11), 2.0)):
        k.lump((p[0] - 7, 0, max(0, p[2] - 7), p[0] + 7, p[1] + 7, p[2] + 7), lambda x, y, z, p=p, r=r: math.dist((x, y, z), p) - r - 0.5 * grain(x, y, z, 1.7), lambda x, y, z: None if leg(x, y, z, -2.6) <= 0 and z > 11 and not (z < 14 and y < 8) else CORTEX if grain(x, y, z, 2) > 0.3 else CALLUS, soft=True)

    chock(k, (X - 15, 0, 0, X + 15, 32, 17), CALLUS, 11, lambda x, z: leg(x, 5, z, -2.6) <= 0)
    for x in range(X - 10, X + 11):
        for z in range(3, 12):
            for y in range(1, 15):
                if leg(x, y, z, -2.6) <= 0:
                    k.soft(x, y, z, CORTEX if grain(x, y, z, 2) > 0.35 else CALLUS)
    # the hall in the foot
    k.set(X - 8, 1, 47, TALLY).set(X - 8, 2, 47, TALLY).set(X - 8, 3, 47, TALLY).set(X - 8, 4, 47, LAMP)
    k.note(X - 4, 1, 46, 'Field Post, E6', 'MFLUX field post. A bed, a store and a bench. The post to the left counts every place we dig. It counts them again when they are laid.',
           'Do not sleep with your back to the wall. The wall is on the way to being the bed.', facing='south')
    for i, z in enumerate((24, 27, 30)):
        k.bed(X + 5, 1, z, 'east', ('gray', 'white', 'red')[i]).set(X + 7, 1, z, 'white_wool' if i == 1 else 'barrel[facing=up]')
        k.set(X + 6, 1, z + 1, 'barrel[facing=up]').set(X + 6, 2, z + 1, LAMP if i % 2 == 0 else 'potted_dead_bush')
    k.table(X - 3, 1, 34, 3, 7, 'spruce', ('candle[candles=3,lit=true]', 'cake', 'potted_fern'))
    for z in (35, 37, 39):
        k.chair(X - 4, 1, z, 'east').chair(X, 1, z, 'west')
    k.set(X - 7, 1, 24, 'smithing_table').set(X - 7, 1, 25, 'grindstone[face=floor,facing=east]').set(X - 7, 1, 26, 'crafting_table').set(X - 7, 1, 28, 'smoker[facing=east,lit=true]').set(X - 7, 1, 29, 'cauldron')
    k.fill(X - 7, 2, 28, X - 7, 14, 28, 'polished_blackstone_wall')
    k.shelves(X - 8, 1, 32, 'east', 1, 3)
    for z, h in ((33, 3), (34, 2), (35, 3), (36, 1), (38, 2), (39, 3), (40, 1)):
        for y in range(h):
            k.set(X - 7, 1 + y, z, 'barrel[facing=%s]' % ('east' if (y + z) % 2 else 'up'))
    k.loot(X - 6, 1, 42, 'east', kind='barrel').rug(X + 1, 41, X + 5, 45, 1, 'red', 'white')
    k.lamps(6, (X - 2, 44), (X + 4, 44)).lamps(8, (X - 2, 37), (X + 3, 34)).lamps(9, (X, 28), (X - 4, 25))
    k.zone('post', X - 6, 1, 23, X + 6, 3, 48)
    # a bed the wall has reached
    k.bed(X - 5, 1, 17, 'west', 'gray')
    k.lump((X - 13, 1, 10, X - 2, 8, 23), lambda x, y, z: min(math.dist((x, y, z), (X - 9, 2, 17)) - 3.3, math.dist((x, y, z), (X - 8, 1, 13)) - 3.0) - 0.4 * grain(x, y, z, 1.4), {CALLUS: 3, CORTEX: 1}, soft=True)

    # up the shin: a stair at the back and three rooms
    for y in (15, 26, 37, 46):
        for x in range(X - 11, X + 12):
            for z in range(Z - 12, Z + 12):
                if leg(x, y, z, -2.6) <= 0 and leg(x, 20, z) <= 0:
                    k.set(x, y, z, 'oak_planks' if (z + y) % 4 else 'stripped_oak_log[axis=x]')
    winding(k, X, Z - 4, 1, 46, 'oak', 'stripped_oak_log[axis=y]')
    y = 16
    k.desk(X + 3, y, Z + 4, 'west', 3, 'spruce', ('candle[candles=2,lit=true]', 'lantern', 'flower_pot')).shelves(X - 5, y, Z + 3, 'east', 1, 3).shelves(X - 5, y, Z + 1, 'east', 1, 2).set(X - 4, y, Z + 5, 'cartography_table').set(X + 5, y, Z - 1, 'barrel[facing=up]').set(X + 5, y + 1, Z - 1, LAMP).rug(X - 2, Z + 1, X + 1, Z + 4, y, 'red', 'white')
    k.note(X - 2, y, Z + 6, 'Signatures', 'Everybody who was posted here has signed it. That is the custom.', 'There are forty names. We were eleven.', facing='north')
    y = 27
    k.bed(X + 4, y, Z + 1, 'south', 'white').bed(X + 2, y, Z + 4, 'south', 'gray').bed(X - 2, y, Z + 5, 'south', 'white').bed(X - 5, y, Z + 1, 'south', 'red').set(X, y, Z + 6, 'barrel[facing=up]').set(X, y + 1, Z + 6, LAMP).set(X + 6, y, Z - 2, 'barrel[facing=up]').set(X - 6, y, Z - 2, 'white_wool')
    y = 38
    k.crates(X + 3, y, Z + 2, 7, spread=2).table(X - 4, y, Z + 3, 2, 2, 'oak', ('lantern', 'brewing_stand')).chair(X - 2, y, Z + 3, 'west', 'oak_stairs').loot(X - 6, y, Z - 1, 'east', kind='barrel').set(X + 6, y, Z - 2, 'white_wool')
    y = 47
    k.loot(X, y, Z + 7, 'north').set(X + 2, y, Z + 7, 'barrel[facing=up]').set(X + 2, y + 1, Z + 7, LAMP).set(X - 3, y, Z + 6, 'oak_stairs[facing=south]').set(X - 4, y, Z + 5, 'oak_stairs[facing=west]').set(X + 5, y, Z + 3, 'white_wool')
    k.note(X - 6, y, Z + 1, 'Knee', 'One can see the whole of the mend from here. It is further along than yesterday. It is always further along than yesterday.', facing='east')
    # a window or two where somebody has cut the plaster
    for (x, y, z, way) in ((X, 18, Z + 14, 'south'), (X + 14, 29, Z + 2, 'east'), (X - 14, 29, Z + 2, 'west'), (X, 40, Z + 15, 'south'), (X + 15, 18, Z + 2, 'east'), (X + 14, 4, 34, 'east'), (X - 14, 6, 43, 'west'), (X + 14, 4, 40, 'east')):
        dx, dz = {'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[way]
        for w in (-1, 0, 1):
            for h in range(3 if abs(w) == 0 else 2):
                last = None
                for d in range(16):
                    q = (x - dx * d + (w if dx == 0 else 0), y + h, z - dz * d + (w if dz == 0 else 0))
                    if not k.empty(*q):
                        if last is None:
                            last = True
                            k.set(*q, 'white_stained_glass_pane')
                        else:
                            k.set(*q, 'air')
                    elif last:
                        break

    # what they wrote on it
    ink(k, X + 1, 27, 60, 'south', lines('GET UP'), 'blue_concrete')
    ink(k, X - 2, 34, 60, 'south', HEART, 'red_concrete')
    ink(k, X, 22, 60, 'south', lines('E 6'), 'orange_concrete')
    ink(k, X - 1, 41, 60, 'south', SMILE, 'black_concrete')
    ink(k, 53, 34, Z + 2, 'east', lines('ANN'), 'magenta_concrete')
    ink(k, 53, 41, Z, 'east', FLOWER, {'#': 'magenta_concrete', '@': 'yellow_concrete', '|': 'green_concrete'})
    ink(k, 53, 22, Z + 3, 'east', SMILE, 'black_concrete')
    ink(k, 53, 7, 41, 'east', lines('SORRY'), 'purple_concrete')
    ink(k, 53, 12, 24, 'east', lines('ED 1'), 'green_concrete')
    ink(k, 0, 33, Z, 'west', lines('MFLUX'), 'black_concrete')
    ink(k, 0, 40, Z + 1, 'west', FACE, 'blue_concrete')
    ink(k, 0, 8, 36, 'west', lines('TED'), 'orange_concrete')
    ink(k, 0, 23, Z - 1, 'west', FLOWER, {'#': 'red_concrete', '@': 'yellow_concrete', '|': 'green_concrete'})

    # crutches. One leans on it, one has slid down
    WOOD = {'stripped_oak_wood': 4, 'oak_planks': 1}

    def crutch(a, b, side):
        """From the rubber foot at a to the pad at b, side is the way its two bars lie apart."""
        at = lambda t, w: tuple(a[i] + (b[i] - a[i]) * t + side[i] * w for i in range(3))  # noqa: E731
        bar(k, at(0, 0), at(0.24, 0), 0.9, lambda x, y, z: 'black_concrete' if math.dist((x, y, z), a) < 2.6 else 'stripped_oak_wood')
        for s in (-1, 1):
            wire(k, [at(0.22, 0), at(0.42, s * 2.2), at(0.98, s * 3.0)], 0.75, WOOD)
        bar(k, at(0.66, -2.8), at(0.66, 2.8), 0.8, 'gray_concrete')
        bar(k, at(1.0, -3.8), at(1.0, 3.8), 1.5, 'red_wool')
    crutch((X + 26, 1, 8), (X + 12.6, 47, 12), (0.25, 0, 1.0))
    crutch((X + 22, 1.6, 64), (X + 26, 2.4, 16), (1.0, 0, 0.08))
    for a, b, h in ((X - 12, 58, 4), (X + 12, 58, 4), (X + 16, 45, 3), (X - 14, 40, 3)):
        k.lamp(a, 1, b, h, 'oak_fence', foot='stripped_oak_wood')
    k.crates(X - 16, 1, 47, 5, spread=2)
    yard(k, FLOOR, lambda x, z: min(27 - abs(x - X - 3), 34 - abs(z - 34)), 4, stains=((MARROW, 5, 0.66), (CALLUS, 4, 0.5)))
    k.finish(ground=LAT)
    return k


# the light box

HAND = (  # from, to, how thick in the middle, how thick at the ends
    ((-5.5, -3), (-4.6, 8.6), 3.0, 4.2), ((5.4, -3), (5.6, 7.6), 1.9, 3.0),
    ((-7.0, 12.6), (-6.4, 13.2), 2.5, 2.5), ((-2.0, 12.0), (-1.4, 12.4), 2.3, 2.3), ((2.8, 12.2), (3.0, 12.4), 2.2, 2.2), ((7.2, 12.8), (7.4, 13.0), 2.0, 2.0),
    ((-8.4, 17.4), (-8.0, 17.6), 1.9, 1.9), ((-3.8, 17.2), (-3.4, 17.4), 2.1, 2.1), ((0.8, 17.2), (1.0, 17.6), 2.1, 2.1), ((5.6, 17.4), (5.8, 17.6), 2.2, 2.2),
    ((-11.4, 19.4), (-16.2, 26.6), 1.3, 2.1), ((-5.6, 21.2), (-8.8, 31.6), 1.3, 2.0), ((-1.0, 21.6), (-1.4, 33.0), 1.3, 2.1), ((3.6, 21.2), (5.8, 31.6), 1.2, 1.9), ((7.4, 20.6), (12.0, 28.8), 1.2, 1.8),
    ((-18.2, 30.0), (-21.4, 35.6), 1.2, 1.9), ((-22.8, 38.8), (-24.4, 42.4), 0.9, 1.6),
    ((-9.8, 35.2), (-11.6, 42.0), 1.1, 1.8), ((-12.4, 45.2), (-13.4, 49.0), 0.9, 1.5), ((-14.0, 51.8), (-14.6, 53.8), 0.8, 1.3),
    ((-1.6, 36.8), (-1.9, 44.4), 1.1, 1.9), ((-2.0, 47.8), (-2.1, 52.0), 0.9, 1.6), ((-2.1, 55.0), (-2.1, 57.0), 0.8, 1.3),
    ((6.6, 35.0), (8.4, 42.2), 1.1, 1.8), ((9.2, 45.4), (10.2, 49.4), 0.9, 1.5), ((10.8, 52.2), (11.3, 54.0), 0.8, 1.3),
    ((13.6, 31.8), (16.4, 37.2), 1.0, 1.6), ((17.6, 40.0), (18.9, 43.0), 0.8, 1.4), ((19.7, 45.4), (20.3, 46.8), 0.7, 1.2))


def shade(u, v):
    """How far outside of the nearest bone of the hand on the film a dot lies."""
    best = 9.0
    for a, b, thin, thick in HAND:
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / n))
        best = min(best, math.hypot(u - a[0] - dx * t, v - a[1] - dy * t) - thin - (thick - thin) * abs(2 * t - 1) ** 3)
    return best


def light_box(c):
    k = Big(c.build('insidebone_light_box', (78, 80, 52), 'a box with lamps in it and a film of a hand clipped over the front, so that the bones are windows. The corner of the film has come loose and lets one in behind it. Somebody has drawn a ring round '
                    'one of the bones, and what stands behind that bone is worth the climb'))
    seed(k, 'film')
    X, F0, F1, BACK_, FRONT = 39, 9, 73, 16, 28
    CASE, TRIM, DARK = {'light_gray_concrete': 6, 'smooth_stone': 1}, 'iron_block', 'black_concrete'
    HALF_ = 31
    # the case: a frame with round corners, louvres down its back, on two feet
    for x in range(X - HALF_ - 3, X + HALF_ + 4):
        for y in range(F0 - 3, F1 + 4):
            e = brick((x - X, y - (F0 + F1) / 2, 0), HALF_ + 3, (F1 - F0) / 2 + 3, 9, 5)
            if e > 0:
                continue
            for z in range(BACK_, FRONT + 1):
                rim = e > -3.0
                if rim:
                    k.set(x, y, z, TRIM if z in (FRONT, BACK_) and e > -1 else 'gray_concrete' if z == FRONT and e < -2 else CASE)
                elif z == BACK_:
                    slit = y % 6 in (0, 1) and abs(x - X) % 14 > 3 and 14 < y < F1 - 6
                    k.set(x, y, z, 'gray_concrete' if slit else CASE)
                    if slit and y % 6 == 0:
                        k.set(x, y, z - 1, 'light_gray_concrete')
                else:
                    k.set(x, y, z, 'air')
    for s in (-1, 1):
        for z in range(4, 44):
            h = 6 - round(abs(z - 22) * 0.24)
            for w in range(-2, 3):
                k.fill(X + s * 22 + w, 0, z, X + s * 22 + w, max(1, h), z, 'gray_concrete' if abs(w) < 2 else DARK)
        for y in range(6, 34):
            for w in range(-1, 2):
                k.soft(X + s * 22 + w, y, BACK_ - 1 - round((34 - y) * 0.36), 'iron_block' if w == 0 else 'light_gray_concrete')

    for y in range(F0 - 1, F1 + 2):
        for u in (-28, -14, 0, 14, 28):
            k.set(X + u, y, BACK_ - 1, 'smooth_stone' if y % 9 else TRIM)
        for s in (-1, 1):
            for z in (20, 24):
                k.set(X + s * (HALF_ + 4), y, z, 'smooth_stone' if y % 9 else TRIM)
    chock(k, (X - 27, 0, 3, X + 27, 14, BACK_ - 1), 'gray_concrete', 5)
    # the film. It hangs from three clips and bellies out, and its lower corner has curled up
    def belly(u, v):
        out = 2.0 * math.sin(math.pi * max(0.0, min(1.0, v / 62))) * (1 - 0.6 * (u / 31) ** 2)
        curl = max(0.0, (u - 17) + (9 - v) * 1.1) if v < 12 else 0
        return out, curl
    for x in range(X - HALF_ - 1, X + HALF_ + 2):
        for y in range(F0 - 1, F1 + 1):
            u, v = x - X, y - F0
            out, curl = belly(u, v)
            d = shade(u + 0.2, v - 1.0)
            what = 'white_concrete' if -0.75 < d <= 0 else 'white_stained_glass' if d <= 0 else 'gray_concrete' if d < 3.1 + 0.5 * math.sin(v * 0.4) else DARK
            z = FRONT - 2 + round(out)
            if curl > 9.5:
                continue
            if curl > 0:
                z = FRONT + round(curl * 0.95)
                y2 = y + round(curl * curl * 0.06)
                k.set(x, y2, z, DARK).set(x, y2, z - 1, 'gray_concrete')
                continue
            k.set(x, y, z, what).set(x, y, z - 1, what)
    ring = (8.0, 39.0)
    for x in range(X - 31, X + 32):
        for y in range(F0, F1):
            u, v = x - X, y - F0
            z = FRONT - 2 + round(belly(u, v)[0])
            if abs((u - ring[0]) * 0.97 + (v - ring[1]) * 0.24) < 3.0 and abs((v - ring[1]) * 0.97 - (u - ring[0]) * 0.24) < 1.2:
                k.set(x, y, z, 'sea_lantern')
            # what somebody drew on it: a ring round the middle joint of the first finger, and an arrow
            q = abs(math.hypot((u + 13.0) / 5.0, (v - 48.4) / 6.0) - 1) * 5
            a = rod((u, v, 0), (-28, 57, 0), (-19.4, 52, 0), 0.6)
            b = min(rod((u, v, 0), (-19.4, 52, 0), (-20.4, 55.6, 0), 0.5), rod((u, v, 0), (-19.4, 52, 0), (-23.4, 51.6, 0), 0.5))
            if q < 0.75 or min(a, b) <= 0:
                k.set(x, y, z + 1, 'red_concrete')
    ink(k, X - 24, F0 + 6, 50, 'south', lines('R'), 'white_concrete', deep=40, size=2)
    ink(k, X + 24, F0 + 50, 50, 'south', lines('E 6'), 'white_concrete', deep=40)
    for u in (-20, 0, 20):
        k.fill(X + u - 3, F1 - 1, FRONT + 1, X + u + 3, F1 + 1, FRONT + 2, TRIM).fill(X + u - 2, F1 - 5, FRONT + 1, X + u + 2, F1 - 2, FRONT + 2, 'light_gray_concrete').fill(X + u - 1, F1 + 1, FRONT, X + u + 1, F1 + 5, FRONT + 1, TRIM)

    # the lamps: six tubes from the bottom to the top. One has gone, and the stair goes round it
    IN0, IN1 = BACK_ + 1, FRONT - 4
    mid = (IN0 + IN1) // 2 + 1
    for i, u in enumerate((-26, -15, -5, 5, 15, 26)):
        dead = i == 4
        for y in range(F0, F1 + 1):
            if not dead:
                k.set(X + u, y, mid + 2, TRIM if y < F0 + 3 or y > F1 - 3 else 'pearlescent_froglight[axis=y]')
    FLOOR_ = {'smooth_stone': 3, 'light_gray_concrete': 1}
    for x in range(X - HALF_, X + HALF_ + 1):
        for z in range(IN0, FRONT - 1):
            if k.empty(x, F0 - 1, z) or z <= IN1:
                k.set(x, F0 - 1, z, FLOOR_)
    levels = (F0 + 15, F0 + 30, F0 + 45, F0 + 56)

    def deck(y, u0, u1, deep=3, broken=()):
        for u in range(u0, u1 + 1):
            if any(a <= u <= b for a, b in broken):
                k.set(X + u, y, IN0, 'smooth_stone_slab[type=top]')
                continue
            for z in range(IN0, IN0 + deep):
                k.set(X + u, y, z, 'oak_planks' if u % 3 else 'stripped_oak_log[axis=z]')
            if u % 2 == 0:
                k.soft(X + u, y + 1, IN0 + deep - 1, 'iron_bars') if u % 6 else k.soft(X + u, y + 1, IN0 + deep - 1, 'oak_fence')
    # first the stair round the dead tube
    helix(k, X + 15, mid, 0.9, 3.3, F0, levels[0] + 1, 'smooth_stone_slab', turn=0.167, per=6)
    for y in range(F0, F1 + 1):
        k.set(X + 15, y, mid, 'iron_block' if y < F0 + 3 or y > F1 - 3 else 'gray_stained_glass')
    deck(levels[0], -28, 12)
    for x in range(X + 9, X + 12):
        for z in range(IN0 + 3, IN0 + 7):
            k.set(x, levels[0], z, 'oak_planks')
        k.air(x, levels[0] + 1, IN0 + 2, x, levels[0] + 1, IN0 + 3)
    k.ladder(X - 29, IN0 + 1, levels[0] - 1, levels[1], 'east', 'light_gray_concrete')
    k.fill(X - 29, levels[0], IN0, X - 29, levels[0], IN0 + 2, 'oak_planks').set(X - 29, levels[0], IN0 + 1, 'oak_planks').set(X - 29, levels[0] + 1, IN0 + 1, 'ladder[facing=east]')
    deck(levels[1], -28, 27, broken=((-9, -5), (9, 14)))
    k.ladder(X + 29, IN0 + 1, levels[1] + 1, levels[2], 'west', 'light_gray_concrete')
    k.fill(X + 28, levels[1], IN0, X + 29, levels[1], IN0 + 2, 'oak_planks')
    deck(levels[2], -20, 28, broken=((2, 6),))
    # behind the bone somebody has marked
    bu, bv = -13, 45
    for u in range(bu - 4, bu + 5):
        for z in range(IN0, FRONT - 2 + 2):
            if k.empty(X + u, levels[2], z):
                k.set(X + u, levels[2], z, 'oak_planks')
    k.loot(X + bu, levels[2] + 1, IN1 + 1, 'north').set(X + bu + 2, levels[2] + 1, IN1 + 1, 'barrel[facing=up]').set(X + bu + 2, levels[2] + 2, IN1 + 1, LAMP).set(X + bu - 3, levels[2] + 1, IN0 + 1, 'oak_stairs[facing=west]')
    k.note(X + bu - 2, levels[2] + 1, IN1 + 1, 'Reading', 'There is something in this one. It is square and it has a lid.', 'It was there on the first film and it is there on this one. There is nothing about it in the notes. So we have put a ring round it.', facing='north')
    # and all the way up, for the view through the fingertips
    k.ladder(X - 21, IN0 + 1, levels[2] + 1, levels[3], 'east', 'light_gray_concrete')
    k.fill(X - 21, levels[2], IN0, X - 21, levels[2], IN0 + 2, 'oak_planks').fill(X - 22, levels[2] + 1, IN0 + 1, X - 22, levels[3], IN0 + 1, 'light_gray_concrete')
    deck(levels[3], -20, 6, 3)
    for u in range(-6, 3):
        for z in range(IN0 + 3, FRONT - 1):
            if k.empty(X + u, levels[3], z):
                k.set(X + u, levels[3], z, 'oak_planks')
    k.loot(X + 4, levels[3] + 1, IN0 + 1, 'west', kind='barrel').set(X - 4, levels[3] + 1, IN1 - 1, 'white_wool').set(X - 1, levels[3] + 1, IN1, 'oak_stairs[facing=north]')
    # the bottom of the box, where the one who minded the lamps lived
    y = F0
    k.bed(X - 24, y, IN0 + 1, 'west', 'white').set(X - 23, y, IN0, 'barrel[facing=up]').set(X - 23, y + 1, IN0, 'potted_dead_bush').table(X - 19, y, IN0 + 1, 3, 2, 'oak', ('candle[candles=2,lit=true]', 'cake')).chair(X - 18, y, IN0 + 3, 'north', 'oak_stairs')
    k.set(X - 12, y, IN0, 'smoker[facing=south,lit=true]').set(X - 11, y, IN0, 'crafting_table').set(X - 9, y, IN0, 'barrel[facing=up]').set(X - 8, y, IN0, 'barrel[facing=south]').set(X - 9, y + 1, IN0, 'barrel[facing=up]').shelves(X - 3, y, IN0, 'south', 4, 3)
    for i in range(5):
        k.set(X + 5 + i % 3, y + i // 3, IN0 + (i % 2), 'pearlescent_froglight[axis=x]' if i % 2 else 'iron_block')
    k.note(X - 6, y, IN0 + 2, 'Lamps', 'Six tubes. Five work. The sixth went on the first evening and we go up round it.', 'It is not plugged in. We have looked.', facing='south')

    # up to the corner that has come loose
    for i in range(8):
        k.fill(X + 23, 0, FRONT + 11 - i, X + 28, i, FRONT + 11 - i, 'oak_planks') if i else None
        for x in range(X + 23, X + 29):
            k.set(x, i + 1, FRONT + 10 - i, 'oak_stairs[facing=north]').air(x, i + 2, FRONT + 10 - i, x, i + 5, FRONT + 10 - i)
            k.fill(x, 0, FRONT + 10 - i, x, i, FRONT + 10 - i, 'oak_planks')
    for x in range(X + 23, X + 29):
        for z in range(FRONT - 4, FRONT + 4):
            k.set(x, F0 - 1, z, 'oak_planks' if z % 3 else 'stripped_oak_log[axis=x]')
            k.air(x, F0, z, x, F0 + 3, z)
    # the flex, which goes nowhere, and the plug at the end of it
    wire(k, smooth([(X, 9, BACK_ - 1), (X, 4, BACK_ - 5), (X + 6, 1, 7), (X + 16, 1, 6), (X + 26, 1, 9), (X + 33, 1, 6)], 8), 0.9, DARK)
    k.lump((X + 30, 0, 1, 77, 9, 13), lambda x, y, z: max(brick((x - X - 34, y - 3.4, z - 6), 3.4, 3.2, 4.2, 1.2), 1 - y), 'white_concrete')
    for z in (4, 8):
        k.fill(X + 36, 3, z, X + 38, 4, z, 'waxed_copper_block')
    # a desk in front with a stool, for whoever has to read it
    k.desk(X - 14, 1, FRONT + 12, 'south', 4, 'spruce', ('lantern', 'candle[candles=2,lit=true]', 'air', 'flower_pot')).crates(X - 22, 1, FRONT + 10, 5, spread=2)
    k.note(X - 18, 1, FRONT + 14, 'Plate 6', 'Taken to see how far in the crews had got. It is a hand. Nobody was asked to hold one up.', 'The bright band is a ring. It is not on the second plate.', facing='south')
    for x, z in ((X - 28, FRONT + 9), (X + 8, FRONT + 10), (X + 33, FRONT + 11), (X - 30, 9), (X + 12, 11)):
        k.lamp(x, 1, z, 4, 'iron_bars', foot='smooth_stone')
    yard(k, FLOOR, lambda x, z: min(39 - abs(x - X), 26 - abs(z - 26)), 4, stains=((MARROW, 5, 0.66), (CALLUS, 4, 0.5)))
    k.finish(ground=LAT)
    return k
