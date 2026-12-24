"""The lots of the town of C12: shops, bars, houses, tenements, gardens, workshops and shrines. Each takes a V, a width and a depth and lays one lot with its front on x along z 0."""

import random

from c12_lofts import FLATS, flat, ladder, loft
from c12_walls import V, colonnade_x, colonnade_z, mosaic, panelled, picture

ROOF = dict(roof_n='brick_stairs[facing=north]', roof_s='brick_stairs[facing=south]', roof_e='brick_stairs[facing=east]', roof_w='brick_stairs[facing=west]',
            rooft_n='red_sandstone_stairs[facing=north]', rooft_s='red_sandstone_stairs[facing=south]',
            rooft_e='red_sandstone_stairs[facing=east]', rooft_w='red_sandstone_stairs[facing=west]')

WALLS = ('red', 'ochre', 'orange', 'plaster', 'green', 'teal')


def floor_all(v, w, d, role):
    v.fill(0, 0, 0, w - 1, 0, d - 1, role)


def shell(v, x0, z0, x1, z1, h, wall, base='floor'):
    """Four walls from y 1 to h with a floor inside."""
    v.fill(x0, 0, z0, x1, 0, z1, base)
    v.walls(x0, 1, z0, x1, h, z1, wall)


def lamp_row(v, xs, zs, y):
    for x in xs:
        for z in zs:
            v.set(x, y, z, 'hang')


def opening(v, x0, x1, z, y0=1, y1=4):
    """A doorway or shop front cut through a wall, with a dark beam over it."""
    v.fill(x0, y0, z, x1, y1, z, 'air')
    v.fill(x0 - 1, y1 + 1, z, x1 + 1, y1 + 1, z, 'beam_x')


def wavy(v, x0, x1, y, z, axis='x'):
    """A band of white and sea blue along a wall like the waves on a border."""
    for x in range(x0, x1 + 1):
        role = 'sea' if (x // 2) % 2 == 0 else 'white'
        v.set(x, y, z, role) if axis == 'x' else v.set(z, y, x, role)


def jars(v, x0, x1, z, y, step=3, start=1):
    """Round jars set into the top of a counter."""
    for x in range(x0 + start, x1, step):
        v.set(x, y, z, 'cauldron')


def stock(v, x0, x1, z, kind):
    """Goods on the back wall of a shop, two high."""
    pals = {'wine': ('barrel', 'barrel'), 'bread': ('hay', 'brick_slab'), 'cloth': ('wool_white', 'wool_r'), 'fish': ('ice', 'quartz_slab'), 'pots': ('terra', 'pot'),
            'metal': ('anvil', 'cobble'), 'grain': ('hay_up', 'hay'), 'fruit': ('melon', 'pumpkin')}
    low, high = pals[kind]
    for x in range(x0, x1 + 1):
        if (x - x0) % 3 != 2:
            v.set(x, 1, z, low)
            v.set(x, 2, z, high if (x - x0) % 2 == 0 else 'shelf' if kind == 'cloth' else high)
        else:
            v.set(x, 1, z, 'table' if kind == 'metal' else 'plank')


# what a trade keeps over the shop
OVER = {'wine': 'jars', 'bread': 'grain', 'grain': 'grain', 'cloth': 'cloth', 'fish': 'trunks', 'fruit': 'figs', 'pots': 'jars', 'metal': 'tiles'}


def shops(v, w, d, kinds, scheme=0, upper=False, story=None, chest=False):
    """A row of open fronted shops under one gabled roof, each with a counter of jars, goods on the back wall and a lantern."""
    rng = v.rng
    floor_all(v, w, d, 'floor')
    cuts = [0]
    while w - cuts[-1] > 15:
        cuts.append(cuts[-1] + rng.choice((7, 8, 9)) + 0)
    cuts.append(w)
    # a shop's width is the gap between two party walls
    top = 7 if not upper else 12
    v.fill(0, 1, 0, w - 1, top - 1, d - 1, 'air')
    v.fill(0, 1, d - 1, w - 1, top - 1, d - 1, 'plaster')
    for a in cuts:
        v.fill(min(a, w - 1), 1, 0, min(a, w - 1), top - 1, d - 1, 'red' if scheme % 2 else 'ochre')
    for i in range(len(cuts) - 1):
        a, b = cuts[i], cuts[i + 1]
        kind = kinds[i % len(kinds)]
        v.fill(a + 1, 1, 0, b - 1, 6, 0, WALLS[(scheme + i) % 4])
        opening(v, a + 2, b - 2, 0)
        v.fill(a + 2, 5, 0, b - 2, 5, 0, 'dark')
        wavy(v, a + 1, b - 1, 6, 0)
        v.fill(a + 2, 1, 1, b - 2, 1, 1, 'tuff')
        jars(v, a + 2, b - 2, 1, 1, 2, 1)
        if kind in ('bread', 'cloth', 'fruit'):
            v.fill(a + 2, 2, 1, b - 2, 2, 1, 'brick_slab' if kind == 'bread' else 'slab')
        stock(v, a + 2, b - 2, d - 2, kind)
        panelled(v, 'x', a + 1, b - 1, 1, 5, d - 1, scheme + i, pics=False, spacing=4)
        v.set((a + b) // 2, 5, 3, 'hang')
        v.set((a + b) // 2, 5, d - 4, 'hang')
        v.fill(a + 2, 5, 1, b - 2, 5, d - 2, 'plank')
        v.set((a + b) // 2, 5, 3, 'hang')
        v.fill(b - 2, 1, d - 4, b - 2, 2, d - 3, 'barrel')
        v.set(a + 2, 1, d - 3, 'furn_n' if kind in ('metal', 'bread') else 'plank')
        v.set(a + 2, 1, 4, 'craft' if kind in ('metal', 'wine') else 'pot')
    v.fill(0, top, 0, w - 1, top, d - 1, 'plank')
    v.gable(0, top + 1, 0, w - 1, d - 1, 'roof', ridge='brick', over=1, axis='x')
    ladder(v, 1, d - 5, 1, top)
    loft(v, 0, top + 1, 0, w - 1, d - 1, hatch=(1, d - 5), kinds=[OVER[kind] for kind in kinds] + ['sleep'], story=story, chest=chest)


def bar(v, w, d, scheme=1, story=None, chest=False):
    """A bar with a long counter set with round jars, a hearth, a painted menu wall, benches and a small yard behind."""
    floor_all(v, w, d, 'flag')
    v.fill(0, 0, 0, w - 1, 0, 12, 'floor')
    v.walls(0, 1, 0, w - 1, 6, 12, 'ochre')
    v.fill(1, 1, 0, w - 2, 4, 0, 'air')
    v.fill(0, 5, 0, w - 1, 5, 0, 'beam_x')
    v.fill(1, 6, 0, w - 2, 6, 0, 'red')
    wavy(v, 1, w - 2, 6, 0)
    v.fill(3, 1, 3, w - 4, 1, 3, 'tuff')
    v.fill(3, 1, 4, 3, 1, 8, 'tuff')
    v.fill(w - 4, 1, 4, w - 4, 1, 8, 'tuff')
    jars(v, 3, w - 3, 3, 1, 2, 1)
    v.set(3, 1, 6, 'cauldron').set(w - 4, 1, 6, 'cauldron')
    v.fill(4, 2, 3, w - 5, 2, 3, 'stone_slab')
    v.fill(5, 1, 11, w - 6, 3, 11, 'shelf')
    v.fill(w // 2 - 1, 1, 10, w // 2 + 1, 2, 10, 'brick')
    v.set(w // 2, 1, 10, 'furn_n').set(w // 2, 3, 10, 'air')
    panelled(v, 'x', 1, w - 2, 1, 5, 12, scheme, pics=True, spacing=8)
    panelled(v, 'z', 1, 11, 1, 5, 0, scheme + 2, pics=False)
    panelled(v, 'z', 1, 11, 1, 5, w - 1, scheme + 2, pics=False)
    v.fill(0, 6, 0, w - 1, 6, 12, 'plank')
    lamp_row(v, range(4, w - 3, 6), (2, 8), 5)
    v.gable(0, 7, 0, w - 1, 12, 'roof', ridge='brick', over=1, axis='x')
    ladder(v, 1, 9, 1, 6)
    loft(v, 0, 7, 0, w - 1, 12, hatch=(1, 9), kinds=['jars', 'sleep', 'figs', 'grain'], story=story, chest=chest)
    # the yard
    v.fill(0, 1, 13, w - 1, 1, d - 1, 'air')
    v.fill(0, 0, 13, w - 1, 0, d - 1, 'gravel')
    v.fill(0, 1, 13, w - 1, 3, 13, 'plaster').fill(0, 1, d - 1, w - 1, 3, d - 1, 'ochre')
    v.fill(0, 1, 13, 0, 3, d - 1, 'ochre').fill(w - 1, 1, 13, w - 1, 3, d - 1, 'ochre')
    side = w - 5
    v.fill(side, 1, 11, side + 1, 3, 13, 'air')
    v.fill(side - 1, 4, 12, side + 2, 4, 12, 'beam_x')
    for x in range(3, w - 3, 5):
        v.set(x, 1, 16, 'stone_slab').set(x, 1, 17, 'wood_n').set(x, 1, 15, 'wood_s')
        v.fill(x, 1, 18, x, 3, 18, 'post') if d > 22 else None
    v.fill(w // 2, 1, d - 4, w // 2, 4, d - 4, 'olive')
    v.set(w // 2, 0, d - 4, 'grass')
    v.fill(w // 2 - 1, 4, d - 5, w // 2 + 1, 5, d - 3, 'olive')
    for x in range(2, w - 2, 4):
        v.set(x, 4, 14, 'hang')


def domus(v, w, d, scheme=0, grand=True, garden='peristyle', story=None, chest=False):
    """A house of the old plan: a door between two shops, an atrium with a pool under a gap in the roof, a long room at the back that looks onto a garden, and the garden."""
    rng = v.rng
    floor_all(v, w, d, 'gravel')
    cx = w // 2
    front = 5
    hall0, hall1 = (front, front + 13) if grand else (front, front + 10)
    # street front with a door and two shops
    v.walls(0, 1, 0, w - 1, 7, hall1, WALLS[scheme % 6])
    v.fill(1, 1, 0, w - 2, 7, 0, WALLS[scheme % 6])
    v.fill(0, 0, 0, w - 1, 0, hall1, 'floor')
    shop = 8 if w >= 30 else 0
    opening(v, cx - 1, cx + 1, 0, 1, 5)
    v.fill(cx - 1, 6, 0, cx + 1, 6, 0, 'plaster')
    if shop:
        for x0, x1 in ((1, shop - 1), (w - shop, w - 2)):
            opening(v, x0 + 1, x1 - 1, 0)
            v.fill(x0 + 1, 1, 1, x1 - 1, 1, 1, 'tuff')
            jars(v, x0 + 1, x1 - 1, 1, 1, 2, 1)
            v.fill(x0, 1, front - 1, x1 + 1, 3, front - 1, 'plaster')
            v.fill(x0 + 2, 1, front - 1, x0 + 3, 2, front - 1, 'air')
            v.set((x0 + x1) // 2, 5, 3, 'hang')
        v.fill(shop, 1, 0, shop, 7, front - 1, 'red').fill(w - 1 - shop, 1, 0, w - 1 - shop, 7, front - 1, 'red')
    v.fill(1, 6, 0, w - 2, 6, 0, WALLS[(scheme + 1) % 6])
    wavy(v, 1, w - 2, 7, 0)
    # fauces
    v.fill(cx - 2, 1, 1, cx - 2, 6, front - 1, 'plaster').fill(cx + 2, 1, 1, cx + 2, 6, front - 1, 'plaster')
    v.fill(cx - 1, 1, front, cx + 1, 5, front, 'air')
    mosaic(v, cx - 1, 1, cx + 1, front - 1, 0, 1)
    v.set(cx, 5, 2, 'hang')
    # atrium
    ax0, ax1 = 1, w - 2
    v.fill(ax0, 1, hall0, ax1, 6, hall1 - 1, 'air')
    mosaic(v, ax0 + 1, hall0 + 1, ax1 - 1, hall1 - 2, 0, scheme)
    px0, px1, pz0, pz1 = cx - 3, cx + 3, hall0 + 4, hall0 + 8
    v.fill(px0, 0, pz0, px1, 0, pz1, 'marble').fill(px0 + 1, 0, pz0 + 1, px1 - 1, 0, pz1 - 1, 'water')
    for x, z in ((px0 - 1, pz0 - 1), (px1 + 1, pz0 - 1), (px0 - 1, pz1 + 1), (px1 + 1, pz1 + 1)):
        v.fill(x, 1, z, x, 6, z, 'pillar').set(x, 7, z, 'capital')
    v.fill(ax0, 7, hall0, ax1, 7, hall1 - 1, 'plank')
    v.fill(px0 - 1, 7, pz0 - 1, px1 + 1, 7, pz1 + 1, 'air')
    v.fill(ax0, 8, hall0, ax1, 8, hall1 - 1, 'brick_slab')
    v.fill(px0 - 1, 8, pz0 - 1, px1 + 1, 8, pz1 + 1, 'air')
    for z in range(hall0 + 1, hall1 - 1, 3):
        v.set(ax0 + 1, 6, z, 'hang').set(ax1 - 1, 6, z, 'hang')
    panelled(v, 'z', hall0, hall1 - 1, 1, 6, ax0 - 1, scheme + 1, pics=True)
    panelled(v, 'z', hall0, hall1 - 1, 1, 6, ax1 + 1, scheme + 2, pics=True)
    v.fill(0, 1, hall0, 0, 7, hall1, WALLS[scheme % 6]).fill(w - 1, 1, hall0, w - 1, 7, hall1, WALLS[scheme % 6])
    # bedrooms off the atrium
    for side in (0, 1):
        xw = 6 if side == 0 else w - 7
        v.fill(xw, 1, hall0, xw, 6, hall0 + 5, 'plaster')
        v.fill(xw, 1, hall0 + 6, xw, 6, hall1 - 1, 'plaster')
        v.fill(xw, 1, hall0 + 2, xw, 3, hall0 + 3, 'air')
        v.fill(xw, 1, hall0 + 8, xw, 3, hall0 + 9, 'air')
        ox = 1 if side == 0 else w - 6
        v.set(ox + (1 if side == 0 else 3), 1, hall0 + 1, 'wool_r').set(ox + (1 if side == 0 else 3), 2, hall0 + 1, 'carpet_r')
        v.set(ox + 2, 1, hall0 + 11 if hall1 - hall0 > 12 else hall0 + 8, 'wool_y')
        v.set(ox + 2, 5, hall0 + 3, 'hang')
        v.set(ox + 2, 5, hall0 + 9 if hall1 - hall0 > 10 else hall0 + 7, 'hang')
    # tablinum and rear rooms
    back0 = hall1
    back1 = min(d - 1, hall1 + 7 if grand else hall1 + 5)
    v.fill(0, 0, back0, w - 1, 0, back1, 'floor')
    v.walls(0, 1, back0, w - 1, 6, back1, WALLS[(scheme + 2) % 6])
    v.fill(cx - 4, 1, back0, cx + 4, 4, back0, 'air')
    v.fill(cx - 5, 5, back0, cx + 5, 5, back0, 'beam_x')
    v.fill(1, 6, back0, w - 2, 6, back1, 'plank')
    v.gable(0, 7, back0, w - 1, back1, 'roof', ridge='brick', over=1, axis='x')
    v.fill(1, 1, back0 + 1, w - 2, 5, back1 - 1, 'air')
    mosaic(v, 2, back0 + 1, w - 3, back1 - 1, 0, 3)
    v.fill(cx - 3, 1, back1, cx + 3, 4, back1, 'air') if back1 < d - 1 else None
    v.fill(cx - 4, 5, back1, cx + 4, 5, back1, 'beam_x') if back1 < d - 1 else None
    panelled(v, 'x', 1, w - 2, 1, 5, back0, scheme, pics=True)
    wide = 4 if w >= 26 else 2
    v.fill(cx - wide, 1, back0, cx + wide, 4, back0, 'air')
    v.fill(cx - wide - 1, 5, back0, cx + wide + 1, 5, back0, 'beam_x')
    # triclinium: three couches round a table
    tx = 3
    v.fill(2, 1, back0 + 2, 6, 1, back0 + 2, 'stair_s').fill(2, 1, back0 + 5 if back1 - back0 > 5 else back0 + 4, 6, 1, back0 + 5 if back1 - back0 > 5 else back0 + 4, 'stair_n')
    v.fill(3, 1, back0 + 3, 5, 1, back0 + 3, 'stone_slab')
    v.set(4, 2, back0 + 3, 'candle')
    v.set(4, 5, back0 + 3, 'hang')
    v.set(w - 4, 1, back0 + 3, 'furn_n').set(w - 5, 1, back0 + 3, 'cauldron').set(w - 3, 1, back0 + 3, 'craft')
    v.set(w - 4, 5, back0 + 3, 'hang')
    v.set(cx, 5, back0 + 3, 'hang')
    if back1 - back0 > 4:
        ladder(v, 1, back0 + 1, 1, 6)
        loft(v, 0, 7, back0, w - 1, back1, hatch=(1, back0 + 1), story=story, chest=chest)
    # garden
    g0 = back1 + 1
    if g0 < d - 1:
        v.fill(0, 0, g0, w - 1, 0, d - 1, 'grass')
        v.fill(0, 1, g0, w - 1, 6, d - 1, 'air')
        v.fill(0, 1, d - 1, w - 1, 4, d - 1, 'plaster').fill(0, 1, g0, 0, 4, d - 1, 'ochre').fill(w - 1, 1, g0, w - 1, 4, d - 1, 'ochre')
        gx0, gx1, gz0, gz1 = 2, w - 3, g0 + 1, d - 3
        if garden == 'peristyle':
            for x in range(gx0, gx1 + 1, 3):
                v.fill(x, 1, gz0, x, 4, gz0, 'pillar').set(x, 5, gz0, 'capital')
                v.fill(x, 1, gz1, x, 4, gz1, 'pillar').set(x, 5, gz1, 'capital')
            for z in range(gz0, gz1 + 1, 3):
                v.fill(gx0, 1, z, gx0, 4, z, 'pillar').set(gx0, 5, z, 'capital')
                v.fill(gx1 - (gx1 - gx0) % 3, 1, z, gx1 - (gx1 - gx0) % 3, 4, z, 'pillar').set(gx1 - (gx1 - gx0) % 3, 5, z, 'capital')
            v.fill(gx0, 5, gz0, gx1 - (gx1 - gx0) % 3, 5, gz0, 'quartz_slab').fill(gx0, 5, gz1, gx1 - (gx1 - gx0) % 3, 5, gz1, 'quartz_slab')
            v.fill(gx0 + 1, 0, gz0 + 1, gx1 - 1 - (gx1 - gx0) % 3, 0, gz1 - 1, 'moss')
        mx, mz = (gx0 + gx1) // 2, (gz0 + gz1) // 2
        v.fill(mx - 2, 0, mz - 1, mx + 2, 0, mz + 1, 'marble').fill(mx - 1, 0, mz, mx + 1, 0, mz, 'water')
        v.fill(mx, 1, mz, mx, 2, mz, 'marble')
        v.set(mx, 3, mz, 'lantern')
        for k, x in enumerate((gx0 + 2, gx1 - 2, mx - 4, mx + 4)):
            v.set(x, 1, gz0 + 2 + k % 2, ('poppy', 'bluet', 'lily', 'poppy')[k])
            v.set(x, 0, gz0 + 2 + k % 2, 'grass')
        v.fill(gx0 + 1, 1, gz1 - 1, gx0 + 3, 4, gz1 - 1, 'olive')
        v.fill(gx1 - 3, 1, gz1 - 1, gx1 - 1, 5, gz1 - 1, 'cypl')
        v.fill(gx1 - 2, 1, gz1 - 1, gx1 - 2, 5, gz1 - 1, 'cyplog')
        v.set(gx0 + 2, 1, gz1 - 1, 'log')
        v.set(mx - 3, 1, mz - 1, 'wood_s').set(mx + 3, 1, mz + 1, 'wood_n')
        lamp_row(v, (gx0 + 1, gx1 - 1), (gz0 + 1, gz1 - 1), 4) if garden == 'peristyle' and False else None
        panelled(v, 'x', 1, w - 2, 1, 4, d - 1, scheme + 3, pics=True)


def tenement(v, w, d, floors=3, scheme=2, story=None, chest=False):
    """A block of flats over small shops: a painted front with flowers on its sills, a stair at the back and a lantern on every landing."""
    floor_all(v, w, d, 'floor')
    h = floors * 6 + 1
    v.walls(0, 1, 0, w - 1, h, d - 1, WALLS[scheme % 6])
    v.fill(1, 1, 0, w - 2, h, 0, WALLS[scheme % 6])
    for f in range(floors):
        y0 = 1 + f * 6
        if f == 0:
            for x0 in range(2, w - 4, 7):
                opening(v, x0, x0 + 3, 0)
                v.fill(x0, 1, 1, x0 + 3, 1, 1, 'tuff')
                v.set(x0 + 1, 1, 1, 'cauldron').set(x0 + 3, 1, 1, 'cauldron')
        else:
            for n, x0 in enumerate(range(2, w - 3, 5)):
                v.fill(x0, y0 + 1, 0, x0 + 1, y0 + 3, 0, 'air')
                v.set(x0, y0 + 4, 0, 'dark').set(x0 + 1, y0 + 4, 0, 'dark')
                if (n + f) % 2:
                    v.fill(x0, y0 + 1, 0, x0 + 1, y0 + 1, 0, 'fence')
                else:
                    v.set(x0, y0 + 1, 0, ('posy', 'posy_f')[n % 2]).set(x0 + 1, y0 + 1, 0, ('posy_b', 'posy')[f % 2])
            # windows to the yard behind and on both ends, under a dark beam each
            for x0 in range(4, w - 5, 6):
                v.fill(x0, y0 + 1, d - 1, x0 + 1, y0 + 3, d - 1, 'air').fill(x0, y0 + 1, d - 1, x0 + 1, y0 + 1, d - 1, 'fence')
                v.fill(x0 - 1, y0 + 4, d - 1, x0 + 2, y0 + 4, d - 1, 'dark')
            for z0 in range(5, d - 4, 6):
                for x in (0, w - 1):
                    v.fill(x, y0 + 2, z0, x, y0 + 3, z0 + 1, 'air').fill(x, y0 + 4, z0 - 1, x, y0 + 4, z0 + 2, 'dark')
        v.fill(1, y0 + 5, 1, w - 2, y0 + 5, d - 2, 'plank')
        wavy(v, 1, w - 2, y0 + 5, 0)
        for x in range(2, w - 2, 7):
            v.set(x, y0 + 4, 3, 'hang')
        for x in range(w // 3, w - 3, w // 3):
            v.fill(x, y0, 1, x, y0 + 4, d - 2, 'plaster' if f % 2 else 'ochre')
            v.fill(x, y0, 4, x, y0 + 2, 5, 'air')
    sx = w - 4
    for f in range(floors - 1):
        y0 = 1 + f * 6
        v.fill(sx - 1, y0 + 6, d - 5, sx + 1, y0 + 6, d - 2, 'air')
    # a straight stair on the east wall, one flight a floor
    for f in range(floors - 1):
        y0 = 1 + f * 6
        for k in range(6):
            z = d - 3 - k
            if z > 1:
                v.fill(w - 3, y0 + k, z, w - 2, y0 + k, z, 'wood_n')
                v.fill(w - 3, y0 + k + 1, z, w - 2, y0 + 5, z, 'air') if k < 5 else None
        v.fill(w - 3, y0 + 6, d - 3 - 5, w - 2, y0 + 6, d - 3 - 5, 'air')
    v.fill(0, h + 1, 0, w - 1, h + 1, d - 1, 'plank')
    v.gable(0, h + 2, 0, w - 1, d - 1, 'roof', ridge='brick', over=1, axis='x')
    panelled(v, 'x', 1, w - 2, 1, 5, d - 1, scheme + 1, pics=False, spacing=6)
    # who lives there: a stockroom behind each shop, a room and a bedroom on each floor and everybody's things under the roof
    parts = [0] + list(range(w // 3, w - 3, w // 3)) + [w - 4]
    for f in range(floors):
        for i in range(len(parts) - 1):
            a, b = parts[i] + 1, parts[i + 1] - 1
            if f == 0:
                stock(v, a, b, d - 2, ('wine', 'grain', 'cloth', 'pots')[(i + scheme) % 4]) if b - a > 2 else None
            else:
                flat(v, a, b, 1 + f * 6, 1, d - 2, FLATS[(i * 2 + f + scheme) % len(FLATS)])
    ladder(v, 1, 9, 1 + 6 * (floors - 1), h + 1)
    loft(v, 0, h + 2, 0, w - 1, d - 1, hatch=(1, 9), kinds=['sleep', 'trunks', 'cloth', 'figs', 'jars'], story=story, chest=chest)


def garden(v, w, d, kind='vineyard', scheme=0):
    """Open ground in the town: vines on posts, an orchard, a kitchen garden or a pool with a pergola."""
    rng = v.rng
    v.fill(0, 0, 0, w - 1, 0, d - 1, 'grass')
    v.fill(0, 1, 0, w - 1, 3, 0, 'plaster') if kind != 'orchard' else None
    v.fill(0, 1, 0, w - 1, 2, 0, 'ochre')
    v.fill(0, 1, d - 1, w - 1, 2, d - 1, 'ochre').fill(0, 1, 0, 0, 2, d - 1, 'ochre').fill(w - 1, 1, 0, w - 1, 2, d - 1, 'ochre')
    v.fill(w // 2 - 1, 1, 0, w // 2 + 1, 2, 0, 'air')
    v.fill(w // 2 - 1, 0, 0, w // 2 + 1, 0, d // 2, 'path')
    if kind == 'vineyard':
        for z in range(3, d - 2, 4):
            for x in range(2, w - 2):
                v.set(x, 1, z, 'fence' if x % 4 == 2 else 'vine')
                v.set(x, 2, z, 'vine') if x % 4 != 2 else None
                v.set(x, 0, z, 'dirt')
        v.fill(w // 2 - 1, 1, 3, w // 2 + 1, 3, d - 3, 'air')
    elif kind == 'orchard':
        for x in range(4, w - 3, 6):
            for z in range(4, d - 3, 6):
                h = 3 + (x + z) % 2
                v.fill(x, 1, z, x, h, z, 'log')
                v.fill(x - 2, h, z - 2, x + 2, h + 1, z + 2, 'olive' if (x * z) % 3 else 'bloom')
                v.set(x, h + 1, z, 'olive')
                v.set(x, 0, z, 'podzol')
        v.fill(w // 2 - 1, 1, 4, w // 2 + 1, 5, d - 3, 'air')
    elif kind == 'kitchen':
        for z in range(3, d - 2, 3):
            crop = ('wheat', 'carrot', 'potato', 'wheat', 'melon', 'pumpkin')[(z // 3) % 6]
            for x in range(2, w - 2):
                v.set(x, 0, z, 'dirt')
                v.set(x, 1, z, crop if x % 6 else 'air')
            v.fill(2, 0, z + 1, w - 3, 0, z + 1, 'path')
        v.set(w - 4, 1, d - 3, 'cauldron')
    else:
        px0, pz0 = w // 2 - 4, d // 2 - 3
        v.fill(px0, 0, pz0, px0 + 8, 0, pz0 + 6, 'marble').fill(px0 + 1, 0, pz0 + 1, px0 + 7, 0, pz0 + 5, 'water')
        for x in (px0 - 2, px0 + 10):
            for z in range(pz0 - 2, pz0 + 9, 4):
                v.fill(x, 1, z, x, 4, z, 'pillar').set(x, 5, z, 'capital')
        v.fill(px0 - 2, 5, pz0 - 2, px0 - 2, 5, pz0 + 8, 'beam_z').fill(px0 + 10, 5, pz0 - 2, px0 + 10, 5, pz0 + 8, 'beam_z')
        for x in range(px0 - 2, px0 + 11):
            v.set(x, 6, pz0 - 2, 'vine') if x % 2 else None
            v.set(x, 6, pz0 + 8, 'vine') if x % 2 else None
        v.fill(px0 - 2, 5, pz0 - 2, px0 + 10, 5, pz0 - 2, 'beam_x')
        v.fill(px0 - 2, 5, pz0 + 8, px0 + 10, 5, pz0 + 8, 'beam_x')
        v.set(px0 + 4, 1, pz0 + 3, 'lantern')
        for x in (px0 - 1, px0 + 9):
            v.set(x, 1, pz0 + 1, 'wood_s').set(x, 1, pz0 + 5, 'wood_n')
        for x, z in ((3, 3), (w - 4, 3), (3, d - 4), (w - 4, d - 4)):
            v.fill(x, 1, z, x, 4, z, 'cyplog')
            v.fill(x, 4, z, x, 6, z, 'cypl')
    for x in (2, w - 3):
        v.set(x, 3, 0, 'lantern')
        v.set(x, 3, d - 1, 'lantern')


def workshop(v, w, d, kind='fuller', scheme=3, story=None, chest=False):
    """A workshop: a roofed front with tubs and a furnace, and a yard behind with what it works on drying."""
    floor_all(v, w, d, 'gravel')
    hd = 12
    v.fill(0, 0, 0, w - 1, 0, hd, 'floor')
    v.walls(0, 1, 0, w - 1, 6, hd, WALLS[scheme % 6])
    opening(v, 2, w - 3, 0)
    v.fill(1, 6, 0, w - 2, 6, 0, 'ochre')
    wavy(v, 1, w - 2, 6, 0)
    v.fill(1, 6, 1, w - 2, 6, hd - 1, 'plank')
    v.gable(0, 7, 0, w - 1, hd, 'roof', ridge='brick', over=1, axis='x')
    if kind == 'fuller':
        for x in range(3, w - 4, 4):
            v.fill(x, 1, 3, x + 2, 1, 5, 'tuff').fill(x, 1, 3, x + 2, 1, 5, 'tuff')
            v.set(x + 1, 1, 4, 'cauldron')
        for x in range(3, w - 3, 3):
            v.fill(x, 1, 8, x, 3, 8, 'fence').fill(x, 3, 8, x + 1, 3, 8, 'fence')
            v.fill(x, 3, 9, x, 3, 10, 'carpet_white')
    elif kind == 'potter':
        v.fill(w - 7, 1, 2, w - 3, 4, 6, 'brick').fill(w - 6, 1, 3, w - 4, 3, 5, 'air').fill(w - 6, 1, 6, w - 4, 2, 6, 'air')
        v.set(w - 5, 1, 4, 'furn_n').set(w - 5, 4, 4, 'brick_slab')
        for x in range(3, w - 9, 3):
            v.set(x, 1, 3, 'table').set(x, 1, 8, 'clay').set(x + 1, 1, 8, 'terra').set(x, 2, 8, 'pot')
    elif kind == 'smith':
        v.fill(w - 7, 1, 2, w - 3, 3, 4, 'cobble')
        v.set(w - 5, 1, 4, 'blast_s').fill(w - 6, 1, 3, w - 4, 1, 3, 'air')
        v.set(w - 5, 1, 3, 'blast_s')
        v.set(4, 1, 4, 'anvil').set(6, 1, 4, 'cauldron').set(8, 1, 6, 'craft').set(10, 1, 7, 'table')
        v.fill(2, 1, 9, w - 3, 3, 9, 'cobble')
        for x in range(3, w - 3, 2):
            v.set(x, 4, 9, 'bars')
    else:
        for x in range(3, w - 4, 6):
            v.fill(x, 1, 4, x + 1, 1, 5, 'flag')
            v.fill(x, 2, 4, x + 1, 2, 5, 'flag')
            v.set(x, 3, 4, 'grind')
            v.fill(x + 3, 1, 3, x + 3, 3, 3, 'fence')
        v.fill(2, 1, 9, w - 3, 2, 10, 'hay')
    panelled(v, 'x', 1, w - 2, 1, 5, hd, scheme, pics=False, spacing=7)
    lamp_row(v, range(3, w - 3, 5), (3, 8), 5)
    ladder(v, 1, hd - 2, 1, 6)
    loft(v, 0, 7, 0, w - 1, hd, hatch=(1, hd - 2), kinds={'fuller': ['cloth', 'sleep', 'cloth'], 'potter': ['jars', 'sleep', 'tiles'], 'smith': ['tiles', 'sleep', 'trunks'], 'mill': ['grain', 'grain', 'sleep']}[kind],
         story=story, chest=chest)
    # the yard
    v.fill(0, 1, d - 1, w - 1, 3, d - 1, 'ochre').fill(0, 1, hd + 1, 0, 3, d - 1, 'ochre').fill(w - 1, 1, hd + 1, w - 1, 3, d - 1, 'ochre')
    v.fill(w // 2 - 1, 1, hd, w // 2 + 1, 4, hd, 'air')
    if kind == 'fuller':
        for z in range(hd + 2, d - 2, 3):
            for x in range(2, w - 2, 2):
                v.set(x, 1, z, 'fence') if x % 4 == 2 else None
                v.set(x, 3, z, 'carpet_white' if (x + z) % 2 else 'carpet_y')
    elif kind == 'potter':
        for x in range(2, w - 2, 3):
            for z in range(hd + 2, d - 2, 3):
                v.set(x, 1, z, 'terra').set(x, 2, z, 'terra_r' if (x + z) % 2 else 'pot')
    elif kind == 'smith':
        for x in range(3, w - 3, 4):
            v.fill(x, 1, hd + 3, x + 1, 2, hd + 3, 'cobble').set(x, 3, hd + 3, 'bars')
    else:
        v.fill(3, 1, hd + 3, w - 4, 1, hd + 5, 'hay')
        v.set(w // 2, 2, hd + 4, 'hay')
    v.set(2, 3, hd + 1, 'lantern').set(w - 3, 3, hd + 1, 'lantern')


def inn(v, w, d, scheme=4, story=None, chest=False):
    """An inn: a gate to the street, a courtyard with a trough and a haystack, stables along one side and rooms over a gallery on the other."""
    floor_all(v, w, d, 'gravel')
    v.fill(0, 1, 0, w - 1, 6, 0, WALLS[scheme % 6])
    v.fill(w // 2 - 2, 1, 0, w // 2 + 2, 4, 0, 'air')
    v.fill(w // 2 - 3, 5, 0, w // 2 + 3, 5, 0, 'beam_x')
    v.fill(0, 1, d - 1, w - 1, 6, d - 1, 'plaster')
    v.fill(0, 1, 0, 0, 6, d - 1, 'ochre').fill(w - 1, 1, 0, w - 1, 6, d - 1, 'ochre')
    wavy(v, 1, w - 2, 6, 0)
    v.fill(1, 0, 1, 7, 0, d - 2, 'dirt')
    for z in range(2, d - 3, 5):
        v.fill(1, 1, z + 2, 7, 1, z + 2, 'hay')
        v.fill(1, 1, z, 1, 3, z, 'post').fill(7, 1, z, 7, 3, z, 'post')
        v.fill(1, 4, z, 7, 4, z, 'beam_x')
    v.fill(1, 4, 1, 7, 4, d - 2, 'plank')
    v.fill(8, 1, 1, 8, 2, d - 2, 'fence').fill(8, 4, 1, 8, 4, d - 2, 'beam_z')
    for z in range(2, d - 3, 5):
        v.fill(8, 1, z + 3, 8, 3, min(z + 4, d - 2), 'air').fill(8, 3, z, 8, 3, z, 'post')
    v.fill(0, 5, 1, 8, 5, d - 2, 'brick_slab')
    v.fill(w - 9, 1, 1, w - 2, 4, d - 2, 'plaster')
    v.fill(w - 8, 1, 2, w - 3, 3, d - 3, 'air')
    v.fill(w - 9, 5, 1, w - 2, 5, d - 2, 'plank')
    v.fill(w - 9, 6, 1, w - 2, 9, d - 2, 'ochre')
    v.fill(w - 8, 6, 2, w - 3, 8, d - 3, 'air')
    for z in range(3, d - 3, 4):
        v.fill(w - 9, 7, z, w - 9, 7, z, 'air')
        v.fill(w - 8, 6, z, w - 7, 6, z, 'rack').set(w - 8, 7, z, 'carpet_white').set(w - 7, 7, z, ('carpet_r', 'carpet_y', 'rug_c', 'carpet_b')[(z // 4 + scheme) % 4])
        v.set(w - 5, 1, z, 'rack').set(w - 5, 2, z, 'candle').set(w - 6, 1, z, 'wood_w').set(w - 4, 1, z, 'wood_e')
        v.set(w - 5, 4, z, 'hang')
        v.set(w - 5, 7, z, 'lantern')
    v.fill(w - 9, 10, 1, w - 2, 10, d - 2, 'plank')
    v.gable(w - 9, 11, 1, w - 2, d - 2, 'roof', ridge='brick', over=1, axis='z')
    for z in range(5, d - 4, 6):
        v.fill(w - 9, 1, z, w - 9, 3, z, 'air')
        if z < d - 8:
            v.fill(w - 9, 6, z, w - 9, 8, z, 'air')
    # the gallery in front of the rooms, which the stair comes up to
    v.fill(w - 11, 5, 1, w - 10, 5, d - 8, 'plank')
    for z in range(2, d - 8, 4):
        v.fill(w - 11, 1, z, w - 11, 4, z, 'post')
    v.fill(w - 11, 6, 1, w - 11, 6, d - 8, 'fence')
    ladder(v, w - 3, 2, 6, 10, 'ladder_w')
    loft(v, w - 9, 11, 1, w - 2, d - 2, axis='z', hatch=(w - 3, 2), story=story, chest=chest)
    # a stair up the front of the room block
    for k in range(5):
        v.fill(w - 12 - 0, 1 + k, d - 3 - k, w - 10, 1 + k, d - 3 - k, 'wood_n') if k < d - 5 else None
    v.fill(w // 2 - 2, 1, d // 2 - 1, w // 2 + 2, 1, d // 2 + 1, 'stone_slab')
    v.fill(w // 2 - 1, 1, d // 2, w // 2 + 1, 1, d // 2, 'water')
    v.fill(10, 1, d - 5, max(10, w - 15), 2, d - 3, 'hay')
    v.set(w // 2 - 2, 3, 2, 'lantern').set(w // 2 + 2, 3, 2, 'lantern')


def shrine(v, w, d, scheme=0):
    """A small temple on a high step with four columns, a closed room behind them with an altar, and a fountain in the court in front."""
    v.fill(0, 0, 0, w - 1, 0, d - 1, 'flag')
    cx = w // 2
    v.fill(0, 1, 0, w - 1, 2, 0, 'ochre')
    v.fill(cx - 2, 1, 0, cx + 2, 2, 0, 'air')
    v.fill(0, 1, 0, 0, 2, d - 1, 'ochre').fill(w - 1, 1, 0, w - 1, 2, d - 1, 'ochre')
    v.fill(cx - 1, 0, 3, cx + 1, 0, 5, 'marble').fill(cx, 0, 4, cx, 0, 4, 'water')
    v.fill(cx, 1, 4, cx, 2, 4, 'marble').set(cx, 3, 4, 'lantern')
    t0 = 9
    v.fill(3, 1, t0, w - 4, 1, d - 2, 'marble')
    v.fill(4, 2, t0 + 3, w - 5, 2, d - 3, 'marble')
    for x in (4, 7, w - 8, w - 5):
        v.fill(x, 3, t0 + 4, x, 8, t0 + 4, 'pillar').set(x, 9, t0 + 4, 'capital')
    v.fill(4, 10, t0 + 4, w - 5, 10, t0 + 4, 'quartz_slab')
    v.fill(5, 3, t0 + 6, w - 6, 8, d - 3, 'plaster')
    v.fill(6, 3, t0 + 7, w - 7, 7, d - 4, 'air')
    v.fill(cx - 1, 3, t0 + 6, cx + 1, 6, t0 + 6, 'air')
    v.fill(5, 9, t0 + 6, w - 6, 9, d - 3, 'brick_slab')
    v.fill(cx - 1, 3, d - 6, cx + 1, 3, d - 5, 'marble').set(cx, 4, d - 5, 'candle')
    v.set(cx, 7, d - 5, 'hang')
    panelled(v, 'x', 6, w - 7, 3, 7, d - 3, scheme, pics=True, spacing=6)
    v.gable(4, 11, t0 + 4, w - 5, d - 2, 'roof', ridge='brick', over=1, axis='x')
    for z in range(2, 8, 5):
        v.set(2, 1, z, 'wood_e').set(w - 3, 1, z, 'wood_w')
    v.set(2, 3, 1, 'lantern').set(w - 3, 3, 1, 'lantern')
