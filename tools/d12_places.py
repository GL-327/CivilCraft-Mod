"""The places of D12 that are not houses: a boat tied up along the quay with somebody's furniture in it, the inn of the elephant sign, three structures
in the countryside and the cleared ground where the Firebreak walks."""

import math

import places_jetty

COMMON = dict(flame='cc:jetty_flame', ash='cc:jetty_ash', clinker='cc:jetty_clinker', hearth='cc:jetty_hearthstone', plaster='white_terracotta', daub='terracotta',
              beam='dark_oak_planks', post='dark_oak_log[axis=y]', beamx='dark_oak_log[axis=x]', beamz='dark_oak_log[axis=z]', plank='spruce_planks', floor='spruce_planks',
              stone='stone_bricks', cobble='cobblestone', mossy='mossy_cobblestone', brick='bricks', slab='stone_brick_slab[type=bottom]', wall='stone_brick_wall',
              fence='dark_oak_fence', lantern='lantern', hang='lantern[hanging=true]', barrel='barrel[facing=up]', hay='hay_block', bars='iron_bars', glass='orange_stained_glass',
              pane='orange_stained_glass_pane[east=true,west=true]', paneb='orange_stained_glass_pane[north=true,south=true]', water='water', bucket='water_cauldron[level=3]', under='spruce_stairs[facing=west,half=top]',
              cauldron='cauldron', chain='iron_chain[axis=y]', red='red_wool', white='white_wool', gray='gray_wool', lgray='light_gray_wool', pink='pink_wool', blue='light_blue_wool',
              yellow='yellow_wool', black='black_concrete', gravel='gravel', coarse='coarse_dirt', iron='iron_block', anvil='anvil[facing=east]', table='smithing_table',
              loom='loom[facing=south]', shelf='bookshelf', chairw='spruce_stairs[facing=west,half=bottom]', chaire='spruce_stairs[facing=east,half=bottom]',
              chairn='spruce_stairs[facing=north,half=bottom]', chairs='spruce_stairs[facing=south,half=bottom]', top='spruce_slab[type=top]', bed='red_bed[facing=east,part=foot,occupied=false]',
              bedh='red_bed[facing=east,part=head,occupied=false]', ladder='ladder[facing=south]', door='dark_oak_door[facing=north,half=lower,hinge=left,open=true]',
              door2='dark_oak_door[facing=north,half=upper,hinge=left,open=true]', carpet='red_carpet', roof_s='dark_oak_stairs[facing=south]', roof_n='dark_oak_stairs[facing=north]',
              roof_e='dark_oak_stairs[facing=east]', roof_w='dark_oak_stairs[facing=west]', rope='white_carpet', cart='dark_oak_trapdoor[facing=north,half=bottom,open=false]',
              glasspane='glass_pane', dark='polished_blackstone_bricks', stairn='stone_brick_stairs[facing=north]', stairs='stone_brick_stairs[facing=south]',
              stairw='stone_brick_stairs[facing=west]', staire='stone_brick_stairs[facing=east]', sand='sand')


def inn(c):
    b = c.build('jetty_inn', (18, 26, 18), 'the inn of the elephant sign: a long tavern behind a cobbled yard, and over the lane a painted board on an iron arm that swings a little though there is no wind', **COMMON)
    b.fill(0, 0, 0, 17, 0, 17, ['cobble', 'cobble', 'gravel', 'mossy'])
    b.fill(1, 0, 8, 16, 0, 16, 'floor')
    for s in range(3):
        y = 5 * s
        x0, x1, z0, z1 = (1, 16, 8, 16) if s == 0 else (0, 17, 7, 17)
        b.fill(x0, y, z0, x1, y, z1, 'floor')
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                b.fill(x, y + 1, z, x, y + 4, z, 'plaster')
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                b.fill(x, y + 1, z, x, y + 4, z, 'plaster')
        for x in range(x0, x1 + 1, 5):
            b.fill(x, y + 1, z0, x, y + 4, z0, 'post').fill(x, y + 1, z1, x, y + 4, z1, 'post')
        for z in range(z0, z1 + 1, 4):
            b.fill(x0, y + 1, z, x0, y + 4, z, 'post').fill(x1, y + 1, z, x1, y + 4, z, 'post')
        b.fill(x0, y, z0, x1, y, z0, 'beamx').fill(x0, y, z1, x1, y, z1, 'beamx')
        for x in range(x0 + 2, x1 - 1, 5):
            b.fill(x, y + 2, z0, x + 2, y + 3, z0, 'pane')
        if s == 0:
            b.fill(1, 1, 8, 1, 1, 16, 'stone').fill(16, 1, 8, 16, 1, 16, 'stone')
    b.fill(7, 1, 8, 8, 2, 8, 'air').set(7, 1, 8, 'door').set(7, 2, 8, 'door2')
    b.fill(0, 15, 7, 17, 15, 17, 'floor')
    for k in range(6):
        for z in (7, 17):
            b.fill(k, 16 + k, z, 17 - k, 16 + k, z, 'plaster')
        b.fill(k, 16 + k, 7, k, 16 + k, 17, 'roof_e').fill(17 - k, 16 + k, 7, 17 - k, 16 + k, 17, 'roof_w')
    b.fill(6, 22, 7, 11, 22, 17, 'beam')
    for x in range(6, 12, 2):
        b.set(x, 23, 12, 'flame')
    b.fill(14, 1, 14, 15, 18, 15, 'brick').set(14, 24, 14, 'flame')
    for y in (0, 5, 10):
        b.set(13, y + 1, 14, 'flame')
    b.fill(8, 1, 16, 13, 1, 16, 'barrel').fill(8, 2, 16, 11, 2, 16, 'barrel')
    b.fill(3, 1, 12, 13, 1, 12, 'plank').fill(3, 2, 12, 13, 2, 12, 'top')
    for x, z in ((4, 10), (8, 10), (12, 10)):
        b.set(x, 1, z, 'fence').set(x, 2, z, 'top').set(x - 1, 1, z, 'chaire').set(x + 1, 1, z, 'chairw')
    # one flight over the other in the corner behind the bar, and a ladder to the room under the roof
    for s in range(2):
        up = 5 * s + 6
        b.fill(3, up - 1, 15, 5, up - 1, 16, 'air')
        for i in range(5):
            for z in (15, 16):
                b.set(2 + i, 5 * s + 1 + i, z, 'chaire')
                if i:
                    b.set(2 + i, 5 * s + i, z, 'plank' if s == 0 else 'under')
        b.fill(3 if s == 0 else 2, up, 14, 5, up, 14, 'fence').fill(1, up, 15, 1, up, 16, 'fence')
    b.fill(2, 10, 15, 2, 10, 16, 'air')
    b.fill(10, 11, 8, 10, 15, 8, 'ladder')
    b.fill(3, 16, 9, 3, 16, 12, 'barrel').fill(14, 16, 10, 14, 16, 15, 'hay').set(13, 16, 15, 'barrel').set(12, 16, 16, 'barrel')
    b.set(5, 16, 15, 'bed').set(6, 16, 15, 'bedh').set(8, 16, 15, 'fence').set(8, 17, 15, 'lantern')
    for x in range(3, 15, 3):
        b.set(x, 4, 12, 'hang')
        b.set(x, 9, 12, 'hang')
    for z in (9, 12):
        b.set(2, 6, z, 'bed').set(3, 6, z, 'bedh').set(14, 11, z, 'bed').set(15, 11, z, 'bedh')
        b.set(13, 11, z, 'barrel').set(14, 6, z, 'top').set(15, 6, z, 'top')
    b.fill(7, 6, 9, 10, 6, 15, 'carpet')
    # the yard: benches, a trough, barrels and the lamps
    b.fill(1, 1, 4, 3, 1, 4, 'top').fill(14, 1, 4, 16, 1, 4, 'top')
    b.fill(12, 1, 1, 15, 1, 2, 'stone').fill(13, 1, 2, 14, 1, 2, 'water')
    b.fill(1, 1, 1, 1, 2, 2, 'barrel').set(0, 1, 6, 'barrel')
    # the sign: a pole at the lane's edge, an arm over the yard, chains and a board with the elephant on it
    b.fill(1, 1, 6, 1, 14, 6, 'post').fill(1, 14, 6, 13, 14, 6, 'beamx').set(1, 15, 6, 'flame')
    b.fill(2, 13, 6, 3, 13, 6, 'beam').set(2, 13, 6, 'beam')
    for x in (4, 12):
        b.fill(x, 11, 6, x, 13, 6, 'chain')
    b.fill(3, 4, 6, 13, 10, 6, 'blue')
    for x in range(3, 14):
        b.set(x, 4, 6, 'beam').set(x, 10, 6, 'beam')
    for y in range(4, 11):
        b.set(3, y, 6, 'beam').set(13, y, 6, 'beam')
    art = ['.....c.c.c....',
           '.....ccccc....',
           '....rccccc....',
           '..ggggggggg...',
           '.gggggggggggg.',
           '.ggggggggkggp.',
           '.ggggggggggggp',
           '..gg.gg..gg.p.']
    key = {'c': 'lgray', 'r': 'red', 'g': 'gray', 'k': 'black', 'p': 'pink'}
    for row, line in enumerate(art):
        for col, ch in enumerate(line):
            if ch in key:
                b.set(3 + col - 0, 9 - row, 5, key[ch])
    b.set(8, 8, 5, 'pink').set(9, 8, 5, 'pink')
    b.set(6, 14, 6, 'hang').set(10, 14, 6, 'hang')
    return b


def build(c):
    inn(c)
    places_jetty.draw(c)
