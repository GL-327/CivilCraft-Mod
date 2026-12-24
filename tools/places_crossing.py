"""The places of The Crossing (E12), where an inn sign was copied and the road it was a sign for came with it. copy_e12.py calls draw(c).

Dark oak and white plaster like the lane in D-12 the sign hung in, the grey stone of the mountain and snow on top of all of it. Whatever was made for
the column is made to its measure and whatever was made for people is made to theirs, and the two stand side by side."""

import math

from craft import DIRS, Craft
from crossing_mason import BEAM_X, BEAM_Z, DARK, FIRN, GRANITE, MONO, PACKED, PANE, PLANK, PLASTER, POST, ROOF, SLATE, SNOW, STONE, TROD, blanket, fir, glow, lamp, layer, lit, sign, snowed, stake, tent, top_of
from places_told import boot, glove, inn, mug

# the bell house

def bell_house(c):
    """A roof that comes down to the snow on both sides, forty high and as steep as an axe, with a bell hung in the point of it."""
    W, H, D = 40, 48, 52
    k = Craft(c.build('crossing_cold_chapel', (W, H, D), 'where the inn rang for people who had not come down by dark. It is rung for the column as well, every evening, and the column has never been late because it has never come.'))
    cx, z0, z1 = 19.5, 10, 42
    k.ground(PACKED, edge=7)
    half = 15

    def reach(y):
        return half * (1 - y / 39.0) ** 0.94

    for y in range(1, 41):
        r = reach(y - 1)
        lo, hi = round(cx - r), round(cx + r)
        if hi - lo < 1:
            break
        for z in range(z0, z1 + 1):
            rib = (z - z0) % 8 == 0
            # Two deep: boards inside and snow on them. The ribs of the frame come through.
            for x, side in ((lo, -1), (hi, 1)):
                k.set(x, y, z, POST if rib else {'spruce_planks': 4, 'stripped_spruce_wood': 1})
                k.set(x + side, y, z, POST if rib and y % 7 == 3 else SNOW if k.rng.random() < 0.8 else FIRN)
                if y < 4:
                    k.set(x + side * 2, y, z, SNOW)
        # The two ends, boarded, with a window like a tall flame in each.
        for z in (z0, z1):
            for x in range(lo + 1, hi):
                d = abs(x - cx)
                flame = 8 <= y <= 27 and d < 3.6 * math.sin((y - 8) / 19 * math.pi) ** 0.8
                k.set(x, y, z, (PANE if d > 0.6 or y % 5 else 'dark_oak_planks') if flame else POST if round(d) % 5 == 0 else {'spruce_planks': 5, 'stripped_spruce_wood': 1})
    k.fill(5, 0, z0, 34, 0, z1, DARK)
    k.fill(8, 0, z0 + 1, 31, 0, z1 - 1, PLANK)
    for z in range(z0, z1 + 1, 8):
        # A tie beam to each rib, and a king post on it.
        r = reach(12)
        k.fill(round(cx - r), 13, z, round(cx + r), 13, z, BEAM_X)
        k.fill(19, 14, z, 20, 30, z, POST) if z in (z0 + 8, z1 - 8) else None
        r = reach(24)
        k.fill(round(cx - r), 25, z, round(cx + r), 25, z, BEAM_X)
    # The doors, in a porch that was dug out this morning, some morning.
    k.air(18, 1, z1, 21, 4, z1)
    k.fill(17, 1, z1, 17, 5, z1, POST).fill(22, 1, z1, 22, 5, z1, POST).fill(17, 5, z1, 22, 5, z1, BEAM_X)
    for x in (16, 23):
        k.fill(x, 1, z1 + 1, x, 2, z1 + 6, SNOW).fill(x, 3, z1 + 1, x, 3, z1 + 3, SNOW)
        lamp(k, x, 1, z1 + 7, h=4)
    k.fill(18, 0, z1 + 1, 21, 0, z1 + 8, TROD)
    # Benches for eighty, and what people had with them.
    for z in range(z0 + 10, z1 - 4, 3):
        for a, b in ((9, 16), (23, 30)):
            if z % 8 != (z0 % 8):
                for x in range(a, b + 1):
                    k.set(x, 1, z, 'spruce_stairs[facing=south]')
    k.rug(18, z0 + 6, 21, z1 - 2, 1, 'red', edge='brown')
    for z in range(z0 + 4, z1, 8):
        for x in (13, 26):
            k.chandelier(x, 12, z, drop=3, r=1, arm='dark_oak_fence')
    # The rope comes down in the middle at the far end and there is a stool to stand on.
    k.fill(12, 1, z0 + 1, 27, 1, z0 + 5, 'stripped_spruce_wood').fill(17, 1, z0 + 6, 22, 1, z0 + 6, 'spruce_stairs[facing=north]')
    k.fill(19, 5, z0 + 3, 19, 30, z0 + 3, 'iron_chain[axis=y]').set(19, 4, z0 + 3, 'red_wool')
    k.set(21, 2, z0 + 3, 'spruce_stairs[facing=west]')
    for x in (13, 26):
        k.fill(x, 2, z0 + 2, x, 2, z0 + 2, 'chiseled_deepslate').set(x, 3, z0 + 2, 'candle[candles=4,lit=true]')
    k.note(16, 2, z0 + 2, 'Who Was Rung For', 'Rung for two hours for a man with a sledge. He came in and complained about the noise.', 'Rung all night for three who had gone to look at the ice. We have two of them.',
           'Rung every evening at six for the party of thirty seven. I am told they are large and will surely have heard it.',
           'There is one in here I did not write. It only says that somebody was rung for and gives a date. The date is tomorrow.', facing='south')
    # Up behind the bell: a ladder to the loft and a gallery round the works.
    r = round(reach(13)) - 1
    k.fill(round(cx) - r, 13, z0 + 1, round(cx) + r, 13, z0 + 7, PLANK)
    k.ladder(14, z0 + 1, 2, 13, 'south')
    k.air(14, 14, z0 + 1, 14, 16, z0 + 1)
    k.fill(18, 13, z0 + 2, 20, 13, z0 + 4, 'air').set(19, 13, z0 + 3, 'iron_chain[axis=y]')
    k.rail([(17, z0 + 1), (17, z0 + 5), (21, z0 + 5), (21, z0 + 1)], 14, 'spruce_fence')
    k.rail([(round(cx) - r, z0 + 7), (round(cx) + r, z0 + 7)], 14, 'spruce_fence')
    r = round(reach(25)) - 1
    k.fill(round(cx) - r, 25, z0 + 1, round(cx) + r - 1, 25, z0 + 7, PLANK)
    # A post behind it in the window, and its twin on the other side.
    k.fill(22, 14, z0, 22, 24, z0, POST).fill(17, 14, z0, 17, 24, z0, POST)
    k.ladder(22, z0 + 1, 14, 25, 'south')
    k.air(22, 26, z0 + 1, 22, 28, z0 + 1)
    k.fill(18, 25, z0 + 2, 20, 25, z0 + 4, 'air').set(19, 25, z0 + 3, 'iron_chain[axis=y]')
    k.rail([(17, z0 + 2), (17, z0 + 5), (20, z0 + 5)], 26, 'spruce_fence')
    k.fill(round(cx) - r, 26, z0 + 7, round(cx) + r - 1, 26, z0 + 7, 'spruce_fence')
    k.loot(16, 26, z0 + 5, 'east').crates(25, 14, z0 + 1, 3, ('barrel[facing=up]', 'spruce_planks'), 2)
    # Snow lies along the ridge as well.
    for z in range(z0, z1 + 1):
        for x in range(17, 23):
            t = top_of(k, x, z)
            if t and t > 36 and k.get(x, t, z) not in (None, 'snow_block'):
                k.set(x, t + 1, z, SNOW)
    # The bell hangs in the point over the door end of the ridge, in a small roof of its own.
    k.fill(17, 36, z0 + 1, 22, 36, z0 + 5, 'dark_oak_planks')
    for x, z in ((17, z0 + 1), (22, z0 + 1), (17, z0 + 5), (22, z0 + 5)):
        k.fill(x, 37, z, x, 41, z, 'dark_oak_log[axis=y]')
    k.hip(17, z0 + 1, 22, z0 + 5, 42, 'dark_oak_stairs')
    blanket(k, 17, z0 + 1, 22, z0 + 5, 40)
    k.ball(19.5, 39.2, z0 + 3, 1.6, 'gold_block', squash=1.1).fill(19, 41, z0 + 3, 20, 41, z0 + 3, 'dark_oak_planks')
    # Outside: a row of stakes for those who were not in time, and firewood.
    for i in range(5):
        stake(k, 8 + i, 1, 45 + (i * 3) % 5, 2 if i % 2 else 3)
        stake(k, 26 + i * 2, 1, 46 + (i * 2) % 4, 2 if i % 3 else 3)
    k.fill(31, 1, z1 + 2, 35, 2, z1 + 3, 'spruce_log[axis=z]').fill(32, 3, z1 + 2, 34, 3, z1 + 3, 'spruce_log[axis=z]')
    fir(k, 6, 1, 47, 9)
    fir(k, 33, 1, 4, 12)
    snowed(k, skip=('spruce_planks',))
    # It is dusk in there and no darker.
    glow(k, 9, 13, 31, 40, 3, level=10, every=6)
    glow(k, 13, 12, 27, 12, 16, level=10)
    glow(k, 16, 12, 24, 12, 28, level=10)
    for x, y, z in ((22, 28, 13), (22, 16, 16), (22, 25, 11), (17, 3, 36), (17, 3, 30), (17, 3, 23), (6, 3, 17), (6, 3, 30), (6, 3, 37)):
        glow(k, x, z, x, z, y)
    return lit(k)


# what stands in the middle of the turning places

def mounting_block(c):
    """Five steps, each as high as a house, that lead up to nothing: a mounting block, as there is one in the yard of every inn, for getting on to something
    that is fifty high. A stair for people runs up through the middle of it and comes out on every step."""
    W, H, D = 81, 58, 32
    k = Craft(c.build('crossing_mounting_block', (W, H, D), 'a mounting block, made to the measure of what is to be mounted. The void saw the elephants and it saw an inn, and it had seen what stands in front of inns.'))
    z0, z1 = 5, 26
    k.ground(PACKED, edge=6, keep=lambda x, z: x < 36)
    tops = [10, 20, 30, 40, 50]
    for i, top in enumerate(tops):
        x0 = 21 + 12 * i
        low = tops[i - 1] - 1 if i else 0
        inset = i // 2
        for x in range(x0, 81):
            for z in range(z0 + inset, z1 - inset + 1):
                face = x == x0 or x == 80 or z in (z0 + inset, z1 - inset)
                for y in range(low, top + 1):
                    if not face and low + 2 < y < top - 2:
                        k.b.set(x, y, z, k.r(GRANITE))
                    else:
                        # One stone to a step, cut from the mountain in one piece, with the marks of the wedges down it.
                        k.set(x, y, z, SLATE if (x + z) % 9 == 0 and top - 7 < y < top - 1 else MONO)
        for x in range(x0, 81):
            for z in (z0 + inset, z1 - inset):
                k.set(x, top, z, 'polished_deepslate' if x % 4 == 0 else SLATE)
        # Worn hollow in the middle by whoever has gone up here before.
        for x in range(x0, min(81, x0 + 12)):
            for z in range(z0 + inset + 1, z1 - inset):
                d = math.hypot((x - x0 - 5) / 5.5, (z - 15.5) / 7.5)
                if d < 1 and i < 4:
                    k.set(x, top, z, layer(int(2 + 5 * d)))
        for z in range(z0 + inset, z1 - inset + 1):
            k.set(x0, top, z, 'cobbled_deepslate_stairs[facing=east]' if 9 < z < 22 else SLATE)
    # The stair for people.
    for i in range(50):
        x, y = 24 + i, 1 + i
        k.air(x, y + 1, 14, x, y + 4, 16)
        for z in (14, 15, 16):
            if y > 1:
                k.fill(x, max(0, y - 3), z, x, y - 1, z, STONE)
            k.set(x, y, z, 'cobbled_deepslate_stairs[facing=east]')
        for z in (13, 17):
            if k.empty(x, y + 1, z) and i > 2:
                k.set(x, y + 1, z, 'cobbled_deepslate_wall') if not k.empty(x, y, z) else k.fill(x, y - 1, z, x, y, z, STONE).set(x, y + 1, z, 'cobbled_deepslate_wall')
        if i % 8 == 4 and not k.empty(x, y + 3, 13) and not k.empty(x, y + 5, 13):
            k.set(x, y + 3, 13, 'shroomlight')
    k.air(18, 1, 14, 23, 4, 16)
    # Where it comes up through a step there is a hole, and no snow lies on a hole.
    for x in range(21, 81):
        for z in (14, 15, 16):
            for top in tops:
                if k.get(x, top, z) == 'snow' and k.empty(x, top - 1, z):
                    k.air(x, top, z, x, top, z)
    for z in (13, 17):
        k.fill(20, 1, z, 20, 5, z, POST)
    k.fill(20, 5, 13, 20, 5, 17, BEAM_Z)
    # A store half way up, off the stair, where the straps are kept.
    k.air(47, 24, 7, 58, 27, 12).fill(47, 23, 7, 58, 23, 12, PLANK).air(48, 25, 13, 49, 27, 13).set(48, 24, 13, 'cobbled_deepslate_stairs[facing=south]').set(49, 24, 13, 'cobbled_deepslate_stairs[facing=south]')
    k.air(48, 25, 13, 49, 27, 13)
    k.loot(57, 24, 9, 'west', 'crossing_halt').fill(52, 24, 7, 56, 24, 7, 'barrel[facing=south]').fill(53, 25, 7, 55, 25, 7, 'barrel[facing=south]').set(50, 27, 10, 'lantern[hanging=true]')
    for x in (51, 54, 57):
        k.set(x, 26, 12, 'tripwire_hook[facing=north]')
    k.rug(51, 8, 56, 11, 24, 'brown')
    # On the steps: somebody's fire, somebody's hay and somebody who gave up and pitched a tent.
    k.set(26, 11, 9, 'campfire[lit=true]').set(24, 11, 9, 'spruce_stairs[facing=west]').set(26, 11, 7, 'spruce_stairs[facing=north]')
    k.fill(37, 21, 21, 39, 21, 23, 'hay_block').fill(37, 22, 22, 38, 22, 22, 'hay_block')
    tent(k, 48, 31, 20, 'x', 5, 2, 'red_wool')
    lamp(k, 60, 41, 9, h=4)
    # The top: a landing with a rail on three sides. The fourth is where he comes by.
    top = 51
    for x in range(69, 80):
        for z in (z0 + 2, z1 - 2):
            k.set(x, top, z, 'dark_oak_fence')
    for z in range(z0 + 2, z1 - 1):
        if not 12 < z < 18:
            k.set(69, top, z, 'dark_oak_fence')
    k.fill(74, 50, z0 + 3, 80, 50, z1 - 3, PLANK)
    k.fill(80, 50, z0 + 2, 80, 50, z1 - 2, BEAM_Z)
    for z in (z0 + 2, z1 - 2):
        k.fill(80, top, z, 80, top + 3, z, 'dark_oak_fence').set(80, top + 4, z, 'lantern')
    k.set(77, top, z0 + 3, 'bell[attachment=floor,facing=south]')
    k.note(76, top, 22, 'Notice to Riders', 'He does not stop. He has never been seen to stop.', 'Stand on the boards. When the wall of a castle is beside you, step over. It is one step. Do not look down until you have taken it.',
           'The inner side of the column passes here and the outer side does not.', 'Persons are carried at their own risk and as far as the last bend. Nobody has asked for the rest of the way.', facing='north')
    # At the foot: a ring to tie them to, as thick as a tree.
    for a in range(48):
        t = a / 48 * math.tau
        k.set(34 + math.cos(t) * 4.4, 7.5 + math.sin(t) * 4.4, z1 + 1, 'polished_blackstone' if a % 6 else 'chiseled_polished_blackstone')
    k.fill(33, 11, z1 + 1, 35, 13, z1 + 1, 'polished_deepslate')
    lamp(k, 15, 1, 11, h=5)
    lamp(k, 15, 1, 19, h=5)
    k.fill(6, 1, 20, 9, 1, 22, 'hay_block').fill(7, 2, 21, 8, 2, 22, 'hay_block')
    fir(k, 6, 1, 8, 10)
    snowed(k, skip=('spruce_planks', 'red_wool', 'polished_deepslate'), share=0.75)
    for x, y, z in ((50, 33, 20), (20, 3, 15), (45, 25, 15), (57, 36, 15), (67, 42, 17), (66, 42, 13), (58, 26, 10)):
        glow(k, x, z, x, z, y)
    return lit(k)


def trough(c):
    """A trough for something that stands forty high. It is frozen, and in the ice there are two round holes side by side where the last of them drank."""
    W, H, D = 76, 26, 44
    k = Craft(c.build('crossing_trough', (W, H, D), 'the trough. Whoever stables animals has to water them. It was full when it was copied and that was the last time.'))
    k.ground(PACKED, edge=6)
    x0, x1, z0, z1 = 7, 58, 10, 28
    for y in range(0, 16):
        # Its walls lean out a little and there is a lip at the top and a foot at the bottom.
        o = 0 if y < 3 else -1 if y < 6 else 0 if y < 11 else 1
        o = {0: 1, 1: 1, 2: 0}.get(y, 1 if y > 13 else 0)
        k.fill(x0 - o, y, z0 - o, x1 + o, y, z1 + o, STONE if y % 5 else DARK)
    k.air(x0 + 3, 3, z0 + 3, x1 - 3, 15, z1 - 3)
    for x in range(x0 - 1, x1 + 2):
        for z in (z0 - 1, z1 + 1):
            if (x - x0) % 10 in (0, 1):
                k.fill(x, 2, z, x, 13, z, DARK)
    k.fill(x0 + 3, 2, z0 + 3, x1 - 3, 11, z1 - 3, {'packed_ice': 5, 'blue_ice': 3})
    k.fill(x0 + 3, 12, z0 + 3, x1 - 3, 12, z1 - 3, {'packed_ice': 6, 'ice': 1})
    # What is under the ice: a room as the water left it, blue and quite light.
    for x in range(20, 47):
        for z in range(15, 24):
            d = math.hypot((x - 33) / 13.5, (z - 19) / 4.6)
            if d < 1:
                k.air(x, 4, z, x, 4 + int(5.4 * math.sqrt(1 - d * d)), z)
                k.set(x, 3, z, {'packed_ice': 3, FIRN: 3})
    for x, z in ((23, 19), (33, 15), (33, 23), (43, 19)):
        k.set(x, 3, z, 'sea_lantern')
    # The two holes. He had a wide nose.
    for cx in (30, 36):
        k.disc(cx, 13, 19, 2.6, 'air')
        for y in range(8, 14):
            k.disc(cx, y, 19, 2.2, 'air')
            k.disc(cx, y, 19, 3.1, 'blue_ice', inner=3) if y < 12 else None
    k.fill(30, 4, 16, 30, 12, 16, 'packed_ice')
    k.ladder(30, 17, 4, 12, 'south', 'packed_ice')
    k.loot(41, 4, 19, 'west', 'crossing_halt').set(38, 4, 17, 'decorated_pot').set(27, 4, 21, 'barrel[facing=up]')
    for x, z in ((36, 21), (28, 20), (39, 18)):
        k.set(x, 4, z, 'gold_block' if x == 39 else 'amethyst_cluster[facing=up]')
    k.note(25, 4, 18, 'Found on a Brick', 'BREAK THE ICE EVERY MORNING. There were thirty seven mornings on the wall, in strokes, and then there was no more wall.',
           'Under that in another hand: Has anybody thought of asking them whether they are thirsty?', facing='east')
    # A wooden stair up the side, and a plank walk along the rim.
    for i in range(14):
        k.set(14 + i, 1 + i, z1 + 3, 'spruce_stairs[facing=east]').set(14 + i, 1 + i, z1 + 4, 'spruce_stairs[facing=east]')
        if i:
            k.fill(14 + i, i, z1 + 3, 14 + i, i, z1 + 4, 'stripped_spruce_log[axis=x]')
        if i % 4 == 3:
            k.fill(14 + i, 1, z1 + 4, 14 + i, i - 1, z1 + 4, 'spruce_fence')
        k.set(14 + i, 2 + i, z1 + 5, 'spruce_fence').set(14 + i, 1 + i, z1 + 5, 'stripped_spruce_log[axis=x]')
    k.fill(28, 14, z1 + 2, 34, 14, z1 + 4, 'spruce_planks').fill(28, 15, z1 + 5, 34, 15, z1 + 5, 'spruce_fence').fill(28, 14, z1 + 5, 34, 14, z1 + 5, 'stripped_spruce_log[axis=x]').fill(35, 15, z1 + 3, 35, 15, z1 + 4, 'spruce_fence').fill(35, 14, z1 + 3, 35, 14, z1 + 4, 'spruce_planks')
    for x in (28, 35):
        k.fill(x, 1, z1 + 5, x, 13, z1 + 5, POST)
    k.air(28, 15, z1 - 2, 34, 18, z1 + 4)
    k.fill(29, 13, z1 - 3, 33, 13, z1 - 3, 'spruce_stairs[facing=south]').fill(29, 14, z1 - 2, 33, 14, z1 + 1, 'spruce_planks')
    # The bucket it was filled with, on its side. Somebody has moved in.
    cx, cy, cz, r = 66, 7, 20, 7.0
    for x in range(60, 74):
        rr = r + (x - 60) * 0.08
        for y in range(0, 16):
            for z in range(cz - 9, cz + 10):
                d = math.hypot(y - cy, z - cz)
                if rr - 1.2 < d <= rr + 0.3:
                    k.set(x, y, z, 'polished_blackstone' if x in (62, 71) else {'spruce_planks': 4, 'stripped_spruce_wood': 2})
                elif d <= rr - 1.2:
                    k.set(x, y, z, {'spruce_planks': 4, 'stripped_spruce_wood': 2} if x == 60 else 'air')
    k.fill(61, 3, cz - 4, 73, 3, cz + 4, 'spruce_planks').fill(61, 1, cz - 3, 73, 2, cz + 3, 'spruce_planks')
    k.fill(74, 2, cz - 1, 74, 2, cz + 1, 'spruce_stairs[facing=west]').fill(74, 1, cz - 1, 74, 1, cz + 1, 'spruce_planks').fill(75, 1, cz - 1, 75, 1, cz + 1, 'spruce_stairs[facing=west]')
    k.bed(63, 4, cz + 3, 'west', 'gray').set(62, 4, cz - 3, 'barrel[facing=up]').set(62, 5, cz - 3, 'candle[candles=2,lit=true]').set(65, 4, cz - 3, 'campfire[lit=true]').set(67, 4, cz + 3, 'crafting_table')
    k.rug(66, cz - 1, 71, cz + 1, 4, 'red')
    for a in range(0, 181, 4):
        t = math.radians(a)
        k.set(72.5 + math.sin(t) * 2.4, cy + 7.4 * math.cos(t), cz + 8.0, 'polished_blackstone')
    lamp(k, 12, 1, 36, h=5)
    lamp(k, 40, 1, 38, h=5)
    fir(k, 6, 1, 38, 9)
    snowed(k, skip=('spruce_planks', 'packed_ice', 'blue_ice', 'ice'), share=0.8)
    for x, y, z in ((71, 7, 26), (27, 3, 33), (20, 3, 33), (16, 4, 8), (32, 4, 8), (47, 4, 8), (30, 4, 30), (47, 4, 30), (69, 3, 28), (62, 3, 14), (62, 3, 26), (14, 4, 29), (36, 4, 29), (25, 4, 9), (54, 4, 9), (54, 4, 29), (10, 4, 9), (33, 3, 33)):
        glow(k, x, z, x, z, y)
    return lit(k)


def fodder(c):
    """Three bales of hay as large as houses, tied with rope as thick as a leg, one across the other two, and a fork stuck in the top one that somebody very
    tall has put down for a moment."""
    W, H, D = 60, 46, 58
    k = Craft(c.build('crossing_fodder', (W, H, D), 'fodder for a column of thirty seven that stops for nothing and eats nothing. The bales are to its measure. So is the fork, and nobody has asked who that was for.'))
    k.ground(PACKED, edge=7)

    def bale(x0, y0, z0, x1, y1, z1, long):
        axis = 'x' if long == 'x' else 'z'
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    edge = sum((x in (x0, x1), y in (y0, y1), z in (z0, z1)))
                    if edge >= 2 and k.rng.random() < (0.9 if edge == 3 else 0.35):
                        continue
                    along = (x - x0) if long == 'x' else (z - z0)
                    cord = along % 9 == 5 and edge
                    k.set(x, y, z, 'brown_wool' if cord else 'hay_block[axis=%s]' % axis if k.rng.random() < 0.86 else 'hay_block[axis=y]')
    bale(8, 1, 10, 37, 14, 25, 'x')
    bale(6, 1, 30, 35, 14, 45, 'x')
    bale(14, 15, 9, 29, 28, 46, 'z')
    # Something has eaten its way in at the front, or somebody was cold.
    k.air(20, 1, 40, 22, 3, 46).air(18, 1, 34, 27, 4, 41).fill(18, 0, 34, 27, 0, 41, PLANK)
    for x in (19, 23):
        k.fill(x, 1, 45, x, 4, 45, POST)
    k.fill(19, 4, 45, 23, 4, 45, BEAM_X)
    k.bed(19, 1, 36, 'north', 'brown').bed(21, 1, 36, 'north', 'brown').set(25, 1, 35, 'barrel[facing=up]').set(26, 1, 35, 'barrel[facing=up]').set(26, 2, 35, 'lantern')
    k.note(25, 1, 40, 'Forage Return', 'Hay, bales of: 3. Eaten: none.', 'Hay, bales of: 3. Eaten: none. I have turned them so that the fresh side is outwards.',
           'One of them slowed down today beside the second bale. I am sure of it. He looked at it. Then he was past.', 'Eaten: some, by me.', facing='west')
    # Up through it by a ladder to the one on top, and out on the roof of it.
    k.ladder(24, 34, 1, 18, 'south', None)
    k.air(24, 5, 35, 24, 18, 35).air(20, 16, 30, 27, 19, 38)
    k.fill(24, 15, 35, 24, 15, 35, 'air')
    k.air(24, 16, 34, 24, 18, 34)
    k.ladder(24, 34, 1, 15, 'south', None)
    k.loot(26, 16, 31, 'south', 'crossing_halt').set(21, 16, 31, 'lantern').set(21, 16, 37, 'hay_block')
    k.ladder(20, 33, 16, 28, 'east', None)
    k.air(20, 29, 33, 20, 31, 33)
    k.set(20, 28, 33, 'ladder[facing=east]')
    k.set(23, 29, 38, 'campfire[lit=true]').fill(22, 29, 40, 24, 29, 40, 'hay_block').set(26, 29, 38, 'hay_block')
    # Through the front of the first bale, a passage under the top one, dry in any weather.
    k.air(38, 1, 26, 39, 4, 29)
    k.fill(6, 0, 26, 37, 0, 29, PACKED)
    # The fork.
    a, b = (22, 25, 17), (44, 44, 24)
    for i in range(60):
        t = i / 59
        x, y, z = (a[n] + (b[n] - a[n]) * t for n in range(3))
        k.fill(round(x), round(y), round(z), round(x) + 1, round(y) + 1, round(z) + 1, 'stripped_spruce_log[axis=x]')
    way = [(b[n] - a[n]) for n in range(3)]
    size = math.sqrt(sum(v * v for v in way))
    way = [v / size for v in way]
    side = (-way[2] / math.hypot(way[0], way[2]), 0, way[0] / math.hypot(way[0], way[2]))
    head = [a[n] + way[n] * 7 for n in range(3)]
    for s in range(-6, 7):
        p = [head[n] + side[n] * s for n in range(3)]
        k.fill(round(p[0]), round(p[1]), round(p[2]), round(p[0]) + 1, round(p[1]), round(p[2]), 'polished_blackstone')
        if s % 4 == 2 or s in (-6, 6):
            for d in range(12):
                q = [p[n] - way[n] * d for n in range(3)]
                k.set(round(q[0]), round(q[1]), round(q[2]), 'polished_blackstone')
    # A ladder against it for people, a cart and what has fallen off.
    for i in range(6):
        k.set(44 + i % 3, 1, 14 + i, 'hay_block' if i % 2 else 'air')
    k.fill(43, 1, 36, 49, 1, 40, 'air').fill(43, 2, 36, 50, 2, 40, 'spruce_planks')
    for x in (44, 49):
        for z in (35, 41):
            k.wheel(x, 2, z, 1.5, 'z', 'dark_oak_planks', 'dark_oak_fence', hub='dark_oak_planks')
    k.fill(44, 3, 37, 48, 4, 39, 'hay_block').set(48, 4, 37, 'air').set(44, 4, 39, 'air')
    k.fill(51, 2, 37, 55, 2, 37, 'spruce_fence').fill(51, 2, 39, 55, 2, 39, 'spruce_fence').fill(55, 1, 37, 55, 1, 37, 'spruce_fence').fill(55, 1, 39, 55, 1, 39, 'spruce_fence')
    for x, z in ((41, 48), (16, 50), (47, 8)):
        lamp(k, x, 1, z, h=5)
    k.scatter(38, 6, 54, 50, 1, 'hay_block', 0.012)
    snowed(k, skip=('spruce_planks', 'stripped_spruce_log', 'polished_blackstone', 'dark_oak_planks'), share=0.93, least=2, most=6)
    glow(k, 21, 43, 21, 43, 3)
    return lit(k)


def bull_ring(c):
    """The highest of the turning places, cleared and trodden flat for one who never leaves the road. Round it stand the stones he might be tied to, each with
    an iron ring as big as a door, and at the back an arch of rough stone."""
    W, H, D = 85, 24, 85
    k = Craft(c.build('crossing_bull_ring', (W, H, D), 'the highest turning place, where the head of the column waits for whoever is keeping them. The stones are to his measure. He has never been tied to any of them.'))
    m = 42
    k.disc(m, 0, m, 38.5, PACKED)
    # Rings of darker stone in the floor, so that one knows how far one is from the middle of it, and a line through the middle for his shadow.
    for r in (9, 22, 34):
        for a in range(720):
            t = a / 720 * math.tau
            if a % 40 < 31:
                k.set(m + math.cos(t) * r, 0, m + math.sin(t) * r, SLATE if a % 3 else 'polished_deepslate')
    # Ten stones to tie him to, with room for him between any two.
    for i in range(10):
        t = math.radians(i * 36 + 18)
        x, z = m + math.cos(t) * 37.6, m + math.sin(t) * 37.6
        high = 10 + (i * 5) % 4
        lean = (1 if math.cos(t) < 0 else -1) if i % 3 == 0 else 0
        for y in range(0, high + 1):
            k.disc(round(x) + lean * (y // 5), y, round(z), 2.4 - y * 0.08, MONO if y % 4 else DARK)
        k.disc(round(x) + lean * (high // 5), high + 1, round(z), 1.4, 'polished_deepslate')
        # The ring hangs on the side that looks at the middle.
        ix, iz = -math.cos(t), -math.sin(t)
        for a in range(28):
            u = a / 28 * math.tau
            k.set(round(x) + ix * 3.0 - iz * math.cos(u) * 1.9, 6 + math.sin(u) * 1.9, round(z) + iz * 3.0 + ix * math.cos(u) * 1.9, 'polished_blackstone')
        k.set(round(x) + ix * 2.4, 8, round(z) + iz * 2.4, 'polished_blackstone')
        if i % 2:
            k.set(round(x) + lean * (high // 5), high + 2, round(z), 'lantern')
    # Swept snow lies between them in low heaps. Nobody has swept the four ways in for a long time, he has.
    for a in range(0, 360, 2):
        t = math.radians(a)
        if min(abs((a - g + 180) % 360 - 180) for g in (0, 90, 180)) < 16 or 252 < a < 288:
            continue
        for r in (37, 38, 39):
            x, z = round(m + math.cos(t) * r), round(m + math.sin(t) * r)
            for y in range(1, 2 + int((r - 36) * 0.6 + 0.8 * math.sin(a * 0.31) + 0.5)):
                k.soft(x, y, z, SNOW if (a + y) % 7 else FIRN)
    # The way down stands under an arch of rough stone.
    for a in range(0, 181, 3):
        t = math.radians(a)
        for r in (6.6, 7.5, 8.3):
            for z in range(5, 9):
                k.set(m + math.cos(t) * r, 3 + math.sin(t) * r * 1.05, z, DARK if r < 7 else MONO)
    for x in (m - 8, m - 7, m + 7, m + 8):
        k.fill(x, 0, 5, x, 4, 8, DARK)
    k.fill(m - 6, 0, 4, m + 6, 0, 12, 'polished_deepslate').fill(m - 6, 1, 4, m + 6, 9, 4, MONO)
    k.set(m, 10, 7, 'polished_blackstone').set(m, 9, 7, 'lantern[hanging=true]')
    for x in (m - 10, m + 10):
        lamp(k, x, 1, 9, h=6)
    k.lair((m, 1, m), (m, 1, 7))
    k.loot(m - 5, 1, 6, 'east').loot(m + 5, 1, 6, 'west')
    k.note(m + 11, 1, 12, 'Painted on a Board', 'BEWARE OF THE BULL.', 'He is only paint from the side. We have thrown everything we have at the side.',
           'He is wood from in front and wood from behind. His shadow lies along the edge of him. Stand in the shadow and he is only as wide as a door.',
           'It is also where he puts his feet.', facing='south')
    # Nobody should get in behind a stone and not out again.
    seen, todo = {(m, m)}, [(m, m)]
    while todo:
        x, z = todo.pop()
        for dx, dz in DIRS.values():
            at = (x + dx, z + dz)
            if at not in seen and 0 <= at[0] < W and 0 <= at[1] < D and k.empty(at[0], 1, at[1]):
                seen.add(at)
                todo.append(at)
    for x in range(W):
        for z in range(D):
            if (x, z) not in seen and k.empty(x, 1, z) and math.hypot(x - m, z - m) < 41:
                k.fill(x, 1, z, x, 2, z, SNOW)
    snowed(k, skip=('polished_blackstone', 'crossing_trod', 'crossing_firn', 'polished_deepslate', 'crossing_slate'), share=0.8)
    for x, z in ((38, 6), (46, 7), (42, 77)):
        glow(k, x, z, x, z, 3)
    return lit(k)


# what stands about in the valley and on the snow

def far_sledge(c):
    """A sledge as long as a barge with the furniture of a whole inn on it, roped down under a cloth, and one runner through the crust. The ropes go on in front of it for a while,
    up to a row of harness that nobody is in."""
    W, H, D = 66, 34, 34
    k = Craft(c.build('crossing_far_sledge', (W, H, D), 'the sledge the inn was furnished from. It was loaded for one more journey than it made. The chairs are for the party of thirty seven.'))
    k.ground(PACKED, edge=6)
    z0, z1 = 9, 24
    # Two runners that come up in front like the toes of old shoes.
    for z in (z0, z0 + 1, z1 - 1, z1):
        for x in range(8, 48):
            k.set(x, 1, z, 'stripped_dark_oak_log[axis=x]').set(x, 2, z, 'dark_oak_planks')
            if x % 6 == 2:
                k.fill(x, 3, z, x, 5, z, POST)
        for i in range(20):
            a = -math.pi / 2 + i / 19 * math.pi * 1.25
            k.set(48 + math.cos(a) * 6.5, 7.6 + math.sin(a) * 6.5, z, 'stripped_dark_oak_log[axis=y]').set(48 + math.cos(a) * 5.5, 7.6 + math.sin(a) * 5.5, z, 'dark_oak_planks')
        k.fill(47, 1, z, 50, 1, z, 'stripped_dark_oak_log[axis=x]')
    for x in range(8, 48, 6):
        k.fill(x, 5, z0, x, 5, z1, BEAM_Z)
    k.fill(7, 6, z0 - 1, 49, 6, z1 + 1, 'spruce_planks')
    for x in range(7, 50):
        for z in (z0 - 1, z1 + 1):
            k.set(x, 6, z, BEAM_X)
            if x % 3 == 0:
                k.set(x, 7, z, 'dark_oak_fence')
            if x % 3 == 0:
                k.set(x, 8, z, 'dark_oak_fence')
    # The load. First what is heavy: two wardrobes, a clock case, beds on their ends and a counter.
    k.fill(12, 7, 11, 16, 14, 14, 'dark_oak_planks').fill(14, 8, 15, 14, 13, 15, 'dark_oak_trapdoor[facing=south,half=bottom,open=true]')
    k.fill(12, 7, 19, 15, 12, 22, 'spruce_planks').fill(17, 7, 10, 20, 9, 13, 'barrel[facing=up]').fill(18, 10, 10, 20, 11, 12, ['barrel[facing=south]', 'barrel[facing=up]'])
    for i, colour in enumerate(('red', 'blue', 'green')):
        k.fill(17 + i * 2, 7, 20, 17 + i * 2, 12, 22, colour + '_wool').fill(18 + i * 2, 7, 20, 18 + i * 2, 12, 22, 'spruce_planks')
    k.fill(22, 7, 11, 30, 7, 12, 'dark_oak_planks').fill(22, 8, 11, 30, 8, 12, 'dark_oak_slab[type=bottom]')
    # The chairs, thirty seven of them, in a heap that comes to a point.
    n = 0
    for y, r in enumerate((3, 3, 2, 2, 1, 1, 0)):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if n < 37 and (abs(dx) + abs(dz)) % 2 == y % 2 and (r == 0 or max(abs(dx), abs(dz)) >= r - 1):
                    k.set(26 + dx, 7 + y, 18 + dz, 'spruce_stairs[facing=%s]' % ('north', 'east', 'south', 'west')[(dx * 3 + dz * 5 + y) % 4])
                    if y and k.empty(26 + dx, 6 + y, 18 + dz):
                        k.set(26 + dx, 6 + y, 18 + dz, 'spruce_planks')
                    n += 1
    # A long table with its legs in the air on the very top of the wardrobes, and the cloth over the rear half of it all.
    k.fill(11, 15, 11, 23, 15, 14, 'dark_oak_planks')
    for x in (11, 23):
        for z in (11, 14):
            k.fill(x, 16, z, x, 18, z, 'dark_oak_fence')
    for x in range(8, 17):
        for z in range(z0, z1 + 1):
            d = abs(z - 16.5) / 7.5
            y = 13 + int(5.6 * math.sqrt(max(0, 1 - d * d)))
            low = 7 if d > 0.93 else y
            for yy in range(low, y + 1):
                if z in (z0, z1) or yy == y:
                    k.set(x, yy, z, 'brown_wool' if x % 4 == 1 else 'white_wool')
    # In front of the load the driver's hut, warm, with a stove in it.
    k.fill(34, 7, 11, 44, 12, 22, {'spruce_planks': 5, 'stripped_spruce_wood': 1}).air(35, 7, 12, 43, 11, 21)
    for x in (34, 39, 44):
        for z in (11, 22):
            k.fill(x, 7, z, x, 12, z, POST)
    k.window(39, 9, 22, 'south', w=3, h=2, glass=PANE, sill='spruce_stairs').window(39, 9, 11, 'north', w=3, h=2, glass=PANE, sill='spruce_stairs').window(44, 9, 16, 'east', w=4, h=2, glass=PANE)
    k.gable(34, 11, 44, 22, 13, ROOF, PLASTER, axis='x', over=1)
    blanket(k, 34, 11, 44, 22, 12)
    k.air(34, 7, 16, 34, 9, 17)
    k.set(42, 7, 13, 'smoker[facing=west,lit=true]').fill(42, 8, 13, 42, 20, 13, 'polished_blackstone_wall').set(42, 7, 20, 'barrel[facing=up]')
    k.bed(37, 7, 20, 'west', 'red').bed(37, 7, 13, 'west', 'light_gray').table(39, 7, 16, 2, 2, 'spruce', things=('candle[candles=2,lit=true]',)).set(41, 7, 17, 'spruce_stairs[facing=east]')
    k.set(39, 11, 17, 'lantern[hanging=true]')
    k.note(43, 7, 18, 'Way Bill', 'One bar, in two parts. Nine beds. Two wardrobes, one with a door that opens by itself. One table, long. Chairs, thirty seven.',
           'Pulled by eleven. We were twelve on the lake. Nobody has fallen. We were twelve on the lake and now there are eleven of us, and nobody can say who it is that we mean.',
           'Pulled by nine.', 'We have left the harness in its row, so that whoever comes back finds his own place again.', facing='west')
    # They slept under the roof, in two rows with their heads to the eaves. Eleven beds are down. The twelfth is rolled up and has a light on it, since nobody knows whose it is.
    k.fill(43, 7, 21, 43, 12, 21, 'ladder[facing=north]')
    for i in range(12):
        x, head, foot = 36 + i % 6, (12, 21)[i // 6], (13, 20)[i // 6]
        if i == 11:
            k.set(x, 13, head, 'white_wool').set(x, 14, head, 'candle[lit=true]')
        else:
            k.set(x, 13, head, 'white_carpet').set(x, 13, foot, ('brown', 'gray', 'red', 'brown', 'light_gray')[i * 3 % 5] + '_carpet')
    k.set(35, 13, 17, 'barrel[facing=up]').set(35, 14, 17, 'lantern').set(35, 13, 18, 'spruce_stairs[facing=west]')
    # Ways up: a ladder at the back and steps by the hut.
    for i in range(6):
        if i:
            k.fill(34 + i, 1, z1 + 3, 34 + i, i, z1 + 4, 'spruce_planks')
        k.fill(34 + i, 1 + i, z1 + 3, 34 + i, 1 + i, z1 + 4, 'spruce_stairs[facing=east]')
    k.fill(40, 6, z1 + 2, 43, 6, z1 + 4, 'spruce_planks').fill(40, 1, z1 + 4, 40, 5, z1 + 4, POST).fill(43, 1, z1 + 4, 43, 5, z1 + 4, POST)
    k.air(40, 7, z1 + 1, 43, 9, z1 + 1).air(38, 7, 23, 46, 9, 24)
    k.air(33, 7, 14, 33, 12, 23).air(31, 7, 21, 34, 9, 24)
    k.loot(32, 7, 13, 'south').loot(9, 7, 16, 'east', kind='barrel')
    # The ropes and the harness.
    for i, z in enumerate((11, 14, 17, 20, 23)):
        for x in range(52, 64):
            if k.empty(x, 0, z):
                k.set(x, 0, z, PACKED)
            k.set(x, 1, z, 'brown_carpet')
        k.set(63, 1, z, 'spruce_fence').set(63, 2, z, 'brown_wool')
    # The runner that went through.
    k.fill(18, 0, z1 - 2, 30, 0, z1 + 3, FIRN).fill(20, 1, z1 + 2, 26, 1, z1 + 2, SNOW).fill(22, 2, z1 + 2, 24, 2, z1 + 2, SNOW)
    k.fill(2, 1, 26, 5, 1, 27, 'spruce_planks').set(3, 2, 26, 'lantern')
    lamp(k, 54, 1, 29, h=4)
    snowed(k, skip=('spruce_planks', 'spruce_fence'), share=0.7, most=4)
    glow(k, 8, 14, 20, 19, 9)
    glow(k, 28, 14, 48, 20, 4)
    glow(k, 44, 9, 44, 9, 9)
    for x, y, z in ((13, 9, 17), (16, 9, 21), (43, 3, 27), (38, 3, 14), (45, 3, 14), (31, 3, 14), (34, 9, 22), (44, 9, 24)):
        glow(k, x, z, x, z, y)
    return lit(k)


ALL = [bell_house, inn, mounting_block, trough, glove, fodder, bull_ring, boot, far_sledge, mug]


def draw(c):
    for each in ALL:
        each(c)
