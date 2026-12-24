"""The four places of the Hanging Sea (C3), where the ocean is the sky, rain climbs and boats fall upwards.

The Fallen Hull is a ship that came back down mast first and stands on its deck with its keel in the air. The Launch Quay is a slipway that
climbs. The Tackle House is a shop with a fishing rod for a chimney. The Angler's Mouth is a jaw with a floor in it.
"""

import math

from craft import Craft, DIRS, RIGHT

SIX = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
SILT = {'cc:tide_silt': 7, 'cc:wrack_stone': 1, 'gravel': 1}
ROCK = {'cc:wrack_stone': 6, 'polished_deepslate': 1, 'cc:tide_silt': 1}
TAR = {'cc:hull_timber': 6, 'dark_oak_planks': 2}
DECK = {'spruce_planks': 6, 'cc:hull_timber': 1, 'stripped_spruce_wood': 1}
COPPER = {'waxed_weathered_cut_copper': 5, 'waxed_oxidized_cut_copper': 5, 'waxed_weathered_copper': 1, 'waxed_exposed_cut_copper': 1}
CARGO = {'barrel[facing=up]': 3, 'barrel[facing=east]': 2, 'spruce_planks': 3, 'hay_block[axis=y]': 1, 'brown_wool': 1, 'cc:hull_timber': 2}
NEW = {'oak_planks': 5, 'stripped_oak_wood': 1, 'birch_planks': 1}
NEW_COPPER = {'waxed_cut_copper': 5, 'waxed_copper_block': 1, 'waxed_exposed_cut_copper': 1}
BONE = {'bone_block[axis=y]': 11, 'calcite': 2}
STAIN = {'bone_block[axis=y]': 5, 'dripstone_block': 3, 'cc:wrack_stone': 1}
STONE = {'prismarine_bricks': 4, 'cc:wrack_stone': 4, 'dark_prismarine': 1}


class Mason(Craft):
    """Craft that takes a place between two blocks for the nearest one."""

    def fill(self, x0, y0, z0, x1, y1, z1, block):
        return super().fill(*(int(round(v)) for v in (x0, y0, z0, x1, y1, z1)), block)

    def flight(self, *a, **b):
        super().flight(*a, **b)
        return self


def tidy(k):
    """Takes away whatever hangs in the air with nothing between it and the ground, such as a crumb a breach left."""
    grid = k.b.grid
    seen = {p for p, role in grid.items() if role != 'air' and p[1] <= 0}
    todo = list(seen)
    while todo:
        x, y, z = todo.pop()
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for d in (-1, 0, 1):
                    q = (x + a, y + b, z + d)
                    if q not in seen and grid.get(q, 'air') != 'air':
                        seen.add(q)
                        todo.append(q)
    for p in [p for p, role in grid.items() if role != 'air' and p not in seen]:
        grid[p] = 'air'
    return k


def cells(box, inside):
    """Every cell of a box for which inside(x, y, z) holds."""
    x0, y0, z0, x1, y1, z1 = box
    return {(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in range(z0, z1 + 1) if inside(x, y, z)}


def shell(body):
    return {(x, y, z) for x, y, z in body if any((x + a, y + b, z + d) not in body for a, b, d in SIX)}


def bezier(a, b, c, d, n):
    for i in range(n + 1):
        t = i / n
        s = 1 - t
        yield t, tuple(s ** 3 * a[j] + 3 * s * s * t * b[j] + 3 * s * t * t * c[j] + t ** 3 * d[j] for j in range(3))


def dinghy(k, cx, y, cz, axis='x', long=5, wood=None, up=False, rim='white_concrete'):
    """A rowing boat 2 * long + 1 from end to end. up turns it keel to the sky, the way boats lie in this place. Its painted rim is at y."""
    wood, d = wood or 'spruce_planks', 1 if up else -1
    half = 'bottom' if up else 'top'

    def put(a, h, b, block):
        x, z = (cx + a, cz + b) if axis == 'x' else (cx + b, cz + a)
        k.set(x, y + h * d, z, block)
    out = {'x': ('north', 'south'), 'z': ('west', 'east')}[axis]
    ends = {'x': ('west', 'east'), 'z': ('north', 'south')}[axis]
    for a in range(-long, long + 1):
        w = 2 if abs(a) < long - 1 else 1 if abs(a) == long - 1 else 0
        for b in range(-w, w + 1):
            if abs(b) == w or w == 0:
                put(a, 0, b, rim)
                put(a, 1, b, wood)
                if w == 2:
                    put(a, 2, b, 'spruce_stairs[facing=%s,half=%s]' % (out[1] if b < 0 else out[0], half))
                elif w == 1:
                    put(a, 2, b, 'spruce_slab[type=%s]' % half)
            else:
                put(a, 2, b, 'stripped_dark_oak_log[axis=%s]' % axis if b == 0 else wood)
        if w == 0:
            put(a, 2, 0, 'spruce_stairs[facing=%s,half=%s]' % (ends[1] if a < 0 else ends[0], half))
    for a in (-2, 1):
        for b in (-1, 0, 1):
            put(a, 1, b, 'spruce_slab[type=%s]' % half)
    return k


def reclad(k, old, pick):
    """Changes the kind of some blocks and keeps the way they lie. pick(x, y, z) names the new kind, or None to leave one."""
    for at, role in list(k.b.grid.items()):
        name, _, state = k.b.palette[role].partition('[')
        if name == 'minecraft:' + old:
            new = pick(*at)
            if new:
                k.set(*at, new + ('[' + state if state else ''))
    return k


def spool(k, x, y, z, r, axis, line, wide=1):
    """A drum of line that stands on its rims."""
    for w in range(wide + 2):
        rim = w in (0, wide + 1)
        for u in range(-r, r + 1):
            for v in range(-r, r + 1):
                d = math.hypot(u, v)
                if d <= (r if rim else r - 0.8) + 0.3:
                    at = (x + w, y + r + v, z + u) if axis == 'x' else (x + u, y + r + v, z + w)
                    k.set(*at, 'stripped_dark_oak_log[axis=%s]' % axis if d < 0.5 else 'spruce_planks' if rim else line)
    return k


# the ship that came down

def fallen_hull(c):
    k = Mason(c.build('hangingsea_fallen_hull', (60, 41, 38), 'a ship that went up with its crew and came down in the bed without them. It fell mast first, so it stands on its deck with its keel in '
                      'the air and its own mast run through it, the cargo is where the ceiling was and the log says nobody minded the weather'))
    A, B, M = 7, 50, 18.5

    def deck(x):
        return 8 + round((x - A) * 4 / (B - A))

    def beam(x):
        t = (x - A) / (B - A)
        return 8.9 * (1 - ((t - 0.5) / 0.5) ** 2.6) if t > 0.5 else 8.9 * (1 - 0.2 * ((0.5 - t) / 0.5) ** 2)

    def depth(x):
        t = (x - A) / (B - A)
        return 13.4 * (1 - 0.5 * ((t - 0.7) / 0.3) ** 2) if t > 0.7 else 13.4 * (1 - 0.16 * max(0, (0.3 - t) / 0.3) ** 2)

    def inside(x, y, z):
        if not A <= x <= B:
            return False
        u = (y - deck(x)) / depth(x)
        return 0 <= u <= 1 and abs(z - M) <= max(0.6, beam(x) * (1 - u ** 2.5) ** 0.6)

    body = cells((A, 8, 8, B, 28, 29), inside)
    skin = shell(body)
    # The bed it came down on: silt thrown up along both sides and a rock under the bow.
    k.ground(SILT, edge=6)
    for x, z, r, h in ((14, 6, 6, 3), (27, 5, 7, 3), (41, 6, 6, 4), (12, 32, 6, 3), (52, 28, 6, 4), (4, 19, 4, 3)):
        k.mound(x, z, r, h, SILT, rough=0.8)
    for x, y, z in sorted(cells((40, 0, 9, 58, 14, 28), lambda x, y, z: math.dist((x, y * 0.85, z), (50, 3, 18.5)) < 7.6 + 1.3 * math.sin(x * 1.7 + z) * math.cos(y * 1.3 + z * 0.8))):
        if (x, y, z) not in body and y <= deck(min(B, x)):
            k.set(x, y, z, ROCK)
    # The hull: tarred strakes at the deck, a white line and the copper bottom that is the top now.
    for x, y, z in sorted(body):
        u = (y - deck(x)) / depth(x)
        if y == deck(x):
            k.set(x, y, z, DECK)
        elif (x, y, z) in skin:
            k.set(x, y, z, 'stripped_dark_oak_wood' if y == deck(x) + 1 else {'white_concrete': 3, 'calcite': 2} if y == deck(x) + 6 else TAR if y < deck(x) + 6 else COPPER)
        else:
            k.set(x, y, z, 'air')
    crown = {x: max(y for y in range(8, 29) if (x, y, 18) in body) for x in range(A, B + 1)}
    for x in range(A, B + 1):
        for z in (18, 19):
            k.fill(x, min(crown[x], crown[max(A, x - 1)], crown[min(B, x + 1)]) + 1, z, x, crown[x] + 1, z, 'stripped_dark_oak_log[axis=x]')
            k.set(x, crown[x] - 1, z, 'stripped_dark_oak_log[axis=x]')
    # Ribs inside, and deck beams and the bulwark that hang under the deck.
    for x in range(A + 2, B - 1, 4):
        for x_, y, z in sorted(p for p in body if p[0] == x and p not in skin and p[1] > deck(x)):
            if any((x, y + b, z + d) in skin for b, d in ((1, 0), (0, 1), (0, -1))):
                k.set(x, y, z, 'stripped_dark_oak_wood')
        w = int(beam(x))
        k.fill(x, deck(x) - 1, 19 - w, x, deck(x) - 1, 18 + w, 'stripped_dark_oak_log[axis=z]')
    for x in range(A + 1, B):
        w = round(beam(x) - 0.5)
        for z in (18 - w, 19 + w):
            k.set(x, deck(x) - 1, z, TAR)
            if x % 5:
                k.set(x, deck(x) - 2, z, 'dark_oak_stairs[facing=%s,half=top]' % ('south' if z < M else 'north') if x % 5 != 3 else TAR)
    # Ports along the side, some with their lids hanging, and a carved frame on the stern.
    for x in range(A + 4, B - 6, 5):
        w = max(abs(z - M) for bx, y, z in skin if bx == x and y == deck(x) + 3)
        for side in (-1, 1):
            z = M + side * w
            for dx in (0, 1):
                if (x + dx, deck(x) + 3, z) in skin:
                    k.set(x + dx, deck(x) + 3, z, 'glass_pane').set(x + dx, deck(x) + 4, z, 'glass_pane')
                    if (x // 5) % 3:
                        k.set(x + dx, deck(x) + 5, z + side, 'spruce_trapdoor[facing=%s,half=bottom,open=false]' % ('south' if side > 0 else 'north'))
    for y in (10, 13, 17):
        for z in range(12, 26):
            if (A, y, z) in skin:
                k.set(A - 1, y, z, 'stripped_spruce_log[axis=z]' if y != 17 else 'dark_oak_stairs[facing=east,half=top]')
    for z in (13, 15, 22, 24):
        k.fill(A, 11, z, A, 12, z, 'glass_pane').fill(A, 14, z, A, 15, z, 'glass_pane')
    # The rudder stands up at the stern and the bowsprit points at the ground.
    for y in range(9, 25):
        far = 3 if y > 14 else 2
        k.fill(A - far, y, 18, A - 1, y, 19, 'waxed_oxidized_cut_copper' if y % 5 == 0 else TAR)
    k.line((B, 13, 18), (59, 7, 18), 'stripped_spruce_log[axis=x]').line((B, 13, 19), (59, 7, 19), 'stripped_spruce_log[axis=x]')
    k.line((58, 7, 18), (50, 9, 14), 'iron_chain[axis=x]')
    # The stern cabin, which took the weight. Its windows are the wrong way up and one of them is lit.
    glass = lambda out: lambda x, y, z, bay: k.window(x, y + 2, z, out, min(3, bay), 3, lintel='spruce_stairs')  # noqa: E731
    k.fill(9, 0, 12, 18, 0, 25, 'spruce_planks')
    k.wall(8, 12, 8, 25, 1, 7, 'west', TAR, pier='stripped_spruce_wood', every=4, course='spruce_stairs', window=glass('west'))
    k.wall(8, 11, 18, 11, 1, 7, 'north', TAR, pier='stripped_spruce_wood', every=5, course='spruce_stairs', window=glass('north'))
    k.wall(8, 26, 18, 26, 1, 7, 'south', TAR, pier='stripped_spruce_wood', every=5, course='spruce_stairs', window=glass('south'))
    k.wall(18, 12, 18, 25, 1, 8, 'east', TAR)
    k.arch(18, 1, 18, 'east', 2, 4, trim='stripped_spruce_wood')
    k.air(9, 1, 12, 17, 7, 25)
    # In it: the table is bolted to the floor, so it is overhead. What was not bolted is down here.
    for x in range(11, 15):
        k.set(x, 7, 18, 'dark_oak_fence').set(x, 7, 19, 'dark_oak_fence').set(x, 6, 18, 'dark_oak_slab[type=top]').set(x, 6, 19, 'dark_oak_slab[type=top]')
        k.set(x, 7, 16, 'dark_oak_stairs[facing=north,half=top]').set(x, 7, 21, 'dark_oak_stairs[facing=south,half=top]')
    k.set(16, deck(16) - 1, 18, 'lantern[hanging=true]').set(10, 7, 14, 'lantern[hanging=true]').set(10, 7, 23, 'lantern[hanging=true]')
    k.rug(10, 16, 14, 21, 1, 'blue', 'white')
    k.bed(10, 1, 24, 'east', 'blue').shelves(12, 1, 12, 'south', 5, 2, gaps=0.5, extra=('decorated_pot', 'air')).desk(9, 1, 20, 'east', 3, 'spruce', ('candle[candles=2,lit=true]', 'decorated_pot'))
    k.chair(15, 1, 24, 'west', 'dark_oak_stairs').set(16, 1, 13, 'decorated_pot').set(17, 1, 24, 'cartography_table').set(17, 1, 22, 'barrel[facing=west]')
    k.loot(14, 1, 25, 'north')
    k.note(12, 1, 18, 'Log, last page', 'Day 1. We had been told the sea was above us. We took it as a figure of speech and then we took the ship up to see.',
           'Day 4. The keel touches it. It is like pushing a spoon into a pond from underneath. The captain says one more day. The captain has said that for a while.',
           'Day 9. Everything loose has gone to the ceiling. We have laid the table up there. It seats more.', facing='east')
    # The mast went through the deck, through the hold and out of the bottom.
    k.breach(36, deck(35), 18, 2.7).breach(36, 25, 18, 3.3)
    k.fill(35, 0, 18, 36, 38, 19, 'stripped_spruce_log[axis=y]')
    for y in (4, 14, 22, 30):
        k.ring(35, y, 18, 36, y, 19, 'waxed_weathered_cut_copper')
    k.fill(31, deck(33), 16, 33, deck(33), 21, DECK).fill(34, deck(33), 19, 34, deck(33), 21, DECK).fill(34, deck(33), 15, 34, deck(33), 17, DECK)
    # A yard still crosses it under the deck with what is left of a sail.
    k.fill(37, 6, 4, 37, 6, 33, 'stripped_spruce_log[axis=z]')
    for z in range(5, 33):
        if not 15 <= z <= 22:
            for y in range(5, max(0, 5 - k.rng.randint(1, 5)), -1):
                k.set(37, y, z, {'white_wool': 5, 'light_gray_wool': 2})
    # The foremast snapped. The rest of it lies where it landed with the basket still on.
    k.fill(45, 7, 18, 45, deck(45) - 1, 18, 'stripped_spruce_log[axis=y]').set(45, 6, 18, 'spruce_fence')
    k.line((41, 1, 26), (55, 2, 34), 'stripped_spruce_log[axis=x]')
    for a in range(8):
        k.set(53 + 1.6 * math.cos(a * math.pi / 4), 2 + 1.7 * math.sin(a * math.pi / 4), 33, 'dark_oak_planks')
    for x in range(39, 50):
        for z in range(28, 35):
            if k.rng.random() < 0.72 - abs(x - 44) * 0.06 and k.get(x, 0, z):
                k.soft(x, 1, z, {'white_carpet': 4, 'light_gray_carpet': 1})
    # The main hatch. The cargo came out of it like sand out of a boot, and somebody has laid planks up the heap.
    k.air(20, 7, 16, 30, 11, 21)
    for x in range(20, 32):
        for z in range(12, 26):
            off = 0 if 17 <= z <= 20 else min(abs(z - 17), abs(z - 20))
            h = round((31 - x) * 0.85 - off * 1.5 + k.rng.uniform(-0.6, 0.9))
            if off and h > 0:
                k.fill(x, 1, z, x, min(h, 6 if 16 <= z <= 21 else 5), z, 'air')
                for y in range(1, min(h, 7) + 1):
                    if k.empty(x, y, z):
                        k.set(x, y, z, CARGO)
    k.flight(29, 1, 20, 'west', 9, 4, 'spruce_stairs', under=CARGO)
    k.fill(19, 9, 16, 19, 9, 21, 'stripped_dark_oak_log[axis=z]').fill(31, 11, 16, 31, 11, 21, 'stripped_dark_oak_log[axis=z]')
    for z in (15, 22):
        for x in range(19, 32):
            k.set(x, deck(x), z, 'stripped_dark_oak_log[axis=x]').set(x, deck(x) + 1, z, 'spruce_fence' if x < 31 else 'air')
    k.fill(19, 10, 16, 19, 13, 21, 'air')
    # The hold. The ship leans to the stern, so everything loose has slid there. The salvage crew made its camp further up.
    for x in range(9, 15):
        for z in range(12, 26):
            h = round((15 - x) * 0.62 - abs(z - M) * 0.1 + k.rng.uniform(-0.8, 0.8))
            for y in range(h):
                if (x, deck(x) + 1 + y, z) in body and (x, deck(x) + 1 + y, z) not in skin:
                    k.soft(x, deck(x) + 1 + y, z, CARGO)
    k.table(26, 11, 24, 3, 1, 'spruce', ('candle[candles=3,lit=true]',)).chair(26, 11, 23, 'south').chair(28, 11, 23, 'south')
    k.bed(23, 10, 12, 'west', 'light_gray').bed(27, 11, 12, 'west', 'light_gray').set(29, 11, 12, 'crafting_table').set(24, 11, 12, 'lantern')
    k.stove(23, 10, 25, 'north', 0, 'blast_furnace').set(22, 10, 25, 'barrel[facing=up]')
    # The deck that was under everybody's feet is a gallery now, with the mess table hanging from it.
    P = 17
    for x, y, z in sorted(p for p in body if p[1] == P and p not in skin and 33 <= p[0] <= 46):
        k.set(x, y, z, 'stripped_dark_oak_log[axis=z]' if x in (33, 46) else DECK)
        if x == 33 and z not in (17, 18, 19, 20):
            k.set(x, y + 1, z, 'spruce_fence')
    for x in range(39, 45):
        for z in (17, 20):
            k.set(x, P - 1, z, 'spruce_fence').set(x, P - 2, z, 'spruce_slab[type=top]').set(x, P - 2, z + (1 if z == 17 else -1), 'spruce_slab[type=top]')
        k.set(x, P - 1, 15, 'spruce_stairs[facing=north,half=top]').set(x, P - 1, 22, 'spruce_stairs[facing=south,half=top]')
    k.fill(37, 11, 15, 39, 11, 22, DECK)
    for i, x in enumerate(range(38, 45)):
        for z in (18, 19):
            k.set(x, 12, z, 'spruce_fence' if x in (38, 44) else 'air').set(x, 13, z, 'air')
            k.set(x, 12, z, 'dark_oak_slab[type=top]' if x not in (38, 44) else 'dark_oak_stairs[facing=%s,half=top]' % ('west' if x == 38 else 'east'))
            k.set(x, 13, z, 'candle[candles=3,lit=false]' if x == 41 and z == 18 else 'decorated_pot' if x == 43 and z == 19 else 'flower_pot')
        k.set(x, 12, 17, 'spruce_stairs[facing=north]').set(x, 12, 20, 'spruce_stairs[facing=south]')
    for x, z in ((40, 15), (43, 23), (39, 23)):
        k.set(x, 12, z, 'barrel[facing=up]')
    spool(k, 29, deck(30) + 1, 24, 1, 'x', 'brown_wool', 1)
    k.fill(31, 11, 24, 31, 11, 25, 'white_wool').set(31, 12, 24, 'light_gray_wool')
    for x, y, z in ((35, 16, 13), (35, 16, 24), (43, 16, 14), (43, 16, 23), (28, 22, 18), (20, 20, 19)):
        k.soft(x, y, z, 'lantern[hanging=true]')
    for x in (38, 41, 44):
        k.bed(x, P + 1, 14, 'north', 'blue') if (x, P + 1, 12) in body else None
    k.set(45, P + 1, 18, 'lantern').set(45, P + 1, 20, 'decorated_pot').set(44, P + 1, 22, 'barrel[facing=up]')
    k.loot(45, P + 1, 19, 'west', kind='barrel')
    for x, y, z in ((49, 13, 18), (49, 13, 19), (49, 14, 18)):
        k.set(x, y, z, 'ochre_froglight')
    # Holes that the fall made, and what grew on the bottom.
    k.breach(27, 17, 27, 2.6).breach(15, 18, 10, 2.2).breach(44, 19, 26, 1.8)
    for x, y, z in sorted(skin):
        if y > deck(x) + 7 and (x, y + 1, z) not in body and not k.empty(x, y, z) and k.rng.random() < 0.05:
            k.set(x, y, z, 'cc:glim_coral')
    # Up the mast and out on the keel.
    k.ladder(34, 18, 1, 28, 'west')
    k.set(34, P, 18, 'ladder[facing=west]')
    k.disc(35.5, 27, 18.5, 3.2, DECK).set(34, 27, 18, 'ladder[facing=west]')
    for x, z in ((33, 16), (38, 16), (33, 21), (38, 21)):
        for y in range(26, 20, -1):
            if not k.empty(x, y, z):
                break
            k.set(x, y, z, 'spruce_fence')
    for x in range(31, 41):
        for z in range(14, 24):
            d = math.hypot(x - 35.5, z - 18.5)
            if k.get(x, 27, z) and d > 2.6:
                k.set(x, 28, z, 'spruce_fence')
    k.fill(35, 18, 18, 36, 38, 19, 'stripped_spruce_log[axis=y]')
    k.set(37, 28, 17, 'lantern').loot(37, 28, 20, 'west', kind='barrel')
    k.note(33, 28, 19, 'Salvage slip', 'Hull 31. Came down by itself in the night. Nobody aboard. The table was laid for fourteen on the ceiling and there was soup in two of the bowls.',
           'We sat up here until morning in case anybody else was coming down. At about four a boot came down.', facing='east')
    for i, w in enumerate((5, 5, 4, 3)):
        k.fill(37, 37 - i, 18, 36 + w, 37 - i, 18, 'red_wool' if i % 2 else 'white_wool')
    k.set(35, 39, 18, 'lantern').set(36, 39, 19, 'lightning_rod')
    # The anchor they threw out to stop themselves.
    k.fill(55, 2, 6, 55, 10, 6, 'polished_deepslate').fill(55, 9, 4, 55, 9, 8, 'polished_deepslate')
    for a in range(200, 341, 10):
        k.set(55, 7.5 + 5 * math.sin(math.radians(a)), 6 + 4.4 * math.cos(math.radians(a)), 'polished_deepslate')
    k.set(55, 7, 1, 'polished_deepslate').set(55, 7, 11, 'polished_deepslate').cable((55, 11, 6), (49, 11, 14), 1, 'iron_chain[axis=y]')
    k.path([(32, 37), (31, 30), (31, 23)], 3, {'gravel': 2, 'cc:wrack_stone': 1}).path([(0, 34), (10, 30), (24, 29), (31, 24)], 2, {'gravel': 2, 'cc:wrack_stone': 1})
    k.lamp(28, 1, 33, 4, 'dark_oak_fence', arm='east').crates(22, 1, 32, 6)
    k.rock(3, 1, 8, 2.4, ROCK).rock(20, 1, 34, 1.8, ROCK).rock(36, 1, 3, 2, ROCK)
    k.scatter(0, 0, 59, 37, 1, {'cc:glim_coral': 1, 'spruce_slab[type=bottom]': 1, 'dead_bush': 2, 'barrel[facing=north]': 1}, 0.012, on=('tide_silt',))
    return tidy(k).done()


# the slipway that climbs

def launch_quay(c):
    k = Mason(c.build('hangingsea_launch_quay', (60, 48, 44), 'where the boats were put into the rain: a slipway that climbs instead of sinking, a hull half planked on the way up it, a crane, a rope store and a '
                      'board that lists the sailings and has no column for coming back'))
    M = 20.5
    POST = 'stripped_spruce_log[axis=y]'

    def way(x):
        return 1 + 0.75 * max(0, x - 6) ** 2 / 40 if x <= 26 else 8.5 + 0.75 * (x - 26)

    k.ground(SILT, edge=6)
    k.path([(2, 20), (12, 31), (30, 31), (44, 30), (54, 30)], 4, {'cc:wrack_stone': 3, 'gravel': 2, 'cc:tide_silt': 1})
    k.fill(6, 0, 13, 50, 0, 28, {'cc:wrack_stone': 4, 'prismarine_bricks': 1, 'cc:tide_silt': 2, 'gravel': 1})
    # The trestle: bents of three posts tied across and along.
    for x in range(14, 51, 6):
        top = int(way(x)) - 1
        for z in (14, 20, 21, 27):
            k.fill(x, 0, z, x, top, z, POST)
        for y in range(5, top, 6):
            k.fill(x, y, 13, x, y, 28, 'stripped_spruce_log[axis=z]')
        for y in range(0, top - 5, 6):
            k.line((x, y + 1, 15), (x, y + 6, 20), 'stripped_spruce_wood').line((x, y + 1, 26), (x, y + 6, 21), 'stripped_spruce_wood')
    for y in (11, 17):
        x = next(x for x in range(6, 51) if way(x) > y + 1)
        for z in (14, 27):
            k.fill(x, y, z, 50, y, z, 'stripped_spruce_log[axis=x]')
    # The ways: sleepers, two greased rails and a gutter of planks between them.
    for x in range(6, 52):
        y = int(way(x))
        if x % 3 == 0:
            k.fill(x, y - 1, 12, x, y - 1, 29, 'stripped_dark_oak_log[axis=z]')
        for z in (16, 17, 24, 25):
            k.set(x, y, z, 'dark_oak_planks').set(x, y - 1, z, TAR)
        for z in range(18, 24):
            if k.rng.random() < 0.85:
                k.soft(x, y - 1, z, TAR)
    # The hull on them, bow to the sky. The stern half is planked. The rest is ribs with the light coming through.
    ox, oy, L = 21.0, way(21) + 1.6, 31.0

    def local(x, y):
        return (x - ox) * 0.8 + (y - oy) * 0.6, -(x - ox) * 0.6 + (y - oy) * 0.8

    def half(s):
        t = s / L
        return 6.2 * (1 - ((t - 0.45) / 0.55) ** 2.4) if t > 0.45 else 6.2 * (1 - 0.35 * ((0.45 - t) / 0.45) ** 2)

    def hull(x, y, z, over=0):
        s, h = local(x, y)
        if not 0 <= s <= L:
            return False
        low = 6.5 * max(0, (s / L - 0.72) / 0.28) ** 2
        high = 7.2 + 3.2 * max(0, (s / L - 0.6) / 0.4) ** 2 + 2.4 * max(0, (0.25 - s / L) / 0.25)
        if not low <= h <= high + over:
            return False
        return abs(z - M) <= max(0.6, half(s) * min(1, (h - low) / (high - low) + 0.08) ** 0.42)

    body = cells((16, 1, 12, 58, 46, 29), lambda x, y, z: hull(x, y, z, 3))
    skin = shell(body)
    for x, y, z in sorted(skin):
        if not hull(x, y, z):
            continue
        s, h = local(x, y)
        keel = abs(z - M) < 1 and (x, y - 1, z) not in body
        rib = x % 3 == 0
        if keel:
            k.set(x, y, z, 'stripped_dark_oak_wood')
        elif s < 14.5 + 2 * math.sin(h * 1.9 + z):
            k.set(x, y, z, 'white_concrete' if 5.4 < h < 6.3 else NEW_COPPER if h < 2.9 else NEW)
        elif rib:
            k.set(x, y, z, 'stripped_birch_wood')
        elif 5.6 < h < 6.5 or h < 1.5 and s < 24:
            k.set(x, y, z, 'oak_planks')
    for x, y, z in sorted(body - skin):
        s, h = local(x, y)
        if x % 3 == 0 and 5.2 < h < 6.2 and s < L - 5:
            k.set(x, y, z, 'stripped_birch_log[axis=z]')
    # Shores that hold it up, and the dog shore at its heel that nobody has knocked out.
    for x in range(26, 45, 6):
        y = int(way(x))
        for z0, z1 in ((13, 15), (28, 26)):
            k.line((x, y, z0), (x - 1, y + 5, z1), 'stripped_spruce_wood')
    k.fill(18, 5, 18, 19, 8, 23, 'stripped_dark_oak_wood').set(18, 9, 20, 'red_wool').set(18, 9, 21, 'red_wool')
    # The walk up the side: three planks wide with a rail, and a stage at the top.
    for x in range(7, 50):
        y, was = int(way(x)), int(way(x - 1))
        for z in range(8, 13):
            edge = z in (8, 12)
            k.set(x, y, z, 'dark_oak_planks' if edge else 'spruce_stairs[facing=east]' if y > was else 'spruce_planks')
            if y > 1:
                k.set(x, y - 1, z, 'dark_oak_planks' if edge else 'spruce_slab[type=top]')
            if edge and (y > 2 or z == 8):
                k.set(x, y + 1, z, 'spruce_fence').soft(x, y + 2, z, 'lantern' if x % 8 == 0 else 'air')
        if x % 6 == 2 and y > 2:
            for z in (8, 12):
                k.fill(x, 0, z, x, y - 2, z, POST)
            for yy in range(4, y - 2, 6):
                k.fill(x, yy, 8, x, yy, 12, 'stripped_spruce_log[axis=z]')
    T = int(way(49))
    k.fill(49, T, 5, 57, T, 15, 'spruce_planks').ring(49, T, 5, 57, T, 15, 'dark_oak_planks')
    k.fill(49, T, 9, 49, T, 11, 'spruce_planks')
    for x, z in ((49, 5), (57, 5), (57, 15), (53, 5), (57, 10)):
        k.fill(x, 0, z, x, T - 1, z, POST)
    for y in range(5, T, 7):
        k.fill(49, y, 5, 57, y, 5, 'stripped_spruce_log[axis=x]').fill(57, y, 5, 57, y, 15, 'stripped_spruce_log[axis=z]')
        k.line((50, y + 1, 5), (56, y + 6, 5), 'stripped_spruce_wood')
        k.line((57, y + 1, 6), (57, y + 6, 14), 'stripped_spruce_wood')
    for x in range(49, 58):
        for z in (5, 15):
            k.set(x, T + 1, z, 'spruce_fence')
    k.fill(57, T + 1, 5, 57, T + 1, 15, 'spruce_fence').fill(49, T + 1, 5, 49, T + 1, 8, 'spruce_fence').fill(49, T + 1, 12, 49, T + 1, 15, 'spruce_fence')
    for x, z in ((49, 5), (57, 5), (57, 15), (49, 15)):
        k.fill(x, T + 1, z, x, T + 5, z, 'dark_oak_fence').set(x, T + 6, z, 'lantern')
    for i, x in enumerate(range(50, 57)):
        k.set(x, T + 5 - (1 if 1 < i < 5 else 0), 5, ('red_wool', 'white_wool', 'blue_wool')[i % 3])
    k.table(52, T + 1, 7, 3, 1, 'birch', ('candle[candles=1,lit=false]', 'flower_pot')).bench(51, T + 1, 13, 'north', 1).chair(53, T + 1, 13, 'north', 'birch_stairs').chair(55, T + 1, 13, 'north', 'birch_stairs')
    k.rug(51, 9, 55, 11, T + 1, 'blue')
    k.loot(56, T + 1, 6, 'west')
    # The bottle, on its string. It was thrown and it went up, and it is still going to come back.
    k.fill(52, T + 4, 15, 52, T + 4, 18, 'dark_oak_fence').fill(52, T + 3, 18, 52, T + 3, 18, 'iron_chain[axis=y]').set(52, T + 2, 18, 'green_stained_glass').set(52, T + 1, 18, 'green_stained_glass')
    k.fill(52, T + 1, 15, 52, T + 4, 15, 'dark_oak_fence')
    # The rain well past the end of the ways. The rain in it climbs in threads.
    wx, wz = 53, 22
    k.disc(wx, 0, wz, 6, STONE).disc(wx, 0, wz, 4, {'light_blue_stained_glass': 3, 'blue_ice': 1})
    k.disc(wx, 1, wz, 5, STONE, inner=5)
    for a in range(16):
        k.set(wx + 5 * math.cos(a * math.tau / 16), 2, wz + 5 * math.sin(a * math.tau / 16), 'prismarine_brick_slab[type=bottom]' if a % 2 else 'dark_prismarine')
    for a in range(4):
        x, z = wx + 5 * math.cos((a + 0.5) * math.tau / 4), wz + 5 * math.sin((a + 0.5) * math.tau / 4)
        k.fill(x, 1, z, x, 4, z, 'dark_prismarine').set(x, 5, z, 'sea_lantern')
    for i, (dx, dz) in enumerate(((0, 0), (2, 1), (-1, 2), (1, -2), (3, -1), (-2, 3), (1, 3), (3, 2), (-1, -3), (0, -4), (2, -3), (4, 1), (-3, 1), (0, 4), (-2, -1), (3, -3), (-3, -2), (1, 1), (2, 4), (-1, 0), (4, -1), (0, 2), (-2, 1), (2, -1), (1, -4), (-4, 0))):
        k.fill(wx + dx, 1, wz + dz, wx + dx, min(47, 12 + (i * 17) % 37), wz + dz, 'light_blue_stained_glass_pane')
    # The store under the ways: rope below, the drawing floor above.
    wall = {'prismarine_bricks': 3, 'cc:wrack_stone': 5, 'polished_deepslate': 1}
    k.fill(33, 0, 14, 47, 0, 28, 'polished_deepslate').air(33, 1, 14, 47, 12, 28)
    pane = lambda out, y: lambda x, _, z, bay: k.window(x, y, z, out, 2, 3 if y > 6 else 2, sill='dark_oak_stairs')  # noqa: E731
    for x0, z0, x1, z1, out in ((33, 28, 47, 28, 'south'), (33, 14, 47, 14, 'north'), (33, 14, 33, 28, 'west'), (47, 14, 47, 28, 'east')):
        k.wall(x0, z0, x1, z1, 1, 5, out, wall, pier='dark_prismarine', every=5, plinth='cc:wrack_stone', window=None if out == 'south' else pane(out, 3))
        k.wall(x0, z0, x1, z1, 6, 7, out, TAR, pier=POST, every=5, window=pane(out, 8), cornice='dark_oak_stairs')
    k.fill(33, 13, 14, 47, 13, 28, 'dark_oak_planks').ring(33, 13, 14, 47, 13, 28, 'dark_oak_slab[type=bottom]')
    k.fill(34, 6, 15, 46, 6, 27, 'birch_planks').beams(34, 16, 46, 26, 5, 'stripped_dark_oak_log', 5)
    k.arch(40, 1, 28, 'south', 4, 4, trim='dark_prismarine', stairs='prismarine_brick_stairs').air(38, 1, 29, 42, 3, 29)
    k.fill(38, 5, 29, 43, 5, 29, 'dark_oak_stairs[facing=north,half=top]')
    for x in (38, 44):
        k.fill(x, 1, 29, x, 6, 29, 'stripped_dark_oak_log[axis=y]').set(x, 4, 30, 'lantern[hanging=true]').set(x, 5, 30, 'dark_oak_fence')
    spool(k, 35, 1, 18, 2, 'x', 'white_wool', 1)
    spool(k, 35, 1, 23, 2, 'x', 'brown_wool', 2)
    spool(k, 41, 1, 16, 2, 'z', 'yellow_wool', 1)
    k.crates(44, 1, 24, 7).set(45, 1, 20, 'fletching_table').set(46, 1, 20, 'barrel[facing=west]').set(46, 2, 20, 'lantern').set(40, 4, 21, 'lantern[hanging=true]')
    k.fill(45, 1, 16, 46, 2, 17, 'brown_wool').set(46, 3, 17, 'white_wool')
    k.loot(46, 1, 22, 'west', kind='barrel')
    k.flight(34, 1, 26, 'east', 6, 2, 'spruce_stairs').fill(34, 7, 25, 39, 7, 25, 'spruce_fence')
    k.fill(39, 6, 26, 39, 6, 27, 'spruce_stairs[facing=east]').air(40, 7, 26, 40, 9, 27)
    # The drawing floor: every rib of a ship at full size in blue chalk.
    for w in (2, 4, 6):
        for a in range(0, 181, 4):
            k.soft(40 + w * max(-1, min(1, 1.25 * math.cos(math.radians(a)))), 7, 16 + (w * 0.8 + 2.2) * math.sin(math.radians(a)), 'blue_carpet')
    for x in range(34, 47):
        k.soft(x, 7, 16, 'white_carpet')
    for z in range(17, 24):
        k.soft(40, 7, z, 'light_gray_carpet')
    k.desk(44, 7, 21, 'west', 3, 'birch', ('candle[candles=2,lit=true]', 'flower_pot', 'decorated_pot')).shelves(46, 7, 15, 'west', 3, 3)
    k.set(40, 12, 21, 'lantern[hanging=true]').set(36, 12, 18, 'lantern[hanging=true]').set(45, 12, 25, 'lantern[hanging=true]').set(46, 7, 26, 'cartography_table')
    k.note(43, 7, 18, 'Drawing 9', 'Change to the plan. The ladder on the outside is no longer needed. The crew asked how they get down. We have made a note of the question.',
           'Change to the plan. The anchor is to be made of cork.', facing='west')
    # The crane, with the next rib on the hook.
    k.fill(23, 1, 34, 27, 2, 38, STONE).fill(24, 3, 35, 26, 3, 37, 'polished_deepslate')
    for y in range(4, 34):
        w = 1 if y < 24 else 0
        for dx in (-w, w):
            for dz in (-w, w):
                k.set(25 + dx, y, 36 + dz, 'stripped_dark_oak_log[axis=y]')
        if y % 5 == 0 and w:
            k.ring(24, y, 35, 26, y, 37, 'stripped_dark_oak_wood')
    k.fill(24, 24, 35, 26, 24, 37, 'spruce_planks').ladder(25, 38, 4, 24, 'south', 'stripped_dark_oak_wood')
    k.line((19, 22, 36), (42, 34, 36), 'stripped_dark_oak_log[axis=x]').line((19, 21, 36), (42, 33, 36), 'stripped_dark_oak_log[axis=x]')
    k.fill(17, 19, 35, 19, 22, 37, 'polished_deepslate').line((25, 34, 36), (42, 35, 36), 'iron_chain[axis=x]').line((25, 34, 36), (19, 23, 36), 'iron_chain[axis=x]')
    k.set(25, 34, 36, 'stripped_dark_oak_wood').set(25, 35, 36, 'lantern')
    k.fill(42, 24, 36, 42, 33, 36, 'iron_chain[axis=y]').fill(42, 23, 31, 42, 23, 41, 'stripped_oak_log[axis=z]')
    for a in range(180, 361, 8):
        k.set(42, 23 + 8 * math.sin(math.radians(a)), 36 + 5 * math.cos(math.radians(a)), 'stripped_oak_wood')
    # The board. Name, crew and up.
    k.fill(5, 1, 34, 5, 9, 34, 'stripped_dark_oak_log[axis=y]').fill(17, 1, 34, 17, 9, 34, 'stripped_dark_oak_log[axis=y]').fill(5, 9, 34, 17, 9, 34, 'stripped_dark_oak_log[axis=x]').fill(5, 2, 34, 17, 2, 34, 'stripped_dark_oak_log[axis=x]')
    k.fill(6, 3, 34, 16, 8, 34, 'black_concrete').fill(11, 3, 34, 11, 8, 34, 'gray_concrete').fill(14, 3, 34, 14, 8, 34, 'gray_concrete').fill(6, 7, 34, 16, 7, 34, 'gray_concrete')
    for x, y in ((7, 8), (8, 8), (12, 8), (15, 8), (7, 6), (8, 6), (9, 6), (12, 6), (15, 6), (7, 5), (8, 5), (12, 5), (15, 5), (7, 4), (8, 4), (9, 4), (10, 4), (12, 4), (13, 4), (15, 4), (7, 3), (12, 3)):
        k.set(x, y, 33, 'birch_button[face=wall,facing=north]').set(x, y, 35, 'birch_button[face=wall,facing=south]')
    k.gable(5, 34, 17, 34, 10, 'dark_oak_stairs', 'dark_oak_planks', axis='x')
    k.note(10, 1, 32, 'Sailings', 'Marguerite. Up, with eleven. Fair.\nThe Long Patience. Up, with nine. Fair.\nIn Good Time. Up, with thirty. Fair.',
           'There is no column for coming back. We asked. We were told it was not that sort of board.', facing='north')
    k.lamp(4, 1, 31, 4, 'dark_oak_fence', arm='east').lamp(18, 1, 31, 4, 'dark_oak_fence', arm='west')
    # Chairs for those who came to wave, all turned to the well, and the stand for the speech.
    for z in (31, 33, 35, 37):
        for x in range(48, 57):
            if x != 52 and k.rng.random() < 0.86:
                k.chair(x, 1, z, 'north', 'birch_stairs')
    k.set(50, 1, 39, 'birch_stairs[facing=west,half=top]').note(52, 1, 29, 'The Address', 'Friends. Today we give a ship to the sky. Those of you with umbrellas should hold them the other way up.',
                                                                'There will be tea when they come down.', facing='south')
    # The yard: timber stacked to season, a steam box for the planks and two boats that were never wanted.
    for i in range(3):
        k.fill(28, 1 + i, 35 + i // 2, 33, 1 + i, 38 - i, 'stripped_oak_log[axis=x]' if i % 2 == 0 else 'stripped_spruce_log[axis=x]')
    k.fill(28, 1, 40, 35, 2, 41, 'spruce_planks').set(36, 1, 40, 'campfire[lit=true]').set(36, 1, 41, 'cauldron').set(35, 3, 40, 'polished_blackstone_wall')
    dinghy(k, 12, 1, 5, 'x', 5, up=True, rim='red_concrete')
    dinghy(k, 25, 1, 4, 'x', 5, up=True)
    k.rock(38, 1, 5, 2.2, ROCK).rock(9, 1, 39, 1.8, ROCK)
    k.scatter(0, 0, 59, 43, 1, {'dead_bush': 2, 'cc:glim_coral': 1, 'spruce_slab[type=bottom]': 1}, 0.012, on=('tide_silt',))
    return tidy(k).done()


# the shop with the rod

def tackle_house(c):
    k = Mason(c.build('hangingsea_tackle_house', (44, 48, 46), 'the shop that sold line and lures to the people who were going up: it is built like a rod in its stand with the reel under the roof and a lure the size of a '
                      'cow for a sign, the stock hangs from the rafters by weight with the heaviest lowest and none of it was ever the right size'))
    POST = 'stripped_dark_oak_log[axis=y]'
    WALL = {'spruce_planks': 4, 'cc:hull_timber': 3, 'dark_oak_planks': 1}
    PLASTER = {'calcite': 5, 'diorite': 1, 'white_terracotta': 2}
    k.ground(SILT, edge=6)
    k.path([(43, 40), (34, 38), (31, 37)], 3, {'gravel': 2, 'cc:wrack_stone': 1}).path([(0, 24), (9, 30), (18, 34), (30, 38)], 2, {'gravel': 2, 'cc:wrack_stone': 1})
    k.fill(12, 0, 11, 30, 0, 27, {'cc:wrack_stone': 3, 'cc:tide_silt': 3, 'gravel': 1})
    # Stilts with braces, and the first floor on them.
    for x in (13, 18, 24, 29):
        for z in (12, 19, 26):
            k.fill(x, 0, z, x, 5, z, POST).set(x, 1, z, 'cc:wrack_stone')
            for d, (dx, dz) in DIRS.items():
                k.soft(x + dx, 5, z + dz, 'dark_oak_stairs[facing=%s,half=top]' % {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}[d])
    k.fill(12, 6, 11, 30, 6, 27, 'spruce_planks').ring(12, 6, 11, 30, 6, 27, 'stripped_dark_oak_wood')

    def lit(out, y, h=3, box=None):
        return lambda x, _, z, bay: k.window(x, y, z, out, min(3, bay), h, sill='dark_oak_stairs', shutters='spruce_trapdoor' if bay > 4 else None, box=box)

    for x0, z0, x1, z1, out in ((13, 26, 29, 26, 'south'), (13, 12, 29, 12, 'north'), (13, 12, 13, 26, 'west'), (29, 12, 29, 26, 'east')):
        k.wall(x0, z0, x1, z1, 7, 5, out, WALL, pier=POST, every=5, window=lit(out, 8, 2) if out != 'south' else None)
    # The upper floor leans out over it.
    k.fill(12, 12, 11, 30, 12, 27, 'spruce_planks').ring(11, 12, 10, 31, 12, 28, 'stripped_dark_oak_wood')
    for x in range(12, 31, 3):
        k.set(x, 11, 10, 'dark_oak_stairs[facing=south,half=top]').set(x, 11, 28, 'dark_oak_stairs[facing=north,half=top]')
    for x0, z0, x1, z1, out in ((12, 27, 30, 27, 'south'), (12, 11, 30, 11, 'north'), (12, 11, 12, 27, 'west'), (30, 11, 30, 27, 'east')):
        k.wall(x0, z0, x1, z1, 13, 5, out, PLASTER, pier=POST, every=6, window=lit(out, 14, 3))
    k.fill(12, 18, 11, 30, 18, 27, 'spruce_planks')
    k.gable(12, 11, 30, 27, 18, 'dark_prismarine_stairs', PLASTER, axis='z', over=2, steep=True, trim='dark_oak_stairs')
    # Shingles laid like the scales of a fish.
    scale = lambda x, y, z: 'waxed_weathered_cut_copper' if (x * 7 + y * 5 + z * 3) % 31 == 0 else 'prismarine_brick' if (z + y // 2) % 3 == 0 else None  # noqa: E731
    reclad(k, 'dark_prismarine_stairs', lambda *p: scale(*p) and scale(*p) + '_stairs')
    reclad(k, 'dark_prismarine', lambda *p: scale(*p) and scale(*p).replace('_brick', '_bricks'))
    # Timbers in the gables and a window for each floor of the roof.
    for z, out in ((11, 'north'), (27, 'south')):
        o = z + (-1 if out == 'north' else 1)
        for s in range(0, 9):
            for x in (13 + s, 29 - s):
                k.soft(x, 18 + 2 * s, o, 'stripped_dark_oak_wood').soft(x, 19 + 2 * s, o, 'stripped_dark_oak_wood')
        k.fill(12, 18, o, 30, 18, o, 'stripped_dark_oak_log[axis=x]').fill(16, 24, o, 26, 24, o, 'stripped_dark_oak_log[axis=x]').fill(21, 19, o, 21, 23, o, POST)
        for x in (17, 25):
            k.window(x, 20, z, out, 2, 3, sill='dark_oak_stairs')
    k.fill(16, 24, 12, 26, 24, 26, 'spruce_planks')
    # Two dormers on each side, for the light and to see who is coming.
    for out, x0, x1 in (('west', 10, 13), ('east', 32, 29)):
        step = 1 if x1 > x0 else -1
        for z in (14, 21):
            k.fill(x0, 18, z - 1, x1, 23, z + 2, PLASTER).air(x0 + step, 19, z, x1 + step, 22, z + 1)
            for zz in (z - 1, z + 2):
                k.fill(x0, 18, zz, x0, 22, zz, POST)
            k.gable(min(x0, x1), z - 1, max(x0, x1), z + 2, 23, 'dark_prismarine_stairs', PLASTER, axis='x', ridge='dark_prismarine_slab[type=bottom]')
            k.fill(x0, 20, z, x0, 21, z + 1, 'glass_pane').fill(x0, 18, z - 1, x0, 18, z + 2, 'stripped_dark_oak_log[axis=z]')
            for zz in range(z - 1, z + 3):
                k.set(x0, 17, zz, 'dark_oak_stairs[facing=%s,half=top]' % ('east' if out == 'west' else 'west'))
            k.air(x1 + step, 19, z, x1 + step, 22, z + 1).set(x1, 19, z, 'spruce_stairs[facing=%s]' % ('west' if out == 'east' else 'east')) if z == 14 else None
    # The chimney goes up the back.
    k.chimney(20, 8, 0, 41, {'cc:wrack_stone': 4, 'polished_deepslate': 2, 'prismarine_bricks': 1}, 3, cap='polished_deepslate_stairs')
    k.fill(19, 0, 7, 23, 3, 10, {'cc:wrack_stone': 4, 'polished_deepslate': 1})
    # The well in the middle of the house that the stock hangs down.
    for y in (12, 18, 24):
        k.air(19, y, 16, 23, y, 22)
        k.ring(18, y, 15, 24, y, 23, 'stripped_dark_oak_wood')
        k.ring(18, y + 1, 15, 24, y + 1, 23, 'dark_oak_fence')
    # Stairs: up the west side, back down the east and up again under the slope.
    k.flight(14, 7, 24, 'north', 6, 2, 'spruce_stairs')
    k.flight(28, 13, 14, 'south', 6, 2, 'spruce_stairs')
    k.flight(16, 19, 24, 'north', 6, 2, 'spruce_stairs')
    k.fill(18, 25, 18, 18, 25, 22, 'dark_oak_fence').air(18, 25, 16, 18, 25, 17)
    k.fill(16, 13, 18, 16, 13, 24, 'spruce_fence').fill(26, 19, 14, 26, 19, 20, 'spruce_fence')
    # The stock, by weight. Lead at the bottom, then iron, then lamps, then cork, then feathers near the roof.
    k.beams(18, 16, 24, 22, 33, 'stripped_dark_oak_log', 2)
    stock = (('polished_deepslate', 8), ('iron_block', 9), ('ochre_froglight', 12), ('red_concrete', 15), ('verdant_froglight', 17), ('ochre_froglight', 19), ('white_wool', 22), ('lantern[hanging=true]', 14), ('ochre_froglight', 25),
             ('waxed_copper_block', 11), ('lantern[hanging=true]', 21), ('red_wool', 26))
    for i, (thing, y) in enumerate(stock):
        x, z = 19 + (i * 2) % 5, 16 + 2 * (i % 4)
        k.fill(x, y + 1, z, x, 32, z, 'iron_chain[axis=y]').set(x, y, z, thing)
        if 'lantern' not in thing:
            k.set(x, y - 1, z, 'iron_chain[axis=y]' if y > 9 else 'air').set(x, y - 2, z, 'air')
    # The shop floor: a counter round the well, spools, scales and a bell for service.
    for x in range(17, 26):
        k.set(x, 7, 14, 'dark_oak_stairs[facing=south,half=top]')
    for x, t in ((17, 'bell[attachment=floor,facing=north]'), (19, 'candle[candles=2,lit=true]'), (21, 'heavy_weighted_pressure_plate'), (22, 'iron_chain[axis=y]'), (23, 'heavy_weighted_pressure_plate'), (25, 'decorated_pot')):
        k.set(x, 8, 14, t)
    for i, x in enumerate(range(16, 28)):
        k.set(x, 7, 13, 'barrel[facing=south]' if i % 3 == 0 else 'air').set(x, 10, 13, ('white_wool', 'yellow_wool', 'brown_wool', 'light_blue_wool')[i % 4]).set(x, 9, 13, 'spruce_slab[type=top]')
    for i, z in enumerate(range(14, 25)):
        k.set(28, 7, z, 'spruce_planks' if i % 2 else 'barrel[facing=west]').set(28, 10, z, ('lightning_rod[facing=up]', 'end_rod[facing=up]')[i % 2] if z not in (18, 19) else 'air')
        k.set(28, 8, z, 'lantern' if z == 20 else 'air')
    k.fill(27, 7, 24, 28, 7, 25, CARGO).set(28, 8, 25, 'barrel[facing=up]')
    k.arch(21, 7, 26, 'south', 3, 4, trim='stripped_dark_oak_wood', stairs='dark_oak_stairs').rug(20, 24, 22, 25, 7, 'blue')
    for x in (16, 26):
        k.window(x, 8, 26, 'south', 3, 3, sill='dark_oak_stairs')
    k.table(25, 7, 18, 1, 5, 'dark_oak').set(25, 8, 18, 'verdant_froglight').set(25, 8, 20, 'flower_pot').set(25, 8, 22, 'ochre_froglight').chair(24, 7, 20, 'west', 'dark_oak_stairs')
    k.fill(17, 7, 17, 17, 7, 18, 'barrel[facing=up]').set(17, 8, 17, 'lightning_rod[facing=up]').set(17, 8, 18, 'end_rod[facing=up]').set(14, 7, 13, 'grindstone[face=floor,facing=south]').set(14, 7, 15, 'barrel[facing=east]').set(14, 8, 15, 'decorated_pot')
    k.bench(24, 7, 25, 'north', 2).rug(18, 20, 22, 22, 7, 'blue', 'white')
    k.set(18, 11, 25, 'lantern[hanging=true]').set(25, 11, 25, 'lantern[hanging=true]').set(15, 11, 15, 'lantern[hanging=true]').set(26, 11, 17, 'lantern[hanging=true]')
    k.set(21, 7, 15, 'air')
    k.note(18, 7, 24, 'Price List', 'Lure, small, 2. Lure, large, 5. Line, by the length, 1 a length. A very long length, ask.',
           'We stock nothing under forty feet. Customers say they are not going far. Customers are always wrong about that.', facing='south')
    # Upstairs: nets to be mended, the fitting corner and the bed of whoever minded the shop.
    k.bed(14, 13, 13, 'west', 'blue').set(15, 13, 12, 'barrel[facing=up]').set(15, 14, 12, 'lantern').rug(14, 14, 16, 16, 13, 'light_blue')
    k.hearth(21, 13, 11, 'south', 'polished_deepslate', 'dark_oak_slab').shelves(24, 13, 12, 'south', 1, 3).shelves(18, 13, 12, 'south', 1, 3)
    k.table(20, 13, 25, 3, 1, 'dark_oak', ('candle[candles=3,lit=true]', 'decorated_pot')).chair(19, 13, 25, 'east').chair(23, 13, 25, 'west')
    k.fill(27, 13, 24, 29, 13, 26, 'white_wool').fill(28, 14, 25, 29, 14, 26, 'light_gray_wool').set(25, 13, 12, 'loom[facing=south]').set(26, 13, 12, 'fletching_table').stand(28, 13, 12, 180, 'lanternfish')
    k.set(16, 17, 25, 'lantern[hanging=true]').set(25, 17, 25, 'lantern[hanging=true]').set(21, 17, 13, 'lantern[hanging=true]').set(26, 17, 17, 'lantern[hanging=true]')
    # Under the roof: drums of line, thin to thick.
    spool(k, 26, 19, 23, 1, 'z', 'white_wool', 1)
    spool(k, 20, 19, 12, 1, 'x', 'yellow_wool', 2)
    k.crates(15, 19, 13, 6).set(21, 23, 25, 'lantern[hanging=true]').set(17, 23, 14, 'lantern[hanging=true]').set(25, 23, 14, 'lantern[hanging=true]')
    k.loot(27, 19, 13, 'south', kind='barrel')
    # The reel room: the drum that the big line comes off, its crank and the last of the takings.
    k.fill(18, 25, 14, 18, 30, 14, POST).fill(24, 25, 14, 24, 30, 14, POST)
    for w in range(19, 24):
        for u in range(-2, 3):
            for v in range(-2, 3):
                d = math.hypot(u, v)
                if d <= (2.4 if w in (19, 23) else 1.6):
                    k.set(w, 30 + v, 14 + u, 'waxed_copper_block' if w in (19, 23) else 'white_wool')
    k.set(25, 30, 14, 'iron_block').fill(25, 28, 14, 25, 29, 14, 'iron_chain[axis=y]').set(25, 27, 14, 'spruce_fence')
    k.loot(22, 25, 25, 'north').set(24, 25, 25, 'lantern').set(19, 25, 25, 'barrel[facing=up]').set(18, 25, 25, 'air')
    # The balcony under the rod.
    k.air(20, 25, 27, 21, 27, 28).fill(17, 24, 28, 25, 24, 31, 'spruce_planks').ring(17, 24, 28, 25, 24, 31, 'stripped_dark_oak_wood')
    k.rail([(17, 29), (17, 31), (25, 31), (25, 29)], 25, 'dark_oak_fence').set(17, 26, 31, 'lantern').set(25, 26, 31, 'lantern')
    for x in (17, 21, 25):
        k.line((x, 23, 30), (x, 20, 28), 'stripped_dark_oak_wood')
    # The rod itself, out of the gable and over the jetty, and the lure at the end of its line.
    rod = [(21, 30, 17), (21, 38, 27), (21, 45, 34), (21, 46, 39), (21, 44, 43)]
    for i, (a, b) in enumerate(zip(rod, rod[1:])):
        n = 40
        for j in range(n + 1):
            p = [a[q] + (b[q] - a[q]) * j / n for q in range(3)]
            seam = (i * n + j) % 24 < 3
            for dx, dy in (((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if i == 0 else ((0, 0), (0, -1), (1, 0), (-1, 0)) if i == 1 else ((0, 0), (0, -1)) if i == 2 else ((0, 0),)):
                k.set(p[0] + dx, p[1] + dy, p[2], 'red_wool' if seam else 'stripped_bamboo_block[axis=z]')
    k.fill(21, 27, 43, 21, 43, 43, 'iron_chain[axis=y]')
    for j, (r, block) in enumerate(((0.6, 'iron_block'), (1.2, 'waxed_copper_block'), (1.9, 'ochre_froglight'), (2.4, 'ochre_froglight'), (2.5, 'white_concrete'), (2.5, 'red_concrete'), (2.2, 'red_concrete'), (1.7, 'red_concrete'), (1.0, 'waxed_copper_block'), (0.5, 'iron_block'))):
        k.disc(21, 17 + j, 43, r - 0.3, block)
    k.set(18, 22, 43, 'black_concrete').set(24, 22, 43, 'black_concrete')
    k.fill(21, 14, 43, 21, 16, 43, 'iron_chain[axis=y]').set(21, 13, 43, 'polished_deepslate').set(21, 12, 43, 'polished_deepslate')
    for s in (-1, 1):
        k.set(21 + s, 11, 43, 'polished_deepslate').set(21 + 2 * s, 11, 43, 'polished_deepslate').set(21 + 3 * s, 12, 43, 'polished_deepslate').set(21 + 3 * s, 13, 43, 'pointed_dripstone[thickness=tip,vertical_direction=up]')
    # The jetty, over a harbour that has gone.
    k.fill(17, 6, 27, 25, 6, 41, 'spruce_planks')
    for z in range(27, 42):
        k.set(17, 6, z, 'dark_oak_planks').set(25, 6, z, 'dark_oak_planks')
        if z % 5 == 1:
            for x in (17, 25):
                k.fill(x, 0, z, x, 8, z, POST).set(x, 9, z, 'lantern' if z != 36 else 'polished_deepslate')
            k.fill(17, 5, z, 25, 5, z, 'stripped_dark_oak_log[axis=x]')
            k.line((18, 1, z), (24, 4, z), 'stripped_dark_oak_wood')
        elif z > 28:
            k.set(17, 7, z, 'dark_oak_fence').set(25, 7, z, 'dark_oak_fence')
    k.flight(31, 1, 40, 'west', 6, 4, 'spruce_stairs', rail='spruce_fence').air(25, 7, 37, 25, 9, 40)
    k.bench(19, 7, 40, 'north', 1).chair(22, 7, 40, 'north').crates(18, 7, 29, 4, spread=1).set(24, 7, 29, 'barrel[facing=up]').set(24, 8, 29, 'decorated_pot')
    # The customers' boats, still tied up. Up is the word.
    for cx, cy, cz, axis, foot in ((13, 20, 36, 'z', (17, 9, 36)), (31, 25, 32, 'z', (25, 9, 36)), (37, 17, 19, 'z', None), (5, 27, 18, 'z', None)):
        dinghy(k, cx, cy, cz, axis, 4, up=True)
        if foot:
            k.line(foot, (cx, cy - 1, cz), 'iron_chain[axis=y]').set(cx, cy, cz, 'spruce_slab[type=bottom]')
            k.set(cx, cy + 1, cz, 'spruce_planks')
        else:
            k.fill(cx, 1, cz, cx, 2, cz, 'polished_deepslate').fill(cx, 3, cz, cx, cy, cz, 'iron_chain[axis=y]').set(cx, cy + 1, cz, 'spruce_planks')
    # Under the floor: bait, nets and a boat that would not go up.
    dinghy(k, 21, 3, 16, 'x', 4)
    k.set(18, 1, 17, 'spruce_fence').set(24, 1, 15, 'spruce_fence').crates(14, 1, 21, 7).crates(26, 1, 21, 5)
    for x, y, z in ((16, 5, 23), (26, 5, 15), (21, 5, 24)):
        k.set(x, y, z, 'lantern[hanging=true]')
    for x in range(14, 29):
        if x % 5 and k.rng.random() < 0.8:
            k.fill(x, 5 - k.rng.randint(0, 2), 12, x, 5, 12, 'cobweb')
    k.table(34, 1, 18, 2, 2, 'birch', ('flower_pot',), 'birch_stairs')
    k.lamp(33, 1, 41, 4, 'dark_oak_fence', arm='west').rock(8, 1, 9, 2.4, ROCK).rock(36, 1, 10, 2, ROCK).rock(9, 1, 38, 1.8, ROCK)
    k.scatter(0, 0, 43, 45, 1, {'dead_bush': 2, 'cc:glim_coral': 1, 'spruce_slab[type=bottom]': 1}, 0.014, on=('tide_silt',))
    return tidy(k).done()


# the jaw

def angler_mouth(c):
    k = Mason(c.build('hangingsea_angler_mouth', (91, 62, 106), 'where the lamp hangs lowest: the jaw of something that fished here before the Angler did. The floor between the teeth is kept clear so it can see what bites, the way '
                      'down is in the throat, a watch was kept from one of the eyes and the lamp on its stalk is still lit'))
    X, Z, R = 45, 42, 29
    # The bed round it, then the floor: ripples of silt and rock with the pool of light in the middle.
    k.ground(SILT, edge=8)
    for x in range(X - R - 3, X + R + 4):
        for z in range(Z - R - 3, Z + R + 4):
            d, a = math.hypot(x - X, z - Z), math.atan2(z - Z, x - X)
            if d > R + 2.4:
                continue
            v = d + 1.5 * math.sin(a * 3 + 0.6) + 0.8 * math.sin(a * 7)
            block = 'polished_deepslate' if d < 5.4 else 'dark_prismarine' if d < 7 else {'cc:wrack_stone': 5, 'prismarine_bricks': 1} if v % 7 < 2.1 else {'cc:tide_silt': 9, 'gravel': 1}
            k.set(x, 0, z, block)
    for r, n in ((3, 4), (12, 8), (21, 12)):
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            k.set(X + r * math.cos(a), 0, Z + r * math.sin(a), 'ochre_froglight')
    # The lower jaw: a ridge of bone with teeth in it. Three gaps let people in.
    gaps = (270, 197, 343)

    def gap(a):
        return min(abs((a - g + 180) % 360 - 180) for g in gaps)

    for x in range(X - 38, X + 39):
        for z in range(Z - 38, Z + 30):
            d, a = math.hypot(x - X, z - Z), math.degrees(math.atan2(z - Z, x - X)) % 360
            if not 30.4 < d < 36.5 or gap(a) < 8 or 32 < a < 148:
                continue
            h = (3.4 + 1.2 * math.sin(a * 0.21) + 0.6 * math.sin(a * 0.9)) * (1 - ((d - 33.2) / 3.4) ** 2) * min(1, (gap(a) - 7) / 5)
            for y in range(0, round(h) + 1):
                k.set(x, y, z, STAIN if y < 2 else BONE)
    heights = (15, 8, 19, 11, 7, 17, 10, 13, 21, 9, 14, 6, 18, 12)
    teeth = [(a, heights[i % 14]) for i, a in enumerate(range(152, 392, 11)) if gap(a % 360) > 12] + [(259, 25), (281, 23), (208, 17), (186, 14), (354, 18), (332, 16)]
    for a, h in teeth:
        a = math.radians(a)
        wide = 1.5 + h * 0.045
        for j in range(h * 2 + 1):
            t = j / (h * 2)
            rr = 33.4 - 5.2 * t ** 2 + 0.9 * math.sin(t * 3)
            k.ball(X + rr * math.cos(a), t * h + 1, Z + rr * math.sin(a), max(0.2, wide * (1 - t) ** 0.75), STAIN if t < 0.12 else BONE)
    # The skull at the south: plates of bone grown together, cut back round the floor, with a throat, two sockets and a room behind them.
    def polar(x, y, z):
        dx, dy, dz = (x - X) / 31, (y - 9) / 28, (z - 84.5) / 20.5
        return math.sqrt(dx * dx + dy * dy + dz * dz), math.atan2(dz, dx), math.atan2(dy, math.hypot(dx, dz))

    def groove(x, y, z):
        _, az, el = polar(x, y, z)
        return z > 74 and (abs(math.sin(az * 2.5 + 0.9 * math.sin(el * 5))) < 0.075 and el < 1.1 or abs(math.sin(el * 3.6 + 0.55 * math.sin(az * 6))) < 0.07)

    def arena(x, z):
        return math.hypot(x - X, z - Z)

    def mouth(x, y, z):
        return ((x - X) / (19 - max(0, z - 74) * 0.45)) ** 2 + (max(0, y - 1) / (12.5 - max(0, z - 76) * 0.2)) ** 2

    def socket(x, y, z):
        return min(math.dist((x, y, z), (X - 17, 25, 69)), math.dist((x, y, z), (X + 17, 25, 69)))

    def room(x, y, z):
        return 19 <= y <= 30 and ((x - X) / 25) ** 2 + ((y - 11) / 21) ** 2 + ((z - 85) / 13.5) ** 2 <= 1 and arena(x, z) > 35

    def bone(x, y, z):
        q, az, el = polar(x, y, z)
        far = arena(x, z)
        side = 17 if x > X else -17
        along = ((x - X - side) * side + (z - 69) * 27) / 31.9
        ring = math.sqrt(max(0, math.dist((x, y, z), (X + side, 25, 69)) ** 2 - along * along))
        if 6.2 < ring < (8.9 if y > 27 else 7.9) and abs(along + (0.8 if y > 27 else 0)) < 2.3 and far > 28.4:
            return True
        if abs(x - X) < 3.4 - abs(y - 20) * 0.13 and 13 < y < 34 and far > 29.6 + abs(x - X) * 0.5 and z < 76:
            return True
        if 1 < mouth(x, y, z) < 1.42 and 30.3 < far < 36 and z < 79 and y < 18:
            return True
        lim = 1.0 + (0.075 if abs(x - X + math.sin(z * 0.5)) < 1.7 and y > 24 else 0) - (0.055 if groove(x, y, z) else 0)
        return q <= lim and far > 31.2

    def gill(x, y, z):
        q, az, el = polar(x, y, z)
        return 0.0 < el < 0.8 and q > (0.6 if y > 19 else 0.9) and min(abs(abs(math.degrees(az) - 90) - g - 14 * el) for g in (32, 46, 60)) < 2.6

    skull = cells((12, 0, 60, 78, 42, 105), lambda x, y, z: bone(x, y, z) and not (mouth(x, y, z) <= 1 and z < 91) and socket(x, y, z) > 6.3 and not room(x, y, z) and not gill(x, y, z))
    for x, y, z in sorted(skull):
        deep = all((x + a, y + b, z + d) in skull for a, b, d in SIX)
        weed = math.sin(x * 0.31 + z * 0.23) + math.sin(z * 0.37 - y * 0.33 + 1)
        k.set(x, y, z, 'cc:wrack_stone' if deep else 'calcite' if socket(x, y, z) < 8.7 or 1 < mouth(x, y, z) < 1.2 and arena(x, z) < 33 else {'cc:wrack_stone': 3, 'cc:glim_coral': 1, 'prismarine_bricks': 1} if weed > 1.25 and y < 17
              else {'dripstone_block': 3, 'bone_block[axis=y]': 1} if groove(x, y, z) else STAIN if y < 4 else BONE)
    for x in range(20, 71):
        for z in range(66, 92):
            if mouth(x, 1, z) <= 1 and arena(x, z) > 30:
                k.set(x, 0, z, {'cc:wrack_stone': 3, 'dark_prismarine': 1, 'polished_deepslate': 1})
    # Nostrils, and the hinges of the jaw.
    for s in (-1, 1):
        for y in (20, 21, 22):
            for z in range(72, 76):
                k.set(X + s * 5, y, z, 'air').set(X + s * 6, y, z, 'air')
        for t in range(0, 14):
            k.ball(X + s * (21 + t * 0.62), 13 - t * 0.55, 68.5 - t * 0.85, 2.0, BONE)
    # The upper teeth hang round the throat.
    for i, a in enumerate(range(52, 131, 7)):
        far = abs(a - 90)
        x, z = X + 33.2 * math.cos(math.radians(a)), Z + 33.2 * math.sin(math.radians(a))
        length = (8, 12, 7, 10, 8, 6, 9, 11, 7, 12, 8, 10)[i % 12]
        head = next((y for y in range(3, 26) if (round(x), y, round(z)) in skull), 14)
        length = max(2, min(length, head - (5 if far < 26 else 2)))
        for j in range(length * 2 + 1):
            t = j / (length * 2)
            k.ball(x, head + 1 - t * (length + 1), z - 1.4 - 0.6 * t, max(0.2, 1.5 * (1 - t) ** 0.6), {'calcite': 3, 'bone_block[axis=y]': 2})
    # The gullet has silted shut: two rings of gristle round a hole that goes nowhere any more.
    for x in range(X - 11, X + 12):
        for y in range(1, 11):
            q = math.hypot(x - X, (y - 5) * 1.15)
            if (x, y, 91) not in skull or mouth(x, y, 90) > 1 or not k.empty(x, y, 90):
                continue
            if q < 3.7:
                k.air(x, y, 91, x, y, 94).set(x, y, 95, 'cc:wrack_stone')
                for z in range(max(91, 90 + y), 95):
                    k.set(x, y, z, 'cc:tide_silt')
            elif q < 5 or 7 <= q < 8:
                k.set(x, y, 90, 'bone_block[axis=y]')
            else:
                k.set(x, y, 91, 'cc:wrack_stone')
    k.lair((X, 1, Z), (X, 1, 80))
    # The way up is behind the jaw on the west side: two flights cut in the bone.
    k.air(27, 1, 86, 33, 4, 88).flight(27, 1, 88, 'west', 9, 3, 'prismarine_brick_stairs')
    k.air(16, 10, 80, 18, 14, 88).fill(16, 9, 80, 18, 9, 88, 'prismarine_bricks')
    k.flight(19, 10, 80, 'east', 9, 3, 'prismarine_brick_stairs').air(28, 19, 80, 29, 22, 82)
    for x, y, z in ((30, 4, 87), (17, 13, 88), (17, 13, 80), (24, 18, 79)):
        k.set(x, y, z, 'ochre_froglight')
    # The room behind the eyes. The west socket was a watch post. The east one was left alone.
    for x in range(18, 73):
        for z in range(66, 100):
            if 18 < x < 28 and 79 < z < 83:
                continue
            if room(x, 19, z) or socket(x, 20, z) < 6.3 and arena(x, z) > 31:
                k.set(x, 18, z, 'spruce_planks' if x < 38 and z < 78 else {'calcite': 3, 'bone_block[axis=x]': 4})
    k.fill(18, 19, 79, 28, 19, 79, 'dark_oak_fence').fill(18, 19, 83, 27, 19, 83, 'dark_oak_fence')
    for x in range(23, 34):
        for z in range(66, 74):
            if k.get(x, 18, z) and any(math.hypot(x + dx - X, z + dz - Z) <= 31.2 for dx, dz in DIRS.values()):
                k.set(x, 19, z, 'dark_oak_fence')
    k.chair(27, 19, 74, 'north', 'dark_oak_stairs').chair(30, 19, 74, 'north', 'dark_oak_stairs').set(28, 19, 75, 'barrel[facing=up]').set(28, 20, 75, 'candle[candles=2,lit=true]')
    k.set(25, 19, 76, 'spruce_fence').set(25, 20, 76, 'lightning_rod[facing=north]').bed(24, 19, 84, 'west', 'blue').bed(24, 19, 86, 'west', 'light_gray').set(23, 19, 85, 'barrel[facing=up]').set(23, 20, 85, 'lantern')
    k.table(32, 19, 84, 3, 2, 'dark_oak', ('candle[candles=3,lit=true]', 'decorated_pot'), 'dark_oak_stairs').crates(37, 19, 91, 6).crates(27, 19, 90, 5)
    k.set(45, 19, 92, 'lantern').set(55, 19, 76, 'lantern').rug(31, 82, 35, 87, 19, 'blue')
    # A plan of the floor below, laid out in cloth, with a mark on the spot nobody is to stand on.
    for x in range(X - 5, X + 6):
        for z in range(80, 91):
            d = math.hypot(x - X, z - 85)
            if 3.6 < d < 4.6 or 1.6 < d < 2.4:
                k.soft(x, 19, z, 'white_carpet' if d > 3 else 'light_blue_carpet')
    k.set(X, 19, 85, 'red_carpet').set(X, 19, 81, 'red_carpet')
    for x, z in ((34, 85), (45, 85), (56, 86), (28, 78)):
        top = next((y for y in range(20, 40) if not k.empty(x, y, z)), 31)
        if top > 24:
            k.fill(x, 24, z, x, top - 1, z, 'iron_chain[axis=y]').set(x, 23, z, 'lantern[hanging=true]')
    k.bed(27, 19, 92, 'west', 'blue').bed(31, 19, 94, 'west', 'light_gray').set(32, 19, 94, 'decorated_pot').stove(38, 19, 79, 'south', 0, 'smoker').set(39, 19, 79, 'barrel[facing=south]').set(40, 19, 79, 'cauldron')
    k.fill(40, 19, 95, 44, 20, 95, CARGO).set(41, 21, 95, 'decorated_pot').set(46, 19, 95, 'barrel[facing=north]')
    # Pell's chair, and what he has been counting.
    k.chair(62, 19, 80, 'north', 'dark_oak_stairs').set(61, 19, 80, 'candle[candles=1,lit=false]').set(63, 19, 80, 'flower_pot')
    for i in range(9):
        k.soft(57 + i % 5 * 2, 19, 84 + i // 5 * 2, 'bone_block[axis=y]' if i == 8 else 'white_candle[candles=%d,lit=false]' % (1 + i % 4))
    k.loot(62, 19, 76, 'west').loot(36, 19, 93, 'north', kind='barrel')
    k.note(29, 19, 76, 'Watch, left eye', 'Two hours on, two hours off. We watch the lamp. The lamp has not done anything. That is what is wrong with it.',
           'Pell asked why we sit in the left eye and never the right. Nobody had an answer, so we drew lots. Pell sits in the right eye now. He says there is no difference. He says it slowly.', facing='south')
    # In the right eye somebody has lit it from behind.
    k.ball(X + 17, 25, 75, 2.2, {'ochre_froglight': 2, 'verdant_froglight': 1}).fill(X + 17, 19, 75, X + 17, 22, 75, 'iron_chain[axis=y]')
    # The stalk: out of the brow, up and over the floor, with the lamp at the end.
    for t, p in bezier((X, 33, 76), (X + 2, 60, 84), (X - 3, 66, 52), (X, 51, Z), 160):
        k.ball(*p, 2.3 * (1 - t) + 0.8, {'dark_prismarine': 5, 'cc:wrack_stone': 2, 'prismarine_bricks': 1})
    k.ball(X, 41, Z, 3.6, 'ochre_froglight')
    for a in range(6):
        for b in range(-60, 61, 12):
            u, v = math.radians(b), math.tau * a / 6
            k.set(X + 4.3 * math.cos(u) * math.cos(v), 41 + 4.3 * math.sin(u), Z + 4.3 * math.cos(u) * math.sin(v), 'dark_prismarine')
    k.fill(X, 45, Z, X, 51, Z, 'dark_prismarine')
    for dx, dz, n in ((0, 0, 5), (2, 1, 3), (-2, 1, 4), (1, -2, 3), (-1, -2, 2)):
        k.fill(X + dx, 37 - n, Z + dz, X + dx, 37, Z + dz, 'iron_chain[axis=y]')
    # Behind the skull the backbone runs into the ground, and the roof of the skull has a hole in it.
    for z, y, r in ((101, 9, 4), (103, 5, 3.6), (104, 1, 3)):
        k.ball(X, y, z, r, BONE, squash=0.8).line((X, y + 2, z), (X, y + 7, min(105, z + 2)), BONE)
    k.breach(X + 13, 32, 92, 5.4)
    for x in range(X + 6, X + 20):
        for z in range(86, 97):
            if k.get(x, 18, z) and k.empty(x, 19, z) and k.rng.random() < 0.4 - math.hypot(x - X - 13, z - 91) * 0.05:
                k.set(x, 19, z, BONE)

    # Set lines: young stalks round the outside, each with something nice on it.
    def line_with(x, z, lean, h, bait):
        dx, dz = DIRS[lean]
        end = (x + dx * 6, h - 3, z + dz * 6)
        for t, p in bezier((x, 0, z), (x - dx * 2, h * 0.8, z - dz * 2), (x + dx * 2, h * 1.35, z + dz * 2), end, 60):
            k.ball(*p, 0.95 * (1 - t) + 0.25, {'dark_prismarine': 4, 'cc:wrack_stone': 1})
        bait(end[0], int(end[1]) - 1, end[2])

    def bait_chair(x, y, z):
        k.fill(x, 5, z, x, y, z, 'iron_chain[axis=y]').fill(x - 1, 2, z - 1, x + 1, 2, z + 1, 'spruce_slab[type=top]').set(x, 3, z, 'red_wool')
        k.set(x, 3, z, 'mangrove_stairs[facing=south]').set(x - 1, 3, z, 'mangrove_slab[type=bottom]').set(x + 1, 3, z, 'spruce_fence').set(x + 1, 4, z, 'lantern').set(x, 4, z, 'iron_chain[axis=y]')

    def bait_table(x, y, z):
        k.fill(x, 4, z, x, y, z, 'iron_chain[axis=y]').fill(x - 1, 3, z - 1, x + 1, 3, z + 1, 'birch_slab[type=top]').set(x - 1, 4, z, 'candle[candles=2,lit=true]').set(x + 1, 4, z - 1, 'decorated_pot').set(x + 1, 4, z + 1, 'cake')

    def bait_door(x, y, z):
        k.fill(x, 6, z, x, y, z, 'iron_chain[axis=y]').fill(x - 1, 2, z, x + 1, 5, z, 'bricks').set(x, 3, z, 'cherry_door[facing=north,half=lower,hinge=left,open=false]').set(x, 4, z, 'cherry_door[facing=north,half=upper,hinge=left,open=false]')
        k.set(x, 2, z - 1, 'brick_slab[type=top]').set(x + 1, 4, z - 1, 'lantern[hanging=true]').set(x + 1, 5, z - 1, 'brick_stairs[facing=south,half=top]')

    def bait_chest(x, y, z):
        k.fill(x, 5, z, x, y, z, 'iron_chain[axis=y]').set(x, 4, z, 'gold_block').set(x, 3, z, 'pointed_dripstone[thickness=tip,vertical_direction=down]')

    line_with(20, 7, 'east', 15, bait_chair)
    line_with(70, 6, 'west', 17, bait_table)
    line_with(4, 62, 'east', 13, bait_door)
    line_with(86, 60, 'west', 14, bait_chest)
    # The last line: the crew's own winch by the north gate. It goes up and that is all it does.
    k.fill(33, 0, 4, 37, 0, 8, STONE).fill(33, 1, 5, 33, 3, 7, 'stripped_dark_oak_wood').fill(37, 1, 5, 37, 3, 7, 'stripped_dark_oak_wood').fill(34, 2, 6, 36, 2, 6, 'white_wool').ring(34, 1, 5, 36, 3, 7, 'air')
    k.fill(34, 2, 6, 36, 2, 6, 'brown_wool').set(38, 2, 6, 'iron_block').set(38, 3, 6, 'lightning_rod[facing=up]').fill(35, 3, 6, 35, 61, 6, 'iron_chain[axis=y]')
    k.note(40, 1, 7, 'The Last Line', 'We have never seen it. We have only seen what it did to the line. The line goes up and stops being a line.',
           'It does not hunt. It waits for something to take the bait. The bait is us and it has been very patient.', facing='north')
    # Their camp, and the boat they came in, which is under a tooth.
    k.gable(50, 3, 56, 7, 1, 'spruce_stairs', 'white_wool', axis='x', over=0, ridge='stripped_spruce_log[axis=x]')
    k.air(50, 1, 4, 50, 2, 6)
    k.bed(54, 1, 5, 'east', 'light_gray').set(52, 1, 4, 'barrel[facing=up]').set(48, 1, 5, 'campfire[lit=true]').chair(47, 1, 7, 'north').chair(46, 1, 5, 'east')
    k.stand(52, 1, 6, 270, 'lanternfish')
    dinghy(k, 13, 3, 24, 'z', 6)
    k.fill(13, 2, 22, 13, 12, 22, 'stripped_spruce_log[axis=y]').line((13, 9, 18), (13, 11, 27), 'stripped_spruce_log[axis=z]')
    for z in range(20, 26):
        k.fill(13, 10 - k.rng.randint(1, 5), z, 13, 9, z, {'white_wool': 3, 'light_gray_wool': 1}) if z != 22 else None
    k.path([(45, 0), (45, 6), (45, 14)], 5, {'gravel': 2, 'cc:wrack_stone': 2, 'cc:tide_silt': 1}).path([(0, 34), (8, 33), (15, 33)], 4, {'gravel': 2, 'cc:wrack_stone': 2}).path([(90, 34), (82, 33), (75, 33)], 4, {'gravel': 2, 'cc:wrack_stone': 2})
    for x, z, arm in ((41, 3, 'east'), (49, 10, 'west'), (6, 30, 'south'), (84, 30, 'south')):
        k.lamp(x, 1, z, 5, 'dark_oak_fence', arm=arm)
    for x, z in ((10, 86), (80, 88), (6, 48), (84, 44), (78, 14), (12, 10)):
        k.rock(x, 1, z, k.rng.uniform(2, 3.4), ROCK)
    k.loot(35, 1, 90, 'east') if k.empty(35, 1, 90) and k.get(35, 0, 90) else k.loot(37, 1, 84, 'east')
    for x in range(91):
        for z in range(106):
            if math.hypot(x - X, z - Z) > 38 and k.get(x, 0, z) == 'tide_silt' and k.empty(x, 1, z) and k.empty(x, 2, z) and k.rng.random() < 0.016:
                k.set(x, 1, z, {'dead_bush': 2, 'cc:glim_coral': 2, 'bone_block[axis=x]': 1})
    return tidy(k).done()


def draw(c):
    fallen_hull(c)
    launch_quay(c)
    tackle_house(c)
    angler_mouth(c)
