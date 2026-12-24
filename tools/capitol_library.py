"""The library on North Street. Seven books taller than a house stand on a shelf between two owls, one letter on each spine. Behind them a hall forty long under a vault of glass
with three storeys of shelves, a globe one can walk round, a reliquary and the stacks of the archive."""

import math
import sys

from capitol_west import BARS, BLACK, CARVED, CHAIN, COPPER, CU, FACE, FOOT, GLASS, GLOW, GOLD, LAMP, PILLAR, STAND, TRIM, WALL, Twin, Work, arched, around, crown
from joinery import letters

X, FRONT = -59, -67                         # the middle of the front and its line on the street, t counts from there to the north
M, G, H, SPRING = 2, 8, 14, 19              # floors: the hall and two galleries, then where the vault begins
NAVE = FRONT - 21                           # the middle line of the hall
WOOD, DESK, SEAT = 'dark_oak_planks', 'dark_oak_slab[type=top]', 'dark_oak_stairs[facing=%s]'
SIGN = 'dark_oak_wall_sign[facing=%s]'
RED, SAND, GREEN, BROWN = 'red_nether_bricks', 'smooth_sandstone', 'dark_prismarine', 'brown_terracotta'
# The books from left to right: where, how tall, cover, label, letter, bands and what the spine says.
BOOKS = ((-16, 18, RED, BLACK, GOLD, GOLD, 'L', 'LORE', 'What happened,', 'mostly'), (-11, 17, FACE, CU, TRIM, CU, 'I', 'INVENTORY', 'Everything that', 'was copied'),
         (-6, 20, GREEN, SAND, BLACK, GOLD, 'B', 'BESTIARY', 'What came out', 'wrong'), (0, 23, CU, TRIM, BLACK, GOLD, 'R'),
         (6, 18, SAND, RED, GOLD, RED, 'A', 'ARCHIVE', 'Paper with', 'stamps on it'), (11, 21, BLACK, BLACK, GOLD, GOLD, 'R', 'RELICS', 'Do not touch.', 'They remember'),
         (16, 17, BROWN, SAND, BLACK, GOLD, 'Y', 'YEARBOOK', 'Everybody who', 'is still here'))


GAPS = [','.join('slot_%d_occupied=true' % i for i in full) for full in ((0, 1, 3, 4), (0, 2, 5), (1, 2, 3, 5), (0, 1, 2, 4, 5))]


def shelf(k, x, y, z, way):
    t = k.rng.random()
    k.set(x, y, z, 'bookshelf' if t < 0.6 else 'chiseled_bookshelf[facing=%s,%s]' % (way, k.rng.choice(GAPS)) if t < 0.96 else 'barrel[facing=%s]' % way)


def pillar(u):
    """Whether a pier stands here: three from the middle and every five after that."""
    return abs(u) >= 3 and (abs(u) - 3) % 5 == 0 and abs(u) < 19


def books(k):
    """The shelf and what stands on it. A window in every spine, bands in relief, the pages to be seen from above and from the terrace behind."""
    for t in (0, 1):
        k.fill(X - 21, 0, FRONT - t, X + 21, 1 + t, FRONT - t, FOOT)
    k.fill(X - 21, M, FRONT - 1, X + 21, M, FRONT - 1, TRIM)
    for c, top, cover, label, ink, band, letter, *title in BOOKS:
        half = 3 if c == 0 else 2
        for dx in range(-half, half + 1):
            x, edge = X + c + dx, abs(dx) == half
            for y in range(M + 1, top + 1):
                if edge:
                    k.fill(x, y, FRONT - (5 if y > H else 3), x, y, FRONT - 2, cover)
                else:
                    k.fill(x, y, FRONT - 4, x, y, FRONT - 2, 'air' if y == top else 'quartz_bricks' if y % 2 else TRIM).set(x, y, FRONT - 1, label if 10 <= y <= 16 and abs(dx) < 2 else cover)
                if y in (M + 1, 9, top - 1) and not (c == 0 and y < 9):
                    k.set(x, y, FRONT - (1 if edge else 0), band)
            if y > H:
                k.set(x, H, FRONT - 4, TRIM)
        letters(k, X + c - 1, 11, FRONT, letter, ink, 'south')
        k.fill(X + c - half, M + 1, FRONT - 4, X + c + half, H - 1, FRONT - 4, FACE)
        if title:
            k.fill(X + c - 1, 5, FRONT - 4, X + c + 1, 8, FRONT - 1, 'air').fill(X + c - 1, 5, FRONT - 2, X + c + 1, 8, FRONT - 2, GLASS).fill(X + c, 5, FRONT - 2, X + c, 8, FRONT - 2, 'glass')
            k.sign(X + c, 4, FRONT, SIGN % 'south', *title)


def owls(k):
    """The bookends: an owl on a high foot at either end, with eyes that shine at night."""
    t = Twin(k, X)
    for y in range(11):
        t.fill(X + 19, y, FRONT - 4, X + 21, y, FRONT - 1, FOOT if y < 3 else TRIM if y in (3, 10) else WALL)
    t.fill(X + 20, 4, FRONT - 1, X + 20, 9, FRONT - 1, PILLAR).set(X + 20, 7, FRONT - 1, GOLD)
    for y in range(11, 17):
        for dx in (-1, 0, 1):
            for d in (2, 3, 4):
                if y == 16 and (dx == 0 or d != 3) or y == 11 and d == 4:
                    continue
                front = d == 2
                t.set(X + 20 + dx, y, FRONT - d, SAND if front and dx == 0 and y < 14 else 'ochre_froglight[axis=z]' if front and dx and y == 15 else COPPER if dx and y < 14 else CU)
        if y == 11:
            t.set(X + 19, y, FRONT - 1, GOLD).set(X + 21, y, FRONT - 1, GOLD)
    t.set(X + 20, 14, FRONT - 1, GOLD).set(X + 20, 15, FRONT - 2, BLACK)


def shell(k):
    """The hall: walls with piers, windows in the galleries, a shelf of small books in relief along the back, glass ends and the vault with its ribs."""
    k.fill(X - 21, 0, FRONT - 32, X + 21, M - 1, FRONT - 2, FOOT).fill(X - 20, 0, FRONT - 33, X + 20, 1, FRONT - 33, FOOT)
    for u in range(-20, 21):
        x, a = X + u, abs(u)
        b, pier = (a - 3) % 5 if a >= 3 else 2, pillar(u) or a >= 19
        for t in range(2, 32):
            k.set(x, M, FRONT - t, (FACE if (u // 2 + t // 2) % 2 else 'polished_tuff') if t > 11 or a < 4 else WOOD if u < 0 else 'polished_tuff')
        # The back.
        for y in range(M + 1, SPRING + 1):
            line = y in (G, H, SPRING)
            pane = not pier and (b in (2, 3) or a < 3) and (G + 2 <= y <= G + 4 or H + 1 <= y <= H + 3)
            k.set(x, y, FRONT - 31, TRIM if line else GLASS if pane else WALL if not pier else FACE)
            if pier:
                k.set(x, y, FRONT - 32, CARVED if y == SPRING - 1 else TRIM if line else PILLAR)
            elif line or y == M + 1:
                k.set(x, y, FRONT - 32, TRIM)
            elif y < G and y < (G - 1, G, G - 2, G - 1, G)[(b + a) % 5]:
                k.set(x, y, FRONT - 32, (RED, SAND, GREEN, CU, BROWN, BLACK)[(3 * a + b) % 6] if y != 5 else GOLD)
            # The wall between the hall and the rooms in front of it, above them it looks over the terrace.
            pane = not pier and b in (2, 3) and a > 3 and H + 1 <= y <= H + 3
            k.set(x, y, FRONT - 11, TRIM if line else GLASS if pane else WALL if y > H or a < 5 else FACE if pillar(u) or a > 18 else 'polished_blackstone_bricks' if u < 0 else WOOD)
            if y > H and pillar(u):
                k.set(x, y, FRONT - 10, PILLAR)
            if y == SPRING:
                k.set(x, y, FRONT - 10, COPPER)
        if pier:
            k.fill(x, 2, FRONT - 33, x, 6, FRONT - 33, FOOT).set(x, 7, FRONT - 33, 'polished_tuff_slab')
        # The vault.
        for t in range(9, 34):
            for y in range(SPRING, SPRING + 12):
                r, turn = math.hypot(t - 21, y - SPRING), math.degrees(math.atan2(y - SPRING, t - 21))
                rib = pillar(u)
                if 9.4 < r <= 10.4 and y > SPRING:
                    k.set(x, y, FRONT - t, CU if rib or t == 21 or a == 20 or min(turn % 36, -turn % 36) < 2.4 else GLASS)
                elif 10.4 < r <= 11.4 and (rib or a == 20) and y > SPRING:
                    k.set(x, y, FRONT - t, COPPER if t != 21 else GOLD)
                elif r <= 9.4 and a == 20:
                    k.set(x, y, FRONT - t, TRIM if y == SPRING else CU if 4.6 < r <= 5.4 or r <= 1.5 or min(turn % 45, -turn % 45) * math.radians(1) * r < 0.5 else GLASS)
    # The ends: one tall window with a round head between piers.
    for s in (-1, 1):
        for t in range(5, 32):
            for y in range(M + 1, SPRING + 1 if t > 10 else H):
                v = t - 21
                pane, line = arched(v, y, 2.5, M + 2, H + 1), y in (G, H, SPRING)
                k.set(X + 20 * s, y, FRONT - t, TRIM if line else (COPPER if v == 0 else GLASS) if pane else WALL)
                if abs(v) in (4, 9) or t in (5, 31):
                    k.set(X + 21 * s, y, FRONT - t, TRIM if line else PILLAR)
                elif line or y == M + 1:
                    k.set(X + 21 * s, y, FRONT - t, TRIM)
                elif arched(v, y, 3.5, M + 2, H + 1) and not arched(v, y, 2.5, M + 2, H + 1):
                    k.set(X + 21 * s, y, FRONT - t, CU)
        k.fill(X + 21 * s, M, FRONT - 31, X + 21 * s, M, FRONT - 2, FOOT)


def near_stair(a, t):
    """How far a place in the hall lies from the winding stair in the corner next to it."""
    return math.hypot(a - 16, t - 15)


def galleries(k):
    """Two galleries round the hall on slender columns, the lower one with a ring in the middle that leads round the globe, shelves behind them and a winding stair in two corners."""
    for f in (G, H):
        for u in range(-19, 20):
            for t in range(12, 31):
                x, z, a, r, w = X + u, FRONT - t, abs(u), math.hypot(u, t - 21), near_stair(abs(u), t)
                band, ring = t <= 15 or t >= 27 or a >= 16, f == G and 5 <= r <= 7
                if not (band or ring or w <= 4.2):
                    continue
                edge = 3.5 < w <= 4.2 and a < 17 and t > 14 or w > 4.2 and (t in (15, 27) and a <= 16 or a == 16 and 15 < t < 27) if band or w <= 4.2 else r > 6.2
                k.set(x, f, z, TRIM if edge or f == G and 5 <= r <= 7 else WOOD)
                if edge and not (f == G and a <= 4 and t in (15, 27)):
                    k.set(x, f + 1, z, BARS)
    for u in range(-19, 20):
        x, a, b = X + u, abs(u), (abs(u) - 3) % 5
        for t in (15, 27):
            if pillar(u) and near_stair(a, t) > 4.5:
                k.fill(x, M + 1, FRONT - t, x, SPRING - 1, FRONT - t, PILLAR).set(x, G, FRONT - t, TRIM).set(x, H, FRONT - t, TRIM).set(x, M + 1, FRONT - t, CARVED).set(x, SPRING, FRONT - t, CU).set(x, SPRING - 1, FRONT - t, GOLD)
                for f in (G, H):
                    k.set(x, f - 1, FRONT - (14 if t == 15 else 28), LAMP)
        for t, way in ((12, 'north'), (30, 'south')):
            for y in range(M + 1, SPRING):
                pane = a > 3 and b in (2, 3) and (H < y < H + 4 or y in (G + 2, G + 3, G + 4) and t == 30) or a < 3 and t == 30 and (H < y < H + 4 or G + 2 <= y <= G + 4)
                door = t == 12 and (a <= 2 and y < G or a in (10, 11) and (G < y < G + 4 or H < y < H + 4))
                if y in (G, H) or pane or door or near_stair(a, t) <= 3.5:
                    continue
                k.set(x, y, FRONT - t, FACE if a == 19 or pillar(u) else 'bookshelf') if a == 19 or pillar(u) else shelf(k, x, y, FRONT - t, way)
    for s, way, turn in ((-1, 'east', 0.125), (1, 'west', 0.375)):
        for t in range(13, 30):
            for y in range(M + 1, SPRING):
                if y not in (G, H) and abs(t - 21) > 3 and near_stair(19, t) > 3.5:
                    shelf(k, X + 19 * s, y, FRONT - t, way)
        k.spiral(X + 16 * s, FRONT - 15, M + 1, H, 'smooth_quartz_slab', COPPER, r=2, turn=turn)
        k.set(X + 16 * s, H + 2, FRONT - 15, STAND).set(X + 16 * s, G + 1, FRONT - 15, GLOW).set(X + 16 * s, M + 3, FRONT - 15, GLOW)
        for t in (24, 28):
            k.set(X + 17 * s, G - 1, FRONT - t, LAMP).set(X + 17 * s, H - 1, FRONT - t, LAMP)
        crown(k, X + 11 * s, 16, NAVE, 28)
        for u, t in ((6, 29), (12, 13)):
            k.fill(X + u * s, M + 1, FRONT - t, X + u * s, G - 1, FRONT - t, 'ladder[facing=%s]' % ('south' if t > 20 else 'north'))
    for s in (-1, 1):
        k.set(X + 18 * s, H + 1, FRONT - 29, STAND)
    # A cornice over the shelves, up to where the glass begins.
    for u in range(-19, 20):
        for t in (12, 30):
            k.soft(X + u, SPRING, FRONT - t, TRIM).soft(X + u, SPRING + 1, FRONT - t, 'waxed_oxidized_cut_copper_slab')
    # The ways through the wall: from the entrance, from the lower gallery into both rooms and from the upper one out on the terrace.
    k.air(X - 2, M + 1, FRONT - 11, X + 2, G - 1, FRONT - 11).fill(X - 3, M + 1, FRONT - 11, X - 3, G, FRONT - 11, PILLAR).fill(X + 3, M + 1, FRONT - 11, X + 3, G, FRONT - 11, PILLAR).set(X, G, FRONT - 11, GOLD)
    for u in (-11, 10):
        for f in (G, H):
            k.air(X + u, f + 1, FRONT - 12, X + u + 1, f + 3, FRONT - 11).fill(X + u, f, FRONT - 11, X + u + 1, f, FRONT - 11, TRIM)


def middle(k):
    """The globe in its brass ring, the librarian before it, tables to read at under lamps on both sides."""
    for dx in range(-6, 7):
        for dy in range(-6, 7):
            for dz in range(-6, 7):
                r, at = math.sqrt(dx * dx + dy * dy + dz * dz), (X + dx, 10 + dy, NAVE + dz)
                if r <= 4.35:
                    lon, lat = math.atan2(dz, dx), dy / 4.3
                    land = math.sin(2 * lon + 2.4) + 0.8 * math.sin(3 * lat - lon * 3) + 0.4 * math.cos(6 * lat) > 0.45
                    k.set(*at, 'birch_planks' if not land else 'moss_block' if abs(lat) < 0.4 else 'packed_mud')
                elif dz == 0 and 4.6 < r <= 5.5:
                    k.set(*at, GOLD)
    k.disc(X, M + 1, NAVE, 1.5, WOOD).fill(X, M + 2, NAVE, X, M + 3, NAVE, GOLD)
    k.station('librarian', X, M + 1, FRONT - 17, 'south')
    for s in (-1, 1):
        k.fill(X + s, M + 1, FRONT - 16, X + 2 * s, M + 1, FRONT - 16, WOOD).fill(X + 2 * s, M + 1, FRONT - 18, X + 2 * s, M + 1, FRONT - 17, WOOD).set(X + 2 * s, M + 2, FRONT - 16, STAND)
        k.set(X + s, M + 2, FRONT - 16, 'bell[attachment=floor,facing=north]' if s < 0 else 'white_carpet').set(X + 2 * s, M + 2, FRONT - 18, 'white_candle[candles=3,lit=true]' if s < 0 else 'potted_fern')
        for t, last in ((17, 12), (24, 15)):
            for u in range(8, last + 1):
                x = X + u * s
                k.fill(x, M + 1, FRONT - t - 1, x, M + 1, FRONT - t, DESK)
                if (u - 8) % 2 == 0:
                    k.set(x, M + 1, FRONT - t + 1, SEAT % 'south').set(x, M + 1, FRONT - t - 2, SEAT % 'north')
                if u % 4 == 1:
                    k.set(x, M + 2, FRONT - t, STAND)
                elif k.rng.random() < 0.6:
                    k.set(x, M + 2, FRONT - t - k.rng.randint(0, 1), k.rng.choice(('white_carpet', 'white_carpet', 'white_candle[candles=2,lit=true]', 'light_gray_carpet')))
        k.fill(X + 8 * s, M + 1, FRONT - 22, X + 18 * s, M + 1, FRONT - 20, 'cyan_carpet')
        k.set(X + 18 * s, M + 1, FRONT - 23, SEAT % ('west' if s < 0 else 'east')).set(X + 18 * s, M + 1, FRONT - 24, DESK).set(X + 18 * s, M + 2, FRONT - 24, STAND)
    k.mark('reading_tables', X + 11, M + 1, NAVE)


def front(k):
    """The door in the middle book, the entrance and the terrace over the rooms with the backs of the books along it."""
    k.air(X - 1, M + 1, FRONT - 4, X + 1, 7, FRONT - 1).fill(X - 2, M + 1, FRONT - 1, X - 2, 8, FRONT - 1, PILLAR).fill(X + 2, M + 1, FRONT - 1, X + 2, 8, FRONT - 1, PILLAR).fill(X - 1, 8, FRONT - 1, X + 1, 8, FRONT - 1, TRIM).set(X, 7, FRONT - 3, LAMP)
    for t in (0, 1):
        k.fill(X - 2, 1 + t, FRONT - t, X + 2, 1 + t, FRONT - t, 'smooth_quartz_stairs[facing=north]')
    k.entrance(X, 1, FRONT).marker('library.door', X, 1, FRONT + 1, 'south')
    for u in range(-19, 20):
        for t in range(5, 11):
            a = abs(u)
            k.set(X + u, H, FRONT - t, 'glass' if a in (1, 2) and 6 <= t <= 9 else 'polished_tuff' if a % 5 == 3 or t in (5, 10) else FACE)
            if a == 4 and t not in (7, 8):
                k.fill(X + u, M + 1, FRONT - t, X + u, H - 1, FRONT - t, WALL)
            elif a == 4:
                k.fill(X + u, 7, FRONT - t, X + u, H - 1, FRONT - t, WALL).set(X + u, 7, FRONT - t, TRIM)
    crown(k, X, 11, FRONT - 7, H - 1)
    k.fill(X, M, FRONT - 9, X, M, FRONT - 5, GOLD)
    t = Twin(k, X)
    t.fill(X + 3, M + 1, FRONT - 6, X + 3, M + 1, FRONT - 5, SEAT % 'east').fill(X + 3, M + 1, FRONT - 10, X + 3, M + 1, FRONT - 9, 'moss_block').fill(X + 3, M + 2, FRONT - 10, X + 3, M + 2, FRONT - 9, 'flowering_azalea').set(X + 3, M + 1, FRONT - 1, STAND)
    k.sign(X - 3, 5, FRONT - 9, SIGN % 'east', 'RELIQUARY', 'What came back', 'from the copies').sign(X + 3, 5, FRONT - 9, SIGN % 'west', 'ARCHIVE', 'Stacks A to F,', 'lines 1 to 12')
    k.sign(X - 2, 4, FRONT, SIGN % 'south', 'LIBRARY', 'Relics, books', 'and letters').sign(X + 2, 4, FRONT, SIGN % 'south', 'LIBRARY', 'Quiet, please.', 'The books are', 'listening')
    # The doors at both ends, two steps up from the lanes.
    t.air(X + 20, M + 1, FRONT - 8, X + 21, M + 4, FRONT - 7).fill(X + 21, M, FRONT - 8, X + 21, M, FRONT - 7, 'air')
    for i in (0, 1):
        t.fill(X + 21 - i, 1 + i, FRONT - 8, X + 21 - i, 1 + i, FRONT - 7, 'smooth_quartz_stairs[facing=west]')
    t.fill(X + 21, M + 5, FRONT - 9, X + 21, M + 5, FRONT - 6, CU).fill(X + 21, 1, FRONT - 9, X + 21, M + 4, FRONT - 9, PILLAR).fill(X + 21, 1, FRONT - 6, X + 21, M + 4, FRONT - 6, PILLAR)
    t.set(X + 21, M + 4, FRONT - 7, LAMP)
    k.entrance(X - 21, 1, FRONT - 7).entrance(X + 21, 1, FRONT - 7)
    k.sign(X - 21, M + 1, FRONT - 7, SIGN % 'north', 'LIBRARY', 'Relics').sign(X + 21, M + 1, FRONT - 7, SIGN % 'north', 'LIBRARY', 'Archive')
    t.fill(X + 19, M + 1, FRONT - 5, X + 19, H - 1, FRONT - 5, WALL)
    # The terrace.
    t.fill(X + 20, H + 1, FRONT - 10, X + 20, H + 1, FRONT - 5, BARS).fill(X + 5, H + 1, FRONT - 10, X + 7, H + 1, FRONT - 10, 'smooth_quartz_stairs[facing=north]')
    for u in (4, 8, 14, 18):
        t.set(X + u, H + 1, FRONT - 10, 'moss_block').set(X + u, H + 2, FRONT - 10, STAND if u in (8, 14) else 'azalea')
    t.fill(X + 15, H + 1, FRONT - 10, X + 17, H + 1, FRONT - 10, 'smooth_quartz_stairs[facing=north]')


def reliquary(k):
    """What came back from the copies: a beast with a head at either end under the ceiling, a balcony to see it from, relics in the windows and on the shelves along the wall."""
    z = FRONT - 7
    k.fill(X - 16, 11, z, X - 8, 11, z, 'bone_block[axis=x]')
    for u in range(-15, -8, 2):
        for d in (-1, 1):
            k.set(X + u, 11, z + d, 'bone_block[axis=z]').set(X + u, 10, z + d, 'bone_block[axis=y]').set(X + u, 9, z + d, 'smooth_quartz_slab[type=top]')
    for c, s in ((-17, -1), (-7, 1)):
        k.fill(X + c, 10, z - 1, X + c + s, 11, z + 1, 'bone_block[axis=x]').set(X + c, 12, z, 'bone_block[axis=x]').set(X + c, 11, z - 1, BLACK).set(X + c, 11, z + 1, BLACK).fill(X + c + s, 11, z - 1, X + c + s, 11, z + 1, 'smooth_quartz_slab')
        k.set(X + c, 9, z, 'smooth_quartz_slab[type=top]').set(X + c + s, 9, z, 'smooth_quartz_slab[type=top]')
    for u in range(-18, -4):
        if (u + 16) % 5 > 1 and (u + 16) % 5 < 4:
            k.fill(X + u, M + 1, FRONT - 5, X + u, M + 1, FRONT - 5, 'dark_oak_planks').set(X + u, M + 2, FRONT - 5, 'decorated_pot[facing=north]' if u % 2 else STAND)
    for u in (-14, -10):
        k.fill(X + u, 12, z, X + u, H - 1, z, CHAIN)
    k.fill(X - 13, G, FRONT - 10, X - 8, G, FRONT - 9, WOOD).fill(X - 13, G, FRONT - 9, X - 8, G, FRONT - 9, TRIM).fill(X - 13, G + 1, FRONT - 9, X - 8, G + 1, FRONT - 9, BARS).set(X - 13, G + 1, FRONT - 10, BARS).set(X - 8, G + 1, FRONT - 10, BARS)
    k.set(X - 13, G - 1, FRONT - 9, LAMP).set(X - 8, G - 1, FRONT - 9, LAMP)
    k.station('relic_curator', X - 11, M + 1, FRONT - 10, 'south')
    for u in (-14, -13, -9, -8):
        k.set(X + u, M + 1, FRONT - 9, WOOD)
    k.set(X - 13, M + 2, FRONT - 9, STAND).set(X - 9, M + 2, FRONT - 9, 'light_weighted_pressure_plate').set(X - 8, M + 2, FRONT - 9, 'white_candle[candles=3,lit=true]').set(X - 14, M + 2, FRONT - 9, 'white_carpet')
    k.sign(X - 9, M + 3, FRONT - 10, SIGN % 'south', 'RELICS', 'Seen, sorted', 'and explained')
    for u, thing in ((-19, 'decorated_pot[facing=south]'), (-18, 'bell[attachment=floor,facing=south]'), (-17, 'skeleton_skull[rotation=0]'), (-16, 'amethyst_cluster[facing=up]'), (-7, 'waxed_oxidized_copper_golem_statue[facing=south]'), (-6, 'decorated_pot[facing=south]'), (-5, 'conduit')):
        k.set(X + u, M + 1, FRONT - 10, WOOD).set(X + u, M + 2, FRONT - 10, thing).set(X + u, M + 5, FRONT - 10, 'dark_oak_slab[type=top]')
    k.set(X - 18, M + 4, FRONT - 10, LAMP).set(X - 6, M + 4, FRONT - 10, LAMP)
    for c, thing, *text in ((-16, 'piglin_head[rotation=8]', 'A FACE', 'Nobody lost it'), (-11, 'heavy_core', 'A WEIGHT', 'It was heavier', 'on the way in'), (-6, 'end_portal_frame[facing=north]', 'HALF A DOOR', 'The rest stayed', 'where it was')):
        k.set(X + c, 5, FRONT - 3, thing).set(X + c, 9, FRONT - 3, GLOW).sign(X + c, 4, FRONT - 5, SIGN % 'north', *text)
    k.sign(X - 8, G + 2, FRONT - 10, SIGN % 'west', 'FOUND IN B2', 'Two heads and', 'no tail. Both', 'ends bite')
    k.set(X - 18, H - 1, FRONT - 9, LAMP).set(X - 6, H - 1, FRONT - 9, LAMP).set(X - 7, G + 2, FRONT - 10, WOOD).set(X - 7, G + 1, FRONT - 10, WOOD).set(X - 7, G, FRONT - 10, TRIM)


def archive(k):
    """The stacks on two floors with a grating between them, a small desk at every window. In the last row above lies a book that is not finished."""
    k.fill(X + 5, G, FRONT - 10, X + 19, G, FRONT - 5, 'waxed_oxidized_copper_grate')
    for f in (M, G):
        for i, u in enumerate((8, 9, 13, 14, 18)):
            for t in range(5, 9):
                for y in range(f + 1, f + 6):
                    k.set(X + u, y, FRONT - t, 'bookshelf' if k.rng.random() < 0.5 else 'barrel[facing=%s]' % ('west' if u in (8, 13, 18) else 'east') if k.rng.random() < 0.35 else 'chiseled_bookshelf[facing=%s,slot_1_occupied=true,slot_2_occupied=true,slot_5_occupied=true]' % ('west' if u in (8, 13, 18) else 'east'))
            if u in (8, 13, 18):
                n = i // 2 * 2 + (1 if f == M else 7)
                k.sign(X + u, f + 3, FRONT - 9, SIGN % 'north', 'LINE %d' % n, 'and %d' % (n + 1), 'A to F')
        for c in (6, 11, 16):
            k.set(X + c, f + 1, FRONT - 5, DESK).set(X + c, f + 2, FRONT - 5, 'white_candle[candles=3,lit=true]').set(X + c, f + 1, FRONT - 6, SEAT % 'north')
            k.set(X + c, f + 5, FRONT - 9, LAMP)
    k.set(X + 19, G + 1, FRONT - 6, 'lectern[facing=north]').sign(X + 19, G + 3, FRONT - 6, SIGN % 'north', 'This one is', 'about you.', 'It is not', 'finished').set(X + 19, G + 1, FRONT - 7, 'cyan_carpet').set(X + 19, H - 1, FRONT - 7, LAMP)
    k.mark('archive_stacks', X + 11, M + 1, FRONT - 9)


def main():
    k = Work('capitol_library')
    shell(k)
    books(k)
    owls(k)
    galleries(k)
    middle(k)
    front(k)
    reliquary(k)
    archive(k)
    k.sign(X - 13, 5, FRONT - 13, SIGN % 'north', 'STAIRS', 'Two galleries', 'and the terrace') if k.get(X - 13, 5, FRONT - 12) else None
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
