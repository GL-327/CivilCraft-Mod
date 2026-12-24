"""The Machine Hall of the Works Yard is one steam engine that people walk about in. Its flywheel stands in the ground as the front with the door between two spokes,
three cylinders come out of the roof, each larger than the last, and the crankshaft turns over the heads of everybody. Below it the field rigs called minions are made."""

import math
import sys

from capitol_plan import Piece
from capitol_yard import BAND, BARS, BASE, BRICK, CU, GLASS, IRON, LAMP, NEW, OLD, STEEL, TILE, Local, hang, plate, wall
from places_local import helix

C, AX = 53, 7                   # the shaft runs along z at x 53 and y 7
EAVE, FLOOR, DECK = 12, 6, 16   # top of the walls, the gallery, the roof between the glass slopes
CYLINDERS = ((21, 2.4, 22, 'waxed_copper_block', 90, 4), (26, 2.4, 25, 'waxed_exposed_copper', 205, 2), (31, 3.3, 28, 'waxed_weathered_copper', 335, 3))
LEGS = (23, 24, 28, 29)
BELT, STRAP = 'black_concrete', 'brown_wool'
WOOD = {'spruce_planks': 5, 'stripped_spruce_wood[axis=z]': 1}


def slope(x):
    """How high the roof is over x, None over the deck."""
    d = min(x - 46, 60 - x)
    return 13 + d if d < 4 else None


def shell(k):
    for x in range(45, 62):
        for z in range(18, 35):
            nave = 51 <= x <= 55
            k.set(x, 0, z, 'smooth_stone' if 52 <= x <= 54 else BAND if nave else 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
    for z in range(20, 31):
        k.set(51, 0, z, 'yellow_concrete' if z % 2 else 'black_concrete')
    wall(Local(k, 60, 19, 'east'), 16, EAVE, (('glass', 1, 3, 3, 9), ('way', 6, 8, 1, 3), ('glass', 6, 8, 8, 9), ('glass', 11, 13, 3, 9)), first=-1)
    wall(Local(k, 46, 33, 'west'), 16, EAVE, (('glass', 1, 3, 3, 9), ('glass', 6, 8, 3, 9), ('glass', 11, 13, 3, 9)), first=-1)
    wall(Local(k, 60, 33, 'south'), 15, EAVE, (('glass', 1, 3, 7, 9), ('blind', 1, 3, 2, 4, 'flat'), ('glass', 11, 13, 7, 9), ('blind', 11, 13, 2, 4, 'flat')), first=0)
    # The gallery meets the windows behind a plate of copper.
    for z in (20, 30):
        k.fill(60, FLOOR, z, 60, FLOOR, z + 2, NEW)
    # Both ends rise to the deck.
    for z, skin in ((19, 18), (33, 34)):
        for x in range(46, 61):
            top = slope(x) or DECK
            k.fill(x, EAVE + 1, z, x, top, z, BRICK)
            if skin == 34 and x not in (45, 61):
                k.fill(x, EAVE + 1, skin, x, top - 1, skin, BRICK)
    # Iron legs lean on the walls outside and go on over the roof as ribs.
    for z in LEGS:
        for x, out, way in ((44, 45, 'east'), (62, 61, 'west')):
            k.fill(x, 0, z, x, 1, z, BASE).fill(x, 2, z, x, 7, z, IRON).set(x, 8, z, 'polished_deepslate_stairs[facing=%s]' % way).fill(out, 2, z, out, EAVE, z, IRON)
            k.set(x, 4, z, 'waxed_copper_block')
    for x in range(46, 61):
        y = slope(x)
        if y is None:
            continue
        way = 'east' if x < C else 'west'
        for z in range(18, 35):
            end = z in (18, 34)
            if end or z in LEGS or z in (19, 33):
                k.set(x, y, z, (CU if end or z in (19, 33) else 'polished_deepslate') + '_stairs[facing=%s]' % way)
                if z in LEGS and x not in (46, 60):
                    k.set(x, y - 1, z, IRON)
                if end:
                    k.set(x, y - 1, z, CU + '_stairs[facing=%s,half=top]' % ('west' if way == 'east' else 'east')) if x not in (46, 60) else k.set(x, y - 1, z, CU)
            else:
                k.set(x, y, z, GLASS)
                if x not in (46, 60):
                    k.set(x, y - 1, z, GLASS)
    for x in range(50, 57):
        k.fill(x, DECK, 18, x, DECK, 34, TILE if 50 < x < 56 else IRON).set(x, DECK, 18, CU).set(x, DECK, 34, CU)
    for x in (50, 56):
        k.fill(x, DECK - 1, 20, x, DECK - 1, 32, IRON)


def flywheel(k):
    """The wheel is seventeen blocks across and half as deep in the ground as its hub is high. Light blue glass stands between its spokes."""
    for x in range(45, 62):
        for y in range(0, AX + 9):
            dx, dy = x - C, y - AX
            r = math.hypot(dx, dy)
            if r > 8.5:
                continue
            for z in (18, 19):
                k.set(x, y, z, 'air')
            if r > 6.9:
                bolt = abs((math.degrees(math.atan2(dy, dx)) + 15) % 30 - 15) < 3.6 and r > 7.7
                block = 'waxed_cut_copper' if r < 7.7 else 'waxed_copper_block' if bolt else IRON
                k.set(x, y, 17, block).set(x, y, 18, block).set(x, y, 19, BRICK if y > 1 else BASE)
                continue
            spoke = False
            for deg in (0, 60, 120, 180, 240, 300):
                ux, uy = math.cos(math.radians(deg)), math.sin(math.radians(deg))
                spoke |= dx * ux + dy * uy > 0 and abs(dx * uy - dy * ux) < 0.56
            if spoke or r < 1.6:
                k.set(x, y, 17, 'waxed_copper_block' if r < 1.6 else IRON).set(x, y, 18, IRON if r > 1.6 else 'waxed_copper_block')
            elif not (y <= 4 and abs(dx) < 3 and y > 0):
                k.set(x, y, 18, GLASS)
    k.set(C, AX, 17, 'iron_block')
    for x in range(C - 4, C + 5):
        k.set(x, 0, 17, IRON).set(x, 0, 18, 'iron_block' if abs(x - C) < 3 else IRON).set(x, 0, 19, BAND)
    for x in (45, 61):
        k.fill(x, 0, 17, x, 1, 17, BASE).set(x, 4, 17, 'polished_deepslate_stairs[facing=south,half=top]').set(x, 3, 17, LAMP)


def engine(k):
    """Cylinders, rods, cranks and the shaft between them."""
    k.fill(C, AX, 19, C, AX, 29, 'iron_block')
    for z in (24, 28):
        k.fill(51, FLOOR, z, 55, FLOOR, z, IRON).fill(C - 1, AX, z, C + 1, AX, z, 'waxed_copper_block').fill(C, AX + 1, z, C, AX + 1, z, CU)
        for x in (50, 56):
            k.fill(x, 1, z, x, DECK - 1, z, 'waxed_oxidized_copper').set(x, 4, z, 'waxed_copper_bulb[lit=true]').set(x, 9, z, 'waxed_copper_bulb[lit=true]').set(x, 1, z, 'chiseled_deepslate').set(x, FLOOR, z, 'chiseled_deepslate').set(x, DECK - 2, z, 'waxed_copper_block')
        for x in (51, 55):
            k.set(x, FLOOR - 1, z, LAMP)
    for z, r, top, body, turn, rod in CYLINDERS:
        for x in range(C - 4, C + 5):
            for w in range(z - 4, z + 5):
                d = math.hypot(x - C, w - z)
                if d <= r:
                    k.fill(x, 14, w, x, top, w, body)
                    k.set(x, top + 1, w, CU if d <= r - 0.8 else CU + '_slab')
                for y in (14, DECK + 1, (DECK + top) // 2 + 1, top):
                    if d <= (r if y == 14 else r + 0.8) and (d > r - 0.9 or y == 14) and not (y == DECK + 1 and x > 55 and r < 3):
                        k.set(x, y, w, CU if y == (DECK + top) // 2 + 1 else IRON if (x + w) % 2 else 'waxed_copper_block')
        # The rod that comes out at the top shows where the piston is.
        k.fill(C, top + 2, z, C, top + 1 + rod, z, 'iron_block').fill(C - 1, top + 2 + rod, z, C + 1, top + 2 + rod, z, STEEL).set(C, top + 3 + rod, z, 'waxed_oxidized_lightning_rod[facing=up]')
        # A valve chest on its west side.
        side = C - round(r + 0.6)
        k.fill(side, DECK + 1, z - 1, side, top - 1, z + 1, NEW).fill(side, DECK + 1, z, side, top - 1, z, 'waxed_chiseled_copper').fill(side, top, z - 1, side, top, z + 1, IRON)
        # Crank, connecting rod and crosshead.
        a = math.radians(turn)
        px, py = C + round(2 * math.cos(a)), AX + round(2 * math.sin(a))
        for w in (z - 1, z + 1):
            if w == 32:
                continue
            k.line((C, AX, w), (px, py, w), 'iron_block').set(C - round(math.cos(a)), AX - round(math.sin(a)), w, STEEL).set(C, AX, w, STEEL)
        k.set(C, AX, z, 'air')
        head = py + 4
        k.line((px, py, z), (C, head, z), 'iron_block').set(px, py, z, 'waxed_copper_block')
        k.fill(C - 1, head, z, C + 1, head, z, STEEL).fill(C, head + 1, z, C, 13, z, 'iron_block')
        for x in (C - 2, C + 2):
            k.fill(x, 10, z, x, 13, z, 'polished_deepslate_wall')
    # Steam goes from each to the next.
    k.pipe([(50, 20, 22), (50, 20, 25)], 'waxed_exposed_copper').pipe([(50, 23, 27), (50, 23, 30)], 'waxed_weathered_copper')
    # What is left of it goes down the back wall into the condenser.
    k.fill(52, 5, 35, 54, 17, 35, OLD).fill(C, 5, 35, C, 17, 35, 'waxed_weathered_copper')
    for y in (5, 9, 13, 17):
        k.fill(51, y, 35, 55, y, 35, IRON)
    k.fill(50, 0, 35, 56, 0, 35, BASE).fill(50, 1, 35, 56, 3, 35, IRON).fill(51, 2, 35, 55, 2, 35, 'waxed_weathered_copper_grate').fill(51, 4, 35, 55, 4, 35, CU)
    for x, way in ((50, 'east'), (56, 'west')):
        k.set(x, 4, 35, CU + '_stairs[facing=%s]' % way)


def line(k):
    """The west side from north to south: stamps that crush salvage, a belt, a press and arms that put the rigs together."""
    for y in (5, 9):
        for x in (47, 49):
            k.fill(x, y, 20, x, y, 24, 'stripped_spruce_wood[axis=z]')
    for z, low in zip(range(20, 24), (2, 4, 3, 5)):
        k.fill(48, low, z, 48, low + 1, z, 'iron_block').fill(48, low + 2, z, 48, low + 7, z, 'polished_basalt[axis=y]').set(48, low + 8, z, 'waxed_copper_block')
        k.set(48, 1, z, ('raw_copper_block', 'gravel', 'raw_iron_block', 'raw_copper_block')[z - 20]).set(49, 1, z, 'polished_deepslate_stairs[facing=west]').set(47, 1, z, IRON)
        k.set(47, 2, z, 'polished_deepslate_stairs[facing=west]').set(49, 7, z, 'waxed_copper_block' if z % 2 else IRON)
    k.fill(49, 7, 24, 49, 7, 24, IRON).fill(47, 1, 24, 47, 9, 24, IRON).set(49, 7, 23, 'iron_block')
    k.fill(50, 8, 23, C, 8, 23, STRAP).fill(50, 6, 23, C, 6, 23, STRAP).fill(49, 6, 23, 49, 8, 23, STRAP).set(49, 7, 23, 'iron_block').set(54, 7, 23, STRAP)
    # The belt and what lies on it.
    k.fill(48, 1, 24, 49, 1, 30, BELT).fill(50, 1, 25, 50, 1, 30, 'polished_deepslate_slab[type=bottom]').set(50, 1, 28, 'chiseled_deepslate')
    for z in range(25, 31):
        k.set(47, 1, z, IRON)
    for z, parts in ((25, ('heavy_weighted_pressure_plate',)), (26, ('waxed_copper_grate',)), (28, ('waxed_chiseled_copper',)), (29, ('waxed_copper_block',)), (30, ('waxed_copper_block', 'observer[facing=east]'))):
        for i, block in enumerate(parts):
            k.set(49, 2 + i, z, block)
    k.set(48, 2, 25, 'light_weighted_pressure_plate').set(48, 2, 27, 'waxed_copper_trapdoor[facing=east,half=bottom,open=false]').set(49, 2, 27, 'waxed_copper_trapdoor[facing=east,half=bottom,open=false]')
    k.fill(47, 2, 28, 47, 5, 28, IRON).fill(47, 6, 28, 49, 6, 28, IRON).fill(48, 5, 28, 49, 5, 28, 'waxed_copper_block').fill(48, 4, 28, 49, 4, 28, 'iron_block').set(48, 2, 28, IRON).set(48, 3, 28, 'iron_block')
    for z in (26, 30):
        k.fill(47, 2, z, 47, 3, z, 'waxed_copper_block').set(47, 4, z, IRON).set(48, 4, z, 'lightning_rod[facing=east]').set(49, 4, z, 'end_rod[facing=down]' if z == 26 else 'air')
    k.set(48, 3, 30, 'lightning_rod[facing=east]').set(48, 4, 30, 'air').set(47, 4, 30, 'waxed_copper_bulb[lit=true]')
    # One of each kind at its work, on a step along the end wall.
    k.fill(47, 1, 32, 56, 1, 32, BAND)
    for x, colour in zip((47, 49, 51, C, 55), ('gray', 'yellow', 'green', 'light_blue', 'red')):
        k.set(x, 6, 32, colour + '_wall_banner[facing=north]')
    for x, tool, work in ((47, 'grindstone[face=floor,facing=east]', 'iron_ore'), (49, 'waxed_copper_trapdoor[facing=south,half=bottom,open=false]', 'wheat[age=7]'), (51, 'stonecutter[facing=north]', 'oak_log[axis=y]'),
                          (C, 'tripwire_hook[facing=north]', 'water_cauldron[level=3]'), (55, 'lightning_rod[facing=up]', 'bone_block[axis=y]')):
        k.set(x, 2, 32, 'waxed_copper_block').set(x, 3, 32, 'observer[facing=north]')
        k.set(x + 1, 2, 32, work)
        if work.startswith('wheat'):
            k.set(x + 1, 1, 32, 'farmland[moisture=7]')
        if tool.startswith(('light', 'grind', 'stone', 'waxed')):
            k.set(x, 4, 32, tool)
    k.set(48, 3, 32, 'iron_ore').set(52, 3, 32, 'oak_log[axis=y]').set(56, 3, 32, 'target')
    k.station('skill_minion', C, 1, 30, 'north')


def gallery(k):
    """The gallery of the engine drivers on the east side, a winding stair up to it and a ladder out to the gangway on the roof."""
    k.fill(57, FLOOR, 20, 59, FLOOR, 32, WOOD).fill(58, FLOOR, 20, 58, FLOOR, 32, 'waxed_weathered_copper_grate').fill(56, FLOOR, 20, 56, FLOOR, 32, IRON)
    for z in range(20, 33):
        k.soft(56, FLOOR + 1, z, BARS)
    helix(k, 58, 31, 1, 1.5, 1, FLOOR + 1, 'waxed_exposed_cut_copper_slab', turn=0.5, per=4)
    k.fill(58, 1, 31, 58, FLOOR + 1, 31, 'waxed_oxidized_copper').set(58, FLOOR + 2, 31, 'waxed_oxidized_copper_lantern')
    k.set(58, FLOOR + 1, 30, 'air').set(56, FLOOR + 1, 32, BARS)
    k.set(56, FLOOR + 1, 23, 'air').ladder(56, 23, FLOOR + 1, DECK, 'north')
    k.set(56, FLOOR, 23, IRON)
    # The desk looks down on the cranks.
    for z in range(25, 28):
        k.set(56, FLOOR + 1, z, IRON).set(57, FLOOR + 1, z, 'polished_deepslate_stairs[facing=west]')
    k.set(56, FLOOR + 2, 25, 'lever[face=floor,facing=west]').set(56, FLOOR + 2, 26, 'comparator[facing=west,mode=subtract,powered=true]').set(56, FLOOR + 2, 27, 'lever[face=floor,facing=west,powered=true]')
    k.set(59, 7, 28, 'barrel[facing=up]').set(59, 8, 28, 'lantern').set(59, 7, 24, 'cartography_table').set(59, 7, 23, 'spruce_stairs[facing=east,half=top]').set(59, 8, 23, 'candle[candles=3,lit=true]')
    k.set(57, 7, 20, 'spruce_stairs[facing=west]').set(59, 7, 20, 'flower_pot')
    # Below it: salvage in bins, a bench and lockers beside the door.
    for z, stock in ((20, 'raw_iron_block'), (21, 'exposed_cut_copper'), (22, 'iron_bars')):
        k.set(59, 1, z, stock).set(58, 1, z, 'spruce_trapdoor[facing=west,half=bottom,open=true]')
    k.set(59, 2, 20, 'iron_trapdoor[facing=west,half=bottom,open=false]').set(59, 2, 21, 'waxed_copper_trapdoor[facing=west,half=bottom,open=false]').set(59, 1, 23, 'barrel[facing=up]').set(59, 1, 24, 'barrel[facing=west]').set(59, 2, 24, 'barrel[facing=up]')
    k.set(59, 1, 28, 'smithing_table').set(59, 1, 29, 'crafting_table').set(59, 2, 28, 'lantern').set(59, 3, 28, 'spruce_shelf[facing=west]').set(59, 3, 29, 'spruce_shelf[facing=west]')
    k.set(58, 5, 22, LAMP).set(58, 5, 26, LAMP)
    # Rails along the gangway.
    for z in range(19, 28):
        k.set(57, DECK + 1, z, BARS)
    k.set(56, DECK + 1, 18, BARS).set(57, DECK + 1, 18, BARS)
    # A canopy over the door to the yard.
    for z in range(25, 28):
        k.set(62, 6, z, CU + '_slab[type=bottom]').set(62, 5, z, CU + '_stairs[facing=west,half=top]')
    for z in (24, 28):
        k.set(62, 5, z, 'waxed_copper_bulb[lit=true]')


def signs(k):
    for x in (49, 57):
        plate(k, x, 3, 17, 'north', 'MACHINE HALL', 'Minions built', 'and upgraded')
    plate(k, 62, 3, 24, 'east', 'MACHINE HALL', 'Minions built', 'and upgraded')
    plate(k, 51, 3, 24, 'east', 'KEEP CLEAR', 'of the stamps')
    plate(k, 56, 3, 29, 'south', 'GALLERY', 'Engine desk', 'and roof walk')
    for x, name, does in ((48, 'MINING', 'brings ore'), (50, 'FARMING', 'brings crops'), (52, 'FORAGING', 'brings logs'), (54, 'FISHING', 'brings fish'), (56, 'COMBAT', 'brings bones')):
        plate(k, x, 4, 32, 'north', name, 'minion', does)
    k.marker('machine_hall.door', C, 1, 16, 'north')


def main():
    k = Piece('capitol_machine_hall')
    shell(k)
    flywheel(k)
    engine(k)
    line(k)
    gallery(k)
    for x, z in ((48, 26), (48, 31), (58, 23)):
        hang(k, x, 11, z, 30)
    signs(k)
    k.mark('flywheel_door', C, 1, 18).mark('drivers_gallery', 58, FLOOR + 1, 26).mark('gangway', 56, DECK + 1, 20)
    k.entrance(C, 1, 17).entrance(62, 1, 26)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
