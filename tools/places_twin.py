"""The four places of the Twin (B1), a house the size of a world that somebody keeps ready for people who live in another one.

The Kept House stands under a glass, the way a clock does. The Garden Party is laid out on a cake stand. Division 1 took their house apart to find what was
wrong with it and left every piece where it came off. The Housekeeper has two halls, a white one and a black one, and one floor between them.
"""

import math
import re

from craft import BACK, DIRS, LEFT, RIGHT
from places_forms import winding
from places_hangingsea import Mason
from places_kilnworld import Potter, finish

CREAM = {'smooth_quartz': 4, 'quartz_bricks': 2, 'bone_block[axis=y]': 1}
BRICK = {'quartz_bricks': 5, 'smooth_quartz': 1, 'mushroom_stem': 1}
BLACK = {'polished_blackstone': 3, 'polished_blackstone_bricks': 2}
SLATE = 'deepslate_tile_stairs'
OAK = 'dark_oak_log[axis=y]'
PLATE = 'heavy_weighted_pressure_plate'


def flip(block, axis='x'):
    """A block as its reflection shows it, turned over along x or z."""
    a, b = ('east', 'west') if axis == 'x' else ('south', 'north')
    block = re.sub(r'(facing=)(%s|%s)\b' % (a, b), lambda m: m.group(1) + (b if m.group(2) == a else a), block)
    return re.sub(r'(hinge=|shape=\w*?)(left|right)', lambda m: m.group(1) + ('left' if m.group(2) == 'right' else 'right'), block)


def mirror(k, x0, y0, z0, x1, y1, z1, about, axis='x', change=None):
    """Draws everything in a box a second time as its own reflection. about is a cell and its image added up, change(name) names another block for the second one."""
    grid, palette, new = k.b.grid, k.b.palette, {}
    for (x, y, z), role in list(grid.items()):
        if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
            if role not in new:
                name = palette[role].replace('minecraft:', '').replace('civilcraft:', 'cc:')
                new[role] = role if role == 'air' else k.r(flip(change(name) if change else name, axis))
            k.b.set(*((about - x, y, z) if axis == 'x' else (x, y, about - z)), new[role])
    return k


def roofs(k, gables, stairs, end, over=1, ridge=None, trim=None, inside=True, course=None):
    """Pitched roofs that run into one another. Each is (axis, lo, hi, mid, half, y, ends[, over]): its ridge runs along axis over mid from the end wall at lo to the one at hi, its side
    walls stand half out from mid and their top course is at y - 1. The highest wins a column, so a wing meets the main roof in a valley and the loft under them is one room. Eaves go over
    whatever is lower. course(along, h) may name other stairs for a tile."""
    body, eaves = {}, {}
    for n, (axis, lo, hi, mid, half, y, ends, *own) in enumerate(gables):
        ov = own[0] if own else over
        for u in range(lo - (ov if ends[0] else 0), hi + (ov if ends[1] else 0) + 1):
            for w in range(math.ceil(mid - half - ov), math.floor(mid + half + ov) + 1):
                d = abs(w - mid)
                h, at = y + round(half - d), (u, w) if axis == 'x' else (w, u)
                into = body if lo <= u <= hi and d <= half else eaves
                if at not in into or h > into[at][0]:
                    into[at] = h, n, (('south', 'north') if axis == 'x' else ('east', 'west'))[w > mid], d, u in (lo - ov, hi + ov)
    for tops in (body, eaves):
        for (x, z), (h, n, up, d, edge) in tops.items():
            if tops is eaves and (x, z) in body and body[x, z][0] >= h:
                continue
            axis, lo, hi, mid, half, y, ends, *_ = gables[n]
            u = x if axis == 'x' else z
            if tops is body and inside:
                k.air(x, y, z, x, h - 1, z)
            kind = trim if trim and edge else course and course(u, h) or stairs
            k.set(x, h, z, (ridge or kind.replace('_stairs', '_slab') + '[type=bottom]') if d == 0 else '%s[facing=%s]' % (kind, up))
            for q, there in zip((lo, hi), ends):
                if tops is body and there and u == q and h > y:
                    k.fill(x, y, z, x, h - 1, z, end)
    return k


def lift(k, dy):
    """Moves everything drawn so far up, notes and chests with it."""
    b = k.b
    b.grid = {(x, y + dy, z): role for (x, y, z), role in b.grid.items() if 0 <= y + dy < b.size[1]}
    for each in b.loots + b.notes + b.stands:
        each['pos'][1] += dy
    for zone in b.zones.values():
        zone['box'][1] += dy
        zone['box'][4] += dy
    return k


def topiary(k, x, y, z, h=4, r=1.6, leaves='azalea_leaves', pot='polished_blackstone'):
    """A clipped ball on a stem in a square pot."""
    k.set(x, y, z, pot).fill(x, y + 1, z, x, y + h, z, 'azalea_leaves[persistent=true]' if h < 2 else 'dark_oak_fence')
    return k.ball(x, y + h, z, r, leaves + '[persistent=true]')


def stripes(k, y=0, turf='cc:mown_turf', other='moss_block', wide=3, along='x', on=None):
    """Mows a lawn in stripes."""
    for (x, yy, z), role in list(k.b.grid.items()):
        if yy == y and k.b.palette[role].split('[')[0].split(':')[1] in ('mown_turf', 'grass_block') and (on is None or on(x, z)):
            k.set(x, y, z, turf if (z if along == 'x' else x) // wide % 2 else other)
    return k


def clock(k, x, y, z, way):
    """A longcase clock. They all say the same."""
    dx, dz = DIRS[way]
    k.fill(x, y, z, x, y + 1, z, 'dark_oak_log[axis=y]').set(x, y + 2, z, 'chiseled_quartz_block').set(x, y + 3, z, 'dark_oak_slab[type=bottom]')
    return k.set(x + dx, y, z + dz, 'dark_oak_trapdoor[facing=%s,half=bottom,open=true]' % way).set(x + dx, y + 1, z + dz, 'dark_oak_trapdoor[facing=%s,half=bottom,open=true]' % way)


def wardrobe(k, x, y, z, way, n=2, wood='dark_oak'):
    """A wardrobe three high that runs to the right, with its doors on."""
    for i in range(n):
        (dx, dz), (fx, fz) = k.way(way, 0, i), k.way(way, 1, i)
        k.fill(x + dx, y, z + dz, x + dx, y + 2, z + dz, wood + '_planks').fill(x + fx, y, z + fz, x + fx, y + 1, z + fz, '%s_trapdoor[facing=%s,half=bottom,open=true]' % (wood, way))
        k.set(x + fx, y + 2, z + fz, '%s_stairs[facing=%s,half=top]' % (wood, BACK[way]))
    return k


def curtains(k, x, y, z, way, w, h, colour='red'):
    """Curtains inside a window w wide, tied back, under a pelmet: x, z is the middle of the window's own line, way looks into the room."""
    a0 = -((w - 1) // 2)
    for i in range(a0 - 1, a0 + w + 1):
        dx, dz = k.way(way, 1, i)
        if i in (a0 - 1, a0 + w):
            k.soft(x + dx, y + h - 1, z + dz, colour + '_wool')
            k.fill(x + dx, y - 1, z + dz, x + dx, y + h - 1, z + dz, colour + '_wool')
        k.set(x + dx, y + h, z + dz, colour + '_wool_slab[type=top]')
    return k


# the house under the glass

def kept_house(c):
    k = Mason(c.build('twin_kept_house', (59, 50, 60), 'copy 2 is the server world with nobody in it and somebody keeps it ready. This is the house they are proudest of. They put it under a glass, as you would a clock, '
                      'and there is a hand on the inside of the glass that nobody who lives there is tall enough to have left'))
    X, Z, R = 29, 27, 22
    k.disc(X, 2, Z, 23, 'cc:mown_turf')
    stripes(k, 2, on=lambda x, z: math.hypot(x - X, z - Z) < 21.4)

    # the house. One half is drawn and the other is its reflection. Brick below, black timber over cream above.
    def wall(x0, z0, x1, z1, out, posts, low=(), high=()):
        """Two storeys of one wall. posts are steps along it, low and high its windows as (step, width, height)."""
        ax, (ox, oz) = 'x' if z0 == z1 else 'z', DIRS[out]

        def at(i, d=0):
            return (x0 + i, z0 + oz * d) if ax == 'x' else (x0 + ox * d, z0 + i)
        n = (x1 - x0) + (z1 - z0)
        for i in range(n + 1):
            (x, z), (u, w) = at(i), at(i, 1)
            k.fill(x, 3, z, x, 8, z, BRICK).fill(x, 10, z, x, 14, z, CREAM)
            for y in (9, 15):
                k.set(x, y, z, 'dark_oak_log[axis=%s]' % ax).set(u, y, w, 'dark_oak_log[axis=%s]' % ax)
            k.set(u, 3, w, BLACK).set(u, 4, w, 'polished_blackstone_slab[type=bottom]').set(u, 8, w, 'dark_oak_stairs[facing=%s,half=top]' % BACK[out]).set(u, 14, w, 'dark_oak_stairs[facing=%s,half=top]' % BACK[out])
            k.set(u, 10, w, 'dark_oak_slab[type=bottom]')
        for i in posts:
            u, w = at(i, 1)
            k.fill(u, 4, w, u, 8, w, 'quartz_pillar[axis=y]').fill(u, 10, w, u, 14, w, OAK)
        for wins, y in ((low, 5), (high, 11)):
            for i, w, h in wins:
                x, z = at(i)
                k.window(x, y, z, out, w, h, sill='quartz_stairs' if y == 5 else 'dark_oak_slab[type=top]', lintel='quartz_stairs' if y == 5 else None)
        return at
    k.fill(X - 14, 3, Z - 10, X + 14, 3, Z + 10, 'dark_oak_planks').fill(X - 13, 3, Z + 11, X - 5, 3, Z + 12, 'dark_oak_planks')
    wall(X - 14, Z - 10, X, Z - 10, 'north', (0, 4, 9), ((2, 1, 3), (6, 3, 3)), ((2, 1, 3), (6, 3, 3)))
    wall(X - 14, Z - 10, X - 14, Z + 10, 'west', (0, 10, 20), ((10, 1, 3),), ((10, 1, 3),))
    wall(X - 4, Z + 10, X, Z + 10, 'south', (), (), ((1, 1, 3),))
    wall(X - 13, Z + 10, X - 13, Z + 12, 'west', ())
    wall(X - 5, Z + 10, X - 5, Z + 12, 'east', ())
    wall(X - 13, Z + 12, X - 5, Z + 12, 'south', (0, 8), ((4, 5, 3),), ((4, 3, 3),))
    # Two chimneys to each end, one for each fire.
    for z in (Z - 5, Z + 5):
        k.fill(X - 16, 3, z - 1, X - 15, 16, z + 1, BRICK).fill(X - 16, 3, z - 1, X - 15, 4, z + 1, BLACK).fill(X - 16, 17, z, X - 15, 29, z, BRICK).fill(X - 16, 17, z - 1, X - 15, 17, z - 1, 'quartz_stairs[facing=south]')
        k.fill(X - 16, 17, z + 1, X - 15, 17, z + 1, 'quartz_stairs[facing=north]').fill(X - 16, 28, z - 1, X - 15, 28, z - 1, 'quartz_stairs[facing=south,half=top]').fill(X - 16, 28, z + 1, X - 15, 28, z + 1, 'quartz_stairs[facing=north,half=top]')
        k.fill(X - 16, 29, z - 1, X - 15, 29, z + 1, 'polished_blackstone').set(X - 16, 30, z, 'decorated_pot').set(X - 15, 30, z, 'decorated_pot')
    k.fill(X - 13, 9, Z - 9, X, 9, Z + 9, 'dark_oak_planks').fill(X - 12, 9, Z + 10, X - 6, 9, Z + 11, 'dark_oak_planks').fill(X - 13, 15, Z - 9, X, 15, Z + 9, 'dark_oak_planks').fill(X - 12, 15, Z + 10, X - 6, 15, Z + 11, 'dark_oak_planks')
    # Inside walls: the hall is nine wide and there is a room in front and a room behind on each side of it.
    for y0, y1 in ((4, 8), (10, 14)):
        k.fill(X - 5, y0, Z - 9, X - 5, y1, Z + 9, 'smooth_quartz').fill(X - 13, y0, Z - 1, X - 6, y1, Z - 1, 'smooth_quartz')
        k.fill(X - 5, y0, Z - 9, X - 5, y0, Z + 9, 'dark_oak_planks').fill(X - 13, y0, Z - 1, X - 6, y0, Z - 1, 'dark_oak_planks')
        k.air(X - 5, y0, Z + 5, X - 5, y0 + 2, Z + 6).air(X - 5, y0, Z - 7, X - 5, y0 + 2, Z - 6)
        k.air(X - 12, y0, Z + 10, X - 6, y1, Z + 11)
    # The bays stand two blocks higher than the rest, with a gable each.
    for x in (X - 13, X - 5):
        k.fill(x, 16, Z + 4, x, 17, Z + 12, CREAM)
    k.fill(X - 13, 16, Z + 12, X - 5, 17, Z + 12, CREAM)
    roofs(k, [('x', X - 14, X + 14, Z, 10, 16, (True, True)), ('z', Z, Z + 12, X - 9, 4, 18, (False, True)), ('z', Z - 8, Z, X - 7, 2, 20, (True, False), 1)], SLATE, CREAM, over=2, ridge='polished_blackstone', trim='dark_oak_stairs',
          course=lambda u, h: 'polished_blackstone_brick_stairs' if (abs(u - X) + h) % 6 == 0 or (abs(u - X) - h) % 6 == 0 else None)
    k.air(X - 12, 16, Z + 3, X - 6, 17, Z + 11).window(X - 9, 17, Z + 12, 'south', 1, 2, sill='dark_oak_slab[type=top]')
    k.fill(X - 9, 18, Z - 8, X - 5, 19, Z - 8, CREAM).fill(X - 9, 19, Z - 7, X - 9, 19, Z - 7, CREAM).fill(X - 5, 19, Z - 7, X - 5, 19, Z - 7, CREAM).window(X - 7, 18, Z - 8, 'north', 3, 2).air(X - 8, 17, Z - 7, X - 6, 19, Z - 6)
    for x in (X - 9, X - 5):
        k.fill(x, 18, Z - 9, x, 19, Z - 9, OAK)
    # The timbers of the gables.
    for z in range(Z - 9, Z + 10):
        d = abs(z - Z)
        if d in (0, 5):
            k.fill(X - 15, 16, z, X - 15, 25 - d, z, OAK)
        if d < 6 and d:
            k.soft(X - 15, 20, z, 'dark_oak_log[axis=z]')
    k.window(X - 14, 17, Z - 3, 'west', 1, 2).window(X - 14, 17, Z + 3, 'west', 1, 2)
    k.fill(X - 13, 17, Z + 13, X - 5, 17, Z + 13, 'dark_oak_log[axis=x]').fill(X - 13, 16, Z + 13, X - 13, 16, Z + 13, OAK).fill(X - 5, 16, Z + 13, X - 5, 16, Z + 13, OAK).air(X - 9, 17, Z + 13, X - 9, 17, Z + 13)
    k.set(X - 9, 20, Z + 13, 'dark_oak_log[axis=y]').set(X - 9, 21, Z + 13, 'gold_block')
    mirror(k, X - 18, 3, Z - 12, X - 1, 31, Z + 15, 2 * X)

    # The porch, with a door for us and a door for them. Theirs is shut.
    k.fill(X - 4, 3, Z + 11, X + 4, 3, Z + 15, 'polished_diorite').fill(X - 4, 2, Z + 16, X + 4, 2, Z + 16, 'polished_diorite')
    k.fill(X - 4, 3, Z + 16, X + 4, 3, Z + 16, 'polished_diorite_stairs[facing=north]')
    for x in (X - 4, X, X + 4):
        k.fill(x, 4, Z + 15, x, 8, Z + 15, 'quartz_pillar[axis=y]').set(x, 4, Z + 15, 'polished_blackstone').set(x, 8, Z + 15, 'chiseled_quartz_block')
    k.fill(X - 5, 9, Z + 11, X + 5, 9, Z + 16, 'dark_oak_planks').fill(X - 5, 9, Z + 16, X + 5, 9, Z + 16, 'dark_oak_log[axis=x]')
    for x in range(X - 5, X + 6):
        k.set(x, 8, Z + 16, 'dark_oak_stairs[facing=north,half=top]').set(x, 10, Z + 16, 'dark_oak_fence')
    for z in range(Z + 11, Z + 17):
        k.set(X - 5, 10, z, 'dark_oak_fence').set(X + 5, 10, z, 'dark_oak_fence')
    for x in (X - 5, X, X + 5):
        k.set(x, 10, Z + 16, 'polished_blackstone').set(x, 11, Z + 16, 'lantern')
    k.fill(X - 4, 4, Z + 11, X + 4, 4, Z + 11, 'air').fill(X - 4, 10, Z + 11, X + 4, 14, Z + 11, 'air')
    k.door(X - 2, 4, Z + 10, 'south', 'dark_oak_door', double=True, opened=True).door(X + 1, 4, Z + 10, 'south', 'dark_oak_door', double=True)
    k.fill(X - 2, 6, Z + 10, X + 2, 7, Z + 10, 'glass_pane').fill(X, 4, Z + 10, X, 8, Z + 10, 'quartz_pillar[axis=y]').set(X, 7, Z + 11, 'lantern[hanging=true]')
    k.fill(X - 1, 10, Z + 10, X + 1, 12, Z + 10, 'glass_pane').door(X, 10, Z + 10, 'south', 'dark_oak_door')

    k.window(X, 11, Z - 10, 'north', 3, 3, sill='dark_oak_slab[type=top]').window(X - 3, 6, Z - 10, 'north', 1, 2, sill='quartz_stairs').window(X + 3, 6, Z - 10, 'north', 1, 2, sill='quartz_stairs')
    # The lantern on the roof, where somebody used to sit and look for them.
    k.fill(X - 3, 24, Z - 3, X + 3, 25, Z + 3, CREAM).fill(X - 2, 25, Z - 2, X + 2, 25, Z + 2, 'dark_oak_planks').air(X - 2, 16, Z - 2, X + 2, 24, Z + 2)
    k.ring(X - 3, 26, Z - 3, X + 3, 29, Z + 3, 'glass_pane').air(X - 2, 26, Z - 2, X + 2, 30, Z + 2)
    for x in (X - 3, X, X + 3):
        for z in (Z - 3, Z, Z + 3):
            if (x, z) != (X, Z):
                k.fill(x, 26, z, x, 29, z, OAK)
    k.hip(X - 3, Z - 3, X + 3, Z + 3, 30, SLATE, over=1, stop=3, cap='polished_blackstone')
    k.fill(X, 34, Z, X, 35, Z, 'gold_block').set(X, 36, Z, 'lightning_rod')
    for x in range(X - 4, X + 5):
        k.set(x, 25, Z - 4, 'quartz_stairs[facing=south,half=top]').set(x, 25, Z + 4, 'quartz_stairs[facing=north,half=top]')
    for z in range(Z - 3, Z + 4):
        k.set(X - 4, 25, z, 'quartz_stairs[facing=east,half=top]').set(X + 4, 25, z, 'quartz_stairs[facing=west,half=top]')

    # the hall. The stair goes up twice over itself and there are thirteen pegs.
    for x in range(X - 4, X + 5):
        for z in range(Z - 9, Z + 10):
            k.set(x, 3, z, 'polished_blackstone' if (x + z) % 2 else 'calcite')
    k.air(X - 4, 4, Z - 9, X + 4, 8, Z + 9).air(X - 4, 10, Z - 9, X + 4, 14, Z + 9)
    k.flight(X - 1, 4, Z + 1, 'north', 6, 3, 'dark_oak_stairs', under='dark_oak_planks').flight(X - 1, 10, Z + 1, 'north', 6, 3, 'dark_oak_stairs')
    for z in range(Z - 4, Z + 1):
        k.set(X - 2, 10, z, 'dark_oak_fence').set(X + 2, 10, z, 'dark_oak_fence').set(X - 2, 16, z, 'dark_oak_fence').set(X + 2, 16, z, 'dark_oak_fence')
    k.fill(X - 2, 16, Z + 1, X + 2, 16, Z + 1, 'dark_oak_fence').rug(X - 1, Z + 3, X + 1, Z + 9, 4, 'red').rug(X - 1, Z - 9, X + 1, Z - 5, 10, 'red').rug(X - 1, Z + 2, X + 1, Z + 9, 10, 'red')
    for x, y in ((X - 2, 10), (X + 2, 10), (X - 2, 4), (X + 2, 4)):
        k.set(x, y, Z + 1, OAK).set(x, y + 1, Z + 1, 'lantern')
    k.chandelier(X, 14, Z + 6, 1, 1, arm='dark_oak_fence').chandelier(X, 8, Z + 6, 0, 1, arm='dark_oak_fence')
    clock(k, X - 4, 4, Z + 8, 'east')
    k.bench(X - 4, 4, Z + 1, 'east', 3, 'dark_oak_stairs').fill(X + 4, 5, Z, X + 4, 5, Z + 3, 'dark_oak_planks').set(X + 4, 4, Z + 8, 'cauldron').set(X + 4, 4, Z + 9, 'dark_oak_slab[type=top]').set(X + 4, 5, Z + 9, 'potted_white_tulip')
    for z in range(Z, Z + 4):
        k.set(X + 3, 5, z, 'tripwire_hook[facing=west,attached=false]')
    k.stand(X + 3, 4, Z + 2, 90, 'housekeep').set(X - 4, 4, Z + 9, 'dark_oak_slab[type=top]').set(X - 4, 5, Z + 9, 'potted_white_tulip')
    k.door(X, 4, Z - 10, 'north', 'dark_oak_door').set(X, 3, Z - 11, 'polished_diorite').set(X, 3, Z - 12, 'polished_diorite_stairs[facing=south]').air(X, 4, Z - 11, X, 7, Z - 11).set(X, 8, Z - 11, 'lantern[hanging=true]')
    k.fill(X - 3, 4, Z - 9, X - 2, 4, Z - 9, 'barrel[facing=south]').set(X - 3, 5, Z - 9, 'lantern').fill(X + 2, 4, Z - 9, X + 3, 4, Z - 9, 'dark_oak_slab[type=top]').set(X + 2, 5, Z - 9, 'potted_fern')
    # The spare key is where it always is.
    k.loot(X - 2, 2, Z + 17, 'south', kind='barrel').set(X - 2, 3, Z + 17, 'brown_carpet').set(X - 1, 3, Z + 17, 'brown_carpet')

    # The dining room. Twelve places, one chair pushed back.
    k.rug(X - 12, Z + 1, X - 7, Z + 8, 4, 'red', 'black').hearth(X - 14, 4, Z + 5, 'east', 'quartz_bricks', 'polished_blackstone_slab[type=bottom]', 3, 3)
    for z in range(Z + 1, Z + 9):
        for x in (X - 11, X - 10, X - 9):
            k.set(x, 4, z, 'dark_oak_slab[type=top]' if z not in (Z + 1, Z + 8) or x == X - 10 else 'dark_oak_stairs[facing=%s,half=top]' % ('west' if x < X - 10 else 'east'))
        if Z + 1 < z < Z + 8:
            k.chair(X - 12, 4, z, 'east', 'dark_oak_stairs').set(X - 11, 5, z, PLATE).set(X - 9, 5, z, PLATE)
            k.chair(X - 8, 4, z, 'west', 'dark_oak_stairs') if z != Z + 6 else k.air(X - 8, 4, z, X - 8, 5, z).chair(X - 7, 4, z, 'north', 'dark_oak_stairs').set(X - 9, 5, z, 'white_carpet')
    for z, thing in ((Z + 1, 'white_candle[candles=4,lit=true]'), (Z + 3, 'decorated_pot'), (Z + 4, 'white_candle[candles=3,lit=true]'), (Z + 5, 'cake'), (Z + 6, 'potted_red_tulip'), (Z + 8, 'white_candle[candles=4,lit=true]')):
        k.set(X - 10, 5, z, thing)
    k.fill(X - 13, 4, Z, X - 8, 4, Z, 'dark_oak_stairs[facing=north,half=top]').set(X - 13, 5, Z, 'decorated_pot').set(X - 11, 5, Z, 'brewing_stand').set(X - 10, 5, Z, PLATE).set(X - 9, 5, Z, 'white_candle[candles=2,lit=true]')
    curtains(k, X - 9, 5, Z + 12, 'north', 5, 3)
    k.fill(X - 11, 4, Z + 11, X - 7, 4, Z + 11, 'red_wool_slab[type=bottom]').chandelier(X - 10, 8, Z + 5, 0, 1, arm='dark_oak_fence')
    k.note(X - 6, 4, Z + 8, 'Menu', 'Sunday.\n\nSoup.\nThe joint.\nPudding.\n\nCovers: twelve.', 'Sunday.\n\nSoup.\nThe joint.\nPudding.\n\nCovers: twelve.\n\nNobody came down again.',
           'Sunday.\n\nSoup.\nThe joint.\nPudding.\n\nCovers: twelve.\n\nOne chair was out this morning. We put it back. It is out.', facing='west')
    # The kitchen, with everything on.
    k.fill(X - 13, 3, Z - 9, X - 6, 3, Z - 2, {'polished_diorite': 1, 'smooth_stone': 1}).hearth(X - 14, 4, Z - 5, 'east', 'bricks', 'brick_slab[type=bottom]', 3, 3)
    k.set(X - 13, 4, Z - 3, 'smoker[facing=east,lit=true]').set(X - 13, 4, Z - 7, 'furnace[facing=east,lit=true]').set(X - 13, 5, Z - 3, 'cauldron').set(X - 13, 4, Z - 8, 'barrel[facing=up]').set(X - 13, 4, Z - 9, 'barrel[facing=south]').set(X - 13, 5, Z - 9, 'barrel[facing=south]')
    k.fill(X - 11, 4, Z - 9, X - 6, 4, Z - 9, 'smooth_stone').fill(X - 11, 4, Z - 9, X - 11, 4, Z - 9, 'crafting_table').set(X - 8, 4, Z - 9, 'water_cauldron[level=3]').set(X - 6, 5, Z - 9, 'cake')
    k.table(X - 10, 4, Z - 6, 3, 2, 'oak').set(X - 10, 5, Z - 6, 'pumpkin').set(X - 9, 5, Z - 5, PLATE).set(X - 8, 5, Z - 6, 'white_candle[candles=2,lit=true]').set(X - 8, 5, Z - 5, 'cake[bites=1]')
    for x in range(X - 12, X - 7):
        k.set(x, 4, Z - 2, 'dark_oak_planks').set(x, 5, Z - 2, ('decorated_pot', PLATE, 'flower_pot', PLATE, 'decorated_pot')[(x - X) % 5]).set(x, 7, Z - 2, 'dark_oak_slab[type=bottom]')
    k.set(X - 9, 8, Z - 6, 'lantern[hanging=true]').set(X - 12, 8, Z - 2, 'flower_pot').set(X - 10, 8, Z - 2, 'flower_pot')
    # The drawing room: two of everything, and a game laid out that they stopped in the middle of.
    k.hearth(X + 14, 4, Z + 5, 'west', 'quartz_bricks', 'polished_blackstone_slab[type=bottom]', 3, 3).rug(X + 7, Z + 2, X + 12, Z + 8, 4, 'black', 'white')
    for z in (Z + 3, Z + 7):
        k.air(X + 11, 4, z, X + 11, 4, z).chair(X + 11, 4, z, 'south' if z < Z + 5 else 'north', 'red_wool_stairs')
    k.air(X + 9, 4, Z + 5, X + 9, 4, Z + 5).set(X + 9, 4, Z + 5, 'dark_oak_slab[type=top]').set(X + 9, 5, Z + 5, 'potted_red_tulip')
    k.bench(X + 11, 4, Z, 'south', 4, 'red_wool_stairs').set(X + 12, 4, Z, 'dark_oak_slab[type=top]').set(X + 12, 5, Z, 'lantern').shelves(X + 6, 4, Z, 'east', 4, 4, extra=('decorated_pot',))
    k.fill(X + 6, 4, Z + 8, X + 6, 5, Z + 10, 'black_concrete').fill(X + 6, 6, Z + 8, X + 6, 6, Z + 10, 'polished_blackstone_slab[type=bottom]').fill(X + 7, 4, Z + 8, X + 7, 4, Z + 10, 'smooth_quartz_slab[type=top]').set(X + 8, 4, Z + 9, 'dark_oak_slab[type=bottom]')
    curtains(k, X + 9, 5, Z + 12, 'north', 5, 3)
    k.set(X + 11, 4, Z + 10, 'dark_oak_slab[type=top]').set(X + 10, 4, Z + 10, 'dark_oak_stairs[facing=west]').set(X + 12, 4, Z + 10, 'dark_oak_stairs[facing=east]').set(X + 11, 5, Z + 10, 'white_carpet').chandelier(X + 10, 8, Z + 5, 0, 1, arm='dark_oak_fence')
    # The laundry. There is never less of it.
    k.fill(X + 6, 3, Z - 9, X + 13, 3, Z - 2, {'polished_diorite': 1, 'smooth_stone': 1}).hearth(X + 14, 4, Z - 5, 'west', 'bricks', 'brick_slab[type=bottom]', 3, 3)
    k.fill(X + 7, 4, Z - 9, X + 9, 4, Z - 9, 'water_cauldron[level=3]').set(X + 6, 4, Z - 9, 'smooth_stone').set(X + 10, 4, Z - 9, 'smooth_stone').set(X + 11, 4, Z - 9, 'composter[level=6]').set(X + 13, 4, Z - 8, 'composter[level=8]')
    k.table(X + 8, 4, Z - 6, 3, 2, 'oak').fill(X + 8, 5, Z - 6, X + 9, 5, Z - 6, 'white_wool_slab[type=bottom]').set(X + 10, 5, Z - 5, 'white_wool').set(X + 8, 5, Z - 5, 'white_wool_slab[type=bottom]')
    for x in range(X + 7, X + 13):
        k.set(x, 4, Z - 2, 'dark_oak_planks').set(x, 5, Z - 2, 'white_wool').set(x, 6, Z - 2, 'dark_oak_slab[type=top]').set(x, 7, Z - 2, ('white_wool', 'white_wool_slab[type=bottom]')[x % 2])
    k.set(X + 9, 8, Z - 6, 'lantern[hanging=true]').fill(X + 12, 7, Z - 8, X + 12, 7, Z - 3, 'iron_chain[axis=z]')
    for z in (Z - 7, Z - 5, Z - 4):
        k.set(X + 12, 6, z, 'white_wool')

    # upstairs. Every bed is made and every bed is a pair.
    k.fill(X - 11, 10, Z + 1, X - 8, 10, Z + 1, 'dark_oak_planks').bed(X - 10, 10, Z + 3, 'north', 'white').bed(X - 9, 10, Z + 3, 'north', 'white').set(X - 11, 11, Z + 1, 'lantern').set(X - 8, 11, Z + 1, 'lantern')
    for x in (X - 11, X - 8):
        k.set(x, 10, Z + 1, 'dark_oak_planks').fill(x, 10, Z + 4, x, 12, Z + 4, 'dark_oak_fence').fill(x, 12, Z + 1, x, 12, Z + 1, 'dark_oak_fence')
    k.fill(X - 11, 13, Z + 1, X - 8, 13, Z + 4, 'red_wool_slab[type=bottom]').fill(X - 11, 10, Z, X - 8, 12, Z, 'red_wool').hearth(X - 14, 10, Z + 7, 'east', 'quartz_bricks', 'polished_blackstone_slab[type=bottom]', 3, 3)
    k.rug(X - 12, Z + 5, X - 7, Z + 9, 10, 'red', 'black')
    wardrobe(k, X - 6, 10, Z, 'west', 3)
    curtains(k, X - 9, 11, Z + 12, 'north', 3, 3)
    k.set(X - 9, 10, Z + 11, 'dark_oak_slab[type=top]').set(X - 9, 11, Z + 11, 'white_candle[candles=2,lit=true]').chair(X - 9, 10, Z + 10, 'south', 'red_wool_stairs').stand(X - 7, 10, Z + 9, 90, 'housekeep')
    # The children's room.
    k.bed(X - 12, 10, Z - 8, 'west', 'light_blue').bed(X - 12, 10, Z - 6, 'west', 'red').set(X - 13, 10, Z - 7, 'dark_oak_slab[type=top]').set(X - 13, 11, Z - 7, 'lantern').rug(X - 11, Z - 8, X - 7, Z - 3, 10, 'light_blue', 'white')
    for x, y, z, b in ((X - 8, 10, Z - 3, 'red_wool'), (X - 7, 10, Z - 3, 'yellow_wool'), (X - 8, 11, Z - 3, 'light_blue_wool'), (X - 6, 10, Z - 2, 'white_wool'), (X - 9, 10, Z - 2, 'note_block')):
        k.air(x, y, z, x, y, z).set(x, y, z, b)
    k.air(X - 10, 10, Z - 5, X - 9, 10, Z - 5).set(X - 10, 10, Z - 5, 'oak_stairs[facing=east]').set(X - 9, 10, Z - 5, 'oak_fence').set(X - 9, 11, Z - 5, 'oak_stairs[facing=east]').shelves(X - 13, 10, Z - 2, 'north', 3, 2, extra=('decorated_pot',))
    k.set(X - 9, 14, Z - 6, 'lantern[hanging=true]')
    # The room for whoever comes.
    for x in (X + 7, X + 10):
        k.bed(x, 10, Z + 2, 'north', 'white').set(x + 1, 10, Z + 1, 'dark_oak_slab[type=top]').set(x + 1, 11, Z + 1, 'white_candle[candles=1,lit=true]')
        k.fill(x, 10, Z, x, 11, Z, 'dark_oak_planks')
    k.hearth(X + 14, 10, Z + 7, 'west', 'quartz_bricks', 'polished_blackstone_slab[type=bottom]', 3, 3).rug(X + 7, Z + 5, X + 12, Z + 9, 10, 'white', 'red').set(X + 6, 10, Z + 8, 'barrel[facing=east]').set(X + 6, 11, Z + 8, 'barrel[facing=east]').set(X + 6, 10, Z + 9, 'barrel[facing=up]')
    curtains(k, X + 9, 11, Z + 12, 'north', 3, 3)
    k.note(X + 9, 10, Z + 10, 'For the Guest', 'Your room is ready. It was ready before you were asked.', 'There is water by the bed. There is a second bed in case you have brought yourself.',
           'Breakfast is at eight. We will know when you are awake.', facing='north')
    # The bathroom. The water is hot.
    k.fill(X + 6, 9, Z - 9, X + 13, 9, Z - 2, {'polished_diorite': 1, 'calcite': 1}).fill(X + 10, 10, Z - 6, X + 13, 10, Z - 2, 'smooth_quartz').fill(X + 11, 10, Z - 5, X + 12, 10, Z - 3, 'water').set(X + 13, 11, Z - 4, 'waxed_cut_copper_stairs[facing=east,half=top]')
    k.fill(X + 7, 10, Z - 9, X + 9, 10, Z - 9, 'smooth_quartz_stairs[facing=north,half=top]').set(X + 8, 10, Z - 9, 'water_cauldron[level=3]').set(X + 6, 10, Z - 9, 'white_wool').set(X + 6, 11, Z - 9, 'white_wool_slab[type=bottom]').set(X + 11, 10, Z - 9, 'composter')
    k.set(X + 9, 14, Z - 6, 'lantern[hanging=true]').fill(X + 7, 10, Z - 2, X + 8, 10, Z - 2, 'dark_oak_planks').fill(X + 7, 11, Z - 2, X + 8, 11, Z - 2, 'white_wool').set(X + 7, 12, Z - 2, 'white_wool_slab[type=bottom]')

    # the loft: sheets over what is not needed and one thing kept under a glass of its own.
    for x, z in ((X - 11, Z - 4), (X - 11, Z - 3), (X - 9, Z + 3), (X + 8, Z - 5)):
        k.set(x, 16, z, 'white_wool').set(x, 17, z, 'white_carpet')
    k.set(X - 10, 16, Z - 4, 'white_wool_stairs[facing=west]').set(X - 9, 16, Z + 2, 'white_wool_stairs[facing=south]').set(X - 12, 16, Z, 'barrel[facing=up]').set(X - 12, 16, Z + 1, 'barrel[facing=east]').set(X - 12, 17, Z, 'barrel[facing=east]').set(X - 12, 16, Z - 1, 'decorated_pot')
    k.set(X - 7, 16, Z - 5, 'cauldron').fill(X + 7, 16, Z + 5, X + 7, 17, Z + 5, 'barrel[facing=north]').set(X + 8, 16, Z + 5, 'barrel[facing=up]').stand(X - 6, 16, Z - 4, 30, 'plate').stand(X - 5, 16, Z - 5, 60, 'housekeep')
    k.set(X - 9, 16, Z + 9, 'red_wool_stairs[facing=north]').set(X - 9, 16, Z + 8, 'dark_oak_slab[type=bottom]').set(X + 9, 16, Z + 9, 'decorated_pot').set(X + 8, 16, Z + 10, 'barrel[facing=up]')
    for i in range(6):
        k.set(X - 3 + i, 16, Z - 7, 'dark_oak_stairs[facing=north]').set(X - 3 + i, 17, Z - 7, 'dark_oak_stairs[facing=south,half=top]')
    k.fill(X + 7, 16, Z - 6, X + 9, 16, Z - 5, 'white_wool').set(X + 7, 17, Z - 6, 'white_wool_stairs[facing=north]').set(X + 8, 17, Z - 6, 'white_wool_stairs[facing=north]').set(X + 9, 17, Z - 6, 'white_wool_stairs[facing=north]').set(X + 8, 16, Z - 4, 'white_wool_slab[type=bottom]')
    k.set(X - 7, 16, Z + 4, 'oak_fence').set(X - 7, 17, Z + 4, 'oak_stairs[facing=west]').set(X - 6, 17, Z + 4, 'oak_stairs[facing=east]').set(X - 6, 16, Z + 4, 'oak_fence').rug(X + 6, Z - 2, X + 8, Z + 2, 16, 'red', 'black').set(X + 4, 16, Z - 3, 'loom[facing=south]').set(X - 4, 16, Z + 3, 'white_wool')
    for x in (X - 9, X - 5, X + 5, X + 9):
        k.set(x, 25, Z, 'dark_oak_log[axis=x]').fill(x, 22, Z, x, 24, Z, 'iron_chain[axis=y]').set(x, 21, Z, 'lantern[hanging=true]')
    # Two houses that look at each other over a board, no bigger than a tea tray.
    k.fill(X + 9, 16, Z - 2, X + 12, 16, Z + 2, 'dark_oak_planks').fill(X + 9, 17, Z - 2, X + 12, 19, Z + 2, 'glass').air(X + 10, 17, Z - 1, X + 11, 18, Z + 1)
    k.fill(X + 10, 17, Z - 1, X + 11, 17, Z - 1, 'smooth_quartz').fill(X + 10, 18, Z - 1, X + 11, 18, Z - 1, 'deepslate_tile_stairs[facing=north]').fill(X + 10, 17, Z + 1, X + 11, 17, Z + 1, 'polished_blackstone').fill(X + 10, 18, Z + 1, X + 11, 18, Z + 1, 'smooth_quartz_stairs[facing=south]')
    k.set(X + 10, 16, Z, 'sea_lantern').set(X + 11, 16, Z, 'sea_lantern').set(X + 10, 17, Z, 'black_carpet').set(X + 11, 17, Z, 'white_carpet')
    k.loot(X + 12, 16, Z + 3, 'north').note(X + 8, 16, Z - 1, 'Label', 'Two houses and a board.\n\nNot to be played with.', 'It is to scale. We walked over there and checked. They have the same number of windows and in one of them somebody was holding this.', facing='west')
    # Up to the lantern. There is a chair in it that is turned to the glass.
    k.fill(X, 16, Z + 3, X, 24, Z + 3, OAK).fill(X, 16, Z + 2, X, 25, Z + 2, 'ladder[facing=north]')
    k.chair(X + 1, 26, Z - 1, 'west', 'red_wool_stairs').set(X + 2, 26, Z - 2, 'dark_oak_slab[type=top]').set(X + 2, 27, Z - 2, 'white_candle[candles=3,lit=true]')
    k.note(X - 2, 26, Z + 1, 'From the Lantern', 'You can see both roads from here. We light it for them every night.', 'We turn the chair to the road. In the morning it is turned to the house.', facing='east')

    # the glass over all of it, with its handle, and the door that was cut in it so they could get in to dust.
    for y in range(3, 21):
        k.disc(X, y, Z, R, 'glass', inner=R)
    k.dome(X, 21, Z, R, 'glass', squash=0.9)
    k.disc(X, 41, Z, 3.4, 'gold_block').disc(X, 42, Z, 1.4, 'waxed_cut_copper').ball(X, 45, Z, 2.2, 'gold_block')
    # Its shine, down one side.
    for (x, y, z), role in list(k.b.grid.items()):
        if k.b.palette[role] == 'minecraft:glass':
            a = math.degrees(math.atan2(z - Z, x - X))
            if y > 5 and (24 < a < 30 or 34 < a < 37 and y > 9):
                k.set(x, y, z, 'white_stained_glass')
    hand(k, X, Z, 23, 180)
    k.fill(X - 2, 3, Z + R - 1, X + 2, 8, Z + R, 'gold_block').air(X - 1, 3, Z + R - 1, X + 1, 7, Z + R + 1)
    k.fill(X + 2, 3, Z + R + 1, X + 2, 7, Z + R + 2, 'glass').set(X + 2, 5, Z + R + 2, 'gold_block')

    # the garden under it. What is on the left is on the right as well, nearly.
    k.disc(X, 2, Z, 20.6, 'cc:swept_path', inner=20).fill(X - 1, 2, Z + 17, X + 1, 2, Z + 20, 'cc:swept_path').fill(X - 1, 2, Z - 20, X + 1, 2, Z - 13, 'cc:swept_path')
    k.disc(X, 2, Z - 16, 2.4, 'cc:swept_path').set(X, 3, Z - 16, 'chiseled_quartz_block').set(X, 4, Z - 16, 'smooth_quartz_slab[type=bottom]').set(X, 3, Z - 19, 'dark_oak_stairs[facing=north]').set(X - 1, 3, Z - 19, 'dark_oak_stairs[facing=north]').set(X + 1, 3, Z - 19, 'dark_oak_stairs[facing=north]')
    for side in (-1, 1):
        bx = X + side * 7
        k.ring(bx - 3, 3, Z - 18, bx + 3, 3, Z - 14, 'azalea_leaves[persistent=true]').set(bx + side * 3, 3, Z - 18, 'air').set(bx - side * 3, 3, Z - 16, 'air')
        for x in range(bx - 2, bx + 3):
            for z in range(Z - 17, Z - 14):
                k.set(x, 2, z, 'grass_block').set(x, 3, z, 'azalea_leaves[persistent=true]' if (x - bx, z - Z + 16) in ((-2, 0), (2, 0), (0, 1), (0, -1)) else ('red_tulip' if side < 0 or (x, z) == (bx + 1, Z - 15) else 'white_tulip'))
        k.set(bx, 3, Z - 16, 'azalea_leaves[persistent=true]').set(bx, 4, Z - 16, 'azalea_leaves[persistent=true]').set(bx - side * 2, 3, Z - 16, 'air').set(bx - side * 2, 2, Z - 16, 'cc:swept_path')
        topiary(k, X + side * 13, 3, Z - 12, 3)
        topiary(k, X + side * 5, 3, Z + 18, 3)
        for x in range(X + side * 6, X + side * 13, side):
            k.set(x, 2, Z + 14, 'grass_block').soft(x, 3, Z + 14, ('white_tulip', 'azure_bluet', 'lily_of_the_valley')[x % 3]).soft(x, 3, Z + 15, 'azalea_leaves[persistent=true]' if x % 2 else 'white_tulip')
        for z in range(Z - 2, Z + 3):
            k.soft(X + side * 16, 3, z, 'azalea_leaves[persistent=true]').soft(X + side * 17, 3, z, 'red_tulip' if side < 0 or z == Z + 1 else 'white_tulip')
        k.set(X + side * 3, 3, Z + 19, 'polished_blackstone').set(X + side * 3, 4, Z + 19, 'lantern')
    lift(k, 2)

    # the stand it is kept on, turned out of dark wood with a brass line let into the top, and the way up.
    k.disc(X, 0, Z, 27.3, 'polished_blackstone').disc(X, 1, Z, 27.3, 'dark_oak_planks').disc(X, 2, Z, 25.6, 'dark_oak_planks').disc(X, 2, Z, 25.6, 'gold_block', inner=25.6).disc(X, 3, Z, 26.4, 'dark_oak_planks')
    k.disc(X, 4, Z, 25.4, 'dark_oak_planks', inner=24).disc(X, 4, Z, 23.8, 'polished_blackstone', inner=22).disc(X, 4, Z, 23, 'gold_block', inner=23)
    for i in range(5):
        k.fill(X - 3, 0, Z + 29 - i, X + 3, i, Z + 29 - i, 'dark_oak_planks')
        k.fill(X - 3, i, Z + 29 - i, X + 3, i, Z + 29 - i, 'dark_oak_stairs[facing=north]' if i else 'polished_blackstone').fill(X - 1, i, Z + 29 - i, X + 1, i, Z + 29 - i, 'red_wool_stairs[facing=north]' if i else 'red_wool')
    k.fill(X - 1, 4, Z + 23, X + 1, 4, Z + 24, 'red_wool')
    for x in (X - 4, X + 4):
        k.fill(x, 0, Z + 26, x, 5, Z + 26, 'dark_oak_log[axis=y]').set(x, 6, Z + 26, 'gold_block').set(x, 7, Z + 26, 'lantern').fill(x, 0, Z + 29, x, 1, Z + 29, 'dark_oak_log[axis=y]').set(x, 2, Z + 29, 'gold_block').fill(x, 1, Z + 27, x, 3, Z + 28, 'dark_oak_planks')
        k.set(x, 4, Z + 27, 'dark_oak_stairs[facing=north]').set(x, 3, Z + 28, 'dark_oak_stairs[facing=north]')
    # The scaffold they wash the glass from, under the hand.
    for z in (Z - 3, Z + 3):
        k.fill(X - 25, 5, z, X - 25, 26, z, 'dark_oak_fence').fill(X - 23, 5, z, X - 23, 22, z, 'dark_oak_fence').set(X - 25, 4, z, 'dark_oak_planks').set(X - 24, 13, z, 'dark_oak_fence')
    k.fill(X - 25, 13, Z - 2, X - 25, 13, Z + 2, 'dark_oak_fence').fill(X - 23, 5, Z, X - 23, 23, Z, 'ladder[facing=west]')
    k.fill(X - 25, 23, Z - 3, X - 23, 23, Z + 3, 'dark_oak_slab[type=top]').set(X - 23, 23, Z, 'ladder[facing=west]').fill(X - 25, 24, Z - 3, X - 25, 24, Z + 3, 'dark_oak_fence').fill(X - 24, 24, Z - 3, X - 23, 24, Z - 3, 'dark_oak_fence').fill(X - 24, 24, Z + 3, X - 23, 24, Z + 3, 'dark_oak_fence')
    k.set(X - 24, 24, Z + 2, 'water_cauldron[level=2]').set(X - 23, 24, Z + 2, 'white_wool_slab[type=bottom]').set(X - 25, 25, Z, 'lantern')
    k.note(X - 24, 24, Z - 2, 'Rota', 'Monday.\nGlass, outside.\n\nTuesday.\nGlass, outside. The hand is still there.', 'Wednesday.\nIt is on the inside.\n\nThursday.\nWe have all held ours up to it. It is nobody we have.', facing='south')
    return finish(k)


HAND = ('.....11......', '..11.11.11...', '..11.11.11...', '..11.11.11.11', '..11.11.11.11', '..11.11.11.11', '..11.11.11.11', '..11111111111', '1..1111111111', '11.1111111111', '1111111111111', '.111111111111',
        '..1111111111.', '...11111111..', '....111111...')


def hand(k, cx, cz, y0, turn, block='white_stained_glass'):
    """A hand on the inside of a dome, its wrist at y0 and turn degrees round from the east by the south."""
    a, wide = math.radians(turn), len(HAND[0])
    for (x, y, z), role in list(k.b.grid.items()):
        row = len(HAND) - 1 - (y - y0)
        if k.b.palette[role] == 'minecraft:glass' and 0 <= row < len(HAND) and math.cos(a) * (x - cx) + math.sin(a) * (z - cz) > 0:
            side = round(math.cos(a) * (z - cz) - math.sin(a) * (x - cx)) + wide // 2
            if 0 <= side < wide and HAND[row][side] == '1':
                k.set(x, y, z, block)
    return k


# the garden party

def china(k, cx, y, cz, r, lobes, line='polished_blackstone'):
    """A plate as wide as a lawn with a scalloped gold rim. Its top is at y and it is thinner to the edge."""
    for x in range(int(cx - r) - 2, int(cx + r) + 3):
        for z in range(int(cz - r) - 2, int(cz + r) + 3):
            d, a = math.hypot(x - cx, z - cz), math.atan2(z - cz, x - cx)
            wave = abs(math.cos(a * lobes / 2))
            edge = r - 0.7 + 1.2 * wave
            if d > edge:
                continue
            k.set(x, y, z, line if abs(d - r + 3.4) < 0.5 and wave > 0.6 else 'smooth_quartz')
            if d > edge - 1:
                k.set(x, y + 1, z, 'gold_block' if wave > 0.45 else 'yellow_terracotta')
            for j, q in ((1, r - 2.4), (2, r * 0.56), (3, r * 0.34)):
                if d <= q:
                    k.set(x, y - j, z, 'smooth_quartz')
    return k


def tea_table(k, x, y, z, *things, cloth='white_wool_slab[type=top]', chair='birch_stairs'):
    """A round table three wide with a chair to each side. Everything is laid and nothing is eaten."""
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            k.set(x + dx, y, z + dz, cloth)
            if dx * dz:
                k.set(x + dx, y + 1, z + dz, PLATE)
    k.set(x, y, z, 'white_wool').set(x, y + 1, z, things[0] if things else 'white_candle[candles=3,lit=true]')
    for way, (dx, dz) in DIRS.items():
        k.set(x + dx * 2, y, z + dz * 2, '%s[facing=%s]' % (chair, way))
    return k


def marquee(k, x0, z0, x1, z1, y, h, colours=('red_wool', 'white_wool'), back='east'):
    """A striped tent with a scalloped edge, hollow where the ropes pull it in and shut on one side."""
    rise = (0, 0.5, 1, 1.5, 2.5, 3.5, 4.5, 5, 5)
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            i, j = min(x - x0, x1 - x) + 1, min(z - z0, z1 - z) + 1
            n = min(i, j)
            c = colours[(z - z0 + 1 if i < j else x - x0 + 1) // 2 % 2]
            t = rise[min(n, 8)]
            top = y + h + int(t)
            k.set(x, top, z, c + '_slab[type=bottom]' if t == int(t) else c)
            if t - rise[max(0, n - 1)] >= 1:
                k.set(x, top - 1, z, c)
            if n == 0:
                k.set(x, top - 1, z, c if (x + z) % 2 else c + '_slab[type=top]')
    for x in (x0, (x0 + x1) // 2, x1):
        for z in (z0, (z0 + z1) // 2, z1):
            if (x, z) != ((x0 + x1) // 2, (z0 + z1) // 2):
                k.fill(x, y, z, x, y + h, z, 'birch_fence')
    if back:
        for z in range(z0, z1 + 1):
            c = colours[(z - z0 + 1) // 2 % 2]
            k.fill(x1, y, z, x1, y + h, z, c)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    return k.set(cx, y + h + 6, cz, 'gold_block')


def fete(c):
    X, Z = 26, 26
    k = Mason(c.build('twin_fete', (53, 52, 69), 'a garden party laid out in copy 2 for people who exist only in the original. It is set out on a cake stand as big as a church because they wanted it to look nice from the road, and the slice '
                      'that is missing was missing the morning after they finished'))
    P1, P2, P3 = 7, 20, 32
    lawn = lambda x, z: 'cc:mown_turf' if (x - z) // 3 % 2 else 'moss_block'
    # Under the lowest plate: the yard where the washing up is done.
    for x in range(53):
        for z in range(55):
            d, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
            if d < 25 + 1.4 * math.sin(a * 5) + math.sin(a * 9 + 1):
                k.set(x, 0, z, 'cc:swept_path' if d < 13 + math.sin(a * 6) else {'grass_block': 5, 'cc:mown_turf': 2, 'moss_block': 1})
    for x in range(X - 3, X + 4):
        for z in range(50, 69):
            if abs(x - X) + max(0, z - 65) < 4:
                k.set(x, 0, z, 'cc:swept_path')
    for y, r in ((0, 9), (1, 9), (2, 7.4), (3, 6), (4, 5), (5, 5.6), (6, 7)):
        k.disc(X, y, Z, r, 'gold_block' if y in (1, 4) else 'yellow_terracotta')
    china(k, X, P1, Z, 24, 20)
    china(k, X, P2, Z, 17, 16)
    china(k, X, P3, Z, 11.6, 12)
    # The stem, turned like a table leg, with the stairs in it and lights let into it like stones.
    for y in range(1, P3):
        k.disc(X, y, Z, 3, 'yellow_terracotta', inner=3)
    for mid, big in (((P1 + P2) // 2, 4.4), ((P2 + P3) // 2, 4.2)):
        for j, r in ((0, big), (1, big - 0.5), (-1, big - 0.5), (3, 3.4), (-3, 3.4)):
            k.disc(X, mid + j, Z, r, 'gold_block' if j in (0, 3, -3) else 'yellow_terracotta', inner=3)
    for y in (P1 + 1, P2 + 1, P2 - 4, P3 - 4):
        k.disc(X, y, Z, 4, 'gold_block', inner=4)
    for y in range(3, P3, 5):
        for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3)):
            k.set(X + dx, y, Z + dz, 'ochre_froglight[axis=y]')
    k.spiral(X, Z, 1, P3, 'smooth_quartz_slab', 'quartz_pillar[axis=y]', 2, 0.4375)
    k.fill(X, P3 + 2, Z, X, P3 + 2, Z, 'air')
    # Ways out of it: west to the yard, south to the lawn, west to the dancing.
    k.air(X - 9, 1, Z - 1, X - 3, 3, Z + 1).air(X - 1, P1 + 1, Z + 3, X + 1, P1 + 3, Z + 4).air(X - 4, P2 + 1, Z - 1, X - 3, P2 + 3, Z + 1)
    k.fill(X - 1, P1 + 4, Z + 4, X + 1, P1 + 4, Z + 4, 'gold_block').fill(X - 4, P2 + 4, Z - 1, X - 4, P2 + 4, Z + 1, 'gold_block')

    # the way up: a cake slice, left against the plate.
    for i in range(16):
        z, t = Z + 24 + i, 17 - i
        for x in range(X - 5, X + 6):
            d = abs(x - X)
            wide = 4 if i < 4 else 3 if i < 6 else 1
            if d <= wide:
                black = i > 7
                name = 'polished_blackstone' if black else 'light_gray_concrete' if d == wide and i < 6 else 'white_concrete'
                y = (t - 1) // 2
                k.air(x, y + 1, z, x, y + 3, z).set(x, y, z, 'gold_block' if i == 7 else '%s_slab[type=%s]' % (name, 'bottom' if t % 2 else 'top'))
    for i in range(1, 6):
        for x in range(X - 5 + i, X + 6 - i):
            k.air(x, P1 + 1, Z + 24 - i, x, P1 + 3, Z + 24 - i).set(x, P1 + 1, Z + 24 - i, ('light_gray_concrete' if abs(x - X) == 5 - i else 'white_concrete') + '_slab[type=bottom]')
    k.fill(X - 1, 0, Z + 39, X + 1, 0, Z + 41, 'polished_blackstone').set(X, 0, Z + 41, 'gold_block')

    # the lawn.
    for x in range(X - 22, X + 23):
        for z in range(Z - 22, Z + 23):
            if 4.4 < math.hypot(x - X, z - Z) < 19.6:
                k.set(x, P1, z, lawn(x, z))
    k.path([(X, Z + 4), (X, Z + 20)], 3, 'cc:swept_path', P1).path([(X + 2, Z + 7), (X + 8, Z + 6)], 2, 'cc:swept_path', P1).disc(X, P1, Z, 6, 'cc:swept_path', inner=5)
    marquee(k, X + 7, Z - 8, X + 19, Z + 6, P1 + 1, 4)
    y = P1 + 1
    for z in range(Z - 6, Z + 5):
        k.set(X + 13, y, z, 'white_wool').set(X + 14, y, z, 'white_wool')
        if (z - Z) % 2 == 0:
            k.set(X + 12, y, z, 'birch_stairs[facing=east]').set(X + 15, y, z, 'birch_stairs[facing=west]').set(X + 13, y + 1, z, PLATE).set(X + 14, y + 1, z, PLATE)
        else:
            k.set(X + 13, y + 1, z, ('cake', 'white_candle[candles=4,lit=true]', 'potted_red_tulip')[(z - Z) % 3]).set(X + 14, y + 1, z, ('potted_white_tulip', 'melon', 'white_candle[candles=3,lit=true]')[(z - Z) % 3])
    k.fill(X + 18, y, Z - 6, X + 18, y, Z + 4, 'white_wool_slab[type=top]')
    for i, thing in enumerate(('cake', 'decorated_pot', 'cake', PLATE, PLATE, 'brewing_stand', 'cake', 'potted_red_tulip', PLATE, 'cake', 'decorated_pot')):
        k.set(X + 18, y + 1, Z - 6 + i, thing)
    for z in (Z - 5, Z - 1, Z + 3):
        k.set(X + 10, y + 5, z, 'lantern[hanging=true]').set(X + 16, y + 5, z, 'lantern[hanging=true]').soft(X + 10, y + 6, z, 'white_wool').soft(X + 16, y + 6, z, 'white_wool')
    # Croquet to the west, with one hoop too many, and the slice.
    for hx, hz, way in ((-8, 3, 'x'), (-12, 8, 'z'), (-9, 12, 'x'), (-16, 3, 'z')):
        for s in (-1, 1):
            q = (X + hx + (s if way == 'x' else 0), Z + hz + (s if way == 'z' else 0))
            k.set(q[0], y, q[1], 'iron_bars').set(q[0], y + 1, q[1], 'iron_bars')
        k.set(X + hx, y + 1, Z + hz, 'iron_bars')
    k.set(X - 8, y, Z + 5, 'heavy_core').set(X - 11, y, Z + 6, 'heavy_core').set(X - 7, y, Z + 8, 'red_candle[candles=1,lit=false]').set(X - 5, y, Z + 7, 'dark_oak_fence').set(X - 5, y + 1, Z + 7, 'dark_oak_fence').set(X - 5, y + 2, Z + 7, 'red_carpet')
    # The slice somebody took, on a plate of its own.
    k.disc(X - 12, P1 + 1, Z - 7, 5.6, 'smooth_quartz').disc(X - 12, P1 + 1, Z - 7, 5.6, 'gold_block', inner=5.4)
    for x in range(X - 18, X - 5):
        for z in range(Z - 13, Z - 1):
            d, a = math.hypot(x - X + 8, z - Z + 4), math.degrees(math.atan2(z - Z + 4, x - X + 8))
            if d < 9 and abs((a + 142 + 180) % 360 - 180) < 21:
                for j, b in enumerate(('white_concrete', 'sponge', 'sponge', 'red_concrete', 'smooth_quartz', 'sponge', 'white_concrete')):
                    k.set(x, P1 + 2 + j, z, 'white_concrete' if d > 8 else b)
    k.set(X - 14, P1 + 9, Z - 9, 'red_concrete').set(X - 13, P1 + 9, Z - 9, 'red_concrete').set(X - 14, P1 + 9, Z - 8, 'red_concrete').set(X - 13, P1 + 9, Z - 8, 'red_concrete').set(X - 14, P1 + 10, Z - 9, 'red_concrete').set(X - 14, P1 + 11, Z - 9, 'dark_oak_fence')
    k.note(X - 7, y, Z - 1, 'The Slice', 'One slice has been taken.\n\nNobody has come.', 'We are not angry. We would like to know who it was.\n\nIt is still here. They did not eat it. They wanted to see inside.', facing='south')
    # Tables on the north side and round the back, trees in tubs, and the swan.
    tea_table(k, X, y, Z - 10, 'cake')
    tea_table(k, X + 6, y, Z - 15, 'potted_white_tulip')
    tea_table(k, X - 5, y, Z - 16, 'white_candle[candles=4,lit=true]')
    tea_table(k, X + 6, y, Z + 15, 'cake')
    for x in range(X - 3, X + 5):
        k.set(x, y, Z - 19, 'white_wool').set(x, y + 1, Z - 19, PLATE)
    k.set(X, y + 1, Z - 19, 'waxed_cut_copper').set(X, y + 2, Z - 19, 'waxed_copper_block').set(X, y + 3, Z - 19, 'waxed_cut_copper_slab[type=bottom]').set(X - 1, y + 1, Z - 19, 'waxed_cut_copper_stairs[facing=east,half=top]').set(X + 1, y + 1, Z - 19, 'waxed_cut_copper_stairs[facing=west,half=top]')
    for turn in (42, 62, 118, 140, 163, 184, 244, 300, 318):
        a = math.radians(turn)
        topiary(k, round(X + math.cos(a) * 18.5), y, round(Z + math.sin(a) * 18.5), 4, 2, 'flowering_azalea_leaves')
    for x, z in ((X - 2, Z + 21), (X + 2, Z + 21), (X - 2, Z + 13), (X + 2, Z + 13)):
        k.set(x, y, z, 'polished_blackstone').set(x, y + 1, z, 'birch_fence').set(x, y + 2, z, 'birch_fence').set(x, y + 3, z, 'lantern')
    # A swan cut out of ice for the first year. It has not lost a drop.
    k.fill(X + 9, y, Z + 9, X + 13, y, Z + 11, 'white_wool_slab[type=top]').fill(X + 9, y + 1, Z + 10, X + 12, y + 2, Z + 10, 'packed_ice').fill(X + 10, y + 1, Z + 9, X + 12, y + 1, Z + 11, 'packed_ice').fill(X + 11, y + 2, Z + 9, X + 13, y + 2, Z + 9, 'packed_ice')
    k.fill(X + 11, y + 2, Z + 11, X + 13, y + 2, Z + 11, 'packed_ice').fill(X + 9, y + 3, Z + 10, X + 9, y + 5, Z + 10, 'packed_ice').set(X + 8, y + 5, Z + 10, 'packed_ice').set(X + 13, y + 2, Z + 10, 'packed_ice').set(X + 13, y + 3, Z + 9, 'packed_ice').set(X + 13, y + 3, Z + 11, 'packed_ice')
    k.set(X + 7, y + 5, Z + 10, 'gold_block')

    # the dancing. The floor goes round like the numbers on a dartboard and the band has a shell.
    y = P2 + 1
    for x in range(X - 14, X + 15):
        for z in range(Z - 14, Z + 15):
            d = math.hypot(x - X, z - Z)
            if 4.4 < d < 13.3:
                k.set(x, P2, z, 'polished_blackstone' if (int(math.degrees(math.atan2(z - Z, x - X)) % 360 / 22.5) + int((d - 4.4) / 3)) % 2 else 'calcite')
    sx = X + 9
    for i in range(-1, 8):
        for n in range(-7, 8):
            for j in range(0, 8):
                d = math.sqrt(i * i + j * j + n * n)
                if i >= 0 and 5.9 < d < 6.9:
                    k.set(sx + i, y + j, Z + n, 'gold_block' if i == 0 else 'smooth_quartz' if int(math.degrees(math.atan2(j, n)) / 20) % 2 else 'white_terracotta')
            if math.hypot(i, n) < 5.9 and abs(n) < 7:
                k.set(sx + i, y, Z + n, 'dark_oak_planks' if i >= 0 else 'dark_oak_stairs[facing=east]')
    for n, thing in ((-4, 'note_block'), (-2, 'dark_oak_fence'), (0, 'jukebox'), (2, 'dark_oak_fence'), (4, 'note_block')):
        k.set(sx + 3 - (abs(n) == 4), y + 1, Z + n, 'birch_stairs[facing=east]').set(sx + 1 - (abs(n) == 4), y + 1, Z + n, thing)
        if thing == 'dark_oak_fence':
            k.set(sx + 1, y + 2, Z + n, 'dark_oak_trapdoor[facing=west,half=bottom,open=false]')
    k.set(sx + 4, y + 1, Z - 2, 'white_concrete').set(sx + 4, y + 2, Z - 2, 'white_carpet').set(sx + 5, y + 1, Z, 'red_concrete').set(sx + 5, y + 2, Z, 'red_concrete').fill(sx + 4, y + 1, Z + 2, sx + 4, y + 2, Z + 2, 'dark_oak_planks').fill(sx + 4, y + 3, Z + 2, sx + 4, y + 4, Z + 2, 'dark_oak_fence')
    k.set(sx + 3, y + 6, Z, 'white_wool').set(sx + 3, y + 5, Z, 'lantern[hanging=true]')
    k.note(sx, y + 1, Z - 2, 'Order of the Day', '2 o\'clock\nThe band plays.\n\n3 o\'clock\nThe band plays.\n\n4 o\'clock\nGuests arrive.', 'We have asked them to be patient.\n\nThe guests are coming from the other one.', facing='west')
    # A piano, a bar and tables round the edge.
    px, pz = X + 2, Z + 9
    k.fill(px, y, pz, px + 3, y, pz + 2, 'polished_blackstone_slab[type=top]').set(px + 4, y, pz + 1, 'polished_blackstone_slab[type=top]').fill(px, y, pz, px, y, pz + 2, 'smooth_quartz_slab[type=top]').fill(px + 1, y + 1, pz + 2, px + 3, y + 2, pz + 2, 'black_concrete').set(px - 1, y, pz + 1, 'dark_oak_stairs[facing=west]').set(px + 1, y + 1, pz, 'white_candle[candles=3,lit=true]')
    for turn in range(238, 303, 2):
        a = math.radians(turn)
        k.set(X + math.cos(a) * 10.5, y, Z + math.sin(a) * 10.5, 'dark_oak_planks').set(X + math.cos(a) * 10.5, y + 1, Z + math.sin(a) * 10.5, 'polished_blackstone_slab[type=bottom]')
    for turn, things in ((248, ('barrel[facing=up]', 'decorated_pot')), (258, ('barrel[facing=south]', 'brewing_stand')), (269, ('cauldron',)), (280, ('barrel[facing=south]', 'decorated_pot')), (291, ('barrel[facing=up]', 'white_candle[candles=4,lit=true]'))):
        a = math.radians(turn)
        for j, thing in enumerate(things):
            k.set(X + math.cos(a) * 13.4, y + j, Z + math.sin(a) * 13.4, thing)
    tea_table(k, X - 9, y, Z - 7, 'potted_red_tulip', chair='dark_oak_stairs')
    tea_table(k, X - 9, y, Z + 7, 'white_candle[candles=3,lit=true]', chair='dark_oak_stairs')
    tea_table(k, X - 4, y, Z + 11, 'cake', chair='dark_oak_stairs')
    for turn in range(15, 360, 30):
        if not 330 < turn or turn < 30:
            a = math.radians(turn)
            q = round(X + math.cos(a) * 14.8), round(Z + math.sin(a) * 14.8)
            k.soft(q[0], y, q[1], 'polished_blackstone').soft(q[0], y + 1, q[1], 'birch_fence').soft(q[0], y + 2, q[1], 'birch_fence').soft(q[0], y + 3, q[1], 'lantern')

    # the high table, in a cake with the missing slice for its door.
    y = P3 + 1
    layers = ('sponge', 'sponge', 'red_concrete', 'smooth_quartz', 'sponge', 'sponge')
    for x in range(X - 8, X + 9):
        for z in range(Z - 8, Z + 9):
            d, a = math.hypot(x - X, z - Z), abs((math.degrees(math.atan2(z - Z, x - X)) - 90 + 180) % 360 - 180)
            if d > 7.5:
                continue
            if a > 24 or d < 2.6:
                k.set(x, y + 6, z, 'white_concrete')
                if d > 6.5:
                    k.fill(x, y, z, x, y + 5, z, 'white_concrete').set(x, y, z, 'smooth_quartz_stairs[facing=%s,half=bottom]' % ('east' if abs(x - X) > abs(z - Z) and x < X else 'west' if abs(x - X) > abs(z - Z) else 'south' if z < Z else 'north'))
                    k.set(x, y + 2, z, 'gold_block' if (x + z) % 4 == 0 else 'red_wool').set(x, y + 7, z, 'smooth_quartz_slab[type=bottom]')
                    if (x * 3 + z * 5) % 7 < 3:
                        k.set(x, y + 5, z, 'smooth_quartz').set(x, y + 4, z, 'smooth_quartz' if (x + z) % 3 == 0 else 'white_concrete')
                elif a < 36 and d > 3.4:
                    for j, b in enumerate(layers):
                        k.set(x, y + j, z, b)
            elif d > 2.6:
                k.air(x, y, z, x, y + 7, z)
    for turn in range(0, 360, 45):
        if turn != 90:
            a = math.radians(turn)
            k.set(X + math.cos(a) * 5, y + 7, Z + math.sin(a) * 5, 'red_concrete')
    for x in range(X - 3, X + 4):
        for z in range(Z - 3, Z + 4):
            if 2.36 < math.hypot(x - X, z - Z) < 3.4 and not (x < X - 1 and abs(z - Z) < 2):
                k.set(x, y, z, 'dark_oak_fence')
    k.fill(X - 1, y, Z - 5, X + 1, y, Z - 5, 'white_wool').set(X - 2, y, Z - 5, 'red_wool_stairs[facing=west]').set(X + 2, y, Z - 5, 'red_wool_stairs[facing=east]').set(X - 1, y + 1, Z - 5, PLATE).set(X + 1, y + 1, Z - 5, PLATE).set(X, y + 1, Z - 5, 'white_candle[candles=4,lit=true]')
    k.loot(X + 5, y, Z - 2, 'west').note(X - 5, y, Z - 3, 'High Table', 'Seats two.\n\nYou, and the other you.', 'Please do not compare hands. Please do not swap chairs. We will not be able to tell and it upsets the count.', facing='east')
    k.set(X + 5, y, Z + 2, 'barrel[facing=up]').set(X + 5, y + 1, Z + 2, 'cake').set(X - 5, y, Z + 2, 'dark_oak_slab[type=top]').set(X - 5, y + 1, Z + 2, 'potted_red_tulip').stand(X - 5, y, Z, -90, 'housekeep')
    k.fill(X + 6, y, Z, X + 6, y + 6, Z, 'ladder[facing=west]').set(X + 6, y + 7, Z, 'air')
    for x, z in ((X - 4, Z - 4), (X + 4, Z - 4), (X - 5, Z + 1), (X + 5, Z + 1)):
        k.set(x, y + 5, z, 'lantern[hanging=true]')
    k.set(X - 2, y + 7, Z + 3, 'white_wool_stairs[facing=north]').set(X + 2, y + 7, Z + 3, 'white_wool_stairs[facing=north]').set(X, y + 7, Z + 2, 'lantern').rug(X - 3, Z - 5, X + 3, Z - 3, y + 7, 'red', 'white')
    # Little cakes round the big one.
    for i, turn in enumerate(range(20, 360, 40)):
        a = math.radians(turn)
        if turn not in (60, 100):
            q = round(X + math.cos(a) * 9.2), round(Z + math.sin(a) * 9.2)
            k.set(q[0], y, q[1], ('red_wool', 'birch_planks', 'dark_oak_planks')[i % 3]).set(q[0], y + 1, q[1], ('white_carpet', 'red_carpet', 'white_carpet')[i % 3])
    for x in (X - 3, X + 3):
        k.set(x, y, Z + 9, 'polished_blackstone').set(x, y + 1, Z + 9, 'lantern')
    # The handle it is carried by, with the best view of the garden.
    for x in range(X - 6, X + 7):
        for j in range(y + 6, y + 19):
            q = math.hypot(x - X, j - y - 12.4) - 4.4
            for z in (Z - 1, Z, Z + 1):
                if q * q + (z - Z) ** 2 < 1.15:
                    k.set(x, j, z, 'gold_block' if (z != Z or (x + j) % 3) else 'yellow_terracotta')
    # Bulbs under the plates.
    for level, r, n, long in ((P2, 15.4, 16, 1), (P2, 9.6, 8, 0), (P3, 10, 10, 0), (P1, 17, 12, 0), (P1, 11, 8, 0)):
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            x, z = round(X + math.cos(a) * r), round(Z + math.sin(a) * r)
            y = level
            while not k.b.empty(x, y, z):
                y -= 1
            if k.b.empty(x, y - 1 - long, z) and k.b.empty(x, y - 2 - long, z):
                for j in range(long):
                    k.set(x, y - j, z, 'iron_chain[axis=y]')
                k.set(x, y - long, z, 'lantern[hanging=true]')
    # the yard under it. Everything that goes up there comes down here to be washed, and nothing has come down.
    k.path([(X - 8, Z), (X - 20, Z + 6), (X - 14, Z + 25), (X, Z + 36)], 2, 'cc:swept_path', 0)
    for z in range(Z + 6, Z + 11):
        k.set(X - 14, 1, z, 'water_cauldron[level=3]' if z % 2 else 'dark_oak_planks').set(X - 15, 1, z, 'dark_oak_planks').set(X - 15, 2, z, 'dark_oak_slab[type=bottom]')
    k.set(X - 14, 2, Z + 6, 'white_wool_slab[type=bottom]').set(X - 14, 2, Z + 8, PLATE)
    for i, (x, z) in enumerate(((-11, 14), (-9, 15), (-7, 16), (-10, 17), (-8, 18))):
        k.set(X + x, 1, Z + z, 'smooth_quartz').set(X + x, 2, Z + z, 'smooth_quartz' if i % 2 else 'smooth_quartz_slab[type=bottom]')
        k.set(X + x, 2 + i % 2, Z + z, 'smooth_quartz_slab[type=bottom]')
    k.crates(X + 2, 1, Z - 14, 9, ('barrel[facing=up]', 'barrel[facing=north]', 'composter[level=0]'), 3).crates(X + 13, 1, Z - 10, 7, ('barrel[facing=up]', 'barrel[facing=west]', 'hay_block[axis=x]'), 3)
    k.loot(X + 6, 1, Z - 12, 'west', kind='barrel')
    for i in range(6):
        k.set(X + 6 + i, 1, Z + 16, 'birch_stairs[facing=south]').set(X + 6 + i, 2, Z + 16, 'birch_stairs[facing=north,half=top]').set(X + 7 + i, 1, Z + 13, 'birch_stairs[facing=south]')
    k.table(X + 13, 1, Z + 3, 2, 3, 'dark_oak').chair(X + 12, 1, Z + 4, 'east', 'dark_oak_stairs').chair(X + 15, 1, Z + 4, 'west', 'dark_oak_stairs').set(X + 13, 2, Z + 3, 'lantern').set(X + 14, 2, Z + 5, 'cake[bites=1]').set(X + 13, 2, Z + 4, PLATE).stand(X + 12, 1, Z + 7, 120, 'housekeep')
    k.note(X + 16, 1, Z + 2, 'Below', 'Plates out: one hundred and forty four.\n\nPlates back: none.', 'If they do not come today we wash them anyway. They are clean. We wash them anyway.', facing='west')
    k.scatter(X - 25, Z - 25, X + 25, Z + 27, 1, {'short_grass': 5, 'azure_bluet': 2, 'white_tulip': 1, 'red_tulip': 1}, 0.12, ('grass_block', 'moss_block', 'cc:mown_turf'))
    return finish(k)


# the house Division 1 took apart

PINE = 'stripped_spruce_log[axis=%s]'


def crib(k, x, z, y0, y1):
    """Four baulks to a course, laid crosswise, the way a house is held up while somebody looks under it."""
    for y in range(y0, y1 + 1):
        for i in (0, 1):
            for j in (0, 1):
                k.set(x + i, y, z + j, PINE % ('x' if y % 2 else 'z'))
    return k


def chalk(k, x0, z0, x1, z1, block='white_concrete'):
    """A dashed line on the ground between two points."""
    n = max(abs(x1 - x0), abs(z1 - z0))
    for i in range(n + 1):
        if i % 3 != 2:
            k.set(x0 + (x1 - x0) * i / max(1, n), 0, z0 + (z1 - z0) * i / max(1, n), block)
    return k


def painted(k, x, z, text, block='white_concrete'):
    """Figures painted on the ground, the right way up for somebody who comes from the south."""
    from joinery import LETTERS as SHAPES
    for ch in text:
        rows = SHAPES[ch].split()
        for j, row in enumerate(rows):
            for i, q in enumerate(row):
                if q == '#':
                    k.set(x + i, 0, z + j, block)
        x += len(rows[0]) + 1
    return k


def piece(k, x0, z0, x1, z1, y0, y1, out, body, base=None, top='smooth_quartz'):
    """A wall cut loose from its house, with teeth at both ends where the bricks were bonded into the next one."""
    n = abs(x1 - x0) + abs(z1 - z0)
    for i in range(n + 1):
        x, z = (x0 + i, z0) if z0 == z1 else (x0, z0 + i)
        for y in range(y0, y1 + 1):
            if i in (0, n) and y % 2:
                continue
            k.set(x, y, z, base if base and y == y0 else top if y == y1 else body)
        dx, dz = DIRS[out]
        if 0 < i < n:
            k.set(x + dx, y1, z + dz, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[out])
            if base:
                k.set(x + dx, y0, z + dz, 'polished_blackstone_slab[type=bottom]')
    return k


def division_one(c):
    k = Mason(c.build('twin_division_one', (58, 50, 57), 'Division 1 moved into the Twin and took years to notice it was the wrong world. This is the house they lived in. When they knew, they took it apart to find what was different, '
                      'laid every piece where it came off and found that all of it was there'))
    X, Z = 28, 27
    brick = {'bricks': 9, 'granite': 1}
    paper = 'white_terracotta'
    S = 'smooth_quartz'
    # the yard, chalked out like a drawing.
    for x in range(58):
        for z in range(57):
            d = max(abs(x - 28) - 20, 0) ** 2 + max(abs(z - 28) - 20, 0) ** 2
            if d < 56 + 14 * math.sin(x * 0.5) * math.sin(z * 0.43 + 1):
                k.set(x, 0, z, {'cc:mown_turf': 4, 'grass_block': 4, 'moss_block': 1})
    k.path([(X, 56), (X, 39)], 3, 'cc:swept_path', 0).path([(X, 47), (12, 47), (9, 42)], 2, 'cc:swept_path', 0).path([(X, 47), (46, 46), (48, 31)], 2, 'cc:swept_path', 0)
    for x in (X - 8, X + 8):
        chalk(k, x, Z + 7, x, Z + 10).fill(x, 0, Z - 10, x, 0, Z - 7, 'air')
        chalk(k, x, Z - 10, x, Z - 7)
    for z in (Z - 6, Z + 6):
        chalk(k, X - 12, z, X - 9, z)
        chalk(k, X + 9, z, X + 12, z)

    # the ground floor, with everything on it where it stood.
    k.fill(X - 8, 0, Z - 6, X + 8, 0, Z + 6, 'polished_blackstone_bricks').fill(X - 8, 1, Z - 6, X + 8, 1, Z + 6, 'oak_planks').ring(X - 8, 1, Z - 6, X + 8, 1, Z + 6, 'stripped_oak_log[axis=x]')
    for z in range(Z - 6, Z + 7):
        for x in (X - 8, X + 8):
            k.set(x, 1, z, 'stripped_oak_log[axis=z]')
    k.fill(X - 1, 1, Z + 7, X + 1, 1, Z + 7, 'stone_brick_stairs[facing=north]').set(X - 4, 1, Z - 7, 'stone_brick_stairs[facing=south]')
    for x, z in ((X - 8, Z - 6), (X + 7, Z - 6), (X - 8, Z + 5), (X + 7, Z + 5)):
        crib(k, x, z, 2, 11)
    # Its walls, five paces off.
    piece(k, X - 8, Z + 11, X + 8, Z + 11, 1, 6, 'south', brick, 'stone_bricks')
    piece(k, X - 8, Z - 11, X + 8, Z - 11, 1, 6, 'north', brick, 'stone_bricks')
    piece(k, X - 13, Z - 6, X - 13, Z + 6, 1, 6, 'west', brick, 'stone_bricks')
    piece(k, X + 13, Z - 6, X + 13, Z + 6, 1, 6, 'east', brick, 'stone_bricks')
    for x in (X - 5, X + 5):
        k.window(x, 2, Z + 11, 'south', 3, 3, sill='quartz_stairs', shutters='dark_oak_trapdoor')
    k.window(X + 4, 2, Z - 11, 'north', 3, 3, sill='quartz_stairs', shutters='dark_oak_trapdoor').window(X - 13, 2, Z, 'west', 3, 3, sill='quartz_stairs', shutters='dark_oak_trapdoor').window(X + 13, 2, Z, 'east', 3, 3, sill='quartz_stairs', shutters='dark_oak_trapdoor')
    k.fill(X - 1, 1, Z + 11, X + 1, 4, Z + 11, S).air(X, 1, Z + 11, X, 2, Z + 11).set(X, 3, Z + 11, 'glass_pane').air(X, 1, Z + 12, X, 1, Z + 12).door(X, 1, Z + 11, 'south', 'dark_oak_door', opened=True)
    k.fill(X - 2, 1, Z + 13, X - 2, 3, Z + 13, S).fill(X + 2, 1, Z + 13, X + 2, 3, Z + 13, S).fill(X - 2, 4, Z + 12, X + 2, 4, Z + 13, 'polished_blackstone_slab[type=bottom]').set(X, 3, Z + 12, 'lantern[hanging=true]').set(X, 4, Z + 12, 'polished_blackstone')
    k.fill(X - 5, 1, Z - 11, X - 3, 4, Z - 11, S).air(X - 4, 1, Z - 11, X - 4, 2, Z - 11).set(X - 4, 3, Z - 11, 'glass_pane').air(X - 4, 1, Z - 12, X - 4, 1, Z - 12).door(X - 4, 1, Z - 11, 'north', 'dark_oak_door', opened=True)
    # Props, so that they stay five paces off.
    for x in (X - 7, X - 3, X + 3, X + 7):
        for j in range(4):
            k.set(x, 5 - j, Z + 12 + j, PINE % 'z' if j else 'dark_oak_planks').soft(x, 5 - j, Z - 12 - j, PINE % 'z')
    for z in (Z - 5, Z + 5):
        for j in range(4):
            k.set(X - 14 - j, 5 - j, z, PINE % 'x').set(X + 14 + j, 5 - j, z, PINE % 'x')

    # the first floor, lifted by exactly the height of the stair.
    F = 13
    for x in (X - 7, X - 3, X + 3, X + 7):
        k.fill(x, F - 1, Z - 10, x, F - 1, Z + 10, PINE % 'z')
    for z in (Z - 5, Z, Z + 5):
        for x in list(range(X - 12, X - 7)) + list(range(X + 8, X + 13)):
            k.set(x, F - 1, z, PINE % 'x')
    k.fill(X - 8, F, Z - 6, X + 8, F, Z + 6, 'oak_planks')
    for z in range(Z - 6, Z + 7):
        for x in (X - 8, X + 8):
            k.set(x, F, z, 'stripped_oak_log[axis=z]')
    for x in range(X - 7, X + 8):
        k.set(x, F, Z - 6, 'stripped_oak_log[axis=x]').set(x, F, Z + 6, 'stripped_oak_log[axis=x]')
    piece(k, X - 8, Z + 9, X + 8, Z + 9, F, F + 5, 'south', brick)
    piece(k, X - 8, Z - 9, X + 8, Z - 9, F, F + 5, 'north', brick)
    piece(k, X - 11, Z - 6, X - 11, Z + 6, F, F + 5, 'west', brick)
    piece(k, X + 11, Z - 6, X + 11, Z + 6, F, F + 5, 'east', brick)
    for x in (X - 5, X, X + 5):
        k.window(x, F + 1, Z + 9, 'south', 2 if x != X else 1, 3, sill='quartz_stairs', shutters='dark_oak_trapdoor')
        k.window(x, F + 1, Z - 9, 'north', 2 if x != X else 1, 3, sill='quartz_stairs', shutters='dark_oak_trapdoor')
    k.window(X + 11, F + 1, Z, 'east', 3, 3, sill='quartz_stairs', shutters='dark_oak_trapdoor')

    # the ceiling, which is where things were put that nobody wanted to count, and the two halves of the roof.
    G = 20
    k.fill(X - 8, G, Z - 6, X + 8, G, Z + 6, 'spruce_planks').ring(X - 8, G, Z - 6, X + 8, G, Z + 6, 'stripped_oak_log[axis=x]')
    for x, z in ((X - 8, Z - 6), (X + 8, Z - 6), (X - 8, Z + 6), (X + 8, Z + 6)):
        k.fill(x, F + 1, z, x, G - 1, z, PINE % 'y')
    for x in (X - 5, X + 5):
        k.fill(x, G - 1, Z - 6, x, G - 1, Z + 6, PINE % 'z')
    for q in range(9):
        for x in range(X - 9, X + 10):
            edge = abs(x - X) == 9
            for z, up in ((Z + 11 - q, 'north'), (Z - 11 + q, 'south')):
                k.set(x, G + 2 + q, z, ('smooth_quartz_stairs' if edge else SLATE if (x + q) % 5 else 'polished_blackstone_brick_stairs') + '[facing=%s]' % up)
                if q < 8:
                    k.set(x, G + 2 + q, z + (-1 if up == 'north' else 1), 'spruce_planks' if not edge else S)
    for x in (X - 7, X, X + 7):
        for z, h in ((Z + 6, 6), (Z - 6, 6), (Z + 4, 8), (Z - 4, 8)):
            k.fill(x, G + 1, z, x, G + h, z, PINE % 'y')
    k.fill(X - 10, G + 11, Z, X + 10, G + 11, Z, 'polished_blackstone')
    for x in (X - 7, X + 7):
        k.fill(x, G + 1, Z, x, G + 10, Z, PINE % 'y').fill(x, G + 9, Z - 3, x, G + 9, Z + 3, PINE % 'z')
    # The two gable ends, out on beams.
    for x, out in ((X - 12, 'west'), (X + 12, 'east')):
        for z in (Z - 5, Z, Z + 5):
            k.fill(min(x, X), G, z, max(x, X), G, z, PINE % 'x') if abs(z - Z) == 5 else k.fill(min(x, x + (X - x) // 3), G, z, max(x, x + (X - x) // 3), G, z, PINE % 'x')
        for dz in range(-6, 7):
            for j in range(8 - abs(dz)):
                k.set(x, G + 1 + j, Z + dz, brick)
            k.set(x, G + 8 - abs(dz), Z + dz, 'smooth_quartz_stairs[facing=%s]' % ('north' if dz > 0 else 'south') if dz else S)
        k.window(x, G + 3, Z, out, 1, 2, sill='quartz_stairs')
    k.fill(X - 8, G, Z - 6, X + 8, G, Z + 6, 'spruce_planks').ring(X - 8, G, Z - 6, X + 8, G, Z + 6, 'stripped_oak_log[axis=x]')
    for z in range(Z - 5, Z + 6):
        k.set(X - 8, G + 1, z, 'oak_fence').set(X + 8, G + 1, z, 'oak_fence')

    # the chimney in three. The fire in the lowest is in, and so is the one above it.
    k.fill(X - 1, 2, Z - 1, X + 1, 7, Z + 1, brick).fill(X - 1, F + 1, Z - 1, X + 1, G, Z + 1, brick).fill(X - 1, G + 13, Z - 1, X + 1, G + 18, Z + 1, brick)
    for x, z in ((X - 1, Z - 1), (X + 1, Z + 1), (X + 1, Z - 1)):
        k.set(x, 7, z, 'air').set(x, G + 13, z, 'air')
    for y in (2, F + 1):
        k.set(X - 1, y, Z, 'campfire[lit=true,facing=west]').set(X - 1, y + 1, Z, 'air').set(X - 2, y + 2, Z - 1, 'smooth_quartz_slab[type=bottom]').set(X - 2, y + 2, Z, 'smooth_quartz_slab[type=bottom]').set(X - 2, y + 2, Z + 1, 'smooth_quartz_slab[type=bottom]')
        k.fill(X - 2, y, Z - 1, X - 2, y + 1, Z - 1, S).fill(X - 2, y, Z + 1, X - 2, y + 1, Z + 1, S)
    k.set(X + 2, 2, Z, 'smoker[facing=east,lit=true]').set(X + 2, 3, Z, 'cauldron').set(X + 2, 2, Z - 1, 'furnace[facing=east,lit=true]').set(X + 2, 2, Z + 1, 'polished_blackstone').set(X + 2, 3, Z + 1, 'decorated_pot')
    for x in range(X - 2, X + 3):
        k.soft(x, G + 17, Z - 2, 'smooth_quartz_stairs[facing=south,half=top]').soft(x, G + 17, Z + 2, 'smooth_quartz_stairs[facing=north,half=top]')
    k.set(X - 1, G + 19, Z, 'decorated_pot').set(X + 1, G + 19, Z, 'decorated_pot').fill(X, G + 19, Z, X, G + 21, Z, 'iron_chain[axis=y]')

    # the crane that did it.
    B, tar = G + 22, 'stripped_dark_oak_log[axis=%s]'
    for y in range(0, B):
        for dx in (-1, 1):
            for dz in (-1, 1):
                k.set(X + 21 + dx, y, Z + dz, tar % 'y')
        if y % 5 == 0:
            k.ring(X + 20, y, Z - 1, X + 22, y, Z + 1, 'dark_oak_planks')
        elif y > 3 and y % 5 in (2, 3):
            for dx, dz in ((0, -1), (0, 1)):
                k.set(X + 21 + dx, y, Z + dz, 'dark_oak_fence')
    k.fill(X + 18, 0, Z - 3, X + 24, 0, Z + 3, 'polished_blackstone_bricks').fill(X + 19, 1, Z - 2, X + 23, 1, Z - 2, tar % 'x').fill(X + 19, 1, Z + 2, X + 23, 1, Z + 2, tar % 'x').air(X + 20, 1, Z, X + 21, 3, Z)
    for z in (Z - 1, Z + 1):
        k.truss((X - 3, B, z), (X + 28, B, z), tar % 'x', 3, 'dark_oak_fence', 4)
    k.fill(X - 3, B, Z, X + 28, B, Z, 'spruce_planks').fill(X + 25, B - 3, Z - 1, X + 28, B - 1, Z + 1, brick).set(X - 3, B + 1, Z, 'dark_oak_fence').set(X + 28, B + 1, Z, 'dark_oak_fence').set(X - 3, B + 2, Z, 'lantern')
    for j in range(5):
        k.fill(X + 21 - (4 - j) // 2, B + 3 + j, Z, X + 21 + (4 - j) // 2, B + 3 + j, Z, tar % 'x')
    # Its cab, with everything laid out to the inch.
    C = B - 6
    k.fill(X + 18, C, Z - 3, X + 24, C, Z + 3, 'dark_oak_planks').ring(X + 18, C + 1, Z - 3, X + 24, C + 5, Z + 3, 'glass_pane').air(X + 19, C + 1, Z - 2, X + 23, C + 5, Z + 2)
    for x in (X + 18, X + 21, X + 24):
        for z in (Z - 3, Z, Z + 3):
            if (x, z) != (X + 21, Z):
                k.fill(x, C + 1, z, x, C + 5, z, tar % 'y')
    k.ring(X + 18, C + 1, Z - 3, X + 24, C + 1, Z + 3, 'dark_oak_planks')
    for x in range(X + 17, X + 26):
        for z in range(Z - 4, Z + 5):
            if abs(x - X - 21) == 4 or abs(z - Z) == 4:
                k.soft(x, C + 5, z, SLATE + '[facing=%s]' % ('east' if x == X + 17 else 'west' if x == X + 25 else 'south' if z < Z else 'north'))
    k.fill(X + 22, 1, Z, X + 22, B, Z, 'dark_oak_planks').fill(X + 21, 1, Z, X + 21, B, Z, 'ladder[facing=west]')
    for dx in (-1, 1):
        for dz in (-1, 1):
            k.fill(X + 21 + dx, C + 1, Z + dz, X + 21 + dx, C + 5, Z + dz, 'air')
    k.set(X + 20, C, Z, 'dark_oak_planks').set(X + 19, C + 1, Z - 2, 'dark_oak_planks').set(X + 19, C + 1, Z + 2, 'dark_oak_planks').set(X + 19, C + 2, Z - 2, 'lever[face=floor,facing=west]').set(X + 19, C + 2, Z + 2, 'lantern').set(X + 20, C + 1, Z - 2, 'dark_oak_stairs[facing=east]')
    k.loot(X + 23, C + 1, Z + 2, 'west', kind='barrel').note(X + 23, C + 1, Z - 2, 'Crane Book', 'Morning. Front door off. Numbered. Laid in its place.', 'Night. One piece goes back up. Always the front door. Always shut.', 'We asked who. The kettle was warm.', facing='west')
    k.set(X + 23, C + 1, Z, 'dark_oak_slab[type=top]').set(X + 23, C + 2, Z, 'potted_red_tulip')

    # the stair on its own. Thirteen steps with a light to each.
    for i in range(13):
        z = Z + 15 - i
        for x in range(8, 11):
            k.set(x, 1 + i, z, ('red_wool' if x == 9 else 'oak') + '_stairs[facing=north]')
            if i:
                k.set(x, i, z, 'oak_stairs[facing=south,half=top]')
        k.fill(7, max(1, i), z, 7, 1 + i, z, 'oak_planks').set(7, 2 + i, z, 'white_candle[candles=1,lit=true]').fill(11, max(1, i), z, 11, 1 + i, z, 'oak_planks').set(11, 2 + i, z, 'dark_oak_fence')
        if i in (4, 8, 12):
            for x in (7, 11):
                k.fill(x, 0, z, x, i - 1, z, PINE % 'y')
    k.fill(7, F, Z - 1, 11, F, Z + 2, 'oak_planks').fill(11, F, Z - 1, X - 9, F, Z + 1, 'spruce_planks')
    for x, z in ((7, Z - 1), (11, Z - 1)):
        k.fill(x, 0, z, x, F - 1, z, PINE % 'y')
    k.fill(7, F + 1, Z - 1, 7, F + 1, Z + 2, 'dark_oak_fence').fill(8, F + 1, Z - 1, 11, F + 1, Z - 1, 'dark_oak_fence').set(11, F + 1, Z + 2, 'dark_oak_fence').set(7, F + 1, Z - 1, OAK).set(7, F + 2, Z - 1, 'lantern')
    k.air(X - 11, F + 1, Z - 1, X - 11, F + 3, Z + 1).fill(X - 11, F + 4, Z - 1, X - 11, F + 4, Z + 1, S)

    # what is on the floors. Nobody took the furniture off, because it was in the right place.
    k.rug(X - 7, Z - 2, X - 3, Z + 2, 2, 'red', 'black').air(X - 5, 2, Z - 1, X - 5, 2, Z + 1).chair(X - 5, 2, Z - 1, 'east', 'red_wool_stairs').chair(X - 5, 2, Z + 1, 'east', 'red_wool_stairs').set(X - 5, 2, Z, 'dark_oak_slab[type=bottom]')
    k.table(X - 5, 2, Z + 4, 3, 1, 'oak').chair(X - 6, 2, Z + 4, 'east', 'oak_stairs').chair(X - 2, 2, Z + 4, 'west', 'oak_stairs').chair(X - 4, 2, Z + 3, 'south', 'oak_stairs').chair(X - 5, 2, Z + 5, 'north', 'oak_stairs').chair(X - 3, 2, Z + 5, 'north', 'oak_stairs')
    k.set(X - 5, 3, Z + 4, PLATE).set(X - 4, 3, Z + 4, 'white_candle[candles=2,lit=true]').set(X - 3, 3, Z + 4, PLATE)
    k.fill(X - 6, 2, Z - 5, X - 4, 4, Z - 5, 'bookshelf').set(X - 5, 3, Z - 5, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]').set(X - 6, 5, Z - 5, 'decorated_pot').set(X - 4, 5, Z - 5, 'lantern')
    clock(k, X - 2, 2, Z - 5, 'south')
    k.fill(X + 3, 2, Z - 5, X + 6, 2, Z - 5, 'smooth_stone').set(X + 4, 2, Z - 5, 'water_cauldron[level=3]').set(X + 6, 2, Z - 5, 'crafting_table').set(X + 3, 3, Z - 5, 'cake').set(X + 5, 3, Z - 5, PLATE).set(X + 6, 3, Z - 5, 'lantern')
    k.table(X + 4, 2, Z + 3, 2, 2, 'oak').set(X + 4, 3, Z + 3, 'white_candle[candles=1,lit=true]').set(X + 5, 3, Z + 4, 'pumpkin').chair(X + 6, 2, Z + 3, 'west', 'oak_stairs').chair(X + 3, 2, Z + 4, 'east', 'oak_stairs').set(X + 2, 2, Z + 5, 'barrel[facing=up]').set(X + 3, 2, Z + 5, 'barrel[facing=north]').set(X + 2, 3, Z + 5, 'potted_fern')
    k.set(X + 7, 2, Z - 2, 'barrel[facing=west]').set(X + 7, 2, Z - 1, 'composter[level=4]')
    y = F + 1
    for z0, z1 in ((Z - 5, Z - 3), (Z + 3, Z + 5)):
        k.fill(X, y, z0, X, y + 3, z1, paper).fill(X, y, z0, X, y, z1, 'dark_oak_planks').fill(X, y + 4, z0, X, y + 4, z1, 'smooth_quartz_slab[type=bottom]')
    for z, way in ((Z - 4, 'north'), (Z + 4, 'south')):
        for x, col in ((X - 6, 'white'), (X - 3, 'white')):
            k.bed(x, y, z, way, col)
        k.set(X - 5, y, z + DIRS[way][1], 'dark_oak_slab[type=top]').set(X - 5, y + 1, z + DIRS[way][1], 'white_candle[candles=1,lit=true]' if way == 'north' else 'potted_white_tulip')
    k.rug(X - 6, Z - 2, X - 3, Z + 2, y, 'red')
    k.bed(X + 5, y, Z - 4, 'north', 'white').set(X + 4, y, Z - 5, 'dark_oak_slab[type=top]').set(X + 4, y + 1, Z - 5, 'lantern').set(X + 2, y, Z - 5, 'barrel[facing=up]').set(X + 2, y + 1, Z - 5, 'white_wool')
    k.stand(X + 7, y, Z - 2, 90, 'housekeep').stand(X + 7, y, Z + 1, 90, 'plate').fill(X + 5, y, Z + 5, X + 6, y, Z + 5, 'dark_oak_planks').set(X + 5, y + 1, Z + 5, 'lantern').chair(X + 5, y, Z + 4, 'south', 'dark_oak_stairs').set(X + 3, y, Z + 5, 'water_cauldron[level=1]').set(X + 2, y, Z + 5, 'dark_oak_slab[type=top]').set(X + 2, y + 1, Z + 5, 'white_wool_slab[type=bottom]')
    # Up to the ceiling. What they wrote is there, and a chest nobody has numbered.
    k.fill(X + 2, y, Z, X + 2, G, Z, 'ladder[facing=east]')
    y = G + 1
    k.loot(X - 6, y, Z, 'east').note(X - 4, y, Z - 2, 'Differences', 'DIVISION 1\n\nDifferences found, year 1.\n\nNone.', 'Year 2.\n\nThe kettle is warm when we come in.', 'Year 4.\n\nAltmann counted the stairs at home from memory. Thirteen. There are thirteen here. He says that is what is wrong.',
           'Year 6.\n\nWe are not at home. We have not been at home for six years. The beds were made the whole time and none of us made them.', 'Year 7.\n\nWe took it apart. All of it is here. There is nothing in it that is not ours and it is not our house.', facing='south')
    k.set(X - 6, y, Z + 2, 'barrel[facing=up]').set(X - 6, y + 1, Z + 2, 'lantern').set(X - 5, y, Z + 3, 'barrel[facing=north]').set(X + 5, y, Z - 2, 'white_wool').set(X + 6, y, Z - 2, 'white_wool_stairs[facing=east]').set(X + 5, y, Z + 2, 'oak_stairs[facing=south]').set(X + 5, y + 1, Z + 2, 'oak_stairs[facing=north,half=top]').set(X + 4, y, Z + 3, 'decorated_pot').set(X + 6, y, Z + 1, 'chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_3_occupied=true]')
    k.set(X + 3, y, Z - 3, 'barrel[facing=up]').set(X + 3, y + 1, Z - 3, 'red_wool').set(X - 3, y, Z + 3, 'cauldron')

    # the yard: every loose thing they own, in rows, with a number to each row.
    def plot(x0, z0, x1, z1, number=None):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                k.set(x, 0, z, 'white_concrete' if (x in (x0, x1) or z in (z0, z1)) and (x + z) % 3 else 'cc:mown_turf')
        if number:
            painted(k, x0, z1 + 2, number)
    painted(k, X + 11, Z + 15, '1')
    painted(k, X + 14, Z - 14, '2')
    painted(k, X - 12, Z - 16, '3')
    painted(k, X - 16, Z + 6, '4')
    plot(5, 5, 15, 12, '5')
    for x in (6, 9, 11, 14):
        for z in (7, 10):
            k.chair(x, 1, z, 'south', 'oak_stairs' if x < 10 else 'dark_oak_stairs')
    plot(19, 3, 38, 9)
    painted(k, 40, 4, '6')
    for i, kind in enumerate(('oak_door', 'dark_oak_door', 'birch_door', 'spruce_door', 'oak_door')):
        x = 20 + i * 4
        k.fill(x, 1, 6, x + 2, 3, 6, S).door(x + 1, 1, 6, 'south', kind, opened=i == 3).set(x + 1, 3, 6, S)
        if i == 1:
            k.set(x + 1, 1, 5, 'red_carpet').set(x + 1, 4, 6, 'lantern')
    plot(43, 9, 53, 19)
    painted(k, 49, 3, '7')
    for i, x in enumerate((44, 47, 50)):
        for j, z in enumerate((10, 13, 16)):
            h = (2, 2, 1)[(i + j) % 3]
            k.fill(x, 1, z, x + 1, h, z + 1, 'bricks' if i < 2 else 'deepslate_tiles').set(x, h + 1, z, 'white_carpet')
    plot(44, 35, 53, 43)
    painted(k, 49, 45, '8')
    k.fill(45, 1, 36, 49, 1, 38, 'smooth_quartz').fill(46, 1, 37, 48, 1, 37, 'water').set(45, 2, 37, 'waxed_cut_copper_stairs[facing=west,half=top]').set(51, 1, 36, 'water_cauldron[level=1]').set(51, 1, 38, 'quartz_stairs[facing=north]').set(52, 1, 38, 'quartz_stairs[facing=north]')
    for i in range(4):
        k.fill(45 + i * 2, 1, 41, 45 + i * 2, 2 + i % 2, 41, 'oak_planks').set(46 + i * 2, 1, 41, 'oak_slab[type=bottom]')
    # The windows, in a rack.
    plot(15, 49, 24, 54)
    painted(k, 19, 43, '9')
    for i in range(3):
        k.fill(16, 1, 50 + i * 2 - (i > 1), 16, 1, 50 + i * 2 - (i > 1), 'oak_planks')
        z = 50 + i + i // 2
        for x in range(17, 23):
            for j in range(1, 4):
                k.set(x, j, z, S if x in (17, 22) or j in (1, 3) and x % 2 else 'glass_pane')
    # The tree, beside the place it was.
    k.disc(47, 0, 51, 2, 'coarse_dirt').disc(47, 0, 51, 3, 'white_concrete', inner=3).fill(51, 1, 49, 53, 2, 51, 'rooted_dirt').set(51, 2, 49, 'dirt').tree(52, 3, 50, 5, 'birch_log', 'birch_leaves', 3)
    # What they counted, on a board. Nobody has written down what of.
    group = ('.w.w.w.wr', '.w.w.wrw.', '.w.wrw.w.', '.wrw.w.w.', 'rw.w.w.w.')
    for i in range(21):
        for j in range(7):
            ch = '.'
            if 0 < j < 6 and i % 10 < 10 and 0 < i < 20 and i != 10:
                ch = group[5 - j][(i - 1) % 10]
            k.set(32 + i, 2 + j, 53, {'w': 'white_concrete', 'r': 'red_concrete', '.': 'black_concrete'}[ch])
    for x in (31, 53):
        k.fill(x, 0, 53, x, 9, 53, OAK)
    for x in (36, 42, 48):
        k.fill(x, 1, 52, x, 8, 52, OAK)
    k.fill(42, 1, 54, 42, 8, 54, OAK)
    for x0 in (32, 43):
        k.fill(x0, 2, 54, x0 + 9, 2, 54, 'dark_oak_slab[type=top]').set(x0 + 2, 3, 54, 'white_candle[candles=3,lit=false]').set(x0 + 7, 3, 54, 'red_candle[candles=2,lit=false]')
    k.fill(32, 1, 53, 52, 1, 53, 'dark_oak_planks').fill(31, 9, 53, 53, 9, 53, 'dark_oak_slab[type=bottom]').set(34, 1, 54, 'white_candle[candles=2,lit=false]').set(40, 1, 54, 'cauldron')
    # The fence, a panel here and a panel there, and the gate standing on its own.
    for x in range(8, 52, 7):
        k.fill(x, 1, 2, x + 4, 1, 2, 'birch_fence') if k.b.get(x, 0, 2) and k.b.get(x + 4, 0, 2) else None
    for z in range(8, 48, 7):
        for x in (2, 55):
            k.fill(x, 1, z, x, 1, z + 4, 'birch_fence') if k.b.get(x, 0, z) and k.b.get(x, 0, z + 4) else None
    for x in (X - 2, X + 2):
        k.fill(x, 1, 54, x, 2, 54, S).set(x, 3, 54, 'lantern')
    k.set(X + 4, 1, 48, 'birch_fence').set(X + 5, 1, 48, 'birch_fence_gate[facing=south,open=false]').set(X + 6, 1, 48, 'birch_fence')
    for x, z in ((X - 3, 45), (X + 3, 43), (14, 45), (44, 47), (17, 14), (41, 12)):
        k.lamp(x, 1, z, 3, 'dark_oak_fence', foot='polished_blackstone')
    k.note(X - 3, 1, 50, 'Parts List', 'House, one.\n\nIn pieces, four thousand one hundred and nine.', 'All of it is ours. We checked.\n\nIt is not our house.', 'Please walk between the lines. Please do not put anything back. It is being put back already.', facing='south')
    k.scatter(1, 1, 56, 55, 1, {'short_grass': 6, 'azure_bluet': 1, 'oxeye_daisy': 1}, 0.05, ('grass_block', 'moss_block', 'cc:mown_turf'))
    return finish(k)


# the two houses and the floor

IVORY = {'smooth_quartz': 5, 'quartz_bricks': 3}
DARK = (('smooth_quartz', 'polished_blackstone'), ('quartz_bricks', 'polished_blackstone_bricks'), ('quartz_pillar[axis=y]', 'polished_blackstone'), ('quartz_stairs', 'polished_blackstone_brick_stairs'), ('quartz_slab', 'polished_blackstone_brick_slab'),
        ('chiseled_quartz_block', 'chiseled_polished_blackstone'), ('white_concrete_', 'deepslate_tile_'), ('white_concrete', 'deepslate_tiles'), ('light_gray_concrete', 'black_concrete'), ('white_', 'black_'), ('calcite', 'blackstone'), ('birch_', 'dark_oak_'),
        ('lantern', 'soul_lantern'), ('campfire', 'soul_campfire'), ('potted_white_tulip', 'potted_wither_rose'), ('azalea_leaves', 'dark_oak_leaves'))


def dark(block):
    """The same block in the other house."""
    for a, b in DARK:
        if block.startswith(a):
            return b + block[len(a):]
    return block


def order(k, x0, z0, x1, z1, out, y0, y1, posts=(), wins=(), body=IVORY, courses=(9,), cornice=True):
    """One face of a palace. posts are steps along it that carry a pilaster, wins its windows as (step, y, width, height). It stands two deep where it can."""
    ax, (ox, oz) = 'x' if z0 == z1 else 'z', DIRS[out]
    n = abs(x1 - x0) + abs(z1 - z0)

    def at(i, d=0):
        return (min(x0, x1) + i, z0 + oz * d) if ax == 'x' else (x0 + ox * d, min(z0, z1) + i)
    for i in range(n + 1):
        (x, z), (u, w) = at(i), at(i, 1)
        k.fill(x, y0, z, x, y1, z, body).set(u, y0, w, 'quartz_bricks').set(u, y0 + 1, w, 'smooth_quartz_slab[type=bottom]')
        for y in courses:
            k.set(u, y, w, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[out])
        if cornice:
            k.set(x, y1, z, 'smooth_quartz').set(u, y1, w, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[out])
    for i in posts:
        u, w = at(i, 1)
        k.fill(u, y0 + 1, w, u, y1 - 1, w, 'quartz_pillar[axis=y]').set(u, y0 + 1, w, 'chiseled_quartz_block').set(u, y1 - 1, w, 'chiseled_quartz_block').set(u, y1, w, 'gold_block')
    for i, y, wide, high in wins:
        x, z = at(i)
        k.window(x, y, z, out, wide, high, sill='quartz_stairs', lintel='quartz_stairs')
        u, w = at(i, 1)
        if wide > 2:
            k.set(u, y + high, w, 'chiseled_quartz_block')
    return k


def mansard(k, x0, z0, x1, z1, y, stairs='white_concrete_stairs', other='light_gray_concrete_stairs', steep=4, top='smooth_quartz_slab[type=bottom]', crest='gold_block'):
    """A roof steep below and flat above. Two up for every one in, then a flat with a rail."""
    whole = stairs.replace('_stairs', '')
    for s in range(steep):
        a, b, c, d = x0 + s, x1 - s, z0 + s, z1 - s
        for x in range(a, b + 1):
            for z, up in ((c, 'south'), (d, 'north')):
                kind = other if (x + s * 2) % 6 == 0 else stairs
                k.set(x, y + s * 2, z, whole).set(x, y + s * 2 + 1, z, '%s[facing=%s]' % (kind, up))
        for z in range(c, d + 1):
            for x, up in ((a, 'east'), (b, 'west')):
                kind = other if (z + s * 2) % 6 == 0 else stairs
                k.set(x, y + s * 2, z, whole).set(x, y + s * 2 + 1, z, '%s[facing=%s]' % (kind, up))
    a, b, c, d, t = x0 + steep, x1 - steep, z0 + steep, z1 - steep, y + steep * 2
    k.fill(a, t - 1, c, b, t - 1, d, whole).ring(a, t, c, b, t, d, top)
    for x in (a, b):
        for z in (c, d):
            k.set(x, t, z, crest)
    return k


def dormer(k, x, y, z, out):
    """A window with its own roof that looks out of a slope."""
    ox, oz = DIRS[out]
    sx, sz = DIRS[RIGHT[out]]
    for i in (-1, 0, 1):
        for d in range(0, 4):
            u, w = x + sx * i - ox * d, z + sz * i - oz * d
            if i:
                k.fill(u, y, w, u, y + 2, w, 'smooth_quartz')
            else:
                k.air(u, y, w, u, y + 2, w)
            k.set(u, y + 3, w, 'smooth_quartz' if not i else 'smooth_quartz_stairs[facing=%s]' % (LEFT[out] if i > 0 else RIGHT[out]))
    k.fill(x, y, z, x, y + 1, z, 'glass_pane').set(x, y + 2, z, 'smooth_quartz').set(x, y + 4, z, 'gold_block')
    return k


CHESS = {'pawn': (2, 2, 1.4, 1, 1, 1, 1.4, 1, 1.5, 1.8, 1.5, 0), 'rook': (2.4, 2.4, 1.6, 1.4, 1.4, 1.4, 1.4, 1.4, 2, 2.3), 'bishop': (2.4, 2.4, 1.6, 1, 1, 1, 1, 1.8, 1, 1.5, 1.8, 1.6, 1, 0), 'queen': (2.4, 2.4, 1.8, 1.4, 1, 1, 1, 1, 2, 1, 1.4, 2, 2.3),
         'king': (2.4, 2.4, 1.8, 1.4, 1, 1, 1, 1, 1, 2, 1, 1.5, 2, 2)}


def chessman(k, x, y, z, kind, body='smooth_quartz', ring='gold_block'):
    """A chess piece as tall as a house front, turned on a lathe."""
    rows = CHESS[kind]
    for j, r in enumerate(rows):
        k.disc(x, y + j, z, r, ring if j in (2, 8) and r > 1.5 or j == 7 and kind == 'bishop' else body)
    t = y + len(rows)
    if kind == 'rook':
        for i in (-2, 0, 2):
            for j in (-2, 0, 2):
                if i or j:
                    k.set(x + i, t, z + j, body)
        k.fill(x - 1, t - 1, z - 1, x + 1, t - 1, z + 1, ring)
    elif kind == 'queen':
        for i, j in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -2), (1, 2), (-2, 1), (2, -1)):
            k.set(x + i, t, z + j, ring)
        k.set(x, t, z, body).set(x, t + 1, z, ring)
    elif kind == 'king':
        k.set(x, t, z, body).fill(x, t + 1, z, x, t + 3, z, ring).set(x - 1, t + 2, z, ring).set(x + 1, t + 2, z, ring)
    elif kind == 'bishop':
        k.set(x + 1, y + 10, z, 'air').set(x + 1, y + 11, z, 'air').set(x, t, z, ring)
    return k


def palace_rooms(k, X, Z):
    """What is in the white house. The black one has all of it too."""
    N, F, D = Z - 42, Z - 26, Z - 34
    gold, S = 'gold_block', 'smooth_quartz'
    # The hall. Two flights go up to a gallery, and between them there is a hole painted on the floor.
    for x in range(X - 9, X + 10):
        for z in range(N + 1, F):
            d = math.hypot(x - X, z - Z + 31)
            k.set(x, 2, z, 'white_concrete' if d > 4.6 and (x + z) % 2 else S)
            if d < 4.4:
                k.set(x, 2, z, gold if d > 3.4 else 'black_concrete')
    k.fill(X - 9, 9, N + 1, X + 9, 9, Z - 35, 'birch_planks')
    for side in (-1, 1):
        for i in range(7):
            z = F - 2 - i
            for x in (7, 8, 9):
                k.fill(X + side * x, 3, z, X + side * x, 2 + i, z, 'quartz_bricks') if i else None
                k.set(X + side * x, 3 + i, z, 'red_wool_stairs[facing=north]' if x == 8 else 'quartz_stairs[facing=north]')
            k.fill(X + side * 6, 3, z, X + side * 6, 3 + i, z, 'quartz_bricks').set(X + side * 6, 4 + i, z, 'birch_fence')
        k.fill(X + side * 6, 3, F - 1, X + side * 6, 4, F - 1, 'chiseled_quartz_block').set(X + side * 6, 5, F - 1, 'lantern')
        k.fill(X + side * 4, 3, Z - 35, X + side * 4, 8, Z - 35, 'quartz_pillar[axis=y]').set(X + side * 4, 3, Z - 35, 'chiseled_quartz_block').set(X + side * 4, 8, Z - 35, 'chiseled_quartz_block')
        k.bench(X + side * 9, 3, Z - 40, 'west' if side > 0 else 'east', 3, 'red_wool_stairs')
        k.set(X + side * 4, 3, N + 1, 'birch_planks').set(X + side * 4, 4, N + 1, 'potted_white_tulip').set(X + side * 7, 7, N + 1, 'lantern[hanging=true]').set(X + side * 7, 8, N + 1, 'birch_planks')
    for x in range(X - 6, X + 7):
        k.set(x, 10, Z - 35, 'birch_fence')
    for x in (X - 6, X, X + 6):
        k.set(x, 10, Z - 35, 'chiseled_quartz_block').set(x, 11, Z - 35, 'lantern')
    k.rug(X - 6, N + 1, X + 6, Z - 36, 10, 'red', 'white').set(X - 5, 10, N + 1, 'birch_planks').set(X - 5, 11, N + 1, 'decorated_pot').set(X + 5, 10, N + 1, 'birch_planks').set(X + 5, 11, N + 1, 'decorated_pot')
    k.set(X, 31, D, gold).fill(X, 19, D, X, 30, D, 'iron_chain[axis=y]').set(X, 18, D, gold)
    for i, j in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, 0), (1, 0), (0, -1), (0, 1)):
        k.set(X + i, 18, D + j, gold if abs(i + j) == 1 else 'birch_fence')
        if abs(i + j) == 2:
            k.set(X + i, 17, D + j, 'lantern[hanging=true]').set(X + i, 19, D + j, 'white_candle[candles=3,lit=true]')
    # Under the dome there is a walk round the inside with nothing on it but a chair.
    k.set(X - 2, 17, D - 6, 'red_wool_stairs[facing=north]').set(X, 17, D + 6, 'birch_planks').set(X, 18, D + 6, 'white_candle[candles=4,lit=true]')
    for x, z in ((X - 3, D - 3), (X + 3, D - 3), (X - 3, D + 3), (X + 3, D + 3)):
        k.set(x, 17, z, 'chiseled_quartz_block').set(x, 18, z, 'lantern')

    # East of the hall: the drawing room, with a piano nobody has closed.
    a, b, n, f = X + 11, X + 24, Z - 40, Z - 28
    for q, side in ((a, 1), (X - 24, -1)):
        k.beams(q, n + 1, q + 13, f - 1, 8, 'birch_log', 4, 'z').beams(q, n + 1, q + 13, f - 1, 15, 'birch_log', 4, 'z')
        for x in (q + 4, q + 9):
            k.set(x, 8, n + 6, 'birch_planks').chandelier(x, 7, n + 6, 0, 1, arm='birch_fence').set(x, 15, n + 6, 'birch_planks').set(x, 14, n + 6, 'lantern[hanging=true]')
        for y, h in ((4, 4), (11, 3)):
            curtains(k, q + 6 if side > 0 else q + 7, y, f, 'north', 3, h)
            curtains(k, q + 6 if side > 0 else q + 7, y, n, 'south', 3, h)
    k.hearth(X + 10, 3, Z - 31, 'east', 'quartz_bricks', 'smooth_quartz_slab[type=bottom]', 3, 3).rug(a + 2, Z - 33, a + 7, Z - 29, 3, 'red', 'white')
    k.bench(a + 6, 3, Z - 32, 'west', 3, 'red_wool_stairs').chair(a + 3, 3, Z - 33, 'south', 'red_wool_stairs').chair(a + 3, 3, Z - 29, 'north', 'red_wool_stairs').set(a + 4, 3, Z - 31, 'birch_slab[type=top]').set(a + 4, 4, Z - 31, 'white_candle[candles=3,lit=true]')
    k.fill(b - 4, 3, Z - 31, b - 2, 3, Z - 30, 'smooth_quartz_slab[type=top]').set(b - 1, 3, Z - 31, 'smooth_quartz_slab[type=top]').fill(b - 4, 3, Z - 29, b - 1, 3, Z - 29, 'white_concrete').fill(b - 4, 4, Z - 29, b - 1, 4, Z - 29, 'smooth_quartz_slab[type=bottom]').set(b - 3, 3, Z - 32, 'birch_stairs[facing=north]')
    k.shelves(a + 3, 3, n + 1, 'south', 2, 4, extra=('decorated_pot',)).shelves(b - 4, 3, n + 1, 'south', 2, 4, extra=('decorated_pot',)).set(b, 3, n + 1, 'potted_white_tulip').set(b, 3, n + 5, 'jukebox')
    clock(k, a, 3, n + 1, 'east')
    # West of it: a table for twenty four.
    a, b = X - 24, X - 11
    k.hearth(X - 10, 3, Z - 31, 'west', 'quartz_bricks', 'smooth_quartz_slab[type=bottom]', 3, 3).rug(a + 1, Z - 36, b - 2, Z - 31, 3, 'red', 'white')
    for x in range(a + 1, b - 1):
        k.set(x, 3, Z - 34, 'white_wool').set(x, 3, Z - 33, 'white_wool')
        k.set(x, 4, Z - 34, ('white_candle[candles=4,lit=true]', PLATE, 'cake', PLATE, 'potted_red_tulip', PLATE)[(x - a) % 6]).set(x, 4, Z - 33, PLATE if x % 2 else ('decorated_pot', 'white_candle[candles=3,lit=true]', 'melon')[(x - a) % 3])
        k.chair(x, 3, Z - 35, 'south', 'birch_stairs').chair(x, 3, Z - 32, 'north', 'birch_stairs')
    k.fill(a, 3, Z - 34, a, 3, Z - 33, 'red_wool_stairs[facing=west]').fill(a + 2, 3, n + 1, a + 5, 3, n + 1, 'birch_planks').set(a + 2, 4, n + 1, 'cake').set(a + 4, 4, n + 1, 'brewing_stand').set(a + 5, 4, n + 1, 'decorated_pot').set(b - 3, 3, n + 1, 'barrel[facing=up]').set(b - 3, 4, n + 1, 'decorated_pot')
    # Over the drawing room: a dormitory, two rows of six. Every one of them is made.
    a, b = X + 11, X + 24
    for i in range(6):
        x = a + 1 + i * 2 + (i > 2)
        k.bed(x, 10, n + 2, 'north', 'white').bed(x, 10, f - 2, 'south', 'white')
        if i < 5:
            k.soft(x + 1, 10, n + 1, 'birch_slab[type=top]').soft(x + 1, 10, f - 1, 'birch_slab[type=top]')
            k.soft(x + 1, 11, n + 1, 'white_candle[candles=1,lit=true]') if i % 2 else k.soft(x + 1, 11, f - 1, 'white_candle[candles=1,lit=true]')
    k.rug(a, Z - 36, b, Z - 32, 10, 'red')
    # Over the dining room: one bed as big as a cart, with curtains, and a bath.
    a, b = X - 24, X - 11
    k.fill(a + 3, 10, n + 1, a + 8, 13, n + 1, 'red_wool').bed(a + 5, 10, n + 3, 'north', 'white').bed(a + 6, 10, n + 3, 'north', 'white').set(a + 4, 10, n + 2, 'birch_planks').set(a + 7, 10, n + 2, 'birch_planks').set(a + 4, 11, n + 2, 'lantern').set(a + 7, 11, n + 2, 'lantern')
    for x in (a + 4, a + 7):
        k.fill(x, 10, n + 5, x, 13, n + 5, 'birch_fence')
    k.fill(a + 4, 14, n + 1, a + 7, 14, n + 5, 'red_wool_slab[type=bottom]').hearth(X - 10, 10, Z - 31, 'west', 'quartz_bricks', 'smooth_quartz_slab[type=bottom]', 3, 3).rug(a + 4, Z - 34, a + 9, Z - 30, 10, 'red', 'white')
    k.fill(a + 1, 10, Z - 32, a + 4, 10, Z - 29, S).fill(a + 2, 10, Z - 31, a + 3, 10, Z - 30, 'water').set(a + 1, 11, Z - 31, 'waxed_cut_copper_stairs[facing=west,half=top]').chair(b - 3, 10, Z - 33, 'south', 'red_wool_stairs').set(b - 5, 10, Z - 30, 'birch_slab[type=top]').set(b - 5, 11, Z - 30, 'white_candle[candles=2,lit=true]')
    wardrobe(k, b - 4, 10, n + 1, 'south', 3, 'birch')
    k.stand(b - 7, 10, Z - 29, 180, 'housekeep')

    # The end house to the east: kitchen, linen, and a tea table with the best view in the copy.
    a, b, n, f = X + 25, X + 35, Z - 42, Z - 28
    for q in (a, X - 35):
        for y in (8, 15, 21):
            k.set(q + 5, y, Z - 34, 'birch_planks').set(q + 5, y - 1, Z - 34, 'lantern[hanging=true]').set(q + 3, y, Z - 30, 'birch_planks').set(q + 3, y - 1, Z - 30, 'lantern[hanging=true]')
    k.fill(a + 1, 2, n + 1, b - 1, 2, f - 1, {'calcite': 1, S: 1}).fill(a + 1, 3, n + 1, a + 6, 3, n + 1, 'smooth_stone').set(a + 2, 3, n + 1, 'smoker[facing=south,lit=true]').set(a + 3, 3, n + 1, 'furnace[facing=south,lit=true]').set(a + 2, 4, n + 1, 'cauldron').set(a + 5, 3, n + 1, 'water_cauldron[level=3]').set(a + 6, 4, n + 1, 'cake').fill(a + 1, 5, n + 1, a + 4, 5, n + 1, 'polished_deepslate_slab[type=top]').fill(a + 2, 6, n + 1, a + 3, 8, n + 1, 'bricks')
    k.table(a + 4, 3, Z - 35, 3, 3, 'birch').set(a + 4, 4, Z - 35, 'pumpkin').set(a + 5, 4, Z - 34, 'cake').set(a + 6, 4, Z - 33, PLATE).set(a + 6, 4, Z - 35, 'white_candle[candles=2,lit=true]').fill(b - 1, 3, Z - 36, b - 1, 5, Z - 36, 'barrel[facing=west]').fill(b - 1, 3, Z - 32, b - 1, 4, Z - 32, 'barrel[facing=west]').crates(b - 3, 3, f - 3, 5, ('barrel[facing=up]', 'barrel[facing=north]', 'composter[level=3]'), 2)
    for i in range(3):
        for j in range(3):
            k.set(a + 1 + i * 2, 10 + j, n + 1, ('white_wool', 'birch_planks')[(i + j) % 2]).set(a + 2 + i * 2, 10 + j, n + 1, ('birch_planks', 'white_wool', 'white_wool_slab[type=bottom]')[(i + j) % 3])
    k.table(a + 4, 10, Z - 35, 3, 2, 'birch').set(a + 4, 11, Z - 35, 'white_wool_slab[type=bottom]').set(a + 6, 11, Z - 34, 'white_wool').fill(b - 1, 10, Z - 37, b - 1, 10, Z - 35, 'water_cauldron[level=3]').set(b - 1, 10, Z - 31, 'composter[level=8]').set(b - 1, 10, Z - 32, 'composter[level=5]').fill(a + 2, 14, Z - 38, b - 2, 14, Z - 38, 'iron_chain[axis=x]')
    for x in (a + 2, a + 3, a + 5, a + 6):
        k.set(x, 13, Z - 38, 'white_wool')
    k.fill(a + 3, 17, Z - 34, a + 5, 17, Z - 32, 'white_wool_slab[type=top]').set(a + 4, 18, Z - 33, 'cake').set(a + 3, 18, Z - 34, PLATE).set(a + 5, 18, Z - 32, PLATE).chair(a + 2, 17, Z - 33, 'east', 'red_wool_stairs').chair(a + 6, 17, Z - 33, 'west', 'red_wool_stairs').rug(a + 2, Z - 31, a + 7, Z - 30, 17, 'red')
    k.set(b - 1, 17, Z - 35, 'birch_fence').set(b - 1, 18, Z - 35, 'lightning_rod[facing=east]').set(a + 1, 17, n + 1, 'birch_planks').set(a + 1, 18, n + 1, 'potted_white_tulip')
    # And to the west: a library, the sewing room and a bell for every room, with a string to it.
    a, b = X - 35, X - 25
    for y in (3, 4, 5, 6):
        for x in range(a + 4, b):
            k.set(x, y, n + 1, 'bookshelf' if (x * 3 + y) % 7 else 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_4_occupied=true]') if x not in (a + 4, a + 5, a + 6) or y < 4 else None
        for z in range(Z - 37, Z - 29):
            k.set(a + 1, y, z, 'bookshelf' if (z * 3 + y) % 7 else 'decorated_pot') if z not in (Z - 35, Z - 40, Z - 30) else None
        k.fill(b - 1, y, Z - 40, b - 1, y, Z - 36, 'bookshelf').fill(b - 1, y, Z - 31, b - 1, y, Z - 29, 'bookshelf')
    k.rug(a + 3, Z - 36, b - 3, Z - 31, 3, 'red', 'white')
    k.fill(a + 4, 3, Z - 33, a + 6, 3, Z - 33, 'birch_slab[type=top]').set(a + 5, 3, Z - 32, 'red_wool_stairs[facing=south]').set(a + 4, 4, Z - 33, 'white_candle[candles=3,lit=true]').set(a + 6, 4, Z - 33, 'white_carpet').set(b - 3, 3, Z - 30, 'red_wool_stairs[facing=east]').set(a + 3, 3, Z - 36, 'cauldron').set(a + 3, 4, Z - 36, 'decorated_pot')
    k.fill(a + 4, 10, Z - 34, a + 6, 10, Z - 33, 'birch_slab[type=top]').set(a + 4, 11, Z - 34, 'red_wool').set(a + 5, 11, Z - 33, 'white_carpet').set(a + 6, 11, Z - 34, 'red_carpet').set(b - 1, 10, Z - 30, 'loom[facing=west]').set(b - 1, 10, Z - 38, 'loom[facing=west]').fill(b - 1, 10, Z - 41, b - 1, 11, Z - 40, 'red_wool').set(b - 2, 10, Z - 41, 'white_wool').set(a + 5, 10, Z - 32, 'birch_stairs[facing=south]')
    k.stand(a + 2, 10, Z - 31, -60, 'housekeep').stand(a + 2, 10, Z - 33, -90, 'housekeep')
    for i in range(7):
        k.set(b - 1, 21, Z - 40 + i * 2, 'birch_planks').set(b - 1, 20, Z - 40 + i * 2, 'bell[attachment=ceiling,facing=north]') if Z - 40 + i * 2 != Z - 34 else None
        k.set(b - 2, 21, Z - 40 + i * 2, 'birch_planks').set(b - 2, 20, Z - 40 + i * 2, 'bell[attachment=ceiling,facing=north]') if Z - 40 + i * 2 != Z - 34 else None
    k.table(a + 4, 17, Z - 34, 2, 2, 'birch').set(a + 4, 18, Z - 34, 'lantern').set(a + 5, 18, Z - 33, 'white_candle[candles=1,lit=false]').chair(a + 6, 17, Z - 34, 'west', 'birch_stairs').set(a + 3, 17, f - 1, 'barrel[facing=up]').set(a + 4, 17, f - 1, 'barrel[facing=north]')
    # The roof rooms: guests that are kept covered so the dust does not get to them.
    for side in (-1, 1):
        cx = X + side * 18
        k.fill(cx - 2, 17, Z - 34, cx + 2, 17, Z - 34, 'birch_slab[type=top]').set(cx, 18, Z - 34, 'white_candle[candles=4,lit=true]')
        for i in (-2, 0, 2):
            for z, way in ((Z - 35, 'north'), (Z - 33, 'south')):
                k.set(cx + i, 17, z, 'birch_stairs[facing=%s]' % way).set(cx + i, 18, z, 'white_wool').set(cx + i, 19, z, 'white_wool_slab[type=bottom]') if (i, z) != (2, Z - 33) else k.set(cx + i, 17, z, 'birch_stairs[facing=%s]' % way)
        k.set(cx - side * 5, 17, Z - 36, 'barrel[facing=up]').set(cx - side * 5, 17, Z - 35, 'barrel[facing=north]').set(cx - side * 5, 18, Z - 36, 'decorated_pot').set(cx - side * 4, 17, Z - 31, 'white_wool').set(cx - side * 5, 17, Z - 31, 'birch_planks')
    # The galleries and the rooms over the gates.
    for side in (-1, 1):
        for z in range(Z - 23, Z - 9, 4):
            k.set(X + side * 30, 1, z, 'birch_planks').set(X + side * 30, 2, z, ('decorated_pot', 'potted_white_tulip')[z // 4 % 2])
        k.bench(X + side * 30, 1, Z - 21, 'west' if side > 0 else 'east', 1, 'birch_stairs').bench(X + side * 30, 1, Z - 13, 'west' if side > 0 else 'east', 1, 'birch_stairs')
        for z in (Z - 6, Z - 2):
            k.set(X + side * 28, 15, z, 'birch_planks').set(X + side * 28, 14, z, 'lantern[hanging=true]')
        k.fill(X + side * 28, 10, Z - 1, X + side * 28, 10, Z - 1, 'birch_slab[type=top]').set(X + side * 28, 10, Z - 2, 'white_wool_stairs[facing=north]')
        k.set(X + side * 33, 10, Z - 7, 'bookshelf').set(X + side * 33, 11, Z - 7, 'bookshelf').set(X + side * 33, 10, Z - 6, 'barrel[facing=%s]' % ('west' if side > 0 else 'east')).set(X + side * 23, 10, Z - 7, 'birch_planks').set(X + side * 23, 11, Z - 7, 'potted_white_tulip')
        k.rug(min(X + side * 26, X + side * 30), Z - 4, max(X + side * 26, X + side * 30), Z - 1, 10, 'white')
    return k


def manor(c):
    X, Z = 40, 45
    k = Potter(c.build('twin_manor', (81, 44, 90), "the Housekeeper's halls, at the middle of a world she keeps ready. One is white and one is black and they have the same number of windows. The floor between them is hers, and the way down is under the stairs of the black one"), (4.6, 3.1))
    S, STAIR = 'smooth_quartz', 'smooth_quartz_stairs[facing=%s%s]'
    # Only the white house is drawn. North of the middle of the floor, its front to the south.
    # the middle: a hall as high as the house under a dome.
    N, F = Z - 42, Z - 26
    k.fill(X - 10, 0, N, X + 10, 1, F, IVORY).fill(X - 10, 2, N, X + 10, 2, F, 'birch_planks')
    order(k, X - 10, F, X + 10, F, 'south', 1, 16, (0, 4, 8, 12, 16, 20), ((2, 4, 1, 4), (6, 4, 1, 4), (14, 4, 1, 4), (18, 4, 1, 4), (2, 11, 1, 3), (6, 11, 1, 3), (10, 11, 3, 3), (14, 11, 1, 3), (18, 11, 1, 3)))
    order(k, X - 10, N, X + 10, N, 'north', 1, 16, (0, 4, 8, 12, 16, 20), ((2, 4, 1, 4), (6, 4, 1, 4), (14, 4, 1, 4), (18, 4, 1, 4), (6, 11, 1, 3), (10, 11, 3, 3), (14, 11, 1, 3)))
    for x in (X - 10, X + 10):
        k.fill(x, 1, N, x, 16, F, IVORY)
    k.air(X - 9, 3, N + 1, X + 9, 15, F - 1).fill(X - 10, 16, N, X + 10, 16, F, S)
    # The dome and the light on it.
    D = Z - 34
    k.drum(X, 17, 23, D, 7, IVORY, 'air', 12, 'quartz_pillar[axis=y]')
    for y, r, b in ((17, 8, 'quartz_bricks'), (23, 8.3, S), (24, 7.6, 'gold_block')):
        k.disc(X, y, D, r, b, inner=7.7 if r > 7.6 else 7.4)
    for i in range(12):
        a = math.tau * i / 12
        for r in (6.6, 7, 7.4):
            for y in (19, 20, 21):
                k.set(X + math.cos(a) * r, y, D + math.sin(a) * r, 'glass_pane' if r == 7 else 'air') if k.b.get(round(X + math.cos(a) * r), y, round(D + math.sin(a) * r)) != 'air' else None
    k.dome(X, 24, D, 7, 'white_concrete', 12, 'gold_block', 1.6, 1.1)
    k.drum(X, 31, 35, D, 1, 'glass', None).disc(X, 32, D, 2, S, inner=2).disc(X, 36, D, 2, S).ball(X, 37, D, 1.5, 'gold_block').fill(X, 39, D, X, 40, D, 'gold_block').set(X, 41, D, 'lightning_rod')
    k.disc(X, 16, D, 3.2, 'air').disc(X, 17, D, 4, 'birch_fence', inner=4)
    # Little houses at the back corners for the stairs that come up there.
    for x in (X - 8, X + 8):
        k.fill(x - 2, 17, N, x + 2, 20, N + 4, IVORY).air(x - 1, 16, N + 1, x + 1, 20, N + 3).fill(x - 2, 21, N, x + 2, 21, N + 4, S).air(x, 17, N + 4, x, 18, N + 4).fill(x - 1, 22, N + 1, x + 1, 22, N + 3, 'white_concrete').set(x, 23, N + 2, 'gold_block')
        k.set(x, 18, N, 'glass_pane')
        winding(k, x, N + 2, 10, 16, 'smooth_quartz', 'quartz_pillar[axis=y]', 5)
        side = 1 if x > X else -1
        k.air(min(X + side * 6, X + side * 8), 17, D, max(X + side * 6, X + side * 8), 19, D).set(X + side * 7, 20, D, 'chiseled_quartz_block')
    # A rail round the flat, with a pot over every pilaster.
    for x in range(X - 10, X + 11):
        for z in (N, F):
            k.soft(x, 17, z, 'quartz_bricks')
            if (x - X) % 4 == 2 and k.b.empty(x, 18, z):
                k.set(x, 18, z, 'chiseled_quartz_block').set(x, 19, z, 'decorated_pot')
    for z in range(N, F + 1):
        for x in (X - 10, X + 10):
            k.soft(x, 17, z, 'quartz_bricks')
    # The porch: four great columns, what they carry and a gable with a clock in it that is right.
    k.fill(X - 10, 0, F + 1, X + 10, 1, F + 4, IVORY).fill(X - 10, 2, F + 1, X + 10, 2, F + 4, 'calcite')
    for j in (0, 1):
        k.fill(X - 10, 0, F + 6 - j, X + 10, j, F + 6 - j, 'quartz_bricks').fill(X - 10, 1 + j, F + 6 - j, X + 10, 1 + j, F + 6 - j, 'quartz_stairs[facing=north]')
    for x in (X - 9, X - 3, X + 3, X + 9):
        k.fill(x - 1, 3, F + 2, x + 1, 3, F + 4, 'quartz_bricks').fill(x - 1, 14, F + 2, x + 1, 14, F + 4, 'chiseled_quartz_block')
        for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            k.fill(x + dx, 4, F + 3 + dz, x + dx, 13, F + 3 + dz, 'quartz_pillar[axis=y]')
    k.fill(X - 11, 15, F + 1, X + 11, 16, F + 4, S).fill(X - 11, 15, F + 5, X + 11, 15, F + 5, 'smooth_quartz_stairs[facing=north,half=top]').fill(X - 11, 16, F + 5, X + 11, 16, F + 5, 'gold_block').fill(X - 9, 15, F + 2, X + 9, 15, F + 3, 'birch_planks')
    for x in range(X - 12, X + 13):
        h = (12 - abs(x - X)) / 2
        for z in range(F - 1, F + 6):
            if h > 0:
                k.fill(x, 17, z, x, 16 + int(h), z, IVORY if z < F + 5 else 'air') if int(h) and math.hypot(x - X, z - D) > 7.5 else None
                if math.hypot(x - X, z - D) > 8.4:
                    k.set(x, 17 + int(h), z, 'smooth_quartz_slab[type=bottom]' if h == int(h) else S)
    for dx in range(-2, 3):
        for j in range(-2, 3):
            if math.hypot(dx, j) < 2.5:
                k.soft(X + dx, 19 + j, F + 5, 'gold_block' if math.hypot(dx, j) > 1.8 else 'white_concrete') if j < 3 and 19 + j < 17 + (12 - abs(dx)) // 2 else None
    k.set(X, 19, F + 5, 'black_concrete').set(X, 20, F + 5, 'black_concrete').set(X + 1, 19, F + 5, 'black_concrete')
    # Doors to the front, doors to the back.
    for z, out, dz in ((F, 'south', 1), (N, 'north', -1)):
        k.fill(X - 2, 3, z, X + 2, 8, z, 'chiseled_quartz_block').fill(X - 2, 3, z + dz, X - 2, 8, z + dz, 'quartz_pillar[axis=y]').fill(X + 2, 3, z + dz, X + 2, 8, z + dz, 'quartz_pillar[axis=y]').air(X - 1, 3, z, X + 1, 7, z).air(X - 1, 3, z + dz, X + 1, 8, z + dz)
        k.fill(X - 1, 7, z, X + 1, 7, z, 'glass_pane').set(X, 8, z + dz, 'lantern[hanging=true]').fill(X - 2, 9, z + dz, X + 2, 9, z + dz, 'gold_block')
    k.fill(X - 2, 0, N - 1, X + 2, 1, N - 1, 'quartz_bricks').fill(X - 2, 2, N - 1, X + 2, 2, N - 1, 'quartz_stairs[facing=south]').fill(X - 2, 0, N - 2, X + 2, 0, N - 2, 'quartz_bricks').fill(X - 2, 1, N - 2, X + 2, 1, N - 2, 'quartz_stairs[facing=south]')
    # the wings, two floors and a steep roof with a room in it.
    a, b, n, f = X + 11, X + 24, Z - 40, Z - 28
    k.fill(a, 0, n, b, 1, f, IVORY).fill(a, 2, n, b, 2, f, 'birch_planks').fill(a, 9, n, b, 9, f, 'birch_planks').fill(a, 16, n, b, 16, f, 'birch_planks')
    order(k, a, f, b, f, 'south', 1, 16, (4, 9), ((2, 4, 1, 4), (6, 4, 3, 4), (11, 4, 1, 4), (2, 11, 1, 3), (6, 11, 3, 3), (11, 11, 1, 3)))
    order(k, a, n, b, n, 'north', 1, 16, (4, 9), ((2, 4, 1, 4), (6, 4, 3, 4), (11, 4, 1, 4), (2, 11, 1, 3), (6, 11, 3, 3), (11, 11, 1, 3)))
    mansard(k, a, n - 1, b + 2, f + 1, 17)
    for x in (a + 3, a + 9):
        dormer(k, x, 18, f + 1, 'south')
        dormer(k, x, 18, n - 1, 'north')
    for x, z in ((a + 6, n + 4), (a + 6, f - 4)):
        k.fill(x - 1, 23, z, x + 1, 29, z, 'quartz_bricks').fill(x - 1, 30, z, x + 1, 30, z, S).set(x - 1, 31, z, 'decorated_pot').set(x + 1, 31, z, 'decorated_pot')
    # the end house, a floor higher.
    a, b, n, f = X + 25, X + 35, Z - 42, Z - 28
    k.fill(a, 0, n, b, 1, f, IVORY).fill(a, 2, n, b, 2, f, 'birch_planks').fill(a, 9, n, b, 9, f, 'birch_planks').fill(a, 16, n, b, 16, f, 'birch_planks')
    for x0, z0, x1, z1, out, p, w in ((a, f, b, f, 'south', (0, 10), (5,)), (a, n, b, n, 'north', (0, 10), (5,)), (b, n, b, f, 'east', (0, 5, 9, 14), (2, 7, 12))):
        order(k, x0, z0, x1, z1, out, 1, 22, p, [(i, y, 3 if i in (5, 7) else 1, h) for i in w for y, h in ((4, 4), (11, 3), (18, 3)) if out != 'south' or y == 18], courses=(9, 16))
    k.fill(a, 1, n, a, 22, f, IVORY)
    for y, h in ((3, 6), (10, 6), (17, 5)):
        k.air(a + 1, y, n + 1, b - 1, y + h - 1, f - 1).air(a, y, n + 8, a, y + 2, n + 9)
    k.fill(a, 22, n, b, 22, f, S)
    for y in (3, 10):
        k.air(X + 27, y, f, X + 28, y + 2, f).air(X + 27, y, f + 1, X + 28, y + 2, f + 1).set(X + 27, y + 3, f, 'chiseled_quartz_block').set(X + 28, y + 3, f, 'chiseled_quartz_block').window(X + 33, y + 1, f, 'south', 1, 3, sill='quartz_stairs', lintel='quartz_stairs')
    winding(k, b - 2, n + 2, 3, 16, 'smooth_quartz', 'quartz_pillar[axis=y]', 7)
    for x, y, z in ((b - 4, 10, n + 1), (b - 4, 10, n + 3), (b - 3, 10, n + 4), (b - 2, 10, n + 4), (b - 1, 10, n + 4), (b - 4, 17, n + 1), (b - 4, 17, n + 2), (b - 4, 17, n + 3), (b - 3, 17, n + 4), (b - 1, 17, n + 4)):
        k.set(x, y, z, 'birch_fence')
    mansard(k, a - 1, n - 1, b + 1, f + 1, 23, steep=6)
    k.fill(a + 5, 35, n + 5, b - 5, 35, f - 5, 'gold_block').fill(X + 30, 36, Z - 35, X + 30, 38, Z - 35, 'gold_block').set(X + 30, 39, Z - 35, 'lightning_rod')
    k.fill(a + 1, 17, f - 1, a + 1, 22, f - 1, 'ladder[facing=north]').fill(a + 7, 23, n + 4, a + 8, 23, n + 5, 'barrel[facing=up]').set(a + 7, 24, n + 4, 'lantern').set(a + 3, 23, n + 5, 'white_wool').set(a + 3, 23, n + 6, 'white_wool_stairs[facing=south]').set(a + 6, 23, f - 3, 'birch_planks').set(a + 6, 24, f - 3, 'white_candle[candles=2,lit=true]')
    for z in (n - 1, f + 1):
        dormer(k, X + 30, 24, z, 'north' if z < Z - 35 else 'south')
    dormer(k, b + 1, 24, Z - 35, 'east')
    # the terrace before the wing, where the pieces stand that are not wanted yet.
    k.fill(X + 11, 0, Z - 27, X + 23, 1, Z - 22, IVORY).fill(X + 11, 2, Z - 27, X + 23, 2, Z - 22, 'calcite')
    for x in range(X + 11, X + 24):
        k.set(x, 3, Z - 22, 'smooth_quartz_slab[type=top]' if (x - X) % 3 else 'chiseled_quartz_block').set(x, 2, Z - 22, S).set(x, 1, Z - 21, 'azalea_leaves[persistent=true]').set(x, 0, Z - 21, 'grass_block')
    chessman(k, X + 14, 3, Z - 25, 'bishop')
    chessman(k, X + 20, 3, Z - 25, 'rook')
    # the gallery down the side, with a walk on it from one house to the other, and half of a gate.
    a, b = X + 24, X + 31
    k.fill(a, 0, Z - 27, b, 0, Z - 1, {'calcite': 1}).fill(a, 9, Z - 27, b, 9, Z - 1, S).fill(b, 1, Z - 27, b, 8, Z - 1, IVORY)
    for z in range(Z - 27, Z - 6):
        k.set(a, 8, z, S).set(a - 1, 9, z, 'smooth_quartz_stairs[facing=east,half=top]').set(b + 1, 9, z, 'smooth_quartz_stairs[facing=west,half=top]').set(a, 10, z, 'smooth_quartz_slab[type=top]').set(b, 10, z, 'smooth_quartz_slab[type=top]')
        k.set(b + 1, 1, z, 'quartz_bricks')
        if (z - Z) % 4 == 1:
            k.fill(a, 1, z, a, 7, z, 'quartz_bricks').fill(a - 1, 1, z, a - 1, 8, z, 'quartz_pillar[axis=y]').set(a - 1, 1, z, 'chiseled_quartz_block').set(a - 1, 9, z, 'gold_block').set(a, 10, z, 'chiseled_quartz_block').set(b, 10, z, 'chiseled_quartz_block').set(a, 11, z, 'lantern').set(b, 11, z, 'decorated_pot')
            k.fill(b + 1, 1, z, b + 1, 8, z, 'quartz_pillar[axis=y]').fill(a + 1, 8, z, b - 1, 8, z, 'birch_log[axis=x]').set(a + 3, 7, z, 'lantern[hanging=true]')
        elif (z - Z) % 4 == 3:
            k.fill(b, 3, z, b, 6, z, 'glass_pane')
        else:
            k.set(a, 7, z, 'smooth_quartz_stairs[facing=%s,half=top]' % ('north' if (z - Z) % 4 == 2 else 'south'))
    g0, g1 = X + 22, X + 34
    k.fill(g0, 0, Z - 8, g1, 0, Z - 1, 'calcite').fill(g0, 1, Z - 8, g1, 15, Z - 1, IVORY).air(g0 + 1, 10, Z - 7, g1 - 1, 14, Z - 1).fill(g0 + 1, 9, Z - 7, g1 - 1, 9, Z - 1, 'birch_planks').fill(g0, 16, Z - 8, g1, 16, Z - 1, S)
    for x, z0, z1, out in ((g0, Z - 8, Z - 1, 'west'), (g1, Z - 8, Z - 1, 'east')):
        order(k, x, z0, x, z1, out, 0, 16, (0, 4), ((2, 11, 1, 3), (6, 11, 1, 3)), courses=(9,))
    order(k, g0, Z - 8, g1, Z - 8, 'north', 0, 16, (0, 12), ((3, 11, 1, 3), (9, 11, 1, 3)), courses=(9,))
    k.air(g0 - 1, 1, Z - 3, g1 + 1, 6, Z - 1).air(g0 - 1, 7, Z - 2, g1 + 1, 7, Z - 1)
    for x in (g0 - 1, g1 + 1):
        k.fill(x, 1, Z - 4, x, 7, Z - 4, 'quartz_pillar[axis=y]').set(x, 8, Z - 1, 'gold_block').set(x, 8, Z - 2, 'chiseled_quartz_block').set(x, 8, Z - 3, 'chiseled_quartz_block').set(x, 7, Z - 3, 'smooth_quartz_stairs[facing=north,half=top]')
    k.air(a, 1, Z - 8, b - 1, 7, Z - 8).air(a + 1, 1, Z - 8, b - 1, 6, Z - 3).air(a + 2, 10, Z - 9, a + 4, 12, Z - 8)
    for q in range(6):
        for x in range(g0 - 1 + q, g1 + 2 - q):
            for z in range(Z - 9 + q, Z):
                e = (x in (g0 - 1 + q, g1 + 1 - q), z == Z - 9 + q)
                if any(e):
                    k.set(x, 17 + q, z, 'white_concrete_stairs[facing=%s]' % ('south' if e[1] else 'east' if x < X + 28 else 'west'))
                else:
                    k.set(x, 17 + q, z, 'white_concrete')
    k.fill(X + 28, 23, Z - 2, X + 28, 24, Z - 1, 'gold_block')
    # Steps from the end house down to the gallery.
    k.fill(X + 25, 0, Z - 27, X + 30, 1, Z - 26, 'quartz_bricks').fill(X + 25, 2, Z - 27, X + 30, 2, Z - 27, 'quartz_stairs[facing=north]').fill(X + 25, 1, Z - 26, X + 30, 1, Z - 26, 'quartz_stairs[facing=north]')
    mirror(k, X + 11, 0, 0, 80, 43, Z, 2 * X)
    # Doors from the hall to both wings, above and below.
    for x in (X - 10, X + 10):
        for y in (3, 10):
            k.air(x, y, Z - 37, x, y + 2, Z - 36).fill(x, y + 3, Z - 37, x, y + 3, Z - 36, 'chiseled_quartz_block')
    palace_rooms(k, X, Z)
    # and now the other one.
    mirror(k, 0, 0, 0, 80, 43, Z - 1, 2 * Z - 1, 'z', dark)
    for each in list(k.b.stands):
        x, y, z = each['pos']
        k.stand(x, y, 2 * Z - 1 - z, 180 - each['yaw'], each['look'])
    # the floor. It is laid in squares four wide, which is how she does it.
    for x in range(X - 23, X + 24):
        for z in range(Z - 20, Z + 20):
            out = max(abs(x - X), abs(z - Z + 0.5) + 2.5)
            square = ((x - X + 2) // 4 + (z - Z + 2) // 4) % 2
            k.soft(x, 0, z, ('smooth_quartz' if z < Z else 'polished_blackstone') if out > 22 else 'gold_block' if out > 21 else 'polished_blackstone' if square else 'smooth_quartz')
    other = lambda z: 2 * Z - 1 - z
    # what is not the same. There are nine of these.
    k.set(X - 19, 3, other(Z - 32), 'air').set(X - 19, 3, other(Z - 31), 'dark_oak_stairs[facing=north]').set(X - 19, 4, other(Z - 33), 'cake[bites=3]')
    k.bed(X + 17, 10, other(Z - 38), 'south', 'red')
    k.set(X + 11, 3, other(Z - 31), 'soul_campfire[lit=false]')
    k.set(X - 34, 5, other(Z - 34), 'air')
    k.set(X + 4, 4, other(N + 1), 'potted_red_tulip')
    k.set(X + 31, 17, other(Z - 33), 'red_wool_stairs[facing=west]')
    for y in (18, 19):
        k.set(X - 18, y, other(Z - 35), 'air')
    k.set(X, 20, other(F + 5), 'deepslate_tiles').set(X, 18, other(F + 5), 'white_concrete')
    for x in range(X - 4, X + 5):
        for z in range(Z - 36, Z - 26):
            if math.hypot(x - X, z - Z + 31) < 3.4:
                k.set(x, 2, other(z), 'smooth_quartz')
    # what is written down, what is put away and where it all goes.
    k.loot(X, 17, D - 6, 'south').loot(X, 17, other(D - 6), 'north').loot(X + 28, 23, N + 3, 'south', kind='barrel').loot(X - 28, 23, other(N + 3), 'north', kind='barrel')
    k.note(X - 4, 3, F - 1, 'House Rules', '1. The beds are to be made before they are slept in.', '2. The table is to be laid before they arrive.', '3. They are going to arrive.', facing='north')
    k.note(X - 4, 3, other(F - 1), 'House Rules', '1. The beds are to be made before they are slept in.', '2. The table is to be laid before they arrive.', '3. They have arrived.', facing='south')
    k.note(X + 2, 17, D - 6, 'Nine', 'Both houses are the same.\n\nWe have found nine things that are not.', 'We put them right every night. In the morning there are nine.', facing='south')
    k.set(X + 28, 11, Z - 1, 'black_carpet').set(X + 28, 11, Z, 'white_carpet').set(X - 28, 11, Z - 1, 'white_candle[candles=1,lit=true]').set(X - 28, 11, Z, 'black_candle[candles=1,lit=true]')
    k.note(X + 26, 10, Z - 3, 'The Game', 'White to move.', 'It has been white to move for as long as we have been here. Black is very patient. Black has made the tea.', facing='east')
    k.note(X - 26, 10, Z + 2, 'Gate Book', 'In: nobody.\nOut: nobody.', 'In: nobody.\nOut: nobody.\n\nOne umbrella, wet.', facing='west')
    k.lair((X, 1, Z), (X, 3, other(Z - 31)))
    # the ground round it, worn at the gates and ragged at the edge.
    solid = {(x, z) for x, y, z in k.b.grid if y == 0 and k.b.grid[x, y, z] != 'air'}
    near = {p: 0 for p in solid}
    todo = list(solid)
    while todo:
        fresh = []
        for x, z in todo:
            for dx, dz in DIRS.values():
                q = x + dx, z + dz
                if q not in near and near[x, z] < 5:
                    near[q] = near[x, z] + 1
                    fresh.append(q)
        todo = fresh
    for (x, z), d in near.items():
        gate = abs(z - Z + 0.5) < 4 or abs(x - X) < 3
        if d and 0 <= x < 81 and 0 <= z < 90 and d < 3.2 + 1.6 * math.sin(x * 0.41 + z * 0.23) + math.sin(z * 0.7 - x * 0.3):
            k.set(x, 0, z, 'cc:swept_path' if gate else {'cc:mown_turf': 3, 'grass_block': 2, 'moss_block': 1})
            if d == 1 and not gate and (x + z) % 7:
                k.set(x, 1, z, 'azalea_leaves[persistent=true]' if z < Z else 'dark_oak_leaves[persistent=true]')
    return finish(k)


def draw(c):
    kept_house(c)
    fete(c)
    division_one(c)
    manor(c)
