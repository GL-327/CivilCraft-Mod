"""The post office on Exchange Square: three parcels piled up in a hurry, tied with ribbon and stamped, with a bow on the topmost. Letters go up a stair in the middle, parcels
come down round it on a chute. Pigeon holes on every floor and at the very top the real ones."""

import math
import sys

from capitol_west import BARS, BLACK, CHAIN, COPPER, CU, FACE, FOOT, GLASS, GLOW, GOLD, LAMP, PILLAR, SIDES, STAND, TRIM, Work, around, facing
from joinery import letters

X, Z = -53, 27                              # the middle of the lowest parcel
CX, CZ = X + 1, Z + 1                       # the stair, the chute round it and the second parcel
F, S, T = 9, 18, 27                         # the floors above: sorting gallery, lost letters, pigeon loft
WOOD, DESK = 'dark_oak_planks', 'dark_oak_slab[type=top]'
KRAFT, FOLD = 'smooth_sandstone', 'cut_sandstone'
SIGN = 'dark_oak_wall_sign[facing=%s]'
HOLES = 'chiseled_bookshelf[facing=%s]', 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_2_occupied=true]', 'chiseled_bookshelf[facing=%s,slot_1_occupied=true,slot_3_occupied=true,slot_4_occupied=true]'
PACKS = 'dried_kelp_block', 'barrel[facing=up]', 'hay_block', 'white_wool', 'note_block', 'packed_mud', 'light_blue_wool'
INK = {'b': 'light_blue', 'B': 'blue', 'w': 'white', 'y': 'yellow', 'o': 'orange', 'r': 'red', 'g': 'green', 'l': 'lime', 'p': 'pink', 'm': 'magenta', 'u': 'purple', 'c': 'cyan', 'n': 'brown', 'k': 'black', 'G': 'gray'}
# A boat, a sunset, a tree, a mountain, a kiln, a pair of lungs, a flower and a night with a moon.
STAMPS = ('bwb bww bwb nnn BBB', 'bbb byb yoy oro BBB', 'bgb ggg ggg bnb lll', 'bbb bwb wGw GGG lll', 'kkk kok oro kok nnn', 'prp rpr rmr rmr ppp', 'brb ryr brb bgb lgl', 'BBB ByB BBB wBB uuu')


def hole(k, way):
    return k.rng.choice(HOLES) % way


def base(k):
    """The lowest parcel: pale paper, black ribbon with a gold thread, a stamp with a picture in glass in every corner and the label over the door."""
    n = 0
    for i, side in enumerate(SIDES):
        front = side == 'north'
        for u in range(-9, 10):
            a, x9, x8, x7 = abs(u), facing(X, Z, side, u, 9), facing(X, Z, side, u, 8), facing(X, Z, side, u, 7)
            for y in range(S + 1):
                low, upper = y - 2, y - F - 1
                j = low if y < F else upper
                stamp = 3 <= a <= 7 and 0 <= j <= 6 and not (front and y > F)
                pane = stamp and 4 <= a <= 6 and 1 <= j <= 5
                out = None
                if y < 2:
                    out = FOOT
                elif y == S:
                    out = TRIM
                elif front and y > F and a < 9:
                    out = (GOLD if a == 8 else TRIM) if y < S - 1 else None
                elif a <= 1 and a < 9:
                    out = GOLD if u == 0 else BLACK
                elif y == F:
                    out = BLACK
                elif stamp and not pane and (a + j) % 2:
                    out = TRIM
                if out:
                    k.set(x9[0], y, x9[1], out)
                if a <= 8 and y < S:
                    picture = STAMPS[(2 * i + (u > 0) + (3 if y > F else 0)) % 8].split()
                    k.set(x8[0], y, x8[1], TRIM if a == 8 or y == F else INK[picture[5 - j][int(u) - 4 if u > 0 else u + 6]] + '_stained_glass' if pane else FACE)
                if a <= 7 and 0 < y < S and y != F and not (3 <= a <= 7 and not (front and y > F)):
                    k.set(x7[0], y, x7[1], WOOD if y in (1, F + 1) or a > 6 or front and y < F else TRIM if y in (F - 1, S - 1) else hole(k, {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[side]))
                elif 3 <= a <= 6 and y in (1, 2):
                    k.set(x7[0], y, x7[1], WOOD)
                elif 3 <= a <= 6 and y == F + 1:
                    k.set(x7[0], y, x7[1], DESK)
    for x in range(X - 8, X + 9):
        for z in range(Z - 8, Z + 9):
            r, tie = math.hypot(x - CX, z - CZ), abs(x - X) <= 1 or abs(z - Z) <= 1
            k.set(x, 0, z, 'polished_diorite' if (x // 2 + z // 2) % 2 else FOOT)
            if max(abs(x - X), abs(z - Z)) <= 7 and r > 4.8:
                k.set(x, F, z, TRIM if r <= 5.7 else WOOD)
            k.set(x, S, z, (GOLD if x == X or z == Z else BLACK) if tie else FACE)
            if max(abs(x - X), abs(z - Z)) == 8:
                k.set(x, S + 1, z, BARS)
    letters(k, X + 7, F + 2, Z - 10, 'POST', BLACK, 'north')
    # The front door under a small awning, the side door through the ribbon, a pillar box on both corners.
    for side, d, high in (('north', 10, 4), ('west', 9, 3)):
        for out in (7, 8, 9):
            for u in (-2, -1, 0, 1, 2):
                x, z = facing(X, Z, side, u, out)
                if abs(u) < 2:
                    k.air(x, 1, z, x, high, z).set(x, high + 1, z, BLACK if u or out < 9 else GOLD).set(x, 0, z, BLACK)
                elif out == 9:
                    k.fill(x, 1, z, x, F - 2 if d == 10 else high + 1, z, BLACK)
    k.fill(X - 3, 6, Z - 10, X + 3, 6, Z - 10, 'waxed_oxidized_cut_copper_stairs[facing=south]')
    k.set(X, 4, Z - 8, LAMP).entrance(X, 1, Z - 9).entrance(X - 9, 1, Z)
    for x in (X - 8, X + 8):
        k.set(x, 1, Z - 10, CU).set(x, 2, Z - 10, 'waxed_oxidized_chiseled_copper').set(x, 3, Z - 10, 'waxed_oxidized_cut_copper_slab')
    for x in (X - 8, X + 8):
        for z in (Z - 8, Z + 8):
            k.set(x, S + 1, z, TRIM).set(x, S + 2, z, STAND)


def second(k):
    """The second parcel, in brown paper with a verdigris ribbon. North a clock with its works behind it, west the hatch where parcels are pulled in."""
    for side in SIDES:
        for u in range(-7, 8):
            a, x7, x6 = abs(u), facing(CX, CZ, side, u, 7), facing(CX, CZ, side, u, 6)
            for y in range(S + 1, T + 1):
                pane = side != 'north' and 3 <= a <= 4 and S + 3 <= y <= S + 6
                if y == T or a <= 1:
                    k.set(x7[0], y, x7[1], FOLD if a > 1 else COPPER if u else CU)
                elif a == 5 and side == 'north':
                    k.set(x7[0], y, x7[1], FOLD)
                elif 2 <= a <= 5 and y in (S + 2, S + 7) and side != 'north':
                    k.set(x7[0], y, x7[1], 'cut_sandstone_slab[type=%s]' % ('top' if y == S + 2 else 'bottom'))
                if a <= 6 and y < T:
                    k.set(x6[0], y, x6[1], FOLD if a == 6 or y == S + 1 else GLASS if pane else KRAFT)
    for x in range(CX - 6, CX + 7):
        for z in range(CZ - 6, CZ + 7):
            k.set(x, T, z, FOLD if max(abs(x - CX), abs(z - CZ)) == 6 else KRAFT)
            if max(abs(x - CX), abs(z - CZ)) < 6:
                k.set(x, S, z, WOOD)
    # The clock, at three in the afternoon for ever, and the wheels that no longer turn it.
    z = CZ - 7
    for dx in range(-3, 4):
        for y in range(S + 2, S + 9):
            r = math.hypot(dx, y - S - 5)
            if r <= 3.4:
                k.set(CX + dx, y, z, GOLD if r > 2.6 else GLOW).set(CX + dx, y, z + 1, KRAFT)
    k.fill(CX, S + 5, z, CX, S + 7, z, BLACK).fill(CX - 1, S + 5, z, CX, S + 5, z, BLACK)
    k.wheel(CX - 2, S + 4, CZ - 5, 2.2, 'z', GOLD, CU, BLACK).wheel(CX + 2, S + 5, CZ - 5, 1.6, 'z', CU, CU, GOLD)
    k.fill(CX - 2, S + 1, CZ - 5, CX + 2, S + 1, CZ - 5, BLACK)
    # The hatch to the terrace, the beam over it and a parcel that has hung there since the collapse.
    k.air(CX - 7, S + 1, CZ - 1, CX - 6, S + 3, CZ + 1).fill(CX - 7, S + 4, CZ - 2, CX - 7, S + 4, CZ + 2, GOLD)
    k.fill(X - 8, S + 7, CZ, CX - 6, S + 7, CZ, 'stripped_dark_oak_log[axis=x]').fill(X - 7, S + 6, CZ, X - 6, S + 6, CZ, 'dark_oak_stairs[facing=east,half=top]').fill(X - 8, S + 5, CZ, X - 8, S + 6, CZ, CHAIN)
    k.fill(X - 9, S + 3, CZ, X - 8, S + 4, CZ + 1, 'dried_kelp_block')


def loft(k):
    """The third parcel, turned by half a corner, in verdigris with a gold ribbon and a bow. The pigeons had it to themselves, an opening on each side."""
    for dx in range(-8, 9):
        for dz in range(-8, 9):
            s, low = abs(dx) + abs(dz), min(abs(dx), abs(dz))
            x, z = X + dx, CZ + dz
            if s > 8:
                continue
            if s == 8:
                k.set(x, T + 7, z, 'waxed_oxidized_cut_copper_slab[type=top]')
                if low == 4:
                    k.set(x, T + 2, z, 'waxed_oxidized_cut_copper_slab[type=top]')
                continue
            k.set(x, T, z, WOOD if s < 6 else CU).set(x, T + 7, z, GOLD if low == 0 else CU)
            if s >= 6:
                for y in range(T + 1, T + 7):
                    if low == 3 and T + 3 <= y <= T + 4:
                        continue
                    k.set(x, y, z, GOLD if s == 7 and low == 0 or low == 3 and y == T + 2 else COPPER if y in (T + 1, T + 6) or s == 7 and low == 1 else CU)
            elif s == 5 and low in (0, 1) and dx < 3:
                way = ('west' if dx > 0 else 'east') if abs(dx) > abs(dz) else ('north' if dz > 0 else 'south')
                k.fill(x, T + 1, z, x, T + 3, z, 'chiseled_bookshelf[facing=%s]' % way).set(x, T + 4, z, 'hay_block' if low else 'dark_oak_slab')
    # The bow.
    k.fill(X - 1, T + 8, CZ - 1, X + 1, T + 9, CZ + 1, GOLD)
    for ex, ez in SIDES.values():
        for i in range(48):
            p = math.tau * i / 48
            d = 3.9 - 3.1 * math.cos(p)
            y = T + 10 + 2.3 * math.sin(p) + 0.3 * (d - 3.9)
            for w in (-1, 0, 1) if d > 2.4 else (0,):
                k.set(X + round(ex * d) + (w if ez else 0), round(y), CZ + round(ez * d) + (w if ex else 0), GOLD if w else 'raw_gold_block')


def inside(k):
    """The stair in its cage, the chute round it and what stands on the four floors."""
    for x, z, r, a in around(CX, CZ, -1, 5.7):
        if r <= 2.4:
            continue
        if r <= 3.3:
            for y in range(1, T + 2):
                if y not in (F, S, T):
                    k.soft(x, y, z, BARS)
        elif r <= 4.8:
            for n in range(3):
                rise = ((a - 103) / 360 % 1 + n) * 7 - (0.5 if n == 2 else 0)
                if rise < 14.5:
                    y, top = 2 + int(rise * 2) // 2, int(rise * 2) % 2
                    k.set(x, y, z, 'waxed_oxidized_cut_copper_slab[type=%s]' % ('top' if top else 'bottom'))
                    if n or a > 270 or a < 103:
                        for ex, ez in SIDES.values():
                            if math.hypot(x + ex - CX, z + ez - CZ) > 4.8:
                                k.soft(x + ex, y + top, z + ez, BARS)
        elif not (a < 50 or a > 310) and r > 4.8:
            k.soft(x, F + 1, z, BARS)
    k.fill(CX + 3, F, CZ - 1, CX + 5, F, CZ + 1, TRIM)
    k.spiral(CX, CZ, 1, T, 'smooth_quartz_slab', COPPER, r=2, turn=0.25)
    for y in range(4, T, 4):
        k.set(CX, y, CZ, GLOW)
    k.air(CX - 1, 1, CZ - 3, CX + 1, 3, CZ - 3).air(CX + 3, F + 1, CZ - 1, CX + 3, F + 3, CZ + 1).air(CX - 1, S + 1, CZ + 3, CX + 1, S + 3, CZ + 3).air(CX - 3, T + 1, CZ - 1, CX - 3, T + 3, CZ + 1)
    for dx, dz in ((-3, 2), (-4, 2), (-3, 3), (-2, 3)):
        k.unset(CX + dx, S, CZ + dz, CX + dx, S, CZ + dz)
    # Parcels that got stuck on the rail of the chute. The way down stays free for whoever dares.
    for a, n, pack in ((300, 0, 1), (50, 0, 3), (20, 1, 6), (160, 1, 4), (250, 1, 0), (330, 1, 3)):
        rise = ((a - 103) / 360 % 1 + n) * 7
        _, x, y, z = min((abs((at - a + 180) % 360 - 180), x, 2 + int(rise) + d, z) for x, z, r, at in around(CX, CZ, 4.8, 5.9) for d in (-1, 0, 1) if k.get(x, 2 + int(rise) + d, z) == BARS)
        k.set(x, y, z, PACKS[pack])
    for x in (X - 7, X + 7):
        for z in (Z - 7, Z + 7):
            k.fill(x, 1, z, x, 2, z, WOOD).set(x, 3, z, STAND)
    # Ground floor. At the foot of the chute a belt that runs along the wall past the bins, in front of it the clerk with his stamps, on the other side the parcels.
    k.fill(X, 1, Z + 5, X, 1, Z + 6, BLACK).fill(X, 1, Z + 6, X + 7, 1, Z + 6, BLACK).fill(X, 2, Z + 6, X + 6, 2, Z + 6, 'gray_carpet')
    for dx, pack in ((1, 1), (4, 5), (6, 0)):
        k.set(X + dx, 2, Z + 6, PACKS[pack])
    for dx, name in ((2, 'NORTH'), (4, 'THE WORKS'), (6, 'THE QUAY')):
        k.set(X + dx, 1, Z + 5, 'barrel[facing=up,open=true]').fill(X + dx + 1, 1, Z + 5, X + dx + 1, 2, Z + 5, BLACK).sign(X + dx + 1, 2, Z + 4, SIGN % 'north', name)
    k.fill(X + 4, 1, Z - 3, X + 6, 1, Z - 3, BLACK).fill(X + 5, 2, Z - 3, X + 6, 2, Z - 3, DESK).fill(X + 4, 1, Z - 3, X + 4, 4, Z - 3, PILLAR).set(X + 4, 5, Z - 3, GOLD)
    k.set(X + 5, 3, Z - 3, 'bell[attachment=floor,facing=north]').set(X + 6, 3, Z - 3, 'white_candle[candles=3,lit=true]').sign(X + 4, 3, Z - 4, SIGN % 'north', 'STAMPS', 'Lick them', 'yourself')
    k.set(X + 5, 1, Z - 1, 'dark_oak_stairs[facing=south]')
    for dx in (-6, -5, -4):
        k.set(X + dx, 1, Z - 6, DESK)
    k.set(X - 6, 2, Z - 6, 'white_candle[candles=3,lit=true]').set(X - 5, 2, Z - 6, 'white_carpet').set(X - 6, 1, Z - 5, 'dark_oak_stairs[facing=south]').set(X - 4, 1, Z - 5, 'dark_oak_stairs[facing=south]')
    k.fill(X - 7, 1, Z + 3, X - 5, 1, Z + 3, BLACK).fill(X - 7, 2, Z + 3, X - 6, 2, Z + 3, DESK).set(X - 7, 3, Z + 3, PACKS[1]).set(X - 5, 2, Z + 3, 'light_weighted_pressure_plate')
    for i, (dx, dz) in enumerate(((-6, 4), (-6, 5), (-5, 5), (-6, 6), (-5, 6), (-4, 6), (-5, 4))):
        for y in range(1, (3, 4, 2, 5, 3, 2, 2)[i]):
            k.set(X + dx, y, Z + dz, PACKS[(3 * i + 2 * y) % 7])
    k.sign(X - 6, 2, Z + 2, SIGN % 'east', 'PARCELS', 'Nothing alive,', 'please')
    for dx in (-2, 2):
        k.fill(CX + dx, 1, CZ - 2, CX + dx, F - 1, CZ - 2, PILLAR)
    k.sign(CX - 2, 2, CZ - 3, SIGN % 'north', 'UPSTAIRS', 'Sorting, lost', 'letters, and', 'the pigeons')
    k.sign(X + 2, 3, Z - 10, SIGN % 'north', 'POST OFFICE', 'Letters, boxes', 'and lost things').sign(X - 9, 2, Z + 1, SIGN % 'north', 'POST OFFICE', 'Mind the chute')
    for x, z in ((X - 4, Z - 5), (X + 6, Z - 5), (X - 6, Z - 1), (X + 6, Z + 1), (X - 6, Z + 5), (X + 4, Z + 7)):
        k.fill(x, F - 2, z, x, F - 1, z, CHAIN).set(x, F - 3, z, LAMP)
    # The sorting gallery: a hole for every street and tables with what came in last.
    k.fill(X + 3, F + 1, Z - 6, X + 3, S - 2, Z - 6, 'ladder[facing=south]').fill(X - 5, F + 1, Z - 1, X - 5, F + 1, Z + 3, DESK)
    for dz, thing in ((-1, 'white_candle[candles=3,lit=true]'), (0, 'white_carpet'), (1, 'white_wool'), (2, 'light_gray_carpet'), (3, 'white_carpet')):
        k.set(X - 5, F + 2, Z + dz, thing)
    for dz in (0, 2):
        k.set(X - 6, F + 1, Z + dz, 'dark_oak_stairs[facing=west]')
    for u in (-6, -4, 4, 6):
        for side in ('west', 'east', 'south'):
            x, z = facing(X, Z, side, u, 7)
            k.soft(x, F + 2, z, 'white_carpet' if u in (-4, 6) else 'potted_fern' if side == 'east' else 'white_candle[candles=2,lit=true]')
    k.sign(X - 2, F + 2, Z - 6, SIGN % 'south', 'SORTING', 'Everything has', 'its hole')
    for x, z in ((X - 5, Z - 5), (X + 6, Z - 5), (X - 6, Z + 5), (X + 7, Z + 5)):
        k.fill(x, S - 3, z, x, S - 1, z, CHAIN).set(x, S - 4, z, LAMP)
    # Lost letters: what was written to people in other copies, kept until a door opens.
    for dz in range(-4, 6):
        for y in range(S + 1, S + (6 if abs(dz) <= 2 else 3)):
            k.set(CX + 5, y, CZ + dz, hole(k, 'west'))
    k.fill(CX + 2, S + 1, CZ + 5, CX + 4, S + 1, CZ + 5, DESK).set(CX + 3, S + 2, CZ + 5, 'white_candle[candles=3,lit=true]').set(CX + 2, S + 2, CZ + 5, 'white_carpet').set(CX + 3, S + 1, CZ + 4, 'dark_oak_stairs[facing=north]')
    for dx, dz, thing in ((4, -4, 'white_wool'), (4, -3, 'white_carpet'), (3, -4, 'light_gray_carpet'), (4, 2, 'white_carpet')):
        k.set(CX + dx, S + 1, CZ + dz, thing)
    k.set(CX + 4, S + 2, CZ - 4, 'white_carpet')
    k.sign(CX + 4, S + 4, CZ, SIGN % 'west', 'LOST LETTERS', 'Kept here until', 'a door opens').sign(CX + 4, S + 3, CZ - 2, SIGN % 'west', 'To: me', 'Copy B3', 'Is it quiet', 'there too?')
    k.sign(CX + 4, S + 3, CZ + 2, SIGN % 'west', 'To: mother', 'Copy 1.5', 'The one here', 'says hello')
    for i, (dx, dz) in enumerate(((-5, 5), (-4, 5), (-5, 4), (-3, 5))):
        for y in range(1, (4, 3, 2, 2)[i]):
            k.set(CX + dx, S + y, CZ + dz, PACKS[(2 * i + y) % 7])
    k.sign(CX - 5, S + 2, CZ + 3, SIGN % 'east', 'PARCEL CHUTE', 'Feet first,', 'if you must').sign(CX + 4, S + 3, CZ - 5, SIGN % 'south', 'LAST POST', 'at three')
    for x, z in ((CX - 4, CZ - 3), (CX + 3, CZ - 3), (CX - 4, CZ + 4), (CX + 3, CZ + 3)):
        k.fill(x, S + 7, z, x, T - 1, z, CHAIN).set(x, S + 6, z, LAMP)
    # The loft.
    for x, z, thing in ((X, CZ - 4, 'hay_block'), (X, CZ + 4, 'hay_block'), (X - 4, CZ, 'hay_block'), (X + 1, CZ - 3, 'white_carpet'), (X - 2, CZ + 3, 'light_gray_carpet')):
        k.soft(x, T + 1, z, thing)
    k.set(X, T + 2, CZ + 4, 'turtle_egg[eggs=2]').set(X - 4, T + 2, CZ, 'turtle_egg[eggs=1]')
    for dx, dz in ((-3, 0), (4, 0), (0, -4), (0, 4)):
        k.set(X + dx, T + 6, CZ + dz, LAMP)
    k.sign(X, T + 2, CZ - 4, SIGN % 'south', 'PIGEON HOLES', 'The real ones')
    k.marker('post_office.door', X, 1, Z - 10, 'north').mark('lost_letters', CX + 4, S + 1, CZ).mark('pigeon_loft', X - 2, T + 1, CZ)


def main():
    k = Work('capitol_post_office')
    base(k)
    second(k)
    loft(k)
    inside(k)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
