"""The Enchanters' Hall, the odd one of the Works Yard. A round brick hall is the setting of a ring: eight copper claws rise from the ground as its piers and hold a crystal
forty blocks high, whose lower end hangs free over a floor of runes. A bridge from the upper book gallery leads into the crystal."""

import math
import sys

from capitol_plan import Piece
from capitol_yard import BAND, BARS, BASE, BRICK, CU, IRON, LAMP, NEW, OLD, TILE, plate
from craft import BACK
from places_local import helix

X, Z = 89, -25
G1, G2, TOP = 6, 11, 16         # the two galleries and the top of the wall
STAIR = 297.0                   # where both stairs begin, in degrees from east over south
GEM, DEEP, GLOW = 'amethyst_block', 'purple_stained_glass', 'pearlescent_froglight'
CUT = ((6, 0.3), (12, 3.4), (19, 5.2), (34, 4.9), (47, 0.4))      # height and radius of the crystal where its slope changes


def cells(reach=11):
    for x in range(X - reach, X + reach + 1):
        for z in range(Z - reach, Z + reach + 1):
            dx, dz = x - X, z - Z
            yield x, z, math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 360


def off(angle, middle):
    return (angle - middle + 180) % 360 - 180


def side(dx, dz):
    """The way from the middle to a place on the ring."""
    return ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else ('south' if dz > 0 else 'north')


def ring(k):
    """The wall: brick outside with a lancet in each bay, books inside, a pier with a claw on it between two bays."""
    for x, z, d, a in cells():
        bay = round(a / 45) * 45 % 360
        s = d * math.radians(off(a, bay))
        pier = abs(d * math.radians(off(a, round((a - 22.5) / 45) * 45 + 22.5))) < 1.05
        door = bay in (90, 180)
        way = side(x - X, z - Z)
        if d < 9.5:
            k.set(x, 0, z, TILE if (x + z) % 2 else 'polished_deepslate')
        elif d < 11.5:
            k.set(x, 0, z, BASE)
        for y in range(1, TOP + 1):
            glass = abs(s) < 1.6 and (2 if not door else 7) <= y <= 13 and abs(s) < (9 if y < 12 else 1.2 if y < 13 else 0.6)
            gate = door and y <= 5 and abs(s) < (1.6 if y < 5 else 0.6)
            rim = abs(s) < 2.6 and not glass and not gate
            if 8.5 <= d < 9.5:
                shelf = 'bookshelf' if (x * 7 + y * 3 + z * 5) % 4 else 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true]' % BACK[way]
                pane = 'blue_stained_glass' if y < G1 else DEEP if y < G2 else 'magenta_stained_glass'
                k.set(x, y, z, 'air' if gate else NEW if glass and y in (G1, G2) else pane if glass else IRON if y in (G1, G2, TOP) else 'stripped_dark_oak_wood' if rim or y in (1, 5, 10, 15) else shelf)
            elif 9.5 <= d < 10.5:
                if gate or glass:
                    continue
                block = BASE if y < 2 else CU if pier else BAND if rim and (y > 11 or y % 2) or y == G1 else BRICK
                if rim and abs(s) < 0.6 and y == 6:
                    block = 'waxed_copper_block'
                if y in (14, 15) and not pier:
                    block = BAND if y == 15 else 'waxed_copper_bulb[lit=true]' if abs(s) < 0.6 else ('chiseled_deepslate', GEM, 'waxed_chiseled_copper', TILE)[(round(s) + 2) % 4]
                k.set(x, y, z, CU if y == TOP else block)
            elif 10.5 <= d < 11.5:
                post = door and abs(s) < 2.7 and not gate
                if pier:
                    k.set(x, y, z, BASE if y < 3 else 'waxed_copper_block' if y in (3, 14) else CU if y % 4 else OLD)
                elif y == TOP:
                    k.set(x, y, z, CU + '_stairs[facing=%s,half=top]' % BACK[way])
                elif post and y < 8:
                    k.set(x, y, z, CU + '_slab' if y == 7 else BASE if y < 2 else 'waxed_copper_block' if y == 6 and abs(s) < 0.6 else IRON)
                elif y == 1 and not gate:
                    k.set(x, y, z, 'polished_tuff_stairs[facing=%s]' % BACK[way])


def roof(k):
    """A low ring of copper round the crystal, closed with glass where they meet."""
    for x, z, d, a in cells():
        if 5.7 <= d < 10.5:
            h = TOP + 0.5 + (10.5 - d) * 0.72
            y, half = int(h), h % 1 >= 0.5
            rib = min(abs(off(a, 22.5 + 45 * i)) for i in range(8)) * math.radians(1) * d < 0.6
            kind = CU if rib or d < 6.7 else OLD
            k.fill(x, TOP if d > 9.5 else y - 1, z, x, y, z, kind)
            if half:
                k.set(x, y + 1, z, kind + '_slab')
        elif d < 5.7:
            k.fill(x, 19, z, x, 20, z, 'magenta_stained_glass')


def radius(y):
    for (y0, r0), (y1, r1) in zip(CUT, CUT[1:]):
        if y <= y1:
            return r0 + (r1 - r0) * (y - y0) / (y1 - y0)


def inside(dx, dz, r):
    return max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * 0.72) <= r + 0.12


def crystal(k, x0=X, z0=Z, cut=CUT, lean=(1.4, -1.0)):
    """Eight facets, light and dark by turns, a glowing heart and a point that is a little off its middle as real ones are."""
    foot, tip, shoulder = cut[0][0], cut[-1][0], cut[-2][0]
    for y in range(foot, tip + 1):
        r = radius(y) if cut is CUT else cut[0][1] + (cut[1][1] - cut[0][1]) * (y - foot) / max(1, shoulder - foot) if y <= shoulder else cut[1][1] * (tip + 0.6 - y) / (tip + 0.6 - shoulder)
        t = max(0, y - shoulder) / (tip - shoulder)
        for x in range(x0 - 7, x0 + 8):
            for z in range(z0 - 7, z0 + 8):
                dx, dz = x - x0 - lean[0] * t, z - z0 - lean[1] * t
                if not inside(dx, dz, r):
                    continue
                if inside(dx, dz, r - 1):
                    block = GLOW if inside(dx, dz, r - 2) else DEEP
                elif max(abs(dx), abs(dz)) >= (abs(dx) + abs(dz)) * 0.72:
                    block = 'budding_amethyst' if (x * 5 + y * 3 + z) % 11 == 0 else 'purpur_block' if abs(dz) > abs(dx) and (dx + y * 0.4) % 9 < 1 else GEM
                else:
                    block = DEEP if y < tip - 3 else 'magenta_stained_glass'
                k.set(x, y, z, block)


def heart(k):
    k.set(X, CUT[0][0], Z, 'amethyst_cluster[facing=down]').set(X, CUT[0][0] + 1, Z, DEEP).set(X, CUT[0][0] + 2, Z, GLOW).set(X + 1, CUT[-1][0] + 1, Z - 1, 'end_rod[facing=up]')
    # A room in it, one bridge away from the upper gallery.
    for y in range(G2 + 1, G2 + 5):
        for x in range(X - 3, X + 4):
            for z in range(Z - 3, Z + 4):
                if inside(x - X, z - Z, 2.0 if y < G2 + 4 else 1.0):
                    k.set(x, y, z, 'air').set(x, G2, z, GLOW if (x, z) == (X, Z) else 'purpur_block')
                elif k.get(x, y, z) and 'frog' in k.get(x, y, z):
                    k.set(x, y, z, DEEP)
    for x in range(X - 6, X - 1):
        k.set(x, G2, Z, 'waxed_weathered_copper_grate').air(x, G2 + 1, Z, x, G2 + 3, Z)
        for z in (Z - 1, Z + 1):
            if x < X - 3:
                k.set(x, G2, z, IRON).set(x, G2 + 1, z, BARS)
    k.set(X + 2, G2 + 1, Z, 'purpur_stairs[facing=east]').set(X + 1, G2 + 1, Z + 1, 'amethyst_cluster[facing=up]').set(X + 1, G2 + 1, Z - 1, 'medium_amethyst_bud[facing=up]').set(X, G2 + 1, Z - 2, 'large_amethyst_bud[facing=up]')


def claws(k):
    """Each claw leaves its pier, bends over the roof and closes on the crystal's shoulder."""
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        for step in range(121):
            t = math.radians(step * 0.72)
            r, y = 5.9 + 4.7 * math.cos(t), TOP + 9 * math.sin(t)
            for deep in (0, 0.9):
                for wide in (-0.5, 0.5) if step < 70 else (0,):
                    q = min(r + deep * math.cos(t), 11.2)
                    x, z = round(X + q * math.cos(a) - wide * math.sin(a)), round(Z + q * math.sin(a) + wide * math.cos(a))
                    if abs(x - X) <= 11 and abs(z - Z) <= 11:
                        k.set(x, round(y + deep * math.sin(t)), z, 'gold_block' if step > 108 else 'waxed_copper_block' if step > 90 or 36 < step < 44 else CU if deep else OLD)
        k.set(round(X + 10.6 * math.cos(a)), 9, round(Z + 10.6 * math.sin(a)), 'waxed_copper_bulb[lit=true]')
    # The small ones that came with it stand in the corners of the plot.
    for x, z, h in ((X - 9, Z + 9, 7), (X + 9, Z + 9, 5), (X - 9, Z - 9, 5), (X + 9, Z - 9, 8)):
        k.fill(x - 1, 0, z - 1, x + 1, 1, z + 1, BASE)
        crystal(k, x, z, ((2, 1.0), (h - 1, 1.3), (h + 2, 0.3)), (0.4, 0.4))
        k.set(x + (1 if x < X else -1), 2, z - (1 if z > Z else -1), 'amethyst_cluster[facing=up]')


def runes(k):
    """Two squares in a ring make a star of eight points round the altar. All of it is flush with the floor."""
    for x, z, d, a in cells(7):
        dx, dz = abs(x - X), abs(z - Z)
        turn = min(abs(off(a, 45 * i)) for i in range(8))
        if 5.6 <= d < 6.6:
            k.set(x, 0, z, 'gold_block' if turn < 12 else 'crying_obsidian')
        elif d < 5.6:
            k.set(x, 0, z, GEM if max(dx, dz) == 4 or dx + dz == 6 else 'waxed_chiseled_copper' if d < 0.5 else 'purpur_block' if d < 1.5 else 'chiseled_deepslate' if 2.5 <= d < 3.5 and turn < 9 else 'polished_blackstone')


def galleries(k):
    for level in (G1, G2):
        for x, z, d, a in cells(9):
            if 5.6 <= d < 8.5:
                k.set(x, level, z, IRON if d < 6.5 else 'dark_oak_planks' if (x + z) % 3 else 'stripped_dark_oak_wood')
                if d < 6.5:
                    k.soft(x, level + 1, z, BARS)
        for i in range(8):
            a = math.radians(45 * i + 22.5)
            k.set(round(X + 6.1 * math.cos(a)), level - 1, round(Z + 6.1 * math.sin(a)), LAMP)
    k.air(X - 6, G2 + 1, Z, X - 6, G2 + 2, Z)
    # Two stairs, one over the other, wind along the books.
    for y0, y1 in ((1, G1 + 1), (G1 + 1, G2 + 1)):
        helix(k, X, Z, 6.9, 8.1, y0, y1, 'dark_oak_slab', turn=1 - STAIR / 360, per=25)
    # Where a stair comes through a floor its inner edge has a rail.
    for x, z, d, a in cells(9):
        for level in (G1, G2):
            if 5.6 <= d < 6.6 and k.empty(x, level, z):
                k.set(x, level, z, IRON).set(x, level + 1, z, BARS)


def rooms(k):
    k.station('runic_altar', X, 1, Z, 'south')
    k.station('enchanting_lectern', X, 1, Z - 7, 'south')
    oak = 'dark_oak_slab[type=top]'
    for x in (X - 2, X + 2):
        k.set(x, 1, Z - 7, 'stripped_dark_oak_wood').set(x, 2, Z - 7, 'candle[candles=4,lit=true]')
    # Below: a table for cutting stones, one for reading and one for brewing.
    for dx, y, dz, block in ((7, 1, 3, 'smithing_table'), (7, 1, 2, 'grindstone[face=floor,facing=west]'), (7, 2, 3, 'amethyst_cluster[facing=up]'), (6, 1, 5, GEM), (6, 2, 5, 'large_amethyst_bud[facing=up]'), (5, 1, 6, 'barrel[facing=up]'),
                             (-6, 1, 5, 'cartography_table'), (-5, 1, 6, oak), (-5, 2, 6, 'candle[candles=3,lit=true]'), (-7, 1, -3, 'water_cauldron[level=2]'), (-7, 1, -4, oak),
                             (-7, 2, -4, 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]'), (-6, 1, -5, 'decorated_pot'), (-5, 1, -6, oak), (-5, 2, -6, 'potted_crimson_fungus')):
        k.set(X + dx, y, Z + dz, block)
    # On the galleries: desks at the windows and stones that still grow.
    # They stand where the gallery is two wide, so that the way round stays free.
    for dx, y, dz, block in ((-8, G1 + 1, 0, 'lectern[facing=east]'), (0, G1 + 1, 8, oak), (-1, G1 + 1, 8, oak), (1, G1 + 1, 8, oak), (0, G1 + 2, 8, 'candle[candles=3,lit=true]'), (-1, G1 + 2, 8, 'potted_allium'),
                             (0, G1 + 1, 7, 'dark_oak_stairs[facing=south]'), (0, G2 + 1, 8, oak), (0, G2 + 2, 8, 'candle[candles=3,lit=true]'), (-1, G2 + 1, 8, 'budding_amethyst'), (-1, G2 + 2, 8, 'large_amethyst_bud[facing=up]'),
                             (-8, G2 + 1, 2, 'budding_amethyst'), (-8, G2 + 2, 2, 'amethyst_cluster[facing=up]'), (-8, G2 + 1, -2, 'lodestone'), (-8, G2 + 2, -2, 'lightning_rod[facing=up]')):
        k.set(X + dx, y, Z + dz, block)
    for dx, dz in ((-11, -3), (-11, 3), (-3, 11), (3, 11)):
        k.set(X + dx, 5, Z + dz, IRON).set(X + dx, 4, Z + dz, LAMP)
    for x, z, way in ((X - 3, Z + 11, 'south'), (X + 3, Z + 11, 'south'), (X - 11, Z - 3, 'west'), (X - 11, Z + 3, 'west')):
        plate(k, x, 3, z, way, 'ENCHANTERS', 'Enchant items', 'and craft', 'runic gear')
    plate(k, X + 2, 3, Z - 8, 'south', 'BOOK GALLERY', 'Cross the upper', 'bridge into', 'the crystal', wall='stripped_dark_oak_wood')
    k.marker('enchanters_hall.door', X, 1, Z + 12, 'south')


def main():
    k = Piece('capitol_enchanters_hall')
    ring(k)
    runes(k)
    roof(k)
    galleries(k)
    crystal(k)
    heart(k)
    claws(k)
    rooms(k)
    k.mark('rune_floor', X, 1, Z + 4).mark('book_gallery', X - 7, G1 + 1, Z).mark('inside_the_crystal', X, G2 + 1, Z)
    k.entrance(X, 1, Z + 11).entrance(X - 11, 1, Z)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
