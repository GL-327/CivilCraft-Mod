"""The places of Flashbulb (E4). copy_e4.py calls draw(c).

One thought holds them together: in one four-hundredth of a second there are only two things, what the light hit and what it did not. Whatever stood in the way has gone and what it threw has
stayed. So a place here is either a shadow that has got up and is lived in, black and flat and a few steps thick, or a piece of the flash itself: the dish, the spent bulbs, the burst. Nothing
in this copy has a middle tone except what people brought with them.

The ground at y 0 is never glare or umbra, because every flash lays those again. Shadows on the ground are black concrete, which counts as shade for whoever stands on it."""

import math

import numpy as np

import craft
from craft import BACK, DIRS, LEFT, RIGHT  # noqa: F401
from places_deep import CHAIN, GLOWS, HANGING, Body, Deep, Pose, art, ball, bar, bent, box, join, last, lathe, meet, melt, outline, plate, pockets, ring, rod, sketch, string, turned, waves, words  # noqa: F401

GLOWS['flashbulb_halo'] = 5
TAU = math.tau
UMBRA, BLEACH, HALO = 'cc:flashbulb_umbra', 'cc:flashbulb_bleach', 'cc:flashbulb_halo'
BLACK, WHITE, RED = 'black_concrete', 'white_concrete', 'red_concrete'
SHADE = {UMBRA: 5, BLACK: 3}
GROUND = {BLEACH: 5, WHITE: 2}
BRASS = {'waxed_exposed_copper': 1}


def white(k, seed=0.0, keep=None, rim=1.4):
    """The washed out ground round a place, with a ragged rim."""
    sx, _, sz = k.size
    for x in range(sx):
        for z in range(sz):
            e = min(x, sx - 1 - x, z, sz - 1 - z) + 2.4 * math.sin(x * 0.27 + seed) * math.cos(z * 0.23 + seed * 1.7) + 1.1 * math.sin((x + z) * 0.41 + seed) - rim
            if e > 0 and (keep is None or keep(x, z)) and k.b.grid.get((x, 0, z)) is None:
                k.set(x, 0, z, GROUND)
    return k


def thrown(k, body, way, slope, block, soft=False, foot=0):
    """The shadow a body throws on the ground: every cell of it falls along way (degrees) by slope for each block of its height."""
    dx, dz = math.cos(math.radians(way)) * slope, math.sin(math.radians(way)) * slope
    q = np.argwhere(body.m).astype(float)
    done = set()
    for part in (0.0, 0.5):
        xs = np.floor(q[:, 0] + (q[:, 1] - foot + part) * dx + 0.5).astype(int)
        zs = np.floor(q[:, 2] + (q[:, 1] - foot + part) * dz + 0.5).astype(int)
        done |= set(zip(xs.tolist(), zs.tolist()))
    for x, z in done:
        if 0 <= x < k.size[0] and 0 <= z < k.size[2] and (not soft or k.empty(x, 0, z)):
            k.set(x, 0, z, block)
    return done


def on_ground(k, look, x, z, way, block=None):
    """Print on the ground, its foot towards somebody who stands on the side way of it."""
    dx, dz = DIRS[RIGHT[BACK[way]]]
    ux, uz = DIRS[BACK[way]]
    for i in range(look.wide):
        for j in range(look.high):
            what = look(i + 0.5 - look.wide / 2, j + 0.5)
            if what:
                u = i - (look.wide - 1) / 2
                k.set(math.floor(x + dx * u + ux * j + 0.5), 0, math.floor(z + dz * u + uz * j + 0.5), block or what)
    return k


def eyes(k, x, y, z, way='south'):
    """Two small red points somewhere in the black."""
    rx, rz = DIRS[RIGHT[way]]
    return k.set(x, y, z, RED).set(x + rx * 2, y, z + rz * 2, RED)


# the survey line


def survey(c):
    W, H, D = 92, 60, 92
    b = c.build('flashbulb_survey', (W, H, D), 'the instrument of the survey, on its three legs, with every shadow it has thrown drawn on the ground round it. The newest is black and the oldest is nearly gone. They '
                'plotted five. There are six, and the sixth has a hat. The way up is the plumb line')
    k = Deep(b)
    cx, cz = 46, 46
    wood, rail = {'stripped_birch_wood': 3, 'birch_planks': 1}, 'waxed_weathered_copper'
    feet = [(cx + math.cos(math.radians(a)) * 17, cz + math.sin(math.radians(a)) * 17, a) for a in (90, 210, 330)]
    # three legs, each two rails and the slats between them
    legs = None
    for fx, fz, a in feet:
        ux, uz = -math.sin(math.radians(a)), math.cos(math.radians(a))
        tx, tz = cx + math.cos(math.radians(a)) * 4.4, cz + math.sin(math.radians(a)) * 4.4
        rule = lambda p, f=(fx, fz), t=(tx, tz), u=(ux, uz): join(*[rod(p, (f[0] + s * u[0] * 0.6, 3, f[1] + s * u[1] * 0.6), (t[0] + s * u[0] * 3.0, 35, t[1] + s * u[1] * 3.0), 1.05, 1.15) for s in (-1, 1)],
                                                                  *[rod(p, tuple(f0 + (t0 - f0) * q - s0 * w for f0, t0, s0, w in zip((f[0], 3, f[1]), (t[0], 35, t[1]), (u[0], 0, u[1]), (3.0 * q,) * 3)),
                                                                        tuple(f0 + (t0 - f0) * q + s0 * w for f0, t0, s0, w in zip((f[0], 3, f[1]), (t[0], 35, t[1]), (u[0], 0, u[1]), (3.0 * q,) * 3)), 0.7) for q in (0.3, 0.5, 0.7, 0.88)])
        one = k.lay(rule, wood)
        shoe = k.lay(lambda p, f=(fx, fz), t=(tx, tz): bar(p, (f[0] + (f[0] - t[0]) * 0.09, 0, f[1] + (f[1] - t[1]) * 0.09), (f[0] + (t[0] - f[0]) * 0.1, 6.2, f[1] + (t[1] - f[1]) * 0.1), 0.8, 2.3), 'waxed_copper_block')
        legs = (legs | one | shoe) if legs else (one | shoe)
    # the head of it
    up = lambda p, y: (p[0] - cx, p[1] - y, p[2] - cz)
    plate_ = k.lay(lambda p: lathe(up(p, 34), [(0, 5.4), (1, 8.2), (2.4, 8.2)]), wood)
    k.lay(lambda p: join(*[bar(p, (cx + math.cos(a) * 5.6, 36, cz + math.sin(a) * 5.6), (cx + math.cos(a) * 5.6, 39.6, cz + math.sin(a) * 5.6), 1.4) for a in (0.5, 2.6, 4.7)]), 'waxed_copper_block')
    drum = k.lay(lambda p: lathe(up(p, 38), [(0, 6.0), (1.4, 9.0), (6.4, 9.0), (6.5, 10.6), (7.6, 10.6)]), 'gray_concrete')
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - cz)
            if 9.2 < r < 11:
                a = math.degrees(math.atan2(z - cz, x - cx)) % 360
                k.set(x, 45, z, BLACK if a % 15 < 5.2 else WHITE)
    k.lay(lambda p: np.maximum(np.abs(np.hypot(p[0] - cx, p[2] - cz) - 9.2) - 0.7, np.abs(p[1] - 41.5) - 0.4), 'waxed_copper_block')
    ty = 53
    # two arms that hold the tube, and the wheel with the upright angle on it
    arms = k.lay(lambda p: join(*[np.maximum(np.maximum(np.abs(p[0] - cx - s * 6.6) - 1.3, np.abs(p[2] - cz) - (5.2 - 0.36 * (p[1] - 45))), np.abs(p[1] - 50) - 5) for s in (-1, 1)]), 'gray_concrete')
    k.lay(lambda p: bar(p, (cx - 9.4, ty, cz), (cx + 9.4, ty, cz), 1.5), 'waxed_copper_block')
    for s in (-1, 1):
        k.lay(lambda p, s=s: np.maximum(np.abs(p[0] - cx - s * 9) - 0.6, np.maximum(np.hypot(p[1] - ty, p[2] - cz) - 6.4, np.minimum(5.0 - np.hypot(p[1] - ty, p[2] - cz), np.minimum(np.abs(p[1] - ty), np.abs(p[2] - cz)) - 0.7))),
              lambda x, y, z: WHITE if (math.hypot(y - ty, z - cz) > 5.4 and (y + z) % 3) else 'waxed_copper_block')
    tube = k.lay(lambda p: join(bar(p, (cx, ty, cz - 13), (cx, ty, cz + 15), 4.3), bar(p, (cx, ty, cz + 14), (cx, ty, cz + 20.6), 5.3), bar(p, (cx, ty, cz - 19), (cx, ty, cz - 12), 3.2), bar(p, (cx, ty, cz - 21), (cx, ty, cz - 18.4), 4.1)),
                 lambda x, y, z: 'waxed_copper_block' if z in (cz - 13, cz - 12, cz - 2, cz - 1, cz + 14, cz + 15, cz + 20) else BLACK if z < cz - 18 else 'gray_concrete')
    k.lay(lambda p: join(bar(p, (cx, ty + 5.6, cz - 6), (cx, ty + 5.6, cz + 8), 0.9), bar(p, (cx, ty + 4, cz - 5), (cx, ty + 5.6, cz - 5), 0.8), bar(p, (cx, ty + 4, cz + 7), (cx, ty + 5.6, cz + 7), 0.8)), 'waxed_copper_block')
    whole = k.body(lambda p: join(*[rod(p, (fx, 0, fz), (cx, 36, cz), 1.6, 2.4) for fx, fz, _ in feet], lathe(up(p, 34), [(0, 6), (1, 8.2), (4, 8.2), (6, 9), (11, 10)]), bar(p, (cx, ty, cz - 21), (cx, ty, cz + 20.6), 4.6), np.maximum(np.abs(p[0] - cx) - 7.6, np.maximum(np.abs(p[2] - cz) - 3.4, np.abs(p[1] - 49) - 5))))
    # what it threw, flash by flash
    greys = ('light_gray_concrete_powder', 'light_gray_concrete', 'gray_concrete_powder', 'gray_concrete', BLACK)
    for i, (way, tone) in enumerate(zip((205, 140, 335, 262, 30), greys)):
        thrown(k, whole, way, 0.60, tone)
    for x, z in {(x, z) for (x, y, z), role in list(k.b.grid.items()) if y == 1 and role != 'air'}:
        k.set(x, 0, z, BLACK)
    number = {way: str(i + 1) for i, way in enumerate((205, 140, 335, 262, 30))}
    for way, text in number.items():
        r = 41
        x, z = round(cx + math.cos(math.radians(way + 13)) * r), round(cz + math.sin(math.radians(way + 13)) * r)
        on_ground(k, words(text, BLACK), min(W - 5, max(4, x)), min(D - 4, max(8, z)), 'south')
    # the sixth: nobody stands there
    man = outline([(-3, 0), (-1, 0), (-0.6, 9), (0.6, 9), (1, 0), (3, 0), (3.4, 10), (3.2, 18), (5.2, 9.6), (6.6, 10.2), (5, 21), (2, 22.4), (1.4, 23.4), (2.6, 25), (2.5, 27.4), (5, 27.6), (5, 28.6), (2.8, 28.8), (2.3, 31.4), (-2.3, 31.4),
                   (-2.8, 28.8), (-5, 28.6), (-5, 27.6), (-2.5, 27.4), (-2.6, 25), (-1.4, 23.4), (-2, 22.4), (-5, 21), (-6.6, 10.2), (-5.2, 9.6), (-3.2, 18), (-3.4, 10)],
                  *(lambda x, z, a: (((x - cx + 5) * -math.sin(a) + (z - cz - 19) * math.cos(a)) / 0.8, ((x - cx + 5) * math.cos(a) + (z - cz - 19) * math.sin(a)) / 0.8))(*np.mgrid[0:W, 0:D].astype(float), math.radians(97)))
    for x, z in np.argwhere(man).tolist():
        k.set(x, 0, z, BLACK)
    on_ground(k, words('6', BLACK), cx + 2, cz + 42, 'south')
    # stakes with a red head where the shadows end
    for way in (205, 140, 335, 262, 30):
        for off, r in ((-11, 40), (9, 34)):
            x, z = round(cx + math.cos(math.radians(way + off)) * r), round(cz + math.sin(math.radians(way + off)) * r)
            if 1 < x < W - 2 and 1 < z < D - 2 and k.empty(x, 1, z):
                k.fill(x, 1, z, x, 2, z, 'birch_fence').set(x, 3, z, 'red_wool')
    # the plumb line, which is the way up
    k.lay(lambda p: lathe(up(p, 0), [(0.4, 0.6), (5, 3.3), (7, 3.3), (8.4, 1.6), (10, 1.6)]), 'waxed_copper_block')
    k.fill(cx, 1, cz, cx, 41, cz, 'stripped_dark_oak_log[axis=y]')
    k.air(cx, 1, cz + 1, cx, 11, cz + 3).air(cx, 33, cz + 1, cx, 40, cz + 1)
    # rooms: the drum, the arms, the tube
    k.room(lambda p: lathe(up(p, 38), [(1.6, 7.6), (6.4, 7.6)]), floor='spruce_planks')
    for way, (ox, oz) in DIRS.items():
        k.pierce(cx + ox * 7, 41, cz + oz * 7, way, w=5, h=2, glass='glass', far=5, trim='waxed_copper_block')
    k.fill(cx, 1, cz, cx, 41, cz, 'stripped_dark_oak_log[axis=y]').rungs(cx, cz + 1, 1, 39, 'south', 'stripped_dark_oak_log[axis=y]').air(cx, 40, cz + 1, cx, 42, cz + 1)
    y = 40
    lx, lz = cx + 7, cz
    k.rungs(cx + 5, cz, y, 50, 'west', 'gray_concrete')
    inside = k.room(lambda p: join(bar(p, (cx, ty, cz - 11), (cx, ty, cz + 18.6), 3.2), bar(p, (cx, ty, cz - 18), (cx, ty, cz - 10), 2.1)))
    for z in range(cz - 19, cz + 20):
        for x in range(cx - 4, cx + 5):
            if inside.has(x, 50, z):
                k.set(x, 50, z, 'spruce_planks')
    k.air(cx + 5, 46, cz, cx + 5, 47, cz)
    k.fill(cx + 3, 48, cz - 1, cx + 4, 52, cz + 1, 'gray_concrete').air(cx + 2, 51, cz, cx + 5, 53, cz).rungs(cx + 5, cz, 46, 51, 'west', 'gray_concrete').air(cx + 5, 52, cz, cx + 5, 53, cz)
    k.set(cx + 4, 50, cz, 'spruce_planks').set(cx + 3, 50, cz, 'spruce_planks')
    k.lay(lambda p: bar(p, (cx, ty, cz + 18.4), (cx, ty, cz + 19.6), 4.4), 'light_blue_stained_glass')
    k.cut(lambda p: join(bar(p, (cx, ty, cz + 19.6), (cx, ty, cz + 22), 4.4), bar(p, (cx, ty, cz - 22), (cx, ty, cz - 19.6), 2.4)))
    k.lay(lambda p: bar(p, (cx, ty, cz - 19.6), (cx, ty, cz - 18.4), 2.4), 'glass')
    # the hair cross in the glass
    k.fill(cx, 50, cz + 16, cx, 56, cz + 16, CHAIN)
    k.loot(cx + 1, 51, cz + 17, 'north').set(cx - 1, 51, cz + 17, 'lantern')
    k.note(cx - 1, 51, cz - 9, 'Sixth Shadow', 'Every flash we draw what we have. The instrument throws one, so after five flashes there are five.', 'There are six. The sixth is in the first drawing as well, now that we look. It has a hat. None of us brought a hat.', facing='south')
    return finish_survey(k, cx, cz)


def finish_survey(k, cx, cz):
    """The camp under the instrument and what lies in its drum."""
    y = 40
    k.table(cx - 5, y, cz + 2, 3, 2, 'birch', things=('white_carpet', 'white_candle[candles=2,lit=true]', None)).chair(cx - 4, y, cz + 1, 'north', 'birch_stairs').bed(cx - 3, y, cz - 5, 'west', 'light_gray').set(cx + 3, y, cz - 5, 'barrel[facing=up]').set(cx + 3, y + 1, cz - 5, 'lantern')
    k.set(cx + 4, y, cz + 4, 'barrel[facing=up]')
    # a tent between two of the legs, and the drawing on its trestles
    tx, tz = cx - 23, cz + 18
    for i in range(5):
        k.fill(tx - 4 + i, 1 + i, tz - 4, tx - 4 + i, 1 + i, tz + 4, 'white_wool').fill(tx + 4 - i, 1 + i, tz - 4, tx + 4 - i, 1 + i, tz + 4, 'white_wool')
        k.fill(tx - 3 + i, 1 + i, tz - 4, tx + 3 - i, 1 + i, tz - 4, 'light_gray_wool') if i < 4 else None
    k.fill(tx - 3, 0, tz - 3, tx + 3, 0, tz + 4, 'spruce_planks').bed(tx - 2, 1, tz - 1, 'north', 'gray').bed(tx + 2, 1, tz - 1, 'north', 'white').loot(tx, 1, tz - 3, 'south', kind='barrel').set(tx, 4, tz, HANGING)
    mx, mz = cx + 25, cz + 20
    for x in (mx - 5, mx + 5):
        for z in (mz - 4, mz + 4):
            k.set(x, 1, z, 'birch_fence')
    k.fill(mx - 6, 2, mz - 5, mx + 6, 2, mz + 5, 'birch_planks')
    for x in range(-6, 7):
        for z in range(-5, 6):
            role = k.says(cx + x * 7, 0, cz + z * 8)
            tone = 'black_carpet' if role == BLACK else 'gray_carpet' if role.startswith('gray') else 'light_gray_carpet' if role.startswith('light_gray') else 'white_carpet'
            k.set(mx + x, 3, mz + z, tone)
    k.set(mx, 3, mz, 'gold_block')
    k.note(mx, 1, mz + 7, 'Survey Line', 'Shadow 1 runs to the stake. Shadow 2 does not. We have drawn both and they are both correct.', 'Survey again after every flash. The ground does not mind. We do.', facing='south')
    white(k, 0.7)
    return last(k)


# the shadow row


def shadow_row(c):
    W, H, D = 104, 50, 62
    b = c.build('flashbulb_shadow_row', (W, H, D), 'a street of shadows that got up. The houses are black and flat and six steps deep, held up from behind like scenery, and the crew lives in them. The end house '
                'went with the white and lies on its face before the row, but its floors are still where they were')
    k = Deep(b)
    zb, zf = 14, 21
    skin = {UMBRA: 6, BLACK: 1}
    flat = lambda pts, z0=zb, z1=zf: (lambda p: plate(pts, p[0], p[1], p[2] - (z0 + z1) / 2, (z1 - z0) / 2 + 0.1))
    one = [(4, -1), (4, 24.5), (6, 24.5), (6, 27.5), (8, 27.5), (8, 30.5), (10, 30.5), (10, 33.5), (12, 33.5), (12, 36), (15.1, 36), (15.1, 33.5), (17, 33.5), (17, 30.5), (19, 30.5), (19, 27.5), (21, 27.5), (21, 24.5), (23.1, 24.5), (23.1, -1)]
    two = [(23, -1), (23, 19.5), (21.6, 19.5), (32.5, 31.4), (36, 27.5), (36, 34), (34.9, 34), (34.9, 35), (40.1, 35), (40.1, 34), (39.1, 34), (39.1, 24.2), (43.4, 19.5), (42.1, 19.5), (42.1, -1)]
    three = [(60, -1), (60, 22.5), (58.6, 22.5), (61.6, 29.4), (69, 38.4), (69, 44), (70.1, 44), (70.1, 38.4), (77.5, 29.4), (80.4, 22.5), (79.1, 22.5), (79.1, -1)]
    houses = [k.lay(flat(q), skin) for q in (one, two, three)]
    # the backs are canvas on a frame
    for body in houses:
        k.paint(body, 'north', lambda x, y, z: 'stripped_birch_wood' if x % 6 == 0 or y % 9 == 8 or y == 0 else 'white_wool')
    # a tree and a lamp, as flat as everything else
    crown = lambda p: join(*[np.hypot(p[0] - x, p[1] - y) - r + 0.8 * np.sin(p[0] * 1.9 + p[1]) * np.cos(p[1] * 1.7 - x) for x, y, r in ((51, 25, 8), (46, 20, 4.6), (56.5, 21, 4.4), (48, 31, 4.6), (55, 30, 4.4))])
    tree = k.lay(lambda p: np.maximum(join(crown(p), rod(p, (51.5, 0, 17), (51, 24, 17), 2.2, 1.4), rod(p, (51.5, 1, 17), (47, -1, 17), 1.4), rod(p, (51.5, 1, 17), (56, -1, 17), 1.4)), np.abs(p[2] - 17.5) - 1.6), skin, soft=True)
    k.lay(lambda p: np.maximum(join(np.maximum(np.abs(p[0] - 45) - 0.4, np.abs(p[1] - 7) - 8), np.maximum(np.abs(p[0] - 45) - 1.4, np.abs(p[1] - 0) - 1.2)), np.abs(p[2] - 24) - 0.6), BLACK)
    k.fill(43, 15, 24, 47, 15, 24, BLACK).fill(43, 20, 24, 47, 20, 24, BLACK).fill(44, 21, 24, 46, 21, 24, BLACK).fill(44, 16, 24, 46, 19, 24, 'yellow_stained_glass').set(45, 17, 24, 'ochre_froglight').set(43, 16, 24, BLACK).set(47, 16, 24, BLACK).set(43, 19, 24, BLACK).set(47, 19, 24, BLACK)
    # a moon on a pole, which is a piece of the light that was left
    k.lay(lambda p: np.maximum(np.hypot(p[0] - 52, p[1] - 34) - 9.6, np.abs(p[2] - 10) - 0.6), HALO)
    for x in (47, 57):
        k.lay(lambda p, x=x: join(rod(p, (x, 28, 9), (x, 0, 9), 0.7), rod(p, (x, 26, 9), (x, 0, 3), 0.7)), 'stripped_birch_wood', soft=True)
    # rooms: floors every eight, a flight along the back, a room along the front
    lit = 'yellow_stained_glass'
    plans = ((5, 22, (0, 8, 16, 24), 7), (24, 41, (0, 8, 16), 26), (61, 78, (0, 8, 16, 24), 63))
    for n, ((x0, x1, floors, sx), body) in enumerate(zip(plans, houses)):
        inner = body.deep(1)
        for i, y in enumerate(floors):
            up_ = floors[i + 1] if i + 1 < len(floors) else y + 16
            k.room((x0, y + 1, zb + 1, x1, up_ - 1, zf - 1), within=inner)
            k.fill(x0, y, zb + 1, x1, y, zf - 1, 'birch_planks') if y else k.fill(x0, 0, zb + 1, x1, 0, zf - 1, 'birch_planks')
        for i, y in enumerate(floors[:-1]):
            if (i + n) % 2 == 0:
                k.flight(sx + 1, y + 1, zb + 2, 'east', 8, 2, 'birch_stairs')
            else:
                k.flight(sx + 12, y + 1, zb + 1, 'west', 8, 2, 'birch_stairs')
    # windows with a light in them, and somebody at some of them
    who = {'wave': '#..#.|#.###|#####|..###|..###', 'hat': '.###.|.###.|#####|.###.|#####', 'pair': '#.#..|###.#|#####|#####|#####', 'cat': '.....|.#.#.|.###.|.###.|.####'}
    for x, y, w, h, look in ((9, 10, 3, 4, None), (17, 10, 5, 5, 'wave'), (8, 18, 5, 5, None), (17, 18, 3, 4, None), (13, 27, 5, 5, 'hat'), (27, 10, 3, 4, None), (32, 10, 5, 5, 'pair'), (38, 10, 3, 4, None), (32, 19, 5, 5, 'cat'),
                             (65, 10, 5, 5, None), (74, 10, 3, 4, None), (64, 18, 3, 4, None), (72, 18, 5, 5, 'hat'), (69, 27, 5, 5, 'wave'), (8, 2, 3, 4, None), (18, 2, 3, 4, None), (27, 2, 3, 4, None), (38, 2, 3, 4, None), (64, 2, 3, 4, None), (75, 2, 3, 4, None)):
        k.fill(x - w // 2, y, zf, x + w // 2, y + h - 1, zf, lit).fill(x - w // 2 - 1, y - 1, zf + 1, x + w // 2 + 1, y - 1, zf + 1, BLACK)
        k.fill(x, y, zf, x, y + h - 1, zf, BLACK) if w == 3 and h == 4 and not look else None
        if look:
            k.show(art(who[look], {'#': BLACK}), x, y, zf, 'south')
    for x in (13, 33, 70):
        k.fill(x - 2, 1, zf + 1, x + 2, 5, zf + 1, BLACK).air(x - 1, 1, zf, x, 3, zf + 1).door(x - 1, 1, zf, 'south', 'dark_oak_door', double=True).fill(x - 1, 4, zf + 1, x, 4, zf + 1, lit).fill(x - 3, 6, zf + 1, x + 3, 6, zf + 2, BLACK)
        k.set(x - 1, 0, zf + 1, 'polished_blackstone').set(x, 0, zf + 1, 'polished_blackstone')
    # from the first house into the second, from the second over a branch into the third
    k.air(23, 9, 18, 23, 11, 19).fill(23, 8, 18, 23, 8, 19, 'birch_planks').air(22, 9, 18, 24, 11, 19)
    k.air(42, 17, 17, 43, 19, 18).fill(42, 16, 17, 43, 16, 18, 'birch_planks')
    k.trail([(43, 17, 17.5), (51, 17.5, 17.5), (60, 17, 17.5)], 2, 'blackstone_slab', full=BLACK, under=UMBRA, clear=3)
    k.air(58, 17, 17, 61, 19, 18).fill(60, 16, 17, 61, 16, 18, 'birch_planks')
    # the props behind
    for x, y in ((8, 20), (19, 20), (27, 17), (38, 17), (64, 20), (75, 20)):
        k.lay(lambda p, x=x, y=y: join(rod(p, (x, y, zb - 1), (x, 0, 3), 0.8), rod(p, (x, y * 0.5, zb - 1), (x, 0, 3), 0.6)), 'stripped_birch_wood', soft=True)
        k.fill(x - 1, 1, 2, x + 1, 1, 4, 'light_gray_wool').fill(x - 1, 2, 3, x + 1, 2, 3, 'white_wool')
    # the house that went: its floors have stayed, it lies on its face in the white
    for y in (8, 16):
        k.fill(81, y, zb + 1, 97, y, zf - 1, 'birch_planks')
    for x in (81, 89, 97):
        for z in (zb + 1, zf - 1):
            k.fill(x, 0, z, x, 16, z, 'stripped_birch_log[axis=y]')
    k.fill(81, 0, zb + 1, 97, 0, zf - 1, 'birch_planks').fill(79, 17, 18, 80, 16, 19, 'birch_planks').fill(79, 8, 18, 80, 8, 19, 'birch_planks')
    k.air(79, 9, 18, 80, 11, 19).air(79, 17, 18, 80, 19, 19).fill(79, 16, 18, 80, 16, 19, 'birch_planks')
    k.flight(84, 1, zb + 2, 'east', 8, 2, 'birch_stairs')
    k.bed(95, 17, 16, 'north', 'white').set(96, 17, 16, 'barrel[facing=up]').set(96, 18, 16, 'lantern').rug(89, 16, 92, 19, 17, 'light_gray').loot(97, 17, 19, 'west')
    k.table(85, 9, 18, 4, 2, 'birch', things=('white_candle[candles=2,lit=true]', None, 'flower_pot', None)).chair(86, 9, 17, 'north', 'birch_stairs').chair(86, 9, 20, 'south', 'birch_stairs').set(94, 9, 19, 'cauldron')
    gone = [(80.5, 25), (80.5, 45), (79.4, 45), (84, 51), (84, 54), (88, 54), (88, 54.6), (89.5, 56), (98, 45), (97.1, 45), (97.1, 25)]
    k.lay(lambda p: np.maximum(plate(gone, p[0], p[2], p[1], 2.2), -p[1] - 0.6), {WHITE: 4, BLEACH: 1})
    for x, z, w, d in ((84, 28, 3, 4), (94, 28, 3, 4), (84, 36, 3, 4), (89, 36, 3, 4), (94, 36, 3, 4), (89, 45, 5, 4)):
        k.fill(x - w // 2, 2, z, x + w // 2, 2, z + d - 1, 'light_gray_stained_glass').fill(x - w // 2, 1, z, x + w // 2, 1, z + d - 1, 'white_wool')
    k.fill(88, 2, 24, 90, 2, 27, 'light_gray_wool')
    # what they brought in with them
    k.bed(9, 9, 20, 'west', 'gray').bed(9, 9, 18, 'west', 'light_gray').set(8, 9, 19, 'barrel[facing=up]').set(8, 10, 19, 'lantern').set(20, 9, 16, 'crafting_table').set(21, 9, 16, 'smoker[facing=south,lit=true]')
    k.shelves(17, 17, zb + 1, 'south', 4, 3).chair(12, 17, 18, 'south', 'birch_stairs').set(11, 17, 18, 'barrel[facing=up]').set(11, 18, 18, 'white_candle[candles=2,lit=true]').loot(20, 17, 19, 'west', kind='barrel')
    k.table(27, 9, 18, 4, 1, 'birch', things=('flower_pot', None, 'cake', 'white_candle[lit=true]')).chair(28, 9, 19, 'south', 'birch_stairs').chair(29, 9, 17, 'north', 'birch_stairs')
    k.bed(39, 17, 19, 'south', 'white').set(38, 17, 20, 'barrel[facing=up]').set(36, 1, 18, 'barrel[facing=up]').set(37, 1, 18, 'barrel[facing=up]')
    k.note(18, 1, 18, 'Row Book', 'We built on the shadow because it held. It held eleven times.',
           'On the twelfth it went somewhere else and the end house went with the white. We are living in the other two. The end house has not been missed yet.', facing='west')
    k.note(66, 25, 18, 'Rule of the House', 'Nobody turns sideways in the hall. We are not sure what we are afraid of. Perkins turned sideways in the hall.', facing='west')
    k.bed(75, 9, 19, 'west', 'light_gray').table(66, 1, 18, 3, 1, 'birch', things=(None, 'white_candle[candles=3,lit=true]', None)).chair(67, 1, 19, 'south', 'birch_stairs')
    for x0, x1, floors, _ in plans:
        for y in floors:
            for x in (x0 + 4, x1 - 4):
                q = next((q for q in range(y + 3, y + 15) if k.block(x, q, 19)), None)
                if q and k.empty(x, q - 1, 19):
                    k.set(x, q - 1, 19, HANGING)
    # red eyes in the black
    for x, y, z in ((29, 25, zf), (50, 28, 19), (56, 22, 19), (73, 32, zf), (12, 34, zf)):
        eyes(k, x, y, z)
    # the shadow they are built on
    for x in range(W):
        for z in range(D):
            if 2 < x < 81 and 6 + math.sin(x * 0.3) < z < 32 + 4 * math.sin(x * 0.17) + 2 * math.sin(x * 0.6) and k.empty(x, 0, z):
                k.set(x, 0, z, BLACK)
    white(k, 2.1)
    return last(k)


# the spent heap


BULB = ((-1.92, 0.36), (-1.8, 0.44), (-1.12, 0.44), (-1.08, 0.5), (-0.85, 0.68), (-0.5, 0.9), (-0.15, 0.99), (0.15, 0.98), (0.45, 0.88), (0.72, 0.68), (0.9, 0.42), (1.0, 0.0))


def bulb(pose, r):
    """A flash bulb: its own height runs from the contact at the foot to the tip of the glass, r is its widest."""
    return lambda p: lathe(pose(p), [(h * r, w * r) for h, w in BULB])


def spent_heap(c):
    W, H, D = 88, 48, 88
    b = c.build('flashbulb_spent_heap', (W, H, D), 'where they put the bulbs that had gone. Every one is as big as a house and burnt white and brown inside, and in the middle of them stands the one that has not gone yet, '
                'warm and lit. The carton they came in lies next to it. The way into the live one leads through a dead one')
    k = Deep(b)
    cx, cz = 44, 42
    # the live one, on its foot in the middle
    r = 13.4
    live = Pose((cx, 25.6, cz), 0, 0, 0)
    rule = bulb(live, r)
    foot = 25.6 - 1.08 * r

    def glass(x, y, z):
        a = math.atan2(z - cz, x - cx)
        if y < foot:
            return 'waxed_copper_block' if y % 3 else 'waxed_exposed_cut_copper'
        if 0.5 < a < 1.0 and 24 < y < 35 or 0.62 < a < 0.86 and 19 < y < 23:
            return 'white_stained_glass'
        return 'light_blue_stained_glass'
    whole = k.lay(rule, glass)
    k.lay(lambda p: np.maximum(np.abs(np.hypot(p[0] - cx, p[2] - cz) - 0.5 * r) - 0.7, np.abs(p[1] - foot) - 0.7), 'waxed_copper_block', soft=True)
    k.lay(lambda p: np.maximum(np.maximum(rule(p), 38.0 - p[1]), np.hypot(p[0] - cx - 5, p[2] - cz - 5) - 2.6), 'blue_concrete')
    hollow = whole.deep(1)
    k.room(lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 4.3, np.abs(p[1] - 7) - 6.4), floor='polished_andesite')
    k.cut(Body(hollow.m & (np.arange(H).reshape(1, H, 1) > 12)))
    # the dead ones, in a ring and on top of it
    rng = k.rng

    def burnt(o, rr, seed):
        def look(x, y, z):
            w = waves(x + seed * 7, y, z, 2.1)
            return 'brown_stained_glass' if w > 0.62 else 'gray_stained_glass' if w > 0.42 else 'light_gray_stained_glass' if w > 0.1 else 'white_stained_glass'
        return look
    dead = []
    spots = []
    for i, (a, dist, rr, tilt, turn) in enumerate(((90, 26, 8.2, 86, 180), (141, 27, 7.6, 98, 25), (192, 26, 8.0, 84, 200), (243, 27, 7.4, 96, 10), (294, 26, 8.0, 86, 170), (345, 27, 7.6, 97, -20), (36, 28, 7.4, 85, 150))):
        o = cx + math.cos(math.radians(a)) * dist, rr - 0.6, cz + math.sin(math.radians(a)) * dist
        # turn 180 has the glass outside and the metal foot towards the middle
        spots.append((o, 90 - a if turn > 100 else 270 - a, tilt, rr))
    for a, dist, y, rr, tilt, yaw in ((66, 20, 17.6, 6.6, 82, 40), (170, 19.5, 17.4, 6.8, 95, 250), (268, 20, 17.6, 6.6, 80, 150), (322, 20.5, 17.2, 6.2, 100, 300)):
        spots.append(((cx + math.cos(math.radians(a)) * dist, y, cz + math.sin(math.radians(a)) * dist), yaw, tilt, rr))
    for i, (o, yaw, tilt, rr) in enumerate(spots):
        pose = Pose(o, yaw, tilt, 0)
        shape = bulb(pose, rr)
        solid = k.body(lambda p: np.maximum(shape(p), -p[1] - 0.4)) - whole
        look = burnt(o, rr, i)
        k.write(solid.m, lambda x, y, z, q=pose, rr=rr, look=look: look(x, y, z) if q((x, y, z))[1] > -1.08 * rr else ('iron_block' if int(q((x, y, z))[1] + 40) % 3 else 'polished_andesite'), soft=True)
        inner = k.body(lambda p: np.maximum(lathe(pose(p), [(h * rr if h > -1.2 else h * rr + 1.2, max(0.0, w * rr - 1.25)) for h, w in BULB]), 0.5 - p[1])) - whole
        dead.append((pose, solid, inner, rr))
    for pose, solid, inner, rr in dead:
        k.cut(inner)
    # a floor in each of the lower ones, a way in through the broken glass
    for n, (pose, solid, inner, rr) in enumerate(dead[:7]):
        ys = [y for x, y, z in inner.cells()]
        low = 1
        for x, y, z in solid.cells():
            if y == 0:
                k.set(x, 0, z, {'white_concrete_powder': 1, 'light_gray_concrete_powder': 1})
    front_ = dead[0][0]
    hx, _, hz = front_.out(0, 5.0, 0)
    k.cut(lambda p: ball((p[0] - cx - 1, p[1] - 3.4, p[2] - hz - 3.2), 3.6, 3.8, 4.2) + 0.7 * np.sin(p[0] * 2.3 + p[1]) * np.cos(p[1] * 1.9))
    k.air(cx - 1, 1, cz + 5, cx + 1, 3, cz + 24)
    for z in range(cz + 5, cz + 22):
        for x in (cx - 2, cx + 2):
            for y in (1, 2, 3):
                if k.empty(x, y, z):
                    k.set(x, y, z, 'polished_andesite')
        for x in (cx - 1, cx, cx + 1):
            if k.empty(x, 4, z):
                k.set(x, 4, z, 'polished_andesite')
            k.set(x, 0, z, 'polished_andesite')
    homes = []
    for i in range(1, 7):
        pose, solid, inner, rr = dead[i]
        (ox, _, oz), (tx, _, tz) = pose.o, pose.out(0, 1, 0)
        ux, uz = tx - ox, tz - oz
        n = math.hypot(ux, uz)
        ux, uz = ux / n, uz / n
        # the side that looks away from the next heap of glass
        s = 1 if (-uz * (ox - cx) + ux * (oz - cz)) * (1 if i % 2 else -1) > 0 else -1
        hit = ox - uz * s * 6.6, oz + ux * s * 6.6
        k.cut(lambda p, q=hit: ball((p[0] - q[0], p[1] - 2.8, p[2] - q[1]), 3.2, 3.3, 3.2) + 0.6 * np.sin(p[0] * 2.1 + p[1] * 1.3) * np.cos(p[2] * 1.7))
        homes.append((round(ox), round(oz), inner))
    for (x, z, inner), what in zip(homes, ('beds', None, 'chairs', None, 'beds', 'store')):
        if what == 'beds':
            k.bed(x, 1, z, 'north', 'gray').bed(x + 2, 1, z, 'north', 'white').set(x + 1, 1, z - 1, 'barrel[facing=up]').set(x + 1, 2, z - 1, 'lantern')
        elif what == 'chairs':
            k.table(x, 1, z, 2, 1, 'birch', things=('white_candle[candles=3,lit=true]', None)).chair(x, 1, z + 1, 'south', 'birch_stairs').chair(x + 1, 1, z - 1, 'north', 'birch_stairs')
        elif what == 'store':
            k.set(x, 1, z, 'barrel[facing=up]').set(x + 1, 1, z, 'barrel[facing=up]').set(x, 2, z, 'lantern').set(x + 2, 1, z + 1, 'barrel[facing=up]')
    # inside the live one: a ribbon of foil that winds up, two wires and the bead that has not burnt
    k.coil(lambda y: (cx, cz), lambda y: float(np.interp(y, [0, 11, 14, 19, 24, 30, 35], [3.9, 3.9, 5.6, 10.6, 11.3, 9.8, 5.6])), 1, 34, -0.6, 'smooth_quartz_slab', within=Body(hollow.m | k.body(lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 4.3, np.abs(p[1] - 7) - 6.9)).m), deep=2.6)
    for s in (-1, 1):
        k.lay(lambda p, s=s: string(p, [(cx + s * 1.4, 0, cz), (cx + s * 1.4, 13, cz), (cx + s * 3.4, 19, cz), (cx + s * 1.2, 26, cz)], 0.6), 'iron_block', soft=True)
    k.lay(lambda p: ball((p[0] - cx, p[1] - 27.4, p[2] - cz), 2.3), 'ochre_froglight', soft=True)
    k.lay(lambda p: join(*[string(p, bent([(cx + math.cos(j * 2.1 + q) * (1.5 + 4.0 * ((j * 7 + q) % 5) / 4), 17 + j * 1.7, cz + math.sin(j * 2.1 + q) * (1.5 + 4.0 * ((j * 7 + q) % 5) / 4)) for j in range(9)], 4), 0.45) for q in range(3)]), 'iron_bars', soft=True)
    k.fill(cx - 2, 33, cz - 2, cx + 2, 33, cz + 2, 'smooth_quartz').fill(cx, 28, cz, cx, 33, cz, 'iron_block')
    k.loot(cx - 2, 34, cz + 2, 'east').set(cx - 2, 34, cz - 2, 'light[level=14]')
    k.note(cx + 2, 34, cz - 2, 'Do Not Clap', 'This one has not gone. Everybody who slept in it dreamt of the same room, very bright, with nobody in it.', 'It goes when it is touched off. Nobody can say what counts.', facing='west')
    # the bed they left in it
    k.bed(cx, 1, cz - 3, 'west', 'white')
    # the carton
    q0, q1, z0, z1 = 7, 31, 66, 82
    shell = {'yellow_concrete': 1}
    k.fill(q0, 0, z0, q1, 16, z1, 'yellow_concrete').fill(q0, 0, z0, q1, 1, z1, 'blue_concrete').fill(q0, 15, z0, q1, 16, z1, 'blue_concrete')
    k.air(q0 + 1, 1, z0 + 1, q1, 15, z1 - 1).fill(q0 + 1, 0, z0 + 1, q1, 0, z1 - 1, 'stripped_oak_wood')
    k.show(words('FLASH', 'blue_concrete'), 19, 6, z1, 'south').show(words('FLASH', 'blue_concrete'), 19, 6, z0, 'north')
    k.fill(q0, 8, z0 + 1, q1 - 1, 8, z1 - 1, 'stripped_oak_wood').fill(15, 1, z0 + 1, 15, 14, z1 - 1, 'stripped_oak_wood').fill(23, 1, z0 + 1, 23, 14, z1 - 1, 'stripped_oak_wood').fill(q0 + 1, 1, 74, q1 - 1, 14, 74, 'stripped_oak_wood')
    for x in (19, 27):
        for z in (70, 78):
            k.lay(lambda p, x=x, z=z: np.hypot(p[0] - x, p[2] - z) + 40 * (np.abs(p[1] - 8) > 0.4) - 3.1, 'air')
    k.air(q1, 1, z0 + 1, q1, 14, z1 - 1)
    for x, z0_, z1_ in ((15, 69, 71), (23, 69, 71), (15, 77, 79), (23, 77, 79)):
        k.air(x, 1, z0_, x, 3, z1_).air(x, 9, z0_, x, 11, z1_)
    k.air(25, 1, 74, 28, 3, 74).air(18, 9, 74, 20, 11, 74)
    # the lid that hangs open, and the bulb that has not rolled out
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[2] - 74) - 8.4, np.abs((p[1] - 16) + (p[0] - q1) * 0.35) - 0.8), np.abs(p[0] - q1 - 4.5) - 5), 'blue_concrete')
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[2] - 74) - 8.4, np.abs(p[1] - 0.0) - 0.4), np.abs(p[0] - q1 - 5) - 5), 'yellow_concrete')
    k.bed(9, 9, 70, 'north', 'white').bed(11, 9, 70, 'north', 'gray').set(13, 9, 68, 'barrel[facing=up]').set(13, 10, 68, 'lantern').set(9, 9, 78, 'crafting_table').set(9, 9, 79, 'smoker[facing=east,lit=true]').set(13, 9, 80, 'barrel[facing=up]').set(13, 10, 80, 'lantern')
    k.loot(9, 1, 80, 'east', kind='barrel').set(9, 1, 79, 'barrel[facing=up]').set(9, 1, 68, 'lantern').set(13, 1, 79, 'lantern')
    k.fill(24, 1, 80, 24, 8, 80, 'stripped_oak_log[axis=y]').rungs(25, 80, 1, 8, 'east', 'stripped_oak_log[axis=y]').air(25, 9, 80, 25, 11, 80)
    k.note(29, 1, 68, 'Bulb Log', 'Each one goes once. Somebody has to carry them off and nobody has.', 'The big one is not spent. We have stopped sleeping in it. It is warm in there and it is not the sun.', facing='south')
    k.note(21, 9, 80, 'On the Carton', 'Twelve in a carton. One use each. If the spot is blue the bulb is good. If the spot is pink stand well away.', 'We have counted eleven that went. The spot on the last one was blue in the morning.', facing='north')
    white(k, 1.2)
    b = last(k)
    pockets(k, 'white_stained_glass')
    return b


# the dish, the keeper's


def red_eye_floor(c):
    W, H, D = 108, 42, 108
    b = c.build('flashbulb_red_eye_floor', (W, H, D), 'the dish of a flash gun, the kind that opens like a fan, on its back in the white. Every fold of it shows the same red point. The floor of it is the ground of the '
                'fight, in black and white rings four steps wide, because the keeper turns them over. The people who watched it lived under the folds, and the battery stands behind with its wire still on')
    k = Deep(b)
    cx, cz, R0, R1, top = 53, 53, 31.0, 47.0, 22.0
    X, Z = np.ogrid[0:W, 0:D]
    far, ang = np.hypot(X - cx, Z - cz), np.degrees(np.arctan2(Z - cz, X - cx)) % 360
    t = ((ang % 20) - 10) / 10
    q = np.clip((far - R0) / (R1 - R0), 0, 1.2)
    lift = top * q ** 1.25 + 2.6 * np.abs(t) * q
    slope = top * 1.25 / (R1 - R0) * q ** 0.25
    rim = R1 - 3.4 * t * t
    index = (ang // 20).astype(int)
    gone = np.isin(index, (4, 13))
    lift3, slope3, far3, rim3 = (v[:, None, :] for v in (lift, slope, far, rim))
    fold = lambda p: np.where(gone[:, None, :], 1.0, np.maximum(np.maximum(p[1] - lift3, lift3 - 1.3 - slope3 - p[1]), np.maximum(R0 - 0.6 - far3, far3 - rim3)))

    def silver(x, y, z):
        u = t[x, z]
        if abs(u) > 0.9 or far[x, z] > rim[x, z] - 1.1:
            return WHITE
        return 'iron_block' if u < 0 else 'light_gray_concrete'
    dish = k.lay(fold, silver)
    k.paint(dish, 'down', lambda x, y, z: 'gray_concrete' if y > 2 else None)
    # the same red point in every fold
    for i in range(18):
        a = math.radians(i * 20 + 10)
        if i in (4, 13):
            continue
        for r in (38.0, 38.7, 39.4):
            for off in (-0.9, 0, 0.9):
                x, z = round(cx + math.cos(a) * r - math.sin(a) * off), round(cz + math.sin(a) * r + math.cos(a) * off)
                y = next((y for y in range(24, 0, -1) if dish.has(x, y, z)), None)
                if y:
                    k.set(x, y, z, RED if abs(off) < 0.5 and r == 38.7 or (r == 38.7 and abs(off) < 1) else HALO)
    # the floor
    for x in range(W):
        for z in range(D):
            r = math.hypot(x - cx, z - cz)
            if r < 24:
                k.set(x, 0, z, BLACK if int(r // 4) % 2 == 0 else BLEACH)
            elif r < R0 + 1.2:
                k.set(x, 0, z, 'iron_block' if r > R0 - 0.4 or r < 25 else 'polished_andesite' if int(math.degrees(math.atan2(z - cz, x - cx)) // 10) % 2 else 'light_gray_concrete')
            elif gone[x, z] and r < 52:
                k.set(x, 0, z, {'polished_andesite': 2, 'light_gray_concrete': 3})
    for i in (4, 13):
        a = math.radians(i * 20 + 10)
        for s in (-1, 1):
            e = a + s * math.radians(10.6)
            k.lay(lambda p, e=e: rod(p, (cx + math.cos(e) * 31, 0, cz + math.sin(e) * 31), (cx + math.cos(e) * 45, 22, cz + math.sin(e) * 45), 1.2), WHITE, soft=True)
    # the rods that hold the folds up
    for i in range(18):
        if i in (4, 13):
            continue
        a = math.radians(i * 20 + 10)
        x, z = cx + math.cos(a) * 44, cz + math.sin(a) * 44
        y1 = next((y for y in range(1, 30) if dish.has(round(x), y, round(z))), 14)
        k.fill(round(x), 0, round(z), round(x), y1, round(z), 'polished_andesite').fill(round(x) - 1, 0, round(z) - 1, round(x) + 1, 0, round(z) + 1, 'polished_andesite')
        x2, z2 = cx + math.cos(a) * 38.5, cz + math.sin(a) * 38.5
        k.lay(lambda p, q0=(x, 0.5, z), q1=(x2, 5.5, z2): rod(p, q0, q1, 0.7), 'gray_concrete', soft=True)
    # the battery
    bx0, bz0, bx1, bz1, bh = 3, 3, 17, 17, 23
    k.fill(bx0, 0, bz0, bx1, bh, bz1, RED).fill(bx0, 0, bz0, bx1, 2, bz1, BLACK).fill(bx0, bh - 4, bz0, bx1, bh, bz1, BLACK).fill(bx0, 7, bz0, bx1, 13, bz1, 'white_terracotta')
    for x in (bx0, bx1):
        for z in (bz0, bz1):
            k.fill(x, 0, z, x, bh, z, 'air')
    for way, x, z in (('south', 10, bz1), ('east', bx1, 10), ('north', 10, bz0), ('west', bx0, 10)):
        k.show(words('6V', BLACK), x, 8, z, way)
        ox, oz = DIRS[way]
        k.show(art('.#.|###|.#.' if way in ('south', 'north') else '...|###|...', {'#': 'white_terracotta'}), x, 15, z, way)
    k.fill(bx0 + 1, bh + 1, bz0 + 1, bx1 - 1, bh + 1, bz1 - 1, 'gray_concrete')
    for x, z in ((6, 14), (14, 6)):
        k.lay(lambda p, x=x, z=z: lathe((p[0] - x, p[1] - bh - 1, p[2] - z), [(0, 2.4), (1.4, 2.4), (1.5, 1.5), (4, 1.5), (4.1, 2.3), (5.4, 2.3)]), 'waxed_copper_block')
    for y0, y1 in ((1, 6), (8, 13), (15, 22)):
        k.room((bx0 + 2, y0, bz0 + 2, bx1 - 2, y1, bz1 - 2), floor='polished_andesite')
        for x in range(bx0 + 2, bx1 - 1, 5):
            k.fill(x, y0, bz0 + 2, x, y1, bz0 + 2, 'gray_concrete')
        k.set(10, y1, 10, HANGING)
    k.pierce(10, 1, bz1 - 1, 'south', w=3, h=3, far=4, trim='iron_block')
    # the lowest cell and the one over it have no way to the top one
    k.fill(6, 1, 13, 6, 7, 13, 'stripped_dark_oak_log[axis=y]').rungs(7, 13, 1, 7, 'east', 'stripped_dark_oak_log[axis=y]').air(7, 8, 13, 7, 10, 13)
    k.fill(11, 15, 8, 11, bh + 1, 8, 'stripped_dark_oak_log[axis=y]').rungs(10, 8, 15, bh + 1, 'west', 'stripped_dark_oak_log[axis=y]').air(10, bh + 2, 8, 10, bh + 4, 8)
    k.loot(6, 15, 14, 'east').set(6, 15, 13, 'lantern').loot(14, 8, 6, 'west', kind='barrel').set(13, 8, 6, 'barrel[facing=up]').set(5, 1, 6, 'barrel[facing=up]').set(5, 1, 7, 'barrel[facing=up]').set(5, 2, 6, 'lantern')
    k.note(13, 15, 14, 'Battery', 'It has been flat since the second week. We took a reading every morning. It says nought.', 'The flash does not need it. We went on taking the reading. It gave the morning a shape.', facing='west')
    # the wire from it over the rim
    k.lay(lambda p: string(p, [(14, bh + 4, 6), (18, bh + 5, 9), (20.4, bh + 2, 15), (21, 21.6, 20.6), (24, 17.4, 24), (27.5, 8.4, 27.5), (31, 1, 31)], 1.5), 'red_wool')
    k.trail([(12, bh + 2, 11), (15, bh + 1.5, 14), (20.6, 22, 20.6)], 2.4, 'waxed_cut_copper_slab', full='waxed_cut_copper', under='red_wool', deep=1, clear=3)
    # a ladder behind the folds, up to the rim
    a = math.radians(203)
    x, z = round(cx + math.cos(a) * 46), round(cz + math.sin(a) * 46)
    y1 = max(y for y in range(1, 40) if any(dish.has(x + i, y, z + j) for i in (0, 1) for j in (0, 1)))
    k.fill(x + 1, 0, z, x + 1, y1, z, 'polished_andesite').rungs(x, z, 1, y1, 'west', 'polished_andesite').air(x, y1 + 1, z, x, y1 + 3, z)
    # the people who watched
    def spot(a, r):
        return round(cx + math.cos(math.radians(a)) * r), round(cz + math.sin(math.radians(a)) * r)
    for a, colour in ((10, 'gray'), (30, 'white'), (150, 'light_gray')):
        x, z = spot(a, 41)
        if k.empty(x, 1, z) and k.empty(x + 1, 1, z):
            k.bed(x, 1, z, 'east', colour)
        x, z = spot(a + 4, 40)
        k.set(x, 1, z, 'barrel[facing=up]').set(x, 2, z, 'lantern')
    x, z = spot(170, 41)
    k.set(x, 1, z, 'campfire').bench(x - 1, 1, z + 3, 'north', 3).set(x + 2, 1, z - 2, 'barrel[facing=up]')
    x, z = spot(330, 41)
    k.table(x, 1, z, 3, 1, 'birch', things=(None, 'white_candle[candles=3,lit=true]', 'flower_pot')).chair(x + 1, 1, z + 1, 'south', 'birch_stairs').chair(x, 1, z - 1, 'north', 'birch_stairs')
    x, z = spot(350, 40)
    k.loot(x, 1, z, 'east', kind='barrel').set(x, 1, z + 1, 'crafting_table')
    for a in (10, 50, 130, 170, 190, 250, 290, 330, 350):
        x, z = spot(a, 41)
        y = next((y for y in range(3, 26) if dish.has(x, y, z)), None)
        if y and k.empty(x, y - 1, z):
            k.set(x, y - 1, z, HANGING)
    x, z = spot(79, 34)
    k.note(cx - 5, 1, cz + 33, 'Dish Log', 'The dish gathers it all to a point. The point is looking back.',
           'Stand behind something when it whines. Do not look at it when it opens. The floor turns over every so often. Nobody here has found the hand that does it.', facing='north')
    k.note(*(lambda q: (q[0], 1, q[1]))(spot(322, 40)), 'Under the Folds', 'Eighteen folds, two of them gone. There is a red point in each. We tried to find one spot on the floor from where you cannot see it.', 'There is one. It is where it hangs.', facing='north')
    k.lair((cx, 1, cz), (cx, 1, cz + 41))
    white(k, 0.2)
    b = last(k)
    pockets(k, WHITE)
    return b


# the subject


MAN = [(-3, 0), (-1, 0), (-0.6, 9), (0.6, 9), (1, 0), (3, 0), (3.4, 10), (3.2, 18), (5.2, 9.6), (6.6, 10.2), (5, 21), (2, 22.4), (1.4, 23.4), (2.6, 25), (2.6, 28), (1.6, 30.4), (-1.6, 30.4), (-2.6, 28), (-2.6, 25), (-1.4, 23.4), (-2, 22.4),
       (-5, 21), (-6.6, 10.2), (-5.2, 9.6), (-3.2, 18), (-3.4, 10)]
SHIELD = MAN[:8] + [(5.4, 21.4), (6.2, 27), (4.4, 30.6), (3.2, 30), (4.4, 27), (2.6, 23.4), (1.4, 23.4)] + MAN[13:]


def lie(k, points, x0, z0, way, scale, block=BLACK, soft=True):
    """A flat figure on the ground: its feet at x0, z0 and its head along way, in degrees."""
    a = math.radians(way)
    X, Z = np.mgrid[0:k.size[0], 0:k.size[2]].astype(float)
    u, v = (-(X - x0) * math.sin(a) + (Z - z0) * math.cos(a)) / scale, ((X - x0) * math.cos(a) + (Z - z0) * math.sin(a)) / scale
    for x, z in np.argwhere(outline(points, u, v)).tolist():
        if not soft or k.empty(x, 0, z):
            k.set(x, 0, z, block)
    return k


def the_flash(c):
    W, H, D = 98, 80, 98
    b = c.build('flashbulb_the_flash', (W, H, D), 'the subject: the flash itself, held. It is a star as high as a church with its edges drawn in black, because otherwise nobody would see it against this sky. It stands on '
                'five of its rays and one of them is the stair. Whoever stood round it when it went off has left a shadow and nothing else')
    k = Deep(b)
    cx, cy, cz = 49, 34, 49
    O = (cx, cy, cz)

    def ray(yaw, lift, w0, long_):
        """A spike with four sides. Gives its own measure: along, and the two across."""
        a, e = math.radians(yaw), math.radians(lift)
        d = (math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a))
        side = (-math.sin(a), 0.0, math.cos(a))
        up = (-math.sin(e) * math.cos(a), math.cos(e), -math.sin(e) * math.sin(a))
        own = lambda p: tuple(sum((p[i] - O[i]) * q[i] for i in range(3)) for q in (d, side, up))
        wide = lambda s: w0 * (1 - (s - 8) / (long_ - 8))
        return own, wide, long_, d

    legs = [ray(a, -42, 7.4, 78) for a in (90, 162, 234, 306, 18)]
    level = [ray(a, 6, 6.4, 45) for a in (126, 198, 270, 342, 54)]
    high = [ray(a, 46, 5.6, 40) for a in (90, 162, 234, 306, 18)]
    crown = [ray(0, 90, 5.8, 42)]
    star = None
    for n, (own, wide, long_, d) in enumerate(legs + level + high + crown):
        def rule(p, own=own, wide=wide, long_=long_):
            s, u, v = own(p)
            w = wide(s)
            return np.maximum(np.maximum(np.maximum(np.abs(u), np.abs(v)) - w, 4 - s), np.maximum(s - long_, -p[1] - 0.4))

        def skin(x, y, z, own=own, wide=wide):
            s, u, v = own((x, y, z))
            w = wide(s)
            if min(abs(u), abs(v)) > w - 1.15 or s > 8 and w < 1.1:
                return BLACK
            return 'ochre_froglight' if s < 12 else HALO if s < 17 else WHITE
        one = k.lay(rule, skin)
        star = one if star is None else star | one
    core = k.lay(lambda p: ball((p[0] - cx, p[1] - cy, p[2] - cz), 12.6), lambda x, y, z: 'ochre_froglight' if (x + y * 2 + z * 3) % 5 else 'pearlescent_froglight', soft=True)
    # the middle, where it is still going off
    fy = 27
    middle = k.room(lambda p: np.maximum(ball((p[0] - cx, p[1] - cy, p[2] - cz), 10.8), fy + 0.5 - p[1]), floor='smooth_quartz', wall=WHITE, roof=WHITE)
    k.lay(lambda p: ball((p[0] - cx, p[1] - 37, p[2] - cz), 3.3), 'sea_lantern')
    for a in range(0, 360, 36):
        for e in (-24, 10, 40):
            q = [(cx + math.cos(math.radians(a + e)) * r * math.cos(math.radians(e)), 37 + r * math.sin(math.radians(e)), cz + math.sin(math.radians(a + e)) * r * math.cos(math.radians(e))) for r in (3, 7.5 if (a + e) % 3 else 9.5)]
            k.lay(lambda p, q=q: rod(p, q[0], q[1], 0.45), 'white_stained_glass_pane', soft=True)
    # the stair in one of the rays
    own, wide, long_, d = legs[0]
    k.room(lambda p: np.maximum(np.maximum(np.abs(own(p)[1]) - 1.6, np.abs(own(p)[2]) - np.maximum(1.4, wide(own(p)[0]) - 1.7)), np.maximum(9 - own(p)[0], 0.5 - p[1])))
    z = cz + 9
    steps = []
    for y in range(fy, 0, -1):
        steps.append((y, z))
        z += 1 if y % 9 else 2
    for (y, z), nxt in zip(steps, steps[1:] + [(0, steps[-1][1] + 2)]):
        for x in (cx - 1, cx, cx + 1):
            k.set(x, y, z, 'quartz_stairs[facing=north]')
            for q in range(z + 1, nxt[1]):
                k.set(x, y - 1, q, 'smooth_quartz')
            for j in range(1, 4):
                if 0 < y + j:
                    k.air(x, y + j, z, x, y + j, z)
            k.soft(x, y - 1, z, 'smooth_quartz')
            for q in range(z + 1, nxt[1]):
                k.air(x, y, q, x, y + 2, q)
            for q in range(z, nxt[1]):
                for j in range(y - 2, 0, -1):
                    if not k.empty(x, j, q) or not star.has(x, j, q):
                        break
                    k.set(x, j, q, WHITE)
    ez = steps[-1][1]
    for z in range(ez, ez + 7):
        for x in (cx - 1, cx, cx + 1):
            k.air(x, 1 if z > ez else 2, z, x, 4, z).set(x, 0, z, 'smooth_quartz')
    k.air(cx - 1, fy + 1, cz + 6, cx + 1, fy + 4, cz + 10).fill(cx - 1, fy, cz + 6, cx + 1, fy, cz + 8, 'smooth_quartz')
    # what it saw: one flat black thing at the end of each of the level rays
    things = {126: '#.#.#|#.#.#|#####|.###.|.###.', 198: '.#.#.|.#.#.|#####|#####|#####', 270: '#....|##..#|#####|.###.|.#.#.', 342: '#....|#....|####.|#..#.|#..#.', 54: '#####|#.#.#|#####|#...#|#####'}
    for (own, wide, long_, d), yaw in zip(level, (126, 198, 270, 342, 54)):
        a = math.radians(yaw)
        room = k.room(lambda p: np.maximum(np.maximum(np.abs(own(p)[1]), np.abs(own(p)[2])) - (wide(own(p)[0]) - 1.5), np.maximum(7 - own(p)[0], own(p)[0] - 18.6)))
        look = art(things[yaw], {'#': BLACK})
        X, Y, Z = k.places
        along, u, v = own(k.places)
        m = star.m & np.broadcast_to((along >= 18.6) & (along < 20.4) & (np.maximum(np.abs(u), np.abs(v)) < wide(19.0) - 1.0), star.m.shape)
        for x, y, z in np.argwhere(m).tolist():
            q = own((x, y, z))
            k.set(x, y, z, look(q[1] + 0.01, q[2] + 2.5) or WHITE)
        k.trail([(cx + math.cos(a) * r, y, cz + math.sin(a) * r) for r, y in ((4.5, fy + 1), (11.5, fy + 4.5), (18, fy + 6))], 3.2, 'smooth_quartz_slab', full='smooth_quartz', under='smooth_quartz', deep=1, clear=3)
        k.set(cx + math.cos(a) * 15, fy + 9, cz + math.sin(a) * 15, 'light[level=15]')
    # up through the light into the ray that points at the sky
    ty = 64
    own, wide, long_, d = crown[0]
    k.room(lambda p: np.maximum(np.maximum(np.maximum(np.abs(p[0] - cx), np.abs(p[2] - cz)) - (wide(p[1] - cy) - 1.6), 43 - p[1]), p[1] - ty - 0.5))
    k.fill(cx, fy, cz - 1, cx, 57, cz - 1, 'quartz_pillar[axis=y]').air(cx, fy + 1, cz, cx, 60, cz).rungs(cx, cz, fy + 1, 57, 'south', 'quartz_pillar[axis=y]')
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 3, cz + 4):
            if (x, z) != (cx, cz) and k.empty(x, 57, z):
                k.set(x, 57, z, 'smooth_quartz')
    k.air(cx, 58, cz, cx, 60, cz)
    k.loot(cx - 1, 58, cz - 1, 'south').set(cx + 1, 58, cz - 1, 'light[level=15]')
    for way, (ox, oz) in DIRS.items():
        k.pierce(cx + ox * 1, 59, cz + oz * 1, way, w=1, h=2, glass='white_stained_glass', far=6)
    k.loot(cx - 6, fy + 1, cz + 3, 'east', kind='barrel').set(cx - 6, fy + 1, cz + 4, 'barrel[facing=up]')
    k.note(cx + 5, fy + 1, cz + 4, 'Subject Record', 'Copy E4. Subject: the flash that took the photograph in D4. One exposure. It has not finished going off.',
           'We have measured it at one four-hundredth of a second. We have been measuring for nine months.', 'The pictures taken from this side show a very bright room and nobody in it.', facing='west')
    k.note(cx + 1, 58, cz + 1, 'Exposure', 'A hand. A cake. A dog. A chair. A face. It saw five things and then it was over.', 'We have asked at every camp. Nobody had a dog.', facing='north')
    k.zone('subject', cx - 4, fy + 1, cz - 4, cx + 4, fy + 6, cz + 4)
    # bits of the glass that are still on their way
    for i in range(46):
        own, wide, long_, d = k.rng.choice(level + high)
        s = k.rng.uniform(16, long_ - 6)
        a = k.rng.uniform(0, TAU)
        base = [O[j] + d[j] * s for j in range(3)]
        side = (-d[2], 0.3, d[0])
        out = [base[j] + side[j] * math.cos(a) * (wide(s) + 1.2) + (math.sin(a) * (wide(s) + 1.2) if j == 1 else 0) for j in range(3)]
        pose = Pose(out, k.rng.uniform(0, 360), k.rng.uniform(-60, 60), 0)
        k.lay(lambda p: box(pose(p), 1.7, 0.45, 1.2), ('light_blue_stained_glass', 'glass')[i % 2], soft=True)
    # whoever stood there
    for i, a in enumerate((54, 72, 108, 126, 144, 180, 198, 216, 252, 270, 288, 324, 342, 0)):
        r = 17 + (i * 5) % 7
        lie(k, SHIELD if i % 3 == 1 else MAN, cx + math.cos(math.radians(a)) * r, cz + math.sin(math.radians(a)) * r, a, 0.78 + 0.06 * (i % 3))
    white(k, 2.6)
    return last(k)


# the thin point


def person(u, v, dress=False):
    """Somebody who stands with their legs apart, thirty high, as what is inside their outline."""
    head = np.hypot(u, (v - 27.4) * 0.9) - 2.8
    neck = np.maximum(np.abs(u) - 1.4, np.abs(v - 24) - 2)
    body = np.maximum(np.abs(u) - np.interp(v, [10, 13, 20, 22.4, 23.6], [3.4, 2.9, 4.1, 3.7, 1.6]), np.abs(v - 17) - 6.6)
    if dress:
        body = np.minimum(body, np.maximum(np.abs(u) - np.interp(v, [6, 14], [5.4, 2.9]), np.abs(v - 10) - 4.2))
    legs = np.maximum(np.abs(np.abs(u) - np.interp(v, [0, 12], [2.5, 1.9])) - 1.25, np.abs(v - 5.6) - 6.6)
    return np.minimum(np.minimum(head, neck), np.minimum(body, legs))


def posed_hole(c):
    W, H, D = 84, 60, 88
    b = c.build('flashbulb_posed_hole', (W, H, D), 'a photograph as high as a house, standing up by itself, with the group cut out of it. They had their arms round each other, so it is one hole. The light that went through '
                'them still lies on the ground. The smallest one moved, so she is a smear and she is still here')
    k = Deep(b)
    x0, x1, top, zb, zf = 5, 78, 51, 22, 26
    X, Y = np.mgrid[0:W, 0:H].astype(float)
    people = [(14.5, 1.16, False), (28, 1.06, True), (41.5, 1.26, False), (55, 1.1, True), (68.5, 1.2, False)]
    gone = np.full(X.shape, 9.0)
    for x, q, dress in people:
        gone = np.minimum(gone, person((X - x) / q, Y / q, dress) * q)
    for (xa, qa, _), (xb, qb, _) in zip(people, people[1:]):
        a, e = (xa + 2.5 * qa, 21.6 * qa), (xb - 1.0 * qb, 22.2 * qb)
        t = np.clip(((X - a[0]) * (e[0] - a[0]) + (Y - a[1]) * (e[1] - a[1])) / ((e[0] - a[0]) ** 2 + (e[1] - a[1]) ** 2), 0, 1)
        gone = np.minimum(gone, np.hypot(X - a[0] - (e[0] - a[0]) * t, Y - a[1] - (e[1] - a[1]) * t) - 1.7)
    g = X - 41.5
    girl = np.minimum(np.minimum(np.hypot(g, Y - 18) - 3.1, np.hypot(np.abs(g) - 4.2, Y - 18.6) - 1.5), np.minimum(np.maximum(np.abs(g) - np.interp(Y, [6, 15.5], [4.6, 1.7]), np.abs(Y - 10.6) - 5.2), np.maximum(np.abs(np.abs(g) - 1.7) - 0.9, np.abs(Y - 2.6) - 3.6)))
    smear = np.minimum.reduce([np.roll(girl, q, 0) for q in (1, 2, 3, 4)])
    girl = np.where((girl > 0) & (smear <= 0) & (Y % 2 == 0) & (Y > 5), -0.01, girl)
    edge = np.maximum(np.maximum(x0 - X + 0.9 * np.abs(np.sin(Y * 0.55)), X - x1 + 0.9 * np.abs(np.sin(Y * 0.55 + 1))), Y - top + 0.9 * np.abs(np.sin(X * 0.55)))
    paper = (edge <= 0) & (gone > 0) | (girl <= 0)
    hole = (gone <= 0) & (girl > 0) & (Y >= 1)
    frame = np.maximum(np.maximum(x0 + 4 - X, X - x1 + 4), np.maximum(Y - top + 4, 5 - Y)) > 0

    def printed(x, y, z):
        """The picture as it was printed: a wall, a tree, flags on a string and somebody who would not keep still."""
        if girl[x, y] <= 0:
            u = x - 41.5
            if girl[x, y] == -0.01:
                return 'light_gray_wool'
            if y == 18 and abs(abs(u) - 1.5) < 0.6:
                return RED
            if math.hypot(u, y - 18) < 3.2:
                return BLACK if y > 19 or abs(u) > 2.6 else 'white_wool'
            return BLACK if y > 16 or y < 2 else 'white_wool' if y in (14, 15) or y < 6 else BLACK if y == 7 else 'light_gray_concrete' if (x + y) % 4 else 'white_wool'
        if frame[x, y]:
            return WHITE
        sag = 42 - 4 * abs(math.sin((x - 9) * math.pi / 22))
        if sag - 4.2 < y <= sag and abs((x % 5) - 2) < (y - sag + 4.4) * 0.62:
            return (BLACK, 'light_gray_concrete', 'gray_concrete')[x // 5 % 3]
        if abs(y - sag - 0.4) < 0.7:
            return BLACK
        if math.hypot(x - 72, (y - 31) * 0.8) < 9 + math.sin(x * 1.7) + math.cos(y * 1.3) or abs(x - 72.5) < 1.6 and y < 26:
            return 'gray_concrete_powder' if (x * 3 + y * 5) % 7 else BLACK
        if y < 37:
            return 'gray_concrete_powder' if y % 4 == 3 or (x + (y // 4 % 2) * 4) % 8 == 0 else 'gray_concrete'
        return 'light_gray_concrete_powder' if waves(x, y, 3, 3.2) > 0.25 else 'light_gray_concrete'

    for x, y in np.argwhere(paper).tolist():
        for z in range(zb, zf + 1):
            k.set(x, y, z, printed(x, y, z) if z == zf else WHITE)
    # the cut goes through clean and it is cold in there
    for x, y in np.argwhere(hole).tolist():
        for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + a < W and 0 <= y + e < H and paper[x + a, y + e] and girl[x + a, y + e] > 0:
                for z in range(zb + 1, zf):
                    k.set(x + a, y + e, z, 'packed_ice' if (x + y + z) % 4 else 'blue_ice') if e != -1 else k.set(x + a, y + e, z, 'light_blue_concrete')
    for x in range(x0, x1 + 1):
        for z in range(zb, zf + 1):
            if k.empty(x, 0, z):
                k.set(x, 0, z, 'light_blue_concrete' if zb < z < zf else WHITE)
    # what is written on the back
    k.show(words('ALL OF US', 'light_gray_concrete'), 41, 43, zb, 'north')
    # the light on the ground before it
    slope = 0.98
    for x in range(W):
        for z in range(zf + 1, D):
            y = int((z - zf) / slope)
            if y >= H:
                continue
            if paper[x, y] if y > 0 else True:
                if edge[x, y] <= 0:
                    k.set(x, 0, z, BLACK)
            elif hole[x, y]:
                k.set(x, 0, z, {WHITE: 3, 'smooth_quartz': 1})
    # the prop at the back, as on a picture for a desk, with the boards of whoever measures it
    k.lay(lambda p: np.maximum(np.abs(p[0] - 61.5) - (4.6 - 0.03 * p[1]), np.abs((p[2] - 4) - (p[1]) * (17.0 / 44)) - 1.1 + 40 * (p[1] > 44)), {'brown_terracotta': 1})
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[0] - 61.5) - 1.2, np.abs(p[1] - 6) - 1.2), np.abs(p[2] - 14) - 9), 'brown_terracotta', soft=True)
    for y, xa, xb, z1 in ((10, 10, 34, 21), (21, 10, 34, 21)):
        k.fill(xa, y, 17, xb, y, z1, 'birch_planks')
        for x in range(xa, xb + 1, 8):
            k.fill(x, 0, 17, x, y + 3, 17, 'stripped_birch_log[axis=y]')
        for x in range(xa, xb + 1):
            k.soft(x, y + 1, 17, 'birch_fence')
    k.fill(12, 1, 20, 12, 21, 20, 'stripped_birch_log[axis=y]').rungs(13, 20, 1, 21, 'east', 'stripped_birch_log[axis=y]').air(13, 22, 20, 13, 24, 20)
    # through the chest of the first and on over a board from one to the next, as far as the one she stands before
    for x in range(12, 38):
        if not k.empty(x, 22, 23) or not k.empty(x, 22, 24):
            k.air(x, 22, 23, x, 24, 24).set(x, 21, 23, WHITE).set(x, 21, 24, WHITE)
        else:
            k.fill(x, 21, 23, x, 21, 24, 'birch_planks')
    k.air(14, 22, zb - 1, 16, 24, zb + 1).fill(14, 21, zb - 1, 16, 21, zb, 'birch_planks')
    # down into her, from the top of her head
    k.fill(39, 21, 23, 41, 21, 24, BLACK).air(38, 22, 23, 43, 24, 24)
    k.fill(38, 21, 23, 38, 21, 24, 'birch_planks')
    k.air(41, 7, 24, 42, 16, 24).fill(40, 6, 24, 40, 20, 24, BLACK).fill(41, 6, 24, 42, 6, 24, BLACK).air(41, 7, 24, 41, 21, 24).rungs(41, 24, 7, 21, 'east', BLACK).air(41, 22, 24, 41, 24, 24)
    k.loot(43, 7, 24, 'west').set(42, 9, 24, 'light[level=13]')
    # the camp behind it
    k.bed(24, 11, 20, 'east', 'white').bed(28, 11, 20, 'east', 'light_gray').set(26, 11, 20, 'barrel[facing=up]').set(26, 12, 20, 'lantern').table(18, 11, 20, 2, 1, 'birch', things=('white_candle[candles=2,lit=true]', None))
    k.loot(32, 1, 20, 'north', kind='barrel').set(31, 1, 20, 'barrel[facing=up]').set(30, 1, 20, 'lantern').set(20, 1, 20, 'crafting_table').set(21, 1, 20, 'smoker[facing=north,lit=true]').bench(24, 1, 13, 'south', 3)
    k.note(30, 1, zf + 3, 'Thin Point', 'Where the tunnel opened the nearest thing was a group of people lined up to be photographed. They were taken with their arms round each other. What is left is the shape. It is cut straight through and it is cold in there.',
           'If you are reading this you know what the next copy is made of. It is a smile held for a photograph that is never taken.', facing='south')
    k.note(30, 22, 20, 'On the Back', 'All of us, it says, in pencil. There are five holes and one little girl.', 'She must have moved. You are told not to. It is the only thing they ever tell you.', facing='north')
    k.zone('thin', 34, 1, zb, 52, 5, zf + 4)
    white(k, 1.6)
    return last(k)


# the post


def post(c):
    W, H, D = 68, 60, 96
    b = c.build('flashbulb_post', (W, H, D), 'the camp in this copy, tied to the one shadow that never moves. It is the shadow of whoever took the photograph: it runs flat over the ground from a pair of shoes and then '
                'stands up, as high as a house, with the camera at its face and the flash in the air. There is nobody in the shoes')
    k = Deep(b)
    cx, zb, zf, q = 34, 14, 20, 1.42
    dark = {UMBRA: 7, BLACK: 1}
    X, Y = np.mgrid[0:W, 0:H].astype(float)
    u, v = (X - cx) / q, Y / q
    # from the hips up it stands: a coat, one arm at the camera, the other holds the flash up
    line = lambda pts, r: np.minimum.reduce([(lambda t, a=a, e=e: np.hypot(u - a[0] - (e[0] - a[0]) * t, v - a[1] - (e[1] - a[1]) * t))(np.clip(((u - a[0]) * (e[0] - a[0]) + (v - a[1]) * (e[1] - a[1])) / ((e[0] - a[0]) ** 2 + (e[1] - a[1]) ** 2), 0, 1)) for a, e in zip(pts, pts[1:])]) - r
    coat = np.maximum(np.abs(u) - np.interp(v, [0, 9, 16, 19.4, 21], [6.6, 5.4, 6.4, 6.0, 2.0]), v - 21)
    head = np.minimum(np.hypot(u, (v - 25.2) * 0.86) - 3.6, np.maximum(np.maximum(np.abs(u) - 6.2, np.abs(v - 28.0) - 0.7), 0 * v))
    hat = np.maximum(np.abs(u) - np.interp(v, [28, 32], [4.0, 3.3]), np.abs(v - 30) - 2.2)
    camera = np.maximum(np.abs(u + 0.6) - 4.6, np.abs(v - 23.6) - 2.3)
    lens = np.maximum(np.abs(u + 7.0) - 2.4, np.abs(v - 23.4) - 1.7)
    arm = line([(-5.0, 18.4), (-8.4, 15.6), (-4.4, 21.6)], 1.7)
    raised = line([(5.0, 18.6), (10.4, 20.0), (12.0, 29.0)], 1.7)
    grip = np.maximum(np.abs(u - 12.1) - 0.9, np.abs(v - 31) - 3.4)
    dish = np.maximum(np.hypot(u - 12.1, v - 36.4) - 3.7, 0 * v)
    shade = np.minimum.reduce([coat, head, hat, camera, lens, arm, raised, grip, dish])
    for x, y in np.argwhere(shade <= 0).tolist():
        for z in range(zb, zf + 1):
            k.set(x, y, z, dark)
    body = Body(k.body(lambda p: np.abs(p[2] - (zb + zf) / 2) - (zf - zb) / 2).m & np.broadcast_to((shade <= 0)[:, :, None], (W, H, D)))
    # the camera and the brim of the hat stand out a little, or nobody would know it for one
    for x, y in np.argwhere(camera <= 0).tolist():
        k.set(x, y, zf + 1, BLACK).set(x, y, zf + 2, BLACK)
    for x, y in np.argwhere(np.maximum(np.abs(u) - 6.2, np.abs(v - 28.0) - 0.7) <= 0).tolist():
        k.set(x, y, zf + 1, BLACK).set(x, y, zf + 2, BLACK)
    for x, y in np.argwhere(np.maximum(np.abs(u + 3.6) - 0.9, np.abs(v - 26.6) - 0.7) <= 0).tolist():
        k.set(x, y, zf + 1, 'iron_block')
    # what is glass in it and what is lit
    for x, y in np.argwhere(np.hypot(u - 12.1, v - 36.4) <= 2.7).tolist():
        k.set(x, y, zf, 'white_stained_glass').fill(x, y, zb + 1, x, y, zf - 1, 'air').set(x, y, zb + 1, 'iron_block')
    fx, fy_ = round(cx + 12.1 * q), round(36.4 * q)
    k.fill(fx - 1, fy_ - 1, zb + 3, fx + 1, fy_ + 1, zb + 3, 'sea_lantern').set(fx, fy_, zb + 2, 'iron_block')
    # from the hips down it lies: two legs over the ground to a pair of shoes
    for sgn in (-1, 1):
        a, e = (cx + sgn * 4.0 * q, zf - 1), (cx + sgn * 3.4 * q, 80)
        k.lay(lambda p, a=a, e=e: np.maximum(rod((p[0], 0 * p[1], p[2]), (a[0], 0, a[1]), (e[0], 0, e[1]), 3.6, 2.7), np.abs(p[1]) - 0.4), BLACK)
    k.lay(lambda p: np.maximum(np.maximum(np.abs(p[0] - cx) - (6.6 * q - (p[2] - zf) * 0.12), np.abs(p[2] - zf - 6) - 7), np.abs(p[1]) - 0.4), BLACK)
    for sgn in (-1, 1):
        sx = cx + sgn * 6
        sole = lambda p, sx=sx: np.maximum(np.maximum(np.abs(p[0] - sx) - np.interp(p[2], [76, 78, 82, 87, 91, 93], [2.2, 3.0, 2.6, 3.5, 3.1, 1.6]), np.abs(p[2] - 84.5) - 8.6), np.abs(p[1] - 1) - 1)
        k.lay(sole, 'brown_terracotta')
        shoe = k.lay(lambda p, sx=sx: np.maximum(np.maximum(np.abs(p[0] - sx) - np.interp(p[2], [76, 78, 82, 87, 91, 92.6], [2.0, 2.8, 2.4, 3.2, 2.8, 1.2]), np.abs(p[2] - 84.4) - 8.2), np.maximum(2 - p[1], p[1] - np.interp(p[2], [76, 82, 84, 87, 92.6], [7.4, 7.0, 5.6, 4.8, 3.4]))), 'stripped_dark_oak_wood[axis=y]')
        k.cut(lambda p, sx=sx: np.maximum(np.maximum(np.abs(p[0] - sx) - 1.6, np.abs(p[2] - 79.8) - 2.8), 2.5 - p[1]))
        for z in (84, 86, 88):
            y = max(y for y in range(12) if shoe.has(sx, y, z))
            k.fill(sx - 1, y + 1, z, sx + 1, y + 1, z, 'white_wool')
    k.fill(cx + 8, 5, 83, cx + 10, 5, 83, 'white_wool').fill(cx + 10, 1, 84, cx + 10, 5, 84, 'white_wool').fill(cx + 10, 1, 85, cx + 12, 1, 85, 'white_wool')
    # rooms in the dark: hips, chest, head. Everybody who sleeps here sleeps in somebody
    inside = body.deep(1)
    fl = (0, 9, 18, 30)
    for y0, y1 in ((1, 8), (10, 17), (19, 27), (31, 37)):
        k.room((0, y0, zb + 1, W, y1, zf - 1), within=inside, floor='dark_oak_planks', wall=None)
    for y in (0, 9, 18, 30):
        for x in range(W):
            for z in range(zb + 1, zf):
                if inside.has(x, max(1, y), z) and (y == 0 or inside.has(x, y + 1, z)):
                    k.set(x, y, z, 'dark_oak_planks')
    k.air(cx - 1, 1, zf, cx + 1, 3, zf).fill(cx - 2, 0, zf, cx + 2, 0, zf + 1, 'polished_blackstone').fill(cx - 2, 4, zf + 1, cx + 2, 4, zf + 1, BLACK).fill(cx - 2, 1, zf + 1, cx - 2, 3, zf + 1, BLACK).fill(cx + 2, 1, zf + 1, cx + 2, 3, zf + 1, BLACK)
    k.pierce(cx, 1, zb + 1, 'north', w=3, h=3, far=4)
    # a window between the buttons of the coat, and the camera has a real one
    for y in (12, 21):
        for x in (cx - 1, cx, cx + 1):
            k.fill(x, y, zf, x, y + 1, zf, 'gray_stained_glass')
        k.fill(cx - 1, y, zb, cx + 1, y + 1, zb, 'gray_stained_glass')
    k.lay(lambda p: np.maximum(np.hypot(p[0] - cx + 0.6 * q, p[1] - 23.6 * q) - 2.3, np.abs(p[2] - zf - 1) - 1.4), 'light_blue_stained_glass')
    k.lay(lambda p: np.maximum(np.maximum(np.abs(np.hypot(p[0] - cx + 0.6 * q, p[1] - 23.6 * q) - 3) - 0.6, np.abs(p[2] - zf - 2.4) - 1.2), 0 * p[0]), 'iron_block')
    # ladders on the shady side, one over the other
    for x, y0, y1 in ((cx + 6, 1, 9), (cx - 7, 10, 18), (cx + 5, 19, 30)):
        side = 1 if x > cx else -1
        if y1 == 30:
            k.fill(x, y0, zb + 1, x, y1, zb + 1, 'stripped_dark_oak_log[axis=y]').rungs(x, zb + 2, y0, y1, 'south', 'stripped_dark_oak_log[axis=y]').air(x, y1 + 1, zb + 2, x, y1 + 3, zb + 2)
        else:
            k.fill(x, y0, zb + 1, x, y1, zb + 1, 'stripped_dark_oak_log[axis=y]').rungs(x, zb + 2, y0, y1, 'south', 'stripped_dark_oak_log[axis=y]').air(x, y1 + 1, zb + 2, x, y1 + 3, zb + 2)
    # the arm, and the ladder up it to the flash
    ax = lambda y: round(cx + float(np.interp(y / q, [20, 29, 36], [10.4, 12.0, 12.1])) * q)
    way = [(cx + 5 * q, 26, 17), (cx + 7.4 * q, 28, 17), (cx + 10.4 * q, 28.5, 17)]
    k.trail(way, 2.2, 'dark_oak_slab', full='dark_oak_planks', clear=3)
    lx = round(cx + 11.4 * q)
    k.air(lx, 28, 17, lx, 50, 17).fill(lx + 1, 27, 17, lx + 1, 50, 17, 'stripped_dark_oak_log[axis=y]').rungs(lx, 17, 28, 48, 'west', 'stripped_dark_oak_log[axis=y]')
    for x in range(fx - 3, fx + 4):
        for z in range(zb + 2, zf):
            if (x, z) != (lx, 17) and k.empty(x, 48, z) and math.hypot(x - fx, 48 - fy_) < 4.6:
                k.set(x, 48, z, 'iron_block')
    k.air(lx, 49, 17, lx, 51, 17)
    k.loot(fx + 1, 49, 18, 'west')
    # a home
    k.bed(cx - 6, 10, 17, 'west', 'white').bed(cx + 5, 10, 18, 'east', 'light_gray').set(cx - 5, 10, 18, 'barrel[facing=up]').set(cx - 5, 11, 18, 'lantern').set(cx + 4, 10, 18, 'barrel[facing=up]').set(cx + 4, 11, 18, 'white_candle[candles=3,lit=true]')
    k.set(cx - 7, 1, 18, 'crafting_table').set(cx - 6, 1, 18, 'smoker[facing=north,lit=true]').set(cx - 8, 1, 18, 'barrel[facing=up]').loot(cx - 8, 1, 16, 'east', kind='barrel').set(cx - 8, 2, 18, 'lantern')
    k.table(cx - 2, 19, 18, 4, 1, 'dark_oak', things=(None, 'white_candle[candles=2,lit=true]', None, 'flower_pot')).chair(cx - 1, 19, 17, 'north', 'dark_oak_stairs').chair(cx + 1, 19, 17, 'north', 'dark_oak_stairs').shelves(cx - 6, 19, zb + 1, 'south', 3, 3)
    k.note(cx + 6, 1, 18, 'Post 4-E', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
           'The strip under the camp does not move. We checked it against every flash. We have walked to the far end of it and there is nothing standing there.', facing='west')
    k.note(cx + 2, 31, 18, 'From the Eye of It', 'You can see where they stood from here. All of them, in a row, with their arms round each other.', 'It is a good picture. He was a good photographer. We have never found him either.', facing='west')
    k.note(cx + 6, 1, 76, 'Size Eleven', 'Brown leather, laced, one lace undone. Still warm on the first day. We do not check any more.', facing='south')
    for x, y, z in ((cx - 3, 8, 17), (cx + 3, 8, 17), (cx, 17, 17), (cx, 27, 17), (cx - 2, 38, 17)):
        t = next((t for t in range(y - 3, y + 8) if k.block(x, t, z)), None)
        if t and k.empty(x, t - 1, z):
            k.set(x, t - 1, z, HANGING)
    k.zone('post', cx - 9, 1, zb + 1, cx + 9, 8, zf - 1).zone('bed', cx - 8, 10, 16, cx + 8, 12, 18).zone('store', cx - 9, 1, 15, cx - 6, 3, 19).zone('bench', cx - 7, 1, 17, cx - 5, 3, 19)
    # tied to it, in case
    for (x, y, z), (px, pz) in (((cx - 9, 20, zf), (12, 40)), ((cx + 9, 20, zf), (56, 40)), ((cx - 7, 18, zb), (14, 3)), ((cx + 7, 18, zb), (54, 3))):
        k.lay(lambda p, a=(x, y, z), e=(px, 2, pz): string(p, [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2 - 1.4, (a[2] + e[2]) / 2), e], 0.62), 'stripped_birch_wood', soft=True)
        k.fill(px - 1, 0, pz - 1, px + 1, 0, pz + 1, BLACK).fill(px, 1, pz, px, 3, pz, 'stripped_birch_log[axis=y]')
    white(k, 3.4)
    return last(k)


# the birdie


def birdie(c):
    W, H, D = 84, 66, 74
    b = c.build('flashbulb_birdie', (W, H, D), 'the toy bird everybody was told to look at, on its stick, with the rubber ball that makes it chirp. The shadow it throws has stood up behind it and it is not the shadow of a bird. '
                'The crew lives in the cat. The bird has not been told, and the way to it leads out over the claws')
    k = Deep(b)
    cx, zb, zf, q = 33, 14, 21, 1.22
    X, Y = np.mgrid[0:W, 0:H].astype(float)
    u, v = (X - cx) / q, Y / q

    def line(pts, r0, r1):
        n, out = len(pts) - 1, None
        for i, (a, e) in enumerate(zip(pts, pts[1:])):
            t = np.clip(((u - a[0]) * (e[0] - a[0]) + (v - a[1]) * (e[1] - a[1])) / ((e[0] - a[0]) ** 2 + (e[1] - a[1]) ** 2), 0, 1)
            d = np.hypot(u - a[0] - (e[0] - a[0]) * t, v - a[1] - (e[1] - a[1]) * t) - (r0 + (r1 - r0) * (i + t) / n)
            out = d if out is None else np.minimum(out, d)
        return out
    coat = np.maximum(np.abs(u) - np.interp(v, [0, 5, 14, 24, 30], [13.5, 13.8, 11.4, 8.0, 6.0]), v - 30)
    head = np.hypot(u * 0.92, v - 35.4) - 9.2
    ears = np.minimum(*[np.where(outline([(s * 1.8, 41), (s * 9.0, 38), (s * 9.4, 49.6)], u, v), -1.0, 1.0) for s in (-1, 1)])
    tail = line([(-10, 2.4), (-19, 2.6), (-24.5, 7), (-24, 15), (-19.6, 20), (-21.4, 25.4)], 2.7, 1.9)
    paw = np.minimum(line([(6, 19), (14.6, 19.6), (19, 26), (20.4, 33)], 3.4, 2.7), np.hypot(u - 20.8, v - 35.4) - 4.0)
    toes = np.minimum(np.hypot((u + 6.4) * 0.8, v - 1.4) - 3.2, np.hypot((u - 6.4) * 0.8, v - 1.4) - 3.2)
    shade = np.minimum.reduce([coat, head, ears, tail, paw, toes])
    solid = Body(np.broadcast_to((shade <= 0)[:, :, None], (W, H, D)) & (np.arange(D) >= zb) & (np.arange(D) <= zf))
    k.write(solid.m, {UMBRA: 7, BLACK: 1})
    # whiskers, and what looks out of it
    for s in (-1, 1):
        for d in (-0.16, 0.02, 0.2):
            k.lay(lambda p, s=s, d=d: rod(p, (cx + s * 7, 33.4 * q, zf + 1), (cx + s * 21, (33.4 + d * 15) * q, zf + 1.4), 0.62), BLACK, soft=True)
        for x, y in np.argwhere(np.abs(u - s * 4.1) * 0.62 + np.abs(v - 36.6 - s * (u - s * 4.1) * 0.22) - 2.9 <= 0).tolist():
            slit = abs((x - cx) / q - s * 4.1) < 0.5
            k.fill(x, y, zb + 2, x, y, zf - 1, 'air').set(x, y, zf, 'black_stained_glass' if slit else RED)
    k.fill(round(cx - 1), round(32.4 * q), zf + 1, round(cx + 1), round(33 * q), zf + 1, 'red_terracotta')
    # rooms in it, one over the other
    inside = solid.deep(1)
    floors = (0, 9, 18, 27, 37)
    for y0, y1 in zip(floors, floors[1:] + (52,)):
        k.room((8, y0 + 1, zb + 1, 48, y1 - 1, zf - 1), within=inside)
        for x in range(8, 49):
            for z in range(zb + 1, zf):
                if inside.has(x, max(1, y0), z) and (y0 == 0 or inside.has(x, y0 + 1, z)):
                    k.set(x, y0, z, 'dark_oak_planks')
    for i, (y0, y1) in enumerate(zip(floors, floors[1:])):
        x = cx + (7 if i % 2 == 0 else -5) if i < 3 else cx - 3
        k.fill(x, y0 + 1, zb + 1, x, y1, zb + 1, 'stripped_dark_oak_log[axis=y]').rungs(x, zb + 2, y0 + 1, y1, 'south', 'stripped_dark_oak_log[axis=y]').air(x, y1 + 1, zb + 2, x, y1 + 3, zb + 2)
    k.air(cx - 1, 1, zf, cx, 3, zf).door(cx - 1, 1, zf, 'south', 'dark_oak_door', double=True)
    for y in (12, 21):
        for x in (cx - 1, cx, cx + 1):
            k.fill(x, y, zb, x, y + 1, zb, 'gray_stained_glass')
    lamps = [(cx - 6, 8), (cx + 5, 8), (cx - 5, 17), (cx + 5, 17), (cx, 26), (cx, 36), (cx + 5, 49), (cx - 5, 49)]
    for x, y in lamps:
        t = next((t for t in range(y - 3, y + 6) if k.block(x, t, 18)), None)
        if t and k.empty(x, t - 1, 18):
            k.set(x, t - 1, 18, HANGING)
    # the bird, on a stick, in clockwork yellow
    bx, by, bz = round(cx + 20.8 * q), 33, 45
    yellow = {'yellow_concrete': 6, 'yellow_wool': 1}
    k.lay(lambda p: join(bar(p, (bx, 0, bz), (bx, by - 5, bz), 1.4), lathe((p[0] - bx, p[1], p[2] - bz), [(0, 7), (1, 7), (1.1, 5.6), (2.2, 5.0)])), {'stripped_birch_wood': 3, 'birch_planks': 1})
    shell = lambda p: melt(ball((p[0] - bx, p[1] - by, p[2] - bz), 7.6, 7.2, 9.4), ball((p[0] - bx, p[1] - by - 8.4, p[2] - bz - 6.4), 5.2, 5.0, 5.2), 2.6)
    bird = k.lay(shell, yellow)
    k.lay(lambda p: join(*[rod(p, (bx, by + 8.4 + s * 0.6, bz + 11), (bx, by + 8.2 + s * 2.4, bz + 16.4), 1.9, 0.6) for s in (-1, 1)]), 'orange_concrete')
    for s, way in ((-1, 'west'), (1, 'east')):
        k.lay(lambda p, s=s: ball((p[0] - bx - s * 7.0, p[1] - by - 0.6 + (p[2] - bz) * 0.2, p[2] - bz + 1), 2.0, 4.6, 6.6), 'orange_concrete')
        k.lay(lambda p, s=s: ball((p[0] - bx - s * 4.6, p[1] - by - 9.6, p[2] - bz - 8), 1.6), BLACK)
        k.set(bx + s * 6, by + 10, bz + 8, WHITE)
    k.lay(lambda p: np.maximum(np.abs(p[1] - by - 2 + (p[2] - bz + 11) * 0.7) - 0.9, np.maximum(np.abs(p[0] - bx) - (3.4 - (p[2] - bz + 8) * 0.2), np.abs(p[2] - bz + 11) - 4)), 'orange_concrete')
    # the rubber ball on its tube
    k.lay(lambda p: string(p, bent([(bx, by - 5, bz - 2), (bx + 5, 20, bz - 1), (bx + 9, 8, bz + 6), (bx + 4, 1.2, bz + 14), (bx - 7, 1.2, bz + 17)], 6), 0.8), 'red_terracotta')
    k.lay(lambda p: ball((p[0] - bx + 12, p[1] - 4.4, p[2] - bz - 17), 5.6, 4.8, 5.0), RED)
    # inside the bird: the works of it and a chest
    k.room(lambda p: np.maximum(shell(p) + 1.8, by - 2.5 - p[1]), floor='birch_planks', wall='birch_planks')
    k.wheel(bx - 3, by + 2, bz + 3, 2, 'z', 'waxed_copper_block', 'waxed_copper_block', teeth=6, tooth='waxed_copper_block')
    k.loot(bx + 3, by - 2, bz + 4, 'west').set(bx + 3, by - 2, bz + 3, 'lantern')
    k.note(bx - 2, by - 2, bz - 4, 'Birdie', 'They were told to look at it and they did. It is the last thing they looked at.', 'It chirps when nobody squeezes the ball. It sounds pleased. Nobody has told it.', facing='east')
    # out of the paw, over a claw and in at the back of the bird
    py = round(35.4 * q) - 6
    k.room(lambda p: np.maximum(np.maximum(np.hypot(p[0] - bx, p[1] - 35.4 * q) - 4.0, np.abs(p[2] - 17.5) - 2.6), py + 0.5 - p[1]), floor='dark_oak_planks')
    # up the arm to it: rungs in the crook of it, from the third floor
    k.trail([(cx + 5, 19, 18), (cx + 8, 20, 18), (cx + 14.6 * q, 24, 18), (bx - 1, 29, 18)], 2.4, 'dark_oak_slab', full='dark_oak_planks', clear=3)
    k.air(bx, 29, 18, bx, py + 2, 18).rungs(bx, 18, 29, py, 'west', UMBRA).air(bx - 2, 29, 17, bx - 1, 31, 19)
    k.air(bx - 1, py + 1, zf - 1, bx + 1, py + 3, zf + 1)
    for x, r in ((bx - 3, 0), (bx + 3, 0)):
        k.lay(lambda p, x=x: string(p, [(x, py + 1, zf), (x * 1.0, py + 2.4, zf + 7), (x + (bx - x) * 0.5, py - 1, zf + 13)], 1.2, 0.6), BLACK, soft=True)
    k.trail([(bx, py + 1, zf - 1), (bx, py + 1.5, zf + 6), (bx, by - 1, bz - 8), (bx, by - 1, bz - 5)], 1.9, 'blackstone_slab', full=BLACK, clear=3)
    k.air(bx - 1, by - 1, bz - 9, bx, by + 1, bz - 5)
    # who lives in the cat
    k.bed(cx - 9, 1, 18, 'west', 'gray').bed(cx - 9, 1, 16, 'west', 'white').set(cx - 9, 1, 17, 'barrel[facing=up]').set(cx - 9, 2, 17, 'lantern').set(cx + 11, 1, 16, 'crafting_table').set(cx + 12, 1, 16, 'smoker[facing=south,lit=true]').set(cx + 13, 1, 16, 'barrel[facing=up]')
    k.table(cx - 5, 10, 19, 4, 1, 'dark_oak', things=(None, 'white_candle[candles=3,lit=true]', None, 'flower_pot')).chair(cx - 4, 10, 18, 'north', 'dark_oak_stairs').chair(cx - 2, 10, 18, 'north', 'dark_oak_stairs').loot(cx - 9, 10, 17, 'east', kind='barrel').shelves(cx - 1, 19, zb + 1, 'south', 4, 3)
    k.bed(cx + 3, 28, 19, 'east', 'red')
    k.note(cx + 4, 38, 17, 'From Behind the Eyes', 'It has not moved since we moved in. It is looking at the bird. When one of us walks to the left eye the paw comes down by an inch.', 'We have agreed to use the right one.', facing='west')
    # the shadow on the ground that belongs to both of them
    for x in range(W):
        for z in range(D):
            t = (z - zf) / (bz - zf)
            if -0.4 <= t <= 1.05 and abs(x - (cx + (bx - cx) * max(0, t))) < 16 * (1 - max(0, t)) + 2 + math.sin(z * 0.8) and k.empty(x, 0, z):
                k.set(x, 0, z, BLACK)
    white(k, 0.9)
    b = last(k)
    pockets(k, BLACK)
    return b


def draw(c):
    survey(c)
    shadow_row(c)
    spent_heap(c)
    red_eye_floor(c)
    the_flash(c)
    posed_hole(c)
    post(c)
    birdie(c)
