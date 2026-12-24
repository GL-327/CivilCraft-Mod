"""The Workshop of the Works Yard. Three forges stand along its west wall, each under a chimney and a tooth of the roof of its own, and a steam hammer
as high as the chimneys stands over the way in with its head hanging in the ceiling."""

import math
import sys

from capitol_plan import Piece
from capitol_yard import BAND, BARS, BASE, BRICK, CU, IRON, LAMP, NEW, STEEL, TILE, Local, hang, plate, stack, tooth, wall

EAVE, LOFT = 12, 6
BAYS = (-35, -29, -23)          # where each tooth and each bay begins, six deep
C = 57                          # the middle of the hammer
WOOD = {'spruce_planks': 5, 'stripped_spruce_wood': 1}
DARK = 'stripped_dark_oak_wood'


def floor(k):
    for x in range(45, 62):
        for z in range(-35, -17):
            lane = -28 <= z <= -25
            hot = x <= 50 and not lane
            k.set(x, 0, z, TILE if hot else 'smooth_stone' if lane and z in (-27, -26) else BAND if lane else 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
    # The striking plate lies in the floor under the hammer, in a ring of warning paint.
    for x in range(52, 63):
        for z in range(-24, -16):
            d = max(abs(x - C), abs(z + 20))
            k.set(x, 0, z, STEEL if d == 0 else 'iron_block' if d == 1 else ('yellow_concrete' if (x + z) % 4 < 2 else 'black_concrete') if d == 2 else BAND)
    for x in range(51 - 1, 51 + 2):
        for z in range(-27, -24):
            k.set(x, 0, z, 'waxed_copper_block' if (x, z) == (51, -26) else IRON)


def walls(k):
    wall(Local(k, 61, -35, 'east'), 12, EAVE, (('glass', 1, 4, 3, 9), ('way', 7, 10, 1, 3), ('glass', 7, 10, 8, 9)), bands=(LOFT,))
    wall(Local(k, 45, -35, 'north'), 17, EAVE, (('blind', 0, 2, 3, 9), ('glass', 4, 6, 3, 9), ('glass', 8, 10, 3, 9), ('glass', 12, 14, 3, 9)), bands=(LOFT,), first=-1)
    k.fill(62, 0, -36, 62, 1, -36, BASE).fill(62, 2, -36, 62, EAVE, -36, BRICK)
    wall(Local(k, 45, -18, 'west'), 18, EAVE, (('way', 5, 6, 1, 3, 'flat'), ('glass', 5, 6, 7, 10), ('glass', 11, 12, 3, 10)), bands=(LOFT,), first=-1)
    wall(Local(k, 51, -18, 'south'), 7, EAVE, (('glass', 0, 2, 2, 9), ('blind', 4, 5, 3, 9)), bands=())
    wall(Local(k, 61, -24, 'south'), 10, EAVE, (('way', 3, 5, 1, 3), ('way', 3, 5, 7, 8)), skin=False)
    k.fill(52, 1, -23, 52, EAVE, -18, BRICK).fill(52, 0, -23, 52, 1, -18, BASE)
    # A plate of copper where the loft meets the tall window, a canopy over the door to the yard.
    k.fill(61, LOFT, -34, 61, LOFT, -31, NEW)
    for z in range(-29, -23):
        k.set(62, 6, z, CU + '_slab[type=bottom]').set(62, 5, z, CU + '_stairs[facing=west,half=top]' if z in (-29, -24) else 'waxed_copper_block' if z in (-27, -26) else BAND)


def roof(k):
    for z in BAYS:
        tooth(k, 45, 61 if z < -23 else 52, z, z + 5, EAVE + 1)
    for z in (-30, -29, -24):
        k.fill(46, EAVE, z, 60, EAVE, z, TILE)
    k.fill(46, EAVE, -23, 51, EAVE, -23, TILE)
    # A round vent in each end.
    for z in BAYS[:2]:
        k.fill(61, 14, z + 3, 61, 15, z + 4, 'waxed_weathered_copper_grate')


def forge(k, z0, top):
    """A raised hearth four wide with a copper hood that gathers into its chimney."""
    k.fill(45, 1, z0, 47, 1, z0 + 3, BRICK).fill(48, 1, z0, 48, 1, z0 + 3, IRON).fill(46, 1, z0 + 1, 47, 1, z0 + 2, 'magma_block')
    k.fill(45, 2, z0, 45, 4, z0 + 3, TILE)
    for z in (z0, z0 + 3):
        k.fill(46, 2, z, 47, 4, z, BRICK).fill(48, 2, z, 48, 4, z, 'polished_deepslate_wall')
    k.set(47, 2, z0 + 1, 'campfire[lit=true]').set(47, 2, z0 + 2, 'campfire[lit=true]').set(46, 2, z0 + 1, 'coal_block').set(46, 2, z0 + 2, 'shroomlight')
    k.fill(45, 5, z0, 47, 7, z0 + 3, NEW).fill(48, 5, z0, 48, 5, z0 + 3, 'waxed_copper_block').fill(48, 6, z0, 48, 6, z0 + 3, NEW + '_stairs[facing=west]')
    k.air(46, 5, z0 + 1, 47, 5, z0 + 2)
    stack(k, 45, z0, 47, z0 + 3, 7, top)
    k.fill(45, 7, z0, 46, 7, z0 + 3, NEW).fill(47, 7, z0, 47, 7, z0 + 3, NEW + '_stairs[facing=west]')
    # The breast outside, with a shoulder where it ends.
    k.fill(44, EAVE, z0, 44, EAVE, z0 + 3, 'brick_stairs[facing=east]')


def smithy(k):
    for z0, top in ((-34, 31), (-28, 28), (-22, 25)):
        forge(k, z0, top)
    # Bellows between the first two, tubs to quench in, anvils and stock.
    for z in (-30, -29):
        k.set(46, 1, z, 'brown_wool').set(47, 1, z, 'brown_wool').set(46, 2, z, 'spruce_slab[type=top]').set(47, 2, z, 'spruce_trapdoor[facing=west,half=bottom,open=false]').set(48, 1, z, 'spruce_stairs[facing=west]')
    k.set(46, 3, -30, 'lightning_rod[facing=up]')
    for x, z, block in ((50, -32, 'anvil[facing=north]'), (50, -20, 'anvil[facing=north]'), (50, -30, 'water_cauldron[level=3]'), (49, -23, 'water_cauldron[level=3]'), (51, -19, 'raw_iron_block'), (51, -20, 'raw_iron_block'),
                        (50, -19, 'barrel[facing=up]'), (49, -19, 'coal_block'), (49, -34, 'coal_block'), (49, -33, 'raw_iron_block')):
        k.set(x, 1, z, block)
    k.set(51, 2, -19, 'iron_block').set(49, 2, -19, 'coal_block').set(49, 2, -34, 'raw_copper_block')
    # The founder's own hammer hangs on the end wall, too big for anybody but the one outside.
    for y, row in zip(range(10, 2, -1), ('IIIII', 'SISIS', 'IIIII', '..W..', '..W..', '..W..', '..W..', '..C..')):
        for z, c in zip(range(-23, -18), row):
            if c != '.':
                k.set(51, y, z, {'I': 'iron_block', 'S': STEEL, 'W': 'stripped_spruce_log[axis=y]', 'C': 'waxed_copper_block'}[c])
    # The travelling crane with a hot billet in its tongs.
    for x in (48, 56):
        k.fill(x, 10, -34, x, 10, -25, IRON)
    for z in (-32, -30):
        k.fill(48, 11, z, 56, 11, z, CU)
    k.set(48, 11, -31, STEEL).set(56, 11, -31, STEEL)
    k.fill(52, 11, -32, 53, 11, -30, STEEL).fill(52, 6, -31, 52, 10, -31, 'iron_chain[axis=y]').set(52, 5, -31, STEEL)
    for z in (-32, -31, -30):
        k.set(52, 4, z, 'shroomlight' if z == -31 else 'magma_block')
    k.set(52, 5, -32, 'iron_trapdoor[facing=north,half=bottom,open=true]').set(52, 5, -30, 'iron_trapdoor[facing=south,half=bottom,open=true]')
    k.station('capitol_reforge_anvil', 51, 1, -26, 'east')


def loft(k):
    """The sharpening room, the tool wall and the pattern loft that lies over both."""
    k.fill(56, LOFT, -34, 60, LOFT, -25, WOOD).fill(56, LOFT, -34, 56, LOFT, -25, IRON)
    for z in (-29, -25):
        k.fill(56, 1, z, 56, 9, z, 'waxed_oxidized_copper').set(56, 1, z, 'chiseled_deepslate').set(56, LOFT, z, 'chiseled_deepslate').set(56, 9, z, 'waxed_copper_block')

    k.flight(50, 1, -34, 'east', 6, 2, 'deepslate_tile_stairs')
    for i in range(6):
        k.set(50 + i, 2 + i, -32, BARS)
        k.set(50 + i, 1 + i, -32, 'deepslate_tile_wall') if i else None
        for y in range(1, 1 + i):
            k.soft(50 + i, y, -32, 'spruce_fence' if y < i else TILE)
    for z in range(-32, -24):
        k.soft(56, LOFT + 1, z, BARS)
    k.set(54, 1, -34, 'barrel[facing=up]').set(55, 1, -34, 'barrel[facing=south]').set(55, 2, -34, 'barrel[facing=up]').set(55, 1, -33, 'composter')
    # The wheel turns in its trough behind the tall window.
    for y in range(1, 6):
        for z in range(-34, -29):
            r = math.hypot(y - 3, z + 32)
            if r <= 2.3:
                k.set(59, y, z, 'iron_block' if r < 0.5 else 'smooth_stone' if r > 1.6 else 'stone')
    k.set(58, 3, -32, 'polished_deepslate_wall').set(58, 2, -32, 'polished_deepslate_wall').set(58, 1, -32, 'water_cauldron[level=3]').set(58, 1, -31, 'water_cauldron[level=3]').set(58, 1, -33, IRON).set(60, 3, -32, 'iron_block')
    k.set(57, 1, -34, 'grindstone[face=floor,facing=south]').set(58, 1, -34, 'smithing_table').set(60, 1, -30, 'stonecutter[facing=west]')
    # A wall of tools with the workbench before it, straight across from the way in.
    k.fill(57, 1, -29, 60, 5, -29, DARK)
    for x, y, block in ((56, 1, 'smithing_table'), (57, 1, 'barrel[facing=south]'), (59, 1, 'fletching_table')):
        k.set(x, y, -28, block)
    tools = {(57, 5): 'grindstone[face=wall,facing=south]', (58, 5): 'spruce_shelf[facing=south]', (59, 5): 'grindstone[face=wall,facing=south]', (60, 5): 'iron_trapdoor[facing=south,half=bottom,open=true]',
             (57, 4): 'lightning_rod[facing=down]', (58, 4): 'tripwire_hook[facing=south]', (59, 4): 'lightning_rod[facing=down]', (60, 4): 'waxed_copper_trapdoor[facing=south,half=bottom,open=true]',
             (57, 3): 'tripwire_hook[facing=south]', (59, 3): 'iron_trapdoor[facing=south,half=bottom,open=true]', (59, 2): 'lever[face=wall,facing=south]', (57, 2): 'lantern'}
    for (x, y), block in tools.items():
        k.set(x, y, -28, block)
    for x in (57, 58, 60):
        k.set(x, 3 if x != 60 else 2, -30, 'spruce_shelf[facing=north]')
    k.station('workbench', 58, 1, -28, 'south')
    hang(k, 58, 5, -31, 6).set(58, 5, -26, LAMP)
    # Upstairs: the drawings, the patterns the castings are made from and the seat of whoever drives the crane.
    k.set(57, 7, -34, 'spruce_stairs[facing=north,half=top]').set(58, 7, -34, 'cartography_table').set(59, 7, -34, 'spruce_slab[type=top]').set(60, 7, -34, 'barrel[facing=up]').set(59, 8, -34, 'candle[candles=3,lit=true]')
    k.set(60, 7, -31, 'waxed_copper_block').set(60, 7, -30, 'smooth_stone').set(60, 8, -30, 'heavy_core').set(60, 8, -31, 'waxed_exposed_copper_golem_statue[facing=west,copper_golem_pose=star,waterlogged=false]')
    k.set(60, 7, -29, 'smithing_table').set(60, 8, -29, 'lantern')
    k.set(57, 7, -30, 'polished_deepslate_stairs[facing=west]').set(57, 8, -30, 'lever[face=floor,facing=west]').set(57, 7, -31, 'polished_deepslate_stairs[facing=west]').set(57, 8, -31, 'lever[face=floor,facing=west,powered=true]')
    k.set(58, 7, -30, 'spruce_stairs[facing=east]')
    hang(k, 58, 10, -28, 30)


def hammer(k):
    """The steam hammer: two frames of cast iron with a gap between them, the cylinder on top and the head hanging in the middle."""
    def leg(y):
        return range(3 if y <= 10 else 2 if y <= 12 else 1 if y == 13 else 0, (5 if y <= 4 else 4 if y <= 11 else 3) + 1)
    cells = {(s * d, y) for y in range(16) for d in leg(y) for s in (1, -1)}
    for dx, y in cells:
        edge = any((dx + a, y + b) not in cells and y + b > 0 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for z in (-23, -22, -18, -17):
            if z == -17 and not edge:
                continue
            k.set(C + dx, y, z, BASE if y == 0 else 'waxed_copper_block' if y % 5 == 3 and edge and z == -17 else IRON if edge else TILE)
        if y in (6, 11, 14, 15) and abs(dx) > (2 if y < 14 else -1):
            k.fill(C + dx, y, -21, C + dx, y, -19, IRON if y != 6 else 'waxed_weathered_copper_grate')
    for x in range(C - 4, C + 5):
        for z in range(-23, -16):
            rim = abs(x - C) == 4 or z in (-23, -17)
            k.set(x, 16, z, NEW + '_slab[type=bottom]' if rim else IRON)
    # The cylinder with its flanges, bolts and cover.
    for x in range(C - 4, C + 5):
        for z in range(-24, -16):
            r = math.hypot(x - C, z + 20)
            for y in (17, 21, 25):
                if 2.2 < r <= 3.3:
                    k.set(x, y, z, CU if y == 21 else IRON if (x + z) % 2 else 'waxed_copper_block')
            if r <= 2.5:
                k.fill(x, 17, z, x, 25, z, 'waxed_copper_block').set(x, 21, z, CU)
                k.set(x, 26, z, CU if r <= 1.6 else CU + '_slab')
    k.set(C, 27, -20, 'waxed_copper_block').set(C, 28, -20, 'campfire[lit=true,signal_fire=false]')
    # The steam chest on its front with the valve gear that comes down to the driver.
    k.fill(C - 1, 18, -17, C + 1, 24, -17, NEW).set(C, 24, -17, IRON).set(C, 18, -17, IRON).fill(C, 20, -17, C, 22, -17, 'waxed_chiseled_copper')
    # Steam comes over from the boiler flue.
    k.pipe([(C, 23, -23), (C, 23, -27), (C, 15, -27)], 'waxed_exposed_copper', joint='waxed_oxidized_cut_copper')
    # The head on its rod, held where it can be seen from below.
    k.fill(C - 1, 6, -21, C + 1, 10, -19, 'iron_block').fill(C - 1, 8, -21, C + 1, 8, -19, STEEL).fill(C, 11, -20, C, 16, -20, 'iron_block')
    # The platform round it, a step out of the loft.
    for x in range(C - 2, C + 3):
        for z in range(-23, -16):
            if max(abs(x - C), abs(z + 20)) > 1:
                k.set(x, LOFT, z, IRON if z == -17 else 'waxed_weathered_copper_grate')
        k.set(x, LOFT + 1, -17, BARS)
    for x in (C - 4, C + 4):
        k.fill(x, LOFT + 1, -21, x, LOFT + 1, -19, BARS)
    for x in (C - 2, C + 2):
        k.set(x, LOFT - 1, -18, LAMP).set(x, LOFT - 1, -22, LAMP)


def signs(k):
    k.sign(C - 2, 3, -17, 'dark_oak_wall_hanging_sign[facing=south]', 'WORKSHOP', 'Craft', 'reforge', 'repair')
    plate(k, C + 2, 3, -23, 'south', 'WORKSHOP', 'Craft, reforge', 'and repair')
    plate(k, C - 2, 3, -23, 'south', 'MIND THE', 'HAMMER')
    plate(k, 62, 3, -29, 'east', 'WORKSHOP', 'Workbench and', 'reforge anvil')
    plate(k, 44, 3, -25, 'west', 'WORKSHOP', 'Workbench and', 'reforge anvil')
    plate(k, 55, 3, -29, 'west', 'SHARPENING', 'Wheel, stones', 'and saws')
    plate(k, 59, 8, -25, 'north', 'HAMMER DECK', 'Look down', 'and hold on')
    k.marker('workshop.door', C, 1, -16, 'south')


def main():
    k = Piece('capitol_workshop')
    floor(k)
    walls(k)
    roof(k)
    smithy(k)
    loft(k)
    hammer(k)
    for x, y, z in ((52, 8, -26), (50, 8, -21), (52, 8, -34)):
        hang(k, x, y, z, 30)
    signs(k)
    k.mark('lane_west', 45, 1, -24).mark('lane_east', 61, 1, -26).mark('lane_south_door', C, 1, -24).mark('hammer', C, LOFT + 1, -18)
    k.entrance(44, 1, -24).entrance(62, 1, -26).entrance(C, 1, -17)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
