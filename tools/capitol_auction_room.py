"""The auction room on Exchange Square: a round saleroom built like the block an auctioneer strikes, with the hammer itself raised over the roof. Inside rows of seats rise in
front of a stage, a gallery for those who bid by telephone runs round above them and one stair goes all the way up to the hammer."""

import math
import sys

from capitol_west import BARS, BLACK, CARVED, CHAIN, COPPER, CU, FACE, FOOT, GLASS, GLOW, GOLD, LAMP, PILLAR, ROD, STAND, TRIM, WALL, Work, around, bay, outward
from craft import BACK
from joinery import letters

X, Z = -53, -27                             # the middle of the room
G, R = 7, 15                                # the gallery's floor and the roof
IN, MID, OUT = 7.4, 8.1, 8.8                # the two leaves of the wall, piers stand out from it
STAIR, STORE = (-47, -33), (-47, -21)       # the turret with the stair and the one with the lots
WOOD, RED, SEAT = 'dark_oak_planks', 'red_wool', 'crimson_stairs'
BRICK, SIGN = 'polished_blackstone_bricks', 'dark_oak_wall_sign[facing=%s]'
SOLD = {120: 'bell[attachment=floor,facing=south]', 150: 'decorated_pot[facing=west]', 180: 'dragon_head[rotation=4]', 210: 'amethyst_cluster[facing=up]', 240: 'lodestone'}


def drum(k):
    """The round wall: twelve bays between piers that end in gold, a dark frieze and a crown of fins round the roof."""
    for x, z, r, a in around(X, Z, IN, 9.4):
        u, p = bay(a, 30, r)
        pier, blind, door = abs(p) < 0.85, abs(x - X) > 6 and x > X, abs(x - X) <= 1
        for y in range(R):
            block = None
            if r > OUT:
                if y <= 1:
                    block = FOOT
                elif pier and y <= 13:
                    block = CARVED if y in (2, 12) else GOLD if y == 13 else PILLAR
                elif y in (G, 13):
                    block = TRIM
            elif r > MID:
                if y <= 1:
                    block = FOOT
                elif y in (2, 12):
                    block = GOLD if y == 12 and abs(u) < 0.6 else BLACK
                elif y in (G, 13) or pier and y < 14:
                    block = TRIM
                elif y == 14:
                    block = PILLAR if pier else BLACK
                elif abs(u) < 1.3 and 3 <= y <= 5 or abs(u) < (1.3 if y < 11 else 0.7) and 8 <= y <= 11:
                    block = None
                else:
                    block = WALL
            else:
                window = abs(u) < 1.3 and not blind
                if window and (8 <= y <= 11 or 4 <= y <= 5 and x > X - 3):
                    block = GLASS
                elif y <= 6:
                    block = BLACK if y == 1 or pier and y < 6 else WOOD if y < 6 else GOLD if pier else BLACK
                    if abs(u) < 1.3 and 3 <= y <= 5 and x <= X - 3:
                        block = 'red_concrete'
                else:
                    block = TRIM if pier or y == G else FACE
            if block and not (door and y in (1, 2, 3, 4)):
                k.set(x, y, z, block)
        if r > MID and x < X - 3 and not pier:
            k.set(x, 2, z, BLACK)
    # In the niches of the west side stands what went under the hammer before, each with its own lamp.
    for a, lot in SOLD.items():
        x, z = round(X + 8.9 * math.cos(math.radians(a))), round(Z + 8.9 * math.sin(math.radians(a)))
        k.set(x, 2, z, GOLD).set(x, 3, z, lot).set(x, G, z, TRIM).set(x, G - 1, z, LAMP)


def roof(k):
    """A ceiling in steps with light behind each of them, over it the dark block that the hammer is to strike."""
    for x, z, r, a in around(X, Z, -1, 7.9):
        for y, r0, r1 in ((12, 6.2, IN), (13, 4.4, 6.2), (14, -1, 4.4)):
            if r0 < r <= r1:
                k.set(x, y, z, TRIM)
            elif r1 < r <= r1 + 0.8 and y > 12:
                k.set(x, y, z, GLOW)
        u, p = bay(a, 45, r)
        if r < 0.5 or abs(u) < 0.5 and r < 2.6:
            k.set(x, 14, z, GOLD)
        k.set(x, R, z, GOLD if 4.8 < r <= 5.6 or r < 1.5 else BLACK if r > 5.6 else BRICK)
        if r > 7.1:
            k.set(x, R + 1, z, 'polished_blackstone_wall')
            if abs(bay(a, 30, r)[1]) < 0.55:
                k.set(x, R + 1, z, BLACK).set(x, R + 2, z, STAND)
    for x, z, r, a in around(X, Z, 7.9, OUT):
        k.set(x, R, z, GOLD if abs(bay(a, 30, r)[1]) < 0.85 else CU + '_slab')


def hammer(k):
    """It hangs over the block and is just about to fall. The end of its handle rests in a fork on the side of the square."""
    oak = 'stripped_dark_oak_wood[axis=%s]'
    for j, r in enumerate((2.5, 3.4, 3.4, 3.5, 2.9, 2.9, 2.9, 3.5, 3.4, 3.4, 2.5)):
        k.disc(X + 2, R + 3 + j, Z, r, GOLD if j in (3, 7) else WOOD if j in (0, 10) else oak % 'y')
    for x in range(X - 9, X + 1):
        for dy, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            k.set(x, R + 8 + dy, Z + dz, GOLD if x in (X - 9, X - 1) else oak % 'x')
    k.fill(X - 7, R + 1, Z - 1, X - 5, R + 1, Z + 1, BLACK).fill(X - 6, R + 2, Z, X - 6, R + 6, Z, BLACK).fill(X - 6, R + 6, Z - 2, X - 6, R + 6, Z + 2, BLACK)
    for s in (-2, 2):
        k.fill(X - 6, R + 7, Z + s, X - 6, R + 9, Z + s, BLACK).set(X - 6, R + 10, Z + s, GOLD)


def room(k):
    """The floor: seats that rise to the west, five by five left free before the stage, the stage in the east with two lots."""
    for x, z, r, a in around(X, Z, -1, IN):
        dx, dz = x - X, z - Z
        k.set(x, 0, z, GOLD if r < 0.5 or 2.9 < r <= 3.4 else BLACK if abs(dx) <= 1 and r > 3.4 else 'mangrove_planks')
        tier, f = divmod((r - 3.3) / 1.38, 1)
        if dx < -2 and r > 3.3 and not (dx > -4 and abs(dz) > 5):
            foot = int(tier)
            if foot:
                k.fill(x, 1, z, x, foot, z, WOOD)
            if abs(dz) <= 0:
                k.set(x, foot + 1, z, 'red_carpet')
            elif f >= 0.48:
                k.set(x, foot + 1, z, '%s[facing=%s]' % (SEAT, outward(dx, dz)))
        elif dx >= 4 and abs(dz) <= 4:
            k.set(x, 1, z, 'stripped_dark_oak_wood[axis=z]' if dx == 4 else WOOD)
    # The stage: curtains, the man with the hammer on his step, light from above.
    for x, z, r, a in around(X, Z, -1, IN):
        dx, dz = x - X, z - Z
        if dx >= 4 and abs(dz) <= 5:
            if abs(dz) == 5 and dx > 4 or r > 6.6:
                k.fill(x, 2 if abs(dz) < 5 else 1, z, x, 6, z, RED if (x + z) % 2 else 'red_concrete')
            k.set(x, G, z, WOOD if dx > 4 else BLACK)
            if dx == 5 and dz % 2 == 0 and abs(dz) < 5:
                k.set(x, G, z, GLOW)
    for dz in (-5, 5):
        k.fill(X + 4, 1, Z + dz, X + 4, 6, Z + dz, PILLAR).set(X + 4, 1, Z + dz, CARVED).set(X + 4, 6, Z + dz, GOLD)
    k.fill(X + 6, 2, Z - 1, X + 6, 2, Z + 1, WOOD).set(X + 6, 2, Z, GOLD)
    k.set(X + 5, 2, Z - 1, 'lectern[facing=west]').set(X + 5, 2, Z + 2, WOOD).set(X + 5, 3, Z + 2, 'bell[attachment=floor,facing=west]')
    k.station('auction_master', X + 6, 3, Z, 'west')
    # Lot 42 is a doorway that leads nowhere, whatever comes next is still under its sheet.
    k.fill(X + 5, 2, Z - 4, X + 5, 4, Z - 4, GOLD).fill(X + 5, 2, Z - 2, X + 5, 4, Z - 2, GOLD).set(X + 5, 4, Z - 3, CARVED).fill(X + 5, 5, Z - 4, X + 5, 5, Z - 2, 'smooth_quartz_slab')
    k.set(X + 5, 2, Z - 3, 'warped_door[facing=east,half=lower]').set(X + 5, 3, Z - 3, 'warped_door[facing=east,half=upper]')
    k.fill(X + 5, 2, Z + 3, X + 6, 3, Z + 4, 'white_wool').set(X + 5, 4, Z + 3, 'white_wool').set(X + 5, 4, Z + 4, 'white_carpet').set(X + 6, 4, Z + 3, 'white_carpet')
    k.mark('stage', X + 4, 2, Z + 1).mark('bidders_floor', X, 1, Z).mark('north_door', X, 1, Z - 7).mark('south_door', X, 1, Z + 7)


def gallery(k):
    """Round the room above the seats, with desks for those who hold the telephones. Over the stage the number of the lot."""
    for x, z, r, a in around(X, Z, 5.3, IN):
        dx, dz = x - X, z - Z
        if dx >= 4 and abs(dz) <= 5:
            continue
        k.set(x, G, z, TRIM if r < 6.1 else 'mangrove_planks').set(x, G - 1, z, BLACK if r < 6.1 else 'dark_oak_slab[type=top]')
        u, p = bay(a, 30, r)
        if r < 6.1:
            k.set(x, G + 1, z, BARS)
            if abs(p) < 0.55:
                k.set(x, G + 1, z, BLACK).set(x, G + 2, z, STAND)
        elif abs(u) < 0.6 and r > 6.6 and dx < 3:
            k.set(x, G - 2, z, LAMP)
    for y in range(G, 13):
        k.fill(X + 4, y, Z - 5, X + 4, y, Z + 5, GOLD if y == G else BLACK)
    letters(k, X + 3, 8, Z - 5, '042', GOLD, 'west')
    # Telephones north and south, a bench in the west.
    for s in (-1, 1):
        for x in (-2, 0, 2):
            k.set(X + x, G + 1, Z + 7 * s, 'dark_oak_slab[type=top]').set(X + x, G + 2, Z + 7 * s, 'tripwire_hook[facing=%s]' % ('south' if s < 0 else 'north') if x else 'bell[attachment=floor,facing=east]')
        for x in (-1, 1):
            k.set(X + x, G + 1, Z + 7 * s, 'dark_oak_stairs[facing=%s]' % ('north' if s < 0 else 'south'))
    for z in range(-3, 4):
        k.set(X - 7, G + 1, Z + z, SEAT + '[facing=west]') if abs(z) < 3 else None


def turrets(k):
    """Behind the room two round towers: in one the stair to the gallery and the hammer, in the other what waits to be sold and the desk where it is paid."""
    for tx, tz in (STAIR, STORE):
        up = tz < Z
        top = R + 4 if up else 12
        for x, z, r, a in around(tx, tz, -1, 3.25):
            drum_side = math.hypot(x - X, z - Z) <= 9.4
            if r <= 2.4:
                k.set(x, 0, z, BRICK)
                if not up:
                    k.fill(x, 1, z, x, top - 2, z, 'air').set(x, G, z, WOOD).set(x, top - 1, z, TRIM)
            elif not (drum_side and math.hypot(x - X, z - Z) <= IN):
                slit = abs(x - tx) < 0.5 or abs(z - tz) < 0.5
                for y in range(top + 1):
                    if drum_side and y < R and not (y in (0, G)):
                        k.soft(x, y, z, WALL)
                    else:
                        k.set(x, y, z, FOOT if y <= 1 else BLACK if y in (2, top - 1) else TRIM if y in (G, 13, top) else GLASS if slit and y in (4, 5, 9, 10, 16, 17) else GOLD if slit and y in (6, 11) else WALL)
        for j, r in enumerate((3.3, 2.3, 1.2)):
            k.disc(tx, top + 1 + j, tz, r, CU)
        k.set(tx, top + 4, tz, GOLD).set(tx, top + 5, tz, ROD)
        # A fin on the corner that nothing else touches.
        o = -1 if up else 1
        k.fill(tx + 2, 0, tz + 3 * o, tx + 2, top - 2, tz + 3 * o, BLACK).fill(tx + 3, 0, tz + 2 * o, tx + 3, top - 2, tz + 2 * o, BLACK).fill(tx + 3, 0, tz + 3 * o, tx + 3, top, tz + 3 * o, PILLAR)
        k.fill(tx + 2, 0, tz + 3 * o, tx + 3, 1, tz + 3 * o, FOOT).fill(tx + 3, 0, tz + 2 * o, tx + 3, 1, tz + 3 * o, FOOT).set(tx + 3, top + 1, tz + 3 * o, GOLD).set(tx + 2, top - 1, tz + 3 * o, GOLD).set(tx + 3, top - 1, tz + 2 * o, GOLD)
        # The way in on every floor lies on the line to the middle of the room.
        s = math.sqrt(0.5)
        for x, z, r, a in around(tx, tz, -1, 6):
            across = abs((x - X) - (z - Z) * (1 if tz > Z else -1)) * s
            away = math.hypot(x - X, z - Z)
            if across < 1.2 and r > 1.3 and away < math.hypot(tx - X, tz - Z):
                for f in (0, G) + ((R,) if up else ()):
                    if away > (6.6 if f < R else 6.9):
                        k.fill(x, f + 1, z, x, f + 3, z, 'air')
                        if f == R:
                            k.set(x, f, z, BLACK)
                        elif f == G:
                            k.set(x, f, z, WOOD)
    k.spiral(STAIR[0], STAIR[1], 1, R, 'smooth_quartz_slab', COPPER, r=2, turn=0.375)
    for y in range(3, R + 4, 4):
        k.set(STAIR[0], y, STAIR[1], GLOW)
    # The store below and the cashier over it.
    x, z = STORE
    k.crates(x + 1, 1, z + 1, 5, ('barrel[facing=up]', 'barrel[facing=west]', 'spruce_planks'), 1).set(x, 1, z + 2, 'decorated_pot').set(x + 2, 1, z - 1, 'white_wool').set(x + 2, 2, z - 1, 'white_carpet').set(x - 1, 6, z, LAMP)
    k.fill(x, G + 1, z - 1, x, G + 1, z + 1, 'dark_oak_slab[type=top]').set(x, G + 2, z + 1, STAND).set(x + 1, G + 1, z, 'dark_oak_stairs[facing=east]').set(x, G + 2, z - 1, 'light_weighted_pressure_plate').set(x + 2, G + 1, z + 1, 'barrel[facing=west]').set(x, 10, z, LAMP)


def doors(k):
    """Stepped fronts for the two doors."""
    for s, face in ((1, 'south'), (-1, 'north')):
        z = Z + 9 * s
        for dx, top in ((2, 8), (3, 6)):
            if dx == 2 or s > 0:
                for m in (-1, 1):
                    k.fill(X + m * dx, 0, z, X + m * dx, 1, z, FOOT).fill(X + m * dx, 2, z, X + m * dx, top, z, BLACK if dx == 3 else PILLAR).set(X + m * dx, top, z, GOLD)
        k.fill(X - 1, 5, z, X + 1, 6, z, BLACK).fill(X - 1, 7, z, X + 1, 9, z, TRIM).fill(X, 7, z, X, 10, z, GOLD).fill(X - 1, 6, z, X + 1, 6, z, GOLD)
        k.air(X - 1, 1, Z + 7 * s, X + 1, 4, z).fill(X - 1, 5, Z + 8 * s, X + 1, 5, Z + 8 * s, TRIM).fill(X - 1, 0, Z + 7 * s, X + 1, 0, z, BLACK).fill(X, 0, Z + 4 * s, X, 0, z, GOLD)
        k.entrance(X, 1, z)
    k.fill(X - 2, 5, Z + 10, X + 2, 5, Z + 10, TRIM + '_slab').fill(X - 3, 0, Z + 10, X + 3, 0, Z + 10, FOOT)
    k.sign(X + 3, 3, Z + 10, SIGN % 'south', 'AUCTION ROOM', 'Lots sold daily', 'Hold it up, it', 'is yours').sign(X - 3, 3, Z + 10, SIGN % 'south', 'TODAY', 'Lot 42', 'One doorway,', 'leads nowhere')
    k.sign(X + 3, 3, Z - 9, SIGN % 'north', 'AUCTION ROOM', 'Lots sold daily')
    k.sign(X + 3, 1, Z - 3, SIGN % 'west', 'LOT 42', 'One doorway,', 'leads nowhere').sign(X + 3, 1, Z + 3, SIGN % 'west', 'LOT 43', 'Under a sheet.', 'Guess, then bid')
    k.sign(X + 2, 1, Z - 7, 'dark_oak_sign[rotation=0]', 'STAIRS', 'To the phones', 'and the hammer').sign(STORE[0] + 2, G + 1, STORE[1], SIGN % 'west', 'PAY HERE', 'Coins first,', 'then carry')
    k.marker('auction_room.door', X, 1, Z + 11, 'south')


def main():
    k = Work('capitol_auction_room')
    drum(k)
    roof(k)
    room(k)
    gallery(k)
    turrets(k)
    hammer(k)
    doors(k)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
