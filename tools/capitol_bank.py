"""The bank on Exchange Square. Two stacks of coins carry the front and the largest coin of all stands on its edge over the door, with a keyhole through it. Inside a hall of
marble with a counter for the tellers, and at its end the vault: a round hole in the wall and beside it the round door, swung all the way back."""

import math
import sys

from capitol_west import BARS, BLACK, CARVED, CHAIN, CU, FACE, FOOT, GLASS, GLOW, GOLD, LAMP, PILLAR, ROD, STAND, TRIM, WALL, Work, crown, octagon
from joinery import letters

X, Z = -89, 25                              # the middle of the block
M, U, R = 2, 11, 17                         # floors: the hall, the gallery with the counting room and the roof
HOLE, LEAF, HIGH = -4, 2, 6                 # the way into the vault, the open door beside it and how high both middles lie
WOOD, DESK, STEEL, BRICK = 'dark_oak_planks', 'dark_oak_slab[type=top]', 'polished_deepslate', 'polished_blackstone_bricks'
SIGN = 'dark_oak_wall_sign[facing=%s]'
COINS = (GOLD, GOLD, CU, GOLD, 'raw_gold_block', GOLD, GOLD, CU, GOLD, GOLD, 'raw_gold_block')
BOX = 'waxed_exposed_chiseled_copper'


def body(k):
    """A block with cut corners: a high plinth, slits with bars between pilasters, a frieze of coins. The back, where the vault lies, is clad in riveted plates."""
    for dx in range(-11, 12):
        for dz in range(-11, 12):
            ring, side, u = octagon(dx, dz, 8)
            x, z = X + dx, Z + dz
            if ring > 11:
                continue
            k.fill(x, 0, z, x, M - 1, z, FOOT)
            if dz <= -7 and abs(dx) <= 7:
                k.set(x, M, z, BLACK if abs(dx) == 3 else FACE)
                continue
            front, back = dz in (-6, -5) and abs(dx) < 8, dz == 5 and ring < 9
            if ring < 9 and dz > -5 and not back or dz > 5 and ring == 9 and side == 'south':
                k.set(x, M, z, ('polished_diorite' if (dx + dz) % 2 else FACE) if dz < 5 else STEEL)
                well = abs(dx) < 7 and -2 <= dz <= 4
                if not well:
                    k.set(x, U, z, WOOD if dz > 4 else TRIM).set(x, U - 1, z, BLACK if dz > 5 else 'smooth_quartz_slab[type=top]')
                k.set(x, R, z, 'glass' if abs(dx) < 5 and -1 <= dz <= 3 else FACE)
                if dx % 4 == 2 or dz in (-2, 4):
                    k.set(x, R - 1, z, TRIM)
                continue
            v = abs((u + 2) % 4 - 2)
            pier, armour = v > 1.5 or abs(u) > 9.2, (side == 'south' or dz > 4) and not front
            for y in range(M, R + 2):
                slit = v < 0.6 and side in ('east', 'west') and not pier and (6 <= y <= 9 and dz < 4 or 13 <= y <= 15)
                if front:
                    block = WALL if dz == -6 else FACE
                elif back:
                    block = WALL if y < U else TRIM if y == U else None
                elif y > R:
                    block = TRIM if ring == 11 and v < 0.6 else None if ring < 11 else 'polished_blackstone_wall' if not pier else BLACK
                elif y >= R - 1 or y == U:
                    block = TRIM if ring > 9 else FACE
                elif y == R - 2 and ring == 11:
                    block = GOLD if round(2 * u) % 4 == 0 else BLACK
                elif ring == 11:
                    block = (FOOT if y < 5 else BLACK if armour and y < U else CARVED if y in (5, R - 3) else PILLAR) if pier else FOOT if y == 4 else None
                elif ring == 10 and y in (2, 3) and not pier:
                    block = 'chiseled_tuff_bricks' if v < 0.6 else 'tuff_bricks'
                elif slit:
                    block = BARS if ring == 10 else GLASS
                elif armour and y < U and ring == 10:
                    block = GOLD if v < 0.6 and y % 3 == 0 else STEEL
                elif v < 0.6 and y in (10, 16) and ring == 10:
                    block = GOLD
                else:
                    block = WALL if ring == 10 else FACE
                if block:
                    k.set(x, y, z, block)


def front(k):
    """Steps between two stacks of coins, the name in gold and the coin on its edge."""
    for i in (0, 1):
        k.fill(X - 2, i + 1, Z - 11 + i, X + 2, i + 1, Z - 11 + i, 'polished_blackstone_stairs[facing=south]')
        k.fill(X - 2, 2, Z - 11, X + 2, 2, Z - 11, 'air') if i == 0 else None
    for s in (-1, 1):
        k.disc(X + 5 * s, M, Z - 9, 2.3, BLACK)
        for y in range(M + 1, 13):
            n = (y * 3 + (s > 0) * 4) % 7 if y > M + 2 else 0
            k.disc(X + 5 * s + (n == 1) - (n == 4), y, Z - 9 + (n == 6), 2.3, COINS[(y + 5 * (s > 0)) % len(COINS)])
    k.fill(X - 11, 13, Z - 8, X + 11, 19, Z - 7, BLACK).fill(X - 9, 13, Z - 10, X + 9, 19, Z - 9, BLACK).fill(X - 10, 13, Z - 10, X + 10, 19, Z - 9, BLACK)
    for y in (13, 19):
        k.fill(X - 8, y, Z - 11, X + 8, y, Z - 11, TRIM).fill(X - 11, y, Z - 8, X + 11, y, Z - 6, TRIM).fill(X - 10, y, Z - 10, X + 10, y, Z - 9, TRIM).fill(X - 9, y, Z - 11, X + 9, y, Z - 11, TRIM)
    k.fill(X - 7, 13, Z - 10, X + 7, 13, Z - 7, FACE).fill(X - 8, 14, Z - 9, X + 8, 18, Z - 7, WALL)
    letters(k, X + 8, 14, Z - 11, 'BANK', GOLD, 'north')
    for x in (-2, 2):
        k.set(X + x, 12, Z - 8, LAMP)
    for x, z in ((-7, -11), (7, -11), (-7, -7), (7, -7)):
        k.set(X + x, M + 1, Z + z, STAND)
    # The coin, thick at its rim and thin within, in a cradle of steps.
    cy = 26
    for dx in range(-7, 8):
        for y in range(cy - 7, cy + 8):
            r = math.hypot(dx, y - cy)
            key = cy - 4 <= y <= cy + 3 and abs(dx) <= (1, 1, 0, 0, 1, 2, 2, 1)[y - cy + 4]
            if r > 6.4 or key:
                continue
            if r > 5.2:
                k.fill(X + dx, y, Z - 9, X + dx, y, Z - 7, GOLD)
            else:
                k.set(X + dx, y, Z - 8, 'raw_gold_block' if 3.9 < r <= 4.6 else GOLD)
    for i, w in enumerate((8, 6, 5)):
        for s in (-1, 1):
            k.fill(X + 3 * s, 20 + i, Z - 10, X + w * s, 20 + i, Z - 6, TRIM if i % 2 == 0 else BLACK)
    for s in (-1, 1):
        k.set(X + 8 * s, 21, Z - 10, STAND).set(X + 8 * s, 21, Z - 6, STAND)
    # The way in.
    k.air(X - 2, M + 1, Z - 6, X + 2, M + 5, Z - 5).fill(X - 2, M + 6, Z - 6, X + 2, M + 6, Z - 5, BLACK).set(X, M + 6, Z - 6, GOLD).set(X, M + 5, Z - 6, LAMP)
    for s in (-1, 1):
        k.fill(X + 3 * s, M + 1, Z - 6, X + 3 * s, M + 7, Z - 6, BLACK).set(X + 3 * s, M + 7, Z - 6, GOLD).set(X + 2 * s, M + 5, Z - 6, UNDER % ('west' if s < 0 else 'east')).set(X + 2 * s, M + 5, Z - 5, UNDER % ('west' if s < 0 else 'east'))
    k.fill(X - 2, M + 7, Z - 6, X + 2, M + 7, Z - 6, TRIM)
    k.entrance(X, 1, Z - 11)


UNDER = 'polished_blackstone_stairs[facing=%s,half=top]'


def vault(k):
    """The wall of steel with its round hole, the leaf of the door with its wheel and bolts and what lies behind."""
    for dx in range(-8, 9):
        for y in range(M + 1, U):
            hole, leaf = math.hypot(dx - HOLE, y - HIGH), math.hypot(dx - LEAF, y - HIGH)
            x = X + dx
            if hole <= 3.4:
                k.unset(x, y, Z + 5, x, y, Z + 5)
            elif hole <= 4.3:
                k.set(x, y, Z + 5, GOLD).set(x, y, Z + 4, STEEL)
            if leaf <= 3.45:
                k.set(x, y, Z + 4, GOLD if leaf > 2.6 else STEEL)
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        k.set(X + LEAF + dx, HIGH + dy, Z + 3, STEEL if dx == dy == 0 else CU)
    # Inside are boxes in rows and coins in heaps. At the far end somebody has made himself at home.
    for dx in range(-9, 10):
        for y in range(M + 1, U - 1):
            if octagon(dx, 9, 8)[0] <= 9:
                k.set(X + dx, y, Z + 9, BOX if (dx + 9) % 4 and (y - M) % 4 else GOLD if y % 4 == 2 and (dx + 9) % 4 == 0 else STEEL)
    for dx in range(-7, 9, 3):
        k.set(X + dx, U - 1, Z + 7, GLOW)
    for dx, h in ((-7, 1), (-1, 1), (0, 2), (1, 3), (2, 2), (3, 1)):
        k.fill(X + dx, M + 1, Z + 8, X + dx, M + h, Z + 8, GOLD if dx % 2 else 'raw_gold_block').set(X + dx, M + h + 1, Z + 8, 'light_weighted_pressure_plate')
    k.set(X - 1, M + 1, Z + 6, 'light_weighted_pressure_plate').set(X + 1, M + 1, Z + 7, 'light_weighted_pressure_plate').set(X + 2, M + 1, Z + 6, GOLD).set(X + 2, M + 2, Z + 6, 'light_weighted_pressure_plate')
    k.fill(X + 5, M + 1, Z + 6, X + 5, U - 2, Z + 8, BRICK).air(X + 5, M + 1, Z + 7, X + 5, M + 2, Z + 7)
    k.bed(X + 8, M + 1, Z + 7, 'south', 'gray').set(X + 7, M + 1, Z + 8, 'barrel[facing=up]').set(X + 7, M + 2, Z + 8, STAND).set(X + 6, M + 1, Z + 8, 'furnace[facing=north]').set(X + 6, M + 1, Z + 6, 'potted_red_tulip')
    k.mark('vault', X - 4, M + 1, Z + 7)


def hall(k):
    """The tellers behind their grille, the banker between hole and door, desks to write at and a stair up the east wall."""
    k.fill(X - 5, M + 1, Z - 4, X - 5, M + 1, Z + 1, BLACK).fill(X - 5, M + 2, Z - 4, X - 5, M + 2, Z + 1, DESK).fill(X - 8, M + 1, Z + 1, X - 5, M + 1, Z + 1, BLACK).fill(X - 7, M + 2, Z + 1, X - 5, M + 2, Z + 1, DESK).air(X - 8, M + 1, Z + 1, X - 8, M + 2, Z + 1)
    for dz in range(-4, 2):
        post = dz in (-4, -1, 1)
        k.fill(X - 5, M + 3, Z + dz, X - 5, M + 5, Z + dz, PILLAR if post else BARS).set(X - 5, M + 6, Z + dz, GOLD if post else BLACK)
        if post:
            k.set(X - 5, M + 7, Z + dz, STAND)
        else:
            k.set(X - 6, M + 1, Z + dz, 'dark_oak_stairs[facing=west]').set(X - 5, M + 3, Z + dz, 'air' if dz in (-3, 0) else 'light_weighted_pressure_plate')
    k.fill(X - 8, M + 1, Z - 4, X - 8, M + 3, Z - 1, BOX).fill(X - 8, M + 4, Z - 4, X - 8, M + 4, Z - 1, 'dark_oak_slab').set(X - 7, M + 1, Z - 4, 'barrel[facing=south]')
    for s in (-1, 1):
        k.fill(X + s, M + 1, Z + 2, X + 2 * s, M + 1, Z + 2, BLACK).fill(X + s, M + 2, Z + 2, X + 2 * s, M + 2, Z + 2, DESK)
    k.set(X + 2, M + 3, Z + 2, STAND).set(X - 2, M + 3, Z + 2, 'bell[attachment=floor,facing=north]').set(X + 1, M + 3, Z + 2, 'light_weighted_pressure_plate')
    k.station('banker', X, M + 1, Z + 2, 'north')
    # Two desks to write at, a rope for those who wait.
    for dx in (-3, 4):
        k.fill(X + dx, M + 1, Z - 2, X + dx, M + 1, Z - 1, DESK).set(X + dx, M + 2, Z - 2, 'white_candle[candles=2,lit=true]').set(X + dx, M + 2, Z - 1, 'light_weighted_pressure_plate')
    # The stair along the wall, from the front door up to the counting room over the vault. Under its high end a side door.
    for i in range(9):
        z = Z - 4 + i
        if i:
            k.fill(X + 7, M + 1, z, X + 8, M + i, z, FACE).fill(X + 6, M + 1, z, X + 6, M + i, z, FACE if i % 3 else PILLAR).set(X + 6, M + 1 + i, z, TRIM).set(X + 6, M + 2 + i, z, BARS)
        k.fill(X + 7, M + 1 + i, z, X + 8, M + 1 + i, z, 'smooth_quartz_stairs[facing=south]')
        if i > 3:
            k.air(X + 7, M + 2 + i, z, X + 8, U + 3, z)
    k.fill(X + 7, U + 1, Z - 1, X + 8, U + 1, Z - 1, BARS).set(X + 7, U - 1, Z - 3, TRIM).set(X + 7, U - 2, Z - 3, LAMP)
    k.air(X + 6, M + 1, Z + 3, X + 11, M + 4, Z + 4).air(X + 11, M, Z + 3, X + 11, M, Z + 4)
    for i in (0, 1):
        k.fill(X + 11 - i, 1 + i, Z + 3, X + 11 - i, 1 + i, Z + 4, 'polished_blackstone_stairs[facing=west]')
    k.fill(X + 9, M + 5, Z + 3, X + 11, M + 5, Z + 4, BLACK).set(X + 11, M + 5, Z + 5, BLACK).fill(X + 11, 2, Z + 5, X + 11, M + 4, Z + 5, BLACK).set(X + 11, M + 6, Z + 4, GOLD).set(X + 8, M + 4, Z + 4, LAMP)
    k.entrance(X + 11, 1, Z + 3)
    for dx in range(-6, 7):
        k.soft(X + dx, U + 1, Z - 3, BARS).soft(X + dx, U + 1, Z + 5, BARS)
    for dz in range(-3, 5):
        k.soft(X - 7, U + 1, Z + dz, BARS)
    for i in range(6):
        k.set(X - 5 + i, U + 1 + i, Z + 9, 'dark_oak_stairs[facing=east]').air(X - 5 + i, U + 2 + i, Z + 9, X - 5 + i, U + 4 + i, Z + 9)
        k.fill(X - 5 + i, U + 1, Z + 9, X - 5 + i, U + i, Z + 9, WOOD) if i else None
    k.fill(X - 3, R + 1, Z + 8, X, R + 1, Z + 8, BARS).set(X - 3, R + 1, Z + 9, BARS)
    # The roof: benches from which to look at the coin, and through it.
    for dx in (-6, 6):
        k.fill(X + dx, R + 1, Z - 2, X + dx, R + 1, Z + 3, 'smooth_quartz_stairs[facing=%s]' % ('west' if dx < 0 else 'east')).fill(X + dx, R + 1, Z + 4, X + dx, R + 2, Z + 4, TRIM).set(X + dx, R + 3, Z + 4, STAND)
        k.set(X + dx, R + 1, Z - 3, 'moss_block').set(X + dx, R + 2, Z - 3, 'flowering_azalea')
    # The counting room: long tables with scales, shelves with the books of every year.
    for dx in (-3, 2):
        k.fill(X + dx, U + 1, Z + 7, X + dx + 2, U + 1, Z + 7, DESK).set(X + dx, U + 2, Z + 7, 'light_weighted_pressure_plate').set(X + dx + 1, U + 2, Z + 7, 'white_candle[candles=3,lit=true]').set(X + dx + 2, U + 2, Z + 7, GOLD)
        k.fill(X + dx, U + 1, Z + 6, X + dx + 2, U + 1, Z + 6, 'dark_oak_stairs[facing=north]')
    k.fill(X + 2, U + 1, Z + 9, X + 7, U + 3, Z + 9, 'bookshelf').fill(X + 2, U + 4, Z + 9, X + 7, U + 4, Z + 9, 'dark_oak_slab').set(X + 4, U + 5, Z + 9, STAND)
    crown(k, X, 12, Z, R - 1)
    for dx in (-4, 4):
        k.fill(X + dx, 11, Z + 1, X + dx, R - 1, Z + 1, CHAIN).set(X + dx, 10, Z + 1, LAMP)
    for dx in (-6, 6):
        k.set(X + dx, R - 1, Z + 7, TRIM).fill(X + dx, R - 2, Z + 7, X + dx, R - 2, Z + 7, LAMP)
    for dx, dz in ((-6, -4), (0, -4), (5, -4), (-8, 0)):
        k.set(X + dx, R - 1, Z + dz, TRIM).set(X + dx, R - 2, Z + dz, LAMP)


def words(k):
    k.sign(X + 3, M + 1, Z - 11, SIGN % 'north', 'THE BANK', 'Deposits, loans', 'and interest').sign(X - 3, M + 1, Z - 11, SIGN % 'north', 'THE BANK', 'Open day and', 'night, like the', 'vault')
    k.sign(X - 4, M + 1, Z - 3, SIGN % 'east', 'TELLERS', 'Have it counted', 'before you ask').sign(X + 5, M + 2, Z + 1, SIGN % 'west', 'UPSTAIRS', 'Counting room,', 'roof and coin')
    k.sign(X + 11, M + 1, Z + 4, SIGN % 'north', 'THE BANK', 'Side door for', 'heavy pockets')
    k.sign(X, M + 3, Z + 4, SIGN % 'north', 'THE VAULT', 'The door will', 'not close again')
    k.marker('bank.door', X, 1, Z - 12, 'north').mark('bank_hall', X, M + 1, Z - 2)


def main():
    k = Work('capitol_bank')
    body(k)
    front(k)
    vault(k)
    hall(k)
    words(k)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
