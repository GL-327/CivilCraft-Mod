"""The places of Seafront (E3). copy_e3.py calls draw(c).

One thought holds them together: this town is a reflection that somebody took out of the water and put down the right way up, and it has never got used to it. So every place is the other half of
something. A guest house stands on its own picture, the clock tower still wavers, the shelter keeps off a rain that comes from below, the glass ball holds the town and the town under it. What is
wet drips upwards: thin lines of water stand on every edge. And everything that is meant for looking at the sea has been turned to the sky, because that is where the people are."""

import math

import numpy as np

import craft
from craft import BACK, DIRS, LEFT, RIGHT  # noqa: F401
from places_deep import CHAIN, HANGING, Body, Deep, Pose, art, ball, bar, bent, box, join, last, lathe, meet, melt, outline, plate, pockets, ring, rod, sketch, string, turned, waves, words  # noqa: F401
from places_forms import flipped

TAU = math.tau
PAVE, SHINGLE, SILL, CHALK = 'cc:seafront_wet_pave', 'cc:seafront_shingle', 'cc:seafront_sill_stone', 'cc:seafront_chalk'
WATER, WET = 'light_blue_stained_glass', 'light_blue_stained_glass_pane'
RED, WHITE, INK = 'red_concrete', 'white_concrete', 'black_concrete'


def front(k, seed=0.0, keep=None, puddles=0.62, mix=None):
    """The promenade round a place: wet paving in slabs, with puddles that do not dry."""
    sx, _, sz = k.size
    for x in range(sx):
        for z in range(sz):
            e = min(x, sx - 1 - x, z, sz - 1 - z) + 2.4 * math.sin(x * 0.27 + seed) * math.cos(z * 0.23 + seed * 1.7) + 1.1 * math.sin((x + z) * 0.41 + seed) - 1.4
            if e <= 0 or keep and not keep(x, z) or k.b.grid.get((x, 0, z)) is not None:
                continue
            if waves(x + seed * 9, 0, z, 2.4) > puddles and e > 3:
                k.set(x, 0, z, 'water[level=0]')
            else:
                k.set(x, 0, z, mix or ({PAVE: 9, SHINGLE: 1} if x % 6 and z % 6 else {PAVE: 2, 'polished_andesite': 1}))
    return k


def drips(k, share=0.05, most=4, low=6, only=None):
    """Water that runs off the edges the wrong way: thin lines of it stand on the outer edges of what is high, only not where somebody walks."""
    import walk
    sx, sy, sz = k.size
    w = walk.Walk(-4, sx + 3, -4, sy + 6, -4, sz + 3)
    for y in range(-4, 1):
        for i in range(w.index(-4, y, -4), w.index(sx + 3, y, sz + 3) + 1):
            w.grid[i] = walk.FULL
    w.lay(k.b.spec(), dug=0)
    ways = w.reach([i for i in (w.index(x, 1, z) for x in range(-3, sx + 3) for z in range(-3, sz + 3) if not (0 <= x < sx and 0 <= z < sz)) if w.stands(i)])
    grid, n = k.b.grid, 0
    high = {}
    for (x, y, z), role in grid.items():
        if role != 'air':
            high[x, z] = max(y, high.get((x, z), 0))
    tops = [(x, y, z) for (x, z), y in high.items() if low <= y < sy - 1]
    for x, y, z in sorted(tops):
        if k.rng.random() > share or not k.block(x, y, z) or only and not only(x, y, z) or w.index(x, y + 1, z) in ways:
            continue
        if not any(k.empty(x + a, y, z + b) and k.empty(x + a, y + 1, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            continue
        for j in range(1, k.rng.randint(1, most) + 1):
            if y + j >= sy or not k.empty(x, y + j, z) or w.index(x, y + j, z) in ways:
                break
            k.set(x, y + j, z, WET)
            n += 1
    return n


NEVER = ('ladder', 'chest', 'barrel', 'bed', 'door', 'candle', 'carpet', 'lectern', 'pot', 'cake', 'smoker', 'campfire', 'cauldron', 'sign', 'crafting', 'loom', 'bell', 'plate', 'rail')


def mirror(k, plane, keep=None):
    """Hangs everything over a level under it, the wrong way up. What cannot hang the wrong way up is left out."""
    for (x, y, z), role in sorted(k.b.grid.items()):
        to = 2 * plane - y
        if y <= plane or to < 0:
            continue
        if role == 'air':
            k.set(x, to, z, 'air')
            continue
        said = k.b.palette[role].replace('minecraft:', '').replace('civilcraft:', 'cc:')
        name = said.split('[')[0]
        if name == 'light' or any(name.endswith(n) or n in name.split('_') for n in NEVER) or keep and not keep(x, y, z, name):
            continue
        k.set(x, to, z, 'lantern[hanging=true]' if said == 'lantern' else flipped(said))
    return k


# the guest house


def guest_house(c):
    W, H, D = 58, 84, 50
    b = c.build('seafront_guest_house', (W, H, D), 'the guest house the crew moved into. It stands on its own reflection, chimneys on the pavement, and the water it was reflected in still lies between the two. One gets '
                'in at the bottom, where the attic is, and walks up over the ceilings. The two halves are the same in everything but one room')
    k = Deep(b)
    M, G = 38, 39
    x0, x1, z0, z1 = 17, 40, 14, 34
    wall, trim, accent = {'smooth_sandstone': 8, 'sandstone': 1}, WHITE, 'cyan_terracotta'
    # the sheet it was seen in, with rings going out
    for x in range(W):
        for z in range(D):
            r = math.hypot((x - 28.5) * 0.94, z - 25)
            if r < 23.4 + 1.2 * math.sin(math.atan2(z - 25, x - 28.5) * 5):
                k.set(x, M, z, 'white_stained_glass' if int(r * 1.0) % 5 == 0 and r > 14 else WATER)
    k.fill(x0 - 3, G, z0 - 2, x1 + 3, G, z1 + 6, PAVE).fill(x0, G, z0, x1, G, z1, 'spruce_planks')
    # walls, storey by storey
    for s in range(3):
        y = G + 1 + 7 * s
        k.ring(x0, y, z0, x1, y + 5, z1, wall if s else WHITE)
        k.fill(x0, y + 6, z0, x1, y + 6, z1, 'spruce_planks').ring(x0, y + 6, z0, x1, y + 6, z1, trim)
        for x in (x0, x1):
            for z in (z0, z1):
                k.fill(x, y, z, x, y + 5, z, accent if s else trim)
    # two bays on the front, from the ground to the eaves, each window with its sill
    for i, mx in enumerate((x0 + 5, x1 - 5)):
        for s in range(3):
            y = G + 1 + 7 * s
            k.fill(mx - 4, y, z1, mx + 4, y + 5, z1, 'air')
            for x in range(mx - 4, mx + 5):
                z = z1 + 3 - max(0, abs(x - mx) - 2)
                k.fill(x, y - 1, z1, x, y - 1, z, 'spruce_planks').fill(x, y, z, x, y, z, trim if s == 0 else wall).fill(x, y + 5, z1, x, y + 5, z, trim).fill(x, y + 1, z, x, y + 1, z, SILL)
                for yy in range(y + 2, y + 5):
                    k.set(x, yy, z, trim if abs(x - mx) in (2, 4) else 'glass')
                if abs(x - mx) == 4:
                    k.fill(x, y, z1, x, y + 5, z, trim)
                k.set(x, y + 1, z + 1, SILL).set(x, y + 1, z - 1, SILL) if abs(x - mx) < 2 else None
                if s:
                    k.fill(x, y - 1, z1, x, y - 1, z, trim)
            if s < 2:
                k.fill(mx - 4, y + 6, z1, mx + 4, y + 6, z1, 'spruce_planks')
        for x in range(mx - 5, mx + 6):
            k.fill(x, G + 21, z1, x, G + 21, z1 + 4 - max(0, abs(x - mx) - 2), 'gray_concrete')
    # one hand on the glass, from the inside
    k.fill(x0 + 3, G + 3, z1 + 3, x0 + 7, G + 7, z1 + 3, 'glass').show(art('#.#.#|#.#.#|#.###|####.|.###.', {'#': 'white_stained_glass'}), x0 + 5, G + 3, z1 + 3, 'south')
    # the door between them
    dx = (x0 + x1) // 2
    k.fill(dx - 2, G + 1, z1, dx + 3, G + 6, z1, trim).air(dx, G + 1, z1, dx + 1, G + 3, z1)
    k.door(dx, G + 1, z1, 'south', 'warped_door', double=True).fill(dx, G + 4, z1, dx + 1, G + 4, z1, 'light_blue_stained_glass')
    k.fill(dx - 2, G + 5, z1 + 1, dx + 3, G + 5, z1 + 2, trim).fill(dx - 2, G + 1, z1 + 2, dx - 2, G + 4, z1 + 2, 'quartz_pillar[axis=y]').fill(dx + 3, G + 1, z1 + 2, dx + 3, G + 4, z1 + 2, 'quartz_pillar[axis=y]')
    for s in (1, 2):
        y = G + 2 + 7 * s
        k.fill(dx, y + 1, z1, dx + 1, y + 3, z1, 'glass').fill(dx - 1, y, z1 + 1, dx + 2, y, z1 + 1, SILL).fill(dx, y, z1, dx + 1, y, z1, SILL).fill(dx - 1, y + 4, z1, dx + 2, y + 4, z1, trim)
    # back and sides
    for s in range(3):
        y = G + 3 + 7 * s
        for x in (x0 + 4, x0 + 9, x1 - 9, x1 - 4):
            k.fill(x, y, z0, x + 1, y + 2, z0, 'glass').fill(x, y - 1, z0 - 1, x + 1, y - 1, z0, SILL).fill(x, y + 3, z0, x + 1, y + 3, z0, accent)
        for x, out in ((x0, -1), (x1, 1)):
            for z in (z0 + 7, z0 + 14):
                k.fill(x, y, z, x, y + 2, z + 1, 'glass').fill(x, y - 1, z, x + out, y - 1, z + 1, SILL).fill(x, y + 3, z, x, y + 3, z + 1, accent)
    # the roof, its board and the two stacks it stands on lower down
    E = G + 21
    for i in range(12):
        za, zb = z0 - 1 + i, z1 + 1 - i
        k.fill(x0 - 1, E + i, za, x1 + 1, E + i, za, 'deepslate_tiles').fill(x0 - 1, E + i, zb, x1 + 1, E + i, zb, 'deepslate_tiles')
        if za + 1 <= zb - 1:
            for x in (x0, x1):
                k.fill(x, E + i, za + 1, x, E + i, zb - 1, wall)
            k.fill(x0 - 1, E + i, za + 1, x1 + 1, E + i, za + 1, 'deepslate_tiles').fill(x0 - 1, E + i, zb - 1, x1 + 1, E + i, zb - 1, 'deepslate_tiles')
    for z in range(z0 + 1, z1):
        k.soft(x0, E, z, wall).soft(x1, E, z, wall)
    k.fill(x0 + 1, E, z0 + 1, x1 - 1, E, z1 - 1, 'spruce_planks')
    for x in (x0 + 2, x1 - 3):
        k.fill(x - 1, E + 6, z0 + 9, x + 2, E + 15, z0 + 11, {'bricks': 5, 'granite': 1}).fill(x - 2, E + 13, z0 + 8, x + 3, E + 13, z0 + 12, 'stone_bricks')
        k.set(x, E + 16, z0 + 10, 'terracotta').set(x + 1, E + 16, z0 + 10, 'terracotta')
    k.fill(dx - 11, E + 1, z1 + 2, dx + 12, E + 8, z1 + 2, WHITE).show(words('ROOMS', RED), dx + 0.5, E + 2, z1 + 2, 'south').fill(dx - 12, E + 1, z1 + 1, dx - 12, E + 8, z1 + 2, accent).fill(dx + 13, E + 1, z1 + 1, dx + 13, E + 8, z1 + 2, accent)
    for x in (dx - 8, dx + 9):
        k.fill(x, E + 3, z1 - 2, x, E + 3, z1 + 1, 'spruce_planks')
    # rooms. Stairs along the back, one side and then the other
    for s in range(3):
        y = G + 1 + 7 * s
        lines = [(x, z0 + 6) for x in range(x0 + 1, x1)] + [(x, z) for x in (dx - 2, dx + 3) for z in range(z0 + 7, z1)]
        for x, z in lines:
            k.fill(x, y, z, x, y + 1, z, 'dark_oak_planks').set(x, y + 2, z, 'stripped_dark_oak_log[axis=%s]' % ('x' if z == z0 + 6 else 'z')).fill(x, y + 3, z, x, y + 5, z, ('white_terracotta', 'light_gray_terracotta', 'calcite')[s] if (x + z) % 2 else 'white_terracotta')
        # the pictures, which hang the right way up in the lower house only
        sea = turned(art('ssswsss|sswwsss|srrrrrs|bbbbbbb', {'s': 'light_blue_concrete', 'w': 'white_wool', 'r': 'red_terracotta', 'b': 'blue_concrete'}))
        k.show(sea, x0 + 6, y + 2, z0 + 6, 'south').show(sea, dx - 2, y + 2, z1 - 4, 'west').show(sea, dx + 3, y + 2, z1 - 4, 'east')
        if s < 2:
            k.show(sea, x1 - 6, y + 2, z0 + 6, 'south')
        k.air(dx, y, z0 + 6, dx + 1, y + 2, z0 + 6).air(dx - 2, y, z0 + 12, dx - 2, y + 2, z0 + 13).air(dx + 3, y, z0 + 12, dx + 3, y + 2, z0 + 13)
        if s % 2 == 0:
            k.flight(dx + 6, y, z0 + 2, 'west', 7, 2, 'spruce_stairs')
        else:
            k.flight(dx - 5, y, z0 + 3, 'east', 7, 2, 'spruce_stairs')
        k.rug(dx, z0 + 7, dx + 1, z1 - 2, y, 'cyan')
        k.set(dx, y + 5, z0 + 11, HANGING).set(x0 + 5, y + 5, z0 + 12, HANGING).set(x1 - 5, y + 5, z0 + 12, HANGING).set(x0 + 4, y + 5, z0 + 3, HANGING)
    y = G + 1
    k.table(x0 + 3, y, z0 + 10, 5, 2, 'spruce', things=('white_candle[candles=2,lit=true]', 'flower_pot', 'cake'))
    for x in (x0 + 3, x0 + 5, x0 + 7):
        k.chair(x, y, z0 + 9, 'south').chair(x, y, z0 + 12, 'north')
    k.hearth(x1 - 1, y, z0 + 16, 'west', 'bricks', w=3, h=4)
    for z in (z0 + 14, z0 + 18):
        k.chair(x1 - 5, y, z, 'east', 'dark_oak_stairs')
    k.rug(x1 - 5, z0 + 15, x1 - 3, z0 + 17, y, 'red', edge='white').shelves(dx + 4, y, z0 + 8, 'south', 3, 4)
    k.note(dx - 1, y, z0 + 8, 'Visitors Book', 'Room 2. Mr and Mrs Ames. Wet. Room 4. Mr Doyle. Wet also. The landlady says they all say it is the sea air.',
           'Breakfast is at eight. Dinner is at the time you are told. Please do not leave anything on the window ledges you want back the same.', facing='east')
    for s, side, colour in ((1, -1, 'white'), (1, 1, 'light_blue'), (2, -1, 'pink'), (2, 1, 'white')):
        y, x = G + 1 + 7 * s, x0 + 2 if side < 0 else x1 - 2
        for z in (z0 + 9, z0 + 11):
            k.bed(x, y, z, 'west' if side < 0 else 'east', colour)
        k.set(x - side * 1, y, z0 + 10, 'barrel[facing=up]').set(x - side * 1, y + 1, z0 + 10, 'lantern').fill(x - side, y, z1 - 2, x - side, y + 2, z1 - 2, 'dark_oak_planks').chair(x + side * -4, y, z1 - 1, 'south', 'dark_oak_stairs')
    # the bookcase, and what it stands in front of
    y = G + 15
    k.fill(x1 - 6, y, z0 + 5, x1 - 1, y + 5, z0 + 5, 'white_terracotta').fill(x1 - 6, y, z0 + 1, x1 - 6, y + 5, z0 + 5, 'white_terracotta')
    k.fill(x1 - 4, y, z0 + 6, x1 - 3, y + 2, z0 + 6, 'bookshelf').fill(x1 - 4, y, z0 + 5, x1 - 3, y + 2, z0 + 5, 'air')
    closet = (x1 - 5, y, z0 + 1, x1 - 1, y + 5, z0 + 4)
    k.air(*closet)
    # the attic and the hatch behind the trunks
    y = E + 1
    for i in range(1, 10):
        k.air(x0 + 1, E + i, z0 + 1 + i, x1 - 1, E + i, z1 - 1 - i)
    k.fill(dx - 5, y, z0 + 5, dx - 3, y, z0 + 6, 'barrel[facing=up]').set(dx - 5, y + 1, z0 + 5, 'lantern').bed(x0 + 3, y, z1 - 5, 'west', 'gray').set(x0 + 2, y, z1 - 4, 'barrel[facing=up]').chair(x0 + 6, y, z0 + 8, 'east')
    k.fill(x1 - 3, y, z0 + 5, x1 - 1, y, z0 + 5, 'dark_oak_planks').fill(x1 - 4, y, z0 + 3, x1 - 4, y + 1, z0 + 5, 'dark_oak_planks').set(x1 - 2, y + 1, z0 + 5, 'barrel[facing=up]')
    k.set(dx, y + 7, z0 + 10, HANGING).set(dx - 7, y + 7, z0 + 10, HANGING).set(dx + 8, y + 7, z0 + 10, HANGING)
    # and once more the wrong way up
    mirror(k, M, keep=lambda x, y, z, name: not (G + 14 < y < G + 21 and z0 + 5 <= z <= z0 + 6 and x1 - 4 <= x <= x1 - 3 and y < G + 18))
    k.fill(x0, M - 1, z0, x1, M - 1, z1, 'spruce_planks').fill(x0 + 1, M, z0 + 1, x1 - 1, M, z1 - 1, 'polished_andesite')
    # the real one: the chest in the closet, the ladder down to it
    y = G + 15
    k.loot(x1 - 2, y, z0 + 2, 'west').set(x1 - 5, y, z0 + 4, 'lantern')
    k.fill(x1 - 1, y, z0 + 4, x1 - 1, E, z0 + 4, 'spruce_planks').rungs(x1 - 2, z0 + 4, y, E, 'west', 'spruce_planks').air(x1 - 2, E + 1, z0 + 4, x1 - 2, E + 2, z0 + 4).air(x1 - 1, E + 1, z0 + 4, x1 - 1, E + 2, z0 + 4)
    k.fill(x1 - 1, E, z0 + 4, x1 - 1, E, z0 + 4, 'spruce_planks')
    k.note(x1 - 4, y, z0 + 2, 'Room 5', 'There is no room 5 in the visitors book. The landlady says so too, quite quickly.', 'There are four handprints on the inside of the door. The door has a bookcase in front of it. The bookcase has been there longer than the hands.', facing='south')
    # how the crew gets about in the lower one: rungs, and boards where the ceilings give
    low = 2 * M - E
    k.air(x1 - 4, low + 1, z0 + 5, x1 - 3, low + 3, z0 + 6)
    k.fill(x0 + 1, low - 8, z0 + 8, x1 - 1, low - 8, z1 - 8, 'spruce_planks')
    F0 = low - 7
    k.air(x1, F0, z0 + 10, x1 + 1, F0 + 2, z0 + 11)
    k.fill(x1 + 1, F0 - 1, z0 + 9, x1 + 3, F0 - 1, z0 + 12, 'spruce_planks')
    n = F0 - 1
    k.flight(x1 + 3 + n, 1, z0 + 11, 'west', n, 2, 'spruce_stairs', under='spruce_planks', rail='spruce_fence')
    for (x, z), (y1, y2), face in (((x0 + 4, z0 + 9), (F0, low), 'east'), ((x1 - 6, z1 - 4), (low + 1, low + 7), 'west'), ((x0 + 6, z1 - 4), (low + 8, low + 14), 'east'), ((dx + 1, z0 + 9), (low + 15, G), 'west')):
        ox, oz = DIRS[BACK[face]]
        k.fill(x + ox, y1, z + oz, x + ox, y2, z + oz, 'stripped_spruce_log[axis=y]').rungs(x, z, y1, y2, face).air(x, y2 + 1, z, x, y2 + 2, z)
        k.air(x + ox, y2 + 1, z + oz, x + ox, y2 + 2, z + oz)
    for y, spots in ((low + 1, ((x0 + 8, z0 + 10), (dx, z0 + 15), (x1 - 8, z0 + 10))), (low + 8, ((x0 + 9, z0 + 10), (dx, z0 + 15), (x1 - 8, z0 + 10))), (low + 15, ((x0 + 9, z0 + 14), (dx, z0 + 15), (x1 - 8, z0 + 10)))):
        for x, z in spots:
            if k.empty(x, y, z) and k.block(x, y - 1, z):
                k.set(x, y, z, 'lantern')
        # planks through the doorways, which begin at the wrong end
        for x in (dx - 2, dx + 3):
            for i in range(3):
                k.air(x, y + i, z0 + 12, x, y + i + 2, z0 + 13)
        k.air(dx, y, z0 + 6, dx + 1, y + 2, z0 + 6)
    k.bed(x0 + 9, low + 1, z0 + 9, 'south', 'gray').bed(x0 + 7, low + 1, z0 + 14, 'west', 'light_gray').set(x0 + 8, low + 1, z0 + 15, 'barrel[facing=up]')
    k.note(dx, low + 8, z0 + 13, 'Field Log, House 2', 'Day 3. The town is empty. Day 4. Somebody is still waving from the sky. Day 5. We have moved into the guest houses. It rains inside.',
           "Day 9. Hartley found a handprint on the inside of the bay window. It is Hartley's. Hartley has not been near the bay window.",
           'Day 12. We have been over both houses with a tape. They are the same to the inch. The lower one has a little room at the back on the second floor. The upper one has a bookcase there.', facing='south')
    k.loot(x1 - 4, low + 1, z0 + 2, 'south', kind='barrel').set(x1 - 2, low + 1, z0 + 2, 'lantern')
    # the front door of the lower house. It opens over the heads of whoever lives there, and the porch is a balcony
    for i in range(3):
        k.fill(dx, low + 15, z1 - 3 + i, dx + 1, low + 15 + i, z1 - 3 + i, ('barrel[facing=up]', 'spruce_planks', 'spruce_planks')[i])
    k.fill(dx, low + 17, z1, dx + 1, low + 17, z1, 'spruce_planks').air(dx, low + 18, z1 - 2, dx + 1, low + 20, z1 + 1).fill(dx - 2, low + 17, z1 + 2, dx + 3, low + 17, z1 + 2, 'iron_bars')
    k.loot(dx + 3, low + 17, z1 + 1, 'west', kind='barrel').set(dx - 2, low + 17, z1 + 1, 'lantern')
    k.note(dx - 1, low + 17, z1 + 1, 'Field Log, House 2, on the porch', 'Day 14. The pictures in the upper house hang upside down. In the lower one they are right. Hartley pointed it out at breakfast.',
           'Day 15. We have agreed not to ask which of the two is the reflection.', facing='north')
    front(k, 1.3)
    for x, z in ((8, 42), (50, 42)):
        k.fill(x, 1, z, x, 6, z, 'dark_oak_fence').set(x, 7, z, 'dark_oak_planks').set(x, 6, z + 1, HANGING).set(x, 7, z + 1, 'dark_oak_slab[type=top]')
    k.bench(12, 1, 44, 'south', 4)
    b = last(k)
    drips(k, 0.10, 4, low=M + 2)
    return b


# the clock tower


def lamp(k, x, z, y=0, h=7, way='south'):
    """A lamp post of the front."""
    ox, oz = DIRS[way]
    k.set(x, y + 1, z, 'polished_blackstone').fill(x, y + 2, z, x, y + h - 1, z, 'polished_blackstone_wall').set(x, y + h, z, 'polished_blackstone')
    k.set(x + ox, y + h, z + oz, 'polished_blackstone_slab[type=top]').set(x + ox, y + h - 1, z + oz, HANGING)
    return k


def clock_tower(c):
    W, H, D = 50, 95, 104
    b = c.build('seafront_clock_tower', (W, H, D), 'the clock tower of the front. It is a reflection, so it wavers from its foot to its tip, its dials are back to front and its pendulum stands on its rod. What it '
                'was a reflection of lies in the wet square before it, dead straight. The dials can only be read from inside, and the hour hand is the only way to the cradle of whoever cleans them')
    k = Deep(b)
    cx, cz = 25, 23
    ys = np.arange(H).astype(float)
    grow = (1.0 + 2.9 * np.clip(ys / 44, 0, 1)) * np.clip((ys - 5) / 9, 0, 1)
    low = grow * np.sin(ys * 0.245 + 0.4)
    tip = np.clip(ys - 72, 0, 99)
    SX = np.round(np.where(ys <= 44, low, low[44] + 1.4 * np.sin((ys - 44) * 0.62)) + tip ** 1.7 * 0.045).astype(int)
    SZ = np.round(np.where(ys <= 44, 0.45 * grow * np.sin(ys * 0.2 + 2.2), 0.45 * grow[44] * math.sin(44 * 0.2 + 2.2))).astype(int)
    sx, sz = SX.reshape(1, H, 1), SZ.reshape(1, H, 1)
    half = np.interp(ys, [0, 11, 11.1, 43, 43.1, 45, 45.1, 66, 66.1, 67, 67.1, 77], [10.4, 10.4, 8.4, 8.4, 10, 11, 10.2, 10.2, 11.3, 11.3, 8.4, 8.4]).reshape(1, H, 1)

    def own(p):
        return p[0] - cx - sx, p[2] - cz - sz

    def tower(p):
        u, w = own(p)
        return np.maximum(np.maximum(np.abs(u), np.abs(w)) - half, np.abs(p[1] - 38) - 38.5)

    brick = {'bricks': 7, 'granite': 1}

    def skin(x, y, z):
        u, w, h = abs(x - cx - SX[y]), abs(z - cz - SZ[y]), half[0, y, 0]
        if y < 2 or y in (11, 43, 44, 45, 66, 67, 77) or 12 < y < 43 and y % 8 == 3:
            return WHITE
        return ('quartz_bricks' if (y // 2) % 2 else WHITE) if u > h - 2.5 and w > h - 2.5 else brick
    body = k.lay(tower, skin)
    # the shaft with the pendulum that stands up
    shaft = k.room(lambda p: np.maximum(np.maximum(np.abs(own(p)[0]), np.abs(own(p)[1])) - 6.4, np.abs(p[1] - 23) - 22.4), floor='polished_andesite')
    k.room(lambda p: np.maximum(np.maximum(np.abs(own(p)[0]), np.abs(own(p)[1])) - 8.4, np.abs(p[1] - 5) - 4.4), floor='polished_andesite')
    room = k.room(lambda p: np.maximum(np.maximum(np.abs(own(p)[0]), np.abs(own(p)[1])) - 8.4, np.abs(p[1] - 56) - 9.4), floor='spruce_planks', roof='spruce_planks')
    mid = lambda y: (cx + float(SX[min(H - 1, int(y))]), cz + float(SZ[min(H - 1, int(y))]))
    k.lay(lambda p: meet(np.hypot(*own(p)) - 1.0, np.abs(p[1] - 20) - 19.5), 'waxed_weathered_copper')
    k.lay(lambda p: np.sqrt(own(p)[0] ** 2 + (p[1] - 38) ** 2 + own(p)[1] ** 2) - 2.5, 'gold_block')
    k.lay(lambda p: meet(np.hypot(*own(p)) - 2.4, np.abs(p[1] - 1) - 0.6), 'waxed_oxidized_cut_copper')
    # the dials: back to front from outside, right from inside
    face = art('.....#.###.....|.....#...#.....|.....#.###.....|.....#.#.......|.....#.###.....', {'#': INK})
    three, nine, six = (art(rows, {'#': INK}) for rows in ('###|..#|###|..#|###', '###|#.#|###|..#|###', '###|#..|###|#.#|###'))
    R, my = 9, 56
    for way in ('south', 'east', 'north', 'west'):
        ox, oz = DIRS[way]
        rx, rz = DIRS[RIGHT[way]]
        for j in range(-R, R + 1):
            y = my + j
            mx, mz = cx + SX[y], cz + SZ[y]
            for i in range(-R, R + 1):
                far = math.hypot(i, j)
                if far > R + 0.4:
                    continue
                # i runs to the right of somebody inside who looks out
                what = 'waxed_weathered_copper' if far > R - 0.7 else WHITE
                for look, u, v in ((face, i, j - 3), (six, i, j + 8), (three, i - 6, j + 2), (nine, i + 6, j + 2)):
                    if far <= R - 0.7 and look(u + 0.5, v + 0.5):
                        what = INK
                at = mx + rx * i, mz + rz * i
                k.set(at[0] + ox * 10, y, at[1] + oz * 10, what)
                if far < R - 0.5:
                    k.set(at[0] + ox * 9, y, at[1] + oz * 9, 'air')
        if way != 'south':
            for j in range(-1, 6):
                k.set(cx + SX[my + j] + ox * 11, my + j, cz + SZ[my + j] + oz * 11, 'polished_blackstone')
            for i in range(0, 5):
                k.set(cx + SX[my] + ox * 11 + rx * i, my, cz + SZ[my] + oz * 11 + rz * i, 'polished_blackstone')
    # the clock room: works, a gallery on the height of the axles
    X, Z = cx + int(SX[46]), cz + int(SZ[46])
    for x in range(X - 9, X + 10):
        for z in range(Z - 9, Z + 10):
            if room.has(x, 55, z) and max(abs(x - X), abs(z - Z)) > 5:
                k.set(x, 55, z, 'spruce_planks')
                if max(abs(x - X), abs(z - Z)) == 6:
                    k.set(x, 56, z, 'spruce_fence')
    for x, z in ((X - 6, Z - 6), (X + 6, Z - 6), (X - 6, Z + 6), (X + 6, Z + 6)):
        k.fill(x, 47, z, x, 65, z, 'stripped_spruce_log[axis=y]')

    def cog(ax, mx, y, mz, r, block, thick=0.6):
        u = {'x': lambda p: (p[1] - y, p[2] - mz, p[0] - mx), 'z': lambda p: (p[0] - mx, p[1] - y, p[2] - mz), 'y': lambda p: (p[0] - mx, p[2] - mz, p[1] - y)}[ax]

        def rule(p):
            a, bb, w = u(p)
            far, turn = np.hypot(a, bb), np.arctan2(a, bb)
            teeth = r + np.where(np.cos(turn * round(r * 1.7)) > 0, 0.9, -0.2)
            return np.maximum(np.maximum(far - teeth, np.minimum(np.minimum(far - 1.3, r - 1.6 - far) * -1, np.minimum(np.abs(a), np.abs(bb)) - 0.6)), np.abs(w) - thick)
        k.lay(rule, block)
    cog('y', X, 60, Z, 5.0, 'waxed_copper_block')
    cog('x', X - 3, 53, Z, 4.4, 'waxed_weathered_copper')
    cog('x', X + 3, 54, Z + 1, 3.4, 'waxed_copper_block')
    cog('z', X, 52, Z - 4, 3.6, 'waxed_exposed_copper')
    k.fill(X, 49, Z, X, 65, Z, 'waxed_oxidized_cut_copper').fill(X - 8, 58, Z, X + 8, 58, Z, 'waxed_oxidized_cut_copper').fill(X, 58, Z - 8, X, 58, Z, 'waxed_oxidized_cut_copper')
    k.fill(X - 4, 53, Z, X + 4, 53, Z, 'waxed_oxidized_cut_copper').fill(X, 49, Z - 5, X, 49, Z, 'waxed_oxidized_cut_copper')
    k.flight(X - 8, 47, Z + 5, 'north', 9, 2, 'spruce_stairs').air(X - 8, 55, Z - 3, X - 7, 55, Z + 2).fill(X - 6, 56, Z - 3, X - 6, 56, Z + 3, 'spruce_fence')
    k.coil(mid, lambda y: 4.9, 1, 47, 2.2, 'stone_brick_slab', within=k.body(lambda p: np.maximum(np.maximum(np.abs(own(p)[0]), np.abs(own(p)[1])) - 6.4, np.abs(p[1] - 25) - 25)), deep=1.9)
    # the bell and the hood over it
    M, N = cx + int(SX[67]), cz + int(SZ[67])
    k.room(lambda p: np.maximum(np.maximum(np.abs(own(p)[0]), np.abs(own(p)[1])) - 6.4, np.abs(p[1] - 72) - 4.4), floor='spruce_planks')
    for way in DIRS:
        k.pierce(M, 68, N, way, w=7, h=6, far=18).pierce(M, 74, N, way, w=5, h=1, far=18)
        ox, oz = DIRS[way]
        for i in range(-11, 12):
            rx, rz = DIRS[RIGHT[way]]
            if way != 'south' or abs(i) > 3:
                k.set(M + ox * 11 + rx * i, 68, N + oz * 11 + rz * i, 'iron_bars')
    # a balcony with a floor of glass, over the square
    k.fill(M - 4, 66, N + 9, M - 4, 67, N + 15, 'stripped_dark_oak_log[axis=z]').fill(M + 4, 66, N + 9, M + 4, 67, N + 15, 'stripped_dark_oak_log[axis=z]').fill(M - 3, 66, N + 9, M + 3, 66, N + 15, 'air')
    k.fill(M - 3, 67, N + 9, M + 3, 67, N + 15, 'glass').fill(M - 4, 68, N + 15, M + 4, 68, N + 15, 'iron_bars').fill(M - 4, 68, N + 11, M - 4, 68, N + 15, 'iron_bars').fill(M + 4, 68, N + 11, M + 4, 68, N + 15, 'iron_bars')
    top = lambda p: np.maximum(np.maximum(np.abs(own(p)[0]), np.abs(own(p)[1])) - (10.6 - (p[1] - 78) * 0.72), np.abs(p[1] - 85) - 7.4)
    k.lay(top, {'waxed_oxidized_cut_copper': 5, 'waxed_weathered_cut_copper': 1})
    k.room(lambda p: np.maximum(np.maximum(np.abs(own(p)[0]), np.abs(own(p)[1])) - (8.0 - (p[1] - 78) * 0.72), np.abs(p[1] - 81) - 4))
    k.lay(lambda p: ball((p[0] - cx - SX[92], p[1] - 92, p[2] - cz - SZ[92]), 1.6), 'gold_block')
    k.lay(lambda p: lathe((p[0] - M, p[1] - 69, p[2] - N), [(0, 4.3), (1, 3.7), (3, 2.9), (6, 2.5), (7, 1.2)]), 'waxed_copper_block', None)
    k.cut(lambda p: lathe((p[0] - M, p[1] - 69, p[2] - N), [(-1, 3.3), (1, 2.7), (3, 1.9), (5, 1.5)]))
    k.fill(M, 70, N, M, 75, N, CHAIN).set(M, 69, N, 'iron_block').fill(M - 8, 77, N, M + 8, 77, N, 'stripped_dark_oak_log[axis=x]').fill(M, 76, N, M, 76, N, 'iron_block')
    # up from the gallery to the bell
    lx, lz = X + 7, Z - 5
    k.fill(lx, 56, lz - 1, lx, 67, lz - 1, 'stripped_spruce_log[axis=y]').rungs(lx, lz, 56, 67, 'south').air(lx, 68, lz, lx, 70, lz)
    k.air(M + 5, 68, N - 5, M + 6, 70, N - 4)
    # the way out through the dial, along the hour hand, to the cradle on the east side
    fx, fz = cx + int(SX[56]), cz + int(SZ[56])
    k.air(fx, 56, fz + 9, fx, 57, fz + 10).fill(fx - 1, 58, fz + 11, fx - 1, 64, fz + 11, 'polished_blackstone').fill(fx, 58, fz + 11, fx, 63, fz + 11, 'polished_blackstone')
    k.fill(fx - 2, 55, fz + 9, fx + 13, 55, fz + 12, 'air').fill(fx - 2, 55, fz + 9, fx + 13, 55, fz + 10, WHITE).fill(fx - 3, 55, fz + 11, fx + 9, 55, fz + 12, 'polished_blackstone').fill(fx + 10, 55, fz + 11, fx + 12, 55, fz + 11, 'polished_blackstone')
    for i in range(fx + 11, fx + 13):
        k.air(i, 55, fz + 9, i, 55, fz + 10)
    k.air(fx + 1, 56, fz + 11, fx + 13, 58, fz + 12)
    ax = cx + int(SX[56:66].max()) + 12
    k.fill(ax, 55, fz - 4, ax + 2, 55, fz + 5, 'spruce_planks').fill(ax + 2, 56, fz - 4, ax + 2, 56, fz + 5, 'spruce_fence').fill(ax, 56, fz - 4, ax + 1, 56, fz - 4, 'spruce_fence')
    k.fill(fx + 12, 55, fz + 6, ax + 1, 55, fz + 11, 'spruce_planks').air(fx + 12, 56, fz + 6, ax + 1, 58, fz + 11)
    for z in (fz - 4, fz + 5):
        k.fill(cx + int(SX[67]) + 8, 68, z, ax + 2, 68, z, 'stripped_dark_oak_log[axis=x]').fill(ax + 2, 57, z, ax + 2, 67, z, CHAIN)
    k.loot(ax + 1, 56, fz - 3, 'south').set(ax, 56, fz - 3, 'wet_sponge').set(ax, 56, fz - 2, 'cauldron').set(ax + 1, 56, fz + 4, 'lantern')
    k.note(ax, 56, fz + 1, 'Window Cleaner', 'Four faces, once a week, both hands kept off the numbers.', 'From out here they are back to front. From in there they are right. I have told the office. The office says to clean them from inside then.',
           'I walk out on the small hand. It has not moved since the third. If it moves it will be very quick.', facing='west')
    # the room at the foot
    k.pierce(cx, 1, cz + 8, 'south', w=3, h=4, trim=WHITE).pierce(cx, 1, cz - 8, 'north', w=3, h=4, trim=WHITE)
    k.bench(cx - 7, 1, cz - 5, 'east', 3).bench(cx + 7, 1, cz - 5, 'west', 3).loot(cx + 7, 1, cz + 6, 'west', kind='barrel').set(cx + 7, 1, cz + 5, 'barrel[facing=up]').set(cx + 7, 2, cz + 5, 'lantern').set(cx - 7, 1, cz + 6, 'barrel[facing=up]').set(cx - 7, 2, cz + 6, 'lantern')
    for y, way in ((15, 'east'), (15, 'west'), (22, 'south'), (22, 'north'), (29, 'east'), (29, 'west'), (36, 'south'), (36, 'north')):
        mx, mz = mid(y)
        ox, oz = DIRS[way]
        k.pierce(int(mx) + ox * 6, y, int(mz) + oz * 6, way, w=2, h=4, glass='light_blue_stained_glass', far=6, trim=WHITE)
    for x, z in ((X - 7, Z - 7), (X + 7, Z + 7), (X - 7, Z + 7)):
        k.set(x, 54, z, HANGING).set(x, 65, z, HANGING)
    k.set(X + 7, 54, Z - 7, HANGING)
    k.table(X + 2, 47, Z + 7, 3, 1, 'spruce', things=('white_candle[candles=3,lit=true]', None, 'flower_pot')).chair(X + 3, 47, Z + 6, 'south')
    k.note(X + 6, 47, Z + 7, "Keeper's Book", 'The clock is put right on the first of the month. By the second it is wrong. By the third it has not moved. Once a day it reads right for a minute and everything in the town goes dry.',
           'We do not like the minute. It is very quiet. Nothing drips. We cannot tell anything is wrong until it starts again.', 'It can only be read from in here. That is not much use to the town.', facing='west')
    k.note(M - 3, 68, N + 14, 'By the bell', 'Look down at the square after rain. It is always after rain.', 'The tower in the puddle is straight. We measured ours. Ours is out by four and a half yards at the top.', facing='north')
    # what it is a reflection of
    px, foot = cx, cz + 13
    clock = art('.....#.###.....|.....#...#.....|.....#.###.....|.....#.#.......|.....#.###.....', {'#': INK})

    def picture(x, z):
        u, v = px - x, z - foot
        a = abs(u)
        if v < 0 or v > 66:
            return None
        if v < 7:
            return None if a > 9 else WHITE if v == 6 or a > 7 else INK if a <= 1 and v < 4 else 'bricks'
        if v < 29:
            return None if a > 7 else WHITE if v % 6 == 3 or a > 5 else 'light_blue_concrete' if a < 1 and v % 6 in (5, 0, 1) else 'bricks'
        if v < 50:
            r = math.hypot(u, v - 39)
            if a > 10:
                return None
            if r <= 9.4:
                if r > 8.4:
                    return 'waxed_weathered_copper'
                for look, i, j in ((clock, u, v - 42), (six, u, v - 31), (three, u - 6, v - 37), (nine, u + 6, v - 37)):
                    if look(i + 0.5, j + 0.5):
                        return INK
                return INK if u == 0 and 39 <= v < 42 or v == 39 and 0 <= u <= 3 else WHITE
            return WHITE if v in (29, 49) or a > 8 else 'bricks'
        if v < 56:
            return None if a > 8 else WHITE if a > 5 or v == 50 else 'light_blue_concrete' if a > 2 else 'waxed_copper_block'
        return 'waxed_oxidized_cut_copper' if a <= 9 - (v - 56) * 0.95 else None

    for x in range(W):
        for z in range(foot, D):
            what = picture(x, z)
            if what:
                k.set(x, 0, z, what)
    for x in range(W):
        for z in range(foot, D):
            if k.empty(x, 0, z) and math.hypot((x - px) / 17.5, (z - foot - 33) / 36.5) < 1 + 0.05 * math.sin(z * 0.4) + 0.03 * math.sin(x * 0.9 + z * 0.2) and min(x, W - 1 - x, D - 1 - z) > 1:
                k.set(x, 0, z, 'water[level=0]')
    front(k, 0.4, puddles=0.7)
    for x, z, way in ((5, 34, 'east'), (45, 34, 'west'), (5, 64, 'east'), (45, 64, 'west'), (11, 11, 'south'), (39, 11, 'south')):
        lamp(k, x, z, way=way)
    for z in (46, 78):
        k.bench(4, 1, z, 'east', 4).bench(45, 1, z, 'west', 4)
    b = last(k)
    pockets(k, WHITE)
    drips(k, 0.12, 5, low=12)
    return b


# the shelter


def shelter(c):
    W, H, D = 66, 66, 66
    b = c.build('seafront_shelter', (W, H, D), 'the shelter on the front. The rain comes from below here, so the umbrella has been put up the other way round and stands on its point. The bowl of it is the one dry place '
                'in the town and everybody hangs their washing there. One panel has torn off and hangs down to the pavement, and what is worth having lies in the end of the handle')
    k = Deep(b)
    cx, cz, R = 32, 32, 28.0

    def edge(a):
        return R - 2.6 * np.abs(np.sin(a * 4)) ** 1.4

    def bowl(r, a):
        return 5.0 + 15.5 * (r / R) ** 1.55 - 0.9 * np.abs(np.sin(a * 4)) * np.clip(r / 12, 0, 1)

    def polar(p):
        x, z = p[0] - cx, p[2] - cz
        return np.hypot(x, z), np.arctan2(z, x)

    def cloth(p):
        r, a = polar(p)
        h = bowl(r, a)
        return np.maximum(np.maximum(p[1] - h, h - 1.9 - 0.5 * r / R - p[1]), r - edge(a))

    def gore(x, z):
        return int(math.floor(math.atan2(z - cz, x - cx) / (TAU / 8))) % 8
    torn = 1

    def skin(x, y, z):
        a, r = math.atan2(z - cz, x - cx), math.hypot(x - cx, z - cz)
        off = abs((a / (TAU / 8)) - round(a / (TAU / 8))) * TAU / 8 * r
        if off < 0.75:
            return 'light_gray_concrete'
        return 'red_wool' if gore(x, z) % 2 else 'white_wool'
    whole = k.body(cloth)
    gone = k.body(lambda p: np.where((np.floor(polar(p)[1] / (TAU / 8)) % 8 == torn) & (polar(p)[0] > 11.5 + 1.2 * np.sin(polar(p)[1] * 19)), -1.0, 1.0))
    left = whole - gone
    k.lay(left, skin)
    # the ribs go on past the torn one
    for i in range(8):
        a = i * TAU / 8
        pts = [(cx + math.cos(a) * r, float(bowl(np.float64(r), np.float64(a))) - 0.6, cz + math.sin(a) * r) for r in (3, 9, 15, 21, R + 0.6)]
        k.lay(lambda p, q=pts: string(p, q, 1.0, 0.8), 'light_gray_concrete')
        x, y, z = pts[-1]
        k.lay(lambda p, q=(x, y, z): ball((p[0] - q[0], p[1] - q[1], p[2] - q[2]), 1.5), 'polished_andesite')
    # the panel that hangs down, a way in for whoever dares to walk on cloth
    am = (torn + 0.5) * TAU / 8
    u, v = math.cos(am), math.sin(am)
    r0, r1 = 11.0, 30.5
    y0 = round(float(bowl(np.float64(r0), np.float64(am))) * 2) / 2 + 0.5
    k.trail([(cx + u * (r0 - 2.5), y0, cz + v * (r0 - 2.5)), (cx + u * r0, y0, cz + v * r0), (cx + u * (r0 + (y0 - 1) * 2.05), 1, cz + v * (r0 + (y0 - 1) * 2.05))], 7, 'mangrove_slab', full='red_wool', under='red_wool', deep=1, clear=4)
    # stick, runner, stretchers
    k.lay(lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(0, 1.2), (3, 2.2), (5, 2.6), (48, 2.6)]), {'light_gray_concrete': 1})
    k.lay(lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(0, 1.5), (3, 2.6), (3.4, 3.3), (6, 3.6)]), 'polished_andesite')
    ry = 21
    k.lay(lambda p: lathe((p[0] - cx, p[1] - ry + 1, p[2] - cz), [(-2.4, 3.4), (-0.6, 5.2), (0.4, 5.2)]), 'polished_andesite')
    for i in range(8):
        a = i * TAU / 8
        rr = 20.0
        end = (cx + math.cos(a) * rr, float(bowl(np.float64(rr), np.float64(a))) + 0.4, cz + math.sin(a) * rr)
        if i == 5:
            k.trail([(cx + math.cos(a) * 4.6, ry + 1, cz + math.sin(a) * 4.6), (end[0], round(end[1] * 2) / 2 + 0.5, end[2])], 2.2, 'andesite_slab', full='polished_andesite', clear=3)
        else:
            k.lay(lambda p, q=end, a=a: rod(p, (cx + math.cos(a) * 4.4, ry - 0.5, cz + math.sin(a) * 4.4), q, 0.85), 'polished_andesite', soft=True)
    # the crook
    top, bend = 48, 8.0
    crook = [(cx, y, cz) for y in (44, top)] + [(cx + bend - bend * math.cos(t), top + bend * math.sin(t), cz) for t in np.linspace(0.2, math.pi, 12)] + [(cx + 2 * bend, 44, cz)]
    wood = {'stripped_dark_oak_wood[axis=y]': 1}
    hook = k.lay(lambda p: string(p, crook, 3.0), wood)
    end = k.lay(lambda p: ball((p[0] - cx - 2 * bend, p[1] - 40.5, p[2] - cz), 6.2, 5.6, 6.2), wood)
    k.lay(lambda p: ring((p[0] - cx, p[1] - 43, p[2] - cz), 3.0, 0.9), 'gold_block')
    k.lay(lambda p: ring((p[0] - cx - 2 * bend, p[1] - 45.8, p[2] - cz), 3.4, 0.9), 'gold_block')
    # inside the stick: a ladder from the runner to the top of the crook
    k.room((cx - 1, ry + 1, cz - 1, cx + 1, 49, cz + 1))
    k.fill(cx - 1, ry, cz - 1, cx + 1, ry, cz + 1, 'polished_andesite').pierce(cx, ry + 1, cz - 1, 'north', w=1, h=2)
    tx = cx + 1
    ty = next(y for y in range(63, 40, -1) if k.block(tx + 1, y, cz))
    k.rungs(tx, cz, ry + 1, ty, 'west').air(tx, ty + 1, cz, tx, ty + 3, cz)
    for y in (28, 36, 44):
        k.pierce(cx - 1, y, cz, 'west', w=1, h=3, glass='glass', far=4)
    # over the top and down into the end of it
    gx = cx + 2 * bend
    gy = next(y for y in range(63, 40, -1) if k.block(gx, y, cz))
    k.room(lambda p: ball((p[0] - gx, p[1] - 40.5, p[2] - cz), 4.7, 4.2, 4.7), within=end)
    k.fill(gx - 5, 37, cz - 5, gx + 5, 37, cz + 5, 'air')
    for x in range(int(gx) - 5, int(gx) + 6):
        for z in range(cz - 5, cz + 6):
            if end.has(x, 37, z):
                k.set(x, 37, z, 'glass' if math.hypot(x - gx, z - cz) < 3.2 else 'dark_oak_planks')
    k.fill(int(gx) - 2, 34, cz - 2, int(gx) + 2, 36, cz + 2, 'air')
    k.air(int(gx), 38, cz, int(gx), gy, cz).rungs(int(gx), cz, 38, gy, 'west', 'stripped_dark_oak_wood[axis=y]')
    for way in ('south', 'north', 'east'):
        ox, oz = DIRS[way]
        k.pierce(int(gx) + ox * 4, 39, cz + oz * 4, way, w=3, h=2, glass='glass', far=4)
    k.loot(int(gx) + 3, 38, cz + 2, 'west').set(int(gx) - 2, 38, cz - 3, 'lantern').chair(int(gx) + 2, 38, cz - 2, 'north', 'dark_oak_stairs')
    k.note(int(gx) - 2, 38, cz + 3, 'Lost Property', 'One umbrella. Handed in on the day the rain turned round. Nobody has asked for it back.', 'If it is yours please describe it. It is the only one, so you need not describe it well.', facing='north')
    # the bowl: benches that all look the way the sign says, a fire and the washing
    def floor(x, z):
        return next((y + 1 for y in range(30, 0, -1) if k.block(x, y, z) and left.has(x, y, z)), None)
    for r, a in ((13, 200), (13, 260), (13, 320), (19, 188), (19, 236), (19, 303), (19, 350), (23, 170), (23, 108), (17, 120)):
        x, z = round(cx + math.cos(math.radians(a)) * r), round(cz + math.sin(math.radians(a)) * r)
        y = max((floor(x + i, z) or 0) for i in range(-1, 2))
        if y > 3:
            for i in range(-1, 2):
                for j in range(3):
                    k.soft(x + i, y - 1 - j, z, 'dark_oak_planks')
                k.set(x + i, y, z, 'dark_oak_stairs[facing=south]').air(x + i, y + 1, z, x + i, y + 2, z)
    for (a0, r0_), (a1, r1_), drop, clothes in (((20, 24), (165, 24), 3.5, ('white', 'light_blue', 'red', 'white', 'yellow', 'white', 'cyan')), ((200, 25), (330, 25), 3.5, ('pink', 'white', 'white', 'blue', 'white', 'orange', 'white'))):
        p0 = (cx + math.cos(math.radians(a0)) * r0_, 23, cz + math.sin(math.radians(a0)) * r0_)
        p1 = (cx + math.cos(math.radians(a1)) * r1_, 23, cz + math.sin(math.radians(a1)) * r1_)
        for q in (p0, p1):
            x, z = round(q[0]), round(q[2])
            g = floor(x, z) or 18
            k.fill(x, g, z, x, 23, z, 'dark_oak_fence')
        n = 60
        line = [(round(p0[0] + (p1[0] - p0[0]) * i / n), round(23 - math.sin(i / n * math.pi) * drop), round(p0[2] + (p1[2] - p0[2]) * i / n)) for i in range(n + 1)]
        line = [q for i, q in enumerate(line) if q not in line[:i]]
        for q in line:
            k.soft(*q, 'dark_oak_fence')
        for i, colour in enumerate(clothes):
            at = 5 + i * (len(line) - 10) // len(clothes)
            for j, (x, y, z) in enumerate(line[at:at + (4 if colour == 'white' else 2)]):
                for d in range(1, 4 if colour == 'white' else 3):
                    if k.empty(x, y - d, z):
                        k.set(x, y - d, z, colour + '_wool')
    for x, z, what in ((cx + 5, cz - 6, 'campfire'), (cx + 6, cz - 7, None), (cx - 6, cz - 5, 'barrel[facing=up]'), (cx - 7, cz + 4, 'barrel[facing=up]')):
        y = floor(x, z)
        if what and y:
            k.set(x, y, z, what).air(x, y + 1, z, x, y + 2, z)
    x, z = cx - 7, cz - 4
    k.loot(x, floor(x, z), z, 'east', kind='barrel')
    for a, colour in ((285, 'light_gray'), (248, 'cyan')):
        x, z = round(cx + math.cos(math.radians(a)) * 9), round(cz + math.sin(math.radians(a)) * 9)
        y = max(floor(x, z), floor(x + 1, z))
        k.fill(x, y - 1, z, x + 1, y - 1, z, 'white_wool').bed(x, y, z, 'east', colour)
    # under it, where it rains from below
    for a in range(8):
        x, z = round(cx + math.cos((a + 0.0) * TAU / 8) * 17), round(cz + math.sin((a + 0.0) * TAU / 8) * 17)
        y = next((y for y in range(2, 20) if k.block(x, y, z)), None)
        if y and y > 6:
            k.set(x, y - 1, z, HANGING)
    k.bench(cx - 9, 1, cz - 1, 'east', 3).bench(cx - 1, 1, cz - 9, 'south', 3).bench(cx - 12, 1, cz + 8, 'south', 4)
    k.fill(cx + 7, 1, cz - 4, cx + 7, 4, cz - 4, 'dark_oak_fence').fill(cx + 7, 1, cz + 1, cx + 7, 4, cz + 1, 'dark_oak_fence').fill(cx + 7, 2, cz - 3, cx + 7, 4, cz, WHITE)
    k.note(cx + 8, 1, cz - 2, 'Bylaws', 'No ball games. No dogs on the benches. Please sit facing the sea. The sea is the other way now but please sit as the sign says.',
           'Somebody has scratched into the bench: they are waving at us. Somebody else has scratched under it: stop looking up.', facing='east')
    front(k, 2.2, puddles=0.55)
    n = 0
    for _ in range(900):
        if n > 74:
            break
        x, z = k.rng.randrange(3, W - 3), k.rng.randrange(3, D - 3)
        r = math.hypot(x - cx, z - cz)
        if r < 9 or not k.empty(x, 1, z) or k.empty(x, 0, z) or any(not k.empty(x + a, 2, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) or abs((math.atan2(z - cz, x - cx) - am + math.pi) % TAU - math.pi) < 0.5:
            continue
        up = next((y for y in range(1, 30) if not k.empty(x, y, z)), None)
        h = up - 1 if up else k.rng.randint(5, 26)
        if 'water' in k.says(x, 0, z):
            k.set(x, 0, z, PAVE)
        k.fill(x, 1, z, x, h, z, WET)
        if up:
            for a, d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if k.empty(x + a, h, z + d) and k.rng.random() < 0.7:
                    k.set(x + a, h, z + d, WET)
        n += 1
    return last(k)


# the end of the pier, the keeper's


def pier_end(c):
    W, H, D = 108, 40, 108
    b = c.build('seafront_pier_end', (W, H, D), 'the end of the pier. A rubber ring as wide as a square, red and white, with the deck in the hole of it, and in the middle the Lifeguard on his chair. The ring is hollow. '
                'It has the rooms of the bathing station in it and one chamber that has no door, only the valve')
    k = Deep(b)
    cx, cz, R0, r0, yc = 53, 53, 39.0, 8.0, 5.0
    turn = lambda p: (np.hypot(p[0] - cx, p[2] - cz), np.degrees(np.arctan2(p[2] - cz, p[0] - cx)) % 360)

    def off(a, b):
        return np.abs((a - b + 180) % 360 - 180)

    def tube(p, r=r0):
        q = turn(p)[0]
        return np.maximum(np.hypot(q - R0, p[1] - yc) - r, -p[1] - 0.5)
    bands = (45, 135, 225, 315)

    def spot(a, r, y=0):
        return cx + math.cos(math.radians(a)) * r, y, cz + math.sin(math.radians(a)) * r

    def skin(x, y, z):
        a, r = math.degrees(math.atan2(z - cz, x - cx)) % 360, math.hypot(x - cx, z - cz)
        red = min(abs((a - m + 180) % 360 - 180) for m in bands)
        if red < 10:
            return RED
        for m, name in ((0, 'SEAFRONT'), (180, 'SEAFRONT')):
            d = (a - m + 180) % 360 - 180
            look = words(name, RED)
            if 2 <= y <= 6:
                u = (d if r < R0 else -d) * math.pi / 180 * (R0 - r0 if r < R0 else R0 + r0) * (1 if r < R0 else 0.93)
                what = look(u + 0.5, y - 2 + 0.5)
                if what:
                    return what
        return WHITE
    body = k.lay(tube, (skin, WHITE), 'white_wool')
    hollow = k.room(lambda p: np.maximum(tube(p, 6.0), 0.5 - p[1]), floor='light_gray_concrete')
    # the bands are walls inside, and the ring is bitten open for the way out and cut through for the pier
    for m in bands:
        k.lay(lambda p, m=m: np.maximum(tube(p, 6.4), off(turn(p)[1], m) * math.pi / 180 * R0 - 1.1), 'red_wool')
    bite = lambda p: np.maximum(np.abs(p[0] - cx) - 8.5, cz + 20 - p[2])
    k.lay(lambda p: np.maximum(np.maximum(tube(p, 7.4), np.abs(p[0] - cx) - 10.4), cz + 20 - p[2]), 'white_wool')
    k.cut(lambda p: np.maximum(np.maximum(bite(p), np.abs(p[1] - 20.5) - 20), 0 * p[2]))
    k.lay(lambda p: np.maximum(np.maximum(tube(p, 7.4), np.abs(p[0] - cx) - 5.4), p[2] - cz + 20), 'white_wool')
    k.cut(lambda p: np.maximum(np.maximum(np.abs(p[0] - cx) - 3.4, p[2] - cz + 20), np.abs(p[1] - 3.9) - 3.4))
    # the deck in the hole, with rings going out from where he sits
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - cz)
            if r < 34 or abs(x - cx) < 9 and cz + 20 < z < cz + 50:
                if k.empty(x, 0, z) or r < 34 or z > cz:
                    ringed = any(abs(r - q) < 0.55 for q in (6, 12, 18, 24, 30))
                    k.set(x, 0, z, 'waxed_oxidized_cut_copper' if ringed else 'waxed_weathered_cut_copper' if r < 2 else 'dark_oak_planks' if z % 7 == 0 else 'spruce_planks' if (z // 7) % 2 else 'stripped_spruce_wood')
    # the pier that ends here
    for z in range(0, cz - 30):
        for x in range(cx - 5, cx + 6):
            if abs(x - cx) < 5 or z % 6 == 3:
                k.set(x, 0, z, 'dark_oak_planks' if z % 6 == 3 else 'spruce_planks')
        for x in (cx - 5, cx + 5):
            if z < cz - 47:
                if z % 6 == 3:
                    k.fill(x, 0, z, x, 3, z, 'stripped_dark_oak_log[axis=y]').set(x, 4, z, 'lantern')
    # the rope along the outside
    for i, m in enumerate(bands):
        pts = [spot(m + (90 / 12) * j, R0 + r0 + 0.9 - 0.0, 10.5 - 5.5 * math.sin(j / 12 * math.pi)) for j in range(13)]
        k.lay(lambda p, q=pts: string(p, q, 0.75), 'stripped_birch_wood', soft=True)
        for d in (-7, 7):
            a = m + d
            k.lay(lambda p, a=a: np.maximum(np.abs(np.hypot(turn(p)[0] - R0, p[1] - yc) - r0 - 0.7) - 0.6, off(turn(p)[1], a) * math.pi / 180 * R0 - 0.8), 'red_terracotta')
    k.cut(lambda p: np.maximum(np.maximum(np.abs(p[0] - cx) - 8.5, cz + 20 - p[2]), np.abs(p[1] - 20.5) - 20))
    k.cut(lambda p: np.maximum(np.maximum(np.abs(p[0] - cx) - 3.4, p[2] - cz + 20), np.abs(p[1] - 3.9) - 3.4))
    face = k.body(lambda p: np.maximum(np.maximum(tube(p), np.abs(np.abs(p[0] - cx) - 9) - 0.6), cz + 20 - p[2]))
    for side in ('east', 'west'):
        def layers(x, y, z):
            d = math.hypot(math.hypot(x - cx, z - cz) - R0, y - yc)
            return WHITE if d > 6.9 else RED if d > 5.9 else 'light_gray_wool' if d > 5 else RED if 2.3 < math.hypot(math.hypot(x - cx, z - cz) - R0, y - 2.4) < 3.4 else None
        k.paint(Body(face.m & (np.arange(W).reshape(-1, 1, 1) < cx if side == 'east' else np.arange(W).reshape(-1, 1, 1) > cx)), side, layers)
    for x, side in ((cx - 12, 'east'), (cx + 12, 'west')):
        k.pierce(x, 1, cz + int(math.sqrt(R0 * R0 - 144)) + 1, side, w=3, h=3, far=6)
    # a frame for the pier's own gate
    for z, way in ((cz - 32, 'south'), (cz - 45, 'north')):
        for i in range(-5, 6):
            for j in range(1, 10):
                d = max(abs(i), j - 4)
                if d == 4 or d == 5 and j == 9:
                    q = next((q for q in (range(z + 2, z - 6, -1) if way == 'south' else range(z - 3, z + 6)) if k.block(cx + i, j, q)), None)
                    if q is not None:
                        k.set(cx + i, j, q, RED)
    # the valve, and its cap on a strap
    vx, vz = cx + int(R0), cz
    k.lay(lambda p: lathe((p[0] - vx, p[1] - 11, p[2] - vz), [(0, 5.4), (1.6, 5.0), (1.7, 3.3), (7, 3.3), (7.1, 4.0), (8.5, 4.0)]), 'light_blue_concrete')
    strap = [(vx + 3, 17, vz + 3), (vx + 6, 18, vz + 5), (vx + 8, 14, vz + 6), (vx + 8.6, 10, vz + 7)]
    k.lay(lambda p: string(p, strap, 0.9), 'light_blue_terracotta')
    pose = Pose((vx + 8.8, 6.5, vz + 7), 0, 0, 78)
    k.lay(lambda p: lathe(pose(p), [(-1, 4.6), (0.6, 4.6), (0.7, 2.6), (2.4, 2.4)]), 'light_blue_concrete')
    k.air(vx, 1, vz, vx, 20, vz).air(vx - 1, 12, vz, vx - 1, 20, vz).air(vx - 1, 12, vz - 1, vx, 20, vz + 1)
    k.rungs(vx, vz, 1, 19, 'west', 'light_blue_concrete')
    k.rungs(vx - 5, vz, 13, 19, 'west', 'light_blue_concrete').air(vx - 5, 20, vz, vx - 2, 22, vz)
    k.fill(vx - 4, 19, vz, vx - 2, 19, vz, 'light_blue_concrete').air(vx - 4, 20, vz, vx - 1, 22, vz)
    # a way up over the outside of the ring
    way = []
    for t in np.linspace(0, 1, 15):
        y = 1 + 13 * t
        out = R0 + math.sqrt(max(0.0, r0 * r0 - (y - 1 - yc) ** 2)) + 1.6 if y < 11 else R0 + 7.5 - (y - 11) * 2.2
        way.append((*spot(80 - 48 * t, out)[:1], round(y * 2) / 2, spot(80 - 48 * t, out)[2]))
    k.trail(way, 3, 'spruce_slab', full='spruce_planks', under='spruce_planks', deep=1, clear=4, rail='spruce_fence', every=1)
    for x, y, z in way[2:-2:2]:
        for j in range(int(y) - 2, -1, -1):
            k.soft(x, j, z, 'stripped_spruce_log[axis=y]')
    # the rooms, one after another round the ring
    def at(a, r):
        x, _, z = spot(a, r)
        return int(math.floor(x + 0.5)), int(math.floor(z + 0.5))

    def facing(a, inward=True):
        """The wind that is nearest to looking at the middle of the deck."""
        dx, dz = -math.cos(math.radians(a)), -math.sin(math.radians(a))
        if not inward:
            dx, dz = -dx, -dz
        return ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else ('south' if dz > 0 else 'north')
    # doors to the deck and to the outside, and round windows
    for a, side in ((112, 1), (146, 1), (214, 1), (240, 1), (295, 1), (62, 1), (152, -1), (298, -1)):
        x, z = at(a, R0 - side * 4)
        k.pierce(x, 1, z, facing(a, side > 0), w=3, h=3, far=8)
    for a in list(range(105, 263, 11)) + list(range(279, 360, 11)) + list(range(3, 78, 11)):
        for side in (1, -1):
            if min(abs((a - m + 180) % 360 - 180) for m in bands) < 5:
                continue
            x, z = at(a, R0 - side * 4)
            if k.empty(*(lambda q: (q[0], 2, q[1]))(at(a, R0 - side * 7.2))) or min(a % 180, 180 - a % 180) < (31 if side > 0 else 25):
                continue
            k.pierce(x, 6, z, facing(a, side > 0), w=2, h=2, glass='light_blue_stained_glass', far=8, trim=RED)
    for m in (135, 225, 315):
        x, z = at(m, R0)
        for dx in (-2, -1, 0, 1, 2):
            for dz in (-2, -1, 0, 1, 2):
                if math.hypot(dx, dz) < 2.3:
                    for y in (1, 2, 3):
                        if k.says(x + dx, y, z + dz) == 'red_wool':
                            k.set(x + dx, y, z + dz, 'air')
    # first aid
    for a in (109, 117, 125):
        x, z = at(a, R0 + 2)
        k.bed(x, 1, z, 'south', 'white')
    x, z = at(129, R0)
    k.set(x, 1, z, 'cauldron').set(x + 1, 1, z, 'barrel[facing=up]')
    # cubicles along the outer wall, each with its curtain
    for i, a in enumerate(range(143, 220, 7)):
        for r in (R0 + 1.4, R0 + 2.4, R0 + 3.4, R0 + 4.4):
            x, z = at(a, r)
            for y in range(1, 5):
                k.soft(x, y, z, 'white_terracotta')
        colour = ('cyan', 'white', 'red', 'light_blue')[i % 4]
        for d in (1.6, 3.0, 4.4):
            x, z = at(a + d, R0 + 1.2)
            if i % 3 != 1 or d > 3.5:
                k.fill(x, 2, z, x, 4, z, colour + '_wool') if k.empty(x, 1, z) and i < 10 else None
        x, z = at(a + 3.5, R0 + 3.4)
        if i < 10:
            k.set(x, 1, z, ('barrel[facing=up]', 'dark_oak_slab[type=bottom]', 'dark_oak_slab[type=bottom]', 'dark_oak_slab[type=bottom]')[i % 4])
    x, z = at(193, R0 + 3.2)
    k.loot(x, 1, z, 'east', kind='barrel')
    # a store of balls and boards
    for a, what in ((232, 'red_concrete'), (238, 'yellow_concrete'), (244, 'light_blue_concrete')):
        x, z = at(a, R0 + 2.4)
        k.lay(lambda p, x=x, z=z: ball((p[0] - x, p[1] - 2.4, p[2] - z), 1.9), lambda x_, y_, z_, w=what: w if (x_ + z_) % 3 else WHITE)
    # where children wait who were found on the beach
    for a in (281, 287, 293, 300, 306):
        x, z = at(a, R0 + 3)
        k.chair(x, 1, z, 'south', 'birch_stairs')
    x, z = at(308, R0 + 1)
    k.note(x, 1, z, 'Lost Children', 'One boy, about five, armbands. Says his mother went up the ladder with everybody else.', 'One girl, about eight. Says there was no ladder.', 'Neither has been asked for. The chairs are to stay out.', facing=facing(308))
    # the office
    x, z = at(57, R0 + 2)
    k.desk(x, 1, z, 'north', 3).chair(x, 1, z - 1, 'south')
    x, z = at(52, R0)
    k.set(x, 1, z, 'barrel[facing=up]').set(x, 2, z, 'lantern')
    x, z = at(74, R0 - 2)
    k.note(x, 1, z, 'Pier Log', 'The Lifeguard has been on the chair since before the pier. He watches the sky. We asked what he is looking for. He blew the whistle.',
           'Everyone is called out of the water at once. We were not in the water. We went up anyway.', facing=facing(74))
    # the chamber without a door: a towel for each of them
    towels = ('red', 'white', 'cyan', 'yellow', 'light_blue', 'orange', 'white', 'pink', 'blue', 'lime')
    n = 0
    for a in np.arange(322, 399, 5.2):
        for r in (R0 - 3.2, R0 + 2.0):
            if abs((a + 180) % 360 - 180) < 6 and r > R0:
                continue
            x, z = at(a, r)
            colour = towels[n % len(towels)]
            n += 1
            for i in range(3):
                dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
                q = int(math.floor(x + dx * i * 1.0 + 0.5)), int(math.floor(z + dz * i * 1.0 + 0.5))
                for w in (0, 1):
                    e = (q[0] - round(dz) * w, 1, q[1] + round(dx) * w)
                    if k.empty(*e) and k.block(e[0], 0, e[2]) and hollow.has(*e):
                        k.set(*e, (colour if i != 1 else 'white' if colour != 'white' else 'gray') + '_carpet')
            if n % 3 == 0 and k.says(x, 1, z).endswith('_carpet'):
                k.set(x, 1, z, ('barrel[facing=up]', 'flower_pot', 'sea_pickle[pickles=2,waterlogged=false]')[n % 2])
    x, z = at(36, R0 + 2)
    k.loot(x, 1, z, facing(36))
    x, z = at(33, R0 - 1)
    k.note(x, 1, z, 'Cloakroom', 'Towels, 31. Shoes, 30 pairs. All dry and all folded.', 'They were called out and they went. They went quickly and nobody ran. The things have been kept. There is a towel over.', facing=facing(33))
    for a in list(range(104, 262, 12)) + list(range(282, 440, 12)):
        x, z = at(a % 360, R0)
        if k.empty(x, 9, z) and k.block(x, 11, z):
            k.set(x, 10, z, HANGING) if k.empty(x, 10, z) else k.set(x, 9, z, HANGING)
    # the flags one has to stay between
    for sx in (-1, 1):
        x, z = cx + sx * 12, cz + 48
        k.fill(x, 0, z, x, 30, z, 'stripped_birch_log[axis=y]').set(x, 31, z, 'gold_block').fill(x - 1, 0, z - 1, x + 1, 1, z + 1, 'polished_andesite')
        for i in range(1, 14):
            for j in range(10):
                w = round(1.5 * math.sin(i * 0.5) * i / 13)
                k.set(x + sx * i, 20 + j - (i // 6), z + w, RED if j > 4 else 'yellow_concrete')
    # what stands about on the deck, near the ring
    for a, text in ((20, 'red'), (155, 'white'), (200, 'red'), (335, 'white')):
        x, z = at(a, R0 - r0 - 2.5)
        k.set(x, 1, z, 'barrel[facing=up]')
    k.lair((cx, 1, cz), (cx, 1, cz + 42))
    front(k, 3.1, puddles=0.4)
    b = last(k)
    pockets(k, lambda x, y, z: WHITE if y > 4 else 'barrel[facing=up]')
    drips(k, 0.03, 4, low=8)
    return b


# the drop hole


def teardrop(y, foot, wide, high):
    """Half the width of a falling drop at a height, wide at its widest and high from its foot to its tip."""
    t = (y - foot - wide) / (high - wide)
    under = np.sqrt(np.maximum(0, wide * wide - (y - foot - wide) ** 2))
    over = wide * np.maximum(0, 1 - np.clip(t, 0, 1) ** 1.25) ** 1.35
    return np.where(y < foot, -1, np.where(t <= 0, under, np.where(t <= 1, over, -1)))


def drop_hole(c):
    W, H, D = 66, 66, 56
    b = c.build('seafront_drop_hole', (W, H, D), 'a piece of the sea wall with a tap on it. The tap has dripped since before the town, and there is a hole through the wall the shape of one drop and taller than a guest '
                'house. The next one hangs on the tap already. The way to what is hidden goes up inside the wall, over the promenade that is still on top of it and down through the handle of the tap')
    k = Deep(b)
    x0, x1, z0, z1, top, cx = 6, 59, 14, 28, 46, 33
    stones = ('andesite', 'stone', 'polished_andesite', 'andesite', 'smooth_stone')

    def hole(p, more=0.0):
        return np.where(p[1] > 40, 1.0, np.abs(p[0] - cx) - teardrop(p[1] + more * 0.6, -2.0, 11.5 + more, 37.0 + more * 2))

    def ragged(x):
        return 1.6 * np.sin(x * 0.9) + 1.2 * np.sin(x * 0.37 + 1)

    def wall(p):
        x, y, z = p
        side = np.maximum(x0 - x + 1.3 * np.sin(y * 0.5) * (y < 40) + 1.0 * np.sin(y * 0.23 + 2), x - x1 + 1.3 * np.sin(y * 0.44 + 2) * (y < 40) + 1.0 * np.cos(y * 0.2))
        return np.maximum(np.maximum(side, np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 - 0.2), np.maximum(y - top, -y - 1))

    def ashlar(x, y, z):
        row = y // 6
        col = (x + (row % 2) * 5) // 10
        return stones[(col * 7 + row * 13 + (z > 20) * 3) % 5]
    body = k.lay(wall, ashlar)
    # deep joints on every face
    for (x, y, z) in body.cells():
        if y < 2 or y >= top - 1:
            continue
        joint = y % 6 == 5 or (x + (y // 6 % 2) * 5) % 10 == 0
        if joint and z in (z0, z1):
            k.set(x, y, z, 'air')
        elif y % 6 == 5 and (not body.has(x - 1, y, z) or not body.has(x + 1, y, z)):
            k.set(x, y, z, 'polished_deepslate')
        elif joint and z in (z0 + 1, z1 - 1):
            k.set(x, y, z, 'deepslate_tiles')
    # the promenade on top, with its kerb
    k.lay(lambda p: np.maximum(np.maximum(x0 - 2 - p[0], p[0] - x1 - 2), np.maximum(np.abs(p[2] - 21) - 9.4, np.abs(p[1] - top) - 0.6)), 'smooth_stone')
    for x in range(x0 - 1, x1 + 2):
        for z in range(13, 30):
            if k.block(x, top, z):
                k.set(x, top, z, {PAVE: 6, 'polished_andesite': 1} if 13 < z < 29 else CHALK)
    # the hole, wet at the edge
    k.lay(lambda p: np.maximum(np.maximum(hole(p, 2.2), np.abs(p[2] - 21) - 7.4), p[1] - 40), {'light_blue_terracotta': 3, 'prismarine': 1}, soft=False)
    k.lay(lambda p: np.maximum(np.maximum(hole(p, 1.1), np.abs(p[2] - 21) - 8.6), 0.5 - p[1]), {WATER: 8, 'light_blue_concrete': 1})
    k.cut(lambda p: np.maximum(np.maximum(hole(p), np.abs(p[2] - 21) - 12), np.maximum(0.5 - p[1], p[1] - 38)))
    for x in range(cx - 12, cx + 13):
        for z in range(z0 - 1, z1 + 2):
            if abs(x - cx) < 9 and k.empty(x, 1, z):
                k.set(x, 0, z, 'water[level=0]' if math.hypot((x - cx) / 4.2, (z - 21) / 5.2) < 1 else {PAVE: 3, 'prismarine': 1})
    for z in (17, 21, 25):
        for y in (12, 24, 33):
            for sgn in (-1, 1):
                x = cx + sgn * int(round(float(teardrop(np.float64(y), -2.0, 11.5, 37.0)) + 1.6))
                if k.block(x, y, z):
                    k.set(x, y, z, 'sea_lantern')
    # water that runs up the wall from it
    for i, (x, y1) in enumerate(((cx - 9, 40), (cx - 6, 44), (cx - 4, 41), (cx + 5, 43), (cx + 8, 38), (cx + 11, 33), (cx - 12, 30))):
        for z, step in ((z1, -1), (z0, 1)):
            for y in range(20, y1):
                q = z if k.block(x, y, z) else z + step
                if k.block(x, y, q) and (k.says(x, y, q).split('[')[0] in stones + ('deepslate_tiles',)):
                    k.set(x, y, q, 'dark_prismarine' if (y + i) % 5 else 'prismarine')
    # the stair in the left flank, the pump room over the hole, the rooms in the right one
    sx = 14
    left = k.room((x0 + 4, 1, z0 + 3, x0 + 12, top + 3, z1 - 3), within=k.body(lambda p: np.maximum(np.abs(p[0] - sx) - 4.4, np.abs(p[1] - 25) - 25)), floor='polished_andesite')
    k.fill(sx, 1, 21, sx, top - 1, 21, 'stripped_dark_oak_log[axis=y]')
    pump = k.room((x0 + 14, 40, z0 + 3, x1 - 14, 44, z1 - 3), floor='dark_oak_planks', wall='stone_bricks')
    k.coil(lambda y: (sx, 21), lambda y: 4.4, 1, top + 1, 0.4, 'stone_brick_slab', within=Body(left.m | False), deep=2.6)
    k.air(sx + 5, 40, 20, x0 + 14, 42, 22).fill(sx + 5, 39, 20, x0 + 14, 39, 22, 'dark_oak_planks')
    for y in (8, 20, 32):
        k.pierce(sx, y, z1 - 3, 'south', w=1, h=3, glass='glass', far=6)
        k.pierce(sx, y + 5, z0 + 3, 'north', w=1, h=3, glass='glass', far=6)
    k.pierce(sx, 1, z0 + 3, 'north', w=3, h=3, far=6, trim=CHALK).pierce(sx, 1, z1 - 3, 'south', w=1, h=3, far=6, trim=CHALK)
    rx = 52
    for y, h in ((1, 8), (12, 9), (25, 9)):
        k.room((rx - 4, y, z0 + 3, rx + 4, y + h - 1, z1 - 3), floor='dark_oak_planks' if y > 1 else 'polished_andesite', wall='stone_bricks')
        k.set(rx, y + h - 1, 21, HANGING)
    k.air(x1 - 14, 40, 20, rx + 3, 42, 22).fill(x1 - 14, 39, 20, rx + 3, 39, 22, 'dark_oak_planks').fill(x1 - 14, 43, 20, rx + 3, 43, 22, 'stone_bricks')
    k.fill(rx + 4, 1, 21, rx + 4, 42, 21, 'stripped_dark_oak_log[axis=y]').rungs(rx + 3, 21, 1, 39, 'west', 'stripped_dark_oak_log[axis=y]').air(rx + 3, 40, 21, rx + 3, 42, 21)
    k.pierce(rx, 1, z0 + 3, 'north', w=3, h=3, far=6, trim=CHALK)
    # a slit from which they watch the middle of it
    k.pierce(rx - 4, 13, 21, 'west', w=5, h=3, glass='glass', far=9)
    k.pierce(rx, 27, z1 - 3, 'south', w=3, h=3, glass='glass', far=6, trim=CHALK).pierce(rx, 14, z1 - 3, 'south', w=3, h=3, glass='glass', far=6, trim=CHALK)
    for x in (cx - 8, cx, cx + 8):
        k.pierce(x, 41, z0 + 3, 'north', w=3, h=2, glass='glass', far=6, trim=CHALK)
    # the pump, and the pipe that comes up the back and out of the front
    k.lay(lambda p: join(bar((p[0], p[1], p[2]), (cx - 5, 42, 21), (cx + 5, 42, 21), 1.9), bar(p, (cx, 42, 15), (cx, 42, 30), 1.6)), 'waxed_weathered_copper').m
    k.wheel(cx - 6, 42, 21, 2, 'x', 'red_concrete', 'iron_block')
    px = cx + 19
    pipe = [(cx, 42, 15), (cx, 42, 11.8), (cx + 1.6, 42, 10.6), (px - 2, 42, 10.6), (px, 40.4, 10.6), (px, 14, 10.6)]
    k.lay(lambda p: string(p, pipe, 2.1), {'waxed_weathered_copper': 3, 'waxed_oxidized_copper': 1})
    k.lay(lambda p: join(*[bar(p, (px, y, 10.6), (px, y + 1.2, 10.6), 2.9) for y in (14, 24, 34)], *[bar(p, (x, 42, 10.6), (x + 1.2, 42, 10.6), 2.9) for x in (cx + 5, cx + 13)]), 'waxed_exposed_cut_copper')
    for y in (24, 34):
        k.fill(px - 3, y, 11, px + 3, y, 14, 'iron_block')
    k.cut(lambda p: bar(p, (px, 12, 10.6), (px, 17, 10.6), 1.3))
    k.air(cx - 9, 40, 18, cx - 7, 42, 24)
    # the tap
    ty, bz = 42, 34
    copper = {'waxed_copper_block': 5, 'waxed_exposed_copper': 1}
    solid = lambda p: join(bar(p, (cx, ty, 28), (cx, ty, 30.4), 6.2), bar(p, (cx, ty, 28), (cx, ty, 37.5), 3.7), ball((p[0] - cx, p[1] - ty, p[2] - bz), 5.4), string(p, [(cx, ty, 37), (cx, ty - 0.6, 39.4), (cx, ty - 2.4, 41), (cx, ty - 5.5, 41.4)], 3.7),
                           bar(p, (cx, ty - 7.6, 41.4), (cx, ty - 5.4, 41.4), 4.5), bar(p, (cx, ty, bz), (cx, 53, bz), 2.7), bar(p, (cx, 47.4, bz), (cx, 49, bz), 3.9))
    tap = k.lay(solid, copper)
    arms = lambda p: join(*[rod(p, (cx, 54, bz), (cx + dx * 8.4, 54, bz + dz * 8.4), 1.5, 1.9) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))], *[ball((p[0] - cx - dx * 9, p[1] - 54, p[2] - bz - dz * 9), 2.4) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))],
                          bar(p, (cx, 52.4, bz), (cx, 55.6, bz), 4.0))
    k.lay(arms, copper)
    k.lay(lambda p: bar(p, (cx, 55.4, bz), (cx, 56.4, bz), 3.4), WHITE)
    k.lay(lambda p: np.where((p[0] > cx) & (np.abs(p[2] - bz) < 1.4), 1.0, np.maximum(bar(p, (cx, 55.4, bz), (cx, 56.4, bz), 2.9), 1.5 - np.hypot(p[0] - cx, p[2] - bz))), 'blue_concrete')
    # inside it: down through the button of the handle, along the pipe and into the spout
    inside = k.room(lambda p: np.maximum(join(bar(p, (cx, ty - 0.2, 32), (cx, ty - 0.2, 38), 2.5), ball((p[0] - cx, p[1] - ty, p[2] - bz), 3.9), string(p, [(cx, ty - 0.2, 38), (cx, ty - 1.4, 40), (cx, ty - 3, 41.4)], 2.4)), 40.5 - p[1]))
    for z in range(31, 43):
        for x in range(cx - 4, cx + 5):
            if inside.has(x, 41, z):
                k.set(x, 40, z, 'waxed_cut_copper')
    k.cut(lambda p: bar(p, (cx, ty - 9, 41.4), (cx, 40, 41.4), 2.0))
    k.fill(cx - 1, 40, 40, cx + 1, 40, 42, 'glass')
    k.lay(lambda p: bar(p, (cx, ty - 9, 41.4), (cx, 39.4, 41.4), 2.0), WATER)
    k.air(cx, 41, bz, cx, 57, bz).rungs(cx, bz, 41, 56, 'south', 'waxed_copper_block').air(cx, 57, bz, cx, 58, bz)
    k.loot(cx + 2, 41, 38, 'west').set(cx - 2, 41, bz + 2, 'lantern')
    # the next one
    foot, high, wide = 17.0, 17.6, 5.2
    nxt = lambda p: np.hypot(p[0] - cx, p[2] - 41.4) - np.where((p[1] >= foot) & (p[1] <= foot + high), np.maximum(teardrop(p[1], foot, wide, high), 0.9 * (p[1] > foot + 4)), -1)
    k.lay(nxt, (WATER, 'blue_stained_glass'), 'light_blue_concrete')
    for x, y, z in ((cx - 2, 25, 45), (cx - 3, 24, 44), (cx - 2, 26, 44), (cx - 3, 23, 45), (cx - 3, 25, 44)):
        if not k.empty(x, y, z):
            k.set(x, y, z, 'white_stained_glass')
    # the promenade as they left it
    for x in range(x0 - 1, x1 + 2):
        for z in (13, 29):
            if not (z == 29 and abs(x - cx) < 2) and k.block(x, top, z):
                k.set(x, top + 1, z, 'iron_bars' if x % 5 else 'polished_blackstone_wall').soft(x, top + 2, z, 'iron_bars' if x % 5 else 'polished_blackstone_wall')
    for x in (x0 - 1, x1 + 1):
        for z in range(13, 30):
            if k.block(x, top, z):
                k.set(x, top + 1, z, 'iron_bars')
    for x, way in ((24, 'south'), (46, 'south')):
        lamp(k, x, 15, y=top, h=7, way=way)
    k.bench(38, top + 1, 26, 'north', 4).bench(24, top + 1, 26, 'north', 4)
    # out on to the pipe and up the neck of the tap
    k.fill(cx - 1, top, 29, cx + 1, top, 30, 'waxed_cut_copper').air(cx - 1, top + 1, 28, cx + 1, top + 3, 29)
    k.rungs(cx, bz - 4, top + 1, 55, 'north', 'waxed_copper_block').air(cx, 56, bz - 4, cx, 58, bz - 4)
    # what is written on it
    for y in range(1, 38):
        x = cx + 14
        q = z1 if k.block(x, y, z1) else z1 - 1
        if y % 4 == 0:
            k.fill(x, y, q, x + (3 if y % 12 == 0 else 1), y, q, CHALK)
        elif k.block(x, y, q):
            k.set(x, y, q, CHALK)
    for word, y in (('SEA', 29), ('AIR', 22)):
        k.show(words(word, CHALK), 21, y, z1, 'south').show(words(word, CHALK), 21, y, z1 - 1, 'south')
    # a rail round the stair, open where it comes out
    for x in range(sx - 5, sx + 6):
        for z in range(z0 + 2, z1 - 1):
            if max(abs(x - sx), abs(z - 21) - 0.0) == 5 and k.block(x, top, z) and k.empty(x, top + 1, z) and not any((k.says(x + a, y, z + d) or '').startswith('stone_brick_slab') for a in (-2, -1, 0, 1, 2) for d in (-2, -1, 0, 1, 2) for y in (top, top - 1)):
                k.set(x, top + 1, z, 'iron_bars')
    # rooms
    k.bed(rx - 3, 1, 18, 'north', 'cyan').bed(rx - 1, 1, 18, 'north', 'white').set(rx - 2, 1, 17, 'barrel[facing=up]').set(rx - 2, 2, 17, 'lantern').set(rx - 4, 1, 25, 'barrel[facing=up]').set(rx - 3, 1, 25, 'crafting_table')
    k.table(rx - 3, 12, 23, 3, 1, 'dark_oak', things=('white_candle[candles=2,lit=true]', None, 'flower_pot')).chair(rx - 2, 12, 24, 'south', 'dark_oak_stairs').chair(rx - 3, 12, 20, 'west', 'dark_oak_stairs').chair(rx - 3, 12, 21, 'west', 'dark_oak_stairs')
    k.loot(rx + 3, 25, 18, 'west', kind='barrel').shelves(rx - 4, 25, 17, 'south', 4, 3).set(rx - 4, 25, 25, 'barrel[facing=up]').set(rx - 4, 26, 25, 'lantern')
    k.note(rx - 3, 12, 19, 'Drop Hole Log', 'The hole is the shape of one drop falling. It is taller than the guest houses. Something went out of it in the order of things that fall. We have not been told what.',
           'It is wet at the edge. It is wetter in the middle, where there is nothing.', facing='east')
    k.note(cx + 9, 40, 24, 'Plumber', 'There is another one on the tap. In spring it was the size of a fist. It is now the size of the van.', 'I have turned the tap both ways. It is off. It was always off.',
           'The pipe goes down the back of the wall and stops about here. It is full.', facing='north')
    for x in (cx - 11, cx + 11):
        k.set(x, 44, 21, HANGING)
    k.zone('thin', cx - 2, 1, 19, cx + 2, 4, 23)
    # rings on the ground under the next one
    for x in range(W):
        for z in range(30, D):
            r = math.hypot(x - cx, z - 41.4)
            if r < 13 and k.empty(x, 0, z):
                k.set(x, 0, z, 'water[level=0]' if r < 2.6 or 5 < r < 6.6 or 9.2 < r < 10.4 else 'prismarine' if r < 11.6 else PAVE)
    front(k, 1.9)
    b = last(k)
    drips(k, 0.06, 4, low=30)
    return b


# the subject


def the_reflection(c):
    W, H, D = 74, 76, 74
    b = c.build('seafront_the_reflection', (W, H, D), 'the subject of the copy, put under glass: the town with the water it was seen in and the town under the water. It stands on a stand with a key like something '
                'brought home from a holiday. The upper town is empty. The people are all in the lower one, feet to feet with whoever walks over them, and the only way in is from below')
    k = Deep(b)
    cx, cz, R, P = 37, 37, 30.0, 40
    ballp = lambda p, r: ball((p[0] - cx, p[1] - P, p[2] - cz), r)
    # the glass
    shine = lambda x, y, z: 'white_stained_glass' if (0.52 < math.atan2(z - cz, cx - x) < 1.0 and 48 < y < 62 or 0.7 < math.atan2(z - cz, cx - x) < 0.95 and 43 < y < 46) else 'glass' if y >= P else WATER
    shell = k.body(lambda p: ballp(p, R)) - k.body(lambda p: ballp(p, R - 1.15))
    k.write(shell.m, shine)
    inner = k.body(lambda p: ballp(p, R - 1.15))
    k.lay(inner & k.body(lambda p: np.abs(p[1] - P) - 0.4 + 0 * p[0] + 0 * p[2]), lambda x, y, z: 'glass' if math.hypot(x - cx, z - cz - 5) < 10.5 else WATER)
    # the town
    G = P + 1

    def house(x, z, w, d, way, colour, roof, h=6, stack=True):
        """A small house with its door in the side way of it."""
        k.ring(x, G, z, x + w - 1, G + h - 1, z + d - 1, colour).fill(x + 1, G - 1, z + 1, x + w - 2, G - 1, z + d - 2, 'spruce_planks')
        along = w >= d
        n = (d if along else w) // 2 + 1
        for i in range(n + 1):
            if along:
                k.fill(x - 1, G + h - 1 + i, z - 1 + i, x + w, G + h - 1 + i, z + d - i, roof if z - 1 + i <= z + d - i else None) if z - 1 + i <= z + d - i else None
                if z + i <= z + d - 1 - i:
                    k.fill(x + 1, G + h - 1 + i, z + i, x + w - 2, G + h - 1 + i, z + d - 1 - i, 'air').fill(x, G + h - 1 + i, z + i, x, G + h - 1 + i, z + d - 1 - i, colour).fill(x + w - 1, G + h - 1 + i, z + i, x + w - 1, G + h - 1 + i, z + d - 1 - i, colour)
            else:
                k.fill(x - 1 + i, G + h - 1 + i, z - 1, x + w - i, G + h - 1 + i, z + d, roof) if x - 1 + i <= x + w - i else None
                if x + i <= x + w - 1 - i:
                    k.fill(x + i, G + h - 1 + i, z + 1, x + w - 1 - i, G + h - 1 + i, z + d - 2, 'air').fill(x + i, G + h - 1 + i, z, x + w - 1 - i, G + h - 1 + i, z, colour).fill(x + i, G + h - 1 + i, z + d - 1, x + w - 1 - i, G + h - 1 + i, z + d - 1, colour)
        mx, mz = x + w // 2, z + d // 2
        ox, oz = DIRS[way]
        dx, dz = (mx, z + d - 1 if oz > 0 else z) if oz else (x + w - 1 if ox > 0 else x, mz)
        k.air(dx, G, dz, dx, G + 1, dz).door(dx, G, dz, way, 'birch_door')
        rx, rz = DIRS[RIGHT[way]]
        for i in (-2, 2):
            k.fill(dx + rx * i, G + 1, dz + rz * i, dx + rx * i, G + 2, dz + rz * i, 'glass_pane').set(dx + rx * i + ox, G, dz + rz * i + oz, SILL)
        k.fill(dx + ox, G + 3, dz + oz, dx + ox, G + 3, dz + oz, WHITE)
        k.set(mx, G, mz, 'oak_fence').set(mx, G + 1, mz, 'white_carpet').chair(mx + rx, G, mz + rz, RIGHT[way], 'oak_stairs').chair(mx - rx, G, mz - rz, LEFT[way], 'oak_stairs')
        k.set(mx - ox * 2, G + 3, mz - oz * 2, 'light[level=12]')
        if stack:
            k.fill(x + 1, G + h, z + 1, x + 1, G + h + n + 1, z + 1, 'bricks')
    rows = (('south', cx - 18, cz - 19, 7, 6, 'pink_terracotta', 'deepslate_tiles'), ('south', cx - 9, cz - 21, 6, 6, 'white_terracotta', 'bricks'), ('south', cx + 4, cz - 21, 6, 6, 'yellow_terracotta', 'deepslate_tiles'),
            ('south', cx + 12, cz - 19, 7, 6, 'light_blue_terracotta', 'bricks'), ('east', cx - 24, cz - 9, 6, 7, 'white_terracotta', 'deepslate_tiles'), ('east', cx - 25, cz + 1, 6, 7, 'light_blue_terracotta', 'bricks'),
            ('west', cx + 19, cz - 9, 6, 7, 'pink_terracotta', 'bricks'), ('west', cx + 20, cz + 1, 6, 7, 'white_terracotta', 'deepslate_tiles'))
    for way, x, z, w, d, colour, roof in rows:
        house(x, z, w, d, way, colour, roof, stack=(x + z) % 2 == 0)
    # the clock tower, straight for once, with a ladder that goes through both of them
    tz = cz - 6
    k.fill(cx - 3, G, tz - 3, cx + 3, G + 14, tz + 3, {'bricks': 6, 'granite': 1})
    for x in (cx - 3, cx + 3):
        for z in (tz - 3, tz + 3):
            k.fill(x, G, z, x, G + 19, z, WHITE)
    for y in (G + 5, G + 14):
        k.ring(cx - 3, y, tz - 3, cx + 3, y, tz + 3, WHITE)
    k.air(cx - 2, G, tz - 2, cx + 2, G + 13, tz + 2).air(cx - 2, G + 15, tz - 3, cx + 2, G + 19, tz + 3).air(cx - 3, G + 15, tz - 2, cx + 3, G + 19, tz + 2)
    for i in range(6):
        k.fill(cx - 4 + i, G + 20 + i, tz - 4 + i, cx + 4 - i, G + 20 + i, tz + 4 - i, 'waxed_oxidized_cut_copper') if i < 5 else None
    k.air(cx - 2, G + 20, tz - 2, cx + 2, G + 20, tz + 2)
    dial = art('.###.|#.#.#|#.###|#...#|.###.', {'#': INK, '.': WHITE})
    for way, x, z in (('south', cx, tz + 3), ('north', cx, tz - 3), ('east', cx + 3, tz), ('west', cx - 3, tz)):
        k.show(dial, x, G + 8, z, way)
    k.air(cx, G, tz + 3, cx, G + 1, tz + 3)
    # railing, lamps, benches and the pier into the glass
    for x in range(cx - 22, cx + 23):
        z = cz + 15
        if inner.has(x, G, z) and abs(x - cx) > 2:
            k.set(x, G, z, 'iron_bars')
    for x in (cx - 12, cx + 12):
        for z in (cz - 2, cz + 11):
            k.fill(x, G, z, x, G + 3, z, 'polished_blackstone_wall').set(x, G + 4, z, 'lantern')
    k.fill(cx - 2, P, cz + 15, cx + 2, P, cz + 26, 'spruce_planks')
    for z in range(cz + 16, cz + 27, 3):
        for x in (cx - 3, cx + 3):
            k.set(x, G, z, 'spruce_fence').set(x, P, z, 'spruce_planks')
    k.bench(cx - 9, G, cz + 13, 'north', 3).bench(cx + 7, G, cz + 13, 'north', 3)
    for x in range(cx - 17, cx + 18):
        for z in range(cz - 13, cz + 15):
            if (abs(x - cx) in (6, 7) or z in (cz - 12, cz - 11)) and inner.has(x, P, z) and (x + z) % 5:
                k.set(x, P, z, PAVE) if not (abs(x - cx) < 5 and abs(z - tz) < 5) else None
    # and the same under it
    mirror(k, P, keep=lambda x, y, z, name: inner.has(x, y, z))
    k.write(shell.m, shine)
    # everybody who lives there
    coats = ('red_wool', 'black_wool', 'white_wool', 'cyan_wool', 'yellow_wool', 'gray_wool', 'pink_wool', 'blue_wool', 'brown_wool', 'light_blue_wool')
    n = 0
    for _ in range(1400):
        a, r = k.rng.uniform(0, TAU), 25.5 * math.sqrt(k.rng.random())
        x, z = round(cx + math.cos(a) * r), round(cz + 5 + math.sin(a) * r * 0.8)
        if n > 74 or math.hypot(x - cx, z - cz - 5) < 2.4 or not all(inner.has(x + i, P - 6, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) or any(not k.empty(x + i, P - d, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1) for d in (1, 2, 3)):
            continue
        k.set(x, P - 1, z, 'polished_blackstone_wall').set(x, P - 2, z, coats[n % len(coats)]).set(x, P - 3, z, 'sandstone_wall')
        n += 1
    # what lies at the bottom of it, as in every such ball
    heap = k.body(lambda p: np.maximum(ballp(p, R - 1.15), p[1] - (19.4 - 0.16 * np.hypot(p[0] - cx, p[2] - tz) + 0.7 * np.sin(p[0] * 0.5) * np.cos(p[2] * 0.6))))
    k.lay(heap, {'white_concrete_powder': 6, 'snow_block': 3, 'light_blue_concrete_powder': 1, CHALK: 1}, soft=True)
    k.write(heap.m, lambda x, y, z: None if k.block(x, y - 1, z) or not k.says(x, y, z).endswith('_powder') else 'snow_block')
    # the stand
    base = lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(0, 21), (1.6, 21), (1.7, 18.6), (2.6, 18), (2.7, 16.2), (10, 16.2), (10.1, 17.8), (13.4, 17.8)])
    stand = k.lay(k.body(base) - k.body(lambda p: ballp(p, R - 0.1)), lambda x, y, z: 'gold_block' if y in (2, 12) else 'stripped_dark_oak_wood[axis=y]' if (math.floor(math.atan2(z - cz, x - cx) * 9) + 40) % 3 else 'dark_oak_planks')
    k.write(shell.m & (np.arange(H).reshape(1, H, 1) < 14), WATER)
    room = k.room(lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(0.6, 12.4), (5, 12.4), (8.4, 11)]), floor='dark_oak_planks', wall='spruce_planks')
    k.pierce(cx, 1, cz + 10, 'south', w=3, h=3, far=14, trim='gold_block')
    # the plate with its name
    name = words('FOUND', INK)
    k.paint(Body(stand.m & (np.arange(D) > cz).reshape(1, 1, D)), 'south', lambda x, y, z: (name(x - cx + 0.5, y - 5 + 0.5) or 'gold_block') if abs(x - cx) < 12 and 4 <= y <= 10 else None)
    # the key at the back
    k.lay(lambda p: join(rod(p, (cx, 6, cz - 13), (cx, 6, cz - 23), 1.3), np.maximum(join(ring((p[0] - cx - 4.4, p[1] - 6, p[2] - cz + 26), 3.4, 1.2, 'z'), ring((p[0] - cx + 4.4, p[1] - 6, p[2] - cz + 26), 3.4, 1.2, 'z')), np.abs(p[2] - cz + 26) - 1.2), bar(p, (cx, 6, cz - 22), (cx, 6, cz - 27.4), 1.9)), 'gold_block')
    # the works: a drum with pins and a comb
    k.lay(lambda p: bar(p, (cx - 7, 4, cz - 5), (cx + 5, 4, cz - 5), 2.7), 'waxed_copper_block')
    for x in range(cx - 7, cx + 6):
        for j in range(8):
            a = j * TAU / 8 + x * 1.3
            if (x * 5 + j * 3) % 4 == 0:
                k.soft(x, round(4 + math.sin(a) * 3.1), round(cz - 5 + math.cos(a) * 3.1), 'gold_block')
    for x in range(cx - 7, cx + 6):
        k.fill(x, 1, cz, x, 1, cz, 'iron_block').soft(x, 2, cz, 'iron_block').set(x, 3, cz - 1, 'smooth_stone_slab[type=bottom]') if x % 2 else k.set(x, 1, cz, 'note_block')
    # up through the heap
    ux, uz = cx + 9, cz + 3
    topy = next(y for y in range(30, 5, -1) if k.block(ux, y, uz))
    k.fill(ux + 1, 1, uz, ux + 1, topy, uz, 'stripped_dark_oak_log[axis=y]').rungs(ux, uz, 1, topy, 'west').air(ux, topy + 1, uz, ux, topy + 3, uz).air(ux - 1, 1, uz, ux - 1, 3, uz)
    # and up through both towers
    k.air(cx - 2, P - 13, tz - 2, cx + 2, P - 1, tz + 2).air(cx - 2, P, tz - 2, cx + 2, P, tz + 2).fill(cx - 1, P, tz - 2, cx + 1, P, tz + 2, 'spruce_planks')
    low = next(y for y in range(30, 10, -1) if heap.has(cx - 2, y, tz))
    k.fill(cx - 3, low - 1, tz, cx - 3, P + 16, tz, 'stripped_dark_oak_log[axis=y]').air(cx - 2, low + 1, tz, cx - 2, P + 18, tz).rungs(cx - 2, tz, low + 1, P + 15, 'east')
    k.show(dial, cx - 3, G + 8, tz, 'west').show(turned(dial), cx - 3, P - 1 - 12, tz, 'west')
    for y in range(low + 1, P + 16):
        if not k.block(cx - 3, y, tz):
            k.set(cx - 3, y, tz, 'stripped_dark_oak_log[axis=y]')
    k.air(cx, G, tz + 3, cx, G + 1, tz + 3).set(cx, P, tz + 3, 'spruce_planks')
    k.fill(cx - 1, G + 14, tz - 2, cx + 2, G + 14, tz + 2, 'spruce_planks').fill(cx - 2, G + 14, tz + 1, cx - 2, G + 14, tz + 2, 'spruce_planks').fill(cx - 2, G + 14, tz - 2, cx - 2, G + 14, tz - 1, 'spruce_planks')
    k.loot(cx + 2, G + 15, tz - 2, 'west').set(cx + 2, G + 15, tz + 2, 'lantern').set(cx + 1, G, tz - 2, 'lantern').set(cx + 1, G + 19, tz, 'light[level=12]')
    k.loot(cx - 8, 1, cz + 7, 'east', kind='barrel').set(cx - 9, 1, cz + 5, 'barrel[facing=up]').set(cx - 9, 2, cz + 5, 'lantern').set(cx + 7, 1, cz + 7, 'crafting_table').set(cx - 6, 1, cz + 8, 'lantern')
    for x, z in ((cx - 6, cz + 4), (cx + 5, cz + 4), (cx, cz - 9)):
        y = next((y for y in range(3, 14) if k.block(x, y, z)), None)
        if y and y > 5:
            k.set(x, y - 1, z, HANGING)
    k.note(cx + 6, 1, cz + 8, 'Subject Record', 'Copy E-3. Subject: the reflection of D-3 in its own water. It was lifted out the right way up. It is exactly as wrong as before but now it faces the same way we do.',
           'The people in the pool do not wave. They stand very still. We think that is worse.', 'Filed as found.', facing='west')
    k.note(cx + 3, G, cz + 3, 'Head Count', 'We walked over them with a clicker. They stand where the people of the upper town would stand if there were any.',
           'There is one place free. It is in front of the clock tower, about there where the paper is. Please do not stand on it for long.', facing='west')
    k.zone('subject', cx - 3, G, cz + 2, cx + 3, G + 4, cz + 8)
    front(k, 0.9)
    lamp(k, 9, 62)
    lamp(k, 65, 62)
    b = last(k)
    drips(k, 0.02, 4, low=60)
    return b


# the post


def post(c):
    W, H, D = 50, 48, 58
    b = c.build('seafront_post', (W, H, D), 'the camp in this copy: one of the viewers of the front that take a coin and show the sea for two minutes. Somebody has tipped it up to look at the sky. The camp is in the '
                'head of it, one tube is the lookout, the other the store, the good window is where the eyes go and what it has swallowed lies in its foot')
    k = Deep(b)
    cx, cz, py, fy = 25, 23, 28, 25
    pose = Pose((cx, py, cz), 0, -25, 0)
    own = lambda p, u=0, v=0, w=0: tuple(q - d for q, d in zip(pose(p), (u, v, w)))
    # foot, column and fork
    k.lay(lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(0, 9.6), (1.3, 9.6), (1.4, 7.6), (2.6, 7.2), (3.4, 5.9), (12, 5.5), (14.4, 7), (16.4, 7.6)]), 'gray_concrete')
    for y, r in ((3, 6.6), (9, 6.2), (16, 8.0)):
        k.lay(lambda p, y=y, r=r: np.maximum(np.abs(np.hypot(p[0] - cx, p[2] - cz) - r) - 0.7, np.abs(p[1] - y) - 0.4), 'iron_block', soft=True)
    for sgn in (-1, 1):
        k.lay(lambda p, s=sgn: string(p, [(cx + s * 4, 15.4, cz), (cx + s * 11, 16.6, cz), (cx + s * 13.4, 20, cz), (cx + s * 13.4, py, cz)], 1.7), 'gray_concrete')
        k.lay(lambda p, s=sgn: bar(p, (cx + s * 11, py, cz), (cx + s * 15.4, py, cz), 2.7), 'iron_block')
    # the head: it has eyes, and a slot where a mouth would be
    k.lay(lambda p: join(box(pose(p), 11, 8, 8.4, 4.5), *[bar(pose(p), (s * 5.8, 0.6, 2), (s * 5.8, 0.6, 16.4), 5.9) for s in (-1, 1)]), 'cyan_concrete')
    k.lay(lambda p: join(*[np.maximum(bar(pose(p), (s * 5.8, 0.6, 15.6), (s * 5.8, 0.6, 19), 6.9), 5.0 - np.hypot(pose(p)[0] - s * 5.8, pose(p)[1] - 0.6)) for s in (-1, 1)]), 'iron_block')
    k.lay(lambda p: join(*[bar(pose(p), (s * 4.6, 2.2, -13), (s * 4.6, 2.2, -6), 3.3) for s in (-1, 1)]), 'iron_block')
    k.lay(lambda p: join(*[np.maximum(bar(pose(p), (s * 4.6, 2.2, -14.4), (s * 4.6, 2.2, -11.6), 4.1), 2.2 - np.hypot(pose(p)[0] - s * 4.6, pose(p)[1] - 2.2)) for s in (-1, 1)]), 'black_wool')
    k.lay(lambda p: join(rod(pose(p), (-4, 8, -3), (-4, 11, -3), 0.9), rod(pose(p), (4, 8, -3), (4, 11, -3), 0.9), rod(pose(p), (-4, 11, -3), (4, 11, -3), 0.9)), 'iron_block')
    k.lay(lambda p: box(own(p, 0, -5.4, 9.4), 3.6, 3.4, 1.6, 0.4), 'iron_block')
    k.lay(lambda p: box(own(p, 0, -5.0, 11), 0.7, 2.0, 1.4), INK)
    # the rooms in it
    trunk = k.room(lambda p: np.maximum(box(pose(p), 9.6, 6.6, 6.9, 3.6), fy + 0.5 - p[1]), floor='spruce_planks')
    k.room(lambda p: np.maximum(join(*[bar(pose(p), (s * 5.8, 0.6, 1), (s * 5.8, 0.6, 16.2), 4.6) for s in (-1, 1)]), fy + 0.5 - p[1]))
    for sgn in (-1, 1):
        x = cx + sgn * 6
        e = pose.out(sgn * 5.8, -3.3, 15.4)
        k.trail([(x, fy + 1, cz + 1), (x, fy + 1, cz + 2.4), (x, round(e[1] * 2) / 2, e[2])], 6.4, 'spruce_slab', full='spruce_planks', under='cyan_concrete', deep=1, clear=4)
    # the eyes
    k.lay(lambda p: join(*[bar(pose(p), (s * 5.8, 0.6, 16.4), (s * 5.8, 0.6, 17.6), 5.2) for s in (-1, 1)]), WATER)
    k.lay(lambda p: join(*[np.maximum(bar(pose(p), (s * 5.8, 0.6, 16.4), (s * 5.8, 0.6, 17.6), 5.2), np.maximum(np.abs(pose(p)[0] - s * 5.8 + 2.4 - 0.45 * (pose(p)[1] - 2.6)) - 0.7, np.abs(pose(p)[1] - 2.6) - 1.7)) for s in (-1, 1)]), 'white_stained_glass')
    # the good window is where the eyes go
    k.cut(lambda p: join(*[bar(pose(p), (s * 4.6, 2.2, -15), (s * 4.6, 2.2, -5), 2.3) for s in (-1, 1)]))
    k.lay(lambda p: join(*[bar(pose(p), (s * 4.6, 2.2, -13.2), (s * 4.6, 2.2, -12.0), 2.6) for s in (-1, 1)]), 'glass')
    k.lay(lambda p: join(*[np.maximum(bar(pose(p), (s * 4.6, 2.2, -12.0), (s * 4.6, 2.2, -6.2), 2.6), pose(p)[1] - 0.7) for s in (-1, 1)]), SILL)
    # up round the column on iron steps and in by the belly
    wide = lambda y: float(np.interp(y, [0, 11, 14.4, 16, 17], [8.2, 8.2, 10.2, 10.2, 9.0]))
    k.coil(lambda y: (cx, cz), wide, 1, 17, math.pi, 'spruce_slab', deep=2.4, clear=4)
    for (x, y, z), role in sorted(k.b.grid.items()):
        if role != 'air' and 3 < y < 17 and k.says(x, y, z).startswith('spruce_slab'):
            r, a = math.hypot(x - cx, z - cz), math.atan2(z - cz, x - cx)
            if r > wide(y) - 0.7:
                if int(math.degrees(a) + 720) % 24 < 8:
                    for q in np.arange(r, 4, -0.5):
                        k.soft(cx + math.cos(a) * q, y - 1, cz + math.sin(a) * q, 'iron_block')
                if k.empty(x, y + 1, z):
                    k.set(x, y + 1, z, 'iron_bars')
    lx, lz = cx + 5, cz + 4
    k.fill(lx, 17, lz - 1, lx, fy, lz - 1, 'iron_block').rungs(lx, lz, 17, fy, 'south', 'iron_block').air(lx, fy + 1, lz, lx, fy + 3, lz).fill(lx, fy + 1, lz - 1, lx, fy + 1, lz - 1, 'spruce_fence')
    # what it has eaten, by the way a coin goes
    vault = k.room(lambda p: lathe((p[0] - cx, p[1], p[2] - cz), [(0.6, 4.0), (12.4, 4.0)]), floor='gray_concrete')
    k.lay(lambda p: bar(p, (cx, 13, cz), (cx, fy, cz), 2.2), 'iron_block', soft=True)
    k.air(cx, 1, cz, cx, fy + 2, cz).fill(cx, 1, cz - 1, cx, fy, cz - 1, 'iron_block').rungs(cx, cz, 1, fy, 'south', 'iron_block')
    for i in range(60):
        a, r = k.rng.uniform(0, TAU), k.rng.uniform(0, 4.2)
        x, z = round(cx + math.cos(a) * r), round(cz + math.sin(a) * r)
        if (x, z) in ((cx, cz), (cx, cz + 1), (cx - 1, cz + 1), (cx - 1, cz + 2), (cx, cz + 2)):
            continue
        for y in range(1, 1 + max(1, round(r - 1.2) + k.rng.randint(-1, 1))):
            if vault.has(x, y, z):
                k.set(x, y, z, 'gold_block' if (i + y) % 3 else 'raw_gold_block')
    k.loot(cx - 1, 1, cz + 3, 'north').set(cx + 2, 5, cz, 'light[level=13]')
    k.note(cx, 1, cz + 3, 'Out of Order', 'It takes the coin and shows you the sea for two minutes. After that it shows you something else for nothing.', 'We have asked for the money back. There is a lot of it. None of it is ours.', facing='north')
    # a home
    y = fy + 1
    for i, colour in enumerate(('cyan', 'white')):
        k.bed(cx - 8, y, cz - 2 + 2 * i, 'west', colour) if trunk.has(cx - 9, y, cz - 2 + 2 * i) else k.bed(cx - 7, y, cz - 2 + 2 * i, 'west', colour)
    k.set(cx - 8, y, cz - 1, 'barrel[facing=up]').set(cx - 8, y + 1, cz - 1, 'lantern')
    k.set(cx + 8, y, cz - 2, 'crafting_table').set(cx + 8, y, cz - 1, 'smoker[facing=west,lit=true]').set(cx + 8, y, cz, 'barrel[facing=up]').set(cx + 8, y + 1, cz, 'flower_pot')
    k.table(cx - 1, y, cz - 4, 3, 1, 'spruce', things=('white_candle[candles=2,lit=true]', None, 'cake')).chair(cx, y, cz - 3, 'south')
    k.note(cx + 2, y, cz - 5, 'Field Post, E3', 'MFLUX field post. A bed, a store and a bench. They work here and nowhere else.', 'The window at the back is a good one. Do not leave anything on the sill overnight. We do it every night.', facing='south')
    # the store in one tube, a chair under the sky in the other
    def stand_on(x, z):
        q = next(q for q in range(fy, 38) if not k.empty(x, q, z) and k.empty(x, q + 1, z) and k.empty(x, q + 2, z))
        if not k.block(x, q, z):
            k.set(x, q, z, 'spruce_planks')
        return q + 1
    for x, z in ((cx + 3, cz + 6), (cx + 3, cz + 7), (cx + 9, cz + 6)):
        if k.empty(x, y, z) and k.block(x, y - 1, z):
            k.set(x, y, z, 'barrel[facing=up]')
    k.loot(cx + 9, y, cz + 5, 'west', kind='barrel')
    for x in (cx - 6, cx - 7):
        k.chair(x, stand_on(x, cz + 11), cz + 11, 'north')
    k.note(cx - 4, stand_on(cx - 4, cz + 10), cz + 10, 'Watch', 'Twenty past four. Forty of them on the sky, all waving.', 'Half past. Forty. One of them has something in his other hand. It is a pair of these.', facing='west')
    for x, z in ((cx - 5, cz + 1), (cx + 5, cz - 1)):
        q = next((q for q in range(y + 2, 40) if k.block(x, q, z)), None)
        if q and k.empty(x, q - 1, z):
            k.set(x, q - 1, z, HANGING)
    k.zone('post', cx - 9, y, cz - 6, cx + 9, y + 5, cz + 5)
    # the name of it, in enamel
    k.fill(cx - 9, 4, cz + 11, cx + 9, 12, cz + 11, WHITE).fill(cx - 8, 5, cz + 12, cx + 8, 11, cz + 12, 'blue_concrete').show(words('VIEW', WHITE), cx, 6, cz + 12, 'south')
    for x in (cx - 4, cx + 4):
        k.fill(x, 8, cz + 4, x, 8, cz + 10, 'iron_block')
    front(k, 2.7)
    lamp(k, 6, 49, way='east')
    k.bench(36, 1, 48, 'south', 4)
    b = last(k)
    pockets(k, 'gold_block')
    drips(k, 0.05, 4, low=20)
    return b


# the gull


def gull(c):
    W, H, D = 104, 64, 88
    b = c.build('seafront_gull', (W, H, D), 'the one thing on this front that was not turned round, a gull. It came down to see what the crew was eating and it has a chip in its beak with the fork still in it. Two of the '
                'crew went in after the fork. They have sent word that it is dry in there and asked for their beds')
    k = Deep(b)
    zc = 30
    white, grey, horn = {'white_concrete': 6, 'snow_block': 1, 'white_wool': 1}, {'light_gray_concrete': 5, 'light_gray_wool': 1}, 'yellow_concrete'
    # the bird: an egg for a body, a neck, a head
    egg = lambda p: ball((p[0] - 62, p[1] - 37 + (p[0] - 62) * 0.06, p[2] - zc), 25, 13.6, 13.0)
    neck = lambda p: string(p, [(46, 40, zc), (39, 42.6, zc), (31, 42, zc)], 9.6, 8.0)
    skull = lambda p: ball((p[0] - 29, p[1] - 41.6, p[2] - zc), 10.4, 8.6, 8.4)
    tail = lambda p: np.maximum(np.maximum(np.abs(p[1] - 36 + (p[0] - 84) * 0.12) - 2.0, np.abs(p[2] - zc) - (4 + (p[0] - 78) * 0.26)), np.maximum(78 - p[0], p[0] - 98))
    bird = k.lay(lambda p: join(melt(melt(egg(p), neck(p), 5), skull(p), 3), tail(p)), white)
    # wings laid back, dark at the ends, where the white spots are
    for s in (-1, 1):
        wing = lambda p, s=s: np.maximum(ball((p[0] - 66, p[1] - 40.6 + (p[0] - 66) * 0.13, p[2] - zc - s * 5.6), 27, 9.4, 9.0), 7.2 - s * (p[2] - zc))
        tip = lambda p, s=s: rod(p, (84, 38, zc + s * 7), (100, 37, zc + s * 2.4), 3.2, 1.0)

        def feather(x, y, z):
            if x > 86:
                return WHITE if (x - 86) % 5 == 4 and y > 36 else INK
            rows = (x * 2 + y * 3) % 17
            return 'white_concrete' if x > 82 and rows < 3 else 'gray_concrete' if rows == 0 and y < 44 else 'light_gray_wool' if rows == 1 else 'light_gray_concrete'
        k.lay(lambda p: join(wing(p), tip(p)), feather)
    # the beak, open, with its red spot
    k.lay(lambda p: join(np.maximum(string(p, [(23, 42.4, zc), (14, 42, zc), (6, 39.6, zc), (3.4, 36, zc)], 4.6, 1.0), 38.4 - p[1] - 12 * (p[0] < 7)), np.maximum(string(p, [(23, 36.6, zc), (14, 33.4, zc), (7, 32.4, zc)], 4.4, 1.4), p[1] - 34.4 - (p[0] - 14) * 0.28)), {horn: 6, 'orange_concrete': 1})
    for x in range(9, 13):
        for z in range(zc - 5, zc + 6):
            for y in (30, 31, 32):
                if k.says(x, y, z).startswith(('yellow', 'orange')):
                    k.set(x, y, z, RED)
    # the eyes
    for s, way in ((-1, 'north'), (1, 'south')):
        for r, what in ((3.4, RED), (2.7, 'yellow_concrete'), (1.5, INK)):
            k.paint(k.body(lambda p, r=r, s=s: np.maximum(np.maximum(skull(p), np.hypot(p[0] - 26, p[1] - 44) - r), 3 - s * (p[2] - zc))), way, lambda x, y, z, what=what: what)
    # legs and feet
    for x, s, back in ((58, -1, 0), (68, 1, 6)):
        k.lay(lambda p, x=x, s=s: string(p, [(x, 26, zc + s * 5), (x + 2.6, 15, zc + s * 5.4), (x, 1, zc + s * 5.6)], 2.2, 1.3), 'pink_concrete', soft=True)
        k.lay(lambda p, x=x, s=s: np.maximum(np.maximum(np.abs(p[2] - zc - s * 5.6) - (x + 1.6 - p[0]) * 0.52, p[0] - x - 1.6), np.maximum(x - 11.6 - p[0] + 1.6 * np.abs(np.sin((p[2] - zc - s * 5.6) * 0.55)), np.abs(p[1] - 0.6) - 0.8)), 'pink_concrete')
        k.lay(lambda p, x=x, s=s: join(*[rod(p, (x, 1.8, zc + s * 5.6), (x - 11, 1.2, zc + s * 5.6 + q), 0.8) for q in (-5.4, 0, 5.4)]), 'pink_terracotta')
    # the chip across the beak, with the fork in it: the way up
    chip = {'yellow_terracotta': 4, 'orange_terracotta': 1, 'smooth_sandstone': 2}
    k.lay(lambda p: box((p[0] - 13, p[1] - 33.4 - (p[2] - zc) * 0.03, p[2] - zc - 5), 3.0, 2.7, 17, 0.6), chip)
    n = 36
    z0 = zc + 17 + n
    wood = 'birch_planks'
    k.flight(12, 1, z0, 'north', n, 3, 'birch_stairs')
    for i in range(n):
        for x in (11, 15):
            k.fill(x, max(0, i - 1), z0 - i, x, 1 + i, z0 - i, wood)
    for x in (9.6, 16.4):
        k.lay(lambda p, x=x: rod(p, (x + (1.4 if x < 13 else -1.4), 30, zc + 21), (x, 42, zc + 9), 1.0, 0.7), wood)
    k.fill(9, 28, zc + 23, 17, 29, zc + 23, wood).fill(9, 29, zc + 22, 17, 30, zc + 22, wood).fill(9, 30, zc + 21, 17, 31, zc + 21, wood)
    # in by the beak: over the chip, over the tongue and down the throat
    flesh = {'pink_terracotta': 5, 'terracotta': 1}
    inner = bird.deep(2)
    f = 37
    k.trail([(13, f, zc + 15.5), (13, f, zc + 2), (13, f, zc)], 2.9, 'smooth_sandstone_slab', full='yellow_terracotta', clear=3)
    k.air(12, f, zc - 1, 22, f + 2, zc + 1)
    for x in range(12, 24):
        for z in (zc - 1, zc, zc + 1):
            k.set(x, f - 1, z, 'yellow_terracotta' if x < 15 else 'red_terracotta')
    k.room((20, f, zc - 2, 44, f + 4, zc + 2), within=k.body(lambda p: np.maximum(np.maximum(np.abs(p[0] - 32) - 13, np.hypot(p[1] - f - 1, p[2] - zc) - 3.4), 0 * p[0])), floor='red_terracotta', wall=flesh, roof=flesh)
    k.air(18, f, zc - 1, 26, f + 2, zc + 1)
    up_ = k.room((40, f, zc - 12, 82, f + 11, zc + 12), within=inner, floor='spruce_planks', wall=flesh, roof=flesh)
    low = k.room((42, 28, zc - 12, 82, f - 2, zc + 12), within=inner, floor=flesh, wall=flesh, roof=flesh)
    for x in range(40, 82):
        for z in range(zc - 12, zc + 13):
            if up_.has(x, f, z) and k.empty(x, f - 1, z):
                k.set(x, f - 1, z, 'spruce_planks')
    k.flight(68, 28, zc + 3, 'west', 9, 2, 'spruce_stairs').air(56, f, zc + 2, 59, f + 2, zc + 3)
    # the two who went in after the fork
    k.bed(70, f, zc - 4, 'east', 'white').bed(70, f, zc - 1, 'east', 'light_gray').set(71, f, zc - 2, 'barrel[facing=up]').set(71, f + 1, zc - 2, 'lantern').rug(60, zc - 5, 66, zc - 1, f, 'cyan', edge='white')
    k.table(50, f, zc - 5, 4, 2, 'spruce', things=('white_candle[candles=3,lit=true]', None, None, None, None, 'flower_pot')).chair(51, f, zc - 6, 'north').chair(52, f, zc - 3, 'south').set(47, f, zc + 4, 'crafting_table').set(48, f, zc + 4, 'smoker[facing=north,lit=true]').set(49, f, zc + 4, 'barrel[facing=up]')
    k.loot(74, f, zc + 3, 'west', kind='barrel').set(74, f, zc + 4, 'barrel[facing=up]')
    k.note(46, f, zc - 3, 'From Inside', 'Dear all. We are both well. It is dry in here. It is the only dry place on the front.', 'We did not find the fork. We can see now that it was never in here. Please send the beds and something that is not chips.', facing='west')
    # what else it has eaten: somebody's teeth, somebody's watch
    k.lay(lambda p: np.maximum(np.maximum(np.abs(np.hypot((p[0] - 78.6) * 1.0, p[2] - zc) - 5.6) - 1.5, p[0] - 78.6), np.abs(p[1] - 28.4) - 0.9), 'pink_concrete')
    k.lay(lambda p: np.maximum(np.maximum(np.abs(np.hypot((p[0] - 78.6) * 1.0, p[2] - zc) - 5.6) - 1.5, p[0] - 78.6), np.abs(p[1] - 33.6) - 0.9), 'pink_concrete')
    for a in range(100, 262, 20):
        x, z = round(78.6 + math.cos(math.radians(a)) * 5.7), round(zc + math.sin(math.radians(a)) * 5.7)
        k.fill(x, 30, z, x, 30, z, WHITE).fill(x, 32, z, x, 32, z, WHITE)
    k.loot(76, 28, zc, 'west').set(77, 28, zc + 2, 'lantern')
    k.lay(lambda p: np.maximum(np.hypot(p[0] - 54, p[1] - 32) - 3.4, np.abs(p[2] - zc + 8) - 1), 'gold_block')
    k.lay(lambda p: np.maximum(np.hypot(p[0] - 54, p[1] - 32) - 2.6, np.abs(p[2] - zc + 7) - 0.6), WHITE)
    k.set(54, 32, zc - 7, INK).set(54, 33, zc - 7, INK).set(55, 32, zc - 7, INK)
    k.note(62, 28, zc - 5, 'Swallowed', 'One watch, going. One set of teeth, upper and lower. One key to a guest house, number 5.', 'It has never eaten anything that was wet.', facing='south')
    for x, y, z in ((46, 40, zc + 3), (56, 46, zc), (66, 46, zc), (76, 42, zc), (48, 34, zc), (58, 34, zc - 4), (70, 34, zc), (28, 40, zc)):
        q = next((q for q in range(y - 3, y + 5) if k.block(x, q, z)), None)
        if q and k.empty(x, q - 1, z) and k.empty(x, q - 2, z):
            k.set(x, q - 1, z, HANGING)
    # where it got the chip, and what it left
    tx0, tx1, tz0, tz1 = 34, 62, 58, 74
    for y in range(0, 7):
        o = y // 2
        k.ring(tx0 - o, y, tz0 - o, tx1 + o, y, tz1 + o, WHITE if y < 6 else 'light_blue_concrete')
    k.fill(tx0, 0, tz0, tx1, 0, tz1, WHITE).show(words('CHIPS', 'blue_concrete'), 48, 1, tz1 + 2, 'south').show(words('CHIPS', 'blue_concrete'), 48, 1, tz1 + 1, 'south')
    for i in range(17):
        a, y = k.rng.uniform(-50, 50), 2.0 + (i % 5) * 1.6
        pose = Pose((k.rng.uniform(tx0 + 6, tx1 - 6), y, k.rng.uniform(tz0 + 3, tz1 - 3)), a, k.rng.uniform(-14, 14), k.rng.uniform(-16, 16))
        k.lay(lambda p: np.maximum(box(pose(p), 7.4, 1.7, 1.7, 0.4), 0.6 - p[1]), chip)
    for x, z, r in ((92, 30, 3.4), (86, 44, 2.2), (96, 40, 1.6), (74, 52, 2.4), (90, 18, 2.0)):
        for i in range(-5, 6):
            for j in range(-5, 6):
                if math.hypot(i, j) < r + math.sin(math.atan2(i, j) * 5 + x) * 0.9:
                    k.set(x + i, 0, z + j, WHITE if math.hypot(i, j) > r * 0.4 else 'light_gray_concrete')
    k.note(24, 1, zc + 26, 'Gull', 'It was standing here when we came. The right way round. We have checked it against the whole town and it is the town that is wrong.', 'Do not look at it while you eat.', facing='south')
    front(k, 1.1)
    b = last(k)
    pockets(k, 'white_concrete')
    drips(k, 0.02, 4, low=40)
    return b


def draw(c):
    guest_house(c)
    clock_tower(c)
    shelter(c)
    pier_end(c)
    drop_hole(c)
    the_reflection(c)
    post(c)
    gull(c)
