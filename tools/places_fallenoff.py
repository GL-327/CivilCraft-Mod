"""The places of Fallen Off, copy F7. copy_f7.py calls draw(c).

The thought they all belong to: nobody can read the part number, so the copy keeps guessing what the part came off. Every place is one guess, built out of whatever was lying about, and to every one of them
the party has gone with a brush and a pot of paint and written down whether it was that. It was never that.

Drawn here:

  fallenoff_the_part        the subject: a bolt as high as a tower. It stands on its head and the number is on the head. The thread is the stair, the nut is a house and the spanner is the pier

The others still have their older drawing in copy_f7.py. What they are meant to become:

  fallenoff_half_crane      the guess that it was a crane. It has hooked its own foot and lifted itself
  fallenoff_spares_yard     the guess that it was one of them: the whole party on a frame like a kit out of a box, a man in two halves, a stove, a rifle, a dog and a chair. One piece has been cut out
  fallenoff_assembly_floor  the keeper's: the drawing with everything pulled apart, all of it in line with a middle that nobody has filled in
  fallenoff_ring_hole       the thin point: a hole, and every lid there is has been tried on it
  fallenoff_post            the camp in a toolbox with its trays pulled out

The front of every drawing is its south side."""

import math

import numpy as np

from craft import DIRS  # noqa: F401
from places_forms import pixels
from places_outlook import around
from places_repotted import Grower, limbs, oval, reach_of  # noqa: F401
from places_titan import CHAIN, HANGING, LANTERN, TAU, Pose, bar, bend, chain_of, cube, cutout, egg, fuse, hoop, lathe, noise, rod  # noqa: F401

PLATE, SWARF, NUTS, GREASE = 'cc:fallenoff_scrap_plate', 'cc:fallenoff_swarf', 'cc:fallenoff_nut_heap', 'cc:fallenoff_sump_grease'
FLOOR = {PLATE: 7, SWARF: 2, NUTS: 1, GREASE: 1}
RUST = {'terracotta': 2, 'brown_terracotta': 2, 'waxed_exposed_copper': 1}
STEEL = {'light_gray_concrete': 5, 'smooth_stone': 2}
DARK = {'gray_concrete': 5, 'polished_deepslate': 2}
BRIGHT = {'iron_block': 4, 'smooth_stone': 1}
BRASS = {'waxed_cut_copper': 1, 'gold_block': 4, 'raw_gold_block': 1}
PLANK, LOG = 'spruce_planks', 'stripped_spruce_wood[axis=y]'
YELLOW, BLACK, WHITE, RED = 'yellow_concrete', 'black_concrete', 'white_concrete', 'red_concrete'


def draw(c):
    for place in (the_part,):
        place(c)


def ground(k, reach, what=FLOOR, edge=6):
    return k.ground(what, lambda x, z: reach(x, z), edge, 0)


def worn(main, other, size=3.0, share=0.45, stretch=1.0):
    """Metal that has gone at in patches: main, and other where the patches are. Rain runs down it, so they are longer than they are wide."""
    return lambda x, y, z: other if noise(x, y / stretch, z, size) > share else main


def hexed(a, b, r, turn=0.0):
    """How far a place in a plane is outside a hexagon with r from its middle to its flats."""
    t = np.arctan2(b, a) - turn
    d = np.hypot(a, b)
    return d * np.cos((t + TAU / 12) % (TAU / 6) - TAU / 12) - r


def word(k, text, at, a, b, block, size=1):
    """Paints a word on what is there. at(u, v) gives the place of column u and row v, both counted from the upper left corner."""
    lit, wide = pixels(text)
    for i, j in lit:
        for u in range(size):
            for v in range(size):
                x, y, z = at(a + i * size + u, b + j * size + v)
                k.set(x, y, z, block)
    return wide * size


def verdict(k, text, x, y, z, way='south', ink=RED):
    """A board on two posts that says what the party made of it."""
    lit, wide = pixels(text)
    dx, dz = DIRS[{'south': 'east', 'north': 'west', 'east': 'north', 'west': 'south'}[way]]
    for i in range(-2, wide + 2):
        for j in range(-2, 7):
            u = i - wide // 2
            k.set(x + dx * u, y + 6 - j, z + dz * u, PLANK if i in (-2, wide + 1) or j in (-2, 6) else ink if (i, j) in lit else WHITE)
    for i in (0, wide - 1):
        u = i - wide // 2
        k.fill(x + dx * u, 1, z + dz * u, x + dx * u, y - 1, z + dz * u, LOG)
    return k


# the part

def the_part(c):
    k = Grower(c.build('fallenoff_the_part', (109, 124, 104), 'the one part, a bolt as high as a tower. The number is stamped on its head and it is standing on its head. A spring washer leads up to the thread, the thread leads up into the nut, '
                       'which is a house, and out on the spanner the party has moved everything it owns to the far end to make it turn'))
    X, Z = 32, 52
    ground(k, oval(52, Z, 58, 52, 2.8))
    HEAD, TOP, LEAD, CORE, CREST = 16, 114, 27.0, 9.6, 14.2
    far = lambda p: np.hypot(p[0] - X, p[2] - Z)  # noqa: E731
    zinc = worn('smooth_stone', STEEL, 4.0, 0.3, 2.4)
    rust = lambda x, y, z: RUST if noise(x, y * 0.35, z, 2.6) > 0.72 else zinc(x, y, z)  # noqa: E731
    # The head, upside down, with its edges turned off, and hollow below where the number is.
    k.lump((X - 27, 0, Z - 27, X + 27, HEAD, Z + 27), lambda p: np.maximum(hexed(p[0] - X, p[2] - Z, 21.5), far(p) - 22.6 - np.minimum(p[1] * 0.9, 3)), rust)
    k.hole((X - 20, 1, Z - 20, X + 20, 5, Z + 20), lambda p: far(p) - 18.5)
    # The thread: three starts, so that it climbs fast enough to be a stair.
    PITCH = LEAD / 3

    def thread(p):
        r, y = far(p), p[1]
        h = (y - LEAD * (np.arctan2(p[2] - Z, p[0] - X) / TAU)) % PITCH
        out = CORE + (CREST - CORE) * np.clip(h / 4.2, 0, 1) * (h <= 4.6)
        return np.maximum(r - np.where(y < 26, 11.4, np.where(y > TOP - 5, np.minimum(out, CREST - (y - TOP + 5) * 0.9), out)), np.maximum(HEAD - y, y - TOP))
    k.lump((X - 17, HEAD, Z - 17, X + 17, TOP, Z + 17), thread, lambda x, y, z: BRIGHT if math.hypot(x - X, z - Z) > 12.8 else rust(x, y, z))

    # The nut. Its middle is the thread, the rest of it is a house.
    N0, N1, NR = 50, 66, 25.0
    brass = worn(BRASS, {'waxed_cut_copper': 2, 'waxed_exposed_cut_copper': 1}, 3.4, 0.55)
    k.lump((X - 33, N0, Z - 33, X + 33, N1, Z + 33), lambda p: np.maximum(np.maximum(hexed(p[0] - X, p[2] - Z, NR, TAU / 12), far(p) - 26.4 - np.minimum(3, np.minimum(p[1] - N0, N1 - p[1]))), 13.8 - far(p)), brass)
    k.hole((X - 30, N0, Z - 30, X + 30, N1, Z + 30), lambda p: np.maximum(np.maximum(far(p) - 15.2, 11.2 - far(p)), -thread(p)))
    F1, F2 = N0 + 2, N0 + 9
    ring = lambda p: np.maximum(np.maximum(hexed(p[0] - X, p[2] - Z, NR - 2.2, TAU / 12), far(p) - 25.6), 16.0 - far(p))  # noqa: E731
    # The spanner. It fits.
    W0, W1 = N0 + 2, F2 - 1

    def spanner(p):
        x, y, z = p[0] - X, p[1], p[2] - Z
        jaw = np.maximum(np.maximum(np.hypot(x, z) - 35.0, np.minimum(np.maximum(hexed(x, z, NR + 0.3, TAU / 12), -40 - x), np.maximum(np.abs(z) - NR - 0.3, x)) * -1), -20 - x - np.abs(z) * 0.12)
        arm = np.maximum(np.abs(z) - 6.4, np.maximum(31 - x, x - 68))
        end = np.maximum(np.hypot(x - 65.5, z) - 10.6, -hexed(x - 65.5, z, 5.4))
        return np.maximum(np.minimum(np.minimum(jaw, arm), end), np.maximum(W0 - y, y - W1))
    k.lump((0, W0, Z - 40, 108, W1, Z + 40), spanner, lambda x, y, z: (RED if noise(x, y * 0.5, z, 3.0) < 0.72 else RUST) if x > X + 35 else (BRIGHT if noise(x, y, z, 4.0) < 0.3 else 'smooth_stone'))
    word(k, 'FITS', lambda u, v: (X + 38 + u, W1 - 1 - v, Z + 6), 0, 0, WHITE)
    k.room((X - 30, F1, Z - 30, X + 30, F1 + 5, Z + 30), ring, floor=PLANK, roof=PLANK)
    k.room((X - 30, F2, Z - 30, X + 30, F2 + 5, Z + 30), ring, floor=PLANK, roof=PLANK)

    def spot(t, r):
        return round(X + r * math.cos(t * TAU)), round(Z + r * math.sin(t * TAU))

    # up on the end of the spring washer, round on the head and up on the thread.
    def washer(p):
        t = (np.arctan2(p[2] - Z, p[0] - X) / TAU - 0.61) % 1
        high = np.interp(t, [0, 0.64, 1], [1.4, 1.4, 16.4])
        return np.maximum(np.abs(far(p) - 29.2) - 2.7, np.maximum(p[1] - high, high - 3.7 - p[1]))
    k.lump((0, 0, Z - 34, X + 34, 17, Z + 34), washer, worn(DARK, RUST, 3.0, 0.6, 1.0))
    around(k, lambda y: (X, Z), lambda y: 31.8, 1, 16, 0.25, lambda y: 0.36 / 15.5, 4.9, 'polished_deepslate_slab', 'polished_deepslate')
    a, b = spot(0.61, 29), spot(0.62, 18)
    k.trail([(a[0], 17, a[1]), (b[0], 17, b[1])], 3.2, 'smooth_stone_slab')
    UP = 1 / LEAD
    turn = lambda y: 0.796 + (y - 17) * UP  # noqa: E731
    around(k, lambda y: (X, Z), lambda y: CREST, 17, TOP + 0.4, turn(17), lambda y: UP, 3.3, 'smooth_stone_slab', 'smooth_stone', under='smooth_stone')
    for y, f in ((F1, F1), (F2, F2)):
        t = turn(y - 0.6)
        (x0, z0), (x1, z1) = spot(t, 13.4), spot(t, 18.4)
        k.hole((min(x0, x1) - 3, f, min(z0, z1) - 3, max(x0, x1) + 3, f + 2, max(z0, z1) + 3), lambda p: np.maximum(bar((p[0], 0 * p[1], p[2]), (x0, 0, z0), (x1, 0, z1), 1.7), 0 * p[1]))
    # the house in the nut. Below they work, above they sleep and eat.
    for t in (30, 150, 210, 330):
        x, z = spot(t / 360, 19)
        way = 'south' if t in (30, 150) else 'north'
        k.pierce(x, F1 + 1, z, way, 3, 3, 'glass'), k.pierce(x, F2 + 1, z, way, 3, 3, 'glass')
    k.pierce(X, F2 + 1, Z + 20, 'south', 4, 3, 'glass').pierce(X, F2 + 1, Z - 20, 'north', 4, 3, 'glass')

    def put(t, r, f, block):
        x, z = spot(t, r)
        k.set(x, f, z, block)
        return x, z

    def lamp(t, r, f):
        x, z = put(t, r, f, 'barrel[facing=up]')
        k.set(x, f + 1, z, LANTERN)
    for t in (0.06, 0.30, 0.55, 0.80):
        lamp(t, 21.8, F1)
    for t in (0.10, 0.36, 0.62, 0.86):
        lamp(t, 21.8, F2)
    for n, t in enumerate((0.18, 0.20, 0.22, 0.24)):
        put(t, 21.6, F1, ('smithing_table', 'crafting_table', 'anvil[facing=east]', 'grindstone[face=floor,facing=north]')[n])
    x, z = spot(0.70, 21)
    k.shelves(x, F1, z - 1, 'south', 5, 3)
    for t, n in ((0.42, 6), (0.47, 5), (0.94, 5)):
        x, z = spot(t, 20)
        k.crates(x, F1, z, n, spread=2)
    x, z = spot(0.5, 21.5)
    k.loot(x, F1, z, 'east')
    x, z = spot(0.27, 19)
    k.note(x, F1, z, 'Fitting Log', 'The nut goes on by hand. It was made for it. So was the washer and so was the spanner. Everything we find here fits it. Nothing we find here is what it came off.', facing='north')
    for t, way, colour in ((0.68, 'north', 'white'), (0.74, 'north', 'red'), (0.79, 'north', 'light_gray'), (0.47, 'west', 'orange'), (0.53, 'west', 'white')):
        x, z = spot(t, 20)
        k.bed(x, F2, z, way, colour)
    x, z = spot(0.24, 19)
    k.table(x - 1, F2, z - 1, 4, 2, 'spruce', ('candle[candles=3,lit=true]', 'flower_pot', 'cake'), 'spruce_stairs')
    for n, t in enumerate((0.145, 0.165, 0.185)):
        put(t, 21.8, F2, ('smoker[facing=west,lit=true]', 'water_cauldron[level=3]', 'barrel[facing=up]')[n])
    k.cut(X + 20, F2, Z - 1, X + 36, F2 + 2, Z + 1).fill(X + 20, F2 - 1, Z - 1, X + 35, F2 - 1, Z + 1, PLANK)

    # out on the spanner. Whatever they own is at the far end of it.
    for x in range(X + 36, X + 56):
        for s_ in (-1, 1):
            z = Z + s_ * 6
            k.set(x, F2, z, 'iron_bars')
    ex = X + 65
    k.fill(ex - 5, F2 - 1, Z - 5, ex + 6, F2 - 1, Z + 5, PLANK)
    k.set(ex - 3, F2, Z - 6, 'smoker[facing=south,lit=true]').set(ex - 2, F2, Z - 6, 'water_cauldron[level=2]').set(ex - 1, F2, Z - 7, 'anvil[facing=east]').set(ex + 1, F2, Z - 7, 'anvil[facing=north]').crates(ex + 4, F2, Z - 5, 7, spread=2).crates(ex - 3, F2, Z + 6, 6, spread=2)
    k.bed(ex + 2, F2, Z + 5, 'south', 'white').bed(ex + 4, F2, Z + 4, 'south', 'orange').set(ex + 7, F2, Z + 2, 'barrel[facing=up]').set(ex + 7, F2 + 1, Z + 2, LANTERN).set(ex - 6, F2, Z - 5, 'barrel[facing=up]').set(ex - 6, F2 + 1, Z - 5, LANTERN).loot(ex + 8, F2, Z - 1, 'west', kind='barrel')
    k.note(ex - 6, F2, Z + 4, 'Leverage', 'Day two. We have moved everything we own to the far end and we stand on it as well. It has not turned.', 'Day nine. It has turned. A quarter, in the night, while we were asleep on it. We have not told it to stop.', facing='west')
    # A cage hangs under the end, with the heaviest thing they have.
    C0 = 34
    for a in (-4, 4):
        for b in (-4, 4):
            k.fill(ex + a, C0 + 7, Z + b, ex + a, W0 - 1, Z + b, CHAIN).fill(ex + a, C0, Z + b, ex + a, C0 + 6, Z + b, LOG)
    k.fill(ex - 4, C0, Z - 4, ex + 4, C0, Z + 4, PLANK).fill(ex - 4, C0 + 6, Z - 4, ex + 4, C0 + 6, Z + 4, PLANK)
    for a in range(-3, 4):
        for q in ((ex + a, Z - 4), (ex + a, Z + 4), (ex - 4, Z + a), (ex + 4, Z + a)):
            k.fill(q[0], C0 + 1, q[1], q[0], C0 + 2, q[1], 'iron_bars')
    k.climb(ex, Z, C0 + 1, F2 - 1, 'south', LOG)
    k.fill(ex - 3, C0 + 1, Z - 3, ex - 2, C0 + 3, Z - 2, 'iron_block').fill(ex + 2, C0 + 1, Z - 3, ex + 3, C0 + 2, Z - 2, 'iron_block').loot(ex + 3, C0 + 1, Z, 'west', table='fallenoff_high').set(ex - 3, C0 + 1, Z + 3, 'barrel[facing=up]').set(ex - 3, C0 + 2, Z + 3, LANTERN)
    k.note(ex + 3, C0 + 1, Z + 3, 'Counterweight', 'Last of all we hung the strongbox under it. If the nut lets go we shall be very rich for about four seconds.', facing='west')

    # the end of the bolt, where the lookout sits and writes the list.
    k.set(X - 5, TOP + 1, Z - 4, 'barrel[facing=up]').set(X - 5, TOP + 2, Z - 4, LANTERN).chair(X - 1, TOP + 1, Z - 4, 'south', 'spruce_stairs')
    k.loot(X + 4, TOP + 1, Z - 4, 'south', kind='barrel').note(X + 2, TOP + 1, Z + 3, 'List of Guesses', 'A crane. No. A press. No. A lift. No. A loom. Nearly.', 'We sit up here and say what it might have come off. It is built by the morning. We ought to be more careful what we say.', facing='south')

    # and what it is standing on.
    k.cut(X - 1, 1, Z + 16, X + 1, 3, Z + 26).cut(X - 1, 1, Z - 26, X + 1, 3, Z - 16)
    k.disc(X, 6, Z, 17, STEEL).disc(X, 6, Z, 17, 'polished_andesite', inner=15.6)
    word(k, 'NO', lambda u, v: (X - 7 + u, 6, Z + 9 - v), 0, 0, BLACK, 2)
    k.dice('worn')
    for i in range(3):
        for q in range(9):
            u, v = k.rng.randint(0, 5), k.rng.randint(0, 8)
            k.line((X - 11 + i * 8 + u, 6, Z - 4 - v), (X - 11 + i * 8 + min(5, u + k.rng.randint(0, 2)), 6, Z - 4 - min(8, v + k.rng.randint(0, 3))), 'gray_concrete' if q % 3 else 'smooth_stone')
    for a, b in ((-12, 6), (12, -6), (-10, -10), (11, 9)):
        k.set(X + a, 1, Z + b, 'barrel[facing=up]').set(X + a, 2, Z + b, LANTERN)
    k.crates(X - 13, 1, Z - 2, 4, spread=2).loot(X + 14, 1, Z + 2, 'west', kind='barrel')
    k.note(X + 6, 1, Z + 12, 'The Stamp', 'We got under it on our backs with a brush. There is a number on the head, as there ought to be. It says NO and then it is worn.', 'We have cleaned it four times. We are not certain it is short for anything.', facing='north')
    k.note(72, 1, 88, 'Subject Record', 'Copy F7. Subject: one part fallen from a machine in E7. Part number not legible.',
           'It is a bolt. It is standing on its number.', 'We have measured it four times. It is a different size each time and always exactly the size of the gap it is being measured against.', facing='south')
    k.zone('subject', 70, 1, 86, 70, 1, 86)
    return k.finish(ground=PLATE)
