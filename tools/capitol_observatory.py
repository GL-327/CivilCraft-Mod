"""The observatory west of the library: a slender tower whose windows climb round it with the stair, two rings with four worlds round its waist and a dome with an open slit, out of
which the telescope looks over North Street. A pendulum hangs down the whole well of the stair, and the painted sky under the dome has a mistake in it."""

import math
import sys

from capitol_west import BARS, BLACK, CARVED, CHAIN, COPPER, CU, FACE, FOOT, GLASS, GLOW, GOLD, LAMP, PILLAR, SIDES, STAND, TRIM, WALL, Work, arched, around, bay
from joinery import winding

X, Z = -96, -73                             # the middle of the tower
ROOF, TOP = 8, 30                           # the ceiling of the hall at its foot and the floor under the dome
FOOTING, PER = 135, 10                      # where the stair begins, in degrees, and how far it climbs in one turn
WAIST = 19                                  # the height of the rings
EYE, TILT = 37, math.radians(45)            # where the telescope is hung and how steep it looks up
WOOD, DESK, NIGHT = 'dark_oak_planks', 'dark_oak_slab[type=top]', 'blue_concrete'
SIGN = 'dark_oak_wall_sign[facing=%s]'
# The four worlds: on which ring, where, how large, then what their seas, their land and their ice are made of. Only one of them is right.
WORLDS = ((0, 60, 2.0, 'light_blue_concrete', 'moss_block', 'snow_block'), (1, 330, 1.8, 'cyan_terracotta', 'orange_terracotta', 'smooth_sandstone'),
          (0, 235, 1.6, 'gray_concrete', 'light_gray_concrete', 'white_concrete'), (1, 160, 1.45, 'purple_concrete', 'black_concrete', 'magenta_concrete'))


def rise(a):
    """How high the stair has come where it first passes this angle, counted from its foot."""
    return (a - FOOTING) / 360 % 1 * PER


def foot(k):
    """The hall at the foot: a round wall with eight bays, a verdigris skirt over it and two doors, south to the street and east to the library."""
    for x, z, r, a in around(X, Z, -1, 9.25):
        u, p = bay(a, 45, r)
        pier, door = abs(p) < 1.1, abs(u) < 1.6 and (a < 23 or a > 337 or 67 < a < 113)
        if r <= 6.6:
            star = (round(3 * (x - X) + 7 * (z - Z)) % 11 == 0)
            k.set(x, 0, z, GOLD if 2.2 < r <= 2.9 else (GLOW if star else NIGHT) if r <= 2.2 else 'polished_diorite' if int(a // 22.5) % 2 else FOOT)
            k.set(x, ROOF, z, TRIM if r > 4.6 else 'air')
        elif r <= 9.25 and (r <= 8.4 or pier or r <= 9.25 and door):
            k.set(x, 0, z, FOOT if not door else BLACK)
        for y in range(1, ROOF + 2):
            block = None
            if 6.6 < r <= 7.5:
                block = None if door and y < 5 else FOOT if y == 1 else GLASS if arched(u, y, 1.5, 3, 5) and not door else BLACK if y == 2 else TRIM if y >= ROOF - 1 or pier else FACE
            elif 7.5 < r <= 8.4:
                block = None if door and y < 5 else FOOT if y == 1 or pier and y == 2 else GOLD if pier and y == ROOF - 1 else PILLAR if pier and y < ROOF else CU if door and y == 5 else TRIM if y >= ROOF else None
                if block is None and y > 1 and not door and 1.5 < abs(u) <= 2.4 and y < 6:
                    block = WALL
            elif 8.4 < r and pier and not door:
                block = FOOT if y < 3 else 'polished_tuff_slab' if y == 3 else None
            if block:
                k.set(x, y, z, block)
        for y, r0, r1 in ((ROOF + 1, 5.4, 7.6), (ROOF + 2, 5.4, 6.8), (ROOF + 3, 5.4, 6.2)):
            if r0 < r <= r1:
                k.set(x, y, z, COPPER if pier else CU)


def shaft(k):
    """The tower: smooth wall, and wound round it a ledge under the stair with a window over every eighth of a turn."""
    for x, z, r, a in around(X, Z, 4.6, 9.25):
        u, p = bay(a, 45, r)
        mid = round(a / 45) * 45 % 360
        for y in range(ROOF, TOP + 1):
            up = [y - 1 - rise(a) - n * PER for n in range(4)]
            at = [y - 1 - rise(mid) - n * PER for n in range(4)]
            if r <= 5.5:
                pane = abs(u) < 1.2 and any(1 <= round(v) <= 3 for v in at) and ROOF + 3 < y < TOP - 3
                lamp = abs(p) < 0.6 and int(a // 45) % 2 and any(3.2 <= v < 4.2 for v in up)
                k.set(x, y, z, TRIM if y == ROOF or y == TOP else GLASS if pane else GLOW if lamp else FACE)
            elif r <= 6.3 and ROOF + 3 < y < TOP - 3:
                if any(-1.1 <= v < 0 for v in up):
                    k.set(x, y, z, TRIM)
        # It widens under the dome.
        for y, out in ((TOP - 3, 6.3), (TOP - 2, 7.2), (TOP - 1, 8.1), (TOP, 9.25)):
            if 5.5 < r <= out and (y == TOP or abs(p) < 0.9 or r <= out - 0.9):
                k.set(x, y, z, TRIM if y in (TOP, TOP - 3) else CU if abs(p) < 0.9 else FACE)
        if r > 7.2 and any(math.hypot(x + i - X, z + j - Z) > 9.25 for i, j in SIDES.values()):
            post = abs(p) <= 0.75
            k.set(x, TOP + 1, z, TRIM if post else BARS)
            if post:
                k.set(x, TOP + 2, z, STAND)


def rings(k):
    """Two rings that lean against each other, held by arms, and on them the worlds."""
    def height(ring, a):
        return WAIST + 4.4 * math.sin(math.radians(a - (20 if ring == 0 else 200)))
    for ring in (0, 1):
        for i in range(720):
            a = math.radians(i / 2)
            k.soft(round(X + 7.4 * math.cos(a)), round(height(ring, i / 2)), round(Z + 7.4 * math.sin(a)), GOLD if ring == 0 else COPPER)
        for a in (20, 110, 200, 290) if ring == 0 else (65, 155, 245):
            for d in (5.6, 6.4, 7):
                k.soft(round(X + d * math.cos(math.radians(a))), round(height(ring, a)), round(Z + d * math.sin(math.radians(a))), GOLD)
    for ring, a, size, sea, land, ice in WORLDS:
        cx, cy, cz = X + 7.2 * math.cos(math.radians(a)), height(ring, a), Z + 7.2 * math.sin(math.radians(a))
        cx, cy, cz = round(cx), round(cy), round(cz)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                for dz in range(-2, 3):
                    r = math.sqrt(dx * dx + dy * dy + dz * dz)
                    if r <= size + 0.25 and math.hypot(cx + dx - X, cz + dz - Z) <= 9.25 and math.hypot(cx + dx - X, cz + dz - Z) > 5.5:
                        k.set(cx + dx, cy + dy, cz + dz, ice if abs(dy) == 2 or size < 1.7 and abs(dy) == 1 and r > 1.3 and dx == dz else land if math.sin(1.7 * dx + 2.3 * dz + 1.1 * dy) > 0.15 else sea)


def dome(k):
    """The room under the dome, the toothed ring it turns on, the slit with its rails and the telescope. Inside it the sky is painted on."""
    for x, z, r, a in around(X, Z, -1, 9.25):
        u, p = bay(a, 30, r)
        dx, dz = x - X, z - Z
        door = dx < 0 and abs(dz) <= 1
        if r <= 6.3:
            k.set(x, TOP, z, GOLD if 5.4 < r else BLACK if r <= 2.6 else WOOD)
        if 6.3 < r <= 7.2:
            for y in range(TOP + 1, TOP + 5):
                k.set(x, y, z, TRIM if y == TOP + 4 else 'air' if door else BLACK if y == TOP + 1 else TRIM if abs(p) < 0.8 or dx < 0 and abs(dz) == 2 else GLASS if abs(u) < 0.8 else WALL)
        elif 7.2 < r <= 8 and int(a // 7.5) % 2:
            k.set(x, TOP + 4, z, GOLD)
        slit = abs(dx) <= 1 and dz > -2
        for y in range(TOP + 5, TOP + 14):
            h = y - TOP - 4
            d = math.sqrt(dx * dx + dz * dz + h * h)
            if 7.25 < d <= 8.2 and abs(dx) == 2 and dz > -3 and r <= 9:
                k.set(x, y, z, GOLD if h == 1 else TRIM)
            elif slit:
                continue
            elif 6.3 < d <= 7.25:
                k.set(x, y, z, COPPER if abs(p) < 0.6 else CU)
            elif 5.3 < d <= 6.3:
                # The west half of the sky is the east half turned round.
                i, j = (dx, dz) if dx > 0 else (-dx, -dz)
                k.set(x, y, z, GLOW if (7 * i + 11 * h + 5 * j) % 13 == 0 else NIGHT)
    # The telescope on its fork.
    c, s = math.cos(TILT), math.sin(TILT)
    for dx in range(-2, 3):
        for y in range(TOP + 1, TOP + 17):
            for dz in range(-7, 10):
                along, off = (dz * c + (y - EYE) * s), math.hypot(dx, dz * s - (y - EYE) * c)
                if -4.6 <= along <= 11.4 and off <= 1.5:
                    band = along < -3.8 or abs(along) < 0.8 or along > 10.2 or 5.4 < along < 6.4
                    k.set(X + dx, y, Z + dz, GLASS if along > 10.2 and off < 0.8 else GOLD if band else COPPER)
                elif -6.4 <= along < -4.6 and off <= 0.6:
                    k.set(X + dx, y, Z + dz, GOLD)
    for dx in (-2, 2):
        k.fill(X + dx, TOP + 1, Z, X + dx, EYE, Z, CU).fill(X + dx, TOP + 1, Z - 1, X + dx, TOP + 3, Z + 1, CU).set(X + dx, EYE, Z, GOLD)
    k.disc(X, TOP + 1, Z, 1.5, BLACK)


def stair(k):
    """The stair along the wall, a string with a rail on its inner side and the pendulum in the well."""
    winding(k, X, Z, 2.7, 4.2, 1, TOP, 'smooth_quartz_slab', per=PER, turn=FOOTING / 360)
    for x, z, r, a in around(X, Z, 1.3, 2.35):
        for n in range(3):
            y = 1 + int(rise(a) + n * PER)
            if y > 1:
                k.set(x, y, z, COPPER)
            if y + 1 < TOP:
                k.set(x, y + 1, z, BARS)
    # Rails round the opening under the dome and low shelves behind them.
    for x, z, r, a in around(X, Z, 1.6, 6.3):
        if r > 5.4:
            if a > 345 or a < 126:
                k.set(x, TOP + 1, z, 'bookshelf').set(x, TOP + 2, z, ('white_carpet', STAND, 'decorated_pot[facing=north]', 'white_carpet')[(x + z) % 4])
        elif r > 4.55 and (a > 345 or a < 126) or r <= 2.35 and (a > 351 or a < 135) and not k.get(x, TOP + 1, z):
            k.set(x, TOP + 1, z, BARS)
    k.fill(X, 5, Z, X, TOP - 1, Z, CHAIN).fill(X, 3, Z, X, 4, Z, GOLD).set(X, 2, Z, 'waxed_oxidized_lightning_rod[facing=down]')
    for i, j in SIDES.values():
        k.set(X + i, 4, Z + j, GOLD)


def note(k, a, y, text, wall=4.6):
    """A sign on the inside of a round wall as near as can be to an angle."""
    best = None
    for x, z, r, at in around(X, Z, wall - 2.2, wall):
        for way, (i, j) in SIDES.items():
            back = k.get(x - i, y, z - j)
            if back in (FACE, TRIM) and math.hypot(x - i - X, z - j - Z) > wall and not k.get(x, y, z):
                off = abs((at - a + 180) % 360 - 180)
                if best is None or off < best[0]:
                    best = (off, x, z, way)
    k.sign(best[1], y, best[2], SIGN % best[3], *text)


def hall(k):
    """What stands in the hall: the log of the nights, two stones from the sky, maps and a bench. Names at both doors."""
    for way, (i, j) in (('south', (0, 1)), ('east', (1, 0))):
        k.entrance(X + 9 * i, 1, Z + 9 * j)
        k.sign(X + 9 * i - 2 * j, 3, Z + 9 * j - 2 * i, SIGN % way, 'OBSERVATORY', 'Look up. Then', 'look up again')
    k.marker('observatory.door', X, 1, Z + 10, 'south')
    for u in (-2, 1):
        k.fill(X + u, 1, Z - 6, X + u + 1, 1, Z - 6, BLACK).set(X + u, 2, Z - 6, 'crying_obsidian').set(X + u + 1, 2, Z - 6, 'gilded_blackstone').set(X + u, 3, Z - 6, 'cobbled_deepslate_slab')
    k.sign(X, 2, Z - 6, SIGN % 'south', 'FELL TWICE', 'The same stone,', 'the same field,', 'a year apart')
    k.fill(X - 6, 1, Z - 1, X - 6, 1, Z + 1, 'dark_oak_stairs[facing=west]')
    k.set(X - 5, 1, Z - 4, 'cartography_table').set(X - 4, 1, Z - 5, WOOD).set(X - 4, 2, Z - 5, 'white_candle[candles=3,lit=true]')
    k.set(X + 5, 1, Z - 4, 'bookshelf').set(X + 4, 1, Z - 5, 'bookshelf').set(X + 5, 2, Z - 4, 'decorated_pot[facing=west]').set(X + 4, 2, Z - 5, STAND)
    k.set(X + 4, 1, Z + 4, 'lectern[facing=west]').set(X + 5, 1, Z + 3, WOOD).set(X + 5, 2, Z + 3, STAND).set(X + 3, 1, Z + 5, WOOD).set(X + 3, 2, Z + 5, 'white_carpet')
    k.sign(X + 5, 3, Z + 4, SIGN % 'west', 'LOG', 'Night 4,212:', 'still the same', 'stars')
    note(k, 205, 3, ('PENDULUM', 'It shows that', 'the world turns', 'It hangs still'), 6.6)
    for i, j in ((5, -2), (2, -5), (-5, -2), (-2, -5), (5, 2), (-2, 5)):
        k.set(X + i, ROOF - 1, Z + j, LAMP)


def lookout(k):
    """The room under the dome: a seat at the eyepiece, a table for the charts, the wheel that turns the dome."""
    y = TOP + 1
    k.set(X, y, Z - 5, 'dark_oak_stairs[facing=north]').mark('telescope', X + 1, y, Z - 5)
    k.sign(X - 2, y + 1, Z - 2, SIGN % 'north', 'EYEPIECE', 'If somebody is', 'looking back,', 'tell the desk')
    k.set(X + 5, y, Z - 3, 'cartography_table').set(X + 4, y, Z - 4, DESK).set(X + 3, y, Z - 5, DESK).set(X + 4, y + 1, Z - 4, STAND).set(X + 3, y + 1, Z - 5, 'white_carpet')
    k.sign(X + 5, y + 2, Z - 3, SIGN % 'west', 'THE SKY', 'Count the stars', 'The west is the', 'east again')
    k.set(X - 4, y, Z - 4, 'bookshelf').set(X - 4, y + 1, Z - 4, 'white_candle[candles=4,lit=true]').set(X - 5, y + 1, Z - 3, 'grindstone[face=wall,facing=east]')
    k.sign(X - 5, y + 2, Z - 3, SIGN % 'east', 'DOME', 'Turn slowly.', 'It turns back')


def main():
    k = Work('capitol_observatory')
    foot(k)
    shaft(k)
    rings(k)
    dome(k)
    stair(k)
    for a, text in ((60, ('HOME', 'The right one,', 'we are nearly', 'sure')), (330, ('THE DRY ONE', 'Somebody forgot', 'the sea')), (235, ('THE PALE ONE', 'Copied at night', 'and never', 'coloured in')),
                    (160, ('THE LAST ONE', 'It was not here', 'when the tower', 'was built'))):
        note(k, a + 22, 3 + int(rise(a + 22)) + PER, text)
    hall(k)
    lookout(k)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
