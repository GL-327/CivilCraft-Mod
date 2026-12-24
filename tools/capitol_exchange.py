"""The exchange on Exchange Square. A tower in steps, and on top of it under glass the ticker that prints all prices. Its tape comes out of the dome, winds down round the tower
and hangs over the door. Inside a pit for the traders under a bell, boards along two walls with a gallery for those who write on them, telephones, offices round the opening."""

import math
import sys

from capitol_west import BARS, BLACK, CARVED, CHAIN, COPPER, CU, FACE, FOOT, GLASS, GLOW, GOLD, LAMP, PILLAR, ROD, STAND, TRIM, WALL, Work, around, bay, octagon
from joinery import winding

X, Z = -89, -25                             # the middle of the block
TX, TZ = X + 2, Z + 2                       # the middle of the tower, nearer to the square
SX, SZ = X - 6, Z - 6                       # the stair in the corner
B, G, H, R = 5, 13, 21, 30                  # floors: the gallery at the boards, the offices, the terrace with the tape room and the rail under the glass
WOOD, DESK, BRICK = 'dark_oak_planks', 'dark_oak_slab[type=top]', 'polished_blackstone_bricks'
SIGN = 'dark_oak_wall_sign[facing=%s]'
FIRMS = (('DVM', 'Deepvein', 'Mining Co.'), ('NWT', 'Northwood', 'Timber'), ('GFG', 'Greenfield', 'Granary'), ('SLF', 'Saltline', 'Fisheries'), ('ALT', 'Altarworks', 'Guild'),
         ('LRC', 'Long Road', 'Caravans'), ('HSB', 'Hearthstone', 'Builders'), ('RWS', 'Riftward', 'Security'), ('RFA', 'Runeforge', 'Arms'), ('CBT', 'Capitol Bonds', 'Trust'))


def hall(k):
    """The block below: a plinth of tuff and blackstone, tall windows to the square, dark blind ones where the boards hang inside."""
    for dx in range(-11, 12):
        for dz in range(-11, 12):
            ring, side, u = octagon(dx, dz, 8, 4)
            x, z, t = X + dx, Z + dz, math.hypot(dx - 2, dz - 2)
            if ring > 11:
                continue
            if ring <= 9:
                k.set(x, 0, z, GOLD if 5 < t <= 5.6 or t < 0.8 else BLACK if (dx + dz) % 4 == 0 or (dx - dz) % 4 == 0 else BRICK)
                if t > 3.6:
                    k.set(x, G, z, GOLD if t <= 4.5 else FACE).set(x, G - 1, z, TRIM if dx % 4 == 0 or dz % 4 == 0 or t <= 4.5 else 'smooth_quartz_slab[type=top]')
                    if t <= 4.5:
                        k.set(x, G + 1, z, BARS)
            if ring < 9:
                continue
            corner = len(side) == 2
            v = abs((u + 2) % 4 - 2)
            pier = v > 1.4 or abs(u) > 9.2 or corner and abs(u) > (3 if side == 'se' else 0.8)
            blind = side in ('west', 'north', 'nw')
            for y in range(G + 1):
                block = None
                if y <= 1:
                    block = FOOT
                elif ring == 11:
                    block = (BLACK if y == 2 else GOLD if y == 11 else TRIM if y > 11 else PILLAR) if pier else BLACK if y == 2 else TRIM if y == 12 else None
                elif ring == 10:
                    block = BLACK if y in (2, 11) and not (y == 11 and v < 0.6) else GOLD if y == 11 else TRIM if y > 11 else WALL if pier else (GOLD if v < 0.6 else BLACK) if y == 7 else None
                else:
                    block = TRIM if y > 11 else WOOD if y in (2, 3) and pier else BLACK if y == 2 or y == 7 or blind and not pier and y < 12 else FACE if pier or y == 11 else GLASS
                    if blind and not pier and v < 0.6 and 3 <= y <= 10:
                        block = GOLD
                if block:
                    k.set(x, y, z, block)
            # A parapet that climbs to the middle of the two sides behind, only a low one in front of the tower.
            if ring >= 10:
                back = side in ('west', 'north')
                top = G + 1 + (max(0, 3 - int(abs(u)) // 2) if back else 0)
                k.fill(x, G + 1, z, x, top, z, TRIM if ring == 11 or not back else WALL)
                if back and ring == 11 and abs(u) < 0.6:
                    k.fill(x, G + 1, z, x, top + 1, z, GOLD)
                elif pier and ring == 11:
                    k.set(x, top + 1, z, TRIM + '_slab' if abs(u) > 3 else TRIM)


def offices(k):
    """The first step of the tower: one floor with a ring of desks round the opening where the bell hangs."""
    for dx in range(-8, 9):
        for dz in range(-8, 9):
            ring, side, u = octagon(dx, dz, 5)
            x, z, t = TX + dx, TZ + dz, math.hypot(dx, dz)
            if ring > 8:
                continue
            corner = len(side) == 2
            v = abs((u + 2) % 4 - 2)                    # 0 on a pier here, so that these stand over those below
            pier = v < 0.6 if not corner else abs(u) > 0.8
            if ring <= 7:
                k.set(x, H, z, BRICK if t < 7.4 else FACE).set(x, H - 1, z, TRIM if dx % 4 == 0 or dz % 4 == 0 else WOOD)
            if ring >= 7:
                for y in range(G, H + 2):
                    if ring == 8:
                        block = (GOLD if y in (G + 2, H + 1) else TRIM if y == G else BLACK) if pier else TRIM if y in (G, H) else BLACK if y in (G + 1, H - 1) else None
                    else:
                        block = TRIM if y in (G, H) else BLACK if y in (G + 1, H + 1) or y == H - 1 and v < 1.5 else GOLD if y == H - 1 else BRICK if pier else (GOLD if v > 1.5 else BLACK) if y == 17 else GLASS
                    if block:
                        k.set(x, y, z, block)
                if ring == 8 and not corner and pier and abs(u) < 5:
                    k.fill(x, H + 1, z, x, H + (4 if abs(u) < 1 else 2), z, BLACK).set(x, H + (5 if abs(u) < 1 else 3), z, GOLD)
            elif ring == 6 and not corner:
                if side == 'north' and abs(u) < 5:
                    k.fill(x, G + 1, z, x, G + 3, z, 'bookshelf' if u % 3 else 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_4_occupied=true]').set(x, G + 4, z, 'dark_oak_slab')
                elif side == 'west' and abs(u) < 3:
                    k.fill(x, G + 1, z, x, G + 2, z, 'barrel[facing=east]').set(x, G + 3, z, STAND if u % 2 else 'potted_fern')
                elif side in ('south', 'east') and abs(u) < 6 and u % 6 != 3:
                    k.set(x, G + 1, z, '%s_stairs[facing=%s]' % ('dark_oak', 'east' if side == 'south' else 'north') if u % 6 == 2 else DESK)
                    if u % 6 == 4 or u % 6 == 0:
                        k.set(x, G + 2, z, 'white_candle[candles=3,lit=true]' if u % 6 == 0 else 'white_carpet')
    # The closing bell over the pit.
    for y, r in ((18, 0.5), (17, 1.5), (16, 1.5), (15, 2.1), (14, 2.9)):
        k.disc(TX, y, TZ, r, GOLD)
    k.set(TX, 14, TZ, BLACK).set(TX, 13, TZ, BLACK).fill(TX, 19, TZ, TX, H - 2, TZ, CHAIN)
    for dx, dz in ((3, 3), (3, -3), (-3, 3), (-3, -3)):
        k.fill(TX + dx, 18, TZ + dz, TX + dx, H - 2, TZ + dz, CHAIN).set(TX + dx, 17, TZ + dz, LAMP)


def trading(k):
    """The pit with its ring of steps, the gallery and the boards over it, the booths under it and the two brokers."""
    for x, z, r, a in around(TX, TZ, -1, 4.5):
        if r > 3.6:
            k.set(x, 1, z, 'dark_oak_stairs[facing=%s]' % ('west' if x > TX else 'east') if abs(x - TX) > abs(z - TZ) else 'dark_oak_stairs[facing=%s]' % ('north' if z > TZ else 'south'))
        elif r > 2.7:
            k.fill(x, 1, z, x, 2, z, WOOD)
        elif r > 1.8:
            k.set(x, 1, z, BLACK)
    for s, t in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        k.fill(TX + 2 * s, 1, TZ + 2 * t, TX + 2 * s, 3, TZ + 2 * t, BLACK).set(TX + 2 * s, 4, TZ + 2 * t, STAND)
    # The gallery runs along both walls and in a bow round the stair.
    room = {(dx, dz) for dx in range(-8, 9) for dz in range(-8, 9) if octagon(dx, dz, 8, 4)[0] <= 8 and math.hypot(dx + 6, dz + 6) >= 2.4}
    walk = {(dx, dz) for dx, dz in room if dx <= -6 or dz <= -6 or math.hypot(dx + 6, dz + 6) <= 6.2}
    for dx, dz in sorted(walk):
        x, z = X + dx, Z + dz
        edge = any((dx + i, dz + j) in room - walk for i in (-1, 0, 1) for j in (-1, 0, 1))
        k.set(x, B, z, TRIM if edge else WOOD).set(x, B - 1, z, BLACK if edge else 'dark_oak_slab[type=top]')
        if edge:
            k.set(x, B + 1, z, BARS)
            if (dx + dz) % 4 == 0 and (dx > 0 or dz > 0):
                k.fill(x, 1, z, x, B - 1, z, PILLAR).set(x, 1, z, CARVED).set(x, B + 1, z, BLACK).set(x, B + 2, z, STAND)
    # North the prices of the year as candles, west the list of the day.
    k.fill(X - 4, B + 1, Z - 9, X + 8, B + 6, Z - 9, 'black_concrete').fill(X - 9, B + 1, Z - 4, X - 9, B + 6, Z + 8, 'black_concrete')
    for i, (low, high, up) in enumerate(((0, 1, 1), (1, 2, 1), (1, 1, 0), (1, 3, 1), (2, 4, 1), (3, 5, 1), (0, 5, 0))):
        k.fill(X - 4 + 2 * i, B + 1 + low, Z - 9, X - 4 + 2 * i, B + 1 + high, Z - 9, 'verdant_froglight[axis=y]' if up else 'red_concrete')
    for j in range(3):
        y = B + 1 + 2 * j
        for i, block in enumerate(('white_concrete',) * 3 + (None,) + ('ochre_froglight[axis=y]',) * (4 - j) + (None,) * (2 + j) + (('verdant_froglight[axis=y]', 'red_concrete', 'verdant_froglight[axis=y]')[j],) * 2):
            if block:
                k.set(X - 9, y, Z + 8 - i, block)
    for z in (Z - 3, Z + 5):
        k.fill(X - 8, B + 1, z, X - 8, B + 3, z, 'ladder[facing=east]')
    # Telephones between dark partitions.
    for dx in (-2, 0, 2, 4, 6, 8):
        k.fill(X + dx, 1, Z - 8, X + dx, 3, Z - 8, WOOD)
        if dx not in (2, 8):
            k.set(X + dx + 1, 2, Z - 8, 'tripwire_hook[facing=south]').set(X + dx + 1, 1, Z - 8, DESK)
    for i, (code, *name) in enumerate(FIRMS):
        x, z, way = (X + 2 * i, Z - 5, 'south') if i < 5 else (X - 5, Z + 2 * i - 10, 'east')
        k.sign(x, B, z, SIGN % way, code, *name)
    k.station('ticker_board', X + 3, 1, Z - 7, 'south')
    # Halden and Sons sit in the light at the window, the other house keeps to the dark corner under the list.
    k.fill(X - 7, 1, Z + 8, X - 3, 1, Z + 8, WOOD).fill(X - 7, 1, Z + 6, X - 7, 1, Z + 7, DESK).set(X - 3, 1, Z + 7, DESK).set(X - 3, 2, Z + 7, 'white_candle[candles=3,lit=true]').set(X - 7, 2, Z + 7, 'bell[attachment=floor,facing=north]')
    k.station('stock_broker', X - 5, 1, Z + 7, 'north').sign(X - 7, 2, Z + 5, SIGN % 'north', 'HALDEN & SONS', 'Shares in the', 'supplier firms').set(X - 7, 1, Z + 6, WOOD).set(X - 7, 2, Z + 6, WOOD)
    for z in (Z - 1, Z + 3):
        k.fill(X - 8, 1, z, X - 7, 3, z, 'crying_obsidian' if z < Z else BRICK)
    k.set(X - 8, 1, Z, 'purple_wool').set(X - 8, 1, Z + 2, 'amethyst_block').set(X - 8, 2, Z + 2, 'amethyst_cluster[facing=up]').set(X - 8, 2, Z, 'soul_lantern').fill(X - 8, 4, Z - 1, X - 7, 4, Z + 3, BRICK)
    k.station('crypto_broker', X - 7, 1, Z + 1, 'east').sign(X - 6, 2, Z + 3, SIGN % 'east', 'NYX EXCHANGE', 'Coins only.', 'No names')
    for dx, dz in ((-4, 4), (-4, 0), (0, -4), (4, -4), (8, -4), (0, 8), (-4, 8), (8, 0)):
        k.fill(X + dx, 9, Z + dz, X + dx, G - 2, Z + dz, CHAIN).set(X + dx, 8, Z + dz, LAMP)


def stair(k):
    """A round tower in the far corner that joins all floors."""
    for x, z, r, a in around(SX, SZ, -1, 3.3):
        if r > 2.4:
            for y in range(H + 5):
                if octagon(x - X, z - Z, 8, 4)[0] <= 9 or y > G:
                    k.set(x, y, z, BLACK if y in (1, G + 1, H + 3) else TRIM if y in (B, G, H, H + 4) else GLASS if y > G + 1 and y % 4 in (0, 1) and a > 170 and min(a % 90, -a % 90) < 9 else FACE if y < G else WALL)
        else:
            k.set(x, 0, z, BRICK)
    for j, r in enumerate((3.3, 2.3, 1.2)):
        k.disc(SX, H + 5 + j, SZ, r, CU)
    k.set(SX, H + 8, SZ, GOLD).set(SX, H + 9, SZ, ROD)
    for x, z, r, a in around(SX, SZ, 1.3, 5):
        across, along = abs((x - SX) - (z - SZ)) * 0.7071, (x - SX + z - SZ) * 0.7071
        if across < 1.2 and along > 0:
            for f in (B, G, H):
                if r < (3.5 if f == B else 4.6):
                    k.fill(x, f + 1, z, x, f + 3, z, 'air').soft(x, f, z, TRIM)
    k.air(SX + 1, 1, SZ - 1, SX + 4, 3, SZ + 1)
    k.spiral(SX, SZ, 1, H, 'smooth_quartz_slab', COPPER, r=2, turn=0.125)
    for y in range(4, H + 2, 4):
        k.set(SX, y, SZ, GLOW)


def ticker(k):
    """The round top: the tape room with the works in its middle, a stair along the wall and the wheels under the glass."""
    for x, z, r, a in around(TX, TZ, -1, 6.95):
        u, p = bay(a, 45, r)
        door = a > 180 and a < 270 and abs((x - TX) - (z - TZ)) < 2.2
        if r > 5:
            for y in range(H + 1, R + 1):
                if y == R:
                    k.set(x, y, z, TRIM if r > 6 else FACE)
                elif r <= 6:
                    if not (door and y < H + 4):
                        k.set(x, y, z, BLACK if y == H + 1 or y == R - 1 and abs(u) > 0.6 else GOLD if y == R - 1 else GLASS if abs(u) < 1.4 and y > H + 2 else BRICK)
                elif abs(p) < 0.75:
                    k.set(x, y, z, GOLD if y in (H + 2, R - 1) else BLACK)
        elif r > 2.8 and 200 < a < 340:
            k.set(x, R, z, FACE)
        for j in range(1, 10):
            d = math.hypot(r, j * 6.3 / 9.2)
            if 5.6 < d <= 6.6:
                k.set(x, R + j, z, GOLD if j == 1 or r < 1.2 else 'glass')
        if r <= 1.9:
            k.fill(x, H + 1, z, x, R, z, BLACK if r > 0.5 else COPPER)
            for y in (H + 1, H + 5, R):
                k.set(x, y, z, GOLD)
        if r <= 2.4:
            k.set(x, R + 1, z, BLACK)
    k.set(TX, R + 9, TZ, GOLD).fill(TX, R + 10, TZ, TX, R + 11, TZ, GOLD).set(TX, R + 12, TZ, ROD)
    winding(k, TX, TZ, 3.5, 4.7, H + 1, R, 'smooth_quartz_slab', per=12, turn=0.02)
    for x, z, r, a in around(TX, TZ, 2.8, 3.5):
        if 200 < a < 340:
            k.set(x, R + 1, z, BARS)
    for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        for y, block in ((H + 2, CU), (H + 3, GOLD), (H + 4, CU), (H + 6, CHAIN), (H + 7, CHAIN), (H + 8, CU)):
            k.set(TX + dx, y, TZ + dz, block)
        for m in (-1, 1):
            k.set(TX + dx + (m if dz else 0), H + 3, TZ + dz + (m if dx else 0), CU)
    # Two wheels, the reel between them and the head that prints.
    for s in (-2, 2):
        k.wheel(TX + s, R + 4, TZ, 2.2, 'x', GOLD, COPPER, CARVED)
    k.wheel(TX, R + 4, TZ, 1.6, 'x', 'white_concrete', 'white_concrete', GOLD).fill(TX - 1, R + 2, TZ + 1, TX + 1, R + 2, TZ + 2, BLACK).set(TX, R + 2, TZ + 2, GOLD)
    for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        k.set(TX + dx, R + 1, TZ + dz, GLOW)
    for a in range(0, 360, 45):
        x, z = round(TX + 5.1 * math.cos(math.radians(a + 22.5))), round(TZ + 5.1 * math.sin(math.radians(a + 22.5)))
        k.soft(x, R + 1, z, STAND)
    for x, z in ((TX - 3, TZ + 1), (TX - 2, TZ + 3), (TX + 3, TZ - 2)):
        k.soft(x, H + 1, z, 'white_wool')
    k.soft(TX - 2, H + 1, TZ + 2, STAND).soft(TX + 2, H + 1, TZ - 2, STAND)


def tape(k):
    """The tape: from the works through the foot of the glass, once round the tape room, once round the offices, then down over the door with its end curled up."""
    white, black = 'white_concrete', 'black_concrete'
    print_ = lambda n: black if n % 9 in (0, 1, 2, 4, 6) else white         # one long and two short, over and over
    done, n = set(), 0
    for i in range(4 * 720 + 1):
        a = 45 + i / 4
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        wide = min(9 / max(abs(c), abs(s)), 14 / (abs(c) + abs(s)))
        r = 7.4 if a < 390 else 7.4 + (wide - 7.4) * min(1, (a - 390) / 40)
        y = round(R - 1 - (a - 45) * 7 / 360) if a < 405 else round(H + 1 - (a - 405) * 7 / 360)
        x, z = round(TX + r * c), round(TZ + r * s)
        if (x, z, a > 404) in done or math.hypot(x - SX, z - SZ) <= 3.4:
            continue
        done.add((x, z, a > 404))
        k.set(x, y, z, white).set(x, y + 1, z, print_(n)).set(x, y + 2, z, white)
        n += 1
    for d in range(3, 6):
        k.set(TX + d, R + 1, TZ + d, white)
    for y in range(7, G + 5):
        k.set(X + 8, y, Z + 8, print_(y + 2)) if y < G + 1 else None
        k.set(X + 7, y, Z + 9, white).set(X + 9, y, Z + 7, white) if y < G + 1 else None
    k.set(X + 9, 7, Z + 8, white).set(X + 8, 7, Z + 9, white).set(X + 9, 7, Z + 9, white).set(X + 9, 8, Z + 9, white)


def doors(k):
    """The great door in the cut corner and a plain one to the avenue."""
    for dx in range(2, 12):
        for dz in range(2, 12):
            ring, side, u = octagon(dx, dz, 8, 4)
            if side == 'se' and 9 <= ring <= 11:
                if abs(u) <= 1.5:
                    k.fill(X + dx, 1, Z + dz, X + dx, 5, Z + dz, 'air').set(X + dx, 0, Z + dz, GOLD if abs(u) < 0.6 else BLACK).fill(X + dx, 6, Z + dz, X + dx, 6, Z + dz, GOLD)
                elif abs(u) <= 2.5 and ring > 9:
                    k.fill(X + dx, 2, Z + dz, X + dx, 9, Z + dz, BLACK).set(X + dx, 10, Z + dz, GOLD)
    k.air(X - 1, 1, Z + 9, X + 1, 4, Z + 11).fill(X - 1, 5, Z + 9, X + 1, 5, Z + 11, BLACK).set(X, 5, Z + 11, GOLD).fill(X - 1, 0, Z + 9, X + 1, 0, Z + 11, BLACK)
    k.entrance(X + 8, 1, Z + 7).entrance(X, 1, Z + 11)
    k.set(X + 8, 5, Z + 7, LAMP).air(TX - 8, G + 1, TZ + 1, TX - 7, G + 3, TZ + 3)
    for x, z in ((X - 9, Z), (X - 9, Z + 6)):
        k.fill(x, G + 1, z, x, G + 1, z + 1, 'rooted_dirt').fill(x, G + 2, z, x, G + 2, z + 1, 'flowering_azalea')
    k.fill(X - 9, G + 1, Z + 3, X - 9, G + 1, Z + 4, 'quartz_stairs[facing=west]').set(X - 9, G + 1, Z + 8, STAND).set(X - 9, G + 1, Z - 2, STAND).set(X, G + 1, Z - 9, STAND).set(X + 6, G + 1, Z - 9, STAND)
    for dx, dz in ((7, 2), (7, -2), (2, 7), (-2, 7), (-7, 2), (2, -7)):
        k.set(TX + dx, H + 2, TZ + dz, STAND)
    k.sign(X + 10, 3, Z + 6, SIGN % 'south', 'THE EXCHANGE', 'Shares, coins', 'and rumours').sign(X + 6, 3, Z + 10, SIGN % 'east', 'THE EXCHANGE', 'The tape has', 'never stopped')
    k.sign(X + 2, 3, Z + 11, SIGN % 'south', 'THE EXCHANGE', 'Shares, coins')
    k.marker('exchange.door', X + 9, 1, Z + 9, 'east')


def main():
    k = Work('capitol_exchange')
    hall(k)
    offices(k)
    trading(k)
    ticker(k)
    stair(k)
    tape(k)
    doors(k)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
