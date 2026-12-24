"""The Quay: a lake in the south west of the city, shallow and full of reeds along its own shores and deep in the middle and by the stones. A quay runs along the street, a pier
leads from the station's axis to a great parasol, the boathouse has an upturned ship for a roof, a bridge goes over to the lighthouse on its rock and stepping stones to an island
with a willow."""

import math
import sys

from capitol_south import BASE, CU, FROG, GOLD, LAMP, STAND, TRIM, Quarter, beam, lamp, plate, seat
from craft import BACK
from joinery import umbrella
from places_local import helix

STONE = {'stone_bricks': 5, 'tuff_bricks': 2, 'mossy_stone_bricks': 1}
PAVE = {'polished_andesite': 6, 'stone_bricks': 2, 'andesite': 1}
ROCK = {'stone': 4, 'andesite': 3, 'cobblestone': 2, 'mossy_cobblestone': 2, 'tuff': 2}
DECK, POST, DARK = 'spruce_planks', 'spruce_log[axis=y]', 'dark_oak_planks'
PIER, END = -70, 103                            # the line of the pier and the middle of the round deck at its end
ISLE, LIGHT, SHIP = (-58, 107), (-91, 92), -56


def depth(x, z):
    """How far a place lies from the lake's own shores and from the water's edge of any kind. Over nothing it is land."""
    wob = 1.5 * math.sin(x * 0.27 + 1) + 1.1 * math.sin(z * 0.33 + x * 0.05) + 0.7 * math.sin((x + z) * 0.6)
    near = (128.0 - math.hypot(x, z - 12) + 0.5 * wob, x + 105.0 + wob, -49.5 - x + 0.7 * wob, 116.5 - z + 0.6 * wob)
    natural = -math.log(sum(math.exp(-0.42 * n) for n in near)) / 0.42
    natural = min(natural, math.hypot(x - ISLE[0], z - ISLE[1]) - 3.6 + 0.4 * wob)
    return natural, min(natural, z - 76.5)


def lake(k):
    """Water to its bed, the bed itself, and what grows in it and round it."""
    rng = k.rng
    beds = {1: {'sand': 5, 'gravel': 1}, 2: {'sand': 4, 'clay': 2, 'gravel': 1}, 3: {'clay': 3, 'gravel': 2, 'mud': 2}, 4: {'stone': 3, 'mud': 2, 'gravel': 2, 'tuff': 1}}
    for x in range(-112, -43):
        for z in range(77, 121):
            own, edge = depth(x, z)
            if edge <= 0:
                if edge > -1.6 and math.hypot(x, z - 12) < 130.4:
                    k.set(x, 0, z, {'sand': 2, 'grass_block': 5, 'mud': 1})
                    near = any(depth(x + a, z + b)[1] > 0 for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    n = rng.random() + 0.35 * math.sin(x * 0.4 + z * 0.3)
                    if near and n < 0.27:
                        for j in range(rng.randint(1, 3)):
                            k.set(x, 1 + j, z, 'sugar_cane')
                    elif k.get(x, 0, z) != 'sand' and n < 0.75:
                        k.set(x, 1, z, {'short_grass': 4, 'fern': 2, 'firefly_bush': 1, 'bush': 1, 'blue_orchid': 1})
                continue
            deep = 1 if own < 1.8 else 2 if own < 4.2 else 3 if own < 8 else 4
            k.fill(x, 1 - deep, z, x, 0, z, 'water').set(x, -deep, z, beds[deep])
            n = rng.random()
            if deep == 1 and own < 1.2 and n < 0.16:
                k.set(x, 1, z, 'lily_pad')
            elif deep in (2, 3) and n < 0.2:
                k.set(x, 1 - deep, z, 'seagrass')
            elif deep == 2 and n > 0.9:
                k.set(x, 1, z, 'lily_pad')
            elif deep == 3 and n > 0.9:
                k.set(x, -2, z, 'tall_seagrass[half=lower]').set(x, -1, z, 'tall_seagrass[half=upper]')
            elif deep == 4 and n < 0.1:
                k.fill(x, -3, z, x, -2, z, 'kelp_plant').set(x, -1, z, 'kelp[age=20]')
            elif deep > 2 and 0.5 < n < 0.512:
                k.set(x, 1 - deep, z, 'sea_pickle[pickles=4,waterlogged=true]')


def quay(k):
    """The stones: one step over the street, with stairs up along its whole front, a wall down into the water, bollards, lamps and what fishermen leave about."""
    k.fill(-106, 0, 67, -46, 0, 76, BASE).fill(-106, 1, 69, -46, 1, 75, PAVE).fill(-106, 1, 76, -46, 1, 76, 'polished_tuff')
    for x in range(-106, -45):
        k.set(x, 1, 68, 'stone_brick_stairs[facing=south]').set(x, 0, 67, 'polished_andesite')
        if x % 6 == 0:
            k.fill(x, 1, 69, x, 1, 75, 'stone_bricks')
        for y in range(-4, 1):
            k.set(x, y, 76, STONE)
        if x % 6 == 2 and depth(x, 77)[1] > 0:
            k.fill(x, -4, 77, x, 0, 77, STONE).set(x, 1, 77, 'polished_tuff_slab').set(x, 2, 76, 'polished_blackstone_wall').set(x, 3, 76, CU + '_slab')
    for x in (-106, -46):
        side = 'east' if x < -100 else 'west'
        for z in range(69, 77):
            k.set(x, 1, z, 'stone_brick_stairs[facing=%s]' % side)
    k.fill(PIER - 3, 1, 69, PIER + 3, 1, 76, 'polished_andesite').fill(PIER - 3, 1, 69, PIER - 3, 1, 76, TRIM).fill(PIER + 3, 1, 69, PIER + 3, 1, 76, TRIM)
    # Planters with lamps in the row of stairs, benches with their backs to them.
    for x in (-102, -92, -80, -64, -48):
        k.fill(x - 1, 1, 68, x + 1, 1, 69, 'polished_tuff').fill(x - 1, 2, 68, x + 1, 2, 68, {'azalea': 2, 'flowering_azalea': 1, 'fern': 1})
        k.fill(x, 2, 69, x, 5, 69, 'dark_oak_fence').set(x, 2, 69, 'polished_tuff_wall').set(x, 6, 69, CU + '_slab[type=top]')
        for s in (-1, 1):
            k.set(x + s, 6, 69, CU + '_slab[type=top]').set(x + s, 5, 69, LAMP)
        if x < -60:
            seat(k, x - 1, 2, 70, 'south', 3, 'spruce_stairs')
    # A landing where boats are boarded.
    k.fill(-99, 0, 77, -95, 0, 78, 'stone_brick_slab[type=top,waterlogged=true]').fill(-98, 1, 76, -96, 1, 76, 'stone_brick_stairs[facing=north]')
    for x in (-99, -95):
        k.fill(x, -4, 78, x, 1, 78, POST).set(x, 2, 78, 'spruce_fence').set(x, 3, 78, STAND)
    crane(k, -84, 74)
    # Stores, a rack where fish dry and a heap of rope.
    for x, z, block in ((-104, 71, 'barrel[facing=up]'), (-104, 72, 'barrel[facing=east]'), (-105, 71, 'barrel[facing=south]'), (-104, 74, 'dried_kelp_block'), (-104, 75, 'dried_kelp_block'), (-105, 74, 'dried_kelp_block'), (-78, 75, 'barrel[facing=up]'),
                        (-87, 71, 'composter[level=4]'), (-88, 71, 'barrel[facing=up]'), (-88, 72, 'spruce_planks')):
        k.set(x, 2, z, block)
    k.set(-104, 3, 71, 'barrel[facing=south]').set(-104, 3, 74, 'dried_kelp_block').set(-88, 3, 71, 'wet_sponge').set(-78, 3, 75, 'potted_dead_bush')
    for x in (-94, -90):
        k.fill(x, 2, 72, x, 4, 72, 'spruce_fence')
    k.fill(-94, 5, 72, -90, 5, 72, 'spruce_slab').set(-93, 4, 72, 'pale_hanging_moss[tip=true]').set(-92, 4, 72, 'iron_chain[axis=y]').set(-91, 4, 72, 'pale_hanging_moss[tip=true]').set(-92, 3, 72, 'dried_kelp_block')


def crane(k, x, z):
    """A crane with a wheel somebody walks in, and the day's catch on its hook."""
    k.fill(x - 1, 2, z - 1, x + 1, 2, z + 1, 'dark_oak_planks').fill(x, 3, z, x, 9, z, 'dark_oak_log[axis=y]').fill(x + 1, 5, z, x + 2, 5, z, 'dark_oak_log[axis=x]')
    for a in range(-3, 4):
        for b in range(-3, 4):
            if 2.2 < math.hypot(a, b) < 3.2:
                k.set(x + 2, 5 + b, z + a, 'spruce_planks')
            elif (a == 0) != (b == 0):
                k.set(x + 2, 5 + b, z + a, 'spruce_fence')
    beam(k, (x, 9, z - 3), (x, 13, z + 8), 'dark_oak_log[axis=z]')
    beam(k, (x, 7, z + 1), (x, 11, z + 4), 'dark_oak_log[axis=z]').set(x, 10, z, 'dark_oak_log[axis=y]')
    k.fill(x, 5, z + 8, x, 12, z + 8, 'iron_chain[axis=y]').fill(x, 7, z - 3, x, 8, z - 3, 'iron_chain[axis=y]').set(x, 6, z - 3, 'polished_blackstone')
    k.fill(x - 1, 3, z + 7, x + 1, 3, z + 9, 'spruce_slab[type=top]').set(x, 4, z + 8, 'barrel[facing=up]').set(x - 1, 4, z + 8, 'barrel[facing=north]').set(x, 4, z + 9, 'dried_kelp_block').set(x + 1, 4, z + 7, 'spruce_fence').set(x + 1, 4, z + 8, 'wet_sponge')


def boat(k, cx, cz, axis, long, w=1, wood='spruce', seats=True):
    """A boat that lies on the water: a floor of planks, thin sides and a post at the bow."""
    sides = {'x': ('south', 'north'), 'z': ('east', 'west')}[axis]
    for a in range(-long, long + 1):
        n = min(w, (long - abs(a)) * w // 2 + (abs(a) < long))
        for b in range(-n, n + 1):
            x, z = (cx + a, cz + b) if axis == 'x' else (cx + b, cz + a)
            k.set(x, 0, z, wood + '_planks')
            if abs(a) == long:
                k.set(x, 1, z, wood + '_slab').set(x, 0, z, 'white_concrete')
            elif abs(b) == n:
                k.set(x, 1, z, '%s_trapdoor[facing=%s,half=bottom,open=true]' % (wood, sides[b > 0]))
            elif seats and a in (-long + 3, long - 2):
                k.set(x, 1, z, wood + '_slab')
    return k


def sailing(k, cx, cz):
    boat(k, cx, cz, 'z', 7, 2, 'dark_oak', seats=False)
    k.fill(cx, 1, cz, cx, 14, cz, 'stripped_spruce_log[axis=y]').set(cx, 15, cz, GOLD).fill(cx, 3, cz + 1, cx, 3, cz + 6, 'stripped_spruce_log[axis=z]')
    for way, foot, top, wide in ((1, 4, 13, 0.62), (-1, 3, 12, 0.6)):
        cloth = {(y, a) for y in range(foot, top + 1) for a in range(1, round((top + 1 - y) * wide) + 1)}
        full = {(y, a) for y, a in cloth if {(y + 1, a), (y - 1, a), (y, a + 1), (y, a - 1)} <= cloth}
        for y, a in cloth:
            block = 'light_blue_wool' if way > 0 and y in (7, 8) else 'white_wool'
            if (y, a) in full:
                k.set(cx + 1, y, cz + way * a, block)
            if not {(y + 1, a), (y - 1, a), (y, a + 1), (y, a - 1)} <= full:
                k.set(cx, y, cz + way * a, block)
    k.set(cx, 1, cz + 5, 'barrel[facing=up]').set(cx, 1, cz - 3, 'dark_oak_slab').set(cx - 1, 1, cz + 3, 'barrel[facing=north]').set(cx, 1, cz - 6, 'lantern')


def pier(k):
    """The pier, with rails on one side at a time so that there is always a free edge to fish from, and the round deck under its parasol."""
    for z in range(77, 98):
        k.fill(PIER - 2, 1, z, PIER + 2, 1, z, DECK).set(PIER - 2, 1, z, 'stripped_spruce_log[axis=z]').set(PIER + 2, 1, z, 'stripped_spruce_log[axis=z]')
        for s in (-1, 1):
            if z % 4 == 1:
                k.fill(PIER + s * 3, -4, z, PIER + s * 3, 2, z, POST).set(PIER + s * 3, 3, z, STAND if z % 8 == 1 else 'spruce_slab')
            elif (z // 4 + s) % 4 < 2:
                k.set(PIER + s * 2, 2, z, 'spruce_fence')
    k.disc(PIER, 1, END, 6.4, DECK).disc(PIER, 1, END, 6.4, 'stripped_spruce_log[axis=x]', inner=1).disc(PIER, 1, END, 2.5, 'dark_oak_planks').disc(PIER, 0, END, 5.4, 'spruce_slab[type=top,waterlogged=true]', inner=1)
    for i in range(12):
        a = math.tau * (i + 0.5) / 12
        x, z = round(PIER + 6.6 * math.cos(a)), round(END + 6.6 * math.sin(a))
        k.fill(x, -4, z, x, 1, z, POST)
        if i % 3 != 2 and not (abs(x - PIER) < 3 and z < END):
            k.set(x, 2, z, 'spruce_fence').set(x, 3, z, STAND if i % 3 else 'spruce_slab')
    umbrella(k, PIER, 2, END, 5, 8, 'white_wool', 'light_blue_wool', post='stripped_dark_oak_log[axis=y]', tip=GOLD, ribs=12, dome=0.42)
    for x in range(PIER - 9, PIER + 10):
        for z in range(END - 9, END + 10):
            if k.get(x, 7, z) in ('white_wool', 'light_blue_wool') and k.empty(x, 8, z):
                k.set(x, 8, z, k.get(x, 7, z))
    for way, x, z in (('north', 0, -1), ('south', 0, 1), ('west', -1, 0), ('east', 1, 0)):
        k.set(PIER + x, 2, END + z, 'dark_oak_stairs[facing=%s]' % BACK[way]).set(PIER + 2 * x, 6, END + 2 * z, 'dark_oak_fence').set(PIER + x, 6, END + z, 'dark_oak_fence').set(PIER + 2 * x, 5, END + 2 * z, LAMP)
    k.table(PIER - 4, 2, END - 1, 1, 2, 'spruce').set(PIER - 4, 3, END, 'cake').chair(PIER - 5, 2, END - 1, 'east').chair(PIER - 3, 2, END, 'west')
    k.set(PIER + 4, 2, END + 2, 'barrel[facing=up]').set(PIER + 4, 2, END - 2, 'barrel[facing=up]').set(PIER + 4, 3, END - 2, 'potted_blue_orchid')


def hull(k):
    """An old ship laid keel up on posts: copper to its waterline, planks under that, and the keel with the rudder along the top."""
    z0, z1, half = 72, 98, 7.4

    def width(z):
        return half * (1 - max(0, z - 85) ** 2.1 / 13.6 ** 2.1) ** 0.75 if z < 98.5 else 0

    def lines(z):
        t = max(0, z - 84) / 14
        return 6 - round(2.6 * t ** 2, 1), 15 - 3.4 * t ** 2.2

    def top(x, z):
        w = width(z)
        u = abs(x - SHIP) / (w + 0.3) if w > 0 else 2
        low, high = lines(z)
        return low if u >= 1 or not z0 <= z <= z1 else low + (high - low) * (1 - u ** 2.5) ** 0.6
    for z in range(z0, z1 + 1):
        low, high = lines(z)
        for x in range(SHIP - 8, SHIP + 9):
            if abs(x - SHIP) > width(z) + 0.29:
                continue
            h = top(x, z)
            under = min([top(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1))] + [h - 1])
            for y in range(round(low), round(h) + 1):
                if y >= under or z == z0:
                    t = (y - low) / (high - low)
                    k.set(x, y, z, 'white_concrete' if t < 0.09 else ('dark_oak_planks' if y % 2 else 'spruce_planks') if t < 0.42 else 'white_concrete' if t < 0.5 else CU if (x + z) % 9 else 'waxed_weathered_cut_copper')
        k.set(SHIP, round(high) + 1, z, 'dark_oak_log[axis=z]')
    low, high = lines(z1)
    k.fill(SHIP, round(low) - 1, z1 + 1, SHIP, round(high) + 1, z1 + 1, 'dark_oak_log[axis=y]').set(SHIP, round(low) - 2, z1 + 1, STAND.replace('false', 'true'))
    k.fill(SHIP, 10, z0 - 1, SHIP, 17, z0 - 1, 'dark_oak_planks').fill(SHIP, 12, z0 - 2, SHIP, 17, z0 - 2, 'dark_oak_planks').set(SHIP, 13, z0 - 2, CU).set(SHIP, 16, z0 - 2, CU)
    # Windows of the old cabin, now over the door.
    for a in (-4, -1, 2):
        k.fill(SHIP + a, 8, z0, SHIP + a + 2, 10, z0, 'glass_pane').fill(SHIP + a, 7, z0 - 1, SHIP + a + 2, 7, z0 - 1, 'dark_oak_stairs[facing=south,half=top]')
    for a in (-5, -2, 2, 5):
        k.fill(SHIP + a, 7, z0, SHIP + a, 11, z0, 'white_concrete')
    k.fill(SHIP - 5, 11, z0, SHIP + 5, 11, z0, 'white_concrete').fill(SHIP - 1, 8, z0, SHIP + 1, 10, z0, 'glass_pane')


def boathouse(k):
    hull(k)
    for z in range(72, 93):
        for x in range(SHIP - 7, SHIP + 8):
            slip = z > 81 and 2 <= abs(x - SHIP) <= 4
            if not slip:
                k.set(x, 1, z, DECK if abs(x - SHIP) < 7 else 'stripped_spruce_log[axis=z]')
                if z < 77:
                    k.set(x, 0, z, BASE)
    for z in (72, 77, 82, 87, 92):
        for s in (-1, 1):
            k.fill(SHIP + s * 7, -4, z, SHIP + s * 7, 5, z, 'dark_oak_log[axis=y]')
            if z > 80:
                k.fill(SHIP + s, -4, z, SHIP + s, 1, z, POST)
            if z < 90:
                k.set(SHIP + s * 7, 5, z + 1, 'dark_oak_stairs[facing=north,half=top]')
    for s in (-1, 1):
        for z in range(73, 82):
            if z != 77:
                k.set(SHIP + s * 7, 2, z, 'spruce_planks').set(SHIP + s * 7, 3, z, 'glass_pane').set(SHIP + s * 7, 4, z, 'glass_pane').set(SHIP + s * 7, 5, z, 'spruce_planks')
        for z in range(83, 92):
            if z != 87:
                k.set(SHIP + s * 7, 2, z, 'spruce_fence')
    for x in range(SHIP - 6, SHIP + 7):
        k.fill(x, 2, 72, x, 5, 72, 'dark_oak_log[axis=y]' if abs(x - SHIP) in (2, 6) else 'spruce_planks')
        if 3 <= abs(x - SHIP) <= 5:
            k.fill(x, 3, 72, x, 4, 72, 'glass_pane')
    k.fill(SHIP - 1, 2, 72, SHIP + 1, 4, 72, 'air').fill(SHIP - 2, 5, 71, SHIP + 2, 5, 71, 'dark_oak_slab[type=top]').set(SHIP - 2, 4, 71, LAMP).set(SHIP + 2, 4, 71, LAMP)
    boat(k, SHIP - 3, 87, 'z', 4).set(SHIP - 3, 1, 83, 'spruce_fence')
    boat(k, SHIP + 3, 88, 'z', 4, wood='birch')
    # A new boat on the stocks, its ribs still bare, and the bench it is made at.
    k.fill(SHIP + 1, 2, 77, SHIP + 5, 2, 77, 'dark_oak_log[axis=x]').set(SHIP + 6, 3, 77, 'dark_oak_stairs[facing=west,half=top]').set(SHIP, 3, 77, 'dark_oak_stairs[facing=east,half=top]')
    for x in range(SHIP + 1, SHIP + 6, 2):
        for s in (-1, 1):
            k.set(x, 2, 77 + s, 'spruce_stairs[facing=%s,half=top]' % ('north' if s < 0 else 'south')).set(x, 3, 77 + s, 'spruce_fence')
    k.set(SHIP + 4, 2, 73, 'smithing_table').set(SHIP + 5, 2, 73, 'stonecutter[facing=south]').set(SHIP + 6, 2, 73, 'barrel[facing=up]').set(SHIP + 6, 3, 73, 'lantern').set(SHIP + 6, 2, 74, 'barrel[facing=west]').set(SHIP + 3, 2, 73, 'spruce_slab[type=top]')
    for z in (74, 75):
        k.set(SHIP - 6, 2, z, 'barrel[facing=east]').set(SHIP - 6, 3, z, 'barrel[facing=east]')
    # The loft where sails are sewn.
    k.fill(SHIP - 6, 6, 73, SHIP + 6, 6, 81, DECK).fill(SHIP - 6, 6, 81, SHIP + 6, 6, 81, 'dark_oak_log[axis=x]').fill(SHIP - 6, 6, 77, SHIP - 5, 6, 80, 'air')
    k.flight(SHIP - 5, 2, 80, 'north', 5, 2, 'spruce_stairs', head=4)
    k.fill(SHIP - 4, 7, 76, SHIP - 4, 7, 81, 'spruce_fence').fill(SHIP - 5, 7, 81, SHIP + 5, 7, 81, 'spruce_fence')
    k.rug(SHIP - 1, 75, SHIP + 3, 79, 7, 'white', 'light_blue')
    k.set(SHIP + 4, 7, 74, 'loom[facing=west]').set(SHIP + 5, 7, 76, 'white_wool').set(SHIP + 5, 7, 77, 'white_wool').set(SHIP + 5, 8, 76, 'light_blue_wool').set(SHIP + 5, 7, 79, 'barrel[facing=up]').set(SHIP - 3, 7, 74, 'spruce_slab[type=top]').set(SHIP - 2, 7, 74, 'spruce_slab[type=top]')
    k.set(SHIP - 2, 8, 74, 'lantern').chair(SHIP - 2, 7, 75, 'north').set(SHIP + 5, 7, 80, 'white_bed[facing=north,part=foot]').set(SHIP + 5, 7, 79, 'white_bed[facing=north,part=head]').set(SHIP + 1, 7, 74, 'chiseled_bookshelf[facing=south,slot_1_occupied=true]')
    for z in (78, 84, 90):
        y = next(y for y in range(9, 17) if not k.empty(SHIP, y, z))
        lamp(k, SHIP, y - 1, z, drop=y - 11 if z == 78 else y - 7)
    for x, z in ((SHIP - 3, 75), (SHIP + 3, 75), (SHIP + 3, 79)):
        k.set(x, 5, z, LAMP)


def bridge(k):
    """Stone over the arm of water between the quay and the rock, high enough for a boat to pass."""
    for z in range(76, 89):
        t = (z - 82) / 6.0
        h = 1 + 2.6 * (1 - t * t) + max(0, z - 82) / 3
        arch = 2.6 * math.sqrt(max(0, 1 - ((z - 82) / 4.4) ** 2)) if abs(z - 82) <= 4.4 else -5
        top, slab = int(h), h - int(h) >= 0.5
        for x in range(-93, -88):
            for y in range(-4, top + 1):
                if y > arch:
                    k.set(x, y, z, 'polished_andesite' if y == top and -93 < x < -89 else TRIM if abs(y - arch) < 1.2 and x in (-93, -89) and arch > 0 else STONE)
            if -93 < x < -89:
                k.set(x, top + 1, z, 'polished_andesite_slab' if slab else 'air')
            else:
                k.set(x, top + 1, z, STONE if z in (77, 82, 87) else 'stone_brick_wall')
                if z in (77, 87):
                    k.set(x, top + 2, z, STAND)
                elif z == 82:
                    k.set(x, top + 2, z, CU + '_slab')


def lighthouse(k):
    """A white tower with green bands that climb round it, a watch room that leans out under the light, and the light itself."""
    cx, cz = LIGHT
    for a, b, r, h in ((0, 0, 6.3, 0.62), (-4, 3, 3.2, 0.7), (3, 4, 3.0, 0.6), (4, -3, 2.6, 0.7), (-4, -3, 2.8, 0.8)):
        k.ball(cx + a, 0, cz + b, r, ROCK, squash=h, rough=0.22)
    k.fill(cx - 8, 4, cz - 8, cx + 8, 7, cz + 8, 'air').disc(cx, 3, cz, 5.2, {'stone_bricks': 2, 'cobblestone': 1, 'mossy_cobblestone': 1}).disc(cx, -4, cz, 5.5, 'stone')
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            if k.get(x, 3, z) and k.empty(x, 4, z) and math.hypot(x - cx, z - cz) > 4.7 and k.rng.random() < 0.25 and z > cz - 3:
                k.set(x, 4, z, {'fern': 2, 'short_grass': 1, 'moss_carpet': 2})
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7):
            r, a = math.hypot(x - cx, z - cz), math.degrees(math.atan2(z - cz, x - cx)) % 360
            for y in range(4, 27):
                wall = 4.3 - (y - 4) * 0.052
                if r <= 2.6:
                    k.set(x, y, z, 'air')
                elif r <= wall:
                    green = (a / 120 + y / 13) % 1 < 0.42
                    slit = r > 2.6 and min((a - 90 * i) % 360 for i in range(4)) < 14 and (y - 4) % 7 in (3, 4) and int(a // 90) == (y // 7) % 4
                    k.set(x, y, z, 'light_blue_stained_glass' if slit else BASE if y == 4 else CU if green else TRIM)
            # The watch room and the gallery round the light.
            for y, reach, block in ((24, 4.3, TRIM), (25, 5.0, CU), (26, 5.4, TRIM)):
                if 2.6 < r <= reach:
                    k.set(x, y, z, block)
            if r <= 5.4:
                k.set(x, 26, z, TRIM if r > 4.4 else DECK)
            if 4.4 < r <= 5.4:
                post = a % 45 * r * math.pi / 180 < 0.9
                for y in range(27, 31):
                    k.set(x, y, z, TRIM if post or y == 30 else 'white_concrete' if y == 27 else 'light_blue_stained_glass')
            if r <= 5.9:
                k.set(x, 31, z, CU if r > 3.6 else TRIM)
                if r > 4.9:
                    k.set(x, 32, z, 'waxed_oxidized_copper_bars')
            if 2.4 < r <= 3.4:
                k.fill(x, 32, z, x, 35, z, 'yellow_stained_glass')
            for j, reach in enumerate((4.3, 3.6, 2.6, 1.6, 0.8)):
                if r <= reach and r > reach - 1.9:
                    k.set(x, 36 + j, z, CU)
    for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        k.fill(cx + a, 32, cz + b, cx + a, 35, cz + b, TRIM)
    k.fill(cx, 32, cz, cx, 32, cz, 'waxed_copper_block').fill(cx - 1, 33, cz - 1, cx + 1, 34, cz + 1, 'ochre_froglight[axis=y]').fill(cx, 35, cz, cx, 40, cz, 'waxed_copper_block').set(cx, 41, cz, GOLD).set(cx, 42, cz, 'waxed_oxidized_lightning_rod[facing=up]')
    helix(k, cx, cz, 1.0, 2.4, 4, 27, 'smooth_stone_slab', turn=0.25, per=8)
    k.fill(cx, 4, cz, cx, 26, cz, 'stripped_dark_oak_log[axis=y]')
    for y in (9, 15, 21):
        k.set(cx, y, cz, FROG)
    k.fill(cx - 1, 4, cz - 5, cx + 1, 6, cz - 3, 'air').fill(cx - 2, 4, cz - 4, cx - 2, 7, cz - 4, TRIM).fill(cx + 2, 4, cz - 4, cx + 2, 7, cz - 4, TRIM).fill(cx - 1, 7, cz - 4, cx + 1, 7, cz - 4, TRIM).set(cx, 7, cz - 4, GOLD).fill(cx - 1, 3, cz - 5, cx + 1, 3, cz - 3, 'polished_andesite')
    # Where the keeper lives: a bed, a stove, a table and a ladder to the light.
    k.set(cx - 4, 27, cz + 1, 'red_bed[facing=south,part=foot]').set(cx - 4, 27, cz + 2, 'red_bed[facing=south,part=head]').set(cx + 4, 27, cz + 1, 'smoker[facing=west,lit=true]').set(cx + 4, 27, cz, 'barrel[facing=west]').set(cx + 4, 28, cz, 'lantern')
    k.set(cx + 1, 27, cz + 4, 'spruce_slab[type=top]').set(cx, 27, cz + 4, 'spruce_slab[type=top]').set(cx, 28, cz + 4, 'candle[candles=3,lit=true]').set(cx - 1, 27, cz + 4, 'spruce_stairs[facing=west]').set(cx - 4, 27, cz - 1, 'barrel[facing=up]').set(cx - 4, 28, cz - 1, 'potted_cornflower')
    k.fill(cx + 3, 27, cz - 3, cx + 3, 31, cz - 3, 'ladder[facing=west]').fill(cx + 4, 27, cz - 3, cx + 4, 31, cz - 3, TRIM).set(cx + 4, 32, cz - 3, 'waxed_oxidized_copper_bars').set(cx + 3, 32, cz - 3, 'air')
    k.set(cx, 30, cz - 4, LAMP)


def shore(k):
    """The island with its willow, the stones to it, the path round the lake and the planks from the rock to the wall's walk."""
    ix, iz = ISLE
    k.disc(ix, 0, iz, 2.6, 'grass_block').disc(ix, -1, iz, 3.0, 'dirt').disc(ix, -2, iz, 3.4, 'clay').disc(ix, -3, iz, 3.6, 'stone')
    k.tree(ix - 1, 1, iz + 1, 8, 'oak_log', 'oak_leaves', 3.4, 'willow', lean=0.1)
    k.set(ix + 1, 1, iz - 2, 'air').set(ix + 2, 1, iz + 1, 'firefly_bush').set(ix + 1, 1, iz + 2, 'blue_orchid')
    seat(k, ix + 1, 1, iz, 'east', 1, 'spruce_stairs')
    for i, (x, z) in enumerate(((-54, 106), (-52, 105), (-51, 105), (-49, 104), (-53, 106))):
        k.fill(x, -4, z, x, 0, z, 'stone').set(x, 0, z, 'mossy_cobblestone' if i % 2 else 'polished_andesite')
    dirt = {'gravel': 3, 'dirt_path': 3, 'andesite': 1}
    k.path([(-45, 77), (-45, 90), (-46, 104), (-46, 114), (-52, 119), (-64, 119), (-74, 119)], 2, dirt)
    for x, z, way in ((-47, 84, 'west'), (-47, 100, 'west'), (-60, 118, 'north')):
        k.set(x, 1, z, 'air')
        seat(k, x, 1, z, way, 2, 'spruce_stairs')
    for x, z in ((-45, 81), (-45, 96), (-46, 111), (-56, 119), (-68, 119)):
        k.set(x, 0, z, BASE).set(x, 1, z, 'polished_tuff_wall').set(x, 2, z, STAND)
    # A jetty for one, and planks from the rock to the land.
    k.fill(-53, 0, 93, -46, 0, 94, DECK).fill(-53, 1, 93, -46, 2, 94, 'air')
    for z in (92, 95):
        k.fill(-53, -3, z, -53, 1, z, POST).set(-53, 2, z, STAND if z == 92 else 'spruce_slab')
    for x in range(-103, -95):
        k.set(x, 1, 94, 'spruce_slab').set(x, 1, 95, 'spruce_slab')
    for x in (-103, -99):
        for z in (93, 96):
            k.fill(x, -3, z, x, 2, z, POST).set(x, 3, z, STAND if x == -99 else 'spruce_slab')
    for i, (x, z) in enumerate(((-95, 94), (-95, 95), (-94, 94), (-94, 95))):
        k.fill(x, 0, z, x, 1 + i // 2, z, 'cobblestone').set(x, 2 + i // 2, z, 'cobblestone_stairs[facing=east]')
    k.fill(-96, 0, 94, -96, 1, 95, 'cobblestone').fill(-96, 2, 94, -95, 5, 95, 'air').set(-95, 2, 94, 'cobblestone_stairs[facing=east]').set(-95, 2, 95, 'cobblestone_stairs[facing=east]').fill(-94, 4, 94, -94, 6, 95, 'air')


SPOTS = ((-101, 2, 76), (-79, 2, 76), (-65, 2, 76), (-72, 2, 82), (-68, 2, 90), (-76, 2, 103), (-53, 1, 93), (-57, 1, 105), (-86, 4, 93))


def words(k):
    """The names of things, each on a small stone or on a wall."""
    for x, z, out, lines in ((-74, 69, 'north', ('THE QUAY', 'Fish, boats and', 'a lighthouse')), (-66, 69, 'north', ('THE PIER', 'Nine places to', 'fish. No hurry')), (-95, 69, 'north', ('THE QUAY', 'Lighthouse over', 'the bridge'))):
        k.fill(x, 1, z, x, 3, z, 'polished_tuff').set(x, 4, z, CU + '_slab')
        plate(k, x, 3, z - 1, out, *lines)
    plate(k, SHIP - 2, 3, 71, 'north', 'BOATHOUSE', 'It sailed once', 'and is dry now')
    plate(k, SHIP + 2, 3, 71, 'north', 'BOATHOUSE', 'Sail loft', 'upstairs')
    plate(k, LIGHT[0] - 2, 5, LIGHT[1] - 5, 'north', 'LIGHTHOUSE', 'Mind the stairs')
    plate(k, LIGHT[0] + 2, 5, LIGHT[1] - 5, 'north', 'LIGHTHOUSE', 'The light is at', 'the very top')
    k.marker('quay.door', PIER, 1, 66, 'north')


def main():
    k = Quarter('capitol_quay')
    k.sink = 4
    lake(k)
    quay(k)
    bridge(k)
    lighthouse(k)
    boathouse(k)
    pier(k)
    shore(k)
    sailing(k, -81, 95)
    k.fill(-79, 1, 101, -77, 1, 101, 'spruce_slab')
    boat(k, -97, 81, 'x', 4)
    boat(k, -76, 83, 'z', 3, wood='birch')
    boat(k, -64, 95, 'z', 3)
    words(k)
    for i, at in enumerate(SPOTS):
        k.mark('fishing_spot_%d' % (i + 1), *at)
    k.mark('pier_end', PIER, 2, END + 4).mark('lighthouse', LIGHT[0], 4, LIGHT[1] - 6).mark('sail_loft', SHIP + 1, 7, 77)
    k.entrance(PIER, 1, 67).entrance(-100, 1, 67).entrance(-45, 1, 78)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
