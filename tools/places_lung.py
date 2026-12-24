"""The places of Lung: a camp laid out like one breath round a metronome as tall as a church, the bellows somebody turned round to give the ground some air, a lift that is a pair
of lungs with its last load still under it and the chest that was built for a breath the world would not let out. copy_019.py calls draw(c)."""

import math

from craft import DIRS
from joinery import cart, winding
from places_forms import gear, letters
from places_hangingsea import cells, shell
from places_kilnworld import Potter, capsule, finish
from places_solids import tube

TAU = math.tau
SOIL = {'cc:spongestone': 6, 'cc:pleura': 2, 'cc:rib_bone': 1}
CASE = {'mangrove_planks': 5, 'stripped_mangrove_wood': 2}
POST = 'stripped_mangrove_log[axis=y]'
BRASS = {'waxed_copper_block': 2, 'waxed_cut_copper': 3}


def fill(second):
    """How full the world is at a second of its breath: in for ten, held for two, out for ten, held for two. The game counts the same."""
    ease = lambda v: v * v * (3 - 2 * v)
    second %= 24
    return ease(second / 10) if second < 10 else 1 if second < 12 else 1 - ease((second - 12) / 10) if second < 22 else 0


def second(x, z):
    """Where a spot lies on a dial of 24 seconds that starts in the south and fills towards the west."""
    return ((math.degrees(math.atan2(z, x)) - 90) % 360) / 15


def strip(s):
    """The paint of one second on a floor: pink for in, white for out and bone for the two holds."""
    n = int(s)
    return ('pink_concrete', 'pink_terracotta')[n % 2] if n < 10 else ('white_concrete', 'calcite')[n % 2] if 12 <= n < 22 else ('cc:rib_bone', 'bone_block[axis=y]')[n % 2]


def moulding(k, x0, z0, x1, z1, y, stairs, top=False):
    """A course of stairs round a box with its low side out."""
    half = ',half=top' if top else ''
    for x in range(x0, x1 + 1):
        k.set(x, y, z0, '%s[facing=south%s]' % (stairs, half)).set(x, y, z1, '%s[facing=north%s]' % (stairs, half))
    for z in range(z0 + 1, z1):
        k.set(x0, y, z, '%s[facing=east%s]' % (stairs, half)).set(x1, y, z, '%s[facing=west%s]' % (stairs, half))
    return k


def rib(k, x, z, angle, h, reach, block='cc:rib_bone', thick=1.6):
    """A rib out of the ground that curves over towards a bearing and ends in a point. Returns its tip."""
    tip = (x, 0, z)
    for i in range(int(h * 2.4) + 1):
        t = i / (h * 2.4)
        out, y, r = reach * (1 - math.cos(t * math.pi / 2)) - 1.6 * math.sin(t * math.pi), h * math.sin(t * math.pi / 2), thick * (1 - t) + 0.45
        tip = (x + out * math.cos(angle), y, z + out * math.sin(angle))
        for a in range(math.floor(tip[0] - r), math.ceil(tip[0] + r) + 1):
            for b in range(max(0, math.floor(y - r)), math.ceil(y + r) + 1):
                for d in range(math.floor(tip[2] - r), math.ceil(tip[2] + r) + 1):
                    if math.dist((a, b, d), tip) <= r:
                        k.set(a, b, d, block)
    return tuple(round(v) for v in tip)


def bag(k, cx, cz, full, out):
    """A tent for two that is as full as the world was at that moment: a lid over two cots when it is empty, a balloon when it is not. out is its bearing from the middle."""
    r, h = 5.5 - 0.8 * full, 1.6 + 7.6 * full
    ux, uz = -math.cos(out), -math.sin(out)
    way = max(DIRS, key=lambda w: -DIRS[w][0] * ux - DIRS[w][1] * uz)
    bx, bz = DIRS[way]
    cloth = lambda x, z: ('pink_wool', 'white_wool')[int((math.atan2(z - cz, x - cx) - out) / TAU * 8 + 8.5) % 2]
    for x in range(int(cx - 7), int(cx + 8)):
        for z in range(int(cz - 7), int(cz + 8)):
            if math.hypot(x - cx, z - cz) < r - 0.6:
                k.set(x, 0, z, 'pink_terracotta')
    cots = [(cx + bz * s, cz + bx * s) for s in (-1, 1)]
    if full < 0.2:
        for x in range(int(cx - 7), int(cx + 8)):
            for z in range(int(cz - 7), int(cz + 8)):
                d = math.hypot(x - cx, z - cz) + 0.8 * math.sin(x * 1.3 + z * 0.7)
                if d < r - 1.2:
                    k.set(x, 1, z, cloth(x, z))
                elif d < r + 0.8:
                    k.set(x, 1, z, cloth(x, z).replace('wool', 'carpet'))
        for x, z in cots:
            for i in (-1, 0, 1, 2):
                k.set(x + bx * i, 2, z + bz * i, cloth(x + bx * i, z + bz * i).replace('wool', 'carpet') if i != 2 else cloth(x + bx * i, z + bz * i))
        return
    waist = 0.34 * h

    def inside(x, y, z):
        d = math.hypot(x - cx, z - cz) / r
        return d * d + ((y - waist) / (h - waist)) ** 2 <= 1 if y > waist else d <= 1 - 0.14 * ((waist - y) / waist) ** 2
    body = cells((int(cx - 7), 1, int(cz - 7), int(cx + 7), int(h) + 1, int(cz + 7)), inside)
    skin = {p for p in body if any((p[0] + a, p[1] + b, p[2] + d) not in body and p[1] + b > 0 for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)))}
    for x, y, z in skin:
        along, side = (x - cx) * ux + (z - cz) * uz, (z - cz) * ux - (x - cx) * uz
        if along > 1.5 and abs(side) < 1.1 and y <= (3 if h > 5 else 2):
            continue
        k.set(x, y, z, 'cc:rib_bone' if along > 1.5 and abs(side) < 2.1 and y <= (4 if h > 5 else 3) else cloth(x, z))
    k.set(cx, int(h) + 1, cz, 'cc:rib_bone')
    for x, z in cots:
        k.bed(round(x), 1, round(z), way, 'pink')
    k.set(cx + bx, 1, cz + bz, 'barrel[facing=up]').set(cx + bx, 2, cz + bz, 'white_candle[candles=2,lit=true]')
    if h > 6:
        k.fill(cx, 5, cz, cx, int(h), cz, 'iron_chain[axis=y]').set(cx, 4, cz, 'lantern[hanging=true]')
    for q in (0.6, -0.6):
        k.soft(cx - ux * 1.6 + math.cos(out + q * 1.9) * r, 1, cz - uz * 1.6 + math.sin(out + q * 1.9) * r, 'mangrove_fence')


def tally_camp(c):
    k = Potter(c.build('lung_tally_camp', (63, 51, 63), 'the crews camp, pitched round the metronome that kept the count for them. Its arm stopped on the in. The tents stand round it like the moments of one '
                       'breath, from flat on the ground to full and back'), grain=(4.6, 3.2))
    X, Z = 31, 30
    LEAN = math.radians(20)

    def wide(y):
        return round(8.4 - 4.4 * (y - 8) / 32)

    def deep(y):
        return round(7.3 - 3.3 * (y - 8) / 32)

    # The foot of the metronome: a room for the spring, with what each side is for painted on the front.
    k.fill(X - 10, 0, Z - 9, X + 10, 0, Z + 9, CASE).ring(X - 10, 1, Z - 9, X + 10, 6, Z + 9, CASE).fill(X - 11, 7, Z - 10, X + 11, 7, Z + 10, 'mangrove_planks')
    moulding(k, X - 11, Z - 10, X + 11, Z + 10, 1, 'mangrove_stairs')
    moulding(k, X - 11, Z - 10, X + 11, Z + 10, 6, 'mangrove_stairs', top=True)
    for x in (X - 10, X - 5, X + 5, X + 10):
        k.fill(x, 1, Z - 10, x, 6, Z - 10, POST)
    for z in (Z - 9, Z - 3, Z + 3, Z + 9):
        k.fill(X - 11, 1, z, X - 11, 6, z, POST).fill(X + 11, 1, z, X + 11, 6, z, POST)
    letters(k, 'IN', X - 6, 6, Z + 9, 'south', 'pink_concrete', 'black_concrete')
    letters(k, 'OUT', X + 4, 6, Z + 9, 'south', 'white_concrete', 'black_concrete')
    for x in range(X - 11, X + 12):
        k.set(x, 6, Z + 10, 'air').set(x, 7, Z + 9, 'mangrove_planks')
    k.air(X - 1, 1, Z - 10, X + 1, 4, Z - 9).fill(X - 2, 1, Z - 10, X - 2, 5, Z - 10, POST).fill(X + 2, 1, Z - 10, X + 2, 5, Z - 10, POST).fill(X - 2, 5, Z - 10, X + 2, 5, Z - 10, 'stripped_mangrove_log[axis=x]')
    # The case, narrower every seven courses, with posts at the corners and one up the middle of three sides.
    for y in range(8, 41):
        w, d = wide(y), deep(y)
        for x in range(-w, w + 1):
            for z in range(-d, d + 1):
                a, b = abs(x), abs(z)
                if a < w - 1 and b < d - 1:
                    continue
                if a >= w - 1 and b >= d - 1:
                    block = CASE if a == w - 1 and b == d - 1 else POST
                elif a == w or b == d:
                    block = POST if (z == 0 and a == w) or (x == 0 and z == -d) else 'waxed_cut_copper' if y in (8, 16, 24, 35) and z != d else None
                elif z == d - 1:
                    tick = y % 3 == 0 and 1 <= a <= 2 + y // 3 % 2
                    block = 'black_concrete' if x == 0 or tick else 'calcite' if a <= w - 3 else CASE
                else:
                    block = CASE
                if block:
                    k.set(X + x, y, Z + z, block)
        if y in (16, 24, 35):
            k.fill(X - w + 2, y, Z - d + 2, X + w - 2, y, Z + d - 2, 'mangrove_planks')
        if y % 9 in (3, 4, 5) and y < 34:
            for q in (-1, 1):
                for x, z in ((w - 1, q * (d // 2)), (1 - w, q * (d // 2)), (q * (w // 2), 1 - d)):
                    k.set(X + x, y, Z + z, 'pink_stained_glass_pane')
    # Under its cap it is open on all sides, so the count could be called to the whole camp.
    for y in range(36, 40):
        w, d = wide(y), deep(y)
        for x in range(-w, w + 1):
            for z in range(-d, d + 1):
                a, b = abs(x), abs(z)
                if (a == w or b == d or a == w - 1 or b == d - 1) and not (a >= w - 1 and b >= d - 1):
                    k.set(X + x, y, Z + z, 'iron_bars' if y < 38 and (a == w - 1 and b < d - 1 or b == d - 1 and a < w - 1) else 'air')
    # The key it was wound with, left in.
    for y in range(7, 20):
        for z in range(Z - 7, Z + 8):
            u, v = abs(z - Z), abs(y - 13)
            if math.hypot(u - 3.6, v) < 3.1 and math.hypot(u - 3.7, v) > 1.2 or u < 2 and v < 1.6:
                k.set(X + 12, y, z, 'waxed_copper_block' if (u + v) % 3 else 'waxed_cut_copper')
    k.fill(X + 6, 13, Z, X + 12, 13, Z, 'iron_block').fill(X + 9, 12, Z - 1, X + 9, 14, Z + 1, 'waxed_exposed_cut_copper')
    k.fill(X - 5, 40, Z - 5, X + 5, 40, Z + 5, 'mangrove_planks')
    top = k.hip(X - 5, Z - 5, X + 5, Z + 5, 41, 'mangrove_stairs', over=1)
    k.set(X, top + 1, Z, 'waxed_copper_block').set(X, top + 2, Z, 'waxed_lightning_rod')
    k.fill(X, 38, Z, X, 39, Z, 'iron_chain[axis=y]').set(X, 37, Z, 'bell[attachment=ceiling,facing=north]')

    # The arm. It stands over on the side that is marked in and it has stood there for a long time.
    def front(y):
        return Z + deep(min(40, max(8, y))) + 1
    for i in range(-14, 96):
        v = i * 0.4
        x, y = X - v * math.sin(LEAN), 12 + v * math.cos(LEAN)
        for q in (-0.5, 0.5):
            k.set(round(x + q), round(y), front(round(y)), 'waxed_copper_block')
    for x in range(X - 3, X + 4):
        for y in range(9, 16):
            r = math.hypot(x - X, y - 12)
            if r < 3.2:
                k.set(x, y, front(12) + (1 if r < 1.5 else 0), 'gold_block' if r < 1.5 else BRASS)
    # Its weight has a seat in it. Somebody rode from side to side in there and called it.
    seat = {}
    for x in range(X - 18, X + 4):
        for y in range(20, 40):
            du, dv = x - X, y - 12
            u, v = du * math.cos(LEAN) + dv * math.sin(LEAN), dv * math.cos(LEAN) - du * math.sin(LEAN)
            if 13.2 <= v <= 23 and abs(u) <= 3 + (v - 13.2) * 0.28:
                seat[x, y] = True
    f = front(27)
    for x, y in seat:
        rim = any((x + a, y + b) not in seat for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        edge = any((x + a, y + b) not in seat for a in (-1, 0, 1) for b in (-1, 0, 1))
        for z in range(f, f + 6):
            if rim or z in (f, f + 5):
                k.set(x, y, z, 'waxed_exposed_cut_copper' if edge and z in (f, f + 5) else 'waxed_cut_copper' if rim else 'waxed_copper_block')
            else:
                k.set(x, y, z, 'mangrove_planks' if y <= 25 else 'air')
    for x in range(21, 29):
        for y in range(25, 34):
            r = math.hypot(x - 24.5, y - 29.5)
            if r < 3 and (x, y) in seat:
                k.set(x, y, f + 5, 'pink_stained_glass' if r < 2.2 else 'gold_block')
    k.air(27, 26, f - 2, 27, 27, f).set(27, 25, f - 1, 'mangrove_planks').set(27, 25, f, 'mangrove_planks').set(27, 24, f - 1, 'mangrove_planks')
    k.chair(25, 26, f + 3, 'south', 'mangrove_stairs').loot(23, 26, f + 2, 'east').note(26, 26, f + 4, 'For Whoever Has the Seat', 'You go over on the in and come back on the out. Keep your feet up and call it.\n\nIf it stops, stay where you are. It has not stopped before.', facing='north')
    k.set(25, 33, f + 2, 'lantern[hanging=true]')
    # There is another door for when it stands on the other side. It has a bar across.
    k.air(X + 4, 26, f - 2, X + 4, 27, f - 1).set(X + 4, 26, f - 1, 'iron_bars').fill(X + 4, 25, f - 1, X + 4, 25, f + 1, 'mangrove_slab[type=top]')

    # Inside: the spring under the floor, the wheel, the bell and the books.
    for x in range(X - 1, X + 7):
        for y in range(1, 7):
            for z in range(Z - 3, Z + 4):
                r = math.hypot(y - 3.6, z - Z)
                if r <= 2.7:
                    k.set(x, y, z, 'waxed_copper_block' if x in (X - 1, X + 6) else 'waxed_weathered_cut_copper' if r > 1.6 or x % 2 else 'iron_block')
    for x in (X - 2, X + 7):
        k.fill(x, 1, Z, x, 3, Z, POST).set(x, 4, Z, 'iron_block').set(x, 4, Z - 1, 'iron_bars').set(x, 4, Z + 1, 'iron_bars')
    k.flight(26, 1, Z - 4, 'south', 7, 2, 'mangrove_stairs')
    gear(k, X, 12, Z + 5, 3, 'z', 'waxed_exposed_cut_copper', 'waxed_exposed_copper')
    gear(k, X - 4, 14, Z + 4, 2, 'z', 'waxed_oxidized_cut_copper', 'waxed_oxidized_copper')
    k.fill(X, 12, Z + 4, X, 12, Z + 8, 'iron_block').fill(X - 4, 14, Z + 1, X - 4, 14, Z + 4, 'iron_block').fill(X - 4, 8, Z + 2, X - 4, 13, Z + 2, POST)
    k.flight(X + 4, 8, Z + 5, 'north', 9, 2, 'mangrove_stairs')
    for y, r in ((22, 0.9), (21, 1.5), (20, 1.9), (19, 2.4)):
        k.disc(X + 1, y, Z + 1, r, 'waxed_copper_block', inner=0 if y == 22 else r - 1.1)
    k.set(X + 1, 23, Z + 1, 'iron_chain[axis=y]').set(X + 1, 20, Z + 1, 'iron_block').fill(X - 5, 23, Z + 1, X + 5, 23, Z + 1, 'stripped_mangrove_log[axis=x]').set(X + 1, 23, Z + 1, 'iron_block')
    k.flight(X - 3, 17, Z - 4 + 1, 'south', 8, 2, 'mangrove_stairs')
    k.fill(X - 4, 25, Z - 3, X + 3, 29, Z - 3, {'bookshelf': 3, 'chiseled_bookshelf[facing=south,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_4_occupied=true]': 1})
    k.fill(X - 4, 30, Z - 3, X + 3, 30, Z - 3, 'mangrove_slab[type=bottom]').fill(X + 4, 25, Z + 1, X + 4, 28, Z + 2, 'bookshelf').fill(X + 4, 25, Z - 3, X + 4, 36, Z, POST).fill(X + 4, 25, Z - 3, X + 4, 36, Z - 1, 'air')
    k.ladder(X + 3, Z, 25, 36, 'west')
    k.desk(X, 25, Z - 1, 'south', 3, 'mangrove').set(X + 1, 33, Z + 1, 'lantern[hanging=true]').set(X + 1, 34, Z + 1, 'iron_chain[axis=y]')
    k.note(X + 2, 25, Z + 2, 'The Count', 'It is written down twice, by two of us, so that one can blink.\n\nThe two books have never been different.', facing='west')

    # What the ones who kept it going had about them. There are two of everything.
    for x, z in ((X - 7, Z - 6), (X + 7, Z - 6), (X - 7, Z + 6), (X + 8, Z + 6), (X + 1, Z - 6), (X + 1, Z + 6)):
        k.set(x, 6, z, 'lantern[hanging=true]')
    for z in (Z - 7, Z - 4):
        k.bed(X + 7, 1, z, 'east', 'pink').set(X + 8, 1, z + 1, 'barrel[facing=up]').set(X + 8, 2, z + 1, 'white_candle[candles=1,lit=true]')
    k.fill(X - 9, 1, Z + 8, X - 7, 1, Z + 8, 'mangrove_slab[type=top]').set(X - 9, 2, Z + 8, 'lantern').set(X - 7, 2, Z + 8, 'flower_pot').set(X - 9, 1, Z - 8, 'smithing_table').set(X - 8, 1, Z - 8, 'grindstone[face=floor,facing=south]')
    k.fill(X - 9, 1, Z - 3, X - 9, 2, Z - 1, 'barrel[facing=east]').set(X - 9, 3, Z - 2, 'barrel[facing=up]').set(X + 9, 1, Z + 8, 'cauldron').set(X + 8, 1, Z + 8, 'barrel[facing=up]').set(X + 4, 1, Z + 8, 'anvil[facing=east]')
    for x, y, z in ((X - 4, 15, Z - 3), (X + 3, 15, Z - 1), (X + 1, 23, Z + 4), (X + 4, 23, Z + 3), (X - 2, 34, Z), (X, 39, Z - 2)):
        k.set(x, y, z, 'lantern[hanging=true]')
    k.set(X - 5, 8, Z - 5, 'barrel[facing=up]').set(X - 4, 8, Z - 5, 'barrel[facing=up]').set(X - 5, 9, Z - 5, 'decorated_pot').set(X + 5, 8, Z - 5, 'fletching_table').set(X + 4, 8, Z - 5, 'cauldron')
    k.fill(X, 17, Z + 1, X, 18, Z + 1, 'iron_chain[axis=y]').fill(X + 2, 17, Z + 1, X + 2, 18, Z + 1, 'iron_chain[axis=y]').set(X - 1, 17, Z - 4, 'mangrove_stairs[facing=north]').set(X + 1, 17, Z - 4, 'mangrove_stairs[facing=north]')
    k.set(X - 2, 25, Z - 1, 'lectern[facing=south,has_book=true]').set(X - 3, 25, Z - 1, 'lectern[facing=south,has_book=true]')

    # A dial round the foot with a strip for every second, so nobody had to be told when to lift. Posts stand where it turns.
    for x in range(X - 20, X + 21):
        for z in range(Z - 20, Z + 21):
            r = math.hypot(x - X, z - Z)
            if 15 < r <= 18.4 and k.empty(x, 0, z):
                k.set(x, 0, z, strip(second(x - X, z - Z)))
            elif 14 < r <= 19.3 and k.empty(x, 0, z):
                k.set(x, 0, z, 'cc:rib_bone')
    for s in (0, 10, 12, 22):
        a = math.radians(90 + s * 15)
        x, z = X + 17 * math.cos(a), Z + 17 * math.sin(a)
        if s:
            k.fill(x, 1, z, x, 3, z, 'bone_block[axis=y]').set(x, 4, z, 'lantern')
    for i in range(9):
        a = math.radians(150 + i * 30)
        bag(k, round(X + 24.4 * math.cos(a)), round(Z + 24.4 * math.sin(a)), fill(4 + i * 2), a)
    # They took the front off to see the arm and ate from it. It is laid for everybody.
    for x in range(8, 28):
        w = 3.4 - (x - 8) * 0.09
        for z in range(47, 56):
            off = abs(z - 51)
            if off <= w:
                k.set(x, 1, z, 'stripped_mangrove_log[axis=x]' if off > w - 1 or x in (8, 27) else 'mangrove_planks' if (x + z) % 7 else 'waxed_cut_copper')
                if x % 3 == 0 and off > w - 1 and 8 < x < 27:
                    k.set(x, 2, z, ('flower_pot', 'white_candle[candles=1,lit=false]', 'decorated_pot', 'flower_pot')[(x // 3 + z) % 4])
        if x % 3 == 0 and 8 < x < 27:
            k.chair(x, 1, 51 - round(w + 0.6), 'south', 'cherry_stairs').chair(x, 1, 51 + round(w + 0.6), 'north', 'cherry_stairs')
    k.set(12, 2, 51, 'cake').set(18, 2, 51, 'cake[bites=3]').set(23, 2, 51, 'lantern').set(15, 2, 51, 'lantern')
    # The bakehouse. They timed the baking to it and it rose all the same.
    for y in range(1, 6):
        r = 3.5 * math.sqrt(max(0, 1 - (y / 5.6) ** 2))
        k.disc(45, y, 52, r, {'cc:rib_bone': 3, 'bone_block[axis=y]': 1}, inner=max(0, r - 1.3) if y < 5 else 0)
    k.fill(41, 1, 52, 43, 2, 52, 'air').set(44, 1, 52, 'campfire[lit=true]').set(45, 1, 52, 'shroomlight').set(41, 3, 52, 'cc:rib_bone').fill(46, 6, 52, 46, 9, 52, 'cc:rib_bone').set(46, 10, 52, 'campfire[lit=true]')
    for x, z in ((36, 49), (36, 55), (41, 48), (41, 56)):
        k.fill(x, 1, z, x, 4, z, POST)
    for x in range(35, 43):
        for z in range(47, 58):
            k.set(x, 5 + (1 if 49 < z < 55 else 0), z, ('pink_wool', 'white_wool')[z // 2 % 2])
    k.fill(37, 1, 50, 37, 1, 54, 'mangrove_slab[type=top]').set(37, 2, 50, 'cake').set(37, 2, 52, 'cake').set(37, 2, 54, 'honeycomb_block').loot(39, 1, 49, 'south', kind='barrel').set(40, 1, 49, 'barrel[facing=up]')
    k.fill(39, 1, 55, 40, 1, 55, 'white_wool').set(39, 2, 55, 'white_wool').set(38, 4, 52, 'lantern[hanging=true]').set(38, 5, 52, 'iron_chain[axis=y]')
    # Barrels came in twos and so did everything else.
    for x, z in ((50, 54), (50, 57), (53, 55), (47, 58), (4, 57), (7, 59)):
        k.fill(x, 1, z, x + 1, 1 + (x + z) % 2, z, 'barrel[facing=up]')
    cart(k, 40, 1, 60, 'west', 'mangrove', ('cc:spongestone', 'cc:rib_bone'))
    # A seesaw, for the ones who were off.
    for x in range(16, 28):
        h = round((1 + (x - 16) * 0.26) * 2) / 2
        k.fill(x, int(h), 59, x, int(h), 60, 'mangrove_slab[type=%s]' % ('top' if h % 1 else 'bottom'))
    k.fill(22, 1, 59, 22, 1, 60, POST).fill(17, 2, 59, 17, 2, 60, 'mangrove_fence').fill(26, 4, 59, 26, 4, 60, 'mangrove_fence')
    for x, z, a, h in ((5, 6, 45, 15), (57, 7, 135, 17), (2, 31, 0, 12), (60, 34, 180, 13), (31, 1, 90, 0)):
        if h:
            tip = rib(k, x, z, math.radians(a), h, h * 0.6)
            k.soft(tip[0], tip[1] - 1, tip[2], 'iron_chain[axis=y]').soft(tip[0], tip[1] - 2, tip[2], 'lantern[hanging=true]')
    for i in range(15):
        x = 41 + i
        k.soft(x, 7 - round(1.6 * math.sin(i / 14 * math.pi)), 5, 'iron_chain[axis=x]')
        if i % 3 != 1 and 0 < i < 14:
            k.soft(x, 6 - round(1.6 * math.sin(i / 14 * math.pi)), 5, ('pink_wool', 'white_wool')[i // 3 % 2])
    k.fill(41, 1, 5, 41, 7, 5, POST).fill(55, 1, 5, 55, 7, 5, POST)
    for x in (15, 17):
        k.set(x, 1, 5, 'water_cauldron[level=3]').set(x, 1, 4, 'barrel[facing=up]')
    k.path([(31, 62), (31, 50)], 4, {'cc:rib_bone': 3, 'bone_block[axis=y]': 1}).path([(31, 19), (31, 8)], 3, 'cc:rib_bone')
    k.ground(SOIL, edge=5)
    k.note(X, 1, Z + 12, 'Tally Sheet', 'In: lift. Out: set down. Hold: nobody speaks.\nWe moved the camp to the count so we would not lose it.',
           'Day 200. Marked the floor so the new ones do not need telling.\nDay 380. Nobody has been told anything in some time.', facing='south')
    return finish(k)


PLANK = {'cherry_planks': 6, 'stripped_cherry_wood': 1}
BEAM = 'cherry_log[axis=y]'


def bellows_works(c):
    k = Potter(c.build('lung_bellows_works', (64, 53, 45), 'the bellows that fed the crews hoists, big enough to sleep in. When the ground stopped on the in they took it off its pipe and put the nozzle in the ground '
                       'to give it some air'), grain=(5.2, 3.4))
    Z, HX, HY, LONG = 22, 47, 9.5, 36
    LOW, HIGH = math.radians(30), math.radians(62)

    def leaf(s):
        """Half the width of a board, s blocks along it from the hinge."""
        return 3 + 10.6 * max(0, math.sin(math.pi * (s / LONG) ** 1.25)) ** 0.8 if 0 <= s <= LONG else -1

    def on(x, y, angle):
        """How far along a board from the hinge and how far over it a place is."""
        dx, dy = HX - x, y - HY
        return dx * math.cos(angle) + dy * math.sin(angle), dy * math.cos(angle) - dx * math.sin(angle)

    def at(s, angle, over=0):
        return HX - s * math.cos(angle) + over * math.sin(angle), HY + s * math.sin(angle) + over * math.cos(angle)

    def lungs(s, z):
        """The mark on the upper board: a pair of lungs and their pipe, in the middle of the board."""
        a = abs(z)
        lobe = math.hypot((s - 17) / 9.2, (a - 5 + 0.12 * (s - 17)) / (3.9 - 0.12 * (s - 17))) if s < 26 else 9
        if a < 0.6 and 19 < s < 32 or capsule((s, a, 0), (24, 0, 0), (19, 4.2, 0), 0.7, 0.6) < 0:
            return 'cc:rib_bone'
        return None if lobe > 1 else 'cc:rib_bone' if lobe > 0.8 else 'nether_wart_block' if (s * 1.7 + a * 2.3) % 9 < 1.4 else 'pink_concrete'
    leather = set()
    for x in range(4, HX + 2):
        for y in range(8, 53):
            s1, d1 = on(x, y, LOW)
            s2, d2 = on(x, y, HIGH)
            for z in range(-14, 15):
                a = abs(z)
                if -1.2 < d1 <= 0.9 and a <= leaf(s1):
                    rim = a > leaf(s1) - 1.5 or s1 > LONG - 1.5
                    k.set(x, y, Z + z, 'waxed_copper_block' if rim and int(s1) % 5 == 0 and d1 < -0.2 else 'cherry_wood' if rim else PLANK)
                elif -0.9 <= d2 < 1.2 and a <= leaf(s2):
                    rim = a > leaf(s2) - 1.5 or s2 > LONG - 1.5
                    mark = lungs(s2, z) if d2 > 0.1 else None
                    k.set(x, y, Z + z, mark or ('waxed_copper_block' if rim and int(s2) % 5 == 0 and d2 > 0.2 else 'cherry_wood' if rim else PLANK))
                elif d1 > 0.9 and d2 < -0.9:
                    far, turn = math.hypot(HX - x, y - HY), math.atan2(y - HY, HX - x)
                    fold = 1 - abs((turn - LOW) / (HIGH - LOW) * 5 % 1 - 0.5) * 2
                    if a <= leaf(far) - 0.6 - 3 * fold and far <= LONG - 0.4 - 3 * fold:
                        leather.add((x, y, z))
    for x, y, z in leather:
        for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            if (x + a, y + b, z + d) not in leather and on(x + a, y + b, LOW)[1] > 0.9 and on(x + a, y + b, HIGH)[1] < -0.9:
                fold = 1 - abs((math.atan2(y - HY, HX - x) - LOW) / (HIGH - LOW) * 5 % 1 - 0.5) * 2
                k.set(x, y, Z + z, 'red_nether_bricks' if fold > 0.72 else 'nether_wart_block' if fold > 0.3 else 'shroomlight' if (x * 3 + y * 5 + abs(z) * 7) % 41 == 0 else 'pink_wool')
                break
    for x, y, z in leather:
        # A patch on the side, sewn on in a hurry.
        if math.hypot(x - 27, y - 30) < 5 and z > 0 and (x, y, z + 1) not in leather:
            k.set(x, y, Z + z, 'cc:rib_bone' if math.hypot(x - 27, y - 30) > 4 and (x + y) % 2 else 'white_wool')
    # Both handles, with a knob to hold on to. The upper one has a bar across it for the ropes.
    for angle, end in ((LOW, 45), (HIGH, 46)):
        for x in range(2, 40):
            for y in range(20, 53):
                s, d = on(x, y, angle)
                for z in range(-4, 5):
                    if LONG - 1 <= s <= end and abs(d) <= 1.1 and abs(z) <= 2.4 - 0.1 * (s - LONG) or angle == HIGH and math.dist((s, d, z), (end - 1, 0, 0)) < 2.9:
                        k.set(x, y, Z + z, 'stripped_cherry_wood')
    bx, by = (round(v) for v in at(42, HIGH))
    k.fill(bx, by, Z - 18, bx, by, Z + 18, 'cherry_log[axis=z]').fill(bx, by + 1, Z - 3, bx, by + 1, Z + 3, 'waxed_exposed_cut_copper')
    # The nozzle and the hole in the ground they put it in. The skin round it has gone red.
    mouth = (HX + 7.5, 0.5, Z)
    tube(k, (HX - 0.5, HY - 0.5, Z), mouth, 3.6, 'waxed_cut_copper', r2=2.4, band='waxed_exposed_cut_copper', every=3)
    for x in range(HX - 8, 64):
        for z in range(0, 45):
            r, a = math.hypot(x - mouth[0], z - Z), math.atan2(z - Z, x - mouth[0])
            wave = 0.7 * math.sin(a * 5) + 0.4 * math.sin(a * 9 + 1)
            if r < 3.1:
                k.set(x, 0, z, 'black_concrete')
            elif r < 6.2 + wave * 0.6:
                k.set(x, 0, z, 'cc:pleura')
                for y in range(1, 3 if 3.6 < r < 5.3 else 2):
                    k.soft(x, y, z, 'cc:rib_bone' if y == 2 or r < 4 else 'cc:pleura')

    # It lies on trestles. The place under it is dry, so that is where they worked.
    for x in (17, 25, 33, 40):
        top = math.floor(HY + (HX - x) * math.tan(LOW) - 1.4)
        half = int(leaf((HX - x) / math.cos(LOW))) - 2
        k.fill(x, top, Z - half, x, top, Z + half, 'cherry_log[axis=z]')
        for z in (-half, -4, 4, half):
            k.fill(x, 1, Z + z, x, top - 1, Z + z, BEAM).set(x, 1, Z + z, 'cc:rib_bone')
        for i in range(1, 5):
            for q in (-1, 1):
                k.soft(x, top - i, Z + q * (half - i), 'cherry_wood').soft(x, top - i, Z + q * (4 + i), 'cherry_wood')
    for z in (-4, 4):
        for x in range(18, 40):
            y = math.floor(HY + (HX - x) * math.tan(LOW) - 1.4)
            k.soft(x, y, Z + z, 'cherry_log[axis=x]')
    hx, hy = at(41, LOW)
    k.fill(hx, hy - 2, Z - 4, hx, hy - 2, Z + 4, 'cherry_log[axis=z]')
    for q in (-1, 1):
        k.fill(hx, 1, Z + q * 4, hx, hy - 3, Z + q * 4, BEAM).set(hx, 1, Z + q * 4, 'cc:rib_bone')
        for i in range(1, 4):
            k.soft(hx, hy - 6 + i, Z + q * (4 - i), 'cherry_wood').soft(round(hx) + i, hy - 6 + i, Z + q * 4, 'cherry_wood')
    # A stair to the hole its air came in by. The flap over it hangs open.
    for x in range(26, 37):
        for z in range(-5, 6):
            for y in range(14, 24):
                s, d = on(x, y, LOW)
                r = math.hypot((s - 18.5) / 1.35, z)
                if -1.2 < d <= 0.9 and r < 3.6 and not k.empty(x, y, Z + z):
                    k.set(x, y, Z + z, 'waxed_cut_copper')
    k.flight(13, 1, Z - 1, 'east', 13, 3, 'cherry_stairs').flight(26, 14, Z - 1, 'east', 6, 3, 'cherry_stairs')
    for i in range(12):
        for z in (Z - 2, Z + 2):
            k.set(13 + i, 1 + i, z, 'stripped_cherry_log[axis=x]').set(13 + i, 2 + i, z, 'cherry_fence')
    for x in (17, 21, 25, 29):
        k.fill(x, 1, Z - 1, x, x - 15, Z - 1, BEAM).fill(x, 1, Z + 1, x, x - 15, Z + 1, BEAM)
    for i in range(6):
        x, y = at(18.5, LOW, 0)
        k.fill(35, 12 + i, Z - 2 + (i < 2), 35, 12 + i, Z + 2 - (i < 2), 'cc:pleura')
    for x in range(12, HX - 1):
        # The board is a hill inside, so it has steps up the middle.
        here, there = (next((y for y in range(45, 6, -1) if on(q, y, LOW)[1] <= 0.9), 0) for q in (x, x - 1))
        if there > here and not 27 <= x <= 32 and leaf(on(x, here, LOW)[0]) > 0:
            k.fill(x, here + 1, Z - 1, x, here + 1, Z + 1, 'cherry_stairs[facing=west]')

    def floor(x):
        """The height people stand at on the lower board."""
        return next(y for y in range(45, 6, -1) if on(x, y, LOW)[1] <= 0.9) + 1

    def side(x, y):
        return max((z for a, b, z in leather if (a, b) == (x, y)), default=0) - 1
    # They slept in it while it worked. Up on the in, down on the out.
    for i, x in enumerate((21, 23, 25, 27, 35, 37)):
        y = floor(x)
        z = min(side(x, y), side(x, y + 1))
        if z > 3:
            for q, way in ((-1, 'north'), (1, 'south')):
                k.bed(x, y, Z + q * (z - 1), way, ('pink', 'white')[i % 2])
                if i % 2 == 0 and z > 5:
                    k.set(x, y, Z + q * (z - 3), 'barrel[facing=up]').set(x, y + 1, Z + q * (z - 3), 'white_candle[candles=2,lit=true]')
    for x in (23, 28, 33, 39):
        y = max(b for a, b, z in leather if (a, z) == (x, 0))
        y += k.empty(x, y, Z)
        drop = 1 if x > 35 else 4
        k.fill(x, y - drop, Z, x, y - 1, Z, 'iron_chain[axis=y]').set(x, y - drop - 1, Z, 'lantern[hanging=true]')
    k.loot(43, floor(43), Z, 'west').set(43, floor(43), Z - 1, 'barrel[facing=up]').set(43, floor(43), Z + 1, 'barrel[facing=up]')
    # The way out on the lower handle, to look what the ground was doing.
    y0 = floor(21)
    k.set(21, y0, Z + 5, 'barrel[facing=up]').set(21, y0 + 1, Z + 5, 'lantern').set(21, y0, Z - 5, 'barrel[facing=up]').set(21, y0, Z - 4, 'barrel[facing=up]')
    k.note(21, y0, Z + 4, 'Night Crew', 'Sleeping in here is allowed. You go up on the in and you come down on the out and you do not dream.\n\nWhoever is at the wall gives the time to whoever is not.', facing='east')
    for x in range(9, 21):
        s1, top = on(x, floor(x), LOW)[0], floor(x)
        k.air(x, top, Z - 1, x, top + 2, Z + 1)
        if x in (18, 19):
            for z in (-2, 2):
                k.fill(x, top, Z + z, x, top + 3, Z + z, 'cc:rib_bone')
            k.fill(x, top + 3, Z - 1, x, top + 3, Z + 1, 'cc:rib_bone')
        if s1 > LONG - 1 and x > 9:
            w = 3 if s1 < 40 else 2
            for z in (-w, w):
                k.soft(x, top - 1, Z + z, 'stripped_cherry_wood').set(x, top, Z + z, 'cherry_fence').set(x, top + 1, Z + z, 'cherry_fence')
        if floor(x - 1) > top:
            k.fill(x, top, Z - 1, x, top, Z + 1, 'cherry_stairs[facing=west]')
    y1 = floor(9)
    for x in range(2, 11):
        for z in range(-5, 6):
            r = math.hypot(x - 6.5, z)
            if r < 4.6:
                k.set(x, y1 - 1, Z + z, PLANK if r < 3.7 else 'stripped_cherry_wood')
                if r >= 3.7 and not (x > 8 and abs(z) < 2):
                    k.fill(x, y1, Z + z, x, y1 + 1, Z + z, 'cherry_fence')
            if r < 2.6:
                k.set(x, y1 - 2, Z + z, 'stripped_cherry_wood')
    k.loot(4, y1, Z, 'east', kind='barrel').set(5, y1, Z - 2, 'lantern').chair(5, y1, Z + 2, 'west', 'cherry_stairs')

    # Eight of them worked it, four to a side. The ropes still go up to the bar.
    for q in (-1, 1):
        z = Z + q * 17
        k.disc(bx, 0, z, 5.2, 'cherry_planks').fill(bx, 5, z, bx, by - 1, z, 'iron_chain[axis=y]').fill(bx, 5, z + q, bx, by - 1, z + q, 'iron_chain[axis=y]')
        for y in range(1, 5):
            k.disc(bx, y, z, 1.6 if y != 2 else 1.2, 'stripped_cherry_log[axis=y]' if y < 4 else 'waxed_exposed_cut_copper')
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for n in range(2, 5):
                k.set(bx + a * n, 2, z + b * n, 'cherry_fence')
        k.set(bx + 3, 1, z + 3, 'lantern').set(bx - 3, 1, z - 3, 'barrel[facing=up]')
    k.note(bx - 5, 1, Z + 14, 'Pump Chart', 'One to a handle. One count to all of us. Down on the in. Up on the out.',
           'The count did not come from us. We checked. It was there when we got here and it will be there when we are done, which is the arrangement.', facing='west')
    # The pipe it used to fill, with the bolts beside it.
    tube(k, (59, 3.4, 44), (59, 3.4, 37), 2.4, 'waxed_weathered_cut_copper', band='waxed_oxidized_cut_copper', every=3)
    for x in range(55, 64):
        for y in range(0, 8):
            r = math.hypot(x - 59, y - 3.4)
            if 1.9 < r < 4.2:
                k.set(x, y, 37, 'waxed_copper_block' if 3 < r and int(math.atan2(y - 3.4, x - 59) / TAU * 16 + 16) % 2 else 'waxed_oxidized_cut_copper')
    for x, z in ((57, 34), (60, 33), (61, 35), (56, 36)):
        k.set(x, 1, z, 'waxed_lightning_rod[facing=east]')
    k.disc(52, 1, 38, 2.6, 'waxed_weathered_cut_copper').set(52, 2, 38, 'waxed_copper_block')
    k.note(50, 1, 32, 'Turned Round', 'It stopped on the in and we waited for the out. After a day we took the pipe off and put the nozzle in the ground.\n\nEight on the beam. It took everything we gave it.',
           'It has not given any back.', facing='south')
    # The workshop. Hides, glue and a table for eight.
    for x in range(14, 43):
        for z in range(9, 36):
            if abs(z - Z) <= leaf((HX - x) / math.cos(LOW)) and k.empty(x, 0, z):
                k.set(x, 0, z, {'cherry_planks': 4, 'cc:rib_bone': 2})
    for x, z, y in ((20, 12, 1), (20, 14, 1), (20, 13, 2), (28, 11, 1)):
        k.fill(x, y, z, x + 3, y, z, ('nether_wart_block', 'pink_wool')[y - 1] if x == 20 else 'nether_wart_block')
    k.fill(27, 1, 14, 31, 1, 14, 'cherry_slab[type=top]').set(27, 2, 14, 'pink_carpet').set(28, 2, 14, 'red_carpet').set(31, 2, 14, 'lantern').set(24, 1, 12, 'loom[facing=south]').set(32, 1, 12, 'crafting_table').set(33, 1, 12, 'cauldron')
    k.stove(36, 1, 13, 'south', pipe=5)
    k.table(27, 1, 29, 6, 2, 'cherry', chairs='cherry_stairs')
    for i in range(6):
        k.set(27 + i, 2, 29 + i % 2, ('flower_pot', 'white_candle[candles=1,lit=false]', 'decorated_pot')[i % 3])
    k.set(36, 1, 30, 'barrel[facing=up]').set(37, 1, 30, 'barrel[facing=up]').set(36, 2, 30, 'cake[bites=2]').set(20, 1, 30, 'barrel[facing=up]').set(20, 1, 31, 'barrel[facing=up]')
    for x, z in ((21, 26), (29, 26), (37, 26), (21, 18), (33, 18)):
        y = math.floor(HY + (HX - x) * math.tan(LOW) - 1.4)
        k.fill(x, y - 3, z, x, y, z, 'iron_chain[axis=y]').set(x, y - 4, z, 'lantern[hanging=true]')
    k.path([(1, 22), (12, 22)], 4, {'cc:rib_bone': 3, 'bone_block[axis=y]': 1})
    for x, z in ((5, 18), (5, 27), (45, 8), (48, 38)):
        k.lamp(x, 1, z, 4, post='cherry_fence', foot='cc:rib_bone')
    k.ground(SOIL, edge=5)
    for x in range(HX - 9, 64):
        for z in range(0, 45):
            r, a = math.hypot(x - mouth[0], z - Z), math.atan2(z - Z, x - mouth[0])
            if 6 < r < 16 and (a / TAU * 9 + 0.1 * math.sin(r * 0.9)) % 1 < 1.6 / r and k.get(x, 0, z) in ('spongestone', 'pleura', 'rib_bone', 'cherry_planks'):
                k.set(x, 0, z, 'nether_wart_block')
    return finish(k)


def the_lift(c):
    k = Potter(c.build('lung_the_lift', (57, 63, 45), 'the hoist: a balloon made like a pair of lungs, with a heart between them to heat it. A load went up on the in and came down on the out. The last one is still hanging '
                       'there with its lamps lit'), grain=(5, 3.4))
    X, Z = 29, 22
    tree = [((3.5, 45), (9, 40), 0.75), ((9, 40), (14, 34), 0.5), ((9, 40), (8, 33), 0.5), ((3.5, 45), (10, 46), 0.65), ((10, 46), (15, 42), 0.4), ((10, 46), (12, 50), 0.4), ((5, 45.5), (6.4, 53), 0.5), ((11, 38), (15.5, 38), 0.35),
            ((8.4, 36), (5, 34), 0.35), ((6, 49), (8.5, 52), 0.3), ((12.5, 44), (15, 46), 0.3)]

    def lobe(q, x, y, z):
        """Whether a place is in a lung: narrow at the top, hollow under the foot. The one on the east has room for the heart."""
        u, v = q * x, (y - 30) / 25
        if not 0 <= v < 1:
            return False
        t = max(0, (v - 0.28) / 0.72)
        w = (1 - t ** 2.3) ** 0.5
        du = (u - 9.6 + 3 * v ** 1.4) / (6.6 * w * (1 + 0.35 * max(0, 0.28 - v)))
        if abs(du * (1.1 if du < 0 else 1)) ** 2.3 + abs(z / (7.3 * w)) ** 2.3 > 1:
            return False
        return y >= 30 + 4.8 * math.exp(-((u - 8.5) ** 2 / 20 + z * z / 24)) and not (q > 0 and math.dist((u, y, z), (1.5, 37, 2)) < 6.4)
    air = {}
    for q in (-1, 1):
        body = cells((-18, 30, -9, 18, 55, 9), lambda x, y, z: lobe(q, x, y, z))
        air[q] = body - shell(body)
        for x, y, z in shell(body):
            pipe = min(capsule((q * x, y, 0), (*a, 0), (*b, 0), r, r) for a, b, r in tree)
            k.set(X + x, y, Z + z, 'white_wool' if pipe <= 0 else {'pink_wool': 5, 'cc:spongestone': 1})
    # The windpipe over them, in rings, and the two that lead off it.
    tube(k, (X, 50, Z), (X, 60.5, Z), 2.5, 'cc:pleura', band='cc:rib_bone', every=2, r2=3.2, bell=5)
    for q in (-1, 1):
        tube(k, (X, 50, Z), (X + q * 6, 44, Z), 1.9, 'cc:pleura', band='cc:rib_bone', every=2)
    # The heart is a boiler. It is still warm.
    for x in range(-6, 7):
        for y in range(-7, 7):
            for z in range(-5, 6):
                a, b, d = x / 4.3, y / 4.4 + 0.12, z / 4.2
                if (a * a + 2.25 * d * d + b * b - 1) ** 3 - a * a * b ** 3 - 0.1125 * d * d * b ** 3 <= 0:
                    k.set(X + 1 + x, 38 + y, Z + 1 + z, 'nether_wart_block' if (x + 2 * y + z) % 7 else 'red_nether_bricks')
    k.fill(X, 37, Z + 3, X + 2, 38, Z + 4, 'shroomlight').fill(X - 1, 36, Z + 5, X + 3, 36, Z + 5, 'waxed_exposed_cut_copper').fill(X - 1, 39, Z + 5, X + 3, 39, Z + 5, 'waxed_exposed_cut_copper').fill(X - 1, 37, Z + 5, X - 1, 38, Z + 5, 'waxed_exposed_cut_copper')
    k.fill(X + 3, 37, Z + 5, X + 3, 38, Z + 5, 'waxed_exposed_cut_copper').fill(X, 37, Z + 5, X + 2, 38, Z + 5, 'iron_bars')
    for t in range(13):
        a = math.pi * t / 12
        k.ball(X + 0.5 + 3 * math.cos(a), 43 + 3.5 * math.sin(a), Z + 1.5, 0.9, 'waxed_copper_block')
    k.fill(X - 2, 40, Z + 1, X - 2, 43, Z + 1, 'waxed_copper_block')
    # A frame under the lungs, a deck round the heart and the load on its chains.
    for z in (-6, 6):
        k.fill(X - 15, 29, Z + z, X + 15, 29, Z + z, 'cherry_log[axis=x]')
    for x in (-15, -8, 0, 8, 15):
        k.fill(X + x, 29, Z - 6, X + x, 29, Z + 6, 'cherry_log[axis=z]')
    for x in range(-5, 6):
        for z in range(-6, 8):
            if k.empty(X + x, 32, Z + z) and math.hypot((x - 1) / 1.1, z - 1) > 1.5:
                k.set(X + x, 32, Z + z, PLANK)
    for x in (-5, 5):
        k.fill(X + x, 30, Z - 6, X + x, 31, Z - 6, BEAM).fill(X + x, 30, Z + 6, X + x, 31, Z + 6, BEAM)
        k.fill(X + x, 33, Z + 7, X + x, 34, Z + 7, 'cherry_fence').fill(X + x, 33, Z - 6, X + x, 34, Z - 6, 'cherry_fence')
    for z in (-6, 7):
        k.fill(X - 5, 33, Z + z, X + 5, 34, Z + z, 'cherry_fence')
    x0, x1, z0, z1 = X - 9, X + 10, Z - 7, Z + 7
    k.fill(x0, 17, z0, x1, 17, z1, PLANK).ring(x0, 17, z0, x1, 17, z1, 'cherry_wood')
    for x in (x0 + 2, X, x1 - 2):
        k.fill(x, 16, z0 - 1, x, 16, z1 + 1, 'cherry_log[axis=z]')
    for x in (x0, x1):
        for z in (z0 + 1, z1 - 1):
            k.fill(x, 18, z, x, 28, z, 'iron_chain[axis=y]').set(x, 18, z, 'waxed_copper_block')
    k.rail([(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0)], 18, 'cherry_fence').rail([(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0)], 19, 'cherry_fence')
    # What it took up: barrels, sacks and the hut two of them rode in.
    hx, hz = X + 2, Z - 6
    k.fill(hx, 18, hz, hx + 7, 22, hz + 6, 'air').ring(hx, 18, hz, hx + 7, 21, hz + 6, {'cherry_planks': 3, 'white_terracotta': 3}).fill(hx, 22, hz - 1, hx + 8, 22, hz + 7, 'cherry_slab[type=bottom]')
    for x in (hx, hx + 7):
        for z in (hz, hz + 6):
            k.fill(x, 18, z, x, 21, z, BEAM)
    k.air(hx, 18, hz + 3, hx, 20, hz + 3).door(hx, 18, hz + 3, 'west', 'cherry_door', opened=True).set(hx + 3, 20, hz + 6, 'pink_stained_glass_pane').set(hx + 4, 20, hz + 6, 'pink_stained_glass_pane').set(hx + 7, 20, hz + 3, 'pink_stained_glass_pane')
    for z in (hz + 1, hz + 5):
        k.bed(hx + 5, 18, z, 'east', 'pink')
    k.set(hx + 6, 18, hz + 3, 'barrel[facing=up]').set(hx + 6, 19, hz + 3, 'white_candle[candles=2,lit=true]').set(hx + 3, 21, hz + 3, 'lantern[hanging=true]').chair(hx + 2, 18, hz + 5, 'north', 'cherry_stairs').set(hx + 1, 18, hz + 1, 'barrel[facing=up]')
    k.note(hx + 3, 18, hz + 1, 'Passengers', 'Two of us are riding up with this one to see what it looks like from there.\n\nWe will be down on the out.', facing='south')
    k.crates(X - 6, 18, Z + 4, 9, ('barrel[facing=up]', 'barrel[facing=east]', 'cherry_planks', 'cc:spongestone'), spread=2).crates(X + 5, 18, Z + 4, 7, ('barrel[facing=up]', 'white_wool', 'barrel[facing=south]'), spread=2)
    k.loot(X - 7, 18, Z - 5, 'south', kind='barrel').set(X - 6, 18, Z - 5, 'barrel[facing=up]').set(X - 7, 19, Z - 5, 'lantern')
    k.fill(X, 18, Z - 6, X, 34, Z - 6, BEAM).ladder(X, Z - 5, 18, 32, 'south')

    for x in (-5, 5):
        for z in range(-6, 8):
            if k.empty(X + x, 33, Z + z) and not lobe(x // 5, x, 33, z):
                k.set(X + x, 33, Z + z, 'cherry_fence').set(X + x, 34, Z + z, 'cherry_fence')
    for x, z in ((X - 1, Z - 5), (X + 1, Z - 5), (X, Z - 4)):
        k.fill(x, 21, z, x, 28, z, 'iron_bars').fill(x, 30, z, x, 31, z, 'iron_bars')
    # Steps from the deck into both lungs.
    for q, inner in ((-1, 4), (1, 6)):
        for x, y, z in air[q]:
            if y == 35:
                k.set(X + x, 35, Z + z, PLANK)
        for i in range(3):
            x = X + q * (inner - 3 + i)
            k.fill(x, 33, Z - 4, x, 32 + i, Z - 2, 'cherry_planks').fill(x, 33 + i, Z - 4, x, 33 + i, Z - 2, 'cherry_stairs[facing=%s]' % ('east' if q > 0 else 'west')).air(x, 34 + i, Z - 4, x, 37 + i, Z - 2)
        for x in range(inner, inner + 4):
            k.air(X + q * x, 36, Z - 4, X + q * x, 38, Z - 2).fill(X + q * x, 35, Z - 4, X + q * x, 35, Z - 2, PLANK)
        x = X + q * inner
        k.fill(x, 35, Z - 5, x, 39, Z - 5, 'cc:rib_bone').fill(x, 35, Z - 1, x, 39, Z - 1, 'cc:rib_bone').fill(x, 39, Z - 5, x, 39, Z - 1, 'cc:rib_bone')

    # In the west lung the pipe goes on and on into smaller ones, with a light at every end. A stair winds up round it and out at the top.
    cx, turn, per = X - 8, 0.625, 8
    winding(k, cx, Z, 1, 3, 36, 54, 'cherry_slab', per=per, turn=turn)
    k.fill(cx, 36, Z, cx, 53, Z, 'cc:bronchial_bark').set(cx, 54, Z, 'cc:bronchial_bark').set(cx, 55, Z, 'lantern')
    west = {(X + x, y, Z + z) for x, y, z in air[-1]}
    twigs = []
    for i, a in enumerate((0.55, 0.8, 0.3, 0.45, 0.68, 0.2, 0.36, 0.5, 0.78, 0.22, 0.62)):
        y = 36 + ((a - turn) % 1) * per + 4.7 + per * (i // 6)
        ux, uz = math.cos(a * TAU), math.sin(a * TAU)
        if y > 51:
            continue
        for d in range(1, 8):
            k.set(cx + ux * d / 2, y, Z + uz * d / 2, 'cc:bronchial_bark')
        for q in (-1, 1):
            b = a * TAU + q * 0.5
            end = None
            for d in range(1, 9):
                p = round(cx + ux * 3.4 + math.cos(b) * d / 2), round(y + d * 0.2 * q), round(Z + uz * 3.4 + math.sin(b) * d / 2)
                if p not in west:
                    break
                k.set(*p, 'cc:bronchial_bark')
                end = p
            if end:
                twigs.append(end)
    for x, y, z in twigs:
        for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            if (x + a, y + b, z + d) in west and math.hypot(x + a - cx, z + d - Z) > 3.5:
                k.soft(x + a, y + b, z + d, 'pink_stained_glass')
        k.set(x, y, z, 'pearlescent_froglight[axis=y]')
    # The nest round the windpipe. The two that rode up are not in it, but it is the last place they were.
    k.disc(X, 54, Z, 5.6, PLANK, inner=2.6).fill(cx + 1, 54, Z, X - 3, 54, Z + 2, PLANK).disc(X, 53, Z, 3.6, 'cherry_planks', inner=2.6)
    for x in range(-12, 7):
        for z in range(-7, 8):
            at = X + x, 54, Z + z
            edge = any(k.empty(at[0] + a, 54, at[2] + d) and k.empty(at[0] + a, 53, at[2] + d) for a, d in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if x > -8 and k.get(*at) in ('cherry_planks', 'stripped_cherry_wood') and edge and k.empty(at[0], 55, at[2]):
                k.fill(at[0], 55, at[2], at[0], 56, at[2], 'cherry_fence')
    k.disc(X, 59, Z, 2, 'waxed_cut_copper').fill(X, 60, Z, X, 62, Z, 'waxed_copper_block').wheel(X, 62, Z, 3, 'y', 'waxed_cut_copper', 'waxed_copper_block')
    k.loot(X + 4, 55, Z - 2, 'west').chair(X + 4, 55, Z, 'west', 'cherry_stairs').chair(X + 4, 55, Z + 1, 'west', 'cherry_stairs').set(X + 3, 55, Z + 3, 'potted_cherry_sapling').set(X + 3, 55, Z - 3, 'lantern')
    k.note(X + 2, 55, Z + 4, 'What It Looks Like', 'It looks like somebody asleep who is about to say something.\n\nWe are staying for that.', facing='north')

    # In the east lung they kept some of every breath in jars. Over it is the loft where holes were mended.
    east = {(X + x, y, Z + z) for x, y, z in air[1]}
    rim = sorted((x, z) for x, y, z in east if y == 37 and any((x + a, 37, z + d) not in east for a, d in ((1, 0), (-1, 0), (0, 1), (0, -1))))
    for i, (x, z) in enumerate(rim):
        if x < X + 11 and Z - 6 < z < Z + 1:
            continue
        jar = 'pearlescent_froglight[axis=y]' if (x * 5 + z * 3) % 7 == 0 else ('pink' if z < Z else 'white') + '_stained_glass'
        k.set(x, 36, z, 'cherry_planks').set(x, 37, z, jar).set(x, 38, z, 'cherry_planks').set(x, 39, z, jar if (x + z) % 5 else 'glass')
        if (x, 40, z) in east:
            k.set(x, 40, z, 'cherry_slab[type=bottom]')
    k.fill(X + 10, 36, Z - 1, X + 10, 36, Z + 1, 'cherry_slab[type=top]').set(X + 10, 37, Z, 'glass').set(X + 10, 37, Z - 1, 'white_candle[candles=3,lit=true]').chair(X + 11, 36, Z, 'west', 'cherry_stairs')
    k.note(X + 10, 36, Z + 2, 'Samples', 'Some of every breath since the first. In on the left, out on the right.', 'The jar on the table is for the next one. We have left the lid off.', facing='south')
    for x, y, z in east:
        if y == 44 and x > X + 9:
            k.set(x, 44, z, PLANK)
    for z in range(Z - 7, Z + 8):
        if (X + 10, 45, z) in east and z != Z - 3:
            k.set(X + 10, 45, z, 'cherry_fence')
    k.fill(X + 10, 36, Z - 4, X + 10, 44, Z - 4, BEAM).ladder(X + 10, Z - 3, 36, 44, 'south')
    for x, z in ((11, 1), (12, 1), (12, 2), (11, 2), (13, 1)):
        k.soft(X + x, 45, Z + z, 'pink_carpet')
    k.set(X + 12, 45, Z - 3, 'loom[facing=south]').set(X + 13, 45, Z - 2, 'pink_wool').set(X + 13, 46, Z - 2, 'white_wool').set(X + 12, 45, Z + 3, 'barrel[facing=up]').set(X + 12, 46, Z + 3, 'lantern')
    for x, y, z in shell({p for p in east} | {(X + x, y, Z + z) for x, y, z in cells((2, 30, -9, 18, 55, 9), lambda x, y, z: lobe(1, x, y, z))}):
        a, b = abs(z - Z - 1), abs(y - 44)
        if x > X + 12 and max(a, b) <= 3 and k.get(x, y, z) in ('pink_wool', 'white_wool', 'spongestone'):
            k.set(x, y, z, 'cc:rib_bone' if max(a, b) == 3 and (y + z) % 2 else 'pink_wool' if max(a, b) == 3 else 'white_terracotta')
    for x, y, z in ((X + 8, 0, Z + 2), (X + 7, 0, Z - 1)):
        top = max(b for a, b, d in east if (a, d) == (x, z))
        k.fill(x, top - 5, z, x, top, z, 'iron_chain[axis=y]').set(x, top - 6, z, 'lantern[hanging=true]')

    # The post to climb up by is a spine. Every joint is a turn of the stair.
    px, pz = 8, Z
    for y in range(0, 28):
        joint = y % 3
        for a in (-1, 0, 1):
            for d in (-1, 0, 1):
                if (not joint or not a or not d) and (y < 26 or not a or not d):
                    k.set(px + a, y, pz + d, 'cc:rib_bone' if joint else 'bone_block[axis=y]')
        if joint == 0 and y > 20:
            for a, d in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                k.set(px + a, y, pz + d, 'bone_block[axis=%s]' % ('x' if a else 'z')).set(px + a * 3 // 2, y - 1, pz + d * 3 // 2, 'cc:rib_bone')
    k.fill(px, 28, pz, px, 30, pz, 'cherry_fence').set(px, 31, pz, 'waxed_copper_block')
    for i in range(6):
        r = 1 if i < 4 else 0
        for a in range(-r, r + 1):
            for d in range(-r, r + 1):
                if i == 0 or max(abs(a), abs(d)) == r:
                    k.soft(px - 1 - i, 30 - i // 3 + a, pz + d, 'white_wool' if i % 2 else 'pink_wool')
    k.flight(px - 5, 1, pz + 2, 'east', 2, 2, 'cherry_stairs')
    corners = ((-1, 1), (1, 1), (1, -1), (-1, -1))
    for i in range(6):
        a, d = corners[i % 4]
        y = 2 + 3 * i
        k.fill(px + 2 * a, y, pz + 2 * d, px + 3 * a, y, pz + 3 * d, 'cherry_planks').set(px + 2 * a, y - 1, pz + 2 * d, 'cc:rib_bone')
        k.air(px + 2 * a, y + 1, pz + 2 * d, px + 3 * a, y + 3, pz + 3 * d)
    for i, (x, z, way) in enumerate(((-1, 2, 'east'), (2, 1, 'north'), (1, -2, 'west'), (-2, -1, 'south'), (-1, 2, 'east'))):
        k.flight(px + x, 3 + 3 * i, pz + z, way, 3, 2, 'cherry_stairs')
    # Two rails high on the outside, the wind here means it.
    for x in range(px - 3, px + 4):
        for z in range(pz - 3, pz + 4):
            if max(abs(x - px), abs(z - pz)) == 3:
                for y in range(2, 18):
                    name = k.get(x, y, z)
                    if name in ('cherry_planks', 'cherry_stairs') and not (y == 2 and x < px - 1 and z > pz) and k.get(x, y + 1, z) != 'cherry_stairs':
                        a, d = (x - px) // 3 if abs(x - px) == 3 else 0, (z - pz) // 3 if abs(z - pz) == 3 else 0
                        for u, v in ((a, 0), (0, d)):
                            if (u or v) and k.empty(x + u, y + 1, z + v):
                                k.set(x + u, y, z + v, 'cherry_planks').set(x + u, y + 1, z + v, 'cherry_fence').set(x + u, y + 2, z + v, 'cherry_fence')
    k.air(px + 4, 18, pz + 2, px + 4, 20, pz + 3).fill(px + 4, 17, pz + 2, x0, 17, pz + 3, PLANK).air(x0, 18, pz + 2, x0, 19, pz + 3)
    for z in (pz + 1, pz + 4):
        k.fill(px + 4, 17, z, x0 - 1, 17, z, 'cherry_wood').fill(px + 4, 18, z, x0 - 1, 19, z, 'cherry_fence')
    k.set(px + 4, 20, pz + 4, 'lantern').set(x0 - 1, 20, pz + 4, 'lantern')

    # The place it was meant to come down on, with nothing on it. The load is tied to all four corners.
    for x in range(16, 45):
        for z in range(8, 37):
            r = math.hypot(x - X - 0.5, z - Z)
            a = math.atan2(z - Z, x - X - 0.5) / TAU * 24
            if r < 11.6:
                k.set(x, 0, z, ('pink_concrete' if int(a + 24) % 2 else 'white_concrete') if r > 10.2 else 'cc:rib_bone' if min(abs(x - X), abs(z - Z)) < 1 and r > 3 else 'cc:spongestone')
    for x in (x0 + 2, x1 - 2):
        for z in (z0 - 1, z1 + 1):
            k.fill(x, 2, z, x, 15, z, 'iron_chain[axis=y]').set(x, 1, z, 'waxed_copper_block').set(x, 0, z, 'cc:rib_bone')
    # The winch, under its own roof. A plank is still through the spokes.
    wx = 46
    k.fill(x1, 16, Z, x1 + 3, 16, Z, 'cherry_log[axis=x]').set(x1 + 3, 15, Z, 'waxed_copper_block').fill(x1 + 3, 5, Z, x1 + 3, 14, Z, 'iron_chain[axis=y]')
    for z in range(Z - 3, Z + 4):
        r = 3.3 if abs(z - Z) == 3 else 2.4
        for a in range(-3, 4):
            for b in range(-3, 4):
                if math.hypot(a, b) <= r:
                    k.set(wx + a, 5 + b, z, 'stripped_cherry_log[axis=z]' if math.hypot(a, b) < 1 else 'waxed_cut_copper' if r > 3 else 'white_wool' if (a + z) % 3 else 'white_terracotta')
    k.fill(x1 + 3, 5, Z, wx - 3, 5, Z, 'iron_chain[axis=x]')
    for q in (-1, 1):
        k.set(wx, 5, Z + q * 4, 'cherry_log[axis=z]').fill(wx, 1, Z + q * 4, wx, 4, Z + q * 4, BEAM).fill(wx - 2, 1, Z + q * 4, wx + 2, 1, Z + q * 4, 'cherry_log[axis=x]').set(wx - 1, 2, Z + q * 4, 'cherry_wood').set(wx + 1, 2, Z + q * 4, 'cherry_wood')
        k.wheel(wx, 5, Z + q * 5, 2.6, 'z', 'stripped_cherry_wood', 'cherry_fence', hub='waxed_copper_block')
    k.fill(wx + 1, 3, Z + 5, wx + 1, 7, Z + 5, 'mangrove_planks')
    for x in (43, 54):
        for z in (Z - 7, Z + 7):
            k.fill(x, 1, z, x, 9, z, BEAM).set(x, 0, z, 'cc:rib_bone')
    k.fill(43, 9, Z - 7, 54, 9, Z - 7, 'cherry_log[axis=x]').fill(43, 9, Z + 7, 54, 9, Z + 7, 'cherry_log[axis=x]').fill(43, 9, Z - 6, 43, 9, Z + 6, 'cherry_log[axis=z]').fill(54, 9, Z - 6, 54, 9, Z + 6, 'cherry_log[axis=z]')
    k.hip(43, Z - 7, 54, Z + 7, 10, 'cherry_stairs')
    k.fill(43, 0, Z - 7, 54, 0, Z + 7, PLANK)
    k.table(51, 1, Z - 1, 2, 3, 'cherry', chairs='cherry_stairs').set(51, 2, Z, 'cake[bites=4]').set(52, 2, Z + 1, 'white_candle[candles=2,lit=true]').set(52, 2, Z - 1, 'flower_pot')
    k.stove(53, 1, Z - 5, 'west', pipe=4).set(53, 1, Z + 5, 'barrel[facing=up]').set(53, 1, Z + 4, 'barrel[facing=west]').set(53, 2, Z + 5, 'lantern').set(49, 8, Z, 'lantern[hanging=true]').set(49, 9, Z, 'cherry_log[axis=x]')
    k.fill(44, 9, Z, 53, 9, Z, 'cherry_log[axis=x]')
    k.note(49, 1, Z + 5, 'Lift Rota', 'Hoist on the in. Lower on the out. On the hold, hands off the rope.\nThe load is the last thing we hoisted. It is hanging at the height we let go of it.',
           'It does not swing. We looked into that and it does not swing.', facing='south')
    # The loads that were next. They have been next for a while.
    for i, x in enumerate((13, 21, 29, 37)):
        k.fill(x, 1, 38, x + 4, 1, 40, 'cherry_slab[type=bottom]')
        if i == 0:
            k.fill(x, 1, 38, x + 4, 1, 40, 'cherry_planks').crates(x, 2, 38, 12, ('barrel[facing=up]', 'barrel[facing=south]', 'cherry_planks'), spread=2).crates(x + 2, 2, 38, 8, ('barrel[facing=up]', 'cherry_planks'), spread=2)
        elif i == 1:
            k.fill(x, 1, 38, x + 4, 1, 40, 'cherry_planks').fill(x, 2, 39, x, 5, 39, BEAM).fill(x + 4, 2, 39, x + 4, 5, 39, BEAM).fill(x, 6, 39, x + 4, 6, 39, 'cherry_log[axis=x]').set(x + 2, 5, 39, 'bell[attachment=ceiling,facing=south]')
        elif i == 2:
            k.fill(x, 1, 38, x + 4, 1, 40, 'cherry_planks').fill(x, 2, 38, x + 4, 2, 40, {'pink_wool': 1, 'white_wool': 1}).fill(x + 1, 3, 38, x + 3, 3, 40, {'pink_wool': 1, 'white_wool': 1})
        else:
            k.fill(x, 1, 38, x + 4, 1, 40, 'cherry_planks').fill(x + 1, 2, 38, x + 3, 4, 40, 'cc:spongestone').set(x + 2, 3, 40, 'cc:bellowstone_ore').set(x + 1, 4, 39, 'cc:airlode_ore').set(x + 3, 2, 38, 'cc:airlode_ore')
        for z in (38, 40):
            top = next(y for y in range(8, 0, -1) if not k.empty(x + 2, y, z))
            k.set(x + 2, top + 1, z, 'iron_chain[axis=y]')
    # The first one they made. They gave it one count too many.
    for x in range(8, 37):
        for z in range(1, 13):
            u, v = (x - 23) / 11, (z - 7) / 4.6
            d = math.hypot(u, v) + 0.1 * math.sin(x * 1.1) * math.cos(z * 1.7)
            hole = math.hypot((x - 19) / 3.6, (z - 6) / 2.2) + 0.25 * math.sin(x * 2.1 + z)
            if d < 1 and hole > 1:
                fold = math.sin(x * 0.9 + 0.8 * math.sin(z * 0.8))
                cloth = 'white' if abs(z - 7 - 1.5 * math.sin(x * 0.5)) < 0.7 or abs(x - 27) < 1 and v < 0 else 'pink'
                k.set(x, 0, z, SOIL)
                k.set(x, 1, z, cloth + ('_wool' if fold > -0.1 and d < 0.85 else '_carpet'))
                if fold > 0.72 and d < 0.7:
                    k.set(x, 2, z, cloth + '_carpet')
            elif hole > 0.7 and d < 1:
                k.set(x, 0, z, SOIL).set(x, 1, z, 'pink_carpet')
    tube(k, (33, 2.6, 7), (38, 2.6, 7), 2, 'cc:pleura', band='cc:rib_bone', every=2)
    k.note(17, 1, 11, 'Number One', 'We filled this one for eleven counts to see what the eleventh would do.\n\nIt is ten now. It is always ten.', facing='south')
    k.path([(1, 25), (4, 25)], 3, {'cc:rib_bone': 3, 'bone_block[axis=y]': 1}).path([(14, 27), (19, 30)], 2, {'cc:rib_bone': 3, 'bone_block[axis=y]': 1})
    for x, z in ((3, 17), (15, 33), (41, 11), (47, 35)):
        k.lamp(x, 1, z, 4, post='cherry_fence', foot='cc:rib_bone')
    k.ground(SOIL, edge=5)
    for x in range(6, 40):
        for z in range(1, 16):
            if 1 < math.hypot((x - 23) / 11, (z - 7) / 4.6) < 1.7 and (x * 7 + z * 11) % 13 == 0 and k.get(x, 0, z) == 'spongestone' and k.empty(x, 1, z):
                k.set(x, 1, z, 'pink_carpet')
    return finish(k)


def held_floor(c):
    k = Potter(c.build('lung_held_floor', (93, 54, 105), 'the pause: a balloon as big as a hill, held in a cage of ribs. The camp built it round the breath the world would not let out. They put belts round it and a '
                       'cork in its throat and sat down inside to wait for the out'), grain=(16, 9))
    X, Z, P = 46, 40, 2.25
    NORTH, SOUTH, WIDE, TALL = 34, 38, 35, 37
    FIRST, PITCH, LAST = 4, 11, 5

    def size(x, y, z):
        """1 on the walls of the balloon, less inside."""
        return (abs((x - X) / WIDE) ** P + (abs(z - Z) / (SOUTH if z > Z else NORTH)) ** P + (max(0, y) / TALL) ** P) ** (1 / P)

    def phase(x, z):
        """Counts the ribs from the belly to the throat. A whole number is a rib, and they lean towards the throat on their way down."""
        return (z - 0.15 * abs(x - X) - FIRST) / PITCH

    def swell(q):
        """How far the skin stands out between two ribs."""
        return 0.095 * (1 if q < 1.5 or q > LAST + 0.5 else math.sin(math.pi * q) ** 2)

    def throat(x, y):
        return math.hypot(x - X, y - 5.5)
    level = lambda y: (y - 1) // 2 * 2 + 1.5 if y < 31 else y
    skin = set()
    for x in range(X - 41, X + 42):
        for z in range(0, 83):
            q = phase(x, z)
            n, bulge = round(q), swell(q)
            crease = min(abs(q - i) for i in range(2, LAST + 1)) * PITCH
            for y in range(1, 46):
                m = size(x, level(y), z)
                if m < 0.95 or m > 1.6 or throat(x, y) < 7 and z > 60:
                    continue
                if 0 <= n <= LAST and math.hypot((((abs(x - X) / 38) ** P + (level(y) / 40) ** P) ** (1 / P) - 1) * 38, (q - n) * PITCH) <= 1.9:
                    k.set(x, y, z, 'cc:rib_bone')
                elif 0.968 < m - bulge <= 1.012:
                    skin.add((x, y, z))
                    k.set(x, y, z, 'pink_stained_glass' if bulge > 0.062 and 1.5 < q < LAST + 0.5 and 5 < y < 29 else 'cc:pleura' if crease < 2.4 else 'pink_wool')
    # Veins over both ends, where nothing holds the skin.
    for x, y, z in skin:
        q = phase(x, z)
        if 1.4 < q < LAST + 0.6 or y > 27:
            continue
        a, r = math.atan2(y - 5, x - X), math.hypot(x - X, y - 5)
        for i in range(7):
            b = 0.12 + i * 0.483 + 0.16 * math.sin(r * 0.21 + i * 2.1)
            if abs(a - b) * r < 0.62 and 7 < r < 20 + i * 7 % 13 or r > 16 and abs(a - b - (r - 16) * 0.016 * (-1) ** i) * r < 0.62 and r < 25 + i * 5 % 9:
                k.set(x, y, z, 'nether_wart_block')
                break
    # The breastbone. Every rib has its joint on it, and people walk on it.
    for z in range(1, 63):
        w = 3.6 + 1.2 * math.cos(TAU * phase(X, z))
        for x in range(X - 5, X + 6):
            if abs(x - X) <= w:
                k.fill(x, 40 if abs(x - X) > 2 else 39, z, x, 43, z, 'cc:rib_bone')
    # The throat with its rings and the cork in it, wired down. Somebody has bored a way through.
    for z in range(66, 91):
        for x in range(X - 10, X + 11):
            for y in range(0, 16):
                r, ring = throat(x, y), z % 4 < 2
                if 6.9 <= r < (9 if ring else 8.2) and size(x, y, z) > 0.97:
                    k.set(x, y, z, 'cc:rib_bone' if ring else 'cc:pleura')
    cork = {'stripped_oak_wood': 5, 'oak_planks': 2, 'packed_mud': 1}
    for z in range(87, 101):
        wide = 7 if z < 91 else 8.1 if z in (91, 100) else 9
        for x in range(X - 9, X + 10):
            for y in range(0, 16):
                r = throat(x, y)
                if r <= wide and not (abs(x - X) < 2 and 0 < y < 5):
                    k.set(x, y, z, cork)
                elif z > 91 and 9 < r <= 10 and y > 0 and (z in (93, 98) or any(abs(math.atan2(y - 5.5, x - X) - w) * r < 0.7 for w in (0.35, 1.05, 2.09, 2.79))):
                    k.set(x, y, z, 'waxed_oxidized_cut_copper')
    for x in range(X - 9, X + 10):
        for y in range(5, 16):
            r = throat(x, y)
            if r <= 9 and any(abs((x - X) * math.sin(w) - (y - 5.5) * math.cos(w)) < 0.7 and (y > 5.5) for w in (0.35, 1.05, 2.09, 2.79)):
                k.set(x, y, 101, 'waxed_oxidized_cut_copper')
            if math.hypot(x - X, y - 8.5) < 2.8:
                k.set(x, y, 101, 'waxed_copper_block' if math.hypot(x - X, y - 8.5) < 1.6 else 'waxed_cut_copper')

    # One belt round all of it, let out to its last hole.
    def side(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    points, hull = sorted({(x, z) for x, y, z in k.b.grid if y == 17}), []
    for run in (points, points[::-1]):
        half = []
        for p in run:
            while len(half) > 1 and side(half[-2], half[-1], p) <= 0:
                half.pop()
            half.append(p)
        hull += half[:-1]
    edges, long = [], 0
    for a, b in zip(hull, hull[1:] + hull[:1]):
        n = math.dist(a, b)
        edges.append((a, ((b[0] - a[0]) / n, (b[1] - a[1]) / n), long))
        long += n

    def girth(x, z):
        """How far a spot lies outside the belt and where along it."""
        return max(((x - a[0]) * t[1] - (z - a[1]) * t[0], at + (x - a[0]) * t[0] + (z - a[1]) * t[1]) for a, t, at in edges)
    pin = girth(X + 26, Z + 40)[1]
    for x in range(0, 93):
        for z in range(0, 84):
            d, at = girth(x, z)
            u = (at - pin + long / 2) % long - long / 2
            # It dips a little between two ribs.
            q = phase(x, z)
            dip = 1.1 if abs(x - X) > 34 and 0.27 < q % 1 < 0.73 and -0.2 < q < LAST else 0
            if 0.4 < d + dip <= 1.5:
                k.fill(x, 17, z, x, 21, z, 'mangrove_planks').set(x, 16, z, 'stripped_mangrove_wood').set(x, 22, z, 'stripped_mangrove_wood')
                if 6 < abs(u) < 24 and u > 0 and u % 5 < 1:
                    k.fill(x, 19, z, x, 19, z, 'black_concrete')
            elif 1.5 < d <= 2.6:
                if abs(u) <= 5.5:
                    for y in range(14, 25):
                        if abs(u) > 4 or abs(y - 19) > 3.5:
                            k.set(x, y, z, 'waxed_copper_block')
                if -5.5 <= u <= 6:
                    k.set(x, 19, z, 'waxed_cut_copper')
                if -11 < u < -5.5:
                    k.fill(x, 17 + (u < -10), z, x, 21 - (u < -10), z, 'mangrove_planks')

    # Behind, where two belts were made into one, the ends are pinned with bone.
    for x in range(X - 4, X + 5):
        for z in range(0, 12):
            if 1.5 < girth(x, z)[0] <= 2.6:
                k.fill(x, 17, z, x, 21, z, 'mangrove_planks')
                if x in (X - 3, X, X + 3):
                    k.set(x, 18 if x == X else 20, z, 'bone_block[axis=z]').set(x, 20 if x == X else 18, z, 'bone_block[axis=z]')

    # The floor: one breath drawn on it like a clock, with room to stand still on every second.
    for x in range(X - 40, X + 41):
        for z in range(2, 91):
            r = math.hypot(x - X, z - Z)
            if r <= 30.4:
                k.set(x, 0, z, 'cc:rib_bone' if r < 2.4 or 4.6 < r < 6.6 else 'cc:pleura' if r <= 4.6 else strip(second(x - X, z - Z)))
            elif r <= 31.6:
                k.set(x, 0, z, 'bone_block[axis=y]')
            elif size(x, 0, z) - swell(phase(x, z)) <= 1.01 or z > 70 and abs(x - X) < 7:
                k.set(x, 0, z, 'cc:pleura' if z > 70 and abs(x - X) < 3 else 'cc:spongestone')
    # Light sits in the creases and in the throat.
    for q in range(2, LAST + 1):
        for w in (-1, 1):
            for y in (4, 12, 21):
                spot = next(((x, y, round(FIRST + PITCH * q + 0.15 * abs(x - X))) for x in range(X, X + 40 * w, w) if (x, y, round(FIRST + PITCH * q + 0.15 * abs(x - X))) in skin), None)
                if spot:
                    k.set(*spot, 'pearlescent_froglight[axis=y]')
    for a in (0.3, 0.41, 0.09, 0.2, 0.59, 0.7, 0.8, 0.91):
        for y in (5, 16):
            for d in range(200, 420):
                spot = round(X + math.cos(a * TAU) * d / 10), y, round(Z + math.sin(a * TAU) * d / 10)
                if spot in skin:
                    k.set(*spot, 'pearlescent_froglight[axis=y]')
                    break
    for z in (77, 81, 85):
        for w in (-1, 1):
            k.set(X + 7 * w, 5, z, 'pearlescent_froglight[axis=y]')
    for i in range(6):
        x, z = round(X + 13 * math.cos(i * TAU / 6)), round(Z + 13 * math.sin(i * TAU / 6))
        y = min(b for a, b, d in skin if (a, d) == (x, z) and b > 20)
        k.fill(x, y - 5, z, x, y - 1, z, 'iron_chain[axis=y]').set(x, y - 6, z, 'lantern[hanging=true]')
    # They sat round the wall and waited for the out with it. Some left their lamps on.
    for i in range(72):
        a = i / 72 * TAU
        x, z = round(X + 33 * math.cos(a)), round(Z + 33 * math.sin(a))
        way = max(DIRS, key=lambda w: DIRS[w][0] * math.cos(a) + DIRS[w][1] * math.sin(a))
        if abs(x - X) < 7 or not all((x + b, 1, z + d) not in skin and size(x + b, 1, z + d) < 1.03 for b in (-1, 0, 1) for d in (-1, 0, 1)):
            continue
        if i % 6 == 5:
            k.soft(x, 1, z, 'barrel[facing=up]').soft(x, 2, z, 'white_candle[candles=%d,lit=%s]' % (1 + i % 3, 'true' if i % 12 == 5 else 'false'))
        elif k.empty(x, 1, z):
            k.chair(x, 1, z, {'east': 'west', 'west': 'east', 'north': 'south', 'south': 'north'}[way], 'cherry_stairs')
    k.loot(X + 34, 1, 47, 'west').set(X + 34, 1, 48, 'barrel[facing=up]').set(X + 34, 2, 48, 'lantern')
    k.note(X - 6, 1, 74, 'Last Count', 'We made the room so the world would have somewhere to put the breath it was holding. It filled the room. It is still holding.', 'Do not run in here. It checks.', facing='east')

    # The other way in: the lacing at the belly end, with the lowest two eyes left open.
    def face(x, y):
        return next((z for z in range(0, 30) if (x, y, z) in skin), None)
    fronts = {(x, y): face(x, y) for x in range(X - 5, X + 6) for y in range(1, 31)}
    for y in range(1, 31):
        for x in (X - 1, X, X + 1):
            if y > 5 and x != X:
                continue
            for z in range(0, 14):
                if (x, y, z) in skin and z < fronts[x, y] + 4:
                    k.set(x, y, z, 'nether_wart_block' if y > 5 else 'air')
    for y in range(1, 6):
        for x in (X - 2, X + 2):
            k.set(x, y, fronts[x, y], 'cc:rib_bone').set(x, y, fronts[x, y] - 1, 'cc:rib_bone')
    k.fill(X - 2, 6, fronts[X, 6] - 1, X + 2, 6, fronts[X, 6] - 1, 'cc:rib_bone')
    for i in range(6):
        y = 7 + 4 * i
        if 14 < y < 23:
            continue
        for w in (-1, 1):
            k.set(X + 4 * w, y, fronts[X + 4 * w, y] - 1, 'waxed_copper_block')
            for d in range(-3, 4):
                b = y + (d * w + 3) // 2
                if (X + d, b) in fronts and fronts[X + d, b]:
                    k.soft(X + d, b, fronts[X + d, b] - 1, 'white_wool')
    # Lamps on long chains under the first arch, to find it by.
    for x in (-26, -16, 16, 26):
        z = round(FIRST + 0.15 * abs(x))
        y = min((b for a, b, d in k.b.grid if (a, d) == (X + x, z) and b > 22), default=0)
        n = 9 if abs(x) > 20 else 14
        k.fill(X + x, y - n, z, X + x, y - 1, z, 'iron_chain[axis=y]').set(X + x, y - n - 1, z, 'lantern[hanging=true]')

    # The way up: a stair beside the throat, over the cork and up a long flight to the breastbone.
    k.flight(34, 1, 83, 'south', 14, 2, 'cherry_stairs')
    for i in range(14):
        for x in (32, 35):
            k.set(x, 1 + i, 83 + i, 'stripped_cherry_log[axis=z]').fill(x, 2 + i, 83 + i, x, 3 + i, 83 + i, 'cherry_fence')
    k.air(33, 15, 97, X + 1, 18, 99).air(X - 1, 15, 91, X + 1, 18, 99).fill(33, 14, 97, X + 1, 14, 99, PLANK).fill(X - 1, 14, 91, X + 1, 14, 99, PLANK).fill(33, 13, 97, 36, 13, 97, 'stripped_cherry_log[axis=x]').fill(33, 13, 99, 38, 13, 99, 'stripped_cherry_log[axis=x]')
    for x in (32, 36):
        k.fill(x, 0, 99, x, 14, 99, BEAM)
    k.fill(32, 14, 97, 32, 14, 99, BEAM).fill(32, 15, 97, 32, 16, 99, 'cherry_fence').fill(32, 15, 100, X + 1, 16, 100, 'cherry_fence').fill(32, 14, 100, X + 1, 14, 100, 'stripped_cherry_log[axis=x]').fill(35, 15, 96, X - 2, 16, 96, 'cherry_fence')
    k.fill(35, 14, 96, X - 2, 14, 96, 'stripped_cherry_log[axis=x]').fill(X + 2, 14, 91, X + 2, 14, 100, 'stripped_cherry_log[axis=z]').fill(X + 2, 15, 91, X + 2, 16, 100, 'cherry_fence').fill(X - 2, 14, 91, X - 2, 14, 96, 'stripped_cherry_log[axis=z]').fill(X - 2, 15, 91, X - 2, 16, 95, 'cherry_fence')
    k.set(32, 17, 100, 'lantern').set(X + 2, 17, 100, 'lantern')
    k.flight(X - 1, 15, 90, 'north', 29, 3, 'cherry_stairs')
    for i in range(28):
        y, z = 15 + i, 90 - i
        for x in (X - 2, X + 2):
            k.set(x, y, z, 'stripped_cherry_log[axis=z]').fill(x, y + 1, z, x, y + 2, z, 'cherry_fence')
            if i % 6 == 3:
                b = y - 1
                while b > 6 and k.empty(x, b, z):
                    k.set(x, b, z, BEAM)
                    b -= 1
        if i % 6 == 3:
            k.fill(X - 1, y - 2, z, X + 1, y - 2, z, 'cherry_log[axis=x]').set(X + 2, y + 3, z, 'lantern')
    k.fill(X - 2, 43, 3, X + 2, 43, 62, PLANK)
    for w in (-3, 3):
        k.fill(X + w, 44, 2, X + w, 45, 62, 'cherry_fence')
        for i in range(LAST + 1):
            k.set(X + w, 46, FIRST + PITCH * i, 'lantern').fill(X + w, 44, FIRST + PITCH * i, X + w, 45, FIRST + PITCH * i, 'cc:rib_bone')
    k.fill(X - 2, 44, 2, X + 2, 45, 2, 'cherry_fence')
    # A window in the bone, to look down on it from above.
    k.fill(X - 1, 30, Z - 1, X + 1, 43, Z + 1, 'air').fill(X - 1, 43, Z - 1, X + 1, 43, Z + 1, 'glass').ring(X - 2, 43, Z - 2, X + 2, 43, Z + 2, 'waxed_copper_block')
    k.note(X + 2, 44, Z + 3, 'Through the Glass', 'From up here you can see how full it is. We had taken that for anger.', facing='west')
    k.loot(X, 44, 3, 'south').chair(X - 1, 44, 4, 'north', 'cherry_stairs').chair(X + 1, 44, 4, 'north', 'cherry_stairs').set(X - 2, 44, 3, 'barrel[facing=up]').set(X - 2, 45, 3, 'potted_cherry_sapling')

    # The listening post: an ear as big as a table on the shoulder and a pipe down to two chairs.
    ux, uz = -0.62, 0.785
    r = next(d / 10 for d in range(600, 200, -1) if (round(X + ux * d / 10), 9, round(Z + uz * d / 10)) in skin)
    o = (X + ux * r, 9, Z + uz * r)
    grow = lambda p: size(*p) - swell(phase(p[0], p[2]))
    n = [grow([o[j] + (j == i) for j in range(3)]) - grow([o[j] - (j == i) for j in range(3)]) for i in range(3)]
    long = math.sqrt(sum(v * v for v in n))
    n = [v / long for v in n]
    for x in range(int(o[0]) - 9, int(o[0]) + 10):
        for y in range(3, 16):
            for z in range(int(o[2]) - 9, int(o[2]) + 10):
                d = x - o[0], y - o[1], z - o[2]
                t = sum(a * b for a, b in zip(d, n))
                far = math.sqrt(max(0, sum(v * v for v in d) - t * t))
                if 0.3 < t <= 2 and far <= 5.4:
                    k.set(x, y, z, 'waxed_copper_block' if far > 4.3 else 'waxed_cut_copper')
                elif 2 < t <= 4 and far <= 2.2:
                    k.set(x, y, z, 'waxed_copper_block')

    def hose(a, b, c_, d):
        for i in range(61):
            t, q = i / 60, 1 - i / 60
            k.ball(*(q ** 3 * a[j] + 3 * q * q * t * b[j] + 3 * q * t * t * c_[j] + t ** 3 * d[j] for j in range(3)), 0.9, 'black_concrete')
    a = [o[i] + n[i] * 4 for i in range(3)]
    hose(a, [o[i] + n[i] * 13 for i in range(3)], (20, -3, 76), (18, 0.6, 86))
    hose((18, 0.6, 86), (17, 0.6, 90), (14, 0.2, 90), (14, 3, 93))
    hose((18, 0.6, 86), (19, 0.6, 90), (22, 0.2, 90), (22, 3, 93))
    k.fill(10, 0, 88, 26, 0, 99, PLANK)
    for x in (14, 22):
        k.set(x, 4, 93, 'waxed_copper_block').set(x, 4, 94, 'waxed_copper_block').chair(x, 1, 95, 'north', 'cherry_stairs')
    k.table(17, 1, 95, 3, 1, 'cherry').set(17, 2, 95, 'white_candle[candles=3,lit=true]').set(19, 2, 95, 'flower_pot').bed(11, 1, 97, 'west', 'pink').set(25, 1, 97, 'barrel[facing=up]').set(25, 1, 98, 'barrel[facing=up]').set(25, 2, 97, 'lantern')
    k.note(18, 1, 97, 'Listening Post', 'Put your ear to the end of it. There is no in and there is no out.\n\nThere is something though. We think it is listening too.', facing='south')
    # Its roof is the belt they had before this one. It was too short.
    for x in range(8, 29):
        y = round(8 - 2.4 * math.sin(math.pi * (x - 8) / 20))
        k.fill(x, y, 89, x, y, 97, 'mangrove_planks').set(x, y, 88, 'stripped_mangrove_wood').set(x, y, 98, 'stripped_mangrove_wood')
        if x % 5 == 1 and x < 20:
            k.fill(x, y, 93, x, y, 93, 'black_concrete')
    for x in (8, 28):
        for z in (88, 98):
            k.fill(x, 1, z, x, 9, z, BEAM).set(x, 0, z, 'cc:rib_bone')
        k.fill(x, 9, 88, x, 9, 98, 'cherry_log[axis=z]' if x == 8 else 'waxed_copper_block')
    k.fill(28, 9, 88, 28, 10, 88, 'waxed_copper_block').fill(28, 9, 98, 28, 10, 98, 'waxed_copper_block').fill(24, 8, 93, 28, 8, 93, 'waxed_cut_copper')

    # What they bored the cork with, lying where they let go of it.
    cx, cz = 58, 93
    for i in range(int(20 * 6)):
        t = i / 120
        r = 2.7 * min(1, 0.25 + t * 3)
        k.ball(cx + 20 * t, 3.4 + r * math.cos(t * TAU * 4), cz + r * math.sin(t * TAU * 4), 0.8, 'waxed_cut_copper' if t > 0.08 else 'waxed_copper_block')
    for x in range(cx + 20, cx + 27):
        for y in range(1, 7):
            for z in range(cz - 2, cz + 3):
                if math.hypot(y - 3.4, z - cz) < 1.3:
                    k.set(x, y, z, 'waxed_copper_block')
    for z in range(cz - 9, cz + 10):
        w = 1.8 + 0.5 * math.cos((z - cz) * 0.35)
        for x in range(cx + 25, cx + 31):
            for y in range(1, 7):
                if math.hypot(x - cx - 28, y - 3.2) < w:
                    k.set(x, y, z, 'cherry_wood' if abs(z - cz) > 7 else 'stripped_cherry_log[axis=z]')
    k.set(63, 1, 99, 'barrel[facing=up]')
    for i in range(26):
        x, z = 55 + (i * 7) % 15, 97 + (i * 5) % 7
        if k.empty(x, 1, z):
            k.set(x, 0, z, 'cc:spongestone').set(x, 1, z, 'stripped_oak_wood' if i % 5 == 0 else 'oak_slab[type=bottom]')
    bx, bz = next((x, z) for d in range(20, 60) for x, z in [(round(X + 22 + d * 0.3), round(Z + 22 + d))] if girth(x, z)[0] > 3)
    k.note(bx, 1, bz, 'The Belt', 'Let out one hole on the first day and one on the second. This is the last hole.\n\nIf it wants more room it will have to ask.', facing='south')
    k.path([(X, 101), (X, 104)], 4, {'cc:rib_bone': 3, 'bone_block[axis=y]': 1})
    k.lair((X, 1, Z), (X, 1, 80))
    k.ground(SOIL, edge=5)
    return finish(k)


def draw(c):
    tally_camp(c)
    bellows_works(c)
    the_lift(c)
    held_floor(c)
