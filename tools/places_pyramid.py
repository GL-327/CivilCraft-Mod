"""The places of The Great Pyramid (F11), where a builder's level was copied until there was something to use it on. copy_f11.py calls draw(c).

White stone, rough stone, sun-dried brick, bare oak, rope and one red, which is the paint for whatever is going to be somewhere. None of them is a
level: the only one of those stands in the middle of the pyramid."""

import math

from craft import DIRS, Craft
from places_kilnworld import finish

SAND, CHALK, CASE, CORE, MARK, RED, BRICK = ('cc:pyramid_' + n for n in ('sand', 'chalk', 'casing', 'core', 'marked', 'painted', 'brick'))
STEP = 'cc:pyramid_casing_stairs'
ROPE_X, ROPE_Y, ROPE_Z = ('cc:pyramid_rope[axis=%s]' % a for a in 'xyz')
POST, LONG_X, LONG_Z = ('stripped_oak_log[axis=%s]' % a for a in 'yxz')
PLANK = {'oak_planks': 6, 'stripped_oak_wood': 1, 'spruce_planks': 1}
WALL = {BRICK: 7, 'mud_bricks': 2, 'packed_mud': 1}
ROUGH = {CORE: 9, CHALK: 1}
DUST = {SAND: 7, CHALK: 1, 'smooth_sandstone': 1}
CLOTH, JAR, PALM = 'white_wool', 'decorated_pot', 'jungle_leaves[persistent=true]'


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def palm(k, x, y, z, high, lean=(0, 0)):
    """A date palm: a thin trunk that leans a little and leaves that hang over."""
    px, pz = x, z
    for i in range(high):
        px, pz = round(x + lean[0] * i / high), round(z + lean[1] * i / high)
        k.set(px, y + i, pz, 'jungle_log')
    top = y + high
    k.set(px, top, pz, PALM)
    for i in range(8):
        a = math.tau * i / 8 + 0.2
        far = 4 if i % 2 == 0 else 3
        for r in range(1, far + 1):
            k.soft(px + round(math.cos(a) * r), top + (1 if r == 1 else 0 if r < far else -1), pz + round(math.sin(a) * r), PALM)
    for dx, dz in DIRS.values():
        k.soft(px + dx, top - 1, pz + dz, 'cocoa[age=2,facing=%s]' % {(0, -1): 'south', (0, 1): 'north', (-1, 0): 'east', (1, 0): 'west'}[(dx, dz)])


def stone(k, x, y, z, block=CASE, long='x', runners=True):
    """A cut stone five by five by three, on two runners when it is waiting to go somewhere."""
    lift = 1 if runners else 0
    if runners:
        for s in (-2, 2):
            for i in range(-3, 4):
                k.set(x + (i if long == 'x' else s), y, z + (s if long == 'x' else i), LONG_X if long == 'x' else LONG_Z)
        for i in (-2, 2):
            for s in (-1, 0, 1):
                k.set(x + (i if long == 'x' else s), y, z + (s if long == 'x' else i), LONG_Z if long == 'x' else LONG_X)
    k.fill(x - 2, y + lift, z - 2, x + 2, y + lift + 2, z + 2, block)
    k.set(x, y + lift + 1, z + 2, MARK)
    return k


def awning(k, x0, z0, x1, z1, y, high, slope='z'):
    """Four posts and a cloth between them that sags in the middle."""
    for x in (x0, x1):
        for z in (z0, z1):
            k.fill(x, y, z, x, y + high, z, 'oak_fence')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            k.set(x, y + high + (1 if edge else 0), z, CLOTH if (x + z) % 5 else 'light_gray_wool')
    return k


# the one that bends

def first_try(c):
    """A small pyramid whose courses went after the bob while it was built, so that it bends over to the east like a flame and its tip hangs out past its
    own foot. Every course of it is level."""
    W, H, D = 64, 52, 56
    k = Craft(c.build('pyramid_first_try', (W, H, D), 'the first pyramid the copying made. It was built in one season with the line still swinging at its widest, and each course was set level on a day when level was '
                                                      'somewhere else.'))
    cx, cz, high = 23, 28, 43

    def half(y):
        return 17.6 * (1 - y / 47.5)

    def middle(y):
        # Two courses at a time, since a course is what they put down in a day.
        t = smooth((y // 2 * 2) / 36)
        return cx + 26 * t, cz - 4 * math.sin(t * math.pi) - 1 * t

    def inside(x, y, z, less=0.0):
        mx, mz = middle(y)
        return max(abs(x - mx), abs(z - mz)) <= half(y) - less

    k.ground(DUST, edge=6)
    for y in range(0, high + 1):
        for x in range(W):
            for z in range(D):
                if inside(x, y, z):
                    ragged = 11 + 3 * math.sin(x * 0.7 + z * 0.9) + (2 if (x * 7 + z * 13) % 5 == 0 else 0)
                    joint = y % 2 == 0 and (x + z + y * 3) % 6 == 0
                    k.set(x, y, z, CASE if y < ragged else CORE if not joint else CHALK)
    # The line that was to be its middle, painted up the front for as long as the front was there.
    for y in range(4, 19):
        for z in range(D - 1, 0, -1):
            if not k.empty(cx, y, z):
                k.set(cx, y, z, RED)
                break
    # In at the front, low, with a lintel of rough stone.
    k.air(cx - 1, 1, 34, cx, 3, 49)
    k.fill(cx - 2, 1, 44, cx - 2, 3, 46, CORE).fill(cx + 1, 1, 44, cx + 1, 3, 46, CORE).fill(cx - 2, 4, 43, cx + 1, 5, 46, CORE).set(cx, 5, 46, RED).set(cx, 4, 46, RED)
    k.fill(cx - 1, 0, 34, cx, 0, 49, CORE)
    # The room at the bottom: two piers and what they measured with.
    k.air(11, 1, 21, 34, 6, 34)
    k.fill(11, 0, 21, 34, 0, 34, {CASE: 5, CORE: 2})
    for x in (17, 28):
        for z in (24, 31):
            k.fill(x, 1, z, x, 6, z, CORE).set(x, 1, z, CASE).set(x, 6, z, CASE)
    k.fill(13, 0, 28, 32, 0, 28, RED).fill(cx, 0, 22, cx, 0, 33, RED)
    k.table(30, 1, 22, 3, 2, 'oak', things=('candle[candles=3,lit=true]', 'flower_pot'))
    k.note(28, 1, 22, 'Course Book', 'COURSE 1. Level.', 'COURSE 2. Level.', 'COURSE 3 to COURSE 19. Level. The foreman says he has never seen it go so well.',
           'COURSE 20. Level. We have walked round to the front to have a look at it.', 'It is all level. We have checked it twice. It is only that each of them is level with something else.', facing='south')
    k.set(32, 1, 33, JAR).set(33, 1, 33, 'barrel[facing=up]').set(33, 1, 32, JAR).set(33, 2, 33, JAR).set(12, 1, 33, 'cauldron').set(11, 1, 33, JAR).set(11, 1, 32, JAR)
    for x, z in ((14, 23), (32, 27), (20, 33)):
        k.set(x, 6, z, 'lantern[hanging=true]')
    # Up through it, eastwards, as the stone goes: a stair, a place to breathe, and a stair.
    k.flight(15, 1, 25, 'east', 14, 2, STEP, under=CORE, head=4)
    k.air(29, 15, 25, 30, 18, 26).fill(29, 14, 25, 30, 14, 26, CORE)
    k.flight(31, 15, 25, 'east', 13, 2, STEP, under=CORE, head=4)
    for x, y in ((19, 9), (25, 15), (35, 23), (40, 27)):
        k.set(x, y, 24, 'lantern').set(x, y - 1, 24, CORE)
    # Half way: a cell with a mark for every day. They drift over to the right.
    k.air(26, 15, 17, 34, 18, 23).fill(26, 14, 17, 34, 14, 23, CORE)
    k.air(29, 15, 24, 30, 17, 24)
    for i in range(9):
        k.set(26 + i, 15 + (0 if i < 2 else 1 if i < 5 else 2 if i < 7 else 3), 16, RED)
    k.bed(27, 15, 18, 'west', 'white').set(26, 15, 20, 'barrel[facing=up]').set(26, 16, 20, 'candle[candles=2,lit=true]')
    k.loot(33, 15, 18, 'west', kind='barrel')
    k.set(34, 15, 21, 'crafting_table').set(34, 15, 22, JAR).set(30, 18, 20, 'lantern[hanging=true]')
    # And at the top a room that looks straight down, since there is nothing under it.
    for y in range(28, 33):
        for x in range(40, 58):
            for z in range(18, 36):
                if inside(x, y, z, 1.7) or z in (25, 26) and x < 48 and inside(x, y, z, 0.9):
                    k.set(x, y, z, 'air')
                elif y == 28 and inside(x, 27, z):
                    pass
    for x in range(40, 56):
        for z in range(18, 34):
            if inside(x, 27, z, 1.0) and not (x < 44 and z in (25, 26)):
                k.set(x, 27, z, {CASE: 3, CORE: 2})
    k.air(50, 28, 24, 57, 31, 27)
    k.fill(52, 27, 24, 56, 27, 27, PLANK).fill(57, 27, 25, 57, 27, 26, PLANK)
    k.set(56, 28, 24, 'oak_fence').set(56, 28, 27, 'oak_fence').set(55, 28, 24, 'oak_fence').set(55, 28, 27, 'oak_fence')
    k.loot(49, 28, 28, 'north')
    k.set(48, 28, 28, JAR).set(47, 32, 26, 'lantern[hanging=true]')
    k.set(47, 28, 22, 'spruce_stairs[facing=west]')
    k.note(49, 28, 22, 'From the Top', 'You can see the big one from here. They started that when they had finished with this.', 'Down is over there now. When we began it was under the door.', facing='south')
    # The tip of it, and the line that hangs from it. It hangs where the middle ought to have been, if this were the top of anything.
    mx, mz = middle(high)
    tx, tz = round(mx), round(mz)
    k.fill(tx, high + 1, tz, tx, high + 4, tz, 'oak_fence').set(tx + 1, high + 4, tz, 'red_wool').set(tx + 2, high + 4, tz, 'red_wool').set(tx + 1, high + 3, tz, 'red_wool')
    k.fill(tx + 1, 39, tz, 59, 39, tz, LONG_X)
    k.fill(59, 5, tz, 59, 38, tz, ROPE_Y).set(59, 4, tz, 'waxed_copper_block').set(59, 3, tz, 'waxed_cut_copper').set(59, 2, tz, 'lightning_rod[facing=down]')
    k.disc(59, 0, tz, 2, RED).set(59, 0, tz, CASE)
    # Three props under the side that hangs over, each on a stone.
    for z in (17, 24, 32):
        k.fill(51, 0, z - 1, 53, 1, z + 1, CORE)
        for i in range(30):
            x, y = 52 - i * 0.16, 2 + i
            if k.empty(round(x), y, z):
                k.set(round(x), y, z, POST)
            else:
                break
    # What is left of the works: a ramp of sand and brick on the west side, a shed and stones nobody will need.
    for i in range(16):
        for z in range(6, 12):
            k.fill(4 + i, 0, z, 4 + i, max(0, i // 2), z, WALL if z in (6, 11) else 'packed_mud')
    for i in range(16):
        if i % 2:
            k.fill(4 + i, i // 2 + 1, 7, 4 + i, i // 2 + 1, 10, 'mud_brick_slab')
    k.fill(20, 0, 6, 22, 7, 11, WALL)
    stone(k, 17, 8, 9, CORE)
    k.fill(20, 1, 12, 21, 5, 12, 'air')
    for i in range(8):
        k.fill(23, i, 7, 23, i, 10, 'packed_mud') if k.empty(23, i, 8) else None
    stone(k, 8, 1, 45, CASE, 'z')
    stone(k, 13, 1, 51, CORE)
    awning(k, 34, 47, 41, 52, 1, 3)
    k.table(36, 1, 49, 3, 2, 'oak', things=('candle[candles=1,lit=true]',), chairs='spruce_stairs')
    k.set(40, 1, 51, 'barrel[facing=up]').set(35, 1, 51, JAR).set(40, 1, 48, 'cartography_table')
    k.rubble(54, 44, 4, {CORE: 2, CASE: 1}).rubble(5, 24, 3, {CASE: 1, CHALK: 1})
    k.path([(cx, 54), (cx, 48)], 3, {'packed_mud': 3, SAND: 2})
    k.scatter(0, 0, W - 1, D - 1, 1, ['short_dry_grass', 'dead_bush', 'short_dry_grass'], 0.02, on=('pyramid_sand', 'pyramid_chalk'))
    return finish(k)


# the one in the dunes

def dry_barge(c):
    """A river barge with both ends turned up, sitting on top of a dune a long way from any river, still loaded and still tied up."""
    W, H, D = 66, 40, 44
    k = Craft(c.build('pyramid_dry_barge', (W, H, D), 'a stone barge that was on the river when the bob swung as far south as it goes. The river leaned over the bank and came back without it.'))
    mx, mz, keel = 33, 20, 7

    def shape(x):
        u = (x - mx) / 28.0
        a = abs(u)
        if a > 1:
            return None
        return 7.4 * (1 - a ** 2.5) ** 0.7, keel + 11 * a ** 3.0, keel + 6 + 9 * a ** 2.6

    def heel(z):
        return round((z - mz) * 0.13)

    # The dune under it: long, steep on the side out of the wind and rippled on the other.
    for x in range(W):
        for z in range(D):
            r = math.hypot((x - mx) / 33.0, (z - mz + 1) / 20.0)
            if r < 1:
                top = 8.6 * smooth((1 - r) * 1.5) + 0.7 * math.sin(z * 0.9 + 2 * math.sin(x * 0.13)) * (1 - r)
                for y in range(0, max(1, round(top)) + 1):
                    k.set(x, y, z, SAND if (x * 3 + y * 5 + z) % 19 else 'smooth_sandstone')
    strake = ('spruce_planks', 'oak_planks', 'spruce_planks', 'stripped_spruce_wood', 'oak_planks', 'stripped_oak_wood')
    deck = {}
    for x in range(4, 63):
        now = shape(x)
        if now is None:
            continue
        wide, low, rail = now
        for z in range(int(mz - wide) - 1, int(mz + wide) + 2):
            off = abs(z - mz) / max(0.6, wide)
            if off > 1.02:
                continue
            bottom = low + (rail - low) * off ** 3.2
            y0, y1 = round(bottom) + heel(z), round(rail) + heel(z)
            hull = off > 1 - 1.05 / max(1.0, wide)
            for y in range(y0, y1 + 1):
                if hull or y == y0:
                    k.set(x, y, z, strake[(y - heel(z)) % 6] if y < y1 - 1 else RED if y == y1 - 1 else LONG_X)
                else:
                    k.set(x, y, z, 'air')
            if not hull:
                k.fill(x, y0 + 1, z, x, y1 + 8, z, 'air')
                d = keel + 5 + heel(z) + max(0, round(rail) - keel - 6)
                if d > y0:
                    deck[x, z] = d
                    k.set(x, d, z, PLANK if x % 6 else 'stripped_spruce_wood')
    # Both ends turn up and curl in over the deck, bound with rope and gilt at the tip.
    for side in (-1, 1):
        pts = [(28, 17), (30, 21), (30.6, 25), (29.6, 29), (27, 31.4), (24.2, 31.2)]
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
            n = 8
            for i in range(n + 1):
                x, y = mx + side * (a0 + (a1 - a0) * i / n), b0 + (b1 - b0) * i / n
                for dz in (-1, 0, 1):
                    if dz == 0 or y < 28:
                        k.set(round(x), round(y), mz + dz, 'spruce_planks' if round(y) % 4 else 'brown_wool')
        k.set(round(mx + side * 23.4), 31, mz, 'waxed_cut_copper').set(round(mx + side * 23.4), 30, mz, 'waxed_copper_bulb[lit=true]')
    dy = keel + 5
    # The house on deck: mats on poles, a cloth over it, everything stowed for a long day.
    for x in range(13, 23):
        for z in range(mz - 4, mz + 5):
            if (x, z) not in deck:
                continue
            edge = x in (13, 22) or z in (mz - 4, mz + 4)
            base = deck[x, z]
            corner = x in (13, 22) and z in (mz - 4, mz + 4)
            if edge:
                k.fill(x, base + 1, z, x, dy + 5, z, POST if corner or x == 17 and z != mz else 'bamboo_mosaic')
            k.set(x, dy + 6, z, CLOTH if (x + z) % 4 else 'light_gray_wool')
            if z in (mz - 4, mz + 4):
                k.set(x, dy + 5, z, 'light_gray_wool')
    sill = deck[22, mz]
    k.air(22, sill + 1, mz - 1, 22, sill + 3, mz).fill(22, sill + 4, mz - 1, 22, sill + 4, mz, LONG_Z)
    up = sill + 1

    def over(*spots):
        """The first free course over the deck, which climbs towards the stern."""
        return max(deck[q] for q in spots) + 1
    for z, colour in ((mz - 3, 'white'), (mz + 1, 'brown')):
        y = over((14, z), (15, z))
        k.set(15, y, z, colour + '_bed[facing=west,part=foot]').set(14, y, z, colour + '_bed[facing=west,part=head]')
    k.set(18, over((18, mz - 3)), mz - 3, JAR).set(19, over((19, mz - 3)), mz - 3, JAR).set(21, up, mz - 3, 'barrel[facing=up]').set(21, up + 1, mz - 3, 'candle[candles=3,lit=true]')
    k.set(17, dy + 5, mz, 'lantern[hanging=true]')
    k.note(18, over((18, mz + 1)), mz + 1, 'Bill of Lading', 'CARGO: one beam, granite. FROM: the quarry. TO: the landing stage. DISTANCE: we could see it from where we set off.',
           'DAY 1. Halfway over, down was somewhere else for about a minute. The river went to look and we were on it.', 'It put us down very gently. Then it went home. Nobody spilled anything.',
           'DAY 2. Tied up. It seemed the right thing to do.', 'DAY 5. We are not lost. We know exactly where we are. It is the river that is somewhere else.', facing='north')
    # The mast of two legs, with the yard let down on to the roof and the sail rolled round it.
    for i in range(17):
        for side in (-1, 1):
            z = mz + side * (5.4 - i * 0.31)
            k.set(27, dy + 1 + heel(round(z)) + i, round(z), POST)
    k.fill(27, dy + 17, mz - 1, 27, dy + 19, mz + 1, 'brown_wool').set(27, dy + 20, mz, 'waxed_copper_bulb[lit=true]')
    k.fill(27, dy + 9, mz - 3, 27, dy + 9, mz + 3, LONG_Z)
    for i in range(12):
        k.soft(27 - i, dy + 18 - round(i * 0.85), mz, ROPE_X)
        k.soft(28 + i, dy + 18 - round(i * 0.5), mz, ROPE_X)
    k.fill(18, dy + 7, mz - 6, 18, dy + 7, mz + 6, LONG_Z)
    for z in range(mz - 6, mz + 7):
        k.set(19, dy + 7, z, CLOTH if z % 3 else 'brown_wool')
    # The beam. It was in the middle when they set off. One end has gone through the side.
    for i in range(27):
        x, z = 31 + i, mz - 3 + i * 0.30
        for dz in (0, 1, 2):
            for h in (2, 3, 4):
                k.set(x, dy + h, round(z) + dz, 'polished_granite' if (i + dz) % 7 else 'granite')
        if i % 7 == 3:
            for dz in range(-1, 4):
                k.set(x, dy + 5, round(z) + dz, ROPE_Z)
        if i in (2, 9, 16):
            base = dy + 1
            k.fill(x, base, round(z) - 1, x, base, round(z) + 3, LONG_Z)
    for x, z in list(deck):
        for y in range(deck[x, z] + 1, dy + 2):
            if k.empty(x, y, z) and 31 <= x <= 52 and abs(z - (mz - 2 + (x - 31) * 0.3)) < 2.2:
                k.soft(x, y, z, LONG_Z)
    # Two steering oars at the back, each on a post of its own, with the blades in the sand.
    for side in (-1, 1):
        for i in range(19):
            x, y, z = round(13 - i * 0.55), round(21 - i * 0.8), mz + side * round(4.4 + i * 0.12)
            k.set(x, y, z, LONG_X if i < 13 else 'spruce_planks')
            if i >= 13:
                k.set(x, y - 1, z, 'spruce_planks').set(x, y + 1, z, 'spruce_planks')
        k.fill(11, 15, mz + side * 5, 11, 19, mz + side * 5, POST).set(11, 20, mz + side * 5, 'brown_wool')
    # Down into the hold: jars, grain and a little of the river.
    k.air(24, dy, mz, 25, dy, mz + 1)
    for y in range(keel + 1, dy + 1):
        k.set(24, y, mz + 1, 'ladder[facing=north]').soft(24, y, mz + 2, 'spruce_planks')
    for x in range(20, 46):
        for z in range(mz - 5, mz + 6):
            if (x, z) in deck and k.empty(x, keel + 1, z) and not k.empty(x, keel, z) and (x, z) not in ((24, mz + 1), (24, mz), (25, mz), (25, mz + 1)):
                roll = (x * 31 + z * 17) % 23
                if z < mz - 1 and x < 34:
                    k.set(x, keel + 1, z, 'hay_block' if roll % 2 else 'hay_block[axis=x]')
                    if roll % 3 == 0:
                        k.set(x, keel + 2, z, 'hay_block')
                elif z > mz + 1 and roll < 9:
                    k.set(x, keel + 1, z, JAR if roll % 2 else 'barrel[facing=up]')
    k.set(28, dy - 1, mz, 'lantern[hanging=true]').set(38, dy - 1, mz, 'lantern[hanging=true]')
    k.loot(43, keel + 1, mz, 'west')
    k.loot(20, keel + 1, mz, 'east', kind='barrel')
    # Up to the deck from the sand, over a plank with cleats.
    for i in range(13):
        y, z = 1 + i, 40 - i
        for x in (29, 30):
            k.set(x, y, z, 'oak_stairs[facing=north]')
            k.fill(x, y + 1, z, x, y + 4, z, 'air')
            if k.empty(x, y - 1, z) and y > 1:
                k.set(x, y - 1, z, 'oak_stairs[facing=south,half=top]')
    k.air(29, dy + 2, 25, 30, dy + 5, 28)
    k.fill(29, dy + 1, 25, 30, dy + 1, 27, PLANK)
    # Tied to a post on the next dune.
    k.mound(60, 6, 6, 4, SAND)
    k.fill(60, 3, 6, 60, 7, 6, POST).fill(59, 6, 6, 61, 6, 6, 'brown_wool').fill(60, 6, 5, 60, 6, 7, 'brown_wool')
    for i in range(15):
        t = i / 14
        k.soft(round(61 - 1 * t), round(18 + (7 - 18) * t - 2.0 * math.sin(math.pi * t)), round(19 + (7 - 19) * t), ROPE_Z)
    # The ribs of the river's last visit: a line of shells and a net hung out to dry.
    for x in range(6, 60):
        z = 37 + round(1.2 * math.sin(x * 0.2))
        if (x * 7) % 5 < 3 and 0 <= z < D:
            k.soft(x, 0, z, CHALK)
    k.scatter(0, 0, W - 1, D - 1, 1, ['short_dry_grass', 'dead_bush'], 0.012, on=('pyramid_sand',))
    return finish(k)


# the one that stands up

def standing_well(c):
    """A well whose water got up out of it and stayed up: a column of water as high as a tower with a pond on the end of it, a raft on the pond and a
    chest on the raft."""
    W, H, D = 50, 50, 50
    k = Craft(c.build('pyramid_high_well', (W, H, D), 'a well that was full to the brim on a day when down was up for the length of a breath. The water went, liked it there and has not come back.'))
    cx, cz, top = 25, 25, 36

    def at(y):
        t = y / top
        return cx + 3.4 * math.sin(t * math.pi * 1.1), cz - 2.2 * math.sin(t * math.pi * 1.7)

    k.ground(DUST, edge=5)
    # Three steps up to the rim, eight sides, and a skirt of brick.
    for y, r, block in ((0, 11.5, WALL), (1, 10.2, ROUGH), (2, 8.8, ROUGH), (3, 7.4, {CASE: 5, CORE: 1})):
        for x in range(W):
            for z in range(D):
                dx, dz = abs(x - cx), abs(z - cz)
                if max(dx, dz, (dx + dz) * 0.72) <= r:
                    k.set(x, y, z, block)
    for x in range(W):
        for z in range(D):
            dx, dz = abs(x - cx), abs(z - cz)
            e = max(dx, dz, (dx + dz) * 0.72)
            if 3.4 < e <= 4.9:
                k.set(x, 4, z, CASE).set(x, 5, z, STEP + '[facing=%s]' % ('east' if x < cx else 'west') if dx >= dz else STEP + '[facing=%s]' % ('south' if z < cz else 'north'))
    # Two gaps in the rim to get in at.
    for z in range(cz - 1, cz + 2):
        for x in (*range(cx - 6, cx - 3), *range(cx + 4, cx + 7)):
            k.set(x, 4, z, 'air').set(x, 5, z, 'air')
    water = set()
    for y in range(1, top + 1):
        ax, az = at(y)
        r = 3.3 if y < 5 else 2.5 + 0.35 * math.sin(y * 0.8)
        for x in range(W):
            for z in range(D):
                if math.hypot(x - ax, z - az) <= r and (y > 4 or max(abs(x - cx), abs(z - cz)) <= 3):
                    water.add((x, y, z))
    px, pz = at(top)
    px, pz = round(px), round(pz)
    for i, r in enumerate((4.6, 7.4, 9.4, 10.6)):
        for x in range(W):
            for z in range(D):
                d = math.hypot(x - px, z - pz) + 0.8 * math.sin(math.atan2(z - pz, x - px) * 3 + 1)
                if d <= r:
                    water.add((x, top + 1 + i, z))
    surface = top + 4
    for x, y, z in water:
        k.set(x, y, z, 'water')
    # Nothing holds it that anybody can see. The light in it is what is left of the day it happened.
    for y in range(3, top, 4):
        ax, az = at(y)
        k.set(round(ax), y, round(az), 'light[level=13,waterlogged=true]')
    for dx, dz in ((-5, 0), (5, 1), (0, -5), (1, 6), (-1, 0)):
        k.set(px + dx, top + 2, pz + dz, 'light[level=12,waterlogged=true]')
    for x, y, z in water:
        for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
            at_ = (x + dx, y + dy, z + dz)
            if at_ not in water and k.empty(*at_) and at_[1] > 0:
                k.set(*at_, 'structure_void')
    # The raft: reeds in bundles, a mat to sit on, a rod nobody has pulled in.
    for x in range(px - 3, px + 4):
        for z in range(pz - 2, pz + 3):
            end = abs(x - px) == 3
            if end and abs(z - pz) == 2:
                continue
            k.set(x, surface, z, 'bamboo_block[axis=x]' if (z - pz) % 2 == 0 else 'stripped_bamboo_block[axis=x]')
    k.fill(px - 2, surface, pz - 2, px - 2, surface, pz + 2, 'brown_wool').fill(px + 2, surface, pz - 2, px + 2, surface, pz + 2, 'brown_wool')
    k.fill(px - 1, surface + 1, pz + 1, px - 1, surface + 5, pz + 1, 'oak_fence').set(px, surface + 5, pz + 1, 'lantern[hanging=true]').set(px - 1, surface + 6, pz + 1, 'oak_fence').set(px, surface + 6, pz + 1, 'oak_fence')
    k.loot(px - 1, surface + 1, pz - 1, 'east')
    k.set(px + 1, surface + 1, pz - 1, JAR).set(px + 1, surface + 1, pz + 1, 'white_carpet').set(px, surface + 1, pz - 2, 'oak_fence').set(px, surface + 2, pz - 2, 'oak_fence')
    k.note(px + 1, surface + 1, pz, 'On the Raft', 'It is a very good well. It was forty feet deep. It is still forty feet, only the other way.', 'There are fish in it. They have been told nothing and we are not going to be the ones.',
           'If you hear the big line creak, sit down.', facing='west')
    for i in range(26):
        a, r = i * 2.4, 4.6 + (i * 7 % 5)
        x, z = round(px + math.cos(a) * r), round(pz + math.sin(a) * r)
        if (x, surface, z) in water and k.empty(x, surface + 1, z) and i % 4:
            k.set(x, surface + 1, z, 'lily_pad')
    # Two sweeps for lifting water, which is not needed now. The buckets hang in the wrong direction.
    for sx, sz, way in ((10, 36, 1), (39, 13, -1)):
        k.fill(sx, 0, sz, sx, 1, sz, CORE).fill(sx, 2, sz - 1, sx, 8, sz - 1, POST).fill(sx, 2, sz + 1, sx, 8, sz + 1, POST).set(sx, 8, sz, LONG_Z)
        for i in range(-6, 12):
            k.set(sx + way * i, 9 + round(i * 0.45), sz, LONG_X)
        k.fill(sx - way * 7, 4, sz - 1, sx - way * 6, 6, sz + 1, 'packed_mud').set(sx - way * 6, 7, sz, 'packed_mud')
        k.fill(sx + way * 12, 9, sz, sx + way * 12, 13, sz, ROPE_Y).set(sx + way * 12, 8, sz, 'cauldron')
    # The keeper of the well lives beside it: a house of one room, with a stair to its roof.
    k.fill(4, 0, 5, 16, 0, 14, WALL)
    k.ring(5, 1, 6, 15, 5, 13, WALL)
    k.air(6, 1, 7, 14, 5, 12)
    k.fill(5, 6, 6, 15, 6, 13, WALL).ring(5, 7, 6, 15, 7, 13, 'mud_brick_wall')
    k.air(9, 1, 13, 10, 3, 13).fill(8, 4, 13, 11, 4, 13, LONG_X)
    k.air(7, 3, 6, 7, 4, 6).air(13, 3, 6, 13, 4, 6).air(5, 3, 9, 5, 4, 9)
    for x in range(6, 15, 2):
        k.fill(x, 5, 7, x, 5, 12, LONG_Z)
    k.bed(7, 1, 8, 'west', 'white').set(6, 1, 10, JAR).set(6, 1, 11, JAR).set(6, 2, 10, 'candle[candles=1,lit=true]')
    k.table(12, 1, 8, 2, 1, 'oak', things=('candle[candles=2,lit=true]',), chairs='spruce_stairs')
    k.loot(14, 1, 12, 'west', kind='barrel')
    k.set(14, 1, 11, 'smoker[facing=west]').set(10, 5, 9, 'lantern[hanging=true]')
    k.flight(17, 1, 14, 'north', 6, 2, 'mud_brick_stairs', under=WALL, head=3)
    k.air(15, 7, 7, 16, 9, 8).fill(16, 6, 7, 16, 6, 8, WALL)
    k.set(8, 7, 8, JAR).set(9, 7, 8, JAR).set(12, 7, 11, 'white_wool').set(13, 7, 11, 'white_wool')
    # A garden that gets its water from above on some days.
    for x in range(31, 44):
        for z in range(33, 43):
            if x in (31, 43) or z in (33, 42):
                k.set(x, 1, z, 'mud_brick_wall') if (x + z) % 9 else k.set(x, 1, z, 'mud_bricks')
            elif x % 4 == 3:
                k.set(x, 0, z, 'mud')
            else:
                k.set(x, 0, z, 'farmland[moisture=7]').set(x, 1, z, 'wheat[age=%d]' % (4 + (x * z) % 4) if x % 4 != 1 else 'beetroots[age=%d]' % (z % 4))
    k.air(37, 1, 33, 37, 2, 33)
    for z in range(34, 42):
        k.set(37, 0, z, 'mud').set(37, 1, z, 'air')
    palm(k, 29, 1, 41, 8, (2, 1))
    palm(k, 45, 1, 31, 7, (-1, -2))
    palm(k, 20, 1, 6, 9, (1, -1))
    k.path([(25, 49), (25, 37)], 3, {'packed_mud': 3, CORE: 1}).path([(10, 15), (16, 21)], 2, {'packed_mud': 3, SAND: 1})
    k.fill(33, 1, 24, 36, 1, 24, 'cauldron').set(34, 1, 26, JAR).set(35, 1, 26, JAR).set(13, 1, 27, JAR).set(13, 1, 28, JAR).set(12, 1, 27, JAR)
    k.scatter(0, 0, W - 1, D - 1, 1, ['short_dry_grass', 'dead_bush'], 0.02, on=('pyramid_sand', 'pyramid_chalk'))
    return finish(k)


# the one that is finished

def finished_one(c):
    """A walled court with the whole country in it at a twentieth of its size, and in the middle the pyramid as it is meant to be, white to the top with
    a gold cap that shines. Somebody goes over it with a cloth every day."""
    W, H, D = 66, 40, 66
    k = Craft(c.build('pyramid_small_one', (W, H, D), 'the builders kept a model so that everybody knew what they were doing. The copying finished that one, because it was small enough.'))
    m, half, high = 33, 20, 25
    k.ground(DUST, edge=4)
    k.fill(5, 0, 5, 61, 0, 61, {SAND: 8, CHALK: 1})
    # The wall round it, thick enough to walk on, with a gate between two towers.
    for x in range(4, 63):
        for z in range(4, 63):
            e = min(x - 4, 62 - x, z - 4, 62 - z)
            if e < 3:
                k.fill(x, 0, z, x, 5, z, WALL if e == 0 else ROUGH)
                if e == 0:
                    k.set(x, 6, z, BRICK if (x + z) % 4 < 2 else 'mud_brick_slab')
                    if (x + z) % 8 == 0:
                        for i, (px, pz) in enumerate(((x - 1, z), (x + 1, z), (x, z - 1), (x, z + 1))):
                            if min(px - 4, 62 - px, pz - 4, 62 - pz) == -1:
                                k.fill(px, 0, pz, px, 4, pz, BRICK)
    for side in (-1, 1):
        for x in range(m + side * 4 - 3 * (side < 0), m + side * 4 + 3 * (side > 0) + 1):
            for z in range(58, 65):
                for y in range(0, 14):
                    if abs(x - (m + side * 5.5)) <= 2 - y * 0.03 and abs(z - 61) <= 3 - y * 0.06:
                        k.set(x, y, z, BRICK if y % 5 else 'smooth_sandstone')
        k.fill(m + side * 4 - 3 * (side < 0), 14, 59, m + side * 4 + 3 * (side > 0), 14, 63, 'smooth_sandstone_slab')
        k.set(m + side * 5, 15, 61, 'oak_fence').set(m + side * 5, 16, 61, 'oak_fence').set(m + side * 5 + 1, 16, 61, 'red_wool')
    k.air(m - 2, 1, 58, m + 2, 7, 64).fill(m - 2, 0, 58, m + 2, 0, 64, CORE)
    k.fill(m - 3, 8, 60, m + 3, 8, 62, LONG_X).fill(m - 3, 9, 60, m + 3, 9, 62, 'smooth_sandstone').set(m, 7, 61, 'lantern[hanging=true]')
    k.path([(m, 65), (m, 60)], 5, {'packed_mud': 3, CORE: 1})
    # The desert floor, with the plan of it all drawn over it in red.
    k.fill(7, 0, 7, 59, 0, 59, {SAND: 1})
    for i in range(7, 60):
        k.set(i, 0, i, RED).set(i, 0, 66 - i, RED)
    k.ring(m - 22, 0, m - 22, m + 22, 0, m + 22, RED)
    # The pyramid itself. Five up and four in, as the big one.
    def width(y):
        return half - y * 0.8

    for y in range(0, high + 1):
        w = width(y)
        n = int(w + 0.5)
        for x in range(m - n, m + n + 1):
            for z in range(m - n, m + n + 1):
                k.set(x, y, z, CASE)
        if y >= high - 4:
            k.fill(m - n, y, m - n, m + n, y, m + n, 'ochre_froglight' if y < high - 1 else 'gold_block')
    # The slope between the steps, so that it is smooth where the big one is smooth.
    for y in range(1, high - 3):
        n, under = int(width(y) + 0.5), int(width(y - 1) + 0.5)
        if under > n:
            for i in range(-n, n + 1):
                k.set(m + i, y, m + n + 1, STEP + '[facing=north]').set(m + i, y, m - n - 1, STEP + '[facing=south]')
                k.set(m + n + 1, y, m + i, STEP + '[facing=west]').set(m - n - 1, y, m + i, STEP + '[facing=east]')
    # A way in, where the big one has its door. For the small one it is a squeeze.
    k.air(m, 1, m + 6, m, 2, m + half + 1).fill(m, 0, m + 6, m, 0, m + half, CORE)
    k.fill(m - 1, 1, m + half, m - 1, 3, m + half, RED).fill(m + 1, 1, m + half, m + 1, 3, m + half, RED).set(m, 3, m + half, RED)
    k.air(m - 4, 1, m - 4, m + 4, 5, m + 5).fill(m - 4, 0, m - 4, m + 4, 0, m + 5, {CORE: 3, CASE: 1})
    for x in (m - 4, m + 4):
        for z in (m - 3, m + 1, m + 4):
            k.fill(x, 1, z, x, 5, z, CORE)
    k.set(m - 3, 1, m - 4, JAR).set(m - 2, 1, m - 4, JAR).set(m + 3, 1, m - 4, 'barrel[facing=up]').set(m + 3, 2, m - 4, 'candle[candles=2,lit=true]').set(m, 5, m, 'lantern[hanging=true]')
    k.table(m + 2, 1, m + 3, 2, 1, 'oak', things=('flower_pot',))
    k.air(m - 3, 14, m - 3, m + 3, 18, m + 3).fill(m - 3, 13, m - 3, m + 3, 13, m + 3, 'polished_granite')
    # Up a shaft in the back wall, which is the grand gallery at this size.
    k.air(m, 1, m - 5, m, 16, m - 5).air(m, 1, m - 4, m, 3, m - 4).air(m, 14, m - 4, m, 16, m - 4)
    for y in range(0, 14):
        k.set(m, y, m - 6, CASE)
        if y:
            k.set(m, y, m - 5, 'ladder[facing=south]')
    k.set(m, 0, m - 5, CORE).set(m, 13, m - 4, 'polished_granite').set(m, 14, m - 6, CASE).set(m, 15, m - 6, CASE)
    k.fill(m - 1, 14, m - 0, m + 1, 14, m + 2, STEP + '[facing=south]').set(m, 14, m + 1, CASE).set(m, 15, m + 1, 'candle[candles=4,lit=true]')
    for dx, dz, way in ((-1, 0, 'east'), (1, 0, 'west'), (0, -1, 'south'), (0, 1, 'north')):
        k.set(m + dx, 14, m + 1 + dz, STEP + '[facing=%s]' % way)
    for dx in (-1, 1):
        for dz in (0, 2):
            k.set(m + dx, 14, m + dz, 'smooth_quartz_slab')
    k.loot(m - 3, 14, m + 1, 'east')
    k.note(m + 3, 14, m + 1, 'The Small One', 'It took four of us six weeks and it is finished. You may go up and look at the cap, there is nothing else to do to it.', 'We show it to everybody who asks what the big one is going to be like.',
           'On some mornings there is a line hanging over it as thin as a hair. We dust round that.', facing='west')
    for x, z in ((m - 3, m - 3), (m + 3, m + 3)):
        k.set(x, 18, z, 'lantern[hanging=true]')
    # The river: two blocks of water with the green on both sides of it, a quay and a barge.
    for x in range(7, 60):
        z = 55 + round(math.sin(x * 0.16))
        k.fill(x, 0, z - 2, x, 0, z + 3, 'moss_block' if x % 3 else 'grass_block')
        k.set(x, 0, z, 'water').set(x, 0, z + 1, 'water')
        if (x * 5) % 7 < 3:
            k.soft(x, 1, z - 2, 'fern' if x % 2 else 'short_grass')
        if (x * 3) % 8 < 2:
            k.soft(x, 1, z + 2, 'moss_carpet')
    for z in range(52, 60):
        k.set(m - 1, 0, z, 'smooth_sandstone').set(m, 0, z, 'smooth_sandstone').set(m + 1, 0, z, 'smooth_sandstone')
        for x in (m - 1, m, m + 1):
            k.set(x, 1, z, 'air')
    k.set(m - 7, 1, 55 + round(math.sin((m - 7) * 0.16)), 'oak_slab').set(m - 6, 1, 55 + round(math.sin((m - 6) * 0.16)), 'oak_trapdoor[half=bottom]')
    # The streets: houses one block each. The court they stand in is among them.
    for i in range(6):
        for j in range(4):
            k.set(10 + i * 2, 1, 46 + j * 2, ('mud_brick_slab', 'packed_mud', 'mud_bricks', 'mud_brick_slab')[(i * 3 + j) % 4])
    k.set(20, 1, 44, 'smooth_sandstone_slab').set(21, 1, 44, 'flower_pot')
    # The cliffs and the quarry.
    for x in range(44, 58):
        for z in range(43, 51):
            h = 1 + min(4, (x - 44) // 3) + (x * 5 + z * 3) % 2
            if not (48 < x < 53 and z > 46):
                k.fill(x, 1, z, x, h, z, CHALK)
    k.fill(49, 1, 48, 52, 1, 48, 'polished_granite_slab')
    # The bob over it, on a boom of its own: a mast in the corner with a counterweight.
    k.fill(11, 0, 11, 13, 3, 13, CORE).fill(12, 4, 12, 12, 27, 12, POST).fill(11, 26, 12, 13, 26, 12, LONG_X)
    for i in range(-5, 30):
        k.set(round(12 + i * 0.75), round(27 + i * 0.28), round(12 + i * 0.75), 'stripped_oak_wood')
    k.fill(7, 22, 7, 9, 24, 9, 'packed_mud').set(8, 25, 8, ROPE_Y)
    k.fill(m, 29, m, m, 34, m, ROPE_Y).set(m, 28, m, 'waxed_cut_copper').set(m, 27, m, 'lightning_rod[facing=down]')
    k.fill(m, 35, m, m, 35, m, 'stripped_oak_wood')
    # Against the west side the drawing room, built on to the wall, and a stair up to the walk.
    k.fill(7, 0, 20, 15, 0, 40, {CORE: 3, CASE: 1})
    k.ring(7, 1, 20, 15, 5, 40, WALL).air(8, 1, 21, 14, 5, 39)
    k.fill(7, 6, 20, 15, 6, 40, 'oak_slab').fill(7, 6, 20, 7, 6, 40, ROUGH)
    for z in range(22, 40, 3):
        k.fill(8, 5, z, 14, 5, z, LONG_X)
    k.air(15, 1, 29, 15, 3, 30).fill(15, 4, 28, 15, 4, 31, LONG_Z)
    for z in (23, 26, 33, 36):
        k.air(15, 2, z, 15, 3, z).set(15, 1, z, BRICK)
    for z in range(21, 40, 2):
        k.fill(8, 1, z, 8, 3, z, 'chiseled_bookshelf[facing=east]').fill(8, 1, z + 1, 8, 3, z + 1, 'bookshelf') if z < 38 else None
    k.table(11, 1, 23, 2, 4, 'oak', things=('candle[candles=2,lit=true]', 'white_carpet'))
    k.table(11, 1, 33, 2, 4, 'oak', things=('white_carpet', 'candle[candles=1,lit=true]'))
    for z in (24, 26, 34, 36):
        k.set(13, 1, z, 'spruce_stairs[facing=east]')
    k.set(14, 1, 21, 'cartography_table').set(14, 1, 39, JAR).set(13, 1, 39, JAR).loot(12, 1, 39, 'north', kind='barrel')
    k.note(14, 1, 32, 'Scale', 'ONE TO TWENTY. We make everything twice, a small one and then a large one. The small ones all come out.', 'This room is in it. It is the flat stone beside the flower pot. If you look very closely at that you can see that the door is open.', facing='west')
    k.set(11, 5, 30, 'air').set(11, 5, 29, 'lantern[hanging=true]')
    k.flight(16, 1, 41, 'west', 5, 2, STEP, under=CORE, head=4)
    k.air(7, 6, 41, 11, 9, 42).fill(7, 5, 41, 11, 5, 42, CORE)
    k.air(6, 6, 7, 6, 9, 59)
    # Whoever dusts it: a ladder against the side, a pail, sand, cloths on a line and half a loaf.
    k.fill(54, 1, 28, 54, 3, 28, 'oak_fence').fill(54, 1, 36, 54, 3, 36, 'oak_fence')
    for z in range(29, 36):
        k.set(54, 3, z, ROPE_Z)
        if z % 2:
            k.set(54, 2, z, 'white_stained_glass_pane')
    k.set(56, 1, 30, 'cauldron').set(57, 1, 30, 'barrel[facing=up]').set(57, 1, 32, 'white_wool').set(57, 2, 32, 'white_carpet').set(56, 1, 34, 'spruce_stairs[facing=east]').set(57, 1, 35, JAR)
    k.bed(57, 1, 23, 'north', 'white')
    awning(k, 55, 21, 59, 25, 1, 3)
    for x, z in ((8, 8), (58, 8), (58, 58), (8, 58)):
        k.fill(x, 1, z, x, 2, z, CORE).set(x, 3, z, 'lantern')
    k.scatter(0, 0, W - 1, 3, 1, ['short_dry_grass', 'dead_bush'], 0.05, on=('pyramid_sand',)).scatter(0, 0, 2, D - 1, 1, ['short_dry_grass', 'dead_bush'], 0.05, on=('pyramid_sand',))
    return finish(k)


# where the bob comes down

def setting_floor(c):
    """The floor of the next course: a square marked out in red on the top of the pyramid with the stones for it standing round, a crane at each corner
    and one doorway, finished, that nothing has been built round yet."""
    W, H, D = 92, 34, 92
    k = Craft(c.build('pyramid_setting_floor', (W, H, D), 'the place the bob hangs over when it is at its lowest. The next course was going to begin here. It has been measured more often than any other floor there is.'))
    m = 45
    for x in range(W):
        for z in range(D):
            r, far = max(abs(x - m), abs(z - m)), math.hypot(x - m, z - m)
            if r > 45:
                continue
            slab = (x // 5 + z // 4 * 3) % 7
            seam = x % 5 == 0 or z % 4 == 0
            block = CORE if slab < 3 else CASE if slab < 6 else CHALK
            if far < 40:
                block = CASE if (slab + seam) % 5 else CORE
            k.set(x, 0, z, block)
    # The red: the edge of the course to come, its diagonals, its middle, and cubits along all of it.
    for i in range(-34, 35):
        for a, b in ((i, -34), (i, 34), (-34, i), (34, i)):
            k.set(m + a, 0, m + b, RED)
        if abs(i) > 3:
            k.set(m + i, 0, m + i, RED).set(m + i, 0, m - i, RED)
        if i % 4 == 0:
            for d in (35, 36) if i % 12 == 0 else (35,):
                k.set(m + i, 0, m + d, RED).set(m + i, 0, m - d, RED).set(m + d, 0, m + i, RED).set(m - d, 0, m + i, RED)
    k.disc(m, 0, m, 9, RED, inner=9).disc(m, 0, m, 20, RED, inner=20).disc(m, 0, m, 2, MARK).set(m, 0, m, RED)
    # Where it has touched the floor before. They filled the holes and smoothed them over.
    for x, z, r in ((m - 14, m + 9, 3.2), (m + 17, m - 6, 3.8), (m + 5, m + 22, 2.8), (m - 20, m - 17, 3.4)):
        k.disc(x, 0, z, r, {'packed_mud': 3, 'smooth_sandstone': 2}).set(x, 0, z, CORE)
    # The stones for it, on their runners, in a ring with gaps to come in by. Some are two deep and some have nothing on them.
    ring = []
    for side in range(4):
        for i in range(-5, 6):
            if i in (0, -5, 5) or (i + side * 2) % 5 == 3:
                continue
            ring.append((side, i))
    for side, i in ring:
        a, b = i * 7, 41
        x, z = ((m + a, m + b), (m + b, m + a), (m + a, m - b), (m - b, m + a))[side]
        rough = (i * 5 + side * 3) % 3 == 0
        if (i + side) % 6 == 0:
            for s in (-2, 2):
                k.fill(x - (3 if side % 2 == 0 else -s), 1, z - (-s if side % 2 == 0 else 3), x + (3 if side % 2 == 0 else s), 1, z + (s if side % 2 == 0 else 3), LONG_X if side % 2 == 0 else LONG_Z)
        else:
            stone(k, x, 1, z, CORE if rough else CASE, 'x' if side % 2 == 0 else 'z')
            if (i * 3 + side) % 4 == 0:
                k.fill(x - 2, 5, z - 2, x + 2, 7, z + 2, CASE).set(x, 6, z + 2, MARK)
    # A crane of two legs at each corner. They lean in and their ropes hang over the floor's edge.
    for sx in (-1, 1):
        for sz in (-1, 1):
            hx, hz = m + sx * 40, m + sz * 40
            for foot in ((3, -3), (-3, 3)):
                fx, fz = hx + foot[0] * sx * sz, hz + foot[1]
                tipx, tipz = m + sx * 37, m + sz * 37
                for t in range(47):
                    s = t / 46
                    k.set(round(fx + (tipx - fx) * s), 1 + round(24 * s), round(fz + (tipz - fz) * s), 'stripped_oak_wood')
            tipx, tipz = m + sx * 37, m + sz * 37
            k.fill(tipx - 1, 24, tipz - 1, tipx + 1, 26, tipz + 1, 'brown_wool').set(tipx, 27, tipz, 'waxed_copper_bulb[lit=true]')
            for t in range(26):
                s = t / 25
                k.soft(round(tipx + sx * 7.4 * s), 25 - round(24 * s), round(tipz + sz * 7.4 * s), ROPE_X if t % 2 else ROPE_Z)
            k.fill(tipx, 12, tipz, tipx, 23, tipz, ROPE_Y)
            k.fill(tipx - 1, 8, tipz - 1, tipx + 1, 10, tipz + 1, CASE).set(tipx, 11, tipz, 'brown_wool')
            k.fill(m + sx * 44, 1, m + sz * 44, m + sx * 44, 2, m + sz * 44, POST)
    # The doorway. It stands by itself on the north side, square and polished, and there is a sill.
    for sx in (-1, 1):
        k.fill(m + sx * 3, 1, 3, m + sx * 5, 9, 6, CASE).fill(m + sx * 3, 1, 7, m + sx * 3, 9, 7, RED)
        k.fill(m + sx * 6, 1, 3, m + sx * 6, 1 + 5, 6, CORE)
    k.fill(m - 5, 10, 3, m + 5, 12, 6, CASE).fill(m - 5, 13, 2, m + 5, 13, 7, 'smooth_quartz_slab').fill(m - 2, 9, 3, m + 2, 9, 6, CORE)
    k.fill(m - 2, 0, 3, m + 2, 0, 8, CASE).set(m, 11, 7, 'air')
    for dx, dy in ((0, 12), (-1, 11), (1, 11), (-2, 10), (-1, 10), (0, 10), (1, 10), (2, 10)):
        k.set(m + dx, dy, 6, RED)
    k.set(m - 4, 1, 8, CORE).set(m - 4, 2, 8, 'lantern').set(m + 4, 1, 8, CORE).set(m + 4, 2, 8, 'lantern')
    # What people brought up with them: a shelter on the east side, a table with the plan of this very floor, water, a bench to watch from.
    awning(k, 80, 38, 86, 50, 1, 4)
    k.table(82, 1, 41, 3, 2, 'oak', things=('candle[candles=3,lit=true]', 'white_carpet'))
    k.note(85, 1, 44, 'Setting Out', 'The square is right. We have measured it from every corner and then from the top. It is right to the width of a hair.', 'We have to stop at noon. The line comes over at noon, very low, and it takes the chalk with it.',
           'It is slowest at the bottom. Somebody put a hand on it once as it went by. It hummed.',
           'Do not stand where it is going. Stand where it has been.', facing='west')
    k.loot(85, 1, 47, 'west').loot(85, 1, 40, 'west', kind='barrel')
    k.set(82, 1, 48, 'cauldron').set(83, 1, 48, JAR).set(84, 1, 48, JAR)
    k.set(81, 1, 45, 'spruce_stairs[facing=east]').set(81, 1, 46, 'spruce_stairs[facing=east]')
    k.set(83, 4, 44, 'lantern[hanging=true]')
    # And a scaffold on the west side, high enough to look over the edge from.
    for x in (3, 8):
        for z in (38, 45, 52):
            k.fill(x, 1, z, x, 10, z, POST)
    k.fill(3, 6, 38, 8, 6, 52, PLANK).fill(3, 11, 38, 8, 11, 45, PLANK)
    k.rail([(8, 38), (3, 38), (3, 52), (8, 52)], 7, 'oak_fence').rail([(8, 45), (8, 38), (3, 38), (3, 45)], 12, 'oak_fence')
    k.flight(9, 1, 53, 'north', 6, 2, 'oak_stairs', head=4)
    k.fill(9, 6, 46, 10, 6, 47, PLANK).rail([(8, 41), (8, 44)], 7, 'oak_fence')
    for y in range(7, 12):
        k.set(4, y, 44, 'ladder[facing=south]').set(4, y, 43, 'oak_planks')
    k.air(4, 11, 44, 4, 11, 44).set(4, 11, 44, 'ladder[facing=south]').set(4, 12, 45, 'air')
    k.loot(6, 12, 40, 'south', kind='barrel').set(7, 12, 40, 'lantern').set(5, 7, 50, JAR).set(6, 7, 50, JAR).set(5, 7, 40, 'lantern')
    for x, z in ((24, 88), (66, 88), (88, 24), (88, 66), (24, 2), (66, 2)):
        k.fill(x, 1, z, x, 2, z, CORE).set(x, 3, z, 'campfire[lit=true]')
    k.lair((m, 1, m), (m, 1, 9))
    return finish(k)


def draw(c):
    first_try(c)
    dry_barge(c)
    standing_well(c)
    finished_one(c)
    setting_floor(c)
