"""The places of Paper Dunes (C4), where the firm put whatever nobody was to read. A street of files with doors in their finger holes, a shredder with a mill inside, one
office copied three times through carbon paper, the drawer of the thing nobody could file, a typing pool in its own machine and a spike for everything that was refused.
copy_035.py calls draw(c).

White and cream paper, black bars, office green, dark oak, carbon blue where something is a copy and one red stamp to a place."""

import math

from joinery import cart
from places_blank import askew, carton, folded, written
from places_forms import gear, pixels
from places_kilnworld import Potter, finish

TAU = math.tau
WHITE, SHRED, STACK = 'white_concrete', 'cc:shred_drift', 'cc:file_stack'
BAR, INK, CARBON = 'cc:black_bar', 'black_concrete', 'cc:carbon_sheet'
RED, STAMP, IRON = 'red_concrete', 'red_terracotta', 'iron_block'
OAK, BEAM = 'dark_oak_planks', 'stripped_dark_oak_log[axis=y]'
GREEN, DEEP = 'waxed_oxidized_copper', 'dark_prismarine'
SHEETS = (WHITE, SHRED, WHITE, 'smooth_quartz')
CLOUD = {'gray_concrete': 5, INK: 4, 'light_gray_concrete': 2, 'cyan_terracotta': 1}
LAID = {SHRED: 9, STACK: 1}


# what the places here are made of

def shelved(k, x0, y0, z0, x1, y1, z1, gaps=0.12):
    """The inside of a wall in this copy: boxes, bundles and books from the floor to the ceiling."""
    ways = ('east', 'west') if x0 == x1 else ('south', 'north')
    way = ways[0] if k.empty(x0 + (x0 == x1), y0, z0 + (z0 == z1)) else ways[1]
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y0, y1 + 1):
                q = k.rng.random()
                k.set(x, y, z, 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_4_occupied=true]' % way if q < gaps else 'bookshelf' if q < 0.3 else
                      'barrel[facing=%s]' % way if q < 0.36 else STACK)
    return k


def chamber(k, x0, y0, z0, x1, y1, z1, floor=OAK, beam=BEAM, shelves='ew'):
    """A room cut into a block of paper, with a floor, beams under what is above it and shelves on the sides named."""
    k.air(x0, y0, z0, x1, y1, z1).fill(x0, y0 - 1, z0, x1, y0 - 1, z1, floor)
    for side, box in (('w', (x0 - 1, z0, x0 - 1, z1)), ('e', (x1 + 1, z0, x1 + 1, z1)), ('n', (x0, z0 - 1, x1, z0 - 1)), ('s', (x0, z1 + 1, x1, z1 + 1))):
        if side in shelves:
            shelved(k, box[0], y0, box[1], box[2], y1, box[3])
    if beam:
        for z in range(z0 + 1, z1 + 1, 4):
            k.fill(x0, y1, z, x1, y1, z, beam.replace('axis=y', 'axis=x'))
    return k


def hung(k, x, y, z, chain=0, light='lantern[hanging=true]'):
    """A lamp under whatever is over a place, with so many links of chain."""
    while k.empty(x, y + 1, z) and y < k.size[1] - 1:
        y += 1
    for i in range(chain):
        k.set(x, y - i, z, 'iron_chain[axis=y]')
    return k.set(x, y - chain, z, light)


# 1. The Registry

def standing_file(k, x0, x1, y0, y1, z0, z1, cover, hole=None, lines=(), strike=None, seed=0):
    """A lever arch file as big as a house with its back to the south: two covers, the paper between them, a label with every line of it struck out and the ring to pull it by.
    hole is what is behind the ring, None for a way in."""
    for x in range(x0 + 1, x1):
        k.fill(x, y0, z0 + 1, x, y1 - 2, z1 - 1, SHEETS[(x + seed) % 4])
    k.fill(x0, y0, z0, x0, y1, z1, cover).fill(x1, y0, z0, x1, y1, z1, cover).fill(x0, y0, z1, x1, y1, z1, cover)
    for x in (x0, x1):
        k.fill(x, y0, z0, x, y0, z1, IRON).fill(x, y0, z0, x, y1, z0, 'light_gray_concrete')
    # Whatever was put away in a hurry sticks out at the back.
    for x in range(x0 + 1, x1):
        for _ in range(2):
            if k.rng.random() < 0.55:
                y = k.rng.randint(y0, y1 - 9)
                k.fill(x, y, z0 - k.rng.randint(0, 1), x, y + k.rng.randint(3, 7), z0, SHEETS[(x + seed) % 4])
    cx = (x0 + x1) / 2
    cy = y0 + 2
    for x in range(x0, x1 + 1):
        for y in range(y0, y0 + 8):
            d = math.hypot(x - cx, y - cy)
            if d <= 2.7:
                k.fill(x, y, z1 - 1, x, y, z1 + 1, 'air')
                if hole:
                    k.set(x, y, z1 - 2, hole)
            elif d <= 3.9:
                k.set(x, y, z1 + 1, IRON)
    top = y1 - 5
    low = top - 2 * len(lines) - 2
    for x in range(x0 + 1, x1):
        for y in range(low, top + 1):
            k.set(x, y, z1, INK if x in (x0 + 1, x1 - 1) or y in (low, top) else WHITE)
    for j, (a, b, open_) in enumerate(lines):
        y = top - 2 - 2 * j
        for x in range(x0 + 2 + a, x0 + 2 + b + 1):
            k.set(x, y, z1, 'tinted_glass' if open_ else BAR)
            if open_:
                k.set(x, y, z1 - 1, 'air')
    if strike:
        for i in range(60):
            t = i / 59
            x = x0 + 1 + t * (x1 - x0 - 2)
            for y in (low + 1 + t * (top - low - 2), top - 1 - t * (top - low - 2))[:strike]:
                k.set(x, y, z1, RED)
    # A round sticker where the year goes.
    for x in range(x0, x1 + 1):
        for y in (y1 - 3, y1 - 2, y1 - 1):
            if abs(x - cx) + abs(y - y1 + 2) * 0.8 <= 1.7:
                k.set(x, y, z1, STAMP)
    return k


def registry(c):
    """A row of files as big as town houses on a shelf in the dunes. The finger holes are the doors and the one that leans is the index."""
    k = Potter(c.build('paper_dunes_registry', (68, 43, 62), 'a shelf of files as big as houses. Every one was labelled and every label was then crossed out, so the row has stood in perfect order ever since and '
                       'nothing in it can be found. There is an index. It was filed'), grain=(3.1, 3.4))

    # the shelf, and the one bookend there ever was
    k.fill(2, 1, 9, 65, 2, 33, OAK)
    k.fill(2, 1, 34, 65, 1, 34, 'dark_oak_stairs[facing=north,half=top]').fill(2, 2, 34, 65, 2, 34, 'dark_oak_slab[type=bottom]')
    for x in (12, 24, 38, 50, 62):
        k.fill(x, 1, 34, x, 2, 34, IRON).fill(x, 1, 8, x, 2, 8, IRON)
    for z in range(12, 30):
        for y in range(3, 25):
            d = math.hypot((z - 20.5) / 9, max(0, y - 14) / 10)
            if d <= 1 and math.hypot(z - 20.5, y - 14) > 4.3:
                k.set(3, y, z, IRON if math.hypot(z - 20.5, y - 14) < 5.6 or d > 0.88 else 'light_gray_concrete')

    # the row
    standing_file(k, 4, 13, 3, 29, 10, 31, CLOUD, BAR, ((0, 5, 0), (0, 3, 0), (0, 5, 1), (0, 4, 0)), 2, 1)
    standing_file(k, 14, 24, 3, 35, 10, 31, {GREEN: 5, 'waxed_oxidized_cut_copper': 1}, BAR, ((0, 6, 0), (0, 5, 0), (0, 6, 0), (0, 4, 0), (0, 6, 1), (0, 3, 1), (0, 6, 0)), None, 2)
    standing_file(k, 25, 35, 3, 31, 17, 38, CLOUD, None, ((0, 6, 0), (0, 6, 1), (0, 4, 1), (0, 6, 0), (0, 2, 0)), 1, 3)
    standing_file(k, 36, 45, 3, 33, 10, 31, {CARBON: 5, 'blue_concrete': 1}, BAR, ((0, 5, 1), (0, 5, 0), (0, 2, 0), (0, 5, 1), (0, 5, 0)), None, 0)

    # the one that leans, since there was nobody to hold it up on that side
    FX, FY, T = 56.3, 3, math.radians(20)
    ca, sa = math.cos(T), math.sin(T)

    def lean(x, y):
        dx, dy = x + 0.5 - FX, y + 0.5 - FY
        return dx * ca + dy * sa, dy * ca - dx * sa
    name = pixels('INDEX')[0]
    for x in range(46, 68):
        for y in range(3, 40):
            u, v = lean(x, y)
            if not (0 <= u < 10 and 0 <= v < 30):
                continue
            for z in range(10, 32):
                if u >= 9:
                    line = ((30 - z), int((25 - v) / 2)) in name and v < 25
                    rim = v < 1 or z == 10
                    b = IRON if v < 1 else WHITE if line else STAMP if rim or z in (12, 29) and 3 < v < 27 or int(v) in (3, 27) and 12 <= z <= 29 else RED
                elif u < 1:
                    b = IRON if v < 1 else RED
                elif z == 31:
                    d = math.hypot(u - 5, v - 5)
                    if d <= 2.7:
                        b = 'iron_bars'
                    elif 14 <= v < 27 and 1.3 <= u < 8.7:
                        b = BAR if int(v) in (16, 18, 20, 22, 24) and 2 <= u < (5, 7.9, 6, 7.9, 7.9)[(int(v) - 16) // 2] else WHITE
                    else:
                        b = RED
                elif v >= 28 or z == 10:
                    continue
                else:
                    b = SHEETS[int(u) % 4]
                k.set(x, y, z, b)
            d = math.hypot(u - 5, v - 5)
            if 2.7 < d <= 3.9:
                k.set(x, y, 32, IRON)

    def slant(y0, y1, z0, z1, floor=OAK):
        """A room in there. The floor is level, which is more than the walls are."""
        for y in range(y0, y1 + 1):
            for x in range(46, 68):
                u, v = lean(x, y)
                if 2 <= u < 8 and 1 <= v < 26:
                    k.air(x, y, z0, x, y, z1)
                    if y == y0:
                        k.fill(x, y0 - 1, z0, x, y0 - 1, z1, floor)
                elif (1 <= u < 2 or 8 <= u < 9) and 1 <= v < 27:
                    shelved(k, x, y, z0, x, y, z1, 0.3)
    slant(26, 31, 13, 29)
    slant(17, 22, 14, 29)
    slant(7, 13, 14, 30)
    k.flight(54, 17, 27, 'north', 9, 2, 'dark_oak_stairs')
    k.flight(58, 7, 26, 'north', 10, 2, 'dark_oak_stairs')
    for z in range(17, 27):
        k.set(57, 17, z, 'dark_oak_fence')
    for z in range(19, 28):
        k.set(53, 26, z, 'dark_oak_fence')

    # 2, that was pulled out and is the way in
    chamber(k, 27, 3, 19, 33, 8, 36)
    chamber(k, 27, 11, 19, 33, 16, 36)
    chamber(k, 27, 19, 19, 33, 25, 36)
    for a, b in ((3, 10), (11, 18), (19, 29)):
        k.spiral(30, 21, a, b, 'dark_oak_slab', BEAM)
    k.air(28, 3, 37, 32, 7, 39)
    k.set(28, 7, 37, STACK).set(32, 7, 37, STACK)
    k.fill(29, 2, 37, 31, 2, 38, OAK)
    k.fill(28, 2, 39, 32, 2, 39, 'dark_oak_stairs[facing=north]').fill(28, 1, 39, 32, 1, 39, OAK).fill(27, 1, 40, 33, 1, 40, 'dark_oak_stairs[facing=north]')
    # It hangs over the edge of the shelf, so they put boxes under it.
    for x, z in ((25, 35), (33, 35)):
        k.fill(x, 1, z, x + 2, 2, z + 3, {WHITE: 2, 'light_gray_concrete': 1})
    k.fill(28, 1, 35, 32, 1, 38, OAK).fill(26, 2, 34, 34, 2, 38, OAK)
    # Intake.
    k.fill(27, 3, 30, 31, 3, 30, OAK).fill(27, 4, 30, 31, 4, 30, 'dark_oak_slab[type=bottom]').fill(27, 3, 31, 31, 3, 31, 'dark_oak_trapdoor[facing=south,half=top,open=true]')
    k.set(27, 4, 30, OAK).set(27, 5, 30, 'candle[candles=3,lit=true]').set(29, 4, 30, OAK).set(29, 5, 30, 'bell[attachment=floor,facing=south]')
    k.chair(29, 3, 28, 'south', 'dark_oak_stairs')
    for z in (33, 35):
        k.set(31, 3, z, 'dark_oak_fence').set(28, 3, z, 'dark_oak_fence')
    carton(k, 27, 3, 25, 2, 3, 2)
    carton(k, 27, 6, 25, 2, 2, 2)
    carton(k, 32, 3, 26, 2, 3, 3, 'west')
    k.loot(33, 3, 24, 'west', kind='barrel')
    k.note(33, 3, 32, 'Intake Log', 'Received from Records, Third Floor, one hundred and forty boxes. Received from Records, Fourth Floor, nothing. The █████ was moved to the ██████ so that it could not be consulted.',
           'Instruction from above: file everything. Do not index anything. If a thing cannot be found it cannot be read. We have been very successful.', facing='west')
    for z in (28, 34):
        hung(k, 30, 5, z)
    # Sorting: a hole for everything there is, and a table with what there is no hole for.
    for x, way in ((26, 'east'), (34, 'west')):
        for z in range(24, 36):
            for y in range(11, 16):
                k.set(x, y, z, 'barrel[facing=%s]' % way if (z + y) % 2 else 'chiseled_bookshelf[facing=%s,slot_%d_occupied=true,slot_%d_occupied=true]' % (way, (z + y) % 3, 3 + z % 3))
    k.table(30, 11, 27, 2, 7, 'dark_oak')
    for z, b in ((27, 'white_carpet'), (28, WHITE), (29, 'white_carpet'), (31, 'candle[candles=4,lit=true]'), (32, WHITE), (33, 'light_gray_carpet')):
        k.set(30 + z % 2, 12, z, b)
    k.set(31, 12, 28, WHITE).set(31, 13, 28, 'white_carpet').set(30, 13, 32, 'white_carpet')
    k.chair(28, 11, 29, 'east', 'dark_oak_stairs').chair(33, 11, 31, 'west', 'dark_oak_stairs')
    for z in (26, 33):
        hung(k, 31, 13, z)
    # Striking out: the same four names all day, and then the list with the names on it.
    for z in (25, 29, 33):
        k.desk(27, 19, z, 'east', 2, 'dark_oak', ('candle[candles=2,lit=true]', 'black_carpet')).chair(29, 19, z, 'west', 'dark_oak_stairs')
    k.set(33, 19, 28, 'cauldron').set(33, 19, 29, 'cauldron').set(33, 19, 30, 'barrel[facing=up]').set(33, 20, 30, 'flower_pot').set(33, 19, 31, 'black_wool').set(33, 20, 31, 'black_carpet')
    for z in (31, 34):
        k.set(28, 25, z, BEAM.replace('=y', '=x'))
        for x in range(28, 33):
            k.set(x, 24, z, 'iron_chain[axis=y]' if x % 2 else 'air')
            if x % 2:
                k.fill(x, 22, z, x, 23, z, 'white_stained_glass_pane')
    for z in (24, 28):
        hung(k, 31, 21, z, 1)
    # Out on the paper, where they had their tea.
    k.table(27, 30, 30, 2, 2, 'dark_oak').set(27, 31, 30, 'candle[candles=2,lit=true]').set(28, 31, 31, 'flower_pot').chair(29, 30, 31, 'west', 'dark_oak_stairs').chair(28, 30, 32, 'north', 'dark_oak_stairs')
    k.fill(33, 30, 34, 33, 38, 34, 'dark_oak_fence')
    for i in range(6):
        for y in range(3):
            k.set(32 - i, 35 + y + round(0.7 * math.sin(i * 1.1)), 34, INK if y == 1 and 0 < i < 5 else 'white_wool')

    # 1, green: a bed for whoever had missed the last cart, and something to eat
    chamber(k, 16, 11, 13, 22, 16, 29)
    chamber(k, 16, 19, 13, 22, 24, 29)
    k.spiral(19, 15, 11, 18, 'dark_oak_slab', BEAM)
    k.air(23, 11, 26, 26, 13, 27).fill(23, 10, 26, 26, 10, 27, OAK)
    k.table(18, 11, 21, 3, 2, 'dark_oak').set(18, 12, 21, WHITE).set(18, 13, 21, 'white_carpet').set(20, 12, 22, 'candle[candles=2,lit=true]').set(19, 12, 22, 'white_carpet')
    k.chair(19, 11, 20, 'south', 'dark_oak_stairs').chair(18, 11, 23, 'north', 'dark_oak_stairs')
    k.rug(17, 19, 21, 24, 11, 'green', 'light_gray')
    for y in (11, 14):
        carton(k, 16, y, 28, 3, 3, 2, 'north')
    carton(k, 21, 11, 28, 2, 2, 2)
    for z in (20, 26):
        hung(k, 19, 13, z)
    k.stove(22, 19, 24, 'west', 17).set(22, 19, 25, OAK).set(22, 20, 25, 'flower_pot').set(22, 19, 26, 'cauldron').set(22, 19, 23, OAK).set(22, 20, 23, 'cake')
    k.table(17, 19, 22, 2, 5, 'dark_oak')
    for z, b in ((22, 'candle[candles=1,lit=true]'), (24, 'flower_pot'), (26, 'white_carpet')):
        k.set(17, 20, z, b)
    for z in (22, 24, 26):
        k.chair(19, 19, z, 'west', 'dark_oak_stairs').chair(16, 19, z, 'east', 'dark_oak_stairs')
    for z in (21, 27):
        hung(k, 19, 21, z)
    chamber(k, 6, 19, 13, 11, 24, 29)
    k.air(12, 19, 19, 15, 21, 20).fill(12, 18, 19, 15, 18, 20, OAK)
    for i, z in enumerate((14, 17, 23, 26)):
        k.bed(7, 19, z, 'west', ('white', 'green', 'white', 'light_gray')[i])
        k.set(6, 19, z + 1, 'barrel[facing=up]').set(6, 20, z + 1, ('candle[candles=1,lit=true]', 'white_carpet', 'flower_pot', 'candle[candles=1,lit=false]')[i])
    for z in (16, 25):
        hung(k, 9, 21, z)

    # 3, blue: where the applications were refused
    chamber(k, 38, 19, 13, 43, 23, 29)
    chamber(k, 38, 26, 13, 43, 30, 29, beam=None)
    k.spiral(40, 15, 19, 25, 'dark_oak_slab', BEAM)
    k.air(34, 19, 26, 37, 21, 27).fill(34, 18, 26, 37, 18, 27, OAK)
    for z in (20, 23):
        k.bench(41, 19, z, 'west', 1, 'dark_oak_stairs').chair(41, 19, z + 1, 'west', 'dark_oak_stairs')
    k.set(43, 19, 19, 'barrel[facing=up]').set(43, 20, 19, 'azalea').set(38, 19, 20, 'flower_pot')
    for z in (18, 24):
        hung(k, 40, 21, z)
    k.fill(38, 26, 25, 43, 26, 25, OAK).fill(38, 27, 25, 43, 28, 25, 'iron_bars').fill(38, 29, 25, 43, 30, 25, OAK).fill(40, 27, 25, 41, 27, 25, 'dark_oak_trapdoor[facing=south,half=bottom,open=true]')
    k.set(41, 26, 27, 'dark_oak_stairs[facing=south]').set(39, 26, 28, 'barrel[facing=up]').set(39, 27, 28, WHITE).set(39, 28, 28, WHITE)
    k.air(39, 26, 25, 39, 28, 25)
    k.note(42, 26, 24, 'Application to Consult', 'I apply to see: the list of what may be seen.\nReason: so that I know what to apply for.', 'Refused. You have not said where the list is kept.\n\nIt is on the list.', facing='north')
    hung(k, 41, 28, 20)
    k.air(44, 26, 20, 49, 28, 21).fill(44, 25, 20, 49, 25, 21, OAK)
    for z in (19, 22):
        k.fill(46, 25, z, 47, 25, z, 'dark_oak_planks').fill(46, 26, z, 47, 26, z, 'dark_oak_fence')

    # the index
    k.table(51, 26, 25, 2, 2, 'dark_oak').set(51, 27, 25, WHITE).set(52, 27, 26, 'candle[candles=3,lit=true]')
    hung(k, 52, 28, 16)
    k.desk(54, 17, 15, 'south', 3, 'dark_oak').chair(55, 17, 17, 'north', 'dark_oak_stairs')
    hung(k, 56, 19, 21)
    k.loot(62, 7, 28, 'west').stand(61, 7, 24, 90, 'unread').set(62, 7, 22, WHITE).set(62, 8, 22, WHITE).set(62, 7, 21, WHITE).set(62, 8, 21, 'white_carpet').set(62, 7, 18, 'barrel[facing=west]').set(62, 8, 18, 'candle[candles=3,lit=true]')
    k.note(61, 7, 17, 'Index, Volume 1 of 1', 'Everything we have and where it is. It was the first thing that was ever filed. It has its name on the side in letters as high as a door and nobody has been round that side.',
           'One page is out. That is why it leans.\n\nIt was the page for Drawer 9.', facing='west')
    hung(k, 60, 9, 28)

    # between the third and the last: somebody has moved in
    k.bed(47, 3, 13, 'north', 'white').set(48, 3, 12, 'barrel[facing=up]').set(48, 4, 12, 'candle[candles=1,lit=true]')
    k.fill(46, 3, 18, 46, 3, 20, OAK).set(46, 4, 18, 'flower_pot').set(46, 4, 19, 'cake').set(46, 4, 20, 'candle[candles=2,lit=true]')
    k.chair(48, 3, 19, 'west', 'dark_oak_stairs')
    k.stove(46, 3, 23, 'east', 2)
    k.rug(47, 16, 50, 21, 3, 'red', 'white')
    carton(k, 50, 3, 24, 3, 3, 3, 'south')
    carton(k, 47, 3, 26, 2, 2, 2)
    for z in (15, 26):
        hung(k, 48, 6, z, 2)
    k.fill(47, 24, 20, 47, 24, 20, 'iron_chain[axis=y]').fill(47, 17, 20, 47, 23, 20, 'iron_chain[axis=y]').set(47, 16, 20, 'lantern[hanging=true]')

    # the one that lies open: the road goes through its rings
    for x0, x1 in ((12, 27), (33, 48)):
        k.fill(x0, 0, 43, x1, 1, 60, CLOUD)
        k.fill(x0, 1, 43, x1, 1, 43, 'light_gray_concrete').fill(x0, 1, 60, x1, 1, 60, 'light_gray_concrete')
    k.fill(28, 0, 41, 32, 0, 61, {'gray_concrete': 3, INK: 1})
    k.fill(14, 2, 45, 26, 4, 58, WHITE).fill(14, 3, 45, 26, 3, 58, SHRED).fill(34, 2, 45, 46, 2, 58, WHITE)
    for j, z in enumerate(range(46, 58, 2)):
        k.fill(15, 4, z, 15 + (9, 6, 9, 9, 3, 8)[j], 4, z, BAR).fill(36, 2, z, 36 + (8, 9, 5, 9, 8, 4)[j], 2, z, BAR)
    k.fill(21, 4, 56, 24, 4, 57, RED)
    for z in (46, 55):
        for i in range(400):
            t = math.pi * i / 399
            for r in (0, 0.9):
                k.fill(30 - (5.2 + r) * math.cos(t), 1.4 + (7.6 + r) * math.sin(t), z, 30 - (5.2 + r) * math.cos(t), 1.4 + (7.6 + r) * math.sin(t), z + 1, 'polished_andesite')
        k.fill(28, 0, z, 32, 0, z + 1, 'polished_andesite')
    # The lever, up.
    k.line((36, 3, 45), (39, 10, 43), 'polished_andesite', 0.6).ball(39, 11, 43, 1.4, INK)

    # one hundred and forty boxes, or what has been brought in of them
    for x, y, z in ((40, 1, 36), (44, 1, 36), (48, 1, 37), (41, 4, 36), (45, 4, 37), (43, 7, 36), (52, 1, 36), (56, 1, 39), (51, 1, 41), (60, 1, 36), (52, 4, 37)):
        carton(k, x, y, z, 3, 3, 3, ('south', 'east')[(x + y) % 2])
    for x, y, z in ((15, 1, 37), (18, 1, 36), (16, 4, 37), (4, 1, 41)):
        carton(k, x, y, z, 3, 3, 3, 'south')
    askew(k, (54, 2, 45), (1, 0.4, 0.5), (-0.4, 1, 0), (1.4, 1.4, 1.4), lambda u, v, w: 'light_gray_concrete' if v > 0.6 else WHITE)
    cart(k, 55, 1, 50, 'east', 'dark_oak', (WHITE, SHRED), 'dark_oak_trapdoor')
    k.lamp(35, 1, 42, 5, 'dark_oak_fence', 'south', foot='polished_blackstone_bricks').lamp(25, 1, 42, 5, 'dark_oak_fence', 'south', foot='polished_blackstone_bricks')
    k.lamp(52, 1, 55, 5, 'dark_oak_fence', 'west', foot='polished_blackstone_bricks').lamp(8, 1, 48, 5, 'dark_oak_fence', 'east', foot='polished_blackstone_bricks')
    # The dune has got as far as the corner of the shelf.
    for x in range(0, 24):
        for z in range(26, 52):
            h = 6.5 * math.exp(-((x - 8) / 4.4) ** 2 - ((z - 36) / 5.6) ** 2) + 0.5 * math.sin(x * 0.9 + z * 0.4) - 0.3
            for y in range(1, round(h) + 1):
                k.soft(x, y, z, SHRED)

    def yard(x, z):
        return min(math.hypot((x - 33) / 35, (z - 21) / 20), math.hypot((x - 32) / 27, (z - 46) / 18)) + 0.06 * math.sin(x * 0.55) * math.cos(z * 0.5)
    k.ground(LAID, yard, 5)
    finish(k)


# 2. The Pulp Mill

def bundle(k, x, y, z, w, h, d, cord='brown_terracotta'):
    """Reports in a bundle: sheet on sheet, the first page on top and one string round the lot."""
    for j in range(h):
        k.fill(x, y + j, z, x + w - 1, y + j, z + d - 1, (SHRED, WHITE)[(j + h) % 2])
    for j, i in enumerate(range(z + 1, z + d - 1, 2)):
        k.fill(x + 1, y + h - 1, i, x + w - 2 - (0, 2, 1)[j % 3], y + h - 1, i, BAR)
    m = x + w // 2
    return k.fill(m, y, z, m, y + h - 1, z, cord).fill(m, y, z + d - 1, m, y + h - 1, z + d - 1, cord).fill(m, y + h - 1, z, m, y + h - 1, z + d - 1, cord)


def pulp_mill(c):
    """A shredder with a mill inside it. The report going in at the top has been round nine times already."""
    k = Potter(c.build('paper_dunes_pulp_mill', (64, 54, 54), 'reports were sent here to be turned back into stock, and some of them have been through the press more often than they were ever read. One of them comes '
                       'out whole. It has come out bigger every time, so the mill had to be built up to it'), grain=(3.0, 2.2))
    AX, F, B = 27, 22, 14                                  # how high the rollers turn and where the front and the back one lie
    P0, P1 = 16, 44                                        # the report

    # two cheeks of cast iron with everything else between them
    def half(y):
        return 10 + max(0, 4 - y) * 0.9 if y <= AX else math.sqrt(max(0, 100 - (y - AX) ** 2)) if y <= AX + 10 else -1
    for x0, x1, out in ((8, 14, 7), (46, 52, 53)):
        for y in range(1, AX + 11):
            for z in range(3, 34):
                d = abs(z - 18)
                h = half(y)
                if d > h:
                    continue
                rim = h - d < 1.0 or (y > AX and math.hypot(y - AX, d) > 8.9)
                k.fill(x0, y, z, x1, y, z, DEEP if rim else 'air')
                k.set(x0, y, z, DEEP if rim else GREEN).set(x1, y, z, DEEP if rim else GREEN)
                if h - d < 2.2 or y > AX and math.hypot(y - AX, d) > 7.9:
                    k.set(out, y, z, DEEP)
                    if (y % 4 == 2 and h - d < 1.2) or (y > AX and int(math.degrees(math.atan2(y - AX, z - 18)) / 30) != int(math.degrees(math.atan2(y - AX, z - 19.2)) / 30) and h - d < 1.4):
                        k.set(out, y, z, IRON)
                elif math.hypot(y - AX, min(abs(z - F), abs(z - B))) < 2.4:
                    k.set(out, y, z, IRON)
        # Ribs on the plate, and eyes to look out of.
        for y in (9, 17):
            for z in range(9, 28):
                k.soft(out, y, z, 'dark_prismarine_slab[type=top]')
        for z in (13, 23):
            for a in range(-1, 2):
                for b in range(-1, 2):
                    if abs(a) + abs(b) < 2:
                        for x in (x0, x1):
                            k.set(x, 13 + a, z + b, 'glass')
                    else:
                        k.soft(out, 13 + a, z + b, 'dark_prismarine_stairs[facing=%s,half=%s]' % ('south' if b < 0 else 'north', 'bottom' if a < 0 else 'top'))

        # Their front and back edges: a panel between two ribs, with a window to every floor.
        for z, side in ((28, 1), (8, -1)):
            for y in range(5, 26):
                for x in (x0, x0 + 1, x1 - 1, x1):
                    k.set(x, y, z + side, DEEP)
                for x in range(x0 + 2, x1 - 1):
                    k.set(x, y, z, 'tinted_glass' if y % 8 in (3, 4) and x == x0 + 3 else IRON if y % 8 == 0 and x == x0 + 3 else GREEN)
            for x in range(x0, x1 + 1):
                k.set(x, 26, z + side, 'dark_prismarine_stairs[facing=%s]' % ('north' if side > 0 else 'south')).set(x, 4, z + side, DEEP)

    # the rollers: discs that cut and rings between them that push
    for cz in (F, B):
        for x in range(15, 46):
            r = 3.7 if x % 2 else 2.7
            for y in range(AX - 4, AX + 5):
                for z in range(cz - 4, cz + 5):
                    if math.hypot(y - AX, z - cz) <= r:
                        k.set(x, y, z, 'polished_deepslate' if x % 2 else IRON)

    # the report
    lit = {(P0 + 3 + u, 46 - v) for u, v in pixels('REPORT')[0]}
    red = {(P0 + 1 + u, 36 - v) for u, v in pixels('WEEK 53')[0]}

    def leaf(y):
        return 18 - 0.0125 * (y - AX) ** 2
    for y in range(22, 52):
        z = leaf(y) if y > AX else 18
        for x in range(P0, P1 + 1):
            if x + y > P1 + 48:
                continue
            if math.hypot(x - 19, y - 47.5) < 1.8 or math.hypot(x - 19, y - 32.5) < 1.8:
                continue
            bar = y in (40, 39) and (x in range(P0 + 2, P0 + 9) or x in range(P0 + 11, P0 + 15) or x in range(P0 + 17, P0 + 26))
            b = INK if (x, y) in lit or bar else RED if (x, y) in red else WHITE
            for zz in range(math.floor(z), math.floor(leaf(y - 1) if y > AX + 1 else z) + 1):
                k.set(x, y, zz, b)
        if y > 47:
            x = P1 + 48 - y
            k.set(x, y, math.floor(z) + 1, 'light_gray_concrete').set(x - 1, y - 1, math.floor(z) + 1, 'light_gray_concrete')

    # what comes out of it, a strip to every tooth
    for x in range(P0, P1 + 1):
        if x % 5 == 3:
            continue
        s = k.rng.random() * 1.6
        end = 1 if x % 7 else k.rng.randint(3, 9)
        for y in range(23, end - 1, -1):
            gap = 2.7 - max(0, y - 3) * 0.55
            if abs(x - 30) < gap:
                continue
            z = 19 + s * (23 - y) / 22 + max(0, 8 - y) ** 1.5 * 0.34
            k.set(x, y, z, BAR if (y * 7 + x * 13) % 23 < 2 or y in (12, 11) and x % 3 == 0 else (WHITE, SHRED, SHRED, 'smooth_quartz')[x % 4])
    for x in (27, 33):
        for y in range(1, 9):
            k.fill(x, y, 21, x, y, 23, SHRED if y != 4 else RED)

    # The heap it makes, which is where the dunes come from.
    def heap(x, z):
        lie = 6.4 * math.exp(-((x - 30) / 14.5) ** 2 - ((z - 31) / 6.5) ** 2) + 3.2 * math.exp(-((x - 42) / 7) ** 2 - ((z - 39) / 5) ** 2) + 2.6 * math.exp(-((x - 15) / 7) ** 2 - ((z - 40) / 5) ** 2)
        way = 30 + 2.2 * math.sin((z - 24) * 0.22)
        return lie * min(1, max(0, (abs(x - way) - 2.2) / 4.5)) - 0.15
    def lies(x, z):
        """Which strip it is that lies there, and what is printed on it."""
        n = round(x + 2.4 * math.sin(z * 0.27 + x * 0.05) + 1.1 * math.sin(z * 0.6 + 2))
        return BAR if (n * 7 + z * 5) % 41 == 0 else (WHITE, SHRED, SHRED, 'smooth_quartz', SHRED)[n % 5]
    for x in range(2, 62):
        for z in range(24, 52):
            h = round(heap(x, z))
            for y in range(1, h + 1):
                k.soft(x, y, z, lies(x, z) if y == h else SHRED)
            if h < 1 and heap(x, z) > 0.1:
                k.soft(x, 0, z, lies(x, z))
    for i, (x, z, a, r) in enumerate(((18, 33, 0.3, 2.6), (24, 38, 1.2, 2.0), (38, 34, 2.6, 3.0), (45, 38, 0.6, 2.4), (13, 41, 2.0, 2.2), (41, 44, 1.6, 1.8), (21, 29, 2.9, 2.2), (49, 34, 1.0, 2.0))):
        h = heap(x, z)
        for j in range(30):
            t = math.pi * 1.3 * j / 29 - 0.4
            k.soft(x + math.cos(a) * r * math.cos(t), h + 0.8 + r * math.sin(t), z + math.sin(a) * r * math.cos(t), BAR if j % 13 == 6 else (WHITE, SHRED)[i % 2])

    # the hall behind the strips
    k.fill(15, 0, 5, 45, 0, 24, {'stone_bricks': 4, 'polished_andesite': 2, 'cracked_stone_bricks': 1})

    def light(x, y, z, bay):
        k.window(x, 5, z, 'north', 3, 5, 'light_gray_stained_glass_pane', 'dark_oak_stairs', 'dark_oak_stairs').window(x, 19, z, 'north', 3, 4, 'light_gray_stained_glass_pane', 'dark_oak_stairs', 'dark_oak_stairs')
    k.wall(15, 5, 45, 5, 1, 29, 'north', {'stone_bricks': 5, 'cracked_stone_bricks': 1, 'andesite': 1}, BEAM, 6, 'polished_andesite', None, 'dark_oak_stairs', light, 'stone_brick_slab[type=bottom]')
    k.fill(15, 12, 5, 45, 12, 5, 'dark_oak_wood[axis=x]').fill(15, 16, 5, 45, 16, 5, 'dark_oak_wood[axis=x]')
    # The vat, with a stirrer that hangs from the back roller.
    for y in range(1, 7):
        k.disc(23, y, 12, 5.4, {'dark_oak_planks': 1} if y not in (2, 5) else IRON, inner=4.4 if y > 1 else 0)
    for y in range(2, 6):
        k.disc(23, y, 12, 4.4, {'smooth_quartz': 3, WHITE: 2, 'calcite': 1})
    k.fill(23, 6, 12, 23, 22, 12, BEAM).fill(20, 6, 12, 26, 6, 12, 'dark_oak_slab[type=bottom]').fill(23, 6, 9, 23, 6, 15, 'dark_oak_slab[type=bottom]').set(23, 6, 12, BEAM)
    gear(k, 23, 21, 12, 3, 'y', 'gray_concrete', IRON)
    k.flight(15, 1, 8, 'east', 6, 1, 'dark_oak_stairs')
    # The press, with a screw as thick as a man.
    for x in (33, 41):
        k.fill(x, 1, 11, x, 13, 12, BEAM)
    k.fill(32, 13, 11, 42, 14, 12, 'dark_oak_wood[axis=x]').fill(34, 1, 9, 40, 1, 14, 'polished_andesite')
    for y in range(8, 16):
        k.fill(37, y, 11, 37, y, 12, IRON if y % 2 else 'polished_deepslate')
    for y in range(2, 7):
        k.fill(35, y, 10, 39, y, 13, (WHITE, SHRED)[y % 2])
    k.fill(35, 7, 10, 39, 7, 13, OAK).fill(34, 8, 11, 40, 8, 12, 'dark_oak_wood[axis=x]')
    for x in (34, 40):
        k.set(x, 2, 9, 'water_cauldron[level=3]').set(x, 2, 14, 'water_cauldron[level=2]')
    k.set(38, 8, 13, 'air')
    bundle(k, 42, 1, 16, 3, 3, 3)
    bundle(k, 15, 1, 16, 3, 2, 4)
    k.set(44, 1, 7, 'barrel[facing=up]').set(44, 1, 8, 'barrel[facing=up]').set(44, 2, 7, 'barrel[facing=west]')
    for x, y, z in ((19, 9, 18), (30, 11, 17), (41, 9, 18)):
        k.set(x, y, z, 'lantern[hanging=true]')
        for q in range(y + 1, 24):
            if not k.empty(x, q, z):
                break
            k.set(x, q, z, 'iron_chain[axis=y]')

    # the west cheek: the boiler, the beds over it and the table where the staples come out
    for y0, stair in ((8, (9, 1, 25, 'north')), (16, (13, 9, 13, 'south'))):
        k.fill(9, y0, 9, 13, y0, 27, OAK)
        k.flight(*stair, 8, 2, 'dark_oak_stairs')
    k.fill(9, 24, 9, 13, 24, 27, OAK)
    for y in range(25, 37):
        for z in range(9, 28):
            for x in range(9, 14):
                if abs(z - 18) < half(y) - 0.9:
                    k.set(x, y, z, DEEP)
    k.fill(9, 0, 9, 13, 0, 27, 'polished_andesite')
    k.air(14, 1, 19, 14, 4, 21).air(14, 1, 11, 14, 3, 12)
    k.fill(9, 1, 9, 12, 7, 12, 'bricks').set(12, 1, 11, 'blast_furnace[facing=east,lit=true]').set(12, 1, 10, 'blast_furnace[facing=east,lit=true]').set(12, 3, 10, 'iron_trapdoor[facing=east,half=bottom,open=true]')
    k.set(11, 1, 14, 'coal_block').set(10, 1, 14, 'coal_block').set(10, 2, 14, 'coal_block').set(9, 1, 15, 'coal_block')
    for x in range(4, 9):
        k.fill(x, 3, 10, x, 4, 11, 'bricks')
    k.chimney(3, 9, 1, 43, {'bricks': 6, 'mud_bricks': 1, 'granite': 1}, 3, 'brick_stairs')
    k.fill(2, 1, 8, 6, 3, 12, 'bricks').air(4, 4, 10, 4, 42, 10)
    for y in (16, 30):
        k.ring(2, y, 8, 6, y, 12, 'brick_slab[type=bottom]')
    k.bed(9, 9, 10, 'north', 'light_gray').bed(11, 9, 10, 'north', 'white').set(10, 9, 9, 'barrel[facing=up]').set(10, 10, 9, 'candle[candles=1,lit=true]').set(9, 9, 27, 'barrel[facing=up]').set(12, 9, 27, 'dark_oak_stairs[facing=south]').set(11, 9, 26, 'flower_pot')
    hung(k, 11, 11, 15)
    hung(k, 11, 4, 23)
    k.table(10, 17, 23, 2, 4, 'dark_oak').set(10, 18, 23, 'iron_chain[axis=z]').set(11, 18, 24, 'heavy_weighted_pressure_plate').set(10, 18, 25, 'candle[candles=3,lit=true]').set(11, 18, 26, WHITE).chair(9, 17, 24, 'east', 'dark_oak_stairs').chair(12, 17, 25, 'west', 'dark_oak_stairs')
    k.set(9, 17, 9, 'raw_iron_block').set(10, 17, 9, 'raw_iron_block').set(9, 18, 9, 'raw_iron_block').set(9, 17, 10, 'raw_iron_block').set(11, 17, 9, 'heavy_weighted_pressure_plate')
    k.loot(9, 17, 27, 'north', kind='barrel')
    hung(k, 11, 20, 21)
    k.note(13, 17, 26, 'Staples Out', 'Staples taken out today: nine kilos.\nPins: two.\nTeeth: one. It is not from here.', 'Do not put your hand between the rollers. Do not read what is on the table. In that order.', facing='west')

    # a gantry over the vats from one cheek to the other, with sheets hung up to dry
    k.fill(15, 16, 6, 45, 16, 9, 'dark_oak_slab[type=top]').air(14, 17, 7, 14, 19, 8).air(46, 17, 7, 46, 19, 8)
    k.air(9, 17, 6, 13, 19, 8).fill(9, 16, 6, 14, 16, 8, OAK).air(46, 17, 6, 51, 19, 8).fill(46, 16, 6, 51, 16, 8, OAK)
    for x in range(15, 46):
        k.set(x, 17, 9, 'dark_oak_fence')
        if x % 6 == 3:
            k.fill(x, 1, 9, x, 15, 9, BEAM)
    for z in (11, 15):
        for x in range(16, 45):
            if not k.empty(x, 21, z):
                continue
            k.set(x, 21, z, 'iron_chain[axis=x]')
            if x % 4 in (1, 2) and x not in (21, 22, 23, 24, 25, 37):
                k.fill(x, 18, z, x, 20, z, 'white_stained_glass_pane')

    # the east cheek: up past the axles
    for y0 in (16, 30):
        k.fill(47, y0, 9 if y0 < 20 else 11, 51, y0, 27 if y0 < 20 else 25, OAK)
    k.fill(47, 1, 9, 51, 15, 27, 'dark_prismarine')
    for z in (F, B):
        k.fill(46, AX, z, 53, AX, z, IRON).fill(8, AX, z, 14, AX, z, IRON)
    k.flight(49, 17, 10, 'south', 14, 2, 'dark_oak_stairs')
    k.fill(46, AX, F, 53, AX, F, IRON)
    k.air(50, 17, 10, 51, 19, 27)
    k.desk(51, 17, 23, 'west', 2, 'dark_oak').chair(49, 17, 24, 'east', 'dark_oak_stairs').set(47, 17, 27, 'barrel[facing=up]').set(47, 18, 27, 'flower_pot')
    k.note(50, 17, 26, 'Shift Sheet', 'Pulped today: eleven tonnes of reports. Reports requested today: ███████. Reports pulped before they were requested: all of them.',
           'A page came back out of the press whole. We checked the vat. We checked the page. The page said ███ ██ ████ and the date was next week. We sent it round again.',
           'It has been round nine times. It comes back bigger. We have built the rollers up to it twice.', facing='north')
    hung(k, 50, 19, 20)
    hung(k, 48, 33, 17)
    k.set(51, 31, 20, 'lever[face=floor,facing=east]').set(51, 31, 17, 'barrel[facing=up]')

    # behind the page and up the rest it leans on
    k.air(46, 31, 11, 46, 33, 12).fill(15, 30, 9, 46, 30, 13, 'dark_oak_slab[type=top]').fill(15, 30, 10, 46, 30, 12, OAK)
    k.flight(42, 31, 11, 'west', 15, 2, 'dark_oak_stairs')
    k.fill(15, 45, 7, 27, 45, 11, 'dark_oak_slab[type=top]').fill(16, 45, 8, 27, 45, 10, OAK)
    for x in (15, 21, 27, 33, 39, 45):
        top = 50 if x < 30 else 48
        k.fill(x, 30, 6, x, 45 if x < 30 else top, 6, BEAM)
        for y in range(31, top + 1):
            z = leaf(y) - 1.4
            k.set(x, y, z, BEAM)
        k.fill(x, top, 6, x, top, math.floor(leaf(top)) - 1, 'dark_oak_wood[axis=z]')
        if x not in (33, 39):
            k.line((x, 31, 6), (x, 41, 11), 'stripped_dark_oak_wood[axis=y]')
    k.fill(15, 48, 6, 45, 48, 6, 'dark_oak_wood[axis=x]').fill(15, 38, 6, 45, 38, 6, 'dark_oak_wood[axis=x]')
    k.fill(15, 46, 7, 15, 46, 11, 'dark_oak_fence').fill(16, 46, 7, 26, 46, 7, 'dark_oak_fence').fill(28, 46, 8, 28, 46, 9, 'dark_oak_fence')
    k.air(16, 46, 8, 27, 48, 11).air(28, 46, 10, 28, 49, 11)
    k.fill(16, 45, 11, 27, 45, 12, OAK).air(16, 46, 11, 24, 49, 12)
    k.loot(16, 46, 8, 'east').stand(23, 46, 8, 0, 'unread').set(25, 46, 8, 'barrel[facing=up]').set(25, 47, 8, 'candle[candles=3,lit=true]')
    k.note(20, 46, 8, 'What It Says', 'We came up to read it before it went in. It is a report on this mill. It is quite fair.', 'The last line is that somebody came up here to read the last line.\n\nWe let go of it then.', facing='south')
    k.set(24, 48, 9, 'lantern[hanging=true]').set(24, 49, 9, 'dark_oak_fence').fill(24, 49, 7, 24, 49, 9, 'dark_oak_fence').fill(24, 46, 7, 24, 48, 7, 'dark_oak_fence')

    # the drive: two wheels that turn against one another and one crank for all of it
    for z in (F, B):
        gear(k, 54, AX, z, 3, 'x', 'gray_concrete', IRON)
    gear(k, 54, 15, 19, 7, 'x', 'gray_concrete', IRON)
    for y in range(13, 18):
        for z in range(17, 22):
            if math.hypot(y - 15, z - 19) < 2.3:
                k.set(55, y, z, 'polished_deepslate').set(56, y, z, IRON if math.hypot(y - 15, z - 19) < 1.2 else 'air')
    k.fill(52, 15, 19, 58, 15, 19, IRON)
    k.line((57, 15, 19), (57, 5, 27), 'polished_deepslate', 0.7)
    k.fill(57, 5, 27, 62, 5, 27, IRON).fill(59, 4, 26, 62, 6, 28, RED).fill(63, 5, 27, 63, 5, 27, IRON)

    # outside: tomorrow's
    bundle(k, 20, 1, 0, 7, 5, 5)
    bundle(k, 33, 1, 0, 8, 4, 5)
    bundle(k, 21, 6, 1, 5, 2, 3)
    bundle(k, 57, 1, 34, 5, 4, 6)
    bundle(k, 55, 1, 42, 6, 3, 5)
    bundle(k, 57, 5, 35, 4, 3, 4)
    cart(k, 47, 1, 45, 'east', 'dark_oak', (WHITE, SHRED), 'dark_oak_trapdoor')
    k.lamp(24, 1, 47, 5, 'dark_oak_fence', 'east', foot='polished_blackstone_bricks').lamp(36, 1, 47, 5, 'dark_oak_fence', 'west', foot='polished_blackstone_bricks')

    def yard(x, z):
        return min(math.hypot((x - 31) / 33, (z - 18) / 21), math.hypot((x - 32) / 31, (z - 37) / 17)) + 0.06 * math.sin(x * 0.5) * math.cos(z * 0.6)
    k.ground(LAID, yard, 5)
    finish(k)


# 3. The Duplication Office

# The one it was copied from and what was left of it every time. The last is the one nobody ordered.
COPIES = (
    dict(wall={'bricks': 8, 'mud_bricks': 1}, trim=WHITE, step='white_concrete', roof='deepslate_tiles', slope='deepslate_tile', glass='glass_pane', door='mangrove_door', sign=RED, floor='spruce_planks', wood='dark_oak',
         seat='dark_oak_stairs', lamp='lantern', leaf='flowering_azalea_leaves[persistent=true]', post='dark_oak_fence', ink=INK, carpet='red', word='COPY'),
    dict(wall={CARBON: 6, 'blue_concrete': 1}, trim='packed_ice', step='white_concrete', roof='blue_concrete', slope='blue_concrete', glass='light_blue_stained_glass_pane', door='warped_door', sign='packed_ice',
         floor='blue_wool', wood='warped', seat='blue_concrete_stairs', lamp='soul_lantern', leaf='blue_wool', post='warped_fence', ink='blue_concrete', carpet='blue', word='COPY'),
    dict(wall={'packed_ice': 1}, trim=WHITE, step='white_concrete', roof='light_blue_terracotta', slope='white_concrete', glass='white_stained_glass_pane', door='pale_oak_door', sign=WHITE,
         floor='light_blue_terracotta', wood='pale_oak', seat='light_gray_concrete_stairs', lamp='soul_lantern', leaf='packed_ice', post='pale_oak_fence', ink='light_blue_terracotta', carpet='light_blue', word='CO Y'),
    dict(wall={'light_blue_stained_glass': 1}, trim='white_stained_glass', step=WHITE, roof='light_gray_stained_glass', slope='white_concrete', glass=None, door=None, sign='white_stained_glass', floor='white_stained_glass', wood=None,
         seat='smooth_quartz_stairs', lamp=None, leaf='light_gray_stained_glass', post='white_stained_glass_pane', ink='light_gray_concrete', carpet='white', word='C'),
)


def office(k, X, Y, Z, n):
    """The office, as often as it is asked for. X, Y, Z is its north west corner at the level of the floor, n is which copy it is from 0 on. It is always the same office."""
    p = COPIES[n]
    wall, trim, roof = p['wall'], p['trim'], p['roof']
    faint = n == 3

    def put(u, y, w, block):
        if block:
            k.set(X + u, Y + y, Z + w, block)

    def box(u0, y0, w0, u1, y1, w1, block):
        if block:
            k.fill(X + u0, Y + y0, Z + w0, X + u1, Y + y1, Z + w1, block)
    # two floors of wall with piers, a course between them and a cornice
    box(-1, 0, -1, 12, 0, 14, trim)
    box(0, 0, 0, 11, 0, 13, p['floor'])
    for y in range(1, 13):
        for u in range(12):
            for w in range(14):
                if u in (0, 11) or w in (0, 13):
                    if faint and (u * 5 + y * 3 + w * 7) % 11 < 5 and y not in (6, 12):
                        continue
                    put(u, y, w, trim if y in (6, 12) else wall)
                elif y in (6, 12):
                    put(u, y, w, p['floor'])
                else:
                    put(u, y, w, 'air')
    for u in (0, 4, 7, 11):
        for w in (-1, 14):
            box(u, 1, w, u, 11, w, trim if u in (0, 11) else wall)
    for w in (0, 4, 9, 13):
        for u in (-1, 12):
            box(u, 1, w, u, 11, w, trim if w in (0, 13) else wall)
    for y, block in ((6, p['step'] + '_slab[type=top]'), (12, p['step'] + '_stairs[facing=%s,half=top]')):
        if faint:
            break
        for u in range(-1, 13):
            for w, way in ((-1, 'south'), (14, 'north')):
                put(u, y, w, block % way if '%' in block else block)
        for w in range(0, 14):
            for u, way in ((-1, 'east'), (12, 'west')):
                put(u, y, w, block % way if '%' in block else block)
    # windows, all of them where they were drawn, nearly
    for y0 in (2, 8):
        for u0, u1 in ((1, 3), (8, 10), (5, 6)):
            for w, side in ((13, 1), (0, -1)):
                if u0 == 5 and side == 1 and y0 == 2:
                    continue
                blind = n == 1 and (u0, side, y0) == (8, 1, 8)
                box(u0, y0, w, u1, y0 + 2, w, trim if blind else p['glass'] or 'air')
                if not faint:
                    box(u0, y0 - 1, w + side, u1, y0 - 1, w + side, p['step'] + '_stairs[facing=%s,half=top]' % ('north' if side > 0 else 'south'))
        for w0, w1 in ((1, 3), (10, 12), (5, 8)):
            for u, side in ((11, 1), (0, -1)):
                if w0 == 5 and y0 == 2:
                    continue
                box(u, y0, w0, u, y0 + 2, w1, p['glass'] or 'air')
                if not faint:
                    box(u + side, y0 - 1, w0, u + side, y0 - 1, w1, p['step'] + '_stairs[facing=%s,half=top]' % ('west' if side > 0 else 'east'))
    # the ways in: one at the front and one on each side
    box(5, 1, 13, 6, 3, 14, 'air')
    box(4, 4, 14, 7, 4, 15, p['step'] + '_slab[type=bottom]')
    if n in (0, 1):
        k.door(X + 6, Y + 1, Z + 13, 'south', p['door'], True)
        box(5, 3, 13, 6, 3, 13, p['glass'])
    if n == 1:                                              # there is a second one, upstairs
        box(5, 7, 13, 6, 9, 14, 'air')
        k.door(X + 6, Y + 7, Z + 13, 'south', p['door'], True)
        box(5, 6, 14, 6, 6, 14, p['step'] + '_slab[type=top]')
    for u in (0, 11):
        box(u, 1, 6, u, 3, 7, 'air')
        box(u + (1 if u else -1), 1, 6, u + (1 if u else -1), 3, 7, 'air')
        box(u + (1 if u else -1), 4, 5, u + (1 if u else -1), 4, 8, p['step'] + '_slab[type=bottom]')
    if n == 0:                                              # there was never anything on that side
        box(0, 1, 6, 0, 3, 7, 'cracked_stone_bricks')
    # the stairs
    k.flight(X + 9, Y + 1, Z + 2, 'west', 6, 2, p['seat'])
    k.flight(X + 2, Y + 7, Z + 5, 'south', 6, 2, p['seat'])
    for u in range(3, 10):
        put(u, 7, 3, p['post'])
    # the roof, which slipped on the third
    du, dw = (-2, 1) if n == 2 else (0, 0)
    if n == 2:
        box(-2, 12, 1, -1, 12, 14, p['floor'])
        box(0, 12, 14, 9, 12, 14, p['floor'])
    for j, i in enumerate((0, 0, 1, 1, 2, 2)):
        for u in range(i, 12 - i):
            for w in range(i, 14 - i):
                if u in (i, 11 - i) or w in (i, 13 - i):
                    if faint and not (u in (i, 11 - i) and w in (i, 13 - i) or (u * 3 + w) % 5 == 0):
                        continue
                    put(u + du, 13 + j, w + dw, roof)
        if j in (2, 4) and not faint:
            for u in range(i - 1, 13 - i):
                for w, way in ((i - 1, 'south'), (14 - i, 'north')):
                    put(u + du, 13 + j, w + dw, '%s_stairs[facing=%s]' % (p['slope'], way))
            for w in range(i, 14 - i):
                for u, way in ((i - 1, 'east'), (12 - i, 'west')):
                    put(u + du, 13 + j, w + dw, '%s_stairs[facing=%s]' % (p['slope'], way))
    if faint:
        for u in range(2, 10, 3):
            box(u, 19, 2, u, 19, 11, roof)
    else:
        box(2 + du, 19, 2 + dw, 9 + du, 19, 11 + dw, roof)
        for u in range(1, 11):
            for w, way in ((1, 'south'), (12, 'north')):
                put(u + du, 19, w + dw, '%s_stairs[facing=%s]' % (p['slope'], way))
        for w in range(2, 12):
            for u, way in ((1, 'east'), (10, 'west')):
                put(u + du, 19, w + dw, '%s_stairs[facing=%s]' % (p['slope'], way))
    # the clock. It is ten past ten, then ten to two, then it is not anything
    if not faint:
        box(3 + du, 13, 12 + dw, 8 + du, 18, 13 + dw, trim)
        box(4 + du, 14, 14 + dw, 7 + du, 17, 14 + dw, WHITE if n < 2 else trim)
        for u, y in ((4, 14), (7, 14), (4, 17), (7, 17)):
            put(u + du, y, 14 + dw, p['ink'])
        for u, y in (((5, 15), (5, 16), (6, 15)), ((6, 15), (6, 16), (5, 15)), ())[n]:
            put(u + du, y, 14 + dw, p['sign'])
        for u in range(2, 10):
            put(u + du, 19, 13 + dw, '%s_stairs[facing=%s]' % (p['slope'], 'east' if u < 4 else 'west') if u in (2, 3, 8, 9) else roof)
        box(4 + du, 20, 12 + dw, 7 + du, 20, 13 + dw, roof)
        box(3 + du, 13, 11 + dw, 8 + du, 18, 11 + dw, trim)
    # A window on each side under the roof.
    for u in (0, 11):
        if n != 2:
            box(u, 14, 6, u + (1 if u == 0 else -1), 15, 7, p['glass'] or 'air')
    # the chimney, and the word on the roof
    lift = 3 if n == 2 else 0
    if faint:
        box(9, 19, 2, 9, 25, 2, trim)
    else:
        box(8 + du, 20 + lift, 2 + dw, 9 + du, 24 + lift, 3 + dw, wall)
        box(8 + du, 25 + lift, 2 + dw, 9 + du, 25 + lift, 3 + dw, p['step'] + '_slab[type=bottom]')
        if lift:
            box(8 + du, 20, 2 + dw, 8 + du, 20 + lift - 1, 2 + dw, 'iron_chain[axis=y]')
        if n == 0:
            put(8, 25, 2, 'campfire[lit=true,signal_fire=false]')
    lit = pixels(p['word'])[0]
    for u, v in lit:
        put(u - 2 + du, 24 - v - (1 if n == 2 and u > 11 else 0), 11 + dw, p['sign'])
    box(-1 + du, 22, 10 + dw, (12 if not faint else 3) + du, 22, 10 + dw, p['post'])
    for u in (3, 8):
        box(u + du, 20, 10 + dw, u + du, 22, 10 + dw, p['post'])

    # inside. Down here is the machine, over it the desks and under the roof whoever had the late shift
    W = p['wood']
    if not faint:
        lamp = p['lamp'] + '[hanging=true]'
        for u, y, w in ((3, 5, 8), (8, 5, 8), (5, 11, 8), (8, 11, 5)):
            if n < 2 or (u + w) % 2:
                put(u, y, w, lamp)
        put(5 + du, 18, 7 + dw, lamp)
        # The machine: a drum, the paper going in, the paper coming out and the handle.
        box(8, 1, 10, 9, 1, 12, 'polished_deepslate' if n == 0 else trim)
        put(8, 2, 11, 'stripped_dark_oak_log[axis=x]' if n == 0 else p['roof'])
        put(9, 2, 11, 'stripped_dark_oak_log[axis=x]' if n == 0 else p['roof'])
        put(8, 2, 10, WHITE)
        put(9, 2, 10, WHITE)
        put(8, 2, 12, 'smooth_quartz_slab[type=bottom]')
        put(7, 1, 12, WHITE)
        put(7, 2, 12, WHITE if n else SHRED)
        put(10, 2, 11, 'lever[face=wall,facing=east]')
        k.desk(X + 1, Y + 1, Z + (9 if n != 2 else 10), 'east', 3 if n != 2 else 2, W, ('candle[candles=2,lit=%s]' % str(n == 0).lower(), 'flower_pot') if n < 2 else ())
        k.chair(X + 3, Y + 1, Z + 10, 'west', p['seat'])
        k.rug(X + 4, Z + 5, X + 7, Z + 9, Y + 1, p['carpet'])
        put(1, 1, 3, 'barrel[facing=up]' if n == 0 else p['roof'])
        put(1, 2, 3, 'flower_pot' if n == 0 else 'air')
        put(1, 1, 4, p['post'])
        put(1, 2, 4, p['post'])
        # Upstairs.
        for w in (5, 9):
            box(6, 7, w, 7, 7, w, W + '_slab[type=top]')
            put(6, 8, w, 'white_carpet')
            put(7, 8, w, 'candle[candles=%d,lit=%s]' % (2, str(n == 0).lower()))
            if n < 2 or w == 5:
                k.chair(X + 6, Y + 7, Z + w + 1, 'north', p['seat'])
        for w in range(7, 12):
            for y in range(7, 10 - (n == 2)):
                put(10, y, w, 'bookshelf' if n == 0 else p['floor'] if (w + y) % (4 - n) else trim)
        put(10, 7, 12, 'barrel[facing=up]' if n == 0 else trim)
        # Under the roof.
        k.bed(X + 8 + du, Y + 13, Z + 5 + dw, 'north', ('red', 'blue', 'light_gray')[n])
        put(7 + du, 13, 4 + dw, 'barrel[facing=up]' if n == 0 else trim)
        put(7 + du, 14, 4 + dw, 'candle[candles=1,lit=%s]' % str(n == 0).lower())
        k.table(X + 5 + du, Y + 13, Z + 8 + dw, 2, 1, W)
        put(5 + du, 14, 8 + dw, 'cake' if n == 0 else 'white_carpet')
        k.chair(X + 7 + du, Y + 13, Z + 8 + dw, 'west', p['seat'])
    # in front: a lamp, two round bushes and a letter box, every time
    for u, r in ((-0.5, 1.6), (11.5, 1.6)):
        k.ball(X + u, Y + 2, Z + 19, r, p['leaf'])
    put(3, 1, 20, p['post'])
    box(3, 1, 20, 3, 5, 20, p['post'])
    put(3, 6, 20, p['lamp'] or 'white_stained_glass')
    box(8, 1, 20, 8, 2, 20, (RED, 'blue_concrete', 'light_blue_terracotta', 'white_stained_glass')[n])
    return k


def duplication_office(c):
    """A pad of forms with its leaves pushed out from under one another, and the same office on every one of them."""
    k = Potter(c.build('paper_dunes_duplication_office', (71, 39, 48), 'an office was copied twice for the record, each copy from the last, with carbon paper as big as a field. It gets a little less certain as you go from one to the '
                       'next. There is a fourth. It was not ordered and it is the only one with somebody still in it'), grain=(3.3, 2.1))
    X, Y, Z = (4, 21, 38, 55), (9, 6, 3, 0), (7, 9, 11, 13)

    # the pad: a white leaf, a carbon, a white leaf, a carbon
    for n in (3, 2, 1, 0):
        x1, z0, z1, y = X[n] + 12, Z[n] - 5, Z[n] + 27, Y[n]
        x0 = (1, 2, 0, 1)[n]
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                far = (x1 - x) + (z1 - z)
                lift = max(0, 5 - far)
                edge = min(x - x0, x1 - x, z - z0, z1 - z)
                k.fill(x, max(0, y - 1), z, x, y, z, WHITE)
                if lift and n < 3:
                    k.fill(x, y - 1, z, x, y, z, 'air').fill(x, y + lift // 2, z, x, y + (lift + 1) // 2, z, WHITE)
                if edge == 2 and z > Z[n] + 15 and far > 9:
                    k.set(x, y, z, COPIES[n]['ink'])
        if n < 3:
            for x in range(x0 - (x0 > 0), x1 + 2):
                for z in range(z0 - 1, z1 + 2):
                    if (x * 7 + z * 3) % 13 or x0 <= x <= x1 and z0 <= z <= z1:
                        k.set(x, y - 2, z, CARBON)
        written(k, '%d/3' % (n + 1), X[n] + 1, y, Z[n] + 21, RED if n in (0, 3) else COPIES[n]['ink'])

    # the office, the office, the office and the office
    for n in range(4):
        office(k, X[n], Y[n], Z[n], n)
        if n:
            # Down to the next leaf, wide enough for how far that one has slipped.
            k.air(X[n] - 4, Y[n] + 1, Z[n] + 4, X[n] - 2, Y[n] + 7, Z[n] + 7)
            k.flight(X[n] - 2, Y[n] + 1, Z[n] + 7, 'west', 3, 4, ('white_concrete_stairs', 'blue_concrete_stairs', 'light_gray_concrete_stairs')[n - 1], under=WHITE)
    # Up to the first: cards with their numbers cut off.
    k.flight(8, 1, 44, 'north', 9, 4, 'white_concrete_stairs', under=WHITE)
    for i in range(9):
        k.set(7, 1 + i, 44 - i, CARBON).set(12, 1 + i, 44 - i, CARBON)
        if i:
            k.fill(7, 1, 44 - i, 7, i, 44 - i, WHITE).fill(12, 1, 44 - i, 12, i, 44 - i, WHITE)

    x, y, z = X[0], Y[0], Z[0]
    k.note(x + 3, y + 1, z + 5, 'Distribution', 'One copy to the file. One copy to the sender. One copy to the person ██████ ██ ██ ████████. A fourth was made by mistake and is still on the machine.',
           'The second office is the first with the light turned down. The third is the second. We have not been round to see if there is a fourth.', facing='east')
    x, y, z = X[2], Y[2], Z[2]
    k.note(x + 5, y + 7, z + 11, 'Distribution, Copy', 'One copy to the file. One copy to the ████. One copy to ██████████████.',
           'This is a copy of a copy of a copy. The ink is nearly gone. It says that this is not the original. It does not say what is.', facing='north')
    x, y, z = X[3], Y[3], Z[3]
    # The fourth: what a desk looks like when only its edges came through, and somebody's supper.
    k.fill(x + 6, y + 1, z + 9, x + 8, y + 1, z + 9, 'white_stained_glass').set(x + 7, y + 1, z + 11, 'smooth_quartz_stairs[facing=south]').set(x + 6, y + 2, z + 9, 'candle[candles=1,lit=true]')
    k.fill(x + 6, y + 7, z + 6, x + 8, y + 7, z + 6, 'white_stained_glass').set(x + 7, y + 7, z + 8, 'smooth_quartz_stairs[facing=south]').set(x + 8, y + 8, z + 6, 'white_candle[candles=3,lit=true]').set(x + 6, y + 8, z + 6, 'cake')
    k.loot(x + 8, y + 13, z + 4, 'south').loot(x + 9, y + 13, z + 4, 'south', kind='barrel').stand(x + 5, y + 13, z + 9, 0, 'unread')
    k.set(x + 7, y + 13, z + 4, 'white_candle[candles=2,lit=true]')
    k.note(x + 8, y + 13, z + 9, 'D stri ut on', 'One c py to the f le. O e copy to the se der. On    py to        .', 'There is a chair at the desk in the first three. In this one there is somebody in it.\n\nHe would like a copy.', facing='west')
    for a, b, d in ((5, 4, 4), (5, 10, 7), (6, 16, 7)):
        k.set(x + a, y + b, z + d, 'light[level=11]')

    # what the wind has had
    for x, z in ((22, 42), (30, 45), (44, 44), (53, 45), (3, 44), (64, 44)):
        askew(k, (x, 1, z), (1, 0.2, 0.4), (-0.2, 1, 0.3), (1.6, 0.5, 2.2), lambda u, v, w: WHITE)
    folded(k, 18, 2, 43, 2.0, WHITE, SHRED, 5)
    folded(k, 48, 2, 45, 1.7, WHITE, SHRED, 9)

    def yard(x, z):
        return ((abs(x - 34.5) / 37) ** 3.2 + (abs(z - 25) / 26) ** 3.2) ** (1 / 3.2) + 0.05 * math.sin(x * 0.45) * math.cos(z * 0.5)
    k.ground(LAID, yard, 4)
    finish(k)


# 4. The Wrong Drawer

def wrong_drawer(c):
    """A round card index with its middle taken out: twenty six cards as high as towers, one that does not belong between them, a ramp threaded through all of them and Drawer 9."""
    k = Potter(c.build('paper_dunes_wrong_drawer', (101, 63, 102), 'the index the Misfiled was put in. The cards run from A to Z round an open floor and there is one more of them than there are letters. The drawer it was in has been '
                       'pulled out as far as it goes and the way down is in there'), grain=(3.2, 2.3))
    CX, CZ = 50, 49
    IN, OUT = 27, 43
    PANEL = 'spruce_planks'

    def polar(x, z):
        return math.hypot(x - CX, z - CZ), math.degrees(math.atan2(z - CZ, x - CX)) % 360

    def at(r, deg):
        return CX + r * math.cos(math.radians(deg)), CZ + r * math.sin(math.radians(deg))

    def rise(deg):
        """How high the ramp is there. It starts in the east, goes round by the south and ends over its own beginning."""
        return 7 + 34 * min(1, max(0, (deg - 12) / 326))

    # the floor: index squares and the stamp that everything got sooner or later
    word = pixels('FILED')[0]
    for x in range(CX - 28, CX + 29):
        for z in range(CZ - 28, CZ + 29):
            r, a = polar(x, z)
            if r > IN + 0.6:
                continue
            i, j = (x - CX + 63) % 7, (z - CZ + 63) % 7
            b = 'light_gray_concrete' if i == 3 or j == 3 else WHITE if ((x - CX + 60) // 7 + (z - CZ + 60) // 7) % 2 else SHRED
            if (x - CX + 9, z - CZ + 2) in word or 11.4 < r < 13.1 and (x * 5 + z * 3) % 17:
                b = STAMP if (x * 7 + z) % 6 == 0 else RED
            elif 24.6 < r < 25.7:
                b = BAR
            k.set(x, 0, z, b)

    # the tray: a ring of cards on edge between two rims of wood, with drawer fronts all round the inside
    gate = 7.5                                              # half as wide as the gap for the drawer
    for x in range(CX - OUT - 2, CX + OUT + 3):
        for z in range(CZ - OUT - 2, CZ + OUT + 3):
            r, a = polar(x, z)
            if r < IN - 0.5 or r > OUT + 1.2 or z > CZ and abs(x - CX) < gate:
                continue
            k.set(x, 0, z, STACK)
            if r < IN + 0.6 or r >= OUT:
                k.fill(x, 1, z, x, 5, z, PANEL).set(x, 1, z, OAK).set(x, 6, z, OAK).set(x, 7, z, 'dark_oak_slab[type=bottom]')
            else:
                k.fill(x, 1, z, x, 5, z, STACK).set(x, 6, z, (WHITE, SHRED, WHITE, 'smooth_quartz', SHRED)[int(a * 0.9) % 5])
    # Fronts: a frame, a label and a knob to every one of them. Inside they are small, outside they are as big as doors.
    for n in range(45):
        a = 4 + n * 8
        if abs(a - 90) < 17 or min(a % 90, 90 - a % 90) < 6 and abs(a - 90) > 20:
            continue
        for d in (-3.4, 3.4):
            x, z = at(IN - 0.2, a + d)
            k.fill(x, 1, z, x, 6, z, BEAM)
        x, z = at(IN - 0.2, a)
        k.set(x, 4, z, WHITE).set(x, 2, z, IRON)
        for d in (-1.7, 1.7):
            x, z = at(IN - 0.2, a + d)
            k.set(x, 4, z, WHITE if (n * 7 + int(d)) % 5 else BAR)
    for n in range(36):
        a = 5 + n * 10
        if abs(a - 90) < 14:
            continue
        x, z = at(OUT + 1.6, a)
        k.fill(x, 1, z, x, 7, z, BEAM)
        x, z = at(OUT + 1.6, a + 5)
        if min((a + 5) % 90, 90 - (a + 5) % 90) > 5:
            k.set(x, 4, z, WHITE).set(x, 3, z, IRON)

    # the cards
    cards = []
    names = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
    names.insert(17, '9')
    for i, name in enumerate(names):
        a = 7 + 12.2 * i if i < 6 else 103 + 12.15 * (i - 6)
        cards.append((a, name))

    def card(a, name, i):
        """One of them: ruled, written on, struck out, with its letter on a tab and a hole where the ramp goes through."""
        wrong = name == '9'
        co, si = math.cos(math.radians(a)), math.sin(math.radians(a))
        t = rise(a)
        top = math.ceil(t) + (9 if not wrong else 14)
        r0, r1 = (28.6, 42.4) if not wrong else (30.6, 45.4)
        shift = (0.4, 3.0, 5.4)[i % 3]                      # the tabs take turns
        lit = pixels(name)[0]
        rnd = [k.rng.randint(3, 11) for _ in range(20)]
        paper = (WHITE, SHRED, WHITE, 'smooth_quartz')[i % 4] if not wrong else 'pink_terracotta'
        cx, cz = at((r0 + r1) / 2, a)
        for x in range(int(cx) - 10, int(cx) + 12):
            for z in range(int(cz) - 10, int(cz) + 12):
                u = (x - CX) * co + (z - CZ) * si
                v = (z - CZ) * co - (x - CX) * si
                if not (r0 <= u <= r1 and abs(v) <= 0.95):
                    continue
                for y in range(6, top + 1):
                    if 32.2 <= u <= 38.4 and t - 0.6 <= y < t + 4.4 and top > 17:
                        continue
                    line = (top - y)
                    b = paper
                    if line == 2:
                        b = RED
                    elif line > 3 and line % 4 == 1 and r0 + 1.2 < u < r0 + 1.4 + rnd[line // 4]:
                        b = BAR
                    k.set(x, y, z, b)
                s = u - r0 - shift
                if 0 <= s < 8:
                    for y in range(top + 1, top + 12):
                        j = (top + 10 - y) // 2
                        q = int(s - 1) // 2 if s >= 1 else -1
                        m = q if v > 0 else 2 - q
                        rim = y == top + 11 and (s < 1 or s >= 7)
                        if not rim:
                            k.set(x, y, z, (WHITE if (m, j) in lit and 1 <= s < 7 else GREEN) if not wrong else (WHITE if (m, j) in lit and 1 <= s < 7 else RED))
    for i, (a, name) in enumerate(cards):
        card(a, name, i)

    # the ramp that goes through them, half a step at a time
    for x in range(CX - 41, CX + 42):
        for z in range(CZ - 41, CZ + 42):
            r, a = polar(x, z)
            if not 32.4 <= r <= 38.2 or a < 12:
                continue
            t = rise(a)
            h = int(t * 2) / 2
            y = int(h)
            edge = r < 33.3 or r > 37.4
            if h <= 7 and a < 60:
                continue
            for j in range(0, 4):
                if y + j > 6 and not k.empty(x, y + j, z):
                    k.set(x, y + j, z, 'air')
            if edge:
                k.set(x, y, z, 'dark_oak_wood[axis=y]').set(x, y - 1, z, 'dark_oak_wood[axis=y]')
            elif h > y:
                k.set(x, y, z, 'dark_oak_slab[type=bottom]').set(x, y - 1, z, OAK)
            else:
                k.set(x, y - 1, z, OAK)

    def deck(a0, a1, r0, r1, wood=OAK):
        """A level place beside the ramp, as high as the ramp is in the middle of it. Gives back that height."""
        y = round(rise((a0 + a1) / 2))
        for x in range(CX - 47, CX + 48):
            for z in range(CZ - 47, CZ + 48):
                r, a = polar(x, z)
                if a0 <= a <= a1 and r0 <= r <= r1:
                    k.set(x, y - 1, z, wood).air(x, y, z, x, y + 3, z)
        return y

    def spot(r, a):
        x, z = at(r, a)
        return round(x), round(z)
    # Lamps where the ramp goes through, on the inside, so that the floor has them too.
    for i, (a, name) in enumerate(cards):
        if i % 2 == 0 and i:
            y = round(rise(a + 5))
            x, z = spot(32.4, a + 6)
            k.fill(x, y, z, x, y + 1, z, 'dark_oak_fence').set(x, y + 2, z, 'lantern')
    # Whoever looked after it lived where their letters were.
    y = deck(33, 42, 38.4, 42)
    x, z = spot(40, 35)
    k.chair(x, y, z, 'west', 'dark_oak_stairs')
    x, z = spot(40, 39)
    k.set(x, y, z, 'barrel[facing=up]').set(x, y + 1, z, 'flower_pot')
    y = deck(118, 125, 38.4, 42.2)
    x, z = spot(41, 120)
    k.set(x, y, z, 'cauldron')
    x, z = spot(40, 123)
    k.set(x, y, z, 'barrel[facing=up]').set(x, y + 1, z, 'candle[candles=2,lit=true]')
    y = deck(167, 174, 38.4, 43)
    x, z = spot(41, 171)
    k.bed(x, y, z, 'south', 'white')
    x, z = spot(41, 168)
    k.set(x, y, z, 'barrel[facing=up]').set(x, y + 1, z, 'candle[candles=1,lit=true]')
    y = deck(203, 210, 27.6, 32.4)
    x, z = spot(30, 207)
    k.set(x, y, z, 'dark_oak_stairs[facing=west]')
    y = deck(253, 259, 38.4, 43)
    x, z = spot(40, 256)
    k.stove(x, y, z, 'south', 0).set(x + 1, y, z, 'cauldron').set(x - 1, y, z, OAK).set(x - 1, y + 1, z, 'cake')
    y = deck(301, 308, 38.4, 43)
    x, z = spot(41, 305)
    k.set(x, y, z, WHITE).set(x, y + 1, z, WHITE).set(x, y + 2, z, 'white_carpet')
    x, z = spot(40, 302)
    k.set(x, y, z, 'dark_oak_stairs[facing=north]')

    # the end of it, over the beginning
    y = 41
    for x in range(CX + 24, CX + 48):
        for z in range(CZ - 22, CZ + 2):
            r, a = polar(x, z)
            if 339 <= a <= 356 and 29 <= r <= 44:
                rim = a > 354.4 or r < 30 or r > 43
                k.set(x, y - 1, z, 'dark_oak_wood[axis=y]' if rim else OAK)
                if rim:
                    k.set(x, y, z, 'dark_oak_fence')
                elif k.get(x, y, z) and 'slab' in str(k.get(x, y, z)):
                    k.set(x, y, z, 'air')
    x, z = spot(41, 351)
    k.loot(x, y, z, 'west').set(x, y, z - 2, 'barrel[facing=up]').set(x, y + 1, z - 2, 'candle[candles=3,lit=true]')
    x, z = spot(32, 352)
    k.stand(x, y, z, 90, 'unread')
    x, z = spot(37, 353)
    k.note(x, y, z, 'Last Entry', 'Item found in Drawer 9. Item does not belong in Drawer 9. Item does not belong in any drawer. Item was refiled to Drawer 9 again.',
           'We tried to take the label off. It had been on longer than the drawer. Every time we closed the drawer it was in a different one.', facing='west')
    # A flag, since that is how you find a card again, and a ladder for people who have been everywhere.
    x, z = spot(43, 345)
    k.fill(x, y, z, x, y + 9, z, 'dark_oak_fence')
    for i in range(1, 7):
        for j in range(3):
            k.set(x + i, y + 7 + j + round(0.6 * math.sin(i)), z, RED if j != 1 or i in (1, 6) else WHITE)
    x, z = spot(42, 354.5)
    for q in range(7, y):
        k.set(x + 1, q, z, 'stripped_dark_oak_log[axis=y]')
    k.ladder(x, z, 7, y - 1, 'west')
    k.set(x, y - 1, z, 'ladder[facing=west]').air(x, y, z, x, y + 2, z).set(x + 1, y, z, 'dark_oak_fence')

    # three ways in through the tray, with a room on each side of each
    for way, (dx, dz) in (('east', (1, 0)), ('west', (-1, 0)), ('north', (0, -1))):
        px, pz = -dz, dx
        for r in range(IN - 1, OUT + 4):
            for w in range(-3, 4):
                x, z = CX + dx * r + px * w, CZ + dz * r + pz * w
                if abs(w) == 3:
                    if r <= OUT + 1:
                        k.fill(x, 1, z, x, 5, z, 'dark_oak_wood[axis=y]')
                else:
                    k.air(x, 1, z, x, 5 - (abs(w) == 2), z).set(x, 0, z, OAK if r < OUT + 2 else SHRED)
                    if r in (IN - 1, IN, OUT, OUT + 1, OUT + 2) and abs(w) == 2:
                        k.set(x, 5, z, 'dark_oak_planks')
        for r in (31, 37):
            x, z = CX + dx * r, CZ + dz * r
            k.set(x, 5, z, 'lantern[hanging=true]')

    def room(way, side, u0, u1):
        """A room cut out beside a passage. Gives back a function from its own steps, along the passage and away from it, to the world."""
        dx, dz = {'east': (1, 0), 'west': (-1, 0), 'north': (0, -1)}[way]
        px, pz = -dz * side, dx * side

        def to(u, v):
            return CX + dx * u + px * (v + 3), CZ + dz * u + pz * (v + 3)
        for u in range(u0, u1 + 1):
            for v in range(1, 8):
                x, z = to(u, v)
                k.air(x, 1, z, x, 5, z).set(x, 0, z, 'spruce_planks')
        for u in (u0 + 3, u0 + 4):
            x, z = to(u, 0)
            k.air(x, 1, z, x, 3, z).set(x, 0, z, OAK)
        x, z = to(u0 + 5, 4)
        k.set(x, 5, z, 'lantern[hanging=true]')
        return to

    def put(to, u, v, y, block):
        x, z = to(u, v)
        k.set(x, y, z, block)
    # East: up to the cards, and the counter where they were asked for.
    to = room('east', 1, 29, 38)
    k.spiral(CX + 32, CZ + 8, 1, 6, 'dark_oak_slab', BEAM)
    for u in (36, 37):
        put(to, u, 6, 1, 'barrel[facing=up]')
        put(to, u, 7, 1, 'barrel[facing=up]')
    put(to, 38, 3, 1, 'dark_oak_stairs[facing=east]')
    put(to, 36, 7, 2, 'candle[candles=2,lit=true]')
    to = room('east', -1, 29, 38)
    for u in range(30, 36):
        put(to, u, 5, 1, OAK)
        put(to, u, 5, 2, 'dark_oak_slab[type=bottom]')
    put(to, 31, 6, 1, 'dark_oak_stairs[facing=south]')
    put(to, 34, 6, 1, 'dark_oak_stairs[facing=south]')
    for u in range(29, 39, 2):
        put(to, u, 7, 1, 'bookshelf')
        put(to, u, 7, 2, 'bookshelf')
        put(to, u, 7, 3, 'chiseled_bookshelf[facing=south,slot_1_occupied=true,slot_4_occupied=true]')
    x, z = to(38, 2)
    k.note(x, 1, z, 'How to Use the Index', 'Climb until you come to your letter. Wait there. Somebody used to come.', 'Do not take a card with you. It will be put back and so will you.', facing='west')
    # West: beds that pull out, and a table.
    to = room('west', 1, 29, 38)
    for i, u in enumerate((30, 33, 36)):
        x, z = to(u, 6)
        k.bed(x, 1, z, 'north', ('white', 'light_gray', 'white')[i])
        put(to, u + 1, 7, 1, 'barrel[facing=up]')
        put(to, u + 1, 7, 2, ('candle[candles=1,lit=true]', 'flower_pot', 'candle[candles=1,lit=false]')[i])
    to = room('west', -1, 29, 38)
    x, z = to(35, 4)
    k.table(x, 1, z, 4, 2, 'dark_oak').set(x, 2, z, 'candle[candles=3,lit=true]').set(x + 2, 2, z + 1, 'cake')
    for i in (0, 2):
        k.chair(x + i, 1, z - 1, 'south', 'dark_oak_stairs').chair(x + i + 1, 1, z + 2, 'north', 'dark_oak_stairs')
    x, z = to(30, 7)
    k.stove(x, 1, z, 'north', 0)
    put(to, 31, 7, 1, 'cauldron')
    # North: where the cards are written again, and the shelf for what came back.
    to = room('north', 1, 29, 38)
    for u in (30, 33, 36):
        x, z = to(u, 6)
        k.set(x, 1, z, 'dark_oak_slab[type=top]').set(x, 2, z, 'white_carpet').set(x - 1, 1, z, 'dark_oak_stairs[facing=west]').set(x + 1, 1, z, WHITE).set(x + 1, 2, z, 'candle[candles=1,lit=true]')
    to = room('north', -1, 29, 38)
    x, z = to(37, 6)
    k.loot(x, 1, z, 'east')
    for u in (29, 30, 31):
        for v in (6, 7):
            put(to, u, v, 1, 'light_gray_concrete')
            put(to, u, v, 2, WHITE)
    put(to, 30, 6, 3, 'light_gray_concrete')
    x, z = to(38, 3)
    k.note(x, 1, z, 'The Card That Is Not Ours', 'There are twenty six letters. This one is not a letter. It was between Q and R when we opened and it is a little higher every morning.',
           'We put it back in Drawer 9. Drawer 9 was not here yesterday either.', facing='south')

    # Drawer 9
    D0, D1 = CZ + 26, 95
    for z in range(D0, D1 + 1):
        for x in range(CX - 7, CX + 8):
            k.set(x, 0, z, OAK if (x - CX) % 4 else 'dark_oak_wood[axis=z]')
            if abs(x - CX) >= 6:
                k.fill(x, 1, z, x, 8, z, PANEL).set(x, 1, z, OAK).set(x, 9, z, OAK).set(x, 10, z, 'dark_oak_slab[type=bottom]')
            else:
                k.air(x, 1, z, x, 9, z)
    for z in range(D0 + 1, D1 - 1, 4):
        for s in (-1, 1):
            k.fill(CX + s * 7, 1, z, CX + s * 7, 9, z, BEAM).set(CX + s * 5, 9, z, 'dark_oak_stairs[facing=%s,half=top]' % ('west' if s < 0 else 'east'))
            k.set(CX + s * 5, 6, z, 'chiseled_bookshelf[facing=%s,slot_0_occupied=true,slot_5_occupied=true]' % ('east' if s < 0 else 'west')).set(CX + s * 5, 5, z, 'lantern[hanging=true]')
    # Its front, which is as big as the front of a house. The keyhole is the door.
    for x in range(CX - 14, CX + 15):
        for y in range(0, 26):
            u, v = abs(x - CX), y
            deep = 1 if u > 11 or y > 22 or y < 2 else 0
            key = u <= 1 + (y < 3) and y < 7 or math.hypot(u, y - 7) <= 3.3
            ring = math.hypot(u, y - 7) <= 4.6 or u <= 3 and y < 6
            if key and y > 0:
                k.air(x, y, D1, x, y, D1 + 3)
                continue
            k.fill(x, y, D1, x, y, D1 + 1 + deep, OAK if deep or u == 11 or y in (2, 22) else PANEL)
            if ring and y > 0:
                k.set(x, y, D1 + 2, 'waxed_cut_copper')
    for x in range(CX - 7, CX + 8):
        for y in range(12, 22):
            u = abs(x - CX)
            k.set(x, y, D1 + 2, 'waxed_cut_copper' if u == 7 or y in (12, 21) else WHITE)
    for u, v in pixels('9')[0]:
        k.set(CX - 1 + u, 19 - v, D1 + 2, RED)
    # Numbers it had before.
    for text, x0 in (('4', CX - 6), ('7', CX + 4)):
        for u, v in pixels(text)[0]:
            k.set(x0 + u, 19 - v, D1 + 2, 'light_gray_concrete')
        for u in range(3):
            k.set(x0 + u, 17, D1 + 2, INK)
    for s in (-1, 1):
        k.ball(CX + s * 9.5, 8, D1 + 4, 1.9, IRON).fill(CX + s * 9.5, 8, D1 + 2, CX + s * 9.5, 8, D1 + 3, IRON)
    for x in range(CX - 2, CX + 3):
        k.set(x, 0, D1 + 2, OAK).set(x, 0, D1 + 3, OAK)
    k.lair((CX, 1, CZ), (CX, 1, 87))

    # light enough to see it by, whatever the hour
    for x in range(CX - 21, CX + 22, 7):
        for z in range(CZ - 21, CZ + 22, 7):
            if math.hypot(x - CX, z - CZ) < 25:
                k.set(x, 5, z, 'light[level=15]')

    # outside: cards that were taken out and not put back
    for x, z, along, up in ((13, 82, (1, 0.1, 0.4), (0, 1, 0.5)), (86, 85, (1, 0.2, -0.5), (0.1, 1, 0.5)), (8, 20, (0.4, 0.1, 1), (0.6, 1, 0)), (90, 14, (0.5, 0, -1), (0.4, 1, 0.3))):
        askew(k, (x, 3, z), along, up, (6, 4, 0.7), lambda u, v, w: RED if 2.4 < v < 3.2 else BAR if int(v + 20) % 2 == 0 and v < 2 and abs(u) < 4.4 else WHITE)
    folded(k, 25, 2, 94, 2.4, WHITE, SHRED, 11)
    folded(k, 72, 2, 92, 1.9, WHITE, SHRED, 12)

    def yard(x, z):
        r, a = polar(x, z)
        return min(r / 53, max(abs(x - CX) / 22, abs(z - 88) / 15)) + 0.03 * math.sin(a * 0.2) + 0.02 * math.sin(x * 0.6)
    k.ground(LAID, yard, 5)
    finish(k)


# 5. The Typing Pool

def typing_pool(c):
    """A typewriter that takes one person to a key. The way up goes over the keys, along the one letter that stuck, through the roller and behind the page."""
    k = Potter(c.build('paper_dunes_typing_pool', (70, 63, 68), 'forty typists were cheaper with one machine between them, so the machine is as big as a hall and it took one of them to a key. They slept under it. The last letter it '
                       'wrote stops in the middle since one of the keys is still held down'), grain=(3.1, 2.4))
    BODY, RIB, GOLD = 'deepslate_tiles', 'polished_deepslate', 'waxed_cut_copper'
    MX, L, R = 38, 8, 68

    def top(z):
        """How high the side of the machine is there."""
        if z >= 58:
            return 62 - z
        if z >= 33:
            return 7 + (57 - z) // 2
        return {32: 23, 31: 25, 9: 25, 8: 23}.get(z, 26)

    # the case: two sides with oval glass in them, a front of steps, a hood and a lid
    for z in range(8, 61):
        k.fill(L, 0, z, R, 0, z, OAK if 9 <= z <= 57 else RIB)
        for x in (L, R):
            k.fill(x, 0, z, x, top(z), z, BODY).set(x, max(2, top(z) - 2), z, GOLD).set(x, top(z), z, 'light_gray_concrete')
            if z % 7 == 6 and z < 58:
                out = x - 1 if x == L else x + 1
                k.fill(out, 0, z, out, top(z) - 1 if z > 31 else 16, z, RIB)
        if 9 <= z <= 31:
            k.fill(L + 1, 26 if 10 <= z <= 30 else 25, z, R - 1, 26 if 10 <= z <= 30 else 25, z, BODY)
    for x in range(L, R + 1):
        rib = (x - MX) % 10 == 5
        k.fill(x, 1, 8, x, 23, 8, BODY).set(x, 23, 8, 'light_gray_concrete').set(x, 21, 8, GOLD)
        k.fill(x, 14, 32, x, 23, 32, BODY).set(x, 23, 32, 'light_gray_concrete').set(x, 21, 32, GOLD)
        k.fill(x, 0, 58, x, 4, 60, RIB if rib else BODY).set(x, 4, 60, 'light_gray_concrete')
        if rib and L < x < R:
            k.fill(x, 0, 7, x, 22, 7, RIB).fill(x, 0, 61, x, 3, 61, RIB)
    for z0 in (14, 24):
        for x in (L, R):
            for z in range(z0 - 6, z0 + 7):
                for y in range(1, 16):
                    d = math.hypot((z - z0) / 4.2, (y - 8) / 5.4)
                    if d <= 1.32 and 8 < z < 31:
                        k.set(x, y, z, 'white_stained_glass_pane' if d <= 1 else GOLD)
    for x0 in (14, 23, 53, 62):                             # and at the back, where nobody was to look
        for x in range(x0 - 3, x0 + 4):
            for y in range(2, 13):
                d = math.hypot((x - x0) / 2.6, (y - 7) / 4.6)
                if d <= 1.4:
                    k.set(x, y, 8, 'white_stained_glass_pane' if d <= 1 else GOLD)
    for u, v in pixels('MFLUX')[0]:
        k.set(R + 1, 22 - v, 30 - u, 'gold_block').set(L - 1, 22 - v, 12 + u, 'gold_block')

    # the four steps of the keyboard, and what the keys stand on
    for z0, z1, y in ((52, 57, 4), (46, 51, 7), (40, 45, 10), (33, 39, 13)):
        k.fill(L + 1, y, z0, R - 1, y, z1, BODY).fill(L + 1, y, z1, R - 1, y, z1, RIB)
        if z0 > 33:
            k.fill(L + 1, y, z0 - 1, R - 1, y + 2, z0 - 1, BODY)
    k.fill(L + 1, 14, 33, R - 1, 16, 33, BODY).fill(L + 1, 16, 33, R - 1, 16, 33, RIB)
    rows = (('QWERTYUIO', 11, 36, 14), ('ASDFGHJKL', 14, 42, 11), ('ZXCVBNM', 17, 48, 8))
    rub = {'E': {(1, 0), (2, 0), (1, 4), (2, 2)}, 'T': {(0, 0)}, 'A': {(2, 4)}}

    def key(ch, x, y, z, down=0, turn=False):
        """A round key with a metal rim. y is the floor that it stands on."""
        lit = pixels(ch)[0] - rub.get(ch, set())
        for u in range(-2, 3):
            for w in range(-2, 3):
                if abs(u) + abs(w) == 4:
                    continue
                k.set(x + u, y + 1 - down, z + w, IRON).set(x + u, y + 2 - down, z + w, INK if (u + 1, w + 2) in lit else WHITE)
        if not down:
            k.set(x, y, z, BAR)
        # What it pulls hangs down into the hall.
        k.fill(x, 1 if z > 40 else y - 2, z, x, y - 2, z, 'polished_deepslate_wall')
    for text, x0, z, y in rows:
        for i, ch in enumerate(text):
            key(ch, x0 + 6 * i, y, z, down=1 if ch == 'C' else 0)
    k.fill(9, 14, 34, 9, 16, 34, BODY).fill(12, 11, 40, 12, 13, 40, BODY)
    # The bar for the spaces, on two arms.
    for x in range(20, 57):
        far = min(x - 20, 56 - x)
        k.fill(x, 6, 53 + (far == 0), x, 6, 56 - (far == 0), IRON).fill(x, 7, 53 + (far == 0), x, 7, 56 - (far == 0), WHITE)
    for x in (26, 50):
        k.fill(x, 5, 54, x, 5, 55, BAR)
    # Up: from the ground, beside the bar, beside Z and M, beside A, and where the P was.
    for x in (13, 59):
        k.flight(x, 1, 64, 'north', 4, 5, 'polished_deepslate_stairs', under=RIB).air(x, 5, 58, x + 4, 7, 60)
        k.fill(x, 4, 58, x + 4, 4, 60, RIB)
    k.flight(11, 5, 54, 'north', 3, 4, 'polished_deepslate_stairs', under=RIB)
    k.flight(59, 8, 48, 'north', 3, 4, 'polished_deepslate_stairs', under=RIB)
    k.flight(9, 11, 42, 'north', 3, 3, 'polished_deepslate_stairs', under=RIB)
    k.flight(63, 14, 36, 'north', 3, 4, 'polished_deepslate_stairs', under=RIB)
    k.set(67, 14, 37, BAR).set(67, 15, 37, 'lightning_rod[facing=up]')

    # Behind, the drum that pulls the carriage and the bell for the end of a line.
    for u in range(-7, 8):
        for v in range(-7, 8):
            d, a = math.hypot(u, v), math.degrees(math.atan2(v, u)) % 60
            if d <= 7.2:
                k.set(53 + u, 15 + v, 7, GOLD if d > 5.8 or d < 1.6 else RIB if 24 < a < 36 or d < 3 else BODY)
                if d > 5.8 or d < 1.6:
                    k.set(53 + u, 15 + v, 6, GOLD)
    k.line((47, 18, 6), (47, 26, 7), IRON)
    for y, r in ((14, 4.4), (15, 4.2), (16, 3.9), (17, 3.3), (18, 2.2), (19, 1.0)):
        k.disc(22, y, 4, r, 'gold_block', inner=r - 1.2 if y < 18 else 0)
    k.fill(22, 20, 4, 22, 21, 4, IRON).fill(22, 21, 5, 22, 21, 7, IRON).set(22, 13, 4, IRON).fill(22, 14, 4, 22, 17, 4, 'iron_chain[axis=y]')

    # the basket: a round hole in the hood with all the letters lying round it
    for z in range(23, 34):
        r1 = 5.4 + (z - 23) * 0.5
        for x in range(MX - 13, MX + 14):
            for y in range(15, 27):
                r = math.hypot(x - MX, y - 27.2)
                if r < r1:
                    k.air(x, y, z, x, y, z)
                elif r < r1 + 1.3 and z < 33:
                    k.set(x, y, z, RIB)
    for i in range(13):
        a = math.radians(188 + i * 13.7)
        if i == 6:
            continue
        p, q = (MX + 5.2 * math.cos(a), 27.2 + 5.2 * math.sin(a), 24), (MX + 9.4 * math.cos(a), 27.2 + 9.4 * math.sin(a), 32)
        k.line(p, q, IRON)
        k.set(round(q[0]), round(q[1]), 33, 'light_gray_concrete')
    k.flight(37, 17, 32, 'north', 10, 3, 'light_gray_concrete_stairs', under='light_gray_concrete')
    for u, v in pixels('C')[0]:
        k.set(37 + u, 34 - v, 21, BAR)
    k.fill(36, 29, 20, 40, 35, 20, IRON).fill(36, 30, 21, 36, 34, 21, IRON).fill(40, 30, 21, 40, 34, 21, IRON)
    for u in range(37, 40):
        for y in range(30, 35):
            k.soft(u, y, 21, IRON)

    # the ribbon: two reels and the way it takes past the letters
    for cx in (19, 57):
        k.disc(cx, 27, 26, 4.6, GOLD).disc(cx, 28, 26, 3.7, RED).disc(cx, 29, 26, 3.7, INK).disc(cx, 30, 26, 4.6, GOLD).disc(cx, 30, 26, 2.4, BODY).set(cx, 31, 26, IRON)
    for a, b in (((19, 26 - 4), (32, 21)), ((57, 26 - 4), (44, 21))):
        k.line((a[0], 28, a[1]), (b[0], 28, b[1]), RED).line((a[0], 29, a[1]), (b[0], 29, b[1]), INK)
    for x in (32, 44):
        k.fill(x, 27, 21, x, 30, 21, GOLD)
    for x in range(33, 44):
        k.soft(x, 29, 21, RED).soft(x, 30, 21, INK)

    # the carriage, which had come nearly all the way over
    for z in (11, 17):
        k.fill(L, 27, z, R, 27, z, 'light_gray_concrete')
    CY, CZ = 33, 14
    for x in range(0, 53):
        knob = x < 2 or x > 50
        for y in range(27, 41):
            for z in range(7, 22):
                r = math.hypot(y - CY, z - CZ)
                if knob:
                    if r <= 5.6:
                        k.set(x, y, z, BODY if x in (0, 52) and r < 4.4 or int(math.degrees(math.atan2(z - CZ, y - CY)) + 360) % 30 < 15 else BAR)
                elif r <= 4.6:
                    k.set(x, y, z, INK if r > 3.5 else 'air')
                elif r <= 5.5 and x in (2, 3, 49, 50) and z < 19:
                    k.set(x, y, z, IRON)
        if 1 < x < 51:
            k.fill(x, 28, 10, x, 28, 18, IRON if x % 4 == 0 else 'light_gray_concrete')
            k.fill(x, 30, 12, x, 30, 16, 'spruce_planks')
    # Along the front a scale, and the bar that holds the page down.
    for x in range(4, 49):
        k.set(x, 28, 19, WHITE if x % 4 else INK)

    # the page
    def page(y):
        return 19 if y <= 36 else 19 - (y - 36) * 0.3 if y <= 53 else 13.9 - (y - 53) * 0.75

    words = {}
    for text, y1 in (('DEAR SIR', 56), ('WE REGRET', 49), ('NOTHING', 42)):
        for u, v in pixels(text)[0]:
            words[(9 + u, y1 - v)] = INK
    for y in range(29, 61):
        z1, z0 = round(page(y)), round(page(y + 1))
        for x in range(5, 47):
            if y > 57 and x > 46 - (y - 57):
                continue
            k.fill(x, y, min(z0 + 1, z1), x, y, z1, words.get((x, y), WHITE))
    for x in range(3, 49):
        k.set(x, 37, 20, 'lightning_rod[facing=east]')
    for x in (12, 26, 44):
        k.ball(x, 37, 20, 1.2, BAR)
    # The lever that sends it back.
    k.line((3, 38, 17), (3, 41, 24), IRON).line((3, 41, 24), (6, 42, 30), IRON).ball(7, 42, 31, 1.3, INK)

    # through the roller: two of them walked in it whenever there was to be a new line
    k.flight(56, 27, 15, 'west', 4, 3, 'polished_deepslate_stairs', under=RIB)
    k.air(50, 31, 13, 53, 33, 15).fill(50, 30, 13, 52, 30, 15, RIB)
    for x in range(8, 48, 8):
        k.set(x, 36, 14, 'lantern[hanging=true]')
    for x in range(5, 48, 3):
        k.set(x, 30, 12, OAK).set(x, 30, 13, OAK).set(x, 30, 14, OAK).set(x, 30, 15, OAK).set(x, 30, 16, OAK)
    k.set(44, 31, 12, 'barrel[facing=up]').set(44, 32, 12, 'flower_pot').chair(24, 31, 12, 'south', 'spruce_stairs').chair(26, 31, 12, 'south', 'spruce_stairs')
    # Out at the far end, up at the back and behind the page.
    k.air(4, 31, 9, 6, 33, 11).fill(3, 30, 7, 9, 30, 10, RIB)
    for x in range(4, 45, 8):
        k.fill(x, 24 if x > 8 else 29, 9, x, 30, 9, RIB)
    k.fill(9, 26, 9, 9, 30, 9, RIB)
    k.flight(10, 31, 7, 'east', 11, 2, 'polished_deepslate_stairs')
    for x in range(12, 21, 4):
        k.line((x, x + 19, 8), (x, 28, 10), RIB)
    for x in range(8, 46):
        for z in range(7, 17):
            if x < 21 and z < 9:
                continue
            k.set(x, 41, z, OAK if z % 3 else BEAM.replace('=y', '=x'))
    for x in (8, 20, 32, 45):
        k.fill(x, 28, 9, x, 40, 9, RIB)
        for i in range(4):
            k.set(x, 37 + i, 10 + i, RIB)
    k.fill(21, 42, 7, 45, 42, 7, 'iron_bars').fill(45, 42, 8, 45, 42, 13, 'iron_bars').fill(8, 42, 9, 8, 42, 13, 'iron_bars').fill(8, 42, 9, 19, 42, 9, 'iron_bars')
    k.bed(41, 42, 15, 'east', 'white').set(43, 42, 15, 'barrel[facing=up]').set(43, 43, 15, 'candle[candles=2,lit=true]')
    k.table(33, 42, 11, 3, 2, 'dark_oak').set(33, 43, 11, 'candle[candles=3,lit=true]').set(35, 43, 12, 'cake').set(34, 43, 11, 'white_carpet')
    k.chair(34, 42, 10, 'south', 'dark_oak_stairs').chair(34, 42, 13, 'north', 'dark_oak_stairs')
    k.loot(12, 42, 14, 'north').loot(14, 42, 14, 'north', kind='barrel').stand(18, 42, 12, 200, 'unread')
    k.fill(24, 42, 15, 28, 43, 15, 'bookshelf').set(26, 44, 15, 'lantern')
    for x in (22, 38):
        k.fill(x, 42, 9, x, 45, 9, 'dark_oak_fence')
    for x in range(22, 39):
        k.set(x, 46, 9, 'dark_oak_fence')
        if x % 3 == 0:
            k.set(x, 45, 9, 'white_wool').set(x, 44, 9, 'white_wool')
    k.set(30, 45, 9, 'lantern[hanging=true]').set(22, 47, 9, 'lantern').set(38, 47, 9, 'lantern')

    # whoever read the letter out sat here
    k.fill(60, 27, 10, 66, 31, 10, 'dark_oak_fence').fill(60, 32, 9, 66, 32, 14, OAK)
    for x in (60, 66):
        k.fill(x, 27, 14, x, 31, 14, BEAM).fill(x, 27, 10, x, 31, 10, BEAM)
    k.air(61, 27, 10, 65, 31, 10).ladder(66, 13, 27, 32, 'west')
    k.set(67, 27, 13, BEAM)
    for y in range(28, 33):
        k.set(67, y, 13, BEAM)
    k.fill(60, 33, 9, 66, 33, 9, 'dark_oak_fence').fill(60, 33, 9, 60, 33, 14, 'dark_oak_fence')
    k.chair(63, 33, 10, 'south', 'dark_oak_stairs').set(61, 33, 10, 'barrel[facing=up]').set(61, 34, 10, 'candle[candles=2,lit=false]')
    for i in range(15):
        r = 0.7 + (i / 14) ** 2 * 3.6
        for x in range(57, 68):
            for y in range(30, 42):
                d = math.hypot(x - 62.5, y - 36)
                if d <= r and (d > r - 1.1 or i < 2):
                    k.set(x, y, 14 + i, GOLD if i % 7 != 6 else 'gold_block')
    k.fill(62, 27, 18, 63, 35, 18, BEAM)

    # on the keys: hers is still down, the others had their things out
    x, y, z = 29, 9, 48
    k.chair(x, y, z - 1, 'south', 'spruce_stairs').set(x + 1, y, z - 1, 'barrel[facing=up]').set(x + 1, y + 1, z - 1, 'candle[candles=1,lit=true]').set(x - 1, y, z - 1, 'flower_pot')
    x, y, z = 11, 17, 36
    k.set(x - 1, y, z - 1, 'dark_oak_fence').set(x - 1, y + 1, z - 1, 'dark_oak_fence').set(x - 1, y + 2, z - 1, 'dark_oak_fence').disc(x - 1, y + 3, z - 1, 2.2, 'white_wool').set(x - 1, y + 4, z - 1, 'red_wool')
    k.chair(x + 1, y, z, 'south', 'spruce_stairs').set(x, y, z, 'bookshelf').set(x, y + 1, z, 'white_carpet')
    x, z = 59, 36                                           # O has a rug and a kettle
    k.set(x, y, z, 'cauldron').set(x + 1, y, z + 1, 'spruce_stairs[facing=south]')

    # the hall under the keys, with a place to sleep for every letter
    k.air(35, 1, 58, 41, 3, 61)
    for x in (34, 42):
        k.fill(x, 0, 61, x, 4, 61, GOLD)
    k.fill(34, 4, 61, 42, 4, 61, GOLD).fill(35, 0, 58, 41, 0, 63, OAK)
    k.fill(L + 1, 1, 33, R - 1, 13, 33, BODY)
    k.fill(L + 1, 6, 34, R - 1, 6, 41, 'spruce_planks').fill(L + 1, 6, 41, R - 1, 6, 41, BEAM.replace('=y', '=x'))
    k.fill(L + 1, 7, 41, R - 1, 7, 41, 'dark_oak_fence')
    low, high = 'QWERTYUIOP', 'ASDFGHJKLZ'
    rugs = ('blue', 'green', 'red', 'cyan', 'gray', 'yellow', 'orange', 'purple', 'red', 'light_gray')
    for i in range(10):
        x = 11 + 6 * i
        for y, ch, h in ((1, low[i], 5), (7, high[i], 6)):
            for side in (-3, 3):
                q = x + side + (1 if side < 0 and i == 5 else -1 if side > 0 and i == 4 else 0)
                if L < q < R:
                    k.fill(q, y, 34, q, y + h - 1, 38, STACK).fill(q, y, 39, q, y + h - 1, 39, BEAM)
            for u in range(-1, 2):
                for v in range(5):
                    k.set(x + u, y + 4 - v, 33, INK if (u + 1, v) in pixels(ch)[0] else WHITE)
            if ch == 'Z':                                   # three of them share, since nobody ever calls two of them at once
                for w in (35, 37):
                    k.bed(x - 1, y, w, 'west', 'light_gray')
                k.bed(x + 1, y, 35, 'north', 'white')
                continue
            left = x - 2 + (i == 5)
            right = x + 2 - (i == 4)
            k.bed(left, y, 35, 'north', rugs[(i * 3 + (y > 1) * 4) % 10])
            k.set(right, y, 34, 'barrel[facing=up]').set(right, y + 1, 34, ('candle[candles=1,lit=true]', 'flower_pot', 'candle[candles=2,lit=true]')[(i + y) % 3])
            k.set(x, y, 36, '%s_carpet' % rugs[(i + y) % 10]).set(x, y, 37, '%s_carpet' % rugs[(i + y) % 10])
            hung(k, x, y + 3, 37)
            if (i + y) % 3 == 0:
                k.set(right, y, 36, 'spruce_stairs[facing=east]')
            elif (i + y) % 3 == 1:
                k.set(right, y, 37, 'bookshelf').set(right, y + 1, 37, 'white_candle[candles=2,lit=false]')
    k.fill(12, 1, 36, 13, 3, 37, 'bookshelf').set(9, 4, 38, 'cobweb').set(13, 4, 38, 'cobweb')         # Q read everything there is
    k.set(23, 1, 38, 'red_carpet').set(24, 1, 38, 'white_carpet').set(22, 1, 38, 'cauldron').set(25, 2, 34, 'cake')   # and E had to be carried in
    k.fill(65, 1, 36, 65, 1, 37, 'air').set(65, 1, 37, 'dead_bush').set(65, 0, 37, 'podzol')
    for y in (1, 7):                                        # the way through to the back
        k.air(37, y, 33, 39, y + 3, 33).fill(36, y, 34, 36, y + (4 if y == 1 else 5), 39, BEAM).fill(40, y, 34, 40, y + (4 if y == 1 else 5), 39, BEAM)
        k.air(37, y, 34, 39, y + 3, 39)
    k.flight(9, 1, 47, 'north', 6, 2, 'dark_oak_stairs').flight(66, 1, 47, 'north', 6, 2, 'dark_oak_stairs')
    k.fill(37, 1, 34, 39, 1, 57, 'red_carpet')
    for x0 in (20, 48):                                     # where they waited
        for x in range(x0, x0 + 9):
            k.set(x, 1, 44, 'dark_oak_slab[type=top]').set(x, 1, 46, 'spruce_stairs[facing=south]')
        k.set(x0 + 1, 2, 44, 'white_carpet').set(x0 + 4, 2, 44, 'candle[candles=3,lit=true]').set(x0 + 6, 2, 44, 'white_carpet')
    for x in (20, 32, 44, 56):
        k.set(x, 6, 50, 'lantern[hanging=true]').set(x, 9, 44, 'iron_chain[axis=y]').set(x, 8, 44, 'lantern[hanging=true]')
    crates = [(11, 55), (12, 56), (15, 55), (62, 55), (63, 56), (65, 54)]
    for x, z in crates:
        k.set(x, 1, z, WHITE if x % 2 else STACK).set(x, 2, z, SHRED if x % 2 else 'air')

    # behind it: something to eat, then where the letters went, then the works
    k.fill(L + 1, 6, 9, R - 1, 6, 32, 'spruce_planks').fill(L + 1, 13, 9, R - 1, 13, 32, OAK)
    for x in range(L + 5, R - 1, 10):
        for y in (5, 12):
            k.fill(x, y, 9, x, y, 31, BEAM.replace('=y', '=z'))
        for z in (15, 26):
            k.fill(x, 1, z, x, 4, z, BEAM)
        if abs(x - MX) > 10:
            k.fill(x, 14, 15, x, 25, 15, BEAM)
    for x0 in (16, 42):
        k.fill(x0, 1, 20, x0 + 14, 1, 21, 'dark_oak_slab[type=top]')
        for x in range(x0, x0 + 15, 2):
            k.set(x, 1, 19, 'spruce_stairs[facing=north]').set(x, 1, 22, 'spruce_stairs[facing=south]')
        for i, x in enumerate(range(x0 + 1, x0 + 14, 3)):
            k.set(x, 2, 20 + i % 2, ('candle[candles=3,lit=true]', 'cake', 'flower_pot', 'white_carpet', 'candle[candles=2,lit=true]')[i])
    for x in range(28, 36, 2):
        k.stove(x, 1, 9, 'south', 0)
        k.set(x + 1, 1, 9, 'cauldron' if x % 4 else 'barrel[facing=up]')
    shelved(k, 11, 1, 31, 30, 4, 31)
    k.fill(42, 1, 9, 50, 1, 9, 'dark_oak_slab[type=top]').set(43, 2, 9, 'cake').set(46, 2, 9, 'flower_pot').set(49, 2, 9, 'white_carpet').crates(54, 1, 10, 6).crates(11, 1, 11, 4)
    for x in range(42, 60, 3):                              # somewhere to hang a coat, with one coat left
        k.fill(x, 1, 32, x, 3, 32, 'dark_oak_fence')
    k.set(48, 3, 31, 'gray_wool').set(48, 2, 31, 'gray_wool')
    k.air(37, 1, 8, 39, 3, 8).fill(36, 1, 7, 36, 4, 7, GOLD).fill(40, 1, 7, 40, 4, 7, GOLD).fill(36, 4, 7, 40, 4, 7, GOLD).air(37, 1, 7, 39, 3, 7).fill(37, 0, 4, 39, 0, 7, OAK)
    for x0, x1 in ((11, 33), (43, 58)):
        for z in (12, 17, 22, 27):
            shelved(k, x0, 7, z, x1, 10, z)
        for x in range(x0 + 4, x1, 8):
            k.air(x, 7, 12, x + 1, 9, 27)
    k.desk(62, 7, 12, 'west', 4, 'dark_oak', ('candle[candles=2,lit=true]', 'flower_pot')).chair(60, 7, 11, 'east', 'dark_oak_stairs')
    for x, y, z in ((14, 5, 26), (30, 5, 15), (46, 5, 15), (58, 5, 28), (24, 5, 26), (38, 12, 14), (38, 12, 24), (9, 12, 20), (60, 12, 15), (60, 12, 28), (14, 24, 14), (28, 24, 12), (46, 24, 12), (60, 24, 12), (14, 24, 29), (62, 24, 29)):
        hung(k, x, y, z, 2 if y > 20 else 0)
    # The works: two wheels, the spring that pulls the carriage, and the heels of all the letters.
    gear(k, 20, 20, 10, 5, 'z', GOLD, IRON)
    gear(k, 30, 18, 10, 4, 'z', 'light_gray_concrete', IRON)
    gear(k, 50, 20, 10, 5, 'z', GOLD, IRON)
    k.fill(20, 14, 9, 20, 20, 9, RIB).fill(30, 14, 9, 30, 18, 9, RIB).fill(50, 14, 9, 50, 20, 9, RIB)
    for i in range(int(3.2 * 40)):
        a, r = i / 40 * TAU, 1 + i / 40 * 1.15
        k.set(12.5 + 0 * r, 19 + r * math.sin(a), 22 + r * math.cos(a), 'light_gray_concrete')
    k.fill(10, 19, 22, 12, 19, 22, IRON)
    k.table(44, 14, 16, 4, 2, 'dark_oak').set(45, 15, 16, 'lantern').set(47, 15, 17, IRON).crates(24, 14, 26, 5)
    k.air(38, 14, 32, 38, 16, 33)
    # Spare letters, the wrong way round as they have to be. There were a lot of E and there is a gap for one.
    for x, ch in ((11, 'E'), (15, 'E'), (19, 'E'), (23, 'T'), (51, 'A'), (55, 'S'), (59, '')):
        k.fill(x - 1, 14, 31, x + 3, 14, 31, OAK).fill(x - 1, 15, 31, x - 1, 20, 31, BEAM).fill(x + 3, 15, 31, x + 3, 20, 31, BEAM).fill(x - 1, 20, 31, x + 3, 20, 31, OAK)
        if ch:
            k.fill(x, 15, 31, x + 2, 19, 31, IRON)
            for u, v in pixels(ch)[0]:
                k.set(x + u, 19 - v, 31, INK)
    for y0, y1 in ((1, 6), (7, 13), (14, 26)):
        k.spiral(64, 23, y0, y1, 'dark_oak_slab', BEAM, turn=0.25)
    k.air(62, 27, 21, 66, 28, 25)
    for x, z in ((62, 21), (66, 21), (66, 25), (62, 25)):
        k.set(x, 27, z, 'dark_oak_fence')

    # what was said about it. The machine has not had a P since the second week.
    for u in range(-2, 3):
        for w in range(-2, 3):
            if abs(u) + abs(w) < 4:
                k.set(49 + u, 1, 65 + w, IRON).set(49 + u, 2, 65 + w, WHITE)
    for u, v in pixels('P')[0]:
        k.set(48 + u, 2, 63 + v, INK)
    k.note(46, 1, 65, 'lease Do Not Sit', 'This fell off in the second week. We have asked for a new one.\n\nUntil then we do without. Nobody has noticed yet.', facing='west')
    k.note(36, 1, 45, 'ool Rules', 'One of you to a key. Jum when your letter is called. Do not jum before it is called.', 'Two of you on the bar at the bottom. It is wide and nobody likes it.\n\nQ may slee until noon.\n\nE is to be left alone at meals.', facing='east')
    k.note(28, 9, 49, 'Still Holding', 'I was told to hold it down. That was on a Tuesday.\n\nNobody has called the next letter.', facing='south')
    k.note(65, 33, 11, 'Letter 4,118', 'We regret nothing can be done about your world. That was the sentence.\n\nThe C stuck after the seventh word and the bag was going out, so it went as it was.',
           'It was the best letter we ever sent. Eleven worlds wrote back to say thank you.', facing='west')

    def yard(x, z):
        return ((abs(x - 37) / 37) ** 3.4 + (abs(z - 35) / 34) ** 3.4) ** (1 / 3.4) + 0.05 * math.sin(x * 0.5) * math.cos(z * 0.45)
    k.ground(LAID, yard, 4)
    finish(k)


# 6. The Spike

def spike(c):
    """A bill spike with everything on it that was ever refused. Whoever asked moved in under their own request and made what they had asked for themselves."""
    k = Potter(c.build('paper_dunes_spike', (56, 75, 60), 'every request that was refused went on the spike. The people who had asked went up after them and made it themselves out of what there was: chairs, windows, a garden, '
                       'soup, company and some quiet. The one on top has been put on the point and nobody has pushed it down'), grain=(2.8, 2.2))
    CX, CZ = 27, 26
    PINK, YELLOW = 'cherry_planks', 'birch_planks'

    def sheet(y0, hu, hv, deg, block, curls=(0, 0, 0, 0), ruled=True, seed=0):
        """One sheet of paper with the spike through it. curls is how far each of its corners has gone up or down."""
        co, si = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        for x in range(CX - 27, CX + 28):
            for z in range(CZ - 26, CZ + 28):
                u, v = (x - CX) * co + (z - CZ) * si, (z - CZ) * co - (x - CX) * si
                if abs(u) > hu or abs(v) > hv:
                    continue
                y = y0
                for (su, sv), curl in zip(((1, 1), (1, -1), (-1, 1), (-1, -1)), curls):
                    w = (u * su / hu + v * sv / hv - 1.05) / 0.95
                    if w > 0:
                        y += curl * w ** 1.4
                line = round(v + hv)
                b = block
                if ruled and line % 4 == 3 and -hu + 2 < u < hu - 3 - (line * 7 + seed) % 11:
                    b = 'light_gray_concrete'
                k.set(x, round(y), z, b)

    # the foot: a cast iron plate as big as a house, and the needle
    for y, r in ((0, 17.4), (1, 17.4), (2, 16.4), (3, 16.4), (4, 16.4), (5, 16.0), (6, 14.4), (7, 11.4), (8, 7.6), (9, 5.0), (10, 4.4)):
        k.disc(CX, y, CZ, r, DEEP if y != 2 else 'waxed_cut_copper')
    for a in range(0, 360, 15):
        x, z = CX + 17.2 * math.cos(math.radians(a)), CZ + 17.2 * math.sin(math.radians(a))
        k.fill(x, 0, z, x, 5, z, 'polished_deepslate')
    for y in range(1, 6):
        k.disc(CX, y, CZ, 14.2, 'air')
    k.disc(CX, 0, CZ, 14.6, OAK)
    for y in range(0, 74):
        k.disc(CX, y, CZ, 3.3 - y * 0.03 if y < 54 else max(0.3, 1.7 * (1 - (y - 54) / 19)), 'polished_deepslate')
    k.disc(CX, 1, CZ, 4.6, 'waxed_cut_copper', inner=3.0)

    # the sheets, each with another one under it
    under = ((10, 18, 13, -12, WHITE), (17, 16, 12, 10, CARBON), (24, 17, 12, -14, SHRED), (38, 15, 11, 24, CARBON), (45, 13, 10, -6, PINK))
    for i, (y, hu, hv, deg, block) in enumerate(under):
        sheet(y, hu, hv, deg, block, (-1, 1, -2, 1), ruled=False)
    sheet(11, 22, 16, 14, SHRED, (3, -4, 2, -3), seed=3)
    sheet(18, 19, 15, -18, YELLOW, (-3, 4, -4, 2), seed=5)
    sheet(25, 20, 15, 20, PINK, (-2, 4, 3, -4), seed=1)
    sheet(39, 19, 14, 9, SHRED, (3, -3, -4, 4), seed=7)
    sheet(46, 16, 12, 32, YELLOW, (4, -3, 3, -2), seed=2)
    sheet(53, 14, 11, -8, WHITE, (3, 4, 4, 2), ruled=False)

    # the fourth one is a petition. It was so long that it hangs down in front, and the answer is at the end of it
    front = CZ + 22
    for x in range(CX - 14, CX + 15):
        for z in range(CZ - 17, front + 1):
            k.set(x, 32, z, 'light_gray_concrete' if (z - CZ) % 4 == 1 and abs(x - CX) < 12 else WHITE)
        for y in range(1, 32):
            belly = 1 if 14 <= y <= 22 else 0
            k.set(x, y, front + belly, WHITE)
        for z in range(front + 1, front + 6):
            if (x * 3 + z * 7) % 11 or z < front + 4:
                k.set(x, 0, z, WHITE)
    for u, v in pixels('SOUP')[0]:
        k.set(CX - 7 + u, 29 - v, front, INK)
    for row, y in enumerate(range(15, 23, 2)):              # four hundred and twelve names
        x = CX - 12
        while x < CX + 11:
            n = 2 + (x * 7 + row * 5) % 4
            for i in range(n):
                k.set(x + i, y + (1 if i == n - 1 and (x + row) % 3 == 0 else 0), front + 1, (INK, 'blue_concrete', INK, 'light_gray_concrete')[(x + row) % 4])
            x += n + 2
    for u, v in pixels('NO')[0]:
        for i in range(3):
            for j in range(3):
                if v < 4:
                    k.set(CX - 10 + 3 * u + i, 12 - 3 * v - j, front, RED if (u * 5 + i * 3 + j * 7 + v) % 13 else STAMP)
                else:
                    k.set(CX - 10 + 3 * u + i, 0, front + 1 + j, RED)
    # The way in is through the O.
    k.air(CX + 5, 1, front, CX + 7, 9, front)
    for x in range(CX + 5, CX + 8):
        for z in range(CZ + 17, front + 1):
            k.set(x, 0, z, 'red_wool')
    for x in range(CX - 1, CX + 5):
        for z in range(CZ + 17, CZ + 20):
            k.set(x, 0, z, 'red_wool')
    for z in range(CZ + 18, front, 3):                      # where people stood in line
        for x in (CX + 4, CX + 8):
            k.fill(x, 1, z, x, 1, z, 'dark_oak_fence')
    k.fill(CX + 9, 1, CZ + 19, CX + 11, 1, CZ + 19, 'spruce_stairs[facing=south]').set(CX + 12, 1, CZ + 19, 'barrel[facing=up]')

    # the office in the foot: a window to ask at and nothing behind it
    k.air(CX - 1, 1, CZ + 13, CX + 1, 4, CZ + 18)
    for x in (CX - 2, CX + 2):
        k.fill(x, 1, CZ + 16, x, 5, CZ + 17, 'waxed_cut_copper')
    k.fill(CX - 2, 5, CZ + 17, CX + 2, 5, CZ + 17, 'waxed_cut_copper').fill(CX - 1, 0, CZ + 13, CX + 1, 0, CZ + 18, OAK)
    for x in range(CX - 13, CX + 14):
        d = abs(x - CX)
        if d in (6, 7):
            continue
        if math.hypot(d, 6) < 14.2:
            k.set(x, 1, CZ + 6, OAK).set(x, 2, CZ + 6, 'dark_oak_slab[type=bottom]')
            if d > 3:
                k.fill(x, 3, CZ + 6, x, 5, CZ + 6, 'iron_bars')
    k.set(CX, 3, CZ + 6, 'candle[candles=1,lit=false]').set(CX - 2, 3, CZ + 6, 'white_carpet').set(CX + 2, 3, CZ + 6, 'white_carpet')
    for x, z, way in ((CX - 9, CZ + 9, 'north'), (CX - 7, CZ + 10, 'north'), (CX + 8, CZ + 9, 'north'), (CX + 6, CZ + 11, 'west')):
        k.chair(x, 1, z, way, 'spruce_stairs')
    for a in range(200, 341, 10):                           # boxes with whatever had not been read
        x, z = CX + 13 * math.cos(math.radians(a)), CZ + 13 * math.sin(math.radians(a))
        k.fill(x, 1, z, x, 2 + a // 10 % 4, z, STACK if a % 20 else SHRED)
    k.desk(CX - 10, 1, CZ + 1, 'west', 3, 'dark_oak', ('candle[candles=2,lit=true]', 'flower_pot')).chair(CX - 8, 1, CZ + 2, 'west', 'dark_oak_stairs')
    k.set(CX + 10, 1, CZ + 1, IRON).set(CX + 10, 2, CZ + 1, RED).set(CX + 11, 1, CZ + 1, IRON).set(CX + 11, 1, CZ, IRON)
    for x, z in ((CX - 8, CZ + 3), (CX + 8, CZ + 3), (CX, CZ + 10), (CX - 9, CZ - 5), (CX + 9, CZ - 5)):
        k.set(x, 5, z, 'lantern[hanging=true]')

    # up: strips torn out of the paper and bent down to the sheet below
    paper = 'white_concrete_stairs'
    k.flight(CX - 6, 1, CZ - 9, 'east', 11, 3, paper)
    k.flight(CX + 9, 12, CZ + 5, 'north', 7, 3, paper)
    k.flight(CX - 9, 19, CZ - 4, 'south', 7, 3, paper)
    k.flight(CX - 4, 26, CZ - 9, 'east', 7, 3, paper)
    k.flight(CX + 4, 33, CZ + 9, 'west', 7, 3, paper)
    k.flight(CX + 8, 40, CZ + 3, 'north', 7, 3, paper)
    k.flight(CX - 7, 47, CZ - 3, 'south', 7, 3, paper)

    def lamps(y, *spots):
        for dx, dz in spots:
            hung(k, CX + dx, y + 2, CZ + dz, 1)

    # 1. A chair. They made a hundred.
    y = 12
    woods = ('spruce_stairs', 'dark_oak_stairs', 'birch_stairs', paper, 'mangrove_stairs', 'cherry_stairs', 'warped_stairs')
    for i in range(22):
        a, r = i * 2.4, 5.4 + (i % 4) * 2.2
        x, z = round(CX + r * math.cos(a)), round(CZ + r * math.sin(a))
        if k.empty(x, y, z) and not k.empty(x, y - 1, z) and not (CX + 8 <= x <= CX + 12 and CZ - 4 <= z <= CZ + 7) and not (CX - 8 <= x <= CX + 6 and CZ - 11 <= z <= CZ - 6):
            k.chair(x, y, z, ('north', 'east', 'south', 'west')[(i * 3) % 4], woods[i % 7])
    for j, (dx, dz, n) in enumerate(((-14, 3, 3), (-13, 3, 4), (-14, 4, 4), (-13, 4, 5), (-12, 4, 2), (-13, 5, 3), (-14, 5, 2))):
        for i in range(n):
            if not k.empty(CX + dx, y - 1, CZ + dz) or i:
                k.set(CX + dx, y + i, CZ + dz, '%s[facing=%s,half=%s]' % (woods[(i * 3 + j) % 7], ('east', 'north', 'west', 'south')[(i + j) % 4], ('bottom', 'top')[(i + j) % 2]))
    k.set(CX - 3, y, CZ + 9, 'crafting_table').set(CX - 4, y, CZ + 9, 'barrel[facing=up]').set(CX - 4, y + 1, CZ + 9, 'candle[candles=2,lit=true]')
    lamps(y, (-7, 7), (7, 9), (-7, -4), (6, -11))

    # 2. A window. There is no wall to put one in, so they stand about.
    y = 19

    def window(dx, dz, out):
        """A window with its frame, a sill and curtains and all the world on both sides of it."""
        ox, oz = k.way(out, 1)
        px, pz = -oz, ox
        for u in range(-2, 3):
            for v in range(5):
                x, z = CX + dx + px * u, CZ + dz + pz * u
                k.set(x, y + v, z, OAK if abs(u) == 2 or v in (0, 4) else 'glass_pane')
            if abs(u) == 2:
                for v in range(1, 5):
                    k.set(CX + dx + px * u - ox, y + v, CZ + dz + pz * u - oz, 'red_wool')
        for u in (-1, 1):
            k.set(CX + dx + px * u - ox, y, CZ + dz + pz * u - oz, 'dark_oak_slab[type=top]')
        k.set(CX + dx - ox, y, CZ + dz - oz, 'dark_oak_slab[type=top]').set(CX + dx - ox, y + 1, CZ + dz - oz, 'flower_pot')
        k.chair(CX + dx - 3 * ox, y, CZ + dz - 3 * oz, out, 'spruce_stairs')
    window(-3, 12, 'south')
    window(14, 1, 'east')
    window(3, -12, 'north')
    window(-14, -1, 'west')
    k.bed(CX + 6, y, CZ + 8, 'east', 'white').set(CX + 6, y, CZ + 9, 'barrel[facing=up]').set(CX + 6, y + 1, CZ + 9, 'candle[candles=1,lit=true]')
    lamps(y, (0, 8), (6, -8), (-6, -8))

    # 3. A garden. The soil came up in their pockets.
    y = 26
    for x in range(CX - 13, CX + 14):
        for z in range(CZ - 12, CZ + 13):
            d = math.hypot((x - CX) / 12.5, (z - CZ - 2) / 10.5) + 0.06 * math.sin(x * 1.1) * math.cos(z * 0.9)
            r = math.hypot(x - CX, z - CZ)
            if d > 1 or k.empty(x, y - 1, z) or k.get(x, y - 1, z) == 'air' or not k.empty(x, y, z) or z < CZ - 5:
                continue
            path = abs(r - 5.4) < 1.1 or -9 >= x - CX >= -12
            k.set(x, y - 1, z, 'dirt_path' if path else 'grass_block')
            if path or r < 4.4:
                continue
            q = k.rng.random()
            if d > 0.88:
                k.set(x, y, z, 'azalea_leaves[persistent=true]')
            elif q < 0.42:
                k.set(x, y, z, ('white_tulip', 'poppy', 'oxeye_daisy', 'cornflower', 'pink_tulip', 'short_grass')[int(q * 1000) % 6])
    for x, z in ((CX + 8, CZ + 6), (CX - 6, CZ + 9)):
        k.fill(x, y, z, x, y + 2, z, 'birch_log[axis=y]').ball(x, y + 3, z, 2.1, {'birch_leaves[persistent=true]': 5, 'flowering_azalea_leaves[persistent=true]': 2})
        k.set(x, y - 1, z, 'grass_block')
    k.bench(CX - 1, y, CZ + 7, 'north', 3, 'spruce_stairs')
    k.note(CX + 5, y, CZ - 3, 'Soil', 'It came up in our pockets and it took a year.\n\nIf anybody asks, somebody dropped it.', facing='west')
    lamps(y, (0, -5), (0, 12), (11, 0))

    # 4. Soup. Four hundred and twelve people signed for it.
    y = 33
    k.disc(CX - 9, y, CZ + 1, 3.3, 'polished_deepslate').disc(CX - 9, y + 1, CZ + 1, 3.3, 'polished_deepslate').disc(CX - 9, y + 2, CZ + 1, 3.6, 'polished_deepslate')
    k.disc(CX - 9, y + 2, CZ + 1, 2.4, 'orange_terracotta')
    k.line((CX - 8, y + 2, CZ + 1), (CX - 5, y + 4, CZ - 1), BEAM)
    for x, z in ((CX - 13, CZ - 3), (CX - 13, CZ + 5)):
        k.set(x, y, z, 'campfire[lit=true]')
    k.fill(CX - 9, y, CZ + 14, CX + 9, y, CZ + 15, 'dark_oak_slab[type=top]')
    for i, x in enumerate(range(CX - 9, CX + 10, 2)):
        k.set(x, y, CZ + 13, 'spruce_stairs[facing=north]').set(x, y, CZ + 16, 'spruce_stairs[facing=south]')
        k.set(x, y + 1, CZ + 14 + i % 2, ('white_carpet', 'candle[candles=3,lit=true]', 'white_carpet', 'flower_pot')[i % 4])
    for x in range(CX + 7, CX + 13, 2):
        k.stove(x, y, CZ - 14, 'south', 0).set(x + 1, y, CZ - 14, 'cauldron')
    k.crates(CX + 10, y, CZ - 8, 5).set(CX - 12, y, CZ - 12, 'hay_block[axis=y]').set(CX - 11, y, CZ - 12, 'barrel[facing=up]').set(CX - 11, y + 1, CZ - 12, 'barrel[facing=up]')
    for x in range(CX - 14, CX + 15, 4):                    # whoever looked over the edge held on to this
        k.set(x, y, front, 'dark_oak_fence').set(x, y + 1, front, 'lantern')
    lamps(y, (-4, -4), (9, 4), (9, -10), (-9, 9))

    # 5. Company. Paper people, cut out of one long sheet so that they hold hands.
    y = 40
    doll = (' ### ', ' ### ', '#####', ' ### ', ' # # ')
    sash = ('red_wool', 'blue_wool', 'yellow_wool', 'lime_wool', 'pink_wool', 'orange_wool')

    def dolls(n, at, inner, seed):
        for i in range(n):
            for v, row in enumerate(doll):
                for u, ch in enumerate(row):
                    if ch == '#':
                        x, z = at(i * 5 + u)
                        if v == 4 and k.empty(x, y - 1, z):
                            k.set(x, y - 1, z, SHRED)
                        k.set(x, y + 4 - v, z, sash[(i + seed) % 6] if v == 3 else INK if v == 1 and u in (1, 3) else WHITE)
    dolls(5, lambda u: (CX - 12 + u, CZ + 12), 0, 0)
    dolls(3, lambda u: (CX + 16, CZ - 9 + u), 0, 2)
    dolls(4, lambda u: (CX - 10 + u, CZ - 12), 0, 4)
    k.fill(CX - 12, y, CZ - 2, CX - 7, y, CZ - 1, 'dark_oak_slab[type=top]')
    for i, x in enumerate(range(CX - 12, CX - 6)):
        k.set(x, y, CZ - 3, 'spruce_stairs[facing=north]').set(x, y, CZ, 'spruce_stairs[facing=south]')
        k.set(x, y + 1, CZ - 2 + i % 2, 'white_carpet' if i != 3 else 'cake')
    k.set(CX - 10, y + 1, CZ - 1, 'candle[candles=4,lit=true]')
    lamps(y, (-6, 6), (4, 9), (3, -8))

    # 6. Quiet: every pillow there was, sewn into one, with books inside against the wall.
    y = 47
    px, pz = CX + 2, CZ + 8
    for x in range(px - 7, px + 8):
        for z in range(pz - 7, pz + 8):
            for h in range(6):
                u, w = x - px, z - pz
                d = math.hypot(u, w, h * 1.12)
                seam = int(math.degrees(math.atan2(w, u)) + 360) % 45 < 8 or h == 3
                if d <= 4.2:
                    k.set(x, y + h, z, 'air')
                elif d <= 6.3:
                    k.set(x, y + h, z, 'bookshelf' if d < 5.0 and h < 3 else 'light_gray_wool' if seam else 'white_wool')
                if h == 0 and d < 5:
                    k.set(x, y - 1, z, 'gray_wool')
    k.air(px + 2, y, pz - 7, px + 2, y + 1, pz - 3)
    k.bed(px - 2, y, pz + 1, 'north', 'gray').set(px - 1, y, pz - 2, 'barrel[facing=up]').set(px - 1, y + 1, pz - 2, 'candle[candles=1,lit=true]').chair(px + 2, y, pz + 1, 'west', 'dark_oak_stairs')
    hung(k, px, y + 2, pz)
    lamps(y, (-4, -8), (-2, 8))

    # 7. Home. It has a word on it and no stamp yet.
    y = 54
    for u, v in pixels('HOME')[0]:
        k.set(CX - 7 + u, y - 1, CZ + 5 + v, INK)
    # What they remember of it, in paper.
    k.fill(CX + 3, y, CZ - 8, CX + 9, y + 3, CZ - 3, WHITE).air(CX + 4, y, CZ - 7, CX + 8, y + 3, CZ - 4).air(CX + 6, y, CZ - 3, CX + 6, y + 1, CZ - 3)
    for i in range(4):
        k.fill(CX + 2, y + 4 + i, CZ - 9 + i, CX + 10, y + 4 + i, CZ - 9 + i, 'red_nether_brick_stairs[facing=south]').fill(CX + 2, y + 4 + i, CZ - 2 - i, CX + 10, y + 4 + i, CZ - 2 - i, 'red_nether_brick_stairs[facing=north]')
        if i:
            k.fill(CX + 3, y + 3 + i, CZ - 9 + i, CX + 3, y + 3 + i, CZ - 2 - i, WHITE).fill(CX + 9, y + 3 + i, CZ - 9 + i, CX + 9, y + 3 + i, CZ - 2 - i, WHITE)
    for x in (CX + 4, CX + 8):
        k.set(x, y + 1, CZ - 3, 'yellow_stained_glass')
    k.set(CX + 9, y + 1, CZ - 6, 'yellow_stained_glass').set(CX + 9, y + 1, CZ - 5, 'yellow_stained_glass').fill(CX + 8, y + 7, CZ - 6, CX + 8, y + 8, CZ - 6, 'bricks')
    k.loot(CX + 5, y, CZ - 7, 'south').loot(CX + 7, y, CZ - 7, 'south', kind='barrel').set(CX + 8, y, CZ - 5, 'white_candle[candles=3,lit=true]').set(CX + 6, y + 3, CZ - 6, 'lantern[hanging=true]')
    k.bench(CX - 1, y, CZ - 6, 'south', 3, 'spruce_stairs').set(CX - 3, y, CZ - 6, 'barrel[facing=up]').set(CX - 3, y + 1, CZ - 6, 'barrel[facing=north]').set(CX - 4, y, CZ - 5, 'barrel[facing=west]')
    k.lamp(CX - 11, y, CZ - 1, 3, 'dark_oak_fence')
    k.stand(CX + 4, y, CZ + 1, 180, 'unread')
    k.note(CX - 4, y, CZ + 3, 'The Last Request', 'It asks to go home.\n\nIt was put on the spike like all the others but nobody has pushed it down.', 'There is no stamp on it yet. We come up every evening to look.', facing='north')
    k.note(CX + 3, 1, CZ + 7, 'Refused', '1. A chair.\n2. A window.\n3. A garden.\n4. Soup.\n5. Company.\n6. Quiet.\n\nThey go on the spike in the order they came.', 'A railing. Refused.\n\nA doctor, because of the railing. Refused.',
           'One was granted. It asked for a longer spike.', facing='south')

    # the stamp it was done with
    for x in range(4, 15):
        for z in range(47, 54):
            corner = x in (4, 14) and z in (47, 53)
            k.set(x, 1, z, RED)
            if not corner:
                k.fill(x, 2, z, x, 4, z, OAK if z in (47, 53) or x in (4, 14) else 'spruce_planks')
    k.disc(9, 5, 50, 2.6, 'waxed_cut_copper').disc(9, 6, 50, 1.9, 'waxed_cut_copper')
    for y, r in ((7, 1.4), (8, 1.1), (9, 1.1), (10, 1.5), (11, 2.2), (12, 2.7), (13, 2.9), (14, 2.7), (15, 2.1), (16, 1.0)):
        k.disc(9, y, 50, r, 'stripped_spruce_wood[axis=y]')
    folded(k, 46, 2, 51, 2.2, WHITE, SHRED, 21)
    folded(k, 50, 2, 44, 1.6, YELLOW, SHRED, 22)
    askew(k, (6, 2, 30), (0.3, 0.3, 1), (1, 0.3, -0.3), (5, 3.4, 0.6), lambda u, v, w: BAR if int(v + 20) % 2 == 0 and abs(u) < 3.6 else WHITE)

    def yard(x, z):
        return ((abs(x - CX) / 29) ** 2.6 + (abs(z - CZ - 3) / 31) ** 2.6) ** (1 / 2.6) + 0.05 * math.sin(x * 0.55) * math.cos(z * 0.5)
    k.ground(LAID, yard, 4)
    finish(k)


def draw(c):
    registry(c)
    pulp_mill(c)
    duplication_office(c)
    wrong_drawer(c)
    typing_pool(c)
    spike(c)
