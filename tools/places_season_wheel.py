"""The other half of copy B8: the farmhouse the weather came through and the Almanac's sundial. Drawn by places_season.py."""

import math

from craft import DIRS, Craft
from joinery import corbel, field, laid, ragged, umbrella
from places_season import FIRE, RUBBLE, STONE, WINTER, YEAR, drift, wave

COLD = {'light_gray_terracotta': 3, 'white_terracotta': 3, 'calcite': 1}
WARM = {'white_terracotta': 3, 'smooth_sandstone': 2, 'birch_planks': 1}


# the house in the drift

def drift_house(c):
    k = Craft(c.build('season_drift_house', (60, 54, 47), 'a farmhouse the wall of weather came through in the night: snowed up to the bedroom windows on one side of it, sunburnt on the other, with a tunnel the family dug to get from the kitchen to the parlour'))
    x0, x1, z0, z1 = 10, 48, 15, 31

    def land(x, z):
        if ragged(k, x, z, 6, 0.4) < 0:
            return None
        return 0, WINTER if x < 25 else {'cc:sunbaked_loam': 3, 'smooth_sandstone': 2, 'grass_block': 1}
    field(k, land)
    k.fill(x0, 0, z0, x1, 0, z1, {'oak_planks': 4, 'spruce_planks': 1})
    for a, b, main, log in ((x0, 24, COLD, 'spruce_log'), (25, x1, WARM, 'stripped_birch_log')):
        cold = main is COLD
        for z, face in ((z0, 'north'), (z1, 'south')):
            def light(x, y, z, bay, face=face, cold=cold):
                for yy in (2, 9):
                    k.window(x, yy, z, face, 2, 3, glass='glass_pane' if cold else k.rng.choice(('air', 'glass_pane')), sill='spruce_stairs' if cold else 'birch_stairs', shutters='spruce_trapdoor' if cold else 'birch_trapdoor')
            k.wall(a, z, b, z, 1, 14, face, main, pier=log + '[axis=y]', every=5)
            k.fill(a, 1, z, b, 1, z, RUBBLE if cold else {'cut_sandstone': 2, 'smooth_sandstone': 1}).fill(a, 7, z, b, 7, z, log + '[axis=x]').fill(a, 14, z, b, 14, z, log + '[axis=x]')
            k.wall(a, z, b, z, 1, 0, face, main, every=5, window=light)
    for x, main, log, face in ((x0, COLD, 'spruce_log', 'west'), (x1, WARM, 'stripped_birch_log', 'east')):
        cold = main is COLD
        k.wall(x, z0, x, z1, 1, 14, face, main, pier=log + '[axis=y]', every=5)
        k.fill(x, 1, z0, x, 1, z1, RUBBLE if cold else {'cut_sandstone': 2, 'smooth_sandstone': 1}).fill(x, 7, z0, x, 7, z1, log + '[axis=z]').fill(x, 14, z0, x, 14, z1, log + '[axis=z]')

        def light(x, y, z, bay, face=face, cold=cold):
            for yy in (2, 9):
                k.window(x, yy, z, face, 2, 3, glass='glass_pane' if cold else 'air', sill='spruce_stairs' if cold else 'birch_stairs')
        k.wall(x, z0, x, z1, 1, 0, face, main, every=5, window=light)
    k.fill(x0 + 1, 7, z0 + 1, 24, 7, z1 - 1, 'spruce_planks').fill(25, 7, z0 + 1, x1 - 1, 7, z1 - 1, 'birch_planks').fill(x0 + 1, 14, z0 + 1, 24, 14, z1 - 1, 'spruce_planks').fill(25, 14, z0 + 1, x1 - 1, 14, z1 - 1, 'birch_planks')
    k.beams(x0 + 1, z0 + 1, 24, z1 - 1, 6, 'stripped_spruce_log', 4).beams(25, z0 + 1, x1 - 1, z1 - 1, 6, 'stripped_birch_log', 4)
    # Its roof, dark under snow on this side and bleached with holes in it on that.
    k.gable(x0, z0, 24, z1, 15, 'dark_oak_stairs', {'spruce_planks': 1}, axis='x', over=2)
    k.gable(25, z0, x1, z1, 15, 'birch_stairs', {'birch_planks': 2, 'smooth_sandstone': 1}, axis='x', over=2)
    for x in range(x0 - 2, 26):
        for z in range(z0 - 2, z1 + 3):
            y = next((yy for yy in range(28, 12, -1) if not k.empty(x, yy, z)), None)
            if y and math.sin(x * 0.7) + math.cos(z * 0.9 + x * 0.3) > -0.9:
                k.set(x, y + 1, z, 'snow_block')
                if k.rng.random() < 0.6:
                    k.set(x, y + 2, z, 'snow[layers=%d]' % k.rng.randint(1, 6))
        for z in (z0 - 2, z1 + 2):
            for j in range(k.rng.choice((0, 0, 1, 2, 4))):
                k.soft(x, 12 - j, z, 'packed_ice')
    for u, v, r in ((34, 18, 1.9), (43, 27, 2.3), (38, 20, 1.4)):
        for x in range(int(u - r), int(u + r) + 2):
            for z in range(int(v - r), int(v + r) + 2):
                if math.hypot(x - u, z - v) < r:
                    k.air(x, 15, z, x, 27, z)
    # A chimney whose smoke froze on the way up.
    k.fill(14, 1, 22, 16, 31, 24, {'bricks': 4, 'cobblestone': 1})
    k.chimney(14, 22, 26, 31, {'bricks': 4, 'cobblestone': 1}, w=3, cap='brick_stairs', smoke=False)
    for dx, dy, dz, r in ((0, 1, 0, 1.4), (-1, 4, 0, 1.9), (-2, 7, 1, 2.4), (-4, 10, 1, 2.9), (-6, 13, 0, 3.3), (-9, 16, 0, 2.6)):
        k.ball(15 + dx, 31 + dy, 23 + dz, r, {'white_wool': 3, 'packed_ice': 1, 'snow_block': 2}, rough=0.3)
    # The winter kitchen: breakfast for four, set hard, by a hearth with the fire still in.
    k.air(16, 1, 23, 16, 2, 23).set(15, 1, 23, 'campfire[lit=true]').air(15, 2, 23, 15, 2, 23).fill(17, 3, 22, 17, 3, 24, 'spruce_slab[type=top]').set(17, 4, 22, 'white_candle[candles=2]').set(17, 4, 24, 'decorated_pot')
    laid(k, 13, 1, 17, 4, 2, 'spruce', 'spruce_stairs', 'cccpcpec', 'light_blue')
    k.set(14, 2, 17, 'cake').set(15, 2, 18, 'packed_ice')
    k.stove(11, 1, 28, 'east', pipe=5, kind='smoker').set(11, 1, 27, 'barrel[facing=east]').set(11, 1, 29, 'barrel[facing=up]').set(11, 1, 26, 'cauldron').set(11, 3, 26, 'spruce_slab[type=top]').set(11, 4, 26, 'decorated_pot').set(11, 3, 27, 'spruce_slab[type=top]')
    k.stand(18, 1, 17, yaw=30, look='plate').chandelier(15, 5, 19, drop=1)
    for x, z in ((18, 25), (19, 25), (11, 16), (12, 16), (11, 17), (19, 16), (18, 16), (19, 17)):
        k.soft(x, 1, z, 'snow_block').soft(x, 2, z, 'snow[layers=%d]' % k.rng.randint(1, 7))
    # Up to the beds, all of them pushed round the chimney.
    k.flight(19, 1, 28, 'west', 7, 2, 'spruce_stairs')
    k.air(12, 7, 27, 18, 9, 28).rail([(12, 26), (19, 26)], 8, 'spruce_fence').rail([(19, 26), (19, 28)], 8, 'spruce_fence')
    k.fill(11, 7, 26, 11, 7, 30, 'spruce_planks')
    for x, z, w, col in ((13, 20, 'south', 'red'), (15, 20, 'south', 'blue'), (17, 20, 'south', 'green'), (19, 23, 'west', 'yellow')):
        k.bed(x, 8, z, w, col)
    k.set(12, 8, 20, 'barrel[facing=up]').set(12, 9, 20, 'candle[candles=3,lit=true]').set(18, 8, 24, 'barrel[facing=up]').rug(12, 17, 18, 19, 8, 'brown', 'white').chandelier(16, 13, 18, drop=1)
    for x, z in ((11, 22), (11, 23), (11, 21), (12, 22), (12, 23)):
        k.set(x, 8, z, 'snow_block').set(x, 9, z, 'snow[layers=%d]' % k.rng.randint(1, 3))
    # The parlour in the sun: curtains gone, sand on the rug and something growing in the corner that likes it.
    k.rug(33, 19, 40, 24, 1, 'yellow', 'orange', 'red')
    k.fill(33, 1, 26, 37, 1, 26, 'birch_stairs[facing=south]').set(32, 1, 26, 'birch_planks').set(38, 1, 26, 'birch_planks').table(34, 1, 23, 3, 1, 'birch', things=('flower_pot',))
    k.shelves(47, 1, 30, 'west', 3, 3).set(47, 1, 27, 'barrel[facing=up]').set(47, 2, 27, 'potted_dead_bush').set(31, 1, 17, 'cauldron').set(35, 1, 16, 'cauldron')
    k.set(46, 0, 17, 'sand').fill(46, 1, 17, 46, 3, 17, 'cactus').set(46, 4, 17, 'cactus_flower')
    for x, z in ((43, 29), (44, 29), (45, 29), (44, 30), (45, 30), (46, 30), (43, 30), (42, 30), (46, 29)):
        k.set(x, 1, z, 'smooth_sandstone_slab[type=bottom]' if k.rng.random() < 0.5 else 'smooth_sandstone')
    k.chandelier(37, 5, 21, drop=1).stand(41, 1, 17, yaw=0, look='four_quarters')
    k.note(41, 1, 22, 'A Letter, Not Sent', 'Dear Mother,\n\nIt snowed in the kitchen this morning and by lunch it was too hot to sit in the parlour.',
           'I have stopped taking my coat off. I have stopped putting it on. I just carry it about.\n\nThe garden is doing very well. All of it at once.', facing='west')
    # Nobody could sleep over the parlour for the heat, so the beds went out on the terrace and the rest went up in the loft.
    k.fill(x1 + 1, 7, 18, x1 + 7, 7, 28, 'birch_planks').air(x1, 8, 21, x1, 10, 25).air(x1 + 1, 8, 21, x1 + 1, 10, 25)
    for z in (18, 23, 28):
        k.fill(x1 + 7, 1, z, x1 + 7, 6, z, 'stripped_birch_log[axis=y]').set(x1 + 6, 6, z, 'birch_stairs[facing=east,half=top]')
    k.rail([(x1 + 2, 18), (x1 + 7, 18), (x1 + 7, 28), (x1 + 2, 28)], 8, 'birch_fence')
    for z in (20, 22, 24):
        k.bed(x1 + 4, 8, z, 'east', 'white')
    umbrella(k, x1 + 3, 8, 26, 4, 3, 'yellow_wool', 'white_wool')
    k.crates(41, 8, 17, 5).set(45, 8, 28, 'barrel[facing=up]').set(44, 8, 28, 'decorated_pot').rug(35, 20, 40, 24, 8, 'orange', 'yellow').desk(36, 8, 29, 'north', 3, 'birch', things=('flower_pot', 'yellow_candle[candles=2]', 'flower_pot'))
    k.ladder(43, 30, 8, 14, 'north').air(43, 15, 30, 43, 16, 30).crates(38, 15, 20, 7, spread=3).set(45, 15, 21, 'lantern').set(33, 15, 23, 'lantern')
    k.loot(46, 15, 23, 'west').loot(46, 15, 22, 'west', kind='barrel')
    k.note(44, 15, 25, 'Rules of the House', 'Snow stays in the kitchen.\n\nSand stays in the parlour.\n\nWhoever goes through the hole wipes their feet at both ends.',
           'Bedtime is when it is dark on your own side.\n\nIf the wall makes a noise, say good night to it. It likes that.', facing='west')
    # The awning along the summer front, two chairs under it and the washing that dries as it is hung.
    for x in range(31, x1 + 1):
        for i in range(4):
            k.set(x, 6 - (i + 1) // 2, z0 - 2 - i, 'yellow_wool' if x // 2 % 2 else 'white_wool')
    for x in (31, 37, 43, x1):
        k.fill(x, 1, z0 - 5, x, 3, z0 - 5, 'birch_fence')
    k.fill(31, 0, z0 - 6, x1 + 1, 0, z0 - 1, {'birch_planks': 3, 'smooth_sandstone': 1}).chair(35, 1, z0 - 4, 'north', 'birch_stairs').chair(42, 1, z0 - 4, 'north', 'birch_stairs')
    k.set(36, 1, z0 - 4, 'birch_fence').set(36, 2, z0 - 4, 'orange_carpet').set(41, 1, z0 - 4, 'cauldron')
    k.fill(33, 1, 38, 33, 4, 38, 'birch_fence').fill(45, 1, 38, 45, 4, 38, 'birch_fence').fill(34, 4, 38, 44, 4, 38, 'birch_fence')
    for x, col in ((35, 'red'), (36, 'red'), (38, 'white'), (39, 'white'), (40, 'white'), (42, 'light_blue'), (43, 'light_blue')):
        k.fill(x, 2, 38, x, 3, 38, col + '_wool')
    wave(k, 25, 1, 45, 48, 8, lip=8, thick=3.0, seed=2.1, gap=lambda x, y, z: (x < 20 or x > 29) and y < 15 and z0 <= z <= z1)
    # Doors: the cold one at the end of a trench, the warm one standing open.
    k.air(17, 1, z0 - 1, 18, 3, z0).door(17, 1, z0, 'north', 'spruce_door', double=True, opened=True).air(38, 1, z0 - 1, 39, 3, z0).door(38, 1, z0, 'north', 'birch_door', double=True, opened=True)
    # The holes they dug through it, one down here and one between the bedrooms.
    k.air(18, 1, 21, 32, 3, 22).air(18, 8, 24, 33, 10, 25).fill(20, 0, 21, 29, 0, 22, 'spruce_planks').fill(20, 7, 24, 30, 7, 25, 'spruce_planks')
    for x in (20, 24, 28):
        for z in (20, 23):
            k.fill(x, 1, z, x, 3, z, 'stripped_spruce_log[axis=y]')
        k.fill(x, 4, 20, x, 4, 23, 'stripped_spruce_log[axis=z]')
    for x, y, z in ((22, 3, 21), (26, 3, 22), (25, 10, 24)):
        k.set(x, y + 1, z, 'packed_ice').set(x, y, z, 'lantern[hanging=true]')
    # What it carried off with it: a bath and the ends of the beams.
    for a, b in (((29, 17, 20), (34, 20, 18)), ((30, 22, 27), (36, 24, 29)), ((20, 19, 26), (17, 23, 28)), ((29, 28, 14), (33, 31, 12))):
        k.line(a, b, 'stripped_oak_log[axis=x]')
    k.fill(31, 26, 21, 33, 26, 22, 'smooth_quartz').fill(29, 26, 21, 30, 26, 22, 'cc:pressed_gale')
    for z in (21, 22):
        k.set(33, 27, z, 'quartz_stairs[facing=east]').set(31, 27, z, 'quartz_stairs[facing=west]')
    # Snow against the west end to the bedroom sill, and the trench to the door.
    drift(k, 6, 23, 8, 8)
    drift(k, 11, 38, 7, 4)
    drift(k, 11, 8, 6, 3)
    k.air(x0 - 1, 9, 22, x0, 11, 24)
    k.air(17, 1, 2, 18, 5, z0 - 1).path([(17.5, 1), (17.5, z0 - 1)], 2, {'gravel': 2, 'dirt_path': 1})
    for z in range(4, z0 - 1):
        for x in (16, 19):
            k.fill(x, 1, z, x, 2, z, 'snow_block').set(x, 3, z, 'snow[layers=%d]' % k.rng.randint(1, 6))
    k.path([(38.5, 2), (38.5, z0 - 6)], 2, {'dirt_path': 3, 'smooth_sandstone': 1}).lamp(20, 1, 3, 4, arm='west')
    # The garden, all of it at once.
    for i, (soil, crop) in enumerate((('farmland[moisture=7]', 'wheat[age=7]'), ('moss_block', 'pink_tulip'), ('cc:leafmould', 'pumpkin'), ('snow_block', 'snow[layers=3]'))):
        k.fill(32 + i * 5, 0, 41, 35 + i * 5, 0, 43, soil)
        for x in range(32 + i * 5, 36 + i * 5):
            for z in range(41, 44):
                k.set(x, 1, z, crop if k.rng.random() < (0.85 if i != 2 else 0.35) else 'air')
    k.tree(55, 1, 8, 7, 'stripped_oak_log', '', 3, 'dead').tree(5, 1, 9, 9, 'spruce_log', 'spruce_leaves', 2.6, 'tall').tree(19, 1, 41, 8, 'spruce_log', 'spruce_leaves', 2.4, 'tall')
    k.scatter(26, 0, 59, 46, 1, ['short_dry_grass', 'dead_bush', 'tall_dry_grass'], 0.08, on=('sunbaked_loam', 'smooth_sandstone', 'grass_block'))
    k.scatter(0, 0, 25, 46, 1, ['snow[layers=1]', 'snow[layers=2]', 'snow[layers=4]'], 0.6, on=('snow_block', 'rime_turf'))
    k.done()


# the Almanac's wheel

ACCENT = ('pink_terracotta', 'yellow_terracotta', 'orange_terracotta', 'packed_ice')
TEETH = {'waxed_weathered_cut_copper': 3, 'waxed_oxidized_cut_copper': 2}
BLADE = {'polished_deepslate': 5, 'deepslate_bricks': 2, 'cracked_deepslate_bricks': 1}
EDGE = {'waxed_cut_copper': 3, 'waxed_exposed_cut_copper': 1}


def almanac_wheel(c):
    k = Craft(c.build('season_almanac_wheel', (105, 60, 105), 'the Almanac keeps the year on a sundial a hundred blocks across: twelve months in towers round the rim, a blade as tall as a church to throw the hour and the way down under the last month of all'))
    m = 52

    def turn(x, z):
        """How far round the year a spot is, 0 to 12. The last month stands in the south."""
        return ((math.degrees(math.atan2(z - m, x - m)) - 105) % 360) / 30
    # The floor and its seats. Nothing on the floor is higher than a petal.
    for x in range(105):
        for z in range(105):
            r = math.hypot(x - m, z - m)
            if r > 47.4:
                continue
            t = turn(x, z)
            seam = min(t % 3, 3 - t % 3) * math.pi / 6 * r
            q = int(t // 3) % 4
            if r <= 3.3:
                k.set(x, 0, z, 'gold_block' if r <= 1.3 else 'smooth_quartz')
            elif r <= 26.4:
                k.set(x, 0, z, 'cc:pressed_gale' if seam < 1.2 or 13.4 < r < 14.5 else YEAR[q])
            elif r <= 28.5:
                k.set(x, 0, z, 'gold_block' if abs(t % 1 - 0.5) * math.pi / 6 * r < 0.6 else {'polished_andesite': 4, 'andesite': 1})
            elif r <= 37.5:
                if seam < 3.3:
                    k.set(x, 0, z, {'cc:pressed_gale': 2, 'stone_bricks': 1})
                    continue
                y = 1 + int((r - 28.5) // 3)
                k.fill(x, 0, z, x, y, z, STONE)
                if (r - 28.5) % 3 < 1.05:
                    k.set(x, y, z, 'stone_brick_stairs[facing=%s]' % max(DIRS, key=lambda w: DIRS[w][0] * (x - m) + DIRS[w][1] * (z - m)))
                elif k.rng.random() < 0.3:
                    k.set(x, y, z, YEAR[q])
            elif r <= 43.4:
                k.set(x, 0, z, {'stone_bricks': 3, 'polished_andesite': 1, 'cobblestone': 1})
            else:
                tooth = math.degrees(math.atan2(z - m, x - m)) % 7.5 < 3.75
                if r <= 45.3 or tooth:
                    k.set(x, 0, z, TEETH)
                    if tooth and r > 44.4:
                        k.set(x, 1, z, TEETH)
    # The arcade that joins the months, with the walk along its top.
    for x in range(5, 100):
        for z in range(5, 100):
            r = math.hypot(x - m, z - m)
            if not 38.5 < r <= 42.5:
                continue
            t = turn(x, z)
            u, q = min(t % 1, 1 - t % 1) * 2, int(t // 3) % 4
            edge = r > 41.5 or r <= 39.5
            for y in range(1, 12):
                if u < 0.62 and y < 4 + 5.6 * math.sqrt(max(0, 1 - (u / 0.62) ** 2)) or not edge and y < 9 and u < 0.8:
                    continue
                k.set(x, y, z, ACCENT[q] if y == 10 and edge else STONE)
            if edge:
                k.set(x, 12, z, 'stone_brick_wall' if (x + z) % 2 else 'stone_bricks')
    # Twelve towers: a room for each month on the walk and what the month is known for on the roof.
    for i in range(12):
        a = math.radians(120 + 30 * i)
        x, z, q = round(m + 40.5 * math.cos(a)), round(m + 40.5 * math.sin(a)), i // 3
        if i in (5, 11):
            continue
        h = 18 + i * 5 % 4
        k.fill(x - 3, 0, z - 3, x + 3, h, z + 3, STONE)
        for sx, sz in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
            k.fill(x + sx, 1, z + sz, x + sx, h, z + sz, 'polished_andesite')
        k.ring(x - 3, 10, z - 3, x + 3, 10, z + 3, ACCENT[q]).air(x - 2, 12, z - 2, x + 2, 15, z + 2)
        corbel(k, x - 3, z - 3, x + 3, z + 3, h - 1, 'stone_brick_stairs')
        k.fill(x - 4, h, z - 4, x + 4, h, z + 4, {'polished_andesite': 3, 'andesite': 1})
        for sx, sz in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
            k.set(x + sx, h + 1, z + sz, 'stone_brick_wall').set(x + sx, h + 2, z + sz, 'lantern')
        for d in DIRS:
            # A doorway where the walk goes in and out, an arch at its foot where the ground does, a window on the other sides.
            fx, fz = k.way(d, 3)
            out = abs(math.hypot(x + fx - m, z + fz - m) - 40.5) < 2.3
            for j in (-1, 0, 1):
                wx, wz = k.way(d, 3, j)
                if out:
                    k.air(x + wx, 12, z + wz, x + wx, 14, z + wz)
                    for n in (4, 5):
                        ox, oz = k.way(d, n, j)
                        k.air(x + ox, 12, z + oz, x + ox, 14, z + oz).soft(x + ox, 11, z + oz, 'stone_bricks')
                elif j == 0:
                    k.fill(x + wx, 13, z + wz, x + wx, 14, z + wz, 'glass_pane').fill(x + wx, 5, z + wz, x + wx, 7, z + wz, 'iron_bars')
        month(k, i, x, h + 1, z)
        room(k, i, x, 12, z)
    lookout(k, m, *gnomon(k, m))
    last_month(k, m)
    winder(k)
    k.note(m + 6, 1, m - 27, 'The Almanac, Page One', 'Tomorrow: as today.\n\nThe day after: as today.\n\nThe day after that: see tomorrow.', facing='south')
    k.scatter(m - 26, m - 26, m + 26, m + 26, 1, ['pink_petals[flower_amount=3]', 'pink_petals[flower_amount=2]'], 0.05, on=('moss_block',))
    k.scatter(m - 26, m - 26, m + 26, m + 26, 1, ['leaf_litter[segment_amount=2]', 'leaf_litter[segment_amount=4]'], 0.08, on=('leafmould', 'podzol'))
    k.lair((m, 1, m), (m, 1, m + 39))
    k.done()


def month(k, i, x, y, z):
    """What stands on the roof of a month."""
    if i == 0:
        k.tree(x, y, z, 6, 'cherry_log', 'cherry_leaves', 3.4)
    elif i == 1:
        k.disc(x, y, z, 2, 'hay_block[axis=y]').disc(x, y + 1, z, 2, 'hay_block[axis=y]')
        for yy in (y + 1, y + 2):
            k.disc(x, yy, z, 3, {'hay_block[axis=x]': 2, 'stripped_oak_wood[axis=x]': 1, 'hay_block[axis=z]': 1}, inner=3)
        for a, b in ((-1, 0), (1, 1), (1, -1)):
            k.ball(x + a, y + 3, z + b, 1.1, {'light_blue_terracotta': 2, 'white_terracotta': 1}, squash=1.3)
    elif i == 2:
        umbrella(k, x, y, z, 6, 4, 'light_blue_wool', 'white_wool')
    elif i == 3:
        for j, r in enumerate((3, 3, 3, 2.6, 2.2, 1.4, 0.6)):
            k.disc(x, y + j, z, r, 'honeycomb_block' if j % 2 else 'hay_block[axis=y]')
        k.set(x + (3 if x < 52 else -3), y + 1, z, 'black_terracotta')
    elif i == 4:
        k.fill(x, y, z, x, y + 3, z, 'cut_copper')
        for a in range(8):
            u, v = math.cos(a * math.pi / 4), math.sin(a * math.pi / 4)
            for d in (4, 5):
                k.set(x + u * d, y + 8 + v * d, z, 'gold_block' if a % 2 else 'yellow_terracotta')
        for u in range(-3, 4):
            for v in range(-3, 4):
                if math.hypot(u, v) < 3.4:
                    k.set(x + u, y + 8 + v, z, 'shroomlight' if math.hypot(u, v) < 2 else 'gold_block')
        k.set(x, y + 4, z, 'gold_block')
    elif i == 6:
        k.ball(x, y + 3, z, 3.3, {'red_terracotta': 4, 'red_wool': 1}).fill(x, y + 6, z, x, y + 7, z, 'dark_oak_log[axis=y]')
        for u, v in ((1, 7), (2, 7), (2, 8), (3, 8)):
            k.set(x + u, y + v, z, 'oak_leaves[persistent=true]')
    elif i == 7:
        k.ball(x, y + 3, z, 3.7, {'orange_terracotta': 2, 'pumpkin': 1, 'orange_wool': 1}, squash=0.85).fill(x, y + 6, z, x, y + 7, z, 'stripped_oak_log[axis=y]')
        s = 1 if x < 52 else -1
        for u, v in ((-2, 4), (2, 4), (-2, 2), (-1, 1), (0, 1), (1, 1), (2, 2), (0, 3)):
            d = next((n for n in range(4, 1, -1) if not k.empty(x + s * n, y + v, z + u)), None)
            if d:
                k.set(x + s * d, y + v, z + u, 'shroomlight')
    elif i == 8:
        k.tree(x, y, z, 8, 'dark_oak_log', '', 3.2, 'dead').set(x + 1, y + 7, z, 'red_poplar_leaves[persistent=true]').rubble(x, z, 3, FIRE, y=y, h=1)
    elif i == 9:
        s = -1 if x > 52 else 1
        k.ball(x, y + 2, z, 3.0, 'snow_block').ball(x, y + 6, z, 2.2, 'snow_block').ball(x, y + 9, z, 1.6, 'snow_block').ring(x - 2, y + 7, z - 2, x + 2, y + 7, z + 2, 'red_wool')
        k.fill(x - 2, y + 11, z - 2, x + 2, y + 11, z + 2, 'black_terracotta').fill(x - 1, y + 12, z - 1, x + 1, y + 13, z + 1, 'black_terracotta')
        k.set(x + s * 2, y + 9, z, 'orange_terracotta').set(x + s * 3, y + 9, z, 'orange_terracotta').set(x + s * 2, y + 10, z - 1, 'coal_block').set(x + s * 2, y + 10, z + 1, 'coal_block')
    elif i == 10:
        for a, b, h, r in ((0, 0, 14, 2.2), (-2, 1, 8, 1.5), (2, -1, 10, 1.5), (1, 2, 6, 1.3), (-1, -2, 7, 1.3)):
            for j in range(h):
                k.disc(x + a * (1 + j / h * 0.6), y + j, z + b * (1 + j / h * 0.6), r * (1 - j / h) + 0.2, {'packed_ice': 3, 'blue_ice': 2, 'snow_block': 1})


def room(k, i, x, y, z):
    """The month's own room on the walk, five by five with its middle left clear."""
    things = (
        ('potted_pink_tulip', 'moss_block', 'flowering_azalea', 'barrel[facing=up]'), ('hay_block', 'potted_dandelion', 'composter', 'bookshelf'), ('water_cauldron[level=3]', 'blue_wool', 'mossy_cobblestone', 'barrel[facing=up]'),
        ('beehive[facing=south]', 'honeycomb_block', 'bee_nest[facing=north]', 'barrel[facing=up]'), ('yellow_wool', 'cut_sandstone', 'potted_cactus', 'smooth_sandstone'), (), ('melon', 'barrel[facing=up]', 'composter', 'crafting_table'),
        ('pumpkin', 'jack_o_lantern[facing=south]', 'hay_block', 'barrel[facing=up]'), ('spruce_planks', 'cartography_table', 'dark_oak_log[axis=y]', 'potted_dead_bush'), ('snow_block', 'powder_snow_cauldron[level=3]', 'red_wool', 'barrel[facing=up]'),
        ('packed_ice', 'blue_ice', 'soul_lantern', 'snow_block'), ())[i]
    for (a, b), block in zip(((-2, -2), (2, -2), (-2, 2), (2, 2)), things):
        k.set(x + a, y, z + b, block)
        if not block.startswith(('potted', 'soul_lantern', 'flowering')) and 'cauldron' not in block:
            k.set(x + a, y + 1, z + b, k.rng.choice(('candle[candles=2,lit=true]', 'flower_pot', 'lantern', 'decorated_pot')))
    k.set(x, y + 3, z, 'lantern[hanging=true]').rug(x - 1, z - 1, x + 1, z + 1, y, ('pink', 'yellow', 'orange', 'white')[i // 3])


def gnomon(k, m):
    """The blade that throws the hour: two thin plates with a stair between them, up from outside the rim and across the walk, and a turret behind them for the rest of the climb.
    It stands on the rim and the seats and nowhere over the floor, so whoever fights there has the sky. Returns the height of the turret's floor and how far in its middle is."""
    mid, top = 20, 38

    def high(z):
        # One step a block, with a landing three deep where it crosses the walk.
        return z if z < 11 else 11 if z < 14 else min(z - 2, 14)

    def edge(z):
        return round(5 + 1.95 * (z - 1))
    k.drum(m, 0, 14, mid, 3, BLADE, inside=STONE).drum(m, 15, top - 1, mid, 3, BLADE)
    for y in range(3):
        k.disc(m, y, mid, 4, 'polished_andesite', inner=4)
    for y in (14, 24, 34):
        k.disc(m, y, mid, 3, 'waxed_cut_copper', inner=3)
    for z in range(1, 18):
        h = high(z)
        k.fill(m - 1, 0, z, m + 1, h - 1, z, BLADE)
        k.fill(m - 1, h, z, m + 1, h, z, 'stone_bricks' if 11 <= z < 14 or z == 17 else 'polished_deepslate_stairs[facing=south]')
        k.air(m - 1, h + 1, z, m + 1, 17 if z == 17 else edge(z) + 1, z)
        for x in (m - 2, m + 2):
            k.fill(x, 0, z, x, edge(z), z, BLADE).fill(x, edge(z - 1) + 1 if z > 1 else 4, z, x, edge(z), z, EDGE).set(x, edge(z) + 1, z, 'waxed_cut_copper_stairs[facing=south]')
    for x in (m - 1, m + 1):
        k.set(x, 17, 17, 'polished_andesite_stairs[facing=%s,half=top]' % ('west' if x < m else 'east'))
    # The walk goes through between the plates, over the landing.
    k.fill(m - 6, 11, 11, m + 6, 11, 13, 'stone_bricks').air(m - 6, 12, 11, m + 6, 15, 13)
    for x in (*range(m - 6, m - 2), *range(m + 3, m + 7)):
        k.set(x, 12, 10, 'stone_brick_wall').set(x, 12, 14, 'stone_brick_wall').soft(x, 11, 10, 'stone_bricks').soft(x, 11, 14, 'stone_bricks')
    for x in (m - 2, m + 2):
        k.fill(x, 16, 11, x, 16, 13, 'waxed_cut_copper').set(x, 15, 11, 'polished_andesite_stairs[facing=north,half=top]').set(x, 15, 13, 'polished_andesite_stairs[facing=south,half=top]')
    # Ribs on the plates, and portholes between the ribs that let the noon through.
    for z, foot in ((2, 0), (5, 0), (10, 0), (14, 12), (17, 0)):
        for x in (m - 3, m + 3):
            k.fill(x, foot, z, x, edge(z) - 4, z, 'polished_andesite').set(x, edge(z) - 3, z, 'polished_andesite_slab[type=bottom]')
    for cy, cz, r, web in ((13, 7.5, 1.6, 0), (21, 12, 1.6, 0), (29.5, 15.5, 1.1, 0), (5.4, 15, 1.9, 1)):
        for y in range(4, 34):
            for z in range(5, 17):
                d = math.hypot(y - cy, z - cz)
                for x in range(m - 2, m + 3) if web else (m - 2, m + 2):
                    if d < r:
                        k.air(x, y, z, x, y, z)
                    elif d < r + 1.1 and not k.empty(x, y, z):
                        k.set(x, y, z, 'waxed_cut_copper')
    for z in (3, 10, 15):
        for x in (m - 2, m + 2):
            k.set(x, high(z) + 2, z, 'shroomlight')
    # Slits in the turret at the height of somebody's eyes, all the way round the stair.
    for y in range(17, 35, 4):
        k.fill(m + 3, y, mid, m + 3, y + 1, mid, 'yellow_stained_glass_pane').fill(m, y + 1, mid + 3, m, y + 2, mid + 3, 'yellow_stained_glass_pane').fill(m - 3, y + 2, mid, m - 3, y + 3, mid, 'yellow_stained_glass_pane')
    return top, mid


def lookout(k, m, y, z):
    """The lookout on the turret, with the sun they fixed there so that it was always noon."""
    k.disc(m, y - 2, z, 4, 'polished_andesite', inner=4).disc(m, y - 1, z, 5, 'polished_andesite', inner=4)
    k.disc(m, y, z, 6, {'polished_andesite': 3, 'andesite': 1}).disc(m, y, z, 6, 'waxed_cut_copper', inner=6)
    k.spiral(m, z, 15, y, 'polished_deepslate_slab', 'waxed_cut_copper', r=2, turn=0.25)
    for yy in range(18, y, 6):
        k.set(m, yy, z, 'shroomlight')
    for a in range(-6, 7):
        for b in range(-6, 7):
            d = math.hypot(a, b)
            if 5.35 < d <= 6.35 or 2.35 < d <= 3.35 and not (b == -3 and a in (-1, 0)):
                k.set(m + a, y + 1, z + b, 'polished_blackstone_wall')
    for w in (-3, 3):
        k.fill(m + w, y + 1, z + 5, m + w, y + 6, z + 5, 'waxed_cut_copper')
    for u in range(-5, 6):
        for v in range(-5, 6):
            d = math.hypot(u, v)
            if d < 4.5:
                k.set(m + u, y + 9 + v, z + 5, 'shroomlight' if d < 1.6 else 'yellow_stained_glass' if d < 3.3 else 'gold_block')
    k.loot(m - 3, y + 1, z + 4, 'north').loot(m + 3, y + 1, z + 4, 'north')
    k.note(m, y + 1, z + 4, 'The Almanac, Last Page', 'It is all one day.\n\nI wrote it out three hundred and sixty five times so that it would look like more.',
           'They fixed the sun up here so that it would always be noon and the crews would never go home.\n\nThe crews went home. The sun is still here.', facing='north')


def last_month(k, m):
    """The gatehouse of the last month in the south: an ice cave with the way down in it and a candle on top that nobody lit."""
    z0, z1 = m + 32, m + 46
    k.fill(m - 7, 0, z0, m + 7, 15, z1, STONE)
    for a in (m - 7, m + 7):
        k.fill(a, 1, z0 - 1, a, 14, z0 - 1, 'polished_andesite').fill(a, 1, z1 + 1, a, 14, z1 + 1, 'polished_andesite')
    for a in (m - 3, m + 3):
        k.fill(a, 1, z1 + 1, a, 14, z1 + 1, 'polished_andesite')
    for zz in (z0 + 1, z0 + 5, z1 - 1):
        k.fill(m - 8, 1, zz, m - 8, 14, zz, 'polished_andesite').fill(m + 8, 1, zz, m + 8, 14, zz, 'polished_andesite')
    corbel(k, m - 7, z0, m + 7, z1, 14, 'stone_brick_stairs')
    k.fill(m - 8, 15, z0 - 1, m + 8, 15, z1 + 1, {'polished_andesite': 3, 'andesite': 1}).parapet(m - 8, z0 - 1, m + 8, z1 + 1, 16, 'stone_bricks', 'stone_brick_wall', every=2)
    # The cave: nine wide, ten high and rounded, open to the floor, in ice.
    for zz in range(z0 - 1, m + 44):
        for xx in range(m - 6, m + 7):
            for y in range(1, 13):
                d = math.hypot((xx - m) / 4.6, max(0, y - 5) / 5.4)
                if d <= 1 and zz < m + 43:
                    k.set(xx, y, zz, 'air')
                elif d < 1.32:
                    k.set(xx, y, zz, {'packed_ice': 4, 'blue_ice': 2, 'snow_block': 1})
        k.fill(m - 4, 0, zz, m + 4, 0, zz, {'packed_ice': 2, 'snow_block': 2, 'polished_andesite': 2})
    for xx, y, zz in ((m - 3, 8, z0 + 3), (m + 2, 9, z0 + 5), (m - 1, 10, z0 + 2), (m + 3, 8, z0 + 8), (m - 2, 9, z0 + 9)):
        for j in range(3):
            k.soft(xx, y + 1 - j, zz, 'packed_ice')
    for xx in (m - 4, m + 4):
        k.set(xx, 1, z0 + 2, 'soul_lantern').set(xx, 1, z0 + 9, 'soul_lantern')
    # The walk comes in at the sides and goes up a ladder to the roof and the candle.
    for s in (-1, 1):
        k.fill(m + s * 9, 11, m + 38, m + s * 8, 11, m + 41, 'stone_bricks').air(m + s * 9, 12, m + 38, m + s * 7, 14, m + 41).fill(m + s * 6, 12, m + 38, m + s * 6, 14, m + 41, STONE)
        k.ladder(m + s * 7, m + 41, 12, 15, 'north').fill(m + s * 7, 12, m + 42, m + s * 7, 15, m + 42, 'stone_bricks').air(m + s * 7, 16, m + 41, m + s * 7, 18, m + 41)
    for j in range(16):
        k.disc(m, 16 + j, m + 39, 3.2 if j else 4.4, {'white_wool': 2, 'smooth_quartz': 3, 'bone_block[axis=y]': 1})
    k.disc(m, 32, m + 39, 3.2, 'smooth_quartz', inner=3).fill(m, 32, m + 39, m, 34, m + 39, 'coal_block').set(m + 1, 35, m + 39, 'coal_block')
    for a, n in ((0.4, 6), (1.7, 9), (2.9, 4), (4.1, 11), (5.3, 7)):
        x, z = round(m + math.cos(a) * 4), round(m + 39 + math.sin(a) * 4)
        k.fill(x, 31 - n, z, x, 31, z, 'smooth_quartz')
    k.disc(m, 17, m + 39, 4.4, 'spruce_leaves[persistent=true]', inner=4).disc(m, 16, m + 39, 5, 'spruce_leaves[persistent=true]', inner=5)
    for a in range(6):
        k.set(m + math.cos(a * 1.047) * 5, 17, m + 39 + math.sin(a * 1.047) * 5, 'red_wool')


def winder(k):
    """The little wheel in the corner that turned the big one, its handle and the hut of whoever turned it."""
    k.wheel(15, 1, 15, 7, 'y', 'waxed_weathered_cut_copper', 'polished_andesite', hub='polished_andesite', teeth=14)
    k.fill(15, 0, 15, 15, 5, 15, 'polished_andesite').fill(11, 6, 15, 19, 6, 15, 'stripped_dark_oak_log[axis=x]').fill(15, 6, 11, 15, 6, 19, 'stripped_dark_oak_log[axis=z]')
    for x, z in ((11, 15), (19, 15), (15, 11), (15, 19)):
        k.fill(x, 4, z, x, 5, z, 'dark_oak_fence').set(x, 3, z, 'stripped_dark_oak_log[axis=x]')
    k.fill(1, 0, 1, 9, 0, 9, {'cobblestone': 2, 'stone_bricks': 1}).fill(2, 1, 2, 8, 4, 8, {'spruce_planks': 3, 'stripped_spruce_log[axis=y]': 1}).air(3, 1, 3, 7, 5, 7)
    k.gable(2, 2, 8, 8, 5, 'dark_oak_stairs', 'spruce_planks', axis='x')
    k.air(3, 5, 3, 7, 5, 7).air(8, 1, 5, 8, 2, 5).door(8, 1, 5, 'east', 'spruce_door').window(5, 2, 8, 'south', 2, 2).window(2, 2, 5, 'west', 2, 2)
    k.bed(3, 1, 4, 'north', 'gray').stove(7, 1, 3, 'south', pipe=5).set(3, 1, 7, 'barrel[facing=up]').set(3, 2, 7, 'candle[candles=2,lit=true]').set(5, 8, 5, 'lantern[hanging=true]')
    k.note(6, 1, 7, "The Winder's Slate", 'One turn of the little wheel is a week.\n\nI did the spring in a morning once, when they were in a hurry.', 'They stopped paying me in what I think was the autumn. I stopped turning.\n\nIt went on by itself.', facing='north')
    k.crates(5, 1, 11, 4).path([(9, 5), (11, 6), (24, 6)], 2, {'gravel': 2, 'dirt_path': 2})
