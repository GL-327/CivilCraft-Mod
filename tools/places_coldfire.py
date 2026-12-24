"""The places of Cold Fire (C9), where fire is blue and gives off cold and ice is what you warm your hands at. The hut is one coat sewn from forty with its lamp held out on a
sleeve, the gallery an organ of stoves, the shed a pair of scales, the works a ring of eight stoves round the mould of the ninth. Two are new: a matchbook with one match left and a
bath for the whole camp. copy_052.py calls draw(c).

Black iron, white snow and slate cloth do the work. Blue is always cold and amber is always hot, so a lamp that warms a room is a lump of ice."""

import math

from craft import BACK, DIRS
from joinery import cart, letters, picture
from places_forms import pixels
from places_local import Local
from places_sculpt import (LEFT, RIGHT, TAU, Potter, carve, cells, drift, finish, hung, ice_lamp, layers, lerp, melt, oval, pipe, ribbon, smooth, spill, under_spiral, big_chain, dish, tallies, snowed)

SNOW = {'snow_block': 6, 'cc:cinder_snow': 3}
ASH = {'cc:cinder_snow': 5, 'snow_block': 3, 'blackstone': 1, 'smooth_basalt': 1}
TREAD = {'smooth_basalt': 3, 'blackstone': 3, 'gravel': 2}
FIRE, ICE, GLASS = 'cc:blue_cinder', 'cc:scald_ice', 'cc:flame_glass'
IRON = {'polished_deepslate': 5, 'deepslate_tiles': 2, 'polished_blackstone': 2}
SOOT = {'polished_blackstone': 4, 'blackstone': 2, 'polished_blackstone_bricks': 2}
CHAR = 'stripped_dark_oak_log'
OAK = {'dark_oak_planks': 6, 'stripped_dark_oak_wood[axis=y]': 2}
DEAL = {'spruce_planks': 7, 'stripped_spruce_wood[axis=y]': 2}
TONGUE = 'light_blue_stained_glass'


def flame(k, x, y, z, r, h, lean=(0, 0), core=FIRE, skin=TONGUE):
    """A tongue of the blue kind, as it stands still: glass round a heart of cinder."""
    for j in range(h):
        t = j / h
        rr = r * (1 - t) ** 0.8 * (1 + 0.25 * math.sin(t * 5))
        cx, cz = x + lean[0] * t * t, z + lean[1] * t * t
        k.disc(cx, y + j, cz, max(0, rr), skin)
        if rr > 1:
            k.disc(cx, y + j, cz, rr - 1.1, core)
    return k


# 1. The Warming Hut

COAT = [(0, 16.0, 12.0), (5, 14.8, 10.9), (10, 13.2, 9.6), (14, 12.0, 8.7), (18, 12.3, 8.8), (23, 13.2, 9.1), (26, 12.8, 8.6), (28, 11.4, 7.6), (30, 8.6, 6.4), (31, 7.4, 5.7)]
CLOTH = {'gray_wool': 12, 'gray_concrete_powder': 2, 'cyan_terracotta': 1}
LINING = {'orange_terracotta': 6, 'terracotta': 2, 'brown_terracotta': 1}


def warming_hut(c):
    """Somebody very tall with nobody in him. He holds a lamp out."""
    k = Potter(c.build('coldfire_warming_hut', (66, 58, 42), 'the hut blew away in the second week and the coats did not. The crew unpicked all forty, sewed one and moved in. The stairs are in the left sleeve. The right one '
                       'holds out a lamp for whoever is still on the glacier'), grain=(2.6, 2.0))
    CX, CZ = 36, 17

    def coat(x, y, z, grow=0.0):
        if not 0 <= y <= 31:
            return False
        a, b = lerp(COAT, y)
        t = math.atan2(z - CZ, x - CX)
        fold = 1 + 0.07 * max(0.0, (13 - y) / 13) * math.cos(t * 11 + 0.5 * math.sin(y * 0.4))
        return ((abs(x - CX) / (a + grow)) ** 2.3 + (abs(z - CZ) / (b + grow)) ** 2.3) ** (1 / 2.3) <= fold

    # The two sleeves: how far along the arm a place is and how far off its middle.
    down, up = ((CX - 9.5, 24.6, CZ), (CX - 30.6, 4.7, CZ + 1)), ((CX + 9, 24.4, CZ), (CX + 25.4, 26.4, CZ))

    def arm(ends, p):
        a, b = ends
        d = [b[i] - a[i] for i in range(3)]
        n = math.sqrt(sum(v * v for v in d))
        v = [p[i] - a[i] for i in range(3)]
        t = sum(d[i] * v[i] for i in range(3)) / n
        off = [v[i] - d[i] / n * t for i in range(3)]
        return t / n, math.sqrt(off[0] ** 2 + (off[1] * (0.86 if off[1] < 0 and ends is up else 1)) ** 2 + off[2] ** 2)

    def left(x, y, z, grow=0.0):
        t, off = arm(down, (x, y, z))
        return -0.12 <= t <= 1.0 and off <= 5.5 - 0.8 * t + grow + (max(0, 0.5 * math.sin(t * 30)) if 0.1 < t < 0.9 else 0)

    def right(x, y, z, grow=0.0):
        t, off = arm(up, (x, y, z))
        return -0.1 <= t <= 1.0 and off <= 5.0 - 0.6 * t + grow + (max(0, 0.6 * math.sin(t * 20)) if 0.15 < t < 0.8 else 0)
    box = (CX - 34, 0, CZ - 14, CX + 27, 32, CZ + 14)
    whole_coat = cells(box, lambda x, y, z: coat(x, y, z) or left(x, y, z) or right(x, y, z))

    def slit(x, y, z):
        """Where the front hangs open at the foot."""
        return z > CZ and 1 <= y <= 11 and abs(x - CX) < 3.2 * (1 - (y - 1) / 11) + 0.4

    def vee(x, y, z):
        """What shows between the lapels: a blue jumper, which is the window."""
        return z > CZ + 3 and 20 <= y <= 30 and abs(x - CX) <= (y - 19) * 0.42

    def cloth(x, y, z):
        if vee(x, y, z):
            return 'light_blue_stained_glass' if (y % 3 or abs(x - CX) < 1) else 'light_blue_wool'
        t = arm(down, (x, y, z))[0]
        if y <= 1 and coat(x, y, z) or left(x, y, z) and not coat(x, y, z) and t > 0.96:
            return 'light_gray_wool' if (x + z) % 2 else 'gray_wool'
        # Forty coats: a patch here and there of whoever was a different colour.
        a = math.atan2(z - CZ, x - CX) / TAU * 9
        u, v = (math.floor(a + 0.35 * (y // 6)), y // 6) if coat(x, y, z) else (100 + math.floor(x / 5), 0)
        n = (u * 7919 + v * 104729 + 13) * 2654435761 % 4294967296 / 4294967296
        seam = coat(x, y, z) and (y % 6 == 0 and (x + z) % 3 == 0)
        other = 'brown_wool' if n < 0.09 else 'blue_wool' if n < 0.15 else 'black_wool' if n < 0.24 else 'light_gray_wool' if n < 0.29 else None
        return 'light_gray_wool' if seam and other else other or CLOTH

    def inner(x, y, z):
        if vee(x, y, z):
            return 'light_blue_stained_glass_pane'
        return 'yellow_terracotta' if (x + y) % 5 == 0 and (z + y) % 5 == 0 else LINING
    carve(k, whole_coat, (cloth, inner), 'air', keep=lambda x, y, z: not slit(x, y, z) and not (left(x, y, z) and arm(down, (x, y, z))[0] > 0.965 and arm(down, (x, y, z))[1] < 4.0)
          and not (x > CX + 23 and right(x, y, z) and arm(up, (x, y, z))[1] < 3.6))
    for x, y, z in whole_coat:                              # what the two ends of the arms and the slit leave open
        if slit(x, y, z) or left(x, y, z) and arm(down, (x, y, z))[0] > 0.9 and arm(down, (x, y, z))[1] < 3.6 or x > CX + 22 and right(x, y, z) and arm(up, (x, y, z))[1] < 3.6:
            if y:
                k.set(x, y, z, 'air')
    face = {}
    for x, y, z in whole_coat:
        if coat(x, y, z):
            face[x, y] = max(z, face.get((x, y), 0))

    # the ground floor, laid on the snow
    for x in range(CX - 16, CX + 17):
        for z in range(CZ - 12, CZ + 13):
            if coat(x, 0, z, -0.8):
                k.set(x, 0, z, 'polished_blackstone' if math.hypot(x - CX, z - CZ) < 4.6 else OAK if (x - CX) % 4 else CHAR + '[axis=z]')

    # turned back cloth: the two front flaps, both cuffs, belt, lapels, collar
    for y in range(1, 12):
        w = 3.2 * (1 - (y - 1) / 11) + 0.4
        for s in (-1, 1):
            x = CX + s * round(w + 0.6)
            z = face.get((x, y))
            if z:
                k.set(x, y, z + 1, LINING)
                if y < 9:
                    k.set(x + s, y, z + 1, LINING).set(x, y, z + 2, LINING) if y < 5 else k.set(x + s, y, z + 1, LINING)
    for x, y, z in cells((CX - 36, 0, CZ - 8, CX - 22, 14, CZ + 9), lambda x, y, z: left(x, y, z, 1.0) and not left(x, y, z)):
        if 0.78 < arm(down, (x, y, z))[0] <= 1.0:
            k.set(x, y, z, LINING if 0.81 < arm(down, (x, y, z))[0] < 0.97 else 'light_gray_wool')
    for x, y, z in cells((CX + 18, 17, CZ - 8, CX + 27, 34, CZ + 8), lambda x, y, z: right(x, y, z, 1.0) and not right(x, y, z)):
        if 0.74 < arm(up, (x, y, z))[0] <= 1.0:
            k.set(x, y, z, LINING if 0.78 < arm(up, (x, y, z))[0] < 0.97 else 'light_gray_wool')
    for x, y, z in cells((CX - 14, 13, CZ - 11, CX + 14, 15, CZ + 11), lambda x, y, z: coat(x, y, z, 1.0) and not coat(x, y, z)):
        k.set(x, y, z, 'dark_oak_planks' if y != 14 else 'stripped_dark_oak_wood[axis=x]' if abs(z - CZ) > abs(x - CX) else 'stripped_dark_oak_wood[axis=z]')
    for dx in range(-3, 4):
        for dy in range(-2, 3):
            z = face[CX + dx, 14] + 1
            if max(abs(dx) - 1, abs(dy)) == 2:
                k.set(CX + dx, 14 + dy, z + 1, 'waxed_exposed_copper')
    k.fill(CX, 14, face[CX, 14] + 2, CX + 1, 14, face[CX, 14] + 2, 'waxed_exposed_copper')
    for y in range(17, 31):
        for s in (-1, 1):
            lo, wide = max(0.0, (y - 19) * 0.42), 1.4 + max(0, y - 17) * 0.24
            for i in range(20):
                dx = lo + 0.5 + i * 0.5
                if dx > lo + wide + 0.5 or y < 19 and i > 1:
                    break
                x = CX + s * round(dx)
                z = face.get((x, y))
                if z:
                    k.set(x, y, z + 1, 'black_wool')
    # Four pot lids for buttons.
    for s in (-1, 1):
        for by in (8, 19):
            bx = CX + s * (4 if by == 8 else 8)
            for u in range(-2, 3):
                for v in range(-2, 3):
                    if math.hypot(u, v) < 2.4 and (bx + u, by + v) in face:
                        z = face[bx + u, by + v] + 1
                        k.set(bx + u, by + v, z, 'waxed_exposed_copper' if math.hypot(u, v) > 1.5 else 'waxed_exposed_cut_copper')
                        if u == v == 0:
                            k.set(bx, by, z + 1, 'polished_blackstone_wall')
    for x, y, z in cells((CX - 12, 30, CZ - 10, CX + 12, 38, CZ + 10), lambda x, y, z: True):
        a, b = 7.4 + 0.36 * (y - 30), 5.8 + 0.34 * (y - 30)
        d = math.hypot((x - CX) / a, (z - CZ) / b)
        t = abs(math.atan2(x - CX, z - CZ))                 # 0 at the front
        top = 34 + 3.4 * min(1.0, t / 1.6)
        if d <= 1 and y <= top and t > 0.5 + 0.04 * (y - 30) and d > 1 - 2.0 / min(a, b):
            k.set(x, y, z, 'black_wool' if d > 1 - 1.0 / min(a, b) and y < top - 1 else LINING if d < 1 - 1.0 / min(a, b) else 'gray_wool')

    # the ice in the middle of the ground floor, and the pipe that takes the warm up through the house
    k.fill(CX - 2, 1, CZ - 2, CX + 2, 3, CZ + 2, ICE).fill(CX - 1, 4, CZ - 1, CX + 1, 4, CZ + 1, ICE)
    for dx in (-3, 3):
        for dz in (-3, 3):
            k.fill(CX + dx, 1, CZ + dz, CX + dx, 6, CZ + dz, 'iron_bars').set(CX + dx, 0, CZ + dz, 'polished_blackstone')
    for y in (1, 3):
        for i in range(-2, 3):
            for dx, dz in ((i, -3), (i, 3), (-3, i), (3, i)):
                k.set(CX + dx, y, CZ + dz, 'iron_bars') if y == 1 and abs(i) == 2 else None
    for y, r in ((7, 4.3), (8, 3.2), (9, 2.2)):
        k.disc(CX, y, CZ, r, IRON if y > 7 else 'waxed_exposed_copper', inner=r - 1.2)

    # three floors over it
    def deck(y, wood, beam):
        for x in range(CX - 14, CX + 15):
            for z in range(CZ - 11, CZ + 12):
                if coat(x, y, z, -1.7) and k.empty(x, y, z):
                    k.set(x, y, z, wood if (z - CZ) % 4 else CHAR + '[axis=x]')
                    if (z - CZ) % 4 == 0 and beam and k.empty(x, y - 1, z):
                        k.set(x, y - 1, z, CHAR + '[axis=x]')
    deck(10, DEAL, True)
    deck(19, DEAL, True)
    deck(29, OAK, False)
    for y in range(9, 51):
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            k.set(CX + dx, y, CZ + dz, 'waxed_exposed_copper' if y in (12, 21, 31, 37) else IRON)
    k.flight(CX + 7, 1, CZ - 5, 'south', 10, 2, 'dark_oak_stairs').flight(CX - 7, 11, CZ + 5, 'north', 9, 2, 'dark_oak_stairs')
    for i in range(10):
        k.set(CX + 6, 2 + i, CZ - 5 + i, 'dark_oak_fence') if i < 9 else None
        if i < 8:
            k.set(CX - 6, 12 + i, CZ + 5 - i, 'dark_oak_fence')
    for z in range(CZ + 1, CZ + 5):
        k.set(CX + 6, 11, z, 'dark_oak_fence')
    for z in range(CZ - 3, CZ + 1):
        k.set(CX - 6, 20, z, 'dark_oak_fence').set(CX - 9, 20, z, 'dark_oak_fence')
    k.set(CX - 6, 20, CZ + 1, 'dark_oak_fence').set(CX - 7, 20, CZ + 1, 'dark_oak_fence').set(CX - 8, 20, CZ + 1, 'dark_oak_fence').set(CX - 9, 20, CZ + 1, 'dark_oak_fence')
    # The left sleeve, with the stairs in it.
    for i in range(19):
        x, y = CX - 31 + i, 1 + i
        for z in range(CZ - 3, CZ + 6):
            inside = left(x, y + 1, z, -1.6) or left(x, y, z, -1.6)
            if inside:
                for j in range(y - 1, max(0, y - 7), -1):
                    if left(x, j, z, -0.4) or j < 3:
                        k.set(x, j, z, OAK)
                k.set(x, y, z, 'dark_oak_stairs[facing=east]' if abs(z - CZ - 1) < 2 else 'spruce_stairs[facing=east]')
    for i, x in enumerate(range(CX - 27, CX - 11, 5)):
        y = 1 + x - (CX - 31)
        k.set(x, y + 6, CZ + 1, 'iron_chain[axis=y]') if k.empty(x, y + 6, CZ + 1) else None
        hung(k, x, y + 5, CZ + 1)
    for z in range(CZ - 3, CZ + 4):                         # where the sleeve comes in under the shoulder
        k.air(CX - 12, 20, z, CX - 10, 23, z) if abs(z - CZ) < 3 else None
        k.set(CX - 12, 19, z, OAK).set(CX - 11, 19, z, OAK).set(CX - 10, 19, z, OAK) if abs(z - CZ) < 4 else None
    # The right one, with the pole that holds it out.
    for x in range(CX + 9, CX + 26):
        for z in range(CZ - 4, CZ + 5):
            if right(x, 21, z, -1.5):
                k.set(x, 21, z, DEAL)
            for y in range(18, 21):
                if right(x, y, z, -1.0) and not coat(x, y, z, -1.0):
                    k.set(x, y, z, DEAL)
    for z in range(CZ - 2, CZ + 3):
        k.air(CX + 9, 22, z, CX + 12, 25, z).fill(CX + 13, 21, z, CX + 25, 21, z, DEAL).air(CX + 13, 22, z, CX + 26, 25, z)
    k.air(CX + 9, 21, CZ - 1, CX + 9, 23, CZ + 1).fill(CX + 9, 20, CZ - 1, CX + 9, 20, CZ + 1, 'dark_oak_stairs[facing=east]').fill(CX + 10, 20, CZ - 1, CX + 10, 21, CZ + 1, DEAL).fill(CX + 10, 21, CZ - 1, CX + 10, 21, CZ + 1, 'dark_oak_stairs[facing=east]')
    k.fill(CX + 2, 27, CZ, CX + 29, 27, CZ, CHAR + '[axis=x]')
    LX = CX + 28
    k.fill(LX, 22, CZ, LX, 26, CZ, 'iron_chain[axis=y]').fill(LX - 1, 21, CZ - 1, LX + 1, 21, CZ + 1, 'polished_blackstone').set(LX, 21, CZ, 'chiseled_polished_blackstone')
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            k.fill(LX + dx, 17, CZ + dz, LX + dx, 20, CZ + dz, FIRE if dx == dz == 0 else 'iron_bars' if dx and dz else 'light_blue_stained_glass')
    k.set(LX, 20, CZ, 'sea_lantern').set(LX, 18, CZ, 'sea_lantern').fill(LX - 1, 16, CZ - 1, LX + 1, 16, CZ + 1, 'polished_blackstone_slab[type=top]').set(LX, 16, CZ, 'polished_blackstone')

    # the hat, on the pipe where a head would be
    for x in range(CX - 9, CX + 10):
        for z in range(CZ - 9, CZ + 10):
            d = math.hypot((x - CX) / 8.0, (z - CZ) / 7.3)
            if d <= 1:
                k.set(x, 39, z, {'black_wool': 3, 'black_concrete': 2})
            if 0.86 < d <= 1.0 and abs(x - CX) > 5:
                k.set(x, 40, z, 'black_wool')
    for y in range(40, 50):
        r = 4.7 + 0.05 * (y - 40)
        for x in range(CX - 6, CX + 7):
            for z in range(CZ - 6, CZ + 7):
                d = math.hypot(x - CX, z - CZ)
                if d <= r + 0.3:
                    band = y in (41, 42)
                    a = int((math.atan2(z - CZ, x - CX) / TAU * 16) + 16.5) % 2
                    k.set(x, y, z, 'black_wool' if y == 49 else 'air' if d <= r - 0.7 else 'orange_stained_glass' if band and a else 'waxed_exposed_copper' if band else {'black_wool': 3, 'black_concrete': 2})
    for y in range(39, 52):
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            k.set(CX + dx, y, CZ + dz, 'waxed_exposed_copper' if y in (43, 51) else IRON)
    k.disc(CX, 52, CZ, 2.4, 'polished_blackstone_slab[type=bottom]', inner=2)
    flame(k, CX, 52, CZ, 1.9, 6, (1.4, -0.8))
    k.ladder(CX, CZ - 2, 20, 39, 'north')
    k.set(CX - 3, 38, CZ + 4, 'soul_lantern[hanging=true]').set(CX + 3, 38, CZ + 4, 'soul_lantern[hanging=true]')

    # the scarf
    def stripe(t, v):
        return 'orange_wool' if int(t) % 5 < 3 else 'white_wool'
    for x, y, z in cells((CX - 11, 30, CZ - 9, CX + 11, 33, CZ + 9), lambda x, y, z: True):
        a, b = 8.9 + 0.35 * (y == 31), 7.3 + 0.35 * (y == 31)
        d = math.hypot((x - CX) / a, (z - CZ) / b)
        if d <= 1 and d > 1 - 2.2 / b and y < 33:
            k.set(x, y, z, stripe((math.atan2(z - CZ, x - CX) + math.pi) * 7.4 + y * 0.8, 0))
    for y in range(17, 32):                                 # one end hangs down the front, in the way of a lapel
        for dx in range(3):
            x = CX - 8 + dx + round(0.6 * math.sin(y * 0.5))
            z = face.get((x, min(y, 29)))
            if z:
                k.set(x, y, z + (2 if y < 29 else 1), 'white_wool' if y == 17 and dx % 2 else stripe(31 - y, 0) if y > 17 else 'air')
    ribbon(k, smooth([(CX + 6, 32, CZ - 6), (CX + 12, 34.5, CZ - 10), (CX + 18, 33, CZ - 12), (CX + 24, 36, CZ - 12.5), (CX + 28, 35.5, CZ - 14)], 6), 3.2, stripe, turn=(0, 0.5, 0.86))

    # the ground floor: ice to sit round, coats on the fire
    for i in (-1, 0, 1):
        k.chair(CX + i, 1, CZ - 5, 'south', 'spruce_stairs').chair(CX + i, 1, CZ + 5, 'north', 'spruce_stairs').chair(CX - 5, 1, CZ + i, 'east', 'spruce_stairs')
    k.set(CX - 1, 5, CZ, 'cauldron').set(CX + 1, 4, CZ - 1, ICE)
    k.fill(CX - 7, 1, CZ - 8, CX + 5, 6, CZ - 8, OAK).fill(CX - 7, 0, CZ - 7, CX + 5, 0, CZ - 7, 'polished_blackstone')
    for x in range(CX - 7, CX + 6):
        post = (x - CX) % 4 == 1
        k.set(x, 7, CZ - 8, CHAR + '[axis=x]').set(x, 1, CZ - 7, 'polished_blackstone_wall' if post else FIRE)
        if post:
            k.fill(x, 1, CZ - 8, x, 6, CZ - 8, CHAR + '[axis=y]')
        else:
            k.set(x, 4, CZ - 7, '%s_wall_banner[facing=south]' % ('gray', 'brown', 'black', 'blue', 'gray', 'light_gray')[(x - CX) % 6])
    k.fill(CX - 7, 6, CZ - 7, CX + 5, 6, CZ - 7, 'iron_chain[axis=x]')
    k.table(CX - 10, 1, CZ - 1, 2, 3, 'spruce').set(CX - 10, 2, CZ - 1, 'candle[candles=1,lit=false]').set(CX - 9, 2, CZ, 'candle[candles=1,lit=false]').set(CX - 10, 2, CZ + 1, 'candle[candles=1,lit=false]').set(CX - 9, 2, CZ + 1, 'flower_pot')
    k.chair(CX - 11, 1, CZ, 'east', 'spruce_stairs').chair(CX - 8, 1, CZ - 1, 'west', 'spruce_stairs').chair(CX - 8, 1, CZ + 1, 'west', 'spruce_stairs')
    k.set(CX - 8, 1, CZ + 6, 'barrel[facing=up]').set(CX - 9, 1, CZ + 5, 'barrel[facing=up]').set(CX - 9, 2, CZ + 5, 'barrel[facing=south]').set(CX - 7, 1, CZ + 7, 'composter[level=6]').set(CX - 10, 1, CZ + 4, 'decorated_pot')
    k.set(CX + 5, 1, CZ + 7, 'barrel[facing=up]').set(CX + 6, 1, CZ + 7, 'decorated_pot').set(CX + 9, 1, CZ + 3, ICE).set(CX + 10, 1, CZ + 2, ICE).set(CX + 9, 2, CZ + 3, ICE).set(CX + 10, 1, CZ + 1, 'packed_ice')
    k.stand(CX + 10, 1, CZ - 2, 90, 'stoveplate')
    k.note(CX - 4, 1, CZ + 7, 'Hut Rules', 'Coats go on the fire. Hands go on the ice. Nobody can say who wrote that down first and the handwriting is everybody\'s.',
           'The first night the fire went blue we cheered. The second night Brannock put his coat over it to dry. It came back stiff and he wore it anyway. He said it was the most honest coat he owned.',
           'Boots by the door. Hats on the pipe. If your tea has set you left it too near the stove.', facing='north')
    k.loot(CX - 9, 1, CZ - 5, 'east')
    for x, z in ((CX - 6, CZ + 3), (CX + 4, CZ + 5), (CX - 6, CZ - 5), (CX + 5, CZ - 5)):
        ice_lamp(k, x, 6, z)

    # the first floor: where the one coat was cut out
    k.table(CX - 3, 11, CZ + 3, 6, 2, 'spruce')
    for i, colour in enumerate(('gray', 'gray', 'brown', 'gray', 'blue', 'gray')):
        k.set(CX - 3 + i, 12, CZ + 3, colour + '_carpet').set(CX - 3 + i, 12, CZ + 4, 'gray_carpet' if i != 4 else 'candle[candles=2,lit=true]')
    k.set(CX - 2, 11, CZ + 5, 'spruce_stairs[facing=south]').set(CX + 1, 11, CZ + 5, 'spruce_stairs[facing=south]')
    for i, colour in enumerate(('black', 'gray', 'orange', 'white', 'brown', 'gray')):       # reels of thread as tall as a child
        x, z = CX - 5 + i * 2, CZ - 6
        k.set(x, 11, z, 'spruce_slab[type=bottom]').set(x, 12, z, colour + '_wool').set(x, 13, z, colour + '_wool').set(x, 14, z, 'spruce_slab[type=bottom]') if i not in (2, 5) else k.set(x, 11, z, colour + '_wool').set(x, 12, z, 'spruce_slab[type=bottom]')
    k.set(CX + 9, 11, CZ - 3, 'loom[facing=west]').set(CX + 9, 11, CZ - 2, 'loom[facing=west]').set(CX + 8, 11, CZ - 5, 'barrel[facing=up]').set(CX + 8, 12, CZ - 5, 'light_gray_wool')
    k.fill(CX - 10, 11, CZ - 2, CX - 10, 12, CZ + 1, {'bookshelf': 1, 'gray_wool': 2, 'brown_wool': 1, 'barrel[facing=east]': 2}).fill(CX - 10, 13, CZ - 2, CX - 10, 13, CZ + 1, 'spruce_slab[type=bottom]')
    k.line((CX + 3, 11, CZ - 6), (CX + 6, 17, CZ - 6), 'iron_block').set(CX + 6, 17, CZ - 6, 'iron_bars')     # the needle, left standing in the cloth
    k.line((CX + 6, 17, CZ - 6), (CX - 2, 16, CZ - 7), 'white_wool')
    k.stand(CX + 4, 11, CZ - 4, 20, 'plate')
    k.note(CX + 2, 11, CZ - 5, 'One Coat', 'Forty coats, unpicked. The good tent for a lining. Four pot lids for buttons. Thread: all of it.', 'Cut it to fit the hut, since the hut blew away and the coats did not.',
           'The stairs go in the left sleeve. The right sleeve holds the lamp out, so whoever is on the ice can see that somebody is expecting them.', facing='south')
    for x, z in ((CX - 4, CZ + 1), (CX + 4, CZ + 1), (CX, CZ - 4), (CX - 9, CZ + 3), (CX + 9, CZ), (CX, CZ + 6)):
        ice_lamp(k, x, 15, z)

    # the pocket: out through the cloth and down. It is a big one and something heavy has been in it
    PX0, PX1 = CX + 3, CX + 13
    mid = (PX0 + PX1) / 2
    base = max(face.get((q, w), 0) for q in range(PX0 + 1, PX1) for w in range(3, 11))
    for x in range(PX0, PX1 + 1):
        for y in range(2, 11):
            u, v = abs(x - mid) / 5.6, max(0.0, (6.5 - y) / 5.0)
            if u ** 3 + v ** 3 > 1:
                continue
            z0 = face.get((x, y), base)
            out = base + round(3.7 * math.sqrt(max(0.0, 1 - u ** 4 - v ** 4 * 0.8)))
            for z in range(z0 + 1, max(out, z0 + 1) + 1):
                rim = u ** 3 + v ** 3 > 0.62
                k.set(x, y, z, 'light_gray_wool' if z == out and rim and (x + y) % 2 else CLOTH if z >= out or rim or y <= 3 else 'air')
    out = base + 3
    for x in range(PX0 + 2, PX1 - 1):
        for z in range(face.get((x, 4), out) + 1, out):
            k.set(x, 4, z, LINING)
            k.air(x, 5, z, x, 10, z)
    k.air(CX + 6, 11, CZ + 5, CX + 7, 13, out - 1)
    for x in (CX + 6, CX + 7):
        for z in range(CZ + 5, out):
            if not k.get(x, 10, z) and z <= face[x, 10] + 1:
                k.set(x, 10, z, OAK)
    k.ladder(CX + 7, face[CX + 7, 10] + 2, 5, 10, 'south')
    for x in range(PX0 - 1, PX1 + 2):                       # the flap over it, with its own button
        for z in range(face.get((x, 14), CZ + 8), out + 3):
            y = 15 - round(max(0, z - base + 1) ** 1.5 * 0.42 + abs(x - mid) * 0.16)
            k.soft(x, y, z, 'light_gray_wool' if z == out + 2 and x % 2 else 'black_wool' if x in (PX0 - 1, PX1 + 1) or z == out + 2 else CLOTH)
    for x in range(CX - 13, CX - 4):                        # the other pocket was never used. There is a handkerchief in it
        for y in range(3, 11):
            if (x, y) in face and abs(x - CX + 9) / 4.9 < 1.1 and not (y == 3 and x in (CX - 13, CX - 5)):
                edge = x in (CX - 13, CX - 5) or y in (3, 9)
                k.set(x, y, face[x, y] + 1, 'black_wool' if y >= 9 else 'light_gray_wool' if edge and (x + y) % 2 else CLOTH)
    for x, y, block in ((CX - 9, 10, 'white_wool'), (CX - 10, 11, 'white_wool'), (CX - 8, 11, 'white_wool'), (CX - 7, 10, 'white_wool'), (CX - 9, 11, 'light_blue_wool'), (CX - 9, 12, 'white_wool')):
        k.set(x, y, face[x, y] + 1, block)
    k.set(CX + 10, 5, out - 1, 'white_wool').set(CX + 9, 5, out - 1, 'white_wool_slab[type=bottom]').set(CX + 10, 6, out - 1, 'light_blue_wool_slab[type=bottom]').set(CX + 11, 5, out - 1, 'white_carpet')
    k.loot(CX + 5, 5, out - 1, 'east', kind='barrel').note(CX + 9, 5, out - 2, 'In the Pocket', 'One glove. One train ticket, both halves. A list that says bread, matches, come home.\n\nNobody has claimed it. Everybody has read it.', facing='west')
    k.set(CX + 10, 5, out - 2, 'ochre_froglight[axis=y]').set(CX + 6, 5, out - 1, 'candle[candles=2,lit=true]')

    # under the shoulders: bunks, the hut book, the way out along the arm
    for i, (x, z, way, colour) in enumerate(((CX - 5, CZ - 6, 'east', 'gray'), (CX + 2, CZ - 6, 'east', 'brown'), (CX + 6, CZ - 6, 'east', 'gray'))):
        k.bed(x, 20, z, way, colour).set(x, 21, z, 'air').set(x, 22, z, 'spruce_slab[type=top]').set(x + 1, 22, z, 'spruce_slab[type=top]')
        k.bed(x, 23, z, way, ('blue', 'gray', 'black')[i]).fill(x - 1, 20, z, x - 1, 24, z, 'dark_oak_fence')
    k.set(CX - 2, 20, CZ - 6, 'barrel[facing=up]').set(CX - 2, 21, CZ - 6, 'candle[candles=2,lit=true]')
    k.fill(CX - 1, 20, CZ + 6, CX + 3, 20, CZ + 6, 'spruce_slab[type=top]').set(CX - 1, 21, CZ + 6, 'candle[candles=3,lit=true]').set(CX + 1, 21, CZ + 6, 'white_carpet').set(CX + 3, 21, CZ + 6, 'flower_pot').chair(CX + 1, 20, CZ + 5, 'south', 'spruce_stairs')
    k.set(CX + 5, 20, CZ + 6, 'bookshelf').set(CX + 5, 21, CZ + 6, 'bookshelf').set(CX - 3, 20, CZ + 6, 'barrel[facing=up]').set(CX - 4, 20, CZ + 5, 'decorated_pot')
    for x, z in ((CX - 3, CZ + 3), (CX + 5, CZ + 2), (CX - 3, CZ - 3), (CX + 5, CZ - 3), (CX - 9, CZ)):
        ice_lamp(k, x, 25, z)
    for x in range(CX + 13, CX + 22, 4):
        k.set(x, 26, CZ, 'soul_lantern[hanging=true]')
    for x, z, block in ((CX + 13, CZ - 2, 'barrel[facing=up]'), (CX + 14, CZ - 2, 'barrel[facing=south]'), (CX + 15, CZ + 2, 'hay_block[axis=x]'), (CX + 18, CZ - 2, 'composter[level=5]'), (CX + 18, CZ + 2, 'barrel[facing=up]')):
        k.set(x, 22, z, block)
    k.fill(CX + 24, 22, CZ - 2, CX + 24, 22, CZ + 2, 'dark_oak_fence').loot(CX + 22, 22, CZ - 2, 'south').chair(CX + 22, 22, CZ, 'east', 'spruce_stairs')
    k.note(CX + 21, 22, CZ + 2, 'Lamp Watch', 'Whoever has the lamp sits in the cuff and keeps it out. An arm gets tired. This one has not said so.',
           'There is a lamp on the glacier, the third night running. It is ours, off the ice. We have agreed to keep waving.', facing='north')

    # up the neck and into the hat
    for x, z in ((CX - 4, CZ + 2), (CX + 4, CZ + 2)):
        k.chair(x, 30, z, 'south', 'dark_oak_stairs')
    k.set(CX + 3, 30, CZ - 3, 'barrel[facing=up]').set(CX - 3, 30, CZ - 3, 'soul_lantern')
    k.loot(CX, 40, CZ + 3, 'south').set(CX + 2, 40, CZ + 2, 'gray_wool').set(CX - 2, 40, CZ + 2, 'gray_wool').set(CX + 3, 40, CZ, 'ochre_froglight[axis=y]')
    k.note(CX - 3, 40, CZ, 'Inside the Hat', 'It is the warmest room in the house and there is only room in it for one, so we go up in order of who is sorry about something.', facing='east')

    # the yard: a line of coats that are still their own, over the fire
    coat_rows = ['.aa.aa.', 'aaaaaaa', 'a.aba.a', 'a.aba.a', '..aba..', '..a.a..']
    for i, (cloth_, button) in enumerate((('brown_wool', 'black_wool'), ('gray_wool', 'light_gray_wool'))):
        picture(k, CX - 22 + i * 9, 5, CZ + 17, coat_rows, {'a': cloth_, 'b': button})
    k.fill(CX - 23, 11, CZ + 17, CX - 5, 11, CZ + 17, 'iron_chain[axis=x]')
    for x in (CX - 24, CX - 4):
        k.fill(x, 1, CZ + 17, x, 11, CZ + 17, CHAR + '[axis=y]').set(x, 12, CZ + 17, 'dark_oak_slab[type=bottom]').line((x, 6, CZ + 17), (x, 1, CZ + 20), CHAR + '[axis=z]')
    for x in range(CX - 21, CX - 6):
        r = 1.2 + 0.4 * math.sin(x * 1.1)
        for z in range(round(CZ + 17 - r), round(CZ + 17 + r) + 1):
            k.set(x, 0, z, FIRE)
        if x % 4 == 1:
            flame(k, x, 1, CZ + 17, 0.9, 3)
    cart(k, CX + 18, 1, CZ + 14, 'west', 'spruce', (ICE, 'packed_ice'), 'spruce_trapdoor')
    for x, z, n in ((CX + 21, CZ + 10, 3), (CX + 24, CZ + 10, 2), (CX + 22, CZ + 8, 1)):
        k.fill(x, 1, z, x + 1, n, z + 1, ICE)
    k.fill(CX + 18, 1, CZ + 5, CX + 18, 1, CZ + 7, CHAR + '[axis=z]').set(CX + 18, 2, CZ + 6, 'dark_oak_fence')
    drift(k, CX - 6, CZ - 11, 9, 4, SNOW, 1, 0.5)
    drift(k, CX + 9, CZ - 10, 7, 3, SNOW, 2, 0.6)
    drift(k, CX - 25, CZ - 5, 6, 3, SNOW, 3, 0.7)
    drift(k, CX + 16, CZ + 1, 5, 2, SNOW, 4)
    k.path([(CX, CZ + 24), (CX, CZ + 16), (CX, CZ + 11)], 4, TREAD, 0).path([(CX - 34, CZ + 2), (CX - 27, CZ + 9), (CX - 12, CZ + 13), (CX, CZ + 16)], 3, TREAD, 0).path([(CX + 1, CZ + 15), (CX + 14, CZ + 13), (CX + 20, CZ + 12)], 2, TREAD, 0)
    k.ground(ASH, oval(CX - 3, CZ + 3, 34, 22, 2.6), 5)
    finish(k)


# 2. The Flue Gallery

CASE = {'dark_oak_planks': 7, 'stripped_dark_oak_wood[axis=y]': 2}
TILE = {'deepslate_tiles': 5, 'cracked_deepslate_tiles': 1, 'polished_deepslate': 1}


def tin(dx, dz, r):
    """Which way a bit of a round pipe looks, as a shade: bright in front, dull at the sides, dark behind."""
    a = abs(math.atan2(dx, dz))
    return 'white_concrete' if a < 0.75 else 'light_gray_concrete' if a < 1.75 else 'gray_concrete'


def organ_pipe(k, x, z, foot, lip, top, r, band='waxed_exposed_copper', metal=tin, open_top=True, cone=True):
    """A flue that is an organ pipe: a foot that widens, a mouth in front and a long body with hoops on it."""
    for y in range(foot, top + 1):
        rr = r if y >= lip or not cone else max(0.6, r * (0.35 + 0.65 * (y - foot) / max(1, lip - foot)))
        hoop = y in (lip - 1, lip + 3, top - 1) or y > lip + 6 and (y - lip) % 9 == 0
        for i in range(int(x - rr) - 1, int(x + rr) + 2):
            for j in range(int(z - rr) - 1, int(z + rr) + 2):
                d = math.hypot(i - x, j - z)
                if d > rr:
                    continue
                skin = d > rr - 1.05
                if y == top and not skin and open_top:
                    k.set(i, y, j, 'air')
                elif lip <= y <= lip + 1 and j - z > rr - 1.35 and abs(i - x) <= max(0.6, rr - 1.2):
                    k.set(i, y, j, 'black_concrete')
                elif lip + 2 == y and j - z > rr - 1.2:
                    k.set(i, y, j, band)
                else:
                    k.set(i, y, j, band if hoop and skin else metal(i - x, j - z, rr))
    return k


def fallen_pipe(k, a, b, r, hollow=True, band='waxed_exposed_copper'):
    """An organ pipe on its side: bright on top, dark under, with hoops and both ends open."""
    n = math.dist(a, b)
    d = [(b[i] - a[i]) / n for i in range(3)]
    for x in range(math.floor(min(a[0], b[0]) - r), math.ceil(max(a[0], b[0]) + r) + 1):
        for y in range(0, math.ceil(max(a[1], b[1]) + r) + 1):
            for z in range(math.floor(min(a[2], b[2]) - r), math.ceil(max(a[2], b[2]) + r) + 1):
                v = x - a[0], y - a[1], z - a[2]
                t = sum(d[i] * v[i] for i in range(3))
                if not 0 <= t <= n:
                    continue
                off = [v[i] - d[i] * t for i in range(3)]
                m = math.sqrt(sum(q * q for q in off))
                if m > r:
                    continue
                if hollow and m <= r - 1.05:
                    k.set(x, y, z, 'air') if y else None
                else:
                    k.set(x, y, z, band if t < 1 or t > n - 1 or t % 7 < 1 else 'white_concrete' if off[1] > 0.62 * m else 'light_gray_concrete' if off[1] > -0.35 * m else 'gray_concrete')
    return k


def cast_stove(k, x, z, i):
    """One of the row: five wide, on claws, with its door open. i counts from 0."""
    k.fill(x - 2, 1, z, x + 2, 1, z + 3, 'air')
    for dx in (-2, 2):
        for dz in (0, 3):
            k.set(x + dx, 1, z + dz, 'polished_blackstone_brick_wall')
    k.fill(x - 2, 2, z, x + 2, 6, z + 3, IRON).fill(x - 2, 7, z, x + 2, 7, z + 3, 'polished_blackstone_slab[type=bottom]').fill(x - 1, 7, z, x + 1, 7, z + 2, IRON)
    k.fill(x - 1, 3, z + 1, x + 1, 5, z + 3, 'air')
    for dx in (-2, 2):
        k.set(x + dx, 4, z + 3, 'waxed_exposed_copper').set(x + dx, 6, z + 3, 'chiseled_polished_blackstone')
    if i in (3, 7):                                         # ice. It is what heats the hall
        k.fill(x - 1, 3, z + 1, x + 1, 4, z + 2, ICE).set(x, 5, z + 1, ICE).set(x, 3, z + 3, 'packed_ice')
    elif i == 6:                                            # the pilot
        k.set(x, 3, z + 1, FIRE).set(x, 4, z + 1, TONGUE)
    elif i == 4:                                            # out
        k.set(x, 3, z + 2, 'cc:cinder_snow').set(x + 1, 3, z + 1, 'coal_block')
    else:
        k.fill(x - 1, 3, z + 1, x + 1, 3, z + 2, FIRE).set(x, 4, z + 1, FIRE).set(x - 1, 4, z + 1, TONGUE).set(x + 1, 4, z + 2, TONGUE).set(x, 5, z + 1, TONGUE)
    if i not in (3, 7, 4):
        k.fill(x - 1, 3, z + 3, x + 1, 3, z + 3, 'iron_bars')
    k.fill(x + 3, 3, z + 4, x + 3, 5, z + 4, 'polished_blackstone').set(x + 3, 4, z + 4, 'waxed_exposed_copper')    # its door, folded back


def flue_gallery(c):
    """Nine stoves, nine flues and one chord. The ninth got up and left."""
    k = Potter(c.build('coldfire_flue_gallery', (82, 56, 46), 'nine stoves in a row, each with its flue. When the fire turned, the draught went down where it used to go up and all nine began to sing. Somebody found them a keyboard. '
                       'The ninth tore itself out one night and walked to where it was cast'), grain=(3.0, 2.2))
    CX, Z = 38, 24                                          # the middle of the front and the line the arcade stands on
    X0, X1, ZB = CX - 28, CX + 28, 9
    BAYS = [CX - 24 + 6 * i for i in range(9)]

    # the ground: a black floor with a step, the bays let into it
    k.fill(X0, 0, ZB, X1, 0, Z + 2, SOOT)
    for i, x in enumerate(BAYS):
        k.fill(x - 2, 0, ZB + 1, x + 2, 0, ZB + 5, 'polished_deepslate')
        if i < 8:
            for (u, v) in picture_cells(str(i + 1)):        # the number of the stove, let into the floor in copper
                k.set(x - 1 + u, 0, ZB + 8 + v, 'waxed_exposed_copper')
    # the hall: back wall, ends, arcade
    k.fill(X0, 1, ZB, X1, 11, ZB, SOOT)
    for x in range(X0, X1 + 1):
        if (x - BAYS[0]) % 6 == 3:
            k.fill(x, 1, ZB + 1, x, 11, ZB + 1, IRON).fill(x, 1, ZB - 1, x, 9, ZB - 1, IRON).set(x, 10, ZB - 1, 'polished_blackstone_brick_stairs[facing=south]').set(x, 1, ZB - 2, 'polished_blackstone_brick_stairs[facing=south]')
    for x in (X0, X1):
        k.fill(x, 1, ZB, x, 11, Z, SOOT)
    for x in range(X0, X1 + 1):
        i = min(range(9), key=lambda n: abs(BAYS[n] - x))
        d = x - BAYS[i]
        for y in range(1, 12):
            hole = abs(d) <= 2 and (y <= 5 or math.hypot(d / 2.6, (y - 5) / 2.9) <= 1)
            rim = not hole and abs(d) <= 3 and y > 4 and math.hypot(d / 3.6, (y - 5) / 4.0) <= 1.02
            for z in (Z - 1, Z):
                k.set(x, y, z, 'air' if hole else 'waxed_exposed_copper' if rim and y > 5 and z == Z and abs(d) < 3 else 'polished_blackstone' if rim else SOOT)
        if abs(d) == 3:
            k.fill(x, 1, Z + 1, x, 7, Z + 1, 'polished_blackstone_bricks').set(x, 0, Z + 1, 'polished_blackstone').set(x, 8, Z + 1, 'polished_blackstone_brick_stairs[facing=north]')
            k.set(x, 1, Z + 2, 'polished_blackstone_brick_stairs[facing=north]').set(x, 5, Z + 2, 'soul_lantern[hanging=true]').set(x, 6, Z + 2, 'polished_blackstone_brick_stairs[facing=north,half=top]')
    for x, z in ((X0 - 1, ZB + 4), (X0 - 1, Z - 3)):
        k.fill(x, 1, z, x, 9, z + 1, 'polished_blackstone_bricks').set(x, 10, z, 'polished_blackstone_brick_stairs[facing=east]').set(x, 10, z + 1, 'polished_blackstone_brick_stairs[facing=east]')
    # The wind chest: the beam all the pipes stand on, with its stops.
    k.fill(X0, 11, ZB + 1, X1, 11, Z - 2, CASE)
    for x in range(X0 - 1, X1 + 2):
        bow = 3 if abs(x - CX) <= 5 else 2 if abs(x - CX) in (6, 7) else 2 if abs(abs(x - CX) - 24) <= 3 else 1 if abs(abs(x - CX) - 24) == 4 else 0
        for z in range(Z - 1, Z + 2 + bow):
            k.set(x, 10, z, CASE if z < Z + 1 + bow else 'dark_oak_stairs[facing=north,half=top]').set(x, 11, z, 'stripped_dark_oak_wood[axis=x]').set(x, 12, z, CASE)
        k.set(x, 11, Z + 2 + bow, 'waxed_exposed_copper' if x % 3 == 0 else 'dark_oak_trapdoor[facing=south,half=top,open=true]')
        k.set(x, 12, Z + 2 + bow, 'dark_oak_slab[type=bottom]')

    # the stoves and their flues, up through the floor
    for i, x in enumerate(BAYS[:8]):
        cast_stove(k, x, ZB + 1, i)
        organ_pipe(k, x, ZB + 2, 8, 8, 10, 1.3, open_top=False, metal=lambda *a: 'gray_concrete')
        k.set(x, 9, ZB + 2, 'waxed_exposed_copper')
    # The place of the ninth: four prints, a torn flue and a hole in the wall of its size.
    NX = BAYS[8]
    for dx in (-2, 2):
        for dz in (0, 3):
            k.set(NX + dx, 0, ZB + 1 + dz, 'coal_block')
    k.fill(NX - 1, 8, ZB + 2, NX + 1, 10, ZB + 2, 'air').set(NX, 10, ZB + 2, 'gray_concrete').set(NX + 1, 10, ZB + 2, 'waxed_exposed_copper').set(NX, 9, ZB + 2, 'iron_bars').set(NX, 10, ZB + 3, 'gray_concrete')
    for y in range(1, 11):
        for z in range(ZB, Z):
            u, v = (z - ZB - 6.5) / 4.6, (y - 1) / 8.2
            edge = u * u + v * v + 0.16 * math.sin(z * 2.1 + y) + 0.10 * math.sin(y * 2.7)
            if edge < 1:
                k.set(X1, y, z, 'air').set(X1 + 1, y, z, 'air') if y > 0 else None
    # the loft behind the pipes: walls, floor, a roof that leans on the front
    LF = Z - 3                                              # the back of the case
    for x in range(X0, X1 + 1):
        d = min(abs(x - CX), abs(abs(x - CX) - 24) + 5)
        high = 30 + round(5 * math.cos(min(math.pi, d / 7 * math.pi / 1.6)))
        k.fill(x, 12, LF, x, high, LF, CASE if (x - CX) % 6 else 'stripped_dark_oak_log[axis=y]')
        k.set(x, high + 1, LF, 'dark_oak_slab[type=bottom]')
        if x % 2 == 0:
            k.set(x, 23, LF + 1, 'dark_oak_slab[type=top]').set(x, 23, LF, 'waxed_exposed_copper')
    for z in range(ZB, LF):
        top = 18 + (z - ZB)
        for x in (X0, X1):
            k.fill(x, 12, z, x, top, z, SOOT if z % 5 else IRON)
        for x in range(X0 - 1, X1 + 2):
            k.set(x, top + 1, z, 'deepslate_tile_stairs[facing=south]').set(x, top, z, TILE if X0 <= x <= X1 else 'deepslate_tile_stairs[facing=north,half=top]')
    k.fill(X0, 12, ZB, X1, 18, ZB, SOOT)
    for x in range(X0, X1 + 1):
        if (x - BAYS[0]) % 6 == 3:
            k.fill(x, 12, ZB - 1, x, 17, ZB - 1, 'polished_blackstone_brick_wall')
        else:
            k.set(x, 11, ZB - 1, 'polished_blackstone_brick_slab[type=top]')
            k.fill(x, 1, ZB, x, 8, ZB, 'light_gray_concrete' if abs((x - BAYS[0] + 3) % 6 - 3) < 2 else 'waxed_exposed_copper').set(x, 9, ZB, 'waxed_exposed_copper')
    k.fill(X0 - 1, 18, ZB - 1, X1 + 1, 18, ZB - 1, 'deepslate_tile_stairs[facing=south]')
    for x in range(X0 + 1, X1):
        k.set(x, 19, ZB, 'deepslate_tile_stairs[facing=south]')
        if (x - BAYS[0]) % 6 == 3:
            k.fill(x, 12, ZB + 1, x, 17, ZB + 1, CHAR + '[axis=y]').line((x, 17, ZB + 1), (x, 27, LF - 1), CHAR + '[axis=z]')
        elif (x - BAYS[0]) % 6 == 0:
            k.fill(x, 14, ZB, x, 16, ZB, GLASS).set(x, 17, ZB, 'polished_blackstone_brick_stairs[facing=south,half=top]').set(x, 13, ZB - 1, 'polished_blackstone_slab[type=top]')
    for x in (X0, X1):                                      # a round window at each end
        for z in range(ZB + 2, LF):
            for y in range(13, 27):
                r = math.hypot(z - ZB - 7, y - 18.5)
                if r <= 4.6:
                    k.set(x, y, z, 'polished_blackstone' if r > 3.6 else 'iron_bars' if z == ZB + 7 or y == 18 else GLASS)

    for dx in (CX - 17, CX - 3, CX + 12):
        for z in range(ZB + 1, ZB + 7):
            for x in range(dx - 3, dx + 4):
                for y in range(19 + (z - ZB), 28 - abs(x - dx)):
                    face_ = z == ZB + 1 or abs(x - dx) == 3
                    k.set(x, y, z, 'air' if not face_ and y < 26 - abs(x - dx) else GLASS if z == ZB + 1 and abs(x - dx) < 2 and 20 < y < 25 - abs(x - dx) else SOOT if y < 26 - abs(x - dx) else TILE)
            for i in range(5):
                k.set(dx - i, 28 - i, z - 1, 'deepslate_tile_stairs[facing=east]').set(dx + i, 28 - i, z - 1, 'deepslate_tile_stairs[facing=west]' if i else 'deepslate_tile_slab[type=bottom]')
    for x in range(X0 - 1, X1 + 2):                         # snow that will not melt
        for z in range(ZB - 1, LF - 1):
            y = 19 + z - ZB
            w = math.sin(x * 0.31) + math.sin(x * 0.13 + 2) + (ZB + 4 - z) * 0.55
            if w > 0.2 and 'deepslate_tile_stairs' in str(k.get(x, y, z)):
                k.set(x, y, z, 'snow_block' if w > 0.9 else 'snow_brick_stairs[facing=south]')
    for x in range(CX + 18, CX + 27):                       # rafters
        for z in range(ZB + 3, LF - 1):
            if math.hypot((x - CX - 22) / 3.6, (z - ZB - 8) / 3.4) + 0.2 * math.sin(x * 2 + z) < 1 and (x - BAYS[0]) % 6 != 3:
                y = 18 + z - ZB
                k.set(x, y, z, 'air').set(x, y + 1, z, 'air')

    # the pipes. Three towers with flats between them, and each flat sags in the middle
    row = [(CX, 3.2, 50)]
    for s in (-1, 1):
        row += [(CX + s * 5.5, 2.0, 43), (CX + s * 9, 1.3, 33), (CX + s * 12, 1.3, 28), (CX + s * 15, 1.3, 27), (CX + s * 18, 1.3, 30), (CX + s * 20.5, 1.5, 36), (CX + s * 24, 2.3, 42), (CX + s * 27.5, 1.5, 36)]
    for x, r, top in row:
        torn = x > CX + 19
        z = Z + (3 if r > 3 else 2 if abs(x - CX) < 7 or r > 2.2 else 1 if r > 1.4 else 0) + (0.5 if r in (2.0, 1.5) else 0)
        cxx = math.floor(x) + 0.5 if r in (2.0, 1.5) else x
        r = {1.5: 1.6}.get(r, r)
        lip = 16 if r < 1.7 else 17 if r < 3 else 18
        if not torn:
            organ_pipe(k, cxx, z, 13, lip, top, r, cone=x != CX)
            if x != CX and top % 2 == 0:
                flame(k, cxx, top, z, max(0.6, r - 0.7), 4 + round(r), (0.6 if x < CX else -0.4, -0.8))
            elif x != CX:
                k.fill(cxx, top, z, cxx, top + 1, z, 'white_stained_glass')
    # The tower of the ninth: snapped, bent and gone.
    organ_pipe(k, CX + 20.5, Z + 1.5, 13, 16, 25, 1.6)
    for x, z, r, y0, y1, seed in ((CX + 24, Z + 2, 2.3, 13, 23, 1), (CX + 27.5, Z + 1.5, 1.6, 13, 20, 2)):
        organ_pipe(k, x, z, y0, 17 if r > 2 else 16, y1, r)
        for i in range(-3, 4):
            for j in range(-3, 4):
                if r - 1.05 < math.hypot(i, j) <= r:
                    n = round(1.6 + 1.6 * math.sin(math.atan2(j, i) * 3 + seed))
                    for y in range(n):
                        k.set(x + i, y1 + 1 + y, z + j, tin(i, j, r))
    for (a, b), r in ((((CX + 19, 25, Z + 2), (CX + 25, 33, Z + 3)), 1.35), ):
        pipe(k, [a, b, (CX + 32, 34, Z + 6)], r, {'smooth_stone': 3, 'light_gray_concrete': 3, 'gray_concrete': 1}, 'waxed_exposed_copper', 5)
    # Two lie where they fell. You can walk through the big one.
    fallen_pipe(k, (CX + 27, 2, Z + 5), (CX + 20, 2, Z + 20), 2.5)
    fallen_pipe(k, (CX + 32, 1, Z + 2), (CX + 37, 1.4, Z + 13), 1.35, False)

    # the rail that holds the pipes and the crowns of the towers
    for x in range(X0, X1 + 1):
        if k.get(x, 23, Z + 1) is None and x < CX + 19:
            k.set(x, 23, Z + 1, 'dark_oak_slab[type=top]')
    for tx, tr in ((CX, 6), (CX - 24, 5)):
        for y, grow in ((24, 0), (25, 0.7)):
            for x in range(tx - 8, tx + 9):
                for z in range(LF + 1, Z + 9):
                    d = math.hypot(x - tx, (z - Z) * 1.25)
                    if tr + grow - 1.2 < d <= tr + grow:
                        k.soft(x, y, z, 'stripped_dark_oak_wood[axis=x]' if y == 24 else 'waxed_exposed_copper' if x % 2 else 'dark_oak_slab[type=bottom]')

    # the console on its balcony, over the middle door
    k.fill(CX - 6, 12, Z + 6, CX + 6, 12, Z + 11, CASE).fill(CX - 6, 11, Z + 6, CX + 6, 11, Z + 11, 'dark_oak_slab[type=top]')
    for x in (CX - 6, CX + 6):
        k.fill(x, 1, Z + 11, x, 10, Z + 11, 'polished_blackstone_bricks').set(x, 11, Z + 11, 'polished_blackstone').set(x, 1, Z + 12, 'polished_blackstone_brick_stairs[facing=north]').set(x, 9, Z + 12, 'soul_lantern[hanging=true]').set(x, 10, Z + 12, 'polished_blackstone_brick_stairs[facing=north,half=top]')
        k.line((x, 7, Z + 10), (x, 11, Z + 6), CHAR + '[axis=z]')
        k.fill(x, 13, Z + 6, x, 13, Z + 11, 'dark_oak_fence')
    k.fill(CX - 6, 13, Z + 11, CX + 6, 13, Z + 11, 'dark_oak_fence')
    for x in range(CX - 3, CX + 4):                         # three rows of keys, white and black
        k.set(x, 13, Z + 7, CASE).set(x, 13, Z + 8, 'smooth_quartz_slab[type=top]').set(x, 14, Z + 7, 'smooth_quartz_slab[type=bottom]' if x % 3 else 'polished_blackstone_slab[type=bottom]')
    for x in (CX - 4, CX + 4):
        k.fill(x, 13, Z + 7, x, 14, Z + 8, CASE).set(x, 15, Z + 7, 'candle[candles=3,lit=true]').set(x, 15, Z + 8, 'dark_oak_slab[type=bottom]')
        for y in (13, 14):
            k.set(x + (1 if x > CX else -1), y, Z + 8, 'polished_blackstone_button[face=wall,facing=%s]' % ('east' if x > CX else 'west'))
    k.bench(CX - 1, 13, Z + 10, 'north', 3, 'dark_oak_stairs').set(CX - 5, 13, Z + 10, 'barrel[facing=up]').set(CX - 5, 14, Z + 10, 'gray_wool')
    k.note(CX + 5, 13, Z + 10, 'One Chord', 'Nobody tuned them. The fire turned, the draught went down where it used to go up and all nine sang. It is one chord. It is a sad one.',
           'I found keys for it. I play at six, so whoever is out on the ice knows where the door is.', 'Eight pipes since Tuesday. It still sings the same chord. I think it is singing it to nine.', facing='west')
    # the loft: three bellows and whoever has to pump them
    for n, bx in enumerate((CX - 21, CX - 7, CX + 9)):
        slack = (5, 3, 1)[n]
        k.fill(bx, 12, ZB + 3, bx + 9, 12, ZB + 8, CASE)
        for x in range(bx, bx + 10):
            h = round(slack * (x - bx) / 9)
            for z in range(ZB + 3, ZB + 9):
                for y in range(13, 13 + h):
                    edge = z in (ZB + 3, ZB + 8) or x == bx + 9
                    k.set(x, y, z, 'brown_wool' if y % 2 and edge else 'brown_terracotta')
                k.set(x, 13 + h, z, 'spruce_planks' if x % 4 else CHAR + '[axis=z]')
        k.fill(bx + 3, 13 + slack // 2 + 1, ZB + 5, bx + 4, 13 + slack // 2 + 1, ZB + 6, 'smooth_stone')
        k.line((bx + 9, 14 + slack, ZB + 6), (bx + 12, 13 + (4 if n % 2 else 6), ZB + 6), CHAR + '[axis=x]')
    k.set(CX - 12, 14, ZB + 8, 'gray_wool').set(CX - 13, 14, ZB + 8, 'light_blue_wool')
    k.bed(CX + 22, 12, ZB + 2, 'east', 'gray').set(CX + 24, 12, ZB + 2, 'barrel[facing=up]').set(CX + 24, 13, ZB + 2, 'candle[candles=1,lit=true]').set(CX + 26, 12, ZB + 2, 'decorated_pot').crates(CX + 23, 12, ZB + 6, 4)
    k.loot(CX + 26, 12, ZB + 5, 'west', kind='barrel')
    k.note(CX + 20, 12, ZB + 6, "Stoker's Tally", 'Logs burned today: none. Logs frozen today: forty. Complaints: we would like to log one, but nobody can agree which way it went wrong.',
           'Stoves four and eight hold ice now. Seven holds a very small pilot of blue. We keep all three lit. We have stopped asking what for.', facing='west')
    for x in range(CX - 25, CX + 27, 7):
        ice_lamp(k, x, 17, ZB + 10 if abs(x - CX) > 2 else ZB + 9)
    for x in (CX - 24, CX - 9, CX + 7, CX + 22):
        ice_lamp(k, x, 17, ZB + 4)
    for i, x in enumerate(BAYS):
        ice_lamp(k, x, 7 if i % 2 else 8, ZB + 9 if i % 2 else ZB + 11)
        k.set(x, 6, ZB + 6, 'light[level=12]')
        if i:
            k.set(x - 3, 4, Z - 2, 'ochre_froglight[axis=z]').set(x - 3, 3, Z - 2, 'polished_blackstone_brick_stairs[facing=south,half=top]').set(x - 3, 5, Z - 2, 'polished_blackstone_brick_slab[type=bottom]')

    # the way up: a round turret at the west end
    TX, TZ = X0 - 4, ZB + 8
    for y in range(0, 27):
        k.disc(TX, y, TZ, 4.4, SOOT if y % 9 else 'polished_blackstone')
        if y:
            k.disc(TX, y, TZ, 2.9, 'air')
    k.spiral(TX, TZ, 1, 11, 'polished_blackstone_slab', IRON, 3, 0.75).fill(TX + 2, 11, TZ, TX + 4, 11, TZ + 1, CASE)
    under_spiral(k, TX, TZ, 1, SOOT, 3)
    k.air(X0 - 1, 12, TZ, X0 + 1, 14, TZ + 1).air(TX - 1, 1, TZ + 3, TX + 1, 3, TZ + 5)
    k.set(TX - 2, 1, TZ + 5, 'polished_blackstone_wall').set(TX + 2, 1, TZ + 5, 'polished_blackstone_wall').set(TX - 2, 2, TZ + 5, 'soul_lantern').set(TX + 2, 2, TZ + 5, 'soul_lantern')
    k.disc(TX, 26, TZ, 5.4, 'polished_blackstone_brick_stairs[facing=north,half=top]', inner=4.4).disc(TX, 26, TZ, 5.4, 'polished_blackstone_bricks', inner=4.4)
    k.spire(TX, TZ, 27, 5.4, 13, TILE, 'lightning_rod[facing=up]', flare=0.8)
    drift(k, TX - 1, TZ - 2, 2.5, 1, 'snow_block', 9, y=27)
    for a in range(8):
        x, z = TX + round(4.2 * math.cos(a * TAU / 8)), TZ + round(4.2 * math.sin(a * TAU / 8))
        k.set(x, 21, z, 'light_blue_stained_glass').set(x, 22, z, 'light_blue_stained_glass').set(x, 23, z, 'light_blue_stained_glass')
    for y in (4, 9, 15):
        k.set(TX, y, TZ - 3, 'ochre_froglight[axis=z]')

    # inside the fifth pipe. The stove under it went out, so you can climb it
    PZ = Z + 3
    for y in range(12, 50):
        for i in range(-2, 3):
            for j in range(-2, 3):
                if math.hypot(i, j) <= 2.1:
                    k.set(CX + i, y, PZ + j, 'air' if y > 12 else CASE)
    k.air(CX - 1, 13, LF, CX + 1, 15, PZ - 3)
    for z in range(LF, PZ - 1):
        k.fill(CX - 1, 12, z, CX + 1, 12, z, CASE)
        for x in (CX - 2, CX + 2):
            k.fill(x, 13, z, x, 15, z, CASE)
        k.fill(CX - 2, 16, z, CX + 2, 16, z, CASE)
    k.air(CX - 1, 13, PZ + 3, CX + 1, 15, PZ + 3).fill(CX - 1, 16, PZ + 3, CX + 1, 16, PZ + 3, 'waxed_exposed_copper').air(CX - 1, 18, PZ + 3, CX + 1, 19, PZ + 3).fill(CX - 1, 17, PZ + 3, CX + 1, 17, PZ + 3, 'iron_block')
    k.ladder(CX - 2, PZ, 13, 46, 'east', 'gray_concrete')
    for y in (24, 34):                                      # a rest on the way
        k.fill(CX, y, PZ - 1, CX + 1, y, PZ + 1, 'dark_oak_slab[type=top]').set(CX + 2, y, PZ, 'dark_oak_slab[type=top]').set(CX + 1, y + 1, PZ - 1, 'candle[candles=2,lit=true]')
    for i in range(-2, 3):
        for j in range(-2, 3):
            if math.hypot(i, j) <= 2.1 and i > -2:
                k.set(CX + i, 46, PZ + j, 'dark_oak_planks')
    k.loot(CX + 2, 47, PZ, 'west').set(CX, 47, PZ - 2, 'soul_lantern')
    for i in range(-4, 5):                                  # the rim, low enough to look over
        for j in range(-4, 5):
            d = math.hypot(i, j)
            if d <= 3.2:
                k.air(CX + i, 48, PZ + j, CX + i, 52, PZ + j)
            if 2.1 < d <= 3.2:
                k.set(CX + i, 47, PZ + j, 'waxed_exposed_copper')
    k.note(CX, 47, PZ + 2, 'Five', 'Five went out, so we climbed it. It is the best chimney I was ever in.', 'From up here you can count the fires on the plain. All the flames lean the same way and there is no wind.',
           'They lean at the works.', facing='north')

    # the yard: pews, for a concert at six
    for z in range(Z + 14, Z + 21, 3):
        for x in list(range(CX - 11, CX - 2)) + list(range(CX + 3, CX + 12)):
            if (x * 7 + z * 3) % 13 and not (x > CX + 8 and z > Z + 13):
                k.set(x, 1, z, 'dark_oak_stairs[facing=south]')
    k.set(CX - 6, 2, Z + 17, 'gray_wool_slab[type=bottom]').set(CX + 5, 1, Z + 16, 'gray_wool').set(CX - 10, 2, Z + 14, 'candle[candles=2,lit=false]')
    drift(k, CX - 12, Z + 18, 5, 3, SNOW, 1)
    drift(k, CX - 18, Z + 8, 6, 3, SNOW, 2)
    drift(k, CX + 15, Z + 7, 5, 2, SNOW, 3)
    drift(k, X0 + 14, ZB - 4, 9, 4, SNOW, 4, 0.5)
    drift(k, X0 + 40, ZB - 2, 10, 5, SNOW, 5, 0.6)
    # Prints: four claws at a time, out of the hole and away.
    for n in range(3):
        x, z = X1 + 3 + n * 4, ZB + 5 - n * 2
        for dx, dz in ((0, 0), (2, 0), (0, 3), (2, 3)):
            k.set(x + dx, 0, z + dz, FIRE if n == 2 and dx else 'coal_block')
    for x, y, z in ((X1 + 2, 1, ZB + 3), (X1 + 3, 1, ZB + 9), (X1 + 2, 1, ZB + 10), (X1 + 5, 1, ZB + 8), (X1 + 2, 2, ZB + 10), (X1 + 4, 1, ZB + 1)):
        k.set(x, y, z, 'polished_blackstone_bricks')
    k.fill(X1 + 2, 1, ZB + 12, X1 + 4, 1, ZB + 12, 'iron_block').set(X1 + 3, 2, ZB + 12, 'waxed_exposed_copper')
    k.set(NX, 1, ZB + 3, 'cauldron').note(NX - 2, 1, ZB + 6, 'Place Nine', 'Nine was here on Monday. On Tuesday there was a hole in the wall the size of nine. There were four prints. Then there were another four.',
          'We put tea out for it in case. It froze over, so it has been by.', facing='south')
    k.stand(CX + 3, 1, Z - 4, 200, 'stoveplate')
    k.path([(CX, Z + 21), (CX, Z + 12), (CX, Z + 2)], 4, TREAD, 0).path([(TX, TZ + 6), (TX + 4, Z + 4), (CX - 14, Z + 10), (CX, Z + 13)], 2, TREAD, 0)
    k.ground(ASH, oval(CX + 2, Z - 1, 40, 23, 2.8), 5)
    finish(k)


# 3. The Tally Shed

COAL = {'blackstone': 5, 'coal_block': 1, 'black_concrete': 2, 'blue_ice': 1, 'packed_ice': 1}
SLATE = {'deepslate_tiles': 4, 'polished_deepslate': 1, 'cracked_deepslate_tiles': 1}
PATINA = {'waxed_weathered_copper': 5, 'waxed_oxidized_copper': 2, 'waxed_weathered_cut_copper': 2}


def ice_log(k, a, b, r=1.6):
    """Ice sawn into lengths and stacked like wood. It has rings."""
    n = math.dist(a, b)
    d = [(b[i] - a[i]) / n for i in range(3)]
    for x in range(math.floor(min(a[0], b[0]) - r), math.ceil(max(a[0], b[0]) + r) + 1):
        for y in range(0, math.ceil(max(a[1], b[1]) + r) + 1):
            for z in range(math.floor(min(a[2], b[2]) - r), math.ceil(max(a[2], b[2]) + r) + 1):
                v = x - a[0], y - a[1], z - a[2]
                t = sum(d[i] * v[i] for i in range(3))
                m = math.sqrt(max(0, sum(q * q for q in v) - t * t))
                if -0.01 <= t <= n + 0.01 and m <= r:
                    k.set(x, y, z, ICE if m < r - 1 else 'packed_ice' if m < r - 0.35 or int(t) % 3 else 'blue_ice')
    return k


def tally_shed(c):
    """A balance as tall as a church. What there is to burn on one side, what there is to be cold with on the other."""
    k = Potter(c.build('coldfire_tally_shed', (84, 58, 48), 'fuel used to be weighed in a shed. When nobody could say any more which of the two was the fuel, they built a balance big enough to settle it: ice on one pan, frostcoal on the other. '
                       'It has never stood still. The days are scratched on the post'), grain=(3.0, 2.0))
    CX, CZ, TOP = 42, 22, 34

    def deck(x):
        """How high the walk along the beam lies, in halves."""
        return round((TOP + (x - CX) * 12 / 54) * 2) / 2

    # the post: a slate tower between four legs
    k.fill(CX - 8, 0, CZ - 8, CX + 8, 0, CZ + 8, 'polished_blackstone_bricks').fill(CX - 6, 0, CZ - 6, CX + 6, 0, CZ + 6, OAK)
    for y in range(1, TOP):
        for x in range(CX - 5, CX + 6):
            for z in range(CZ - 5, CZ + 6):
                edge = max(abs(x - CX), abs(z - CZ)) == 5
                corner = abs(x - CX) == 5 and abs(z - CZ) == 5
                k.set(x, y, z, 'stripped_spruce_log[axis=y]' if corner else ('stripped_spruce_log[axis=x]' if abs(z - CZ) == 5 else 'stripped_spruce_log[axis=z]') if edge and y % 8 == 0 else SLATE if edge else 'air')
    for sx in (-1, 1):
        for sz in (-1, 1):
            foot = (CX + sx * 13, 0, CZ + sz * 13)
            pipe(k, [foot, (CX + sx * 6.4, 26, CZ + sz * 6.4)], 1.25, {'stripped_spruce_wood[axis=y]': 5, 'spruce_wood[axis=y]': 1}, soft=True)
            k.fill(foot[0] - 2, 0, foot[2] - 2, foot[0] + 2, 1, foot[2] + 2, 'polished_blackstone_bricks').fill(foot[0] - 2, 2, foot[2] - 2, foot[0] + 2, 2, foot[2] + 2, 'polished_blackstone_slab[type=bottom]')
            pipe(k, [foot, (foot[0] - sx * 0.6, 3, foot[2] - sz * 0.6)], 1.3, 'polished_blackstone_bricks')
    for y, r in ((9, 11), (18, 9)):                         # the ties between the legs
        for s in (-1, 1):
            for q in range(-r, r + 1):
                for x, z, ax in ((CX + q, CZ + s * r, 'x'), (CX + s * r, CZ + q, 'z')):
                    k.soft(x, y, z, 'stripped_spruce_log[axis=%s]' % ax)
    # The days, scratched on all four sides, and they went on.
    CHALK = 'white_concrete'
    for way, x, z in (('north', CX + 4, CZ - 5), ('east', CX + 5, CZ + 4), ('west', CX - 5, CZ - 4)):
        for i, y in enumerate((31, 27, 23, 14, 6)):
            dx, dz = DIRS[RIGHT[BACK[way]]]
            for n in range(5 if y != 6 else 3):
                for j in range(3):
                    if n < 4:
                        k.set(x + dx * n * 2, y - j, z + dz * n * 2, CHALK)
            if y != 6:
                for q in range(8):
                    k.set(x + dx * q, y - 2 + round(2 * (1 - q / 7)), z + dz * q, CHALK)
        for q in range(-1, 2):                              # a window to a storey
            mx, mz = (CX + q, CZ - 5) if way == 'north' else (CX + (5 if way == 'east' else -5), CZ + q)
            for y in (18, 19, 20) if way != 'north' else (18, 19):
                k.set(mx, y, mz, GLASS if way != 'north' else 'light_blue_stained_glass')

    # floors and stairs
    for y in (8, 16, 24):
        k.fill(CX - 4, y, CZ - 4, CX + 4, y, CZ + 4, DEAL)
        for x in (CX - 2, CX + 2):
            k.fill(x, y - 1, CZ - 4, x, y - 1, CZ + 4, CHAR + '[axis=z]') if y != 24 else None
    k.flight(CX - 4, 1, CZ + 4, 'north', 8, 2, 'spruce_stairs').flight(CX + 4, 9, CZ - 4, 'south', 8, 2, 'spruce_stairs').flight(CX - 4, 17, CZ + 4, 'north', 8, 2, 'spruce_stairs')
    k.fill(CX - 6, TOP - 1, CZ - 6, CX + 6, TOP - 1, CZ + 6, OAK).flight(CX + 4, 25, CZ - 4, 'south', 9, 2, 'spruce_stairs')
    for y, s in ((9, -1), (17, 1), (25, -1)):
        k.fill(CX + s * 2, y, CZ - 2, CX + s * 2, y, CZ + 2, 'spruce_fence').fill(CX + s * 3, y, CZ - s * 2, CX + s * 4, y, CZ - s * 2, 'spruce_fence')

    # the door, and the lean-to on the cold side
    k.air(CX - 1, 1, CZ + 5, CX + 1, 3, CZ + 5).fill(CX - 2, 1, CZ + 5, CX - 2, 4, CZ + 5, 'stripped_spruce_log[axis=y]').fill(CX + 2, 1, CZ + 5, CX + 2, 4, CZ + 5, 'stripped_spruce_log[axis=y]').fill(CX - 2, 4, CZ + 5, CX + 2, 4, CZ + 5, 'stripped_spruce_log[axis=x]')
    for x in range(CX - 3, CX + 4):
        k.set(x, 5, CZ + 6, 'deepslate_tile_stairs[facing=north]').set(x, 4, CZ + 7, 'deepslate_tile_stairs[facing=north]')
    for x in (CX - 3, CX + 3):
        k.fill(x, 1, CZ + 7, x, 3, CZ + 7, 'spruce_fence').set(x, 4, CZ + 6, 'spruce_fence')
    k.set(CX - 2, 3, CZ + 6, 'soul_wall_torch[facing=south]').set(CX + 2, 3, CZ + 6, 'soul_wall_torch[facing=south]')
    for z in range(CZ - 13, CZ - 5):                        # the lean-to
        y = 7 - (CZ - 6 - z) // 2
        for x in range(CX - 8, CX + 9):
            k.soft(x, y, z, 'deepslate_tile_slab[type=%s]' % ('top' if (CZ - 6 - z) % 2 == 0 else 'bottom'))
    for x in (CX - 7, CX, CX + 7):
        k.fill(x, 1, CZ - 12, x, 3, CZ - 12, 'stripped_spruce_log[axis=y]')
    k.fill(CX - 7, 0, CZ - 12, CX + 7, 0, CZ - 6, 'polished_blackstone')
    for i, (x, y) in enumerate(((CX - 5, 1), (CX - 2, 1), (CX - 3.5, 4))):
        ice_log(k, (x, y + 0.5, CZ - 11), (x, y + 0.5, CZ - 7), 1.5) if y < 3 else None
    k.set(CX + 5, 1, CZ - 7, 'stonecutter[facing=north]').set(CX + 4, 1, CZ - 7, 'barrel[facing=up]').set(CX + 6, 1, CZ - 9, 'cauldron').set(CX + 3, 1, CZ - 7, 'grindstone[face=floor,facing=north]').set(CX + 1, 3, CZ - 9, 'light[level=12]')

    # the beam. It is a road: fifty six blocks of it
    BRASS = 'waxed_exposed_cut_copper'
    for x in range(CX - 28, CX + 29):
        t = deck(x)
        base = math.floor(t)
        d = abs(x - CX) / 28
        up = 2 + round(6.5 * (1 - d) ** 1.4)
        for z in range(CZ - 1, CZ + 2):
            k.air(x, base, z, x, base + 3, z)
            if t > base:
                k.set(x, base, z, 'spruce_slab[type=bottom]').set(x, base - 1, z, CHAR + '[axis=x]' if z == CZ else DEAL)
            else:
                k.set(x, base - 1, z, 'spruce_planks')
                k.soft(x, base - 2, z, CHAR + '[axis=x]') if z == CZ and abs(x - CX) > 6 else None
        for z in (CZ - 2, CZ + 2):
            if abs(x - CX) > 6:
                k.set(x, base - 1, z, BRASS).set(x, base, z, 'iron_bars' if up > 2 or d > 0.5 else BRASS)
                k.set(x, base - 2, z, 'waxed_exposed_copper' if x % 2 else BRASS)
            before = math.floor(deck(x - 1)) + 2 + round(6.5 * (1 - min(1, abs(x - 1 - CX) / 28)) ** 1.4) - 1
            k.fill(x, min(before, base + up - 1), z, x, max(before, base + up - 1), z, BRASS)
            if (x - CX) % 7 == 0:
                k.fill(x, base, z, x, base + up - 1, z, 'waxed_exposed_copper')
    for s in (-1, 1):                                       # the ends: a ring to hang a pan from
        x, y = CX + s * 28, deck(CX + s * 28)
        for q in range(16):
            a = q * TAU / 16
            for z in (CZ - 2, CZ + 2):
                k.set(x + s * 1.4 + 2.3 * math.cos(a), y - 0.4 + 2.3 * math.sin(a), z, 'waxed_exposed_copper')
        k.fill(x, y - 2, CZ - 2, x, y - 2, CZ + 2, BRASS)

    # the hinge it turns on, with a roof over it
    for z in (CZ - 3, CZ + 3):
        for x in range(CX - 5, CX + 6):
            for y in range(TOP - 2, TOP + 9):
                r = math.hypot(x - CX, y - TOP - 3)
                if r <= 4.4 and y >= TOP:
                    k.set(x, y, z, 'waxed_copper_block' if r <= 1.2 else BRASS if r > 3.4 or abs(x - CX) == abs(y - TOP - 3) or x == CX or y == TOP + 3 else None) if r > 3.4 or r <= 1.2 or x == CX or y == TOP + 3 else None
    for dx in (-6, 6):
        for dz in (-6, 6):
            k.fill(CX + dx, TOP, CZ + dz, CX + dx, TOP + 9, CZ + dz, 'stripped_spruce_log[axis=y]')
            for a, b in ((1, 0), (0, 1)):
                k.set(CX + dx - (a if dx > 0 else -a), TOP + 9, CZ + dz - (b if dz > 0 else -b), 'spruce_stairs[facing=%s,half=top]' % (('east' if dx > 0 else 'west') if a else ('south' if dz > 0 else 'north')))
    k.ring(CX - 6, TOP + 10, CZ - 6, CX + 6, TOP + 10, CZ + 6, 'stripped_spruce_log[axis=x]')
    top = k.hip(CX - 6, CZ - 6, CX + 6, CZ + 6, TOP + 11, 'deepslate_tile_stairs', over=2, end='spruce_planks') or TOP + 18
    k.set(CX, TOP + 18, CZ, 'deepslate_tiles').fill(CX, TOP + 19, CZ, CX, TOP + 21, CZ, 'lightning_rod[facing=up]')
    for x in range(CX - 8, CX + 9):
        for z in range(CZ - 8, CZ + 1):
            y = TOP + 11 + min(x - CX + 8, CX + 8 - x, z - CZ + 8)
            if math.sin(x * 0.7) + math.sin(z * 0.9 + 1) + (CZ - 3 - z) * 0.3 > 0.7:
                k.soft(x, y + 1, z, 'snow[layers=3]')
    for s in (-1, 1):
        for z in range(CZ - 6, CZ + 7):
            if abs(z - CZ) > 1 and abs(z - CZ) < 6:
                k.set(CX + s * 6, TOP, z, 'dark_oak_fence')
        for x in range(CX - 5, CX + 6):
            k.set(x, TOP, CZ + s * 6, 'dark_oak_fence')
    for x in (CX - 4, CX + 4):
        k.set(x, TOP + 9, CZ + 6, 'stripped_spruce_log[axis=x]').set(x, TOP + 8, CZ + 6, 'soul_lantern[hanging=true]').set(x, TOP + 9, CZ - 6, 'stripped_spruce_log[axis=x]').set(x, TOP + 8, CZ - 6, 'soul_lantern[hanging=true]')
    # Steps from the floor of the hinge up on to the high arm and down on to the low one.
    for z in range(CZ - 1, CZ + 2):
        for x in range(CX - 6, CX + 7):
            k.set(x, TOP - 1, z, OAK).air(x, TOP, z, x, TOP + 3, z)
        k.set(CX + 6, TOP, z, 'spruce_stairs[facing=east]').set(CX + 7, TOP, z, DEAL).set(CX - 6, TOP - 1, z, 'spruce_slab[type=bottom]').set(CX - 6, TOP - 2, z, DEAL)
        k.air(CX + 7, TOP + 1, z, CX + 7, TOP + 4, z)

    # the needle and its dial, on the front
    PY, FZ = TOP + 3, CZ + 6
    for x in range(CX - 11, CX + 12):
        for y in range(PY - 19, PY - 2):
            a, r = math.atan2(x - CX, PY - y), math.hypot(x - CX, y - PY)
            if abs(a) < 0.70 and 4.5 <= r <= 17.6:
                rim = abs(a) > 0.63 or r > 16.6 or r < 5.4
                tick = 14.0 < r < 16.6 and abs((a + 0.52) % 0.13 - 0.065) > 0.045
                k.set(x, y, FZ, 'waxed_exposed_copper' if rim else 'black_concrete' if tick else 'light_blue_concrete' if a < -0.3 and r > 9 else 'orange_concrete' if a > 0.3 and r > 9 else 'white_concrete')
    tilt = math.atan2(12, 54)
    for i in range(0, 32):
        r = i / 2
        x, y = CX + r * math.sin(tilt), PY - r * math.cos(tilt)
        k.set(x, y, FZ + 1, 'black_concrete')
        if r < 9:
            k.set(x + 1, y, FZ + 1, 'black_concrete')
    k.ball(CX, PY, FZ + 1, 1.6, 'waxed_copper_block').set(CX, PY, FZ + 2, 'polished_blackstone_button[face=wall,facing=south]')

    # the low pan: ice, sawn and stacked
    LX, LY = CX - 29, 6
    dish(k, LX, LY, CZ, 10, 5, PATINA, 'waxed_oxidized_cut_copper')
    for j, (n, y) in enumerate(((4, 3.6), (3, 6.4), (2, 9.2))):
        for i in range(n):
            z = CZ + (i - (n - 1) / 2) * 3.3
            half = 6.4 - j * 0.4 - (1.6 if j == 0 and i in (0, 3) else 0)
            ice_log(k, (LX - half, y, z), (LX + half, y, z), 1.75)
    # the high pan: a hill of frostcoal, and whoever is in charge of it
    RX, RY = CX + 29, 18
    dish(k, RX, RY, CZ, 10, 5, PATINA, 'waxed_oxidized_cut_copper')
    for x in range(RX - 10, RX + 11):
        for z in range(CZ - 10, CZ + 11):
            f = math.hypot(x - RX, z - CZ)
            h = RY + 5.4 * max(0, 1 - ((f - 1) / 9) ** 2) + 0.7 * math.sin(x * 1.7) * math.cos(z * 1.3)
            bed = next((y for y in range(RY, RY - 7, -1) if not k.empty(x, y, z)), None)
            if f < 9 and bed is not None:
                k.fill(x, bed + 1, z, x, max(bed, round(h)), z, COAL) if round(h) > bed else None
    for s, px, py in ((-1, LX, LY), (1, RX, RY)):
        top = deck(CX + s * 28) - 2
        for a in (45, 135, 225, 315):
            q = math.radians(a)
            big_chain(k, (px + 9.6 * math.cos(q), py + 0.4, CZ + 9.6 * math.sin(q)), (CX + s * 29.4 + 1.2 * math.cos(q), top, CZ + 1.2 * math.sin(q)))
    # The way down to the high pan is a ladder on a plank. The low one has it too.
    for s, px, low in ((-1, LX, 11), (1, RX, 23)):
        x = CX + s * 27
        y1 = int(deck(x))
        k.fill(x, low, CZ + 2, x, y1 - 1, CZ + 2, 'stripped_spruce_log[axis=y]')
        for y in range(low, y1):
            k.set(x, y, CZ + 1, 'ladder[facing=north]')
            k.set(x, y, CZ, 'air')
        k.air(x, y1 - 1, CZ + 1, x, y1 + 2, CZ + 1).set(x, y1 - 1, CZ + 1, 'ladder[facing=north]').set(x, y1, CZ + 2, 'stripped_spruce_log[axis=y]')
    # His place on the hill: a windbreak, a fire that is no use and a bed.
    HX, HY = RX + 2, RY + 4
    for x in range(HX - 3, HX + 4):
        for z in range(CZ - 4, CZ + 3):
            if math.hypot(x - HX, z - CZ + 1) < 3.7:
                k.fill(x, HY - 1, z, x, HY - 1, z, COAL).air(x, HY, z, x, HY + 5, z)
    k.fill(HX + 2, HY, CZ - 3, HX + 2, HY + 1, CZ + 1, 'gray_wool').fill(HX + 1, HY + 2, CZ - 3, HX + 1, HY + 2, CZ + 1, 'gray_wool').fill(HX, HY + 3, CZ - 3, HX, HY + 3, CZ + 1, 'gray_wool').line((HX + 2, HY, CZ - 4), (HX - 1, HY + 4, CZ - 4), 'dark_oak_fence').line((HX + 2, HY, CZ + 2), (HX - 1, HY + 4, CZ + 2), 'dark_oak_fence')
    k.bed(HX + 1, HY, CZ - 1, 'north', 'blue').loot(HX + 1, HY, CZ - 3, 'west').set(HX + 1, HY, CZ + 1, 'ochre_froglight[axis=y]').set(HX - 2, HY, CZ - 2, 'soul_campfire[lit=true]')
    k.note(HX - 1, HY, CZ + 1, 'The High Side', 'If I climb out, this side goes up and I miss the step. If they put more coal on, it goes down and we have a colder winter. So I sit here.',
           'Day 41. They have stopped shouting up. They send soup along the beam and it is hard when it gets here.', 'I weigh 71 kilos. It is in the book. It is a nice thing, to be in the book.', facing='west')

    # the weigh room
    k.table(CX, 1, CZ - 3, 4, 2, 'spruce').set(CX, 2, CZ - 3, 'brewing_stand').set(CX + 1, 2, CZ - 3, 'packed_ice').set(CX + 2, 2, CZ - 2, 'candle[candles=3,lit=true]').set(CX + 3, 2, CZ - 3, 'coal_block')
    k.chair(CX + 2, 1, CZ - 1, 'north', 'spruce_stairs').fill(CX + 4, 1, CZ, CX + 4, 2, CZ + 2, {'barrel[facing=west]': 3, 'bookshelf': 1}).set(CX + 4, 1, CZ + 4, ICE).set(CX + 4, 2, CZ + 4, ICE).set(CX + 3, 1, CZ + 4, ICE)
    k.loot(CX + 4, 1, CZ + 3, 'west', kind='barrel').stand(CX - 1, 1, CZ - 3, 20, 'stoveplate')
    ice_lamp(k, CX + 1, 5, CZ + 1)
    ice_lamp(k, CX + 1, 6, CZ - 3)
    k.set(CX - 4, 1, CZ - 4, 'ochre_froglight[axis=y]').set(CX + 2, 4, CZ - 1, 'light[level=12]')
    k.set(CX - 4, 6, CZ + 4, 'ochre_froglight[axis=y]')
    # the store
    k.set(CX - 4, 9, CZ + 4, 'hay_block[axis=x]').set(CX - 4, 10, CZ + 4, 'barrel[facing=north]').set(CX - 3, 9, CZ + 4, 'barrel[facing=up]')
    k.crates(CX - 1, 9, CZ - 4, 5, ('barrel[facing=up]', 'composter[level=7]', 'barrel[facing=south]')).bed(CX + 1, 9, CZ + 4, 'east', 'gray').bed(CX + 1, 9, CZ + 2, 'east', 'brown').set(CX, 9, CZ + 3, 'barrel[facing=up]').set(CX, 10, CZ + 3, 'candle[candles=1,lit=true]')
    ice_lamp(k, CX, 13, CZ)
    k.set(CX - 4, 9, CZ - 3, 'ochre_froglight[axis=y]')
    # the count room, behind the dial
    k.desk(CX - 1, 17, CZ - 4, 'south', 3, 'spruce', ('candle[candles=2,lit=true]', 'white_carpet', 'white_carpet')).chair(CX, 17, CZ - 2, 'north', 'spruce_stairs')
    k.fill(CX + 4, 17, CZ + 3, CX + 4, 19, CZ + 4, 'bookshelf')
    for n in range(4):
        k.fill(CX + n * 2 - 2, 20, CZ + 5, CX + n * 2 - 2, 22, CZ + 5, CHALK)
    k.note(CX + 1, 17, CZ + 1, 'Fuel Book', 'Frostcoal leaves frost on the ash. Ashice does the other thing, we think. We only tried it once and Dell\'s glove is still in the pan.',
           'The old ledger said how many days of fuel were left. The new one says how many days of cold. It is the bigger number and it goes up every day. It is the only column that does.', facing='north')
    ice_lamp(k, CX, 21, CZ)
    # the works of the needle
    for x in range(CX - 4, CX + 2):
        for y in range(25, 32):
            r = math.hypot(x - CX + 1.5, y - 28)
            if r <= 3.2 and (r > 2.2 or abs(x - CX + 1.5) < 0.6 or abs(y - 28) < 0.6):
                k.set(x, y, CZ - 4, 'waxed_exposed_copper' if r > 2.2 else 'waxed_exposed_cut_copper')
    k.fill(CX - 1, 28, CZ - 3, CX - 1, 28, CZ + 5, 'iron_chain[axis=z]').set(CX, 25, CZ + 3, 'smithing_table').set(CX - 1, 25, CZ + 3, 'barrel[facing=up]').set(CX + 1, 25, CZ + 3, 'anvil[facing=east]')
    ice_lamp(k, CX + 1, 30, CZ)
    k.set(CX - 3, 25, CZ - 4, 'light[level=12]')

    # the yard
    for i, (x, y) in enumerate(((LX + 5, 1.6), (LX + 8.6, 1.6), (LX + 6.8, 4.6))):
        ice_log(k, (x, y, CZ + 13), (x, y, CZ + 20), 1.7)
    k.fill(LX - 4, 1, CZ + 14, LX - 4, 3, CZ + 14, 'spruce_fence').fill(LX - 4, 1, CZ + 17, LX - 4, 3, CZ + 17, 'spruce_fence')
    ice_log(k, (LX - 9, 4.6, CZ + 15.5), (LX + 1, 4.6, CZ + 15.5), 1.6)
    k.fill(LX - 7, 1, CZ + 14, LX - 7, 3, CZ + 14, 'spruce_fence').fill(LX - 7, 1, CZ + 17, LX - 7, 3, CZ + 17, 'spruce_fence')
    for x, z in ((LX - 8, CZ + 14), (LX - 6, CZ + 18), (LX - 2, CZ + 19)):
        k.set(x, 1, z, 'packed_ice').set(x + 1, 1, z, 'blue_ice') if x % 2 else k.set(x, 1, z, ICE)
    k.fill(LX - 5, 5, CZ + 12, LX - 5, 7, CZ + 19, 'iron_bars').set(LX - 5, 5, CZ + 12, 'stripped_oak_log[axis=y]').set(LX - 5, 6, CZ + 12, 'stripped_oak_log[axis=y]').set(LX - 5, 5, CZ + 19, 'stripped_oak_log[axis=y]').set(LX - 5, 6, CZ + 19, 'stripped_oak_log[axis=y]')
    k.fill(LX - 5, 7, CZ + 12, LX - 5, 7, CZ + 19, 'air')
    drift(k, RX - 2, CZ + 2, 6, 4, COAL, 1)
    drift(k, RX + 5, CZ - 7, 4, 2, COAL, 2)
    cart(k, RX - 10, 1, CZ + 12, 'west', 'spruce', ('coal_block', 'coal_block'), 'spruce_trapdoor')
    drift(k, CX + 13, CZ - 16, 7, 3, SNOW, 3, 0.7)
    drift(k, CX - 12, CZ - 17, 6, 3, SNOW, 4, 0.6)
    drift(k, CX - 9, CZ + 9, 4, 2, SNOW, 5)
    k.path([(CX, CZ + 24), (CX, CZ + 14), (CX, CZ + 6)], 3, TREAD, 0).path([(LX + 10, CZ + 9), (CX - 6, CZ + 13), (CX, CZ + 14)], 2, TREAD, 0).path([(CX, CZ + 14), (RX - 8, CZ + 9)], 2, TREAD, 0)
    k.ground(ASH, oval(CX, CZ + 1, 41, 23, 2.8), 5)
    finish(k)


# 4. The Stove Works

CAST = {'deepslate_tiles': 6, 'polished_deepslate': 2, 'cracked_deepslate_tiles': 1}
NICKEL = 'light_gray_concrete'
SAND = {'packed_mud': 5, 'brown_terracotta': 3, 'mud_bricks': 1}
SCORCH = {'gray_terracotta': 4, 'black_terracotta': 3, 'brown_terracotta': 1}


def iron_stove(k, x, z, out, n, w, h, d, leg, sill, dw, dh, fire='blue', opened=False, chimney=None):
    """A cast iron stove as big as asked for, its front plane at x, z. All of them are the same stove."""
    L = Local(k, x, z, out)
    hw, wall = w // 2, 1 if w < 13 else 2

    def body(a, b, grow=0):
        """Inside the outline, corners cut."""
        c = 0 if hw < 4 else 1 if hw < 8 else 2
        return abs(a) <= hw + grow and -grow <= b <= d - 1 + grow and (hw + grow - abs(a)) + min(b + grow, d - 1 + grow - b) >= c
    for y in range(leg + 1, h):
        plate = y in (leg + 1, h - 1)
        for a in range(-hw - 1, hw + 2):
            for b in range(-1, d + 1):
                if plate and w >= 9 and body(a, b, 1):
                    L.set(a, y, b, 'polished_blackstone' if y == h - 1 else 'polished_deepslate')
                elif body(a, b):
                    deep = min(hw - abs(a), b, d - 1 - b)
                    rib = deep == 0 and (abs(a) == hw and b % 3 == 1 or b == d - 1 and a % 3 == 0) and w >= 9
                    L.set(a, y, b, 'air' if deep >= wall and w >= 11 and not plate else 'polished_blackstone_bricks' if rib else CAST)
    if w >= 11:                                             # ribs that stand out, a belt round the waist and a rail on knobs
        belt = sill + dh + 1
        for y in range(leg + 2, h - 1):
            for b in range(1, d - 1):
                for s in (-1, 1):
                    if b % 4 == 1 or y == belt:
                        L.set(s * (hw + 1), y, b, 'waxed_exposed_copper' if y == belt else 'polished_blackstone_bricks')
            for a in range(-hw + 1, hw):
                if a % 4 == 0 or y == belt:
                    L.set(a, y, d, 'waxed_exposed_copper' if y == belt else 'polished_blackstone_bricks')
        for s in (-1, 1):
            for b in range(2, d - 2):
                L.set(s * (hw + 2), sill, b, 'iron_chain[axis=<b>]') if b % 4 != 1 else L.set(s * (hw + 2), sill, b, NICKEL)
    if w >= 9:                                              # the lid: rings, a rail and a knob
        for a in range(-hw, hw + 1):
            for b in range(0, d):
                if body(a, b) and not (abs(a) == hw or b in (0, d - 1)):
                    L.set(a, h, b, 'polished_blackstone_slab[type=bottom]')
        for q in (-hw // 2, hw // 2):
            for a in range(q - 3, q + 4):
                for b in range(d // 2 - 5, d // 2 + 2):
                    r = math.hypot(a - q, b - d // 2 + 1)
                    if r <= min(2.6, w / 7) and body(a, b, -1):
                        L.set(a, h, b, 'polished_blackstone' if r > min(1.6, w / 7 - 1) else 'waxed_exposed_copper')
        # The crest over the front, cast with a flame in it, and the scallops of the apron between the claws.
        crest = max(2, round(w * 0.24))
        for a in range(-round(hw * 0.75), round(hw * 0.75) + 1):
            t = abs(a) / (hw * 0.75 + 0.5)
            up = round(crest * (1 - t * t) ** 0.5 + (0.8 if t > 0.86 else 0))
            for y in range(h, h + up + 1):
                L.set(a, y, 0, 'waxed_exposed_copper' if y == h + up else 'polished_blackstone')
            tongue = round((crest - 1) * (1 - (abs(a) / max(1.0, w * 0.14)) ** 1.3)) if abs(a) < w * 0.14 else 0
            for y in range(h, h + tongue + 1):
                L.set(a, y, 0, TONGUE if fire == 'blue' else 'white_stained_glass' if fire == 'ice' else NICKEL)
        for s in (-1, 1):
            L.set(s * hw, h, 0, 'polished_blackstone_wall').set(s * hw, h + 1, 0, 'waxed_exposed_copper')
        for a in range(-hw + 2, hw - 1):
            t = abs(math.sin((a + hw - 2) / (2 * hw - 4) * math.pi * (2 if w < 15 else 4)))
            for y in range(leg, leg - round((1 - t) * leg * 0.3) - 1, -1):
                L.soft(a, y, 0, 'polished_blackstone_bricks' if t > 0.2 else 'waxed_exposed_copper') if t < 0.86 else None
    # Claws.
    for sa in (-1, 1):
        for b0, sb in ((1, -1), (d - 2, 1)):
            if leg < 2:
                L.set(sa * (hw - (1 if hw > 2 else 0)), 1, b0 if hw > 2 else (0 if sb < 0 else d - 1), 'polished_blackstone_brick_wall')
                continue
            for i in range(leg * 3 + 1):
                t = i / (leg * 3)
                px, pz = L.at(sa * (hw - 1.4 + 1.9 * math.sin(t * 2.6)), b0 + sb * 1.3 * math.sin(t * 2.6))
                k.ball(px, leg + 0.6 - (leg - 0.8) * t, pz, max(0.8, w * 0.085 * (1.15 - 0.6 * t)), 'polished_blackstone' if t < 0.8 else 'waxed_exposed_copper')
    # The fire door and what looks out of it.
    half = dw // 2
    glow = {'blue': FIRE, 'ice': ICE, 'out': 'cc:cinder_snow'}[fire]
    pane = {'blue': 'light_blue_stained_glass', 'ice': 'white_stained_glass', 'out': 'gray_stained_glass'}[fire]

    def leaf(a0, b, solid):
        for a in range(-half, half + 1):
            for j in range(dh):
                rim = abs(a) == half or j in (0, dh - 1)
                if dw < 5:
                    rim = False
                L.set(a0 + a, sill + j, b, 'polished_blackstone' if rim else pane if (a % 3 or dw < 5) and (dh < 6 or j % 3) else NICKEL)
                if solid and not rim:
                    L.set(a0 + a, sill + j, b + 1, glow)
                    if w >= 13:
                        L.set(a0 + a, sill + j, b + 2, CAST)
    if opened:
        for a in range(-half, half + 1):
            for j in range(dh):
                L.air(a, sill + j, 0, a, sill + j, wall)
        leaf(half + 2 + half, -1, False)
        for j in (1, dh - 2):
            L.set(half + 1, sill + j, -1, 'waxed_exposed_copper')
    else:
        leaf(0, 0, True)
    for a in range(-half - 1, half + 2):
        for j in (-1, dh):
            L.set(a, sill + j, 0, 'waxed_exposed_copper' if w >= 7 else 'polished_blackstone')
    for j in range(dh):
        for a in (-half - 1, half + 1):
            L.set(a, sill + j, 0, 'waxed_exposed_copper' if w >= 7 else CAST)
    if w >= 9:                                              # the ash door, a rail for towels and the number
        for a in range(-half + 1, half):
            for y in range(leg + 2, sill - 2):
                L.set(a, y, 0, 'iron_bars' if a % 2 else 'black_concrete').set(a, y, 1, 'black_concrete')
        if sill - 2 - leg > 2:
            L.set(0, sill - 3, -1, 'waxed_exposed_copper')
        up = 2 if w >= 15 else 1
        y0 = sill + dh + 2
        if y0 + 5 * up < h - 1:
            for u, v in pixels(str(n))[0]:
                for i in range(up):
                    for j in range(up):
                        L.set((1 - u) * up + i, y0 + (4 - v) * up + j, 0, NICKEL)
        for s in (-1, 1):
            for y in range(leg + 3, h - 3):
                if y % 2:
                    L.set(s * (hw - 1 - (hw > 7)), y, 0, 'polished_blackstone_bricks')
    # The pipe.
    r = max(0.6, w * 0.115)
    top = chimney or h + round(h * 0.7)
    px, pz = L.at(0, d - 2 - math.ceil(r))
    for y in range(h - 1, top + 1):
        hoop = y in (h, top) or (y - h) % 8 == 7
        for i in range(math.floor(-r - 1), math.ceil(r + 1) + 1):
            for j in range(math.floor(-r - 1), math.ceil(r + 1) + 1):
                q = math.hypot(i, j)
                if q <= r + (0.75 if hoop and w > 7 else 0):
                    k.set(px + i, y, pz + j, 'air' if q <= r - 1.05 else 'waxed_exposed_copper' if hoop else CAST)
    if fire == 'blue' and w < 19:
        flame(k, px, top + 1, pz, max(0.7, r), 2 + round(w * 0.5), (0.9, -0.5))
    elif fire == 'ice':
        for i in range(5):
            k.ball(px + i * 0.9, top + 1.5 + i * 2.1, pz - i * 0.4, 0.8 + 0.32 * i, {'white_stained_glass': 3, 'light_gray_stained_glass': 1})
    return L, (px, top, pz)


def stove_works(c):
    """Eight stoves round a casting floor, each the next size up, and the hole in the sand the ninth came out of."""
    k = Potter(c.build('coldfire_stove_works', (108, 74, 106), 'the casting floor. Every winter they poured the stove again, one size up. Eight of them still stand round the floor in order. Of the ninth there is only the mould, '
                       'pulled apart. The way down is behind it'), grain=(3.4, 2.6))
    C = 54

    # the floor: iron plates, and the runners the metal ran along, still bright
    def reach(x, z):
        return (abs(x - C) / 30) ** 3.2 + (abs(z - C) / 30) ** 3.2
    for x in range(C - 32, C + 33):
        for z in range(C - 32, C + 33):
            if reach(x, z) <= 1:
                r = math.hypot(x - C, z - C)
                a = math.degrees(math.atan2(z - C, x - C)) % 360
                k.set(x, 0, z, 'polished_blackstone' if r < 7 else 'waxed_exposed_copper' if r < 8 else ('black_concrete' if (int(r / 4) + int((a + 5) / 15)) % 2 else 'polished_deepslate') if r < 23 else 'polished_blackstone_bricks' if r < 24.3 else SOOT)
    spots = [(27, 71), (27, 57), (27, 42), (35, 27), (51, 27), (69, 27), (82, 40), (82, 66), (54, 82)]
    for x, z in spots:
        n = math.hypot(x - C, z - C)
        for i in range(16, round(n * 2)):
            t = i / 2 / n
            k.set(C + (x - C) * t, 0, C + (z - C) * t, GLASS)
    for a in range(0, 360, 2):
        k.set(C + 8 * math.cos(math.radians(a)), 0, C + 8 * math.sin(math.radians(a)), GLASS)
    for dx in (-3, 3):                                      # where it stands when it is at home
        for dz in (-3, 3):
            k.set(C + dx, 0, C + dz, 'coal_block')
    for u, v in pixels('9')[0]:
        k.set(C - 1 + u, 0, C - 2 + v, 'waxed_exposed_copper')

    # the eight, from a tent's to a town's
    iron_stove(k, 27, 71, 'east', 1, 5, 6, 4, 1, 3, 3, 2)
    iron_stove(k, 27, 57, 'east', 2, 7, 9, 5, 1, 4, 3, 3)
    iron_stove(k, 27, 42, 'east', 3, 9, 13, 7, 2, 5, 5, 3, 'ice')
    iron_stove(k, 35, 27, 'south', 4, 11, 17, 8, 2, 6, 5, 4)
    iron_stove(k, 51, 27, 'south', 5, 13, 21, 10, 3, 7, 7, 5)
    iron_stove(k, 69, 27, 'south', 6, 15, 26, 12, 3, 8, 7, 6, 'ice')
    S7, _ = iron_stove(k, 82, 40, 'west', 7, 19, 30, 15, 4, 11, 7, 6, 'out', True, 47)
    S8, (PX, PT, PZ) = iron_stove(k, 82, 66, 'west', 8, 23, 38, 18, 4, 11, 9, 7, 'out', True, 64)

    # the gallery in front of the last two, and the stairs up between them
    for z in range(31, 78):
        for x in range(79, 82):
            k.set(x, 10, z, 'polished_blackstone_slab[type=top]' if x > 79 else 'waxed_exposed_copper')
            k.air(x, 11, z, x, 13, z) if not k.get(x, 11, z) else None
        k.set(79, 11, z, 'iron_bars')
        if z % 6 == 1:
            k.line((81, 6, z), (79, 9, z), 'polished_blackstone')
    for x in range(79, 82):
        k.set(x, 11, 31, 'iron_bars').set(x, 11, 77, 'iron_bars')
    k.fill(82, 1, 50, 99, 9, 54, CAST).air(80, 1, 51, 88, 14, 54).fill(82, 1, 53, 86, 5, 54, SOOT).fill(79, 10, 51, 81, 10, 54, 'polished_blackstone_slab[type=top]').fill(79, 11, 51, 79, 11, 54, 'iron_bars').fill(89, 1, 51, 89, 12, 54, CAST)
    k.flight(82, 1, 51, 'east', 5, 2, 'polished_blackstone_brick_stairs', under=SOOT).fill(87, 1, 51, 88, 5, 54, SOOT).flight(86, 6, 54, 'west', 5, 2, 'polished_blackstone_brick_stairs', under=SOOT)
    k.air(82, 6, 51, 86, 9, 52).fill(82, 11, 52, 86, 11, 52, 'air')
    k.set(81, 11, 51, 'iron_bars').set(81, 11, 52, 'iron_bars').set(88, 6, 51, 'soul_lantern')

    # in the eighth: the firebox, the oven over it, the way up the pipe
    def lit(L, y, *spots):
        for a, b in spots:
            x, z = L.at(a, b)
            ice_lamp(k, x, y, z)

    def stairs(L, a, y, b, way, n):
        x, z = L.at(a, b)
        k.flight(x, y, z, L.words[way], n, 2, 'polished_blackstone_stairs')
    S8.fill(-9, 10, 2, 9, 10, 15, 'waxed_exposed_copper_grate').fill(-9, 6, 2, 9, 9, 15, 'air')
    for a in range(-9, 10):
        for b in range(2, 16):
            x, z = S8.at(a, b)
            if k.empty(x, 5, z):
                k.set(x, 5, z, 'black_concrete')
            if (a * 5 + b * 3) % 7 < 4 and abs(a) < 8 and 3 < b < 14:
                S8.set(a, 6, b, FIRE)
    S8.fill(-9, 20, 2, 9, 20, 15, 'polished_blackstone').fill(-9, 28, 2, 9, 28, 15, 'polished_blackstone')
    ember = {'blackstone': 4, 'coal_block': 1, 'black_concrete': 2, FIRE: 2}
    for a, b, y, a1, b1, y1 in ((-5, 11, 12, 8, 6, 12), (-2, 14, 12.6, 9, 12, 14.5), (1, 4.5, 12, 5, 13, 16)):      # what is left of the wood, still blue in the cracks
        x0, z0 = S8.at(a, b)
        x1, z1 = S8.at(a1, b1)
        pipe(k, [(x0, y, z0), (x1, y1, z1)], 1.5, ember)
    stairs(S8, -8, 11, 4, '<in>', 9)
    lit(S8, 17, (-3, 6), (3, 10), (-5, 13), (7, 4))
    for y in range(13, 18):                                 # panes of amber in the sides
        for b in (5, 6, 11, 12):
            for a in (-11, 11):
                if S8.k.get(*(lambda q: (q[0], y, q[1]))(S8.at(a, b))):
                    S8.set(a, y, b, GLASS).set(a - (1 if a > 0 else -1), y, b, 'air')
    # The oven. Three slices still stand in the rack. They slept beside it.
    for i, b in enumerate((5, 8, 11)):
        for a in range(8):
            for y in range(7):
                if (a in (0, 7) and y in (0, 6)) or y > 4 and a in (0, 7) and y == 6:
                    continue
                crust = a in (0, 7) or y in (0, 6)
                S8.set(1 + a, 21 + y, b, 'brown_terracotta' if crust else {'smooth_sandstone': 5, 'white_terracotta': 1})
        for a in (0, 9):
            S8.fill(a, 21, b, a, 25, b, NICKEL if a else 'iron_block')
    for b in range(4, 13):
        S8.set(0, 21, b, 'iron_block').set(9, 21, b, NICKEL)
    for b in (4, 6, 7, 9, 10, 12):
        S8.fill(1, 21, b, 8, 21, b, 'iron_chain[axis=<a>]') if b in (4, 12) else None
    for i, (b, colour) in enumerate(((4, 'gray'), (6, 'brown'), (8, 'light_gray'), (10, 'gray'))):
        S8.bed(-5, 21, b, '<left>', colour)
    S8.set(-3, 21, 5, 'barrel[facing=up]').set(-3, 22, 5, 'ochre_froglight[axis=y]').set(-2, 21, 13, 'spruce_stairs[facing=<in>]').set(-3, 21, 9, 'gray_carpet').set(-4, 21, 9, 'gray_carpet').set(-3, 21, 8, 'light_gray_carpet')
    lit(S8, 26, (-2, 3), (-3, 11), (4, 3))
    x, z = S8.at(8, 14)
    k.loot(x, 21, z, S8.out)
    x, z = S8.at(-1, 14)
    k.note(x, 21, z, 'Eight', 'Eight has room for eleven people. We know because of the second winter. We slept in the oven with the door open.',
           'It is the only oven I was ever cold in. Somebody made toast. It is still there. It is still toast.', facing=S8.out)
    # Up under the lid and up the pipe.
    stairs(S8, -8, 21, 13, '<out>', 8)
    lit(S8, 34, (4, 5), (-4, 9), (5, 12))
    for y in range(31, 34):
        S8.set(-11, y, 8, GLASS).set(11, y, 8, GLASS).set(-10, y, 8, 'air').set(10, y, 8, 'air')
    for a, b, n, block in ((7, 4, 2, OAK), (8, 5, 1, OAK), (6, 14, 1, 'barrel[facing=up]'), (7, 14, 2, 'barrel[facing=up]'), (-8, 14, 1, 'coal_block'), (-7, 14, 1, 'coal_block'), (-8, 13, 2, 'coal_block')):
        S8.fill(a, 29, b, a, 28 + n, b, block)
    S8.set(1, 29, 4, 'spruce_stairs[facing=<in>]').set(2, 29, 4, 'spruce_fence').set(2, 30, 4, 'spruce_pressure_plate')
    for i in range(-2, 3):
        for j in range(-2, 3):
            if math.hypot(i, j) <= 1.7:
                k.air(PX + i, 29, PZ + j, PX + i, PT, PZ + j)
    k.ladder(PX + 1, PZ, 29, PT - 2, 'west')
    for i, j in ((0, 0), (0, -1), (0, 1), (-1, 0)):
        k.set(PX + i, PT - 3, PZ + j, 'waxed_exposed_copper')
    # in the seventh: the pattern shop. A stove is made of wood before it is made of sand and of sand before it is made of iron
    S7.fill(-7, 10, 2, 7, 10, 12, 'polished_blackstone')
    S7.fill(-7, 11, 12, -4, 14, 12, {'bookshelf': 3, 'barrel[facing=<out>]': 2}).fill(1, 11, 12, 7, 11, 12, 'spruce_slab[type=top]')
    for i, h_ in enumerate((1, 2, 3, 4)):                   # one size up each time
        S7.fill(1 + i * 2, 12, 12, 1 + i * 2, 11 + h_, 12, 'stripped_spruce_wood[axis=y]').set(1 + i * 2, 12 + h_, 12, 'spruce_fence')
    S7.set(-6, 11, 3, 'crafting_table').set(-7, 11, 3, 'barrel[facing=up]').set(-7, 11, 4, 'barrel[facing=up]').set(-7, 12, 4, 'ochre_froglight[axis=y]').set(6, 11, 3, 'cartography_table').set(7, 11, 3, 'barrel[facing=up]')
    for a in range(-6, -1):                                 # the bench with a leg on it, half cut
        S7.set(a, 11, 8, 'spruce_slab[type=top]')
    for a in (-6, -2):
        S7.set(a, 11, 8, DEAL)
    S7.set(-5, 12, 8, 'stripped_oak_wood[axis=<a>]').set(-4, 12, 8, 'stripped_oak_wood[axis=<a>]').set(-3, 12, 8, 'oak_stairs[facing=<left>]').set(-6, 12, 8, 'oak_stairs[facing=<right>,half=top]')
    for a, b in ((-5, 7), (-3, 9), (-4, 7), (-2, 9), (1, 6)):
        S7.soft(a, 11, b, 'yellow_carpet' if (a + b) % 2 else 'white_carpet')
    # What hangs from the lid: a leg, a door and a ring, all of wood and all of them bigger than the last.
    for i in range(9):
        S7.fill(5 + round(1.4 * math.sin(i * 0.5)), 16 + i, 6, 6 + round(1.4 * math.sin(i * 0.5)), 16 + i, 7, 'stripped_oak_wood[axis=y]')
    for a in range(-6, 0):
        for y in range(17, 25):
            S7.set(a, y, 5, 'stripped_spruce_wood[axis=<a>]' if a in (-6, -1) or y in (17, 24) else 'spruce_trapdoor[facing=<out>,half=bottom,open=true]' if (a + y) % 5 == 9 else 'spruce_planks')
    for a, y, b in ((5, 25, 6), (-6, 25, 5), (-1, 25, 5)):
        S7.fill(a, y, b, a, 28, b, 'iron_chain[axis=y]')
    lit(S7, 18, (0, 8), (-5, 9), (3, 4), (3, 10))
    x, z = S7.at(7, 8)
    k.loot(x, 11, z, S7.left, kind='barrel')
    x, z = S7.at(2, 7)
    k.stand(x, 11, z, 100, 'stoveplate')
    x, z = S7.at(-1, 8)
    k.note(x, 11, z, 'Pattern Book', 'One was for a tent. Two was for a hut. Every winter we asked for the next size up. Nobody ever asked if it was the stove.',
           'Nine has no size in the book. Where the size goes it says: the rest of the iron.', facing=S7.out)

    # the mould of the ninth. Two halves, drawn apart, and what is between them is the shape of it
    MZ, HALF, GAP = 82, 13, 7

    def nine(u, y, v):
        """Was the iron here? u from its middle, v from its front."""
        u = abs(u)
        if y < 5:
            return any(math.hypot(u - 9 - 1.2 * math.sin((5 - y) * 0.7), v - q) < 1.9 - 0.12 * (5 - y) for q in (2.5, 12.5))
        if y <= 6 or 27 <= y <= 28:
            return u <= 11.4 and -0.6 <= v <= 15.4
        if y < 27:
            return u <= 10.4 and 0.4 <= v <= 14.6 and (10.4 - u) + min(v, 15 - v) > 1.6
        return y <= 34 and math.hypot(u, v - 11) <= 2.6
    for s in (-1, 1):
        for q in range(0, HALF + 3):                        # q goes out from the parting
            x = C + s * (GAP + q)
            for z in range(MZ, MZ + 21):
                for y in range(0, 33):
                    v = z - MZ - 3
                    if q > HALF or y > 31:
                        continue
                    if nine(q, y, v) and y:
                        k.set(x, y, z, 'air')
                        continue
                    if y == 0:
                        k.set(x, 0, z, 'polished_blackstone_bricks')
                        continue
                    touch = any(nine(q + a, y + b, v + e) for a, b, e in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
                    edge = q == HALF or z in (MZ, MZ + 20) or y == 31
                    frame = edge and (y in (1, 2, 11, 21, 30, 31) or q in (0, HALF) and z in (MZ, MZ + 20) or q == HALF and (z - MZ) % 5 == 0 or z in (MZ, MZ + 20) and q % 5 == 3)
                    # The front keeps the print of its door, read from the back.
                    if z == MZ + 2 and 9 <= y <= 17 and q < 7:
                        touch = True
                        if y in (9, 17) or q == 6 or q % 3 == 2:
                            k.set(x, y, z, 'waxed_exposed_copper' if y in (9, 17) or q == 6 else 'black_concrete')
                            continue
                    k.set(x, y, z, IRON if frame else SCORCH if touch else SAND)
        for q in range(0, HALF + 1):                        # the frame of the flask stands out from the sand
            x = C + s * (GAP + q)
            for y in range(1, 32):
                if q % 5 == 3 or y in (2, 11, 21, 30):
                    k.set(x, y, MZ + 21, IRON).set(x, y, MZ - 1, IRON) if y != 2 else k.set(x, y, MZ + 21, IRON)
        for z in range(MZ, MZ + 21):
            for y in range(1, 32):
                if (z - MZ) % 5 == 0 or y in (2, 11, 21, 30):
                    k.set(C + s * (GAP + HALF + 1), y, z, IRON)
        for y in (6, 16, 26):                               # clamps, swung open
            x = C + s * GAP
            k.fill(x, y, MZ - 2, x + s * 3, y, MZ - 2, 'waxed_exposed_copper').set(x + s * 3, y, MZ - 1, 'waxed_exposed_copper').set(x, y, MZ - 1, 'waxed_exposed_copper').fill(x, y - 1, MZ - 2, x, y + 1, MZ - 2, 'waxed_exposed_copper')
        k.set(C + s * (GAP - 1), 1, MZ + 1, 'polished_blackstone_wall').set(C + s * (GAP - 1), 2, MZ + 1, 'soul_lantern')
        hung(k, C + s * (GAP + 5), 20, MZ + 9)
        for q in range(6):
            k.set(C + s * (GAP + 2 + q), 1, MZ + 15, 'soul_lantern') if q == 3 else None
        # The nine on the back wall, seen from inside out.
    for x in range(C - GAP, C + GAP + 1):
        for z in range(MZ - 1, MZ + 21):
            k.set(x, 0, z, 'polished_blackstone_bricks' if abs(x - C) > 3 else 'black_concrete')
        for y in range(1, 17):                              # the draw plate behind the gap
            k.set(x, y, MZ + 20, IRON if abs(x - C) in (0, GAP) or y in (1, 8, 16) else CAST).set(x, 17, MZ + 20, 'polished_blackstone_slab[type=bottom]')
    for x in range(C - GAP, C + GAP + 1):
        for y in range(1, 17):
            if x % 5 == 4 or y in (2, 11):
                k.set(x, y, MZ + 21, IRON)
    k.lair((C, 1, C), (C, 1, MZ + 15))

    # the crane, the ladle and the pour that stopped
    TX, TZ = 6, 92
    for y in range(0, 42):
        for dx in (-2, 2):
            for dz in (-2, 2):
                k.set(TX + dx, y, TZ + dz, IRON)
        for i in range(-1, 2):
            for p, q in ((i, -2), (i, 2), (-2, i), (2, i)):
                k.set(TX + p, y, TZ + q, IRON if y % 7 == 0 else 'waxed_exposed_copper' if y % 7 == 1 and i == 0 else 'iron_bars')
    k.fill(TX - 3, 0, TZ - 3, TX + 3, 1, TZ + 3, 'polished_blackstone_bricks')
    for x in range(TX - 5, TX + 17):                        # the jib
        t = abs(x - TX)
        for z in (TZ - 1, TZ + 1):
            k.set(x, 42, z, IRON).set(x, 45 - (t // 9 if x > TX else t // 5), z, IRON)
            if x % 3 == 0:
                k.fill(x, 43, z, x, 44 - (t // 9 if x > TX else t // 5), z, 'polished_blackstone_wall')
        k.set(x, 42, TZ, 'polished_blackstone_slab[type=top]')
    k.fill(TX - 5, 38, TZ - 2, TX - 3, 41, TZ + 2, SOOT)
    k.line((TX, 52, TZ), (TX + 15, 45, TZ), 'polished_blackstone').line((TX, 52, TZ), (TX - 5, 45, TZ), 'polished_blackstone').fill(TX, 42, TZ, TX, 52, TZ, IRON).set(TX, 53, TZ, 'soul_lantern')
    k.ladder(TX + 1, TZ, 2, 41, 'west', IRON).air(TX + 1, 42, TZ, TX + 1, 44, TZ).set(TX + 1, 42, TZ, 'ladder[facing=west]')
    AX, AY = TX + 12, 31                                    # the ladle, tipped
    tip = math.radians(38)
    for x in range(AX - 9, AX + 10):
        for y in range(AY - 9, AY + 10):
            for z in range(TZ - 7, TZ + 8):
                u, v = (x - AX) * math.cos(tip) + (y - AY) * math.sin(tip), -(x - AX) * math.sin(tip) + (y - AY) * math.cos(tip)
                if -5 <= v <= 5:
                    r = math.hypot(u, z - TZ)
                    big = 4.6 + 0.12 * (v + 5)
                    if r <= big:
                        if r > big - 1.2 or v < -3.6:
                            k.set(x, y, z, 'waxed_exposed_copper' if abs(v - 4.4) < 0.7 or abs(v + 1.5) < 0.6 else CAST)
                        elif y < AY + 1.5 + 0.0 * x:
                            k.set(x, y, z, GLASS)
    for z in (TZ - 6, TZ + 6):
        k.line((AX, AY, z), (AX, 40, TZ + (1 if z > TZ else -1)), 'polished_blackstone').set(AX, AY, z, 'waxed_exposed_copper')
    k.fill(AX, 40, TZ - 1, AX, 41, TZ + 1, 'waxed_exposed_copper')
    pour = [(AX + 5.0, AY + 0.6, TZ), (AX + 6.6, AY - 1.2, TZ), (AX + 7.4, AY - 6, TZ), (AX + 7.8, AY - 13, TZ), (AX + 7.9, AY - 17.6, TZ)]
    marks = smooth(pour, 14)
    for i, (x, y, z) in enumerate(marks):
        t = i / (len(marks) - 1)
        k.ball(x, y, z, 1.75 - 0.75 * t + (0.7 if t > 0.96 else 0), GLASS if (i // 5) % 4 else 'orange_stained_glass')
    # A coat, hung on the end of it.
    ex, ey = round(AX + 8), round(AY - 18)
    picture(k, ex - 3, ey - 6, TZ, ['..aba..', '.aabaa.', 'aaabaaa', 'a.aba.a', 'a.aba.a', '..a.a..'], {'a': 'gray_wool', 'b': 'black_wool'})
    # The tenth: a mould with the lid off, and nothing in it.
    k.fill(ex - 6, 1, TZ - 5, ex + 5, 4, TZ + 5, SAND).ring(ex - 6, 1, TZ - 5, ex + 5, 4, TZ + 5, SAND).ring(ex - 6, 1, TZ - 5, ex + 5, 1, TZ + 5, IRON).ring(ex - 6, 4, TZ - 5, ex + 5, 4, TZ + 5, IRON)
    for x in (ex - 6, ex + 5):
        for z in (TZ - 5, TZ + 5):
            k.fill(x, 1, z, x, 5, z, IRON)
    k.air(ex - 4, 2, TZ - 3, ex + 3, 4, TZ + 3).fill(ex - 4, 2, TZ - 3, ex + 3, 2, TZ + 3, SCORCH)
    k.fill(ex + 3, 2, TZ + 1, ex + 3, 3, TZ + 3, SAND).fill(ex + 2, 2, TZ + 1, ex + 2, 2, TZ + 3, SAND).fill(ex + 6, 1, TZ + 1, ex + 6, 3, TZ + 3, 'mud_brick_stairs[facing=west]').fill(ex + 6, 1, TZ + 1, ex + 6, 2, TZ + 3, SAND).fill(ex + 7, 1, TZ + 1, ex + 7, 1, TZ + 3, SAND).fill(ex + 7, 2, TZ + 1, ex + 7, 2, TZ + 3, 'mud_brick_stairs[facing=west]').fill(ex + 8, 1, TZ + 1, ex + 8, 1, TZ + 3, 'mud_brick_stairs[facing=west]')
    k.note(ex - 3, 1, TZ - 8, 'Ten', 'We went to pour ten to take the place of nine. It stopped half way down. You can hang a coat on it. Pim did.',
           'The chief came to look at it. He looked for a long time and then he moved the coat up a bit so it would hang straight.', facing='north')

    # the furnaces the iron came from
    for fx, fz, r, high in ((16, 17, 6.4, 46), (91, 16, 5.6, 40)):
        for y in range(0, high + 1):
            band = y % 9 == 8 or y == high
            wide = r + (1.2 if y < 3 else 0.6 if band else 0) - (0.9 if y > high * 0.62 else 0)
            k.disc(fx, y, fz, wide, 'waxed_exposed_copper' if band else 'polished_blackstone_bricks' if y < 3 else SOOT, inner=wide - 1.7)
        k.disc(fx, 1, fz, r - 1.6, 'black_concrete')
        for a in range(0, 360, 45):
            q = math.radians(a)
            for y in (5, 6):
                k.set(fx + r * math.cos(q), y, fz + r * math.sin(q), FIRE if y == 5 else 'waxed_exposed_copper')
        flame(k, fx, high, fz, r - 2.2, 14, (2.5, -1.5))
        s = 1 if fx < C else -1
        k.fill(fx - 1, 1, fz + round(r) - 1, fx + 1, 3, fz + round(r) + 1, 'polished_blackstone').set(fx, 1, fz + round(r) + 1, GLASS).set(fx, 2, fz + round(r) + 1, 'air')
        for i in range(5):                                  # its spout, dry
            k.set(fx + s * i, 1, fz + round(r) + 2 + i, 'polished_blackstone_slab[type=bottom]')

    # what a foundry has lying about: flasks, sand, sows and a cart
    def flask(x, z, w, d, n):
        for i in range(n):
            y = 1 + i * 2
            k.fill(x, y, z, x + w, y + 1, z + d, SAND).ring(x, y, z, x + w, y, z + d, IRON if i % 2 else 'waxed_exposed_copper')
            for a, b in ((0, 0), (w, 0), (0, d), (w, d)):
                k.fill(x + a, y, z + b, x + a, y + 1, z + b, IRON)
    flask(17, 62, 5, 5, 3)
    flask(12, 70, 6, 4, 2)
    flask(18, 47, 4, 4, 2)
    flask(40, 10, 6, 5, 2)
    flask(58, 12, 4, 4, 3)
    drift(k, 14, 54, 7, 5, SAND, 1)
    drift(k, 60, 6, 8, 4, SAND, 2, 0.6)
    drift(k, 97, 30, 6, 4, 'blackstone', 3)
    drift(k, 30, 101, 9, 3, SNOW, 4, 0.5)
    drift(k, 84, 92, 7, 4, SNOW, 5)
    drift(k, 90, 84, 6, 3, SNOW, 6)
    drift(k, 24, 13, 6, 3, SNOW, 7)
    drift(k, 6, 36, 5, 4, SNOW, 8)
    for j in range(3):                                      # sows of pig iron
        for i in range(4 - j):
            k.fill(16 + i * 2 + j, 1 + j, 34, 16 + i * 2 + j, 1 + j, 38, 'iron_block' if (i + j) % 3 else NICKEL)
    cart(k, 22, 1, 51, 'west', 'dark_oak', ('coal_block', ICE), 'dark_oak_trapdoor')
    k.note(C - 5, 1, MZ - 3, 'Stove Nine', 'Stove Nine was told to keep the camp warm. In the first winter it went out. In the second winter it went blue.',
           'It has not shut its door since. It has not stopped trying either. Every cold thing in the camp is the best it can do.',
           'It walked home from the gallery in the night. It stands in its own mould with the halves round it. I think it wants to be put back.', facing='north')
    k.path([(2, 50), (14, 49), (24, 50)], 4, TREAD, 0).path([(31, 104), (32, 92), (30, 80)], 2, TREAD, 0).path([(80, 4), (78, 16), (79, 28)], 3, TREAD, 0)

    snowed(k, (C - 24, 20, MZ - 3, C + 24, 40, MZ + 23), 0.62, 5)
    for box, much in (((75, 12, 28, 107, 40, 80), 0.5), ((20, 5, 16, 82, 30, 62), 0.45), ((20, 5, 50, 36, 12, 80), 0.6), ((8, 2, 4, 66, 9, 24), 0.6), ((8, 2, 44, 24, 9, 78), 0.6), ((0, 36, 86, 26, 54, 98), 0.7)):
        snowed(k, box, much, 9)

    def yard(x, z):
        return ((abs(x - C) / 53.5) ** 3.4 + (abs(z - 53) / 52.5) ** 3.4) ** (1 / 3.4) + 0.05 * math.sin(x * 0.35) * math.cos(z * 0.41)
    k.ground(ASH, yard, 6)
    finish(k)


# 5. The Last Matchbook

CARD = {'smooth_sandstone': 6, 'white_terracotta': 1, 'cut_sandstone': 1}
RED = {'red_terracotta': 30, 'terracotta': 1}
PAPER = {'stripped_birch_wood[axis=y]': 5, 'birch_planks': 2}


def matchbook(c):
    """A matchbook somebody stood on its end. Nineteen went the way fires go here. One is left, in a room of glass."""
    k = Potter(c.build('coldfire_matchbook', (64, 54, 52), 'there were twenty and they burned cold, all of them so far. One is left. The crew built a glass room round its head and took turns to sit with it so that nobody would get cold '
                       'enough to strike it'), grain=(2.4, 2.0))
    X0, X1, TOP = 11, 52, 47

    def back(y):
        return 15 - max(0.0, y - 9) * 0.19

    # the cover, printed outside, plain inside, with one corner burnt away
    print_ = {}
    for text, up, scale, left in (('20', 41, 3, 4), ('FIRES', 23, 2, 2)):
        for u, v in pixels(text)[0]:
            for i in range(scale):
                for j in range(scale):
                    print_[X1 - left - u * scale - i, up - v * scale - j] = 'white_terracotta'
    for i in range(27):                                     # struck out by hand, with what is true written beside it
        for j in range(2):
            print_[X1 - 2 - i, 26 + round(i * 0.56) + j] = 'white_concrete'
    for u, v in pixels('1')[0]:
        for i in range(3):
            for j in range(3):
                print_[X1 - 29 - u * 3 - i - (v < 2), 41 - v * 3 - j] = 'white_concrete'
    inner = {}
    for u, v in pixels('KEEP DRY')[0]:
        inner[X0 + 8 + u, TOP - 3 - v] = 'gray_terracotta'
    for y in range(0, TOP + 1):
        z = round(back(y))
        for x in range(X0, X1 + 1):
            burn = math.hypot((x - X0) * 0.9, TOP + 1 - y) - 11 - 1.6 * math.sin(x * 0.9) - 1.2 * math.cos(y * 1.1)
            if burn < 0 or (x in (X0, X1) and y == TOP):
                continue
            char = 'black_concrete' if burn < 1.6 else 'gray_terracotta' if burn < 2.6 else None
            edge = min(x - X0, X1 - x, TOP - y, y - 1)
            k.set(x, y, z, FIRE if burn < 0.7 and (x + y) % 3 else char or print_.get((x, y)) or ('white_terracotta' if edge == 2 and y > 10 else RED))
            k.set(x, y, z + 1, char or inner.get((x, y)) or CARD)
    # the fold at the foot, the flap in front with its strip and the staple
    for x in range(X0, X1 + 1):
        for z in range(15, 30):
            k.set(x, 0, z, RED if x in (X0, X1) else CARD)
        for y in range(0, 10):
            hole = ((x - 23.5) / 3.6) ** 2 + ((y - 1.5) / 4.6) ** 2 + 0.16 * math.sin(x * 2.1 + y)
            notch = y > 9 - (1.6 if 33 < x < 37 else 0)
            if hole < 1 or notch:
                k.set(x, y, 29, 'air').set(x, y, 28, 'air')
                continue
            strip = 2 <= y <= 6 and X0 < x < X1
            scratch = strip and (x * 2 + y * 3) % 17 < 2 or strip and (x - y * 4) % 29 == 0
            k.set(x, y, 29, 'black_concrete' if hole < 1.35 else {'smooth_basalt': 2, 'light_gray_terracotta': 1} if scratch else {'brown_terracotta': 4, 'gray_terracotta': 3, 'brown_concrete_powder': 2} if strip else RED)
            k.set(x, y, 28, 'black_concrete' if hole < 1.35 else CARD)
    for x in range(28, 37):
        k.set(x, 8, 30, 'iron_block')
    k.set(28, 7, 30, 'iron_block').set(36, 7, 30, 'iron_block')

    # the deck the matches come up through
    for x in range(X0, X1 + 1):
        for z in range(17, 28):
            k.set(x, 8, z, DEAL if z in (20, 24) or x % 4 != 1 else CHAR + '[axis=z]')
    # the matches: twenty stubs, eleven of them still standing, one of them whole
    def match(x, z, high, dx=0.0, dz=0.0, char=0.45, torn=False, head=1.8, start=0.55):
        pts = [(x + 0.5, 1, z + 0.5), (x + 0.5, high * start, z + 0.5), (x + 0.5 + dx * 0.22, high * (start + 0.2), z + 0.5 + dz * 0.22), (x + 0.5 + dx, high, z + 0.5 + dz)]
        line = [(x + 0.5, y, z + 0.5) for y in range(1, int(high * start))] + smooth(pts[1:], 26)
        for i, (px, py, pz) in enumerate(line):
            t = (py - 1) / max(1, high - 1)
            what = PAPER if torn or t < char - 0.06 else 'brown_terracotta' if t < char else CHAR + '[axis=y]' if t < char + 0.12 else {'black_concrete': 5, 'coal_block': 1, 'black_wool': 1, 'gray_terracotta': 1}
            w = 0.5 if torn or t < char + 0.2 else 0.62
            for bx in range(round(px - w), round(px + w) + 1):
                for bz in range(round(pz - w), round(pz + w) + 1):
                    if torn and py > high - 2 and (bx * 3 + bz * 5 + round(py)) % 4 == 0:
                        continue
                    k.set(bx, round(py), bz, what)
        if not torn:
            px, py, pz = line[-1]
            k.ball(px, py + head * 0.4, pz, head, {'black_concrete': 5, 'coal_block': 1, 'black_wool': 2, FIRE: 1}, squash=0.8)
        return line
    rows_ = {18: [(30, -4, -1), 11, (33, 1, -4), 12, (28, 3, -2), (36, -2, -4), 10, (31, -3, -3), None, (24, 4, -1)],
             25: [(26, -4, 2), 0, 11, (22, 1, 6), 12, (29, 2, 4), (33, -2, 3), 11, (26, 2, 6), (30, 4, 2)]}
    for z, states in rows_.items():
        for i, st in enumerate(states):
            x = 14 + 4 * i
            if isinstance(st, tuple):
                match(x, z, st[0], st[1], st[2], 0.3 + 0.05 * (i % 4))
            elif st:
                match(x, z, st, torn=True, start=0.9)
    # The bent one. It went furthest out before it gave up and it is still at it.
    bent = smooth([(18.5, 1, 26), (18.5, 12, 26), (18.5, 18, 28), (18.5, 19.6, 33), (18.5, 19.4, 39), (18.5, 18.6, 43.5)], 60)
    for i, (x, y, z) in enumerate(bent):
        t = i / len(bent)
        k.ball(x, y, z, 1.45 if t > 0.3 else 1.05, PAPER if t < 0.2 else CHAR + '[axis=y]' if t < 0.3 else {'black_concrete': 5, 'coal_block': 1, 'black_wool': 1, 'gray_terracotta': 1})
    k.ball(18.5, 18.8, 45, 2.6, {'black_concrete': 4, 'coal_block': 1, 'black_wool': 2, FIRE: 2})
    flame(k, 18, 21, 46, 2.3, 9, (1.5, 1.5))

    # the last one, and the room round its head
    LX, LZ, FL = 46, 18, 34
    for y in range(1, 38):
        for x in (LX, LX + 1):
            for z in (LZ, LZ + 1):
                k.set(x, y, z, PAPER)
    for y in range(37, 44):
        r = (2.2, 2.7, 3.0, 3.0, 2.7, 2.2, 1.2)[y - 37]
        k.disc(LX + 0.5, y, LZ + 0.5, r, {'red_concrete': 5, 'red_terracotta': 2, 'red_concrete_powder': 1})
    k.set(LX - 1, 42, LZ + 2, 'pink_concrete').set(LX, 42, LZ + 2, 'pink_concrete').set(LX - 1, 41, LZ + 3, 'pink_concrete')
    for x in range(LX - 7, LX + 9):
        for z in range(LZ - 7, LZ + 9):
            r = math.hypot(x - LX - 0.5, z - LZ - 0.5)
            stick = x in (LX, LX + 1) and z in (LZ, LZ + 1)
            if r <= 6.4 and not stick:
                k.set(x, FL, z, 'waxed_exposed_copper' if r > 5.5 else {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1})
                k.set(x, FL - 1, z, 'spruce_slab[type=top]') if 4.4 < r <= 5.6 else None
            if 5.4 < r <= 6.4:
                a = math.degrees(math.atan2(z - LZ - 0.5, x - LX - 0.5)) % 45
                post = a < 7 or a > 38
                door = x < LX - 1 and LZ + 3 <= z <= LZ + 6
                for y in range(FL + 1, FL + 11):
                    if door and y < FL + 5:
                        continue
                    k.set(x, y, z, 'waxed_exposed_copper' if y in (FL + 1, FL + 10) or post and y > FL + 1 and (y - FL) % 5 == 0 else CHAR + '[axis=y]' if post else 'glass')
            for i, rr in enumerate((7.2, 6.0, 4.6, 3.2, 1.8, 0.9)):
                if r <= rr and (r > rr - 2.4):
                    k.set(x, FL + 11 + i, z, 'waxed_oxidized_cut_copper' if i else 'waxed_exposed_copper')
    k.fill(LX, FL + 16, LZ, LX, FL + 18, LZ, 'lightning_rod[facing=up]')
    for x, z in ((LX - 3, LZ - 3), (LX + 4, LZ - 3), (LX + 4, LZ + 4)):
        ice_lamp(k, x, FL + 7, z)
    k.set(LX + 4, FL + 1, LZ + 1, 'spruce_stairs[facing=east]').set(LX + 4, FL + 1, LZ + 2, 'barrel[facing=up]').set(LX + 4, FL + 2, LZ + 2, 'candle[candles=2,lit=true]')      # whose turn it is
    k.loot(LX, FL + 1, LZ - 3, 'south')
    k.note(LX + 3, FL + 1, LZ + 4, 'Twenty', 'If it burns warm we go home. If it burns cold then it was never the matches.', 'As long as nobody strikes it we do not know. I think that is why nobody does.', facing='west')

    # the ways up, in the lane between the two rows
    P = 'spruce_planks'
    k.flight(37, 1, 23, 'east', 8, 2, 'spruce_stairs', under=OAK)
    k.flight(45, 9, 21, 'west', 13, 2, 'spruce_stairs')     # up to the lane at 21
    for x in range(12, 33):
        for z in range(20, 25):
            if x > 25 and z > 22 and x > 28:
                continue
            k.set(x, 21, z, 'spruce_slab[type=top]' if (x + z) % 5 else P)
    k.flight(29, 22, 23, 'east', 13, 2, 'spruce_stairs')    # and on to the glass
    for x in range(42, 45):
        for z in (22, 23, 24):
            if math.hypot(x - LX - 0.5, z - LZ - 0.5) > 6.4:
                k.set(x, FL, z, P)
    for x in (32, 36, 40):                                  # trestles
        for z in (23, 24):
            top = 22 + x - 29 - 1
            k.fill(x, 9, z, x, top - 1, z, CHAR + '[axis=y]') if z == 24 else None
        k.fill(x, 9, 20, x, 9 + 45 - x - 2, 20, CHAR + '[axis=y]')
    for x in (12, 16, 20, 24, 28):
        for z in (20, 24):
            k.fill(x, 9, z, x, 20, z, CHAR + '[axis=y]')
    for i in range(12):                                     # rails, on the open side of each flight
        k.set(44 - i, 10 + i, 22, 'spruce_fence').soft(44 - i, 11 + i, 22, 'spruce_fence')
        k.set(30 + i, 23 + i, 22, 'spruce_fence').soft(30 + i, 24 + i, 22, 'spruce_fence')
    for x in range(12, 29):
        if not 16 <= x <= 20:
            k.set(x, 22, 25, 'spruce_fence') if k.empty(x, 22, 25) and k.get(x, 21, 25) else None
    k.rail([(12, 20), (31, 20)], 22, 'spruce_fence').rail([(12, 20), (12, 24)], 22, 'spruce_fence').rail([(12, 24), (16, 24)], 22, 'spruce_fence').rail([(21, 24), (28, 24)], 22, 'spruce_fence')
    k.air(32, 22, 20, 32, 24, 21)
    # Out along the bent one.
    for z in range(25, 42):
        for x in range(17, 20 + (z < 27)):
            k.set(x, 21, z, 'spruce_slab[type=top]' if z % 4 else P)
            k.air(x, 22, z, x, 25, z)
        for x in (16, 21 if z < 27 else 20):
            k.set(x, 21, z, 'spruce_slab[type=top]') if z % 3 == 0 else None
            k.set(x, 22, z, 'spruce_fence') if z % 3 == 0 else None
        k.soft(16, 22, z, 'iron_chain[axis=z]').soft(20 if z > 26 else 21, 22, z, 'iron_chain[axis=z]')
    k.fill(16, 21, 40, 20, 21, 42, P).rail([(16, 40), (16, 42), (20, 42), (20, 40)], 22, 'spruce_fence').set(16, 23, 42, 'soul_lantern').set(20, 23, 42, 'soul_lantern')
    k.set(18, 22, 41, 'spruce_stairs[facing=south]').air(17, 22, 40, 19, 24, 40)
    k.note(19, 22, 41, 'Out Here', 'You can see every fire in the camp from here. There are six. They are all out.', 'I know they are lit. I am telling you what it feels like.', facing='north')

    # the hall between the matches' feet, where the watch lives
    k.air(12, 1, 20, 36, 7, 22)
    for z in range(17, 28):                                 # the ends of the fold, boarded up
        for y in range(1, 8):
            for x in (X0, X1):
                door = 20 <= z <= 21 and y < 3 and x == X1
                k.set(x, y, z, 'air' if door else OAK if (z % 4 == 1) else DEAL)
    k.door(X1, 1, 20, 'east', 'spruce_door', 'left', False).door(X1, 1, 21, 'east', 'spruce_door', 'right', False)
    k.set(X1 + 1, 0, 20, SOOT).set(X1 + 1, 0, 21, SOOT)
    for x, z in ((14, 21), (22, 21), (30, 21), (38, 21), (46, 23), (34, 24), (26, 24)):
        ice_lamp(k, x, 5, z)
    k.bed(13, 1, 21, 'west', 'gray').bed(13, 1, 23, 'west', 'brown').set(12, 1, 22, 'barrel[facing=up]').set(12, 2, 22, 'candle[candles=3,lit=true]')
    for x in (29, 30, 31):
        k.set(x, 1, 22, 'spruce_slab[type=top]')
    k.set(29, 2, 22, 'candle[candles=1,lit=true]').set(28, 1, 22, 'spruce_stairs[facing=west]').set(32, 1, 22, 'spruce_stairs[facing=east]')
    # The other nineteen, laid out in the order they were struck.
    k.fill(28, 1, 17, 35, 1, 17, 'spruce_slab[type=top]').fill(28, 3, 17, 35, 3, 17, 'spruce_slab[type=top]')
    for i in range(8):
        k.soft(28 + i, 2, 17, 'black_candle[candles=%d]' % (3 if i < 3 else 2))
        k.soft(28 + i, 4, 17, 'black_candle[candles=%d]' % (3 if i < 3 else 2))
    k.set(33, 1, 27, 'barrel[facing=north]').set(34, 1, 27, 'barrel[facing=up]').set(33, 2, 27, 'barrel[facing=north]')
    k.loot(37, 1, 17, 'south', kind='barrel')
    k.note(26, 1, 24, 'Matches', 'There were twenty. We lit the stove with the first one. Then we lit it with the next eighteen.', 'It was lit the whole time. It is hard to tell by hand.', facing='south')
    k.note(33, 1, 21, 'The Watch', 'One is left. Somebody sits with it day and night so that nobody gets cold enough to use it.', 'We take turns. I am cold enough every time.', facing='west')
    k.stand(44, 9, 24, 200, 'stoveplate')
    k.set(47, 9, 24, 'barrel[facing=up]').set(48, 9, 24, 'barrel[facing=up]').set(48, 10, 24, 'barrel[facing=east]').set(13, 9, 22, 'barrel[facing=up]').set(13, 9, 23, 'coal_block')

    # what lies about: two that were dropped, and the way in
    def dropped(x0, z0, x1, z1, y=1):
        n = round(math.hypot(x1 - x0, z1 - z0) * 1.5)
        for i in range(n + 1):
            t = i / n
            x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
            for dy in (0, 1):
                k.set(x, y + dy, z, PAPER if t < 0.4 else CHAR + '[axis=x]' if t < 0.5 else {'black_concrete': 5, 'coal_block': 1, 'black_wool': 1}).set(x, y + dy, z + 1, PAPER if t < 0.4 else {'black_concrete': 5, 'coal_block': 1, 'black_wool': 1})
        k.ball(x1, y + 0.8, z1, 1.9, {'black_concrete': 4, 'coal_block': 1, 'black_wool': 2, FIRE: 1})
    dropped(34, 34, 52, 40)
    dropped(6, 33, 9, 44)
    drift(k, 20, 9, 9, 5, SNOW, 1, 0.6)
    drift(k, 44, 10, 9, 4, SNOW, 2, 0.5)
    drift(k, 56, 26, 5, 3, SNOW, 3)
    drift(k, 6, 20, 5, 4, SNOW, 4)
    drift(k, 44, 32, 6, 2, SNOW, 5, 0.5)
    k.path([(23, 51), (25, 42), (24, 30)], 3, TREAD, 0).path([(62, 18), (57, 20), (52, 20)], 2, TREAD, 0)
    k.air(22, 1, 28, 25, 4, 34).air(X1 + 1, 1, 20, X1 + 3, 3, 21)
    snowed(k, (X0, 40, 5, X1, TOP + 1, 12), 0.8, 3, 3)
    snowed(k, (X0, 8, 17, X1, 9, 27), 0.42, 7, 2)
    k.ground(ASH, oval(32, 25, 30, 25, 2.6), 6)
    finish(k)


# 6. The Ice Bath

ENAMEL = {'white_concrete': 6, 'calcite': 1}
TILES = ('calcite', 'polished_blackstone')
YELLOW = {'yellow_concrete': 7, 'yellow_terracotta': 1}


def ice_bath(c):
    """A bath on claws for the whole camp at once. What keeps it hot is the ice underneath."""
    k = Potter(c.build('coldfire_ice_bath', (88, 60, 62), 'there was iron left over after Eight. The camp asked for a bath and got one that holds the camp. Ice goes under it to heat it. The steam froze on the way up. '
                       'Somebody asked for a duck as a joke'), grain=(2.6, 2.0))
    CX, CZ, Y0, WATER = 42, 32, 6, 16

    def rim(x):
        t = max(0.0, min(1.0, (CX - 12 - x) / 17))
        return 19 + 6.5 * t * t * (3 - 2 * t)

    def outline(y, x):
        t = max(0.0, (y - Y0) / 13)
        low = max(0.0, 1 - (y - Y0) / 3.5) if y < Y0 + 3.5 else 0
        q = t ** 0.6
        return 22 + 8 * q - 5 * low ** 2, 9 + 5 * q - 4 * low ** 2

    def tub(x, y, z, grow=0.0):
        a, b = outline(y, x)
        return y >= Y0 - (grow > 0) and (abs(x - CX) / (a + grow)) ** 2.5 + (abs(z - CZ) / (b + grow)) ** 2.5 <= 1

    # a bathroom floor in the snow
    def tiled(x, z):
        return ((x - CX) / 39) ** 2 + ((z - CZ) / 24) ** 2 + 0.08 * math.sin(x * 0.7) * math.cos(z * 0.6)
    for x in range(1, 87):
        for z in range(1, 61):
            f = tiled(x, z)
            if f < 0.92 or f < 1.04 and (x * 7 + z * 11) % 5 < 3:
                k.set(x, 0, z, TILES[(x // 2 + z // 2) % 2])

    # the bath
    for x in range(CX - 34, CX + 35):
        for z in range(CZ - 17, CZ + 18):
            top = round(rim(x))
            for y in range(Y0, top + 1):
                if not tub(x, y, z):
                    continue
                deep = 0 if not tub(x, y, z, -1.1) or y == Y0 else 1 if not tub(x, y, z, -2.3) or y <= Y0 + 2 else 2
                if deep == 0:
                    k.set(x, y, z, 'waxed_exposed_copper' if y in (12, top - 3) else CAST)
                elif deep == 1:
                    k.set(x, y, z, ENAMEL)
                else:
                    k.set(x, y, z, 'water' if y <= WATER else 'air')
    for i in range(720):                                    # the rolled edge
        q = math.radians(i / 2)
        ca, sa = math.cos(q), math.sin(q)
        x = CX + 30 * math.copysign(abs(ca) ** 0.8, ca)
        y = rim(x)
        a, b = outline(y, x)
        k.ball(CX + (a + 0.3) * math.copysign(abs(ca) ** 0.8, ca), y, CZ + (b + 0.3) * math.copysign(abs(sa) ** 0.8, sa), 1.35, ENAMEL)
    for sx in (-1, 1):                                      # four claws, each on its ball
        for sz in (-1, 1):
            x, z = CX + sx * 19, CZ + sz * 8
            leg = smooth([(x - sx * 2, 9, z - sz), (x + sx * 1.5, 7.4, z + sz * 1.6), (x + sx * 2.6, 4.6, z + sz * 2.6), (x + sx * 1.2, 2.6, z + sz * 1.8), (x + sx * 2.2, 1.5, z + sz * 2.6)], 8)
            for i, p in enumerate(leg):
                t = i / len(leg)
                k.ball(*p, 2.3 - 1.3 * t, 'waxed_exposed_copper' if t > 0.15 else CAST)
            k.ball(x + sx * 2.6, 1.8, z + sz * 3, 2.0, {'polished_blackstone': 3, 'blackstone': 1})
            for q in (-1, 0, 1):
                k.ball(x + sx * (4.2 - abs(q) * 0.7), 2.4, z + sz * 3 + q * 1.8, 0.8, 'waxed_exposed_copper')
            for i in range(3):                              # a leaf cast on the shoulder
                k.set(x + sx * (3 - i), 9 + i, z + sz * (4 + (i > 0) * 0.4), 'waxed_exposed_copper')

    # the ice that keeps it hot, behind bars, and the man who shovels it
    for x in range(CX - 13, CX + 14):
        for z in range(CZ - 4, CZ + 5):
            f = ((x - CX) / 13) ** 2 + ((z - CZ) / 4.4) ** 2
            if f <= 1:
                k.set(x, 1, z, ICE)
                if f < 0.55 and (x * 5 + z * 3) % 7 < 5:
                    k.set(x, 2, z, ICE)
                if f < 0.25 and (x * 3 + z * 5) % 7 < 3:
                    k.set(x, 3, z, ICE)
            elif f <= 1.5:
                k.set(x, 1, z, 'iron_bars')
    for i, (x, z) in enumerate(((CX - 9, CZ - 2), (CX - 3, CZ + 2), (CX + 4, CZ - 2), (CX + 9, CZ + 1), (CX, CZ - 1))):
        k.set(x, 4 if i % 2 else 3, z, 'ochre_froglight[axis=y]')
    pipe(k, [(CX + 23, 6, CZ), (CX + 23, 3.4, CZ), (CX + 26, 2, CZ), (CX + 32, 2, CZ)], 1.1, 'waxed_exposed_copper', 'waxed_oxidized_copper', 4)
    k.set(CX + 34, 1, CZ, 'iron_trapdoor[facing=west,half=bottom,open=false]').set(CX + 34, 0, CZ, 'black_concrete')
    drift(k, CX - 25, CZ - 2, 4, 3, {ICE: 3, 'packed_ice': 2}, 3)
    cart(k, CX - 20, 1, CZ - 3, 'east', 'dark_oak', (ICE, ICE), 'dark_oak_trapdoor')
    k.set(CX - 16, 1, CZ + 4, 'spruce_stairs[facing=west]').set(CX - 16, 1, CZ + 5, 'barrel[facing=up]').set(CX - 16, 2, CZ + 5, 'soul_lantern')
    k.note(CX - 15, 1, CZ + 6, 'Stoker', 'You shovel ice under it all night. They come down and say thank you. They say it was lovely and warm.',
           'This is the only job in the camp where your hands are warm. I have not told them. They would want to take turns.', facing='east')

    # the stairs and the landing along the back
    P, B = 'spruce_planks', CZ - 17
    k.flight(CX + 24, 1, B, 'west', 9, 2, 'spruce_stairs')
    k.fill(CX + 10, 9, B - 2, CX + 15, 9, B, P)
    k.flight(CX + 9, 10, B, 'west', 12, 2, 'spruce_stairs')
    k.fill(CX - 8, 21, B - 2, CX - 3, 21, B, P)
    for x in (CX + 10, CX + 15, CX - 3, CX - 8):
        for z in (B - 2, B):
            k.fill(x, 1, z, x, 8 if x > CX + 9 else 20, z, CHAR + '[axis=y]')
    for i in range(12):
        if i < 9:
            k.set(CX + 24 - i, 1 + i, B - 2, P).set(CX + 24 - i, 2 + i, B - 2, 'spruce_fence')
        k.set(CX + 9 - i, 10 + i, B - 2, P).set(CX + 9 - i, 11 + i, B - 2, 'spruce_fence')
    for x, top in ((CX + 20, 5), (CX + 5, 13), (CX + 1, 17)):
        k.fill(x, 1, B - 2, x, top, B - 2, CHAR + '[axis=y]')
        k.fill(x, 1, B, x, top - 1, B, CHAR + '[axis=y]')
    k.rail([(CX + 15, B - 2), (CX + 10, B - 2)], 10, 'spruce_fence').rail([(CX - 3, B - 2), (CX - 8, B - 2), (CX - 8, B), (CX - 5, B)], 22, 'spruce_fence')
    for x, y, z in ((CX + 15, 11, B - 2), (CX + 10, 11, B - 2), (CX - 8, 23, B), (CX - 8, 23, B - 2)):
        k.set(x, y, z, 'soul_lantern')
    # Under the landing the stoker has his bed and his ice.
    k.fill(CX - 13, 1, B - 1, CX - 1, 6, B - 1, DEAL).fill(CX - 14, 1, B - 1, CX - 14, 6, B + 2, DEAL).fill(CX - 1, 1, B - 1, CX - 1, 6, B + 2, DEAL).fill(CX - 14, 7, B - 2, CX - 1, 7, B + 3, 'spruce_slab[type=bottom]')
    k.fill(CX - 13, 1, B, CX - 2, 6, B + 2, 'air').set(CX - 8, 3, B - 1, 'light_gray_stained_glass').set(CX - 7, 3, B - 1, 'light_gray_stained_glass')
    k.bed(CX - 12, 1, B, 'west', 'light_gray')
    k.set(CX - 10, 1, B, 'barrel[facing=up]').set(CX - 10, 2, B, 'candle[candles=2,lit=true]').crates(CX - 5, 1, B, 4, ('barrel[facing=up]', 'packed_ice', 'spruce_planks'), 2)
    ice_lamp(k, CX - 7, 4, B + 1)

    # the board across the bath: three stalls, the soap and a brush to walk down
    T0, T1 = CX - 4, CX + 7
    for x in range(T0, T1 + 1):
        for z in range(CZ - 16, CZ + 17):
            k.set(x, 21, z, 'stripped_dark_oak_wood[axis=z]' if x in (T0, T1) else 'dark_oak_slab[type=top]' if (x - T0) % 3 == 2 else OAK)
    k.fill(T0, 20, CZ - 16, T1, 20, CZ - 16, 'stripped_dark_oak_wood[axis=x]').fill(T0, 20, CZ + 16, T1, 20, CZ + 16, 'stripped_dark_oak_wood[axis=x]')
    for j, z0 in enumerate((CZ - 11, CZ - 6, CZ - 1)):      # the stalls
        wool = ('light_blue_wool', 'white_wool', 'light_gray_wool')[j]
        k.fill(T1 - 4, 22, z0, T1, 26, z0, DEAL).fill(T1 - 4, 22, z0 + 4, T1, 26, z0 + 4, DEAL).fill(T1, 22, z0, T1, 26, z0 + 4, DEAL)
        for q in range(5):
            k.set(T1 - 5, 27, z0 + q, 'spruce_stairs[facing=east]').set(T1 - 4, 27, z0 + q, P).set(T1 - 4, 28, z0 + q, 'spruce_stairs[facing=east]').set(T1 - 3, 28, z0 + q, P).set(T1 - 2, 28, z0 + q, P).set(T1 - 1, 28, z0 + q, 'spruce_stairs[facing=west]').set(T1, 27, z0 + q, P).set(T1 - 3, 27, z0 + q, P).set(T1 - 2, 27, z0 + q, P).set(T1 - 1, 27, z0 + q, P)
        k.fill(T1 - 4, 24, z0 + 1, T1 - 4, 26, z0 + 1, wool).fill(T1 - 4, 22, z0 + 1, T1 - 4, 23, z0 + 1, wool).fill(T1 - 4, 25, z0 + 2, T1 - 4, 26, z0 + 3, wool)
        k.set(T1 - 1, 22, z0 + 2, 'spruce_stairs[facing=east]').set(T1 - 1, 22, z0 + 1, ('barrel[facing=up]', 'decorated_pot', 'barrel[facing=up]')[j]).set(T1 - 2, 26, z0 + 2, 'ochre_froglight[axis=y]')
    k.loot(T1 - 1, 22, CZ + 2, 'west', kind='barrel')
    k.ball(CX + 1.5, 23, CZ + 10, 3.4, {'pink_terracotta': 5, 'pink_concrete': 2}, squash=0.5)    # soap
    for x in range(CX - 1, CX + 5):
        for z in range(CZ + 8, CZ + 13):
            if k.get(x, 24, z):
                k.set(x, 24, z, 'air' if (x + z) % 3 == 0 and z > CZ + 11 else k.get(x, 24, z))
    k.set(T0 + 1, 22, CZ + 14, 'polished_blackstone_slab[type=bottom]').set(T0 + 1, 22, CZ + 13, 'spruce_stairs[facing=south]')
    k.rail([(T0, CZ + 16), (T1, CZ + 16)], 22, 'dark_oak_fence').rail([(T1, CZ + 5), (T1, CZ + 16)], 22, 'dark_oak_fence').rail([(T0, CZ + 9), (T0, CZ + 16)], 22, 'dark_oak_fence').rail([(T0, CZ - 14), (T0, CZ - 2)], 22, 'dark_oak_fence')
    for z in (CZ - 14, CZ - 2, CZ + 9, CZ + 16):
        k.set(T0, 23, z, 'soul_lantern')
    k.set(T1, 23, CZ + 16, 'soul_lantern').set(T1, 23, CZ + 5, 'soul_lantern')
    k.note(T0 + 4, 22, CZ - 13, 'House Rules', 'You get one song. When the organ in the gallery stops you get out.', 'Do not ask for the long one. Everybody asks for the long one.', facing='north')
    # A back brush with its handle up on the board. The handle is the way down.
    for i in range(0, 33):
        t = i / 32
        x, z = T0 - 1 - 8.5 * t, CZ + 3 + 1.5 * t
        y = 21 - 4.2 * t
        for dz in (0, 1, 2):
            k.set(x, y, z + dz, 'stripped_oak_wood[axis=x]').set(x, y + 1, z + dz, 'air').set(x, y + 2, z + dz, 'air').set(x, y + 3, z + dz, 'air')
    k.air(T0, 22, CZ + 3, T0, 24, CZ + 5)
    for x in range(CX - 21, CX - 11):
        for z in range(CZ - 1, CZ + 12):
            f = ((x - CX + 14.5) / 3.6) ** 2 + ((z - CZ - 5) / 5.6) ** 2
            if f <= 1:
                k.set(x, 17, z, 'stripped_oak_wood[axis=z]').set(x, 16, z, 'white_wool').air(x, 18, z, x, 20, z)

    # the duck. The works does not do jokes
    DX, DZ = CX - 17, CZ - 2

    def duck(x, y, z, grow=0.0):
        """Under 0 is duck."""
        def egg(ox, oy, oz, a, b, d):
            v = math.sqrt(((x - DX - ox) / (a + grow)) ** 2 + ((y - oy) / (b + grow)) ** 2 + ((z - DZ - oz) / (d + grow)) ** 2)
            return (v - 1) * min(a, b, d)
        body = egg(0, 18.4, 0, 8.4, 5.0, 5.6)
        tail = egg(-7.2, 21.2, 0, 3.0, 2.4, 2.6)
        neck = egg(4.6, 23.4, 0, 3.2, 3.6, 3.0)
        head = egg(5.4, 28.0, 0, 3.9, 3.7, 3.6)
        return melt(melt(melt(body, tail, 2.0), neck, 2.0), head, 1.4)
    for x in range(DX - 12, DX + 13):
        for y in range(13, 34):
            for z in range(math.floor(DZ) - 8, math.floor(DZ) + 10):
                d = duck(x, y, z)
                if d <= 0 and (y > rim(x) + 1 or tub(x, y, z, -2.3)):
                    inside = duck(x, y, z, -1.5) <= 0 and 17 <= y <= 22
                    k.set(x, y, z, 'air' if inside and y > 17 else OAK if inside else 'light_gray_concrete' if (x * 13 + y * 7 + z * 5) % 41 == 0 else YELLOW)
    for sz in (-1, 1):                                      # wings, eyes and a beak
        for x in range(DX - 6, DX + 4):
            for y in range(17, 23):
                z = DZ + sz * (5.4 + 0.9 * math.cos((x - DX + 1) * 0.3))
                if ((x - DX + 1) / 5.0) ** 2 + ((y - 20 + (x - DX) * 0.12) / 2.1) ** 2 <= 1:
                    k.set(x, y, round(z), 'yellow_terracotta' if y < 19 else YELLOW)
        k.set(DX + 7.4, 29, round(DZ + sz * 2.6), 'black_concrete').set(DX + 6.4, 29, round(DZ + sz * 3.1), 'black_concrete').set(DX + 7.4, 30, round(DZ + sz * 2.6), 'white_concrete')
    for x in range(DX + 8, DX + 13):
        for y in range(26, 29):
            for z in range(math.floor(DZ) - 2, math.floor(DZ) + 4):
                if ((x - DX - 8.6) / 3.4) ** 2 + ((z - DZ) / 2.3) ** 2 + ((y - 27) / 1.6) ** 2 <= 1:
                    k.set(x, y, z, 'orange_concrete' if y > 26 else 'orange_terracotta')
    snowed(k, (DX - 11, 20, math.floor(DZ) - 7, DX + 10, 33, math.floor(DZ) + 8), 0.5, 2, 3)
    dz = round(DZ + 5)
    for z in range(dz - 2, dz + 3):                         # its door, on the side the brush lies
        for x in (DX + 2, DX + 3):
            k.air(x, 18, z, x, 20, z)
            k.set(x, 17, z, OAK)
    k.loot(DX - 5, 18, round(DZ), 'east')
    k.set(DX - 3, 18, round(DZ) - 3, 'barrel[facing=up]').set(DX - 3, 19, round(DZ) - 3, 'ochre_froglight[axis=y]').set(DX - 1, 18, round(DZ) - 3, 'spruce_stairs[facing=north]').set(DX + 4, 18, round(DZ) - 2, 'yellow_carpet').set(DX + 3, 18, round(DZ) - 2, 'yellow_carpet')
    ice_lamp(k, DX, 21, round(DZ))
    k.note(DX + 4, 18, round(DZ) - 1, 'Duck', 'Somebody asked the works for a duck, as a joke. The works does not do jokes.', 'It weighs eleven tons. It floats. Nobody at the works will say why.', facing='west')

    # the taps, the spout and the shower
    TX = CX + 34
    for s in (-1, 1):
        z = CZ + s * 7
        pipe(k, [(TX, 0, z), (TX, 25, z)], 1.35, 'waxed_exposed_copper', 'waxed_copper_block', 8)
        k.disc(TX, 1, z, 2.6, 'waxed_copper_block')
        pipe(k, [(TX, 25, z), (TX - 3.4, 25, z)], 1.35, 'waxed_exposed_copper')
        for q in range(4):                                  # a cross to turn it by
            a = math.radians(q * 90 + (20 if s < 0 else 45))
            pipe(k, [(TX - 4, 25, z), (TX - 4, 25 + 3.9 * math.sin(a), z + 3.9 * math.cos(a))], 0.6, 'waxed_copper_block')
            k.ball(TX - 4, 25 + 4 * math.sin(a), z + 4 * math.cos(a), 1.0, 'waxed_copper_block')
        k.disc(TX - 5, 25, z, 0.5, 'white_concrete')
        for dy in range(-1, 2):
            for dz_ in range(-1, 2):
                k.set(TX - 5, 25 + dy, z + dz_, 'white_concrete' if dy or dz_ else ('light_blue_concrete' if s < 0 else 'orange_concrete'))
    pipe(k, [(TX, 25, CZ - 7), (TX, 25, CZ + 7)], 1.7, 'waxed_exposed_copper', 'waxed_copper_block', 5)
    pipe(k, smooth([(TX, 25, CZ), (TX - 5, 26.6, CZ), (TX - 9, 26, CZ), (TX - 10.6, 22.6, CZ)], 6), 1.8, 'waxed_exposed_copper')
    k.disc(TX - 10.6, 22, CZ, 2.4, 'waxed_copper_block')
    for y in range(WATER - 2, 22):                          # what was coming out of it
        r = 1.2 + (0.8 if y <= WATER + 1 else 0) + 0.25 * math.sin(y * 1.3)
        k.disc(TX - 10.6, y, CZ, r, {'packed_ice': 2, 'light_blue_stained_glass': 2, 'blue_ice': 1})
    SX = CX + 16                                            # the shower
    pipe(k, smooth([(TX, 25, CZ), (TX + 0.5, 38, CZ), (TX - 1.6, 48, CZ), (TX - 8, 53.4, CZ), (SX + 4, 52.6, CZ), (SX, 48, CZ)], 9), 1.25, 'waxed_exposed_copper', 'waxed_copper_block', 11)
    for y, r in ((47, 2.6), (46, 4.4), (45, 5.4), (44, 5.6)):
        k.disc(SX, y, CZ, r, 'waxed_copper_block' if y == 44 else 'waxed_exposed_copper')
    for x in range(SX - 5, SX + 6):
        for z in range(CZ - 5, CZ + 6):
            r = math.hypot(x - SX, z - CZ)
            if r <= 5 and (x + z) % 2 == 0:
                k.set(x, 44, z, 'black_concrete')
            if 3.6 < r <= 5.2 and (x + z) % 2 == 0:         # and what was coming out of that: threads all the way down
                long = 27 if (x * 3 + z * 7) % 5 < 3 else 10 + (x * 5 + z * 3) % 13
                door = x < SX - 2 and abs(z - CZ) < 2
                for y in range(43, 43 - long, -1):
                    if door and y < 24:
                        break
                    k.soft(x, y, z, 'light_blue_stained_glass' if (y + x) % 4 else 'packed_ice')
    for x in range(SX - 6, SX + 6):                         # a board to stand on under it
        for z in range(CZ - 5, CZ + 6):
            if math.hypot(x - SX, z - CZ) <= 5.6 or x < SX - 3 and abs(z - CZ) < 2:
                k.set(x, 17, z, 'dark_oak_slab[type=bottom]' if (z - CZ) % 3 == 2 else OAK) if k.empty(x, 17, z) or k.get(x, 17, z) == 'water' else None

    # the steam that froze as it rose, and floes
    for i, (x, z, h, r, sway) in enumerate(((CX + 11, CZ + 9, 24, 1.7, 3), (CX + 12, CZ - 8, 30, 1.9, 4), (CX - 27, CZ + 6, 20, 1.5, 2.5), (CX + 26, CZ + 6, 22, 1.4, 3), (CX - 9, CZ - 10, 32, 1.8, 4))):
        line = [(x + sway * math.sin(j * 0.5 + i) * (j / 8), 17 + j * h / 9, z + sway * 0.6 * math.cos(j * 0.6 + i) * (j / 9)) for j in range(10)]
        line = smooth(line, 5)
        for j, leg in enumerate(zip(line, line[1:])):
            pipe(k, leg, r * (0.7 + 0.8 * math.sin(j / len(line) * 3.0)), {'white_stained_glass': 5, 'light_gray_stained_glass': 1}, soft=True)
    for x, z, r in ((CX + 12, CZ - 8, 2.8), (CX - 27, CZ + 6, 2.2), (CX + 26, CZ + 6, 2.2), (CX - 9, CZ - 10, 2.4), (CX + 11, CZ + 9, 2.0)):
        for i in range(-3, 4):
            for j in range(-3, 4):
                if math.hypot(i, j * 1.2) <= r and k.get(x + i, WATER, z + j) == 'water':
                    k.set(x + i, WATER, z + j, ICE)

    # the towel, thrown over the side and pegged out for a roof. The queue sits under it
    hang_ = [(0, 20.6, 13.4), (1, 21.0, 15.6), (2.4, 19.4, 17.0), (9, 12.5, 21.5), (17, 4.6, 27.6)]
    for i, (x0) in enumerate(range(CX + 8, CX + 25)):
        stripe = 'light_blue_wool' if (x0 - CX) % 6 in (2, 3) else 'white_wool'
        line = smooth([(0, q[1] + 0.35 * math.sin(x0 * 0.9), CZ + q[2]) for q in hang_], 14)
        for _, y, z in line:
            k.set(x0, y, z, stripe)
            if y > 18:
                k.set(x0, y - 1, z, stripe) if k.empty(x0, y - 1, z) else None
        _, y, z = line[-1]
        k.set(x0, y - 1, z, 'white_wool') if x0 % 2 else None
    for x in (CX + 8, CX + 16, CX + 24):
        k.fill(x, 1, CZ + 27, x, 3, CZ + 27, CHAR + '[axis=y]')
    for x in (CX + 9, CX + 12, CX + 15, CX + 18, CX + 21):
        k.set(x, 1, CZ + 24, 'spruce_stairs[facing=south]').set(x + 1, 1, CZ + 24, 'spruce_stairs[facing=south]')
    for x, colour in ((CX + 9, 'gray'), (CX + 19, 'brown')):
        k.set(x + 2, 1, CZ + 24, 'barrel[facing=up]').set(x + 2, 2, CZ + 24, colour + '_carpet')
    ice_lamp(k, CX + 12, 6, CZ + 21)
    ice_lamp(k, CX + 20, 6, CZ + 21)
    k.note(CX + 16, 1, CZ + 22, 'Taps', 'There are two taps. The cold one runs hot. Nobody has tried the hot one.', facing='south')
    # A mat, and somebody's slippers, which are the size they thought was needed.
    for x in range(CX + 26, CX + 38):
        for z in range(CZ - 20, CZ - 12):
            k.soft(x, 0, z, 'calcite')
            k.set(x, 1, z, ('light_blue' if (x + z) % 2 or x in (CX + 26, CX + 37) or z in (CZ - 20, CZ - 13) else 'white') + '_carpet')
    for x0 in (CX + 28, CX + 33):
        for i in range(3):
            for z in range(CZ - 19, CZ - 13):
                toe = z > CZ - 17
                k.set(x0 + i, 1, z, 'brown_wool')
                if toe and not (i != 1 and z == CZ - 14):
                    k.set(x0 + i, 2, z, 'gray_wool')
                    if z < CZ - 14 and i == 1:
                        k.set(x0 + i, 3, z, 'gray_wool')
                elif i != 1 or z == CZ - 19:
                    k.set(x0 + i, 2, z, 'white_carpet')
    drift(k, CX - 30, CZ + 14, 7, 4, SNOW, 1)
    drift(k, CX - 34, CZ - 8, 6, 3, SNOW, 2)
    drift(k, CX - 12, CZ + 22, 8, 3, SNOW, 3, 0.5)
    drift(k, CX + 38, CZ + 12, 5, 4, SNOW, 4)
    drift(k, CX - 20, CZ - 20, 8, 4, SNOW, 5, 0.6)
    k.path([(CX - 2, 61), (CX - 3, 52), (CX - 2, 42)], 3, TREAD, 0).path([(CX + 34, 1), (CX + 31, 8), (CX + 30, 12)], 3, TREAD, 0)
    k.ground(ASH, oval(CX + 1, CZ - 1, 42, 28, 2.4), 6)
    finish(k)


def picture_cells(text):
    return pixels(text)[0]


def draw(c):
    warming_hut(c)
    flue_gallery(c)
    tally_shed(c)
    stove_works(c)
    matchbook(c)
    ice_bath(c)
