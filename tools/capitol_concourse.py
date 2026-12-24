"""The Concourse, the hall in the middle of the Capitol. An octagon under a dome with two galleries round it, four glass roofed arcades of shops that lead in from
the avenues and both lines of the monorail, which cross in the middle at two heights. Everything here is in the city's frame, see capitol_plan."""

import json
import math
import os
import sys

from capitol_plan import streets, HIGH, LOW, Piece
from craft import BACK
from places_local import Local

R2 = math.sqrt(2)
CU = 'waxed_oxidized_cut_copper'
WALL = {'polished_calcite_bricks': 6, 'polished_calcite': 2, 'calcite': 1}
TRIM = 'smooth_quartz'
BASE = {'polished_tuff': 4, 'tuff_bricks': 1}
FLOOR = 'polished_calcite'
GOLD = 'gold_block'
GLASS = 'light_blue_stained_glass'
BARS = 'waxed_oxidized_copper_bars'
LAMP = 'waxed_oxidized_copper_lantern[hanging=true]'
CHAIN = 'waxed_oxidized_copper_chain[axis=y]'
LOWER, UPPER, ROOF = 13, 22, 30
IN, OUT, EDGE = 26.25, 29.1, 20.25


def d8(x, z):
    """How far out a place is in the measure of the octagon."""
    return max(abs(x), abs(z), (abs(x) + abs(z)) / R2)


def face(x, z):
    """The side of the octagon a place lies towards and how far along it from its middle."""
    ax, az = abs(x), abs(z)
    if (ax + az) / R2 > max(ax, az):
        return ('s' if z > 0 else 'n') + ('e' if x > 0 else 'w'), (ax - az) / R2
    return (('e' if x > 0 else 'w'), z) if ax >= az else (('s' if z > 0 else 'n'), x)


def cells(reach):
    for x in range(-reach, reach + 1):
        for z in range(-reach, reach + 1):
            yield x, z


def hole(t, y, t0, w, y0, y1):
    """-1 inside an opening with a round head that springs at y1, 0 on its frame, 1 clear of it."""
    u = abs(t - t0)
    for grow, answer in ((0.35, -1), (1.4, 0)):
        if u <= w + grow and y0 <= y <= y1 + math.sqrt((w + grow) ** 2 - u * u):
            return answer
    return 1


# what is cut into each kind of side: what it is, its middle, half its width, its foot and where its head springs
HOLES = {
    'flat': (('way', 0, 5, 1, 6), ('glass', 0, 7, 24, 22), ('way', -9, 1, 14, 16), ('way', 9, 1, 14, 16)),
    'low': (('way', 0, 3.2, 11, 16), ('glass', -7.4, 1.4, 15, 18), ('glass', 7.4, 1.4, 15, 18), ('way', 0, 1.6, 1, 4), ('glass', -6.4, 1.6, 3, 7), ('glass', 6.4, 1.6, 3, 7),
            ('glass', 0, 3.2, 24, 25), ('glass', -7.4, 1.4, 24, 26), ('glass', 7.4, 1.4, 24, 26)),
    'high': (('way', 0, 3.2, 20, 25), ('glass', 0, 3.6, 3, 7), ('glass', -7.4, 1.4, 3, 8), ('glass', 7.4, 1.4, 3, 8), ('glass', -7.4, 1.4, 15, 18), ('glass', 7.4, 1.4, 15, 18),
             ('glass', -7.4, 1.4, 24, 26), ('glass', 7.4, 1.4, 24, 26)),
}


def kind(side):
    return 'flat' if len(side) == 1 else 'low' if side in ('ne', 'sw') else 'high'


def stone(side, t, d, y):
    """One block of the octagon's wall, three deep."""
    inner, outer = d < 27.1, d > 28.3
    if y == 0:
        return BASE
    for what, t0, w, y0, y1 in HOLES[kind(side)]:
        at = hole(t, y, t0, w, y0, y1)
        if at == 1:
            continue
        if at == -1:
            if what == 'way':
                return None
            if inner or outer:
                return TRIM if y == y0 - 1 else None
            u = t - t0
            bar = abs(u) < 0.4 and w > 2 or abs(abs(u) - 3) < 0.4 and w > 5 or (y - y0) % 4 == 3 and w > 2
            return CU if bar else GLASS
        if outer or inner:
            crown = abs(t - t0) < 0.8 and y > y1
            return GOLD if crown and w > 3 and outer else TRIM
    if y <= 2:
        return BASE
    if y in (LOWER, UPPER) or y == ROOF:
        return TRIM
    if y == ROOF - 1 and outer:
        return CU
    if abs(t) > 9.6 or inner and abs(abs(t) - 5.6) < 0.6:
        return TRIM
    return WALL


def shell(k):
    for x, z in cells(30):
        d = d8(x, z)
        if IN < d <= OUT:
            side, t = face(x, z)
            for y in range(ROOF + 1):
                block = stone(side, t, d, y)
                if block:
                    k.set(x, y, z, block)
        elif OUT < d <= 30.2:
            side, t = face(x, z)
            # What stands out of the wall: the foot, the string courses, the corners and the cornice.
            hall = kind(side) == 'flat' and abs(t) < 14
            for y in range(ROOF + 2):
                if hall and y < 20:
                    continue
                free = any(hole(t, y, t0, w, y0, y1) < 1 for _, t0, w, y0, y1 in HOLES[kind(side)])
                corner = abs(t) > 9.8
                if y <= 1:
                    k.set(x, y, z, BASE if not free else FLOOR if y == 0 else 'air')
                elif y == 2 and not free:
                    k.set(x, y, z, 'polished_tuff_slab')
                elif y in (LOWER, UPPER) and not free or y in (ROOF - 1, ROOF):
                    k.set(x, y, z, TRIM if y != ROOF - 1 else CU + '_slab[type=top]')
                elif corner and y < ROOF:
                    k.set(x, y, z, 'quartz_pillar' if y not in (3, ROOF - 2) else 'chiseled_quartz_block')
                elif y == ROOF + 1:
                    k.set(x, y, z, 'chiseled_quartz_block' if corner else 'calcite_wall')
    # An urn on every corner of the roof.
    for a, b in ((30, 12), (12, 30)):
        for sx in (1, -1):
            for sz in (1, -1):
                k.set(sx * a, ROOF + 2, sz * b, CU).set(sx * a, ROOF + 3, sz * b, GOLD).set(sx * a, ROOF + 4, sz * b, 'waxed_oxidized_lightning_rod[facing=up]')


def rose(x, z):
    """What a compass rose of sixteen points has at a place, or None beside its points. Each point has a light and a dark half."""
    r, a = math.hypot(x, z), math.atan2(z, x) / math.tau * 16
    n = round(a)
    off = (a - n) * math.tau / 16 * r
    long, wide, light = ((13.2, 0.3, CU), (6.6, 0.42, GOLD), (10.4, 0.3, TRIM), (6.6, 0.42, GOLD))[n % 4]
    if r < 3.4 or abs(off) > (long - r) * wide:
        return None
    return light if off < 0 else 'polished_tuff'


def ground(k):
    """The floor: a compass rose under the crossing, bands of dark stone that follow the walls and a ring where players land."""
    for x, z in cells(30):
        d, r = d8(x, z), math.hypot(x, z)
        if d > IN:
            continue
        spot = math.hypot(x, z - 12)
        if spot <= 4.4:
            block = GOLD if spot < 0.5 else CU if 3.5 < spot else 'chiseled_quartz_block' if spot < 1.5 else TRIM
        elif r <= 13.6:
            block = rose(x, z) or (FLOOR if r < 3.4 or (x + z) % 2 else 'calcite')
        elif r <= 14.8:
            block = GOLD if abs(math.atan2(z, x) / math.tau * 16 - round(math.atan2(z, x) / math.tau * 16)) * r < 1.1 else 'polished_blackstone'
        elif 19.4 < d <= 20.6 or d > 25.2:
            block = 'polished_tuff'
        elif d > 20.6:
            block = 'chiseled_tuff_bricks' if (x % 4 == 0 and z % 4 == 0) else FLOOR
        else:
            block = FLOOR if (x + z) % 6 and (x - z) % 6 else 'polished_diorite'
        k.set(x, 0, z, block)


def gallery(k, y, gap):
    """A floor along all eight walls. gap(x, z) says where the rail runs through it."""
    for x, z in cells(27):
        d = d8(x, z)
        if not EDGE < d <= IN or abs(gap(x, z)) < 4:
            continue
        side, t = face(x, z)
        k.set(x, y, z, TRIM if d < 21.3 or d > 25.2 else 'polished_tuff' if (x + z) % 5 == 0 and (x - z) % 5 == 0 else FLOOR)
        k.set(x, y - 1, z, CU if d < 21.3 else TRIM if round(t) % 4 == 0 else 'smooth_quartz_slab[type=top]')
        if d < 21.3 or abs(gap(x, z)) == 4 and d < IN:
            k.set(x, y + 1, z, BARS)


def platforms(k, y, gap, along, beam):
    """The two platforms of a line, with the beam between them."""
    for x, z in cells(30):
        g, s, d = gap(x, z), along(x, z), d8(x, z)
        if d > 30.4:
            continue
        if abs(g) <= 1:
            k.set(x, beam, z, 'polished_tuff' if g else 'waxed_oxidized_copper').set(x, beam - 1, z, 'smooth_quartz' if g == 0 or s % 8 > 1 else CU)
            if g == 0 and d < OUT and s % 6 == 0:
                k.set(x, beam - 2, z, 'waxed_oxidized_copper_bulb[lit=true]')
        elif abs(g) < 4:
            # A ledge a step down, so nobody who walks off the edge falls to the floor below.
            k.set(x, beam, z, 'waxed_oxidized_copper_grate')
        elif d <= EDGE + 1 and abs(g) <= 9:
            edge = abs(g)
            k.set(x, y, z, 'polished_blackstone' if edge == 4 else GOLD if edge == 5 and s % 4 == 0 else 'polished_tuff' if edge in (5, 9) else FLOOR)
            k.set(x, y - 1, z, CU if edge in (4, 9) else 'smooth_quartz_slab[type=top]')
            if edge == 9 and d <= EDGE:
                k.set(x, y + 1, z, BARS)


def columns(k):
    """Sixteen columns that carry the dome and eight slender ones under the platforms."""
    for x, z in [(sx * a, sz * b) for a, b in ((21, 6), (6, 21), (19, 11), (11, 19)) for sx in (1, -1) for sz in (1, -1)]:
        k.fill(x, 1, z, x, ROOF - 1, z, 'quartz_pillar[axis=y]')
        for y in (1, LOWER + 1, UPPER + 1):
            k.set(x, y, z, 'chiseled_quartz_block')
        for y in (LOWER - 2, UPPER - 2, ROOF - 2):
            k.set(x, y, z, GOLD)
        for y in (1, LOWER - 1, UPPER - 1, ROOF - 1):
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                k.soft(x + dx, y, z + dz, 'quartz_stairs[facing=%s,half=%s]' % ({(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[(dx, dz)], 'bottom' if y == 1 else 'top'))
    for x, z, top in ((10, -2, LOW), (2, -10, LOW), (-2, 10, LOW), (-10, 2, LOW), (10, 2, HIGH), (2, 10, HIGH), (-2, -10, HIGH), (-10, -2, HIGH)):
        k.fill(x, 1, z, x, top - 1, z, 'waxed_oxidized_copper').set(x, 1, z, 'chiseled_quartz_block').set(x, top - 1, z, 'chiseled_quartz_block').set(x, 6, z, GOLD)
    # The piers of the beams.
    for s, top, sign in ((1, LOW - 2, -1), (-1, LOW - 2, -1), (1, HIGH - 2, 1), (-1, HIGH - 2, 1)):
        for x in (12, 13):
            for z in (12, 13):
                k.fill(s * x, 1, s * sign * z, s * x, top, s * sign * z, WALL).set(s * x, 1, s * sign * z, BASE).set(s * x, top, s * sign * z, TRIM).set(s * x, top // 2, s * sign * z, CU)


def stairs(k, s):
    """A landing with two ways up to it and two flights that part from it to the lower gallery, with water falling between them."""
    def put(x, y, z, block):
        for word in ('east', 'west', 'south', 'north'):
            if s < 0 and '=' + word in block:
                block = block.replace('=' + word, '=' + BACK[word])
                break
        k.set(s * x, y, s * z, block)
    st = 'quartz_stairs[facing=%s]'
    for a in range(7, 11):
        for i in range(3):
            put(4 + i, 1 + i, a, st % 'east')
            put(a, 1 + i, 4 + i, st % 'south')
            for y in range(1, 1 + i):
                put(4 + i, y, a, TRIM)
                put(a, y, 4 + i, TRIM)
        for b in range(7, 11):
            for y in range(1, 4):
                put(a, y, b, TRIM if y < 3 else 'polished_tuff' if a in (7, 10) or b in (7, 10) else CU)
        for i in range(9):
            y = 4 + i
            put(11 + i, y, a, st % 'east')
            put(a, y, 11 + i, st % 'south')
            # Vaulted underneath, so the hall behind stays open.
            for low in range(1, y):
                if low >= y - 1 or (i < 3 or a in (7, 10) and not (4 <= i <= 7 and low < 5 + (i in (5, 6)))):
                    put(11 + i, low, a, WALL)
                    put(a, low, 11 + i, WALL)
        put(20, LOWER, a, TRIM)
        put(a, LOWER, 20, TRIM)
    # Rails up both sides.
    for i in range(3):
        for a in (6, 11):
            for x, z in ((4 + i, a), (a, 4 + i)):
                if a == 11 or i < 2:
                    put(x, 1 + i, z, 'calcite_wall')
                    for y in range(1, 1 + i):
                        put(x, y, z, WALL)
    for i in range(-1, 9):
        for a in (6, 11):
            if a == 6 and i < 0 or a == 11 and i < 1:
                continue
            y = 4 + max(0, i)
            for x, z in ((11 + i, a), (a, 11 + i)):
                for low in range(max(1, y - 1), y + 1):
                    put(x, low, z, TRIM)
                put(x, y + 1, z, BARS)
    # The fall and its basin.
    for x in range(11, 18):
        for z in range(11, 18):
            if x + z <= 29 and not (x in (12, 13) and z in (12, 13)):
                rim = x == 11 or z == 11 or x + z >= 28
                put(x, 0, z, 'prismarine_bricks')
                if rim:
                    if k.empty(s * x, 1, s * z):
                        put(x, 1, z, TRIM)
                else:
                    put(x, 1, z, 'water')
    for x, z in ((14, 15), (15, 14)):
        put(x, LOWER - 2, z, 'water')
        put(x, LOWER - 1, z, CU)
        put(x + (x == 15), LOWER - 2, z + (z == 15), CU)


def climb(k, side):
    """Nine steps from the lower gallery to the upper one along a wall."""
    p = Local(k, *{'east': (26, 6), 'south': (6, 26), 'west': (-26, -6), 'north': (-6, -26)}[side], BACK[side])
    # a runs to the right of somebody who looks from this wall into the hall, b goes back into the wall, so the flight lies at b 0 to -2.
    way, up = (1, '<right>') if side in ('east', 'west') else (-1, '<left>')
    for i in range(9):
        for b in (0, -1, -2):
            a = i * way
            p.fill(a, UPPER - 1, b, a, UPPER + 1, b, 'air') if i >= 3 else None
            if i < 8:
                p.set(a, LOWER + 1 + i, b, 'quartz_stairs[facing=%s]' % up)
                p.fill(a, LOWER + 1, b, a, LOWER + i, b, WALL) if i else None
            else:
                p.set(a, UPPER, b, TRIM).set(a, UPPER - 1, b, CU)
        if i < 8:
            p.fill(i * way, LOWER + 1, -3, i * way, LOWER + 1 + i, -3, TRIM).set(i * way, LOWER + 2 + i, -3, BARS)
        if 3 <= i < 8:
            p.set(i * way, UPPER + 1, -3, BARS)
    for b in (0, -1, -2):
        p.set(3 * way - way, UPPER + 1, b, BARS)


def dormers(k, foot):
    """Twelve windows that stand out of the dome between its ribs, each under a round roof of its own."""
    for x, z in cells(25):
        flat, a = math.hypot(x, z), math.atan2(z, x) / math.tau * 12
        u = (a - math.floor(a) - 0.5) * math.tau / 12 * flat
        if not 19 < flat <= 24.4 or abs(u) > 2.7:
            continue
        for j in range(2, 11):
            top = 6.4 + math.sqrt(2.7 * 2.7 - u * u)
            if j > top + 0.3 or flat < math.sqrt(22.3 ** 2 - j * j) - 0.4:
                continue
            pane = abs(u) <= 1.35 and 3 <= j <= 6.4 + math.sqrt(1.35 ** 2 - u * u)
            if flat > 23.4:
                block = None if pane else GOLD if abs(u) < 0.55 and j > top - 1 else TRIM
            elif flat > 22.4:
                block = GLASS if pane else TRIM if j == 2 else CU
            else:
                block = 'pearlescent_froglight[axis=y]' if pane else CU
            if block:
                k.set(x, foot + j, z, block)


def dome(k):
    # The roof over the galleries, which climbs to the drum.
    for x, z in cells(30):
        d, r = d8(x, z), math.hypot(x, z)
        if d <= OUT and r > 20.4:
            k.set(x, ROOF, z, TRIM if d > 21.4 else 'chiseled_quartz_block')
            h = max(0, (OUT - d) / 2.2)
            if r > 22.6 and h >= 0.5:
                k.fill(x, ROOF + 1, z, x, ROOF + int(h), z, CU) if h >= 1 else None
                if h % 1 >= 0.5:
                    k.set(x, ROOF + 1 + int(h), z, CU + '_slab')
    foot, head = ROOF + 1, ROOF + 12
    for x, z in cells(27):
        r, a = math.hypot(x, z), math.atan2(z, x) / math.tau * 24
        u = (a - round(a)) * math.tau / 24 * r      # from the middle of the nearest pier
        v = (a - math.floor(a) - 0.5) * math.tau / 24 * r   # from the middle of the nearest window
        if 20.4 < r <= 22.6:
            for y in range(foot, head + 1):
                w = hole(v, y, 0, 1.1, foot + 4, head - 4)
                k.set(x, y, z, GLASS if w == -1 and r > 21.4 else 'air' if w == -1 else TRIM if w == 0 or y > head - 2 or y < foot + 3 else WALL)
        elif 22.6 < r <= 25.4:
            k.set(x, foot + 3, z, TRIM)
            k.set(x, head, z, TRIM).set(x, head - 1, z, CU + '_slab[type=top]' if r > 24.5 else TRIM)
            if r > 24.4 and abs(u) < 0.6:
                k.fill(x, foot + 4, z, x, head - 2, z, 'quartz_pillar[axis=y]').set(x, foot + 4, z, 'chiseled_quartz_block').set(x, head - 2, z, 'chiseled_quartz_block')
            if r > 24.4:
                k.set(x, head + 1, z, 'chiseled_quartz_block' if abs(u) < 0.6 else 'calcite_wall')
    # Two skins: verdigris outside, coffers and stars inside.
    for x, z in cells(24):
        flat, a = math.hypot(x, z), math.atan2(z, x) / math.tau
        rib = abs(a * 24 - round(a * 24)) * math.tau / 24 * flat < 0.6
        for j in range(26):
            r = math.sqrt(flat * flat + j * j)
            if flat < 3.6:
                continue
            row = int(math.degrees(math.atan2(j, flat)) / 9)
            ring = int(math.degrees(math.atan2(j + 1, flat)) / 9) != row
            if 21.75 < r <= 22.85:
                high = math.degrees(math.atan2(j, flat))
                b = abs(a * 12 - round(a * 12)) * math.tau / 12 * flat
                k.set(x, head + 1 + j, z, TRIM if b < 0.6 or 76 < high else 'waxed_oxidized_chiseled_copper' if j == 0 else 'waxed_oxidized_copper' if 40 < high < 44 or 60 < high < 64 else CU)
            elif 20.75 < r <= 21.75:
                mid = abs(a * 24 % 1 - 0.5) * math.tau / 24 * flat < 0.5
                k.set(x, head + 1 + j, z, TRIM if rib or ring else GOLD if mid and row % 2 else 'pearlescent_froglight[axis=y]' if mid and int(a * 24) % 2 == 0 else 'waxed_oxidized_copper')
    dormers(k, head + 1)
    y = head + 22
    k.disc(0, y, 0, 5, TRIM, inner=4).disc(0, y + 1, 0, 5, 'calcite_wall', inner=5)
    for i in range(12):
        a = math.tau * i / 12
        x, z = round(4 * math.cos(a)), round(4 * math.sin(a))
        k.fill(x, y + 1, z, x, y + 7, z, 'quartz_pillar[axis=y]')
    k.drum(0, y + 1, y + 6, 0, 3.2, GLASS, inside=None)
    k.disc(0, y + 8, 0, 5, CU).disc(0, y + 7, 0, 4, TRIM, inner=4).disc(0, y + 7, 0, 2, 'pearlescent_froglight[axis=y]')
    k.dome(0, y + 9, 0, 4, CU).fill(0, y + 13, 0, 0, y + 14, 0, GOLD).set(0, y + 15, 0, 'waxed_oxidized_copper').set(0, y + 16, 0, GOLD).fill(0, y + 17, 0, 0, y + 19, 0, 'waxed_oxidized_lightning_rod[facing=up]')
    # A ring of lights on long chains, over the roofs of the trains.
    k.disc(0, ROOF + 1, 0, 9, CU, inner=9).disc(0, ROOF + 2, 0, 9, 'waxed_oxidized_copper_grate', inner=9)
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        x, z = round(9 * math.cos(a)), round(9 * math.sin(a))
        k.set(x, ROOF + 1, z, GOLD).set(x, ROOF, z, LAMP)
        if i % 3 == 1:
            top = ROOF + 3
            while k.empty(x, top, z) and top < 90:
                k.set(x, top, z, CHAIN)
                top += 1


# the floor of the hall

def map_table(k):
    """A round table under the crossing with the whole city on it, small enough to look over."""
    for x, z in cells(4):
        r = math.hypot(x, z)
        if r <= 2.4:
            k.set(x, 1, z, CU if r > 1.5 else 'polished_tuff')
        elif r <= 3.7:
            side = ('east' if x < 0 else 'west') if abs(x) > abs(z) else ('south' if z < 0 else 'north')
            k.set(x, 1, z, 'quartz_stairs[facing=%s,half=top]' % side)
    k.set(0, 2, 0, 'waxed_oxidized_copper_bulb[lit=true]').set(0, 3, 0, 'waxed_oxidized_lightning_rod[facing=up]')
    for s in (-1, 1):
        k.set(s, 2, 0, 'smooth_quartz_slab').set(0, 2, s, 'smooth_quartz_slab')
        # The two loops of the rail with a mast in one and a fountain in the other.
        k.set(s * 2, 2, 1, 'waxed_oxidized_copper_chain[axis=x]').set(s * 2, 2, -1, 'waxed_oxidized_copper_chain[axis=x]').set(s * 3, 2, 0, 'waxed_oxidized_copper_chain[axis=z]')
        k.set(s, 2, s, 'moss_carpet').set(s, 2, -s, 'moss_carpet')
    k.set(2, 2, 0, 'end_rod[facing=up]').set(-2, 2, 0, 'light_blue_candle[candles=4,lit=false]')
    # The Assembly and the library to the north, the gate, the doorway and the lake to the south.
    k.set(0, 2, -2, 'calcite_wall').set(0, 2, -3, 'chiseled_quartz_block').set(-1, 2, -2, 'white_candle[candles=3,lit=false]').set(1, 2, -2, 'white_candle[candles=2,lit=false]')
    k.set(-1, 2, -3, 'potted_azalea_bush').set(1, 2, -3, 'potted_azalea_bush')
    k.set(0, 2, 2, 'moss_carpet').set(1, 2, 2, 'cyan_candle[candles=3,lit=true]').set(-1, 2, 2, 'blue_carpet').set(1, 2, 3, 'potted_flowering_azalea_bush').set(-1, 2, 3, 'potted_fern')
    k.marker('arrivals_court.map_plinth', 0, 2, 3, 'south')


def tickets(k):
    """A round ticket office about the pier in the north east, with the board of departures standing on its roof."""
    cx, cz = 12.5, -12.5
    for x in range(8, 18):
        for z in range(-17, -7):
            dx, dz = x - cx, z - cz
            r = math.hypot(dx, dz)
            back = dx > 0 and dz < 0 and abs(dx + dz) < 1.1       # the clerk's own door, away from the hall
            if r <= 3.9:
                k.set(x, 0, z, 'polished_blackstone' if r > 2.9 else 'dark_oak_planks')
            if 2.9 < r <= 3.9:
                post = abs(abs(dx) - abs(dz)) > 2.4 and min(abs(dx), abs(dz)) > 0.6
                if back:
                    continue
                k.set(x, 1, z, 'polished_tuff').set(x, 2, z, 'quartz_pillar[axis=y]' if post else 'dark_oak_slab').set(x, 4, z, TRIM)
                k.set(x, 3, z, 'quartz_pillar[axis=y]' if post else 'light_blue_stained_glass_pane')
            if r <= 4.7:
                k.set(x, 5, z, CU + '_slab' if r > 3.9 else CU)
    for x, z in ((10, -12), (12, -10), (15, -13), (13, -15)):
        k.set(x, 4, z, LAMP)
    k.set(11, 1, -11, 'dark_oak_stairs[facing=north]').set(14, 1, -14, 'barrel[facing=up]').set(14, 2, -14, 'decorated_pot[facing=south]').set(11, 1, -14, 'chiseled_bookshelf[facing=south,slot_1_occupied=true,slot_4_occupied=true]')
    # The board: four dark faces in a frame, which the trains' clock writes on.
    for x in range(10, 16):
        for z in range(-15, -9):
            rim = x in (10, 15), z in (-15, -10)
            if any(rim):
                k.set(x, 6, z, TRIM).set(x, 10, z, TRIM).set(x, 11, z, CU + '_slab')
                for y in (7, 8, 9):
                    k.set(x, y, z, 'waxed_oxidized_copper' if all(rim) else 'black_concrete')
            else:
                k.set(x, 10, z, TRIM).set(x, 11, z, CU)
    for x in (10, 15):
        for z in (-15, -10):
            k.set(x, 11, z, GOLD)
    k.mark('departures_west', 9, 8, -12).mark('departures_south', 12, 8, -9)
    # Rails that make a queue.
    for x, z in ((6, -11), (7, -10), (8, -9), (9, -8), (10, -7), (11, -6)):
        if x not in (8, 9):
            k.set(x, 1, z, 'waxed_oxidized_copper_bars')
    k.station('notice_board', 8, 1, -18, 'south')
    k.set(7, 1, -18, 'quartz_pillar[axis=y]').set(7, 2, -18, LAMP.replace('true', 'false')).set(9, 1, -18, 'quartz_pillar[axis=y]').set(9, 2, -18, LAMP.replace('true', 'false'))


def lounge(k):
    """Seats round the pier in the south west with green behind them, and the waystone near where people land."""
    cx, cz = -12.5, 12.5
    for x in range(-18, -6):
        for z in range(7, 19):
            dx, dz = x - cx, z - cz
            r = math.hypot(dx, dz)
            if 1 < r <= 2.6:
                k.set(x, 0, z, 'rooted_dirt').set(x, 1, z, 'moss_block' if (x + z) % 3 else 'flowering_azalea_leaves[persistent=true]')
                k.set(x, 2, z, ('azalea', 'fern', 'flowering_azalea', 'white_tulip', 'fern')[(x * 3 + z) % 5] if (x + z) % 3 else 'air')
            elif 2.6 < r <= 3.7:
                side = ('west' if dx > 0 else 'east') if abs(dx) > abs(dz) else ('north' if dz > 0 else 'south')
                corner = abs(abs(dx) - abs(dz)) < 0.6
                k.set(x, 1, z, 'chiseled_quartz_block' if corner else 'dark_oak_stairs[facing=%s]' % side)
                if corner:
                    k.set(x, 2, z, LAMP.replace('true', 'false'))
            elif 3.7 < r <= 5:
                k.set(x, 0, z, 'polished_tuff')
    for x, z in cells(3):
        r = math.hypot(x, z)
        if r <= 2.4:
            k.set(x - 7, 0, z + 5, GOLD if 1.5 < r else CU)
    k.station('field_waystone', -7, 1, 5, 'east')
    # A low table with a chess board and two seats, for whoever waits.
    for x, z in ((-16, 5), (-5, 16)):
        k.set(x, 1, z, 'dark_oak_fence').set(x, 2, z, 'dark_oak_pressure_plate').set(x - 1, 1, z, 'dark_oak_stairs[facing=west]').set(x + 1, 1, z, 'dark_oak_stairs[facing=east]')


def season(k):
    """Where the planters, the pumpkins, the lights and the carpets of the season go."""
    slots = {'planters': [], 'accents': [], 'lights': [], 'runners': []}
    for s in (-1, 1):
        for a in (7, -7):
            slots['planters'] += [(s * 24, 1, a), (a, 1, s * 24)]
        for a in (8, -8):
            slots['accents'] += [(s * 24, 1, a), (a, 1, s * 24)]
        for a in (6, -6):
            slots['lights'] += [(s * 25, 1, a), (a, 1, s * 25)]
        slots['runners'] += [(-1, 1, min(s * 28, s * 46), 1, max(s * 28, s * 46)), (min(s * 28, s * 46), 1, -1, max(s * 28, s * 46), 1)]
    k.site['season'] = slots


# the arcades

ORE = {'raw_iron_block': 2, 'raw_copper_block': 2, 'coal_block': 2, 'raw_gold_block': 1, 'iron_ore': 1, 'deepslate_redstone_ore': 1, 'lapis_ore': 1}
BOOKS = {'bookshelf': 6, 'chiseled_bookshelf[facing=<out>,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true]': 1}
# Each shop: its station, its colour, the wood of its counter, floor, three rows of wares from the top seven wide, what the letters stand for and what stands on the counter's ends.
SHOPS = {
    'shop_mining': ('orange', 'dark_oak', 'polished_deepslate', ('OOSOSOO', 'OSOOOSO', 'OOOSOOO'), {'O': ORE, 'S': 'barrel[facing=<out>]'}, ('lantern', 'cut_copper_slab'), ('coal_block', 'raw_iron_block', 'raw_gold_block')),
    'shop_tools': ('light_gray', 'spruce', 'stone_bricks', ('AbbGbbA', 'bGbbbGb', 'TbFbFbT'), {'A': 'anvil[facing=<left>]', 'b': 'barrel[facing=<out>]', 'G': 'grindstone[face=wall,facing=<out>]', 'T': 'smithing_table', 'F': 'blast_furnace[facing=<out>,lit=true]'},
                   ('lantern', 'stonecutter[facing=<out>]'), ('smithing_table', 'anvil[facing=<out>]', 'cauldron')),
    'shop_building': ('red', 'oak', 'smooth_stone', ('BSTQTSB', 'SBDTDBS', 'BTSPSTB'), {'B': 'bricks', 'S': 'stone_bricks', 'T': 'oak_planks', 'Q': 'quartz_bricks', 'D': 'mud_bricks', 'P': 'prismarine_bricks'}, ('lantern', 'scaffolding[bottom=false]'),
                      ('bricks', 'spruce_planks', 'white_concrete')),
    'shop_stations': ('cyan', 'warped', 'polished_andesite', ('LCLELCL', 'CKCFCKC', 'WCSTSCW'), {'L': 'lectern[facing=<out>]', 'C': 'cartography_table', 'E': 'chiseled_bookshelf[facing=<out>]', 'K': 'fletching_table', 'F': 'furnace[facing=<out>,lit=true]', 'W': 'loom[facing=<out>]',
                      'S': 'smoker[facing=<out>,lit=true]', 'T': 'crafting_table'}, ('lantern', 'brewing_stand'), ('crafting_table', 'loom[facing=<out>]', 'cartography_table')),
    'shop_food': ('yellow', 'birch', 'smooth_sandstone', ('HbMbPbH', 'bMHbHPb', 'MHbSbHM'), {'H': 'hay_block[axis=<b>]', 'b': 'barrel[facing=<out>]', 'M': 'melon', 'P': 'pumpkin', 'S': 'smoker[facing=<out>,lit=true]'}, ('lantern', 'cake'), ('melon', 'pumpkin', 'hay_block[axis=y]')),
    'shop_farming': ('lime', 'oak', 'packed_mud', ('fofofof', 'HbHCHbH', 'bHCbCHb'), {'f': 'flowering_azalea_leaves[persistent=true]', 'o': 'oak_leaves[persistent=true]', 'H': 'hay_block[axis=<b>]', 'b': 'barrel[facing=<out>]', 'C': 'composter[level=6]'},
                     ('lantern', 'potted_oxeye_daisy'), ('hay_block[axis=y]', 'composter[level=4]', 'dirt_path')),
    'shop_foraging': ('green', 'spruce', 'spruce_planks', ('oSbDbSo', 'ObSASbO', 'SOABAOS'), {'o': 'spruce_leaves[persistent=true]', 'O': 'oak_log[axis=<b>]', 'S': 'spruce_log[axis=<b>]', 'B': 'birch_log[axis=<b>]', 'A': 'acacia_log[axis=<b>]', 'D': 'dark_oak_log[axis=<b>]', 'b': 'cherry_log[axis=<b>]'},
                      ('lantern', 'potted_fern'), ('stripped_oak_log[axis=y]', 'stripped_cherry_log[axis=y]', 'moss_block')),
    'cafe': ('brown', 'dark_oak', 'checker', ('PbPbPbP', 'bSbKbSb', 'KbSbSbK'), {'P': 'decorated_pot[facing=<out>]', 'b': 'barrel[facing=<out>]', 'S': 'smoker[facing=<out>,lit=true]', 'K': 'dark_oak_planks'}, ('cake', 'potted_azalea_bush'), ('cauldron', 'barrel[facing=up]', 'smoker[facing=<out>]')),
    'shop_fishing': ('light_blue', 'mangrove', 'prismarine_bricks', ('GGGGGGG', 'GBGCGTG', 'bDbdbDb'), {'G': 'light_blue_stained_glass', 'B': 'brain_coral_block', 'C': 'fire_coral_block', 'T': 'tube_coral_block', 'b': 'barrel[facing=<out>]', 'D': 'dark_prismarine', 'd': 'dried_kelp_block'},
                     ('lantern', 'sea_pickle[pickles=3,waterlogged=false]'), ('dried_kelp_block', 'barrel[facing=up]', 'wet_sponge')),
    'shop_mob_drops': ('purple', 'crimson', 'polished_blackstone_bricks', ('NbBbSbN', 'BSbNbSB', 'bBHbHBb'), {'N': 'bone_block[axis=<b>]', 'b': 'barrel[facing=<out>]', 'B': 'black_wool', 'S': 'slime_block', 'H': 'honeycomb_block'}, ('soul_lantern', 'skeleton_skull[rotation=0]'),
                       ('bone_block[axis=y]', 'slime_block', 'purple_wool')),
    'shop_brewing': ('magenta', 'crimson', 'nether_bricks', ('GPGWGMG', 'bNbWbNb', 'NbWbWbN'), {'G': 'magenta_stained_glass', 'P': 'purple_stained_glass', 'M': 'pink_stained_glass', 'W': 'nether_wart_block', 'b': 'barrel[facing=<out>]', 'N': 'red_nether_bricks'}, ('brewing_stand', 'brewing_stand'),
                     ('water_cauldron[level=3]', 'nether_wart_block', 'soul_sand')),
    'bazaar_clerk': ('yellow', 'acacia', 'cut_sandstone', ('bcbGbcb', 'cbEbEbc', 'GcbcbcG'), {'b': 'barrel[facing=<out>]', 'c': 'chest[facing=<out>]', 'G': 'gold_block', 'E': 'emerald_block'}, ('lantern', 'gold_block'), ('barrel[facing=up]', 'chest[facing=<out>]', 'emerald_block')),
    'quest_master': ('blue', 'oak', 'oak_planks', ('BBBBBBB', 'BLBBBLB', 'BBCBCBB'), {'B': BOOKS, 'L': 'lantern', 'C': 'cartography_table'}, ('lantern', 'candle[candles=3,lit=true]'), ('lectern[facing=<out>]', 'bookshelf', 'cartography_table')),
    'mining_foreman': ('orange', 'spruce', 'polished_deepslate', ('DOBBBOD', 'OBBLBBO', 'DBOBOBD'), {'D': 'polished_deepslate', 'O': ORE, 'B': BOOKS, 'L': 'lantern'}, ('lantern', 'raw_iron_block'), ('tnt', 'raw_copper_block', 'barrel[facing=up]')),
    'combat_instructor': ('red', 'dark_oak', 'dark_oak_planks', ('TBRTRBT', 'BRTBTRB', 'TBTRTBT'), {'T': 'target', 'B': BOOKS, 'R': 'red_wool'}, ('lantern', 'skeleton_skull[rotation=0]'), ('target', 'hay_block[axis=y]', 'smithing_table')),
    'huntmaster': ('green', 'dark_oak', 'coarse_dirt', ('NBWSWBN', 'BWNBNWB', 'WBBNBBW'), {'N': 'bone_block[axis=<b>]', 'B': BOOKS, 'W': 'brown_wool', 'S': 'wither_skeleton_skull[rotation=0]'}, ('soul_lantern', 'candle[candles=2,lit=true]'), ('bone_block[axis=y]', 'brown_wool', 'campfire[lit=true]')),
}
# Which arcade each stands in: the givers on the way to the government, the trades towards the works, food towards the gate, the rest towards the exchange.
ARCADES = {'north': ('quest_master', 'mining_foreman', 'combat_instructor', 'huntmaster'), 'east': ('shop_mining', 'shop_tools', 'shop_building', 'shop_stations'),
           'south': ('shop_food', 'shop_farming', 'shop_foraging', 'cafe'), 'west': ('bazaar_clerk', 'shop_fishing', 'shop_mob_drops', 'shop_brewing')}


def shop(k, p, name):
    """A shop seven wide in a frame of its own: b 0 is its front, 1 the counter, 2 whoever serves there and 6 the wall with the wares."""
    colour, wood, floor, rows, key, ends, side = SHOPS[name]
    if floor == 'checker':
        for a in range(7):
            for b in range(1, 7):
                p.set(a, 0, b, 'polished_blackstone' if (a + b) % 2 else TRIM)
    else:
        p.fill(0, 0, 1, 6, 0, 6, floor)
    p.fill(0, 6, 1, 6, 6, 6, wood + '_planks')
    for a in (1, 5):
        p.fill(a, 6, 1, a, 6, 6, ('stripped_%s_%s[axis=<b>]' % (wood, 'stem' if wood in ('warped', 'crimson') else 'log')))
    p.set(3, 5, 3, 'lantern[hanging=true]').set(1, 5, 5, 'lantern[hanging=true]').set(5, 5, 5, 'lantern[hanging=true]')
    # The front: two piers with the shop's colour on them, a round headed opening and a board over it.
    for a in (0, 6):
        p.fill(a, 1, 0, a, 5, 0, TRIM).set(a, 1, 0, 'polished_tuff')
        p.set(a, 4, -1, '%s_wall_banner[facing=<out>]' % colour)
    p.set(1, 4, 0, 'quartz_stairs[facing=<left>,half=top]').set(5, 4, 0, 'quartz_stairs[facing=<right>,half=top]')
    p.fill(0, 5, 0, 6, 5, 0, colour + '_concrete').set(3, 5, 0, GOLD)
    p.fill(-1, 6, 0, 7, 6, 0, TRIM).fill(-1, 6, -1, 7, 6, -1, CU + '_slab[type=top]')
    for a in range(1, 6):
        p.set(a, 5, -1, '%s_stairs[facing=<in>,half=top]' % CU if a in (1, 5) else CU + '_slab[type=top]')
    # The counter.
    p.set(1, 1, 1, '%s_planks' % wood).set(5, 1, 1, '%s_planks' % wood).fill(2, 1, 1, 4, 1, 1, '%s_slab[type=top]' % wood)
    p.set(1, 2, 1, ends[0]).set(5, 2, 1, ends[1] + ('[type=bottom]' if ends[1].endswith('_slab') else ''))
    for r, row in enumerate(rows):
        for a, c in enumerate(row):
            p.set(a, 3 - r, 6, p.says(key[c]))
    p.fill(0, 4, 6, 6, 4, 6, '%s_slab[type=bottom]' % wood)
    for a, b, i, h in ((0, 5, 0, 1), (0, 4, 1, 1), (0, 3, 0, 1), (6, 5, 2, 1), (6, 4, 0, 1), (6, 3, 1, 1), (0, 5, 2, 2), (6, 5, 1, 2)):
        if h == 1 or whole_block(side[i]) and whole_block(side[0 if a == 0 else 2]):
            p.set(a, h, b, side[i])
    for a in range(2, 5):
        for b in (3, 4, 5):
            p.set(a, 1, b, '%s_carpet' % (colour if b != 4 or a != 3 else 'white'))
    # Rooms over the shop with a light on behind the blinds.
    p.fill(-1, 7, 0, 7, 12, 0, WALL).fill(0, 7, 2, 6, 12, 6, 'calcite').fill(0, 7, 1, 6, 12, 1, '%s_planks' % wood)
    for a in (1, 3, 5):
        p.fill(a, 8, 0, a, 10, 0, 'glass_pane').set(a, 11, 0, GOLD if a == 3 else TRIM).set(a, 9, 1, 'pearlescent_froglight[axis=y]').set(a, 10, 1, '%s_wool' % colour).set(a, 7, -1, 'moss_block' if a != 3 else 'flowering_azalea_leaves[persistent=true]')
        if a != 3:
            p.set(a, 8, -1, 'azalea' if a == 1 else 'flowering_azalea')
    if name != 'cafe':
        x, z = p.at(3, 2)
        k.station(name, x, 1, z, p.out)
    return p


def whole_block(block):
    return not any(w in block for w in ('lectern', 'anvil', 'cauldron', 'campfire', 'stonecutter', 'chest', 'brewing', 'composter', 'dirt_path'))


def arcade(k, out):
    """One of the four ways in. a runs across it with 0 in the middle, b goes in from its front."""
    p = Local(k, *{'south': (0, 48), 'north': (0, -48), 'east': (48, 0), 'west': (-48, 0)}[out], out)
    # Its floor and the paving in front of it.
    for a in range(-13, 14):
        for b in range(-3, 22):
            if abs(a) > 5 and b > 2:
                continue
            if b < 0 and abs(a) > 10:
                continue
            edge = abs(a) == 5 or b in (0, 2)
            p.set(a, 0, b, 'polished_tuff' if edge or b < 0 else 'polished_blackstone' if a == 0 and b % 8 == 6 else CU if (abs(a) + abs((b + 2) % 8 - 4)) == 4 else TRIM if (abs(a) + abs((b + 2) % 8 - 4)) < 4 else FLOOR)
    # The shops with walls between them and the wall behind them.
    for s in (-1, 1):
        for b in (2, 10, 18):
            p.fill(s * 6, 1, b, s * 13, 12, b, WALL).fill(s * 6, 1, b, s * 6, 12, b, TRIM).set(s * 6, 1, b, 'polished_tuff').set(s * 6, 12, b, 'chiseled_quartz_block')
            p.fill(s * 5, 2, b, s * 5, 11, b, 'quartz_pillar[axis=y]').set(s * 5, 1, b, 'chiseled_quartz_block').set(s * 5, 11, b, GOLD).set(s * 5, 12, b, 'chiseled_quartz_block')
        p.fill(s * 13, 0, 1, s * 13, 0, 20, BASE).fill(s * 13, 1, 1, s * 13, 2, 20, BASE).fill(s * 13, 3, 1, s * 13, 12, 20, WALL)
        for b in range(1, 21):
            p.set(s * 14, 0, b, BASE).set(s * 14, 1, b, 'polished_tuff_slab').set(s * 14, 6, b, 'smooth_quartz_slab[type=top]').set(s * 14, 13, b, TRIM).set(s * 14, 12, b, CU + '_slab[type=top]')
            if b in (2, 10, 18):
                p.fill(s * 14, 1, b, s * 14, 11, b, 'quartz_pillar[axis=y]').set(s * 14, 1, b, 'chiseled_quartz_block').set(s * 14, 12, b, 'chiseled_quartz_block')
        for bm in (6, 14):
            p.fill(s * 13, 4, bm - 1, s * 13, 5, bm + 1, GLASS)
            for b in (bm - 2, bm, bm + 2):
                p.fill(s * 13, 8, b, s * 13, 10, b, GLASS).set(s * 13, 11, b, TRIM).set(s * 14, 7, b, 'smooth_quartz_slab[type=bottom]')
    names = ARCADES[out]
    for n, (s, b0) in enumerate(((-1, 3), (1, 3), (-1, 11), (1, 11))):
        # The shop's own front looks at the walk: a runs to the right of whoever looks out of it.
        way = p.right if s < 0 else p.left
        a, b = s * 6, b0 + (6 if s > 0 else 0)
        q = Local(k, *p.at(a, b), way)
        if q.at(6, 0) != p.at(a, b0 if s > 0 else b0 + 6):
            q = Local(k, *p.at(a, b0 if s > 0 else b0 + 6), way)
        shop(k, q, names[n])
    # The glass roof on its ribs.
    for b in range(1, 21):
        for a in range(-6, 7):
            for j in range(8):
                r = math.hypot(a, j)
                if 5.3 < r <= 6.35:
                    p.set(a, 13 + j, b, 'waxed_oxidized_copper' if b % 4 == 2 or a == 0 else TRIM if j == 0 else GLASS)
        if b % 4 == 2 and b < 19:
            p.set(0, 18, b, CHAIN).set(0, 17, b, CHAIN).set(0, 16, b, CHAIN).set(0, 15, b, LAMP)
    # Gardens on the shops' roofs.
    for s in (-1, 1):
        for b in range(1, 21):
            for a in range(7, 14):
                p.set(s * a, 13, b, TRIM if a == 13 or b in (1, 20) else 'polished_tuff' if a in (9, 10) else 'grass_block')
            p.set(s * 13, 14, b, 'chiseled_quartz_block' if b in (2, 10, 18) else 'calcite_wall')
        for b in (4, 8, 12, 16):
            p.set(s * 7, 14, b, 'azalea' if b % 8 else 'flowering_azalea').set(s * 12, 14, b, 'flowering_azalea' if b % 8 else 'rose_bush[half=lower]')
            if b % 8 == 0:
                p.set(s * 12, 15, b, 'rose_bush[half=upper]')
        for b in (6, 14):
            p.set(s * 12, 14, b, 'quartz_stairs[facing=%s]' % ('<right>' if s > 0 else '<left>')).set(s * 12, 14, b + 1, 'quartz_stairs[facing=%s]' % ('<right>' if s > 0 else '<left>'))
            p.set(s * 11, 14, b - 2, 'short_grass').set(s * 8, 14, b, 'cornflower').set(s * 8, 14, b + 2, 'short_grass').set(s * 11, 14, b + 3, 'oxeye_daisy')
        for b in (3, 11, 17):
            p.set(s * 11, 14, b, 'waxed_oxidized_copper_bulb[lit=true]')
    # A planter with a small tree and two seats in the middle of the walk.
    p.fill(-1, 1, 9, 1, 1, 11, TRIM).set(0, 1, 10, 'rooted_dirt').fill(0, 2, 10, 0, 4, 10, 'cherry_log[axis=y]')
    for a, y, b in ((0, 5, 10), (1, 5, 10), (-1, 5, 10), (0, 5, 11), (0, 5, 9), (0, 6, 10), (1, 4, 10), (-1, 4, 10), (0, 4, 11), (0, 4, 9), (1, 5, 11), (-1, 5, 9)):
        p.set(a, y, b, 'cherry_leaves[persistent=true]')
    for a in (-1, 0, 1):
        p.set(a, 1, 8, 'quartz_stairs[facing=<in>]').set(a, 1, 12, 'quartz_stairs[facing=<out>]')
    front(k, p, out)


def front(k, p, out):
    """The gate at the end of an arcade: an arch between paired columns, a clock or a sign over it and a low gable."""
    for a in range(-13, 14):
        for b in range(0, 3):
            for y in range(1, 21):
                at = hole(a, y, 0, 5, 1, 7)
                if at == -1 or abs(a) > 9 and y > 14:
                    continue
                crown = abs(a) < 0.8 and y > 11
                wing = hole(a, y, 11 if a > 0 else -11, 1, 3, 7)
                if at == 0 and b != 1:
                    p.set(a, y, b, GOLD if crown and b == 0 else TRIM)
                elif y <= 2:
                    p.set(a, y, b, BASE)
                elif wing == -1 and b == 0:
                    p.set(a, y, 1, GLASS)
                elif wing == -1:
                    continue
                else:
                    p.set(a, y, b, TRIM if wing == 0 and b == 0 or y in (14, 20) or abs(a) in (9, 13) else WALL)
    for a in range(-10, 11):
        p.set(a, 13, -1, TRIM).set(a, 14, -1, CU + '_slab').set(a, 12, -1, 'quartz_stairs[facing=<in>,half=top]')
        if abs(a) in (7, 9):
            p.fill(a, 2, -1, a, 11, -1, 'quartz_pillar[axis=y]').set(a, 1, -1, 'chiseled_quartz_block').set(a, 11, -1, GOLD)
    for s in (-1, 1):
        p.set(s * 8, 5, -1, 'waxed_oxidized_copper_chain[axis=y]').set(s * 8, 6, -1, 'waxed_oxidized_copper_chain[axis=y]').set(s * 8, 4, -1, LAMP)
        for y in range(7, 12):
            p.soft(s * 8, y, -1, CHAIN)
        p.set(s * 13, 15, 0, 'chiseled_quartz_block').set(s * 13, 16, 0, 'waxed_oxidized_copper').set(s * 10, 15, 0, 'calcite_wall').fill(s * 11, 15, 0, s * 12, 15, 0, 'calcite_wall')
    # The gable, two across for each one up.
    for a in range(-10, 11):
        h = (10 - abs(a)) / 2
        for b in range(-1, 3):
            top = 21 + int(h)
            for y in range(21, top):
                p.set(a, y, b, TRIM if b in (0, 2) else WALL)
            p.set(a, top, b, CU + ('_slab' if h % 1 == 0 else ''))
        if h >= 1:
            p.set(a, 21, -1, CU + '_slab')
    p.set(0, 27, 0, GOLD).set(0, 28, 0, 'waxed_oxidized_lightning_rod[facing=up]').set(0, 26, 0, CU)
    # What hangs over the arch.
    if out in ('south', 'north'):
        for a in range(-3, 4):
            for y in range(-3, 4):
                r = math.hypot(a, y)
                if r <= 3.4:
                    p.set(a, 17 + y, -1, GOLD if r > 2.6 else 'white_concrete')
        for a, y in ((0, 0), (0, 1), (0, 2), (1, 0), (2, 0)):
            p.set(a, 17 + y, -1, 'polished_blackstone')
    else:
        for a in range(-4, 5):
            for y in range(-4, 5):
                r, t = math.hypot(a, y), math.degrees(math.atan2(y, a)) % 45
                if out == 'east' and (1.4 < r <= 3 or 3 < r <= 4.1 and (t < 14 or t > 31) and max(abs(a), abs(y)) <= 3 + (a == 0 or y == 0)):
                    p.set(a, 17 + y, -1, 'waxed_copper_block' if r > 1.9 else GOLD)
                elif out == 'west' and r <= 3.4:
                    p.set(a, 17 + y, -1, GOLD if r > 2.4 or a == 0 or abs(y) == 1 and abs(a) < 2 else 'raw_gold_block')
    x, z = p.at(0, -2)
    k.entrance(x, 1, z)


def main():
    k = Piece('capitol_concourse')
    low, high = (lambda x, z: x + z), (lambda x, z: x - z)
    ground(k)
    for out in ('south', 'north', 'east', 'west'):
        arcade(k, out)
    shell(k)
    gallery(k, LOWER, low)
    gallery(k, UPPER, high)
    platforms(k, LOWER, low, high, LOW)
    platforms(k, UPPER, high, low, HIGH)
    columns(k)
    stairs(k, 1)
    stairs(k, -1)
    for side in ('east', 'south', 'west', 'north'):
        climb(k, side)
    dome(k)
    map_table(k)
    tickets(k)
    lounge(k)
    season(k)
    # Between the two flights of a stair there was a hole somebody could fall into and never leave.
    for c in (6, -6):
        k.fill(c, 1, c, c, 2, c, 'smooth_quartz')
    k.site['spawn'] = [0, 1, 12]
    k.marker('concourse.trains', 3, 1, 8, 'west')       # the foot of the stairs to the platforms
    # The land that is made level, counted from the spawn: a circle just past the city's wall and a skirt that leads into the country.
    k.site.update(level=[-148, -148, 148, 148], round=146, skirt=10, streets=streets())
    lamps = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capitol_lamps.json')       # from capitol_light.py
    if os.path.exists(lamps):
        with open(lamps, encoding='utf-8') as f:
            k.site['lamps'] = json.load(f)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
