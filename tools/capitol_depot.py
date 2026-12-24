"""The Depot of the Works Yard: a goods shed in the shape of a covered wagon. The tailboard is let down as the way in, the hold lies between wheels as high as a house and
smaller wagons are loaded in the shade under it. Llama stalls and a weigh bridge stand on its south side."""

import math
import sys

from capitol_plan import Piece
from capitol_yard import BAND, BARS, BASE, BRICK, CU, IRON, LAMP, NEW, OLD, STEEL, TILE, hang, plate
from joinery import cart

W, E, Z = 83, 98, 21.5          # both ends of the body and its middle line
FLOOR = 5
HOOPS = (83, 85, 96, 98)
OAK, PLANK = 'stripped_dark_oak_wood', {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1}
GOODS = ('barrel[facing=up]', 'barrel[facing=south]', 'spruce_planks', 'hay_block[axis=y]', 'dried_kelp_block', 'composter', 'pumpkin', 'melon', 'decorated_pot', 'cyan_wool', 'red_wool', 'honeycomb_block', 'stripped_oak_log[axis=x]')
LLAMA = ('##......',
         '###.....',
         '.##.....',
         '.#######',
         '.#######',
         '.#.#.#.#',
         '.#.#.#.#')


def boards(x):
    """The top of the boards at x: a wagon like this one hangs a little in the middle."""
    return 8 + 2 * ((x - 90.5) / 7.5) ** 2


def body(k):
    for x in range(W, E + 1):
        top = round(boards(x))
        for z in (16, 27):
            for y in range(FLOOR - 1, top + 1):
                strap = x in HOOPS or x in (89, 92)
                k.set(x, y, z, CU if y == top else OAK + '[axis=x]' if y == FLOOR - 1 else IRON if strap else BRICK)
            out = z - 1 if z == 16 else z + 1
            if x in HOOPS or x in (89, 92):
                k.set(x, top, out, 'waxed_copper_block').set(x, top - 1, out, 'polished_deepslate_stairs[facing=%s,half=top]' % ('south' if z == 16 else 'north'))
            else:
                k.set(x, top, out, CU + '_slab')
        k.fill(x, FLOOR, 17, x, FLOOR, 26, PLANK)
        if x % 4 == 3:
            k.fill(x, FLOOR - 1, 17, x, FLOOR - 1, 26, OAK + '[axis=z]')
    # Windows between the straps let light in under the canvas.
    for x in (87, 88, 90, 91, 93, 94):
        for z in (16, 27):
            k.set(x, 7, z, 'glass')
    k.fill(E, FLOOR, 17, E, 10, 26, BRICK).fill(E, 10, 16, E, 10, 27, CU)
    # Brick piers behind the wheels carry it.
    for x in (85, 96):
        for z in (17, 25):
            k.fill(x - 1, 0, z, x + 1, 1, z + 1, BASE).fill(x - 1, 2, z, x + 1, FLOOR - 1, z + 1, BRICK).fill(x, 2, z, x, 3, z + 1, IRON)


def canvas(k):
    def section(x, y, z):
        base = boards(x) - 0.4
        high = 8.6 + 1.3 * ((x - 90.5) / 7.5) ** 2
        if y < base:
            return False
        lean = max(W - x, x - E, 0)
        return (y - base) / high >= lean * 0.36 and (abs(z - Z) / 6.1) ** 2.6 + ((y - base) / high) ** 2.6 <= 1
    reach = range(W - 2, E + 3)
    full = {(x, y, z) for x in reach for y in range(7, 22) for z in range(14, 30) if section(x, y, z)}
    for x, y, z in full:
        rim = any((x, y + b, z + c) not in full for b, c in ((1, 0), (0, 1), (0, -1)))
        side = any((x + a, y, z) not in full and y > boards(x + a) + 1 for a in (-1, 1)) and W < x < E
        if not rim and not side:
            continue
        fold = 'light_gray_wool' if (x - W) % 3 == 2 and W < x < E and x not in (90, 91) and y > 15 else 'white_wool'
        ridge = abs(z - Z) < 2 and W < x < E and (x, y + 1, z) not in full
        k.soft(x, y, z, 'white_concrete' if not W <= x <= E else 'white_stained_glass' if ridge else fold)
        if (x, y + 1, z) not in full and section(x, y + 0.5, z) and not ridge:
            k.soft(x, y + 1, z, 'white_wool_slab')
    # Copper hoops outside, wooden bows inside.
    for x in HOOPS + (90, 91):
        cut = {(y, z) for a, y, z in full if a == x}
        for y, z in cut:
            for b, c in ((1, 0), (0, 1), (0, -1)):
                if (y + b, z + c) not in cut and x in HOOPS:
                    k.set(x, y + b, z + c, CU)
            if (y + 1, z) in cut and (y, z + 1) in cut and (y, z - 1) in cut and ((y + 2, z) not in cut or (y, z + 2) not in cut or (y, z - 2) not in cut):
                k.set(x, y, z, OAK)
    # The sign of the trade on the side to the avenue.
    for row, line in enumerate(LLAMA):
        for i, c in enumerate(line):
            y = 15 - row
            ink = 'orange_wool' if 3 <= i <= 5 and row in (3, 4) else 'cyan_wool'
            for z in range(14, 21) if c == '#' else ():
                if (94 - i, y, z) in full:
                    k.set(94 - i, y, z, ink)
                    break
                if not k.empty(94 - i, y, z):
                    k.set(94 - i, y, z, ink + '_slab')
    # The front is drawn together round a window.
    for y in range(10, 21):
        for z in range(16, 28):
            if (E, y, z) in full and k.empty(E, y, z):
                r = math.hypot(y - 13.5, z - Z)
                k.set(E, y, z, 'light_blue_stained_glass' if r < 2 else CU if r < 3 else 'white_wool' if (y + z) % 3 else 'light_gray_wool')


def wheel(k, cx, r, z0, z1, hub):
    """Tyre of iron, red felloes, eight spokes of oak and a copper hub that stands out."""
    for x in range(cx - r - 1, cx + r + 2):
        for y in range(0, 2 * r + 2):
            dx, dy = x - cx, y - r
            d = math.hypot(dx, dy)
            if d > r + 0.45:
                continue
            turn = math.degrees(math.atan2(dy, dx)) % 45
            spoke = min(turn, 45 - turn) * math.radians(1) * d < 0.5
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if d > r - 0.6:
                    k.set(x, y, z, IRON if z == hub else TILE)
                elif d > r - 1.5 and z == hub and r > 3:
                    k.set(x, y, z, 'red_terracotta')
                elif d < 1.2:
                    k.set(x, y, z, 'waxed_copper_block' if d > 0.5 else 'iron_block')
                elif spoke and z == hub:
                    k.set(x, y, z, OAK if r > 3 else 'red_terracotta')


def ways_in(k):
    """The tailboard with its chains, and the seat of the driver at the other end."""
    k.flight(78, 1, 18, 'east', 5, 8, 'spruce_stairs')
    for x in range(78, 83):
        y = x - 77
        for z in (17, 26):
            k.fill(x, 0, z, x, 1, z, BASE).fill(x, 1 if x > 78 else 0, z, x, y, z, IRON if x in (78, 82) else 'stripped_spruce_wood').set(x, y + 1, z, BARS)
        k.fill(x, 0, 18, x, 0, 25, BASE)
        if y > 1:
            k.fill(x, 1, 18, x, y - 1, 18, BRICK).fill(x, 1, 25, x, y - 1, 25, BRICK)
    for z in (17, 26):
        k.fill(79, 0, z, 79, 1, z, BASE).fill(79, 2, z, 79, 3, z, IRON).set(79, 4, z, 'waxed_copper_block').set(79, 5, z, 'waxed_oxidized_copper_lantern')
        k.fill(82, 6, z, 82, 13, z, 'iron_chain[axis=y]')
    # Out through a door beside the window to the bench.
    k.fill(E, 6, 24, E, 8, 25, 'air').fill(E, 9, 24, E, 9, 25, 'waxed_copper_block')
    k.fill(99, FLOOR, 17, 100, FLOOR, 26, OAK + '[axis=z]').fill(99, FLOOR - 1, 18, 99, FLOOR - 1, 25, 'dark_oak_stairs[facing=west,half=top]')
    for z in range(17, 27):
        k.set(100, 6, z, BARS)
    for z in range(19, 23):
        k.set(99, 6, z, 'red_wool_stairs[facing=west]')
    for z in (17, 26):
        k.fill(99, 6, z, 99, 8, z, OAK).set(99, 9, z, 'waxed_oxidized_copper_lantern')
    # The pole the team would pull on lies with its end on the ground.
    k.fill(96, 3, 21, 98, 3, 21, OAK + '[axis=x]').set(99, 3, 21, 'dark_oak_stairs[facing=west]').set(99, 2, 21, 'dark_oak_stairs[facing=east,half=top]').set(100, 2, 21, 'dark_oak_stairs[facing=west]').set(100, 1, 21, 'waxed_copper_block')


def hold(k):
    """Racks of goods along both sides, a hatch with a hoist in the middle and the caravan factor at the end."""
    for z, way in ((17, 'south'), (26, 'north')):
        for x in range(84, 98):
            if z == 26 and x > 94 or x in (90, 91):
                continue
            for y in (6, 7, 9):
                if y == 7 and x in (87, 88, 93, 94) or y == 9 and k.get(x, 9, z):
                    continue
                k.set(x, y, z, k.rng.choice(GOODS))
            k.soft(x, 8, z, 'spruce_slab[type=top]')
    for x, z, h in ((84, 19, 3), (85, 19, 1), (84, 24, 2), (85, 24, 1), (86, 25, 1), (93, 18, 1), (93, 25, 2)):
        for y in range(6, 6 + h):
            k.set(x, y, z, k.rng.choice(GOODS))
    k.air(88, FLOOR - 1, 20, 90, FLOOR, 22)
    for x in range(87, 92):
        for z in range(19, 24):
            if x in (87, 91) or z in (19, 23):
                k.set(x, FLOOR, z, OAK + '[axis=x]')
                k.set(x, 6, z, BARS)
    k.set(91, 6, 21, 'air').ladder(90, 21, 1, FLOOR, 'west', OAK)
    # The hoist runs under the ridge.
    k.fill(86, 14, 21, 95, 14, 21, IRON).fill(89, 13, 21, 89, 13, 22, STEEL).fill(89, 5, 21, 89, 12, 21, 'iron_chain[axis=y]').set(89, 4, 21, 'barrel[facing=up]').set(89, 5, 21, 'iron_bars')
    k.station('caravan_factor', 95, 6, 21, 'west')
    for z, things in ((19, 'heavy_core'), (23, 'candle[candles=3,lit=true]')):
        k.set(95, 6, z, 'dark_oak_stairs[facing=%s,half=top]' % ('south' if z == 23 else 'north')).set(95, 7, z, things)
    k.set(97, 6, 21, 'cartography_table').set(97, 6, 20, 'spruce_shelf[facing=west]').set(97, 6, 22, 'lectern[facing=west]').set(97, 6, 19, 'barrel[facing=west]').set(97, 7, 19, 'lantern')
    for z in (20, 22):
        k.set(97, 9, z, 'cyan_wall_banner[facing=west]')
    for x, z in ((85, 20), (85, 23), (92, 19), (92, 24), (96, 23)):
        hang(k, x, 11, z, 30)


def below(k):
    """The loading bay between the wheels."""
    for x in range(83, 101):
        for z in range(16, 28):
            k.soft(x, 0, z, 'cobbled_deepslate' if (x * 3 + z * 5) % 7 == 0 else 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
    for x in range(78, 83):
        for z in (14, 15, 16, 27):
            k.soft(x, 0, z, BAND)
    cart(k, 90, 1, 20, 'east', 'spruce', ())
    k.set(88, 2, 20, 'hay_block[axis=x]').set(88, 2, 21, 'barrel[facing=up]')
    cart(k, 97, 1, 23, 'east', 'dark_oak', ('hay_block[axis=x]', 'pumpkin', 'cyan_wool'))
    for x, y, z in ((84, 1, 20), (84, 1, 21), (84, 2, 20), (84, 1, 22), (91, 1, 26), (92, 1, 26), (91, 2, 26), (93, 1, 17)):
        k.set(x, y, z, k.rng.choice(GOODS[:6]))
    for x, z in ((87, 18), (92, 18), (87, 25), (92, 24)):
        k.set(x, 3, z, LAMP).soft(x, 4, z, OAK)


def yard(k):
    """South of the wagon: four stalls under a striped awning, a trough and the weigh bridge with its dial."""
    for x in range(78, 98):
        for z in range(28, 37):
            if math.hypot(x - 70, z) <= 45.4:
                k.soft(x, 0, z, 'coarse_dirt' if z > 32 and x > 85 else BAND if z in (28, 32) else 'packed_mud' if (x + 2 * z) % 5 else 'coarse_dirt')
    for i in range(5):
        x = 86 + i * 3 - (i > 3)
        k.fill(x, 1, 33, x, 3, 33, OAK).fill(x, 1, 34, x, 1, 35, 'spruce_fence').fill(x, 1, 35 if x > 96 else 36, x, 3, 35 if x > 96 else 36, OAK)
    for x in range(86, 98):
        last = 35 if x > 96 else 36
        kind = 'cyan_wool' if (x - 86) % 4 < 2 else 'white_wool'
        k.set(x, 4, 33, kind + '_stairs[facing=south]').set(x, 4, last, kind).set(x, 5, 34, kind + '_slab').set(x, 5, 35, kind + '_slab').fill(x, 4, 34, x, 4, last - 1, kind)
        k.fill(x, 1, last, x, 2, last, 'spruce_planks').set(x, 3, last, 'spruce_fence') if (x - 86) % 3 else None
        k.set(x, 3, 33, 'spruce_trapdoor[facing=north,half=top,open=true]') if (x - 86) % 3 else None
    for x, colour, thing in ((87, 'red', 'hay_block[axis=x]'), (90, 'cyan', 'hay_block[axis=y]'), (93, 'yellow', 'hay_block[axis=x]')):
        k.set(x, 1, 35, thing).set(x, 2, 35, colour + '_carpet').set(x + 1, 1, 35, 'water_cauldron[level=3]').set(x, 3, 34, LAMP)
    k.set(95, 1, 34, 'hay_block[axis=y]').set(95, 2, 34, 'white_carpet')
    for x in range(91, 95):
        k.set(x, 1, 30, 'water_cauldron[level=3]')
    # A llama of wood and wool for learning how to tie a load.
    for x in (87, 89):
        k.set(x, 1, 31, 'birch_fence').set(x, 2, 31, 'white_wool')
    k.set(88, 2, 31, 'white_wool').set(88, 3, 31, 'cyan_carpet').set(89, 3, 31, 'barrel[facing=up]').set(90, 2, 31, 'white_wool_stairs[facing=west]').set(87, 3, 31, 'white_wool').set(86, 4, 31, 'white_wool').set(87, 4, 31, 'white_wool').set(87, 5, 31, 'white_wool_slab')
    # The weigh bridge: a plate in the ground, a beam and a dial everybody can read.
    k.fill(79, 0, 29, 84, 0, 33, IRON).fill(80, 0, 30, 83, 0, 32, 'iron_block')
    k.fill(79, 0, 35, 83, 1, 36, BASE).fill(79, 2, 35, 83, 3, 36, BRICK).fill(80, 1, 35, 82, 3, 35, 'air').fill(80, 1, 36, 82, 3, 36, 'deepslate_bricks')
    k.set(80, 1, 35, 'anvil[facing=east]').set(82, 1, 35, 'heavy_core').set(82, 3, 35, 'iron_chain[axis=y]').set(82, 2, 35, 'iron_chain[axis=y]').set(81, 1, 35, 'lantern')
    for x in range(78, 85):
        for y in range(4, 11):
            r = math.hypot(x - 81, y - 7)
            if r <= 3.3:
                k.set(x, y, 36, BRICK if r > 2.4 else IRON if x == 81 or y == 7 else 'waxed_weathered_copper_grate')
                if r > 2.4:
                    k.set(x, y, 35, NEW)
                else:
                    k.set(x, y, 35, 'white_concrete')
    for dx, dy in ((0, 3), (3, 0), (-3, 0)):
        k.set(81 + dx, 7 + dy, 35, 'waxed_copper_block')
    k.set(81, 7, 35, 'iron_block').set(80, 8, 35, 'red_concrete').set(79, 9, 35, 'red_concrete').fill(80, 5, 35, 82, 5, 35, 'light_gray_concrete').set(81, 11, 36, CU).set(81, 11, 35, CU + '_slab')


def main():
    k = Piece('capitol_depot')
    body(k)
    canvas(k)
    for z0, z1, hub in ((15, 14, 14), (28, 29, 29)):
        wheel(k, 85, 4, z0, z1, hub)
        wheel(k, 96, 3, z0, z1, hub)
    ways_in(k)
    hold(k)
    below(k)
    yard(k)
    plate(k, 78, 3, 17, 'west', 'DEPOT', 'Caravans and', 'trade goods')
    plate(k, 78, 3, 26, 'west', 'DEPOT', 'Caravans and', 'trade goods')
    plate(k, 97, 8, 23, 'west', "DRIVER'S SEAT", 'Mind the step')
    plate(k, 86, 3, 32, 'north', 'LLAMA STALLS', 'Feed, water', 'and rest')
    plate(k, 83, 3, 34, 'north', 'WEIGH BRIDGE', 'Drive on', 'and stand still')
    plate(k, 88, 3, 17, 'south', 'LOADING BAY', 'Hatch overhead', wall=OAK)
    k.marker('depot.door', 77, 1, 21, 'west')
    k.mark('loading_bay', 91, 1, 23).mark('drivers_seat', 99, 6, 24).mark('weigh_bridge', 81, 1, 31)
    k.entrance(78, 1, 21).entrance(100, 1, 24).entrance(91, 1, 14)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
