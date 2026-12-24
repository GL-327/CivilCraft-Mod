"""The places of the Dry Sea (B3), a sea bed under a white sky with nothing over it any more.

The Patience stands on three heads of dead coral with every sail set for the shade. The lighthouse is on a rock with five jetties, one under
another, because the keeper kept building a new one after the water. The diving station is a helmet that came through too big and something
moved into it before they did. The Tideless lies down inside the bones of the whale before it. A bottle as long as a street holds the last of
the sea, with a boat in it and a village round its neck that lives off what it lets out.
"""

import math

from craft import BACK, DIRS, RIGHT
from joinery import umbrella
from places_hangingsea import cells, dinghy, shell
from places_kilnworld import Potter, capsule, finish, melt

TAU = math.tau
SALT = {'cc:brine_crust': 6, 'calcite': 1}
BED = {'cc:brine_crust': 5, 'cc:seabed_silt': 4, 'cc:bleached_reef': 1}
CORAL = {'dead_brain_coral_block': 4, 'dead_horn_coral_block': 3, 'dead_bubble_coral_block': 2, 'cc:bleached_reef': 2}
FANS = ['dead_brain_coral_fan[waterlogged=false]', 'dead_horn_coral_fan[waterlogged=false]', 'dead_fire_coral_fan[waterlogged=false]', 'dead_tube_coral[waterlogged=false]']
TAR = {'dark_oak_planks': 6, 'stripped_dark_oak_wood[axis=x]': 1, 'spruce_planks': 1}
DECK = {'spruce_planks': 6, 'stripped_spruce_wood[axis=x]': 1, 'oak_planks': 1}
SHEATH = {'waxed_weathered_cut_copper': 5, 'waxed_oxidized_cut_copper': 4, 'waxed_exposed_cut_copper': 1}
SAIL = {'terracotta': 5, 'orange_terracotta': 3, 'red_terracotta': 1}
SPAR = 'stripped_dark_oak_log'
POLE = 'stripped_spruce_log[axis=y]'
STORES = ('barrel[facing=up]', 'barrel[facing=east]', 'barrel[facing=south]', 'spruce_planks', 'dried_kelp_block')


class Sea(Potter):
    """A Potter with the things that lie about on a sea bed."""

    def head(self, cx, cz, r, h, top=99):
        """A head of dead coral from the ground up, lumped, with fans on it. It gives way to whatever stands there already."""
        for x in range(int(cx - r) - 2, int(cx + r) + 3):
            for z in range(int(cz - r) - 2, int(cz + r) + 3):
                a, d = math.atan2(z - cz, x - cx), math.hypot(x - cx, z - cz)
                for y in range(0, int(h) + 1):
                    v = y / h
                    rr = r * (0.72 + 0.34 * math.sin(v * 2.7 + 0.3)) * (1 + 0.13 * math.sin(a * 5 + y * 0.6 + cx) + 0.08 * math.sin(a * 9 - y))
                    if d < rr and y <= top:
                        self.soft(x, y, z, CORAL)
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                for y in range(int(h) + 1, 1, -1):
                    if self.empty(x, y, z) and (self.get(x, y - 1, z) or '').startswith('dead') and self.rng.random() < 0.22:
                        self.set(x, y, z, FANS)
        return self

    def litter(self, share=0.02, y=1):
        """Fans, kelp and a shell here and there on the open salt."""
        sx, _, sz = self.size
        return self.scatter(0, 0, sx - 1, sz - 1, y, FANS + ['dead_bush'], share, on=('brine_crust', 'seabed_silt', 'bleached_reef', 'calcite'))


def sail(k, mx, cz, top, foot, y1, y0, belly, out=1, holes=(), patch=None):
    """A square sail on a mast at mx, half as wide as top at the yard y1 and as foot at y0. It is full of a wind that blows to the east."""
    def lie(y, z):
        u = (y1 - y) / max(1, y1 - y0)
        half = top + (foot - top) * u
        s = (z - cz) / (half + 0.6)
        if abs(s) > 1 or not y0 <= y <= y1:
            return None
        return mx + out + belly * math.sin(math.pi * min(1, u * 0.92 + 0.06)) ** 0.8 * max(0, math.cos(s * math.pi / 2)) ** 0.6
    for y in range(y0, y1 + 1):
        for z in range(int(cz - max(top, foot)) - 1, int(cz + max(top, foot)) + 2):
            here = lie(y, z)
            if here is None or any(math.hypot(y - hy, z - hz) < hr + 0.4 * math.sin(y * 3 + z * 5) for hy, hz, hr in holes):
                continue
            near = [q for q in (lie(y + 1, z), lie(y - 1, z), lie(y, z - 1), lie(y, z + 1)) if q is not None]
            low, high = round(min([here] + [(here + q) / 2 for q in near])), round(here)
            block = patch(y, z) if patch and patch(y, z) else SAIL
            for x in range(low, high + 1):
                k.soft(x, y, z, block)
    return k


def jib(k, a, b, c, block=SAIL, z=0, bulge=0.0):
    """A three cornered sail in the plane of the keel. The corners are (x, y)."""
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    xs, ys = [p[0] for p in (a, b, c)], [p[1] for p in (a, b, c)]
    area = abs(side(a, b, c))
    for x in range(min(xs), max(xs) + 1):
        for y in range(min(ys), max(ys) + 1):
            s = [side(a, b, (x, y)), side(b, c, (x, y)), side(c, a, (x, y))]
            if all(v >= -0.01 for v in s) or all(v <= 0.01 for v in s):
                deep = min(abs(v) for v in s) / area * 3
                k.soft(x, y, z + round(bulge * deep), block)
    return k


def hammock(k, x, y, z, axis='z', colour='white', full=True):
    """A hammock three long between two posts, sagging, with a blanket in it."""
    a, b = {'x': ('west', 'east'), 'z': ('north', 'south')}[axis]
    at = (lambda i: (x + i, z)) if axis == 'x' else (lambda i: (x, z + i))
    for i, block in ((0, '%s_wool_stairs[facing=%s,half=top]' % (colour, a)), (1, '%s_wool_slab[type=bottom]' % colour), (2, '%s_wool_stairs[facing=%s,half=top]' % (colour, b))):
        xx, zz = at(i)
        k.set(xx, y, zz, block)
    return k


def anchor(k, x, y, z, iron):
    """An anchor eleven long, lying on one arm with its ring to the west."""
    k.fill(x, y, z, x + 10, y, z, iron).fill(x + 1, y, z - 3, x + 1, y, z + 3, SPAR + '[axis=z]').set(x + 1, y, z, iron)
    for s in (-1, 1):
        for i, (dx, dz) in enumerate(((10, 1), (10, 2), (9, 3), (8, 4), (7, 5))):
            k.set(x + dx, y, z + dz * s, iron)
        k.set(x + 6, y, z + 5 * s, iron).set(x + 7, y, z + 4 * s, iron).set(x + 8, y, z + 5 * s, iron).set(x + 7, y, z + 6 * s, iron)
    return k.set(x - 1, y, z - 1, iron).set(x - 1, y, z + 1, iron).set(x - 2, y, z, iron)


# the Patience

def wreck(c):
    k = Sea(c.build('drysea_wreck', (66, 55, 44), 'the Patience, a Division ship that anchored in forty fathoms one evening and woke on the floor of a dry sea, still upright. She stands on three heads of coral. '
                    'The crew set every sail for the shade, opened one side of her for the planks and kept the watches, because somebody should see it come back'))
    Z, stern, bow, deck = 20, 7, 53, 17
    long = bow - stern

    def keel(x):
        t = (x - stern) / long
        return 6 + 10 * max(0, (t - 0.72) / 0.28) ** 2.1

    def half(x, y):
        """How far the skin is from the middle line, or None past the ends."""
        t, low = (x - stern) / long, keel(x)
        if t < 0 or t > 1.02 or y < low - 0.4:
            return None
        beam = 6 + 2.4 * math.sin(math.pi / 2 * min(1, t / 0.36)) if t < 0.58 else 8.4 * max(0, 1 - ((t - 0.58) / 0.45) ** 2.4) ** 0.62
        v = (y + 0.6 - low) / (deck + 0.5 - low)
        full = 1.15 + 1.5 * math.sin(math.pi * min(1, max(0, t * 1.12))) ** 0.8
        if v < 1:
            beam *= (1 - (1 - max(0, v)) ** full) ** (1 / full)
        elif t < 0.6:
            beam -= 0.13 * (y - deck)
        return beam

    def top(x):
        """The last course of the side: the rail, higher over the cabins."""
        return 26 if x < 14 else 22 if x < 22 else 21 if x > 43 else 18
    body = {(x, y, z) for x in range(stern - 1, bow + 3) for y in range(5, top(x) + 1) for z in range(Z - 9, Z + 10) if half(x, y) is not None and abs(z - Z) <= half(x, y) + 0.3}

    def skin(x, y, z):
        if y < 12:
            return SHEATH
        if y == 12:
            return {'cc:brine_crust': 2, 'dark_oak_planks': 1}
        return {15: {'blue_terracotta': 3, 'blue_concrete': 2}}.get(y, TAR)
    # The side they opened: planks off between the frames, on the way somebody comes from.
    def opened(x, y, z):
        return z > Z + 1 and 18 <= x <= 33 and 9 <= y <= 16 and x % 4 != 1 and y != 12 and not (y == 16 and (x * 7) % 5 < 2) and not (x in (18, 33) and y in (9, 10, 15))
    for x, y, z in sorted(body):
        out = any(q not in body for q in ((x - 1, y, z), (x + 1, y, z), (x, y, z - 1), (x, y, z + 1), (x, y - 1, z)))
        if out and opened(x, y, z):
            continue
        k.set(x, y, z, ('stripped_dark_oak_log[axis=y]' if x % 4 == 1 and z > Z and 18 <= x <= 33 and y not in (12,) else skin(x, y, z)) if out else 'air')

    def level(y, x0, x1, block):
        for x in range(x0, x1 + 1):
            for z in range(Z - 9, Z + 10):
                if (x, y, z) in body:
                    k.soft(x, y, z, block)
    level(8, stern, 46, {'spruce_planks': 3, 'dark_oak_planks': 2})
    level(12, stern, 50, DECK)
    level(deck, stern - 1, bow, DECK)
    # The keel, the stem and the rudder.
    for x in range(stern, bow + 2):
        k.set(x, round(keel(x)) - 1, Z, SPAR + '[axis=x]')
        for y in range(round(keel(x)) - 1, round(keel(min(bow + 1, x + 1)))):
            k.set(x, y, Z, SPAR + '[axis=y]')
    k.fill(bow + 1, 15, Z, bow + 1, 20, Z, SPAR + '[axis=y]').fill(stern - 1, 6, Z, stern - 1, 17, Z, TAR).fill(stern - 2, 6, Z, stern - 2, 14, Z, TAR).fill(stern - 3, 6, Z, stern - 3, 10, Z, TAR)
    k.set(stern - 1, 9, Z, 'waxed_copper_block').set(stern - 1, 13, Z, 'waxed_copper_block')
    # Two rubbing strakes and a rail.
    for x in range(stern - 1, bow + 2):
        for s in (-1, 1):
            out = 'south' if s < 0 else 'north'
            for y, block in ((13, 'dark_oak_slab[type=top]'), (deck, 'dark_oak_stairs[facing=%s,half=top]' % out)):
                z = max([zz * s for xx, yy, zz in ((x, y, q) for q in range(Z - 9, Z + 10)) if (xx, yy, zz) in body] or [None], key=lambda v: -999 if v is None else v)
                if z is not None and not (s > 0 and y == 13 and 18 <= x <= 33):
                    k.soft(x, y, z * s + s, block)
            if 21 < x < 44:
                z = [q for q in range(Z - 9, Z + 10) if (x, 18, q) in body]
                k.set(x, 19, (min(z) if s < 0 else max(z)), 'dark_oak_slab[type=bottom]' if x % 5 else 'dark_oak_fence')
    wreck_castles(k, Z, stern, bow, deck, body)
    wreck_rig(k, Z, deck)
    wreck_below(k, Z, body)
    wreck_deck(k, Z, deck)
    wreck_ground(k, Z, body)
    return finish(k)


def wreck_castles(k, Z, stern, bow, deck, body):
    """The great cabin and the poop at the stern, the galley at the bow."""
    def across(x, y):
        x = max(stern, min(bow, x))
        z = [q for q in range(Z - 9, Z + 10) if (x, y, q) in body]
        return min(z), max(z)

    def level(y, x0, x1):
        for x in range(x0, x1 + 1):
            a, b = across(x, y)
            k.fill(x, y, a, x, y, b, DECK)
    level(22, stern - 1, 21)
    level(26, stern - 1, 13)
    level(21, 44, bow)
    for x, y0, y1 in ((21, 18, 21), (13, 23, 25), (44, 18, 20)):
        a, b = across(x, y0)
        k.fill(x, y0, a, x, y1, b, {'spruce_planks': 4, 'oak_planks': 1})
        for z in range(a, b + 1, 4):
            k.fill(x, y0, z, x, y1, z, SPAR + '[axis=y]')
    # Rails with a post every four.
    for x0, x1, y in ((stern - 1, 13, 27), (14, 21, 23), (44, bow, 22)):
        for x in range(x0, x1 + 1):
            a, b = across(x, y - 1)
            for z in (a, b):
                k.set(x, y, z, 'dark_oak_planks' if x % 4 == 1 else 'dark_oak_fence').set(x, y + 1, z, 'dark_oak_slab[type=bottom]')
    a, b = across(21, 22)
    k.fill(21, 23, a, 21, 23, b, 'dark_oak_fence').fill(13, 27, across(13, 26)[0], 13, 27, across(13, 26)[1], 'dark_oak_fence').fill(44, 22, across(44, 21)[0], 44, 22, across(44, 21)[1], 'dark_oak_fence')
    a, b = across(stern, 26)
    k.fill(stern - 1, 27, a, stern - 1, 27, b, 'dark_oak_planks').fill(stern - 1, 28, a, stern - 1, 28, b, 'dark_oak_slab[type=bottom]')
    # The stern: pilasters, two rows of lights, a walk outside the captain's window and an arched rail with a lantern on each end.
    brass = 'waxed_exposed_cut_copper'
    for z in range(Z - 6, Z + 7):
        d = abs(z - Z)
        for y in range(13, 27):
            if (stern, y, z) in body:
                k.set(stern - 1, y, z, 'blue_concrete' if y == 15 else SPAR + '[axis=y]' if d % 3 == 0 and y > 17 else 'dark_oak_planks')
                if d < 6 and y not in (17, 22, 26):
                    k.set(stern, y, z, 'air')
        if d % 3:
            k.fill(stern - 1, 19, z, stern - 1, 20, z, 'glass_pane').fill(stern - 1, 23, z, stern - 1, 24, z, 'glass_pane')
        k.set(stern - 2, 18, z, brass + '_stairs[facing=east,half=top]').set(stern - 2, 21, z, 'dark_oak_stairs[facing=east,half=top]').set(stern - 2, 22, z, 'dark_oak_planks').set(stern - 3, 22, z, brass + '_slab[type=top]').set(stern - 3, 23, z, 'dark_oak_fence')
        k.set(stern - 2, 25, z, brass + '_stairs[facing=east,half=top]').set(stern - 2, 26, z, brass + '_slab[type=bottom]')
        crown = 27 + (d < 5) + (d < 3)
        k.fill(stern - 1, 27, z, stern - 1, crown, z, 'dark_oak_planks').set(stern - 1, crown + 1, z, brass + '_slab[type=bottom]')
    for s in (-1, 1):
        k.set(stern - 2, 23, Z + 6 * s, 'dark_oak_fence').set(stern - 1, 14, Z + 3 * s, 'glass_pane').set(stern - 2, 14, Z + 3 * s, 'dark_oak_trapdoor[facing=west,half=top,open=true]')
        k.set(stern - 1, 28, Z + 5 * s, 'dark_oak_planks').set(stern - 1, 29, Z + 5 * s, 'dark_oak_fence').set(stern - 1, 30, Z + 5 * s, 'waxed_copper_bulb[lit=true,powered=false]').set(stern - 1, 31, Z + 5 * s, brass + '_slab[type=bottom]')
    k.set(stern - 1, 28, Z, 'waxed_exposed_chiseled_copper').door(stern - 1, 23, Z, 'west', 'dark_oak_door', opened=True)
    # Doors, and the stairs that go up on both sides of them.
    for z in (Z - 1, Z + 1):
        k.door(21, 18, z, 'east', 'dark_oak_door', opened=z < Z)
    k.door(13, 23, Z, 'east', 'dark_oak_door').air(44, 18, Z - 1, 44, 19, Z + 1).set(44, 20, Z, SPAR + '[axis=z]')
    for z in (Z - 6, Z + 5):
        k.flight(26, 18, z + 1, 'west', 5, 2, 'spruce_stairs').air(21, 23, z, 21, 25, z + 1)
    for z in (Z + 4,):
        k.flight(17, 23, z + 1, 'west', 4, 2, 'spruce_stairs').air(13, 27, z, 13, 29, z + 1)
    for z in (Z - 5, Z + 4):
        k.flight(40, 18, z, 'east', 4, 2, 'spruce_stairs').air(44, 22, z, 44, 24, z + 1)
    # The figurehead. Patience has her hands folded.
    for y, dx in ((17, 3), (18, 3), (19, 4)):
        k.set(bow + dx, y, Z, 'smooth_quartz').set(bow + dx - 1, y, Z, 'quartz_block')
    k.set(bow + 5, 19, Z, 'quartz_stairs[facing=west,half=bottom]').set(bow + 4, 20, Z, 'smooth_quartz').set(bow + 4, 21, Z, 'chiseled_quartz_block').set(bow + 3, 20, Z, 'smooth_quartz').set(bow + 3, 21, Z, 'terracotta').set(bow + 3, 16, Z, 'quartz_stairs[facing=west,half=top]')
    k.set(bow + 4, 22, Z, 'waxed_cut_copper_slab[type=bottom]').set(bow + 2, 16, Z, 'waxed_cut_copper').set(bow + 2, 17, Z, 'waxed_cut_copper').set(bow + 4, 18, Z, 'light_blue_terracotta').set(bow + 4, 17, Z, 'light_blue_terracotta')


def wreck_rig(k, Z, deck):
    """Three masts with everything set, a pennant and a nest for the watch."""
    main, fore, mizzen = 31, 47, 16
    for x, foot, thick, h in ((main, 9, 33, 52), (fore, 13, 32, 47), (mizzen, 9, 30, 43)):
        k.fill(x, foot, Z, x, h, Z, POLE)
        for dx, dz in DIRS.values():
            for y in range(deck + 1, thick):
                if x != mizzen:
                    k.soft(x + dx, y, Z + dz, 'dark_oak_planks' if y % 6 == 0 else POLE)
        k.set(x, h + 1, Z, 'waxed_copper_block').set(x, h + 2, Z, 'lightning_rod')
    k.fill(mizzen, 9, Z, mizzen, 21, Z, POLE)

    def yard(x, y, reach):
        for z in range(Z - reach, Z + reach + 1):
            k.set(x + 1, y, z, SPAR + '[axis=z]')
        for z in (Z - reach - 1, Z + reach + 1):
            k.set(x + 1, y, z, 'dark_oak_fence')
    yard(main, 34, 13)
    yard(main, 46, 9)
    yard(fore, 32, 11)
    yard(fore, 42, 7)
    blue = lambda y, z: 'light_blue_terracotta' if 25 <= y <= 27 and 25 <= z <= 28 else None  # noqa: E731
    sail(k, main + 1, Z, 12, 13, 33, 23, 3.4, holes=((23, Z + 13, 2.6), (24.5, Z + 9, 1.2)), patch=blue)
    sail(k, main + 1, Z, 8, 11.5, 45, 36, 2.8)
    sail(k, fore + 1, Z, 10, 11, 31, 24, 2.6, patch=lambda y, z: 'brown_terracotta' if 27 <= y <= 29 and 12 <= z <= 14 else None)
    sail(k, fore + 1, Z, 6, 9.5, 41, 34, 2.4, holes=((37, Z - 7, 1.3),))
    # The mizzen has its sail fore and aft, on a gaff and a boom that stands out over the stern.
    k.line((mizzen, 30, Z), (3, 30, Z), SPAR + '[axis=x]').line((mizzen, 39, Z), (6, 43, Z), SPAR + '[axis=x]')
    for x in range(4, mizzen):
        for y in range(31, 39 + round((mizzen - x) * 0.4)):
            if x > 4 + (y - 31) * 0.18:
                k.soft(x, y, Z + round(1.4 * math.sin(math.pi * (mizzen - x) / 13) * math.sin(math.pi * min(1, (y - 30) / 10))), 'blue_terracotta' if (x - 9) ** 2 + (y - 36) ** 2 < 5 else SAIL)
    # The bowsprit and two jibs, with the stays that hold them.
    for i in range(13):
        k.set(51 + i, 21 + round(i * 0.42), Z, SPAR + '[axis=x]')
    jib(k, (61, 27), (49, 41), (50, 27), z=Z, bulge=1.6)
    jib(k, (64, 28), (55, 38), (60, 29), z=Z)
    # Shrouds to climb by the look of it. The way up is the ladder.
    for x, y1 in ((main, 32), (fore, 30)):
        for s in (-1, 1):
            for dx in (-2, 0, 2):
                foot = Z + s * (8 if x == main else 7)
                k.line((x + dx, 20 if x == main else 23, foot), (x + dx * 0.3, y1, Z + s * 2), 'oak_fence')
    k.fill(main - 1, 33, Z, main - 1, 35, Z, POLE).ladder(main - 2, Z, deck + 1, 36, 'west')
    # The nest.
    k.disc(main, 36, Z, 3.2, 'spruce_planks').disc(main, 35, Z, 2, 'dark_oak_slab[type=top]').disc(main, 37, Z, 3.2, 'dark_oak_fence', inner=3.2).set(main - 2, 36, Z, 'ladder[facing=west]').set(main - 2, 35, Z, 'ladder[facing=west]')
    k.fill(main, 36, Z, main, 40, Z, POLE).set(main - 3, 37, Z, 'dark_oak_fence').set(main + 1, 37, Z + 2, 'lantern').chair(main + 1, 37, Z - 1, 'north', 'spruce_stairs').set(main, 37, Z - 2, 'spruce_slab[type=bottom]')
    k.loot(main - 1, 37, Z + 2, 'north', kind='barrel').note(main - 1, 37, Z - 2, 'Watch List', 'First watch. Nothing.\n\nMiddle watch. Nothing.\n\nMorning watch. Nothing. Lovely light.', 'What to do if it comes back:\n\n1. Ring the bell.\n2. Shut the side.',
                                                             'We have not worked out how to shut the side.', facing='south')
    # The wind is still from the west. You can see it in the flag and nowhere else.
    for i in range(12):
        y = 50 + round(1.3 * math.sin(i * 0.8))
        for j in range(3 if i < 5 else 2 if i < 9 else 1):
            k.set(main + 1 + i, y + j, Z + round(math.sin(i * 0.6)), 'blue_wool')
    return k


def wreck_below(k, Z, body):
    """Two decks under the main one: the mess, the hammocks and the cable, and under them the hold."""
    # Beams and lamps.
    for x in range(10, 47, 6):
        for z in range(Z - 7, Z + 8):
            if (x, 16, z) in body and (x, 16, z - 1) in body and (x, 16, z + 1) in body and k.empty(x, 16, z):
                k.set(x, 16, z, SPAR + '[axis=z]')
        if x not in (34, 40):
            k.set(x, 15, Z + (3 if x == 16 else 0), 'lantern[hanging=true]')
    # Down from the deck and down again.
    k.air(37, 17, Z - 1, 41, 17, Z + 1).flight(41, 13, Z + 1, 'west', 5, 3, 'spruce_stairs').air(34, 18, Z - 1, 36, 20, Z + 1)
    for z in (Z - 2, Z + 2):
        k.fill(36, 18, z, 42, 18, z, 'dark_oak_fence')
    k.fill(42, 18, Z - 2, 42, 18, Z + 2, 'dark_oak_fence').set(42, 19, Z - 2, 'lantern').set(42, 19, Z + 2, 'lantern')
    k.air(25, 12, Z - 4, 29, 12, Z - 3).flight(26, 9, Z - 4, 'east', 4, 2, 'spruce_stairs').fill(25, 13, Z - 2, 29, 13, Z - 2, 'dark_oak_fence').fill(25, 13, Z - 4, 25, 13, Z - 2, 'dark_oak_fence')
    k.fill(18, 12, Z + 8, 33, 12, Z + 9, 'dark_oak_slab[type=top]')
    # The mess: laid for eight at the evening they anchored.
    k.table(20, 13, Z + 2, 6, 2, 'spruce')
    for x in range(20, 26):
        k.chair(x, 13, Z + 1, 'south', 'spruce_stairs').chair(x, 13, Z + 4, 'north', 'spruce_stairs')
        k.set(x, 14, Z + 2, ('white_candle[candles=2,lit=true]', 'heavy_weighted_pressure_plate', 'flower_pot')[x % 3]).set(x, 14, Z + 3, ('heavy_weighted_pressure_plate', 'cake[bites=3]', 'heavy_weighted_pressure_plate')[x % 3])
    k.air(24, 13, Z + 4, 24, 13, Z + 4).chair(25, 13, Z + 6, 'west', 'spruce_stairs')
    k.fill(18, 13, Z + 7, 18, 14, Z + 7, 'barrel[facing=north]').set(33, 13, Z + 6, 'barrel[facing=up]').set(33, 14, Z + 6, 'potted_dead_bush')
    # The galley on the other side, bricked in, with its pipe up through the deck.
    k.fill(18, 12, Z - 7, 23, 12, Z - 3, 'bricks').hearth(20, 13, Z - 7, 'south', 'bricks', 'brick_slab[type=bottom]', 3, 3).fill(22, 13, Z - 6, 23, 13, Z - 6, 'smooth_stone').set(23, 14, Z - 6, 'cauldron').set(18, 13, Z - 6, 'smoker[facing=south,lit=true]').set(18, 13, Z - 5, 'crafting_table')
    k.fill(20, 16, Z - 7, 20, 20, Z - 7, 'bricks').set(20, 21, Z - 7, 'campfire[lit=true,signal_fire=false]')
    for x in (30, 32):
        k.set(x, 13, Z - 6, 'barrel[facing=up]').set(x, 14, Z - 6, ('dried_kelp_block', 'barrel[facing=south]')[x % 4 // 2])
    # Hammocks forward, in two heights. One is still swinging full.
    for i, x in enumerate((36, 38, 40, 42)):
        for s in (-1, 1):
            zz = Z + s * 5 - 1
            for z in (zz - 1, zz + 3):
                if (x, 14, z) in body and k.empty(x, 14, z):
                    k.fill(x, 13, z, x, 16, z, 'stripped_spruce_log[axis=y]')
            hammock(k, x, 14, zz, 'z', ('white', 'light_gray', 'blue', 'white')[(i + (s > 0)) % 4])
            if i % 2 == 0:
                k.set(x, 13, zz + 1, 'barrel[facing=up]')
    # The cable tier in the bow: the windlass and what is left of the chain.
    for y, r in ((13, 2.4), (14, 1.6)):
        k.disc(48, y, Z, r, 'polished_blackstone_wall')
    k.set(46, 13, Z, 'dark_oak_fence').set(46, 14, Z, 'lantern')
    # Aft on this deck: the sick bay. One patient, sun.
    k.fill(17, 13, Z - 7, 17, 15, Z + 6, {'spruce_planks': 3, 'oak_planks': 1}).air(17, 13, Z - 1, 17, 15, Z).fill(17, 13, Z + 7, 17, 16, Z + 7, SPAR + '[axis=y]')
    for z in (Z - 5, Z + 3):
        k.bed(14, 13, z, 'west', 'white').set(13, 13, z + 1, 'spruce_slab[type=top]').set(13, 14, z + 1, 'white_candle[candles=2,lit=true]')
    k.set(9, 13, Z - 3, 'brewing_stand').fill(9, 13, Z - 2, 9, 13, Z + 2, 'spruce_slab[type=top]').set(9, 14, Z - 1, 'potted_dead_bush').set(9, 14, Z + 1, 'decorated_pot').set(10, 13, Z + 4, 'water_cauldron[level=1]')
    k.note(15, 13, Z + 1, 'Sick Bay', 'One case. Went ashore on the first morning without a hat.', 'Second case. Went ashore to fetch the first case\'s hat.', 'Both asked for the window to be shut on account of the smell of fish. The window is shut. It is the sea bed.', facing='east')
    # The hold: ballast, casks in rows, the pump that has had nothing to do.
    for x in range(12, 45):
        for z in range(Z - 6, Z + 7):
            if (x, 9, z) in body and k.empty(x, 9, z) and k.get(x, 8, z):
                d = abs(z - Z)
                if x < 24 and d > 2 and x % 4 != 1:
                    k.set(x, 9, z, 'barrel[facing=east]').set(x, 10, z, 'barrel[facing=east]' if d > 3 and x % 4 != 0 else 'air')
                elif x > 34 and d > 1 and (x * 3 + z) % 7 > 1:
                    k.set(x, 9, z, {'gravel': 2, 'cobblestone': 2, 'cc:seabed_silt': 1})
    k.crates(26, 9, Z + 2, 12, STORES, 5).set(30, 11, Z, 'lantern[hanging=true]').set(20, 11, Z, 'lantern[hanging=true]').set(38, 11, Z, 'lantern[hanging=true]')
    k.fill(33, 9, Z - 1, 33, 10, Z - 1, 'waxed_copper_block').set(33, 11, Z - 1, 'waxed_copper_grate').set(33, 9, Z - 2, 'water_cauldron[level=1]').set(34, 10, Z - 1, 'lever[face=wall,facing=east,powered=false]')
    k.note(32, 9, Z - 3, 'Carpenter\'s Report', 'Sounded the well at eight. Nought inches.\n\nSounded it at noon. Nought.', 'In eleven years she has never made less than nine inches a day. Captain asked me what I did.', 'I told him I had not done anything. He has put me in for a medal.', facing='south')
    k.loot(12, 9, Z, 'east').set(13, 9, Z + 1, 'air').set(13, 9, Z - 1, 'air')
    return k


def wreck_deck(k, Z, deck):
    """What stands on the open decks and in the cabins."""
    # The wheel and the compass on the quarterdeck, the bell at the break of it.
    k.set(18, 23, Z, 'dark_oak_fence').set(18, 24, Z, SPAR + '[axis=x]').set(19, 23, Z, 'dark_oak_stairs[facing=west]').set(18, 25, Z, 'spruce_trapdoor[facing=east,half=bottom,open=true]').set(18, 24, Z - 1, 'spruce_trapdoor[facing=east,half=bottom,open=true]').set(18, 24, Z + 1, 'spruce_trapdoor[facing=east,half=bottom,open=true]')
    k.set(20, 23, Z + 2, 'waxed_copper_block').set(20, 24, Z + 2, 'lodestone').set(20, 23, Z - 2, 'dark_oak_planks').set(20, 24, Z - 2, 'bell[attachment=floor,facing=east]')
    # The capstan and a hatch with its cover off.
    k.set(25, 18, Z, SPAR + '[axis=y]').set(25, 19, Z, 'dark_oak_planks').set(25, 20, Z, 'waxed_cut_copper_slab[type=bottom]')
    for dx, dz in DIRS.values():
        k.set(25 + dx, 19, Z + dz, 'dark_oak_fence').set(25 + dx * 2, 19, Z + dz * 2, 'dark_oak_fence')
    # Shirts out to dry. They dried the first day.
    k.fill(23, 21, Z - 3, 28, 21, Z - 3, 'iron_chain[axis=x]').set(22, 21, Z - 3, 'dark_oak_fence').fill(22, 18, Z - 3, 22, 20, Z - 3, 'dark_oak_fence').fill(29, 18, Z - 3, 29, 21, Z - 3, 'dark_oak_fence')
    for x, colour in ((23, 'white'), (25, 'blue'), (26, 'white'), (28, 'light_gray')):
        k.set(x, 20, Z - 3, colour + '_wool')
    for x, z in ((24, Z + 4), (24, Z + 6), (36, Z + 5)):
        k.chair(x, 18, z, 'south', 'spruce_stairs')
    k.set(25, 18, Z + 5, 'barrel[facing=up]').set(25, 19, Z + 5, 'light_weighted_pressure_plate').crates(33, 18, Z - 6, 6, STORES, 2)
    # The gate in the rail and the davits over the side, with their boat let down to where the water was.
    for x in (26, 34):
        k.fill(x, 18, Z - 8, x, 22, Z - 8, SPAR + '[axis=y]').fill(x, 22, Z - 12, x, 22, Z - 9, SPAR + '[axis=z]').fill(x, 5, Z - 12, x, 21, Z - 12, 'iron_chain[axis=y]')
    dinghy(k, 30, 4, Z - 12, 'x', 5, 'spruce_planks', rim='white_concrete')
    k.fill(29, 4, Z - 12, 31, 4, Z - 12, 'air').set(28, 3, Z - 11, 'barrel[facing=up]')
    # The great cabin: the chart, the stern bench, two chests.
    k.rug(9, Z - 3, 17, Z + 3, 18, 'blue', 'light_blue').table(11, 18, Z - 1, 4, 3, 'dark_oak')
    for (x, z), thing in (((11, Z - 1), 'white_candle[candles=3,lit=true]'), ((12, Z), 'white_carpet'), ((13, Z), 'white_carpet'), ((12, Z + 1), 'white_carpet'), ((14, Z + 1), 'decorated_pot'), ((13, Z - 1), 'light_blue_carpet'), ((11, Z + 1), 'flower_pot')):
        k.set(x, 19, z, thing)
    k.air(15, 18, Z, 15, 18, Z).chair(15, 18, Z, 'west', 'dark_oak_stairs').bench(8, 18, Z - 4, 'east', 9, 'dark_oak_stairs').chandelier(14, 21, Z, 0, 1, arm='dark_oak_fence')
    k.shelves(10, 18, Z - 6, 'south', 1, 3).fill(18, 18, Z - 6, 20, 18, Z - 6, 'dark_oak_slab[type=top]').set(19, 19, Z - 6, 'lantern').set(20, 18, Z + 5, 'jukebox').set(18, 18, Z + 5, 'dark_oak_stairs[facing=south]')
    k.loot(12, 18, Z + 5, 'north').loot(12, 18, Z - 5, 'south')
    k.note(17, 18, Z - 2, 'Log of the Patience', 'Anchored at dusk. Forty fathoms. Calm.', 'Morning. The anchor is lying on the ground beside us.\n\nSo are we.', 'Third day. Mate walked to where the sea should be. Two days out and back. He says it goes on down.',
           'Fifth day. Set every sail she has. The mate asked where we were bound. I said into the shade.', 'We are keeping watches. Somebody should see it come back.', facing='east')
    # Over it the captain's cot, with a chair turned to the window.
    k.bed(9, 23, Z - 3, 'north', 'blue').set(8, 23, Z - 4, 'dark_oak_slab[type=top]').set(8, 24, Z - 4, 'white_candle[candles=1,lit=true]').chair(9, 23, Z + 2, 'west', 'dark_oak_stairs').set(9, 23, Z + 4, 'dark_oak_planks').set(9, 24, Z + 4, 'potted_dead_bush').rug(9, Z - 1, 11, Z + 1, 23, 'blue')
    k.set(11, 25, Z, 'lantern[hanging=true]').fill(12, 23, Z - 5, 12, 24, Z - 5, 'dark_oak_planks')
    # The fo'c'sle: tools, nets and the hole the cable goes out of.
    k.crates(46, 18, Z - 4, 7, STORES, 2).set(46, 18, Z + 3, 'smithing_table').set(47, 18, Z + 4, 'grindstone[face=floor,facing=east]').set(49, 20, Z + 2, 'lantern[hanging=true]').set(49, 18, Z - 2, 'loom[facing=south]').set(50, 18, Z + 2, 'spruce_trapdoor[facing=west,half=bottom,open=false]')
    for y in range(18, 21):
        k.set(47, y, Z, POLE)
    return k


def wreck_ground(k, Z, body):
    """The coral that caught her, the shores, the way up, the anchor and the camp in her shade."""
    k.head(15, Z, 5.4, 7.5)
    k.head(29, Z - 1, 7.2, 8.5)
    k.head(42, Z + 1, 5.6, 9.5)
    k.head(48, Z - 11, 2.6, 6)
    k.head(9, Z + 13, 2.8, 5)
    for x, z in ((20, 1), (36, 1), (20, -1), (36, -1), (46, 1), (46, -1)):
        y = 10 if x < 46 else 13
        reach = max([abs(q[2] - Z) for q in body if q[0] == x and q[1] == y])
        k.line((x, y - 0.2, Z + z * (reach + 1)), (x, 1, Z + z * (reach + 8)), 'stripped_spruce_log[axis=y]').set(x, 1, Z + z * (reach + 8), 'spruce_planks').set(x + 1, 1, Z + z * (reach + 8), 'spruce_slab[type=bottom]')
    # The brow: a stair up along her side to the hole, on trestles, with a landing.
    z0 = Z + 11
    for i in range(12):
        x = 45 - i
        k.fill(x, i + 1, z0, x, i + 1, z0 + 2, 'spruce_stairs[facing=west]')
        if i:
            k.fill(x, i, z0, x, i, z0 + 2, 'spruce_stairs[facing=east,half=top]')
        for z in (z0 - 1, z0 + 3):
            k.set(x, i + 1, z, 'dark_oak_planks').set(x, i + 2, z, 'dark_oak_fence')
        if i in (3, 6, 9):
            for z in (z0 - 1, z0 + 3):
                k.fill(x, 1, z, x, i, z, 'stripped_spruce_log[axis=y]')
            k.line((x, 1, z0), (x, i - 1, z0 + 2), 'spruce_fence')
    k.fill(29, 12, z0 - 2, 33, 12, z0 + 3, DECK).fill(29, 12, z0 - 3, 32, 12, z0 - 3, DECK)
    for x in range(29, 34):
        k.set(x, 13, z0 + 3, 'dark_oak_fence')
    for z in range(z0 - 1, z0 + 4):
        k.set(28, 13, z, 'dark_oak_fence').set(28, 12, z, 'dark_oak_planks')
    k.fill(33, 13, z0 - 1, 33, 13, z0 - 1, 'dark_oak_fence').set(28, 14, z0 + 3, 'lantern').set(33, 13, z0 + 3, 'dark_oak_fence').set(33, 14, z0 + 3, 'lantern')
    for x, z in ((29, z0 + 3), (33, z0 + 3), (28, z0 - 1), (33, z0 - 2)):
        k.fill(x, 1, z, x, 11, z, 'stripped_spruce_log[axis=y]')
    k.line((29, 2, z0 + 3), (33, 10, z0 + 3), 'spruce_fence')
    # The chain straight down from her bow and the anchor on the salt.
    k.fill(53, 14, Z + 3, 53, 14, Z + 3, 'waxed_weathered_copper').fill(54, 2, Z + 3, 54, 13, Z + 3, 'iron_chain[axis=y]').set(54, 14, Z + 3, 'polished_blackstone_wall')
    iron = {'waxed_exposed_copper': 2, 'polished_blackstone': 4, 'terracotta': 1}
    anchor(k, 53, 1, Z + 8, iron)
    k.line((54, 1, Z + 3), (51, 1, Z + 7), 'iron_chain[axis=z]')
    # The camp: an awning of a spare sail, a fire, chairs that face where it went.
    for x, z in ((10, 34), (22, 34), (10, 40), (22, 40)):
        k.fill(x, 1, z, x, 5 if z < 36 else 4, z, 'stripped_spruce_log[axis=y]')
    for x in range(9, 24):
        for z in range(33, 42):
            sag = round(0.9 * math.sin(math.pi * (x - 9) / 14))
            k.soft(x, (6 if z < 37 else 5) - sag, z, 'blue_terracotta' if x in (14, 15) else SAIL)
    k.set(25, 1, 38, 'campfire[lit=true]')
    for x, z, way in ((25, 40, 'north'), (27, 38, 'west'), (25, 36, 'south')):
        k.chair(x, 1, z, way, 'spruce_stairs')
    k.table(12, 1, 36, 4, 2, 'spruce').set(12, 2, 36, 'lantern').set(14, 2, 37, 'heavy_weighted_pressure_plate').set(15, 2, 36, 'flower_pot').bed(19, 1, 36, 'south', 'white').bed(21, 1, 36, 'south', 'blue').crates(10, 1, 38, 7, STORES, 2)
    k.set(17, 1, 36, 'spruce_stairs[facing=west]').set(13, 1, 38, 'spruce_stairs[facing=north]')
    k.note(27, 1, 41, 'Shore Leave', 'Shore leave is granted to all hands until six.', 'Hands are reminded that all of it is shore.', facing='south')
    for x, z in ((46, z0 - 1), (46, z0 + 3)):
        k.fill(x, 1, z, x, 2, z, 'dark_oak_fence').set(x, 3, z, 'lantern')

    def reach(x, z):
        return max(((x - 31) / 35) ** 2 + ((z - 21) / 24) ** 2, 0) ** 0.5
    k.path([(47, z0 + 1), (56, z0 + 3), (65, z0 + 6)], 3, {'cc:seabed_silt': 3, 'gravel': 1}).path([(47, z0 + 1), (34, 38), (24, 38)], 2, {'cc:seabed_silt': 3, 'gravel': 1}).path([(24, 38), (12, 31), (3, 26)], 2, {'cc:seabed_silt': 3, 'gravel': 1})
    k.ground(BED, reach=reach, edge=4)
    k.litter(0.03)
    return k


# the light on the shelf

def hung(k, x, y, z, way, wood, rim='white_concrete', rope=3):
    """A rowing boat that hangs by its bow, its open side to way. The bow is at y, the rope goes up from it."""
    dx, dz = DIRS[way]
    sx, sz = DIRS[RIGHT[way]]
    for i, w in enumerate((0, 1, 1, 2, 2, 2, 2, 2)):
        for b in range(-w, w + 1):
            side = abs(b) == w
            for d in range(3):
                if d == 0 and not (side and w == 2) or d and (side or i == 7):
                    k.set(x + dx * d + sx * b, y - i, z + dz * d + sz * b, rim if d == 2 else wood)
        if i in (3, 5):
            for b in (-1, 0, 1):
                k.set(x + dx + sx * b, y - i, z + dz + sz * b, 'spruce_planks')
    return k.fill(x + dx, y + 1, z + dz, x + dx, y + rope, z + dz, 'iron_chain[axis=y]').set(x + dx, y, z + dz, 'iron_chain[axis=y]')


def lighthouse(c):
    k = Sea(c.build('drysea_lighthouse', (62, 64, 62), 'the lighthouse at the old shore, on a rock that stood in the sea. When the sea went down the keeper built a new jetty lower down, and when that one was done he built the next. '
                    'There are five, the last out of his doors and the kitchen table, and each has its boat still tied to it. The light is lit every evening'))
    cx, cz, rx, rz, top = 30, 30, 13, 10.5, 24
    levels = (22, 17, 12, 7, 3)

    def smooth(y):
        marks = ((0, 1.2), (3, 1.06), (7, 0.9), (12, 0.98), (18, 1.0), (22, 1.07), (24, 1.02), (99, 1.0))
        for (a, p), (b, q) in zip(marks, marks[1:]):
            if a <= y < b:
                return p + (q - p) * (y - a) / (b - a)

    def rough(a, y):
        return smooth(y) + 0.05 * math.sin(a * 3 + y * 0.35) + 0.045 * math.sin(a * 7 - y * 0.5) + 0.025 * math.sin(a * 13 + y)

    def place(x, z):
        return math.atan2((z - cz) / rz, (x - cx) / rx), math.hypot((x - cx) / rx, (z - cz) / rz)
    coats = ((21, {'stone': 3, 'andesite': 3, 'tuff': 2}), (16, {'andesite': 3, 'stone': 2, 'cc:seabed_silt': 2}), (11, {'cc:seabed_silt': 4, 'andesite': 2, 'dead_brain_coral_block': 1}),
             (6, {'cc:seabed_silt': 3, 'dead_horn_coral_block': 2, 'cc:bleached_reef': 2, 'dead_bubble_coral_block': 1}), (-1, {'cc:bleached_reef': 4, 'dead_horn_coral_block': 2, 'dead_brain_coral_block': 2, 'cc:brine_crust': 2}))
    for x in range(62):
        for z in range(62):
            a, n = place(x, z)
            for y in range(top + 1):
                if n < rough(a, y):
                    line = y in (21, 16, 11, 6) or y + 1 in (21, 16, 11, 6) and k.rng.random() < 0.4
                    k.set(x, y, z, SALT if line else {'coarse_dirt': 3, 'gravel': 1, 'andesite': 1} if y == top else next(b for low, b in coats if y > low))
    light_path(k, place, rough, smooth, rx)
    light_piers(k, levels)
    light_tower(k, 23, 30, top)
    light_house(k, top)
    light_cave(k, top)
    # The gauge. It was made for a sea.
    for y in range(1, 27):
        k.fill(38, y, 43, 39, y, 43, 'red_concrete' if y // 2 % 2 else 'white_concrete')
        if y % 5 == 2:
            k.set(40, y, 43, 'black_concrete').set(37, y, 43, 'black_concrete')
        if y in (20, 12, 5):
            k.line((38, y, 42), (37, y, 39), 'dark_oak_log[axis=z]')
    k.set(38, 27, 43, 'dark_oak_slab[type=bottom]').set(39, 27, 43, 'dark_oak_slab[type=bottom]')
    # What lies about at the foot.
    k.rubble(17, 22, 3, {'cc:seabed_silt': 2, 'andesite': 1}).rubble(44, 24, 2.6, {'andesite': 2, 'cc:bleached_reef': 1}).rock(9, 0, 15, 3, CORAL).rock(50, 0, 17, 2.4, CORAL)
    k.head(12, 47, 3, 5).head(47, 50, 2.4, 4)
    k.path([(61, 40), (56, 38)], 3, {'cc:seabed_silt': 3, 'gravel': 1}).path([(50, 42), (40, 48), (24, 48), (17, 41)], 2, {'cc:seabed_silt': 3, 'gravel': 1})
    k.ground(BED, reach=lambda x, z: math.hypot((x - 30.5) / 31, (z - 30.5) / 31) * (0.93 + 0.06 * math.sin(math.atan2(z - 30, x - 30) * 5)), edge=4)
    k.litter(0.025)
    return finish(k)


def light_path(k, place, rough, smooth, rx):
    """The boards along the rock, once round and a bit, from the last jetty up to the first and over the edge of the top."""
    marks = ((-0.05, 3), (0.05, 3), (0.255, 7), (0.33, 7), (0.505, 12), (0.58, 12), (0.755, 17), (0.83, 17), (1.0, 22), (1.08, 22), (1.17, 24), (1.23, 24))
    start = math.radians(18)

    def height(s):
        for (a, p), (b, q) in zip(marks, marks[1:]):
            if a <= s < b:
                return p + (q - p) * (s - a) / (b - a)
    kerbs = []
    for x in range(62):
        for z in range(62):
            a, n = place(x, z)
            if n < 0.5:
                continue
            far = math.hypot(x - 30, z - 30)
            for turn in (-1, 0, 1):
                s = (start - a) / TAU % 1.0 + turn
                h = height(s)
                if h is None:
                    continue
                t = round(h * 2) / 2
                y = math.ceil(t)
                out = far * (1 - smooth(min(24, h)) / n)
                if not (-0.4 <= out <= 3.4 or -3 < out < -0.4 and n >= rough(a, y)):
                    continue
                k.air(x, y + 1, z, x, y + 3, z)
                if out > 2.4:
                    k.set(x, y, z, 'spruce_planks')
                    kerbs.append((x, y + 1, z))
                else:
                    k.set(x, y, z, 'spruce_slab[type=%s]' % ('top' if t == y else 'bottom') if t != y or 0.05 < s % 0.25 < 0.2 else 'spruce_planks')
                    if out < 0.2 and k.empty(x, y - 1, z):
                        k.set(x, y - 1, z, 'stripped_spruce_wood[axis=x]')
    for x, y, z in kerbs:
        if k.empty(x, y, z) and k.rng.random() < 0.9:
            k.set(x, y, z, 'spruce_fence')
    # Brackets from the rock to the outer edge.
    for i in range(24):
        s = i / 20
        h = height(s)
        a = start - s * TAU
        m = smooth(min(24, h))
        for j in range(13):
            t = j / 12
            q = 0.95 + 0.32 * t
            for low in range(3):
                if t <= 1 - low * 0.36:
                    k.soft(30 + 13 * m * q * math.cos(a), math.floor(h) - 1 - low, 30 + 10.5 * m * q * math.sin(a), 'dark_oak_planks')
    return k


def light_piers(k, levels):
    """Five jetties, each a little worse made than the one before, on piles that went down to the bottom."""
    def pier(out, x0, z0, n, w, y, deck, beam, pile, every=4, rail=None, brace=6):
        """From the root at x0, z0 outwards. Returns a function that turns (along, across) into x, z."""
        def at(i, j):
            dx, dz = DIRS[out]
            return (x0 + dx * i + (j if dx == 0 else 0), z0 + dz * i + (j if dz == 0 else 0))
        axis = 'x' if out in ('east', 'west') else 'z'
        for i in range(-3, n):
            for j in range(w):
                x, z = at(i, j)
                k.air(x, y + 1, z, x, y + 3, z).set(x, y, z, deck(i, j))
            if i >= 0:
                for j in (0, w - 1):
                    x, z = at(i, j)
                    k.soft(x, y - 1, z, beam + '[axis=%s]' % axis)
                    if rail and rail(i, j) and i > 0:
                        k.set(x, y + 1, z, rail(i, j))
        for i in range(3, n, every):
            for yy in range(3, y - 3, brace):
                (xa, za), (xb, zb) = at(i, 0), at(i, w - 1)
                k.line((xa, yy, za), (xb, yy + w - 1, zb), 'spruce_fence').line((xb, yy, zb), (xa, yy + w - 1, za), 'spruce_fence')
                if i + every < n:
                    for j in (0, w - 1):
                        (xa, za), (xb, zb) = at(i, j), at(i + every, j)
                        for q in range(every + 1):
                            k.soft(xa + (xb - xa) * q / every, yy + q, za + (zb - za) * q / every, 'spruce_fence')
        for i in range(3, n, every):
            for j in (0, w - 1):
                x, z = at(i, j)
                for yy in range(1, y + 2):
                    k.set(x, yy, z, 'cc:brine_crust' if yy in (21, 16, 11, 6) and yy < y - 1 else pile)
        return at
    rng = k.rng
    # One. Eleven weeks, with a rail, lamps and landing steps.
    at = pier('east', 44, 25, 16, 5, levels[0], lambda i, j: DECK, 'dark_oak_log', 'stripped_dark_oak_log[axis=y]', rail=lambda i, j: 'dark_oak_fence' if not (j == 4 and 10 <= i <= 12) else None)
    for i in (3, 7, 11, 15):
        for j in (0, 4):
            x, z = at(i, j)
            k.set(x, 24, z, 'lantern' if i % 8 == 7 else 'dark_oak_slab[type=bottom]')
    k.fill(59, 22, 25, 59, 23, 29, 'dark_oak_planks').fill(59, 24, 26, 59, 24, 28, 'dark_oak_slab[type=bottom]')
    for i in range(4):
        k.set(54 + (i > 9), 21 - i, 30 + i, 'spruce_stairs[facing=north]').set(55, 21 - i, 30 + i, 'spruce_stairs[facing=north]').set(54, 20 - i, 30 + i, 'spruce_stairs[facing=south,half=top]').set(55, 20 - i, 30 + i, 'spruce_stairs[facing=south,half=top]')
    k.fill(48, 23, 26, 48, 28, 26, 'stripped_dark_oak_log[axis=y]').line((48, 28, 26), (48, 29, 20), 'stripped_dark_oak_log[axis=z]').line((48, 24, 25), (48, 28, 22), 'dark_oak_fence').fill(48, 26, 20, 48, 28, 20, 'iron_chain[axis=y]').set(48, 25, 20, 'barrel[facing=up]')
    k.crates(50, 23, 26, 4, STORES, 2).bench(52, 23, 26, 'south', 3)
    hung(k, 57, 17, 24, 'north', 'dark_oak_planks', 'white_concrete', 4)
    k.note(58, 23, 28, 'To Whoever Moors Here', 'Mooring is two coins a night.', 'Mooring is free until the water comes back.', facing='west')
    # Two. Nine weeks. A rail on one side.
    at = pier('south', 28, 44, 14, 4, levels[1], lambda i, j: DECK, 'spruce_log', 'stripped_spruce_log[axis=y]', rail=lambda i, j: 'spruce_fence' if j == 0 else None)
    k.set(31, 19, 55, 'spruce_fence').set(31, 20, 55, 'lantern').crates(29, 18, 53, 4, STORES, 2).set(31, 18, 48, 'barrel[facing=up]')
    hung(k, 32, 13, 56, 'east', 'spruce_planks', 'light_blue_concrete', 3)
    # Three. The boards are what was left over.
    at = pier('west', 15, 28, 12, 4, levels[2], lambda i, j: {'spruce_planks': 3, 'oak_planks': 2, 'birch_planks': 1}, 'stripped_spruce_log', 'stripped_oak_log[axis=y]', every=4)
    k.set(8, 14, 28, 'oak_fence').set(8, 15, 28, 'lantern').set(5, 13, 30, 'barrel[facing=up]').set(9, 13, 31, 'barrel[facing=west]')
    hung(k, 3, 8, 30, 'west', 'oak_planks', 'red_terracotta', 3)
    # Four. Driftwood, with gaps.
    at = pier('north', 28, 16, 11, 3, levels[3], lambda i, j: 'air' if (i, j) in ((5, 0), (8, 2), (9, 2)) else {'stripped_birch_log[axis=x]': 3, 'stripped_oak_log[axis=x]': 2, 'pale_oak_planks': 1}, 'stripped_birch_log', 'stripped_birch_log[axis=y]', brace=9)
    k.set(30, 9, 9, 'lantern').set(28, 8, 7, 'barrel[facing=up]')
    dinghy(k, 25, 3, 8, 'z', 4, 'birch_planks', rim='yellow_terracotta')
    k.line((28, 8, 8), (26, 4, 6), 'iron_chain[axis=y]')
    # Five. The doors, the shutters, the bed and the kitchen table.
    y = levels[4]
    for i, x in enumerate(range(45, 57)):
        for j, z in enumerate(range(36, 39)):
            kind = i // 3
            if kind == 0:
                k.set(x, y, z, 'dark_oak_trapdoor[facing=east,half=top,open=false]' if (i + j) % 2 else 'spruce_trapdoor[facing=west,half=top,open=false]')
            elif kind == 1:
                k.set(x, y, z, 'oak_slab[type=top]')
            elif kind == 2:
                k.set(x, y, z, {0: 'spruce_planks', 1: 'spruce_trapdoor[facing=north,half=top,open=false]', 2: 'bookshelf'}[j])
            else:
                k.set(x, y, z, 'oak_planks' if j != 1 else 'dark_oak_trapdoor[facing=south,half=top,open=false]')
            k.air(x, y + 1, z, x, y + 3, z)
    k.fill(41, y, 36, 44, y, 38, 'oak_planks').air(41, y + 1, 36, 44, y + 3, 38)
    for x, z in ((46, 36), (46, 38), (50, 36), (50, 38), (54, 36), (54, 38)):
        k.fill(x, 1, z, x, y - 1, z, ('oak_fence', 'barrel[facing=up]', 'spruce_fence')[(x // 4) % 3])
    for x in range(45, 57):
        k.soft(x, y - 1, 37, 'stripped_oak_log[axis=x]')
    k.fill(55, 1, 37, 55, 1, 37, 'stripped_oak_log[axis=y]').set(56, 4, 36, 'oak_fence').set(56, 5, 36, 'lantern')
    k.flight(59, 1, 36, 'west', 3, 3, 'oak_stairs', under='spruce_planks')
    k.note(55, 4, 36, 'Jetties', 'First jetty. Eleven weeks. I finished it on the Tuesday. The water had gone down on the Monday.', 'Second jetty. Nine weeks. Three fathoms short.\n\nThird jetty. Three fathoms short.',
           'Fourth jetty. I have stopped measuring. It is always three.', 'Fifth jetty. The doors, the shutters and the kitchen table. It came out level with the bottom of the sea, so nobody can call this one short.', facing='west')
    dinghy(k, 52, 3, 43, 'x', 4, 'spruce_planks', rim='white_concrete')
    k.line((52, 3, 39), (52, 3, 41), 'iron_chain[axis=z]')
    return k


def light_tower(k, cx, cz, top):
    """The light: white with one red band that winds up it. The stair goes round the wall and the weight of the clock hangs down the middle."""
    white, red = {'white_concrete': 4, 'calcite': 2, 'smooth_quartz': 1}, {'red_terracotta': 3, 'red_concrete': 2, 'terracotta': 1}
    room = top + 20
    lamp = top + 26

    def radius(y):
        return 6.0 - (y - top) * 0.06 + (0.8 if y < top + 4 else 0)
    for y in range(top + 1, lamp + 1):
        r = radius(y)
        for x in range(cx - 8, cx + 9):
            for z in range(cz - 8, cz + 9):
                d = math.hypot(x - cx, z - cz)
                if d <= r - 0.85:
                    k.set(x, y, z, 'air')
                elif d <= r + 0.2:
                    a = math.atan2(z - cz, x - cx) / TAU
                    k.set(x, y, z, {'stone_bricks': 4, 'andesite': 2, 'cracked_stone_bricks': 1} if y < top + 4 else red if (a + y / 11) % 1 < 0.42 else white)
    k.disc(cx, top + 4, cz, 7, 'stone_brick_slab[type=bottom]', inner=7)
    k.disc(cx, top, cz, 5.4, {'polished_andesite': 3, 'andesite': 1}).disc(cx, room, cz, radius(room) - 0.9, DECK)
    # The stair, and what it is wound round.
    r1 = 5.0
    for x in range(cx - 6, cx + 7):
        for z in range(cz - 6, cz + 7):
            d = math.hypot(x - cx, z - cz)
            a = (math.atan2(z - cz, x - cx) / TAU - 0.06) % 1.0
            n = 0
            while (a + n) * 8 < 20:
                half = int((a + n) * 16)
                y = top + 1 + half // 2
                r1 = radius(y) - 0.85 if y >= top + 4 else 5.4
                if y <= room and r1 - 2.3 < d <= r1:
                    k.air(x, y + 1, z, x, min(y + 3, lamp - 1), z).set(x, y, z, 'dark_oak_slab[type=%s]' % ('top' if half % 2 else 'bottom'))
                n += 1
    k.fill(cx, top + 9, cz, cx, lamp - 1, cz, 'iron_chain[axis=y]').fill(cx, top + 6, cz, cx, top + 8, cz, 'waxed_copper_block').set(cx, top + 5, cz, 'waxed_cut_copper_slab[type=top]')
    for a in range(8):
        k.soft(cx + math.cos(a * TAU / 8) * 2.4, room + 1, cz + math.sin(a * TAU / 8) * 2.4, 'air')
    # Lights where the stair passes.
    for a, y in ((0.75, top + 7), (0.25, top + 11), (0.02, top + 15), (0.6, top + 17)):
        r = radius(y)
        x, z = cx + math.cos(a * TAU) * r, cz + math.sin(a * TAU) * r
        k.fill(x, y, z, x, y + 1, z, 'glass_pane')
    # The watch room, with a window each way and a hole for the chain.
    for d, (dx, dz) in DIRS.items():
        r = round(radius(room + 2))
        sx, sz = DIRS[RIGHT[d]]
        k.fill(cx + dx * r - sx, room + 2, cz + dz * r - sz, cx + dx * r + sx, room + 3, cz + dz * r + sz, 'glass_pane')
        for s in (-1, 0, 1):
            k.set(cx + dx * (r + 1) + sx * s, room + 1, cz + dz * (r + 1) + sz * s, 'stone_brick_stairs[facing=%s,half=top]' % BACK[d]).set(cx + dx * (r + 1) + sx * s, room + 4, cz + dz * (r + 1) + sz * s, 'stone_brick_slab[type=bottom]')
    k.table(cx - 1, room + 1, cz - 4, 3, 1, 'dark_oak').set(cx - 1, room + 2, cz - 4, 'lantern').chair(cx, room + 1, cz - 3, 'north', 'dark_oak_stairs').set(cx + 1, room + 2, cz - 4, 'white_carpet')
    k.loot(cx - 4, room + 1, cz + 1, 'east').set(cx - 4, room + 1, cz - 1, 'bookshelf').set(cx - 4, room + 2, cz - 1, 'potted_dead_bush').set(cx - 4, room + 1, cz, 'dark_oak_slab[type=top]')
    k.note(cx + 2, room + 1, cz - 3, 'Keeper\'s Book', 'Light lit at dusk. Sea calm.', 'Light lit. No ships.', 'Light lit. The sea is out. It is further out than out.', 'Light lit. There is no dusk now. I light it at seven.',
           'Light lit anyway. Somebody might be coming the long way.', facing='south')
    # The gallery and the lantern.
    k.disc(cx, lamp - 1, cz, 5.6, 'stone_brick_stairs[facing=north,half=top]', inner=5.6)
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            d = math.hypot(x - cx, z - cz)
            if 4.8 < d <= 6.0 and k.get(x, lamp - 1, z) and 'stairs' in k.get(x, lamp - 1, z):
                k.set(x, lamp - 1, z, 'stone_brick_stairs[facing=%s,half=top]' % (('west' if x > cx else 'east') if abs(x - cx) >= abs(z - cz) else 'north' if z > cz else 'south'))
    k.disc(cx, lamp, cz, 6.6, {'polished_andesite': 3, 'andesite': 1}).disc(cx, lamp + 1, cz, 6.6, 'iron_bars', inner=6.6)
    brass, old = 'waxed_exposed_cut_copper', {'waxed_weathered_cut_copper': 3, 'waxed_oxidized_cut_copper': 2}
    for y in range(lamp + 1, lamp + 6):
        for x in range(cx - 5, cx + 6):
            for z in range(cz - 5, cz + 6):
                d = math.hypot(x - cx, z - cz)
                if 3.4 < d <= 4.5:
                    a = math.atan2(z - cz, x - cx) / TAU * 8
                    k.set(x, y, z, brass if abs(a - round(a)) < 0.16 else 'glass')
                elif d <= 3.4:
                    k.set(x, y, z, 'air')
    k.disc(cx, lamp + 6, cz, 5, brass + '_slab[type=bottom]', inner=5).disc(cx, lamp + 6, cz, 4, brass)
    k.dome(cx, lamp + 7, cz, 3.8, old, ribs=8, rib='waxed_exposed_cut_copper', squash=0.95).set(cx, lamp + 11, cz, 'waxed_copper_block').set(cx, lamp + 12, cz, 'waxed_copper_block').set(cx, lamp + 13, cz, 'lightning_rod')
    # The lamp itself: a cage of glass round four bright faces on a turntable.
    k.disc(cx, lamp + 1, cz, 1.4, 'waxed_copper_block').set(cx, lamp + 2, cz, 'waxed_copper_grate')
    for dx, dz in DIRS.values():
        k.set(cx + dx, lamp + 2, cz + dz, 'waxed_cut_copper_slab[type=bottom]').set(cx + dx, lamp + 3, cz + dz, 'sea_lantern').set(cx + dx, lamp + 4, cz + dz, 'sea_lantern')
    k.fill(cx, lamp + 3, cz, cx, lamp + 5, cz, 'waxed_copper_block')
    # Up from the watch room, and the way out on the gallery.
    k.fill(cx + 3, room + 1, cz + 1, cx + 3, lamp, cz + 1, 'ladder[facing=west]')
    for y in range(room + 1, lamp + 1):
        k.soft(cx + 4, y, cz + 1, 'spruce_planks')
    k.air(cx + 3, lamp + 1, cz + 1, cx + 3, lamp + 3, cz + 1).air(cx - 5, lamp + 1, cz, cx - 4, lamp + 2, cz)
    k.set(cx + 5, lamp + 1, cz - 3, 'dark_oak_fence').set(cx + 5, lamp + 2, cz - 3, 'waxed_lightning_rod[facing=east]')
    k.set(cx - 5, lamp + 1, cz - 2, 'spruce_stairs[facing=east]')
    return k


def light_house(k, top):
    """The keeper's cottage. Everything in it that was a board is in the jetties."""
    y = top + 1
    x0, z0, x1, z1 = 30, 25, 40, 33
    wash, quoin = {'calcite': 4, 'diorite': 2, 'smooth_quartz': 1}, 'stone_bricks'
    k.fill(x0, top, z0, x1, top, z1, {'spruce_planks': 3, 'stripped_spruce_wood[axis=x]': 1})
    k.air(x0 + 1, y, z0 + 1, x1 - 1, y + 7, z1 - 1)
    for yy in range(y, y + 5):
        k.ring(x0, yy, z0, x1, yy, z1, {'stone_bricks': 3, 'andesite': 2} if yy == y else wash)
        for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
            k.set(x, yy, z, quoin)
    ridge = k.gable(x0, z0, x1, z1, y + 5, 'deepslate_tile_stairs', wash, 'x', over=1)
    k.chimney(x1 - 1, z0 + 3, y, ridge + 2, 'stone_bricks', 2, smoke=True)
    # The roof boards he took, the rafters he left and the sail he put over the worst of it.
    for x in range(x0 + 1, x1):
        if x % 3 == 1:
            for i in range(5):
                k.soft(x, y + 4 + i, z0 + i, 'spruce_stairs[facing=south]').soft(x, y + 4 + i, z1 - i, 'spruce_stairs[facing=north]')
    for x, z, r in ((36, z1 - 1, 1.7), (33, z0 + 2, 1.3)):
        for a in range(x - 2, x + 3):
            for b in range(z - 2, z + 3):
                for h in range(y + 4, ridge + 1):
                    if math.hypot(a - x, b - z) <= r and (k.get(a, h, b) or '').startswith('deepslate'):
                        k.set(a, h, b, 'air')
    for a in range(37, 41):
        for b in range(z1 - 3, z1 + 2):
            h = y + 5 + z1 + 1 - b
            if (k.get(a, h, b) or '').startswith('deepslate'):
                k.soft(a, h + 1, b, 'white_wool_stairs[facing=north]')
    # Ways in. There was a door in each.
    k.air(33, y, z1, 33, y + 1, z1).set(33, y + 2, z1, 'spruce_planks').set(33, top, z1 + 1, 'stone_brick_slab[type=top]').air(28, y, 30, 30, y + 1, 30).fill(28, y + 2, 30, 30, y + 2, 30, quoin)
    for x, z in ((36, z1), (32, z0), (36, z0)):
        k.fill(x, y + 1, z, x + 1, y + 2, z, 'glass_pane')
    # The kitchen: four chairs round the place where the table was.
    for x, z, way in ((32, 29, 'east'), (35, 29, 'west'), (33, 27, 'south'), (34, 31, 'north')):
        k.chair(x, y, z, way, 'spruce_stairs')
    k.rug(33, 28, 34, 30, y, 'light_blue').set(31, y, 26, 'water_cauldron[level=1]').set(32, y, 26, 'smooth_stone').set(33, y, 26, 'furnace[facing=south,lit=true]').set(34, y, 26, 'smooth_stone').set(34, y + 1, 26, 'flower_pot').set(31, y, 32, 'barrel[facing=up]').set(31, y + 1, 32, 'lantern')
    k.fill(37, y, 26, 37, y + 2, 32, wash).air(37, y, 30, 37, y + 1, 30)
    # His bed is in the fifth jetty too.
    k.set(39, y, 31, 'white_carpet').set(39, y, 32, 'white_wool_slab[type=bottom]').set(38, y, 31, 'light_gray_carpet').loot(38, y, 32, 'north').set(38, y, 26, 'stone_brick_slab[type=bottom]')
    # The yard on the rock: a wall along the edge, a washing line, a garden that was kelp to begin with.
    for x in range(14, 47):
        for z in range(16, 45):
            if (k.get(x, top, z) or '') in ('coarse_dirt', 'gravel', 'andesite') and k.empty(x, y, z):
                rim = any(k.empty(x + dx, top, z + dz) for dx, dz in DIRS.values())
                if rim and k.rng.random() < 0.8 and not (x > 33 and z < 27):
                    k.set(x, y, z, {'cobblestone_wall': 3, 'andesite_wall': 1})
                elif not rim and k.rng.random() < 0.12:
                    k.set(x, y, z, ['dead_bush', 'short_dry_grass'])
    for x in (31, 35):
        k.fill(x, y, 36, x, y + 1, 36, 'dark_oak_fence')
    k.fill(32, y + 1, 36, 34, y + 1, 36, 'iron_chain[axis=x]').set(33, y, 36, 'white_wool').set(29, y, 36, 'dried_kelp_block').set(29, y, 37, 'composter[level=3]')
    return k


def light_cave(k, top):
    """The boat cave under the light, with a ladder up inside the rock."""
    for x in range(12, 34):
        for z in range(24, 46):
            for y in range(1, 9):
                room = math.hypot((x - 24) / 6.2, (z - 31) / 5.2, (y - 1) / 6.4)
                t = max(0.0, min(1.0, ((x - 24) * -7 + (z - 31) * 11) / 170))
                gap = math.hypot(x - 24 + 7 * t, z - 31 - 11 * t, max(0, y - 2.6))
                if room < 1 or gap < 2.9:
                    k.set(x, y, z, 'air')
    for x in range(12, 34):
        for z in range(24, 46):
            if k.get(x, 1, z) is None or k.empty(x, 1, z):
                if math.hypot((x - 24) / 6.4, (z - 31) / 5.4) < 1:
                    k.set(x, 0, z, {'sand': 2, 'gravel': 1, 'cc:seabed_silt': 2})
    dinghy(k, 22, 4, 31, 'z', 3, 'dark_oak_planks', rim='blue_terracotta')
    for z in (29, 33):
        k.fill(20, 1, z, 24, 1, z, 'stripped_dark_oak_log[axis=x]')
    k.set(26, 1, 28, 'barrel[facing=up]').set(27, 1, 28, 'barrel[facing=south]').set(27, 2, 28, 'lantern').set(28, 1, 31, 'spruce_planks').set(28, 2, 31, 'lantern').set(19, 1, 30, 'cauldron')
    k.loot(28, 1, 29, 'west', kind='barrel')
    k.air(24, 1, 35, 24, top, 35)
    for y in range(1, top + 1):
        if k.empty(24, y, 36):
            k.set(24, y, 36, 'andesite')
        k.set(24, y, 35, 'ladder[facing=north]')
        if y > 6:
            for x, z in ((23, 35), (25, 35), (24, 34)):
                k.soft(x, y, z, 'andesite')
    k.air(24, top + 1, 35, 24, top + 2, 35)
    return k


# the diving station

CRAB = {'orange_terracotta': 5, 'terracotta': 3, 'red_terracotta': 1}
BELLY = {'white_terracotta': 3, 'cc:bleached_reef': 3, 'bone_block[axis=y]': 1}
HELMET = {'waxed_weathered_cut_copper': 6, 'waxed_weathered_copper': 3, 'waxed_oxidized_cut_copper': 2, 'waxed_exposed_cut_copper': 1}
BRASS = {'waxed_cut_copper': 3, 'waxed_copper_block': 1}


def station(c):
    k = Sea(c.build('drysea_diving_station', (78, 38, 62), 'the diver went down at six, found the bottom at half past and came up to say it was dry. They had ordered twelve helmets and one came through that weighed the same, so they lived in it. '
                    'A crab moved in under it and moved out again without its shell, and the way in is up its arm. The bell is still on its side with its light on'))
    hx, hz, up = 36, 30, 18
    collar = {1: 14.6, 2: 14.6, 3: 14.2, 4: 13.8, 5: 13.2, 6: 12.4, 7: 11.5, 8: 10.6, 9: 10.0}
    dome = set()
    for y in range(1, 30):
        for x in range(hx - 17, hx + 18):
            for z in range(hz - 17, hz + 18):
                d, r = (math.hypot((x - hx) / 0.94, (z - hz) / 1.06), collar[y]) if y < 10 else (math.dist((x, y, z), (hx, up, hz)), 10.6)
                if d <= r:
                    dome.add((x, y, z))
                    k.set(x, y, z, HELMET if d > r - 1.25 else 'air')
                elif y in (9, 10) and d <= 11.6 or y in (1, 2) and d <= r + 1:
                    dome.add((x, y, z))
                    k.set(x, y, z, BRASS)
    for n, r, y in ((16, 11.2, 11), (20, 14.4, 3)):
        for i in range(n):
            a = TAU * (i + 0.5) / n
            k.set(hx + math.cos(a) * r * (0.94 if y == 3 else 1), y, hz + math.sin(a) * r * (1.06 if y == 3 else 1), 'waxed_chiseled_copper')

    def port(axis, r, grille):
        """A round window in a heavy ring."""
        for x in range(hx - 15, hx + 16):
            for y in range(up - 15, up + 16):
                for z in range(hz - 15, hz + 16):
                    p = (x - hx, y - up, z - hz)
                    t = sum(a * b for a, b in zip(p, axis))
                    u = math.sqrt(max(0, sum(v * v for v in p) - t * t))
                    if u <= r + 1.15 and 7.6 <= t <= 12.4:
                        if u > r:
                            if t > 8.4:
                                k.set(x, y, z, BRASS)
                                dome.add((x, y, z))
                        else:
                            k.set(x, y, z, 'glass' if 9.6 <= t < 10.7 else 'waxed_copper_bars' if grille and 11.4 <= t else 'air')
                            dome.add((x, y, z))
    port((1, 0, 0), 4.6, False)
    port((0, 0, 1), 3.5, True)
    port((0, 0, -1), 3.5, True)
    port((math.cos(0.95), math.sin(0.95), 0), 2.5, False)
    k.ball(hx - 1, 29, hz, 1.2, BRASS)
    station_crab(k, dome)
    station_rooms(k, hx, hz, up)
    station_raft(k, hx, hz)
    station_bell(k)
    k.head(70, 14, 3.4, 6).head(5, 30, 2.6, 4).head(70, 33, 2.4, 4).head(40, 3, 2.4, 4)
    k.path([(77, 50), (70, 50), (66, 48)], 3, {'cc:seabed_silt': 3, 'gravel': 1}).path([(66, 51), (52, 56), (30, 58), (18, 50)], 2, {'cc:seabed_silt': 3, 'gravel': 1}).path([(18, 50), (3, 36), (6, 22)], 2, {'cc:seabed_silt': 3, 'gravel': 1})
    k.ground(BED, reach=lambda x, z: math.hypot((x - 38.5) / 40, (z - 30.5) / 31.5) * (0.92 + 0.07 * math.sin(math.atan2(z - 30, x - 38) * 5 + 1)), edge=4)
    k.litter(0.025)
    return finish(k)


def station_crab(k, dome):
    """What moved in: two arms, six legs and two eyes, all of it empty. The right arm lies on the ground with its claw open and there is a way up the inside of it."""
    arm = [((56, 4.6, 47), (52, 4.4, 47), 5.0, 4.7), ((52, 4.4, 47), (45, 4.8, 41), 4.0, 3.4), ((45, 4.8, 41), (37, 6, 33), 3.4, 3.6)]
    claw = [((57, 7.6, 47), (62.5, 11, 47), 2.7, 2.5), ((62.5, 11, 47), (68, 9.6, 47), 2.5, 1.6), ((68, 9.6, 47), (71, 6, 47), 1.6, 0.8), ((57, 0, 47), (63, -0.6, 47), 3.6, 3.3), ((63, -0.6, 47), (69, 0, 47), 3.3, 1.7), ((69, 0, 47), (72, 2.6, 47), 1.7, 0.8)]
    body = [((42, 4.2, 23), (42, 4.2, 37), 3.8, 3.8), ((46, 4.4, 27), (46, 4.4, 33), 2.6, 2.6)]
    wave = [((42, 5, 23), (49, 9, 15), 2.2, 2.0), ((49, 9, 15), (50, 16, 13), 2.0, 1.9), ((50, 16, 13), (50, 20, 13), 3.0, 3.4), ((50, 21, 10.6), (52, 28, 8.8), 2.4, 1.9), ((52, 28, 8.8), (53, 32.4, 12.2), 1.9, 0.8), ((50, 21, 15.6), (52, 27, 18), 1.9, 1.5), ((52, 27, 18), (53, 31, 15.4), 1.5, 0.7)]
    legs = []
    for s in (-1, 1):
        for root, knee, foot in (((40, 5, 11), (43, 15, 21), (47, 1, 28)), ((31, 5, 13), (28, 14, 23), (23, 1, 29))):
            a, b, d = ((p[0], p[1], 30 + s * p[2]) for p in (root, knee, foot))
            legs += [(a, b, 1.7, 1.5), (b, d, 1.4, 0.7)]
    eyes = [((45, 7, 27), (48.6, 13, 25.4), 1.1, 0.8), ((45, 7, 33), (48.6, 13, 34.6), 1.1, 0.8)]
    way = [(76, 47, 0), (56, 47, 0), (52, 47, 0), (45, 41, 1), (40, 36, 2), (33, 33, 2)]

    def path(x, z):
        """How far from the middle of the way in, and how high its floor is there."""
        best = (99, 0)
        for (ax, az, ah), (bx, bz, bh) in zip(way, way[1:]):
            t = max(0, min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2)))
            best = min(best, (math.hypot(x - ax - (bx - ax) * t, z - az - (bz - az) * t), ah + (bh - ah) * t))
        return best
    parts = [('arm', arm), ('claw', claw), ('body', body), ('wave', wave), ('leg', legs), ('eye', eyes)]
    for x in range(9, 76):
        for y in range(1, 36):
            for z in range(0, 62):
                if (x, y, z) in dome:
                    continue
                d, kind = 9.0, ''
                for name, limbs in parts:
                    for limb in limbs:
                        if min(limb[0][0], limb[1][0]) - 5.5 <= x <= max(limb[0][0], limb[1][0]) + 5.5:
                            e = capsule((x, y, 47 + (z - 47) * 0.72 if name == 'claw' else z), *limb)
                            if e < d:
                                d, kind = e, name
                            if name in ('arm', 'claw', 'body') and e < 2 and d < 2:
                                d = melt(d, e, 1.4)
                if d > 0:
                    continue
                low = y < 3 and kind in ('arm', 'body') or kind == 'claw' and y < 2 and x < 70 or kind == 'leg' and (y < 3 or 12.4 < y < 13.6)
                joint = kind == 'arm' and x in (48, 49) or kind == 'wave' and (y in (9, 17) or abs(y - 22) < 0.6)
                tip = kind == 'claw' and x > 68.5 or kind == 'wave' and y > 29.5
                k.set(x, y, z, {'red_terracotta': 2, 'brown_terracotta': 1} if tip else BELLY if low or joint else CRAB)
    for x, y, z in ((49, 14.4, 25), (49, 14.4, 35)):
        k.ball(x, y, z, 1.9, {'black_concrete': 3, 'polished_blackstone': 1}).set(x + 1, y + 1, z + (1 if z > 30 else -1), 'white_concrete')
    # Feelers.
    for z, s in ((28, -1), (32, 1)):
        for i in range(49):
            t = i / 48
            k.soft(47 + 15 * t, 7 + 8 * math.sin(t * 2.5), z + s * (6 * t + 3 * t * t), 'orange_terracotta' if t < 0.3 else 'terracotta' if t < 0.7 else 'acacia_fence')
    # The way in: open between the fingers, through the wrist and up.
    for x in range(30, 77):
        for z in range(28, 54):
            off, h = path(x, z)
            floor = round(h * 2) / 2
            y = math.ceil(floor)
            if off <= 1.7 and 33 < x < 70:
                k.air(x, y + 1, z, x, y + (4 if off < 1 else 3), z)
                if x < 68:
                    k.set(x, y, z, BELLY if x > 58 else DECK if floor == y else 'spruce_slab[type=bottom]')
                    if y > 0:
                        k.soft(x, y - 1, z, 'spruce_planks')
            far = math.dist((x, z), (53.5, 47))
            if far < 3.5:
                k.air(x, 1, z, x, 6 if far < 2.6 else 5 if far < 3.2 else 3, z).set(x, 0, z, DECK)
    for x in range(58, 70, 2):
        for z in (45, 49):
            if x < 68:
                k.set(x, 1, z, 'bone_block[axis=y]')
                if x < 64:
                    k.set(x, 2, z, 'bone_block[axis=y]')
            for y in range(12, 6, -1):
                if not k.empty(x + 1, y, z // 2 + 23) and k.empty(x + 1, y - 1, z // 2 + 23):
                    k.set(x + 1, y - 1, z // 2 + 23, 'bone_block[axis=y]')
                    break
    for x, z in ((53, 47), (45, 41)):
        y = next(y for y in range(3, 12) if not k.empty(x, y, z))
        k.set(x, y - 1, z, 'lantern[hanging=true]')
    # They use it for coats.
    k.set(53, 1, 50, 'spruce_stairs[facing=south]').set(54, 1, 50, 'spruce_stairs[facing=south]').set(55, 1, 50, 'spruce_stairs[facing=south]').set(56, 1, 44, 'barrel[facing=up]').set(56, 2, 44, 'potted_dead_bush')
    k.note(54, 1, 44, 'Order Form', 'Ordered: helmets, copper, twelve.\n\nReceived: helmet, copper, one.', 'Wrote to say there had been a mistake.\n\nThey wrote back that the weight was right.', facing='south')
    return k


def station_rooms(k, hx, hz, up):
    """Four floors in the helmet, on a stair at the back."""
    for y, r in ((2, 13.4), (10, 9.5), (17, 9.6), (22, 8.7)):
        for x in range(hx - 14, hx + 15):
            for z in range(hz - 15, hz + 16):
                d = math.hypot((x - hx) / (0.94 if y == 2 else 1), (z - hz) / (1.06 if y == 2 else 1))
                if d <= r and (y != 17 or x < hx + 1) and (k.empty(x, y, z) or y == 2 and x < hx + 11):
                    k.set(x, y, z, DECK)
    k.disc(hx, 1, hz, 13, 'cc:seabed_silt')
    k.spiral(hx - 5, hz, 3, 22, 'spruce_slab', 'stripped_dark_oak_log[axis=y]')
    # Below: the dressing room. Two dresses hang up and one is standing.
    for z in (hz - 9, hz - 7):
        k.stand(hx - 3, 3, z, yaw=270, look='diving_dress')
    k.stand(hx + 1, 3, hz - 9, yaw=0, look='plate')
    k.fill(hx - 6, 3, hz - 11, hx - 6, 5, hz - 6, 'spruce_planks').fill(hx - 5, 6, hz - 10, hx - 5, 6, hz - 6, 'dark_oak_slab[type=top]')
    for i in range(4):
        k.set(hx + i * 2 - 1, 3, hz - 12, 'barrel[facing=south]').set(hx + i * 2 - 1, 4, hz - 12, 'spruce_trapdoor[facing=south,half=bottom,open=false]').set(hx + i * 2, 3, hz - 12, 'water_cauldron[level=1]' if i == 1 else 'spruce_slab[type=top]')
    k.bench(hx - 1, 3, hz - 6, 'north', 5).set(hx - 1, 3, hz + 10, 'smithing_table').set(hx, 3, hz + 10, 'anvil[facing=west]').set(hx + 1, 3, hz + 11, 'barrel[facing=up]').set(hx - 2, 3, hz + 10, 'grindstone[face=floor,facing=north]')
    k.crates(hx - 8, 3, hz + 8, 6, STORES, 2)
    for x, z in ((hx + 3, hz - 7), (hx + 4, hz + 6), (hx - 3, hz + 8)):
        k.set(x, 9, z, 'lantern[hanging=true]')
    for i in range(16):
        a = i / 16 * TAU
        k.set(hx + 6.5 + math.cos(a) * 1.8, 3, hz - 7.5 + math.sin(a) * 1.8, 'black_concrete' if i % 4 else 'gray_concrete')
    k.note(hx + 9, 3, hz - 4, 'The Lodger', 'Something moved in under the helmet in the first week. We let it be. Nobody else was going to wear it.', 'It went off on the ninth day by the front, without its arms.\n\nThe right one makes a good porch.', facing='west')
    # The port room: the desk is where he wrote it up.
    k.table(hx + 3, 11, hz - 2, 2, 5, 'dark_oak').chair(hx + 2, 11, hz, 'east', 'dark_oak_stairs').set(hx + 3, 12, hz - 2, 'lantern').set(hx + 3, 12, hz + 2, 'decorated_pot')
    for z in range(hz - 1, hz + 2):
        k.set(hx + 4, 12, z, 'light_blue_carpet' if z != hz else 'white_carpet')
    k.shelves(hx - 2, 11, hz - 8, 'south', 4, 3).set(hx - 3, 11, hz + 7, 'cartography_table').set(hx - 2, 11, hz + 8, 'spruce_slab[type=top]').set(hx - 2, 12, hz + 8, 'note_block').set(hx - 1, 11, hz + 8, 'barrel[facing=north]')
    k.rug(hx - 1, hz - 4, hx + 1, hz + 4, 11, 'blue', 'light_blue')
    k.note(hx + 5, 11, hz + 4, 'Diver\'s Card', 'Down at six.\n\nBottom at half past six.', 'Bottom was dry.\n\nNot wet and then dry. Dry.', 'Came up. Told them. They sent me down again to look.', 'Went down again. Took a chair.', facing='west')
    k.loot(hx + 1, 11, hz - 8, 'south')
    # Half a floor of bunks that looks down on it.
    k.fill(hx, 18, hz - 9, hx, 18, hz + 9, 'dark_oak_fence').air(hx, 18, hz - 9, hx, 18, hz - 9)
    for z, colour in ((hz - 7, 'white'), (hz + 6, 'light_blue')):
        k.bed(hx - 3, 18, z, 'west', colour).set(hx - 2, 18, z + (1 if z > hz else -1), 'spruce_slab[type=top]').set(hx - 2, 19, z + (1 if z > hz else -1), 'white_candle[candles=2,lit=true]')
    k.set(hx - 1, 18, hz - 5, 'smoker[facing=south,lit=true]').set(hx - 1, 18, hz + 5, 'barrel[facing=up]').set(hx - 5, 21, hz + 6, 'lantern[hanging=true]').set(hx - 5, 21, hz - 6, 'lantern[hanging=true]')
    # The top port. Cushions, to lie on and look at where the top of the water was.
    for x, z in ((hx + 3, hz - 3), (hx + 4, hz - 1), (hx + 4, hz + 1), (hx + 3, hz + 3)):
        k.set(x, 23, z, 'light_blue_wool_slab[type=bottom]' if z % 2 else 'white_wool_slab[type=bottom]')
    k.loot(hx, 23, hz + 6, 'north').set(hx - 1, 23, hz - 6, 'bookshelf').set(hx, 23, hz - 6, 'dark_oak_slab[type=top]').set(hx, 24, hz - 6, 'lantern').rug(hx - 1, hz - 2, hx + 2, hz + 2, 23, 'blue')
    return k


def station_raft(k, hx, hz):
    """The raft on its barrels with the pump, and the hose that runs from it to the back of the helmet."""
    # The hose: over the salt with a loop in it, up and in at the back.
    marks = [(hx - 9, 21, hz), (hx - 14, 21, hz), (hx - 17, 17, hz - 1), (hx - 18, 9, hz - 3), (hx - 17.6, 2, hz - 7), (hx - 14, 1, hz - 15), (hx - 16, 1, hz - 21), (hx - 21, 1, hz - 20), (hx - 21, 1.4, hz - 14), (hx - 26, 3.4, hz - 16)]
    n = 0
    for i in range(len(marks) - 1):
        p0, p1, p2, p3 = marks[max(0, i - 1)], marks[i], marks[i + 1], marks[min(len(marks) - 1, i + 2)]
        for j in range(12):
            t = j / 12
            p = [0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in range(3)]
            n += 1
            block = {'black_concrete': 3, 'polished_blackstone': 1} if n % 6 < 4 else 'gray_concrete'
            for d in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1), (1, 1, 1)):
                k.soft(p[0] + d[0] - 0.5, max(1, p[1] + d[1] - 0.5), p[2] + d[2] - 0.5, block)
    for x, z in ((hx - 11, hz - 1), (hx - 11, hz + 1), (hx - 11, hz)):
        for y in (20, 22):
            k.set(x, y, z, BRASS)
    x0, z0, x1, z1 = 2, 6, 15, 18
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x - x0) % 4 < 2 and z in (z0 + 1, z0 + 2, z0 + 6, z1 - 2, z1 - 1):
                k.set(x, 1, z, 'barrel[facing=%s]' % ('east' if z % 2 else 'west'))
            k.set(x, 2, z, DECK if z not in (z0, z1) else 'stripped_dark_oak_log[axis=x]')
    for x in (x0 + 3, x0 + 9):
        k.fill(x, 2, z0, x, 2, z1, 'stripped_dark_oak_log[axis=z]')
    # Steps off it at two sides.
    k.flight(16, 1, 13, 'west', 2, 3, 'spruce_stairs').set(16, 1, 9, 'spruce_planks')
    # The pump: two wheels, a box of cylinders and nobody turning it.
    k.fill(6, 3, 9, 10, 3, 13, 'polished_andesite').fill(7, 4, 10, 9, 6, 12, BRASS).fill(7, 7, 10, 9, 7, 12, 'waxed_cut_copper_slab[type=bottom]').set(8, 5, 13, 'waxed_copper_bulb[lit=true,powered=false]').set(10, 4, 11, 'waxed_copper_grate').set(10, 5, 11, 'lever[face=wall,facing=east,powered=false]')
    for x in (5, 11):
        k.wheel(x, 6, 11, 3, 'x', 'waxed_exposed_cut_copper', 'dark_oak_fence', 'waxed_copper_block')
        k.fill(x, 3, 11, x, 3, 11, 'waxed_exposed_cut_copper')
    # A bit of shade over the stores, and the flag that says there is a diver down.
    for x, z in ((3, 15), (8, 15), (3, 18), (8, 18)):
        k.fill(x, 3, z, x, 6, z, 'stripped_spruce_log[axis=y]')
    for x in range(2, 10):
        for z in range(14, 20):
            k.set(x, 7 - (x in (4, 5, 6)) * (z in (15, 16, 17)), z, {0: 'white_wool', 1: 'light_blue_wool'}[x // 2 % 2])
    k.crates(3, 3, 16, 9, STORES, 2).chair(9, 3, 16, 'east', 'spruce_stairs')
    k.fill(14, 3, 7, 14, 15, 7, 'stripped_spruce_log[axis=y]')
    for i in range(7):
        for j in range(4):
            if i < 6 or j in (0, 3):
                k.set(15 + i, 11 + j + round(0.6 * math.sin(i)), 7, 'white_wool' if i < 3 else 'blue_wool')
    k.set(14, 16, 7, 'waxed_copper_block')
    return k


def station_bell(k):
    """The bell, on its side under the gantry that let go of it. The light in it is still on."""
    cy, cz = 6, 49
    outline = {5: 1.4, 6: 3.2, 7: 4.4, 8: 5.0, 9: 5.2, 10: 5.3, 11: 5.4, 12: 5.5, 13: 5.6, 14: 5.8, 15: 6.0, 16: 6.4}
    for x, r in outline.items():
        for y in range(0, 14):
            for z in range(cz - 8, cz + 9):
                d = math.hypot(y - cy, z - cz)
                if d <= r + 0.15:
                    hollow = d <= r - 1 and x > 6
                    k.set(x, max(0, y), z, 'air' if hollow and y > 1 else DECK if hollow else BRASS if x in (9, 16) else {'light_blue_terracotta': 5, 'cyan_terracotta': 2, 'terracotta': 1})
    for z in (cz - 3, cz + 3):
        k.set(12, 10, z, 'glass').set(8, 9, z, 'glass')
    for x in (3, 4):
        k.ring(x, cy - 1, cz - 1, x, cy + 1, cz + 1, BRASS)
    k.set(8, 6, cz, 'sea_lantern').bench(9, 2, cz - 3, 'south', 4).bench(12, 2, cz + 3, 'north', 4).set(8, 2, cz + 1, 'flower_pot').rug(9, cz - 1, 14, cz + 1, 2, 'blue')
    k.loot(8, 2, cz - 1, 'east', kind='barrel')
    k.fill(17, 1, cz - 1, 17, 1, cz + 1, 'spruce_stairs[facing=west]')
    # The gantry.
    for z in (cz - 9, cz + 9):
        k.line((0, 1, z), (4, 15, z), 'stripped_dark_oak_log[axis=y]').line((8, 1, z), (4, 15, z), 'stripped_dark_oak_log[axis=y]').line((2, 7, z), (6, 7, z), 'stripped_dark_oak_log[axis=x]')
    k.fill(4, 16, cz - 10, 4, 16, cz + 10, 'stripped_dark_oak_log[axis=z]').wheel(4, 14, cz, 1.6, 'x', 'waxed_cut_copper', 'waxed_copper_block')
    k.fill(4, 8, cz - 1, 4, 12, cz - 1, 'iron_chain[axis=y]').line((4, 14, cz + 2), (5, 4, cz + 8), 'iron_chain[axis=y]')
    k.set(6, 1, cz + 8, 'waxed_copper_block').set(5, 1, cz + 8, 'waxed_copper_block').set(5, 2, cz + 8, 'lever[face=floor,facing=east,powered=true]')
    return k


# the whale fall

BONE = {'bone_block[axis=y]': 5, 'smooth_sandstone': 3, 'cc:bleached_reef': 2}
OLD = {'smooth_sandstone': 3, 'sandstone': 2, 'bone_block[axis=y]': 1, 'dead_brain_coral_block': 1}
GRISTLE = {'dead_tube_coral_block': 3, 'light_gray_terracotta': 2}


def spline(marks, n=14):
    """Points on a smooth line through marks, n between each two."""
    out = []
    for i in range(len(marks) - 1):
        p0, p1, p2, p3 = marks[max(0, i - 1)], marks[i], marks[i + 1], marks[min(len(marks) - 1, i + 2)]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in range(len(p1))))
    return out + [tuple(marks[-1])]


def whale(c):
    k = Sea(c.build('drysea_whale_fall', (108, 42, 84), 'the whale fall: where the Tideless lay down once, under the ribs of the whale that came before it; it rose again, and the way down is in the mouth of the old skull. '
                    'The fishermen laid boards up the tail and along the back, because it is the only high place for a day in any direction, and somebody listens at the ear'))
    bx, bz = 50, 42
    # The back: level over the ribs, then down and round to the tip of the tail.
    line = spline([(76, 42, 27.4), (64, 42, 28), (50, 42, 28.4), (38, 42, 28), (27, 41.6, 25.6), (16, 39, 21.6), (7.5, 32, 17), (4.4, 21.5, 12), (8.5, 11.5, 7.2), (18, 6, 3.4), (29, 5, 1.4)], 16)
    run = [0.0]
    for a, b in zip(line, line[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    whole = run[-1]

    def near(x, z):
        i = min(range(len(line)), key=lambda q: (line[q][0] - x) ** 2 + (line[q][1] - z) ** 2)
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        n = math.hypot(tx, tz) or 1
        off = ((x - line[i][0]) * -tz + (z - line[i][1]) * tx) / n
        along = ((x - line[i][0]) * tx + (z - line[i][1]) * tz) / n
        return off, run[i] + along, line[i][2], along
    whale_ribs(k, bx, bz)
    whale_back(k, near, whole)
    whale_flippers(k, bz)
    whale_skull(k, bz)
    whale_camp(k)
    # The floor. Where it lay is pressed into the salt.
    for x in range(108):
        for z in range(84):
            d = math.hypot(x - bx, z - bz)
            t = (x - 25) / 48
            print_ = 0 < t < 1 and abs(z - bz) < 7.2 * math.sin(math.pi * min(1, 0.12 + t * 0.98)) ** 0.75
            fluke = 22 <= x < 28 and 1.5 * abs(x - 26.4) < abs(z - bz) * 0.55 + 1 and abs(z - bz) < 9
            fin = 55 <= x <= 63 and 5 < abs(z - bz) < 15 and abs((x - 62) + (abs(z - bz) - 5) * 0.62) < 1.7
            if d < 28 or 74 <= x <= 104 and abs(z - bz) < 12:
                k.set(x, 0, z, 'cc:seabed_silt' if d < 26 and (print_ or fluke or fin) else SALT)
    k.head(33, 74, 3, 5).head(12, 60, 2.8, 5).head(90, 70, 3, 6).head(97, 16, 2.8, 5).head(2.5, 45, 2, 3)
    k.path([(31, 6), (36, 9), (36, 16)], 3, {'cc:seabed_silt': 3, 'gravel': 1}).path([(107, 42), (100, 42)], 4, {'cc:seabed_silt': 3, 'gravel': 1})
    k.ground(BED, reach=lambda x, z: math.hypot((x - 53.5) / 54.5, (z - 41.5) / 42.5) * (0.92 + 0.07 * math.sin(math.atan2(z - 42, x - 54) * 6 + 2)), edge=4)
    for x in range(108):
        for z in range(84):
            if k.empty(x, 1, z) and math.hypot(x - bx, z - bz) > 28 and not (72 < x and abs(z - bz) < 13) and k.get(x, 0, z) and k.rng.random() < 0.03:
                k.set(x, 1, z, FANS)
    k.lair((bx, 1, bz), (86, 1, bz))
    return finish(k)


def whale_ribs(k, bx, bz):
    """Eight pairs that go up from the salt and meet the back. One is broken and its lower half lies outside."""
    for i, x in enumerate(range(31, 74, 6)):
        size = (0.86, 0.95, 1, 1, 1, 0.99, 0.93, 0.84)[i]
        for s in (-1, 1):
            snapped = i == 5 and s < 0
            steps = 120
            for j in range(steps + 1):
                t = j / steps * math.radians(88)
                rake = -5 * (1 - math.sin(t))
                off, y = 28 * size * math.cos(t) ** 0.92 + 1.5, 1 + 26.6 * math.sin(t) ** 0.94
                if snapped and y < 17 + 1.5 * math.sin(j * 2.1):
                    continue
                thick = 1.0 + 0.7 * math.sin(t)
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            if math.sqrt(dx * dx * 1.5 + dy * dy + dz * dz) <= thick:
                                k.soft(x + rake + dx, max(1, y + dy), bz + s * off + dz, BONE if y > 5 else OLD)
    for j in range(60):
        t = j / 59
        x, z = 63 + 17 * t, 10.5 - 6 * math.sin(t * 2.4)
        for a in (0, 1):
            for b in (0, 1):
                k.soft(x + a, 1 + (t < 0.9) * b, z + a, OLD)
    return k


def whale_back(k, near, whole):
    """Vertebrae with their fins and wings, and the boards somebody laid beside the fins."""
    for x in range(0, 78):
        for z in range(0, 62):
            off, s, y, along = near(x, z)
            if abs(off) > 7.5 or abs(along) > 1.5:
                continue
            t = min(1.0, max(0.0, s / whole))
            r = 3.0 * (1 - max(0, t - 0.34) / 0.66) ** 0.75 + 0.7
            beat = s % 5
            disc = beat > 3.9
            rr = r - (0.6 if disc else 0)
            for yy in range(max(1, int(y - r) - 1), int(y + r) + 2):
                if math.hypot(off, yy - y) <= rr:
                    k.set(x, yy, z, GRISTLE if disc else BONE)
            deck = y + r
            floor = max(0.0, round(deck * 2) / 2)
            # A fin on the top and a wing to each side of every one of them.
            tall = 5.6 * (1 - abs(t - 0.16) * 1.5) if t < 0.68 else 0
            if abs(off) < 0.6 and 0.6 < beat < 3.2 and tall > 0.7:
                for yy in range(int(y + r), int(y + r + tall - abs(beat - 1.6) * 0.8) + 1):
                    k.set(x, yy, z, BONE)
            wing = 6.4 * (1 - max(0, t - 0.3) * 1.25)
            if abs(off) <= wing and 1.0 < beat < 2.7 and t < 0.86:
                k.soft(x, math.ceil(floor) - 1, z, BONE)
            # The boards.
            if 0.7 <= off < 3.8 and (s > 3.5) and t < 0.985:
                yy = math.ceil(floor)
                k.air(x, yy + 1, z, x, yy + 3, z)
                k.set(x, yy, z, ('spruce_planks' if off < 3 else 'dark_oak_planks') if floor == yy else 'spruce_slab[type=bottom]')
                if off >= 2.9 and yy > 2:
                    k.set(x, yy, z, 'dark_oak_planks')
                    if s % 9 > 0.9 or t > 0.9:
                        k.set(x, yy + 1, z, 'spruce_fence')
                    else:
                        k.set(x, yy + 1, z, 'spruce_fence').set(x, yy + 2, z, 'lantern')
                elif yy > 1:
                    k.soft(x, yy - 1, z, 'stripped_spruce_wood[axis=x]' if s % 5 < 1 else 'spruce_slab[type=top]')
    return k


def whale_flippers(k, bz):
    """The two hands, flat on the salt with the fingers spread."""
    for s in (-1, 1):
        def bone(a, b, ra, rb, block=BONE):
            n = int(math.dist(a, b) * 2) + 1
            for i in range(n + 1):
                t = i / n
                r = ra + (rb - ra) * t
                x, y, z = (a[q] + (b[q] - a[q]) * t for q in range(3))
                for dx in range(-3, 4):
                    for dy in range(-2, 3):
                        for dz in range(-3, 4):
                            if math.sqrt(dx * dx + dz * dz + dy * dy * 1.6) <= r and y + dy >= 0.5:
                                k.soft(x + dx, y + dy, bz + s * (z - bz) + dz, block)
        # The blade of the shoulder leans on the ribs, the arm goes down from it.
        for i in range(26):
            a = math.radians(20 + i * 5.4)
            bone((70, 11, bz + 29.5), (70 + 7.5 * math.cos(a), 11 + 8 * math.sin(a), bz + 29.5 - 3.4 * math.sin(a)), 1.2, 0.9)
        bone((70, 11, bz + 30), (66, 3, bz + 32), 1.9, 1.6)
        bone((66, 3, bz + 32), (66.4, 2.4, bz + 32.4), 2.2, 2.0, GRISTLE)
        for hand, (wx, wz) in (((65, bz + 32), (56, bz + 34)), ((66, bz + 33.4), (57.4, bz + 36.6))):
            bone((hand[0], 2, hand[1]), (wx, 1.6, wz), 1.3, 1.1)
        for i, (dx, dz, n) in enumerate(((-14, -2.6, 3), (-21, 0.4, 4), (-20, 3.4, 4), (-13, 5.2, 3))):
            for j in range(n):
                p, q = j / n + 0.05, (j + 0.74) / n
                bone((54.6 + dx * p, 1.3, bz + 34.6 + i * 0.5 + dz * p), (54.6 + dx * q, 1.2, bz + 34.6 + i * 0.5 + dz * q), 1.05 - j * 0.1, 0.8 - j * 0.1)
    return k


def whale_skull(k, bz):
    """The skull rests on its jaws. There is a room in it, with the ears in the floor, and a ladder down through the roof of the mouth."""
    def blob(p, centre, radii):
        return (math.sqrt(sum(((p[i] - centre[i]) / radii[i]) ** 2 for i in range(3))) - 1) * min(radii)
    snout = [((86, 16.4, bz), (95, 15.8, bz), 5.2, 4.4), ((95, 15.8, bz), (102, 12, bz), 4.4, 3.0), ((102, 12, bz), (106, 6.4, bz), 3.0, 1.6)]
    solid = {}
    for x in range(70, 108):
        for y in range(1, 27):
            for z in range(bz - 20, bz + 21):
                p, w = (x, y, z), abs(z - bz)
                d = blob(p, (81, 16, bz), (9.4, 7.6, 11.5))
                for a, b, ra, rb in snout:
                    d = melt(d, capsule((x, bz + (z - bz) * 0.62, y * 1.0), (a[0], a[2], a[1]), (b[0], b[2], b[1]), ra, rb), 1.6)
                # Brow, cheek and the hinge the jaw hangs on.
                d = min(d, capsule((x, y, w), (79, 17, 9), (87, 17.4, 14), 2.4, 1.5), capsule((x, y, w), (87, 17.4, 14), (89, 11, 13.6), 1.4, 1.2), capsule((x, y, w), (78, 12, 10), (89, 10.4, 13.4), 2.0, 1.2), capsule((x, y, w), (77, 13, 9.4), (77, 5, 13), 2.2, 1.7))
                # The jaws, bowed, flat on the ground.
                for a, b, ra, rb in (((76.5, 3.4, 13), (87, 2.6, 15.4), 2.1, 2.0), ((87, 2.6, 15.4), (97, 2.2, 12), 2.0, 1.8), ((97, 2.2, 12), (104, 2.4, 5.2), 1.8, 1.4), ((104, 2.4, 5.2), (105.4, 3, 3.4), 1.4, 1.0)):
                    d = min(d, capsule((x, y, w), a, b, ra, rb))
                if d <= 0 and math.dist((x, y, w), (84, 14, 13.4)) > 3.1:
                    solid[p] = d
    for (x, y, z), d in solid.items():
        k.set(x, y, z, OLD if y < 5 and abs(z - bz) > 8 or d > -0.6 and k.rng.random() < 0.05 else BONE)
    # Plates that hang from the upper jaw.
    for x in range(88, 103):
        w = 8 - max(0, x - 94) * 0.62
        for s in (-1, 1):
            z = round(bz + s * w)
            y = next((y for y in range(4, 20) if not k.empty(x, y, z)), 0)
            for yy in range(y - 1, max(3, y - 5 - (x * 5) % 3), -1):
                if y:
                    k.set(x, yy, z, 'dark_oak_trapdoor[facing=%s,half=%s,open=true]' % ('west', 'top' if yy % 2 else 'bottom'))
    # The room, the blowhole over it and the ladder to the mouth.
    floor = 11
    for x in range(72, 92):
        for y in range(floor, 24):
            for z in range(bz - 10, bz + 11):
                if blob((x, y, z), (81, 14.6, bz), (7.6, 7.0, 9.2)) <= 0:
                    k.set(x, y, z, 'air')
    for x in range(72, 92):
        for z in range(bz - 10, bz + 11):
            if k.empty(x, floor, z) and k.get(x, floor - 1, z) and blob((x, floor, z), (81, 14.6, bz), (7.6, 7.0, 9.2)) <= 0:
                k.set(x, floor - 1, z, {'smooth_sandstone': 3, 'bone_block[axis=x]': 2, 'spruce_planks': 1})
    for z in (bz - 1, bz + 1):
        k.fill(82, 20, z, 84, 25, z, 'air')
    k.fill(82, 21, bz, 84, 21, bz, BONE)
    for y in range(floor, 24):
        if not k.empty(81, y, bz + 1) or y > 18:
            k.soft(81, y, bz + 1, BONE)
        k.soft(81, y, bz + 1, 'stripped_spruce_log[axis=y]').set(82, y, bz + 1, 'ladder[facing=east]')
    for y in range(24, 26):
        k.set(82, y, bz + 1, 'air').set(81, y, bz + 1, 'air')
    for y in range(1, floor):
        k.set(76, y, bz - 5, 'ladder[facing=east]')
        k.soft(75, y, bz - 5, 'stripped_spruce_log[axis=y]')
    k.air(76, floor, bz - 5, 76, floor + 2, bz - 5)
    # From the last boards on the back down the neck to the top of the head.
    for i in range(9):
        x = 72 + i
        y = 30 - i
        for z in range(bz + 1, bz + 4):
            k.air(x, y + 1, z, x, y + 4, z).set(x, y, z, 'spruce_stairs[facing=west]').soft(x, y - 1, z, 'spruce_planks')
        k.set(x, y, bz + 4, 'dark_oak_planks').set(x, y + 1, bz + 4, 'spruce_fence')
        for z in range(bz - 2, bz + 3):
            for yy in range(y - 7, y - 1):
                if math.hypot(z - bz, yy - (y - 4)) < 2.7 and (x, yy, z) not in solid:
                    k.soft(x, yy, z, BONE if i % 4 != 3 else GRISTLE)
    # The ears. One has a chair by it.
    for s in (-1, 1):
        k.ball(81, floor + 0.6, bz + s * 6.4, 1.7, {'smooth_quartz': 2, 'calcite': 1}).set(80, floor + 1, bz + s * 5, 'smooth_quartz_stairs[facing=%s,half=top]' % ('south' if s > 0 else 'north'))
    k.chair(80, floor, bz + 3, 'south', 'spruce_stairs').set(83, floor, bz + 4, 'spruce_slab[type=top]').set(83, floor + 1, bz + 4, 'white_candle[candles=3,lit=true]').set(84, floor, bz + 3, 'decorated_pot').set(77, floor, bz + 4, 'sea_lantern').set(77, floor, bz - 3, 'spruce_planks').set(77, floor + 1, bz - 3, 'lantern')
    k.loot(86, floor, bz + 1, 'west').loot(86, floor, bz - 2, 'west')
    k.note(79, floor, bz + 5, 'Listening Post', 'Put my ear to the ear at six and stayed until nine.', 'It is all in there. Waves. Gulls. Somebody calling a boat in for its supper.', 'Told the others it was quiet. They would only want a turn.', facing='south')
    for z in (bz - 9, bz + 9):
        k.set(80, 7, z, 'lantern[hanging=true]') if not k.empty(80, 8, z) else None
    return k


def whale_camp(k):
    """The fishermen at the end of the tail. They came for the year after."""
    dinghy(k, 55, 3, 7, 'x', 5, 'spruce_planks', rim='light_blue_concrete')
    for x in (43, 49):
        k.fill(x, 1, 1, x, 4, 1, 'stripped_spruce_log[axis=y]').fill(x, 1, 4, x, 4, 4, 'stripped_spruce_log[axis=y]')
    for z in (1, 4):
        k.fill(43, 5, z, 49, 5, z, 'stripped_spruce_log[axis=x]')
        for x in (44, 46, 48):
            k.set(x, 4, z, 'dried_kelp_block')
    k.set(40, 1, 6, 'campfire[lit=true]').chair(38, 1, 6, 'east', 'spruce_stairs').chair(40, 1, 8, 'north', 'spruce_stairs').crates(43, 1, 7, 6, STORES, 2)
    k.note(38, 1, 4, 'Chart Note', 'Whale fall, forty fathoms.\n\nGood fishing round it for a year after.', 'Whale fall, no fathoms.\n\nThe whale is gone. The bones are here. Both of those are true.', 'We came for the year after. We have the boat ready.', facing='south')
    return k


# the last of it

CORK = {'packed_mud': 5, 'mud_bricks': 1, 'brown_terracotta': 1, 'terracotta': 1}
LIVE = ('tube_coral', 'brain_coral', 'bubble_coral', 'fire_coral', 'horn_coral')


def bottle(c):
    k = Sea(c.build('drysea_bottle', (84, 36, 42), 'somebody thought to keep some. When the sea was going out the crew of the Patience filled a bottle with it, and the bottle came through larger than they had sent for. '
                    'It lies in a cradle with a door in the cork. The carpenter built the ship again in it, at a size there was sea enough for, and everybody gets an hour'))
    cy, cz, level = 17, 20, 12

    def radius(x):
        if x < 5:
            return (12.4, 13.7)[x - 3]
        if x <= 50:
            return 14.4
        if x < 60:
            return 5.6 + 8.8 * (0.5 + 0.5 * math.cos(math.pi * (x - 50) / 10))
        return 6.8 if x >= 70 else 5.6
    body = cells((3, 1, 2, 72, 34, 38), lambda x, y, z: math.hypot(y - cy, z - cz) <= radius(x) + 0.2)
    rim = shell(body)
    seam = 'light_blue_stained_glass'

    def bed(x, z):
        low = 5.4 + 1.1 * math.sin(x * 0.37) + 0.9 * math.cos(z * 0.55 + x * 0.2)
        t = max(0.0, min(1.0, (x - 38) / 13))
        return low + (13 - low) * t * t * (3 - 2 * t)
    for x, y, z in body:
        if (x, y, z) in rim:
            if x < 73:
                k.set(x, y, z, seam if x in (5, 50, 60) or z == cz and y > cy or 70 <= x else 'glass')
        elif x < 66:
            b = round(bed(x, z))
            k.set(x, y, z, ('sand' if y > b - 2 else 'sandstone') if y <= b else 'water' if y <= level else 'air')
    bottle_reef(k, bed, body - rim, level)
    bottle_ship(k, cz, level)
    bottle_beach(k, cz, level)
    bottle_cork(k, cy, cz)
    # The cradle.
    for x0 in (11, 39):
        for y in range(1, 15):
            for z in range(1, 40):
                w = abs(z - cz)
                if (x0, y, z) in body or w > 18.4 - (0 if y < 3 else (y - 3) * 0.32) or y > 8 and w < 12 or y > 12 and w > 16.6:
                    continue
                for x in (x0, x0 + 1, x0 + 2):
                    if (x, y, z) not in body:
                        k.set(x, y, z, 'stripped_dark_oak_log[axis=z]' if y in (1, 2) else 'dark_oak_planks' if x == x0 + 1 or w > 15 or y < 6 else {'spruce_planks': 1, 'dark_oak_planks': 3})
    for z in (cz - 13, cz + 13):
        k.fill(14, 1, z, 38, 1, z, 'stripped_dark_oak_log[axis=x]')
    k.head(66, 7, 3, 5).head(4, 38, 2.2, 4).head(27, 38, 1.8, 2)
    k.path([(83, 38), (80, 37), (70, 37)], 3, {'cc:seabed_silt': 3, 'gravel': 1})
    k.ground(BED, reach=lambda x, z: math.hypot((x - 41.5) / 43, (z - 20.5) / 22.5) * (0.9 + 0.07 * math.sin(math.atan2(z - 20, x - 41) * 5 + 1)), edge=4)
    k.litter(0.025)
    return finish(k)


def bottle_reef(k, bed, room, level):
    """What was alive when the cork went in, and still is."""
    rng = k.rng

    def put(x, y, z, block):
        if (x, y, z) in room and y < level and k.get(x, y, z) == 'water':
            k.set(x, y, z, block)
            return True
    for cx, cz, h, kind in ((9, 12, 4, 0), (12, 27, 5, 1), (20, 10, 3, 3), (24, 30, 4, 2), (33, 9, 4, 4), (36, 29, 3, 0), (43, 10, 3, 1), (7, 20, 3, 2), (42, 31, 2, 3), (29, 20, 1, 1)):
        base = round(bed(cx, cz))
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 3, cz + 4):
                d = math.hypot(x - cx, z - cz)
                for y in range(round(bed(x, z)) + 1, base + h + 1):
                    if d < 2.6 * (1 - (y - base) / (h + 2)) + 0.7 * math.sin(x * 2 + z * 3 + y):
                        put(x, y, z, {LIVE[kind] + '_block': 4, LIVE[(kind + 2) % 5] + '_block': 1})
    for x, y, z in sorted(room):
        if x < 48 and k.get(x, y, z) == 'water' and y == round(bed(x, z)) + 1 and y < level - 1:
            r = rng.random()
            if r < 0.10:
                put(x, y, z, 'seagrass')
            elif r < 0.14:
                put(x, y, z, 'sea_pickle[pickles=%d,waterlogged=true]' % rng.randint(2, 4))
            elif r < 0.17 and level - y > 3 and not (12 < x < 40 and 15 < z < 25):
                n = rng.randint(2, level - y - 1)
                for j in range(n):
                    put(x, y + j, z, 'kelp_plant' if j < n - 1 else 'kelp[age=25]')
            elif r < 0.22:
                put(x, y, z, LIVE[rng.randrange(5)] + '[waterlogged=true]')
    for x, y, z in sorted(room):
        under = k.get(x, y - 1, z) or ''
        if k.get(x, y, z) == 'water' and under.endswith('_coral_block') and rng.random() < 0.55:
            put(x, y, z, rng.choice(LIVE) + rng.choice(('_fan', '')) + '[waterlogged=true]')
    # A cave in the reef with somebody's savings in it.
    y = round(bed(30, 27)) + 1
    for x in range(27, 34):
        for z in range(25, 31):
            for yy in range(y - 1, y + 4):
                d = math.hypot((x - 30) / 3.2, (z - 28) / 2.8, (yy - y) / 3.4)
                if (x, yy, z) in room and d < 1:
                    k.set(x, yy, z, 'water' if d < 0.72 and yy >= y or z < 27 and yy >= y and abs(x - 30) < 2 else {'brain_coral_block': 2, 'horn_coral_block': 2, 'tube_coral_block': 1})
    k.set(30, y - 1, 28, 'sandstone').loot(30, y, 28, 'north').set(29, y, 28, 'sea_pickle[pickles=4,waterlogged=true]').set(29, y - 1, 28, 'sandstone')
    return k


def bottle_ship(k, cz, level):
    """The Patience again, twenty five long, afloat."""
    def half(x, y):
        t = (x - 14) / 24
        beam = 2.7 + 1.1 * math.sin(math.pi / 2 * min(1, t / 0.4)) if t < 0.6 else 3.8 * max(0, 1 - ((t - 0.6) / 0.42) ** 2.2) ** 0.6
        low = 8 + 4.5 * max(0, (t - 0.74) / 0.26) ** 2
        v = (y + 0.7 - low) / (14.5 - low)
        return None if v < 0 or t > 1 else beam * (1 - (1 - min(1, v)) ** 2.1) ** 0.5
    for x in range(14, 39):
        for y in range(8, 16 if x < 34 else 17):
            h = half(x, y)
            if h is None:
                continue
            for z in range(cz - 4, cz + 5):
                w = abs(z - cz)
                if w <= h + 0.25:
                    edge = w > h - 0.8 or x == 14 or half(x, y - 1) is None or w > (half(x, y - 1) or 0) + 0.25
                    if y < 14 or edge or y == 14:
                        k.set(x, y, z, DECK if y == 14 and not edge else SHEATH if y < 12 else 'blue_terracotta' if y == 13 else TAR if edge else 'air')
    for i in range(6):
        k.set(38 + i, 16 + i // 3, cz, SPAR + '[axis=x]')
    # The cabin at the stern.
    k.fill(14, 15, cz - 2, 19, 18, cz + 2, {'spruce_planks': 3, 'oak_planks': 1}).air(15, 15, cz - 1, 18, 17, cz + 1).fill(14, 18, cz - 3, 19, 18, cz + 3, 'dark_oak_slab[type=bottom]')
    k.door(19, 15, cz, 'east', 'dark_oak_door').set(14, 16, cz - 1, 'glass_pane').set(14, 16, cz + 1, 'glass_pane').set(17, 16, cz - 2, 'glass_pane').set(17, 16, cz + 2, 'glass_pane')
    k.bed(16, 15, cz - 1, 'west', 'blue').loot(15, 15, cz + 1, 'east').set(16, 15, cz + 1, 'spruce_slab[type=top]').set(16, 16, cz + 1, 'lantern').set(14, 19, cz, 'dark_oak_fence').set(14, 20, cz, 'lantern')
    # Two masts, clean sails. There is a little wind in here from when it was corked.
    for x, top, wide in ((23, 29, 6), (31, 28, 5)):
        k.fill(x, 9, cz, x, top, cz, POLE)
        for y1, y0, reach in ((21, 18, wide), (27, 23, wide - 2)):
            k.fill(x + 1, y1 + 1, cz - reach, x + 1, y1 + 1, cz + reach, SPAR + '[axis=z]')
            for y in range(y0, y1 + 1):
                for z in range(cz - reach, cz + reach + 1):
                    k.soft(x + (2 if y in (y0 + 1, y1 - 1) and abs(z - cz) < reach - 1 or abs(z - cz) < reach - 2 and y != y1 else 1), y, z, 'light_blue_wool' if y == y1 - 1 else 'white_wool')
    jib(k, (43, 18), (33, 26), (34, 18), {'white_wool': 1}, cz)
    for i in range(4):
        k.set(24 + i, 29 - (i > 1), cz, 'blue_wool')
    k.set(28, 15, cz - 2, 'barrel[facing=up]').set(28, 15, cz + 2, 'spruce_stairs[facing=south]').set(26, 15, cz - 2, 'spruce_trapdoor[facing=south,half=bottom,open=false]')
    for x in range(20, 34):
        for s in (-1, 1):
            h = half(x, 14)
            z = cz + s * round(h - 0.2)
            if s < 0 or not 25 <= x <= 27:
                k.set(x, 15, z, 'dark_oak_fence' if x % 4 else 'dark_oak_planks')
            else:
                k.set(x, 15, z, 'air')
    return k


def bottle_beach(k, cz, level):
    """The end of it, where the shoulder is: sand, a jetty to the ship, a chair for whoever is watching."""
    top = level + 1
    for x in range(24, 50):
        for z in range(cz + 5, cz + 8):
            k.set(x, top, z, DECK)
            if z in (cz + 5, cz + 7) and x % 5 == 4:
                for y in range(1, top + 2 if z == cz + 7 else top):
                    if (k.get(x, y, z) or 'glass') not in ('glass', 'light_blue_stained_glass'):
                        k.set(x, y, z, 'stripped_spruce_log[axis=y]')
    for x in range(25, 28):
        k.set(x, top + 1, cz + 4, 'spruce_slab[type=bottom]').set(x, top, cz + 4, 'spruce_planks')
    k.set(44, top + 2, cz + 7, 'lantern').set(29, top + 2, cz + 7, 'lantern')
    # The chair on legs, with a ladder.
    x, z = 47, cz - 5
    for a in (0, 2):
        for b in (0, 2):
            k.fill(x + a, top - 1, z + b, x + a, top + 3, z + b, 'stripped_birch_log[axis=y]')
    k.fill(x, top + 4, z, x + 2, top + 4, z + 2, 'birch_planks').chair(x + 1, top + 5, z + 1, 'west', 'birch_stairs').set(x, top + 5, z, 'birch_fence').set(x, top + 5, z + 2, 'birch_fence')
    for y in range(top + 1, top + 5):
        k.set(x + 3, y, z + 1, 'ladder[facing=east]')
        if y < top + 4:
            k.set(x + 2, y, z + 1, 'birch_planks')
    k.set(x + 1, top + 5, z, 'red_wool')
    umbrella(k, 53, top + 1, cz + 2, 4, 2, 'light_blue_wool', 'white_wool', tip='spruce_button[face=floor,facing=north]')
    k.set(52, top + 1, cz + 3, 'red_carpet').set(51, top + 1, cz + 3, 'red_carpet').set(52, top + 1, cz, 'yellow_carpet').set(51, top + 1, cz, 'yellow_carpet').chair(54, top + 1, cz - 2, 'west', 'birch_stairs').set(55, top + 1, cz + 3, 'water_cauldron[level=3]')
    k.loot(55, top + 1, cz - 3, 'west', kind='barrel')
    k.note(56, top + 1, cz - 1, 'Bathing Rota', 'One hour each. Bosun, six. Cook, seven. Mate, eight. Carpenter whenever he likes, it is his ship.', 'No splashing. There is only this much.', 'Whoever has been drinking it has been seen.', facing='west')
    return k


def bottle_cork(k, cy, cz):
    """The cork with a door through it, and the stair up to it with a bench for whoever is next."""
    floor = 13
    for x in range(64, 79):
        for y in range(cy - 7, cy + 8):
            for z in range(cz - 7, cz + 8):
                d = math.hypot(y - cy, z - cz)
                if d <= (4.6 if x < 73 else 5.4 if x < 78 else 5.0) + 0.2:
                    k.set(x, y, z, CORK)
    for x in range(50, 79):
        for y in range(floor, cy + 5):
            for z in range(cz - 3, cz + 4):
                d = math.hypot(y - cy, z - cz)
                if x < 64 and d <= 4.7 and x > 56 and y == floor:
                    k.set(x, y, z, DECK)
                elif x >= 64 and abs(z - cz) < 2 and y <= floor + 3:
                    k.set(x, y, z, 'air' if y > floor else DECK)
    k.fill(78, floor + 3, cz - 1, 78, floor + 3, cz + 1, 'dark_oak_planks').set(78, floor + 1, cz - 1, 'dark_oak_planks').set(78, floor + 2, cz - 1, 'dark_oak_planks').door(78, floor + 1, cz, 'east', 'spruce_door').door(78, floor + 1, cz + 1, 'east', 'spruce_door')
    k.set(71, floor + 3, cz, 'lantern[hanging=true]')
    # The landing and twelve steps along the front of the neck.
    k.fill(79, floor, cz - 2, 82, floor, cz + 3, DECK)
    for i in range(12):
        z, y = cz + 4 + i, floor - i
        k.fill(79, y, z, 81, y, z, 'spruce_stairs[facing=north]')
        if y > 1:
            k.fill(79, y - 1, z, 81, y - 1, z, 'spruce_stairs[facing=south,half=top]')
        for x in (78, 82):
            k.set(x, y, z, 'dark_oak_planks').set(x, y + 1, z, 'spruce_fence')
            if i in (3, 7, 10):
                k.fill(x, 1, z, x, y - 1, z, 'stripped_spruce_log[axis=y]')
    k.fill(79, 1, cz + 16, 81, 1, cz + 16, 'spruce_stairs[facing=north]')
    for x, z in ((79, cz - 2), (82, cz - 2), (82, cz + 3), (79, cz + 3)):
        k.fill(x, 1, z, x, floor - 1, z, 'stripped_spruce_log[axis=y]')
    k.line((82, 2, cz - 2), (82, floor - 2, cz + 3), 'spruce_fence').line((79, 2, cz - 2), (82, floor - 3, cz - 2), 'spruce_fence')
    for z in range(cz - 2, cz + 4):
        k.set(82, floor + 1, z, 'spruce_fence')
    k.fill(79, floor + 1, cz - 2, 82, floor + 1, cz - 2, 'spruce_fence').set(82, floor + 2, cz - 2, 'lantern').set(82, floor + 2, cz + 3, 'lantern')
    # Next, and the one after.
    k.bench(76, 1, cz + 13, 'south', 5, 'spruce_stairs').set(74, 2, cz + 13, 'air').set(71, 1, cz + 13, 'barrel[facing=up]').set(71, 2, cz + 13, 'light_blue_carpet').set(77, 1, cz + 13, 'water_cauldron[level=1]')
    k.note(77, 1, cz + 17, 'The Last of It', 'This is the sea. There was more of it.', 'Shut the door after you. It dries out.', facing='south')
    return k


def draw(c):
    wreck(c)
    lighthouse(c)
    station(c)
    whale(c)
    bottle(c)
