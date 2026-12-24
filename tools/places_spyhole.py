"""The places of Spyhole (E2). copy_e2.py calls draw(c).

One thought holds them together: this street is what somebody sees through the hole in a front door. What stands in the middle of the view is swollen, what stands at the side of it is small and
leans, and everything that can has one eye open and is looking back. So no place here is a house. They are the things between the gate and the step, each as large as the glass makes it: the
gnome, the postbox, five gates, the milk, the door itself with the street rolled up inside its brass, and an eye where the lawn ought to be. Whoever was sent here went up to look, and in every
place there is somebody left standing who has not finished looking."""

import math

import numpy as np

from craft import BACK, DIRS, LEFT, RIGHT  # noqa: F401
from places_deep import CHAIN, HANGING, Body, Deep, Pose, art, ball, bar, bent, box, join, last, lathe, meet, melt, outline, plate, pockets, ring, rod, sketch, string, turned, waves, words  # noqa: F401

TAU = math.tau
VERGE, TAR, KERB, RIM = 'cc:spyhole_verge', 'cc:spyhole_tarmac', 'cc:spyhole_kerb', 'cc:spyhole_rim_wood'
BRASS = {'gold_block': 5, 'waxed_copper_block': 1}
INK, PAPER = 'black_concrete', 'white_concrete'
LAWN = {VERGE: 8, 'moss_block': 1}


def swell(d, wide, much):
    """How much bigger than at the rim something is, d blocks from the middle of the view."""
    return 1 + (much - 1) * math.exp(-(d / wide) ** 2)


def lawn(k, cx, cz, seed=0.0, keep=None, mow=5):
    """Cut grass, in stripes that bend round the middle of the view."""
    sx, _, sz = k.size
    for x in range(sx):
        for z in range(sz):
            e = min(x, sx - 1 - x, z, sz - 1 - z) + 2.6 * math.sin(x * 0.24 + seed) * math.cos(z * 0.21 + seed) + 1.2 * math.sin((x + z) * 0.43 + seed) - 2.0
            if e > 0 and (keep is None or keep(x, z)) and k.b.grid.get((x, 0, z)) is None:
                r = math.hypot(x - cx, z - cz)
                bend = (x - cx) * (1 + 0.5 * math.exp(-(r / 24) ** 2))
                k.set(x, 0, z, VERGE if math.floor(bend / mow) % 2 else {VERGE: 1, 'grass_block': 3})
    return k


def looker(k, x, y, z, way, mail='iron'):
    """Somebody who was sent to look and is still at it."""
    k.stand(x, y, z, {'south': 0, 'west': 90, 'north': 180, 'east': 270}[way], mail)
    return k


# the front garden


def front_garden(c):
    W, H, D = 74, 70, 78
    b = c.build('spyhole_front_garden', (W, H, D), 'number four. There is no house behind the gate, only the gnome out of its front garden at the size the lens makes him, with one eye shut and the other held '
                'open by a ring. He is hollow, as they are. The people who went to see who was at the door moved into him. His rod goes out over the pond and what hangs at the end of it is not for fish')
    k = Deep(b)
    gx, gz = 38, 27
    face = lambda p: (p[0] - gx, p[1], p[2] - gz)
    # the pond first, and the grass round it
    px, pz = 13, 61
    pond = lambda x, z: math.hypot((x - px) / 9.5, (z - pz) / 7.5) + 0.05 * math.sin(math.atan2(z - pz, x - px) * 5)
    for x in range(W):
        for z in range(D):
            r = pond(x, z)
            if r < 1:
                k.set(x, 0, z, 'water[level=0]')
            elif r < 1.22:
                k.set(x, 0, z, 'stone').set(x, 1, z, {'andesite': 3, 'stone': 2, 'mossy_cobblestone': 2} if (x * 7 + z * 5) % 5 else 'stone_slab[type=bottom]')
    lawn(k, gx, 44, 1.1)
    for x, z in ((8, 58), (17, 64), (11, 65), (15, 57)):
        k.set(x, 1, z, 'lily_pad')

    # him
    parts = {}
    parts['boots'] = lambda p: meet(join(*(melt(rod(face(p), (s * 5.6, 3.2, -3), (s * 6.6, 2.8, 8.5), 4.3, 4.7), rod(face(p), (s * 5.4, 4, -2), (s * 5.4, 9, -2), 4.7), 2.0) for s in (1, -1))), -0.4 - p[1])
    parts['legs'] = lambda p: join(*(rod(face(p), (s * 5.2, 8, -1), (s * 5.0, 15, 0), 5.0) for s in (1, -1)))
    parts['coat'] = lambda p: melt(ball((p[0] - gx, p[1] - 22, p[2] - gz), 13.6, 13.5, 11.8), lathe((p[0] - gx, p[1], (p[2] - gz) * 1.13), [(10.5, 13.8), (13, 13.4), (24, 12.0), (34, 6.5)]), 3.0)
    arm_r = [(11, 29, 1), (17.5, 29, 7), (15, 34, 13), (9.6, 38.6, 14.5)]
    arm_l = [(-11, 26, 1), (-16, 23.2, 7), (-16.6, 23.2, 13), (-15.6, 23.2, 18)]
    parts['arms'] = lambda p: join(string(face(p), bent(arm_r, 4), 4.2, 3.3), string(face(p), bent(arm_l, 4), 4.6, 4.0))
    parts['head'] = lambda p: join(ball((p[0] - gx, p[1] - 38.5, p[2] - gz - 0.5), 8.6, 8.2, 8.2), *(ball((p[0] - gx - s * 8.8, p[1] - 38, p[2] - gz), 1.6, 2.5, 2.2) for s in (1, -1)))
    hat = [(0, 43, -0.6), (0.2, 50, -1.2), (1.8, 57, -3.2), (5.4, 63.5, -6.8)]
    parts['hat'] = lambda p: join(meet(string(face(p), bent(hat, 5), 9.8, 1.1), 43 - p[1]), ring((p[0] - gx, p[1] - 43.6, p[2] - gz + 0.4), 8.6, 1.9))
    blue, red = {'blue_concrete': 30, 'light_blue_terracotta': 1, 'white_terracotta': 1}, {'red_concrete': 26, 'red_terracotta': 3, 'white_terracotta': 1}
    k.lay(parts['legs'], {'brown_terracotta': 6, 'brown_concrete': 2})
    k.lay(parts['coat'], blue)
    k.lay(parts['arms'], blue)
    k.lay(parts['boots'], lambda x, y, z: INK if y < 2 else 'green_terracotta' if y < 4 and (x * 5 + z * 3 + y) % 11 == 0 else {'brown_concrete': 6, 'brown_terracotta': 1})
    k.lay(parts['head'], {'white_terracotta': 9, 'smooth_sandstone': 1})
    k.lay(parts['hat'], red)
    for s, marks in ((1, arm_r), (-1, arm_l)):
        a, e = marks[2], marks[3]
        u = [(e[i] - a[i]) / math.dist(a, e) for i in range(3)]
        end = tuple(gx * (i == 0) + gz * (i == 2) + e[i] for i in range(3))
        k.lay(lambda p: bar(p, tuple(end[i] - u[i] * 3.2 for i in range(3)), tuple(end[i] - u[i] * 1.4 for i in range(3)), 4.6 if s > 0 else 5.2), 'white_wool')
        k.lay(lambda p: ball(tuple(p[i] - end[i] - u[i] * 1.6 for i in range(3)), 3.3 if s > 0 else 3.9), 'white_terracotta')
    # belt, buttons and beard
    k.lay(lambda p: meet(parts['coat'](p) - 0.8, np.abs(p[1] - 19.5) - 1.3), INK)
    k.lay(lambda p: meet(np.maximum(np.abs(p[0] - gx), np.abs(p[1] - 19.5)) - 2.9, 1.2 - np.maximum(np.abs(p[0] - gx), np.abs(p[1] - 19.5)), np.abs(p[2] - gz - 12.6) - 1.0), 'gold_block')
    beard = k.lay(lambda p: melt(string(face(p), [(0, 33.2, 5.0), (0, 27.5, 9.6), (0.6, 20.5, 13.4)], 6.8, 1.0), join(*(string(face(p), [(s * 1.0, 34.6, 9.2), (s * 5, 33.6, 9.0), (s * 8.8, 31, 6.5)], 1.8, 1.0) for s in (1, -1))), 1.0),
                  lambda x, y, z: 'light_gray_concrete' if (x * 3 + round(1.6 * math.sin(y * 0.6))) % 7 == 0 else 'white_concrete')
    k.lay(lambda p: ball((p[0] - gx, p[1] - 37.4, p[2] - gz - 9.6), 2.6, 2.2, 2.6), 'pink_terracotta')
    for s in (1, -1):
        k.paint(k.body(lambda p: parts['head'](p)), 'south', lambda x, y, z: 'pink_terracotta' if math.hypot(x - gx - s * 5.4, y - 37) < 1.5 else None)
    # the eye that is shut, and the brow over it
    for i in range(-3, 4):
        k.paint(k.body(parts['head']), 'south', lambda x, y, z: 'brown_concrete' if x == gx - 4 + i and y == 41 - (abs(i) < 2) else 'white_wool' if x == gx - 4 + i and y == 43 else None)
    # inside him
    skin = lambda p: join(parts['coat'](p), parts['head'](p), parts['hat'](p), parts['legs'](p))
    inner = lambda p: skin(p) + 1.7
    floors = ((13, 'spruce_planks', 20), (21, 'spruce_planks', 30), (31, 'spruce_planks', 36), (37, 'spruce_planks', 43), (44, 'spruce_planks', 52))
    k.cut(lambda p: meet(inner(p), 13.6 - p[1]))
    for y, wood, _ in floors:
        flat = k.body(lambda p: meet(skin(p) + 0.9, np.abs(p[1] - y) - 0.4))
        k.write(flat.m, wood)
    sx, sz = gx + 4, gz - 4
    k.cut(lambda p: meet(inner(p), np.abs(p[0] - sx) - 2.4, np.abs(p[2] - sz) - 2.4, 13.6 - p[1], p[1] - 43.4))
    k.spiral(sx, sz, 13, 37, 'spruce_slab', 'stripped_spruce_log[axis=y]', r=2, turn=0.6)
    # up the leg from a hole in his heel
    lx, lz = gx - 5, gz - 1
    k.cut(lambda p: meet(np.hypot(p[0] - lx, p[2] - lz) - 2.7, 0.6 - p[1], p[1] - 12.6))
    k.cut(lambda p: meet(rod(p, (lx, 2.2, lz - 1), (lx - 0.6, 2.0, lz - 9), 1.9), 0.6 - p[1]))
    k.fill(lx - 2, 1, lz + 1, lx - 2, 15, lz + 1, 'spruce_planks').rungs(lx - 1, lz + 1, 1, 13, 'east', 'spruce_planks').air(lx - 1, 14, lz + 1, lx, 16, lz + 1).air(lx, 13, lz + 1, lx, 13, lz + 1).air(lx - 2, 14, lz + 1, lx - 2, 15, lz + 1)
    k.set(lx + 1, 6, lz - 1, 'light[level=12]')
    # the front door between his boots, with the chain on
    k.fill(gx - 1, 1, gz + 3, gx + 1, 10, gz + 3, 'cc:spyhole_rim_wood').fill(gx - 2, 1, gz + 2, gx + 2, 11, gz + 2, 'brown_terracotta')
    k.door(gx, 1, gz + 3, 'south', 'dark_oak_door').set(gx, 0, gz + 4, KERB).fill(gx - 1, 0, gz + 5, gx + 1, 0, gz + 5, KERB).set(gx, 4, gz + 4, 'gold_block')
    k.fill(gx - 1, 2, gz + 4, gx + 1, 2, gz + 4, 'iron_chain[axis=x]').set(gx - 1, 3, gz + 3, 'glass')
    # kitchen
    k.set(gx - 8, 14, gz - 3, 'smoker[facing=east,lit=true]').set(gx - 8, 14, gz - 2, 'crafting_table').set(gx - 8, 14, gz + 1, 'barrel[facing=up]').set(gx - 8, 15, gz + 1, 'lantern').table(gx - 3, 14, gz + 3, 4, 2, 'spruce', things=('candle[candles=3,lit=true]', 'flower_pot'))
    for x in range(gx - 3, gx + 1):
        k.chair(x, 14, gz + 5, 'north').chair(x, 14, gz + 2, 'south')
    k.fill(gx + 6, 14, gz + 4, gx + 7, 15, gz + 5, 'barrel[facing=west]').set(gx + 8, 14, gz + 2, 'water_cauldron[level=3]')
    # the parlour, and the way down his sleeve
    k.hearth(gx, 22, gz - 9, 'south', 'bricks', w=3, h=4)
    for x in (gx - 5, gx - 3, gx + 9):
        k.chair(x, 22, gz - 4 if x < gx else gz + 1, 'north' if x < gx else 'west')
    k.rug(gx - 6, gz - 5, gx + 1, gz + 3, 22, 'red', edge='yellow')
    k.shelves(gx + 10, 22, gz - 1, 'west', 3, 4).set(gx - 1, 22, gz + 8, 'barrel[facing=up]').set(gx - 1, 23, gz + 8, 'lantern').loot(gx + 6, 22, gz + 7, 'north', kind='barrel')
    sleeve = k.body(lambda p: meet(string(face(p), bent(arm_l, 4), 2.9, 2.7), 21.6 - p[1]))
    k.cut(sleeve)
    k.write(k.body(lambda p: meet(string(face(p), bent(arm_l, 4), 3.6, 3.4), np.abs(p[1] - 21) - 0.4)).m, 'spruce_planks')
    k.air(gx - 12, 22, gz - 1, gx - 8, 24, gz + 2)
    # bunks behind the beard
    k.bed(gx - 5, 32, gz - 2, 'west', 'gray').bed(gx - 5, 32, gz, 'west', 'light_gray').bed(gx - 5, 32, gz + 2, 'west', 'gray').set(gx - 6, 32, gz + 3, 'barrel[facing=up]').set(gx - 6, 33, gz + 3, 'lantern').set(gx - 6, 32, gz - 3, 'barrel[facing=up]')
    k.set(gx + 1, 35, gz + 3, HANGING).set(gx - 2, 29, gz, HANGING).set(gx + 5, 29, gz + 3, HANGING).set(gx - 4, 19, gz, HANGING).set(gx + 5, 19, gz + 2, HANGING)
    # the eye that is open
    ex, ey = gx + 4, 41
    k.cut(lambda p: meet(np.hypot(p[0] - ex, p[1] - ey) - 2.5, gz + 2 - p[2], p[2] - gz - 13))
    zf = max(z for z in range(gz, gz + 14) if any(not k.empty(ex + a, ey + e, z) for a, e in ((3, 0), (0, 3), (3, 1))))
    k.lay(lambda p: ring((p[0] - ex, p[1] - ey, p[2] - zf - 0.6), 3.4, 0.8, 'z'), 'gold_block')
    for a in range(-2, 3):
        for e in range(-2, 3):
            r = math.hypot(a, e)
            if r < 2.6:
                k.set(ex + a, ey + e, zf - (1 if r > 1.9 else 0), 'black_stained_glass' if r < 0.8 else 'cyan_stained_glass' if r < 1.9 else 'white_stained_glass')
    k.chair(ex, 38, zf - 3, 'south', 'spruce_stairs').set(gx - 5, 38, gz + 2, 'barrel[facing=up]').set(gx - 5, 39, gz + 2, 'lantern').fill(gx - 6, 38, gz - 2, gx - 6, 40, gz, 'bookshelf')
    k.note(gx, 38, zf - 3, 'Front Garden', 'No. 4. Gate shut, lawn cut. The door is shut and the chain is on. Whoever answered the bell has not moved since.',
           'There is a stain on the glass of the viewer where somebody pressed their eye. We did not wipe it. We stood by the gate. Nobody told us not to look.',
           'We live in him now. You can sit up here and see the street the way he does. It comes out from the middle at you. You get used to sitting still.', facing='north')
    # up into the hat and round and round it
    k.fill(gx - 2, 38, gz - 5, gx - 2, 47, gz - 5, 'spruce_planks').rungs(gx - 2, gz - 4, 38, 44, 'south', 'spruce_planks')
    k.air(gx - 2, 45, gz - 4, gx - 2, 46, gz - 4)
    at = lambda y, j: float(np.interp(y, [h[1] for h in hat], [h[j] for h in hat]))
    hollow = k.body(inner)
    k.coil(lambda y: (gx + at(y, 0), gz + at(y, 2)), lambda y: 6.6 - (y - 45) * 0.42, 45.5, 55, 5.2, 'spruce_slab', within=hollow)
    k.fill(gx, 54, gz - 5, gx + 3, 54, gz - 2, 'spruce_slab[type=top]')
    k.loot(gx + 2, 55, gz - 4, 'south', kind='barrel').set(gx + 1, 57, gz - 3, 'light[level=12]')
    k.set(gx - 4, 45, gz + 2, 'barrel[facing=up]').set(gx - 4, 46, gz + 2, 'lantern').set(gx + 4, 45, gz + 2, 'barrel[facing=south]').set(gx + 3, 45, gz + 3, 'barrel[facing=up]')
    k.pierce(gx + 1, 54, gz - 2, 'south', 2, 2, 'yellow_stained_glass_pane').pierce(gx, 49, gz - 1, 'east', 2, 2, 'yellow_stained_glass_pane').pierce(gx, 49, gz - 1, 'west', 2, 2, 'yellow_stained_glass_pane')
    for x, y, way in ((gx - 4, 25, 'south'), (gx + 5, 25, 'south'), (gx, 16, 'north'), (gx - 6, 25, 'north'), (gx + 2, 34, 'north'), (gx, 16, 'east')):
        k.pierce(x, y, gz, way, 2, 2, 'orange_stained_glass_pane', back=1)
    # the rod
    hx, hy, hz = gx + arm_l[3][0], 22, gz + arm_l[3][2]
    tip = (px + 1, 29, pz + 2)
    k.lay(lambda p: string(p, [(hx + 4, 19.6, hz - 12), (hx, 21, hz + 1)], 0.9), 'stripped_oak_log[axis=z]')
    k.cut(lambda p: meet(rod(p, (hx, 23.4, hz - 3), (hx - 0.6, 23.4, hz + 8), 1.7), 21.6 - p[1]))
    k.trail([(hx, hy, hz - 1), (hx - 0.5, hy, hz + 5), tip], 1.3, 'bamboo_slab', full='bamboo_planks', clear=3)
    tx, ty, tz = (round(v) for v in tip)
    k.fill(tx - 1, ty - 1, tz - 1, tx + 1, ty - 1, tz + 1, 'bamboo_planks').fill(tx - 1, ty, tz + 1, tx + 1, ty, tz + 1, 'bamboo_fence')
    k.loot(tx + 1, ty, tz, 'west').set(tx - 1, ty, tz, 'lantern')
    k.fill(tx, 3, tz + 1, tx, ty - 2, tz + 1, CHAIN).set(tx, ty - 1, tz + 1, 'bamboo_planks')
    k.ball(tx, 2, tz + 1, 1.5, 'red_concrete').fill(tx - 1, 1, tz, tx + 1, 1, tz + 2, 'white_concrete')
    k.note(tx - 1, ty + 0, tz - 1, 'Bait', 'The pond is a foot deep and there is nothing in it. He is not fishing in the pond.', facing='east')
    # a toadstool, because there is always one
    qx, qz = 60, 40
    k.lay(lambda p: lathe((p[0] - qx, p[1], p[2] - qz), [(0, 3.4), (3, 2.6), (12, 2.4)]), {'white_concrete': 4, 'light_gray_concrete': 1})
    k.lay(lambda p: meet(ball((p[0] - qx, p[1] - 11, p[2] - qz), 9.4, 8.2, 9.4), 11 - p[1]), lambda x, y, z: 'white_concrete' if any(math.dist((x, y, z), (qx + 9 * math.cos(a) * math.cos(e), 11 + 8 * math.sin(e), qz + 9 * math.sin(a) * math.cos(e))) < 2.0
                                                                                                                                   for a, e in ((0.4, 0.5), (1.7, 0.3), (2.6, 0.9), (3.9, 0.4), (5.1, 0.7), (0, 1.5))) else 'red_concrete')
    k.lay(lambda p: meet(np.hypot(p[0] - qx, p[2] - qz) - 8.4, np.abs(p[1] - 10) - 0.4), lambda x, y, z: 'white_wool' if (round(math.degrees(math.atan2(z - qz, x - qx))) // 12) % 2 else 'smooth_quartz', soft=True)
    k.chair(qx - 5, 1, qz + 3, 'east').chair(qx + 4, 1, qz + 4, 'west').set(qx - 1, 7, qz + 6, HANGING)
    # path, gate and fence, large in the middle of the view and small at the side of it
    for i, z in enumerate((36, 41, 47, 54, 61, 67)):
        r = (2.0, 2.6, 3.2, 3.6, 3.0, 2.2)[i]
        k.disc(gx + round(1.5 * math.sin(i * 1.3)), 0, z, r, KERB)
    fz = 72
    x = 4.0
    while x < W - 4:
        s = swell(x - gx, 15, 4.6)
        wide, high = max(1, round(s * 0.75)), round(2.4 * s)
        zz = fz - round(5.0 * (1 - math.exp(-((x - gx) / 26) ** 2)))
        if abs(x + wide / 2 - gx) > 6.4:
            for i in range(wide):
                top = high - round(abs(i - (wide - 1) / 2) * 1.0)
                k.fill(x + i, 1, zz, x + i, top, zz, 'white_concrete')
                k.set(x + i, 0, zz, VERGE)
            for i in range(wide + 2):
                for y in {max(1, round(high * 0.3)), max(1, round(high * 0.7))}:
                    k.soft(x + i, y, zz - 1, 'light_gray_concrete')
        x += wide + 1
    for s in (-1, 1):
        k.fill(gx + s * 6, 0, fz, gx + s * 6 + (s > 0), 14, fz + 1, 'white_concrete').ball(gx + s * 6 + 0.5 * (s > 0), 16, fz + 0.5, 1.8, 'white_concrete')
    for i in range(-5, 6):
        k.fill(gx + i, 1, fz, gx + i, 10 + round(2.4 * math.cos(i * 0.5)), fz, 'white_concrete' if i % 3 else 'light_gray_concrete')
    k.show(words('4', 'gold_block', 1), gx, 5, fz + 1, 'south').set(gx + 4, 6, fz + 1, INK).set(gx + 4, 7, fz + 1, INK)
    looker(k, gx + 9, 1, fz - 2, 'north')
    looker(k, gx - 3, 1, gz + 12, 'north', 'chain')
    # beds along the sides
    for x0, z0, x1, z1 in ((4, 14, 8, 40), (66, 12, 70, 32), (48, 60, 62, 64)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if k.get(x, 0, z) and not k.get(x, 1, z):
                    k.set(x, 0, z, {'coarse_dirt': 2, 'rooted_dirt': 1})
                    if (x * 7 + z * 13) % 5 < 3:
                        k.set(x, 1, z, ('poppy', 'dandelion', 'oxeye_daisy', 'azure_bluet', 'cornflower')[(x // 2 + z // 3) % 5])
    return last(k)


# the corner


def letter(k, o, yaw, pitch, roll, w=5.0, d=3.4, colour=None, stamp='red_concrete', soft=False):
    """An envelope lying somewhere, w and d half its length and width: a border, two lines of writing and a stamp on the side that is up."""
    P = Pose(o, yaw, pitch, roll)
    colour = colour or 'white_concrete'

    def ink(x, y, z):
        a, _, c = P((x, y, z))
        a, c = float(a), float(c)
        if a > w - 2.2 and c < -d + 2.2:
            return stamp
        if max(abs(a) - w, abs(c) - d) > -0.9:
            return 'light_gray_concrete'
        return 'gray_concrete' if -0.6 < c < 0.4 and -2 < a < w - 2 or 1.4 < c < 2.4 and -1 < a < w - 3 else colour
    k.lay(lambda p: box(P(p), w, 0.55, d), ink, soft=soft)
    return k


def postbox_corner(c):
    W, H, D = 66, 66, 64
    b = c.build('spyhole_postbox_corner', (W, H, D), 'the corner with its postbox. In the middle of the view it has swollen until it is as big as a church and its door has come open. The letters inside are ours. '
                'One is still in the slot, half in and half out, and a lamp post leans over from the side to see who it is to')
    k = Deep(b)
    cx, cz = 30, 27
    # pavement and road, bent round it
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, (z - cz) * 1.02)
            e = min(x, W - 1 - x, z, D - 1 - z) + 2.2 * math.sin(x * 0.3) * math.cos(z * 0.26) - 0.8
            if e <= 0:
                continue
            a = math.atan2(z - cz, x - cx)
            if r < 24.5:
                joint = abs((a * 24 / TAU * (1 if r < 12 else 2)) % 1 - 0.5) > 0.5 - 0.35 / max(3, r) * 4 or round(r) % 6 == 0
                k.fill(x, 0, z, x, 1, z, KERB if not joint else {KERB: 1, 'light_gray_concrete': 2})
            elif r < 26:
                k.fill(x, 0, z, x, 1, z, 'polished_andesite')
            else:
                line = abs(r - 32.5) < 0.6 and (a * 32 / TAU) % 1 < 0.55
                k.set(x, 0, z, 'white_concrete' if line else 'yellow_concrete' if 26.9 < r < 27.6 else TAR)
    base = 1
    body = [(0, 13.6), (4, 13.6), (5.4, 12.0), (6.4, 11.4), (10, 13.4), (16, 16.2), (22, 17.4), (29, 16.8), (35, 14.6), (39, 12.4), (43, 11.8)]
    cap = [(42, 15.4), (43, 16.8), (45.4, 16.8), (46.2, 15.4), (48.5, 12.6), (51.5, 8.6), (54, 4.6), (55, 3.4), (56.4, 3.2), (57.4, 1.4)]
    at = lambda p: (p[0] - cx, p[1] - base, p[2] - cz)
    whole = k.lay(lambda p: join(lathe(at(p), body), lathe(at(p), cap), lathe(at(p), [(39.4, 13.2), (40.2, 13.5), (41, 13.2)])), lambda x, y, z: INK if y - base < 5.4 or y - base == 42 else 'red_terracotta' if y - base in (40, 46) else 'red_concrete')
    slim = [(h, r - 1.9) for h, r in body]
    k.cut(lambda p: meet(lathe(at(p), slim), 0.6 - at(p)[1]))
    k.cut(lambda p: lathe(at(p), [(43.6, 11.0), (45.6, 14.0), (48.5, 10.4), (51, 7.0), (53, 3.6)]))
    # the door, off the latch
    leaf = lambda q: meet(lathe(q, body), -lathe(q, [(h, r - 1.5) for h, r in body]), np.abs(q[0]) - 7.2, 6.4 - q[1], q[1] - 26.4, 4 - q[2])
    k.cut(lambda p: meet(np.abs(p[0] - cx) - 7.4, 6.0 - at(p)[1], at(p)[1] - 26.6, 8 - at(p)[2], lathe(at(p), body) - 1.0))
    hinge = (cx - 7.2, base, cz + 13.4)
    P = Pose(hinge, yaw=52)
    swung = k.lay(lambda p: leaf(tuple(v + o for v, o in zip(P(p), (hinge[0] - cx, 0, hinge[2] - cz)))), 'red_concrete')
    for x, y, z in swung.cells():
        q = P((x, y, z))
        u, v = float(q[0]), y - base
        if u > 13.0 or u < 1.0 or v > 25.4 or v < 7.4:
            k.set(x, y, z, 'red_terracotta')
        elif 10.5 < u < 13 and 14 < v < 19:
            k.set(x, y, z, 'black_concrete' if 11.2 < u < 12.4 and 15.4 < v < 17 else 'gold_block')
    k.fill(cx - 7, 6, cz + 9, cx + 7, 6, cz + 14, 'polished_blackstone')
    for i in range(3):
        k.fill(cx - 3 - i, base + 4 - i, cz + 12 + i, cx + 3 + i, base + 4 - i, cz + 15 + i, 'polished_blackstone' if i % 2 else 'polished_deepslate')
        k.fill(cx - 3 - i, 1, cz + 12 + i, cx + 3 + i, base + 4 - i, cz + 13 + i, 'polished_deepslate')
        k.fill(cx - 2 - i, base + 4 - i, cz + 16 + i, cx + 2 + i, base + 4 - i, cz + 16 + i, 'polished_deepslate_stairs[facing=north]')
        k.air(cx - 2 - i, base + 5 - i, cz + 13 + i, cx + 2 + i, base + 9 - i, cz + 17 + i)
    k.fill(cx - 5, base + 1, cz + 19, cx + 5, base + 1, cz + 19, 'polished_deepslate_stairs[facing=north]')
    # inside the foot of it: a floor at the height of the door
    k.write(k.body(lambda p: meet(lathe(at(p), slim), np.abs(at(p)[1] - 3) - 2.4)).m, {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1})
    fy = base + 5
    # the plate with the times and the slot over it
    shell = k.body(lambda p: lathe(at(p), body))
    times, sat = words('17.30', INK), words('12.00', INK)
    k.paint(shell, 'south', lambda x, y, z: (lambda u, v: 'light_gray_concrete' if abs(u) > 9.4 or v in (0, 0) else times(u + 0.5, v - 1 + 0.5) or 'white_concrete')(x - cx, y - base - 27) if abs(x - cx) < 10 and 27 <= y - base <= 33 else None)
    sy = base + 37
    k.cut(lambda p: meet(np.abs(p[0] - cx) - 8.2, np.abs(p[1] - sy) - 2.1, 8 - at(p)[2]))
    for dy, more in ((3, 1.6), (-3, 0.9)):
        k.lay(lambda p: meet(lathe(at(p), [(h, r + more) for h, r in body]), np.abs(p[0] - cx) - 9.4, np.abs(p[1] - sy - dy) - 0.6, 4 - at(p)[2]), INK if dy < 0 else 'red_terracotta')
    hollow = k.body(lambda p: meet(lathe(at(p), slim), 0.6 - at(p)[1]))
    # the heap. All of it is on the left
    rnd = k.rng
    for i in range(46):
        h = i / 46
        a = math.radians(rnd.uniform(118, 236))
        r = rnd.uniform(3.5, 10.2 - 3.4 * h)
        x, z = cx + r * math.cos(a), cz + r * math.sin(a)
        if hollow.has(round(x), fy + 3, round(z)):
            letter(k, (x, fy + 0.4 + h * 9 * min(1, r / 7), z), rnd.uniform(0, 360), rnd.uniform(-16, 16), rnd.uniform(-24, 10), rnd.uniform(3.0, 4.4), rnd.uniform(2.0, 2.8), rnd.choice(('white_concrete', 'white_concrete', 'smooth_sandstone', 'light_blue_concrete', 'brown_terracotta')),
                   rnd.choice(('red_concrete', 'blue_concrete', 'green_concrete')), soft=True)
    # the way up: letters, stuck in the wall one over the other
    r_in = lambda y: float(np.interp(y - base, [h for h, _ in slim], [r for _, r in slim])) - 0.4
    k.coil(lambda y: (cx, cz), r_in, fy + 0.5, sy - 3, 0.72, 'smooth_quartz_slab', within=hollow, turn=-1, deep=3.6)
    for (x, y, z), role in list(k.b.grid.items()):
        if 'smooth_quartz_slab' in k.says(x, y, z):
            a = (math.atan2(z - cz, x - cx) * 12) % 7
            r = math.hypot(x - cx, z - cz)
            if a < 0.8 or r < r_in(y) - 3.0:
                k.set(x, y, z, 'stone_slab[type=%s]' % ('top' if 'type=top' in k.says(x, y, z) else 'bottom'))
            elif 5.2 < a < 6.9 and r_in(y) - 1.9 < r:
                k.set(x, y, z, 'red_concrete_slab[type=%s]' % ('top' if 'type=top' in k.says(x, y, z) else 'bottom'))
    k.air(cx - 2, fy, cz + 4, cx + 6, fy + 4, cz + 13)
    # the ones who posted themselves: benches by the door, a gallery with pigeonholes at the back
    k.bench(cx + 5, fy, cz - 1, 'west', 3).set(cx + 5, fy, cz + 3, 'barrel[facing=up]').set(cx + 5, fy + 1, cz + 3, 'lantern')
    k.note(cx + 3, fy, cz + 6, 'Collection Times', 'Last collection: Mon to Fri 17.30, Sat 12.00. The plate has been repainted so many times the hours are only a feeling.',
           'The slot is wide enough for one letter. We posted our reports through it one at a time. They are all on the left. Nobody has been to collect.', facing='south')
    gy = base + 19
    ring_ = k.body(lambda p: meet(lathe(at(p), slim), np.abs(p[1] - gy) - 0.4, at(p)[2] + 3.2, 3 - np.hypot(p[0] - cx, at(p)[2] + 0.0)))
    for x, y, z in ring_.cells():
        if k.empty(x, y, z) and all(k.empty(x, y + d, z) for d in (-3, -2, -1, 1, 2)):
            k.set(x, y, z, 'spruce_planks')
    for x in range(cx - 11, cx + 12):
        if k.get(x, gy, cz - 4) == 'spruce_planks' and k.empty(x, gy + 1, cz - 4):
            k.set(x, gy + 1, cz - 4, 'spruce_fence')
    for x in range(cx - 7, cx + 8):
        for y in range(gy + 1, gy + 7):
            z = next((z for z in range(cz - 6, cz - 16, -1) if not k.empty(x, y, z)), None)
            if z and k.says(x, y, z).startswith('red'):
                k.set(x, y, z, 'spruce_planks' if (x - cx) % 3 == 0 or (y - gy) % 3 == 0 else 'white_wool' if (x * 5 + y * 3) % 4 == 0 else 'black_wool')
    for x, colour in ((cx - 5, 'brown'), (cx - 2, 'gray'), (cx + 1, 'brown')):
        k.bed(x, gy + 1, cz - 8, 'north', colour)
    k.set(cx - 3, gy + 1, cz - 9, 'barrel[facing=up]').set(cx - 3, gy + 2, cz - 9, 'lantern').loot(cx + 4, gy + 1, cz - 9, 'south', kind='barrel').set(cx + 5, gy + 1, cz - 9, 'lantern')
    # behind the slot: a floor, a round thing that is not ours and the letter that is still in it
    py = sy - 4
    deck = k.body(lambda p: meet(lathe(at(p), slim), np.abs(p[1] - py) - 0.4, 1.5 - at(p)[2]))
    for x, y, z in deck.cells():
        if k.empty(x, y, z) and all(k.empty(x, y - d, z) or k.block(x, y - d, z) for d in (1, 2, 3)):
            k.set(x, y, z, 'spruce_planks')
    for x in range(cx - 13, cx + 14):
        if k.get(x, py, cz + 2) == 'spruce_planks' and k.empty(x, py + 1, cz + 2):
            k.set(x, py + 1, cz + 2, 'spruce_fence')
    letter(k, (cx - 2.4, sy - 1.6, cz + 16.5), 90, 0, 5, 8.6, 4.2, 'white_concrete', 'red_concrete')
    k.fill(cx - 6, sy - 3, cz + 9, cx + 1, sy - 3, cz + 10, 'spruce_slab[type=bottom]').air(cx - 6, sy - 1, cz + 9, cx + 2, sy + 2, cz + 24)
    k.lay(lambda p: ball((p[0] - cx - 5.4, p[1] - sy + 0.6, p[2] - cz - 11.6), 2.9), lambda x, y, z: INK if z > cz + 13.6 and abs(x - cx - 5) < 1 and abs(y - sy) < 1 else 'cyan_concrete' if z > cz + 12.6 and math.hypot(x - cx - 5.4, y - sy + 0.6) < 2.2 else 'white_concrete')
    k.note(cx + 1, py + 1, cz + 7, 'In the Slot', 'One letter at a time. This is the one that is being posted. It has been being posted since we came.', 'The round thing on the right of the slot is not ours. It was here when we climbed up. It is wet and it turns round.', facing='north')
    k.set(cx - 8, py + 1, cz + 5, 'barrel[facing=up]').set(cx - 8, py + 2, cz + 5, 'lantern')
    # and under the lid, where the ones go that came back
    top = base + 42
    k.write(k.body(lambda p: meet(lathe(at(p), [(41, 12.4), (43.4, 12.4)]), np.abs(p[1] - top) - 0.4)).m, 'spruce_planks')
    lx, lz = cx - 5, cz + 3
    k.fill(lx, py, lz + 1, lx, top + 2, lz + 1, 'stripped_spruce_log[axis=y]').set(lx, py + 1, lz - 1, 'air').set(lx - 1, py + 1, lz - 1, 'air').fill(lx - 1, py, lz - 1, lx + 1, py, lz, 'spruce_planks').rungs(lx, lz, py + 1, top, 'north').air(lx, top + 1, lz, lx, top + 2, lz)
    k.fill(lx - 1, py + 1, lz - 2, lx + 1, py + 1, lz - 2, 'spruce_fence').fill(lx - 1, py, lz - 2, lx + 1, py, lz - 2, 'spruce_planks')
    for i, (x, z, yaw) in enumerate(((cx + 5, cz + 3, 20), (cx + 3, cz - 5, 70), (cx - 4, cz - 6, 130), (cx + 6, cz - 1, 95))):
        letter(k, (x, top + 1 + i * 0.4, z), yaw, 6 - i * 4, 4 * i - 6, 3.0, 2.0, ('smooth_sandstone', 'white_concrete', 'light_blue_concrete', 'white_concrete')[i], 'blue_concrete', soft=True)
    k.loot(cx, top + 1, cz - 6, 'south').set(cx + 1, top + 1, cz - 7, 'barrel[facing=up]').set(cx + 1, top + 2, cz - 7, 'lantern')
    k.note(cx - 1, top + 1, cz - 3, 'Returned', 'These came back. Not known at this address. Gone away. No such street.', 'The one with the blue edge is to you. It has been opened and it has been answered. The answer is in the box behind this.', facing='south')
    k.set(cx + 3, top + 6, cz, HANGING).set(cx + 6, base + 32, cz - 4, HANGING).set(cx + 2, gy - 3, cz - 6, HANGING).set(cx, sy + 1, cz + 5, HANGING)
    # what leans over it: the lamp from the right, the bus stop and its shelter from the left, small
    pole = bent([(58, 1, 20), (61.5, 18, 20), (60, 36, 21), (53, 50, 23), (44, 57, 25), (38, 57.5, 26)], 6)
    k.lay(lambda p: string(p, pole, 1.5, 0.9), {'gray_concrete': 4, 'cyan_terracotta': 1})
    k.lay(lambda p: lathe((p[0] - 58, p[1], p[2] - 20), [(0, 3.2), (3, 2.6), (5, 1.6), (6, 2.2), (7, 1.5)]), 'gray_concrete')
    k.lay(lambda p: lathe((p[0] - 36.6, p[1] - 53, p[2] - 26), [(0, 3.6), (1.2, 3.4), (3.2, 1.6), (4.6, 1.0)]), 'gray_concrete')
    k.lay(lambda p: ball((p[0] - 36.6, p[1] - 53.2, p[2] - 26), 2.3, 1.6, 2.3), 'shroomlight')
    k.lay(lambda p: string(p, bent([(6, 1, 44), (4.2, 9, 45), (6.4, 17, 43)], 5), 0.7, 0.6), 'light_gray_concrete')
    k.show(art('#####|#www#|#w#w#|#www#|##w##', {'#': 'blue_concrete', 'w': 'white_concrete'}), 7, 15, 44, 'south')
    for i in range(7):
        h = round(5 + 1.6 * math.sin(i / 6 * math.pi))
        z = 50 + round(2.0 * math.sin(i / 6 * math.pi))
        k.set(8 + i, 0, z - 3, KERB).fill(8 + i, 1, z - 3, 8 + i, h - 1, z - 3, 'glass_pane' if i % 3 else 'light_gray_concrete').fill(8 + i, h, z - 3, 8 + i, h, z, 'light_gray_concrete_slab[type=bottom]')
        if 0 < i < 6:
            k.set(8 + i, 1, z - 2, 'spruce_stairs[facing=north]')
    k.fill(8, 1, 50, 8, 4, 50, 'light_gray_concrete').fill(14, 1, 50, 14, 4, 50, 'light_gray_concrete')
    k.lay(lambda p: lathe((p[0] - 50, p[1], p[2] - 46), [(1, 1.8), (5, 2.4), (5.6, 1.6)]), 'gray_concrete').cells()
    k.set(50, 6, 46, 'iron_trapdoor[half=bottom,open=false,facing=north]').fill(38, 0, 57, 40, 0, 58, 'iron_block')
    looker(k, cx + 11, 2, cz + 19, 'west')
    looker(k, 11, 1, 54, 'east', 'chain')
    return last(k)


# the five gates


def figure(k, x, y, z, s, lean=14):
    """Somebody in plate who is still looking, 7 blocks high for every s. He bends down to a hole that is not there and faces north."""
    P = Pose((x, y, z), yaw=180)
    B = Pose((0, 3.4 * s, 0), pitch=lean)
    q = lambda p: tuple(v / s for v in P(p))
    up = lambda p: tuple(v / s for v in B(P(p)))
    plate_, dark = {'light_gray_concrete': 5, 'iron_block': 1}, 'gray_concrete'
    for a in (-0.62, 0.62):
        k.lay(lambda p: rod(q(p), (a, 0.4, 0), (a * 0.9, 3.4, 0), 0.52, 0.6), plate_)
        k.lay(lambda p: box((q(p)[0] - a, q(p)[1] - 0.25, q(p)[2] - 0.3), 0.55, 0.35, 0.95, 0.2), dark)
    k.lay(lambda p: melt(box((up(p)[0], up(p)[1] - 1.3, up(p)[2]), 1.0, 1.4, 0.62, 0.4), box((up(p)[0], up(p)[1] - 2.2, up(p)[2]), 1.3, 0.5, 0.7, 0.35), 0.3), plate_)
    k.lay(lambda p: box((up(p)[0], up(p)[1] - 0.05, up(p)[2]), 1.05, 0.18, 0.7, 0.1), 'black_concrete')
    k.lay(lambda p: rod(up(p), (-1.45, 2.3, 0), (-1.5, 0.4, 0.2), 0.42), plate_)
    k.lay(lambda p: join(rod(up(p), (1.45, 2.3, 0), (1.9, 2.0, 1.0), 0.42), rod(up(p), (1.9, 2.0, 1.0), (0.9, 3.4, 1.3), 0.38)), plate_)
    head = k.lay(lambda p: ball((up(p)[0], up(p)[1] - 3.6, up(p)[2] - 0.15), 0.86, 0.95, 0.9), plate_)
    k.paint(head, 'north', lambda i, j, l: (lambda a, h: 'black_concrete' if abs(h - 3.7) < 0.75 / s + 0.05 and -0.55 < a < -0.05 else 'white_concrete' if abs(h - 3.7) < 0.75 / s + 0.05 and 0.1 < a < 0.6 else None)(-(i - x) / s, float(up((i, j, l))[1])))
    return k


def gate_row(c):
    W, H, D = 104, 56, 60
    b = c.build('spyhole_gate_row', (W, H, D), 'numbers one to five. The garden gates are here and the paths and the steps, and on every step one of ours who went up to look. The houses are not. Number three stands in the '
                'middle of the view and is as high as a tower, one and five are out at the side of it and you have to stoop')
    k = Deep(b)
    cx = 51
    line = lambda x: 17 + 17 * math.exp(-((x - cx) / 27) ** 2)
    gates = [(10, 4, 2, 6), (26, 9, 4, 15), (cx, 22, 9, 34), (76, 9, 4, 15), (92, 4, 2, 6)]
    # gardens behind, pavement and road in front of the wall
    for x in range(W):
        for z in range(D):
            e = min(x, W - 1 - x, z, D - 1 - z) + 2.4 * math.sin(x * 0.27 + 0.6) * math.cos(z * 0.23) - 1.0
            if e <= 0:
                continue
            f = z - line(x)
            what = None
            if f > 17:
                what = 'white_concrete' if abs(f - 21) < 0.7 and x % 9 < 5 else TAR
            elif f > 15.6:
                what = 'polished_andesite'
            elif f > 0:
                what = 'light_gray_concrete' if x % max(3, round(9 * math.exp(-((x - cx) / 30) ** 2))) == 0 or round(f) % 5 == 0 else KERB
            if what:
                k.set(x, 0, z, what)
    for gx, wide, _, tall in gates:
        ex = cx + (gx - cx) * 0.93
        for z in range(3, round(line(gx)) + 1):
            t = (line(gx) - z) / (line(gx) - 3)
            m = gx + (ex - gx) * t + math.sin(t * 5 + gx) * wide * 0.05
            for x in range(round(m - wide * 0.36), round(m + wide * 0.36) + 1):
                k.set(x, 0, z, {KERB: 3, 'polished_andesite': 1} if (x + z) % 4 else 'light_gray_concrete')
    lawn(k, cx, 10, 0.4, mow=4)

    def pier(x, z, w, h, brick, facing=None):
        """A gatepost with its cap and the foot of its ball."""
        r = w / 2
        k.fill(x - r, 0, z - r, x + r - 0.1, h, z + r - 0.1, brick)
        k.fill(x - r - 0.6, 0, z - r - 0.6, x + r + 0.5, max(1, round(h * 0.06)), z + r + 0.5, 'smooth_stone')
        if w >= 4:
            for y in range(1, round(h)):
                if y // 2 % 2:
                    for a in (-r, r - 0.6):
                        for b_ in (-r, r - 0.6):
                            k.set(x + a, y, z + b_, 'smooth_stone')
        k.fill(x - r - 1, h + 1, z - r - 1, x + r + 0.9, h + max(1, round(w * 0.2)), z + r + 0.9, 'smooth_stone')
        return k
    brick = {'bricks': 7, 'granite': 1, 'terracotta': 1}
    # the wall between the posts, that swoops down from each and up to the next
    ends = [(1, 4)] + [(gx + s * (wide / 2 + w / 2), tall) for gx, wide, w, tall in gates for s in (-1, 1)] + [(W - 2, 4)]
    for (xa, ha), (xb, hb) in list(zip(ends, ends[1:]))[::2]:
        for x in range(round(xa), round(xb) + 1):
            t = min(1.0, max(0.0, (x - xa) / max(1, xb - xa)))
            h = max(2, (ha * (1 - t) ** 2.2 + hb * t ** 2.2) * 0.72)
            deep = 1 + (h > 7) + (h > 14)
            z = round(line(x))
            k.fill(x, 0, z - deep // 2, x, h - 1, z - deep // 2 + deep - 1, brick)
            k.fill(x, h, z - deep // 2 - (deep > 1), x, h, z - deep // 2 + deep - (deep == 1), 'smooth_stone_slab[type=bottom]' if deep == 1 else 'smooth_stone')
    for gx, wide, w, tall in gates:
        z = round(line(gx))
        for s in (-1, 1):
            pier(gx + s * (wide / 2 + w / 2), z, w, tall, brick)
            if w < 9:
                k.ball(gx + s * (wide / 2 + w / 2) - 0.5, tall + max(1, round(w * 0.2)) + w * 0.55 + 0.5, z - 0.5, w * 0.62, {'smooth_stone': 4, 'mossy_cobblestone': 1})
    # one and five, two and four
    for gx, digit, opened in ((10, '1', False), (92, '5', True)):
        z = round(line(gx))
        for i in range(-2, 2):
            k.fill(gx + i, 1, z, gx + i, 5, z, 'white_concrete')
        k.show(words(digit, INK), gx - 0.5, 1, z, 'south')
        if opened:
            k.air(gx - 2, 1, z, gx + 1, 5, z)
            for i in range(4):
                k.fill(gx + 2, 1, z - 1 - i, gx + 2, 5, z - 1 - i, 'white_concrete')
    for gx, digit, wood, opened in ((26, '2', 'warped_planks', False), (76, '4', 'blue_concrete', True)):
        z = round(line(gx))
        P = Pose((gx - 4.5, 0, z), yaw=62 if opened else 0)
        look = words(digit, 'gold_block')

        def leaf(p):
            u, v, w = P(p)
            return meet(np.abs(u - 4.2) - 4.5, 0.6 - v, v - 9.6 - 3.2 * np.sin(np.clip(u / 8.6, 0, 1) * math.pi), np.abs(w) - 0.62)

        def board(x, y, z_):
            u, v, w = (float(q) for q in P((x, y, z_)))
            return ('dark_prismarine' if wood == 'warped_planks' else 'light_blue_concrete') if 2 < v < 3.4 or 9 < v < 10.4 else look(u - 4.2, v - 4) or wood
        k.lay(leaf, board)
        if not opened:
            k.air(gx + 2, 1, z - 1, gx + 3, 3, z + 1)
    # three
    gz = round(line(cx))
    wx, exx = cx - 11 - 4.5, cx + 11 + 4.5
    iron = 'polished_blackstone'
    top = lambda u: 19 + 8 * math.sin(min(1, max(0, u / 11)) * math.pi / 2)
    for s, yaw in ((1, 0), (-1, -68)):
        P = Pose((cx - s * 10.8, 0, gz), yaw=yaw)

        def iron_leaf(p):
            u, v, w = P(p)
            u = u * s
            tall = 19 + 8 * np.sin(np.clip(u / 10.6, 0, 1) * math.pi / 2)
            frame = join(np.abs(u - 0.4) - 0.6, np.abs(u - 10.0) - 0.6, np.abs(v - tall) - 0.7, np.abs(v - 2.4) - 0.6, np.abs(v - 9) - 0.6)
            bars = np.abs((u % 2.4) - 1.2) - 0.35
            curl = join(*(np.abs(np.hypot(u - a, v - h) - r) - 0.5 for a, h, r in ((3.4, 13, 2.2), (7.4, 14, 2.2), (5.2, 18.4, 2.4))))
            spikes = meet(bars, v - tall - 2.4)
            return meet(join(meet(join(frame, curl), v - tall - 0.7), meet(bars, v - 9), meet(spikes, 9 - v, np.where((v > 11) & (v < 21), 1.0, -1.0))), -0.3 - u, u - 10.6, 0.8 - v, np.abs(w) - 0.6)
        k.lay(iron_leaf, lambda x, y, z: 'gold_block' if y > top(abs(float(P((x, y, z))[0]))) + 1.4 else iron)
    for x, digit in ((wx, '3'),):
        k.show(words(digit, INK, 2), x - 0.5, 20, gz + 5, 'south', board=PAPER, rim=1)
    k.fill(wx - 4, 19, gz + 4, wx + 3, 31, gz + 4, brick)
    # the ball on the left is stone and the one on the right is not
    for x, glass in ((wx, False), (exx, True)):
        centre = (x - 0.5, 42.8, gz - 0.5)
        if glass:
            eye = (-0.72, -0.42, -0.55)

            def look_(px, py, pz):
                v = [(px - centre[0]), (py - centre[1]), (pz - centre[2])]
                n = math.sqrt(sum(q * q for q in v)) or 1
                d = sum(q * e for q, e in zip(v, eye)) / n
                return 'black_stained_glass' if d > 0.94 else 'light_blue_stained_glass' if d > 0.80 else 'blue_concrete' if d > 0.75 else 'red_concrete' if d < 0.3 and abs(math.sin(math.atan2(v[2], v[0]) * 5 + py * 0.3)) < 0.12 else 'white_concrete'
            k.lay(lambda p: ball(tuple(p[i] - centre[i] for i in range(3)), 7.0), look_)
        else:
            k.lay(lambda p: ball(tuple(p[i] - centre[i] for i in range(3)), 7.0), {'smooth_stone': 5, 'stone': 2, 'mossy_cobblestone': 1})
        k.cut(lambda p: meet(ball(tuple(p[i] - centre[i] for i in range(3)), 5.4), 39.6 - p[1]))
        k.fill(x - 3.5, 39, gz - 3, x + 2.5, 39, gz + 3, 'spruce_planks')
    # inside the posts
    for x, s in ((wx, 1), (exx, -1)):
        x0, x1, z0, z1 = round(x - 3.5), round(x + 2.5), gz - 3, gz + 3
        k.air(x0, 1, z0, x1, 32, z1).air(x0 + 1, 33, z0 + 1, x1 - 1, 38, z1 - 1)
        for y in (9, 17, 25, 30) if s > 0 else (30,):
            k.fill(x0, y, z0, x1, y, z1, 'spruce_planks')
        for y, zz in ((4, z0 - 1), (13, z0 - 1), (21, z0 - 1)):
            k.fill(x0 + 2, y, zz - 1, x0 + 4, y + 2, zz, 'glass_pane')
            k.fill(x0 + 2, y, zz - 1, x0 + 4, y + 2, zz - 1, 'air')
        inner = x1 + 1 if s > 0 else x0 - 1
        k.air(inner - (s < 0), 1, gz - 1, inner + (s > 0), 3, gz).fill(inner - 1, 0, gz - 1, inner + 1, 0, gz, 'smooth_stone')
        k.air(inner - (s < 0), 31, gz - 1, inner + (s > 0), 34, gz + 1)
    x0, x1, z0, z1 = round(wx - 3.5), round(wx + 2.5), gz - 3, gz + 3
    k.rungs(x0, z1, 1, 30, 'east', 'bricks').set(x0, 31, z1, 'air')
    k.table(x0 + 2, 1, z0 + 1, 3, 2, 'spruce', things=('candle[candles=3,lit=true]', 'flower_pot')).chair(x0 + 2, 1, z0 + 3, 'north').chair(x0 + 4, 1, z0 + 3, 'north').set(x1, 1, z1, 'barrel[facing=up]').set(x1, 2, z1, 'lantern')
    k.bed(x1 - 1, 10, z0, 'east', 'gray').bed(x1 - 1, 10, z0 + 2, 'east', 'light_gray').set(x1, 10, z0 + 1, 'barrel[facing=up]').set(x1, 11, z0 + 1, 'lantern').set(x0, 10, z0, 'barrel[facing=up]')
    k.desk(x0 + 2, 18, z0, 'north', 3, 'spruce').chair(x0 + 3, 18, z0 + 2, 'north').shelves(x1, 18, z0 + 2, 'west', 4, 4).loot(x0, 18, z0, 'east', kind='barrel')
    k.note(x0 + 2, 1, z1 - 1, 'Numbers 1 to 5', 'One at a time we went up each path to see who was at the door. We were told to look and come back and say what we saw.',
           'Number three said there was nobody there. Number four said there was somebody there and they were large. We stopped asking about number five.', facing='north')
    k.set(x0 + 3, 29, gz, HANGING).set(x0 + 3, 24, gz, HANGING).set(x0 + 3, 16, gz, HANGING).set(x0 + 3, 37, gz, HANGING)
    k.set(x1, 26, z0, 'barrel[facing=up]').set(x1, 26, z0 + 1, 'barrel[facing=south]').set(x1, 27, z0, 'lantern')
    # over the gate, with nothing to hold on to
    arch = [(cx - 12, 31), (cx - 8, 33.2), (cx - 4, 35), (cx, 35.6), (cx + 4, 35), (cx + 8, 33.2), (cx + 12, 31)]
    k.trail([(x, y, gz) for x, y in arch], 2.4, 'polished_blackstone_slab', full='polished_blackstone', clear=3)
    for (xa, ya), (xb, yb) in zip(arch, arch[1:]):
        k.lay(lambda p: rod(p, (xa, ya - 3.6, gz), (xb, yb - 3.6, gz), 0.7), iron)
    for x in (cx - 9, cx - 5, cx + 5, cx + 9):
        k.lay(lambda p: meet(np.abs(np.hypot(p[0] - x, p[1] - np.interp(x, [a for a, _ in arch], [h for _, h in arch]) + 2.6) - 1.6) - 0.5, np.abs(p[2] - gz) - 0.6), 'gold_block' if abs(x - cx) > 6 else iron, soft=True)
    k.fill(cx, 31, gz, cx, 33, gz, CHAIN)
    k.lay(lambda p: lathe((p[0] - cx, p[1] - 23.4, p[2] - gz), [(0, 0.8), (1, 2.6), (6, 3.4), (7, 2.0), (8, 0.6)]), lambda x, y, z: iron if y in (24, 30, 31) or (x - cx) * (z - gz) != 0 and abs(x - cx) == abs(z - gz) else 'orange_stained_glass')
    k.fill(cx, 26, gz, cx, 28, gz, 'shroomlight')
    # the post on the right has no rungs any more. From the arch one goes up into the ball
    x0, x1 = round(exx - 3.5), round(exx + 2.5)
    k.rungs(x1, z1, 17, 26, 'west', 'bricks').fill(70, 1, gz - 7, 73, 3, gz - 5, 'oak_leaves')
    k.fill(x0 + 5, 30, z1 - 1, x0 + 5, 40, z1 - 1, 'stripped_spruce_log[axis=y]').rungs(x0 + 4, z1 - 1, 31, 39, 'west').air(x0 + 4, 40, z1 - 1, x0 + 4, 41, z1 - 1)
    k.fill(x0 + 5, 40, z1 - 1, x0 + 5, 41, z1 - 1, 'air')
    k.set(x0, 1, z0, 'barrel[facing=up]').set(x0 + 1, 1, z0, 'barrel[facing=south]').set(x0, 2, z0, 'barrel[facing=east]').set(x1, 1, z0, 'composter').set(x1, 1, z1, 'smithing_table').set(x1, 1, z1 - 1, 'crafting_table').set(x0 + 1, 2, z0, 'lantern').set(x0 + 3, 7, gz, HANGING).set(x0 + 3, 34, gz, 'light[level=12]')
    k.loot(x0 + 4, 40, gz - 2, 'south').set(x0 + 2, 43, gz, 'light[level=14]')
    k.note(x0 + 4, 40, gz, 'Number Three', 'From inside it you can look down on the step. There is nobody at the door. There is no door. There is Ames, from stores, and he is looking.', 'He has been told that he can stop.', facing='west')
    # the steps, and who is on them
    for gx, wide, w, tall in gates:
        ex = round(cx + (gx - cx) * 0.93)
        n = max(1, round(tall / 12))
        for i in range(n):
            r = wide * 0.55 + (n - 1 - i) * 1.4
            k.fill(ex - r, 0, 2, ex + r, 1 + i if n > 1 else 0, 5 + (n - 1 - i) * 2, 'smooth_stone')
        k.set(ex - round(wide * 0.45), n + (n > 1), 3, 'white_concrete' if wide > 10 else 'flower_pot')
    figure(k, cx, 4, 6.5, 2.15)
    for x, z in ((round(cx + (26 - cx) * 0.93), 6), (round(cx + (76 - cx) * 0.93), 6)):
        figure(k, x, 2, z, 0.92)
    looker(k, round(cx + (10 - cx) * 0.93), 1, 5, 'north')
    k.lay(lambda p: lathe((p[0] - cx - 10, p[1], p[2] - 4), [(1, 2.0), (6, 2.0), (8, 1.2), (9.6, 1.0), (10.4, 1.3)]), lambda x, y, z: 'gold_block' if y > 9 else 'white_concrete' if y < 6 else 'glass')
    k.fill(70, 1, 26, 73, 4, 29, 'oak_leaves').fill(28, 1, 26, 31, 4, 29, 'oak_leaves')
    # hedges between the gardens
    for x, z0_, z1_, h in ((18, 4, 17, 3), (35, 4, 23, 5), (67, 4, 23, 5), (84, 4, 17, 3)):
        for z in range(z0_, z1_):
            k.fill(x, 1, z, x + (h > 3), h - (z % 5 == 0), z, 'oak_leaves')
    return last(k)


# the post


BOTTLE = [(0, 6.2), (1, 6.8), (17, 6.8), (19.5, 6.4), (22, 5.0), (25, 3.6), (28.5, 3.3), (29, 3.9), (30.4, 3.9)]


def bottle(k, x, z, y0, milk, cap=None, h=1.0):
    """A pint. milk is how high it stands in it, cap the foil it is shut with."""
    rows = [(a * h, r) for a, r in BOTTLE]
    at = lambda p: (p[0] - x, p[1] - y0, p[2] - z)
    k.lay(lambda p: lathe(at(p), rows), lambda i, j, l: 'white_stained_glass' if j < y0 + 1.5 or j > y0 + 28 * h or 0.5 < math.atan2(l - z, i - x) < 0.8 or -2.6 < math.atan2(l - z, i - x) < -2.4 else 'light_blue_stained_glass')
    k.cut(lambda p: lathe(at(p), [(1.2, rows[1][1] - 1.2)] + [(a, r - 1.25) for a, r in rows[2:]] + [(33 * h, 2.6)]))
    if milk:
        k.lay(lambda p: meet(lathe(at(p), [(1.2, rows[1][1] - 1.2)] + [(a, r - 1.25) for a, r in rows[2:]]), at(p)[1] - milk), 'white_concrete')
    if cap:
        k.lay(lambda p: lathe(at(p), [(29.6 * h, 4.4), (31.2 * h, 4.3), (32.4 * h, 3.4), (33 * h, 2.0)]), cap)
    return k


def post(c):
    W, H, D = 66, 50, 52
    b = c.build('spyhole_post', (W, H, D), 'the camp MFLUX left in the milk. A crate of six stands where the milkman put it down, and four of the six were empty. One has the beds in it, one the store, one the bench and '
                'one the stair. There is a note rolled up in the neck of the fifth and it is not about milk')
    k = Deep(b)
    for x in range(W):
        for z in range(D):
            e = min(x, W - 1 - x, z, D - 1 - z) + 2.2 * math.sin(x * 0.29 + 1.4) * math.cos(z * 0.25) - 0.6
            if e > 0:
                n = (x + (z // 9) * 7) // 14
                k.set(x, 0, z, 'light_gray_concrete' if z % 9 == 0 or (x + (z // 9) * 7) % 14 == 0 else {KERB: 7, 'polished_andesite': 1} if (n * 5 + z // 9 * 3) % 4 else {KERB: 3, 'polished_diorite': 1})
    spots = {'bed': (16, 15), 'store': (32, 15), 'stair': (48, 15), 'full': (16, 33), 'note': (32, 33), 'bench': (48, 33)}
    y0 = 2
    # the crate: wire, bent where it was dropped
    wire = {'light_gray_concrete': 4, 'iron_block': 1}
    x0, x1, z0, z1 = 7, 57, 6, 42
    for y in (2, 9, 16):
        for a, e in (((x0, y, z0), (x1, y, z0)), ((x1, y, z0), (x1, y, z1)), ((x1, y, z1), (x0, y, z1)), ((x0, y, z1), (x0, y, z0))):
            k.line(a, e, wire)
    for x in range(x0, x1 + 1, 5):
        for z in (z0, z1):
            k.fill(x, 0 if x in (x0, x1) else 2, z, x, 16, z, wire)
    for z in range(z0, z1 + 1, 6):
        for x in (x0, x1):
            k.fill(x, 0 if z in (z0, z1) else 2, z, x, 16, z, wire)
    for x in (24, 40):
        k.fill(x, 16, z0, x, 16, z1, wire).fill(x, 2, z0, x, 2, z1, wire)
    k.fill(x0, 16, 24, x1, 16, 24, wire).fill(x0, 1, 24, x1, 1, 24, wire)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if x % 4 == 0 or z % 4 == 0:
                k.soft(x, 1, z, 'iron_bars' if x % 4 and z % 4 else 'light_gray_concrete')
    k.lay(lambda p: string(p, bent([(32, 16, z0), (32, 32, z0 + 1), (32, 42, 14), (32, 45, 24), (32, 42, 34), (32, 32, z1 - 1), (32, 16, z1)], 6), 0.75), wire)
    k.lay(lambda p: bar(p, (32, 45, 18), (32, 45, 30), 1.9), {'red_concrete': 4, 'red_terracotta': 1})
    # six pints
    x, z = spots['full']
    bottle(k, x, z, y0, 24.5, {'gold_block': 6, 'yellow_concrete': 1})
    x, z = spots['note']
    bottle(k, x, z, y0, 0)
    for name in ('bed', 'store', 'stair', 'bench'):
        x, z = spots[name]
        bottle(k, x, z, y0, 0.0, {'store': {'iron_block': 5, 'light_gray_concrete': 1}, 'bench': None, 'bed': None, 'stair': None}[name])
        k.write(k.body(lambda p: meet(np.hypot(p[0] - x, p[2] - z) - 5.7, np.abs(p[1] - 3) - 0.4)).m, 'birch_planks' if name != 'store' else 'white_concrete')
    # the foil that came off the others lies about
    for x, z, r, foil in ((60, 46, 3.4, 'gold_block'), (4, 24, 3.2, 'iron_block')):
        k.disc(x, 1, z, r, foil).disc(x, 2, z, r, foil, inner=r - 1)
    # ways in: a piece out of the glass at the foot of each, and planks between
    for name, way in (('bed', 'south'), ('store', 'south'), ('stair', 'south'), ('note', 'north'), ('bench', 'north')):
        x, z = spots[name]
        dx, dz = DIRS[way]
        for i in range(3, 9):
            for w in (-1, 0, 1):
                k.air(x + w, 4, z + dz * i, x + w, 6 if w == 0 else 5 + 0, z + dz * i)
                if i > 5:
                    k.set(x + w, 3, z + dz * i, 'birch_planks')
    k.fill(12, 3, 23, 52, 3, 25, {'birch_planks': 5, 'spruce_planks': 1}).air(12, 4, 23, 52, 7, 25)
    for x in range(12, 53, 5):
        k.fill(x, 0, 24, x, 2, 24, 'birch_log[axis=y]')
    k.fill(50, 3, 24, 60, 3, 25, 'birch_planks').air(x1, 4, 24, x1, 6, 25)
    k.fill(61, 1, 24, 61, 2, 25, 'birch_planks').set(61, 3, 24, 'birch_slab[type=bottom]').set(61, 3, 25, 'birch_slab[type=bottom]').fill(62, 1, 24, 62, 1, 25, 'birch_planks').fill(62, 2, 24, 62, 2, 25, 'birch_slab[type=bottom]').fill(63, 1, 24, 63, 1, 25, 'birch_slab[type=bottom]')
    k.air(61, 4, 24, 62, 5, 25)
    # beds
    x, z = spots['bed']
    k.bed(x - 3, 4, z - 2, 'west', 'gray').bed(x + 3, 4, z - 2, 'east', 'light_gray').bed(x - 3, 4, z + 1, 'west', 'light_gray').set(x + 4, 4, z + 1, 'barrel[facing=up]').set(x + 4, 5, z + 1, 'lantern').rug(x - 1, z - 3, x + 1, z + 3, 4, 'light_blue')
    k.fill(x - 5, 11, z - 3, x + 5, 11, z + 3, 'birch_slab[type=top]').fill(x - 3, 11, z - 5, x + 3, 11, z + 5, 'birch_slab[type=top]')
    k.fill(x, 4, z - 5, x, 12, z - 5, 'birch_planks').rungs(x, z - 4, 4, 11, 'south', 'birch_planks').air(x, 12, z - 5, x, 13, z - 4)
    k.bed(x - 3, 12, z, 'west', 'white').bed(x + 3, 12, z, 'east', 'gray').set(x - 4, 12, z + 1, 'barrel[facing=up]').set(x - 4, 13, z + 1, 'lantern').set(x, 22, z, 'light[level=12]')
    # the store, still wet at the bottom
    x, z = spots['store']
    k.fill(x - 4, 4, z - 3, x + 4, 5, z - 3, 'barrel[facing=south]').fill(x - 3, 6, z - 3, x + 2, 6, z - 3, 'barrel[facing=up]').fill(x - 5, 4, z - 1, x - 5, 5, z + 1, 'barrel[facing=east]').set(x + 5, 4, z, 'composter').set(x + 5, 4, z + 1, 'barrel[facing=up]').set(x + 5, 5, z + 1, 'lantern')
    k.loot(x + 3, 5, z - 3, 'south', kind='barrel').set(x + 3, 6, z - 3, 'barrel[facing=south]').set(x, 14, z, HANGING).fill(x, 15, z, x, 34, z, CHAIN)
    # the bench
    x, z = spots['bench']
    k.set(x - 3, 4, z + 3, 'smithing_table').set(x - 2, 4, z + 3, 'crafting_table').set(x + 2, 4, z + 3, 'grindstone[face=floor,facing=north]').set(x + 3, 4, z + 3, 'smoker[facing=north,lit=true]').set(x + 5, 4, z, 'barrel[facing=up]').set(x + 5, 5, z, 'lantern').set(x - 5, 4, z, 'cartography_table').chair(x - 2, 4, z + 1, 'south')
    k.fill(x + 3, 5, z + 3, x + 3, 6, z + 3, 'polished_blackstone_wall').line((x + 3, 6, z + 3), (x, 14, z), 'polished_blackstone_wall').fill(x, 14, z, x, 36, z, 'polished_blackstone_wall').set(x, 37, z, 'campfire[lit=true,signal_fire=false]')
    k.shelves(x - 1, 4, z + 5, 'north', 3, 2)
    # the stair, up the neck and out: somebody has to sit up there
    x, z = spots['stair']
    k.fill(x, 4, z, x, 33, z, 'stripped_birch_log[axis=y]')
    inside = k.body(lambda p: lathe((p[0] - x, p[1] - y0, p[2] - z), [(1.2, 5.6)] + [(a, r - 1.2) for a, r in BOTTLE[2:]] + [(34, 2.8)]))
    k.coil(lambda y: (x, z), lambda y: max(2.1, float(np.interp(y - y0, [a for a, _ in BOTTLE], [r for _, r in BOTTLE])) - 1.9), 4.5, 33, 1.2, 'birch_slab', within=inside, deep=2.0)
    k.disc(x, 32, z, 5.6, 'gold_block').disc(x, 33, z, 5.6, 'gold_block', inner=4.7)
    for a in range(-3, 4):
        for e in range(-3, 4):
            if math.hypot(a, e) < 2.7:
                k.air(x + a, 32, z + e, x + a, 35, z + e)
    k.fill(x, 32, z, x, 33, z, 'stripped_birch_log[axis=y]')
    k.coil(lambda y: (x, z), lambda y: 2.1, 29, 33, 1.2 + sum(0.5 / max(0.8, max(2.1, float(np.interp(y / 2 - y0, [a for a, _ in BOTTLE], [r for _, r in BOTTLE])) - 1.9)) for y in range(9, 58)), 'birch_slab', deep=1.4)
    k.chair(x + 4, 33, z, 'east').set(x + 3, 33, z + 3, 'lantern').loot(x - 4, 33, z, 'east').set(x - 3, 33, z + 3, 'barrel[facing=up]')
    k.note(x + 3, 33, z - 3, 'From the Neck', 'You can see the whole street from up here. It is all quite near.', 'We keep a watch for the milkman. The crate is his. There were six full ones when we came and we have put a number on the ones we owe him for.', facing='south')
    # what is rolled up in the fifth
    x, z = spots['note']
    P = Pose((x, 6, z), roll=9, pitch=-6)
    k.lay(lambda p: meet(np.abs(np.hypot(P(p)[0], P(p)[2]) - 2.0) - 0.75, -P(p)[1], P(p)[1] - 36), lambda i, j, l: 'light_gray_concrete' if j % 4 == 0 and 8 < j < 38 and (i + l) % 7 else 'white_concrete')
    k.lay(lambda p: box((p[0] - x - 2, p[1] - 41, p[2] - z - 6), 9.5, 7.4, 0.5), 'white_concrete')
    k.show(words('NOT', INK), x + 2, 42, z + 6, 'south').show(words('IN', INK), x + 2, 35, z + 6, 'south')
    k.rope((x + 1, 40, z + 2), (x + 2, 40, z + 5), 0, 'white_concrete').rope((x + 1, 38, z + 1), (x + 2, 38, z + 5), 0, 'white_concrete')
    k.note(x - 2, 4, z - 3, 'Field Post, E2', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.', 'Do not answer the door. Do not look out of the windows. If you must, look through the viewer and not past it.',
           'We put the card out so that whoever is at the door will think there is nobody in. It has worked on everybody except the one it was meant for.', facing='north')
    k.zone('post', 28, 4, 22, 36, 7, 26).zone('bed', 12, 4, 13, 20, 5, 16).zone('storage', 27, 4, 12, 37, 6, 15).zone('bench', 44, 4, 34, 52, 5, 38)
    looker(k, 62, 1, 12, 'north')
    return last(k)


# the door


def the_lens(c):
    W, H, D = 62, 88, 70
    b = c.build('spyhole_the_lens', (W, H, D), 'the subject: one front door, shut, with its spyhole in it. The brass has grown until a street fits inside, houses and lamps and all, standing on the walls of it with their '
                'chimneys to the middle. On the inside of the door is a strip of hall, and a pair of steps somebody put there to look out')
    k = Deep(b)
    cx, dz = 31, 32
    wood, dark, panel = 'cc:spyhole_rim_wood', 'dark_oak_planks', {'green_concrete': 6, 'green_terracotta': 1}
    half, top = 19, 74
    # the step outside, a strip of hall inside
    for x in range(W):
        for z in range(D):
            e = min(x, W - 1 - x, z, D - 1 - z) + 2.2 * math.sin(x * 0.27 + 0.3) * math.cos(z * 0.24) - 0.8
            if e <= 0:
                continue
            if z > dz + 2:
                k.set(x, 0, z, 'light_gray_concrete' if (x - cx) % 10 == 0 or (z - dz) % 10 == 0 else KERB)
            else:
                a, b_ = (x // 4) % 2, (z // 4) % 2
                k.set(x, 0, z, 'polished_blackstone' if (a + b_) % 2 else 'smooth_quartz')
    k.fill(cx - 17, 1, dz + 3, cx + 17, 1, dz + 13, 'smooth_stone').fill(cx - 17, 2, dz + 3, cx + 17, 2, dz + 8, 'smooth_stone').fill(cx - 17, 1, dz + 14, cx + 17, 1, dz + 14, 'smooth_stone_slab[type=bottom]').fill(cx - 17, 2, dz + 9, cx + 17, 2, dz + 9, 'smooth_stone_slab[type=bottom]')
    # frame and door
    for s in (-1, 1):
        k.fill(cx + s * half - 1, 0, dz - 2, cx + s * half + 1, top + 3, dz + 3, wood)
        k.fill(cx + s * half - 2, 0, dz + 3, cx + s * half + 2, 5, dz + 4, wood)
    k.fill(cx - half - 1, top + 1, dz - 2, cx + half + 1, top + 4, dz + 3, wood).fill(cx - half - 2, top + 5, dz - 3, cx + half + 2, top + 5, dz + 4, wood)
    k.fill(cx - half + 2, 1, dz - 1, cx + half - 2, top, dz + 2, panel)
    for x0, y0, x1, y1 in ((-14, 5, -3, 26), (3, 5, 14, 26), (-14, 60, -3, 70), (3, 60, 14, 70)):
        for z, out in ((dz + 2, 1), (dz - 1, -1)):
            k.fill(cx + x0, y0, z, cx + x1, y1, z, 'air')
            k.fill(cx + x0 + 2, y0 + 2, z, cx + x1 - 2, y1 - 2, z, panel)
            for a, e in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                k.line((cx + a[0], a[1], z), (cx + e[0], e[1], z), 'green_terracotta')
    # letterbox, knob, number and kick plate, all brass
    k.fill(cx - 7, 30, dz + 3, cx + 7, 35, dz + 3, BRASS).air(cx - 5, 31, dz - 2, cx + 5, 34, dz + 3)
    k.lay(lambda p: meet(box(Pose((cx, 34.6, dz + 4), pitch=-38)(p), 5.6, 0.0 + 4.6, 0.6), Pose((cx, 34.6, dz + 4), pitch=-38)(p)[1]), BRASS)
    k.fill(cx - 5, 31, dz, cx + 5, 34, dz + 1, INK)
    k.fill(cx - 6, 29, dz - 2, cx + 6, 29, dz - 2, BRASS).fill(cx - 6, 35, dz - 2, cx + 6, 35, dz - 2, BRASS)
    k.lay(lambda p: join(bar((p[0] - cx - 14, p[1] - 41, p[2] - dz - 2), (0, 0, 0), (0, 0, 3), 1.6), ball((p[0] - cx - 14, p[1] - 41, p[2] - dz - 6), 3.2), bar((p[0] - cx - 14, p[1] - 41, p[2] - dz - 2.6), (0, 0, 0), (0, 0, 0.9), 3.4)), BRASS)
    k.fill(cx - 15, 2, dz + 3, cx + 15, 4, dz + 3, BRASS)
    k.show(words('2', 'gold_block', 1), cx, 62, dz + 3, 'south')
    # inside: the bolt, the chain and the coats
    k.fill(cx - 16, 66, dz - 3, cx - 6, 67, dz - 3, 'iron_block').fill(cx - 18, 65, dz - 3, cx - 17, 68, dz - 3, 'iron_block').fill(cx - 10, 68, dz - 4, cx - 10, 69, dz - 4, 'iron_block')
    for i in range(9):
        x, y = cx + 15 - i * 2.4, 41 - 4.2 * math.sin(i / 8 * math.pi)
        k.lay(lambda p: ring((p[0] - x, p[1] - y, p[2] - dz + 3.0), 1.5, 0.55, 'z' if i % 2 else 'y'), 'gold_block')
    # the hole. It goes right through and out on both sides
    hy, r = 49, 11.5
    ax = lambda p: (p[0] - cx, p[1] - hy, p[2] - dz)
    k.lay(lambda p: bar(ax(p), (0, 0, -13), (0, 0, 13), r), BRASS)
    for z, rr, t in ((3.8, 14.2, 1.0), (-3.8, 14.2, 1.0), (12.6, 13.0, 1.4), (-12.4, 12.6, 1.4), (8, 12.2, 0.8), (-8, 12.2, 0.8)):
        k.lay(lambda p: bar(ax(p), (0, 0, z - t), (0, 0, z + t), rr), 'gold_block')
    k.cut(lambda p: bar(ax(p), (0, 0, -15), (0, 0, 15), r - 1.6))
    # the glass, thick in the middle
    k.lay(lambda p: meet(np.maximum(np.sqrt(ax(p)[0] ** 2 + ax(p)[1] ** 2 + (ax(p)[2] - 6) ** 2) - 13.6, -(np.sqrt(ax(p)[0] ** 2 + ax(p)[1] ** 2 + (ax(p)[2] - 6) ** 2) - 12.3)), 13 - ax(p)[2], np.hypot(ax(p)[0], ax(p)[1]) - r + 0.4),
          lambda x, y, z: 'white_stained_glass' if math.hypot(x - cx + 4, y - hy - 5) < 2.2 else 'light_blue_stained_glass')
    # the street, on the inside of the brass: a road along the bottom, houses all the way round with their roofs to the middle
    walls = ('bricks', 'white_terracotta', 'light_gray_concrete', 'terracotta', 'smooth_sandstone', 'light_blue_terracotta', 'red_terracotta', 'yellow_terracotta')
    roofs = ('red_concrete', 'gray_concrete', 'brown_concrete', 'blue_concrete')
    for n, z in enumerate((-11, -6, -1, 4, 9)):
        for i in range(10):
            a = math.radians(-90 + 36 * i + (18 if n % 2 else 0))
            if abs(math.degrees(a) + 90) < 30 or abs(math.degrees(a) - 270) < 30:
                continue
            u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            m = (n * 3 + i * 5) % 8

            def house(p):
                q = ax(p)
                out = q[0] * u[0] + q[1] * u[1]
                side = q[0] * v[0] + q[1] * v[1]
                deep = np.abs(q[2] - z)
                return meet(out - 10.6, 7.3 - out + np.maximum(0, np.abs(side)) * 0.9 * (out < 8.2), np.abs(side) - 1.5, deep - 1.6)

            def brick(x, y, z_):
                q = (x - cx, y - hy)
                out, side = q[0] * u[0] + q[1] * u[1], q[0] * v[0] + q[1] * v[1]
                return roofs[(m + i) % 4] if out < 8.1 else 'shroomlight' if abs(side) < 0.6 and out > 8.6 and (n + i) % 3 else walls[m]
            k.lay(house, brick, soft=True)
    fy = hy - 9
    for z in range(dz - 13, dz + 13):
        for x in range(cx - 5, cx + 6):
            if math.hypot(x - cx, fy - hy) < r - 0.6 or abs(x - cx) < 4:
                k.set(x, fy, z, 'white_concrete' if x == cx and z % 4 < 2 else TAR if abs(x - cx) < 3 else KERB)
                k.air(x, fy + 1, z, x, fy + 3, z)
    for z in (dz - 8, dz + 1, dz + 8):
        for s in (-1, 1):
            k.set(cx + s * 4, fy + 1, z, 'iron_bars').set(cx + s * 4, fy + 2, z, 'lantern')
    k.note(cx - 3, fy + 1, dz - 9, 'Subject Record', 'Copy E-2. Subject: the spyhole in one front door of D-2. Lens intact. Brass body, glass dome, no thread left.',
           'It has been looked through so often that the glass has taken the shape of the eye. It sees what a looker saw. We keep the door shut so that it cannot be looked at.',
           'The door itself is not here. We checked behind it and there was a hall and in the hall somebody who had been looking out.', facing='north')
    k.loot(cx + 3, fy + 1, dz + 11, 'west').set(cx - 3, fy + 1, dz + 11, 'lantern')
    k.note(cx - 2, fy + 1, dz + 10, 'At the Glass', 'We walked down the street in here. It is eleven houses long and then there is the glass, and on the other side of the glass there is the same street with us on it, coming up to the door.', facing='north')
    # its cover on the inside, swung away
    k.lay(lambda p: bar(ax(p), (0, 15.5, -14.5), (0, 15.5, -13.4), 1.5), 'gold_block')
    k.lay(lambda p: bar(ax(p), (-17, 9, -14.6), (-17, 9, -13.4), 8.6), BRASS)
    k.lay(lambda p: rod(ax(p), (0, 15.5, -14), (-12, 11, -14), 1.1), 'gold_block')
    k.fill(cx - 8, hy + 14, dz - 13, cx + 1, hy + 16, dz - 12, 'gold_block')
    # the steps: a pair, with a shelf at the top. Every tread is a room high, so the crew put rungs between them
    def tread(i):
        return 7 + i * 7, round(dz - 27 + i * 2.35)
    legs = {'birch_planks': 6, 'stripped_birch_log[axis=y]': 1}
    for s in (-1, 1):
        k.lay(lambda p: bar(p, (cx + s * 11.5, 0, dz - 29.5), (cx + s * 9.5, 40.5, dz - 15.6), 1.3), legs)
        k.lay(lambda p: bar(p, (cx + s * 10.5, 0, dz - 4.8), (cx + s * 8.5, 39, dz - 14.5), 1.1), 'red_concrete')
    for y in (10, 24):
        t = y / 39
        z = dz - 4.8 - 9.7 * t
        k.lay(lambda p: bar(p, (cx - 10, y, z), (cx + 10, y, z), 0.8), 'red_concrete')
    for i in range(5):
        y, z = tread(i)
        w = 11 - i * 0.4
        k.fill(cx - w, y - 1, z - 2, cx + w, y - 1, z + 2.4, {'birch_planks': 6, 'stripped_birch_log[axis=x]': 1})
        k.fill(cx - w + 1, y, z + 2.4, cx + w - 1, y, z + 2.4, 'birch_fence')
    k.fill(cx - 10, fy, dz - 19, cx + 10, fy, dz - 13, {'birch_planks': 6, 'stripped_birch_log[axis=x]': 1}).fill(cx - 5, fy, dz - 13, cx + 5, fy, dz - 12, 'birch_planks')
    for i in range(6):
        y, z = tread(i) if i < 5 else (fy + 1, dz - 17)
        low = 1 if i == 0 else tread(i - 1)[0]
        x = cx + (6 if i % 2 else -6)
        zz = round(z - 2) if i < 5 else dz - 19
        k.fill(x, low, zz, x, y - 1, zz, 'stripped_birch_log[axis=y]').rungs(x, zz - 1, low, y - 1, 'north')
        k.set(x, y - 1, zz - 1, 'ladder[facing=north]').air(x, y, zz, x, y + 1, zz)
    for i, things in enumerate(((('barrel[facing=up]', -8), ('barrel[facing=south]', -7), ('lantern', 8)), (('smithing_table', 8), ('crafting_table', 7), ('lantern', -8)), (('barrel[facing=up]', -8), ('lantern', 8)), (('composter', 8), ('lantern', -8)), (('lantern', 7),))):
        y, z = tread(i)
        for what, x in things:
            k.set(cx + x, y, z + 1, what)
    y, z = tread(1)
    k.bed(cx - 4, y, z + 1, 'west', 'gray').bed(cx + 1, y, z + 1, 'east', 'light_gray')
    y, z = tread(3)
    k.bed(cx - 2, y, z + 1, 'west', 'gray').loot(cx - 7, y, z + 1, 'north', kind='barrel')
    k.fill(cx - 10, fy + 1, dz - 19, cx - 7, fy + 1, dz - 19, 'birch_fence').fill(cx + 7, fy + 1, dz - 19, cx + 10, fy + 1, dz - 19, 'birch_fence').fill(cx - 10, fy + 1, dz - 19, cx - 10, fy + 1, dz - 14, 'birch_fence').fill(cx + 10, fy + 1, dz - 19, cx + 10, fy + 1, dz - 14, 'birch_fence').set(cx - 9, fy + 1, dz - 14, 'lantern').set(cx + 9, fy + 1, dz - 14, 'lantern')
    k.fill(cx + 6, fy + 1, dz - 19, cx + 6, fy + 1, dz - 19, 'air')
    # slippers, where whoever it was left them
    for s, a in ((-1, 8), (1, -14)):
        P = Pose((cx + 22 * s * 0.9, 0.6, dz - 16), yaw=a)
        k.lay(lambda p: meet(ball((P(p)[0], P(p)[1], P(p)[2]), 3.2, 3.6, 7.0), -P(p)[1], np.minimum(-0.8 - P(p)[2], P(p)[1] - 0.8)), 'red_wool')
        k.cut(lambda p: meet(ball((P(p)[0], P(p)[1] - 0.6, P(p)[2] + 2.6), 2.4, 4.6, 5.2), 0.9 - p[1]))
        k.lay(lambda p: meet(np.abs(np.hypot(P(p)[0] / 2.8, (P(p)[2] + 2.6) / 5.0) - 1) - 0.18, np.abs(P(p)[1] - 2.0) - 0.8, P(p)[2] - 0.6, -1.4 - P(p)[2]), 'white_wool')
    k.zone('subject', cx - 2, fy + 1, dz - 4, cx + 2, fy + 5, dz + 4)
    looker(k, cx + 6, 3, dz + 7, 'north')
    return last(k)


# the eye


def open_eye(c):
    W, H, D = 94, 48, 74
    b = c.build('spyhole_open_eye', (W, H, D), 'the thin point: an eye lying open in the slope of a front garden, with lids of turf, lashes as high as lamp posts and the hedge for a brow. Behind the pupil it is as it is '
                'behind any other. The street is in there and hangs the wrong way up')
    k = Deep(b)
    cx, tilt = 47, 35
    co, si = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    P = Pose((cx, 11.4, 33), pitch=tilt)

    def hill(x, z):
        m = np if isinstance(x, np.ndarray) or isinstance(z, np.ndarray) else math
        south, north = 21 - 0.70 * (z - 18), 21 - 1.5 * (18 - z)
        low = np.minimum(south, north) if m is np else min(south, north)
        side = 1 - m.fabs((x - cx) / 44) ** 3.4 if m is math else np.maximum(0, 1 - np.abs((x - cx) / 44) ** 3.4)
        side = max(0, side) if m is math else side
        return low * side + 0.7 * m.sin(x * 0.31) * m.cos(z * 0.27)
    for x in range(W):
        for z in range(D):
            e = min(x, W - 1 - x, z, D - 1 - z) + 2.4 * math.sin(x * 0.26 + 2.0) * math.cos(z * 0.22) - 0.8
            if e <= 0:
                continue
            h = max(0, min(int(hill(x, z)), int(e * 2.2)))
            for y in range(h + 1):
                k.set(x, y, z, 'coarse_dirt' if y < h - 2 and (x + y * 3 + z) % 7 == 0 else 'rooted_dirt' if y < h - 1 and (x * 3 + y + z) % 11 == 0 else 'dirt' if y < h else VERGE if math.floor((z + 4 * math.exp(-((x - cx) / 20) ** 2) * (z > 30)) / 4) % 2 else {VERGE: 1, 'grass_block': 3})
    # the eye
    lid = lambda u, much: much * np.maximum(0, 1 - (u / 31.0) ** 2) ** 0.92
    up, low = 15.5, 11.5
    centre = tuple(P.out(0, -28.5, 0))
    far = lambda p: np.sqrt(sum((p[i] - centre[i]) ** 2 for i in range(3)))
    almond = lambda p: (lambda q: np.maximum(-q[2] - lid(q[0], up), q[2] - lid(q[0], low)))(P(p))
    k.cut(lambda p: meet(almond(p), 31.4 - far(p), -P(p)[1] - 9))

    def look(x, y, z):
        u, _, w = (float(v) for v in P((x, y, z)))
        r, a = math.hypot(u, w), math.atan2(w, u)
        if math.hypot(u + 4.4, w + 5.0) < 1.9:
            return 'white_concrete'
        if r < 5.2:
            return 'black_stained_glass' if r > 4.2 else INK
        if r < 12.4:
            ray = math.sin(a * 19 + 1.7 * math.sin(r * 0.8)) + 0.6 * math.sin(a * 7)
            return 'blue_concrete' if r > 11.3 else 'cyan_stained_glass' if ray > 0.5 else 'light_blue_stained_glass' if ray > -0.5 else 'cyan_concrete' if r < 7.4 else 'light_blue_concrete'
        vein = abs(math.sin(a * 9 + 1.4 * math.sin(r * 0.42) + r * 0.05)) < 0.10 and r > 16 + 3 * math.sin(a * 5)
        return 'red_concrete' if vein else 'pink_terracotta' if u < -26 else 'white_concrete'
    k.lay(lambda p: meet(np.abs(far(p) - 30.2) - 1.7, almond(p) - 0.6), look)
    for s, much, r in ((-1, up, 2.7), (1, low, 2.1)):
        marks = [tuple(P.out(u, 1.4 + 0.9 * (1 - (u / 31) ** 2), s * (much * max(0, 1 - (u / 31.0) ** 2) ** 0.92 + 1.0))) for u in range(-32, 33, 2)]
        k.lay(lambda p: string(p, marks, r), lambda x, y, z: 'pink_terracotta' if float(almond((x, y, z))) < -0.2 else VERGE)
    lash = 'black_concrete'
    for i in range(13):
        u = -27 + i * 4.5
        w = -(up * max(0, 1 - (u / 31.0) ** 2) ** 0.92 + 1)
        n = 10 + 7 * math.exp(-((u - 3) / 17) ** 2)
        f = u / 27
        marks = bent([P.out(u, 2, w), P.out(u + f * n * 0.18, 2 + n * 0.42, w - n * 0.42), P.out(u + f * n * 0.46, 2 + n * 0.86, w - n * 0.42), P.out(u + f * n * 0.72, 2 + n * 1.12, w - n * 0.12)], 5)
        k.lay(lambda p: string(p, marks, 1.35, 0.55), lash)
    for i in range(9):
        u = -20 + i * 5
        w = low * max(0, 1 - (u / 31.0) ** 2) ** 0.92 + 1
        f = u / 20
        marks = bent([P.out(u, 1.6, w), P.out(u + f * 1.6, 3.6, w + 3.4), P.out(u + f * 3.4, 5.6, w + 4.6)], 5)
        k.lay(lambda p: string(p, marks, 0.95, 0.5), lash)
    # the hedge is its brow
    for i in range(-26, 27):
        x = cx + i
        z = 9 - round(3.4 * math.cos(i / 26 * 1.35)) + (2 if i > 16 else 0)
        y = int(hill(x, z)) + 1
        k.fill(x, max(1, y - 2), z, x, y + 3 + (abs(i) < 18), z + 3, 'dark_oak_leaves')
        if i % 13 == 0:
            k.fill(x, max(1, y - 2), z + 1, x, y + 2, z + 1, 'dark_oak_log[axis=y]')
    # behind it
    red = {'red_terracotta': 4, 'nether_wart_block': 1, 'red_concrete': 1}
    inside = k.body(lambda p: meet(far(p) - 26.8, 0.6 - p[1], p[1] - hill(p[0] + 0 * p[2], p[2] + 0 * p[0]) + 3.4, np.abs(p[0] - cx) - 21, 9.5 - p[2]))
    k.cut(inside)
    skin = np.zeros(k.size, bool)
    for d, ax in (((1, 0, 0), 0), ((-1, 0, 0), 0), ((0, 1, 0), 1), ((0, 0, 1), 2), ((0, 0, -1), 2)):
        skin |= np.roll(inside.m, d, (0, 1, 2))
    skin &= ~inside.m
    for x, y, z in np.argwhere(skin).tolist():
        if y > 0 and not k.empty(x, y, z) and not k.says(x, y, z).endswith(('glass', 'concrete')):
            street = abs(z - 24) < 2.4 and y > 6
            k.set(x, y, z, TAR if street else KERB if abs(z - 24) < 3.6 and y > 6 else VERGE if y > 9 and abs(z - 24) < 9 else red)
    for x, y, z in inside.cells():
        if y == 1:
            n = waves(x, 0, z, 2.6)
            k.set(x, 0, z, 'white_concrete' if n > 0.45 else 'white_wool' if n > 0.3 else 'light_blue_concrete')
    # the hole of the pupil goes through, and there is water under it
    k.lay(lambda p: meet(np.hypot(P(p)[0], P(p)[2]) - 5.2, far(p) - 30.4, 26.9 - far(p), -P(p)[1] - 9), INK)
    k.cut(lambda p: meet(np.hypot(P(p)[0], P(p)[2]) - 3.6, -P(p)[1] - 14, 1.4 - p[1]))
    px, pz = cx, 27
    for x in range(px - 5, px + 6):
        for z in range(pz - 5, pz + 6):
            if math.hypot(x - px, z - pz) < 4.4:
                k.set(x, 0, z, 'water[level=0]')
    # the street, the wrong way up: roofs, chimneys and lamps point at the floor
    roof = lambda x, z: next((y for y in range(2, 30) if not inside.has(x, y, z)), 2)
    for hx, hz, w, front, wall, tile in ((cx - 13, 16, 3, 1, 'bricks', 'gray_concrete'), (cx - 4, 14, 3, 1, 'white_terracotta', 'red_concrete'), (cx + 6, 14, 3, 1, 'smooth_sandstone', 'brown_concrete'), (cx + 14, 16, 2, 1, 'light_gray_concrete', 'blue_concrete')):
        top = min(roof(hx + a, hz + e) for a in (-w, w) for e in (-2, 2))
        deep = min(6, top - 5)
        for x in range(hx - w, hx + w + 1):
            for z in range(hz - 3, hz + 4):
                k.fill(x, top - deep, z, x, max(top, roof(x, z)), z, wall if not (abs(x - hx) == w and abs(z - hz) == 3) else 'smooth_stone')
        for i in range(w + 1):
            k.fill(hx - w + i, top - deep - 1 - i, hz - 3, hx + w - i, top - deep - 1 - i, hz + 3, tile)
        k.fill(hx - w + 1, top - deep + 1, hz + 3, hx - w + 1, top - deep + 2, hz + 3, 'yellow_stained_glass').fill(hx + w - 1, top - deep + 1, hz + 3, hx + w - 1, top - deep + 2, hz + 3, 'yellow_stained_glass')
        k.set(hx - w + 1, top - deep + 1, hz + 2, 'shroomlight').set(hx + w - 1, top - deep + 1, hz + 2, 'shroomlight')
        k.fill(hx, top - 2, hz + 3, hx, top - 1, hz + 3, tile)
    for x in (cx - 9, cx + 1, cx + 10):
        y = roof(x, 21)
        k.fill(x, y - 4, 21, x, y, 21, 'iron_bars').set(x, y - 5, 21, HANGING)
    y = roof(cx + 7, 27)
    k.lay(lambda p: lathe((p[0] - cx - 8, p[1], p[2] - 27), [(y - 5.6, 0.6), (y - 4.6, 1.9), (y, 1.6)]), lambda i, j, l: 'red_concrete' if j < y - 1 else INK)
    # one of them can be gone into. Its chairs are on the ceiling
    hx, hz = cx - 4, 14
    top = max(y for y in range(4, 24) if k.says(hx, y, hz).startswith('white_terracotta'))
    base_ = min(y for y in range(3, 24) if k.says(hx, y, hz).startswith('white_terracotta'))
    k.air(hx - 2, base_, hz - 2, hx + 2, top - 2, hz + 2).air(hx - 1, base_, hz + 3, hx + 1, base_ + 1, hz + 3).set(hx - 2, base_ + 1, hz + 2, 'shroomlight')
    k.set(hx + 1, top - 2, hz - 1, 'spruce_stairs[facing=west,half=top]').set(hx - 1, top - 2, hz - 1, 'spruce_stairs[facing=east,half=top]').set(hx, top - 2, hz - 1, 'spruce_slab[type=top]')
    k.loot(hx + 1, base_, hz - 2, 'south').set(hx - 2, base_, hz - 2, 'barrel[facing=up]')
    k.note(hx - 1, base_, hz - 2, 'Number Two', 'In an eye the street is the wrong way up. That is how they all work. Something behind it is meant to turn it over again.', 'We have looked behind it. There is only us.', facing='south')
    k.fill(hx, 1, hz + 5, hx, base_ - 1, hz + 5, 'stripped_spruce_log[axis=y]').rungs(hx, hz + 6, 1, base_ - 1, 'south').fill(hx - 1, base_ - 1, hz + 4, hx + 1, base_ - 1, hz + 5, 'spruce_planks').set(hx, base_ - 1, hz + 6, 'ladder[facing=south]').air(hx - 1, base_, hz + 4, hx + 1, base_ + 1, hz + 6)
    # who sleeps in here
    k.bed(cx + 12, 1, 22, 'east', 'gray').bed(cx + 12, 1, 25, 'east', 'light_gray').set(cx + 13, 1, 23, 'barrel[facing=up]').set(cx + 13, 2, 23, 'lantern').table(cx + 9, 1, 30, 3, 2, 'spruce', things=('candle[candles=3,lit=true]', 'flower_pot')).chair(cx + 9, 1, 29, 'south').chair(cx + 11, 1, 32, 'north')
    k.loot(cx - 12, 1, 28, 'east', kind='barrel').set(cx - 12, 1, 27, 'barrel[facing=up]').set(cx - 12, 2, 27, 'lantern')
    # the tear, and the way in behind it
    tx, tz = cx - 32, 41
    k.lay(lambda p: melt(rod(p, tuple(P.out(-30, 1.6, 1)), (tx - 1, 4, tz), 1.3, 2.4), ball((p[0] - tx + 1, p[1] - 2.6, p[2] - tz - 1.4), 4.0, 3.6, 4.2), 2.0), 'light_blue_stained_glass', soft=True)
    k.cut(lambda p: meet(string(p, [(tx + 4, 2.4, tz + 5), (tx + 6, 2.4, tz - 1), (tx + 13, 2.4, 33), (cx - 14, 2.4, 27)], 1.8), 0.6 - p[1]))
    for x in range(tx + 2, tx + 8):
        for z in range(tz - 2, tz + 8):
            if k.empty(x, 1, z) and k.empty(x, 2, z) and k.get(x, 0, z):
                k.set(x, 0, z, 'coarse_dirt')
    for x, z in ((tx + 6, tz - 2), (tx + 12, 33)):
        k.set(x, 2, z, 'light[level=11]')
    # the lawn in front, and the note by it
    fz = 57
    k.zone('thin', cx - 3, 1, fz - 1, cx + 3, 4, fz + 3)
    k.note(cx + 8, 1, fz + 2, 'Thin Place', 'The lawn stops at the lids. Within the lids it is cut a different way. There is a floor of glass at the bottom and the pupil is black.',
           'If you stand on the glass you will be looked at by whatever the copy was made to be looked at by. It is better to look down.', 'It waters on the left when the wind is in the east. There is a way in there for anybody who does not mind getting wet.', facing='south')
    for x, z in ((cx - 12, 63), (cx + 14, 64)):
        k.fill(x, 1, z, x, 5, z, 'iron_bars').set(x, 6, z, 'lantern')
    looker(k, cx - 6, 1, fz + 5, 'north')
    looker(k, cx + 3, 1, fz + 7, 'north', 'chain')
    for x in range(W):
        for z in range(D):
            if (x * 11 + z * 7) % 61 == 0 and k.get(x, 0, z) == 'grass_block' and k.empty(x, 1, z) and z > 48:
                k.set(x, 1, z, 'oxeye_daisy' if x % 2 else 'dandelion')
    return last(k)


# the doorstep


FRONTS = ('bricks', 'white_terracotta', 'light_gray_concrete', 'terracotta', 'smooth_sandstone', 'light_blue_terracotta', 'red_terracotta', 'yellow_terracotta', 'mud_bricks', 'pink_terracotta')
TILES = ('gray_concrete', 'red_terracotta', 'brown_concrete', 'blue_terracotta', 'cyan_terracotta', 'gray_terracotta')


def small_house(k, cx, cz, a, r, y, w, d, h, tilt, n):
    """A house of the street where it bends up round the rim: it looks to the middle and leans away from it. a is where it stands in degrees, r how far out. Returns its pose."""
    t = math.radians(a)
    P = Pose((cx + r * math.cos(t), y, cz + r * math.sin(t)), yaw=math.degrees(math.atan2(-math.cos(t), -math.sin(t))), pitch=-tilt)
    wall, tile = FRONTS[(n * 7 + 3) % 10], TILES[(n * 5 + 1) % 6]

    def body(p):
        u, v, q = P(p)
        return meet(np.abs(u) - w / 2, np.abs(q) - d / 2, -2.5 - v, v - h)

    def roof(p):
        u, v, q = P(p)
        return meet((np.abs(u) + (v - h) * 1.05 - w / 2 - 0.9) * 0.7, h - 0.4 - v, np.abs(q) - d / 2 - 0.6)

    def front(x, y_, z):
        u, v, q = (float(e) for e in P((x, y_, z)))
        if abs(u) < max(0.6, w * 0.1) and -0.5 < v < max(1.8, h * 0.22) and q > 0:
            return ('blue_concrete', 'green_concrete', 'black_concrete', 'red_concrete', 'cyan_concrete')[n % 5]
        for row in (0.42, 0.74):
            if abs(v - h * row) < max(0.6, h * 0.09) and abs(abs(u) - w * 0.27) < max(0.55, w * 0.1):
                return 'shroomlight' if (n * 3 + (u > 0) + (row > 0.5) * 2) % 5 < 2 else 'light_gray_stained_glass' if w > 5 else 'gray_concrete'
        return wall
    k.lay(body, front, soft=True)
    k.lay(roof, tile, soft=True)
    k.lay(lambda p: meet(np.abs(P(p)[0] - w * 0.3) - max(0.5, w * 0.08), np.abs(P(p)[2]) - max(0.5, w * 0.08), h - P(p)[1], P(p)[1] - h - w * 0.62), 'bricks', soft=True)
    return P


def doorstep(c):
    W, H, D = 108, 48, 108
    b = c.build('spyhole_doorstep', (W, H, D), 'the doorstep the visitor stands on. It is the middle of the view: a round step on a crossroads, and the whole street bent up round it like the inside of a bowl, smaller and '
                'closer with every row until there is only painted wood and a ring of brass. Two houses by the north road still have their chain across')
    k = Deep(b)
    c0 = 54.0
    swell_ = lambda r: 1 / (1 - (r / 63.0) ** 2)
    R0, R1 = 31.5, 50.5
    rise = lambda r: 0 if r < R0 else ((r - R0) / (R1 - R0)) ** 1.7 * 15

    def street(dx, dz, r):
        """What of the street lies here: its map, drawn the way the glass shows it."""
        f = swell_(r)
        u, v = dx * f, dz * f
        a, b_ = abs((u + 13) % 26 - 13), abs((v + 13) % 26 - 13)
        d, along = (a, v) if a < b_ else (b_, u)
        if d < 4:
            return 'white_concrete' if d < 0.5 and along % 5 < 2.6 and r < 30 else TAR
        if d < 6:
            return KERB
        if d < 7 and r > 8:
            return {KERB: 1, 'polished_andesite': 1}
        return VERGE if (math.floor(u / 2.5) + math.floor(v / 2.5)) % 2 else {VERGE: 1, 'grass_block': 2}
    way = lambda x, z: 5.6 if z > c0 else 4.4
    for x in range(W):
        for z in range(D):
            dx, dz = x - c0, z - c0
            r = math.hypot(dx, dz)
            if r > R1 + 3.2:
                continue
            road = min(abs(dx), abs(dz)) if max(abs(dx), abs(dz)) > 20 else 99
            wide = 6.4 if abs(dx) < abs(dz) and dz > 0 else 4.4
            what = street(dx, dz, r)
            if road < wide and r > R0 - 3:
                k.set(x, 0, z, 'white_concrete' if road < 0.6 and int(r) % 4 < 2 and wide < 5 else TAR if road < wide - 1.6 else KERB)
                continue
            y = round(rise(min(r, R1)))
            for yy in range(0, y + 1):
                k.set(x, yy, z, what if yy == y else 'dirt' if y - yy < 3 and r < R1 - 2 else KERB if road < wide + 1.2 else 'coarse_dirt' if (x * 3 + yy * 5 + z) % 7 == 0 else 'dirt')
    # the step: worn in two places
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - c0, z - c0)
            if r < 8.6:
                foot = min(math.hypot((x - c0 - s * 1.9) / 1.1, (z - c0 - 0.6) / 2.3) for s in (-1, 1))
                k.set(x, 0, z, 'polished_deepslate' if foot < 1 else 'smooth_stone' if r < 7.4 else 'polished_andesite')
    # the rim: painted wood and the brass it is held in, open where the roads go out
    cxz = lambda p: (p[0] - c0, p[2] - c0)
    gaps = lambda p: np.where(np.abs(cxz(p)[0]) < np.abs(cxz(p)[1]), np.where(cxz(p)[1] > 0, 7.6, 5.6) - np.abs(cxz(p)[0]), 5.6 - np.abs(cxz(p)[1]))
    k.lay(lambda p: meet(np.abs(np.hypot(*cxz(p)) - R1 - 1.8) - 1.5, p[1] - 21.5, np.minimum(gaps(p), 9 - p[1])), lambda x, y, z: RIM if (x * 5 + z * 3 + y) % 9 else 'dark_oak_planks')
    k.lay(lambda p: ring((p[0] - c0, p[1] - 22, p[2] - c0), R1 + 1.4, 1.9), BRASS)
    k.lay(lambda p: meet(np.abs(np.hypot(*cxz(p)) - R1 - 1.8) - 2.0, np.abs(p[1] - 16) - 0.7), BRASS, soft=True)
    # the houses, row behind row
    n = 0
    big = {}
    for a, r, w, d, h, tilt in ((-111, 41, 13, 12, 15, 6), (-69, 41, 13, 12, 15, 6)):
        y = round(rise(r)) - 2
        big[a] = small_house(k, c0, c0, a, r, y, w, d, h, tilt, 0 if a < -90 else 4), y
    rows = ((36.5, 13.5, 8.2, 7.0, 10.0, 12), (43.0, 10.6, 6.6, 5.6, 7.6, 24), (48.6, 7.6, 4.6, 4.0, 5.2, 36))
    for i, (r, step, w, d, h, tilt) in enumerate(rows):
        a = -90 + step / 2
        while a < 270 - step / 4:
            off = min(abs((a - q + 180) % 360 - 180) for q in (0, 90, 180, 270))
            clear = math.degrees(math.asin(min(1, ((8.6 if abs((a - 90 + 180) % 360 - 180) < 45 else 6.4) + w / 2) / r)))
            far = min(abs((a - q + 180) % 360 - 180) for q in (-111, -69))
            if off > clear and far > (21 if i == 0 else 17 if i == 1 else 0):
                small_house(k, c0, c0, a + 1.5 * math.sin(n * 2.1), r, rise(r) - 0.4, w * (0.9 + 0.14 * math.sin(n * 1.7)), d, h * (0.95 + 0.2 * math.sin(n * 2.9)), tilt, n)
            n += 1
            a += step
    # lamps along the inside, bent outwards by the glass
    for i in range(16):
        a = math.radians(i * 22.5 + 11.25)
        x, z = c0 + 32.4 * math.cos(a), c0 + 32.4 * math.sin(a)
        for j in range(6):
            q = 1 + 0.004 * j * j
            k.set(c0 + (x - c0) * q, 1 + j, c0 + (z - c0) * q, 'iron_bars')
        k.set(c0 + (x - c0) * 1.1, 7, c0 + (z - c0) * 1.1, 'gray_concrete').set(c0 + (x - c0) * 1.1, 6, c0 + (z - c0) * 1.1, HANGING).set(c0 + (x - c0) * 1.1, 1, c0 + (z - c0) * 1.1, 'air')
    # the two with the chain across. The left one is ours
    for a, (P, y0) in big.items():
        t = math.radians(a)
        Q = Pose((c0 + 41 * math.cos(t), 0, c0 + 41 * math.sin(t)), yaw=math.degrees(math.atan2(-math.cos(t), -math.sin(t))))
        room = lambda y1, y2, more=0.0: (lambda p: meet(np.abs(Q(p)[0]) - 4.7 + more, np.abs(Q(p)[2]) - 4.3 + more, y1 - 0.4 - p[1], p[1] - y2 - 0.4))
        for y1, y2 in ((1, 5), (7, 11), (13, 18)):
            k.room(lambda p: room(y1, y2, 0.0 if y1 < 13 else 1.2)(p), floor='spruce_planks', wall={'white_terracotta': 4, 'smooth_sandstone': 1} if y1 < 13 else 'spruce_planks')
        lx, lz = (round(v) for v in (Q.out(-3.6, 0, -3.0)[0], Q.out(-3.6, 0, -3.0)[2]))
        k.fill(lx, 1, lz - 1, lx, 14, lz - 1, 'stripped_spruce_log[axis=y]').rungs(lx, lz, 1, 12, 'south').air(lx, 13, lz, lx, 14, lz).fill(lx, 13, lz - 1, lx, 14, lz - 1, 'air')
        if a < -90:
            k.cut(lambda p: meet(np.abs(Q(p)[0]) - 1.1, np.abs(p[1] - 2.0) - 1.4, 3 - Q(p)[2], Q(p)[2] - 11))
            for v in range(3, 11):
                for u in (-1, 0, 1):
                    x, _, z = Q.out(u, 0, v)
                    k.set(x, 0, z, 'smooth_stone')
        put = lambda u, y, v, what: k.set(*(round(e) if i != 1 else y for i, e in enumerate(Q.out(u, 0, v))), what)
        if a < -90:
            put(3, 1, -2, 'barrel[facing=up]'), put(3, 2, -2, 'lantern'), put(3, 1, 0, 'crafting_table'), put(3, 1, 1, 'smoker[facing=west,lit=true]')
            for u, v, wy in ((2, -2, 'east'), (2, 1, 'east')):
                x, _, z = (round(e) for e in Q.out(u, 0, v))
                k.bed(x, 7, z, wy, 'gray')
            put(0, 7, 2, 'barrel[facing=up]'), put(0, 8, 2, 'lantern'), put(1, 13, 1, 'barrel[facing=up]'), put(1, 14, 1, 'lantern')
            x, _, z = (round(e) for e in Q.out(-2, 0, 1))
            k.note(x, 1, z, 'Doorstep Log', 'Somebody has been here. Whoever is on the step is always facing the door and always facing us.', 'We turned our backs to check. When we looked round the chain was off.',
                   'He is small when he is far off. That is when to do it. If you can see his buttons you are too near.', facing='south')
            x, _, z = (round(e) for e in Q.out(3, 0, 3))
            k.loot(x, 7, z, 'north', kind='barrel')
        else:
            put(2, 1, 2, 'barrel[facing=up]'), put(3, 1, 2, 'barrel[facing=up]'), put(3, 2, 2, 'lantern'), put(3, 1, 0, 'composter'), put(2, 7, 2, 'bookshelf'), put(3, 7, 2, 'bookshelf'), put(2, 8, 2, 'lantern')
            x, _, z = (round(e) for e in Q.out(-2, 0, 2))
            k.loot(x, 7, z, 'north', kind='barrel')
            x, _, z = (round(e) for e in Q.out(1, 0, -1))
            k.loot(x, 13, z, 'south').set(x + 1, 13, z, 'lantern')
            x, _, z = (round(e) for e in Q.out(1, 0, 1))
            k.note(x, 13, z, 'The Other Side', 'The door of this one does not open. Somebody inside put the chain on, went out along it and never took it off.', 'You can see the step from the window. You can see it from every window. We counted the windows and then we counted the times he was looking up.', facing='north')
            put(0, 15, 0, 'light[level=10]')
    # the chain, from one gable to the other
    (xa, _, za), (xb, _, zb) = (tuple(big[a][0].out(0, 0, 0)) for a in (-111, -69))
    y1 = 13
    za = round(min(za, zb)) + 1
    marks = [(xa + 3.5, y1, za), (xa + 7.5, y1, za), (c0, y1 - 2.4, za + 1.5), (xb - 7.5, y1, za), (xb - 3.5, y1, za)]
    links = bent(marks, 8)
    k.cut(lambda p: meet(np.abs(p[0] - c0) - (xb - xa) / 2 + 2.6, np.abs(p[2] - za) - 1.3, np.abs(p[1] - y1 - 1.2) - 1.5, 6.4 - np.abs(p[0] - c0)))
    k.trail(marks, 2.6, 'waxed_cut_copper_slab', full='gold_block', clear=3)
    for i in range(3, len(links) - 3, 3):
        (x, y, z), nxt = links[i], links[i + 1]
        k.lay(lambda p: meet(ring((p[0] - x, (p[1] - y + 1.0) * 1.0, p[2] - z), 2.0, 0.6, 'x' if i % 2 else 'y'), p[1] - y + 0.4), 'gold_block', soft=True)
    k.lair((54, 1, 54), (54, 1, 94))
    b = last(k)
    pockets(k, 'oak_leaves', most=6)
    return b


# the bicycle


def bicycle(c):
    W, H, D = 100, 66, 54
    b = c.build('spyhole_bicycle', (W, H, D), 'a bicycle somebody left at the kerb. One wheel of it stands in the middle of the view, so it has become as high as a house, and the other is the size a wheel should be. The lamp '
                'is an eye. Whoever was sent to look at it has moved into the basket, and what is worth having is under the bell')
    k = Deep(b)
    zc, tyre, rimm, frame = 26, 'black_concrete', 'iron_block', {'green_concrete': 6, 'green_terracotta': 1}
    fx, fy, fr = 34, 22.6, 21.0
    rx, ry, rr = 80, 10.6, 9.4
    # two wheels, and how many spokes there is room for
    for x, y, r, thick, n in ((fx, fy, fr, 1.9, 22), (rx, ry, rr, 1.25, 12)):
        for i in range(n):
            a = i * TAU / n
            tip = (x + math.cos(a) * (r - 1), y + math.sin(a) * (r - 1), zc)
            for s in (-1, 1):
                k.lay(lambda p, t=tip, s=s, x=x, y=y: rod(p, (x + math.cos(a + 0.5 * s) * 1.4, y + math.sin(a + 0.5 * s) * 1.4, zc + s * 1.6), t, 0.64), 'light_gray_concrete')
        k.lay(lambda p, x=x, y=y, r=r, t=thick: ring((p[0] - x, p[1] - y, p[2] - zc), r - t * 0.7, t * 0.75, 'z'), rimm)
        k.lay(lambda p, x=x, y=y, r=r, t=thick: np.maximum(ring((p[0] - x, p[1] - y, p[2] - zc), r, t, 'z'), -p[1] - 0.4), tyre)
        k.lay(lambda p, x=x, y=y, t=thick: bar(p, (x, y, zc - 4.6), (x, y, zc + 4.6), 1.1 + t * 0.5), rimm)
    # the frame: a spine that comes down from the high wheel to the low one, a fork at each end
    crown = (fx + 2.6, fy + fr + 4.0, zc)
    for s in (-1, 1):
        k.lay(lambda p, s=s: string(p, [(fx, fy, zc + s * 3.8), (fx + 1.2, fy + fr * 0.7, zc + s * 3.8), (crown[0], crown[1] - 1, zc + s * 3.4), crown], 1.15), frame)
        k.lay(lambda p, s=s: string(p, [(rx, ry, zc + s * 3.4), (rx - 6, ry + 10.5, zc + s * 3.2), (rx - 12, ry + 15, zc)], 1.0), frame)
        k.lay(lambda p, s=s: rod(p, (rx, ry, zc + s * 3.4), (58, 11, zc + s * 1.4), 0.95), frame)
    spine = [(crown[0] + 1, crown[1] - 0.6, zc), (46, 44.6, zc), (56, 37.4, zc), (rx - 12, ry + 15, zc)]
    k.lay(lambda p: string(p, spine, 1.7), frame)
    k.lay(lambda p: string(p, [(42, 43.6, zc), (50, 26, zc), (58, 11, zc)], 1.4), frame)
    k.lay(lambda p: string(p, [(56, 37.6, zc), (57.6, 22, zc), (58, 11, zc)], 1.3), frame)
    # the chain wheel, the pedals and the chain
    k.wheel(58, 11, zc + 3, 5, 'z', rimm, rimm, teeth=14, tooth=rimm)
    k.lay(lambda p: join(np.maximum(np.abs(np.hypot(p[0] - 58, p[1] - 11) - 6.0) - 0.5, np.abs(p[2] - zc - 3) - 0.5) + 40 * (p[0] > 58.5), rod(p, (58, 17, zc + 3), (rx, 13.4, zc + 3), 0.55), rod(p, (58, 5, zc + 3), (rx, 7.8, zc + 3), 0.55)), 'polished_blackstone')
    k.lay(lambda p: join(rod(p, (58, 11, zc + 4), (54, 3.4, zc + 5.4), 0.9), rod(p, (58, 11, zc - 3), (62, 18.6, zc - 5), 0.9)), rimm)
    for x, y, z in ((54, 2.6, zc + 8.4), (62, 19.4, zc - 8)):
        k.lay(lambda p, q=(x, y, z): box(tuple(v - w for v, w in zip(p, q)), 3.0, 0.8, 3.0, 0.3), tyre)
        k.lay(lambda p, q=(x, y, z): np.maximum(box(tuple(v - w for v, w in zip(p, q)), 3.0, 0.8, 3.0, 0.3), 2.0 - np.abs(p[0] - x)), 'orange_concrete')
    k.lay(lambda p: string(p, [(58, 8, zc - 1.6), (61, 0, zc - 9.5), (66, 0, zc - 9.5)], 0.95), rimm)
    # mudguards. The hind one is the way up
    for x, y, r, a0, a1 in ((rx, ry, rr + 3.6, 35, 185), (fx, fy, fr + 3.8, 20, 118)):
        k.lay(lambda p, x=x, y=y, r=r, a0=a0, a1=a1: np.maximum(np.maximum(np.abs(np.hypot(p[0] - x, p[1] - y) - r) - 0.75, np.abs(p[2] - zc) - 2.6), np.where((np.degrees(np.arctan2(p[1] - y, p[0] - x)) % 360 >= a0) & (np.degrees(np.arctan2(p[1] - y, p[0] - x)) % 360 <= a1), -1.0, 1.0)), frame)
    # the saddle
    k.lay(lambda p: join(ball((p[0] - 58.5, p[1] - 47, p[2] - zc), 5.2, 2.2, 5.4), ball((p[0] - 52.5, p[1] - 46.8, p[2] - zc), 6.6, 1.7, 2.7)), {'brown_terracotta': 6, 'terracotta': 1})
    k.lay(lambda p: join(rod(p, (56, 37, zc), (56.6, 45.4, zc), 1.1), *[rod(p, (58.5, 45.6, zc + s * 3), (58.5, 41.6, zc + s * 3), 0.7) for s in (-1, 1)], np.maximum(np.abs(p[1] - 41.6) - 0.6, np.maximum(np.abs(p[2] - zc) - 3.4, np.abs(p[0] - 58) - 1))), rimm)
    # the bars, the bell, the lamp and the basket
    top = (crown[0] + 0.4, crown[1] + 6.2, zc)
    k.lay(lambda p: rod(p, crown, top, 1.5), rimm)
    for s in (-1, 1):
        k.lay(lambda p, s=s: string(p, [top, (top[0] - 2, top[1] + 0.6, zc + s * 7), (top[0] + 2, top[1], zc + s * 14), (top[0] + 9, top[1] - 0.6, zc + s * 17.5)], 1.5), rimm)
        k.lay(lambda p, s=s: rod(p, (top[0] + 3, top[1], zc + s * 15), (top[0] + 10, top[1] - 0.6, zc + s * 18), 2.0), tyre)
    bz = zc + 9
    bx, by = round(top[0]) - 1, round(top[1]) + 2
    dome = k.lay(lambda p: np.maximum(ball((p[0] - bx, p[1] - by, p[2] - bz), 5.4, 5.6, 5.4), by - 0.5 - p[1]), BRASS)
    k.lay(lambda p: ball((p[0] - bx, p[1] - by - 5.6, p[2] - bz), 1.3), BRASS)
    k.lay(lambda p: rod(p, (bx - 4, by + 0.6, bz + 5), (bx + 4, by + 1.4, bz + 7.6), 0.8), rimm)
    k.lay(lambda p: np.maximum(np.hypot(p[0] - bx, p[2] - bz) - 5.6, np.abs(p[1] - by + 1) - 0.6), rimm)
    k.room(lambda p: np.maximum(ball((p[0] - bx, p[1] - by, p[2] - bz), 4.2, 4.4, 4.2), by - 0.5 - p[1]))
    # the lamp looks back
    lx, ly = fx - 5, fy + fr + 11.6
    k.lay(lambda p: join(bar(p, (lx - 5, ly, zc), (lx + 2, ly, zc), 4.8, 3.0), rod(p, (lx, ly, zc), crown, 1.0)), rimm)
    k.lay(lambda p: bar(p, (lx - 5.6, ly, zc), (lx - 4.6, ly, zc), 4.0), PAPER)
    k.lay(lambda p: np.maximum(np.abs(p[0] - lx + 5.4) - 0.6, np.hypot(p[1] - ly, p[2] - zc) - 2.4), 'light_blue_concrete')
    k.lay(lambda p: np.maximum(np.abs(p[0] - lx + 5.4) - 0.6, np.hypot(p[1] - ly, p[2] - zc) - 1.2), INK)
    k.set(lx - 6, ly + 1, zc - 1, PAPER)
    # the basket hangs in front of it, over the wheel
    qx0, qx1, qy, qz = 6, 22, 40, 9
    cane = {'bamboo_mosaic': 5, 'stripped_bamboo_block[axis=y]': 1}
    k.fill(qx0 + 1, qy, zc - qz + 1, qx1 - 1, qy, zc + qz - 1, 'bamboo_mosaic')
    for y in range(qy, qy + 10):
        out = (y - qy) // 5
        for x in range(qx0 - out, qx1 + out + 1):
            for z in range(zc - qz - out, zc + qz + out + 1):
                if x in (qx0 - out, qx1 + out) or z in (zc - qz - out, zc + qz + out):
                    k.set(x, y, z, 'stripped_bamboo_block[axis=y]' if y in (qy, qy + 9) else 'bamboo_mosaic' if (x + z + y) % 4 else 'bamboo_planks')
    k.lay(lambda p: join(*[string(p, [(qx1 + 1, qy + 8, zc + s * 6), (30, qy + 9, zc + s * 4.6), (crown[0], crown[1] + 1, zc + s * 1.6)], 0.9) for s in (-1, 1)]), rimm, soft=True)
    k.lay(lambda p: join(*[string(p, [(qx1 - 4, qy, zc + s * 5), (28, 34, zc + s * 4.4), (fx, fy + 1, zc + s * 4.6)], 0.8) for s in (-1, 1)]), rimm, soft=True)
    # shopping, and a life among it
    k.lay(lambda p: ball((p[0] - 12, p[1] - qy - 4, p[2] - zc + 5), 6.2, 3.8, 3.4), {'packed_mud': 3, 'brown_terracotta': 1, 'terracotta': 2})
    k.room((8, qy + 1, zc - 7, 16, qy + 3, zc - 4), within=k.body(lambda p: ball((p[0] - 12, p[1] - qy - 4, p[2] - zc + 5), 5.0, 2.8, 2.4)), wall='smooth_sandstone', roof='smooth_sandstone')
    k.pierce(12, qy + 1, zc - 4, 'south', w=2, h=2, far=4)
    k.bed(9, qy + 1, zc - 6, 'west', 'white') if k.empty(9, qy + 1, zc - 6) and k.empty(8, qy + 1, zc - 6) else k.bed(12, qy + 1, zc - 6, 'west', 'white')
    k.set(14, qy + 1, zc - 6, 'lantern')
    for x, z in ((18, zc + 5), (13, zc + 6)):
        k.lay(lambda p, x=x, z=z: lathe((p[0] - x, p[1] - qy - 1, p[2] - z), [(0, 2.3), (6, 2.3), (8.4, 1.1), (10.6, 1.1)]), 'white_stained_glass')
    k.bed(8, qy + 1, zc + 3, 'west', 'light_blue').set(8, qy + 1, zc + 1, 'barrel[facing=up]').set(8, qy + 2, zc + 1, 'lantern').loot(8, qy + 1, zc + 6, 'east', kind='barrel').table(16, qy + 1, zc, 2, 2, 'bamboo', things=('white_candle[candles=2,lit=true]', None, None, 'flower_pot')).chair(15, qy + 1, zc, 'west', 'bamboo_stairs').set(19, qy + 1, zc - 5, 'crafting_table')
    k.note(20, qy + 1, zc - 1, 'In the Basket', 'It has been at the kerb since we came. Nobody has come back for it. The loaf is still warm.', 'From the front wheel to the back one is forty of our steps going and nine coming.', facing='west')
    # the way up: rungs behind the hind wheel, over the guard, up the spine, over the saddle to the bars
    gx = rx + 12
    k.fill(gx, 1, zc, gx, 17, zc, rimm).rungs(gx + 1, zc, 1, 17, 'east', rimm).air(gx + 1, 18, zc, gx + 1, 20, zc)
    # the guard and the spine as one walk: what is too steep gets a step
    tops = {x: max((y for y in range(12, 46) if k.block(x, y, zc)), default=0) for x in range(65, gx + 1)}
    tops[gx] = 17
    want = dict(tops)
    for _ in range(14):
        for x in range(65, gx):
            want[x], want[x + 1] = max(want[x], want[x + 1] - 1), max(want[x + 1], want[x] - 1)
    for x, y in want.items():
        for z in (zc - 1, zc, zc + 1):
            for q in range(tops[x], y + 1):
                k.set(x, q, z, 'green_concrete')
            k.air(x, y + 1, z, x, y + 3, z)
    sy = want[65] + 1
    k.fill(63, sy - 1, zc, 63, 48, zc, rimm).air(62, 49, zc - 1, 64, 51, zc + 1).rungs(64, zc, sy, 48, 'east', rimm).fill(64, sy - 1, zc - 1, 64, sy - 1, zc + 1, 'green_concrete')
    # from the nose of the saddle to the stem, up to the bars and along one of them to the bell
    for x in range(40, 48):
        y = max((y for y in range(40, 50) if k.block(x, y, zc)), default=46)
        k.fill(x, y, zc - 1, x, y, zc + 1, 'green_concrete').air(x, y + 1, zc - 1, x, y + 3, zc + 1)
    y0 = max(y for y in range(40, 50) if k.block(41, y, zc)) + 1
    k.fill(39, y0 - 1, zc, 39, 55, zc, rimm).rungs(40, zc, y0, 55, 'east', rimm).air(40, 56, zc, 40, 58, zc)
    for z in range(zc, bz):
        x = round(top[0] - 2 * min(1, (z - zc) / 7))
        k.fill(x - 1, 55, z, x + 1, 55, z, rimm).air(x - 1, 56, z, x + 2, 58, z)
    k.fill(37, 55, zc, 39, 55, zc, rimm).pierce(bx, by, bz - 3, 'north', w=2, h=2, far=5)
    k.loot(bx + 1, by, bz + 2, 'north').set(bx - 2, by, bz + 1, 'lantern')
    k.note(bx - 2, by, bz - 1, 'Under the Bell', 'Please do not ring it while anybody is in here.', 'It was rung once. Everybody in the street came to their door. They are all still there.', facing='east')
    # and along the carrier to the basket
    k.trail([(41, y0, zc + 2), (38, y0 + 0.5, zc + 5), (30, 49, zc + 6), (24, 50, zc + 6), (22, 50, zc + 6)], 1.9, 'bamboo_slab', full='bamboo_planks', clear=3)
    k.air(21, 41, zc + 6, 21, 52, zc + 6).rungs(21, zc + 6, 41, 49, 'west', 'bamboo_planks')
    # the kerb, the lamp post it is not leaning on and one who is still looking
    for x in range(W):
        for z in range(zc + 13, zc + 16):
            if 3 < x < W - 4:
                k.set(x, 0, z, KERB)
        for z in range(zc + 16, D - 3):
            if 3 < x < W - 4 and k.empty(x, 0, z):
                k.set(x, 0, z, TAR)
    looker(k, 57, 50, zc, 'west')
    looker(k, 48, 1, zc + 10, 'north', 'chain')
    k.note(46, 1, zc + 11, 'Bicycle', 'One bicycle, green. Front wheel, forty two across. Hind wheel, nineteen. We measured both of them twice.', 'Do not walk round to the front of it. It has a lamp there and the lamp turns.', facing='north')
    lawn(k, fx, zc, 0.6)
    return last(k)


def draw(c):
    front_garden(c)
    postbox_corner(c)
    gate_row(c)
    post(c)
    the_lens(c)
    open_eye(c)
    doorstep(c)
    bicycle(c)
