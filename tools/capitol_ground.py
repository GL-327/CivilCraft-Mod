"""The ground of the Capitol: the avenues, the streets and the two squares, four gardens about the hall, the park in the south, the wall with its towers and all that grows
there. It is drawn in one piece and written down in nine tiles, because no spec may be wider than 128. Buildings come after it and stand on their own floors."""

import glob
import json
import math
import os

from capitol_concourse import BARS, BASE, CHAIN, CU, FLOOR, GLASS, GOLD, LAMP, TRIM, WALL, d8, hole
from capitol_plan import HUB, OUT, SPAWN, Piece
from craft import BACK, DIRS, check, grid_of
from places_local import Local

REACH = 142.6                                   # the outer face of the wall, from where players land
STREET = {'stone_bricks': 4, 'tuff_bricks': 3, 'polished_andesite': 2, 'cobblestone': 1}
MUD = {'dirt_path': 6, 'packed_mud': 3, 'coarse_dirt': 1}
GRAVEL = {'gravel': 3, 'dirt_path': 2, 'andesite': 1}
FLOWERS = {'poppy': 2, 'cornflower': 3, 'oxeye_daisy': 3, 'allium': 1, 'azure_bluet': 2, 'white_tulip': 1, 'pink_tulip': 2}
# What other pieces stand on, so that nothing grows through them.
SITES = [(44, 62, -36, -17), (44, 62, 17, 36), (78, 100, -36, -14), (78, 100, 14, 36), (63, 77, -7, 7), (87, 102, -80, -67), (104, 121, -56, -42), (-62, -44, -36, -17),
         (-100, -78, -36, -14), (-100, -78, 14, 36), (-62, -44, 17, 36), (-77, -63, -7, 7), (-31, 31, -112, -67), (-80, -38, -100, -67), (40, 84, 67, 111), (10, 34, 67, 103),
         (-20, 20, 136, 156), (-40, -14, 67, 85), (-36, -10, 90, 110), (88, 110, 67, 95)]
ROUND_SITES = [(62, -86, 21), (-96, -73, 9)]
TOWERS = [(s * x, z) for s in (1, -1) for x, z in ((HUB, -37), (HUB, 37), (107, 0))]


def far(x, z):
    return math.hypot(x, z - SPAWN[1])


def built(x, z, m=0):
    """Whether something else stands here or within m blocks."""
    if d8(x, z) < 31 + m or min(abs(x), abs(z)) <= 14 + m and max(abs(x), abs(z)) <= 51 + m:
        return True
    if any(x0 - m <= x <= x1 + m and z0 - m <= z <= z1 + m for x0, x1, z0, z1 in SITES):
        return True
    if any(math.hypot(x - cx, z - cz) <= r + m for cx, cz, r in ROUND_SITES) or any(math.hypot(x - cx, z - cz) <= 7 + m for cx, cz in TOWERS):
        return True
    return -112 - m <= x <= -44 + m and 67 - m <= z <= 120 + m


def zone(x, z):
    """What kind of ground a place has."""
    r = far(x, z)
    if r > REACH:
        return None
    if r > 139.4:
        return 'avenue' if abs(z) <= 5 or abs(x) <= 5 and z > 0 else 'wall'
    if any(math.hypot(x - cx, z - cz) <= 9.6 for cx, cz in TOWERS) or math.hypot(abs(x) - HUB, z) <= 40.5:
        return 'works' if x > 0 else 'square'
    if abs(x) <= 5 and (z >= 49 or -68 <= z <= -49) or abs(z) <= 5 and abs(x) >= 49:
        return 'avenue'
    if 57 <= abs(z) <= 64 and r < 135:
        return 'street'
    if 131 <= r <= 135:
        return 'walk'
    if abs(abs(x) - HUB) <= 2.5 and 40 < abs(z) < 57:
        return 'lane'
    return 'lawn'


def paving(what, x, z):
    if what == 'avenue':
        u, t = (abs(x), z) if abs(x) <= 5 else (abs(z), x)
        m = abs(t % 10 - 5)
        if u == 5:
            return 'polished_tuff'
        if u == 4:
            return 'tuff_bricks'
        if u + m <= 2:
            return GOLD if u + m == 0 else CU
        return FLOOR if (u + t) % 2 else 'polished_diorite'
    if what in ('street', 'lane'):
        v = min(abs(z) - 57, 64 - abs(z)) if what == 'street' else 2 - abs(round(abs(x) - HUB))
        if v == 0 and not (what == 'street' and (abs(x) <= 5 or abs(abs(x) - HUB) <= 2)):
            return 'polished_tuff'
        return STREET
    cx = HUB if x > 0 else -HUB
    dx, dz = x - cx, z
    r, a = math.hypot(dx, dz), math.atan2(dz, dx) / math.tau
    near = min(math.hypot(x - tx, z - tz) for tx, tz in TOWERS)
    if 8.6 < near <= 9.6 or 39.5 < r <= 40.5 and near > 9.6:
        return 'polished_tuff'
    if what == 'works':
        # Brick in sheaves that change their way from ring to ring, with dark bands like the ribs of a turntable.
        ray = abs(a * 12 - round(a * 12)) * math.tau / 12 * r
        if abs(r - 11) < 0.6 or abs(r - 26) < 0.6 or ray < 0.6 and r > 11:
            return 'polished_deepslate'
        return {'bricks': 4, 'granite': 1} if (int(r / 5) + int(a * 24)) % 2 else {'mud_bricks': 4, 'bricks': 1}
    ray = abs(a * 16 - round(a * 16)) * math.tau / 16 * r
    if min(abs(r - q) for q in (11, 26)) < 0.6:
        return GOLD if ray < 0.7 else 'polished_blackstone'
    return 'polished_diorite' if int(a * 32) % 2 else FLOOR


def floors(k):
    for x in range(-143, 144):
        for z in range(-131, 156):
            what = zone(x, z)
            if what == 'walk':
                k.set(x, 0, z, MUD if 131.6 < far(x, z) < 134.4 or k.rng.random() < 0.6 else 'grass_block')
            elif what in ('avenue', 'street', 'lane', 'works', 'square') and not (d8(x, z) < 31 or min(abs(x), abs(z)) <= 13 and max(abs(x), abs(z)) <= 48):
                k.set(x, 0, z, paving(what, x, z))


# what stands along the ways

class Free:
    """Knows what the rail and this piece already have in each column, so that a tree or a lamp finds its room."""

    def __init__(self, k):
        self.k, self.low = k, {}
        for path in glob.glob(os.path.join(OUT, 'capitol_rail_*.json')):
            with open(path, encoding='utf-8') as f:
                spec = json.load(f)
            dx, dz, _ = spec['site']['place'][0]
            for x, y, z in grid_of(spec):
                if y > 0:
                    at = (x + dx + SPAWN[0], z + dz + SPAWN[1])
                    self.low[at] = min(self.low.get(at, 99), y)

    def ok(self, x, z, r, h):
        """Room for something r wide and h high that stands on a lawn."""
        if built(x, z, r) or far(x, z) + r > 138:
            return False
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                if self.low.get((x + a, z + b), 99) <= h + 1:
                    return False
                if abs(a) <= 1 and abs(b) <= 1 and (zone(x + a, z + b) != 'lawn' or not self.k.empty(x + a, 1, z + b)):
                    return False
        return self.k.get(x, 0, z) in (None, 'grass_block')


def lamp(k, x, z):
    """A slim post with a lantern head of four shutters."""
    k.set(x, 0, z, 'polished_tuff').set(x, 1, z, 'polished_tuff_wall')
    k.fill(x, 2, z, x, 4, z, 'waxed_oxidized_lightning_rod[facing=up]').set(x, 5, z, 'waxed_oxidized_copper_bulb[lit=true]').set(x, 6, z, CU + '_slab')
    for way, (dx, dz) in DIRS.items():
        k.set(x + dx, 5, z + dz, 'waxed_oxidized_copper_trapdoor[facing=%s,open=true,half=bottom]' % way)


def seat(k, x, z, way):
    """A bench for two with a small tub on each side. way is where somebody on it looks."""
    dx, dz = (1, 0) if way in ('north', 'south') else (0, 1)
    for i in (0, 1):
        k.set(x + dx * i, 1, z + dz * i, 'dark_oak_stairs[facing=%s]' % BACK[way]).set(x + dx * i, 0, z + dz * i, 'polished_tuff')
    for i in (-1, 2):
        k.set(x + dx * i, 1, z + dz * i, 'flowering_azalea' if k.rng.random() < 0.5 else 'azalea').set(x + dx * i, 0, z + dz * i, 'moss_block')


def cypress(k, x, z, h=9):
    k.fill(x, 1, z, x, h - 2, z, 'spruce_log[axis=y]')
    for j in range(2, h + 1):
        r = 1.5 if 3 <= j <= h - 4 else 1.05 if j < h - 1 else 0.4
        k.disc(x, j, z, r, 'spruce_leaves[persistent=true]', inner=0.3 if j <= h - 2 else 0)


TREE = {'oak': ('oak_log', 'oak_leaves'), 'birch': ('birch_log', 'birch_leaves'), 'cherry': ('cherry_log', 'cherry_leaves'), 'azalea': ('oak_log', 'flowering_azalea_leaves'),
        'dark': ('dark_oak_log', 'dark_oak_leaves'), 'maple': ('mangrove_log', 'azalea_leaves')}


def tree(k, free, x, z, kind, h=7, r=3):
    x, z = round(x), round(z)
    if not free.ok(x, z, r, h + 3):
        return False
    log, leaves = TREE[kind]
    k.tree(x, 1, z, h, log, leaves, r)
    return True


def line(k, free, posts, kind, step, out):
    """A row along an avenue: lamps at posts, a tree halfway to the next one and a seat beside each lamp that looks at the way."""
    for x, z in posts:
        if not built(x, z, 1):
            lamp(k, x, z)
        tree(k, free, x + step[0] * 6 + out[0] * 2, z + step[1] * 6 + out[1] * 2, kind, 6, 3)
        bx, bz = x + abs(step[0]) * 2, z + abs(step[1]) * 2
        if not built(bx, bz, 2) and zone(bx, bz) == 'lawn':
            seat(k, bx, bz, next(w for w, d in DIRS.items() if d == (-out[0], -out[1])))


def avenues(k, free):
    """Lamps, seats, trees and a line of flowers on both sides of each avenue, then the lamps of the streets and of the walk along the wall."""
    for s in (1, -1):
        line(k, free, [(s * 7, z) for z in range(66, 136, 12)], 'cherry', (0, 1), (s, 0))
        for e in (1, -1):
            line(k, free, [(e * x, s * 7) for x in (116, 128)], 'birch', (e, 0), (0, s))
        for z in (-54, 54):
            lamp(k, s * 7, z)
        for x in range(18, 131, 14):
            for z in (55, 66, -55, -66):
                if not built(s * x, z, 1) and zone(s * x, z) == 'lawn' and free.low.get((s * x, z), 99) > 8 and k.empty(s * x, 1, z):
                    lamp(k, s * x, z)
        for z in range(66, 137):
            if k.empty(s * 6, 1, z) and not built(s * 6, z):
                k.set(s * 6, 0, z, 'moss_block').set(s * 6, 1, z, 'pink_tulip' if z % 3 else 'white_tulip')
        for x in range(115, 136):
            for z in (6, -6):
                if k.empty(s * x, 1, z) and not built(s * x, z):
                    k.set(s * x, 0, z, 'moss_block').set(s * x, 1, z, 'cornflower' if x % 3 else 'azure_bluet')
    for t in range(4, 360, 12):
        x, z = round(129.4 * math.cos(math.radians(t))), round(SPAWN[1] + 129.4 * math.sin(math.radians(t)))
        if free.ok(x, z, 1, 6):
            lamp(k, x, z)


def squares(k):
    """Lamps and seats round both squares."""
    for s in (1, -1):
        for t in range(15, 360, 60):
            lamp(k, round(s * HUB + 13.5 * math.cos(math.radians(t))), round(13.5 * math.sin(math.radians(t))))
        for x, z, way in ((HUB - 1, -11, 'south'), (HUB - 1, 11, 'north')):
            seat(k, round(s * x) - (s < 0), z, way)
        for x, z in ((HUB - 5, -24), (HUB + 5, -24), (HUB - 5, 24), (HUB + 5, 24), (94, 9), (94, -9)):
            lamp(k, round(s * x), z)


# the gardens about the hall

def about(cx, cz, r):
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for z in range(int(cz - r) - 1, int(cz + r) + 2):
            far_ = math.hypot(x - cx, z - cz)
            if far_ <= r:
                yield x, z, far_, math.degrees(math.atan2(z - cz, x - cx)) % 360


def bed(k, cx, cz, r0, r1, a0, a1, plants, rim='tuff_brick_slab'):
    """A flower bed that is a piece of a ring, angles in degrees."""
    for x, z, r, a in about(cx, cz, r1):
        if r > r0 and (a - a0) % 360 <= a1 - a0:
            side = min((a - a0) % 360, (a1 - a) % 360) * math.pi / 180 * r
            edge = side < 0.8 or r > r1 - 1 or r <= r0 + 1
            k.set(x, 0, z, 'rooted_dirt' if edge else 'moss_block').set(x, 1, z, rim if edge else plants)


def ways(k):
    """Gravel from the avenues into the gardens and out to the streets."""
    for sx in (1, -1):
        for sz in (1, -1):
            k.path([(sx * 6, sz * 54), (sx * 16, sz * 54), (sx * 25, sz * 53)], 3, GRAVEL)
            k.path([(sx * 25, sz * 56), (sx * 25, sz * 53)], 3, GRAVEL)
    for s in (1, -1):
        k.path([(s * 22, s * -22), (s * 27, s * -29), (s * 25, s * -35)], 3, GRAVEL)


def roses(k, cx, cz):
    """North east: four beds inside a ring of copper arches that climbers have taken over."""
    for x, z, r, a in about(cx, cz, 8.6):
        k.set(x, 0, z, GRAVEL)
    for i in range(4):
        bed(k, cx, cz, 2.6, 6.3, i * 90 + 14, i * 90 + 76, {'poppy': 3, 'red_tulip': 2, 'pink_tulip': 1} if i % 2 else {'allium': 2, 'pink_tulip': 3})
    for i in range(12):
        t = math.tau * (i + 0.5) / 12
        x, z = round(cx + 7.7 * math.cos(t)), round(cz + 7.7 * math.sin(t))
        k.set(x, 0, z, 'polished_tuff').set(x, 1, z, 'polished_tuff_wall').fill(x, 2, z, x, 3, z, BARS)
    for x, z, r, a in about(cx, cz, 8.4):
        if r > 7:
            k.set(x, 4, z, 'waxed_oxidized_copper_grate')
            if k.rng.random() < 0.75:
                k.set(x, 5, z, 'flowering_azalea_leaves[persistent=true]' if k.rng.random() < 0.6 else 'azalea_leaves[persistent=true]')
    k.set(cx, 0, cz, CU).set(cx, 1, cz, 'chiseled_quartz_block').set(cx, 2, cz, 'quartz_pillar[axis=y]').set(cx, 3, cz, 'waxed_oxidized_copper_bulb[lit=true]').set(cx, 4, cz, GOLD)
    for way in DIRS:
        k.set(cx + DIRS[way][0], 1, cz + DIRS[way][1], 'quartz_stairs[facing=%s]' % BACK[way])


def pond(k, cx, cz):
    """South east: a pond with lilies, a red bridge over it and a stone lantern on its island."""
    for x in range(cx - 10, cx + 11):
        for z in range(cz - 9, cz + 10):
            r = math.hypot((x - cx) / 1.12, z - cz) + math.sin(math.atan2(z - cz, x - cx) * 3) * 0.7
            if math.hypot(x - cx + 3, z - cz + 1) <= 2.2:
                k.set(x, 0, z, 'moss_block')
            elif r <= 6.6:
                k.set(x, 0, z, 'water')
                if k.rng.random() < 0.12:
                    k.set(x, 1, z, 'lily_pad')
            elif r <= 7.8:
                k.set(x, 0, z, {'stone': 1, 'mossy_cobblestone': 2, 'andesite': 2, 'moss_block': 2})
                if k.rng.random() < 0.3:
                    k.set(x, 1, z, {'mossy_cobblestone_slab': 2, 'stone_slab': 1, 'moss_carpet': 2})
            elif r <= 9.4:
                k.set(x, 0, z, GRAVEL)
    k.set(cx - 3, 1, cz - 1, 'andesite_wall').set(cx - 3, 2, cz - 1, 'chiseled_tuff').set(cx - 3, 3, cz - 1, 'lantern').set(cx - 4, 1, cz - 1, 'fern').set(cx - 2, 1, cz - 2, 'azalea')
    # The bridge climbs in half blocks to its middle, with a rail on both sides.
    for i in range(-9, 10):
        half = round(4.2 * math.cos(i / 9 * math.pi / 2))          # half blocks above the ground
        y, slab = (half + 1) // 2, half % 2
        for b in (1, 2, 3, 4, 5):
            if half:
                k.set(cx + b, y, cz + i, 'mangrove_slab' if slab else 'mangrove_planks')
        for b in (1, 5):
            if half:
                k.set(cx + b, y, cz + i, 'mangrove_planks').set(cx + b, y + 1, cz + i, 'mangrove_fence')
    for b in (1, 5):
        for i in (-9, 9):
            k.set(cx + b, 1, cz + i, 'mangrove_fence').set(cx + b, 2, cz + i, 'lantern')


def kitchen(k, cx, cz):
    """South west: a kitchen garden in rows and a small glass house with seedlings."""
    for x, z, r, a in about(cx, cz, 9):
        k.set(x, 0, z, GRAVEL)
    crops = ('wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]', 'beetroots[age=3]')
    for n, (dx, dz) in enumerate(((-5, 1), (1, 1), (-5, 5), (1, 5))):
        for a in range(5):
            for b in range(3):
                x, z = cx + dx + a, cz + dz + b
                if a in (0, 4):
                    k.set(x, 0, z, 'spruce_planks').set(x, 1, z, 'spruce_trapdoor[facing=%s,open=true,half=bottom]' % ('west' if a else 'east'))
                elif a == 2 and b == 1:
                    k.set(x, 0, z, 'water')
                else:
                    k.set(x, 0, z, 'farmland[moisture=7]').set(x, 1, z, crops[n])
    x0, x1, z0, z1 = cx - 4, cx + 4, cz - 7, cz - 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge, corner = x in (x0, x1) or z in (z0, z1), x in (x0, x1) and z in (z0, z1)
            walk = z == z1 - 2 or x == cx
            k.set(x, 0, z, 'tuff_bricks' if edge else 'polished_tuff' if walk else 'moss_block')
            door = x == cx and z == z1
            for y in range(1, 5):
                if corner:
                    k.set(x, y, z, CU)
                elif edge and not (door and y < 3):
                    k.set(x, y, z, 'tuff_bricks' if y == 1 else CU if y == 4 or door else 'glass')
            top = 5 + min(z - z0, z1 - z)
            k.set(x, top, z, 'waxed_oxidized_copper' if x in (x0, cx, x1) else 'glass')
            if x in (x0, x1) and top > 5:
                k.fill(x, 5, z, x, top - 1, z, 'glass')
            if not edge and not walk:
                k.set(x, 1, z, {'fern': 2, 'potted_azalea_bush': 2, 'potted_red_tulip': 1, 'oak_sapling': 1, 'sweet_berry_bush[age=2]': 2})
    k.set(cx, 6, (z0 + z1) // 2, LAMP)
    k.set(cx + 6, 1, cz - 3, 'composter[level=7]').set(cx + 6, 1, cz - 4, 'barrel[facing=up]').set(cx - 6, 1, cz - 4, 'water_cauldron[level=3]')
    k.set(cx - 7, 1, cz + 3, 'dark_oak_fence').set(cx - 7, 2, cz + 3, 'hay_block[axis=y]').set(cx - 7, 3, cz + 3, 'carved_pumpkin[facing=south]')


def dial(k, cx, cz):
    """North west: a sundial eighteen blocks across. Its hand leans to the north and the low wall round it is a seat."""
    for x, z, r, a in about(cx, cz, 9):
        hour = abs(a / 30 - round(a / 30)) * math.tau / 12 * r < 0.6
        k.set(x, 0, z, GRAVEL if r > 7.6 else 'polished_tuff' if r > 6.6 else GOLD if hour and r > 4.6 else 'polished_diorite' if r > 4.6 else CU if r > 3.6 else FLOOR)
        if 6.6 < r <= 7.6 and not hour:
            k.set(x, 1, z, 'smooth_quartz_slab')
    for j in range(7):
        z = cz + 2 - j
        k.set(cx, 1 + j, z, 'waxed_oxidized_copper').set(cx, 1 + j, z + 1, CU + '_stairs[facing=north]')
        for low in range(1, 1 + j):
            k.set(cx, low, z, CU if low == j or j == 6 else 'waxed_oxidized_copper_grate')
    k.set(cx, 8, cz - 4, GOLD)


# the park in the south and small things

def maze(k, cx, cz):
    """A round maze of three rings. In the middle hangs a bell for whoever got there."""
    leaves = 'oak_leaves[persistent=true]'
    for x, z, r, a in about(cx, cz, 12.6):
        k.set(x, 0, z, {'gravel': 2, 'dirt_path': 3} if r > 2.6 else 'polished_tuff')

        def off(g):
            return abs((a - g + 180) % 360 - 180) * math.pi / 180 * r
        for q, gaps in ((11.6, (180,)), (8.4, (75, 310)), (5.2, (250, 120))):
            if abs(r - q) <= 0.72:
                gap = min(off(g) for g in gaps)
                if gap > 1.6:
                    k.fill(x, 1, z, x, 3, z, leaves)
                elif gap > 1.1:
                    k.set(x, 1, z, 'polished_tuff_wall').set(x, 2, z, 'lantern')
        # Walls across the paths make some of the ways blind. In by the west, round by the south or the east and in again over the north.
        if 9.1 < r < 10.9 and off(250) < 0.8 or 5.9 < r < 7.7 and min(off(98), off(185)) < 0.8:
            k.fill(x, 1, z, x, 3, z, leaves)
    for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        k.fill(cx + dx, 1, cz + dz, cx + dx, 3, cz + dz, 'dark_oak_fence')
    k.fill(cx - 1, 4, cz - 1, cx + 1, 4, cz + 1, CU + '_slab').set(cx, 4, cz, CU).set(cx, 5, cz, GOLD).set(cx, 3, cz, 'bell[attachment=ceiling,facing=north]')


def bandstand(k, cx, cz):
    k.disc(cx, 0, cz, 7.4, GRAVEL)
    k.disc(cx, 1, cz, 5.4, 'tuff_brick_slab').disc(cx, 1, cz, 4.5, 'dark_oak_planks')
    for i in range(8):
        a, b = math.tau * (i + 0.5) / 8, math.tau * i / 8
        x, z = round(cx + 4.3 * math.cos(a)), round(cz + 4.3 * math.sin(a))
        k.set(x, 1, z, TRIM).fill(x, 2, z, x, 5, z, 'quartz_pillar[axis=y]').set(x, 6, z, TRIM)
        if i:
            for u in (-1, 0, 1):
                k.soft(round(cx + 4.2 * math.cos(b) - u * math.sin(b)), 2, round(cz + 4.2 * math.sin(b) + u * math.cos(b)), BARS)
    k.disc(cx, 6, cz, 5.6, CU, inner=4.6)
    for j in range(5):
        k.disc(cx, 6 + j, cz, 5.0 - j * 1.15, CU, inner=max(0, 3.4 - j * 1.15))
    k.set(cx, 10, cz, CU).set(cx, 11, cz, GOLD).set(cx, 12, cz, 'waxed_oxidized_lightning_rod[facing=up]')
    k.set(cx, 9, cz, 'waxed_oxidized_copper').set(cx, 8, cz, CHAIN).set(cx, 7, cz, CHAIN).set(cx, 6, cz, LAMP)
    k.set(cx - 2, 2, cz - 1, 'jukebox').set(cx - 2, 2, cz + 1, 'note_block').set(cx - 1, 2, cz - 2, 'note_block')


def picnic(k, x, z):
    k.fill(x, 1, z, x + 2, 1, z, 'spruce_slab[type=top]')
    for i in range(3):
        k.set(x + i, 1, z - 1, 'spruce_stairs[facing=north]').set(x + i, 1, z + 1, 'spruce_stairs[facing=south]')
    k.set(x + 1, 2, z, k.rng.choice(('cake', 'potted_cornflower', 'decorated_pot[facing=south]')))


def monument(k):
    """The island where the north avenue meets the street, with the Capitol's own record on it."""
    cx, cz = 0, -60
    for x, z, r, a in about(cx, cz, 5.6):
        front = abs(x) <= 1 and z > cz
        k.set(x, 0, z, 'polished_tuff' if r > 4.6 else CU)
        if r <= 4.6:
            k.set(x, 1, z, 'smooth_quartz_slab' if r > 3.6 else TRIM if r > 2.6 or front else FLOOR)
        if 1.9 < r <= 2.9 and not front:
            k.set(x, 1, z, 'moss_block').set(x, 2, z, FLOWERS)
    k.station('capitol_monument', cx, 2, cz, 'south')
    for x in (-6, 6):
        lamp(k, x, cz - 5)
        lamp(k, x, cz + 5)


# the wall

def wall(k):
    """A low white wall with a walk on top. There is a pier at every third degree of it and between two piers a blind arch with green in it."""
    for x in range(-144, 145):
        for z in range(-132, 157):
            r = far(x, z)
            if not 137.9 < r <= REACH or abs(x) <= 20 and z > 0 or abs(z) <= 9:
                continue
            a = math.degrees(math.atan2(z - SPAWN[1], x))
            t = (a % 3 - 1.5) * math.pi / 180 * r           # along the wall from the middle between two piers
            pier = abs(t) > 2.9
            if r <= 139.2:
                if pier:
                    k.set(x, 0, z, BASE).set(x, 1, z, BASE).fill(x, 2, z, x, 5, z, 'quartz_pillar[axis=y]').set(x, 6, z, CU)
                continue
            inner, outer = r <= 140.3, r > 141.8
            niche = inner and hole(t, 1, 0, 1.6, 1, 3) == -1
            k.set(x, 0, z, 'moss_block' if niche else BASE)
            for y in range(1, 7):
                arch = hole(t, y, 0, 1.6, 1, 3)
                if inner and arch == -1:
                    if y == 1:
                        k.set(x, y, z, {'flowering_azalea': 1, 'azalea': 1, 'fern': 1})
                    continue
                k.set(x, y, z, BASE if y == 1 else TRIM if y == 6 or inner and arch == 0 else WALL)
            # The walk is two wide everywhere, so nobody gets stuck where the wall runs slantwise.
            if r <= 139.8:
                k.set(x, 7, z, BARS)
            elif outer:
                k.set(x, 7, z, TRIM if pier else 'calcite_wall')
                if pier:
                    k.set(x, 8, z, CU + '_slab')


def turret(k, deg):
    """A round tower on the wall with a ladder in it and an open lantern room under its cap."""
    a = math.radians(deg)
    cx, cz = 140 * math.cos(a), SPAWN[1] + 140 * math.sin(a)
    ix, iz = -math.cos(a), -math.sin(a)
    for x, z, r, _ in about(cx, cz, 4.4):
        if far(x, z) > 143.8:
            continue
        along, across = (x - cx) * ix + (z - cz) * iz, abs((x - cx) * -iz + (z - cz) * ix)
        for y in range(0, 20):
            if y == 0:
                block = BASE if r > 3.5 else FLOOR
            elif y > 14:
                block = CU if r <= 4.4 - (y - 14) * 0.95 else None
            elif r <= 2.7:
                block = FLOOR if y in (6, 10) else 'air'
            elif r > 3.6:
                block = BASE if y == 1 else TRIM if y == 6 else CU + '_slab[type=top]' if y == 14 else 'air' if y > 6 else None
                if y == 1 and across < 1.2 and along > 0:
                    block = 'air'
            elif across < 1.2 and along > 0 and y <= 3 or 7 <= y <= 9 and across > 2 and abs(along) < 1.2:
                block = 'air'
            elif 11 <= y <= 13:
                block = 'quartz_pillar[axis=y]' if (x + z) % 2 else BARS if y == 11 else 'air'
            else:
                block = TRIM if y in (6, 10, 14) else BASE if y <= 2 else WALL
            if block:
                k.set(x, y, z, block)
    # The ladder stands on the outer side.
    way = max(DIRS, key=lambda w: DIRS[w][0] * ix + DIRS[w][1] * iz)
    lx, lz = round(cx - DIRS[way][0] * 1.6), round(cz - DIRS[way][1] * 1.6)
    k.fill(lx - DIRS[way][0], 1, lz - DIRS[way][1], lx - DIRS[way][0], 11, lz - DIRS[way][1], WALL).fill(lx, 1, lz, lx, 10, lz, 'ladder[facing=%s]' % way)
    k.set(round(cx), 14, round(cz), 'pearlescent_froglight[axis=y]').set(round(cx), 19, round(cz), GOLD)


def side_gate(k, s):
    """The gate at the end of the east or the west avenue: an arch between two square towers."""
    p = Local(k, s * 142, 0, 'east' if s > 0 else 'west')       # a runs across the avenue, b goes in
    for a in range(-9, 10):
        for b in range(0, 6):
            edge, u = b in (0, 5), abs(a) - 7.5
            for y in range(0, 17 if abs(a) > 5 else 14):
                if abs(a) > 5:
                    slit = abs(u) < 0.6 and edge and y in (6, 7, 8, 11, 12)
                    block = BASE if y <= 2 else TRIM if y in (3, 10, 16) or abs(u) > 1.4 and edge else GLASS if slit else WALL
                else:
                    at = hole(a, y, 0, 4.4, 1, 6) if y else -1
                    if at == -1:
                        continue
                    block = (GOLD if abs(a) < 0.8 and y > 10 else TRIM) if at == 0 and edge else TRIM if y in (12, 13) else WALL if edge else CU
                p.set(a, y, b, block)
    for t in (-7.5, 7.5):
        for j in range(5):
            for a in range(int(t - 4), int(t + 5)):
                for b in range(-1, 7):
                    if max(abs(a - t) - 0.5, abs(b - 2.5) - 1) <= 2.5 - j * 0.8:
                        rim = j == 0 and (abs(a - t) > 2 or b in (-1, 6))
                        p.set(a, 17 + j, b, CU + '_slab' if rim else CU)
        p.set(math.floor(t), 21, 2, GOLD)
    for a in range(-5, 6):
        for b in (0, 5):
            p.set(a, 14, b, 'calcite_wall' if a % 2 else TRIM)
    for a in (-3, 3):
        p.set(a, 10, 3, CHAIN).set(a, 9, 3, LAMP)


# all of it

def green(k, free):
    """Trees in groves, bushes along the rail and grass and flowers on every lawn."""
    rng = k.rng
    for s in (1, -1):
        for z in range(-108, -66, 7):
            if free.ok(s * 35, z, 2, 10):
                cypress(k, s * 35, z, 10)
    groves = [('oak', 118, -20, 9), ('birch', 120, 25, 9), ('oak', -119, -28, 9), ('birch', -121, 26, 9), ('dark', 112, -66, 8), ('oak', 38, -122, 9), ('dark', -20, -120, 9),
              ('maple', 14, -122, 9), ('oak', -112, -52, 9), ('cherry', 96, 104, 9), ('oak', 62, 118, 10), ('azalea', -60, 126, 9), ('cherry', -44, 131, 8), ('oak', 8, 124, 8), ('birch', 104, 54, 10),
              ('azalea', 40, 52, 6), ('azalea', -40, 52, 6), ('birch', 40, -52, 6), ('birch', -40, -52, 6), ('oak', 98, 52, 7), ('oak', -98, 52, 7), ('birch', 92, -52, 7), ('birch', -96, -53, 7),
              ('maple', 36, -78, 8), ('azalea', -34, -76, 5), ('oak', 20, 108, 6), ('cherry', -52, 60, 5)]
    for kind, cx, cz, r in groves:
        for _ in range(26):
            a, q = rng.uniform(0, math.tau), r * math.sqrt(rng.random())
            tree(k, free, cx + q * math.cos(a), cz + q * math.sin(a), kind, rng.randint(5, 8), 3)
    for s in (1, -1):
        for t in range(0, 360, 2):
            a, q = math.radians(t + rng.random()), rng.uniform(46.5, 53)
            x, z = round(s * HUB + q * math.cos(a)), round(q * math.sin(a))
            if rng.random() < 0.6 and free.ok(x, z, 1, 3):
                k.set(x, 0, z, 'grass_block').set(x, 1, z, {'azalea': 3, 'flowering_azalea': 2, 'fern': 3, 'sweet_berry_bush[age=3]': 1})
    # Grass and flowers. Flowers come in drifts.
    drift = [(rng.uniform(-135, 135), rng.uniform(-125, 150), rng.uniform(4, 10)) for _ in range(90)]
    for x in range(-140, 141):
        for z in range(-128, 153):
            if zone(x, z) != 'lawn' or built(x, z) or not k.empty(x, 1, z) or k.get(x, 0, z) not in (None, 'grass_block', 'moss_block'):
                continue
            n = rng.random()
            plant = FLOWERS if n < 0.16 and any(math.hypot(x - a, z - b) < r for a, b, r in drift) else 'short_grass' if n < 0.075 else 'fern' if n < 0.083 else None
            if plant:
                k.set(x, 1, z, plant)
                if k.get(x, 0, z) is None:
                    k.set(x, 0, z, 'grass_block')


def main():
    k = Piece('capitol_ground')
    floors(k)
    ways(k)
    roses(k, 25, -44)
    pond(k, 25, 44)
    kitchen(k, -25, 44)
    dial(k, -25, -44)
    maze(k, 31, 121)
    k.path([(6, 121), (18, 121)], 3, GRAVEL)
    bandstand(k, -25, 123)
    k.path([(-6, 123), (-18, 123)], 3, GRAVEL)
    for x, z in ((-40, 124), (-33, 132), (-13, 131), (-14, 115)):
        picnic(k, x, z)
    monument(k)
    wall(k)
    for deg in (30, 60, 120, 150, 210, 240, 270, 300, 330):
        turret(k, deg)
    for s in (1, -1):
        side_gate(k, s)
    free = Free(k)
    squares(k)
    avenues(k, free)
    green(k, free)
    return k


WEST, NORTH = {'west': (-150, -49), 'middle': (-48, 48), 'east': (49, 150)}, {'north': (-150, -37), 'centre': (-36, 58), 'south': (59, 160)}


def split(k):
    """The same ground as nine pieces."""
    for north, (z0, z1) in NORTH.items():
        for west, (x0, x1) in WEST.items():
            p = Piece('capitol_ground_%s_%s' % (north, west))
            p.b.palette = k.b.palette
            p.b.grid = {q: r for q, r in k.b.grid.items() if x0 <= q[0] <= x1 and z0 <= q[2] <= z1}
            for name, at in k.site['stations'].items():
                if x0 <= at[0] <= x1 and z0 <= at[2] <= z1:
                    p.station(name, *at)
            p.save(checked=False)


def faults(k):
    """What is wrong with the whole ground, before it is cut."""
    grid = {q: k.b.palette[r] for q, r in k.b.grid.items() if r != 'air' and q[1] >= 0}
    # What stands on a lawn stands on the levelled land, which nobody has to draw.
    for x in range(-143, 144):
        for z in range(-131, 156):
            if far(x, z) <= REACH:
                grid.setdefault((x, 0, z), 'minecraft:grass_block')
    lo = [min(q[i] for q in grid) for i in range(3)]
    hi = [max(q[i] for q in grid) for i in range(3)]
    ops = [{'op': 'set', 'pos': [q[i] - lo[i] for i in range(3)], 'block': b} for q, b in grid.items()]
    spec = {'name': 'capitol_ground', 'size': [hi[i] - lo[i] + 1 for i in range(3)], 'palette': {b: b for b in set(grid.values())}, 'ops': ops, 'zones': {}}
    for line_ in check(spec):
        print('  ' + line_)
    print('ground', spec['size'], len(grid), 'blocks', len(spec['palette']), 'kinds')


if __name__ == '__main__':
    ground = main()
    faults(ground)
    split(ground)
