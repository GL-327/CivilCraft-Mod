"""The machines that hold a doorway between two worlds open. One stands where people step out in every copy, one in the Capitol.

    python tools/gate.py            writes structures/gate_*.json
    python tools/gate.py --look x   draws them into folder x

The light hangs in the plane z 8, five wide from x 12 to 16 and six high from y 1. The same works stand on both sides of it, because a
tunnel has to be held from both ends: two presses that grip the frame, a coolant tank behind each, a yoke of coils over the top and
a desk on either side. People step out towards north, where z falls. Every line of copies has its own look: what grew, rusted,
froze or was hung on the machine since MFLUX left it running.
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import copykit  # noqa: E402
import craft  # noqa: E402
from craft import Craft  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE = (29, 17, 17)
MID, FILM = 14, 8

#: What each line's machines are made of and what has happened to them. steel, dark, copper, coil, glow, ground
LOOKS = {
    'gate_plain': {},
    'gate_home': dict(copper='waxed_copper_block', cut='waxed_cut_copper', extra='tended'),
    'gate_street': dict(copper='waxed_exposed_copper', cut='waxed_exposed_cut_copper', extra='street'),
    'gate_water': dict(copper='waxed_oxidized_copper', cut='waxed_oxidized_cut_copper', steel='prismarine_bricks', dark='dark_prismarine', extra='water'),
    'gate_paper': dict(copper='waxed_exposed_copper', cut='waxed_exposed_cut_copper', extra='paper'),
    'gate_bearings': dict(copper='raw_iron_block', cut='waxed_exposed_cut_copper', extra='masts'),
    'gate_growth': dict(copper='waxed_weathered_copper', cut='waxed_weathered_cut_copper', dark='mossy_cobblestone', extra='growth'),
    'gate_works': dict(copper='waxed_copper_block', cut='bricks', steel='polished_blackstone_bricks', extra='works'),
    'gate_weather': dict(copper='waxed_weathered_copper', cut='waxed_weathered_cut_copper', extra='weather'),
    'gate_mending': dict(copper='waxed_exposed_copper', cut='waxed_exposed_cut_copper', extra='mending'),
    'gate_signal': dict(copper='waxed_copper_block', cut='quartz_bricks', steel='smooth_quartz', dark='polished_deepslate', extra='signal'),
    'gate_stone': dict(copper='gold_block', cut='chiseled_sandstone', steel='sandstone', dark='cut_sandstone', extra='stone'),
}


def gate(name, copper='waxed_exposed_copper', cut='waxed_exposed_cut_copper', steel='polished_deepslate', dark='deepslate_tiles', extra=None):
    b = copykit.Build(name, SIZE)
    b.copy = 'gate'
    b.why = 'the works that hold a doorway open from this side: MFLUX built one at every end and never came back to switch any of them off'
    k = Craft(b)
    floor = {dark: 5, 'cracked_deepslate_tiles' if dark == 'deepslate_tiles' else dark: 1, 'polished_deepslate': 2}

    # The plate. Its edge is broken so the land comes in between.
    def reach(x, z):
        return max(abs(x - MID) / 14.6, abs(z - FILM) / 8.6, (abs(x - MID) / 14.6 + abs(z - FILM) / 8.6) / 1.62)
    for x in range(SIZE[0]):
        for z in range(SIZE[2]):
            if reach(x, z) < 0.97 or reach(x, z) < 1.03 and k.rng.random() < 0.6:
                k.set(x, 0, z, floor)
    k.fill(12, 0, 0, 16, 0, 16, 'polished_deepslate')
    k.fill(13, 0, 0, 15, 0, 16, {'waxed_copper_grate': 1})
    for z in (0, 16):
        for x in (12, 16):
            k.unset(x, 0, z, x, 0, z)
    # Yellow and black where nobody should stand still.
    for z in (6, 7, 9, 10):
        for x in range(11, 18):
            k.set(x, 0, z, 'yellow_concrete' if (x + z) % 2 else 'black_concrete')
    k.fill(11, 0, 8, 17, 0, 8, 'crying_obsidian')

    # The frame, three deep, stepped inwards to the light.
    for z, wide in ((7, 1), (8, 0), (9, 1)):
        for side in (-1, 1):
            k.fill(MID + side * 3, 1, z, MID + side * 3, 7, z, steel)
        k.fill(11, 7, z, 17, 7, z, steel)
    for side in (-1, 1):
        x = MID + side * 3
        k.set(x, 1, 7, copper).set(x, 1, 9, copper).set(x, 4, 7, 'waxed_copper_bulb[lit=true]').set(x, 4, 9, 'waxed_copper_bulb[lit=true]')
        k.fill(x, 1, 8, x, 7, 8, 'crying_obsidian')
        k.set(x, 7, 7, copper).set(x, 7, 9, copper)
    k.fill(12, 7, 8, 16, 7, 8, 'crying_obsidian')
    for x in (12, 16):
        d = 'west' if x == 12 else 'east'
        for z in (7, 9):
            k.set(x, 6, z, 'polished_deepslate_stairs[facing=%s,half=top]' % d)
    for z in (7, 9):
        k.set(MID, 7, z, 'sea_lantern')
        k.fill(12, 8, z, 16, 8, z, 'polished_deepslate_slab[type=bottom]')

    # The presses. Each is a block of a machine whose jaw closes on the frame, with two rams, ribs and a flywheel housing.
    for side in (-1, 1):
        def px(n, side=side):
            return MID + side * n
        near, far = ('west', 'east') if side > 0 else ('east', 'west')
        k.fill(px(4), 1, 6, px(9), 1, 10, dark)
        k.fill(px(5), 2, 6, px(9), 8, 10, steel)
        k.fill(px(6), 9, 7, px(8), 9, 9, steel)
        for z in (6, 10):
            for n in (5, 7, 9):
                k.fill(px(n), 2, z, px(n), 7, z, cut)
            for n in (6, 8):
                k.fill(px(n), 3, z, px(n), 6, z, 'iron_bars').fill(px(n), 3, 7 if z == 6 else 9, px(n), 6, 7 if z == 6 else 9, 'black_concrete')
            k.set(px(6), 5, 7 if z == 6 else 9, 'redstone_lamp[lit=true]').set(px(8), 4, 7 if z == 6 else 9, 'sea_lantern')
        # The rams that hold the frame.
        for y in (2, 6):
            k.fill(px(4), y, 7, px(4), y, 9, 'piston[facing=%s,extended=false]' % near)
            k.fill(px(5), y, 7, px(5), y, 9, copper)
        k.fill(px(4), 4, 8, px(4), 4, 8, 'heavy_core').set(px(4), 3, 8, copper).set(px(4), 5, 8, copper)
        k.fill(px(4), 3, 7, px(4), 5, 7, 'iron_bars').fill(px(4), 3, 9, px(4), 5, 9, 'iron_bars')
        # Shoulders and what comes out of the top.
        for z, d in ((6, 'south'), (10, 'north')):
            for n in range(5, 10):
                k.set(px(n), 8, z, 'polished_deepslate_stairs[facing=%s]' % d)
        for z in (7, 9):
            k.set(px(9), 9, z, 'polished_deepslate_stairs[facing=%s]' % near)
            k.set(px(5), 9, z, 'polished_deepslate_stairs[facing=%s]' % far)
        k.fill(px(8), 10, 8, px(8), 12, 8, cut).set(px(8), 13, 8, 'waxed_copper_grate').set(px(6), 10, 8, 'waxed_copper_bulb[lit=true]')
        # The tank: ice in glass, banded, with a pipe into the press.
        cx = px(12)
        k.disc(cx, 0, FILM, 2, dark)
        for y in range(1, 9):
            band = y in (1, 4, 8)
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    d = math.hypot(dx, dz)
                    if d <= 2.3:
                        k.set(cx + dx, y, FILM + dz, cut if band and d > 1.2 else 'blue_ice' if d < 1.2 and y < 8 else 'light_blue_stained_glass')
        k.disc(cx, 9, FILM, 1.3, copper).set(cx, 10, FILM, cut).set(cx, 11, FILM, 'lightning_rod[facing=up]')
        k.pipe([(cx, 10, FILM), (px(9), 10, FILM)] if False else [(px(10), 6, FILM), (px(9), 6, FILM)], copper)
        k.fill(px(10), 2, FILM, px(10), 2, FILM, copper).set(px(10), 6, FILM, cut)
        # Cables over the plate from the tank to the frame.
        k.cable((cx, 11, FILM), (px(8), 13, FILM), 1.5, 'iron_bars')

    # The yoke over the top: a girder with coils on it and the lamp that looks down on whoever comes through.
    k.fill(7, 11, FILM, 21, 11, FILM, steel).fill(7, 12, FILM, 21, 12, FILM, 'polished_deepslate_slab[type=bottom]')
    for x in (9, 12, 16, 19):
        for dy, dz in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            k.set(x, 11 + dy, FILM + dz, copper)
    for x in (10, 18):
        k.fill(x, 8, FILM, x, 10, FILM, 'iron_chain[axis=y]')
    k.fill(13, 9, 7, 15, 10, 9, steel).set(14, 9, 7, 'sea_lantern').set(14, 9, 9, 'sea_lantern').fill(13, 11, 7, 15, 11, 9, cut)
    k.fill(14, 8, 8, 14, 8, 8, copper).fill(14, 12, 8, 14, 13, 8, cut).set(14, 14, 8, 'lightning_rod[facing=up]')
    for x in (12, 16):
        k.set(x, 13, 8, 'lightning_rod[facing=up]')

    # A desk on either side, turned so whoever works it looks over it at the light.
    for z, way, x0 in ((4, 'north', 21), (12, 'south', 7)):
        back = 'south' if way == 'north' else 'north'
        step = -1 if way == 'north' else 1
        for i in range(4):
            x = x0 - i if way == 'north' else x0 + i
            k.set(x, 1, z, 'polished_deepslate_stairs[facing=%s,half=top]' % back)
            k.set(x, 2, z, ('stone_button[face=floor,facing=%s]' % way, 'lever[face=floor,facing=%s,powered=true]' % way, 'heavy_weighted_pressure_plate', 'lever[face=floor,facing=%s,powered=false]' % way)[i])
            k.set(x, 1, z - step, 'polished_deepslate').set(x, 2, z - step, ('redstone_lamp[lit=true]', 'black_stained_glass', 'sea_lantern', 'black_stained_glass')[i])
            k.set(x, 3, z - step, 'polished_deepslate_slab[type=bottom]')
        k.zone('desk_' + way, min(x0, x0 + 3 if way == 'south' else x0 - 3), 1, z, max(x0, x0 + 3 if way == 'south' else x0 - 3), 2, z)

    # Lamps on masts at the four corners, turned in.
    for x, z in ((6, 2), (22, 2), (6, 14), (22, 14)):
        inward = 1 if z < FILM else -1
        k.set(x, 0, z, 'polished_deepslate').set(x, 1, z, 'polished_deepslate_wall').fill(x, 2, z, x, 7, z, 'iron_bars')
        k.set(x, 8, z, steel).set(x, 8, z + inward, 'sea_lantern').set(x, 9, z, 'polished_deepslate_slab[type=bottom]').set(x, 9, z + inward, 'polished_deepslate_slab[type=bottom]')
    # Rails where the plate drops off, and the wire from the desks to the presses.
    for z in (3, 13):
        for x in (8, 9, 19, 20):
            pass
    for x, z in ((18, 5), (18, 6), (19, 5)):
        k.set(x, 0, z, 'waxed_copper_grate')
    for x, z in ((10, 11), (10, 10), (9, 11)):
        k.set(x, 0, z, 'waxed_copper_grate')

    dress(k, extra)
    k.zone('film', 12, 1, 8, 16, 6, 8).zone('step', 14, 1, 6, 14, 1, 6)
    k.done()
    return b


def dress(k, extra):
    """What the years did to it, by the line the copy is on."""
    top = [(x, z) for x in range(29) for z in range(17)]

    def ground(share, things, y=1):
        for x, z in top:
            if k.empty(x, y, z) and craft.whole(k.get(x, y - 1, z)) and not (11 <= x <= 17) and k.rng.random() < share:
                k.set(x, y, z, things)
    if extra in ('tended', None):
        k.set(24, 1, 4, 'barrel[facing=up]').set(24, 2, 4, 'lantern').set(4, 1, 12, 'barrel[facing=east]').set(5, 1, 13, 'crafting_table')
    if extra == 'street':
        k.lamp(9, 1, 2, 4, 'iron_bars', light='lantern', foot='polished_deepslate_wall').set(24, 1, 3, 'mangrove_stairs[facing=south]').set(25, 1, 3, 'mangrove_stairs[facing=south]')
        ground(0.05, 'leaf_litter')
    if extra == 'water':
        ground(0.08, {'sea_pickle[pickles=2,waterlogged=false]': 1, 'dead_tube_coral_fan[waterlogged=false]': 1})
        k.age({'polished_deepslate': ('prismarine', 0.18)}, 7)
    if extra == 'paper':
        ground(0.12, {'white_carpet': 3, 'light_gray_carpet': 1})
        k.set(24, 1, 4, 'chiseled_bookshelf[facing=west]').set(24, 2, 4, 'chiseled_bookshelf[facing=west]').set(4, 1, 12, 'chiseled_bookshelf[facing=east]')
    if extra == 'masts':
        for x, z in ((3, 3), (25, 13)):
            k.set(x, 0, z, 'polished_deepslate').set(x, 1, z, 'lodestone').fill(x, 2, z, x, 9, z, 'iron_bars').set(x, 10, z, 'lightning_rod[facing=up]')
    if extra == 'growth':
        k.age({'deepslate_tiles': ('moss_block', 0.3), 'polished_deepslate': ('mossy_cobblestone', 0.22)}, 9)
        ground(0.22, {'moss_carpet': 3, 'short_grass': 2, 'fern': 2, 'azalea': 1})
        for (x, y, z), role in sorted(k.b.grid.items()):
            if role != 'air' and y in (7, 8, 11) and k.empty(x, y - 1, z) and not (12 <= x <= 16) and craft.whole(k.get(x, y, z)) and k.rng.random() < 0.5:
                for j in range(1, k.rng.randint(2, 4)):
                    if k.empty(x, y - j, z):
                        k.set(x, y - j, z, 'azalea_leaves[persistent=true]' if j == 1 else 'hanging_roots' if False else 'oak_leaves[persistent=true]')
    if extra == 'works':
        for x in (5, 23):
            k.fill(x, 9, 10, x, 13, 10, 'bricks').set(x, 14, 10, 'campfire[lit=true]')
        ground(0.05, {'gravel': 1, 'coal_block': 1})
    if extra == 'weather':
        ground(0.35, {'snow[layers=1]': 3, 'snow[layers=2]': 2})
        for (x, y, z), role in sorted(k.b.grid.items()):
            if role != 'air' and y > 6 and k.empty(x, y + 1, z) and craft.whole(k.get(x, y, z)) and k.rng.random() < 0.7:
                k.set(x, y + 1, z, 'snow[layers=%d]' % k.rng.randint(1, 3))
    if extra == 'mending':
        colours = ('red', 'white', 'yellow', 'light_blue')
        for i, (a, c) in enumerate((((6, 7, 2), (12, 8, 6)), ((22, 7, 2), (16, 8, 6)), ((6, 7, 14), (12, 8, 10)), ((22, 7, 14), (16, 8, 10)))):
            k.cable(a, c, 1.6, colours[i] + '_wool')
        k.age({'polished_deepslate': ('white_terracotta', 0.06), 'waxed_exposed_copper': ('red_wool', 0.05)})
    if extra == 'signal':
        for x, z in ((3, 3), (25, 13)):
            k.set(x, 0, z, 'polished_deepslate')
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if math.hypot(dx, dy) < 2.4:
                        k.set(x + dx, 6 + dy, z + (1 if math.hypot(dx, dy) > 1.5 else 0) * (1 if z < 8 else -1), 'smooth_quartz_slab[type=top]' if False else 'white_concrete')
            k.fill(x, 1, z, x, 4, z, 'iron_bars')
    if extra == 'stone':
        for x, z in ((8, 2), (20, 2), (8, 14), (20, 14)):
            k.fill(x, 1, z, x, 4, z, 'cut_sandstone').set(x, 5, z, 'chiseled_sandstone').set(x, 6, z, 'soul_campfire[lit=true]' if False else 'campfire[lit=true]')
        ground(0.10, {'sand': 1, 'sandstone_slab[type=bottom]': 2})


def main():
    look = sys.argv[sys.argv.index('--look') + 1] if '--look' in sys.argv else None
    for name, style in LOOKS.items():
        spec = gate(name, **style).spec()
        with open(os.path.join(ROOT, 'structures', name + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(spec, f, indent=1)
            f.write('\n')
        if look:
            os.makedirs(look, exist_ok=True)
            craft.sheet(spec, 8, 9).save(os.path.join(look, name + '.png'))


if __name__ == '__main__':
    main()
