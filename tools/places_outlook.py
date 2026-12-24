"""The places of Outlook Fine, copy A8.

The thought they all belong to: the forecast was for everybody, so the day was laid on for everybody. The void counted the day and not the people, so there is one of each thing, one ice cream, one
paddling pool, one hamper, one stick of rock, and each is large enough for all who would come. Nobody came. Nothing has been used and it is still early. What belongs to any other weather has been
taken away, and where it was there is a space.

  outlook_bandstand       the instruments came and the band did not, so the bandstand is built of them: a drum to stand on, trumpets for pillars and a cymbal for a roof
  outlook_ice_cream_van   the one ice cream, dropped on its head on the day it was served. The cone is a tower with a stair in it and the van still stands beside it
  outlook_lido            the paddling pool with its palm, its duck and the pump that blew it up. One goes in by the hose
  outlook_rock            the stick of rock, broken in two. The word in it goes right through and is a set of passages
  outlook_forecast_kiosk  the slip that said fine, as high as a house, on a board with a pin one can stand in. The man who read it left his umbrella and that is the way up
  outlook_empty_station   a weather house. She is out and his end of the beam is empty
  outlook_post            the hamper, with the camp between a bottle, an apple and half a sandwich
  outlook_map_room        the studio: the map for a floor, tomorrow for a wall, a camera one can climb into and the signs for rain stacked round the back. The Presenter's
"""

import math

import numpy as np

from craft import DIRS  # noqa: F401
from places_forms import letters, pixels, stand_on, winding  # noqa: F401
from places_local import helix
from places_titan import CHAIN, HANGING, LANTERN, TAU, Pose, Titan, bar, bend, chain_of, cube, cutout, egg, fuse, hoop, lathe, noise, rod  # noqa: F401

SAND, CHALK, CONTOUR, DECK = 'cc:bright_sand', 'cc:fair_chalk', 'cc:contour_stone', 'cc:deck_plank'
BEACH = {SAND: 6, 'sandstone': 1}
WHITE, INK = 'white_concrete', 'blue_concrete'
BLUES = 'light_blue_concrete', 'light_blue_wool'


def draw(c):
    for place in (bandstand, ice_cream_van, lido, stick_of_rock, forecast_kiosk, empty_station, post, map_room):
        place(c)


def around(k, axis, reach, y0, y1, first, turns, wide, slab, full=None, under=None, clear=3, rail=None):
    """A stair of half steps up the inside of something round that need not stand straight. axis(y) gives the middle of it at a height and reach(y) how far its wall is from there. The stair is wide
    blocks broad, begins at the angle first (in turns, 0 is east and a quarter is south) and winds turns(y) turns for every block it rises. Returns where it comes out: x, y, z."""
    done, h, a = {}, 0, first
    last = None
    while y0 + h / 2 <= y1:
        y = y0 + h / 2
        r, (cx, cz) = reach(y), axis(y)
        nxt = a + turns(y) / 2
        for i in range(24):
            q = (a + (nxt - a) * i / 24) * TAU
            for w in np.arange(0, wide, 0.4):
                x, z = round(cx + math.cos(q) * (r - w)), round(cz + math.sin(q) * (r - w))
                if all((x, z, h - j) not in done for j in (1, 2)):
                    done[x, z, h] = w
        last = round(cx + math.cos(nxt * TAU) * (r - wide / 2)), y, round(cz + math.sin(nxt * TAU) * (r - wide / 2))
        a, h = nxt, h + 1
    for x, z, h in done:
        y = math.floor(y0 + h / 2)
        k.air(x, y + 1, z, x, y + clear, z)
    for (x, z, h), w in done.items():
        y = math.floor(y0 + h / 2)
        half = (y0 + h / 2) % 1 >= 0.5
        k.set(x, y, z, full if half and full else '%s[type=%s]' % (slab, 'top' if half else 'bottom'))
        if under and half:
            k.soft(x, y - 1, z, under)
        if rail and w > wide - 0.6 and h % 4 == 1:
            k.set(x, y + 1, z, rail)
    return last


# the bandstand

def _brass(x, y, z, up):
    return 'yellow_concrete' if up else 'yellow_terracotta'


def _trumpet(k, x, z, y, h, turn):
    """A trumpet that stands on its bell: the horn, the tube that goes down and comes back up, three valves and the cup somebody would have blown into. turn is where the loop is."""
    ox, oz = math.cos(turn), math.sin(turn)
    a, b = y + 6, y + h - 5

    def rule(p):
        q = p[0] - x, p[1] - y, p[2] - z
        d = lathe(q, [(0, 4.7), (0.9, 4.6), (2, 3.3), (3.5, 2.3), (6, 1.6), (10, 1.25), (h - 2, 1.05), (h - 1.5, 1.8), (h, 2.0)])
        far = [(x + ox * u, v, z + oz * u) for u, v in ((0.0, b), (1.2, b + 1.6), (3.2, b + 1.6), (4.4, b), (4.4, a), (3.2, a - 1.6), (1.2, a - 1.4), (0, a))]
        return np.minimum(d, chain_of(p, far, 1.0))
    k.body((x - 6, y, z - 6, x + 6, y + h, z + 6), rule, lambda i, j, m: 'yellow_terracotta' if (i - x) * 0.8 - (m - z) * 0.6 < -1.1 or j == y else 'yellow_concrete')
    for n in range(3):
        v = (a + b) // 2 - 4 + n * 4
        k.line((x + ox * 1.6, v, z + oz * 1.6), (x + ox * 3.4, v, z + oz * 3.4), 'iron_block')
        k.set(round(x + ox * 2.3 - oz * 1.1), v, round(z + oz * 2.3 + ox * 1.1), 'iron_block').set(round(x + ox * 2.3 + oz * 1.1), v, round(z + oz * 2.3 - ox * 1.1), 'iron_block')
    return k


def bandstand(c):
    k = Titan(c.build('outlook_bandstand', (76, 78, 86), 'the bandstand, laid on for a concert at three. The instruments were delivered and the band was never booked, so somebody built it of what there was: '
                      'a drum to stand on, trumpets for pillars and a cymbal for a roof'))
    cx, cz, skin = 37, 33, 13
    k.disc(cx, 0, cz, 29, {'grass_block': 6, SAND: 2}).disc(cx, 0, cz, 25, 'smooth_sandstone')
    # The drum. Its cord goes up and down between the hoops as it does on every toy one.
    def shell(x, y, z):
        a = (math.atan2(z - cz, x - cx) / TAU * 14) % 1
        v = 3 + 7 * abs(a - 0.5) * 2
        if y in (1, 2, 11, 12):
            return 'yellow_concrete' if y in (2, 11) and abs(a - 0.5) < 0.07 or y in (1, 12) and False else WHITE
        if abs(y - v) < 0.9:
            return WHITE
        return 'brown_terracotta' if abs(y - v) < 2 and (a < 0.09 or a > 0.91) else {'red_concrete': 6, 'red_wool': 1}
    drum = k.body((cx - 27, 1, cz - 27, cx + 27, 13, cz + 27), lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - np.where((p[1] < 2.5) | (p[1] > 10.5), 25.4, 24.4), p[1] - 12), [shell, 'oak_planks'], fill='oak_planks')
    k.room((cx - 25, 1, cz - 25, cx + 25, 11, cz + 25), lambda p: np.hypot(p[0] - cx, p[2] - cz) - 22.4, floor='spruce_planks', wall='stripped_oak_wood[axis=y]')
    for x in range(cx - 25, cx + 26):
        for z in range(cz - 25, cz + 26):
            d = math.hypot(x - cx, z - cz)
            if d <= 23.5:
                k.set(x, 12, z, 'calcite' if d > 8.5 or 6.4 < d <= 7.4 else 'white_wool')
    # Eight pillars. The black one is a clarinet and it is hollow.
    ring = 19
    for n in range(8):
        a = (n + 0.5) / 8 * TAU
        x, z = round(cx + math.cos(a) * ring), round(cz + math.sin(a) * ring)
        if n == 5:
            continue
        _trumpet(k, x, z, skin, 27, a + TAU / 4)
    a = 5.5 / 8 * TAU
    px, pz = round(cx + math.cos(a) * ring), round(cz + math.sin(a) * ring)
    # The cymbal, turned on a lathe, and the dome in its middle.
    plate = lambda p: np.maximum(np.abs(p[1] - np.interp(np.hypot(p[0] - cx, p[2] - cz), [0, 7, 9, 28, 30], [48.5, 45.5, 44, 41, 40.4])) - 0.95, np.hypot(p[0] - cx, p[2] - cz) - 29.4)  # noqa: E731

    def rings(x, y, z):
        d = math.hypot(x - cx, z - cz)
        return 'yellow_terracotta' if round(d) % 4 == 0 or d > 28.6 else 'yellow_concrete'
    k.body((cx - 31, 38, cz - 31, cx + 31, 47, cz + 31), plate, rings, slab=None)
    dome = lambda grow: lambda p: egg((p[0] - cx, np.maximum(0, p[1] - 44), p[2] - cz), 8.4 - grow, 9 - grow, 8.4 - grow)  # noqa: E731
    k.body((cx - 9, 43, cz - 9, cx + 9, 54, cz + 9), dome(0), lambda x, y, z: 'yellow_terracotta' if y in (45, 50) else 'yellow_concrete')
    k.fill(cx - 7, 44, cz - 7, cx + 7, 44, cz + 7, 'yellow_terracotta')
    k.room((cx - 8, 45, cz - 8, cx + 8, 53, cz + 8), dome(1.4), floor=DECK)
    # The clarinet goes through the plate and lets people out on it.
    k.body((px - 6, skin, pz - 6, px + 6, 49, pz + 6), lambda p: lathe((p[0] - px, p[1] - skin, p[2] - pz), [(0, 5.4), (1, 5.2), (4, 3.7), (34, 3.5), (34.1, 4.1), (36, 4.1)]), lambda x, y, z: 'light_gray_concrete' if y in (17, 26, 35, 47, 48) else 'black_concrete')
    k.spiral(px, pz, skin, 43, 'polished_blackstone', 'polished_blackstone_wall')
    k.air(px - 2, 44, pz - 2, px + 2, 47, pz + 2).set(px, 45, pz, LANTERN)

    k.pierce(px + 2, skin, pz, 'east', 2, 3).pierce(px, 44, pz + 2, 'south', 2, 3)
    for y, side in ((20, 'east'), (23, 'north'), (29, 'west'), (32, 'east'), (38, 'north')):
        k.pierce(px + DIRS[side][0] * 3, y, pz + DIRS[side][1] * 3, side, 1, 2, 'iron_bars')
    for y in range(18, 43, 4):
        x, z = px + 4, pz + (1 if y % 8 else -1)
        k.set(x, y, z, 'iron_block')
    k.pierce(cx, 45, cz + 6, 'south', 3, 3).pierce(cx - 6, 46, cz, 'west', 3, 2, 'glass_pane').pierce(cx + 6, 46, cz, 'east', 3, 2, 'glass_pane')
    # The baton that would have begun it.
    k.lump((cx - 6, 50, cz - 6, cx + 16, 77, cz + 6), lambda p: bar(p, (cx, 52, cz), (cx + 9, 76, cz), 0.8), WHITE)
    k.lump((cx - 6, 50, cz - 6, cx + 16, 77, cz + 6), lambda p: egg((p[0] - cx - 0.7, p[1] - 54.6, p[2] - cz), 2.2, 3.6, 2.2), 'smooth_sandstone')
    # On the skin: the desk with the only tune, the chairs and what was to be played on them.
    k.disc(cx, skin, cz + 1, 3.2, 'dark_oak_slab[type=bottom]').fill(cx - 1, skin, cz, cx + 1, skin, cz + 1, 'dark_oak_planks')
    k.fill(cx, skin, cz - 9, cx, skin + 7, cz - 9, 'light_gray_concrete').fill(cx - 2, skin, cz - 9, cx + 2, skin, cz - 9, 'light_gray_concrete').fill(cx, skin, cz - 11, cx, skin, cz - 7, 'light_gray_concrete')
    for j in range(11):
        k.fill(cx - 8, skin + 7 + j, cz - 9 - j // 4, cx + 8, skin + 7 + j, cz - 9 - j // 4, 'light_gray_concrete' if j in (2, 4, 6, 8) or j == 0 else WHITE)
    for i, j in ((-6, 3), (-5, 3), (-3, 5), (-2, 5), (0, 7), (1, 7), (3, 5), (4, 5), (6, 2), (7, 2)):
        k.set(cx + i, skin + 7 + j, cz - 9 - j // 4, 'black_concrete')
        if i in (-5, -2, 1, 4, 7) and j < 8:
            k.fill(cx + i, skin + 7 + j, cz - 9 - j // 4, cx + i, skin + 7 + j, cz - 9 - j // 4, 'black_concrete').set(cx + i, skin + 8 + j, cz - 9 - (j + 1) // 4, 'black_concrete').set(cx + i, skin + 9 + j, cz - 9 - (j + 2) // 4, 'black_concrete')
    k.note(cx, skin + 1, cz, 'Programme', 'Three o clock. The Fine Weather Overture. Four minutes.\nThree fifteen. Interval. Three nineteen. The Fine Weather Overture.',
           'The band has been delayed. We apologise for any inconvenience. The chairs are the right way round. Please do not stand.', facing='north')
    for n, x in enumerate(range(cx - 12, cx + 13, 3)):
        for z, off in ((cz + 7, 0), (cz + 11, 1)):
            if abs(x + off - cx) < 14:
                k.chair(x + off, skin, z, 'north', 'birch_stairs')
    for x, z, what in ((-11, -3, 'note_block'), (11, -3, 'note_block'), (-13, 0, 'bell[attachment=floor,facing=east]'), (13, 0, 'decorated_pot[facing=west]'), (-9, 2, 'jukebox')):
        k.set(cx + x, skin, cz + z, what)
    k.stand(cx - 4, skin, cz + 3, yaw=180, look='deckchair')
    for n in range(8):
        a = n / 8 * TAU
        x, z = round(cx + math.cos(a) * 13), round(cz + math.sin(a) * 13)
        k.fill(x, 37, z, x, 42, z, CHAIN).set(x, 36, z, HANGING)
    # A stick lies against the rim and is the way up for whoever is steady. The other lies where it rolled.
    k.lump((38, 0, 50, 75, 16, 84), lambda p: bar(p, (47, 11.2, 54), (64, 1.4, 77), 1.7), 'stripped_birch_log[axis=z]')
    k.lump((38, 0, 50, 75, 16, 84), lambda p: egg((p[0] - 65.2, p[1] - 2.2, p[2] - 78.6), 3.2, 2.7, 3.2), 'stripped_birch_wood[axis=y]')
    k.trail([(64, 3, 77), (47, 13, 54.5), (45, 13, 51)], 2, 'birch_slab', full='birch_planks')
    k.flight(66, 1, 81, 'north', 2, 2, 'birch_stairs')
    k.lump((2, 0, 56, 40, 8, 84), lambda p: bar(p, (6, 1.9, 62), (36, 1.9, 76), 1.7), 'stripped_birch_log[axis=x]')
    k.lump((2, 0, 56, 42, 8, 84), lambda p: egg((p[0] - 37.6, p[1] - 2.2, p[2] - 76.8), 3.2, 2.7, 3.2), 'stripped_birch_wood[axis=y]')
    # Inside the drum: the air hole is the door, and everything the band would have needed is here.
    for r, what in ((3.6, 'yellow_concrete'), (2.4, 'air')):
        for x in range(-4, 5):
            for y in range(-3, 4):
                if math.hypot(x, y) <= r:
                    k.fill(cx + x, 3 + y, cz + 22, cx + x, 3 + y, cz + 25 + (r > 3 and cz + 26 < 60), what) if 3 + y > 0 else None
    k.fill(cx - 2, 0, cz + 22, cx + 2, 0, cz + 27, 'smooth_sandstone').air(cx - 1, 1, cz + 22, cx + 1, 5, cz + 27)
    k.air(cx, 1, cz - 25, cx + 1, 2, cz - 22)
    for half in ('lower', 'upper'):
        k.set(cx, 1 + (half == 'upper'), cz - 24, 'oak_door[facing=south,half=%s,hinge=right,open=false]' % half).set(cx + 1, 1 + (half == 'upper'), cz - 24, 'oak_door[facing=south,half=%s,hinge=left,open=false]' % half)
    for n in range(6):
        a = (n + 0.5) / 6 * TAU
        x, z = round(cx + math.cos(a) * 12), round(cz + math.sin(a) * 12)
        k.fill(x, 1, z, x, 11, z, 'stripped_oak_log[axis=y]').set(x, 10, z + 1, 'oak_fence').set(x, 9, z + 1, HANGING)
    for x in range(cx - 20, cx + 21, 2):
        half = int(math.sqrt(max(0, 22 ** 2 - (x - cx) ** 2)))
        k.fill(x, 11, cz - half, x, 11, cz + half, 'iron_chain[axis=z]') if x % 4 == 1 else None
    # Eight coats on a rail, eight hats over them.
    k.fill(cx - 19, 4, cz - 7, cx - 19, 4, cz + 7, 'oak_fence').fill(cx - 19, 1, cz - 8, cx - 19, 4, cz - 8, 'oak_log[axis=y]').fill(cx - 19, 1, cz + 8, cx - 19, 4, cz + 8, 'oak_log[axis=y]')
    for n in range(7):
        z = cz - 6 + n * 2
        k.fill(cx - 19, 2, z, cx - 19, 3, z, 'red_wool').set(cx - 19, 5, z, 'black_carpet' if n % 3 else 'white_carpet')
    # Cases in the size the instruments have for people.
    k.crates(cx + 15, 1, cz - 8, 9, ('barrel[facing=up]', 'barrel[facing=west]', 'dark_oak_planks', 'note_block'), 3).loot(cx + 17, 1, cz + 3, 'west', kind='barrel')
    k.table(cx - 3, 1, cz - 5, 6, 3, 'spruce', ('flower_pot', 'candle[candles=2,lit=true]', 'white_carpet', 'cake'), chairs='spruce_stairs').rug(cx - 4, cz + 3, cx + 4, cz + 8, 1, 'red', 'yellow')
    k.note(cx + 14, 1, cz + 9, 'Eight Hats', 'Eight coats, red. Eight hats. Eight chairs up top and eight more in case.', 'Seven trumpets and a clarinet. We ordered eight of everything and one of them is always a clarinet.\nIt is empty. You can walk up it.', facing='west')
    # Under the dome of the cymbal the conductor has been waiting to come down.
    k.bed(cx - 4, 45, cz - 4, 'north', 'red').set(cx - 5, 45, cz - 3, 'spruce_slab[type=top]').set(cx - 5, 46, cz - 3, 'candle[candles=3,lit=true]').desk(cx - 1, 45, cz - 6, 'south', 3, 'dark_oak').loot(cx + 5, 45, cz - 3, 'west').set(cx + 5, 45, cz - 2, 'barrel[facing=up]').set(cx + 5, 46, cz - 2, 'potted_red_tulip')
    k.rug(cx - 1, cz - 1, cx + 2, cz + 2, 45, 'red').set(cx, 52, cz, 'iron_chain[axis=y]').set(cx, 51, cz, HANGING).note(cx + 4, 45, cz + 2, 'The Conductor', 'I will come down when they are ready. From here I would hear them tune.', 'It is a very good roof. When a gull walks on it I can hold the note for a minute and a half.', facing='west')
    return k.finish(want=10, level=15, ground=BEACH)


# the ice cream and its van

VANILLA, BERRY, SAUCE = {'white_wool': 4, 'snow_block': 2, WHITE: 1}, {'pink_wool': 5, 'pink_concrete': 1}, {'red_concrete': 4, 'red_wool': 1}
BISCUIT, RIDGE = {'stripped_oak_wood[axis=y]': 5, 'oak_planks': 2}, {'orange_terracotta': 4, 'spruce_planks': 1}
FLAKE = {'brown_terracotta': 4, 'brown_concrete': 2, 'dark_oak_planks': 1}


def _van(k, x, z):
    """The van in the size people have: white below, blue above, a hatch to the south and its bill of fare on the side. x, z is its west and north corner, thirteen long and six deep."""
    k.fill(x, 2, z, x + 12, 4, z + 5, WHITE).fill(x, 5, z, x + 12, 7, z + 5, 'light_blue_concrete').fill(x, 4, z, x + 12, 4, z + 5, 'yellow_concrete').fill(x + 1, 8, z, x + 12, 8, z + 5, WHITE)
    k.fill(x, 8, z + 1, x, 8, z + 4, WHITE).air(x + 1, 3, z + 1, x + 11, 7, z + 4).fill(x + 1, 2, z + 1, x + 11, 2, z + 4, 'polished_andesite')
    for a in (x + 2, x + 9):
        for b, side in ((z, 'north'), (z + 5, 'south')):
            k.fill(a, 1, b, a + 1, 2, b, 'black_concrete')
    k.fill(x, 5, z + 1, x, 6, z + 4, 'light_blue_stained_glass').fill(x + 1, 5, z, x + 2, 6, z, 'light_blue_stained_glass').fill(x + 1, 5, z + 5, x + 2, 6, z + 5, 'light_blue_stained_glass')
    k.set(x - 1, 2, z + 1, 'smooth_stone_slab[type=bottom]').fill(x - 1, 2, z + 1, x - 1, 2, z + 4, 'smooth_quartz_slab[type=top]').set(x, 3, z + 1, 'ochre_froglight[axis=x]').set(x, 3, z + 4, 'ochre_froglight[axis=x]')
    # The hatch with its counter and its awning, and the door behind.
    k.air(x + 5, 5, z + 5, x + 9, 6, z + 5).fill(x + 5, 4, z + 6, x + 9, 4, z + 6, 'smooth_quartz_slab[type=top]')
    for i in range(7):
        k.set(x + 4 + i, 7, z + 6, ('red_wool', 'white_wool')[i % 2]).set(x + 4 + i, 7, z + 7, ('crimson_slab[type=bottom]', 'smooth_quartz_slab[type=bottom]')[i % 2])
    k.air(x + 12, 3, z + 2, x + 12, 5, z + 3)
    k.set(x + 13, 2, z + 2, 'smooth_quartz_slab[type=bottom]').set(x + 13, 2, z + 3, 'smooth_quartz_slab[type=bottom]').set(x + 13, 1, z + 2, 'smooth_quartz').set(x + 13, 1, z + 3, 'smooth_quartz').set(x + 14, 1, z + 2, 'smooth_quartz_slab[type=bottom]').set(x + 14, 1, z + 3, 'smooth_quartz_slab[type=bottom]')
    # A cone on the roof, as the vans had, and the horns of the chimes.
    k.fill(x + 7, 9, z + 2, x + 7, 10, z + 2, 'stripped_oak_wood[axis=y]').disc(x + 7, 11, z + 2, 1, 'oak_planks').disc(x + 7, 12, z + 2, 1.5, 'pink_wool').disc(x + 7, 13, z + 2, 1, 'white_wool').set(x + 7, 14, z + 2, 'red_wool')
    k.set(x + 2, 9, z + 2, 'bell[attachment=floor,facing=west]').set(x + 10, 9, z + 3, 'note_block')
    k.fill(x + 3, 3, z + 1, x + 6, 3, z + 1, 'smooth_quartz').set(x + 3, 4, z + 1, 'cauldron').set(x + 5, 4, z + 1, 'decorated_pot[facing=south]').set(x + 6, 4, z + 1, 'snow_block').fill(x + 9, 3, z + 1, x + 10, 4, z + 1, 'iron_block')
    k.chair(x + 1, 3, z + 3, 'west', 'smooth_quartz_stairs').set(x + 8, 7, z + 2, HANGING)
    return k


def ice_cream_van(c):
    k = Titan(c.build('outlook_ice_cream_van', (92, 82, 80), 'the ice cream, one for everybody, dropped on its head in the first minute it was served. The cone is as high as a church tower and what was in it has not melted, '
                      'because nobody has told it the time. The van that sold it stands beside it with its hatch up'))
    cx, cz = 50, 36
    cone = Pose((cx, 11, cz), pitch=-7, roll=9)
    wide = lambda v: np.interp(v, [0, 6, 7, 58, 64], [18.2, 18.6, 16.6, 3.8, 2.6])  # noqa: E731

    def net(q):
        s = np.arctan2(q[0], q[2]) * wide(q[1])
        return np.minimum((s + q[1]) % 9.6, (s - q[1]) % 9.6) < 1.5

    def cones(p):
        q = cone.into(p)
        ribs = np.where(q[1] < 7, np.where(np.abs((np.arctan2(q[2], q[0]) / TAU * 34) % 1 - 0.5) < 0.24, 0.9, 0.0), np.where(net(q), 0.9, 0.0))
        return np.maximum(np.hypot(q[0], q[2]) - wide(q[1]) - ribs, np.maximum(-1.5 - q[1], q[1] - 56 + 1.6 * np.sin(np.arctan2(q[2], q[0]) * 4)))

    def baked(x, y, z):
        q = tuple(np.float64(v) for v in cone.into((x, y, z)))
        return RIDGE if q[1] >= 7 and net(q) or q[1] < 7 and q[1] > 5.4 else BISCUIT
    # What was in it: a scoop with the cone on top, one that rolled away and the puddle under both.
    def scoop(p):
        x, y, z = p
        a = np.arctan2(z - cz, x - cx)
        d = egg((x - cx, y - 3, z - cz), 23, 15, 22) + 0.9 * np.sin(a * 9 + y * 0.5) + 0.7 * np.sin(y * 1.1 + a * 5)
        rim = np.hypot(x - cx, z - cz) - 27 - 4.5 * np.sin(a * 3 + 1) - 3 * np.sin(a * 5 + 2.2)
        return fuse(d, np.maximum(rim, np.abs(y - 1.2) - 1.3), 2.5)

    def dressed(x, y, z):
        a = math.atan2(z - cz, x - cx)
        if y > 3 and y < 17 and math.sin(a * 11) > 0.55 + (14 - y) * 0.05 * (1 + math.sin(a * 4)):
            return SAUCE
        if k.rng.random() < 0.035 and y > 3:
            return ('yellow_concrete', 'light_blue_concrete', 'lime_concrete', 'orange_concrete', 'magenta_concrete')[k.rng.randrange(5)]
        return VANILLA
    body = k.body((cx - 40, 0, cz - 36, cx + 40, 20, cz + 40), scoop, dressed, fill=VANILLA)
    far = lambda p, r: egg((p[0] - 17, p[1] - 8.4, p[2] - 30), 13.4 - r, 11.4 - r, 13.4 - r) + 0.8 * np.sin(np.arctan2(p[2] - 30, p[0] - 17) * 8 + p[1] * 0.7) * (r == 0)  # noqa: E731
    second = k.body((2, 0, 14, 34, 22, 46), lambda p: far(p, 0), lambda x, y, z: BERRY if k.rng.random() > 0.05 else ('red_concrete', 'magenta_wool')[k.rng.randrange(2)], fill=BERRY)
    k.lump((2, 0, 14, 40, 3, 50), lambda p: np.maximum(np.hypot(p[0] - 19, p[2] - 31) - 15.5 - 2.4 * np.sin(np.arctan2(p[2] - 31, p[0] - 19) * 5), p[1] - 1.4), BERRY, soft=True)
    k.body((cx - 32, 8, cz - 32, cx + 32, 76, cz + 32), cones, [baked, 'oak_planks'], fill='oak_planks')
    # The flake: chocolate in folds, and the shortest way up.
    a, b = (84, 2.2, 62), (56, 19, 44)
    k.lump((44, 0, 34, 91, 28, 70), lambda p: bar(p, a, b, 3.7) + 0.5 * np.sin(np.arctan2(p[2] - 53 + (p[0] - 70) * 0.4, p[1] - 10) * 7), FLAKE)
    k.trail([(85, 3.5, 62.6), (80, 7, 59.6), (60, 19, 46.6), (57, 20, 44)], 3, 'dark_oak_slab', full='brown_concrete')
    k.flight(89, 1, 64, 'west', 3, 3, 'dark_oak_stairs', under='brown_concrete')
    # The hall somebody dug in the scoop, and its two ways in.
    hall = k.room((cx - 18, 1, cz - 17, cx + 18, 13, cz + 17), lambda p: egg((p[0] - cx, p[1] - 0.6, p[2] - cz), 14.5, 10.6, 13.5), floor={'snow_block': 4, 'light_blue_wool': 1}, wall={'snow_block': 3, 'white_wool': 3, 'light_blue_wool': 1})
    k.air(cx - 2, 1, cz + 10, cx + 1, 4, cz + 38).air(cx - 1, 5, cz + 10, cx, 5, cz + 38).fill(cx - 2, 0, cz + 10, cx + 1, 0, cz + 38, {'snow_block': 4, 'light_blue_wool': 1})
    k.trail([(cx - 10, 1, cz - 4), (cx - 20, 1, cz - 7), (cx - 34, 1, cz - 7)], 3, 'smooth_quartz_slab', full='snow_block', clear=4)
    # Up inside the cone.
    middle = lambda y: tuple(cone.out(0, (y - 11) / 0.98, 0)[i] for i in (0, 2))  # noqa: E731
    clear = lambda v: np.interp(v, [-2, 7, 58, 64], [14.2, 14.2, 2.2, 1.2])  # noqa: E731
    k.hole((cx - 20, 9, cz - 20, cx + 24, 80, cz + 20), lambda p: (lambda q: np.maximum(np.hypot(q[0], q[2]) - clear(q[1]), -3.5 - q[1]))(cone.into(p)))
    x, y, z = around(k, middle, lambda y: float(clear(y - 11)) + 0.2, 1, 59, 0.3, lambda y: 2.05 / TAU / max(3.4, float(clear(y - 11)) - 1.2), 3, 'oak_slab', full='stripped_oak_wood[axis=y]')
    # The end is off. Whoever had the bite left a floor in it one can sit on.
    mx, mz = middle(60)
    k.hole((cx - 4, 60, cz - 20, cx + 24, 80, cz + 10), lambda p: (lambda q: np.hypot(q[0], q[2]) - 4.3)(cone.into(p)))
    for i in range(-5, 6):
        for j in range(-5, 6):
            if math.hypot(i, j) <= 4.7 and math.hypot(mx + i - x, mz + j - z) > 2.4:
                k.set(round(mx + i), 59, round(mz + j), 'stripped_oak_wood[axis=y]')
    ox, oz = round(2 * mx - x), round(2 * mz - z)
    k.loot(ox, 60, oz, 'south').set(ox + 1, 60, oz, 'oak_slab[type=top]').set(ox + 1, 61, oz, LANTERN)
    k.note(ox, 60, oz + 2, 'One Bite', 'Somebody had one bite of it. You can count the teeth.', 'It was dropped at two minutes past six and it has been two minutes past six for the ice cream ever since.\nThe view is lovely. There is nobody in it.', facing='south')
    # Light on the stair, and slits in the pattern to look out by.
    for n, v in enumerate(range(12, 48, 6)):
        q = n * 2.4
        r = float(wide(v)) + 1
        a, b_, d = cone.out(math.cos(q) * (r - 3), v, math.sin(q) * (r - 3))
        way = ('east', 'south', 'west', 'north')[round((q % TAU) / TAU * 4) % 4]
        k.pierce(round(a), round(b_), round(d), way, 1, 3, 'glass_pane', back=1, far=9)
    # In the hall: benches cut from what it is, and the cold store.
    for i in range(5):
        a = (i + 0.4) / 5 * TAU
        k.set(round(cx + math.cos(a) * 9), 1, round(cz + math.sin(a) * 9), 'smooth_quartz')
        k.set(round(cx + math.cos(a) * 9), 2, round(cz + math.sin(a) * 9), ('pearlescent_froglight[axis=y]', LANTERN)[i % 2])
    k.table(cx - 3, 1, cz - 1, 3, 3, 'birch', ('cake', 'candle[candles=2,lit=true]', 'pink_carpet'), chairs='birch_stairs')
    k.fill(cx + 3, 1, cz - 9, cx + 7, 1, cz - 9, 'light_gray_concrete').set(cx + 4, 2, cz - 9, 'pink_wool').set(cx + 5, 2, cz - 9, 'white_wool').set(cx + 6, 2, cz - 9, 'lime_wool').loot(cx + 8, 1, cz - 7, 'west', kind='barrel')
    k.note(cx + 2, 1, cz + 5, 'Flavours', 'Vanilla. Vanilla with sauce. The other one.\nHundreds and thousands: four hundred and eleven. We counted.', 'It does not melt. We put a thermometer in it and the thermometer said fine.', facing='south')
    # Somebody lives in the other one.
    home = k.room((5, 1, 18, 29, 12, 42), lambda p: egg((p[0] - 17, p[1] - 1, p[2] - 30), 9.4, 8.2, 9.4), floor={'pink_wool': 5, 'pink_concrete': 1}, wall='pink_wool', roof='pink_wool')
    assert home.has(17, 2, 30)
    k.trail([(cx - 12, 1, cz - 6), (cx - 26, 1, cz - 6), (20, 1, 30)], 3, 'smooth_quartz_slab', full='pink_concrete', clear=4)
    k.air(16, 1, 38, 18, 4, 50).fill(16, 0, 38, 18, 0, 50, 'pink_concrete')
    k.bed(12, 1, 26, 'north', 'white').set(11, 1, 26, 'cherry_slab[type=top]').set(11, 2, 26, 'candle[candles=3,lit=true]').rug(15, 28, 19, 32, 1, 'white', 'magenta').shelves(17, 1, 22, 'south', 3, 2).chair(22, 1, 27, 'south', 'cherry_stairs').table(21, 1, 29, 2, 2, 'cherry', ('flower_pot', 'white_carpet'))
    k.set(13, 1, 35, 'barrel[facing=up]').set(13, 2, 35, 'potted_pink_tulip').fill(17, 7, 30, 17, 9, 30, CHAIN).set(17, 6, 30, 'pearlescent_froglight[axis=y]')
    k.pierce(17, 3, 22, 'north', 3, 3, 'pink_stained_glass', back=1).pierce(9, 3, 30, 'west', 3, 3, 'pink_stained_glass', back=1)
    # The van, and a queue of rope that goes four times to and fro and has nobody in it.
    _van(k, 10, 58)
    k.loot(20, 3, 61, 'north', kind='barrel').note(15, 3, 62, 'Chimes', 'Fitted by the owner. One tune, set to repeat. The switch is on the unit and the unit is not here.', 'One cone sold today, large. It was for everybody.\nWe do not do refunds on dropped ones.', facing='north')
    for i in range(4):
        z = 67 + i * 3
        for x in range(6, 31, 4):
            k.set(x, 1, z, 'birch_fence').set(x, 2, z, 'birch_fence')
            if x < 30 and not (i % 2 and x == 6) and not (i % 2 == 0 and x == 26 and i):
                k.fill(x + 1, 2, z, x + 3, 2, z, 'iron_chain[axis=x]')
    return k.finish(ground=BEACH)


# the lido

RUBBER = {'yellow_concrete': 7, 'yellow_wool': 1}


def lido(c):
    k = Titan(c.build('outlook_lido', (104, 52, 88), 'the paddling pool, one for the whole town, blown up at six and filled by ten past. The rule was no diving in the shallow end and the rule has held. '
                      'The duck that goes with it has somebody in its head who is on duty'))
    cx, cz, deep = 44, 46, 13
    # Three rings of rubber with air in them. Each is a tunnel for people.
    rings = ((4.6, 36, ('light_blue_concrete', 'light_blue_wool')), (12.2, 35, ('yellow_concrete', 'yellow_wool')), (19.8, 34, ('red_concrete', 'red_wool')))
    k.disc(cx, 0, cz, 40, {'smooth_sandstone': 3, SAND: 2})
    for n, (y, r, (one, two)) in enumerate(rings):
        def skin(i, j, m, one=one, two=two, r=r):
            a = math.atan2(m - cz, i - cx) / TAU * 40 % 1
            return WHITE if n == 2 and int(math.atan2(m - cz, i - cx) / TAU * 24 + 24) % 2 else two if a < 0.12 else one
        k.body((cx - 42, 0, cz - 42, cx + 42, 26, cz + 42), lambda p, y=y, r=r: np.maximum(hoop((p[0] - cx, p[1] - y, p[2] - cz), r, 4.7), 0.6 - p[1]), [skin, 'white_wool'], fill='white_wool')
        k.room((cx - 42, 1, cz - 42, cx + 42, 26, cz + 42), lambda p, y=y, r=r: np.maximum(hoop((p[0] - cx, p[1] - y - 0.2, p[2] - cz), r, 2.7), y - 2.1 - p[1]), floor='white_wool')
    # The bottom has fishes printed on it, and then there is the water nobody has been in.
    k.disc(cx, 1, cz, 33, 'light_blue_concrete')
    for a, d, s in ((0.3, 22, 1), (1.7, 24, -1), (2.9, 20, 1), (3.8, 25, -1), (5.2, 23, 1), (4.5, 12, -1), (0.9, 11, 1), (2.2, 10, -1)):
        x, z = round(cx + math.cos(a) * d), round(cz + math.sin(a) * d)
        for i in range(-4, 5):
            for j in range(-2, 3):
                if (i / 3.2) ** 2 + (j / 1.9) ** 2 <= 1 or i in (-4, -3) and abs(j) == -2 - i + (i == -4) * 0 + 1:
                    k.set(x + i * s, 1, z + j, 'orange_concrete')
        k.set(x + 2 * s, 1, z, 'black_concrete')
        for j in (-1, 0, 1):
            k.set(x - 3 * s, 1, z + j, 'orange_concrete').set(x - 4 * s, 1, z + j * 2, 'orange_concrete')
    inner = lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz) - 33, 0 * p[1])  # noqa: E731
    got = k.mask((cx - 34, 2, cz - 34, cx + 34, deep, cz + 34), inner)
    free = np.zeros(got.m.shape, bool)
    for x, y, z in got.cells():
        if k.empty(x, y, z):
            free[x - got.o[0], y - got.o[1], z - got.o[2]] = True
    # Only what is joined to the middle: behind the inner skin there are rooms.
    gx, gz = np.meshgrid(np.arange(free.shape[0]) + got.o[0] - cx, np.arange(free.shape[2]) + got.o[2] - cz, indexing='ij')
    pool = free & (np.hypot(gx, gz) < 27)[:, None, :]
    while True:
        more = pool.copy()
        for axis in (0, 1, 2):
            for step in (1, -1):
                moved = np.roll(pool, step, axis)
                moved[(slice(None),) * axis + (0 if step == 1 else -1,)] = False
                more |= moved
        more &= free
        if (more == pool).all():
            break
        pool = more
    k.write(got.o, pool, 'water')
    # From ring to ring by ladders against their outer skins, and out by the valve.
    k.fill(cx - 38, 2, cz - 1, cx - 38, 13, cz + 1, 'white_wool').air(cx - 37, 3, cz, cx - 36, 13, cz).fill(cx - 36, 10, cz, cx - 36, 10, cz, 'white_wool').ladder(cx - 37, cz, 3, 11, 'east').air(cx - 36, 3, cz, cx - 36, 6, cz)
    k.fill(cx - 1, 10, cz + 37, cx + 1, 20, cz + 37, 'white_wool').air(cx, 11, cz + 35, cx, 20, cz + 36).fill(cx, 17, cz + 35, cx, 17, cz + 35, 'white_wool').ladder(cx, cz + 36, 11, 18, 'north')
    k.body((cx - 5, 23, cz - 40, cx + 5, 29, cz - 28), lambda p: np.maximum(np.hypot(p[0] - cx, p[2] - cz + 34) - 3.3, np.abs(p[1] - 25.5) - 2.6), WHITE)
    k.fill(cx - 1, 18, cz - 35, cx + 1, 27, cz - 35, WHITE).air(cx, 18, cz - 34, cx, 29, cz - 34).ladder(cx, cz - 34, 18, 27, 'south')
    k.lump((cx + 2, 23, cz - 40, cx + 14, 30, cz - 26), lambda p: bar(p, (cx + 7, 25.4, cz - 33), (cx + 9.4, 26.6, cz - 32.4), 2.6), WHITE).cells()
    k.fill(cx + 4, 26, cz - 34, cx + 6, 26, cz - 34, WHITE)
    # The pump that did it. One goes in at the side and through the hose.
    px, pz = 94, 66
    for i in range(20):
        low, high = 2, 3 + round(i * 0.52)
        for z in range(pz - 7, pz + 8):
            for y in range(low, high + 1):
                edge = abs(z - pz) == 7 - (y % 2 == 0) or i in (18, 19)
                if abs(z - pz) <= 7 - (y % 2 == 0):
                    k.set(84 + i, y, z, 'gray_concrete' if edge else 'air' if 2 < i and y < high else 'gray_concrete')
            k.set(84 + i, 1, z, 'yellow_concrete').set(84 + i, high + 1, z, 'red_concrete')
            if i % 3 == 1 and abs(z - pz) < 6:
                k.set(84 + i, high + 2, z, 'polished_blackstone_slab[type=bottom]')
    k.fill(84, 1, pz - 8, 103, 1, pz - 8, 'yellow_concrete').fill(84, 1, pz + 8, 103, 1, pz + 8, 'yellow_concrete')
    k.air(97, 2, pz + 5, 99, 4, pz + 8).fill(97, 1, pz + 8, 99, 1, pz + 9, 'yellow_concrete').set(98, 5, pz + 7, 'gray_concrete')
    hose = [(p_[0], p_[1], p_[2]) for p_ in bend([(97, 4.2, pz - 4), (97, 4.2, pz - 10), (94, 4.2, 47), (87, 4.4, 44), (79, 4.6, 46)], 5, closed=False)]
    k.body((74, 1, 38, 103, 9, 64), lambda p: np.maximum(chain_of(p, hose, 3.3), 0.6 - p[1]), lambda x, y, z: 'light_gray_concrete' if (x + z) % 3 else 'gray_concrete')
    k.hole((76, 3, 38, 103, 9, 64), lambda p: np.maximum(chain_of(p, hose, 2.0), 2.4 - p[1]))
    k.hole((75, 3, 36, 84, 8, 56), lambda p: np.maximum(hoop((p[0] - cx, p[1] - 4.8, p[2] - cz), 36, 2.7), 2.5 - p[1]))
    k.air(96, 3, pz - 9, 98, 5, pz).fill(96, 2, pz - 7, 98, 2, pz, 'yellow_concrete').fill(76, 2, cz - 1, 80, 2, cz + 1, 'white_wool')
    k.set(100, 2, pz - 3, 'barrel[facing=up]').set(100, 3, pz - 3, LANTERN).set(101, 2, pz - 3, 'barrel[facing=west]').loot(101, 2, pz + 3, 'west', kind='barrel').chair(98, 2, pz + 3, 'west', 'spruce_stairs').set(95, 2, pz + 5, 'crafting_table')
    k.note(99, 2, pz - 4, 'Pumping', 'Four hundred strokes for the bottom one. Then he sat down.', 'It has not lost any. Things only go down over an afternoon, and it is not the afternoon.', facing='west')
    # The duck. Its ring is a passage, its neck a ladder and its head the room of whoever is on duty.
    dx, dz = cx + 2, cz + 1

    def duck(p):
        x, y, z = p[0] - dx, p[1], p[2] - dz
        d = hoop((x, y - 15, z), 12.5, 4.9)
        d = fuse(d, rod((x, y, z), (0, 17, 11.5), (0, 27, 11), 4.6, 4.2), 2.5)
        d = fuse(d, egg((x, y - 32.4, z - 12), 7.4, 7.0, 7.8), 2.0)
        return fuse(d, rod((x, y, z), (0, 17, -14), (0, 22, -19), 3.2, 1.2), 2.0)

    def feather(x, y, z):
        x, z = x - dx, z - dz
        if y > 28 and abs(x) > 4.2 and math.hypot(y - 34, z - 16) < 2.4:
            return WHITE if math.hypot(y - 35, z - 17) < 1.0 else 'black_concrete'
        if y < 25 and z < 8 and abs(x) > 8 and math.hypot((y - 17) * 1.6, z + 1) < 5.6:
            return 'orange_concrete'
        return RUBBER
    k.body((dx - 19, 9, dz - 24, dx + 19, 41, dz + 21), duck, [feather, 'yellow_wool'], fill='yellow_wool')
    k.lump((dx - 6, 26, dz + 16, dx + 6, 34, dz + 28), lambda p: np.minimum(egg((p[0] - dx, p[1] - 31, p[2] - dz - 18.5), 4.4, 1.5, 6.2), egg((p[0] - dx, p[1] - 29.2, p[2] - dz - 18), 3.6, 1.2, 4.6)), 'orange_concrete')
    k.room((dx - 19, 13, dz - 18, dx + 19, 19, dz + 18), lambda p: np.maximum(hoop((p[0] - dx, p[1] - 15.4, p[2] - dz), 12.5, 3.0), 13.6 - p[1]), floor='yellow_wool')
    k.room((dx - 7, 27, dz + 4, dx + 7, 39, dz + 20), lambda p: np.maximum(egg((p[0] - dx, p[1] - 32, p[2] - dz - 12), 5.9, 5.8, 6.2), 28.4 - p[1]), floor='orange_wool')
    k.fill(dx, 14, dz + 13, dx, 28, dz + 13, 'yellow_wool').air(dx, 14, dz + 12, dx, 30, dz + 12).ladder(dx, dz + 12, 14, 28, 'north').set(dx, 28, dz + 13, 'orange_wool')
    k.pierce(dx, 33, dz + 8, 'north', 3, 3, 'glass_pane', back=0)
    for s in (-1, 1):
        k.pierce(dx + s * 5, 33, dz + 16, 'east' if s > 0 else 'west', 3, 3, 'black_stained_glass', back=0)
    # In by the valve on its tail, off the water.
    k.air(dx, 14, dz - 13, dx, 22, dz - 13).fill(dx, 14, dz - 14, dx, 20, dz - 14, 'yellow_wool').ladder(dx, dz - 13, 14, 20, 'south').disc(dx, 20, dz - 13, 2.3, WHITE, 1.2).air(dx, 20, dz - 13, dx, 23, dz - 13).ladder(dx, dz - 13, 14, 20, 'south')
    k.air(dx + 1, 21, dz - 17, dx + 3, 24, dz - 11)
    for y in range(11, 21):
        k.fill(dx + 6, y, dz - 16, dx + 6, y, dz - 16, 'yellow_wool')
    k.air(dx + 5, 13, dz - 18, dx + 7, 23, dz - 18).fill(dx + 5, 9, dz - 17, dx + 7, 19, dz - 17, RUBBER).ladder(dx + 6, dz - 18, 11, 19, 'north').fill(dx + 1, 19, dz - 17, dx + 7, 19, dz - 12, RUBBER).air(dx + 1, 20, dz - 17, dx + 7, 23, dz - 12)
    k.bed(dx - 4, 29, dz + 10, 'south', 'white').set(dx + 4, 29, dz + 10, 'barrel[facing=up]').set(dx + 4, 30, dz + 10, LANTERN).loot(dx + 3, 29, dz + 16, 'north').chair(dx - 1, 29, dz + 15, 'south', 'birch_stairs').set(dx + 1, 29, dz + 17, 'birch_slab[type=top]').set(dx + 1, 30, dz + 17, 'bell[attachment=floor,facing=north]')
    k.set(dx - 3, 29, dz + 15, 'red_wool').fill(dx - 3, 30, dz + 15, dx - 3, 30, dz + 15, 'white_carpet')
    k.note(dx - 2, 29, dz + 8, 'Pool Rules', 'No diving in the shallow end. No running. No bombing. No rain.\nThe last one was added in pen.',
           'Lifeguard on duty. The lifeguard has not been off duty. We have asked him whether he would like a break and he said it is fine.', facing='south')
    # A palm of rubber on the rim. There is a rung in every ring of it.
    tx, tz = cx - 24, cz - 24
    for n in range(5):
        k.body((tx - 6, 23, tz - 6, tx + 6, 48, tz + 6), lambda p, n=n: egg((p[0] - tx, p[1] - 26 - n * 4.4, p[2] - tz), 4.5 - n * 0.2, 2.9, 4.5 - n * 0.2), {'orange_terracotta': 1, 'brown_mushroom_block': 4} if n % 2 else {'packed_mud': 1, 'brown_mushroom_block': 4})
    for n in range(7):
        a = n / 7 * TAU + 0.2
        ux, uz = math.cos(a), math.sin(a)
        arm = [(tx + ux * u, v, tz + uz * u) for u, v in ((1.5, 46), (6, 48.6), (10.5, 47.6), (14, 43.6), (16, 38.6))]
        k.lump((0, 34, 0, tx + 20, 52, tz + 20), lambda p, arm=arm: chain_of(p, arm, 2.3, 1.1), {'lime_concrete': 3, 'green_concrete': 2} if n % 2 else {'lime_concrete': 5, 'lime_wool': 1})
    k.disc(tx, 45, tz, 4.4, 'lime_concrete').disc(tx, 46, tz, 3.4, 'lime_concrete').air(tx - 3, 47, tz - 3, tx + 3, 50, tz + 3)
    for a, b in ((4, 2), (-3, 4), (-2, -5)):
        k.lump((tx - 12, 38, tz - 12, tx + 12, 46, tz + 12), lambda p, a=a, b=b: egg((p[0] - tx - a, p[1] - 42.4, p[2] - tz - b), 2.6, 2.8, 2.6), 'brown_terracotta')
    k.fill(tx, 25, tz - 1, tx, 46, tz - 1, 'brown_mushroom_block').air(tx, 25, tz, tx, 50, tz).ladder(tx, tz, 25, 46, 'south').air(tx, 25, tz + 1, tx, 27, tz + 9).fill(tx, 24, tz + 1, tx, 24, tz + 5, WHITE)
    k.loot(tx - 2, 47, tz, 'east', kind='barrel').set(tx + 2, 47, tz + 1, LANTERN).note(tx + 1, 47, tz - 2, 'Shade', 'This is the shade. It is as large as a table and it is over there.', 'It would move round to us in the afternoon.', facing='south')
    # The slide, from the rim into the deep end.
    k.trail([(cx + 33, 25, cz - 9), (cx + 26, 22, cz - 12), (cx + 18, 17, cz - 17), (cx + 11, 14.5, cz - 22)], 5, 'smooth_quartz_slab', full='pink_concrete', under=('pink_concrete', 1), clear=4)
    k.fill(cx + 26, 2, cz - 13, cx + 27, 20, cz - 12, 'pink_concrete')
    return k.finish(ground=BEACH)


def forecast_kiosk(c):
    k = Titan(c.build('outlook_forecast_kiosk', (98, 90, 62), 'the slip this whole copy was made from, as large as what it promised. It is pinned to a board on the front and says fine. The tunnel opened beside it and took a corner of the board, '
                      'and the man who had stopped to read it left his umbrella, because he had read it'))
    k.ground({'smooth_sandstone': 5, SAND: 3}, lambda x, z: max(abs(x - 47) / 48, abs(z - 32) / 30), 5)
    k.fill(6, 0, 27, 90, 0, 36, DECK)
    # The board on its two posts.
    cork = {'packed_mud': 5, 'brown_mushroom_block': 3, 'terracotta': 1}
    k.fill(12, 8, 17, 78, 68, 23, cork).fill(9, 5, 16, 81, 8, 24, 'spruce_planks').fill(9, 67, 16, 81, 70, 24, 'spruce_planks').fill(9, 5, 16, 12, 70, 24, 'spruce_planks').fill(78, 5, 16, 81, 70, 24, 'spruce_planks')
    for x in (10, 80):
        k.fill(x - 3, 1, 15, x + 3, 74, 21, 'stripped_spruce_log[axis=y]').fill(x - 4, 0, 14, x + 4, 3, 22, 'smooth_stone').fill(x - 4, 75, 14, x + 4, 75, 22, 'spruce_planks').fill(x - 3, 76, 15, x + 3, 76, 21, 'spruce_slab[type=bottom]')
    # The slip. It was pinned up in a hurry, so it hangs a little crooked, and its end has rolled itself up.
    slip = Pose((44, 38, 24.7), roll=-3)
    ink = {}
    for text, u0, v0, size, what in (('OUTLOOK', -13, 9, 1, INK), ('FINE', -15, -4, 2, 'red_concrete'), ('06', -9, -12, 1, INK), ('00', 2, -12, 1, INK)):
        for i, j in pixels(text)[0]:
            for a in range(size):
                for b in range(size):
                    ink[round(u0 + i * size + a), round(v0 + (4 - j) * size + b)] = what
    ink[-1, -11] = ink[-1, -9] = INK
    for u in range(-18, 19):
        ink[u, 7] = 'light_blue_concrete'

    def paper(p):
        u, v, w = slip.into(p)
        flat = np.maximum(np.maximum(np.abs(w) - 0.75, -14 - v), v - 28)
        far = np.hypot(v + 14, w - 7.6)
        roll = np.where((v < -14) | ((w > 7.6) & (v < -9.5 + 0.8 * np.sin(u * 1.3))), np.abs(far - 7.6) - 0.8, 1.0)
        level = np.where((far < 7.6) & (v < -18.4), -1.0, 1.0)
        return np.maximum(np.minimum(np.minimum(flat, roll), level), np.abs(u) - 22)
    k.body((18, 8, 20, 70, 68, 44), paper, lambda x, y, z: ink.get((x - 44, y - 38 - round((x - 44) * 0.052)), WHITE) if slip.into((x, y, z))[2] < 2 else {WHITE: 5, 'white_wool': 2}, fill=WHITE)
    # The pin goes right through. Its head is a room.
    px, py, _ = slip.out(0, 23.6, 0)
    px, py = round(px), round(py)
    k.lump((px - 10, py - 10, 22, px + 10, py + 10, 46), lambda p: np.minimum(np.minimum(bar(p, (px, py, 25), (px, py, 27.4), 8.2), bar(p, (px, py, 27), (px, py, 34), 5.2, 4.6)), np.maximum(egg((p[0] - px, p[1] - py, p[2] - 34.5), 9, 9, 7.6), 33.5 - p[2])), {'red_concrete': 8, 'red_wool': 1})
    k.fill(px - 5, py + 4, 40, px - 3, py + 5, 40, WHITE).set(px - 6, py + 3, 39, WHITE)
    k.room((px - 7, py - 3, 35, px + 7, py + 6, 41), lambda p: egg((p[0] - px, p[1] - py, p[2] - 34.5), 7.6, 7.6, 6.4), floor='red_wool', wall='red_concrete', roof='red_concrete')
    k.air(px - 1, py - 3, 10, px + 1, py, 35).fill(px - 1, py - 4, 16, px + 1, py - 4, 35, 'smooth_stone')
    k.pierce(px, py - 1, 40, 'south', 7, 4, 'glass_pane', back=1).lump((px - 3, py - 3, 2, px + 3, py + 4, 17), lambda p: np.maximum(bar(p, (px, py + 2, 3), (px, py + 2, 16), 1.0, 1.6), 0 * p[0] - 1), 'light_gray_concrete')
    k.bed(px - 4, py - 3, 38, 'north', 'red').loot(px + 4, py - 3, 38, 'west').set(px + 4, py - 3, 37, 'spruce_slab[type=top]').set(px + 4, py - 2, 37, 'candle[candles=3,lit=true]').set(px, py + 6, 37, HANGING).set(px - 4, py - 3, 39, 'barrel[facing=up]')
    k.note(px + 2, py - 3, 39, 'Pinned', 'From in here you see what everybody saw who came down to the front. Sea, sand and nobody.', 'The pin is what is holding it. We thought it was the board.\nIf you take it out the day comes off.', facing='north')
    # Behind it is the scaffold of whoever put it up. Its lowest ladder went with the corner.
    for x in (30, 44, 58):
        for z in (9, 15):
            k.fill(x, 1, z, x, py + 2, z, 'stripped_oak_log[axis=y]')
    for y in (16, 30, py - 4):
        k.fill(29, y, 9, 59, y, 15, 'oak_planks').fill(29, y + 1, 9, 59, y + 1, 9, 'oak_fence')
    k.air(px - 1, py - 3, 9, px + 1, py, 16).ladder(52, 16, py - 3, 70, 'north', back=cork).fill(52, 71, 16, 52, 71, 17, 'air')
    k.ladder(34, 16, 17, 30, 'north', back=cork).ladder(48, 16, 31, py - 4, 'north', back=cork)
    k.fill(33, 16, 16, 35, 16, 16, 'oak_planks').fill(47, 30, 16, 49, 30, 16, 'oak_planks').fill(51, py - 4, 16, 53, py - 4, 16, 'oak_planks')
    k.loot(56, 17, 12, 'west', kind='barrel').crates(38, 17, 12, 5, ('barrel[facing=up]', 'oak_planks', 'spruce_planks'), 2).set(36, 31, 11, 'cauldron').set(37, 31, 11, 'white_wool').set(50, py - 3, 10, LANTERN).set(42, 31, 11, LANTERN)
    # What the tunnel took: a bite out of board, frame and post, with the dark still standing in it.
    bx, by = 68, 14
    k.lump((50, 1, 0, 90, 32, 26), lambda p: np.maximum(np.hypot(p[0] - bx, p[1] - by) - 12.2 - 0.5 * np.sin(np.arctan2(p[1] - by, p[0] - bx) * 9), np.maximum(p[2] - 20, 1 - p[2])), {'black_concrete': 4, 'blackstone': 1, 'deepslate_tiles': 1}, soft=True)
    k.hole((50, 1, 2, 90, 32, 30), lambda p: np.hypot(p[0] - bx, p[1] - by) - 10.6 - 0.5 * np.sin(np.arctan2(p[1] - by, p[0] - bx) * 9) + 0 * p[2])
    k.fill(61, 3, 2, 75, 3, 26, {'black_concrete': 4, 'deepslate_tiles': 1}).fill(60, 1, 2, 76, 2, 24, 'black_concrete').flight(66, 1, 27, 'north', 3, 5, 'polished_deepslate_stairs', under='black_concrete')
    k.bench(66, 4, 5, 'south', 3, 'birch_stairs').set(65, 4, 6, 'white_carpet').set(69, 4, 6, 'white_carpet').set(70, 4, 5, 'black_wool').loot(74, 4, 8, 'west', kind='barrel').fill(62, 4, 8, 62, 8, 8, 'birch_fence').set(62, 9, 8, LANTERN)
    k.note(72, 4, 6, 'Taken', 'One bench. One paper, today. One hat. The corner of a board. Four yards of the front and what the weather was doing over it.', 'It took what was nearest. It did not take him. He had gone to buy a stick of rock.', facing='south')
    # The umbrella. It leans where he put it and it is the way up.
    foot, head = np.array((91.0, 0.0, 48.0)), np.array((71.0, 78.0, 20.0))
    axis = lambda y: tuple(float(foot[i] + (head[i] - foot[i]) * y / 78) for i in (0, 2))  # noqa: E731
    folds = [0, 4, 5, 9, 28, 62, 69, 72, 73, 80], [0.9, 1.2, 2.6, 5.2, 6.9, 5.4, 4.8, 3.4, 1.4, 1.4]
    thick = lambda y: float(np.interp(y, *folds))  # noqa: E731

    def closed(p):
        x, y, z = np.broadcast_arrays(*p)
        ax, az = foot[0] + (head[0] - foot[0]) * y / 78, foot[2] + (head[2] - foot[2]) * y / 78
        return np.maximum(np.hypot(x - ax, z - az) - np.interp(y, *folds) - 0.4 * np.sin(np.arctan2(z - az, x - ax) * 5 - y * 0.2), y - 78)
    k.body((60, 0, 14, 97, 78, 56), closed, lambda x, y, z: 'light_gray_concrete' if y < 5 else 'spruce_planks' if y > 71 else 'gray_wool' if math.sin(math.atan2(z - axis(y)[1], x - axis(y)[0]) * 5 - y * 0.2) < -0.7 else {'black_wool': 5, 'black_concrete': 1})
    k.lump((62, 72, 0, 80, 89, 26), lambda p: chain_of(p, [(71.4, 76, 20.6), (70.6, 81, 18), (70, 84.6, 13.6), (70, 84.6, 9), (70, 81.6, 6), (70, 77, 5.4)], 1.9), {'stripped_spruce_wood[axis=y]': 4, 'spruce_planks': 1})
    for y in (55, 56):
        k.disc(round(axis(y)[0]), y, round(axis(y)[1]), thick(y) + 0.8, 'gray_concrete')
    k.fill(round(axis(55)[0]) + 5, 54, round(axis(55)[1]) - 1, round(axis(55)[0]) + 7, 57, round(axis(55)[1]) + 1, 'light_gray_concrete')
    # The way up is the fold of the cloth, which goes round and round.
    k.flight(91, 1, 39, 'south', 2, 3, 'polished_blackstone_stairs').fill(89, 1, 41, 91, 2, 43, 'gray_wool')
    around(k, axis, lambda y: max(3.6, thick(y) + 0.4), 3, 69, 0.71, lambda y: 2.1 / TAU / max(2.4, thick(y) - 1.0), 2.7, 'polished_blackstone_slab', full='gray_wool')
    k.air(60, 71, 16, 69, 73, 24)
    # In the roll at its foot is what nobody read. A strip that has come loose is the way in.
    k.fill(20, 1, 32, 20, 18, 32, WHITE).fill(19, 1, 31, 19, 14, 33, 'white_wool').ladder(21, 32, 1, 18, 'east').air(21, 19, 32, 24, 21, 33).fill(22, 17, 31, 24, 17, 33, WHITE)
    on = lambda x, z: stand_on(k, x, z, 30, 15)  # noqa: E731
    for x in range(29, 62, 8):
        k.set(x, on(x, 35), 35, LANTERN)
    k.set(57, on(57, 33), 33, 'spruce_slab[type=top]').set(57, on(57, 33) + 1, 33, 'candle[candles=3,lit=true]').set(55, on(55, 32), 32, 'white_wool').set(56, on(56, 32), 32, 'white_wool').loot(62, on(62, 32), 32, 'west', kind='barrel').set(62, on(62, 33), 33, 'barrel[facing=up]')
    k.note(50, on(50, 32), 32, 'The End Of The Slip', 'Fine. Fine. Fine. Fine until 11:40.', 'There is a line under that and nothing under the line. It was torn off when it was still short of paper.\nWe keep it rolled up so that nobody has to see it.', facing='west')
    # The slip as it was, with the man's place in front of it, and the stand that sold the paper.
    k.fill(42, 1, 38, 42, 4, 38, 'dark_oak_fence').fill(46, 1, 38, 46, 4, 38, 'dark_oak_fence').fill(42, 2, 38, 46, 4, 38, 'spruce_planks').fill(43, 2, 39, 43, 2, 39, 'air')
    k.set(44, 4, 39, 'red_concrete').set(44, 3, 39, 'white_concrete').set(44, 2, 39, 'white_concrete').set(45, 1, 41, 'black_carpet').set(43, 1, 43, 'brown_carpet').set(44, 1, 43, 'brown_carpet')
    k.fill(41, 1, 40, 41, 2, 40, 'black_wool').set(41, 3, 40, 'dark_oak_fence').note(47, 1, 40, 'Subject', 'Copy A8. Subject: one forecast, issued 06:00, contractor not named.\\nIt said fine. It said fine for the coast and for inland and for the whole of the day.',
          'The slip was pinned up at ten past six. A man stopped to read it and put his hat in his bag. The tunnel opened by the board at twelve minutes past.',
          'The void had nothing else to go on. It made the day the slip described. The slip says fine until 11:40 and nothing after. Nobody has seen 11:40. The sun has been waiting for it ever since.', facing='south')
    x0, z0 = 8, 39
    k.fill(x0, 0, z0, x0 + 14, 0, z0 + 7, DECK).fill(x0, 1, z0, x0 + 14, 5, z0 + 6, WHITE)
    for x in range(x0, x0 + 15):
        if x % 2:
            k.fill(x, 1, z0, x, 2, z0 + 6, 'light_blue_concrete')
        k.set(x, 5, z0 + 7, ('light_blue_wool', 'white_wool')[x % 2]).set(x, 4, z0 + 8, ('warped_slab[type=top]', 'smooth_quartz_slab[type=top]')[x % 2])
    k.air(x0 + 1, 1, z0 + 1, x0 + 13, 4, z0 + 5).fill(x0, 6, z0, x0 + 14, 6, z0 + 6, 'light_blue_concrete').fill(x0 + 1, 7, z0 + 6, x0 + 13, 11, z0 + 6, INK).fill(x0 + 1, 7, z0 + 5, x0 + 1, 10, z0 + 5, 'spruce_fence').fill(x0 + 13, 7, z0 + 5, x0 + 13, 10, z0 + 5, 'spruce_fence')
    k.print_('SLIP', x0 + 7, 7, z0 + 6, 'south', WHITE).air(x0 + 3, 2, z0 + 6, x0 + 11, 4, z0 + 6).fill(x0 + 3, 2, z0 + 6, x0 + 11, 2, z0 + 6, 'smooth_quartz_slab[type=top]')
    k.air(x0 + 14, 1, z0 + 2, x0 + 14, 2, z0 + 2).set(x0 + 14, 1, z0 + 2, 'birch_door[facing=west,half=lower,hinge=left,open=false]').set(x0 + 14, 2, z0 + 2, 'birch_door[facing=west,half=upper,hinge=left,open=false]')
    k.shelves(x0 + 2, 1, z0 + 1, 'south', 7, 3).set(x0 + 4, 3, z0 + 6, 'white_carpet').set(x0 + 5, 3, z0 + 6, 'white_carpet').set(x0 + 8, 3, z0 + 6, 'light_blue_carpet').set(x0 + 10, 3, z0 + 6, 'candle[candles=2,lit=true]').chair(x0 + 6, 1, z0 + 4, 'south', 'birch_stairs')
    k.loot(x0 + 1, 1, z0 + 4, 'east', kind='barrel').set(x0 + 1, 1, z0 + 5, 'barrel[facing=up]').set(x0 + 7, 4, z0 + 3, HANGING).stand(x0 + 10, 1, z0 + 4, yaw=180, look='deckchair')
    for x in (27, 62):
        k.lamp(x, 1, 44, 5, 'birch_fence', 'west' if x > 40 else 'east', foot='smooth_sandstone')
        k.bench(x + 3, 1, 46, 'north', 3, 'birch_stairs')
    k.zone('subject', 44, 1, 42, 44, 1, 42)
    return k.finish(ground=BEACH)


def empty_station(c):
    k = Titan(c.build('outlook_empty_station', (80, 82, 72), 'the station of this day, a weather house as people hang them by the door: when it is fine she comes out and when it rains he does. She has been out since six. '
                      'His end of the beam is empty and the boards are wet, because the next void took the weather'))
    mid, front, back, px, pz = 39, 40, 13, 39, 32
    logs = lambda x, y, z: 'stripped_spruce_wood[axis=x]' if y % 3 == 0 else {'spruce_planks': 5, 'stripped_spruce_wood[axis=x]': 1}  # noqa: E731
    # The board it all stands on, with a lawn of moss.
    stage = lambda p: np.where(p[2] < front, np.maximum(np.abs(p[0] - mid) - 31, back - 6 - p[2]), np.hypot(p[0] - mid, (p[2] - front) * 1.08) - 31) + 0 * p[1]  # noqa: E731
    k.body((mid - 32, 1, 5, mid + 32, 3, 71), stage, lambda x, y, z: 'dark_oak_planks' if y < 3 else 'moss_block', fill='packed_mud')
    k.fill(mid - 23, 3, back - 1, mid + 23, 3, front, 'oak_planks')
    k.flight(mid - 2, 1, 72 - 1, 'north', 3, 5, 'dark_oak_stairs', under='dark_oak_planks').flight(mid + 29, 1, 27, 'west', 3, 4, 'dark_oak_stairs', under='dark_oak_planks')
    # Walls of logs and a roof like a hat.
    ridge = lambda d: 66 - d * 1.1  # noqa: E731
    k.body((mid - 24, 4, back - 2, mid + 24, 66, front), lambda p: np.maximum(np.maximum(np.abs(p[0] - mid) - 23.4, np.abs(p[2] - (front + back - 1) / 2) - 14.4), p[1] - ridge(np.abs(p[0] - mid)) + 1), [logs, 'spruce_planks'], fill='spruce_planks')
    k.room((mid - 22, 4, back, mid + 22, 36, front - 2), lambda p: np.abs(p[0] - mid) - 21 + 0 * p[1] + 0 * p[2], floor='oak_planks', wall='stripped_oak_wood[axis=x]', roof='dark_oak_planks')
    k.room((mid - 22, 39, back, mid + 22, 64, front - 2), lambda p: np.maximum(np.abs(p[0] - mid) - 21, p[1] - ridge(np.abs(p[0] - mid)) + 3.4) + 0 * p[2], floor='oak_planks', wall='stripped_oak_wood[axis=x]')

    def shingle(x, y, z):
        d = abs(x - mid)
        n = round(d / 1.5)
        edge = z in (back - 7, front + 5) or d > 32
        if edge:
            return WHITE if (d + y) % 4 < 2 else 'red_concrete'
        return ('dark_oak_planks', 'stripped_dark_oak_wood[axis=z]', 'dark_oak_planks', 'brown_concrete')[(n + (z + n * 3) // 4) % 4]
    k.body((mid - 36, 26, back - 7, mid + 36, 70, front + 5), lambda p: np.maximum(np.abs(p[1] - ridge(np.abs(p[0] - mid))) * 0.67 - 1.35, np.abs(p[0] - mid) - 34) + 0 * p[2], shingle, fill='dark_oak_planks')
    k.fill(mid - 1, 68, back - 7, mid + 1, 68, front + 5, {'red_concrete': 1, WHITE: 1})
    # Two doors side by side, each with an arch, and the glass between them.
    for s in (-1, 1):
        x0 = mid + s * 12
        inside = lambda p, x0=x0, grow=0.0: np.where(p[1] < 22, np.abs(p[0] - x0) - 7.4 - grow, np.hypot(p[0] - x0, p[1] - 22) - 7.4 - grow) + 0 * p[2]  # noqa: E731
        k.lump((x0 - 10, 4, front - 2, x0 + 10, 32, front + 1), lambda p: inside(p, grow=1.7), {WHITE: 3, 'smooth_quartz': 1})
        k.hole((x0 - 10, 4, front - 3, x0 + 10, 32, front + 1), inside)
    k.fill(mid - 3, 8, front + 1, mid + 3, 35, front + 1, WHITE).fill(mid - 3, 8, front + 2, mid + 3, 8, front + 2, 'red_concrete').fill(mid - 3, 35, front + 2, mid + 3, 35, front + 2, 'red_concrete')
    k.fill(mid, 12, front + 2, mid, 27, front + 2, 'red_concrete').fill(mid, 28, front + 2, mid, 33, front + 2, 'glass').disc(mid, 10, front + 2, 1.4, 'red_concrete').disc(mid, 11, front + 2, 1.4, 'red_concrete')
    for y in range(13, 34, 3):
        k.fill(mid + 2, y, front + 1, mid + 3, y, front + 1, 'black_concrete').set(mid - 2, y, front + 1, 'black_concrete')
    k.fill(mid - 3, 4, front - 2, mid + 3, 7, front, 'air')
    # The beam that swings. She is out and there is nobody at the other end.
    a = math.radians(135)
    lx, lz = px + math.cos(a) * 20.5, pz + math.sin(a) * 20.5
    mx, mz = px - math.cos(a) * 15, pz - math.sin(a) * 15
    wood = {'birch_planks': 5, 'stripped_birch_wood[axis=x]': 1}

    def beam(p):
        t = np.clip(((p[0] - mx) * (lx - mx) + (p[2] - mz) * (lz - mz)) / ((lx - mx) ** 2 + (lz - mz) ** 2), 0, 1)
        far = np.hypot(p[0] - mx - (lx - mx) * t, p[2] - mz - (lz - mz) * t)
        ends = np.minimum(np.hypot(p[0] - lx, p[2] - lz) - 7.4, np.hypot(p[0] - mx, p[2] - mz) - 6)
        return np.minimum(np.minimum(far - 2.6, np.hypot(p[0] - px, p[2] - pz) - 5.8), ends) + 0 * p[1]
    k.lump((4, 4, 10, 70, 4, 64), lambda p: beam(p) - 1.1, 'birch_slab[type=bottom]', soft=True)
    k.lump((4, 4, 10, 70, 5, 64), beam, wood)
    # Where he stood: two pegs, a wet patch and the drip that goes on.
    x, z = round(mx), round(mz)
    k.disc(x, 5, z, 3.4, 'light_blue_terracotta').set(x - 1, 5, z, 'water').set(x, 5, z + 1, 'water').set(x + 1, 5, z, 'water').set(x, 5, z, 'water')
    k.set(x - 2, 6, z - 1, 'stripped_birch_log[axis=y]').set(x + 2, 6, z - 1, 'stripped_birch_log[axis=y]').set(x, 37, z, 'pointed_dripstone[vertical_direction=down,thickness=tip]')
    k.zone('thin', x, 6, z + 3, x, 6, z + 3)
    # Her: a skirt with a room in it, an apron, a hat and a parasol she has never had to shut.
    x, z = round(lx), round(lz)

    def her(i, y, m):
        h, a_ = y - 6, math.atan2(m - z, i - x)
        ahead = math.sin(a_) > 0.55
        if h < 13:
            return WHITE if h in (1, 3) or ahead and h > 2 else 'yellow_concrete' if h == 2 and (i + m) % 3 == 0 else {'blue_concrete': 6, 'blue_wool': 1}
        if h < 21:
            return WHITE if h > 18 or ahead and abs(i - x) < 2 else 'red_concrete'
        return 'white_terracotta'
    k.body((x - 8, 6, z - 8, x + 8, 28, z + 8), lambda p: lathe((p[0] - x, p[1] - 6, p[2] - z), [(0, 6.5), (1, 6.6), (4, 5.7), (9, 4.0), (13, 2.7), (16, 3.5), (19, 3.4), (21, 1.7), (22, 1.5)]), her, fill='spruce_planks')
    k.body((x - 6, 26, z - 6, x + 6, 36, z + 6), lambda p: egg((p[0] - x, p[1] - 30.4, p[2] - z), 3.7, 3.9, 3.6), lambda i, y, m: 'yellow_terracotta' if m < z or y > 32 or abs(i - x) > 3 and y > 28 else 'black_concrete' if y == 31 and abs(i - x) == 1 and m > z + 2 else
           'pink_terracotta' if y == 29 and abs(i - x) == 2 else 'red_concrete' if y == 28 and i == x and m > z + 1 else 'white_terracotta', fill='white_terracotta')
    k.disc(x, 33, z, 5.6, 'hay_block').disc(x, 34, z, 3.6, 'hay_block').disc(x, 35, z, 3.2, 'hay_block').disc(x, 36, z, 2.4, 'hay_block')
    for i in range(-4, 5):
        for j in range(-4, 5):
            if 3.0 < math.hypot(i, j) <= 3.9:
                k.set(x + i, 34, z + j, 'red_concrete')
    ux = x - 8
    k.lump((0, 18, 34, 60, 40, 66), lambda p: np.minimum(chain_of(p, [(x - 3, 23.6, z), (x - 6.4, 21.4, z + 1.5), (ux, 24, z + 3)], 1.4), chain_of(p, [(x + 3, 23.6, z), (x + 6.6, 20, z + 0.5), (x + 3.6, 17.6, z + 2.6)], 1.4)), WHITE, soft=True)
    k.fill(ux, 17, z + 3, ux, 45, z + 3, 'stripped_birch_log[axis=y]')
    k.body((ux - 13, 36, z - 10, ux + 13, 48, z + 16), lambda p: np.maximum(np.abs(egg((p[0] - ux, p[1] - 37.5, p[2] - z - 3), 11.4, 9, 11.4) + 0.4) - 0.75, 37.5 - p[1]), lambda i, y, m: 'red_wool' if int((math.atan2(m - z - 3, i - ux) / TAU + 1) * 10) % 2 else 'white_wool')
    k.set(ux, 47, z + 3, 'red_concrete').set(ux, 48, z + 3, 'lightning_rod')
    k.room((x - 5, 6, z - 5, x + 5, 11, z + 5), lambda p: np.hypot(p[0] - x, p[2] - z) - np.interp(p[1], [6, 11], [5.0, 3.4]), wall='birch_planks', roof='birch_planks')
    k.pierce(x, 6, z - 4, 'north', 1, 3).pierce(x, 8, z + 4, 'south', 1, 1, 'glass_pane')
    k.loot(x + 3, 6, z + 1, 'west', kind='barrel').set(x - 3, 6, z + 1, 'birch_slab[type=top]').set(x - 3, 7, z + 1, 'candle[candles=3,lit=true]').set(x, 10, z, HANGING).set(x + 3, 6, z - 1, 'potted_cornflower')
    k.note(x - 3, 6, z - 1, 'Hers', 'She comes out when it is fine. She came out at six and she has not been in since.', 'He is meant to come out when she goes in. She says she would go in if he came out.', facing='east')
    # The gut. It twists when it is damp, so it has not. The stair goes round it to the loft.
    for y in range(6, 55):
        for i in range(-3, 4):
            for j in range(-3, 4):
                if math.hypot(i, j) <= 1.9:
                    k.set(px + i, y, pz + j, 'smooth_sandstone' if math.sin(math.atan2(j, i) * 2 + y * 0.55) > 0 else 'stripped_birch_wood[axis=y]')
    k.disc(px, 38, pz, 5.6, 'air').disc(px, 37, pz, 5.6, 'air')
    for y in (37, 38):
        k.disc(px, y, pz, 1.9, 'smooth_sandstone')
    helix(k, px, pz, 2.4, 5.0, 6, 39, 'oak_slab', per=9)
    k.fill(px - 2, 55, pz - 2, px + 2, 56, pz + 2, 'dark_oak_planks')
    # The loft: every weather there was, on shelves, in jars. The lids are off.
    for n, x in enumerate((mid - 17, mid + 17)):
        for z in range(back + 1, front - 4, 3):
            k.set(x, 39, z, 'spruce_planks').set(x, 40, z, 'glass').set(x, 41, z, 'light_gray_stained_glass' if (z // 3) % 3 == 0 else 'glass')
            k.set(x - (1 if n else -1), 39, z, 'spruce_slab[type=bottom]' if (z // 3) % 2 else 'air')
    k.fill(mid - 9, 42, back - 2, mid + 9, 54, back - 2, 'spruce_planks').fill(mid - 9, 42, back - 2, mid + 9, 42, back - 2, 'stripped_spruce_wood[axis=x]')
    k.print_('RAIN', mid, 43, back - 1, 'south', 'light_blue_concrete').print_('SNOW', mid, 49, back - 1, 'south', WHITE)
    for x in range(mid - 12, mid + 13, 3):
        k.set(x, 39, back, 'spruce_planks').set(x, 40, back, 'glass').set(x, 41, back, 'glass_pane')
    k.set(mid + 12, 40, back, 'powder_snow_cauldron[level=1]')
    k.loot(mid + 9, 39, back + 3, 'south').set(mid + 10, 39, back + 3, 'barrel[facing=up]').set(mid + 10, 40, back + 3, LANTERN)
    k.table(mid - 9, 39, back + 4, 3, 2, 'spruce', ('candle[candles=2,lit=true]', 'white_carpet')).chair(mid - 8, 39, back + 6, 'north', 'spruce_stairs').bed(mid + 13, 39, 33, 'south', 'light_blue')
    k.note(mid - 4, 39, back + 5, 'Station Log', 'Nine. Fine. Ten. Fine. Eleven. Fine. Eleven forty. The rest of the page is not here.',
           'Instruments. Rain gauge: empty and dry. Anemometer: the cups are gone and the arm remains. Vane: no arrow. Barometer: fine, and very steady.',
           'Something with a lot of weather in it was taken from here. Not the day. The weather. The rain and the wind and the snow and the fog went out through the hole together. We would like them back. They would be useful.', facing='south')
    for x, z in ((mid - 8, 20), (mid + 8, 20), (mid - 10, 34), (mid + 10, 34)):
        top = next(y for y in range(40, 66) if not k.empty(x, y, z))
        k.fill(x, top - 4, z, x, top - 1, z, CHAIN).set(x, top - 5, z, HANGING)
    # Out of the gable by a door with a heart in it, onto the balcony.
    k.fill(mid - 6, 38, front + 1, mid + 6, 38, front + 5, 'spruce_planks').fill(mid - 6, 39, front + 5, mid + 6, 39, front + 5, 'dark_oak_fence').fill(mid - 6, 39, front + 1, mid - 6, 39, front + 5, 'dark_oak_fence').fill(mid + 6, 39, front + 1, mid + 6, 39, front + 5, 'dark_oak_fence')
    k.fill(mid - 6, 37, front + 6, mid + 6, 37, front + 6, 'spruce_planks').fill(mid - 6, 38, front + 6, mid + 6, 38, front + 6, 'grass_block')
    for x in range(mid - 6, mid + 7):
        k.set(x, 39, front + 6, ('red_tulip', 'white_tulip', 'poppy', 'oxeye_daisy')[x % 4])
    k.air(mid - 1, 39, front - 2, mid, 41, front)
    for half in ('lower', 'upper'):
        k.set(mid - 1, 39 + (half == 'upper'), front, 'dark_oak_door[facing=north,half=%s,hinge=left,open=false]' % half).set(mid, 39 + (half == 'upper'), front, 'dark_oak_door[facing=north,half=%s,hinge=right,open=false]' % half)
    k.set(mid - 1, 41, front, 'spruce_planks').set(mid, 41, front, 'spruce_planks')
    for j, row in enumerate(('.xx.xx.', 'xxxxxxx', 'xxxxxxx', '.xxxxx.', '..xxx..', '...x...')):
        for i, ch in enumerate(row):
            if ch == 'x':
                k.fill(mid - 3 + i, 52 - j, front - 1, mid - 3 + i, 52 - j, front, 'red_stained_glass').air(mid - 3 + i, 52 - j, front - 3, mid - 3 + i, 52 - j, front - 2)
    for s, way in ((-1, 'west'), (1, 'east')):
        for z in (19, 30):
            k.pierce(mid + s * 21, 12, z, way, 4, 6, 'glass_pane', back=1).pierce(mid + s * 21, 24, z, way, 4, 4, 'glass_pane', back=1)
    # What the old instruments look like now that nothing blows.
    k.fill(mid, 69, front, mid, 77, front, 'dark_oak_fence').fill(mid - 3, 74, front, mid + 3, 74, front, 'dark_oak_fence').fill(mid, 72, front - 3, mid, 72, front + 3, 'dark_oak_fence').set(mid, 78, front, 'waxed_copper_block')
    k.fill(mid, 69, back - 2, mid, 75, back - 2, 'dark_oak_fence').fill(mid - 4, 76, back - 2, mid + 4, 76, back - 2, 'dark_oak_fence').fill(mid, 76, back - 6, mid, 76, back + 2, 'dark_oak_fence')
    gx, gz = 66, 58
    k.disc(gx, 1, gz, 5.4, 'spruce_planks').disc(gx, 2, gz, 5.4, 'spruce_planks').disc(gx, 3, gz, 5.4, 'waxed_cut_copper')
    for y in range(4, 25):
        for i in range(-5, 6):
            for j in range(-5, 6):
                if 3.6 < math.hypot(i, j) <= 4.7:
                    k.set(gx + i, y, gz + j, 'waxed_cut_copper' if y in (4, 24) else WHITE if y % 4 == 0 and i > 0 and j > 0 else 'glass')
    k.air(gx - 5, 4, gz - 1, gx - 3, 6, gz).set(gx, 4, gz, 'cauldron').set(gx + 1, 4, gz + 2, LANTERN)
    # The hall under it all.
    k.bench(mid - 19, 4, 18, 'east', 5, 'spruce_stairs').rug(mid - 16, 16, mid - 9, 24, 4, 'red', 'white').set(mid - 19, 4, 26, 'barrel[facing=up]').set(mid - 19, 5, 26, LANTERN).set(mid + 19, 4, 33, 'cauldron').set(mid + 18, 4, 35, 'barrel[facing=up]')
    k.fill(mid + 19, 4, 27, mid + 19, 7, 27, 'black_wool').set(mid + 19, 8, 27, 'dark_oak_fence').note(mid + 15, 4, 33, 'His', 'One pair of boots, wet. One umbrella, wet. One hook for a hat.', 'He was next. It was going to be a very good shower. People had started to look up.', facing='north')
    for x, z in ((mid - 14, 28), (mid + 14, 30), (mid - 6, 17)):
        k.fill(x, 28, z, x, 36, z, CHAIN).set(x, 27, z, HANGING)
    return k.finish(ground=BEACH)


def _sun(k, cx, cy, z, r, deep=2):
    """A sun as weather maps have them, on a face that looks south: a disc and twelve rays, standing deep blocks out from it."""
    for x in range(int(cx - r * 1.9) - 1, int(cx + r * 1.9) + 2):
        for y in range(int(cy - r * 1.9) - 1, int(cy + r * 1.9) + 2):
            d, a = math.hypot(x - cx, y - cy), math.atan2(y - cy, x - cx) / TAU * 12
            off = abs(a - round(a))
            if d <= r:
                k.fill(x, y, z, x, y, z + deep - 1, 'orange_concrete' if d > r - 1.3 else 'yellow_concrete')
            elif r + 1.6 < d < r * (1.85 if round(a) % 2 else 1.6) and off * d < 1.7 * (1.9 * r - d) / r + 0.5:
                k.fill(x, y, z, x, y, z + deep - 1, 'orange_concrete')
    return k


def _cloud(k, x, z, s, tone, lean=0.28, hail=None, bolt=False):
    """A cloud symbol that has been taken off the map and leaned away, its back to the north. x is its middle, z where its foot stands, s its size."""
    for u in range(int(-11 * s), int(11 * s) + 1):
        for v in range(0, int(19 * s)):
            a, b = u / s, v / s
            puff = min(math.hypot(a + 5.5, b - 10.4) - 4.6, math.hypot(a - 0.5, b - 12.6) - 5.8, math.hypot(a - 6.4, b - 10) - 4.1, max(abs(a) - 9.4, abs(b - 8.2) - 2.2))
            what = tone if puff <= 0 else None
            if puff > 0 and b < 6.4:
                if bolt and abs(a - 0.6 * (b - 3) + (1.6 if b < 3.2 else -1.6)) < 1.5:
                    what = 'yellow_concrete'
                elif hail and abs((a + 9 - b * 0.35) % 5 - 2.5) < 0.8 and b > 1.2 and abs(a) < 8:
                    what = hail
            if what:
                w = z - round(v * lean)
                k.fill(x + u, 1 + v, w - 1, x + u, 1 + v, w, what)
            if b < 9 and u in (round(-6 * s), round(6 * s)):
                k.fill(x + u, 1 + v, z - round(v * lean) - 2, x + u, 1 + v, z - round(v * lean) - 1, 'stripped_spruce_log[axis=y]')
    return k


def map_room(c):
    k = Titan(c.build('outlook_map_room', (108, 72, 109), 'the weather studio, where the outlook was given for the rest of the week and the rest of the week is still being given. The floor is the map. The board behind it is tomorrow, '
                      'the way down is marked so, and round the back stands every sign that was taken off it'))
    mid, by, mz = 54, 26, 60
    # The floor is today: sea, land and the lines of a high that has not moved.
    land = lambda x, z: noise(x, 3, z, 13) + 0.5 * noise(x, 9, z, 5) + (0.7 if math.hypot(x - 70, z - 44) < 13 else 0) - (0.6 if abs(x - 30) + abs(z - 76) < 20 else 0) > 0.16  # noqa: E731
    for x in range(8, 101):
        for z in range(by + 1, 97):
            r = math.hypot(max(0, abs(x - mid) - 37), max(0, abs(z - mz - 1) - 27))
            if r > 6.4:
                continue
            f = math.hypot((x - 58) * 0.8, z - 57) + 5 * noise(x, 1, z, 9)
            k.set(x, 0, z, WHITE if r > 4.6 or f % 9 < 1.05 else ('lime_concrete' if (x * 7 + z * 3) % 11 else 'lime_wool') if land(x, z) else BLUES[(x * 5 + z * 11) % 13 == 0])
    for cx, cz, r in ((34, 48, 5.4), (75, 72, 5.4), (mid, mz, 7.4)):
        for x in range(int(cx - r * 2), int(cx + r * 2) + 1):
            for z in range(int(cz - r * 2), int(cz + r * 2) + 1):
                d, a = math.hypot(x - cx, z - cz), math.atan2(z - cz, x - cx) / TAU * 12
                if d <= r or r + 1.6 < d < r * 1.8 and abs(a - round(a)) * d < 1.6 * (1.9 * r - d) / r + 0.4:
                    k.set(x, 0, z, 'orange_concrete' if d > r - 1.2 else 'yellow_concrete')
    # The board is tomorrow.
    k.fill(14, 1, by - 5, 94, 58, by, WHITE).fill(16, 3, by, 92, 56, by, 'light_blue_concrete')
    for x in range(16, 93):
        for y in range(3, 57):
            f = math.hypot((x - 40) * 0.8, (y - 30)) + 5 * noise(x, 40, y, 9)
            if noise(x, 21, y, 12) + 0.5 * noise(x, 5, y, 5) + (0.5 if abs(x - 66) < 12 else -0.2) > 0.2:
                k.set(x, y, by, 'lime_concrete' if (x + y * 5) % 9 else 'lime_wool')
            if f % 9 < 1.05:
                k.set(x, y, by, WHITE)
    k.fill(20, 43, by, 88, 56, by, 'light_blue_concrete')
    k.print_('TOMORROW', mid, 45, by + 1, 'south', WHITE, 2).print_('FINE', mid, 13, by + 1, 'south', 'red_concrete')
    _sun(k, 32, 29, by + 1, 6.4)
    _sun(k, 77, 25, by + 1, 5.4)
    # The door in it, and the dark behind the door.
    for x in range(-7, 8):
        for y in range(1, 12):
            d = math.hypot(x, max(0, y - 5))
            if d <= 5.2:
                k.air(mid + x, y, by - 5, mid + x, y, by + 1)
            elif d <= 6.6:
                k.fill(mid + x, y, by, mid + x, y, by + 1, 'yellow_concrete')
    k.fill(mid - 8, 1, by - 17, mid + 8, 12, by - 6, 'black_concrete').air(mid - 6, 1, by - 16, mid + 6, 10, by - 6).fill(mid - 6, 0, by - 16, mid + 6, 0, by + 1, {'black_concrete': 4, 'blue_concrete': 1})
    for x in (mid - 5, mid + 5):
        k.set(x, 1, by - 15, 'sea_lantern').set(x, 1, by - 7, 'sea_lantern')
    # Behind: the stair of the stage hands and the gallery that looks out through the sun.
    k.flight(93, 1, by - 10, 'west', 25, 3, 'spruce_stairs', rail='spruce_fence')
    for x in range(68, 94, 6):
        k.fill(x, 1, by - 9, x, max(1, 92 - x), by - 9, 'stripped_spruce_log[axis=y]')
    k.fill(18, 25, by - 13, 68, 25, by - 6, 'spruce_planks')
    for x in range(20, 69, 8):
        for z in (by - 13, by - 6):
            if not (abs(x - mid) < 9):
                k.fill(x, 1, z, x, 24, z, 'stripped_spruce_log[axis=y]')
    k.fill(46, 26, by - 13, 68, 26, by - 13, 'spruce_fence').fill(68, 26, by - 13, 68, 26, by - 11, 'spruce_fence')
    k.fill(18, 26, by - 13, 45, 34, by - 6, 'light_gray_concrete').air(19, 26, by - 12, 44, 33, by - 6).fill(19, 25, by - 12, 44, 25, by - 6, 'gray_wool').fill(18, 34, by - 13, 45, 34, by - 6, 'gray_concrete')
    for x in range(-5, 6):
        for y in range(-3, 4):
            if math.hypot(x, y) <= 4.3:
                k.air(32 + x, 29 + y, by - 6, 32 + x, 29 + y, by + 1).set(32 + x, 29 + y, by + 2, 'yellow_stained_glass')
    k.air(45, 26, by - 10, 45, 27, by - 10).set(45, 26, by - 10, 'spruce_door[facing=west,half=lower,hinge=left,open=false]').set(45, 27, by - 10, 'spruce_door[facing=west,half=upper,hinge=left,open=false]')
    k.console(26, 26, by - 7, 'north', 4).console(37, 26, by - 7, 'north', 4).chair(32, 26, by - 8, 'south', 'polished_andesite_stairs').chair(28, 26, by - 9, 'south', 'polished_andesite_stairs').chair(36, 26, by - 9, 'south', 'polished_andesite_stairs')
    for n in range(3):
        x = 22 + n * 7
        k.fill(x, 28, by - 13, x + 4, 31, by - 13, 'black_concrete').fill(x + 1, 29, by - 13, x + 3, 30, by - 13, ('light_blue_concrete', 'yellow_concrete', 'light_blue_concrete')[n])
    k.set(20, 33, by - 9, HANGING).set(32, 33, by - 10, HANGING).set(43, 33, by - 9, HANGING).loot(20, 26, by - 11, 'east').set(20, 26, by - 10, 'barrel[facing=up]').set(20, 27, by - 10, 'potted_cactus').bed(42, 26, by - 12, 'west', 'light_gray')
    k.note(31, 26, by - 11, 'Last Entry', 'The presenter was to give the outlook for the rest of the week. He gave it. It was fine. It is the only thing he has said since.',
           'Over the door at the back someone has written Tomorrow. Under it, in other writing, Fine.', facing='south')
    # What was taken off the map, stacked where nobody on the other side can see it.
    _cloud(k, 26, 9, 1.0, 'gray_concrete', hail='blue_concrete')
    _cloud(k, 44, 6, 0.8, 'light_gray_concrete', hail=WHITE)
    _cloud(k, 80, 9, 1.1, 'black_concrete', bolt=True)
    k.note(62, 1, 8, 'Not In Use', 'Rain, two. Snow, one. Thunder, one, with a chip in it.\nWind is in the drawer.', 'These came down at six and are not to go up again. The rain is wet. We have put newspaper under it.', facing='south')
    k.loot(35, 1, 10, 'south', kind='barrel').crates(66, 1, 9, 6, ('barrel[facing=up]', 'spruce_planks', 'barrel[facing=south]'), 2)
    # A stick to point with leans on the board. It ends at the smaller sun, and there is something behind that one.
    k.lump((70, 0, 24, 107, 34, 72), lambda p: bar(p, (104, 0.6, 67), (81, 24.4, 28.6), 1.5), lambda x, y, z: 'red_concrete' if y > 21 else 'stripped_birch_wood[axis=y]')
    k.trail([(105, 1.5, 69), (103, 3, 65.4), (82.4, 24, 31), (78, 24, 28.4)], 1.8, 'birch_slab', full='birch_planks')
    k.air(76, 24, by - 3, 78, 26, by + 2).room((73, 24, by - 4, 81, 28, by - 1), floor=BLUES[0], wall='white_wool')
    k.loot(80, 24, by - 3, 'west').set(80, 24, by - 2, 'white_wool').set(74, 24, by - 2, 'white_wool').set(74, 25, by - 2, 'candle[candles=3,lit=true]').set(77, 28, by - 2, HANGING)
    k.note(75, 24, by - 3, 'The Day After', 'We looked behind the sun to see what comes after tomorrow.', 'There was a shelf, and on the shelf was another sun.', facing='south')
    # The camera that has been on him since six.
    cz = 98
    k.body((mid - 10, 1, cz - 10, mid + 10, 29, cz + 10), lambda p: lathe((p[0] - mid, p[1], p[2] - cz), [(1, 9.4), (2.6, 9), (3, 5.2), (5, 3.7), (28, 3.7)]), lambda x, y, z: 'gray_concrete' if y < 4 or y % 8 == 0 else 'light_gray_concrete', fill='gray_concrete')
    for n in range(3):
        a = n / 3 * TAU + TAU / 4
        k.lump((mid - 12, 0, cz - 12, mid + 12, 5, cz + 12), lambda p, a=a: egg((p[0] - mid - math.cos(a) * 8.6, p[1] - 1.8, p[2] - cz - math.sin(a) * 8.6), 2.6, 2.4, 2.6), 'black_concrete')
    k.lump((mid - 10, 17, cz - 10, mid + 10, 21, cz + 10), lambda p: np.minimum(hoop((p[0] - mid, p[1] - 19, p[2] - cz), 8, 0.9), np.maximum(np.minimum(np.abs(p[0] - mid), np.abs(p[2] - cz)) - 0.6, np.maximum(np.abs(p[1] - 19) - 0.6, np.hypot(p[0] - mid, p[2] - cz) - 8))), 'black_concrete')
    box = k.body((mid - 9, 28, cz - 12, mid + 9, 46, cz + 11), lambda p: cube((p[0] - mid, p[1] - 36.5, p[2] - cz), 8.4, 8.4, 10.4, 1.6), lambda x, y, z: WHITE if y in (40, 41) else 'red_concrete' if y == 39 else 'gray_concrete' if y > 32 else 'light_gray_concrete')
    k.lump((mid - 9, 26, cz - 30, mid + 9, 48, cz - 8), lambda p: np.minimum(bar(p, (mid, 36, cz - 9), (mid, 36, cz - 22), 6.2, 5.4), bar(p, (mid, 36, cz - 21), (mid, 36, cz - 27), 6.2, 7.6)), lambda x, y, z: 'black_concrete' if z < cz - 20 else 'light_gray_concrete' if z % 4 == 0 else 'gray_concrete')
    k.hole((mid - 9, 26, cz - 30, mid + 9, 48, cz - 8), lambda p: bar(p, (mid, 36, cz - 8), (mid, 36, cz - 30), 4.4, 5.6))
    k.room((mid - 7, 30, cz - 10, mid + 7, 43, cz + 9), within=box.deep(1), floor='gray_wool', wall='black_wool', roof='black_wool')
    k.fill(mid - 3, 32, cz - 20, mid + 3, 32, cz - 9, 'gray_wool').air(mid - 3, 33, cz - 12, mid + 3, 38, cz - 9).flight(mid + 1, 31, cz - 8, 'north', 2, 3, 'polished_andesite_stairs', under='gray_wool').fill(mid - 3, 30, cz - 9, mid + 3, 31, cz - 9, 'gray_wool')
    for x in range(-5, 6):
        for y in range(-5, 6):
            if math.hypot(x, y) <= 5.0:
                k.set(mid + x, 36 + y, cz - 21, 'light_blue_stained_glass')
    k.spiral(mid, cz, 2, 29, 'polished_andesite', 'polished_blackstone_wall')
    k.pierce(mid, 2, cz + 2, 'south', 2, 3).pierce(mid + 2, 2, cz, 'east', 2, 3)
    k.set(mid, 30, cz, 'polished_blackstone_wall').set(mid, 31, cz, LANTERN)
    k.lump((mid - 4, 44, cz, mid + 4, 51, cz + 10), lambda p: cube((p[0] - mid, p[1] - 47.4, p[2] - cz - 5), 3.4, 2.4, 4.2, 0.8), 'gray_concrete').cells()
    k.fill(mid - 2, 46, cz + 9, mid + 2, 48, cz + 9, 'light_blue_concrete').fill(mid - 1, 45, cz - 8, mid + 1, 46, cz - 6, 'red_stained_glass').set(mid, 45, cz - 7, 'redstone_lamp[lit=true]').set(mid, 46, cz - 7, 'redstone_lamp[lit=true]')
    for s in (-1, 1):
        k.lump((mid - 14, 22, cz, mid + 14, 36, 109), lambda p, s=s: bar(p, (mid + s * 8, 31, cz + 7), (mid + s * 12, 25, cz + 11), 0.9), 'black_concrete')
    k.loot(mid + 6, 30, cz - 5, 'west').set(mid + 6, 30, cz - 4, 'barrel[facing=up]').set(mid + 6, 31, cz - 4, 'potted_dead_bush').chair(mid, 33, cz - 14, 'south', 'spruce_stairs').set(mid - 2, 33, cz - 14, 'spruce_slab[type=top]').set(mid - 2, 34, cz - 14, 'candle[candles=1,lit=true]')
    k.console(mid - 6, 30, cz - 2, 'east', 5).bed(mid + 5, 30, cz + 5, 'south', 'gray').set(mid - 4, 43, cz + 4, HANGING).set(mid + 4, 43, cz - 4, HANGING)
    k.note(mid + 4, 30, cz + 2, 'Shot Sheet', 'Hold on the map until he has finished.', 'He has not finished. I have held it. My arm went to sleep at ten past six and the rest of me is thinking about it.', facing='north')
    # Two lamps on three legs. Somebody lives in the western one, where it is always light.
    for x, z in ((13, 99), (95, 99)):
        d = np.array((mid - x, -30.0, mz - z))
        d = d / np.linalg.norm(d)
        side = np.array((-d[2], 0, d[0])) / math.hypot(d[0], d[2])
        up = np.cross(side, d) * -1
        o = np.array((x, 41.0, z))

        def lampe(p, part):
            q = [p[i] - o[i] for i in range(3)]
            t, a, b = (sum(q[i] * v[i] for i in range(3)) for v in (d, side, up))
            r = np.hypot(a, b)
            if part == 'can':
                return np.maximum(np.where(t < -3, np.sqrt(r ** 2 + ((t + 3) * 1.3) ** 2), r) - 7.2, t - 7)
            if part == 'glass':
                return np.maximum(r - 5.9, np.abs(t - 6.6) - 0.8)
            wide = 6.4 + (t - 6) * 0.42
            return np.maximum(np.minimum(np.maximum(np.abs(np.abs(b) - wide) - 0.7, np.abs(a) - 5), np.maximum(np.abs(np.abs(a) - wide) - 0.7, np.abs(b) - 5)), np.maximum(6 - t, t - 12.6))
        around_it = x - 18, 26, z - 20, x + 18, 58, z + 11
        k.lump((x - 2, 1, z - 2, x + 2, 36, z + 4), lambda p: np.maximum(np.maximum(np.abs(p[0] - x) - 1.4, np.abs(p[2] - z - 1) - 1.4), p[1] - 36), 'light_gray_concrete')
        for n in range(3):
            a = n / 3 * TAU + TAU / 4
            k.lump((x - 12, 0, z - 12, x + 12, 20, z + 12), lambda p, a=a: bar(p, (x, 17, z), (x + math.cos(a) * 9.4, 0, z + math.sin(a) * 9.4), 1.0), 'gray_concrete')
        can = k.body(around_it, lambda p: lampe(p, 'can'), lambda i, j, m: 'gray_concrete' if (i + j) % 5 else 'black_concrete', fill='gray_concrete')
        k.lump(around_it, lambda p: lampe(p, 'glass'), 'ochre_froglight[axis=y]')
        k.lump(around_it, lambda p: lampe(p, 'flap'), 'black_concrete', soft=True)
        if x < mid:
            k.room((x - 8, 37, z - 8, x + 8, 47, z + 8), lambda p: np.maximum(lampe(p, 'can') + 1.6, sum((p[i] - o[i]) * d[i] for i in range(3)) - 5), within=can, floor='gray_wool', wall='white_terracotta', roof='white_terracotta')
            k.fill(x - 1, 1, z + 2, x + 1, 36, z + 2, 'light_gray_concrete').air(x, 36, z + 3, x, 40, z + 3).ladder(x, z + 3, 1, 37, 'south', back='light_gray_concrete').air(x, 38, z + 3, x, 40, z + 4)
            k.bed(x - 1, 37, z - 3, 'north', 'yellow').set(x - 3, 37, z, 'spruce_slab[type=top]').set(x - 3, 38, z, 'candle[candles=2,lit=true]').loot(x - 3, 37, z - 1, 'east', kind='barrel').set(x + 4, 37, z + 1, 'barrel[facing=up]').set(x + 4, 38, z + 1, LANTERN)
            k.note(x + 3, 37, z - 1, 'The Lamp On The Left', 'It has been on since six and it has never been hot.', 'People ask when it is switched off. It is not switched off. It is one of the two things that are keeping the day up.', facing='west')
    k.lair((mid, 1, mz), (mid, 1, 15))
    return k.finish(ground=BEACH)


def post(c):
    k = Titan(c.build('outlook_post', (68, 54, 68), 'the field post MFLUX left, in the one hamper that was packed for everybody. There is a bottle, an apple and half a sandwich in it, and between them a bed, a store and a bench'))
    x0, x1, z0, z1, rim = 12, 56, 16, 44, 20

    def weave(x, y, z):
        u = x + z
        if y in (1, 2) or y >= rim - 1:
            return 'stripped_oak_wood[axis=x]' if (u // 2) % 2 else 'oak_planks'
        if u % 8 == 0:
            return 'stripped_oak_wood[axis=y]'
        return 'bamboo_mosaic' if (u // 4 + y // 2) % 2 else 'oak_planks'
    k.fill(x0 - 1, 0, z0 - 1, x1 + 1, 0, z1 + 1, BEACH)
    for y in range(1, rim + 1):
        bulge = 1 if y > 5 else 0
        for z in range(z0 - bulge, z1 + bulge + 1):
            for x in range(x0 - bulge, x1 + bulge + 1):
                deep = min(x - x0 + bulge, x1 + bulge - x, z - z0 + bulge, z1 + bulge - z)
                if deep < 2 and not (deep == 0 and (x in (x0 - bulge, x1 + bulge)) and (z in (z0 - bulge, z1 + bulge))):
                    k.set(x, y, z, weave(x, y, z))
    k.fill(x0 + 1, 1, z0 + 1, x1 - 1, 1, z1 - 1, 'bamboo_planks')
    # Leather: two straps with buckles, corners and a handle at each end.
    for x in (22, 44):
        k.fill(x - 1, 7, z1 + 2, x + 1, rim, z1 + 2, 'brown_wool').fill(x - 1, 11, z1 + 3, x + 1, 13, z1 + 3, 'waxed_copper_block').set(x, 12, z1 + 3, 'brown_wool')
    for x, s in ((x0 - 2, -1), (x1 + 2, 1)):
        for z in range(-6, 7):
            y = 15 - round(4.4 * math.sqrt(max(0, 1 - (z / 6.4) ** 2)))
            k.fill(x + s * (abs(z) < 5), y, 30 + z, x + s * (abs(z) < 5), y + (abs(z) > 3), 30 + z, 'brown_terracotta')
            if abs(z) >= 5:
                k.fill(x, y, 30 + z, x, 16, 30 + z, 'brown_terracotta')
    # The lid stands open and holds the plates.
    check = lambda a, b: ('red_wool', 'pink_wool', 'white_wool')[(a // 2) % 2 + (b // 2) % 2]  # noqa: E731
    lean = lambda y: z0 - 1 - round((y - rim) * 0.24)  # noqa: E731
    for y in range(rim + 1, 50):
        z = lean(y)
        for x in range(x0 - 1, x1 + 2):
            if (x in (x0 - 1, x1 + 1)) and y in (rim + 1, 49):
                continue
            edge = x < x0 + 2 or x > x1 - 2 or y > 46
            k.set(x, y, z, 'stripped_oak_wood[axis=y]' if edge else check(x, y)).fill(x, y, z - 2, x, y, z - 1, weave(x, y, z))
    for n, x in enumerate((23, 34, 45)):
        for a in range(-5, 6):
            for b in range(-5, 6):
                d = math.hypot(a, b)
                if d <= 5.1:
                    y = 39 + b
                    k.set(x + a, y, lean(y) + 1, 'blue_concrete' if 3.6 < d <= 4.4 else 'smooth_quartz' if d < 2.6 else WHITE)
    for x, kind in ((16, 'fork'), (52, 'spoon')):
        for y in range(29, 46):
            z = lean(y) + 1
            if kind == 'fork' and y > 40:
                k.set(x - 1, y, z, 'light_gray_concrete').set(x + 1, y, z, 'light_gray_concrete').set(x, y, z, 'light_gray_concrete' if y < 42 else check(x, y))
            elif kind == 'spoon' and y > 39:
                w = round(1.9 * math.sqrt(max(0, 1 - ((y - 42.5) / 3.2) ** 2)))
                k.fill(x - w, y, z, x + w, y, z, 'light_gray_concrete')
            else:
                k.set(x, y, z, 'light_gray_concrete')
    # The strap that keeps the plates in is a ledge, and it is the way to the end of the lid.
    for x in range(x0 + 1, x1):
        k.fill(x, 32, lean(33) + 1, x, 32, lean(33) + 3, 'brown_wool').air(x, 33, lean(33) + 2, x, 36, lean(33) + 3)
    # The cloth hangs out over the front and lies on the grass.
    k.dice('cloth')
    for x in range(25, 42):
        for i in range(0, 25):
            z = z1 + 2 + i
            y = max(1, rim + 1 - i) if i < 20 else 1
            wave = round(0.9 * math.sin(x * 0.7) * min(1, i / 5)) if 2 < i < 18 else 0
            yy = max(1 if i < 20 else 0, y + wave)
            if z < 67 and (i < 20 or abs(x - 33) < 9 + math.sin(z)):
                k.fill(x, max(0, yy - 1), z, x, yy, z, check(x, i)) if i < 20 else k.set(x, 0, z, check(x, i))
        k.fill(x, rim + 1, z1 - 1, x, rim + 1, z1 + 2, check(x, 0)).fill(x, 9, z1 - 2, x, rim + 1, z1 - 2, check(x, 2))
        for y in range(9, rim + 2):
            k.set(x, y, z1 - 2, check(x, y))
    for i in range(0, 21):
        for x in range(31, 36):
            y = max(1, rim + 1 - i)
            k.fill(x, max(0, y - 2), z1 + 2 + i, x, y, z1 + 2 + i, check(x, i)).air(x, y + 1, z1 + 2 + i, x, y + 3, z1 + 2 + i)
    k.flight(53, 2, z1 - 2, 'west', 19, 2, 'oak_stairs').fill(31, 20, z1 - 3, 34, 20, z1 - 1, 'oak_planks').air(31, 21, z1 - 3, 34, 24, z1 - 1)
    for x in (36, 42, 48):
        k.fill(x, 2, z1 - 3, x, 52 - x, z1 - 3, 'stripped_oak_log[axis=y]')
    k.fill(31, 21, z1, 35, 21, z1 + 1, 'red_wool').fill(32, 21, z1, 34, 21, z1 + 1, 'white_wool')
    # The bottle. The fizz has gone out of it, and there is a stair where it was.
    bx, bz = 20, 24
    k.body((bx - 6, 2, bz - 6, bx + 6, 40, bz + 6), lambda p: lathe((p[0] - bx, p[1] - 2, p[2] - bz), [(0, 5.4), (20, 5.4), (25, 3.7), (33, 3.7), (33.4, 4.4), (35, 4.4)]),
           lambda x, y, z: 'yellow_stained_glass' if y < 17 and y != 2 and not 9 <= y <= 14 else ('light_blue_concrete' if y in (9, 14) else WHITE) if 9 <= y <= 14 else 'white_stained_glass')
    k.hole((bx - 6, 3, bz - 6, bx + 6, 40, bz + 6), lambda p: lathe((p[0] - bx, p[1] - 2, p[2] - bz), [(0, 4.2), (20, 4.2), (25, 2.6), (36, 2.6)]))
    k.disc(bx, 2, bz, 4.2, 'yellow_stained_glass')
    k.spiral(bx, bz, 3, 32, 'birch', 'birch_fence', turn=0.75)
    k.pierce(bx, 3, bz + 3, 'south', 2, 3).pierce(bx, 33, bz - 2, 'north', 2, 3).fill(bx, 2, bz + 6, bx + 1, 2, bz + 7, 'birch_slab[type=bottom]')
    k.fill(bx, 32, lean(33) + 4, bx + 1, 32, bz - 2, 'birch_planks')
    # Half a sandwich on its crust.
    for i in range(19):
        high = 17 - abs(i - 9) * 2 + (abs(i - 9) > 8) * 1
        for j in range(high):
            for d in range(9):
                crust = j < 2 or False
                what = ('smooth_sandstone' if (i * 3 + j + d) % 7 else 'cut_sandstone') if d < 3 or d > 5 else ('lime_wool', 'yellow_concrete', 'red_concrete')[d - 3]
                if d in (3, 5) and (i + j) % 5 == 0 and j == high - 1:
                    k.set(36 + i, 3 + j, 18 + d, what)
                k.set(36 + i, 2 + j, 18 + d, 'brown_mushroom_block' if crust and d not in (3, 4, 5) else what)
    # An apple with somebody in it.
    ax, az = 46, 33
    k.body((ax - 7, 2, az - 7, ax + 7, 15, az + 7), lambda p: np.maximum(np.hypot(np.hypot(p[0] - ax, p[2] - az) * 0.98, (p[1] - 7.6)) - 6.2 + 1.6 * np.exp(-((p[0] - ax) ** 2 + (p[2] - az) ** 2) / 5) * (p[1] > 9), 2 - p[1]), lambda x, y, z: 'lime_terracotta' if y > 12 and noise(x, y, z, 1.4) > 0.1 else {'red_concrete': 6, 'red_wool': 1}, fill='smooth_sandstone')
    k.fill(ax, 12, az, ax, 16, az, 'dark_oak_fence').line((ax + 1, 15, az), (ax + 3, 16, az + 1), 'lime_wool')
    k.room((ax - 5, 3, az - 5, ax + 5, 10, az + 5), lambda p: np.hypot(np.hypot(p[0] - ax, p[2] - az), (p[1] - 6) * 1.1) - 4.3, floor='smooth_sandstone', wall='smooth_sandstone', roof='smooth_sandstone')
    k.pierce(ax - 3, 3, az, 'west', 2, 3).fill(ax - 7, 2, az, ax - 6, 2, az + 1, 'smooth_sandstone_slab[type=bottom]')
    k.loot(ax + 3, 3, az, 'west', kind='barrel').set(ax + 2, 3, az + 2, 'barrel[facing=up]').set(ax + 2, 4, az + 2, LANTERN).set(ax + 1, 3, az - 3, 'lime_wool').set(ax, 3, az - 3, 'white_wool')
    # Bed, store and bench, between the bottle and the bread.
    k.rug(29, 28, 34, 33, 2, 'light_blue', 'white')
    for i, what in enumerate(('crafting_table', 'smithing_table', 'birch_slab[type=top]', 'birch_slab[type=top]', 'grindstone[face=floor,facing=north]')):
        k.set(24 + i, 2, z1 - 3, what)
    k.set(26, 3, z1 - 3, 'candle[candles=3,lit=true]').set(23, 2, z1 - 3, 'barrel[facing=north]').set(23, 3, z1 - 3, 'potted_fern').bed(28, 2, 21, 'north', 'light_blue').set(29, 2, 20, 'birch_slab[type=top]').set(29, 3, 20, LANTERN)
    k.set(33, 2, 24, 'campfire[lit=true,facing=south]').fill(32, 2, 24, 32, 4, 24, 'birch_fence').fill(34, 2, 24, 34, 4, 24, 'birch_fence').set(33, 4, 24, 'birch_fence').set(30, 2, 18, 'barrel[facing=up]').set(31, 2, 18, 'barrel[facing=south]').set(32, 2, 18, 'cauldron')
    k.table(25, 2, 33, 3, 2, 'birch', ('flower_pot', 'white_carpet', 'candle[candles=1,lit=true]')).chair(26, 2, 35, 'north', 'birch_stairs').chair(24, 2, 33, 'east', 'birch_stairs')
    k.note(30, 2, 26, 'Field Post A8', 'MFLUX field post. Bed, store, bench. Mend it and it works here and only here.\nPlease leave the hamper as you found it. It was already packed.',
           'Remember to sign out. There is nobody to sign out with. Sign out anyway.', facing='south')
    # The end of the ledge.
    k.loot(x1 - 1, 33, lean(33) + 2, 'west').set(x1 - 1, 33, lean(33) + 3, 'barrel[facing=up]').set(x1 - 1, 34, lean(33) + 3, LANTERN).note(x1 - 4, 33, lean(33) + 3, 'Three Plates', 'One for everybody, one for everybody else and one in case.', 'None of them has a crumb on it. We looked for a long time.', facing='west')
    k.zone('post', 31, 2, 30, 31, 2, 30)
    # The cap of the bottle, where it rolled to.
    for x in range(-5, 6):
        for z in range(-5, 6):
            d = math.hypot(x, z) + (0.5 if int((math.atan2(z, x) / TAU + 1) * 18) % 2 else 0)
            if d <= 5:
                k.set(12 + x, 1, 58 + z, 'red_concrete').set(12 + x, 2, 58 + z, 'red_concrete' if d > 3.6 else 'air')
    k.set(12, 2, 58, 'campfire[lit=true,facing=south]').chair(10, 2, 58, 'east', 'birch_stairs').chair(14, 2, 58, 'west', 'birch_stairs')
    return k.finish(ground=BEACH)


def stick_of_rock(c):
    k = Titan(c.build('outlook_rock', (108, 48, 60), 'the stick of rock, one for everybody, with the forecast running through it from end to end as the name of a town does. It has been broken in two, '
                      'so one goes in by a letter and comes out by the same letter'))
    cy, r = 21, 20.4
    # The west piece lies along the front and the other has rolled a little. u runs across as somebody reads who looks at the break from the east, and v upwards.
    pieces = Pose((3, cy, 28), yaw=0), Pose((105, cy, 34), yaw=9)
    script = {}
    for word, v0 in (('FI', 1), ('NE', -15)):
        for n, ch in enumerate(word):
            for i, j in pixels(ch)[0]:
                for a in range(3):
                    for b in range(3):
                        script[-9 + n * 10 + i * 3 + a, v0 + (4 - j) * 3 + b] = ch
    red = {'red_concrete': 6, 'red_wool': 1}

    def local(p, n):
        """How far along a piece from its smooth end, across it and up it."""
        q = pieces[n].into(p)
        return (q[0] if n == 0 else -q[0]), -q[2], q[1]

    def stick(p, n, far):
        t, u, v = local(p, n)
        rough = 1.7 * np.sin(v * 0.42 + u * 0.3 + n) + 1.3 * np.sin(u * 0.63 - v * 0.37)
        return np.maximum(np.hypot(u, v) - r, np.maximum(-t, t - far - rough))

    def sugar(n):
        def paint(x, y, z):
            t, u, v = local((x, y, z), n)
            d = math.hypot(u, v)
            if n == 0 and 9 <= t <= 33 and d > r - 1.2:
                # The paper label with its picture: a sun over the sea.
                if t in (9, 33):
                    return WHITE
                a, b = t - 21, v - 5
                if u < 0 and math.hypot(a, b) < 5:
                    return 'yellow_concrete'
                if u < 0 and 6.2 < math.hypot(a, b) < 8.6 and (math.atan2(b, a) / TAU * 10) % 1 < 0.45 and v > -4:
                    return 'orange_concrete'
                return 'light_blue_concrete' if v > -4 else {'blue_concrete': 4, 'light_blue_concrete': 1} if v > -11 else 'yellow_terracotta'
            if d > r - 2.6:
                return {'pink_concrete': 7, 'pink_wool': 1}
            return {WHITE: 6, 'smooth_quartz': 2} if d < r - 3.2 else 'pink_terracotta' if (x + z) % 3 == 0 else WHITE
        return paint
    for n, far in ((0, 49), (1, 38)):
        box = (1, 0, 5, 58, 43, 50) if n == 0 else (56, 0, 5, 107, 43, 59)
        k.body(box, lambda p, n=n, far=far: stick(p, n, far), sugar(n), fill=sugar(n))

        def written(p, n=n, far=far):
            t, u, v = np.broadcast_arrays(*local(p, n))
            ui, vi = np.round(u).astype(int), np.round(v).astype(int)
            got = np.zeros(ui.shape, bool)
            for a, b in script:
                got |= (ui == a) & (vi == b)
            return got & (t > -3) & (t < far + 5)
        k.room(box, written, floor=red, wall=red, roof=red)
    # The ways from letter to letter: up the back of the E, up the I, through to the F and down its stem into the N.
    def cell(n, t, u):
        q = pieces[n].out(t if n == 0 else -t, 0, -u)
        return round(q[0]), round(q[2])

    def up(n, t, u, y0, y1):
        x, z = cell(n, t, u)
        for y in range(y0, y1 + 1):
            k.set(x, y, z + 1, red).air(x, y, z - 1, x, y, z - 1)
        return k.ladder(x, z, y0, y1, 'north')

    def plank(n, t, u0, u1, y):
        for d in (-1, 0, 1, 2):
            for u in range(u0, u1 + 1):
                x, z = cell(n, t + d, u)
                k.set(x, y, z, 'birch_planks')

    def gap(n, t, u, y0, y1):
        for d in (0, 1, 2):
            x, z = cell(n, t + d, u)
            k.air(x, y0, z, x, y1, z)
    for n in (0, 1):
        gap(n, 17, 1, 21, 21)
        gap(n, 17, 2, 21, 21)
        up(n, 17, 1, 6, 22)
        plank(n, 17, 2, 3, 11)
        plank(n, 17, 2, 3, 17)
        up(n, 28, 4, 22, 34)
        plank(n, 31, 4, 6, 33)
        gap(n, 24, 0, 34, 36)
        up(n, 9, -9, 22, 34)
        plank(n, 9, -8, -7, 33)
        plank(n, 9, -8, -7, 27)
        gap(n, 14, -8, 21, 21)
    # Somebody has moved into the E: the lowest bar is the shop, the one in the middle has the beds and the top one is for what is not for sale.
    for x, y, z, what in ((30, 6, 20, 'barrel[facing=up]'), (31, 6, 20, 'barrel[facing=south]'), (30, 7, 20, 'pink_candle[candles=3,lit=true]'), (36, 6, 19, 'cherry_planks'), (37, 6, 19, 'cherry_planks'), (38, 6, 19, 'cherry_planks'), (36, 7, 19, 'pink_carpet'), (37, 7, 19, 'end_rod[facing=west]'),
                          (38, 7, 19, 'pink_carpet'), (26, 6, 19, 'bookshelf'), (25, 6, 19, 'bookshelf'), (24, 6, 19, 'crafting_table'), (12, 6, 19, 'cauldron'), (27, 12, 22, 'cherry_slab[type=top]'), (27, 13, 22, 'candle[candles=2,lit=true]'), (12, 18, 20, 'cake'),
                          (22, 18, 20, 'potted_pink_tulip')):
        k.set(x, y, z, what)
    k.chair(37, 6, 21, 'north', 'cherry_stairs').bed(25, 12, 23, 'east', 'pink').bed(30, 12, 23, 'east', 'white').loot(34, 6, 19, 'south', kind='barrel').loot(24, 18, 19, 'south', kind='barrel')
    for t in (6, 22, 40):
        k.set(3 + t, 8, 21, HANGING)
    k.loot(5, 34, 30, 'east').set(5, 34, 32, 'barrel[facing=east]').set(5, 35, 32, LANTERN)
    k.note(14, 34, 30, 'All The Way Through', 'It says the same wherever you cut it. We cut it in eleven places.', 'That is how they were sure. You can go in anywhere and you will be told the same thing.\nNo. We did not find where it stops.', facing='east')
    # What came off at the break, and the steps people made of it.
    k.flight(56, 1, 23, 'west', 5, 4, 'smooth_quartz_stairs', under=WHITE).fill(50, 5, 20, 52, 5, 23, 'smooth_quartz')
    x, z = cell(1, 34, 5)
    k.trail([(x - 12, 1, z - 2), (x - 3, 6, z), (x + 2, 6, z)], 3, 'smooth_quartz_slab', full='smooth_quartz', under=(WHITE, 5))
    k.note(58, 1, 30, 'Broken', 'It was to be shared. Nobody could agree which end to begin at, so it was broken in the middle.', 'That took a crane. After that nobody was hungry.', facing='south')
    k.dice('crumbs')
    for x, z, s in ((55, 41, 4.4), (60, 47, 3.0), (58, 11, 3.4), (63, 8, 2.6), (54, 49, 2.6), (50, 51, 1.8), (66, 52, 1.6)):
        k.body((x - 6, 0, z - 6, x + 6, 8, z + 6), lambda p, x=x, z=z, s=s: np.maximum(np.maximum(np.abs(p[0] - x) * 0.9 + np.abs(p[2] - z) * 0.5, np.abs(p[1] - 1 - s * 0.5) * 1.3 + np.abs(p[0] - x) * 0.3) - s, 0.5 - p[1]), lambda i, j, m: 'pink_concrete' if i < x - s * 0.4 else 'red_concrete' if (i + j + m) % 7 == 0 else WHITE, fill=WHITE)
    return k.finish(ground=BEACH)
