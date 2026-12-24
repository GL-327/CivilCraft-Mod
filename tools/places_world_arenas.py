"""The grounds of the three miscopies at the scale of landscape: the Levelling Ground, the Dry Harbour and the Sundial Court.

What each fight reads is in anchors and zones. The floors are as wide and as flat as the fights were made for, all the show stands round them.
"""

import math

from places_world import FACES, Works

LIT = {'lit': True}


# the Levelling Ground

GRID0, GRID1, MID = 11, 49, 30
# How high the four corners of the hill still are, by which side of the middle they lie on.
HILL = {(-1, -1): 14.4, (1, -1): 18.8, (1, 1): 12.6, (-1, 1): 10.4}
STRATA = {16: {'stone': 3, 'andesite': 2}, 18: {'packed_mud': 1}, 2: {'stone': 3, 'andesite': 2}, 4: {'packed_mud': 1}, 6: {'terracotta': 1}, 8: {'packed_mud': 3, 'mud_bricks': 1}, 10: {'coarse_dirt': 1}, 12: {'rooted_dirt': 1}, 14: {'coarse_dirt': 1}}


def hill(k, x, z):
    """The land that was left when the grid was cut out of it, in steps of two like the grid's own."""
    if GRID0 - 1 <= x <= GRID1 + 1 and GRID0 - 1 <= z <= GRID1 + 1:
        return 0
    best = 0
    for (sx, sz), h in HILL.items():
        # Away from the corner the hill runs out to the middle of a side, or down to the edge of the plot.
        a, b = (GRID0 - 2 - x if sx < 0 else x - GRID1 - 2), (GRID0 - 2 - z if sz < 0 else z - GRID1 - 2)
        d = math.hypot(a * 1.5 if a > 0 else a * 0.72, b * 1.5 if b > 0 else b * 0.72)
        best = max(best, h * (1 - d / 16.6) + 0.9 * k.noise(x, z, 0.5, 3))
    if min(abs(x - MID), abs(z - MID)) <= 3:
        return 0
    edge = min(x, z, 60 - x, 60 - z)
    return max(0, 2 * int(min(best, 0.8 + edge * 2.6) / 2 + 0.25))


def levelling_ground():
    """A grid of twenty five plots cut into a hill that is nothing but its own contour lines."""
    box = lambda x0, z0, x1, z1: (x0 + 10, 0, z0 + 10, x1 + 10, 12, z1 + 10)  # noqa: E731
    zones = {'grid': box(1, 1, 39, 39), 'north_west_quarter': box(1, 1, 15, 15), 'north_east_quarter': box(25, 1, 39, 15), 'south_west_quarter': box(1, 25, 15, 39),
             'south_east_quarter': box(25, 25, 39, 39), 'centre_cross_ns': box(17, 1, 23, 39), 'centre_cross_ew': box(1, 17, 39, 23)}
    k = Works('levelling_ground', (61, 34, 61),
              "LORE: a survey grid copied without the land it measured. The MFLUX tunnel kept the datum pillar's plinth, twenty five plots of turf and the paved gutters between them. Of the hill the "
              "plots belonged to it kept what was on the sheet: steps two blocks high with a white line round each, four numbers and the pins somebody had put in. The Benchmark stands on the centre "
              "plot and keeps levelling what it stands on. FIGHT: the Benchmark is a pillar that does not walk; it raises and sinks plots by two blocks and punishes anyone on the wrong height, so the "
              "fight is read from the pegs and the paving. It loses one quarter of the grid per phase. ROUTES: four gaps in the hill, one a side, seven wide, straight onto the gutters that run to the "
              "plinth. SCALE: 61 by 61, plots 7 by 7, gutters 1, pegs 3 high, the hill 10 to 18 high at its corners and nothing at the gaps, 10 clear blocks of air over every plot. Plots are built at "
              "level and flush with the gutters; the game raises and sinks them, so nothing stands in them but the plinth. Anchors use block coordinates: grid_origin is the block of the first plot's NW "
              "corner cell at y 0, plinth is the top block of the plinth at y 1 (pillar goes on the face above it).",
              boss={'spawn': [MID, 2, MID], 'radius': 1, 'min_headroom': 10}, anchors={'grid_origin': [GRID0, 0, GRID0], 'plot': 7, 'gutter': 1, 'plinth': [MID, 1, MID]}, rules={},
              zone_facts={n: LIT for n in zones})
    k.ways_in((MID, 1, 0), (MID, 1, 60), (0, 1, MID), (60, 1, MID))
    levelling_grid(k)
    levelling_hill(k)
    levelling_camp(k)
    levelling_pins(k)
    levelling_marks(k)
    for name, cells in zones.items():
        k.zone(name, *cells)
    return k


def levelling_grid(k):
    """The plots, the gutters with their lights, the pegs at the crossings and the sheet's own edge round it all."""
    for x in range(GRID0 - 1, GRID1 + 2):
        for z in range(GRID0 - 1, GRID1 + 2):
            i, j = (x - GRID0) % 8, (z - GRID0) % 8
            if x in (GRID0 - 1, GRID1 + 1) or z in (GRID0 - 1, GRID1 + 1):
                run = z if x in (GRID0 - 1, GRID1 + 1) else x
                block = 'black_concrete' if (run - GRID0 + 1) // 4 % 2 else 'white_concrete'
            elif i == 7 or j == 7:
                lamp = i == 3 and j == 7 or j == 3 and i == 7
                block = 'glowstone' if lamp else {'stone_bricks': 6, 'smooth_stone': 3, 'cracked_stone_bricks': 1}
            else:
                worn = max(abs(i - 3), abs(j - 3)) == 3 and k.rng.random() < 0.35 or k.noise(x, z, 0.45, 5) > 0.8
                block = 'coarse_dirt' if worn else 'grass_block'
            k.set(x, 0, z, block)
            k.air(x, 1, z, x, 14, z)
    for x in range(GRID0 + 7, GRID1, 8):
        for z in range(GRID0 + 7, GRID1, 8):
            k.fill(x, 1, z, x, 2, z, 'stripped_spruce_log[axis=y]').set(x, 3, z, 'orange_concrete')
    k.fill(MID - 1, 1, MID - 1, MID + 1, 1, MID + 1, 'stone_bricks').set(MID, 1, MID, 'chiseled_stone_bricks')
    return k


def levelling_hill(k):
    """The hill, step by step. Where the grid was cut out of it the layers show."""
    for x in range(61):
        for z in range(61):
            h = hill(k, x, z)
            if not h:
                continue
            for y in range(h + 1):
                if y == h:
                    block = 'grass_block'
                elif y % 2:
                    block = 'white_concrete' if y % 4 == 3 else 'smooth_quartz'
                else:
                    block = k.pick((x // 2, y, z // 2), STRATA[y]) if y else 'stone'
                k.set(x, y, z, block)
    # A way in on every side, paved as far as the sheet went.
    for t in range(10):
        for w in range(-3, 4):
            if abs(w) < 3 and k.rng.random() < 0.55 + t * 0.06 or abs(w) == 3 and k.rng.random() < 0.3:
                for x, z in ((MID + w, t), (MID + w, 60 - t), (t, MID + w), (60 - t, MID + w)):
                    if k.rng.random() < 0.9:
                        k.set(x, 0, z, {'stone_bricks': 5, 'smooth_stone': 3, 'cracked_stone_bricks': 2, 'gravel': 1})
    return k


def levelling_camp(k):
    """The surveyors' camp in a bay of the hill by the south way in. They are the right size, which shows how big everything else is."""
    for x in range(34, 47):
        for z in range(52, 61):
            if (x - 40) ** 2 / 49 + (z - 57) ** 2 / 28 < 1.05:
                k.air(x, 1, z, x, 20, z).unset(x, 0, z, x, 0, z)
                if k.noise(x, z, 0.7, 6) > -0.2:
                    k.set(x, 0, z, {'coarse_dirt': 4, 'packed_mud': 2, 'gravel': 1})
    # The tent, open to the path.
    for x in range(40, 45):
        for dz in range(-3, 4):
            k.set(x, 4 - abs(dz), 56 + dz, 'orange_wool' if dz == 0 or x == 40 and abs(dz) < 3 else 'white_wool')
            if x == 44:
                k.fill(x, 1, 56 + dz, x, 4 - abs(dz), 56 + dz, 'white_wool')
    for dz in range(-3, 4):
        for x in range(40, 45):
            k.soft(x, 0, 56 + dz, 'coarse_dirt')
    k.bed(42, 1, 54, 'east', 'orange').set(43, 1, 57, 'cartography_table').set(43, 1, 58, 'barrel[facing=up]').set(43, 2, 56, 'lantern').set(43, 1, 56, 'barrel[facing=west]')
    # A table with nobody at it, a cold fire and the instrument, still set up on the great staff.
    k.set(37, 1, 55, 'spruce_fence').set(37, 2, 55, 'spruce_pressure_plate').set(36, 1, 55, 'spruce_stairs[facing=west]').set(38, 1, 57, 'campfire[lit=false]').set(37, 1, 58, 'stripped_spruce_log[axis=x]').set(38, 1, 59, 'stripped_spruce_log[axis=x]')
    for x, z in ((35, 57), (35, 59), (34, 58), (36, 58)):
        k.soft(x, 0, z, 'coarse_dirt')
    k.set(35, 0, 58, 'coarse_dirt').set(35, 1, 58, 'spruce_fence').set(35, 2, 58, 'spruce_fence').set(35, 3, 58, 'observer[facing=east]').set(35, 4, 58, 'lever[face=floor,facing=east]')
    for i, (x, z) in enumerate(((46, 58), (46, 59), (45, 60))):
        if k.empty(x, 1, z):
            k.set(x, 0, z, 'coarse_dirt').fill(x, 1, z, x, 2 + i % 2, z, 'red_concrete').set(x, 2 + i % 2, z, 'white_concrete')
    return k


def rod(k, x, y, z, h, flag=None, lean=(0, 0)):
    """A ranging rod, red and white by the metre, with a flag when somebody wanted it seen."""
    for j in range(h):
        k.set(x + lean[0] * j, y + j, z + lean[1] * j, 'red_concrete' if j // 2 % 2 else 'white_concrete')
    if flag:
        px, pz = round(x + lean[0] * h), round(z + lean[1] * h)
        k.fill(px + 1, y + h - 2, pz, px + 3, y + h - 1, pz, flag).set(px + 4, y + h - 1, pz, flag)
    return k


def map_pin(k, x, y, z, r, block, shine, needle):
    """A pin out of somebody's map, at the scale of the map."""
    for j in range(needle + 1):
        k.set(x, y + j, z, 'light_gray_concrete' if j > 1 else 'smooth_stone')
    k.ball(x, y + needle + r, z, r, block)
    k.disc(x, y + needle, z, 1.4, 'light_gray_concrete')
    for dx, dy, dz in ((-1, 1, -1), (-1, 2, -1), (0, 2, -1), (-1, 2, 0)):
        n = math.sqrt(dx * dx + dy * dy + dz * dz)
        k.set(x + dx / n * r, y + needle + r + dy / n * r, z + dz / n * r, shine)
    return k


def levelling_pins(k):
    """What stands on the four corners: two pins with a red thread between them, the beacon and the great staff."""
    def top(x, z):
        return next(y for y in range(32, -1, -1) if not k.empty(x, y, z)) + 1
    a, b = top(6, 7) + 6, top(6, 53) + 5
    for z in range(7, 54):
        t = (z - 7) / 46
        k.set(6, a + (b - a) * t - math.sin(t * math.pi) * 3.4, z, 'red_wool')
    # The label on the thread. Whoever tied it on has not written on it yet.
    k.fill(6, 7, 28, 6, 9, 32, 'white_concrete').set(6, 10, 30, 'red_wool').set(6, 11, 30, 'red_wool').fill(6, 8, 29, 6, 8, 31, 'light_gray_concrete')
    map_pin(k, 6, top(6, 7), 7, 3.6, 'red_concrete', 'white_concrete', 7)
    map_pin(k, 6, top(6, 53), 53, 2.7, 'blue_concrete', 'light_blue_concrete', 6)
    # A spare one that was put down for a minute.
    k.fill(8, 5, 57, 14, 5, 57, 'light_gray_concrete').disc(15, 5, 57, 0, 'light_gray_concrete').ball(17, 6.4, 57, 1.9, 'yellow_concrete').set(16, 8, 58, 'white_concrete')
    # The beacon on the highest corner: four legs, two black vanes and a lamp.
    cx, cz, y = 54, 6, top(54, 6)
    for sx in (-1, 1):
        for sz in (-1, 1):
            foot = top(cx + sx * 3, cz + sz * 3)
            k.beam((cx + sx * 3, foot, cz + sz * 3), (cx, y + 9, cz), 'stripped_spruce_log[axis=y]')
    for j, r in ((2, 2), (5, 1)):
        k.ring(cx - r, y + j, cz - r, cx + r, y + j, cz + r, 'spruce_fence')
    k.fill(cx, y + 9, cz, cx, 32, cz, 'stripped_spruce_log[axis=y]')
    k.fill(cx - 2, 28, cz, cx + 2, 31, cz, 'black_concrete').fill(cx, 28, cz - 2, cx, 31, cz + 2, 'black_concrete').set(cx, 32, cz, 'lantern')
    # The staff. Each E on it is a fifth of a metre of somebody's.
    x0, z0 = 52, 55
    foot = min(top(x, z0) for x in range(x0, x0 + 5))
    for y in range(foot, min(34, foot + 20)):
        j = (y - foot) % 10
        dark = 'red_concrete' if (y - foot) // 10 % 2 else 'black_concrete'
        for i in range(5):
            u = i if j < 5 else 4 - i
            k.set(x0 + i, y, z0, dark if j % 5 in (0, 2, 4) and u < 3 or u == 0 and j % 5 != 0 or j % 5 == 0 and u < 3 else 'white_concrete')
    for i in (-1, 5):
        k.fill(x0 + i, foot, z0, x0 + i, foot + 3, z0, 'stripped_spruce_log[axis=y]')
    return k


def levelling_marks(k):
    """The numbers of the quarters on the cut faces, rods at the corners of the sheet and trees no bigger than the map had them."""
    for text, x, z in (('1', 14, 14), ('2', 44, 14), ('3', 44, 46), ('4', 14, 46)):
        north, west = z < MID, x < MID
        for row, bits in enumerate(FACES[text]):
            for col, bit in enumerate(bits):
                for px, pz in ((x - 1 + (col if north else 2 - col), 9 if north else 51), (9 if west else 51, z - 1 + (2 - col if west else col))):
                    if bit == '1' and not k.empty(px, 7 - row, pz):
                        k.set(px, 7 - row, pz, 'black_concrete')
    for x, z, h, flag in ((10, 10, 9, 'orange_wool'), (50, 10, 9, None), (10, 50, 9, None), (50, 50, 9, 'orange_wool')):
        rod(k, x, 1, z, h, flag)
    grown = []
    for _ in range(400):
        x, z = k.rng.randint(2, 58), k.rng.randint(2, 58)
        h = hill(k, x, z)
        if h < 2 or len(grown) > 15 or any(math.hypot(x - a, z - b) < 5 for a, b in grown + [(6, 7), (6, 53), (54, 6), (54, 55)]) or not k.empty(x, h + 1, z):
            continue
        grown.append((x, z))
        n = k.rng.randint(1, 2)
        k.fill(x, h + 1, z, x, h + n + 1, z, 'stripped_oak_wood[axis=y]').ball(x, h + n + 2.6, z, k.rng.choice((1.2, 1.6)), 'oak_leaves[persistent=true]')
    return k


# the Dry Harbour

QUAY = {'stone_bricks': 6, 'andesite': 3, 'cobblestone': 1, 'cracked_stone_bricks': 1}
WET = {'mossy_stone_bricks': 4, 'mossy_cobblestone': 3, 'stone_bricks': 1, 'dark_prismarine': 1}
FLAGS = {'stone_bricks': 4, 'andesite': 3, 'polished_andesite': 2, 'smooth_stone': 1}
TOWER = {'stone_bricks': 6, 'andesite': 2, 'polished_andesite': 1}
BOLLARDS = ((5, 7, 10), (5, 7, 24), (7, 7, 5), (7, 7, 31), (15, 7, 5), (15, 7, 31), (29, 7, 5), (29, 7, 31), (37, 7, 5), (37, 7, 31), (39, 7, 10), (39, 7, 24),
            (10, 4, 10), (17, 4, 10), (32, 4, 10), (36, 4, 10), (9, 4, 14), (9, 4, 22), (35, 4, 14), (35, 4, 22), (14, 4, 27), (36, 4, 27),
            (24, 1, 12), (31, 1, 13), (13, 1, 23), (21, 1, 24), (32, 1, 19), (13, 1, 17))


def terrace(x, z):
    """The top block of the harbour at a place inside its walls: quay, shelf or floor."""
    if x < 7 or x > 37 or z < 7 or z > 29:
        return 6
    return 0 if 12 <= x <= 32 and 12 <= z <= 24 else 3


def dry_harbour():
    """A harbour with its town front, its clock and its crane, raised over the land by the height of a tide that is not there. The basin keeps the cells the fight knows."""
    zones = {'quay': (1, 7, 1, 43, 8, 35), 'shelf': (7, 4, 7, 37, 12, 29), 'floor': (12, 1, 12, 32, 12, 24)}
    k = Works('dry_harbour', (51, 40, 45),
              "LORE: a tidal harbour copied without its sea. The MFLUX tunnel kept the cut basin, its quay, the houses along it, the crane and the boats, and none of the water, so Highwater came through "
              "with a tide that still tries to come in. The boat on the outer wall hangs where it was tied. FIGHT: Highwater is fought one terrace lower each phase (quay, shelf, floor) while the game "
              "fills the basin to four marks; players moor it at the bollards and climb the steps when the spring tide comes. The poles in the corners show the marks. ROUTES: two stairs three wide up "
              "through the north wall lead onto the quay, a third comes up under the clock tower in the south and a fourth under the crane in the east; four stairs 3 wide go quay to shelf (north, "
              "south, west, east) and four go shelf to floor at different places so nobody climbs out where they came down. SCALE: 51 by 45, the harbour itself 45 by 37 in the north west of it at the "
              "cells the fight reads, quay 6 wide (top y 6), shelf 5 wide (top y 3), floor 21 by 13 (top y 0), hulls 9 long, bollards 2 high, 12 blocks of air over the floor and the boat on the crane "
              "over that. No water in the spec.",
              boss={'spawn': [22, 1, 18], 'radius': 2, 'min_headroom': 10},
              anchors={'basin': [1, 1, 43, 35], 'floor_y': 0, 'shelf_y': 3, 'quay_y': 6, 'bollards': [[x, y, z, {7: 'quay', 4: 'shelf', 1: 'floor'}[y]] for x, y, z in BOLLARDS], 'sump': [22, 0, 18]},
              rules={}, zone_facts={n: LIT for n in zones})
    k.ways_in((12, 1, 0), (32, 1, 0), (22, 1, 44), (50, 1, 18))
    harbour_rock(k)
    harbour_walls(k)
    harbour_houses(k)
    harbour_clock(k)
    harbour_crane(k)
    harbour_steps(k)
    harbour_boats(k)
    harbour_things(k)
    harbour_ground(k)
    for name, cells in zones.items():
        k.zone(name, *cells)
    return k


def harbour_rock(k):
    """The three terraces, green up to where the water used to come."""
    for x in range(45):
        for z in range(37):
            top = terrace(x, z)
            for y in range(top + 1):
                k.set(x, y, z, k.pick((x, y, z), WET if 0 < y <= 2 or top == 6 and y in (4, 5) and 5 < x < 39 and 5 < z < 31 else QUAY))
            if top == 0:
                n = k.noise(x + 0.4 * z, z, 0.7, 2)
                k.set(x, 0, z, 'brown_terracotta' if n > 0.55 else 'clay' if n < -0.5 else k.pick((x, z), {'packed_mud': 6, 'dried_kelp_block': 1}))
            else:
                rim = x in (6, 38) and 6 <= z <= 30 or z in (6, 30) and 6 <= x <= 38 if top == 6 else x in (11, 33) and 11 <= z <= 25 or z in (11, 25) and 11 <= x <= 33
                track = top == 6 and (x in (3, 41) and 3 <= z <= 33 or z in (3, 33) and 3 <= x <= 41)
                k.set(x, top, z, 'smooth_stone' if rim else 'polished_deepslate' if track else k.pick((x // 2, z // 2, x % 2 * (z // 2 % 2)), FLAGS) if top == 6
                      else k.pick((x, z), {'andesite': 3, 'mossy_stone_bricks': 2, 'stone_bricks': 2, 'mossy_cobblestone': 1}))
    k.disc(22, 0, 18, 1, 'waxed_weathered_copper_grate').set(22, 0, 18, 'waxed_weathered_chiseled_copper')
    # Poles that show how high the water stands, one in every corner of the shelf and the floor.
    for x, z, y0 in ((7, 7, 4), (37, 7, 4), (7, 29, 4), (37, 29, 4), (12, 12, 1), (32, 12, 1), (12, 24, 1), (32, 24, 1)):
        for j, block in enumerate(('black_concrete', 'white_concrete', 'red_concrete') + (('white_concrete', 'black_concrete') if y0 == 4 else ()) + ('lantern',)):
            k.set(x, y0 + j, z, block)
    return k


def harbour_walls(k):
    """The sea wall from the land: piers with a low arch and a sunk field between them, a green foot, a parapet and lamps."""
    gates = (11, 12, 13, 31, 32, 33)
    sides = [('north', [(x, 0) for x in range(45)], (0, 5, 10, 14, 18, 22, 26, 30, 34, 39, 44)), ('west', [(0, z) for z in range(36)], (0, 6, 12, 18, 24, 30, 35)),
             ('east', [(44, z) for z in range(36)], (0, 7, 29, 35))]
    for side, cells, piers in sides:
        for i, (x, z) in enumerate(cells):
            if side == 'north' and x in gates or side == 'east' and 7 < z < 29:
                continue
            k.set(x, 7, z, 'stone_bricks')
            if i in piers:
                for y in range(7):
                    k.set(x, y, z, 'polished_andesite' if y == 5 else k.pick((x, y, z), WET if y < 3 else {'stone_bricks': 5, 'polished_andesite': 2}))
                k.set(x, 6, z, 'smooth_stone').set(x, 8, z, 'chiseled_stone_bricks').set(x, 9, z, 'lantern' if i % 4 != 1 else 'stone_brick_slab[type=bottom]')
                continue
            k.unset(x, 0, z, x, 0, z)
            k.air(x, 1, z, x, 5, z)
            low, high = ('west', 'east') if side == 'north' else ('north', 'south')
            k.set(x, 5, z, 'stone_brick_stairs[facing=%s,half=top]' % low if i - 1 in piers else 'stone_brick_stairs[facing=%s,half=top]' % high if i + 1 in piers else 'stone_brick_slab[type=top]')
            k.set(x, 6, z, 'smooth_stone').set(x, 8, z, 'smooth_stone_slab[type=bottom]')
    # Two gates to the north. Red for one and green for the other, as if somebody had to be steered in.
    for x0, light in ((11, 'red_stained_glass'), (31, 'green_stained_glass')):
        for x in (x0 - 1, x0 + 3):
            k.fill(x, 0, 0, x, 6, 0, 'stone_bricks').fill(x, 7, 0, x, 9, 0, 'polished_andesite').set(x, 10, 0, 'waxed_copper_bulb[lit=true]').set(x, 11, 0, light).set(x, 12, 0, 'smooth_stone_slab[type=bottom]')
    # The corner that nobody can stand in, with a lamp.
    k.fill(1, 7, 1, 1, 9, 1, 'stone_bricks').set(1, 10, 1, 'lantern')
    return k


def harbour_steps(k):
    """Four stairs from the quay to the shelf, four from there to the floor and four up from the land."""
    for i in range(3):
        for w in (-1, 0, 1):
            for x, y, z, way in ((22 + w, 6 - i, 6 + i, 'north'), (22 + w, 6 - i, 30 - i, 'south'), (6 + i, 6 - i, 17 + w, 'west'), (38 - i, 6 - i, 17 + w, 'east'),
                                 (27 + w, 3 - i, 11 + i, 'north'), (18 + w, 3 - i, 25 - i, 'south'), (33 - i, 3 - i, 16 + w, 'east'), (11 + i, 3 - i, 20 + w, 'west')):
                k.set(x, y, z, 'stone_brick_stairs[facing=%s]' % way)
                for j in range(1, y):
                    k.set(x, j, z, k.pick((x, j, z), WET))
    for x0 in (11, 31):
        k.fill(x0, 0, 0, x0 + 2, 0, 0, FLAGS).air(x0, 1, 0, x0 + 2, 9, 0)
        for i in range(5):
            k.fill(x0, 1 + i, 1 + i, x0 + 2, 1 + i, 1 + i, 'stone_brick_stairs[facing=south]').air(x0, 2 + i, 1 + i, x0 + 2, 6, 1 + i)
            k.set(x0 - 1, 6, 1 + i, 'smooth_stone').set(x0 + 3, 6, 1 + i, 'smooth_stone')
    # Under the clock.
    k.fill(21, 0, 44, 23, 0, 44, FLAGS).air(21, 1, 43, 23, 4, 44)
    for i in range(6):
        k.fill(21, 1 + i, 43 - i, 23, 1 + i, 43 - i, 'stone_brick_stairs[facing=north]').air(21, 2 + i, 43 - i, 23, 6 if i else 4, 43 - i)
    # Under the crane.
    k.fill(50, 0, 16, 50, 0, 20, FLAGS)
    for i in range(5):
        x = 49 - i
        k.fill(x, 0, 15, x, 7, 21, 'air').fill(x, 0, 15, x, i, 21, QUAY).fill(x, 1 + i, 16, x, 1 + i, 20, 'stone_brick_stairs[facing=west]')
        for z in (15, 21):
            k.fill(x, 0, z, x, i + 1, z, 'stone_bricks').set(x, i + 2, z, 'smooth_stone_slab[type=bottom]')
    return k


def front(k, x0, w, storeys, wall, trim, roof, lit, shape='steps', door=1, hoist=False, leaf='warped_planks'):
    """One narrow house of the harbour front with its gable to the quay. Nobody has the key, so there is nothing behind the glass but light."""
    x1, z0, z1, y0 = x0 + w - 1, 36, 43, 7
    eaves, mid = y0 + storeys * 4, (x0 + x1) / 2
    m0, m1 = math.floor(mid), math.ceil(mid)

    def paint(x, y, z):
        return k.pick((x, y, z), wall) if isinstance(wall, dict) else wall

    def pane(x, y, z, n, h, d, on):
        k.fill(x, y, z, x + n - 1, y + h - 1, z, 'glass_pane').fill(x, y, z + d, x + n - 1, y + h - 1, z + d, 'ochre_froglight' if on else 'black_concrete')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y0, eaves + 1):
                k.set(x, y, z, paint(x, y, z) if x in (x0, x1) or z in (z0, z1) else 'stone')
    # The gable, stepped or with a neck, and the roof behind it.
    top = eaves + w // 2 + 2
    for y in range(eaves, top + 1):
        r = w / 2 - (y - eaves)
        half = w / 2 - (y - eaves) // 2 * 2 + 0.6 if shape == 'steps' else (w / 2 if y < eaves + 1 else max(1.2, w / 2 - 1.6 if y < eaves + 3 else w / 2 - (y - eaves) * 0.8))
        for x in range(x0, x1 + 1):
            d = abs(x - mid)
            for z in range(z0 + 1, z1 + 1):
                if d < r:
                    k.set(x, y + 1, z, '%s_stairs[facing=%s]' % (roof, 'east' if x < mid else 'west') if d >= r - 1.05 else paint(x, y, z) if z == z1 else 'stone')
            if d <= half:
                k.set(x, y + 1, z0, paint(x, y, z0))
                if d > half - 1 or shape != 'steps' and y == top:
                    k.set(x, y + 2, z0, trim.replace('_planks', '') + '_slab[type=bottom]')
    bays, wide = {5: ((1,), 3), 7: ((1, 4), 2), 8: ((1, 5), 2), 9: ((1, 6), 2)}[w]
    for s in range(1, storeys + 1):
        y = y0 + s * 4
        k.fill(x0, y, z0, x1, y, z0, trim)
        if s == storeys:
            break
        for i, bx in enumerate(bays):
            pane(x0 + bx, y + 1, z0, wide, 2, 1, (i + s * 2 + x0) % 5 in lit)
            k.fill(x0 + bx, y, z0 - 1, x0 + bx + wide - 1, y, z0 - 1, 'spruce_slab[type=top]')
            if k.rng.random() < 0.3:
                k.set(x0 + bx + k.rng.randint(0, wide - 1), y + 1, z0 - 1, 'potted_dead_bush')
        if hoist and w == 9:
            k.fill(x0 + 3, y + 1, z0, x0 + 5, y + 2, z0, leaf).fill(x0 + 3, y, z0 - 1, x0 + 5, y, z0 - 1, 'spruce_slab[type=top]')
    pane(m0, eaves + 2, z0, m1 - m0 + 1, 2, 1, 0 in lit)
    # The street door and the shop, or a door for carts.
    if hoist and w == 9:
        k.fill(x0 + 2, 7, z0, x0 + 6, 10, z0, trim).fill(x0 + 3, 7, z0, x0 + 5, 9, z0, leaf)
        door = 1
    else:
        a, b = (x0 + 1, x0 + door - 2) if door > w // 2 else (x0 + door + 2, x1 - 1)
        k.fill(a, 7, z0, b, 7, z0, trim)
        pane(a, 8, z0, b - a + 1, 2, 1, 1 in lit)
    dx = x0 + door
    if not (hoist and w == 9):
        k.set(dx, 7, z0, 'dark_oak_door[facing=south,half=lower]').set(dx, 8, z0, 'dark_oak_door[facing=south,half=upper]').set(dx, 9, z0, trim).fill(dx, 7, z0 + 1, dx, 8, z0 + 1, 'black_concrete')
        k.set(dx, 10, z0 - 1, 'stripped_spruce_log[axis=z]').set(dx, 9, z0 - 1, 'lantern[hanging=true]')
    if hoist:
        hy = eaves + 4
        k.fill(m0, hy, z0 - 2, m0, hy, z0, 'stripped_dark_oak_log[axis=z]').fill(m0, hy - 3, z0 - 2, m0, hy - 1, z0 - 2, 'iron_chain[axis=y]').set(m0, hy - 4, z0 - 2, 'barrel[facing=up]')
    # The back has the stack, smaller windows and a cellar door on the ground.
    for s in range(storeys):
        y = y0 + s * 4
        for i, bx in enumerate(bays):
            n = min(wide, 2)
            pane(x0 + bx, y + 1, z1, n, 2, -1, (i + s + x0) % 4 == 0)
            k.fill(x0 + bx, y, z1 + 1, x0 + bx + n - 1, y, z1 + 1, 'spruce_slab[type=top]')
    if w > 5:
        sx = m0
        k.fill(sx, 9, z1 + 1, sx, top + 1, z1 + 1, 'bricks').set(sx, 8, z1 + 1, 'brick_stairs[facing=north,half=top]').set(sx, top + 2, z1 + 1, 'brick_wall').set(sx, top + 3, z1 + 1, 'flower_pot')
    c = m0
    k.fill(c - 2, 1, z1, c + 2, 4, z1, 'polished_andesite').air(c - 1, 1, z1, c + 1, 3, z1).fill(c - 1, 1, z1 - 1, c + 1, 3, z1 - 1, 'spruce_planks').fill(c, 1, z1 - 1, c, 3, z1 - 1, 'dark_oak_planks')
    return k


def harbour_houses(k):
    """Five fronts in a row on the south quay, two and three of them, with the tower between them and their cellars behind them on the ground."""
    for x in range(51):
        for z in range(36, 44):
            for y in range(7):
                k.set(x, y, z, 'stone' if 0 < x < 50 and z < 43 and y < 6 and (z > 36 or x < 44) else 'smooth_stone' if y == 6 else
                      k.pick((x, z), {'diorite': 2, 'mossy_stone_bricks': 2}) if y == 3 else k.pick((x, y, z), WET if y < 3 else QUAY))
    front(k, 0, 7, 3, {'bricks': 9, 'granite': 1}, 'smooth_quartz', 'deepslate_tile', (0, 1), door=1, hoist=True)
    front(k, 7, 5, 4, 'white_concrete', 'dark_oak_planks', 'brick', (1, 3), shape='neck', door=1)
    front(k, 12, 7, 2, 'yellow_terracotta', 'smooth_quartz', 'brick', (1, 2, 4), door=5)
    front(k, 26, 7, 3, {'cyan_terracotta': 1}, 'smooth_quartz', 'deepslate_tile', (1, 3), shape='neck', door=1)
    front(k, 33, 9, 3, {'bricks': 9, 'granite': 1}, 'smooth_quartz', 'deepslate_tile', (0, 2), hoist=True)
    front(k, 42, 9, 2, {'mud_bricks': 1}, 'smooth_quartz', 'brick', (1, 4), door=1)
    # The two ends of the row.
    for x, d in ((0, 1), (50, -1)):
        for s in range(3 if x == 0 else 2):
            for z in (38, 41):
                y = 7 + 4 * s
                k.fill(x, y + 1, z, x, y + 2, z, 'glass_pane').fill(x + d, y + 1, z, x + d, y + 2, z, 'ochre_froglight' if (s + z) % 3 == 0 else 'black_concrete')
                k.set(x, y, z, 'smooth_quartz')
    # Buttresses where one house ends and the next begins, and the cellar stairs that lead to nothing now.
    for x in (0, 7, 12, 18, 26, 33, 42, 50):
        k.fill(x, 0, 44, x, 3, 44, QUAY).set(x, 4, 44, 'stone_brick_stairs[facing=north]')
    return k


def harbour_clock(k):
    """The gate tower in the middle of the town front. The way in from the land comes up through its foot, and its clock has one hand and two hours, in and out."""
    x0, x1, z0, z1 = 19, 25, 36, 43
    for y in range(7, 27):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                skin = x in (x0, x1) or z in (z0, z1)
                corner = x in (x0, x1) and z in (z0, z1)
                k.set(x, y, z, 'air' if not skin and y < 13 else 'stone' if not skin else 'smooth_quartz' if corner else 'smooth_stone' if y in (12, 17) else k.pick((x, y, z), TOWER))
    # The hall at its foot, open to the quay, with the well of the stair in its floor.
    k.air(20, 7, z0, 24, 10, z0).fill(20, 11, z0, 24, 11, z0, 'stone_bricks').set(20, 11, z0, 'stone_brick_stairs[facing=west,half=top]').set(24, 11, z0, 'stone_brick_stairs[facing=east,half=top]')
    k.air(21, 11, z0, 23, 11, z0).set(22, 12, z0 - 1, 'smooth_quartz').set(22, 12, z0, 'smooth_quartz')
    for x in (20, 24):
        k.fill(x, 7, 38, x, 7, 42, 'stone_brick_wall')
    k.fill(21, 8, z1, 23, 11, z1, 'glass_pane').fill(21, 7, z1, 23, 7, z1, 'smooth_quartz')
    for z in (38, 41):
        k.set(22, 12, z, 'iron_chain[axis=y]').set(22, 11, z, 'lantern[hanging=true]')
    k.air(22, 12, 38, 22, 12, 38).set(22, 12, 38, 'iron_chain[axis=y]')
    # The gate on the land side, its grating stuck halfway.
    for x in (20, 24):
        k.fill(x, 0, 44, x, 5, 44, 'polished_andesite').set(x, 6, 44, 'chiseled_stone_bricks').set(x, 7, 44, 'lantern')
    k.set(21, 5, 44, 'stone_brick_stairs[facing=west,half=top]').set(23, 5, 44, 'stone_brick_stairs[facing=east,half=top]').set(22, 5, 44, 'stone_brick_slab[type=top]').fill(21, 6, 44, 23, 6, 44, 'smooth_stone')
    # Three narrow lights, then the face, to the harbour and to the land.
    for z, d in ((z0, 1), (z1, -1)):
        for x in (20, 22, 24):
            k.fill(x, 14, z, x, 15, z, 'glass_pane').fill(x, 14, z + d, x, 15, z + d, 'ochre_froglight').set(x, 13, z, 'smooth_quartz').set(x, 16, z, 'smooth_quartz')
    for z, sign in ((z0 - 1, -1), (z1 + 1, 1)):
        for x in range(17, 28):
            for y in range(17, 28):
                d = math.hypot(x - 22, y - 22)
                if d <= 4.5:
                    hand = abs((x - 22) * sign - (y - 22) * 0.5) < 0.8 and -1.6 < y - 22 < 3.6
                    k.set(x, y, z, 'black_concrete' if hand or d > 3.55 and x == 22 else 'waxed_exposed_cut_copper' if d > 3.55 else 'white_concrete' if y >= 22 else 'light_blue_concrete')
    # The belfry and its green cap.
    k.fill(18, 27, 35, 26, 27, 44, 'smooth_stone').fill(19, 28, 36, 25, 31, 43, 'air')
    for x in (19, 22, 25):
        for z in (36, 43):
            k.fill(x, 28, z, x, 31, z, 'smooth_quartz')
    for z in (39, 40):
        for x in (19, 25):
            k.fill(x, 28, z, x, 31, z, 'smooth_quartz')
    k.fill(18, 32, 35, 26, 32, 44, 'smooth_stone').set(22, 31, 40, 'bell[attachment=ceiling,facing=north]').set(22, 31, 39, 'iron_chain[axis=y]').set(22, 30, 39, 'lantern[hanging=true]')
    k.hip(18, 35, 26, 44, 33, 'waxed_weathered_cut_copper_stairs', over=0)
    k.fill(22, 38, 39, 22, 39, 39, 'waxed_weathered_lightning_rod[facing=up]')
    return k


def harbour_crane(k):
    """The crane on the east side: two brick towers and a great wooden house between them that leans out over the quay with a boat on its hook."""
    for cz in (11, 25):
        for y in range(17):
            k.disc(47, y, cz, 3.4, 'smooth_stone' if y in (6, 12) else WET if y < 3 else QUAY if y < 6 else {'bricks': 9, 'granite': 1})
        k.spire(47, cz, 17, 4.2, 6, 'bricks', tip='lightning_rod')
        for y in (9, 14):
            for dx, dz in ((-3, 0), (0, -3 if cz == 11 else 3), (3, 0)):
                k.fill(47 + dx, y, cz + dz, 47 + dx, y + 1, cz + dz, 'black_stained_glass')
    for z in range(14, 23):
        for y in range(7):
            k.set(44, y, z, 'smooth_stone' if y == 6 else k.pick((44, y, z), WET if y < 3 else QUAY))
    # The way through at the foot, then the wooden floors, each a step further out.

    def lean(y):
        return 44 if y < 14 else 42 if y < 18 else 39 if y < 22 else 36
    k.air(44, 7, 15, 49, 11, 21)
    for y in range(12, 27):
        x0 = lean(y)
        for x in range(x0, 50):
            for z in range(14, 23):
                skin = x in (x0, 49) or z in (14, 22)
                level = y in (12, 14, 18, 22)
                post = skin and ((x - x0) % 4 == 0 and z in (14, 22) or z in (14, 18, 22) and x in (x0, 49))
                k.set(x, y, z, 'stripped_dark_oak_wood[axis=y]' if post else 'dark_oak_planks' if not skin else 'stripped_dark_oak_wood[axis=x]' if level else 'dark_oak_planks' if (y + z) % 5 else 'spruce_planks')
    for y, x0, x1 in ((13, 42, 43), (17, 39, 41), (21, 36, 38)):
        for z in range(14, 23):
            for x in range(x0, x1 + 1):
                k.set(x, y, z, 'dark_oak_stairs[facing=east,half=top]' if x == x0 else 'dark_oak_planks')
    for y in (15, 19, 23, 24):
        for z in (16, 17, 19, 20):
            k.set(lean(y), y + 1, z, 'glass_pane').set(lean(y) + 1, y + 1, z, 'ochre_froglight' if (y + z) % 3 == 0 else 'black_concrete')
    for z in (15, 21):
        k.fill(44, 7, z, 44, 11, z, 'stripped_dark_oak_wood[axis=y]').fill(49, 7, z, 49, 11, z, 'stripped_dark_oak_wood[axis=y]')
    for x in (44, 49):
        k.set(x, 11, 16, 'dark_oak_stairs[facing=north,half=top]').set(x, 11, 20, 'dark_oak_stairs[facing=south,half=top]')
    k.set(47, 11, 18, 'lantern[hanging=true]')
    k.gable(35, 13, 50, 23, 27, 'brick_stairs', end='dark_oak_planks', axis='x', over=1, ridge='bricks')
    # The wheel two people walked in to lift a ship, on the outside where everybody can see it stand still.
    k.wheel(50, 19, 18, 3.6, 'x', rim='stripped_spruce_wood[axis=y]', spoke='dark_oak_planks', hub='polished_blackstone')
    # The jib, the chain and the only boat that is still on its way somewhere.
    k.fill(29, 24, 18, 37, 24, 18, 'stripped_dark_oak_log[axis=x]').fill(32, 25, 18, 37, 25, 18, 'stripped_dark_oak_log[axis=x]').set(30, 25, 18, 'polished_blackstone')
    k.fill(30, 16, 18, 30, 23, 18, 'iron_chain[axis=y]')
    return k


def boat(k, x, y, z, along, up, n=9, beam=1.7, hull='spruce_planks', strake='red_concrete', wale='dark_oak_planks', deep=3):
    """An open boat about its middle. along and up are the way its bow points and the way its deck looks, so it can lie, hang or stand."""
    side = (along[1] * up[2] - along[2] * up[1], along[2] * up[0] - along[0] * up[2], along[0] * up[1] - along[1] * up[0])
    half = n // 2
    for i in range(-half, half + 1):
        t = i / (half + 0.4)
        wide = beam * (1 - abs(t) ** 2.6) + 0.25
        rise = 0.9 * t * t
        for j in range(deep + 2):
            if j - rise > deep - 0.4:
                continue
            w = wide * (0.42 + 0.58 * min(1, (j + 0.6 - rise) / 1.7))
            if j < rise - 0.5 or w <= 0:
                continue
            for s in range(-3, 4):
                if abs(s) > w + 0.3:
                    continue
                shell = abs(s) > w - 0.72 or j - rise < 0.6 or abs(i) == half
                p = tuple(round(c + along[a] * i + up[a] * j + side[a] * s) for a, c in enumerate((x, y, z)))
                k.set(*p, (strake if j - rise > deep - 1.4 else wale if j - rise < 0.6 else hull) if shell else 'air')
    for i in (-2, 1):
        for s in (-1, 0, 1):
            p = tuple(round(c + along[a] * i + up[a] * (deep - 2 if deep > 2 else 1) + side[a] * s) for a, c in enumerate((x, y, z)))
            if k.empty(*p):
                k.set(*p, 'spruce_planks')
    return k


def harbour_boats(k):
    """Two left on the mud, one on the shelf, one on the hook and one on the outer wall that nobody untied when the water went."""
    boat(k, 17, 1, 14, (1, 0, 0), (0, 1, 0), beam=1.1, strake='light_blue_concrete', deep=2)
    boat(k, 27, 1, 22, (-1, 0, 0), (0, 1, 0), beam=1.1, strake='green_concrete', deep=2)
    boat(k, 29, 4, 27, (1, 0, 0), (0, 1, 0), beam=1.1, strake='white_concrete', deep=2)
    boat(k, 30, 14, 18, (0, 0, 1), (0, 1, 0), strake='red_concrete')
    k.fill(30, 15, 18, 30, 17, 18, 'iron_chain[axis=y]')
    # The mast of the boat on the shelf.
    k.fill(29, 5, 27, 29, 15, 27, 'stripped_spruce_log[axis=y]').fill(27, 13, 27, 32, 13, 27, 'stripped_spruce_wood[axis=x]').fill(27, 12, 27, 32, 12, 27, 'white_wool').set(29, 16, 27, 'lantern')
    # On the outer wall, by the bow alone.
    boat(k, 47, 4, 3, (0, 1, 0), (1, 0, 0), n=7, beam=1.4, strake='orange_concrete', deep=2)
    k.fill(44, 8, 3, 47, 8, 3, 'stripped_spruce_log[axis=x]').set(47, 7, 3, 'iron_chain[axis=y]').set(44, 9, 3, 'smooth_stone_slab[type=bottom]')
    return k


def harbour_things(k):
    """Bollards, crates and an anchor. All of it against the walls and none of it in the way."""
    for x, y, z in BOLLARDS:
        k.set(x, y, z, 'polished_blackstone').set(x, y + 1, z, 'smooth_quartz_slab[type=bottom]')
    for x, z in ((1, 2), (2, 1), (43, 1), (42, 1), (43, 2), (1, 35), (43, 35), (43, 34)):
        k.set(x, 7, z, 'barrel[facing=up]')
    k.set(43, 8, 1, 'barrel[facing=up]').set(1, 7, 3, 'composter').set(1, 7, 34, 'spruce_planks').set(1, 8, 34, 'lantern')
    # An anchor against the east wall, big enough for a ship nobody has found.
    k.fill(45, 1, 32, 45, 6, 32, 'polished_blackstone').fill(45, 6, 30, 45, 6, 34, 'dark_oak_planks').fill(45, 1, 30, 45, 1, 34, 'polished_blackstone').set(45, 2, 29, 'polished_blackstone').set(45, 2, 35, 'polished_blackstone')
    k.set(45, 3, 29, 'polished_blackstone_stairs[facing=south]').set(45, 3, 35, 'polished_blackstone_stairs[facing=north]').set(45, 2, 30, 'polished_blackstone').set(45, 2, 34, 'polished_blackstone')
    k.fill(45, 7, 32, 45, 8, 32, 'iron_chain[axis=y]').set(45, 9, 32, 'iron_chain[axis=x]').set(44, 9, 32, 'iron_chain[axis=x]')
    return k


def harbour_ground(k):
    """What is left of the beach round the foot of it."""
    def height(x, z):
        if x < 45 and z < 44:
            return 0
        edge = min(50 - x, 44 - z) if z < 44 else min(x, 50 - x)
        path = z == 44 and 18 < x < 26 or x > 44 and 13 < z < 23
        return 0.35 if path or k.noise(x, z, 0.45, 4) > (-0.2 if edge > 1 else 0.1) else 0
    k.heap(height, under='packed_mud', soil=lambda x, z: k.pick((x, z), {'packed_mud': 3, 'coarse_dirt': 2, 'gravel': 2, 'clay': 1}))
    return k


# the Sundial Court

HOURS = ((21, 5), (29, 7), (35, 13), (37, 21), (35, 29), (29, 35), (21, 37), (13, 35), (7, 29), (5, 21), (7, 13), (13, 7))
STONES = ((20, 3), (29, 5), (36, 12), (38, 20), (36, 29), (29, 36), (21, 38), (12, 36), (5, 29), (3, 21), (5, 12), (12, 5))
DAWN = ((0.12, 'quartz_bricks'), (0.44, 'waxed_cut_copper'), (0.7, 'honeycomb_block'), (0.9, 'yellow_concrete'), (9, 'ochre_froglight'))
PAVING = {'calcite': 4, 'polished_diorite': 3, 'smooth_quartz': 2, 'diorite': 2}
SWEPT = {'smooth_quartz': 6, 'white_concrete': 3, 'calcite': 1}
SUN = 29
# What stood round the dial, feet first, as the light laid it on the ground.
GROWN = ('##.##', '.#.#.', '.###.', '#####', '#####', '..#..', '.###.', '.###.')
CHILD = ('#.#', '###', '###', '.#.', '###', '###')
DOG = ('#.#...#.#..', '#########..', '##########.', '........###', '.........#.')
SITTING = ('#.......#', '#########', '#########', '.##...##.', '.##...##.', '..#...#..', '.##...##.', '.##...##.')
CYCLE = ('.###....###.', '#...#..#...#', '#.#.####.#.#', '#...##..#..#', '.###.####.#.', '...#.....##.')
LADDER = ('#.#......', '###......', '#.#......', '###......', '#.###....', '#####....', '#.####...', '########.', '#.###.###', '###.#....', '#.####...', '###.##...', '#.#......')
HOUSE = ('###...#####', '###...#####', '###...#...#', '###...#...#', '###########', '##..###..##', '##..###..##', '###########', '.#########.', '..#######..', '...#######.', '....###.##.', '.....#..##.')
SPIRE = ('###.###', '##...##', '##...##', '#######', '#######', '#.#.#.#', '#######', '.#####.', '.#####.', '..###..', '..###..', '...#...', '...#...')
TREE = ('...##...', '...##...', '...##...', '..####..', '.######.', '########', '########', '########', '.######.', '..####..')
NUMERALS = {0: ('#...#.#.#', '.#.#..#.#', '..#...#.#', '.#.#..#.#', '#...#.#.#'), 90: ('#.#.#',) * 5, 180: ('..#...#', '.#.#..#', '.#.#..#', '#...#.#', '#...#.#'),
            270: ('#.#...#', '#..#.#.', '#...#..', '#..#.#.', '#.#...#')}


def sundial_court():
    """The second sunrise come down to the ground: a dial with a crown of rays round it that open away from it, taller than a house."""
    o, c = 8, SUN
    zones = {'dial': (2 + o, 1, 2 + o, 40 + o, 1, 40 + o), 'middle_ring_and_inner_disc': (9 + o, 1, 9 + o, 33 + o, 1, 33 + o), 'inner_disc': (16 + o, 1, 16 + o, 26 + o, 1, 26 + o),
             'hour_stones': (2 + o, 1, 2 + o, 40 + o, 1, 40 + o)}
    k = Works('sundial_court', (59, 32, 59),
              "LORE: the second sunrise that travellers see past the outer rings, copied with the dial it was always measured against. The MFLUX tunnel kept the paved dial, the twelve hour stones, the "
              "gnomon, the low wall and the crown of rays and dropped the town that read the time from them. Only its shadows came along. FIGHT: the Second Sun circles above the rim and the gnomon "
              "throws a wedge of shadow across the dial; players stay in shadow, leave it to strike the sun when it sets at an hour stone, and lose the outer ring then the middle ring as the fight goes "
              "on. ROUTES: four gaps in the low round wall, one a side, five wide, each under a ray that stands on two legs; the shadow side is always the side with the cover. SCALE: 59 by 59, dial "
              "radius 19 in three rings (disc 5, middle 12, outer 19), copper hour lines 1 wide from the middle ring to the rim, hour stones 2 wide and 3 to 4 high, gnomon 20 high with a 7 long foot "
              "leaning north, wall 2 high, rays 12 to 26 high that lean outwards from 22 to 28 blocks from the middle, floor flat and bare of props, open sky above it.",
              boss={'spawn': [c, 1, c - 8], 'radius': 1, 'min_headroom': 10},
              anchors={'centre': [c, 0, c], 'floor_y': 0, 'rings': [5, 12, 19], 'hours': [[x + o, 0, z + o] for x, z in HOURS], 'gnomon_tip': [c, 20, c - 6]},
              rules={}, zone_facts={n: LIT for n in zones})
    k.ways_in((c, 1, 0), (c, 1, 58), (0, 1, c), (58, 1, c))
    sundial_paving(k)
    sundial_shadows(k)
    sundial_floor(k)
    sundial_wall(k)
    sundial_crown(k)
    sundial_gnomon(k)
    sundial_ladder(k)
    for name, cells in zones.items():
        k.zone(name, *cells)
    return k


def round_dial(x, z):
    """How far a place is from the middle of the dial and at what angle, in degrees clockwise from north."""
    return math.hypot(x - SUN, z - SUN), math.degrees(math.atan2(x - SUN, SUN - z)) % 360


def sundial_paving(k):
    """The square round the dial, as far as the copy reached. It broke off where it liked."""
    for x in range(59):
        for z in range(59):
            r, _ = round_dial(x, z)
            way = abs(x - SUN) <= 3 or abs(z - SUN) <= 3
            if r < 24.4 or r < 26 + 1.6 * k.noise(x, z, 0.5, 2) or way and (r < 28 or k.noise(x, z, 0.9, 5) > -0.2):
                k.set(x, 0, z, k.pick((x // 2, z // 2, x % 2 * (z // 2 % 2)), PAVING))
            elif r < 27.4 + 1.6 * k.noise(x, z, 0.6, 8):
                k.set(x, 0, z, k.pick((x, z), {'coarse_dirt': 3, 'gravel': 2, 'packed_mud': 2}))
    return k


def cast(k, art, x, z, deg, dark='gray_concrete', ground=SWEPT, inward=False):
    """Lays a shadow on the square. x, z is where the middle of its feet is and deg the way it falls, a quarter turn at a time. inward turns it to be read by whoever comes in."""
    n = {0: (0, -1), 90: (1, 0), 180: (0, 1), 270: (-1, 0)}[deg]
    t = (-n[1], n[0]) if not inward else (n[1], -n[0])
    if inward:
        n = (-n[0], -n[1])
    wide, tall = len(art[0]), len(art)
    for v in range(-1, tall + 1):
        for u in range(-1, wide + 1):
            i = u - wide // 2
            px, pz = x + n[0] * v + t[0] * i, z + n[1] * v + t[1] * i
            if not (0 <= px < 59 and 0 <= pz < 59) or round_dial(px, pz)[0] < 23.6:
                continue
            inside = 0 <= v < tall and 0 <= u < wide
            if inside and art[v][u] == '#':
                k.set(px, 0, pz, dark)
            elif k.get(px, 0, pz) != dark and (inside or k.noise(px, pz, 0.8, 4) > -0.3):
                k.set(px, 0, pz, k.pick((px, pz), ground))
    return k


def sundial_shadows(k):
    """The town was left behind. What it was doing at that minute was not: two on a bench, one with a dog, three in a queue and a man on a ladder."""
    c = SUN
    for art, x, z, deg in ((LADDER, 7, 12, 0), (GROWN, c + 9, 6, 0), (CHILD, c + 14, 8, 0),
                           (TREE, 48, 5, 90), (DOG, 51, c - 10, 90), (SITTING, 52, c + 11, 90),
                           (HOUSE, 50, 46, 180), (CYCLE, c - 11, 52, 180),
                           (SPIRE, 12, 51, 270), (GROWN, 8, c + 13, 270), (GROWN, 6, c - 8, 270), (GROWN, 8, c - 14, 270)):
        cast(k, art, x, z, deg)
    # The numbers of the four gates, to be read by whoever comes in.
    for deg, (x, z) in {0: (c, 0), 90: (58, c), 180: (c, 58), 270: (0, c)}.items():
        cast(k, NUMERALS[deg], x, z, deg, 'waxed_cut_copper', PAVING, inward=True)
    return k


def sundial_floor(k):
    """The dial: a sunburst in the middle ring, twelve copper lines in the outer one, lights let into the floor. Every block of it is whole, because the shadow walks over it."""
    for x in range(SUN - 20, SUN + 21):
        for z in range(SUN - 20, SUN + 21):
            r, a = round_dial(x, z)
            if r > 19.6:
                continue
            off = (a + 15) % 30 - 15
            line, wedge = abs(math.radians(off) * r), int((a + 7.5) % 360 // 15) % 2
            if r <= 4.6:
                block = 'chiseled_quartz_block' if r < 0.5 else 'quartz_bricks' if round(r) % 2 else 'smooth_quartz'
            elif r <= 5.5:
                block = 'waxed_weathered_cut_copper'
            elif r <= 11.6:
                spike = 1.9 * (1 - (r - 5.5) / 6.4)
                block = 'honeycomb_block' if line < spike * 0.45 else 'cut_sandstone' if line < spike else 'polished_diorite' if (x + z) % 2 else 'diorite'
            elif r <= 12.5:
                block = 'waxed_weathered_cut_copper'
            elif r > 18.6:
                block = 'waxed_weathered_cut_copper'
            else:
                block = ('waxed_cut_copper' if r < 14.6 else 'waxed_exposed_cut_copper' if r < 16.8 else 'waxed_weathered_cut_copper') if line < 0.55 else 'quartz_bricks' if wedge else 'smooth_quartz' if (x + z) % 5 else 'polished_diorite'
            k.set(x, 0, z, block)
    for h in range(24):
        a = math.radians(15 * h + 7.5)
        for r in ((15.5,) if h % 2 else (15.5, 9.2)):
            k.set(round(SUN + r * math.sin(a)), 0, round(SUN - r * math.cos(a)), 'ochre_froglight')
    return k


def sundial_wall(k):
    """The low wall with its four gaps and the twelve hour stones."""
    for x in range(59):
        for z in range(59):
            r, a = round_dial(x, z)
            if not 19.6 < r <= 21.5:
                continue
            gap = abs(x - SUN) <= 2 or abs(z - SUN) <= 2
            k.set(x, 0, z, 'polished_diorite' if gap else 'quartz_bricks')
            if gap:
                continue
            if r <= 20.5:
                k.set(x, 1, z, 'quartz_bricks').set(x, 2, z, 'smooth_quartz_slab[type=bottom]' if (a + 3.75) % 15 > 1.6 else 'chiseled_quartz_block')
            else:
                k.set(x, 1, z, 'smooth_quartz')
    for i, (x, z) in enumerate(STONES):
        high = 4 if i % 3 == 0 else 3
        for dx in (0, 1):
            for dz in (0, 1):
                k.fill(x + 8 + dx, 1, z + 8 + dz, x + 8 + dx, high, z + 8 + dz, 'quartz_pillar[axis=y]').set(x + 8 + dx, high, z + 8 + dz, 'waxed_cut_copper' if i % 3 else 'waxed_exposed_cut_copper')
    return k


def ray(k, deg, high, wide, gate=False, green=9.0):
    """One ray of the crown. It stands outside the wall, leans away from the dial and ends in a light. Above green nobody has polished it yet."""
    a = math.radians(deg)
    n = (math.sin(a), -math.cos(a))
    along = abs(n[1]) >= abs(n[0]) - 1e-9
    run, across = (n[1], n[0]) if along else (n[0], n[1])
    out = 1 if run > 0 else -1
    tones = [b for _, b in DAWN]
    before = None
    for y in range(high + 1):
        f = y / high
        far = 22.4 + 5.6 * f ** 1.25 * min(1, high / 20)
        mid, deep = (SUN + n[0] * far, SUN + n[1] * far) if along else (SUN + n[1] * far, SUN + n[0] * far)
        um, reach = round(mid), round((0.35 + (wide - 0.35) * (1 - f) ** 1.1) * abs(run) - 0.15)
        tone = next(i for i, (top, _) in enumerate(DAWN) if f < top)
        for u in range(um - reach, um + reach + 1):
            s = abs(u - um)
            if gate and (y < 5 and s < 3 or y == 5 and s < 2):
                continue
            v = round(deep - (u - mid) * across / run)
            edge = reach > 1 and s == reach
            block = tones[max(0, tone - 1)] if edge else tones[tone]
            if f > green and f < 0.94:
                block = 'waxed_oxidized_cut_copper' if edge else 'waxed_oxidized_copper'
            for j in range(2 if f < 0.8 else 1):
                k.set(*((u, y, v + out * j) if along else (v + out * j, y, u)), block)
            if s == 0:
                # Where it steps sideways and outwards at once it keeps one foot on the block below.
                if before and before != (u, v) and not gate:
                    k.set(*((before[0], y, before[1]) if along else (before[1], y, before[0])), block)
                here = (u, v)
        before = here if not gate else None
    return k


def sundial_crown(k):
    """Twelve tall rays for the hours and twelve short ones between them. Four of the tall ones stand on two legs, and those are the gates."""
    for i in range(24):
        deg = 15 * i
        if i % 2:
            ray(k, deg, 12, 1.5)
        elif i % 6:
            ray(k, deg, 21, 3.0, green=0.42 if i == 22 else 9)
    for deg in (0, 90, 180, 270):
        ray(k, deg, 27, 5.0, gate=True)
    return k


def sundial_gnomon(k):
    """The gnomon, a fin of quartz with a copper edge that leans north and takes up no more floor than it did."""
    c = SUN
    for y in range(1, 21):
        f = (y - 1) / 19
        lo, hi = round(c - 3 - 3 * f ** 1.4), round(c + 3 - 9 * f ** 0.8)
        for z in range(lo, max(lo, hi) + 1):
            edge = z >= hi or z <= lo
            k.set(c, y, z, ('waxed_cut_copper' if y < 9 else 'honeycomb_block' if y < 15 else 'yellow_concrete') if edge else 'smooth_quartz')
    k.set(c, 20, c - 6, 'ochre_froglight')
    # The bench by the east gate. Somebody still sits on it, if you look at the ground.
    for z in range(37, 44):
        k.set(51, 1, z, 'spruce_stairs[facing=east]')
    return k


def sundial_ladder(k):
    """The staging of the man who polished the rays. He had got to eleven."""
    x, z = 16, 6
    for dx, dz in ((0, 0), (4, -1), (-3, 4), (1, 3)):
        k.fill(x + dx, 0, z + dz, x + dx, 8, z + dz, 'stripped_spruce_log[axis=y]')
    k.fill(x - 3, 8, z - 1, x + 4, 8, z + 4, 'air')
    for px in range(x - 3, x + 5):
        for pz in range(z - 1, z + 5):
            if abs((px - x) * 0.5 + (pz - z - 1.5) * 0.87) < 1.9 and k.empty(px, 8, pz):
                k.set(px, 8, pz, 'spruce_planks')
    k.set(x, 9, z + 1, 'water_cauldron[level=2]').set(x - 1, 9, z + 2, 'orange_wool').set(x + 2, 9, z, 'lantern')
    return k


PLACES = {'levelling_ground': levelling_ground, 'dry_harbour': dry_harbour, 'sundial_court': sundial_court}
