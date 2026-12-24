"""The Doorway Hall, where new people mend their first doorway. The building is itself one ring behind another: a great ring with an iris in it stands on South Street, a barrel
of light grey and teal glass runs back from it, a smaller barrel follows and a round window ends it, so that from the street the broken ring is seen in the middle of all of them.
The game builds the ring, its desk and its lines at the marks, so everything round those stays free."""

import math
import sys

from capitol_south import (BARS, BASE, COPPER, CU, FROG, GOLD, LAMP, ROD, STAND, TRIM, Quarter, around, lamp, off, plate, seat)
from places_local import helix

CX, CY = 62, 8                  # the axis every round thing here turns about
MX, MY, MZ = 62, 1, 89          # the foot of the broken ring
HULL, PANEL = 'light_gray_concrete', 'smooth_stone'
TEAL = 'cyan_stained_glass'
PLATE = 'waxed_weathered_cut_copper'
DARK = 'polished_deepslate'
SKIN, RIB, BACK_IN = 18.5, 19.5, 12.4
# What the game looks for, counted from the foot of the ring.
MARKS = {'ring_mount': (0, 0, 0), 'ring_slot_a': (3, 3, 0), 'ring_slot_b': (2, 5, 0), 'ring_slot_c': (0, 6, 0), 'ring_slot_d': (-2, 5, 0), 'ring_slot_e': (-3, 3, 0), 'ring_slot_f': (-2, 1, 0),
         'ring_slot_g': (0, 0, 0), 'ring_slot_h': (2, 1, 0), 'ring_segment_a': (-12, 0, -13), 'ring_segment_b': (-8, 0, -14), 'ring_segment_c': (9, 0, -14), 'ring_segment_d': (12, 0, -10),
         'ring_segment_e': (-11, 0, 7), 'ring_segment_f': (-6, 0, 9), 'ring_segment_g': (8, 0, 7), 'ring_segment_h': (11, 0, 5), 'aperture_leaf_1': (-14, 2, -7), 'aperture_leaf_2': (-12, 2, -7),
         'aperture_leaf_3': (-11, 2, -7), 'aperture_leaf_4': (-9, 2, -7), 'desk': (-12, 0, 4), 'coolant_tank': (12, 0, -8), 'coolant_line_start': (10, -1, -11), 'coolant_line_end': (5, -1, 0),
         'coolant_gap': (10, -1, -5), 'cable_run_start': (-10, -1, 4), 'cable_run_end': (-3, -1, 2), 'cable_gap': (-7, -1, 4)}


def polar(x, y):
    """How far a place is from the axis, its angle from the top on either side and its angle all the way round."""
    dx, dy = x - CX, y - CY
    return math.hypot(dx, dy), math.degrees(math.atan2(abs(dx), dy)), math.degrees(math.atan2(dy, dx)) % 360


def joint(r, a):
    """How far a place on a ring lies from the nearest of its eight joints."""
    return min(off(a, 22.5 + 45 * i) for i in range(8)) * r * math.pi / 180


def slices(reach, top):
    for x in range(CX - reach, CX + reach + 1):
        for y in range(top + 1):
            yield (x, y) + polar(x, y)


def barrel(k):
    """The long hall: ribs every seven blocks that rest in cradles, windows at half height and glass over them up to the ridge."""
    for x, y, r, a, _ in slices(21, 28):
        for z in range(70, 98):
            b = (z - 70) % 7
            if b > 4:
                if 16.6 < r <= RIB:
                    k.set(x, y, z, BASE if y <= 2 else CU if r > 18.5 else COPPER if r <= 17.4 and b == 5 else TRIM)
                elif r > RIB and y <= 5 and abs(x - CX) <= 20.4 - 0.35 * max(0, y - 1):
                    k.set(x, y, z, BASE)
            elif 17.3 < r <= SKIN:
                bar = b == 2 or a % 13 * r * math.pi / 180 < 1.0
                k.set(x, y, z, BASE if y <= 2 else CU if a < 8 else (COPPER if bar else TEAL) if a < 50 else TRIM if a < 57 else TEAL if 62 < a < 88 and 0 < b < 4 else HULL if 0 < b < 4 else PANEL)
            elif SKIN < r <= RIB:
                if y == 0 or y == 1 and abs(x - CX) < 18.7:
                    k.set(x, y, z, BASE if y == 0 else 'polished_tuff_slab')
                elif 50 <= a < 57:
                    k.set(x, y, z, CU)
                elif 88 <= a < 92 and 0 < b < 4 or 58.5 < a < 62 and b == 2:
                    k.set(x, y, z, TRIM)
                elif 0 < b < 4 and y in (3, 4):
                    k.set(x, y, z, 'waxed_oxidized_copper_grate' if b != 2 else CU)
    # Vents along the ridge.
    for z in (79, 86, 93):
        k.fill(CX - 1, 27, z - 1, CX + 1, 27, z + 1, COPPER).fill(CX - 1, 28, z - 1, CX + 1, 28, z + 1, 'waxed_oxidized_copper_grate')
        k.disc(CX, 29, z, 2, CU + '_slab').set(CX, 29, z, CU).set(CX, 30, z, GOLD)


def ring(k, zs, r0, r1, skip=None):
    """A ring of eight plates with a joint between each two, the way the small one is made. zs runs from its face inwards."""
    for x, y, r, _, a in slices(int(r1) + 1, CY + int(r1) + 1):
        if not r0 < r <= r1 or skip and skip(x, y):
            continue
        j, mid = joint(r, a), abs(r - (r0 + r1) / 2)
        for i, z in enumerate(zs):
            if y == 0:
                k.set(x, y, z, BASE)
            elif j < 1.7:
                k.set(x, y, z, (FROG if j < 0.6 and mid < 0.6 else GOLD if mid > (r1 - r0) / 2 - 1 and j < 0.6 else TRIM) if i == 0 else TRIM)
            elif r > r1 - 1.05 or r < r0 + 1.05:
                k.set(x, y, z, CU)
            elif i:
                k.set(x, y, z, PLATE if int(a / 5.625) % 2 else 'waxed_weathered_chiseled_copper' if abs(off(a, round(a / 45) * 45)) < 3 else PLATE)


def mouth(k):
    """The front: the great ring, eight blades of an iris set back in it and a round way in with its foot in the ground."""
    ring(k, (67, 68, 69), 17.6, 21.6)
    for x, y, r, _, a in slices(22, 30):
        if r > 21.6 and y <= 7 and abs(x - CX) <= 22 - 0.3 * max(0, y - 1):
            k.fill(x, y, 67, x, y, 69, BASE)
        if 8.6 < r <= 9.6:
            for z in range(67, 72):
                k.set(x, y, z, BASE if y == 0 else COPPER if z in (67, 71) else FROG if joint(r, a) < 0.7 and z == 69 else TRIM)
        elif 9.6 < r <= 17.6:
            if y == 0:
                k.fill(x, y, 68, x, y, 71, BASE)
                continue
            # Which blade and how far behind its edge, the edges being tangents to the opening.
            i = math.ceil((a - math.degrees(math.acos(min(1, 9.4 / r)))) / 45 - 0.5) + 0.5
            d = r * math.cos(math.radians(a - 45 * i)) - 9.4
            if d < 1.1:
                k.fill(x, y, 68, x, y, 71, TRIM)
            elif d < 2.3:
                k.set(x, y, 71, TEAL)
            else:
                k.fill(x, y, 69, x, y, 71, 'smooth_stone' if d < 4 else 'light_gray_concrete' if d < 6.4 else 'polished_andesite' if d < 8 else 'light_gray_concrete')
    # What stands on its crown.
    k.fill(CX - 1, 30, 67, CX + 1, 30, 69, CU).fill(CX, 30, 67, CX, 31, 69, TRIM).set(CX, 32, 68, GOLD).set(CX, 33, 68, COPPER).set(CX, 34, 68, ROD)
    for s in (-1, 1):
        k.fill(CX + s * 15, 23, 68, CX + s * 16, 24, 68, CU).set(CX + s * 16, 25, 68, GOLD).set(CX + s * 16, 26, 68, ROD)


def rear(k):
    """The step down to the second barrel, that barrel and the round window at its end."""
    for x, y, r, a, full in slices(20, 28):
        if BACK_IN < r <= SKIN:
            k.fill(x, y, 98, x, y, 99, BASE if y <= 2 else TRIM if r > 17.4 else PANEL if r > 15.8 or full % 45 < 6 else HULL)
            if r > 17.4 and y > 2 or r > 14.5 and y > 1 and off(full % 45, 22.5) * r * math.pi / 180 < 0.8:
                k.set(x, y, 100, CU)
        for z in range(100, 109):
            if 12.4 < r <= 13.5:
                bar = z % 4 == 0 or a % 15 * r * math.pi / 180 < 1.0
                k.set(x, y, z, BASE if y <= 2 else CU if a < 10 else (COPPER if bar else TEAL) if a < 62 else TRIM if a < 68 else HULL)
            elif 13.5 < r <= 14.5 and (z % 4 == 0 or y == 0):
                k.set(x, y, z, BASE if y <= 2 else CU)
        if r <= 13.5:
            k.set(x, y, 110, BASE if y <= 1 else (PANEL if full % 45 < 5 else HULL) if r > 7.8 else TRIM if r > 6.7 else TEAL if off(full % 45, 22.5) * r * math.pi / 180 > 0.55 or r < 1.8 else COPPER)
            if 6.7 < r <= 7.8 and y > 1:
                k.set(x, y, 111, CU).set(x, y, 109, TRIM)
    ring(k, (97,), BACK_IN, 15.4, skip=lambda x, y: y < 4)
    ring(k, (111, 110, 109), 12.4, 15.4)
    k.set(CX, 24, 110, GOLD).set(CX, 25, 110, ROD)


def floor(k):
    for x in range(CX - 16, CX + 17):
        for z in range(67, 110):
            if z >= 98 and abs(x - CX) > 10 or not k.empty(x, 0, z):
                continue
            r, a = math.hypot(x - MX, z - MZ - 0.5), math.degrees(math.atan2(z - MZ - 0.5, x - MX)) % 360
            lane = abs(x - CX)
            if r <= 8.4:
                spoke = min(off(a, 45 * i) for i in range(8)) * r * math.pi / 180 < 0.6
                block = 'waxed_oxidized_copper_grate' if r > 7.5 else FROG if 6.3 < r <= 7.3 and spoke else DARK if r > 5.6 else CU if spoke and r > 1.5 else 'polished_blackstone'
            elif lane <= 5:
                block = TRIM if lane == 5 else CU if lane <= 1 and (z // 2) % 2 else 'polished_diorite'
                if lane == 5 and z % 6 == 1:
                    block = FROG
            elif (z - 70) % 7 > 4:
                block = 'polished_andesite'
            else:
                block = 'smooth_stone' if (x + z) % 9 else 'polished_andesite'
            k.set(x, 0, z, block)


def lines(k):
    """The marks, the coolant line and the cable in the floor with their gaps, the bed of the generator, and what is left of the ring."""
    for name, (x, y, z) in MARKS.items():
        k.mark(name, MX + x, MY + y, MZ + z)
    at = lambda x, z: (MX + x, 0, MZ + z)  # noqa: E731
    for x, z in [(10, z) for z in range(-11, 1)] + [(x, 0) for x in range(9, 4, -1)]:
        k.set(*at(x, z), 'polished_blackstone' if (x, z) in ((10, -5), (10, -4)) else CU)
    for x, z in [(x, 4) for x in range(-10, -2)] + [(-3, 3), (-3, 2)]:
        k.set(*at(x, z), 'polished_blackstone_bricks' if (x, z) in ((-7, 4), (-6, 4)) else 'black_concrete')
    k.fill(*at(-8, 5), *at(-6, 7), CU)
    for x, z in ((13, -7), (13, -8), (13, -9), (13, -10), (13, -11), (12, -11), (11, -11)):
        k.set(*at(x, z), COPPER)
    # Eight broken pieces, none of them more than one step from its mark.
    bits = {'a': ((-1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 0)), 'b': ((-1, 0, 1), (0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 0, -1)), 'c': ((-1, 0, 0), (0, 0, 0), (1, 0, 0), (0, 0, 1), (1, 0, 1)),
            'd': ((0, 0, -1), (0, 0, 0), (0, 1, 0), (0, 0, 1)), 'e': ((-1, 0, -1), (-1, 0, 0), (0, 0, 0), (0, 0, 1)), 'f': ((0, 0, -1), (0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)),
            'g': ((-1, 0, 0), (0, 0, 0), (1, 0, 0), (-1, 1, 0)), 'h': ((1, 0, -1), (0, 0, 0), (1, 0, 0), (0, 0, 1))}
    for n, cells in bits.items():
        x, y, z = (MARKS['ring_segment_' + n][i] + (MX, MY, MZ)[i] for i in range(3))
        for i, (a, b, c) in enumerate(cells):
            k.set(x + a, y + b, z + c, PLATE if i % 2 else CU)
    # The leaves on their rack.
    k.fill(48, 2, 82, 53, 2, 82, 'polished_deepslate_slab[type=top]')
    for x in (48, 50, 51, 53):
        k.set(x, 1, 82, 'polished_deepslate_wall' if x in (50, 51) else DARK)
    for i, x in enumerate((48, 50, 51, 53)):
        k.set(x, 3, 82, 'waxed_exposed_cut_copper_stairs[facing=%s,half=%s]' % (('east', 'west')[i % 2], ('bottom', 'top')[i // 2]))


def catwalk(k):
    """Two stairs near the way in, a walk along both sides and across the back, and the room the ring is watched from."""
    for s in (-1, 1):
        x = 48 if s < 0 else 77
        k.flight(x, 1, 73, 'south', 9, 2, 'polished_andesite_stairs', head=4)
        for z in range(78, 82):
            k.set(x + (1 if s < 0 else -2), z - 73, z, TRIM).set(x + (1 if s < 0 else -2), z - 72, z, BARS)
        for z in range(82, 98):
            for d in range(14, 18):
                if k.empty(CX + s * d, 9, z):
                    k.set(CX + s * d, 9, z, 'smooth_stone' if d > 14 else CU)
            k.set(CX + s * 14, 8, z, CU + '_slab[type=top]')
            if z < 94:
                k.set(CX + s * 14, 10, z, BARS)
        for z in (83, 90, 97):
            k.set(CX + s * 15, 8, z, 'smooth_quartz_stairs[facing=%s,half=top]' % ('west' if s < 0 else 'east')).set(CX + s * 14, 8, z, TRIM)
            k.set(CX + s * 14, 7, z, LAMP)
    for x in range(CX - 13, CX + 14):
        for z in (94, 95, 96, 97):
            if k.empty(x, 9, z):
                k.set(x, 9, z, CU if z in (94, 97) else 'waxed_oxidized_copper_grate' if abs(x - CX) % 4 else TRIM)
        k.set(x, 8, 94, CU + '_slab[type=top]')
        k.set(x, 10, 94, BARS)
        if polar(x, 10)[0] < BACK_IN:
            k.set(x, 10, 97, BARS)
    # The watching room, hung over the hall on the east side.
    k.fill(72, 9, 85, 75, 9, 93, 'smooth_stone').fill(72, 14, 85, 77, 14, 93, CU).fill(73, 14, 86, 76, 14, 92, TRIM)
    for z in (85, 87, 91, 93):
        k.fill(72, 8, z, 75, 8, z, TRIM).set(71, 8, z, 'smooth_quartz_stairs[facing=east,half=top]')
    for z in range(85, 94):
        k.fill(72, 10, z, 72, 13, z, TRIM if z in (85, 93) else COPPER if z == 89 else 'glass_pane').set(71, 9, z, CU + '_slab[type=top]').set(71, 14, z, CU + '_slab[type=bottom]')
    for z in (85, 93):
        k.fill(73, 10, z, 78, 13, z, 'glass_pane').fill(75, 10, z, 75, 13, z, TRIM).fill(76, 10, z, 77, 12, z, 'air').fill(76, 13, z, 78, 13, z, TRIM).fill(78, 10, z, 78, 13, z, TRIM)
    screens = ('waxed_copper_bulb[lit=true]', 'black_stained_glass', 'sea_lantern', 'cyan_stained_glass', 'observer[facing=west]', 'sea_lantern', 'black_stained_glass')
    for i, z in enumerate(range(86, 93)):
        k.set(73, 10, z, 'polished_deepslate_stairs[facing=west]' if z != 89 else DARK)
        if z in (87, 91):
            k.set(74, 10, z, 'polished_andesite_stairs[facing=east]')
        if k.empty(78, 10, z):
            k.set(78, 10, z, DARK).set(78, 11, z, screens[i]).set(78, 12, z, 'polished_deepslate_stairs[facing=east,half=top]')
    k.set(73, 11, 89, 'waxed_oxidized_lightning_rod[facing=up]').set(74, 13, 87, LAMP).set(74, 13, 91, LAMP)


def crane(k):
    """The crane over the ring with one piece on its hook and four arms that point at the place where the way opens."""
    for s in (-1, 1):
        k.fill(CX + s * 12, 17, 72, CX + s * 12, 17, 97, DARK)
        for z in (75, 82, 89, 96):
            for d in (13, 14, 15):
                if polar(CX + d, 17)[0] < 17:
                    k.fill(CX + s * d, 17, z, CX + s * d, 17, z + 1, COPPER)
            k.set(CX + s * 13, 16, z, 'smooth_quartz_stairs[facing=%s,half=top]' % ('west' if s < 0 else 'east'))
        for z0, z1 in ((83, 86), (96, 93)):
            k.line((CX + s * 9, 21, z0), (CX + s * 5, 12, z1), 'waxed_copper_block', 0.6)
            k.ball(CX + s * 5, 11, z1, 1, 'waxed_cut_copper').set(CX + s * 5, 11, z1, FROG).set(CX + s * 4, 10, z1, 'end_rod[facing=down]')
    for z in (87, 90):
        k.fill(CX - 12, 18, z, CX + 12, 18, z, 'waxed_cut_copper')
        for x in range(CX - 11, CX + 12, 4):
            k.set(x, 19, z, 'waxed_oxidized_copper_bars')
    k.fill(CX - 1, 18, 88, CX + 1, 18, 89, DARK).fill(CX - 1, 19, 87, CX + 1, 19, 90, 'waxed_copper_block').set(CX, 20, 88, 'waxed_copper_bulb[lit=true]')
    k.fill(CX, 14, 89, CX, 17, 89, 'iron_chain[axis=y]').set(CX, 13, 89, 'waxed_copper_block')
    for x, y in ((-2, 11), (-2, 12), (-1, 12), (0, 12), (1, 12), (2, 12), (2, 11)):
        k.set(CX + x, y, 89, PLATE if x % 2 else CU).set(CX + x, y, 90, CU if x % 2 else PLATE)
    k.set(CX, 13, 90, CU)


def tanks(k):
    """The coolant: one tank inside by the line, two outside and a pipe along the roof to the great ring."""
    def tank(x, z, r, h, y=1):
        k.disc(x, 0, z, r + 0.5, BASE)
        for j in range(h):
            band = j % 5 == 0
            k.disc(x, y + j, z, r, CU if band else 'white_concrete', inner=0 if band else r)
            if not band and j < h - 1:
                for dx, dz in ((0, r), (0, -r), (-r, 0), (r, 0)):
                    k.set(x + round(dx), y + j, z + round(dz), TEAL)
                k.set(x, y + j, z, 'sea_lantern' if j % 5 == 2 else 'blue_ice')
        k.dome(x, y + h, z, r, CU, squash=0.6).set(x, y + h + int(r * 0.6) + 1, z, GOLD)
    tank(80, 103, 3, 21)
    tank(81, 109, 2, 13)
    for z in (82, 83, 84, 85):
        for x in (75, 76, 77, 78):
            for y in range(1, 8):
                if k.empty(x, y, z) and (x < 78 or y > 2):
                    edge = (x in (75, 78)) and (z in (82, 85))
                    k.set(x, y, z, 'air' if edge else CU if y in (1, 4, 7) else 'blue_ice' if x in (76, 77) and z in (83, 84) else 'white_concrete' if x == 78 or z == 85 else TEAL)
    k.pipe([(80, 24, 103), (80, 26, 103), (76, 26, 103), (76, 26, 70), (76, 24, 70)], COPPER)
    for z in (71, 75, 82, 89, 96, 101):
        k.fill(76, 26, z, 76, 26, z + 1, 'waxed_weathered_cut_copper').fill(76, 22, z, 76, 25, z + 1, TRIM)
    k.pipe([(81, 15, 109), (81, 16, 109), (81, 16, 104)], COPPER, joint='waxed_weathered_copper')


def tower(k):
    """A round tower at the back with a winding stair from the hall to the walk and on to a lookout over the south of the city."""
    x0, z0 = 45, 104
    for x, z, r, a in around(x0, z0, 6):
        if r <= 4.5:
            k.set(x, 0, z, BASE if r > 3.5 else CU if (x + z) % 2 else 'smooth_stone')
        if 3.5 < r <= 4.5:
            for y in range(1, 25):
                slit = min(off(a, d) for d in (90, 180, 45, 135)) * r * math.pi / 180 < 0.6 and y % 7 in (2, 3, 4) and y > 3
                k.set(x, y, z, BASE if y <= 2 else TRIM if y % 7 == 0 else TEAL if slit else PANEL if y % 7 in (1, 6) else HULL)
        elif 4.5 < r <= 5.4:
            if min(off(a, 22.5 + 45 * i) for i in range(8)) * r * math.pi / 180 < 0.7 and not 270 < a < 360:
                k.fill(x, 1, z, x, 23, z, TRIM).set(x, 1, z, BASE)
            elif 90 <= a <= 270:
                k.set(x, 1, z, 'polished_tuff_slab')
            k.set(x, 24, z, CU)
        if r <= 5.4:
            k.set(x, 25, z, TRIM if r > 4.4 else 'smooth_stone')
        if 4.4 < r <= 5.4:
            post = min(off(a, 22.5 + 45 * i) for i in range(8)) * r * math.pi / 180 < 0.8
            k.set(x, 26, z, HULL).fill(x, 27, z, x, 29, z, TRIM if post else 'air').set(x, 30, z, TRIM)
            if not post:
                k.set(x, 27, z, BARS)
        for j, reach in enumerate((5.9, 5.2, 4.2, 3.3, 2.5, 1.8, 1.2, 0.7)):
            if r <= reach and r > reach - 1.7:
                k.set(x, 31 + j, z, CU if j or r <= 5.2 else CU + '_slab[type=top]')
    k.fill(x0, 39, z0, x0, 40, z0, GOLD).set(x0, 41, z0, ROD)
    helix(k, x0, z0, 1.2, 3.4, 1, 26, 'smooth_stone_slab', turn=1 - 320 / 360, per=9.6)
    k.fill(x0, 1, z0, x0, 26, z0, COPPER)
    for y in (4, 9, 14, 19, 24):
        k.set(x0, y, z0, FROG)
    k.fill(x0, 30, z0, x0, 38, z0, COPPER).set(x0, 29, z0, LAMP)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for i in range(1, 6):
            k.soft(x0 + dx * i, 31, z0 + dz * i, 'stripped_dark_oak_log[axis=%s]' % ('x' if dx else 'z'))
    # Its door in the hall and the one from the walk.
    for y in (1, 10):
        k.fill(47, y, 98, 48, y + 2, 101, 'air')
        for z in range(98, 101):
            k.set(47, y - 1, z, 'smooth_stone').set(48, y - 1, z, 'smooth_stone')
        k.fill(47, y + 3, 100, 48, y + 3, 100, TRIM)


def porch(k):
    """The west door: a small ring on its own short barrel."""
    for z in range(80, 93):
        for y in range(10):
            r, a = math.hypot(z - 86, y - 4), math.degrees(math.atan2(y - 4, z - 86)) % 360
            if r <= 3.4 and y:
                k.fill(40, y, z, 46, y, z, 'air')
            elif 3.4 < r <= 5.2 and y:
                j = joint(r, a)
                k.fill(43, y, z, 45, y, z, BASE if y <= 1 else CU if r > 4.3 else TRIM)
                k.fill(41, y, z, 42, y, z, BASE if y == 0 else TRIM if j < 0.9 else CU if r > 4.3 else PLATE)
                if j < 0.5 and r < 4.3:
                    k.set(41, y, z, GOLD)
            if y == 0 and abs(z - 86) <= 5:
                k.fill(40, 0, z, 47, 0, z, BASE if abs(z - 86) > 2 else 'polished_diorite' if abs(z - 86) else CU)
    k.set(43, 7, 86, LAMP).set(41, 9, 86, TRIM).set(41, 10, 86, GOLD).set(41, 11, 86, ROD)


def doors_tried(k):
    """The passage at the back: four ordinary doors, each with a small piece of somewhere else behind it."""
    wood = {(-1, 102): ('oak', 'grass_block', 'moss_block'), (-1, 106): ('spruce', 'snow_block', 'packed_ice'), (1, 102): ('cherry', 'white_concrete', 'white_concrete'), (1, 106): ('warped', 'polished_blackstone', 'black_concrete')}
    for s in (-1, 1):
        for z in range(100, 109):
            for d in range(5, 13):
                if polar(CX + d, 6)[0] < BACK_IN:
                    k.set(CX + s * d, 6, z, TRIM if d == 5 else 'smooth_stone')
                for y in range(1, 6):
                    if polar(CX + d, y)[0] < BACK_IN and (z in (100, 104, 108) or d == 5):
                        k.set(CX + s * d, y, z, BASE if y == 1 and d == 5 else TRIM if z in (100, 104, 108) and d == 5 else HULL)
            k.set(CX + s * 5, 7, z, 'moss_block' if z % 4 else TRIM).set(CX + s * 5, 8, z, 'flowering_azalea' if z % 4 == 2 else 'azalea' if z % 4 else LAMP.replace('true', 'false'))
        k.set(CX + s * 4, 5, 104, CU + '_slab[type=top]').set(CX + s * 4, 4, 104, LAMP)
    for (s, z), (kind, ground, back) in wood.items():
        out = 'east' if s < 0 else 'west'
        for i, zz in enumerate((z, z + 1)):
            for half in ('lower', 'upper'):
                k.set(CX + s * 5, 1 + (half == 'upper'), zz, '%s_door[facing=%s,half=%s,hinge=%s,open=false]' % (kind, 'west' if s < 0 else 'east', half, ('right' if i == 0 else 'left') if s < 0 else ('left' if i == 0 else 'right')))
        k.fill(CX + s * 5, 3, z - 1, CX + s * 5, 3, z + 1, 'stripped_%s_%s[axis=z]' % (kind, 'stem' if kind == 'warped' else 'log'))
        for d in range(6, 10):
            for zz in range(z - 1, z + 2):
                k.set(CX + s * d, 0, zz, ground)
                if d == 9:
                    for y in range(1, 6):
                        k.soft(CX + s * d, y, zz, back)
        a, b = CX + s * 8, CX + s * 7
        if kind == 'oak':
            k.fill(a, 1, z, a, 3, z, 'oak_log[axis=y]').fill(a, 4, z - 1, b, 5, z + 1, 'oak_leaves[persistent=true]').set(b, 1, z - 1, 'poppy').set(b, 1, z + 1, 'short_grass').set(a, 1, z + 1, 'oxeye_daisy').set(a, 5, z, FROG)
        elif kind == 'spruce':
            k.set(a, 1, z, 'spruce_log[axis=y]').set(a, 2, z, 'spruce_leaves[persistent=true]').set(a, 3, z, 'spruce_leaves[persistent=true]').set(a, 4, z, 'snow[layers=2]').set(b, 1, z + 1, 'snow[layers=3]').set(a, 1, z - 1, 'snow_block').set(a, 2, z - 1, 'lantern').set(b, 1, z - 1, 'snow[layers=1]').set(a, 1, z + 1, 'packed_ice')
        elif kind == 'cherry':
            # A page: lines of print on white, and a letter that has fallen off it.
            for y in (2, 4):
                k.fill(CX + 9, y, z - 1, CX + 9, y, z + 1, 'black_concrete')
            k.set(a, 1, z, 'black_concrete').set(a, 1, z - 1, 'black_concrete').set(b, 1, z + 1, 'white_candle[candles=4,lit=true]').set(a, 1, z + 1, 'white_concrete').set(a, 5, z, 'sea_lantern').set(a, 2, z, 'white_concrete')
        else:
            k.fill(a, 1, z, a, 3, z, 'polished_blackstone_wall').set(a, 4, z, 'lantern').set(b, 1, z + 1, 'potted_warped_fungus').set(a, 1, z + 1, 'warped_planks').set(a, 2, z + 1, 'soul_lantern')
            for y, zz in ((5, z - 1), (3, z + 1), (4, z), (2, z - 1)):
                k.set(CX + 9, y, zz, 'sea_lantern' if y == 5 else 'white_stained_glass')
    seat(k, CX + 1, 1, 108, 'north', 3, 'smooth_quartz_stairs')


def furnish(k):
    # Behind the desk: parts on shelves and a bench to work at.
    for z, stack in ((91, ('barrel[facing=east]', 'barrel[facing=east]', 'lantern')), (92, (DARK, 'waxed_copper_block', 'waxed_lightning_rod[facing=up]')), (94, (DARK, 'redstone_block', 'waxed_copper_bulb[lit=true]')),
                     (95, ('barrel[facing=east]', 'barrel[facing=up]', 'waxed_copper_bulb[lit=true]')), (93, ('smithing_table', 'lantern'))):
        for y, block in enumerate(stack):
            k.set(47, 1 + y, z, block)
    # On the back wall a drawing of the ring to work from, and across from it a dial as wide as a man is tall.
    for x in range(67, 76):
        for y in range(2, 9):
            r = math.hypot(x - 71, y - 5)
            k.set(x, y, 98, TRIM if x in (67, 75) or y in (2, 8) else 'white_concrete' if 1.6 < r <= 2.5 and (x - 71, y - 5) not in ((-2, 1), (1, -2)) else 'light_blue_concrete' if r <= 0.5 else 'blue_concrete')
    for x in range(49, 56):
        for y in range(2, 9):
            r = math.hypot(x - 52, y - 5)
            if r <= 3.3:
                k.set(x, y, 98, CU if r > 2.4 else TEAL).set(x, y, 99, FROG if r <= 2.4 else HULL)
    k.set(52, 5, 98, GOLD).set(53, 6, 98, 'waxed_copper_block')
    # Places to sit and look on.
    seat(k, 76, 1, 87, 'west', 1, 'smooth_quartz_stairs')
    for z in (88, 91):
        seat(k, 76, 1, z, 'west', 2, 'smooth_quartz_stairs')
    k.set(76, 1, 90, 'moss_block').set(76, 2, 90, 'flowering_azalea')
    for z in (77, 80):
        k.set(45, 10, z + 8, 'barrel[facing=east]').set(45, 11, z + 8, 'lantern')
    k.set(45, 10, 91, 'smithing_table').set(45, 10, 92, 'stonecutter[facing=east]').set(45, 10, 94, 'barrel[facing=east]').set(45, 10, 95, 'barrel[facing=up]').set(45, 11, 95, 'barrel[facing=east]').set(45, 11, 91, 'lantern')
    for s in (-1, 1):
        k.set(CX + s * 7, 1, 71, 'moss_block').set(CX + s * 7, 2, 71, 'azalea').set(CX + s * 8, 1, 71, 'moss_block').set(CX + s * 8, 2, 71, 'flowering_azalea')
        for z in (76, 83, 97):
            top = next(y for y in range(14, 30) if not k.empty(CX + s * 7, y, z))
            lamp(k, CX + s * 7, top - 1, z, drop=top - 18)
        # Lamps on the ribs along both aisles.
        for z in (75, 82, 89, 96):
            for y in (6, 13):
                reach = next((d for d in range(18, 10, -1) if k.empty(CX + s * d, y, z)), None)
                if reach and k.empty(CX + s * reach, y - 1, z):
                    k.set(CX + s * reach, y, z, CU + '_slab[type=top]').set(CX + s * reach, y - 1, z, LAMP)


def signs(k):
    for x, words in ((72, ('DOORWAY HALL', 'Mend a ring and', 'walk into', 'another world')), (52, ('DOORWAY HALL', 'Your first', 'doorway starts', 'in here'))):
        k.fill(x - 1, 1, 68, x + 1, 4, 68, TRIM)
        plate(k, x, 3, 67, 'north', *words)
    for z, words in ((82, ('DOORWAY HALL', 'Side door', 'Mind the crane')), (90, ('DOORWAY HALL', 'Bring a pickaxe', 'and patience'))):
        plate(k, 40, 3, z, 'west', *words)
    # Short words where a hand is needed.
    k.fill(47, 3, 93, 47, 4, 93, DARK)
    plate(k, 48, 3, 93, 'east', 'CONTROL DESK', 'Start here')
    plate(k, 76, 3, 81, 'north', 'COOLANT', 'Keep it blue')
    plate(k, 74, 2, 97, 'north', 'THE RING', 'Eight pieces,', 'one way round')
    plate(k, 58, 2, 104, 'east', 'TRY A DOOR', 'Four of them', 'go somewhere')
    plate(k, 49, 3, 97, 'north', 'TOWER', 'Walk, controls', 'and lookout')
    k.marker('doorway_hall.door', CX, 1, 66, 'north')


def main():
    k = Quarter('capitol_doorway_hall')
    barrel(k)
    mouth(k)
    rear(k)
    floor(k)
    tower(k)
    porch(k)
    catwalk(k)
    crane(k)
    tanks(k)
    doors_tried(k)
    furnish(k)
    lines(k)
    for s in (-1, 1):
        k.set(CX + s * 4, 0, 69, FROG).set(CX + s * 12, 1, 67, STAND)
    signs(k)
    k.entrance(CX, 1, 67).entrance(41, 1, 86)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
