"""The places of Welcome To, copy A2. All that came through of the village is its sign, so everything on the road is about getting there and nobody has.

  welcome_bus_station   the 9.10, a double decker as long as a street. It has not gone, and those who wait for it have moved in
  welcome_garage        one petrol pump as high as a church, filling a very small car
  welcome_pub           the Two Miles is its own sign: a board on two chains with the bar at the bottom of it
  welcome_roundabout    the keeper's round, up on a bank, with four sets of lights that have never agreed and the way down in the subway
  welcome_sign_lay_by   the sign it all came from. Behind the letters live the people who paint it
  welcome_the_gap       the box the village came in, with every house pressed into the tray and the only picture of it on the lid
  welcome_shelter_post  the Division's camp in a traffic cone that fell over beside a bus shelter
  welcome_phone_box     the telephone outside the village that is not there. It is off the hook and somebody is still on the line
  welcome_flat_tyre     a wheel with a nail in it, two miles short of the village. Those who were in the car have moved into the tyre
"""

import math

from craft import BACK, DIRS, LEFT, RIGHT
from places_giant import TAU, Giant, brick, cells, festoon, grain, helix, inside, lerp, letters, outof, pipe, pixels, rod, rounded, seed, smooth, spun, turned, winding  # noqa: F401

TAR, VERGE, HARD, SIGN = 'cc:tarmac', 'cc:verge', 'cc:hardcore', 'cc:welcome_board'
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
GREEN, WHITE, CREAM = 'dark_prismarine', 'white_concrete', 'smooth_quartz'
GRASS = {VERGE: 7, 'grass_block': 1}
WEEDS = ['short_grass', 'short_grass', 'oxeye_daisy', 'fern', 'dandelion']


def draw(c):
    for place in (bus, garage, pub, roundabout, lay_by, gap, post, phone_box, flat_tyre):
        place(c)


def road(k, points, wide, line=True, y=0):
    """Tarmac with a kerb and a broken line down the middle."""
    k.path(points, wide + 2, 'light_gray_concrete', y).path(points, wide, TAR, y)
    if line:
        for (x0, z0), (x1, z1) in zip(points, points[1:]):
            n = int(max(abs(x1 - x0), abs(z1 - z0)))
            for i in range(n + 1):
                if i % 6 < 3:
                    k.set(x0 + (x1 - x0) * i / max(1, n), y, z0 + (z1 - z0) * i / max(1, n), WHITE)
    return k


def weeds(k, share=0.12, box=None):
    """What grows on a verge nobody mows."""
    x0, z0, x1, z1 = box or (0, 0, k.size[0] - 1, k.size[2] - 1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if k.name(x, 0, z) in ('verge', 'grass_block') and k.b.grid.get((x, 1, z)) is None and k.rng.random() < share:
                k.set(x, 0, z, 'grass_block').set(x, 1, z, WEEDS[k.rng.randrange(5)])
    return k


# the 9.10

def bus(c):
    k = Giant(c.build('welcome_bus_station', (100, 50, 50), 'the 9.10 to Ennisbury, a double decker as long as a street. It has not gone. Those who were waiting for it have moved in, nine stands of them, and the blind has been wound through every place it knows'))
    red, band = {'red_concrete': 7, 'red_wool': 1}, 'smooth_quartz'
    k.fill(0, 0, 2, 99, 0, 34, TAR).fill(0, 0, 35, 99, 0, 36, 'light_gray_concrete').fill(0, 1, 36, 99, 1, 49, {'smooth_stone': 5, HARD: 1, 'light_gray_concrete': 1}).fill(0, 0, 37, 99, 0, 49, 'dirt').fill(0, 1, 35, 99, 1, 35, 'smooth_stone_slab[type=bottom]')
    for x in range(100):
        if x % 12 < 7:
            k.set(x, 0, 5, WHITE).set(x, 0, 6, WHITE)
        if 6 < x < 94:
            k.set(x, 0, 33, 'yellow_concrete')
    for x in (0, 1, 98, 99):
        for z in range(50):
            if k.rng.random() < 0.5:
                k.unset(x, 0, z, x, 1, z)

    # The body: two floors over an open platform, and in front the engine beside the driver.
    def body(x, y, z):
        w = brick((x - 48, y - 26, z - 19), 39.5, 18.6 if y > 26 else 21, 11.4, 5 if y > 26 else 2)
        front = min(brick((x - 13, y - 25, z - 19), 5, 19, 11.4, 3) if y > 25 else 9, w if x > 18 or y > 25 else 9)
        return front if y >= 5 else 9

    def paint(x, y, z):
        if y in (5, 6, 7):
            return 'gray_concrete' if y == 5 else 'red_concrete'
        if y in (24, 25, 26, 27) or y == 42:
            return band
        if y > 42:
            return 'light_gray_concrete' if y > 43 else band
        return red
    cells_ = k.solid((8, 5, 6, 89, 46, 32), body, [paint, 'light_gray_concrete'], 'air')
    for p in cells_:
        if p[1] in (7, 26) and k.empty(*p):
            k.set(*p, ['spruce_planks', 'spruce_planks', 'stripped_spruce_wood[axis=x]'][(p[2] // 2) % 3])
    for y0, y1, xs in ((13, 21, range(22, 72, 10)), (31, 39, range(12, 82, 10))):
        for x in xs:
            for z in (7, 8, 30, 31):
                k.fill(x, y0, z, x + 7, y1, z, 'air')
            for z in (8, 30):
                k.fill(x, y0, z, x + 7, y1, z, 'glass_pane').fill(x, y0 + 6, z, x + 7, y0 + 6, z, 'light_gray_concrete')
    # What it says along its side. The front has room for the rest.
    for z, way in ((31, 'south'), (7, 'north')):
        k.fill(28, 23, z, 66, 29, z, 'black_concrete')
        k.print_('ENNISBURY', 47, 24, z, way, 'yellow_concrete')
    k.fill(8, 27, 7, 8, 40, 31, red)
    k.fill(8, 24, 8, 8, 30, 30, 'black_concrete').print_('MILES', 8, 25, 19, 'west', 'yellow_concrete')
    k.air(8, 33, 9, 9, 40, 29).fill(8, 33, 9, 8, 40, 29, 'glass_pane').fill(8, 33, 19, 8, 40, 19, band).fill(8, 41, 7, 8, 43, 31, band).fill(8, 31, 7, 8, 32, 31, band)
    # Bonnet, radiator, lamps and the cab with its one window.
    k.solid((3, 4, 8, 18, 20, 20), lambda x, y, z: brick((x - 11, y - 11, z - 13.5), 8, 8.4, 5.4, 2.5), [lambda x, y, z: 'red_concrete' if x > 4 else 'light_gray_concrete'], 'air')
    for y in range(5, 18):
        for z in range(10, 18):
            k.set(3, y, z, 'iron_bars' if z % 2 else 'black_concrete').set(4, y, z, 'black_concrete')
    k.fill(3, 18, 9, 3, 19, 18, 'iron_block').fill(3, 4, 9, 3, 4, 18, 'iron_block').frame(3, 4, 9, 3, 19, 18, 'iron_block').frame(3, 5, 13, 3, 8, 14, 'light_gray_concrete').air(3, 5, 13, 3, 7, 14).fill(3, 20, 13, 3, 21, 14, 'gold_block')
    for z in (7, 20, 30):
        k.lump((1, 8, z - 3, 6, 14, z + 3), lambda a, b, d: max(math.hypot(b - 11, d - z) - 2.4, 1.6 - a, a - 5), lambda a, b, d: 'ochre_froglight[axis=x]' if a == 2 and math.hypot(b - 11, d - z) < 1.7 else 'light_gray_concrete')
    k.fill(5, 10, 29, 8, 12, 31, 'light_gray_concrete').fill(1, 4, 6, 2, 5, 32, 'light_gray_concrete').fill(3, 4, 6, 8, 4, 32, 'gray_concrete')
    k.fill(8, 6, 20, 19, 23, 31, 'red_concrete').air(9, 8, 21, 18, 22, 30).fill(8, 14, 21, 8, 21, 29, 'glass_pane').fill(9, 14, 31, 16, 21, 31, 'glass_pane').fill(9, 7, 21, 18, 7, 30, 'spruce_planks').fill(8, 22, 20, 19, 23, 31, band)
    for a in range(60):
        u = a / 60 * TAU
        k.set(12, 14 + 3.6 * math.sin(u), 25.5 + 3.6 * math.cos(u), 'black_concrete')
    k.line((12, 14, 25), (9, 9, 25), 'iron_block').fill(12, 14, 23, 12, 14, 28, 'gray_concrete').fill(15, 8, 22, 18, 11, 29, 'brown_terracotta').fill(18, 12, 22, 18, 20, 29, 'brown_terracotta').fill(9, 8, 21, 10, 11, 30, 'gray_concrete')
    k.set(10, 12, 23, 'redstone_lamp[lit=true]').set(10, 12, 25, 'sea_lantern').set(10, 12, 28, 'redstone_lamp[lit=true]')
    # The engine, and somebody's kettle on it. In through the radiator, out by the driver's knees.
    k.fill(4, 5, 13, 4, 7, 14, 'air').fill(3, 5, 13, 3, 7, 14, 'air').fill(4, 4, 9, 18, 4, 18, 'gray_concrete')
    k.fill(8, 5, 10, 15, 9, 12, 'iron_block').fill(8, 10, 10, 15, 10, 12, 'light_gray_concrete')
    for x in (9, 11, 13, 15):
        k.fill(x, 11, 11, x, 12, 11, 'waxed_copper_block').set(x, 13, 11, 'lightning_rod[facing=up]')
    k.wheel(6, 9, 11, 3, 'x', 'gray_concrete', 'iron_bars', 'iron_block').set(16, 5, 16, 'campfire[lit=true]').set(14, 5, 17, 'barrel[facing=up]').set(12, 5, 17, 'spruce_stairs[facing=south]').set(10, 5, 17, 'white_wool').set(9, 5, 17, 'white_wool')
    k.fill(17, 1, 10, 17, 6, 10, 'gray_concrete').ladder(16, 10, 1, 4, 'west').air(16, 5, 10, 16, 8, 10).set(15, 1, 9, LAMP)
    k.air(17, 5, 17, 18, 7, 22).fill(17, 7, 20, 18, 7, 22, 'spruce_planks').flight(17, 5, 17, 'south', 3, 1, 'spruce_stairs').air(17, 8, 20, 18, 10, 21)

    # Four wheels. One of them has been let down and is somebody's front door.
    for x in (24, 74):
        for z0 in (5, 29):
            for z in range(z0, z0 + 5):
                for a in range(-8, 9):
                    for b in range(-7, 9):
                        d = math.hypot(a, b)
                        if d <= 8.3 and 7 + b >= 8 and z in (z0 + 1, z0 + 2, z0 + 3):
                            k.set(x + a, 7 + b, z, 'gray_concrete' if d > 7.4 else 'air')
                        if d <= 6.6:
                            k.set(x + a, 7 + b, z, 'black_concrete' if d > 3.8 else 'light_gray_concrete' if d > 2.9 else 'red_concrete' if d > 1.5 else 'light_gray_concrete')
    k.fill(18, 6, 9, 80, 6, 29, 'gray_concrete')

    # The platform at the back, open to the pavement, with the pole and the stair the conductor goes up.
    k.air(76, 8, 12, 88, 23, 34).fill(76, 5, 9, 87, 6, 32, 'gray_concrete').fill(76, 7, 9, 87, 7, 32, 'smooth_stone')
    k.fill(76, 24, 8, 87, 26, 31, band).fill(87, 7, 7, 87, 24, 14, red).fill(76, 7, 7, 87, 24, 7, red)
    k.fill(85, 8, 29, 85, 23, 29, 'gold_block').fill(76, 8, 8, 76, 23, 22, red).fill(76, 8, 22, 76, 23, 30, red).air(76, 8, 23, 76, 14, 27)
    k.flight(84, 2, 36, 'north', 6, 4, 'polished_andesite_stairs', under='smooth_stone').air(84, 8, 28, 87, 12, 33).fill(85, 8, 29, 85, 23, 29, 'gold_block')
    k.air(77, 24, 9, 85, 27, 17)
    k.spiral(81, 13, 8, 26, 'spruce_slab', 'gold_block', r=3, turn=0.5)
    k.fill(81, 27, 13, 81, 30, 13, 'gold_block').ring(77, 27, 9, 85, 27, 17, 'iron_bars').air(79, 27, 17, 84, 29, 17).fill(77, 26, 17, 85, 26, 17, band)
    for x, z in ((77, 9), (85, 9), (77, 17), (85, 17)):
        k.set(x, 26, z, band)

    # Nine stands, eight of them between the seats downstairs.
    def seat(x, y, z0, z1, block='green_wool'):
        k.fill(x, y, z0, x + 3, y + 3, z1, 'stripped_birch_wood[axis=z]').fill(x, y + 4, z0, x + 3, y + 5, z1, block).fill(x + 3, y + 4, z0, x + 4, y + 13, z1, block).fill(x + 3, y + 12, z0, x + 4, y + 13, z1, 'iron_block')
        e = z1 if z0 < 19 else z0
        k.set(x + 1, y, e, 'ochre_froglight[axis=z]').set(x + 3, y + 6, e, 'ochre_froglight[axis=z]')
    for i, x in enumerate((30, 41, 52, 63)):
        for z0, z1 in ((9, 15), (23, 29)):
            seat(x, 8, z0, z1)
    colours = ['white', 'red', 'yellow', 'light_blue', 'lime', 'orange', 'pink', 'white']
    for i in range(8):
        x, near = 19 + (i % 4) * 11 + (3 if i % 4 else 1), i < 4
        z = 10 if near else 28
        back, way = ('south', 1) if near else ('north', -1)
        w = 7 if i % 4 else 9
        k.fill(x + w // 2 - 1, 15, z + way * 6, x + w // 2 + 1, 19, z + way * 6, 'black_concrete')
        letters(k, str(i + 1), x + w // 2, 19, z + way * 6, back, 'yellow_concrete')
        k.fill(x + w // 2, 20, z + way * 6, x + w // 2, 25, z + way * 6, CHAIN)
        if i in (0, 5):     # tickets, and tea
            k.fill(x, 8, z + way * 3, x + w - 1, 8, z + way * 3, 'spruce_planks').fill(x, 9, z + way * 3, x + w - 1, 9, z + way * 3, 'smooth_quartz_slab[type=bottom]').air(x + w - 1, 8, z + way * 3, x + w - 1, 9, z + way * 3)
            k.shelves(x + (0 if near else w - 2), 8, z, back, w - 1, 3).set(x + 1, 8, z + way, 'smoker[facing=%s,lit=true]' % back if i else 'barrel[facing=up]')
        elif i in (1, 6):   # benches
            for d in (1, 4):
                for q in range(w - 1):
                    k.set(x + q, 8, z + way * d, 'spruce_stairs[facing=%s]' % ('north' if near else 'south'))
            k.set(x + w - 1, 8, z + way, 'barrel[facing=up]').set(x + w - 1, 9, z + way, 'potted_fern')
        elif i in (2, 7):   # those who stopped counting
            k.bed(x + 1, 8, z + way, 'east', colours[i]).bed(x + 1, 8, z + way * 3, 'east', colours[i - 1]).set(x + 4, 8, z + way, 'barrel[facing=up]').set(x + 4, 9, z + way, LAMP).rug(x, z + way * 4, x + 4, z + way * 5, 8, 'red', 'white')
        else:               # left luggage
            for q in range(w):
                for h in range(1 + (q * 5 + i) % 3):
                    k.set(x + q, 8 + h, z, ['barrel[facing=%s]' % back, 'spruce_planks', 'brown_wool', 'composter', 'red_wool'][(q * 3 + h + i) % 5])
            k.set(x + 1, 8, z + way * 2, 'brown_wool').set(x + 3, 8, z + way * 3, 'light_gray_wool')
    k.fill(20, 25, 19, 74, 25, 19, 'stripped_birch_wood[axis=x]')
    for x in range(22, 74, 6):
        k.lamps(15, (x, 19), chain=CHAIN)
    # Upstairs they have been here longest. The front seat has the view and there is a hatch under it.
    for i, x in enumerate((24, 35, 46, 57, 68)):
        for z0, z1 in ((9, 15), (23, 29)):
            seat(x, 27, z0, z1, 'red_wool' if i % 2 else 'green_wool')
        for z, s in ((12, 1), (26, -1)):
            if (i + (s > 0)) % 3 == 0:
                k.fill(x + 5, 27, z - 2, x + 9, 32, z + 2, ['white_wool', 'light_gray_wool'][i % 2]).air(x + 6, 27, z - 1, x + 9, 31, z + 1).bed(x + 7, 27, z, 'west', colours[i]).set(x + 6, 27, z + 1, 'barrel[facing=up]').set(x + 6, 28, z + 1, LAMP)
            elif (i + (s > 0)) % 3 == 1:
                k.table(x + 6, 27, z - 1, 2, 3, 'spruce', ('flower_pot', 'candle[candles=2,lit=true]')).chair(x + 8, 27, z, 'west').set(x + 6, 27, z + 3 * s, 'water_cauldron[level=3]')
            else:
                k.set(x + 6, 27, z, 'hay_block[axis=x]').set(x + 7, 27, z + 1, 'barrel[facing=up]').set(x + 8, 27, z - 1, 'potted_red_tulip')
    k.fill(12, 43, 17, 84, 43, 21, 'ochre_froglight[axis=x]').fill(12, 43, 18, 84, 43, 20, 'light_gray_concrete')
    for x in range(22, 84, 6):
        k.lamps(34, (x, 19), chain=CHAIN)
    k.air(9, 25, 9, 17, 29, 29).fill(9, 24, 9, 17, 24, 29, 'spruce_planks').fill(13, 25, 9, 17, 30, 29, 'gray_concrete').fill(13, 31, 9, 18, 31, 29, 'green_wool').fill(18, 27, 9, 19, 40, 29, 'green_wool')
    k.fill(9, 30, 9, 12, 30, 29, 'spruce_planks').air(13, 27, 17, 19, 40, 21).fill(13, 26, 17, 19, 26, 21, 'spruce_planks').flight(16, 27, 21, 'west', 4, 5, 'spruce_stairs', under='spruce_planks').air(9, 31, 9, 12, 40, 29)
    k.fill(18, 39, 9, 19, 40, 16, 'iron_block').fill(18, 39, 22, 19, 40, 29, 'iron_block')
    k.set(14, 32, 27, 'barrel[facing=up]').set(14, 33, 27, LAMP).set(15, 32, 11, 'red_wool').set(16, 32, 24, 'light_gray_wool').set(15, 32, 26, 'cake[bites=3]')
    # Behind the blind: the roller with every place on it, and a hatch by the window that leads down to it.
    k.ladder(12, 28, 25, 30, 'west').fill(13, 25, 28, 13, 30, 28, 'gray_concrete')
    for y in (26, 27, 28):
        k.fill(9, y, 10, 9, y, 25, 'white_wool' if y != 27 else 'yellow_wool')
    k.fill(9, 26, 9, 9, 28, 9, 'iron_block').fill(9, 26, 26, 9, 28, 26, 'iron_block').set(11, 29, 12, HANG).set(11, 29, 22, HANG).set(12, 25, 24, 'barrel[facing=up]').set(12, 25, 23, 'white_wool')
    k.loot(12, 25, 10, 'south')
    # A window at the back, and a hatch through the roof beside it for those who like to look out for the village.
    k.air(86, 31, 13, 89, 39, 25)
    e = max(p[0] for p in cells_ if p[1] == 35 and p[2] == 19)
    k.fill(e, 31, 13, e, 39, 25, 'glass_pane').fill(e, 31, 19, e, 39, 19, band).fill(e, 30, 12, e, 30, 26, band).fill(e, 40, 12, e, 40, 26, band)
    k.ladder(84, 28, 27, 45, 'west', 'spruce_planks').air(84, 46, 28, 84, 48, 28)
    k.fill(70, 45, 15, 74, 45, 23, 'spruce_planks').chair(72, 46, 17, 'west').chair(72, 46, 20, 'west').set(72, 46, 18, 'barrel[facing=up]').set(72, 47, 18, LAMP).fill(70, 46, 19, 70, 47, 19, 'spruce_fence').set(70, 48, 19, 'end_rod[facing=west]').set(74, 46, 22, 'white_wool')

    # The stop: a flag as large as a garden gate, the table of times and a queue of luggage.
    k.fill(60, 1, 42, 61, 40, 43, 'light_gray_concrete').fill(59, 1, 41, 62, 2, 44, 'smooth_stone')
    k.fill(52, 26, 42, 69, 40, 43, 'red_concrete').fill(53, 27, 41, 68, 39, 44, WHITE)
    for z, way in ((44, 'south'), (41, 'north')):
        k.print_('BUS', 60.5, 34, z, way, 'red_concrete').print_('STOP', 60.5, 28, z, way, 'red_concrete')
    k.fill(58, 6, 44, 63, 16, 44, 'gray_concrete').fill(59, 7, 45, 62, 15, 45, WHITE)
    for y in (8, 10, 12, 14):
        k.fill(59, y, 45, 61, y, 45, 'light_gray_concrete')
    for i, (x, z) in enumerate(((66, 42), (68, 43), (70, 41), (72, 43), (74, 42), (75, 44))):
        k.set(x, 2, z, ['brown_wool', 'barrel[facing=up]', 'spruce_planks', 'red_wool', 'barrel[facing=east]', 'light_gray_wool'][i])
    for x0 in (14, 34):
        k.fill(x0, 2, 44, x0 + 11, 6, 47, 'air').fill(x0, 2, 47, x0 + 11, 6, 47, 'glass').fill(x0, 2, 44, x0, 6, 47, 'glass').fill(x0 + 11, 2, 45, x0 + 11, 6, 47, 'glass').fill(x0 - 1, 7, 43, x0 + 12, 7, 48, GREEN).fill(x0 - 1, 8, 44, x0 + 12, 8, 47, 'light_gray_concrete')
        for x in (x0, x0 + 11):
            for z in (44, 47):
                k.fill(x, 2, z, x, 6, z, 'gray_concrete')
        k.bench(x0 + 9, 2, 46, 'south', 8).set(x0 + 5, 6, 45, HANG).set(x0 + 1, 2, 46, 'barrel[facing=up]')
    for x in (6, 30, 82, 95):
        k.lamp(x, 2, 40, 7, 'iron_bars', foot='polished_andesite')
    k.loot(27, 8, 11, 'south', kind='barrel').loot(44, 8, 28, 'north', kind='barrel').loot(13, 5, 18, 'north', kind='barrel')
    k.note(58, 2, 45, 'Timetable', 'Ennisbury. Every ten minutes.\nEnnisbury. Every ten minutes.\nEnnisbury.',
           'The 9.10 has gone. The 9.20 is the 9.10.\nThe 9.30 is waiting to be the 9.20.', facing='south')
    k.note(12, 25, 16, 'The Blind', 'I have wound it through from one end to the other. There are forty places on it and I read them all out.\nThey are all Ennisbury. Upstairs they cheered each time.', facing='west')
    k.finish(ground=TAR)


# one pump

def garage(c):
    k = Giant(c.build('welcome_garage', (74, 64, 62), 'the garage on the Ennisbury road: one pump as high as a church with its light on, a hose as thick as a drain and at the end of it a very small car that has been filling up since the sign was new'))
    cx, cz = 27, 28
    k.fill(6, 0, 8, 48, 0, 48, HARD)
    road(k, [(0, 55), (73, 55)], 9)
    k.path([(48, 41), (60, 41), (66, 50)], 9, TAR).path([(4, 44), (0, 50)], 8, TAR)
    # The kerb it stands on, and its foot with the shop in it.
    k.lump((10, 1, 11, 44, 2, 45), lambda x, y, z: brick((x - cx, 0, z - cz), 16, 9, 16, 5), lambda x, y, z: 'light_gray_concrete' if y == 1 else 'smooth_stone')
    for x in range(10, 45):
        for z in range(11, 46):
            if k.get(x, 2, z) and (k.empty(x + 1, 2, z) or k.empty(x - 1, 2, z) or k.empty(x, 2, z + 1) or k.empty(x, 2, z - 1)):
                k.set(x, 2, z, 'smooth_stone_slab[type=bottom]')
            if (x - cx) ** 2 + (z - cz) ** 2 > 0 and k.name(x, 1, z) and not k.name(x, 2, z):
                pass
    k.fill(24, 1, 45, 30, 1, 45, 'smooth_stone_slab[type=bottom]').fill(24, 0, 46, 30, 0, 50, 'light_gray_concrete')

    def red(x, y, z):
        return 'red_concrete' if grain(x, y, z) > -0.72 else 'red_terracotta'

    def pump(x, y, z):
        """A round shouldered case: foot, waist, chest and the neck the lamp sits on."""
        t = lerp([(3, 11.4), (15, 11.0), (17, 9.4), (20, 9.0), (36, 9.0), (38, 9.4), (42, 8.6), (45, 5.4), (47, 3.4), (49, 3.2)], y)
        e = 2 if y > 43 else 3.2
        return ((abs(x - cx) / t) ** e + (abs(z - cz) / (t * 0.92)) ** e) ** (1 / e) - 1 if 3 <= y <= 49 else 1

    def case(x, y, z):
        if y < 5:
            return 'gray_concrete'
        if y in (16, 17) or y in (37, 38):
            return 'smooth_quartz'
        if 17 < y < 37:
            return 'smooth_quartz' if abs(x - cx) > 6 and abs(z - cz) > 5 else red(x, y, z)
        return red(x, y, z) if y < 44 else 'light_gray_concrete'
    body = k.solid((13, 3, 14, 41, 49, 42), pump, [case, 'smooth_quartz'], 'air')
    for y, what in ((3, 'spruce_planks'), (16, 'spruce_planks'), (26, 'spruce_planks'), (37, 'spruce_planks')):
        for p in body:
            if p[1] == y and k.empty(*p):
                k.set(*p, what if (p[0] + p[2] // 3) % 6 else 'stripped_spruce_log[axis=z]')
    f = {y: max(z for x, yy, z in body if x == cx and yy == y) for y in range(3, 45)}
    # The face: three drums that all stand on two, a glass eye to see the petrol through and the plate of the makers.
    for z, way, s in ((f[30] + 1, 'south', 1), (2 * cz - f[30] - 1, 'north', -1)):
        k.fill(cx - 9, 27, z, cx + 9, 35, z, 'black_concrete').frame(cx - 10, 26, z, cx + 10, 36, z, 'light_gray_concrete')
        for i in (-1, 0, 1):
            k.fill(cx + i * 6 - 2, 28, z, cx + i * 6 + 2, 34, z, 'smooth_quartz').print_('2', cx + i * 6, 29, z, way, 'black_concrete')
        k.fill(cx - 7, 36, z, cx + 7, 36, z, 'smooth_quartz_stairs[facing=%s,half=top]' % ('north' if s > 0 else 'south')).fill(cx - 7, 26, z, cx + 7, 26, z, 'smooth_quartz')
        k.fill(cx - 5, 19, z, cx + 5, 24, z, 'light_gray_concrete').fill(cx - 4, 20, z, cx + 4, 23, z, GREEN)
        for i in range(-3, 4, 2):
            k.fill(cx + i, 21, z, cx + i, 22, z, WHITE)
    k.fill(cx - 5, 27, f[30], cx + 5, 35, f[30], 'air').fill(cx - 5, 27, f[30], cx + 5, 27, f[30], 'smooth_quartz')
    # The lamp on top. It says how far.
    k.solid((17, 49, 18, 37, 64, 38), lambda x, y, z: math.sqrt(((x - cx) / 7.4) ** 2 + ((y - 56) / 7.0) ** 2 + ((z - cz) / 5.4) ** 2) - 1, [lambda x, y, z: 'white_stained_glass' if abs(z - cz) < 4 and y > 50 else 'smooth_quartz'], 'air')
    for z, way in ((cz + 5, 'south'), (cz - 5, 'north')):
        for x in range(20, 35):
            for y in range(49, 64):
                d = math.hypot(x - cx, y - 56)
                if d < 6.4:
                    k.set(x, y, z, 'red_concrete' if d > 5 else 'white_stained_glass')
        k.print_('2', cx, 53, z, way, 'red_concrete').fill(cx - 1, 54, z, cx + 1, 54, z, 'red_concrete')
    k.disc(cx, 50, cz, 5, 'smooth_quartz').set(cx - 4, 51, cz, 'shroomlight').set(cx + 4, 51, cz, 'shroomlight').set(cx, 51, cz + 3, 'shroomlight')
    # Side arms: on the right the hose hangs from its hook, on the left the handle that has not been turned.
    k.lump((36, 26, 24, 44, 34, 32), lambda x, y, z: brick((x - 39, y - 30, z - cz), 3.6, 3.4, 2.6, 1), 'light_gray_concrete')
    k.lump((10, 24, 24, 18, 32, 32), lambda x, y, z: math.hypot(y - 28, z - cz) - 2.6 if x > 14 else 9, 'light_gray_concrete')
    k.line((14, 28, cz), (12, 28, cz), 'iron_block').line((12, 28, cz), (12, 21, cz + 4), 'iron_block').fill(10, 20, cz + 4, 12, 21, cz + 4, 'black_concrete')
    hose = smooth([(42, 30, 28), (47, 32, 31), (51, 23, 36), (51, 9, 41), (50, 2.6, 46), (56, 2, 48), (66, 2, 46), (70, 4.4, 40), (67.5, 7.6, 36)], 9)
    pipe(k, hose, 1.5, {'black_concrete': 6, 'gray_concrete': 1})
    k.lump((60, 2, 32, 72, 12, 42), lambda x, y, z: min(rod((x, y, z), (68, 8, 35.6), (63.6, 4.4, 38.6), 2.0, 1.0), rod((x, y, z), (67.4, 7.4, 36), (66, 4.4, 34), 0.8)), 'light_gray_concrete')
    # The car. It holds four and all four doors are open.
    x0, z0 = 56, 39
    k.fill(x0, 1, z0, x0 + 7, 2, z0 + 3, 'light_blue_concrete').fill(x0 + 1, 3, z0, x0 + 5, 3, z0 + 3, 'light_blue_stained_glass').fill(x0 + 1, 4, z0, x0 + 5, 4, z0 + 3, 'light_blue_concrete').air(x0 + 2, 2, z0 + 1, x0 + 5, 3, z0 + 2)
    for x in (x0 + 1, x0 + 6):
        for z in (z0 - 1, z0 + 4):
            k.set(x, 1, z, 'black_concrete')
    k.set(x0, 2, z0, 'redstone_lamp[lit=true]').set(x0, 2, z0 + 3, 'redstone_lamp[lit=true]').set(x0 + 7, 3, z0 + 1, 'spruce_trapdoor[facing=west,half=bottom,open=true]').set(x0 + 3, 2, z0 + 1, 'spruce_stairs[facing=east]').set(x0 + 3, 2, z0 + 2, 'spruce_stairs[facing=east]').set(x0 + 6, 3, z0 + 3, 'light_gray_concrete')
    k.fill(x0 + 2, 5, z0 + 1, x0 + 4, 5, z0 + 2, 'brown_wool').set(x0 + 3, 6, z0 + 1, 'red_wool')

    # Shop, stores, the man who turns the numbers and the lamp room.
    k.air(cx - 2, 4, cz + 8, cx + 2, 8, cz + 12).fill(cx - 3, 4, f[6] + 1, cx - 3, 9, f[6] + 1, 'smooth_quartz').fill(cx + 3, 4, f[6] + 1, cx + 3, 9, f[6] + 1, 'smooth_quartz').fill(cx - 3, 9, f[6] + 1, cx + 3, 10, f[6] + 1, 'smooth_quartz')
    k.fill(cx - 2, 3, f[6] - 1, cx + 2, 3, f[6] + 1, 'smooth_quartz').flight(cx - 2, 3, f[6] + 2, 'north', 1, 5, 'smooth_quartz_stairs')
    k.fill(cx - 5, 9, f[6] + 2, cx + 5, 9, f[6] + 4, 'red_wool')
    for x in range(cx - 5, cx + 6):
        k.set(x, 9, f[6] + 2, 'red_wool' if x % 2 else 'white_wool').set(x, 8, f[6] + 3, 'red_wool' if x % 2 else 'white_wool').set(x, 9, f[6] + 3, 'air').set(x, 9, f[6] + 4, 'air')
    for s in (-1, 1):
        k.fill(cx + s * 7, 5, f[6] - 3, cx + s * 7, 8, f[6] + 1, 'air').fill(cx + s * 6, 5, f[6] - 1, cx + s * 8, 8, f[6] - 1, 'glass_pane')
        k.fill(cx + s * 11 - 1, 6, cz - 3, cx + s * 11 + 1, 9, cz + 3, 'air').fill(cx + s * 10, 6, cz - 3, cx + s * 10, 9, cz + 3, 'glass_pane')
    k.fill(cx - 7, 4, cz - 1, cx + 3, 4, cz - 1, 'birch_planks').fill(cx - 7, 5, cz - 1, cx + 3, 5, cz - 1, 'smooth_quartz_slab[type=bottom]').set(cx - 5, 5, cz - 1, 'note_block').set(cx, 5, cz - 1, 'birch_planks').set(cx, 6, cz - 1, 'cake[bites=1]')
    for x in range(cx - 7, cx + 4):
        for y in (4, 6, 8):
            k.set(x, y, cz - 7, 'birch_slab[type=top]').set(x, y + 1, cz - 7, ['decorated_pot[facing=south]', 'barrel[facing=south]', 'red_wool', 'air', 'yellow_wool', 'potted_fern'][(x * 5 + y) % 6])
    k.fill(cx - 7, 4, cz + 4, cx - 6, 4, cz + 6, 'barrel[facing=up]').set(cx - 7, 5, cz + 5, 'barrel[facing=east]').set(cx + 7, 4, cz + 5, 'hay_block[axis=y]').set(cx + 7, 4, cz + 3, 'water_cauldron[level=3]').lamps(11, (cx - 4, cz + 3), (cx + 3, cz + 3), (cx - 3, cz - 4))
    k.spiral(cx + 7, cz - 4, 4, 16, 'spruce_slab', 'stripped_spruce_log[axis=y]', r=2, turn=0.25)
    k.bed(cx - 6, 17, cz - 3, 'north', 'red').set(cx - 5, 17, cz - 4, 'barrel[facing=up]').set(cx - 5, 18, cz - 4, LAMP).table(cx - 2, 17, cz + 2, 3, 2, 'spruce', ('candle[candles=3,lit=true]', 'flower_pot'), 'spruce_stairs').set(cx - 6, 17, cz + 3, 'smoker[facing=east,lit=true]').set(cx - 6, 17, cz + 4, 'water_cauldron[level=2]').rug(cx - 4, cz - 2, cx + 2, cz, 17, 'red', 'white').lamps(22, (cx - 1, cz))
    k.ladder(cx + 6, cz + 2, 17, 26, 'west', 'smooth_quartz')
    for i in (-1, 0, 1):
        k.wheel(cx + i * 4, 31, f[30] - 4, 3, 'x', 'smooth_quartz', 'iron_bars', 'iron_block', thick=1)
    k.fill(cx - 6, 31, f[30] - 4, cx + 6, 31, f[30] - 4, 'iron_block').set(cx - 6, 27, cz - 4, 'spruce_stairs[facing=west]').set(cx - 5, 27, cz - 4, 'barrel[facing=up]').set(cx - 5, 28, cz - 4, LAMP).set(cx + 3, 27, cz - 5, 'crafting_table').set(cx + 4, 27, cz - 5, 'smithing_table').lamps(33, (cx, cz - 3))
    for j, w in enumerate((3, 2, 1)):
        for i in range(w):
            k.set(cx - 2 + i, 27 + j, cz - 6, 'black_concrete' if (i + j) % 2 else 'smooth_quartz')
    k.ladder(cx - 6, cz + 2, 27, 37, 'east', 'smooth_quartz').fill(cx - 3, 38, cz - 3, cx - 3, 40, cz - 3, 'iron_bars').set(cx + 2, 38, cz - 3, 'barrel[facing=up]').set(cx + 3, 38, cz - 3, 'white_wool')
    k.ladder(cx, cz - 2, 38, 50, 'south', 'smooth_quartz').air(cx, 51, cz - 2, cx, 53, cz - 2)
    k.lamps(42, (cx + 3, cz))
    # The board by the road, the air, the water and a bench for whoever is with the car.
    k.fill(8, 1, 50, 9, 22, 51, 'light_gray_concrete').fill(3, 8, 50, 14, 22, 51, GREEN).frame(3, 8, 52, 14, 22, 52, WHITE).fill(3, 15, 52, 14, 15, 52, WHITE).print_('2', 6, 16, 52, 'south', WHITE).print_('2', 11, 16, 52, 'south', 'yellow_concrete').print_('2', 6, 9, 52, 'south', 'yellow_concrete').print_('2', 11, 9, 52, 'south', WHITE)
    k.print_('2', 6, 16, 49, 'north', WHITE).print_('2', 11, 9, 49, 'north', WHITE)
    k.fill(46, 1, 14, 47, 4, 15, 'red_concrete').set(46, 5, 14, LAMP).set(47, 4, 16, 'sea_lantern').line((47, 3, 16), (50, 1, 18), 'black_concrete').bench(46, 1, 20, 'west', 1).bench(66, 1, 47, 'north', 3).set(68, 1, 46, 'barrel[facing=up]').set(68, 2, 46, 'potted_fern')
    for x, z in ((4, 46), (48, 46), (70, 46), (48, 10), (7, 10)):
        k.lamp(x, 1, z, 6, 'iron_bars', foot='polished_andesite')
    k.lawn(GRASS, lambda x, z: max(abs(x - 36) / 38, abs(z - 30) / 33), edge=5)
    k.path([(30, 6), (24, 12)], 4, HARD)
    weeds(k, 0.14)
    k.loot(cx + 4, 51, cz, 'west').loot(cx - 7, 4, cz - 5, 'east', kind='barrel').loot(cx + 5, 17, cz - 1, 'west', kind='barrel')
    k.note(cx + 6, 4, cz + 7, 'Price Board', 'Unleaded, 2 miles.\nDiesel, 2 miles.\nAir, 2 miles.\nWater, 2 miles, and ask inside.',
           'Sorry, no change. Sorry, no cash. Sorry, no Ennisbury.', facing='west')
    k.note(cx - 6, 27, cz - 1, 'The Numbers', 'I turn them by hand from in here. Nobody told me to stop so I have not stopped.\nThey come round to two. I have tried going backwards. They come round to two.', facing='east')
    k.finish(ground=HARD)


# the Two Miles

def _miles(u, v):
    """What is painted on the board of the pub, 35 wide and 24 high from its left foot: a road over the hills into the evening and the stone that says how far."""
    if 23 <= u <= 30 and v < 15 - max(0, abs(u - 26.5) - 2) * 1.2:
        return 'smooth_quartz' if u > 23 else 'light_gray_concrete'
    ridge = 9 + 2.2 * math.sin(u * 0.33 + 0.5)
    near = 5.4 + 1.6 * math.sin(u * 0.21 + 2.4)
    mid = 13 + 4.5 * math.sin(v * 0.42 + 0.8) * (1 - v / 14)
    wide = 3.6 * (1 - v / 10.5)
    if v < ridge - 0.6 and abs(u - mid) < wide:
        return 'white_stained_glass' if abs(u - mid) < 0.6 and v % 3 < 2 else 'gray_concrete'
    if v < near:
        return 'green_concrete' if (u * 3 + v) % 7 else 'lime_concrete'
    if v < ridge:
        return 'lime_concrete' if (u + v * 2) % 9 else 'green_concrete'
    if math.hypot(u - 9, v - ridge) < 5.2:
        return 'yellow_stained_glass' if math.hypot(u - 9, v - ridge) < 4.2 else 'orange_concrete'
    if v < 13:
        return 'orange_concrete'
    if v < 16:
        return 'pink_concrete'
    return 'magenta_terracotta' if v < 18 else 'light_blue_concrete' if (u, v) not in ((4, 21), (17, 22), (20, 19), (31, 21), (13, 20)) else 'white_stained_glass'


def pub(c):
    k = Giant(c.build('welcome_pub', (104, 69, 46), 'the Two Miles, a pub that is its own sign. It is the last place before the village and it has been open for the whole of it. Everybody goes in at the top and comes out at the bottom'))
    px, pz, zc = 12, 21, 21
    timber = ['stripped_dark_oak_wood[axis=y]', 'dark_oak_planks', 'stripped_dark_oak_wood[axis=y]']
    # The post, with a stair in it.
    k.fill(px - 5, 0, pz - 5, px + 5, 1, pz + 5, 'stone_bricks').fill(px - 4, 2, pz - 4, px + 4, 5, pz + 4, 'stone_bricks').fill(px - 3, 2, pz - 3, px + 3, 63, pz + 3, timber).air(px - 2, 2, pz - 2, px + 2, 62, pz + 2)
    for x in (px - 3, px + 3):
        for z in (pz - 3, pz + 3):
            k.fill(x, 6, z, x, 54, z, 'dark_oak_log[axis=y]')
    for y in (6, 18, 30, 42, 52):
        k.fill(px - 4, y, pz - 4, px + 4, y, pz + 4, 'gray_concrete').air(px - 2, y, pz - 2, px + 2, y, pz + 2)
    for y in range(11, 54, 12):
        for a, b in DIRS.values():
            k.fill(px + a * 3, y, pz + b * 3, px + a * 3, y + 2, pz + b * 3, 'glass_pane')
    k.spiral(px, pz, 2, 56, 'dark_oak_slab', 'dark_oak_log[axis=y]', r=2, turn=0.75)
    k.air(px, 2, pz + 3, px, 4, pz + 5).fill(px - 1, 2, pz + 5, px - 1, 5, pz + 5, 'stone_bricks').flight(px, 1, pz + 6, 'north', 1, 1, 'stone_brick_stairs').fill(px, 1, pz + 5, px, 1, pz + 3, 'stone_bricks').set(px - 1, 7, pz + 4, LAMP).set(px + 1, 7, pz + 4, LAMP)
    k.hip(px - 3, pz - 3, px + 3, pz + 3, 63, 'dark_oak_stairs', over=2, end='dark_oak_planks')
    k.set(px, 67, pz, 'gold_block')

    # The arm it hangs from, with iron scrolls to hold it, and the walk along the top.
    k.fill(px + 3, 53, zc - 1, 74, 55, zc + 1, ['stripped_dark_oak_wood[axis=x]', 'dark_oak_planks']).fill(72, 52, zc - 2, 75, 56, zc + 2, 'dark_oak_planks').air(px + 3, 56, zc - 1, px + 4, 59, zc + 1)
    for x in range(px + 4, 75):
        for z in (zc - 2, zc + 2):
            k.set(x, 55, z, 'dark_oak_slab[type=top]').set(x, 56, z, 'dark_oak_fence')
        if x % 12 == 0:
            k.set(x, 57, zc - 2, LAMP).set(x, 57, zc + 2, LAMP)
    for r, ax, ay in ((8, px + 12, 44), (5, px + 23, 47)):
        for a in range(r * 9):
            u = a / (r * 9) * TAU * 0.86 + 0.4
            q = r * (1 - 0.35 * a / (r * 9))
            k.lump((int(ax + q * math.cos(u)) - 1, int(ay + q * math.sin(u)) - 1, zc, int(ax + q * math.cos(u)) + 1, int(ay + q * math.sin(u)) + 1, zc), lambda x, y, z: math.hypot(x - ax - q * math.cos(u), y - ay - q * math.sin(u)) - 0.8, 'gray_concrete', soft=True)
    k.line((px + 3, 36, zc), (px + 5, 40, zc), 'gray_concrete')

    # The board on its two chains.
    x0, x1, y0, y1, z0, z1 = 30, 70, 11, 47, 15, 27

    def board(x, y, z):
        top = y1 - max(0.0, abs(x - 50) - 16) ** 2 * 0.12
        return 0 if x0 <= x <= x1 and y0 <= y <= top and z0 <= z <= z1 else 1
    def paper(x, y, z):
        u = x if z in (z0 + 1, z1 - 1) else z
        if u % 6 == 2 or y in (21, 30, 39) or y > 40:
            return 'stripped_dark_oak_wood[axis=y]'
        if y < 14 or 22 < y < 25 or 31 < y < 33:
            return 'dark_oak_planks'
        return 'smooth_sandstone' if y < 22 else ('red_terracotta' if (u + y) % 4 else 'pink_terracotta') if y < 31 else ('light_blue_terracotta' if u % 3 else 'white_terracotta')
    k.solid((x0, y0, z0, x1, y1, z1), board, [timber, paper], 'air')
    for z, way, s in ((z1, 'south', 1), (z0, 'north', -1)):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                if board(x, y, z):
                    continue
                rim = x in (x0, x0 + 1, x1 - 1, x1) or y < y0 + 2 or board(x, y + 1, z) or board(x, y + 2, z)
                if rim:
                    k.set(x, y, z + s, timber)
                    continue
                gilt = x in (x0 + 2, x1 - 2) or y in (y0 + 2, y0 + 27) or board(x, y + 3, z)
                if gilt:
                    k.set(x, y, z, 'gold_block')
                elif y > y0 + 27:
                    k.set(x, y, z, 'black_concrete')
                else:
                    u, v = (x - x0 - 3) if s > 0 else (x1 - 3 - x), y - y0 - 3
                    what = _miles(u, v)
                    k.set(x, y, z, what)
                    if 'glass' in what:
                        k.set(x, y, z - s, 'air')
        k.print_('TWO MILES', 50, y0 + 29, z, way, 'yellow_concrete')
        k.print_('2', 50 + s * 9.5, y0 + 8, z, way, 'black_concrete')
    for x in (36, 64):
        for y in range(44, 53):
            turn = (y // 3) % 2
            for d in (-1, 1):
                k.set(x + (d if turn else 0), y, zc + (0 if turn else d), 'gray_concrete')
            if y % 3 == 0:
                k.set(x, y, zc, 'gray_concrete')
    # In at the top: down the beer pipe and through a hatch.
    k.fill(51, 45, zc, 51, 53, zc, 'waxed_copper_block').fill(51, 56, zc, 51, 57, zc, 'waxed_copper_block').air(50, 46, zc, 50, 55, zc).ladder(50, zc, 41, 55, 'west').fill(51, 41, zc, 51, 45, zc, 'waxed_copper_block')
    k.pipe([(px + 5, 57, zc + 1), (51, 57, zc + 1)], 'waxed_copper_block').set(51, 57, zc, 'waxed_copper_block').fill(px + 5, 56, zc + 1, px + 5, 57, zc + 1, 'waxed_copper_block')
    for y in (22, 31, 40):
        k.fill(x0 + 2, y, z0 + 2, x1 - 2, y, z1 - 2, ['spruce_planks', 'spruce_planks', 'stripped_spruce_wood[axis=x]'])
    k.fill(x0 + 2, y0, z0 + 2, x1 - 2, y0, z1 - 2, ['spruce_planks', 'dark_oak_planks'])
    # The loft: what is left of the regulars' coats.
    k.set(46, 41, 18, 'barrel[facing=up]').set(47, 41, 18, 'barrel[facing=east]').set(46, 42, 18, LAMP).set(44, 41, 24, 'white_wool').set(43, 41, 24, 'brown_wool').set(55, 41, 24, 'hay_block[axis=x]').set(56, 41, 18, 'red_wool').lamps(43, (55, 20))
    k.ladder(58, 19, 32, 40, 'west').fill(59, 32, 19, 59, 40, 19, 'spruce_planks')
    # Three rooms to let, each with the bed turned down.
    k.fill(x0 + 2, 32, 20, x1 - 2, 39, 20, 'spruce_planks').air(57, 32, 20, 58, 34, 20)
    for i, x in enumerate((33, 43, 53)):
        k.fill(x + 8, 32, 21, x + 8, 39, 25, 'spruce_planks')
        k.air(x + 4, 32, 20, x + 5, 34, 20).bed(x + 1, 32, 24, 'west', ['red', 'white', 'light_blue'][i])
        k.set(x, 32, 25, 'barrel[facing=up]').set(x, 33, 25, 'candle[candles=2,lit=true]').set(x + 7, 32, 25, 'water_cauldron[level=3]').rug(x + 2, 22, x + 5, 23, 32, ['red', 'yellow', 'light_blue'][i], 'white').lamps(36, (x + 4, 23))
    k.fill(62, 32, 21, 67, 32, 25, 'spruce_planks').air(61, 33, 22, 61, 34, 22).set(64, 33, 23, 'barrel[facing=up]').set(65, 33, 24, 'white_wool').set(63, 33, 22, 'white_wool').lamps(36, (40, 18), (50, 18), (62, 18))
    k.ladder(35, 18, 23, 31, 'east').fill(34, 23, 18, 34, 31, 18, 'spruce_planks')
    # The snug: a fire, a card game nobody has finished and the piano.
    k.hearth(67, 23, zc, 'west', 'bricks', 'spruce_slab[type=top]', w=5, h=5).fill(66, 28, zc - 1, 67, 30, zc + 1, 'bricks')
    for x, z in ((42, 23), (49, 18), (56, 23)):
        k.table(x, 23, z, 2, 2, 'dark_oak', ('candle[candles=2,lit=true]', 'flower_pot')).chair(x - 1, 23, z, 'east', 'dark_oak_stairs').chair(x + 2, 23, z + 1, 'west', 'dark_oak_stairs')
    k.fill(37, 23, 25, 40, 24, 25, 'dark_oak_planks').fill(37, 24, 24, 40, 24, 24, 'smooth_quartz_slab[type=top]').set(38, 23, 23, 'dark_oak_stairs[facing=north]').set(37, 25, 25, 'note_block').set(40, 25, 25, 'potted_fern').rug(60, 19, 64, 23, 23, 'red', 'yellow').chair(62, 23, 24, 'north', 'dark_oak_stairs').lamps(27, (44, 21), (54, 21), (62, 21))
    k.shelves(50, 23, 25, 'north', 5, 3)
    k.ladder(35, 24, 12, 22, 'east').fill(34, 12, 24, 34, 22, 24, 'spruce_planks')
    # The bar along the bottom. Time was called and nobody has gone, except through the hatch by the door that is not there.
    k.fill(43, 12, 19, 62, 12, 19, 'dark_oak_planks').fill(43, 13, 19, 62, 13, 19, 'polished_andesite_slab[type=bottom]').air(61, 12, 19, 62, 13, 19)
    for x in range(43, 63):
        k.set(x, 12, 17, 'barrel[facing=south]' if x % 3 else 'spruce_planks').set(x, 14, 17, 'spruce_slab[type=top]').set(x, 15, 17, ['green_stained_glass', 'brown_stained_glass', 'air', 'decorated_pot[facing=south]', 'white_stained_glass'][x % 5]).set(x, 16, 17, 'spruce_slab[type=top]').set(x, 17, 17, ['brown_stained_glass', 'air', 'green_stained_glass'][x % 3])
    for x in (46, 50, 54):
        k.set(x, 13, 19, 'dark_oak_planks').set(x, 14, 19, 'lightning_rod[facing=up]')
    for x in (45, 48, 52, 56, 59):
        k.chair(x, 12, 21, 'north', 'dark_oak_stairs')
    for x in (42, 50, 58):
        k.table(x, 12, 24, 3, 1, 'dark_oak', ('candle[candles=3,lit=true]',)).chair(x - 1, 12, 24, 'east', 'dark_oak_stairs').chair(x + 3, 12, 24, 'west', 'dark_oak_stairs')
    k.fill(65, 11, 21, 67, 11, 23, 'spruce_trapdoor[facing=north,half=top,open=false]').fill(64, 12, 24, 67, 12, 24, 'dark_oak_fence').set(64, 13, 24, LAMP).set(38, 12, 18, 'jukebox').set(37, 12, 25, 'barrel[facing=up]').lamps(17, (44, 22), (52, 22), (60, 22), (39, 20))
    k.fill(x0 + 2, y0 - 1, zc - 5, x1 - 2, y0 - 1, zc + 5, 'dark_oak_planks').air(65, y0 - 1, 21, 67, y0 - 1, 23)
    for x in range(x0 + 4, x1 - 3, 5):
        if not 63 < x < 69:
            k.set(x, y0 - 2, zc, HANG)
    # What they land in: a cart of hay, left there on purpose.
    k.fill(63, 2, 20, 69, 2, 24, 'spruce_planks').fill(63, 3, 20, 69, 3, 24, 'spruce_fence').fill(64, 3, 21, 68, 3, 23, 'hay_block[axis=x]').air(63, 3, 22, 63, 3, 22)
    for x in (64, 68):
        for z in (19, 25):
            for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k.set(x + a, 2 + b, z, 'stripped_spruce_log[axis=z]' if a == b == 0 else 'dark_oak_planks')
    k.set(62, 1, 22, 'spruce_stairs[facing=east]').set(62, 2, 22, 'air').set(63, 2, 22, 'spruce_stairs[facing=east]')

    # Everything moves over to make room for the cellar, which stands outside: a barrel on trestles, and its pipe goes up the post.
    k.shift(23)
    px += 23
    k.solid((2, 0, 11, 26, 17, 31), lambda x, y, z: math.hypot(y - 8, z - zc) - 7.2 - 0.7 * math.cos((x - 13) / 9.5 * 1.5) if 4 <= x <= 22 else 1,
            [lambda x, y, z: 'gray_concrete' if x in (6, 7, 10, 16, 19, 20) else 'stripped_spruce_wood[axis=x]' if (y + z) % 3 else 'spruce_planks'], 'air')
    k.fill(5, 3, 16, 21, 3, 26, 'spruce_planks').fill(5, 0, 17, 21, 1, 25, 'stone_bricks').air(11, 4, 26, 14, 7, 30).flight(14, 1, 30, 'north', 3, 1, 'spruce_stairs').flight(11, 1, 30, 'north', 3, 4, 'spruce_stairs', under='spruce_planks')
    k.fill(10, 3, 27, 10, 8, 29, 'dark_oak_planks').fill(15, 3, 27, 15, 8, 29, 'dark_oak_planks').fill(10, 8, 27, 15, 8, 29, 'dark_oak_planks').set(10, 9, 29, LAMP).set(15, 9, 29, LAMP)
    for x in (6, 8, 17, 19):
        k.fill(x, 4, 16, x, 6, 17, 'barrel[facing=south]').set(x, 4, 25, 'barrel[facing=up]')
    k.set(9, 4, 25, LAMP).lamps(10, (8, zc), (18, zc)).set(12, 4, 17, 'water_cauldron[level=3]').set(14, 4, 17, 'composter')
    k.lump((21, 2, 18, 29, 9, 24), lambda x, y, z: min(rod((x, y, z), (22, 5, zc), (26, 5, zc), 1.0), rod((x, y, z), (25, 5, zc), (25, 3, zc), 0.9), rod((x, y, z), (25, 5, zc), (25, 7.4, zc), 0.6)), 'waxed_copper_block')
    k.pipe([(23, 9, zc + 2), (27, 9, zc + 2), (27, 9, 27), (px + 5, 9, 27), (px + 5, 57, 27), (px + 5, 57, zc + 1)], 'waxed_copper_block').set(22, 9, zc + 2, 'waxed_copper_block')
    # Tables under it, in the shade of the board.
    k.path([(60, 24), (73, 21), (87, 22)], 7, HARD).path([(px, 29), (px + 8, 36), (62, 26)], 4, HARD).path([(12, 31), (20, 36), (px + 2, 34)], 4, HARD)
    road(k, [(0, 41), (103, 41)], 5)
    for x, z in ((61, 20), (69, 23), (77, 18)):
        k.table(x, 1, z, 3, 2, 'spruce', ('candle[candles=2,lit=true]', 'flower_pot'), 'spruce_stairs')
    for x, z in ((79, 31), (97, 28), (98, 12), (50, 12), (4, 35), (64, 34), (28, 12)):
        k.lamp(x, 1, z, 5, 'dark_oak_fence', foot='stone_bricks')
    k.lawn(GRASS, lambda x, z: max(abs(x - 52) / 53, abs(z - 23) / 24), edge=5)
    weeds(k, 0.14)
    k.loot(83, 12, 17, 'south', kind='barrel').loot(89, 33, 22, 'west').loot(5, 4, 21, 'east')
    k.note(64, 12, 18, 'Last Orders', 'Time was called at the stroke of Ennisbury. We are still waiting for the stroke.',
           'The regulars have all gone on ahead. They said they would save us a seat. They are very good about it.', facing='east')
    k.note(px + 3, 1, pz + 7, 'Way In', 'Upstairs, along, and down the pipe. Mind the chain.\\nThere was a door once. It was on the side that faces the village and we have not found out which side that is.', facing='south')
    k.finish(ground=GRASS)


# the keeper's round

def roundabout(c):
    k = Giant(c.build('welcome_roundabout', (108, 64, 108), 'the roundabout where every road gives way to every other, and nobody has ever gone round: the keeper stands in the middle of it, four sets of lights that have never agreed stand over it and the way down is in the subway'))
    C, F, R = 53.5, 8, 31
    tiles = {'smooth_quartz': 5, 'quartz_bricks': 2}
    # The bank: a drum with the road on it and a slope of verge down to the fields.
    for x in range(108):
        for z in range(108):
            d = math.hypot(x - C, z - C)
            arm = min(abs(x - C), abs(z - C))
            if d <= R + 0.4:
                k.fill(x, 0, z, x, F - 1, z, HARD if d > R - 2 else 'dirt')
                lane = abs(d - 20.5) < 0.6
                a = math.atan2(z - C, x - C) / TAU * 48
                what = TAR
                if d < 10.2:
                    turn = (math.atan2(z - C, x - C) / TAU * 3 + d * 0.012) % 1
                    head = abs(turn - 0.5) < 0.17 - abs(d - 6.6) * 0.04 or abs(d - 6.6) < 1.1 and 0.12 < turn < 0.62
                    what = WHITE if d > 9.2 or head and 3.8 < d < 9.4 else 'blue_concrete'
                elif lane and int(a) % 2:
                    what = WHITE
                elif d > R - 1.4:
                    what = 'light_gray_concrete'
                k.set(x, F, z, what)
            elif arm < 6:
                run = d - R
                h = F - run / 2.55
                if h > 0:
                    top = math.floor(h)
                    k.fill(x, 0, z, x, top, z, HARD)
                    edge = arm > 4.6
                    k.set(x, top, z, 'light_gray_concrete' if edge else TAR)
                    if h - top > 0.5:
                        k.set(x, top + 1, z, 'smooth_stone_slab[type=bottom]' if edge else 'deepslate_tile_slab[type=bottom]')
                    if arm < 1 and int(run) % 5 < 3:
                        k.set(x, top, z, WHITE)
                elif d < 53.5 + 6:
                    k.set(x, 0, z, 'light_gray_concrete' if arm > 4.6 else WHITE if arm < 1 and int(run) % 5 < 3 else TAR)
            else:
                run = d - R + 1.5 * math.sin(math.atan2(z - C, x - C) * 7) + math.sin(x * 0.5) * 0.7
                h = F * (math.cos(min(1.0, max(0.0, (run - 1) / 17)) * math.pi) + 1) / 2
                top = round(h)
                if top > 0:
                    k.fill(x, 0, z, x, top - 1, z, 'dirt').set(x, top, z, GRASS)
                elif run < 19 and k.rng.random() < 0.8:
                    k.set(x, 0, z, GRASS)
    # A kerb of chevrons round the island and the rail along the edge.
    for i in range(72):
        a = i / 72 * TAU
        x, z = C + (R - 0.2) * math.cos(a), C + (R - 0.2) * math.sin(a)
        if min(abs(x - C), abs(z - C)) > 6.4:
            k.set(x, F + 1, z, 'polished_andesite_slab[type=bottom]' if i % 2 else 'light_gray_concrete')

    # The subway: a tiled round under the road, four ways in and the way down at the end of the south one.
    def dig(x0, z0, x1, z1, h=5):
        x0, x1, z0, z1 = min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1)
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                rim = x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)
                for y in range(1, h + 2):
                    if rim and k.name(x, y, z) in ('dirt', 'hardcore', 'verge', 'grass_block', 'quartz_bricks', 'smooth_quartz'):
                        k.set(x, y, z, GREEN if y == 3 else tiles)
                    elif not rim:
                        k.set(x, y, z, 'air' if y <= h else 'smooth_stone')
                if not rim:
                    k.set(x, 0, z, 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
    dig(38, 38, 69, 69)
    for x in range(38, 70):
        for z in range(38, 70):
            d = math.hypot(x - C, z - C)
            if d > 15.4:
                k.fill(x, 1, z, x, 6, z, tiles if d < 16.8 else 'dirt')
                if d < 16.8:
                    k.set(x, 3, z, GREEN)
            elif d < 5.4:
                k.fill(x, 1, z, x, 6, z, tiles if d > 4.4 else 'dirt')
                if d > 4.4:
                    k.set(x, 3, z, GREEN)
    for sx, sz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        for i in range(9, 38):
            x, z = round(C + sx * i), round(C + sz * i)
            for a in range(-2, 3):
                for b in range(-2, 3):
                    if abs(a - b * -sx * sz) < 4 and k.b.grid.get((x + a, 1, z + b)) is not None:
                        k.fill(x + a, 1, z + b, x + a, 4, z + b, 'air').set(x + a, 0, z + b, 'polished_andesite' if (x + a + z + b) % 2 else 'smooth_stone')
        # Its mouth, with a lamp and the name of where it comes out.
        for i in range(24, 37):
            x, z = round(C + sx * i), round(C + sz * i)
            for a in range(-3, 4):
                for b in range(-3, 4):
                    if max(abs(a), abs(b)) == 3 and k.name(x + a, 1, z + b) in ('dirt', 'verge', 'grass_block', 'hardcore'):
                        top = next((y for y in range(9, 0, -1) if k.get(x + a, y, z + b)), 0)
                        k.fill(x + a, 1, z + b, x + a, min(top + 1, 6), z + b, tiles).set(x + a, 3, z + b, GREEN if top > 2 else 'smooth_quartz')
    dig(48, 71, 59, 83, 6)
    k.air(50, 1, 68, 57, 4, 73)
    k.fill(47, 7, 70, 60, 7, 84, 'smooth_stone')
    # What there is along it: a kiosk with its shutter down, a pitch for somebody with a fiddle, beds and nine posters of one village.
    for i in range(12):
        a = i / 12 * TAU + 0.26
        x, z = C + 14.2 * math.cos(a), C + 14.2 * math.sin(a)
        if i % 3 == 0:
            k.set(x, 5, z, 'sea_lantern')
        x, z = C + 10 * math.cos(a), C + 10 * math.sin(a)
        k.set(x, 6, z, 'sea_lantern' if i % 2 else 'smooth_stone')
    for i, (x, z, way) in enumerate(((53, 39, 'south'), (39, 53, 'east'), (68, 53, 'west'), (58, 53, 'east'), (49, 53, 'west'), (53, 49, 'north'))):
        dx, dz = DIRS[RIGHT[way]]
        for u in range(-2, 3):
            for y in range(1, 6):
                if k.get(x + dx * u - DIRS[way][0], y, z + dz * u - DIRS[way][1]):
                    k.set(x + dx * u - DIRS[way][0], y, z + dz * u - DIRS[way][1], ['green_concrete', 'lime_concrete', 'light_blue_concrete', 'white_concrete', 'light_blue_concrete'][min(4, y - 1)] if abs(u) < 2 or y > 2 else 'red_terracotta')
    k.fill(64, 1, 62, 66, 1, 62, 'spruce_planks').fill(64, 2, 62, 66, 2, 62, 'spruce_slab[type=bottom]').bed(43, 1, 45, 'north', 'green').set(44, 1, 44, 'barrel[facing=up]').set(44, 2, 44, LAMP).set(62, 1, 44, 'note_block').set(63, 1, 44, 'brown_carpet').set(61, 1, 43, 'spruce_stairs[facing=north]').set(44, 1, 62, 'campfire[lit=true]').set(43, 1, 63, 'hay_block[axis=x]').set(46, 1, 63, 'white_wool')
    k.fill(49, 1, 74, 49, 1, 80, 'spruce_stairs[facing=west]').set(58, 1, 76, 'barrel[facing=up]').set(58, 1, 77, 'barrel[facing=west]').set(58, 2, 76, LAMP)
    for z in (73, 78, 83):
        k.set(53, 7, z, 'sea_lantern').set(54, 7, z, 'sea_lantern')

    # Four sets of lights, one to each road, and each has its own opinion.
    def lights(sx, sz, along, lit, back):
        """Stands at sx, sz and looks down its road. lit are the lamps that are on, from the top."""
        g = 2
        k.fill(sx - 3, 0, sz - 3, sx + 3, 9, sz + 3, 'smooth_stone').fill(sx - 2, 10, sz - 2, sx + 2, 25, sz + 2, 'gray_concrete').air(sx - 1, 1, sz - 1, sx + 1, 25, sz + 1)
        for y in (12, 16, 20):
            k.fill(sx - 3, y, sz - 3, sx + 3, y, sz + 3, 'light_gray_concrete').air(sx - 1, y, sz - 1, sx + 1, y, sz + 1)
        k.solid((sx - 9, 24, sz - 9, sx + 9, 60, sz + 9), lambda x, y, z: brick((x - sx, y - 41.5, z - sz), 6.4 if along[1] else 5.4, 17.4, 5.4 if along[1] else 6.4, 2), ['black_concrete', 'gray_concrete'], 'air')
        fx, fz = along
        # The board behind it has a white edge, so that it can be seen from the wrong side as well.
        for u in range(-9, 10):
            for y in range(22, 62):
                x, z = sx - fx * 3 + (u if fz else 0), sz - fz * 3 + (u if fx else 0)
                if abs(u) > 8.4 and (y < 24 or y > 59):
                    continue
                if k.empty(x, y, z) and not (abs(u) < 5 and 23 < y < 60):
                    k.set(x, y, z, WHITE if abs(u) > 7 or y < 24 or y > 59 else 'black_concrete')
        for i, (cy, on, off) in enumerate(((53, 'red_stained_glass', 'red_terracotta'), (41.5, 'orange_stained_glass', 'orange_terracotta'), (30, 'lime_stained_glass', 'green_terracotta'))):
            for u in range(-6, 7):
                for y in range(int(cy) - 6, int(cy) + 7):
                    d = math.hypot(u, y - cy)
                    for q in range(3, 11):
                        x, z = sx + fx * q + (u if fz else 0), sz + fz * q + (u if fx else 0)
                        if d < 4.3 and k.get(x, y, z) and q < 7:
                            shell_ = k.empty(x + fx, y, z + fz)
                            k.set(x, y, z, (on if i in lit else off + '' if d > 3.2 else 'black_stained_glass') if shell_ else 'air')
                        elif 4.3 <= d < 5.5 and 5 < q < 10 and y > cy - 1.5 and k.empty(x, y, z):
                            k.set(x, y, z, 'black_concrete')
            y = int(cy) - 5
            for a in range(-4, 5):
                for b in range(-4, 5):
                    if k.empty(sx + a, y, sz + b) and k.get(sx + a, y - 0, sz + b) is None and brick((a, y - 41.5, b), 6.4 if along[1] else 5.4, 17.4, 5.4 if along[1] else 6.4, 2) < -1.2:
                        k.set(sx + a, y, sz + b, 'spruce_planks')
            if i in lit:
                k.set(sx - fx * 2 + fz * 3, y + 1, sz - fz * 2 + fx * 3, 'shroomlight').set(sx - fx * 2 - fz * 3, y + 1, sz - fz * 2 - fx * 3, 'shroomlight')
                for u in (-2, 0, 2):
                    k.lamps(int(cy) + 2, (sx + fx * 3 + (u if fz else 0), sz + fz * 3 + (u if fx else 0)), chain=CHAIN)
        winding(k, sx, sz, 1, 48, 'dark_oak', 'iron_block')
        ex, ez = back
        k.air(sx + ex * 2, 1, sz + ez * 2, sx + ex * 3, 3, sz + ez * 3)
        for q in range(4, 14):
            x, z = sx + ex * q, sz + ez * q
            for w in (-1, 0, 1):
                a, b = x + (w if ez else 0), z + (w if ex else 0)
                if k.get(a, 1, b):
                    k.fill(a, 1, b, a, 4, b, 'air')
                    k.set(a, 0, b, 'smooth_stone')
    lights(70, 90, (0, 1), (0,), (1, 0))
    lights(17, 70, (-1, 0), (0, 1), (0, 1))
    lights(37, 17, (0, -1), (2,), (-1, 0))
    lights(90, 37, (1, 0), (1,), (0, -1))
    # Whoever changes the lamps has a bed behind the green one and keeps what people leave behind the amber.
    k.set(35, 27, 20, 'barrel[facing=up]').set(35, 28, 20, LAMP).bed(39, 27, 19, 'south', 'lime').set(93, 37, 36, 'barrel[facing=up]')

    # Give way, give way, give way, give way.
    for (x, z, way) in ((42, 88, 'south'), (19, 42, 'west'), (65, 19, 'north'), (88, 65, 'east')):
        g = next((y for y in range(9, -1, -1) if k.get(x, y, z)), 0)
        k.fill(x, g + 1, z, x, g + 9, z, 'light_gray_concrete')
        dx, dz = DIRS[RIGHT[way]]
        ox, oz = DIRS[way]
        for v in range(12):
            half = v * 0.62
            for u in range(-8, 9):
                if abs(u) <= half:
                    rim = abs(u) > half - 1.7 or v > 9
                    k.set(x + dx * u + ox, g + 8 + v, z + dz * u + oz, 'red_concrete' if rim else WHITE)
    for i in range(8):
        a = (i + 0.5) / 8 * TAU
        x, z = round(C + 28 * math.cos(a)), round(C + 28 * math.sin(a))
        k.lamp(x, F + 1, z, 7, 'iron_bars', foot='polished_andesite')
    weeds(k, 0.1)
    for x in range(108):
        for z in range(108):
            for y in range(1, 8):
                if k.name(x, y, z) == 'verge' and k.b.grid.get((x, y + 1, z)) is None and k.rng.random() < 0.09:
                    k.set(x, y, z, 'grass_block').set(x, y + 1, z, WEEDS[k.rng.randrange(5)])
    k.stand(60, F + 1, 74, yaw=180, look='fingerpost')
    k.loot(65, 1, 63, 'north', kind='barrel').loot(38, 26, 14, 'south').loot(92, 37, 39, 'north').loot(58, 1, 78, 'west', kind='barrel')
    k.note(46, F + 1, 76, 'Give Way', 'Everyone gave way. Nobody went round.',
           'The sign at the third exit says Ennisbury. So does the sign at the second. We took the fourth, out of politeness, and it said Ennisbury too.', facing='south')
    k.note(58, 1, 72, 'Pedestrians', 'This way for the village. This way for the village. This way for the village.\nThe fourth way has no sign on it. There is a draught from it and the tiles are warm.', facing='west')
    k.lair((53, F + 1, 53), (53, 1, 81))
    k.finish(ground=HARD)


# the sign

def lay_by(c):
    k = Giant(c.build('welcome_sign_lay_by', (102, 64, 56), 'where the first tunnel of this copy came through: a lay-by, a bench, a litter bin and the welcome sign that was nearest when it opened and so is the whole of the place. It is being repainted. It is always being repainted'))
    x0, x1, y0, y1, z0, z1 = 8, 93, 18, 57, 14, 22
    # Two legs on concrete, one with a stair in it and one with a ladder.
    for x in (22, 79):
        k.fill(x - 5, 0, 12, x + 5, 1, 24, 'smooth_stone').fill(x - 3, 2, 15, x + 3, y0, 21, 'light_gray_concrete').air(x - 2, 2, 16, x + 2, y0 + 1, 20)
        for y in (3, 10, 16):
            k.fill(x - 4, y, 14, x + 4, y, 22, 'gray_concrete').air(x - 2, y, 16, x + 2, y, 20)
        for z in (15, 21):
            k.fill(x - 3, 2, z, x - 3, y0, z, 'gray_concrete').fill(x + 3, 2, z, x + 3, y0, z, 'gray_concrete')
    # The board.
    k.solid((x0, y0, z0, x1, y1, z1), lambda x, y, z: 1 if min(x - x0, x1 - x) + min(y - y0, y1 - y) < 2 else 0, [lambda x, y, z: GREEN if z == z1 else 'gray_concrete' if (x % 7 == 1 or y in (y0, 31, 44, y1)) else 'light_gray_concrete', 'smooth_quartz'], 'air')
    k.fill(x0 + 3, y0 + 2, z1, x1 - 3, y0 + 2, z1, WHITE).fill(x0 + 3, y1 - 2, z1, x1 - 3, y1 - 2, z1, WHITE).fill(x0 + 2, y0 + 3, z1, x0 + 2, y1 - 3, z1, WHITE).fill(x1 - 2, y0 + 3, z1, x1 - 2, y1 - 3, z1, WHITE)
    mid = 50.5
    k.print_('WELCOME TO', mid, 49, z1, 'south', WHITE).print_('TWINNED WITH', mid, 29, z1, 'south', WHITE).print_('ENNISBURY', mid, 22, z1, 'south', 'yellow_concrete')
    k.print_('ENNISBURY', mid, 36, z1, 'south', 'white_stained_glass', size=2)
    lit = {(x, y) for x in range(x0, x1 + 1) for y in range(36, 46) if k.name(x, y, z1) == 'white_stained_glass'}
    # The last letter is wet. What is under it says the same.
    last = max(x for x, y in lit)
    for x, y in sorted(lit):
        if x > last - 6:
            k.set(x, y, z1, WHITE if y > 40 + math.sin(x * 1.7) else 'light_gray_concrete')
        else:
            k.set(x, y, z1 - 1, 'air')
    for x, n in ((last - 5, 5), (last - 3, 8), (last - 1, 3), (last, 6)):
        k.fill(x, 40 - n, z1 + 1, x, 40, z1 + 1, WHITE)
    # The cradle they do it from.
    k.fill(last - 9, 34, z1 + 2, last + 3, 34, z1 + 4, 'spruce_planks').fill(last - 9, 35, z1 + 4, last + 3, 35, z1 + 4, 'spruce_fence').fill(last - 9, 35, z1 + 2, last - 9, 35, z1 + 4, 'spruce_fence').fill(last + 3, 35, z1 + 2, last + 3, 35, z1 + 4, 'spruce_fence')
    for x in (last - 8, last + 2):
        k.fill(x, 35, z1 + 3, x, y1 + 2, z1 + 3, CHAIN).fill(x, y1 + 3, z0 + 3, x, y1 + 3, z1 + 3, 'iron_block').fill(x, y1 + 1, z0 + 3, x, y1 + 3, z0 + 3, 'iron_block')
    k.set(last - 6, 35, z1 + 3, 'cauldron').set(last - 5, 35, z1 + 3, 'white_concrete').set(last, 35, z1 + 3, 'white_carpet').set(last - 2, 35, z1 + 3, 'barrel[facing=up]').set(last + 1, 35, z1 + 3, LAMP)
    k.air(last - 8, 35, z1 - 1, last - 7, 37, z1 + 1).fill(last - 8, 34, z1 + 1, last - 7, 34, z1 + 1, 'spruce_planks')

    # Four floors behind the letters.
    a, b, m, n = x0 + 2, x1 - 2, z0 + 2, z1 - 2
    for y in (27, 35, 47):
        k.fill(a, y, m, b, y, n, ['spruce_planks', 'spruce_planks', 'stripped_spruce_wood[axis=x]'])
    k.fill(a, y0 + 1, m, b, y0 + 1, n, 'spruce_planks')
    k.spiral(22, 18, 2, y0 + 1, 'polished_andesite_slab', 'iron_block', r=2, turn=0.75).air(22, 2, 21, 22, 4, 22).fill(21, 2, 22, 21, 5, 22, 'gray_concrete').fill(23, 2, 22, 23, 5, 22, 'gray_concrete').set(22, 1, 24, 'smooth_stone_slab[type=bottom]')
    k.ladder(79, 17, 2, y0 + 1, 'south', 'light_gray_concrete').air(79, 2, 21, 79, 3, 22)
    for y, x, n_, way in ((y0 + 2, 30, 8, 'east'), (28, 60, 8, 'west'), (36, 26, 12, 'east')):
        k.fill(min(x, x + (n_ - 1) * (1 if way == 'east' else -1)), y + n_ - 1, m, max(x, x + (n_ - 1) * (1 if way == 'east' else -1)), y + n_ - 1, m + 1, 'air')
        for i in range(n_):
            q = x + i * (1 if way == 'east' else -1)
            k.fill(q, y + i, m, q, y + i, m + 1, 'spruce_stairs[facing=%s]' % way).fill(q, y, m, q, y + i - 1, m + 1, 'spruce_planks') if i else k.fill(q, y, m, q, y, m + 1, 'spruce_stairs[facing=%s]' % way)
    # The paint store: every tin of it is white or green.
    seed(k, 'tins')
    for x in range(40, 77):
        if x % 9 == 4:
            k.fill(x, 20, n, x, 26, n, 'spruce_planks')
            continue
        for y in (20, 22, 24):
            if k.rng.random() < 0.8:
                k.set(x, y, n, [WHITE, GREEN, WHITE, 'light_gray_concrete', 'barrel[facing=up]'][k.rng.randrange(5)])
            k.set(x, y + 1, n, 'spruce_slab[type=top]')
    k.set(84, 20, 17, 'loom[facing=west]').set(84, 20, 19, 'cartography_table').fill(86, 20, m, 90, 20, m, 'barrel[facing=up]').set(88, 21, m, LAMP).set(14, 20, 18, 'white_wool').set(13, 20, 19, 'white_wool').set(15, 20, 16, 'barrel[facing=up]').set(12, 20, 16, 'water_cauldron[level=3]')
    # Where they eat and sleep, one paintbrush each on the wall over the bed.
    for i, x in enumerate((13, 19, 25, 31)):
        k.bed(x, 28, 19, 'south', ['green', 'white', 'green', 'white'][i]).set(x + 1, 28, n, 'barrel[facing=up]').set(x + 1, 29, n, 'candle[candles=2,lit=true]' if i % 2 else 'potted_fern').set(x + 3, 28, m, 'spruce_stairs[facing=south]' if i % 2 else 'white_wool')
        k.fill(x + 3, 28, n - 1, x + 3, 31, n, 'spruce_planks')
    k.table(66, 28, 18, 5, 2, 'spruce', ('candle[candles=3,lit=true]', 'cake[bites=2]', 'flower_pot'), 'spruce_stairs').set(76, 28, m, 'smoker[facing=south,lit=true]').set(77, 28, m, 'water_cauldron[level=3]').set(78, 28, m, 'barrel[facing=up]').shelves(80, 28, m, 'south', 5, 4).rug(80, 18, 86, 20, 28, 'green', 'white').chair(88, 28, 18, 'west').set(88, 28, m, 'jukebox')
    # The letter store. They keep one of each, in case the name should change.
    for i, ch in enumerate('ENISBURY'):
        x = 44 + i * 5
        if x < last - 10:
            letters(k, ch, x + 1, 41, m, 'south', [WHITE, 'light_gray_concrete', 'yellow_concrete', WHITE][i % 4])
            k.fill(x, 36, m, x + 2, 36, m, 'spruce_planks')
    k.set(58, 36, 19, 'crafting_table').set(59, 36, 19, 'stonecutter[facing=south]').set(14, 36, 18, 'white_wool').set(16, 36, 17, 'barrel[facing=up]').set(16, 37, 17, LAMP)
    # The office, where it is written down each spring, and a way out on the top edge.
    k.desk(60, 48, 17, 'south', 3, 'spruce').shelves(66, 48, m, 'south', 8, 4).set(56, 48, 19, 'barrel[facing=up]').set(80, 48, 18, 'white_wool').rug(58, 18, 74, 20, 48, 'green', 'white').set(50, 48, m, 'chest[facing=south]')
    k.ladder(86, m, 48, y1, 'south', None).fill(86, 48, z0 + 1, 86, y1, z0 + 1, 'smooth_quartz')
    for x in range(x0 + 2, x1 - 1, 1):
        if x % 6 == 0:
            k.set(x, y1 + 1, z0, 'iron_bars').set(x, y1 + 1, z1, 'iron_bars')
        k.soft(x, y1 + 1, z0, 'iron_bars').soft(x, y1 + 1, z1, 'iron_bars' if x not in range(last - 9, last + 4) else 'air')
    for x in (16, 34, 52, 70, 88):
        k.fill(x, y1 + 1, z1, x, y1 + 3, z1, 'iron_block').fill(x, y1 + 3, z1 + 1, x, y1 + 3, z1 + 4, 'iron_block').set(x, y1 + 2, z1 + 4, 'sea_lantern')
    for y, xs in ((23, range(14, 92, 13)), (31, range(16, 92, 13)), (39, (18, 58, 90)), (51, range(20, 92, 14))):
        k.lamps(y, *[(x, 18) for x in xs], chain=CHAIN)

    # What holds it up from behind: four raking shores, their braces and a balcony with the washing.
    for x in (14, 38, 62, 86):
        for i in range(25):
            y, z = 1 + i * 1.5, 0 + i * 0.56
            k.lump((x - 1, int(y) - 1, int(z) - 1, x + 1, int(y) + 2, int(z) + 2), lambda p, q, r: max(abs(p - x) - 1.2, math.hypot(q - y, r - z) - 1.1), 'stripped_spruce_wood[axis=y]')
        k.line((x, 12, 4), (x, 22, 13), 'stripped_spruce_log[axis=y]').fill(x - 2, 0, 0, x + 2, 1, 3, 'smooth_stone')
        if x < 86:
            k.line((x, 6, 2), (x + 24, 26, 9), 'gray_concrete')
    k.fill(64, 27, 11, 76, 27, 13, 'spruce_planks').fill(64, 28, 11, 76, 28, 11, 'spruce_fence').fill(64, 28, 11, 64, 28, 13, 'spruce_fence').fill(76, 28, 11, 76, 28, 13, 'spruce_fence').air(70, 28, 14, 71, 30, 15).fill(64, 32, 12, 76, 32, 12, 'white_wool').fill(64, 29, 12, 64, 31, 12, 'spruce_fence').fill(76, 29, 12, 76, 31, 12, 'spruce_fence')
    for x in (66, 68, 74):
        k.fill(x, 30, 12, x + 1, 31, 12, ['green_wool', 'white_wool', 'light_gray_wool'][x % 3])

    # At its foot: the tin, the brush, the bench, the bin and the road.
    road(k, [(0, 45), (101, 45)], 11)
    k.path([(16, 37), (50, 36), (86, 37)], 7, TAR).path([(22, 25), (22, 34)], 3, HARD).path([(79, 24), (79, 34)], 3, HARD)
    k.solid((34, 0, 24, 50, 14, 40), lambda x, y, z: max(math.hypot(x - 42, z - 32) - 6.6, y - 12), [lambda x, y, z: 'light_gray_concrete' if y in (0, 1, 11, 12) else GREEN if abs(y - 6) < 3 else WHITE], 'air')
    k.fill(37, 12, 27, 47, 12, 37, 'air')
    for x in range(35, 50):
        for z in range(25, 40):
            if math.hypot(x - 42, z - 32) < 5.6:
                k.set(x, 9, z, WHITE).set(x, 0, z, 'spruce_planks')
    k.air(41, 1, 38, 43, 3, 39).fill(40, 4, 39, 44, 4, 39, 'light_gray_concrete').set(38, 1, 30, 'barrel[facing=up]').set(38, 1, 31, 'barrel[facing=east]').set(38, 2, 30, LAMP).set(45, 1, 29, 'white_wool').set(46, 1, 30, 'white_wool').set(45, 1, 34, 'hay_block[axis=x]').lamps(6, (42, 32))
    k.ladder(47, 32, 1, 9, 'west', None).fill(48, 1, 32, 48, 9, 32, 'light_gray_concrete').set(47, 9, 32, 'ladder[facing=west]')
    for i in range(28):
        ang = math.pi * i / 27
        k.set(42 + 7.4 * math.cos(ang), 9 + 7.6 * math.sin(ang), 32, 'iron_block')
    brush = turned((58, 1, 33), yaw=0, roll=-52)
    k.lump((38, 0, 28, 62, 22, 38), lambda x, y, z: min(brick((brush(x, y, z)[0], brush(x, y, z)[1] - 13, brush(x, y, z)[2]), 1.0, 7, 0.8, 0.6), brick((brush(x, y, z)[0], brush(x, y, z)[1] - 5.6, brush(x, y, z)[2]), 2.4, 1.2, 1.2, 0.2), brick((brush(x, y, z)[0], brush(x, y, z)[1] - 2.2, brush(x, y, z)[2]), 2.2, 2.4, 1.0, 0.4)),
           lambda x, y, z: 'red_concrete' if brush(x, y, z)[1] > 7 else 'light_gray_concrete' if brush(x, y, z)[1] > 4.4 else WHITE if brush(x, y, z)[1] < 2.6 else 'brown_terracotta')
    k.bench(58, 1, 39, 'south', 4).set(60, 1, 39, 'cauldron').lump((63, 1, 36, 69, 7, 42), lambda x, y, z: max(math.hypot(x - 66, z - 39) - 2.3, y - 5), 'green_terracotta').set(66, 5, 39, 'black_concrete').set(66, 6, 39, 'white_wool').set(65, 6, 40, 'brown_wool')
    for x in (6, 32, 70, 96):
        k.lamp(x, 1, 34, 7, 'iron_bars', foot='polished_andesite')
    k.lawn(GRASS, lambda x, z: max(abs(x - 50) / 52, abs(z - 26) / 30), edge=6)
    weeds(k, 0.14)
    k.loot(50, 48, m, 'south').loot(38, 1, 32, 'east', kind='barrel').loot(75, 20, m, 'south', kind='barrel')
    k.note(54, 1, 37, 'Subject', 'Copy A2. Subject: one village welcome sign, contractor not named.\nIt was the nearest thing to the mouth when it opened. It was not the best choice. It was the only one.',
           'ENNISBURY WELCOMES CAREFUL DRIVERS. TWINNED WITH ENNISBURY. PLEASE DRIVE CAREFULLY.',
           'The parish repaints it every spring. Nobody lives nearest. It is repainted every spring.', facing='south')
    k.note(64, 48, 19, 'Parish Ledger', 'Spring. Two coats of white, one of green. Weather fair.\nSpring. Two coats of white, one of green. Weather fair.\nSpring.',
           'It dries from the W. By the time we have reached the Y it wants doing again from the W. We have asked for a shorter village.', facing='south')
    k.zone('subject', 40, 1, 24, 62, 6, 44)
    k.finish(ground=HARD)


# the box it came in

def _village(u, v):
    """The only picture there is of Ennisbury, 77 wide and 38 high from its left foot."""
    def house(x, w, h, wall, roof, lit=(1,)):
        if x <= u < x + w and v < 9 + h:
            if v < 9:
                return None
            q = u - x
            if (v - 9) in (2, 3) and q in (2, 3, w - 4, w - 3):
                return 'yellow_stained_glass'
            if q in (w // 2, w // 2 - 1) and v - 9 < 4:
                return 'brown_terracotta'
            return wall
        t = v - 9 - h
        if 0 <= t < w * 0.42 and x - 1 + t * 1.2 <= u <= x + w - t * 1.2:
            return roof
        if x + w - 3 <= u <= x + w - 2 and 0 <= t < w * 0.42 + 1:
            return 'bricks'
        return None
    # The church in the middle, with its clock and a window at the top.
    if 34 <= u <= 40 and 9 <= v < 27:
        if 21 <= v <= 23 and 36 <= u <= 38:
            return 'white_concrete' if (u, v) != (37, 22) else 'black_concrete'
        if 13 <= v <= 17 and u in (36, 37, 38):
            return 'yellow_stained_glass'
        return 'light_gray_concrete' if (u + v) % 5 else 'light_gray_wool'
    if 27 <= v < 37 and abs(u - 37) <= (37 - v) * 0.36:
        return 'gray_concrete'
    if 41 <= u <= 52 and 9 <= v < 17:
        return 'yellow_stained_glass' if u in (43, 46, 49) and 11 <= v <= 14 else 'light_gray_concrete'
    if 41 <= u <= 53 and 17 <= v < 17 + (53 - u if u > 48 else 5) and v < 22:
        return 'gray_concrete'
    for each in ((4, 11, 6, 'white_concrete', 'orange_terracotta'), (17, 13, 7, 'smooth_sandstone', 'red_terracotta'), (56, 10, 6, 'smooth_sandstone', 'orange_terracotta'), (67, 9, 8, 'white_concrete', 'red_terracotta')):
        got = house(*each)
        if got:
            return got
    if v < 9:
        # The green, the pond, the road with the sign beside it.
        if ((u - 50) / 11) ** 2 + ((v - 4) / 2.6) ** 2 < 1:
            return 'light_blue_concrete' if (u + v) % 6 else 'white_concrete'
        mid = 22 + (9 - v) * 1.1
        if abs(u - mid) < 1.2 + (9 - v) * 0.55:
            return 'gray_concrete' if abs(u - mid) > 0.7 or v % 3 == 0 else 'white_concrete'
        if 8 <= u <= 14 and 2 <= v <= 5:
            return 'green_concrete' if v in (2, 5) or u in (8, 14) else 'white_concrete'
        if u in (9, 13) and v < 2:
            return 'white_concrete'
        return 'lime_concrete' if (u * 5 + v * 3) % 7 else 'green_concrete'
    for x, y, r in ((1, 14, 4), (31, 14, 3), (74, 16, 4), (54, 13, 2.6)):
        if math.hypot(u - x, v - y) < r:
            return 'green_concrete' if (u + v) % 4 else 'green_terracotta'
    if v < 16 + 4 * math.sin(u * 0.13 + 1):
        return 'green_terracotta' if (u + v * 2) % 5 else 'green_concrete'
    if v < 20 + 5 * math.sin(u * 0.09 + 3):
        return 'lime_terracotta'
    if math.hypot(u - 64, v - 31) < 3.4:
        return 'yellow_concrete'
    for x, y in ((14, 32), (24, 28), (52, 33)):
        if ((u - x) / 5) ** 2 + ((v - y) / 1.8) ** 2 < 1:
            return 'white_concrete'
    return 'light_blue_concrete'


#: What was in the tray, each as (middle x, middle z, outline). They lay on their backs.
def _pressed():
    house = lambda x, z, w, h: [(x - w, z + h), (x - w, z - h * 0.2), (x - w - 1.5, z - h * 0.2), (x, z - h), (x + w * 0.4, z - h * 0.76), (x + w * 0.4, z - h * 1.12), (x + w * 0.75, z - h * 1.12), (x + w * 0.75, z - h * 0.5), (x + w + 1.5, z - h * 0.2), (x + w, z - h * 0.2), (x + w, z + h)]  # noqa: E731
    church = [(12, 86), (12, 52), (17.5, 30), (23, 52), (23, 66), (33, 66), (36, 72), (36, 86)]
    return [church, house(76, 41, 6, 7), house(79, 62, 7, 8), house(74, 84, 6, 7), house(44, 34, 5, 6)]


def gap(c):
    k = Giant(c.build('welcome_the_gap', (104, 62, 104), 'where the next copy took the village: the box it came in lies open. Every house has left its shape in the tray, and on the lid is the only picture of Ennisbury there is'))
    x0, x1, z0, z1, T = 6, 97, 20, 97, 11
    card = {'stripped_birch_wood[axis=x]': 4, 'birch_planks': 1}
    GX, GZ = 54, 64
    k.lawn(GRASS, lambda x, z: max(abs(x - 52) / 53, abs(z - 52) / 53), edge=6)
    # The box, its walls printed red outside, and the moulded tray that lies in it.
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            wall = min(x - x0, x1 - x, z - z0, z1 - z)
            k.set(x, 0, z, card)
            if wall < 2:
                k.fill(x, 1, z, x, T + 2, z, 'red_concrete' if wall == 0 else card)
            else:
                k.set(x, T, z, 'smooth_quartz')
    pits = _pressed()

    def pit(x, z):
        """How deep a place lies in one of the shapes: 0 is the flat of the tray."""
        if math.hypot(x - GX, z - GZ) < 13.4:
            return 6
        if any(inside(p, x + 0.01, z + 0.01) for p in pits):
            return 6
        for a, b, r in ((37, 46, 4.4), (62, 30, 5), (88, 74, 4), (45, 88, 4.6), (62, 90, 3.6), (30, 40, 3)):
            if math.hypot(x - a, z - b) < r:
                return 4
        if 87 <= x <= 92 and 34 <= z <= 47 or 54 <= x <= 58 and 22 <= z <= 26:
            return 4
        return 0
    deep = {(x, z): pit(x, z) for x in range(x0 + 2, x1 - 1) for z in range(z0 + 2, z1 - 1)}
    for (x, z), d in deep.items():
        if d:
            k.fill(x, T - d + 1, z, x, T, z, 'air').set(x, T - d, z, 'smooth_quartz' if (x + z) % 9 else 'white_concrete')
            low = [deep.get((x + a, z + b), 0) for a, b in DIRS.values()]
            if d == 6 and min(low) == 0:
                k.fill(x, T - d, z, x, T - 1, z, 'smooth_quartz')
                if (x * 7 + z * 3) % 5 == 0:
                    k.fill(x, T - 4, z, x, T - 2, z, 'white_stained_glass')
        elif any(deep.get((x + a, z + b), 0) for a, b in DIRS.values()):
            q = max(deep.get((x + a, z + b), 0) for a, b in DIRS.values())
            k.fill(x, T - q, z, x, T, z, 'white_concrete')
        elif x % 7 == 3 and z % 7 == 3 and k.name(x, T, z) == 'smooth_quartz':
            k.set(x, T, z, 'white_stained_glass')
    # The middle of it was the green. It is dry in there and it is where the next one goes on.
    for x in range(GX - 14, GX + 15):
        for z in range(GZ - 14, GZ + 15):
            d = math.hypot(x - GX, z - GZ)
            if d < 12.4:
                k.set(x, T - 6, z, 'light_gray_concrete' if 10.6 < d < 11.6 else 'smooth_quartz')
    # Out of every shape again goes a stair of card, where there is room for one.
    left = {p for p, d in deep.items() if d}
    while left:
        part, todo = set(), [min(left)]
        while todo:
            p = todo.pop()
            if p in left:
                left.discard(p)
                part.add(p)
                todo += [(p[0] + a, p[1] + b) for a, b in DIRS.values()]
        n = deep[next(iter(part))]
        best = None
        for (x, z) in part:
            for way, (dx, dz) in DIRS.items():
                rx, rz = DIRS[RIGHT[way]]
                lane = [(x + dx * i + rx * w, z + dz * i + rz * w) for i in range(n + 1) for w in (0, 1)]
                if all(p in part for p in lane) and all(deep.get((x - dx + rx * w, z - dz + rz * w), 1) == 0 for w in (0, 1)):
                    score = math.hypot(x - GX, z - GZ), x, z
                    best = min(best, (score, way, x, z)) if best else (score, way, x, z)
        if best:
            _, way, x, z = best
            (dx, dz), (rx, rz) = DIRS[way], DIRS[RIGHT[way]]
            for i in range(n):
                for w in (0, 1):
                    p, q = x + dx * i + rx * w, z + dz * i + rz * w
                    k.fill(p, T - n, q, p, T - i, q, card).set(p, T - i, q, 'birch_stairs[facing=%s]' % BACK[way]).fill(p, T - i + 1, q, p, T + 3, q, 'air')
    # Rope round the green, as asked.
    for i in range(20):
        a = i / 20 * TAU
        x, z = round(GX + 15.4 * math.cos(a)), round(GZ + 15.4 * math.sin(a))
        if k.get(x, T, z) and k.empty(x, T + 1, z) and i % 5:
            k.set(x, T + 1, z, 'birch_fence').set(x, T + 2, z, LAMP if i % 3 == 0 else 'red_carpet')

    # Up to it: the leaflet lies half out of the box, folded into a stair.
    for i in range(14):
        k.fill(44, 1, 103 - i // 2 * 1, 44, 1, 103 - i // 2, 'air')
    k.flight(66, 1, 103, 'north', 5, 9, 'smooth_quartz_stairs', under=WHITE)
    k.air(66, 1, 98, 74, 12, 98)
    k.flight(66, 1, 103, 'north', 6, 9, 'smooth_quartz_stairs', under=WHITE)
    k.air(66, 7, 95, 74, T + 5, 97).flight(66, 7, 97, 'north', 2, 9, 'smooth_quartz_stairs', under=WHITE).fill(66, 1, 95, 74, 6, 97, WHITE)
    k.air(66, 9, 92, 74, T + 3, 95).fill(66, 8, 95, 74, 8, 95, WHITE)
    for i in range(4):
        k.fill(66, 5, 95 - i, 74, 8 + i, 95 - i, WHITE).fill(66, 8 + i, 95 - i, 74, 8 + i, 95 - i, 'smooth_quartz_stairs[facing=north]')
    for x in range(67, 74):
        k.set(x, 4, 99, 'light_gray_concrete' if x % 3 else WHITE)

    # Under the tray. Somebody has torn the corner of the card, and in the dark between the shapes one thing was left behind.
    k.air(x0, 1, 88, x0 + 2, 4, 91).set(x0, 5, 89, card).set(x0, 4, 88, card)
    sx, sz = 62, 48
    for x in range(sx - 6, sx + 7):
        for z in range(sz - 5, sz + 6):
            if math.hypot((x - sx) / 6.4, (z - sz) / 5.4) < 1 and k.empty(x, 1, z):
                k.set(x, 0, z, 'grass_block')
                if k.rng.random() < 0.35 and abs(x - sx) + abs(z - sz) > 4:
                    k.set(x, 1, z, ['oxeye_daisy', 'short_grass', 'poppy', 'short_grass'][k.rng.randrange(4)])
    k.fill(sx - 2, 1, sz - 2, sx + 2, 4, sz + 2, 'spruce_planks').air(sx - 1, 1, sz - 1, sx + 1, 4, sz + 1).door(sx, 1, sz + 2, 'south', 'spruce_door').fill(sx - 1, 2, sz - 2, sx + 1, 3, sz - 2, 'glass_pane')
    for i in range(3):
        k.fill(sx - 3, 5 + i, sz - 3 + i, sx + 3, 5 + i, sz - 3 + i, 'brick_stairs[facing=south]').fill(sx - 3, 5 + i, sz + 3 - i, sx + 3, 5 + i, sz + 3 - i, 'brick_stairs[facing=north]')
        k.fill(sx - 2, 5 + i, sz - 2 + i, sx + 2, 5 + i, sz + 2 - i, 'spruce_planks') if i < 2 else None
    k.fill(sx - 1, 5, sz - 1, sx + 1, 5, sz + 1, 'air').set(sx, 5, sz, HANG).fill(sx - 3, 8, sz, sx + 3, 8, sz, 'brick_slab[type=bottom]').loot(sx - 1, 1, sz - 1, 'south').set(sx + 1, 1, sz - 1, 'spruce_stairs[facing=west]').set(sx + 3, 1, sz + 3, 'potted_red_tulip').set(sx - 3, 1, sz + 3, 'water_cauldron[level=3]').lamp(sx + 5, 1, sz, 3, 'spruce_fence', foot='cobblestone_wall')
    for x in range(12, 94, 9):
        for z in range(26, 94, 9):
            if k.empty(x, 1, z) and k.empty(x, 2, z):
                h = next((y for y in range(2, T + 1) if k.get(x, y, z)), None)
                if h and (x + z) % 2 == 0:
                    k.fill(x, 1, z, x, h - 1, z, 'stripped_birch_log[axis=y]')

    # What is printed round it.
    for x, y, z, way, text in ((34, 4, z1, 'south', 'ONE VILLAGE'), (86, 4, z1, 'south', '2'), (x0, 4, 58, 'west', 'THIS WAY UP'), (x1, 4, 58, 'east', 'FRAGILE')):
        k.print_(text, x, y, z, way, WHITE)
    # The lid leans on nothing. Behind the lit windows in the picture there are rooms.
    a, b = 7, 96
    k.fill(a, 0, 6, b, 57, 14, 'red_concrete').fill(a + 1, 1, 7, b - 1, 56, 13, card).fill(a, 0, 5, b, 1, 15, 'red_concrete')
    for y in range(58):
        for x in (a, b):
            if y % 11 == 5:
                k.set(x, y, 10, 'red_terracotta')
    k.fill(a + 2, 2, 14, b - 2, 55, 14, 'smooth_quartz')
    for u in range(77):
        for v in range(38):
            k.set(13 + u, 7 + v, 14, _village(u, v))
    k.frame(12, 6, 14, 90, 45, 14, 'yellow_concrete')
    k.print_('ENNISBURY', 51.5, 48, 14, 'south', 'red_concrete').print_('1', 16, 48, 14, 'south', 'gray_concrete').print_('1', 22, 48, 14, 'south', 'gray_concrete').set(19, 49, 14, 'gray_concrete').set(19, 51, 14, 'gray_concrete').print_('2', 86, 48, 14, 'south', 'gray_concrete')
    for u in range(77):
        for v in range(38):
            if _village(u, v) == 'yellow_stained_glass':
                k.set(13 + u, 7 + v, 13, 'air')
    k.air(a + 2, 16, 8, b - 2, 20, 12).fill(a + 2, 15, 8, b - 2, 15, 12, 'spruce_planks').air(46, 21, 8, 54, 38, 12)
    for y in (21, 27, 32):
        k.fill(46, y, 8, 54, y, 12, 'spruce_planks')
    k.air(49, 34, 12, 51, 35, 14).fill(49, 33, 14, 51, 36, 14, 'light_gray_concrete').air(50, 34, 12, 50, 35, 15).fill(49, 33, 15, 51, 33, 15, 'light_gray_concrete')
    k.fill(9, 1, 9, 9, 16, 9, 'spruce_planks').air(10, 1, 5, 11, 3, 9).air(10, 4, 9, 10, 18, 9).ladder(10, 9, 1, 15, 'east', None).set(11, 0, 5, 'smooth_stone')
    k.ladder(46, 10, 16, 32, 'east', 'spruce_planks').air(47, 28, 10, 47, 30, 10)
    for x, col in ((16, 'red'), (34, 'light_blue'), (72, 'yellow'), (84, 'green')):
        k.bed(x + 1, 16, 9, 'west', col).set(x, 16, 10, 'barrel[facing=up]').set(x, 17, 10, LAMP).set(x + 3, 16, 12, 'spruce_stairs[facing=north]').set(x + 4, 16, 8, 'white_wool')
    k.table(60, 16, 9, 4, 2, 'spruce', ('cake[bites=1]', 'candle[candles=3,lit=true]', 'flower_pot')).chair(59, 16, 9, 'east').chair(64, 16, 10, 'west').set(56, 16, 8, 'smoker[facing=south,lit=true]').set(57, 16, 8, 'water_cauldron[level=3]')
    k.set(52, 28, 9, 'barrel[facing=up]').set(52, 29, 9, LAMP).set(48, 22, 8, 'white_wool').set(53, 22, 12, 'hay_block[axis=x]').set(53, 33, 9, 'bell[attachment=floor,facing=north]').set(48, 33, 12, 'barrel[facing=up]').set(48, 34, 12, LAMP)
    k.lamps(19, (24, 10), (43, 10), (66, 10), (80, 10)).lamps(25, (50, 10))
    k.print_('MADE IN', 51.5, 46, 6, 'north', WHITE).print_('ENNISBURY', 51.5, 33, 6, 'north', WHITE, size=2)
    k.fill(66, 6, 6, 84, 18, 6, WHITE)
    for x in range(68, 83):
        if (x * x + x // 3) % 3:
            k.fill(x, 8, 6, x, 16, 6, 'black_concrete')
    for i in range(8):
        k.fill(16 + i * 3, 8, 6, 17 + i * 3, 16 - i % 3 * 2, 6, 'red_terracotta')
    for x in (14, 38, 62, 86):
        k.fill(x - 1, 1, 0, x + 1, 1, 5, 'red_concrete')
        for i in range(30):
            k.fill(x - 1, 1 + i, round(0 + i * 0.18), x + 1, 1 + i, 5, card if i < 29 else 'red_concrete')
    for x in (4, 100):
        for z in (30, 60, 90):
            k.lamp(x, 1, z, 6, 'iron_bars', foot='polished_andesite')
    road(k, [(52, 103), (52, 99)], 7)
    k.path([(3, 92), (3, 60), (10, 3), (12, 4)], 3, HARD)
    weeds(k, 0.12)
    k.loot(52, 33, 8, 'south')
    k.loot(80, T - 5, 66, 'west', kind='barrel')
    k.note(GX + 6, T + 1, GZ + 15, 'Thin Point', 'Copy A2, thin point. The next one took the village. It did not take the road. We have left the road.\nPlease keep behind the rope.',
           'Contents: one church, one green, eleven houses, one shed. Check the contents before you leave the shop.', facing='south')
    k.note(sx + 2, 1, sz + 4, 'Ennisbury', 'Ennisbury, 0 miles.', facing='south')
    k.zone('thin', GX - 9, T - 6, GZ - 9, GX + 9, T, GZ + 9)
    k.finish(ground=GRASS)


# the cone

def post(c):
    k = Giant(c.build('welcome_shelter_post', (54, 24, 40), 'the camp the company left in a traffic cone. It was put out to keep the bus stop clear, it fell over and nobody came to pick it up'))
    k.lawn({TAR: 6, HARD: 1}, lambda x, z: max(abs(x - 27) / 28, abs(z - 20) / 21), edge=5)
    for x in range(4, 50):
        if x % 8 < 5 and k.get(x, 0, 35):
            k.set(x, 0, 35, 'yellow_concrete')
    axis = turned((36, 9, 18), roll=0)
    a, b = (38.0, 8.6, 18.0), (6.0, 2.6, 18.0)
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    d = [v / n for v in d]

    def along(x, y, z):
        p = (x - a[0], y - a[1], z - a[2])
        t = sum(p[i] * d[i] for i in range(3))
        return t, math.sqrt(max(0.0, sum(v * v for v in p) - t * t))

    def cone(x, y, z):
        t, r = along(x, y, z)
        return r - lerp([(0, 7.8), (30, 2.0), (33, 1.6)], t) if 0 <= t <= 32.4 else 1

    def paint(x, y, z):
        t, _ = along(x, y, z)
        return WHITE if 9 < t < 15 or 21 < t < 24 else 'orange_concrete' if grain(x, y, z) > -0.7 else 'orange_terracotta'
    body = k.solid((3, 0, 8, 40, 19, 28), cone, [paint], 'air')
    # Its foot, a square of rubber on its edge.
    k.solid((36, 0, 7, 42, 20, 29), lambda x, y, z: max(abs(along(x, y, z)[0] + 1.2) - 1.3, max(abs(y - 8.8), abs(z - 18)) - 9.4), [{'black_concrete': 5, 'gray_concrete': 1}], 'black_concrete')
    k.hollow((35, 1, 9, 42, 18, 27), lambda x, y, z: math.hypot(y - 8.4, z - 18) - 6.6)
    for p in body:
        if p[1] in (1, 2) and k.empty(*p) or p[1] == 2 and p[0] > 14:
            k.set(p[0], p[1], p[2], 'spruce_planks' if p[1] == 2 else 'dirt')
    k.fill(36, 1, 14, 41, 2, 22, 'spruce_planks')
    k.fill(42, 1, 15, 42, 2, 21, 'spruce_planks').fill(43, 1, 15, 43, 1, 21, 'spruce_stairs[facing=west]').fill(42, 2, 15, 42, 2, 21, 'spruce_stairs[facing=west]')
    # Bed, bin, bench, and the kettle that has been asked for.
    k.bed(32, 3, 14, 'west', 'orange').bed(32, 3, 22, 'west', 'green').set(33, 3, 14, 'barrel[facing=up]').set(33, 4, 14, LAMP).set(33, 3, 22, 'smithing_table').set(34, 3, 22, 'crafting_table').set(35, 3, 14, 'barrel[facing=south]').set(37, 3, 14, 'barrel[facing=up]').set(37, 4, 14, 'barrel[facing=south]')
    k.rug(24, 16, 33, 20, 3, 'white', 'orange').table(20, 3, 17, 2, 2, 'spruce', ('candle[candles=2,lit=true]',)).chair(22, 3, 17, 'west').chair(22, 3, 18, 'west').set(18, 3, 20, 'white_wool').set(17, 3, 16, 'barrel[facing=up]').set(36, 3, 22, 'smoker[facing=north,lit=true]').set(37, 3, 22, 'water_cauldron[level=3]')
    k.lamps(9, (31, 18), chain=CHAIN).lamps(8, (22, 18), chain=CHAIN)
    # The shelter it was meant to keep clear, and a lamp off some barrier, large as a hut and still winking.
    k.fill(8, 1, 28, 22, 1, 33, 'smooth_stone').fill(9, 2, 28, 21, 6, 28, 'glass').fill(9, 2, 28, 9, 6, 32, 'glass').fill(21, 2, 29, 21, 6, 32, 'glass').fill(8, 7, 27, 22, 7, 34, GREEN).fill(9, 8, 28, 21, 8, 33, 'light_gray_concrete')
    for x in (9, 21):
        for z in (28, 32):
            k.fill(x, 2, z, x, 6, z, 'gray_concrete')
    k.bench(19, 2, 29, 'south', 8).set(15, 6, 30, HANG).set(10, 2, 29, 'barrel[facing=up]').set(20, 2, 29, 'cauldron')
    k.fill(26, 1, 32, 26, 12, 32, 'light_gray_concrete').fill(24, 9, 32, 28, 13, 32, 'red_concrete').fill(25, 10, 33, 27, 12, 33, WHITE).set(26, 11, 33, 'red_concrete')
    k.lump((42, 1, 27, 52, 14, 37), lambda x, y, z: min(brick((x - 47, y - 3, z - 32), 3, 2.2, 3, 0.6), max(math.hypot(x - 47, y - 9) - 3.8, abs(z - 32) - 1.6)), lambda x, y, z: 'yellow_concrete' if y < 6 and math.hypot(x - 47, y - 9) > 3.8 else 'gray_concrete' if math.hypot(x - 47, y - 9) > 3 else 'shroomlight' if abs(z - 32) < 1 else 'orange_stained_glass')
    for x, z in ((3, 25), (50, 8), (48, 22)):
        k.lamp(x, 1, z, 5, 'iron_bars', foot='polished_andesite')
    k.crates(12, 1, 6, 5, ('barrel[facing=up]', 'spruce_planks', 'hay_block[axis=x]')).loot(36, 3, 14, 'south', kind='barrel').loot(16, 3, 19, 'east')
    k.note(27, 3, 21, 'Post Notice', 'MFLUX post, A2. Bed, bin, bench. The bench is for working at. The bed is for lying on while you decide not to.\nPlease leave the kettle.',
           'We came for the sign. We stayed for the bus. We have been told it is on its way.', facing='north')
    k.zone('post', 16, 3, 12, 36, 9, 24)
    k.finish(ground=TAR)


# the telephone

def phone_box(c):
    k = Giant(c.build('welcome_phone_box', (72, 104, 72), 'the telephone box outside the village, as high as a church. The door does not shut, the receiver hangs by its cord and whoever goes up that gets into the telephone, where the money is, and from there under the roof, where the line comes in'))
    seed(k, 'telephone')
    RED, DARK = {'red_concrete': 8, 'red_wool': 1}, 'red_terracotta'
    X0, X1, Z0, Z1, H = 16, 56, 12, 52, 76
    MID = 36

    def said(text, u, v, size=1):
        lit, wide = pixels(text)
        return (math.floor(u / size + wide / 2), 4 - math.floor(v / size)) in lit

    # the ground it stands on, and the plinth
    k.fill(X0 - 6, 0, Z0 - 6, X1 + 6, 0, Z1 + 6, {'light_gray_concrete': 5, 'smooth_stone': 1})
    for x in range(X0 - 6, X1 + 7):
        for z in range(Z0 - 6, Z1 + 7):
            if x % 12 == 4 or z % 12 == 4:
                k.set(x, 0, z, 'gray_concrete')
    k.fill(X0 - 1, 1, Z0 - 1, X1 + 1, 2, Z1 + 1, 'gray_concrete').air(X0 + 2, 1, Z0 + 2, X1 - 2, 2, Z1 + 1).fill(X0 + 2, 0, Z0 + 2, X1 - 2, 0, Z1 + 1, {'light_gray_terracotta': 4, 'gray_terracotta': 1})

    def panel(u, y):
        """One side of it as seen from outside, u from 0 to 40 along it: posts, a kicking plate, eight rows of three panes. None where there is only air."""
        if u < 4 or u > 36:
            return RED, 0
        if y < 11 or y > 71:
            return (DARK if y in (4, 9) and 6 < u < 34 or u in (7, 33) and 4 < y < 9 else RED), 0
        row = (y - 11) % 7.625
        if row < 1.0 or u in (4, 36) or u in (10, 11, 29, 30):
            return RED, 0
        return 'glass', 1
    for y in range(3, H + 1):
        for i in range(41):
            for side in range(3):
                what, thin = panel(i, y)
                for q in range(1 if thin else 2):
                    q += 1 if thin else 0
                    x, z = ((X0 + q, Z0 + i), (X1 - q, Z0 + i), (X0 + i, Z0 + q))[side]
                    if side == 2 and 4 <= i <= 36:
                        what = RED if y < 11 or y > 71 else 'smooth_quartz' if i in (6, 34) or y in (13, 69) else 'black_terracotta'
                        z = Z0 + q
                        k.set(x, y, Z0, RED).set(x, y, Z0 + 1, what)
                        continue
                    k.set(x, y, z, what)
    for i in range(41):
        for q in (0, 1):
            for y in range(3, 11):
                k.set(X0 + q, y, Z0 + i, panel(i, y)[0]).set(X1 - q, y, Z0 + i, panel(i, y)[0])
    # The door, on its hinges at the left and never quite shut.
    for x in (X0, X0 + 1, X0 + 2, X0 + 3, X1 - 3, X1 - 2, X1 - 1, X1):
        k.fill(x, 3, Z1 - 1, x, H, Z1, RED)
    k.fill(X0, 72, Z1 - 1, X1, H, Z1, RED)
    for x in range(X0 + 3, X1 + 6):
        for z in range(Z1 - 1, 72):
            t, q = ((x - X0 - 4) * 2 + (z - Z1)) / math.sqrt(5), ((z - Z1) * 2 - (x - X0 - 4)) / math.sqrt(5)
            if not (0 <= t <= 33 and -0.9 <= q <= 1.1):
                continue
            for y in range(3, 72):
                what, thin = panel(round(t) + 4, y)
                if round(t) in (0, 1, 32, 33):
                    what, thin = RED, 0
                if thin and q > 0.35:
                    continue
                note = 13 < t < 31 and 26 < y < 43
                if note:
                    what = 'gray_concrete' if said('BACK', t - 21.8, y - 35) or said('SOON', t - 21.8, y - 28) else WHITE
                k.set(x, y, z, what)
            if 29 < t < 31 and q > 0.2:
                k.fill(x, 34, z, x, 42, z, 'gold_block')
    # the head of it, with what it is on all four sides, and a flat dome
    k.fill(X0 - 1, H + 1, Z0 - 1, X1 + 1, H + 1, Z1 + 1, RED).fill(X0, H + 2, Z0, X1, H + 9, Z1, RED).fill(X0 + 2, H + 2, Z0 + 2, X1 - 2, H + 9, Z1 - 2, 'air').fill(X0 - 1, H + 10, Z0 - 1, X1 + 1, H + 10, Z1 + 1, RED)
    k.fill(X0 + 3, H + 1, Z0 + 3, X1 - 3, H + 1, Z1 - 3, 'spruce_planks')
    for i in range(41):
        for v in range(7):
            ink = 1 <= v <= 5 and said('TELEPHONE', i - 20, v - 1)
            what = 'black_concrete' if ink else WHITE
            if 1 <= i <= 39:
                k.set(X0 + i, H + 2 + v, Z1 + 1, what).set(X1 - i, H + 2 + v, Z0 - 1, what).set(X1 + 1, H + 2 + v, Z1 - i, what).set(X0 - 1, H + 2 + v, Z0 + i, what)
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            u, w = abs(x - MID), abs(z - (Z0 + Z1) / 2)
            bow = 5.0 * math.sqrt(max(0, 1 - ((u if w > 18.5 else w) / 20.5) ** 2))
            top = max(bow if max(u, w) > 18.5 else 0, 9.5 * math.sqrt(max(0, 1 - (u * u + w * w) / 420)))
            for y in range(1, round(top) + 1):
                if y > top - 1.6 or y == 1:
                    k.set(x, H + 10 + y, z, RED if y != 1 or max(u, w) > 19 or math.hypot(u, w) > 18.5 else 'air')
    k.air(X0 + 4, H + 10, Z0 + 4, X1 - 4, H + 10, Z1 - 4)

    # the telephone on its back board. It has two floors and the money is on the lower one
    TX0, TX1, TZ, TY0, TY1 = 28, 47, 25, 30, 57
    k.solid((TX0, TY0, Z0 + 2, TX1, TY1, TZ), lambda x, y, z: brick((x - 37.5, y - 43.5, z - 18), 9.6, 13.6, 7.2, 1.2), [lambda x, y, z: 'light_gray_concrete' if z == TZ and (x in (TX0 + 1, TX1 - 1) or y in (TY0 + 1, TY1 - 1)) else 'gray_concrete'], 'air')
    for x in range(TX0, TX1 + 1):
        for y in range(TY0, TY1 + 1):
            d, a = math.hypot(x - 37.5, y - 47), math.atan2(y - 47, x - 37.5)
            if d < 8.2:
                finger = min(math.hypot(x - 37.5 - 5.2 * math.cos(b), y - 47 - 5.2 * math.sin(b)) for b in [math.radians(-40 + 30 * i) for i in range(10)])
                k.set(x, y, TZ, 'black_stained_glass' if finger < 1.1 else 'smooth_quartz' if d < 2.4 else 'iron_block' if d < 7.2 else 'light_gray_concrete')
                if d > 2.4 and finger >= 1.1 and d < 7.2:
                    k.set(x, y, TZ + 1, 'light_gray_concrete' if d > 6.4 else 'iron_block')
    k.fill(TX0 + 1, TY0, Z0 + 3, TX1 - 1, TY0, TZ - 1, 'iron_block').fill(TX0 + 1, 42, Z0 + 3, TX1 - 1, 42, TZ - 1, 'spruce_planks')
    k.fill(TX1 - 5, TY0 + 1, TZ, TX1 - 3, TY0 + 3, TZ, 'air').fill(TX1 - 6, TY0, TZ + 1, TX1 - 2, TY0, TZ + 2, 'iron_block').fill(TX1 - 4, 54, TZ, TX1 - 4, 56, TZ, 'black_concrete').fill(TX1 - 7, 54, TZ, TX1 - 7, 56, TZ, 'black_concrete')
    k.ladder(TX0 + 2, Z0 + 4, TY0 + 1, 57, 'south', 'iron_block').air(TX0 + 2, 58, Z0 + 4, TX0 + 2, 60, Z0 + 4)
    for i, (x, z, h, what) in enumerate(((33, 16, 4, 'gold_block'), (36, 19, 2, 'waxed_copper_block'), (40, 16, 5, 'waxed_copper_block'), (43, 18, 3, 'gold_block'), (34, 22, 1, 'iron_block'), (39, 21, 2, 'gold_block'))):
        k.fill(x, TY0 + 1, z, x + 1, TY0 + h, z + 1, what)
    k.loot(TX1 - 2, TY0 + 1, Z0 + 4, 'south').set(TX1 - 2, TY0 + 1, Z0 + 6, LAMP)
    k.ball(34, 48, 16, 2.6, 'gold_block', hollow=1).ball(41, 48, 16, 2.6, 'gold_block', hollow=1).fill(34, 51, 16, 34, 56, 16, 'iron_bars').fill(41, 51, 16, 41, 56, 16, 'iron_bars').set(38, 43, 16, 'iron_block').set(38, 44, 16, 'lightning_rod[facing=up]')
    k.table(33, 43, 21, 3, 2, 'spruce', ('candle[candles=2,lit=true]', '', 'cake')).chair(32, 43, 21, 'east').set(44, 43, 17, 'barrel[facing=up]').set(44, 43, 19, 'crafting_table').set(45, 43, 21, LAMP)

    # the receiver, off its hook. It hangs on its cord, and the cord is the way into the telephone
    HX, HZ = 22, 30
    k.lump((HX - 6, 1, HZ - 6, HX + 7, 30, HZ + 6), lambda x, y, z: rod((x, y, z), (HX - 1, 7, HZ), (HX - 1, 24, HZ), 2.3), 'black_concrete')
    for y in (6, 24):
        k.solid((HX - 6, y - 6, HZ - 6, HX + 8, y + 6, HZ + 6), lambda x, q, z: max(math.hypot(q - y, z - HZ) - 5.4 + 0.25 * max(0, x - HX), HX - 3 - x, x - HX - 5), [lambda x, q, z: 'gray_concrete' if x == HX + 5 and (q + z) % 2 else 'black_concrete'], 'air')
    k.air(HX + 5, 3, HZ - 1, HX + 5, 6, HZ + 1).fill(HX, 2, HZ - 2, HX + 3, 2, HZ + 2, 'gray_wool').fill(HX + 6, 1, HZ - 1, HX + 7, 1, HZ + 1, 'gray_wool')
    k.set(HX + 1, 3, HZ - 3, 'barrel[facing=south]').set(HX + 1, 3, HZ + 3, LAMP).bed(HX, 3, HZ - 1, 'south', 'gray')
    cord = smooth([(HX - 1, 28, HZ), (HX - 1, 33, HZ), (HX - 1, 38, HZ - 1), (HX + 1, 41, HZ - 5), (HX + 4, 42, HZ - 10), (TX0, 42, 20)], 14)
    for i, q in enumerate(cord):
        for w in (-1, 0, 1):
            if q[1] > 38.5:
                k.set(q[0], q[1], q[2] + w, 'black_wool' if (i // 3) % 2 else 'gray_wool').set(q[0], q[1] - 1, q[2] + w * 0.5, 'black_wool')
            else:
                k.set(q[0] + w * 0.6, q[1], q[2], 'black_wool' if (i // 3) % 2 else 'gray_wool')
    for q in cord:
        if q[1] > 38.5:
            for w in (-1, 0, 1):
                k.air(round(q[0]), round(q[1]) + 1, round(q[2]) + w, round(q[0]), round(q[1]) + 3, round(q[2]) + w)
    k.air(TX0, 43, 19, TX0, 45, 21)
    for y in range(1, 41):
        k.set(HX - 4, y, HZ, 'black_wool' if k.empty(HX - 4, y, HZ) else k.name(HX - 4, y, HZ))
    k.air(HX - 4, 1, HZ + 1, HX - 4, 43, HZ + 1).ladder(HX - 4, HZ + 1, 1, 40, 'south', None)
    k.fill(HX - 4, 40, HZ - 1, HX - 1, 40, HZ, 'black_wool').fill(HX - 3, 40, HZ + 1, HX - 1, 40, HZ + 1, 'black_wool').air(HX - 4, 41, HZ - 2, HX - 1, 43, HZ + 1)

    # the shelf with the directories. There is one name in them
    k.fill(46, 24, 30, 54, 24, 49, 'spruce_planks').fill(46, 23, 32, 54, 23, 32, 'iron_block').fill(46, 23, 46, 54, 23, 46, 'iron_block')
    for i, (y, cover) in enumerate(((25, 'yellow_concrete'), (29, 'light_blue_concrete'))):
        k.fill(47 + i, y, 32, 53, y + 3, 40 - i, WHITE).fill(47 + i, y, 32, 53, y, 40 - i, cover).fill(47 + i, y + 3, 32, 53, y + 3, 40 - i, cover).fill(53, y, 32, 53, y + 3, 40 - i, cover)
    for x in range(46, 54):
        for h in range(7):
            for z in (42 + h // 2, 49 - h // 2):
                k.set(x, 25 + h, z, 'red_concrete' if h == 6 or x in (46, 53) else 'red_wool')
    k.fill(46, 31, 45, 53, 31, 46, 'red_concrete').set(52, 25, 45, 'barrel[facing=west]').set(52, 25, 46, LAMP)
    k.fill(54, 1, 44, 54, 24, 44, RED).ladder(53, 44, 1, 24, 'west', 'red_concrete').air(53, 25, 43, 53, 26, 45)

    # up the pipe to the roof, where the line comes in
    k.fill(40, 58, Z0 + 2, 40, H + 1, Z0 + 2, 'iron_block').ladder(40, Z0 + 3, 58, H + 1, 'south', 'iron_block').air(40, H + 2, Z0 + 3, 40, H + 4, Z0 + 3)
    for y in (62, 68, 74):
        k.fill(39, y, Z0 + 2, 41, y, Z0 + 2, 'light_gray_concrete')
    k.disc(MID, H + 1, 34, 5.4, 'iron_block').disc(MID, H + 1, 34, 4.2, 'sea_lantern')
    F = H + 2
    for x in range(22, 52, 6):
        k.fill(x, F, Z1 - 4, x + 3, F, Z1 - 4, 'polished_blackstone').fill(x, F + 1, Z1 - 3, x + 3, F + 3, Z1 - 3, 'black_concrete').fill(x, F, Z1 - 3, x + 3, F, Z1 - 3, 'black_concrete')
        for u in range(4):
            k.set(x + u, F + 1 + u % 3, Z1 - 3, 'redstone_lamp[lit=true]' if u % 2 else 'note_block')
        k.chair(x + 1, F, Z1 - 6, 'south', 'spruce_stairs')
        k.line((x + 1, F + 4, Z1 - 3), (MID, F + 6, Z0 + 3), 'black_wool')
    k.fill(MID, F + 6, Z0 - 2, MID, F + 6, Z0 + 3, 'black_wool').set(MID, F + 6, Z0 - 3, 'light_blue_stained_glass').set(MID, F + 7, Z0 - 3, 'light_blue_stained_glass')
    k.loot(24, F, 18, 'east').set(24, F, 20, 'barrel[facing=up]').set(24, F + 1, 20, LAMP).bed(48, F, 18, 'east', 'red').bed(48, F, 21, 'east', 'white').set(49, F, 19, 'barrel[facing=up]').set(49, F + 1, 19, LAMP).set(44, F, 16, 'smoker[facing=south]').set(45, F, 16, 'crafting_table')
    k.note(27, F, 19, 'The Exchange', 'We put the call through every morning. It is answered and nobody says who it is.',
           'They ask how far off we are. We say two miles. They say they will put the kettle on.', facing='east')

    # what has been dropped, and what grows there
    k.disc(42, 1, 40, 5.4, 'gold_block').disc(42, 1, 40, 4.2, 'raw_gold_block').disc(33, 1, 45, 4.4, 'waxed_copper_block')
    k.solid((44, 1, 14, 54, 16, 20), lambda x, y, z: max(math.hypot(x - 48, y - 6.4) - 5.6, abs(z - 16 - (6 - y) * 0.2) - 0.8), ['iron_block'], 'iron_block')
    k.note(31, 1, 47, 'Instructions', '1. Lift the receiver. 2. Insert a coin. 3. Ask for the village. There is only the one.',
           'It rings for a long time. Everybody there can hear it. They say it must be for next door.', facing='south')
    k.lawn(GRASS, lambda x, z: max(abs(x - 35.5) / 37, abs(z - 35.5) / 37), edge=5)
    weeds(k)
    for x, z in ((6, 62), (66, 8), (8, 8)):
        k.lamp(x, 1, z, 4, 'dark_oak_fence')
    k.finish(ground=GRASS)


# the flat tyre

def flat_tyre(c):
    k = Giant(c.build('welcome_flat_tyre', (110, 92, 92), 'a wheel as high as a church, two miles short of the village with the nail still in it. The car has been taken away and the jack holds up what is left of the axle. Its nuts lie in the hub cap where one puts them so as not to lose them, and those who were in it have moved into the tyre. The nail is the way in'))
    seed(k, 'puncture')
    CX, CY, CZ, RM, W = 46, 41, 36, 33.5, 11.5
    RUBBER, DEEP, STEEL, CHROME = 'gray_concrete', 'black_concrete', 'red_concrete', 'iron_block'
    # the road it stands beside
    for x in range(110):
        for z in range(20, 64):
            wave = 1.4 * math.sin(x * 0.21) + 0.9 * math.sin(x * 0.57 + 2)
            if 22 + wave < z < 62 + wave * 0.6:
                k.set(x, 0, z, WHITE if z in (58, 59) and x % 14 < 9 else {TAR: 9, 'gray_concrete': 1} if z < 60 else HARD)

    # the tyre
    def tyre(x, y, z, less=0.0):
        w = W + max(0, 18 - y) * 0.36
        return (((abs(math.hypot(x - CX, y - CY) - RM) / 11.5) ** 3 + (abs(z - CZ) / w) ** 3) ** (1 / 3) - 1) * 11.5 + less

    top_, wide = pixels('ENNISBURY')
    low_, wide_ = pixels('TWO MILES')

    def words(x, y):
        """Whether a cell of the side belongs to what stands on it, read all the way round."""
        a, v = math.atan2(y - CY, x - CX), math.hypot(x - CX, y - CY) - 36
        for lit, long_, mid in ((top_, wide, math.pi / 2), (low_, wide_, -math.pi / 2)):
            u = ((mid - a + math.pi) % TAU - math.pi) * 36
            if (math.floor(u / 2 + long_ / 2), 4 - math.floor((v + 5) / 2)) in lit:
                return True
        return False
    for x in range(CX - 46, CX + 47):
        for y in range(1, 88):
            r = math.hypot(x - CX, y - CY)
            if not 21 < r < 46:
                continue
            for z in range(CZ - 18, CZ + 19):
                s = tyre(x, y, z)
                if s > 0:
                    continue
                a = math.atan2(y - CY, x - CX)
                groove = r > 42.4 and ((a * 45 + abs(z - CZ) * 1.1) % 6.4 < 1.7 or z == CZ)
                if s > -1:
                    white = 24.4 < r < 28.6 or words(x, y) if z > CZ + 4 else 24.4 < r < 28.6
                    k.set(x, y, z, 'air' if groove and y > 1 else WHITE if white and abs(z - CZ) > 4 else RUBBER)
                elif s > -2.2:
                    k.set(x, y, z, DEEP)
                elif s > -3.2:
                    k.set(x, y, z, 'brown_terracotta' if a * 45 % 6 < 1.2 else 'light_gray_terracotta')
                else:
                    k.set(x, y, z, 'air')

    # the wheel in it, red with a row of slots, and the drum behind it
    FRONT, BACK_ = CZ + 5, CZ - 8
    for x in range(CX - 23, CX + 24):
        for y in range(CY - 23, CY + 24):
            r, a = math.hypot(x - CX, y - CY), math.atan2(y - CY, x - CX)
            if r > 22.6:
                continue
            for z in range(CZ - 10, CZ + 11):
                if r > 20.4:
                    k.set(x, y, z, 'light_gray_concrete' if abs(z - CZ) > 8 else STEEL)
                    continue
                dish = FRONT + (4 if r < 7 else 3 if r < 9 else 0 if r < 17.5 else 1)
                slot = 14.2 < r < 17.4 and (a / TAU * 9) % 1 > 0.42
                if z == dish or z == dish - 1:
                    k.set(x, y, z, 'air' if slot else CHROME if r < 3 else STEEL)
                elif z in (BACK_, BACK_ - 1):
                    k.set(x, y, z, 'light_gray_concrete' if r > 15 and round(a * 12) % 2 else 'gray_concrete' if r > 15 else CHROME)
                elif BACK_ < z < dish - 1:
                    k.set(x, y, z, 'air')
    for i in range(5):
        a = TAU * i / 5 + 0.3
        x, y = CX + 10.6 * math.cos(a), CY + 10.6 * math.sin(a)
        k.lump((CX - 14, CY - 14, FRONT, CX + 14, CY + 14, FRONT + 6), lambda u, v, w: max(math.hypot(u - x, v - y) - (2.4 if i == 1 else 1.1), abs(w - FRONT - 2) - 3), CHROME)

    # the nail, all of it that did not go in
    NX, NY = 104, 1
    for i in range(-2, 34):
        for u in range(-3, 4):
            for v in range(-3, 4):
                x, y, z = NX - i, NY + i + u, CZ + v
                if math.hypot(u / math.sqrt(2), v) <= 2.4 and i < 24:
                    k.set(x, y, z, CHROME if (i + u) % 5 else 'light_gray_concrete')

    # floors in it. Up the left side by the stairs, along the top, and down the right side by the ladders
    def room(x, y, z, less=3.2):
        return tyre(x, y, z, less) <= 0

    PLANK = {'spruce_planks': 6, 'stripped_spruce_wood[axis=z]': 1}
    for x in range(CX - 44, CX + 45):
        for z in range(CZ - 18, CZ + 19):
            if room(x, 3, z, 2.4):
                k.set(x, 2, z, RUBBER if (x + z) % 9 else 'gray_terracotta')
            for y in (11, 21, 31, 41, 51, 61):
                if abs(x - CX) > (17 if y == 11 else 0) and room(x, y, z, 2.4):
                    k.set(x, y, z, 'orange_concrete' if y == 31 and x > CX else PLANK)
            if room(x, 71, z, 2.4):
                k.set(x, 71, z, WHITE if z == CZ and (x - CX) % 9 < 5 else TAR if abs(z - CZ) < 6 else PLANK)
    for s_, way in ((-1, 'west'), (1, 'east')):
        k.flight(CX + s_ * 9, 3, CZ + 5 * s_ - 1 + (1 if s_ > 0 else 0), way, 9, 4, 'spruce_stairs')
    turn_ = 1
    for y, x in ((11, CX - 30), (21, CX - 36), (31, CX - 40), (41, CX - 35), (51, CX - 31), (61, CX - 28)):
        k.flight(x + 3 if turn_ > 0 else x, y + 1, CZ - 5 * turn_, 'south' if turn_ > 0 else 'north', 10, 4, 'spruce_stairs')
        turn_ = -turn_
    k.flight(CX + 27, 12, CZ - 5, 'south', 10, 4, 'spruce_stairs')

    def down(x, z, y0, y1, s_=1):
        """A ladder on a post of its own from one floor down to the next."""
        k.fill(x, y0 + 1, z - s_, x, y1 + 1, z - s_, 'stripped_spruce_wood').air(x, y0 + 1, z, x, y1 + 3, z).ladder(x, z, y0 + 1, y1, 'south' if s_ > 0 else 'north')
    down(CX + 25, CZ - 6, 61, 71)
    down(CX + 33, CZ + 6, 51, 61, -1)
    down(CX + 37, CZ - 6, 41, 51)
    down(CX + 29, CZ + 6, 31, 41, -1)

    # The nail comes in here, and what is left of its point comes up through the next floor.
    k.air(NX - 24, 26, CZ - 1, NX - 15, 30, CZ + 1)
    for i in range(-2, 24):
        for v in (-1, 0, 1):
            k.air(NX - i, NY + i + 3, CZ + v, NX - i, NY + i + 6, CZ + v).set(NX - i, NY + i + 2, CZ + v, 'polished_andesite_stairs[facing=west]')
    for i in range(24, 33):
        r = 2.4 if i < 27 else 2.4 - (i - 26) * 0.32
        for u in range(-3, 4):
            for v in range(-3, 4):
                if math.hypot(u / math.sqrt(2), v) <= r and (NY + i + u <= 26 or i > 27):
                    k.set(NX - i, NY + i + u, CZ + v, CHROME if (i + u) % 5 else 'light_gray_concrete')
    k.air(NX - 27, 27, CZ - 1, NX - 24, 29, CZ + 1)
    k.fill(NX - 25, 22, CZ + 2, NX - 25, 26, CZ + 2, CHROME).air(NX - 25, 22, CZ + 3, NX - 25, 29, CZ + 3).ladder(NX - 25, CZ + 3, 22, 26, 'south')
    for x, y, z in cells((NX - 4, 1, CZ - 7, NX + 5, 8, CZ + 7), lambda x, y, z: max(abs((-(x - NX) + (y - NY)) / math.sqrt(2) + 2) - 1, math.hypot(((x - NX) + (y - NY)) / math.sqrt(2), z - CZ) - 6) <= 0):
        if abs(z - CZ) > 1 or y < NY + 2 - (x - NX):
            k.set(x, y, z, CHROME)
    for x in (CX + 26, CX + 27, CX + 28):
        for z in (CZ - 9, CZ - 8, CZ - 7):
            k.set(x, 31, z, 'waxed_copper_grate')

    # the hub: one round hall with a gallery, and the axle for a back door
    k.air(CX - 26, 42, CZ - 1, CX - 19, 44, CZ + 1).fill(CX - 26, 41, CZ - 1, CX - 19, 41, CZ + 1, PLANK)
    for x in range(CX - 20, CX + 21):
        for z in range(BACK_ + 1, FRONT - 1):
            for y in (29, 41):
                if math.hypot(x - CX, y - CY) < 20.4 and (y == 29 or abs(x - CX) > 8 or z > CZ):
                    k.set(x, y, z, PLANK)
        if abs(x - CX) < 9 and k.name(x, 42, CZ) in ('', 'air'):
            k.set(x, 42, CZ, 'iron_bars')
    k.lump((CX - 6, CY - 6, CZ - 24, CX + 6, CY + 6, BACK_ - 1), lambda x, y, z: math.hypot(x - CX, y - CY) - 4.6, 'light_gray_concrete')
    k.hollow((CX - 6, CY - 6, CZ - 24, CX + 6, CY + 6, BACK_), lambda x, y, z: math.hypot(x - CX, y - CY) - 3.2)
    k.fill(CX - 1, CY - 3, CZ - 24, CX + 1, CY - 3, CZ, CHROME).air(CX - 1, CY - 2, BACK_ - 1, CX + 1, CY, BACK_)
    k.fill(CX - 1, CY - 2, CZ, CX + 1, CY - 2, CZ, 'spruce_stairs[facing=south]').fill(CX - 1, CY - 1, CZ + 1, CX + 1, CY - 1, CZ + 1, 'spruce_stairs[facing=south]')
    k.air(CX - 1, CY - 1, CZ, CX + 1, CY + 2, CZ).air(CX - 1, CY, CZ + 1, CX + 1, CY + 2, CZ + 1)
    down(CX + 13, CZ - 3, 29, 41)

    # the jack that still holds it up. One goes up in it, along the axle and in at the back of the wheel
    JX, JZ, PAINT = CX, CZ - 20, 'orange_concrete'
    for y in range(1, 37):
        r = 10 if y < 4 else 8 if y < 24 else 6.5 if y < 26 else 3.4 if y < 35 else 5.2
        for x in range(JX - 11, JX + 12):
            for z in range(JZ - 11, JZ + 12):
                d = math.hypot(x - JX, z - JZ)
                if d <= r + 0.2:
                    wall = d > r - 1 or y in (1, 24, 25, 35, 36)
                    k.set(x, y, z, 'air' if not wall else 'gray_concrete' if y < 4 else DEEP if y in (12, 13, 19, 20) else PAINT if y < 26 else CHROME)
    for x in range(JX - 9, JX + 10):
        for z in range(JZ - 9, JZ + 10):
            if math.hypot(x - JX, z - JZ) < 8:
                k.set(x, 1, z, PLANK)
    k.air(JX - 10, 2, JZ - 1, JX - 6, 4, JZ + 1).fill(JX - 11, 1, JZ - 1, JX - 11, 1, JZ + 1, 'gray_concrete')
    k.air(JX, 2, JZ - 2, JX, CY + 1, JZ - 2).ladder(JX, JZ - 2, 2, CY - 3, 'south', CHROME)
    k.air(JX - 1, CY - 2, CZ - 24, JX + 1, CY, CZ - 20)
    k.lump((0, 1, JZ - 4, JX - 6, 30, JZ + 4), lambda x, y, z: rod((x, y, z), (JX - 8, 9, JZ), (4, 24, JZ - 2), 1.5), 'gray_concrete')
    k.lump((0, 1, JZ - 5, 12, 30, JZ + 4), lambda x, y, z: rod((x, y, z), (12, 21, JZ - 1), (3, 24.5, JZ - 2), 2.3), DEEP)
    k.bed(JX + 4, 2, JZ - 3, 'north', 'orange').set(JX + 5, 2, JZ - 1, 'barrel[facing=up]').set(JX + 5, 3, JZ - 1, LAMP).set(JX - 3, 2, JZ + 5, 'crafting_table').set(JX - 1, 2, JZ + 5, 'anvil[facing=east]').set(JX - 4, 2, JZ - 4, 'cauldron')
    k.loot(JX + 5, 2, JZ + 2, 'west', kind='barrel')

    # its triangle, set up behind it so that nobody runs into it
    TX, TZ, TALL = 92, 8, 38
    for y in range(3, TALL + 3):
        for x in range(TX - 24, TX + 18):
            m = TX - 3
            half = (TALL + 3 - y) * 0.56
            u = abs(x - m)
            if u > half:
                continue
            edge = half - u < 5.6 or y < 8
            white = half - u < 7.4 or y < 10
            if edge or white:
                k.set(x, y, TZ, 'red_concrete' if edge else WHITE).set(x, y, TZ + 1, 'red_concrete' if edge else WHITE).set(x, y, TZ + 2, 'red_terracotta')
    k.fill(TX - 20, 1, TZ - 3, TX - 17, 2, TZ + 5, 'gray_concrete').fill(TX + 11, 1, TZ - 3, TX + 14, 2, TZ + 5, 'gray_concrete')

    # the hub cap with the nuts in it. It has rained
    HX, HZ = 23, 76
    for x in range(HX - 17, HX + 18):
        for z in range(HZ - 15, HZ + 16):
            d = math.hypot(x - HX, z - HZ)
            if d < 15.4:
                k.set(x, 1, z, CHROME if d > 11 or d < 3 else 'light_gray_concrete')
                if d > 13:
                    k.fill(x, 2, z, x, 3 if d > 14.2 else 2, z, CHROME)
                else:
                    k.set(x, 2, z, 'water')

    def nut(x0, y0, z0, way, r=5.0, long_=8):
        """A nut one can go through. way is the way its hole runs."""
        for a in range(-6, 7):
            for b in range(-6, 7):
                six = max(abs(a), abs(a) * 0.5 + abs(b) * 0.866)
                if six > r:
                    continue
                for n in range(long_):
                    p = {'y': (x0 + a, y0 + n, z0 + b), 'x': (x0 + n, y0 + 5 + b, z0 + a), 'z': (x0 + b, y0 + 5 + a, z0 + n)}[way]
                    hole = math.hypot(a, b) < 3.3
                    if not 0 <= p[2] < 92:
                        continue
                    k.set(*p, 'air' if hole else 'light_gray_concrete' if math.hypot(a, b) < 4 or n in (0, long_ - 1) and six > r - 1 else CHROME)
    nut(HX - 7, 1, HZ - 5, 'y')
    nut(HX + 1, 1, HZ + 4, 'x')
    nut(HX + 5, 1, HZ - 12, 'z')
    # One stands and has a door, two lie down and are open at both ends.
    k.disc(HX - 7, 1, HZ - 5, 3.2, PLANK).disc(HX - 7, 2, HZ - 5, 3.2, PLANK).air(HX - 8, 3, HZ - 2, HX - 6, 5, HZ + 1)
    k.bed(HX - 8, 3, HZ - 6, 'north', 'light_blue').set(HX - 6, 3, HZ - 7, 'barrel[facing=up]').set(HX - 6, 4, HZ - 7, LAMP).loot(HX - 9, 3, HZ - 5, 'east', kind='barrel')
    k.fill(HX + 1, 3, HZ + 3, HX + 8, 3, HZ + 5, PLANK).bed(HX + 5, 4, HZ + 4, 'east', 'white').set(HX + 3, 4, HZ + 5, 'barrel[facing=up]').set(HX + 3, 5, HZ + 5, LAMP)
    k.fill(HX + 4, 3, HZ - 12, HX + 6, 3, HZ - 5, PLANK).bed(HX + 6, 4, HZ - 8, 'north', 'gray').set(HX + 4, 4, HZ - 8, 'barrel[facing=up]').set(HX + 4, 5, HZ - 8, LAMP)
    k.fill(HX + 16, 1, HZ - 1, HX + 16, 2, HZ + 1, 'smooth_stone').fill(HX + 17, 1, HZ - 1, HX + 17, 1, HZ + 1, 'smooth_stone')

    # the brace to undo the nuts with, and the tin that has everything in it to mend a tyre but the air
    for a, b in (((55, 2, 77), (85, 2, 73)), ((69, 3, 62), (73, 3, 90))):
        k.lump((50, 1, 58, 90, 7, 91), lambda x, y, z: rod((x, y, z), a, b, 1.5), 'gray_concrete')
        for p, q in ((a, b), (b, a)):
            e = [p[i] + (q[i] - p[i]) * 0.13 for i in range(3)]
            k.lump((48, 1, 56, 92, 7, 91), lambda x, y, z: rod((x, y, z), p, e, 2.7), 'light_gray_concrete').hollow((48, 2, 56, 92, 7, 91), lambda x, y, z: rod((x, y, z), p, [p[i] - (q[i] - p[i]) * 0.1 for i in range(3)], 1.5))
    AX, AZ = 96, 68
    for x in range(AX - 2, AX + 12):
        for z in range(AZ - 3, AZ + 20):
            for y in range(1, 10):
                rim = min(x - AX + 2, AX + 11 - x, z - AZ + 3, AZ + 19 - z)
                corner = (x in (AX - 2, AX + 11)) and z in (AZ - 3, AZ + 19)
                if corner:
                    continue
                if y == 1:
                    k.set(x, y, z, 'light_gray_concrete')
                elif rim == 0:
                    k.set(x, y, z, 'red_concrete' if y in (2, 9) else 'yellow_concrete')
    letters(k, 'PATCH', AX - 2, 8, AZ + 8, 'west', 'black_concrete')
    for y in range(10, 25):
        for z in range(AZ - 3, AZ + 20):
            x = AX + 11 + (y - 10) // 7
            k.set(x, y, z, 'red_concrete' if y == 24 or z in (AZ - 3, AZ + 19) or y == 10 else 'yellow_concrete')
    k.air(AX - 2, 2, AZ + 15, AX - 2, 4, AZ + 17).fill(AX - 3, 1, AZ + 15, AX - 3, 1, AZ + 17, 'smooth_stone_slab')
    for y, x, z, r in ((2, AX + 7, AZ + 1, 3), (3, AX + 6, AZ + 1, 3), (4, AX + 7, AZ + 2, 3), (5, AX + 7, AZ + 1, 3)):
        k.disc(x, y, z, r, 'black_concrete').disc(x, y, z, r - 1.2, 'orange_concrete')
    k.lump((AX - 1, 2, AZ + 4, AX + 10, 7, AZ + 18), lambda x, y, z: rod((x, y, z), (AX + 7, 4, AZ + 7), (AX + 7, 4, AZ + 15), 2.3), WHITE).lump((AX + 3, 2, AZ + 14, AX + 11, 7, AZ + 19), lambda x, y, z: rod((x, y, z), (AX + 7, 4, AZ + 16), (AX + 7, 4, AZ + 17), 1.3), 'red_concrete')
    k.fill(AX - 1, 6, AZ - 2, AX + 2, 6, AZ + 8, 'smooth_sandstone').fill(AX + 2, 2, AZ - 2, AX + 2, 5, AZ - 2, 'white_wool').fill(AX + 2, 2, AZ + 8, AX + 2, 5, AZ + 8, 'white_wool')
    k.bed(AX, 2, AZ, 'north', 'orange').set(AX + 1, 2, AZ - 1, 'barrel[facing=up]').set(AX + 1, 3, AZ - 1, LAMP).loot(AX - 1, 2, AZ + 5, 'east', kind='barrel')

    # who lives in the tyre
    for a in range(48):
        x, z = CX + 2 + 7.2 * math.cos(TAU * a / 48), CZ + 5.6 * math.sin(TAU * a / 48)
        k.ball(x, 4, z, 1.9, 'orange_concrete' if a in (4, 5, 6, 7) else 'gray_wool')
    k.fill(CX - 4, 3, CZ - 3, CX + 8, 3, CZ + 3, 'orange_wool').bed(CX - 2, 4, CZ - 2, 'west', 'light_gray').bed(CX - 2, 4, CZ + 2, 'west', 'cyan').bed(CX + 6, 4, CZ - 2, 'east', 'yellow').bed(CX + 6, 4, CZ + 2, 'east', 'red').set(CX + 2, 4, CZ, 'barrel[facing=up]').set(CX + 2, 5, CZ, LAMP)
    k.set(CX - 19, 3, CZ - 5, 'barrel[facing=up]').set(CX - 19, 4, CZ - 5, LAMP).set(CX - 21, 3, CZ - 6, 'brown_wool').set(CX + 17, 3, CZ - 6, 'barrel[facing=up]').set(CX + 17, 4, CZ - 6, LAMP).set(CX + 15, 3, CZ - 6, 'crafting_table')
    y = 22
    k.set(CX - 18, y, CZ - 6, 'smoker[facing=west]').set(CX - 18, y, CZ - 5, 'smoker[facing=west]').set(CX - 18, y, CZ - 4, 'crafting_table').set(CX - 18, y, CZ - 3, 'water_cauldron[level=3]').table(CX - 24, y, CZ + 3, 4, 2, 'spruce', ('cake', 'flower_pot', LAMP), 'spruce_stairs')
    k.set(CX - 26, y, CZ - 7, 'barrel[facing=up]').set(CX - 25, y, CZ - 7, 'barrel[facing=south]').set(CX - 25, y + 1, CZ - 7, LAMP)
    y = 32
    for i, colour in enumerate(('red', 'lime', 'light_blue', 'yellow', 'white')):
        k.bed(CX - 28, y, CZ - 7 + i * 3, 'east', colour).set(CX - 27, y, CZ - 6 + i * 3, 'barrel[facing=up]' if i % 2 else 'brown_wool')
    k.set(CX - 27, y + 1, CZ - 3, LAMP).set(CX - 27, y + 1, CZ + 3, LAMP)
    y = 42
    k.bench(CX - 31, y, CZ - 6, 'south', 4).bench(CX - 28, y, CZ + 6, 'north', 4).set(CX - 27, y, CZ - 6, 'barrel[facing=up]').set(CX - 27, y + 1, CZ - 6, LAMP)
    y = 52
    for x, z, w, h, d, stuff, band in ((-27, -7, 4, 3, 2, 'brown_wool', 'brown_terracotta'), (-27, -4, 3, 2, 2, 'red_terracotta', 'yellow_terracotta'), (-27, 2, 4, 4, 2, 'blue_terracotta', 'light_gray_terracotta'), (-26, 5, 3, 2, 3, 'green_terracotta', 'brown_terracotta'), (-26, -7, 2, 5, 2, 'orange_terracotta', 'brown_terracotta')):
        k.fill(CX + x, y, CZ + z, CX + x + w - 1, y + h - 1, CZ + z + d - 1, stuff).fill(CX + x + 1, y, CZ + z, CX + x + 1, y + h - 1, CZ + z + d - 1, band)
    k.set(CX - 27, 55, CZ - 7, LAMP).set(CX - 25, 56, CZ + 2, LAMP)
    y = 62
    k.set(CX - 16, y, CZ - 6, 'cartography_table').table(CX - 22, y, CZ - 1, 4, 3, 'spruce', (LAMP, 'flower_pot')).shelves(CX - 22, y, CZ - 7, 'south', 6, 3).shelves(CX - 17, y, CZ + 7, 'north', 6, 2)
    # The road under the roof.
    y = 72
    for x, colour in ((-20, 'white'), (-8, 'orange'), (6, 'white'), (17, 'orange')):
        k.fill(CX + x, y, CZ - 7, CX + x, y, CZ - 7, 'dirt').set(CX + x, y + 1, CZ - 7, 'potted_dandelion' if colour == 'orange' else 'potted_oxeye_daisy')
    k.bench(CX - 14, y, CZ - 7, 'south', 3).bench(CX + 12, y, CZ - 7, 'south', 3).set(CX - 17, y, CZ + 7, 'spruce_fence').set(CX - 17, y + 1, CZ + 7, 'spruce_fence').set(CX - 17, y + 2, CZ + 7, LAMP).set(CX + 9, y, CZ + 7, 'spruce_fence').set(CX + 9, y + 1, CZ + 7, 'spruce_fence').set(CX + 9, y + 2, CZ + 7, LAMP)
    k.fill(CX + 14, y, CZ + 7, CX + 14, y + 4, CZ + 7, 'dark_oak_fence').fill(CX + 12, y + 3, CZ + 6, CX + 17, y + 4, CZ + 6, SIGN)
    k.fill(CX - 1, y, CZ - 4, CX + 3, y, CZ - 2, 'red_concrete').fill(CX - 1, y + 1, CZ - 4, CX + 3, y + 1, CZ - 2, 'glass').fill(CX - 1, y + 2, CZ - 4, CX + 3, y + 2, CZ - 2, 'red_concrete')
    k.fill(CX - 1, 86, CZ + 1, CX + 5, 86, CZ + 3, RUBBER).bench(CX + 1, 87, CZ + 2, 'south', 3).set(CX, 87, CZ + 2, 'barrel[facing=up]').set(CX, 88, CZ + 2, LAMP)
    k.fill(CX - 4, 72, CZ + 6, CX - 4, 87, CZ + 6, 'stripped_spruce_wood').air(CX - 4, 72, CZ + 5, CX - 4, 90, CZ + 5).ladder(CX - 4, CZ + 5, 72, 86, 'north', RUBBER)
    # Down the other side.
    y = 62
    k.fill(CX + 16, y, CZ - 7, CX + 21, y, CZ - 6, 'grass_block').fill(CX + 16, y, CZ + 3, CX + 27, y, CZ + 4, 'grass_block')
    for i in range(12):
        k.set(CX + 16 + i, y + 1, CZ + 3 + i % 2, WEEDS[i % 5])
    for i in range(6):
        k.set(CX + 16 + i, y + 1, CZ - 7 + i % 2, WEEDS[(i + 2) % 5])
    k.set(CX + 22, y, CZ - 7, 'composter').set(CX + 23, y, CZ - 7, 'barrel[facing=up]').set(CX + 23, y + 1, CZ - 7, LAMP)
    y = 52
    k.shelves(CX + 25, y, CZ - 7, 'south', 7, 3).table(CX + 28, y, CZ - 1, 3, 2, 'spruce', (LAMP,), 'spruce_stairs').bed(CX + 38, y, CZ + 3, 'east', 'green')
    y = 42
    for i, (x, z) in enumerate(((31, -5), (31, -6), (32, -5), (37, 5), (36, 5), (37, 4), (37, 5))):
        k.disc(CX + x, y + (i if i < 3 else i - 3), CZ + z, 2.4, 'orange_concrete' if i % 2 else 'black_wool')
    k.set(CX + 32, y + 3, CZ - 5, LAMP).set(CX + 37, y + 4, CZ + 5, LAMP).set(CX + 40, y, CZ + 2, 'loom[facing=west]').set(CX + 40, y, CZ + 1, 'crafting_table')
    y = 32
    k.loot(CX + 38, y, CZ - 1, 'west').set(CX + 38, y, CZ - 2, 'barrel[facing=up]').set(CX + 38, y + 1, CZ - 2, LAMP).bed(CX + 37, y, CZ + 3, 'east', 'orange')
    k.note(CX + 38, y, CZ + 1, 'Next Door', 'The nail comes up through the floor in here. Through the grating one can look down at the way in.\\nIt is one floor down. It is two miles by the stairs.', facing='west')
    # Where the nail comes in, and the hub.
    k.note(CX + 30, 22, CZ + 5, 'Flat', 'It went at two miles. We all heard it go.\\nIt is still going. Put your hand to the wall.', facing='north')
    k.set(CX + 34, 22, CZ - 5, 'barrel[facing=up]').set(CX + 34, 23, CZ - 5, LAMP).set(CX + 32, 22, CZ - 6, 'brown_wool').set(CX + 19, 22, CZ + 5, 'barrel[facing=up]').set(CX + 19, 23, CZ + 5, LAMP)
    k.note(CX + 25, 72, CZ + 3, 'Two Miles', 'Twenty seven times up this road and twenty seven times back is two miles. I walk it every day before breakfast.\\nI have been to Ennisbury and home again and I have not left the tyre.', facing='west')
    y = 30
    k.table(CX - 6, y, CZ - 4, 5, 2, 'spruce', (LAMP, 'cake'), 'spruce_stairs').fill(CX - 14, y, CZ - 1, CX - 10, y, CZ - 1, 'dark_oak_planks').set(CX - 14, y + 1, CZ - 1, LAMP).set(CX - 12, y, CZ - 6, 'barrel[facing=south]').set(CX - 11, y, CZ - 6, 'barrel[facing=south]').set(CX - 13, y, CZ - 6, 'smoker[facing=south]')
    k.note(CX + 5, y, CZ - 6, 'Handbook, Page One', 'In case of a flat. 1. Loosen the nuts. 2. Raise the car. 3. Walk. It is two miles.', facing='south')
    k.loot(CX + 15, 42, CZ - 6, 'south', kind='barrel').set(CX - 14, 42, CZ - 6, 'barrel[facing=up]').set(CX - 14, 43, CZ - 6, LAMP).set(CX + 11, 42, CZ - 6, 'barrel[facing=up]').set(CX + 11, 43, CZ - 6, LAMP)
    for i in range(40):
        a = TAU * i / 40
        k.set(CX - 9 + 4.4 * math.cos(a), 51 + 4.4 * math.sin(a), BACK_ + 1, DEEP)
    k.fill(CX - 13, 51, BACK_ + 1, CX - 5, 51, BACK_ + 1, 'gray_concrete').fill(CX - 9, 47, BACK_ + 1, CX - 9, 51, BACK_ + 1, 'gray_concrete')
    # The valve. There is a cap on it and it makes no difference.
    k.lump((CX - 24, CY - 24, FRONT, CX + 24, CY + 24, FRONT + 12), lambda x, y, z: rod((x, y, z), (CX + 14, CY - 14.5, FRONT + 5), (CX + 10.4, CY - 10.8, FRONT + 8), 1.0), DEEP).ball(CX + 10, CY - 10, FRONT + 8, 1.3, 'gold_block')
    k.lawn(GRASS, lambda x, z: max(abs(x - 54.5) / 56, abs(z - 45.5) / 47), edge=5)
    weeds(k, 0.07)
    k.finish(ground=GRASS)
