"""The monorail outside the Concourse: the beam on its pylons round both loops and the six stops along it, each a curved platform under a glass roof with a round stair
tower. The path itself is in capitol_plan, the trains are in the mod."""

import math
import sys

from capitol_plan import ARC, HALF, HUB, LENGTH, R, STRAIGHT, Piece, at
from craft import Craft
from places_local import helix

CU = 'waxed_oxidized_cut_copper'
TRIM = 'smooth_quartz'
WALL = {'polished_calcite_bricks': 6, 'polished_calcite': 2, 'calcite': 1}
BASE = {'polished_tuff': 4, 'tuff_bricks': 1}
GLASS = 'light_blue_stained_glass'
GOLD = 'gold_block'
BARS = 'waxed_oxidized_copper_bars'
LAMP = 'waxed_oxidized_copper_lantern[hanging=true]'
# The six stops outside the hall: which way they lie from the middle of their loop, in degrees from the east turning south, with the way the ground door of the tower looks.
STOPS = {'north': -90, 'far': 0, 'south': 90}


def beam(k: Craft, side):
    """Three blocks wide and two high. Between two whole heights it carries slabs, so a train climbs without a jolt."""
    best = {}
    n = int(LENGTH * 3)
    for i in range(n):
        s = i / 3
        x, y, z, h = at(s)
        if (x > 0) != (side > 0) or max(abs(x), abs(z), (abs(x) + abs(z)) / math.sqrt(2)) < 29.8:
            continue
        for cx in range(int(x) - 3, int(x) + 4):
            for cz in range(int(z) - 3, int(z) + 4):
                d = math.hypot(cx - x, cz - z)
                if d < best.get((cx, cz), (9,))[0]:
                    best[(cx, cz)] = (d, y, s)
    for (x, z), (d, y, s) in best.items():
        if d > 1.75:
            continue
        low = int(y + 0.25)
        k.set(x, low, z, 'waxed_oxidized_copper' if d < 0.72 else 'polished_tuff').set(x, low - 1, z, TRIM if int(s) % 9 else CU)
        if y - low >= 0.25:
            k.set(x, low + 1, z, 'waxed_oxidized_cut_copper_slab' if d < 0.72 else 'polished_tuff_slab')
        if d < 0.72 and int(s) % 9 == 4:
            k.set(x, low - 2, z, 'waxed_oxidized_copper_bulb[lit=true]')


def pylon(k, s):
    x, y, z, h = at(s)
    top = int(y + 0.25) - 2
    nx, nz = -math.sin(h), math.cos(h)
    px, pz = round(x), round(z)
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            across, along = abs(dx * nx + dz * nz), abs(dx * nz - dz * nx)
            if along < 0.8:
                for j, reach in enumerate((2.6, 2.0, 1.4)):
                    if across <= reach:
                        k.set(px + dx, top - j, pz + dz, TRIM if j < 2 else CU)
            if abs(dx) + abs(dz) <= 1:
                k.fill(px + dx, 1, pz + dz, px + dx, top - 2, pz + dz, WALL if dx or dz else TRIM)
                k.set(px + dx, top - 3, pz + dz, GOLD)
            if max(abs(dx), abs(dz)) <= 1:
                k.set(px + dx, 0, pz + dz, BASE).set(px + dx, 1, pz + dz, BASE)
            if abs(dx) + abs(dz) == 2 and max(abs(dx), abs(dz)) == 1:
                k.set(px + dx, 2, pz + dz, 'polished_tuff_slab')


def stop(k, side, way, y):
    """Platform, roof and tower of one stop. y is the height of the platform's block."""
    hub, mid = side * HUB, math.radians(STOPS[way])
    if side < 0 and way == 'far':
        mid = math.pi
    half = 15.5 / 45
    for x in range(int(hub) - 53, int(hub) + 54):
        for z in range(-53, 54):
            r, a = math.hypot(x - hub, z), math.atan2(z, x - hub)
            off = (a - mid + math.pi) % math.tau - math.pi
            if abs(off) > half + 0.06:
                continue
            arc = off * 45
            end = abs(off) > half - 0.02
            if 41.6 < r <= 47.3 and abs(off) <= half:
                edge = r > 46.3
                k.set(x, y, z, 'polished_blackstone' if edge else GOLD if r > 45.3 and round(arc) % 4 == 0 else 'polished_tuff' if r > 45.3 or r < 42.6 or end else 'polished_calcite')
                k.set(x, y - 1, z, CU if edge or r < 42.6 or end else 'smooth_quartz_slab[type=top]')
                gate = abs(arc) < 1.6 and r < 42.7
                if (r < 42.7 or end) and not edge and not gate:
                    k.set(x, y + 1, z, BARS)
            # The roof bends down towards the train.
            if 41 < r <= 48.6 and abs(off) <= half + 0.05:
                h = 6 if r < 44.5 else 5.5 if r < 47 else 5
                strip = 43.2 < r <= 46.6 and abs(arc) % 5 > 0.8
                k.set(x, y + int(h), z, GLASS if strip and h == 6 else (CU + '_slab[type=%s]' % ('top' if h == 5.5 else 'bottom')) if h != 6 else CU)
                if h == 5 and round(arc) % 4 == 2 and r < 47.8:
                    k.set(x, y + 4, z, LAMP)
                    k.set(x, y + 5, z, CU)
    for i in range(-3, 4):
        a = mid + i * 4.9 / 43.4
        if i == 0:
            continue
        x, z = round(hub + 43.4 * math.cos(a)), round(43.4 * math.sin(a))
        k.fill(x, y + 1, z, x, y + 5, z, 'waxed_oxidized_copper').set(x, y + 1, z, 'chiseled_quartz_block').set(x, y + 5, z, GOLD)
        k.fill(x, 1, z, x, y - 2, z, 'quartz_pillar[axis=y]').set(x, 0, z, BASE).set(x, 1, z, 'chiseled_quartz_block').set(x, y - 2, z, 'chiseled_quartz_block')
    for i in (-2, 2):
        # Two seats with their backs to the rail of the platform.
        a = mid + i * 5.6 / 43
        for j in (-0.5, 0.5):
            x, z = round(hub + 43 * math.cos(a + j / 43)), round(43 * math.sin(a + j / 43))
            back = {'north': 'south', 'south': 'north', 'far': 'west' if side > 0 else 'east'}[way]
            if k.empty(x, y + 1, z):
                k.set(x, y + 1, z, 'quartz_stairs[facing=%s]' % back)
    tower(k, hub + 36.6 * math.cos(mid), 36.6 * math.sin(mid), y, mid)


def tower(k, cx, cz, y, mid):
    """A round tower with a winding stair, two doors at its foot, towards the square and away from it, and one onto the platform."""
    cx, cz = round(cx), round(cz)
    top = y + 7
    out, back = (math.cos(mid), math.sin(mid)), (-math.cos(mid), -math.sin(mid))
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            dx, dz = x - cx, z - cz
            r, a = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 45
            to = dx * out[0] + dz * out[1]
            across = abs(dx * -out[1] + dz * out[0])
            if r <= 5.4:
                k.set(x, 0, z, BASE if r > 4.4 else CU if (dx + dz) % 2 else TRIM)
            if 3.7 < r <= 4.75:
                for yy in range(1, top + 1):
                    door = across < 1.5 and (yy <= 3 or to > 0 and y + 1 <= yy <= y + 3)
                    slit = (a < 7.5 or a > 37.5) and 5 <= yy < top - 2 and yy % 7 not in (0, 6) and abs(yy - y) > 1 and not (across < 2.5 and to > 0 and yy > y - 2)
                    if door:
                        k.set(x, yy, z, 'air')
                        continue
                    k.set(x, yy, z, BASE if yy <= 2 else TRIM if yy in (y, top, top - 1) or yy % 7 == 0 else GLASS if slit else WALL)
            elif 4.75 < r <= 5.6:
                if across >= 1.8:
                    k.set(x, 1, z, 'polished_tuff_slab')
                k.set(x, top, z, CU + '_slab[type=top]')
                if abs(a - 22.5) < 7 and not (across < 2.6 and abs(to) > 3):
                    k.fill(x, 1, z, x, top - 1, z, 'quartz_pillar[axis=y]').set(x, 1, z, 'chiseled_quartz_block').set(x, top - 1, z, GOLD)
                if across < 1.8:
                    k.set(x, 4, z, CU + '_slab[type=bottom]')
    # The floor at the platform's height, the way across to it, then the stair through both.
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            dx, dz = x - cx, z - cz
            to, across = dx * out[0] + dz * out[1], abs(dx * -out[1] + dz * out[0])
            if across < 1.5 and 3.4 < to <= 6.2:
                k.set(x, y, z, TRIM).set(x, y - 1, z, CU)
            elif across < 2.6 and 4.7 < to <= 5.7:
                k.set(x, y, z, TRIM).set(x, y - 1, z, CU).set(x, y + 1, z, BARS)
    per = 8
    end = (y / per) % 1
    helix(k, cx, cz, 1.2, 3.4, 1, y + 1, 'smooth_quartz_slab', turn=end - (mid / math.tau) % 1 + 0.02, per=per)
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            dx, dz = x - cx, z - cz
            r = math.hypot(dx, dz)
            to, across = dx * out[0] + dz * out[1], abs(dx * -out[1] + dz * out[0])
            if r <= 3.7 and to > 0.9 and across < 2.2:
                k.set(x, y, z, TRIM)
    k.fill(cx, 1, cz, cx, y + 4, cz, 'waxed_oxidized_copper').set(cx, y + 5, cz, 'pearlescent_froglight[axis=y]')
    for yy in range(4, y + 4, 5):
        k.set(cx, yy, cz, 'pearlescent_froglight[axis=y]')
    # The roof: a drum of glass with a light in it under a small bell of verdigris.
    k.disc(cx, top, cz, 3.7, TRIM)
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7):
            r = math.hypot(x - cx, z - cz)
            if 2.6 < r <= 3.5:
                k.fill(x, top + 1, z, x, top + 3, z, GLASS if (x - cx) and (z - cz) and abs(x - cx) != abs(z - cz) or r < 3 else TRIM)
            for j, reach in enumerate((5.1, 4.3, 3.2, 2.2, 1.3, 0.8, 0.5)):
                if r <= reach and (r > reach - 1.3 or j == 0 and r > 3):
                    k.set(x, top + 4 + j, z, CU if j else CU + '_slab[type=top]' if r > 4.2 else CU)
    k.set(cx, top + 1, cz, 'pearlescent_froglight[axis=y]').set(cx, top + 2, cz, 'pearlescent_froglight[axis=y]').set(cx, top + 11, cz, GOLD).set(cx, top + 12, cz, 'waxed_oxidized_lightning_rod[facing=up]')


def main(side):
    k = Piece('capitol_rail_east' if side > 0 else 'capitol_rail_west')
    beam(k, side)
    first = STRAIGHT if side > 0 else HALF + STRAIGHT
    # Pylons stand clear of the stops and of the streets the loop crosses.
    for i in range(18):
        pylon(k, first + ARC * (i + 0.5) / 18)
    pylon(k, first - 9)
    pylon(k, first + ARC + 9)
    heights = {'north': 13, 'far': 17, 'south': 22} if side > 0 else {'north': 22, 'far': 17, 'south': 13}
    for way, y in heights.items():
        stop(k, side, way, y)
    return k


if __name__ == '__main__':
    for side in (1, -1):
        main(side).save(sys.argv[1].replace('.png', '_%s.png' % ('e' if side > 0 else 'w')) if len(sys.argv) > 1 else None, 12)
