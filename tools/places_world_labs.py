"""The three wrecked labs of the server world, where people mend a doorway into the copies.

Each has an outline of its own. The first is a white dome with a radio mast through it, the second an assembly hall with a crane that gave
way, the third a cooling tower with a bite out of it. What the game reads of them, the ring, the pipes, the desk and the bed for the
generator, stands where it stood in the older drawings, only a few blocks further in because the plots have grown.
"""

import math

from craft import DIRS
from places_world import BACK, DIM, FOOT, GREY, LAMP, PALE, SPOIL, Works

OX, WE = 'oxidized_cut_copper', 'weathered_cut_copper'
# The eight pieces of a ring as steps across and up from its middle, clockwise from the top.
PIECES = (((-1, 3), (0, 3), (1, 3)), ((2, 2), (2, 3), (3, 2)), ((3, -1), (3, 0), (3, 1)), ((2, -3), (2, -2), (3, -2)),
          ((-1, -3), (0, -3), (1, -3)), ((-3, -2), (-2, -3), (-2, -2)), ((-3, -1), (-3, 0), (-3, 1)), ((-3, 2), (-2, 2), (-2, 3)))
LEAVES = (((-1, 2), (0, 2), (1, 2)), ((2, -1), (2, 0), (2, 1)), ((-1, -2), (0, -2), (1, -2)), ((-2, -1), (-2, 0), (-2, 1)))
READS = ('READS: ring bay with the tunnel ring (7 across, 2 deep) lying in pieces on a dais, the clear slots of the missing segments marked by the markers block; control room with a desk '
         'position facing the ring; cable trench desk to ring; coolant trench tank to ring; generator room with a bed for the machine; stores with loot spots. PLACE: the floor of the rooms sits '
         'level with the ground at y 1 and the earth banks are part of the build, coarse dirt with nothing over it takes on what grows there. No signs or books. ')
HEAD = 'LORE: a wrecked MFLUX laboratory, one of the places where the company worked on its tunnels. Everybody who staffed it is long gone. PURPOSE: the place a player rebuilds a doorway, found in rings round the Capitol. ' + READS


class Lab(Works):
    """A lab and its fittings. The ring stands on a dais at y 2 with its middle at y 6."""

    def fit(self, axis, centre, standing, line, tank, cable, desk, bed, power):
        """Puts in what the code of the doorways reads and clears the room it needs. standing maps a piece to its state and its six blocks: o, w or a dot for nothing."""
        cx, cy, cz = centre

        def at(u, v, d):
            return [cx + u, cy + v, cz + d] if axis == 'z' else [cx + d, cy + v, cz + u]
        marks = {}
        for u in range(-3, 4):
            for v in range(-3, 4):
                for d in (-2, -1, 0, 1, 2, 3):
                    self.set(*at(u, v, d), 'air')
        for n, piece in enumerate(PIECES, 1):
            state, blocks = standing.get(n, ('missing', '......'))
            cells = [at(u, v, d) for u, v in piece for d in (0, 1)]
            marks['ring_segment_%d' % n] = {'state': state, 'cells': cells}
            for cell, b in zip(cells, blocks):
                self.set(*cell, {'o': OX, 'w': WE, '.': 'air'}[b])
        for n, leaf in enumerate(LEAVES, 1):
            marks['aperture_leaf_%d' % n] = [at(u, v, 0) for u, v in leaf]
        marks['ring'] = {'axis': axis, 'centre': [cx, cy, cz], 'span': 7, 'layers': 2, 'segments': 8, 'note': 'segments 1..8 run clockwise from the top as seen along the axis'}
        runs = []
        for points in (line, cable):
            run = [list(points[0])]
            for a, b in zip(points, points[1:]):
                for i in range(1, max(abs(b[0] - a[0]), abs(b[2] - a[2])) + 1):
                    run.append([a[0] + (b[0] > a[0]) * i - (b[0] < a[0]) * i, 1, a[2] + (b[2] > a[2]) * i - (b[2] < a[2]) * i])
            runs.append(run)
            for x, _, z in run:
                self.set(x, 0, z, FOOT).air(x, 1, z, x, 4, z)
        marks['coolant_line'], marks['coolant_tank'], marks['cable'] = runs[0], list(tank), runs[1]
        way = DIRS[desk[1]]
        x0, _, z0, x1, _, z1 = desk[2]
        marks['desk'] = {'pos': list(desk[0]), 'facing': desk[1], 'footprint': list(desk[2])}
        self.air(min(x0, x0 - way[0] * 2), 2, min(z0, z0 - way[1] * 2), max(x1, x1 - way[0] * 2), 4, max(z1, z1 - way[1] * 2))
        marks['generator_bed'], marks['power_point'] = list(bed), list(power)
        self.air(bed[0] - 1, 2, bed[2] - 1, bed[3] + 1, 5, bed[5] + 1)
        self.fill(*tank, OX).fill(*desk[2], OX).fill(*bed, OX).set(*power, 'air')
        marks['aperture_note'] = "leaf cells lie in the ring's first layer, inside the hole"
        self.facts['markers'] = marks
        return self

    def dais(self, x0, z0, x1, z1, skip=()):
        """The step the ring stands on: dark stone with its corners off and a painted rim."""
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                corner = min(x - x0, x1 - x) + min(z - z0, z1 - z)
                if corner < 2:
                    continue
                rim = corner == 2 or x in (x0, x1) or z in (z0, z1)
                self.set(x, 2, z, ('yellow_concrete' if (x + z) % 4 < 2 else 'black_concrete') if rim else FOOT)
        for x in range(x0 + 2, x1 - 1):
            for z, d in ((z0 - 1, 'south'), (z1 + 1, 'north')):
                if (x, z) not in skip and (x0 + x1) // 2 - 3 < x < (x0 + x1) // 2 + 3:
                    self.set(x, 2, z, 'polished_deepslate_stairs[facing=%s]' % d)
        for z in range(z0 + 2, z1 - 1):
            for x, d in ((x0 - 1, 'east'), (x1 + 1, 'west')):
                if (x, z) not in skip and (z0 + z1) // 2 - 3 < z < (z0 + z1) // 2 + 3:
                    self.set(x, 2, z, 'polished_deepslate_stairs[facing=%s]' % d)
        return self

    def coil(self, x, z, y0, y1, dead=True):
        """A coil tower beside the ring, two by two, wound with copper."""
        for y in range(y0, y1 + 1):
            for dx in (0, 1):
                for dz in (0, 1):
                    self.set(x + dx, y, z + dz, 'polished_deepslate' if (y - y0) % 3 == 0 else 'waxed_cut_copper' if (y - y0) % 3 == 1 else 'waxed_exposed_cut_copper')
        self.set(x, y1 + 1, z, 'waxed_weathered_lightning_rod[facing=up]').set(x + 1, y1 + 1, z + 1, 'waxed_weathered_lightning_rod[facing=up]')
        self.set(x + 1, y1 + 1, z, 'polished_deepslate_slab[type=bottom]').set(x, y1 + 1, z + 1, LAMP if not dead else 'waxed_oxidized_copper_bulb[lit=false]')
        return self


def _lorry(k, x, y, z, n):
    """A lorry with a flat bed n long that came in from the west backwards. x, z is the front of its cab, seen from the north west corner."""
    for i in range(4):
        for j in range(3):
            for h in range(4):
                edge = j in (0, 2)
                k.set(x + i, y + h, z + j, ('black_concrete' if i in (1,) and edge else 'gray_concrete') if h == 0 else 'air' if i == 0 and h == 3 else
                      'black_stained_glass' if h == 2 and i in (0, 1) else 'orange_concrete' if h < 3 or i else 'air')
    for i in range(4, n + 4):
        sag = 0 if abs(i - 9) > 1 else 1
        for j in range(3):
            if sag:
                k.set(x + i, y, z + j, 'polished_deepslate' if (i + j) % 2 else 'air')
                continue
            k.set(x + i, y, z + j, 'black_concrete' if j != 1 and i in (6, 7, n + 1, n + 2) else 'gray_concrete' if j == 1 else 'air')
            k.set(x + i, y + 1, z + j, 'spruce_slab[type=bottom]')
    return k


def dome_lab():
    """lab_wreck_a: a white dome with a radio mast through it."""
    k = Lab('lab_wreck_a', (56, 34, 50), HEAD + 'VARIANT A, the broken dome: the radio mast in the north east corner came down over the lab, took the front out of the dome and stayed. Straight line of '
            'segment door, bay, window and control room, so the ring shows through the hole from the gate. Somebody laid planks up the mast afterwards and lived at the top of it for a while.',
            was={'size': [46, 16, 36], 'offset': [4, 11]}, zone_facts={n: {'lit': True} for n in ('bay', 'ctrl', 'gen', 'st1', 'st2')})
    cx, cz, r = 26, 22, 12
    k.zone('bay', 19, 2, 15, 33, 5, 29).zone('ctrl', 22, 2, 31, 30, 5, 38).zone('gen', 35, 2, 17, 44, 5, 28).zone('st1', 9, 2, 15, 17, 5, 20).zone('st2', 9, 2, 22, 17, 5, 29)
    k.ways_in((26, 2, 0), (55, 2, 22), (26, 2, 49))
    foot, top = (49.0, 2.0, 4.0), (11.0, 26.5, 27.0)

    def off(x, y, z):
        """How far a cell is from the middle of the fallen mast."""
        d = [top[i] - foot[i] for i in range(3)]
        t = max(0, min(1, sum((p - f) * v for p, f, v in zip((x, y, z), foot, d)) / sum(v * v for v in d)))
        return math.dist((x, y, z), [foot[i] + d[i] * t for i in range(3)])

    # Floors and the low rooms round the bay.
    k.fill(8, 0, 14, 45, 0, 30, FOOT).fill(8, 0, 30, 31, 0, 40, FOOT)
    roof = {'smooth_stone': 3, 'light_gray_concrete': 3, 'andesite': 1}
    k.halls(8, 14, 18, 30, 1, 7, 'cyan_terracotta', roof=roof, tiles='polished_andesite').fill(9, 2, 21, 17, 6, 21, 'light_gray_concrete').fill(9, 4, 21, 17, 4, 21, 'cyan_terracotta')
    k.halls(34, 16, 45, 29, 1, 7, 'yellow_terracotta', 'polished_andesite', roof)
    k.halls(21, 30, 31, 39, 1, 7, 'orange_terracotta', 'smooth_stone', roof, 'light_gray_concrete')
    k.halls(8, 30, 21, 40, 1, 6, 'green_terracotta', {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1}, roof)
    # The bay: a round hall whose sides are cut off by the rooms below and that is whole again over their roofs.
    for x in range(12, 41):
        for z in range(8, 37):
            d = math.hypot(x - cx, z - cz)
            low = z <= 13 or 19 <= x <= 33 and z <= 29
            if d <= r + 0.35 and low:
                k.set(x, 0, z, FOOT).set(x, 1, z, 'yellow_concrete' if (x in (21, 31) and 17 <= z <= 27 or z in (17, 27) and 21 <= x <= 31) and (x + z) % 4 < 2 else
                                               'polished_andesite' if (x + z) % 2 else 'smooth_stone')
            for y in range(2, 25):
                if d <= r - 0.65 and (y > 7 or low):
                    k.set(x, y, z, 'air')
                elif r - 0.65 < d <= r + 0.35 and y < 12 and (y > 7 or z <= 13):
                    side = (math.atan2(z - cz, x - cx) / math.tau * 8 - 0.5) % 8
                    k.set(x, y, z, 'deepslate_tiles' if y < 3 or y == 8 else 'waxed_oxidized_cut_copper' if y == 11 else k.pick((int(side * 2), y > 9), GREY))
    k.fill(18, 2, 14, 18, 6, 14, 'polished_deepslate').fill(34, 2, 14, 34, 6, 15, 'polished_deepslate')

    # The dome. Two of its eight ribs still stand in the hole, one of them only from the top down.
    def gone(x, y, z):
        if off(x, y, z) < 3.4 + 0.7 * k.noise(x + y, z, 0.9):
            return True
        half = 3.4 + max(0, y - 9) * 0.4
        return z < cz + (y - 19) * 0.8 and abs(x - cx - 0.5) < half + 1.5 * k.noise(x * 2, y * 2, 0.6)

    def bare(i, y):
        return i == 5 and 15 <= y <= 17 or i == 6 and (y < 21 and y > 11)
    k.dome2(cx, 12, cz, r, gone=gone, bare=bare)
    k.disc(cx, 23, cz, 4, 'polished_deepslate', inner=4).disc(cx, 24, cz, 3, 'waxed_oxidized_cut_copper', inner=3)
    for x, z in ((23, 24), (24, 25), (28, 25)):
        k.fill(x, 25, z, x, 26 + (x == 24), z, 'waxed_weathered_lightning_rod[facing=up]')
    for x in range(12, 41):
        for z in range(8, 37):
            d = math.hypot(x - cx, z - cz)
            if r + 0.35 < d <= r + 1.35:
                a = (math.degrees(math.atan2(z - cz, x - cx)) - 22.5) % 45
                if min(a, 45 - a) < 5.5:
                    k.fill(x, 2 if z <= 13 else 8, z, x, 11, z, 'polished_deepslate')
                elif z > 13 or abs(x - cx) > 5:
                    k.set(x, 11, z, 'waxed_oxidized_cut_copper_stairs[facing=%s,half=top]' % (('west' if x > cx else 'east') if abs(x - cx) > abs(z - cz) else 'north' if z > cz else 'south'))
    # The segment door: the pieces of the ring came in this way. Its leaf hangs from one hinge.
    k.air(cx - 3, 2, 9, cx + 3, 8, 13)
    for x in range(cx - 4, cx + 5):
        for y in range(8, 12):
            if k.get(x, y, 10) or k.get(x, y, 11):
                if abs(x - cx - 0.5) < 2.6 + (y - 8) * 0.5:
                    k.air(x, y, 9, x, y, 12)
    k.stripes(cx - 4, 2, 10, cx - 4, 8, 10).stripes(cx + 4, 2, 10, cx + 4, 8, 10)
    for i in range(3):
        k.set(cx + 5 + i, 2, 8 - i // 2, 'light_gray_concrete').set(cx + 5 + i, 3, 8 - i // 2, 'orange_concrete').set(cx + 5 + i, 4, 8 - i // 2, 'light_gray_concrete')
    # Windows round the drum, a few of them whole.
    for i in range(16):
        a = math.tau * (i + 0.5) / 16
        for off_a in (-0.07, 0.07):
            x, z = round(cx + math.cos(a + off_a) * r), round(cz + math.sin(a + off_a) * r)
            if z > 12:
                for y in (9, 10):
                    k.set(x, y, z, 'glass_pane' if k.rng.random() < 0.6 else 'air')

    # The gallery on the roofs of the rooms, inside the dome.
    k.fill(19, 7, 15, 19, 7, 29, 'smooth_stone_slab[type=top]').fill(33, 7, 17, 33, 7, 29, 'smooth_stone_slab[type=top]').fill(20, 7, 29, 32, 7, 29, 'smooth_stone_slab[type=top]')
    k.rail(((19, 24), (19, 29), (33, 29), (33, 17)), 8, 'iron_bars').rail(((19, 15), (19, 16)), 8, 'iron_bars')
    k.air(24, 8, 29, 28, 8, 29).fill(24, 8, 29, 28, 8, 29, 'glass_pane').air(30, 8, 29, 31, 8, 29)
    k.flight(20, 2, 17, 'south', 6, 2, 'polished_andesite_stairs', rail=None, head=5)
    k.fill(19, 7, 23, 20, 7, 23, 'smooth_stone_slab[type=top]').set(20, 8, 24, 'iron_bars').set(21, 7, 23, 'air')
    k.fill(21, 2, 17, 21, 2, 17, 'air')
    for i in range(6):
        k.set(21, 3 + i, 17 + i, 'iron_bars')
    # Out onto the roofs, west and east.
    for x, d in ((14, 'west'), (38, 'east')):
        k.air(x, 8, 21, x, 10, 22).set(x, 8, 20, 'polished_deepslate').set(x, 8, 23, 'polished_deepslate')

    lab_a_rooms(k)
    lab_a_yard(k, foot, top)

    # The mast itself, bent feet, planks and the nest.
    k.lattice(foot, top, 1.7, 1.0)
    path = k.planks([(48, 2.0, 7), (44, 5.6, 9), (11, 28.0, 29)], 'spruce_slab')
    k.set(12, 25, 26, 'orange_concrete').set(17, 22, 23, 'white_concrete')
    for x, y, z in path[6::5]:
        k.soft(x, math.ceil(y) - 2, z, 'spruce_fence')
    tx, ty, tz = 10, 28, 28
    k.fill(tx - 3, ty - 1, tz - 2, tx + 1, ty - 1, tz + 3, 'spruce_slab[type=top]').air(tx - 3, ty, tz - 2, tx + 1, ty + 2, tz + 3)
    k.rail(((tx + 1, tz - 2), (tx - 3, tz - 2), (tx - 3, tz + 3), (tx, tz + 3)), ty, 'spruce_fence')
    k.set(tx - 2, ty, tz - 1, 'spruce_stairs[facing=east]').set(tx - 2, ty, tz + 2, 'red_bed[facing=north,part=foot]').set(tx - 2, ty, tz + 1, 'red_bed[facing=north,part=head]')
    k.set(tx - 1, ty, tz - 1, 'barrel[facing=up]').set(tx - 1, ty + 1, tz - 1, 'lantern')
    k.fill(tx - 4, ty - 2, tz + 1, tx - 3, ty - 1, tz + 1, 'orange_concrete')
    k.fill(tx - 5, ty - 2, tz + 1, tx - 5, ty, tz + 1, 'red_stained_glass').set(tx - 5, ty - 1, tz + 1, 'shroomlight')
    for dx, dz in ((-1, 0), (0, 1), (0, -1)):
        k.set(tx - 5 + dx, ty - 1, tz + 1 + dz, 'red_stained_glass')

    k.fit('z', (26, 6, 21), {3: ('standing', 'ooooow'), 4: ('standing', 'oowoow'), 5: ('standing', 'owwwow'), 6: ('standing', 'wwwoww'), 7: ('broken', '..w.o.')},
          ((41, 1, 19), (41, 1, 25), (32, 1, 25)), (41, 1, 17, 42, 1, 18), ((26, 1, 34), (26, 1, 26)), ((26, 2, 35), 'north', (24, 1, 35, 28, 1, 36)), (38, 1, 21, 40, 1, 23), (37, 2, 22))
    return k


def lab_a_rooms(k):
    """The bay's fittings and the rooms round it."""
    cx = 26
    k.dais(21, 18, 31, 25, skip={(26, 26)})
    k.air(21, 2, 18, 31, 2, 18)
    # Coil towers beside the ring and the hoist over it, from which the last piece was being let down.
    k.coil(20, 25, 2, 9).coil(32, 19, 2, 8, dead=False).coil(32, 23, 2, 9)
    for x in range(14, 39):
        if not 28 <= x <= 30:
            k.set(x, 13, 22, 'polished_deepslate' if x % 4 else 'waxed_weathered_cut_copper')
    k.dangle(25, 12, 22, 2, end='waxed_weathered_copper_grate').set(24, 10, 22, 'polished_deepslate_slab[type=top]').set(26, 10, 22, 'polished_deepslate_slab[type=top]')
    # What came down: plates of the dome in the north east of the bay.
    k.rubble(31, 14, 4, {'white_concrete': 3, 'light_gray_concrete': 2, 'gravel': 2, 'polished_deepslate': 1}, y=2, h=3)
    k.rubble(21, 14, 2.5, SPOIL, y=2, h=1)
    for x, z in ((22, 27), (30, 16)):
        k.fill(x, 2, z, x, 3, z, 'iron_bars').set(x, 4, z, 'polished_deepslate').set(x, 5, z, 'sea_lantern')
    # The control room: a wide window onto the ring, desks along the sides, the board.
    k.air(24, 2, 30, 28, 6, 30).set(24, 6, 30, 'glass_pane').set(28, 6, 30, 'glass_pane').set(28, 5, 30, 'glass_pane')
    k.fill(23, 1, 30, 29, 1, 30, 'polished_deepslate').fill(23, 2, 30, 23, 6, 30, 'polished_deepslate').fill(29, 2, 30, 29, 6, 30, 'polished_deepslate')
    k.fill(22, 4, 30, 22, 5, 30, 'glass_pane').fill(30, 4, 30, 30, 5, 30, 'glass_pane')
    k.racks(22, 2, 33, 'east', 1, 3).console(23, 2, 36, 'east', 3, body='gray_concrete', face='polished_deepslate_stairs', screens=('black_stained_glass', 'cyan_terracotta', 'black_concrete'))
    k.air(22, 2, 34, 23, 4, 36)
    for z in (32, 33, 34, 35):
        k.set(22, 2, z, 'polished_deepslate_stairs[facing=west,half=top]').set(22, 3, z, 'black_stained_glass' if z % 2 else 'cyan_terracotta')
    k.racks(30, 2, 33, 'west', 3, 3, live=0.2)
    k.board(21, 4, 36, 'east', 4)
    k.set(30, 2, 37, 'light_gray_concrete').set(30, 3, 37, 'flower_pot')
    k.strip(23, 7, 32, 29, 32, live=0.9).strip(23, 7, 37, 29, 37, live=0.5)
    k.dangle(27, 6, 33, 1).door(26, 2, 39, 'south', 'waxed_weathered_copper_door', opened=True)
    # Out of the control room into the canteen.
    k.air(21, 2, 37, 21, 3, 37)
    k.fill(9, 2, 31, 9, 2, 35, 'smooth_stone').set(9, 2, 33, 'smoker[facing=east,lit=false]').set(9, 2, 34, 'water_cauldron[level=2]').set(9, 3, 31, 'brewing_stand').set(9, 3, 35, 'flower_pot')
    k.fill(9, 4, 31, 9, 4, 35, 'spruce_shelf[facing=east]').fill(10, 5, 31, 10, 5, 35, 'smooth_stone_slab[type=top]')
    k.table(12, 2, 33, 4, 1, 'birch', ('decorated_pot', 'candle[candles=2,lit=true]'), 'birch_stairs').table(12, 2, 37, 4, 1, 'birch', ('cake[bites=3]', 'flower_pot'), 'birch_stairs')
    k.set(13, 2, 38, 'air').set(14, 2, 39, 'birch_stairs[facing=east,half=bottom]')
    k.set(19, 2, 31, 'light_gray_concrete').set(19, 3, 31, 'dispenser[facing=south]').set(19, 4, 31, 'orange_concrete').set(18, 2, 31, 'composter').rug(11, 32, 16, 39, 2, 'gray')
    k.set(17, 6, 32, 'sea_lantern').set(17, 6, 38, 'sea_lantern').set(13, 3, 33, 'lantern').set(12, 3, 37, 'candle[candles=3,lit=true]').set(11, 6, 34, 'sea_lantern').set(15, 6, 34, 'light_gray_stained_glass').set(15, 6, 38, 'light_gray_stained_glass').set(19, 6, 35, 'light_gray_stained_glass')
    k.fill(20, 2, 32, 20, 3, 34, 'bookshelf').set(20, 3, 33, 'chiseled_bookshelf[facing=west,slot_1_occupied=true]').set(20, 4, 33, 'potted_dead_bush')
    k.air(14, 2, 30, 15, 3, 30)
    # Stores: spares for the ring in the first, coats and beds in the second.
    k.air(18, 2, 15, 18, 3, 16).air(18, 2, 26, 18, 3, 27)
    k.shelving(9, 2, 15, 'south', 0).shelving(16, 2, 15, 'south', 7, 4)
    k.air(9, 2, 15, 9, 5, 15).fill(9, 2, 17, 9, 2, 18, 'waxed_' + WE).set(9, 3, 17, 'waxed_' + OX).set(10, 2, 18, 'waxed_exposed_copper_grate')
    k.drums(13, 2, 18, 5, 2).set(13, 6, 18, 'iron_chain[axis=y]').set(13, 5, 18, 'iron_chain[axis=y]').set(13, 4, 18, 'grindstone[face=ceiling,facing=north]')
    k.set(11, 7, 18, 'sea_lantern').set(15, 7, 18, 'sea_lantern')
    k.lockers(15, 2, 22, 'south', 6)
    k.bed(10, 2, 25, 'west', 'light_gray').bed(10, 2, 27, 'west', 'orange').set(9, 2, 26, 'barrel[facing=up]').set(9, 3, 26, 'candle[candles=1,lit=true]')
    k.bench(13, 2, 25, 'south', 3, 'birch_stairs').set(11, 7, 26, 'sea_lantern').set(15, 7, 25, 'sea_lantern').set(11, 7, 23, 'sea_lantern').set(17, 5, 25, 'waxed_copper_bulb[lit=true]')
    # The generator room: a gantry of pipes from the tank over the bed to the stack.
    k.air(34, 2, 24, 34, 5, 26).fill(34, 2, 23, 34, 6, 23, 'polished_deepslate').fill(34, 2, 27, 34, 6, 27, 'polished_deepslate').fill(34, 6, 23, 34, 6, 27, 'yellow_concrete')
    k.pipe([(43, 5, 17), (43, 5, 28)], 'waxed_weathered_cut_copper').pipe([(36, 6, 17), (36, 6, 28)], 'waxed_oxidized_copper').pipe([(43, 2, 28), (43, 5, 28)], 'waxed_weathered_cut_copper')
    k.fill(35, 2, 28, 39, 3, 28, 'gray_concrete').racks(39, 2, 28, 'north', 4, 3, live=0.15)
    k.drums(35, 2, 18, 3, 1).set(44, 2, 24, 'anvil[facing=north]').set(44, 2, 25, 'crafting_table').set(44, 2, 26, 'smooth_stone')
    k.air(40, 7, 19, 43, 7, 26).set(37, 7, 19, 'sea_lantern').set(37, 7, 26, 'sea_lantern')
    for z in (19, 22, 25):
        k.set(40, 10, z, 'sea_lantern' if z != 22 else 'light_gray_stained_glass').set(43, 10, z, 'light_gray_stained_glass')
    k.dangle(41, 9, 22, 2, end='waxed_copper_bulb[lit=true]')
    k.set(34, 4, 21, 'waxed_copper_bulb[lit=true]').set(45, 4, 18, 'waxed_copper_bulb[lit=true]').set(45, 4, 26, 'waxed_copper_bulb[lit=true]')
    k.air(45, 2, 21, 45, 4, 22).fill(45, 5, 20, 45, 5, 23, 'polished_deepslate').fill(45, 2, 20, 45, 4, 20, 'polished_deepslate').fill(45, 2, 23, 45, 4, 23, 'polished_deepslate')
    # Loot, where the old lists had it.
    for x, z, d, kind in ((17, 16, 'west', 'chest'), (10, 20, 'north', 'barrel'), (15, 20, 'north', 'barrel'), (9, 23, 'east', 'chest'), (16, 28, 'south', 'barrel'), (10, 28, 'south', 'barrel'),
                          (22, 38, 'east', 'chest'), (30, 38, 'west', 'barrel'), (44, 28, 'west', 'chest'), (35, 17, 'east', 'barrel')):
        k.loot(x, 2, z, d, 'lab_wreck_a', kind)
        k.air(x, 3, z, x, 4, z)
    return cx


def lab_a_yard(k, foot, top):
    """The land round it: apron and gate in the north, the stack in the east, the way in for staff in the south, banks in the west."""
    for x0, x1, z, out in ((8, 17, 13, 'south'), (35, 46, 15, 'south')):
        for x in range(x0, x1 + 1):
            k.set(x, 7, z, 'polished_deepslate_slab[type=top]')
            if (x - x0) % 4 == 0:
                k.fill(x, 1, z, x, 6, z, 'polished_deepslate')
    for z in range(15, 31):
        k.set(46, 7, z, 'polished_deepslate_slab[type=top]')
        if (z - 15) % 5 == 0:
            k.fill(46, 1, z, 46, 6, z, 'polished_deepslate')
    k.number(36, 2, 15, 'north', '2')
    # A vent house on the generator's roof and hatches on the others.
    k.ring(39, 8, 18, 44, 9, 27, 'light_gray_concrete').fill(39, 10, 18, 44, 10, 27, {'smooth_stone': 3, 'light_gray_concrete': 3, 'andesite': 1}).air(40, 8, 19, 43, 9, 26)
    for z in range(19, 27):
        k.set(44, 9, z, 'iron_bars' if z % 4 else 'polished_deepslate').set(39, 9, z, 'iron_bars' if z % 4 else 'polished_deepslate')
    k.set(41, 11, 20, 'waxed_weathered_copper_grate').set(41, 11, 24, 'waxed_weathered_copper_grate')
    for x, z in ((10, 17), (10, 25), (11, 35)):
        k.set(x, 7, z, GREY).fill(x, 8, z, x, 9, z, 'light_gray_concrete').set(x + 1, 9, z, 'light_gray_concrete').set(x + 1, 8, z, 'iron_bars')
    # The stack, a waisted tower on the east side with its top bitten off.
    sx, sz = 50, 34
    for y in range(1, 21):
        rr = 4.3 - 1.5 * math.sin(min(1, y / 19) * math.pi * 0.62)
        k.disc(sx, y, sz, rr - 1, 'air')
        for x in range(sx - 6, sx + 7):
            for z in range(sz - 6, sz + 7):
                d = math.hypot(x - sx, z - sz)
                if rr - 0.65 < d <= rr + 0.4 and y < 18 + 2.2 * k.noise(x, z, 0.8, 2):
                    k.set(x, y, z, 'deepslate_tiles' if y < 3 else ('orange_concrete' if y in (15, 16) else k.pick((int(math.atan2(z - sz, x - sx) * 1.4), y // 3), GREY)))
    k.disc(sx, 0, sz, 5, FOOT).disc(sx, 1, sz, 3, 'gravel').air(sx - 5, 2, sz, sx - 3, 3, sz).rubble(sx, sz, 2.5, SPOIL, y=2, h=1)
    k.pipe([(43, 5, 29), (43, 5, 34), (47, 5, 34)], 'waxed_weathered_cut_copper', r=1, joint='polished_deepslate', every=5)
    k.pipe([(38, 1, 32), (38, 4, 32), (38, 4, 30)], 'waxed_oxidized_cut_copper', r=0).pipe([(36, 1, 32), (36, 3, 32), (36, 3, 30)], 'waxed_oxidized_cut_copper', r=0)
    # The apron. It is cracked, the paint is going and the road runs out of the gate.
    for x in range(0, 56):
        for z in range(0, 14):
            wide = 4 if z < 5 else 4 + (z - 4) * 2.2
            if abs(x - 26) <= wide + 1.2 * k.noise(x, z, 0.5) or (abs(x - 49) < 4 and abs(z - 4) < 4):
                crack = abs(k.noise(x, z, 0.42, 3)) < 0.09
                k.soft(x, 1, z, 'coarse_dirt' if crack and k.rng.random() < 0.6 else 'gravel' if crack else k.pick((x // 5, z // 5, 'slab'), {'gray_concrete': 3, 'light_gray_concrete': 1, 'stone': 1, 'andesite': 1}))
                if x == 26 and z % 4 < 2 and not crack:
                    k.set(x, 1, z, 'yellow_concrete')
    for x in range(19, 34):
        if x % 3 and k.get(x, 1, 8):
            k.set(x, 1, 8, 'yellow_concrete')
    # The gate, its bar and the hut of whoever lifted it.
    for x in (20, 32):
        k.fill(x, 2, 3, x + 1, 5, 4, 'light_gray_concrete').stripes(x, 2, 3, x + 1, 3, 4).fill(x, 6, 3, x + 1, 6, 4, 'polished_deepslate_slab[type=bottom]')
    k.set(20, 6, 3, LAMP).set(33, 6, 3, 'waxed_oxidized_copper_bulb[lit=false]')
    for i in range(5):
        k.set(22 + i, 4 + i // 2, 3, 'red_concrete' if i % 2 else 'white_concrete')
    k.set(29, 2, 2, 'red_concrete').set(30, 2, 2, 'white_concrete').set(31, 2, 3, 'red_concrete')
    k.box(15, 2, 19, 6, 1, 5, GREY, 'smooth_stone', 'polished_deepslate').fill(16, 3, 2, 18, 4, 2, 'glass_pane').fill(15, 3, 3, 15, 4, 5, 'glass_pane').air(17, 2, 6, 17, 3, 6)
    k.ring(14, 5, 1, 20, 5, 7, 'polished_deepslate_slab[type=bottom]').fill(16, 2, 3, 18, 2, 3, 'spruce_slab[type=top]').set(17, 2, 4, 'spruce_stairs[facing=south]').set(16, 3, 3, 'flower_pot')
    k.set(18, 4, 5, 'wall_torch[facing=west]').set(18, 2, 5, 'barrel[facing=up]')
    k.fence([(12, 3), (3, 3), (3, 12)], 2, gaps=0.3).fence([(36, 3), (43, 3)], 2, gaps=0.35)
    # Plates of the dome where they hit the apron.
    for px, pz, n in ((33, 9, 3), (18, 9, 2), (38, 11, 2)):
        for i in range(-n, n + 1):
            for j in range(-1, 2):
                y = 2 + (n - abs(i)) // 2 + (j == 0)
                k.soft(px + i, y, pz + j, k.pick((px, i // 2), PALE) if abs(i) < n or j == 0 else 'polished_deepslate')
                if y > 2:
                    k.soft(px + i, y - 1, pz + j, 'light_gray_concrete')
    # The mast's foundation, half torn out of the ground.
    k.fill(46, 1, 1, 53, 1, 7, 'light_gray_concrete').fill(47, 2, 1, 52, 2, 2, 'light_gray_concrete').fill(48, 3, 1, 51, 3, 1, 'light_gray_concrete')
    for x, z in ((47, 2), (52, 2), (47, 6), (52, 6)):
        k.set(x, 2 + (z == 2), z, 'polished_deepslate').set(x, 3 + (z == 2), z, 'waxed_weathered_lightning_rod[facing=up]')
    k.cable((52, 4, 2), (54, 2, 12), 0, 'iron_chain[axis=y]')
    # The staff door: a cutting between walls, a bench to smoke on, a van that was going to be fetched.
    k.fill(25, 1, 40, 27, 1, 49, {'light_gray_concrete': 3, 'gravel': 1, 'stone': 1}).fill(24, 1, 40, 24, 3, 43, GREY).fill(28, 1, 40, 28, 3, 43, GREY).fill(24, 5, 40, 28, 5, 41, 'polished_deepslate_slab[type=bottom]')
    k.fill(24, 4, 40, 24, 4, 40, 'polished_deepslate').fill(28, 4, 40, 28, 4, 40, 'polished_deepslate').set(25, 4, 40, DIM)
    k.fill(29, 1, 43, 45, 1, 48, 'gravel').fill(29, 1, 40, 45, 1, 42, 'gravel').fill(46, 1, 40, 55, 1, 48, {'gravel': 3, 'coarse_dirt': 1})
    k.van(41, 2, 45, 'west')
    k.bench(33, 2, 40, 'south', 3, 'birch_stairs').set(34, 2, 40, 'cauldron')
    k.fill(55, 1, 19, 46, 1, 24, {'gray_concrete': 4, 'gravel': 2, 'light_gray_concrete': 1}).fence([(52, 18), (52, 10)], 2, gaps=0.3).fence([(54, 25), (54, 28)], 2)
    k.fill(47, 1, 10, 51, 1, 17, 'gravel')
    for z in (11, 15):
        k.fill(48, 2, z, 50, 3, z + 1, 'waxed_oxidized_cut_copper').fill(48, 4, z, 50, 4, z + 1, 'polished_deepslate')
        for x in (48, 50):
            k.set(x, 5, z, 'waxed_weathered_lightning_rod[facing=up]').set(x, 5, z + 1, 'waxed_weathered_lightning_rod[facing=up]')

    def height(x, z):
        """The bank: up to the roofs in the west and south west, low elsewhere, always down to the edge."""
        edge = min(x, z, 55 - x, 49 - z)
        far = math.hypot(max(0, 9 - x, x - 20), max(0, 15 - z, z - 39))
        h = 8.4 - far * (0.85 if z > 14 else 1.35)
        h = max(h, 5.4 - math.hypot(max(0, x - 32), max(0, z - 38)) * 0.9) if x > 31 and z > 29 and x < 37 else h
        h = max(h, 4.6 - math.hypot(max(0, x - 39), max(0, 15 - z)) * 0.75) if x > 37 and z < 16 else h
        h += 1.1 * k.noise(x, z, 0.21, 5) + 0.7 * k.noise(x, z, 0.8, 6)
        return min(max(1, h), 1 + edge * (0.8 + 0.25 * k.noise(x, z, 0.4, 7)))
    for x in range(8, 19):
        for z in range(14, 41):
            top_y = 7 if z <= 30 else 6
            if math.hypot(x - 26, z - 22) > 13.4 and k.empty(x, top_y + 1, z) and not (18 < z < 25 and x > 8):
                if x < 13 + 2 * k.noise(x, z, 0.7) or z > 32:
                    k.set(x, top_y + 1, z, 'coarse_dirt')
    k.land(height)


RUST = {'waxed_exposed_cut_copper': 5, 'waxed_exposed_copper': 3, 'waxed_cut_copper': 2, 'brown_terracotta': 1}
CRANE = ('yellow_concrete', 'yellow_concrete', 'yellow_terracotta')


def crane_lab():
    """lab_wreck_b: the hall where the rings were put together, with a crane that ran out of it over the yard."""
    k = Lab('lab_wreck_b', (56, 30, 52), HEAD + 'VARIANT B, the long hall: the ring faces east and west, the control room is on the east side, stores in two cells along the north wall and the '
            'generator room to the south. The hall is where the pieces were put together. A crane on two rails brought them in from the yard and it broke its back with one on the hook. The roof '
            'stands, the damage is in the floor and the gable, and the top of the ring hangs by its chains.',
            was={'size': [48, 15, 42], 'offset': [16, 6]}, zone_facts={n: {'lit': True} for n in ('bay', 'ctrl', 'st1', 'st2', 'gen')})
    k.zone('bay', 21, 2, 19, 37, 5, 33).zone('ctrl', 39, 2, 22, 47, 5, 30).zone('st1', 21, 2, 9, 28, 5, 17).zone('st2', 30, 2, 9, 37, 5, 17).zone('gen', 22, 2, 35, 33, 5, 43)
    k.ways_in((0, 2, 26), (55, 2, 26), (28, 2, 51))
    mid, ribs = 26, (20, 25, 30, 34, 38, 43, 48)
    roof = {'smooth_stone': 3, 'light_gray_concrete': 3, 'andesite': 1}
    k.fill(20, 0, 8, 48, 0, 34, FOOT).fill(21, 0, 34, 34, 0, 44, FOOT)

    # The hall: walls with piers, windows high up, a round roof of rusted sheet and a broken fan of glass at its west end.
    k.air(21, 2, 19, 47, 18, 33)
    for x in range(20, 49):
        for z in range(19, 34):
            k.set(x, 1, z, 'yellow_concrete' if x in (22, 36) and x < 38 and z % 2 and 21 < z < 31 else 'smooth_stone' if (x // 2 + z // 2) % 2 else 'polished_andesite')
        for z in (18, 34):
            for y in range(1, 12):
                k.set(x, y, z, FOOT if y < 3 else 'polished_andesite' if y == 3 else 'waxed_exposed_cut_copper' if y == 11 else k.pick((x // 3, z, y // 4), {'light_gray_concrete': 4, 'white_concrete': 1, 'smooth_stone': 2}))
            if x not in ribs and (x - 20) % 5 in (2, 3) or x in (31, 32, 36, 45, 46):
                for y in (8, 9):
                    k.set(x, y, z, 'glass_pane' if k.rng.random() < 0.7 else 'air')
    for x in ribs:
        k.fill(x, 1, 17, x, 11, 17, 'polished_deepslate').fill(x, 1, 35, x, 11, 35, 'polished_deepslate')
        k.fill(x, 2, 19, x, 9, 19, 'polished_deepslate').fill(x, 2, 33, x, 9, 33, 'polished_deepslate')
    k.barrel(20, 48, 11, mid, 8, ribs, RUST, seam='polished_andesite', glass='light_gray_stained_glass')
    for x in range(22, 47):
        if x % 5 in (2, 3):
            k.set(x, 20, mid, 'waxed_oxidized_copper_grate').set(x, 21, mid, 'polished_deepslate_slab[type=bottom]')
    for x in (20, 48):
        for z in range(18, 35):
            for y in range(2, 20):
                if y > 11 and math.hypot(z - mid, y - 11) > 7.3 or y <= 11 and z in (18, 34):
                    continue
                if x == 48:
                    if y > 7 or not 21 <= z <= 31:
                        k.set(x, y, z, 'glass_pane' if math.hypot(z - mid, y - 13) < 2.6 else 'polished_deepslate' if math.hypot(z - mid, y - 13) < 3.6 else k.pick((z // 3, y // 3), {'waxed_exposed_cut_copper': 3, 'waxed_exposed_copper': 2}) if y > 7 else k.pick((z // 3, y // 3, 'low'), GREY))
                elif y < 10:
                    k.set(x, y, z, 'air' if 21 <= z <= 31 else 'light_gray_concrete')
                elif y == 10:
                    k.set(x, y, z, 'yellow_concrete' if z % 4 < 2 else 'black_concrete')
                elif z in (22, 26, 30) or y == 15:
                    k.set(x, y, z, 'polished_deepslate')
                else:
                    k.set(x, y, z, 'light_gray_stained_glass_pane' if k.rng.random() < 0.55 and not 22 < z < 28 else 'air')
    # The doors of the hall: one leaf slid aside, one lying on the apron.
    k.fill(19, 2, 17, 19, 9, 21, 'air')
    for z in range(16, 21):
        for y in range(2, 10):
            k.set(19, y, z, 'polished_deepslate' if z in (16, 20) or y in (2, 9) else 'orange_terracotta' if (z + y) % 7 == 0 else 'waxed_exposed_cut_copper')
    for x in range(12, 19):
        for z in range(27, 32):
            k.set(x, 2, z, 'polished_deepslate_slab[type=bottom]' if x in (12, 18) or z in (27, 31) else 'waxed_exposed_cut_copper_slab[type=bottom]')

    # Rails for the crane inside and out, with a walk beside the northern one.
    for z in (19, 33):
        for x in range(2, 48):
            k.set(x, 10, z, k.pick((x // 4, z), {'yellow_concrete': 3, 'yellow_terracotta': 1})).set(x, 11, z, 'rail[shape=east_west]' if x > 21 or z == 19 and x > 9 or x < 7 else 'air')
    k.fill(2, 10, 20, 38, 10, 20, 'waxed_exposed_copper_grate').air(20, 11, 20, 20, 13, 20).fill(2, 11, 21, 37, 11, 21, 'iron_bars').air(16, 11, 21, 18, 11, 21).set(17, 11, 21, 'iron_bars')
    for x in (3, 11):
        for z, d in ((19, 1), (33, -1)):
            k.fill(x, 1, z, x, 9, z, 'polished_deepslate').fill(x + 1, 1, z, x + 1, 9, z, 'yellow_concrete').beam((x - 2, 1, z - 2 * d), (x, 9, z), 'polished_deepslate')
            k.beam((x, 9, z), (x + 4, 6, z), 'polished_deepslate').beam((x + 1, 9, z), (x - 1, 6, z), 'yellow_concrete')
            k.fill(x - 2, 1, z - 2, x + 2, 1, z + 2, 'light_gray_concrete')

    crane_rooms(k, roof)
    crane_yard(k)
    k.fit('x', (29, 6, 26), {1: ('broken', '.ww.o.'), 4: ('standing', 'wwowwo'), 5: ('standing', 'wwoooo'), 6: ('standing', 'ooowww'), 7: ('broken', '..wo.w')},
          ((31, 1, 40), (31, 1, 36), (28, 1, 36), (28, 1, 32)), (31, 1, 41, 32, 1, 42), ((44, 1, 26), (34, 1, 26)), ((45, 2, 26), 'west', (45, 1, 24, 46, 1, 28)), (24, 1, 38, 26, 1, 40), (27, 2, 39))
    # What is left of the top piece hangs by its chains from the inner bridge of the crane.
    for z in range(19, 34):
        k.set(29, 13, z, 'yellow_concrete' if z % 5 else 'black_concrete').set(30, 13, z, 'yellow_concrete' if z % 5 else 'black_concrete')
    for x, z in ((30, 25), (29, 26), (29, 27)):
        k.fill(x, 10, z, x, 12, z, 'iron_chain[axis=y]')
    return k


def crane_rooms(k, roof):
    """The inside of the hall and the rooms along it."""
    k.dais(24, 21, 34, 31, skip={(35, 26)})
    # Stores in the north. Heavy things in the first, the crew's own in the second.
    k.halls(20, 8, 38, 18, 1, 7, 'cyan_terracotta', 'polished_andesite', roof).fill(29, 2, 9, 29, 6, 17, 'light_gray_concrete').fill(29, 4, 9, 29, 4, 17, 'cyan_terracotta')
    for x in range(20, 39):
        for y in range(2, 8):
            k.set(x, y, 18, 'polished_andesite' if y < 4 else 'cyan_terracotta' if y == 4 else k.pick((x // 3, 'n'), {'light_gray_concrete': 4, 'white_concrete': 2}))
    k.air(25, 2, 18, 26, 4, 18).air(33, 2, 18, 34, 4, 18)
    for x in (24, 27, 32, 35):
        k.fill(x, 2, 18, x, 5, 18, 'polished_deepslate')
    k.shelving(23, 2, 9, 'south', 1).shelving(28, 2, 9, 'south', 6, 4)
    for i in range(4):
        k.set(22 + i, 2, 13, 'spruce_slab[type=bottom]')
    k.fill(22, 2, 12, 25, 2, 13, 'spruce_slab[type=top]').fill(23, 3, 12, 24, 3, 13, 'waxed_weathered_cut_copper').set(22, 3, 12, 'waxed_exposed_copper_grate').set(25, 3, 13, 'waxed_weathered_cut_copper_stairs[facing=west]')
    k.dangle(24, 6, 13, 2, end='grindstone[face=ceiling,facing=east]').drums(27, 2, 13, 3, 1)
    k.lockers(37, 2, 9, 'south', 0).lockers(36, 2, 9, 'south', 5).bench(32, 2, 12, 'north', 4, 'birch_stairs')
    k.bed(36, 2, 13, 'east', 'light_gray').bed(36, 2, 15, 'east', 'orange').set(37, 2, 14, 'barrel[facing=up]').set(37, 3, 14, 'lantern')
    k.set(30, 2, 13, 'smoker[facing=east,lit=false]').set(30, 2, 14, 'water_cauldron[level=1]').set(30, 2, 15, 'smooth_stone').set(30, 3, 15, 'flower_pot').set(30, 3, 13, 'brewing_stand')
    for x, z in ((22, 11), (26, 11), (26, 15), (22, 15), (32, 15), (35, 11), (32, 10), (35, 15)):
        k.set(x, 7, z, 'sea_lantern')
    k.set(29, 5, 12, LAMP).set(24, 7, 11, 'light_gray_stained_glass')
    # The generator room in the south.
    k.halls(21, 34, 34, 44, 1, 7, 'yellow_terracotta', 'polished_andesite', roof)
    for x in range(21, 35):
        for y in range(2, 7):
            k.set(x, y, 34, 'polished_andesite' if y < 4 else 'yellow_terracotta' if y == 4 else 'light_gray_concrete')
    k.air(26, 2, 34, 29, 5, 34).fill(25, 2, 34, 25, 6, 34, 'polished_deepslate').fill(30, 2, 34, 30, 6, 34, 'polished_deepslate').stripes(25, 6, 34, 30, 6, 34)
    k.air(27, 2, 44, 28, 4, 44).fill(26, 2, 44, 26, 5, 44, 'polished_deepslate').fill(29, 2, 44, 29, 5, 44, 'polished_deepslate').set(27, 5, 44, 'polished_deepslate').set(28, 5, 44, 'polished_deepslate')
    k.pipe([(32, 2, 40), (32, 5, 40), (32, 5, 35)], 'waxed_weathered_cut_copper').pipe([(22, 5, 38), (22, 5, 43), (30, 5, 43)], 'waxed_oxidized_cut_copper')
    k.racks(33, 2, 36, 'west', 4, 3, live=0.2).drums(23, 2, 42, 4, 1).set(30, 2, 43, 'anvil[facing=east]').set(29, 2, 43, 'air')
    for x, z in ((24, 36), (30, 38), (25, 42), (31, 42), (30, 36)):
        k.set(x, 7, z, 'sea_lantern' if (x, z) != (30, 36) else 'light_gray_stained_glass')
    k.set(21, 4, 40, LAMP).set(34, 4, 41, LAMP)
    # The control room, a box in the east end of the hall with a gallery for guests on its lid.
    k.halls(38, 21, 48, 31, 1, 7, 'orange_terracotta', 'smooth_stone', 'polished_andesite', 'light_gray_concrete')
    k.air(38, 2, 24, 38, 6, 28).fill(38, 2, 23, 38, 6, 23, 'polished_deepslate').fill(38, 2, 29, 38, 6, 29, 'polished_deepslate').set(38, 6, 24, 'glass_pane').set(38, 6, 28, 'glass_pane').set(38, 5, 24, 'glass_pane')
    k.fill(38, 4, 22, 38, 5, 22, 'glass_pane').fill(38, 4, 30, 38, 5, 30, 'glass_pane')
    k.racks(47, 2, 22, 'west', 0).racks(44, 2, 22, 'south', 3, 3, live=0.2).board(41, 4, 31, 'north', 5)
    for x in (41, 42, 43, 44):
        k.set(x, 2, 30, 'polished_deepslate_stairs[facing=north,half=top]').set(x, 3, 30, 'black_stained_glass' if x % 2 else 'cyan_terracotta')
    k.chair(42, 2, 29, 'south', 'gray_wool_stairs').chair(44, 2, 29, 'south', 'gray_wool_stairs')
    k.strip(41, 7, 24, 46, 24, live=1).strip(41, 7, 29, 46, 29, live=0.5)
    k.door(48, 2, 23, 'east', 'waxed_exposed_copper_door', opened=True)
    k.flight(39, 2, 19, 'east', 6, 2, 'polished_andesite_stairs', head=5)
    k.fill(45, 7, 19, 47, 7, 20, 'polished_andesite').fill(38, 7, 32, 47, 7, 33, 'polished_andesite').air(45, 8, 19, 47, 12, 20)
    k.rail(((38, 22), (38, 33)), 8, 'iron_bars').rail(((39, 21), (44, 21)), 8, 'iron_bars')
    for z in (23, 25, 27, 29):
        k.chair(41, 8, z, 'west', 'gray_wool_stairs').chair(43, 8, z, 'west', 'gray_wool_stairs')
    k.set(46, 8, 32, 'birch_stairs[facing=east,half=top]').set(46, 8, 31, 'birch_slab[type=top]').set(46, 8, 30, 'birch_stairs[facing=west,half=top]').set(46, 9, 31, 'candle[candles=2,lit=true]').set(46, 9, 32, 'flower_pot')
    for x in range(39, 48):
        k.set(x, 10, 19, 'yellow_concrete').set(x, 11, 19, 'rail[shape=east_west]')
    # Up from the gallery to the walk along the rail.
    k.fill(38, 7, 19, 38, 10, 20, 'polished_deepslate').air(38, 11, 19, 38, 13, 20).set(38, 11, 19, 'rail[shape=east_west]')
    k.set(45, 8, 21, 'air').set(44, 8, 21, 'air')
    for i in range(3):
        k.set(41 - i, 8 + i, 21, 'polished_andesite_stairs[facing=west]').fill(41 - i, 8, 21, 41 - i, 7 + i, 21, 'polished_andesite')
    k.set(38, 10, 21, 'waxed_exposed_copper_grate').air(38, 11, 21, 38, 13, 21).set(37, 11, 21, 'iron_bars')
    k.set(38, 8, 21, 'polished_andesite').set(38, 9, 21, 'polished_andesite')
    # The bay's floor has gone in one corner. Benches for the fitters, a cradle with a piece on it.
    for x in range(21, 27):
        for z in range(29, 34):
            if math.hypot(x - 23, z - 32) < 2.6 + 0.8 * k.noise(x, z, 1.1) and x > 20:
                k.set(x, 1, z, 'water' if math.hypot(x - 23, z - 32) < 1.7 else 'gravel').set(x, 0, z, 'polished_deepslate')
                if x < 26 and k.rng.random() < 0.25:
                    k.set(x, 1, z, 'iron_bars')
    k.fill(32, 2, 33, 37, 2, 33, 'smooth_stone_slab[type=top]').set(32, 2, 33, 'crafting_table').set(35, 2, 33, 'smithing_table').set(33, 3, 33, 'lantern').set(36, 3, 33, 'grindstone[face=floor,facing=north]')
    k.fill(33, 5, 34, 36, 6, 34, 'spruce_planks').set(34, 5, 33, 'tripwire_hook[facing=north]').set(35, 5, 33, 'tripwire_hook[facing=north]')
    k.fill(22, 2, 19, 23, 2, 20, 'polished_deepslate').fill(22, 3, 19, 23, 3, 20, 'waxed_weathered_cut_copper').fill(24, 3, 19, 24, 3, 20, 'waxed_weathered_cut_copper_stairs[facing=west,half=top]').fill(21, 3, 19, 21, 3, 20, 'waxed_weathered_cut_copper_stairs[facing=east,half=top]').fill(21, 2, 19, 21, 2, 20, 'polished_deepslate')
    for x, z in ((23, 23), (35, 23), (23, 28), (35, 29)):
        k.pendant(x, 13, z, LAMP if x != 23 or z != 28 else 'waxed_oxidized_copper_bulb[lit=false]')
    for x, z in ((36, 21), (24, 33)):
        k.fill(x, 2, z, x, 3, z, 'iron_bars').set(x, 4, z, 'polished_deepslate').set(x, 5, z, 'sea_lantern')
    for x, z, d, kind in ((21, 9, 'east', 'chest'), (28, 16, 'west', 'barrel'), (22, 16, 'north', 'barrel'), (30, 10, 'east', 'chest'), (37, 16, 'west', 'barrel'), (31, 16, 'north', 'barrel'),
                          (40, 22, 'south', 'chest'), (47, 30, 'north', 'barrel'), (33, 43, 'west', 'chest'), (22, 36, 'east', 'barrel')):
        k.loot(x, 2, z, d, 'lab_wreck_b', kind)
        k.air(x, 3, z, x, 4, z)


def crane_yard(k):
    """The yard under the crane, the fuel tank and the stacks behind the generator, banks in the north and east."""
    # The crane's bridge has broken in the middle. One half still hangs from its rail.
    for x in (7, 9):
        k.beam((x, 14, 19), (x, 10, 25), CRANE, 3).beam((x, 15, 19), (x, 11, 25), CRANE, 3)
        k.beam((x, 12, 34), (x, 3, 27), CRANE, 3).beam((x, 11, 34), (x, 2, 27), CRANE, 3)
    for z, y in ((20, 14), (23, 12), (25, 11)):
        k.set(8, y, z, 'polished_deepslate')
    for z, y in ((33, 11), (31, 8), (29, 5)):
        k.set(8, y, z, 'polished_deepslate')
    k.fill(6, 11, 19, 10, 12, 19, 'polished_deepslate').fill(6, 11, 33, 10, 11, 33, 'polished_deepslate')
    # The end of the walk, where somebody ate his lunch.
    k.fill(1, 10, 19, 3, 10, 22, 'waxed_exposed_copper_grate').rail(((4, 22), (1, 22), (1, 19)), 11, 'iron_bars').set(2, 11, 21, 'gray_wool_stairs[facing=east]').set(3, 11, 21, 'barrel[facing=up]').set(3, 12, 21, 'lantern').air(3, 11, 20, 3, 13, 20)
    # Its cab, reached from the walk.
    k.fill(12, 10, 21, 14, 10, 23, 'polished_deepslate').ring(12, 11, 21, 14, 13, 23, 'yellow_concrete').air(13, 11, 21, 13, 12, 21).air(13, 11, 22, 13, 13, 22).fill(13, 11, 23, 13, 12, 23, 'glass_pane')
    k.fill(12, 12, 22, 12, 12, 22, 'glass_pane').fill(14, 12, 22, 14, 12, 22, 'glass_pane').fill(12, 14, 21, 14, 14, 23, 'polished_deepslate_slab[type=bottom]').set(13, 11, 22, 'gray_wool_stairs[facing=north]')
    k.fill(13, 13, 21, 13, 13, 21, 'yellow_concrete')
    # The piece it carried. It went through the bed of the lorry that was waiting for it.
    _lorry(k, 3, 2, 29, 13)
    for u, v in ((-3, -1), (-3, 0), (-3, 1), (-2, 2), (-2, 3), (-1, 3), (0, 3), (1, 3), (2, 2), (2, 3), (-2, -2)):
        for d in (0, 1):
            x, y = 10 + u, 5 + v
            k.set(x, y, 29 + d, 'waxed_weathered_cut_copper' if k.rng.random() < 0.45 else 'waxed_oxidized_cut_copper')
    k.dangle(8, 10, 25, 1).dangle(9, 9, 26, 1)
    # The apron: big slabs, cracks, a painted way in for the lorries.
    for x in range(0, 21):
        for z in range(14, 41):
            if (z - 26) ** 2 / (11 + 1.5 * k.noise(x, z, 0.4)) ** 2 + (max(0, 6 - x) / 9) ** 2 < 1:
                crack = abs(k.noise(x, z, 0.36, 3)) < 0.08
                k.soft(x, 1, z, 'coarse_dirt' if crack and k.rng.random() < 0.5 else 'gravel' if crack else k.pick((x // 5, z // 5, 'slab'), {'gray_concrete': 3, 'light_gray_concrete': 2, 'stone': 1, 'andesite': 1}))
                if z in (23, 29) and x % 5 < 3 and not crack:
                    k.set(x, 1, z, 'yellow_concrete')
    for z in range(21, 32):
        k.set(20, 1, z, 'yellow_concrete' if z % 4 < 2 else 'black_concrete')
    # Gate posts, one with the number of the place on it.
    k.fill(1, 1, 9, 2, 8, 13, 'light_gray_concrete').fill(1, 9, 9, 2, 9, 13, 'polished_deepslate_slab[type=bottom]').number(1, 3, 10, 'west', '5')
    k.fence([(2, 36), (2, 48), (14, 48)], 2, gaps=0.3).fill(1, 1, 34, 2, 4, 35, 'light_gray_concrete').fill(1, 5, 34, 2, 5, 35, 'polished_deepslate_slab[type=bottom]')
    # The tank on its saddles and three stacks.
    for x in range(7, 18):
        for y in range(2, 9):
            for z in range(37, 45):
                d = math.hypot(y - 5.2, z - 41)
                if d <= 3.1:
                    k.set(x, y, z, 'black_concrete' if d <= 2.2 and x not in (7, 17) else 'polished_deepslate' if x in (9, 15) and d > 2.2 else 'orange_concrete' if x == 12 and d > 2.2 else k.pick((x // 3, y // 2, z // 3), {'white_concrete': 4, 'light_gray_concrete': 2, 'calcite': 1}))
    for x in (9, 15):
        k.fill(x, 1, 38, x, 3, 44, 'polished_deepslate')
    k.set(12, 9, 41, 'iron_trapdoor[half=bottom,open=false]').ladder(12, 45, 2, 7, 'south', back='polished_andesite').pipe([(17, 3, 41), (19, 3, 41), (19, 3, 38), (21, 3, 38)], 'waxed_oxidized_cut_copper')
    for x, z, top in ((22, 46, 21), (25, 46, 18), (32, 46, 15)):
        for y in range(1, top + 1):
            k.set(x, y, z, 'polished_deepslate' if y < 3 else 'orange_concrete' if y in (top - 2, top - 3) else 'light_gray_concrete').set(x + 1, y, z, 'polished_deepslate' if y < 3 else 'orange_concrete' if y in (top - 2, top - 3) else 'smooth_stone')
            k.set(x, y, z + 1, 'polished_deepslate' if y < 3 else 'orange_concrete' if y in (top - 2, top - 3) else 'smooth_stone').set(x + 1, y, z + 1, 'polished_deepslate' if y < 3 else 'orange_concrete' if y in (top - 2, top - 3) else 'andesite')
        k.set(x, top + 1, z, 'cobblestone_wall').set(x + 1, top + 1, z + 1, 'cobblestone_wall')
        k.fill(x, 5, 45, x + 1, 6, 45, 'waxed_weathered_cut_copper')
    # Floodlights: two masts stand, one lies on its face.
    for x, z in ((4, 14), (18, 48)):
        k.fill(x - 1, 1, z - 1, x + 1, 1, z + 1, 'light_gray_concrete').fill(x, 2, z, x, 20, z, 'polished_andesite')
        for d, (dx, dz) in DIRS.items():
            k.fill(x + dx, 2, z + dz, x + dx, 4, z + dz, 'andesite_wall').set(x + dx, 5, z + dz, 'andesite_stairs[facing=%s]' % BACK[d])
        k.ladder(x + 1, z, 6, 19, 'east').fill(x + 1, 5, z, x + 1, 5, z, 'polished_andesite')
        side = 1 if z < 26 else -1
        k.fill(x - 2, 20, z, x + 2, 22, z, 'polished_deepslate')
        for i in range(-2, 3):
            for j in range(3):
                k.set(x + i, 20 + j, z + side, 'sea_lantern' if (i + j) % 2 == 0 and k.rng.random() < 0.6 else 'light_gray_stained_glass')
    k.beam((44, 2, 48), (53, 3, 44), 'polished_andesite').fill(53, 2, 42, 54, 4, 45, 'polished_deepslate').fill(52, 2, 42, 52, 4, 45, 'light_gray_stained_glass').set(43, 1, 48, 'light_gray_concrete')
    # The door for staff and a place to sit.
    k.fill(49, 1, 22, 55, 1, 27, {'light_gray_concrete': 3, 'gravel': 1, 'stone': 1}).fill(49, 5, 22, 51, 5, 24, 'polished_deepslate_slab[type=top]').set(51, 2, 24, 'andesite_wall').set(51, 3, 24, 'andesite_wall').set(51, 4, 24, 'andesite_wall')
    k.set(49, 4, 24, 'air').set(49, 4, 22, DIM).table(50, 2, 29, 3, 1, 'birch', ('flower_pot',), 'birch_stairs')
    k.fill(27, 1, 45, 28, 1, 51, {'light_gray_concrete': 3, 'gravel': 1, 'stone': 1}).fill(26, 1, 45, 26, 1, 48, 'gravel').fill(29, 1, 45, 29, 1, 48, 'gravel')

    def height(x, z):
        """Up to the roof of the stores in the north, over the shoulder of the hall in the east, low elsewhere."""
        edge = min(x, z, 55 - x, 51 - z)
        h = 7.6 - math.hypot(max(0, 21 - x, x - 38), max(0, 8 - z, z - 17)) * 0.9 if z < 19 else 0
        h = max(h, 7.4 - math.hypot(max(0, 39 - x, x - 48), max(0, 35 - z, z - 38)) * 0.85) if z > 34 and x > 34 else h
        h = max(h, 7.4 - math.hypot(max(0, 39 - x, x - 48), max(0, 14 - z, z - 17)) * 0.8) if z < 18 and x > 38 else h
        h = max(h, 5.2 - math.hypot(max(0, x - 49), z - 17 if z < 24 else z - 35) * 0.9) if x > 48 and (z < 21 or z > 31) else h
        h += 1.0 * k.noise(x, z, 0.22, 5) + 0.7 * k.noise(x, z, 0.8, 6)
        return min(max(1, h), 1 + edge * (0.8 + 0.25 * k.noise(x, z, 0.4, 7)))
    for x in range(20, 39):
        for z in range(8, 17):
            if k.empty(x, 8, z) and z < 12 + 2.5 * k.noise(x, z, 0.45):
                k.set(x, 8, z, 'coarse_dirt')
    for x in (24, 30, 35):
        k.fill(x, 8, 15, x, 9, 15, 'light_gray_concrete').set(x, 10, 15, 'waxed_weathered_copper_grate').set(x, 11, 15, 'polished_deepslate_slab[type=bottom]')
    k.land(height)


STACK = {'light_gray_concrete': 5, 'smooth_stone': 3, 'andesite': 2}


def tower_lab():
    """lab_wreck_c: a cooling tower with a bite out of it and the ring standing on its floor."""
    k = Lab('lab_wreck_c', (56, 40, 52), HEAD + 'VARIANT C, the tower: the ring stands on the floor of a cooling tower, because the tower was there already and the heat had to go somewhere. The '
            'east side has come down, so it shows from the road. The control room is a bunker at the far end of a long gallery west of the bay, so the cable trench jogs round a slump. The earth '
            'fills the north east. Two stores flank the gallery and the generator room is north of the bay. A walk of planks goes up the inside of the tower to the edge of the bite.',
            was={'size': [50, 17, 38], 'offset': [2, 7]}, zone_facts={n: {'lit': True} for n in ('bay', 'gal', 'ctrl', 'gen', 'st1', 'st2')})
    k.zone('bay', 25, 2, 18, 41, 5, 36).zone('gal', 17, 2, 25, 23, 5, 29).zone('ctrl', 6, 2, 22, 15, 5, 32).zone('gen', 27, 2, 10, 39, 5, 16).zone('st1', 6, 2, 34, 15, 5, 40).zone('st2', 17, 2, 31, 23, 5, 37)
    k.ways_in((33, 2, 0), (0, 2, 27), (55, 2, 27))
    cx, cz, top = 34, 27, 37

    def rad(y):
        return 9.3 * math.sqrt(1 + ((y - 27) / 17.8) ** 2)

    def bite(x, y, z):
        """What is gone of the shell: a wedge from the rim down on the side of the road, wider the higher it is."""
        a = math.degrees(math.atan2(z - cz, x - cx)) + min(12, max(0, y - 9) * 0.8)
        a = (a + 180) % 360 - 180
        return abs(a) < 17 + max(0, y - 8) * 1.9 + (7 if y > 9 else 2) * k.noise(x + z, y * 2, 0.45, 2)
    roof = {'smooth_stone': 3, 'light_gray_concrete': 3, 'andesite': 1}

    # The floor of the tower, a round slab with the lines of its old basin.
    k.disc(cx, 0, cz, 14, FOOT)
    for x in range(cx - 15, cx + 16):
        for z in range(cz - 15, cz + 16):
            d = math.hypot(x - cx, z - cz)
            if d <= 14.35:
                a = math.degrees(math.atan2(z - cz, x - cx))
                pool = 9.6 < d < 12.4 and 55 < a < 118
                k.set(x, 1, z, 'water' if pool else 'polished_deepslate' if 9 < d <= 9.6 or 12.4 <= d < 13 else 'polished_andesite' if (int(d) + int(a / 30)) % 2 else 'smooth_stone')
                if pool:
                    k.set(x, 0, z, 'dark_prismarine')
                for y in range(2, 39):
                    if d <= rad(max(y, 7)) - 0.65:
                        k.set(x, y, z, 'air')
    # The rooms that come in under the shell.
    k.halls(26, 9, 40, 17, 1, 7, 'yellow_terracotta', 'polished_andesite', roof)
    k.halls(5, 21, 16, 33, 1, 7, 'orange_terracotta', 'smooth_stone', roof, 'light_gray_concrete')
    k.halls(5, 33, 16, 41, 1, 7, 'cyan_terracotta', 'polished_andesite', roof)
    k.halls(16, 30, 24, 38, 1, 7, 'green_terracotta', {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1}, roof)
    # The gallery is a tunnel, high enough to see the whole ring from the desk.
    for x in range(16, 25):
        for z in range(23, 32):
            for y in range(1, 11):
                d = math.hypot(z - 27, max(0, y - 6))
                if d <= 2.4:
                    k.set(x, y, z, 'air' if y > 1 else 'smooth_stone' if (x + z) % 2 else 'light_gray_concrete')
                elif d <= 3.4:
                    k.set(x, y, z, 'polished_deepslate' if x in (16, 20, 24) else 'polished_andesite' if y < 4 else 'orange_terracotta' if y == 4 else 'light_gray_concrete')
        k.set(x, 0, 27, FOOT).set(x, 0, 26, FOOT)
    # The shell: a ring beam on raking legs, then the waisted wall with its lifts, streaks and painted collar.
    for x in range(cx - 16, cx + 17):
        for z in range(cz - 16, cz + 17):
            d = math.hypot(x - cx, z - cz)
            if d > 16 or d < 8:
                continue
            a = math.atan2(z - cz, x - cx)
            for y in range(7, top + 1):
                r = rad(y)
                if not r - 0.65 < d <= r + 0.45 or bite(x, y, z):
                    continue
                streak = math.sin(a * 23 + 1) + math.sin(a * 41) > 1.05 and y > 16 + 6 * math.sin(a * 5)
                k.set(x, y, z, 'polished_deepslate' if y in (7, 8) else 'orange_concrete' if y in (31, 32) else 'white_concrete' if y in (33, 34) else 'polished_andesite' if y == top else
                      'stone' if streak else k.pick((y // 4, int(a * 3.2)), STACK))
            for y, rim in ((8, 1.4), (top, 1.4), (27, 1.3)):
                if rad(y) + 0.45 < d <= rad(y) + rim and not bite(x, y, z):
                    k.set(x, y, z, 'polished_deepslate' if y != 27 else 'waxed_weathered_copper_grate')
    for i in range(20):
        a = math.tau * (i + 0.5) / 20
        for side in (-1, 1):
            foot = (cx + math.cos(a) * 14.6, 1, cz + math.sin(a) * 14.6)
            head = (cx + math.cos(a + side * 0.13) * 13.9, 7, cz + math.sin(a + side * 0.13) * 13.9)
            inside = [bx for bx in ((26, 9, 40, 17), (16, 23, 24, 31), (16, 30, 24, 38)) if bx[0] - 1 <= foot[0] <= bx[2] + 1 and bx[1] - 1 <= foot[2] <= bx[3] + 1]
            if not inside and not (abs(foot[2] - 27) < 5.4 and foot[0] > 40):
                k.beam(foot, head, 'light_gray_concrete')

    tower_rooms(k)
    tower_yard(k, cx, cz, rad, bite)

    # Corners between the fallen pieces where somebody would be caught.
    for x, y, z in ((52, 2, 35), (46, 2, 21), (46, 3, 21), (21, 4, 20)):
        k.set(x, y, z, 'gravel')

    # Planks up the inside, from the floor in the south east round to the northern lip of the bite.
    points, a0, a1 = [], 48, 282
    for i in range(121):
        t = i / 120
        y = 2 + 30.5 * t
        a, r = math.radians(a0 + (a1 - a0) * t), rad(max(8, y + 1.2)) - 1.35
        points.append((cx + math.cos(a) * r, y, cz + math.sin(a) * r))
    path = climb(k, points)
    x, y, z = path[-1]
    y = int(y)
    k.fill(x - 2, y - 1, z - 1, x + 3, y - 1, z + 2, 'spruce_slab[type=top]').air(x - 1, y, z, x + 3, y + 2, z + 2)
    k.rail(((x + 4, z - 1), (x + 4, z + 3), (x - 1, z + 3)), y, 'spruce_fence').fill(x + 4, y - 1, z - 1, x + 4, y - 1, z + 3, 'spruce_slab[type=top]').fill(x - 1, y - 1, z + 3, x + 4, y - 1, z + 3, 'spruce_slab[type=top]')
    k.set(x + 2, y, z, 'spruce_stairs[facing=west]').set(x + 3, y, z + 2, 'barrel[facing=up]').set(x + 3, y + 1, z + 2, 'lantern').set(x + 1, y, z + 2, 'light_gray_wool_stairs[facing=north]')

    k.fit('x', (35, 6, 27), {3: ('broken', 'owwo.o'), 5: ('standing', 'wwwoww'), 6: ('broken', 'ww.ow.')},
          ((37, 1, 12), (37, 1, 15), (33, 1, 15), (33, 1, 21)), (37, 1, 10, 38, 1, 11), ((9, 1, 27), (18, 1, 27), (18, 1, 26), (22, 1, 26), (22, 1, 27), (31, 1, 27)),
          ((8, 2, 27), 'east', (7, 1, 25, 8, 1, 29)), (29, 1, 12, 31, 1, 14), (30, 2, 15))
    return k


def climb(k, points, slab='spruce_slab', head=3):
    """Half steps through many points without a jump between them. Returns the cells."""
    cells = []
    for x, y, z in points:
        x, z = round(x), round(z)
        if cells and (x, z) == tuple(cells[-1][:2]):
            continue
        while cells and abs(x - cells[-1][0]) + abs(z - cells[-1][1]) > 1:
            px, pz = cells[-1][:2]
            if abs(x - px) >= abs(z - pz):
                cells.append([px + (1 if x > px else -1), pz, y])
            else:
                cells.append([px, pz + (1 if z > pz else -1), y])
        if (x, z) != tuple(cells[-1][:2] if cells else (None, None)):
            cells.append([x, z, y])
    at, out = round(cells[0][2] * 2) / 2, []
    for x, z, y in cells:
        at += max(-0.5, min(0.5, round((y - at) * 2) / 2))
        low = math.ceil(at) - 1
        k.air(x, low + 1, z, x, low + head, z).set(x, low, z, '%s[type=%s]' % (slab, 'top' if at == int(at) else 'bottom'))
        out.append((x, at, z))
    return out


def tower_rooms(k):
    """The inside of the tower and its rooms."""
    k.dais(30, 21, 41, 33, skip={(29, 27)})
    for x, z in ((35, 20), (35, 33)):
        k.coil(x, z, 2, 9, dead=z == 20)
    # A main of copper runs round under the shell with a nozzle every few steps.
    for i in range(150):
        a = math.tau * i / 150
        x, z = round(34 + math.cos(a) * 11.6), round(27 + math.sin(a) * 11.6)
        if not (-52 < math.degrees(math.atan2(z - 27, x - 34)) < 30) and k.get(x, 10, z) is None:
            k.set(x, 10, z, 'waxed_weathered_cut_copper' if (x + z) % 7 else 'waxed_weathered_copper_grate')
            if (x * 3 + z) % 8 == 0 and k.empty(x, 9, z):
                k.set(x, 9, z, 'waxed_weathered_lightning_rod[facing=down]')
    k.pipe([(29, 8, 16), (29, 10, 16)], 'waxed_weathered_cut_copper').pipe([(29, 8, 14), (29, 8, 16)], 'waxed_weathered_cut_copper')
    # The control bunker.
    k.air(16, 2, 25, 16, 6, 29).fill(16, 2, 24, 16, 7, 24, 'polished_deepslate').fill(16, 2, 30, 16, 7, 30, 'polished_deepslate').set(16, 6, 25, 'glass_pane').set(16, 6, 29, 'glass_pane').set(16, 5, 29, 'glass_pane')
    k.air(5, 2, 26, 5, 4, 28).fill(5, 2, 25, 5, 5, 25, 'polished_deepslate').fill(5, 2, 29, 5, 5, 29, 'polished_deepslate').fill(5, 5, 25, 5, 5, 29, 'polished_deepslate')
    k.racks(8, 2, 22, 'south', 1).racks(13, 2, 22, 'south', 5, 4, live=0.2)
    for x in range(9, 14):
        k.set(x, 2, 32, 'polished_deepslate_stairs[facing=south,half=top]').set(x, 3, 32, 'black_stained_glass' if x % 2 else 'cyan_terracotta')
    k.chair(10, 2, 31, 'south', 'gray_wool_stairs').chair(12, 2, 30, 'west', 'gray_wool_stairs').board(11, 4, 33, 'north', 5)
    k.fill(15, 3, 22, 15, 5, 22, 'air')
    k.strip(8, 7, 24, 14, 24, live=1).strip(8, 7, 30, 14, 30, live=0.67)
    k.set(13, 2, 24, 'polished_deepslate_stairs[facing=west,half=top]').set(14, 2, 24, 'polished_deepslate_stairs[facing=east,half=top]').set(13, 3, 24, 'flower_pot').set(14, 3, 24, 'candle[candles=2,lit=true]')
    # The gallery: the slump the cable was led round, light through the hole over it.
    k.air(19, 8, 26, 21, 10, 29)
    k.fill(19, 2, 28, 21, 2, 29, 'coarse_dirt').fill(20, 3, 29, 21, 3, 29, 'coarse_dirt')
    k.beam((22, 8, 29), (18, 2, 29), 'polished_deepslate')
    k.set(17, 4, 25, LAMP).set(23, 4, 25, LAMP).set(18, 7, 25, 'light_gray_stained_glass')
    # Beds and a table in the store by the gallery, spares in the other.
    k.air(18, 2, 30, 19, 4, 30).air(16, 2, 35, 16, 3, 36).air(24, 2, 33, 24, 4, 34)
    k.bed(22, 2, 32, 'east', 'light_gray').bed(22, 2, 36, 'east', 'orange').table(18, 2, 34, 3, 1, 'birch', ('cake[bites=2]',), 'birch_stairs').set(18, 3, 34, 'lantern')
    k.set(23, 2, 33, 'air').set(17, 2, 34, 'air')
    k.set(20, 2, 37, 'smoker[facing=north,lit=false]').set(21, 2, 37, 'water_cauldron[level=2]').set(19, 2, 37, 'smooth_stone').set(19, 3, 37, 'brewing_stand').fill(19, 4, 37, 21, 4, 37, 'spruce_shelf[facing=north]')
    k.set(18, 7, 32, 'sea_lantern').set(21, 7, 34, 'sea_lantern').set(18, 7, 36, 'sea_lantern').set(24, 4, 36, LAMP)
    k.air(9, 2, 33, 10, 4, 33)
    k.shelving(15, 2, 34, 'south', 0).shelving(14, 2, 34, 'south', 3, 4).shelving(8, 2, 40, 'north', 0).shelving(9, 2, 40, 'north', 5, 4).drums(6, 2, 36, 5, 2).lockers(15, 2, 37, 'west', 2)
    for x, z in ((8, 36), (12, 36), (8, 39), (13, 39), (10, 38)):
        k.set(x, 7, z, 'sea_lantern')
    k.set(5, 4, 37, LAMP).set(12, 4, 41, LAMP)
    # The generator room, with its door to the road in the north and a wide one to the tower.
    k.air(31, 2, 17, 35, 5, 17).fill(30, 2, 17, 30, 6, 17, 'polished_deepslate').fill(36, 2, 17, 36, 6, 17, 'polished_deepslate').stripes(30, 6, 17, 36, 6, 17)
    k.air(33, 2, 9, 34, 4, 9).fill(32, 2, 9, 32, 5, 9, 'polished_deepslate').fill(35, 2, 9, 35, 5, 9, 'polished_deepslate').fill(33, 5, 9, 34, 5, 9, 'polished_deepslate')
    k.pipe([(38, 2, 12), (38, 5, 12), (38, 5, 16), (28, 5, 16)], 'waxed_weathered_cut_copper').pipe([(28, 6, 10), (38, 6, 10)], 'waxed_oxidized_cut_copper')
    k.racks(27, 2, 11, 'east', 0).racks(27, 2, 15, 'east', 4, 3, live=0.2).drums(36, 2, 13, 2, 1).set(35, 2, 16, 'air')
    for x, z in ((29, 11), (35, 11), (30, 15), (37, 15)):
        k.set(x, 7, z, 'sea_lantern')
    k.set(26, 4, 13, LAMP).set(40, 4, 13, LAMP)
    # Things the crew left standing on the floor of the tower.
    for x, z in ((31, 34), (40, 21)):
        k.fill(x, 2, z, x, 3, z, 'iron_bars').set(x, 4, z, 'polished_deepslate').set(x, 5, z, 'sea_lantern')
    k.fill(25, 2, 20, 27, 2, 20, 'smooth_stone_slab[type=top]').set(25, 2, 20, 'crafting_table').set(26, 3, 20, 'lantern').set(27, 3, 20, 'grindstone[face=floor,facing=east]').chair(26, 2, 21, 'north', 'gray_wool_stairs')
    k.drums(27, 2, 36, 5, 2)
    for x, z, d, kind in ((6, 34, 'east', 'chest'), (15, 40, 'west', 'barrel'), (7, 40, 'north', 'barrel'), (17, 32, 'east', 'chest'), (23, 37, 'west', 'barrel'), (6, 23, 'east', 'chest'),
                          (15, 31, 'west', 'barrel'), (39, 10, 'south', 'chest'), (27, 16, 'east', 'barrel'), (39, 16, 'west', 'barrel')):
        k.loot(x, 2, z, d, 'lab_wreck_c', kind)
        k.air(x, 3, z, x, 4, z)


def tower_yard(k, cx, cz, rad, bite):
    """Where the shell fell, the pipes that go into the ground, the cutting to the bunker and the banks over it."""
    # The pieces of the shell lie on the road side, curved as they were.
    for px, pz, r, turn, tilt in ((49, 19, 5, 0.5, 1), (49, 34, 4, -0.35, 1)):
        for i in range(-r, r + 1):
            for j in range(0, 4):
                h = 1 + round((r - abs(i)) * 0.55) + (j == 1)
                x = px + math.cos(turn) * i - math.sin(turn) * (j + abs(i) * 0.4)
                z = pz + math.sin(turn) * i + math.cos(turn) * (j + abs(i) * 0.4)
                for y in range(2, 1 + h + 1):
                    k.soft(x, y, z, 'orange_concrete' if j == 3 and r == 5 else k.pick((px, i // 3), STACK))
        for i in range(-r, r + 1, 2):
            k.soft(px + math.cos(turn) * i, 3 + round((r - abs(i)) * 0.5), pz + math.sin(turn) * i - 1, 'iron_bars')
    k.rubble(44, 21, 3, {'light_gray_concrete': 3, 'gravel': 3, 'cobblestone': 2, 'andesite': 1}, y=2, h=2).rubble(45, 33, 2.5, SPOIL, y=2, h=1)
    # Rebar where the shell broke.
    for (x, y, z) in sorted(k.b.grid):
        if y > 12 and 8 < math.hypot(x - cx, z - cz) < 15 and k.get(x, y, z) in ('light_gray_concrete', 'smooth_stone', 'andesite', 'stone') and k.empty(x, y + 1, z) and y < 36 and k.rng.random() < 0.4:
            k.set(x, y + 1, z, 'iron_bars')
    # The road from the east and the one from the north.
    for x in range(47, 56):
        for z in range(23, 32):
            if abs(z - 27) < 3.6 + 0.8 * k.noise(x, z, 0.6):
                k.soft(x, 1, z, 'yellow_concrete' if z == 27 and x % 4 < 2 else k.pick((x // 4, z // 4, 'slab'), {'gray_concrete': 4, 'light_gray_concrete': 1, 'stone': 1, 'gravel': 1}))
    for z in range(0, 9):
        for x in range(29, 39):
            if abs(x - 33.5) < 3 + 0.8 * k.noise(x, z, 0.6):
                k.soft(x, 1, z, k.pick((x // 4, z // 4, 'slab'), {'gray_concrete': 4, 'light_gray_concrete': 1, 'stone': 1, 'gravel': 1}))
    for z in (22, 31):
        k.fill(53, 2, z, 54, 5, z + 1, 'light_gray_concrete').stripes(53, 2, z, 54, 3, z + 1).fill(53, 6, z, 54, 6, z + 1, 'polished_deepslate_slab[type=bottom]')
    k.set(54, 5, 23, LAMP)
    k.fence([(53, 21), (53, 9)], 2, gaps=0.3).fence([(53, 33), (53, 44)], 2, gaps=0.35)
    # Two mains as thick as a man is tall come out of the tower's foot and go into the ground.
    for z0 in (43, 46):
        for x in range(38, 49):
            for y in range(1, 7):
                for z in range(z0 - 2, z0 + 3):
                    d = math.hypot(y - 3.2, z - z0)
                    drop = max(0, x - 45)
                    d = math.hypot(y - 3.2 + drop * 1.1, z - z0)
                    if d <= 1.6 and y > 0:
                        k.soft(x, y, z, 'polished_deepslate' if x in (40, 44) else 'waxed_oxidized_cut_copper' if z0 == 43 else 'waxed_weathered_cut_copper')
    k.fill(36, 1, 41, 38, 6, 48, 'light_gray_concrete').fill(36, 7, 41, 38, 7, 48, 'polished_deepslate_slab[type=bottom]').set(35, 4, 44, 'air')
    # A vent, a hatch and an aerial over the bunker.
    for x, z in ((8, 24), (13, 37)):
        k.fill(x, 8, z, x, 10, z, 'light_gray_concrete').set(x + 1, 10, z, 'light_gray_concrete').set(x + 1, 9, z, 'iron_bars')
    k.fill(10, 8, 28, 10, 15, 28, 'andesite_wall').set(10, 16, 28, 'waxed_weathered_lightning_rod[facing=up]').fill(9, 14, 28, 11, 14, 28, 'iron_bars').fill(9, 12, 28, 11, 12, 28, 'iron_bars').set(10, 8, 28, 'polished_deepslate')
    # The cutting to the bunker's door.
    k.fill(0, 1, 26, 4, 1, 28, {'light_gray_concrete': 3, 'gravel': 1, 'stone': 1})
    for z in (25, 29):
        for x in range(1, 5):
            k.fill(x, 1, z, x, 2 + x, z, k.pick((x, z), STACK))
    k.fill(3, 7, 25, 4, 7, 29, 'polished_deepslate_slab[type=bottom]').set(4, 5, 25, LAMP).air(3, 2, 26, 4, 6, 28)
    # A number on the generator house and piers along it.
    for x in range(26, 41):
        k.set(x, 7, 8, 'polished_deepslate_slab[type=top]')
        if x in (26, 30, 37, 40):
            k.fill(x, 1, 8, x, 6, 8, 'polished_deepslate')
    k.number(40, 2, 8, 'north', '')
    for row, bits in enumerate(('111', '101', '111', '001', '111')):
        for col, bit in enumerate(bits):
            if bit == '1':
                k.set(29 - col, 6 - row, 8, 'orange_concrete')

    def height(x, z):
        """Over the bunker and its stores in the west, up against the tower in the north east, low elsewhere."""
        edge = min(x, z, 55 - x, 51 - z)
        if 26 <= z <= 28 and x < 5:
            return 1
        h = 8.8 - math.hypot(max(0, 6 - x, x - 17), max(0, 22 - z, z - 40)) * 0.95 if x < 27 else 0
        if x > 38 and z < 24:
            t = max(0, min(1, ((x - 41) * 7 + (z - 11) * 9) / 130))
            d = math.hypot((x - 41 - 7 * t) * 0.9, z - 11 - 9 * t)
            h = max(h, 8.2 - d * 0.8 + 1.5 * k.noise(x, z, 0.33, 8))
        h += 1.0 * k.noise(x, z, 0.22, 5) + 0.7 * k.noise(x, z, 0.8, 6)
        return min(max(1, h), 1 + edge * (0.95 if x < 8 else 0.8) + 0.25 * k.noise(x, z, 0.4, 7))
    for x in range(5, 25):
        for z in range(21, 42):
            if k.empty(x, 8, z) and not k.empty(x, 7, z) and k.get(x, 7, z) != 'coarse_dirt' and (x < 17 or z > 31) and k.noise(x, z, 0.33, 4) > -0.55:
                k.set(x, 8, z, 'coarse_dirt')
    k.land(height)


PLACES = {'lab_wreck_a': dome_lab, 'lab_wreck_b': crane_lab, 'lab_wreck_c': tower_lab}
