"""The places of Fairground: a roll of tickets as big as a house, a wound up tin duck over the shooting gallery, a house that stands on its own reflection
and the big top in its top hat. Six people came through on one postcard with six tickets and they have been six ever since."""

import math
import random

from craft import Craft
from places_forms import each, festoon, footing, gear, letters, pixels, plush, reflect, sheet, shell, wagon, winding

RED, CREAM = 'cc:canvas_red', 'cc:canvas_cream'
BULB, BRASS, POLE = 'shroomlight', 'waxed_cut_copper', 'stripped_spruce_log[axis=y]'
YARD = {'cc:sawdust': 9, 'dirt_path': 2, 'coarse_dirt': 1}
BOARDS = {'spruce_planks': 5, 'stripped_spruce_wood': 1}


def striped(n):
    return RED if n % 2 == 0 else CREAM


def rope(k, x0, x1, z, gap=None):
    """A line of the queue as the car park has them: brass posts with a bulb on, a red rope between."""
    for x in range(x0, x1 + 1):
        if gap and gap[0] <= x <= gap[1]:
            continue
        if (x - x0) % 4 == 0 or x == x1:
            k.set(x, 1, z, BRASS).set(x, 2, z, BULB)
        else:
            k.set(x, 1, z, 'crimson_slab[type=bottom]')


def bulb_tree(k, x, z, h=8):
    """One of the grove's, let in for the shade."""
    k.tree(x, 1, z, h=h, log='stripped_dark_oak_log', leaves='azalea_leaves', r=3)
    for i in range(7):
        a = i * 2.4
        bx, bz = round(x + math.cos(a) * 2.6), round(z + math.sin(a) * 2.6)
        for y in range(h + 3, 4, -1):
            if k.get(bx, y, bz) and k.empty(bx, y - 1, bz):
                k.set(bx, y - 1, bz, 'iron_chain[axis=y]').set(bx, y - 2, bz, ['glowstone', BULB, 'ochre_froglight'][i % 3])
                break


def booth(c):
    b = c.build('fairground_ticket_booth', (41, 38, 62), 'the ticket office at the gate: six tickets came with the postcard, taped to the back, and the crew bought them from the window, which sold them back again. '
                'The roll they were torn from grew with everything else and the office is in the hollow of it')
    k = Craft(b)
    cx, cy, cz, r = 20, 12, 15, 13.3
    k.ground(YARD, edge=5)
    # The strip: six tickets that leave the top of the roll and come down over the queue to the gate.
    def drop(z):
        t = min(1.0, max(0.0, (z - cz) / 37.0))
        return 25 - 25 * (t * t * (3 - 2 * t) * 0.35 + t * 0.65)
    for z in range(cz, 54):
        y, n = round(drop(z)), (z - cz) // 6
        low = min(y, round(drop(z + 1)) + 1)
        for x in range(13, 28):
            row = (z - cz) % 6
            edge = x in (13, 27)
            if row == 0 and edge:
                continue
            block = 'gray_wool' if row == 0 and x % 2 else RED if edge or row in (1, 5) and x in (14, 26) else CREAM
            for yy in range(max(0, low), y + 1):
                k.set(x, yy, z, block)
    for n in range(6):
        lit, wide = pixels(str(6 - n))
        z0 = cz + n * 6 + 1
        for i, j in lit:
            k.fill(cx - 3 + i * 2, round(drop(z0 + j)), z0 + j, cx - 2 + i * 2, round(drop(z0 + j)), z0 + j, 'red_wool')
        if n:
            for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k.set(25 + dx, round(drop(z0 + 2 + dz)), z0 + 2 + dz, 'glass')
    for n in range(3, 6):
        z = cz + n * 6
        for x in (12, 28):
            top = round(drop(z))
            if top > 3:
                k.set(x, 1, z, 'waxed_cut_copper').fill(x, 2, z, x, top, z, POLE).set(x, top + 1, z, BULB)
    # The roll, a red line wound through the cream on both its faces, ticket after ticket round its edge.
    def paper(x, y, z):
        d, a = math.hypot(y - cy, z - cz), math.atan2(y - cy, z - cz)
        if x in (13, 27):
            return RED if (d + a / math.tau * 3.4) % 3.4 < 1.0 else {CREAM: 5, 'white_terracotta': 1}
        return 'gray_wool' if (a + math.pi) * r % 6 < 0.8 and x % 2 else RED if x in (14, 26) else CREAM
    shell(k, (13, 0, 1, 27, 26, 29), lambda x, y, z: math.hypot(y - cy, z - cz) <= r, paper)
    # Its spindle and the stand it hangs in, like tape on a desk.
    k.pipe([(7, cy, cz), (33, cy, cz)], BRASS, r=1)
    for x, out in ((8, -1), (32, 1)):
        k.wheel(x, cy, cz, 3, 'x', 'gold_block', BRASS, hub='gold_block')
        for side in (-1, 1):
            for w in (0, 1):
                k.line((x - out * w, 0, cz + side * 10), (x - out * w, cy + 1, cz + side * 1.5), 'waxed_oxidized_cut_copper')
        k.fill(x - 1, 0, cz - 12, x + 1, 1, cz + 12, 'waxed_cut_copper').fill(x - 1, 2, cz - 1, x + 1, 2, cz + 1, 'waxed_cut_copper')
        k.fill(x, 5, cz - 5, x, 5, cz + 5, 'waxed_oxidized_cut_copper').set(x, cy + 4, cz, BULB)
    # Floors.
    k.floor(14, 8, 26, 22, 0, BOARDS, 'dark_oak_planks')
    for y, half in ((7, 11), (14, 12), (20, 9)):
        for x in range(14, 27):
            for z in range(cz - half - 1, cz + half + 2):
                if math.hypot(y - cy, z - cz) <= r - 1:
                    k.set(x, y, z, BOARDS if (x - 14) % 4 else 'stripped_dark_oak_log[axis=z]')
    # The front: the ticket window under the bulge of the roll and a door beside it.
    k.fill(15, 1, 22, 25, 5, 27, 'air')
    for y in range(1, 6):
        for x in range(14, 27):
            z = 23
            k.set(x, y, z, POLE if x in (14, 18, 26) else BOARDS if y in (1, 5) or x < 18 else 'glass_pane')
    k.fill(19, 1, 23, 25, 1, 23, 'spruce_planks').fill(19, 2, 24, 25, 2, 24, 'spruce_slab[type=bottom]').fill(21, 2, 23, 22, 2, 23, 'air').fill(19, 1, 24, 25, 1, 24, 'spruce_stairs[facing=north,half=top]')
    k.fill(15, 1, 23, 17, 3, 23, 'air').door(16, 1, 23, 'south', 'spruce_door', double=False, opened=True).fill(15, 1, 23, 15, 4, 23, POLE).set(17, 1, 23, POLE).set(17, 2, 23, POLE).set(17, 3, 23, POLE).fill(15, 4, 23, 17, 4, 23, BOARDS)
    k.set(16, 3, 23, 'glass_pane')
    for x in range(14, 27):
        k.soft(x, 6, 24, 'red_wool' if x % 2 else 'white_wool').soft(x, 5, 25, 'red_wool' if x % 2 else 'white_wool')
        if x % 3 == 2:
            k.set(x, 4, 25, BULB)
    # The office: a counter with three tills, rolls on a rack, the safe, five coats and an empty hook.
    k.fill(19, 1, 21, 25, 1, 21, 'spruce_slab[type=top]')
    for x, what in ((19, 'note_block'), (20, 'bell[attachment=floor,facing=south]'), (22, 'note_block'), (23, 'candle[candles=2,lit=true]'), (25, 'note_block')):
        k.set(x, 2, 21, what)
    for x in (20, 23, 25):
        k.chair(x, 1, 19, 'south')
    for x in range(17, 26, 2):
        for y in (1, 2, 3):
            k.set(x, y, 9 if y < 3 else 8, 'stripped_birch_log[axis=z]').set(x + 1, y, 9 if y < 3 else 8, 'dark_oak_fence' if y < 3 else 'spruce_planks')
    k.set(26, 1, 14, 'iron_block').set(26, 2, 14, 'iron_block').set(26, 1, 15, 'iron_door[facing=west,half=lower]').set(26, 2, 15, 'iron_door[facing=west,half=upper]').set(26, 1, 16, 'iron_block').set(26, 2, 16, 'iron_block').fill(26, 3, 14, 26, 3, 16, 'iron_block')
    k.set(20, 6, 15, 'iron_chain[axis=y]').set(20, 5, 15, 'lantern[hanging=true]').set(23, 6, 20, 'lantern[hanging=true]')
    k.rug(18, 12, 24, 17, 1, 'red', 'white')
    # Up through the crew's room with its six bunks to the counting room and the loft under the first ticket.
    k.flight(14, 1, 11, 'south', 7, 1, 'spruce_stairs', under='spruce_planks', head=3)
    k.air(14, 7, 13, 14, 7, 18).rail([(15, 12), (15, 18)], 8, 'spruce_fence')
    k.set(14, 7, 18, 'spruce_planks')
    for i, (x, z, way) in enumerate(((17, 6, 'north'), (19, 6, 'north'), (21, 6, 'north'), (23, 6, 'north'), (17, 24, 'south'), (19, 24, 'south'))):
        k.bed(x, 8, z, way, 'red' if i < 5 else 'white').set(x + 1, 8, z + (-1 if way == 'north' else 1), 'barrel[facing=up]')
        k.set(x + 1, 9, z + (-1 if way == 'north' else 1), 'candle[candles=1,lit=%s]' % str(i < 5).lower())
    k.table(18, 8, 14, 5, 2, 'spruce', chairs='spruce_stairs')
    for i, x in enumerate((18, 19, 20, 21, 22)):
        k.set(x, 9, 14 + i % 2, ['flower_pot', 'cake', 'candle[candles=3,lit=true]', 'flower_pot', 'flower_pot'][i])
    k.stove(26, 8, 22, 'west', pipe=3).set(23, 8, 25, 'crafting_table')
    k.flight(26, 8, 12, 'south', 7, 1, 'spruce_stairs', under=None, head=4)
    k.air(26, 14, 14, 26, 14, 18).rail([(25, 13), (25, 18)], 15, 'spruce_fence')
    k.set(26, 14, 19, 'spruce_planks')
    # Counting: stubs in heaps, five full racks and one that has one stub in it.
    for i in range(6):
        k.fill(15 + i * 2, 15, 4, 15 + i * 2, 17 if i < 5 else 15, 4, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]' if i < 5 else 'chiseled_bookshelf[facing=south,slot_0_occupied=true]')
        k.set(16 + i * 2, 15, 4, 'stripped_dark_oak_log[axis=y]').set(16 + i * 2, 16, 4, 'dark_oak_fence')
    k.desk(16, 15, 9, 'south', 3).desk(21, 15, 9, 'south', 3)
    gear(k, 20, 17, 23, 3, 'z', 'waxed_copper_block', 'gold_block')
    k.fill(17, 15, 24, 23, 15, 24, 'polished_deepslate').fill(17, 16, 24, 17, 18, 24, 'piston[facing=up]').fill(23, 16, 24, 23, 18, 24, 'piston[facing=up]').fill(18, 19, 24, 22, 19, 24, 'white_wool')
    k.rubble(17, 20, 3, ['white_carpet', 'red_carpet', 'white_carpet'], y=15, h=1).loot(23, 15, 21, 'west', kind='barrel')
    k.set(20, 19, 15, 'lantern[hanging=true]').set(17, 19, 8, 'lantern[hanging=true]')
    k.flight(14, 15, 11, 'south', 6, 1, 'spruce_stairs', under='spruce_planks', head=4)
    k.air(14, 20, 13, 14, 20, 17).rail([(15, 12), (15, 17)], 21, 'spruce_fence')
    k.crates(21, 21, 9, n=9, spread=4).crates(17, 21, 19, n=6, spread=3).loot(25, 21, 15, 'west').set(23, 23, 12, 'lantern[hanging=true]')
    k.note(24, 21, 18, 'The Sixth', 'The roll goes up through the ceiling here and comes out as tickets. Five of the six on the strip are punched. We counted from both ends.',
           'If you go out by the hatch you can walk down them. We all have. It takes six tickets to reach the gate and everybody slows down on the first one.', facing='north')
    k.ladder(20, 15, 21, 25, 'south', back='stripped_dark_oak_log[axis=y]').set(20, 25, 14, 'red_wool')
    # On top: a rail, a pennant and bulbs, and the way down the tickets.
    for x in range(14, 27, 2):
        k.set(x, 25, 10, BULB if x % 4 == 0 else BRASS)
    for z in range(11, 15):
        for x in (14, 26):
            k.set(x, 25 + (z > 12), z, 'spruce_fence')
    k.fill(20, 25, 12, 20, 34, 12, 'spruce_fence').set(20, 35, 12, BULB)
    for i in range(5):
        k.fill(21 + i, 33 - i // 2 - (1 if i < 3 else 0), 12, 21 + i, 34 - (i + 1) // 2, 12, 'red_wool' if i % 2 == 0 else 'white_wool')
    # The queue doubles back three times under the tickets.
    for i, z in enumerate((29, 33, 37, 41)):
        rope(k, 14, 26, z, (23, 25) if i % 2 == 0 else (15, 17))
    for x in (13, 27):
        for z in range(29, 42):
            if z not in (29, 33, 37, 41) and not (x == 27 and z in (39, 40)):
                k.soft(x, 1, z, 'crimson_slab[type=bottom]')
    k.path([(20, 60), (20, 50), (24, 42)], 3, 'dirt_path')
    # The gate that opens on nothing, with the name in bulbs.
    for x in (11, 12, 28, 29):
        k.fill(x, 0, 57, x, 9, 58, {'waxed_oxidized_cut_copper': 3, 'waxed_weathered_cut_copper': 1})
        k.fill(x, 0, 56, x, 1, 59, 'cc:candy_rock')
    for x in (11.5, 28.5):
        k.ball(x, 11, 57.5, 1.6, 'gold_block')
    for x in range(13, 28):
        k.fill(x, 7, 57, x, 13, 57, RED).fill(x, 7, 58, x, 7, 58, 'gold_block').fill(x, 13, 58, x, 13, 58, 'gold_block')
    letters(k, 'FAIR', 20, 12, 58, 'south', BULB, board='black_concrete')
    letters(k, 'EXIT', 20, 12, 57, 'north', CREAM, board=RED)
    k.fill(13, 1, 57, 14, 5, 57, 'iron_bars').fill(26, 1, 57, 27, 5, 57, 'iron_bars').fill(13, 6, 57, 27, 6, 57, 'waxed_oxidized_cut_copper')
    # The yard: a height board, a toffee cart, benches, bulb trees and what people drop.
    k.fill(5, 0, 46, 5, 1, 46, 'spruce_planks').fill(5, 1, 46, 5, 6, 46, 'yellow_concrete').set(5, 5, 46, 'white_concrete').set(6, 4, 46, 'spruce_slab[type=top]').set(7, 4, 46, 'spruce_slab[type=top]').set(5, 7, 46, 'black_wool').set(5, 3, 46, 'red_concrete')
    k.fill(33, 1, 36, 36, 1, 37, 'spruce_planks').fill(33, 2, 36, 36, 2, 36, 'red_wool').set(34, 2, 37, 'cauldron').set(36, 2, 37, 'candle[candles=4,lit=true]').fill(33, 2, 37, 33, 4, 37, 'spruce_fence').fill(36, 3, 36, 36, 4, 36, 'spruce_fence')
    for x in range(32, 38):
        k.fill(x, 5, 35, x, 5, 38, 'red_wool' if x % 2 else 'white_wool')
    k.set(32, 1, 36, 'spruce_trapdoor[facing=west,open=true]').set(37, 1, 36, 'spruce_trapdoor[facing=east,open=true]')
    k.bench(6, 1, 34, 'east', 3).bench(6, 1, 40, 'east', 3).bench(34, 1, 48, 'west', 3)
    bulb_tree(k, 5, 27)
    bulb_tree(k, 35, 28, 7)
    bulb_tree(k, 34, 54, 6)
    festoon(k, (12, 10, 57), (12, 13, 40), 3)
    festoon(k, (28, 10, 57), (28, 13, 40), 3)
    k.scatter(2, 24, 38, 60, 1, ['white_carpet', 'red_carpet'], 0.03, on=('sawdust', 'dirt_path', 'coarse_dirt'))
    k.note(17, 1, 26, 'Till Roll', 'Six tickets in the postcard. One each. They were taped to the back, which seemed rude to leave. We bought them from the window and the window sold them back.',
           'Six stubs now. The count is right. Nobody has said what the sixth is for, and we keep on being six.', facing='south')
    k.stand(24, 1, 18, yaw=0, look='footlight')
    footing(k, YARD)
    k.done()


def gallery(c):
    b = c.build('fairground_shooting_gallery', (51, 46, 50), 'the shooting gallery: nobody runs it, the ducks go round anyway and anything you hit pays out into the tray. '
                'The one at the back has been growing the longest. It is as big as a house, it is wound up and it has been hit once')
    k = Craft(b)
    k.ground(YARD, edge=5)
    # The works at the back: a long low house whose front is the painted sky the ducks go across.
    k.fill(6, 0, 4, 44, 0, 22, BOARDS)
    k.wall(6, 4, 44, 4, 1, 12, 'north', {'spruce_planks': 4, 'stripped_spruce_wood': 1}, pier='dark_oak_log[axis=y]', every=6, plinth='cc:candy_rock', cornice='dark_oak_stairs')
    k.wall(6, 4, 6, 22, 1, 12, 'west', {'spruce_planks': 4, 'stripped_spruce_wood': 1}, pier='dark_oak_log[axis=y]', every=6, plinth='cc:candy_rock', cornice='dark_oak_stairs')
    k.wall(44, 4, 44, 22, 1, 12, 'east', {'spruce_planks': 4, 'stripped_spruce_wood': 1}, pier='dark_oak_log[axis=y]', every=6, plinth='cc:candy_rock', cornice='dark_oak_stairs')
    for i in range(6):
        for x in range(8 + i * 6, 13 + i * 6):
            k.fill(x + (i > 2) + 0, 3, 4, x + (i > 2), 10, 4, RED if i % 2 else CREAM)
    for x in (6, 44):
        for i in range(3):
            k.fill(x, 3, 5 + i * 6, x, 10, 8 + i * 6, CREAM if i % 2 else RED)
    for x in (15, 34):
        k.window(x, 5, 4, 'north', 3, 3, 'glass_pane', sill='dark_oak_stairs', lintel='dark_oak_slab[type=top]')
    sky = ['light_blue_concrete', 'light_blue_wool']
    k.fill(5, 1, 22, 45, 14, 22, sky)
    for x, y, r in ((12, 12, 2.4), (15, 11, 1.8), (31, 12, 2.0), (34, 12, 1.6)):
        each(k, (x - 3, y - 1, 22, x + 3, y + 2, 22), lambda a, h, z, x=x, y=y, r=r: 'white_concrete' if math.hypot(a - x, (h - y) * 1.5) <= r else None)
    # Three rows of water with ducks on. Every row goes the other way and one duck in each has been put down.
    for row, (y, z) in enumerate(((1, 25), (5, 24), (9, 23))):
        water = ('blue_concrete', 'light_blue_terracotta', 'cyan_concrete')[row]
        for x in range(5, 46):
            k.fill(x, y, z, x, y + (1 if (x + row * 2) % 5 in (1, 2, 3) else 0), z, water)
            if z < 25:
                k.fill(x, 1, z, x, y - 1, z, 'stripped_spruce_log[axis=y]' if x % 6 == 0 else 'spruce_planks')
        for n, x in enumerate(range(8 + row * 2, 40, 7)):
            way = 1 if row % 2 == 0 else -1
            hit = n == (3, 1, 4)[row]
            if hit:
                k.fill(x - 1, y + 2, z, x + 2, y + 2, z, 'yellow_terracotta')
                continue
            duck = [(-2, 1), (-2, 2), (-1, 1), (0, 1), (1, 1), (-1, 2), (0, 2), (1, 2), (1, 3), (0, 3), (1, 4)] if row < 2 else [(-1, 1), (0, 1), (1, 1), (0, 2), (1, 2)]
            for u, v in duck:
                k.set(x + u * way, y + v, z, 'yellow_concrete')
            k.set(x + 2 * way, y + (3 if row < 2 else 2), z, 'orange_concrete')
            if row < 2:
                k.set(x + way, y + 4, z, 'yellow_concrete')
    for x in (10, 25, 40):
        for u in range(-1, 2):
            for v in range(-1, 2):
                k.set(x + u, 16 + v, 22, 'target' if u == v == 0 else 'red_concrete' if abs(u) + abs(v) == 1 else 'white_concrete')
        k.set(x, 14, 22, 'iron_block').fill(x, 15, 21, x, 17, 21, 'iron_bars')
    # The roof is painted as a pond with a wave along every edge, so the duck floats.
    k.fill(6, 13, 4, 44, 13, 21, {'light_blue_terracotta': 3, 'cyan_terracotta': 5, 'blue_concrete': 1})
    for x in range(5, 46):
        for z in (3, 22):
            k.set(x, 13, z, 'cyan_concrete').set(x, 14, z, ('cyan_concrete' if x % 6 in (1, 2, 3) else 'air') if z == 3 else 'light_blue_concrete')
            if z == 3 and x % 6 == 2:
                k.set(x, 15, z, 'white_concrete')
    for z in range(4, 22):
        for x in (5, 45):
            k.set(x, 13, z, 'cyan_concrete').set(x, 14, z, 'cyan_concrete' if z % 6 in (1, 2, 3) else 'air')
            if z % 6 == 2:
                k.set(x, 15, z, 'white_concrete')
    # The duck: a tin body with a seam of rivets, a head that looks along the midway and a key in its back.
    bx, by, bz = 22, 21, 12
    def body(x, y, z):
        u = (x - bx) / 17.0
        lift = 7 * max(0.0, (-u - 0.45)) ** 1.2 * 2.2
        return y >= 13 and u * u + ((y - by - lift) / (9.0 - 3.2 * max(0.0, -u - 0.2))) ** 2 + ((z - bz) / (8.6 - 4.0 * max(0.0, -u - 0.3))) ** 2 <= 1.0
    def tin(x, y, z):
        if x % 8 == 0 and (y + z) % 3 == 0:
            return 'gold_block'
        return 'orange_concrete' if x % 8 == 0 else {'yellow_concrete': 6, 'yellow_terracotta': 1, 'yellow_wool': 2}
    shell(k, (4, 13, 3, 41, 36, 21), body, tin)
    hx, hy = 35, 34
    shell(k, (26, 25, 4, 43, 42, 20), lambda x, y, z: math.dist((x, y, z), (hx, hy, bz)) <= 7.2 or y < hy and math.hypot(x - 33, z - bz) <= 5.2 and y >= 26, {'yellow_concrete': 6, 'yellow_wool': 2, 'yellow_terracotta': 1})
    k.fill(29, 22, 9, 36, 27, 15, 'air')
    each(k, (39, 29, 6, 50, 36, 18), lambda x, y, z: 'orange_concrete' if abs(z - bz) <= 4.4 - (x - 41) * 0.42 and 31 - (x > 46) <= y <= 33 + (x < 45) and k.empty(x, y, z) and x >= 41 else None)
    k.fill(41, 32, 9, 48, 32, 15, 'red_concrete')
    each(k, (41, 32, 6, 50, 32, 18), lambda x, y, z: 'red_concrete' if abs(z - bz) <= 3.4 - (x - 41) * 0.42 else 'air' if k.get(x, y, z) == 'red_concrete' else None)
    for z, s in ((5, -1), (19, 1)):
        for u in range(-2, 3):
            for v in range(-2, 3):
                if math.hypot(u, v) <= 2.3:
                    for d in range(0, 4):
                        if k.get(37 + u, 36 + v, z - s * d) and 'yellow' in k.get(37 + u, 36 + v, z - s * d):
                            k.set(37 + u, 36 + v, z - s * d, 'white_concrete' if math.hypot(u, v) > 1.5 else 'black_stained_glass')
                            break
    # A wing on each flank, and a target painted over the near one with a hole in the middle of it.
    for z0, step in ((21, -1), (3, 1)):
        for x in range(10, 31):
            for y in range(15, 30):
                for d in range(0, 7):
                    z = z0 + step * d
                    if k.get(x, y, z) and body(x, y, z):
                        q = math.hypot(x - 21, (y - 21))
                        if step == -1 and q <= 5.6:
                            k.set(x, y, z, 'air' if q < 1.3 else 'red_concrete' if int(q) % 2 == 1 else 'white_concrete')
                        elif ((x - 19) / 9.5) ** 2 + ((y - 20.5) / 5.5) ** 2 > 0.8 and ((x - 19) / 9.5) ** 2 + ((y - 20.5) / 5.5) ** 2 < 1.12 and step == 1:
                            k.set(x, y, z, 'orange_concrete')
                        break
    for x, y in ((25, 24), (15, 18)):
        for d in range(0, 7):
            if k.get(x, y, 21 - d):
                k.set(x, y, 21 - d, 'black_concrete')
                break
    k.fill(19, 29, 11, 19, 34, 11, BRASS).set(19, 30, 11, 'gold_block')
    for s in (-1, 1):
        for i in range(48):
            a = math.tau * i / 48
            k.set(19 + s * 4.2 + math.cos(a) * 3.4, 38 + math.sin(a) * 3.4, 11, 'gold_block' if i % 12 else BRASS)
    k.fill(17, 35, 11, 21, 36, 11, BRASS)
    # The works inside: the cogs that drive the rows, a boiler for the organ, a bench where ducks are mended, and the pipe out to the tray.
    k.fill(7, 1, 5, 43, 11, 21, 'air').fill(7, 12, 5, 43, 12, 21, BOARDS)
    each(k, (8, 13, 4, 37, 15, 20), lambda x, y, z: BOARDS if body(x, y, z) and k.empty(x, y, z) else None)
    k.beams(7, 5, 43, 21, 11, 'dark_oak_log', every=5, axis='z')
    for x, y, r in ((14, 5, 4), (22, 6, 3), (28, 5, 3), (35, 5, 4)):
        gear(k, x, y, 19, r, 'z', 'waxed_cut_copper', 'gold_block')
        k.fill(x, y, 18, x, y, 21, 'iron_block')
    for x in range(8, 43):
        k.soft(x, 1, 19, 'smooth_stone_slab[type=bottom]')
    k.tank(39, 9, 1, 7, 2, 'waxed_copper_block', band='gold_block', every=3).pipe([(39, 9, 9), (39, 10, 9), (30, 10, 9), (30, 10, 21)], 'waxed_cut_copper', joint='gold_block')
    k.table(10, 1, 7, 5, 2, 'spruce')
    k.set(10, 2, 7, 'yellow_concrete').set(11, 2, 7, 'yellow_concrete').set(12, 2, 7, 'orange_concrete').set(14, 2, 8, 'lantern').set(12, 2, 8, 'grindstone[face=floor,facing=north]').chair(12, 1, 10, 'north')
    k.fill(18, 1, 5, 24, 3, 5, 'barrel[facing=south]').fill(20, 2, 5, 22, 3, 5, 'crafting_table')
    for i in range(6):
        k.set(26 + i, 1 + i % 2, 6, 'yellow_concrete').set(26 + i, 1, 6, 'yellow_terracotta')
    for x in (12, 24, 36):
        k.set(x, 11, 12, 'dark_oak_log[axis=z]').set(x, 10, 12, 'lantern[hanging=true]')
    k.air(43, 1, 10, 45, 3, 11).fill(45, 4, 9, 45, 4, 12, 'dark_oak_planks').air(5, 1, 14, 6, 3, 15).fill(5, 4, 13, 5, 4, 16, 'dark_oak_planks')
    # Up into the belly: the prizes that were never won, on shelves round the clockwork.
    k.flight(34, 1, 15, 'west', 15, 2, 'spruce_stairs', under=None, rail='spruce_fence', head=4)
    k.rail([(22, 14), (28, 14), (28, 17), (22, 17)], 16, 'spruce_fence')
    for i in range(72):
        a = i * 0.3
        k.set(19 + math.cos(a) * 2.2, 17 + i * 0.14, 11 + math.sin(a) * 2.2, 'waxed_copper_block')
    k.fill(19, 16, 11, 19, 29, 11, 'iron_block').fill(17, 15, 9, 21, 15, 13, 'polished_deepslate')
    colours = ['pink', 'lime', 'light_blue', 'yellow', 'orange', 'magenta', 'white', 'red']
    for i, x in enumerate(range(17, 31, 2)):
        for z, way in ((6, 'south'), (18, 'north')):
            if k.empty(x, 16, z) and k.empty(x, 17, z):
                plush(k, x, 16, z, way, colours[(i + z) % 8])
    k.set(24, 16, 8, 'barrel[facing=up]').set(24, 17, 8, 'lantern').set(19, 16, 17, 'barrel[facing=up]').set(19, 17, 17, 'lantern').set(29, 16, 12, 'barrel[facing=up]').set(29, 17, 12, 'lantern')
    k.loot(15, 16, 13, 'east').set(15, 16, 10, 'yellow_wool').set(15, 17, 10, 'orange_wool')
    # The neck and the head, where somebody kept the score out of its eyes.
    k.ladder(33, 8, 16, 32, 'south', back='yellow_concrete').air(33, 16, 9, 33, 30, 9)
    each(k, (28, 31, 5, 42, 31, 19), lambda x, y, z: BOARDS if k.empty(x, y, z) and math.dist((x, y, z), (hx, hy, bz)) < 7 else None)
    k.set(33, 31, 8, 'ladder[facing=south]').set(33, 32, 8, 'ladder[facing=south]').air(33, 33, 8, 33, 34, 8)
    k.chair(37, 32, 12, 'east', 'dark_oak_stairs').set(39, 32, 12, 'spruce_fence').set(39, 33, 12, 'heavy_weighted_pressure_plate').set(35, 32, 16, 'barrel[facing=up]').set(35, 33, 16, 'candle[candles=3,lit=true]').set(34, 32, 16, 'bookshelf')
    k.set(35, 40, 12, 'iron_chain[axis=y]').set(35, 39, 12, 'lantern[hanging=true]').loot(30, 32, 12, 'east')
    k.note(31, 32, 15, 'What It Counts', 'You can see the whole counter from the left eye. Somebody sat here with a bell. There is a groove in the floor where the chair goes.',
           'The big one was hit once, in the middle, by nobody we know. It has not gone down. It has been turning its head since, about a hand a day.', facing='north')
    # The range, and the stall people shoot from.
    for x in (4, 46):
        for z in range(23, 40):
            k.fill(x, 1, z, x, 3 + (z > 30), z, POLE if z % 4 == 3 else ('red_wool' if z % 2 else 'white_wool'))
        for z in range(23, 40, 4):
            k.fill(x, 1, z, x, 6, z, POLE).set(x, 7, z, BULB)
    for x in range(4, 47):
        k.set(x, 0, 36, RED if x % 2 else CREAM)
        k.fill(x, 1, 38, x, 1, 38, RED if x // 2 % 2 else CREAM).set(x, 2, 38, 'spruce_slab[type=bottom]')
        if x % 5 == 2:
            k.set(x, 3, 38, 'lightning_rod[facing=north]').set(x, 3, 37, 'lightning_rod[facing=north]')
        for z in range(36, 46):
            y = 10 - (z - 36) // 2
            k.set(x, y, z, 'red_wool' if x // 2 % 2 else 'white_wool')
        k.set(x, 11, 35, 'gold_block' if x % 3 else BULB).set(x, 4, 46, 'red_wool' if x % 4 in (0, 1) else 'air').set(x, 5, 46, 'red_wool' if x // 2 % 2 else 'white_wool')
        k.fill(x, 10, 36, x, 11, 36, 'red_wool' if x // 2 % 2 else 'white_wool')
    k.air(24, 1, 38, 26, 2, 38).set(24, 1, 38, 'spruce_fence_gate[facing=south,open=true]').set(26, 1, 38, 'spruce_fence_gate[facing=south,open=true]')
    for x in (4, 18, 32, 46):
        k.fill(x, 1, 38, x, 9, 38, POLE).fill(x, 1, 45, x, 5, 45, POLE)
    for i, x in enumerate(range(6, 46, 3)):
        k.set(x, 8, 38, 'iron_chain[axis=y]').set(x, 9, 38, 'iron_chain[axis=y]')
        k.set(x, 7, 38, colours[i % 8] + '_wool').set(x, 6, 38, colours[i % 8] + '_wool').set(x, 6, 39, 'polished_blackstone_button[face=wall,facing=south]')
    for x in range(6, 46, 6):
        k.set(x, 3, 45, BULB) if x not in (18,) else None
    # The tray: what the big pipe pays out, with nobody to take it.
    k.pipe([(30, 10, 22), (30, 10, 34), (40, 10, 34), (40, 4, 34)], 'waxed_cut_copper', joint='gold_block', every=6)
    k.fill(37, 1, 33, 43, 1, 38, 'waxed_cut_copper').fill(38, 2, 34, 42, 2, 38, 'air').fill(37, 2, 33, 43, 2, 33, 'waxed_cut_copper').fill(37, 2, 33, 37, 2, 38, 'waxed_cut_copper').fill(43, 2, 33, 43, 2, 38, 'waxed_cut_copper')
    k.set(40, 2, 34, 'gold_block').set(39, 2, 35, 'raw_gold_block').set(41, 2, 34, 'gold_block').set(41, 2, 36, 'light_weighted_pressure_plate').loot(40, 2, 38, 'south', kind='barrel').set(39, 2, 37, 'raw_gold_block')
    k.set(20, 3, 38, 'bell[attachment=floor,facing=south]')
    k.note(22, 1, 41, 'High Score', 'Nobody runs this stall. The ducks go round anyway. We hit eleven. A bell went and something dropped into the tray. We have not found out what it was paying for.',
           'Day 4. Hit all twelve. The tray was full. The ducks looked up.', facing='south')
    k.stand(27, 1, 36, yaw=180, look='footlight')
    for x, z in ((2, 44), (48, 44), (2, 24), (48, 24)):
        k.disc(x, 0, z, 1.6, YARD).lamp(x, 1, z, 6, post=POLE, light=BULB, foot='cc:candy_rock')
    k.bench(10, 1, 48, 'north', 4).bench(34, 1, 48, 'north', 4)
    k.scatter(2, 24, 48, 48, 1, ['white_carpet', 'yellow_carpet', 'red_carpet'], 0.025, on=('sawdust', 'dirt_path', 'coarse_dirt'))
    footing(k, YARD)
    k.done()


def mirror_house(c):
    b = c.build('fairground_mirror_house', (47, 47, 49), 'the house of mirrors: the maze is the same size every time you look and is a different shape, and the way out is always where you came in. '
                'The house stands on its own reflection, roof to the ground, and it is not certain which of the two was built')
    k = Craft(b)
    plane, x0, x1, z0, z1 = 23, 9, 37, 9, 33
    cx, cz = 23, 21
    # The upright house first, outside only: canvas walls with brass piers, a pitched roof with dormers, a turret on every corner and a stack.
    def bay(x, y, z, out):
        k.window(x, y + 2, z, out, 3, 4, 'light_blue_stained_glass_pane', sill='dark_oak_stairs', lintel='dark_oak_stairs')
    for a, b_, out in (((x0, z0), (x1, z0), 'north'), ((x0, z1), (x1, z1), 'south'), ((x0, z0), (x0, z1), 'west'), ((x1, z0), (x1, z1), 'east')):
        k.wall(a[0], a[1], b_[0], b_[1], plane + 1, 9, out, 'white_terracotta', pier=BRASS, every=7, course='dark_oak_stairs', cornice='dark_oak_stairs', window=lambda x, y, z, bay_, out=out: bay(x, y, z, out))
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            for y in range(plane + 1, plane + 10):
                if k.get(x, y, z) == 'white_terracotta':
                    k.set(x, y, z, striped(x // 2))
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            for y in range(plane + 1, plane + 10):
                if k.get(x, y, z) == 'white_terracotta':
                    k.set(x, y, z, striped(z // 2))
    k.gable(x0, z0, x1, z1, plane + 10, 'dark_oak_stairs', 'dark_oak_planks', axis='x', over=1, ridge='gold_block', trim='waxed_cut_copper_stairs')
    for z, out in ((z1 - 2, 'south'), (z0 + 2, 'north')):
        s = 1 if out == 'south' else -1
        for x in (16, 30):
            k.fill(x - 2, plane + 11, z, x + 2, plane + 14, z, RED).fill(x - 1, plane + 12, z, x + 1, plane + 14, z, 'light_blue_stained_glass')
            k.gable(x - 2, min(z, z - s * 5), x + 2, max(z, z - s * 5), plane + 15, 'waxed_cut_copper_stairs', RED, axis='z', over=1)
            k.fill(x - 2, plane + 11, z - s, x - 2, plane + 14, z - s * 4, RED).fill(x + 2, plane + 11, z - s, x + 2, plane + 14, z - s * 4, RED)
    for x in (x0, x1):
        for z in (z0, z1):
            for y in range(plane + 1, plane + 13):
                k.disc(x, y, z, 3, 'gold_block' if y in (plane + 12,) else striped(y // 2) if y % 6 else BRASS, inner=3).disc(x, y, z, 2, 'air')
            for a in range(4):
                dx, dz = ((3, 0), (-3, 0), (0, 3), (0, -3))[a]
                k.fill(x + dx, plane + 5, z + dz, x + dx, plane + 8, z + dz, 'light_blue_stained_glass')
            k.spire(x, z, plane + 13, 3.8, 10, 'waxed_oxidized_cut_copper', tip=None)
    k.fill(22, plane + 18, 17, 24, plane + 23, 18, 'bricks')
    for x in (x0, x1):
        each(k, (x, plane + 11, cz - 5, x, plane + 20, cz + 5), lambda a, y, z: 'light_blue_stained_glass' if math.hypot(y - plane - 15, z - cz) <= 2.4 else 'gold_block' if math.hypot(y - plane - 15, z - cz) <= 3.4 else None)
        for z in (cz - 7, cz + 7):
            k.fill(x, plane + 11, z, x, plane + 15, z, BRASS)
    reflect(k, plane, lowest=1)
    # Where the two meet: a sheet of still light all round.
    for x in range(x0 - 4, x1 + 5):
        for z in range(z0 - 4, z1 + 5):
            corner = min(math.hypot(x - a, z - q) for a in (x0, x1) for q in (z0, z1)) <= 4.2
            if x0 - 1 <= x <= x1 + 1 and z0 - 1 <= z <= z1 + 1 or corner:
                edge = not (x0 < x < x1 and z0 < z < z1)
                k.set(x, plane, z, 'sea_lantern' if edge and (x + z) % 3 == 0 else 'light_blue_stained_glass' if edge else {'white_concrete': 3, 'smooth_quartz': 1} if (x + z) % 2 else 'black_concrete')
    # The ground, cut in chequers under it, with the lower ridge and the four lower spires standing in it.
    k.ground(YARD, edge=6)
    for x in range(8, 39):
        for z in range(8, 35):
            if math.hypot((x - cx) / 16.0, (z - cz) / 14.0) < 1:
                k.set(x, 0, z, 'black_concrete' if (x + z) % 2 else 'white_concrete')
    for x in (x0, x1):
        for z in (z0, z1):
            k.disc(x, 0, z, 2.4, 'cc:candy_rock').set(x, 1, z, 'waxed_oxidized_cut_copper').set(x, 2, z, 'waxed_oxidized_cut_copper')
    # The lower loft: the way in goes under the eaves and through the shingles at the foot.
    lo = 2
    for y in range(1, 14):
        half = max(3, y - 1)
        for x in range(x0 + 1, x1):
            for z in range(cz - half + 1, cz + half):
                k.set(x, y, z, 'air')
            if y <= 3:
                k.set(x, y, cz - 3, 'dark_oak_planks').set(x, y, cz + 3, 'dark_oak_planks')
        for x in (x0, x1):
            k.fill(x, y, cz - half, x, y, cz + half, 'dark_oak_planks')
    k.fill(x0, 0, cz - 3, x1, 0, cz + 3, BOARDS)
    k.arch(cx, 1, cz + 3, 'south', 3, 3, depth=1, trim='gold_block', key=BULB)
    k.fill(cx - 2, 4, cz + 4, cx + 2, 4, cz + 4, 'waxed_cut_copper').set(cx - 2, 1, cz + 4, BRASS).set(cx + 2, 1, cz + 4, BRASS).set(cx - 2, 2, cz + 4, BULB).set(cx + 2, 2, cz + 4, BULB)
    k.path([(cx, cz + 5), (cx - 2, 38), (cx, 47)], 3, 'dirt_path')
    # What a loft keeps, kept on its ceiling. The lamp stands up from the floor.
    k.fill(x0 + 1, 13, cz - 11, x1 - 1, 13, cz + 11, BOARDS)
    for x, z, what in ((13, 16, 'chest[facing=south]'), (15, 25, 'barrel[facing=down]'), (16, 25, 'barrel[facing=east]'), (31, 17, 'bookshelf'), (32, 17, 'bookshelf'), (33, 26, 'hay_block'), (12, 24, 'jukebox'), (28, 25, 'composter')):
        k.set(x, 12, z, what)
    k.table(27, 12, 17, 3, 1, 'dark_oak').set(27, 12, 17, 'dark_oak_stairs[facing=west]').set(29, 12, 17, 'dark_oak_stairs[facing=east]').set(28, 12, 17, 'dark_oak_slab[type=bottom]').set(28, 11, 17, 'flower_pot')
    for x in (13, 33):
        k.fill(x, 1, cz, x, 3, cz, 'iron_chain[axis=y]').set(x, 4, cz, 'dark_oak_fence')
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k.set(x + dx, 4, cz + dz, 'dark_oak_fence').set(x + dx, 5, cz + dz, 'lantern')
    k.flight(27, 1, cz - 1, 'west', 13, 3, 'dark_oak_stairs', under=None, rail='dark_oak_fence', head=4)
    k.fill(12, 13, cz - 1, 14, 13, cz + 1, BOARDS)
    # The maze fills the lower house from wall to wall. Its furniture is on the ceiling, laid for a party.
    maze_y, gx, gz = 14, 13, 11
    rand = random.Random(57)
    seen, stack, open_ = {(1, 5)}, [(1, 5)], set()
    nx, nz = 6, 5
    seen, stack = {(0, 2)}, [(0, 2)]
    while stack:
        a, q = stack[-1]
        near = [(a + dx, q + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= a + dx < nx and 0 <= q + dz < nz and (a + dx, q + dz) not in seen]
        if not near:
            stack.pop()
            continue
        n = rand.choice(near)
        open_ |= {((a, q), n), (n, (a, q))}
        seen.add(n)
        stack.append(n)
    # Cells three wide. x runs from 12 to 36 and z from 10 to 32 inside the walls.
    ox, oz = 11, 11
    for i in range(nx + 1):
        for j in range(nz + 1):
            X, Z = ox + i * 4, oz + j * 4
            k.fill(X, maze_y, Z, X, maze_y + 3, Z, 'gold_block' if (i + j) % 2 else BRASS).set(X, maze_y + 4, Z, BULB)
            if j < nz and not (0 < i < nx and ((i - 1, j), (i, j)) in open_) and not (i == 0 and j == 2):
                k.fill(X, maze_y, Z + 1, X, maze_y + 3, Z + 3, ['glass', 'light_blue_stained_glass', 'light_gray_stained_glass', 'tinted_glass'][(i * 3 + j) % 4])
            if i < nx and not (0 < j < nz and ((i, j - 1), (i, j)) in open_):
                k.fill(X + 1, maze_y, Z, X + 3, maze_y + 3, Z, ['light_gray_stained_glass', 'glass', 'light_blue_stained_glass', 'glass'][(i + j * 2) % 4])
    for x, z in ((14, 14), (20, 29), (31, 13), (32, 28)):
        k.fill(x, 22, z, x + 2, 22, z + 1, 'dark_oak_slab[type=bottom]').set(x, 21, z, 'candle[candles=2,lit=false]' if False else 'flower_pot').set(x - 1, 22, z, 'dark_oak_stairs[facing=west,half=top]').set(x + 3, 22, z, 'dark_oak_stairs[facing=east,half=top]')
    k.fill(12, 22, 20, 13, 22, 22, 'red_wool').fill(12, 21, 20, 12, 21, 22, 'red_wool')
    # The middle of it, which nobody finds twice, and the stair up through the glass.
    mx, mz = 25, 21
    k.fill(mx - 1, maze_y, mz - 1, mx + 1, maze_y, mz + 1, 'air')
    winding(k, mx, mz, maze_y, plane, 'dark_oak', 'gold_block', turn=2)
    k.rail([(mx - 2, mz - 2), (mx + 2, mz - 2), (mx + 2, mz)], plane + 1, 'dark_oak_fence')
    # Over the light: two rooms that are the same room. One of them has a sixth chair.
    k.fill(x0 + 1, plane + 10, z0 + 1, x1 - 1, plane + 10, z1 - 1, BOARDS).beams(x0 + 1, z0 + 1, x1 - 1, z1 - 1, plane + 9, 'dark_oak_log', every=4, axis='z')
    k.fill(22, plane + 1, z0 + 1, 22, plane + 8, z1 - 1, 'light_blue_stained_glass').fill(22, plane + 1, 19, 22, plane + 4, 23, 'air').fill(22, plane + 5, 18, 22, plane + 5, 24, 'gold_block').fill(22, plane + 1, 18, 22, plane + 5, 18, 'gold_block').fill(22, plane + 1, 24, 22, plane + 5, 24, 'gold_block')
    y = plane + 1
    for s, colour, chairs in ((-1, 'red', 5), (1, 'light_blue', 6)):
        def at(d):
            return 22 + s * d
        inward = 'east' if s < 0 else 'west'
        out = 'west' if s < 0 else 'east'
        k.fill(min(at(6), at(8)), y, 13, max(at(6), at(8)), y, 16, 'dark_oak_slab[type=top]')
        spots = [(9, 13), (9, 14), (9, 16), (5, 13), (5, 16), (5, 14)]
        for n, (d, z) in enumerate(spots[:chairs]):
            k.chair(at(d), y, z, inward if d == 9 else out, 'dark_oak_stairs')
        for n in range(chairs):
            k.set(at(6 + n % 3), y + 1, 13 + n % 4, ['flower_pot', 'candle[candles=1,lit=true]', 'cake'][n % 3])
        k.bed(at(12), y, 28, 'south', colour).set(at(11), y, 29, 'bookshelf').set(at(11), y + 1, 29, 'lantern')
        k.hearth(at(8), y, z1, 'north', 'bricks', top='dark_oak_slab[type=bottom]')
        k.rug(at(6), 18, at(11), 23, y, colour, 'white')
        k.shelves(at(5) if s < 0 else at(9), y, z0 + 1, 'south', 5, 3)
        k.set(at(12), y, 18, 'jukebox').set(at(12), y, 19, 'note_block').set(at(12), y + 1, 18, 'flower_pot')
        k.chandelier(at(7), plane + 8, 21, drop=2, r=1, arm='dark_oak_fence')
    # The loft, the right way up. Everything is where it was in the other, the right way up.
    k.flight(13, y, 26, 'north', 10, 1, 'dark_oak_stairs', under=None, rail='dark_oak_fence', head=3)
    k.air(13, plane + 10, 17, 13, plane + 10, 23)
    ly = plane + 11
    for x, z, what in ((13, 26, 'chest[facing=north]'), (15, 25, 'barrel[facing=up]'), (31, 17, 'bookshelf'), (32, 17, 'bookshelf'), (33, 26, 'hay_block'), (28, 25, 'composter')):
        k.soft(x, ly, z, what)
    k.table(27, ly, 17, 3, 1, 'dark_oak').set(28, ly + 1, 17, 'flower_pot')
    for x in (18, 31):
        k.fill(x, plane + 18, cz, x, plane + 22, cz, 'iron_chain[axis=y]').set(x, plane + 17, cz, 'lantern[hanging=true]')
    k.loot(34, ly, cz, 'west').loot(29, maze_y, 29, 'north', kind='barrel')
    k.note(32, ly, 23, 'Which One', 'We drew the house twice to be sure. The drawing is right both ways up.',
           'If this is the real one then downstairs is the glass. We put a cup on the table down there and went up to see if one was here. It was here. It was still warm.', facing='north')
    k.note(27, maze_y, 24, 'Way Out', 'Everyone found the middle. Nobody found the same middle. Maps do not help. The walls move when you look away, but only a little, and only to be polite.',
           'Left a ticket on the floor at the turn so we would know it. Found it again. It was torn. It was not our tear.', facing='south')
    k.stand(23, maze_y, 24, yaw=0, look='footlight')
    # The yard: props that were put in when it was thought it might fall, a pay box and two mirrors with nothing behind.
    for x, way in ((13, 1), (33, -1)):
        for z in (cz + 9,):
            k.line((x, 1, z + 6), (x + way, 10, z + 1), 'stripped_spruce_log[axis=y]')
            k.set(x, 0, z + 6, 'cc:candy_rock')
    k.fill(15, 1, 42, 18, 1, 42, RED).fill(15, 1, 40, 15, 1, 42, RED).fill(18, 1, 40, 18, 1, 42, RED).fill(15, 2, 42, 18, 2, 42, 'spruce_slab[type=bottom]')
    for px, pz in ((15, 40), (18, 40), (15, 42), (18, 42)):
        k.fill(px, 1, pz, px, 4, pz, POLE)
    for x in range(14, 20):
        k.fill(x, 5, 39, x, 5, 43, 'red_wool' if x % 2 else 'white_wool')
    k.set(16, 2, 42, 'bell[attachment=floor,facing=south]').set(17, 2, 42, 'spruce_slab[type=bottom]')
    for x in (30, 34):
        k.fill(x - 1, 1, 42, x + 1, 5, 42, 'gold_block').fill(x, 2, 42, x, 4, 42, 'light_blue_stained_glass').set(x, 6, 42, BULB)
    for x in (6, 40):
        k.disc(x, 0, 38, 1.6, YARD).lamp(x, 1, 38, 6, post=POLE, light=BULB, foot='cc:candy_rock')
    k.bench(37, 1, 42, 'west', 3).scatter(3, 34, 43, 46, 1, ['white_carpet', 'red_carpet'], 0.03, on=('sawdust', 'dirt_path', 'coarse_dirt'))
    footing(k, YARD)
    k.done()


def big_top(c):
    b = c.build('fairground_big_top', (97, 68, 109), 'the big top, a ring of sawdust under striped canvas with a stage at the far end: the programme says eight acts and the coat has been waiting for an audience since the first. '
                'The tent wears its hat and its coat hangs over the door')
    k = Craft(b)
    mx, mz, out = 48, 50, 41.3

    def polar(x, z):
        return math.hypot(x - mx, z - mz), math.atan2(z - mz, x - mx)

    def seam(a):
        return int((a + math.pi) / math.tau * 24 + 0.5) % 24
    masts = [(mx + round(math.cos(math.radians(22.5 + 45 * i)) * 30), mz + round(math.sin(math.radians(22.5 + 45 * i)) * 30)) for i in range(8)]
    k.ground(YARD, edge=6)
    # The ring: sawdust, a red band, a star in the middle and nothing to trip on.
    for x in range(97):
        for z in range(109):
            d, a = polar(x, z)
            if d <= out:
                star = d < 4.4 + 4.2 * max(0, math.cos(a * 5 + math.pi / 2)) ** 2
                k.set(x, 0, z, 'gold_block' if d < 1.5 else 'cc:candy_rock' if star else RED if 24.4 < d <= 25.6 or 12.6 < d <= 13.2 else {'cc:sawdust': 14, CREAM: 1} if d < 29.4 else BOARDS)
    # Tiers all round, benches with aisles between, and a passage under the top rows.
    for x in range(97):
        for z in range(109):
            d, a = polar(x, z)
            if not 28.4 < d <= 40.4:
                continue
            if abs(x - mx) <= 4 and z < mz or abs(x - mx) <= 17 and z > mz or abs(z - mz) <= 3:
                continue
            if d <= 29.5:
                k.set(x, 1, z, RED if seam(a) % 2 else 'gold_block')
                continue
            row, part = divmod((d - 29.5) / 2.15, 1)
            h = int(row) + 1
            aisle = abs(((a / math.tau * 16) % 1) - 0.5) * d * math.tau / 16 < 1.1
            for y in range(max(1, h - 1), h + 1):
                k.set(x, y, z, 'spruce_planks' if y == h else {RED: 1, 'spruce_planks': 2})
            if aisle:
                if part < 0.5:
                    k.set(x, h, z, 'spruce_slab[type=bottom]')
            elif part < 0.5:
                k.set(x, h + 1, z, 'crimson_slab[type=bottom]' if seam(a) % 2 else 'birch_slab[type=bottom]')

    def canvas(x, z):
        """The canvas: down from the masts to the eave, sagging between them."""
        d, a = polar(x, z)
        if d > out + 0.6:
            return None
        sag = (1 - math.cos(8 * (a - math.pi / 8))) / 2
        top = 34 - 4.5 * sag * min(1, d / 30) ** 2
        h = top + 11 * (1 - d / 30) ** 1.25 if d <= 30 else 14 + (top - 14) * max(0.0, 1 - (d - 30) / 11.6) ** 1.45
        near = min(math.hypot(x - p, z - q) for p, q in masts)
        return h + 6 * math.exp(-near / 1.5)
    sheet(k, (0, 0, 96, 108), canvas, lambda x, y, z: striped(seam(polar(x, z)[1])), floor=10)
    for x in range(97):
        for z in range(109):
            d, a = polar(x, z)
            f = ((a + math.pi) / math.tau * 24 + 0.5) % 1
            if 40.3 < d <= out:
                for y in range(1, 15):
                    k.set(x, y, z, POLE if abs(f - 0.5) > 0.44 and d > 40.6 else striped(seam(a)))
            elif out < d <= out + 1.2:
                k.fill(x, 14 - (2 if 0.25 < f < 0.75 else 1), z, x, 14, z, 'red_wool' if seam(a) % 2 else 'white_wool')
                if f < 0.12 or f > 0.88:
                    k.set(x, 12, z, BULB)
    # Masts, with a pennant on every point and rope down to pegs.
    for p, q in masts:
        k.fill(p, 1, q, p, 44, q, POLE).fill(p, 1, q, p, 2, q, 'gold_block').set(p, 45, q, BULB)
        for j in range(5):
            k.fill(p + 1 + j, 43 - j // 2, q, p + 1 + j, 44 - (j + 1) // 2, q, 'red_wool' if j % 2 == 0 else 'white_wool')
        k.set(p, 9, q - 1 if q > mz else q + 1, BULB)
    for i in range(24):
        a = math.radians(15 * i + 7.5)
        if abs(math.cos(a)) < 0.45 and math.sin(a) > 0 or abs(math.cos(a)) < 0.3 or abs(math.sin(a)) < 0.2:
            continue
        for j in range(13):
            r = 42.4 + j * 0.36
            k.soft(round(mx + math.cos(a) * r), 13 - j, round(mz + math.sin(a) * r), 'iron_chain[axis=y]')
        k.set(round(mx + math.cos(a) * 47), 1, round(mz + math.sin(a) * 47), 'stripped_spruce_log[axis=y]')
    # The top hat: a brim, a tall crown that widens, a red band with six windows in it and the sixth ticket stuck in the band.
    felt = {'black_wool': 5, 'black_concrete': 2}
    k.disc(mx, 44, mz, 10.6, felt).disc(mx, 45, mz, 11.2, felt).disc(mx, 46, mz, 11.4, 'black_concrete', inner=11)
    for y in range(46, 63):
        k.drum(mx, y, y, mz, 6.8 + max(0, y - 52) * 0.14, 'red_wool' if 47 <= y <= 50 else felt)
    k.disc(mx, 63, mz, 8.2, felt).disc(mx, 64, mz, 4, 'black_concrete')
    for i in range(6):
        a = math.tau * i / 6 + 0.26
        for y in (48, 49):
            for e in (-0.08, 0.08):
                k.set(mx + math.cos(a + e) * 6.8, y, mz + math.sin(a + e) * 6.8, 'yellow_stained_glass')
    for i in range(-2, 3):
        for y in range(47, 58):
            k.set(mx + 4 + i + (y - 47) // 5, y, mz - 8, RED if y in (47, 57) or i in (-2, 2) else CREAM)
    k.fill(mx + 5, 50, mz - 8, mx + 5, 54, mz - 8, 'red_wool').fill(mx + 6, 50, mz - 8, mx + 6, 52, mz - 8, 'red_wool')
    k.fill(mx - 2, 47, mz - 7, mx, 50, mz - 7, 'gold_block').fill(mx - 1, 48, mz - 7, mx - 1, 49, mz - 7, 'red_wool')

    def coat(x, y):
        """The coat over the door: tails apart for people to walk between, a shirt front and a collar with nobody in it."""
        u = abs(x - mx)
        half = 7 + max(0, 13 - y) * 0.3 if y < 13 else 7 + (y - 13) * 0.3
        half -= max(0, y - 24) * 1.6
        if y <= 10 and u <= 4 and not (y == 10 and u == 4) or u > half:
            return None
        vee = (y - 13) * 0.42
        if y > 13 and u <= vee - 1.6:
            return 'gold_block' if y in (17, 20) and u == 0 else 'white_concrete'
        if y > 13 and u <= vee + 0.6:
            return 'black_concrete'
        return {'red_concrete': 1, RED: 3} if u < half - 0.9 else BULB if y % 3 == 0 else RED
    for x in range(mx - 13, mx + 14):
        for y in range(1, 28):
            what = coat(x, y)
            if what:
                k.fill(x, y, 6, x, y, 7, what)
                if what == 'black_concrete':
                    k.set(x, y, 5, 'black_concrete')
    for y in (11, 13):
        for u in (-2, 2):
            k.set(mx + u, y, 5, 'gold_block')
    k.fill(mx - 3, 22, 5, mx - 1, 23, 5, 'black_wool').fill(mx + 1, 22, 5, mx + 3, 23, 5, 'black_wool').set(mx, 22, 5, 'gold_block')
    for u in (-1, 1):
        k.fill(mx + u * 5, 25, 6, mx + u * 3, 29, 7, 'red_concrete').fill(mx + u * 3, 26, 6, mx + u * 3, 29, 6, 'black_concrete')
        k.line((mx + u * 10, 23, 5), (mx + u * 14, 12, 5), {'red_concrete': 1, RED: 2}, thick=1.6)
        k.ball(mx + u * 14.4, 10, 5, 1.7, 'gold_block').ball(mx + u * 14.6, 8, 5, 1.8, 'white_wool').fill(mx + u * 15, 5, 5, mx + u * 14, 6, 5, 'white_wool')
    k.fill(mx - 2, 26, 7, mx + 2, 29, 7, 'black_concrete')
    for y in range(1, 13):
        k.set(mx + 16, y, 4, RED if y // 2 % 2 else CREAM)
    k.ball(mx + 16, 13, 4, 1, 'gold_block').fill(mx - 16, 1, 4, mx - 13, 3, 6, RED).fill(mx - 16, 4, 4, mx - 13, 4, 6, 'gold_block').fill(mx - 16, 2, 3, mx - 13, 2, 3, 'gold_block')
    for z in range(8, 14):
        k.fill(mx - 5, 1, z, mx - 5, 9, z, striped(z)).fill(mx + 5, 1, z, mx + 5, 9, z, striped(z)).fill(mx - 5, 10, z, mx + 5, 10, z, striped(z))
    k.air(mx - 4, 1, 8, mx + 4, 8, 20)
    k.fill(mx - 4, 0, 1, mx + 4, 0, 20, RED).fill(mx - 4, 0, 1, mx - 4, 0, 20, 'gold_block').fill(mx + 4, 0, 1, mx + 4, 0, 20, 'gold_block')
    # The two ways in for the acts, at the sides.
    for s in (-1, 1):
        for u in range(38, 44):
            k.fill(mx + s * u, 1, mz - 4, mx + s * u, 8, mz - 4, striped(u)).fill(mx + s * u, 1, mz + 4, mx + s * u, 8, mz + 4, striped(u)).fill(mx + s * u, 8, mz - 4, mx + s * u, 8, mz + 4, striped(u))
        k.air(mx + s * 30, 1, mz - 3, mx + s * 43, 7, mz + 3)
        for u in range(30, 38):
            for z in (mz - 4, mz + 4):
                k.fill(mx + s * u, 1, z, mx + s * u, min(6, 1 + (u - 29) // 2), z, 'spruce_planks')
        for z in (mz - 4, mz + 4):
            k.air(mx + s * 36, 1, z, mx + s * 37, 3, z)
        k.set(mx + s * 44, 9, mz, BULB).set(mx + s * 44, 8, mz - 4, 'gold_block').set(mx + s * 44, 8, mz + 4, 'gold_block')
        k.fill(mx + s * 29, 0, mz - 3, mx + s * 47, 0, mz + 3, YARD)
    # The box over the door, with a chair for every ticket.
    k.fill(mx - 6, 9, 20, mx + 6, 9, 13, 'spruce_planks')
    k.fill(mx - 6, 10, 20, mx + 6, 10, 20, RED).fill(mx - 6, 11, 20, mx + 6, 11, 20, 'gold_block').fill(mx - 6, 8, 20, mx + 6, 8, 20, 'gold_block')
    for i in range(6):
        k.chair(mx - 5 + i * 2, 10, 17, 'south', 'crimson_stairs').set(mx - 5 + i * 2, 10, 15, 'red_carpet' if i < 5 else 'white_carpet')
    for x in (mx - 6, mx + 6):
        k.fill(x, 1, 20, x, 14, 20, POLE).set(x, 15, 20, BULB).fill(x, 1, 21, x, 9, 21, 'spruce_planks')
    k.flight(mx + 13, 5, 15, 'west', 5, 2, 'spruce_stairs', under=None, head=4)
    k.fill(mx + 7, 9, 15, mx + 8, 9, 16, 'spruce_planks').air(mx + 6, 10, 15, mx + 8, 12, 16)
    # The stage: boards three up from the ring, a gold frame, a curtain tied back and the postcard for a backcloth.
    k.fill(mx - 17, 1, mz + 28, mx + 17, 3, mz + 41, 'spruce_planks').fill(mx - 17, 3, mz + 28, mx + 17, 3, mz + 41, {'stripped_dark_oak_wood': 1, 'dark_oak_planks': 5})
    k.air(mx - 16, 4, mz + 28, mx + 16, 16, mz + 41)
    for x in range(mx - 17, mx + 18):
        k.fill(x, 1, mz + 27, x, 2, mz + 27, RED if x // 2 % 2 else CREAM).set(x, 3, mz + 27, BULB if x % 3 == 0 else 'gold_block')
    for s in (-1, 1):
        k.flight(mx + s * 12 + 1, 1, mz + 24, 'south', 3, 3, 'dark_oak_stairs', under='spruce_planks', head=4)
        k.fill(mx + s * 12 - 1, 1, mz + 27, mx + s * 12 + 1, 3, mz + 27, 'spruce_planks')
        k.fill(mx + s * 16, 4, mz + 28, mx + s * 18, 19, mz + 29, 'gold_block').fill(mx + s * 17, 5, mz + 27, mx + s * 17, 18, mz + 27, RED)
        for y in range(5, 19, 3):
            k.set(mx + s * 17, y, mz + 27, BULB)
        for u in range(9, 16):
            for y in range(4, 16):
                if u >= 9 + abs(y - 8) * 0.55 - (1 if y < 8 else 0):
                    k.set(mx + s * u, y, mz + 30 + (u % 2), 'red_wool')
        k.set(mx + s * 11, 8, mz + 29, 'gold_block')
    k.fill(mx - 18, 14, mz + 28, mx + 18, 20, mz + 29, 'red_concrete').fill(mx - 18, 20, mz + 28, mx + 18, 20, mz + 28, 'gold_block').fill(mx - 18, 13, mz + 28, mx + 18, 13, mz + 28, 'gold_block')
    letters(k, 'TONIGHT', mx, 19, mz + 28, 'north', BULB, board='red_concrete')
    for x in range(mx - 15, mx + 16):
        up = x % 4 in (0, 1)
        k.fill(x, 11 + up, mz + 29, x, 13, mz + 29, 'red_wool').set(x, 10 + up, mz + 29, 'gold_block' if up else 'yellow_wool')

    def card(x, y, z):
        """The postcard the whole place was grown from: a wheel, a tent, a low sun, a white edge and a stamp."""
        u, v = x - mx + 14, y - 4
        if u in (0, 28) or v in (0, 12):
            return 'white_concrete'
        if u >= 24 and v >= 8:
            return 'light_blue_concrete' if u < 27 and v < 11 else 'white_wool'
        w = math.hypot(u - 9, v - 6)
        if abs(w - 4.2) < 0.6:
            return 'red_concrete'
        if w < 4 and (u == 9 or v == 6 or abs(u - 9) == abs(v - 6)):
            return 'white_wool'
        if v <= 1:
            return 'green_terracotta'
        if 15 <= u <= 23 and v - 1 <= 6 - abs(u - 19) * 1.1:
            return 'red_wool' if u % 2 else 'white_wool'
        return 'orange_terracotta' if v < 4 else 'yellow_terracotta' if v < 7 else {'light_blue_terracotta': 1, 'yellow_terracotta': 1} if v < 8 else 'light_blue_terracotta'
    # Behind it: the wagon shed where they dressed, under a pitched roof of its own.
    shed = {'spruce_planks': 4, 'stripped_spruce_wood': 1}
    k.fill(mx - 17, 0, mz + 42, mx + 17, 3, mz + 54, 'spruce_planks')
    k.wall(mx - 18, mz + 55, mx + 18, mz + 55, 0, 12, 'south', shed, pier='dark_oak_log[axis=y]', every=6, plinth='cc:candy_rock', cornice='dark_oak_stairs',
           window=lambda x, y, z, w: k.window(x, y + 6, z, 'south', 2, 3, 'orange_stained_glass_pane', sill='dark_oak_stairs', shutters='dark_oak_trapdoor'))
    for s, way in ((-1, 'west'), (1, 'east')):
        k.wall(mx + s * 18, mz + 40, mx + s * 18, mz + 55, 0, 12, way, shed, pier='dark_oak_log[axis=y]', every=5, plinth='cc:candy_rock', cornice='dark_oak_stairs')
    k.fill(mx - 17, 4, mz + 42, mx + 17, 11, mz + 54, 'air')
    k.gable(mx - 18, mz + 40, mx + 18, mz + 55, 12, 'dark_oak_stairs', 'spruce_planks', axis='x', over=1, ridge='gold_block')
    sheet(k, (mx - 20, mz + 34, mx + 20, mz + 42), canvas, lambda x, y, z: striped(seam(polar(x, z)[1])), floor=13)
    k.fill(mx - 17, 12, mz + 41, mx + 17, 17, mz + 42, 'spruce_planks')
    each(k, (mx - 17, 4, mz + 41, mx + 17, 11, mz + 41), lambda x, y, z: 'red_wool' if x % 2 else 'red_concrete')
    each(k, (mx - 14, 4, mz + 41, mx + 14, 16, mz + 41), card)
    k.air(mx - 17, 4, mz + 41, mx - 16, 6, mz + 41).air(mx + 16, 4, mz + 41, mx + 17, 6, mz + 41)
    k.fill(mx - 3, 15, mz + 40, mx + 3, 17, mz + 40, 'red_concrete').air(mx - 1, 15, mz + 40, mx + 1, 15, mz + 40).fill(mx - 3, 14, mz + 40, mx - 2, 14, mz + 40, 'iron_block').fill(mx + 2, 14, mz + 40, mx + 3, 14, mz + 40, 'iron_block')
    for x in range(mx - 15, mx + 16, 5):
        k.fill(x, 4, mz + 53, x + 1, 4, mz + 53, 'dark_oak_slab[type=top]').fill(x, 5, mz + 54, x + 1, 7, mz + 54, 'light_blue_stained_glass').set(x + 2, 6, mz + 54, BULB).set(x - 1, 6, mz + 54, BULB)
        k.set(x, 5, mz + 53, ['flower_pot', 'candle[candles=2,lit=true]', 'decorated_pot'][x % 3]).chair(x, 4, mz + 52, 'south', 'crimson_stairs')
    for x in range(mx - 14, mx + 15):
        if abs(x - mx) > 2:
            k.set(x, 7, mz + 46, 'dark_oak_fence')
            if x % 2:
                k.fill(x, 5, mz + 46, x, 6, mz + 46, ['red_wool', 'white_wool', 'yellow_wool', 'light_blue_wool', 'pink_wool'][x % 5])
    for x in (mx - 14, mx - 3, mx + 3, mx + 14):
        k.fill(x, 4, mz + 46, x, 7, mz + 46, 'dark_oak_fence')
    for x in (mx - 12, mx, mx + 12):
        k.fill(x, 11, mz + 43, x, 11, mz + 54, 'dark_oak_log[axis=z]').set(x, 10, mz + 49, 'lantern[hanging=true]')
    k.air(mx + 18, 4, mz + 48, mx + 19, 6, mz + 49).fill(mx + 19, 1, mz + 48, mx + 19, 3, mz + 49, 'spruce_planks')
    k.flight(mx + 22, 1, mz + 49, 'west', 3, 2, 'spruce_stairs', under='spruce_planks')
    k.crates(mx - 16, 4, mz + 48, n=8, spread=2).loot(mx, 4, mz + 53, 'north')
    # Up: rungs on the mast at the right of the stage, a plank along the wire and a ladder into the hat.
    k.fill(masts[2][0], 1, masts[2][1], masts[2][0], 33, masts[2][1], POLE)
    p, q = masts[1]
    k.fill(p, 1, q, p, 33, q, POLE).fill(p - 1, 29, q - 4, p + 1, 29, q - 1, 'spruce_planks').ladder(p, q - 1, 1, 30, 'north').air(p, 1, q - 2, p, 28, q - 2)
    k.rail([(p - 1, q - 1), (p - 1, q - 4)], 30, 'spruce_fence').rail([(p + 1, q - 1), (p + 1, q - 4)], 30, 'spruce_fence')
    k.fill(p, 29, masts[6][1] + 1, p, 29, q - 5, 'stripped_spruce_log[axis=z]')
    k.fill(p - 1, 29, mz - 1, p + 1, 29, mz + 1, 'spruce_planks').fill(mx + 2, 29, mz, p - 2, 29, mz, 'stripped_spruce_log[axis=x]')
    k.disc(mx, 29, mz, 2, 'spruce_planks').set(mx, 29, mz, 'gold_block')
    for i, j in ((0, -2), (0, 2), (-1, -1), (-1, 1)):
        k.set(mx + i, 30, mz + j, 'spruce_fence')
    k.fill(mx - 1, 30, mz, mx - 1, 46, mz, POLE)
    for x, z in ((p - 1, mz - 1), (p + 1, mz + 1), (mx - 2, mz), (p + 1, mz - 14), (p + 1, mz + 13)):
        k.fill(x, 29, z, x, round(canvas(x, z)) - 1, z, 'iron_chain[axis=y]')
    for z in (mz - 10, mz + 10):
        for x in (mx - 4, mx - 8):
            k.fill(x, 24, z, x, round(canvas(x, z)) - 1, z, 'iron_chain[axis=y]')
        k.fill(mx - 8, 23, z, mx - 4, 23, z, 'stripped_spruce_log[axis=x]')
    for i in range(8):
        a = math.radians(45 * i)
        x, z = round(mx + math.cos(a) * 20), round(mz + math.sin(a) * 20)
        k.fill(x, 25, z, x, round(canvas(x, z)) - 1, z, 'iron_chain[axis=y]').set(x, 24, z, BULB).set(x, 23, z, BRASS)
    # In the hat.
    k.disc(mx, 46, mz, 5.8, BOARDS).ladder(mx, mz, 30, 46, 'east').set(mx - 1, 46, mz, POLE).set(mx - 1, 47, mz, 'dark_oak_fence')
    k.table(mx + 2, 47, mz - 3, 2, 1, 'dark_oak').set(mx + 2, 48, mz - 3, 'candle[candles=3,lit=true]').chair(mx + 2, 47, mz - 1, 'north', 'crimson_stairs')
    k.set(mx - 4, 47, mz + 2, 'barrel[facing=up]').set(mx - 4, 48, mz + 2, 'lantern').fill(mx - 3, 47, mz + 3, mx - 3, 48, mz + 3, 'red_wool')
    k.fill(mx, 58, mz, mx, 62, mz, 'iron_chain[axis=y]').set(mx, 57, mz, BULB)
    k.loot(mx + 4, 47, mz + 1, 'west').note(mx, 47, mz + 4, 'Lost Property', 'One hat. It was on the tent when we came. We went up to see whose it was and there is a chair in it.',
                                            'From up here you can see that the coat over the door is the same size as the hat. We had thought of them as two separate things.', facing='north')
    # Under the tiers: what a show keeps where nobody in the seats can see it.
    for deg, what in ((-60, 'hay'), (-35, 'crate'), (-125, 'bed'), (-150, 'crate'), (28, 'hay'), (150, 'bed'), (40, 'crate'), (135, 'hay'), (-48, 'lamp'), (-140, 'lamp'), (33, 'lamp'), (143, 'lamp'), (-22, 'lamp'), (158, 'lamp'), (-110, 'lamp'), (-72, 'lamp')):
        a = math.radians(deg)
        x, z = round(mx + math.cos(a) * 39), round(mz + math.sin(a) * 39)
        if what == 'hay':
            for i, j in ((0, 0), (0, 1), (1, 0)):
                k.soft(x + i, 1, z + j, 'hay_block')
            k.soft(x, 2, z, 'hay_block').soft(x - (1 if x > mx else -1), 1, z, 'cauldron')
        elif what == 'crate':
            k.crates(x - 1, 1, z - 1, n=5, spread=2)
        elif what == 'bed':
            k.bed(x, 1, z, 'south' if z < mz else 'north', 'red')
        else:
            k.soft(x, 1, z, 'barrel[facing=up]').soft(x, 2, z, 'lantern')
    # Out in the yard: wagons, bulbs on poles and what people drop.
    wagon(k, 5, 8, 'x', RED, 'gold_block', CREAM, cage=True)
    wagon(k, 83, 12, 'x', CREAM, RED, 'waxed_oxidized_cut_copper')
    wagon(k, 6, 90, 'x', 'light_blue_concrete', 'white_concrete', RED)
    wagon(k, 82, 93, 'x', RED, 'gold_block', CREAM, cage=True)
    for s in (-1, 1):
        k.lamp(mx + s * 20, 1, 2, 7, post=POLE, light=BULB, foot='cc:candy_rock').lamp(mx + s * 34, 1, 6, 7, post=POLE, light=BULB, foot='cc:candy_rock')
        festoon(k, (mx + s * 20, 8, 2), (mx + s * 34, 8, 6), 2, flags=['red_wool', 'white_wool'])
    k.note(mx - 9, 4, mz + 33, 'Programme', 'TONIGHT: Eight Acts. Doors at six. No re-entry. The ringmaster will be in the ring.',
           'We looked for him. His coat was in the ring and it was warm. It had a bulb along every seam. Nobody was in it. It bowed anyway. We clapped. We did not know what else to do.', facing='north')
    k.note(mx + 5, 10, 19, 'Box One', 'Six chairs, six tickets. Five of us sat down. The lights went out all the same, so somebody must have thought we were all here.', facing='north')
    k.stand(mx - 12, 4, mz + 34, yaw=180, look='footlight')
    k.air(mx - 5, 4, mz + 32, mx + 5, 11, mz + 39)
    k.scatter(4, 1, 92, 12, 1, ['white_carpet', 'red_carpet'], 0.03, on=('sawdust', 'dirt_path', 'coarse_dirt'))
    k.lair((mx, 1, mz), (mx, 4, mz + 36))
    footing(k, YARD)
    k.done()


def draw(c):
    booth(c)
    gallery(c)
    mirror_house(c)
    big_top(c)
