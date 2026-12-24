"""The places of The Seam (D6), where a cold country hangs over a warm one and the two crews who dug towards each other turned out to be one crew. Whatever stands on the floor in
rust and clay hangs from the roof in ice and pale wood. copy_104.py calls draw(c).

Clay, red sandstone and acacia belong to the floor, rime, quartz and pale oak to the roof. Green is the join and nothing else is green."""

import math
import random
import re

from craft import BACK, DIRS
from joinery import winding
from places_forms import flipped, pixels
from places_sculpt import TAU, Potter, big_chain, cells, finish, hung, lerp, pipe, smooth, spill

LOAM = {'cc:lower_loam': 6, 'terracotta': 1}
TRIM = 'smooth_red_sandstone'
WOOD = {'acacia_planks': 8, 'stripped_acacia_wood[axis=y]': 1}
POST = 'stripped_acacia_log[axis=y]'
ROCK = {'cc:seam_gneiss': 5, 'cc:pressed_shale': 2}
SHALE = 'cc:pressed_shale'
JOIN = 'verdant_froglight[axis=y]'
GLOW, FROST = 'ochre_froglight[axis=y]', 'pearlescent_froglight[axis=y]'
CHAIN = 'iron_chain[axis=y]'

# What a thing of the floor is on the roof. What cannot hang is left out.
OVER = {'cc:lower_loam': 'snow_block', 'terracotta': 'packed_ice', 'orange_terracotta': 'cc:upper_rime', 'red_terracotta': 'blue_ice', 'white_terracotta': 'light_blue_terracotta', 'cut_red_sandstone': 'quartz_bricks',
        'red_sandstone': 'calcite', 'smooth_red_sandstone': 'polished_calcite', 'smooth_red_sandstone_stairs': 'smooth_quartz_stairs', 'smooth_red_sandstone_slab': 'smooth_quartz_slab',
        'red_sandstone_stairs': 'quartz_stairs', 'red_sandstone_slab': 'quartz_slab', 'red_sandstone_wall': 'diorite_wall', 'orange_wool': 'light_blue_wool', 'red_wool': 'white_wool',
        'ochre_froglight': 'pearlescent_froglight', 'lantern': 'soul_lantern', 'waxed_copper_block': 'waxed_oxidized_copper', 'waxed_cut_copper': 'waxed_oxidized_cut_copper',
        'waxed_cut_copper_stairs': 'waxed_oxidized_cut_copper_stairs', 'waxed_cut_copper_slab': 'waxed_oxidized_cut_copper_slab', 'orange_stained_glass_pane': 'light_blue_stained_glass_pane',
        'orange_stained_glass': 'light_blue_stained_glass', 'orange_concrete': 'light_blue_concrete', 'smooth_sandstone': 'snow_block', 'cinnabar_bricks': 'packed_ice_bricks', 'cinnabar_brick_stairs': 'packed_ice_brick_stairs',
        'cinnabar_brick_slab': 'packed_ice_brick_slab', 'bricks': 'snow_bricks'}
WOODS = {'acacia': 'pale_oak', 'spruce': 'birch', 'dark_oak': 'pale_oak'}
STAYS = ('_carpet', 'candle', '_pot', '_bed', 'cake', 'chest', '_banner', '_sign', 'grass', '_plate', 'potted_', 'rail', 'torch', 'campfire', 'cauldron', 'anvil', 'brewing', '_door', 'bell', 'snow[')


def cold(block):
    """A thing of the floor as the crew on the roof has it: turned over and in their colours. None for what would fall."""
    name, _, state = block.partition('[')
    if any(word in block for word in STAYS):
        return None
    if name in OVER:
        name = OVER[name]
    else:
        for wood, other in WOODS.items():
            name = name.replace(wood, other) if '_oak' not in name or wood == 'dark_oak' else name
    if name.endswith('_stairs') and 'half=' not in state:
        state = 'half=bottom' + (',' + state if state else '')
    if name.endswith('_slab') and 'type=' not in state:
        state = 'type=bottom' + (',' + state if state else '')
    if name.endswith('lantern') and name != 'sea_lantern' and 'hanging=' not in state:
        state = 'hanging=false'
    return flipped(name + ('[%s]' % state if state else ''))


def doubled(k, twice, low, high, keep=None, about=None):
    """Hangs the double of what stands between two levels: what is at y comes back at twice - y. about is a line along z round which it is turned over. Without one it is a mirror."""
    swap = {'north': 'south', 'south': 'north'}
    for (x, y, z), role in sorted(k.b.grid.items()):
        if low <= y <= high and role != 'air' and (not keep or keep(x, y, z)):
            block = cold(k.b.palette[role].replace('minecraft:', '').replace('civilcraft:', 'cc:'))
            if block and about is not None:
                block = re.sub(r'facing=(north|south)', lambda m: 'facing=' + swap[m.group(1)], block)
            if block:
                k.set(x, twice - y, z if about is None else 2 * about - z, block)
    return k


def out(dx, dz):
    """The way that leads outward from the middle, as a stair needs it."""
    return ('east' if dx > 0 else 'west') if abs(dx) >= abs(dz) else ('south' if dz > 0 else 'north')


def polar(cx, cz):
    """Spots by how far out and which way: at(r, degrees from the east by the south)."""
    return lambda r, a: (round(cx + r * math.cos(math.radians(a))), round(cz + r * math.sin(math.radians(a))))


def painted(text, big, half=False):
    """The cells of a word laid flat with its middle at 0, 0: columns to the east and rows to the south, each dot big blocks wide. half turns it round by half a turn."""
    dots, wide = pixels(text)
    got = {(i * big + a - wide * big // 2, j * big + b - 5 * big // 2) for i, j in dots for a in range(big) for b in range(big)}
    return {(-x, -y) for x, y in got} if half else got


def amber(k, x, y, z, h, r):
    """A tree of the warm country, the colour of a crust. The biome tints its leaves."""
    return k.tree(x, y, z, h, 'acacia_log', 'oak_leaves', r)


def hanging_fir(k, x, y, z, n, wide):
    """A fir of the other country: its trunk comes out of the roof at y and it is widest there."""
    k.fill(x, y - n, z, x, y, z, 'stripped_spruce_log[axis=y]')
    for j in range(1, n):
        rr = wide * (1 - j / n) * (0.62 if j % 2 else 1.0)
        for a in range(-int(rr) - 1, int(rr) + 2):
            for b in range(-int(rr) - 1, int(rr) + 2):
                if math.hypot(a, b) <= rr:
                    k.soft(x + a, y - j, z + b, 'spruce_leaves[persistent=true]')
    return k.set(x, y - n - 1, z, 'spruce_leaves[persistent=true]')


# 1. Both Of It

def both_of_it(c):
    """A house of assembly for two floors: a ring of benches in clay and wood, the same ring in ice over it with the seats downward, and eight jacks that hold the two apart."""
    k = Potter(c.build('seamline_both_of_it', (109, 58, 109), 'the room both crews built so that the two floors had somewhere to disagree. The benches stand on the floor and hang from the roof. '
                       'Eight jacks keep the gap open and the vote has been even since the first day'), grain=(3.2, 1.8))
    M, TOP = 54, 39
    at = polar(M, M)
    FLOOR, GAL = 29.6, 43.6
    word = painted('DOWN', 3)
    JACKS = [22.5 + 45 * i for i in range(8)]

    def tier(d):
        return int((d - 31) / 2.1)

    def bay(th):
        return (((th + 4.5) / 9) % 1 - 0.5) * 8

    # The land under it: a ragged round, wider at the corners.
    for x in range(109):
        for z in range(109):
            dx, dz = x - M, z - M
            d, th = math.hypot(dx, dz), math.atan2(dz, dx)
            rim = 53.0 + 9.5 * math.sin(2 * th) ** 2 + 1.6 * math.sin(th * 9 + 1) + 1.0 * math.sin(th * 23)
            if 51 < d <= rim:
                k.set(x, 0, z, LOAM if d < rim - 1.4 or (x * 7 + z * 5) % 3 else ROCK)
    # The lower half, ring by ring.
    for x in range(1, 108):
        for z in range(1, 108):
            dx, dz = x - M, z - M
            d, th = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 360
            if d > 52.6:
                continue
            u = bay(th)
            if d <= FLOOR:
                k.set(x, 0, z, 'prismarine_bricks' if FLOOR - 1.1 < d or 10.6 < d <= 11.4 and (dx, dz) not in word else GLOW if (dx, dz) in word else 'terracotta' if int(d // 3.7) % 2 else 'cc:lower_loam')
                continue
            k.set(x, 0, z, TRIM if d < 41 else {'cut_red_sandstone': 3, 'terracotta': 1})
            if d <= 31:
                k.fill(x, 1, z, x, 2, z, 'cut_red_sandstone')
            elif d <= GAL:
                t = tier(d)
                if d < 41:
                    k.fill(x, 1, z, x, 1 + t, z, 'terracotta')
                k.set(x, 2 + t, z, 'acacia_planks')
                if (d - 31) / 2.1 % 1 > 0.5:
                    k.set(x, 3 + t, z, 'acacia_stairs[facing=%s]' % out(dx, dz))
            if d > 40.2 and d <= 50:
                k.fill(x, 6, z, x, 7, z, 'cut_red_sandstone' if abs(u) > 3 else 'terracotta')
                if d < 41:
                    k.fill(x, 1, z, x, 5, z, 'cut_red_sandstone' if abs(u) > 2.6 else 'red_terracotta')
            if GAL < d <= 50:
                k.set(x, 8, z, 'acacia_planks' if d < 49 else TRIM)
            if d > 50:
                pier = abs(u) > 2.45
                if d <= 51.6 or pier and abs(u) > 3.1:
                    if pier:
                        k.fill(x, 1, z, x, 6, z, 'cut_red_sandstone')
                    else:
                        k.set(x, 6, z, TRIM)
                        if abs(u) > 1.5:
                            k.set(x, 5, z, TRIM)
                    k.set(x, 7, z, 'terracotta').set(x, 8, z, TRIM)
                    if d <= 51.6:
                        k.set(x, 9, z, 'cut_red_sandstone')
                        if abs(u) > 3.1:
                            k.set(x, 10, z, 'cut_red_sandstone')
                elif d <= 52.3:
                    k.set(x, 8, z, TRIM)
    for i in range(40):
        x, z = at(50.8, 9 * i + 4.5)
        k.set(x, 11, z, 'lantern[hanging=false]')
        hx, hz = at(45.5 if i % 2 else 48.2, 9 * i + 4.5)
        k.set(hx, 5, hz, 'lantern[hanging=true]')
    # Lights let into the floor. The roof has them too.
    for i in range(24):
        x, z = at(24.5, 15 * i + 7.5)
        if (x - M, z - M) not in word:
            k.set(x, 0, z, GLOW)
    # Three ways in under the benches, open to the sky where the benches are low.
    for way in ('east', 'south', 'west'):
        fx, fz = DIRS[way]
        for r in range(28, 54):
            for w in range(-3, 4):
                x, z = M + fx * r - fz * w, M + fz * r + fx * w
                d = math.hypot(x - M, z - M)
                if d <= FLOOR:
                    continue
                if abs(w) <= 2:
                    k.air(x, 1, z, x, 5 if d > 39.4 else 12, z).set(x, 0, z, TRIM if abs(w) < 2 else 'terracotta')
                elif d < 39.4:
                    top = 2 + tier(d) if d > 31 else 2
                    k.fill(x, 1, z, x, top, z, 'cut_red_sandstone').air(x, top + 1, z, x, top + 4, z).set(x, top + 1, z, 'red_sandstone_wall')
        x, z = M + fx * 47, M + fz * 47
        k.set(x, 5, z, 'lantern[hanging=true]')
    # Four lanes up through the benches.
    for a in (45, 135, 225, 315):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        for x in range(1, 108):
            for z in range(1, 108):
                dx, dz = x - M, z - M
                along, across = dx * ca + dz * sa, -dx * sa + dz * ca
                d = math.hypot(dx, dz)
                if along < 0 or abs(across) > 1.6 or not FLOOR - 1 < d <= GAL:
                    continue
                if d <= FLOOR:
                    k.set(x, 1, z, 'smooth_red_sandstone_slab[type=bottom]')
                elif d <= 31:
                    k.set(x, 1, z, TRIM).set(x, 2, z, 'smooth_red_sandstone_slab[type=bottom]' if d > 30.3 else 'air')
                else:
                    t = tier(d)
                    k.set(x, 2 + t, z, TRIM).set(x, 3 + t, z, 'smooth_red_sandstone_slab[type=bottom]' if (d - 31) / 2.1 % 1 > 0.5 else 'air')
        for r in (33.5, 41.8):
            for s in (-2.4, 2.4):
                x, z = round(M + r * ca - s * sa), round(M + r * sa + s * ca)
                y = 3 + tier(r)
                k.set(x, y, z, 'acacia_fence').set(x, y + 1, z, 'acacia_fence').set(x, y + 2, z, 'lantern[hanging=false]')
    for i in range(16):
        a = 11.25 + 22.5 * i
        if min(abs((a - b + 180) % 360 - 180) for b in (0, 90, 180, 270)) > 9:
            x, z = at(37.8, a)
            y = 3 + tier(math.hypot(x - M, z - M))
            k.set(x, y, z, 'acacia_fence').set(x, y + 1, z, 'acacia_fence').set(x, y + 2, z, 'lantern[hanging=false]')
    # The speaker's place in the north: a niche for the way down with the desk on top of it.
    k.fill(M - 6, 1, M - 44, M + 6, 7, M - 30, 'cut_red_sandstone').fill(M - 6, 8, M - 44, M + 6, 8, M - 29, 'acacia_planks').air(M - 6, 9, M - 44, M + 6, 14, M - 29)
    for s in (-1, 1):
        k.fill(M + s * 6, 1, M - 29, M + s * 6, 8, M - 29, TRIM).fill(M + s * 5, 1, M - 29, M + s * 5, 7, M - 29, 'cut_red_sandstone').set(M + s * 4, 7, M - 29, TRIM)
        k.fill(M + s * 6, 9, M - 43, M + s * 6, 9, M - 29, 'red_sandstone_wall').set(M + s * 6, 10, M - 29, 'lantern[hanging=false]').set(M + s * 6, 10, M - 36, 'lantern[hanging=false]')
    k.air(M - 4, 1, M - 35, M + 4, 7, M - 29).fill(M - 4, 0, M - 35, M + 4, 0, M - 29, TRIM).fill(M - 3, 8, M - 29, M + 3, 8, M - 29, TRIM)
    k.fill(M - 5, 9, M - 29, M + 5, 9, M - 29, 'cut_red_sandstone').fill(M - 3, 9, M - 30, M + 3, 9, M - 30, 'stripped_acacia_log[axis=x]').fill(M - 1, 10, M - 30, M + 1, 10, M - 30, 'acacia_slab[type=bottom]')
    k.set(M, 9, M - 32, 'acacia_stairs[facing=north]').set(M - 1, 9, M - 32, 'acacia_trapdoor[facing=west,open=true]').set(M + 1, 9, M - 32, 'acacia_trapdoor[facing=east,open=true]')
    # Behind it the count: 31 on this side and 31 on that one.
    k.fill(M - 10, 9, M - 51, M + 10, 19, M - 49, 'cut_red_sandstone').fill(M - 8, 9, M - 49, M + 8, 19, M - 49, 'red_terracotta')
    for s in (-1, 1):
        k.fill(M + s * 10, 9, M - 48, M + s * 10, 19, M - 48, TRIM)
    # Its back, which is what comes into sight from the north.
    for x in range(M - 10, M + 11, 5):
        k.fill(x, 9, M - 52, x, 19, M - 52, TRIM)
    k.fill(M - 11, 12, M - 52, M + 11, 12, M - 52, 'terracotta').fill(M - 11, 9, M - 52, M - 11, 12, M - 50, TRIM).fill(M + 11, 9, M - 52, M + 11, 12, M - 50, TRIM)
    # The jacks: a foot, a screw with its thread and a nut that is half ours.
    for a in JACKS:
        jx, jz = at(47, a)
        for x in range(jx - 4, jx + 5):
            for z in range(jz - 4, jz + 5):
                rr, th = math.hypot(x - jx, z - jz), math.atan2(z - jz, x - jx) / TAU
                for y in range(9, 20):
                    if y == 9 and rr <= 2.8 or y == 10 and rr <= 2.2:
                        k.set(x, y, z, SHALE)
                    elif y >= 17 and rr <= 3.2:
                        k.set(x, y, z, JOIN if y == 19 and rr > 2.2 else SHALE)
                    elif rr <= 1.5:
                        k.set(x, y, z, 'waxed_copper_block')
                    elif rr <= 2.3 and (th * 3 + y) % 3 < 1:
                        k.set(x, y, z, 'waxed_cut_copper')
        if a != 112.5:
            for i in range(2, 7):
                for fx, fz in DIRS.values():
                    k.set(jx + fx * i, 13, jz + fz * i, 'stripped_acacia_log[axis=%s]' % ('x' if fx else 'z'))
            for fx, fz in DIRS.values():
                k.fill(jx + fx * 6, 12, jz + fz * 6, jx + fx * 6, 12, jz + fz * 6, CHAIN)
    # Two ramps from the walk under the gallery up to it.
    for a in (146, 326):
        winding(k, M, M, 46.8, 49.2, 1, 8, 'acacia_slab', per=TAU * 48 / 2, turn=a / 360, clear=4)
        for i in range(8, 20):
            x, z = at(46.1, a + i)
            k.soft(x, 9, z, 'acacia_fence')
        for r in (46.5, 47.5, 48.5, 49.5):
            x, z = at(r, a + 6.6)
            k.soft(x, 9, z, 'acacia_fence')

    # Now the same again for the other crew.
    doubled(k, TOP, 0, 19, lambda x, y, z: math.hypot(x - M, z - M) <= 52.6 and not (y == 0 and (x - M, z - M) in word))
    for dx, dz in word:
        k.set(M + dx, TOP, M + dz, 'snow_block')
    for dx, dz in word:
        k.set(M + dx, TOP, M - dz, FROST)
    lit, wide = pixels('31')
    for i, j in lit:
        for a in range(2):
            for b in range(2):
                x = M - 7 + i * 2 + a
                k.set(x, 19 - j * 2 - b, M - 49, GLOW).set(2 * M - x, 20 + j * 2 + b, M - 49, FROST)
    lit, wide = pixels('BOTH')
    k.fill(M - 9, 13, M - 52, M + 9, 19, M - 52, 'red_terracotta').fill(M - 9, 20, M - 52, M + 9, 26, M - 52, 'blue_ice')
    for i, j in lit:
        k.set(M + 7 - i, 18 - j, M - 52, 'smooth_sandstone').set(M - 7 + i, 21 + j, M - 52, 'snow_block')
    # The plate of rock it was let down on, with the eye the crane took it by.
    for x in range(109):
        for z in range(109):
            dx, dz = x - M, z - M
            d, th = math.hypot(dx, dz), math.atan2(dz, dx)
            rim = 52.4 + 8.5 * math.sin(2 * th) ** 2 + 1.8 * math.sin(th * 7 + 2) + 1.1 * math.sin(th * 19 + 1)
            if d <= max(51.6, rim):
                n = 0.5 * math.sin(x * 0.23 + 1) * math.cos(z * 0.19) + 0.5 * math.sin((x + z) * 0.11)
                top = 41 + round(1.6 + n * 1.7 - 1.6 * max(0, d - 46) / 8)
                if d > 51.6:
                    k.soft(x, TOP, z, 'cc:upper_rime')
                    if (x * 13 + z * 7) % 5 == 0:
                        k.set(x, 38, z, 'packed_ice')
                k.fill(x, 40, z, x, max(40, top - 1), z, 'packed_ice' if d > 50 else 'deepslate').set(x, max(40, top), z, 'deepslate' if top < 42 or n > 0.62 else SHALE if (x + z * 2 + 6 * math.sin(z * 0.12)) % 17 < 3 else 'tuff')
    EYE = 49
    k.disc(M, 43, M, 7.5, SHALE).disc(M, 44, M, 5.5, SHALE)
    for x in range(M - 9, M + 10):
        for y in range(43, 58):
            for z in range(M - 2, M + 3):
                if math.hypot(math.hypot(x - M, y - EYE) - 5.8, z - M) <= 1.9:
                    k.set(x, y, z, {'polished_deepslate': 4, 'gray_concrete': 3})
    # Its chain still lies over the edge.
    a = math.radians(21)
    ca, sa = math.cos(a), math.sin(a)
    for p, q in (((M + 7, 45, M), (M + 26 * ca, 44, M + 26 * sa)), ((M + 26 * ca, 44, M + 26 * sa), (M + 55.4 * ca, 44, M + 55.4 * sa)), ((M + 55.4 * ca, 44, M + 55.4 * sa), (M + 56 * ca, 2, M + 56 * sa))):
        big_chain(k, p, q, {'polished_deepslate': 4, 'gray_concrete': 3})
    for i in range(3):
        b = a + 0.05 * (i - 1)
        big_chain(k, (M + (52 + i) * math.cos(b), 1, M + (52 + i) * math.sin(b)), (M + (55 - i) * math.cos(b + 0.13), 1 + i % 2, M + (55 - i) * math.sin(b + 0.13)), {'polished_deepslate': 4, 'gray_concrete': 3})
    # Trees at the corners, theirs over ours.
    for a, r in ((45, 60), (132, 61), (224, 60), (318, 61)):
        x, z = at(r, a)
        amber(k, x, 1, z, 7, 3.4)
        hanging_fir(k, x, 38, z, 13, 3.6)
    for a, r in ((38, 57), (54, 58), (140, 58), (231, 58), (312, 57)):
        x, z = at(r, a)
        k.rock(x, 1, z, 1.8, ROCK)

    # A stair round one of the jacks and a walk hung under the other gallery.
    jx, jz = at(47, 112.5)
    for x in range(1, 108):
        for z in range(1, M + 1 + 50):
            dx, dz = x - M, z - M
            d, th = math.hypot(dx, dz), (math.degrees(math.atan2(dz, dx)) + 135) % 360 - 135
            if 40.4 <= d <= 43.6 and -92 <= th <= 116:
                k.set(x, 26, z, 'acacia_planks')
                if d < 41.3 or d > 42.7 and th < 104:
                    k.soft(x, 27, z, 'acacia_fence')
    for a in range(-88, 104, 9):
        for r in (40.8, 43.2):
            x, z = at(r, a)
            y = 28
            while k.empty(x, y, z) and y < 38:
                y += 1
            if k.get(x, 27, z) == 'acacia_fence' and not k.empty(x, 26, z):
                k.fill(x, 28, z, x, y - 1, z, CHAIN)
    winding(k, jx, jz, 3.7, 5.8, 9, 26, 'acacia_slab', per=8, turn=0.5625, clear=4, rail='acacia_fence')
    k.fill(M - 5, 26, M - 43, M + 5, 26, M - 34, 'acacia_planks').air(M - 5, 27, M - 43, M + 5, 28, M - 34)
    k.rail([(M + 5, M - 38), (M + 5, M - 34), (M - 5, M - 34), (M - 5, M - 43)], 27, 'acacia_fence')
    for x, z in ((M - 5, M - 34), (M + 5, M - 34), (M - 5, M - 43)):
        k.fill(x, 28, z, x, 30, z, CHAIN)
    for a in range(-84, 104, 9):
        x, z = at(43.2, a + 0.5)
        if k.get(x, 27, z) == 'acacia_fence' and k.empty(x, 28, z):
            k.set(x, 28, z, 'lantern[hanging=false]')
    for x, z in ((M - 4, M - 35), (M + 4, M - 35), (M - 4, M - 42)):
        k.set(x, 27, z, 'lantern[hanging=false]')
    # A hole somebody sawed into their floor, and what is left of their cloak room.
    lx, lz = at(44.6, 350)
    ox, oz = at(45.6, 350)
    k.fill(*(min(lx, ox) - 1, 26, min(lz, oz) - 1), *(max(lx, ox) + 1, 26, max(lz, oz) + 1), 'acacia_planks')
    k.air(min(lx, ox) - 2, 27, min(lz, oz) - 1, max(lx, ox) + 1, 27, max(lz, oz) + 1).air(lx, 27, lz, lx, 36, lz).ladder(lx, lz, 27, 34, BACK[out(ox - M, oz - M)], back=POST)

    # Under the gallery: coats, a kitchen, papers and beds for whoever did not want to go home.
    def along(a, r=42):
        x, z = at(r, a)
        return x, z, out(x - M, z - M)
    for i in range(18):
        x, z, way = along(278 + i * 3.6, 41.6)
        bx, bz = k.way(BACK[way], 1)
        if k.empty(x, 3, z) and not k.empty(x + bx, 3, z + bz):
            k.set(x, 3, z, '%s_wall_banner[facing=%s]' % (('orange', 'red', 'brown')[i % 3], way))
    for a in (12, 24, 36):
        x, z = at(45, a)
        k.table(x - 1, 1, z - 1, 3, 2, 'acacia', ('candle[candles=3,lit=true]', 'cake', 'flower_pot'), 'acacia_stairs')
    for a, block in ((50, 'smoker[facing=%s,lit=true]'), (52.6, 'smoker[facing=%s,lit=true]'), (55, 'barrel[facing=%s]'), (57.6, 'crafting_table')):
        x, z, way = along(a, 42)
        k.set(x, 1, z, block % way if '%' in block else block)
    for a in (166, 172, 188 + 6, 200, 206):
        x, z, way = along(a, 42)
        k.shelves(x, 1, z, way, 2, 3)
    for a in (214, 222, 230, 238, 246):
        x, z, way = along(a, 43)
        k.bed(x, 1, z, way, ('orange', 'red')[int(a) % 2])
    x, z, way = along(258, 42.4)
    k.loot(x, 1, z, way, 'seamline_both_of_it')
    x, z, way = along(62, 42)
    k.loot(x, 1, z, way, 'seamline_both_of_it', 'barrel')
    k.loot(M + 4, 9, M - 42, 'south', 'seamline_both_of_it')
    k.loot(M + 3, 27, M - 42, 'south', 'seamline_both_of_it')
    for a in range(284, 350, 8):
        x, z = at(43 if a % 16 else 49, a)
        k.soft(x, 34, z, FROST)
    x, z, way = along(318, 42.6)
    k.loot(x, 34, z, way, 'seamline_both_of_it')
    k.stand(M - 2, 9, M - 33, 0, 'parted')
    x, z = at(45, 300)
    k.stand(x, 34, z, 60, 'parted')
    k.lair((M, 1, M), (M, 1, M - 32))
    k.note(M + 3, 1, M + 44, 'House Rules', 'One: whoever speaks stands still. Two: nobody points at a member overhead. Three: nobody claims a floor by standing on it.',
           'Members overhead have read these rules. They hang over the other door.', facing='west')
    k.note(M - 7, 1, M - 27, 'Last Entry', 'We built the room so they would have somewhere to disagree. They agreed to use it. Neither will say which floor it belongs to.',
           'Do not stand in the middle when they are talking. One of them is always about to be right.', facing='south')
    k.note(M + 1, 10, M - 30, 'Motion 1', 'That this floor is the floor and that one is the ceiling. For, 31. Against, 31.',
           'The names of those against are the names of those for. The clerk had them sign again. They signed in the same hand.', facing='north')
    x, z = at(44.4, 68)
    k.note(x, 9, z, 'Jack Sheet', 'Eight jacks. Every morning both crews give each of them one turn. We turn to the left. From up there it is to the right.',
           'The gap has not changed by a finger since the third of March.', facing='north')
    k.note(M - 3, 27, M - 42, 'The Other Speaker', 'He stands at his desk the way I stand at mine. When I lift my hand he lifts his.', 'On Tuesday I did not lift my hand. He did.', facing='south')
    x, z = at(44.5, 312)
    k.note(x, 34, z, 'Cloak Room', '31 hooks and 31 coats. My name is in the collar of number nine.', 'I climbed down to look at ours. My name is in the collar of number nine.', facing='west')
    finish(k)


# 2. The Meeting Hall

def meeting_hall(c):
    """A house, and the same house on its head on top of it. Their roofs run into each other, and where they do there is one long room with a table on its floor and a table on its roof."""
    k = Potter(c.build('seamline_meeting_hall', (70, 54, 50), 'where two crews broke into the same room from two sides. One house stands and one hangs. They share a ridge. In the room between them '
                       'the table has been laid twice'), grain=(3.0, 1.8))
    T, CZ = 43, 25
    X0, X1 = 27, 60
    PX = 12
    POSTS = (27, 34, 41, 46, 53, 60)

    def reach(x, z):
        a = math.atan2(z - CZ, x - 35)
        return math.hypot((x - 35) / 34.5, (z - CZ) / 24.5) + 0.05 * math.sin(a * 5 + 1) + 0.035 * math.sin(a * 11)

    def roof(z):
        return 12 + min(z - 13, 37 - z)

    # Ground, and the hill that turns into the pillar.
    for x in range(70):
        for z in range(50):
            f = reach(x, z)
            if f < 1:
                k.set(x, 0, z, LOAM if f < 0.93 or (x * 5 + z * 3) % 4 else ROCK)
            for y in range(1, 22):
                a = math.atan2(z - CZ, x - PX)
                r = 6.2 + 8.6 * (1 - y / 21.5) ** 2.1 + 0.8 * math.sin(a * 3 + y * 0.25) + 0.5 * math.sin(a * 7 - y * 0.4)
                d = math.hypot(x - PX, z - CZ)
                if d <= r and f < 1.02 and x < X0 + 1:
                    k.set(x, y, z, 'cc:pressed_shale' if y == 21 or (y * 3 + int(a * 2)) % 11 == 0 else 'terracotta' if d > r - 1.4 and y < 9 and (y + int(a * 4)) % 4 else 'cc:seam_gneiss')
    # The lower house. Sandstone below, posts and plaster above it, pushed out over the street by one block.
    k.fill(X0, 0, 14, X1, 0, 36, 'cut_red_sandstone').fill(X0 + 1, 0, 15, X1 - 1, 0, 35, WOOD)
    k.fill(X0, 1, 14, X1, 5, 36, 'cut_red_sandstone').air(X0 + 1, 1, 15, X1 - 1, 5, 35)
    k.fill(X0, 1, 14, X1, 1, 14, 'terracotta').fill(X0, 1, 36, X1, 1, 36, 'terracotta').fill(X0, 1, 14, X0, 1, 36, 'terracotta').fill(X1, 1, 14, X1, 1, 36, 'terracotta')
    k.fill(X0, 6, 13, X1, 6, 37, 'stripped_acacia_log[axis=x]').fill(X0 + 1, 6, 15, X1 - 1, 6, 35, WOOD)
    k.fill(X0, 7, 13, X1, 11, 37, 'smooth_sandstone').air(X0 + 1, 7, 14, X1 - 1, 11, 36).fill(X0, 11, 13, X1, 11, 13, 'stripped_acacia_log[axis=x]').fill(X0, 11, 37, X1, 11, 37, 'stripped_acacia_log[axis=x]')
    for x in POSTS:
        for z in (13, 37):
            k.fill(x, 7, z, x, 11, z, POST).set(x, 5, z, 'acacia_stairs[facing=%s,half=top]' % ('south' if z == 13 else 'north'))
        for z in (14, 36):
            k.fill(x, 1, z, x, 5, z, TRIM)
    for z in (13, 20, 30, 37):
        for x in (X0, X1):
            k.fill(x, 7, z, x, 11, z, POST).fill(x, 1, max(14, min(36, z)), x, 5, max(14, min(36, z)), TRIM)
    for x in (30, 37, 49, 56):
        for z, way in ((14, 'north'), (36, 'south')):
            k.fill(x, 2, z, x + 1, 4, z, 'glass_pane').fill(x - 1, 1, z + (1 if z > 20 else -1), x + 2, 1, z + (1 if z > 20 else -1), 'smooth_red_sandstone_slab[type=top]')
        for z in (13, 37):
            o = 1 if z > 20 else -1
            k.fill(x, 8, z, x + 1, 10, z, 'glass_pane').fill(x, 7, z + o, x + 1, 7, z + o, 'acacia_trapdoor[facing=%s,half=top,open=false]' % ('south' if o > 0 else 'north'))
            for s, xx in (('west', x - 1), ('east', x + 2)):
                k.fill(xx, 8, z + o, xx, 10, z + o, 'acacia_trapdoor[facing=%s,half=bottom,open=true]' % ('south' if o > 0 else 'north'))
    for x in (X0, X1):
        for z in (17, 24, 32):
            k.fill(x, 2, z, x, 4, z + (2 if z == 24 else 1), 'glass_pane').fill(x, 8, z, x, 10, z + (2 if z == 24 else 1), 'glass_pane')
    # Floors and partitions: a hall in the middle and two rooms on each side of it.
    k.fill(X0, 12, 14, X1, 12, 36, WOOD)
    for x in (41, 46):
        k.fill(x, 1, 15, x, 5, 35, 'smooth_sandstone').fill(x, 7, 14, x, 11, 36, 'smooth_sandstone')
        for z in (15, 22, 28, 35):
            k.fill(x, 1, z, x, 5, z, POST).fill(x, 7, z, x, 11, z, POST)
        k.air(x, 1, 32, x, 3, 33).air(x, 7, 17, x, 9, 18)
    for x in range(X0 + 1, X1):
        if x % 4 == 3 and x not in (43, 47):
            k.fill(x, 5, 15, x, 5, 35, 'stripped_acacia_log[axis=z]').fill(x, 11, 14, x, 11, 36, 'stripped_acacia_log[axis=z]')
    for x in (41, 46):
        k.fill(x, 5, 15, x, 5, 35, 'stripped_acacia_log[axis=z]').fill(x, 11, 14, x, 11, 36, 'stripped_acacia_log[axis=z]')
    # The roof, up to where the room between the houses begins.
    for z in range(12, 39):
        y = roof(z)
        if y > 21:
            continue
        way = 'south' if z < CZ else 'north'
        for x in range(X0 - 1, X1 + 2):
            k.set(x, y, z, 'cinnabar_brick_stairs[facing=%s]' % way)
            if 13 <= z <= 37:
                k.set(x, y - 1, z, 'acacia_planks' if X0 <= x <= X1 else 'stripped_acacia_log[axis=z]')
        for x in (X0, X1):
            if y > 13:
                k.fill(x, 12, z, x, y - 2, z, POST if z in (17, 20, 30, 33) else 'smooth_sandstone')
    # The front door and its porch.
    k.air(43, 1, 36, 44, 2, 36).door(43, 1, 36, 'north', 'acacia_door').door(44, 1, 36, 'north', 'acacia_door', opened=True)
    k.fill(43, 3, 36, 44, 3, 36, 'smooth_red_sandstone')
    for x in (39, 48):
        k.fill(x, 1, 41, x, 3, 41, POST).set(x, 1, 41, TRIM).fill(x, 1, 38, x, 1, 40, 'acacia_fence')
    k.fill(38, 4, 37, 49, 4, 42, WOOD).fill(38, 5, 37, 49, 5, 42, 'cinnabar_brick_slab[type=bottom]').fill(39, 0, 37, 48, 0, 41, TRIM)
    k.set(43, 3, 40, 'lantern[hanging=true]').set(44, 3, 40, 'lantern[hanging=true]')
    # The chimney, which has to end under their roof.
    k.fill(30, 1, 30, 32, 21, 32, 'bricks').fill(31, 1, 31, 31, 21, 31, 'air')

    # The room between: only its lower half is ours to draw.
    RX0, RX1 = 19, 64
    k.fill(RX0, 16, 19, RX1, 16, 31, WOOD).air(RX0 + 1, 17, 20, RX1 - 1, 21, 30)
    for x in range(RX0, RX1 + 1):
        rib = (x - RX0) % 5 == 0
        for z, s in ((19, 1), (31, -1)):
            k.fill(x, 17, z, x, 18, z, 'cut_red_sandstone').fill(x, 19, z, x, 21, z, SHALE if rib else 'lime_stained_glass').set(x, 16, z, 'terracotta')
            if rib:
                k.fill(x, 15, z - s, x, 21, z - s, SHALE).set(x, 17, z + s, 'cut_red_sandstone')
                k.set(x, 14, z - s, 'red_sandstone_stairs[facing=%s,half=top]' % ('south' if s > 0 else 'north')) if x in (19, 24, 64) else None
        if x < X0 or x > X1:
            k.fill(x, 15, 20, x, 15, 30, 'stripped_acacia_log[axis=x]' if x % 5 else SHALE)
    for x in (RX0, RX1):
        k.fill(x, 17, 20, x, 21, 30, 'cut_red_sandstone').fill(x, 17, 24, x, 21, 26, SHALE).air(x, 17, 25, x, 18, 25)
        for z in (22, 28):
            k.fill(x, 19, z, x, 21, z, 'lime_stained_glass')
    # Its table with a chair for everybody.
    k.fill(28, 16, 22, 56, 16, 28, 'smooth_sandstone')
    k.fill(30, 17, 24, 54, 17, 26, 'acacia_slab[type=top]')
    for x in (31, 37, 43, 49, 53):
        k.fill(x, 17, 25, x, 17, 25, 'stripped_acacia_log[axis=x]')
    for x in range(31, 54, 2):
        k.set(x, 17, 23, 'acacia_stairs[facing=north]').set(x, 17, 27, 'acacia_stairs[facing=south]')
    k.set(29, 17, 25, 'acacia_stairs[facing=west]').set(55, 17, 25, 'acacia_stairs[facing=east]')
    k.fill(42, 18, 25, 42, 19, 25, 'acacia_fence').set(42, 20, 25, 'lantern[hanging=false]')
    for x in (26, 36, 46, 56):
        k.set(x, 17, 20, 'bookshelf').set(x + 1, 17, 20, 'bookshelf').set(x, 17, 30, 'barrel[facing=north]').set(x + 1, 17, 30, 'bookshelf')
    for x in (24, 34, 44, 54, 62):
        k.set(x, 16, 21, GLOW).set(x, 16, 29, GLOW)
    # A balcony past the far door.
    k.fill(65, 16, 22, 68, 16, 28, WOOD).fill(65, 15, 23, 67, 15, 23, 'stripped_acacia_log[axis=x]').fill(65, 15, 27, 67, 15, 27, 'stripped_acacia_log[axis=x]').line((65, 11, 23), (67, 14, 23), 'stripped_acacia_log[axis=x]')
    k.line((65, 11, 27), (67, 14, 27), 'stripped_acacia_log[axis=x]').line((61, 10, 23), (65, 11, 23), 'stripped_acacia_log[axis=x]').line((61, 10, 27), (65, 11, 27), 'stripped_acacia_log[axis=x]')
    k.rail([(65, 22), (68, 22), (68, 28), (65, 28)], 17, 'acacia_fence')
    for z in (22, 28):
        k.set(68, 18, z, 'lantern[hanging=false]')
    # Under the roof: what nobody has unpacked.
    k.crates(33, 13, 26, 7).crates(51, 13, 24, 6).crates(38, 13, 31, 4)
    for x in (30, 48, 55):
        k.fill(x, 13, 18, x + 1, 13, 19, 'bookshelf')
    for x, z in ((36, 21), (45, 28), (53, 21), (30, 27), (57, 30), (33, 17), (50, 33)):
        k.set(x, 12, z, GLOW)
    for x, z in ((30, 17), (38, 33), (44, 22), (49, 17), (57, 33), (35, 24), (54, 29)):
        k.set(x, 6, z, GLOW)
    # Stairs and ladders of the lower house.
    k.flight(44, 1, 30, 'north', 6, 2, 'acacia_stairs').rail([(43, 25), (43, 29)], 7, 'acacia_fence').rail([(44, 30), (45, 30)], 7, 'acacia_fence')
    k.fill(42, 6, 24, 45, 6, 24, WOOD)
    k.air(42, 7, 20, 42, 12, 20).ladder(42, 20, 7, 12, 'east')
    k.air(58, 13, 28, 58, 16, 28).ladder(58, 28, 13, 16, 'west', back=POST)
    # The kitchen, the common room, the bunks and the drawing room.
    k.fill(28, 1, 15, 28, 1, 22, 'smooth_red_sandstone').fill(28, 1, 24, 28, 1, 27, 'barrel[facing=east]').set(28, 1, 17, 'smoker[facing=east,lit=true]').set(28, 1, 18, 'smoker[facing=east,lit=true]').set(28, 1, 20, 'crafting_table')
    k.fill(30, 1, 29, 32, 1, 29, 'smooth_red_sandstone').set(31, 1, 30, 'air')
    k.fill(33, 1, 18, 38, 1, 19, 'acacia_slab[type=top]').set(33, 1, 18, 'stripped_acacia_log[axis=y]').set(38, 1, 19, 'stripped_acacia_log[axis=y]').set(38, 1, 18, 'stripped_acacia_log[axis=y]').set(33, 1, 19, 'stripped_acacia_log[axis=y]')
    for x in range(33, 39, 2):
        k.set(x, 1, 17, 'acacia_stairs[facing=north]').set(x + 1, 1, 20, 'acacia_stairs[facing=south]')
    for x, z in ((32, 24), (37, 28), (36, 18), (43, 20), (50, 20), (56, 28), (50, 30)):
        hung(k, x, 4, z, 'lantern[hanging=true]')
    for x, z in ((31, 18), (37, 27), (43, 17), (50, 25), (56, 19), (56, 32)):
        hung(k, x, 10, z, 'lantern[hanging=true]')
    k.fill(59, 1, 21, 59, 3, 29, 'bookshelf').fill(52, 1, 22, 55, 1, 26, 'acacia_slab[type=top]').set(52, 1, 22, POST).set(55, 1, 22, POST).set(52, 1, 26, POST).set(55, 1, 26, POST)
    for z in (22, 24, 26):
        k.set(51, 1, z, 'acacia_stairs[facing=west]').set(56, 1, z, 'acacia_stairs[facing=east]')
    k.fill(48, 1, 15, 52, 2, 15, 'barrel[facing=south]').fill(48, 1, 34, 49, 1, 35, 'orange_wool').fill(50, 1, 35, 52, 1, 35, 'orange_wool')
    for x in (29, 32, 35, 38):
        for z in (15, 34):
            k.fill(x, 7, z, x, 7, z + 1, 'acacia_slab[type=top]').fill(x + 1, 7, z, x + 1, 7, z, 'barrel[facing=up]')
    k.fill(48, 7, 20, 50, 7, 23, 'smooth_sandstone').set(51, 7, 21, 'acacia_stairs[facing=east]').fill(59, 7, 22, 59, 9, 28, 'bookshelf').fill(55, 7, 33, 58, 7, 34, 'acacia_slab[type=top]').set(54, 7, 33, 'acacia_stairs[facing=west]')

    # Turned over about the length of the room, with everything in their colours. What hung now stands and what stood now hangs.
    doubled(k, T, 0, 21, about=CZ)
    k.air(43, 41, 14, 44, 42, 14)
    for x in (41, 46):
        k.air(x, 32, 24, x, 34, 25).air(x, 38, 24, x, 40, 25)
    for x in (29, 32, 35, 38):
        for z in (15, 34):
            k.fill(x, 35, 2 * CZ - z - 1, x, 35, 2 * CZ - z, 'white_wool')
    k.fill(30, 26, 24, 54, 26, 26, 'packed_ice_brick_slab[type=bottom]')
    k.fill(29, 26, 21, 55, 26, 22, 'light_blue_wool').fill(29, 26, 28, 55, 26, 29, 'light_blue_wool')
    # The rock their house hangs from.
    for x in range(70):
        for z in range(50):
            f = reach(x, 2 * CZ - z) + 0.04 * math.sin(x * 0.7) * math.cos(z * 0.6)
            if f < 1.02:
                n = math.sin(x * 0.31 + 1) * math.cos(z * 0.27)
                top = T + round(1 + 5.5 * (1 - min(1, f) ** 3) + 1.6 * n * (1 - f / 1.4))
                k.soft(x, T, z, 'cc:upper_rime').fill(x, T + 1, z, x, max(T + 1, top), z, 'packed_ice' if f > 0.9 else 'deepslate').set(x, max(T + 1, top), z, 'tuff' if n < 0.3 else SHALE)
                if f > 0.86 and (x * 11 + z * 17) % 9 == 0:
                    for j in range(1 + (x * 7 + z) % 4):
                        k.soft(x, T - 1 - j, z, 'packed_ice')
    # The join runs right round where the two meet.
    for x in range(PX - 9, PX + 10):
        for z in range(CZ - 9, CZ + 10):
            for y in (21, 22):
                if k.get(x, y, z) in (SHALE, 'cc:seam_gneiss') and x < RX0:
                    n = (x * 7 + z * 13 + y * 5) % 11
                    k.set(x, y, z, 'cc:pressure_jade_ore' if n == 0 else JOIN if n < 4 else SHALE)

    # Up through the lower crew's shaft in the pillar.
    for y in range(1, 27):
        k.disc(PX, y, CZ, 3.3, 'air')
    k.disc(PX, 0, CZ, 3.3, 'cut_red_sandstone').air(PX + 3, 17, CZ - 1, RX0, 19, CZ + 1).disc(PX, 16, CZ, 3.3, WOOD).fill(PX + 3, 16, CZ - 1, RX0, 16, CZ + 1, WOOD)
    k.spiral(PX, CZ, 1, 16, 'acacia_slab', POST, 2, turn=0.0)
    k.air(PX - 1, 1, CZ + 2, PX + 1, 3, 46).fill(PX - 1, 0, CZ + 2, PX + 1, 0, 42, ROCK)
    for z in range(CZ + 4, 42, 4):
        if not k.empty(PX - 2, 2, z) and not k.empty(PX + 2, 2, z):
            k.fill(PX - 1, 1, z, PX - 1, 3, z, 'air').fill(PX - 1, 4, z, PX + 1, 4, z, 'stripped_acacia_log[axis=x]').fill(PX - 2, 1, z, PX - 2, 4, z, POST).fill(PX + 2, 1, z, PX + 2, 4, z, POST).set(PX, 3, z, 'lantern[hanging=true]')
    for y in (6, 13, 22):
        k.set(PX - 3, y, CZ, 'ochre_froglight[axis=y]' if y < 20 else FROST)
    for x in (RX0, RX1):
        k.air(x, 17, 25, x, 18, 25).door(x, 17, 25, 'east' if x == RX0 else 'west', 'acacia_door', opened=x == RX0)
    # The ladders the lower crew set up to go and look.
    k.fill(59, 17, 22, 59, 26, 22, POST).air(58, 17, 22, 58, 30, 22).ladder(58, 22, 17, 30, 'west', back=POST)
    k.fill(41, 28, 30, 41, 30, 30, POST).ladder(42, 30, 28, 36, 'east', back=POST)
    k.air(45, 32, 21, 45, 38, 21).ladder(45, 21, 32, 37, 'west', back='pale_oak_planks')
    k.flight(43, 38, 18, 'north', 3, 2, 'spruce_stairs', under='spruce_planks').fill(43, 38, 15, 44, 40, 15, 'spruce_planks')
    for x, z in ((36, 24), (50, 24), (46, 30)):
        k.soft(x, 28, z, 'lantern[hanging=false]')
    k.rail([(39, 11), (39, 8), (48, 8), (48, 11)], 40, 'spruce_fence')

    # Things that will not hang are only here once.
    k.rug(29, 23, 40, 27, 1, 'orange', 'red').rug(43, 31, 44, 35, 1, 'orange').rug(48, 27, 58, 31, 1, 'red', 'orange').rug(43, 14, 44, 23, 7, 'orange')
    for x in (29, 32, 35, 38):
        k.air(x, 7, 15, x, 7, 16).air(x, 7, 34, x, 7, 35).bed(x, 7, 16, 'north', 'orange').bed(x, 7, 34, 'south', 'red')
    for x, thing in ((34, 'candle[candles=3,lit=true]'), (36, 'cake'), (37, 'flower_pot')):
        k.set(x, 2, 18, thing)
    for x in range(31, 54, 4):
        k.soft(x, 18, 24, 'candle[candles=2,lit=true]' if x % 8 == 7 else 'flower_pot').soft(x + 2, 18, 26, 'orange_carpet')
    k.set(49, 8, 21, 'candle[candles=3,lit=true]').set(49, 8, 22, 'red_carpet').set(31, 22, 31, 'campfire[lit=true]').set(31, 1, 31, 'campfire[lit=true]')
    # Nobody wiped their feet.
    for i, (x, z) in enumerate([(43, 30), (44, 29), (43, 27), (44, 26), (42, 25), (40, 24), (38, 25), (37, 24), (33, 25), (32, 24), (45, 24), (44, 23), (45, 22)]):
        k.soft(x, 32, z, 'red_carpet' if i % 3 else 'brown_carpet')
    for i, (x, z) in enumerate([(44, 22), (43, 21), (45, 24), (48, 25), (49, 24), (52, 25), (53, 24), (56, 26), (57, 25), (44, 25), (42, 24), (40, 25), (37, 24), (36, 25)]):
        k.soft(x, 38, z, 'red_carpet' if i % 3 else 'brown_carpet')
    for i, (x, z) in enumerate([(43, 13), (44, 12), (43, 10), (45, 9), (46, 10)]):
        k.soft(x, 40, z, 'red_carpet' if i % 2 else 'brown_carpet')
    # The garden of the lower crew. Theirs has firs.
    k.path([(43, 41), (43, 46), (46, 49)], 3, {'red_sandstone': 2, 'terracotta': 1})
    amber(k, 60, 1, 42, 8, 3.6)
    amber(k, 27, 1, 44, 6, 2.8)
    amber(k, 63, 1, 13, 7, 3.0)
    hanging_fir(k, 60, T - 1, 8, 14, 3.4)
    hanging_fir(k, 29, T - 1, 6, 11, 2.8)
    hanging_fir(k, 63, T - 1, 36, 13, 3.2)
    for x in list(range(30, 40, 2)) + list(range(49, 57, 2)):
        k.soft(x, 1, 45, 'acacia_fence').soft(x + 1, 1, 45, 'acacia_fence').soft(x, T - 1, 5, 'pale_oak_fence').soft(x + 1, T - 1, 5, 'pale_oak_fence')
    k.bench(51, 1, 40, 'south', 3, 'acacia_stairs').set(47, 1, 44, 'acacia_fence').set(47, 2, 44, 'barrel[facing=south]').set(40, T - 1, 6, 'pale_oak_fence').set(40, T - 2, 6, 'barrel[facing=north]')
    for x, z in ((37, 43), (52, 44)):
        k.lamp(x, 1, z, 4, 'acacia_fence', None, 'lantern', 'red_sandstone_wall')
        k.fill(x, T - 4, 2 * CZ - z, x, T - 1, 2 * CZ - z, 'pale_oak_fence').set(x, T - 5, 2 * CZ - z, 'soul_lantern[hanging=true]')

    k.loot(28, 1, 29, 'east', 'seamline_meeting_hall', 'barrel').loot(58, 7, 24, 'west', 'seamline_meeting_hall').loot(61, 17, 29, 'north', 'seamline_meeting_hall').loot(47, 40, 9, 'west', 'seamline_meeting_hall')
    k.stand(56, 17, 21, 180, 'parted')
    k.note(21, 17, 27, 'Door Sign', 'ROOM IS EMPTY. Signed by both crews on both doors, in the same hand, on the same day, an hour apart.',
           'We each left a lamp on in case. They each left a lamp on in case. There are two lamps on the table and they do not touch.', facing='west')
    k.note(39, 1, 22, 'Kitchen', 'We cook for nine. At six o\'clock somebody upstairs lays nine plates. We hear them being put down, from the wrong side.', facing='east')
    k.note(48, 7, 19, 'Minutes', 'First meeting. All present, twice. It was asked who of us is hanging. Each side dropped a spoon.',
           'One spoon fell down and one spoon fell up. They passed each other over the table. The meeting was put off.', facing='north')
    k.note(33, 7, 24, 'House Rule', 'No ball games in the bunk room. Theirs comes down on our ceiling and ours goes up on their floor.', facing='south')
    k.note(41, 40, 10, 'To The People Downstairs', 'Please wipe your feet before you walk on our ceiling.', 'On the back, in the same hand: To the people upstairs. The same.', facing='east')
    finish(k)


# 3. The Press Works

# What came out of it. One letter to a block, the way it hangs in the rack.
SHEET = {
    'bicycle': ('......HH.', '.SS...F..', '..FFFFF..', '.WWF.FWW.', 'W..WFW..W', 'W..W.W..W', '.WW...WW.'),
    'chair': ('A......', 'A......', 'A......', 'A......', 'AAAAAAA', 'A.....A', 'A.....A', 'A.....A'),
    'bed': ('AAAAAAA', 'APPPPPA', 'APPPPPA', 'AOOOOOA', 'ARRRRRA', 'ARRRRRA', 'ARRRRRA', 'ARRRRRA', 'ARRRRRA', 'AAAAAAA'),
    'tree': ('..GGGG...', '.GGGGGGG.', 'GGGGGGGGG', 'GGGLGGGGG', '.GGGTGLG.', '..GGTTG..', '....T....', '....T....', '....T....', '..TTTTT..'),
    'cart': ('........A', 'AAAAAAA.A', 'ABBBBBAAA', 'ABBBBBA..', 'AAAAAAA..', '..WWWW...', '..W..W...', '..WWWW...'),
    'suit': ('...HHH...', '..HVVVH..', '..HVVVH..', '...HHH...', 'OOOOXCCCC', 'O.OOXCC.C', 'O.OOXCC.C', 'G.OOXCC.G', '..OO.CC..', '..OO.CC..', '..OO.CC..', '..KK.KK..'),
}
SHEET_INK = {'H': 'smooth_stone', 'S': 'brown_terracotta', 'F': 'red_terracotta', 'W': 'black_concrete', 'A': 'stripped_acacia_log[axis=y]', 'P': 'white_wool', 'O': 'orange_terracotta', 'R': 'red_wool',
             'G': 'oak_leaves[persistent=true]', 'L': 'orange_terracotta', 'T': 'acacia_log[axis=y]', 'B': 'red_sandstone', 'V': 'lime_stained_glass', 'X': 'black_wool', 'C': 'light_blue_terracotta', 'K': 'brown_terracotta'}


def press_works(c):
    """A press for coins, as high as a tower, that was fed with a piece of either country. It stands still on one lump of jade."""
    k = Potter(c.build('seamline_press_works', (98, 62, 62), 'the first press. It pressed one piece of each country into one plate. One day the ram came down on a lump of jade that was not on the sheet. '
                       'It has been trying ever since'), grain=(3.0, 1.8))
    CX, CZ = 49, 30
    TOP = 19
    UX, UZ = math.cos(math.radians(35)), math.sin(math.radians(35))
    IRON = {'cc:pressed_shale': 4, 'deepslate_tiles': 1}

    def reach(x, z):
        a = math.atan2(z - CZ, x - CX)
        return math.hypot((x - CX) / 48.5, (z - CZ) / 30.5) + 0.045 * math.sin(a * 5 + 1) + 0.03 * math.sin(a * 11)

    for x in range(98):
        for z in range(62):
            f = reach(x, z)
            if f < 1:
                k.set(x, 0, z, LOAM if f < 0.93 or (x * 5 + z * 3) % 4 else ROCK)

    # The two sheds, before the machine comes down on them. Goods in has a roof. Goods out has the same roof on its head.
    for x0, x1, warm in ((2, 32, True), (66, 96, False)):
        wood, post, beam = ('acacia_planks', POST, 'stripped_acacia_log[axis=%s]') if warm else ('pale_oak_planks', 'stripped_pale_oak_log[axis=y]', 'stripped_pale_oak_log[axis=%s]')
        k.fill(x0, 0, 21, x1, 0, 39, 'cut_red_sandstone' if warm else 'snow_bricks')
        for x in range(x0 - 1, x1 + 2):
            for z in range(19, 42):
                d = abs(z - CZ)
                y = TOP - d if warm else 9 + d
                way = ('south' if z < CZ else 'north')
                if d == 0:
                    k.set(x, y, z, 'cinnabar_bricks' if warm else 'packed_ice_bricks').set(x, y + (1 if warm else -1), z, 'cinnabar_brick_slab[type=bottom]' if warm else 'packed_ice_brick_slab[type=top]')
                else:
                    k.set(x, y, z, ('cinnabar_brick_stairs[facing=%s]' if warm else 'packed_ice_brick_stairs[facing=%s,half=top]') % way)
                    if d < 11 or not warm:
                        k.set(x, y + (-1 if warm else 1), z, wood)
        for i, x in enumerate(range(x0, x1 + 1, 10)):
            for z in (21, 39):
                k.fill(x, 0, z, x, 9 if warm else 18, z, post).set(x, 1, z, TRIM if warm else 'polished_calcite')
            if warm:
                k.fill(x, 9, 21, x, 9, 39, beam % 'z').fill(x, 10, CZ, x, 17, CZ, post)
                for d in range(1, 7):
                    k.set(x, 10 + d, CZ + 8 - d, 'acacia_fence').set(x, 10 + d, CZ - 8 + d, 'acacia_fence')
            else:
                k.fill(x, 0, CZ, x, 8, CZ, post)
                for d in range(1, 9):
                    k.set(x, 9 + d + 2, CZ + d, beam % 'z').set(x, 9 + d + 2, CZ - d, beam % 'z')
        for z in (21, 39):
            k.fill(x0, 9 if warm else 18, z, x1, 9 if warm else 18, z, beam % 'x')
        if not warm:
            k.fill(x0, 8, CZ, x1, 8, CZ, beam % 'x')
    # Goods in: half walls, boards, the gable with its word.
    for z in (21, 39):
        for x in range(3, 32):
            if x % 10 == 2:
                continue
            bay = (x - 2) // 10
            if bay == 1 and z == 39 and x in (15, 16, 17, 18):
                continue
            k.fill(x, 1, z, x, 2, z, 'cut_red_sandstone').set(x, 3, z, 'smooth_red_sandstone_slab[type=bottom]')
            if bay != 1:
                k.fill(x, 3, z, x, 8, z, 'acacia_planks')
                if x % 10 in (5, 6, 8, 9):
                    k.fill(x, 4, z, x, 6, z, 'orange_stained_glass_pane')
    for x in (2, 32):
        for z in range(21, 40):
            top = TOP - abs(z - CZ) - 2
            if x == 2 and (abs(z - CZ) > 5):
                k.fill(x, 1, z, x, 8, z, 'cut_red_sandstone' if abs(z - CZ) > 8 or abs(z - CZ) == 6 else 'acacia_planks')
            k.fill(x, 10, z, x, max(10, top), z, 'acacia_planks')
        for z in (24, 36):
            k.fill(x, 9, z, x, TOP - 8, z, POST)
    lit, wide = pixels('IN')
    for i, j in lit:
        k.set(1, 16 - j, CZ - 3 + i, GLOW)
        k.set(2, 16 - j, CZ - 3 + i, 'acacia_planks')
    # Goods out, the end that people see: the word stands the way the other crew reads it.
    k.fill(96, 9, CZ - 6, 97, 9, CZ + 6, 'stripped_pale_oak_log[axis=z]')
    lit, wide = pixels('OUT')
    k.fill(97, 11, CZ - 7, 97, 17, CZ + 7, 'packed_ice')
    k.fill(96, 10, CZ - 1, 96, 17, CZ + 1, 'pale_oak_planks').fill(96, 18, CZ - 9, 96, 18, CZ + 9, 'stripped_pale_oak_log[axis=z]')
    for i, j in lit:
        k.set(97, 12 + j, CZ - 5 + i, FROST)

    # The bed plate and the bed.
    for y, a, b, cut, block in ((0, 16, 21, 4, 'polished_deepslate'), (1, 15, 20, 4, 'deepslate_tiles'), (2, 13, 10, 2, 'cut_red_sandstone'), (3, 12, 10, 2, 'smooth_stone')):
        for dx in range(-a, a + 1):
            for dz in range(-b, b + 1):
                if a - abs(dx) + b - abs(dz) >= cut:
                    k.set(CX + dx, y, CZ + dz, block)
    for z in (CZ - 10, CZ + 10):
        k.fill(CX - 3, 4, z, CX + 3, 5, z, 'smooth_stone')
    # Tables with rollers, from one end to the other.
    for x0, x1, warm in ((5, 36, True), (62, 80, False)):
        for x in range(x0, x1 + 1):
            for z in (27, 33):
                k.set(x, 3, z, 'smooth_stone')
                if (x - x0) % 5 == 0:
                    k.fill(x, 1, z, x, 2, z, SHALE)
            for z in range(28, 33):
                k.set(x, 3, z, 'polished_basalt[axis=z]' if x % 2 else 'smooth_stone_slab[type=bottom]')
            if (x - x0) % 5 == 0:
                k.fill(x, 2, 28, x, 2, 32, 'polished_deepslate')

    # The sample: a piece of the lower country with everything on it.
    def ragged(dx, dz, n=0):
        return (abs(dx) / 12.6) ** 4 + (abs(dz) / 9.6) ** 4 + 0.22 * math.sin(dx * 1.7 + n) * math.cos(dz * 1.3 + n) < 1

    for dx in range(-13, 14):
        for dz in range(-10, 11):
            if ragged(dx, dz):
                k.set(CX + dx, 4, CZ + dz, 'terracotta').set(CX + dx, 5, CZ + dz, 'red_sandstone' if abs(dz - 2.2 * math.sin(dx * 0.42)) < 0.8 else LOAM)
    for dx, dz, way in ((-8, -6, 'x'), (-9, 6, 'z'), (8, -6, 'z'), (7, 6, 'x'), (-1, 8, 'x'), (1, -8, 'x')):
        x, z = CX + dx, CZ + dz
        k.fill(x - 1, 6, z - 1, x + 1, 7, z + 1, 'smooth_sandstone').set(x, 6, z + (1 if dz < 0 else -1), 'brown_terracotta').set(x, 7, z, GLOW)
        for s in (-1, 1):
            if way == 'x':
                k.fill(x - 1, 8, z + s, x + 1, 8, z + s, 'cinnabar_brick_stairs[facing=%s]' % ('north' if s > 0 else 'south'))
            else:
                k.fill(x + s, 8, z - 1, x + s, 8, z + 1, 'cinnabar_brick_stairs[facing=%s]' % ('west' if s > 0 else 'east'))
        k.fill(x - (way == 'x'), 8, z - (way == 'z'), x + (way == 'x'), 8, z + (way == 'z'), 'cinnabar_bricks').fill(x - (way == 'x'), 9, z - (way == 'z'), x + (way == 'x'), 9, z + (way == 'z'), 'cinnabar_brick_slab[type=bottom]')
    for dx, dz in ((-5, -3), (-11, 1), (-4, 6), (5, 5), (10, 2), (5, -7), (-11, -3), (11, -2), (4, 8), (-6, 1)):
        x, z = CX + dx, CZ + dz
        if k.empty(x, 6, z) and not k.empty(x, 5, z):
            k.fill(x, 6, z, x, 7, z, 'acacia_log[axis=y]').soft(x, 8, z, 'oak_leaves[persistent=true]')
            for ex, ez in DIRS.values():
                k.soft(x + ex, 7, z + ez, 'oak_leaves[persistent=true]')
    # And a piece of the upper one, held to it face to face.
    doubled(k, 19, 4, 9, keep=lambda x, y, z: abs(x - CX) <= 13 and abs(z - CZ) <= 10)
    for dx in range(-13, 14):
        for dz in range(-10, 11):
            if ragged(dx, dz) and not ragged(dx * 1.12, dz * 1.12) and (dx * 7 + dz * 11) % 3 == 0:
                k.soft(CX + dx, 13, CZ + dz, 'packed_ice')
                if (dx + dz) % 4 == 0:
                    k.soft(CX + dx, 12, CZ + dz, 'blue_ice')
    # What they did not reckon with.
    rnd = random.Random(104)
    for y in range(4, 16):
        r = 5.6 * math.sqrt(max(0.0, 1 - ((y - 9.5) / 6.8) ** 2))
        for dx in range(-7, 8):
            for dz in range(-7, 8):
                a = math.atan2(dz, dx)
                e = r + 0.7 * math.sin(a * 3 + y * 0.5) + 0.4 * math.sin(a * 7 + 1)
                d = math.hypot(dx, dz)
                if d <= e:
                    n = rnd.random()
                    k.set(CX + dx, y, CZ + dz, JOIN if n < 0.6 else 'dark_prismarine' if n < 0.8 else 'lime_stained_glass' if d > e - 1.2 and n < 0.97 else 'cc:pressure_jade_ore')

    # The jaw, the ram and its shoes.
    for y, a, b, cut, block in ((16, 13, 10, 3, 'smooth_stone'), (17, 12, 9, 3, 'polished_deepslate'), (18, 9, 8, 2, IRON), (26, 9, 8, 2, 'smooth_stone'), (27, 7, 6, 2, 'polished_deepslate'), (28, 5, 5, 2, 'smooth_stone')):
        for dx in range(-a, a + 1):
            for dz in range(-b, b + 1):
                if a - abs(dx) + b - abs(dz) >= cut:
                    k.set(CX + dx, y, CZ + dz, block)
    for y in range(19, 26):
        for dx in range(-8, 9):
            for dz in range(-7, 8):
                if 15 - abs(dx) - abs(dz) >= 1:
                    face = abs(dx) == 8 or abs(dz) == 7
                    k.set(CX + dx, y, CZ + dz, 'smooth_stone' if face and (abs(dx) in (4, 8) and abs(dz) == 7 or abs(dz) in (3, 7) and abs(dx) == 8 or y == 22) else IRON)
    for s in (-1, 1):
        k.fill(CX - 2, 19, CZ + s * 8, CX + 2, 25, CZ + s * 11, 'polished_deepslate').fill(CX - 2, 21, CZ + s * 8, CX + 2, 21, CZ + s * 11, 'waxed_cut_copper').fill(CX - 2, 24, CZ + s * 8, CX + 2, 24, CZ + s * 11, 'waxed_cut_copper')
    # Two columns, a foot each, the crosshead over them like a yoke.
    for s in (-1, 1):
        z0 = CZ + s * 15
        for y in range(2, 32):
            a, b = (7, 5) if y < 4 else (6, 4) if y < 6 or y == 30 else (5, 3)
            for dx in range(-a, a + 1):
                for dz in range(-b, b + 1):
                    edge = abs(dx) == a or abs(dz) == b
                    corner = abs(dx) >= a - 1 and abs(dz) >= b - 1
                    if a - abs(dx) + b - abs(dz) < (2 if y in (2, 3) else 0):
                        continue
                    if edge and not corner and y > 6 and y < 29 and y % 8 != 6 and abs(dx) not in (2,) and abs(dz) != 0:
                        continue
                    block = 'smooth_stone' if corner or y % 8 == 6 and edge else 'cut_red_sandstone' if y < 6 else IRON
                    k.set(CX + dx, y, z0 + dz, block)
            for dx in range(-1, 2):
                k.set(CX + dx, y, z0 - s * 4, 'polished_basalt[axis=y]') if 5 < y < 30 else None
        for j in range(4):
            k.fill(CX - 4, 27 + j, z0 - s * (4 + j), CX + 4, 27 + j, z0 - s * 4, IRON)
    for z in range(CZ - 21, CZ + 22):
        d = abs(z - CZ)
        top = 40 - (round(((d - 10) / 11) ** 2 * 6) if d > 10 else 0)
        low = 31 + (round(((d - 18) / 3) * 2) if d > 18 else 0)
        for dx in range(-5, 6):
            for y in range(low, top + 1):
                rim = y in (low, top) or d == 21
                if abs(dx) == 5 and not rim:
                    continue
                k.set(CX + dx, y, z, 'smooth_stone' if rim and abs(dx) >= 4 else IRON)
    word, wide = pixels('ONE WORLD')
    for z in range(CZ - 18, CZ + 19):
        for y in range(32, 39):
            for x in (CX - 4, CX + 4):
                if not k.empty(x, y, z):
                    k.set(x, y, z, 'red_terracotta' if x < CX else 'blue_ice')
    for i, j in word | {(i + n, j) for i in (0, 20) for n in (0, 2) for j in (0, 4)}:
        k.set(CX - 4, 37 - j, CZ - 17 + i, GLOW)
        k.set(CX + 4, 33 + j, CZ - 17 + i, FROST)
    # The screw and its thread, the nut it turns in.
    for y in range(27, 53):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                d = math.hypot(dx, dz)
                t = (y / 4 - math.atan2(dz, dx) / TAU) % 1
                if d <= (3.5 if t < 0.5 else 2.7):
                    k.set(CX + dx, y, CZ + dz, 'light_gray_concrete' if d > 2.7 else 'smooth_stone')
    for y in range(38, 42):
        k.disc(CX, y, CZ, 7.4 if y < 41 else 5.6, IRON if y not in (40, 41) else 'smooth_stone', inner=3.6)
    # The bar.
    for dx in range(-31, 32):
        for dz in range(-24, 25):
            t, s = dx * UX + dz * UZ, -dx * UZ + dz * UX
            if abs(t) <= 31 and abs(s) <= 2.7:
                k.set(CX + dx, 48, CZ + dz, 'smooth_stone' if abs(s) > 1.8 else 'polished_andesite')
                deep = 1 + round(3 * (1 - abs(t) / 34))
                if abs(s) <= 1.5:
                    k.fill(CX + dx, 48 - deep, CZ + dz, CX + dx, 47, CZ + dz, IRON)
                elif round(abs(t)) % 5 == 0:
                    k.set(CX + dx, 47, CZ + dz, SHALE)
    k.disc(CX, 48, CZ, 7.0, 'smooth_stone', inner=3.6).disc(CX, 47, CZ, 6.0, SHALE, inner=3.6)
    for dx in range(-31, 32):
        for dz in range(-24, 25):
            t, s = dx * UX + dz * UZ, -dx * UZ + dz * UX
            d = math.hypot(dx, dz)
            if not k.empty(CX + dx, 48, CZ + dz) and (d < 7.1 and d > 6.1 and abs(s) > 1.8 or d >= 7 and 1.8 < abs(s) <= 2.7 and abs(t) < 27):
                k.set(CX + dx, 49, CZ + dz, 'polished_deepslate_wall' if round(t) % 6 == 0 else 'iron_bars')
    for y, r, block in ((44, 4.3, 'smooth_stone'), (45, 4.3, IRON), (46, 4.3, 'smooth_stone'), (49, 3.8, 'polished_deepslate'), (50, 3.8, 'waxed_cut_copper'), (51, 3.8, 'polished_deepslate'), (52, 3.0, 'smooth_stone'), (53, 2.2, SHALE), (54, 1.3, JOIN)):
        k.disc(CX, y, CZ, r, block)
    # A weight from either crew.
    for sign, warm in ((-1, True), (1, False)):
        bx, by, bz = CX + sign * 31 * UX, 51, CZ + sign * 31 * UZ
        skin = {'terracotta': 5, 'orange_terracotta': 1} if warm else {'packed_ice': 5, 'packed_ice_bricks': 1}
        hoop = 'cut_red_sandstone' if warm else 'snow_block'
        for x, y, z in cells((round(bx) - 8, by - 8, round(bz) - 8, round(bx) + 8, by + 8, round(bz) + 8), lambda x, y, z: math.dist((x, y, z), (bx, by, bz)) <= 7.2):
            d = math.dist((x, y, z), (bx, by, bz))
            if d > 5.9 or y <= 48:
                k.set(x, y, z, hoop if y in (47, 55) or abs(-(x - bx) * UZ + (z - bz) * UX) < 0.8 and d > 6.2 else skin)
            else:
                k.set(x, y, z, 'air')
        k.disc(round(bx), 48, round(bz), 5.6, 'acacia_planks' if warm else 'snow_bricks')
        for x in range(round(bx) - 8, round(bx) + 9):
            for z in range(round(bz) - 8, round(bz) + 9):
                t, s = (x - bx) * UX * -sign + (z - bz) * UZ * -sign, -(x - bx) * UZ + (z - bz) * UX
                if t > 3 and abs(s) <= 1.5:
                    k.air(x, 49, z, x, 51, z)
                    k.soft(x, 48, z, 'smooth_stone')
                if abs(t) < 2.2 and 5 < abs(s) < 8:
                    for y in (50, 51, 52):
                        if not k.empty(x, y, z):
                            k.set(x, y, z, 'orange_stained_glass' if warm else 'light_blue_stained_glass')
        # A chain from it to a winch in the yard.
        wx, wz = CX + sign * 38, CZ + sign * 24
        big_chain(k, (bx, 44, bz), (wx - sign * 2, 5, wz - sign), 'polished_deepslate', 4)
        k.fill(wx - 3, 0, wz - 2, wx + 3, 0, wz + 2, 'smooth_stone').fill(wx - 3, 1, wz - 2, wx - 3, 4, wz + 2, SHALE).fill(wx + 3, 1, wz - 2, wx + 3, 4, wz + 2, SHALE)
        for x in range(wx - 2, wx + 3):
            for dy in range(-2, 3):
                for dz in range(-2, 3):
                    if math.hypot(dy, dz) < 2.4:
                        k.set(x, 3 + dy, wz + dz, 'polished_deepslate' if x % 2 else 'smooth_stone')
        k.wheel(wx + 4, 4, wz, 3, 'x', 'stripped_acacia_log[axis=y]' if warm else 'stripped_pale_oak_log[axis=y]', 'acacia_fence' if warm else 'pale_oak_fence', 'smooth_stone')

    # The stair on the south side, five flights in two lanes.
    for x in (CX - 7, CX + 6):
        for z in (49, 53):
            k.fill(x, 1, z, x, 43, z, 'polished_deepslate')
    for i, y in enumerate((8, 16, 24, 32, 40)):
        x0 = CX + 4 if i % 2 == 0 else CX - 7
        k.fill(x0, y, 49, x0 + 2, y, 53, 'smooth_stone')
        k.fill(CX - 7, y, 53, CX + 6, y, 53, 'polished_deepslate').fill(CX - 7, y, 49, CX - 7, y, 53, 'polished_deepslate').fill(CX + 6, y, 49, CX + 6, y, 53, 'polished_deepslate')
        if i < 4:
            k.line((CX - 6, y + 1, 54), (CX + 5, y + 7, 54), 'iron_bars') if i % 2 else k.line((CX + 5, y + 1, 54), (CX - 6, y + 7, 54), 'iron_bars')
    for i in range(5):
        y = 1 + 8 * i
        if i % 2 == 0:
            k.flight(CX - 4, y, 49, 'east', 8, 2, 'polished_andesite_stairs')
            k.rail([(CX - 4, 51), (CX + 3, 51)], y + 8, 'iron_bars') if i == 4 else None
        else:
            k.flight(CX + 3, y, 53, 'west', 8, 2, 'polished_andesite_stairs')
    # The gangway over the shoulder, the last stair up to the bar.
    k.fill(CX + 3, 40, 42, CX + 5, 40, 48, 'smooth_stone').air(CX + 3, 41, 41, CX + 5, 43, 48)
    k.rail([(CX + 6, 53), (CX + 6, 42)], 41, 'iron_bars').rail([(CX + 2, 43), (CX + 2, 48)], 41, 'iron_bars').rail([(CX + 4, 53), (CX + 6, 53)], 41, 'iron_bars')
    for x in (CX + 2, CX + 6):
        for z in range(42, 49):
            k.soft(x, 40, z, 'polished_deepslate')
    k.flight(CX - 2, 41, CZ + 14, 'north', 8, 2, 'polished_andesite_stairs')
    k.air(CX - 2, 49, CZ + 6, CX - 1, 49, CZ + 7)
    for z in range(CZ - 12, CZ + 13):
        for dx in (-5, 5):
            if k.get(CX + dx, 40, z) and k.empty(CX + dx, 41, z) and not (dx == 5 and z > 40):
                k.set(CX + dx, 41, z, 'iron_bars')

    # The control cabin over the tool store.
    k.fill(56, 0, 41, 66, 0, 52, 'cut_red_sandstone').fill(56, 1, 41, 66, 8, 52, 'cut_red_sandstone').air(57, 1, 42, 65, 7, 51)
    for x in (56, 61, 66):
        for z in (41, 52):
            k.fill(x, 1, z, x, 13, z, POST).set(x, 1, z, TRIM)
    k.fill(56, 8, 41, 66, 8, 52, 'acacia_planks').fill(56, 9, 41, 66, 13, 52, 'acacia_planks').air(57, 9, 42, 65, 13, 51)
    for x in (56, 61, 66):
        for z in (41, 52):
            k.fill(x, 9, z, x, 13, z, POST)
    for x in range(57, 66):
        if x != 61:
            k.fill(x, 10, 41, x, 12, 41, 'glass_pane').fill(x, 10, 52, x, 12, 52, 'glass_pane')
            if x % 5 in (3, 4):
                k.fill(x, 3, 52, x, 5, 52, 'glass_pane')
    for z in range(43, 51):
        if z % 4 != 2:
            k.fill(66, 10, z, 66, 12, z, 'glass_pane')
    k.fill(55, 14, 40, 67, 14, 53, 'cinnabar_brick_slab[type=bottom]').fill(56, 14, 41, 66, 14, 52, 'cinnabar_bricks').fill(57, 15, 42, 65, 15, 51, 'cinnabar_brick_slab[type=bottom]')
    k.air(56, 9, 50, 56, 11, 51).air(66, 1, 46, 66, 3, 47).door(66, 1, 46, 'west', 'acacia_door', double=False).air(66, 1, 47, 66, 3, 47).fill(66, 3, 46, 66, 3, 47, TRIM)
    k.set(66, 1, 47, 'acacia_planks').set(66, 2, 47, 'acacia_planks')
    k.fill(64, 16, 50, 64, 19, 50, 'blackstone_wall').set(64, 15, 50, 'cinnabar_bricks')
    k.fill(58, 9, 42, 64, 9, 42, 'deepslate_tile_stairs[facing=north]').set(60, 9, 42, 'polished_deepslate').set(60, 10, 42, 'lever[face=floor,facing=south,powered=true]')
    k.set(63, 9, 42, 'redstone_lamp[lit=true]').set(57, 9, 42, 'barrel[facing=south]').set(57, 10, 42, 'polished_andesite')
    k.chair(61, 9, 46, 'north', 'acacia_stairs').table(63, 9, 49, 2, 2, 'acacia', ('candle[candles=3,lit=true]', 'flower_pot'))
    k.stove(65, 9, 44, 'west', 5).shelves(57, 9, 47, 'east', 2, 3)
    for x, z in ((59, 47), (64, 47)):
        hung(k, x, 12, z, 'lantern[hanging=true]')
    for x, z in ((59, 45), (63, 49)):
        hung(k, x, 6, z, 'lantern[hanging=true]')
    for y in (1, 2, 3):
        k.fill(57, y, 42, 57 + 7 - y, y, 42 + (3 - y), 'polished_basalt[axis=x]')
    k.crates(58, 1, 50, 5).shelves(62, 1, 51, 'north', 3, 3)

    # The racks: what was on the sheet, a finger thick, hung up by its edges.
    for name, x0, z in (('chair', 68, 21), ('bed', 78, 21), ('tree', 87, 21), ('bicycle', 67, 39), ('cart', 77, 39), ('suit', 87, 39)):
        rows = SHEET[name]
        y0 = 3 + len(rows)
        for j, row in enumerate(rows):
            for i, letter in enumerate(row):
                if letter != '.':
                    k.set(x0 + i, y0 - j, z, SHEET_INK[letter])
        n = len(rows[0])
        top = [min((j for j, row in enumerate(rows) if row[i] != '.'), default=None) for i in range(n)]
        for i in sorted({min(i for i in range(n) if top[i] is not None), max(i for i in range(n) if top[i] is not None)}):
            k.fill(x0 + i, y0 - top[i] + 1, z, x0 + i, 17, z, CHAIN)
        x1 = x0 - (x0 - 66) % 10
        k.fill(x1 + 1, 1, z, x1 + 9, 1, z, 'snow_brick_slab[type=bottom]')
        k.fill(x1 + 1, 2, z, x1 + 1, 2, z, 'air')
    # Plates that nobody came for: some of below, some of above, ten to a stack.
    for x0, high in ((82, 6), (89, 4)):
        for y in range(1, high + 1):
            k.fill(x0, y, 28, x0 + 4, y, 32, 'red_terracotta' if y % 2 else 'light_blue_terracotta')
        k.fill(x0 + 1, high + 1, 29, x0 + 3, high + 1, 31, 'smooth_red_sandstone_slab[type=bottom]')
    k.fill(63, 4, 29, 67, 4, 31, 'light_blue_carpet').fill(64, 4, 30, 66, 4, 30, 'red_carpet')
    # What is still waiting for its turn.
    k.chair(9, 4, 30, 'west', 'acacia_stairs')
    k.set(13, 4, 30, 'barrel[facing=up]').fill(13, 5, 30, 13, 6, 30, 'acacia_log[axis=y]').set(13, 7, 30, 'oak_leaves[persistent=true]')
    for dx, dz in DIRS.values():
        k.set(13 + dx, 6, 30 + dz, 'oak_leaves[persistent=true]')
    k.bed(17, 4, 30, 'west', 'orange').crates(21, 4, 30, 4, spread=1)
    k.stand(34, 4, 30, 90, 'parted')
    k.crates(5, 1, 24, 8).crates(28, 1, 36, 7).crates(12, 1, 23, 5).set(26, 1, 23, 'anvil[facing=west]').shelves(6, 1, 38, 'north', 6, 3)
    for x in (7, 17, 27):
        for z in (24, 36):
            hung(k, x, 7, z, 'lantern[hanging=true]', most=16)
    for x in (71, 81, 91):
        for z in (25, 35):
            hung(k, x, 7, z, 'soul_lantern[hanging=true]', most=16)
    # Up to the sample, from either side.
    k.flight(CX - 17, 1, CZ + 6, 'east', 5, 2, 'red_sandstone_stairs', under='cut_red_sandstone').flight(CX + 17, 1, CZ - 6, 'west', 5, 2, 'red_sandstone_stairs', under='cut_red_sandstone')

    # Cracks in the ground, all from the one point.
    for i in range(11):
        a = TAU * i / 11 + 0.2
        r, x, z = 17, CX + 17 * math.cos(a), CZ + 21 * math.sin(a)
        n = 0
        while r < 46 and reach(x, z) < 0.95:
            if k.get(round(x), 0, round(z)) and k.empty(round(x), 1, round(z)):
                k.set(round(x), 0, round(z), JOIN if n % 5 == 2 else SHALE)
                if r < 24:
                    k.set(round(x) + 1, 0, round(z), SHALE) if k.get(round(x) + 1, 0, round(z)) else None
            a += rnd.uniform(-0.35, 0.35)
            a += (TAU * i / 11 + 0.2 - a) * 0.15
            x, z, r, n = x + math.cos(a) * 0.9, z + math.sin(a) * 0.9, r + 0.75, n + 1
    # One of them went up the north column.
    y, dx = 4, -3
    while y < 30:
        for z in range(CZ - 19, CZ - 10):
            if not k.empty(CX + dx, y, z):
                k.set(CX + dx, y, z, JOIN if y % 2 else 'dark_prismarine')
                break
        for z in range(CZ - 11, CZ - 20, -1):
            if not k.empty(CX + dx, y, z):
                k.set(CX + dx, y, z, JOIN if y % 3 else 'dark_prismarine')
                break
        y += 1
        dx = max(-4, min(4, dx + rnd.choice((0, 0, 1, -1, 1))))

    # Beds in the one weight. In the other one the same beds, on the ceiling.
    bx, bz = round(CX - 31 * UX), round(CZ - 31 * UZ)
    for x, z, way in ((bx - 3, bz - 1, 'west'), (bx - 3, bz + 1, 'west'), (bx + 1, bz - 3, 'north')):
        k.bed(x, 49, z, way, 'orange')
    k.set(bx - 1, 49, bz - 4, 'barrel[facing=up]').set(bx + 3, 49, bz - 2, 'acacia_stairs[facing=east]')
    hung(k, bx, 54, bz, 'lantern[hanging=true]')
    k.loot(bx + 2, 49, bz - 3, 'south', 'seamline_press_works', 'barrel')
    k.note(bx - 2, 49, bz + 3, 'Night Shift', 'We put the beds in the weight so that the night crew could rest while it worked. It swung ten times an hour.', 'Nobody slept. Nobody was late either.', facing='north')
    bx, bz = round(CX + 31 * UX), round(CZ + 31 * UZ)
    k.disc(bx, 55, bz, 4.6, 'pale_oak_planks')
    for x, z in ((bx + 1, bz - 2), (bx + 1, bz), (bx - 3, bz + 2)):
        k.set(x + 2, 54, z, 'white_wool').fill(x, 54, z, x + 1, 54, z, 'light_blue_wool')
    k.set(bx - 1, 54, bz - 3, 'barrel[facing=down]').set(bx - 3, 54, bz - 1, 'pale_oak_stairs[facing=west,half=top]').set(bx - 1, 54, bz, 'soul_lantern[hanging=true]')
    k.set(bx, 49, bz, 'soul_lantern[hanging=false]')
    k.loot(bx + 3, 49, bz + 2, 'west', 'seamline_press_works')
    k.note(bx - 1, 49, bz + 4, 'Weight Two', 'This one is theirs. It weighs what ours weighs. We checked and so did they.', 'Their beds are on the ceiling. We left the barrel where it was. It is their floor.', facing='north')

    k.loot(59, 1, 46, 'south', 'seamline_press_works', 'barrel')
    k.note(63, 10, 42, 'Press Log', 'Plates, ten to the hour, each a finger thick and flat as a table. Then the ram came down on a lump of jade that was not on the sheet.',
           'It went flat to here and no further. It is still going. We took turns holding the lever in case it was waiting to be told.', facing='south')
    k.note(CX - 12, 6, CZ + 5, 'Sample One', 'One piece of the lower country with the houses left on. One piece of the upper country, the same. Press until they hold.', 'They hold.', facing='west')
    k.note(86, 1, 37, 'The Sheet', 'Today: 1 bicycle. 1 chair. 1 bed, made. 1 tree. 1 cart. 1 suit, empty.', 'The suit was not empty. We asked him and he said he was fine. He said it from under the door.', facing='north')
    # The yard.
    amber(k, 14, 1, 52, 8, 3.6)
    amber(k, 86, 1, 8, 7, 3.0)
    amber(k, 38, 1, 5, 6, 2.6)
    for x, z in ((3, 18), (3, 42), (95, 18), (95, 42), (40, 55), (60, 6)):
        if k.get(x, 0, z):
            k.lamp(x, 1, z, 4, 'acacia_fence', None, 'lantern', 'red_sandstone_wall')
    k.crates(34, 1, 48, 7).crates(70, 1, 12, 6)
    finish(k)


# 4. The Shear Camp

def shear_camp(c):
    """A mess tent that the line went through. Its halves have walked twenty six paces apart. The crew sewed the ground together with one needle and a great deal of thread."""
    k = Potter(c.build('seamline_shear_camp', (100, 52, 68), 'one camp on both sides of the line. The line is where the two countries slide along each other. They tried to sew it up. '
                       'The needle still stands in the last hole'), grain=(3.2, 1.6))
    L, NX = 33, 87
    PACES = 26
    WARM = dict(side=-1, high=5, cx=31, top=LOAM, skin=('terracotta', 'orange_terracotta', 'terracotta', 'red_terracotta', 'white_terracotta', 'orange_terracotta'), cloth='orange_wool', wood='acacia',
                post=POST, brick='bricks', fire='campfire[lit=true]', light='lantern', glow=GLOW, stair='acacia_stairs')
    COLD = dict(side=1, high=7, cx=31 + PACES, top={'cc:upper_rime': 3, 'snow_block': 2}, skin=('packed_ice', 'blue_ice', 'packed_ice', 'light_blue_terracotta', 'cc:upper_rime', 'blue_ice'), cloth='light_blue_wool',
                wood='pale_oak', post='stripped_pale_oak_log[axis=y]', brick='snow_bricks', fire='soul_campfire[lit=true]', light='soul_lantern', glow=FROST, stair='pale_oak_stairs')
    R, HALF = 14.4, 5

    def stadium(dx, q):
        return math.hypot(max(abs(dx) - HALF, 0), q)

    def outline(x, z):
        a = math.atan2(z - L, x - 49.5)
        return (abs(x - 49.5) / 50) ** 2.6 + (abs(z - L) / 34) ** 2.6 + 0.07 * math.sin(a * 6 + 1) + 0.05 * math.sin(a * 13)

    def gap(x, side):
        w = 3.5 + 0.8 * math.sin(x * 0.53 + side) + 0.5 * math.sin(x * 1.37 + 2 * side)
        for p in (WARM, COLD):
            if p['side'] == side and abs(x - p['cx']) < 21:
                w = min(w, 3.4)
        return w

    # The ground on both sides was pushed up. Between them lies the line.
    for x in range(100):
        for z in range(68):
            f = outline(x, z)
            if f >= 1:
                continue
            p = WARM if z < L else COLD
            q = abs(z - L)
            if q <= gap(x, p['side']) or math.hypot(x - NX, z - L) < 8.6 + 0.6 * math.sin(math.atan2(z - L, x - NX) * 5):
                seam = abs(z - L - 1.1 * math.sin(x * 0.31)) < 0.8
                k.set(x, 0, z, JOIN if seam and (x * 7) % 5 else 'cc:pressure_jade_ore' if seam and x % 3 == 0 else {SHALE: 3, 'cc:seam_gneiss': 2})
                continue
            h = p['high'] if f < 0.42 or stadium(x - p['cx'], q - 4) < R + 1.5 else p['high'] * (1 - ((f - 0.42) / 0.58) ** 1.15)
            h = max(0, round(h + (0.6 * math.sin(x * 0.37 + z * 0.29) + 0.5 * math.sin(x * 0.9 + z * 0.7) * math.cos(z * 0.83 - x * 0.45)) * min(1, max(0, f - 0.42) * 6)))
            near = q < gap(x, p['side']) + 1.8
            for y in range(h + 1):
                n = (y + (0 if p is WARM else 3) + round(0.8 * math.sin(x * 0.13))) % len(p['skin'])
                k.set(x, y, z, p['top'] if y == h and f < 0.9 or y == h and (x + z) % 3 else LOAM if y == h else {SHALE: 1, 'cc:seam_gneiss': 3} if near and y < 2 else p['skin'][n])

    def ground_at(x, z):
        return next((y for y in range(12, -1, -1) if not k.empty(x, y, z) and 'leaves' not in k.get(x, y, z)), 0)

    # The two halves of the tent.
    for p in (WARM, COLD):
        cx, s, y0 = p['cx'], p['side'], p['high']
        z0 = L + s * 4
        plank = p['wood'] + '_planks'

        def roof(d):
            return y0 + 6 + 15 * max(0.0, 1 - d / 14) ** 1.45

        for dx in range(-20, 21):
            for q in range(0, 16):
                d = stadium(dx, q)
                if d > R:
                    continue
                x, z = cx + dx, z0 + s * q
                a = math.degrees(math.atan2(abs(dx) - HALF, max(q, 0.01))) if abs(dx) > HALF else 0
                i = round(dx / 3.4) if abs(dx) <= HALF else (2 + int(a / 16)) * (1 if dx > 0 else -1)
                cloth = p['cloth'] if i % 2 else 'white_wool'
                k.set(x, y0, z, plank if d < 13.4 else p['top'])
                k.air(x, y0 + 1, z, x, y0 + 24, z)
                if d >= 13.4:
                    k.fill(x, y0 + 1, z, x, y0 + 6, z, cloth)
                    continue
                sag = 1.6 * (1 - (dx / HALF) ** 2) * max(0, 1 - d / 7) if abs(dx) < HALF else 0
                top, low = round(roof(d) - sag), round(roof(d + 1) - sag)
                k.fill(x, min(top, low + 1), z, x, top, z, cloth)
        # The eave, cut into flags, and the doors.
        for dx in range(-22, 23):
            for q in range(0, 18):
                d = stadium(dx, q)
                if R < d <= R + 1.1:
                    a = math.degrees(math.atan2(abs(dx) - HALF, max(q, 0.01))) if abs(dx) > HALF else 0
                    i = round(dx / 3.4) if abs(dx) <= HALF else (2 + int(a / 16)) * (1 if dx > 0 else -1)
                    x, z = cx + dx, z0 + s * q
                    k.soft(x, y0 + 6, z, p['cloth'] if i % 2 else 'white_wool')
                    if (dx + q) % 2:
                        k.soft(x, y0 + 5, z, p['cloth'] if i % 2 else 'white_wool')
        za, zb = sorted((z0 + s * 13, z0 + s * 15))
        k.air(cx - 1, y0 + 1, za, cx + 1, y0 + 3, zb)
        for e in (-1, 1):
            k.air(min(cx + e * 17, cx + e * 20), y0 + 1, min(z0 + s, z0 + s * 3), max(cx + e * 17, cx + e * 20), y0 + 3, max(z0 + s, z0 + s * 3))
        # Two poles, split down the middle like everything else.
        for e in (-1, 1):
            x = cx + e * HALF
            k.fill(x, y0 + 1, z0, x, y0 + 24, z0, p['post']).set(x, y0 + 25, z0, 'smooth_stone')
            for i in range(5):
                k.set(x + 1 + i, y0 + 24 - (i > 2), z0, p['cloth'])
                if i < 3:
                    k.set(x + 1 + i, y0 + 23, z0, p['cloth'])
        # Tables that stop at the edge, with the half of a cake on each.
        for n, dx in enumerate((-11, -8 + 1, 7, 11)):
            x = cx + dx
            za, zb = sorted((z0, z0 + s * 8))
            k.fill(x, y0 + 1, za, x, y0 + 1, zb, p['wood'] + '_slab[type=top]')
            for q in (1, 4, 7):
                k.set(x, y0 + 1, z0 + s * q, p['post'])
            for q in range(1, 9):
                if q % 2:
                    k.set(x - 1, y0 + 1, z0 + s * q, '%s[facing=west]' % p['stair']).set(x + 1, y0 + 1, z0 + s * q, '%s[facing=east]' % p['stair'])
            k.set(x, y0 + 2, z0, 'cake[bites=3]').set(x, y0 + 2, z0 + s * 3, 'candle[candles=2,lit=true]').set(x, y0 + 2, z0 + s * 6, 'flower_pot' if n % 2 else 'white_candle[candles=3,lit=true]')
            hung(k, x, y0 + 6, z0 + s * 4, p['light'] + '[hanging=true]')
        # The stove, cut through its fire.
        for dx in range(-3, 4):
            for q in range(0, 4):
                d = math.hypot(dx, q)
                if d <= 3.3:
                    x, z = cx + dx, z0 + s * q
                    if d > 2.2:
                        k.fill(x, y0 + 1, z, x, y0 + 4, z, p['brick'])
                    else:
                        k.set(x, y0 + 1, z, p['fire'] if d < 1.5 else 'magma_block').set(x, y0 + 4, z, 'smooth_stone')
        k.fill(cx, y0 + 5, z0 + s, cx, y0 + 21, z0 + s, p['brick']).set(cx - 1, y0 + 5, z0 + s * 2, 'cauldron').set(cx + 2, y0 + 5, z0 + s, p['wood'] + '_slab[type=bottom]')
        # The kitchen at the back.
        za, zb = sorted((z0 + s * 11, z0 + s * 12))
        k.fill(cx - 6, y0 + 1, z0 + s * 11, cx - 3, y0 + 1, z0 + s * 11, 'barrel[facing=up]').set(cx - 4, y0 + 1, z0 + s * 11, 'smoker[facing=%s,lit=true]' % ('south' if s < 0 else 'north'))
        k.fill(cx + 3, y0 + 1, z0 + s * 11, cx + 6, y0 + 1, z0 + s * 11, p['wood'] + '_planks').set(cx + 4, y0 + 2, z0 + s * 11, 'potted_red_mushroom' if s < 0 else 'potted_blue_orchid').set(cx + 6, y0 + 2, z0 + s * 11, 'candle[candles=4,lit=true]')
        for dx in (-9, 0, 9):
            hung(k, cx + dx, y0 + 6, z0 + s * 9, p['light'] + '[hanging=true]')
        # The board over the way in. It said MESS.
        x = cx - PACES + 6
        z1 = L - 12 if s < 0 else L + 4
        g = ground_at(x, z1 + 4)
        for z in (z1, z1 + 8):
            k.fill(x, ground_at(x, z), z, x, g + 11, z, p['post'])
        k.fill(x, g + 4, z1, x, g + 11, z1 + 8, plank)
        rows = ('#...#.###', '##.##.#..', '#.#.#.##.', '#...#.#..', '#...#.###') if s < 0 else ('.###.###.', '#...#....', '.##..##..', '...#...#.', '###.###..')
        for j, row in enumerate(rows):
            for i, letter in enumerate(row):
                k.set(x, g + 10 - j, z1 + i, p['glow'] if letter == '#' else plank).set(x + 1, g + 10 - j, z1 + i, plank)

    # The thread. It goes over the line and comes back under the ground.
    THREAD = 'red_wool'
    for i, x in enumerate(range(3, 77, 6)):
        torn = i in (4, 8)
        for j in range(29):
            t = j / 28
            if torn and 0.3 < t < 0.68:
                continue
            px, pz = x + 5 * t, L - 6 + 12 * t
            py = 4 + 0.9 * math.sin(math.pi * t) if not torn else 4 - 3.2 * (t / 0.3 if t < 0.5 else (1 - t) / 0.32) ** 2.2
            for a, b in ((0, 0), (1, 0)):
                k.set(round(px) + a, round(py), round(pz) + b, THREAD)
        for e, pz in ((-1, L - 4), (1, L + 4)):
            t = 0.17 if e < 0 else 0.83
            for a in range(-1, 3):
                for y in range(3, 6):
                    for z in (pz, pz + e):
                        if k.get(round(x + 5 * t) + a, y, z) not in (None, THREAD) and not k.empty(round(x + 5 * t) + a, y, z):
                            k.set(round(x + 5 * t) + a, y, z, 'polished_deepslate')
    # From one half of the tent to the other half, where it is now.
    for e, sag in ((-1, 2.5), (1, 2.5)):
        a = (WARM['cx'] + e * HALF, WARM['high'] + 23, L - 4)
        b = (COLD['cx'] + e * HALF, COLD['high'] + 23, L + 4)
        pipe(k, [tuple(p + (q - p) * t / 12 - (n == 1) * sag * math.sin(math.pi * t / 12) for n, (p, q) in enumerate(zip(a, b))) for t in range(13)], 0.75, THREAD, soft=True)

    # The needle, in the last hole.
    for y in range(0, 49):
        if y < 30:
            a, b = 2.3, 2.3
        else:
            t = (y - 30) / 18
            a, b = 2.3 - 0.8 * math.sin(math.pi * t), 2.3 + 2.1 * math.sin(math.pi * min(1, t * 1.04))
        for dx in range(-4, 5):
            for dz in range(-6, 7):
                if (dx / a) ** 2 + (dz / b) ** 2 <= 1.0:
                    if 33 <= y <= 43 and abs(dz) <= 1.6 and (abs(dz) < 1 or 34 <= y <= 42):
                        continue
                    k.set(NX + dx, y, L + dz, 'white_concrete' if dx - dz < -1 else 'smooth_stone' if dx - dz < 2 else 'light_gray_concrete')
    k.disc(NX, 0, L, 8.0, {SHALE: 3, 'cc:seam_gneiss': 2}, inner=2.4)
    for i in range(9):
        a = TAU * i / 9
        for r in range(3, 9):
            k.set(round(NX + r * math.cos(a + 0.1 * r)), 0, round(L + r * math.sin(a + 0.1 * r)), JOIN)
    k.disc(NX, 32, L, 5.4, 'polished_andesite', inner=1.9).disc(NX, 31, L, 4.4, 'smooth_stone', inner=1.9)
    winding(k, NX, L, 2.8, 4.7, 1, 32, 'cinnabar_brick_slab', per=10, turn=0.30, stringer=THREAD, clear=4)
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            if 4.5 < math.hypot(dx, dz) <= 5.5 and k.get(NX + dx, 32, L + dz) == 'polished_andesite':
                k.set(NX + dx, 33, L + dz, 'iron_bars')

    # What the thread came on. It is big enough to live in, so somebody did.
    sx, sz = 73, 53
    g = ground_at(sx, sz)
    for r, y, block in ((6.6, g, 'stripped_spruce_wood[axis=y]'), (6.6, g + 1, 'spruce_planks'), (6.6, g + 11, 'spruce_planks'), (5.6, g + 12, 'stripped_spruce_wood[axis=y]')):
        k.disc(sx, y, sz, r, block)
    for y in range(g + 2, g + 11):
        k.disc(sx, y, sz, 5.2 + 0.5 * math.sin(math.pi * (y - g - 2) / 8), THREAD if y % 3 else 'red_terracotta', inner=3.9)
    k.air(sx - 1, g + 2, sz - 8, sx, g + 4, sz - 3).fill(sx - 1, g, sz - 8, sx, g + 1, sz - 7, 'spruce_planks').set(sx - 1, g + 2, sz - 8, 'air')
    k.fill(sx - 1, g + 1, sz - 8, sx, g + 1, sz - 8, 'spruce_stairs[facing=south]').fill(sx - 2, g + 5, sz - 6, sx + 1, g + 5, sz - 6, 'spruce_slab[type=bottom]')
    k.air(sx - 1, g + 12, sz - 1, sx + 1, g + 12, sz + 1).fill(sx - 1, g + 11, sz - 1, sx + 1, g + 11, sz + 1, 'orange_stained_glass')
    k.bed(sx + 2, g + 2, sz + 1, 'south', 'red').table(sx - 2, g + 2, sz + 1, 2, 1, 'spruce', ('candle[candles=2,lit=true]', 'flower_pot')).set(sx + 3, g + 2, sz - 1, 'barrel[facing=up]')
    hung(k, sx, g + 8, sz + 2, 'lantern[hanging=true]')
    pipe(k, smooth([(sx + 2, g + 12, sz - 3), (77, 23, 46), (81, 33, 39), (NX - 3, 40, L), (NX + 3, 40, L), (NX + 6, 35, L - 1), (NX + 8, 24, L - 2), (NX + 7, 13, L - 1)], 8), 0.7, THREAD, soft=True)

    # Small tents, fires and trees on either side.
    def pup(x, z, way, p, n=7):
        g = ground_at(x, z)
        fx, fz = DIRS[way]
        rx, rz = -fz, fx
        for i in range(n):
            for j in range(-4, 5):
                px, pz = x + fx * i + rx * j, z + fz * i + rz * j
                for y in range(max(0, g - 3), g):
                    k.soft(px, y, pz, p['skin'][0])
                k.set(px, g, pz, p['top'] if abs(j) > 2 else p['wood'] + '_planks').air(px, g + 1, pz, px, g + 5, pz)
                if abs(j) > 3:
                    continue
                cloth = p['cloth'] if i // 2 % 2 == 0 else 'white_wool'
                k.set(px, g + 4 - abs(j), pz, cloth)
                if i in (0, n - 1) and abs(j) < 3 and not (i == 0 and j == 0):
                    k.fill(px, g + 1, pz, px, g + 3 - abs(j), pz, cloth)
        px, pz = x, z
        k.air(px, g + 1, pz, px, g + 2, pz)
        k.set(x + fx * 2, g + 3, z + fz * 2, p['light'] + '[hanging=true]')
        k.bed(x + fx * (n - 3) + rx, g + 1, z + fz * (n - 3) + rz, way, 'orange' if p is WARM else 'light_blue')
        k.set(x + fx * (n - 2) - rx, g + 1, z + fz * (n - 2) - rz, 'barrel[facing=up]')

    pup(60, 20, 'north', WARM)
    pup(70, 21, 'north', WARM)
    pup(53, 8, 'east', WARM, 8)
    pup(22, 46, 'south', COLD)
    pup(12, 45, 'south', COLD)
    pup(34, 56, 'west', COLD, 8)
    for x, z, p in ((65, 25, WARM), (17, 42, COLD)):
        g = ground_at(x, z)
        k.set(x, g + 1, z, p['fire'])
        for a in range(0, 360, 45):
            px, pz = round(x + 2.3 * math.cos(math.radians(a))), round(z + 2.3 * math.sin(math.radians(a)))
            if a % 90:
                k.soft(px, ground_at(px, pz) + 1, pz, p['wood'] + '_slab[type=bottom]')
    for x, z, h, r in ((82, 13, 8, 3.4), (45, 9, 7, 3.0), (20, 9, 6, 2.6), (67, 9, 6, 2.6)):
        amber(k, x, ground_at(x, z) + 1, z, h, r)
    for x, z, h, r in ((8, 53, 13, 3.0), (43, 57, 15, 3.4), (84, 47, 12, 2.8), (28, 60, 10, 2.6)):
        k.tree(x, ground_at(x, z) + 1, z, h, 'spruce_log', 'spruce_leaves', r, 'tall')
    # Washing, on a line of its own.
    for x in (74, 81):
        k.fill(x, ground_at(x, 17), 17, x, 9, 17, 'acacia_fence')
    k.fill(75, 9, 17, 80, 9, 17, 'iron_chain[axis=x]')
    for x, cloth in ((75, 'white_wool'), (77, 'orange_wool'), (78, 'orange_wool'), (80, 'white_wool')):
        k.fill(x, 7, 17, x, 8, 17, cloth)
    # Over the line and out of it.
    k.fill(76, 5, L - 6, 78, 5, L - 1, 'acacia_planks').fill(76, 6, L, 78, 6, L, 'acacia_stairs[facing=south]').fill(76, 5, L, 78, 5, L, 'acacia_planks').fill(76, 6, L + 1, 78, 6, L + 3, 'pale_oak_planks').fill(76, 7, L + 4, 78, 7, L + 4, 'pale_oak_stairs[facing=south]')
    k.fill(76, 6, L + 4, 78, 7, L + 7, 'pale_oak_planks').fill(76, 7, L + 4, 78, 7, L + 4, 'pale_oak_stairs[facing=south]').air(76, 8, L + 4, 78, 10, L + 7).air(76, 6, L - 6, 78, 9, L - 1)
    for x in (75, 79):
        for z in range(L - 5, L + 6):
            y = 6 if z < L else 7 if z < L + 4 else 8
            k.soft(x, y - 1, z, 'acacia_planks' if z < L + 1 else 'pale_oak_planks').set(x, y, z, 'acacia_fence' if z < L + 1 else 'pale_oak_fence')
    for x, s, high in ((49, -1, 5), (71, 1, 7)):
        z = next(z for z in range(L, L + s * 8, s) if not k.empty(x, 1, z))
        k.ladder(x, z - s, 1, high, 'south' if s < 0 else 'north', back=SHALE)
    # On the bottom: green stone growing out of the crack and what slid off the tables.
    rnd = random.Random(26)
    for i in range(26):
        x = rnd.randrange(3, 76)
        s = rnd.choice((-1, 1))
        z = next((z for z in range(L, L + s * 8, s) if not k.empty(x, 1, z)), None)
        if z is not None and k.empty(x, 1, z - s) and k.empty(x, 2, z - s):
            h = rnd.choice((1, 1, 2, 3))
            k.fill(x, 1, z - s, x, h, z - s, 'dark_prismarine').set(x, h, z - s, JOIN if rnd.random() < 0.6 else 'lime_stained_glass')
    spill(k, 14, L - 2, 74, L + 2, 1, ('flower_pot', 'candle', 'decorated_pot', 'acacia_stairs[facing=west]', 'pale_oak_stairs[facing=east]', 'white_carpet'), 18, seed=5)

    k.note(9, ground_at(9, L - 14) + 1, L - 14, 'Crew Board', 'Two crews and one camp. The line down the middle is the line the maps agreed on. The maps did not agree on which side of it is up.',
           'The other crew has the same names as ours. They have the same handwriting. We checked the roll. Both rolls are in my hand.', facing='west')
    k.note(WARM['cx'] - 9, WARM['high'] + 1, L - 12, 'Table Plan', 'Everything on the other side of the line is twenty six paces to the left. The table, the stove, the cake. We still lay for both halves.', 'Somebody over there lays for us as well.', facing='south')
    k.note(COLD['cx'] + 9, COLD['high'] + 1, L + 12, 'About The Cook', 'The cook slept across the line. He is on both sides now and he says he is fine. Breakfast is served twice.', facing='north')
    k.note(NX - 5, 1, L - 5, 'The Needle', 'The idea was to sew it up. MFLUX sent one needle and nine miles of thread. The ground let us sew it. It just did not stop walking.', facing='west')
    k.note(NX - 3, 33, L - 1, 'In The Eye', 'From up here you can see that the stitches are straight. It is the country that is crooked.', facing='north')
    k.loot(sx - 3, g + 2, sz - 1, 'east', 'seamline_shear_camp', 'barrel')
    k.loot(WARM['cx'] + 5, WARM['high'] + 1, L - 16, 'south', 'seamline_shear_camp')
    k.loot(NX + 3, 33, L - 1, 'west', 'seamline_shear_camp')
    k.stand(COLD['cx'] - 9, COLD['high'] + 1, L + 13, 0, 'parted')
    finish(k)


# 5. The Two Plumbs

BOB = ((0.0, 0.3), (1.0, 0.8), (3.0, 1.9), (5.0, 3.2), (7.0, 4.6), (9.0, 5.8), (11.0, 6.3), (12.6, 6.0), (13.6, 4.6), (14.4, 2.9), (16.0, 2.7))


def two_plumbs(c):
    """Two crews wanted to know which way is down. One hung a plumb from a crane. The other hung one as well, and it stands on its chain over the ground and pulls."""
    k = Potter(c.build('seamline_two_plumbs', (70, 62, 62), 'where the crews settled which way is down. One plumb hangs from a crane and points at the ground. The other hangs from the ground and points at the crane. '
                       'They miss each other by a hand'), grain=(3.0, 1.8))
    BX, BZ, MID = 46, 31, 26
    X0, X1, Z0, Z1 = 6, 22, 23, 39
    FLOORS = (0, 8, 16, 25, 36, 48)

    def reach(x, z):
        a = math.atan2(z - BZ, x - 34)
        return math.hypot((x - 34) / 34.5, (z - BZ) / 30.5) + 0.05 * math.sin(a * 5 + 2) + 0.035 * math.sin(a * 12)

    for x in range(70):
        for z in range(62):
            f = reach(x, z)
            if f < 1:
                k.set(x, 0, z, LOAM if f < 0.93 or (x * 5 + z * 3) % 4 else ROCK)
    # The other crew's ceiling, which is a floor from here: rime, beams, and lamps that stand up on their chains.
    for dx in range(-15, 16):
        for dz in range(-15, 16):
            d, a = math.hypot(dx, dz), math.atan2(dz, dx)
            if d < 13.4 + 0.7 * math.sin(a * 7) + 0.4 * math.sin(a * 13):
                k.set(BX + dx, 0, BZ + dz, 'packed_ice' if d > 12 else 'polished_calcite' if round(d) in (6, 7) else {'cc:upper_rime': 3, 'snow_block': 2})
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        k.line((BX + 4.4 * math.cos(a), 1, BZ + 4.4 * math.sin(a)), (BX + 11.6 * math.cos(a), 1, BZ + 11.6 * math.sin(a)), 'stripped_pale_oak_log[axis=y]')
    for a in (0, 90, 180, 270):
        x, z = round(BX + 9 * math.cos(math.radians(a))), round(BZ + 9 * math.sin(math.radians(a)))
        if a == 180:
            continue
        k.set(x, 1, z, 'polished_calcite').fill(x, 2, z, x, 5, z, CHAIN)
        k.set(x, 6, z, 'stripped_pale_oak_log[axis=y]')
        for d, (dx, dz) in DIRS.items():
            k.set(x + dx, 6, z + dz, 'pale_oak_slab[type=bottom]').set(x + 2 * dx, 6, z + 2 * dz, 'pale_oak_fence').set(x + 2 * dx, 7, z + 2 * dz, 'soul_lantern[hanging=false]')

    # The tower. Stone as far as the middle, timber from there on.
    for y in range(0, 25):
        b = 2 if y < 2 else 1 if y < 5 else 0
        for x in range(X0 - b, X1 + b + 1):
            for z in range(Z0 - b, Z1 + b + 1):
                edge = x in (X0 - b, X1 + b) or z in (Z0 - b, Z1 + b)
                if b and not (X0 < x < X1 and Z0 < z < Z1) or edge:
                    k.set(x, y, z, 'cut_red_sandstone' if y < 5 or y in (15, 24) else {'terracotta': 5, 'red_sandstone': 1})
    for x in (X0, X0 + 4, X0 + 8, X0 + 12, X1):
        for z, o in ((Z0, -1), (Z1, 1)):
            k.fill(x, 5, z + o, x, 21, z + o, 'cut_red_sandstone').set(x, 22, z + o, 'red_sandstone_stairs[facing=%s]' % ('south' if o < 0 else 'north'))
    for z in (Z0, Z0 + 4, Z1 - 4, Z1):
        for x, o in ((X0, -1), (X1, 1)):
            if o < 0 or z in (Z0, Z1):
                k.fill(x + o, 5, z, x + o, 21, z, 'cut_red_sandstone').set(x + o, 22, z, 'red_sandstone_stairs[facing=%s]' % ('east' if o < 0 else 'west'))
    k.fill(X0 - 1, 24, Z0 - 1, X1 + 1, 25, Z1 + 1, WOOD)
    for x in range(X0 - 1, X1 + 2):
        for z in (Z0 - 1, Z1 + 1):
            k.set(x, 24, z, 'stripped_acacia_log[axis=x]').set(x, 25, z, 'stripped_acacia_log[axis=x]')
            if x % 3 == 0:
                k.set(x, 23, z, 'acacia_stairs[facing=%s,half=top]' % ('south' if z < BZ else 'north'))
    for z in range(Z0 - 1, Z1 + 2):
        for x in (X0 - 1, X1 + 1):
            k.set(x, 24, z, 'stripped_acacia_log[axis=z]').set(x, 25, z, 'stripped_acacia_log[axis=z]')
            if z % 3 == 1:
                k.set(x, 23, z, 'acacia_stairs[facing=%s,half=top]' % ('east' if x < 14 else 'west'))
    for y in range(26, 48):
        for x in range(X0 - 1, X1 + 2):
            for z in range(Z0 - 1, Z1 + 2):
                ex, ez = x in (X0 - 1, X1 + 1), z in (Z0 - 1, Z1 + 1)
                if ex or ez:
                    post = ex and ez or ez and (x - X0 + 1) % 6 == 0 or ex and (z - Z0 + 1) % 6 == 0
                    k.set(x, y, z, POST if post else 'stripped_acacia_log[axis=%s]' % ('x' if ez else 'z') if y in (36, 47) else 'smooth_sandstone')
    for z in (Z0 - 1, Z1 + 1):
        for i in range(1, 6):
            for x in (X0 - 1 + i, X1 + 1 - i):
                k.fill(x, 24 + 2 * i, z, x, 25 + 2 * i, z, POST).fill(x, 47 - 2 * i, z, x, 48 - 2 * i, z, POST)
    for y in FLOORS[1:]:
        k.fill(X0 + 1, y, Z0 + 1, X1 - 1, y, Z1 - 1, WOOD)
        k.air(X0 + 1, y + 1, Z0 + 1, X1 - 1, y + 4, Z1 - 1) if y < 48 else None
        for z in range(Z0 + 3, Z1 - 1, 4):
            k.fill(X0 + 1, y - 1, z, X1 - 1, y - 1, z, 'stripped_acacia_log[axis=x]')
    k.fill(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, 'red_sandstone')
    # Windows.
    for y in (3, 11, 19):
        for z in (Z0 + 6, Z1 - 7):
            k.fill(X0, y, z, X0, y + 3, z + 1, 'orange_stained_glass_pane')
        for x in (X0 + 5, X0 + 10):
            for z in (Z0, Z1):
                k.fill(x, y, z, x + 1, y + 3, z, 'orange_stained_glass_pane') if y > 3 or z == Z0 else None
    for y in (30, 41):
        for z in (Z0 - 1, Z1 + 1):
            k.fill(X0 + 6, y, z, X0 + 7, y + 2, z, 'glass_pane').fill(X0 + 9, y, z, X0 + 10, y + 2, z, 'glass_pane').fill(X0 + 8, y, z, X0 + 8, y + 2, z, POST)
        for z in (Z0 + 1, Z0 + 7, Z0 + 13):
            k.fill(X0 - 1, y, z + 1, X0 - 1, y + 2, z + 2, 'glass_pane')

    # The long house on top: a roof for the chain, all the way out over the plumb.
    GX0, GX1, GZ0, GZ1 = 2, 52, 27, 35
    k.fill(GX0, 48, GZ0, GX1, 48, GZ1, WOOD).fill(GX0, 47, GZ0, GX1, 47, GZ0, 'stripped_acacia_log[axis=x]').fill(GX0, 47, GZ1, GX1, 47, GZ1, 'stripped_acacia_log[axis=x]').fill(X1 + 2, 47, BZ, GX1, 47, BZ, 'stripped_acacia_log[axis=x]')
    for x in range(GX0, GX1 + 1):
        for z in (GZ0, GZ1):
            k.set(x, 49, z, 'acacia_planks').fill(x, 50, z, x, 51, z, POST if (x - GX0) % 5 == 0 else 'orange_stained_glass_pane').set(x, 52, z, 'stripped_acacia_log[axis=x]')
        for d in range(0, 6):
            y = 57 - d
            if d == 0:
                k.set(x, y, BZ, 'cinnabar_bricks').set(x, y + 1, BZ, 'cinnabar_brick_slab[type=bottom]')
            else:
                k.set(x, y, BZ - d, 'cinnabar_brick_stairs[facing=south]').set(x, y, BZ + d, 'cinnabar_brick_stairs[facing=north]')
                if d < 5:
                    k.set(x, y - 1, BZ - d, 'acacia_planks').set(x, y - 1, BZ + d, 'acacia_planks')
        if (x - GX0) % 5 == 0:
            k.fill(x, 52, GZ0, x, 52, GZ1, 'stripped_acacia_log[axis=z]').set(x, 53, BZ, POST).fill(x, 54, BZ, x, 56, BZ, POST)
    for x in (GX0, GX1):
        for z in range(GZ0, GZ1 + 1):
            k.fill(x, 49, z, x, 56 - abs(z - BZ), z, 'acacia_planks' if z % 2 else 'smooth_sandstone')
        k.air(x, 50, BZ - 1, x, 52, BZ + 1).fill(x, 49, BZ - 1, x, 49, BZ + 1, 'acacia_fence')
    # Struts from the tower to the beak, and a stone against the other side.
    for z in (GZ0, GZ1):
        for i in range(13):
            k.fill(X1 + 2 + i, 34 + i, z, X1 + 3 + i, 34 + i, z, 'stripped_acacia_log[axis=x]')
            k.set(X1 + 2 + i, 33 + i, z, 'stripped_acacia_log[axis=x]')
    # The shoulders of the tower have their own roofs.
    for x in range(X0 - 2, X1 + 3):
        for d in range(0, 6):
            for z, way in ((Z0 - 2 + d, 'south'), (Z1 + 2 - d, 'north')):
                k.set(x, 47 + d, z, 'cinnabar_brick_stairs[facing=%s]' % way)
                if d:
                    k.set(x, 46 + d, z, 'acacia_planks' if d > 1 else 'stripped_acacia_log[axis=x]')
    for x in (X0 - 1, X1 + 1):
        for z in range(Z0 - 1, Z1 + 2):
            if not GZ0 <= z <= GZ1 and min(z - Z0, Z1 - z) >= 0:
                k.fill(x, 48, z, x, 46 + min(z - Z0 + 2, Z1 + 2 - z), z, 'smooth_sandstone')
    k.fill(X0, 49, GZ0, X1, 51, GZ0, 'acacia_planks').fill(X0, 49, GZ1, X1, 51, GZ1, 'acacia_planks')
    k.fill(0, 43, BZ - 3, 4, 46, BZ + 3, 'cut_red_sandstone').fill(1, 42, BZ - 2, 3, 42, BZ + 2, 'cut_red_sandstone')
    k.fill(0, 47, BZ - 3, 1, 47, BZ + 3, 'red_sandstone_slab[type=bottom]')

    # Both plumbs, tip to tip.
    for up in (True, False):
        for s in range(0, 17):
            y = MID + 2 + s if up else MID - 2 - s
            r = lerp(BOB, s)
            for dx in range(-7, 8):
                for dz in range(-7, 8):
                    d = math.hypot(dx, dz)
                    if d <= r + 0.25:
                        rib = s in (9, 13)
                        block = ('waxed_cut_copper' if rib else 'polished_sulfur') if up else ('polished_calcite' if rib else {'packed_ice_bricks': 4, 'packed_ice': 1})
                        if s < 2:
                            block = 'smooth_stone'
                        k.set(BX + dx, y, BZ + dz, block)
    # What is between them.
    k.set(BX, MID, BZ, JOIN).set(BX, MID + 1, BZ, 'end_rod[facing=up]').set(BX, MID - 1, BZ, 'end_rod[facing=down]')
    for dx, dz in DIRS.values():
        k.set(BX + dx, MID, BZ + dz, 'lime_stained_glass')
    # Their chain comes out of the ground and is as tight as ours.
    TIP = MID - 2 - 16
    k.fill(BX - 3, 1, BZ - 2, BX + 3, 1, BZ + 2, 'smooth_stone')
    for x in (BX - 3, BX + 3):
        k.fill(x, 1, BZ - 2, x, 4, BZ + 2, SHALE).set(x, 4, BZ - 2, 'air').set(x, 4, BZ + 2, 'air')
    for x in range(BX - 2, BX + 3):
        for dy in range(-1, 2):
            for dz in range(-1, 2):
                k.set(x, 3 + dy, BZ + dz, 'polished_deepslate' if x % 2 else 'smooth_stone')
    k.wheel(BX + 4, 3, BZ, 3, 'x', 'stripped_pale_oak_log[axis=y]', 'pale_oak_fence', 'smooth_stone')
    big_chain(k, (BX, 4, BZ), (BX, TIP, BZ), 'polished_deepslate', 4)

    # The upper one is hollow. In through its neck, down the ladder.
    for s in range(8, 17):
        y = MID + 2 + s
        r = min(lerp(BOB, s) - 1.2, lerp(BOB, s + 1) - 0.3)
        if s < 14:
            k.disc(BX, y, BZ, max(1.5, r), 'air')
    k.disc(BX, MID + 9, BZ, 4.2, WOOD).fill(BX, MID + 4, BZ, BX, MID + 8, BZ, 'air').set(BX, MID + 9, BZ, 'orange_stained_glass')
    for a in range(30, 360, 60):
        x, z = BX + 5.4 * math.cos(math.radians(a)), BZ + 5.4 * math.sin(math.radians(a))
        for x, y, z in cells((x - 2, MID + 11, z - 2, x + 2, MID + 13, z + 2), lambda x1, y1, z1: math.hypot(x1 - x, z1 - z) < 1.1):
            if not k.empty(x, y, z):
                k.set(x, y, z, 'orange_stained_glass')
    k.air(43, 48, BZ - 1, 49, 48, BZ + 1).air(43, 47, BZ, 49, 47, BZ)
    k.rail([(BX - 2, BZ - 2), (42, BZ - 2), (42, BZ + 2), (50, BZ + 2), (50, BZ - 2), (BX + 2, BZ - 2)], 49, 'acacia_fence')
    k.fill(BX - 3, 53, BZ - 1, BX + 3, 53, BZ + 1, 'smooth_stone')
    k.wheel(BX, 51, BZ, 2, 'z', 'smooth_stone', 'smooth_stone', 'waxed_cut_copper')
    big_chain(k, (BX, 49, BZ), (BX, MID + 19, BZ), 'polished_deepslate', 4)
    k.air(BX, MID + 10, BZ - 2, BX, 51, BZ - 2).ladder(BX, BZ - 2, MID + 10, 48, 'south', back=POST)

    # The ring where people stand and look at the gap, and the bridge to it.
    k.disc(BX, 25, BZ, 8.8, 'smooth_stone', inner=3.8).disc(BX, 24, BZ, 7.4, SHALE, inner=5.6)
    k.fill(X1 + 1, 25, BZ - 1, BX - 8, 25, BZ + 1, WOOD).fill(X1 + 1, 24, BZ - 1, BX - 8, 24, BZ - 1, 'stripped_acacia_log[axis=x]').fill(X1 + 1, 24, BZ + 1, BX - 8, 24, BZ + 1, 'stripped_acacia_log[axis=x]')
    for dx in range(-9, 10):
        for dz in range(-9, 10):
            d = math.hypot(dx, dz)
            if k.get(BX + dx, 25, BZ + dz) == 'smooth_stone' and (d > 7.9 or d < 4.7) and not (dx < 0 and abs(dz) <= 1 and d > 6):
                k.set(BX + dx, 26, BZ + dz, 'iron_bars')
    for z in (BZ - 2, BZ + 2):
        k.fill(X1 + 2, 26, z, BX - 9, 26, z, 'acacia_fence').fill(X1 + 2, 25, z, BX - 9, 25, z, WOOD)
    for x in (BX - 4, BX + 4):
        k.fill(x, 46, BZ - 9, x, 46, BZ + 9, 'stripped_acacia_log[axis=z]')
        for s in (-1, 1):
            k.fill(x, 26, BZ + 7 * s, x, 45, BZ + 7 * s, CHAIN).set(x, 45, BZ + 5 * s, 'acacia_stairs[facing=%s,half=top]' % ('north' if s > 0 else 'south')).set(x, 47, BZ + 7 * s, 'acacia_slab[type=bottom]')
    k.air(X1, 26, BZ - 1, X1 + 1, 28, BZ + 1)

    # What they painted on the wall, each crew its own arrow.
    XW = X1 + 1
    down = ('..###..', '..###..', '..###..', '..###..', '#######', '.#####.', '..###..', '...#...')
    for j, row in enumerate(down):
        for i, letter in enumerate(row):
            if letter == '#':
                k.set(XW, 38 - j, BZ - 3 + i, 'red_concrete')
                k.set(X1, 13 + j, BZ - 3 + i, 'blue_ice')
    lit, wide = pixels('DOWN')
    for i, j in lit:
        k.set(XW, 45 - j, BZ + 7 - i, GLOW)
        k.set(X1, 6 + j, BZ - 7 + i, FROST)

    # Doors below, and the stairs through the house.
    for x0, x1 in ((X0 - 2, X0), (X1, X1 + 2)):
        k.air(x0, 1, BZ - 1, x1, 4, BZ + 1).fill(x0, 5, BZ - 2, x1, 5, BZ + 2, 'cut_red_sandstone').fill(x0, 0, BZ - 1, x1, 0, BZ + 1, 'red_sandstone')
        for z in (BZ - 2, BZ + 2):
            k.fill(x0, 1, z, x1, 4, z, 'smooth_red_sandstone')
        for z, way in ((BZ - 1, 'north'), (BZ + 1, 'south')):
            k.fill(x0, 4, z, x1, 4, z, 'red_sandstone_stairs[facing=%s,half=top]' % way)
    k.flight(X0 + 2, 1, Z1 - 2, 'east', 8, 2, 'acacia_stairs').flight(X1 - 2, 9, Z0 + 2, 'west', 8, 2, 'acacia_stairs').flight(X0 + 2, 17, Z1 - 2, 'east', 9, 2, 'acacia_stairs')
    k.flight(X1 - 2, 26, Z0 + 2, 'west', 11, 2, 'acacia_stairs').flight(X0 + 2, 37, BZ + 2, 'east', 12, 2, 'acacia_stairs')
    k.rail([(X0 + 2, Z1 - 3), (X0 + 8, Z1 - 3)], 9, 'acacia_fence').rail([(X1 - 2, Z0 + 3), (X1 - 8, Z0 + 3)], 17, 'acacia_fence').rail([(X0 + 2, Z1 - 3), (X0 + 9, Z1 - 3)], 26, 'acacia_fence')
    k.rail([(X1 - 2, Z0 + 3), (X1 - 11, Z0 + 3)], 37, 'acacia_fence').rail([(X0 + 2, BZ + 1), (X0 + 12, BZ + 1)], 49, 'acacia_fence')
    for y, spots in ((7, ((11, 28), (17, 34))), (15, ((11, 34), (17, 34))), (23, ((10, 30), (17, 28), (19, 36))), (34, ((9, 28), (20, 34), (9, 36), (19, 28))), (45, ((12, 27), (18, 36), (18, 28), (10, 37)))):
        for x, z in spots:
            hung(k, x, y - 1, z, 'lantern[hanging=true]')
    for x, y, z in ((9, 0, 34), (19, 0, 27), (9, 8, 26), (20, 8, 34), (18, 16, 26), (9, 16, 31), (20, 25, 27), (9, 25, 35), (17, 36, 26), (12, 36, 31), (20, 36, 32), (24, 48, 31), (32, 48, 31), (39, 48, 31), (5, 48, 31)):
        k.set(x, y, z, GLOW)
    # The hall: a table where it was tried with drops of stone.
    k.fill(12, 1, 29, 16, 1, 30, 'acacia_slab[type=top]')
    for x in (12, 16):
        k.set(x, 1, 29, POST).set(x, 1, 30, POST)
    for x in (13, 15):
        k.set(x, 2, 29, 'pointed_dripstone[thickness=tip,vertical_direction=up]').set(x, 3, 29, 'pointed_dripstone[thickness=tip,vertical_direction=down]').set(x, 4, 29, 'polished_andesite').fill(x, 5, 29, x, 6, 29, CHAIN)
    k.bench(9, 1, 25, 'south', 4, 'acacia_stairs').shelves(16, 1, 24, 'south', 4, 3).crates(19, 1, 36, 5)
    # The chain that was too short.
    for r in (4, 2):
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                if abs(math.hypot(dx, dz) - r) < 0.6 and not (dx > 0 and abs(dz) < 2):
                    k.set(14 + dx, 9, 32 + dz, 'polished_deepslate' if (dx * 3 + dz) % 4 else 'smooth_stone').set(14 + dx, 10, 32 + dz, 'polished_deepslate') if r == 4 and (dx + 2 * dz) % 5 else k.set(14 + dx, 9, 32 + dz, 'polished_deepslate')
    k.set(20, 9, 36, 'anvil[facing=north]').shelves(7, 9, 27, 'east', 5, 3)
    # Two desks, two proofs.
    sign = ('..#..', '..#..', '#.#.#', '.###.', '..#..')
    for z, turned, ink in ((25, False, 'red_concrete'), (32, True, 'blue_ice')):
        k.fill(X0 + 1, 18, z, X0 + 1, 22, z + 4, 'black_concrete')
        for j, row in enumerate(sign):
            for i, letter in enumerate(row):
                if letter == '#':
                    k.set(X0 + 1, 18 + j if turned else 22 - j, z + i, ink)
    k.fill(12, 17, 28, 14, 17, 28, 'acacia_slab[type=top]').set(12, 17, 28, 'acacia_planks').set(14, 17, 28, 'acacia_planks').set(13, 17, 29, 'acacia_stairs[facing=south]').set(12, 18, 28, 'candle[candles=3,lit=true]').set(14, 18, 28, 'red_carpet')
    k.fill(12, 22, 33, 14, 22, 33, 'pale_oak_slab[type=bottom]').set(12, 22, 33, 'pale_oak_planks').set(14, 22, 33, 'pale_oak_planks').set(13, 22, 32, 'pale_oak_stairs[facing=north,half=top]').fill(12, 23, 33, 14, 23, 33, 'pale_oak_fence').set(13, 21, 33, 'air')
    k.fill(18, 17, 30, 20, 17, 34, 'orange_wool')
    # The wheel they walked in.
    k.wheel(14, 30, BZ, 4, 'z', 'stripped_acacia_log[axis=z]', 'acacia_planks', 'smooth_stone', thick=3)
    k.fill(14, 30, BZ - 4, 14, 30, BZ + 4, 'smooth_stone')
    for z in (BZ - 4, BZ + 4):
        k.fill(14, 26, z, 14, 29, z, POST).set(13, 26, z, POST).set(15, 26, z, POST)
    k.fill(14, 35, BZ, 14, 50, BZ, CHAIN).fill(15, 51, BZ, BX - 3, 51, BZ, 'iron_chain[axis=x]').set(14, 51, BZ, 'smooth_stone')
    # Bunks: three on the floor and three for the other shift.
    for z in (25, 27, 29):
        k.bed(X0 + 2, 37, z + 1, 'west', 'orange').set(X0 + 1, 44, z + 1, 'white_wool').fill(X0 + 2, 44, z + 1, X0 + 3, 44, z + 1, 'light_blue_wool').fill(X0 + 2, 45, z + 1, X0 + 2, 46, z + 1, 'pale_oak_fence')
    k.table(18, 37, 36, 2, 2, 'acacia', ('cake', 'flower_pot')).set(21, 37, 27, 'barrel[facing=west]').set(21, 37, 28, 'barrel[facing=west]').set(21, 38, 27, 'barrel[facing=west]')
    k.stand(19, 37, 30, 90, 'parted')
    # The long house.
    for x in (5, 27, 35):
        hung(k, x, 51, 29, 'lantern[hanging=true]')
    k.crates(28, 49, 33, 5, spread=1).bench(33, 49, 28, 'south', 3, 'acacia_stairs').crates(4, 49, 29, 4, spread=1)
    # In the plumb: a bed, a table and a glass of water.
    y = MID + 10
    k.bed(BX + 2, y, BZ + 2, 'east', 'orange').set(BX - 3, y, BZ - 1, 'acacia_planks').set(BX - 3, y + 1, BZ - 1, 'water_cauldron[level=2]').set(BX - 2, y, BZ - 1, 'acacia_stairs[facing=east]')
    k.set(BX + 3, y, BZ - 1, 'bookshelf').set(BX + 3, y + 1, BZ - 1, 'candle[candles=3,lit=true]')

    # The level lies in the yard. It is level.
    k.fill(17, 3, 53, 51, 8, 57, WOOD)
    for x in (17, 51):
        k.fill(x, 3, 53, x, 8, 57, 'polished_sulfur')
    for x in (18, 50):
        k.fill(x, 3, 53, x, 8, 53, 'polished_sulfur').fill(x, 3, 57, x, 8, 57, 'polished_sulfur')
    k.fill(18, 8, 53, 50, 8, 57, 'polished_sulfur').fill(28, 8, 54, 40, 8, 56, 'lime_stained_glass').fill(28, 6, 54, 40, 7, 56, 'lime_stained_glass').fill(28, 6, 53, 40, 7, 53, 'lime_stained_glass').fill(28, 6, 57, 40, 7, 57, 'lime_stained_glass')
    k.fill(32, 6, 53, 36, 7, 57, 'white_stained_glass').fill(32, 8, 54, 36, 8, 56, 'white_stained_glass').fill(33, 6, 55, 35, 7, 55, JOIN)
    for x in (31, 37):
        k.fill(x, 6, 53, x, 7, 53, 'black_concrete').fill(x, 6, 57, x, 7, 57, 'black_concrete').fill(x, 8, 54, x, 8, 56, 'black_concrete')
    for x in (22, 46):
        k.fill(x - 1, 2, 53, x + 1, 2, 57, 'cut_red_sandstone').fill(x - 1, 1, 52, x + 1, 1, 58, 'cut_red_sandstone')
    k.flight(43, 1, 51, 'west', 8, 2, 'red_sandstone_stairs')
    k.fill(34, 8, 50, 35, 8, 52, 'smooth_red_sandstone').fill(34, 1, 50, 34, 7, 50, 'red_sandstone_wall')
    # They began with small ones.
    for x, z, h, r in ((10, 13, 5, 0.6), (18, 10, 9, 1.3), (30, 9, 14, 2.3)):
        k.fill(x, 1, z, x, h, z, POST).fill(x, h, z, x + 3 + round(r), h, z, 'stripped_acacia_log[axis=x]').set(x + 1, h - 1, z, 'acacia_stairs[facing=west,half=top]').set(x, 1, z - 1, 'acacia_stairs[facing=south]').set(x, 1, z + 1, 'acacia_stairs[facing=north]')
        px, n = x + 3 + round(r), max(1, round(r * 2.2))
        mid = h / 2
        for i in range(n):
            q = r * (0.25 + 0.9 * i / max(1, n - 1)) if n > 1 else 0.3
            k.disc(px, round(mid + 1) + i, z, q, 'polished_sulfur' if i < n - 1 else 'waxed_cut_copper').disc(px, round(mid - 1) - i, z, q, 'packed_ice_bricks' if i < n - 1 else 'polished_calcite')
        k.fill(px, round(mid + 1) + n, z, px, h - 1, z, CHAIN)
        if round(mid - 1) - n >= 1:
            k.fill(px, 1, z, px, round(mid - 1) - n, z, CHAIN)
    amber(k, 60, 1, 14, 8, 3.6)
    amber(k, 8, 1, 50, 7, 3.0)
    amber(k, 56, 1, 51, 6, 2.6)
    k.path([(BX - 14, BZ), (X1 + 3, BZ)], 3, {'red_sandstone': 2, 'terracotta': 1}).path([(3, BZ + 2), (0, BZ + 3)], 3, {'red_sandstone': 2, 'terracotta': 1})
    k.crates(50, 1, 13, 7).crates(28, 1, 44, 5)

    k.loot(BX - 2, MID + 10, BZ + 2, 'east', 'seamline_two_plumbs').loot(X1 - 1, 9, BZ + 3, 'west', 'seamline_two_plumbs', 'barrel').loot(50, 49, 30, 'west', 'seamline_two_plumbs')
    k.note(18, 1, 32, 'Which Way Is Down', 'A question from the office: which way is down? Please agree on one answer.', 'We dropped a plumb. They dropped a plumb. Both lines are straight. Both sheets are signed.', facing='east')
    k.note(BX + 3, MID + 10, BZ, 'In Our Plumb', 'It hangs still. We sat in it for a week with a bowl of water. The water agrees with us.', 'From the window we can see theirs. It has a room in it as well. Somebody in there has a bowl of water.', facing='west')
    k.note(BX - 5, 26, BZ + 4, 'The Gap', 'It is a hand wide. We put a hand in it. It was pulled both ways and nobody got more of it than the other.', facing='east')
    k.note(24, 1, 13, 'Samples', 'The small ones did not convince anybody. We sent for a larger plumb. So did they.', facing='south')
    k.note(46, 1, 50, 'The Level', 'The bubble is in the middle. We turned the level over. The bubble is in the middle.', facing='north')
    finish(k)


# 6. The Return Match

def return_match(c):
    """A pitch that runs up the wall and comes back along the ceiling. One goal stands and one goal hangs. The ball stuck to the half way line."""
    k = Potter(c.build('seamline_return_match', (68, 42, 58), 'where both crews met for a game. The pitch goes up the wall and back over the ceiling, so that both sides play at home. '
                       'It ended eight all. It always does'), grain=(3.0, 1.8))
    MX, YC, ZC, R = 38, 16, 21, 15
    X0, X1, ZF = 10, 66, 48
    WHITE = 'white_concrete'

    def reach(x, z):
        a = math.atan2(z - 29, x - 35)
        return (abs(x - 35) / 36) ** 3 + (abs(z - 29) / 30) ** 3 + 0.07 * math.sin(a * 6 + 2) + 0.05 * math.sin(a * 13)

    for x in range(68):
        for z in range(58):
            f = reach(x, z)
            if f < 1:
                k.set(x, 0, z, LOAM if f < 0.9 or (x * 5 + z * 3) % 4 else ROCK)

    # The pitch. along is the way of the ball from one goal line to the other.
    HALFWAY = (ZF - ZC) + R * math.pi / 2
    for y in range(0, 34):
        for z in range(0, ZF + 1):
            if z >= ZC:
                d, along = abs(y - YC), ZF - z if y < YC else 2 * HALFWAY - (ZF - z)
            else:
                d = math.hypot(y - YC, z - ZC)
                along = ZF - ZC + R * math.atan2(ZC - z, YC - y)
            if not 14.6 <= d < 17.6:
                continue
            low = y < YC or y == YC and z % 2
            for x in range(X0, X1 + 1):
                if d < 15.6:
                    a, u = abs(x - MX), along - HALFWAY
                    v = HALFWAY - abs(u)
                    ring = abs(math.hypot(x - MX, u) - 9) < 0.6
                    box = v > 3.4 and (abs(v - 16) < 0.6 and a <= 11 or a == 11 and v < 16.5 or abs(v - 9) < 0.6 and a <= 7 or a == 7 and v < 9.5)
                    line = a <= 17 and (a == 17 and v > 3 or abs(v - 4) < 0.6 or ring or box)
                    if y == YC and z < ZC:
                        block = JOIN
                    elif a in (18, 28) and int(along) % 6 == 2 and x != X0:
                        block = GLOW if low else FROST
                    elif line:
                        block = WHITE if low else 'blue_concrete'
                    elif a > 17:
                        block = 'cut_red_sandstone' if low else 'quartz_bricks'
                    elif low:
                        block = LOAM if int(along / 4) % 2 else 'orange_terracotta'
                    else:
                        block = 'cc:upper_rime' if int(along / 4) % 2 else 'packed_ice'
                elif x in (X0, X1) or d >= 16.6:
                    block = JOIN if y == YC and z < ZC and x % 3 else ('red_sandstone' if x in (X0, X1) else {'terracotta': 5, 'red_terracotta': 1}) if low else ('calcite' if x in (X0, X1) else {'packed_ice_bricks': 4, 'packed_ice': 1})
                else:
                    block = 'red_sandstone' if low else 'calcite'
                k.set(x, y, z, block)
    # Ribs on the back of it.
    for x0 in (X0, X0 + 9, X1 - 10, X1 - 1):
        for y in range(0, 38):
            for z in range(0, ZF - 1):
                d = math.hypot(y - YC, z - ZC) if z < ZC else y - YC if y > YC else 0
                out = 19.7 if z < ZC else 19.7 - 2.2 * (z - ZC) / (ZF - ZC)
                foot = z < ZC and y < YC and z > 1 and d >= 17.4 and z < ZC - 9 and y < 8
                if 17.4 <= d < out or foot and d < 23:
                    for x in (x0, x0 + 1):
                        k.set(x, y, z, 'cc:seam_gneiss' if d < out - 0.9 else SHALE)
    # The score, on the back, in two lights. It reads the same from both sides.
    eight = ('.###.', '#...#', '#...#', '.###.', '#...#', '#...#', '.###.')
    for n, x0 in enumerate((MX - 16, MX + 7)):
        for j, row in enumerate(eight):
            for i, letter in enumerate(row):
                if letter == '#':
                    for a in (0, 1):
                        for b in (0, 1):
                            x, y = x0 + 2 * i + a, YC + 6 - 2 * j + b
                            z = next((z for z in range(0, ZC) if not k.empty(x, y, z)), None)
                            if z is not None:
                                k.set(x, y, z, GLOW if y < YC else FROST)
    for x in (MX - 1, MX, MX + 1):
        for y in (YC - 5, YC - 4, YC - 3, YC + 3, YC + 4, YC + 5):
            z = next(z for z in range(0, ZC) if not k.empty(x, y, z))
            k.set(x, y, z, GLOW if y < YC else FROST)

    # What stands on the lower half and will hang from the upper one.
    for x in (MX - 6, MX + 6):
        k.fill(x, 2, ZF - 4, x, 7, ZF - 4, WHITE).fill(x, 2, ZF - 3, x, 6, ZF - 1, 'iron_bars').fill(x, 2, ZF - 1, x, 2, ZF - 1, 'iron_bars')
    k.fill(MX - 6, 7, ZF - 4, MX + 6, 7, ZF - 4, WHITE).fill(MX - 6, 7, ZF - 3, MX + 6, 7, ZF - 2, 'iron_bars').fill(MX - 6, 2, ZF - 1, MX + 6, 6, ZF - 1, 'iron_bars')
    for s in (-1, 1):
        edge = MX + s * 19
        way = 'west' if s < 0 else 'east'
        for i in range(5):
            a, b = sorted((edge + s * 2 * i, edge + s * (2 * i + 1)))
            if min(a, b) < X0 or max(a, b) > X1:
                break
            k.fill(a, 2, 24, b, 2 + i, ZF - 4, 'cut_red_sandstone' if i % 2 else 'red_sandstone')
            for z in range(24, ZF - 3):
                if z not in (28, 36):
                    k.set(edge + s * (2 * i + 1), 3 + i, z, 'acacia_stairs[facing=%s]' % way)
                else:
                    k.set(edge + s * (2 * i + 1), 3 + i, z, 'red_sandstone_slab[type=bottom]')
        # Lamps for the evening.
        x = MX + s * 26
        k.fill(x, 2, ZF - 1, x, 12, ZF - 1, SHALE)
        for z in range(ZF - 3, ZF + 1):
            k.set(x - s, 13, z, GLOW if z % 2 else 'smooth_stone').set(x - s, 14, z, 'smooth_stone' if z % 2 else GLOW)
            k.set(x, 13, z, SHALE).set(x, 14, z, SHALE)
        # Flags in the corners.
        x = MX + s * 17
        k.fill(x, 2, ZF - 4, x, 5, ZF - 4, 'acacia_fence').set(x - s, 5, ZF - 4, 'orange_wool').set(x - s, 4, ZF - 4, 'orange_wool').set(x - 2 * s, 5, ZF - 4, 'orange_wool')
    # The ladder they put against the wall, which was not long enough.
    for i in range(12):
        y, z = 3 + i, 19 - i * 0.75
        for x in (MX - 2, MX + 2):
            k.soft(x, y, round(z), POST)
        if i % 2:
            k.fill(MX - 1, y, round(z), MX + 1, y, round(z), 'acacia_fence')
    # Under each stand there is a long room. One is for changing and one is for tea.
    for s in (-1, 1):
        x, way = (X0, 'east') if s < 0 else (X1, 'west')
        for z in range(24, ZF - 3):
            if z % 4 == 0:
                k.fill(x, 2, z, x, 6, z, TRIM)
            elif z % 4 in (2, 3) and z not in (34, 35):
                k.set(x, 4, z, 'orange_stained_glass_pane')
        a, b = sorted((x - s, x - 3 * s))
        k.air(a, 2, 26, b, 4, ZF - 6)
        for z in (28, 33, 38, 41):
            k.set(x - 2 * s, 5, z, GLOW)
        for z in range(24, ZF - 3, 6):
            k.fill(x, 8, z, x, 11, z, 'acacia_fence').fill(x - s, 10, z, x - 3 * s, 11, z, 'orange_wool').set(x - 3 * s, 10, z, 'air')
    for n, z in enumerate(z for z in range(27, 42) if z not in (33, 34)):
        locker = n % 6 == 2
        k.set(X0 + 3, 2, z, 'barrel[facing=west]' if locker else 'acacia_stairs[facing=east]')
        for y in (3, 4):
            k.set(X0 + 4, y, z, 'cut_red_sandstone' if locker else ('orange_wool', 'light_blue_wool')[n % 2])
    k.fill(X1 - 3, 2, 27, X1 - 3, 2, 32, 'acacia_slab[type=top]').set(X1 - 3, 2, 27, 'smoker[facing=east,lit=true]').set(X1 - 3, 2, 28, 'crafting_table').set(X1 - 3, 3, 30, 'cake[bites=3]').set(X1 - 3, 3, 31, 'cake[bites=3]').set(X1 - 3, 3, 32, 'candle[candles=3,lit=true]')
    k.fill(X1 - 3, 2, 36, X1 - 3, 3, 40, 'barrel[facing=east]').set(X1 - 1, 2, 27, 'cauldron').set(X1 - 1, 2, 41, 'barrel[facing=up]')

    doubled(k, 2 * YC, 2, 14, keep=lambda x, y, z: math.hypot(y - YC, min(0, z - ZC)) < 14.7 and z < ZF + 1)

    # The ball. The captains cut a door in it.
    phi = (1 + 5 ** 0.5) / 2
    ico = [v for a in (-1, 1) for b in (-phi, phi) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
    BC = (MX, YC, 12)
    for x, y, z in cells((MX - 6, YC - 6, 6, MX + 6, YC + 6, 18), lambda x, y, z: math.dist((x, y, z), BC) <= 5.6):
        v = (x - MX, y - YC, z - BC[2])
        n = math.hypot(*v) or 1
        near = max((v[0] * p[0] + v[1] * p[1] + v[2] * p[2]) / (n * math.hypot(*p)) for p in ico)
        if n > 4.5 or abs(v[1]) > 1:
            k.set(x, y, z, ('black_stained_glass' if v[2] > 3 and abs(v[1]) < 3 else 'black_concrete') if near > 0.925 and n > 4.4 else 'white_wool')
            if abs(v[1]) == 2 and n <= 4.5:
                k.set(x, y, z, 'acacia_planks' if v[1] < 0 else 'pale_oak_planks')
        else:
            k.set(x, y, z, 'air')
    k.air(MX - 6, YC, 11, MX - 4, YC + 1, 12).fill(MX - 5, YC - 1, 11, MX - 5, YC - 1, 12, 'acacia_planks').fill(MX - 4, YC - 1, 11, MX - 4, YC - 1, 12, 'acacia_stairs[facing=west]')
    k.set(MX, 15, 12, 'acacia_slab[type=top]').set(MX, 16, 12, 'candle[candles=3,lit=true]').set(MX, 17, 12, 'pale_oak_slab[type=bottom]')
    k.set(MX, 15, 10, 'acacia_stairs[facing=north]').set(MX, 17, 14, 'pale_oak_stairs[facing=south,half=top]')
    for x, z in ((MX + 3, 11), (MX + 3, 13)):
        k.set(x, YC - 2, z, GLOW).set(x, YC + 2, z, FROST)
    rnd = random.Random(88)
    for i in range(9):
        a = TAU * i / 9
        x, y = MX + 5 * math.cos(a), YC + 5 * math.sin(a)
        for n in range(rnd.randint(4, 9)):
            for z in range(ZC - R - 2, ZC):
                if not k.empty(round(x), round(y), z) and k.empty(round(x), round(y), z + 1):
                    k.set(round(x), round(y), z, SHALE if n % 3 else JOIN)
                    break
            x, y, a = x + math.cos(a), y + 0.8 * math.sin(a), a + rnd.uniform(-0.5, 0.5)

    # The walk to the ball goes along the join.
    GRATE = 'waxed_copper_grate'
    k.fill(8, YC - 1, 7, 28, YC - 1, 8, GRATE).fill(29, YC - 1, 7, 32, YC - 1, 13, GRATE).fill(33, YC - 1, 7, 33, YC - 1, 8, GRATE)
    for x in range(12, 34, 4):
        k.set(x, YC - 2, 7, 'acacia_stairs[facing=north,half=top]')
    k.rail([(10, 9), (28, 9), (28, 14), (33, 14)], YC, 'iron_bars').fill(33, YC, 7, 33, YC, 9, 'iron_bars').set(33, YC, 13, 'iron_bars')
    for x, z in ((28, 14), (28, 9), (20, 9), (12, 9)):
        k.set(x, YC - 1, z, 'smooth_stone')
        for y in range(YC, YC + 16):
            if not k.empty(x, y, z) and y > YC:
                break
            k.set(x, y, z, CHAIN)

    # The chair of the referee stands at the half way line. So it stands on the wall.
    x = MX + 21
    for y in (YC - 1, YC + 1):
        for dx in (-1, 1):
            k.fill(x + dx, y, 7, x + dx, y, 12, 'stripped_acacia_log[axis=z]')
    k.fill(x, YC - 1, 9, x, YC + 1, 9, 'acacia_planks').fill(x - 1, YC, 9, x + 1, YC, 9, 'acacia_planks').fill(x - 1, YC - 1, 13, x + 1, YC + 1, 13, 'acacia_planks').fill(x + 1, YC - 1, 14, x + 1, YC + 1, 16, 'acacia_planks').fill(x + 1, YC, 17, x + 1, YC, 17, 'orange_wool')

    # The stair to the join and the stair to the roof.
    for z in (12, 17, 22, 27, 32):
        k.fill(5, 0, z, 5, min(32, z + 3), z, SHALE).fill(8, 0, z, 8, min(32, z + 3), z, SHALE)
        if z < 27:
            k.fill(1, 0, z, 1, 26 - z, z, SHALE).fill(4, 0, z, 4, 26 - z, z, SHALE)
    for y in (7, 14, 21, 28):
        z = max(12, y - 2)
        for x in (5, 8):
            k.fill(x, y, z, x, y, 32, 'cc:seam_gneiss')
        for z in range(17, 33, 5):
            if z >= y - 2:
                k.fill(5, y, z, 8, y, z, 'cc:seam_gneiss')
    k.fill(1, YC - 1, 7, 9, YC - 1, 11, {'acacia_planks': 1, 'pale_oak_planks': 1}).fill(4, 33, 30, 9, 33, 33, 'pale_oak_planks')
    for x in (1, 5, 8):
        k.fill(x, 0, 7, x, YC - 2, 7, SHALE)
    k.flight(2, 1, 26, 'north', 15, 2, 'acacia_stairs').flight(7, YC, 12, 'south', 18, 2, 'pale_oak_stairs')
    for i in range(18):
        for x in (5, 8):
            k.set(x, YC + i, 12 + i, 'stripped_pale_oak_log[axis=z]').set(x, YC + i + 1, 12 + i, 'pale_oak_fence')
            if i:
                k.set(x, YC + i - 1, 12 + i, 'stripped_pale_oak_log[axis=z]')
        for x in (1, 4):
            if i < 15:
                k.set(x, 1 + i, 26 - i, 'stripped_acacia_log[axis=z]').set(x, 2 + i, 26 - i, 'acacia_fence')
                if i:
                    k.set(x, i, 26 - i, 'stripped_acacia_log[axis=z]')
    k.rail([(9, 10), (9, 11), (8, 11)], YC, 'acacia_fence').rail([(5, 11), (4, 11)], YC, 'acacia_fence').rail([(1, 11), (1, 7), (9, 7)], YC, 'acacia_fence')
    k.rail([(5, 30), (4, 30), (4, 33), (9, 33)], 34, 'pale_oak_fence').set(9, 34, 30, 'pale_oak_fence')

    # Doors of the lower rooms.
    for s in (-1, 1):
        x, way = (X0, 'east') if s < 0 else (X1, 'west')
        k.air(x, 2, 34, x, 4, 35).fill(x, 4, 34, x, 4, 35, TRIM).fill(x, 1, 34, x, 1, 35, 'red_sandstone')
        k.set(x + s, 1, 34, 'red_sandstone_stairs[facing=%s]' % way).set(x + s, 1, 35, 'red_sandstone_stairs[facing=%s]' % way)
    for x in range(X0, X1 + 1):
        k.set(x, 1, ZF + 1, 'red_sandstone_stairs[facing=north]')

    # On the roof: HOME for one side and HOME for the other.
    HOME = (('#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'), ('.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'),
            ('#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'), ('#####', '#....', '#....', '####.', '#....', '#....', '#####'))
    for turned in (False, True):
        for n, letter in enumerate(HOME):
            for j, row in enumerate(letter):
                for i, dot in enumerate(row):
                    if dot == '#':
                        x, y = 12 + 6 * n + i, 41 - j
                        if turned:
                            x, y = 2 * MX - x, 76 - y
                        k.set(x, y, ZF - 1, FROST if turned else GLOW)
    for y in (35, 38, 41):
        k.fill(12, y, ZF - 2, 34, y, ZF - 2, SHALE).fill(2 * MX - 34, y, ZF - 2, 2 * MX - 12, y, ZF - 2, SHALE)
    for x in (12, 17, 23, 29, 34):
        for a in (x, 2 * MX - x):
            k.fill(a, 34, ZF - 2, a, 41, ZF - 2, SHALE).set(a, 34, ZF - 3, 'cc:seam_gneiss').set(a, 34, ZF - 4, 'cc:seam_gneiss').set(a, 35, ZF - 3, 'cc:seam_gneiss')
    # A look down through their penalty spot, and the hatch to their room.
    k.fill(MX - 2, 33, 36, MX + 2, 33, 38, 'light_blue_stained_glass').fill(MX - 2, 31, 36, MX + 2, 32, 38, 'air').rail([(MX - 3, 35), (MX + 3, 35), (MX + 3, 39), (MX - 3, 39), (MX - 3, 35)], 34, 'pale_oak_fence')
    for x in (X0 + 2, X1 - 2):
        k.fill(x, 27, 42, x, 33, 42, 'pale_oak_planks').air(x, 28, 41, x, 34, 41).ladder(x, 41, 28, 33, 'north', back='pale_oak_planks').rail([(x - 1, 41), (x - 1, 42), (x + 1, 42), (x + 1, 41)], 34, 'pale_oak_fence')

    # Where the tickets were torn. Both queues ended at the same window.
    k.fill(14, 1, 52, 19, 1, 55, 'cut_red_sandstone').air(15, 1, 53, 18, 1, 54).fill(15, 0, 53, 18, 0, 54, 'acacia_planks')
    for x in (14, 19):
        for z in (52, 55):
            k.fill(x, 1, z, x, 4, z, POST)
    for x in range(13, 21):
        for z in range(51, 57):
            k.set(x, 5, z, 'orange_wool' if x % 2 else 'white_wool')
            if z in (51, 56):
                k.set(x, 4, z, 'orange_wool' if x % 2 else 'white_wool') if x in (13, 14, 19, 20) or z == 56 else k.set(x, 5, z, 'acacia_slab[type=bottom]' if x % 2 else 'smooth_quartz_slab[type=bottom]')
    k.fill(14, 2, 55, 19, 4, 55, 'acacia_planks').fill(14, 2, 53, 14, 4, 54, 'acacia_planks').air(19, 1, 53, 19, 3, 54).fill(15, 2, 52, 18, 2, 52, 'acacia_slab[type=bottom]')
    k.set(15, 1, 54, 'barrel[facing=up]').set(16, 1, 53, 'acacia_stairs[facing=south]').set(15, 2, 54, 'orange_carpet')
    hung(k, 17, 4, 54, 'lantern[hanging=true]')
    k.path([(21, 53), (30, 51), (MX, 50)], 3, {'red_sandstone': 2, 'terracotta': 1}).path([(3, 27), (6, 40), (13, 51)], 2, {'red_sandstone': 2, 'terracotta': 1})
    amber(k, 58, 1, 54, 6, 2.6)
    amber(k, 5, 1, 45, 7, 3.0)
    k.bench(24, 1, 55, 'south', 4, 'acacia_stairs').crates(50, 1, 53, 5)

    k.stand(MX, 2, ZF - 2, 180, 'parted')
    k.loot(MX, 15, 15, 'north', 'seamline_return_match').loot(X1 - 1, 2, 31, 'north', 'seamline_return_match', 'barrel').loot(X0 + 1, 28, 27, 'south', 'seamline_return_match')
    k.note(20, 1, 52, 'Fixture', 'RETURN MATCH. Lower crew at home. Upper crew at home.', 'Eleven a side. It is the same eleven.', facing='south')
    k.note(X0 + 1, 2, 28, 'Team List', 'Orange: the usual eleven. Blue: the usual eleven. On the bench: the usual eleven.', 'Please do not change shirts at half time. We lost count of who was who the last time. The score was right all the same.', facing='east')
    k.note(X1 - 2, 2, 42, 'Half Time', 'We cut the oranges below. They cut the oranges above. There was one bag.', 'Tea for the upper side goes up the stair and is poured from there. It falls the right way. Nobody knows how.', facing='north')
    k.note(MX - 2, 15, 14, 'The Captains', 'We met in the ball to agree on a replay. I knew what I was going to say. So did I.', 'It stays eight all. The cup is cut in two. Each side gets the half that it had already.', facing='east')
    k.note(X1 - 1, 28, 38, 'Upper Tea Room', 'Wipe your boots. You are standing on our ceiling.', facing='west')
    k.note(32, YC, 13, 'Where The Ball Is', 'It went up from below. It came up from above as well. It stopped at the half way line and nobody would fetch it.', 'It was in nobody\'s half. So nobody was allowed to touch it.', facing='west')
    finish(k)


def draw(c):
    both_of_it(c)
    meeting_hall(c)
    press_works(c)
    shear_camp(c)
    two_plumbs(c)
    return_match(c)
