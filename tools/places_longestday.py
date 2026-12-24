"""The places of The Longest Day, copy A11.

The thought they all belong to: everything here got up early for one sunrise, and there can be none, because the sun never went down. So every place is something that is ready for the moment and has been
for years. The camera is set and somebody is under its cloth, the cock has breathed in, the sheep have come to drink before it is hot, the sundial waits for a shadow that will stay where it is put, and
one of the party has lain down for a minute with his hat over his face and the turf has grown over him.

  longestday_barrow        the one with the hat. There is a door in his side that waits for a shadow, and another way in that does not
  longestday_dewpond_hut   the hut of the shepherd on the back of a sheep that has come to drink
  longestday_hide          the camera the card was taken with. The picture hangs in the dark of it, the wrong way up
  longestday_sunless_ring  the sundial. The stones are its hours and its shadow is the keeper
  longestday_early_bird    new: the cock on the gate, holding its breath
"""

import math

import numpy as np

from craft import DIRS  # noqa: F401
from places_forms import letters, pixels, stand_on, winding  # noqa: F401
from places_local import helix  # noqa: F401
from places_outlook import around  # noqa: F401
from places_titan import CHAIN, HANGING, LANTERN, TAU, Pose, Titan, bar, bend, chain_of, cube, cutout, egg, fuse, hoop, lathe, noise, rod  # noqa: F401

CHALK, TURF, SARSEN, CARD = 'cc:longestday_chalk', 'cc:longestday_turf', 'cc:longestday_sarsen', 'cc:longestday_card'
WHITE, YELLOW, BLACK = 'white_concrete', 'yellow_concrete', 'black_concrete'
GRASS = {TURF: 9, 'moss_block': 1}
STONE = {SARSEN: 8, 'mossy_cobblestone': 1}
BRASS = {'yellow_concrete': 5, 'yellow_terracotta': 1}
MEADOW = 'cornflower', 'allium', 'short_grass', 'short_grass', 'dandelion', 'oxeye_daisy'


def draw(c):
    for place in (barrow, dewpond_hut, hide, sunless_ring, early_bird):
        place(c)


def _meadow(k, x0, z0, x1, z1, share=0.08, y=0):
    """Flowers on the turf where nothing else stands."""
    k.dice('meadow')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if k.rng.random() < share and k.get(x, y, z) in (TURF, 'civilcraft:longestday_turf', 'moss_block', 'minecraft:moss_block') and k.empty(x, y + 1, z):
                k.set(x, y + 1, z, k.rng.choice(MEADOW))
    return k


# the camera

def hide(c):
    k = Titan(c.build('longestday_hide', (100, 86, 84), 'the camera the card was taken with, still set up and still pointing at the place the sun will be. The watchers sat under the cloth where it is dark, and wrote down what they saw'))
    cy, cz = 58, 42
    for x in range(2, 98):
        for z in range(3, 81):
            if math.hypot((x - 50) / 47, (z - 42) / 38) < 1:
                k.set(x, 0, z, GRASS)
    wood = {'stripped_mangrove_wood[axis=x]': 0, 'mangrove_planks': 5, 'stripped_acacia_wood[axis=x]': 1} if False else {'mangrove_planks': 6, 'stripped_mangrove_wood[axis=x]': 1}
    # Three legs, each of two staves with a brass joint.
    head = 50, 45, 42
    for foot in ((22, 0, 68), (22, 0, 16), (88, 0, 42)):
        a = np.array(head, float)
        b = np.array(foot, float)
        side = np.cross(b - a, (0, 1, 0))
        side /= np.linalg.norm(side)
        for s in (-1, 1):
            k.lump((0, 0, 0, 99, 48, 83), lambda p, a=a + side * s * 2.6, b=b + side * s * 0.9: rod(p, tuple(a), tuple(b), 1.35), wood)
        m = a + (b - a) * 0.52
        k.lump((0, 0, 0, 99, 48, 83), lambda p, m=m: np.sqrt(sum((p[i] - m[i]) ** 2 for i in range(3))) - 3.4, BRASS)
        k.lump((0, 0, 0, 99, 6, 83), lambda p, b=b: np.maximum(np.hypot(p[0] - b[0], p[2] - b[2]) - 2.4 + p[1] * 0.3, p[1] - 4), 'gray_concrete')
    k.disc(50, 44, 42, 9, wood).disc(50, 45, 42, 9.5, BRASS)
    # The bed, the box at the back, the bellows and the board the lens is in.
    k.fill(28, 46, cz - 9, 84, 47, cz + 9, wood).fill(28, 48, cz - 9, 84, 48, cz - 8, BRASS).fill(28, 48, cz + 8, 84, 48, cz + 9, BRASS)

    def case(p):
        return cube((p[0] - 36, p[1] - cy - 3, p[2] - cz), 7, 14, 15, 0.8)
    k.body((26, 46, 24, 46, 78, 60), case, lambda x, y, z: BRASS if (y in (48, 74) or abs(z - cz) in (14, 15) and y in (47, 48, 49, 73, 74, 75)) else wood, fill='mangrove_planks')

    def folds(x):
        t = np.clip((x - 43) / 33, 0, 1)
        return 12.5 - 4.5 * t + 0.95 * np.sign(np.sin(x * math.pi / 2.2)), 13.5 - 5 * t + 0.95 * np.sign(np.sin(x * math.pi / 2.2))

    def bellows(p):
        h, w = folds(p[0])
        return np.maximum(np.maximum(np.abs(p[1] - cy - 3) - h, np.abs(p[2] - cz) - w), np.maximum(43 - p[0], p[0] - 76))
    k.body((43, 46, 24, 77, 76, 60), bellows, lambda x, y, z: 'red_terracotta' if math.sin(x * math.pi / 2.2) > 0 else 'red_wool', fill='black_wool')
    k.fill(76, 47, cz - 11, 79, 73, cz + 11, wood)
    k.lump((76, 46, 26, 92, 76, 58), lambda p: np.minimum(np.maximum(np.hypot(p[1] - cy - 3, p[2] - cz) - 7.4, np.abs(p[0] - 82) - 3.6), np.maximum(np.hypot(p[1] - cy - 3, p[2] - cz) - 8.6, np.minimum(np.abs(p[0] - 80), np.abs(p[0] - 85.4)) - 0.9)), BRASS)
    oy = cy + 3
    # It is dark in there and one picture hangs in the dark, the wrong way up.
    k.room((31, 49, cz - 13, 42, 73, cz + 13), floor='dark_oak_planks', wall='black_wool', roof='black_wool')
    low = lambda x: np.where(x < 58, 50.4, np.where(x < 68, 51.4, 52.4))  # noqa: E731
    k.room((41, 48, 26, 76, 76, 58), lambda p: np.maximum(np.maximum(np.maximum(np.abs(p[1] - oy) - folds(p[0])[0] + 2, np.abs(p[2] - cz) - folds(p[0])[1] + 2), low(p[0]) - p[1]), p[0] - 75.4), floor='dark_oak_planks', wall='black_wool', roof='black_wool')
    for x in range(41, 76):
        level = x + 8 if x < 44 else 52 if x < 56 else 53 if x < 64 else 54 if x < 70 else 55
        far = int(10.4 - 5 * min(1, max(0, (x - 43) / 33)))
        k.fill(x, 48, cz - far, x, level, cz + far, 'dark_oak_planks').air(x, level + 1, cz - far, x, level + 5, cz + far)

    def picture(u, v):
        """u to the side and v down from the top edge, where the ground is."""
        if v < 4 + (u % 7 == 3):
            return 'lime_terracotta' if (u * 3 + v * 5) % 7 else 'green_terracotta'
        for a, tall in ((2, 9), (9, 13), (17, 9)):
            if (a <= u <= a + 1 or a + 4 <= u <= a + 5) and v < 4 + tall or a - 1 <= u <= a + 6 and 4 + tall <= v < 6 + tall:
                return 'gray_concrete' if u != a else 'light_gray_concrete'
        if math.hypot(u - 14, v - 6) < 5:
            return 'ochre_froglight[axis=x]'
        return 'orange_concrete' if v < 8 else 'orange_terracotta' if v < 10 else 'yellow_terracotta' if v < 13 else 'white_terracotta' if v < 16 else 'light_blue_concrete' if v < 19 else 'light_blue_wool'
    for u in range(25):
        for v in range(21):
            for x in (29, 30):
                k.set(x, 72 - v, cz + 12 - u, picture(u, v))
    k.fill(31, 51, cz - 13, 31, 51, cz + 13, 'spruce_planks')
    # Up by the plumb line, which hangs straight. It is the only thing here that does nothing but wait.
    k.fill(50, 1, cz, 50, 52, cz, 'white_wool').lump((44, 0, 36, 56, 8, 48), lambda p: lathe((p[0] - 50, p[1], p[2] - cz), [(0, 0.4), (5, 2), (6.6, 2), (7, 0.8)]), BRASS)
    helix(k, 50, cz, 2.3, 4.6, 1, 53, 'dark_oak_slab', per=8)
    # The lens. The shutter is open.
    k.hole((74, 50, 34, 88, 70, 50), lambda p: np.maximum(np.maximum(np.hypot(p[1] - oy, p[2] - cz) - 5.6, 74 - p[0]), 56.4 - p[1]))
    k.lump((84, 50, 34, 88, 72, 50), lambda p: np.maximum(np.hypot(p[1] - oy, p[2] - cz) - 6.6, np.abs(p[0] - 85) - 0.4), 'light_blue_stained_glass')
    for x in range(75, 85):
        for z in range(cz - 5, cz + 6):
            if k.empty(x, 57, z):
                k.set(x, 56, z, 'dark_oak_planks')
    k.air(74, 57, cz - 2, 78, 60, cz + 2)
    k.loot(83, 57, cz - 3, 'west').chair(82, 57, cz + 1, 'east', 'dark_oak_stairs').chair(82, 57, cz + 3, 'east', 'dark_oak_stairs').set(83, 57, cz + 2, 'dark_oak_slab[type=top]').set(83, 58, cz + 2, 'candle[candles=3,lit=true]')
    k.note(80, 57, cz - 3, 'Exposure', 'We opened the shutter a little before dawn, to be sure of it.', 'It has not been closed. The plate must be very full by now.', facing='west')
    # The cloth, and the deck under it where they sat.
    k.fill(8, 46, cz - 12, 27, 47, cz + 12, 'dark_oak_planks')
    for x in (9, 18):
        k.fill(x, 44, cz - 13, x + 1, 45, cz + 13, 'stripped_dark_oak_wood[axis=z]')
    for z in (cz - 7, cz + 7):
        k.fill(8, 44, z, 48, 45, z + 1, 'stripped_dark_oak_wood[axis=x]')

    def cloth(p, g=0.0):
        x, y, z = p
        roof = 79 - 15 * np.clip((30 - x) / 25, 0, 1) ** 1.7 - 0.012 * (z - cz) ** 2 + 0.5 * np.sin(z * 0.7 + x * 0.2)
        fold = 1.3 * np.sin(x * 0.85 + 0.6 * np.sin(y * 0.11)) * np.clip((72 - y) / 14, 0, 1)
        wall = np.abs(z - cz) - 17.5 - fold
        back = 5.6 - 1.4 * np.sin(z * 0.8 + 0.5 * np.sin(y * 0.13)) * np.clip((66 - y) / 14, 0, 1) - x
        hem = 41.5 + 3.5 * np.sin(x * 0.31 + z * 0.23) + np.where(z > cz, -0.35 * np.clip(z - cz - 6, 0, 20) * np.clip((22 - x) / 10, 0, 1), 0) - y
        return np.maximum(np.maximum(np.maximum(y - roof, wall) + g, back + g), np.maximum(hem if not g else -99 + 0 * y, x - 33))
    box = 1, 30, 18, 34, 84, 66
    outer, inner = k.mask(box, cloth), k.mask(box, lambda p: cloth(p, 1.5))
    shell = outer.m & ~inner.m
    k.write(outer.o, shell, lambda x, y, z: None if x > 28 and y < 76 and abs(z - cz) < 16 else 'gray_wool' if math.sin(x * 0.85 + 0.6 * math.sin(y * 0.11)) > 0.75 and abs(z - cz) > 15 else {'black_wool': 5, 'black_concrete': 1}, soft=True)
    # Out of the box by the corner under the picture.
    k.air(29, 49, cz + 8, 30, 51, cz + 11).fill(27, 48, cz + 7, 30, 48, cz + 12, 'dark_oak_planks').set(31, 51, cz + 8, 'air').set(31, 51, cz + 9, 'air').set(31, 51, cz + 10, 'air').set(31, 51, cz + 11, 'air')
    for z in range(cz - 9, cz + 6, 3):
        k.chair(20, 48, z, 'east', 'spruce_stairs')
        if z % 2:
            k.set(19, 48, z + 1, 'spruce_slab[type=top]').set(19, 49, z + 1, 'candle[candles=1,lit=true]')
    k.bed(11, 48, cz - 8, 'west', 'brown').bed(11, 48, cz - 5, 'west', 'green').set(10, 48, cz - 7, 'spruce_slab[type=top]').set(10, 49, cz - 7, LANTERN).set(9, 48, cz + 2, 'barrel[facing=east]').set(9, 48, cz + 3, 'barrel[facing=up]').set(9, 49, cz + 3, LANTERN).set(9, 48, cz + 5, 'smoker[facing=east,lit=true]').set(9, 48, cz + 6, 'cauldron')
    k.loot(9, 48, cz + 1, 'east', kind='barrel').rug(14, cz - 3, 17, cz + 3, 48, 'red', 'black').set(24, 48, cz - 10, 'spruce_fence').set(24, 49, cz - 10, LANTERN)
    k.note(17, 48, cz - 5, 'Sunrise Log', 'Day 1. Sunrise expected shortly. We have the flasks and the blankets and a very good view of the place it will be.',
           'Day 2. Still expected shortly. The light is the same as yesterday. The log says to write down the time it comes up. We have written the time it is up.',
           'Day 3. We have decided to call it a long sunrise. Nobody has had to go home.', facing='west')
    # The bulb one squeezes. It hangs to the ground on its hose and somebody small has moved in.
    k.lump((60, 0, 40, 90, 60, 76), lambda p: chain_of(p, bend([(78, 55, 53), (79, 40, 58), (76, 22, 62), (70, 10, 66), (66, 6, 66)], 6, False), 0.75), 'gray_concrete', soft=True)
    k.body((54, 0, 58, 72, 14, 76), lambda p: np.maximum(egg((p[0] - 62, p[1] - 5, p[2] - 67), 6.8, 5.8, 5.8), -p[1]), {'red_concrete': 6, 'red_terracotta': 1}, fill='red_terracotta')
    k.room((55, 1, 61, 68, 9, 73), lambda p: egg((p[0] - 62, p[1] - 4.4, p[2] - 67), 5.2, 4.4, 4.4), floor='spruce_planks', wall='red_terracotta', roof='red_terracotta')
    k.pierce(62, 1, 70, 'south', 1, 2, far=6)
    k.bed(60, 1, 66, 'west', 'red').loot(65, 1, 66, 'west', kind='barrel').set(65, 1, 67, 'barrel[facing=up]').set(65, 2, 67, LANTERN)
    _meadow(k, 3, 4, 97, 80)
    return k.finish(ground=TURF)


# the hut on the sheep

def dewpond_hut(c):
    k = Titan(c.build('longestday_dewpond_hut', (109, 80, 64), 'a sheep that has come to drink, and the shepherd hut that has been on its back since it lay down in the wrong place. The pond is brimming. The kettle is on and there is nobody to pour it'))
    cz = 32
    px, pz, pr = 93, 32, 14
    for x in range(1, 108):
        for z in range(2, 62):
            if math.hypot((x - 54) / 53.5, (z - cz) / 29.5) < 1:
                d = math.hypot(x - px, z - pz)
                k.set(x, 0, z, 'water' if d < pr - 1.4 else CHALK if d < pr + 0.8 else GRASS)
                if d < pr - 1.4:
                    k.set(x, 0, z, 'water')
                elif pr - 0.6 < d < pr + 1.2 and (x * 3 + z) % 5 and x < 104:
                    k.set(x, 1, z, SARSEN if (x + z) % 3 else 'mossy_cobblestone')
    wool = {'white_wool': 7, 'white_concrete': 0} if False else {'white_wool': 8, 'light_gray_wool': 1}
    skin = {'black_concrete': 6, 'black_wool': 1}

    def fleece(p):
        x, y, z = p
        d = egg((x - 48, y - 35, z - cz), 30, 17.5, 16.5)
        d = fuse(d, egg((x - 72, y - 39, z - cz), 13, 13, 12.5), 6)
        curl = 1.1 * np.sin(x * 0.75 + 1.3 * np.sin(y * 0.4)) * np.sin(y * 0.8 + 0.7 * np.sin(z * 0.5)) + 0.9 * np.sin(z * 0.9 + x * 0.35)
        return d - curl
    legs = (30, 24), (30, 40), (67, 25), (67, 39)
    for x, z in legs:
        k.lump((x - 7, 0, z - 7, x + 7, 28, z + 7), lambda p, x=x, z=z: np.minimum(np.minimum(bar(p, (x, 0, z), (x, 26, z), 3.3), bar(p, (x, 0, z), (x, 3.4, z), 4.2, 3.6)), bar(p, (x, 17, z), (x, 27, z), 3.6, 5.6)), lambda x_, y, z_: 'gray_concrete' if y < 3 else skin)
    k.body((14, 14, 12, 90, 58, 52), fleece, wool, fill='white_wool')
    # The neck comes down to the water and the head with it.
    k.lump((66, 0, 16, 109, 52, 48), lambda p: rod(p, (74, 38, cz), (87, 15, cz), 9, 6.4) - 0.8 * np.sin(p[1] * 0.8 + p[0] * 0.4) * np.sin(p[2] * 0.8), wool)
    face = Pose((90.5, 10.5, cz), roll=0, pitch=0)

    def head(p):
        a = rod(p, (88.5, 14, cz), (97, 4.6, cz), 5.6, 3.7)
        ears = np.minimum(egg((p[0] - 85.5, p[1] - 17.4, np.abs(p[2] - cz) - 8.6), 2.4, 1.7, 5), egg((p[0] - 87, p[1] - 18, p[2] - cz), 4, 3, 4.6))
        return np.minimum(fuse(a, egg((p[0] - 99, p[1] - 3.4, p[2] - cz), 3.8, 3, 3.6), 3), ears)
    k.body((76, 0, 14, 109, 26, 50), head, skin, fill=BLACK)
    k.lump((78, 14, 24, 94, 26, 40), lambda p: egg((p[0] - 85, p[1] - 20.5, p[2] - cz), 5.2, 3.6, 5), wool)
    k.lump((6, 26, 26, 24, 44, 38), lambda p: rod(p, (19, 38, cz), (12, 28, cz), 3.4, 2.4) - 0.5 * np.sin(p[1] * 1.1), wool)
    for s in (-1, 1):
        k.lump((86, 8, 24, 96, 18, 40), lambda p, s=s: np.sqrt((p[0] - 92) ** 2 + (p[1] - 11.8) ** 2 + (p[2] - cz - s * 4.6) ** 2) - 1.7, WHITE)
        k.fill(92, 11, cz + s * 6, 92, 12, cz + s * 6, BLACK)
    # What holds the hut on, the collar with its bell and the tag in the ear. It is number eleven.
    leather = {'brown_terracotta': 5, 'brown_wool': 1}
    for x0 in (34, 51):
        k.lump((x0 - 2, 14, 12, x0 + 2, 58, 52), lambda p, x0=x0: np.maximum(np.maximum(fleece(p) - 1.3, -0.6 - fleece(p)), np.abs(p[0] - x0) - 1.5), leather)
        k.fill(x0 - 2, 34, 49, x0 + 2, 38, 49, BRASS).fill(x0 - 1, 35, 49, x0 + 1, 37, 49, leather)
    a, b = np.array((74, 38, cz), float), np.array((87, 15, cz), float)
    way = (b - a) / np.linalg.norm(b - a)
    k.lump((66, 0, 16, 109, 52, 48), lambda p: (lambda t, q: np.maximum(np.abs(t - 14) - 1.2, np.abs(q - 9.2) - 0.9))(sum((p[i] - a[i]) * way[i] for i in range(3)), np.sqrt(np.maximum(0, sum((p[i] - a[i]) ** 2 for i in range(3)) - sum((p[i] - a[i]) * way[i] for i in range(3)) ** 2))), 'red_terracotta')
    k.lump((66, 0, 24, 90, 24, 40), lambda p: lathe((p[0] - 74.4, p[1] - 12, p[2] - cz), [(0, 3.6), (1, 3.4), (4, 2.5), (6.4, 1.6), (9, 0.8)]), BRASS)
    k.fill(82, 9, 44, 90, 16, 44, YELLOW)
    for i, j in pixels('11')[0]:
        k.set(83 + i, 15 - j, 44, BLACK)
    # In by the leg, where the wool has been worn off a door.
    lx, lz = 67, 39
    k.air(lx, 1, lz + 2, lx, 3, lz + 6).set(lx, 0, lz + 5, CHALK)
    plank = 'spruce_planks'
    belly = lambda p: np.maximum(egg((p[0] - 49, p[1] - 34, p[2] - cz), 25, 13, 12.6), 27.6 - p[1])  # noqa: E731
    k.room((22, 27, 16, 78, 48, 48), belly, floor=plank, wall='white_wool', roof='white_wool')
    k.fill(64, 27, 37, 69, 27, 41, plank).air(66, 28, 38, 68, 31, 40).air(62, 28, 36, 68, 31, 41)
    winding(k, lx, lz, 1, 27, 'spruce', 'stripped_spruce_wood[axis=y]', turn=2)
    # Down through the neck into the head.
    k.room((70, 28, 29, 84, 32, 35), floor=plank, wall='light_gray_wool', roof='white_wool')
    winding(k, 82, cz, 12, 27, 'spruce', 'stripped_spruce_wood[axis=y]', turn=6)
    k.room((84, 12, cz - 3, 93, 15, cz + 3), floor=plank, wall='black_wool', roof='black_wool')
    for s in (-1, 1):
        k.fill(91, 12, cz + s * 4, 93, 13, cz + s * 5, 'air').fill(91, 12, cz + s * 5, 93, 13, cz + s * 5, 'white_stained_glass').set(92, 12, cz + s * 6, 'black_stained_glass').set(92, 11, cz + s * 6, BLACK)
    k.loot(93, 12, cz, 'west').set(93, 12, cz - 1, 'barrel[facing=up]').set(93, 13, cz - 1, LANTERN).chair(91, 12, cz + 2, 'south', 'spruce_stairs').chair(91, 12, cz - 2, 'north', 'spruce_stairs')
    k.note(88, 12, cz + 3, 'Drinking', 'It has had its mouth in the pond since we came. The pond is full. We think it has not begun yet.', 'Through the eye on the left one can see the hut in the water, and a light on in it, and somebody waving.', facing='north')
    # The inn in the wool.
    k.fill(45, 47, cz - 2, 49, 55, cz + 2, 'white_wool')
    for n, (x, z, way_, tone) in enumerate(((36, 24, 'north', 'brown'), (39, 23, 'north', 'green'), (42, 22, 'north', 'white'), (36, 40, 'south', 'white'), (39, 41, 'south', 'brown'), (42, 42, 'south', 'light_gray'))):
        k.bed(x, 28, z, way_, tone).set(x + 1, 28, z, 'spruce_slab[type=top]')
        if n % 2:
            k.set(x + 1, 29, z, 'candle[candles=2,lit=true]')
    k.table(56, 28, cz - 2, 3, 5, 'spruce', ('flower_pot', LANTERN, 'white_carpet', 'candle[candles=3,lit=true]'), chairs='spruce_stairs').stove(54, 28, 21, 'south').set(55, 28, 21, 'cauldron').set(56, 28, 21, 'barrel[facing=up]').set(56, 29, 21, LANTERN).loot(28, 28, cz, 'east', kind='barrel').set(28, 28, cz + 1, 'barrel[facing=up]').set(28, 29, cz + 1, LANTERN)
    k.rug(30, cz - 3, 34, cz + 3, 28, 'green', 'white')
    for x in (36, 60):
        k.set(x, max(y for y in range(30, 48) if k.empty(x, y, cz)), cz, HANGING)
    # The hut. It has its wheels on and could leave at any time.
    tin, frame, board = 'light_gray_concrete', 'stripped_spruce_wood[axis=y]', {'waxed_weathered_cut_copper': 1}
    x0, x1, z0, z1 = 32, 56, 26, 38
    for x in (36, 52):
        for z in (z0 - 2, z1 + 2):
            k.wheel(x, 53, z, 3.4, 'z', 'dark_oak_planks', 'spruce_planks', hub='stripped_dark_oak_wood[axis=z]', thick=1)
            k.fill(x, 53, min(z, z + (3 if z < cz else -3)), x, 53, max(z, z + (3 if z < cz else -3)), 'stripped_dark_oak_wood[axis=z]')
    k.fill(x0, 55, z0, x1, 55, z1, 'dark_oak_planks').fill(x0, 56, z0, x1 + 4, 56, z1, plank)
    k.fill(x0, 57, z0, x1, 64, z1, board).air(x0 + 1, 57, z0 + 1, x1 - 1, 67, z1 - 1)
    for x in (x0, 38, 44, 50, x1):
        for z in (z0, z1):
            k.fill(x, 57, z, x, 64, z, frame)
    for z in (cz - 2, cz + 3):
        for x in (x0, x1):
            k.fill(x, 57, z, x, 66, z, frame)
    for x in range(x0 - 1, x1 + 3):
        for dz in range(-7, 8):
            h = 64 + round(4.4 * math.sqrt(max(0, 1 - (dz / 7.6) ** 2)))
            k.set(x, h, cz + dz, tin if x % 4 else 'smooth_stone')
            if abs(dz) > 4:
                k.set(x, h - 1, cz + dz, tin)
            if x in (x0, x1):
                for y in range(64, h):
                    k.soft(x, y, cz + dz, 'waxed_weathered_cut_copper')
    for x in (40, 41, 47, 48, 53):
        for z in (z0, z1):
            k.fill(x, 59, z, x, 61, z, 'glass')
    k.fill(x0, 59, cz - 1, x0, 61, cz + 2, 'glass').air(x1, 57, cz - 1, x1, 59, cz + 1)
    k.fill(x1 + 1, 57, z0, x1 + 4, 57, z0, 'spruce_fence').fill(x1 + 1, 57, z1, x1 + 4, 57, z1, 'spruce_fence')
    winding(k, 47, cz, 28, 56, 'spruce', 'stripped_spruce_wood[axis=y]', turn=3)
    k.fill(34, 57, z0 + 1, 34, 69, z0 + 1, 'polished_blackstone_wall').set(34, 57, z0 + 1, 'smoker[facing=south,lit=true]').set(34, 70, z0 + 1, 'campfire[lit=true,signal_fire=false,facing=south]')
    k.set(34, 58, z0 + 1, 'polished_blackstone_wall').set(35, 57, z0 + 1, 'smoker[facing=south,lit=true]').set(35, 58, z0 + 1, 'decorated_pot[facing=south]').set(36, 57, z0 + 1, 'barrel[facing=up]').set(37, 57, z0 + 1, 'cauldron')
    k.bed(34, 57, z1 - 1, 'west', 'green').set(33, 57, z1 - 2, 'spruce_slab[type=top]').set(33, 58, z1 - 2, LANTERN).loot(37, 57, z1 - 1, 'north').set(38, 57, z1 - 1, 'barrel[facing=north]').set(39, 57, z1 - 1, 'bookshelf').set(39, 58, z1 - 1, 'flower_pot')
    k.table(52, 57, z1 - 3, 2, 2, 'spruce', ('flower_pot', 'potted_cornflower'), chairs='spruce_stairs').rug(37, cz - 2, 42, cz + 1, 57, 'green', 'white').set(40, 67, cz, HANGING).set(52, 67, cz, HANGING).set(44, 57, z0 + 1, 'loom[facing=south]').set(43, 57, z0 + 1, 'white_wool').set(43, 58, z0 + 1, 'white_wool')
    k.note(50, 57, z0 + 1, 'The Hut', 'Kettle on. Two cups out. The pond is brimming and the grass beside it has not grown since I got here. Sheep come and go and are never the same sheep.',
           'We were told to keep the hut warm for people coming to see the sunrise. I have kept it warm for a long time.', facing='south')
    # Down over the shoulder, for whoever would rather walk.
    k.trail([(60, 57, cz), (64, 55, cz), (68, 54, cz)], 3, 'spruce_slab', plank)
    _meadow(k, 2, 3, 80, 60)
    return k.finish(ground=TURF)


# the barrow

def barrow(c):
    k = Titan(c.build('longestday_barrow', (109, 42, 72), 'the one of the party who lay down for a minute. The turf has grown over him like a blanket and he has his hat over his face. There is a door in his side with a stone in it, '
                      'and a line on the stone that waits for a shadow'))
    cz = 34
    X, Z = np.meshgrid(np.arange(109), np.arange(72), indexing='ij')
    X, Z = X.astype(float), Z.astype(float)

    def ridge(points, z0, wide, sharp=2.0):
        xs = [p[0] for p in points]
        hs = np.interp(X, xs, [p[1] for p in points], left=0, right=0)
        ws = np.interp(X, xs, [p[2] for p in points]) if len(points[0]) > 2 else wide
        zs = np.interp(X, xs, [p[3] for p in points]) if len(points[0]) > 3 else z0
        return hs * np.exp(-(np.abs(Z - zs) / ws) ** sharp)
    torso = ridge(((44, 0, 13), (49, 9, 14), (56, 17, 15), (64, 21, 16), (72, 18.6, 17), (79, 15, 18), (84, 10, 17), (88, 0, 16)), cz, 0, 2.3)
    flat = ridge(((11, 0, 6), (13, 12, 6), (17, 14.4, 6.4), (22, 11, 7), (28, 9, 7.4), (38, 9.6, 8), (50, 13, 9), (57, 0, 9)), cz + 8, 0, 3)
    knee = ridge(((17, 0, 7, 25), (20, 5.4, 7.4, 25), (25, 8, 8, 25), (30, 17, 8.6, 24), (34, 25, 9, 24), (37, 28, 9.4, 24), (41, 27.4, 9.6, 24.6), (46, 22, 10, 26), (54, 12, 11, 28), (62, 0, 11, 30)), 0, 0, 2.8)
    h = np.maximum(np.maximum(torso, flat), knee)
    h = np.log(np.exp(torso * 0.6) + np.exp(flat * 0.6) + np.exp(knee * 0.6)) / 0.6 - math.log(3) / 0.6
    h += 0.5 * np.sin(X * 0.5 + Z * 0.23) * np.clip(h / 6, 0, 1)
    high = np.where(h > 0.6, np.round(h), 0).astype(int)
    for x in range(1, 108):
        for z in range(2, 70):
            if ((x - 54) / 54) ** 4 + ((z - 36) / 34) ** 4 > 1:
                continue
            y = high[x, z] if x < 88 else 0
            for j in range(0, y):
                k.set(x, j, z, CHALK)
            near = min(high[max(0, x - 1), z], high[min(108, x + 1), z], high[x, max(0, z - 1)], high[x, min(71, z + 1)]) if x < 88 else 0
            for j in range(max(0, min(y, near) - 1), y):
                k.set(x, j, z, GRASS)
            k.set(x, y, z, GRASS)
    # The sheet turned down, the pillow, the head and the hat on it.
    fold = lambda x, z: 79 < x < 85 + 0.8 * math.sin(z * 0.4)  # noqa: E731
    for x in range(78, 88):
        for z in range(8, 62):
            if fold(x, z) and high[x, z] > 0:
                k.set(x, high[x, z], z, 'white_wool' if x < 84 else CARD).set(x, high[x, z] + 1, z, 'white_wool' if (x + z // 3) % 9 else CARD)
    k.body((80, 0, 6, 109, 12, 64), lambda p: cube((p[0] - 94.5, p[1] - 2.5, p[2] - cz), 12.5, 5.4 - 1.6 * np.exp(-(((p[0] - 93) / 7) ** 2 + ((p[2] - cz) / 9) ** 2)), 20, 4.6), lambda x, y, z: 'light_blue_wool' if (z - cz) % 6 == 0 else 'white_wool', fill=CHALK)
    skull = lambda p: fuse(egg((p[0] - 93, p[1] - 12, p[2] - cz), 8.4, 8.6, 7.8), egg((p[0] - 86.5, p[1] - 11, p[2] - cz), 4.6, 5.4, 5.6), 3)  # noqa: E731
    k.body((80, 2, 22, 104, 24, 48), skull, CHALK, fill=CHALK)
    k.lump((80, 2, 20, 104, 24, 50), lambda p: np.minimum(egg((p[0] - 94, p[1] - 11, np.abs(p[2] - cz) - 8), 2.4, 3, 1.6), 9 + 0 * p[1]), CHALK)
    hat = Pose((93.5, 20.4, cz + 1), roll=9, pitch=4)
    straw = {'hay_block[axis=x]': 0, 'yellow_terracotta': 1, 'smooth_sandstone': 3} if False else {'smooth_sandstone': 5, 'yellow_terracotta': 1}

    def brim(p):
        u, v, w = hat.into(p)
        r = np.hypot(u, w)
        disc = np.maximum(r - 14, np.abs(v + 0.012 * (r - 7) ** 2 * (r > 7)) - 0.8)
        crown = np.maximum(r - 7.8 + 0.09 * v, np.maximum(-v, v - 6.4))
        return np.minimum(disc, crown)

    def weave(x, y, z):
        u, v, w = hat.into((x, y, z))
        if 0.7 < v < 3 and math.hypot(u, w) > 6.4 and math.hypot(u, w) < 8.6:
            return 'red_concrete'
        return straw
    k.lump((74, 10, 14, 109, 34, 56), brim, weave)
    # One foot looks out at the end.
    k.lump((2, 0, 30, 18, 24, 54), lambda p: fuse(egg((p[0] - 10.5, p[1] - 7.5, p[2] - cz - 8), 3.2, 8.6, 4.8), egg((p[0] - 12, p[1] - 3.4, p[2] - cz - 8), 5, 3.6, 4), 3), CHALK)
    for n, (dz, r, up) in enumerate(((-3.6, 2, 16.6), (-0.6, 1.6, 17), (1.8, 1.4, 16.2), (3.8, 1.3, 15), (5.4, 1.2, 13.4))):
        k.lump((4, 8, 30, 18, 22, 54), lambda p, dz=dz, r=r, up=up: np.sqrt((p[0] - 10) ** 2 + (p[1] - up) ** 2 + (p[2] - cz - 8 - dz) ** 2) - r, CHALK)
    # An arm lies over it all, in a striped sleeve.
    A, B, C = (81, 10, cz + 14), (70, 9.6, cz + 20), (62, 20.6, cz + 7)
    k.lump((54, 4, 30, 88, 30, 62), lambda p: np.minimum(rod(p, A, B, 4.4, 3.8), rod(p, B, C, 3.8, 3)), lambda x, y, z: 'light_blue_wool' if (x + z) % 4 < 2 else 'white_wool')
    k.lump((50, 14, 26, 70, 30, 48), lambda p: np.minimum(egg((p[0] - 59.6, p[1] - 22.4, p[2] - cz - 2), 3.4, 1.9, 3.8), np.minimum.reduce([rod(p, (58, 22.6, cz + dz), (53.4 + abs(dz) * 0.2, 21, cz + dz * 1.5 - 3), 1, 0.8) for dz in (-1.8, 0.4, 2.4, 4.4)])), CHALK)
    # The door in his side. The stone opens when the long shadow lies over the line on it.
    dx, front = 54, cz + 16
    stone = {SARSEN: 8, 'cobblestone': 1}
    k.fill(dx - 2, 1, cz + 4, dx + 2, 5, front + 1, stone).air(dx - 2, 1, front + 2, dx + 2, 7, front + 5)
    for x, w, tall in ((dx - 4, 2, 8), (dx + 3, 2, 8), (dx - 9, 4, 6), (dx + 6, 4, 6)):
        k.fill(x, 0, front, x + w - 1, tall - (x + w > dx + 7 or x < dx - 6), front + 1, stone).set(x, tall + 1 - (x + w > dx + 7 or x < dx - 6), front, stone)
    k.fill(dx - 5, 8, front - 1, dx + 5, 9, front + 2, stone).fill(dx - 1, 0, cz + 2, dx + 1, 0, front + 5, 'smooth_stone')
    k.air(dx - 1, 1, cz + 2, dx + 1, 3, front + 5).fill(dx - 1, 1, front - 2, dx + 1, 3, front - 2, 'chiseled_stone_bricks')
    k.set(dx - 2, 3, front - 5, LANTERN).set(dx + 2, 3, front - 5, LANTERN).set(dx - 2, 4, front - 5, stone).set(dx + 2, 4, front - 5, stone)
    # The great room in the belly, the one under the ribs where it still goes, and the way between them.
    hollow = {'smooth_stone': 1}  # noqa: F841
    k.room((52, 1, 22, 75, 15, 46), lambda p: np.maximum(egg((p[0] - 62, p[1] - 1, p[2] - cz), 9.4, 13, 10), 1 - p[1]), floor='smooth_stone', wall=stone, roof=stone)
    k.room((70, 1, 24, 86, 12, 44), lambda p: np.maximum(egg((p[0] - 78, p[1] - 1, p[2] - cz), 5.4, 10, 7), 1 - p[1]), floor='smooth_stone', wall='red_terracotta', roof='red_terracotta')
    k.air(dx - 1, 1, cz + 2, dx + 1, 3, cz + 6).fill(70, 0, cz - 1, 74, 0, cz + 1, 'smooth_stone').air(70, 1, cz - 1, 74, 3, cz + 1)
    for x, z in ((57, cz - 5), (57, cz + 6), (67, cz - 5), (67, cz + 5)):
        top = max(y for y in range(1, 14) if k.empty(x, y, z))
        k.fill(x, 1, z, x, top, z, SARSEN).fill(x - 1, top - 1, z, x + 1, top, z, SARSEN)
    k.loot(62, 1, cz - 7, 'south').set(61, 1, cz - 7, 'decorated_pot[facing=south]').set(63, 1, cz - 7, 'decorated_pot[facing=south]').set(64, 1, cz - 7, 'raw_gold_block').set(60, 1, cz - 7, LANTERN)
    k.rug(60, cz - 2, 64, cz + 2, 1, 'red', 'yellow').bench(59, 1, cz + 7, 'north', 3, 'spruce_stairs').set(66, 1, cz + 7, 'barrel[facing=up]').set(66, 2, cz + 7, LANTERN).set(62, 13, cz, CHAIN).set(62, 12, cz, CHAIN).set(62, 11, cz, HANGING)
    k.ball(78, 8, cz, 2.4, {'red_concrete': 4, 'red_wool': 2}).set(78, 6, cz, 'redstone_lamp[lit=true]').set(76, 8, cz, 'redstone_lamp[lit=true]').set(80, 8, cz, 'redstone_lamp[lit=true]').set(78, 8, cz + 2, 'redstone_lamp[lit=true]').set(78, 8, cz - 2, 'redstone_lamp[lit=true]')
    k.loot(78, 1, cz - 5, 'south', kind='barrel').set(77, 1, cz - 5, 'barrel[facing=up]').bed(79, 1, cz + 4, 'south', 'red')
    k.note(76, 1, cz + 4, 'Under the Ribs', 'It still goes in here, once an hour or so. We were told to be quiet and we are.', 'He turned over at some point. All the tea things are on one side now.', facing='north')
    # In by the mouth, which is open. He snores a little.
    k.air(80, 10, cz - 1, 89, 12, cz + 1).fill(83, 9, cz - 1, 89, 9, cz + 1, 'red_wool').fill(81, 13, cz - 1, 84, 13, cz + 1, CHALK)
    k.air(88, 1, cz, 89, 11, cz).fill(89, 1, cz - 1, 90, 11, cz + 1, CHALK).fill(82, 0, cz - 1, 89, 0, cz + 1, 'smooth_stone').air(82, 1, cz - 1, 87, 3, cz + 1).air(88, 1, cz, 88, 9, cz)
    k.ladder(88, cz, 1, 9, 'west', CHALK)
    # Up in the knee somebody keeps a look-out.
    kx, kz = 37, 24
    k.room((41, 1, 24, 56, 3, 32), lambda p: np.abs((p[2] - 25.5) - (p[0] - 42) * 0.36) - 1.5, floor='smooth_stone', wall=stone, roof=stone)
    k.room((kx - 5, 1, kz - 5, kx + 5, 5, kz + 5), lambda p: np.hypot(p[0] - kx, p[2] - kz) - 4.4, floor='smooth_stone', wall=stone, roof=stone)
    k.air(kx + 2, 1, kz, 44, 3, kz + 2).fill(kx + 2, 0, kz, 44, 0, kz + 2, 'smooth_stone')
    winding(k, kx, kz, 1, 16, 'spruce', 'stripped_spruce_wood[axis=y]', turn=1)
    k.room((kx - 5, 17, kz - 5, kx + 5, 22, kz + 5), lambda p: np.maximum(egg((p[0] - kx, p[1] - 17, p[2] - kz), 4.8, 5.6, 4.8), 17 - p[1]), floor='spruce_planks', wall='stripped_spruce_wood[axis=y]', roof='spruce_planks')
    winding(k, kx, kz, 1, 16, 'spruce', 'stripped_spruce_wood[axis=y]', turn=1)
    for way_, x, z in (('south', kx, kz + 4), ('north', kx, kz - 4), ('west', kx - 4, kz)):
        k.pierce(x, 18, z, way_, 1, 2, far=12)
    k.loot(kx + 3, 17, kz + 2, 'west', kind='barrel').set(kx + 3, 17, kz - 2, 'barrel[facing=up]').set(kx + 3, 18, kz - 2, LANTERN)
    # What he keeps under his hat.
    k.fill(93, 7, cz + 16, 93, 19, cz + 16, 'stripped_birch_wood[axis=y]').ladder(93, cz + 17, 9, 19, 'south').air(93, 20, cz + 15, 93, 23, cz + 17).set(93, 19, cz + 15, 'smooth_sandstone')
    k.trail([(106, 1, cz + 25), (93, 8, cz + 25), (93, 8, cz + 19)], 3, 'smooth_quartz_slab', 'smooth_quartz', under=(WHITE, 7))
    k.room((87, 21, 28, 100, 26, 42), lambda p: (lambda q: np.maximum(np.hypot(q[0], q[2]) - 6, np.maximum(0.7 - q[1], q[1] - 5.2)))(hat.into(p)), floor='smooth_sandstone', wall='smooth_sandstone', roof='smooth_sandstone')
    k.pierce(93, 22, 39, 'south', 1, 2, far=8)
    for x, z, what in ((96, 32, 'loot'), (91, 31, 'barrel[facing=up]'), (92, 37, 'bed')):
        y = min(y for y in range(20, 25) if k.empty(x, y, z))
        if what == 'loot':
            k.loot(x, y, z, 'south', kind='barrel').set(x + 1, y, z, 'barrel[facing=up]').set(x + 1, y + 1, z, LANTERN)
        elif what != 'bed':
            k.set(x, y, z, what).set(x, y + 1, z, 'candle[candles=3,lit=true]')
    k.air(dx - 5, 1, front + 2, dx + 5, 7, front + 9)
    k.note(dx + 3, 1, front + 4, 'The Door Stone', 'The stone in the passage has one line carved across it. We could not open it. We sat down to think.',
           'It opened by itself. The shadow of the big arch had come round and was lying across it. It took eleven minutes and nobody saw it move.',
           'Take what is in there. It is dry and it is very still. We left the lamps lit. Somebody should.', facing='south')
    _meadow(k, 2, 3, 106, 69)
    return k.finish(ground=TURF)


# the dial without a sun

def sunless_ring(c):
    k = Titan(c.build('longestday_sunless_ring', (109, 68, 109), 'a sundial as large as a village green with a ring of stones for its hours. Its shadow has nowhere to go because the sun does not move, so it walks. '
                      'On the western side a pale slab has been laid out for it to lie down on'))
    cx = cz = 54
    bronze = {'waxed_oxidized_cut_copper': 5, 'waxed_weathered_cut_copper': 2}
    gilt = 'yellow_concrete'
    plate = {'waxed_weathered_cut_copper': 1, 'waxed_oxidized_cut_copper': 6}
    for x in range(1, 108):
        for z in range(1, 108):
            d = math.hypot(x - cx, z - cz)
            if d > 53.4:
                continue
            a = math.atan2(z - cz, x - cx) / TAU
            what = GRASS
            if d < 40.5:
                what = plate
                if d > 39.3 or 31 < d < 32.2:
                    what = gilt
                elif 14.4 < d < 15.6:
                    what = 'waxed_oxidized_copper'
                elif d > 5 and min(abs((a * 24 + 0.5) % 1 - 0.5) / 24 * TAU * d, 9) < 0.6 and (d < 31 or (round(a * 24) % 2 == 0)):
                    what = gilt if round(a * 24) % 2 == 0 else 'waxed_exposed_cut_copper'
                elif d < 5:
                    what = gilt if d > 3.8 else CHALK
            k.set(x, 0, z, what)
    # Where it may lie down.
    k.fill(cx - 21, 0, cz - 8, cx - 10, 0, cz + 8, CHALK).fill(cx - 20, 0, cz - 7, cx - 11, 0, cz + 7, 'smooth_quartz').fill(cx - 18, 0, cz - 5, cx - 13, 0, cz + 5, CHALK)
    # The hours. They stand where they always stood, four on their own and eight in pairs with one across.
    names = 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'I', 'II', 'III'
    pairs = {0: 1, 3: 4, 6: 7, 9: 10}
    stones = {}
    for n in range(12):
        a = (n + 0.5) / 12 * TAU
        x, z = cx + 36 * math.cos(a), cz + 36 * math.sin(a)
        tall = 15 if n in pairs or n in pairs.values() else 17 + n % 3
        stones[n] = round(x), round(z), tall
        face = Pose((round(x), 0, round(z)), yaw=math.degrees(a))
        k.body((x - 8, 0, z - 8, x + 8, tall + 2, z + 8), lambda p, f=face, t=tall: (lambda q: cube((q[0], q[1] - t / 2 + 0.5, q[2]), 3.1 - 0.4 * np.clip(q[1] / t, 0, 1), t / 2, 4.3 - 0.5 * np.clip(q[1] / t, 0, 1), 1))(f.into(p)), STONE, fill=SARSEN)
        said, wide = pixels(names[n])
        px, pz = cx + 25.5 * math.cos(a), cz + 25.5 * math.sin(a)
        for i, j in said:
            k.set(round(px - wide / 2 + i + 0.5), 0, round(pz - 2 + j), WHITE)
    for m, n in pairs.items():
        (x0, z0, t), (x1, z1, _) = stones[m], stones[n]
        mid = Pose(((x0 + x1) / 2, t + 1.5, (z0 + z1) / 2), yaw=math.degrees(math.atan2(z1 - z0, x1 - x0)))
        k.body((min(x0, x1) - 8, t - 1, min(z0, z1) - 8, max(x0, x1) + 8, t + 5, max(z0, z1) + 8), lambda p, f=mid: (lambda q: cube(q, 13.4, 1.6, 3.2, 0.8))(f.into(p)), STONE, fill=SARSEN)
    # The thing that throws the shadow. It stands to the north and leans over the middle, and it can be walked up.
    toe, tip, foot = 101, 12, 2.0
    rise = (50 - foot) / (toe - tip)
    top = lambda z: foot + (toe - z) * rise  # noqa: E731

    def fin(p):
        x, y, z = p
        t = top(z)
        belly = 4.5 + 13 * np.clip((30 - z) / 18, 0, 1) ** 2 + 7 * np.clip((z - 80) / 20, 0, 1) ** 2
        web = np.maximum(np.maximum(y - t + 1, t - belly - y), np.abs(x - cx) - 1.2)
        rail = np.maximum(np.abs(y - t + 1.6) - 1, np.abs(x - cx) - 2.4)
        return np.maximum(np.minimum(web, rail), np.maximum(z - toe, 8 - z))
    k.lump((48, 0, 6, 60, 58, 103), fin, lambda x, y, z: gilt if y > top(z) - 2.4 and abs(x - cx) == 2 else gilt if abs(x - cx) == 1 and abs(y - (top(z) - 4.2 - 13 * max(0, min(1, (30 - z) / 18)) ** 2 - 7 * max(0, min(1, (z - 80) / 20)) ** 2)) < 0.8 else bronze)
    k.trail([(cx, foot, toe), (cx, 50, tip)], 3, 'waxed_oxidized_cut_copper_slab', 'waxed_oxidized_cut_copper')
    k.fill(cx - 2, 0, 94, cx + 2, 1, 103, SARSEN).fill(cx - 1, 1, 103, cx + 1, 1, 104, SARSEN).set(cx, 2, 103, 'air')
    # Its foot: a house of three stones with room for what comes up, a stair on one side and a bed on the other.
    k.fill(42, 0, 3, 66, 9, 20, STONE).fill(41, 9, 2, 67, 10, 21, SARSEN)
    k.fill(cx - 3, 11, 6, cx + 3, 47, 15, bronze).fill(cx - 3, 11, 6, cx + 3, 11, 15, gilt).fill(cx - 3, 46, 6, cx + 3, 46, 15, gilt)
    k.fill(cx - 4, 0, 6, cx + 4, 0, 24, 'smooth_stone').air(cx - 4, 1, 6, cx + 4, 6, 21).fill(cx - 4, 7, 21, cx + 4, 8, 21, SARSEN)
    k.air(43, 1, 5, 48, 6, 18).fill(43, 0, 5, 48, 0, 18, 'spruce_planks').air(60, 1, 5, 65, 6, 18).fill(60, 0, 5, 65, 0, 18, 'spruce_planks')
    k.air(49, 1, 12, 49, 3, 13).air(59, 1, 12, 59, 3, 13)
    winding(k, 45, 7, 1, 10, 'spruce', 'stripped_spruce_wood[axis=y]', turn=3)
    k.air(cx - 2, 11, 7, cx + 2, 45, 14)
    winding(k, cx, 11, 11, 47, 'waxed_cut_copper', 'waxed_oxidized_cut_copper', turn=5)
    for y in (22, 34):
        k.pierce(cx + 2, y, 9, 'east', 1, 3, glass='glass').pierce(cx - 2, y, 9, 'west', 1, 3, glass='glass')
    k.pierce(cx - 2, 11, 12, 'west', 2, 3)
    k.fill(cx - 3, 48, 6, cx + 3, 49, 15, bronze)
    k.air(cx - 1, 11, 10, cx + 1, 53, 12)
    winding(k, cx, 11, 11, 49, 'waxed_cut_copper', 'waxed_oxidized_cut_copper', turn=5)
    k.set(cx, 50, 11, 'waxed_oxidized_cut_copper')
    # The only sun here that has ever closed its eyes.
    face = {(-3, 1): 1, (-2, 0): 1, (-4, 0): 0, (-1, 1): 1, (1, 1): 1, (2, 0): 1, (3, 1): 1, (-2, -3): 1, (-1, -4): 1, (0, -4): 1, (1, -4): 1, (2, -3): 1}

    def sun(p):
        d, a = np.hypot(p[0] - cx, p[1] - 58), np.arctan2(p[1] - 58, p[0] - cx)
        return np.maximum(d - 6.2 - np.where(np.cos(a * 12) > 0.1, 2.6, 0), np.abs(p[2] - 7.5) - 1.2)
    k.lump((40, 48, 5, 68, 67, 10), sun, lambda x, y, z: 'orange_terracotta' if face.get((x - cx, y - 58)) else 'yellow_concrete' if math.hypot(x - cx, y - 58) < 6.3 else 'yellow_terracotta')
    k.loot(cx + 2, 50, 13, 'west').set(cx - 2, 50, 13, 'barrel[facing=up]').set(cx - 2, 51, 13, LANTERN)
    k.note(cx - 2, 50, 11, 'The Dial', 'It is a good dial. It has been right ever since it was put up.', 'It has been right about the same thing the whole time.', facing='east')
    # One of the stones is hollow, and the slab on it leads to its neighbour.
    (sx, sz, _), (tx, tz, _) = stones[7], stones[6]
    winding(k, sx, sz, 1, 18, 'cobblestone', SARSEN, turn=4)
    k.pierce(sx - 1, 1, sz, 'west', 1, 3, far=8)
    k.loot(tx, 19, tz, 'east', kind='barrel').set(tx, 19, tz + 1, SARSEN).set(tx, 20, tz + 1, LANTERN)
    for n in range(12):
        a = n / 12 * TAU + 0.08
        x, z = round(cx + 30 * math.cos(a)), round(cz + 30 * math.sin(a))
        if abs(x - cx) > 4:
            k.set(x, 1, z, SARSEN).set(x, 2, z, LANTERN)
    # The two rooms in the foot.
    k.bed(44, 1, 17, 'south', 'light_blue').bed(47, 1, 17, 'south', 'white').set(45, 1, 18, 'spruce_slab[type=top]').set(45, 2, 18, LANTERN).set(43, 1, 11, 'smoker[facing=east,lit=true]').set(43, 1, 12, 'cauldron').set(43, 1, 13, 'barrel[facing=up]').loot(48, 1, 9, 'west', kind='barrel').set(46, 6, 14, HANGING)
    k.desk(63, 1, 5, 'south', 3, 'spruce').loot(65, 1, 12, 'west', kind='barrel').set(65, 1, 13, 'barrel[facing=up]').set(65, 2, 13, LANTERN).set(65, 1, 17, 'spruce_slab[type=top]').set(65, 2, 17, 'potted_cornflower').set(62, 6, 14, HANGING).bed(61, 1, 17, 'south', 'green')
    k.stand(64, 1, 15, 90, 'longestday_midsummer')
    k.note(cx + 9, 1, 86, 'The Late Shadow', 'It is the shadow of the tallest arch and the sun has not moved, so it has nowhere to go. It walks round the ring the wrong way, very slowly, and the grass is cold where it has been.',
           'Take a lamp. Walk behind it and it will hurry on. Walk it round to the pale slab on the west side and it lies down. It looks relieved.', facing='south')
    k.lair((cx, 1, cz), (cx, 1, 12))
    _meadow(k, 2, 2, 106, 106)
    return k.finish(ground=TURF)


# the early bird

def early_bird(c):
    k = Titan(c.build('longestday_early_bird', (84, 100, 60), 'the cock that was going to say so when the sun came up. It has breathed in and stretched its neck and it is holding that breath. It stands on a gate, because that is where they stand'))
    cx, cz = 42, 30
    for x in range(2, 82):
        for z in range(3, 57):
            if math.hypot((x - cx) / 39.5, (z - cz) / 26.5) < 1:
                k.set(x, 0, z, GRASS)
    # The gate it stands on, five bars and a brace.
    wood = {'stripped_oak_wood[axis=x]': 1, 'oak_planks': 5}
    for x in (6, 77):
        k.fill(x - 2, 0, cz - 2, x + 2, 27, cz + 2, {'stripped_oak_wood[axis=y]': 4, 'oak_planks': 1}).fill(x - 3, 28, cz - 3, x + 3, 28, cz + 3, 'oak_planks').fill(x - 1, 29, cz - 1, x + 1, 29, cz + 1, 'oak_planks')
    for y in (4, 9, 14, 19):
        k.fill(9, y, cz - 1, 74, y + 1, cz, wood)
    k.fill(9, 24, cz - 4, 74, 26, cz + 4, wood)
    for x in (12, 41, 70):
        k.fill(x, 3, cz + 1, x + 2, 25, cz + 1, 'oak_planks')
    k.air(58, 22, cz + 1, 74, 28, cz + 4)
    k.lump((9, 0, cz + 1, 75, 28, cz + 3), lambda p: np.maximum(np.abs((p[1] - 0.6) - (p[0] - 12) * 0.4) - 1.5, np.abs(p[2] - cz - 2) - 1.1), 'oak_planks')
    # The bird. Legs with their spurs, the breast, the wing, the ruff and all of the tail.
    horn = {'yellow_concrete': 5, 'yellow_terracotta': 2}
    for x, z in ((37, cz - 3), (46, cz + 3)):
        k.lump((x - 8, 26, z - 6, x + 8, 48, z + 6), lambda p, x=x, z=z: np.minimum(np.minimum(np.maximum(np.maximum(np.abs(p[0] - x), np.abs(p[2] - z)) - 1.4, 27 - p[1]), np.minimum(rod(p, (x, 27.6, z), (x + 6, 27.2, z + 1.6), 1.2, 0.8), np.minimum(rod(p, (x, 27.6, z), (x + 6, 27.2, z - 1.6), 1.2, 0.8), rod(p, (x, 27.6, z), (x - 5, 27.4, z), 1.2, 0.8)))), rod(p, (x, 33, z), (x - 4, 34.5, z), 1, 0.5)), horn)
        k.lump((x - 8, 34, z - 7, x + 8, 52, z + 7), lambda p, x=x, z=z: rod(p, (x, 38, z), (x - 1, 47, z), 3, 5.4), {'brown_terracotta': 3, 'red_terracotta': 2})
    body = Pose((40, 51, cz), roll=0)

    def tilt(p, deg=24):
        a = math.radians(deg)
        x, y = p[0] - 40, p[1] - 51
        return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a), p[2] - cz

    def breast(p):
        u, v, w = tilt(p)
        return egg((u, v, w), 18.5, 12.6, 11.4)

    def ruff(p):
        return fuse(rod(p, (50, 57, cz), (57.4, 80, cz), 9.4, 5.6), egg((p[0] - 59, p[1] - 82, p[2] - cz), 6.4, 5.8, 5.4), 3)

    def feathers(x, y, z):
        u, v, w = tilt((x, y, z))
        if abs(w) > 6 and -14 < u < 9 and -7 + abs(u + 4) * 0.2 < v < 6:
            row = int(u + 40 + abs(v) * 0.5) % 6
            return 'blue_terracotta' if 2 < u < 5 else 'black_concrete' if row == 0 else 'brown_terracotta' if u < 2 else 'orange_terracotta'
        n = noise(x, y, z, 1.6)
        return 'red_terracotta' if n > 0.1 else 'brown_terracotta' if n < -0.45 else 'terracotta'

    def hackle(x, y, z):
        s = math.sin((math.atan2(z - cz, x - 54) * 9) + y * 0.3)
        return 'orange_concrete' if s > 0.5 else 'yellow_terracotta' if s > -0.5 else 'orange_terracotta'
    k.body((16, 32, 14, 66, 72, 46), breast, feathers, fill='red_terracotta')
    k.body((38, 46, 18, 70, 92, 42), ruff, hackle, fill='orange_terracotta')
    for n, (dz, far, up, tone) in enumerate(((0, 24, 30, 'dark_prismarine'), (-3, 22, 26, 'green_concrete'), (3, 22, 26, 'green_concrete'), (-5, 19, 20, 'dark_prismarine'), (5, 19, 20, 'dark_prismarine'), (-2, 25, 18, 'black_concrete'), (2, 25, 18, 'black_concrete'), (0, 27, 10, 'dark_prismarine'))):
        pts = [(27 - far * t * (1.25 - 0.45 * t) * 0.9, 53 + up * math.sin(min(1, t * 1.25) * math.pi * 0.62) - 12 * max(0, t - 0.6) * 2.2, cz + dz * (0.6 + t)) for t in (q / 12 for q in range(13))]
        k.lump((0, 34, 10, 34, 99, 50), lambda p, pts=pts: chain_of(p, pts, 3.1, 1.2), {tone: 4, 'black_concrete': 1})
    # Comb, eye, beak and the rest of the face.
    crimson = {'red_concrete': 6, 'red_wool': 1}
    k.lump((48, 80, cz - 2, 70, 99, cz + 2), lambda p: np.maximum(np.minimum.reduce([rod(p, (58 + a * 0.4, 84, cz), (57 + a, 90.4 + h, cz), 2.6, 1) for a, h in ((-5, 0), (-1.6, 2.4), (2, 3), (5.4, 1.4))]), np.abs(p[2] - cz) - 1.1), crimson)
    k.lump((58, 68, cz - 4, 70, 82, cz + 4), lambda p: np.minimum(egg((p[0] - 63.4, p[1] - 75, p[2] - cz + 1.6), 1.8, 4.2, 1.4), egg((p[0] - 63.4, p[1] - 75, p[2] - cz - 1.6), 1.8, 4.2, 1.4)), crimson)
    k.lump((60, 74, 22, 82, 98, 38), lambda p: np.minimum(rod(p, (63, 84.4, cz), (75, 91.6, cz), 3, 0.8), rod(p, (63, 80.4, cz), (73, 81.6, cz), 2.6, 1.2)), horn)
    for s in (-1, 1):
        k.lump((56, 78, 22, 66, 88, 38), lambda p, s=s: np.sqrt((p[0] - 61) ** 2 + (p[1] - 83.6) ** 2 + (p[2] - cz - s * 4.6) ** 2) - 1.6, 'orange_concrete')
        k.set(61, 84, cz + s * 6, BLACK).set(62, 84, cz + s * 6, BLACK)
    # In by the leg. The breast is full of the breath it took and of people who meant to be out of the way when it lets it go.
    lx, lz = 46, cz + 3
    plank = 'spruce_planks'
    k.room((20, 40, 16, 62, 66, 44), lambda p: (lambda q: np.maximum(egg(q, 15.8, 10.2, 9), 46.6 - p[1]))(tilt(p)), floor=plank, wall='red_wool', roof='red_wool')
    k.fill(lx + 1, 27, lz, lx + 1, 46, lz, 'stripped_birch_wood[axis=y]').ladder(lx + 2, lz, 27, 46, 'east').air(lx + 2, 47, lz, lx + 2, 50, lz)
    k.room((50, 47, cz - 4, 58, 60, cz + 4), lambda p: np.hypot(p[0] - 54, p[2] - cz) - 3.6, floor=plank, wall='red_wool')
    k.room((52, 82, cz - 5, 66, 88, cz + 5), lambda p: np.maximum(egg((p[0] - 58.6, p[1] - 82, p[2] - cz), 5.2, 5, 4.4), 81.6 - p[1]), floor=plank, wall='orange_wool', roof='orange_wool')
    winding(k, 54, cz, 47, 81, 'spruce', 'stripped_spruce_wood[axis=y]', turn=1)
    for x in range(60, 74):
        k.air(x, 83, cz - 1, x, 84 + max(0, x - 62) // 3 + 1, cz + 1)
        for dz in (-1, 0, 1):
            if x > 61:
                k.set(x, 82, cz + dz, 'yellow_concrete' if x > 63 else plank)
        if 63 < x < 71:
            k.set(x, 83, cz, 'pink_carpet')
    k.air(60, 82, cz - 1, 61, 86, cz + 1).fill(55, 81, cz - 1, 55, 81, cz, plank)
    k.loot(72, 83, cz, 'west').note(62, 83, cz - 1, 'Any Moment', 'From here one can see all of the sun. It is not going to do anything.', 'We have not told him.', facing='west').set(57, 86, cz, HANGING)
    y = 47
    for n, (x, z, tone) in enumerate(((32, cz - 5, 'red'), (35, cz - 6, 'white'), (38, cz - 7, 'orange'))):
        k.bed(x, y, z, 'north', tone).set(x + 1, y, z, 'spruce_slab[type=top]')
        if n != 1:
            k.set(x + 1, y + 1, z, 'candle[candles=2,lit=true]')
    k.table(33, y, cz + 4, 4, 2, 'spruce', ('flower_pot', LANTERN, 'white_carpet'), chairs='spruce_stairs').loot(29, y, cz, 'east', kind='barrel').set(29, y, cz + 1, 'barrel[facing=up]').set(29, y + 1, cz + 1, LANTERN).stove(42, y, cz - 7, 'south').set(43, y, cz - 7, 'cauldron')
    for x in (36, 42, 47):
        top = next(q for q in range(50, 66) if not k.empty(x, q + 1, cz - 1))
        k.set(x, top, cz - 1, 'bell[attachment=ceiling,facing=north]')
    k.rug(35, cz - 2, 41, cz + 1, y, 'orange', 'red')
    k.note(44, y, cz + 5, 'The Breath', 'It breathed in and we all put our fingers in our ears.', 'That was some time ago. We have had to take them out again to eat.', facing='north')
    # Those who are watching it, and the reason it got up.
    k.set(40, 1, 48, 'campfire[lit=true,facing=south]')
    for x in (34, 38, 42, 46):
        k.chair(x, 1, 51, 'north', 'spruce_stairs')
    k.set(48, 1, 51, 'barrel[facing=up]').set(48, 2, 51, LANTERN).loot(32, 1, 50, 'north', kind='barrel').bed(30, 1, 47, 'west', 'brown').bed(30, 1, 49, 'west', 'light_gray')
    k.lump((56, 0, 40, 76, 14, 54), lambda p: chain_of(p, bend([(60, -2, 46), (61, 5, 46), (65, 9, 47), (69, 7, 48), (70, 2.6, 48), (73, 1.6, 47)], 6, False), 1.5, 1.2), lambda x, y, z: 'pink_terracotta' if (x + y) % 3 else 'pink_concrete')
    _meadow(k, 3, 4, 81, 56)
    return k.finish(ground=TURF)
