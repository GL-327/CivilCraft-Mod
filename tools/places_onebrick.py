"""The places of One Brick, copy A7.

The thought they all belong to: this is one building site, and it has been going since the day somebody held a fire door open with a brick. Nobody ever told the builders to stop. They are the
size of people who lay bricks as large as villages, so every place is one thing they put down when they went for their tea, and it is still where they left it. The orders were cancelled, the
count is out by one and the mortar has not set, but the work is done properly.

  onebrick_chimney_row  three chimneys as high as church towers on the drawing for the houses they belong to. The houses were cancelled
  onebrick_tally_shed   an abacus as high as a block of flats. Four rows of four are sixteen, and there is a bead too many
  onebrick_top_course   the top of the wall, with its four corners up, the line stretched between them, the trowel stuck in the mortar and one brick still to lay. The Gaffer's
  onebrick_subject      the fire door, fifty high, and the brick that has kept it from shutting. What it opens on is the same door in the size it had
  onebrick_thin_point   the wall a flight of stairs was taken out of in one piece. One walks up the underside of what is gone and the crane still holds it, as far as the slings know
  onebrick_post         a hard hat propped on a brick, with the camp under it
  onebrick_mixer        the mixer, tipped to pour, with a hall in its drum and the plug beside it
"""

import math

import numpy as np

from craft import DIRS  # noqa: F401
from joinery import cart
from places_forms import winding
from places_titan import CHAIN, HANGING, LANTERN, TAU, Pose, Titan, bar, bend, chain_of, cube, cutout, egg, fuse, hoop, lathe, noise, rod  # noqa: F401

BRICK, SOOT, MORTAR, LINE = 'cc:laid_brick', 'cc:soot_brick', 'cc:wet_mortar', 'light_gray_terracotta'
SOIL = {BRICK: 5, LINE: 2, 'terracotta': 1}
BLUE = {'blue_concrete': 7, 'blue_wool': 1}
INK = 'white_concrete'
BOARD = {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1, 'oak_planks': 1}
RED = {'cinnabar_bricks': 5, 'polished_cinnabar': 1}
CREAM = {'smooth_sandstone': 5, 'cut_sandstone': 1}
POST = 'polished_blackstone_wall'


def draw(c):
    for place in (chimney_row, tally_shed, top_course, subject, thin_point, post, mixer):
        place(c)


def flat_text(k, text, x, z, block, y=0, size=1):
    """Letters on the ground that somebody reads who stands south of them. x, z is the middle of their foot."""
    from places_forms import pixels
    lit, wide = pixels(text)
    for i, j in lit:
        for a in range(size):
            for b in range(size):
                k.set(math.floor(x - wide * size / 2 + i * size + a + 0.5), y, z - (4 - j) * size - b, block)
    return k


# the chimney row

def _hearth(k, cx, cz, blocked=False):
    """The foot of a chimney: a block of brickwork as large as a house with a fireplace in its south side that somebody can walk into."""
    square = lambda grow: lambda p: np.maximum(np.maximum(np.abs(p[0] - cx), np.abs(p[2] - cz)) - 6.4 - grow, (np.abs(p[0] - cx) + np.abs(p[2] - cz) - 10 - grow * 1.4) / 1.42) + 0 * p[1]  # noqa: E731
    box = cx - 9, 0, cz - 9, cx + 9, 11, cz + 9
    k.body(box, square(0), lambda x, y, z: BRICK if y % 4 else CREAM, fill=SOOT)
    for low, high, grow, what in ((0, 1, 1, SOOT), (2, 2, 0.6, 'smooth_sandstone'), (10, 10, 1, 'smooth_sandstone'), (11, 11, 0.4, RED), (12, 12, -0.6, RED)):
        k.lump((cx - 9, low, cz - 9, cx + 9, high, cz + 9), square(grow), what)
    if not blocked:
        k.room((cx - 4, 1, cz - 4, cx + 4, 8, cz + 5), floor=SOOT, wall=SOOT, roof=SOOT)
    # The opening with its ring of cut stone, the fire on its grate and room to squeeze past it on both sides.
    for x in range(-5, 6):
        for y in range(1, 9):
            d = math.hypot(x, max(0, y - 3)) if y > 3 else abs(x)
            if d <= 3.4:
                k.air(cx + x, y, cz + 5, cx + x, y, cz + 8)
            elif d <= 4.6:
                k.fill(cx + x, y, cz + 6, cx + x, y, cz + 7, CREAM if (x + y) % 2 else RED)
    k.fill(cx - 4, 0, cz + 7, cx + 4, 0, cz + 9, 'smooth_stone')
    for x in range(-6, 7):
        k.set(cx + x, 9, cz + 7, 'dark_oak_planks' if abs(x) < 6 else 'dark_oak_stairs[facing=%s,half=top]' % ('east' if x < 0 else 'west'))
        k.set(cx + x, 9, cz + 8, 'dark_oak_slab[type=top]')
    for x, what in ((-5, 'candle[candles=2,lit=true]'), (5, 'candle[candles=3,lit=true]'), (-3, 'decorated_pot[facing=south]'), (3, 'flower_pot')):
        k.set(cx + x, 10, cz + 8, what)
    if not blocked:
        for x in (-1, 0, 1):
            k.set(cx + x, 1, cz + 4, 'campfire[lit=true,facing=south]').set(cx + x, 1, cz + 6, 'iron_bars')
        k.fill(cx - 2, 1, cz + 2, cx + 2, 8, cz + 2, SOOT).set(cx - 2, 3, cz + 2, 'chiseled_deepslate').set(cx + 2, 3, cz + 2, 'chiseled_deepslate')
    return k


def _crown(k, cx, cz, y, r=7.4, points=8):
    """The head of a chimney: courses that step out, a floor people can stand on and a rim of points like the ones kings had on theirs."""
    for j, wide in enumerate((5.6, 5.2, 5.6, 6.2, 6.9, r + 0.4)):
        k.disc(cx, y - 6 + j, cz, wide, 'smooth_sandstone' if j in (0, 3, 5) else RED)
    k.disc(cx, y, cz, r + 0.6, RED).disc(cx, y, cz, r - 1.4, SOOT)
    for x in range(int(cx - r) - 2, int(cx + r) + 3):
        for z in range(int(cz - r) - 2, int(cz + r) + 3):
            d, a = math.hypot(x - cx, z - cz), math.atan2(z - cz, x - cx) / TAU * points
            if r - 0.6 < d <= r + 0.95:
                off = abs(a - round(a))
                h = 3 if off < 0.14 else 2 if off < 0.26 else 1
                k.fill(x, y + 1, z, x, y + h, z, RED if h > 1 else 'smooth_sandstone')
                if h == 3:
                    k.set(x, y + 4, z, 'smooth_sandstone_slab[type=bottom]')
    return k


def _pot(k, x, z, y, h=5):
    """A pot as chimneys wear them, with something burning in its mouth."""
    for j in range(h):
        k.disc(x, y + j, z, 2.3 if j in (0, h - 1) else 1.7, 'orange_terracotta' if j == h - 1 else 'terracotta')
    k.set(x, y + h - 1, z, 'campfire[lit=true,signal_fire=true]')
    return k


def _puff(k, x, y, z, r, tones, deep=0.8):
    """One puff of smoke, flat underneath and laid in courses like every cloud here."""
    thick = max(2, round(r * deep))
    for i in range(thick + 1):
        u = i / thick
        wide = r * math.sqrt(1 - u * u * 0.9)
        for a in range(int(x - wide) - 1, int(x + wide) + 2):
            for b in range(int(z - wide) - 1, int(z + wide) + 2):
                if math.hypot(a - x, b - z) <= wide + 0.3 + 0.35 * math.sin(a * 1.3 + b * 0.9 + i):
                    k.soft(a, y + i, b, tones[1] if i % 3 == 2 else tones[0])
    return k


def _front(k, cx, z, wood, colour, number):
    """A front door that stands by itself where the front wall would be, with its frame, its step and what was delivered."""
    k.fill(cx - 2, 1, z, cx - 2, 4, z, INK).fill(cx + 1, 1, z, cx + 1, 4, z, INK).fill(cx - 3, 5, z, cx + 2, 5, z, 'smooth_quartz')
    k.fill(cx - 1, 4, z, cx, 4, z, colour)
    for half in ('lower', 'upper'):
        k.set(cx - 1, 1 + (half == 'upper'), z, '%s[facing=north,half=%s,hinge=left,open=false]' % (wood, half))
        k.set(cx, 1 + (half == 'upper'), z, '%s[facing=north,half=%s,hinge=right,open=false]' % (wood, half))
    k.fill(cx - 1, 3, z, cx, 3, z, 'glass_pane')
    k.fill(cx - 2, 0, z + 1, cx + 1, 0, z + 1, 'smooth_stone').set(cx - 1, 1, z + 1, 'brown_carpet').set(cx, 1, z + 1, 'brown_carpet')
    k.fill(cx - 3, 1, z, cx - 3, 5, z, INK).fill(cx + 2, 1, z, cx + 2, 5, z, INK)
    k.fill(cx - 3, 6, z, cx + 2, 6, z, 'smooth_quartz_slab[type=bottom]')
    k.set(cx + 3, 1, z, 'spruce_fence').set(cx + 3, 2, z, LANTERN)
    k.set(cx - 4, 1, z + 1, 'white_candle[candles=%d,lit=false]' % number)
    return k


def _window(k, cx, z, cloth):
    """A window that waits for its wall, on two posts, with curtains and a box of flowers."""
    k.fill(cx - 3, 1, z, cx - 3, 6, z, 'spruce_fence').fill(cx + 3, 1, z, cx + 3, 6, z, 'spruce_fence')
    k.fill(cx - 3, 2, z, cx + 3, 2, z, INK).fill(cx - 3, 6, z, cx + 3, 6, z, INK).fill(cx - 3, 3, z, cx - 3, 5, z, INK).fill(cx + 3, 3, z, cx + 3, 5, z, INK)
    k.fill(cx - 2, 3, z, cx + 2, 5, z, 'glass_pane').fill(cx, 3, z, cx, 5, z, INK)
    for x in (-2, 2):
        k.fill(cx + x, 3, z - 1, cx + x, 5, z - 1, cloth)
    k.fill(cx - 2, 6, z - 1, cx + 2, 6, z - 1, 'dark_oak_slab[type=top]')
    for x in range(-2, 3):
        k.set(cx + x, 2, z + 1, 'grass_block').set(cx + x, 3, z + 1, ('red_tulip', 'white_tulip', 'dandelion')[x % 3])
    return k


def chimney_row(c):
    k = Titan(c.build('onebrick_chimney_row', (84, 92, 56), 'three chimneys as high as church towers on the drawing for the houses they belong to. The order for the houses was cancelled, chimneys are a '
                      'separate order and nobody told the chimneys, so they are finished and lit. The rooms are where they would have been, down to the front doors'))
    cz, feet = 14, (15, 37, 59)
    tops = 38, 56, 44
    # The drawing: a sheet of blue as wide as a street with the houses on it in white, and the end of it still rolled up.
    for x in range(1, 73):
        for z in range(2, 53):
            if not (z > 51 and (x // 5) % 3 == 0 or z < 3 and (x // 7) % 3 == 0 or x < 2 and (z // 4) % 3 == 0):
                k.set(x, 0, z, 'blue_wool' if x % 11 == 4 or z % 11 == 2 else 'blue_concrete')
    k.fill(3, 0, 4, 70, 0, 4, INK).fill(3, 0, 50, 70, 0, 50, INK).fill(3, 0, 4, 3, 0, 50, INK).fill(70, 0, 4, 70, 0, 50, INK)
    for n, cx in enumerate(feet):
        x0, x1 = cx - 10, cx + 10
        for a, b, c_, d in ((x0, 23, x1, 23), (x0, 41, x1, 41), (x0, 23, x0, 41), (x1, 23, x1, 41)):
            k.fill(a, 0, b, c_, 0, d, INK)
        # The door as a drawing has it: a gap, the leaf and the quarter it swings through.
        k.fill(cx - 1, 0, 41, cx, 0, 41, 'smooth_stone')
        for i in range(40):
            a = i / 39 * TAU / 4
            k.set(cx - 2 + math.cos(a) * 5, 0, 40 - math.sin(a) * 5, INK)
        flat_text(k, 'LOT%d' % (14 + n), cx + 0.5, 48, INK)
    for n, cx in enumerate(feet):
        _hearth(k, cx, cz, blocked=n == 1)
    # One is twisted like a rope, one goes in zigzags and one in lozenges.
    a, b, d = feet
    k.body((a - 7, 11, cz - 7, a + 7, tops[0] - 5, cz + 7), lambda p: np.hypot(p[0] - a, p[2] - cz) - (4.75 + 1.05 * np.cos(5 * np.arctan2(p[2] - cz, p[0] - a) - p[1] * 0.4)),
           lambda x, y, z: RED if math.cos(5 * math.atan2(z - cz, x - a) - y * 0.4) > -0.35 else CREAM, fill=SOOT)

    def zig(x, y, z):
        return (y + abs(math.atan2(z - cz, x - b) / TAU * 5 % 1 - 0.5) * 10) % 8
    k.body((b - 7, 11, cz - 7, b + 7, tops[1] - 5, cz + 7), lambda p: np.hypot(p[0] - b, p[2] - cz) - np.where((p[1] + np.abs(np.arctan2(p[2] - cz, p[0] - b) / TAU * 5 % 1 - 0.5) * 10) % 8 < 3.6, 4.6, 5.4),
           lambda x, y, z: SOOT if 1.1 <= zig(x, y, z) < 2.5 else CREAM if zig(x, y, z) < 3.6 else RED, fill=SOOT)
    k.fill(d - 4, 11, cz - 4, d + 4, tops[2] - 5, cz + 4, SOOT)
    for y in range(11, tops[2] - 4):
        for u in range(-4, 5):
            net = (u + y) % 8 == 0 or (u - y) % 8 == 0
            for x, z, ox, oz in ((d + u, cz + 4, 0, 1), (d + u, cz - 4, 0, -1), (d + 4, cz + u, 1, 0), (d - 4, cz + u, -1, 0)):
                k.set(x, y, z, RED)
                if net:
                    k.set(x + ox, y, z + oz, SOOT)
                elif (u + y) % 8 == 4 and (u - y) % 8 == 4:
                    k.set(x + ox, y, z + oz, 'smooth_sandstone')
        for sx in (-1, 1):
            for sz in (-1, 1):
                k.set(d + sx * 5, y, cz + sz * 5, 'smooth_sandstone' if y % 5 == 0 else RED)
                k.set(d + sx * 5, y, cz + sz * 4, RED).set(d + sx * 4, y, cz + sz * 5, RED)
    for cx, top in zip(feet, tops):
        _crown(k, cx, cz, top)
    # The sweep's stairs. The way up the first begins behind its fire, the one in the middle is choked with soot to halfway and the third is choked above its little room.
    k.spiral(a, cz - 1, 1, tops[0], 'brick', POST)
    k.spiral(b, cz, 28, tops[1], 'brick', POST)
    k.spiral(d, cz - 1, 1, 24, 'brick', POST)
    for x, z, y in ((a, cz - 1, tops[0]), (b, cz, tops[1])):
        k.set(x, y + 1, z, POST).set(x, y + 2, z, LANTERN)
    k.room((d - 3, 25, cz - 3, d + 3, 29, cz + 3), wall=SOOT, roof=SOOT)
    k.fill(d - 3, 25, cz + 2, d + 3, 25, cz + 3, SOOT).set(d - 2, 26, cz + 3, 'cauldron').set(d + 3, 26, cz + 3, 'barrel[facing=north]').set(d, 26, cz + 3, 'spruce_slab[type=top]').set(d, 27, cz + 3, 'candle[candles=3,lit=true]')
    k.set(d, 25, cz - 1, POST).set(d, 26, cz - 1, LANTERN)
    k.pierce(d, 26, cz + 3, 'south', 3, 2, 'iron_bars', back=1).pierce(d - 3, 26, cz, 'west', 3, 2, 'iron_bars', back=1)
    for cx, low, high in ((a, 14, tops[0] - 8), (b, 31, tops[1] - 9), (d, 14, 22)):
        for n, y in enumerate(range(low, high, 7)):
            way = ('south', 'east', 'north', 'west')[n % 4]
            dx, dz = DIRS[way]
            k.pierce(cx + dx * 3, y, cz - (cx != b) + dz * 3, way, 1, 2, 'iron_bars', back=1)
    # Two planks nobody took down: from the first crown into the side of the middle chimney and out of it to the third.
    k.pierce(b - 3, 42, cz, 'west', 2, 3).pierce(b + 3, 44, cz, 'east', 2, 3)
    for x, z in ((a + 7, cz - 1), (a + 7, cz), (a + 8, cz - 1), (a + 8, cz), (d - 7, cz - 1), (d - 7, cz), (d - 8, cz - 1), (d - 8, cz)):
        y = tops[0] if x < b else tops[2]
        k.air(x, y + 1, z, x, y + 4, z)
    k.trail([(a + 7, 39, cz - 0.5), (b - 5, 42, cz - 0.5)], 2, 'spruce_slab').trail([(b + 5, 44, cz + 0.5), (d - 7, 45, cz - 0.5)], 2, 'spruce_slab')
    for x, y in ((a + 11, 40), (d - 11, 43)):
        k.set(x, y - 1, cz - 1, 'spruce_fence').set(x, y - 1, cz, 'spruce_fence')
    # Pots, and the smoke of the tallest. It is laid in courses, so it bears, and it thins out into mortar.
    _pot(k, a + 3, cz + 4, tops[0] + 1)
    _pot(k, d + 3, cz - 4, tops[2] + 1)
    _pot(k, b + 3, cz + 4, tops[1] + 1, 6)
    dark, mid, pale, light = (SOOT, 'deepslate_tiles'), (SOOT, BRICK), (BRICK, MORTAR), ('white_terracotta', MORTAR)
    for x, y, z, r, tones in ((42, 63, 20, 4.2, dark), (47, 66, 23, 5.4, mid), (53, 70, 24, 6.0, pale), (57, 73, 20, 6.4, pale), (64, 74, 18, 9.6, light), (72, 78, 22, 6.0, light)):
        _puff(k, x, y, z, r, tones)
    k.trail([(36.5, 57, 20.5), (40, 60, 24), (46, 66, 26), (52, 71, 26), (57, 77, 23)], 2, 'brick_slab', full='bricks', under=('bricks', 2))
    k.air(35, 57, 20, 38, 60, 22).fill(35, 56, 20, 38, 56, 21, RED)
    # Somebody lives in the last puff.
    home = k.room((56, 76, 9, 72, 80, 27), lambda p: egg((p[0] - 64, p[1] - 75.6, p[2] - 18), 6.4, 5.2, 6.4), floor=BOARD, wall='white_terracotta', roof='white_terracotta')
    assert home.has(64, 77, 18)
    k.fill(58, 74, 12, 70, 75, 24, 'white_terracotta')
    for x in range(57, 72):
        for z in range(11, 26):
            if home.has(x, 76, z):
                k.set(x, 75, z, BOARD)
    k.pierce(59, 77, 20, 'west', 2, 3).pierce(64, 77, 13, 'north', 3, 2, 'glass_pane').pierce(66, 77, 23, 'south', 2, 2, 'glass_pane')
    k.bed(67, 76, 15, 'north', 'gray').set(69, 76, 16, 'spruce_slab[type=top]').set(69, 77, 16, 'candle[candles=2,lit=true]').shelves(61, 76, 13, 'south', 3, 2)
    k.set(66, 76, 22, 'furnace[facing=north,lit=true]').set(65, 76, 22, 'cauldron').set(68, 76, 21, 'barrel[facing=up]').set(68, 77, 21, 'flower_pot')
    k.fill(60, 76, 22, 60, 78, 22, 'spruce_fence').set(60, 79, 22, 'gray_wool').set(61, 76, 23, 'spruce_fence').set(61, 77, 23, 'black_wool')
    k.rug(63, 17, 65, 19, 76, 'gray', 'light_gray').loot(69, 76, 19, 'west').note(62, 76, 19, 'The Sweep, To Himself', 'Fourteen, fifteen and sixteen: swept Monday, swept Tuesday. There is no soot in a chimney without a house. I bring some.',
                                                                                     'Asked at the office for the key to the houses. They said which houses.\nI have moved into the smoke. It is dry, it draws well and nobody has ever been cancelled out of it.', facing='west')
    # The rooms. Lot 14 is a parlour.
    k.rug(a - 4, 24, a + 4, 29, 1, 'red', 'yellow').chair(a - 3, 1, 27, 'north', 'mangrove_stairs').chair(a + 3, 1, 27, 'north', 'mangrove_stairs')
    k.table(a - 1, 1, 27, 2, 1, 'dark_oak', ('candle[candles=1,lit=false]', 'flower_pot')).fill(a + 6, 1, 26, a + 6, 3, 26, 'dark_oak_fence').set(a + 6, 4, 26, 'shroomlight').set(a + 6, 5, 26, 'red_carpet')
    k.shelves(a - 9, 1, 26, 'east', 5, 3).set(a + 7, 1, 33, 'jukebox').set(a + 8, 1, 33, 'note_block').chair(a + 7, 1, 36, 'west', 'spruce_stairs').set(a - 7, 1, 36, 'potted_azalea_bush')
    _window(k, a - 6, 41, 'red_wool')
    _front(k, a, 41, 'mangrove_door', 'red_stained_glass', 2)
    # Lot 15 had dinner on the table when the soot came down.
    k.table(b - 3, 1, 29, 7, 3, 'spruce', chairs='spruce_stairs')
    for x, z, what in ((-2, 29, 'candle[candles=1,lit=false]'), (0, 30, 'cake'), (2, 29, 'flower_pot'), (-1, 31, 'decorated_pot[facing=north]'), (3, 31, 'candle[candles=1,lit=false]'), (-3, 30, 'candle[candles=3,lit=true]')):
        k.set(b + x, 2, z, what)
    k.unset(b + 2, 1, 32, b + 2, 1, 32).chair(b + 3, 1, 34, 'north', 'spruce_stairs')
    k.rubble(b, 22, 5, {SOOT: 4, 'black_concrete': 1, 'gray_concrete': 1}, 1, 3).rubble(b, 19, 4, SOOT, 1, 5)
    k.set(b - 8, 1, 27, 'barrel[facing=east]').set(b - 8, 1, 28, 'smoker[facing=east,lit=false]').set(b - 8, 1, 29, 'cauldron').set(b - 8, 1, 30, 'crafting_table').set(b - 8, 2, 28, 'polished_blackstone_wall').fill(b - 8, 3, 28, b - 8, 5, 28, POST)
    _window(k, b + 6, 41, 'yellow_wool')
    _front(k, b, 41, 'warped_door', 'cyan_stained_glass', 1)
    # Lot 16 is all bedroom and bath, because the drawing was changed on the day it was cancelled.
    k.bed(d - 5, 1, 28, 'north', 'light_blue').bed(d - 4, 1, 28, 'north', 'light_blue').set(d - 6, 1, 27, 'spruce_slab[type=top]').set(d - 6, 2, 27, 'candle[candles=2,lit=true]').rug(d - 7, 30, d - 2, 32, 1, 'white')
    k.fill(d + 4, 1, 27, d + 7, 1, 27, 'smooth_quartz_stairs[facing=south]').fill(d + 4, 1, 29, d + 7, 1, 29, 'smooth_quartz_stairs[facing=north]').set(d + 3, 1, 28, 'smooth_quartz_stairs[facing=east]').set(d + 8, 1, 28, 'smooth_quartz_stairs[facing=west]')
    k.fill(d + 4, 1, 28, d + 7, 1, 28, 'light_blue_stained_glass')
    k.fill(d - 9, 1, 34, d - 9, 3, 37, 'dark_oak_planks').set(d - 8, 1, 35, 'dark_oak_door[facing=west,half=lower,hinge=left,open=false]').set(d - 8, 2, 35, 'dark_oak_door[facing=west,half=upper,hinge=left,open=false]')
    k.set(d - 8, 1, 36, 'dark_oak_door[facing=west,half=lower,hinge=right,open=false]').set(d - 8, 2, 36, 'dark_oak_door[facing=west,half=upper,hinge=right,open=false]')
    _window(k, d + 6, 41, 'light_blue_wool')
    _front(k, d, 41, 'birch_door', 'white_stained_glass', 3)
    # The end of the drawing nobody has unrolled. It is as wide as a tunnel and somebody keeps the other sheets in it.
    for x in range(71, 82):
        for y in range(0, 11):
            q = math.hypot(x - 76, y - 4.6)
            what = 'blue_concrete' if 3.75 < q <= 5.1 else INK if 3.0 < q <= 3.75 else 'air' if q <= 3.0 else None
            if what:
                k.fill(x, y, 3, x, y, 51, what)
    k.fill(74, 1, 3, 78, 1, 51, INK)
    for z in range(8, 50, 8):
        k.set(76, 8, z, 'blue_concrete').set(76, 7, z, HANGING)
    k.table(77, 2, 22, 2, 5, 'spruce').set(77, 3, 23, 'candle[candles=2,lit=true]').set(78, 3, 25, 'blue_carpet').set(77, 3, 26, 'white_carpet').chair(76, 2, 24, 'east', 'spruce_stairs')
    for z in (33, 34, 36, 38, 39):
        k.set(74, 2, z, 'blue_wool').set(74, 3, z, 'white_wool' if z % 2 else 'blue_wool')
    k.loot(78, 2, 30, 'west', kind='barrel').loot(d + 3, 26, cz + 2, 'west', kind='barrel').loot(d + 5, tops[2] + 1, cz + 2, 'west')
    k.note(39, 1, 45, 'Order Cancelled', 'Houses for lots 14 to 16 cancelled. Chimneys to proceed as drawn.',
           'Chimneys were not on the cancellation. Chimneys are a separate order. They are finished and we have been told to light them.', facing='south')
    k.note(75, 2, 12, 'Sheet 2 of 2', 'The rest of the street is on this end of the roll. Nobody has ordered it, so nobody has rolled it out.', 'It is very good. There was going to be a bakery.', facing='south')
    k.lamp(24, 1, 46, 5, 'dark_oak_fence', 'east', foot='brick_wall').lamp(48, 1, 46, 5, 'dark_oak_fence', 'west', foot='brick_wall')
    return k.finish(ground=SOIL)


# the tally shed

FRAME = {'stripped_oak_wood[axis=y]': 4, 'oak_planks': 2}
BEAM = {'stripped_oak_wood[axis=x]': 4, 'oak_planks': 2}
ROD = 'stripped_dark_oak_log[axis=x]'


def _fives(k, x, y, z, count, high=3, step=10):
    """A tally in chalk on a face that looks south: four strokes and one across in the other colour are five."""
    for n in range(count):
        x0 = x + n // 5 * step
        if n % 5 < 4:
            k.fill(x0 + n % 5 * 2, y, z, x0 + n % 5 * 2, y + high - 1, z, INK)
        else:
            for i in range(-1, 8):
                k.set(x0 + i, y + round((i + 1) * (high - 1) / 8), z, 'yellow_concrete')
    return k


def _bead(k, x, y, paint, worn='oak_planks', room=False, z=14):
    """One bead: a ball of painted wood twelve wide with a hole for the rod. A room in it has its floor where the rod runs through."""
    far = lambda p: np.sqrt((p[0] - x) ** 2 + (p[1] - y) ** 2 + (p[2] - z) ** 2)  # noqa: E731
    k.body((x - 7, y - 7, z - 7, x + 7, y + 7, z + 7), lambda p: far(p) - 5.75, lambda a, b, c: worn if noise(a, b, c, 1.6) > 0.78 else paint, fill='oak_planks')
    for side in (-1, 1):
        for b in range(-3, 5):
            for c in range(-3, 4):
                if 2.3 < math.hypot(b - 0.6, c) <= 3.4:
                    a = next(a for a in range(6, 0, -1) if not k.empty(x + side * a, y + b, z + c))
                    k.set(x + side * a, y + b, z + c, 'waxed_cut_copper')
    if room:
        k.room((x - 5, y + 1, z - 5, x + 5, y + 5, z + 5), lambda p: far(p) - 4.75, floor='spruce_planks')
    k.air(x - 6, y + 1, z - 1, x + 6, y + 3, z + 1).fill(x - 6, y, z - 1, x + 6, y, z + 1, 'spruce_planks' if room else ROD)
    return k


def tally_shed(c):
    k = Titan(c.build('onebrick_tally_shed', (88, 74, 36), 'an abacus as high as a block of flats on top of the shed where every brick laid is counted. Four rows of four make sixteen, sixteen is on the board and '
                      'sixteen is on the order, and for as long as anybody has counted there have been seventeen'))
    mid, rows = 14, (17, 30, 43, 56)
    # The foot is the shed, built like the foot of a piece of furniture.
    k.fill(1, 0, 4, 86, 9, 24, BEAM).fill(0, 0, 3, 87, 1, 25, 'dark_oak_planks').fill(0, 9, 3, 87, 9, 25, 'dark_oak_planks').fill(1, 10, 4, 86, 10, 24, 'dark_oak_slab[type=bottom]')
    for x0, x1, wall in ((3, 20, 'spruce_planks'), (23, 64, 'smooth_sandstone'), (67, 84, 'spruce_planks')):
        k.room((x0, 1, 6, x1, 8, 22), wall=wall, floor='spruce_planks', roof='spruce_planks')
    # The frame: two posts with a stair in each and a beam over them with brass on its corners.
    for x0 in (3, 75):
        k.fill(x0, 9, 9, x0 + 9, 69, 19, FRAME)
        for x in (x0, x0 + 9):
            for z in (9, 19):
                k.fill(x, 9, z, x, 69, z, 'dark_oak_planks')
        for y in range(22, 62, 13):
            k.fill(x0 + 1, y, 20, x0 + 8, y, 20, 'dark_oak_slab[type=top]').fill(x0 + 1, y, 8, x0 + 8, y, 8, 'dark_oak_slab[type=top]')
    k.room((5, 10, 11, 11, 60, 17), wall='spruce_planks')
    k.room((76, 18, 11, 82, 60, 17), wall='spruce_planks')
    k.fill(1, 62, 7, 86, 69, 21, BEAM).fill(0, 63, 6, 87, 63, 22, 'dark_oak_planks').fill(0, 68, 6, 87, 68, 22, 'dark_oak_planks').fill(2, 70, 8, 85, 70, 20, 'dark_oak_slab[type=bottom]')
    for x in (0, 84):
        k.fill(x, 63, 6, x + 3, 68, 22, 'waxed_copper_block').fill(x, 65, 6, x + 3, 66, 22, 'waxed_cut_copper')
    for u in range(18, 72, 11):
        k.fill(u, 62, 7, u, 69, 21, 'dark_oak_planks')
    # The rods. The highest is a single beam, so nobody walks on it who does not have to.
    for n, y in enumerate(rows):
        k.fill(12, y, mid - (n < 3), 75, y, mid + (n < 3), ROD).fill(12, y - 1, mid, 75, y - 1, mid, 'dark_oak_planks')
    yellow, blue, white, green = ({'%s_concrete' % one: 6, '%s_wool' % one: 1} for one in ('yellow', 'light_blue', 'white', 'lime'))
    for y, paint, where, rooms in ((rows[0], yellow, (32, 44, 56, 68), (32, 56)), (rows[1], blue, (18, 30, 42, 54), (18, 42)), (rows[2], white, (18, 30, 42, 54), (18, 30, 54)), (rows[3], green, (18, 30, 56, 68), (30, 56))):
        for x in where:
            _bead(k, x, y, paint, room=x in rooms)
    _bead(k, 67, rows[2], {'cinnabar_bricks': 5, BRICK: 1}, worn=BRICK, room=True)
    # Up on the left to the first row, along it, up on the right to the second, back along that and up on the left again.
    k.fill(5, rows[1], 11, 11, rows[1], 17, 'spruce_planks').fill(76, rows[0], 11, 82, rows[0], 17, 'spruce_planks')
    for x, low, high in ((8, 1, rows[0]), (8, rows[1] + 1, rows[3]), (79, rows[0] + 1, rows[1])):
        k.spiral(x, mid, low, high, 'spruce', 'stripped_dark_oak_log[axis=y]')
    for x0, ys in ((5, (rows[0], rows[2], rows[3])), (76, (rows[1],))):
        for y in ys:
            for x in range(x0, x0 + 7):
                for z in range(11, 18):
                    if k.empty(x, y, z) and math.hypot(x - x0 - 3, z - mid) > 2.4:
                        k.set(x, y, z, 'spruce_planks')
    for y in rows:
        k.pierce(11, y + 1, mid, 'east', 3, 3)
    for y in rows[:2]:
        k.pierce(76, y + 1, mid, 'west', 3, 3)
    for y in (13, 26, 36, 49):
        k.pierce(8, y, 17, 'south', 3, 3, 'glass_pane', back=1).pierce(8, y + 2, 11, 'north', 3, 3, 'glass_pane', back=1)
    for y in (22, 36, 49):
        k.pierce(79, y, 17, 'south', 3, 3, 'glass_pane', back=1).pierce(79, y + 2, 11, 'north', 3, 3, 'glass_pane', back=1)
    # The front of the shed, with the board on it: four strokes and one across are five.
    for x in range(12, 80, 11):
        k.fill(x - 1, 2, 25, x - 1, 8, 25, 'stripped_oak_log[axis=y]').fill(x - 1, 2, 3, x - 1, 8, 3, 'stripped_oak_log[axis=y]')
    for x in (7, 16, 27, 60, 72, 82):
        k.pierce(x, 3, 22, 'south', 4, 3, 'glass_pane', back=1)
    for x in (14, 27, 38, 49, 60, 78):
        k.pierce(x, 5, 6, 'north', 4, 3, 'glass_pane', back=1)
    k.fill(31, 2, 25, 56, 8, 25, 'black_concrete')
    _fives(k, 33, 3, 25, 10, 5, 15)
    k.fill(41, 1, 25, 46, 7, 25, 'dark_oak_planks')
    k.pierce(43, 1, 22, 'south', 4, 5)
    k.pierce(20, 1, 14, 'east', 3, 3).pierce(67, 1, 14, 'west', 3, 3)
    # Inside: the counter, the clerks' desks and the long board. Sixteen in white, and somebody has added one in red.
    k.fill(25, 1, 5, 62, 4, 5, 'black_concrete')
    _fives(k, 28, 2, 5, 16)
    k.fill(61, 2, 5, 61, 4, 5, 'red_concrete')
    for x0, x1 in ((24, 38), (50, 63)):
        k.fill(x0, 1, 17, x1, 1, 17, 'dark_oak_planks').fill(x0, 2, 17, x1, 2, 17, 'dark_oak_slab[type=bottom]')
    for n, x in enumerate((27, 33, 39, 47, 53, 59)):
        k.fill(x, 1, 11, x + 2, 1, 11, 'dark_oak_slab[type=top]').set(x + 1, 1, 10, 'spruce_stairs[facing=north]').set(x, 2, 11, 'candle[candles=%d,lit=true]' % (n % 3 + 1)).set(x + 2, 2, 11, ('bookshelf', 'white_carpet', 'flower_pot')[n % 3])
    for x in range(25, 63, 3):
        for z in (20, 21):
            if not 39 < x < 48:
                k.fill(x, 1, z, x + 1, 1 + (x * 7 + z) % 3, z, BRICK)
    for x in (33, 44, 55):
        k.chandelier(x, 8, 13, 2, 2, arm='dark_oak_fence')
    k.stove(63, 1, 8, 'west', 7).set(63, 1, 9, 'coal_block').chair(61, 1, 8, 'east').fill(24, 1, 7, 24, 3, 9, 'bookshelf')
    # The lobby and the store.
    k.bench(18, 1, 7, 'south', 5).set(13, 1, 7, 'potted_fern').set(18, 1, 20, 'barrel[facing=north]').set(17, 1, 20, 'barrel[facing=up]').set(14, 8, 10, HANGING).set(16, 8, 18, HANGING).rug(12, 12, 19, 16, 1, 'red', 'gray')
    for x in range(69, 84, 5):
        for z in (7, 20):
            for y in range(1, 6 - (x + z) % 3):
                k.fill(x, y, z, x + 2, y, z + 1, {BRICK: 3, 'bricks': 1})
    k.set(75, 8, 14, HANGING).set(80, 8, 10, HANGING).set(70, 1, 17, 'cauldron').set(83, 1, 14, 'crafting_table')
    # What the beads are used for: a desk, two beds, a library, a kitchen and a loom.
    for x, y in ((32, 0), (56, 0), (18, 1), (42, 1), (18, 2), (30, 2), (67, 2), (30, 3), (56, 3)):
        k.set(x, rows[y] + 5, mid, 'oak_planks').set(x, rows[y] + 4, mid, HANGING)
    y = rows[0] + 1
    k.desk(31, y, 11, 'south', 3, 'dark_oak').shelves(29, y, 17, 'north', 1, 2).set(34, y, 17, 'barrel[facing=north]').set(35, y, 16, 'cartography_table')
    k.bed(55, y, 11, 'east', 'yellow').bed(55, y, 17, 'east', 'yellow').set(57, y, 11, 'barrel[facing=up]').set(57, y, 17, 'dark_oak_slab[type=top]').set(57, y + 1, 17, 'candle[candles=2,lit=true]')
    y = rows[1] + 1
    k.fill(17, y, 18, 19, y + 1, 18, 'bookshelf').fill(17, y, 10, 19, y + 1, 10, 'bookshelf').set(15, y, 16, 'barrel[facing=east]').chair(19, y, 12, 'south').set(21, y, 12, 'cartography_table')
    k.table(41, y, 16, 3, 1, 'spruce', ('flower_pot',)).chair(41, y, 17, 'north').chair(43, y, 17, 'north').set(43, y + 1, 16, 'candle[candles=1,lit=true]').set(40, y, 11, 'smoker[facing=south,lit=true]').set(41, y, 11, 'cauldron').set(43, y, 11, 'barrel[facing=south]').set(44, y, 11, 'crafting_table')
    y = rows[2] + 1
    k.shelves(17, y, 18, 'north', 1, 2).set(19, y, 17, 'loom[facing=north]').set(20, y, 11, 'white_wool').set(31, y, 11, 'cartography_table').set(29, y, 17, 'barrel[facing=north]').set(28, y, 12, 'white_wool')
    # The third white bead is full of old ledgers to the brim, so the last two cannot be got at along their own rod.
    for x in range(36, 49):
        for z in (13, 14, 15):
            for h in range(3):
                k.set(x, y + h, z, 'bookshelf' if (x + z * 2 + h) % 4 else 'oak_planks')
    # On the green row somebody made a hatch, and it comes down in the last white bead.
    y = rows[3] + 1
    k.fill(29, y, 17, 31, y, 17, 'dark_oak_slab[type=top]').set(30, y + 1, 17, 'candle[candles=3,lit=true]').set(29, y, 11, 'composter').set(31, y, 11, 'barrel[facing=south]')
    k.fill(54, 48, 15, 56, 51, 18, 'oak_planks').fill(55, rows[2] + 1, 18, 55, 48, 18, 'oak_planks').air(55, rows[2] + 1, 17, 55, rows[3], 17)
    k.ladder(55, 17, rows[2] + 1, rows[3], 'north', back='oak_planks').set(55, rows[3] + 1, 17, 'spruce_trapdoor[facing=south,half=bottom,open=false]')
    y = rows[2] + 1
    k.set(52, y, 12, 'barrel[facing=up]').set(57, y, 11, 'cauldron').rug(53, 12, 56, 15, y, 'white', 'light_gray')
    # The one over.
    k.rug(65, 12, 69, 16, y, 'red', 'black').fill(66, y, 18, 68, y, 18, 'smooth_sandstone_slab[type=top]').set(66, y + 1, 18, 'candle[candles=3,lit=true]').set(68, y + 1, 18, 'candle[candles=3,lit=true]').set(67, y + 1, 18, 'flower_pot')
    k.loot(70, y, mid, 'west').fill(72, y, mid - 1, 72, y + 2, mid + 1, 'iron_bars')
    k.note(67, y, 10, 'Number Seventeen', 'It is not on the order and it is not on the delivery note. It was here on the first night with the others and it counts itself.',
           'We have taken it off the rod four times. In the morning there are seventeen.\nIt is a very good brick. I have stopped asking where it was before.', facing='south')
    k.note(44, 1, 13, 'Tally', 'We count the beads every night against the order. Every night it is one over.',
           'Yellow four. Blue four. White four. Green four.\nWe have counted the one. It is the same one every night. It is on the board and nobody put it there.', facing='south')
    k.note(11, rows[2] + 1, 11, 'White Row', 'The third bead is full. Put the ledgers in it, they said, there is nothing on that side but the end of the rod.', 'The green row goes over it. I am only saying what is above what.', facing='south')
    k.loot(35, rows[0] + 1, 12, 'west', kind='barrel').loot(84, 1, 18, 'west', kind='barrel').loot(53, y, 17, 'north', kind='barrel')
    # The yard: bricks that were counted, bricks that were not and the barrow between them.
    k.ground(SOIL, edge=4)
    k.fill(42, 0, 26, 45, 0, 34, 'smooth_stone')
    for x, z, h in ((8, 30, 3), (14, 31, 2), (66, 30, 3), (73, 31, 4), (80, 29, 2)):
        for i in range(h):
            k.fill(x, 1 + i, z, x + (3 if i % 2 == 0 else 2), 1 + i, z + (1 if i % 2 == 0 else 2), {BRICK: 3, 'bricks': 1})
    cart(k, 56, 1, 30, 'west', 'spruce', (BRICK, 'bricks', 'brick_slab[type=bottom]'))
    k.lamp(39, 1, 28, 5, 'dark_oak_fence', 'east', foot='brick_wall').lamp(48, 1, 28, 5, 'dark_oak_fence', 'west', foot='brick_wall')
    return k.finish(ground=SOIL)


# the top course

JOINT = 'mushroom_stem'
STEEL = {'iron_block': 5, 'light_gray_concrete': 1}
TONES = RED, {'bricks': 5, 'cinnabar_bricks': 1}, {'bricks': 5, 'granite': 1}, {'terracotta': 5, 'bricks': 1}
COURSE, STEP = 5, 7


def _giant(k, x0, y0, z0, x1, y1, z1, tone):
    """One brick as those who work here lay them, rounded at its edges."""
    m, h = [(a + b) / 2 for a, b in ((x0, x1), (y0, y1), (z0, z1))], [abs(b - a) / 2 for a, b in ((x0, x1), (y0, y1), (z0, z1))]
    return k.lump((min(x0, x1), y0, min(z0, z1), max(x0, x1), y1, max(z0, z1)), lambda p: cube(tuple(p[i] - m[i] for i in range(3)), *h, 0.9), tone)


def _lead(k, cx, cz, sx, sz, courses, climb):
    """A corner of the wall as bricklayers put it up first: two arms that step down a brick at a time towards the middle. cx, cz is its outer corner and sx, sz the way the arms run. climb says which of
    them has steps cut for people. Returns how high feet stand on its top."""
    long = lambda n: (courses - n) * STEP + 2  # noqa: E731
    for n in range(courses):
        y0 = 1 + n * COURSE
        for along in (0, 1):
            put = (lambda lo, hi, a, b: (cx + sx * lo, cz + sz * a, cx + sx * hi, cz + sz * b)) if not along else (lambda lo, hi, a, b: (cx + sx * a, cz + sz * lo, cx + sx * b, cz + sz * hi))
            x0, z0, x1, z1 = put(1, long(n) - 2, 1, 6)
            k.fill(x0, y0 + COURSE - 1, z0, x1, y0 + COURSE - 1, z1, MORTAR).fill(x0, y0, z0, x1, y0 + COURSE - 2, z1, MORTAR)
            u, i = (-7 if (n + along) % 2 else 0), 0
            while u < long(n):
                lo, hi = max(0, u), min(long(n) - 1, u + 13)
                if hi - lo >= 2:
                    x0, z0, x1, z1 = put(lo, hi, 0, 7)
                    _giant(k, x0, y0, z0, x1, y0 + COURSE - 2, z1, TONES[(n * 3 + i * 2 + along + courses) % 4])
                u, i = u + 15, i + 1
    for n in range(courses):
        y, u = 1 + n * COURSE, long(n) + COURSE - 1
        if climb == 'x':
            k.flight(cx + sx * u, y, cz + sz * 4 + (1 if sx > 0 else -1), 'west' if sx > 0 else 'east', COURSE, 3, 'brick_stairs', under='bricks')
            k.fill(cx + sx * (long(n) - 1), y + COURSE - 2, cz + sz * 4 - 1, cx + sx * (long(n) - 2), y + COURSE - 1, cz + sz * 4 + 1, 'bricks')
        else:
            k.flight(cx + sx * 4 + (-1 if sz > 0 else 1), y, cz + sz * u, 'north' if sz > 0 else 'south', COURSE, 3, 'brick_stairs', under='bricks')
            k.fill(cx + sx * 4 - 1, y + COURSE - 2, cz + sz * (long(n) - 1), cx + sx * 4 + 1, y + COURSE - 1, cz + sz * (long(n) - 2), 'bricks')
    return 1 + courses * COURSE


def _trowel(k, x, z, base):
    """The trowel, stuck in its mortar by the point. There are rungs up its blade, the neck is a pipe and the handle is a tower."""
    half = [(0, 1), (5, 11), (10, 24), (13, 34), (12.6, 38), (8, 40.6), (0, 41.4)]
    leaf = half + [(-a, b) for a, b in reversed(half[1:-1])]
    k.lump((x - 14, 1, z - 2, x + 14, 42, z + 2), lambda p: cutout(leaf, p[0] - x, p[1], p[2] - z, 1.3), lambda a, b, c: MORTAR if noise(a, b, 3, 2.2) > 0.55 + (b - 16) * 0.045 else STEEL)
    neck = k.body((x - 5, 32, z, x + 5, 50, z + 13), lambda p: chain_of(p, [(x, 37.5, z + 1), (x, 38, z + 7), (x, 49, z + 7)], 3.5), STEEL, fill='light_gray_concrete')
    rows = [(46, 3.4), (49, 3.4), (49.5, 4.2), (55, 4.9), (64, 5.2), (71, 4.6), (75, 3.6), (77, 1.6)]
    grip = k.body((x - 7, 46, z, x + 7, 78, z + 15), lambda p: lathe((p[0] - x, p[1], p[2] - z - 7), rows),
                  lambda a, b, c: 'waxed_cut_copper' if b < 50 else RED if 70 <= b <= 72 else {'stripped_jungle_wood[axis=y]': 4, 'jungle_planks': 1}, fill='stripped_dark_oak_wood[axis=y]')
    cx, cz = round(x - 0.5), z + 7
    k.spiral(cx, cz, 38, 65, 'spruce', 'stripped_dark_oak_log[axis=y]')
    k.room((x - 6, 66, z, x + 6, 72, z + 15), lambda p: lathe((p[0] - x, p[1], p[2] - cz), [(a, max(0.5, b - 1.5)) for a, b in rows]), floor='spruce_planks', wall='jungle_planks')
    k.air(cx - 1, 38, z + 2, cx + 2, 40, z + 5).fill(cx - 1, 37, z + 2, cx + 2, 37, z + 5, 'light_gray_concrete')
    k.set(cx, 66, cz, 'stripped_dark_oak_log[axis=y]').set(cx, 67, cz, LANTERN)
    k.air(cx, base, z + 2, cx, 38, z + 2)
    k.ladder(cx, z + 2, base, 38, 'south', back='light_gray_concrete')
    for y, way in ((44, 'east'), (53, 'south'), (57, 'west'), (61, 'south')):
        dx, dz = DIRS[way]
        k.pierce(cx + dx * 2, y, cz + dz * 2, way, 1, 2, 'glass_pane', back=1)
    for way in ('south', 'east', 'west', 'north'):
        dx, dz = DIRS[way]
        k.pierce(cx + dx * 2 + (way == 'east'), 67, cz + dz * 2, way, 3, 2, 'glass_pane', back=0)
    return neck, grip


def _level(k, x, z0, z1, high, low):
    """The spirit level, lying on two corners that are not of one height, with a way through it from end to end. The bubble has gone to the high side, as they do."""
    mid = (z0 + z1) // 2 + 1
    feet = lambda z: high - round((high - low) * min(1, max(0, (z - z0 - 8) / (z1 - z0 - 16))) * 2) / 2  # noqa: E731
    for z in range(z0, z1 + 1):
        h = feet(z)
        y = math.floor(h)
        tube = abs(z - mid) <= 10
        k.fill(x - 4, y - 2, z, x + 4, y + 5, z, 'yellow_concrete').fill(x - 4, y - 2, z, x + 4, y - 2, z, 'light_gray_concrete').fill(x - 4, y + 5, z, x + 4, y + 5, z, 'light_gray_concrete')
        if z in (z0, z0 + 1, z1 - 1, z1):
            k.fill(x - 4, y - 2, z, x + 4, y + 5, z, 'black_concrete')
        if tube:
            for a in range(-4, 5):
                for b in range(-2, 6):
                    q = math.hypot(a, b - 1.5)
                    if q > 3.1:
                        k.set(x + a, y + b, z, 'air' if abs(a) == 4 or q > 4.4 else 'black_concrete' if abs(z - mid) in (4, 10) else 'lime_stained_glass')
            k.fill(x - 4, y + 5, z, x + 4, y + 5, z, 'light_gray_concrete').fill(x - 4, y - 2, z, x + 4, y - 2, z, 'light_gray_concrete').fill(x - 4, y + 4, z, x + 4, y + 4, z, 'air' if abs(z - mid) < 10 else 'yellow_concrete')
            for a in range(-3, 4):
                k.set(x + a, y + 4, z, 'lime_stained_glass' if abs(a) < 3 else 'air')
        k.air(x - 2, y, z, x + 2, y + 3, z)
        k.fill(x - 2, y - 1, z, x + 2, y - 1, z, 'smooth_stone' if not tube else 'lime_stained_glass')
        if h != y:
            k.fill(x - 2, y, z, x + 2, y, z, 'smooth_stone_slab[type=bottom]')
    return mid, feet


def top_course(c):
    k = Titan(c.build('onebrick_top_course', (104, 80, 108), 'the top of the wall nobody finished. The four corners are up, the line is stretched between them, the trowel stands in its mortar as high as a church and '
                      'one brick is still to lay. The Gaffer was told to watch the lay and was never told that it had ended'))
    m = 51.5
    # The last course that was laid is the floor: bricks fourteen long and seven wide, end to end.
    for x in range(6, 98):
        for z in range(5, 97):
            row, u = (z - 5) // 8, 0
            u = x - 6 + (row % 2) * 7
            k.set(x, 0, z, JOINT if (z - 5) % 8 == 7 or u % 15 == 14 else ('bricks', 'terracotta', 'granite', 'bricks', 'cinnabar_bricks')[(u // 15 * 3 + row * 2) % 5])
    k.disc(51, 0, 56, 4.4, JOINT).disc(51, 0, 56, 3.2, 'smooth_stone').disc(51, 0, 56, 1, 'red_terracotta')
    tops = [_lead(k, *corner) for corner in ((8, 8, 1, 1, 6, 'x'), (95, 8, -1, 1, 5, 'x'), (8, 94, 1, -1, 5, 'x'), (95, 94, -1, -1, 4, 'x'))]
    # The heap of mortar at the head of the floor, with the way down under it and the trowel standing in it.
    k.lump((34, 0, 0, 69, 14, 31), lambda p: p[1] - 12.4 * np.clip(1 - (np.hypot((p[0] - m) / 1.15, p[2] - 13) / 15.5) ** 1.7, -1, 1) - 0.9 * noise(p[0], 0 * p[1], p[2], 1.4), {MORTAR: 6, JOINT: 1})
    k.room((46, 1, 8, 57, 6, 19), floor='smooth_stone', wall=SOOT, roof=SOOT)
    k.room((49, 1, 20, 54, 5, 32), floor='smooth_stone')
    for z in (20, 24, 28):
        for y in range(1, 7):
            for x in (48, 55):
                if not k.empty(x, y, z) or y < 6:
                    k.set(x, y, z, 'cinnabar_bricks')
        k.fill(48, 6, z, 55, 6, z, 'cinnabar_bricks')
    _trowel(k, m, 11, 11)
    for x in (47, 56):
        k.set(x, 6, 18, HANGING).set(x, 6, 9, HANGING)
    # The highest corner has been topped out: a tree with ribbons, as is done when the last beam is up. The last beam is not up.
    y = tops[0]
    k.fill(10, y, 10, 13, y, 13, 'spruce_planks').set(11, y, 11, 'dirt').set(12, y, 12, 'dirt').tree(12, y + 1, 12, 11, 'spruce_log', 'spruce_leaves', 3.6, 'tall')
    for n, (a, b, d) in enumerate(((2, 4, 1), (-2, 5, 2), (1, 7, -2), (-1, 9, -1), (0, 6, 3), (3, 6, 0), (-3, 4, -1), (1, 10, 1))):
        k.set(12 + a, y + 1 + b, 12 + d, ('red_wool', 'yellow_wool', 'white_wool', 'light_blue_wool')[n % 4])
    k.loot(9, y, 9, 'east').set(14, y, 9, LANTERN).set(9, y, 14, 'barrel[facing=up]')
    # The line, from the first corner to the one below it. It is a rope to those who walk on it. The bob hangs from its middle.
    k.fill(9, y, 15, 11, y + 1, 16, 'stripped_oak_wood[axis=x]').fill(9, tops[2], 86, 11, tops[2] + 1, 87, 'stripped_oak_wood[axis=x]')
    k.fill(10, y + 1, 15, 10, y + 1, 16, 'yellow_wool').fill(10, tops[2] + 1, 86, 10, tops[2] + 1, 87, 'yellow_wool')
    k.cable((10, y + 1, 17), (10, tops[2] + 1, 85), 4, 'yellow_wool')
    line = next(q for q in range(40, 10, -1) if k.get(10, q, 54) == 'yellow_wool')
    k.fill(10, 17, 54, 10, line - 1, 54, CHAIN)
    k.lump((6, 7, 50, 14, 16, 58), lambda p: lathe((p[0] - 10, p[1], p[2] - 54), [(7, 0.4), (12, 3.0), (14, 3.2), (15, 1.6), (16, 1.0)]), {'polished_deepslate': 4, 'deepslate_tiles': 1})
    # The level lies on the two corners across from it.
    mid, feet = _level(k, 91, 9, 93, tops[1], tops[3])
    for z in (18, 84):
        h = math.floor(feet(z))
        for side in (87, 95):
            k.fill(side, h, z - 1, side, h + 2, z + 1, 'lime_stained_glass').set(side, h + 1, z, 'white_stained_glass')
    # People get into it by a door at each end, where the steps come up.
    for z in (12, 90):
        h = math.floor(feet(z))
        k.fill(87, h - 1, z - 2, 87, h + 3, z + 2, 'black_concrete').air(87, h, z - 1, 88, h + 2, z + 1)
    h = math.floor(feet(74))
    k.print_('NEARLY', 87, h - 1, 70, 'west', 'black_concrete')
    b = mid - 6
    h = math.floor(feet(b))
    for a in range(-3, 4):
        for v in range(0, 4):
            for d in range(-4, 5):
                q = (a / 2.9) ** 2 + ((v - 1.4) / 2.6) ** 2 + (d / 4.3) ** 2
                if 0.55 < q <= 1.12 and not (abs(a) < 1 and v < 2):
                    k.set(91 + a, h + v, b + d, 'white_stained_glass')
    k.loot(92, h, b + 1, 'west').set(90, h, b - 1, 'sea_lantern')
    k.note(90, h, b + 2, 'Where The Bubble Is', 'It is meant to be between the two black lines. It has been at this end since before there was an end.',
           'You can sit in it. From in here everything else is out.', facing='east')
    # The brick that is still to lay, buttered and waiting outside the gap it was cut for.
    pose = Pose((54, 4.0, 101.5), yaw=7)
    k.lump((44, 1, 95, 64, 8, 107), lambda p: cube(pose.into(p), 7.2, 2.4, 3.7, 0.8), RED)
    k.lump((44, 1, 95, 64, 9, 107), lambda p: np.where((lambda q: (np.abs(q[0] + 8) < 1.1) & (np.abs(q[2]) < 3.2) & (np.abs(q[1]) < 2.2) | (np.abs(q[1] - 2.9) < 0.6) & (np.abs(q[2]) < 2.4) & (np.abs(q[0]) < 5.5))(pose.into(p)), -1.0, 1.0), MORTAR)
    k.fill(49, 0, 97, 49, 1, 106, 'stripped_spruce_log[axis=z]').fill(59, 0, 97, 59, 1, 106, 'stripped_spruce_log[axis=z]')
    k.ground(SOIL, lambda x, z: max(abs(x - m) / 53, abs(z - 54) / 55), 3)
    k.note(45, 1, 98, 'Foreman\'s Book', 'Wall to be completed by the end of the shift. Check the line.',
           'The line is out. The line has been out since the first course. We were told to check the line and not to move it.\nOne brick to go. The gap is a brick wide. The brick is a brick wide. It does not go in.', facing='south')
    k.loot(56, 1, 9, 'south').loot(53, 66, 20, 'north').bench(50, 66, 21, 'north', 2, 'jungle_stairs').set(49, 66, 16, 'barrel[facing=up]').set(49, 67, 16, 'candle[candles=2,lit=true]').set(54, 66, 17, 'cartography_table')
    k.stand(36, 1, 40, yaw=270, look='bondwork')
    k.lamp(43, 1, 98, 5, 'dark_oak_fence', 'east', foot='brick_wall').lamp(66, 1, 98, 5, 'dark_oak_fence', 'west', foot='brick_wall')
    k.lair((51, 1, 56), (51, 1, 13))
    return k.finish(ground=SOIL)


# the subject

DOOR = {'waxed_oxidized_cut_copper': 6, 'waxed_oxidized_copper': 1}
WALL = {'white_concrete': 7, 'smooth_quartz': 1}
CLAY = {'polished_cinnabar': 4, 'cinnabar_bricks': 1, 'red_terracotta': 1}


def _torn(k, n, most, seed):
    """An edge as it breaks: n numbers that wander between 0 and most in steps."""
    k.dice(seed)
    out, at = [], most / 2
    while len(out) < n:
        at = min(most, max(0, at + k.rng.choice((-3, -2, -1, -1, 1, 1, 2, 3))))
        out += [at] * k.rng.choice((1, 2, 2, 3, 4))
    return np.array(out[:n], float)


def subject(c):
    from places_forms import pixels
    k = Titan(c.build('onebrick_subject', (84, 76, 68), 'the fire door of a wrecked laboratory as this place remembers it, fifty high and standing open by a hand, and the brick that has kept it from shutting. '
                      'On the other side is the landing it was, with the same door and the same brick in the size they had'))
    k.ground({'smooth_stone': 6, 'andesite': 2, 'light_gray_concrete': 1}, lambda x, z: max(abs(x - 40) / 40, (z - 26) / 40 if z > 26 else (26 - z) / 27), 4)
    # A piece of the wall the door hung in, torn out with its frame.
    left, right, over = _torn(k, 80, 7, 'left'), _torn(k, 80, 7, 'right'), _torn(k, 90, 6, 'over')

    def wall(p):
        x, y, z = np.broadcast_arrays(*p)
        yy, xx = np.clip(np.round(y), 0, 79).astype(int), np.clip(np.round(x), 0, 89).astype(int)
        back = np.where((z > 20) & (z < 24), 1.0, 0.0)
        return (np.abs(z - 22.5) < 3.2) & (x > 8 + left[yy] - back) & (x < 75 - right[yy] + back) & (y < 73 - over[xx] + back)

    def face(x, y, z):
        if 20 < z < 25 and (k.rng.random() < 0.85):
            return {'stone_bricks': 3, 'andesite': 2, 'cobblestone': 1}
        return 'orange_concrete' if y in (21, 22) else {'light_gray_concrete': 6, 'smooth_stone': 1} if y < 21 else WALL
    k.body((4, 0, 17, 80, 75, 28), wall, face, fill={'stone_bricks': 3, 'andesite': 2})
    k.fill(24, 1, 18, 58, 54, 27, 'cyan_terracotta').air(27, 1, 18, 55, 51, 27).fill(24, 0, 17, 58, 0, 28, 'waxed_cut_copper')
    k.fill(26, 1, 21, 26, 52, 23, 'gray_concrete').fill(56, 1, 21, 56, 52, 23, 'gray_concrete').fill(26, 52, 21, 56, 52, 23, 'gray_concrete')
    for x, z, what in ((13, 22, 'waxed_copper_block'), (18, 23, 'light_blue_concrete'), (67, 22, 'yellow_concrete')):
        top = max(y for y in range(30, 75) if not k.empty(x, y, z))
        k.pipe([(x, 40, z), (x, min(74, top + 3), z)], what, r=1)
    for x, z in ((10, 22), (22, 21), (31, 23), (62, 22), (71, 23), (46, 22)):
        top = max((y for y in range(30, 75) if not k.empty(x, y, z)), default=None)
        if top and top < 72:
            k.fill(x, top + 1, z, x, min(75, top + 2 + (x + z) % 3), z, 'iron_bars')
    # The leaf: it hangs on the right and stands open towards us. Fire doors are filled with paper combs, so this one is as well.
    hinge = Pose((55.5, 1, 26.5), yaw=142)
    keep, shut = pixels('KEEP')[0], pixels('SHUT')[0]

    def paint(x, y, z):
        u, v, w = hinge.into((x, y, z))
        v = round(v)
        if 1 < v <= 7:
            return 'iron_block'
        if 28 <= v <= 45 and 9.3 <= u <= 19.7:
            return 'gray_concrete' if v in (28, 45) or not 10.4 <= u <= 18.6 else 'black_stained_glass' if v % 5 == 2 or round(u) % 4 == 2 else 'light_blue_stained_glass'
        if w < 0 and 36 <= x <= 52 and 13 <= v <= 26:
            i, j = x - 37, 25 - v
            return INK if (i, j) in keep or (i, j - 6) in shut else 'red_concrete'
        if w > 0 and 14 <= v <= 17 and u > 2:
            return 'waxed_copper_block'
        return DOOR
    slab = lambda half, long, low, high: lambda p: (lambda q: np.maximum(np.maximum(np.abs(q[0] - 14.2) - long, np.abs(q[2]) - half), np.maximum(low - q[1], q[1] - high)))(hinge.into(p))  # noqa: E731
    k.body((26, 1, 18, 62, 52, 52), slab(3.6, 14.2, 0.6, 50), [paint, 'honeycomb_block'], fill='honeycomb_block')
    # A crawl along its foot, a gallery behind the pane and a winding stair to each of them and to the top.
    k.room((26, 1, 18, 62, 52, 52), slab(1.7, 12.6, 8.6, 13.4), floor='oak_planks')
    k.room((26, 1, 18, 62, 52, 52), slab(1.7, 12.6, 28.6, 45.4), floor='oak_planks')
    at = lambda u: tuple(round(q) for q in (hinge.out(u, 0, 0)[0], hinge.out(u, 0, 0)[2]))  # noqa: E731
    winding(k, *at(13), 10, 29, 'oak', 'oak_log[axis=y]')
    winding(k, *at(23.6), 30, 51, 'oak', 'oak_log[axis=y]')
    x, z = at(4)
    k.bench(x, 30, z, 'west', 1, 'oak_stairs').set(at(7)[0], 30, at(7)[1] - 1, 'barrel[facing=up]').set(at(7)[0], 31, at(7)[1] - 1, LANTERN)
    k.set(at(4)[0], 10, at(4)[1], LANTERN).set(at(20)[0], 14, at(20)[1], HANGING)
    # The latch, and the hole over the brick that people use instead of it.
    k.hole((26, 8, 34, 40, 15, 52), lambda p: (lambda q: np.maximum(np.maximum(np.abs(q[0] - 28) - 3, np.abs(q[2]) - 1.3), np.abs(q[1] - 11.4) - 1.6))(hinge.into(p)))
    k.lump((22, 18, 34, 40, 26, 54), lambda p: (lambda q: np.maximum(np.maximum(np.abs(q[0] - 29) - 3, np.abs(q[2]) - 1.2), np.abs(q[1] - 21) - 1.6))(hinge.into(p)), 'waxed_copper_block')
    # The brick. It lies with one end against the leaf and has a maker's mark on top.
    lie = Pose((24.4, 5.4, 39.4), yaw=42)
    brick = k.body((6, 0, 20, 44, 12, 60), lambda p: cube(lie.into(p), 13, 4.9, 6.4, 1.0), CLAY, fill='bricks')
    mark = pixels('MFLUX')[0]
    for x in range(6, 44):
        for z in range(20, 60):
            u, _, w = lie.into((x, 0, z))
            if abs(u) <= 10.6 and abs(w) <= 3.6:
                i, j = round(u + 9), round(w + 2)
                k.set(x, 10, z, 'polished_cinnabar' if (i, j) in mark else 'air').set(x, 9, z, 'cinnabar_bricks')
    k.room((6, 1, 20, 44, 7, 60), lambda p: (lambda q: np.maximum(np.abs(q[0]) - 10.6, np.abs(q[2]) - 4.2) + 0 * q[1])(lie.into(p)), within=brick.deep(1), floor=BOARD, wall='bricks', roof='bricks')
    spot = lambda u, w: tuple(round(v) for v in (lie.out(u, 0, w)[0], lie.out(u, 0, w)[2]))  # noqa: E731
    for u, w, far in ((-6, -8, 6), (-6, 8, 6)):
        k.hole((6, 1, 20, 44, 4, 60), lambda p, u=u: (lambda q: np.maximum(np.abs(q[0] - u) - 1.6, np.abs(q[2]) - 9) + 0 * q[1])(lie.into(p)))
    x, z = spot(6, 0)
    k.air(x, 8, z, x, 10, z).ladder(x, z, 1, 9, 'north', back='bricks').set(x, 10, z, 'spruce_trapdoor[facing=north,half=bottom,open=false]').set(x, 10, z + 1, 'polished_cinnabar')
    for u, w, what in ((9, -3, 'barrel[facing=up]'), (9, -2, 'crafting_table'), (9, 3, 'cauldron'), (8, 3, 'smoker[facing=north,lit=true]'), (-9, 3, 'bookshelf'), (-9, 2, 'bookshelf'), (-9, -3, 'barrel[facing=east]'), (1, 3, 'spruce_slab[type=top]'), (0, 3, 'spruce_slab[type=top]'),
                       (-1, 3, 'spruce_slab[type=top]'), (2, -3, 'gray_wool'), (1, -3, 'gray_wool')):
        a, b = spot(u, w)
        k.soft(a, 1, b, what)
    for u in (-9, 0, 9):
        a, b = spot(u, 1)
        k.set(a, 7, b, HANGING)
    a, b = spot(0, 3)
    k.set(a, 2, b, 'candle[candles=2,lit=true]')
    a, b = spot(3, -2)
    k.note(a, 1, b, 'Kept In The Brick', 'Asked it to leave on Monday. Asked it to leave on Tuesday. It says it is holding something.', 'It is. I have moved in, so that there is somebody to take the message.\nThe way up is over my head. Mind the maker.', facing='west')
    # The closer: a box on top of the leaf and an arm in two parts to the wall, wide enough to walk on.
    k.lump((44, 51, 24, 58, 56, 38), lambda p: (lambda q: np.maximum(np.maximum(np.abs(q[0] - 5) - 3.4, np.abs(q[2]) - 2.4), np.abs(q[1] - 52) - 2.2))(hinge.into(p)), 'gray_concrete')
    k.trail([(43, 52, 36.4), (33, 55.5, 37), (25.5, 58, 31.5), (25.5, 58, 29)], 3, 'smooth_stone_slab', full='iron_block', under=('light_gray_concrete', 1))
    k.disc(33, 54, 37, 2.4, 'gray_concrete').disc(33, 53, 37, 1.4, 'gray_concrete')
    # The sign over it all. It is lit from inside, and the inside is a room.
    k.fill(28, 56, 26, 53, 65, 32, 'light_gray_concrete').fill(29, 57, 32, 52, 64, 32, 'lime_stained_glass')
    k.print_('EXIT', 41, 58, 32, 'south', INK)
    k.room((29, 57, 26, 52, 63, 31), floor='smooth_stone', wall=WALL, roof='light_gray_concrete')
    k.fill(29, 57, 32, 52, 64, 32, 'lime_stained_glass').print_('EXIT', 41, 58, 32, 'south', INK)
    for x in (32, 38, 44, 50):
        k.set(x, 64, 27, 'verdant_froglight[axis=y]').set(x, 64, 30, 'verdant_froglight[axis=y]')
    k.air(28, 58, 28, 28, 60, 30).fill(24, 57, 27, 28, 57, 31, 'light_gray_concrete')
    k.set(29, 57, 28, 'smooth_stone_slab[type=bottom]').set(29, 57, 29, 'smooth_stone_slab[type=bottom]').set(29, 57, 30, 'smooth_stone_slab[type=bottom]')
    k.desk(44, 57, 26, 'south', 3, 'spruce').set(49, 57, 26, 'barrel[facing=south]').set(50, 57, 26, 'barrel[facing=up]').bench(36, 57, 26, 'south', 3, 'smooth_quartz_stairs').loot(52, 57, 29, 'west').set(52, 57, 27, 'potted_fern')
    k.note(39, 57, 26, 'Way Out', 'This is the sign. The way out is under it and has a door on it, and the door has a brick under it.', 'In a fire everybody can get out. In a delivery everybody can get in.\nThere has only ever been the delivery.', facing='south')
    # What it opens on: the landing it was, no larger than it was.
    k.fill(33, 0, 3, 52, 0, 15, 'light_gray_concrete').fill(34, 0, 4, 51, 0, 14, 'smooth_stone')
    for x in range(34, 47):
        high = 5 - (x > 43) - (x > 45) * 2
        k.fill(x, 1, 8, x, high, 8, 'white_concrete')
        if high > 3:
            k.set(x, 2, 8, 'orange_concrete')
    k.fill(34, 1, 4, 34, 4, 7, 'white_concrete').fill(34, 1, 4, 34, 2, 4, 'air').fill(43, 1, 5, 43, 4, 7, 'white_concrete')
    k.air(39, 1, 8, 39, 2, 8)
    for half in ('lower', 'upper'):
        k.set(39, 1 + (half == 'upper'), 8, 'warped_door[facing=north,half=%s,hinge=right,open=true]' % half)
    k.set(38, 3, 8, 'white_concrete').set(39, 3, 9, 'verdant_froglight[axis=y]').set(40, 1, 9, 'brick_slab[type=bottom]')
    k.set(41, 3, 8, 'red_concrete').set(37, 4, 5, 'sea_lantern').fill(35, 4, 5, 42, 4, 7, 'light_gray_concrete').set(38, 4, 6, 'sea_lantern')
    k.set(35, 1, 7, 'barrel[facing=up]').set(35, 1, 6, 'iron_bars').loot(41, 1, 6, 'west', 'onebrick_chimney_row')
    k.flight(47, 1, 11, 'north', 4, 3, 'stone_brick_stairs', under='stone_bricks', rail='iron_bars').fill(46, 4, 5, 50, 4, 7, 'stone_bricks').fill(46, 1, 5, 50, 3, 7, 'stone_bricks').set(50, 5, 5, 'iron_bars').set(49, 5, 5, 'iron_bars').set(48, 4, 5, 'stone_brick_slab[type=bottom]')
    k.note(37, 1, 10, 'Door Notice', 'FIRE DOOR. KEEP CLOSED. Do not prop.', 'Propped with a brick at 08:10 for the delivery. The delivery was a long time ago. The brick has not been asked to leave.\nIt has been asked a great deal since.', facing='south')
    k.zone('subject', 40, 1, 10, 40, 1, 10)
    # What came down with the wall.
    for x, z, r in ((8, 30, 3.2), (75, 25, 3.6), (70, 16, 3.0), (12, 14, 3.4)):
        k.rubble(x, z, r, {'white_concrete': 3, 'light_gray_concrete': 2, 'stone_bricks': 2, 'andesite': 1}, 1, 3)
    k.lamp(60, 1, 40, 5, 'dark_oak_fence', 'west', foot='brick_wall')
    return k.finish(ground=SOIL)


# the thin point

YELLOW = {'yellow_concrete': 7, 'yellow_terracotta': 1}


def _bond(x, y, z):
    """What a place in the face of the wall is: a brick thirteen long and four high, or the joint round it."""
    n = (y - 1) // COURSE
    u = x + z + (7 if n % 2 else 0)
    return JOINT if (y - 1) % COURSE == COURSE - 1 or u % 14 == 0 else TONES[(u // 14 * 2 + n * 3) % 4]


def thin_point(c):
    k = Titan(c.build('onebrick_thin_point', (96, 74, 62), 'where a flight of stairs was taken out of the wall in one piece for the storeroom. The hole has its steps in the ceiling. The crane that lifted it is '
                      'still standing over it with the slings tight round nothing'))
    # How high the missing piece reached and where its underside was. One walks up the underside now.
    over = lambda x: np.minimum(24, 1 + 2 * (np.clip(np.floor((x - 14) / 4), 0, 11) + 1))  # noqa: E731
    under = lambda x: 1 + np.clip((x - 28) * 0.5, 0, 17)  # noqa: E731

    def wall(p):
        x, y, z = np.broadcast_arrays(*p)
        n = np.clip((y - 1) // COURSE, 0, 9)
        left = 8 + np.where(n % 2 == 1, 0, 7) + np.where(n == 9, 14, 0)
        right = 88 - np.where(n % 2 == 1, 7, 0) - np.maximum(0, n - 6) * 7
        return (x >= left) & (x < right) & (z >= 10) & (z < 24) & (y >= 1) & (y < 51)
    k.body((6, 1, 8, 90, 51, 26), wall, _bond, fill='bricks')
    k.room((14, 1, 10, 75, 25, 23), lambda p: np.maximum(p[1] - over(p[0]) + 0.5, under(p[0]) - p[1] - 0.4) + 0 * p[2], floor=CREAM, wall=CREAM, roof=CREAM)
    k.trail([(26, 1, 16.5), (62, 18, 16.5), (69, 18, 16.5)], 14, 'smooth_sandstone_slab', full='smooth_sandstone', clear=3)
    # The door the flight went up to. It opens on what is missing.
    k.room((63, 25, 13, 73, 42, 22), floor=BOARD, wall='white_terracotta', roof='stripped_oak_wood[axis=x]')
    k.fill(62, 25, 23, 74, 43, 24, INK)
    for y in range(25, 42):
        for x in range(63, 74):
            panel = x not in (63, 64, 68, 72, 73) and y not in (25, 26, 27, 33, 34, 35, 40, 41)
            k.set(x, y, 23, 'light_blue_concrete' if panel else 'blue_concrete').set(x, y, 24, 'air')
    k.fill(66, 34, 24, 70, 34, 24, 'waxed_cut_copper').fill(64, 33, 24, 64, 34, 24, 'waxed_copper_block').set(64, 34, 25, 'waxed_copper_block')
    for half in ('lower', 'upper'):
        k.set(68, 25 + (half == 'upper'), 23, 'warped_door[facing=south,half=%s,hinge=left,open=false]' % half)
    k.fill(61, 24, 24, 75, 24, 24, 'smooth_stone')
    k.fill(18, 28, 24, 55, 43, 24, 'black_concrete').fill(19, 29, 24, 54, 42, 24, INK)
    k.print_('MIND THE', 37, 37, 24, 'south', 'black_concrete').print_('STEP', 37, 30, 24, 'south', 'red_concrete')
    # Up to the door by a ladder at the end of the landing, and to the top by a stair in the wall.
    k.air(74, 25, 14, 74, 27, 15).ladder(75, 14, 18, 25, 'south', back=CREAM).fill(75, 24, 15, 75, 24, 16, 'bricks').air(75, 25, 14, 75, 27, 16).fill(75, 18, 13, 75, 27, 13, CREAM)
    winding(k, 58, 16, 25, 50, 'brick', 'bricks')
    k.air(60, 25, 16, 62, 27, 16).fill(60, 24, 16, 62, 24, 16, 'bricks')
    for y in (31, 38, 45):
        k.pierce(58, y, 18, 'south', 1, 2, 'iron_bars', back=1)
    # What the door room is for now.
    k.table(66, 25, 17, 3, 2, 'spruce', ('blue_carpet', 'white_carpet', 'candle[candles=2,lit=true]')).chair(67, 25, 19, 'north', 'spruce_stairs').bed(64, 25, 14, 'north', 'orange').set(65, 25, 13, 'spruce_slab[type=top]').set(65, 26, 13, 'candle[candles=3,lit=true]')
    for i, row in enumerate(('..........w', '........www', '......www..', '....www....', '..www......', 'www........')):
        for j, ch in enumerate(row):
            k.set(63 + j, 37 - i, 12, INK if ch == 'w' else 'blue_concrete')
    k.fill(72, 25, 13, 73, 25, 13, 'barrel[facing=south]').set(72, 26, 13, LANTERN).loot(63, 25, 21, 'east', kind='barrel').set(63, 25, 19, 'crafting_table')
    k.fill(73, 31, 16, 73, 31, 20, 'dark_oak_planks').set(72, 31, 18, 'waxed_copper_block')
    for y, row in ((30, 'oyoyo'), (29, 'oyoyo'), (28, 'yyyyy'), (27, 'oyoyo')):
        for j, ch in enumerate(row):
            k.set(72, y, 16 + j, 'orange_wool' if ch == 'o' else 'yellow_wool')
    k.fill(68, 38, 18, 68, 42, 18, CHAIN).set(68, 37, 18, HANGING).pierce(69, 30, 13, 'north', 3, 4, 'glass_pane', back=1)
    # The top of the wall, as they left it.
    _giant(k, 30, 51, 12, 42, 54, 17, TONES[1])
    _giant(k, 28, 51, 18, 33, 54, 22, TONES[3])
    k.disc(46, 51, 14, 3.2, 'spruce_planks').disc(46, 52, 14, 2.3, MORTAR).disc(46, 53, 14, 1.3, MORTAR).lamp(49, 51, 21, 4, 'dark_oak_fence', foot='brick_wall')
    # The crane: two legs like the letter A at each end and two girders between them.
    for x in (6, 89):
        for z0, z1 in ((29, 38), (53, 44)):
            k.lump((x - 3, 1, 26, x + 3, 57, 57), lambda p, z0=z0, z1=z1, x=x: bar(p, (x, 0, z0), (x, 54, z1), 1.5), lambda a, b, d: 'black_concrete' if b < 9 and (b + d) % 4 < 2 else YELLOW)
            k.fill(x - 2, 0, z0 - 2, x + 2, 1, z0 + 2, 'gray_concrete')
        k.fill(x, 20, 33, x, 21, 49, YELLOW).fill(x - 1, 53, 37, x + 1, 56, 45, YELLOW)
    for z in (37, 44):
        k.fill(3, 53, z, 92, 56, z + 1, YELLOW)
        for x in range(3, 93):
            if (x // 2) % 4 == 0 and 9 < x < 86:
                k.set(x, 54, z if z < 40 else z + 1, 'black_concrete').set(x, 55, z if z < 40 else z + 1, 'black_concrete')
        k.fill(4, 57, z if z > 40 else z, 4, 57, z + 1, 'iron_bars').fill(91, 57, z, 91, 57, z + 1, 'iron_bars')
    for x in range(12, 88, 12):
        k.fill(x, 54, 39, x, 54, 43, 'iron_block')
    k.trail([(54.5, 51, 22), (54.5, 58, 37)], 2, 'spruce_slab').fill(53, 57, 37, 56, 57, 38, 'gray_concrete')
    # The crab with the driver's cab on it, and the frame that hangs from it.
    k.fill(38, 57, 36, 56, 57, 46, 'gray_concrete').fill(40, 55, 39, 52, 56, 43, 'iron_block')
    cab = k.body((39, 57, 36, 49, 64, 46), lambda p: cube((p[0] - 44, p[1] - 60, p[2] - 41), 4.6, 3.6, 4.6, 1.2), YELLOW)
    k.room((40, 58, 37, 48, 63, 45), within=cab.deep(1), floor=BOARD, wall='white_terracotta', roof='white_terracotta')
    k.pierce(44, 59, 37, 'north', 5, 3, 'glass_pane').pierce(44, 59, 45, 'south', 5, 3, 'glass_pane').pierce(40, 59, 41, 'west', 5, 3, 'glass_pane')
    k.air(48, 58, 40, 48, 59, 41).set(48, 58, 40, 'spruce_door[facing=west,half=lower,hinge=left,open=false]').set(48, 59, 40, 'spruce_door[facing=west,half=upper,hinge=left,open=false]').set(48, 58, 41, YELLOW).set(48, 59, 41, YELLOW)
    k.chair(43, 58, 39, 'north', 'spruce_stairs').set(41, 58, 38, 'polished_deepslate').set(41, 59, 38, 'lever[face=floor,facing=north,powered=true]').set(45, 58, 38, 'polished_deepslate').set(45, 59, 38, 'lever[face=floor,facing=north,powered=false]')
    k.set(42, 62, 41, HANGING).loot(41, 58, 44, 'east').set(41, 58, 43, 'spruce_slab[type=top]').set(41, 59, 43, 'candle[candles=2,lit=true]').set(47, 58, 44, 'cauldron').set(46, 58, 44, 'barrel[facing=up]')
    k.fill(44, 64, 41, 44, 65, 41, 'yellow_concrete').set(44, 66, 41, 'redstone_lamp[lit=true]')
    k.note(47, 58, 43, 'Crane Log', 'Load: one flight with landing, eleven tonnes. Up at 09:40.\nDown at:',
           'It was on the hook at noon. It was on the hook at one. The slings are still tight and I can see through it.\nI have asked for somebody to come and look. They came and looked through it too.', facing='west')
    for x in range(14, 77):
        for z in (35, 48):
            k.set(x, 45, z, YELLOW)
    for x in (14, 30, 46, 62, 76):
        k.fill(x, 45, 36, x, 45, 47, YELLOW)
    for x in (30, 62):
        for z in (38, 45):
            k.line((x, 46, z), (44 + (x > 44) * 4, 56, z), 'polished_deepslate')
    # Every sling ends where the piece begins, so the steps are there as long as one looks at the chains.
    for n, x in enumerate(range(16, 77, 4)):
        top, foot = int(over(np.array(float(min(x, 61))))) + 11, math.floor(float(under(np.array(float(x))))) + 11
        for z in (35, 48):
            k.fill(x, top + 1, z, x, 44, z, CHAIN).fill(x - 1, top, z, x + 1, top, z, 'stripped_oak_wood[axis=x]')
            if n % 2:
                k.fill(x, foot, z, x, top - 1, z, 'orange_wool')
        if n % 2:
            k.fill(x, foot, 35, x, foot, 48, 'orange_wool')
    # The survey: stakes round the hole, a level on three legs and the crate it was to go in.
    for n, (x, z) in enumerate(((10, 28), (22, 28), (34, 28), (46, 28), (58, 28), (70, 28), (82, 28), (82, 6), (62, 6), (42, 6), (22, 6))):
        k.fill(x, 1, z, x, 2, z, 'oak_fence').set(x, 3, z, 'orange_wool')
    for a, b in ((-1, 0), (1, 1), (1, -1)):
        k.set(24 + a, 1, 38 + b, 'dark_oak_fence').set(24 + a, 2, 38 + b, 'dark_oak_fence')
    k.fill(23, 3, 37, 25, 3, 39, 'dark_oak_slab[type=bottom]').set(24, 4, 38, 'yellow_concrete').set(24, 4, 37, 'lightning_rod[facing=north]').set(24, 4, 39, 'stone_button[face=wall,facing=south]')
    k.fill(40, 1, 50, 58, 1, 57, 'spruce_slab[type=bottom]').fill(42, 2, 51, 56, 2, 56, 'spruce_planks')
    for n in range(4):
        k.fill(42 + n * 4, 3, 51, 45 + n * 4 - (n == 3), 2 + (n + 1), 51, 'spruce_planks').fill(42 + n * 4, 3, 56, 45 + n * 4 - (n == 3), 2 + (n + 1), 56, 'spruce_planks')
        k.fill(42 + n * 4, 3, 52, 45 + n * 4 - (n == 3), 3, 55, 'hay_block')
    k.zone('thin', 68, 18, 17, 68, 18, 17)
    k.note(22, 1, 30, 'Survey Stake 7', 'Course 40 to 52. Twelve treads and a landing, one piece. Taken from the east face and not from anywhere else.',
           'The brick behind is clean. It has never had steps on it. It is a little surprised and so is the mortar.', facing='south')
    k.note(70, 25, 20, 'Behind The Door', 'Open the door, turn left and mind the step.', 'The new lad did not mind it. He is fine. He came down on the place where it was and it held.\nWe have put up a sign.', facing='west')
    return k.finish(ground=SOIL)


# the post

def post(c):
    from places_forms import pixels
    k = Titan(c.build('onebrick_post', (62, 38, 78), 'the camp MFLUX left, under the hard hat somebody of that size put down and never came back for. One side of it is propped on a brick so the air gets in. '
                      'It is the only place here that was ever meant to keep anybody safe'))
    cx, cz = 30, 34
    hat = Pose((cx, 6.3, cz), pitch=-9)
    seven = pixels('7')[0]
    near = lambda q, a, b, d: egg((q[0], np.maximum(q[1], 0), q[2]), a, b, d)  # noqa: E731
    ribs = lambda q: (np.abs(q[0]) < 1.9) | (np.abs(np.abs(q[0]) - 7) < 1.4)  # noqa: E731

    def dome(p):
        q = hat.into(p)
        return np.maximum(near(q, 19.6, 19, 24.6) - np.where(ribs(q) & (np.abs(q[2]) < 22), 1.9, 0.0), -q[1] - 0.8)

    def brim(p):
        q = hat.into(p)
        return np.maximum(np.sqrt((q[0] / 23.5) ** 2 + (q[2] / np.where(q[2] > 0, 34, 28)) ** 2) * 23.5 - 23.5, np.abs(q[1] + 0.1) - 0.85)

    def paint(x, y, z):
        u, v, w = hat.into((x, y, z))
        if abs(u) > 10 and math.hypot(v - 9.6, w) < 7.4:
            i, j = math.floor(((w if u < 0 else -w) + 3) / 2), 4 - math.floor((v - 4.6) / 2)
            return 'black_concrete' if (i, j) in seven else INK
        if 1.4 < v < 3.4:
            return 'black_wool'
        worn = noise(x, y, z, 2.6)
        if worn < -0.95 or v < 1.4 and worn > 0.9:
            return 'light_gray_concrete'
        return 'yellow_concrete' if v < 6 or ribs((u,)) or abs(u) > 8.6 else 'honeycomb_block'
    k.body((6, 1, 2, 54, 14, 70), brim, paint)
    k.body((6, 1, 2, 54, 32, 70), dome, paint)
    k.hole((6, 1, 2, 54, 32, 70), lambda p: (lambda q: np.maximum(near(q, 17.6, 17, 22.4), -q[1] - 1.2))(hat.into(p)))
    # The band that sits on a head and the straps that carry the crown. A strap makes a good ladder and a cradle makes a good bed.
    k.body((6, 1, 2, 54, 16, 70), lambda p: (lambda q: np.maximum(np.abs(near((q[0], 0 * q[1], q[2]), 16.8, 9, 21.4)) - 0.8, np.abs(q[1] - 4.4) - 1.8))(hat.into(p)), INK)
    k.disc(cx, 14, cz - 2, 8.4, 'white_wool')
    for d in range(-20, 21):
        for w in (-1, 0, 1):
            for x, z in ((cx + d, cz - 2 + w), (cx + w, cz - 2 + d), (cx + round(d * 0.72) + w, cz - 2 + round(d * 0.72)), (cx + round(d * 0.72) + w, cz - 2 - round(d * 0.72))):
                u, v, w_ = hat.into((x, 14, z))
                if (u / 18.4) ** 2 + (v / 17.6) ** 2 + (w_ / 23) ** 2 < 1 and k.empty(x, 14, z):
                    k.set(x, 14, z, 'white_wool')
    k.fill(cx, 15, cz - 5, cx, 24, cz - 5, INK).fill(cx - 1, 15, cz - 5, cx + 1, 15, cz - 5, INK)
    k.fill(cx - 10, 1, cz - 3, cx - 10, 14, cz - 2, 'black_wool').fill(cx - 10, 6, cz - 3, cx - 10, 7, cz - 2, 'iron_block').air(cx - 9, 14, cz - 3, cx - 9, 17, cz - 2)
    k.ladder(cx - 9, cz - 3, 1, 14, 'east').ladder(cx - 9, cz - 2, 1, 14, 'east')
    # The lamp on its front.
    for r, a, b, what in ((6.4, 19, 27, 'black_concrete'), (5.2, 26.4, 28, 'waxed_copper_block'), (4.2, 26.4, 28.6, 'ochre_froglight[axis=z]')):
        k.lump((18, 8, 50, 42, 30, 74), lambda p: (lambda q: bar(q, (0, 10.6, a), (0, 10.6, b), r))(hat.into(p)), what)
    # The brick that holds it open.
    _giant(k, 7, 1, 58, 23, 10, 67, TONES[0])
    k.fill(10, 11, 60, 20, 11, 65, 'cinnabar_bricks').fill(11, 11, 61, 19, 11, 64, 'air')
    # Bed, bench, tea.
    k.disc(cx, 0, cz - 2, 17.5, {'packed_mud': 4, 'coarse_dirt': 2, BRICK: 1}).disc(cx, 0, cz, 9.6, BOARD)
    x, z = cx, cz
    k.rug(x - 2, z - 1, x + 2, z + 2, 1, 'orange', 'yellow')
    for i, what in enumerate(('crafting_table', 'smithing_table', 'spruce_slab[type=top]', 'spruce_slab[type=top]', 'stonecutter[facing=south]', 'anvil[facing=west]')):
        k.set(x - 4 + i, 1, z - 9, what)
    k.set(x - 2, 2, z - 9, 'candle[candles=3,lit=true]').fill(x - 4, 1, z - 10, x + 1, 1, z - 10, 'spruce_planks').fill(x - 4, 2, z - 10, x + 1, 3, z - 10, 'spruce_planks').set(x - 3, 3, z - 9, 'tripwire_hook[facing=south]').set(x, 3, z - 9, 'tripwire_hook[facing=south]')
    k.bed(x + 8, 1, z - 7, 'north', 'yellow').set(x + 9, 1, z - 8, 'spruce_slab[type=top]').set(x + 9, 2, z - 8, 'candle[candles=2,lit=true]')
    k.set(x + 7, 1, z, 'campfire[lit=true,facing=west]').fill(x + 7, 1, z - 1, x + 7, 3, z - 1, 'spruce_fence').fill(x + 7, 1, z + 1, x + 7, 3, z + 1, 'spruce_fence').set(x + 7, 3, z, 'spruce_fence').set(x + 9, 1, z + 1, 'cauldron').set(x + 9, 1, z + 2, 'barrel[facing=west]').set(x + 9, 1, z + 3, 'barrel[facing=up]').set(x + 9, 2, z + 3, LANTERN)
    k.bench(x + 4, 1, z + 5, 'north', 3, 'spruce_stairs').table(x - 6, 1, z + 4, 3, 2, 'spruce', ('decorated_pot[facing=south]', 'flower_pot')).chair(x - 5, 1, z + 3, 'south', 'spruce_stairs')
    k.loot(x - 7, 1, z - 6, 'east', kind='barrel').set(x - 7, 1, z - 5, 'barrel[facing=east]').set(x - 7, 2, z - 6, 'potted_fern')
    k.note(x - 1, 1, z - 5, 'Post 7', 'Bed, bench, tea. The bench makes the good tools and only here. Do not take it home, it will not go.', 'Signed for by the last shift. Nobody has come to sign it back.', facing='south')
    # The cradle.
    k.bed(x - 4, 15, z - 3, 'north', 'white').set(x - 5, 15, z - 4, 'barrel[facing=up]').set(x - 5, 16, z - 4, 'candle[candles=3,lit=true]').shelves(x + 2, 15, z - 8, 'south', 3, 1).set(x + 5, 15, z, 'spruce_slab[type=top]').set(x + 5, 16, z, LANTERN)
    k.rug(x - 1, z - 1, x + 2, z + 1, 15, 'yellow').chair(x + 3, 15, z - 2, 'west', 'smooth_quartz_stairs')
    # The crow's nest on the crown.
    for a in range(x - 4, x + 5):
        for b in range(z - 9, z + 3):
            if math.hypot((a - x) / 4.4, (b - z + 3) / 6) <= 1.05:
                low = max((y for y in range(20, 30) if not k.empty(a, y, b)), default=None)
                if low:
                    k.fill(a, low, b, a, 26, b, 'yellow_concrete').air(a, 27, b, a, 31, b)
                    if math.hypot((a - x) / 4.4, (b - z + 3) / 6) > 0.83:
                        k.set(a, 27, b, 'iron_bars')
    k.fill(x, 15, z - 5, x, 26, z - 5, INK).air(x, 15, z - 4, x, 30, z - 4).ladder(x, z - 4, 15, 26, 'south')
    k.chair(x - 2, 27, z - 6, 'south', 'spruce_stairs').loot(x + 2, 27, z - 6, 'south').fill(x - 2, 27, z, x - 2, 29, z, 'spruce_fence').set(x - 2, 30, z, LANTERN)
    k.note(x + 2, 27, z - 1, 'On The Crown', 'You can see the whole site from up here. Nobody on it is wearing one of these.', 'We asked whose it is. They said it has a number on it. It has a 7 on it and so do we.', facing='north')
    k.zone('post', cx, 1, cz, cx, 1, cz)
    k.lamp(46, 1, 64, 5, 'dark_oak_fence', 'west', foot='brick_wall')
    return k.finish(ground=SOIL)


# the mixer

def mixer(c):
    from joinery import curve
    k = Titan(c.build('onebrick_mixer', (66, 52, 92), 'the mixer for the whole site, tipped to pour. What ran out of it has never set and bears people, and the drum is a hall with a floor of mortar. '
                      'The plug lies on the ground a street away and was never put in'))
    cx = 32
    drum = Pose((cx, 32, 18), pitch=112)
    outer, inner = [(0, 8), (4, 12.5), (12, 17), (23, 17), (37, 10.5), (45, 9.2)], [(2, 6), (5, 10.5), (12.5, 15), (22.5, 15), (36.5, 8.6), (48, 7.4)]
    box = cx - 20, 5, 6, cx + 20, 44, 66

    def paint(x, y, z):
        u, v, w = drum.into((x, y, z))
        if 6 < v < 8 or 30 < v < 32:
            return INK
        if noise(x, y, z, 2.1) > 1.05 - v / 90 - (0.25 if w > 0 else 0):
            return MORTAR
        return {'orange_concrete': 7, 'orange_terracotta': 1}
    k.body(box, lambda p: lathe(drum.into(p), outer), paint)
    k.lump(box, lambda p: np.maximum(lathe(drum.into(p), [(43, 11), (46, 11)]), 0 * p[0] - 1), 'orange_terracotta')

    def teeth(p):
        q = drum.into(p)
        return np.maximum(np.hypot(q[0], q[2]) - 18.2 - np.where(np.cos(np.arctan2(q[2], q[0]) * 28) > 0, 1.3, 0), np.abs(q[1] - 17.5) - 1.4)
    k.lump((cx - 21, 5, 6, cx + 21, 46, 66), teeth, {'polished_deepslate': 3, 'deepslate_tiles': 1})
    k.hole(box, lambda p: lathe(drum.into(p), inner))
    # Three blades wind along the inside. What the drum had in it stands level, as mortar should.
    k.lump(box, lambda p: (lambda q: np.maximum(lathe(q, inner), np.maximum(np.interp(q[1], [r[0] for r in inner], [r[1] for r in inner]) - 3.2 - np.hypot(q[0], q[2]),
           np.abs((np.arctan2(q[2], q[0]) - q[1] * 0.085) % (TAU / 3) - 0.5) * 9 - 0.8)))(drum.into(p)), 'light_gray_concrete')
    k.hole((cx - 14, 13, 24, cx + 14, 19, 64), lambda p: np.maximum(lathe(drum.into(p), inner), 0 * p[0] - 1))
    k.lump(box, lambda p: np.maximum(lathe(drum.into(p), inner), p[1] - 12.4), MORTAR)
    # The frame, the wheels and the two arms the drum turns in.
    frame = {'cyan_terracotta': 4, 'gray_concrete': 1}
    for s in (-1, 1):
        x = cx + s * 21
        k.fill(x - 1, 8, 6, x + 1, 10, 60, frame)
        for z in (17, 48):
            k.lump((x - 3, 8, 10, x + 3, 30, 56), lambda p, z=z, x=x: bar(p, (x, 9, z), (x, 26, 33.8), 1.7), frame)
        k.lump((cx - 30, 18, 26, cx + 30, 34, 42), lambda p, s=s: bar(p, (cx + s * 16, 25.6, 33.8), (cx + s * 24, 25.6, 33.8), 4.4), 'polished_deepslate')
        k.fill(x - 1, 1, 57, x + 1, 8, 59, frame).fill(x - 3, 0, 55, x + 3, 0, 61, 'smooth_stone').fill(x - 2, 1, 56, x + 2, 1, 60, 'gray_concrete')
        for r, a, b, what in ((9.4, 24, 28, 'black_concrete'), (6, 23.5, 28.4, 'light_gray_concrete'), (5, 24, 28.4, 'yellow_concrete'), (1.6, 21, 29.4, 'iron_block')):
            k.lump((0, 0, 8, 65, 22, 32), lambda p, a=a, b=b, r=r, s=s: bar(p, (cx + s * a, 9.4, 20), (cx + s * b, 9.4, 20), r), what)
    k.fill(cx - 21, 8, 5, cx + 21, 10, 7, frame).fill(cx - 21, 1, 57, cx + 21, 3, 59, 'air').fill(cx - 20, 7, 57, cx + 20, 8, 59, frame)
    for s in (-1, 1):
        k.fill(cx + s * 21 - 1, 1, 57, cx + s * 21 + 1, 8, 59, frame)
    k.wheel(cx - 28, 26, 34, 11, 'x', 'yellow_concrete', 'iron_block', hub='polished_deepslate', thick=2)
    k.fill(cx - 28, 26, 34, cx - 25, 26, 34, 'iron_block').fill(cx - 27, 25, 33, cx - 24, 27, 35, 'polished_deepslate')
    # The house of the motor. Its door is on the frame and the frame is a long way up.
    k.fill(cx - 9, 8, 1, cx + 9, 20, 13, {'orange_concrete': 6, 'orange_terracotta': 1}).fill(cx - 9, 20, 1, cx + 9, 20, 13, 'gray_concrete').fill(cx - 10, 21, 0, cx + 10, 21, 13, 'gray_concrete')
    k.room((cx - 8, 9, 2, cx + 8, 19, 12), floor='polished_andesite', wall='light_gray_concrete', roof='gray_concrete')
    for y in (12, 14, 16):
        k.fill(cx - 5, y, 1, cx + 5, y, 1, 'iron_bars')
    k.print_('2', cx + 5, 12, 13, 'south', INK, 1)
    k.fill(cx + 9, 8, 6, cx + 20, 10, 8, frame).air(cx + 9, 11, 7, cx + 9, 12, 7).set(cx + 8, 10, 7, 'polished_andesite').set(cx + 8, 10, 6, 'polished_andesite').set(cx + 8, 10, 8, 'polished_andesite').set(cx + 7, 9, 7, 'polished_andesite_slab[type=top]').set(cx + 6, 9, 7, 'polished_andesite_slab[type=bottom]')
    k.set(cx + 9, 11, 7, 'spruce_door[facing=west,half=lower,hinge=left,open=false]').set(cx + 9, 12, 7, 'spruce_door[facing=west,half=upper,hinge=left,open=false]')
    k.body((cx - 8, 9, 3, cx + 4, 18, 12), lambda p: bar(p, (cx - 6.4, 12, 7), (cx - 0.6, 12, 7), 3.1), lambda x, y, z: 'polished_deepslate' if x % 2 else 'waxed_cut_copper')
    k.body((cx - 1, 9, 3, cx + 2, 18, 12), lambda p: bar(p, (cx, 12, 7), (cx + 0.9, 12, 7), 2.2), 'iron_block')
    for y in range(13, 20):
        k.set(cx, y, 6, 'black_wool').set(cx, y, 8, 'black_wool')
    k.set(cx - 6, 16, 7, 'redstone_lamp[lit=true]').set(cx + 4, 19, 4, HANGING).set(cx + 4, 19, 10, HANGING).desk(cx + 7, 9, 3, 'south', 3, 'spruce').set(cx + 3, 9, 3, 'cauldron').set(cx + 2, 9, 3, 'barrel[facing=up]')
    k.loot(cx - 7, 9, 11, 'east').set(cx - 6, 9, 11, 'barrel[facing=up]').set(cx - 6, 10, 11, 'candle[candles=3,lit=true]')
    k.note(cx + 3, 9, 11, 'Behind The Belt', 'The lead is not plugged in. We followed it. It has never been plugged in.', 'It ran for as long as we were looking for the switch. When we stopped looking it stopped.\nIt is still warm. So is what is in it.', facing='north')
    k.air(cx + 7, 8, 11, cx + 8, 8, 12).fill(cx + 6, 1, 10, cx + 9, 1, 13, 'hay_block').set(cx + 7, 2, 12, 'hay_block')
    # In by the tongue, up along the wall and out through the arm.
    points = [(cx + 1, 1, 87), (cx - 3, 4, 81), (cx + 3, 7.5, 74), (cx - 1, 11, 67), (cx, 13, 62.6)]
    for (a, b, d), wide, low in ((points[0], 7.5, 0), (points[1], 9.5, 0), (points[2], 9.0, 3), (points[3], 8.4, 6), (points[4], 7.6, 9)):
        k.lump((cx - 16, 0, 52, cx + 16, b + 1, 91), lambda p, a=a, b=b, d=d, wide=wide: np.maximum(egg((p[0] - a, p[1] - b + 3.4, p[2] - d), wide, max(3.0, b * 0.75 + 1.6), 6.2), p[1] - b + 0.6), MORTAR, soft=True)
    k.trail(points + [(cx, 13, 52)], 5, 'smooth_stone_slab', full=MORTAR, under=(MORTAR, 2), clear=4)
    k.trail([(cx + 4, 13, 52), (cx + 7, 14.5, 48), (cx + 11, 18, 40), (cx + 12, 21.5, 32), (cx + 9.5, 23.5, 27.5), (cx + 10.5, 25, 33.8), (cx + 20, 25, 33.8)], 3, 'smooth_stone_slab', full='light_gray_concrete', under=('iron_block', 1), clear=3)
    k.air(cx + 12, 25, 33, cx + 26, 27, 35).fill(cx + 12, 24, 33, cx + 24, 24, 35, 'polished_deepslate').fill(cx + 25, 24, 33, cx + 26, 24, 35, frame)
    k.fill(cx + 25, 8, 33, cx + 25, 24, 33, frame).fill(cx + 25, 11, 34, cx + 25, 23, 34, 'air').ladder(cx + 25, 34, 11, 25, 'south', back=frame).air(cx + 25, 24, 35, cx + 26, 24, 35).air(cx + 26, 24, 33, cx + 26, 24, 34)
    k.fill(cx + 22, 10, 33, cx + 25, 10, 36, frame).fill(cx + 22, 11, 32, cx + 22, 14, 37, 'air').fill(cx + 22, 25, 36, cx + 25, 25, 36, 'iron_bars')
    k.fill(cx + 16, 10, 8, cx + 18, 10, 27, 'spruce_planks').fill(cx + 17, 10, 27, cx + 20, 10, 29, 'spruce_planks').air(cx + 16, 11, 7, cx + 18, 13, 29).air(cx + 19, 11, 27, cx + 22, 13, 36)
    # Who works here eats here.
    k.table(cx - 5, 13, 40, 3, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake')).chair(cx - 4, 13, 42, 'north', 'spruce_stairs').chair(cx - 6, 13, 40, 'east', 'spruce_stairs').set(cx - 5, 13, 34, 'barrel[facing=up]').set(cx - 5, 14, 34, LANTERN).loot(cx - 4, 13, 34, 'south', kind='barrel')
    k.set(cx + 1, 13, 33, 'cauldron').set(cx + 2, 13, 33, 'smoker[facing=south,lit=true]').set(cx - 1, 13, 31, 'gray_wool').set(cx, 13, 31, 'white_wool')
    k.note(cx - 4, 13, 57, 'Mixer Two', 'Three of sand and one of cement. Do not add water. It brings its own.', 'Do not switch it off. It has been off since Tuesday and it is still turning over what we said.', facing='south')
    # A sack, with somebody in it, and the end of the lead.
    sack = k.body((3, 1, 66, 19, 22, 82), lambda p: np.maximum(cube((p[0] - 11, p[1] - 9.4, p[2] - 74), 6.6 - np.clip(p[1] - 14, 0, 6) * 0.25, 9.6, 5.2 - np.clip(p[1] - 12, 0, 8) * 0.55, 2.2), 1 - p[1]), lambda x, y, z: 'light_gray_terracotta' if y in (4, 14) else 'white_terracotta', fill='clay')
    k.print_('MIX', 11, 7, 79, 'south', 'red_concrete')
    k.room((5, 1, 70, 17, 5, 78), within=sack.deep(1), floor=BOARD)
    k.pierce(15, 1, 74, 'east', 2, 3)
    k.set(6, 1, 74, 'hay_block').set(6, 1, 75, 'white_wool').set(7, 1, 71, 'barrel[facing=up]').set(7, 2, 71, LANTERN).set(9, 1, 71, 'crafting_table')
    curve(k, bend([(cx + 6, 1, 0), (cx + 20, 1, 3), (cx + 31, 1, 12), (cx + 30, 1, 40), (cx + 25, 1, 62), (cx + 29, 1, 72), (cx + 24, 1, 80)], 8, closed=False), 'black_concrete')
    k.fill(cx + 6, 1, 0, cx + 6, 9, 0, 'black_concrete')
    k.lump((48, 1, 78, 62, 8, 90), lambda p: np.maximum(cube((p[0] - 55, p[1] - 2, p[2] - 83.4), 3.6, 3.2, 3.2, 1), 1 - p[1]), INK)
    for x in (53, 57):
        k.fill(x, 2, 87, x, 2, 89, 'waxed_copper_block')
    k.fill(55, 4, 87, 55, 4, 90, 'waxed_copper_block')
    return k.finish(ground=SOIL)
