"""The places of Saltglass: a post that lost its signal and went on listening. Everything here is an ear of some kind."""

import math

from craft import Craft
from places_solids import at, bowl, lights, ring_cells, ring_set, tube

YARD = {'cc:salt_crust': 6, 'cc:rock_salt': 2, 'calcite': 1, 'cc:dune_glass': 1}
WALL = {'quartz_bricks': 6, 'polished_calcite_bricks': 3, 'smooth_quartz': 1, 'calcite': 1}
FOOT = {'cc:rock_salt': 4, 'calcite': 2, 'polished_calcite_bricks': 1}
PILLAR = 'quartz_pillar[axis=y]'
BRASS = {'waxed_exposed_cut_copper': 5, 'waxed_exposed_copper': 2, 'waxed_cut_copper': 1}
GREEN = {'waxed_oxidized_cut_copper': 4, 'waxed_oxidized_copper': 2, 'waxed_weathered_cut_copper': 1}
WOOD = {'dark_oak_planks': 6, 'stripped_dark_oak_log[axis=x]': 1}
BLUE = {'light_blue_stained_glass': 4, 'glass': 1}
PIPE = {'cc:spire_glass': 7, 'light_blue_stained_glass': 1}
TAPE = {'brown_concrete': 4, 'black_concrete': 1}
LAMP = 'waxed_copper_bulb[lit=true]'
HANG = 'lantern[hanging=true]'


def dish_hut(c):
    k = Craft(c.build('saltglass_dish_hut', (56, 49, 54), 'Dish 3 and the hut it stands on: they pointed it at the usual place and nothing answered, so they kept listening in case it was shy, and the last one moved his chair up to the receiver to be closer'))
    cx, cz = 24, 26
    k.ground(YARD, edge=7)
    k.path([(24, 53), (24, 44), (24, 36)], 3, {'smooth_quartz': 2, 'calcite': 3, 'cc:rock_salt': 1})
    k.path([(26, 40), (36, 38), (42, 32)], 2, {'smooth_quartz': 1, 'calcite': 3, 'cc:rock_salt': 1})
    # The hut: a drum of two floors that carries the turntable.
    k.disc(cx, 0, cz, 12, FOOT)
    k.disc(cx, 1, cz, 11, FOOT, inner=11).disc(cx, 2, cz, 11, 'smooth_quartz_slab[type=bottom]', inner=11)
    k.disc(cx, 6, cz, 11, 'smooth_quartz_slab[type=top]', inner=11).disc(cx, 11, cz, 11, 'quartz_bricks', inner=11)
    k.drum(cx, 1, 12, cz, 10, WALL, piers=12, pier=PILLAR)
    k.disc(cx, 0, cz, 9, {'calcite': 3, 'smooth_quartz': 2}).disc(cx, 6, cz, 9, WOOD).disc(cx, 6, cz, 9, 'stripped_dark_oak_log[axis=y]', inner=9)
    k.disc(cx, 12, cz, 11, {'smooth_quartz': 4, 'calcite': 2}).disc(cx, 13, cz, 11, 'waxed_oxidized_copper_bars', inner=11)
    lights(k, cx, cz, 10, 2, 4, 12, 'light_blue_stained_glass', skip=(3,))
    lights(k, cx, cz, 10, 8, 10, 12, 'light_blue_stained_glass', width=3.4)
    # The way in, under a porch.
    k.air(23, 1, 35, 24, 3, 38).fill(22, 1, 37, 22, 4, 37, PILLAR).fill(25, 1, 37, 25, 4, 37, PILLAR).fill(22, 1, 36, 22, 4, 36, WALL).fill(25, 1, 36, 25, 4, 36, WALL)
    k.fill(21, 5, 36, 26, 5, 39, 'waxed_oxidized_cut_copper_slab[type=bottom]').fill(22, 4, 37, 25, 4, 38, 'waxed_oxidized_cut_copper_slab[type=top]').door(24, 1, 36, 'south', 'dark_oak_door', double=True, opened=True)
    k.fill(22, 1, 38, 22, 3, 38, PILLAR).fill(25, 1, 38, 25, 3, 38, PILLAR).set(23, 4, 38, 'waxed_oxidized_cut_copper').set(23, 3, 38, HANG)
    # Down here they lived. The table is laid for four and there are three cups.
    k.flight(16, 1, 29, 'north', 6, 2, 'dark_oak_stairs', under=None)
    k.rail([(18, 29), (18, 24)], 7, 'dark_oak_fence').set(17, 7, 30, 'dark_oak_fence').set(16, 7, 30, 'dark_oak_fence').rail([(18, 28), (18, 26)], 1, 'dark_oak_fence')
    k.rug(21, 25, 27, 30, 1, 'light_blue', 'brown').table(22, 1, 27, 5, 2, 'dark_oak', chairs='dark_oak_stairs')
    for x, z in ((22, 27), (24, 28), (26, 27)):
        k.set(x, 2, z, 'flower_pot')
    k.set(25, 2, 28, 'candle[candles=3,lit=true]').set(23, 2, 27, 'cake[bites=2]')
    k.bed(20, 1, 20, 'north', 'gray').bed(22, 1, 19, 'north', 'gray').bed(26, 1, 19, 'north', 'gray').bed(28, 1, 20, 'north', 'light_blue')
    k.set(21, 1, 18, 'barrel[facing=up]').set(21, 2, 18, 'candle[candles=1,lit=true]').set(27, 1, 18, 'barrel[facing=up]').set(27, 2, 18, 'potted_dead_bush').set(24, 1, 18, 'dark_oak_shelf[facing=south]')
    k.stove(32, 1, 24, 'west', pipe=4).set(32, 1, 25, 'water_cauldron[level=3]').set(32, 1, 26, 'crafting_table').set(31, 1, 29, 'barrel[facing=west]').set(31, 1, 30, 'barrel[facing=up]').set(31, 2, 30, 'decorated_pot')
    k.shelves(18, 1, 32, 'north', 1, 3).set(29, 1, 32, 'dark_oak_shelf[facing=north]').stand(30, 1, 22, yaw=90, look='pipeglass')
    k.chandelier(24, 5, 27, drop=1, r=1).set(19, 5, 23, HANG).set(29, 5, 23, HANG)
    # Up here they listened. The desk follows the windows and four of its six chairs are pushed in.
    k.flight(31, 7, 21, 'south', 6, 2, 'smooth_quartz_stairs')
    k.rail([(29, 21), (29, 26)], 13, 'waxed_oxidized_copper_bars').rail([(29, 20), (32, 20)], 13, 'waxed_oxidized_copper_bars').rail([(29, 22), (29, 24)], 7, 'dark_oak_fence')
    k.console(20, 7, 31, 'north', 8, body='smooth_quartz', face='dark_oak_stairs', screens=('light_blue_stained_glass', 'sculk_sensor', LAMP, 'black_stained_glass', 'note_block'))
    for x in (20, 22, 25, 27):
        k.chair(x, 7, 29, 'south', 'dark_oak_stairs')
    for x in (20, 22, 26, 28):
        k.fill(x, 7, 18, x, 8, 18, 'black_concrete').set(x, 9, 18, 'brown_concrete').set(x, 8, 18, 'target' if x == 26 else 'loom[facing=south]')
    k.fill(23, 7, 17, 25, 9, 17, 'bookshelf').set(24, 8, 17, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_3_occupied=true,slot_5_occupied=true]').set(24, 7, 18, 'jukebox[has_record=true]')
    k.table(22, 7, 23, 4, 2, 'dark_oak').set(23, 8, 23, 'candle[candles=2,lit=true]').set(25, 8, 24, 'daylight_detector').set(24, 7, 22, 'dark_oak_stairs[facing=north]')
    k.note(18, 7, 31, 'Log, Dish 3', 'Day 1. Pointed at the usual place. Nothing in it.\n\nDay 40. Still nothing. The nothing has a shape now.',
           'Day 41. Moved the dish one degree. The nothing moved with it.\n\nDay 90. We stopped moving the dish. We started asking it things.',
           'Day 140. Three of us at supper. We lay four places. It would be rude not to.', facing='north')
    k.set(21, 11, 25, HANG).set(27, 11, 25, HANG).set(24, 11, 29, HANG).rug(20, 26, 28, 27, 7, 'brown')
    k.loot(30, 7, 29, 'west', kind='barrel')
    # The turntable, the fork that holds the dish and the wheel that tips it.
    k.disc(cx, 13, cz - 2, 5, 'waxed_weathered_cut_copper').disc(cx, 14, cz - 2, 4.4, {'quartz_bricks': 3, 'smooth_quartz': 1})
    for x in (cx - 5, cx - 4, cx + 4, cx + 5):
        k.fill(x, 13, 21, x, 18, 27, GREEN).fill(x, 19, 22, x, 22, 26, GREEN).fill(x, 23, 23, x, 25, 25, GREEN)
        k.fill(x, 15, 23, x, 16, 25, 'air' if abs(x - cx) == 5 else 'waxed_oxidized_copper_grate')
    hub = (24, 23, 24)
    for x in (cx - 6, cx + 6):
        k.wheel(x, 23, 24, 2, 'x', 'waxed_exposed_cut_copper', 'waxed_exposed_copper', 'waxed_copper_block')
    k.line((cx - 6, 23, 24), (cx + 6, 23, 24), 'waxed_copper_block')
    n = (0, 0.743, 0.669)
    v = at(hub, (3, n))
    k.ball(*at(hub, (0.5, n)), 3, GREEN)
    for i in range(80):
        a = math.radians(95 + i * 2.2)
        y, z = 23 + math.sin(a) * -8, 24 - abs(math.cos(a)) * 8 if i < 40 else 24 + math.cos(a) * 8
        k.soft(24, y, z, 'waxed_exposed_cut_copper')
        if i % 6 == 0:
            k.soft(24, 23 + math.sin(a) * -9, 24 + math.cos(a) * 9, 'waxed_exposed_copper')
    k.line((24, 21, 22), (24, 17, 16), GREEN, 1).fill(21, 15, 13, 27, 18, 16, 'black_concrete').fill(21, 16, 12, 27, 17, 12, 'waxed_oxidized_cut_copper')

    def face(d, a):
        if d > 15.3:
            return 'waxed_oxidized_cut_copper'
        sector = int((a + math.pi) / math.tau * 24)
        if (sector, int(d / 5)) in ((3, 2), (17, 1), (18, 2), (9, 2)):
            return None
        if d < 1.2:
            return 'waxed_copper_block'
        if any(abs(d - g) < 0.5 for g in (5, 10)):
            return 'light_gray_concrete'
        return 'smooth_quartz' if (sector + int(d / 5)) % 2 else 'white_concrete'
    n, u, w = bowl(k, v, n, 16, 12, face, ribs=12, rib='waxed_oxidized_copper', deep=3, rings=(8, 13))
    focus = at(v, (12, n))
    # A pipe as tall as the ones that grow here, with the stair in it and a mouth cut on a slant.
    px, pz = 47, 31
    tube(k, (px, 1, pz), (px, 45, pz), 4, PIPE, band='waxed_exposed_cut_copper', every=9)
    k.disc(px, 0, pz, 6, FOOT).disc(px, 1, pz, 5, 'waxed_exposed_cut_copper', inner=5)
    k.spiral(px, pz, 1, 32, 'smooth_quartz_slab', 'waxed_oxidized_copper', r=3, turn=0.5)
    k.air(px - 5, 1, 31, px - 3, 3, 32).fill(px - 5, 4, 30, px - 5, 4, 33, 'waxed_exposed_cut_copper').fill(px - 5, 1, 30, px - 5, 3, 30, 'waxed_exposed_cut_copper').fill(px - 5, 1, 33, px - 5, 3, 33, 'waxed_exposed_cut_copper')
    k.set(px - 3, 32, 31, 'smooth_quartz').set(px - 3, 32, 30, 'smooth_quartz')
    for i in range(3):
        for x, z, a in ring_cells(px, pz, 4):
            if x + z < px + pz + 2 - i * 3:
                k.air(x, 45 - i, z, x, 45, z)
    for y in (9, 18, 27, 39):
        k.set(px, y, pz - 3, LAMP)
    # The gangway over the bowl to the receiver, and the chair somebody carried along it.
    k.truss((px - 4, 32, 29), (27, 32, 29), 'waxed_oxidized_cut_copper', h=3, brace='waxed_oxidized_copper_bars').truss((px - 4, 32, 32), (27, 32, 32), 'waxed_oxidized_cut_copper', h=3, brace='waxed_oxidized_copper_bars')
    k.fill(px - 4, 32, 30, 27, 32, 31, 'waxed_oxidized_copper_grate').air(px - 4, 33, 30, px - 4, 35, 31)
    k.fill(21, 31, 28, 27, 31, 34, 'waxed_exposed_cut_copper').fill(21, 32, 28, 27, 32, 34, 'dark_oak_planks').fill(21, 33, 28, 27, 36, 34, 'light_blue_stained_glass')
    k.air(22, 33, 29, 26, 36, 33).fill(21, 37, 28, 27, 37, 34, 'waxed_exposed_cut_copper').fill(22, 38, 29, 26, 38, 33, 'waxed_exposed_cut_copper_slab[type=bottom]')
    for x in (21, 27):
        for z in (28, 34):
            k.fill(x, 32, z, x, 37, z, 'waxed_oxidized_cut_copper')
    k.air(27, 33, 30, 27, 35, 31).set(24, 38, 31, 'waxed_exposed_copper').set(24, 39, 31, 'lightning_rod').set(24, 36, 31, 'waxed_oxidized_copper_grate')
    tube(k, at(focus, (-1.5, n)), at(focus, (-5, n)), 0.8, 'waxed_copper_block', None, r2=2.4)
    for a in (40, 140, 270):
        rim = at(v, (15.8 * math.cos(math.radians(a)), u), (15.8 * math.sin(math.radians(a)), w), (5.2, n))
        k.line(rim, at((24, 34, 31), (3, (math.cos(math.radians(a)), 0, 0)), (-3.4 if a == 270 else 3.4, (0, 0, 1))), 'waxed_oxidized_copper')
    k.air(22, 33, 29, 26, 35, 33)
    k.set(23, 33, 30, 'dark_oak_stairs[facing=south]').set(23, 33, 29, 'note_block').set(22, 33, 29, 'note_block').set(22, 34, 29, 'sculk_sensor').set(23, 34, 29, 'candle[candles=1,lit=true]').set(24, 33, 29, 'barrel[facing=up]').set(24, 34, 29, 'flower_pot')
    k.loot(22, 33, 33, 'north').note(25, 33, 33, 'Closer', 'Day 212. I have moved my chair up here. It is closer.\n\nThe others think it is the height. It is not the height.',
                                     'Day 213. Coughed by mistake. Said sorry. Something waited for me to finish.\n\nDay 214. Going outside to hear better. Leaving the chair.', facing='north')
    # Tape that got out, the panels that fell and what they brought with them.
    for s, dz in ((0, 3), (2.2, -2), (4, 1)):
        p = (21, 36, 31 + dz)
        for i in range(1, 9):
            q = (21 - i * 1.6, 36 - i * 0.7 + math.sin(i * 0.9 + s) * 1.6, 31 + dz + math.sin(i * 0.6 + s) * 2.4)
            k.line(p, q, 'brown_wool' if s != 2.2 else 'black_wool')
            p = q
    for x, z, r in ((8, 40, 2.5), (38, 46, 2), (9, 13, 2)):
        k.disc(x, 1, z, r, {'smooth_quartz_slab[type=bottom]': 3, 'calcite_slab[type=bottom]': 2}).set(x, 1, z, 'smooth_quartz')
    k.crates(14, 1, 41, 7).crates(34, 1, 41, 4, spread=1).rock(6, 1, 26, 3, {'cc:rock_salt': 3, 'cc:salt_crust': 2}).rock(40, 1, 12, 3.5, {'cc:rock_salt': 3, 'cc:salt_crust': 2}).rock(13, 1, 8, 2, 'cc:rock_salt')
    for x, z in ((20, 43), (28, 48), (38, 36)):
        k.lamp(x, 1, z, 4, 'waxed_oxidized_copper_bars', foot='quartz_bricks')
    k.pipe([(35, 1, 24), (40, 1, 24), (40, 1, 30), (42, 1, 30)], 'waxed_exposed_copper', joint='waxed_copper_block')
    for x, z, h in ((49, 14, 6), (51, 16, 9), (50, 19, 5), (5, 47, 5), (3, 44, 8)):
        k.disc(x, 0, z, 1.5, YARD).fill(x, 1, z, x, h, z, 'cc:spire_glass')
    for y in (6, 15, 24, 34):
        for x, z in ((px + 4, pz), (px, pz + 4), (px, pz - 4), (px + 3, pz + 3)):
            k.fill(x, y, z, x, y + 2, z, 'glass')
    k.scatter(2, 2, 53, 51, 1, ['brown_carpet', 'black_carpet'], 0.012, on=('salt_crust', 'calcite', 'rock_salt'))
    k.done()


def reel(k, cx, cy, z0, z1, r, rim, plate, glass, full, floor=0):
    """A reel that stands on its edge with room in it: two plates with three holes each and the tape, or glass, wound between them."""
    for x in range(cx - r - 1, cx + r + 2):
        for y in range(max(floor, cy - r - 1), cy + r + 2):
            dx, dy = x - cx, y - cy
            d, a = math.hypot(dx, dy), math.atan2(dy, dx)
            if d > r + 0.35:
                continue
            for z in range(z0, z1 + 1):
                if z in (z0, z1):
                    third = (a + math.pi / 6) % (math.tau / 3)
                    hole = 4.2 < d < r - 2.6 and 0.28 < third < math.tau / 3 - 0.28
                    k.set(x, y, z, 'waxed_exposed_cut_copper' if d < 2.6 else glass if hole else rim if d > r - 1.2 else plate)
                elif r - 1.65 < d <= r - 0.65:
                    k.set(x, y, z, full if not callable(full) else full(a, z))
                elif d <= r - 1.65:
                    k.set(x, y, z, 'air')
    return k


def tape_library(c):
    k = Craft(c.build('saltglass_tape_library', (64, 32, 44), 'the tape store, built like the machine it is for: two reels with stairs in them and a horn between, all set to run for a week that was never called off, so they are on their ninth year of it'))
    k.ground(YARD, edge=6)
    k.path([(31, 43), (31, 36), (31, 30)], 4, {'smooth_quartz': 2, 'calcite': 3, 'cc:rock_salt': 1})
    # The deck: one long low hall with a window like a dial at each end and a row of keys along its foot.
    k.fill(4, 0, 10, 59, 0, 28, {'calcite': 4, 'smooth_quartz': 3})
    k.fill(4, 1, 10, 59, 6, 28, 'air')
    for out, a, b in (('south', (4, 28), (59, 28)), ('north', (4, 10), (59, 10)), ('west', (4, 10), (4, 28)), ('east', (59, 10), (59, 28))):
        def glass(x, y, z, bay, out=out):
            k.window(x, y + 2, z, out, 3, 2, 'light_blue_stained_glass', lintel='quartz_stairs')
        k.wall(*a, *b, 1, 6, out, WALL, pier=PILLAR, every=6 if out in ('west', 'east') else 7, plinth=FOOT, foot='smooth_quartz_slab[type=bottom]', cornice='quartz_stairs', window=None if out == 'south' else glass)
    k.fill(3, 7, 9, 60, 7, 29, {'smooth_quartz': 5, 'calcite': 2}).fill(4, 7, 10, 59, 7, 28, WOOD)
    k.fill(3, 7, 9, 60, 7, 9, 'smooth_quartz').ring(3, 8, 9, 60, 8, 29, 'waxed_oxidized_copper_bars')
    # Two dials. The left one lies at rest. The right one has been hard over in the red for nine years.
    for x0, needle in ((9, ((10, 2), (11, 3), (11, 4))), (47, ((53, 2), (54, 3), (55, 4)))):
        k.fill(x0 - 1, 1, 28, x0 + 9, 6, 28, 'smooth_quartz').fill(x0 - 1, 1, 29, x0 + 9, 6, 29, 'waxed_exposed_cut_copper').fill(x0, 2, 29, x0 + 8, 5, 29, 'air').fill(x0, 2, 28, x0 + 8, 5, 28, 'ochre_froglight[axis=z]')
        for i in range(0, 9, 2):
            k.set(x0 + i, 5, 28, 'black_concrete' if i < 6 else 'red_concrete')
        for x, y in needle:
            k.set(x, y, 28, 'black_concrete')
        k.set(x0 + 4, 2, 28, 'black_concrete')
    for i, x in enumerate((20, 24, 36, 40)):
        k.fill(x, 1, 29, x + 2, 2, 31, 'smooth_quartz').fill(x, 3, 29, x + 2, 3, 30, 'smooth_quartz').fill(x, 3, 31, x + 2, 3, 31, 'smooth_quartz_stairs[facing=north]').fill(x, 1, 32, x + 2, 1, 32, 'smooth_quartz_stairs[facing=north]')
        k.set(x + 1, 2, 31, ('black_concrete', 'black_concrete', 'black_concrete', 'red_concrete')[i])
    # The key that is held down is the door.
    k.fill(28, 1, 29, 34, 5, 31, 'smooth_quartz').fill(28, 6, 29, 34, 6, 31, 'smooth_quartz_slab[type=bottom]').air(30, 1, 27, 32, 3, 32).fill(29, 4, 31, 33, 4, 31, 'waxed_exposed_cut_copper')
    k.fill(30, 4, 32, 32, 4, 32, 'smooth_quartz_stairs[facing=north,half=top]')
    k.set(29, 1, 32, 'waxed_oxidized_copper').set(29, 2, 32, 'lantern').set(33, 1, 32, 'waxed_oxidized_copper').set(33, 2, 32, 'lantern')
    # The two reels. The left one is full. The right one has about a week left on it.
    def week(a, z):
        return 'waxed_oxidized_cut_copper' if abs(math.sin(a * 6)) < 0.13 else 'glass' if z % 4 else 'light_blue_stained_glass'
    reel(k, 15, 16, 13, 25, 13, 'smooth_quartz', {'light_gray_concrete': 1}, 'brown_stained_glass', {'brown_concrete': 5, 'black_concrete': 1, 'brown_terracotta': 1}, 8)
    reel(k, 48, 16, 13, 25, 13, 'smooth_quartz', {'light_gray_concrete': 1}, 'light_blue_stained_glass', week, 8)
    for cx in (15, 48):
        for z, d in ((12, 'north'), (26, 'south')):
            for i in range(3):
                a = math.radians(90 + i * 120)
                k.line((cx, 16, z), (cx + math.cos(a) * 3, 16 + math.sin(a) * 3, z), 'waxed_copper_block')
            k.set(cx, 16, z + (1 if z > 20 else -1), 'waxed_copper_block')
    # Left: three floors of stacks and a loft, every shelf in use and every aisle worn.
    for y, half in ((12, 10), (17, 10), (22, 8)):
        for x in range(15 - half, 16 + half):
            if math.hypot(x - 15, y - 16) < 11.4:
                k.fill(x, y, 14, x, y, 24, WOOD)
    k.flight(20, 1, 20, 'west', 7, 2, 'dark_oak_stairs')
    k.rail([(13, 21), (19, 21), (19, 18), (13, 18)], 8, 'dark_oak_fence').fill(19, 8, 19, 19, 8, 20, 'dark_oak_fence')
    k.flight(13, 8, 22, 'east', 5, 2, 'dark_oak_stairs')
    k.flight(18, 13, 17, 'west', 5, 2, 'dark_oak_stairs')
    k.flight(12, 18, 22, 'east', 5, 2, 'dark_oak_stairs')
    k.rail([(12, 21), (17, 21)], 13, 'dark_oak_fence').rail([(18, 18), (14, 18)], 18, 'dark_oak_fence').rail([(11, 21), (16, 21)], 23, 'dark_oak_fence').set(12, 13, 22, 'dark_oak_fence').set(12, 13, 23, 'dark_oak_fence').set(18, 18, 17, 'dark_oak_fence').set(18, 18, 16, 'dark_oak_fence').set(11, 23, 22, 'dark_oak_fence').set(11, 23, 23, 'dark_oak_fence')
    for y, xs in ((8, range(10, 13)), (13, range(7, 24)), (18, range(6, 25)), (23, range(10, 21))):
        for x in xs:
            for j in range(3):
                if k.empty(x, y + j, 14) and math.hypot(x - 15, y + j - 16) < 11.2:
                    k.set(x, y + j, 14, {'bookshelf': 4, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]': 3, 'black_concrete': 1, 'dark_oak_planks': 1})
    for y, xs in ((13, (7, 20, 23)), (18, (5, 9, 20, 24))):
        for x in xs:
            for z in (18, 19, 20) if y == 13 else (19, 20, 21):
                for j in range(3):
                    if k.empty(x, y + j, z):
                        k.set(x, y + j, z, {'bookshelf': 3, 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_2_occupied=true,slot_5_occupied=true]' % ('east' if x < 15 else 'west'): 2, 'brown_concrete': 1})
    k.set(9, 13, 21, 'dark_oak_stairs[facing=west]').set(8, 13, 21, 'dark_oak_slab[type=top]').set(8, 14, 21, 'candle[candles=2,lit=true]').fill(21, 18, 20, 21, 20, 20, 'ladder[facing=east]').fill(20, 18, 20, 20, 20, 20, 'bookshelf')
    k.set(20, 13, 21, 'barrel[facing=up]').set(7, 18, 23, 'loom[facing=north]').set(15, 23, 24, 'dark_oak_slab[type=top]').set(14, 23, 24, 'dark_oak_slab[type=top]').set(15, 24, 24, 'candle[candles=3,lit=true]').set(15, 23, 23, 'dark_oak_stairs[facing=south]')
    k.loot(18, 23, 24, 'north', kind='barrel')
    k.bed(20, 23, 18, 'north', 'brown').bed(18, 23, 18, 'north', 'brown').set(19, 23, 17, 'barrel[facing=up]').set(19, 24, 17, 'candle[candles=1,lit=true]').set(21, 23, 19, 'brown_wool').set(21, 24, 19, 'brown_carpet')
    for y in (11, 16, 21):
        k.set(15, y, 20, HANG).set(9 if y > 11 else 11, y, 19, HANG).set(21 if y > 11 else 19, y, 18, HANG)
    # Between them the heads, with the tape across them, and over the heads the room it was played in.
    k.fill(28, 8, 14, 35, 11, 24, {'quartz_bricks': 4, 'polished_calcite_bricks': 2}).fill(28, 12, 14, 35, 12, 24, 'dark_oak_planks')
    for x in (29, 31, 33):
        k.fill(x, 8, 25, x + 1, 11, 26, 'waxed_exposed_cut_copper').fill(x, 9, 27, x + 1, 10, 27, 'waxed_copper_block').set(x, 9, 28, 'air')
    k.ring(28, 13, 14, 35, 17, 24, WALL).air(29, 13, 15, 34, 17, 23).fill(29, 14, 24, 34, 16, 24, 'light_blue_stained_glass').fill(30, 14, 14, 33, 16, 14, 'light_blue_stained_glass')
    for x in (28, 35):
        for z in (14, 24):
            k.fill(x, 8, z, x, 17, z, PILLAR)
    k.fill(27, 18, 13, 36, 18, 25, 'smooth_quartz').ring(27, 19, 13, 36, 19, 25, 'smooth_quartz_slab[type=bottom]')
    k.fill(25, 12, 18, 38, 12, 20, {'black_concrete': 3, 'brown_concrete': 2}).fill(24, 13, 18, 39, 15, 20, 'air')
    for x in (26, 27, 36, 37):
        for z in (17, 21):
            k.set(x, 12, z, 'waxed_exposed_cut_copper').set(x, 13, z, 'waxed_exposed_copper_bars')
    k.console(29, 13, 22, 'north', 6, body='smooth_quartz', face='dark_oak_stairs', screens=('light_blue_stained_glass', LAMP, 'black_stained_glass', 'note_block', 'jukebox[has_record=true]'))
    k.chair(30, 13, 20, 'south', 'dark_oak_stairs').chair(33, 13, 20, 'south', 'dark_oak_stairs').set(32, 17, 18, HANG).set(31, 17, 16, HANG)
    k.shelves(29, 13, 15, 'south', 2, 3).note(32, 13, 15, 'Do Not Stop the Reels', 'The tapes were meant to run for a week. The week was ours. They are on their ninth year of it.',
        'We labelled every reel with what was on it. After the first year the labels were wrong and the reels were right.\n\nWe have not changed the labels.', 'If you are cold there are blankets in the full reel. Please do not sit in the empty one. It counts you.', facing='south').loot(34, 13, 15, 'south', kind='barrel')
    # The horn it was all played out of, for anybody out there who had missed it.
    tube(k, (31.5, 20.5, 15), (31.5, 21.5, 22), 1.6, BRASS, None).fill(30, 19, 15, 33, 20, 17, 'waxed_oxidized_cut_copper')
    tube(k, (31.5, 21.5, 21), (31.5, 24, 33), 1.6, BRASS, None, r2=6.2, bell=2.0)
    ring = [(31.5 + math.cos(math.tau * i / 60) * 6.6, 24.3 + math.sin(math.tau * i / 60) * 6.6, 33.6) for i in range(60)]
    for p in ring:
        k.set(*p, 'waxed_copper_block')
    k.fill(29, 19, 25, 29, 21, 25, 'waxed_oxidized_copper').fill(34, 19, 25, 34, 21, 25, 'waxed_oxidized_copper').line((29, 19, 25), (29, 20, 29), 'waxed_oxidized_copper').line((34, 19, 25), (34, 20, 29), 'waxed_oxidized_copper')
    # Right: the glass drum with a stair up the side and what is left of the tape on its hub.
    k.flight(43, 1, 19, 'east', 7, 2, 'dark_oak_stairs')
    k.rail([(44, 18), (49, 18)], 8, 'dark_oak_fence').rail([(44, 21), (49, 21)], 8, 'dark_oak_fence').fill(44, 8, 19, 44, 8, 20, 'dark_oak_fence')
    for x in range(44, 53):
        for y in range(12, 21):
            d = math.hypot(x - 48, y - 16)
            if d <= 3.3:
                k.fill(x, y, 14, x, y, 24, {'brown_concrete': 4, 'black_concrete': 1} if d > 2 else 'waxed_exposed_cut_copper')
    k.fill(38, 12, 14, 41, 12, 24, 'waxed_oxidized_copper_grate')
    k.flight(44, 8, 17, 'west', 5, 2, 'smooth_quartz_stairs')
    k.rail([(41, 19), (41, 24)], 13, 'waxed_oxidized_copper_bars').set(41, 13, 14, 'waxed_oxidized_copper_bars').set(41, 13, 15, 'waxed_oxidized_copper_bars').set(41, 13, 18, 'waxed_oxidized_copper_bars')
    for x in range(40, 57):
        if math.hypot(x - 48, 22 - 16) < 11.4:
            k.fill(x, 22, 14, x, 22, 24, 'waxed_oxidized_copper_grate')
    k.spiral(53, 17, 8, 22, 'smooth_quartz_slab', 'waxed_oxidized_copper', r=2, turn=0.25)
    k.set(53, 22, 15, 'smooth_quartz').set(52, 22, 15, 'smooth_quartz').rail([(50, 15), (50, 20), (55, 20)], 23, 'waxed_oxidized_copper_bars')
    for i in range(9):
        k.set(45 + math.sin(i * 0.8) * 1.2, 21 - i, 22, 'brown_wool')
    k.table(43, 23, 20, 3, 2, 'dark_oak').set(43, 24, 20, 'candle[candles=1,lit=true]').set(44, 23, 22, 'dark_oak_stairs[facing=south]').loot(47, 23, 24, 'north').set(48, 23, 24, 'barrel[facing=up]').set(48, 24, 24, 'decorated_pot').set(42, 23, 15, 'gray_bed[facing=west,part=head]').set(43, 23, 15, 'gray_bed[facing=west,part=foot]')
    k.note(45, 23, 24, 'About a Week', 'I measured what is left on this side. It is about a week. It has been about a week since spring.',
           'When it runs out somebody should be here to turn it over. I have brought a bed.', facing='north')
    for x, z in ((48, 24), (44, 23), (52, 24)):
        k.set(x, 21, z, HANG)
    # The hall: the splicing benches on the left, the counter in the middle, the box room on the right.
    for x in (22, 41):
        k.fill(x, 1, 11, x, 6, 27, WALL)
        for z in (14, 24):
            k.arch(x, 1, z, 'east' if x > 30 else 'west', 3, 4, stairs='quartz_stairs')
        k.arch(x, 1, 19, 'west', 4, 4, stairs='quartz_stairs')
    k.rug(29, 13, 33, 26, 1, 'brown', 'black').fill(27, 1, 15, 35, 1, 15, 'dark_oak_planks').fill(27, 2, 15, 35, 2, 15, 'dark_oak_slab[type=bottom]').set(31, 1, 15, 'dark_oak_planks').set(28, 2, 15, 'candle[candles=2,lit=true]').set(34, 2, 15, 'bell[attachment=floor,facing=south]')
    k.shelves(25, 1, 11, 'south', 13, 4).set(31, 1, 13, 'dark_oak_stairs[facing=north]').stand(36, 1, 13, yaw=30, look='pipeglass')
    for x in (26, 31, 36):
        k.chandelier(x, 6, 20, drop=1, r=1)
    for z in (12, 16):
        k.table(6, 1, z, 6, 2, 'dark_oak', things=('candle[candles=1,lit=true]', 'flower_pot'), chairs=None).chair(8, 1, z + 2 if z == 12 else z - 1, 'north' if z == 12 else 'south', 'dark_oak_stairs')
    for x, y, z in ((7, 2, 12), (10, 2, 13), (8, 2, 17), (11, 2, 16)):
        k.set(x, y, z, 'black_carpet')
    k.fill(6, 1, 25, 11, 2, 26, {'black_concrete': 2, 'brown_concrete': 3, 'dark_oak_planks': 1}).set(8, 3, 25, 'black_carpet').rug(12, 13, 20, 14, 1, 'brown').set(16, 6, 24, HANG).set(8, 6, 21, HANG).set(16, 6, 13, HANG)
    for x, z in ((52, 12), (55, 12), (52, 25), (56, 24)):
        k.crates(x, 1, z, 9, kinds=('barrel[facing=up]', 'barrel[facing=south]', 'dark_oak_planks', 'black_concrete', 'bookshelf'))
    k.fill(43, 1, 26, 49, 3, 26, {'bookshelf': 3, 'dark_oak_planks': 1, 'black_concrete': 1}).fill(43, 1, 12, 49, 2, 12, {'bookshelf': 3, 'barrel[facing=south]': 1}).set(52, 6, 19, HANG).set(56, 6, 19, HANG).set(46, 6, 24, HANG).set(46, 6, 14, HANG)
    # Tape outside: it came off the full reel at some point and went for a walk.
    for s, ends in ((0.0, ((4, 24), (1, 34), (10, 39), (20, 41))), (1.0, ((58, 24), (62, 33), (54, 40), (46, 42)))):
        for (x0, z0), (x1, z1) in zip(ends, ends[1:]):
            for i in range(41):
                x, z = x0 + (x1 - x0) * i / 40, z0 + (z1 - z0) * i / 40
                if 0 <= x < 63.4 and k.empty(x, 1, z):
                    k.soft(x, 0, z, YARD).set(x, 1, z, 'brown_carpet')
    for x, z, r in ((8, 35, 2), (54, 35, 2.4)):
        k.disc(x, 1, z, r, 'black_concrete').disc(x, 2, z, r - 1, 'brown_concrete').disc(x, 3, z, r, 'black_concrete').set(x, 4, z, 'waxed_copper_block')
    k.rock(50, 1, 4, 3, {'cc:rock_salt': 3, 'cc:salt_crust': 2}).rock(12, 1, 4, 2.4, {'cc:rock_salt': 3, 'cc:salt_crust': 2}).lamp(26, 1, 37, 4, 'waxed_oxidized_copper_bars', foot='quartz_bricks').lamp(36, 1, 37, 4, 'waxed_oxidized_copper_bars', foot='quartz_bricks')
    for x, z, h in ((30, 5, 9), (33, 4, 13), (36, 5, 7)):
        k.tank(x, z, 0, h, 1, 'cc:spire_glass', lid=False)
    k.done()


def polar(c, r, deg):
    return c + math.cos(math.radians(deg)) * r, c + math.sin(math.radians(deg)) * r


def organ_pipe(k, x, z, r, h, block, face, crown='waxed_exposed_cut_copper', foot=0):
    """A standing pipe with a foot, a mouth that looks along the unit vector face, a lip over it and a crown."""
    k.disc(x, foot, z, r + 1.2, FOOT) if foot == 0 else None
    for y in range(foot + 1, h + 1):
        k.disc(x, y, z, r, crown if y in (foot + 1, foot + 2, h, h - 1) else block, inner=r)
    if r > 1.4:
        for cx, cz, a in ring_cells(x, z, r):
            dot = math.cos(a) * face[0] + math.sin(a) * face[1]
            if dot > 0.62:
                k.fill(cx, foot + 4, cz, cx, foot + 5, cz, 'black_concrete').set(cx, foot + 6, cz, 'waxed_copper_block')
    return k


def pipe_hall(c):
    k = Craft(c.build('saltglass_pipe_hall', (52, 58, 62), 'the hall the post built round an organ made of spare receiver pipes, to test them. It needed a mouth, so the way in is the horn, and nobody could say after who had decided to play it'))
    cx = 24
    k.ground(YARD, edge=7)
    # The big pipes stand out behind and go up from both ends, the longest on the right.
    for x, z, r, h, block in ((24, 6, 2.6, 27, PIPE), (18, 6, 2.2, 32, 'glass'), (30, 6, 2.2, 32, 'glass'), (12, 6, 2.6, 38, PIPE), (35.5, 6, 2.2, 38, PIPE), (6, 8, 2.8, 45, 'light_blue_stained_glass'), (6, 15, 2.0, 30, 'glass'), (6, 20, 1.6, 21, PIPE)):
        organ_pipe(k, x, z, r, h, block, (0, -1) if z < 8 else (-1, 0))
    # The wind chest: walls with buttresses, a glazed ridge and copper on the shoulders.
    k.fill(10, 0, 11, 38, 0, 40, {'calcite': 4, 'smooth_quartz': 3}).fill(10, 1, 11, 38, 14, 40, 'air')

    def tall(out):
        def cut(x, y, z, bay):
            k.window(x, y + 3, z, out, 3, 7, 'light_blue_stained_glass', sill='quartz_stairs', lintel='quartz_stairs')
            k.window(x, y + 3, z, out, 1, 8, 'glass')
        return cut
    for out, a, b in (('west', (10, 11), (10, 40)), ('east', (38, 11), (38, 40)), ('north', (10, 11), (38, 11)), ('south', (10, 40), (38, 40))):
        k.wall(*a, *b, 1, 14, out, WALL, pier=WALL, every=6 if out in ('west', 'east') else 7, plinth=FOOT, foot='smooth_quartz_slab[type=bottom]', cornice='quartz_stairs', window=tall(out) if out in ('west', 'east') else None)
    for z in (11, 17, 23, 28, 34, 40):
        for x, s in ((8, 1), (40, -1)):
            k.fill(x, 1, z, x, 9, z, WALL).set(x, 10, z, 'quartz_stairs[facing=%s]' % ('east' if s > 0 else 'west')).set(x + s, 12, z, 'quartz_bricks').fill(x - s, 1, z, x - s, 5, z, FOOT).set(x - s, 6, z, 'quartz_stairs[facing=%s]' % ('east' if s > 0 else 'west'))
    k.vault(10, 11, 38, 40, 15, {'waxed_oxidized_cut_copper': 5, 'waxed_oxidized_copper': 1}, axis='z', squash=0.62, ribs=5, rib=WALL, ends=WALL)
    for z in range(12, 40):
        for x in range(20, 29):
            for y in range(22, 26):
                if k.get(x, y, z) in ('waxed_oxidized_cut_copper', 'waxed_oxidized_copper'):
                    k.set(x, y, z, 'light_blue_stained_glass' if x % 2 else 'glass')
    for z in range(11, 41):
        k.set(9, 15, z, 'smooth_quartz_slab[type=bottom]').set(39, 15, z, 'smooth_quartz_slab[type=bottom]').soft(24, 24, z, 'waxed_copper_block')
    for x in range(12, 37):
        for y in range(16, 22):
            if math.hypot(x - 24, (y - 16) * 1.25) < 6.4:
                k.set(x, y, 40, 'glass' if (x + y) % 3 else 'light_blue_stained_glass').set(x, y, 11, 'light_blue_stained_glass')
    # The horn. It is also the door.
    tube(k, (24, 4.6, 40), (24, 8.5, 58), 4, BRASS, 'air', r2=12.4, bell=1.9, band='waxed_copper_block', every=5)
    for i in range(200):
        a = math.tau * i / 200
        y = 8.9 + math.sin(a) * 13
        if y >= 1:
            k.set(24 + math.cos(a) * 13, y, 59, 'waxed_copper_block').set(24 + math.cos(a) * 12.4, 8.9 + math.sin(a) * 12.4, 60, 'waxed_copper_block')
    for z in range(38, 62):
        half = 2 if z < 42 else min(9, 2 + (z - 42) // 2)
        k.fill(24 - half, 0, z, 24 + half, 0, z, {'calcite': 3, 'smooth_quartz': 3} if z % 5 else 'waxed_exposed_cut_copper')
    k.air(22, 1, 38, 26, 6, 42).fill(21, 1, 39, 21, 7, 39, PILLAR).fill(27, 1, 39, 27, 7, 39, PILLAR).fill(21, 7, 39, 27, 7, 39, 'quartz_bricks')
    for x, s in ((13, 1), (35, -1)):
        k.fill(x, 0, 49, x, 0, 56, FOOT).line((x, 1, 55), (x + s * 3, 12, 53), 'waxed_oxidized_cut_copper').line((x, 1, 50), (x + s * 5, 9, 50), 'waxed_oxidized_cut_copper').set(x, 1, 55, 'quartz_bricks').set(x, 1, 50, 'quartz_bricks')
    k.set(20, 1, 44, 'lantern').set(28, 1, 44, 'lantern')
    # The loft with the console, the bellows under it and a stair up each side.
    k.fill(11, 7, 12, 37, 7, 21, WOOD).fill(11, 7, 21, 37, 7, 21, 'stripped_dark_oak_log[axis=x]')
    for x in (14, 19, 29, 34):
        k.fill(x, 1, 21, x, 6, 21, PILLAR).set(x, 6, 20, 'dark_oak_stairs[facing=south,half=top]').set(x - 1, 6, 21, 'dark_oak_stairs[facing=east,half=top]').set(x + 1, 6, 21, 'dark_oak_stairs[facing=west,half=top]')
    k.flight(11, 1, 28, 'north', 7, 2, 'dark_oak_stairs')
    k.flight(36, 1, 28, 'north', 7, 2, 'dark_oak_stairs')
    k.rail([(13, 28), (13, 23)], 1, 'dark_oak_fence').rail([(35, 28), (35, 23)], 1, 'dark_oak_fence').rail([(13, 21), (35, 21)], 8, 'dark_oak_fence').rail([(13, 25), (13, 21)], 8, 'air').rail([(35, 25), (35, 21)], 8, 'air').set(13, 8, 21, 'dark_oak_fence').set(35, 8, 21, 'dark_oak_fence')
    # The case: dark wood, a row of small pipes in front and a door for whoever had to tune them.
    k.fill(12, 8, 15, 36, 11, 15, {'dark_oak_planks': 4, 'stripped_dark_oak_log[axis=y]': 1}).fill(11, 12, 15, 37, 12, 15, 'stripped_dark_oak_log[axis=x]')
    for i, x in enumerate(range(12, 37)):
        d = abs(x - 24)
        top = 13 + [2, 2, 3, 3, 4, 5, 6, 7, 7, 6, 5, 5, 4][d]
        if x % 2 == 0:
            k.fill(x, 13, 15, x, top, 15, 'cc:spire_glass').set(x, 13, 15, 'waxed_copper_block').set(x, top + 1, 15, 'waxed_exposed_cut_copper_slab[type=bottom]')
        else:
            k.fill(x, 13, 14, x, top - 1, 14, 'light_blue_stained_glass').set(x, 13, 14, 'waxed_exposed_cut_copper')
        if x % 4 == 0:
            k.fill(x, 8, 16, x, 12, 16, 'stripped_dark_oak_log[axis=y]')
    k.fill(19, 8, 16, 29, 9, 16, 'dark_oak_planks').fill(20, 10, 16, 28, 10, 16, 'note_block').fill(20, 9, 17, 28, 9, 17, 'smooth_quartz_stairs[facing=north]').fill(20, 8, 17, 28, 8, 17, 'dark_oak_planks').fill(20, 11, 16, 28, 11, 16, 'dark_oak_stairs[facing=north]')
    k.bench(26, 8, 19, 'north', 0).fill(22, 8, 19, 26, 8, 19, 'dark_oak_slab[type=bottom]').set(19, 10, 17, 'candle[candles=3,lit=true]').set(29, 10, 17, 'candle[candles=2,lit=true]').set(19, 9, 17, 'dark_oak_planks').set(29, 9, 17, 'dark_oak_planks').set(19, 8, 17, 'dark_oak_planks').set(29, 8, 17, 'dark_oak_planks')
    k.note(31, 8, 19, 'Tuning Note', 'Whoever built the organ did not know how to build one. It plays anyway.',
           'The low pipe is the one we do not blow. It fills by itself when the wind is up. Count to forty and it is full.', 'There is a stair in the low pipe. Go up between forties.', facing='north')
    k.air(13, 8, 15, 14, 10, 16).fill(11, 7, 12, 37, 7, 14, 'waxed_oxidized_copper_grate').set(12, 8, 16, 'dark_oak_planks')
    for x in range(12, 37, 3):
        k.fill(x, 8, 12, x, 11, 12, 'iron_chain[axis=y]').set(x, 12, 12, 'waxed_exposed_copper')
    k.fill(11, 12, 12, 37, 12, 12, 'waxed_exposed_copper').set(17, 11, 13, 'waxed_exposed_copper').set(17, 10, 13, HANG).set(30, 11, 13, 'waxed_exposed_copper').set(30, 10, 13, HANG)
    # Bellows: two of them, one let down and one still up, and the wheel that worked both.
    for x0, up in ((15, 2), (26, 4)):
        k.fill(x0, 1, 13, x0 + 6, 1, 18, 'dark_oak_planks')
        for j in range(up):
            k.fill(x0 + (j % 2), 2 + j, 13 + (j % 2), x0 + 6 - (j % 2), 2 + j, 18 - (j % 2), 'brown_wool' if j % 2 == 0 else 'black_wool')
        k.fill(x0, 2 + up, 13, x0 + 6, 2 + up, 18, 'dark_oak_slab[type=bottom]').set(x0 + 3, 1, 19, 'lever[face=wall,facing=south]')
    k.wheel(24, 4, 14, 2, 'z', 'waxed_exposed_cut_copper', 'dark_oak_fence', 'waxed_copper_block').set(23, 1, 19, 'barrel[facing=up]').set(23, 2, 19, 'candle[candles=1,lit=true]').set(17, 6, 19, HANG).set(31, 6, 19, HANG).set(24, 6, 17, HANG)
    k.crates(33, 1, 13, 7)
    # The nave: rows of chairs for a test that was meant to take an afternoon, and forks to check it against.
    k.rug(22, 22, 26, 37, 1, 'brown', 'light_blue')
    for z in (25, 28, 31, 34):
        for x in range(15, 21):
            if (x, z) not in ((16, 31), (20, 34)):
                k.chair(x, 1, z, 'north', 'dark_oak_stairs')
        for x in range(28, 34):
            if (x, z) not in ((29, 25), (33, 28), (30, 34)):
                k.chair(x, 1, z, 'north', 'dark_oak_stairs')
    k.set(16, 1, 32, 'dark_oak_stairs[facing=west,half=top]').set(29, 1, 26, 'dark_oak_stairs[facing=east,half=top]').set(18, 1, 26, 'black_carpet').set(31, 1, 29, 'brown_carpet')
    for x in (12, 36):
        for z in (31, 36):
            k.fill(x, 3, z - 1, x, 11, z - 1, 'cc:spire_glass').fill(x, 3, z + 1, x, 11, z + 1, 'cc:spire_glass').fill(x, 2, z - 1, x, 2, z + 1, 'iron_block').set(x, 1, z, 'iron_block')
    for z in (19, 26, 33):
        k.fill(24, 17, z, 24, 23, z, 'iron_chain[axis=y]').wheel(24, 16, z, 2, 'y', 'waxed_exposed_copper', 'waxed_oxidized_copper_bars', 'waxed_copper_block')
        for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            k.set(24 + dx, 15, z + dz, HANG)
    k.stand(34, 1, 38, yaw=140, look='pipeglass').loot(13, 1, 38, 'north', kind='barrel').set(14, 1, 38, 'barrel[facing=up]').set(14, 2, 38, 'potted_dead_bush').set(35, 1, 38, 'jukebox')
    # The low pipe: a stair in it from the loft to the crown, and the wind goes up it with you.
    px, pz = 43, 12
    k.disc(px, 0, pz, 6, FOOT).disc(px, 1, pz, 5.4, 'waxed_exposed_cut_copper', inner=5.4)
    tube(k, (px, 1, pz), (px, 43, pz), 4.3, PIPE, 'air', band='waxed_exposed_cut_copper', every=10)
    k.spiral(px, pz, 1, 42, 'smooth_quartz_slab', 'waxed_oxidized_copper', r=3, turn=0.25)
    k.disc(px, 42, pz, 7, {'waxed_exposed_cut_copper': 4, 'waxed_exposed_copper': 1}, inner=4.4).disc(px, 41, pz, 5.6, 'waxed_copper_block', inner=4.6).disc(px, 43, pz, 7, 'waxed_oxidized_copper_bars', inner=7)
    k.set(px, 42, pz - 3, 'smooth_quartz').set(px + 1, 42, pz - 3, 'smooth_quartz').air(px - 1, 43, pz - 5, px + 1, 45, pz - 3).fill(38, 7, 12, 40, 7, 13, 'waxed_oxidized_copper_grate').air(37, 8, 12, 40, 10, 13)
    for x, z, a in ring_cells(px, pz, 4):
        k.air(x, 43, z, x, 45, z)
        if round(a / math.tau * 8) * math.tau / 8 - a < 0.12 and abs(round(a / math.tau * 8) * math.tau / 8 - a) < 0.12:
            k.fill(x, 43, z, x, 46, z, 'waxed_oxidized_copper')
    k.air(px - 1, 43, pz - 5, px, 45, pz - 3).set(px, 43, pz, 'waxed_oxidized_copper').set(px, 44, pz, 'lantern')
    k.disc(px, 47, pz, 6.4, 'waxed_oxidized_cut_copper', inner=3.6)
    k.spire(px, pz, 48, 6.2, 8, {'waxed_oxidized_cut_copper': 1}, tip='lightning_rod')
    k.air(px, 1, pz - 5, px + 1, 3, pz - 3).fill(px - 1, 4, pz - 5, px + 2, 4, pz - 5, 'waxed_copper_block')
    for x, z, a in ring_cells(px, pz, 4.3):
        if math.sin(a) > 0.55:
            k.fill(x, 4, z, x, 6, z, 'black_concrete').set(x, 7, z, 'waxed_copper_block').set(x, 7, z + 1, 'waxed_copper_block')
    k.loot(px + 5, 43, pz + 1, 'west').note(px - 5, 43, pz - 1, 'Up Here', 'From up here you can hear all of it at once. It is one chord. We worked out who is holding it down.',
                                           'It is the wind. We were a little disappointed.', facing='east')
    for y in (12, 22, 32):
        k.set(px, y, pz + 3, LAMP)
    for x, z in ((14, 58), (34, 58), (9, 46), (41, 44)):
        k.lamp(x, 1, z, 4, 'waxed_oxidized_copper_bars', foot='quartz_bricks')
    k.rock(4, 1, 42, 3, {'cc:rock_salt': 3, 'cc:salt_crust': 2}).rock(47, 1, 34, 3.4, {'cc:rock_salt': 3, 'cc:salt_crust': 2}).rock(46, 1, 52, 2, 'cc:rock_salt')
    for x, z, r, h in ((46, 26, 1.4, 9), (46.5, 30, 1.2, 6), (4, 30, 1.4, 11), (3, 34, 1.2, 7)):
        k.disc(x, 0, z, r + 1, YARD)
        for y in range(1, h):
            k.disc(x, y, z, r, 'cc:spire_glass', inner=r)
    k.scatter(2, 41, 49, 60, 1, ['brown_carpet', 'black_carpet'], 0.012, on=('salt_crust', 'calcite', 'rock_salt'))
    k.done()


def sounding_floor(c):
    k = Craft(c.build('saltglass_sounding_floor', (97, 60, 98), 'the drum floor of the post, a ring of salt laid to hear the ground through, with every pipe they had left stood round it; the lowest pipe stands at the edge with the way down in it'))
    m = 48
    mz = 46
    k.ground(YARD, reach=lambda x, z: math.hypot(x - m, z - 48) / 49, edge=6)
    rings = [{'smooth_quartz': 1}, {'cc:salt_crust': 1}, {'calcite': 1}, {'cc:dune_glass': 1}]
    for x in range(m - 34, m + 35):
        for z in range(mz - 34, mz + 35):
            d, a = math.hypot(x - m, z - mz), math.atan2(z - mz, x - m)
            if d > 33.4:
                continue
            spoke = abs(a / math.tau * 12 - round(a / math.tau * 12)) * math.tau / 12 * d
            if d < 2.8 or 5.4 < d < 6.5:
                block = 'iron_block'
            elif d < 5.5:
                block = 'black_concrete'
            elif d > 30.6:
                block = 'waxed_oxidized_cut_copper' if d < 32 else 'calcite'
            elif spoke < 0.55:
                block = 'cc:spire_glass'
            else:
                block = rings[int(d / 3) % 4]
            k.set(x, 0, z, block)
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        for r in (12, 21, 29):
            k.set(m + math.cos(a) * r, 0, mz + math.sin(a) * r, 'sea_lantern' if r != 21 else 'sculk')
    # The gates are at 42 and 138 degrees and one more between the two tallest pipes.
    def spot(r, deg):
        return round(m + math.cos(math.radians(deg)) * r), round(mz + math.sin(math.radians(deg)) * r)
    # Three rows of seats on both sides, for people who came to hear the ground.
    for lo, hi in ((-14, 34), (146, 194), (50, 68), (112, 130)):
        for x in range(m - 45, m + 46):
            for z in range(mz - 45, mz + 52):
                d, a = math.hypot(x - m, z - mz), math.degrees(math.atan2(z - mz, x - m)) % 360
                if not 33.4 < d < 44 or not (a - lo) % 360 < hi - lo:
                    continue
                if d < 39.4:
                    tier = int((d - 33.4) // 2)
                    k.fill(x, 0, z, x, tier + 1, z, WALL if tier else FOOT)
                    if (d - 33.4) % 2 < 1:
                        k.set(x, tier + 1, z, 'smooth_quartz_slab[type=bottom]')
                elif hi - lo > 30:
                    k.set(x, 0, z, FOOT)
                    k.set(x, 10, z, {'smooth_quartz': 4, 'calcite': 1})
                    k.fill(x, 1, z, x, 9, z, 'air')
    # A gallery over the back row, with chairs, and a horn on the rail for each of them.
    for side, lo in (('e', -14), ('w', 146)):
        for i in range(7):
            deg = lo + i * 8
            for r in (40, 43.6):
                x, z = spot(r, deg)
                k.fill(x, 1, z, x, 9, z, PILLAR).set(x, 9, z, 'quartz_bricks').set(x, 1, z, 'quartz_bricks')
            if i < 6:
                x, z = spot(41.6, deg + 4)
                k.set(x, 9, z, HANG)
        ring_set(k, m, 9, 9, mz, 43.6, 'quartz_slab[type=top]', lo, lo + 48, soft=True)
        ring_set(k, m, 9, 9, mz, 39.6, 'quartz_slab[type=top]', lo, lo + 48, soft=True)
        ring_set(k, m, 11, 11, mz, 43.8, 'waxed_oxidized_copper_bars', lo, lo + 48)
        ring_set(k, m, 11, 11, mz, 39.8, 'waxed_oxidized_copper_bars', lo, lo + 48)
        for i in range(5):
            x, z = spot(41.6, lo + 6 + i * 9)
            k.set(x, 11, z, 'dark_oak_stairs[facing=%s]' % ('east' if side == 'e' else 'west'))
    for deg, facing in ((37, 'e'), (143, 'w')):
        x, z = spot(42, deg)
        k.disc(x, 0, z, 3.4, FOOT)
        k.drum(x, 1, 13, z, 3, WALL)
        k.spiral(x, z, 1, 10, 'smooth_quartz_slab', 'waxed_oxidized_copper', r=2, turn=0.25)
        k.dome(x, 14, z, 3, 'waxed_oxidized_cut_copper', squash=0.8).set(x, 17, z, 'lightning_rod')
        k.disc(x, 13, z, 3.6, 'smooth_quartz', inner=3)
        k.fill(x - 1, 10, z - 6, x + 1, 10, z - 2, 'smooth_quartz').air(x - 1, 11, z - 6, x + 1, 13, z - 3).air(x - 1, 1, z - 4, x + 1, 3, z - 3)
        k.fill(x - 1, 4, z - 3, x + 1, 4, z - 3, 'waxed_exposed_cut_copper')
        for dx in (-2, 2):
            k.fill(x + dx, 11, z - 5, x + dx, 11, z - 3, 'waxed_oxidized_copper_bars')
    # Every pipe they had left, in the order they fit.
    for i in range(7):
        for s in (-1, 1):
            deg = 270 + s * (8.5 + i * 8.7)
            x, z = spot(38.5, deg)
            h = 50 - i * 6
            organ_pipe(k, x, z, 2.7, h, ({'glass': 1}, PIPE, {'light_blue_stained_glass': 1})[i % 3], (-math.cos(math.radians(deg)), -math.sin(math.radians(deg))))
            k.disc(x, 0, z, 4.2, FOOT)
            for y in (14, 28, 40):
                if y < h - 4:
                    k.disc(x, y, z, 2.9, 'waxed_exposed_cut_copper', inner=2.9)
            back = spot(42, deg)
            k.fill(back[0], 1, back[1], back[0], min(h - 6, 14), back[1], GREEN)
    for y in (11, 24, 38):
        a, b = spot(38.5, 261.5), spot(38.5, 278.5)
        k.fill(a[0], y, a[1], b[0], y + 1, a[1], 'waxed_oxidized_cut_copper') if y != 11 else k.fill(a[0] + 2, 9, a[1] - 1, b[0] - 2, 11, a[1] + 1, GREEN)
    # Four horns with their bells turned in.
    for deg in (59, 121, 339, 201):
        x, z = polar(0, 1, deg)
        base = m + x * 45, mz + z * 45
        k.disc(*(base[0], 0, base[1]), 3.2, FOOT).disc(base[0], 1, base[1], 2.4, 'quartz_bricks')
        tube(k, (base[0], 1, base[1]), (base[0], 15, base[1]), 1.1, 'waxed_oxidized_cut_copper', None)
        tube(k, (base[0], 15, base[1]), (m + x * 43, 18.5, mz + z * 43), 1.4, 'waxed_oxidized_cut_copper', None)
        tube(k, (m + x * 44, 18, mz + z * 44), (m + x * 34.5, 21, mz + z * 34.5), 1.5, GREEN, 'air', r2=6.6, bell=1.9)
        k.set(m + x * 41.5, 19, mz + z * 41.5, 'sea_lantern')
    # The lowest pipe. You can walk in, and it goes on further than it should.
    px, pz = m, 85
    k.disc(px, 0, pz, 10, FOOT).disc(px, 1, pz, 8.6, 'waxed_exposed_cut_copper', inner=8.6)
    tube(k, (px, 1, pz), (px, 42, pz), 7.4, PIPE, 'air', band='waxed_exposed_cut_copper', every=9)
    k.disc(px, 0, pz, 7, 'black_concrete').disc(px, 0, pz, 3, 'iron_block').disc(px, 0, pz, 1.4, 'black_concrete')
    for x, z, a in ring_cells(px, pz, 7.4):
        for y in range(36, 44):
            if z - pz > 14 - (y - 34) * 3:
                k.set(x, y, z, 'air')
        if math.sin(a) < -0.72:
            k.fill(x, 1, z, x, 7, z, 'air').set(x, 8, z, 'black_concrete').set(x, 9, z, 'black_concrete').set(x, 10, z, 'waxed_copper_block').set(x, 10, z - 1, 'waxed_copper_block').set(x, 9, z - 1, 'waxed_exposed_cut_copper_slab[type=top]')
        if math.sin(a) > 0.9:
            k.fill(x, 1, z, x, 4, z, 'air').set(x, 5, z, 'waxed_copper_block')
    for x in range(px - 5, px + 6):
        for z in (77, 78, 92, 93):
            if k.get(x, 1, z) in ('waxed_exposed_cut_copper',) and abs(x - px) < 4:
                k.set(x, 1, z, 'air')
    for s in (-1, 1):
        k.set(px + s * 5, 1, pz + 3, 'end_rod[facing=up]').set(px + s * 5, 1, pz - 3, 'end_rod[facing=up]').fill(px + s * 7, 1, 76, px + s * 7, 5, 76, PILLAR).set(px + s * 7, 6, 76, 'lantern')
    for y in (14, 23, 32):
        for x, z, a in ring_cells(px, pz, 6.2):
            if abs(math.sin(a * 2)) < 0.25:
                k.set(x, y, z, 'sea_lantern')
    # What was left when they stopped.
    x, z = spot(41.6, 14)
    k.loot(*(x + 1, 11, z), 'west')
    x, z = spot(41.6, 166)
    k.loot(*(x - 1, 11, z), 'east')
    k.note(px + 5, 1, 75, 'Last Entry', 'Everything we recorded was the same note. We played it back to check. It was a very long note and then it was over and then it was on again.',
           'It was always under everything. We only heard it once we turned the rest down.', facing='north')
    k.stand(px - 5, 1, 75, yaw=180, look='pipeglass')
    k.lair((m, 1, mz), (px, 1, pz))
    k.done()


def listening_wall(c):
    k = Craft(c.build('saltglass_listening_wall', (62, 30, 46), 'the first thing they built here: a wall bent like a cupped hand, with a chair where all of it comes together. It was meant for hearing aircraft. There were no aircraft'))
    k.ground(YARD, edge=7)
    ox, oy, oz, r = 31, 13, 37, 29
    for x in range(1, 61):
        for y in range(0, 27):
            top = 25 - ((x - 31) / 30) ** 2 * 11
            if y > top:
                continue
            for z in range(4, 34):
                d = math.dist((x, y, z), (ox, oy, oz))
                if r - 0.4 <= d < r + 2.4 and z < 32:
                    edge = y > top - 1.2
                    k.set(x, y, z, 'waxed_exposed_cut_copper' if edge else 'smooth_quartz' if d < r + 0.6 and (x % 7 == 3 or y % 6 == 0) else WALL if d < r + 0.6 else FOOT)
    # It is held up from behind.
    for x in (6, 12, 18, 24, 38, 44, 50, 56):
        back = min((z for z in range(4, 34) if k.get(x, 6, z)), default=None)
        if back is None:
            continue
        h = 20 - abs(x - 31) // 3
        for j in range(h):
            z0 = back - 1 - round((h - j) * 0.22)
            edge = min((z for z in range(2, 34) if k.get(x, j, z)), default=back)
            k.fill(x, j, max(0, z0), x, j, edge, FOOT if j < 3 else WALL)
    # A stair tower in the middle of the back.
    k.fill(27, 0, 0, 35, 0, 7, FOOT).fill(27, 1, 0, 35, 25, 7, WALL).fill(28, 1, 1, 34, 24, 6, 'air')
    for x in (27, 31, 35):
        k.fill(x, 1, 0, x, 25, 0, PILLAR)
    for y in (4, 11, 18):
        for x in (29, 33):
            k.fill(x, y, 0, x, y + 3, 0, 'light_blue_stained_glass').set(x, y - 1, 0, 'quartz_stairs[facing=south,half=top]')
        k.fill(27, y + 3, 3, 27, y + 5, 4, 'light_blue_stained_glass').fill(35, y, 3, 35, y + 2, 4, 'light_blue_stained_glass')
    k.fill(26, 25, 0, 36, 25, 9, {'smooth_quartz': 3, 'calcite': 1}).fill(28, 21, 1, 34, 25, 6, 'air')
    for i, y in enumerate((1, 6, 11, 16, 21)):
        if i % 2 == 0:
            k.flight(29, y, 1, 'east', 5, 2, 'dark_oak_stairs')
            k.fill(34, y + 4, 1, 34, y + 4, 6, 'dark_oak_planks')
        else:
            k.flight(33, y, 6, 'west', 5, 2, 'dark_oak_stairs')
            k.fill(28, y + 4, 1, 28, y + 4, 6, 'dark_oak_planks')
    k.fill(29, 25, 3, 34, 25, 6, 'smooth_quartz').rail([(28, 3), (33, 3)], 26, 'waxed_oxidized_copper_bars').rail([(28, 1), (28, 3)], 26, 'waxed_oxidized_copper_bars').fill(28, 25, 3, 28, 25, 6, 'smooth_quartz')
    k.rail([(26, 9), (26, 0), (36, 0), (36, 9)], 26, 'waxed_oxidized_copper_bars').air(27, 1, 3, 27, 3, 4).fill(26, 4, 2, 26, 4, 5, 'waxed_oxidized_cut_copper_slab[type=bottom]')
    for y in (4, 14):
        k.set(33, y, 3, 'dark_oak_planks').set(33, y - 1, 3, HANG)
    k.table(30, 1, 5, 3, 1, 'dark_oak', things=('candle[candles=2,lit=true]',)).crates(32, 1, 5, 3, spread=1)
    k.set(30, 26, 5, 'dark_oak_stairs[facing=north]').set(32, 26, 5, 'dark_oak_stairs[facing=north]').loot(34, 26, 8, 'west').set(27, 26, 8, 'waxed_oxidized_copper').set(27, 27, 8, 'lantern').set(28, 26, 8, 'barrel[facing=up]')
    # In front, up a stair of its own, the chair where the whole wall comes to a point.
    k.fill(28, 11, 17, 34, 11, 24, {'smooth_quartz': 3, 'calcite': 1}).fill(28, 10, 17, 34, 10, 24, 'waxed_exposed_cut_copper')
    for x in (28, 34):
        for z in (17, 24):
            k.fill(x, 0, z, x, 9, z, PILLAR).fill(x - 1, 0, z - 1, x + 1, 0, z + 1, FOOT).set(x, 1, z, 'quartz_bricks')
        k.line((x, 1, 17), (x, 9, 24), 'waxed_oxidized_copper')
    k.line((28, 1, 17), (34, 9, 17), 'waxed_oxidized_copper')
    k.flight(30, 1, 35, 'north', 11, 3, 'smooth_quartz_stairs', under=WALL, rail='polished_calcite_brick_wall')
    k.rail([(29, 24), (28, 24), (28, 17), (34, 17), (34, 24), (33, 24)], 12, 'waxed_oxidized_copper_bars').chair(31, 12, 20, 'north', 'dark_oak_stairs').rug(29, 19, 33, 22, 12, 'brown')
    for sgn in (-1, 1):
        tube(k, (31 + sgn * 2, 13, 20), (31 + sgn * 2, 14.5, 18), 0.6, 'waxed_copper_block', None)
        tube(k, (31 + sgn * 2, 15, 18), (31 + sgn * 3.4, 16.5, 12.5), 0.7, BRASS, 'air', r2=2.9, bell=1.6)
        k.set(31 + sgn * 2, 12, 20, 'note_block').set(31 + sgn * 2, 13, 20, 'waxed_copper_block')
    k.note(33, 12, 22, 'The First Ear', 'Sit in the chair. Whatever you hear is about nine miles off and has not noticed you.', 'It was built to hear aircraft. We have never had aircraft. We do have something that goes over at four in the morning and does not use the sky.',
           'After the dishes came nobody used the wall. It went on working. Walls do.', facing='west').loot(29, 12, 22, 'east', kind='barrel')
    # Rows for the ones who were waiting their turn.
    for r in (13, 16):
        for deg in range(28, 153, 9):
            x, z = round(31 + math.cos(math.radians(deg)) * r * 1.35), round(22 + math.sin(math.radians(deg)) * r * 0.9)
            if abs(x - 31) > 4 and z < 44:
                k.soft(x, 0, z, YARD).set(x, 1, z, 'dark_oak_stairs[facing=south]')
    k.path([(31, 45), (31, 36)], 4, {'smooth_quartz': 2, 'calcite': 3, 'cc:rock_salt': 1}).path([(8, 38), (3, 20), (12, 4), (25, 3)], 2, {'smooth_quartz': 1, 'calcite': 3, 'cc:rock_salt': 2})
    for x, z in ((26, 38), (36, 38), (8, 34), (54, 34)):
        k.soft(x, 0, z, YARD).lamp(x, 1, z, 4, 'waxed_oxidized_copper_bars', foot='quartz_bricks')
    k.rock(56, 1, 6, 3, {'cc:rock_salt': 3, 'cc:salt_crust': 2}).rock(8, 1, 42, 2.4, 'cc:rock_salt').rubble(12, 26, 4, FOOT).rubble(50, 25, 3.4, FOOT)
    k.stand(23, 1, 31, yaw=180, look='pipeglass').scatter(2, 14, 59, 44, 1, ['brown_carpet', 'black_carpet'], 0.01, on=('salt_crust', 'calcite', 'rock_salt'))
    k.done()


def draw(c):
    dish_hut(c)
    tape_library(c)
    pipe_hall(c)
    sounding_floor(c)
    listening_wall(c)
