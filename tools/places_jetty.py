"""What stands outside the lanes of The Great Fire (D12) and one thing that lies on its river. A barn that sits like a hat on all the hay that was ever stacked under it, a fire
engine as big as a house with nobody at the pump, a mill whose sails burn like candles and still turn no faster, the ground the keeper cleared with the houses on both sides
of it cut open and a barge with a whole household on her deck. d12_places.py calls draw(c).

Nothing in this fire is ever used up. Flames stand on things the way candles do and everything under them is whole."""

import math
import random

from craft import BACK, DIRS, LEFT, RIGHT
from joinery import cart, curve, letters, winding
from places_forms import gear
from places_kilnworld import Potter, finish
from places_stoppedstorm import limb

FLAME, ASH, CLINKER, HEARTH = 'cc:jetty_flame', 'cc:jetty_ash', 'cc:jetty_clinker', 'cc:jetty_hearthstone'
OAK = {'dark_oak_planks': 5, 'stripped_dark_oak_wood[axis=y]': 1}
POST, BEAMX, BEAMZ = 'stripped_dark_oak_log[axis=y]', 'stripped_dark_oak_log[axis=x]', 'stripped_dark_oak_log[axis=z]'
PLASTER = {'white_terracotta': 7, 'calcite': 1}
BOARD = {'spruce_planks': 6, 'oak_planks': 1}
STONE = {'stone_bricks': 5, 'cobblestone': 2, 'mossy_cobblestone': 1}
HAY = {'hay_block[axis=y]': 3, 'hay_block[axis=x]': 3, 'hay_block[axis=z]': 3}
LANE = {CLINKER: 5, 'gravel': 2, 'cobblestone': 2, 'coarse_dirt': 1}
COPPER = {'waxed_copper_block': 5, 'waxed_cut_copper': 1}
RUN = {'x': BEAMX, 'z': BEAMZ}


def ground(k, mix, wobble=0.0, keep=None):
    """A yard of cinders with a ragged rim."""
    W, _, D = k.size
    return k.ground(mix, lambda x, z: max(abs(x - (W - 1) / 2) / (W / 2), abs(z - (D - 1) / 2) / (D / 2)) * 0.98 + wobble * math.sin(x * 0.4) * math.cos(z * 0.35), 5, keep=keep)


def flames(k, spots):
    for x, y, z in spots:
        if k.b.empty(round(x), round(y), round(z)):
            k.set(x, y, z, FLAME)
    return k


# the barn on its hay


def hay_barn(c):
    W, H, D = 69, 56, 61
    b = c.build('jetty_hay_barn', (W, H, D), 'a barn that sits like a hat on a hill of its own hay: they went on stacking until it was lifted off the ground, and a flame stands on every heap of it '
                'and has not eaten one straw')
    k = Potter(b)
    ground(k, {ASH: 4, 'coarse_dirt': 2, CLINKER: 1, 'dirt_path': 2}, 0.05)
    cx, cz = 34, 28

    def rise(x, z):
        """How high the hay stands on a column."""
        r = math.hypot((x - cx) / 27.5, (z - cz) / 23.5)
        if r >= 1:
            return -1
        lump = 1.3 * math.sin(x * 0.42 + 1) * math.cos(z * 0.37) + 0.8 * math.sin((x + z) * 0.61)
        return min(25, 27.5 * (1 - r ** 1.55) + lump * min(1, (1 - r) * 4))
    for x in range(W):
        for z in range(D):
            h = int(rise(x, z))
            if h > 0:
                k.fill(x, 1, z, x, h, z, HAY).set(x, 0, z, 'coarse_dirt')

    def top(x, z):
        return max(0, int(rise(x, z)))
    # the way up outside: planks laid on the hay round the hill
    path, a, y = [], 1.9, 1.0
    while y < 25:
        r = 1.0
        for _ in range(200):
            x, z = cx + 27.5 * r * math.cos(a), cz + 23.5 * r * math.sin(a)
            if rise(x, z) >= y:
                break
            r -= 0.01
        path.append((x, y, z))
        a += 0.055
        y += 0.42
    for i, (x, y, z) in enumerate(path):
        inx, inz = (cx - x), (cz - z)
        n = math.hypot(inx, inz) or 1
        half = math.floor(y * 2) / 2
        cell = math.floor(half)
        for w in range(-1, 3):
            px, pz = x + inx / n * w * 0.9, z + inz / n * w * 0.9
            k.air(px, cell + 1, pz, px, cell + 4, pz)
            k.fill(px, max(0, cell - 3), pz, px, cell - 1, pz, 'hay_block[axis=y]')
            k.set(px, cell, pz, 'spruce_planks' if half > cell else 'spruce_slab[type=bottom]')
            if half > cell:
                k.set(px, cell, pz, 'spruce_planks')

    # -- the barn, drawn straight on the top and then pushed over a little, as hats sit
    g = 26
    before = dict(k.b.grid)
    k.fill(cx - 13, g, cz - 8, cx + 13, g, cz + 8, BOARD)
    for x in range(cx - 13, cx + 14):
        for z in (cz - 8, cz + 8):
            k.fill(x, g + 1, z, x, g + 7, z, POST if (x - cx) % 5 == 3 or abs(x - cx) == 13 else 'terracotta' if (x + z) % 9 else 'brown_terracotta')
            k.set(x, g + 4, z, BEAMX) if (x - cx) % 5 != 3 else None
    for z in range(cz - 8, cz + 9):
        for x in (cx - 13, cx + 13):
            k.fill(x, g + 1, z, x, g + 7, z, POST if (z - cz) % 4 == 0 else 'terracotta')
            k.set(x, g + 4, z, BEAMZ) if (z - cz) % 4 else None
    k.gable(cx - 13, cz - 8, cx + 13, cz + 8, g + 8, 'dark_oak_stairs', {'dark_oak_planks': 4, 'spruce_planks': 1}, axis='x', over=2, ridge='dark_oak_slab[type=bottom]')
    # doors as tall as a cart on both long sides, a loft at one end
    for z in (cz - 8, cz + 8):
        k.air(cx - 3, g + 1, z, cx + 3, g + 6, z).fill(cx - 4, g + 7, z, cx + 4, g + 7, z, BEAMX)
        for x in (cx - 4, cx + 4):
            k.fill(x, g + 1, z, x, g + 6, z, POST)
    k.fill(cx + 5, g + 6, cz - 7, cx + 12, g + 6, cz + 7, BOARD).fill(cx + 5, g + 6, cz - 7, cx + 5, g + 6, cz + 7, BEAMZ)
    k.fill(cx + 5, g + 7, cz - 6, cx + 5, g + 7, cz + 7, 'dark_oak_fence').air(cx + 5, g + 7, cz + 4, cx + 5, g + 7, cz + 4)
    k.fill(cx + 4, g + 1, cz + 4, cx + 4, g + 6, cz + 4, 'ladder[facing=west]').fill(cx + 5, g + 1, cz + 4, cx + 5, g + 6, cz + 4, POST)
    k.bed(cx + 10, g + 7, cz - 5, 'north', 'red').set(cx + 8, g + 7, cz - 6, 'barrel[facing=up]').set(cx + 8, g + 8, cz - 6, 'lantern').fill(cx + 11, g + 7, cz + 2, cx + 12, g + 8, cz + 6, HAY)
    k.loot(cx + 12, g + 7, cz - 3, 'west')
    for x in (cx - 9, cx, cx + 9):
        k.fill(x, g + 7, cz - 7, x, g + 7, cz + 7, BEAMZ)
    k.set(cx, g + 6, cz, 'lantern[hanging=true]').set(cx - 9, g + 6, cz, 'lantern[hanging=true]')
    for x0, x1, z0, z1, h in ((cx - 12, cx - 7, cz - 7, cz - 3, 4), (cx - 12, cx - 10, cz + 3, cz + 7, 3), (cx - 9, cx - 7, cz + 5, cz + 7, 2)):
        k.fill(x0, g + 1, z0, x1, g + h, z1, HAY)
    for x, z in ((cx + 8, cz + 6), (cx + 10, cz + 6), (cx + 9, cz + 3)):
        k.set(x, g + 1, z, 'barrel[facing=up]')
    # the hoist sticks out over the front, and what it was lifting still hangs there
    k.fill(cx, g + 13, cz + 8, cx, g + 13, cz + 15, BEAMZ).fill(cx, g + 14, cz + 6, cx, g + 14, cz + 12, BEAMZ).air(cx - 2, g + 9, cz + 8, cx + 2, g + 12, cz + 8)
    for x in (cx - 3, cx + 3):
        k.fill(x, g + 8, cz + 8, x, g + 12, cz + 8, POST)
    flames(k, [(x, g + 18, cz) for x in range(cx - 13, cx + 14, 4)])
    # push it over: every fifth course goes one further to the east
    mine = {p: v for p, v in k.b.grid.items() if p[1] > g and before.get(p) != v}
    for p in mine:
        del k.b.grid[p]
    for (x, y, z), v in mine.items():
        nx = x + (y - g) // 6
        if nx < W:
            k.b.grid[nx, y, z] = v
    # the wagon on the hoist, half way up, with its load
    wx, wz, wy = cx + 2, cz + 15, 17
    for y in range(wy + 4, g + 13):
        k.set(wx, y, wz, 'iron_chain[axis=y]')
    k.fill(wx - 3, wy, wz - 2, wx + 3, wy, wz + 2, BOARD)
    for x in range(wx - 3, wx + 4):
        for z in (wz - 2, wz + 2):
            k.set(x, wy + 1, z, 'spruce_fence')
    k.fill(wx - 2, wy + 1, wz - 1, wx + 2, wy + 2, wz + 1, HAY).fill(wx - 1, wy + 3, wz, wx + 1, wy + 3, wz, 'hay_block[axis=x]')
    for x in (wx - 3, wx + 3):
        for z in (wz - 3, wz + 3):
            k.wheel(x, wy, z, 1, 'z', 'dark_oak_planks', 'dark_oak_planks')

    # -- inside the hill: somebody dug in on the south side, propped it up and lives there
    def tunnel(points, r, high):
        for (x0, y0, z0), (x1, y1, z1) in zip(points, points[1:]):
            n = max(1, int(math.dist((x0, y0, z0), (x1, y1, z1)) * 2))
            for i in range(n + 1):
                t = i / n
                x, y, z = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
                for i2 in range(-r, r + 1):
                    for j2 in range(-r, r + 1):
                        k.air(x + i2, y, z + j2, x + i2, y + high - 1, z + j2)
                        if y <= 1.01:
                            k.set(x + i2, 0, z + j2, {'dirt_path': 3, 'coarse_dirt': 1})
    tunnel([(cx, 1, cz + 25), (cx, 1, cz + 9)], 1, 3)
    for z in range(cz + 10, cz + 23, 4):
        if top(cx, z) > 3:
            for x in (cx - 2, cx + 2):
                k.fill(x, 1, z, x, 3, z, POST)
            k.fill(cx - 2, 4, z, cx + 2, 4, z, BEAMX).set(cx, 3, z, 'lantern[hanging=true]')
    for x in range(cx - 9, cx + 10):
        for z in range(cz - 7, cz + 10):
            r = math.hypot((x - cx) / 9.4, (z - cz - 1) / 8.0)
            if r <= 1:
                k.set(x, 0, z, BOARD).air(x, 1, z, x, max(3, int(8.5 * math.sqrt(1 - r * r) + 1)), z)
    for x, z in ((cx - 5, cz - 3), (cx + 5, cz - 3), (cx - 5, cz + 5), (cx + 5, cz + 5)):
        k.fill(x, 1, z, x, 9, z, POST)
    k.fill(cx - 5, 7, cz - 3, cx + 5, 7, cz - 3, BEAMX).fill(cx - 5, 7, cz + 5, cx + 5, 7, cz + 5, BEAMX).fill(cx - 5, 8, cz - 3, cx - 5, 8, cz + 5, BEAMZ).fill(cx + 5, 8, cz - 3, cx + 5, 8, cz + 5, BEAMZ)
    k.set(cx - 2, 6, cz - 3, 'lantern[hanging=true]').set(cx + 2, 6, cz + 5, 'lantern[hanging=true]')
    k.fill(cx - 1, 1, cz, cx + 1, 1, cz + 1, 'spruce_slab[type=top]').set(cx, 2, cz, 'candle[candles=3,lit=true]').set(cx + 1, 2, cz + 1, 'flower_pot')
    k.chair(cx - 1, 1, cz - 1, 'north').chair(cx + 1, 1, cz + 2, 'south')
    k.bed(cx - 7, 1, cz + 1, 'north', 'white').bed(cx - 7, 1, cz + 4, 'north', 'gray').set(cx - 6, 1, cz - 1, 'barrel[facing=up]').set(cx - 6, 2, cz - 1, 'lantern')
    k.set(cx + 7, 1, cz + 2, 'smithing_table').set(cx + 7, 1, cz + 1, 'barrel[facing=up]').set(cx + 7, 2, cz + 1, 'lantern').set(cx + 7, 1, cz, 'loom[facing=west]')
    # a shaft goes on up through the hay into the barn
    k.air(cx - 1, 1, cz - 7, cx, 4, cz - 6)
    for y in range(1, g + 1):
        k.set(cx, y, cz - 6, 'ladder[facing=south]').set(cx, y, cz - 7, POST)
        for dx in (-1, 1):
            k.soft(cx + dx, y, cz - 6, 'spruce_planks')
        if y > 7:
            k.set(cx, y, cz - 5, 'air' if y > g - 1 else 'spruce_planks')
    k.air(cx, g + 1, cz - 6, cx, g + 3, cz - 5)
    k.air(cx - 1, 1, cz - 5, cx + 1, 3, cz - 5)
    k.loot(cx - 3, 1, cz - 5, 'south', kind='barrel')
    b.note(cx + 3, 1, cz + 3, 'Nailed to a Prop', 'Every load that came in went under the barn because the floor was dry there. Nobody took one out again. In the spring the doorstep was at the height of my hat.',
           'It is alight in thirty places and it is warm in here and that is all. I have baked an egg in the wall.', facing='west')
    k.soft(22, 3, 45, 'hay_block[axis=y]')
    # flames on the hay, each on a stump of straw
    r = random.Random(4)
    done = []
    while len(done) < 34:
        x, z = r.randrange(6, W - 6), r.randrange(4, D - 4)
        h = top(x, z)
        if h > 1 and all(math.dist((x, z), q) > 5.5 for q in done) and k.b.empty(x, h + 1, z) and not k.empty(x, h, z) and str(k.get(x, h, z)).endswith('hay_block') and abs(x - cx) + abs(z - cz) > 14:
            k.set(x, h + 1, z, 'hay_block[axis=y]').set(x, h + 2, z, FLAME)
            done.append((x, z))
    # the yard: a fence, forks, a trough and the carts that waited their turn
    cart(k, 11, 1, 55, 'east', load=('hay_block[axis=x]', 'hay_block[axis=y]'))
    cart(k, 53, 1, 55, 'west', load=('hay_block[axis=x]', 'barrel[facing=up]'))
    for x, z in ((26, 55), (42, 55), (6, 46), (62, 46)):
        k.lamp(x, 1, z, h=4, post='dark_oak_fence')
    for x in range(18, 26):
        k.set(x, 1, 58, 'dark_oak_fence').set(x + 26, 1, 58, 'dark_oak_fence')
    k.fill(46, 1, 53, 49, 1, 53, 'water_cauldron[level=3]')
    return finish(k)


# the engine


def pump_house(c):
    W, H, D = 77, 52, 47
    b = c.build('jetty_pump_house', (W, H, D), 'the parish engine: a tub on four wheels as big as a house, a beam over it for forty people to pull on and a copper neck that points at the city with one drop '
                'at the end of it. The crew lived in the tub')
    k = Potter(b)
    ground(k, LANE, 0.04)
    cx, cz, y0, y1 = 36, 23, 8, 21
    wood = {'dark_oak_planks': 5, 'spruce_planks': 2}
    # wheels taller than a door, on axles as thick as a tree
    for x in (cx - 13, cx + 13):
        k.fill(x - 1, 7, cz - 13, x + 1, 9, cz + 13, 'stripped_dark_oak_log[axis=z]')
        for z in (cz - 13, cz + 13):
            for q in (0, 1):
                k.wheel(x, 8, z + (q if z > cz else -q), 7, 'z', 'dark_oak_planks', 'stripped_spruce_wood[axis=y]', hub='iron_block', thick=1)
            for a in range(0, 360, 6):
                k.set(x + 7.6 * math.cos(math.radians(a)), max(1, 8 + 7.6 * math.sin(math.radians(a))), z, 'polished_deepslate')
            k.disc(x, 0, z, 2.4, 'polished_deepslate')
            k.fill(x - 3, 1, z, x - 2, 1, z, 'stripped_spruce_wood[axis=y]').fill(x + 2, 1, z, x + 3, 1, z, 'stripped_spruce_wood[axis=y]')
    # the tub: staves, three hoops of iron and a red board all round with one word on it
    x0, x1, z0, z1 = cx - 20, cx + 20, cz - 9, cz + 9
    k.fill(x0, y0, z0, x1, y1, z1, wood).air(x0 + 2, y0 + 2, z0 + 2, x1 - 2, y1, z1 - 2)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                k.set(x, y, z, 'iron_block' if y in (y0 + 1, y1 - 1) else 'dark_oak_planks' if (x - x0) % 3 else 'stripped_dark_oak_wood[axis=y]')
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                k.set(x, y, z, 'iron_block' if y in (y0 + 1, y1 - 1) else 'dark_oak_planks' if (z - z0) % 3 else 'stripped_dark_oak_wood[axis=y]')
    for x in range(x0 + 2, x1 - 1):
        for z in (z0, z1):
            k.fill(x, y0 + 3, z, x, y0 + 9, z, 'red_concrete')
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1):
                k.set(x, y1, z, 'dark_oak_slab[type=top]').set(x, y0, z, 'dark_oak_slab[type=top]')
    letters(k, cx - 8, y0 + 4, z1, 'PULL', 'white_concrete', 'south')
    letters(k, cx + 8, y0 + 4, z0, 'PULL', 'white_concrete', 'north')
    # what hangs along the sides: buckets, every one full
    for x in range(x0 + 3, x1, 4):
        for z, f in ((z0 - 1, 'north'), (z1 + 1, 'south')):
            k.set(x, y0 + 2, z, 'spruce_slab[type=top]').set(x, y0 + 3, z, 'water_cauldron[level=3]')

    # -- in the tub: below the crew's room with the two cylinders through it, above a deck
    deck = y0 + 8
    k.fill(x0 + 2, y0 + 1, z0 + 2, x1 - 2, y0 + 1, z1 - 2, BOARD).fill(x0 + 2, deck, z0 + 2, x1 - 2, deck, z1 - 2, BOARD)
    for x in range(x0 + 4, x1 - 2, 6):
        k.fill(x, deck - 1, z0 + 2, x, deck - 1, z1 - 2, BEAMZ)
    for s in (-1, 1):
        k.drum(cx + s * 9, y0 + 2, y1 + 3, cz, 3.2, COPPER, inside='iron_block')
        k.disc(cx + s * 9, y1 + 3, cz, 3.6, 'waxed_cut_copper').disc(cx + s * 9, y0 + 2, cz, 3.6, 'polished_deepslate').disc(cx + s * 9, deck + 1, cz, 3.6, 'polished_deepslate')
    # its door is where the hose came out: steps up behind, on the west
    k.air(x0, y0 + 2, cz - 1, x0 + 2, y0 + 5, cz + 1).fill(x0, y0 + 2, cz - 2, x0, y0 + 6, cz - 2, 'iron_block').fill(x0, y0 + 2, cz + 2, x0, y0 + 6, cz + 2, 'iron_block').fill(x0, y0 + 6, cz - 2, x0, y0 + 6, cz + 2, 'iron_block')
    k.fill(x0 - 1, y0, cz - 1, x0 - 1, y0 + 1, cz + 1, BOARD)
    for i in range(9):
        x = x0 - 10 + i
        for z in range(cz - 1, cz + 2):
            k.set(x, 1 + i, z, 'spruce_stairs[facing=east]').set(x, i, z, 'spruce_planks' if i else CLINKER)
        for z in (cz - 2, cz + 2):
            k.set(x, 1 + i, z, 'dark_oak_planks').set(x, 2 + i, z, 'dark_oak_fence')
    for z in (cz - 2, cz + 2):
        k.fill(x0 - 5, 1, z, x0 - 5, 5, z, POST).fill(x0 - 1, 1, z, x0 - 1, 9, z, POST)
    # rooms
    for i, z in enumerate((z0 + 2, z1 - 3)):
        for x in (x0 + 5, x0 + 8, x1 - 5, x1 - 8):
            k.bed(x, y0 + 2, z + (1 if i == 0 else 0), 'north' if i == 0 else 'south', ('red', 'white', 'gray', 'brown')[(x + i) % 4])
    k.fill(cx - 2, y0 + 2, cz - 1, cx + 2, y0 + 2, cz + 1, 'spruce_slab[type=top]')
    for x in (cx - 2, cx, cx + 2):
        k.chair(x, y0 + 2, cz - 2, 'north').chair(x, y0 + 2, cz + 2, 'south')
    k.set(cx - 1, y0 + 3, cz, 'candle[candles=3,lit=true]').set(cx + 1, y0 + 3, cz, 'flower_pot').set(cx + 2, y0 + 3, cz + 1, 'orange_carpet')
    k.set(x1 - 2, y0 + 1, cz - 3, 'bricks').set(x1 - 2, y0 + 2, cz - 3, FLAME).set(x1 - 2, y0 + 3, cz - 3, 'brick_slab[type=top]').set(x1 - 2, y0 + 2, cz - 2, 'water_cauldron[level=3]').set(x1 - 2, y0 + 2, cz - 1, 'barrel[facing=up]').set(x1 - 2, y0 + 2, cz, 'barrel[facing=up]').set(x1 - 2, y0 + 3, cz, 'lantern').set(x1 - 2, y0 + 2, cz + 2, 'smithing_table')
    for x in (x0 + 7, cx, x1 - 7):
        k.set(x, deck - 2, cz - 5, 'lantern[hanging=true]').set(x, deck - 1, cz - 5, BEAMX).set(x, deck - 2, cz + 5, 'lantern[hanging=true]').set(x, deck - 1, cz + 5, BEAMX)
    for x in range(x0 + 12, x1 - 11, 2):
        k.set(x, y0 + 5, z0 + 2, 'water_cauldron[level=3]').set(x, y0 + 4, z0 + 2, 'spruce_slab[type=top]')
    b.note(cx + 4, y0 + 2, cz + 4, 'The Engine Book', 'Practice every Monday. Forty to the beam, twenty to a side, and one to say pull. All buckets to be hung up full.',
           'On the night, all forty came and all forty took hold, and nobody could remember who it was that says it.', facing='north')
    k.fill(x0 + 3, y0 + 2, z1 - 2, x0 + 3, deck, z1 - 2, 'ladder[facing=north]').set(x0 + 3, deck + 1, z1 - 2, 'air')
    k.loot(x1 - 3, y0 + 2, z1 - 3, 'north', kind='barrel')
    # the deck: water that never went out, a rail to walk on, ropes
    for x in range(x0 + 2, x1 - 1):
        for z in range(z0 + 2, z1 - 1):
            if x0 + 7 < x < x1 - 6 and abs(z - cz) < 5 and k.get(x, deck + 1, z) is None:
                k.set(x, deck + 1, z, 'water').set(x, deck, z, 'dark_oak_planks')
    for x in range(x0 + 7, x1 - 5):
        for z in (cz - 5, cz + 5):
            k.soft(x, deck + 1, z, 'dark_oak_planks')
    for z in range(cz - 5, cz + 6):
        for x in (x0 + 7, x1 - 6):
            k.soft(x, deck + 1, z, 'dark_oak_planks')
    for x, z in ((x0 + 4, z0 + 3), (x1 - 4, z0 + 3), (x1 - 4, z1 - 3)):
        k.set(x, deck + 1, z, 'lantern')

    # -- the works over it: a frame, the copper ball the water is pressed into and the beam
    top = 32
    for x in (cx - 3, cx + 3):
        for z in (cz - 7, cz + 7):
            k.fill(x, deck + 1, z, x, top, z, POST)
            k.line((x + (-5 if x < cx else 5), deck + 1, z), (x, top - 4, z), 'stripped_dark_oak_wood[axis=y]')
        k.fill(x, top + 1, cz - 7, x, top + 1, cz + 7, BEAMZ)
    for z in (cz - 7, cz + 7):
        k.fill(cx - 4, top + 1, z, cx + 4, top + 1, z, BEAMX)
    k.fill(cx, top - 1, cz - 7, cx, top - 1, cz + 7, 'iron_block')
    k.drum(cx, deck + 1, deck + 3, cz, 3.0, COPPER, inside='waxed_copper_block').ball(cx, deck + 7, cz, 4.6, COPPER)
    # the beam: down on the west, up on the east, a pole across each end to pull on
    low, high = (cx - 30, 17), (cx + 30, 45)
    for x in range(low[0], high[0] + 1):
        t = (x - low[0]) / 60
        y = low[1] + (high[1] - low[1]) * t
        half = math.floor(y * 2) / 2
        cell = math.floor(half)
        for z in (cz - 6, cz - 5, cz + 5, cz + 6):
            k.fill(x, cell - 1, z, x, cell, z, 'stripped_spruce_log[axis=x]')
            k.set(x, cell + 1, z, 'spruce_slab[type=bottom]' if half > cell else 'air')
            k.air(x, cell + 2, z, x, cell + 3, z)
    for x, y in ((low[0], low[1]), (high[0], high[1])):
        k.fill(x, y, cz - 11, x, y, cz + 11, 'stripped_spruce_log[axis=z]').fill(x + (1 if x < cx else -1), y, cz - 11, x + (1 if x < cx else -1), y, cz + 11, 'stripped_spruce_log[axis=z]')
        for z in range(cz - 10, cz + 11, 4):
            if abs(z - cz) not in (5, 6):
                k.set(x, y - 1, z, 'iron_chain[axis=y]').set(x, y - 2, z, 'iron_chain[axis=y]').set(x, y - 3, z, 'stripped_oak_log[axis=z]')
    # rods from the beam to the two cylinders
    for s in (-1, 1):
        x = cx + s * 9
        y = int(low[1] + (high[1] - low[1]) * (x - low[0]) / 60)
        k.fill(x, y1 + 4, cz, x, y - 1, cz, 'iron_block').fill(x, y - 1, cz - 5, x, y - 1, cz + 5, 'iron_block')
    # a ladder from the deck to the low end, and a board at the high end for whoever gets there
    k.fill(cx + 28, 45, cz - 4, cx + 30, 45, cz + 4, BOARD).set(cx + 30, 46, cz - 4, 'lantern').set(cx + 30, 46, cz + 4, 'lantern')
    for z in range(cz - 3, cz + 4):
        k.set(cx + 30, 46, z, 'dark_oak_fence')
    k.loot(cx + 28, 46, cz, 'west')
    k.fill(x0 + 2, deck + 1, cz - 3, x0 + 2, y1, cz - 3, 'ladder[facing=east]')
    # the neck: up out of the ball, over and down a little, with a mouth of iron and what is left in it
    neck = [(cx, deck + 10, cz), (cx, 40, cz), (cx + 3, 45, cz), (cx + 8, 47.5, cz), (cx + 14, 47, cz), (cx + 19, 44.6, cz)]
    limb(k, neck[:2], 1.6, 1.4, COPPER), limb(k, neck[1:], 1.5, 1.2, COPPER)
    limb(k, [(cx + 19, 44.6, cz), (cx + 22.5, 42.6, cz)], 1.9, 2.1, 'iron_block')
    for y, r in ((41, 0.6), (40, 1.1), (39, 1.8), (38, 2.2), (37, 1.9), (36, 1.0)):
        k.disc(cx + 24, y, cz, r, 'light_blue_stained_glass')
    k.set(cx + 24, 38, cz, 'sea_lantern')
    k.fill(cx + 24, 42, cz, cx + 24, 42, cz, 'light_blue_stained_glass')
    # round it: a trough, coils of hose, a line of buckets set down on the way to the gate
    for i in range(9):
        k.set(56 + i * 2, 1, 34 + (i % 2), 'water_cauldron[level=3]')
    for x, z in ((14, 8), (20, 6), (58, 9)):
        k.disc(x, 1, z, 2.7, 'brown_wool').disc(x, 2, z, 2.2, 'brown_wool', inner=1.2).set(x, 2, z, 'brown_carpet')
    for x, z in ((8, 10), (8, 36), (68, 10), (68, 40), (36, 43), (36, 3)):
        k.lamp(x, 1, z, h=5, post='dark_oak_fence')
    flames(k, [(cx - 29, 18, cz - 9), (cx - 29, 18, cz + 9), (x0 + 1, y1 + 1, z0 + 1), (x1 - 1, y1 + 1, z1 - 1), (x0 + 1, y1 + 1, z1 - 1), (x1 - 1, y1 + 1, z0 + 1), (cx, top + 2, cz - 7), (cx, top + 2, cz + 7)])
    return finish(k)


# the mill


def windmill(c):
    W, H, D = 71, 82, 57
    b = c.build('jetty_windmill', (W, H, D), 'a tower mill the road runs through, with sails fifty across that burn along every edge like candles laid in a cross: the flour is ground and sacked and '
                'nobody has come for it')
    k = Potter(b)
    ground(k, LANE, 0.05)
    cx, cz = 35, 25
    # the foot: a drum of stone with the road running through it from north to south
    for y in range(1, 17):
        k.disc(cx, y, cz, 13.4 - y * 0.05, STONE if y % 5 else 'polished_andesite')
    for a in range(0, 360, 30):
        x, z = cx + 14 * math.cos(math.radians(a)), cz + 14 * math.sin(math.radians(a))
        if abs(x - cx) > 6:
            k.fill(x, 1, z, x, 12, z, 'stone_bricks').set(x, 13, z, 'stone_brick_slab[type=bottom]')
    for z in range(cz - 15, cz + 16):
        for x in range(cx - 5, cx + 6):
            hi = 6 + math.sqrt(max(0, 25 - (x - cx) ** 2)) * 0.8
            if abs(x - cx) < 5:
                k.air(x, 1, z, x, hi, z)
                k.set(x, 0, z, {CLINKER: 4, 'cobblestone': 3, 'gravel': 1} if abs(x - cx) != 2 else 'polished_andesite')
        for x in (cx - 5, cx + 5):
            if math.hypot(x - cx, z - cz) < 13.4:
                k.fill(x, 1, z, x, 6, z, 'polished_andesite' if z % 4 == 0 else 'stone_bricks')
    for z in (cz - 13, cz + 13):
        for a in range(0, 181, 9):
            k.set(cx + 5.4 * math.cos(math.radians(a)), 6 + 4.8 * math.sin(math.radians(a)), z, 'polished_andesite')
    k.set(cx, 9, cz - 6, 'lantern[hanging=true]').set(cx, 9, cz + 6, 'lantern[hanging=true]')
    k.set(cx, 10, cz - 6, 'iron_chain[axis=y]').set(cx, 10, cz + 6, 'iron_chain[axis=y]')
    # rooms in the foot on both sides of the road: the store on the west, the stair on the east
    for s in (-1, 1):
        for x in range(cx - 13, cx + 14):
            for z in range(cz - 12, cz + 13):
                if (x - cx) * s >= 7 and math.hypot(x - cx, z - cz) <= 11.4:
                    k.air(x, 1, z, x, 6, z).set(x, 0, z, BOARD).air(x, 8, z, x, 14, z).set(x, 7, z, BOARD)
        for z in (cz - 1, cz, cz + 1):
            k.air(cx + s * 5, 1, z, cx + s * 6, 3, z)
        k.set(cx + s * 9, 5, cz - 4, 'lantern[hanging=true]').set(cx + s * 9, 6, cz - 4, BEAMZ)
    for y, z0 in ((1, cz - 8), (1, cz + 4), (2, cz - 8)):
        for x in range(cx - 10, cx - 7):
            for z in range(z0, z0 + 4 - (y - 1)):
                if math.hypot(x - cx, z - cz) < 11:
                    k.set(x, y, z, {'white_wool': 5, 'light_gray_wool': 1})
    # floors over the arch
    for x in range(cx - 11, cx + 12):
        for z in range(cz - 11, cz + 12):
            r = math.hypot(x - cx, z - cz)
            if r <= 11.4:
                k.set(x, 12, z, {'dark_oak_planks': 3, 'spruce_planks': 2}).air(x, 13, z, x, 16, z)
    k.flight(cx + 8, 1, cz + 6, 'north', 6, 2, 'spruce_stairs', under=None)
    k.air(cx + 8, 7, cz - 1, cx + 9, 7, cz + 3)
    k.fill(cx + 8, 7, cz, cx + 9, 7, cz, BOARD).flight(cx + 8, 7, cz, 'north', 1, 2, 'spruce_stairs')
    k.flight(cx + 7, 8, cz - 4, 'south', 5, 1, 'spruce_stairs')
    k.air(cx + 7, 12, cz - 3, cx + 7, 12, cz).set(cx + 7, 12, cz + 1, BOARD)

    # the stage all round, on brackets
    stage = 17
    for x in range(cx - 19, cx + 20):
        for z in range(cz - 19, cz + 20):
            r = math.hypot(x - cx, z - cz)
            if 10.5 < r <= 18.4:
                k.set(x, stage, z, BOARD if int(r) % 4 else 'dark_oak_planks')
            elif r <= 10.5:
                k.set(x, stage, z, BOARD)
            if 17.4 < r <= 18.4:
                k.set(x, stage + 1, z, 'dark_oak_fence')
    for a in range(0, 360, 30):
        x, z = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.line((cx + x * 13.6, stage - 5, cz + z * 13.6), (cx + x * 17.6, stage - 1, cz + z * 17.6), 'stripped_dark_oak_wood[axis=y]')
        if a % 60 == 0:
            k.set(cx + x * 17.9, stage + 2, cz + z * 17.9, 'lantern')

    # the tower: eight sides, boarded, thinner as it goes up, a beam at each corner and along each floor
    y0, y1 = stage + 1, 50
    floors = (26, 34, 42)

    def side(x, z):
        """How far out a column is in a shape with eight sides."""
        a, b2 = abs(x - cx), abs(z - cz)
        return max(a, b2, (a + b2) * 0.7071)
    for y in range(y0, y1 + 1):
        r = 10.4 - (y - y0) * 0.125
        for x in range(cx - 12, cx + 13):
            for z in range(cz - 12, cz + 13):
                d = side(x, z)
                if d <= r:
                    if d > r - 1.35:
                        a, b2 = abs(x - cx), abs(z - cz)
                        corner = abs(max(a, b2) - (a + b2) * 0.7071) < 0.75
                        k.set(x, y, z, POST if corner else 'dark_oak_planks' if y in floors or y == y1 else {'white_terracotta': 6, 'calcite': 1} if y % 4 else 'smooth_quartz')
                    else:
                        k.set(x, y, z, {'spruce_planks': 4, 'dark_oak_planks': 1} if y in floors or y == y1 else 'air')
    # doors to the stage and windows up the sides, with fire standing on the sills
    for z, out in ((cz + 10, 'south'), (cz - 10, 'north')):
        for x in (cx - 1, cx, cx + 1):
            k.air(x, y0, z - 2, x, y0 + 3, z + 2)
    for y in (22, 30, 38, 46):
        r = 10.4 - (y - y0) * 0.125
        for dx, dz, out in ((1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')):
            if y == 22 and dx == 0 or y == 46 and out == 'south':
                continue
            x, z = cx + dx * int(r), cz + dz * int(r)
            for q in (0, 1):
                for w in (0, 1):
                    k.set(x + (w if dz else 0), y + q, z + (w if dx else 0), 'orange_stained_glass_pane')
                    k.air(x - dx + (w if dz else 0), y + q, z - dz + (w if dx else 0), x - dx + (w if dz else 0), y + q, z - dz + (w if dx else 0))
            ox, oz = x + dx, z + dz
            k.set(ox, y - 1, oz, 'dark_oak_slab[type=top]').set(ox + (1 if dz else 0), y - 1, oz + (1 if dx else 0), 'dark_oak_slab[type=top]').set(ox, y, oz, FLAME)
    # a stair in the north east corner, all the way up
    k.spiral(cx + 4, cz - 4, 13, 42, 'spruce_slab', POST, r=2)
    k.fill(cx - 1, y0 - 1, cz - 5, cx - 1, y0 - 1, cz - 5, BOARD)

    # the shaft down the middle, the great wheels and the two pairs of stones as wide as a cottage
    k.fill(cx - 1, 27, cz + 1, cx - 1, y1 + 4, cz + 1, 'stripped_oak_wood[axis=y]')
    gear(k, cx - 1, 40, cz + 1, 4, 'y', 'stripped_oak_wood[axis=x]', 'spruce_planks', hub='iron_block')
    for x, z in ((cx - 4, cz + 3), (cx + 3, cz + 4)):
        k.disc(x, 27, z, 2.6, 'smooth_stone').disc(x, 28, z, 2.6, 'andesite').set(x, 29, z, 'composter[level=5]').set(x, 28, z, 'polished_andesite')
        k.fill(x, 30, z, x, 33, z, 'iron_bars')
    # what comes out of them: flour down a chute, in a heap and in sacks
    for x, z, r in ((cx - 4, cz + 3, 2.4), (cx + 3, cz + 5, 1.8)):
        for i in range(-3, 4):
            for j in range(-3, 4):
                h = r - math.hypot(i, j)
                if h > 0 and k.b.empty(x + i, y0, z + j):
                    k.fill(x + i, y0, z + j, x + i, y0 + int(h), z + j, 'white_concrete_powder')
        k.fill(x, 23, z, x, 25, z, 'spruce_fence')
    for x, z, h in ((cx - 7, cz - 2, 2), (cx - 7, cz - 1, 1), (cx - 6, cz - 3, 1), (cx - 7, cz - 3, 1), (cx + 7, cz + 1, 2), (cx + 7, cz + 2, 1)):
        k.fill(x, y0, z, x, y0 + h - 1, z, 'white_wool')
    k.set(cx, y0, cz - 6, 'spruce_slab[type=top]').set(cx - 1, y0, cz - 6, 'spruce_slab[type=top]').set(cx, y0 + 1, cz - 6, 'candle[candles=3,lit=true]').set(cx - 1, y0 + 1, cz - 6, 'white_carpet')
    for x, z in ((cx - 5, cz - 5), (cx - 5, cz + 6), (cx + 6, cz + 6)):
        k.set(x, y0, z, 'lantern')
    for y in (27, 35, 43):
        k.set(cx - 5, y, cz - 4, 'barrel[facing=up]').set(cx - 5, y + 1, cz - 4, 'lantern').set(cx + 5, y, cz + 2, 'lantern')
    k.fill(cx - 6, 35, cz - 1, cx - 5, 36, cz + 2, {'white_wool': 4, 'light_gray_wool': 1}).fill(cx - 3, 35, cz + 5, cx, 35, cz + 5, 'white_wool')
    # the miller slept under the cap, among the grain
    k.bed(cx - 5, 43, cz + 1, 'south', 'white')
    k.fill(cx + 1, 43, cz + 4, cx + 2, 44, cz + 4, 'hay_block[axis=y]')
    b.note(cx - 2, y0, cz - 5, 'The Miller\'s Slate', 'Four hundred sacks, all paid for. The baker says he will send a boy when he needs the first. It is a quarter of an hour on foot.',
           'I stopped her when the sails took fire and she would not burn. I let her go again and she would not turn. She has looked like this since.', facing='south')
    k.loot(cx + 9, 1, cz - 5, 'west', kind='barrel')

    # the cap: a boat turned over, with a tail to turn it by, and the shaft that carries the sails
    for x in range(cx - 9, cx + 10):
        for z in range(cz - 13, cz + 13):
            t = (z - cz) / 12.5
            half = 8.2 * math.sqrt(max(0, 1 - abs(t) ** 2.8))
            high = 9.5 * math.sqrt(max(0, 1 - (abs(x - cx) / (half + 0.4)) ** 2)) * (1 - 0.2 * t * t) if half > 0.5 and abs(x - cx) <= half else -1
            if high < 0:
                continue
            for y in range(y1 + 1, y1 + 2 + int(high)):
                rim = y > y1 + high - 0.9 or abs(x - cx) > half - 1.2 or abs(t) > 0.9
                if rim:
                    k.set(x, y, z, 'dark_oak_planks' if (z + y) % 3 else 'stripped_dark_oak_wood[axis=z]')
                elif y > y1:
                    k.air(x, y, z, x, y, z)
            if math.hypot(x - cx, z - cz) > 6 and k.b.empty(x, y1, z):
                k.set(x, y1, z, 'dark_oak_planks')
    k.fill(cx + 4, 43, cz + 5, cx + 4, y1 + 0, cz + 5, 'ladder[facing=north]').fill(cx + 4, 43, cz + 6, cx + 4, y1, cz + 6, 'spruce_planks')
    hub = y1 + 5
    limb(k, [(cx, hub, cz - 9), (cx, hub, cz + 16)], 1.2, 1.2, 'stripped_oak_wood[axis=z]')
    gear(k, cx, hub, cz - 1, 4, 'z', 'stripped_oak_wood[axis=x]', 'spruce_planks', hub='iron_block')
    k.set(cx - 5, y1 + 1, cz + 4, 'lantern').set(cx + 5, y1 + 1, cz + 3, 'lantern').set(cx + 5, y1 + 1, cz - 6, 'lantern')
    k.loot(cx - 4, y1 + 1, cz - 5, 'south')
    limb(k, [(cx, y1 + 3, cz - 12), (cx, stage + 3, cz - 23)], 0.7, 0.7, 'stripped_dark_oak_wood[axis=y]')
    k.fill(cx - 2, stage + 2, cz - 23, cx + 2, stage + 2, cz - 23, 'stripped_dark_oak_log[axis=x]')

    # the sails, twenty six long, cloth on half of each and fire along every edge
    z = cz + 15
    k.ball(cx, hub, z, 2.0, 'iron_block')
    turn = math.radians(17)
    for n in range(4):
        a = turn + n * math.pi / 2
        ux, uy = math.cos(a), math.sin(a)
        vx, vy = -uy, ux
        for i in range(0, 2 * 26 + 1):
            t = i / 2
            x, y = cx + ux * t, hub + uy * t
            k.set(x, y, z, 'stripped_oak_wood[axis=y]').set(x, y, z + 1, 'stripped_oak_wood[axis=y]')
        for i in range(2 * 6, 2 * 26 + 1):
            t = i / 2
            for j in range(1, 13):
                w = j / 2
                x, y = cx + ux * t + vx * w, hub + uy * t + vy * w
                bar = int(t) % 5 == 1 and i % 2 == 0 or w >= 5.5 or w == 3
                if bar:
                    k.soft(x, y, z, 'dark_oak_planks')
                elif t < 20 or (int(t) + j) % 3:
                    k.soft(x, y, z, {'white_wool': 6, 'light_gray_wool': 1} if t < 23 else 'gray_wool')
        for t in range(7, 27, 3):
            for w, up in ((6.6, 1), (0, 0)):
                x, y = cx + ux * t + vx * w, hub + uy * t + vy * w
                for dy in (1, 2):
                    if k.b.empty(round(x), round(y) + dy, z) and not k.empty(x, y + dy - 1, z):
                        k.set(round(x), round(y) + dy, z, FLAME)
                        break
    # the yard: carts with nobody, a stack of stones that were worn out
    cart(k, 47, 1, 50, 'west', load=('white_wool', 'white_wool')), cart(k, 14, 1, 48, 'east', load=('white_wool', 'hay_block[axis=x]'))
    for x, z2 in ((58, 14), (60, 40), (10, 14)):
        k.disc(x, 1, z2, 2.4, 'smooth_stone').disc(x, 2, z2, 2.0, 'andesite').set(x, 2, z2, 'polished_andesite')
    for x, z2 in ((28, 52), (42, 52), (28, 3), (42, 3), (8, 30), (62, 26)):
        k.lamp(x, 1, z2, h=5, post='dark_oak_fence')
    return finish(k)


# the keeper's ground


def firebreak(c):
    W, H, D = 97, 44, 95
    b = c.build('jetty_firebreak', (W, H, D), 'a wide lane of ash where a street was pulled down in front of the fire: on both sides houses stand cut open like cupboards with their beds and tables on '
                'show, the hooks still hang in the gables and one front stands at the end with nothing behind its door')
    k = Potter(b)
    ground(k, {ASH: 6, CLINKER: 1, 'coarse_dirt': 1, 'gravel': 1}, 0.02)
    cx = 48
    r = random.Random(11)
    # what is left of the street: floors of houses that went, flat in the ash
    for n, (x0, z0, w, d, tile) in enumerate(((25, 18, 20, 14, HEARTH), (50, 16, 22, 16, 'spruce_planks'), (24, 38, 21, 16, 'bricks'), (52, 38, 20, 17, HEARTH), (25, 60, 20, 16, 'spruce_planks'), (50, 61, 22, 15, 'bricks'))):
        for x in range(x0, x0 + w):
            for z in range(z0, z0 + d):
                edge = x in (x0, x0 + w - 1) or z in (z0, z0 + d - 1)
                if edge:
                    k.set(x, 0, z, 'stone_bricks' if (x * 3 + z) % 5 else 'cobblestone')
                elif (x * 5 + z * 7 + n) % 9 > 1 and (x + 2 * z) % 13:
                    k.set(x, 0, z, tile)
        k.fill(x0 + w // 2, 0, z0 + 1, x0 + w // 2 + 2, 0, z0 + 2, 'polished_blackstone')
    for z in range(6, 92):
        for x in range(cx - 3, cx + 4):
            if k.get(x, 0, z):
                k.set(x, 0, z, CLINKER if (x + z // 2) % 4 else 'cobblestone')

    def house(z0, w, storeys, s, papers, wares):
        """Half a house: its back wall on the outer lane, its rooms open to the gap. s is 1 for the west row, which opens to the east."""
        back = 6 if s > 0 else W - 7
        deep = 15

        def at(u, v):
            return back + s * u, z0 + v
        for f in range(storeys + 1):
            y = f * 6
            cut = deep - (f * 2 if f else 0)
            for v in range(w):
                rag = cut - (int(2.4 * abs(math.sin(v * 1.3 + f * 2 + z0))) if f else 0)
                for u in range(0, deep + 1):
                    x, z = at(u, v)
                    if u <= rag:
                        if f == storeys:
                            continue
                        k.set(x, y, z, BEAMX if v % 4 == 0 and f else {'spruce_planks': 5, 'oak_planks': 2} if u < rag or not f else 'dark_oak_planks')
            if f == storeys:
                break
            paper = papers[f % len(papers)]
            for h in range(1, 6):
                for v in range(w):
                    x, z = at(0, v)
                    post = v % 5 == 0 or v == w - 1 or h == 5
                    k.set(x, y + h, z, 'dark_oak_planks' if post else PLASTER)
                    x, z = at(1, v)
                    if 0 < v < w - 1:
                        k.set(x, y + h, z, 'air')
                for v in (0, w - 1):
                    for u in range(1, deep - f * 2 - (h % 3 if f else 0) + (1 if h < 3 else 0)):
                        x, z = at(u, v)
                        k.set(x, y + h, z, 'dark_oak_planks' if u % 5 == 0 or h == 5 else paper)
            # windows at the back with fire on their sills
            for v in range(3, w - 2, 5):
                x, z = at(0, v)
                for q in (0, 1):
                    k.set(x, y + 2, z + q, 'orange_stained_glass_pane').set(x, y + 3, z + q, 'orange_stained_glass_pane')
                k.set(x - s, y + 1, z, 'dark_oak_slab[type=top]').set(x - s, y + 1, z + 1, 'dark_oak_slab[type=top]').set(x - s, y + 2, z + (f + v) % 2, FLAME)
        # stairs along the back wall, one flight the other way than the last, so nobody hits their head
        for f in range(storeys):
            y = f * 6
            up = f % 2 == 0
            for i in range(6):
                v = 2 + i if up else w - 3 - i
                for u in (1, 2):
                    x, z = at(u, v)
                    k.air(x, y + 2 + i, z, x, y + 5 + i, z)
                    k.set(x, y + 1 + i, z, 'spruce_stairs[facing=%s]' % ('south' if up else 'north'))
                    if i:
                        k.set(x, y + i, z, 'spruce_stairs[facing=%s,half=top]' % ('north' if up else 'south'))
        # the roof: rafters and boards over the back half, the rest is sky
        y = storeys * 6
        mid = (w - 1) / 2
        for v in range(-1, w + 1):
            h = int(min(v + 1, w - v) * 1.0)
            for u in range(-2, 8 + (v % 3)):
                x, z = at(u, v)
                if 0 <= z < D and 0 <= x < W:
                    face = 'south' if v < mid else 'north'
                    k.set(x, y + h, z, 'dark_oak_stairs[facing=%s]' % face if abs(v - mid) > 0.6 else 'dark_oak_planks')
                    if u in (0,) and 0 <= v < w:
                        k.fill(x, y, z, x, y + h - 1, z, 'dark_oak_planks' if v % 4 == 0 else PLASTER)
        x, z = at(1, w // 2)
        for v in range(1, w - 1):
            for u in range(1, deep - storeys * 2 - 1):
                x, z = at(u, v)
                if not (1 <= u <= 2 and (2 <= v <= 7 if (storeys - 1) % 2 == 0 else w - 8 <= v <= w - 3)):
                    k.set(x, y, z, {'spruce_planks': 4, 'dark_oak_planks': 1})
        flames(k, [(at(u, w // 2)[0], y + int(min(w // 2 + 1, w - w // 2)) + 1, at(u, w // 2)[1]) for u in (0, 4, 7)])
        # what people had
        for f, ware in enumerate(wares):
            ware(lambda u, v: at(u, v), f * 6 + 1, w, s)
        for f in range(storeys):
            x, z = at(6, w // 2)
            k.set(x, f * 6 + 4, z, 'lantern[hanging=true]').set(x, f * 6 + 5, z, 'iron_chain[axis=y]')

    def put(at, y, items):
        for u, v, dy, what in items:
            x, z = at(u, v)
            if not k.empty(x, y + dy - 1, z):    # the upper floors end sooner, and what stood out there went with them
                k.set(x, y + dy, z, what)

    def out(s):
        return 'east' if s > 0 else 'west'

    def parlour(at, y, w, s):
        x, z = at(7, 5)
        for u in range(5, 10):
            for v in range(3, 9):
                put(at, y, [(u, v, 0, 'red_carpet' if u in (5, 9) or v in (3, 8) else 'orange_carpet')])
        put(at, y, [(7, 5, 0, 'spruce_slab[type=top]'), (7, 6, 0, 'spruce_slab[type=top]'), (7, 5, 1, 'candle[candles=3,lit=true]'), (7, 6, 1, 'flower_pot'), (6, 5, 0, 'spruce_stairs[facing=%s]' % BACK[out(s)]),
                    (8, 6, 0, 'spruce_stairs[facing=%s]' % out(s)), (4, w - 3, 0, 'bookshelf'), (4, w - 3, 1, 'bookshelf'), (5, w - 3, 0, 'bookshelf'), (10, w - 3, 0, 'barrel[facing=up]')])

    def bedroom(at, y, w, s):
        for u, colour in ((5, 'red'), (8, 'white')):
            x, z = at(u, w - 4)
            if not k.empty(x, y - 1, z) and not k.empty(x, y - 1, z + 1):
                k.bed(x, y, z, 'south', colour)
        put(at, y, [(4, 3, 0, 'dark_oak_planks'), (4, 3, 1, 'dark_oak_planks'), (4, 4, 0, 'dark_oak_planks'), (4, 4, 1, 'dark_oak_planks'), (6, 3, 0, 'lantern'), (6, w - 2, 0, 'barrel[facing=up]'), (8, 5, 0, 'blue_carpet'),
                    (8, 6, 0, 'blue_carpet'), (7, 5, 0, 'blue_carpet'), (7, 6, 0, 'blue_carpet')])

    def kitchen(at, y, w, s):
        put(at, y, [(4, w - 2, 0, FLAME), (5, w - 2, 0, 'bricks'), (6, w - 2, 0, FLAME), (4, w - 2, 1, 'bricks'), (5, w - 2, 1, 'bricks'), (6, w - 2, 1, 'bricks'),
                    (9, 6, 0, 'spruce_slab[type=top]'), (9, 7, 0, 'spruce_slab[type=top]'), (9, 8, 0, 'spruce_slab[type=top]'), (9, 7, 1, 'orange_carpet'), (10, 7, 0, 'spruce_stairs[facing=%s]' % out(s)),
                    (8, 7, 0, 'spruce_stairs[facing=%s]' % BACK[out(s)]), (4, 9, 0, 'water_cauldron[level=3]'), (12, 2, 0, 'barrel[facing=up]'), (11, 2, 0, 'barrel[facing=up]'), (11, 2, 1, 'lantern')])

    def weaver(at, y, w, s):
        put(at, y, [(6, 4, 0, 'loom[facing=%s]' % out(s)), (6, 6, 0, 'loom[facing=%s]' % out(s)), (6, 8, 0, 'loom[facing=%s]' % out(s)), (4, w - 2, 0, 'red_wool'), (4, w - 2, 1, 'yellow_wool'), (5, w - 2, 0, 'blue_wool'),
                    (6, w - 2, 0, 'white_wool'), (8, 5, 0, 'white_carpet'), (8, 7, 0, 'red_carpet'), (9, 3, 0, 'barrel[facing=up]')])

    def cooper(at, y, w, s):
        put(at, y, [(5, 4, 0, 'barrel[facing=up]'), (6, 4, 0, 'barrel[facing=up]'), (5, 4, 1, 'barrel[facing=up]'), (8, 9, 0, 'barrel[facing=up]'), (9, 9, 0, 'barrel[facing=up]'), (4, w - 3, 0, 'smithing_table'), (4, w - 4, 0, 'anvil[facing=north]'),
                    (11, 5, 0, 'barrel[facing=up]'), (7, w - 3, 0, 'lantern')])

    def school(at, y, w, s):
        put(at, y, [(4, 9, 0, 'lectern[facing=%s]' % out(s)), (4, 6, 1, 'black_concrete'), (4, 7, 1, 'black_concrete')])
        for u in (7, 9):
            for v in range(4, w - 3, 3):
                put(at, y, [(u, v, 0, 'spruce_slab[type=top]'), (u + 1, v, 0, 'spruce_stairs[facing=%s]' % out(s))])

    def attic(at, y, w, s):
        put(at, y, [(4, w - 4, 0, 'hay_block[axis=x]'), (5, w - 4, 0, 'hay_block[axis=x]'), (4, 9, 0, 'barrel[facing=up]'), (3, 9, 0, 'lantern')])
    west = [(6, 19, 3, ('red_terracotta', 'yellow_terracotta', 'light_blue_terracotta'), (cooper, parlour, bedroom)), (27, 18, 4, ('green_terracotta', 'white_terracotta', 'pink_terracotta', 'yellow_terracotta'), (kitchen, parlour, weaver, bedroom)),
            (47, 20, 3, ('cyan_terracotta', 'orange_terracotta', 'red_terracotta'), (school, kitchen, bedroom)), (69, 18, 4, ('yellow_terracotta', 'green_terracotta', 'light_blue_terracotta', 'pink_terracotta'), (cooper, weaver, parlour, bedroom))]
    east = [(6, 18, 4, ('orange_terracotta', 'light_blue_terracotta', 'red_terracotta', 'white_terracotta'), (weaver, kitchen, parlour, bedroom)), (26, 20, 3, ('pink_terracotta', 'yellow_terracotta', 'green_terracotta'), (cooper, school, bedroom)),
            (48, 18, 4, ('light_blue_terracotta', 'red_terracotta', 'yellow_terracotta', 'cyan_terracotta'), (kitchen, parlour, bedroom, weaver)), (68, 19, 3, ('white_terracotta', 'orange_terracotta', 'green_terracotta'), (parlour, kitchen, bedroom))]
    for row, s in ((west, 1), (east, -1)):
        for z0, w, storeys, papers, wares in row:
            house(z0, w, storeys, s, papers, wares)

    # -- the front at the north end, held up from behind and by the ropes that were to bring it down
    zf = 8
    for f, (half, high) in enumerate(((11, 9), (12, 7), (13, 7))):
        y = 1 + (0, 9, 16)[f]
        z = zf + (0, 1, 2)[f]
        for x in range(cx - half, cx + half + 1):
            for q in range(high):
                post = (x - cx) % 6 == 0 or abs(x - cx) == half or q in (0, high - 1)
                k.set(x, y + q, z, 'dark_oak_planks' if post else PLASTER)
            k.set(x, y + high - 1, z + 1, 'dark_oak_slab[type=top]')
        if f:
            for x in range(cx - half + 3, cx + half - 1, 6):
                for w in (0, 1, 2):
                    k.fill(x + w - 1, y + 2, z, x + w - 1, y + 4, z, 'orange_stained_glass_pane')
                k.set(x - 1, y + 1, z + 1, 'dark_oak_slab[type=top]').set(x, y + 1, z + 1, 'dark_oak_slab[type=top]').set(x + 1, y + 1, z + 1, 'dark_oak_slab[type=top]').set(x, y + 2, z + 1, FLAME)
        else:
            for x in (cx - 8, cx + 8):
                for w in (-1, 0, 1):
                    k.fill(x + w, 3, z, x + w, 6, z, 'orange_stained_glass_pane')
    for i in range(14):
        for x in range(cx - 13 + i, cx + 14 - i):
            k.set(x, 24 + i, zf + 2, 'dark_oak_planks' if x in (cx - 13 + i, cx + 13 - i, cx) or i % 5 == 4 else PLASTER)
        for x, f in ((cx - 14 + i, 'east'), (cx + 14 - i, 'west')):
            k.set(x, 24 + i, zf + 2, 'dark_oak_stairs[facing=%s]' % f).set(x, 24 + i, zf + 3, 'dark_oak_stairs[facing=%s]' % f)
    k.fill(cx - 1, 28, zf + 2, cx + 1, 30, zf + 2, 'orange_stained_glass_pane').set(cx, 38, zf + 2, 'dark_oak_planks').set(cx, 39, zf + 2, FLAME)
    # its door. There is a way down behind it and no house
    k.air(cx - 3, 1, zf - 1, cx + 3, 7, zf + 1).fill(cx - 4, 1, zf, cx - 4, 8, zf + 1, 'stone_bricks').fill(cx + 4, 1, zf, cx + 4, 8, zf + 1, 'stone_bricks').fill(cx - 4, 8, zf, cx + 4, 8, zf + 1, 'polished_andesite')
    for x in (cx - 9, cx + 9):
        k.line((x, 1, 1), (x, 20, zf + 1), 'stripped_spruce_wood[axis=y]')
        k.line((x + (2 if x < cx else -2), 1, 2), (x + (2 if x < cx else -2), 12, zf), 'stripped_spruce_wood[axis=y]')
        k.fill(x - 1, 0, 0, x + 1, 1, 2, 'cobblestone')
    # the hooks: poles as long as a street is wide with an iron claw in the gable, and their ropes laid out for forty hands
    for x, gx in ((cx - 15, cx - 8), (cx + 15, cx + 8)):
        limb(k, [(x, 1, 34), (gx, 29, zf + 3)], 0.7, 0.6, 'stripped_oak_wood[axis=y]')
        k.set(gx, 30, zf + 3, 'iron_block').set(gx, 31, zf + 3, 'iron_block').set(gx, 31, zf + 2, 'iron_block').set(gx, 30, zf + 1, 'iron_block').set(gx, 31, zf + 1, 'iron_block')
    for s in (-1, 1):
        for z in range(35, 74):
            x = cx + s * (17 + round(1.4 * math.sin(z * 0.3)))
            if k.b.empty(x, 1, z) and k.get(x, 0, z):
                k.set(x, 1, z, 'white_carpet')
    # at the south end what they pulled down, sorted: beams on one side, stones on the other, and the cart with the long tools
    for i in range(16):
        x, y = 26 + (i % 6) * 2, 1 + i // 6
        k.fill(x, y, 82, x, y, 91, BEAMZ).fill(x + 1, y, 82, x + 1, y, 91, BEAMZ if i % 2 else 'air')
    k.rubble(66, 86, 7, STONE, y=1, h=4).soft(67, 1, 84, 'cobblestone').soft(68, 1, 87, 'cobblestone')
    cart(k, 58, 1, 80, 'west', load=('barrel[facing=up]', 'barrel[facing=up]'))
    for x in (cx - 12, cx + 12):
        for z in (16, 40, 64, 84):
            k.lamp(x, 1, z, h=5, post='dark_oak_fence', foot='cobblestone_wall')
    for x in range(40, 58, 2):
        k.set(x, 1, 90, 'water_cauldron[level=3]')
    k.loot(*at_chest(1, 27, 18, 4), 'east'), k.loot(*at_chest(-1, 48, 18, 4), 'west', kind='barrel')
    b.note(cx + 6, 1, 14, 'The Firebreak', 'It is the gap that people make. It walks along a row and the row comes down behind it, and the fire has nothing left to eat.',
           'It does not want you. It wants the fire out, and the fire is all there is. Hit it when it stops to pull.', facing='south')
    b.note(cx - 6, 1, 78, 'Orders for the Lane', 'Every house between the church and the river to come down by dark. Owners may stand and watch. Nobody is to ask which side of the gap their own bed is on.',
           'We got as far as the last front. It would not fall. There is a draught under its door.', facing='north')
    k.lair((cx, 1, 46), (cx, 1, 4))
    return finish(k)


def at_chest(s, z0, w, storeys):
    """The best corner of a cut house: its top floor, at the far side of the bed."""
    back = 6 if s > 0 else 97 - 7
    return back + s * 4, (storeys - 1) * 6 + 1, z0 + 3


# the barge


def boat(c):
    W, H, D = 40, 27, 13
    b = c.build('jetty_boat', (W, H, D), 'a river barge with a whole house on her deck and none of its walls: beds over the parlour, the parlour over the kitchen, the front door in its frame and a stair '
                'that ends at a wardrobe')
    k = Potter(b)
    mid = (D - 1) / 2
    for x in range(W):
        reach = 6.4 * min(1.0, ((x + 1) / 7.0) ** 0.5, ((W - x) / 9.0) ** 0.5)
        up = 1 if x > W - 7 or x < 4 else 0
        for y, scale in ((0, 0.5), (1, 0.78), (2, 0.93), (3, 1.0)):
            for z in range(D):
                d = abs(z - mid)
                if d <= reach * scale:
                    k.set(x, y, z, 'spruce_planks' if y == 3 and d <= reach - 1 else {'dark_oak_planks': 5, 'spruce_planks': 1} if y else 'dark_oak_planks')
        for z in range(D):
            d = abs(z - mid)
            if reach - 1.0 < d <= reach:
                k.set(x, 4, z, 'dark_oak_planks' if up or x % 5 == 0 else 'dark_oak_slab[type=bottom]')
                if up and (x > W - 5 or x < 2):
                    k.set(x, 5, z, 'dark_oak_slab[type=bottom]')
    # ladders over both sides, so somebody who swam out gets on board
    for z, f in ((0, 'north'), (D - 1, 'south')):
        k.fill(14, 0, z, 14, 3, z, 'ladder[facing=%s]' % f).set(14, 4, z, 'air')
        for y in range(0, 4):
            k.soft(14, y, 1 if z == 0 else D - 2, 'dark_oak_planks')
        k.set(14, 4, 1 if z == 0 else D - 2, 'air')
    # three floors of a house on posts
    for f, (x0, x1) in enumerate(((11, 29), (12, 28), (13, 27))):
        y = 4 + f * 5
        if f:
            k.fill(x0, y - 1, 2, x1, y - 1, D - 3, BOARD)
            for x in (x0, x1):
                k.fill(x, y - 1, 2, x, y - 1, D - 3, BEAMZ)
        for x in (x0, x1):
            for z in (2, D - 3):
                k.fill(x, y, z, x, y + 3, z, POST)
        if f:
            for x in range(x0 + 1, x1):
                k.soft(x, y, 2, 'dark_oak_fence').soft(x, y, D - 3, 'dark_oak_fence')
    k.fill(13, 18, 2, 27, 18, D - 3, 'air')
    # stairs: the first two flights go up, the third to a wardrobe
    for i in range(4):
        k.fill(15 + i, 4 + i + 1, 9, 15 + i, 8 + i, 9, 'air').set(15 + i, 4 + i, 9, 'spruce_stairs[facing=east]')
        k.set(15 + i, 8 if i > 0 else 8, 9, 'air')
        k.fill(24 - i, 9 + i + 1, 4, 24 - i, 13 + i, 4, 'air').set(24 - i, 9 + i, 4, 'spruce_stairs[facing=west]')
        k.set(24 - i, 13, 4, 'air')
        k.set(17 + i, 14 + i, 9, 'spruce_stairs[facing=east]')
        if i:
            k.set(17 + i, 13 + i, 9, 'spruce_planks')
    k.fill(21, 17, 9, 22, 17, 9, 'spruce_planks').fill(22, 18, 8, 22, 20, 9, 'dark_oak_planks').set(21, 18, 9, 'air')
    k.door(22, 18, 9, 'west', 'dark_oak_door')
    # the kitchen on the deck
    k.set(27, 4, 4, FLAME).set(27, 5, 4, 'brick_slab[type=top]').set(27, 4, 5, 'bricks').set(27, 5, 5, 'water_cauldron[level=3]').fill(28, 4, 4, 28, 6, 5, 'bricks').fill(28, 7, 4, 28, 25, 4, 'bricks').set(28, 26, 4, FLAME)
    k.fill(21, 4, 6, 24, 4, 6, 'spruce_slab[type=top]').set(22, 5, 6, 'orange_carpet').set(24, 5, 6, 'candle[candles=3,lit=true]').set(21, 5, 6, 'flower_pot')
    for x in (21, 23):
        k.chair(x, 4, 5, 'north').chair(x, 4, 7, 'south')
    k.set(26, 4, 9, 'water_cauldron[level=3]').set(27, 4, 9, 'barrel[facing=up]').set(19, 4, 3, 'barrel[facing=up]').set(18, 4, 3, 'barrel[facing=up]').set(18, 5, 3, 'lantern')
    # the parlour
    for x in range(17, 24):
        for z in range(5, 9):
            k.set(x, 9, z, 'red_carpet' if x in (17, 23) or z in (5, 8) else 'orange_carpet')
    k.set(20, 9, 6, 'spruce_slab[type=top]').set(20, 9, 7, 'spruce_slab[type=top]').set(20, 10, 6, 'candle[candles=2,lit=true]').chair(19, 9, 6, 'west').chair(21, 9, 7, 'east')
    k.fill(26, 9, 8, 26, 10, 9, 'bookshelf').set(14, 9, 8, 'jukebox').set(13, 9, 3, 'lantern')
    k.loot(25, 9, 9, 'north')
    # beds on top of everything, curtains and all
    for x in (15, 24):
        k.bed(x, 14, 6, 'south', 'red' if x == 15 else 'white')
    k.bed(26, 14, 6, 'south', 'blue')
    k.set(25, 14, 7, 'barrel[facing=up]').set(25, 15, 7, 'lantern').rug(18, 5, 22, 7, 14, 'blue', 'light_blue')
    # the front door in its frame, with its step, and what else would not go in anywhere
    k.fill(7, 4, 5, 7, 7, 5, 'white_terracotta').fill(7, 4, 7, 7, 7, 7, 'white_terracotta').fill(7, 7, 5, 7, 7, 7, 'dark_oak_planks').door(7, 4, 6, 'west', 'dark_oak_door').set(6, 4, 6, 'polished_andesite').set(7, 8, 6, 'lantern')
    k.fill(32, 4, 5, 32, 13, 7, 'air').fill(33, 4, 6, 33, 16, 6, POST).fill(33, 15, 3, 33, 15, 9, BEAMZ)
    for y in range(9, 15):
        k.fill(33, y, 3, 33, y, 5, 'light_gray_wool').fill(33, y, 7, 33, y, 9, 'light_gray_wool')
    k.set(33, 17, 6, FLAME)
    k.set(35, 4, 5, 'barrel[facing=up]').set(35, 4, 7, 'hay_block[axis=x]').set(34, 4, 8, 'barrel[facing=up]').set(36, 5, 6, 'lantern').set(36, 4, 6, 'barrel[facing=up]')
    k.set(3, 4, 6, 'barrel[facing=up]').set(3, 5, 6, 'lantern').set(9, 4, 3, 'loom[facing=west]').set(9, 4, 9, 'cartography_table')
    return finish(k)


def draw(c):
    boat(c)
    hay_barn(c)
    pump_house(c)
    windmill(c)
    firebreak(c)
