"""MFLUX's relay mast in the middle of the Works Yard. It stands with four legs over the walk. A signal room hangs between them, a glass pipe of rising water
lifts people to a platform halfway up and the rings of its own signal glow round the top."""

import math
import re
import sys

from capitol_plan import Piece
from capitol_yard import BARS, BASE, BRICK, CU, IRON, LAMP, NEW, OLD, TILE, hang, plate

X = 70
DECK, TOP, NEST, BALL = 8, 29, 46, 51       # the floors of the three storeys and the middle of the signal
ROD, COPPER, WHITE = 'waxed_lightning_rod', 'waxed_copper_block', 'white_concrete'
GRATE = 'waxed_weathered_copper_grate'
NEXT = {'east': 'south', 'south': 'west', 'west': 'north', 'north': 'east'}


def turned(block, n):
    """The block after n quarter turns."""
    for _ in range(n % 4):
        block = re.sub(r'facing=(\w+)', lambda m: 'facing=' + NEXT.get(m.group(1), m.group(1)), block)
        block = re.sub(r'axis=([xz])', lambda m: 'axis=' + 'zx'[m.group(1) == 'z'], block)
    return block


def spin(k, dx, y, dz, block, times=(0, 1, 2, 3), put=None):
    """The same block on several sides of the mast."""
    for n in times:
        a, b = dx, dz
        for _ in range(n % 4):
            a, b = -b, a
        (put or k.set)(X + a, y, b, turned(block, n) if isinstance(block, str) else block)


def both(k, dx, y, dz, block):
    """The same block on two sides that face each other."""
    spin(k, dx, y, dz, block, (0, 2))


def lean(y):
    """How far the legs stand from the middle at a height."""
    return 7 if y <= 14 else 3 + 4 * ((28 - min(y, 28)) / 14) ** 2.7


def ground(k):
    for x in range(-7, 8):
        for z in range(-7, 8):
            r = math.hypot(x, z)
            if r <= 7.4:
                ring = {3: 'waxed_cut_copper', 5: NEW, 7: OLD}.get(round(r))
                k.set(X + x, 0, z, ring or ('polished_tuff' if (x + z) % 2 else 'polished_deepslate'))


def legs(k):
    for y in range(0, 29):
        d = round(lean(y))
        joint = y in (2, 7, 14, 17, 22, 27)
        cells = [(d, d)] + ([(d - 1, d), (d, d - 1)] if y < 20 else []) + ([(d - 1, d - 1)] if y < 14 else [])
        for a, b in cells:
            spin(k, a, y, b, BASE if y < 2 else NEW if joint else IRON if (a, b) == (d, d) or y > 14 else TILE)
    # Brackets over the walk and under the room.
    for i, y in ((5, 5), (4, 6), (3, 7)):
        for dx in (6, 7):
            for s, way in ((1, 'south'), (-1, 'north')):
                both(k, dx, y, s * i, '%s_stairs[facing=%s,half=top]' % (CU, way))
                for up in range(y + 1, DECK):
                    both(k, dx, up, s * i, NEW)
    both(k, -5, 6, 7, CU + '_stairs[facing=west,half=top]')
    both(k, -5, 7, 7, NEW)
    both(k, -4, 7, 7, CU + '_stairs[facing=west,half=top]')
    # One brace on each side of every storey of the lattice, up to the left and then up to the right.
    for y0, y1, s in ((18, 22, 1), (22, 27, -1)):
        for i in range(61):
            y = y0 + (y1 - y0) * i / 60
            d = lean(y)
            spin(k, round(s * d * (2 * i / 60 - 1)), round(y), round(d), CU, put=k.soft)


def flights(k):
    """Two stairs from the ground to the signal room, on the south side up to the east and on the north side up to the west."""
    for x in range(X - 7, X + 8):
        for z in range(-7, 8):
            hole = 1 <= x - X <= 3 and z >= 5 or -3 <= x - X <= -1 and z <= -5
            if not hole:
                k.soft(x, DECK, z, GRATE if max(abs(x - X), abs(z)) == 2 else IRON if max(abs(x - X), abs(z)) == 7 or abs(z) == 4 else 'polished_andesite')
    for s, way in ((1, 'east'), (-1, 'west')):
        k.flight(X - 3 * s, 1, 5 * s, way, 7, 2, 'polished_deepslate_stairs', head=3)
    for dx in range(-3, 6):
        s = min(dx + 4, 8)
        both(k, dx, s, 7, NEW if dx in (-3, 5) else CU)
        both(k, dx, s + 1, 7, BARS)
        if 1 < s < 8:
            both(k, dx, s - 1, 7, CU + '_stairs[facing=west,half=top]')
        if 3 <= s < 7:
            both(k, dx, s, 4, CU + '_stairs[facing=west,half=top]')
            both(k, dx, s + 1, 4, BARS)
    for a, b in ((4, 0), (0, 4)):
        spin(k, a, 7, b, IRON)
    for a, b, y in ((3, 3, 7), (3, -3, 7), (6, 0, 7), (6, 5, 4), (6, -5, 4)):
        both(k, a, y, b, LAMP)


def room(k):
    """The signal room between the legs: a bay for listening in the south west and one for the tapes in the north east."""
    def pane(dx, dz, post, door=False):
        for y in range(DECK + 1, 14):
            if door and y < 12:
                continue
            both(k, dx, y, dz, CU if y == 13 else IRON if post else NEW if door else BRICK if y == 9 else 'light_blue_stained_glass')
    for dz in range(-4, 6):
        pane(-6, dz, dz in (-4, -1, 2, 5))
    for dx in range(-5, 1):
        pane(dx, 6, dx in (-5, -3, 0))
    for dz in (4, 5):
        pane(0, dz, dz == 4)
    for dx in range(1, 7):
        pane(dx, 4, dx in (3, 6), dx in (4, 5))
    # What stands out in front of the glass.
    for dz in range(-3, 6):
        post = dz in (-1, 2, 5)
        both(k, -7, 9, dz, CU + '_stairs[facing=east,half=top]')
        both(k, -7, 13, dz, CU + '_stairs[facing=east,half=top]')
        if post:
            for y in (9, 10, 11, 12, 13):
                both(k, -7, y, dz, COPPER if y in (9, 13) else NEW)
    for dx in range(-5, 1):
        post = dx in (-3, 0)
        for y in (9, 10, 11, 12, 13):
            if post or y in (9, 13):
                both(k, dx, y, 7, (COPPER if y in (9, 13) else NEW) if post else CU + '_stairs[facing=north,half=top]')
    # A roof with broad eaves that the mast grows out of.
    for j in range(4):
        o = 7 - j
        for a in range(-o, o + 1):
            if abs(a) < o:
                spin(k, a, 14 + j, o, (OLD if a % 3 == 0 else CU) + '_stairs[facing=north]', put=k.soft)
                if j:
                    spin(k, a, 13 + j, o, CU + '_stairs[facing=south,half=top]', put=k.soft)
        spin(k, o, 14 + j, o, NEW, put=k.soft)
    furnish(k)


def furnish(k):
    # Levers in front of the windows, as in a signal box.
    for i, dz in enumerate(range(-3, 3)):
        both(k, -5, 9, dz, ('waxed_copper_bulb[lit=true]', IRON, 'waxed_weathered_copper_bulb[lit=true]', IRON, 'waxed_exposed_copper_bulb[lit=true]', IRON)[i])
        both(k, -5, 10, dz, 'lever[face=floor,facing=%s,powered=%s]' % ('west', 'true' if i % 3 else 'false'))
    both(k, -4, 9, -1, 'dark_oak_stairs[facing=east]')
    both(k, -4, 9, 1, 'dark_oak_stairs[facing=east]')
    # The listening post: a desk with loudspeakers and a horn over it.
    for dx, low, up in ((-4, 'note_block', 'jukebox'), (-3, 'dark_oak_slab[type=top]', 'candle[candles=3,lit=true]'), (-2, 'dark_oak_slab[type=top]', 'lectern[facing=north]'), (-1, 'note_block', 'jukebox')):
        k.set(X + dx, 9, 5, low).set(X + dx, 10, 5, up)
    k.set(X - 5, 9, 5, 'bookshelf').set(X - 5, 10, 5, 'bookshelf').set(X - 5, 11, 5, 'decorated_pot')
    k.set(X - 3, 9, 4, 'dark_oak_stairs[facing=north]').set(X - 2, 9, 4, 'dark_oak_stairs[facing=north]')
    # The tapes: two wheels as tall as a man on every machine.
    for dx in range(1, 6):
        reel = dx in (2, 4)
        k.set(X + dx, 9, -5, WHITE).set(X + dx, 10, -5, 'target' if reel else 'polished_deepslate').set(X + dx, 11, -5, 'target' if reel else 'black_concrete').set(X + dx, 12, -5, 'waxed_copper_bulb[lit=true]' if reel else WHITE)
    k.set(X + 5, 9, -4, 'chiseled_bookshelf[facing=west,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_5_occupied=true]').set(X + 5, 10, -4, 'chiseled_bookshelf[facing=west,slot_1_occupied=true,slot_2_occupied=true,slot_4_occupied=true]').set(X + 5, 11, -4, 'waxed_copper_bulb[lit=true]')
    for s in (1, -1):
        hang(k, X - 3 * s, 12, 4 * s, 20)
        hang(k, X + 4 * s, 12, 1 * s, 20)


def lift(k):
    """A pipe of glass with water that rises over soul sand, framed in thin copper rods, and the stairs that wind round it."""
    k.set(X, 0, 0, 'soul_sand')
    for y in range(0, TOP + 1):
        ring = y in (0, 3, DECK, 11, TOP) or y > 11 and (y - 11) % 4 == 0 and y < 27
        if y:
            k.set(X, y, 0, 'bubble_column[drag=false]')
        spin(k, 1, y, 0, 'waxed_cut_copper' if ring else 'glass')
        spin(k, 1, y, 1, 'waxed_copper_bulb[lit=true]' if ring and 3 <= y < TOP else COPPER if y < 3 or y in (9, 10, TOP) else ROD + '[facing=up]')
    for y in (1, 2):
        both(k, -1, y, 0, 'dark_oak_fence_gate[facing=west,open=true]')
    for y in (DECK + 1, DECK + 2):
        k.set(X - 1, y, 0, 'dark_oak_fence_gate[facing=west,open=true]')
    for i in range(7):
        n, base = -i % 4, DECK + 3 * i
        for j, a in enumerate((-1, 0, 1)):
            y = base + 1 + j
            spin(k, a, y, 2, 'waxed_exposed_cut_copper_stairs[facing=east]', (n,))
            if y > DECK + 1:
                spin(k, a, y - 1, 2, 'waxed_exposed_cut_copper_stairs[facing=west,half=top]', (n,), k.soft)
            if y < TOP - 1:
                for up in (0, 1):
                    spin(k, a, y + up, 3, BARS, (n,), k.soft)
        if i < 6:
            spin(k, 2, base + 3, 2, NEW, (n,))
            if y < TOP - 3:
                for a, b in ((3, 2), (2, 3), (3, 1)):
                    spin(k, a, base + 3, b, BARS, (n,), k.soft)
                    spin(k, a, base + 4, b, BARS, (n,), k.soft)


def platform(k):
    """Halfway up: a round floor under a copper hat, with glasses to look through on four sides."""
    for y, r in ((26, 3.9), (27, 4.9), (28, 6)):
        for x in range(-7, 8):
            for z in range(-7, 8):
                if math.hypot(x, z) <= r + 0.3 and max(abs(x), abs(z)) >= 3:
                    k.soft(X + x, y, z, NEW if x in (0, z, -z) or z == 0 else CU)
    for x in range(-7, 8):
        for z in range(-7, 8):
            r = math.hypot(x, z)
            if r > 7.35:
                continue
            core = max(abs(x), abs(z)) <= 2
            if not core or not (z == -2 and -1 <= x <= 2):
                k.soft(X + x, TOP, z, COPPER if r > 6.4 or (0 in (x, z) and r > 2) else 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
            if r > 6.4:
                k.set(X + x, TOP + 1, z, 'waxed_copper_bars')
    for a, b in ((7, 2), (7, -2), (5, 5)):
        spin(k, a, TOP + 1, b, IRON)
        for y in (31, 32, 33):
            spin(k, a, y, b, ROD + '[facing=up]')
    for x in (0, 1, 2):
        k.set(X + x, TOP + 1, -3, BARS)
    k.set(X + 3, TOP + 1, -2, BARS).set(X + 3, TOP + 1, -3, IRON)
    # The hat.
    for y, r0, r1 in ((34, 5.4, 7.35), (35, 4.1, 6), (36, 2.9, 4.8), (37, 1.5, 3.5)):
        for x in range(-7, 8):
            for z in range(-7, 8):
                r = math.hypot(x, z)
                if r0 < r <= r1:
                    k.set(X + x, y, z, NEW if x in (0, z, -z) or z == 0 else CU)
    # A glass to look through on every side, on a stand.
    for n in range(4):
        spin(k, 5, TOP + 1, 0, IRON, (n,))
        spin(k, 5, TOP + 2, 0, ROD + '[facing=east]', (n,))
        spin(k, 6, TOP + 2, 0, ROD + '[facing=east]', (n,))
    for a, b in ((3, 5), (5, 3)):
        spin(k, a, TOP + 4, b, LAMP, put=k.soft)
    k.set(X - 4, TOP + 1, 4, 'dark_oak_stairs[facing=south]').set(X - 3, TOP + 1, 5, 'dark_oak_stairs[facing=south]').set(X - 5, TOP + 1, 3, 'dark_oak_stairs[facing=west]')
    k.set(X + 4, TOP + 1, 4, 'cartography_table').set(X + 3, TOP + 1, 4, 'barrel[facing=up]').set(X + 3, TOP + 2, 4, 'lantern')


def dish(k, dx, y, dz, n, r):
    """A white dish on the side n of the mast. Its back stands at dx."""
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            d = math.hypot(a, b)
            if d <= r + 0.3:
                spin(k, dx + (d > r - 0.8), y + a, dz + b, WHITE if d <= r - 0.8 else 'smooth_quartz', (n,))
    for i in range(1, r):
        spin(k, dx + i, y, dz, ROD + '[facing=east]', (n,))
    spin(k, dx + r, y, dz, 'waxed_copper_bulb[lit=true]', (n,))
    for i in range(3, dx):
        spin(k, i, y, dz, IRON, (n,))


def mast(k):
    def paint(y):
        return COPPER if (y - 30) // 3 % 2 == 0 else WHITE
    for y in range(TOP + 1, 37):
        spin(k, 3 if y < 35 else 2, y, 3 if y < 35 else 2, IRON if y < 35 else NEW)
    for y in range(37, NEST):
        spin(k, 2, y, 2, paint(y))
        for a in (-1, 0, 1):
            spin(k, a, y, 2, 'iron_bars' if (y - 37) % 3 else paint(y), put=k.soft if y == 37 else None)
    for y in range(TOP + 1, NEST):
        k.set(X + 2, y, 0, 'waxed_exposed_copper_bulb[lit=true]' if y % 4 == 0 else IRON)
    k.fill(X - 1, 37, -1, X + 1, NEST - 1, 1, 'air')
    dish(k, 4, 41, 0, 2, 3)
    dish(k, 4, 41, 0, 0, 2)
    dish(k, 4, 42, 0, 1, 2)
    dish(k, 4, 40, 0, 3, 2)
    # The nest in the middle of the signal.
    k.fill(X - 2, NEST, -2, X + 2, NEST, 2, 'waxed_cut_copper')
    for a in range(-2, 3):
        spin(k, a, NEST + 1, 2, 'waxed_copper_bars')
    spin(k, 2, NEST + 1, 2, COPPER)
    k.ladder(X + 1, 0, TOP + 1, NEST, 'west')
    for y in range(NEST + 1, 57):
        k.set(X, y, 0, paint(y))
    k.ball(X, BALL, 0, 1.45, 'shroomlight')
    for r, light in ((4, 'ochre_froglight'), (7, 'waxed_copper_bulb[lit=true]')):
        for t in range(-54, 55, 2):
            spin(k, round(r * math.cos(math.radians(t))), round(BALL + r * math.sin(math.radians(t))), 0, light)
    for a in (2, 3, 5, 6):
        spin(k, a, BALL, 0, ROD + '[facing=east]')
    k.set(X, 57, 0, 'waxed_copper_bulb[lit=true]').set(X, 58, 0, 'redstone_lamp[lit=true]').set(X, 59, 0, ROD + '[facing=up]').set(X, 60, 0, ROD + '[facing=up]')


def signs(k):
    for x, way in ((X - 7, 'west'), (X + 7, 'east')):
        z = 6 if way == 'west' else -6
        plate(k, x, 3, z, way, 'RELAY MAST', 'Signal room', 'and a view')
    for x, z, way in ((X - 6, 7, 'south'), (X + 6, -7, 'north')):
        plate(k, x, 3, z, way, 'RELAY MAST', 'Stairs to the', 'signal room')
    for s, way in ((-1, 'west'), (1, 'east')):
        plate(k, X + 2 * s, 2, s, way, 'LIFT', 'Step in and', 'float to', 'the platform')
    plate(k, X - 2, 10, 1, 'west', 'LIFT', 'Up only', 'Stairs go down')
    for n, (way, *lines) in enumerate((('west', 'THE WORKS', 'and the wall'), ('north', 'DOORWAYS', 'to every copy'), ('east', 'THE CONCOURSE', 'and Exchange'), ('south', 'PRACTICE YARD', 'North Street'))):
        plate(k, X + (4, 0, -4, 0)[n], TOP + 1, (0, 4, 0, -4)[n], way, *lines)
    plate(k, X, NEST + 2, 1, 'south', 'INSIDE THE', 'SIGNAL', 'Please do not', 'hum')
    plate(k, X - 3, 11, 5, 'north', 'LISTENING POST', 'One desk for', 'every copy')
    plate(k, X + 3, 11, -4, 'south', 'TAPES', 'Every word is', 'kept here', wall='black_concrete')
    k.marker('relay.door', X - 4, 1, 8, 'south')
    k.mark('signal_room', X + 4, 9, 2).mark('viewing_platform', X - 4, TOP + 1, 0).mark('crows_nest', X - 1, NEST + 1, 1)


def main():
    k = Piece('capitol_relay')
    ground(k)
    legs(k)
    flights(k)
    room(k)
    lift(k)
    platform(k)
    mast(k)
    signs(k)
    k.entrance(X - 4, 1, 6).entrance(X + 4, 1, -6).entrance(X - 7, 1, 0).entrance(X + 7, 1, 0)
    return k


if __name__ == '__main__':
    k = main()
    k.save(sys.argv[1] if len(sys.argv) > 1 else None, int(sys.argv[2]) if len(sys.argv) > 2 else None)
