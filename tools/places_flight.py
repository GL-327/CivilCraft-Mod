"""The places of The First Flight (F12), where one flight feather was copied until there was something to do with it. copy_f12.py calls draw(c).

Weathered boards, spruce that has been planed, pale cloth, rope and sand. Whatever the copying put here had already left the ground, and whatever the
people who came put here is tied to it. The three largest are in places_flight_giants.py."""

import math

from craft import DIRS, Craft
from places_kilnworld import finish

SAND, SHELL, BLACK, SHADE, WET, PAN = ('cc:flight_' + n for n in ('sand', 'shaft', 'black_sand', 'shade', 'wet', 'pan'))
VANE, COVERT, TIP = ('cc:flight_' + n for n in ('vane', 'covert', 'tip'))
ROPE = 'cc:flight_rope[way=%s]'
WIRE = 'cc:flight_wire[way=%s]'
DUST = {SAND: 9, SHELL: 1}
POST, LONG_X, LONG_Z = ('stripped_spruce_log[axis=%s]' % a for a in 'yxz')
ASH, ASH_X, ASH_Z = ('stripped_oak_log[axis=%s]' % a for a in 'yxz')
BOARD = {'spruce_planks': 7, 'stripped_spruce_wood': 2, 'dark_oak_planks': 1}
PLANK = {'oak_planks': 6, 'spruce_planks': 2}
COIL = {'stripped_jungle_wood': 3, 'stripped_oak_wood': 2}
BAG = {'packed_mud': 3, 'smooth_sandstone': 2, 'brown_concrete_powder': 1}


def slope(dx, dz):
    """The way of a rope that climbs along a step."""
    return {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north', (1, 1): 'south_east', (1, -1): 'north_east', (-1, 1): 'south_west', (-1, -1): 'north_west'}[dx, dz]


def guy(k, x, y, z, dx, dz, peg=True, line=ROPE, most=60):
    """A rope from a place down to the ground, corner to corner, with a peg at the end of it. dx and dz are where it goes as it comes down."""
    n = 0
    while y - n > 0 and n < most:
        if not k.empty(x + dx * n, y - n, z + dz * n):
            break
        k.set(x + dx * n, y - n, z + dz * n, line % slope(-dx, -dz))
        n += 1
    if peg:
        k.set(x + dx * n, 0, z + dz * n, ASH).set(x + dx * n, 1, z + dz * n, ASH if n and y - n < 1 else 'air')
    return x + dx * n, z + dz * n


def bags(k, x, y, z, n, way='x', high=2):
    """Sand in bags, laid like bricks."""
    for h in range(high):
        for i in range(n - h):
            for d in range(2 if h == 0 else 1):
                k.soft(x + (i + (h % 2) if way == 'x' else d), y + h, z + (d if way == 'x' else i + (h % 2)), BAG)
    return k


def coil(k, x, y, z):
    """A coil of rope on the ground."""
    k.set(x, y, z, 'stripped_jungle_wood').set(x, y + 1, z, 'brown_carpet')
    return k


def wing(k, cx, y, cz, half, deep, axis='x', tilt=0.0, gone=(), dark=2):
    """A small wing: two spars, a skin in barbs, dark ends. tilt is how much one end is higher, gone the stretches that have been torn out."""
    for i in range(-half, half + 1):
        h = y + round(i * tilt)
        if any(a <= i <= b for a, b in gone):
            if i % 2 == 0:
                for d in (0, deep - 1):
                    put(k, axis, cx, h, cz, i, d, LONG_X if axis == 'x' else LONG_Z)
            continue
        for d in range(deep):
            edge = d == 0
            block = (LONG_X if axis == 'x' else LONG_Z) if edge else TIP if abs(i) > half - dark else VANE if (i + d * 2) % 5 else COVERT
            if d == deep - 1 and i % 2:
                continue
            put(k, axis, cx, h, cz, i, d, block)
    return k


def put(k, axis, cx, y, cz, i, d, block):
    k.set(cx + (i if axis == 'x' else d), y, cz + (d if axis == 'x' else i), block)


# the ship

def lifted_ship(c):
    """A two-masted ship with everything set, nine blocks over the sand on an even keel. Its anchor is down and the cable is tight, straight up. Under it lies its
    shape in wet sand."""
    W, H, D = 30, 58, 66
    k = Craft(c.build('flight_lifted_ship', (W, H, D), 'a ship that ran for the beach in a south wind and never touched it. The anchor holds. It is the only thing about her that is down.'))
    cx, keel = 14, 10
    k.ground(DUST, edge=6)
    for z in range(9, 56):
        t = abs(z - 32) / 24
        for x in range(cx - 6, cx + 7):
            if t < 1 and abs(x - cx) < 5.4 * (1 - t ** 2.4) + 0.3:
                k.set(x, 0, z, {WET: 4, BLACK: 1})
    long = 23
    hull = {'dark_oak_planks': 6, 'spruce_planks': 2, 'stripped_dark_oak_wood': 1}

    def half(z, y):
        t = (z - 32) / long
        bow = max(0.0, 1 - max(0, -t) ** 2.2) * max(0.0, 1 - max(0, t) ** 5)
        up = max(0.0, min(1.0, (y - keel) / 6))
        return 5.6 * bow ** 0.8 * (0.30 + 0.70 * math.sin(up * math.pi / 2)) - (0.8 if t > 0.75 else 0)

    def deck(z):
        t = (z - 32) / long
        return keel + 7 + round(2.4 * abs(t) ** 2.6) + (2 if t > 0.56 else 0)
    for z in range(32 - long - 1, 32 + long + 2):
        top = deck(z) + 1
        low = keel + round(3.4 * max(0, (32 - z) / long) ** 4)
        for y in range(low, top + 1):
            h = half(z, y)
            if h <= 0:
                continue
            for x in range(cx - 7, cx + 8):
                d = abs(x - cx)
                if d <= h + 0.2:
                    skin = d > h - 1.0 or y <= low or half(z - 1, y) < d or half(z + 1, y) < d
                    if y == deck(z):
                        k.set(x, y, z, PLANK)
                    elif skin and y <= top:
                        k.set(x, y, z, 'spruce_planks' if y == top else 'waxed_oxidized_cut_copper' if y < keel + 3 else hull)
                    elif y < deck(z):
                        k.set(x, y, z, 'air')
        k.set(cx, low - 1, z, 'dark_oak_log[axis=z]') if abs(z - 32) < long - 2 else None
        k.fill(cx - 3, keel + 2, z, cx + 3, keel + 2, z, 'spruce_planks') if abs(z - 32) < 17 and half(z, keel + 3) > 3.4 else None
    # The step up to the after deck, and what is under it: her master's room, with the lamp still level.
    zs = 45
    for x in range(cx - 4, cx + 5):
        for y in range(keel + 6, keel + 9):
            if abs(x - cx) <= half(zs, y) - 0.6:
                k.set(x, y + 1, zs, 'spruce_planks')
    for i in range(3):
        k.air(cx - 3, keel + 9 + i, zs - 2 + i, cx - 3, keel + 12 + i, zs - 2 + i).set(cx - 3, keel + 8 + i, zs - 2 + i, 'spruce_stairs[facing=south]')
        if i:
            k.fill(cx - 3, keel + 8, zs - 2 + i, cx - 3, keel + 7 + i, zs - 2 + i, 'spruce_planks')
    k.air(cx, keel + 8, zs, cx, keel + 9, zs).door(cx, keel + 8, zs, 'north')
    for z in range(zs + 1, 32 + long - 2):
        for x in range(cx - 3, cx + 4):
            if abs(x - cx) < half(z, keel + 8) - 0.9:
                k.air(x, keel + 8, z, x, keel + 9, z).set(x, keel + 7, z, 'spruce_planks')
    k.set(cx, keel + 9, 32 + long - 4, 'lantern[hanging=true]')
    k.table(cx + 1, keel + 8, zs + 2, 2, 1, 'dark_oak', things=('candle[candles=2,lit=true]',))
    k.note(cx - 1, keel + 8, zs + 3, 'Ship\'s Log', 'Wind south and rising. Land to leeward. Ran for the beach with everything set, since there was nothing else to do with it.', 'Stood by for the keel to touch. Stood by. All hands standing by.',
           'Sounded. No bottom. Sounded over the other side and the lead came down on dry sand, thirty feet under us.', 'Let go the anchor. It holds. I have no word for the rest of it.', facing='east')
    k.loot(cx + 2, keel + 8, 32 + long - 4, 'north').set(cx - 2, keel + 8, 32 + long - 4, 'barrel[facing=up]')
    # A hatch in the waist and a ladder into the hold, where the catch has got out of its barrels.
    k.air(cx - 1, keel + 7, 30, cx + 1, keel + 7, 33).ring(cx - 2, keel + 8, 29, cx + 2, keel + 8, 34, 'spruce_slab[type=bottom]')
    k.fill(cx, keel + 3, 29, cx, keel + 7, 29, 'dark_oak_log')
    for y in range(keel + 3, keel + 8):
        k.set(cx, y, 30, 'ladder[facing=south]')
    k.set(cx, keel + 8, 30, 'air').set(cx, keel + 8, 29, 'air')
    for x, z in ((cx - 3, 24), (cx + 2, 24), (cx + 3, 26), (cx - 3, 37), (cx - 2, 38), (cx + 3, 37), (cx + 3, 39), (cx - 3, 40), (cx + 2, 41)):
        k.set(x, keel + 3, z, 'barrel[facing=up]')
    for x, z in ((cx - 3, 38), (cx + 3, 38), (cx + 3, 24)):
        k.set(x, keel + 3, z, 'barrel[facing=up]').set(x, keel + 4, z, 'barrel[facing=east]')
    k.set(cx, keel + 6, 26, 'lantern[hanging=true]').set(cx, keel + 6, 38, 'lantern[hanging=true]')
    for x in range(cx - 5, cx + 6):
        for y in range(keel + 1, keel + 7):
            if k.empty(x, y, 47) and k.get(x, y, 47) is not None or abs(x - cx) < half(47, y) - 0.5 and y > keel:
                k.set(x, y, 47, 'spruce_planks')
    k.loot(cx, keel + 3, 44, 'north').loot(cx - 1, keel + 3, 22, 'south', kind='barrel')
    k.note(cx + 1, keel + 3, 22, 'Cook', 'Everything in the galley has come up off its hook and is waiting to be told.', 'Served the soup in a jug.', facing='south')
    # Right aft, under her master's floor, there is nothing but stones to keep her upright.
    for z in range(48, 56):
        for y in range(keel, keel + 7):
            for x in range(cx - 5, cx + 6):
                if abs(x - cx) < half(z, y) - 0.4 and k.empty(x, y, z):
                    k.set(x, y, z, {'cobblestone': 3, 'andesite': 1})
    # Two masts with all of it set, blown full towards the bow.
    for mz, high, w in ((22, 30, 6), (38, 34, 7)):
        k.fill(cx, keel + 3, mz, cx, keel + 8 + high, mz, POST)
        for j, (y0, y1, wide) in enumerate(((3, 14, w + 4), (16, 24, w + 2), (26, high - 1, w))):
            for x in range(cx - wide, cx + wide + 1):
                k.set(x, keel + 8 + y1 + 1, mz, LONG_X)
                for y in range(y0, y1 + 1):
                    u, v = (x - cx) / (wide + 0.5), (y - y0) / max(1, y1 - y0)
                    belly = round(3.4 * math.cos(u * math.pi / 2) * math.sin(min(1, 0.15 + (1 - v) * 0.95) * math.pi * 0.62))
                    k.set(x, keel + 8 + y, mz - 1 - belly, {VANE: 9, COVERT: 2} if (x + j) % 7 else COVERT)
        k.set(cx, keel + 9 + high, mz, 'red_wool').set(cx, keel + 9 + high, mz - 1, 'red_wool').set(cx, keel + 9 + high, mz - 2, 'red_wool')
    # The sprit and a three-cornered sail before the first mast.
    for i in range(9):
        k.set(cx, keel + 10 + i // 2, 32 - long - 1 - i + 1, LONG_Z)
    for i in range(12):
        for y in range(0, i + 1):
            z = 32 - long - 5 + i
            if k.empty(cx, keel + 14 + y, z) and y < 13:
                k.set(cx, keel + 14 + y, z, VANE if (y + i) % 5 else COVERT)
    # The cable straight down, and the anchor.
    ax, az = cx - 3, 14
    for y in range(3, keel + 6):
        if k.empty(ax, y, az):
            k.set(ax, y, az, 'iron_chain[axis=y]')
    k.fill(ax, 0, az, ax, 2, az, 'polished_deepslate').fill(ax - 2, 1, az, ax + 2, 1, az, 'polished_deepslate').set(ax - 2, 2, az, 'polished_deepslate_stairs[facing=west]').set(ax + 2, 2, az, 'polished_deepslate_stairs[facing=east]').set(ax, 3, az, 'iron_chain[axis=y]')
    # A stair somebody built up her side: four landings, bags on its feet, a gangway over the rail.
    sx = cx + 9
    for z in (28, 40):
        for x in (sx, sx + 3):
            k.fill(x, 1, z, x, keel + 8, z, POST)
    k.flight(sx + 2, 1, 40, 'north', 9, 2, 'spruce_stairs', head=4)
    k.fill(sx, 9, 29, sx + 3, 9, 31, PLANK)
    k.flight(sx, 10, 32, 'south', 8, 2, 'spruce_stairs', head=4)
    k.fill(sx - 1, 17, 40, sx + 1, 17, 42, PLANK)
    for x in range(cx + 5, sx + 1):
        for z in (40, 41):
            if k.empty(x, 17, z) or x > cx + 5:
                k.set(x, 17, z, PLANK).air(x, 18, z, x, 20, z)
    k.air(cx + 4, 18, 40, cx + 6, 20, 41)
    bags(k, sx - 1, 1, 26, 5, 'x', 2)
    bags(k, sx + 4, 1, 36, 4, 'z', 2)
    k.set(sx + 3, 10, 29, 'lantern')
    k.note(sx - 2, 1, 44, 'Salvage', 'She is sound. There is nothing wrong with her that a sea would not put right.', 'We thought of digging one. It would have to be up there.', facing='south')
    k.set(5, 1, 20, 'barrel[facing=up]').set(4, 1, 21, 'barrel[facing=east]').rubble(6, 48, 3, {'spruce_planks': 2, 'dark_oak_planks': 1})
    k.zone('subject', cx - 1, keel + 3, 34, cx + 1, keel + 3, 36)
    from places_flight_giants import lit
    return lit(k, (14, 15, 15), (14, 16, 46))


# the winch

def kite_winch(c):
    """A drum as wide as a room with a mile of rope on it, and straight over it at the other end of the rope a kite made of two boxes, each as big as a
    house. It pulls. A pole with rungs goes up beside the rope."""
    W, H, D = 44, 66, 44
    k = Craft(c.build('flight_kite_winch', (W, H, D), 'a kite to lift somebody with, and the winch to get him down again. It went up well.'))
    m = 22
    k.ground(DUST, edge=6)
    # The deck: eight sided, on stumps, a step up all round.
    for x in range(W):
        for z in range(D):
            d = max(abs(x - m), abs(z - m), (abs(x - m) + abs(z - m)) * 0.72)
            if d <= 13:
                k.set(x, 1, z, PLANK if d < 12.2 else LONG_X if abs(z - m) > abs(x - m) else LONG_Z).set(x, 0, z, SAND)
            elif d <= 14:
                k.set(x, 1, z, 'spruce_slab[type=bottom]')
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        x, z = round(m + 12 * math.cos(a)), round(m + 12 * math.sin(a))
        k.fill(x, 0, z, x, 4, z, POST).set(x, 5, z, 'lantern')
        sx, sz = (1 if x > m else -1), (1 if z > m else -1)
        guy(k, x + sx, 3, z + sz, sx, sz)
    # The drum lies on its side under four legs, and the legs hold a block that the rope goes up through.
    k.wheel(m - 5, 7, m, 4.6, 'x', 'dark_oak_planks', 'spruce_planks', 'polished_deepslate', teeth=16, tooth='spruce_slab[type=bottom]')
    k.wheel(m + 5, 7, m, 4.6, 'x', 'dark_oak_planks', 'spruce_planks', 'polished_deepslate')
    for x in range(m - 4, m + 5):
        for y in range(3, 12):
            for z in range(m - 4, m + 5):
                d = math.hypot(y - 7, z - m)
                if d < 2.9:
                    k.set(x, y, z, 'stripped_jungle_log[axis=z]' if x % 2 else 'stripped_oak_log[axis=z]')
    for x in (m - 7, m + 7):
        k.fill(x, 2, m - 1, x, 7, m + 1, POST).fill(x, 8, m - 1, x, 8, m + 1, LONG_Z).set(x, 7, m, 'polished_deepslate')
        k.set(x - 1 if x < m else x + 1, 7, m, 'polished_deepslate')
    # The handle takes four.
    for x, s in ((m - 9, -1), (m + 9, 1)):
        k.fill(x, 5, m, x, 7, m, 'iron_block').fill(x, 5, m, x + s * 2, 5, m, ASH_X)
        k.set(x, 7, m, 'polished_deepslate')
    top = 22
    for sx in (-1, 1):
        for sz in (-1, 1):
            was = None
            for i in range(top):
                t = i / (top - 1)
                lx, lz = round(m + sx * (9 - 7 * t)), round(m + sz * (9 - 7 * t))
                if was and was != (lx, lz):
                    k.set(was[0], 2 + i, was[1], POST).set(lx, 2 + i, was[1], POST)
                k.set(lx, 2 + i, lz, POST)
                was = (lx, lz)
    for h, r in ((8, 7), (15, 5)):
        for s in (-1, 1):
            k.fill(m - r, h, m + s * r, m + r, h, m + s * r, LONG_X).fill(m + s * r, h, m - r, m + s * r, h, m + r, LONG_Z)
    k.fill(m - 2, 23, m - 2, m + 2, 23, m + 2, 'dark_oak_planks').set(m, 23, m, 'air').ring(m - 1, 24, m - 1, m + 1, 24, m + 1, 'polished_deepslate')
    # The rope, straight up. It hums if you put your ear to it.
    y0, y1 = 38, 60
    for y in range(10, y0 + 2):
        k.set(m, y, m, ROPE % 'y')
    # The pole with rungs beside it.
    px, pz = m + 2, m - 1
    k.fill(px, 2, pz, px, y0 + 1, pz, POST)
    for y in range(2, y0 + 3):
        k.set(px, y, pz + 1, 'ladder[facing=south]')
    k.set(px, 23, pz + 1, 'ladder[facing=south]')
    for y in (28, 33):
        k.set(px - 1, y, pz, 'spruce_fence').set(px - 2, y, pz, 'spruce_fence')
    # The kite: four long sticks and two boxes of cloth, one over the other, open at top and bottom with a floor of slats in each.
    r = 8
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.fill(m + sx * r, y0 - 1, m + sz * r, m + sx * r, y1 + 1, m + sz * r, POST)
    for a, b in ((y0, y0 + 8), (y1 - 8, y1)):
        for y in range(a, b + 1):
            for i in range(-r + 1, r):
                rim = y in (a, b)
                cloth = TIP if y - a < 2 and a == y0 or b - y < 2 and b == y1 else 'red_wool' if a == y1 - 8 and y == a + 3 else COVERT if (i + y) % 6 < 2 else VANE
                for x, z in ((m + i, m - r), (m + i, m + r)):
                    k.set(x, y, z, LONG_X if rim else cloth)
                for x, z in ((m - r, m + i), (m + r, m + i)):
                    k.set(x, y, z, LONG_Z if rim else cloth)
        for x in range(m - r + 1, m + r):
            for z in range(m - r + 1, m + r):
                if (x - m) % 4 == 0 or (z - m) % 4 == 0:
                    k.set(x, a, z, LONG_Z if (x - m) % 4 == 0 else LONG_X)
                else:
                    k.set(x, a, z, 'spruce_slab[type=top]' if (x * 3 + z * 5) % 11 else 'air') if a == y0 else k.set(x, a, z, 'spruce_slab[type=top]')
    for y in range(y0 + 1, y1 - 7, 1):
        i = y - y0
        for s in (-1, 1):
            if y0 + 8 < y < y1 - 8:
                u = -r + 1 + round((y - y0 - 9) * (2 * r - 2) / (y1 - 17 - y0 - 1 if y1 - 17 - y0 > 1 else 1))
                k.soft(m + max(-r + 1, min(r - 1, s * u)), y, m - r, WIRE % ('east' if s > 0 else 'west')).soft(m + max(-r + 1, min(r - 1, s * u)), y, m + r, WIRE % ('east' if s > 0 else 'west'))
    # In through the floor of the lower box: a seat for one, a strap, somebody's lunch.
    k.set(px, y0, pz + 1, 'ladder[facing=south]').set(px, y0 + 1, pz + 1, 'ladder[facing=south]').set(px, y0 + 1, pz, POST).air(px, y0 + 2, pz + 1, px, y0 + 4, pz + 1)
    for x in range(px - 1, px + 2):
        for z in (pz + 2, pz + 3):
            k.set(x, y0, z, 'spruce_planks')
    k.fill(m - 6, y0, m - 2, m + 6, y0, m + 4, PLANK).set(px, y0, pz + 1, 'ladder[facing=south]').set(px, y0, pz, POST).set(m, y0, m, 'polished_deepslate')
    k.set(m - 4, y0 + 1, m + 2, 'spruce_stairs[facing=north]').set(m - 5, y0 + 1, m + 2, 'barrel[facing=up]').set(m - 5, y0 + 2, m + 2, 'lantern')
    k.note(m - 3, y0 + 1, m, 'Up Here', 'You can see the whole of it. It is a feather. The whole beach is a feather, with the line down the middle and all.', 'I have shouted it down to them. They shouted back what.',
           'They have started to wind me in. The drum turns and the rope comes down and I do not. There is more of it now than there was.', facing='south')
    k.loot(m + 6, y0 + 1, m + 3, 'west')
    # From there a ladder on one of the sticks to the upper box, where nobody was meant to go.
    lx, lz = m - r + 1, m - r
    k.fill(m - 7, y0 + 1, m - 7, m - 7, y1 - 7, m - 7, POST)
    for y in range(y0 + 1, y1 - 6):
        k.set(m - 6, y, m - 7, 'ladder[facing=east]')
    k.fill(m - 6, y0, m - 6, m - 4, y0, m - 2, PLANK).fill(m - 6, y0, m - 7, m - 5, y0, m - 6, PLANK)
    k.set(m - 6, y1 - 8, m - 7, 'ladder[facing=east]').air(m - 6, y1 - 6, m - 7, m - 6, y1 - 4, m - 7)
    k.fill(m - 5, y1 - 8, m - 7, m + 5, y1 - 8, m - 3, PLANK).fill(m - 2, y1 - 8, m - 2, m + 6, y1 - 8, m + 5, PLANK)
    k.loot(m + 5, y1 - 7, m + 4, 'west').set(m + 5, y1 - 7, m + 3, 'barrel[facing=up]').set(m + 5, y1 - 6, m + 3, 'lantern')
    k.set(m + 3, y1 - 7, m + 5, 'white_wool').set(m + 2, y1 - 7, m + 5, 'white_wool').set(m + 2, y1 - 7, m + 4, 'light_gray_carpet')
    # Below: a bench, spare sticks, a hut for whoever minds the drum.
    hx, hz = 33, 34
    k.fill(hx, 0, hz, hx + 6, 0, hz + 6, PLANK)
    for x in range(hx, hx + 7):
        for z in range(hz, hz + 7):
            if x in (hx, hx + 6) or z in (hz, hz + 6):
                k.fill(x, 1, z, x, 4, z, POST if x in (hx, hx + 6) and z in (hz, hz + 6) else BOARD)
    k.hip(hx, hz, hx + 6, hz + 6, 5, 'dark_oak_stairs', over=1, end='spruce_planks')
    k.air(hx, 1, hz + 3, hx, 2, hz + 3).door(hx, 1, hz + 3, 'west').set(hx + 6, 2, hz + 3, 'glass_pane').set(hx + 3, 2, hz, 'glass_pane')
    k.bed(hx + 4, 1, hz + 1, 'east', 'gray').stove(hx + 5, 1, hz + 5, 'west', pipe=0).set(hx + 1, 1, hz + 5, 'barrel[facing=up]').set(hx + 3, 4, hz + 3, 'lantern[hanging=true]').set(hx + 3, 5, hz + 3, 'spruce_planks')
    k.loot(hx + 1, 1, hz + 1, 'south', kind='barrel')
    k.note(hx + 3, 1, hz + 5, 'Winch Orders', 'Four men to the handles. Never let go of them all at once.', 'If the rope goes slack, step back. If it sings, step back. If it stops singing, step a good way back.', facing='north')
    bags(k, 4, 1, 14, 6, 'z', 3)
    coil(k, 8, 1, 36)
    coil(k, 10, 1, 37)
    for i in range(3):
        k.fill(30, 1 + i, 5 + i % 2, 39, 1 + i, 5 + i % 2, ASH_X)
    k.zone('subject', m - 1, y0 + 1, m + 1, m + 1, y0 + 1, m + 2)
    return finish(k)


# where the wind was tied down

def windbreak(c):
    """A round beach with a fence of poles and cloth about it and a wind sock over one half of it, wide enough at its mouth for a house. They caught the wind in it. Eight ropes
    as thick as a man's arm come in from eight great pegs and meet in front of its toe in a knot, and there is nothing in the knot, and it is tight. On the floor stand
    screens to get behind."""
    W, H, D = 92, 56, 92
    k = Craft(c.build('flight_windbreak', (W, H, D), 'where they tried to tie the wind down. They sewed a sock for it and held that open until it was full, and then they tied up the toe. The knot is good. The wind had gone on through.'))
    m, R = 46, 37

    def far(x, z):
        return math.hypot(x - m, z - m)
    # The floor: hard sand with rings of shell in it, like the marks round somebody who has turned on the spot for a long time.
    for x in range(W):
        for z in range(D):
            d = far(x, z)
            if d <= R + 4.4 + 0.7 * math.sin(math.atan2(z - m, x - m) * 9):
                ring = abs(d - 6) < 0.6 or abs(d - 14) < 0.55 or abs(d - 23) < 0.55 or abs(d - 32) < 0.55
                turn = (math.atan2(z - m, x - m) / math.tau * 24 + d * 0.16) % 1
                k.set(x, 0, z, SHELL if ring else BLACK if d > 8 and turn < 0.09 and (x * 7 + z * 3) % 5 else SAND)
    # The fence: a pole every few steps, leaning out, with cloth from one to the next. It is torn to the north, where everybody who stood here has been.
    posts = 40
    for i in range(posts):
        a = math.tau * i / posts
        gate = i in (0, 1, posts - 1, 20, 19, 21)
        for y in range(1, 10):
            r = R + 1.6 + y * 0.16
            x, z = round(m + r * math.cos(a)), round(m + r * math.sin(a))
            if not gate or i in (1, 39, 19, 21):
                k.set(x, y, z, POST if y < 9 else ASH)
        if gate:
            continue
        high = 7 + (i * 7) % 3
        for j in range(1, 7):
            b = a + math.tau * j / posts / 7
            for y in range(1, high):
                r = R + 1.4 + y * 0.16 + 0.8 * math.sin(math.pi * j / 7)
                x, z = round(m + r * math.cos(b)), round(m + r * math.sin(b))
                torn = (i in (9, 10, 11, 29, 30, 31)) and (y > 4 or (i + j + y) % 3 == 0)
                if not torn and k.empty(x, y, z):
                    k.set(x, y, z, VANE if (y * 2 + j) % 6 else COVERT)
    # The ways in: from the rail on the east side and from the sea on the west, each between two tall poles with a cloth over it.
    for side in (-1, 1):
        for s in (-6, 6):
            k.fill(m + side * (R + 3), 1, m + s, m + side * (R + 3), 13, m + s, POST).set(m + side * (R + 3), 14, m + s, 'lantern')
        k.fill(m + side * (R + 3), 12, m - 5, m + side * (R + 3), 12, m + 5, LONG_Z)
        for z in range(m - 5, m + 6):
            k.fill(m + side * (R + 3), 10 + (abs(z - m) % 3 == 0), z, m + side * (R + 3), 11, z, TIP if z % 4 else VANE)
        for x in range(R - 2, R + 8):
            for z in range(-3, 4):
                if 0 <= m + side * x < W:
                    k.set(m + side * x, 0, m + z, SHELL if abs(z) == 3 or (x + z) % 7 == 0 else SAND)
    # The pegs and the ropes. They go up at half a right angle to the knot and stop round nothing at all.
    hold = 5
    for i, (dx, dz) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0), (1, -1), (1, 1), (-1, 1), (-1, -1))):
        n = 24 if i < 4 else 21
        near = hold if i < 4 else hold - 1
        for j in range(near, near + n):
            x, z, y = m + dx * j, m + dz * j, near + n - j + (4 if i < 4 else 6)
            if i in (1, 3) and y < 5:
                continue
            k.set(x, y, z, ROPE % slope(-dx, -dz)) if y > 0 and 0 <= x < W and 0 <= z < D else None
            last = (x, y, z)
        x, y, z = m + dx * (near + n), (4 if i < 4 else 6), m + dz * (near + n)
        k.fill(x, 0, z, x, y + 1, z, 'stripped_oak_wood').set(x, y + 2, z, 'polished_deepslate')
        if i < 4:
            k.fill(x - 1, 0, z - 1, x + 1, 0, z + 1, 'stripped_oak_wood')
        for j, (ex, ez) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            k.soft(x + ex, 1, z + ez, BAG)
    # The knot: a ring of rope with room in it for something as big as a house.
    y = 28
    for i in range(48):
        a = math.tau * i / 48
        x, z = round(m + (hold - 0.4) * math.cos(a)), round(m + (hold - 0.4) * math.sin(a))
        k.set(x, y + 1, z, 'stripped_jungle_log[axis=x]' if abs(math.sin(a)) > 0.7 else 'stripped_jungle_log[axis=z]')
        k.set(x, y + 2, z, 'brown_wool') if i % 6 == 0 else None
    # The sock: a hoop between two masts by the south fence, stripes of orange and white from there to the knot, and still full. The way through it is level.
    mouth, toe, z0, z1 = 9.2, 4.3, m + 6, m + 41
    for z in range(z0, z1 + 1):
        f = (z - z0) / (z1 - z0)
        r = toe + (mouth - toe) * f ** 0.85
        cy = 30.2 + 0.9 * f + r
        for x in range(m - 12, m + 13):
            for y in range(28, H):
                a = math.atan2(y - cy, x - m)
                off = math.hypot(x - m, y - cy) - r * (1 + 0.035 * math.sin(3 * a + z * 0.35) * (1 - f))
                if abs(off) <= 0.72:
                    k.set(x, y, z, 'waxed_cut_copper' if z == z1 else 'brown_wool' if z == z0 else 'orange_wool' if ((z1 - z) // 7) % 2 == 0 else 'white_wool')
    for s in (-1, 1):
        k.fill(m + s * 12, 0, z1 + 1, m + s * 12, 53, z1 + 1, POST).fill(m + s * 12, 0, z1 + 2, m + s * 12, 30, z1 + 2, POST).set(m + s * 12, 54, z1 + 1, 'lantern')
        for y in (36, 45):
            k.fill(m + s * 11, y, z1 + 1, m + s * 10, y, z1 + 1, 'stripped_jungle_wood')
        k.fill(m + s * 11, 50, z1 + 1, m + s * 11, 50, z1 + 1, 'spruce_stairs[facing=%s,half=top]' % ('west' if s < 0 else 'east'))
    k.fill(m - 11, 51, z1 + 1, m + 11, 51, z1 + 1, LONG_X)
    for y in range(int(31.1 + 2 * mouth) + 1, 51):
        k.set(m, y, z1 + 1, ROPE % 'y')
    # Up to it by the east mast, over a landing in front of the mouth.
    k.fill(m - 7, 30, z1 + 1, m + 11, 30, z1 + 3, PLANK).fill(m - 8, 30, z1 + 1, m - 8, 30, z1 + 3, LONG_Z)
    k.ladder(m + 13, z1 + 2, 1, 30, 'east').fill(m + 13, 30, z1 + 1, m + 13, 30, z1 + 1, PLANK)
    k.air(m + 12, 31, z1 + 2, m + 12, 33, z1 + 3).fill(m + 12, 30, z1 + 2, m + 12, 30, z1 + 3, PLANK).set(m + 13, 30, z1 + 3, PLANK)
    k.rail([(m - 8, z1 + 3), (m + 13, z1 + 3)], 31, 'spruce_fence').set(m - 8, 31, z1 + 2, 'spruce_fence').set(m + 13, 31, z1 + 1, 'spruce_fence').set(m - 8, 32, z1 + 3, 'lantern')
    for z in range(z0 + 1, z1):
        y = min(y for y in range(29, 34) if not k.empty(m, y, z))
        half = 1 if z < z0 + 12 else 2
        for x in range(m - half, m + half + 1):
            if (x + z * 2) % 5 == 0:
                k.soft(x, y + 1, z, 'white_carpet' if (x + z) % 2 else 'light_gray_carpet')
    k.set(m - 4, 32, z1 - 5, 'barrel[facing=up]').set(m - 4, 33, z1 - 5, 'lantern')
    k.note(m + 2, 32, z1 - 6, 'In the Sock', 'You can stand up in it. Keep your hat in your hand.', 'At the end you can look down on what came out. Do not lean. If you have leaned, you will find it is a soft landing.', facing='west')
    k.loot(m + 2, 32, z1 - 9, 'west')
    # Screens to stand behind: two poles, cloth between them, a bag on each foot. There is one within a few steps of anywhere.
    for x, z, half in ((m - 12, m + 6, 2), (m + 12, m + 6, 2), (m, m - 9, 3), (m - 20, m - 8, 2), (m + 20, m - 8, 2), (m - 10, m - 21, 2), (m + 10, m - 21, 2), (m, m + 18, 3), (m - 24, m + 14, 2), (m + 24, m + 14, 2)):
        for i in range(-half, half + 1):
            for y in range(1, 5):
                pole = abs(i) == half
                k.set(x + i, y, z, POST if pole else LONG_X if y == 4 else VANE if (i + y * 2) % 5 else COVERT)
        for s in (-1, 1):
            k.set(x + s * half, 1, z - 1, BAG).set(x + s * half, 1, z + 1, BAG)
        k.set(x - half, 5, z, 'lantern') if (x + z) % 3 == 0 else None
    # What they brought along: on the east side by the way in a table with the plan, on the west a pile of rope and pegs that were too small.
    tx, tz = m + R - 3, m + 13
    k.table(tx - 1, 1, tz, 3, 2, 'spruce', things=('candle[candles=3,lit=true]', 'white_carpet'))
    k.note(tx + 1, 1, tz - 3, 'Tying It Down', 'It is one gust. We have watched it for a month and it is always the same one. A thing that is one thing can be caught.', 'Sewed a sock out of everything orange that we had and held it open. It was full by lunch.',
           'Eight ropes round the toe, eight pegs. There was a good deal of shouting. The knot is the best any of us has ever made.', 'It is still blowing. It has its back to us now, that is all. Nobody is to walk round to the front.', facing='west')
    k.loot(tx + 2, 1, tz + 1, 'west').loot(tx + 1, 1, tz + 4, 'north', kind='barrel')
    ux, uz = m - R + 4, m + 12
    coil(k, ux, 1, uz)
    coil(k, ux + 2, 1, uz + 2)
    coil(k, ux + 1, 1, uz + 5)
    for i in range(4):
        k.fill(ux - 1, 1 + i // 2, uz - 6 + i % 2, ux + 3, 1 + i // 2, uz - 6 + i % 2, ASH_X)
    k.loot(ux, 1, uz + 3, 'east', kind='barrel')
    # The doorway stands on the north side, where whatever is blown away here ends up.
    k.fill(m - 6, 0, 13, m + 6, 0, 18, SHELL)
    for s in (-1, 1):
        k.fill(m + s * 5, 1, 13, m + s * 5, 8, 13, POST).fill(m + s * 5, 1, 17, m + s * 5, 8, 17, POST).fill(m + s * 5, 8, 14, m + s * 5, 8, 16, LONG_Z)
        k.set(m + s * 5, 9, 13, 'lantern').set(m + s * 5, 9, 17, 'lantern')
    k.fill(m - 4, 8, 13, m + 4, 8, 13, LONG_X)
    for x in range(m - 4, m + 5):
        k.set(x, 7, 13, TIP if x % 3 else VANE)
    k.lair((m, 1, m), (m, 1, 15))
    from places_flight_giants import lit
    return lit(k, *((m + s, 34, z) for s in (-2, 2) for z in range(z0 + 5, z1, 7)), (52, 39, 74))


def draw(c):
    from places_flight_giants import lifeboat, paper, umbrella
    umbrella(c)
    lifeboat(c)
    lifted_ship(c)
    kite_winch(c)
    paper(c)
    windbreak(c)
