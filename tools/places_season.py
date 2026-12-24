"""The four places of copy B8, Every Season: the weather post under a wave of set wind, the tree that wears the whole year, the farmhouse the
weather came through and the sundial the Almanac keeps."""

import math

from craft import DIRS, Craft
from joinery import arc, cart, corbel, cup, field, hole, laid, picture, ragged, recess, sides_hip, umbrella, winding

STONE = {'stone_bricks': 6, 'andesite': 2, 'mossy_stone_bricks': 1, 'cobblestone': 1}
RUBBLE = {'cobblestone': 4, 'mossy_cobblestone': 2, 'andesite': 1}
SPRING = {'moss_block': 3, 'grass_block': 3}
SUMMER = {'smooth_sandstone': 3, 'cc:sunbaked_loam': 3, 'yellow_terracotta': 1}
AUTUMN = {'cc:leafmould': 4, 'orange_terracotta': 1, 'podzol': 2}
WINTER = {'snow_block': 4, 'cc:rime_turf': 2, 'packed_ice': 1}
YEAR = (SPRING, SUMMER, AUTUMN, WINTER)
PINK = {'cherry_leaves[persistent=true]': 4, 'flowering_azalea_leaves[persistent=true]': 1}
GREEN = {'oak_leaves[persistent=true]': 5, 'azalea_leaves[persistent=true]': 1}
FIRE = {'orange_poplar_leaves[persistent=true]': 3, 'red_poplar_leaves[persistent=true]': 2, 'yellow_poplar_leaves[persistent=true]': 1}


def season_at(dx, dz):
    """0 spring to 3 winter: spring lies south east of the middle, then the year runs round by the south west, as the Almanac's floor does."""
    return (0 if dz >= 0 else 3) if dx >= 0 else (1 if dz >= 0 else 2)


def wave(k, base, z0, z1, high, lean, lip=6, thick=4.0, seed=0.0, gap=None):
    """A wall of weather that runs along z and stands about to break towards the east. gap(x, y, z) leaves cells out of it."""
    def bed(y, z):
        b = (y + int(2 * math.sin(z * 0.2 + seed))) % 11
        return 'snow_block' if b == 5 else 'smooth_sandstone' if b == 8 else 'packed_ice' if b == 9 else 'cc:pressed_gale'
    for z in range(z0, z1 + 1):
        u = min(z - z0, z1 - z)
        h = high * min(1.0, 0.18 + u / 9) * (0.93 + 0.07 * math.sin(z * 0.55 + seed))
        for y in range(int(h) + 1):
            t = y / max(1, h)
            mid = base + lean * t ** 2.2
            w = thick * (1 - 0.72 * t) + 0.9 + 0.7 * math.sin(z * 0.6 + y * 0.45 + seed)
            for x in range(math.floor(mid - w), math.floor(mid + w * 0.7) + 1):
                if not gap or not gap(x, y, z):
                    k.set(x, y, z, bed(y, z))
        r = min(lip, h * 0.22)
        if u > 3:
            # The crest goes over and comes down in front, foam on its edge and ice under it.
            for a in range(100, -36, -11):
                t = (100 - a) / 135
                x, y = base + lean + r * 0.55 + r * math.cos(math.radians(a)), h - r + r * math.sin(math.radians(a))
                for q in range(-1, 2):
                    for v in range(-1, 2):
                        if abs(q) + abs(v) < (2 if t < 0.75 else 1) and (not gap or not gap(round(x + q), round(y + v), z)):
                            k.set(x + q, y + v, z, {'snow_block': 2, 'white_wool': 2, 'cc:pressed_gale': 1} if t > 0.55 else bed(int(y), z))
                if t > 0.6 and k.rng.random() < 0.22:
                    for j in range(2, 2 + k.rng.randint(1, 3)):
                        if not gap or not gap(round(x), round(y - j), z):
                            k.soft(x, y - j, z, 'packed_ice')
    return k


def drift(k, cx, cz, r, h, y=1):
    k.mound(cx, cz, r, h, {'snow_block': 5, 'packed_ice': 1}, y=y)
    for x in range(int(cx - r), int(cx + r) + 1):
        for z in range(int(cz - r), int(cz + r) + 1):
            if math.hypot(x - cx, z - cz) < r * 1.05:
                for yy in range(y + h, y - 1, -1):
                    if k.get(x, yy - 1, z) == 'snow_block' and k.empty(x, yy, z):
                        k.set(x, yy, z, 'snow[layers=%d]' % k.rng.choice((1, 2, 3, 5)))
                        break
    return k


# the weather post

def weather_post(c):
    k = Craft(c.build('season_weather_post', (52, 62, 47), 'the weather post that logged four years in one week: a tower with a season on each side of it, its wind cups still up and a wall of set wind standing over its back'))
    mx, mz = 29, 24
    # The yard, a season to a corner, under the wave that has not broken yet.
    def yard(x, z):
        if ragged(k, x, z, 6, 1.0) < 0:
            return None
        q = {(True, False): SPRING, (True, True): SUMMER, (False, True): AUTUMN, (False, False): WINTER}[(x >= mx, z >= mz)]
        return 0, q
    field(k, yard)
    wave(k, 5, 2, 44, 44, 9, lip=8, thick=3.4, seed=0.7, gap=lambda x, y, z: x > 20 and y < 38)
    # The tower, two stones thick with a bay between its piers.
    k.fill(23, 0, 18, 35, 24, 30, STONE).air(25, 1, 20, 33, 23, 28)
    def lights(out):
        def one(x, y, z, bay):
            for yy, h in ((y + 2, 3), (y + 10, 3), (y + 18, 3)):
                if yy < y + 5 and (out == 'east' or out == 'north' and x == mx):
                    continue
                recess(k, x, yy, z, out, 2, h, sill='stone_brick_stairs', lintel='stone_brick_stairs', shutters='spruce_trapdoor' if yy > y + 5 else None)
        return one
    for (a, b, d, e, out) in ((23, 18, 35, 18, 'north'), (23, 30, 35, 30, 'south'), (23, 18, 23, 30, 'west'), (35, 18, 35, 30, 'east')):
        k.wall(a, b, d, e, 1, 24, out, STONE, pier={'polished_andesite': 3, 'andesite': 1}, every=4, plinth='polished_andesite', foot='stone_brick_slab', window=lights(out))
        for y in (8, 16):
            ox, oz = DIRS[out]
            for i in range(13):
                x, z = (a + i, b) if a != d else (a, b + i)
                k.soft(x + ox, y, z + oz, 'stone_brick_slab[type=top]')
    for y in (8, 16, 24):
        k.fill(25, y, 20, 33, y, 28, 'spruce_planks')
        k.beams(25, 20, 33, 28, y - 1, 'stripped_spruce_log', 4)
    # The stair in its own turret on the west corner, all the way to the gallery.
    k.drum(24, 0, 23, 27, 3, STONE)
    k.disc(24, 0, 27, 3, STONE)
    corbel(k, 23, 18, 35, 30, 22, 'stone_brick_stairs')
    k.fill(21, 23, 16, 37, 23, 32, STONE).fill(21, 24, 16, 37, 24, 32, 'spruce_planks')
    k.ring(21, 24, 16, 37, 24, 32, 'stripped_spruce_log[axis=x]')
    # The gallery with glass all round.
    k.air(22, 25, 17, 36, 30, 31).fill(22, 31, 17, 36, 31, 31, 'spruce_planks').ring(21, 25, 16, 37, 25, 32, 'spruce_planks').ring(21, 26, 16, 37, 28, 32, 'glass_pane').ring(21, 29, 16, 37, 30, 32, 'spruce_planks')
    for i in range(0, 17, 4):
        for x, z in ((21 + i, 16), (21 + i, 32), (21, 16 + i), (37, 16 + i)):
            k.fill(x, 25, z, x, 30, z, 'stripped_spruce_log[axis=y]')
    k.spiral(24, 27, 1, 24, 'stone_brick_slab', 'stripped_spruce_log[axis=y]', r=2)
    for y in (1, 9, 17):
        k.air(27, y, 26, 27, y + 2, 27)
    for x in range(21, 28):
        for z in range(24, 31):
            d = math.hypot(x - 24, z - 27)
            if 2.35 < d <= 3.35 and not (x == 27 and z in (26, 27)):
                k.soft(x, 25, z, 'iron_bars')
    top = sides_hip(k, 21, 16, 37, 32, 31, {'north': 'quartz_stairs', 'east': 'cherry_stairs', 'south': 'smooth_sandstone_stairs', 'west': 'mangrove_stairs'}, over=1, stop=6, cap='polished_andesite', end='spruce_planks')
    for i in range(22, 37):
        # Snow slid to the north eave and froze there, leaves blocked the west gutter, blossom took root in the east one.
        if k.rng.random() < 0.6:
            k.set(i, 31, 15, 'snow_block').set(i, 32, 15, 'snow[layers=%d]' % k.rng.randint(1, 5))
            for j in range(k.rng.randint(0, 3)):
                k.set(i, 30 - j, 15, 'packed_ice')
        if k.rng.random() < 0.55:
            k.set(20, 32, i - 5, FIRE)
        if k.rng.random() < 0.55:
            k.set(38, 32, i - 5, PINK)
    # The head of the tower: a copper drum, the cups on their arms and the cockerel.
    k.fill(27, top + 1, 22, 31, top + 4, 26, {'waxed_weathered_cut_copper': 3, 'waxed_oxidized_cut_copper': 1})
    for x, z in ((27, 22), (31, 22), (27, 26), (31, 26)):
        k.fill(x, top + 1, z, x, top + 4, z, 'polished_andesite')
    k.spire(mx, mz, top + 5, 3, 3, 'waxed_oxidized_cut_copper', tip=None, round_=False)
    k.fill(mx, top + 5, mz, mx, top + 16, mz, 'polished_blackstone_wall').set(mx, top + 11, mz, 'waxed_copper_block')
    for d, turn in (('east', 'south'), ('south', 'west'), ('west', 'north'), ('north', 'east')):
        for i in range(1, 7):
            dx, dz = k.way(d, i)
            k.set(mx + dx, top + 11, mz + dz, 'waxed_cut_copper')
        dx, dz = k.way(d, 8)
        cup(k, mx + dx, top + 11, mz + dz, 2, turn, {'waxed_copper_block': 2, 'waxed_exposed_copper': 1})
    picture(k, mx - 5, top + 14, mz, ['......RR...', '.....RGGY..', '.G....GG...', 'GGG..GGG...', '.GGGGGGG...', '..GGGGG....', '...GGG.....', '....Y......', 'YYYYYYYYYYY'],
            {'G': 'waxed_copper_block', 'R': 'red_terracotta', 'Y': 'gold_block'})
    # The hall: the way in, coats for every weather and the glass that has worn its dial.
    k.air(mx - 1, 1, 17, mx + 1, 5, 17).arch(mx, 1, 18, 'north', 3, 4, depth=2, stairs='stone_brick_stairs', trim='polished_andesite', key='chiseled_stone_bricks')
    k.fill(mx - 2, 6, 17, mx + 2, 6, 17, 'stone_brick_stairs[facing=south,half=top]').fill(mx - 1, 7, 17, mx + 1, 7, 17, 'stone_brick_slab[type=bottom]')
    k.fill(mx - 1, 0, 18, mx + 1, 0, 19, 'polished_andesite')
    k.bench(33, 1, 23, 'west', 4).set(33, 1, 25, 'barrel[facing=up]').set(33, 2, 25, 'red_candle[candles=2]')
    k.stand(26, 1, 21, yaw=320, look='four_quarters').set(25, 1, 20, 'spruce_fence').set(25, 2, 20, 'spruce_fence').set(25, 3, 20, 'white_carpet')
    k.fill(29, 3, 29, 31, 5, 29, 'polished_deepslate').set(30, 4, 28, 'target').set(29, 4, 28, 'lever[face=wall,facing=north]').set(31, 4, 28, 'lever[face=wall,facing=north]')
    k.table(29, 1, 24, 3, 2, 'spruce').set(30, 2, 24, 'lantern').set(29, 2, 25, 'white_carpet').set(31, 2, 24, 'light_blue_carpet')
    k.chandelier(mx, 6, 24, drop=1).rug(27, 21, 31, 22, 1, 'orange', 'brown')
    # The log room, two hundred and twelve books of one Monday.
    k.shelves(33, 9, 28, 'west', 8, 5).shelves(32, 9, 20, 'south', 8, 5)
    k.air(29, 11, 20, 30, 13, 20)
    k.desk(31, 9, 25, 'north', 3, things=('candle[candles=3,lit=true]', 'white_carpet', 'flower_pot')).chandelier(29, 14, 23, drop=1)
    for x, y, z in ((29, 9, 22), (30, 9, 22), (29, 10, 22), (27, 9, 23), (32, 9, 22), (32, 10, 22), (32, 11, 22)):
        k.set(x, y, z, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]')
    k.note(29, 9, 27, 'Log Book 212', 'Monday.\n\n06:00 Light snow.\n06:20 Heavy snow.\n07:00 Sun. Bees.\n07:40 Leaves down. All of them.',
           'Monday, still.\n\nThat is book 212. The calendar on the wall has not been turned once. I have ordered more books. I have ordered more ink.',
           'Hollis says the walls of weather are moving towards us. I have measured them twice.\n\nThey are not moving. We are.', facing='north')
    # Where they slept, with a corner of winter in it and a corner of autumn.
    k.bed(32, 17, 21, 'east', 'light_blue').bed(32, 17, 23, 'east', 'orange').stove(33, 17, 25, 'west', pipe=5, kind='smoker')
    k.table(29, 17, 24, 2, 2, 'spruce', things=('white_candle[candles=1,lit=true]',), chairs='spruce_stairs')
    for x, y, z in ((25, 17, 20), (26, 17, 20), (25, 17, 21), (27, 17, 20), (25, 18, 20), (26, 17, 21)):
        k.set(x, y, z, 'snow_block')
    k.set(26, 18, 20, 'snow[layers=4]').set(27, 17, 21, 'snow[layers=3]').set(25, 18, 21, 'snow[layers=2]').set(25, 17, 22, 'snow[layers=4]')
    for x, y, z in ((33, 17, 28), (32, 17, 28), (33, 17, 27), (33, 18, 28), (31, 17, 28)):
        k.set(x, y, z, FIRE)
    k.crates(28, 17, 27, 4).chandelier(29, 22, 23, drop=1)
    # The gallery: dials, the long glass and what they kept nearest to hand.
    k.console(33, 25, 30, 'north', 3).console(25, 25, 18, 'south', 3)
    k.set(29, 25, 17, 'spruce_fence').set(29, 26, 17, 'grindstone[face=floor,facing=north]').set(29, 26, 18, 'end_rod[facing=south]')
    k.table(31, 25, 22, 3, 3, 'dark_oak').rug(31, 22, 33, 24, 26, 'white', 'light_blue', 'red').set(32, 26, 23, 'lantern')
    k.fill(35, 25, 19, 35, 26, 21, 'bookshelf').chandelier(29, 30, 24, drop=1, r=2).chandelier(33, 30, 28, drop=1)
    k.loot(35, 25, 24, 'west').loot(35, 25, 25, 'west', kind='barrel')
    k.note(29, 25, 29, 'Standing Orders', '1. Read the glass every hour.\n\n2. Write down what it says.\n\n3. If the season changes while you are writing, finish the line and start a new book.',
           '4. The coats are in the hall. Take all of them.\n\n5. Head office wants an average.\n\nUnder this somebody has worked out the average. It is Tuesday, mild.', facing='north')
    # The instrument shop on the summer side.
    k.fill(37, 0, 19, 48, 5, 29, STONE).air(38, 1, 20, 47, 7, 28)
    k.fill(37, 0, 19, 48, 0, 29, 'spruce_planks')
    for x in (37, 42, 48):
        k.fill(x, 1, 18, x, 5, 18, 'polished_andesite').fill(x, 1, 30, x, 5, 30, 'polished_andesite')
    recess(k, 40, 2, 19, 'north', 2, 3, sill='stone_brick_stairs', deep=0)
    recess(k, 45, 2, 29, 'south', 2, 3, sill='stone_brick_stairs', deep=0)
    recess(k, 40, 2, 29, 'south', 2, 3, sill='stone_brick_stairs', deep=0)
    k.gable(37, 19, 48, 29, 6, 'spruce_stairs', {'birch_planks': 1}, axis='x', over=1, trim='dark_oak_stairs')
    k.air(38, 6, 20, 47, 6, 28).air(34, 1, 23, 37, 3, 24).set(48, 8, 24, 'glass').set(48, 8, 23, 'glass').set(48, 8, 25, 'glass')
    k.arch(45, 1, 19, 'north', 2, 3)
    k.table(40, 1, 27, 4, 1, 'spruce', things=('lantern', 'flower_pot')).set(46, 1, 28, 'smithing_table').set(47, 1, 28, 'cartography_table').set(47, 1, 27, 'grindstone[face=floor,facing=west]')
    k.fill(39, 1, 20, 43, 1, 20, 'barrel[facing=south]').set(40, 2, 20, 'decorated_pot').set(42, 2, 20, 'redstone_lamp').set(43, 2, 20, 'daylight_detector').chandelier(42, 11, 24, drop=4)
    k.set(47, 1, 22, 'cauldron').set(47, 1, 23, 'crafting_table').set(47, 1, 24, 'barrel[facing=up]').set(47, 2, 24, 'red_candle[candles=1]')
    # Screens on legs, the rain gauges and the balloon on its winch.
    for x, z in ((41, 6), (45, 11), (17, 34)):
        for i, j in ((0, 0), (2, 0), (0, 2), (2, 2)):
            k.fill(x + i, 1, z + j, x + i, 2, z + j, 'birch_fence')
        k.fill(x, 3, z, x + 2, 4, z + 2, 'birch_planks').fill(x, 5, z, x + 2, 5, z + 2, 'birch_slab[type=bottom]').set(x + 1, 3, z - 1, 'birch_trapdoor[facing=north,half=top,open=true]').set(x + 1, 4, z - 1, 'birch_trapdoor[facing=north,half=top,open=true]')
        k.set(x + 1, 3, z + 3, 'birch_trapdoor[facing=south,half=top,open=true]').set(x + 1, 4, z + 3, 'birch_trapdoor[facing=south,half=top,open=true]')
    for i, pot in enumerate(('water_cauldron[level=3]', 'powder_snow_cauldron[level=2]', 'cauldron', 'water_cauldron[level=1]', 'powder_snow_cauldron[level=3]')):
        k.set(33 + i * 2, 1, 37, pot).set(33 + i * 2, 1, 38, 'birch_fence')
    k.fill(37, 1, 8, 39, 1, 10, 'spruce_planks').set(38, 2, 9, 'grindstone[face=floor,facing=west]').set(37, 2, 9, 'spruce_fence').set(39, 2, 9, 'spruce_fence')
    k.fill(38, 3, 9, 38, 26, 9, 'iron_chain[axis=y]').ball(38, 31, 9, 4.6, {'white_wool': 5, 'light_gray_wool': 1}, squash=1.1)
    for y in (31,):
        k.disc(38, y, 9, 4.9, 'red_wool', inner=4.9).disc(38, y + 1, 9, 4.8, 'red_wool', inner=4.8)
    k.set(38, 26, 9, 'barrel[facing=down]')
    k.path([(mx, 0), (mx, 8), (mx, 17)], 3, {'gravel': 2, 'cobblestone': 1, 'dirt_path': 3}).path([(mx, 12), (45, 14), (45, 18)], 2, 'dirt_path')
    for x, z in ((mx - 3, 4), (mx + 3, 13)):
        k.lamp(x, 1, z, 4, arm='east' if x < mx else 'west')
    drift(k, 21, 8, 6, 3)
    drift(k, 15, 14, 5, 3)
    k.tree(45, 1, 38, 6, 'stripped_oak_log', '', 3, 'dead').tree(49, 1, 5, 6, 'cherry_log', 'cherry_leaves', 3).tree(22, 1, 40, 8, 'poplar_log', 'orange_poplar_leaves', 3)
    k.scatter(26, 0, 51, 17, 1, ['pink_petals[flower_amount=3]', 'short_grass', 'dandelion', 'fern'], 0.16, on=('grass_block', 'moss_block'))
    k.scatter(12, 25, 28, 46, 1, ['leaf_litter[segment_amount=4]', 'leaf_litter[segment_amount=2]', 'brown_mushroom'], 0.3, on=('leafmould', 'podzol'))
    k.scatter(29, 31, 51, 46, 1, ['short_dry_grass', 'dead_bush'], 0.08, on=('sunbaked_loam', 'smooth_sandstone'))
    k.scatter(0, 0, 28, 23, 1, ['snow[layers=1]', 'snow[layers=2]'], 0.4, on=('snow_block', 'rime_turf'))
    k.done()


# the orchard of the year

def orchard(c):
    k = Craft(c.build('season_orchard', (67, 56, 63), 'one old tree that never agreed which season it was, with four terraces of fruit trees round it and the pickers\' stair still up its trunk; they kept the rota going long after it made sense'))
    cx, cz = 33, 31
    hill = lambda x, z: 7 * (math.cos(min(1.0, math.hypot(x - cx, z - cz) / 17) * math.pi) + 1) / 2
    def land(x, z):
        if ragged(k, x, z, 7, 2.0) < 0:
            return None
        dx, dz = x - cx, z - cz
        s = season_at(dx, dz)
        lane = (abs(dx) <= 1 or abs(dz) <= 1) and math.hypot(dx, dz) > 6
        tops = ({'grass_block': 5, 'moss_block': 2}, {'cc:sunbaked_loam': 4, 'grass_block': 2}, {'cc:leafmould': 5, 'podzol': 1}, {'snow_block': 4, 'cc:rime_turf': 1})[s]
        return round(hill(x, z)), ({'dirt_path': 5, 'gravel': 1} if lane else tops, 'dirt')
    field(k, land)
    # The trunk with its roots over the hill, and the root cellar in the hill under it.
    for j in range(24):
        y = 5 + j
        r = 2.3 + 2.4 * max(0, 1 - j / 7) ** 1.6 + (0.4 if j < 14 else 0)
        k.disc(cx + math.sin(j * 0.21) * 0.8, y, cz + math.cos(j * 0.17) * 0.6 - 0.6, r, {'oak_wood[axis=y]': 5, 'dark_oak_wood[axis=y]': 2, 'stripped_oak_wood[axis=y]': 1})
    for i in range(9):
        a = math.tau * i / 9 + 0.2
        far = k.rng.uniform(9, 14)
        pts = [(cx + math.cos(a + w) * d, 0, cz + math.sin(a + w) * d) for d, w in ((3, 0), (6, 0.1), (far, 0.25))]
        pts = [(x, hill(x, z) + (1.6 if n == 0 else 0.9 if n == 1 else 0.2), z) for n, (x, _, z) in enumerate(pts)]
        for p, q in zip(pts, pts[1:]):
            k.line(p, q, 'oak_wood[axis=y]', 0.8)
    for y in range(1, 5):
        k.disc(cx, y, cz, 5, 'air').disc(cx, y, cz, 6, RUBBLE, inner=6)
    k.disc(cx, 0, cz, 6, {'packed_mud': 3, 'cobblestone': 1}).disc(cx, 5, cz, 6, 'oak_wood[axis=x]')
    for x, y0, z in ((cx - 2, 3, cz - 1), (cx + 2, 2, cz + 1), (cx, 3, cz - 3), (cx + 1, 4, cz + 3), (cx - 3, 4, cz + 2)):
        k.fill(x, y0, z, x, 4, z, 'oak_wood[axis=y]')
    k.fill(cx - 2, 0, cz + 5, cx + 2, 5, cz + 13, RUBBLE).air(cx - 1, 1, cz + 5, cx + 1, 3, cz + 17).fill(cx - 1, 0, cz + 5, cx + 1, 0, cz + 14, 'packed_mud')
    k.arch(cx, 1, cz + 13, 'south', 3, 3, stairs='cobblestone_stairs', trim='polished_andesite', key='chiseled_stone_bricks')
    k.fill(cx - 3, 1, cz + 13, cx - 3, 3, cz + 13, RUBBLE).fill(cx + 3, 1, cz + 13, cx + 3, 3, cz + 13, RUBBLE).fill(cx - 2, 5, cz + 13, cx + 2, 5, cz + 13, 'cobblestone_slab[type=bottom]')
    for x in range(cx - 1, cx + 2):
        for z in range(cz + 14, cz + 18):
            k.air(x, 1, z, x, 5, z)
    for x, z, d in ((cx - 4, cz - 2, 'east'), (cx - 4, cz - 1, 'east'), (cx - 4, cz, 'east'), (cx + 4, cz - 2, 'west'), (cx + 4, cz, 'west'), (cx - 1, cz - 4, 'south'), (cx + 1, cz - 4, 'south')):
        k.set(x, 1, z, 'barrel[facing=%s]' % d)
        if k.rng.random() < 0.6:
            k.set(x, 2, z, 'barrel[facing=%s]' % d)
    k.set(cx + 4, 1, cz + 2, 'cauldron').set(cx + 3, 1, cz + 3, 'composter').set(cx - 3, 1, cz + 3, 'hay_block').set(cx + 1, 3, cz, 'lantern[hanging=true]').set(cx + 1, 4, cz, 'oak_wood[axis=y]').set(cx, 3, cz + 9, 'lantern[hanging=true]').set(cx, 4, cz + 9, 'cobblestone')
    k.loot(cx, 1, cz - 4, 'south', kind='barrel')
    # The crown. Three seasons of leaves, and the fourth has none.
    boughs = {0: PINK, 1: GREEN, 2: FIRE}
    for s, (qx, qz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for n, (a, far, up, r) in enumerate(((20, 18, 33, 5.8), (70, 18, 32, 5.6), (45, 22, 27, 4.9), (10, 10, 38, 5.6), (80, 10, 39, 5.4), (45, 9, 43, 5.4))):
            ex, ez = cx + qx * math.cos(math.radians(a)) * far, cz + qz * math.sin(math.radians(a)) * far
            sy = 18 + n * 1.5 if n < 3 else 25
            wood = 'stripped_spruce_wood[axis=y]' if s == 3 else 'oak_wood[axis=y]'
            if s == 3:
                k.line((cx, sy, cz), (ex, up, ez), wood, 0.9)
                for _ in range(6):
                    b = k.rng.random() * 6.3
                    t = k.rng.uniform(0.55, 1.0)
                    p = (cx + (ex - cx) * t, sy + (up - sy) * t, cz + (ez - cz) * t)
                    q = (p[0] + math.cos(b) * 4.5, p[1] + k.rng.uniform(1.5, 5), p[2] + math.sin(b) * 4.5)
                    k.line(p, q, wood)
                    k.soft(q[0], q[1] + 1, q[2], 'snow_block').soft(q[0], q[1] - 1, q[2], 'packed_ice')
            else:
                k.ball(ex, up, ez, r, boughs[s], squash=0.72, rough=0.35)
                k.line((cx, sy, cz), (ex, up, ez), wood, 0.9)
    for (x, y, z), role in list(k.b.grid.items()):
        # Snow lies along the bare boughs.
        if y > 20 and k.b.palette[role].endswith('stripped_spruce_wood[axis=y]') and (x, y + 1, z) not in k.b.grid and k.rng.random() < 0.7:
            k.set(x, y + 1, z, 'snow[layers=%d]' % k.rng.choice((2, 3, 4)))
    # The pickers' stair round the trunk to their deck, and the shed on the deck.
    k.disc(cx, 16, cz, 9, 'spruce_planks', inner=4).disc(cx, 15, cz, 9, 'stripped_spruce_log[axis=x]', inner=9)
    for i in range(10):
        a = math.tau * i / 10
        k.line((cx + math.cos(a) * 3, 11, cz + math.sin(a) * 3), (cx + math.cos(a) * 8, 15, cz + math.sin(a) * 8), 'stripped_spruce_log[axis=y]')
    for x in range(cx - 10, cx + 11):
        for z in range(cz - 10, cz + 11):
            if 8.4 < math.hypot(x - cx, z - cz) <= 9.35:
                k.set(x, 17, z, 'spruce_fence')
    winding(k, cx, cz, 5, 6.6, 7, 16, 'spruce_slab', per=11, turn=0.27, clear=3, stringer=None)
    for x in range(cx - 8, cx + 9):
        for z in range(cz - 8, cz + 9):
            d = math.hypot(x - cx, z - cz)
            a = (math.atan2(z - cz, x - cx) / math.tau - 0.27) % 1.0
            if 4.6 < d <= 6.95 and a > 0.62 and a < 0.82:
                k.air(x, 16, z, x, 16, z)
            if 6.95 < d <= 7.9 and 0.58 < a < 0.84:
                k.set(x, 17, z, 'spruce_fence')
    winding(k, cx, cz, 5, 6.6, 7, 16, 'spruce_slab', per=11, turn=0.27, clear=3)
    k.fill(cx - 8, 16, cz - 6, cx - 4, 16, cz + 1, 'spruce_planks')
    k.fill(cx - 8, 17, cz - 5, cx - 4, 20, cz + 1, {'oak_planks': 4, 'stripped_oak_log[axis=y]': 1}).air(cx - 7, 17, cz - 4, cx - 5, 20, cz)
    k.gable(cx - 8, cz - 5, cx - 4, cz + 1, 21, 'dark_oak_stairs', 'oak_planks', axis='z')
    k.air(cx - 5, 17, cz + 1, cx - 6, 18, cz + 1)
    k.bed(cx - 7, 17, cz - 3, 'north', 'green').set(cx - 5, 17, cz - 4, 'barrel[facing=up]').set(cx - 5, 18, cz - 4, 'candle[candles=2,lit=true]').set(cx - 8, 18, cz - 2, 'glass_pane').set(cx - 8, 19, cz - 2, 'glass_pane').set(cx - 6, 23, cz - 1, 'lantern[hanging=true]')
    k.note(cx + 6, 17, cz + 4, 'Picking Rota', 'Row one: blossom. Do not pick.\nRow two: ripe. Pick.\nRow three: falling. Sweep.\nRow four: bare. Wait.',
           'The rota has not changed in four years and nor have the rows.\n\nNobody has got a full basket to the end of row four. It is too cold to carry.', facing='north')
    k.set(cx + 7, 17, cz - 1, 'composter').set(cx + 7, 17, cz - 2, 'barrel[facing=up]').set(cx + 5, 17, cz - 5, 'hay_block').set(cx + 4, 17, cz - 6, 'barrel[facing=up]').set(cx + 4, 18, cz - 6, 'red_candle[candles=2,lit=true]')
    # A ladder on from the deck to the lookout over all of it, with the basket nobody carried down.
    k.fill(cx + 3, 17, cz - 1, cx + 3, 29, cz - 1, 'oak_wood[axis=y]').air(cx + 4, 17, cz - 1, cx + 4, 32, cz - 1).ladder(cx + 4, cz - 1, 17, 30, 'east')
    for y in range(31, 35):
        k.disc(cx, y, cz, 6, 'air')
    k.disc(cx, 30, cz, 6, 'spruce_planks').set(cx + 4, 30, cz - 1, 'ladder[facing=east]')
    k.fill(cx, 31, cz, cx, 40, cz, 'oak_wood[axis=y]')
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            if 5.4 < math.hypot(x - cx, z - cz) <= 6.35:
                k.set(x, 31, z, 'spruce_fence')
    k.loot(cx + 1, 31, cz + 3, 'north').set(cx - 2, 31, cz + 3, 'hay_block').set(cx - 3, 31, cz + 2, 'pumpkin').set(cx + 3, 31, cz + 3, 'lantern').bench(cx - 3, 31, cz - 3, 'south', 3)
    k.note(cx - 4, 31, cz, 'The Last Basket', 'I got it as far as here.\n\nThere is one apple from row two in it, a leaf from row three and some snow.\n\nThe blossom I left where it was. The rota says so.', facing='east')
    # The rows: five fruit trees to a season, in lines that go round the hill.
    spots = ((26, 8), (26, 17), (17, 21), (8, 25), (25, 25))
    for s, (qx, qz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for n, (a, b) in enumerate(spots):
            x, z = cx + qx * a, cz + qz * b
            if not (3 <= x < 64 and 3 <= z < 60) or k.empty(x, 0, z):
                continue
            y = round(hill(x, z)) + 1
            if s == 3:
                k.tree(x, y, z, 6, 'stripped_spruce_log', '', 2.6, 'dead').set(x, y + 6, z, 'snow_block').fill(x, y, z, x, y + 1, z, 'hay_block')
            else:
                k.tree(x, y, z, 5, ('cherry_log', 'oak_log', 'poplar_log')[s], ('cherry_leaves', 'oak_leaves', 'orange_poplar_leaves')[s], 2.6)
                if s == 1:
                    for _ in range(4):
                        u, w = k.rng.randint(-2, 2), k.rng.randint(-2, 2)
                        for yy in range(y + 7, y + 2, -1):
                            if k.get(x + u, yy, z + w) == 'oak_leaves' and k.empty(x + u, yy - 1, z + w):
                                k.set(x + u, yy, z + w, 'red_terracotta')
                                break
    # What each row was at when they left. Hives and pruning in the blossom.
    for i in range(3):
        k.set(cx + 12 + i * 3, 1, cz + 12, 'spruce_slab[type=top]').set(cx + 12 + i * 3, 2, cz + 12, 'beehive[facing=south,honey_level=5]')
    k.set(cx + 20, 1, cz + 17, 'barrel[facing=up]').set(cx + 21, 1, cz + 17, 'composter')
    # A table for six in the summer, laid before anybody asked whose turn it was.
    laid(k, cx - 24, 1, cz + 12, 4, 2, 'oak', 'oak_stairs', 'cc.cpe.c')
    umbrella(k, cx - 18, 1, cz + 13, 5, 3, 'yellow_wool', 'white_wool')
    cart(k, cx - 12, 1, cz + 22, 'south', 'oak', load=('hay_block', 'barrel[facing=up]', 'pumpkin'))
    k.set(cx - 26, 1, cz + 7, 'barrel[facing=up]').set(cx - 25, 1, cz + 7, 'composter')
    # The press in the autumn, its screw still down.
    px, pz = cx - 19, cz - 13
    k.fill(px - 3, 1, pz - 2, px + 3, 1, pz + 2, 'spruce_planks').fill(px - 2, 2, pz, px - 2, 7, pz, 'dark_oak_log[axis=y]').fill(px + 2, 2, pz, px + 2, 7, pz, 'dark_oak_log[axis=y]').fill(px - 3, 8, pz, px + 3, 8, pz, 'dark_oak_log[axis=x]')
    k.fill(px - 1, 2, pz - 1, px + 1, 2, pz + 1, 'spruce_slab[type=bottom]').ring(px - 1, 3, pz - 1, px + 1, 3, pz + 1, 'barrel[facing=up]').set(px, 3, pz, 'red_terracotta').fill(px, 5, pz, px, 7, pz, 'iron_chain[axis=y]').fill(px - 1, 4, pz, px + 1, 4, pz, 'stripped_dark_oak_log[axis=x]')
    k.set(px, 9, pz, 'dark_oak_fence').fill(px - 3, 9, pz, px + 3, 9, pz, 'dark_oak_fence').set(px, 2, pz + 2, 'cauldron').set(px + 3, 2, pz + 2, 'barrel[facing=south]')
    for u, w, r in ((-9, -23, 3), (-24, -9, 3), (-14, -20, 2)):
        k.rock(cx + u, 1, cz + w, r, FIRE, squash=0.6)
    # Fires under the bare trees to talk them round.
    for u, w in ((13, -14), (21, -13), (12, -22)):
        k.fill(cx + u, 1, cz + w, cx + u, 1, cz + w, 'cobblestone').set(cx + u, 2, cz + w, 'campfire[lit=true]').set(cx + u + 1, 1, cz + w, 'cobblestone_slab[type=bottom]').set(cx + u - 1, 1, cz + w, 'cobblestone_slab[type=bottom]')
    k.set(cx + 18, 1, cz - 18, 'snow_block').set(cx + 18, 2, cz - 18, 'snow_block').set(cx + 18, 3, cz - 18, 'carved_pumpkin[facing=west]').set(cx + 17, 1, cz - 18, 'spruce_fence').set(cx + 17, 2, cz - 18, 'hay_block')
    drift(k, cx + 27, cz - 6, 5, 3)
    drift(k, cx + 9, cz - 26, 5, 3)
    k.stand(cx - 10, 1, cz + 14, yaw=30, look='plate')
    # Gates on the four lanes and what is left of the wall between them.
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            e = ragged(k, x, z, 7, 2.0)
            if 0.9 < e < 2.0 and abs(x - cx) > 2 and abs(z - cz) > 2 and k.empty(x, 1, z) and k.rng.random() < 0.86:
                k.set(x, 1, z, {'cobblestone_wall': 4, 'mossy_cobblestone_wall': 2, 'cobblestone': 2, 'mossy_cobblestone': 1})
    for z, d in ((3, 'north'), (59, 'south')):
        for x in (cx - 2, cx + 2):
            k.fill(x, 1, z, x, 4, z, 'stripped_oak_log[axis=y]')
        k.fill(cx - 3, 5, z, cx + 3, 5, z, 'dark_oak_slab[type=bottom]').fill(cx - 2, 5, z - 1, cx + 2, 5, z + 1, 'dark_oak_slab[type=bottom]').set(cx, 5, z, 'dark_oak_planks').set(cx, 4, z, 'lantern[hanging=true]')
    k.scatter(0, 0, 66, 62, 1, ['pink_petals[flower_amount=4]', 'pink_petals[flower_amount=2]', 'dandelion', 'azure_bluet', 'short_grass'], 0.2, on=('moss_block',))
    k.scatter(cx, cz, 66, 62, 1, ['pink_petals[flower_amount=4]', 'pink_petals[flower_amount=2]', 'lily_of_the_valley', 'short_grass'], 0.2, on=('grass_block',))
    k.scatter(0, cz, cx, 62, 1, ['short_dry_grass', 'tall_dry_grass', 'short_grass', 'poppy'], 0.16, on=('sunbaked_loam', 'grass_block'))
    k.scatter(0, 0, cx, cz, 1, ['leaf_litter[segment_amount=4]', 'leaf_litter[segment_amount=3]', 'brown_mushroom'], 0.4, on=('leafmould', 'podzol'))
    k.scatter(cx, 0, 66, cz, 1, ['snow[layers=1]', 'snow[layers=2]', 'snow[layers=3]'], 0.5, on=('snow_block', 'rime_turf'))
    k.done()


def draw(c):
    import places_season_wheel
    weather_post(c)
    orchard(c)
    places_season_wheel.drift_house(c)
    places_season_wheel.almanac_wheel(c)
