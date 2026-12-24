"""The fountain in the middle of Exchange Square. Four copies of the same contractor carry the world on their helmets and pour water into the basin at their feet. Three of them.
The one in the west came out wrong: it stands out of line with itself, parts of it never got a surface and what runs out of its trough is not water. One can walk in between them."""

import math
import sys

from capitol_west import CHAIN, COPPER, CU, FACE, FOOT, GLOW, GOLD, LAMP, SIDES, STAND, TRIM, Work, around, facing

X, Z = -70, 0                               # the middle of the square
PLATE, WORLD, R = 14, 19, 4.4               # the plate on the four helmets, the middle of the world and how large it is
VOID, SKIN, CLOTH, BOOT = 'sculk', TRIM, 'dark_prismarine', 'polished_blackstone'
HAT, BRIM = GOLD, 'bamboo_slab'
SLIP = {3: 0, 4: 0, 5: 1, 6: 1, 7: -1, 8: -1, 9: 0, 10: 1, 11: 1, 12: -1, 13: 0}         # how far each course of the wrong one has slipped


def basins(k):
    """A round rim to sit on, four ways in on the diagonals and a basin between every two of them, three with water and light and one with nothing in it."""
    for x, z, r, a in around(X, Z, -1, 7.5):
        dx, dz = x - X, z - Z
        way, west = abs(abs(dx) - abs(dz)) <= 1 or max(abs(dx), abs(dz)) <= 2, dx < 0 and abs(dx) > abs(dz)
        rim = r > 6.3
        k.set(x, 0, z, FOOT if rim or way else VOID if west else GLOW if (abs(dx), abs(dz)) in ((5, 2), (2, 5)) else 'dark_prismarine')
        if way:
            k.set(x, 1, z, 'smooth_quartz_slab' if rim else GOLD if dx == dz == 0 else FOOT if abs(dx) == abs(dz) else FACE)
        elif rim:
            k.set(x, 1, z, GOLD if dx == 0 or dz == 0 else TRIM)
            if abs(abs(dx) - abs(dz)) == 2:
                k.set(x, 2, z, STAND)
        elif not west:
            k.set(x, 1, z, 'water')
    # The rim of the fourth has given way.
    k.air(X - 7, 1, Z - 1, X - 7, 1, Z).set(X - 7, 0, Z, 'cracked_polished_blackstone_bricks').set(X - 6, 1, Z + 2, 'smooth_quartz_stairs[facing=south]')


def figure(k, side):
    """A contractor in a long coat with a hard hat, both hands round a trough. It looks out from the middle."""
    wrong = side == 'west'

    def put(u, y, d, block):
        if wrong:
            missing = u + SLIP[y] > 0 and 7 <= y <= 11 and block not in (GOLD, VOID) or y in (5, 12) and u < 0
            u += SLIP[y]
            if missing:
                block = 'magenta_concrete' if (u + y + d) % 2 else 'black_concrete'
        x, z = facing(X, Z, side, u, d)
        k.set(x, y, z, block)
    for u in range(-2, 3):
        for d in (3, 4):
            x, z = facing(X, Z, side, u, d)
            if abs(u) < d - 1:
                k.set(x, 1, z, FOOT).set(x, 2, z, FACE if abs(u) < 2 else TRIM)
    for d in (3, 4):
        for u in (-1, 0, 1):
            if u:
                put(u, 3, d, BOOT)
                put(u, 4, d, CLOTH)
            for y in (5, 6, 8, 9):
                put(u, y, d, CU if u or d == 3 else COPPER)
            put(u, 7, d, 'dark_oak_planks' if u or d == 3 else GOLD)
    for u in (-2, 2):
        put(u, 5, 4, 'waxed_oxidized_cut_copper_slab[type=top]')
        put(u, 9, 4, CU)
        put(u, 8, 4, CU)
        put(u, 8, 5, SKIN)
    # The trough and what comes out of it.
    for u in (-1, 0, 1):
        put(u, 7, 5, GOLD)
        put(u, 8, 5, GOLD if u else VOID if wrong else 'water')
    u = SLIP[8] if wrong else 0
    for y in range(8, 1, -1):
        x, z = facing(X, Z, side, u, 6)
        k.set(x, y, z, VOID if wrong else 'water[level=%d]' % (1 if y == 8 else 8))
    # The head: a pale face, tuff for eyes, a hood behind and the hat with its ridge.
    for u in (-1, 0, 1):
        for d in (2, 3, 4):
            put(u, 10, d, SKIN if d == 4 else COPPER)
            put(u, 11, d, (FOOT if u else SKIN) if d == 4 else COPPER)
            put(u, 12, d, HAT)
            put(u, 13, d, HAT if u == 0 else BRIM)
        put(u, 12, 5, BRIM)


def world(k):
    """The world on its plate: seas of glass over light, land and ice at both ends. Over the wrong one a piece of it is gone."""
    k.disc(X, PLATE, Z, 4.6, FOOT).disc(X, PLATE, Z, 4.6, GOLD, inner=4).disc(X, PLATE + 1, Z, 1.6, TRIM)
    for dx in range(-7, 8):
        for dy in range(-6, 7):
            for dz in range(-7, 8):
                r, at = math.sqrt(dx * dx + dy * dy + dz * dz), (X + dx, WORLD + dy, Z + dz)
                gone = math.sqrt((dx + 4.6) ** 2 + (dy + 1) ** 2 + (dz * 0.8) ** 2)
                if r <= R and gone > 2.4:
                    lon, lat = math.atan2(dz, dx), dy / R
                    land = math.sin(2 * lon + 0.6) + 0.8 * math.sin(3 * lat + lon * 3) + 0.5 * math.cos(5 * lat) > 0.55
                    if gone <= 3.4:
                        k.set(*at, VOID)
                    elif r <= R - 1:
                        k.set(*at, GLOW)
                    else:
                        k.set(*at, 'snow_block' if abs(lat) > 0.86 else ('moss_block' if lat < 0.5 else 'grass_block') if land else 'light_blue_stained_glass')
    k.fill(X, 11, Z, X, PLATE - 1, Z, CHAIN).set(X, 10, Z, LAMP)


def main():
    k = Work('capitol_fountain')
    basins(k)
    world(k)
    for side in SIDES:
        figure(k, side)
    for s, t in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        k.entrance(X + 5 * s, 1, Z + 5 * t)
    k.mark('the_wrong_one', X - 7, 1, Z)
    k.marker('fountain.edge', X + 6, 1, Z + 6, 'north')       # where /where leads
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
