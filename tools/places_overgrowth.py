"""The places of the Overgrowth, copy B6. Every plant was counted twice on the way through, so trees stand on trees, forests stand in forests and whatever people built is in the way.

  overgrowth_seed_store     a barn an oak came up through. The two halves lean away from the trunk and the roof is still on, up in the crown
  overgrowth_cutters_camp   the camp in the tree they felled last, with their saw stuck in it and a wood growing along its back
  overgrowth_glasshouse     a palm house with a palm house in it, and so on down to a glass with a seedling in it
  overgrowth_double_grove   two oaks the size of hills that turned round each other over the clearing until they were one
  overgrowth_mower          the mowing machine three offices doubled, at the end of its only strip, with a hedge holding its front wheels
"""

import math

from craft import BACK, DIRS, RIGHT
from joinery import cart, laid, umbrella, winding
from places_drysea import hammock, spline
from places_twin import flip
from places_hangingsea import cells, shell
from places_kilnworld import Potter, finish

BARK = {'cc:twicebark': 7, 'dark_oak_wood[axis=y]': 1, 'spruce_wood[axis=y]': 2}
SOIL = {'grass_block': 5, 'moss_block': 4, 'cc:seedloam': 2, 'coarse_dirt': 1}
DARK = 'dark_oak_leaves[persistent=true]'
GREEN = 'oak_leaves[persistent=true]'
PALE = 'azalea_leaves[persistent=true]'
BLOOM = 'flowering_azalea_leaves[persistent=true]'
BERRIES = 'cave_vines_plant[berries=true]'
WILD = {'short_grass': 6, 'fern': 5, 'moss_carpet': 3, 'azalea': 1, 'flowering_azalea': 1, 'blue_orchid': 1, 'poppy': 1, 'oxeye_daisy': 1}
SEED = {'cc:seedloam': 6, 'yellow_terracotta': 1, 'hay_block[axis=y]': 1, 'brown_concrete_powder': 1}


class Grove(Potter):
    """The mason's kit with trees that are worth looking at."""

    def __init__(self, build, grain=(2.7, 1.7)):
        super().__init__(build, grain)
        self.free = set()

    def reserve(self, x0, y0, z0, x1, y1, z1):
        """Room no leaf may grow into."""
        self.free |= {(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1)}
        return self

    def trunk(self, cx, cz, y0, y1, r0, r1, fins=6, flare=4.0, high=8, turn=0.0, lean=(0, 0), block=None, twist=0.03):
        """A trunk that stands on fins and goes thinner upwards."""
        block, reach = block or BARK, int(r0 + flare + abs(lean[0]) + abs(lean[1])) + 2
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            r, foot = r0 + (r1 - r0) * t, max(0.0, 1 - (y - y0) / high) ** 2
            ox, oz = cx + lean[0] * t ** 1.6, cz + lean[1] * t ** 1.6
            for x in range(int(cx - reach), int(cx + reach) + 1):
                for z in range(int(cz - reach), int(cz + reach) + 1):
                    a, d = math.atan2(z - oz, x - ox), math.hypot(x - ox, z - oz)
                    if d <= r * (1 + 0.07 * math.cos(5 * a + y * twist * math.tau)) + foot * flare * (0.15 + 0.85 * (0.5 + 0.5 * math.cos(fins * (a - turn))) ** 3):
                        self.set(x, y, z, block)
        return self

    def limb(self, marks, r0, r1, block=None, soft=False):
        """A bough or a root through marks, r0 thick at its start and r1 at its end."""
        line = spline(marks, max(6, int(max(math.dist(a, b) for a, b in zip(marks, marks[1:])) * 1.6)))
        put, block = self.soft if soft else self.set, block or BARK
        for i, (x, y, z) in enumerate(line):
            r = r0 + (r1 - r0) * i / (len(line) - 1)
            n = int(r + 1)
            for a in range(round(x) - n, round(x) + n + 1):
                for b in range(round(y) - n, round(y) + n + 1):
                    for d in range(round(z) - n, round(z) + n + 1):
                        if b >= 0 and (a - x) ** 2 + (b - y) ** 2 + (d - z) ** 2 <= max(0.5, r) ** 2:
                            put(a, b, d, block)
        return line

    def roots(self, cx, cz, r, n, reach, thick=1.4, turn=0.0, keep=None, y=1.2):
        """Roots that run out over the ground and go under."""
        for i in range(n):
            a = math.tau * (i / n) + turn
            if keep and not keep(a):
                continue
            far, bend = reach * self.rng.uniform(0.75, 1.1), self.rng.uniform(-0.35, 0.35)
            at = lambda s, h: (cx + math.cos(a + bend * s) * (r + (far - r) * s), h, cz + math.sin(a + bend * s) * (r + (far - r) * s))  # noqa: E731
            self.limb([at(0, y + 0.6), at(0.35, y), at(0.7, y - 0.4), at(1, -0.4)], thick, 0.5)
        return self

    def crown(self, clumps, squash=0.74, rough=0.3, kinds=None):
        """Leaves in clumps (x, y, z, r), dark underneath and pale on top, only where nothing stands yet. kinds names the leaves for the underside, the middle and the top."""
        low, mid, high = kinds or (DARK, {GREEN: 5, DARK: 2, PALE: 1}, {PALE: 5, BLOOM: 1, GREEN: 3})
        salt = self.salt % 97
        for cx, cy, cz, r in clumps:
            n = int(r * (1 + rough)) + 1
            for x in range(round(cx) - n, round(cx) + n + 1):
                for z in range(round(cz) - n, round(cz) + n + 1):
                    for y in range(round(cy) - n, round(cy) + n + 1):
                        dx, dy, dz = x - cx, (y - cy) / squash, z - cz
                        bump = math.sin(x * 0.9 + salt) * math.sin(z * 0.83 + cy) + math.sin(y * 1.1 + x * 0.31) * math.sin(z * 0.57 + salt)
                        if math.sqrt(dx * dx + dy * dy + dz * dz) > r * (1 + rough * 0.5 * bump) or (x, y, z) in self.free or y < 1 or not self.empty(x, y, z):
                            continue
                        t = (y - cy) / (r * squash) + 0.25 * math.sin(x * 1.7 + z * 2.3)
                        self.set(x, y, z, low if t < -0.15 else high if t > 0.62 else mid)
        return self

    def strings(self, share=0.05, long=6, box=None, floor=3, kinds=('vine', 'root', 'leaf')):
        """What hangs from the undersides of leaves and boughs: berries that shine, hanging roots, trails of leaves."""
        hosts = []
        for (x, y, z), role in self.b.grid.items():
            if y > floor and (box is None or box[0] <= x <= box[3] and box[1] <= y <= box[4] and box[2] <= z <= box[5]):
                name = self.get(x, y, z) or ''
                if (name.endswith('_leaves') or name in ('twicebark', 'spruce_wood', 'dark_oak_wood')) and self.empty(x, y - 1, z) and self.empty(x, y - 2, z) and (x, y - 1, z) not in self.free:
                    hosts.append((x, y, z, name))
        for x, y, z, name in sorted(hosts):
            if self.rng.random() >= share:
                continue
            kind, n = self.rng.choice(kinds), self.rng.randint(2, long)
            if kind == 'root':
                self.set(x, y - 1, z, 'hanging_roots')
                continue
            run = 0
            while run < n and self.empty(x, y - 2 - run, z) and (x, y - 1 - run, z) not in self.free and y - 2 - run > floor:
                run += 1
            for i in range(1, run + 1):
                self.set(x, y - i, z, GREEN if kind == 'leaf' else BERRIES if i < run else 'cave_vines[berries=true,age=25]')
        return self

    def wild(self, share=0.2, box=None, things=None):
        """Undergrowth on whatever earth lies open."""
        w, _, d = self.b.size
        x0, z0, x1, z1 = box or (0, 0, w - 1, d - 1)
        return self.scatter(x0, z0, x1, z1, 1, things or WILD, share, ('grass_block', 'moss_block', 'rooted_dirt', 'podzol'))


# the burst seed store

FRAME = 'stripped_dark_oak_log'
PLASTER = {'smooth_sandstone': 3, 'birch_planks': 1, 'mushroom_stem': 2}
STONE = {'cobblestone': 3, 'mossy_cobblestone': 3, 'stone_bricks': 1, 'mossy_stone_bricks': 1}
BOARDS = {'spruce_planks': 5, 'oak_planks': 1}


def seed_store(c):
    k = Grove(c.build('overgrowth_seed_store', (58, 54, 48), 'the seed store that burst: every sack was counted twice coming through, and an oak grew out of the oak seed, pushed the two halves of the barn apart and took the roof up with it. '
                      'The storekeeper went up after his roof and went on counting'))
    store_roof(k)
    roof = dict(k.b.grid)
    k.b.grid.clear()
    store_shell(k)
    for (x, y, z), role in roof.items():
        k.b.grid[x, y + tilt(x), z] = role
        if tilt(x) > tilt(x - 1) and 'brick' in k.b.palette[role] and (x, y - 1, z) not in roof:
            k.set(x, y + tilt(x) - 1, z, 'spruce_planks')
    k.trunk(29, 24, 0, 32, 4.2, 2.8, fins=6, flare=5.0, high=9, turn=0.5)
    k.roots(29, 24, 6, 8, 17, thick=1.5, turn=0.3, keep=lambda a: abs(math.sin(a)) > 0.45)
    # The boughs, then the way up round the trunk.
    ends = []
    for a, y, far, up, r in ((0.35, 20, 16, 5, 1.7), (1.25, 21, 12, 3, 1.6), (2.15, 20, 13, 4, 1.7), (3.05, 21, 17, 4, 1.8), (4.0, 22, 13, 7, 1.6), (4.9, 22, 13, 8, 1.6), (5.6, 21, 15, 7, 1.7)):
        at = lambda s, h: (29 + math.cos(a) * s, y + h, 24 + math.sin(a) * s)  # noqa: B023,E731
        k.limb([at(1.5, -1), at(far * 0.45, up * 0.25), at(far * 0.8, up * 0.7), at(far, up)], r, 0.7)
        ends.append((at(far, up), a))
    k.limb([(30, 30, 22), (27, 36, 19), (24, 42, 19), (23, 46, 20)], 1.6, 0.8)
    k.limb([(17, 12, 24), (21, 12, 24), (25, 13, 24)], 1.1, 1.8)
    k.fill(15, 12, 23, 24, 12, 25, BOARDS).air(15, 13, 23, 24, 16, 25)
    winding(k, 29, 24, 4.5, 6.4, 13, 28, 'spruce_slab', per=20, turn=0.5, rail='spruce_fence', clear=3)
    for a in range(0, 360, 3):
        for r in (4, 5, 6, 7):
            for y in range(13, 32):
                k.free.add((round(29 + r * math.cos(math.radians(a))), y, round(24 + r * math.sin(math.radians(a)))))
    store_deck(k)
    k.reserve(12, 32, 16, 45, 45, 31).reserve(24, 32, 30, 34, 42, 40).reserve(9, 32, 20, 13, 42, 27).reserve(44, 34, 20, 50, 46, 27)
    clumps = [(x + math.cos(a) * 1.5, y + 0.5, z + math.sin(a) * 1.5, 5.4 + 0.8 * math.sin(a * 5)) for (x, y, z), a in ends]
    clumps += [(29 + math.cos(a) * 10.5, 25 + math.sin(a * 3), 24 + math.sin(a) * 9.5, 4.4) for a in (0.0, 0.85, 2.65, 3.5, 1.75)]
    clumps += [(29 + math.cos(a) * 10.5, 29, 24 + math.sin(a) * 10.5, 5.0) for a in (4.45, 5.25)]
    clumps += [(16, 33, 14, 4.8), (43, 36, 14, 5.0), (23, 48, 20, 5.0), (19, 45, 17, 3.4), (28, 46, 17, 3.6), (30, 35, 12, 4.4)]
    k.crown(clumps)
    k.age({'brick_stairs': ('mud_brick_stairs', 0.16), 'spruce_planks': ('mossy_cobblestone', 0.0)})
    store_west(k)
    store_east(k)
    store_attic(k)
    store_yard(k)
    k.strings(0.05, 7, (4, 17, 2, 55, 40, 46), floor=17)
    return finish(k)


def tilt(x):
    return round((x - 28.5) * 0.12)


def store_roof(k):
    """The roof as it was on the barn. It went up in one piece."""
    x0, z0, x1, z1, y = 14, 16, 43, 31, 33
    k.fill(x0, y, z0, x1, y, z1, BOARDS)
    for x in range(x0, x1 + 1, 4):
        k.fill(x, y - 1, z0 - 1, x, y - 1, z1 + 1, FRAME + '[axis=z]')
    for z in (z0, z1):
        k.fill(x0, y, z, x1, y, z, FRAME + '[axis=x]')
    top = k.gable(x0, z0, x1, z1, y + 1, 'brick_stairs', PLASTER, 'x', over=2, ridge='bricks', trim='brick_stairs')
    for x in (x0, x1):
        k.fill(x, y + 1, 23, x, top - 1, 23, FRAME + '[axis=y]').fill(x, y + 4, z0 + 4, x, y + 4, z1 - 4, FRAME + '[axis=z]')
        k.fill(x, y + 1, 22, x, y + 3, 25, 'glass_pane').fill(x, y + 1, 21, x, y + 3, 21, FRAME + '[axis=y]').fill(x, y + 1, 26, x, y + 3, 26, FRAME + '[axis=y]')
    # Rafters show inside.
    for x in range(x0 + 4, x1, 5):
        k.fill(x, y + 5, 22, x, y + 5, 25, FRAME + '[axis=z]')
    # The dormer on the south side, with a door that used to have a floor in front of it.
    k.fill(26, y + 1, 27, 32, y + 5, 31, 'air')
    k.fill(26, y + 1, 28, 26, y + 4, 31, PLASTER).fill(32, y + 1, 28, 32, y + 4, 31, PLASTER).fill(26, y + 1, 31, 32, y + 4, 31, PLASTER)
    for x in (26, 32):
        k.fill(x, y + 1, 31, x, y + 4, 31, FRAME + '[axis=y]')
    k.gable(26, 27, 32, 31, y + 5, 'brick_stairs', PLASTER, 'z', over=1, ridge='bricks')
    k.air(27, y + 1, 26, 31, y + 4, 30)
    k.fill(29, y + 1, 31, 30, y + 3, 31, 'air').door(29, y + 1, 31, 'south', 'spruce_door').set(30, y + 1, 31, PLASTER).set(30, y + 2, 31, 'glass_pane').set(29, y + 3, 31, 'glass_pane').set(30, y + 3, 31, 'glass_pane').set(28, y + 2, 31, 'glass_pane').set(28, y + 3, 31, 'glass_pane')
    k.set(29, top + 1, 23, 'brick_wall').set(29, top + 2, 23, 'lightning_rod')
    return k


def store_deck(k):
    """The first place he stopped to count from, where the boughs part, and the ladder on up into the roof."""
    for x in range(19, 40):
        for z in range(14, 35):
            d, a = math.hypot(x - 29, z - 24), math.atan2(z - 24, x - 29) % math.tau
            if 2.5 <= d <= 8.4 and 1.88 < a < 4.1 and k.get(x, 28, z) != 'twicebark':
                k.set(x, 28, z, BOARDS).air(x, 29, z, x, 31, z)
                if d > 7.5 or a > 3.95:
                    k.set(x, 29, z, 'spruce_fence')
    k.reserve(19, 28, 15, 34, 32, 33)
    for y in range(29, 34):
        k.set(28, y, 28, 'ladder[facing=south]').set(28, y, 27, 'spruce_log[axis=y]')
    k.set(28, 28, 27, 'spruce_log[axis=y]')
    k.fill(23, 29, 27, 24, 29, 27, 'spruce_planks').set(23, 30, 27, 'candle[candles=2,lit=true]').set(24, 30, 27, 'decorated_pot').set(22, 29, 23, 'barrel[facing=up]').set(22, 30, 23, 'lantern')
    k.note(23, 29, 25, 'Tree Count', 'From here I make it one tree.', 'I have gone round it. From the other side it is one tree again.\n\nThat is how it does it.', facing='east')
    # The balcony is new.
    k.air(27, 34, 32, 32, 37, 34)
    k.fill(27, 33, 32, 32, 33, 34, BOARDS).fill(27, 34, 34, 32, 34, 34, 'spruce_fence').fill(27, 34, 32, 27, 34, 33, 'spruce_fence').fill(32, 34, 32, 32, 34, 33, 'spruce_fence').set(27, 35, 34, 'lantern').set(32, 35, 34, 'lantern')
    k.fill(28, 32, 32, 28, 32, 33, FRAME + '[axis=z]').fill(31, 32, 32, 31, 32, 33, FRAME + '[axis=z]')
    return k


SACKS = ('brown_wool', 'white_wool', 'light_gray_wool', 'hay_block[axis=y]')


def sacks(k, x0, z0, x1, z1, y, high=2):
    """Sacks in piles, every pile twice."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            n = (x // 2 * 7 + z * 5) % (high + 1)
            for i in range(n):
                k.set(x, y + i, z, SACKS[(x // 2 + z * 3 + i) % 4])
    return k


def store_west(k):
    """The half with the counting house in it."""
    k.door(9, 1, 20, 'west', 'spruce_door', double=True)
    k.flight(10, 1, 28, 'north', 6, 2, 'spruce_stairs')
    k.flight(10, 7, 18, 'east', 6, 2, 'spruce_stairs')
    k.fill(12, 7, 23, 12, 7, 29, 'spruce_fence').fill(9, 13, 20, 15, 13, 20, 'spruce_fence')
    # Where the book was kept, between two scales that agree.
    k.fill(15, 1, 22, 15, 1, 28, {'spruce_planks': 3, 'dark_oak_planks': 1})
    k.set(15, 2, 22, 'heavy_weighted_pressure_plate').set(15, 2, 26, 'heavy_weighted_pressure_plate').set(15, 2, 28, 'lantern').chair(13, 1, 24, 'east', 'spruce_stairs')
    k.note(15, 2, 24, 'Stock Book', 'Wheat, forty sacks.\nBarley, forty sacks.\nOak, twelve jars.\n\nChecked. Fenn.', 'Recount.\n\nWheat, eighty sacks.\nBarley, eighty sacks.\nOak, twenty four jars.\n\nNobody has been in.',
           'Recount.\n\nI have stopped counting the oak.\n\nIt is not in the jars now.', facing='east')
    sacks(k, 14, 18, 21, 19, 1, 3)
    sacks(k, 18, 28, 21, 29, 1, 2)
    k.set(13, 5, 20, 'lantern[hanging=true]').set(18, 5, 25, 'lantern[hanging=true]')
    # The seed library over it.
    for x in range(14, 21):
        for y in (7, 8, 9):
            k.soft(x, y, 29, 'barrel[facing=north]' if (x * 3 + y) % 7 == 0 else 'note_block')
        if x % 4 < 2:
            k.soft(x, 10, 29, 'decorated_pot[facing=north]')
    for z in range(21, 28):
        for y in (7, 8, 9):
            k.set(9, y, z, 'barrel[facing=east]' if (z * 3 + y) % 5 == 0 else 'note_block')
        if z % 4 < 2:
            k.set(9, 10, z, 'decorated_pot[facing=east]')
    k.table(15, 7, 23, 4, 2, 'spruce', ('decorated_pot', 'candle[candles=2,lit=true]', 'decorated_pot'), 'spruce_stairs')
    k.set(17, 11, 24, 'lantern[hanging=true]').set(12, 11, 20, 'lantern[hanging=true]')
    # The loading floor, with the hoist over the door and two loads on it.
    k.fill(8, 13, 24, 8, 17, 24, 'stripped_spruce_log[axis=y]').fill(2, 18, 24, 10, 18, 24, 'stripped_spruce_log[axis=x]').set(7, 17, 24, 'spruce_stairs[facing=east,half=top]')
    k.wheel(9, 16, 22, 2, 'x', 'spruce_planks', 'spruce_fence', 'dark_oak_log[axis=x]')
    k.fill(3, 9, 24, 3, 17, 24, 'iron_chain[axis=y]').fill(3, 7, 24, 4, 8, 25, 'brown_wool').fill(2, 7, 24, 2, 8, 25, 'white_wool')
    k.air(6, 13, 22, 6, 16, 26).set(6, 13, 22, FRAME + '[axis=y]').set(6, 13, 26, FRAME + '[axis=y]')
    k.bed(9, 13, 27, 'west', 'green').set(10, 13, 28, 'spruce_slab[type=top]').set(10, 14, 28, 'lantern').crates(14, 13, 28, 4, spread=1)
    return k


def store_east(k):
    """The half the sacks were in. They went out through the end wall."""
    hole = lambda x, y, z: math.hypot((y - 5) / 4.6, (z - 24) / 4.4) + 0.12 * math.sin(y * 2.1 + z * 1.7) < 1  # noqa: E731
    for x in (47, 48, 49, 50):
        for y in range(1, 12):
            for z in range(17, 32):
                if hole(x, y, z) and (y != 6 or x > 46):
                    k.set(x, y, z, 'air')
    for x in range(40, 58):
        for z in range(15, 34):
            d = math.hypot((x - 49.5) / 8.2, (z - 24) / 7.4)
            h = 6.6 * (1 - d) + 0.5 * math.sin(x * 1.3) * math.sin(z * 1.1)
            for y in range(1, min(6, round(h)) + 1):
                if k.empty(x, y, z):
                    k.set(x, y, z, SEED)
    for x, z in ((53, 19), (54, 20), (52, 30), (53, 29), (44, 19), (45, 19)):
        k.set(x, 1, z, 'brown_wool').set(x, 2, z, 'light_gray_wool' if x % 2 else 'white_wool')
    for x in range(37, 41):
        k.set(x, 1, 29, 'spruce_planks').set(x, 2, 29, 'decorated_pot[facing=north]').set(x, 3, 29, 'spruce_slab[type=top]').set(x, 4, 29, 'decorated_pot[facing=north]')
    k.loot(47, 1, 18, 'west', kind='barrel')
    k.set(41, 5, 20, 'lantern[hanging=true]')
    # The sorting floor: a drum with a riddle under it, and a ladder on up.
    k.wheel(42, 9, 20, 2, 'x', 'stripped_spruce_log[axis=x]', 'spruce_trapdoor[facing=north,half=bottom,open=false]', 'dark_oak_log[axis=x]', thick=2)
    k.set(41, 7, 18, 'spruce_fence').set(41, 8, 18, 'spruce_fence').set(44, 7, 20, 'spruce_fence').set(44, 8, 20, 'spruce_fence').set(44, 9, 20, 'spruce_fence')
    k.fill(42, 7, 22, 43, 7, 22, 'composter').set(40, 7, 23, 'composter').set(45, 11, 25, 'lantern[hanging=true]')
    k.ladder(41, 29, 7, 12, 'north')
    k.loot(38, 7, 18, 'south').set(39, 7, 18, 'hay_block[axis=x]').set(38, 7, 28, 'brown_wool').set(39, 7, 28, 'brown_wool').set(39, 8, 28, 'white_wool')
    k.note(46, 7, 27, 'Delivery Slip', 'One of everything, please.', 'You have sent two of everything. I am not paying for the second one.', 'Four.', facing='west')
    k.set(46, 6, 27, 'hay_block[axis=y]')
    # Up there two of the oaks came up through the boards, side by side and the same to the leaf.
    for x, z in ((43, 21), (48, 21)):
        k.set(x, 12, z, 'rooted_dirt').set(x + 1, 12, z, 'moss_block').set(x, 12, z + 1, 'moss_block')
        k.fill(x, 13, z, x, 17, z, 'oak_log[axis=y]').line((x, 16, z), (x + 2, 18, z + 1), 'oak_log[axis=y]')
        k.crown([(x, 19, z, 2.9), (x + 2, 18.6, z + 1, 1.8)])
    return k


def store_attic(k):
    """He lives here now. He has a door, a stove and the last of the oak."""
    f = lambda x: 34 + tilt(x)  # noqa: E731
    k.air(28, 34, 28, 28, 35, 28)
    k.bed(16, f(16), 21, 'west', 'green').set(16, f(16), 23, 'spruce_slab[type=top]').set(16, f(16) + 1, 23, 'candle[candles=3,lit=true]')
    k.rug(18, 21, 22, 26, f(20), 'green', 'brown')
    k.stove(20, f(20), 19, 'south', 9, 'smoker').set(21, f(21), 19, 'barrel[facing=up]').set(21, f(21) + 1, 19, 'decorated_pot')
    k.table(23, f(23), 24, 2, 1, 'spruce', ('flower_pot', 'candle[candles=1,lit=true]'), 'spruce_stairs')
    for x in range(33, 41):
        if tilt(x) == 1:
            for z in (18, 29):
                k.set(x, f(x), z, 'spruce_planks').set(x, f(x) + 1, z, 'potted_oak_sapling' if x % 4 < 2 else 'decorated_pot')
    k.fill(37, f(37), 23, 37, f(37), 25, 'spruce_planks').set(37, f(37) + 1, 23, 'heavy_weighted_pressure_plate').set(37, f(37) + 1, 25, 'candle[candles=4,lit=true]').chair(38, f(38), 24, 'west', 'spruce_stairs')
    k.note(37, f(37) + 1, 24, 'Roof Log', 'The roof is up here, so this is the store. I have put that in writing.', 'I came up to count the tree. One.', 'Counted from the other side. One. That makes two.',
           'It grew in the night. The stairs did too. I am sure there were fewer.', facing='west')
    k.loot(42, f(42), 22, 'west').loot(42, f(42), 25, 'west', kind='barrel')
    for x in (18, 28, 33, 38):
        k.set(x, 37 + tilt(x), 23, 'lantern[hanging=true]')
    return k


def store_yard(k):
    k.path([(29, 47), (30, 40), (27, 35), (24, 30)], 3, {'dirt_path': 3, 'coarse_dirt': 1})
    k.path([(8, 20), (3, 21), (4, 30), (14, 38), (28, 41)], 3, {'dirt_path': 3, 'coarse_dirt': 1})
    k.path([(33, 38), (42, 38), (52, 34)], 3, {'dirt_path': 3, 'coarse_dirt': 1})
    k.ground(SOIL, reach=lambda x, z: math.hypot((x - 28.5) / 30, (z - 24) / 25) * (0.92 + 0.08 * math.sin(math.atan2(z - 24, x - 28) * 5)), edge=4)
    # Two carts for one load.
    for z in (36, 41):
        cart(k, 40, 1, z, 'east', 'spruce', ('brown_wool', 'white_wool'))
    for x in (25, 33):
        k.lamp(x, 1, 43, 4)
    k.wild(0.22)
    return k


def store_lean(y):
    return 0 if y < 6 else 1 if y < 12 else 3


def store_shell(k):
    """The barn as it was built, then torn down the middle and pushed apart."""
    x0, z0, x1, z1 = 14, 16, 43, 31
    k.fill(x0, 0, z0, x1, 0, z1, STONE).fill(x0 + 1, 0, z0 + 1, x1 - 1, 0, z1 - 1, {'stone_bricks': 2, 'mossy_stone_bricks': 1, 'packed_mud': 1})
    # The ground floor: stone, two deep, with buttresses.
    for z, out in ((z0, 'north'), (z1, 'south')):
        s = 1 if z == z0 else -1
        k.fill(x0, 1, z + s, x1, 5, z + s, STONE)
        for x in range(x0, x1 + 1):
            k.set(x, 1, z, 'stone_brick_stairs[facing=%s]' % BACK[out])
        for x in (14, 19, 24, 33, 38, 43):
            k.fill(x, 1, z, x, 4, z, 'stone_bricks').set(x, 5, z, 'stone_brick_stairs[facing=%s,half=top]' % BACK[out])
        for a in (16, 21, 35, 40):
            k.fill(a, 2, z + s, a + 1, 3, z + s, 'iron_bars').fill(a, 4, z, a + 1, 4, z, 'stone_brick_slab[type=top]')
    for x in (x0, x1):
        k.fill(x, 1, z0 + 1, x, 5, z1 - 1, STONE)
    # Two floors of timber and plaster. The plaster lies one back from the timber.
    for y0, y1 in ((6, 12), (12, 18)):
        k.fill(x0, y0, z0, x1, y0, z1, BOARDS)
        for z in (z0, z1):
            k.fill(x0, y0, z, x1, y0, z, FRAME + '[axis=x]')
            s = 1 if z == z0 else -1
            k.fill(x0, y0 + 1, z + s, x1, y1 - 1, z + s, PLASTER)
            for x in (14, 19, 24, 33, 38, 43):
                k.fill(x, y0 + 1, z, x, y1 - 1, z, FRAME + '[axis=y]')
            for a in (20, 34):
                for i in range(3):
                    k.set(a + (i if (a + y0) % 4 else 3 - i), y0 + 1 + i, z + s, FRAME + '[axis=y]')
            k.fill(x0, y0 + 4, z + s, x1, y0 + 4, z + s, FRAME + '[axis=x]')
            face = 'north' if z == z0 else 'south'
            for a in (15, 39):
                k.fill(a + 1, y0 + 2, z + s, a + 2, y0 + 3, z + s, 'glass_pane')
                k.fill(a + 1, y0 + 1, z, a + 2, y0 + 1, z, 'spruce_trapdoor[facing=%s,half=top,open=false]' % BACK[face])
                for b in (a, a + 3):
                    k.fill(b, y0 + 2, z, b, y0 + 3, z, 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % face)
        for x in (x0, x1):
            k.fill(x, y0, z0, x, y0, z1, FRAME + '[axis=z]').fill(x, y0 + 1, z0 + 1, x, y1 - 1, z1 - 1, PLASTER)
            for z in (z0, z0 + 5, z1 - 5, z1):
                k.fill(x, y0 + 1, z, x, y1 - 1, z, FRAME + '[axis=y]')
            k.fill(x, y0 + 4, z0, x, y0 + 4, z1, FRAME + '[axis=z]')
        k.air(x0 + 1, y0 + 1, z0 + 2, x1 - 1, y1 - 1, z1 - 2)
    grid = dict(k.b.grid)
    k.b.grid.clear()
    for (x, y, z), role in sorted(grid.items()):
        side = -1 if x < 28.5 else 1
        edge = abs(x - 28.5)
        torn = 2.0 + 1.3 * math.sin(y * 0.9 + z * 0.7 + side) + 0.9 * math.sin(z * 1.9 + side * 2) + (1.4 if y in (6, 12) else 0) * math.sin(z * 2.6)
        rim = 99 if y < 13 else 15.6 + 1.5 * math.sin(x * 0.8 + z * 0.5) - 0.11 * (14 - edge) * 1.6
        if edge < torn or y > rim:
            continue
        k.b.grid[x + side * (5 + store_lean(y)), y, z] = role
    return k


# the cutters' last camp

RINGS = ('stripped_spruce_wood[axis=x]', 'stripped_oak_wood[axis=x]')
STEEL = {'iron_block': 5, 'light_gray_concrete': 3, 'raw_iron_block': 1}
CY, CZ, BIG = 8, 24, 9.5
SAW = 37


def cutters_camp(c):
    k = Grove(c.build('overgrowth_cutters_camp', (60, 46, 50), 'the cutting crew\'s last camp: the tree they felled on the first day lies here with their saw still stuck in it. It closed round the blade while they were at dinner. '
                      'They hollowed it out and moved in, a wood came up along its back, and the stump is a tree again'))
    camp_log(k)
    camp_stump(k)
    camp_saw(k)
    camp_rooms(k)
    camp_top(k)
    camp_yard(k)
    k.strings(0.05, 6, (18, 19, 2, 59, 44, 46), floor=19)
    return finish(k)


def rings(x, y, z, cy=CY, cz=CZ, axis='x', big=9):
    """What the cut face of a trunk shows at a place."""
    d, a = math.hypot(y - cy, z - cz), math.atan2(y - cy, z - cz)
    if d > big - 0.9:
        return 'cc:twicebark'
    if d > 2.5 and min(abs((a - b + math.pi) % math.tau - math.pi) for b in (0.7, 2.75, -1.9)) * d < 0.55:
        return 'dark_oak_wood[axis=%s]' % axis
    return RINGS[int(d) % 2].replace('axis=x', 'axis=' + axis) if d > 0.8 else 'dark_oak_wood[axis=%s]' % axis


def rind(x, y, z):
    """Bark with the grain running along the trunk."""
    v = math.sin(math.atan2(y - CY, z - CZ) * 13 + 0.6 * math.sin(x * 0.31))
    return 'dark_oak_log[axis=x]' if v > 0.72 else 'spruce_log[axis=x]' if v < -0.86 else 'cc:twicebark'


def camp_log(k):
    for x in range(17, 46):
        big = BIG + 1.3 * math.exp(-((x - SAW) / 1.6) ** 2) + 0.25 * math.sin(x * 0.7)
        for y in range(0, 21):
            for z in range(10, 39):
                d = math.hypot(y - CY, z - CZ)
                if d > big:
                    continue
                if x < 19 or x > 43:
                    k.set(x, y, z, rings(x, y, z))
                elif d > 7.5:
                    k.set(x, y, z, rind(x, y, z) if d > big - 1.1 else 'cc:ringwood')
                else:
                    k.set(x, y, z, 'air')
    # The first slice, on its edge, with a gate cut in it.
    for x in (6, 7, 8):
        for y in range(0, 18):
            for z in range(14, 35):
                if math.hypot(y - CY, z - CZ) <= BIG - 0.2:
                    k.set(x, y, z, rings(x, y, z))
        for y in range(1, 7):
            for z in range(21, 28):
                if abs(z - 24) <= (2.6 if y < 5 else 1.6 if y < 6 else 0.6):
                    k.set(x, y, z, 'air')
        k.fill(x, 0, 20, x, 0, 28, {'dirt_path': 3, 'coarse_dirt': 1})
    for z, w in ((13, 'south'), (35, 'north')):
        k.set(7, 1, z, 'cc:ringwood').set(7, 2, z, 'spruce_stairs[facing=%s]' % w).set(7, 1, z + (-1 if z < 24 else 1), 'spruce_stairs[facing=%s]' % w)
    # The stub of a bough on the south side, cut off square: the crew put a window in it.
    for z in range(30, 38):
        for x in range(23, 32):
            for y in range(2, 11):
                d = math.hypot(x - 27, y - 6)
                if d <= 3.8 and (z > 31 or math.hypot(y - CY, z - CZ) > 6.8):
                    if d > 2.7:
                        k.set(x, y, z, 'cc:twicebark') if z > 32 else None
                    elif z == 37:
                        k.set(x, y, z, 'glass_pane' if d <= 2.3 else 'cc:ringwood')
                    else:
                        k.set(x, y, z, BOARDS if y == 4 or y < 4 else 'air')
    return k


def camp_stump(k):
    """The stump, the splinters that still hold the trunk and the tree that came up again."""
    k.trunk(50, 24, 0, 8, 8.2, 7.6, fins=7, flare=2.4, high=7, turn=0.3)
    for x in range(41, 60):
        for z in range(14, 35):
            d = math.hypot(x - 50, z - 24)
            if d < 7.6:
                k.set(x, 8, z, rings(x, x - 50 + CY, z))
                if d > 5 and x < 47:
                    k.fill(x, 9, z, x, 9 + int((x * 7 + z * 11) % 5), z, {'cc:ringwood': 2, 'stripped_oak_wood[axis=y]': 1})
    k.trunk(50, 24, 8, 32, 3.7, 2.6, fins=6, flare=2.6, high=6)
    k.roots(50, 24, 9, 9, 14, thick=1.6, turn=0.2, keep=lambda a: math.cos(a) > -0.75)
    ends = []
    for a, y, far, up, r in ((0.2, 28, 7, 5, 1.3), (1.3, 27, 11, 5, 1.4), (2.4, 29, 10, 5, 1.3), (3.5, 29, 9, 7, 1.3), (4.5, 27, 11, 6, 1.4), (5.5, 29, 8, 6, 1.3)):
        at = lambda s, h: (50 + math.cos(a) * s, y + h, 24 + math.sin(a) * s)  # noqa: B023,E731
        k.limb([at(1, -1), at(far * 0.5, up * 0.3), at(far, up)], r, 0.6)
        ends.append((at(far, up), a))
    k.limb([(50, 31, 24), (50, 36, 23), (50, 40, 23)], 1.8, 0.8)
    winding(k, 50, 24, 3.7, 5.4, 18, 31, 'spruce_slab', per=18, turn=0.5, rail='spruce_fence', clear=3)
    k.air(45, 18, 22, 45, 20, 25).fill(45, 18, 23, 45, 18, 24, 'spruce_slab[type=bottom]').set(46, 1, 17, 'cc:twicebark')
    for x in range(41, 60):
        for z in range(15, 34):
            d, a = math.hypot(x - 50, z - 24), math.atan2(z - 24, x - 50) % math.tau
            if d < 7.5:
                k.reserve(x, 18, z, x, 30, z)
            if 2.6 <= d <= 7.4 and 1.4 < a < 4.2 and k.get(x, 31, z) != 'twicebark':
                k.set(x, 31, z, BOARDS).air(x, 32, z, x, 34, z)
                if d > 6.5 or a > 4.02:
                    k.set(x, 32, z, 'spruce_fence')
    k.reserve(41, 31, 15, 50, 35, 32)
    k.set(48, 32, 29, 'spruce_fence').set(48, 33, 29, 'lantern').set(45, 32, 20, 'spruce_fence').set(45, 33, 20, 'lantern')
    k.loot(47, 32, 20, 'south').chair(44, 32, 25, 'west', 'spruce_stairs').set(44, 32, 26, 'barrel[facing=up]')
    k.note(44, 33, 26, 'From Up Here', 'I can see the edge of it. Four hundred paces.', 'I went up again after we had cut a hundred. Four hundred paces.', facing='west')
    k.crown([(x + math.cos(a), y + 1.5, z + math.sin(a), 4.6 + 0.6 * math.sin(a * 4)) for (x, y, z), a in ends if not 2.2 < a < 4] + [(50, 41, 23, 5.2), (54, 38, 27, 4.0), (46, 40, 18, 4.0), (45, 40, 28, 3.8), (43, 38, 23, 3.4)])
    return k


def camp_saw(k):
    """Twelve men to a side. The teeth hang into the hall and the blade shuts off the far end."""
    for z in range(1, 48):
        t = abs(z - CZ) / 23
        low, top = round(6 + 1.6 * t * t), round(13.2 - 2.6 * t * t)
        for y in range(low, top + 1):
            k.set(SAW, y, z, {'iron_block': 1} if y == low else {'light_gray_concrete': 4, 'iron_block': 2, 'raw_iron_block': 1 if t < 0.7 else 0} if t < 0.7 else {'light_gray_concrete': 3, 'iron_block': 2})
        if z % 3 != 1:
            k.set(SAW, low - 1, z, 'iron_block')
        if z % 3 == 0:
            k.set(SAW, low - 2, z, 'iron_block').set(SAW, low, z, 'iron_block')
    for y in range(14, 21):
        for z in range(12, 37):
            if k.get(SAW, y, z):
                k.set(SAW, y, z, 'air')
    # It closed round the blade.
    for x in (SAW - 1, SAW + 1):
        for y in range(9, 16):
            for z in range(16, 33):
                if math.hypot(y - CY, z - CZ) <= 7.6:
                    k.set(x, y, z, 'cc:ringwood')
    for z in (1, 47):
        k.fill(SAW, 4, z, SAW, 17, z, 'stripped_spruce_wood[axis=y]').fill(SAW, 13, z, SAW, 16, z, 'red_concrete')
        for dx in (-1, 1):
            k.fill(SAW + dx, 8, z, SAW + dx, 11, z, 'stripped_spruce_wood[axis=y]').set(SAW + dx, 9, z, 'iron_block').set(SAW + dx, 11, z, 'iron_block')
    return k


def camp_rooms(k):
    f, g = 2, 9
    inner = lambda y, z: math.hypot(y - CY, z - CZ) <= 7.5  # noqa: E731
    for x in range(19, 44):
        for z in range(15, 34):
            for y, what in ((0, 'cc:ringwood'), (1, 'cc:ringwood'), (f, BOARDS), (g, BOARDS)):
                if inner(y, z) and x != SAW or inner(y, z) and y == f:
                    k.set(x, y, z, what)
    for x in range(19, 44, 4):
        for z in range(16, 33):
            if inner(g - 1, z) and x != SAW:
                k.set(x, g - 1, z, 'stripped_spruce_log[axis=z]')
    # The front door.
    k.air(17, 3, 24, 18, 5, 25).door(18, 3, 24, 'west', 'spruce_door', double=True).fill(18, 5, 24, 18, 5, 25, 'spruce_planks')
    k.fill(16, 1, 23, 16, 2, 26, 'spruce_planks').fill(15, 1, 23, 15, 1, 26, 'spruce_planks').fill(16, 2, 23, 16, 2, 26, 'spruce_stairs[facing=east]').fill(15, 1, 23, 15, 1, 26, 'spruce_stairs[facing=east]')
    k.fill(16, 6, 22, 16, 6, 27, 'spruce_stairs[facing=east]').set(16, 5, 22, 'lantern[hanging=true]').set(16, 5, 27, 'lantern[hanging=true]')
    for z, y in ((20, 5), (29, 5), (22, 12), (26, 12)):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if not (a and b):
                    k.set(17, y + a, z + b, 'glass_pane').set(18, y + a, z + b, 'air')
    # The hall: a table for twelve, laid for twenty four.
    k.flight(23, 3, 19, 'east', 7, 2, 'spruce_stairs', under='spruce_planks')
    laid(k, 25, 3, 25, 8, 2, 'spruce', 'spruce_stairs', 'ccpcceccccecpccc')
    k.stove(20, 3, 28, 'north', 0, 'smoker').set(21, 3, 28, 'barrel[facing=up]').set(21, 4, 28, 'decorated_pot').set(22, 3, 29, 'crafting_table')
    k.fill(20, 4, 28, 20, 18, 28, 'polished_blackstone_wall').set(20, 19, 28, 'campfire[lit=true,signal_fire=false]')
    k.set(20, 3, 20, 'barrel[facing=south]').set(20, 4, 20, 'barrel[facing=south]').set(21, 3, 20, 'spruce_planks').set(21, 4, 20, 'lantern')
    for x in (23, 27, 31):
        k.set(x, 7, 24, 'lantern[hanging=true]')
    # The corner in the bough, for whoever has something to write down.
    k.fill(26, 5, 35, 28, 5, 35, 'spruce_slab[type=top]').set(26, 6, 35, 'candle[candles=2,lit=true]').chair(27, 5, 34, 'south', 'spruce_stairs')
    k.note(27, 6, 35, 'Cutting Log', 'Day 1. Cut in four hundred paces.\n\nGood day.', 'Day 2. Cut in three hundred paces. The first hundred had grown back.', 'Day 6. Cut in twenty paces.\n\nWe are camping here now. The stumps are company.',
           'Day 9. Marsh says the stumps are taller than he is.\n\nThat is not what a stump is.', facing='north')
    # The room at the back, under the teeth and out the other side.
    k.fill(35, 3, 18, 35, 8, 22, 'spruce_planks').fill(35, 3, 27, 35, 8, 30, 'spruce_planks')
    k.loot(42, 3, 27, 'west').set(42, 3, 21, 'barrel[facing=up]').set(42, 4, 21, 'barrel[facing=west]').set(41, 3, 20, 'barrel[facing=up]').set(42, 3, 23, 'hay_block[axis=x]')
    k.ladder(42, 25, 3, 9, 'west')
    k.set(39, 7, 24, 'lantern[hanging=true]')
    # The bunks.
    k.fill(35, 10, 17, 35, 15, 31, 'spruce_planks')
    for y in range(10, 16):
        for z in range(16, 33):
            if not inner(y, z):
                k.set(35, y, z, 'cc:ringwood')
    for i, x in enumerate((20, 22, 24)):
        k.bed(x, 10, 28, 'south', ('green', 'lime', 'green')[i])
    for i, x in enumerate((20, 29, 31, 33)):
        k.bed(x, 10, 20, 'north', ('lime', 'green', 'lime', 'green')[i])
    for x in (29, 31, 33):
        k.bed(x, 10, 28, 'south', 'green' if x % 4 == 1 else 'lime')
    for x in (21, 23, 30, 32):
        k.set(x, 10, 29, 'barrel[facing=up]').set(x, 11, 29, 'candle[candles=1,lit=true]' if x % 3 else 'flower_pot')
    k.rug(26, 23, 32, 25, 10, 'brown', 'green')
    k.note(26, 11, 21, 'Bunks', 'We are eight. There were eight beds.', 'Nobody sleeps in the new ones. They are always made.', facing='south').set(26, 10, 21, 'barrel[facing=up]')
    k.fill(21, 14, 24, 21, 14, 24, 'spruce_fence').set(21, 13, 24, 'lantern[hanging=true]').set(30, 14, 24, 'lantern[hanging=true]')
    k.ladder(34, 24, 10, 17, 'west')
    # The foreman's room, over the store.
    k.air(42, 10, 25, 42, 12, 25)
    k.desk(39, 10, 21, 'south', 3, 'spruce').loot(42, 10, 22, 'west', kind='barrel').bed(40, 10, 28, 'south', 'white').set(40, 13, 24, 'lantern[hanging=true]')
    return k


def camp_top(k):
    """Everything that has come up on the back of the trunk since."""
    for x in range(17, 46):
        for z in range(15, 34):
            for y in range(19, 12, -1):
                name = k.get(x, y, z)
                if name and name != 'air':
                    if name in ('twicebark', 'dark_oak_log', 'spruce_log') and math.sin(x * 1.1 + z) + math.sin(z * 0.9 - x * 0.4) > (-0.9 if y > 16 else 0.3 if y > 14 else 1.2) and x != SAW:
                        k.set(x, y, z, 'moss_block' if (x * 3 + z) % 5 else 'grass_block')
                    break
    k.air(34, 18, 24, 34, 19, 24).set(34, 17, 24, 'ladder[facing=west]')
    k.fill(33, 17, 23, 33, 17, 25, 'spruce_planks')
    trees = ((20, 21, 9, 3.6), (25, 27, 11, 4.0), (30, 21, 8, 3.4), (34, 28, 9, 3.6), (41, 21, 10, 3.6), (42, 28, 6, 2.8))
    for i, (x, z, h, r) in enumerate(trees):
        s = 1 if z > CZ else -1
        base = round(CY + math.sqrt(BIG ** 2 - (z - CZ) ** 2))
        for dx, bend, end in ((-1, -1.6, 2.7), (0, 0.6, 3.0), (1, 2.2, 2.4)):
            pts = []
            for j in range(5):
                a = math.asin(abs(z - CZ) / (BIG + 0.6)) + (end - 0.4) * j / 4
                pts.append((x + dx * 0.6 + bend * j / 4, max(0.4, CY + (BIG + 0.5) * math.cos(a)), CZ + s * (BIG + 0.5) * math.sin(a) + (s * j * 0.5 if a > 1.9 else 0)))
            k.limb(pts, 0.9, 0.5, {'oak_wood[axis=y]': 2, 'spruce_wood[axis=y]': 1})
        lean = 0.5 * s
        k.limb([(x, base, z), (x + 0.3 * i % 2, base + h * 0.5, z + lean), (x, base + h, z + lean * 2)], 1.0, 0.7, 'oak_wood[axis=y]')
        k.crown([(x, base + h, z + lean * 2, r), (x + 2, base + h - 1.6, z + lean * 2 + s, r * 0.62), (x - 2, base + h - 1.2, z + lean * 2 - s, r * 0.6)])
    return k


def tent(k, x, z, colours, long=6):
    """A ridge tent five wide with its mouth to the north. Cloth stairs make its sides."""
    for i in range(3):
        for zz in range(z, z + long):
            c = colours[zz % 2]
            k.set(x + i, 1 + i, zz, c + '_wool_stairs[facing=east]' if i < 2 else c + '_wool_slab[type=bottom]')
            k.set(x + 4 - i, 1 + i, zz, c + '_wool_stairs[facing=west]' if i < 2 else c + '_wool_slab[type=bottom]')
    k.fill(x + 1, 1, z + long - 1, x + 3, 1, z + long - 1, colours[0] + '_wool').set(x + 2, 2, z + long - 1, colours[0] + '_wool')
    return k.bed(x + 2, 1, z + long - 3, 'south', colours[0])


def camp_yard(k):
    k.path([(0, 25), (6, 24), (15, 24)], 4, {'dirt_path': 3, 'coarse_dirt': 1})
    k.path([(2, 26), (8, 37), (24, 40), (52, 40)], 3, {'dirt_path': 3, 'coarse_dirt': 1})
    # Between the slice and the door: the fire, two logs to sit on and the block.
    k.set(11, 1, 28, 'campfire[lit=true,signal_fire=false]').fill(10, 1, 31, 13, 1, 31, 'stripped_oak_log[axis=x]').fill(13, 1, 27, 13, 1, 29, 'stripped_oak_log[axis=z]')
    k.set(11, 1, 19, 'cc:ringwood').set(13, 1, 18, 'grindstone[face=floor,facing=north]').crates(12, 1, 15, 4, spread=1)
    # Dinner, on a slice of a bough.
    for x in range(8, 20):
        for z in range(38, 50):
            d = math.hypot(x - 14, z - 44)
            if d <= 3.9:
                k.set(x, 1, z, rings(x, x - 14 + CY, z, cz=44, axis='y', big=4.2))
    for i in range(10):
        a = math.tau * i / 10 + 0.2
        k.set(14 + 5.4 * math.cos(a), 1, 44 + 5.4 * math.sin(a), 'stripped_oak_log[axis=y]')
    for x, z, what in ((14, 44, 'candle[candles=4,lit=true]'), (12, 43, 'flower_pot'), (16, 44, 'decorated_pot'), (13, 46, 'candle[candles=1,lit=false]'), (15, 42, 'candle[candles=1,lit=false]'), (16, 46, 'flower_pot')):
        k.set(x, 2, z, what)
    tent(k, 24, 43, ('green', 'lime'))
    tent(k, 32, 43, ('lime', 'green'))
    tent(k, 40, 43, ('green', 'lime'))
    # What is left of the path in.
    for x in range(42, 60):
        for z in range(35, 50):
            away = max(0.0, 1 - math.hypot(max(0, x - 52) / 7.6, max(0, z - 42) / 7.6))
            top = 9 * min(1, (x - 41 - 1.5 * math.sin(z * 0.8)) / 4) * min(1, (z - 34.2) / 2.5) * away ** 0.45 + (0.9 * math.sin(x * 1.1 + z * 0.7) + 0.8 * math.sin(z * 1.3 - x * 0.5)) * away
            for y in range(1, round(top) + 1):
                if (x, z) not in ((45, 40), (45, 41)) and k.empty(x, y, z) and not (39 <= z <= 41 and x < 51 and y < 4) and not (39 < x < 46 and 42 < z < 46 and y < 3):
                    k.set(x, y, z, {DARK: 3, GREEN: 4, PALE: 1, BLOOM: 1} if y > top - 2 else {DARK: 3, GREEN: 1})
    k.stand(50, 1, 40, yaw=90, look='plate')
    # Marsh's stumps, one for every day he looked.
    for i, (x, h) in enumerate(((33, 1), (28, 2), (23, 3), (17, 5))):
        k.trunk(x, 7, 0, h, 1.5, 1.4, fins=5, flare=1.2, high=3, turn=i)
        for a in range(-2, 3):
            for b in range(-2, 3):
                if k.get(x + a, h, 7 + b) == 'twicebark' and math.hypot(a, b) < 1.2:
                    k.set(x + a, h, 7 + b, 'cc:ringwood')
    k.limb([(10, 0, 7), (10.4, 6, 7.5), (9.8, 12, 7)], 1.7, 0.9)
    k.crown([(10, 14, 7, 4.4), (12.5, 12, 8.5, 2.9), (7.5, 12.5, 6, 2.8)])
    k.note(26, 1, 9, 'Marsh', 'One day, up to my boot. Two days, up to my knee.', 'Four days. I have to look up at it. I have asked to be moved.', facing='south')
    k.ground(SOIL, reach=lambda x, z: math.hypot((x - 29.5) / 31, (z - 24.5) / 26) * (0.92 + 0.08 * math.sin(math.atan2(z - 24, x - 29) * 5 + 1)), edge=4)
    k.wild(0.22)
    return k


# the glasshouse in the glasshouse

IRON = {'white_concrete': 3, 'smooth_quartz': 2}
PANES = {'glass': 16, 'green_stained_glass': 1, 'lime_stained_glass': 1}
KERB = {'stone_bricks': 3, 'mossy_stone_bricks': 3, 'cracked_stone_bricks': 1}
HX, HZ = 29, 24


def glasshouse(c):
    k = Grove(c.build('overgrowth_glasshouse', (59, 44, 52), 'a botanist kept a forest under glass to study it. The palm house came through twice, one inside the other, and then it went on: there is a third in the second and a glass with a seedling in the third. '
                      'Out in the garden stands one rib of a house that is larger'))
    outer = palm_house(k, 1.0)
    glass_beds(k)
    palm_house(k, 0.54)
    palm_house(k, 0.3)
    glass_gallery(k)
    glass_burst(k, outer)
    glass_inner(k)
    glass_shed(k)
    glass_porch(k)
    glass_garden(k)
    k.strings(0.04, 5, (32, 14, 0, 58, 40, 18), floor=12)
    return finish(k)


def palm_house(k, s):
    """A palm house of any size: a round pavilion under a dome with a vaulted wing to each side. Returns the cells it takes up."""
    big, wall, rise, w, h, v, long = 13 * s, 12 * s, 11 * s, 8 * s, max(2.0, 5 * s), 8 * s, 20 * s
    top = wall + rise

    def mid(y):
        return big if y <= wall else big * math.sqrt(max(0, 1 - ((y - wall) / rise) ** 2)) if y < top else 0

    def side(y):
        return w if y <= h else w * math.sqrt(max(0, 1 - ((y - h) / v) ** 2)) if y < h + v else 0

    def inside(x, y, z):
        d, dx = math.hypot(x - HX, z - HZ), abs(x - HX)
        return d <= mid(y) + 0.2 and mid(y) > 0 or side(y) > 0 and (abs(z - HZ) <= side(y) + 0.2 if dx <= long else math.hypot(dx - long, z - HZ) <= side(y) + 0.2)
    n = int(HX - 1 if s == 1 else long + w + 2)
    body = cells((HX - n, 1, HZ - int(big) - 2, HX + n, int(top) + 1, HZ + int(big) + 2), inside)
    rim = shell(body | {(x, 0, z) for x, y, z in body if y == 1})
    ribs, step = (16, 4) if s == 1 else (12, 3) if s > 0.4 else (8, 2)
    for x, y, z in sorted(body):
        if (x, y, z) not in rim:
            k.set(x, y, z, 'air')
            continue
        d, a, dx = math.hypot(x - HX, z - HZ), math.atan2(z - HZ, x - HX), abs(x - HX)
        if mid(y) - 1.2 < d < mid(y) + 0.6:
            n = ribs if y <= wall + 1 or d > big * 0.8 else ribs / 2
            frame = abs((a * n / math.tau + 0.5) % 1 - 0.5) * math.tau / n * d < 0.5 or y in (round(wall), round(wall * 0.52) if s == 1 else -1) or d < 1.6 * s + 0.6
        elif dx <= long:
            frame = round(dx) % step == 0 or y == round(h) or z == HZ or dx > long - 0.6 and s == 1
        else:
            b, d = math.atan2(z - HZ, dx - long), math.hypot(dx - long, z - HZ)
            frame = d > w * 0.45 and abs((b * 6 / math.pi + 0.5) % 1 - 0.5) * math.pi / 6 * d < 0.5 or y == round(h) or z == HZ
        k.set(x, y, z, KERB if y == 1 and s > 0.4 else IRON if frame or y == 1 else {'glass': 3, 'green_stained_glass': 1, 'lime_stained_glass': 1} if y < 4 and s == 1 else PANES)
    # The lantern on top.
    r, y = max(0.9, 3 * s), int(top)
    if s > 0.4:
        for j in range(round(5 * s)):
            for x in range(-4, 5):
                for z in range(-4, 5):
                    d = math.hypot(x, z)
                    if d <= r + 0.2:
                        k.set(HX + x, y + j, HZ + z, 'air' if d <= r - 0.8 else IRON if (x + z) % 2 or j == 0 else 'glass')
        k.dome(HX, y + round(5 * s), HZ, round(r), IRON, squash=0.8)
        y += round(5 * s) + round(r * 0.8)
        k.fill(HX, y, HZ, HX, y + round(5 * s), HZ, 'iron_bars').set(HX, y + round(5 * s) + 1, HZ, 'lightning_rod')
    else:
        k.set(HX, y, HZ, 'smooth_quartz').set(HX, y + 1, HZ, 'lightning_rod')
    return body


def glass_beds(k):
    """The floor of the first house, with paths where people walked."""
    for x in range(1, 58):
        for z in range(HZ - 13, HZ + 14):
            d, dx, dz = math.hypot(x - HX, z - HZ), abs(x - HX), abs(z - HZ)
            if not (d <= 13.2 or dz <= 8.2 and dx <= 20 or math.hypot(max(0, dx - 20), dz) <= 8.2):
                continue
            walk = 9.6 <= d <= 11.6 and dx < 12 or dx >= 8 and 5.4 <= dz <= 7.3 and dx < 19 or dx < 2 and z > HZ or 17 <= dx <= 19 and dz < 7.4 or dx > 18 and dz < 1.6 and dx < 26 or dx < 2 and z < HZ - 9
            k.set(x, 0, z, {'polished_andesite': 3, 'stone_bricks': 2, 'mossy_stone_bricks': 2, 'gravel': 1} if walk else {'moss_block': 4, 'grass_block': 2, 'podzol': 2, 'rooted_dirt': 1})
    return k


def palm(k, x, z, h, lean=(0, 0), y=1, frond=5):
    """A palm: a thin bent stem and a head of long leaves that hang at their ends."""
    top = (x + lean[0], y + h, z + lean[1])
    k.limb([(x, y - 1, z), (x + lean[0] * 0.25, y + h * 0.5, z + lean[1] * 0.25), top], 0.5, 0.5, 'jungle_log[axis=y]')
    turn = k.rng.random()
    for i in range(8):
        a = math.tau * i / 8 + turn
        n = frond - i % 2
        for j in range(1, n + 1):
            t = j / n
            for q in (0, 1) if j < n - 1 else (0,):
                k.soft(top[0] + math.cos(a) * j - math.sin(a) * q * 0.7, top[1] + 1.2 * math.sin(t * 2.6) - 2.0 * t * t + 0.4, top[2] + math.sin(a) * j + math.cos(a) * q * 0.7, 'jungle_leaves[persistent=true]')
    return k.soft(*top, 'jungle_leaves[persistent=true]')


def glass_gallery(k):
    """An iron walk round the inside of the dome, for looking down on the second roof, and the stair up to it."""
    for x in range(HX - 13, HX + 14):
        for z in range(HZ - 13, HZ + 14):
            d = math.hypot(x - HX, z - HZ)
            if 9.5 <= d <= 12.4 and k.get(x, 12, z) in (None, 'air'):
                k.set(x, 12, z, 'smooth_quartz_slab[type=top]')
                if d < 10.4:
                    k.set(x, 13, z, 'iron_bars')
    for x, z in ((22, 31), (36, 31), (25, 33), (33, 33), (25, 15), (33, 15)):
        k.fill(x, 1, z, x, 11, z, 'diorite_wall')
    k.spiral(21, 16, 1, 12, 'smooth_quartz_slab', 'diorite_wall', turn=0.1)
    k.reserve(18, 12, 12, 40, 16, 36)
    k.chair(29, 13, 35, 'north', 'birch_stairs').set(28, 13, 35, 'barrel[facing=up]').set(28, 14, 35, 'candle[candles=2,lit=true]')
    k.loot(33, 13, 34, 'north')
    k.note(30, 13, 35, 'From the Gallery', 'You look down through a roof at a roof. Through that one there is another.', 'I have stopped looking up.', facing='north')
    return k


def glass_burst(k, outer):
    """The forest of the first house has found the roof."""
    trees = (([(37, 0, 15), (38, 8, 15), (41, 17, 12), (44, 24, 9)], 1.7, ((45, 27, 8, 5.6), (40, 29, 11, 4.4), (48, 25, 13, 4.2), (44, 31, 12, 3.6))),
             ([(8, 0, 24), (8, 8, 24), (7, 15, 23)], 1.2, ((7, 18, 23, 4.6), (4, 16, 25, 3.2), (11, 16, 21, 3.0))))
    for marks, r, clumps in trees:
        line = spline(marks, 14)
        for x, y, z in line:
            for a in range(-4, 5):
                for b in range(-4, 5):
                    for e in range(-4, 5):
                        p = (round(x) + a, round(y) + b, round(z) + e)
                        if y > 9 and math.sqrt(a * a + b * b + e * e) < 3.1 + 0.7 * math.sin(p[0] * 1.7 + p[1] + p[2] * 2.1) and (k.get(*p) or '') in ('glass', 'white_concrete', 'smooth_quartz', 'green_stained_glass', 'lime_stained_glass'):
                            k.set(*p, 'air')
        k.limb(marks, r, r * 0.55)
        k.crown(clumps)
    k.roots(37, 15, 1.5, 5, 6, thick=0.9)
    for x, z, h, lean in ((44, 21, 8, (1, 1)), (50, 27, 7, (1, -1)), (51, 20, 6, (0, 1)), (13, 20, 7, (-1, 1)), (13, 28, 8, (1, -1)), (35, 34, 9, (1, -1)), (23, 34, 8, (-1, -1))):
        palm(k, x, z, h, lean, frond=4)
    for x in range(1, 58):
        for z in range(HZ - 13, HZ + 14):
            if (x, 1, z) in outer and k.get(x, 0, z) in ('moss_block', 'grass_block', 'podzol', 'rooted_dirt') and k.empty(x, 1, z) and k.empty(x, 2, z):
                q = k.rng.random()
                if q < 0.10:
                    f = k.rng.choice(('north', 'south', 'east', 'west'))
                    k.set(x, 1, z, 'big_dripleaf_stem[facing=%s]' % f).set(x, 2, z, 'big_dripleaf[facing=%s,tilt=none]' % f)
                elif q < 0.28:
                    k.set(x, 1, z, 'large_fern[half=lower]').set(x, 2, z, 'large_fern[half=upper]')
                elif q < 0.62:
                    k.set(x, 1, z, k.rng.choice(('fern', 'fern', 'azalea', 'flowering_azalea', 'pink_tulip', 'allium', 'short_grass', 'bush')))
    # Under the ribs hang the things that like it there.
    for x, y, z in sorted(outer):
        if (x, y + 1, z) not in outer and k.empty(x, y - 1, z) and k.get(x, y, z) in ('white_concrete', 'smooth_quartz') and y > 9 and k.rng.random() < 0.10:
            for j in range(1, k.rng.randint(2, 5)):
                if k.empty(x, y - j, z) and (x, y - j, z) not in k.free:
                    k.set(x, y - j, z, BERRIES)
                else:
                    break
    return k


def glass_inner(k):
    """The doors one behind the other, and what the smaller houses hold."""
    for x in range(HX - 3, HX + 4):
        for y in range(1, 6):
            if abs(x - HX) < 2 and y < 5:
                k.set(x, y, 36, 'air').set(x, y, 37, 'air')
    for z, y1 in ((31, 3), (28, 2)):
        k.fill(HX - 1, 1, z, HX + 1, y1, z, IRON).set(HX, 0, z, 'polished_andesite').door(HX, 1, z, 'south', 'pale_oak_door')
        for zz in (z - 1, z + 1):
            for y in (1, 2):
                if k.get(HX, y, zz) != 'air' and not k.empty(HX, y, zz):
                    k.set(HX, y, zz, 'air')
    # The second house: the same wood, waist high.
    for x in range(14, 45):
        for z in range(17, 32):
            if k.empty(x, 1, z) and k.get(x, 0, z) and (math.hypot(x - HX, z - HZ) < 6.6 or abs(z - HZ) < 3.8 and abs(x - HX) < 15):
                d = math.hypot(x - HX, z - HZ)
                k.set(x, 0, z, {'gravel': 2, 'polished_andesite': 1} if 4.6 <= d < 6.6 or 2 < abs(z - HZ) and abs(x - HX) < 9 else {'moss_block': 3, 'grass_block': 1})
    for x, z, h in ((17, 23, 3), (17, 26, 4), (41, 23, 4), (41, 26, 3), (19, 25, 3), (39, 23, 3)):
        k.fill(x, 1, z, x, h - 1, z, 'oak_log[axis=y]' if x + z & 1 else 'birch_log[axis=y]')
        k.crown([(x, h + 0.6, z, 1.5)], squash=0.9, rough=0.1)
    for x, z in ((15, 24), (16, 25), (43, 24), (42, 25), (18, 24), (40, 25), (25, 19), (33, 19), (24, 20), (34, 20)):
        if k.empty(x, 1, z) and k.get(x, 0, z) in ('moss_block', 'grass_block'):
            k.set(x, 1, z, 'azalea' if x & 1 else 'fern')
    # The third: the wood again, in pots. In the middle of it a glass over one seedling.
    for x in range(21, 38):
        for z in range(21, 28):
            if k.empty(x, 1, z) and (math.hypot(x - HX, z - HZ) < 3.2 or abs(z - HZ) < 2 and abs(x - HX) < 8):
                k.set(x, 0, z, 'smooth_quartz' if (x + z) & 1 else 'polished_andesite')
    for x in (22, 23, 35, 36):
        k.set(x, 1, 23, 'potted_oak_sapling' if x & 1 else 'potted_birch_sapling').set(x, 1, 25, 'potted_fern' if x & 1 else 'potted_oak_sapling')
    k.set(HX, 1, HZ, 'chiseled_quartz_block').set(HX, 2, HZ, 'potted_oak_sapling').set(HX, 3, HZ, 'glass')
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.set(HX + a, 1, HZ + b, 'smooth_quartz_stairs[facing=%s]' % {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[a, b]).set(HX + a, 2, HZ + b, 'glass_pane')
    k.loot(24, 1, 24, 'east').loot(16, 1, 24, 'east', kind='barrel')
    k.note(31, 1, 30, 'Second Door', 'This house is watered on Wednesdays.\n\nIt is the same water.', 'I cut my initials in the birch by the pond. They are on the small birch in here too.', facing='south')
    k.note(27, 1, 26, 'Third Door', 'Same birch. Same initials. I needed a lens.', facing='south')
    return k


def glass_shed(k):
    """The stove house on the cold side, where the gardener lived with the boiler."""
    x0, z0, x1 = 18, 2, 40
    brick = {'bricks': 6, 'granite': 1, 'mud_bricks': 1}
    out = lambda x, z: math.hypot(x - HX, z - HZ) > 13.3  # noqa: E731
    for z in range(z0 - 1, 16):
        half = 9 + (z - z0)
        for x in range(x0 - 1, x1 + 2):
            if not out(x, z):
                continue
            inside = x0 <= x <= x1 and z >= z0
            if inside:
                wall = x in (x0, x1) or z == z0
                k.set(x, 0, z, {'bricks': 2, 'packed_mud': 1})
                for y in range(1, half // 2 + 1):
                    k.set(x, y, z, (KERB if y == 1 else 'stripped_dark_oak_log[axis=y]' if x % 6 == 0 and z == z0 else brick) if wall else 'air')
            k.set(x, half // 2 + 1, z, 'deepslate_tile_slab[type=%s]' % ('top' if half % 2 else 'bottom'))
    for x in (21, 27, 33):
        k.fill(x, 2, z0, x + 2, 3, z0, 'glass_pane').fill(x, 1, z0 - 1, x + 2, 1, z0 - 1, 'stone_brick_stairs[facing=south,half=top]')
    k.fill(27, 1, 3, 27, 4, 12, brick)
    for y in range(5, 10):
        k.fill(27, y, 2 * y - 5, 27, y, 12, brick)
    k.air(27, 1, 7, 27, 3, 8)
    k.door(18, 1, 6, 'west', 'spruce_door').door(HX, 1, 11, 'north', 'pale_oak_door').set(HX, 3, 11, 'smooth_quartz')
    k.air(HX, 1, 12, HX, 2, 13).air(HX, 1, 10, HX, 2, 10)
    # The boiler: still warm. Nobody has asked who is stoking it.
    k.tank(23, 8, 1, 5, 2, {'waxed_cut_copper': 2, 'waxed_exposed_cut_copper': 2, 'waxed_weathered_cut_copper': 1}, band='waxed_oxidized_cut_copper')
    k.set(23, 1, 5, 'blast_furnace[facing=north,lit=true]').set(22, 1, 5, 'bricks').set(24, 1, 5, 'bricks').fill(22, 2, 5, 24, 2, 5, 'bricks')
    k.pipe([(20, 4, 8), (17, 4, 8), (17, 4, 6)], 'waxed_cut_copper')
    k.fill(25, 1, 3, 26, 1, 4, 'coal_block').set(25, 2, 3, 'coal_block').set(20, 1, 3, 'cauldron')
    k.set(20, 1, 4, 'barrel[facing=up]').set(20, 2, 4, 'lantern')
    k.ring(13, 1, 4, 17, 2, 8, KERB).ring(13, 3, 4, 17, 3, 8, 'stone_brick_slab[type=bottom]')
    k.chimney(14, 5, 0, 25, brick, 3, cap='stone_brick_stairs', smoke=True).fill(15, 1, 6, 15, 22, 6, 'bricks')
    # His room.
    k.bed(38, 1, 4, 'north', 'green').set(39, 1, 3, 'barrel[facing=up]').set(39, 2, 3, 'candle[candles=2,lit=true]')
    k.fill(29, 1, 3, 35, 1, 3, 'spruce_planks')
    for x, what in ((29, 'potted_fern'), (30, 'potted_fern'), (32, 'flower_pot'), (33, 'flower_pot'), (35, 'decorated_pot')):
        k.set(x, 2, 3, what)
    k.loot(39, 1, 12, 'west').set(37, 1, 9, 'spruce_stairs[facing=east]')
    k.note(36, 1, 3, 'Gardener\'s Card', 'Specimen house. One forest, small.\n\nWater on Tuesdays.', 'There is a specimen house in the specimen house.\n\nI did not build it.',
           'There is a seedling in the middle of the last one under glass.\n\nI have not lifted the glass. I do not want to know what is under the seedling.', facing='south')
    k.rug(31, 6, 34, 7, 1, 'green', 'brown').set(33, 1, 8, 'composter').crates(30, 1, 9, 3, spread=1)
    return k


def glass_porch(k):
    """The way in seen first: a vaulted glass porch with its doors gone."""
    for z in range(35, 44):
        for dx in range(-5, 6):
            if math.hypot(dx, z - HZ) <= 13.2:
                continue
            for y in range(1, 10):
                d = math.hypot(dx, max(0, y - 4))
                if d > 4.4:
                    continue
                rim = d > 3.4 or z == 43
                frame = z in (37, 40, 43) and d > 3.4 or dx == 0 or y == 4 or y == 1 or z == 43 and abs(dx) == 2
                k.set(HX + dx, y, z, ('air' if z == 43 and abs(dx) < 2 and y < 4 else IRON if frame else PANES) if rim else 'air')
    k.set(HX, 9, 43, 'smooth_quartz').set(HX, 10, 43, 'lightning_rod')
    k.fill(HX - 4, 0, 37, HX + 4, 0, 43, {'polished_andesite': 3, 'stone_bricks': 2, 'mossy_stone_bricks': 1})
    k.set(HX - 3, 1, 40, 'decorated_pot').set(HX + 3, 1, 40, 'decorated_pot').set(HX, 7, 40, 'lantern[hanging=true]')
    k.fill(HX - 1, 0, 34, HX + 1, 0, 37, {'polished_andesite': 3, 'stone_bricks': 2})
    return k


def glass_garden(k):
    k.path([(29, 51), (29, 44)], 4, {'gravel': 3, 'mossy_cobblestone': 1})
    k.path([(29, 47), (14, 46), (3, 38), (2, 26), (3, 14), (10, 9), (17, 7)], 2, {'gravel': 3, 'coarse_dirt': 1})
    house = {(x, z) for (x, y, z) in k.b.grid if y == 1 and k.get(x, 1, z) in ('stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'white_concrete', 'smooth_quartz')}
    for x in range(59):
        for z in range(52):
            if k.get(x, 0, z) is None and any((x + a, z + b) in house for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if a * a + b * b < 5):
                k.set(x, 0, z, {'mossy_stone_bricks': 2, 'stone_bricks': 1, 'moss_block': 2, 'gravel': 1})
    for x in (23, 35):
        for z in (46, 49):
            k.set(x, 1, z, 'chiseled_quartz_block').set(x, 2, z, 'flower_pot' if z == 49 else BLOOM)
    # One rib of the house all this stands in.
    k.mound(53, 6, 4.6, 2, SOIL, top={'grass_block': 2, 'moss_block': 1})
    k.limb([(53, 0, 6), (55, 12, 5), (54, 23, 7), (50, 33, 10), (43, 41, 14)], 1.9, 1.4, IRON)
    k.limb([(55, 14, 5), (55, 14, 12)], 0.8, 0.5, IRON)
    k.limb([(52, 29, 8), (46, 30, 5)], 0.8, 0.5, IRON)
    for y in range(9, 14):
        for z in range(6, 11 - (y % 3)):
            k.soft(55, y, z, 'glass')
    k.note(48, 1, 9, 'Not Ours', 'White iron, the same as ours. It comes out of the ground here and curves over.', 'I have walked for a day to find the other end. It is still curving.', facing='south')
    k.mound(6, 45, 4.2, 2, SOIL, top={'grass_block': 2, 'moss_block': 1})
    k.limb([(6, 0, 45), (5, 6, 46), (4.6, 11, 45.6)], 1.7, 1.5, IRON)
    k.limb([(11, 1, 47), (18, 1, 49.2)], 1.0, 0.8, IRON)
    k.ground(SOIL, reach=lambda x, z: math.hypot((x - 29) / 30.5, (z - 25) / 27) * (0.92 + 0.08 * math.sin(math.atan2(z - 24, x - 29) * 5 + 2)), edge=4)
    k.wild(0.22, (0, 0, 58, 51), {'short_grass': 6, 'fern': 5, 'azalea': 1, 'white_tulip': 1})
    return k


# the double grove

GX, GZ = 50, 48
LEFT_OAK = {'oak_wood[axis=y]': 5, 'spruce_wood[axis=y]': 1, 'cc:twicebark': 1}
RIGHT_OAK = {'dark_oak_wood[axis=y]': 5, 'cc:twicebark': 2}
LEFT_LEAVES = (GREEN, {GREEN: 4, PALE: 3}, {PALE: 5, GREEN: 1})
RIGHT_LEAVES = (DARK, {DARK: 6, GREEN: 1}, {DARK: 4, BLOOM: 2})


def double_grove(c):
    k = Grove(c.build('overgrowth_double_grove', (101, 66, 97), 'the clearing where two oaks grew into one: they stand sixty paces apart, lean together over the floor and turn round each other until nobody can say which is which. It takes its roots out of the floor to fight. '
                      'The way down is under the last arch of them, and the crew tried to pull the two apart with chains'))
    grove_floor(k)
    grove_oaks(k)
    grove_roots(k)
    grove_climb(k)
    grove_deck(k)
    grove_crown(k)
    grove_hang(k)
    grove_down(k)
    grove_yard(k)
    grove_edge(k)
    k.strings(0.04, 9, floor=26)
    k.lair((GX, 1, GZ), (GX, 1, 13))
    return finish(k)


def grove_floor(k):
    """Two spirals, one of moss and one of grass, that run into each other in the middle."""
    for x in range(101):
        for z in range(97):
            d, a = math.hypot(x - GX, z - GZ), math.atan2(z - GZ, x - GX)
            if d > 26.5:
                continue
            turn = (a / math.tau + d * 0.018) % 1.0
            edge = min(abs(turn - v) for v in (0, 0.5, 1)) * math.tau * max(d, 1)
            if d < 2.6:
                what = 'cc:ringwood'
            elif d < 3.5:
                what = 'cc:twicebark'
            elif edge < 0.8:
                what = 'rooted_dirt'
            else:
                what = {'moss_block': 6, 'cc:seedloam': 1} if turn < 0.5 else {'grass_block': 6, 'moss_block': 1}
            k.set(x, 0, z, what)
    return k


def oak_line(side):
    """The middle of one of the two trunks from its foot to where nobody can tell them apart, for the left one (-1) or the right (1)."""
    marks = [(GX - 33, 4, GZ), (GX - 32.8, 12, GZ), (GX - 29.5, 20.5, GZ - 0.3), (GX - 21, 28.5, GZ - 0.8), (GX - 11, 34, GZ - 0.4)]
    for i in range(8):
        y, a = 37.5 + i * 2.1, math.pi + math.tau * i / 7
        marks.append((GX + 3.5 * math.cos(a), y, GZ + 3.5 * math.sin(a)))
    return [(GX + (GX - x) * side * -1 if side < 0 else GX + (GX - x), y, z if side < 0 else GZ + (GZ - z)) for x, y, z in marks]


def grove_oaks(k):
    lines = {}
    for side, bark in ((1, RIGHT_OAK), (-1, LEFT_OAK)):
        marks = oak_line(side) if side > 0 else [(2 * GX - x, y, 2 * GZ - z) for x, y, z in oak_line(1)]
        k.trunk(marks[0][0], GZ, 0, 9, 7.8, 7.2, fins=7, flare=5.5, high=11, turn=0.4 * side, block=bark)
        path = spline(marks, 10)
        n = len(path) - 1
        lines[side] = path
        for i, (x, y, z) in enumerate(path):
            r = 7.4 - 3.2 * (i / n) ** 0.8
            m = int(r + 1)
            for a in range(round(x) - m, round(x) + m + 1):
                for b in range(round(y) - m, round(y) + m + 1):
                    for d in range(round(z) - m, round(z) + m + 1):
                        if b >= 0 and (a - x) ** 2 + (b - y) ** 2 + (d - z) ** 2 <= (r + 0.35 * math.sin(b * 0.9 + math.atan2(d - z, a - x) * 5)) ** 2:
                            k.set(a, b, d, bark)
    return lines


def grove_roots(k):
    """Roots that rise and dive round the clearing like something swimming."""
    loops = ((198, 226, 9, 1.9), (222, 243, 7, 1.6), (134, 162, 9, 1.9), (112, 137, 8, 1.7), (18, 46, 9, 1.9), (42, 66, 8, 1.7), (-46, -18, 9, 1.9), (-65, -43, 7, 1.6))
    for i, (a0, a1, h, r) in enumerate(loops):
        pts = []
        for j in range(9):
            t = j / 8
            a = math.radians(a0 + (a1 - a0) * t)
            rad = 29.5 + 1.4 * math.sin(t * math.pi + i)
            pts.append((GX + rad * math.cos(a), -0.6 + h * math.sin(math.pi * t) ** 0.8, GZ + rad * math.sin(a)))
        k.limb(pts, r, r * 0.8, LEFT_OAK if 90 < (a0 + a1) / 2 % 360 < 270 else RIGHT_OAK)
    # The south gate: a root from each, crossed over whoever comes in.
    k.limb([(GX - 11, 0, GZ + 29), (GX - 8, 7, GZ + 29.5), (GX, 11.5, GZ + 29), (GX + 6, 8, GZ + 28), (GX + 9, 0, GZ + 27)], 1.9, 1.3, LEFT_OAK)
    k.limb([(GX + 11, 0, GZ + 31), (GX + 8, 7, GZ + 31), (GX, 13, GZ + 30.5), (GX - 6, 9, GZ + 31), (GX - 9, 0, GZ + 32)], 1.9, 1.3, RIGHT_OAK)
    for x in (GX - 3, GX + 3):
        for y in range(10, 14):
            if not k.empty(x, y, GZ + 29):
                break
        k.fill(x, 7, GZ + 29, x, 9, GZ + 29, 'iron_chain[axis=y]').set(x, 6, GZ + 29, 'lantern[hanging=true]')
    for side, cx in ((-1, GX - 33), (1, GX + 33)):
        k.roots(cx, GZ, 10, 11, 17, thick=1.7, turn=0.25, keep=lambda a: side * math.cos(a) > -0.15)  # noqa: B023
    return k


def turned(k, before, change=None):
    """Draws everything that came since a copy of the grid was taken a second time, half a turn round the middle of the clearing."""
    grid, names = k.b.grid, {}
    for (x, y, z), role in [i for i in grid.items() if before.get(i[0]) != i[1]]:
        if role not in names:
            name = k.b.palette[role].replace('minecraft:', '').replace('civilcraft:', 'cc:')
            names[role] = 'air' if role == 'air' else k.r(flip(flip((change or {}).get(name, name)), 'z'))
        k.b.set(2 * GX - x, y, 2 * GZ - z, names[role])
    return k


def back(x):
    """How high the steps on the back of the left oak lie, in halves."""
    return (x + 6) * 2 + 1 if x < 28 else min(79, 68 + round((x - 28) * 1.3))


def grove_climb(k):
    """Each oak is hollow and has a stair in it that comes out on its back. Two crews went up, one in each, and both of them thought they were the first."""
    before = dict(k.b.grid)
    cx = 17
    # The hollow and what closes it where the trunk leans away.
    for y in range(1, 25):
        for x in range(cx - 7, cx + 8):
            for z in range(GZ - 7, GZ + 8):
                d = math.hypot(x - cx, z - GZ)
                if d < 4.85 and y < 21:
                    k.set(x, y, z, 'air')
                elif d < 5.9 and y < 21 and k.empty(x, y, z):
                    k.set(x, y, z, LEFT_OAK)
    k.fill(cx - 4, 0, GZ - 4, cx + 4, 0, GZ + 4, {'stripped_oak_wood[axis=y]': 3, 'cc:ringwood': 2, 'spruce_planks': 1})
    winding(k, cx, GZ, 1.5, 4.5, 1, 21, 'spruce_slab', per=9.55, turn=0.30, clear=3, stringer='stripped_spruce_wood[axis=y]')
    for y in range(1, 24):
        for x, z in ((cx, GZ), (cx + 1, GZ), (cx - 1, GZ), (cx, GZ + 1), (cx, GZ - 1)):
            k.set(x, y, z, 'cc:ringwood' if y % 5 else 'stripped_oak_wood[axis=y]')
    for y, a in ((4, 0.05), (9, 0.55), (13, 0.05), (18, 0.6)):
        k.set(cx + math.cos(a * math.tau), y, GZ + math.sin(a * math.tau), 'lantern')
    # The crack at its foot, round the corner from the clearing.
    k.air(cx - 1, 1, GZ + 4, cx + 1, 3, GZ + 15).air(cx, 4, GZ + 4, cx, 4, GZ + 15).fill(cx - 1, 0, GZ + 5, cx + 1, 0, GZ + 15, {'spruce_planks': 3, 'coarse_dirt': 1})
    for x in (cx - 2, cx + 2):
        k.fill(x, 0, GZ + 10, x, 4, GZ + 10, FRAME + '[axis=y]')
    k.fill(cx - 3, 5, GZ + 10, cx + 3, 5, GZ + 10, FRAME + '[axis=x]').air(cx - 1, 1, GZ + 10, cx + 1, 4, GZ + 10).set(cx - 2, 4, GZ + 11, 'spruce_fence').set(cx + 2, 4, GZ + 11, 'spruce_fence')
    k.set(cx - 2, 3, GZ + 11, 'lantern[hanging=true]').set(cx + 2, 3, GZ + 11, 'lantern[hanging=true]')
    # Two holes to look out of, one of them on the clearing.
    k.air(cx + 4, 13, GZ, cx + 11, 14, GZ + 1).air(cx - 9, 9, GZ - 1, cx - 4, 10, GZ - 1)
    # The outlook where the stair comes out, over the way the crews came.
    for x in range(6, 14):
        for z in range(GZ - 5, GZ + 6):
            d = math.hypot((x - 14) * 0.8, z - GZ)
            if d < 5.6:
                k.set(x, 21, z, BOARDS).air(x, 22, z, x, 25, z)
                if d > 4.6 and x < 13:
                    k.set(x, 22, z, 'spruce_fence')
    for z in (GZ - 3, GZ + 3):
        k.line((9, 20, z), (13, 16, z), 'stripped_spruce_log[axis=y]')
    k.set(7, 22, GZ, 'spruce_fence').set(7, 23, GZ, 'lantern')
    # The steps up its back, cut into the bark.
    for x in range(14, 38):
        h = back(x)
        y = h // 2
        for z in range(GZ - 1, GZ + 2):
            if x < 16:
                k.air(x, 22, z, x, 26, z)
                continue
            for u in range(y - 2, y):
                k.set(x, u, z, 'stripped_spruce_wood[axis=y]')
            k.set(x, y, z, 'spruce_stairs[facing=east]' if x < 28 else 'spruce_slab[type=%s]' % ('top' if h % 2 else 'bottom'))
            k.air(x, y + 1, z, x, y + 5, z)
        k.reserve(x, y, GZ - 3, x, y + 6, GZ + 3)
        if x % 4 == 0 and x > 18:
            for z in (GZ - 2, GZ + 2):
                top = next((u for u in range(y + 6, y - 4, -1) if not k.empty(x, u, z)), y)
                k.fill(x, top + 1, z, x, max(top + 1, y + 2), z, 'spruce_fence')
                if x % 8 == 0:
                    k.set(x, max(top + 1, y + 2) + 1, z, 'lantern')
    k.reserve(4, 20, GZ - 7, 16, 30, GZ + 7)
    # The ropes that were to pull the two apart, and what pulled.
    for z, foot in ((GZ - 5, 26), (GZ + 5, 70)):
        k.cable((23, 27, z), (4, 3, foot), 1, 'polished_blackstone_wall')
        k.fill(22, 26, z, 24, 28, z, {'iron_block': 1, 'light_gray_concrete': 1})
        for i in range(34):
            t = i / 33
            k.reserve(round(23 - 19 * t) - 1, round(27 - 24 * t) - 2, round(z + (foot - z) * t) - 1, round(23 - 19 * t) + 1, round(27 - 24 * t) + 1, round(z + (foot - z) * t) + 1)
        winch(k, 4, foot)
    turned(k, before)
    return k


def winch(k, x, z):
    """A drum on a frame with a wheel at each end, held down with logs."""
    k.fill(x - 2, 0, z - 4, x + 2, 0, z + 4, {'coarse_dirt': 3, 'spruce_planks': 1})
    for s in (-2, 2):
        k.fill(x - 1, 1, z + s, x - 1, 2, z + s, 'spruce_fence').fill(x + 1, 1, z + s, x + 1, 2, z + s, 'spruce_fence').fill(x - 1, 3, z + s, x + 1, 3, z + s, 'stripped_spruce_log[axis=x]')
    k.fill(x, 3, z - 2, x, 3, z + 2, 'stripped_oak_log[axis=z]').fill(x, 2, z - 1, x, 4, z + 1, 'polished_blackstone').fill(x - 1, 3, z - 1, x + 1, 3, z + 1, 'polished_blackstone')
    for s in (-3, 3):
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2), (2, 0), (-2, 0)):
            k.set(x + a, 3 + b, z + s, 'spruce_fence' if abs(a) + abs(b) == 1 else 'stripped_spruce_log[axis=z]')
        k.set(x, 3, z + s, 'stripped_oak_log[axis=z]')
    return k


def grove_deck(k):
    """Where the two become one there is a floor hung from the boughs, and a cut from either side that met in the middle."""
    wood = {'spruce_planks': 5, 'oak_planks': 1, 'stripped_spruce_wood[axis=x]': 1}
    for x in range(GX - 14, GX + 15):
        for z in range(GZ - 14, GZ + 15):
            d = math.hypot(x - GX, z - GZ)
            way = abs(z - GZ) < 2 and d > 11
            if 8.2 < d < 12.7 and not (d > 11.6 and abs(x - GX) < 8 and math.sin(x * 2.1 + z * 1.3) > 0.8):
                k.set(x, 39, z, wood).air(x, 40, z, x, 44, z)
            elif d <= 8.2 and k.empty(x, 39, z):
                k.set(x, 39, z, wood)
            if 11.7 < d < 12.7 and not way and not k.empty(x, 39, z):
                k.set(x, 40, z, 'spruce_fence')
    k.reserve(GX - 13, 39, GZ - 13, GX + 13, 46, GZ + 13)
    cut = {'cc:ringwood': 3, 'stripped_oak_wood[axis=y]': 2}
    hole = set()
    for s in (-1, 1):
        for n in range(0, 11):
            half, high = 1 + n * 0.22, 2.6 + n * 0.36
            for x in range(GX - 4, GX + 5):
                for y in range(40, 47):
                    if abs(x - GX) <= half and y - 40 <= high:
                        hole.add((x, y, GZ + s * n))
    hole |= {(x, y, z) for x in range(GX - 3, GX + 4) for z in range(GZ - 2, GZ + 3) for y in range(40, 44) if math.hypot(x - GX, z - GZ) < 3.2}
    for x, y, z in hole:
        k.set(x, y, z, 'air')
    for x, y, z in hole:
        for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            at = (x + a, y + b, z + c)
            if at not in hole and not k.empty(*at) and math.hypot(at[0] - GX, at[2] - GZ) < 8.6:
                k.set(*at, cut)
    # The two hearts.
    for s, one, two in ((-1, 'stripped_oak_wood[axis=y]', 'cc:ringwood'), (1, 'stripped_dark_oak_wood[axis=y]', 'cc:ringwood')):
        for x in range(-1, 2):
            for z in range(-1, 2):
                k.set(GX + x, 39, GZ + s * 2 + z, two if x or z else one)
    return k


def grove_hang(k):
    """What the floor hangs on, and lamps on long chains under it."""
    for i in range(12):
        a = math.tau * i / 12 + 0.2
        x, z = round(GX + 11.6 * math.cos(a)), round(GZ + 11.6 * math.sin(a))
        top = next((y for y in range(41, 60) if not k.empty(x, y, z)), None)
        if top and not k.empty(x, 39, z) and not (abs(z - GZ) < 3):
            k.fill(x, 40, z, x, top - 1, z, 'iron_chain[axis=y]')
    for a, n in ((0.9, 5), (2.3, 8), (4.0, 6), (5.4, 9)):
        x, z = round(GX + 10 * math.cos(a)), round(GZ + 10 * math.sin(a))
        k.fill(x, 38 - n, z, x, 38, z, 'iron_chain[axis=y]').set(x, 37 - n, z, 'lantern[hanging=true]')
    # South, where the first order was carried out. North, where the second one was.
    for s in (1, -1):
        at = lambda x, z: (GX + s * x, 40, GZ + s * z)  # noqa: B023,E731
        west, east = ('west', 'east') if s > 0 else ('east', 'west')
        k.set(*at(-5, 10), 'barrel[facing=up]').set(*at(-6, 9), 'spruce_stairs[facing=%s]' % ('north' if s > 0 else 'south'))
        k.set(GX - 5 * s, 41, GZ + 10 * s, 'candle[candles=2,lit=true]')
        k.set(*at(5, 9), 'grindstone[face=floor,facing=%s]' % west).set(*at(6, 9), 'crafting_table')
        k.fill(GX + 7 * s, 40, GZ + 7 * s, GX + 8 * s, 40, GZ + 7 * s, 'stripped_oak_log[axis=x]')
        # Wedges as long as a man, driven in as far as they would go.
        for x, y, z, l in ((-3, 46, 8, 3), (3, 47, 7, 3), (0, 48, 8, 2)):
            for n in range(l):
                k.set(GX + s * x, y, GZ + s * (z + n), 'red_concrete' if n == l - 1 else 'smooth_stone')
    k.loot(GX + 2, 40, GZ, 'west').loot(GX - 2, 40, GZ, 'east', kind='barrel')
    k.note(GX - 2, 40, GZ + 6, 'Heartwood', 'We cut in to the middle to count the rings.', 'There are two middles.', facing='east')
    k.note(GX - 6, 40, GZ - 9, 'From the Fork', 'We climbed the left one to see where the right one starts.', 'It starts on the left.', facing='north')
    k.note(9, 22, GZ + 2, 'The Other Crew', 'There is a crew up the other tree. They wave when we wave.', 'We have stopped waving. So have they.', facing='west')
    return k


def grove_crown(k):
    """Pale leaves from the one and dark from the other, and a line down the middle where they argue."""
    top = (GX, 51, GZ)
    for i in range(12):
        a = math.tau * i / 12 + 0.2
        far, up = 19 + 4 * math.sin(i * 2.3), 5 + 2.5 * math.sin(i * 1.7)
        left = math.cos(a) < 0
        at = lambda s, h: (GX + math.cos(a) * s, top[1] + h, GZ + math.sin(a) * s)  # noqa: B023,E731
        k.limb([at(1.5, -3), at(far * 0.45, -1), at(far * 0.75, up * 0.5), at(far, up)], 2.0, 0.7, LEFT_OAK if left else RIGHT_OAK)
        leaves = LEFT_LEAVES if left else RIGHT_LEAVES
        k.crown([at(far + 1, up + 0.5) + (6.4,), at(far * 0.7, up * 0.5 + 3.5) + (5.6,), at(far * 0.42, 6 + 2 * math.sin(i)) + (5.4,)], kinds=leaves)
    k.crown([(GX - 5, 60, GZ - 2, 5.4)], kinds=LEFT_LEAVES)
    k.crown([(GX + 5, 60, GZ + 2, 5.4)], kinds=RIGHT_LEAVES)
    # Lower boughs on the outer side of each, so that they do not fall over.
    for side, bark, leaves in ((-1, LEFT_OAK, LEFT_LEAVES), (1, RIGHT_OAK, RIGHT_LEAVES)):
        for a, y, far, up in ((0.75, 17, 13, 5), (-0.8, 19, 13, 8), (1.5, 25, 12, 6), (-1.6, 24, 13, 4)):
            x0 = GX + side * (32 if y < 21 else 28)
            at = lambda s, h: (x0 + side * math.cos(a) * s, y + h, GZ + math.sin(a) * s)  # noqa: B023,E731
            k.limb([at(3, -2), at(far * 0.55, up * 0.3), at(far, up)], 1.8, 0.7, bark)
            k.crown([at(far + 0.5, up + 0.5) + (5.2,), at(far * 0.7, up + 1.5) + (4.2,)], kinds=leaves)
    return k


def young(k, x, z, h, turn, first=LEFT_OAK, second=RIGHT_OAK):
    """The same two trees again, years ago."""
    c, s = math.cos(turn), math.sin(turn)
    for side, bark, leaves in ((-1, first, LEFT_LEAVES), (1, second, RIGHT_LEAVES)):
        at = lambda d, y, q=0: (x + c * d * side - s * q * side, y, z + s * d * side + c * q * side)  # noqa: B023,E731
        k.limb([at(h * 0.42, 0), at(h * 0.36, h * 0.4), at(0.9, h * 0.72, 0.8), at(-h * 0.2, h)], 1.1, 0.5, bark)
        k.crown([at(-h * 0.26, h + 0.5) + (h * 0.33,), at(-h * 0.02, h + 1.5) + (h * 0.27,)], kinds=leaves)
    return k


def grove_down(k):
    """A bank at the far side that two roots hold in their fingers. There is a dark mouth in it."""
    cx, cz = GX, 9
    for x in range(cx - 16, cx + 17):
        for z in range(0, 21):
            for y in range(0, 15):
                wob = 0.7 * math.sin(x * 0.7) * math.sin(z * 0.9 + 1)
                out = math.sqrt(((x - cx) / (14.5 + wob)) ** 2 + (y / 13.0) ** 2 + ((z - cz) / (9.4 + wob * 0.5)) ** 2)
                hall = math.sqrt(((x - cx) / 6.4) ** 2 + (max(0, y - 1) / 8.6) ** 2 + ((z - 14) / 8.0) ** 2)
                if out > 1:
                    continue
                if hall < 1 and y > 0:
                    k.set(x, y, z, 'air')
                elif y == 0:
                    k.set(x, y, z, {'cc:ringwood': 2, 'rooted_dirt': 2, 'moss_block': 1} if hall < 1.05 else SOIL)
                else:
                    k.set(x, y, z, {'rooted_dirt': 4, 'cc:twicebark': 2, 'coarse_dirt': 1} if hall < 1.22 else {'grass_block': 3, 'moss_block': 2} if k.b.grid.get((x, y + 1, z)) is None and math.sqrt(((x - cx) / 14.5) ** 2 + ((y + 1) / 13.0) ** 2 + ((z - cz) / 9.4) ** 2) > 1 else {'dirt': 3, 'coarse_dirt': 1, 'rooted_dirt': 1})
    # The fingers: from either side over the mouth and down behind it.
    for s, bark in ((-1, LEFT_OAK), (1, RIGHT_OAK)):
        k.limb([(cx + s * 14, 0, 24), (cx + s * 11, 7, 20.5), (cx + s * 3, 11.5, 19), (cx - s * 5, 12.5, 14), (cx - s * 11, 8, 8), (cx - s * 14, 0, 3)], 2.0, 1.1, bark)
        k.limb([(cx + s * 9, 0, 21), (cx + s * 8.4, 6, 19.6), (cx + s * 7, 10, 17), (cx + s * 7.5, 11.5, 10), (cx + s * 6, 9, 2)], 1.3, 0.8, bark)
        k.limb([(cx + s * 15, 6, 12), (cx + s * 11, 9.5, 12), (cx + s * 5, 13, 9), (cx, 13.6, 5)], 1.2, 0.7, bark)
    k.air(cx - 4, 1, 12, cx + 4, 7, 24).air(cx - 3, 8, 13, cx + 3, 8, 20)
    for x in (cx - 5, cx + 5):
        k.set(x, 1, 18, FRAME + '[axis=y]').set(x, 2, 18, FRAME + '[axis=y]').set(x, 3, 18, 'lantern')
    k.loot(cx - 5, 1, 14, 'east').loot(cx + 5, 1, 14, 'west', kind='barrel')
    k.set(cx - 5, 0, 14, 'rooted_dirt').set(cx + 5, 0, 14, 'rooted_dirt').set(cx - 5, 2, 14, 'air').set(cx + 5, 2, 14, 'air')
    k.path([(cx, 22), (cx, 18)], 5, {'coarse_dirt': 2, 'rooted_dirt': 1, 'moss_block': 1})
    young(k, cx, 8, 11, 0.5)
    return k


def grove_yard(k):
    """What the crews left at the gate: an order board, and a stack of logs that was one stack when they went to bed."""
    for s in (-1, 1):
        x = GX + s * 17
        for y, n in ((1, 5), (2, 4), (3, 3), (4, 2)):
            for i in range(n):
                k.fill(x - 3, y, 84 + i + y // 2, x + 3, y, 84 + i + y // 2, ('oak_log' if (i + y) % 3 else 'dark_oak_log') + '[axis=x]')
        k.fill(x - 4, 0, 83, x + 4, 0, 90, {'coarse_dirt': 3, 'podzol': 2, 'rooted_dirt': 1})
        if s > 0:
            k.crown([(x + 1, 6, 86, 2.6), (x - 3, 4, 87, 1.9)], kinds=LEFT_LEAVES)
            k.set(x - 2, 3, 84, 'oak_leaves[persistent=true]')
        else:
            k.set(x + 5, 1, 86, 'stripped_oak_log[axis=y]').set(x + 6, 1, 88, 'stripped_oak_log[axis=y]').set(x + 6, 2, 88, 'spruce_pressure_plate')
    # The board.
    for x in (GX - 8, GX - 4):
        k.fill(x, 0, 80, x, 5, 80, FRAME + '[axis=y]')
    k.fill(GX - 7, 2, 80, GX - 5, 4, 80, 'spruce_planks').fill(GX - 9, 6, 80, GX - 3, 6, 80, 'dark_oak_slab[type=bottom]').fill(GX - 8, 5, 80, GX - 4, 5, 80, 'dark_oak_planks')
    k.fill(GX - 9, 5, 81, GX - 3, 5, 81, 'dark_oak_stairs[facing=north]').set(GX - 6, 4, 81, 'lantern[hanging=true]')
    k.note(GX - 6, 1, 81, 'Felling Order', 'Fell the big oak in the clearing.\n\nIt is the source.', 'Second order.\n\nFell the other big oak in the clearing.', 'Third order.\n\nThere is only one oak. Fell it twice.', facing='south')
    # Axes that did not last, and what they were sharpened on.
    k.set(GX + 6, 1, 81, 'grindstone[face=floor,facing=south]').set(GX + 8, 1, 81, 'barrel[facing=up]').set(GX + 8, 1, 82, 'barrel[facing=south]').set(GX + 7, 1, 83, 'spruce_slab[type=bottom]')
    k.stand(GX + 5, 1, 83, 160, 'leather')
    return k


def grove_edge(k):
    k.path([(50, 96), (50, 72)], 5, {'dirt_path': 3, 'coarse_dirt': 1, 'moss_block': 1})
    k.path([(48, 82), (34, 78), (20, 70), (17, 64)], 2, {'dirt_path': 3, 'coarse_dirt': 1, 'moss_block': 1})
    k.path([(52, 14), (66, 18), (80, 26), (83, 33)], 2, {'dirt_path': 3, 'coarse_dirt': 1, 'moss_block': 1})
    for x, z, h, turn in ((8, 82, 10, 0.4), (92, 84, 9, 2.0), (90, 10, 11, 1.1), (12, 12, 10, 2.6), (30, 92, 8, 0.1), (72, 93, 9, 1.4), (28, 5, 8, 0.9)):
        young(k, x, z, h, turn)
    k.ground(SOIL, reach=lambda x, z: math.hypot((x - GX) / 51, (z - GZ) / 49) * (0.93 + 0.07 * math.sin(math.atan2(z - GZ, x - GX) * 6 + 1)), edge=5)
    k.scatter(27, 25, 73, 71, 1, {'moss_carpet': 3, 'short_grass': 2}, 0.08, ('moss_block', 'grass_block'))
    return k


# the mowing machine

MZ = 22
RED = {'red_concrete': 8, 'red_wool': 1, 'red_terracotta': 2}
BLACK = {'black_concrete': 4, 'gray_concrete': 2, 'polished_blackstone': 1}
TUBE = {'light_gray_concrete': 4, 'iron_block': 1, 'andesite': 1}
CANVAS = {'white_wool': 6, 'light_gray_wool': 1, 'mushroom_stem': 1}
CLIPPINGS = {'moss_block': 4, 'hay_block[axis=x]': 2, 'dried_kelp_block': 1, 'green_wool': 1}


def mower(c):
    k = Grove(c.build('overgrowth_mower', (80, 36, 45), 'the Division sent a mowing machine because everything here grew twice. Three offices each doubled it to be on the safe side. It mowed one strip, met a hedge that had not been there in the morning and still stands in it. '
                      'Its crew lived in the bag'))
    mower_strip(k, range(0, 50))
    mower_deck(k)
    mower_wheels(k)
    mower_engine(k)
    mower_bag(k)
    mower_handle(k)
    mower_under(k)
    mower_room(k)
    mower_things(k)
    shove(k, 18)
    mower_strip(k, range(0, 19), 9)
    mower_hedge(k)
    mower_land(k)
    k.strings(0.03, 5, (54, 6, 0, 79, 35, 44), floor=6)
    return finish(k)


def shove(k, dx):
    """Moves everything drawn so far along x, notes and chests with it, and with it the room kept free of leaves."""
    b = k.b
    b.grid = {(x + dx, y, z): role for (x, y, z), role in b.grid.items() if 0 <= x + dx < b.size[0]}
    for each in b.loots + b.notes + b.stands:
        each['pos'][0] += dx
    k.free = {(x + dx, y, z) for x, y, z in k.free}
    return k


def mower_strip(k, run, fade=0):
    """One strip as wide as the machine, in two shades."""
    for x in run:
        for z in range(MZ - 13, MZ + 14):
            if x < fade and k.rng.random() < (fade - x) * 0.1:
                continue
            k.set(x, 0, z, {'moss_block': 9, 'cc:seedloam': 1} if ((z - MZ + 13) // 5) % 2 else {'grass_block': 9, 'cc:seedloam': 1})
            if x < 18 and k.rng.random() < 0.05 + 0.035 * max(0, 14 - x):
                k.set(x, 1, z, 'short_grass')
    return k


def mower_land(k):
    """What it was sent for, on both sides of the strip, and what they kept the line with."""
    edge = lambda x, z: 1.25 if z in (0, 44) else 0.5 + 0.5 * abs(z - MZ) / 22 + (0.45 if x > 75 or x < 3 else 0) * (0.6 + 0.4 * math.sin(z * 0.7 + x))  # noqa: E731
    k.ground(SOIL, reach=edge, edge=4)
    for x, z, h, turn in ((9, 4, 8, 0.4), (24, 41, 8, 1.9), (45, 3, 7, 1.0)):
        young(k, x, z, h, turn)
    k.crown([(3, 1, 39, 3.0), (15, 1, 41, 2.6), (34, 1, 41, 2.8), (21, 1, 3, 2.9), (32, 1, 2, 2.6), (3, 1, 6, 2.4)], rough=0.4)
    for x in range(1, 78):
        for z in list(range(1, MZ - 13)) + list(range(MZ + 14, 44)):
            if k.get(x, 0, z) not in ('grass_block', 'moss_block') or not k.empty(x, 1, z) or not k.empty(x, 2, z):
                continue
            near = min(abs(z - (MZ - 14)), abs(z - (MZ + 14)))
            roll = k.rng.random()
            if near < 5 and roll < 0.66:
                tall = 'large_fern' if k.rng.random() < 0.35 else 'tall_grass'
                k.set(x, 1, z, tall + '[half=lower]').set(x, 2, z, tall + '[half=upper]')
            elif roll < 0.4:
                k.set(x, 1, z, {'short_grass': 4, 'fern': 3, 'azalea': 1, 'oxeye_daisy': 1})
    # Heaps of what it cut, and the pegs that kept it straight.
    for x, z, r in ((6, MZ + 9, 2.2), (13, MZ - 9, 2.6)):
        k.mound(x, z, r, 2, CLIPPINGS, top=CLIPPINGS)
    for z in (MZ - 12, MZ + 12):
        for x in (2, 9, 16):
            if not k.empty(x, 0, z):
                k.set(x, 1, z, 'birch_fence').set(x, 2, z, 'red_carpet')
    cart(k, 11, 1, MZ + 6, 'west', 'spruce', ['hay_block[axis=x]', 'moss_block'])
    return k


def deck_top(x, z):
    """How high the red shell is over a place, or None beside it."""
    e = (abs((x - 34.5) / 12.4) ** 3.2 + abs((z - MZ) / 11.4) ** 3.2) ** (1 / 3.2)
    return None if e > 1 else (8 if e < 0.86 else 8 - 4.4 * ((e - 0.86) / 0.14) ** 2, e)


def mower_deck(k):
    for x in range(20, 49):
        for z in range(MZ - 13, MZ + 14):
            at = deck_top(x, z)
            if not at:
                continue
            h, e = at
            for y in range(1, 9):
                if y <= h + 0.3 and y >= 2 and (y > h - 1.25 or e > 0.91):
                    k.set(x, y, z, 'light_gray_concrete' if y == 2 and e > 0.91 else RED)
                elif y < h:
                    k.set(x, y, z, 'air')
    # A raised ring round the engine, bolts, and the yellow plate nobody minded.
    for x in range(26, 45):
        for z in range(MZ - 9, MZ + 10):
            d = max(abs(x - 35), abs(z - MZ))
            if d == 8 and not (x < 29 and abs(z - MZ) < 3):
                k.set(x, 9, z, 'red_nether_brick_slab[type=bottom]')
    for x, z in ((27, MZ - 7), (27, MZ + 7), (43, MZ - 7), (43, MZ + 7)):
        k.set(x, 9, z, 'polished_andesite').set(x, 10, z, 'polished_andesite_slab[type=bottom]')
    return k


def mower_wheels(k):
    for cx, r in ((26, 7), (43, 5)):
        for s in (-1, 1):
            z0 = MZ + s * 13
            for w in range(4):
                z = z0 + s * w
                for x in range(cx - r - 1, cx + r + 2):
                    for y in range(0, 2 * r + 3):
                        d = math.hypot(x - cx, y - r - 0.5)
                        if d > r + 0.45 or y < 1:
                            continue
                        if d > r - 1.7:
                            tread = d > r - 0.5 and int(math.atan2(y - r - 0.5, x - cx) / math.tau * (r * 4) + (w if s > 0 else -w) * 0.5 + 99) % 2
                            if d > r - 0.5 and w in (0, 3) and tread:
                                continue
                            k.set(x, y, z, {'black_concrete': 3, 'black_wool': 2, 'coal_block': 1})
                        elif w in (1, 2) or d < 1.6:
                            spoke = d < 1.6 or abs(math.sin(math.atan2(y - r - 0.5, x - cx) * 2.5)) < 0.42
                            k.set(x, y, z, 'white_concrete' if spoke or w == 1 else 'light_gray_concrete')
                        elif d > r - 2.6:
                            k.set(x, y, z, 'white_concrete')
            k.set(cx, r, z0 + s * 4, 'yellow_concrete').set(cx, r + 1, z0 + s * 4, 'yellow_concrete')
            k.fill(cx, r, z0 - s * 3, cx, r + 1, z0 - s, 'iron_block')
    return k


def mower_engine(k):
    """A block with fins to cool it, the round cover with the cord in it, the tank and the exhaust."""
    x0, x1, z0, z1 = 29, 41, MZ - 6, MZ + 6
    for y in range(9, 16):
        out = 1 if y % 2 == 0 else 0
        k.fill(x0 - out, y, z0 - out, x1 + out, y, z1 + out, 'smooth_stone_slab[type=bottom]' if out else BLACK)
        if out:
            k.fill(x0, y, z0, x1, y, z1, BLACK)
    k.air(x0 + 1, 9, z0 + 1, x1 - 1, 14, z1 - 1)
    for y in (16, 17, 18):
        k.disc(35, y, MZ, 6.6, BLACK)
        for i in range(24):
            if i % 2 and y == 17:
                a = math.tau * i / 24
                k.set(35 + 6.4 * math.cos(a), y, MZ + 6.4 * math.sin(a), 'iron_bars')
    for y, r in ((19, 6.0), (20, 5.0), (21, 3.4)):
        k.disc(35, y, MZ, r, RED)
    k.disc(35, 22, MZ, 1.6, 'white_concrete')
    for i in range(8):
        a = math.tau * i / 8
        k.set(35 + 4.6 * math.cos(a), 20, MZ + 4.6 * math.sin(a), 'black_concrete')
    # The tank, on the cold side, with its cap.
    for x in range(30, 41):
        for y in range(11, 17):
            for z in range(MZ - 11, MZ - 6):
                if (abs(x - 35) / 5.6) ** 4 + (abs(y - 13.4) / 3.0) ** 4 + (abs(z - MZ + 8.6) / 2.7) ** 4 <= 1:
                    k.set(x, y, z, {'yellow_concrete': 5, 'yellow_wool': 1})
    k.fill(34, 17, MZ - 9, 36, 17, MZ - 9, 'black_concrete').fill(35, 17, MZ - 10, 35, 17, MZ - 8, 'black_concrete')
    k.pipe([(35, 10, MZ - 8), (35, 9, MZ - 8)], 'waxed_cut_copper')
    # The exhaust, on the other.
    for x in range(34, 44):
        for y in range(10, 15):
            for z in range(MZ + 8, MZ + 13):
                d = math.hypot(y - 12, z - MZ - 10)
                if d < 2.4:
                    k.set(x, y, z, {'light_gray_concrete': 3, 'andesite': 2, 'exposed_copper': 1} if x % 3 else 'gray_concrete')
    k.fill(37, 12, MZ + 7, 38, 12, MZ + 8, 'gray_concrete').set(34, 12, MZ + 10, 'air').set(35, 12, MZ + 10, 'coal_block')
    return k


def mower_bag(k):
    """The bag for the clippings: canvas with red piping, sagging at the bottom, its flap up on two poles."""
    def inside(x, y, z):
        top = min(11.4 - 0.12 * (22 - x) - 0.35 * max(0, abs(z - MZ) - 6), 31.4 - x)
        low = 0
        e = (abs((x - 15) / 8.6) ** 4 + abs((z - MZ) / 9.6) ** 4) ** 0.25
        return low <= y <= top and e <= 1 - 0.04 * max(0, y - 8)
    body = cells((5, 0, MZ - 11, 24, 13, MZ + 11), inside)
    skin = shell(body)
    for x, y, z in body:
        if y == 0:
            k.set(x, y, z, {'moss_block': 4, 'lime_wool': 1, 'green_wool': 1, 'hay_block[axis=x]': 1})
        elif (x, y, z) in skin:
            seam = x in (11, 18) or not inside(x, y + 1, z) and any(not inside(x + a, y - 1, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            k.set(x, y, z, 'red_wool' if seam else CANVAS if y > 2 else {'lime_wool': 1, 'green_wool': 1, 'white_wool': 2})
        else:
            k.set(x, y, z, 'air')
    for s, way in ((1, 'south'), (-1, 'north')):
        k.fill(12, 2, MZ + 10 * s, 17, 7, MZ + 10 * s, 'red_wool').fill(12, 3, MZ + 10 * s, 17, 6, MZ + 10 * s, CANVAS).fill(12, 8, MZ + 10 * s, 17, 8, MZ + 10 * s, 'red_nether_brick_slab[type=bottom]')
        for i, row in enumerate(('1001', '1111', '1001', '1001')):
            for j, dot in enumerate(row):
                if dot == '1':
                    k.set(13 + j, 6 - i, MZ + 10 * s, 'black_wool')
    # The flap.
    k.air(5, 1, MZ - 4, 8, 6, MZ + 4)
    for x in range(1, 8):
        y = 7 + (x < 3)
        k.fill(x, y, MZ - 4, x, y, MZ + 4, 'red_wool' if x in (1, 7) else CANVAS)
    k.fill(7, 7, MZ - 4, 7, 7, MZ + 4, 'red_wool')
    for z in (MZ - 4, MZ + 4):
        k.fill(1, 1, z, 1, 7, z, 'spruce_fence')
    # The mouth into the machine.
    k.air(21, 1, MZ - 2, 26, 4, MZ + 2)
    for z in (MZ - 3, MZ + 3):
        k.fill(23, 1, z, 24, 5, z, 'gray_concrete')
    k.fill(23, 5, MZ - 3, 24, 5, MZ + 3, 'gray_concrete')
    return k


def mower_handle(k):
    """Two tubes and a grip as thick as a tree, and the gangway the crew hung between them, up to where they steered."""
    for s in (-1, 1):
        k.limb([(29, 8, MZ + 10 * s), (24, 10, MZ + 10 * s), (14, 18.4, MZ + 9 * s), (6, 25.4, MZ + 9 * s), (2, 28.4, MZ + 9 * s)], 1.15, 1.15, TUBE)
        k.set(25, 11, MZ + 10 * s, 'yellow_concrete').fill(24, 12, MZ + 10 * s, 26, 12, MZ + 10 * s, 'yellow_concrete')
    for z in range(MZ - 10, MZ + 11):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if abs(a) + abs(b) < 2:
                    k.set(2 + a, 28 + b, z, TUBE if abs(z - MZ) < 2 or abs(z - MZ) > 9 else {'black_wool': 3, 'black_concrete': 1})
    k.fill(3, 31, MZ - 8, 3, 31, MZ + 8, 'red_concrete').fill(3, 30, MZ - 8, 3, 30, MZ - 8, 'red_concrete').fill(3, 30, MZ + 8, 3, 30, MZ + 8, 'red_concrete')
    # The cross tubes and the gangway.
    k.fill(15, 16, MZ - 9, 15, 16, MZ + 9, TUBE).fill(7, 23, MZ - 9, 7, 23, MZ + 9, TUBE).fill(3, 23, MZ - 9, 3, 23, MZ + 9, TUBE)
    for s in (-1, 1):
        k.fill(15, 17, MZ + 9 * s, 15, 17, MZ + 9 * s, TUBE)
        k.fill(3, 24, MZ + 9 * s, 3, 27, MZ + 9 * s, 'iron_chain[axis=y]').fill(7, 24, MZ + 9 * s, 7, 24, MZ + 9 * s, TUBE)
    k.fill(14, 17, MZ - 2, 16, 17, MZ + 2, BOARDS)
    k.flight(24, 9, MZ + 1, 'west', 8, 3, 'spruce_stairs', under=None)
    k.fill(14, 16, MZ - 2, 16, 16, MZ + 2, BOARDS).air(14, 17, MZ - 2, 16, 21, MZ + 2)
    k.flight(13, 17, MZ + 1, 'west', 7, 3, 'spruce_stairs', under=None)
    for s in (-2, 2):
        for x in range(8, 25):
            y = 9 + (24 - x) if x > 16 else 16 if x > 13 else 17 + (13 - x)
            k.set(x, y, MZ + s, 'stripped_spruce_wood[axis=y]').set(x, y + 1, MZ + s, 'spruce_fence')
            if x in (24, 14, 8):
                k.set(x, y + 2, MZ + s, 'spruce_fence').set(x, y + 3, MZ + s, 'lantern')
    # Where they steered: a floor from tube to tube.
    k.fill(2, 24, MZ - 8, 6, 24, MZ + 8, BOARDS).air(4, 25, MZ - 7, 6, 28, MZ + 7).air(2, 25, MZ - 8, 3, 26, MZ + 8)
    k.fill(7, 24, MZ - 8, 7, 24, MZ - 3, BOARDS).fill(7, 24, MZ + 3, 7, 24, MZ + 8, BOARDS)
    k.fill(7, 25, MZ - 8, 7, 25, MZ - 3, 'spruce_fence').fill(7, 25, MZ + 3, 7, 25, MZ + 8, 'spruce_fence').fill(1, 25, MZ - 8, 1, 25, MZ + 8, 'spruce_fence').fill(1, 24, MZ - 8, 1, 24, MZ + 8, 'stripped_spruce_log[axis=z]')
    for s in (-9, 9):
        k.fill(2, 25, MZ + s, 2, 25, MZ + s, 'spruce_fence').fill(4, 25, MZ + s, 6, 25, MZ + s, 'spruce_fence').fill(2, 24, MZ + s, 6, 24, MZ + s, 'stripped_spruce_log[axis=x]')
    return k


def mower_under(k):
    """Under the shell: the blade, the hub, and what jammed them."""
    cx = 35
    k.disc(cx, 0, MZ, 9.6, {'moss_block': 3, 'coarse_dirt': 2, 'hay_block[axis=x]': 1})
    for n in range(-9, 10):
        a = 0.45
        for w in (-1, 0, 1):
            x, z = cx + n * math.cos(a) - w * math.sin(a), MZ + n * math.sin(a) + w * math.cos(a)
            k.set(x, 5, z, {'iron_block': 4, 'smooth_stone': 2, 'light_gray_concrete': 1})
            if abs(n) > 6 and w == (1 if n > 0 else -1):
                k.set(x, 6, z, 'iron_block')
    k.disc(cx, 5, MZ, 1.6, 'polished_deepslate').disc(cx, 6, MZ, 1.6, 'polished_deepslate').disc(cx, 4, MZ, 1.6, 'smooth_stone').set(cx, 3, MZ, 'stone_brick_wall')
    k.disc(cx, 7, MZ, 1.6, 'polished_deepslate')
    # Wood in the works, as thick as the blade is wide.
    k.limb([(44, 1, MZ + 4), (41, 3, MZ + 3.5), (38, 4.6, MZ + 3.4), (36, 6, MZ + 5)], 1.0, 0.7)
    k.limb([(45, 1, MZ - 4), (42, 4, MZ - 3), (39, 6, MZ - 3)], 1.0, 0.7)
    k.scatter(25, MZ - 9, 45, MZ + 9, 1, {'moss_carpet': 4, 'short_grass': 1, 'leaf_litter[segment_amount=4]': 3}, 0.3, ('moss_block', 'grass_block', 'coarse_dirt', 'hay_block'))
    # The way up through the hole the oil went down.
    k.fill(30, 1, MZ - 4, 30, 8, MZ - 4, 'polished_deepslate').air(31, 1, MZ - 4, 31, 8, MZ - 4)
    k.ladder(31, MZ - 4, 1, 8, 'east').air(31, 9, MZ - 4, 31, 11, MZ - 4)
    k.set(29, 1, MZ - 4, 'barrel[facing=up]').set(29, 2, MZ - 4, 'lantern')
    return k


def mower_room(k):
    """The crankcase. The shaft still stands in it, with the crank and the piston it drove, and the crew kept house round it."""
    cx = 35
    for y in range(9, 15):
        k.disc(cx, y, MZ, 1.2, 'polished_deepslate')
    for x, z in ((34, 0), (35, 0), (36, 0), (37, 0), (38, 0), (36, 1), (36, -1), (35, 1), (35, -1), (37, 1), (37, -1), (34, 1), (34, -1), (33, 0), (33, 1), (33, -1)):
        k.set(x, 13, MZ + z, 'smooth_stone')
    k.set(38, 12, MZ, 'iron_block').fill(38, 11, MZ, 39, 11, MZ, 'iron_block')
    for z in range(-2, 3):
        for y in range(9, 14):
            if math.hypot(z, y - 11) < 2.5:
                k.set(40, y, MZ + z, 'light_gray_concrete' if math.hypot(z, y - 11) < 1.6 else 'smooth_stone')
    # A panel off its bolts: the way out on to the red.
    k.air(28, 9, MZ - 1, 29, 11, MZ + 1).fill(28, 9, MZ + 5, 28, 11, MZ + 5, 'gray_concrete')
    for z in (MZ - 2, MZ + 2):
        k.fill(29, 9, z, 29, 11, z, 'polished_andesite')
    k.fill(29, 12, MZ - 2, 29, 12, MZ + 2, 'polished_andesite')
    for z in (MZ - 4, MZ + 4):
        k.set(29, 11, z, 'iron_bars').set(41, 11, z, 'iron_bars')
    # South: the kettle on the warm side. North: the bench.
    k.stove(39, 9, MZ + 5, 'north', 4).set(40, 9, MZ + 5, 'cauldron').set(38, 9, MZ + 5, 'barrel[facing=up]').set(38, 10, MZ + 5, 'candle[candles=1,lit=true]')
    laid(k, 32, 9, MZ + 3, 3, 1, 'spruce', 'spruce_stairs', 'cc.epc')
    k.fill(33, 9, MZ - 5, 36, 9, MZ - 5, 'spruce_planks').set(33, 10, MZ - 5, 'decorated_pot').set(35, 10, MZ - 5, 'lantern').set(37, 9, MZ - 5, 'smithing_table').set(38, 9, MZ - 5, 'grindstone[face=floor,facing=south]')
    k.loot(40, 9, MZ - 5, 'south').set(35, 14, MZ + 4, 'lantern[hanging=true]').set(31, 14, MZ, 'lantern[hanging=true]').set(39, 14, MZ - 4, 'lantern[hanging=true]')
    k.note(34, 10, MZ - 5, 'How to Start It', 'Four on the cord. On three.\n\nNot on two.', 'It takes nineteen pulls. It has always taken nineteen. Do not stop at eighteen and say it is broken.', facing='south')
    return k


def mower_hedge(k):
    """The hedge. It has the front wheels, the front of the shell and most of a tube."""
    for marks, r in (([(56, 0, 12), (51, 7, 13), (45, 11, 16), (42, 16, 17), (39, 19, 18)], 1.5), ([(57, 0, 33), (52, 8, 32), (46, 12, 29), (42, 15, 26)], 1.5), ([(58, 0, 22), (54, 6, 22), (48, 9, 23), (43, 9.6, 22)], 1.4),
                     ([(53, 0, 38), (48, 6, 38), (43, 10, 36), (38, 11, 34)], 1.2), ([(54, 0, 6), (48, 7, 6), (43, 11, 8), (37, 12, 9)], 1.2)):
        k.limb([(x + 18, y, z) for x, y, z in marks], r, 0.6, soft=True)
    clumps = [(51, 5, 3, 4.6), (55, 8, 8, 5.4), (52, 7, 13, 5.2), (57, 11, 16, 5.6), (52, 6, 21, 5.4), (57, 12, 24, 5.6), (53, 9, 29, 5.6), (56, 8, 36, 5.6), (51, 5, 41, 4.4),
              (47, 9, 11, 3.8), (46, 11, 31, 4.2), (47, 4, 37, 4.0), (46, 5, 6, 4.0), (45, 11, 21, 3.4), (43, 17, 17, 3.0), (42, 13, 34, 3.0), (39, 13, 9, 2.6), (40, 20, 18, 2.4)]
    k.crown([(x + 18, y, z, r) for x, y, z, r in clumps], squash=0.9, rough=0.34)
    return k


def mower_things(k):
    """In the bag they had beds, a line for the washing and all the hay they could want."""
    for x in range(8, 21):
        for z in range(MZ - 8, MZ + 9):
            if k.empty(x, 1, z) and abs(z - MZ) > 3 and not k.empty(x, 0, z):
                h = (abs(z - MZ) - 3) * 0.55 + 0.6 * math.sin(x * 0.8 + z) - (0.8 if x < 11 else 0)
                for y in range(1, 5):
                    if y <= h and k.empty(x, y, z):
                        k.set(x, y, z, CLIPPINGS)
    k.fill(5, 0, MZ - 3, 24, 0, MZ + 3, {'coarse_dirt': 1, 'moss_block': 2, 'hay_block[axis=x]': 1})
    for x, colour in ((12, 'red'), (16, 'orange')):
        for s, way in ((-1, 'north'), (1, 'south')):
            z = MZ + 5 * s
            y = 1
            k.air(x, y, min(z, z + s), x, y + 3, max(z, z + s))
            k.bed(x, y, z, way, colour)
    k.fill(14, 1, MZ - 6, 14, 1, MZ - 5, 'air').set(14, 1, MZ - 5, 'barrel[facing=up]').set(14, 2, MZ - 5, 'lantern').air(14, 3, MZ - 5, 14, 4, MZ - 5)
    k.air(14, 1, MZ + 4, 14, 4, MZ + 5)
    k.loot(14, 1, MZ + 5, 'north', kind='barrel')
    k.note(19, 1, MZ - 3, 'Purchase Order', 'One mowing machine.\n\nGrass comes double here. Please double the machine.', 'Second office.\n\nDoubled as asked.', 'Third office.\n\nDoubled as asked. We thought that you would be pleased.', facing='south')
    k.set(11, 9, MZ, 'lantern[hanging=true]').set(17, 9, MZ, 'lantern[hanging=true]')
    # Up at the grip: a garden chair, a shade and a long look back.
    umbrella(k, 5, 25, MZ - 5, 3, 3, 'red_wool', 'white_wool')
    k.chair(5, 25, MZ - 4, 'west', 'birch_stairs').chair(5, 25, MZ - 6, 'west', 'birch_stairs')
    k.set(3, 25, MZ - 5, 'barrel[facing=up]')
    k.loot(5, 25, MZ + 7, 'north').set(6, 25, MZ + 7, 'barrel[facing=up]').set(6, 26, MZ + 7, 'lantern')
    k.note(5, 25, MZ + 4, 'Strip One', 'Day 1. One strip. Very smart.', 'Day 2. The strip is knee high behind us. We kept going.', 'Day 6. There is a hedge ahead. It was not there in the morning.', 'Day 7. It has the front wheels.', facing='west')
    # The cord, from the cover to its handle.
    k.cable((29, 19, MZ + 3), (8, 26, MZ + 4), 1.5, 'diorite_wall').fill(8, 26, MZ + 3, 8, 26, MZ + 5, 'red_concrete')
    return k


def draw(c):
    seed_store(c)
    cutters_camp(c)
    glasshouse(c)
    double_grove(c)
    mower(c)
