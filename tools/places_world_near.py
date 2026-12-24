"""The sites that rise near the Capitol: a piece of the tunnel's ring, the crew's camp, the survey's station, a vault of the Catalogue and a floor where rebuilds settle.

Written out by tools/places_world.py, never by hand.
"""

import math

from craft import DIRS
from places_world import DIM, FACES, LAMP, Works
from places_world_labs import _lorry

PATINA = ('waxed_oxidized_cut_copper', 'waxed_oxidized_cut_copper', 'waxed_weathered_cut_copper', 'waxed_weathered_cut_copper', 'waxed_exposed_cut_copper', 'waxed_exposed_cut_copper', 'waxed_cut_copper')


def patina(k, key, t):
    """The shade of one plate: green where the wet gets at it, brown and then red higher up. t runs from 0 at the foot to 1 at the top."""
    import random
    rng = random.Random('%s %s' % (k.b.name, key))
    i = int(max(0, min(len(PATINA) - 1, t * (len(PATINA) - 1) + rng.uniform(-1.1, 1.1))))
    return PATINA[i]


def fallen_ring_segment():
    """Most of a ring as it came down: it stands on edge with its foot in the ground and leans. A piece is out of its shoulder and lies under the gap."""
    k = Works('fallen_ring_segment', (52, 44, 40),
              "LORE: a piece of the machine that held the tunnel open (LORE 7, tunnel wreckage: ring segments lie about the first copy). It stands where it came down, on edge like a wheel in mud, and "
              "leans. One length of it has dropped out of the shoulder and lies under the gap. A line of light still burns along the inside as if there were something to hold. It goes into the ground on "
              "one side and comes up again on the other. A salvage crew has cut a door into the foot, put ladders and planks through the inside and hung a tackle out of the torn end. They got as far as "
              "the third plate. PURPOSE: a landmark and salvage site near the Capitol, seen from far off by its circle and that line of light. ROUTES: the track runs through the ring from north to south. "
              "A door at the foot of the west side, four ladders from landing to landing, then the planks up the inside of the ring to the torn end, where the chest is. A ladder goes down the scaffold from "
              "there. SCALE: 52x44x40, the ring 20 in radius and 41 high, 9 wide and 8 deep. The inside is one passage with an end.")
    k.ways_in((24, 1, 0), (24, 1, 39), (0, 1, 30), (51, 1, 30))
    lean = math.radians(12)
    c, r = (26, 17, 16), 20
    basis = ((1, 0, 0), (0, math.cos(lean), math.sin(lean)))

    def torn(a, w, q, end, side):
        """True where the metal is gone at a broken end."""
        rag = 2.6 * math.sin(w * 1.7 + end) + 1.8 * math.sin(q * 2.1 + end * 2) + 1.2 * math.sin(w * 3.9 + q)
        return (a - end) * side > rag

    def shell(a0, a1, live):
        def paint(a, w, q, kind, x, y, z):
            if a < a0 and torn(a, w, q, a0, -1) or a > a1 and torn(a, w, q, a1, 1) or a < a0 - 5 or a > a1 + 5:
                return None
            if kind == 'core':
                # A hatch fell shut in the end that stands.
                return 'polished_deepslate' if 376 < a else 'air'
            if kind == 'flange':
                return 'polished_deepslate' if q > -3.9 else None
            seg = int(a // 15)
            if a0 == 62 and 13 < y < 19 and abs(w) > 3.5 and x in (5, 6, 7) and FACES['7'][18 - y][x - 5 if w > 0 else 7 - x] == '1':
                return 'orange_concrete'
            if 118.5 < a < 123 and q > -2.9:
                return 'orange_concrete'
            if -3.0 < q < -1.6 and abs(w) + abs(q) > 5.7:
                return ('sea_lantern' if live(a) else 'light_gray_stained_glass') if int(a * 1.7) % 11 else 'polished_deepslate'
            if q < -2.9:
                return 'polished_deepslate' if abs(w) < 1.6 else patina(k, (seg, 'in', w > 0), y / 44)
            if q > 2.9:
                return patina(k, (seg, 'out', int((w + 4.5) // 3), int(a // 7.5)), y / 40)
            gone = k.pick((seg, w > 0, 'gone'), {'no': 6, 'yes': 1})
            if gone == 'yes' and abs(q) < 1.6 and 2 < a % 15 < 13:
                return 'waxed_weathered_copper_grate' if int(a % 15) % 4 else 'polished_deepslate'
            return patina(k, (seg, w > 0, int(a // 7.5), q > 0), y / 42)
        return paint

    k.arc3(c, r, 62, 380, 4, 3.5, basis, shell(62, 380, lambda a: a < 296 and not 98 < a < 116))
    # The leaves that closed the tunnel, stuck half way out of the inside edge.
    for at, reach in ((196, 5), (172, 8), (148, 10), (124, 8), (100, 6), (78, 4), (330, 6), (352, 8)):
        for j in range(0, reach * 3 + 1):
            for t in range(-9, 10):
                wide = 2.9 * (1 - (j / (reach * 3 + 1)) ** 2)
                if abs(t) / 3 > wide:
                    continue
                a = math.radians(at - 4 + j * 0.7)
                q = r - 3.9 - j / 3
                u, v = math.cos(a) * q - math.sin(a) * t / 3, math.sin(a) * q + math.cos(a) * t / 3
                k.soft(c[0] + u, c[1] + v * basis[1][1], c[2] + v * basis[1][2], 'polished_deepslate' if j < 3 else 'gray_concrete' if abs(t) / 3 > wide - 0.8 else 'light_gray_concrete')
    # Where the track goes through, the rim lies level with the ground.
    k.air(22, 1, 5, 26, 4, 18)
    ring_inside(k, c, r, lean)
    ring_ground(k, c, r, lean, shell)
    return k


def ring_inside(k, c, r, lean):
    """The way the salvage crew made for itself through the ring: ladders from landing to landing as long as it is steep, then planks."""
    slope = math.tan(lean)

    def mid(y):
        return int(round(c[2] + (y - c[1]) * slope))

    def hollow(x, y, z):
        v = (y - c[1]) * math.cos(lean) + (z - c[2]) * math.sin(lean)
        w = (z - c[2]) * math.cos(lean) - (y - c[1]) * math.sin(lean)
        return abs(w) <= 3.5 and abs(math.hypot(x - c[0], v) - r) <= 3
    # The door they cut into the foot, its edge still marked for the torch.
    k.fill(9, 0, 9, 17, 0, 18, 'polished_deepslate')
    for x, y in ((11, 1), (11, 2), (11, 3), (12, 4), (13, 4), (14, 4), (15, 1), (15, 2), (15, 3)):
        for z in range(15, 20):
            if not k.empty(x, y, z) and z > 15:
                k.set(x, y, z, 'orange_concrete')
    k.air(12, 1, 14, 14, 3, 20)
    # Earth where the tube goes under.
    for x in range(15, 20):
        for z in range(8, 17):
            for y in range(1, x - 13):
                if hollow(x, y, z) and k.empty(x, y, z) and not (x == 15 and z > 12):
                    k.set(x, y, z, {'coarse_dirt': 3, 'gravel': 1, 'rooted_dirt': 1})
    # Four ladders. Every landing has a lamp and something that was left on it.
    lifts = ((0, 7, 11, 12, 'south'), (7, 14, 7, 16, 'north'), (14, 21, 6, 14, 'south'), (21, 27, 8, 19, 'north'))
    for low, high, lx, lz, way in lifts:
        for x in range(2, 16):
            for z in range(7, 26):
                if hollow(x, high, z):
                    k.set(x, high, z, 'spruce_planks')
    for low, high, lx, lz, way in lifts:
        back = lz - 1 if way == 'south' else lz + 1
        for y in range(low + 1, high + 1):
            k.set(lx, y, back, 'polished_deepslate' if y % 4 else 'waxed_exposed_cut_copper').set(lx, y, lz, 'ladder[facing=%s]' % way)
        k.air(lx, high + 1, lz, lx, high + 2, lz)
    # The first landing: where they ground the plates and wound up the cable.
    k.set(9, 8, 16, 'barrel[facing=up]').set(9, 9, 16, 'lantern').set(7, 8, 11, 'waxed_weathered_cut_copper').set(8, 8, 11, 'waxed_weathered_cut_copper_slab[type=bottom]')
    k.set(5, 8, 14, 'grindstone[face=floor,facing=east]').set(5, 8, 15, 'barrel[facing=east]').set(6, 8, 17, 'black_wool').set(5, 8, 17, 'spruce_trapdoor[facing=west,half=bottom,open=true]')
    k.set(9, 8, 11, 'cauldron').set(11, 8, 17, 'stripped_spruce_log[axis=y]').set(10, 8, 17, 'stripped_spruce_log[axis=x]')
    # The second: two mats, a stool and a table made of a post.
    k.set(5, 15, 13, 'light_gray_wool').set(5, 15, 14, 'light_gray_carpet').set(9, 15, 13, 'light_blue_wool').set(9, 15, 14, 'light_blue_carpet').set(8, 15, 17, 'lantern')
    k.set(4, 15, 17, 'spruce_stairs[facing=west]').set(5, 15, 17, 'spruce_fence').set(5, 16, 17, 'brown_carpet').set(4, 15, 12, 'barrel[facing=up]').set(4, 16, 12, 'decorated_pot').set(8, 15, 19, 'water_cauldron[level=1]')
    # The third: one of the lamps out of the wall. It lies on a bench and nothing feeds it and it burns.
    k.set(8, 22, 14, 'composter').set(5, 22, 18, 'lantern').fill(4, 22, 15, 4, 22, 17, 'spruce_slab[type=top]').set(4, 23, 16, 'sea_lantern').set(4, 23, 15, 'comparator[facing=south]')
    k.set(5, 22, 16, 'spruce_stairs[facing=east]').set(9, 22, 13, 'iron_bars').set(4, 22, 20, 'barrel[facing=up]')
    # The fourth: the count of the plates.
    k.set(8, 28, 16, 'lantern').set(9, 28, 16, 'barrel[facing=up]').set(6, 28, 17, 'lectern[facing=east]').set(6, 28, 15, 'waxed_exposed_cut_copper').set(7, 28, 15, 'waxed_exposed_cut_copper_slab[type=bottom]')
    k.set(6, 28, 20, 'waxed_weathered_cut_copper_slab[type=double]').set(7, 28, 20, 'waxed_weathered_cut_copper_slab[type=bottom]')
    k.set(12, 5, 11, LAMP).set(11, 1, 14, 'lantern')
    # Planks from the head of the last ladder along the inside of the ring.
    feet, last = {}, 28.0
    for x in range(12, 37):
        want = round((c[1] + math.sqrt(max(0, (r - 2) ** 2 - (x - c[0]) ** 2))) * 2) / 2
        last = min(want, last + 1) if want > last else max(want, last - 1)
        feet[x] = last
    for x, y in feet.items():
        z, rise = mid(y + 1), y - feet.get(x - 1, 28.0)
        k.air(x, int(math.ceil(y)), z - 1, x, int(math.ceil(y)) + 2, z + 1)
        for dz in (-1, 0, 1):
            low = int(math.ceil(y)) - 1
            nxt = feet.get(x + 1, y)
            if rise == 1:
                k.set(x, low, z + dz, 'spruce_stairs[facing=east]')
            elif nxt == y - 1:
                k.set(x, low, z + dz, 'spruce_stairs[facing=west]')
            else:
                k.set(x, low, z + dz, 'spruce_slab[type=%s]' % ('top' if y == int(y) else 'bottom'))
        if y == int(y) and rise == 0 and feet.get(x + 1, y) == y and x % 3 == 0:
            k.set(x, int(y), z + 1, 'lantern')
    return feet


def ring_ground(k, c, r, lean, shell):
    """The piece out of the gap, the crew's camp and the earth the ring threw up."""
    # The piece lies on its side. It makes a good dry store.
    turn = math.radians(24)
    e1, e2 = (math.cos(turn), 0, math.sin(turn)), (-math.sin(turn), 0, math.cos(turn))
    mid = (39 - e2[0] * r, 3, 28 - e2[2] * r)
    k.arc3(mid, r, 74, 106, 4, 3, (e1, e2), shell(74, 106, lambda a: False))
    for x in range(30, 50):
        for z in range(18, 38):
            u, v = (x - mid[0]) * e1[0] + (z - mid[2]) * e1[2], (x - mid[0]) * e2[0] + (z - mid[2]) * e2[2]
            q, a = math.hypot(u, v) - r, math.degrees(math.atan2(v, u))
            if abs(q) < 2.5 and 70 < a < 110:
                k.set(x, 0, z, 'spruce_planks' if 76 < a < 104 else 'coarse_dirt')
    # What the crew kept in it: bedding, tins, the good tools and a stove whose pipe goes out through a missing plate.
    for a, q, things in ((79, 1.6, ('barrel[facing=up]', 'lantern')), (82, 1.6, ('composter',)), (85, 1.6, ('spruce_shelf[facing=north]', 'spruce_shelf[facing=north]')), (88, 1.6, ('barrel[facing=up]', 'barrel[facing=up]')),
                         (100, 1.6, ('blast_furnace[facing=north]', 'iron_chain[axis=y]', 'iron_chain[axis=y]', 'iron_chain[axis=y]')), (83, -1.7, ('stripped_spruce_wood[axis=x]',)), (86, -1.7, ('light_gray_carpet',)),
                         (97, -1.7, ('smithing_table', 'lantern')), (101, -1.7, ('waxed_weathered_cut_copper', 'waxed_weathered_cut_copper_slab[type=bottom]'))):
        t = math.radians(a)
        u, v = math.cos(t) * (r + q), math.sin(t) * (r + q)
        x, z = mid[0] + u * e1[0] + v * e2[0], mid[2] + u * e1[2] + v * e2[2]
        for j, thing in enumerate(things):
            if k.empty(x, 1 + j, z):
                k.set(x, 1 + j, z, thing)
    # What stands of the far end is full of earth.
    k.arc3(c, r, 290, 380, 4, 3.5, ((1, 0, 0), (0, math.cos(lean), math.sin(lean))), lambda a, w, q, kind, x, y, z: k.soil(x, z) if kind == 'core' and y < 11 else None)
    # The scaffold under the torn end, the tackle and the plate that never went back up.
    for x, z in ((36, 17), (36, 21), (40, 17), (40, 21)):
        k.fill(x, 1, z, x, 30, z, 'stripped_spruce_log[axis=y]').set(x, 0, z, 'cobblestone')
    for y in (6, 12, 18, 24):
        k.fill(36, y, 17, 40, y, 17, 'stripped_spruce_log[axis=x]').fill(36, y, 21, 40, y, 21, 'stripped_spruce_log[axis=x]').fill(36, y, 17, 36, y, 21, 'stripped_spruce_log[axis=z]').fill(40, y, 17, 40, y, 21, 'stripped_spruce_log[axis=z]')
        k.beam((37, y + 1, 21), (39, y + 5, 21), 'spruce_fence').beam((36, y + 5, 18), (36, y + 1, 20), 'spruce_fence')
    for y in (12, 24):
        k.fill(37, y, 18, 39, y, 20, 'spruce_planks').set(37, y + 1, 20, 'lantern')
    k.fill(35, 31, 16, 41, 31, 22, 'spruce_planks').fill(35, 31, 16, 41, 31, 16, 'stripped_spruce_log[axis=x]').fill(35, 31, 22, 41, 31, 22, 'stripped_spruce_log[axis=x]')
    k.air(37, 32, 17, 41, 34, 21).rail(((38, 16), (41, 16), (41, 22), (38, 22)), 32, 'spruce_fence').set(41, 32, 19, 'air')
    for y in range(1, 32):
        k.set(39, y, 17, 'stripped_spruce_log[axis=y]').set(39, y, 18, 'ladder[facing=south]')
    k.set(39, 32, 17, 'air')
    k.fill(41, 32, 18, 41, 35, 18, 'stripped_spruce_log[axis=y]').fill(41, 32, 20, 41, 35, 20, 'stripped_spruce_log[axis=y]').fill(41, 36, 17, 41, 36, 21, 'stripped_spruce_log[axis=z]')
    k.fill(38, 37, 19, 47, 37, 19, 'stripped_spruce_log[axis=x]').set(41, 35, 19, 'spruce_fence').dangle(46, 36, 19, 5).fill(45, 30, 17, 47, 30, 21, 'waxed_exposed_cut_copper').set(46, 31, 19, 'polished_deepslate')
    k.beam((38, 36, 19), (38, 33, 19), 'iron_chain[axis=y]')
    k.set(40, 32, 17, 'barrel[facing=up]').set(40, 33, 17, 'lantern').set(37, 32, 21, 'crafting_table')
    k.loot(40, 32, 21, 'west', 'fallen_ring_segment').air(40, 33, 21, 40, 34, 21)
    # Cables out of both torn ends.
    for points in (((36, 35, 14), (37, 27, 14), (39, 22, 14), (42, 22, 14), (44, 25, 14)), ((34, 36, 23), (34, 22, 23), (33, 19, 24)), ((45, 23, 21), (45, 13, 22), (43, 7, 25))):
        for a, b in zip(points, points[1:]):
            k.beam(a, b, 'black_concrete')
    for x, y, z, n in ((33, 18, 24, 3), (36, 33, 23, 4), (43, 23, 13, 5)):
        for j in range(n):
            k.soft(x, y - j, z, 'iron_chain[axis=y]')
    # Three plates on timbers, counted, and a lorry that waits for the rest.
    for i, (x, z) in enumerate(((15, 22), (15, 27), (15, 32))):
        k.fill(x, 1, z, x, 1, z + 2, 'stripped_spruce_log[axis=z]').fill(x + 4, 1, z, x + 4, 1, z + 2, 'stripped_spruce_log[axis=z]')
        for j in range(5):
            k.fill(x + j, 2 + (j in (1, 2, 3)), z, x + j, 2 + (j in (1, 2, 3)), z + 2, patina(k, (x, z), 0.6))
    _lorry(k, 30, 1, 3, 9)
    k.fill(35, 3, 3, 37, 3, 5, 'waxed_weathered_cut_copper').fill(39, 3, 3, 41, 3, 5, 'waxed_exposed_cut_copper').set(36, 4, 4, 'iron_chain[axis=x]')
    # The tent, its table and the fire.
    for i in range(6):
        for j, h in enumerate((2, 3, 4, 3, 2)):
            k.set(5 + i, h, 24 + j, 'orange_wool' if i % 3 else 'white_wool')
            if j in (0, 4):
                k.set(5 + i, 1, 24 + j, 'orange_wool' if i % 3 else 'white_wool')
    k.fill(5, 1, 25, 5, 2, 27, 'white_wool').set(5, 3, 26, 'white_wool').fill(10, 1, 26, 10, 3, 26, 'spruce_fence').fill(5, 0, 24, 10, 0, 28, 'spruce_planks')
    k.bed(7, 1, 25, 'west', 'light_gray').bed(7, 1, 27, 'west', 'gray').set(8, 1, 25, 'barrel[facing=up]').set(8, 2, 25, 'lantern').set(9, 1, 27, 'cauldron')
    k.set(12, 0, 34, 'cobblestone').set(12, 1, 34, 'campfire[lit=true]').set(10, 1, 34, 'spruce_stairs[facing=west]').set(12, 1, 36, 'spruce_stairs[facing=south]').set(10, 1, 36, 'stripped_spruce_log[axis=y]')
    k.fill(18, 1, 17, 20, 1, 17, 'spruce_slab[type=top]').set(18, 1, 17, 'smithing_table').set(20, 1, 17, 'stonecutter[facing=north]').set(19, 2, 17, 'lantern').set(17, 1, 17, 'grindstone[face=floor,facing=east]')
    k.lamp(21, 1, 5, 5, light='lantern', arm='east').lamp(28, 1, 33, 5, light='lantern', arm='west')
    k.drums(26, 1, 20, 4, 2)

    def height(x, z):
        """High where the ring went in, with a cutting to the door, and a low bank all round that lets the track through."""
        west = 4.6 - math.hypot((x - 9) * 0.55, (z - 10) * 0.6)
        if 10 < x < 16 and z > 15:
            west = 0.35
        east = 5.2 - math.hypot((x - 42) * 0.55, (z - 12) * 0.6)
        chunk = 3.6 - math.hypot((x - 40) * 0.42, (z - 30) * 0.5) if z > 26 else 0
        rim = 2.6 - abs(math.hypot((x - 25.5) / 24.5, (z - 19.5) / 18.5) - 0.86) * 13
        if abs(x - 24) < 5 or abs(z - 30) < 3 and (x < 10 or x > 44):
            rim = 0
            west, east = min(west, 1), min(east, 1)
        h = max(west, east, chunk, rim) + 0.5 * k.noise(x, z, 0.45, 2)
        track = 0.35 if abs(x - 24 - 1.2 * math.sin(z * 0.2)) < 2.6 + 0.5 * k.noise(x, z, 0.7) else 0
        yard = 0.35 if math.hypot((x - 15) / 11, (z - 27) / 9.5) + 0.12 * k.noise(x, z, 0.6, 3) < 1 or math.hypot((x - 36) / 10, (z - 5) / 5) + 0.1 * k.noise(x, z, 0.6, 3) < 1 else 0
        edge = min(x, z, 51 - x, 39 - z)
        return min(max(h, track, yard), 0.4 + edge * 0.8)
    k.heap(height)
    k.scatter(2, 2, 49, 37, 1, ('cobblestone_slab', 'dead_bush', 'waxed_weathered_cut_copper_slab', 'andesite_slab'), 0.02)


def closure_post():
    """The crew's casting yard: a derrick with a concrete plug on its hook and a camp that was left tidy."""
    k = Works('closure_post', (48, 34, 36),
              "LORE: the staging camp of the crew sent to close the tunnel (LORE 7, tunnel wreckage: the crew and its kit). They cast the plugs for the tunnel here. One went, one still hangs on the "
              "hook and the third stopped half way through the pour. It says nothing about what became of them: no bodies, no graves, only kit left tidy and numbered, thirteen pegs by the road with a coat "
              "on each and one of them empty. PURPOSE: a gathering and loot stop on the way into the copies. ROUTES: the road runs through from west to east past the coats. Steps go up to the winch "
              "floor of the derrick, a ladder from there to the plug, where somebody used to have his lunch, and another to the crown for the view. The foreman's office is the upper cabin, up the steps "
              "on its side. SCALE: 48x34x36, the derrick 13 wide at the foot and 32 high, the plug 9 across. Crates marked loot are replaced with barrels in game.",
              zone_facts={'shelter': {'lit': True}, 'mast': {'lit': True}})
    k.ways_in((0, 1, 24), (47, 1, 24))
    k.zone('shelter', 26, 1, 28, 38, 3, 32).zone('mast', 19, 8, 6, 24, 10, 14)
    cx, cz = 30, 11
    derrick(k, cx, cz)
    cabins(k)
    # The marquee with the long table, laid for a supper nobody sat down to.
    for x in range(25, 40):
        for z in range(27, 34):
            d = abs(z - 30)
            k.set(x, 6 - d if d < 3 else 4, z, 'orange_wool' if x % 4 < 2 else 'white_wool')
            if x in (25, 39) and d < 2:
                k.set(x, 5 - (d > 0), z, 'white_wool')
    for x in (25, 32, 39):
        for z in (27, 33):
            k.fill(x, 1, z, x, 3, z, 'stripped_spruce_log[axis=y]')
    k.fill(26, 0, 27, 38, 0, 33, 'spruce_planks').table(27, 1, 30, 11, 1, 'spruce', ('flower_pot', 'candle[candles=1,lit=true]', 'flower_pot', 'candle[candles=3,lit=false]', 'cake[bites=1]'), 'spruce_stairs')
    k.set(26, 1, 33, 'smoker[facing=north,lit=false]').set(27, 1, 33, 'water_cauldron[level=3]').set(28, 1, 33, 'barrel[facing=up]').set(28, 2, 33, 'lantern')
    k.pendant(29, 3, 30, 'lantern[hanging=true]').pendant(35, 3, 30, 'lantern[hanging=true]')
    k.loot(38, 1, 32, 'west', 'closure_post', 'barrel')
    # Three tents in a line, beds made.
    for n, x in enumerate((5, 12, 19)):
        main, other = ('orange_wool', 'white_wool') if n != 1 else ('white_wool', 'orange_wool')
        for z in range(28, 35):
            for d in range(-2, 3):
                kind = other if z in (28, 34) else main
                if abs(d) == 2:
                    k.fill(x + d, 1, z, x + d, 2, z, kind)
                else:
                    k.set(x + d, 4 - abs(d), z, kind)
        k.fill(x - 1, 1, 34, x + 1, 3, 34, main).fill(x - 1, 0, 28, x + 1, 0, 33, 'spruce_planks')
        k.bed(x - 1, 1, 32, 'south', 'gray').bed(x + 1, 1, 32, 'south', 'light_gray').set(x, 1, 33, 'barrel[facing=up]').set(x, 2, 33, 'lantern' if n != 1 else 'flower_pot')
        k.set(x - 1, 1, 29, 'spruce_stairs[facing=west]')
        for d in (-3, 3):
            k.soft(x + d, 1, 28, 'spruce_fence')
    # Thirteen pegs under a little roof by the road, a coat on each and boots under it. The seventh is empty.
    k.fill(3, 1, 19, 17, 3, 19, 'spruce_planks').fill(3, 4, 19, 17, 4, 19, 'spruce_slab[type=bottom]').fill(2, 4, 20, 18, 4, 20, 'spruce_slab[type=bottom]')
    for x in (3, 17):
        k.fill(x, 1, 20, x, 3, 20, 'spruce_fence')
    for i in range(13):
        if i != 6:
            k.set(4 + i, 3, 20, 'orange_wall_banner[facing=south]').set(4 + i, 1, 20, 'black_carpet')
    mixer(k, 38, 1, 17)
    silo(k, 43, 8)
    closure_yard(k)
    return k


def derrick(k, cx, cz):
    """Four legs that lean together, a winch floor, a landing beside the plug and a crown."""
    def half(y):
        return 6 - 4 * (y - 1) / 27
    # The slab, the form and as much of the third plug as there is.
    k.fill(cx - 7, 0, cz - 7, cx + 7, 0, cz + 7, {'light_gray_concrete': 5, 'smooth_stone': 2, 'stone': 1})
    k.stripes(cx - 7, 0, cz + 7, cx + 7, 0, cz + 7).stripes(cx + 7, 0, cz - 7, cx + 7, 0, cz + 7)
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7):
            d = math.hypot(x - cx, z - cz)
            if 4.4 < d <= 5.4:
                k.fill(x, 1, z, x, 2, z, 'spruce_planks')
            elif d <= 4.4:
                k.set(x, 1, z, 'light_gray_concrete' if x < cx + 1 + 0.8 * math.sin(z) else 'iron_bars').set(x, 2, z, 'iron_bars' if x in (cx, cx + 1) and z % 2 else 'air')
    k.air(cx - 2, 1, cz + 5, cx, 2, cz + 6)
    for sx in (-1, 1):
        for sz in (-1, 1):
            foot = (cx + 6 * sx, 1, cz + 6 * sz)
            k.fill(foot[0] - 1, 1, foot[2] - 1, foot[0] + 1, 1, foot[2] + 1, 'light_gray_concrete')
            for i, j in ((0, 0), (sx, 0), (0, sz), (sx, sz)):
                k.beam((foot[0] + i * 0.9, 2, foot[2] + j * 0.9), (cx + 2 * sx + i * 0.9, 28, cz + 2 * sz + j * 0.9), 'orange_concrete')
    rings = (10, 19, 28)
    for y in rings:
        h = round(half(y))
        k.ring(cx - h, y, cz - h, cx + h, y, cz + h, 'orange_concrete')
    for y0, y1 in zip(rings, rings[1:]):
        h0, h1 = half(y0), half(y1)
        for side, flip in (('n', 1), ('s', -1), ('e', 1), ('w', -1)):
            if side == 'w' and y0 == 10:
                continue
            s = -1 if side in 'nw' else 1
            for f in (1, -1) if y0 == 19 else (flip,):
                if side in 'ns':
                    k.beam((cx - f * h0, y0 + 1, cz + s * h0), (cx + f * h1, y1 - 1, cz + s * h1), 'orange_concrete' if f == flip else 'white_concrete')
                else:
                    k.beam((cx + s * h0, y0 + 1, cz - f * h0), (cx + s * h1, y1 - 1, cz + f * h1), 'orange_concrete' if f == flip else 'white_concrete')
    # The plug on its slings.
    for y in (11, 12, 13):
        for x in range(cx - 5, cx + 6):
            for z in range(cz - 5, cz + 6):
                d = math.hypot(x - cx, z - cz)
                if d <= 4.45:
                    a = math.atan2(z - cz, x - cx)
                    k.set(x, y, z, ('yellow_concrete' if int(a * 6 + 20 + (y - 11) * 0.6) % 2 else 'black_concrete') if d > 3.5 and y < 13 else 'white_concrete' if d > 3.5 else 'light_gray_concrete')
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.beam((cx + 3 * sx, 14, cz + 2 * sz), (cx + sx, 19, cz + sz), 'polished_deepslate')
    k.fill(cx - 1, 19, cz - 1, cx + 1, 21, cz + 1, 'yellow_concrete').stripes(cx - 1, 20, cz - 1, cx + 1, 20, cz + 1, w=1)
    for x in (cx - 1, cx + 1):
        for y in range(22, 28):
            k.set(x, y, cz, 'iron_chain[axis=y]')
    k.set(cx + 2, 14, cz + 3, 'orange_wool_stairs[facing=north]').set(cx + 1, 14, cz + 3, 'lantern').set(cx + 3, 14, cz + 1, 'flower_pot')
    k.loot(cx - 1, 14, cz + 3, 'north', 'closure_post', 'barrel')
    # The winch floor with its steps, the ladder to the landing by the plug.
    k.fill(19, 7, 6, 24, 7, 15, 'spruce_planks').fill(19, 7, 6, 19, 7, 15, 'stripped_spruce_log[axis=z]').fill(24, 7, 6, 24, 7, 15, 'stripped_spruce_log[axis=z]')
    for x, z in ((19, 6), (19, 15), (24, 11), (19, 11), (24, 6), (24, 15)):
        k.fill(x, 1, z, x, 6, z, 'stripped_spruce_log[axis=y]')
    k.beam((19, 2, 7), (19, 6, 10), 'spruce_fence').beam((19, 2, 14), (19, 6, 12), 'spruce_fence')
    k.flight(21, 1, 22, 'north', 7, 2, 'spruce_stairs', rail=None)
    k.rail(((19, 15), (19, 6), (24, 6)), 8, 'spruce_fence').rail(((23, 15), (24, 15), (24, 13)), 8, 'spruce_fence').set(20, 8, 15, 'spruce_fence')
    k.wheel(22, 9, 8, 1.5, 'x', 'gray_concrete', 'polished_deepslate', hub='orange_concrete').fill(21, 8, 7, 21, 9, 9, 'gray_concrete').fill(23, 8, 7, 23, 9, 9, 'gray_concrete')
    k.set(20, 8, 8, 'polished_deepslate').set(20, 9, 8, 'lever[face=floor,facing=east,powered=false]').set(20, 8, 7, 'barrel[facing=up]').set(20, 9, 7, 'lantern')
    k.cable((22, 11, 8), (cx - 2, 27, cz - 1), 0)
    k.fill(22, 13, 9, 25, 13, 13, 'spruce_planks').fill(22, 8, 13, 22, 28, 13, 'stripped_spruce_log[axis=y]').set(22, 8, 9, 'stripped_spruce_log[axis=y]').fill(22, 9, 9, 22, 12, 9, 'stripped_spruce_log[axis=y]')
    for y in range(8, 14):
        k.set(22, y, 12, 'stripped_spruce_log[axis=y]').set(23, y, 12, 'ladder[facing=east]')
    k.rail(((22, 12), (22, 9), (25, 9)), 14, 'spruce_fence').set(25, 14, 13, 'spruce_fence').set(24, 14, 13, 'spruce_fence')
    for y in range(14, 29):
        k.set(23, y, 13, 'ladder[facing=east]').air(24, y, 13, 24, y, 13)
    for y in (19, 24):
        k.fill(22, y, 14, cx - 3, y, 14, 'stripped_spruce_log[axis=x]')
    # The crown.
    k.fill(24, 28, 7, 34, 28, 15, 'waxed_weathered_copper_grate').ring(24, 28, 7, 34, 28, 15, 'gray_concrete').rail(((24, 12), (24, 7), (34, 7), (34, 15), (24, 15), (24, 14)), 29, 'iron_bars')
    k.fill(22, 28, 14, 23, 28, 15, 'gray_concrete').fill(22, 29, 14, 23, 29, 14, 'iron_bars').air(24, 29, 13, 24, 31, 13).set(24, 28, 13, 'gray_concrete')
    for z in (cz - 2, cz + 2):
        k.beam((cx - 3, 29, z), (cx, 32, z), 'orange_concrete').beam((cx + 3, 29, z), (cx, 32, z), 'orange_concrete')
    k.fill(cx, 32, cz - 2, cx, 32, cz + 2, 'orange_concrete').wheel(cx, 30, cz, 1.5, 'z', 'gray_concrete', 'polished_deepslate', hub='orange_concrete').set(cx, 33, cz, LAMP)
    for i, c in enumerate(('orange_wool', 'white_wool', 'orange_wool')):
        k.set(35 + i, 32, 7, c)
    k.fill(34, 29, 7, 34, 32, 7, 'andesite_wall')
    k.set(33, 29, 14, 'spruce_stairs[facing=south]').set(32, 29, 14, 'barrel[facing=up]').set(32, 30, 14, 'lantern')
    return k


def cabins(k):
    """Two site cabins, one on the other and half a length out."""
    def cabin(x0, z0, x1, z1, y, trim):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                k.set(x, y, z, 'gray_concrete' if x in (x0, x1) or z in (z0, z1) else 'spruce_planks')
                k.set(x, y + 4, z, 'gray_concrete' if x in (x0, x1) or z in (z0, z1) else 'light_gray_concrete')
                for h in (1, 2, 3):
                    side = x in (x0, x1) or z in (z0, z1)
                    corner = x in (x0, x1) and z in (z0, z1)
                    k.set(x, y + h, z, 'air' if not side else 'gray_concrete' if corner else trim if h == 1 else 'white_concrete' if (x + z) % 2 else 'light_gray_concrete')
    cabin(3, 3, 14, 8, 0, 'orange_concrete')
    cabin(7, 3, 18, 8, 4, 'orange_concrete')
    for x in (15, 18):
        for z in (3, 8):
            if x == 18:
                k.fill(x, 1, z, x, 3, z, 'stripped_spruce_log[axis=y]')
    k.beam((17, 3, 8), (15, 1, 8), 'spruce_fence')
    for x in (5, 10, 14):
        k.window(x - 1, 2, 3, 'north', 2, 1, 'glass_pane')
    for x in (10, 13, 16):
        k.fill(x, 6, 8, x + 1, 6, 8, 'glass_pane').fill(x, 6, 3, x + 1, 6, 3, 'glass_pane')
    k.fill(18, 6, 5, 18, 6, 6, 'glass_pane')
    # Below: boots, coats and the stores.
    k.door(12, 1, 8, 'south', 'spruce_door', opened=True).set(12, 0, 9, 'polished_andesite')
    k.lockers(4, 1, 4, 'south', 0).lockers(13, 1, 4, 'west', 0)
    for i in range(6):
        k.set(4 + i, 1, 4, 'spruce_shelf[facing=south]' if i % 2 else 'barrel[facing=south]').set(4 + i, 2, 4, 'spruce_shelf[facing=south]').set(4 + i, 3, 4, 'orange_carpet' if i % 2 else 'air')
    k.set(4, 1, 7, 'cauldron').set(5, 1, 7, 'blast_furnace[facing=north]').fill(5, 2, 7, 5, 3, 7, 'andesite_wall').set(7, 1, 7, 'spruce_stairs[facing=south]').set(8, 1, 7, 'spruce_stairs[facing=south]')
    k.set(8, 4, 6, 'sea_lantern').set(12, 4, 6, 'sea_lantern')
    k.loot(13, 1, 5, 'west', 'closure_post', 'barrel').air(13, 2, 5, 13, 3, 5).set(13, 1, 4, 'smithing_table')
    # Steps to the roof of the lower one and the office door.
    k.flight(8, 1, 10, 'west', 4, 2, 'spruce_stairs')
    k.fill(3, 4, 9, 4, 4, 10, 'spruce_planks').fill(3, 1, 10, 3, 3, 10, 'stripped_spruce_log[axis=y]').fill(4, 1, 9, 4, 3, 9, 'stripped_spruce_log[axis=y]')
    k.rail(((5, 11), (3, 11), (3, 11)), 5, 'spruce_fence').rail(((3, 10), (3, 3), (6, 3)), 5, 'spruce_fence').fill(3, 4, 11, 5, 4, 11, 'spruce_slab[type=top]')
    k.door(7, 5, 6, 'west', 'spruce_door', opened=True)
    k.table(10, 5, 5, 4, 2, 'spruce', ('lantern', 'white_carpet', 'white_carpet', 'flower_pot')).chair(9, 5, 5, 'east', 'gray_wool_stairs').chair(14, 5, 6, 'west', 'gray_wool_stairs')
    k.board(15, 6, 3, 'south', 0)
    for i, c in enumerate(('white_glazed_terracotta[facing=north]', 'white_concrete', 'white_concrete')):
        k.set(14 + i, 6, 3, c).set(14 + i, 7, 3, c if i else 'white_glazed_terracotta[facing=east]')
    k.set(17, 5, 7, 'spruce_shelf[facing=west]').set(17, 6, 7, 'spruce_shelf[facing=west]').set(8, 5, 4, 'cartography_table').set(17, 5, 5, 'jukebox').set(17, 6, 5, 'waxed_lightning_rod[facing=up]')
    k.set(10, 8, 6, 'sea_lantern').set(15, 8, 6, 'sea_lantern')
    k.loot(17, 5, 4, 'south', 'closure_post', 'barrel').air(17, 6, 4, 17, 7, 4)
    # An aerial and a tank on the upper roof.
    k.fill(8, 9, 4, 8, 13, 4, 'iron_bars').set(8, 14, 4, 'waxed_lightning_rod[facing=up]').fill(14, 9, 4, 16, 9, 6, 'gray_concrete').fill(14, 10, 4, 16, 11, 6, 'white_concrete').fill(14, 12, 4, 16, 12, 6, 'smooth_stone_slab[type=bottom]')
    return k


def mixer(k, x, y, z, body='white_concrete', band='orange_concrete'):
    """A lorry with a drum on its back that faces west. x, z is the front of its cab, seen from the north west corner. Ten long and five wide."""
    for i in range(10):
        for j in range(5):
            edge = j in (0, 4)
            if i in (1, 5, 7) and edge:
                k.set(x + i, y, z + j, 'black_concrete')
            elif not edge:
                k.set(x + i, y, z + j, 'gray_concrete')
    for j in range(1, 4):
        for h in range(1, 4):
            for i in range(3):
                k.set(x + i, y + h, z + j, 'black_stained_glass' if h == 2 and i < 2 else 'air' if h == 3 and i == 0 else band)
    for i in range(3, 11):
        t = (i - 3) / 7
        r = (1.3, 2.1, 2.5, 2.6, 2.5, 2.1, 1.5, 1.1)[i - 3]
        for j in range(-3, 4):
            for h in range(-3, 4):
                if math.hypot(j, h) <= r:
                    a = math.atan2(h, j) + i * 0.75
                    k.set(x + i, y + 3 + h + round(t * 1.6), z + 2 + j, band if a % 2.1 < 0.62 else body)
    k.set(x + 10, y, z + 2, 'gray_concrete').set(x + 11, y + 2, z + 2, 'waxed_weathered_cut_copper_stairs[facing=west]')
    return k


def silo(k, cx, cz):
    """The cement silo on its legs, with the belt that fed it."""
    k.fill(cx - 3, 0, cz - 3, cx + 3, 0, cz + 3, 'light_gray_concrete')
    for sx in (-2, 2):
        for sz in (-2, 2):
            k.fill(cx + sx, 1, cz + sz, cx + sx, 6, cz + sz, 'gray_concrete')
    for y, r in ((4, 0.6), (5, 1.2), (6, 2.2)):
        k.disc(cx, y, cz, r, 'gray_concrete')
    for y in range(7, 19):
        k.disc(cx, y, cz, 2.5, 'orange_concrete' if y in (15, 16) else 'gray_concrete' if y in (7, 18) else 'white_concrete')
    k.disc(cx, 19, cz, 1.6, 'light_gray_concrete').fill(cx, 20, cz, cx, 21, cz, 'iron_bars').set(cx + 1, 20, cz, 'polished_deepslate')
    for y in range(7, 19):
        k.set(cx, y, cz + 3, 'ladder[facing=south]')
    k.beam((cx - 1, 1, cz + 14), (cx - 1, 17, cz + 3), 'polished_deepslate').beam((cx, 1, cz + 14), (cx, 17, cz + 3), 'black_concrete').beam((cx + 1, 1, cz + 14), (cx + 1, 17, cz + 3), 'polished_deepslate')
    k.fill(cx, 1, cz + 8, cx, 6, cz + 8, 'stripped_spruce_log[axis=y]')
    return k


def closure_yard(k):
    """The road, the bays for sand and stone, lamps on legs, tape on posts and the spoil round it."""
    # Bays of sleepers with what is left in them.
    for i, mix in enumerate((('gravel', 'gravel'), ('andesite', 'cobblestone'))):
        z = 28 + i * 4
        for x in range(42, 47):
            for zz in range(z, z + 3):
                h = 3.3 - abs(zz - z - 1) * 0.7 - (46 - x) * 0.55 + 0.4 * k.noise(x, zz, 1.1)
                for y in range(1, int(h) + 1):
                    k.soft(x, y, zz, mix[(x + zz) % 2])
    for z in (27, 31, 35):
        k.fill(42, 1, z, 46, 1, z, 'stripped_spruce_log[axis=x]').fill(44, 2, z, 46, 2, z, 'spruce_planks').set(43, 2, z, 'spruce_slab[type=bottom]')
    # Lamps on three legs, one of them fallen over.
    for x, z, way in ((19, 25, 'east'), (39, 14, 'west')):
        k.fill(x, 1, z, x, 6, z, 'andesite_wall').fill(x, 7, z - 1, x, 8, z + 1, 'gray_concrete')
        dx = DIRS[way][0]
        k.fill(x + dx, 7, z - 1, x + dx, 8, z + 1, LAMP)
    k.fill(21, 1, 26, 24, 1, 26, 'andesite_wall').fill(24, 1, 25, 24, 2, 27, 'gray_concrete')
    # Stacks of forms and rods by the slab, a barrow and drums.
    k.fill(19, 1, 1, 24, 1, 2, 'spruce_planks').fill(19, 2, 1, 23, 2, 2, 'spruce_slab[type=bottom]').fill(27, 1, 1, 33, 1, 1, 'iron_bars').fill(27, 2, 1, 32, 2, 1, 'iron_bars')
    k.drums(36, 1, 1, 5, 2).drums(1, 1, 12, 4, 2).crates(1, 1, 16, 4, ('barrel[facing=up]', 'spruce_planks', 'composter'), 1)
    # The gate posts and the tape.
    for x in (1, 46):
        for z in (20, 27):
            if x == 1 or z == 20:
                k.fill(x, 1, z, x, 3, z, 'light_gray_concrete').stripes(x, 1, z, x, 2, z).set(x, 4, z, LAMP if z == 20 else 'smooth_stone_slab[type=bottom]')
    for n, (x, z) in enumerate([(1, 1), (5, 1), (9, 1), (13, 1), (1, 5), (1, 9)]):
        k.fill(x, 1, z, x, 2, z, 'spruce_fence').set(x, 3, z, 'orange_wool' if n % 2 else 'white_wool')

    def height(x, z):
        road = 0.35 if abs(z - 24) < 2.6 + 0.5 * k.noise(x, z, 0.7) else 0
        edge = min(x, z, 47 - x, 35 - z)
        body = 0.35 if edge > 1.6 + 1.6 * k.noise(x, z, 0.5, 4) else 0
        bank = 0
        for px, pz, r, h in ((2, 33, 6, 2.4), (45, 2, 6, 2.6), (17, 13, 3.4, 1.4), (46, 15, 4, 1.6), (26, 34, 3, 1.4), (10, 1, 4, 1.4)):
            bank = max(bank, h - math.hypot(x - px, z - pz) * h / r + 0.4 * k.noise(x, z, 0.6, 5))
        if road:
            bank = 0
        return min(max(road, body, bank), 0.45 + edge * 0.9)

    def soil(x, z):
        if abs(z - 24) < 2.2:
            return k.pick((x // 3, z // 3, 'road'), {'gravel': 4, 'andesite': 2, 'light_gray_concrete': 1, 'stone': 1})
        return k.soil(x, z)
    k.heap(height, soil=soil)
    return k


TIMBER = 'stripped_dark_oak_wood[axis=y]'


def survey_station():
    """The survey's instrument on its three legs, big enough to walk about in, with its plumb line over the stone."""
    k = Works('survey_station', (43, 37, 37),
              "LORE: the deep gathering row, the survey desk and its kit. The survey party wanted to fix the copy against the original and the instruments they had were too small, so they built one "
              "with a stair in it. It stands on three legs over a benchmark stone with a ring of pegs round it. The bob on its line has not moved since. PURPOSE: a small safe stop with a view: a desk "
              "with survey notes and a strongbox behind the lens. ROUTES: the path comes in from the east and from the south to the ring of pegs. The stair winds up round the plumb line to the "
              "circle under the telescope, a catwalk goes round to its open end, where the eyepiece has been taken out to be cleaned, and the tube can be walked up to the big lens. The hut door "
              "faces the ring. SCALE: 43x37x37, the legs 16 from the middle, the circle 15 across and 20 up, the tube 28 long.",
              zone_facts={'hut': {'lit': True}, 'ring': {'lit': True}})
    k.ways_in((42, 1, 17), (21, 1, 36))
    k.zone('ring', 14, 1, 10, 28, 4, 24).zone('hut', 29, 1, 26, 35, 3, 30)
    cx, cz, top = 21, 17, 20
    # The legs, each two timbers thick with copper bands and an iron shoe.
    for turn in (90, 210, 330):
        a = math.radians(turn)
        foot, head = (cx + math.cos(a) * 16, 1, cz + math.sin(a) * 16), (cx + math.cos(a) * 6.3, 19, cz + math.sin(a) * 6.3)
        for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)):
            k.beam((foot[0] + i - 0.5, 1, foot[2] + j - 0.5), (head[0] + i - 0.5, 19, head[2] + j - 0.5), TIMBER)
        for (x, y, z) in [p for p in list(k.b.grid) if math.hypot(p[0] - cx, p[2] - cz) > 5]:
            if k.get(x, y, z) == 'stripped_dark_oak_wood' and abs(math.atan2(math.sin(math.atan2(z - cz, x - cx) - a), math.cos(math.atan2(z - cz, x - cx) - a))) < 0.5:
                if y in (1, 2):
                    k.set(x, y, z, 'polished_deepslate')
                elif y in (3, 8, 9, 15):
                    k.set(x, y, z, 'waxed_cut_copper')
        k.disc(round(foot[0]), 0, round(foot[2]), 2.4, 'cobblestone')
    # The spreaders between them.
    knees = [(cx + math.cos(math.radians(t)) * 14.6, 4, cz + math.sin(math.radians(t)) * 14.6) for t in (90, 210, 330)]
    for one, two in zip(knees, knees[1:] + knees[:1]):
        k.beam(one, two, 'stripped_spruce_wood[axis=y]')
    winding(k, cx, cz, top)
    telescope(k, cx, cz, top)
    # The bob over the stone and the ring of pegs.
    k.disc(cx, 0, cz, 9.4, 'gravel').disc(cx, 0, cz, 6.4, {'stone_bricks': 4, 'polished_andesite': 2, 'cracked_stone_bricks': 1}).disc(cx, 0, cz, 2.4, 'polished_andesite')
    k.fill(cx - 1, 1, cz - 1, cx + 1, 1, cz + 1, 'polished_andesite_slab[type=bottom]').set(cx, 1, cz, 'waxed_chiseled_copper')
    for y, r in ((3, 0.5), (4, 0.5), (5, 1.0), (6, 1.5), (7, 1.5), (8, 1.0)):
        k.disc(cx, y, cz, r, 'waxed_cut_copper' if y not in (3, 7) else 'polished_deepslate')
    for y in range(9, top):
        k.set(cx, y, cz, 'iron_chain[axis=y]')
    for i in range(16):
        a = math.tau * i / 16
        x, z = round(cx + math.cos(a) * 8.6), round(cz + math.sin(a) * 8.6)
        if k.empty(x, 1, z) and i not in (0, 4):
            k.set(x, 1, z, 'stripped_spruce_log[axis=y]').set(x, 2, z, 'red_carpet' if i % 2 else 'white_carpet')
    survey_hut(k)
    # Poles in red and white at the corners of the plot, one of them down.
    for x, z, n in ((3, 20, 8), (39, 3, 9), (37, 24, 7), (6, 32, 8)):
        for y in range(1, n):
            k.set(x, y, z, 'red_concrete' if (y // 2) % 2 else 'white_concrete')
        k.fill(x + 1, n - 2, z, x + 2, n - 1, z, 'red_wool').set(x, n, z, 'stone_button[face=floor,facing=north]')
        k.fill(x - 1, 0, z - 1, x + 1, 0, z + 1, 'cobblestone')
    for i in range(7):
        k.set(12 + i, 1, 33, 'white_concrete' if (i // 2) % 2 else 'red_concrete')
    survey_ground(k, cx, cz)
    return k


def winding(k, cx, cz, top):
    """The stair round the plumb line: half steps two wide, a string and a rail on the outside."""
    pitch, turns = 10.0, 2
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            d = math.hypot(x - cx, z - cz)
            if not 2.9 < d <= 6.0 or d > 5.1 and x > cx + 4 and z in (cz, cz + 1, cz + 2):
                continue
            a = (math.degrees(math.atan2(z - cz, x - cx)) + 360) % 360
            for n in range(turns):
                at = round((1 + (n + a / 360) * pitch) * 2) / 2
                low = int(math.ceil(at)) - 1
                if low < 1 and d <= 5.1:
                    continue
                if d <= 5.1:
                    k.set(x, low, z, 'dark_oak_slab[type=%s]' % ('top' if at == int(at) else 'bottom'))
                else:
                    k.soft(x, max(1, low), z, 'dark_oak_fence').soft(x, max(1, low) + 1, z, 'dark_oak_fence')
    # Hangers from the head that carry it.
    for t in (45, 135, 225, 315):
        a = math.radians(t)
        x, z = round(cx + math.cos(a) * 5.6), round(cz + math.sin(a) * 5.6)
        for y in range(4, top):
            k.soft(x, y, z, 'iron_chain[axis=y]')


def telescope(k, cx, cz, top):
    """The head: a graduated circle, two standards, the tube with its lens and the catwalk to its open end."""
    for x in range(cx - 9, cx + 10):
        for z in range(cz - 9, cz + 10):
            d = math.hypot(x - cx, z - cz)
            a = (math.degrees(math.atan2(z - cz, x - cx)) + 360) % 360
            if 5.6 < d <= 7.4:
                k.set(x, top - 2, z, TIMBER).set(x, top - 1, z, 'waxed_cut_copper' if d > 6.4 else TIMBER)
            if d <= 8.4:
                well = 2.9 < d <= 5.1 and a > 220
                if well:
                    k.air(x, top, z, x, top + 3, z)
                    if a > 338:
                        k.set(x, top, z, 'dark_oak_slab[type=top]')
                    continue
                k.set(x, top, z, ('black_concrete' if abs(a / 15 - round(a / 15)) * 15 * d * 0.0175 < 0.55 else 'white_concrete') if d > 7.4 else 'waxed_cut_copper' if d > 6.4 else 'spruce_planks' if d > 1.2 else 'polished_deepslate')
                k.air(x, top + 1, z, x, top + 3, z)
                if d > 7.5 and not (x < cx - 4 and 4 < z - cz < 7):
                    k.set(x, top + 1, z, 'iron_bars')
            if 5.1 < d <= 5.9 and a > 220 and a < 335:
                k.set(x, top + 1, z, 'dark_oak_fence')
    # Standards with their bearings and the circle that reads the height.
    for s in (-1, 1):
        z = cz + 5 * s
        for y in range(top + 1, top + 9):
            w = max(1, round(3.2 - (y - top) * 0.3))
            k.fill(cx - w, y, z, cx + w, y, z, 'light_gray_concrete')
            if y < top + 5:
                k.fill(cx - w + 2, y, z, cx + w - 2, y, z, 'air')
        k.fill(cx - 3, top + 1, z, cx + 3, top + 1, z, 'polished_deepslate')
        for u in range(-4, 5):
            for v in range(-4, 5):
                d = math.hypot(u, v)
                if d <= 3.5 and s == 1:
                    t = math.degrees(math.atan2(v, u)) / 22.5
                    k.set(cx + u, top + 7 + v, z + 1, 'waxed_cut_copper' if d < 1.2 else ('black_concrete' if abs(t - round(t)) * d * 0.39 < 0.42 else 'white_concrete') if d > 2.4 else 'smooth_stone')
                elif d <= 1.5 and s == -1:
                    k.set(cx + u, top + 7 + v, z - 1, 'waxed_cut_copper')
    # The tube.
    tilt = math.radians(14)
    dx, dy = math.cos(tilt), math.sin(tilt)
    ax, ay = cx, top + 7
    for x in range(0, 43):
        for y in range(top, 37):
            for z in range(cz - 6, cz + 7):
                s = (x - ax) * dx + (y - ay) * dy
                q = math.hypot(-(x - ax) * dy + (y - ay) * dx, z - cz)
                if not -13.4 < s < 16.5:
                    continue
                r = 4.4 if s > 11 else 3.5
                band = min(abs(s - b) for b in (-13, -6, 4.5, 11.2, 16)) < 0.6
                if q <= r - 0.6:
                    k.set(x, y, z, 'air')
                elif q <= r + 0.4:
                    k.set(x, y, z, 'polished_deepslate' if band else 'waxed_cut_copper' if s < 4.5 else 'waxed_exposed_cut_copper' if s < 11 else 'gray_concrete')
                elif q <= r + 1.2 and band:
                    k.set(x, y, z, 'polished_deepslate')
                if q <= 3.3 and abs(s - 13) < 0.52:
                    k.set(x, y, z, 'black_stained_glass' if min(abs(z - cz), abs(-(x - ax) * dy + (y - ay) * dx)) < 0.5 else 'light_blue_stained_glass')
    # Planks along its inside.
    last = None
    for x in range(8, 33):
        want = ay + (x - ax) * dy / dx - 2.5
        at = round(want * 2) / 2
        if last is not None:
            at = max(last, min(last + 0.5, at))
        last = at
        low = int(math.ceil(at)) - 1
        for z in (cz - 1, cz, cz + 1):
            k.set(x, low, z, 'spruce_slab[type=%s]' % ('top' if at == int(at) else 'bottom'))
            if x < 32:
                k.air(x, low + 1, z, x, low + 3, z)
    k.set(31, 25, cz - 2, LAMP).set(24, 27, cz + 3, LAMP).set(16, 25, cz - 3, LAMP)
    # Knobs for the fingers of somebody a good deal larger.
    for x, y, z, r in ((27, 24, cz + 5, 1.6), (15, 23, cz - 5, 1.6)):
        k.wheel(x, y, z, r, 'z', 'waxed_exposed_cut_copper', 'waxed_exposed_cut_copper', hub='polished_deepslate')
        k.set(x, y, z + (1 if z < cz else -1), 'polished_deepslate')
    # The catwalk round to the open end and the eyepiece on its trestle.
    for x0, z0, x1, z1 in ((3, cz + 5, 14, cz + 6), (3, cz - 2, 6, cz + 6)):
        k.fill(x0, top, z0, x1, top, z1, 'spruce_planks').air(x0, top + 1, z0, x1, top + 3, z1)
    k.fill(7, top, cz - 2, 7, top, cz + 2, 'spruce_planks')
    k.fill(3, top, cz + 7, 14, top, cz + 7, TIMBER).fill(2, top, cz - 3, 2, top, cz + 7, TIMBER).fill(2, top, cz - 3, 7, top, cz - 3, TIMBER)
    k.rail(((14, cz + 7), (2, cz + 7), (2, cz - 3), (7, cz - 3)), top + 1, 'iron_bars').rail(((7, cz + 4), (12, cz + 4)), top + 1, 'iron_bars')
    k.fill(7, top, cz + 4, 12, top, cz + 4, TIMBER)
    k.beam((3, top - 1, cz + 7), (15, top - 7, cz + 4), TIMBER).beam((3, top - 1, cz - 3), (13, top - 6, cz - 3), TIMBER)
    k.fill(3, top + 1, cz - 2, 3, top + 1, cz - 1, 'spruce_slab[type=top]').set(3, top + 2, cz - 2, 'polished_deepslate').set(3, top + 2, cz - 1, 'waxed_cut_copper').set(3, top + 1, cz + 5, 'barrel[facing=up]').set(3, top + 2, cz + 5, 'lantern')
    k.loot(32, int(math.ceil(last)), cz + 1, 'west', 'survey_strongbox').set(31, int(math.ceil(last)), cz - 1, 'spruce_stairs[facing=west]')
    return k


def survey_hut(k):
    """The hut by the south leg: the desk, the charts, a bunk and a stove."""
    x0, z0, x1, z1 = 28, 25, 36, 31
    k.fill(x0, 0, z0, x1, 0, z1, 'cobblestone').fill(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, 'spruce_planks')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                corner = x in (x0, x1) and z in (z0, z1)
                for y in range(1, 5):
                    k.set(x, y, z, TIMBER if corner else {'cobblestone': 3, 'stone': 2, 'andesite': 2} if y == 1 else 'spruce_planks' if y < 4 else 'stripped_spruce_log[axis=%s]' % ('x' if z in (z0, z1) else 'z'))
            else:
                k.air(x, 1, z, x, 4, z)
    k.gable(x0, z0, x1, z1, 5, 'dark_oak_stairs', 'spruce_planks', axis='x', over=1, ridge='dark_oak_slab')
    k.beams(x0 + 1, z0 + 1, x1 - 1, z1 - 1, 5, 'stripped_spruce_log', 3, 'z')
    k.door(31, 1, z0, 'north', 'spruce_door', opened=True).set(31, 0, z0 - 1, 'cobblestone').fill(30, 3, z0 - 1, 32, 3, z0 - 1, 'dark_oak_slab[type=bottom]')
    for x, z, out in ((34, z0, 'north'), (31, z1, 'south'), (x0, 28, 'west'), (x1, 28, 'east')):
        k.window(x, 2, z, out, 2 if out in ('north', 'south') else 1, 2, 'glass_pane', sill='spruce_stairs')
    # The desk under the south window, charts, the case the lens came in, a bunk and the stove.
    k.fill(30, 1, 30, 32, 1, 30, 'spruce_slab[type=top]').set(30, 2, 30, 'lantern').set(31, 2, 30, 'white_carpet').set(32, 2, 30, 'white_carpet').chair(31, 1, 29, 'south', 'spruce_stairs')
    k.loot(33, 1, 30, 'north', 'survey_desk').set(29, 1, 30, 'cartography_table').set(29, 2, 30, 'flower_pot')
    k.bed(35, 1, 27, 'south', 'light_gray').set(35, 1, 29, 'barrel[facing=up]').set(35, 2, 29, 'candle[candles=2,lit=true]').set(35, 3, 30, 'spruce_shelf[facing=north]').set(35, 1, 30, 'spruce_shelf[facing=north]')
    k.stove(29, 1, 26, 'south', 0, 'smoker')
    for y in range(2, 10):
        k.set(29, y, 26, 'andesite_wall')
    k.set(29, 1, 28, 'spruce_shelf[facing=east]').set(33, 3, 26, 'spruce_shelf[facing=south]').set(34, 1, 26, 'composter')
    k.pendant(32, 3, 28, 'lantern[hanging=true]')
    # Spare poles leaning by the door and a bench outside.
    k.fill(33, 1, 24, 33, 3, 24, 'red_concrete').set(33, 2, 24, 'white_concrete').bench(35, 1, 24, 'north', 2, 'spruce_stairs')
    k.lamp(28, 1, 23, 4, light='lantern', arm='north')
    return k


def survey_ground(k, cx, cz):
    """The worn ground round the station: lines of stone out to the four quarters, the paths and the edge."""
    for i in range(10, 18):
        for dx, dz in ((i, 0), (-i, 0), (0, i), (0, -i)):
            x, z = cx + dx, cz + dz
            if 0 <= x < 43 and 0 <= z < 37 and k.free(x, 0, z):
                k.set(x, 0, z, 'polished_andesite' if i % 4 else 'stone_bricks')

    def height(x, z):
        d = math.hypot(x - cx, z - cz)
        edge = min(x, z, 42 - x, 36 - z)
        worn = 0.35 if d < 12.4 + 1.6 * k.noise(x, z, 0.5) or abs(z - cz) < 1.8 + 0.4 * k.noise(x, z, 0.8) and x > cx or abs(x - cx - 3 * math.sin(z * 0.24)) < 1.9 and z > cz or \
            math.hypot((x - 32) / 8, (z - 27) / 6.5) + 0.15 * k.noise(x, z, 0.7) < 1 else 0
        bank = 0
        for px, pz, r, h in ((6, 8, 5, 1.6), (37, 8, 5, 1.7), (21, 34, 4.5, 1.2), (3, 27, 4, 1.5), (13, 2, 4, 1.4)):
            bank = max(bank, h - math.hypot(x - px, z - pz) * h / r + 0.35 * k.noise(x, z, 0.6, 5))
        return min(max(worn, bank), 0.45 + edge * 0.9)
    k.heap(height)
    k.scatter(1, 1, 41, 35, 1, ('cobblestone_slab[type=bottom]', 'short_dry_grass', 'andesite_slab[type=bottom]'), 0.015)
    k.fill(8, 1, 23, 10, 1, 24, 'spruce_planks').set(9, 2, 23, 'orange_wool').set(8, 2, 24, 'barrel[facing=up]')
    return k


def containment_annex():
    """A vault for things that came out the wrong size, and the one that would not stop growing."""
    k = Works('containment_annex', (46, 39, 42),
              "Lore: LORE 7 'The Catalogue' rows (proposal B10). Large non-conforming objects are held in Containment, and this annex is a field shelf for them: six plinths cut to six different "
              "objects. A mug, a key, a teaspoon and a flower pot that is exactly right still stand on theirs. The chair went on growing after it was filed and has gone up through the roof. The shoe "
              "broke its plinth and left through the north wall in hops. The records still list all six. Purpose: a loot stop on the way and a hook for Catalogue lore. No repeating cells: one hall, a "
              "lobby, the card room and the registrar's office over them. Routes: the round vault door stands open on the south face; through the lobby into the hall, or up the stair to the office and "
              "along the gallery to a ladder on the chair's leg, which comes out on the seat over the roof. The breach in the north wall is five wide. Scale: 46x39x42, the hall 24x24 inside and 9 "
              "high, the chair 13 square and 37 high.", zone_facts={'hall': {'lit': True}})
    k.ways_in((10, 1, 41), (28, 1, 0))
    k.zone('hall', 16, 1, 9, 39, 4, 32)
    main = {'andesite': 3, 'polished_andesite': 2, 'stone': 2}
    # The hall and the lower block on its west side.
    for x0, z0, x1, z1, h in ((15, 8, 40, 33, 10), (6, 8, 15, 33, 11)):
        k.fill(x0, 0, z0, x1, 0, z1, 'polished_deepslate')
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                edge = x in (x0, x1) or z in (z0, z1)
                i = x if z in (z0, z1) else z
                for y in range(1, h + 1):
                    if edge:
                        k.set(x, y, z, k.pick((x0, z if z in (z0, z1) else x, i // 5, y // 4), main))
                    elif y < h:
                        k.set(x, y, z, 'air')
                    else:
                        k.set(x, y, z, k.pick((x // 5, z // 5, 'roof'), {'smooth_stone': 3, 'andesite': 2, 'light_gray_concrete': 2}))
    # Fins that lean on the walls, a dark foot and a lip round the roofs.
    for x0, z0, x1, z1, h, sides in ((15, 8, 40, 33, 10, 'nse'), (6, 8, 15, 33, 11, 'nsw')):
        for side in sides:
            along = range(x0, x1 + 1) if side in 'ns' else range(z0, z1 + 1)
            for i, c in enumerate(along):
                fin = i % 5 == 0 and not (side == 's' and x0 == 15 and i in (5, 10))
                for out in range(1, 4):
                    x, z = (c, z0 - out) if side == 'n' else (c, z1 + out) if side == 's' else (x0 - out, c) if side == 'w' else (x1 + out, c)
                    if fin:
                        top = {1: h - 1, 2: h - 5, 3: 2}[out]
                        k.fill(x, 0, z, x, top, z, 'light_gray_concrete')
                        if out > 1:
                            k.set(x, top + 1, z, 'polished_deepslate_slab[type=bottom]')
                    elif out == 1:
                        k.set(x, 0, z, 'polished_deepslate').set(x, 1, z, 'polished_deepslate').set(x, h, z, 'light_gray_concrete')
                        k.set(x, h - 1, z, 'polished_deepslate_stairs[facing=%s,half=top]' % {'n': 'south', 's': 'north', 'e': 'west', 'w': 'east'}[side])
                if fin:
                    x, z = (c, z0 - 1) if side == 'n' else (c, z1 + 1) if side == 's' else (x0 - 1, c) if side == 'w' else (x1 + 1, c)
                    k.set(x, h, z, 'light_gray_concrete')
        k.ring(x0, h + 1, z0, x1, h + 1, z1, 'light_gray_concrete')
    k.fill(17, 1, 34, 29, 9, 34, 'light_gray_concrete').fill(17, 1, 34, 29, 1, 34, 'polished_deepslate').number(20, 3, 34, 'south', '06')
    annex_door(k)
    annex_hall(k)
    annex_rooms(k)
    the_chair(k, 28, 20)
    annex_yard(k)
    return k


def annex_door(k):
    """A round door as thick as a man, swung out and left."""
    cx, cy, z = 10, 3.5, 33
    for x in range(5, 16):
        for y in range(1, 9):
            d = math.hypot(x - cx, y - cy)
            if d <= 2.9:
                k.air(x, y, z - 1, x, y, z + 3)
            elif d <= 4.3:
                k.set(x, y, z, 'polished_deepslate').set(x, y, z + 1, 'waxed_weathered_cut_copper' if (x + y) % 2 else 'polished_deepslate')
    k.fill(8, 0, 33, 12, 0, 36, 'polished_deepslate')
    # The leaf, on its hinge at the east side.
    for zz in range(34, 42):
        for y in range(1, 8):
            d = math.hypot(zz - 38, y - 3.6)
            if d <= 3.1:
                k.set(15, y, zz, 'polished_deepslate' if d > 2.2 else 'waxed_weathered_cut_copper' if d > 1.2 else 'waxed_exposed_cut_copper')
                if d <= 2.4:
                    k.set(14, y, zz, 'gray_concrete')
    for zz, y in ((38, 6), (38, 1), (36, 4), (40, 4)):
        k.set(13, y, zz, 'waxed_weathered_copper_grate')
    k.wheel(13, 4, 38, 1.6, 'x', 'waxed_exposed_copper_grate', 'waxed_exposed_copper_grate', hub='polished_deepslate')
    k.fill(14, 2, 34, 14, 2, 34, 'polished_deepslate').fill(14, 5, 34, 14, 5, 34, 'polished_deepslate')
    return k


def annex_hall(k):
    """Six plinths, five things and a hole."""
    k.floor(16, 9, 39, 32, 0, {'smooth_stone': 4, 'polished_andesite': 1}, border='polished_deepslate')
    for x in range(16, 40):
        for z in (13, 27):
            if k.get(x, 0, z) != 'polished_deepslate' and x % 4 < 2:
                k.set(x, 0, z, 'yellow_concrete')

    def plinth(cx, cz, r, h=1, top='polished_andesite', posts=True):
        k.fill(cx - r, 1, cz - r, cx + r, h, cz + r, 'polished_deepslate').fill(cx - r, h, cz - r, cx + r, h, cz + r, top)
        for sx in (-1, 1) if posts else ():
            for sz in (-1, 1):
                k.fill(cx + sx * (r + 1), 1, cz + sz * (r + 1), cx + sx * (r + 1), 1, cz + sz * (r + 1), 'andesite_wall')
    for x in (23, 33):
        k.fill(x, 1, 32, x, 9, 32, 'light_gray_concrete')
    for z in (9, 15, 21, 27):
        k.fill(39, 1, z, 39, 9, z, 'light_gray_concrete')
    # One: the mug, with what was in it.
    plinth(28, 30, 2)
    for y in range(2, 8):
        k.disc(28, y, 30, 2.6, 'white_concrete' if y not in (4, 5) else 'light_blue_concrete')
        if y > 2:
            k.disc(28, y, 30, 1.6, 'brown_concrete' if y < 6 else 'brown_stained_glass' if y == 6 else 'air')
    k.fill(31, 3, 30, 32, 3, 30, 'white_concrete').fill(32, 4, 30, 32, 5, 30, 'white_concrete').fill(31, 6, 30, 32, 6, 30, 'white_concrete')
    # Two: the key in its slot.
    plinth(37, 29, 1, 1)
    k.fill(37, 2, 29, 37, 5, 29, 'waxed_cut_copper').fill(38, 2, 29, 39, 2, 29, 'waxed_cut_copper').set(38, 4, 29, 'waxed_cut_copper')
    for u in range(-2, 3):
        for v in range(-2, 3):
            if 1.3 < math.hypot(u, v) < 2.5:
                k.set(37 + u, 7 + v, 29, 'waxed_cut_copper')
    # Three: the teaspoon, leaning in the corner where it fell.
    plinth(36, 12, 1, 1)
    k.beam((36, 2, 12), (38, 5, 10), 'light_gray_concrete')
    for u in range(-2, 3):
        for v in range(0, 5):
            if math.hypot(u / 1.9, (v - 2) / 2.4) <= 1.05:
                k.set(38 + (u + 1) // 2, 5 + v, 10 - u // 2 - 1 if u > 0 else 10 - u // 2, 'white_concrete' if abs(u) < 2 else 'light_gray_concrete')
    # Four: a flower pot. Nothing is wrong with it. It has the best lamp and a rope round it.
    plinth(19, 12, 1, 2, 'smooth_stone', posts=False)
    k.set(19, 3, 12, 'potted_poppy')
    for x in range(18, 21):
        for z in range(11, 14):
            for y in range(3, 6):
                if (x, z) != (19, 12) or y == 5:
                    k.set(x, y, z, 'glass' if (x, z) != (19, 12) or y == 5 else 'air')
    for x in range(16, 23):
        for z in range(9, 16):
            if max(abs(x - 19), abs(z - 12)) == 3:
                k.set(x, 1, z, 'andesite_wall' if abs(x - 19) == 3 and abs(z - 12) == 3 or x == 19 or z == 12 else 'iron_chain[axis=%s]' % ('x' if abs(z - 12) == 3 else 'z'))
    k.set(19, 8, 12, LAMP).set(19, 9, 12, 'iron_chain[axis=y]').air(20, 1, 15, 21, 1, 15).air(22, 1, 13, 22, 1, 14)
    # Six: the plinth the shoe broke and the way it went.
    plinth(28, 10, 2)
    k.air(27, 1, 9, 30, 2, 9).set(26, 1, 12, 'cobbled_deepslate').set(29, 2, 12, 'cobbled_deepslate_slab[type=bottom]').set(30, 1, 9, 'cobbled_deepslate_slab[type=bottom]')
    k.air(26, 1, 5, 30, 6, 8)
    for x in range(23, 34):
        for y in range(1, 11):
            if math.hypot((x - 28) / 3.4, (y - 3.5) / 4.3) + 0.12 * k.noise(x * 3, y * 3, 0.9) < 1:
                k.air(x, y, 7, x, y, 8)
    for x, y in ((25, 5), (31, 4), (26, 8), (30, 8), (28, 9)):
        k.soft(x, y, 7, 'iron_bars')
    k.rubble(25, 6, 2, {'light_gray_concrete': 3, 'smooth_stone': 1, 'gravel': 2}, y=1, h=1).rubble(32, 6, 2, {'light_gray_concrete': 3, 'smooth_stone': 1, 'gravel': 2}, y=1, h=2)
    k.air(27, 1, 5, 30, 4, 8)
    # Lamps over the plinths, half of them on, and the trolley that brought the chair in, with its crate.
    for x, z in ((19, 30), (37, 27), (36, 13), (28, 10), (28, 31), (33, 30), (18, 20), (38, 20)):
        k.set(x, 10, z, 'sea_lantern' if (x, z) not in ((33, 30), (18, 20)) else 'light_gray_stained_glass')
        if (x, z) in ((37, 27), (36, 13), (28, 10), (19, 30), (38, 20)):
            k.set(x, 9, z, 'iron_chain[axis=y]').set(x, 8, z, LAMP)
    # A lamp on each pillar at the height of a face, for whoever has to read the cards.
    for x, z in ((23, 31), (33, 31), (38, 15), (38, 21), (38, 27)):
        k.soft(x, 3, z, 'lantern[hanging=true]').soft(x, 4, z, 'polished_deepslate_slab[type=bottom]')
    k.fill(17, 1, 31, 20, 1, 32, 'spruce_planks').fill(17, 2, 32, 20, 2, 32, 'spruce_planks').set(18, 1, 31, 'hay_block[axis=x]').set(19, 1, 31, 'hay_block[axis=x]').set(21, 1, 31, 'spruce_slab[type=bottom]').set(17, 2, 31, 'spruce_planks')
    k.loot(39, 1, 23, 'west', 'containment_annex', 'barrel').set(39, 1, 22, 'barrel[facing=up]').set(39, 1, 24, 'polished_deepslate').set(39, 2, 24, 'lantern')
    # The gallery along two sides.
    k.fill(16, 6, 9, 17, 6, 26, 'waxed_weathered_copper_grate').fill(18, 6, 9, 18, 6, 25, 'gray_concrete').air(16, 7, 9, 18, 9, 26)
    k.fill(18, 7, 9, 18, 7, 24, 'iron_bars')
    for z in (9, 17, 25):
        k.fill(18, 1, z, 18, 5, z, 'polished_deepslate')
    k.fill(16, 6, 25, 21, 6, 26, 'waxed_weathered_copper_grate').air(16, 7, 25, 21, 9, 26).rail(((19, 24), (21, 24)), 7, 'iron_bars').fill(16, 7, 27, 16, 7, 27, 'iron_bars')
    k.fill(17, 6, 27, 21, 6, 27, 'gray_concrete').fill(17, 7, 27, 21, 7, 27, 'iron_bars').fill(18, 6, 24, 21, 6, 24, 'gray_concrete')
    return k


def the_chair(k, cx, cz):
    """A kitchen chair, thirteen blocks square and still at it."""
    wood, dark = {'stripped_oak_wood[axis=y]': 1}, {'oak_planks': 4, 'stripped_oak_wood[axis=x]': 1}
    k.fill(cx - 5, 1, cz - 5, cx + 5, 1, cz + 5, {'polished_andesite': 3, 'cracked_deepslate_tiles': 1, 'cobbled_deepslate': 1})
    k.air(cx - 3, 1, cz - 3, cx + 3, 1, cz + 3).fill(cx - 3, 0, cz - 3, cx + 3, 0, cz + 3, {'cracked_deepslate_tiles': 2, 'cobbled_deepslate': 1, 'gravel': 1})
    # The hole it made.
    for x in range(cx - 10, cx + 11):
        for z in range(cz - 10, cz + 11):
            d = max(abs(x - cx), abs(z - cz)) + 0.9 * k.noise(x * 2, z * 2, 0.6)
            if d < 7.6:
                k.air(x, 10, z, x, 11, z)
            elif d < 9.0 and k.get(x, 10, z) and 16 < x < 40 and 9 < z < 33:
                if k.rng.random() < 0.6:
                    k.set(x, 11, z, k.pick((x // 2, z // 2), {'smooth_stone': 2, 'light_gray_concrete': 2, 'andesite': 1}))
                    if d < 8.2 and k.rng.random() < 0.5:
                        k.set(x, 12, z, 'iron_bars')
                elif k.rng.random() < 0.5:
                    k.set(x, 11, z, 'iron_bars')
    k.air(cx - 8, 11, cz + 3, cx - 7, 13, cz + 6)
    seat = 16
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = cx + 6 * sx, cz + 6 * sz
            k.fill(x, 0, z, x - sx, seat - 1, z - sz, wood)
            for i, j in ((0, 0), (sx, 0), (0, sz), (sx, sz)):
                k.set(x - i, 1, z - j, 'polished_deepslate')
    k.fill(cx - 4, 8, cz - 5, cx + 4, 8, cz - 5, 'stripped_oak_wood[axis=x]').fill(cx - 4, 12, cz + 5, cx + 4, 12, cz + 5, 'stripped_oak_wood[axis=x]').fill(cx - 4, 5, cz + 5, cx + 4, 5, cz + 5, 'stripped_oak_wood[axis=x]')
    for x in (cx - 5, cx + 5):
        k.fill(x, 13, cz - 4, x, 13, cz + 4, 'stripped_oak_wood[axis=z]').fill(x, 9, cz - 4, x, 9, cz + 4, 'stripped_oak_wood[axis=z]')
    # The seat with its worn front edge.
    k.fill(cx - 7, seat, cz - 6, cx + 7, seat + 1, cz + 7, dark)
    for x, z in ((cx - 7, cz + 7), (cx + 7, cz + 7), (cx - 7, cz - 6), (cx + 7, cz - 6)):
        k.air(x, seat, z, x, seat + 1, z)
    # The back: two posts that lean and three slats, the top one bowed.
    on = seat + 2
    for sx in (-1, 1):
        for y in range(on, 37):
            lean = (y - on) // 7
            k.fill(cx + 6 * sx, y, cz - 6 - lean, cx + 5 * sx, y, cz - 5 - lean, wood)
    for y0, y1 in ((on + 4, on + 6), (on + 9, on + 11), (on + 14, on + 18)):
        for x in range(cx - 4, cx + 5):
            for y in range(y0, y1 + 1):
                lean = (y - on) // 7
                if y == y1 and abs(x - cx) > 3 or y == y0 and abs(x - cx) < 2:
                    continue
                k.set(x, y, cz - 5 - lean - (1 if abs(x - cx) < 3 else 0), {'oak_planks': 1})
    k.fill(cx - 3, 37, cz - 8, cx + 3, 37, cz - 8, 'oak_planks')
    # The tag the Catalogue tied to it.
    for y in range(on + 11, on + 14):
        k.set(cx + 7, y, cz - 6, 'iron_chain[axis=y]')
    k.set(cx + 7, on + 14, cz - 7, 'stripped_oak_wood[axis=y]').set(cx + 7, on + 14, cz - 6, 'stripped_oak_wood[axis=y]')
    for x in range(3):
        for y in range(5):
            k.set(cx + 7, on + 6 + y, cz - 7 + x, 'white_wool' if (x, y) not in ((1, 1), (1, 3), (0, 1)) else 'gray_wool')
    # Up its leg from the gallery.
    for y in range(7, on):
        k.set(cx - 7, y, cz + 5, 'ladder[facing=west]')
    # Somebody has been living on it. They brought a chair.
    k.table(cx + 1, on, cz, 2, 1, 'spruce', ('lantern', 'cake[bites=3]')).chair(cx + 3, on, cz, 'west', 'oak_stairs')
    for i in range(4):
        for j, h in enumerate((1, 2, 1)):
            k.set(cx - 4 + i, on + h, cz - 4 + j, 'light_gray_wool')
        k.set(cx - 4 + i, on, cz - 5, 'light_gray_wool')
    k.bed(cx - 3, on, cz - 3, 'west', 'brown').set(cx - 1, on, cz - 4, 'barrel[facing=up]')
    k.set(cx + 4, on, cz + 4, 'campfire[lit=true]').set(cx + 2, on, cz + 4, 'stripped_spruce_log[axis=x]')
    k.loot(cx + 5, on, cz - 3, 'west', 'containment_annex')
    return k


def annex_rooms(k):
    """The lobby, the card room, the stair and the registrar's office with its window on the hall."""
    k.fill(7, 0, 9, 14, 0, 32, {'polished_andesite': 1}).fill(7, 6, 9, 14, 6, 32, 'spruce_planks')
    pale = {'light_gray_concrete': 4, 'white_concrete': 2, 'smooth_stone': 1}
    # The lobby and its booth.
    k.fill(7, 1, 25, 14, 5, 25, pale).air(9, 1, 25, 11, 3, 25).fill(7, 4, 25, 14, 4, 25, 'orange_terracotta')
    k.air(15, 1, 28, 15, 4, 30).fill(15, 1, 27, 15, 5, 27, 'polished_deepslate').fill(15, 1, 31, 15, 5, 31, 'polished_deepslate').stripes(15, 5, 27, 15, 5, 31)
    k.fill(12, 1, 26, 14, 1, 26, 'polished_deepslate').fill(12, 1, 27, 12, 1, 27, 'polished_deepslate').fill(12, 2, 26, 12, 3, 27, 'glass_pane').set(14, 1, 27, 'gray_wool_stairs[facing=south]').set(13, 2, 26, 'lantern')
    k.bench(7, 1, 27, 'east', 3, 'spruce_stairs').set(7, 1, 31, 'potted_dead_bush').set(9, 6, 29, 'sea_lantern').set(13, 6, 29, 'sea_lantern')
    k.set(7, 1, 26, 'barrel[facing=up]').set(7, 2, 26, 'flower_pot')
    # The card room: a drawer for everything that has been found the wrong size.
    k.fill(7, 1, 16, 14, 5, 16, pale).air(10, 1, 16, 11, 3, 16).fill(7, 4, 16, 14, 4, 16, 'orange_terracotta')
    for z in range(17, 25):
        for y in range(1, 5):
            k.set(7, y, z, 'chiseled_bookshelf[facing=east]' if (z + y) % 5 else 'barrel[facing=east]')
            if z not in (20, 21):
                k.set(14, y, z, 'dark_oak_shelf[facing=west]' if y % 2 else 'barrel[facing=west]')
    k.fill(10, 1, 19, 11, 1, 22, 'dark_oak_slab[type=top]').set(10, 2, 20, 'lantern').set(11, 2, 19, 'white_carpet').set(10, 2, 22, 'lectern[facing=west]').set(9, 1, 20, 'spruce_stairs[facing=west]').set(12, 1, 21, 'spruce_stairs[facing=east]')
    k.set(10, 2, 22, 'white_carpet').set(10, 6, 19, 'sea_lantern').set(11, 6, 23, 'sea_lantern')
    k.loot(14, 1, 20, 'west', 'containment_annex', 'barrel').air(14, 2, 20, 14, 4, 21)
    # The stair.
    k.flight(7, 1, 10, 'east', 6, 2, 'polished_deepslate_stairs', under='polished_deepslate')
    k.air(7, 6, 10, 11, 9, 11).rail(((7, 12), (12, 12)), 7, 'iron_bars').rail(((7, 9), (12, 9)), 7, 'iron_bars')
    k.air(15, 7, 10, 15, 9, 11).set(8, 1, 14, 'barrel[facing=up]').set(7, 1, 14, 'composter').set(13, 1, 9, 'cauldron').set(10, 6, 14, 'sea_lantern')
    # The registrar's office over the lobby and the drying room between.
    k.fill(7, 7, 21, 14, 10, 21, pale).air(10, 7, 21, 11, 9, 21).fill(7, 10, 21, 14, 10, 21, 'dark_oak_planks')
    k.fill(15, 8, 24, 15, 9, 30, 'glass').fill(15, 7, 24, 15, 7, 30, 'polished_deepslate')
    for x in (8, 11):
        k.fill(x, 8, 33, x + 1, 9, 33, 'glass_pane')
    for z in (12, 17, 23, 28):
        k.fill(6, 8, z, 6, 9, z, 'glass_pane')
    k.fill(10, 7, 26, 13, 7, 26, 'dark_oak_slab[type=top]').set(13, 7, 27, 'dark_oak_slab[type=top]').set(10, 8, 26, 'lantern').set(11, 8, 26, 'white_carpet').set(13, 8, 27, 'white_carpet').set(11, 7, 27, 'dark_oak_stairs[facing=south]')
    for z in (30, 31, 32):
        k.set(7, 7, z, 'chiseled_bookshelf[facing=east]').set(7, 8, z, 'chiseled_bookshelf[facing=east]')
    k.set(7, 7, 24, 'lectern[facing=east]').set(14, 7, 32, 'dark_oak_shelf[facing=north]').set(13, 7, 32, 'jukebox').set(9, 11, 27, 'sea_lantern').set(12, 11, 30, 'light_gray_stained_glass').set(10, 11, 17, 'sea_lantern')
    k.rug(8, 28, 12, 31, 7, 'green', 'gray')
    k.bench(7, 7, 14, 'east', 3, 'spruce_stairs').set(14, 7, 14, 'spruce_shelf[facing=west]').set(14, 7, 15, 'barrel[facing=up]').set(14, 7, 18, 'smithing_table').set(14, 7, 19, 'loom[facing=west]')
    return k


def annex_yard(k):
    """The apron, the shoe's way across the ground and the edge."""
    for x in range(5, 34):
        for z in range(35, 42):
            if (x < 17 or z < 40) and k.free(x, 0, z) and x + z * 0.3 < 43 + 2 * k.noise(x, z, 0.8):
                k.set(x, 0, z, k.pick((x // 4, z // 4, 'slab'), {'gray_concrete': 4, 'light_gray_concrete': 2, 'stone': 1, 'gravel': 1}) if k.noise(x, z, 0.9) > -0.6 else 'gravel')
    # The crates they came in, and one with the shape of a shoe in its straw.
    k.fill(21, 1, 36, 27, 3, 39, 'spruce_planks').fill(22, 2, 37, 26, 3, 38, 'air').fill(22, 1, 37, 26, 1, 38, 'hay_block[axis=x]').fill(27, 2, 36, 27, 3, 39, 'air')
    k.fill(21, 1, 35, 21, 3, 35, 'stripped_spruce_log[axis=y]')
    k.fill(30, 1, 37, 31, 2, 38, 'spruce_planks').set(31, 2, 37, 'air').set(32, 1, 38, 'spruce_slab[type=bottom]')
    k.lamp(5, 1, 38, 5, light='lantern', arm='east').lamp(18, 1, 38, 5, light='lantern', arm='west')
    # A left shoe came down here, once, on its way.
    for z, (x0, x1) in enumerate(((27, 28), (26, 29), (26, 29), (26, 29), (27, 29), (0, -1), (27, 29), (27, 29))):
        k.fill(x0, 0, z, x1, 0, z, 'packed_mud')
    k.set(26, 0, 0, 'coarse_dirt').set(29, 0, 0, 'coarse_dirt').set(30, 0, 2, 'coarse_dirt').set(25, 0, 3, 'coarse_dirt')

    def height(x, z):
        edge = min(x, z, 45 - x, 41 - z)
        worn = 0.35 if 4 - 1.4 * k.noise(x, z, 0.6) < x < 42 + 1.2 * k.noise(x, z, 0.6) and 5 + 1.2 * k.noise(x, z, 0.5) < z < 38 else 0
        bank = 0
        for px, pz, r, h in ((44, 14, 7, 2.6), (43, 31, 5, 2.0), (3, 12, 5, 2.2), (2, 24, 4, 1.6), (13, 4, 5, 1.8), (38, 4, 5, 2.0)):
            bank = max(bank, h - math.hypot(x - px, z - pz) * h / r + 0.4 * k.noise(x, z, 0.6, 5))
        if abs(x - 28) < 4 and z < 8:
            bank = worn = 0
        return min(max(worn, bank), 0.45 + edge * 0.9)
    k.heap(height)
    k.scatter(1, 1, 44, 40, 1, ('cobblestone_slab[type=bottom]', 'andesite_slab[type=bottom]', 'short_dry_grass'), 0.02)
    return k


def ash(x, y, z):
    """What a cast is made of: smoke that came down in layers."""
    n = math.sin(x * 0.7 + y * 0.35) + math.sin(z * 0.9 - y * 0.5)
    if y % 5 == 2:
        return 'light_gray_concrete' if n > -0.6 else 'dead_brain_coral_block'
    return 'dead_brain_coral_block' if n < -1.25 else 'dead_fire_coral_block' if n < -0.3 else 'light_gray_wool' if n < 1.1 else 'dead_bubble_coral_block'


def rebuild_floor():
    """A theatre for putting people back together. It started on one that was too large and got as far as the waist."""
    k = Works('rebuild_floor', (45, 33, 45),
              "Lore: LORE 7 'Reatomisation gear' row (proposal B11). Residue is gathered where rebuilds happen: the copy rebuilt people here, the smoke settled first and kept the shape and the coils "
              "that did the work still hum. The ash casts are people caught mid step, in the line up the south stair, round the middle and on their way out. In the middle is the last job. It was "
              "started from the waist at eight times the size and nobody has come to say stop. Its back is open. The records file the floor as a rebuild site. Purpose: a wide open stop that feeds the "
              "ash drops and the Greyback mob (C8); the lit tips of the coils mark the floor from far off. Routes: four stairs, one on each side, up to the round floor; two low arches on the "
              "corners down among the cables under it, where the drum in the middle holds a chest; a stair at the north east to the gallery the work was watched from. Scale: 45x33x45, the floor 31 "
              "across and four up, the coils 28 high, the figure 25 from the waist to the fingers. Armour stands in ash gear are the casts: positions are in 'stands'.")
    k.ways_in((0, 1, 22), (44, 1, 22), (22, 1, 0), (22, 1, 44))
    c = 22
    rebuild_stage(k, c)
    rebuild_coils(k, c)
    rebuild_figure(k, c)
    rebuild_gallery(k)
    # The people it did, and the ones it only began.
    stands = [(22, 5, 36, 180), (23, 5, 33, 190), (21, 5, 31, 170), (22, 5, 29, 180), (31, 5, 27, 130), (13, 5, 28, 230), (30, 5, 16, 40), (14, 5, 15, 330), (34, 5, 21, 270), (36, 5, 23, 280),
              (10, 5, 22, 90), (8, 5, 23, 80), (26, 5, 33, 200), (18, 5, 34, 160), (28, 5, 31, 150), (18, 11, 3, 0)]
    for x, y, z, yaw in stands:
        k.air(x, y, z, x, y + 1, z)
        k.stand(x, y, z, yaw, 'ash')
    for x, z, h in ((24, 36, 1), (20, 34, 2), (33, 25, 1), (11, 24, 2), (12, 20, 1), (32, 18, 1), (16, 31, 1), (29, 13, 2)):
        if k.empty(x, 5, z):
            k.fill(x, 5, z, x, 4 + h, z, 'andesite_wall')
            if h == 2:
                k.set(x, 6, z, 'dead_brain_coral_block')
    rebuild_ground(k, c)
    return k


def rebuild_stage(k, c):
    """The round floor on its drum, the four stairs and what is under it."""
    for x in range(c - 17, c + 18):
        for z in range(c - 17, c + 18):
            d = math.hypot(x - c, z - c)
            a = (math.degrees(math.atan2(z - c, x - c)) + 360) % 360
            if d > 15.5:
                continue
            k.set(x, 0, z, 'polished_deepslate' if d > 14.4 or int(d) % 5 == 0 else 'deepslate_tiles')
            near = min(abs(a % 45 - 22.5) * math.pi / 180 * d, 99)
            arch = min(abs(a - 45), abs(a - 225)) * math.pi / 180 * d < 2.2 and d > 14.2
            for y in (1, 2, 3):
                k.set(x, y, z, 'air' if d <= 14.4 or arch else 'polished_deepslate' if y == 1 or int(a / 360 * 48) % 4 == 0 else 'light_gray_concrete')
            tile = int((x - c) // 2 + (z - c) // 2) % 2
            k.set(x, 4, z, 'polished_deepslate' if d > 14.4 else 'waxed_exposed_cut_copper' if near < 0.8 and d > 7 or 9.4 < d <= 10.3 else 'smooth_stone' if tile else 'polished_diorite')
            for y in range(5, 32):
                k.set(x, y, z, 'air')
    # Pillars, cables and the drum in the middle.
    for i in range(16):
        a = math.radians(22.5 * i + 11.25)
        x, z = round(c + math.cos(a) * 11), round(c + math.sin(a) * 11)
        k.fill(x, 1, z, x, 3, z, 'polished_deepslate')
        if i % 2 == 0:
            k.set(x, 2, z, LAMP if i % 4 == 0 else DIM)
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        for r in range(6, 15):
            k.set(c + math.cos(a) * r, 3, c + math.sin(a) * r, 'ochre_froglight' if r in (8, 13) else 'waxed_weathered_cut_copper' if r % 4 else 'waxed_weathered_copper_grate')
    k.drum(c, 1, 3, c, 5.2, 'gray_concrete', piers=0).disc(c, 0, c, 5, 'polished_deepslate')
    k.air(c - 1, 1, c + 4, c + 1, 3, c + 6)
    for x in range(c - 4, c + 5):
        for z in range(c - 4, c + 5):
            if math.hypot(x - c, z - c) <= 4.3:
                k.set(x, 4, z, ash(x, 4, z) if math.hypot(x - c, z - c) > 1.5 else 'ochre_froglight')
    for x, z in ((c - 2, c - 1), (c + 2, c), (c - 1, c + 2), (c + 1, c - 3)):
        k.fill(x, 2, z, x, 3, z, 'iron_chain[axis=y]')
    k.loot(c, 1, c - 4, 'south', 'rebuild_floor').set(c - 2, 1, c - 3, 'barrel[facing=up]').set(c + 2, 1, c - 3, 'light_gray_wool').set(c + 3, 1, c - 2, 'light_gray_wool')
    for a in (0, 90, 180, 270):
        t = math.radians(a + 6)
        k.set(c + math.cos(t) * 7.6, 3, c + math.sin(t) * 7.6, DIM)
    for x, z, block in ((c - 9, c + 3, 'barrel[facing=up]'), (c - 9, c + 4, 'barrel[facing=east]'), (c + 8, c - 5, 'smithing_table'), (c + 9, c - 4, 'composter'), (c + 7, c + 8, 'blast_furnace[facing=west]')):
        k.set(x, 1, z, block)
    # The stairs.
    for i in range(5):
        for s in range(-3, 4):
            for dx, dz, way in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
                x, z = c + dx * (19 - i) + (s if dx == 0 else 0), c + dz * (19 - i) + (s if dz == 0 else 0)
                if abs(s) == 3:
                    k.fill(x, 0, z, x, min(4, i + 1), z, 'polished_deepslate')
                elif i < 4:
                    k.fill(x, 0, z, x, i, z, 'polished_deepslate').set(x, i + 1, z, 'polished_diorite_stairs[facing=%s]' % way)
                elif math.hypot(x - c, z - c) > 14.4:
                    k.set(x, 4, z, 'polished_deepslate')
    k.loot(c + 12, 5, c - 6, 'south', 'rebuild_floor', 'barrel')
    # Drifts of ash and the cracks round the middle.
    for x in range(c - 14, c + 15):
        for z in range(c - 14, c + 15):
            d = math.hypot(x - c, z - c)
            if d < 14 and k.empty(x, 5, z) and k.noise(x, z, 0.5, 3) + 0.4 * k.noise(x, z, 1.6, 4) > 0.62:
                k.set(x, 5, z, 'light_gray_carpet' if (x + z) % 3 else 'gray_carpet')
            if 4.3 < d < 9 and k.noise(x, z, 1.1, 8) > 0.45:
                k.set(x, 4, z, 'andesite' if d > 6 else 'dead_brain_coral_block')
    return k


def rebuild_coils(k, c):
    """Eight coils that lean in over the floor. Five are lit, one snapped and one lies across the floor."""
    def winding(i):
        def block(x, y, z):
            d = math.hypot(x - c, z - c)
            s = y + (18.5 - d) * 0.8 if y > 14 else y
            return 'polished_deepslate' if int(s) % 5 == 0 else 'waxed_exposed_cut_copper' if (int(s) + i) % 5 in (1, 2) else 'waxed_cut_copper'
        return block
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        ca, sa = math.cos(a), math.sin(a)
        at = [(18.6, 0, 2.4), (18.6, 3, 2.4), (18.6, 3.5, 1.7), (18.6, 11, 1.7), (18.3, 15, 1.5), (17.2, 19, 1.3), (15, 22.5, 1.2), (12.4, 25, 1.0), (9.8, 26.6, 0.9)]
        if i == 5:
            at = at[:5]
        if i == 1:
            at = at[:4]
        k.limb([(c + ca * r, y, c + sa * r, w) for r, y, w in at], winding(i))
        k.disc(round(c + ca * 18.6), 0, round(c + sa * 18.6), 2.9, 'polished_deepslate')
        if i not in (1, 5):
            k.ball(round(c + ca * 9.2), 27, round(c + sa * 9.2), 1.5, 'ochre_froglight' if i not in (3,) else 'smooth_stone')
        else:
            for n in range(5):
                k.soft(c + ca * 18.6 + (n % 3) - 1, (16 if i == 5 else 13) + (n % 2), c + sa * 18.6 + (n // 2) - 1, 'iron_bars')
    # The one that came down.
    k.limb([(37, 5.8, 33, 1.5), (33, 6, 30.5, 1.3), (29.5, 6, 29.5, 1.1)], winding(1)).ball(28, 6, 30, 1.4, 'smooth_stone')
    return k


def rebuild_figure(k, c):
    """Somebody eight times the size, from the waist up, with one hand on the floor and one in the air. The front is done, the back is open."""
    rows = {5: (4.6, 3.0), 6: (4.3, 2.9), 7: (4.2, 2.8), 8: (4.3, 2.9), 9: (4.6, 3.1), 10: (5.0, 3.3), 11: (5.5, 3.5), 12: (5.9, 3.6), 13: (6.2, 3.5), 14: (6.1, 3.2), 15: (4.6, 2.7), 16: (2.4, 2.1), 17: (1.9, 1.9)}
    for y, (w, d) in rows.items():
        for x in range(c - 8, c + 9):
            for z in range(c - 5, c + 6):
                e = math.hypot((x - c) / w, (z - c) / d)
                if e <= 1.03:
                    k.set(x, y, z, ash(x, y, z) if e > 0.68 or y < 6 else 'air')
    for x in range(c - 5, c + 6):
        for y in range(16, 26):
            for z in range(c - 5, c + 7):
                u, v, w = x - c, y - 20.6, z - c - 1
                wide = 3.1 if v > -1 else 3.1 + (v + 1) * 0.35
                if math.sqrt((u / wide) ** 2 + (v / 3.9) ** 2 + (w / 3.5) ** 2) <= 1.0 and v > -4:
                    k.set(x, y, z, ash(x, y, z))
    f = c + 4
    k.fill(c - 2, 22, f, c + 2, 22, f, 'light_gray_wool').fill(c - 1, 22, f + 1, c + 1, 22, f + 1, 'light_gray_wool')
    for x in (c - 2, c - 1, c + 1, c + 2):
        k.air(x, 21, f, x, 21, f + 1).set(x, 21, f - 1, 'gray_concrete')
    k.fill(c, 19, f + 1, c, 21, f + 1, 'light_gray_wool').set(c, 19, f + 1, 'dead_fire_coral_block').fill(c - 1, 18, f, c + 1, 18, f, 'tuff')
    for x in (c - 4, c + 4):
        k.fill(x, 19, c + 1, x, 21, c + 1, 'dead_fire_coral_block')
    # The arm that holds it up and the one that asks.
    k.limb([(c - 5.6, 13.4, c, 2.1), (c - 9, 9.4, c + 1, 1.7), (c - 8.4, 5.6, c + 4, 1.4)], ash).limb([(c - 8.4, 5, c + 4, 1.4), (c - 8.2, 5, c + 6, 1.2)], ash)
    for f in (-1.6, -0.5, 0.6, 1.7):
        k.limb([(c - 8.3 + f, 5, c + 6, 0.6), (c - 8.3 + f * 1.4, 5, c + 8.4 - abs(f) * 0.4, 0.55)], ash)
    k.limb([(c + 5.6, 13.6, c, 2.1), (c + 9, 17.6, c + 1, 1.7), (c + 7.4, 23.4, c + 2, 1.3)], ash)
    k.limb([(c + 7.4, 24, c + 2, 1.7), (c + 7.1, 25.6, c + 2, 1.7)], ash)
    for f, h in ((-1.8, 28.6), (-0.7, 30.2), (0.5, 30.4), (1.7, 29.2)):
        k.limb([(c + 7.1 + f * 0.8, 26, c + 2, 0.7), (c + 7.1 + f * 1.5, h, c + 2.4, 0.55)], ash)
    k.limb([(c + 5.6, 24.4, c + 2.4, 0.7), (c + 3.8, 26.6, c + 3, 0.6)], ash)
    # The open back: bones of copper and a light where the heart goes.
    for x in range(c - 7, c + 8):
        for y in range(6, 24):
            for z in range(c - 5, c):
                if k.empty(x, y, z):
                    continue
                open_ = k.noise(x, y, 0.42, 6) + 0.35 * k.noise(x * 2, y * 2, 0.9, 7)
                if open_ > -0.35 and abs(x - c) < 5.2 - max(0, y - 14) * 0.5:
                    k.air(x, y, z, x, y, z)
    for y in range(6, 18):
        k.set(c, y, c - 1, 'waxed_cut_copper' if y % 2 else 'waxed_exposed_cut_copper')
        if y in (8, 10, 12, 14):
            for s in (-1, 1):
                k.beam((c + s, y, c - 1), (c + 4 * s, y - 1, c), 'waxed_copper_grate')
    k.ball(c, 12, c + 1, 1.2, 'ochre_froglight')
    return k


def rebuild_gallery(k):
    """Seats for the people who came to watch, and the desk it was done from."""
    k.fill(13, 10, 1, 31, 10, 5, 'spruce_planks').fill(13, 10, 6, 31, 10, 6, 'polished_deepslate').fill(13, 10, 1, 13, 10, 6, 'polished_deepslate').fill(31, 10, 1, 31, 10, 6, 'polished_deepslate')
    k.air(13, 11, 0, 31, 14, 6)
    for x in (13, 19, 25, 31):
        k.fill(x, 1, 1, x, 15, 1, 'polished_deepslate').fill(x, 11, 6, x, 15, 6, 'polished_deepslate')
        k.beam((x, 9, 5), (x, 6, 1), 'polished_deepslate')
    k.fill(14, 11, 6, 30, 11, 6, 'light_gray_concrete').fill(14, 12, 6, 30, 13, 6, 'glass_pane').fill(13, 11, 1, 31, 12, 1, 'light_gray_concrete').fill(14, 13, 1, 30, 13, 1, 'glass_pane')
    for x in (19, 25):
        k.fill(x, 11, 6, x, 14, 6, 'polished_deepslate')
    k.fill(12, 15, 0, 32, 15, 7, 'waxed_exposed_cut_copper').fill(13, 16, 1, 31, 16, 6, 'waxed_exposed_cut_copper_slab[type=bottom]')
    k.fill(13, 11, 2, 13, 14, 5, 'light_gray_concrete').fill(13, 12, 3, 13, 13, 4, 'glass_pane')
    for x in range(14, 30):
        if x in (22, 23):
            continue
        k.set(x, 11, 2, 'red_wool_stairs[facing=north]' if x != 18 else 'air')
    for x, thing in ((20, 'polished_deepslate_stairs[facing=south,half=top]'), (21, 'polished_deepslate_stairs[facing=south,half=top]'), (22, 'polished_deepslate_stairs[facing=south,half=top]'), (23, 'polished_deepslate_stairs[facing=south,half=top]')):
        k.set(x, 11, 5, thing)
    k.set(20, 12, 5, 'lever[face=floor,facing=south,powered=true]').set(21, 12, 5, 'stone_button[face=floor,facing=south]').set(23, 12, 5, 'lantern').set(22, 11, 4, 'gray_wool_stairs[facing=north]')
    k.loot(29, 11, 5, 'west', 'rebuild_floor').set(14, 11, 5, 'barrel[facing=up]').set(28, 11, 5, 'lectern[facing=north]')
    k.air(31, 11, 3, 31, 13, 4).set(16, 15, 4, 'sea_lantern').set(28, 15, 4, 'sea_lantern').set(22, 15, 4, 'light_gray_stained_glass')
    k.flight(42, 1, 3, 'west', 10, 2, 'polished_deepslate_stairs', under=None)
    for x, h in ((40, 3), (36, 7), (33, 10)):
        k.fill(x, 1, 3, x, h - 1, 3, 'polished_deepslate').fill(x, 1, 4, x, h - 1, 4, 'polished_deepslate')
    k.fill(32, 10, 3, 32, 10, 4, 'polished_deepslate')
    for x in range(33, 43):
        k.set(x, 43 - x, 2, 'iron_bars').set(x, 44 - x, 2, 'iron_bars').set(x, 43 - x, 5, 'iron_bars').set(x, 44 - x, 5, 'iron_bars')
    return k


def rebuild_ground(k, c):
    """Ash and gravel round the drum, thickest where the wind leaves it."""
    def height(x, z):
        d = math.hypot(x - c, z - c)
        edge = min(x, z, 44 - x, 44 - z)
        near = 0.35 if d < 20.6 + 1.7 * k.noise(x, z, 0.45) else 0
        lane = 0.35 if min(abs(x - c), abs(z - c)) < 2.2 + 0.5 * k.noise(x, z, 0.8) else 0
        bank = 0
        for px, pz, r, h in ((5, 38, 6, 2.4), (39, 38, 6, 2.6), (4, 8, 5, 2.0), (39, 10, 4, 1.7), (8, 33, 4, 2.0), (35, 40, 4, 1.8)):
            bank = max(bank, h - math.hypot(x - px, z - pz) * h / r + 0.4 * k.noise(x, z, 0.6, 5))
        if lane:
            bank = 0
        return min(max(near, lane, bank), 0.45 + edge * 0.9)

    def soil(x, z):
        n = k.noise(x, z, 0.4, 21)
        return 'gravel' if n < -0.1 else 'dead_brain_coral_block' if n > 0.62 else 'andesite' if n > 0.3 else 'coarse_dirt' if math.hypot(x - c, z - c) > 19 else 'tuff'
    k.heap(height, under='tuff', soil=soil)
    return k


PLACES = {'fallen_ring_segment': fallen_ring_segment, 'closure_post': closure_post, 'survey_station': survey_station, 'containment_annex': containment_annex,
          'rebuild_floor': rebuild_floor}
