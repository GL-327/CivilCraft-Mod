"""The places of The Launch, copy A12.

The thought they all belong to: there is one second left and nobody will let it go. Whoever came has brought what one brings for a great noise, a pass, something to press, something for the ears and a
small rocket of their own, and all of it stands on the cape in the size the moment has, held in the second before.

  launch_blockhouse    the button, with those who were to press it inside and one chest between the contacts
  launch_tank_farm     the two tanks. They are a pair of ear defenders and they are full of quiet
  launch_gatehouse     the pass on its ribbon. One goes in where the picture would be
  launch_firing_room   the clock. The one has come down off it and nine rooms are left, one for each second that is over
  launch_other_rocket  new: the rocket somebody brought from home, in its bottle, with the spark still on the way
"""

import math

import numpy as np

from craft import DIRS  # noqa: F401
from places_forms import letters, pixels, stand_on, winding  # noqa: F401
from places_local import helix  # noqa: F401
from places_outlook import around  # noqa: F401
from places_titan import CHAIN, HANGING, LANTERN, TAU, Pose, Titan, bar, bend, chain_of, cube, cutout, egg, fuse, hoop, lathe, noise, rod  # noqa: F401

PAD, MARL, SHELL, DUNE = 'cc:launch_pad', 'cc:launch_marl', 'cc:launch_shellrock', 'cc:launch_dune'
WHITE, YELLOW, BLACK, RED, BLUE = 'white_concrete', 'yellow_concrete', 'black_concrete', 'red_concrete', 'blue_concrete'
CAPE = {DUNE: 5, MARL: 3}
SILVER = {'light_gray_concrete': 6, 'smooth_stone': 1}
PLANK = 'spruce_planks'


def draw(c):
    for place in (blockhouse, tank_farm, gatehouse, firing_room, other_rocket):
        place(c)


def _cape(k, cx, cz, rx, rz, power=2.0, what=CAPE):
    """The ground of a place, an oval of sand and marl."""
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            if abs((x - cx) / rx) ** power + abs((z - cz) / rz) ** power < 1 and k.get(x, 0, z) is None:
                k.set(x, 0, z, what)
    return k


# the pass

def gatehouse(c):
    k = Titan(c.build('launch_gatehouse', (102, 94, 64), 'the gate of the cape road. It is the pass itself, on its ribbon, as high as a block of flats. One goes in by the picture, which is of nobody. The next number is 4010 and nobody has come for it'))
    x0, x1, z0, z1, top = 32, 77, 22, 30, 66
    _cape(k, 51, 32, 50, 31, 3)
    k.fill(46, 0, 1, 57, 0, 62, PAD).fill(51, 0, 1, 52, 0, 62, 'white_concrete')
    for z in range(1, 63):
        if z % 6 < 2:
            k.fill(51, 0, z, 52, 0, z, PAD)
        k.set(46, 0, z, BLUE).set(57, 0, z, BLUE)

    def card(p, g=0.0):
        a, b = np.abs(p[0] - (x0 + x1) / 2) - (x1 - x0) / 2 + 5, p[1] - top + 5
        return np.maximum(np.hypot(np.maximum(a, 0), np.maximum(b, 0)) - 5 + g, np.abs(p[2] - 26) - 4 + g)
    admit, one, number = pixels('ADMIT')[0], pixels('ONE')[0], pixels('4010')[0]

    def face(x, y, z):
        front = z > 26
        u, v = (x - x0 if front else x1 - x), top - y
        if v < 9:
            return BLUE if v != 8 else WHITE
        if v > 63:
            return BLUE
        if 12 <= v < 22 and ((u - 4) // 2, (v - 12) // 2) in admit and u >= 4:
            return BLUE
        if 25 <= v < 40 and ((u - 7) // 3, (v - 25) // 3) in one and u >= 7:
            return RED
        if 43 <= v < 48 and (u - 30, v - 43) in number:
            return BLACK
        if u >= 31 and v in (51, 54, 57) and (u * 7 + v) % 9 and u < 43:
            return 'light_gray_concrete'
        if v == 23 and u % 3 and 3 < u < 42:
            return 'light_blue_concrete'
        return WHITE
    k.body((30, 0, 20, 79, top, 32), card, face, fill=WHITE)
    # Where the photograph would be: head and shoulders of whoever is going in.
    px = 51.5
    for x in range(42, 62):
        for y in range(1, 21):
            u = x - px
            inside = (abs(u) < 7.6 and y < 7) or (math.hypot(u / 7.6, (y - 6.5) / 4.6) < 1) or math.hypot(u / 4.2, (y - 14.6) / 5) < 1 or (abs(u) < 2.4 and 9 < y < 13)
            if inside:
                k.air(x, y, 21, x, y, 31)
            elif abs(u) < 9.6 and y < 20.6:
                for z in (z0, z1):
                    if not k.empty(x, y, z):
                        k.set(x, y, z, 'light_gray_concrete' if abs(u) > 8.6 or y > 19.6 else 'light_blue_concrete')
    # It is a thick card. Those who check passes live in it, one floor to each thing there is to do.
    k.room((33, 1, 23, 40, 19, 29), floor=PLANK)
    k.room((63, 1, 23, 76, 19, 29), floor=PLANK)
    floors = 21, 29, 37, 45, 53
    for y in floors:
        k.room((33, y, 23, 76, y + 6 if y < 53 else 64, 29), lambda p: card(p, 1.0))
        k.fill(33, y - 1, 23, 76, y - 1, 29, PLANK)
    k.fill(72, 1, 24, 76, 63, 24, WHITE).fill(72, 1, 28, 76, 63, 28, WHITE).fill(72, 1, 24, 72, 63, 28, WHITE)
    winding(k, 74, 26, 1, 53, 'spruce', 'stripped_spruce_wood[axis=y]', turn=4)
    for y in (1,) + floors:
        k.air(72, y, 26, 72, y + 2, 26)
    k.air(60, 1, 25, 63, 3, 26).air(40, 1, 25, 43, 3, 26)
    for y in floors:
        for x in (37, 50, 63):
            k.set(x, y + 6 if y < 53 else 64, 26, HANGING)
    k.set(67, 19, 26, HANGING).set(36, 19, 26, HANGING)
    k.dice('passes')
    # Ground: the hatch where the tea is, and the boots of those who went in.
    k.desk(38, 1, 23, 'south', 4, 'spruce').set(34, 1, 28, 'smoker[facing=north,lit=true]').set(35, 1, 28, 'cauldron').set(33, 1, 28, 'barrel[facing=up]').set(33, 2, 28, LANTERN)
    k.set(66, 1, 23, 'barrel[facing=south]').set(67, 1, 23, 'barrel[facing=south]').set(68, 1, 23, 'barrel[facing=up]').set(68, 2, 23, LANTERN).loot(69, 1, 23, 'south', kind='barrel').bench(70, 1, 29, 'north', 5, 'spruce_stairs')
    # First: they are all checked here, one after the other.
    y = 21
    for x in range(35, 68, 6):
        k.fill(x, y, 24, x + 2, y, 24, 'spruce_slab[type=top]').chair(x + 1, y, 23, 'south', 'spruce_stairs').set(x, y + 1, 24, 'white_carpet').set(x + 2, y + 1, 24, 'candle[candles=2,lit=true]' if x % 4 else 'flower_pot')
    k.note(56, y, 28, 'Stamp', 'Hold the pass up to the light. If it is good, stamp it. If it is not good, stamp it.', 'There have been four thousand and nine good ones.', facing='north')
    # Second: beds. Third: every pass there ever was. Fourth: the table. Fifth: under the ribbon.
    y = 29
    for n, x in enumerate(range(35, 70, 5)):
        k.bed(x, y, 24, 'north', ('light_blue', 'white', 'blue')[n % 3]).set(x + 1, y, 23, 'spruce_slab[type=top]')
        if n % 2:
            k.set(x + 1, y + 1, 23, 'candle[candles=2,lit=true]')
    y = 37
    for x in range(34, 71):
        for j in range(5):
            k.set(x, y + j, 23, PLANK if x % 6 == 4 else 'bookshelf' if k.rng.random() < 0.6 else 'barrel[facing=south]' if k.rng.random() < 0.5 else 'white_wool')
    k.loot(52, y, 29, 'north', kind='barrel').set(51, y, 29, 'barrel[facing=up]').set(51, y + 1, 29, LANTERN).set(44, y, 28, 'spruce_slab[type=top]').set(45, y, 28, 'spruce_slab[type=top]').set(44, y + 1, 28, 'candle[candles=3,lit=true]').chair(45, y, 27, 'south', 'spruce_stairs')
    y = 45
    k.table(40, y, 25, 9, 2, 'spruce', ('flower_pot', 'candle[candles=2,lit=true]', 'white_carpet', LANTERN), chairs='spruce_stairs').stove(54, y, 23, 'south').set(55, y, 23, 'cauldron').set(56, y, 23, 'smoker[facing=south,lit=true]').set(57, y, 23, 'crafting_table').set(60, y, 23, 'barrel[facing=south]').set(61, y, 23, 'barrel[facing=up]')
    y = 53
    k.fill(50, y, 23, 50, 66, 23, WHITE).ladder(50, 24, y, 65, 'south', WHITE).air(50, 66, 24, 50, 70, 24)
    for x in (36, 39, 42, 58, 61):
        k.set(x, y, 29, 'barrel[facing=north]' if x % 2 else 'blue_wool').set(x + 1, y, 29, 'white_wool').set(x, y + 1, 29, 'blue_wool')
    # The clip, the ribbon and the peg it hangs from.
    k.lump((44, 64, 20, 59, 78, 32), lambda p: np.maximum(np.maximum(cube((p[0] - 51.5, p[1] - 71, p[2] - 26), 5.6, 5.4, 3.4, 1.4), -np.maximum(np.abs(p[0] - 51.5) - 3.4, np.abs(p[1] - 71.6) - 2.6)), 65.6 - p[1]), SILVER)
    k.air(50, 66, 24, 50, 70, 24).air(49, 67, 23, 53, 70, 29)
    marks = [(52 - 38 * t, 73.4 - 14 * t + 21 * t * t, 0) for t in (q / 16 for q in range(17))]
    for z in (23.5, 28.5):
        k.lump((10, 60, 18, 58, 86, 34), lambda p, z=z: np.maximum(np.abs(p[1] - np.interp(p[0], [m[0] for m in reversed(marks)], [m[1] for m in reversed(marks)])) - 0.9, np.maximum(np.abs(p[2] - z) - 1.9, np.maximum(p[0] - 53, 13 - p[0]))), lambda x, y, zz, z=z: 'light_blue_concrete' if abs(zz - z) > 1.2 else BLUE)
    wood = {'stripped_dark_oak_wood[axis=y]': 2, 'dark_oak_planks': 5}
    qx, qz = 8, 26
    k.lump((0, 0, 14, 20, 93, 38), lambda p: np.minimum(np.maximum(np.hypot(p[0] - qx, p[2] - qz) - np.interp(p[1], [0, 2, 4, 74, 76, 78, 82, 84], [7, 7, 3.2, 2.4, 3.6, 3.6, 3.6, 2.6]), p[1] - 84),
           np.minimum(np.sqrt((p[0] - qx) ** 2 + (p[1] - 87) ** 2 + (p[2] - qz) ** 2) - 5.4, chain_of(p, bend([(qx, 72, qz), (12, 74, qz), (15.4, 78, qz), (16, 85, qz)], 5, False), 1.5))), wood)
    k.ball(16, 86, qz, 2, wood)
    # Into the knob at the top, over the ribbon.
    k.ladder(45, 26, 67, 74, 'west')
    k.air(9, 81, 25, 14, 83, 27).fill(9, 80, 25, 14, 80, 27, 'dark_oak_planks')
    winding(k, 8, 26, 81, 84, 'dark_oak', 'stripped_dark_oak_wood[axis=y]', turn=0)
    k.room((3, 85, 21, 13, 91, 31), lambda p: np.maximum(np.sqrt((p[0] - qx) ** 2 + (p[1] - 87) ** 2 + (p[2] - qz) ** 2) - 4.2, 84.6 - p[1]), floor='dark_oak_planks', wall='dark_oak_planks', roof='dark_oak_planks')
    winding(k, 8, 26, 81, 84, 'dark_oak', 'stripped_dark_oak_wood[axis=y]', turn=0)
    k.loot(8, 85, 23, 'south').set(6, 85, 24, 'barrel[facing=up]').set(6, 86, 24, LANTERN)
    k.pierce(8, 86, 29, 'south', 1, 2, far=6)
    k.note(10, 85, 28, 'For Safe Keeping', 'It was hung up here so that it would not get lost.', 'Whoever it belongs to is number 4010. We call it out every morning.', facing='west')
    # The bar across the road, and the booth in the size of whoever sits in it.
    bx, bz = 66, 45
    k.fill(bx - 2, 1, bz - 2, bx + 2, 9, bz + 2, 'gray_concrete').fill(bx - 3, 0, bz - 3, bx + 3, 0, bz + 3, PAD).fill(bx - 1, 10, bz - 1, bx + 1, 10, bz + 1, YELLOW).set(bx, 11, bz, 'redstone_lamp[lit=true]')
    for x in range(26, 78):
        k.fill(x, 8, bz + 3, x, 10 if x > 70 else 9, bz + 4, 'light_gray_concrete' if x > 70 else RED if (x // 5) % 2 else WHITE)
    k.fill(bx - 1, 8, bz + 3, bx + 1, 9, bz + 4, 'gray_concrete').fill(28, 1, bz + 3, 28, 7, bz + 4, 'gray_concrete').fill(27, 1, bz + 3, 29, 1, bz + 4, 'gray_concrete')
    x0, z0 = 63, 51
    k.fill(x0, 0, z0, x0 + 7, 0, z0 + 6, PAD).fill(x0, 1, z0, x0 + 7, 4, z0 + 6, WHITE).air(x0 + 1, 1, z0 + 1, x0 + 6, 4, z0 + 5).fill(x0 + 1, 2, z0, x0 + 6, 3, z0, 'glass').fill(x0, 2, z0 + 1, x0, 3, z0 + 4, 'glass').fill(x0 - 1, 5, z0 - 1, x0 + 8, 5, z0 + 7, BLUE)
    k.air(x0 + 7, 1, z0 + 3, x0 + 7, 2, z0 + 3).set(x0 + 1, 1, z0 + 1, 'spruce_slab[type=top]').set(x0 + 2, 1, z0 + 1, 'smoker[facing=south,lit=true]').set(x0 + 3, 1, z0 + 1, 'spruce_slab[type=top]').set(x0 + 3, 2, z0 + 1, 'flower_pot').set(x0 + 1, 2, z0 + 1, 'candle[candles=2,lit=true]').loot(x0 + 1, 1, z0 + 5, 'north').set(x0 + 2, 1, z0 + 5, 'barrel[facing=up]').set(x0 + 4, 4, z0 + 3, HANGING).chair(x0 + 5, 1, z0 + 5, 'north', 'spruce_stairs')
    k.note(60, 1, 50, 'Passes Checked Here', 'Admit one. We have checked four thousand and nine passes since the gates opened. Every one was good. Nobody has come back out.',
           'There is a cup of tea if you wait. Everybody has waited.', facing='south')
    for n in range(5):
        k.fill(43 - n * 4, 1, 40 + n, 43 - n * 4, 2, 40 + n, 'iron_bars').set(43 - n * 4, 3, 40 + n, BLUE)
    return k.finish(ground=MARL)


# the button

def blockhouse(c):
    k = Titan(c.build('launch_blockhouse', (100, 74, 92), 'the thing somebody would have to press. It is red, it is as wide as a square in a town and the guard over it has been lifted. Those who were to press it sit inside at their consoles, under a clock that says one'))
    cx, cz = 50, 50
    _cape(k, cx, 46, 49, 45, 3)
    slope = 0.16
    # The panel, a slab of grey enamel that leans a little toward whoever stands before it.
    deck = lambda z: 11 + (80 - z) * slope  # noqa: E731
    panel = {'light_gray_concrete': 9, 'smooth_stone': 1}

    def slab(p):
        a, b = np.abs(p[0] - cx) - 40 + 6, np.abs(p[2] - 46) - 36 + 6
        flat = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - 6
        return np.maximum(np.maximum(flat, p[1] - deck(p[2])), -p[1])

    def enamel(x, y, z):
        if y < deck(z) - 1.2:
            return 'gray_concrete' if y in (1, 2) else panel
        d = math.hypot(x - cx, z - cz)
        if 26 < d < 30:
            return YELLOW if int((x + z) / 3) % 2 else BLACK
        return panel
    k.body((8, 0, 8, 93, 26, 84), slab, enamel, fill='gray_concrete')
    for x, z in ((15, 15), (85, 15), (15, 77), (85, 77)):
        y = round(deck(z))
        k.disc(x, y + 1, z, 3.4, SILVER)
        for a in range(-3, 4):
            k.set(x + a, y + 1, z + (a * (1 if x < cx else -1)) // 2, 'gray_concrete')
    # The collar and the button in it.
    lean = Pose((cx, deck(cz), cz), pitch=math.degrees(math.atan(slope)))

    def collar(p):
        u, v, w = lean.into(p)
        r = np.hypot(u, w)
        return np.maximum(np.abs(r - 23) - 2.6, np.abs(v - 2) - 4)

    def knob(p, g=0.0):
        u, v, w = lean.into(p)
        r = np.hypot(u, w)
        side = np.maximum(r - 20.5 + g, np.abs(v - 6) - 11 + g)
        cap = egg((u, v - 15, w), 20.5 - g, 7.5 - g, 20.5 - g)
        return np.minimum(side, cap)
    k.body((22, 8, 20, 80, 48, 80), knob, RED, fill='red_terracotta')
    k.lump((20, 6, 20, 80, 30, 80), collar, SILVER)
    # The guard over it stands open. It says what everybody here is doing.
    hinge = Pose((cx, 18, 19), pitch=-24)
    said = pixels('WAIT')[0]

    def hood(p):
        u, v, w = hinge.into(p)
        plate = np.maximum(np.maximum(np.abs(u) - 26, np.abs(v - 20) - 21), np.abs(w) - 0.9)
        sides = np.maximum(np.maximum(np.abs(np.abs(u) - 25) - 1, np.abs(v - 20) - 21), np.maximum(-w, w - 3 - np.clip(41 - v, 0, 41) * 0.2))
        return np.minimum(plate, sides)

    def bars(x, y, z):
        u, v, w = hinge.into((x, y, z))
        i, j = round(u if w > -0.1 else -u) + 22, round(38.6 - v)
        if abs(u) > 23.6 or v < 1.6 or v > 39.4:
            return YELLOW if int((u + v) / 4) % 2 else BLACK
        if 0 <= i < 45 and 0 <= j < 15 and (i // 3, j // 3) in said:
            return BLACK
        return WHITE if 4 < v < 36 and abs(u) < 23 and (abs(u) > 21.4 or v < 5.6 or v > 34.6) else 'white_concrete'
    k.lump((20, 8, 0, 80, 72, 34), hood, bars)
    k.lump((18, 8, 12, 82, 26, 28), lambda p: np.maximum(np.hypot(p[1] - 18.6, p[2] - 19) - 2.4, np.abs(p[0] - cx) - 29), SILVER)
    for x in (cx - 28, cx + 28):
        k.fill(x - 1, 10, 17, x + 1, 19, 21, SILVER)
    # Inside it: the hall under the red dome, with a console at every window.
    y = 15
    k.room((28, 15, 28, 72, 42, 72), lambda p: np.maximum(np.maximum(knob(p, 2.2), 14.6 - p[1]), np.hypot(p[0] - cx, p[2] - cz) - 18), floor='smooth_stone', wall='red_terracotta', roof='red_terracotta')
    for n in range(28):
        a = n / 28 * TAU
        if math.sin(a) < -0.86 or math.sin(a) > 0.93:
            continue
        for r in np.arange(16.6, 24.5, 0.5):
            x, z = round(cx + r * math.cos(a)), round(cz + r * math.sin(a))
            for h in (17, 18):
                if not k.empty(x, h, z):
                    k.set(x, h, z, 'red_stained_glass' if str(k.get(x, h, z)).split(':')[-1] == RED else 'air')
        x, z = round(cx + 15.6 * math.cos(a)), round(cz + 15.6 * math.sin(a))
        k.set(x, y, z, 'polished_deepslate').set(x, y + 1, z, ('observer[facing=up]', 'redstone_lamp[lit=true]', 'flower_pot', 'daylight_detector')[n % 4])
        x, z = round(cx + 13.4 * math.cos(a)), round(cz + 13.4 * math.sin(a))
        k.chair(x, y, z, 'east' if math.cos(a) > 0.7 else 'west' if math.cos(a) < -0.7 else 'south' if math.sin(a) > 0 else 'north', 'dark_oak_stairs')
    # The clock.
    k.fill(cx - 6, 19, 33, cx + 6, 28, 33, BLACK)
    for i, j in pixels('1')[0]:
        k.fill(cx - 2 + i * 2 - 1, 27 - j * 2 + 0, 33, cx - 2 + i * 2, 28 - j * 2, 33, 'ochre_froglight[axis=z]')
    k.fill(cx - 6, 15, 33, cx + 6, 18, 33, 'polished_deepslate')
    # In at the front, under the edge of the panel, and up through the floor.
    k.air(cx - 2, 1, 68, cx + 2, 4, 86).fill(cx - 2, 0, 65, cx + 2, 0, 88, PAD)
    k.fill(cx - 4, 1, 83, cx - 3, 6, 85, YELLOW).fill(cx + 3, 1, 83, cx + 4, 6, 85, YELLOW).fill(cx - 4, 5, 83, cx + 4, 6, 85, YELLOW).fill(cx - 3, 5, 84, cx + 3, 6, 84, BLACK)
    k.air(cx - 1, 1, 65, cx + 1, 4, 68)
    winding(k, cx, 66, 1, 14, 'smooth_stone', SHELL, turn=2)
    k.set(cx - 2, 4, 72, HANGING).set(cx + 2, 4, 78, HANGING)
    # Under the floor: the spring it stands on, and the two pieces of copper that are not to touch.
    k.room((36, 1, 36, 64, 12, 62), lambda p: np.hypot(p[0] - cx, p[2] - cz) - 12.4, floor='polished_deepslate', wall='polished_deepslate', roof='smooth_stone')
    k.disc(cx, 0, cz, 5.4, 'waxed_copper_block').disc(cx, 1, cz, 5, 'waxed_copper_block')
    for h in range(4, 6):
        k.disc(cx, h, cz, 5, 'waxed_copper_block')
    k.fill(cx - 1, 6, cz - 1, cx + 1, 13, cz + 1, 'waxed_cut_copper')
    helix(k, cx, cz, 7.4, 10, 1, 15, 'smooth_stone_slab', turn=0.62, per=7, under='light_gray_concrete')
    k.loot(cx, 2, cz, 'south').set(cx + 3, 1, cz + 7, 'air').note(cx, 1, cz + 7, 'Mind the Gap', 'There is one chest between the contacts. It is what keeps them apart.', 'If you take something out, please put the chest back.', facing='south')
    # A pole in the middle, for whoever sits on top.
    k.fill(cx, 15, cz - 1, cx, 37, cz - 1, 'stripped_spruce_wood[axis=y]').ladder(cx, cz, 15, 37, 'south', 'stripped_spruce_wood[axis=y]')
    roof = max(q for q in range(28, 48) if not k.empty(cx, q, cz + 3))
    k.air(cx, 38, cz, cx, 42, cz).fill(cx, 37, cz - 1, cx, roof, cz - 1, RED)
    over = lambda x, z: max(q for q in range(28, 48) if not k.empty(x, q, z)) + 1  # noqa: E731
    k.chair(cx, over(cx, cz - 4), cz - 4, 'south', 'spruce_stairs').loot(cx + 3, over(cx + 3, cz - 4), cz - 4, 'south').set(cx - 2, over(cx - 2, cz - 4), cz - 4, 'barrel[facing=up]').set(cx - 2, over(cx - 2, cz - 4), cz - 4, LANTERN)
    h = over(cx - 4, cz - 5)
    k.fill(cx - 4, h, cz - 5, cx - 4, h + 6, cz - 5, 'spruce_fence')
    for a in range(-3, 4):
        for b in range(-3, 4):
            if math.hypot(a, b) < 3.6:
                k.set(cx - 4 + a, h + 7 - (math.hypot(a, b) > 2.4), cz - 5 + b, WHITE if (a + b) % 2 else 'light_blue_wool')
    k.note(cx + 2, over(cx + 2, cz + 4), cz + 4, 'The Volunteer', 'Somebody has to sit on it, so that nobody leans on it.', 'It is my turn until the next one comes. I have a very good view and a cup of coffee.', facing='south')
    # Round by the side one gets onto the panel.
    k.trail([(95, 1, 84), (95, 14, 60), (91, 14, 60)], 3, 'smooth_stone_slab', 'smooth_stone', under=('gray_concrete', 13))
    # What there is in the hall besides.
    y = 15
    k.fill(cx - 4, y, cz + 7, cx + 4, y, cz + 11, PLANK).desk(cx + 2, y + 1, cz + 7, 'north', 5, 'dark_oak').chair(cx, y + 1, cz + 9, 'north', 'dark_oak_stairs').set(cx - 4, y + 1, cz + 10, 'barrel[facing=up]').set(cx - 4, y + 2, cz + 10, LANTERN)
    k.loot(cx + 4, y + 1, cz + 10, 'west', kind='barrel')
    k.note(cx + 4, y + 1, cz + 8, 'The Director\'s Log', 'T minus ten. All stations report. All stations are reporting. Somebody has put a coffee on every console and it is hot.',
           'T minus one. We were to hold here for four minutes for the vent. We have held for a very long time. Nobody has called a scrub.',
           'The clock is on the wall. It reads one. Please do not touch the clock.', facing='north')
    return k.finish(ground=MARL)


# the tanks

def tank_farm(c):
    k = Titan(c.build('launch_tank_farm', (109, 94, 58), 'two great round tanks with frost on them and a band across the top. It took the first people a while to see that they are a pair of ear defenders. What they are full of is quiet, and both of them read full'))
    cz, cy = 28, 24
    _cape(k, 54, 29, 53, 28, 3.4)
    shell = {'light_blue_concrete': 1}
    pad = {'black_wool': 5, 'black_concrete': 1}

    def frosty(x, y, z, what):
        n = noise(x, y, z, 3.2)
        up = (y - cy) / 21
        if n + up * 1.5 > 1.05:
            return 'snow_block' if n > 0 else 'white_concrete'
        if n + up * 1.5 > 0.72:
            return 'packed_ice'
        return what
    for s, mid in ((1, 27), (-1, 82)):
        for x in (mid - 5, mid + 5):
            for z in (cz - 11, cz + 11):
                k.fill(x - 1, 0, z - 1, x + 1, 9, z + 1, 'light_gray_concrete').fill(x - 2, 0, z - 2, x + 2, 1, z + 2, PAD)

        # u runs outward from the ear.
        def cup(p, s=s, mid=mid, g=0.0):
            u = (mid - p[0]) * s
            r = np.hypot(p[1] - cy, p[2] - cz)
            wide = np.interp(u, [-6, -5, 0, 4, 8, 11, 13, 14], [18.5, 20.5, 21, 20, 17, 12.5, 7, 0]) - g
            return np.maximum(r - wide, np.maximum(-6 - u + g, u - 14 + g))
        k.body((mid - 16, 1, 5, mid + 16, 48, 52), cup, lambda x, y, z, s=s, mid=mid: frosty(x, y, z, BLUE if abs((mid - x) * s - 1) < 1.6 else 'light_blue_concrete'), fill='white_wool')
        # The soft ring.
        k.lump((mid - 18, 1, 5, mid + 18, 48, 52), lambda p, s=s, mid=mid: np.sqrt(((np.hypot(p[1] - cy, p[2] - cz) - 15.6) / 1.15) ** 2 + (((mid - p[0]) * s + 7.2) / 0.9) ** 2) - 4.2, pad)
    # Band, slides and the pad on top.
    top, rx, ry = 44, 31, 41

    def arch(p, g):
        a, b = np.abs(p[0] - 54.5) / (rx - g), np.maximum(p[1] - top, 0) / (ry - g)
        return ((a ** 2.6 + b ** 2.6) ** (1 / 2.6) - 1) * 34
    k.lump((18, top - 4, 18, 92, 92, 38), lambda p: np.maximum(np.maximum(arch(p, 0), -arch(p, 2.4)), np.maximum(np.abs(p[2] - cz) - 4.6, top - 3 - p[1])), lambda x, y, z: SILVER if y < 70 and abs(z - cz) > 2 else None if y < 70 else 'gray_concrete')
    k.lump((18, 60, 16, 92, 92, 40), lambda p: np.maximum(np.maximum(arch(p, -1.4), -arch(p, 3.6)), np.maximum(np.abs(p[2] - cz) - 5.6, np.abs(p[0] - 54.5) - 23)), lambda x, y, z: 'gray_concrete' if abs(x - 54.5) % 6 < 1 else pad)
    for x in (24, 85):
        k.fill(x - 2, 43, cz - 5, x + 1, 47, cz + 5, SILVER)
    # What it is for is written between them.
    quiet = pixels('QUIET')[0]
    k.fill(32, 51, cz - 1, 77, 66, cz, BLUE).fill(33, 52, cz - 1, 76, 65, cz, WHITE)
    for i, j in quiet:
        for z, x in ((cz, 36 + i * 2), (cz - 1, 72 - i * 2)):
            k.fill(x, 63 - j * 2, z, x + 1, 64 - j * 2, z, BLUE)
    for x in (37, 72):
        y = 67
        while k.empty(x, y, cz) and y < 90:
            k.set(x, y, cz, CHAIN)
            y += 1
    # The gangway between the two openings, and the pumps under it.
    grate = {'smooth_stone': 3, 'polished_andesite': 1}
    for mid, s in ((27, 1), (82, -1)):
        k.hole((mid - 16, 11, 14, mid + 16, 36, 42), lambda p, s=s, mid=mid: np.maximum(np.maximum(np.hypot(p[1] - cy, p[2] - cz) - 10.4, np.abs((mid - p[0]) * s + 7) - 6.5), 11.6 - p[1]))
        k.room((mid - 14, 12, 8, mid + 14, 44, 48), lambda p, s=s, mid=mid: (lambda u, r: np.maximum(np.maximum(r - (np.interp(u + 2, [-6, -5, 0, 4, 8, 11, 13, 14], [18.5, 20.5, 21, 20, 17, 12.5, 7, 0]) - 2.2), np.maximum(-4.4 - u, u - 11)), 11.6 - p[1]))((mid - p[0]) * s, np.hypot(p[1] - cy, p[2] - cz)),
               floor='white_wool', wall='white_wool', roof='white_wool')
        for x in range(mid - 12, mid + 13):
            for z in range(cz - 18, cz + 19):
                if k.empty(x, 12, z) and not k.empty(x, 11, z) and -5 < (mid - x) * s < 12:
                    k.set(x, 11, z, PLANK if s > 0 else 'white_concrete')
        k.fill(min(mid + s * 4, mid + s * 12), 11, cz - 2, max(mid + s * 4, mid + s * 12), 11, cz + 2, grate).air(min(mid + s * 3, mid + s * 13), 12, cz - 1, max(mid + s * 3, mid + s * 13), 15, cz + 1)
    k.fill(37, 11, cz - 2, 72, 11, cz + 2, grate)
    for x in range(38, 72):
        for z in (cz - 2, cz + 2):
            if not (z > cz and 52 <= x <= 57):
                k.set(x, 12, z, 'iron_bars')
    k.trail([(54.5, 1, 54), (54.5, 12, 33), (54.5, 12, 30)], 5, 'smooth_stone_slab', 'smooth_stone')
    for x in (45, 64):
        k.fill(x, 0, cz - 1, x, 10, cz + 1, 'light_gray_concrete')
    k.fill(48, 0, cz - 5, 61, 0, cz + 4, PAD)
    for x in (49, 55):
        k.lump((x - 1, 1, cz - 6, x + 6, 8, cz + 4), lambda p, x=x: np.maximum(np.hypot(p[0] - x - 2, p[1] - 3.4) - 2.4, np.abs(p[2] - cz + 1) - 3.4), lambda i, j, m: 'light_blue_concrete' if m % 3 else SILVER)
    for a, b in (((47, 3, cz), (33, 3, cz)), ((62, 3, cz), (76, 3, cz))):
        k.lump((26, 0, cz - 4, 84, 8, cz + 4), lambda p, a=a, b=b: np.minimum(bar(p, a, b, 1.5), bar(p, b, (b[0], 9, b[2]), 1.5)), lambda x, y, z: 'packed_ice' if noise(x, y, z, 2) > 0.1 else 'light_gray_concrete', soft=True)
    # One is where people sleep, because there is nowhere else on the cape one can.
    y = 12
    winding(k, 24, 36, y, 42, 'spruce', 'stripped_spruce_wood[axis=y]', turn=6)
    for n, (x, z, tone) in enumerate(((19, 22, 'white'), (22, 19, 'light_blue'), (26, 18, 'blue'), (29, 19, 'white'))):
        k.bed(x, y, z, 'north', tone).set(x + 1, y, z, 'spruce_slab[type=top]')
        if n % 2 == 0:
            k.set(x + 1, y + 1, z, 'candle[candles=2,lit=true]')
    k.rug(22, cz - 3, 28, cz + 2, y, 'light_blue', 'white').loot(19, y, cz, 'east', kind='barrel').set(19, y, cz + 1, 'barrel[facing=up]').set(19, y + 1, cz + 1, LANTERN).set(29, y, 36, 'smoker[facing=north,lit=true]').set(30, y, 36, 'cauldron').set(28, y, 36, 'crafting_table')
    k.note(29, y, 24, 'One Hour', 'The count can be heard from everywhere on the cape. It cannot be heard in here.', 'People come in for an hour. We have stopped waking them.', facing='south')
    # The other is full. There is one chair, for whoever wants to look at it.
    k.chair(82, y, cz, 'east', 'birch_stairs').loot(90, y, cz, 'west').set(90, y, cz + 1, LANTERN)
    k.note(70, y, cz - 1, 'Tank Two', 'Tank two reads full. It read full when we arrived and it read full on the second day and it reads full now. Nobody has seen it filled.',
           'The frost on the pipes is thick enough to write in. Somebody has. It says wait.', facing='west')
    # Up by the spring wire to the band.
    k.fill(33, 44, cz, 33, 79, cz, 'light_gray_concrete').ladder(34, cz, 45, 80, 'east', 'light_gray_concrete').air(34, 81, cz, 34, 84, cz)
    over = lambda x, z: max(q for q in range(70, 93) if not k.empty(x, q, z)) + 1  # noqa: E731
    k.loot(56, over(56, cz), cz, 'west', kind='barrel').set(56, over(56, cz + 1), cz + 1, 'barrel[facing=up]').set(56, over(56, cz + 1), cz + 1, LANTERN).chair(53, over(53, cz), cz, 'south', 'spruce_stairs')
    for mid, n in ((27, '1'), (82, '2')):
        k.lump((mid - 8, cy - 8, cz + 14, mid + 8, cy + 8, cz + 26), lambda p, mid=mid: np.maximum(np.hypot(p[0] - mid, p[1] - cy) - 5, np.abs(p[2] - cz - 20.4) - 2), lambda x, y, z, mid=mid, n=n: BLACK if (x - mid + 1, cy + 2 - y) in pixels(n)[0] else WHITE if math.hypot(x - mid, y - cy) < 4.3 else BLUE)
    return k.finish(ground=MARL)


# the clock

def firing_room(c):
    k = Titan(c.build('launch_firing_room', (109, 84, 109), 'the clock that counted for everybody, and the white floor in front of it. The last number has come down off the board and left a hole in its own shape. It would like everybody to stand further back'))
    cx, cz = 54, 66
    _cape(k, 54, 56, 53.5, 52, 4)
    grey = {'light_gray_concrete': 6, 'smooth_stone': 1}
    # The floor is the last frame of the count, with its cross and its rings and the one hand that has nearly come round.
    for x in range(109):
        for z in range(109):
            u, v = x - cx, z - cz
            d = math.hypot(u, v)
            if d > 40.5:
                continue
            a = (math.atan2(u, -v) / TAU) % 1.0
            what = WHITE
            if d > 38.6:
                what = BLACK
            elif abs(d - 34) < 0.8 or abs(d - 30.6) < 0.8:
                what = 'gray_concrete'
            elif (abs(u) < 1 or abs(v) < 1) and d > 12:
                what = 'gray_concrete'
            elif a > 0.93 and d < 38:
                what = 'light_gray_concrete'
            k.set(x, 0, z, what)
    for (i, j) in pixels('1')[0]:
        for a in range(4):
            for b in range(4):
                k.set(cx - 6 + i * 4 + a, 0, cz - 10 + j * 4 + b, BLACK)
    # Six vents where the vapour comes out.
    for n in range(6):
        a = (n + 0.5) / 6 * TAU
        x, z = round(cx + 26 * math.cos(a)), round(cz + 26 * math.sin(a))
        k.disc(x, 0, z, 2.6, 'gray_concrete').disc(x, 0, z, 1.6, 'polished_deepslate').set(x, 0, z, 'packed_ice')
    # The board. It says T minus, and then there is a hole where the one was.
    k.fill(8, 0, 1, 100, 3, 23, 'gray_concrete').fill(9, 4, 2, 99, 4, 22, SILVER)
    board = 54, 34, 12

    def case(p):
        return cube((p[0] - board[0], p[1] - board[1], p[2] - board[2]), 43, 30.5, 8.4, 2.4)
    minus = pixels('T MINUS')[0]
    one = pixels('1')[0]

    def face(x, y, z):
        if 4 < z < 20:
            return 'light_gray_concrete' if y % 9 else 'gray_concrete'
        u = x - 14 if z >= 20 else 94 - x
        i, j = (u - 13) // 2, (60 - y) // 2
        if u >= 13 and 51 <= y <= 60 and (i, j) in minus:
            return WHITE
        if u < 0 or u > 80 or y < 7 or y > 61:
            return 'light_gray_concrete'
        if y in (26, 27) or y == 48:
            return 'gray_concrete'
        return BLACK
    k.body((6, 2, 1, 102, 68, 23), case, [face, 'gray_concrete'], fill='gray_concrete')
    for i, j in one:
        k.air(42 + i * 8, 45 - j * 8 - 8, 2, 49 + i * 8, 44 - j * 8, 22)
        for q in range(8):
            for z in range(3, 22):
                for x, y in ((42 + i * 8 + q, 45 - j * 8 - 9), (42 + i * 8 + q, 45 - j * 8), (42 + i * 8 - 1, 37 - j * 8 + q), (50 + i * 8, 37 - j * 8 + q)):
                    if not k.empty(x, y, z):
                        k.set(x, y, z, 'white_concrete' if y >= 5 else SILVER)
    for n in range(8):
        for x in range(41, 67):
            y = 1 + n // 2
            k.set(x, y, 31 - n, 'smooth_stone' if n % 2 else 'smooth_stone_slab[type=bottom]').fill(x, 0, 31 - n, x, y - 1, 31 - n, 'gray_concrete')
    # Nine seconds are over. Each has its room, and one goes through them in the order they went.
    wall, clean = 'white_terracotta', 'smooth_stone'
    levels = 5, 15, 25, 35
    for y in levels:
        for a, b in ((14, 38), (70, 94)):
            k.air(a, y, 6, b, y + 8, 18).fill(a, y - 1, 6, b, y - 1, 18, PLANK).fill(a, y, 5, b, y + 8, 5, wall).fill(a, y, 19, b, y + 8, 19, wall)
    k.air(14, 47, 6, 94, 61, 18).fill(14, 46, 6, 94, 46, 18, PLANK)
    steps = 'spruce_stairs'
    k.flight(35, 5, 7, 'west', 10, 2, steps, under=PLANK).flight(17, 15, 17, 'east', 10, 2, steps, under=PLANK).flight(35, 25, 7, 'west', 10, 2, steps, under=PLANK).flight(17, 35, 17, 'east', 12, 2, steps, under=PLANK)
    k.flight(72, 35, 17, 'east', 12, 2, steps, under=PLANK).flight(92, 25, 7, 'west', 10, 2, steps, under=PLANK).flight(72, 15, 17, 'east', 10, 2, steps, under=PLANK).flight(92, 5, 7, 'west', 10, 2, steps, under=PLANK)
    k.air(38, 5, 11, 42, 7, 13).fill(38, 4, 11, 42, 4, 13, PLANK).air(66, 5, 9, 70, 8, 15).fill(67, 5, 9, 67, 8, 15, 'iron_bars')
    for text, x, y, back in (('10', 26, 5, 0), ('9', 26, 15, 1), ('8', 26, 25, 0), ('7', 26, 35, 1), ('5', 82, 35, 1), ('4', 82, 25, 0), ('3', 82, 15, 1), ('2', 82, 5, 0)):
        k.print_(text, x, y + 2, 5 if back else 19, 'south' if back else 'north', BLACK)
        k.set(x - 5, y + 8, 12, HANGING).set(x + 5, y + 8, 12, HANGING)
    for x in (20, 88):
        k.print_('6', x, 50, 19, 'north', WHITE).print_('6', x, 50, 5, 'south', WHITE)
    for x in range(22, 92, 11):
        k.set(x, 61, 12, HANGING)
    # Ten: everybody reported. Nine: they lay down again. Eight: the coffee came. Seven: nothing happened in it and somebody watched it go by.
    y = 5
    for z in (10, 13, 16):
        k.fill(16, y, z, 17, y, z, 'spruce_slab[type=top]').set(16, y + 1, z, 'flower_pot').chair(18, y, z, 'west', 'dark_oak_stairs').set(15, y, z, 'redstone_lamp[lit=true]')
    k.stand(30, y, 16, 160, 'launch_flight').loot(36, y, 17, 'west', kind='barrel').set(36, y, 16, 'barrel[facing=up]').set(36, y + 1, 16, LANTERN)
    y = 15
    for n, x in enumerate((30, 33, 36)):
        k.bed(x, y, 7, 'north', ('white', 'light_blue', 'blue')[n]).set(x + 1, y, 6, 'spruce_slab[type=top]')
    k.set(31, y + 1, 6, 'candle[candles=2,lit=true]').rug(29, 10, 35, 14, y, 'light_blue', 'white')
    y = 25
    k.table(18, y, 11, 7, 2, 'spruce', ('flower_pot', 'candle[candles=2,lit=true]', LANTERN, 'white_carpet'), chairs='spruce_stairs').stove(16, y, 17, 'north').set(17, y, 17, 'cauldron').set(18, y, 17, 'smoker[facing=north,lit=true]').set(20, y, 17, 'barrel[facing=up]')
    y = 35
    k.chair(27, y, 12, 'north', 'birch_stairs').set(28, y, 12, 'birch_slab[type=top]').set(28, y + 1, 12, 'candle[candles=1,lit=true]')
    # Six is the long one, with the works in it. Five was wasted on tidying. Four was long enough to plant something. Three went on carrying.
    k.lump((40, 47, 5, 70, 62, 19), lambda p: np.minimum(np.maximum(np.hypot(p[0] - 50, p[1] - 53) - 5.4 - 0.8 * np.sign(np.sin(np.arctan2(p[1] - 53, p[0] - 50) * 12)), np.abs(p[2] - 8) - 1), np.maximum(np.hypot(p[0] - 60, p[1] - 55) - 4 - 0.8 * np.sign(np.sin(np.arctan2(p[1] - 55, p[0] - 60) * 9)), np.abs(p[2] - 8) - 1)), {'yellow_concrete': 4, 'yellow_terracotta': 1})
    k.fill(50, 53, 6, 50, 53, 12, SILVER).fill(60, 55, 6, 60, 55, 12, SILVER).loot(66, 47, 7, 'south', kind='barrel').set(67, 47, 7, 'barrel[facing=up]').set(67, 48, 7, LANTERN)
    k.note(44, 47, 14, 'The Works', 'It goes from ten to two without any trouble. We have oiled the one.', 'The one went by itself. It is standing in front.', facing='north')
    y = 35
    k.dice('tidy')
    for x in range(86, 94):
        for j in range(4):
            k.set(x, y + j, 6, PLANK if x % 4 == 1 else k.rng.choice(('white_wool', 'black_wool', 'white_wool', 'barrel[facing=south]')))
    y = 25
    k.fill(72, y - 1, 9, 80, y - 1, 13, 'grass_block')
    for x in range(72, 81):
        for z in range(9, 14):
            if (x + z) % 2 == 0:
                k.set(x, y, z, ('poppy', 'dandelion', 'cornflower', 'oxeye_daisy')[(x * 3 + z) % 4])
    k.set(82, y, 12, 'cauldron').set(83, y, 12, 'composter')
    y = 15
    for x, z, h in ((86, 8, 3), (88, 8, 2), (86, 10, 2), (88, 10, 1), (90, 9, 3), (91, 12, 2)):
        for j in range(h):
            k.set(x, y + j, z, ('barrel[facing=up]', 'spruce_planks', 'barrel[facing=south]')[(x + j) % 3])
    # Two is as near as one can get.
    y = 5
    k.loot(74, y, 12, 'west').set(74, y, 13, 'barrel[facing=up]').set(74, y + 1, 13, LANTERN).set(74, y, 11, 'barrel[facing=up]').chair(77, y, 12, 'west', 'spruce_stairs')
    k.note(78, y, 15, 'Two', 'This is as near to it as anybody gets. One can see right through to where it was.', 'It took everybody one second to get from here to there, and then it took this long.', facing='north')
    # Lights at the edge of the floor, and what to know before one steps on it.
    for x, z in ((12, 38), (96, 38), (14, 98), (94, 98)):
        k.fill(x - 2, 0, z - 2, x + 2, 1, z + 2, PAD)
        for a in (-1, 1):
            for b in (-1, 1):
                k.fill(x + a, 2, z + b, x + a, 27, z + b, RED)
        for y in range(5, 27, 5):
            k.fill(x - 1, y, z - 1, x + 1, y, z + 1, RED).set(x, y, z, 'air')
        s = 1 if z < cz else -1
        k.fill(x - 3, 28, z - 1, x + 3, 32, z + 1, 'light_gray_concrete')
        for q in (-2, 0, 2):
            k.set(x + q, 29, z + s * 1, 'sea_lantern').set(x + q, 31, z + s * 1, 'sea_lantern')
    k.note(64, 1, 98, 'Minus One', 'It is the clock from the stand, come down off its post to see to the count. It is not angry. It would like you to stand further back.',
           'It counts down and at one the vapour rolls and the arms swing. After that it holds for a moment. That is the time to hit it.', facing='south')
    k.lair((cx, 1, cz), (54, 5, 12))
    return k.finish(ground=MARL)


# the other rocket

def other_rocket(c):
    k = Titan(c.build('launch_other_rocket', (78, 118, 60), 'the rocket somebody brought from home, in the bottle they brought it in. It was lit when the count said one. There is as much fuse left as there was then'))
    bx, bz, stay = 28, 29, []
    _cape(k, 38, 30, 37.5, 28.5, 2.6)
    # The bottle, with a little of the milk still in it.
    rows = [(0, 13), (2, 14.4), (24, 14.4), (30, 12.5), (35, 8.4), (39, 6.8), (43, 6.8), (43.6, 8), (46.4, 8)]
    hs, rs = [q[0] for q in rows], [q[1] for q in rows]
    wide = lambda y: np.interp(y, hs, rs)  # noqa: E731
    glass = 'light_blue_stained_glass'
    k.lump((10, 0, 10, 46, 47, 48), lambda p: np.maximum(np.hypot(p[0] - bx, p[2] - bz) - wide(p[1]), -np.maximum(np.hypot(p[0] - bx, p[2] - bz) - wide(p[1]) + 1.45, 2.5 - p[1])), glass)
    k.disc(bx, 0, bz, 13, 'white_concrete').disc(bx, 1, bz, 12.6, 'white_concrete').disc(bx, 2, bz, 12.4, 'white_concrete')
    # The stick, the tube, the cone and the fuse.
    lean = 7
    axis = Pose((bx - 1.5, 2, bz), roll=lean)

    def tube(p):
        u, v, w = axis.into(p)
        return np.maximum(np.hypot(u - 2, w) - 8.6, np.abs(v - 71) - 17)

    def cone(p):
        u, v, w = axis.into(p)
        r = np.hypot(u - 2, w)
        return np.maximum(r - 11.4 * np.clip((112 - v) / 24, 0, 1), np.maximum(88 - v, v - 112))

    def paper(x, y, z):
        u, v, w = axis.into((x, y, z))
        if v < 57 or v > 84.6:
            return YELLOW
        a = math.atan2(w, u - 2)
        star = '...#...', '...#...', '#######', '.#####.', '..###..', '.##.##.', '.#...#.'
        i, j = round(abs((TAU / 4 - abs(a)) * 8.6)), int((83.6 - v) % 8.8)
        if i < 5:
            return WHITE if i < 4 and j < 7 and star[j][3 + i] == '#' else RED
        return BLUE if int((v + a * 8.6 * 0.9) / 4.5) % 2 else RED
    k.body((14, 50, 10, 62, 104, 48), tube, paper, fill='white_terracotta')
    k.body((14, 80, 10, 66, 117, 48), cone, lambda x, y, z: 'light_blue_concrete' if int(axis.into((x, y, z))[1]) % 6 < 3 else WHITE, fill='white_terracotta')
    a, b = axis.out(-8.6, 1, 0), axis.out(-8.6, 74, 0)
    k.lump((10, 2, 22, 40, 82, 36), lambda p: bar(p, a, b, 1.9), {'stripped_birch_wood[axis=y]': 4, 'birch_planks': 1})
    # The fuse, and the one spark that has been on its way along it ever since.
    f = axis.out(5, 54, 1)
    line = bend([f, (f[0] + 3, f[1] - 6, f[2] + 2), (f[0] + 11, f[1] - 9, f[2] + 5), (f[0] + 17, f[1] - 4, f[2] + 6), (f[0] + 22, f[1] - 6, f[2] + 7)], 6, False)
    k.lump((28, 38, 24, 72, 62, 50), lambda p: chain_of(p, line, 0.95), {'gray_wool': 3, 'light_gray_wool': 1}, soft=True)
    e = [round(v) for v in line[-1]]
    k.ball(e[0] + 1, e[1], e[2], 1.6, 'shroomlight')
    k.dice('sparks')
    for q in range(26):
        t, h, r = k.rng.random() * TAU, k.rng.uniform(-1, 1), k.rng.uniform(2.6, 6)
        x, y, z = round(e[0] + 1 + math.cos(t) * r * 0.9), round(e[1] + h * r), round(e[2] + math.sin(t) * r * 0.8)
        if k.empty(x, y, z):
            k.set(x, y, z, k.rng.choice(('ochre_froglight[axis=y]', 'shroomlight', 'yellow_concrete', 'orange_concrete')))
            stay.append((x, y, z))
    # String round the bottle, so that it does not slip. It is as good as a stair.
    around(k, lambda y: (bx, bz), lambda y: float(wide(y)) + 2.4, 1, 46, 0.22, lambda y: 0.34 / (float(wide(y)) + 1), 2.2, 'birch_slab')
    # In at the neck: down to the milk or up into the tube.
    lx = 31
    for x in range(bx - 7, bx + 8):
        for z in range(bz - 7, bz + 8):
            if math.hypot(x - bx, z - bz) < 6.9 and k.empty(x, 46, z):
                k.set(x, 46, z, 'birch_planks')
    k.fill(lx, 3, bz - 3, lx, 57, bz - 3, 'stripped_birch_wood[axis=y]').ladder(lx, bz - 2, 3, 57, 'south', 'stripped_birch_wood[axis=y]')
    k.loot(bx - 9, 3, bz, 'east', kind='barrel').set(bx - 9, 3, bz + 1, 'barrel[facing=up]').set(bx - 9, 4, bz + 1, LANTERN).bed(bx + 2, 3, bz + 8, 'south', 'white').bed(bx + 5, 3, bz + 7, 'south', 'light_blue').set(bx + 3, 3, bz + 9, 'birch_slab[type=top]').set(bx + 3, 4, bz + 9, 'candle[candles=2,lit=true]')
    k.set(bx + 9, 3, bz - 1, 'smoker[facing=west,lit=true]').set(bx + 9, 3, bz, 'cauldron').rug(bx - 3, bz + 2, bx + 1, bz + 5, 3, 'light_blue', 'white')
    k.note(bx - 4, 3, bz + 6, 'The Bottle', 'It was full when we came down. We have been drinking it.', 'It is very light in here and there is no wind. One only has to think of something else.', facing='north')
    # Four rooms in the tube. The powder is in barrels and the stars are packed by colour.
    px, pz = 36, 25
    for n, y in enumerate((58, 68, 78, 88)):
        k.room((20, y, 12, 62, y + 8 if n < 3 else 104, 46), (lambda p: (lambda q: np.maximum(np.hypot(q[0] - 2, q[2]) - 6.9, 0 * q[1]))(axis.into(p))) if n < 3 else (lambda p: (lambda q: np.hypot(q[0] - 2, q[2]) - np.minimum(6.9, 11.4 * np.clip((110 - q[1]) / 24, 0, 1) - 1.9))(axis.into(p))), floor=PLANK)
    k.fill(px, 58, pz, px, 90, pz, 'stripped_spruce_wood[axis=y]').ladder(px, pz + 1, 58, 87, 'south', 'stripped_spruce_wood[axis=y]').air(px, 88, pz + 1, px, 91, pz + 1)
    k.air(lx, 58, bz - 2, lx, 60, bz - 2).ladder(lx, bz - 2, 47, 57, 'south', 'stripped_birch_wood[axis=y]')
    y = 58
    for x, z in ((39, 32), (40, 31), (38, 33), (40, 30)):
        k.set(x, y, z, 'barrel[facing=up]')
    k.set(39, y + 1, 32, 'barrel[facing=east]').set(40, y + 1, 31, LANTERN).loot(34, y, 34, 'north', kind='barrel')
    k.note(37, y, 32, 'Powder', 'No flames beyond this point.\n\nThe one outside does not count. It is not going anywhere.', facing='north')
    y = 68
    k.bed(40, y, 31, 'south', 'red').bed(38, y, 32, 'south', 'white').set(39, y, 33, 'spruce_slab[type=top]').set(39, y + 1, 33, LANTERN).set(33, y, 31, 'spruce_slab[type=top]').set(33, y + 1, 31, 'flower_pot').chair(34, y, 31, 'west', 'spruce_stairs').set(33, y, 28, 'crafting_table').set(33, y, 29, 'barrel[facing=east]')
    k.note(36, y, 32, 'Riding Along', 'They told us there was no room in the big one. There is plenty in here.', 'We have packed for three days. We take turns at the window. There is no window.', facing='north')
    y = 78
    k.dice('stars')
    for a in range(16):
        t = a / 16 * TAU
        x, z = round(38 + 5.6 * math.cos(t)), round(29 + 5.6 * math.sin(t))
        for j in range(3):
            if k.empty(x, y + j, z) and math.hypot(x - px, z - pz - 1) > 2:
                k.set(x, y + j, z, (('red_wool', 'red_concrete', 'shroomlight'), ('yellow_wool', 'yellow_concrete', 'ochre_froglight[axis=y]'), ('white_wool', 'white_concrete', 'pearlescent_froglight[axis=y]'), ('light_blue_wool', 'blue_wool', 'verdant_froglight[axis=y]'))[a // 4][(a + j) % 3])
    y = 88
    k.loot(41, y, 33, 'north').set(42, y, 33, 'barrel[facing=up]').set(42, y + 1, 33, LANTERN).chair(39, y, 33, 'north', 'spruce_stairs')
    k.note(37, y, 32, 'Stars', 'Red to the left, blue to the right, and the white ones last.', 'We asked who it is all for. For whoever is still looking up.', facing='north')
    # The box the match came out of.
    x0, z0 = 47, 38
    k.fill(x0, 0, z0, x0 + 21, 0, z0 + 14, PLANK).fill(x0, 1, z0, x0 + 21, 11, z0 + 14, 'light_blue_concrete').air(x0, 1, z0 + 1, x0 + 21, 10, z0 + 13)
    k.fill(x0, 1, z0 + 1, x0, 10, z0 + 13, 'white_terracotta').fill(x0, 1, z0, x0 + 21, 11, z0, 'brown_concrete')
    k.fill(x0 + 3, 2, z0 + 14, x0 + 19, 10, z0 + 14, YELLOW)
    for i, j in pixels('SAFE')[0]:
        k.set(x0 + 4 + i, 8 - j, z0 + 14, RED)
    k.fill(x0 + 13, 1, z0 + 1, x0 + 29, 6, z0 + 13, 'white_terracotta').air(x0 + 13, 1, z0 + 2, x0 + 28, 6, z0 + 12).fill(x0 + 13, 0, z0 + 1, x0 + 29, 0, z0 + 13, 'birch_planks')
    k.air(x0 + 29, 1, z0 + 6, x0 + 29, 3, z0 + 7)
    for n, (z, y) in enumerate(((z0 + 3, 1), (z0 + 5, 1), (z0 + 4, 2))):
        k.fill(x0 + 4, y, z, x0 + 22 - n, y, z, 'birch_planks').fill(x0 + 2, y, z, x0 + 4, y, z, RED if n != 1 else 'red_wool')
    k.loot(x0 + 3, 1, z0 + 11, 'east', kind='barrel').set(x0 + 3, 1, z0 + 12, 'barrel[facing=up]').set(x0 + 3, 2, z0 + 12, LANTERN).bed(x0 + 8, 1, z0 + 11, 'west', 'red').bed(x0 + 8, 1, z0 + 9, 'west', 'white')
    k.lump((38, 0, 46, 74, 5, 60), lambda p: np.minimum(bar(p, (45, 1.6, 57), (70, 1.6, 55), 1.1), np.sqrt((p[0] - 43.6) ** 2 + (p[1] - 1.8) ** 2 + (p[2] - 57.1) ** 2) - 1.9), lambda x, y, z: BLACK if x < 48 else 'birch_planks')
    k.note(20, 1, 47, 'The Other One', 'Somebody brought their own. It is not on the schedule.', 'It was lit when the count said one. It has as much fuse left as it had then.', facing='south')
    return k.finish(ground=MARL, loose=stay)
