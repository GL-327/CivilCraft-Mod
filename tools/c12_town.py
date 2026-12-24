"""The structures of C12: the town's blocks (each one 56 by 40 between its streets), the few big buildings that are one block each, and the places outside the wall."""

import math

import places_dayb
from c12_houses import ROOF, bar, domus, garden, inn, shops, shrine, tenement, wavy, workshop
from c12_lofts import EXTRA, ladder, loft
from c12_walls import COMMON, V, colonnade_x, colonnade_z, mosaic, panelled

W, H, D = 56, 32, 40
N, S = False, True
INSULAE = 24

# The same numbers are in RomanTown.java: where the baker's counter and oven are in dayb_bakery, as x, y, z.
BAKERY_POST = (17, 1, 4)
BAKERY_THIN = (44, 2, 21)


def lots(c, name, why, rows):
    """One block of the town. Each row is (side, depth, [(builder, width, options), ...]) laid from the street on that side."""
    b = c.build(name, (W, H, D), why, **COMMON, **ROOF, **EXTRA)
    b.fill(0, 0, 0, W - 1, 0, D - 1, 'gravel')
    for side, depth, parts in rows:
        x = 0
        for fn, width, opts in parts:
            v = V(b, x, 0 if side == N else D - depth, width, depth, flip=(side == S))
            fn(v, width, depth, **opts)
            x += width
    b.decay(0.0)
    return b


def plans(c):
    n = 0

    def add(why, *rows):
        nonlocal n
        n += 1
        lots(c, 'dayb_ins_%02d' % n, why, rows)

    sh = lambda *kinds, **kw: dict(kinds=kinds, **kw)
    add('two old houses side by side, each with its pool under the roof gap and its garden behind', (N, 40, [(domus, 28, dict(scheme=0)), (domus, 28, dict(scheme=3, garden='plain'))]))
    add('shops with a bar between them on the north and two small houses on the south', (N, 19, [(shops, 20, sh('wine', 'bread', scheme=0)), (bar, 16, dict(scheme=1, chest=True)), (shops, 20, sh('cloth', 'pots', scheme=2, story='days'))]),
        (S, 19, [(domus, 28, dict(scheme=2, grand=False)), (domus, 28, dict(scheme=4, grand=False))]))
    add('flats three floors high over shops, and a vineyard behind them', (N, 19, [(tenement, 28, dict(floors=3, scheme=0, story='lodger')), (tenement, 28, dict(floors=3, scheme=3, chest=True))]),
        (S, 19, [(garden, 56, dict(kind='vineyard'))]))
    add('a fuller and a potter with their yards, and a pool garden', (N, 22, [(workshop, 28, dict(kind='fuller')), (workshop, 28, dict(kind='potter'))]),
        (S, 16, [(garden, 56, dict(kind='pool'))]))
    add('an inn with its stables beside a row of shops', (N, 24, [(inn, 28, dict(scheme=4)), (shops, 28, sh('wine', 'grain', scheme=4))]),
        (S, 14, [(shops, 28, sh('fish', 'fruit', scheme=1, story='jug')), (shops, 28, sh('metal', 'pots', scheme=5, chest=True))]))
    add('a big old house with a long garden and a shop row at its side', (N, 40, [(domus, 40, dict(scheme=1, grand=True)), (shops, 16, sh('bread', 'wine', scheme=3, story='painter'))]))
    add('an orchard behind a small shrine between two bars facing the street', (N, 22, [(bar, 22, dict(scheme=3)), (shrine, 12, dict(scheme=2)), (bar, 22, dict(scheme=5))]),
        (S, 16, [(garden, 56, dict(kind='orchard'))]))
    add('a smith and a mill with a kitchen garden on the far street', (N, 24, [(workshop, 28, dict(kind='smith')), (workshop, 28, dict(kind='mill'))]),
        (S, 14, [(garden, 56, dict(kind='kitchen'))]))
    add('four houses of two sizes, two to a street', (N, 19, [(domus, 28, dict(scheme=4, grand=False)), (domus, 28, dict(scheme=1, grand=False))]),
        (S, 19, [(domus, 28, dict(scheme=5, grand=False)), (domus, 28, dict(scheme=0, grand=False))]))
    add('a tall flat block with two shrines at the street and a bar on the other side', (N, 19, [(tenement, 40, dict(floors=3, scheme=1, story='cart', chest=True)), (shrine, 16, dict(scheme=4))]),
        (S, 19, [(bar, 28, dict(scheme=2)), (shops, 28, sh('cloth', 'fish', scheme=0))]))
    add('a pool garden and a vineyard between two rows of shops', (N, 14, [(shops, 18, sh('pots', scheme=5)), (shops, 20, sh('wine', scheme=2)), (shops, 18, sh('bread', scheme=0))]),
        (S, 22, [(garden, 56, dict(kind='vineyard'))]))
    add('a house whose garden is a long pool, with a bar and a stable beside it', (N, 40, [(domus, 32, dict(scheme=5, garden='peristyle')), (inn, 24, dict(scheme=2))]))
    add('a row of workshops on one street and flats on the other', (N, 24, [(workshop, 18, dict(kind='smith')), (workshop, 20, dict(kind='fuller', chest=True)), (workshop, 18, dict(kind='potter'))]),
        (S, 16, [(tenement, 28, dict(floors=2, scheme=2)), (tenement, 28, dict(floors=2, scheme=5))]))
    add('shops with a small temple at the middle and houses behind', (N, 17, [(shops, 20, sh('cloth', 'pots', scheme=3)), (shrine, 16, dict(scheme=1)), (shops, 20, sh('metal', 'wine', scheme=1))]),
        (S, 21, [(domus, 28, dict(scheme=3, grand=False)), (domus, 28, dict(scheme=0, grand=False, garden='plain'))]))
    add('an orchard and a kitchen garden walled together, with a bar at the gate', (N, 17, [(bar, 28, dict(scheme=4)), (inn, 28, dict(scheme=5))]),
        (S, 20, [(garden, 28, dict(kind='kitchen')), (garden, 28, dict(kind='orchard'))]))
    add('three houses of one plan in three colours', (N, 40, [(domus, 18, dict(scheme=0, grand=True)), (domus, 19, dict(scheme=2, grand=True)), (domus, 19, dict(scheme=4, grand=True))]))
    add('flats four storeys with a stair at the back and a fuller beside', (N, 21, [(tenement, 32, dict(floors=3, scheme=4, story='horse')), (workshop, 24, dict(kind='fuller', scheme=0))]),
        (S, 17, [(shops, 28, sh('grain', 'bread', scheme=1)), (shops, 28, sh('fish', 'wine', scheme=3))]))
    add('a bar, a mill and a potter along one street and flats on the other', (N, 24, [(bar, 18, dict(scheme=3)), (workshop, 20, dict(kind='mill', scheme=2)), (workshop, 18, dict(kind='potter', scheme=4))]),
        (S, 14, [(tenement, 56, dict(floors=2, scheme=3))]))
    add('two inns face to face across a yard', (N, 19, [(inn, 28, dict(scheme=0)), (inn, 28, dict(scheme=3))]), (S, 19, [(inn, 28, dict(scheme=5, chest=True)), (inn, 28, dict(scheme=1))]))
    add('a pool garden with a house on each end', (N, 40, [(domus, 20, dict(scheme=2, grand=True, garden='plain')), (garden, 16, dict(kind='pool')), (domus, 20, dict(scheme=5, grand=True))]))
    add('shops of every kind in two rows', (N, 18, [(shops, 28, sh('wine', 'cloth', 'bread', scheme=0)), (shops, 28, sh('fish', 'pots', 'metal', scheme=4))]),
        (S, 18, [(shops, 28, sh('fruit', 'grain', 'wine', scheme=2)), (shops, 28, sh('cloth', 'metal', 'pots', scheme=1, story='doves', chest=True))]))
    add('a smith, a potter and a fuller in a row with a stable behind', (N, 24, [(workshop, 18, dict(kind='smith', scheme=4)), (workshop, 20, dict(kind='potter', scheme=1)), (workshop, 18, dict(kind='fuller', scheme=5))]),
        (S, 14, [(inn, 56, dict(scheme=0))]))
    add('an old house with a small shop each side and a vineyard garden', (N, 40, [(domus, 34, dict(scheme=3, grand=True, garden='plain')), (tenement, 22, dict(floors=3, scheme=0, chest=True))]))
    add('flats, a shrine and a bar round a small square', (N, 19, [(tenement, 24, dict(floors=2, scheme=2)), (shrine, 12, dict(scheme=3)), (bar, 20, dict(scheme=5))]),
        (S, 19, [(tenement, 28, dict(floors=3, scheme=4)), (domus, 28, dict(scheme=1, grand=False))]))
    assert n == INSULAE


# the big buildings


def bakery(c):
    """A bakery that took its block: a shop with the counter, four mills, a long workroom and, at the east end, the domed oven with the last of the fire banked in it."""
    b = c.build('dayb_bakery', (W, H, D), 'a bakery on the morning of the day before: forty loaves in the shop and the oven, a mill run by hand in each of four rooms and a fire banked down on the hearth', **COMMON, **ROOF, **EXTRA)
    b.fill(0, 0, 0, W - 1, 0, D - 1, 'gravel')
    v = V(b, 0, 0, W, D)
    # the shop
    v.fill(0, 0, 0, W - 1, 0, 27, 'floor')
    v.walls(0, 1, 0, W - 1, 7, 27, 'ochre')
    v.fill(1, 1, 0, W - 2, 4, 0, 'air')
    v.fill(0, 5, 0, W - 1, 5, 0, 'beam_x')
    for x in range(2, W - 2, 6):
        v.fill(x, 1, 0, x, 4, 0, 'pillar').set(x, 5, 0, 'capital')
    v.fill(1, 6, 0, W - 2, 6, 0, 'red')
    wavy(v, 1, W - 2, 7, 0)
    v.fill(2, 1, 2, 30, 1, 2, 'tuff')
    for x in range(3, 30, 2):
        v.set(x, 2, 2, 'hay' if x % 4 == 3 else 'brick_slab')
    v.fill(2, 1, 3, 2, 1, 7, 'tuff')
    v.fill(30, 1, 3, 30, 1, 7, 'tuff')
    for z in range(3, 8):
        v.set(3, 2, z, 'hay') if z % 2 else v.set(3, 2, z, 'brick_slab')
    mosaic(v, 4, 3, 28, 9, 0, 1)
    v.fill(4, 1, 11, 28, 3, 11, 'shelf')
    for x in range(5, 28, 3):
        v.set(x, 1, 10, 'hay').set(x, 2, 10, 'hay').set(x + 1, 1, 10, 'brick_slab')
    v.set(BAKERY_POST[0], BAKERY_POST[1], BAKERY_POST[2], 'air')
    v.set(10, 1, 6, 'craft').set(24, 1, 6, 'barrel')
    for x in range(5, 29, 6):
        v.set(x, 5, 5, 'hang').set(x, 5, 9, 'hang')
    # the long workroom, mills at one side
    v.fill(1, 1, 12, W - 2, 6, 26, 'air')
    v.fill(1, 6, 1, 30, 6, 11, 'plank')
    v.fill(31, 1, 0, 31, 6, 27, 'red')
    v.fill(31, 1, 6, 31, 4, 8, 'air')
    v.fill(0, 6, 12, W - 1, 6, 27, 'plank')
    for k, x0 in enumerate((2, 10, 18, 26)):
        v.fill(x0, 1, 14, x0 + 5, 3, 14, 'plaster') if k % 2 else None
        v.fill(x0 + 1, 1, 16, x0 + 4, 1, 19, 'flag')
        v.fill(x0 + 2, 2, 17, x0 + 3, 2, 18, 'flag')
        v.set(x0 + 2, 3, 17, 'grind').set(x0 + 3, 3, 18, 'grind')
        v.set(x0, 1, 22, 'barrel').set(x0 + 1, 1, 22, 'hay')
        v.set(x0 + 2, 5, 17, 'hang')
    panelled(v, 'x', 1, W - 2, 1, 5, 27, 0, pics=True)
    panelled(v, 'z', 12, 26, 1, 5, 0, 1, pics=False)
    mosaic(v, 2, 23, 29, 26, 0, 0)
    for x in range(33, W - 2, 4):
        v.set(x, 5, 13, 'hang')
    # kneading tables in the workroom beyond the wall
    for x in range(34, 42, 3):
        v.fill(x, 1, 14, x + 1, 1, 15, 'stone_slab').set(x, 2, 14, 'hay').set(x + 1, 2, 15, 'brick_slab')
    v.fill(33, 1, 19, 41, 1, 19, 'tuff').set(36, 1, 19, 'cauldron').set(38, 1, 19, 'cauldron').set(40, 1, 19, 'cauldron')
    # the oven: a dome of brick, loaves along its floor and the hearth in the middle
    ox, oz = 44, 21
    v.fill(ox - 5, 1, oz - 5, ox + 5, 1, oz + 5, 'brick')
    for r, y in ((5, 2), (5, 3), (4, 4), (3, 5), (2, 6)):
        v.fill(ox - r, y, oz - r, ox + r, y, oz + r, 'brick')
    v.fill(ox - 2, 2, oz - 2, ox + 2, 3, oz + 2, 'air')
    v.fill(ox - 1, 4, oz - 1, ox + 1, 5, oz + 1, 'air')
    for dx, dz in ((-2, -2), (2, -2), (-2, 2), (-1, -2), (1, -2), (-2, 0), (2, 0)):
        v.set(ox + dx, 2, oz + dz, 'hay')
    v.fill(ox - 1, 1, oz + 5, ox + 1, 3, oz + 5, 'air')
    v.fill(ox - 1, 2, oz + 3, ox + 1, 3, oz + 5, 'air')
    v.set(ox - 3, 2, oz, 'furn_e').set(ox + 3, 2, oz, 'furn_w')
    v.set(ox, 2, oz, 'air')
    v.set(ox, 3, oz - 2, 'lantern')
    for z in range(oz - 4, oz + 5, 2):
        v.set(ox - 6, 2, z, 'barrel') if (z // 2) % 2 else v.set(ox - 6, 2, z, 'hay')
    v.set(ox, 8, oz, 'brick_slab')
    v.fill(ox, 7, oz, ox, 8, oz, 'brick')
    v.set(ox, 9, oz, 'air')
    v.fill(ox - 1, 5, oz - 1, ox + 1, 5, oz - 1, 'brick')
    # the yard and its roof
    v.fill(0, 1, 28, W - 1, 3, 28, 'ochre')
    v.fill(W // 2 - 2, 1, 27, W // 2 + 2, 3, 28, 'air')
    v.fill(W // 2 - 3, 4, 27, W // 2 + 3, 4, 27, 'beam_x')
    v.fill(0, 1, D - 1, W - 1, 3, D - 1, 'plaster').fill(0, 1, 28, 0, 3, D - 1, 'ochre').fill(W - 1, 1, 28, W - 1, 3, D - 1, 'ochre')
    v.fill(1, 0, 29, W - 2, 0, D - 2, 'dirt')
    v.fill(3, 1, 30, 14, 3, 32, 'hay')
    v.fill(4, 4, 30, 13, 4, 32, 'plank')
    v.fill(30, 1, 33, 40, 1, 33, 'fence')
    v.fill(23, 1, 33, 27, 3, 37, 'cobble').fill(24, 1, 34, 26, 3, 36, 'air').fill(24, 0, 34, 26, 0, 36, 'water')
    v.fill(47, 1, 33, 47, 4, 33, 'log').fill(45, 4, 31, 49, 6, 35, 'olive')
    for x in (3, W - 4):
        v.set(x, 3, 29, 'lantern')
    v.gable(0, 8, 0, 30, 11, 'roof', ridge='brick', over=1, axis='x')
    v.gable(32, 8, 12, W - 1, 27, 'roof', ridge='brick', over=1, axis='x')
    v.fill(0, 7, 12, 30, 7, 27, 'plank')
    v.fill(0, 7, 12, 30, 7, 12, 'ochre')
    v.fill(1, 8, 12, 30, 8, 27, 'brick_slab')
    # the flour loft over the shop and the drying loft over the oven
    ladder(v, 1, 9, 1, 6)
    loft(v, 0, 7, 0, 30, 11, hatch=(1, 9), kinds=['grain', 'jars', 'grain', 'sleep'])
    ladder(v, W - 2, 14, 1, 6, 'ladder_w')
    loft(v, 32, 7, 12, W - 1, 27, hatch=(W - 2, 14), kinds=['grain', 'sleep', 'grain'])
    b.note(*BAKERY_POST[:3], 'Loaves Due Out', 'Forty loaves, due out at noon. They are in the oven and they are in the shop and they are all warm. The boy has gone to ask whether the loaves are to go out. He has been gone a while.',
           'Tomorrow there is a big order from the baths. Somebody has underlined tomorrow twice.', facing='south')
    b.zone('post', *BAKERY_POST, *BAKERY_POST)
    b.zone('thin', *BAKERY_THIN, *BAKERY_THIN)
    b.decay(0.0)


def _round_bath(b, v):
    """A round pool under a dome with a hole at the top, as wide as the block is deep, with a changing room on one side of it and a hot room on the other."""
    cx, cz, r = 28, 20, 17
    v.fill(1, 1, 1, W - 2, 8, D - 2, 'air')
    v.fill(0, 9, 0, W - 1, 9, D - 1, 'plank').fill(0, 10, 0, W - 1, 10, D - 1, 'brick_slab')
    for x in range(cx - r - 2, cx + r + 3):
        for z in range(cz - r - 2, cz + r + 3):
            dx, dz = x - cx, z - cz
            flat, turn = math.hypot(dx, dz), math.degrees(math.atan2(dz, dx)) % 30
            for y in range(1, r + 3):
                d = math.sqrt(dx * dx + dz * dz + y * y)
                if d >= r + 0.45:
                    if y > 8 and d < r + 1.45 and flat >= 3.4:
                        b.set(x, y, z, 'travertine' if y < 11 else 'plaster')
                    continue
                if d < r - 0.95 or flat < 2.6:
                    b.set(x, y, z, 'air')
                    continue
                rib = turn < 4.5 or turn > 25.5
                b.set(x, y, z, 'black' if y == 1 else 'red' if y < 5 and not rib else 'white' if rib else 'sea' if y in (6, 7) and int(turn) // 4 % 2 else 'ochre' if (y // 3 + int(turn) // 10) % 2 else 'plaster')
    for a in range(0, 360, 5):
        for q in (2.7, 3.3):
            b.set(round(cx + (q + 0.4) * math.cos(math.radians(a))), r + 1, round(cz + (q + 0.4) * math.sin(math.radians(a))), 'quartz_slab')
    # the floor in rings and the pool with a round stand of pillars in the middle of it
    b.disc(cx, 0, cz, 16, 'flag')
    b.disc(cx, 0, cz, 14, 'mr', inner=13)
    b.disc(cx, 0, cz, 13, 'mw', inner=12)
    b.disc(cx, 0, cz, 12, 'mk', inner=11)
    b.disc(cx, 0, cz, 11, 'marble')
    b.disc(cx, 0, cz, 9, 'water')
    b.disc(cx, 0, cz, 3, 'marble')
    b.fill(cx, 1, cz, cx, 2, cz, 'pillar').set(cx, 3, cz, 'capital').set(cx, 4, cz, 'lantern')
    for dx, dz in ((2, 0), (-2, 0), (0, 2), (0, -2)):
        b.set(cx + dx, 1, cz + dz, 'pot' if dx else 'posy_f')
    for a in range(15, 360, 30):
        x, z = round(cx + 14 * math.cos(math.radians(a))), round(cz + 14 * math.sin(math.radians(a)))
        b.fill(x, 1, z, x, 6, z, 'pillar').set(x, 7, z, 'capital')
        x, z = round(cx + 11.5 * math.cos(math.radians(a))), round(cz + 11.5 * math.sin(math.radians(a)))
        b.set(x, 1, z, 'wall_t').set(x, 2, z, 'lantern')
        x, z = round(cx + 9 * math.cos(math.radians(a))), round(cz + 9 * math.sin(math.radians(a)))
        b.set(x, 10, z, 'soft')
    # benches along the wall and a way out on each side
    for x in range(cx - 16, cx + 17):
        for z in range(cz - 16, cz + 17):
            d = math.hypot(x - cx, z - cz)
            if 14.9 <= d < 15.9 and b.empty(x, 1, z) and min(abs(x - cx), abs(z - cz)) > 3:
                b.set(x, 1, z, 'quartz_slab')
    for dx, dz in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        for out in range(14, 20):
            for side in range(-2, 3):
                x, z = cx + dx * out + (side if dz else 0), cz + dz * out + (side if dx else 0)
                if 0 < x < W - 1 and 0 < z < D - 1 and (out < 18 or b.get(x, 1, z) not in (None, 'air')):
                    if abs(side) < 2:
                        b.fill(x, 1, z, x, 4, z, 'air')
                    elif 15 <= out <= 17:
                        b.fill(x, 1, z, x, 4, z, 'pillar')
                    if 15 <= out <= 17:
                        b.set(x, 5, z, 'beam_x' if dz else 'beam_z')
    # the changing room on the west: niches with folded cloth, benches and a long mosaic
    mosaic(v, 2, 2, 9, D - 5, 0, 2)
    panelled(v, 'z', 1, D - 4, 1, 7, 0, 0, pics=True)
    panelled(v, 'z', 1, D - 4, 1, 7, W - 1, 1, pics=True)
    for z in range(4, D - 6, 5):
        v.fill(1, 1, z, 1, 1, z + 2, 'rack').fill(1, 3, z, 1, 3, z + 2, 'rack')
        for i, role in enumerate(('carpet_white', 'carpet_y', 'carpet_r')):
            v.set(1, 2, z + i, role if (z + i) % 3 else 'pot')
            v.set(1, 4, z + i, 'amphora_e' if (z + i) % 4 == 0 else 'carpet_white')
        v.fill(5, 1, z, 6, 1, z, 'wood_s')
        v.set(5, 8, z + 1, 'hang')
        v.set(W - 6, 8, z + 1, 'hang')
    # the hot room on the east: two basins over the fire and tubs
    v.fill(W - 9, 0, 3, W - 4, 0, D - 6, 'flag')
    for z0 in (4, 23):
        v.fill(W - 8, 0, z0, W - 4, 0, z0 + 9, 'marble').fill(W - 7, 0, z0 + 1, W - 5, 0, z0 + 8, 'water')
    for z in range(3, D - 5, 6):
        v.set(W - 2, 1, z, 'cauldron').set(W - 2, 1, z + 2, 'marb_w')
    v.fill(W - 9, 1, 16, W - 9, 1, 17, 'marb_e')
    # the furnaces that heat it are fed from the street behind
    v.fill(1, 1, D - 3, W - 2, 8, D - 2, 'brick')
    v.fill(cx - 1, 1, D - 3, cx + 1, 3, D - 1, 'air')
    v.fill(1, 1, D - 2, W - 2, 3, D - 2, 'air')
    v.fill(2, 1, D - 1, W - 3, 4, D - 1, 'air')
    v.fill(1, 5, D - 1, W - 2, 5, D - 1, 'beam_x')
    for x in range(4, W - 4, 6):
        v.fill(x, 1, D - 1, x, 4, D - 1, 'post')
        if abs(x - cx) > 2:
            v.set(x + 2, 1, D - 3, 'furn_s').set(x + 2, 2, D - 3, 'smoker_s').set(x + 3, 1, D - 2, 'log' if x % 4 else 'hay')
    for x, z in ((3, 1), (W - 4, 1)):
        v.set(x, 1, z, 'pot')


def baths(c, name, why, domed):
    """A bath house: changing rooms, a cold pool, a warm room and a hot room over a furnace, and either a court for wrestling or a great domed hall."""
    b = c.build(name, (W, H, D), why, **COMMON, **ROOF, **EXTRA)
    b.fill(0, 0, 0, W - 1, 0, D - 1, 'gravel')
    v = V(b, 0, 0, W, D)
    v.fill(0, 0, 0, W - 1, 0, D - 1, 'flag')
    v.walls(0, 1, 0, W - 1, 8, D - 1, 'plaster')
    for x in range(2, W - 3, 8):
        v.fill(x, 1, 0, x + 3, 4, 0, 'air')
        v.fill(x - 1, 5, 0, x + 4, 5, 0, 'beam_x')
        v.fill(x + 1, 1, 1, x + 2, 1, 1, 'tuff')
        v.set(x + 1, 2, 1, 'cauldron')
    wavy(v, 1, W - 2, 8, 0)
    v.fill(1, 1, 1, W - 2, 7, D - 2, 'air')
    v.fill(0, 9, 0, W - 1, 9, D - 1, 'plank')
    if not domed:
        # a court with a colonnade, a pool beside it, then the rooms
        v.fill(1, 1, 1, W - 2, 8, 19, 'air')
        v.fill(2, 0, 7, W - 3, 0, 18, 'sand')
        colonnade_x(v, 2, W - 3, 6, 1, 7, 3)
        colonnade_x(v, 2, W - 3, 19, 1, 7, 3)
        v.fill(2, 8, 6, W - 3, 8, 6, 'quartz_slab').fill(2, 8, 19, W - 3, 8, 19, 'quartz_slab')
        v.fill(10, 0, 9, 30, 0, 16, 'marble').fill(11, 0, 10, 29, 0, 15, 'water')
        for x in range(4, W - 4, 10):
            v.set(x, 1, 3, 'wood_s').set(x + 1, 1, 3, 'wood_s')
            v.set(x, 5, 3, 'hang')
        v.fill(1, 9, 1, W - 2, 9, 5, 'plank')
        v.fill(0, 9, 0, W - 1, 9, 5, 'plank')
        # rooms: cold pool, warm room, hot room
        v.fill(0, 1, 20, W - 1, 8, 20, 'ochre')
        v.fill(20, 1, 20, 24, 4, 20, 'air')
        for k, (x0, x1) in enumerate(((1, 17), (21, 36), (37, 54))):
            v.fill(x0, 1, 21, x1, 8, D - 2, 'air')
            v.fill(x0 - 1 if x0 > 1 else x0, 1, 21, x0 - 1 if x0 > 1 else x0, 8, D - 2, 'red' if k == 1 else 'ochre') if x0 > 1 else None
            mosaic(v, x0 + 1, 22, x1 - 1, D - 3, 0, k)
        v.fill(18, 1, 21, 18, 8, D - 2, 'plaster').fill(36, 1, 21, 36, 8, D - 2, 'plaster')
        v.fill(18, 1, 28, 20, 4, 30, 'air').fill(36, 1, 28, 36, 4, 30, 'air')
        v.fill(3, 0, 24, 15, 0, 36, 'marble').fill(4, 0, 25, 14, 0, 35, 'water')
        v.fill(39, 0, 24, 52, 0, 34, 'marble').fill(40, 0, 25, 51, 0, 33, 'water')
        v.fill(39, 1, 36, 52, 3, 37, 'brick')
        for x in range(41, 52, 3):
            v.set(x, 1, 36, 'furn_n')
        for x in range(23, 35, 3):
            v.set(x, 1, 24, 'wood_s').set(x, 1, 36, 'wood_n')
        v.fill(22, 0, 26, 35, 0, 33, 'flag')
        v.set(28, 1, 28, 'stone_slab').set(29, 1, 30, 'cauldron')
        for k, x in enumerate((3, 10, 21, 30, 40, 48)):
            v.set(x, 7, 23, 'hang')
            v.set(x + 2, 7, 35, 'hang')
        panelled(v, 'x', 1, 17, 1, 7, D - 1, 0, pics=True)
        panelled(v, 'x', 19, 35, 1, 7, D - 1, 1, pics=True)
        panelled(v, 'x', 37, 54, 1, 7, D - 1, 4, pics=True)
        v.fill(0, 9, 20, W - 1, 9, D - 1, 'plank')
        v.fill(0, 10, 0, W - 1, 10, D - 1, 'brick_slab')
        v.fill(1, 9, 7, W - 2, 9, 18, 'air')
        v.fill(0, 9, 6, W - 1, 9, 6, 'plank')
        v.fill(0, 9, 19, W - 1, 9, 19, 'plank')
        v.fill(0, 10, 6, W - 1, 10, 19, 'air')
    else:
        _round_bath(b, v)
    v.fill(0, 9, 0, W - 1, 9, D - 1, 'plank') if not domed else None
    b.decay(0.0)


def market(c):
    """A market under a ring of shops with a round fish pool under a cone roof in the middle."""
    b = c.build('dayb_market', (W, H, D), 'a market on the day before the games: every stall laid out and priced and not one customer, with a fish pool under a round roof in the middle', **COMMON, **ROOF)
    b.fill(0, 0, 0, W - 1, 0, D - 1, 'flag')
    v = V(b, 0, 0, W, D)
    mosaic(v, 6, 6, W - 7, D - 7, 0, 2, 'flag')
    v.walls(0, 1, 0, W - 1, 6, D - 1, 'ochre')
    for x in range(2, W - 3, 8):
        v.fill(x, 1, 0, x + 4, 4, 0, 'air')
        v.fill(x - 1, 5, 0, x + 5, 5, 0, 'beam_x')
    wavy(v, 1, W - 2, 6, 0)
    v.fill(1, 1, 1, W - 2, 6, D - 2, 'air')
    v.fill(0, 0, 0, W - 1, 0, 5, 'floor').fill(0, 0, D - 6, W - 1, 0, D - 1, 'floor')
    for x in range(2, W - 2, 8):
        for z in (1, D - 2):
            v.fill(x, 1, z, x + 4, 1, z, 'tuff')
            v.set(x + 1, 1, z, 'cauldron').set(x + 3, 1, z, 'cauldron')
            v.fill(x, 1, z + (1 if z == 1 else -1), x + 4, 1, z + (1 if z == 1 else -1), 'air')
            v.set(x + 2, 5, z + (1 if z == 1 else -1) * 2, 'hang')
            stock = ('hay', 'melon', 'pumpkin', 'barrel', 'wool_r', 'ice', 'terra')[(x // 8 + z) % 7]
            v.fill(x + 1, 2, z, x + 3, 2, z, stock)
    v.fill(0, 6, 0, W - 1, 6, 4, 'plank')
    v.fill(0, 6, D - 5, W - 1, 6, D - 1, 'plank')
    v.fill(0, 6, 5, 4, 6, D - 6, 'plank')
    v.fill(W - 5, 6, 5, W - 1, 6, D - 6, 'plank')
    v.fill(0, 7, 0, W - 1, 7, 4, 'brick_slab').fill(0, 7, D - 5, W - 1, 7, D - 1, 'brick_slab')
    v.fill(0, 7, 5, 4, 7, D - 6, 'brick_slab').fill(W - 5, 7, 5, W - 1, 7, D - 6, 'brick_slab')
    for z in range(8, D - 8, 8):
        for x in (1, W - 2):
            v.fill(x, 1, z, x, 1, z + 4, 'tuff')
            v.set(x, 1, z + 1, 'cauldron').set(x, 1, z + 3, 'cauldron')
            v.set(x + (1 if x == 1 else -1) * 2, 5, z + 2, 'hang')
    cx, cz = W // 2, D // 2
    b.disc(cx, 0, cz, 9, 'marble')
    b.disc(cx, 0, cz, 7, 'water')
    b.disc(cx, 0, cz, 2, 'marble')
    for a in range(0, 360, 45):
        x = round(cx + 9 * math.cos(math.radians(a)))
        z = round(cz + 9 * math.sin(math.radians(a)))
        b.fill(x, 1, z, x, 6, z, 'pillar').set(x, 7, z, 'capital')
    for r, y in ((9, 8), (7, 9), (5, 10), (3, 11)):
        b.disc(cx, y, cz, r, 'brick_slab' if r < 9 else 'brick')
    b.fill(cx, 12, cz, cx, 13, cz, 'brick').set(cx, 14, cz, 'lantern')
    b.fill(cx, 1, cz, cx, 4, cz, 'marble').set(cx, 5, cz, 'lantern')
    for a in range(0, 360, 60):
        x = round(cx + 5 * math.cos(math.radians(a)))
        z = round(cz + 5 * math.sin(math.radians(a)))
        b.set(x, 1, z, 'pot')
    b.decay(0.0)


def palaestra(c):
    """A court for wrestling and running, ringed by columns, with a long pool, plane trees and rooms for oil and towels on the north side."""
    b = c.build('dayb_palaestra', (W, H, D), 'a gymnasium with the sand freshly raked and the oil jars filled, a pool down the middle and nobody to use any of it', **COMMON, **ROOF)
    b.fill(0, 0, 0, W - 1, 0, D - 1, 'sand')
    v = V(b, 0, 0, W, D)
    v.fill(0, 1, 0, W - 1, 6, 0, 'ochre')
    v.fill(W // 2 - 3, 1, 0, W // 2 + 3, 5, 0, 'air')
    v.fill(W // 2 - 4, 6, 0, W // 2 + 4, 6, 0, 'beam_x')
    wavy(v, 1, W - 2, 7, 0)
    v.fill(0, 1, 0, 0, 6, D - 1, 'ochre').fill(W - 1, 1, 0, W - 1, 6, D - 1, 'ochre').fill(0, 1, D - 1, W - 1, 6, D - 1, 'plaster')
    colonnade_x(v, 2, W - 3, 4, 1, 4, 3)
    colonnade_x(v, 2, W - 3, D - 5, 1, 4, 3)
    colonnade_z(v, 4, D - 5, 2, 1, 4, 3)
    colonnade_z(v, 4, D - 5, W - 3, 1, 4, 3)
    v.fill(2, 5, 4, W - 3, 5, 4, 'quartz_slab').fill(2, 5, D - 5, W - 3, 5, D - 5, 'quartz_slab')
    v.fill(2, 5, 4, 2, 5, D - 5, 'quartz_slab').fill(W - 3, 5, 4, W - 3, 5, D - 5, 'quartz_slab')
    v.fill(3, 0, 5, W - 4, 0, 5, 'floor').fill(3, 0, D - 6, W - 4, 0, D - 6, 'floor')
    v.fill(3, 0, 5, 3, 0, D - 6, 'floor').fill(W - 4, 0, 5, W - 4, 0, D - 6, 'floor')
    v.fill(14, 0, 16, W - 15, 0, 22, 'marble').fill(15, 0, 17, W - 16, 0, 21, 'water')
    for x in (8, W - 9):
        for z in (10, D - 11):
            v.fill(x, 1, z, x, 6, z, 'cyplog').fill(x - 2, 5, z - 2, x + 2, 8, z + 2, 'leaves').set(x, 9, z, 'leaves')
    for x in range(4, W - 4, 6):
        v.set(x, 1, D - 3, 'wood_n').set(x + 1, 1, D - 3, 'wood_n')
        v.set(x, 4, 5, 'hang')
        v.set(x + 3, 4, D - 6, 'hang')
    v.fill(1, 0, D - 3, W - 2, 0, D - 2, 'flag')
    v.fill(W - 12, 1, D - 14, W - 2, 4, D - 2, 'plaster')
    v.fill(W - 11, 1, D - 13, W - 3, 3, D - 3, 'air')
    v.fill(W - 12, 1, D - 8, W - 12, 3, D - 6, 'air')
    v.fill(W - 11, 1, D - 13, W - 3, 1, D - 13, 'tuff')
    for x in range(W - 10, W - 3, 2):
        v.set(x, 2, D - 13, 'cauldron')
    v.set(W - 7, 4, D - 8, 'hang')
    v.fill(W - 12, 5, D - 14, W - 2, 5, D - 2, 'plank')
    panelled(v, 'x', 1, W - 2, 1, 6, D - 1, 3, pics=True)
    b.decay(0.0)


def granary(c):
    """A grain store with a loading dock, long aisles of sacks and jars and a clerk's room by the door."""
    b = c.build('dayb_granary', (W, H, D), 'a warehouse on the eve of a delivery: aisles of full jars and sacks marked in red for tomorrow, and a tally board that is up to date', **COMMON, **ROOF)
    b.fill(0, 0, 0, W - 1, 0, D - 1, 'gravel')
    v = V(b, 0, 0, W, D)
    v.fill(0, 0, 0, W - 1, 0, 27, 'flag')
    v.walls(0, 1, 0, W - 1, 8, 27, 'tuff')
    v.fill(W // 2 - 4, 1, 0, W // 2 + 4, 6, 0, 'air')
    v.fill(W // 2 - 5, 7, 0, W // 2 + 5, 7, 0, 'beam_x')
    v.fill(1, 1, 1, W - 2, 8, 26, 'air')
    for x in range(6, W - 5, 10):
        v.fill(x, 1, 6, x, 7, 6, 'post').fill(x, 1, 16, x, 7, 16, 'post')
        v.fill(x, 7, 6, x, 7, 16, 'beam_z')
    for x in range(3, W - 3, 5):
        for z in range(4, 24, 2):
            v.set(x, 1, z, ('hay', 'barrel', 'hay_up', 'wool_white')[(x + z) % 4]) if (x // 5 + z // 2) % 3 else None
            v.set(x + 1, 1, z, ('barrel', 'hay', 'wool_y')[(x * z) % 3]) if (x // 5 + z // 2) % 3 == 1 else None
    for z in range(4, 24, 4):
        v.fill(1, 1, z, 3, 2, z, 'barrel')
    for x in range(5, W - 4, 8):
        for z in (3, 23):
            v.set(x, 6, z, 'hang')
    v.fill(0, 8, 0, W - 1, 8, 27, 'plank')
    v.fill(0, 9, 0, W - 1, 9, 27, 'brick_slab')
    for x in range(3, W - 3, 7):
        v.set(x, 4, 27, 'bars').set(x + 1, 4, 27, 'bars')
    panelled(v, 'x', 1, W - 2, 1, 6, 27, 4, pics=False, spacing=8)
    # clerk's room
    v.fill(1, 1, 2, 9, 4, 2, 'plaster').fill(9, 1, 2, 9, 4, 8, 'plaster')
    v.fill(2, 1, 4, 8, 1, 7, 'terra')
    v.set(3, 1, 3, 'lectern').set(5, 1, 3, 'craft').set(3, 1, 7, 'shelf').set(4, 1, 7, 'shelf')
    v.set(5, 3, 5, 'hang')
    v.fill(9, 1, 4, 9, 3, 5, 'air')
    # the dock and the yard behind
    v.fill(0, 1, 28, W - 1, 3, 28, 'tuff')
    v.fill(W // 2 - 4, 1, 28, W // 2 + 4, 3, 28, 'air')
    v.fill(0, 0, 29, W - 1, 0, D - 1, 'gravel')
    v.fill(0, 1, D - 1, W - 1, 3, D - 1, 'ochre').fill(0, 1, 29, 0, 3, D - 1, 'ochre').fill(W - 1, 1, 29, W - 1, 3, D - 1, 'ochre')
    for x in range(4, W - 4, 6):
        v.fill(x, 1, 31, x + 2, 2, 32, 'hay')
    v.fill(W // 2 - 2, 1, 36, W // 2 + 2, 2, 38, 'barrel')
    v.set(5, 3, 29, 'lantern').set(W - 6, 3, 29, 'lantern')
    b.decay(0.0)


def build(c):
    plans(c)
    bakery(c)
    baths(c, 'dayb_baths_a', 'a bath house with its court raked and its pool full, a cold pool and a warm room and a hot room over the furnace, all lit', False)
    baths(c, 'dayb_baths_b', 'a bath house that is one round hall under a dome with a hole in the top, a pool in the middle and a furnace along the back wall', True)
    market(c)
    palaestra(c)
    granary(c)
    places_dayb.draw(c)
