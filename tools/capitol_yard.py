"""What the buildings of the Works Yard have in common: brick walls with piers and round headed windows, saw tooth roofs of copper and glass,
chimneys with a crown. Walls are drawn in the frame of a Local, b 0 is the wall and b -1 what stands out of it."""

import math

from craft import BACK, DIRS
from places_local import Local  # noqa: F401

CU, OLD, NEW = 'waxed_oxidized_cut_copper', 'waxed_weathered_cut_copper', 'waxed_exposed_cut_copper'
BASE = {'polished_tuff': 4, 'tuff_bricks': 1}
BRICK, BAND = 'bricks', 'polished_tuff'
IRON, TILE, STEEL = 'polished_deepslate', 'deepslate_tiles', 'netherite_block'
GLASS = 'light_blue_stained_glass'
LAMP = 'waxed_oxidized_copper_lantern[hanging=true]'
CHAIN = 'waxed_oxidized_copper_chain[axis=y]'
BARS = 'waxed_oxidized_copper_bars'


def hole(a0, a1, y0, y1, head='round'):
    """The cells of an opening from a0 to a1 with its foot at y0. y1 is its last full row and a round head goes on over it."""
    mid, half, cells = (a0 + a1) / 2, (a1 - a0 + 1) / 2, set()
    slack = 0.25 if (a1 - a0) % 2 == 0 and a1 - a0 > 2 else 0.5
    for a in range(a0, a1 + 1):
        rise = int(math.sqrt(max(0, half * half - (a - mid) ** 2)) - slack) if head == 'round' else 0
        cells |= {(a, y) for y in range(y0, y1 + rise + 1)}
    return cells


def wall(p, n, top, holes=(), bands=(), brick=BRICK, trim=BAND, glass='glass', foot=1, first=0, key='waxed_copper_block', stone=None, skin=True, crown=CU):
    """A wall n wide and as high as top, two deep: a skin of brick at b -1 and the wall itself at b 0, with the windows set back between the two. holes are
    (kind, a0, a1, y0, y1[, head]) with glass, way, blind or vent for a kind, bands the heights of its string courses, foot how high the tuff goes and crown its last course."""
    inside, rim, keys = {}, {}, set()
    for kind, a0, a1, y0, y1, *head in holes:
        cells = hole(a0, a1, y0, y1, *head)
        for c in cells:
            inside[c] = kind
        for a, y in cells:
            for da in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if (a + da, y + dy) not in cells:
                        rim[(a + da, y + dy)] = 'sill' if y + dy < y0 else 'head' if y + dy > y1 else 'jamb'
        keys |= {((a0 + a1) // 2 + i, max(y for _, y in cells) + 1) for i in range(1 + (a1 - a0) % 2)}
    stone = stone or BASE
    for a in range(first, n):
        for y in range(top + 1):
            kind, edge = inside.get((a, y)), rim.get((a, y))
            if kind != 'way':
                p.set(a, y, 0, glass if kind == 'glass' else 'waxed_weathered_copper_grate' if kind == 'vent' else 'deepslate_bricks' if kind == 'blind' else stone if y <= foot else brick)
            if kind or not skin:
                continue
            if edge == 'jamb' and y > foot:
                block = trim if y % 2 else brick
            elif edge == 'sill' and y > foot or y in bands:
                block = trim
            elif edge == 'head':
                block = key if (a, y) in keys else trim
            else:
                block = stone if y <= foot else brick
            p.set(a, y, -1, crown if crown and y == top else block)
    return inside


def tooth(k, x0, x1, z0, z1, y, posts=4, ends='we', glass=GLASS, roof=OLD, frame=CU, over=1, brick=BRICK):
    """One tooth of a saw tooth roof: glass that looks south at z1 from y up, a ridge over it and a slope that falls to z0. ends says which of its sides are walled up."""
    n = z1 - z0
    top = y + n
    west, east = x0 - over * ('w' in ends), x1 + over * ('e' in ends)
    for x in range(west, east + 1):
        verge = x in (x0 - 1, x1 + 1)
        for j in range(n + 1):
            z, h = z1 - j, top - j
            if j == 0:
                k.set(x, h, z, frame).set(x, h, z + 1, frame + '_slab[type=top]')
            else:
                k.set(x, h, z, (frame if verge else roof) + '_stairs[facing=south]')
                if verge and h > y:
                    k.set(x, h - 1, z, frame + '_stairs[facing=north,half=top]')
    for x in range(x0, x1 + 1):
        for h in range(y, top):
            k.set(x, h, z1, frame if h == y or (x - x0) % posts == 0 else glass)
        if (x - x0) % posts == 0:
            for j in range(2, n):
                k.soft(x, top - j - 1, z1 - j, 'stripped_dark_oak_wood')
    for side, x in (('w', x0), ('e', x1)):
        if side in ends:
            for j in range(1, n + 1):
                for h in range(y, top - j):
                    k.set(x, h, z1 - j, brick)
            k.fill(x, y, z1, x, top - 1, z1, frame)
    return top


def stack(k, x0, z0, x1, z1, y0, y1, brick=BRICK, every=6, cap=CU):
    """A chimney with bands, a corbelled crown and a smoking mouth."""
    k.fill(x0, y0, z0, x1, y1, z1, brick)
    for y in range(y0 + every, y1 - 4, every):
        k.fill(x0, y, z0, x1, y, z1, BAND)
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if x0 <= x <= x1 and z0 <= z <= z1:
                continue
            way = 'east' if x < x0 else 'west' if x > x1 else 'south' if z < z0 else 'north'
            k.set(x, y1 - 3, z, 'brick_stairs[facing=%s,half=top]' % way)
            k.set(x, y1 - 2, z, IRON).set(x, y1 - 1, z, brick if (x + z) % 2 else BAND).set(x, y1, z, cap)
    k.fill(x0, y1 + 1, z0, x1, y1 + 1, z1, cap + '_slab')
    for x in range(x0 + (x1 - x0 > 1), x1 + (x1 - x0 <= 1)):
        for z in range(z0 + 1, z1):
            k.set(x, y1 + 1, z, 'air').set(x, y1, z, 'campfire[lit=true,signal_fire=true]').set(x, y1 - 1, z, 'hay_block[axis=y]')
    return k


def hang(k, x, y, z, up, lamp=LAMP):
    """A lamp on a chain from whatever is over it."""
    k.set(x, y, z, lamp)
    while y + 1 < up and k.empty(x, y + 1, z):
        y += 1
        k.set(x, y, z, CHAIN)
    return k


def plate(k, x, y, z, way, *lines, wood='dark_oak', wall=IRON):
    """A sign on a wall that looks way. Where nothing solid is behind it a plate of iron is put there."""
    dx, dz = DIRS[BACK[way]]
    if k.empty(x + dx, y, z + dz) or 'glass' in k.get(x + dx, y, z + dz):
        k.set(x + dx, y, z + dz, wall)
    return k.sign(x, y, z, '%s_wall_sign[facing=%s]' % (wood, way), *lines)
