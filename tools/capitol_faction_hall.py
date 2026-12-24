"""The Assembly, where the town is governed. A round chamber under a dome of glass with two ramps that wind up inside it, so anybody can walk over the heads of those who
decide. In front a portico over broad steps between two towers, to the west a hall with an alcove for every faction, to the east the land office."""

import math
import sys

from capitol_west import BARS, BLACK, CARVED, CHAIN, COPPER, CU, FACE, FOOT, GLASS, GLOW, GOLD, LAMP, PILLAR, ROD, STAND, TRIM, WALL, Twin, Work, arched, around, bay, crown, outward
from craft import BACK
from joinery import picture

C = -94                                     # the chamber's middle lies on the avenue's line
M, G, T, D, P = 6, 15, 23, 35, 47           # the floors from below: main, gallery, roof walk, the foot of the dome and the platform in its top
LEAN = 42                                   # where the two ramps begin, in degrees
WIDE, RISE = 14.25, 18.5                    # the dome from inside, at its foot and up to its crown
WOOD, BENCH, DESK = 'dark_oak_planks', 'warped_stairs', 'dark_oak_slab[type=top]'
UP = 'smooth_quartz_stairs[facing=%s]'
UNDER = 'smooth_quartz_stairs[facing=%s,half=top]'
COLOURS = ('red', 'orange', 'yellow', 'lime', 'cyan', 'blue', 'purple', 'white')
TURRET = (15, -107)


def near_turret(x, z, r):
    return math.hypot(abs(x) - TURRET[0], z - TURRET[1]) <= r


def rotunda(k):
    """The wall of the chamber from the crypt to the roof walk, the drum on it and the colonnade round that."""
    for x, z, r, a in around(0, C, 13.4, 18.05):
        u, p = bay(a, 15, r)
        side = outward(x, z - C)
        south, ways = abs(x) <= 2 and z > C, abs(z - C) <= 1
        if r > 14.7:
            for y in range(T + 1):
                block = None
                if r > 17.2:
                    if near_turret(x, z, 3.4) or ways or abs(z - C) == 2 and y > M or south and M < y < 14:
                        continue
                    if y <= 1 or y <= M and abs(p) < 0.8:
                        block = FOOT
                    elif y == 2:
                        block = 'polished_tuff_slab'
                    elif y >= T - 1 or y == G:
                        block = TRIM
                    elif abs(p) < 0.8 and y > M:
                        block = CARVED if y in (M + 1, T - 2) else PILLAR
                elif y <= M:
                    block = FOOT if r > 16 else 'tuff_bricks'
                elif south and arched(x, y, 2.4, M + 1, 11) or ways and y <= M + 4 or ways and G < y <= G + 3:
                    continue
                elif y in (G, T - 1, T) or abs(p) < 0.8:
                    block = TRIM
                elif G < y and arched(u, y, 1.2, 17, 19):
                    block = GLASS if 15.5 < r <= 16.5 else None
                elif y < G and r <= 15.6:
                    block = 'stripped_dark_oak_wood[axis=y]' if y in (M + 1, G - 1) else WOOD
                elif y < G and r > 16.3 and arched(u, y, 1.2, 9, 11):
                    block = None
                else:
                    block = WALL if r > 16.3 or y > G else FACE
                if block:
                    k.set(x, y, z, block)
        elif r > 14:
            k.set(x, T - 1, z, UNDER % side)
        if r <= 18:
            k.set(x, T, z, TRIM if r <= 14.7 or r > 17.4 or abs(p) < 0.6 else FACE)
        # The drum.
        if r <= 15.2:
            for y in range(T + 1, D):
                block = GLASS if arched(u, y, 1.3, 26, 31) and r <= 14.4 else None if arched(u, y, 1.3, 26, 31) else TRIM if abs(p) < 0.9 or y in (T + 1, T + 2, D - 1) else WALL
                if block:
                    k.set(x, y, z, block)
        elif 16.7 < r <= 17.6 and abs(p) < 0.62:
            k.fill(x, T + 2, z, x, D - 3, z, PILLAR).set(x, T + 1, z, CARVED).set(x, D - 2, z, CARVED)
        if 15.2 < r <= 18:
            k.set(x, D - 1, z, TRIM if r <= 17.6 else UNDER % BACK[side]).set(x, D, z, FACE if r < 17 else TRIM)
            if r > 17.2:
                k.set(x, D + 1, z, CARVED if abs(p) < 0.62 else 'calcite_wall')
            if 15.6 < r <= 16.5 and abs(bay(a, 30, r)[0]) < 0.5:
                k.fill(x, D - 4, z, x, D - 2, z, CHAIN).set(x, D - 5, z, LAMP)
        if 17.3 < r <= 18 and z < C + 2 and not ways and not near_turret(x, z, 4.4):
            k.set(x, T + 1, z, CARVED if abs(p) < 0.7 else 'calcite_wall')
            if abs(bay(a - 7.5, 30, r)[0]) < 0.5:
                k.set(x, T + 1, z, CARVED).set(x, T + 2, z, STAND)


def crypt(k):
    """Under the chamber: the acts on their shelves and the first stone of the town."""
    for x, z, r, a in around(0, C, -1, 14.7):
        u, p = bay(a, 45, r)
        k.set(x, 0, z, 'chiseled_tuff_bricks' if r < 1 else CU if 3 < r <= 4 or 9.6 < r <= 10.4 else 'polished_tuff' if r < 9.6 else 'tuff_bricks')
        if 6.6 < r <= 7.5:
            k.set(x, M - 1, z, 'tuff_bricks')
            if abs(p) < 0.6:
                k.fill(x, 1, z, x, M - 2, z, 'polished_tuff').set(x, 1, z, 'chiseled_tuff').set(x, M - 2, z, 'chiseled_tuff')
            elif abs(u) < 0.5:
                k.set(x, M - 2, z, LAMP)
        elif 13.4 < r and abs(a - 221) > 12 and abs(a - 319) > 12:
            i = int(a / 7.5)
            k.fill(x, 1, z, x, 3, z, 'bookshelf' if i % 4 in (0, 1) else 'barrel[facing=%s]' % BACK[outward(x, z - C)] if i % 4 == 2 else 'tuff_bricks').set(x, 4, z, 'polished_tuff_slab')
            if i % 8 == 3:
                k.set(x, 2, z, GLOW)
    k.disc(0, 1, C, 2, 'polished_tuff_slab').set(0, 1, C, 'polished_tuff').set(0, 2, C, 'mossy_cobblestone').set(0, 3, C, 'mossy_cobblestone_slab')
    for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        k.set(dx, 1, C + dz, 'tuff_brick_wall').set(dx, 2, C + dz, STAND)
    k.mark('first_stone', 0, 1, C + 4)


def chamber(k):
    """The floor: four rising rows of benches to the south, a well with the council's table and a dais to the north."""
    for x, z, r, a in around(0, C, -1, 14.7):
        south, ax = z - C, abs(x)
        k.set(x, M, z, GOLD if r < 1 else CU if 4.6 < r <= 5.5 else TRIM if r < 4.6 else 'polished_blackstone' if ax == 2 and south > 5 else FACE)
        if south > 1 and r > 6.5 and ax > 2:
            tier, f = divmod((r - 6.5) / 2.05, 1)
            foot = M + int(tier)
            if foot > M:
                k.fill(x, M + 1, z, x, foot, z, WOOD)
            if ax == 3 or south == 2:
                k.fill(x, M + 1, z, x, foot, z, 'stripped_dark_oak_log[axis=y]' if south % 3 == 0 else WOOD) if foot > M else None
                k.set(x, foot + 1, z, TRIM).set(x, foot + 2, z, BARS)
            elif ax in (4, 5):
                if f >= 0.5 and tier < 3:
                    k.set(x, foot + 1, z, UP % 'south')
            elif f >= 0.5:
                k.set(x, foot + 1, z, '%s[facing=%s]' % (BENCH, outward(x, south)))
            elif tier == 0 and ax > 5 and r < 7.1:
                k.set(x, foot + 1, z, DESK)
        elif south <= -3 and (south, r < 13.6) != (-3, False):
            first, second = south < -3, south < -9
            if first:
                k.set(x, M + 1, z, WOOD if ax > 2 else 'polished_blackstone' if ax == 2 else FACE)
            else:
                k.set(x, M + 1, z, UP % 'north')
            if second:
                k.set(x, M + 2, z, WOOD if ax > 2 else FACE)
            elif south == -9:
                k.set(x, M + 2, z, UP % 'north')
    # The council's table under the lamp, with a seat for each of eight.
    k.disc(0, M + 1, C, 2, DESK).set(0, M + 1, C, TRIM).set(0, M + 2, C, 'bell[attachment=floor,facing=north]')
    for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, 2), (2, -2), (-2, -2)):
        k.set(dx, M + 1, C + dz, 'dark_oak_stairs[facing=%s]' % outward(dx, dz * 1.1))
    for dx, dz in ((1, 1), (-1, -1)):
        k.set(dx, M + 2, C + dz, 'white_candle[candles=3,lit=true]')
    k.fill(-1, M + 1, C + 6, 1, M + 1, C + 16, 'cyan_carpet').fill(-1, M + 2, -102, 1, M + 2, -98, 'cyan_carpet')
    # The dais: desks for the clerks beside the podium, the charter, the chair and the flags.
    for s in (-1, 1):
        k.fill(s * 3, M + 2, -101, s * 5, M + 2, -101, DESK).set(s * 4, M + 2, -102, 'dark_oak_stairs[facing=north]').set(s * 5, M + 3, -101, 'white_candle[candles=2,lit=true]')
        k.fill(s * 10, M + 2, -101, s * 12, M + 2, -101, DESK).set(s * 11, M + 2, -102, 'dark_oak_stairs[facing=north]').set(s * 12, M + 3, -101, STAND)
        k.set(s, M + 3, -106, 'dark_oak_stairs[facing=%s]' % ('west' if s < 0 else 'east'))
        for i, x in enumerate((3, 5, 7, 9)):
            k.set(s * x, M + 3, -105, '%s_banner[rotation=0]' % COLOURS[i + (4 if s > 0 else 0)])
    k.set(-7, M + 2, -102, CARVED).set(-7, M + 3, -102, GLOW).set(-7, M + 2, -101, 'lectern[facing=south]').set(-8, M + 2, -101, 'dark_oak_fence').set(-6, M + 2, -101, 'dark_oak_fence')
    k.set(0, M + 3, -106, 'quartz_stairs[facing=north]').fill(-1, M + 3, -107, 1, M + 7, -107, WOOD).fill(0, M + 4, -107, 0, M + 6, -107, 'cyan_wool').fill(-1, M + 8, -107, 1, M + 8, -106, CU).set(0, M + 9, -107, GOLD)
    k.set(0, M + 2, -101, 'air')
    k.station('election_podium', 0, M + 2, -101, 'south')
    k.mark('council_table', 0, M + 1, C + 4).mark('charter_lectern', -7, M + 2, -100)


def gallery(k):
    """The public's seats over the benches, open behind the chair, where the seal of the town hangs."""
    for x, z, r, a in around(0, C, 10.9, 14.7):
        u, p = bay(a, 15, r)
        side = outward(x, z - C)
        if 232 < a < 308:
            if r > 13.6:
                for y in range(M + 3, T - 1):
                    k.set(x, y, z, TRIM if abs(p) < 0.7 or y == T - 2 else CU if y == G + 6 else 'stripped_dark_oak_wood[axis=y]' if y == M + 3 else WOOD)
            continue
        k.set(x, G, z, TRIM if r < 11.9 or r > 13.7 else FACE).set(x, G - 1, z, CU if r < 11.9 else GLOW if 12.4 < r <= 13.3 and abs(u) < 0.5 else 'smooth_quartz_slab[type=top]')
        if r < 11.9:
            k.set(x, G + 1, z, BARS)
            if abs(bay(a, 30, r)[0]) < 0.5:
                k.set(x, G + 1, z, CARVED).set(x, G + 2, z, STAND)
        elif r > 13.7 and not abs(z - C) <= 2 and not (abs(a - 221) < 9 or abs(a - 319) < 9):
            k.set(x, G + 1, z, '%s[facing=%s]' % (BENCH, side))
        if 11.9 < r <= 12.7 and abs(bay(a, 30, r)[1]) < 0.55 and z > C:
            low = M + 1
            while not k.empty(x, low, z) and low < G - 2:
                low += 1
            k.fill(x, low, z, x, G - 2, z, PILLAR).set(x, G - 2, z, CARVED)
    picture(k, -3, G - 1, -107, ('..ggg..', '.gcccg.', 'gccwccg', 'gcwwwcg', 'gcw.wcg', '.gw.wg.', '..ggg..'), {'g': GOLD, 'c': CU, 'w': TRIM, '.': BLACK})
    for x, y in ((-3, G - 1), (-2, G - 1), (2, G - 1), (3, G - 1), (-3, G), (3, G), (-3, G + 4), (3, G + 4), (-3, G + 5), (-2, G + 5), (2, G + 5), (3, G + 5)):
        k.set(x, y, -107, 'air')


def inner(y):
    """How far the glass of the dome is from its middle at a height."""
    return WIDE * math.sqrt(max(0.0, 1 - ((y - D) / RISE) ** 2))


def dome(k):
    """Ribs of verdigris with glass between them, a lantern on top and the ramps inside."""
    for x, z, r, a in around(0, C, -1, 18):
        u, p = bay(a, 30, r)
        if WIDE < r <= 15.2:
            k.set(x, D, z, TRIM)
        if 10.9 < r <= WIDE:
            k.set(x, D, z, TRIM if r < 11.9 else FACE).set(x, D - 1, z, CU if r < 11.9 else UNDER % outward(x, z - C) if r > 13.4 else 'smooth_quartz_slab[type=top]')
            if r < 11.9:
                k.set(x, D + 1, z, BARS)
        for j in range(1, 21):
            d = math.sqrt(r * r + (j * (WIDE + 0.55) / (RISE + 0.7)) ** 2)
            if WIDE <= d <= WIDE + 1.12 and r > 2.6:
                rib = abs(p) < 0.62 or r < 5.2
                k.set(x, D + j, z, CU if rib or j == 1 else TRIM if j in (6, 12) else GLASS)
                if abs(p) < 0.62 and j in (3, 9, 15):
                    k.set(x, D + j, z, GOLD)
        # The platform in the top with an eye to look down through, held by six beams.
        landing = (LEAN - a) % 180 < 34
        if 3.4 < r <= inner(P):
            beam = abs(p) < 0.6
            if r <= 8.7:
                k.set(x, P, z, TRIM if r <= 4.4 or r > 7.9 else 'waxed_oxidized_copper_grate')
                if r <= 4.4 or r > 7.9 and not landing:
                    k.set(x, P + 1, z, BARS)
            if beam and r <= 8.7:
                k.set(x, P - 1, z, CU)
        # Two ramps, each once round, that lean in with the glass.
        for start in (LEAN, LEAN + 180):
            t = ((a - start) % 360) / 360
            h = D + 1 + t * (P - D)
            edge = inner(h + 1.2)
            if edge - 3 < r <= edge + 0.2 and not (h >= P and r <= 7.9):
                y, half = int(h), h % 1 >= 0.5
                rail = r <= edge - 2.05 and h < P
                k.set(x, y, z, GLOW if rail and abs(bay(a, 30, r)[0]) < 0.5 else TRIM if rail or half and r > edge - 0.8 else 'smooth_quartz_slab[type=%s]' % ('top' if half else 'bottom'))
                if rail and (r > 8.7 or y + 1 < P):
                    k.set(x, y + 1, z, BARS)
                elif not half and y > D + 1:
                    k.set(x, y - 1, z, 'smooth_quartz_slab[type=top]')
        if 0 < (a - LEAN) % 180 < 7 and 8.7 < r <= inner(P + 1):
            k.set(x, P, z, TRIM).set(x, P + 1, z, BARS)
    top = D + 19
    for x, z, r, a in around(0, C, -1, 5):
        u, p = bay(a, 45, r)
        if 2.4 < r <= 4.6:
            k.set(x, top, z, TRIM)
        if 2.4 < r <= 3.5:
            k.fill(x, top + 1, z, x, top + 6, z, PILLAR if abs(p) < 0.62 else GLASS)
        if r <= 4.2:
            k.set(x, top + 7, z, TRIM).set(x, top + 8, z, CU) if r > 1 or r <= 1 else None
        if r <= 3.3:
            k.set(x, top + 9, z, CU)
        if r <= 2.3:
            k.set(x, top + 10, z, CU)
        if r <= 1.1:
            k.set(x, top + 6, z, GLOW).set(x, top + 11, z, COPPER)
    k.fill(0, top + 12, C, 0, top + 13, C, GOLD).fill(0, top + 14, C, 0, top + 16, C, ROD)
    # The lamp that burns while the house sits, on chains from the platform.
    for x, z, r, a in around(0, C, 4.2, 5.4):
        k.set(x, G + 9, z, CU).set(x, G + 10, z, 'waxed_oxidized_copper_grate')
        if abs(bay(a, 45, r)[0]) < 0.5:
            k.set(x, G + 9, z, GOLD).set(x, G + 8, z, LAMP)
    for dx, dz in ((4, 0), (-4, 0), (0, 4), (0, -4)):
        k.fill(dx, G + 9, C + dz, dx, P - 1, C + dz, CHAIN).set(dx, G + 9, C + dz, GOLD).fill(dx, P + 1, C + dz, dx, top - 1, C + dz, CHAIN)
    for dx, dz in ((3, 3), (-3, 3), (3, -3), (-3, -3)):
        k.set(dx, P + 1, C + dz, STAND)


def turret(k):
    """A round stair on either side behind the chamber that joins the crypt, a wing, the gallery, the roof walk and the dome."""
    t = Twin(k)
    X, Z = TURRET
    for x, z, r, a in around(X, Z, -1, 4.4):
        if r <= 2.4:
            t.set(x, 0, z, FOOT)
        elif r <= 3.45:
            slit = abs(bay(a, 90, r)[0]) < 0.5 and a > 200 and z < -108
            t.fill(x, 0, z, x, D + 5, z, WALL).fill(x, 0, z, x, M, z, FOOT)
            for y in (G, T, D, D + 5):
                t.set(x, y, z, TRIM)
            if slit:
                for y in (8, 17, 26, 31):
                    t.fill(x, y, z, x, y + 2, z, GLASS)
    way = math.hypot(X, Z - C)
    for x, z, r, a in around(X, Z, -1, 7):
        # The passages lie on the line from the turret to the middle of the dome.
        along, across = (-(x - X) * X + (z - Z) * (C - Z)) / way, abs((x - X) * (C - Z) + (z - Z) * X) / way
        if along > 1.6 and across < 1.35:
            to = way - along
            for f, reach in ((0, 14.4), (G, 14.4), (T, 17.4), (D, 14)):
                if to > reach:
                    t.fill(x, f + 1, z, x, f + 3, z, 'air')
                    if f and (to > 17.2 or f == G):
                        t.set(x, f, z, TRIM).set(x, f - 1, z, TRIM)
    t.fill(17, M, Z - 1, 19, M, Z + 1, FACE).fill(17, 0, Z - 2, 18, M + 4, Z - 2, WALL).fill(17, 0, Z + 2, 18, M + 4, Z + 2, WALL).fill(17, 0, Z - 2, 19, M, Z - 2, FOOT).fill(17, M + 4, Z - 2, 18, M + 4, Z + 2, TRIM).fill(17, M + 1, Z - 1, 19, M + 3, Z + 1, 'air')
    t.spiral(X, Z, 1, D, 'smooth_quartz_slab', COPPER, r=2, turn=0.44)
    for y in range(3, D + 4, 4):
        t.set(X, y, Z, GLOW)
    for x, z, r, a in around(X, Z, 0, 2.45):
        if 108 < a < 172:
            t.set(x, D, z, TRIM)
    for j, r in enumerate((4.3, 3.5, 2.8, 2.2, 1.5, 0.9)):
        t.disc(X, D + 6 + j, Z, r, CU)
    t.disc(X, D + 5, Z, 2, GLOW).set(X, D + 12, Z, GOLD).set(X, D + 13, Z, ROD)


def giant(t, x, z, y0, y1):
    """A column two by two with a foot and a head."""
    t.fill(x, y0, z, x + 1, y1, z + 1, PILLAR)
    for y, kind, block in ((y0, UP, 'smooth_quartz_slab'), (y1, UNDER, 'smooth_quartz_slab[type=top]')):
        t.fill(x - 1, y, z - 1, x + 2, y, z + 2, block).fill(x, y, z - 1, x + 1, y, z - 1, kind % 'south').fill(x, y, z + 2, x + 1, y, z + 2, kind % 'north')
        t.fill(x - 1, y, z, x - 1, y, z + 1, kind % 'east').fill(x + 2, y, z, x + 2, y, z + 1, kind % 'west').fill(x, y, z, x + 1, y, z + 1, TRIM)
    t.fill(x, y1 - 1, z, x + 1, y1 - 1, z + 1, GOLD)


def portico(k):
    """Broad steps, six columns twelve high, a gable with the town's seal and a terrace behind it."""
    t = Twin(k)
    for i in range(6):
        k.fill(-18, 0, -67 - i, 18, i, -67 - i, FOOT).fill(-18, 1 + i, -67 - i, 18, 1 + i, -67 - i, UP % 'north')
    for x in range(-18, 19):
        for z in range(-91, -72):
            r = math.hypot(x, z - C)
            if r > 17.2:
                k.fill(x, 0, z, x, M - 1, z, FOOT).set(x, M, z, 'polished_tuff' if z == -73 or abs(x) in (0, 18) or (z + 79) % 6 == 0 else FACE)
            if r > 18 or z > -76:
                k.set(x, T, z, 'polished_tuff' if (x + z) % 4 == 0 and (x - z) % 4 == 0 else FACE).set(x, T - 1, z, TRIM if x % 7 in (3, 4) or (z + 79) % 4 == 0 else CU)
    for x in (3, 10, 17):
        giant(t, x, -74, M + 1, 18)
        for z in range(-91, -75):
            for w in (x, x + 1):
                if math.hypot(w, z - C) > 17.2:
                    t.fill(w, 20, z, w, 21, z, TRIM)
    k.fill(-19, 19, -75, 19, 20, -72, TRIM).fill(-19, 21, -75, 19, 21, -72, WALL).fill(-19, 22, -75, 19, 23, -71, TRIM).fill(-19, 22, -71, 19, 22, -71, UNDER % 'north')
    for x in range(-18, 19, 3):
        k.set(x, 21, -72, GOLD)
    for x in (0, 7, 14):
        t.fill(x, 12, -76, x, 21, -76, CHAIN).set(x, 11, -76, LAMP)
    # The gable, two and a half across for each one up.
    for x in range(-20, 21):
        h = (20 - abs(x)) / 2.5
        n = int(h)
        k.fill(x, 24, -75, x, 24 + n, -73, WALL) if n else None
        k.fill(x, 24 + n, -75, x, 24 + n, -71, TRIM)
        k.fill(x, 25 + n, -76, x, 25 + n, -71, CU if h % 1 >= 0.5 else CU + '_slab')
    for x in range(-15, 16):
        if abs(x) > 3 and x % 2:
            k.fill(x, 24, -72, x, 24 + max(0, int((15 - abs(x)) / 3.2)), -72, CU if abs(x) % 4 == 1 else GOLD)
    picture(k, -3, 24, -72, ('..ggg..', '.gcccg.', 'gccwccg', 'gcwwwcg', 'gcw.wcg', '.gw.wg.', '..ggg..'), {'g': GOLD, 'c': CU, 'w': TRIM})
    k.set(0, 34, -73, GOLD).set(0, 33, -73, CU).set(0, 35, -73, ROD)
    # The great door and its frame, blind arches beside it, then seats and planters on the terrace.
    t.fill(3, M + 1, -77, 3, 13, -76, PILLAR).set(3, M + 1, -76, CARVED).set(3, 13, -76, CARVED).fill(0, 14, -77, 4, 14, -76, TRIM).fill(0, 15, -77, 3, 15, -76, CU + '_slab').set(0, 13, -76, GOLD)
    for x in (6, 12):
        t.fill(x, T + 1, -77, x + 2, T + 1, -77, TRIM).fill(x, T + 2, -77, x + 2, T + 2, -77, 'flowering_azalea' if x == 6 else 'azalea').fill(x, T + 1, -77, x + 2, T + 1, -77, 'moss_block')
    t.fill(14, T + 1, -79, 16, T + 1, -79, 'quartz_stairs[facing=south]')
    for i in range(6):
        t.fill(9, 1, -67 - i, 9, 2 + i, -67 - i, TRIM)
    t.set(9, 2, -67, CARVED).set(9, 3, -67, STAND).set(9, 8, -72, CARVED).set(9, 9, -72, STAND)
    # Either recess holds something: west the busts of those who had the chair, all with one face, east the urns of the last vote.
    crown(t, 14, 12, -81, T - 2)
    for x in (4, 10):
        t.set(x, T + 1, -77, CARVED).set(x, T + 2, -77, STAND)
    t.set(9, 5, -103, LAMP)
    for i, z in enumerate(range(-90, -84)):
        if i % 2 == 0:
            k.set(-18, M + 1, z, 'chiseled_tuff').set(-18, M + 2, z, PILLAR).set(-18, M + 3, z, 'player_head[rotation=4]')
        else:
            k.set(-18, M + 1, z, STAND)
        k.set(18, M + 1, z, COLOURS[i] + '_concrete').set(18, M + 2, z, 'decorated_pot[facing=west]')
    k.entrance(0, 1, -67)


def colossus(k, x, speaks):
    """One of the two who sit beside the steps. One speaks with a light in the hand, the other listens with a hand at the ear."""
    z, y, t = -69, 7, lambda *box: k.fill(x + box[0], box[1], z + box[2], x + box[3], box[4], z + box[5], box[6])
    hood, out = 'dark_prismarine', 1 if x < 0 else -1           # out is the side of the steps
    t(-2, 0, -2, 2, 5, 2, FOOT), t(-2, 6, -2, 2, 6, 2, TRIM), t(-2, 1, -2, 2, 1, 2, 'chiseled_tuff_bricks'), t(-1, 2, 2, 1, 5, 2, TRIM), t(0, 4, 2, 0, 4, 2, CARVED)
    t(-2, y, -2, 2, y + 6, -2, TRIM), t(-1, y + 7, -2, 1, y + 7, -2, GOLD), t(-2, y, -1, 2, y + 1, 0, TRIM), t(0, y, 1, 0, y + 1, 1, hood), t(-1, y + 2, -1, 1, y + 2, 1, CU)
    for s in (-1, 1):
        t(s, y, 1, s, y + 1, 1, CU), t(s, y, 2, s, y, 2, CU + '_slab'), t(2 * s, y + 2, -1, 2 * s, y + 2, 1, TRIM), t(2 * s, y + 3, 0, 2 * s, y + 5, 0, CU)
    t(-1, y + 3, -1, 1, y + 5, 0, COPPER), t(-1, y + 5, -1, 1, y + 5, 0, CU), t(0, y + 4, 0, 0, y + 4, 0, GOLD), t(-out * 2, y + 3, 1, -out * 2, y + 3, 1, TRIM)
    t(-1, y + 6, -1, 1, y + 8, 1, TRIM), t(-1, y + 6, -1, 1, y + 8, -1, hood), t(-1, y + 8, -1, 1, y + 8, 1, hood), t(-1, y + 9, -1, 1, y + 9, 0, hood + '_slab')
    for s in (-1, 1):
        t(s, y + 6, 0, s, y + 7, 0, hood), t(s, y + 7, 1, s, y + 7, 1, FOOT)
    if speaks:
        t(0, y + 6, 1, 0, y + 6, 1, FOOT), t(out * 3, y + 5, 0, out * 3, y + 7, 0, CU), t(out * 3, y + 8, 0, out * 3, y + 8, 0, TRIM), t(out * 3, y + 9, 0, out * 3, y + 9, 0, STAND)
    else:
        t(out * 3, y + 5, 0, out * 3, y + 6, 0, CU), t(out * 2, y + 7, 0, out * 3, y + 7, 0, TRIM), t(out * 2, y + 7, 1, out * 2, y + 8, 1, TRIM)


def wing(k):
    """Both wings from outside: a foot of tuff, eight bays between pilasters, a cornice and a steep roof with round dormers."""
    t = Twin(k)
    t.fill(19, 0, -111, 30, M, -79, FOOT).fill(20, M, -110, 29, M, -80, FACE)
    t.fill(30, M + 1, -111, 30, T - 1, -79, WALL).fill(19, M + 1, -111, 30, T - 1, -111, WALL).fill(19, M + 1, -111, 19, T, -79, WALL).fill(19, M + 1, -79, 30, T - 1, -79, WALL)
    for y, block in ((0, FOOT), (1, FOOT), (2, 'polished_tuff_slab'), (G, TRIM), (T - 1, UNDER % 'west'), (T, TRIM), (T + 1, CU + '_slab')):
        t.fill(31, y, -112, 31, y, -80, block).fill(19, y, -112, 30, y, -112, UNDER % 'south' if y == T - 1 else block)
    for i in range(9):
        z = -111 + 4 * i
        t.fill(31, 1, z, 31, M, z, FOOT).fill(31, M + 1, z, 31, T - 2, z, PILLAR)
        for y in (M + 1, G - 1, G + 1, T - 2):
            t.set(31, y, z, CARVED)
    for i in range(8):
        z = -109 + 4 * i
        t.fill(30, 9, z - 1, 30, 12, z + 1, GLASS).set(30, 13, z, GLASS).set(30, 13, z - 1, UNDER % 'north').set(30, 13, z + 1, UNDER % 'south').fill(31, 8, z - 1, 31, 8, z + 1, UNDER % 'west').fill(31, 14, z - 1, 31, 14, z + 1, 'smooth_quartz_slab[type=top]')
        t.fill(30, 17, z - 1, 30, 19, z + 1, GLASS).fill(31, 20, z - 1, 31, 20, z + 1, 'smooth_quartz_slab[type=top]').set(31, 16, z, 'smooth_quartz_slab[type=top]').fill(29, 3, z - 1, 29, 4, z + 1, 'gray_concrete').fill(30, 3, z - 1, 30, 4, z + 1, BARS)
    # The end that looks north.
    for x in (19, 22, 27, 30):
        t.fill(x, 1, -112, x, M, -112, FOOT).fill(x, M + 1, -112, x, T - 2, -112, PILLAR).set(x, M + 1, -112, CARVED).set(x, T - 2, -112, CARVED)
    t.fill(23, 9, -111, 26, 13, -111, GLASS).fill(24, 14, -111, 25, 14, -111, GLASS).fill(23, 17, -111, 26, 19, -111, GLASS).fill(23, 8, -112, 26, 8, -112, UNDER % 'south')
    # The roof.
    for j, s in ((1, 0), (2, 0), (3, 1), (4, 1), (5, 2)):
        t.fill(30 - s, T + j, -111 + s, 30 - s, T + j, -79, CU).fill(19 + s, T + j, -111 + s, 19 + s, T + j, -79, CU).fill(19 + s, T + j, -111 + s, 30 - s, T + j, -111 + s, CU)
        if j in (3, 5):
            t.fill(31 - s, T + j, -112 + s, 31 - s, T + j, -79, CU + '_stairs[facing=west]').fill(18 + s, T + j, -112 + s, 18 + s, T + j, -79, CU + '_stairs[facing=east]').fill(18 + s, T + j, -112 + s, 31 - s, T + j, -112 + s, CU + '_stairs[facing=south]')
    t.fill(22, T + 6, -108, 27, T + 6, -79, CU).fill(22, T + 7, -108, 27, T + 7, -108, BARS).fill(22, T + 7, -108, 22, T + 7, -80, BARS).fill(27, T + 7, -108, 27, T + 7, -80, BARS).set(22, T + 7, -108, GOLD).set(27, T + 7, -108, GOLD)
    for i in (1, 3, 5):
        z = -107 + 4 * i
        t.fill(28, T + 1, z - 1, 31, T + 4, z + 1, TRIM).set(31, T + 3, z, GLASS).set(30, T + 3, z, GLOW).fill(28, T + 5, z - 1, 31, T + 5, z + 1, CU + '_slab').set(31, T + 5, z, CU)


def tower(k):
    """The towers in front. Both have four dials: the west one tells the hour, the east one the way."""
    t, X, Z = Twin(k), 25, -73

    def sides(h, fn):
        """Runs something for each side: put(u, y, block, d) with u along it and d how far out."""
        for side in ('south', 'east', 'north', 'west'):
            dx, dz = {'south': (0, 1), 'east': (1, 0), 'north': (0, -1), 'west': (-1, 0)}[side]
            fn(side, lambda u0, y0, u1, y1, block, d=0, dx=dx, dz=dz: t.fill(X + dx * (h + d) + dz * u0, y0, Z + dz * (h + d) - dx * u0, X + dx * (h + d) + dz * u1, y1, Z + dz * (h + d) - dx * u1, block))
    t.fill(X - 6, 0, Z - 6, X + 6, 1, Z + 6, FOOT).ring(X - 5, 1, Z - 5, X + 5, M, Z + 5, FOOT).ring(X - 6, 2, Z - 6, X + 6, 2, Z + 6, 'polished_tuff_slab').air(X - 4, 1, Z - 4, X + 4, 2, Z + 4)
    t.ring(X - 5, M + 1, Z - 5, X + 5, T - 1, Z + 5, WALL)
    for f in (M, G, T):
        t.fill(X - 4, f, Z - 4, X + 4, f, Z + 4, FACE if f == T else WOOD)
    t.ring(X - 5, T, Z - 5, X + 5, T, Z + 5, TRIM).ring(X - 6, T, Z - 6, X + 6, T, Z + 6, TRIM).ring(X - 6, T + 1, Z - 6, X + 6, T + 1, Z + 6, CU + '_slab')

    def low(side, put):
        for u in (-5, -4, 4, 5):
            put(u, 1, u, M, FOOT, 1), put(u, M + 1, u, T - 2, PILLAR if abs(u) == 5 else WALL, 1)
        put(-6, T - 1, 6, T - 1, UNDER % BACK[side], 1), put(-3, G, 3, G, TRIM, 1)
        if side != 'north':
            put(-1, 9, 1, 12, GLASS), put(0, 13, 0, 13, GLASS), put(-1, 8, 1, 8, UNDER % BACK[side], 1), put(-2, 14, 2, 14, 'smooth_quartz_slab[type=top]', 1), put(-1, 17, 1, 19, GLASS), put(-2, 8, -2, 13, TRIM), put(2, 8, 2, 13, TRIM)
    sides(5, low)
    # The stage with the dials, then an open one to look out from.
    t.ring(X - 4, T + 1, Z - 4, X + 4, D - 1, Z + 4, WALL).fill(X - 5, D, Z - 5, X + 5, D, Z + 5, TRIM)

    def dial(side, put):
        for u in (-4, -3, 3, 4):
            put(u, T + 1, u, D - 2, PILLAR if abs(u) == 4 else TRIM, 1)
        put(-5, D - 1, 5, D - 1, UNDER % BACK[side], 1)
        for u in range(-3, 4):
            for v in range(-3, 4):
                r = math.hypot(u, v)
                if r <= 3.4:
                    put(u, T + 6 + v, u, T + 6 + v, GOLD if r > 2.6 else 'white_concrete', 1)
        put(-1, T + 1, 1, T + 1, TRIM, 1)
        put(0, D + 1, 0, D + 1, 'calcite_wall', 1), put(-4, D + 1, 4, D + 1, 'calcite_wall', 1), put(-5, D + 1, -5, D + 1, CARVED, 1)
        for u in (-4, -3, 3, 4):
            put(u, D + 1, u, D + 6, PILLAR if abs(u) == 3 else TRIM)
        put(-2, D + 6, -2, D + 6, UNDER % {'south': 'west', 'east': 'south', 'north': 'east', 'west': 'north'}[side]), put(2, D + 6, 2, D + 6, UNDER % {'south': 'east', 'east': 'north', 'north': 'west', 'west': 'south'}[side])
        put(-4, D + 7, 4, D + 7, TRIM), put(-5, D + 7, 5, D + 7, UNDER % BACK[side], 1), put(-5, D + 8, 5, D + 8, CU + '_slab', 1)
    sides(4, dial)
    t.fill(X - 3, D + 7, Z - 3, X + 3, D + 7, Z + 3, CU).fill(X - 4, D + 8, Z - 4, X + 4, D + 8, Z + 4, CU).dome(X, D + 9, Z, 4, CU, ribs=8, rib=TRIM, squash=1.3).fill(X, D + 14, Z, X, D + 15, Z, COPPER).set(X, D + 16, Z, GOLD).fill(X, D + 17, Z, X, D + 18, Z, ROD)
    for dx in (-5, 5):
        for dz in (-5, 5):
            t.set(X + dx, D + 8, Z + dz, CARVED).set(X + dx, D + 9, Z + dz, GOLD)
    t.spiral(X + 1, Z + 1, 1, D, 'smooth_quartz_slab', COPPER, r=2, turn=0.125)
    for y in range(3, D, 4):
        t.set(X + 1, y, Z + 1, GLOW)
    for f in (M, G, T, D):
        for x, z, r, a in around(X + 1, Z + 1, 2.4, 3.3):
            if not (165 if f != M else 95) < a < (285 if f != M else 200) and abs(x - X) < (4 if f < T else 3) and abs(z - Z) < (4 if f < T else 3):
                t.set(x, f + 1, z, BARS)
        t.set(X - 3, f + (8 if f == M else 7), Z - 3, LAMP) if f != T else t.set(X - 3, D - 1, Z - 3, LAMP)
    # Doors: the street, the wing on two floors and the terrace.
    t.air(X - 1, 1, Z + 5, X + 1, 4, Z + 6).fill(X - 2, 1, Z + 6, X - 2, 5, Z + 6, TRIM).fill(X + 2, 1, Z + 6, X + 2, 5, Z + 6, TRIM).fill(X - 2, 5, Z + 6, X + 2, 5, Z + 6, TRIM).set(X, 5, Z + 6, GOLD).fill(X - 1, 0, Z + 4, X + 1, 0, Z + 6, FACE)
    t.air(X - 3, M + 1, Z - 6, X - 1, M + 4, Z - 5).air(X - 3, T + 1, Z - 1, X - 6, T + 3, Z + 1).fill(X - 6, T, Z - 1, X - 5, T, Z + 1, FACE).fill(X + 3, G + 1, Z - 6, X + 4, G + 3, Z - 5, 'air')
    # The porter below, petitions over him and the works behind the dials on top.
    for f, top in ((M, G - 1), (G, T - 1)):
        for dz in (-4, -2, 2, 4):
            t.fill(X - 4, f + 1, Z + dz, X - 4, top, Z + dz, 'stripped_dark_oak_log[axis=y]')
            t.fill(X + 4, f + 1, Z + dz, X + 4, top, Z + dz, 'stripped_dark_oak_log[axis=y]') if f == M or dz != -4 else None
        t.fill(X + 4, f + 1, Z + 3, X + 4, top, Z + 3, WOOD)
    t.fill(X - 4, M + 1, Z - 1, X - 4, M + 1, Z + 1, 'dark_oak_stairs[facing=west]').fill(X + 4, M + 1, Z - 1, X + 4, M + 1, Z + 1, 'dark_oak_stairs[facing=east]')
    t.fill(X - 4, G + 1, Z - 1, X - 4, G + 1, Z + 1, 'barrel[facing=east]').fill(X - 1, G + 1, Z - 4, X + 1, G + 3, Z - 4, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true]').set(X - 4, G + 2, Z, STAND).set(X - 2, G + 1, Z + 4, 'lectern[facing=north]')
    t.wheel(X - 3, T + 6, Z, 2.4, 'x', COPPER, CU, GOLD).wheel(X, T + 6, Z - 3, 2.4, 'z', COPPER, CU, GOLD)
    for s in (-1, 1):
        k.entrance(s * X, 1, Z + 6)


def dials(k):
    """What the dials show and what hangs over the people on top: a bell in the west, a light in the east."""
    for s in (-1, 1):
        for dx, dz in ((5, 0), (-5, 0), (0, 5), (0, -5)):
            for u, v, block in (((0, 0, BLACK), (0, 1, BLACK), (0, 2, BLACK), (1, 0, BLACK)) if s < 0 else ((0, 0, GOLD), (0, 1, CU), (0, 2, GOLD), (0, -1, CU), (0, -2, CU), (1, 0, CU), (2, 0, CU), (-1, 0, CU), (-2, 0, CU))):
                w = u * (1 if dz > 0 or dx < 0 else -1)
                k.set(s * 25 + dx + (w if dz else 0), T + 6 + v, -73 + dz + (w if dx else 0), block)
    k.fill(-26, D + 4, -74, -24, D + 4, -72, GOLD).fill(-26, D + 5, -74, -24, D + 5, -72, 'air').set(-25, D + 5, -73, GOLD).set(-25, D + 6, -73, CHAIN).set(-25, D + 3, -73, 'polished_blackstone')
    k.ring(-26, D + 5, -74, -24, D + 5, -72, 'air').fill(-25, D + 4, -73, -25, D + 5, -73, GOLD)
    k.fill(24, D + 5, -74, 26, D + 5, -72, COPPER).set(25, D + 6, -73, CHAIN).fill(24, D + 4, -74, 26, D + 4, -72, GLOW)


def factions(k):
    """The west wing: a vaulted hall with eight alcoves, each with a seat, two banners and a window in its own colour, and a walk over them."""
    for i, colour in enumerate(COLOURS):
        z = -109 + 4 * i
        k.fill(-30, 9, z - 1, -30, 12, z + 1, colour + '_stained_glass').set(-30, 13, z, colour + '_stained_glass').fill(-29, M + 1, z - 1, -29, M + 1, z + 1, 'dark_oak_stairs[facing=west]').fill(-28, M + 1, z - 1, -27, M + 1, z + 1, colour + '_carpet')
        k.fill(-29, 14, z - 1, -27, 14, z + 1, TRIM).set(-28, 14, z, GLOW).set(-27, 13, z - 1, UNDER % 'north').set(-27, 13, z + 1, UNDER % 'south')
        k.set(-28, 12, z - 1, colour + '_wall_banner[facing=south]').set(-28, 12, z + 1, colour + '_wall_banner[facing=north]')
        k.fill(-26, M, z - 1, -26, M, z + 1, colour + '_glazed_terracotta[facing=east]')
        if i < 7:
            k.fill(-29, M + 1, z + 2, -27, 14, z + 2, TRIM).fill(-26, M + 1, z + 2, -26, 14, z + 2, PILLAR).set(-26, M + 1, z + 2, CARVED).set(-26, 14, z + 2, CARVED).set(-26, 12, z + 2, GOLD)
    k.fill(-29, G, -110, -26, G, -80, TRIM).fill(-26, G + 1, -110, -26, G + 1, -80, BARS).fill(-20, G, -110, -20, G, -80, TRIM)
    k.vault(-29, -110, -20, -80, 19, FACE, axis='z', ribs=4, rib=CU).fill(-24, M, -110, -22, M, -80, 'polished_blackstone').fill(-23, M, -110, -23, M, -80, CU)
    k.fill(-24, M + 1, -110, -22, M + 1, -80, 'cyan_carpet')
    for z in (-107, -99, -91, -83):
        crown(k, -24, 14, z, 22)
        # Between the doors of the inner wall a seat under a panel with the arms of all eight.
        if z != -107 and z != -83:
            for d in (-3, 3):
                k.fill(-20, M + 1, z + d - 1, -20, M + 1, z + d + 1, 'dark_oak_stairs[facing=east]') if z + d != -94 else None
    for z in (-104, -100, -97, -91, -88, -85):
        k.fill(-20, M + 2, z, -20, 14, z, PILLAR).set(-20, M + 1, z, CARVED).set(-20, 14, z, CARVED)
    k.fill(-21, G, C - 2, -21, G, C + 2, TRIM).fill(-21, G + 1, C - 2, -21, G + 1, C + 2, BARS).set(-21, G - 1, C - 2, LAMP).set(-21, G - 1, C + 2, LAMP)
    k.mark('faction_alcove_first', -28, M + 1, -109).mark('faction_alcove_last', -28, M + 1, -81)


def land_office(k):
    """The east wing: below the cornerstone before a model of a settlement and the committee's table, above the clerks' library and the room of the chair."""
    k.fill(20, G - 1, -110, 29, G, -80, WOOD).fill(20, T, -110, 29, T, -80, TRIM)
    for z in range(-109, -80, 4):
        k.fill(20, G - 2, z + 2, 29, G - 2, z + 2, 'stripped_dark_oak_log[axis=x]').fill(20, T - 1, z + 2, 29, T - 1, z + 2, 'stripped_dark_oak_log[axis=x]').set(24, G - 2, z, LAMP).set(22, T - 1, z, LAMP).set(27, G - 2, z, LAMP).set(26, T - 1, z, LAMP)
    k.fill(20, M, -110, 29, M, -80, 'stripped_dark_oak_wood[axis=x]').fill(21, M, -109, 28, M, -81, WOOD)
    # The model: a river, a road and the roofs of a town that is not there yet.
    k.fill(24, M + 1, -97, 28, M + 1, -90, WOOD).ring(24, M + 1, -97, 28, M + 1, -90, 'stripped_dark_oak_wood[axis=y]')
    for x in range(24, 29):
        for z in range(-97, -89):
            river = abs(x - 25.5 - 1.3 * math.sin((z + 97) * 0.8)) < 0.6
            k.set(x, M + 2, z, 'light_blue_carpet' if river else 'green_carpet' if (x * 3 + z * 5) % 7 else 'lime_carpet')
    for x, z, block in ((27, -96, 'smooth_quartz_slab'), (28, -94, 'brick_slab'), (27, -93, 'smooth_quartz_slab'), (24, -92, 'brick_slab'), (28, -91, CU + '_slab'), (24, -96, 'potted_azalea_bush'), (27, -91, 'brick_slab'), (28, -97, 'potted_oak_sapling'), (24, -90, 'white_candle[candles=1,lit=true]')):
        k.set(x, M + 2, z, block)
    k.station('settlement_cornerstone', 26, M + 1, -87, 'south').mark('land_model', 22, M + 1, -93)
    k.rug(24, -86, 28, -83, M + 1, 'cyan', 'white')
    for z in (-105, -101, -97, -89, -85, -81):
        k.fill(29, M + 1, z - 1, 29, M + 1, z + 1, 'barrel[facing=west]').set(29, M + 2, z, 'potted_fern' if z % 8 == 7 else 'white_candle[candles=2,lit=true]')
    # On the long wall the map of the country with the town in gold, between posts under the beams.
    for z in (-103, -99, -91, -84):
        k.fill(20, M + 1, z, 20, G - 3, z, 'stripped_dark_oak_log[axis=y]')
    picture(k, 19, M + 2, -90, ('ssshhy', 'sslhly', 'slllyy', 'rrgrrl', 'sllrll', 'ssllrh'), {'s': 'light_blue_terracotta', 'l': 'green_terracotta', 'h': 'lime_terracotta', 'y': 'yellow_terracotta', 'r': 'cyan_terracotta', 'g': GOLD}, axis='z')
    k.fill(20, M + 1, -90, 20, M + 1, -85, 'dark_oak_slab').set(20, M + 1, -98, 'cartography_table').set(20, M + 1, -97, 'barrel[facing=up]').set(20, M + 2, -97, STAND)
    for z in (-105, -102):
        k.fill(20, M + 1, z, 20, M + 3, z + 1, 'chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_3_occupied=true,slot_5_occupied=true]')
    # The committee's room behind an arch.
    k.fill(20, M + 1, -100, 29, G - 2, -100, WOOD).fill(21, M + 1, -100, 23, M + 4, -100, 'air').fill(25, M + 3, -100, 28, M + 5, -100, 'glass_pane')
    k.table(24, M + 1, -107, 2, 5, 'dark_oak')
    for z in range(-107, -102):
        k.set(23, M + 1, z, 'dark_oak_stairs[facing=west]').set(26, M + 1, z, 'dark_oak_stairs[facing=east]')
    k.set(24, M + 2, -105, 'white_candle[candles=3,lit=true]').set(25, M + 2, -103, 'flower_pot').fill(23, M + 1, -110, 26, M + 2, -110, 'bookshelf').fill(28, M + 1, -110, 29, M + 3, -110, 'bookshelf')
    # The clerks' library over it and the room of whoever holds the chair.
    for z in range(-107, -88, 4):
        k.fill(27, G + 1, z, 29, G + 3, z, 'bookshelf').fill(27, G + 4, z, 29, G + 4, z, 'dark_oak_slab').set(27, G + 2, z, 'chiseled_bookshelf[facing=west,slot_1_occupied=true,slot_2_occupied=true,slot_4_occupied=true]')
    for z in range(-109, -88, 4):
        k.set(29, G + 1, z, 'dark_oak_stairs[facing=east]')
    k.fill(24, G + 1, -106, 24, G + 1, -98, DESK).set(24, G + 2, -105, 'white_candle[candles=2,lit=true]').set(24, G + 2, -99, 'white_candle[candles=2,lit=true]').set(24, G + 2, -102, 'potted_fern')
    for z in range(-106, -97, 2):
        k.set(23, G + 1, z, 'dark_oak_stairs[facing=west]').set(25, G + 1, z, 'dark_oak_stairs[facing=east]')
    k.fill(22, G + 1, -109, 26, G + 1, -107, 'cyan_carpet').fill(21, G + 1, -96, 26, G + 1, -91, 'cyan_carpet')
    k.fill(20, G + 1, -89, 29, T - 1, -89, WOOD).fill(22, G + 1, -89, 23, G + 3, -89, 'air').fill(20, G + 1, -88, 29, G + 1, -80, 'cyan_carpet')
    k.fill(24, G + 1, -84, 27, G + 1, -84, DESK).set(25, G + 1, -83, 'quartz_stairs[facing=south]').set(24, G + 2, -84, STAND).set(27, G + 2, -84, 'potted_white_tulip').set(26, G + 2, -84, 'bell[attachment=floor,facing=north]')
    k.fill(25, G + 1, -80, 27, G + 3, -80, 'bookshelf').fill(20, G + 1, -86, 20, G + 1, -83, 'dark_oak_stairs[facing=west]').set(29, G + 1, -86, 'decorated_pot').fill(24, G + 4, -80, 28, G + 6, -80, 'green_glazed_terracotta[facing=north]')
    k.fill(20, G + 1, -109, 20, G + 3, -98, 'bookshelf').fill(20, G + 4, -109, 20, G + 4, -98, 'dark_oak_slab')
    for z in range(-109, -96, 4):
        k.fill(20, G + 1, z, 20, T - 2, z, 'stripped_dark_oak_log[axis=y]').set(20, G + 2, z + 2, 'chiseled_bookshelf[facing=east,slot_1_occupied=true,slot_2_occupied=true,slot_4_occupied=true]') if z < -97 else None
        k.set(28, G + 5, z + 2, STAND)
    k.fill(20, G + 1, C - 1, 20, G + 3, C + 1, 'air')
    # A painting of this very house over the bench.
    picture(k, 19, G + 3, -87, ('bbbgbbb', 'bbgggbb', 'bgggggb', 'bwwwwwb'), {'b': 'light_blue_concrete', 'g': CU, 'w': TRIM}, axis='z')


def doors(k):
    """The ways between the chamber, the wings and the portico."""
    t = Twin(k)
    t.fill(15, M, C - 1, 19, M, C + 1, FACE).fill(18, M + 1, C - 2, 18, M + 5, C - 2, TRIM).fill(18, M + 1, C + 2, 18, M + 5, C + 2, TRIM).fill(18, M + 5, C - 1, 18, M + 5, C + 1, TRIM).air(15, M + 1, C - 1, 19, M + 4, C + 1)
    t.fill(15, G, C - 1, 19, G, C + 1, TRIM).fill(18, G, C - 2, 18, G + 4, C - 2, TRIM).fill(18, G, C + 2, 18, G + 4, C + 2, TRIM).fill(18, G + 4, C - 2, 18, G + 5, C + 2, TRIM).air(15, G + 1, C - 1, 19, G + 3, C + 1)
    t.air(19, M + 1, -83, 19, M + 4, -81).fill(18, M + 1, -84, 18, M + 5, -84, PILLAR).fill(18, M + 1, -80, 18, M + 5, -80, PILLAR).fill(18, M + 6, -84, 18, M + 6, -80, TRIM).set(18, M + 6, -82, GOLD).fill(18, M + 7, -84, 18, M + 7, -80, CU + '_slab')


def lofts(k):
    """Closes the gaps beside the chamber and the hollow over the western vault. Over the land office is the loft where the house puts what it is ashamed of."""
    for s in (-1, 1):
        k.set(s * 17, T + 1, -80, CARVED).set(s * 17, T + 2, -80, STAND)
        for z in (-103, -95, -87):
            k.fill(s * 28, T + 5, z - 1, s * 28, T + 5, z + 1, CU)
        k.fill(s * 19, 2, -76, s * 19, M, -70, FOOT).fill(s * 19, M + 1, -71, s * 19, M + 1, -70, TRIM).fill(s * 18, M + 1, C + 3, s * 18, T - 2, C + 3, PILLAR)
        for x in range(14, 19):
            for z in range(-105, -91):
                if math.hypot(x, z - C) > 17.3 and not near_turret(x, z, 3.45):
                    k.soft(s * x, T, z, TRIM)
    for y, a in ((T + 1, 20), (T + 2, 20), (T + 3, 21), (T + 4, 21), (T + 5, 22)):
        for x in range(a, 50 - a):
            for z in range(-110 + a - 20, -78):
                k.soft(-x, y, z, CU)
                k.soft(-x, T, z, CU)
    # The door on the roof walk and what stands behind it.
    k.air(19, T + 1, -83, 20, T + 3, -82).fill(19, T + 1, -84, 19, T + 3, -84, PILLAR).fill(19, T + 1, -81, 19, T + 3, -81, PILLAR).fill(19, T + 4, -84, 19, T + 4, -81, TRIM)
    k.sign(18, T + 2, -84, 'dark_oak_wall_sign[facing=west]', 'THE LOFT', 'Old votes, old', 'chairs. Nothing', 'to see')
    for z in (-105, -98, -91, -84):
        k.set(25, T + 5, z, LAMP)
    for i, z in enumerate((-107, -103, -99, -95, -91, -87)):
        k.fill(20, T + 1, z, 20, T + 2, z + 2, 'barrel[facing=east]').set(21, T + 1, z + i % 3, 'barrel[facing=up]').set(21, T + 1, z - 1, COLOURS[i] + '_banner[rotation=12]')
    for x, z, way in ((27, -92, 'west'), (26, -92, 'north'), (27, -91, 'south'), (27, -93, 'east'), (26, -99, 'west'), (27, -99, 'south'), (27, -98, 'west'), (29, -82, 'west'), (28, -81, 'north')):
        k.set(x, T + 1, z, 'dark_oak_stairs[facing=%s]' % way)
    k.set(27, T + 2, -92, 'dark_oak_stairs[facing=east,half=top]').set(27, T + 2, -99, 'dark_oak_stairs[facing=north,half=top]')
    k.fill(23, T + 1, -109, 25, T + 1, -109, FOOT).set(24, T + 2, -109, 'mossy_cobblestone').set(24, T + 3, -109, 'mossy_cobblestone_slab').set(23, T + 2, -109, STAND).set(25, T + 2, -109, STAND)
    k.sign(26, T + 1, -108, 'dark_oak_sign[rotation=0]', 'THE FIRST STONE', 'Spare. Do not', 'show it to the', 'other one').mark('loft', 24, T + 1, -106)


def signs(k):
    """Words at the doors and where somebody has to choose a way."""
    out, way = 'dark_oak_wall_sign[facing=%s]', 'dark_oak_sign[rotation=0]'
    k.sign(-16, 3, -67, out % 'south', 'THE ASSEMBLY', 'Council, votes', 'and factions').sign(16, 3, -67, out % 'south', 'THE ASSEMBLY', 'All may listen.', 'Mind the steps.')
    k.sign(-22, 3, -67, out % 'south', 'FACTIONS', 'Eight alcoves', 'up the stairs').sign(22, 3, -67, out % 'south', 'LAND OFFICE', 'Settlements', 'up the stairs')
    k.sign(2, M + 2, -76, out % 'west', 'THE CHAMBER', 'Quiet while the', 'house sits').sign(-2, M + 2, -76, out % 'east', 'THE GALLERY', 'Stairs in both', 'wings, far end')
    k.sign(-9, M + 2, -100, way, 'THE CHARTER', 'Read it before', 'you sign it').sign(2, 1, -90, way, 'THE FIRST STONE', 'It was here', 'before the maps')
    for x, z, to in ((-20, -105, 'west'), (20, -109, 'east')):
        k.sign(x, M + 2, z, out % to, 'STAIRS', 'Up: gallery,', 'roof and dome', 'Down: crypt')
    for i, colour in enumerate(COLOURS[:7]):
        k.sign(-25, M + 3, -107 + 4 * i, out % 'east', 'ALCOVE %d' % (i + 1), 'The %s seat' % colour)
    k.sign(-25, M + 3, -80, out % 'north', 'ALCOVE 8', 'The white seat').sign(21, M + 2, -84, out % 'east', 'LAND OFFICE', 'Lay the stone', 'to found a town')
    k.sign(24, M + 2, -99, out % 'south', 'COMMITTEE', 'Knock and wait').sign(24, G + 2, -90, out % 'north', 'THE CHAIR', 'By appointment')
    k.marker('faction_hall.door', 0, 1, -66, 'south')


def main():
    k = Work('capitol_faction_hall')
    rotunda(k)
    crypt(k)
    chamber(k)
    gallery(k)
    dome(k)
    wing(k)
    portico(k)
    factions(k)
    land_office(k)
    tower(k)
    dials(k)
    turret(k)
    doors(k)
    colossus(k, -16, True)
    colossus(k, 16, False)
    signs(k)
    lofts(k)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
