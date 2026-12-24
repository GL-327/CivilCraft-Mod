"""The places of Pane, copy A5. It is what was in a shop window when the glass was taken, so all of it is for sale, all of it is indoors and none of it has a roof. Every outline has a second one three blocks off.

  pane_showroom      a sofa as long as a street in front of the one wall that was photographed, with a standard lamp for a tower. Things have gone down the back of it
  pane_arcade        the till. Its drawer is open and has shops in it, its keys are the stairs and the little flags at the top say what they always say
  pane_shop_window   the window itself, with the hat, the mirror behind the hat and whoever is in that
  pane_clear_pane    a pane that shows nothing, with a hole in it the size of somebody else and the prints of wet shoes going away from it
  pane_post          the Division's camp in a paper bag with handles
  pane_passage       the tailor's three mirrors round the block one stands on. The room in the middle one goes on
  pane_rocking_horse what the children looked at. It is hollow, as such horses are
  pane_gramophone    what the street listened to. The record is still going round, only the glass was taken without the sound
"""

import math

from places_giant import TAU, Giant, brick, cells, grain, inside, lerp, letters, pipe, pixels, rod, rounded, seed, smooth, spun, turned, twine, winding  # noqa: F401

KERB, PARQUET, SILVER, VELVET, PLATE = 'cc:kerb_slab', 'cc:parquet', 'cc:silvering', 'cc:window_velvet', 'cc:plate_glass'
GOLD, GILT, WHITE, BLACK = 'gold_block', 'raw_gold_block', 'white_concrete', 'black_concrete'
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
BRASS = {'yellow_terracotta': 5, 'raw_gold_block': 1}


def draw(c):
    for place in (showroom, arcade, shop_window, clear_pane, post, passage, rocking_horse, gramophone):
        place(c)


def street(k, reach, indoors=None, edge=6):
    """Kerb slabs, or parquet where indoors(x, z) says so, and in it the second outline of everything that stands on it, a little to one side."""
    stands = {(x, z) for (x, y, z), role in k.b.grid.items() if y in (1, 2) and role != 'air'}
    k.ground(KERB, reach, edge)
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            if k.name(x, 0, z) == 'kerb_slab':
                if indoors and indoors(x, z):
                    k.set(x, 0, z, PARQUET)
                elif (x + 5) % 12 == 0 or (z + 3) % 12 == 0:
                    k.set(x, 0, z, 'smooth_stone')
    rim = {(x, z) for x, z in stands if any((x + a, z + b) not in stands for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for x, z in rim:
        p = (x + 3, 0, z + 3)
        if (x + 3, z + 3) not in stands and k.name(*p) in ('kerb_slab', 'parquet', 'smooth_stone'):
            k.set(*p, SILVER)
    return k


def bar(k, a, b, r, block, soft=False):
    """A straight round bar."""
    lo = [math.floor(min(a[i], b[i]) - r) for i in range(3)]
    hi = [math.ceil(max(a[i], b[i]) + r) for i in range(3)]
    for p in cells((lo[0], max(0, lo[1]), lo[2], hi[0], hi[1], hi[2]), lambda x, y, z: rod((x, y, z), a, b, r) <= 0):
        (k.soft if soft else k.set)(*p, block(*p) if callable(block) else block)
    return k


# the showroom

def showroom(c):
    k = Giant(c.build('pane_showroom', (110, 80, 70), 'a furniture showroom that was put in the window and then the window was the street. One sofa, one lamp and one wall stand out in the weather, the fourth wall is missing and nobody has told the sofa'))
    seed(k, 'sofa')
    CLOTH = {'green_wool': 6, 'green_concrete': 1}
    SEAT = {'green_wool': 5, 'green_terracotta': 1}
    # the wall that was in the photograph. It has a front.
    for x in range(4, 106):
        for y in range(0, 60):
            stripe = x % 12
            leaf = (x % 12 - 6) ** 2 + ((y + (x // 12) * 5) % 10 - 5) ** 2
            k.set(x, y, 5, 'spruce_planks')
            k.set(x, y, 6, WHITE if y < 6 or y > 56 else 'smooth_quartz' if y in (6, 56) else 'pink_terracotta' if leaf < 3 else 'white_terracotta' if stripe in (0, 1) else 'light_gray_terracotta' if stripe in (5, 6, 7) and leaf < 9 else 'pink_wool' if stripe in (2, 11) else 'white_wool')
    for x in range(8, 104, 16):
        k.fill(x, 0, 3, x + 1, 58, 4, 'stripped_spruce_log[axis=y]').line((x, 34, 4), (x, 1, 0), 'stripped_spruce_log[axis=y]')
    for y in (18, 38, 56):
        k.fill(6, y, 4, 104, y, 4, 'stripped_spruce_log[axis=x]')

    # the sofa
    X0, X1, Z0, Z1 = 8, 82, 12, 46
    for x in (X0 + 5, X1 - 5):
        for z in (Z0 + 4, Z1 - 5):
            k.solid((x - 4, 0, z - 4, x + 4, 5, z + 4), lambda px, y, pz: math.hypot(px - x, pz - z) - lerp([(0, 1.6), (1, 2.6), (3, 2.2), (5, 3.6)], y), ['dark_oak_planks'], 'dark_oak_planks')

    def sofa(x, y, z):
        base = brick((x - 45, y - 9, z - 29), 36.5, 4.6, 15.5, 2)
        back_ = brick((x - 45, y - 23, (z - 16) + (y - 23) * 0.10), 33, 19, 5.2, 4.6)
        arms = min(max(math.hypot(abs(x - 45) - 32, y - 22) - 6.6, abs(z - 29.5) - 17), max(abs(abs(x - 45) - 32) - 4.4, abs(y - 13) - 9, abs(z - 29.5) - 16.6))
        return min(base, back_, arms)
    body = k.solid((2, 4, 8, 88, 46, 50), sofa, [CLOTH, SEAT], 'air')
    # Three cushions and the gap behind them that everything goes down.
    for i in range(3):
        mx = 28 + i * 17
        k.solid((mx - 10, 12, 20, mx + 10, 23, 50), lambda x, y, z: brick((x - mx, y - 17 - 0.9 * math.cos((x - mx) / 8.4 * 1.5) * math.cos((z - 35) / 12.5 * 1.5), z - 35.5), 8.1, 3.4, 12, 2.6), [CLOTH, SEAT], 'white_wool')
        k.set(mx, 21, 35, 'dark_oak_button[face=floor]')
    for x in range(19, 72):
        for z in range(21, 24):
            for y in range(12, 24):
                if k.name(x, y, z):
                    k.set(x, y, z, 'air')
    # Buttons in the back, brass nails round the front of the arms.
    for x in range(22, 70, 12):
        for y, s in ((26, 0), (34, 6)):
            for z in range(17, 25):
                if not k.empty(x + s, y, z) and k.empty(x + s, y, z + 1):
                    k.set(x + s, y, z, 'green_terracotta').set(x + s, y, z + 1, 'dark_oak_button[face=wall,facing=south]')
                    break
    for s in (13, 77):
        for i in range(20):
            a = TAU * i / 20
            k.set(s + 5.4 * math.cos(a), 22 + 5.4 * math.sin(a), 47, GOLD)

    # Under it: what rolled there. Through the torn lining: the springs.
    for p in body:
        if p[1] == 5 and k.empty(*p) or p[1] == 6 and k.empty(*p):
            k.set(*p, 'spruce_planks' if p[1] == 6 else CLOTH)
    k.air(60, 4, 34, 63, 6, 37).fill(60, 1, 38, 63, 6, 38, 'spruce_planks').ladder(61, 37, 1, 6, 'north').ladder(62, 37, 1, 6, 'north')
    for i, (x, z) in enumerate([(x, z) for x in range(23, 72, 8) for z in (27, 34, 41)]):
        if abs(x - 61) < 4 and z == 34:
            continue
        for q in range(61):
            t = q / 60
            a = t * TAU * 2.0 + i
            for up in (0, 1) if q % 7 == 0 else (0,):
                k.soft(x + 1.7 * math.cos(a), 7 + t * 5.0 + up, z + 1.7 * math.sin(a), 'iron_block' if q % 9 < 6 else 'light_gray_concrete')
    for x in (30, 46, 66):
        k.set(x, 10, 30, 'light[level=12]').set(x, 10, 38, 'light[level=12]')
    # The arms are rooms and the ends of them are doors, as far as anybody in there is concerned.
    for s, x0 in ((-1, 10), (1, 74)):
        k.fill(x0 + 1, 6, 16, x0 + 5, 6, 43, 'spruce_planks').air(x0 + 1, 7, 16, x0 + 5, 15, 43).fill(x0, 16, 14, x0 + 6, 16, 45, 'spruce_planks')
    k.air(12, 7, 44, 14, 9, 48).air(12, 1, 47, 14, 6, 49)
    k.flight(12, 1, 54, 'north', 6, 3, 'dark_oak_stairs', under='dark_oak_planks').fill(12, 6, 46, 14, 6, 48, 'dark_oak_planks')
    k.air(16, 7, 28, 22, 9, 30).fill(16, 6, 28, 22, 6, 30, 'spruce_planks').air(68, 7, 28, 74, 9, 30).fill(68, 6, 28, 74, 6, 30, 'spruce_planks')
    k.bed(12, 7, 18, 'north', 'green').bed(14, 7, 18, 'north', 'white').set(11, 7, 21, 'barrel[facing=up]').set(11, 8, 21, LAMP).shelves(15, 7, 24, 'west', 4, 4).table(12, 7, 34, 2, 2, 'spruce', ('cake', 'candle[candles=3,lit=true]'))
    k.lamps(14, (13, 24), (13, 38)).lamps(14, (77, 24), (77, 38))
    # The arm on the right has the stair: up into the roll of it and out on the top.
    k.spiral(77, 34, 7, 28, 'spruce_slab', 'stripped_spruce_log[axis=y]', r=2, turn=((28 - 6) / 4 - 0.75) % 1)
    k.air(75, 17, 16, 79, 21, 31).air(75, 29, 26, 79, 31, 36)
    # Down the back of it: a comb to climb on and what the comb was looking for.
    for x in range(20, 71):
        k.set(x, 6, 22, 'spruce_planks').set(x, 6, 21, 'spruce_planks').set(x, 6, 23, 'spruce_planks')
        for z in (21, 22, 23):
            for y in range(7, 12):
                if (x // 5) % 3 == 0 or z != 23:
                    k.set(x, y, z, 'air')
    k.fill(24, 7, 20, 25, 23, 20, 'black_concrete').ladder(24, 21, 7, 22, 'south', None).ladder(25, 21, 7, 22, 'south', None)
    k.lump((36, 6, 20, 44, 14, 24), lambda x, y, z: max(math.hypot(x - 40, y - 10) - 3.4, abs(z - 22) - 0.6), GOLD).lump((50, 6, 20, 56, 12, 24), lambda x, y, z: max(math.hypot(x - 53, y - 9) - 2.6, abs(z - 21) - 0.6), 'copper_block')
    k.fill(60, 7, 22, 66, 8, 22, 'yellow_concrete').set(67, 7, 22, 'pink_concrete').set(59, 7, 22, BLACK).fill(30, 7, 22, 33, 7, 23, 'light_blue_wool').set(33, 8, 22, 'light_blue_wool')
    for x in (28, 47, 58):
        k.set(x, 13, 22, 'light[level=12]')
    # Under the sofa.
    k.ball(30, 3 - 1, 30, 1.6, 'light_blue_stained_glass').ball(50, 2, 20, 1.7, 'gray_wool').ball(22, 2, 38, 1.4, 'light_gray_wool').fill(40, 1, 38, 45, 1, 40, 'red_wool').set(46, 1, 38, 'red_wool')
    for x in (20, 34, 50, 66):
        for z in (20, 34):
            k.set(x, 3, z, 'light[level=12]')

    # A pillow in one corner and somebody's blanket over the back. The blanket is knitted, so it can be climbed.
    k.solid((56, 18, 22, 74, 36, 38), lambda x, y, z: brick(turned((66, 27, 27), yaw=-28, pitch=0, roll=24)(x, y, z), 6.6, 6.6, 2.4, 2), [lambda x, y, z: 'yellow_wool' if (x + y) % 5 else 'orange_wool'], 'white_wool')
    for x in range(30, 45):
        zf = None
        for y in range(44, 20, -1):
            zz = [z for z in range(9, 26) if not k.empty(x, y, z)]
            if zz:
                k.set(x, y, max(zz) + 1, {0: 'red_wool', 1: 'white_wool', 2: 'red_wool', 3: 'cyan_wool'}[(x // 3 + y // 3) % 4])
                k.set(x, y, min(zz) - 1, {0: 'red_wool', 1: 'white_wool', 2: 'red_wool', 3: 'cyan_wool'}[(x // 3 + y // 3) % 4]) if y > 34 else None
        tops = [z for z in range(8, 26) if not k.empty(x, 42, z)]
        for z in range(9, 26):
            y = max((q for q in range(38, 48) if not k.empty(x, q, z)), default=None)
            if y:
                k.set(x, y + 1, z, {0: 'red_wool', 1: 'white_wool', 2: 'red_wool', 3: 'cyan_wool'}[(x // 3 + z // 3) % 4])
    for x in (37, 38):
        last = None
        for y in range(21, 46):
            z = max((q for q in range(9, 30) if not k.empty(x, y, q) and k.name(x, y, q) != 'ladder'), default=None)
            if z is None:
                break
            k.set(x, y, z + 1, 'ladder[facing=south]')

    # the standard lamp
    LX, LZ = 95, 28
    k.solid((84, 0, 17, 106, 5, 39), lambda x, y, z: math.hypot(x - LX, z - LZ) - lerp([(0, 9.6), (2, 9.6), (3, 7), (5, 3)], y), ['dark_oak_planks'], 'dark_oak_planks')
    k.solid((88, 5, 21, 102, 58, 35), lambda x, y, z: math.hypot(x - LX, z - LZ) - lerp([(5, 2.4), (7, 3.4), (9, 1.9), (22, 1.7), (24, 3.2), (26, 1.7), (46, 1.5), (48, 2.8), (50, 1.5), (58, 1.5)], y), [lambda x, y, z: GOLD if y in (7, 24, 48) else 'dark_oak_planks'], 'dark_oak_planks')
    shade = [(50, 13.6), (72, 7.6)]
    for p in cells((80, 48, 13, 109, 73, 43), lambda x, y, z: 50 <= y <= 72 and math.hypot(x - LX, z - LZ) <= lerp(shade, y)):
        x, y, z = p
        r = math.hypot(x - LX, z - LZ)
        out = r > lerp(shade, y) - 1.3
        rib = (math.atan2(z - LZ, x - LX) * 8 / math.pi + 16) % 2 < 0.34
        if out:
            k.set(*p, VELVET if y in (50, 51, 71, 72) or rib else 'orange_stained_glass' if (y + round(math.atan2(z - LZ, x - LX) * 7)) % 9 == 0 else 'yellow_stained_glass')
        elif y == 54 and (r > lerp(shade, y) - 4.6 or min(abs(x - LX), abs(z - LZ)) < 1.5) and r > 2:
            k.set(*p, 'birch_planks')
    for i in range(72):
        a = TAU * i / 72
        k.soft(LX + 13.2 * math.cos(a), 49, LZ + 13.2 * math.sin(a), VELVET).soft(LX + 13.2 * math.cos(a), 48, LZ + 13.2 * math.sin(a), 'gold_block' if i % 3 == 0 else 'air')
    k.ball(LX, 62, LZ, 4, 'shroomlight').fill(LX, 57, LZ, LX, 60, LZ, GOLD).fill(LX, 66, LZ, LX, 71, LZ, GOLD).disc(LX, 72, LZ, 1.6, GOLD).set(LX, 73, LZ, GOLD).set(LX, 74, LZ, 'gold_block')
    # The cord one pulls. It comes down as far as the arm of the sofa.
    cx, cz = 84, 28
    k.fill(cx, 27, cz, cx, 60, cz, GILT).ladder(cx - 1, cz, 29, 54, 'west', None).ball(cx, 26, cz, 1.6, GOLD)
    k.air(cx - 1, 55, cz - 1, cx - 1, 58, cz + 1)
    for z in (cz - 1, cz, cz + 1):
        k.fill(cx - 1, 54, z, cx + 4, 54, z, 'birch_planks') if z != cz else k.fill(cx + 1, 54, z, cx + 4, 54, z, 'birch_planks')
    k.air(cx, 55, cz - 1, cx + 3, 57, cz - 1).air(cx, 55, cz + 1, cx + 3, 57, cz + 1)

    # what it costs
    for q in smooth([(77, 17, 48), (77, 16, 50), (77, 15, 51)], 8):
        k.set(q[0], q[1], q[2], 'white_wool')
    for y in range(1, 16):
        cut = max(0, y - 11)
        k.fill(67 + cut, y, 51, 87 - cut, y, 52, WHITE)
    k.set(77, 13, 51, 'air').set(77, 13, 52, 'air').fill(68, 1, 52, 86, 1, 52, 'red_concrete').print_('SALE', 77, 4, 53, 'south', 'red_concrete')
    # The roll of the arm on the left is where the children go.
    k.air(11, 16, 30, 11, 16, 30).ladder(11, 30, 7, 16, 'east', None).air(11, 17, 29, 14, 20, 32)
    k.bed(12, 17, 36, 'south', 'yellow').set(14, 17, 37, 'barrel[facing=up]').set(14, 18, 37, LAMP).set(13, 17, 20, 'loom[facing=south]').lamps(21, (13, 24), (13, 34))
    # Behind the wall there are rungs and a board across to the back of the sofa, for whoever does the dusting.
    k.ladder(57, 4, 1, 45, 'north', None).air(57, 46, 4, 57, 48, 8).air(56, 46, 5, 58, 48, 8).fill(55, 45, 3, 59, 45, 4, 'spruce_planks').fill(55, 46, 3, 59, 46, 3, 'spruce_fence').set(57, 45, 4, 'ladder[facing=north]')
    k.fill(56, 45, 5, 58, 45, 12, 'spruce_planks').fill(54, 45, 7, 54, 50, 7, GOLD).fill(60, 45, 7, 60, 50, 7, GOLD).fill(54, 50, 7, 60, 50, 7, GOLD)
    for x0, y0, x1, y1, sky, land in ((26, 45, 40, 55, 'light_blue_terracotta', 'lime_terracotta'), (70, 22, 84, 36, 'light_blue_concrete', 'cyan_terracotta')):
        k.fill(x0, y0, 7, x1, y1, 7, sky).fill(x0, y0, 7, x1, (y0 + y1) // 2, 7, land).frame(x0, y0, 7, x1, y1, 7, GOLD)
    # the photographer's camera. He has only gone to change the plate
    PX, PZ = 100, 60
    for dx, dz in ((-6, 5), (6, 5), (0, -7)):
        bar(k, (PX, 21, PZ), (PX + dx, 0.6, PZ + dz), 0.9, 'dark_oak_planks')
    into = turned((PX, 26, PZ), yaw=206)
    k.solid((PX - 13, 18, PZ - 13, min(109, PX + 13), 34, min(69, PZ + 13)), lambda x, y, z: min(brick(into(x, y, z), 2.0, 5.6, 5.6, 0.3), max(abs(into(x, y, z)[0] - 5) - 3.4, max(abs(into(x, y, z)[1]), abs(into(x, y, z)[2])) - 4.4 + 0.5 * math.cos(into(x, y, z)[0] * 3.1)), brick((into(x, y, z)[0] - 9.4, into(x, y, z)[1], into(x, y, z)[2]), 1.4, 5.0, 5.0, 0.3)),
            [lambda x, y, z: 'dark_oak_planks' if abs(into(x, y, z)[0] - 5) > 3.2 else 'red_terracotta'], 'air')
    k.lump((PX - 18, 18, PZ - 13, PX + 4, 34, PZ + 9), lambda x, y, z: max(math.hypot(into(x, y, z)[1], into(x, y, z)[2]) - 3.0, abs(into(x, y, z)[0] - 12) - 2.0), lambda x, y, z: 'glass' if math.hypot(into(x, y, z)[1], into(x, y, z)[2]) < 2 and into(x, y, z)[0] > 11.5 else GOLD)
    k.fill(PX - 1, 21, PZ - 1, PX + 1, 21, PZ + 1, 'dark_oak_planks')
    for p in cells((PX - 12, 20, PZ - 12, 109, 22, 69), lambda x, y, z: abs(into(x, y, z)[0] - 4) < 7 and abs(into(x, y, z)[2]) < 3.6):
        k.set(*p, 'spruce_planks' if p[1] == 21 else k.name(*p) and 'dark_oak_planks' or 'air')
    for p in cells((PX - 12, 22, PZ - 12, 109, 26, 69), lambda x, y, z: abs(into(x, y, z)[0] - 4) < 6.4 and abs(into(x, y, z)[2]) < 2.9 and y < 26):
        k.set(*p, 'air')
    k.fill(PX + 1, 1, PZ + 1, PX + 1, 21, PZ + 1, 'dark_oak_planks').ladder(PX + 1, PZ + 2, 1, 21, 'south', None).air(PX + 1, 22, PZ + 2, PX + 1, 24, PZ + 3).set(PX + 1, 21, PZ + 2, 'ladder[facing=south]')
    k.set(PX - 1, 26, PZ, 'light[level=13]')
    street(k, lambda x, z: max(abs(x - 54.5) / 55.5, abs(z - 34.5) / 35.5), lambda x, z: 4 < x < 106 and 6 < z < 60)
    for x, z in ((4, 60), (56, 62), (90, 62), (4, 10)):
        k.lamp(x, 1, z, 5, 'dark_oak_fence', foot='polished_andesite')
    k.loot(LX + 6, 55, LZ, 'west').loot(70, 7, 22, 'west').loot(13, 17, 42, 'north', kind='barrel')
    k.note(58, 1, 56, 'Display Card', 'Three-piece suite, as shown. Wardrobe, as shown. Wall, as shown.',
           'We were asked to take the fourth wall out for the photograph. The photographer has not yet said we can put it back.', facing='south')
    k.note(44, 7, 22, 'Down the Back', 'Found so far: one coin, one other coin, a comb, a pencil, a sock. The comb is ours now and we use it as a ladder.',
           'There is a chest at the far end. We do not know who sits so heavily that a chest goes down.', facing='east')
    k.finish(ground=KERB)


# the arcade

def arcade(c):
    k = Giant(c.build('pane_arcade', (84, 76, 88), 'the arcade, which is a till with its drawer out. It has shops in it on both sides and a second set of roof ribs one block off the first, put up by a builder who measured twice and was given the same number both times'))
    seed(k, 'till')
    X0, X1 = 10, 70
    CASE, SHINE, WOOD = {'yellow_terracotta': 6, GILT: 1}, GOLD, 'dark_oak_planks'
    SIDE = [(6, 0), (46, 0), (46, 15), (43, 17), (28, 35), (26, 36), (26, 39), (24, 41), (24, 58), (22, 61), (10, 61), (7, 58), (6, 40)]

    def case(x, y, z, grow=0.0):
        """Whether a place is in the till, whose side is one outline."""
        return X0 - grow <= x <= X1 + grow and inside(SIDE, z, y)
    shell = {(x, y, z) for x in range(X0, X1 + 1) for z in range(5, 48) for y in range(0, 63) if case(x, y, z)}
    for p in shell:
        x, y, z = p
        rim = any((x + a, y + b, z + d) not in shell for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1))
        k.set(*p, 'air' if not rim and y > 0 else 'spruce_planks' if y == 0 else WOOD if y < 3 else SHINE if x in (X0, X1) and any((x, y + b, z + d) not in shell for b, d in ((1, 0), (-1, 0), (0, 1), (0, -1))) else CASE)
    # What is pressed into the brass: a leaf that comes round and round again.
    for x in (X0 - 1, X1 + 1):
        for z in range(9, 45):
            for y in range(4, 58):
                if (x + (1 if x < X0 else -1), y, z) in shell:
                    u, v = (z - 9) % 9 - 4, (y - 4) % 9 - 4
                    if abs(math.hypot(u, v) - 3.2) < 0.55 or abs(u) == abs(v) and abs(u) < 3:
                        k.set(x, y, z, SHINE if abs(u) == abs(v) else GILT)
    for x in range(X0 + 2, X1 - 1):
        for y in range(4, 40):
            if (x, y, 6) in shell and (abs(math.hypot((x - 12) % 9 - 4, (y - 4) % 9 - 4) - 3.2) < 0.55):
                k.set(x, y, 5, GILT)

    # the window at the top. All four flags are up
    k.air(X0 + 4, 44, 23, X1 - 4, 56, 24).fill(X0 + 4, 44, 24, X1 - 4, 56, 24, 'glass').frame(X0 + 3, 43, 25, X1 - 3, 57, 25, SHINE)
    for i, t in enumerate('SOLD'):
        x = 23 + i * 11
        k.fill(x - 4, 44, 22, x + 5, 55, 22, WHITE).print_(t, x + 0.5, 45, 23, 'south', BLACK, 2)
        k.fill(x, 41, 21, x, 44, 21, 'iron_block')
    # A crest, as on anything that is only a box.
    for x in range(X0 + 6, X1 - 5):
        h = 9 * (1 - ((x - 40) / 25.0) ** 2) + 1.6 * math.cos((x - 40) * 0.55)
        for y in range(62, 62 + max(0, round(h))):
            k.fill(x, y, 15, x, y, 17, SHINE if y == 61 + round(h) else CASE)
    k.ball(40, 68, 16, 3, SHINE).ball(X0 + 3, 63, 16, 2.4, SHINE).ball(X1 - 3, 63, 16, 2.4, SHINE)

    # the keys. Somebody has them half pressed, and from left to right and back they are a stair
    n = 0
    for row, (z, base) in enumerate(((42, 18), (37.6, 23), (33.4, 28), (29.2, 33))):
        order = range(9) if row % 2 == 0 else range(8, -1, -1)
        for i, col in enumerate(order):
            x = 15 + col * 6.2
            y = base + round(i * 0.62)
            foot = max((q for q in range(14, 40) if (round(x), q, round(z)) in shell), default=15)
            k.fill(round(x), foot, round(z), round(x), y, round(z), 'iron_block')
            k.disc(round(x), y, round(z), 2.3, WHITE if (row + col) % 4 else 'red_concrete').disc(round(x), y, round(z), 2.3, SHINE, inner=1.7)
    for y in range(15, 18):
        k.set(12, y, 45, 'air')
    # Up to the first key by a pile of change that nobody took.
    for i, (x, z, h) in enumerate(((4, 52, 3), (4, 46, 6), (5, 41, 9), (4, 35, 12), (6, 41, 15))):
        for y in range(1, h + 1):
            k.disc(x + (0.5 if y % 2 else 0), y, z, 2.7, (SHINE, 'waxed_copper_block', 'light_gray_concrete')[(i + y // 3) % 3])
    k.fill(8, 15, 40, 11, 15, 43, SHINE).fill(10, 16, 40, 13, 18, 44, 'air').fill(9, 15, 41, 14, 15, 44, SHINE)
    # The ledge over the keys and the little door for the flags.
    k.fill(X0 + 1, 36, 26, X1 - 1, 36, 28, SHINE).fill(X0 + 1, 37, 26, X1 - 1, 40, 27, 'air')
    k.air(X0 + 3, 37, 24, X0 + 5, 39, 27).fill(X0 + 2, 36, 22, X0 + 6, 36, 26, WOOD)
    # Inside: floors for the counting, the works and the flags.
    k.fill(X0 + 1, 14, 7, X1 - 1, 14, 44, 'spruce_planks')
    for p in shell:
        if p[1] in (28, 41) and k.empty(*p):
            k.set(*p, 'spruce_planks')
        elif p[1] == 14 and k.name(*p) == 'spruce_planks' and not (X0 < p[0] < X1):
            k.set(*p, WOOD)
    k.spiral(60, 14, 1, 14, 'spruce_slab', 'stripped_spruce_log[axis=y]', r=2, turn=(14 / 4 - 0.25) % 1).spiral(20, 14, 15, 28, 'spruce_slab', 'stripped_spruce_log[axis=y]', r=2, turn=(14 / 4 - 0.25) % 1).spiral(60, 14, 29, 41, 'spruce_slab', 'stripped_spruce_log[axis=y]', r=2, turn=(13 / 4 - 0.25) % 1)
    k.air(X0 + 2, 37, 20, X0 + 6, 39, 24).fill(X0 + 2, 36, 18, X0 + 6, 36, 25, WOOD).fill(X0 + 2, 29, 18, X0 + 2, 35, 18, 'air')
    k.ladder(X0 + 7, 20, 29, 36, 'east', WOOD)
    k.ladder(X0 + 3, 17, 37, 41, 'south', WOOD).air(X0 + 3, 42, 17, X0 + 3, 44, 17)
    finish_till(k, X0, X1, shell, CASE, SHINE, WOOD)


def finish_till(k, X0, X1, shell, CASE, SHINE, WOOD):
    """What is in the till, and the drawer with its two rows of shops."""
    # The bell that rings when it opens, a drum of paper and the wheels that never let two flags stand up at once.
    k.ball(40, 35, 14, 3.6, SHINE, hollow=1).fill(40, 38, 14, 40, 41, 14, 'iron_block').wheel(28, 34, 12, 4, 'z', SHINE, GILT, 'iron_block').wheel(50, 34, 12, 4, 'z', GILT, SHINE, 'iron_block').wheel(34, 21, 10, 5, 'z', SHINE, GILT, 'iron_block').wheel(48, 20, 10, 4, 'z', GILT, SHINE, 'iron_block')
    for x, y, z in ((28, 34, 12), (50, 34, 12), (34, 21, 10), (48, 20, 10)):
        k.fill(x, y, 6, x, y, z, 'iron_block')
    k.fill(24, 15, 34, 24, 22, 34, WHITE).solid((28, 15, 32, 50, 24, 40), lambda x, y, z: math.hypot(y - 19, z - 36) - 3.6, ['white_wool'], 'white_wool')
    k.desk(40, 15, 24, 'south', 5, 'dark_oak').bed(13, 15, 34, 'west', 'yellow').bed(13, 15, 37, 'west', 'red').set(12, 15, 35, 'barrel[facing=up]').set(12, 16, 35, LAMP).crates(64, 15, 20, 7, ('barrel[facing=up]', GOLD, 'spruce_planks', 'waxed_copper_block'))
    k.shelves(30, 1, 8, 'south', 6, 4).shelves(40, 1, 8, 'south', 6, 4).table(50, 1, 20, 4, 2, 'dark_oak', ('candle[candles=3,lit=true]', '', 'cake')).crates(14, 1, 12, 9, (GOLD, 'barrel[facing=up]', 'waxed_copper_block', GILT))
    k.lamps(12, *[(x, z) for x in (20, 36, 52) for z in (14, 28, 38)]).lamps(26, *[(x, z) for x in (16, 30, 46, 62) for z in (16, 28)]).lamps(39, *[(x, 15) for x in (22, 34, 46, 58)]).lamps(59, *[(x, 14) for x in (18, 32, 46, 60)])
    # the crank
    k.lump((X1, 18, 20, 83, 44, 34), lambda x, y, z: min(rod((x, y, z), (X1 + 1, 30, 27), (X1 + 6, 30, 27), 2.6), rod((x, y, z), (X1 + 6, 30, 27), (X1 + 7, 41, 23), 1.6), rod((x, y, z), (X1 + 7, 41, 23), (X1 + 12, 41, 23), 1.9)), lambda x, y, z: WOOD if x > X1 + 8 else SHINE)

    # the drawer
    D0, D1, Z1 = 14, 66, 82
    k.fill(D0, 0, 44, D1, 0, Z1, PARQUET).fill(D0, 1, 44, D0 + 1, 12, Z1, WOOD).fill(D1 - 1, 1, 44, D1, 12, Z1, WOOD).fill(D0, 1, Z1 - 1, D1, 13, Z1, WOOD)
    k.fill(D0 - 2, 0, Z1 + 1, D1 + 2, 15, Z1 + 2, CASE).frame(D0 - 2, 0, Z1 + 2, D1 + 2, 15, Z1 + 2, SHINE)
    k.air(D0 + 2, 1, 44, D1 - 2, 12, Z1 - 2)
    for p in list(shell):
        if D0 + 1 < p[0] < D1 - 1 and p[2] > 43 and 0 < p[1] < 12:
            k.set(*p, 'air')
    # In under the handle.
    k.air(36, 1, Z1 - 1, 44, 7, Z1 + 2).fill(36, 0, Z1 - 1, 44, 0, Z1 + 2, PARQUET)
    bar(k, (30, 10, 86), (50, 10, 86), 1.3, SHINE)
    for x in (30, 50):
        bar(k, (x, 10, 83), (x, 10, 86), 1.3, SHINE)
    # A street down the middle and four shops on either side. Every one of them is number nine.
    AISLE0, AISLE1 = 34, 46
    shops = (('red', 'hats'), ('yellow', 'buns'), ('light_blue', 'soap'), ('lime', 'shoes'), ('pink', 'lamps'), ('orange', 'books'), ('cyan', 'clocks'), ('magenta', 'toys'))
    for i in range(4):
        za, zb = 45 + i * 9, 45 + i * 9 + 8
        for s in (0, 1):
            a, b = (D0 + 2, AISLE0 - 1) if s == 0 else (AISLE1 + 1, D1 - 2)
            face = AISLE0 - 1 if s == 0 else AISLE1 + 1
            colour, what = shops[i * 2 + s]
            k.fill(a, 1, zb, b, 10, zb, WOOD)
            k.fill(face, 1, za, face, 9, zb, colour + '_concrete').fill(face, 2, za + 1, face, 5, zb - 4, 'glass').air(face, 1, zb - 3, face, 3, zb - 2).fill(face, 7, za, face, 9, zb, WHITE)
            out = face + (1 if s == 0 else -1)
            for z in range(za, zb):
                k.set(out, 6, z, (colour + '_wool') if z % 2 else 'white_wool')
            # A nine over the door, three wide and five high, in the fascia.
            for u, v in ((0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (2, 3), (0, 4), (1, 4), (2, 4)):
                k.set(face, 11 - v, za + 3 + (2 - u if s == 0 else u), BLACK)
            m = (a + b) // 2
            z = za + 2
            k.lamps(8, (m - 4, za + 4), (m + 4, za + 4))
            k.fill(m - 6 if s == 0 else m - 2, 1, zb - 2, m + 2 if s == 0 else m + 6, 1, zb - 2, WOOD)
            far, wall_ = (a, 'east') if s == 0 else (b, 'west')
            for q in range(za + 1, zb - 1, 2):
                k.set(far, 1, q, 'barrel[facing=%s]' % wall_).set(far, 2, q, {'hats': 'black_wool', 'buns': 'cake', 'soap': 'pink_concrete', 'shoes': 'brown_wool', 'lamps': LAMP, 'books': 'bookshelf', 'clocks': 'gold_block', 'toys': 'yellow_wool'}[what])
                k.set(m + (3 if s == 0 else -3), 1, q, 'barrel[facing=up]').set(m + (3 if s == 0 else -3), 2, q, {'hats': 'black_carpet', 'buns': 'cake', 'soap': 'white_candle[candles=4,lit=true]', 'shoes': 'brown_carpet', 'lamps': 'soul_lantern', 'books': 'white_carpet', 'clocks': 'yellow_carpet', 'toys': 'red_carpet'}[what]) if q < zb - 3 else None
    # The glass over the street, with its ribs, and then with its ribs.
    for z in range(45, Z1 - 1):
        for x in range(AISLE0 - 1, AISLE1 + 2):
            h = 11 + round(math.sqrt(max(0, 7.4 ** 2 - (x - 40) ** 2)) * 0.72)
            k.set(x, h, z, SHINE if (z - 45) % 6 == 0 else 'light_gray_concrete' if (z - 45) % 6 == 1 else 'glass')
            if x in (AISLE0 - 1, AISLE1 + 1):
                k.fill(x, 10, z, x, h, z, WHITE)
    for i in range(4):
        for a, b in ((D0 + 2, AISLE0 - 2), (AISLE1 + 2, D1 - 2)):
            k.fill(a, 10, 45 + i * 9, b, 10, 45 + i * 9 + 8, 'glass')
            for x in range(a, b + 1, 6):
                k.fill(x, 10, 45 + i * 9, x, 10, 45 + i * 9 + 8, WOOD)
    k.lamps(13, (40, 50), (40, 62), (40, 74))
    street(k, lambda x, z: max(abs(x - 41.5) / 42.5, abs(z - 43.5) / 44.5), lambda x, z: False)
    for x, z in ((6, 84), (74, 84), (78, 50), (78, 12), (4, 12)):
        k.lamp(x, 1, z, 5, 'dark_oak_fence', foot='polished_andesite')
    k.loot(40, 42, 18, 'north').loot(64, 1, 47, 'west', kind='barrel')
    k.note(40, 1, 78, 'Arcade Rules', 'No ball games. No cycling. No standing in front of a shop for longer than it takes to see yourself.',
           'Shopfront 9 sold. Shopfront 9 sold. Shopfront 9 sold. Please stop selling shopfront 9.', facing='south')
    k.note(38, 42, 20, 'To Whoever Rings Up', 'Do not press anything on the way. The keys are half down because two of us are standing on them.',
           'The flags say sold because that is all they can say. There is a chest behind them for the change.', facing='north')
    k.finish(ground=KERB)


# the shop window

def shop_window(c):
    k = Giant(c.build('pane_shop_window', (96, 78, 72), 'the shop window the copy was made from: a bay of plate glass, one hat on a stand and, in the mirror behind it, whoever stopped to look and was still looking when the glass was taken'))
    seed(k, 'hat')
    FRAME, DARK = 'dark_prismarine', 'dark_oak_planks'
    X0, X1, F = 6, 90, 5
    # the front of the shop: a riser, a floor to stand things on, two posts, a board where the name was and an awning
    k.fill(X0, 0, 8, X1, 0, 50, PARQUET)
    k.fill(X0, 1, 8, X1, F, 8, DARK).fill(X0, 1, 50, 71, F - 1, 50, FRAME).fill(X0, 1, 8, X0, F, 50, FRAME).fill(X1, 1, 8, X1, F, 50, FRAME)
    k.fill(X0, F, 8, 70, F, 50, VELVET).fill(X0, F, 49, 70, F, 50, GILT)
    for x in range(X0 + 2, 69, 6):
        k.frame(x, 1, 51, x + 4, F - 1, 51, 'prismarine_bricks')
    for x in (X0, 28, 50, 70):
        k.fill(x, 1, 49, x + 1, 56, 50, FRAME).fill(x - 1, 1, 48, x + 2, 3, 51, 'prismarine_bricks').fill(x - 1, 53, 48, x + 2, 56, 51, 'prismarine_bricks')
    k.fill(X1 - 1, 1, 49, X1, 56, 50, FRAME)
    for x in range(X0 + 2, 70):
        if k.empty(x, 20, 50):
            k.fill(x, F + 1, 50, x, 52, 50, 'glass')
            k.set(x, 42, 50, FRAME)
    for z in range(9, 49):
        k.fill(X0, F + 1, z, X0, 52, z, 'glass' if 30 < z < 48 else 'light_gray_terracotta')
    # The name has been taken down. One can see that it was there.
    k.fill(X0 - 2, 57, 47, X1 + 2, 68, 51, 'black_terracotta').frame(X0 - 2, 57, 52, X1 + 2, 68, 52, GILT)
    x = 20
    for w in (6, 6, 6, 0, 6, 6, 6, 6):
        if w:
            k.fill(x, 60, 51, x + w - 1, 65, 51, 'gray_terracotta').set(x, 60, 52, 'iron_bars').set(x + w - 1, 65, 52, 'iron_bars')
        x += 8
    for x in range(X0 - 2, X1 + 3):
        for i in range(17):
            z, y = 52 + i, 57 - round(i * 0.36)
            k.set(x, y, z, 'red_wool' if (x // 4) % 2 else 'white_wool')
        k.fill(x, 48 + (0 if x % 4 in (1, 2) else 1), 69, x, 51, 69, 'red_wool' if (x // 4) % 2 else 'white_wool')
    for x in (X0, 48, X1):
        k.line((x, 46, 52), (x, 51, 67), 'iron_block')
    # Walls at the back and the sides. There are beams for a ceiling and there is no ceiling, as with everything that is indoors here.
    k.fill(X0, F, 8, X1, 56, 8, DARK).fill(X1, F, 8, X1, 56, 50, 'light_gray_terracotta')
    k.fill(X0, 57, 7, X1, 57, 9, 'smooth_quartz')
    for z in (20, 33):
        k.fill(X0, 55, z, X1, 56, z, 'smooth_quartz')
    for x in (X0, 28, 50, 70, X1):
        k.fill(x, 56, 8, x, 56, 50, 'smooth_quartz')
    for x in range(X0 + 1, 71):
        for y in range(F + 1, 56):
            k.set(x, y, 9, 'white_terracotta' if (x // 3) % 2 else WHITE)
    k.fill(X0 + 1, 52, 10, 70, 55, 11, VELVET)
    for x in range(X0 + 1, 71, 3):
        k.fill(x, 51 - x % 2, 11, x, 51, 11, GOLD)
    for x in range(X0 + 3, 70, 5):
        k.set(x, F, 48, 'ochre_froglight').set(x, F, 47, GOLD)
    for x in range(14, 68, 9):
        for z in (20, 33):
            k.fill(x, 52, z, x, 54, z, CHAIN).set(x, 51, z, 'ochre_froglight')

    # the mirror, and in it whoever it is
    MX = 44
    k.fill(MX - 23, F + 1, 11, MX + 23, 50, 12, SILVER).fill(MX - 23, F + 1, 13, MX + 23, 50, 13, 'light_blue_stained_glass')
    for x in range(MX - 26, MX + 27):
        for y in range(F + 1, 54):
            e = max(abs(x - MX) - 22, y - 47)
            if 0 < e <= 3.6:
                k.fill(x, y, 11, x, y, 14 + (1 if e < 2.4 and (x + y) % 3 else 0), GILT if (x + y) % 4 else GOLD)
    for a in range(24):
        t = a / 23 * math.pi
        k.ball(MX - 12 * math.cos(t), 50 + 4.4 * math.sin(t), 14, 1.5, GOLD)

    def man(x, y):
        """The outline of somebody who has stopped to look, one hand flat on the glass."""
        u, v = x - MX - 9, y - F - 1
        head = math.hypot(u / 1.0, (v - 35.5) / 1.18) - 4.0
        neck = max(abs(u) - 1.7, abs(v - 31) - 2)
        body = max(abs(u) - lerp([(0, 5.6), (14, 5.4), (24, 7.2), (29, 6.6), (31, 3)], v), v - 30.5, 0 - v)
        coat = max(abs(u) - lerp([(0, 8.4), (10, 7.0), (17, 5.6)], v), v - 17, 4 - v)
        arm = min(rod((u, v, 0), (-6.6, 28, 0), (-13, 21, 0), 2.0), rod((u, v, 0), (-13, 21, 0), (-15.5, 31, 0), 1.8), max(abs(u + 15.6) - 2.2, abs(v - 34) - 2.6))
        other = rod((u, v, 0), (7, 27, 0), (9.4, 13, 0), 1.9)
        return min(head, neck, body, coat, arm, other)
    for x in range(MX - 22, MX + 23):
        for y in range(F + 1, 50):
            d = man(x, y)
            if d <= 0:
                g = 'gray_concrete' if d > -0.9 else 'light_gray_concrete' if (x + y) % 5 else 'light_gray_terracotta'
                k.set(x, y, 13, g)
                if d < -1.2:
                    k.set(x, y, 14, g)
    # The second edge of him, three blocks off.
    for x in range(MX - 22, MX + 23):
        for y in range(F + 1, 50):
            if -0.9 < man(x + 3, y - 2) <= 0 and man(x, y) > 0.5:
                k.set(x, y, 13, 'white_stained_glass')
    for fx, fy in ((-2, 36), (2, 36)):
        k.set(MX + 9 + fx, F + 1 + fy, 14, WHITE)
    # A door in the frame of it, where one would put a price.
    k.air(MX - 20, F + 1, 8, MX - 18, F + 3, 15).fill(MX - 21, F + 1, 14, MX - 21, F + 4, 15, GOLD).fill(MX - 17, F + 1, 14, MX - 17, F + 4, 15, GOLD).fill(MX - 21, F + 4, 14, MX - 17, F + 4, 15, GOLD)
    k.flight(MX - 18, 1, 2, 'south', 6, 3, 'dark_oak_stairs', under=DARK)

    # the hat on its stand
    HX, HZ, B = 27, 30, 22
    k.solid((HX - 12, F, HZ - 12, HX + 12, B, HZ + 12), lambda x, y, z: math.hypot(x - HX, z - HZ) - lerp([(F, 11), (F + 2, 11), (F + 3, 7), (F + 5, 4.6), (F + 8, 3.7), (B - 4, 3.7), (B - 1, 7), (B, 9)], y), [lambda x, y, z: GILT if y in (F + 2, F + 8, B - 1) else DARK], 'air')

    def hat(x, y, z):
        r = math.hypot(x - HX, z - HZ)
        dip = 1.6 * abs(math.cos(math.atan2(z - HZ, x - HX))) ** 2
        brim = max(r - 18.4, abs(y - B - 1 - dip * (r / 18.4) ** 3 * 1.6) - 1.0)
        return min(brim, max(r - lerp([(B, 11.6), (B + 14, 11.0), (B + 27, 12.4)], y), B - y, y - B - 27))
    crown = k.solid((HX - 20, B - 1, HZ - 20, HX + 20, B + 28, HZ + 20), hat, [lambda x, y, z: 'red_wool' if B + 2 < y < B + 7 and math.hypot(x - HX, z - HZ) < 13 else 'gray_concrete' if math.sin(math.atan2(z - HZ, x - HX) * 3 + 0.6) > 0.72 and y > B + 2 or abs(y - B - 1) > 0.5 and y < B + 2 and (x + z) % 2 else 'black_wool' if (x * 3 + y + z * 2) % 7 else 'gray_wool'], 'air')
    k.hollow((HX - 11, B + 1, HZ - 11, HX + 11, B + 26, HZ + 11), lambda x, y, z: math.hypot(x - HX, z - HZ) - 9.8)
    for p in cells((HX - 12, B + 1, HZ - 12, HX + 12, B + 23, HZ + 12), lambda x, y, z: 9.6 < math.hypot(x - HX, z - HZ) < 10.6):
        k.set(*p, 'red_terracotta' if (round(math.atan2(p[2] - HZ, p[0] - HX) * 9)) % 3 else 'pink_terracotta')
    k.hollow((HX - 11, B + 25, HZ - 11, HX + 11, B + 28, HZ + 11), lambda x, y, z: math.hypot(x - HX, z - HZ) - 9.4)
    for y in (B, B + 8, B + 16, B + 24):
        k.disc(HX, y, HZ, 10.4, 'birch_planks' if y < B + 24 else 'black_wool')
    # A bow on the band, a feather and a ticket that says what it would cost if it were for sale.
    k.ball(HX + 12, B + 5, HZ, 2.4, 'red_concrete', squash=1.2).ball(HX + 12, B + 4, HZ + 4, 2.2, 'red_wool').ball(HX + 12, B + 4, HZ - 4, 2.2, 'red_wool')
    for i in range(40):
        t = i / 39
        x, y, z = HX + 12.6 + 2.0 * math.sin(t * 2.6), B + 6 + 24 * t, HZ + 1 - 8 * t * t
        w = 2.6 * math.sin(math.pi * min(1, t * 1.05 + 0.05))
        k.fill(round(x), round(y), round(z - w), round(x), round(y), round(z + w), 'light_blue_wool' if i % 4 else 'cyan_wool').set(x, y, z, WHITE)
    # Up through the stand and through three rooms to the dent in the top of it.
    k.fill(HX - 2, F, HZ - 2, HX + 2, F, HZ + 2, DARK).air(HX - 2, F + 1, HZ - 2, HX + 2, F + 5, HZ + 2).air(HX - 1, F + 1, HZ, HX + 1, F + 3, HZ + 12)
    k.spiral(HX, HZ, F + 1, B + 24, 'dark_oak_slab', 'stripped_dark_oak_log[axis=y]', r=2, turn=((B + 24 - F) / 4 - 0.25) % 1)
    for y in (F + 9, B + 4, B + 12, B + 20):
        k.set(HX, y, HZ, 'sea_lantern')
    for y in (B + 6, B + 14, B + 22):
        k.lamps(y + (1 if y < B + 22 else 0), (HX - 6, HZ), (HX + 6, HZ), (HX, HZ - 6))
    for y in (B + 11, B + 19):
        for a in range(8):
            t = TAU * (a + 0.5) / 8
            for q in range(10, 13):
                k.set(HX + q * math.cos(t), y, HZ + q * math.sin(t), 'gray_stained_glass').set(HX + q * math.cos(t), y + 1, HZ + q * math.sin(t), 'gray_stained_glass')
    y = B + 1
    k.table(HX - 7, y, HZ - 3, 2, 3, 'dark_oak', ('cake', '', 'candle[candles=3,lit=true]')).chair(HX - 5, y, HZ - 3, 'west', 'dark_oak_stairs').set(HX + 6, y, HZ + 5, 'loom[facing=west]').set(HX + 7, y, HZ + 3, 'red_wool').set(HX + 7, y + 1, HZ + 3, 'white_wool').set(HX + 7, y, HZ - 3, 'barrel[facing=up]')
    y = B + 9
    k.bed(HX - 7, y, HZ + 2, 'west', 'red').bed(HX - 7, y, HZ - 2, 'west', 'black').set(HX + 7, y, HZ + 2, 'barrel[facing=up]').set(HX + 7, y + 1, HZ + 2, LAMP).set(HX + 6, y, HZ - 5, 'cartography_table')
    y = B + 17
    k.shelves(HX - 3, y, HZ - 8, 'south', 6, 4).desk(HX, y, HZ + 6, 'north', 3, 'dark_oak').set(HX + 7, y, HZ - 3, 'jukebox')
    for a in range(20):
        t = TAU * a / 20
        k.set(HX + 11.3 * math.cos(t), B + 28, HZ + 11.3 * math.sin(t), 'black_wool' if a % 2 else 'black_carpet')

    # the way in, which is the door of the shop. It is open by as much as somebody can squeeze through
    k.fill(72, 0, 40, 88, 0, 50, 'smooth_stone').fill(71, 1, 9, 71, 55, 48, 'light_gray_terracotta')
    for x in range(72, 89):
        for y in range(1, 57):
            if y > 40:
                k.set(x, y, 50, 'glass' if 42 < y < 54 and x not in (72, 80, 88) else FRAME)
    for i in range(16):
        x, z = 88 - round(i * 0.80), 49 - round(i * 0.6)
        for y in range(1, 40):
            edge = i in (0, 1, 14, 15) or y < 9 or y > 36 or y in (20, 21)
            k.set(x, y, z, FRAME if edge else 'glass').set(x, y, z - 1, FRAME if edge else 'glass')
    k.ball(77, 18, 41, 1.8, GOLD).ball(76, 52, 46, 2.2, GOLD).line((76, 54, 46), (76, 56, 46), 'iron_block')
    # Behind the window: what the hat would go home in. One of the boxes is somebody's.
    k.fill(72, 0, 9, 89, 0, 39, PARQUET)
    for x, z, r, y0, h, a, b in ((80, 18, 7.4, 1, 11, 'pink_concrete', 'white_concrete'), (81, 19, 6.2, 12, 9, 'light_blue_concrete', 'white_concrete'), (79, 18, 5.0, 21, 8, 'yellow_concrete', 'orange_concrete'), (81, 34, 5.4, 1, 8, 'lime_concrete', 'white_concrete')):
        k.solid((int(x - r - 1), y0, int(z - r - 1), int(x + r + 1), y0 + h, int(z + r + 1)), lambda px, y, pz: max(math.hypot(px - x, pz - z) - r - (0.8 if y > y0 + h - 4 else 0), y - y0 - h + 1), [lambda px, y, pz: a if int((math.atan2(pz - z, px - x) / TAU + 1) * 16) % 2 or y > y0 + h - 4 else b], 'air')
        k.disc(x, y0, z, r - 1, 'birch_planks')
    k.air(78, 2, 23, 80, 4, 27).fill(78, 1, 24, 80, 1, 26, 'birch_planks').fill(78, 1, 27, 80, 1, 27, 'birch_stairs[facing=north]')
    k.fill(80, 2, 13, 80, 21, 13, 'birch_planks').ladder(80, 14, 2, 21, 'south', None).air(80, 22, 14, 80, 24, 14)
    k.bed(77, 2, 17, 'west', 'pink').set(84, 2, 16, 'barrel[facing=up]').set(84, 3, 16, LAMP).lamps(9, (80, 18)).lamps(18, (81, 20)).lamps(26, (79, 18)).set(84, 13, 19, 'barrel[facing=up]').set(78, 13, 21, 'white_wool').set(78, 22, 18, 'crafting_table')
    # Under the window lies what was in it before, by order of the year.
    k.air(71, 1, 32, 71, 3, 34)
    for i, (x, z) in enumerate([(x, z) for x in range(12, 68, 9) for z in (16, 28, 40)]):
        if math.hypot(x - HX, z - HZ) < 6:
            continue
        what = ('brown_wool', 'gray_wool', 'red_wool', 'white_wool', 'blue_wool')[i % 5]
        k.fill(x, 1, z, x, 1, z, 'dark_oak_fence').disc(x, 2, z, 2.2, what).disc(x, 3, z, 1.2, what)
    k.lamps(4, *[(x, z) for x in (18, 36, 54, 68) for z in (12, 22, 34, 46)], chain='iron_chain[axis=y]', most=2)
    # Up from the shop onto the floor of the window, by the hatch the dresser uses.
    k.air(71, F + 1, 24, 71, F + 3, 26).flight(76, 1, 24, 'west', F, 3, 'dark_oak_stairs', under=DARK).fill(71, F, 24, 72, F, 26, DARK)
    k.zone('subject', MX - 2, F + 1, 16, MX + 16, F + 12, 26)
    street(k, lambda x, z: max(abs(x - 47.5) / 48.5, abs(z - 35.5) / 36.5))
    for x, z in ((4, 58), (92, 58), (48, 60)):
        k.lamp(x, 1, z, 5, 'dark_oak_fence', foot='polished_andesite')
    k.loot(HX - 6, B + 25, HZ, 'east').loot(HX + 6, B + 17, HZ + 3, 'west', kind='barrel').loot(82, 13, 23, 'north', kind='barrel')
    k.note(HX + 14, F + 1, 40, "Window Dresser's Card", 'Display 1 of 1: one hat, on a stand. Please do not move the hat. Please do not stand where the hat can see you.',
           'Whoever is in the mirror behind it has been in it since the display went up. Do not tap the glass. It does not tap back, it only moves its hand to where yours was.', facing='north')
    k.note(HX - 5, B + 17, HZ + 4, 'Size', 'It is a six and seven eighths, by the label. We have counted the rooms and there are three and a roof.',
           'Whoever it was made for has not come in to try it.', facing='south')
    k.finish(ground=KERB)


# the clear pane

def clear_pane(c):
    k = Giant(c.build('pane_clear_pane', (108, 84, 104), 'the clear pane: the place the next copy took its subject, which was the mirror image, so the glass here is clear and shows nothing and the figure that should have been in it is a hole. It has been washed since, twice, and the prints of wet shoes go away from it'))
    seed(k, 'pane')
    C, PZ, TOP = 54, 24, 70
    X0, X1 = 8, 100

    def who(x, y):
        """The one who is missing: feet a little apart, a hat, a coat, one hand up."""
        u, v = x - C, y - 1
        legs = min(max(abs(u - 4.4) - 2.9, v - 18, -v), max(abs(u + 4.4) - 2.9, v - 18, -v))
        coat = max(abs(u) - lerp([(9, 9.4), (18, 8.0), (28, 9.4), (34, 9.2), (37, 4)], v), 9 - v, v - 37)
        head = math.hypot(u, (v - 42.4) / 1.12) - 5.0
        hat = min(max(abs(u) - 8.4, abs(v - 46.6) - 0.9), max(abs(u) - 5.2, abs(v - 50) - 4.2))
        arm = min(rod((u, v, 0), (8.6, 33.5, 0), (15.6, 25, 0), 2.4), rod((u, v, 0), (15.6, 25, 0), (19, 36, 0), 2.2), max(abs(u - 19.2) - 2.6, abs(v - 39.4) - 3))
        other = rod((u, v, 0), (-9, 33, 0), (-12, 17, 0), 2.4)
        return min(legs, coat, head, hat, arm, other)
    # the pane in its frame, on two feet so that it does not have to lean on anything
    for x in range(X0, X1 + 1):
        for y in range(1, TOP + 1):
            edge = x < X0 + 2 or x > X1 - 2 or y > TOP - 2
            if edge:
                k.fill(x, y, PZ - 1, x, y, PZ + 2, 'smooth_quartz' if (x + y) % 16 else 'light_gray_concrete')
            elif y < 3 and who(x, y) > 0.5:
                k.fill(x, y, PZ - 1, x, y, PZ + 2, 'smooth_quartz')
            else:
                d = who(x, y)
                if d > 0:
                    # Two strokes of a wet cloth, down and up again, and the bright edge where it was cut.
                    wipe = abs((y - 8) - 30 - 24 * math.sin((x - 10) * 0.16)) < 3.2 and x > 66
                    shine = abs((x - 14) - (y - 6) * 0.62) < 3 or abs((x - 22) - (y - 6) * 0.62) < 1.2
                    k.set(x, y, PZ, 'light_blue_stained_glass' if d < 1.1 else 'white_stained_glass' if wipe or shine else 'glass').set(x, y, PZ + 1, 'light_blue_stained_glass' if d < 1.1 else 'air')
    for x in (X0 + 1, X1 - 1):
        k.fill(x - 3, 0, PZ - 14, x + 3, 2, PZ + 15, 'light_gray_concrete').fill(x - 2, 3, PZ - 8, x + 2, 5, PZ + 9, 'light_gray_concrete').fill(x - 1, 6, PZ - 4, x + 1, 9, PZ + 5, 'light_gray_concrete')
        for z in (PZ - 13, PZ + 14):
            k.ball(x, 2, z, 2.6, 'iron_block')

    # the ladder of whoever washes it
    LX = 22
    for s in (-4, 4):
        bar(k, (LX + s, 0.6, PZ + 9), (LX + s, TOP + 6, PZ + 4), 1.2, 'stripped_oak_wood[axis=y]')
    for i in range(1, 18):
        y = i * 4
        z = PZ + 9 - 5 * y / (TOP + 6)
        bar(k, (LX - 4, y, z), (LX + 4, y, z), 0.7, 'oak_planks')
    k.fill(LX, 1, PZ + 3, LX, TOP, PZ + 3, 'oak_planks').ladder(LX, PZ + 4, 1, TOP, 'south', None)
    for y in range(1, TOP + 1):
        k.set(LX, y, PZ + 4, 'ladder[facing=south]')
    for y in range(1, 4):
        k.air(LX, y, PZ + 5, LX, y, PZ + 8)
    # Along the top of it: the width of two shoes, a rag that was left and what the rag was put down on.
    k.fill(LX - 1, TOP, PZ + 2, LX + 1, TOP, PZ + 3, 'smooth_quartz').set(LX, TOP, PZ + 3, 'oak_planks').set(LX, TOP + 1, PZ + 4, 'air')
    k.fill(40, TOP + 1, PZ - 1, 45, TOP + 1, PZ + 2, 'yellow_carpet').fill(42, TOP - 6, PZ + 3, 47, TOP, PZ + 3, 'yellow_wool')
    k.fill(70, TOP + 1, PZ - 1, 70, TOP + 2, PZ, 'smooth_quartz').set(82, TOP + 1, PZ + 2, 'smooth_quartz').set(82, TOP + 1, PZ + 1, 'smooth_quartz')
    k.set(X1 - 1, TOP + 1, PZ - 1, 'barrel[facing=up]').set(X1 - 1, TOP + 2, PZ - 1, LAMP)

    # the squeegee
    a, b = (84, 1.6, PZ + 24), (90, 44, PZ + 4)
    bar(k, a, b, 1.7, lambda x, y, z: 'yellow_concrete' if y < 18 else 'iron_block')
    k.lump((74, 40, PZ + 1, 108, 50, PZ + 8), lambda x, y, z: max(abs(x - 90) - 13, abs(y - 45) - 1.6, abs(z - PZ - 4) - 1.3), 'iron_block').lump((74, 40, PZ, 108, 52, PZ + 8), lambda x, y, z: max(abs(x - 90) - 13.6, abs(y - 47.4) - 1.2, abs(z - PZ - 3) - 0.8), BLACK)

    # the bucket, with a false floor in it and somebody under that
    BX, BZ = 88, 74
    for p in cells((BX - 14, 0, BZ - 14, BX + 14, 24, BZ + 14), lambda x, y, z: math.hypot(x - BX, z - BZ) <= lerp([(0, 9.0), (20, 12.0), (21, 12.8), (22, 12.8)], y) and y <= 22):
        x, y, z = p
        r = math.hypot(x - BX, z - BZ)
        out = r > lerp([(0, 9.0), (20, 12.0), (21, 11.6), (22, 11.6)], y) - 1.4
        k.set(*p, ('light_blue_concrete' if y not in (6, 7, 17) else 'cyan_concrete') if out else 'birch_planks' if y in (0, 8) else 'light_blue_concrete' if y in (15,) else 'water' if 15 < y < 20 else 'air')
    for i in range(60):
        a = k.rng.uniform(0, TAU)
        r = 9.6 * math.sqrt(k.rng.random())
        k.soft(BX + r * math.cos(a), 20, BZ + r * math.sin(a), 'white_stained_glass' if i % 3 else WHITE)
    for i, (dx, dz, y, r) in enumerate(((-6, 3, 21, 2.4), (-3, 6, 20.6, 1.8), (4, 5, 21, 2.2), (6, -4, 20.6, 1.7), (-5, -5, 20.8, 2.0))):
        k.ball(BX + dx, y, BZ + dz, r, 'white_stained_glass', hollow=1)
    for q in smooth([(BX - 12.6, 21, BZ), (BX - 13.4, 14, BZ + 7), (BX - 8, 10, BZ + 13.6), (BX, 9, BZ + 15), (BX + 8, 10, BZ + 13.6), (BX + 13.4, 14, BZ + 7), (BX + 12.6, 21, BZ)], 12):
        k.lump((round(q[0]) - 2, round(q[1]) - 2, round(q[2]) - 2, round(q[0]) + 2, round(q[1]) + 2, round(q[2]) + 2), lambda x, y, z: math.dist((x, y, z), q) - 0.9, 'iron_block')
    k.air(BX - 12, 1, BZ - 1, BX - 7, 3, BZ + 1).fill(BX - 9, 0, BZ - 1, BX - 7, 0, BZ + 1, 'birch_planks')
    k.fill(BX + 5, 1, BZ - 1, BX + 5, 14, BZ - 1, 'birch_planks').ladder(BX + 5, BZ, 1, 8, 'south', None).air(BX + 5, 9, BZ, BX + 5, 10, BZ)
    k.fill(BX + 5, 9, BZ - 1, BX + 5, 14, BZ - 1, 'air')
    k.bed(BX - 3, 9, BZ - 5, 'north', 'light_blue').bed(BX - 1, 9, BZ - 5, 'north', 'white').set(BX - 5, 9, BZ - 5, 'barrel[facing=up]').set(BX - 5, 10, BZ - 5, LAMP).desk(BX, 9, BZ + 6, 'north', 3, 'birch').shelves(BX - 2, 1, BZ - 6, 'south', 5, 3).set(BX - 5, 1, BZ + 4, 'smoker[facing=east,lit=true]').set(BX - 5, 1, BZ + 5, 'barrel[facing=up]').crates(BX + 1, 1, BZ + 5, 5)
    k.lamps(6, (BX, BZ - 1), (BX - 3, BZ + 3)).lamps(13, (BX, BZ), (BX + 2, BZ + 4))
    for y in (3, 11):
        for a in (0.9, 2.2, 3.9, 5.4):
            for q in range(7, 13):
                x, z = round(BX + q * math.cos(a)), round(BZ + q * math.sin(a))
                if k.name(x, y, z) in ('light_blue_concrete', 'cyan_concrete'):
                    k.set(x, y, z, 'glass').set(x, y + 1, z, 'glass')

    # the sponge. It is full of holes and the holes go somewhere
    SX, SZ = 20, 74
    holes = [((SX - 13, 3, SZ - 4), (SX + 13, 3.4, SZ + 5), 2.5), ((SX - 3, 3, SZ - 11), (SX + 2, 3, SZ + 11), 2.3), ((SX + 5, 4, SZ + 2), (SX - 5, 11, SZ - 2), 2.4), ((SX - 6, 10.4, SZ - 3), (SX + 10, 10.6, SZ + 4), 2.3), ((SX - 6, 10.6, SZ + 5), (SX - 5, 17, SZ + 6), 2.2)]
    spots = [(k.rng.uniform(SX - 13, SX + 13), k.rng.uniform(2, 15), k.rng.uniform(SZ - 10, SZ + 10), k.rng.uniform(1.2, 2.3)) for _ in range(46)]
    skin = [q for q in spots if max(abs(q[0] - SX) / 13, abs(q[1] - 8) / 8, abs(q[2] - SZ) / 10) > 0.86]
    for p in cells((SX - 14, 0, SZ - 11, SX + 14, 16, SZ + 11), lambda x, y, z: brick((x - SX, y - 7.4, z - SZ), 13.6, 7.9, 10.6, 3) <= 0.7 * grain(x * 2, y * 2, z * 2)):
        deep = min(rod(p, a, b, r) for a, b, r in holes)
        near = min(math.dist(p, q[:3]) - q[3] for q in skin)
        k.set(*p, 'air' if min(deep, near) <= 0 and p[1] > 0 else 'cyan_wool' if p[1] < 3 else 'yellow_wool' if grain(*p) > -0.5 else 'yellow_concrete')
    for p in cells((SX - 14, 1, SZ - 11, SX + 14, 16, SZ + 11), lambda x, y, z: any(rod((x, y, z), a, b, r) <= 0 for a, b, r in holes)):
        k.set(*p, 'air')
    k.set(SX + 4, 9, SZ + 2, 'barrel[facing=up]').set(SX + 4, 10, SZ + 2, LAMP)

    # the prints. Whoever it was went south and did not come back this way
    def shoe(px, pz, turn, side):
        ca, sa = math.cos(turn), math.sin(turn)
        for x in range(int(px - 12), int(px + 13)):
            for z in range(int(pz - 12), int(pz + 13)):
                u, v = (x - px) * ca + (z - pz) * sa, -(x - px) * sa + (z - pz) * ca
                sole = max(abs(v - side * 0.5) - lerp([(-3, 1.8), (1, 2.5), (5, 3.3), (8, 2.4), (9.6, 0.6)], u), -3 - u, u - 9.6)
                heel = max(abs(v) - 2.3, abs(u + 7) - 2.6)
                if min(sole, heel) <= 0 and k.name(x, 0, z):
                    k.set(x, 0, z, SILVER if (round(u) % 3) else 'light_blue_concrete')
    street(k, lambda x, z: max(abs(x - 53.5) / 54.5, abs(z - 51.5) / 52.5), lambda x, z: z < PZ - 1)
    for i, (x, z) in enumerate(((58, 34), (49, 46), (59, 60), (50, 75), (60, 89))):
        shoe(x, z, math.pi / 2 + (0.08 if i % 2 else -0.08), 1 if i % 2 else -1)
    for x, z in ((36, 40), (72, 40), (36, 84), (72, 90), (30, 10), (78, 10)):
        k.lamp(x, 1, z, 5, 'dark_oak_fence', foot='polished_andesite')
    k.zone('thin', C - 9, 1, 48, C + 9, 7, 66)
    k.loot(X1 - 1, TOP + 1, PZ + 1, 'west', kind='barrel').loot(BX - 5, 9, BZ + 3, 'east', kind='barrel')
    k.note(C - 12, 1, PZ + 6, 'Return Slip', 'Item: one reflection, image only. Status: collected from the pane by a later hand. Left in its place: this.',
           'The pane is clean. It has not shown anything since. If you stand in front of the hole you will find it is the right size for somebody else.', facing='south')
    k.note(BX - 4, 1, BZ - 4, 'Round, Fridays', 'One pane, inside and out, and the edges where it was cut. I do those by hand.',
           'I left my best cloth on the top of it and I am not going up there again. The chest is up there too. It was heavier.', facing='south')
    k.finish(ground=KERB)


# the camp in the bag

def post(c):
    k = Giant(c.build('pane_post', (68, 40, 48), 'the camp the surveyors left in a paper bag with handles that lies on its side: a cot, a barrel for the samples and a bench for the glass. The tissue paper is still in it, the bill has blown out in front of it and at a torn corner one can climb out on top'))
    seed(k, 'bag')
    KRAFT, FOLD, RIM = {'brown_mushroom_block': 9, 'packed_mud': 1}, 'stripped_spruce_wood', 'packed_mud'
    X0, X1, Z0, Z1, H = 7, 42, 10, 34, 27
    MID = (Z0 + Z1) / 2

    def bag(x, y, z):
        """A box of paper on its side without its mouth. Its upper side is the narrow one with the fold in it and has come down a little along that, and somebody has held it by the middle."""
        t = min(1, max(0, (x - X0) / (X1 - X0)))
        sag = (1.0 + 2.6 * math.sin(math.pi * min(1, t * 1.15) * 0.62)) * max(0, 1 - abs(z - MID) / 12) if x > X0 + 1 else 0
        belly = 1.3 * math.sin(math.pi * t) * math.sin(math.pi * min(1, max(0, y / H))) - 1.5 * max(0, 1 - abs(x - 35 + (y - 8) * 0.5) / 2.2) * (y > 3)
        return max(X0 - x, Z0 - belly - z, z - Z1 - belly, y - H + sag)

    def mouth(y, z):
        return X1 + (y // 2 if min(z - Z0, Z1 - z) < 1.6 else z // 2) % 2
    for p in cells((X0 - 1, 0, Z0 - 3, X1 + 3, H + 1, Z1 + 3), lambda x, y, z: bag(x, y, z) <= 0 and x <= mouth(y, z)):
        x, y, z = p
        if y == 0:
            k.set(*p, 'birch_planks')
        elif x < X0 + 1.5 or any(bag(x, y + b, z + c) > 0 for b, c in ((1, 0), (0, 1), (0, -1), (1, 1), (1, -1))):
            k.set(*p, RIM if X1 - 5 < x else KRAFT)
        else:
            k.set(*p, 'air')
    # The foot of it with its flaps, and the fold down the narrow side.
    for y in range(1, H + 1):
        for z in range(Z0, Z1 + 1):
            u, v = abs(z - MID), abs(y - H / 2)
            if not k.empty(X0, y, z) and (abs(u - v * 0.9) < 0.8 or v < 0.6 and u > 1):
                k.set(X0, y, z, FOLD)
    for x in range(X0 + 1, X1 - 4):
        for y in range(H + 1, 10, -1):
            if not k.empty(x, y, round(MID)):
                k.set(x, y, round(MID), FOLD)
                break
    # The mark of the shop on both broad sides: a hat and nothing else.
    for out in (-1, 1):
        for x in range(X0 + 5, X1 - 6):
            for y in range(4, 24):
                u, v = abs(x - 23), y - 8
                hat = u < 10.6 - (0.9 if v < 0 else 0) and -1 <= v < 1.2 or u < 6.2 + max(0, v - 9) * 0.2 and 0 < v < 13.2
                if hat:
                    for q in range(round(MID) + out * 16, round(MID), -out):
                        if not k.empty(x, y, q):
                            k.set(x, y, q, 'red_wool' if 1.2 < v < 4.2 else 'black_wool')
                            break
    # Handles of twisted paper, one on each broad side of the mouth.
    for z, out, up in ((Z0, -1, 2), (Z1, 1, -3)):
        run = smooth([(X1 - 4, 20, z + out), (X1 + 2, 20 + up, z + out * 2), (X1 + 10, 18 + up, z + out * 3), (X1 + 13, 14 + up, z + out * 3), (X1 + 10, 10 + up, z + out * 3), (X1 + 2, 8 + up, z + out * 2), (X1 - 4, 8, z + out)], 14)
        for i, q in enumerate(run):
            k.lump((round(q[0]) - 2, round(q[1]) - 2, round(q[2]) - 2, round(q[0]) + 2, round(q[1]) + 2, round(q[2]) + 2), lambda x, y, z: math.dist((x, y, z), q) - 0.95, lambda x, y, z: 'white_wool' if (x + y + z) % 4 else 'light_gray_wool')
        for y in (8, 20):
            k.fill(X1 - 7, y - 1, z + out, X1 - 3, y + 1, z + out, 'white_wool')

    # Tissue paper. It was round something once, it makes a good bed and at the back it goes all the way up.
    def tissue(x, z):
        far = x - X0
        wave = 1.5 * abs(math.sin(x * 0.7 + 1.4 * math.sin(z * 0.6)))
        side = min(z - Z0, Z1 - z)
        heap = max(0, 17 - max(0, far - 2) * 1.2 - max(0, z - Z0 - 5) * 1.0)
        return max(heap, 1.2 + wave * 1.3 if far < 6 else 0, 1.0 + wave if side < 4 and far < 34 or side < 7 and far > 33 else 0)
    for x in range(X0 + 1, X1 + 8):
        for z in range(Z0 + 1, Z1):
            for y in range(1, round(tissue(x, z)) + 1):
                if k.empty(x, y, z) and x < X1 + 8 - abs(z - MID) % 3:
                    k.set(x, y, z, 'pink_wool' if (x + z // 2 + y) % 5 else 'white_wool')
    # The torn corner over the heap and a way up to it through the paper.
    k.air(X0 + 1, 18, Z0 + 1, X0 + 5, H + 1, Z0 + 5)
    k.fill(X0 + 1, 17, Z0 + 1, X0 + 5, 17, Z0 + 5, 'pink_wool')
    k.ladder(X0 + 1, Z0 + 3, 18, H, 'east', 'brown_mushroom_block')
    for x in range(X0 + 1, X0 + 13):
        for z in range(Z0, Z0 + 8):
            k.air(x, H + 1, z, x, H + 5, z)
    k.fill(X0 + 6, H, Z0 + 1, X0 + 12, H, Z0 + 7, 'brown_mushroom_block').fill(X0 + 2, H, Z0 + 1, X0 + 5, H, Z0 + 2, 'brown_mushroom_block')
    k.chair(X0 + 9, H + 1, Z0 + 4, 'east', 'birch_stairs').set(X0 + 9, H + 1, Z0 + 2, 'barrel[facing=up]').set(X0 + 9, H + 2, Z0 + 2, LAMP)

    # the camp
    k.air(X0 + 3, 3, 21, X0 + 9, 8, 31).fill(X0 + 3, 1, 21, X0 + 9, 2, 31, 'pink_wool').fill(X0 + 10, 1, 21, X0 + 10, 1, 31, 'white_wool')
    k.bed(X0 + 5, 3, 23, 'west', 'pink').bed(X0 + 5, 3, 29, 'west', 'light_gray').set(X0 + 4, 3, 26, 'barrel[facing=up]').set(X0 + 4, 4, 26, LAMP)
    k.air(X0 + 15, 1, Z0 + 1, X0 + 30, 6, Z0 + 3).air(X0 + 13, 1, Z1 - 3, X0 + 30, 6, Z1 - 1)
    z = Z0 + 1
    k.set(X0 + 18, 1, z, 'barrel[facing=south]').set(X0 + 19, 1, z, 'barrel[facing=up]').set(X0 + 18, 2, z, 'barrel[facing=south]').set(X0 + 20, 1, z, 'barrel[facing=south]').set(X0 + 22, 1, z, 'glass').set(X0 + 22, 2, z, 'glass').set(X0 + 23, 1, z, 'light_blue_stained_glass').set(X0 + 25, 1, z, 'barrel[facing=up]').set(X0 + 25, 2, z, LAMP)
    z = Z1 - 1
    k.set(X0 + 15, 1, z, 'smithing_table').set(X0 + 16, 1, z, 'crafting_table').set(X0 + 18, 1, z, 'stonecutter[facing=north]').set(X0 + 20, 1, z, 'cartography_table').set(X0 + 22, 1, z, 'barrel[facing=up]').set(X0 + 22, 2, z, LAMP)
    k.table(X0 + 18, 1, 21, 3, 2, 'birch', ('', 'cake', 'candle[candles=2,lit=true]')).chair(X0 + 17, 1, 21, 'east', 'birch_stairs').chair(X0 + 21, 1, 22, 'west', 'birch_stairs')
    k.lamps(14, (X0 + 12, 22), (X0 + 20, 22), (X0 + 28, 22))
    # The bill, which is longer than the bag, and what is on it.
    for i in range(40):
        x = X1 - 3 + i * 0.72
        y = 0 if i < 26 else round(0.4 + 3.2 * math.sin((i - 26) / 13 * math.pi * 0.5) ** 2)
        for z in range(18, 27):
            ink = z not in (18, 26) and i % 4 == 2 and not (z in (22, 23) or (z * 5 + i) % 7 == 0)
            k.set(x, y, z, 'gray_concrete' if ink else WHITE)
            if y > 0:
                k.fill(round(x), 0, z, round(x), y - 1, z, WHITE)
    k.set(50, 1, 33, 'campfire[lit=true]').bench(48, 1, 37, 'north', 3, 'birch_stairs')
    street(k, lambda x, z: max(abs(x - 33.5) / 34.5, abs(z - 22) / 25))
    for x, z in ((46, 5), (4, 40), (62, 38), (28, 43)):
        k.lamp(x, 1, z, 4, 'dark_oak_fence', foot='polished_andesite')
    k.zone('post', X0 + 10, 1, Z0 + 1, X1 - 3, 9, Z1 - 1).zone('bed', X0 + 4, 3, 23, X0 + 6, 3, 23).zone('store', X0 + 18, 1, Z0 + 1, X0 + 21, 2, Z0 + 1).zone('bench', X0 + 15, 1, Z1 - 1, X0 + 18, 1, Z1 - 1)
    k.loot(X0 + 11, H + 1, Z0 + 2, 'south', kind='barrel')
    k.note(X0 + 25, 1, 20, 'Post 5-A', 'Bed. Store. Bench. As issued. Please return the bench to the window when the window is finished with.',
           'Nobody has asked for the window back.', facing='east')
    k.finish(ground=KERB)


# the three mirrors

PALE = {'gold_block': 'smooth_sandstone', 'raw_gold_block': 'sandstone', 'bamboo_mosaic': 'smooth_sandstone', 'bamboo_mosaic_stairs': 'smooth_sandstone_stairs', 'dark_oak_planks': 'light_gray_wool', 'dark_oak_log': 'stripped_pale_oak_log',
        'red_wool': 'cherry_planks', 'window_velvet': 'pale_oak_planks', 'pink_terracotta': 'white_terracotta', 'gray_wool': 'light_gray_wool', 'smooth_sandstone': 'smooth_quartz', 'white_terracotta': 'calcite', 'brown_terracotta': 'terracotta', 'black_concrete': 'gray_concrete', 'yellow_concrete': 'smooth_sandstone', 'red_concrete': 'pink_terracotta',
        'kerb_slab': 'cc:silvering', 'smooth_stone': 'cc:plate_glass', 'silvering': 'cc:plate_glass', 'plate_glass': 'cc:plate_glass', 'clay': 'light_gray_wool', 'light_gray_wool': 'white_wool', 'black_wool': 'gray_wool', 'yellow_wool': 'birch_planks'}
OVER = {'north': 'south', 'south': 'north'}


def behind(k, z0, z1, axis, keep=('light', 'barrel', 'chest')):
    """What stands between two depths once more on the other side of the glass, turned about and a shade paler."""
    for (x, y, z), role in sorted(k.b.grid.items()):
        if not z0 <= z <= z1:
            continue
        said = k.says(x, y, z)
        name, _, states = said.partition('[')
        for a in ('facing=north', 'facing=south'):
            if a in states:
                states = states.replace(a, 'facing=' + OVER[a[7:]])
                break
        if name in PALE:
            name = PALE[name]
        elif k.b.palette.get(role, '').startswith('civilcraft:'):
            name = 'cc:' + name
        k.set(x, y, 2 * axis - z, 'air' if role == 'air' else name + ('[' + states if states else ''))


def passage(c):
    k = Giant(c.build('pane_passage', (109, 76, 108), 'the end of the arcade, where the tailor had his three mirrors round the block one stands on. Everyone who passed is still in the outer ones. The middle one is only glass and what one sees in it is really there, one shade paler and with somebody in it who is not on this side'))
    seed(k, 'mirror')
    C, CZ, MZ, W = 54, 76, 45, 21
    CLOTH = {'smooth_sandstone': 6, 'white_terracotta': 1}

    # the block one stands on, two steps high, with the carpet on it
    for x in range(109):
        for z in range(MZ, 108):
            dx, dz = x - C, z - CZ
            d, a = math.hypot(dx, dz), math.atan2(dz, dx)
            sill = z < MZ + 4 and abs(dx) <= W
            if d <= 31.6 or sill:
                y = 2 if d <= 29.5 or sill else 1
                k.fill(x, 0, z, x, y, z, 'dark_oak_planks')
                petal = math.cos(a * 8) * 2.4
                if y == 2 and d < 28.5:
                    k.set(x, y, z, GILT if d > 27.4 or abs(d - 12 - petal) < 0.7 else 'red_wool' if d > 24.5 else VELVET if d > 12 + petal else 'pink_terracotta' if d > 5 else 'red_wool' if d > 3.6 else GILT)

    # the middle one: a frame with steps up both sides of its head
    def head(dx):
        return 50 + max(0, min(14, W + 6 - abs(dx)))

    def pane(dx):
        return 47 + 11 * math.sqrt(max(0, 1 - (dx / (W + 0.4)) ** 2))

    def hole(x, y):
        """Where somebody went through: a star with short arms, low down and a little to one side."""
        u, v = x - C - 1, y - 6.5
        return math.hypot(u, v * 0.95) - 5.3 - 1.4 * math.cos(math.atan2(v, u) * 7 + 1)
    for x in range(C - W - 6, C + W + 7):
        dx = x - C
        for y in range(1, head(dx) + 1):
            if abs(dx) <= W and y <= pane(dx):
                if y > 2 and hole(x, y) > 0:
                    a, far = math.atan2(y - 6.5, x - C - 1), math.hypot(x - C - 1, y - 6.5)
                    ray = min(abs((a - b + math.pi) % TAU - math.pi) * far for b in (0.35, 0.95, 1.7, 2.3, 2.85))
                    k.set(x, y, MZ, 'white_stained_glass' if ray < 0.7 and far < 17 or (dx + y * 0.62 + 40) % 27 < 2.4 else 'glass')
                continue
            rim = min(abs(dx) - W if y < 47 else 9, 9 if y < 47 else y - pane(dx) if abs(dx) <= W else 9)
            outer = min(W + 6 - abs(dx), head(dx) - y)
            deep = 1 if rim < 1.6 else 2 if outer < 1.5 or rim < 3 else 1
            for z in range(MZ - deep, MZ + deep + 1):
                k.set(x, y, z, GILT if outer in (2, 3) and (x + y) % 3 else GOLD)
    for y in range(6, 50, 6):
        for s in (-1, 1):
            k.ball(C + s * (W + 3), y, MZ + 2, 1.6, GILT)
            if y < 45:
                k.ball(C + s * (W + 6), y + 3, MZ + 1, 1.5, GOLD)
    for i in range(-4, 5):
        dx = i * 5
        k.ball(C + dx, (pane(dx) + head(dx)) / 2 + 0.5, MZ + 2, 1.7, GILT)
    k.solid((C - 9, 58, MZ, C + 9, 74, MZ + 4), lambda x, y, z: max(math.hypot((x - C) / 1.25, y - 65) - 5.8 - 0.8 * math.cos(math.atan2(y - 65, x - C) * 9), abs(z - MZ - 2) - 1.6), [GOLD], GILT)
    k.solid((C - 5, 60, MZ + 3, C + 5, 70, MZ + 5), lambda x, y, z: max(math.hypot((x - C) / 1.1, y - 65) - 3.3, abs(z - MZ - 4) - 0.8), [SILVER], SILVER)

    # the two outer ones, turned in. Everyone who went by is in them
    UX, UZ = 2 / math.sqrt(5), 1 / math.sqrt(5)
    PEOPLE = {-1: ((8.6, 3, 38, 'bowler', 0), (20.4, 3, 21, 'cap', 0), (20, 17, 25, 'bun', 1)),
              1: ((19, 3, 40, 'tall', 0), (7.6, 3, 33, 'cloth', 0))}

    def crowd(side, t, y):
        """The people in a mirror as they went by, those in front before those behind."""
        for at, foot, tall, hat, row in PEOPLE[side]:
            f = tall / 37
            u, v = (t - at) / f, (y - foot) / f
            if not 0 <= v <= 42:
                continue
            legs = v < 12 and min(abs(u - 2.9), abs(u + 2.9)) < 1.6
            coat = 10 <= v < 31 and abs(u) < lerp([(10, 5.0), (20, 3.7), (27, 4.8), (31, 1.8)], v)
            face = math.hypot(u, v - 33.4) < 2.8
            top = {'bowler': abs(u) < 4.6 and abs(v - 35.6) < 0.8 or math.hypot(u, v - 36) < 3.2 and v > 35.5, 'tall': abs(u) < 4.4 and abs(v - 35.6) < 0.8 or abs(u) < 2.9 and 35.5 < v < 41.5,
                   'bun': math.hypot(u, v - 37.2) < 1.9, 'cap': abs(u - 1.4) < 4.0 and abs(v - 35.4) < 0.9, 'cloth': math.hypot(u, (v - 33) * 0.85) < 3.7}[hat]
            if legs or coat or face or top:
                return 'clay' if row or face and not top and hat != 'cloth' else 'gray_concrete' if top and hat != 'cloth' and hat != 'bun' else 'light_gray_concrete'
        return None
    for s in (-1, 1):
        hx, hz, nx, nz = C + s * (W + 7), 49.5, -s * UZ, UX
        for x in range(109):
            for z in range(MZ + 1, 70):
                t, q = (x - hx) * s * UX + (z - hz) * UZ, (x - hx) * nx + (z - hz) * nz
                if not (-0.3 <= t <= 28.3 and -2.1 <= q <= 2.1):
                    continue
                top = 42 + 8 * math.sqrt(max(0, 1 - ((t - 14) / 14.6) ** 2))
                for y in range(1, round(top) + 1):
                    border = t < 2.4 or t > 25.6 or y > top - 2.6 or y < 3
                    if border:
                        k.set(x, y, z, GOLD if (round(t) + y) % 5 else GILT)
                    elif -1.2 < q < 1.4:
                        shine = (t + y * 0.6 + 6 * s) % 21 < 2.2
                        k.set(x, y, z, 'dark_oak_planks' if q < 0.2 else crowd(s, t, y) or (PLATE if shine else SILVER))
        for t in (0.6, 14, 27.4):
            k.ball(hx + s * UX * t, 42 + 8 * math.sqrt(max(0, 1 - ((t - 14) / 14.6) ** 2)) + 1, hz + UZ * t, 2.0, GILT)
        back = (hx + s * UX * 15 - nx * 1.6, hz + UZ * 15 - nz * 1.6)
        bar(k, (back[0] - nx * 7, 0.6, max(MZ + 1, back[1] - nz * 7)), (back[0], 38, back[1]), 1.1, 'dark_oak_planks', soft=True)

    # the tailor's figure on its foot, with two rooms in it and a ladder up the post
    LX, DZ, FLAT = 14, 82, 0.72
    SHAPE = [(15, 6.0), (18, 8.0), (22, 8.7), (27, 7.2), (31, 5.6), (35, 7.0), (39, 8.7), (42, 8.4), (44, 6.0), (46, 3.4), (49, 2.9)]

    def body(x, y, z, more=0.0):
        return spun((x - LX, y, (z - DZ) / FLAT), SHAPE) - more

    def linen(x, y, z):
        a = math.degrees(math.atan2((z - DZ) / FLAT, x - LX)) % 90
        return 'brown_terracotta' if abs(a - 45) < 4 or y == 31 else 'white_terracotta' if grain(x, y, z, 2) > 0.62 else 'smooth_sandstone'
    torso = k.solid((LX - 10, 15, DZ - 8, LX + 10, 49, DZ + 8), body, [linen], 'air')
    for p in torso:
        if p[1] in (17, 33) and k.empty(*p):
            k.set(*p, 'birch_planks')
    for a in range(3):
        b = TAU * a / 3 + 0.5
        pipe(k, smooth([(LX, 7, DZ), (LX + 4 * math.cos(b), 5, DZ + 4 * math.sin(b)), (LX + 7 * math.cos(b), 1, DZ + 7 * math.sin(b))], 8), 0.9, 'dark_oak_planks')
    k.fill(LX - 1, 1, DZ - 1, LX + 1, 14, DZ + 1, 'dark_oak_log[axis=y]').fill(LX, 15, DZ, LX, 49, DZ, 'dark_oak_log[axis=y]').fill(LX, 15, DZ + 1, LX, 17, DZ + 1, 'dark_oak_log[axis=y]')
    # Half a jacket with the chalk still on it. The other half was never cut.
    for (x, y, z) in cells((0, 19, DZ - 9, LX, 44, DZ + 9), lambda x, y, z: body(x, y, z, 1.25) <= 0 < body(x, y, z)):
        chalk = x == LX or abs(math.degrees(math.atan2((z - DZ) / FLAT, x - LX)) % 90 - 45) < 5 or y == 20
        k.set(x, y, z, 'white_wool' if chalk and (y + (z if y == 20 else 0)) % 3 else 'gray_wool')
    pipe(k, smooth([(LX - 8, 40, DZ), (LX - 10, 36, DZ), (LX - 11, 29, DZ + 1), (LX - 11, 23, DZ + 2)], 8), 2.2, 'gray_wool')
    k.disc(LX - 11, 21, DZ + 2, 2.3, 'white_wool')
    k.disc(LX, 50, DZ, 3.4, 'dark_oak_planks').ball(LX, 53, DZ, 2.1, 'dark_oak_planks').set(LX, 51, DZ, 'dark_oak_planks')
    k.ladder(LX, DZ + 2, 1, 17, 'south', 'dark_oak_log[axis=y]').air(LX, 18, DZ + 2, LX, 19, DZ + 2)
    k.ladder(LX, DZ - 1, 18, 33, 'north', 'dark_oak_log[axis=y]').air(LX, 34, DZ - 1, LX, 35, DZ - 1)
    k.bed(LX - 4, 18, DZ - 1, 'north', 'gray').set(LX + 5, 18, DZ - 1, 'loom[facing=west]').set(LX + 5, 18, DZ + 1, 'barrel[facing=up]').set(LX + 5, 19, DZ + 1, LAMP).set(LX - 5, 18, DZ + 2, 'crafting_table')
    k.set(LX + 5, 34, DZ, 'white_wool').set(LX + 5, 34, DZ + 1, 'red_wool').set(LX - 5, 34, DZ + 1, 'gray_wool').set(LX - 5, 35, DZ + 1, 'light_gray_wool').set(LX - 5, 34, DZ, 'loom[facing=east]').set(LX + 4, 34, DZ + 3, LAMP)

    # his tape. It is still wound up at one end and from there it runs over the block to the glass
    TX, TZ = 97, 79
    wound = [(TX - r * math.cos(b), TZ - r * math.sin(b)) for i in range(int(2.1 * 64) + 1) for b in [TAU * i / 64] for r in [10.2 - 3.7 * i / 64]]
    loose = smooth([(x, 0, z) for x, z in ((TX - 10.2, TZ), (TX - 10.4, TZ + 5), (TX - 12, TZ + 11), (TX - 18, TZ + 14), (TX - 27, TZ + 10), (TX - 36, TZ), (TX - 41, TZ - 14), (TX - 42, TZ - 27), (TX - 42, MZ + 0.4))], 40)
    run = [(x, z) for x, z in reversed(wound)] + [(q[0], q[2]) for q in loose[1:]]
    far, turn = 0.0, 0.0
    long_ = sum(math.dist(run[i], run[i - 1]) for i in range(1, len(wound)))
    for i in range(1, len(run)):
        (x0, z0), (x1, z1) = run[i - 1], run[i]
        step = math.dist(run[i], run[i - 1])
        if step < 1e-6:
            continue
        far += step
        lean = min(1.0, max(0.0, (far - long_ - 3) / 12)) * math.pi / 2
        nx, nz = (z1 - z0) / step, -(x1 - x0) / step
        n = round(far)
        lit, wide = pixels(str(n // 10 + 1))
        for j in range(15):
            w = j / 2
            u, v = n % 10 - 3, 5 - round(w)
            what = 'black_concrete' if round(w) == 7 and n % 2 or round(w) == 6 and n % 10 == 0 else 'red_concrete' if (u, v) in lit else 'yellow_concrete'
            x, z = round(x1 + nx * (w - 3.5) * math.sin(lean)), round(z1 + nz * (w - 3.5) * math.sin(lean))
            if lean > 1.5:
                y = max((y for y in range(3) if not k.empty(x, y, z)), default=0)
                k.set(x, y, z, what)
            else:
                y = 1 + w * math.cos(lean) * 6 / 7
                k.set(x, y, z, what)
                if y < 1.6:
                    k.set(x, 0, z, 'yellow_concrete')

    # and all of that once more, behind the glass
    street(k, lambda x, z: max(abs(x - C) / 55.5, abs(z - 54) / 55.5))
    behind(k, MZ + 1, 2 * MZ, MZ)

    # whoever is in it and not on this side
    ox, oz = C, 2 * MZ - CZ
    COAT = {'cyan_terracotta': 5, 'gray_wool': 2}
    for s in (-1, 1):
        k.solid((ox + s * 9 - 4, 3, oz - 5, ox + s * 9 + 4, 7, oz + 10), lambda x, y, z: math.hypot((x - ox - s * 9) / 3.8, (y - 3) / 3.2, (z - oz - 2.4) / 6.6) - 1, ['black_concrete'], 'black_concrete')
        k.lump((ox + s * 8 - 6, 4, oz - 5, ox + s * 8 + 6, 14, oz + 5), lambda x, y, z: rod((x, y, z), (ox + s * 9, 3, oz), (ox + s * 6.5, 15, oz), 3.5), 'gray_wool')
    wide = [(11, 13.0), (18, 11.4), (26, 9.6), (32, 11.2), (36, 10.8), (39, 6.0)]
    deep = [(11, 9.0), (18, 7.8), (26, 6.8), (36, 6.6), (39, 4.6)]

    def coat(x, y, z):
        a, b = lerp(wide, y), lerp(deep, y)
        return max(11 - y, y - 39, (math.hypot((x - ox) / a, (z - oz) / b) - 1) * min(a, b))

    def cloth(x, y, z):
        u = x - ox
        if z > oz + 3 and y > 25 and abs(u) < 6 and abs(abs(u) - (y - 24) * 0.42) < 1.1:
            return 'light_gray_wool'
        if z > oz + 3 and u == 0 and y < 26:
            return 'black_concrete'
        return COAT if y > 12 else 'gray_wool'
    inner = k.solid((ox - 14, 11, oz - 10, ox + 14, 39, oz + 10), coat, [cloth], 'air')
    for s in (-1, 1):
        k.lump((ox + s * 14 - 6, 14, oz - 4, ox + s * 14 + 6, 38, oz + 6), lambda x, y, z: rod((x, y, z), (ox + s * 10.5, 34.5, oz), (ox + s * 14.5, 18, oz + 2), 2.9, 2.4), lambda x, y, z: None if not k.empty(x, y, z) or (x, y, z) in inner else 'light_gray_wool' if y < 18.5 else 'cyan_terracotta' if grain(x, y, z) > 0.25 else 'gray_wool')
        k.ball(ox + s * 14.7, 15, oz + 2.4, 2.4, SILVER)
    k.solid((ox - 7, 36, oz - 7, ox + 7, 41, oz + 7), lambda x, y, z: max(math.hypot(x - ox, z - oz) - 5.8 + 0.5 * abs(y - 38.5), abs(y - 38.5) - 2.2), ['white_wool', 'white_wool'], 'air')
    k.lump((ox + 2, 26, oz + 4, ox + 6, 38, oz + 10), lambda x, y, z: max(abs(x - ox - 4) - 1.2, abs(z - oz - 7.2) - 0.8, 26 - y), lambda x, y, z: 'white_wool' if y > 27 or x % 2 else None)
    face = k.solid((ox - 7, 39, oz - 7, ox + 7, 53, oz + 7), lambda x, y, z: (math.hypot((x - ox) / 6.2, (y - 46) / 7.0, (z - oz) / 6.2) - 1) * 6.2, [SILVER], 'air')
    k.disc(ox, 50, oz, 9.8, 'black_wool')
    for x in range(ox - 11, ox + 12):
        for z in range(oz - 11, oz + 12):
            if 8.9 < math.hypot(x - ox, z - oz) <= 10.4 and abs(x - ox) > 4:
                k.set(x, 51, z, 'black_wool')
    hat = k.solid((ox - 7, 50, oz - 7, ox + 7, 60, oz + 7), lambda x, y, z: max(50 - y, y - 59 + (1.6 if abs(x - ox) < 2.2 else 0), math.hypot(x - ox, z - oz) - 6.6 + 0.12 * (y - 50)), [lambda x, y, z: 'red_wool' if y in (52, 53) else 'black_wool'], 'air')
    k.fill(ox + 15, 3, oz + 5, ox + 15, 3, oz + 5, 'black_concrete')
    bar(k, (ox + 15, 3, oz + 5), (ox + 15, 16, oz + 3), 1.15, 'black_wool')

    # The way up is on the inside of his left leg.
    for p in inner:
        if p[1] in (12, 20, 28) and k.empty(*p):
            k.set(*p, 'spruce_planks')
    for p in face:
        if p[1] == 42 and k.empty(*p):
            k.set(*p, 'spruce_planks')
        elif p[1] in (39, 40, 41) and k.empty(*p):
            k.set(*p, 'spruce_planks')
    for p in hat:
        if p[1] in (50, 51):
            if math.hypot(p[0] - ox, p[2] - oz) < 5.6:
                k.set(*p, 'red_wool' if p[1] == 51 else 'spruce_planks')
    k.fill(ox - 8, 3, oz - 1, ox - 8, 12, oz - 1, 'gray_wool').ladder(ox - 8, oz, 3, 12, 'south', 'gray_wool').air(ox - 8, 13, oz, ox - 8, 15, oz)
    k.air(ox - 7, 3, oz, ox - 4, 4, oz)
    k.spiral(ox, oz, 13, 28, 'dark_oak_slab', 'dark_oak_log[axis=y]', 2, 0.0)
    k.fill(ox, 29, oz - 4, ox, 50, oz - 4, 'dark_oak_log[axis=y]').ladder(ox, oz - 3, 29, 51, 'south', 'dark_oak_log[axis=y]').air(ox, 52, oz - 3, ox, 53, oz - 3)
    k.air(ox - 1, 43, oz - 2, ox + 1, 45, oz - 2)
    # Somebody sat up here and counted. These are the eyes.
    for u in (-3, 2):
        for x in (ox + u, ox + u + 1):
            for y in (44, 45):
                for z in range(oz + 8, oz, -1):
                    if not k.empty(x, y, z):
                        k.set(x, y, z, 'gray_stained_glass')
                        break
    for y in (16, 23, 32):
        for x in (ox - 1, ox, ox + 1):
            for h in (y, y + 1):
                for z in range(oz + 11, oz, -1):
                    if not k.empty(x, h, z):
                        k.set(x, h, z, 'white_stained_glass' if x == ox else 'light_gray_concrete')
                        break
    k.chair(ox - 2, 43, oz + 2, 'south', 'spruce_stairs').chair(ox + 2, 43, oz + 2, 'south', 'spruce_stairs').set(ox + 4, 43, oz, 'barrel[facing=up]').set(ox + 4, 44, oz, LAMP)
    k.set(ox + 9, 13, oz + 2, 'barrel[facing=west]').set(ox + 9, 13, oz + 1, 'cauldron').set(ox + 9, 14, oz + 1, 'iron_bars').set(ox + 9, 14, oz + 2, LAMP).bench(ox + 8, 13, oz - 3, 'west', 3, 'dark_oak_stairs')
    for x, z, w in ((-9, -4, 'gray_wool'), (-7, -5, 'brown_wool'), (5, -5, 'red_wool'), (7, -5, 'black_wool')):
        k.fill(ox + x, 14, oz + z, ox + x, 16, oz + z, w)
    k.bed(ox - 7, 21, oz + 2, 'north', 'light_gray').set(ox - 8, 21, oz - 1, 'barrel[facing=up]').set(ox - 8, 22, oz - 1, LAMP).set(ox + 7, 21, oz + 2, 'cartography_table').set(ox + 7, 21, oz, 'bookshelf').set(ox + 7, 22, oz, 'bookshelf').set(ox + 7, 21, oz - 2, 'barrel[facing=west]')
    # Four of us and then one more.
    for x in range(-4, 5):
        for y in range(30, 35):
            k.set(ox + x, y, oz - 5, 'red_concrete' if y == 32 + round(x * 0.5) else WHITE if x % 2 and 30 < y < 34 else 'black_concrete')
    k.loot(ox, 52, oz + 4, 'north')
    k.set(ox - 3, 52, oz + 3, LAMP).set(ox + 3, 52, oz + 3, LAMP)
    k.note(ox, 43, oz + 3, 'The seat behind the eyes', 'From here one can see everyone who stands on the block. They look at their coat and they look at their shoes. They never look up.',
           'I waved to one of them. He waved back at once. I do not think he knew why.', facing='north')

    # up between the frames to the head of the middle one, and between its two medallions
    k.ladder(C - W - 7, MZ, 1, 50, 'west', GOLD)
    for i in range(14):
        for z in (MZ - 1, MZ, MZ + 1):
            for s, way in ((-1, 'east'), (1, 'west')):
                x = C + s * (W + 5 - i)
                k.set(x, 51 + i, z, 'bamboo_mosaic_stairs[facing=%s]' % way).air(x, 52 + i, z, x, 55 + i, z)
    k.loot(C, 65, MZ, 'west')

    # a reel of blue thread with a room in it
    RX, RZ = 98, 99
    for y in range(1, 16):
        disc = y < 3 or y > 13
        k.disc(RX, y, RZ, {1: 7.2, 2: 6.7, 14: 6.7, 15: 7.2}.get(y, 5.7), 'birch_planks' if disc else 'light_blue_wool' if y % 2 else 'cyan_wool')
        if y < 14:
            k.disc(RX, y, RZ, 4.4, 'air')
    k.disc(RX, 0, RZ, 5, 'birch_planks').disc(RX, 15, RZ, 5.4, 'white_terracotta', inner=4)
    for i in range(3, 9):
        for w in (-1, 0, 1):
            x, z = round(RX - i * 0.78 - w * 0.62), round(RZ - i * 0.62 + w * 0.78)
            k.air(x, 1, z, x, 3, z)
    k.ladder(RX + 4, RZ, 1, 15, 'west', 'cyan_wool').air(RX + 4, 16, RZ, RX + 4, 17, RZ)
    k.bed(RX, 1, RZ + 3, 'east', 'light_blue').set(RX - 2, 1, RZ + 3, 'barrel[facing=up]').set(RX - 2, 2, RZ + 3, LAMP).set(RX + 2, 1, RZ - 3, 'loom[facing=south]').set(RX + 3, 1, RZ - 2, 'crafting_table').lamps(9, (RX, RZ))
    k.bench(RX - 1, 16, RZ - 3, 'north', 3, 'birch_stairs').set(RX - 4, 16, RZ + 1, LAMP)

    # and a pincushion that is a tomato, as they all are
    PX, PZ = 12, 98
    def tomato(x, y, z, less=0.0):
        a = math.atan2(z - PZ, x - PX)
        lobe = 1 - 0.09 * (1 - abs(math.cos(4 * a))) ** 2
        return (math.hypot((x - PX) / (8.7 * lobe - less), (y - 5.6) / (7.0 - less), (z - PZ) / (8.7 * lobe - less)) - 1) * 7

    def felt(x, y, z):
        a, d = math.atan2(z - PZ, x - PX), math.hypot(x - PX, z - PZ)
        if y > 9 and d < 3.4 + 2.6 * math.cos(5 * a):
            return 'green_wool'
        return 'green_concrete' if abs(math.cos(4 * a)) < 0.16 and d > 2 else 'red_wool' if grain(x, y, z) > 0.12 else 'red_concrete'
    k.solid((PX - 10, 0, PZ - 10, PX + 10, 13, PZ + 9), tomato, [felt, 'white_wool'], 'air')
    k.disc(PX, 0, PZ, 6.4, 'birch_planks')
    for a, up, long_, head_ in ((15, 58, 9, 'yellow_concrete'), (75, 30, 8, WHITE), (140, 52, 10, 'light_blue_concrete'), (200, 34, 7, 'lime_concrete'), (250, 60, 11, 'orange_concrete'), (300, 38, 8, 'magenta_concrete')):
        a, up = math.radians(a), math.radians(up)
        way = (math.cos(up) * math.cos(a), math.sin(up), math.cos(up) * math.sin(a))
        foot = next(r / 4 for r in range(8, 60) if tomato(PX + way[0] * r / 4, 5.6 + way[1] * r / 4, PZ + way[2] * r / 4) > -0.8)
        ends = [(PX + way[0] * r, 5.6 + way[1] * r, PZ + way[2] * r) for r in (foot, foot + long_)]
        bar(k, ends[0], ends[1], 0.62, 'iron_block', soft=True)
        k.ball(*ends[1], 1.7, head_)
    for i in range(4, 11):
        for w in (-1, 0, 1):
            x, z = round(PX + i * 0.88 + w * 0.47), round(PZ - i * 0.47 + w * 0.88)
            k.air(x, 1, z, x, 3, z)
    k.bed(PX - 3, 1, PZ + 2, 'west', 'red').set(PX - 3, 1, PZ, 'barrel[facing=up]').set(PX - 3, 2, PZ, LAMP).set(PX, 1, PZ + 5, 'crafting_table').set(PX + 1, 1, PZ + 5, 'barrel[facing=north]').set(PX + 2, 1, PZ + 4, 'smooth_sandstone').set(PX - 1, 1, PZ - 5, 'smooth_sandstone').set(PX, 1, PZ - 5, 'smooth_sandstone').set(PX, 2, PZ - 5, 'smooth_sandstone_slab').lamps(9, (PX, PZ))

    # where he waits and where the way down is
    k.loot(TX, 1, TZ, 'west', kind='barrel')
    k.note(C + 11, 3, MZ + 3, 'Last Entry', 'Everyone who passed the window is in the window. We counted twice. We got the same number, and it was one more than there were of us.',
           'The last one has not left. It is still on the far side, one step behind whoever is looking.', facing='south')
    k.lair((C, 3, CZ), (ox, 3, oz))
    k.finish(ground=KERB)


# the horse

def rocking_horse(c):
    k = Giant(c.build('pane_rocking_horse', (108, 84, 68), 'a rocking horse out of the window of the toyshop, dappled, with a red saddle. It is hollow and there is a hatch in its belly. From the hall in there one gets up through the neck to its eyes and out through the saddle on to its back. Round it stand its bricks, its top and two presents nobody has fetched'))
    seed(k, 'horse')
    M = 25

    def join(parts, soft=1.2):
        low = min(parts)
        return low - 0.8 * sum(math.exp(-(p - low) / soft) for p in parts) + 0.8

    def horse(x, y, z):
        w = abs(z - M)
        if z >= M:
            legs = [((38, 35, M + 5), (29, 23.5, M + 7.4), 5.0, 3.0), ((29, 23.5, M + 7.4), (21.6, 12.6, M + 8.4), 3.0, 2.3), ((71, 36, M + 5.4), (80, 25, M + 7.6), 6.0, 3.2), ((80, 25, M + 7.6), (86, 13.4, M + 8.4), 3.2, 2.3)]
        else:
            legs = [((38, 35, M - 5), (27, 26, M - 7.4), 5.0, 3.0), ((27, 26, M - 7.4), (17.6, 14.4, M - 8.4), 3.0, 2.3), ((71, 36, M - 5.4), (83, 27, M - 7.6), 6.0, 3.2), ((83, 27, M - 7.6), (90, 15.2, M - 8.4), 3.2, 2.3)]
        trunk = [(math.sqrt(((x - 54) / 24) ** 2 + ((y - 39) / 10.2) ** 2 + (w / 9.6) ** 2) - 1) * 9.6, math.dist((x, y, z), (37, 41, M)) - 10.4, math.dist((x, y, z), (71, 41.5, M)) - 10.8,
                 rod((x, y, z), (35, 45, M), (26.5, 63, M), 8.6, 6.0)]
        head = [rod((x, y, z), (26.5, 66, M), (13.6, 57, M), 6.3, 4.1), rod((x, y, z), (15, 56.6, M), (11, 54.4, M), 4.0, 3.6)]
        return join(trunk + head + [rod((x, y, z), a, b, r, s) for a, b, r, s in legs])

    def coat(x, y, z):
        if y < 15.5 + (1 if x < 54 else 1.5) and horse(x, y - 4, z) > -4 and y < 17:
            return 'black_concrete'
        g = grain(x, y, z, 3.4)
        if x < 14.5 and y < 58:
            return 'light_gray_concrete' if g < 0.4 else 'pink_terracotta'
        near = 9.0
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                a, b = math.floor(x / 6.4) + i, math.floor((y + (z - M) * 0.5) / 6.4) + j
                near = min(near, math.hypot(x - (a + 0.5 + 0.32 * math.sin(a * 7 + b * 13)) * 6.4, y + (z - M) * 0.5 - (b + 0.5 + 0.32 * math.sin(a * 11 + b * 5)) * 6.4))
        return ('light_gray_concrete' if near > 1.1 else 'light_gray_wool') if near < 2.1 and x > 30 and y > 26 else 'smooth_quartz'
    body = k.solid((6, 9, 6, 100, 76, 44), horse, [coat, 'white_terracotta'], 'air')

    # the two bows it stands on, with slats between them
    for s in (-1, 1):
        for x in range(4, 105):
            y = 93 - math.sqrt(max(0, 90.5 ** 2 - (x - 54) ** 2))
            tip = 1 if 9 < x < 99 else 0
            for w in range(-1, 2):
                for q in range(0, 4 + tip):
                    k.set(x, round(y) + q, M + s * 9 + w, 'gold_block' if q == 3 + tip or x in (4, 104) else 'red_concrete')
    for x in (12, 30, 54, 78, 96):
        y = round(93 - math.sqrt(90.5 ** 2 - (x - 54) ** 2)) + 3
        k.fill(x - 1, y, M - 8, x + 1, y + 1, M + 8, 'dark_oak_planks')
    # mane, tail, ears and what it wears
    for i in range(60):
        t = i / 59
        x, y = 45.2 - 13.3 * t, 46 + 27 * t
        for s in (-2, -1, 0, 1, 2):
            drop = 9 + 3 * math.sin(i * 0.9 + s)
            for q in range(round(drop)):
                at = (round(x + 0.25 * q - 1.4 * abs(s)), round(y - q), round(M + s * (2.0 + 0.3 * min(q, 6))))
                if horse(*at) > -0.9:
                    k.set(*at, 'white_wool' if (i // 2 + q // 3) % 3 else 'light_gray_wool')
    for i, q in enumerate(smooth([(27, 72, M), (20, 71, M), (17, 67, M)], 14)):
        k.lump((round(q[0]) - 2, round(q[1]) - 2, M - 3, round(q[0]) + 2, round(q[1]) + 2, M + 3), lambda x, y, z: math.dist((x, y, z), q) - 1.9 + i * 0.03, 'white_wool')
    for q in smooth([(80, 47, M), (87, 49, M), (93, 43, M), (95, 32, M), (92, 23, M), (95, 17, M)], 16):
        r = 2.8 if q[1] > 26 else 1.9
        k.lump((round(q[0]) - 3, round(q[1]) - 3, M - 4, round(q[0]) + 3, round(q[1]) + 3, M + 4), lambda x, y, z: math.dist((x, y, z), q) - r, lambda x, y, z: 'white_wool' if (x + z * 2 + y // 3) % 4 else 'light_gray_wool', soft=True)
    for s in (-1, 1):
        k.lump((25, 69, M - 6, 34, 80, M + 6), lambda x, y, z: max(math.hypot((x - 29 - (y - 71) * 0.2) / 1.0, z - M - s * 3.6) - lerp([(69, 2.4), (73, 2.2), (78, 0.7)], y), y - 78, 69 - y), lambda x, y, z: 'pink_wool' if x < 29 and y > 71 else 'smooth_quartz')
        for x, y, r, what in ((21.5, 66.5, 2.0, 'black_concrete'),):
            k.lump((17, 62, M - 9, 26, 71, M + 9), lambda a, b, d: math.dist((a, b, d), (x, y, M + s * 5.2)) - r, lambda a, b, d: 'gray_stained_glass' if math.hypot(a - x, b - y) < 1.5 else what)
    # Saddle, girth and bridle lie one block over the coat.
    for (x, y, z) in cells((8, 26, M - 16, 72, 74, M + 16), lambda x, y, z: 0 < horse(x, y, z) <= 1.35):
        flap = 44 <= x <= 64 and y > 34.5 + abs(x - 54) * 0.55
        if flap:
            rim = x in (44, 64) or y < 36 + abs(x - 54) * 0.55
            k.set(x, y, z, 'gold_block' if rim else 'red_wool' if grain(x, y, z) < 0.6 else VELVET)
        elif 52 <= x <= 55 and y < 40:
            k.set(x, y, z, 'dark_oak_planks' if x != 53 else 'gold_block')
        elif x < 31 and y > 52:
            t = ((x - 26.5) * -12.9 + (y - 66) * -9) / (12.9 ** 2 + 81)
            if abs(t - 0.78) < 0.055 or abs(t - 0.22) < 0.05 and y > 58 or 0.22 < t < 0.78 and abs((x - 26.5) * 9 - (y - 66) * 12.9) / 15.7 < 0.7 and abs(z - M) > 3:
                k.set(x, y, z, 'red_wool' if (x + y) % 5 else 'gold_block')
    for x, h in ((45, 3), (46, 2), (62, 2), (63, 4), (64, 3)):
        for z in range(M - 5, M + 6):
            top = next((y for y in range(60, 40, -1) if not k.empty(x, y, z)), None)
            if top:
                k.fill(x, top + 1, z, x, top + max(1, h - abs(z - M) // 3), z, VELVET if h < 4 else 'red_wool')
    for s in (-1, 1):
        for q in smooth([(16, 57, M + s * 5), (26, 52, M + s * 9.4), (37, 51, M + s * 10.6), (46, 52, M + s * 5)], 16):
            k.soft(q[0], q[1], q[2], 'red_wool').soft(q[0], q[1] - 1, q[2], 'red_wool')
        k.fill(54, 24, M + s * 11, 54, 36, M + s * 11, 'dark_oak_planks').fill(54, 36, M + s * 8, 54, 36, M + s * 11, 'dark_oak_planks')
        for i in range(24):
            a = TAU * i / 24
            k.set(54 + 3 * math.cos(a), 21 + 3 * math.sin(a), M + s * 11, 'gold_block')

    # inside: the hall in the belly, the ladder in the neck, the room behind the eyes and the way out through the saddle
    FL = 32
    hall = [p for p in body if k.empty(*p) or k.name(*p) == 'white_terracotta' and horse(*p) < -1.8]
    for p in hall:
        if 29 <= p[0] <= 80 and p[1] == FL:
            k.set(*p, 'dark_oak_planks')
        elif p[1] == 63 and p[0] < 34:
            k.set(*p, 'dark_oak_planks')
    for x in range(43, 80, 7):
        for (a, y, z) in body:
            if a == x and FL < y < 60 and -3.1 < horse(a, y, z) <= -1.9 and k.empty(a, y, z):
                k.set(a, y, z, 'stripped_spruce_wood')
    k.fill(57, 1, M, 57, FL, M, 'gold_block').air(56, 1, M, 56, FL + 3, M).ladder(56, M, 1, FL, 'west', None)
    k.fill(33, FL + 1, M, 33, 63, M, 'dark_oak_log[axis=y]').air(32, FL + 1, M, 32, 66, M).ladder(32, M, FL + 1, 63, 'west', None)
    k.fill(61, FL + 1, M, 61, 52, M, 'dark_oak_log[axis=y]').air(60, FL + 1, M, 60, 55, M).ladder(60, M, FL + 1, 51, 'west', None)
    for i, x in enumerate(range(24, 13, -1)):
        y = 63 - max(0, i - 1)
        for z in (M - 1, M, M + 1):
            k.air(x, y + 1, z, x, y + 3, z).set(x, y, z, 'dark_oak_stairs[facing=east]' if i > 1 else 'dark_oak_planks')
    k.loot(14, 55, M, 'east').set(15, 55, M + 1, LAMP)
    k.set(14, 54, M, 'dark_oak_planks').set(14, 54, M - 1, 'dark_oak_planks').set(14, 54, M + 1, 'dark_oak_planks').set(15, 54, M + 1, 'dark_oak_planks')
    k.chair(27, 64, M - 2, 'west', 'dark_oak_stairs').chair(27, 64, M + 2, 'west', 'dark_oak_stairs').set(29, 64, M + 3, 'barrel[facing=up]').set(29, 65, M + 3, LAMP)
    k.note(29, 64, M - 3, 'Behind its Eyes', 'From here one sees what it saw. A pane, and in the pane a row of faces with their mouths open.',
           'I counted them. There were seven children in the street and eight in the glass.', facing='south')
    k.bed(73, FL + 1, M - 3, 'east', 'red').bed(73, FL + 1, M + 3, 'east', 'white').set(75, FL + 1, M, 'barrel[facing=up]').set(75, FL + 2, M, LAMP).set(66, FL + 1, M + 6, 'crafting_table').set(67, FL + 1, M + 6, 'barrel[facing=north]').set(66, FL + 1, M - 6, 'smoker[facing=south]')
    k.table(43, FL + 1, M + 2, 3, 2, 'dark_oak', ('cake', '', 'candle[candles=3,lit=true]')).chair(42, FL + 1, M + 2, 'east', 'dark_oak_stairs').chair(46, FL + 1, M + 3, 'west', 'dark_oak_stairs').lamps(44, (48, M), (66, M), (39, M))
    top = next(y for y in range(60, 40, -1) if not k.empty(50, y, M))
    k.loot(50, top + 1, M, 'west', kind='barrel').set(50, top + 1, M + 2, LAMP)

    # what else was in the window: bricks with letters, a top and two presents
    def brick_(x0, y0, z0, n, ink, what, door=None):
        """A wooden brick of n blocks, hollow, with its letter on every side."""
        k.fill(x0, y0, z0, x0 + n, y0 + n, z0 + n, WHITE).fill(x0 + 1, y0 + 1, z0 + 1, x0 + n - 1, y0 + n - 1, z0 + n - 1, 'air')
        for i in range(n + 1):
            for j in range(n + 1):
                edge = min(i, j, n - i, n - j)
                lit, wide_ = pixels(what)
                u, v = math.floor((i - n / 2) / 2 + wide_ / 2), 4 - math.floor((j - n / 2 + 5) / 2)
                dot = 'stripped_birch_wood' if edge == 0 else ink if edge == 1 or (u, v) in lit else WHITE
                for p in ((x0 + i, y0 + j, z0 + n), (x0 + n - i, y0 + j, z0), (x0 + n, y0 + j, z0 + n - i), (x0, y0 + j, z0 + i)):
                    k.set(*p, dot)
                k.set(x0 + i, y0 + n, z0 + j, 'stripped_birch_wood' if edge == 0 else ink if edge == 1 or (u, 4 - math.floor((n - j - n / 2 + 5) / 2)) in lit else WHITE)
        if door:
            k.air(x0 + n // 2 - 1, y0 + 1, z0 + n, x0 + n // 2 + 1, y0 + 3, z0 + n)
        k.fill(x0 + 1, y0, z0 + 1, x0 + n - 1, y0, z0 + n - 1, 'birch_planks')
    brick_(3, 0, 47, 14, 'red_concrete', 'A', True)
    brick_(21, 0, 50, 14, 'blue_concrete', 'B', True)
    brick_(12, 15, 49, 14, 'green_concrete', 'C')
    k.air(15, 14, 52, 15, 15, 52).ladder(15, 52, 1, 15, 'east', WHITE).air(15, 16, 52, 15, 17, 52)
    k.fill(14, 1, 52, 14, 15, 52, 'stripped_birch_log[axis=y]').fill(24, 16, 57, 24, 28, 57, 'stripped_birch_log[axis=y]').air(24, 16, 58, 24, 31, 58).ladder(24, 58, 16, 29, 'south', None)
    k.bed(6, 1, 50, 'west', 'red').set(5, 1, 52, 'barrel[facing=up]').set(5, 2, 52, LAMP).set(5, 1, 57, 'crafting_table').lamps(11, (10, 54), (28, 57)).table(26, 1, 54, 3, 2, 'birch', ('cake', '', 'flower_pot')).chair(25, 1, 54, 'east', 'birch_stairs').set(33, 1, 53, 'barrel[facing=west]').set(33, 1, 54, 'smoker[facing=west]')
    k.set(16, 16, 60, 'barrel[facing=up]').set(16, 17, 60, LAMP).chair(20, 16, 56, 'west', 'birch_stairs')

    def present(x0, z0, x1, z1, h, paper, spot, band):
        """A box in its paper with a ribbon both ways and a bow. The lid is one course wider."""
        mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                for y in range(0, h + 1):
                    lid = y > h - 5
                    if not lid and (x < x0 or x > x1 or z < z0 or z > z1):
                        continue
                    side = x in ((x0 - 1, x1 + 1) if lid else (x0, x1)) or z in ((z0 - 1, z1 + 1) if lid else (z0, z1)) or y in (0, h)
                    ribbon = abs(x - mx) < 2 or abs(z - mz) < 2
                    k.set(x, y, z, 'air' if not side else 'birch_planks' if y == 0 else band if ribbon else spot if (x + z + y * 2) % 6 == 0 and (x - z) % 4 == 0 else paper)
        for a in range(8):
            b = TAU * a / 8 + 0.4
            loop = smooth([(mx, h + 1, mz), (mx + 4 * math.cos(b), h + 5, mz + 4 * math.sin(b)), (mx + 7 * math.cos(b), h + 3.4, mz + 7 * math.sin(b)), (mx + 3.5 * math.cos(b), h + 1.2, mz + 3.5 * math.sin(b))], 12)
            for q in loop:
                k.set(q[0], q[1], q[2], band).set(q[0] - 0.7 * math.sin(b), q[1], q[2] + 0.7 * math.cos(b), band)
        return mx, mz
    present(73, 47, 89, 61, 16, 'light_blue_concrete', WHITE, 'red_wool')
    mx, mz = present(94, 46, 105, 58, 24, 'red_concrete', 'gold_block', 'gold_block')
    k.air(76, 1, 61, 78, 3, 61).lamps(13, (77, 53), (85, 56)).bed(86, 1, 49, 'east', 'light_blue').set(87, 1, 51, 'barrel[facing=up]').set(87, 2, 51, LAMP).set(75, 1, 49, 'crafting_table')
    for x, z, w in ((82, 50, 'green_wool'), (83, 50, 'green_wool'), (82, 51, 'white_wool'), (80, 58, 'yellow_wool')):
        k.set(x, 1, z, w)
    k.air(94, 1, 48, 94, 3, 50).fill(95, 12, 47, 104, 12, 57, 'birch_planks').fill(103, 1, 56, 103, 12, 56, 'stripped_birch_log[axis=y]').air(103, 1, 55, 103, 14, 55).ladder(103, 55, 1, 12, 'north', None).lamps(22, (99, 50)).lamps(9, (98, 53))
    k.loot(96, 13, 48, 'south', kind='barrel').set(97, 13, 48, 'red_wool').set(97, 14, 48, 'white_wool').set(96, 13, 55, 'barrel[facing=up]').set(96, 14, 55, LAMP).set(98, 1, 56, 'barrel[facing=north]')
    spin = turned((52, 1, 57), 0, 6, 16)
    k.solid((38, 1, 44, 66, 24, 67), lambda x, y, z: spun(spin(x, y, z), [(0, 0.8), (3, 1.4), (5, 4.5), (9, 8.6), (12, 9.4), (15, 7.4), (17, 3), (18, 1.2), (23, 1.2)]),
            [lambda x, y, z: ('gold_block', 'red_concrete', 'blue_concrete', WHITE, 'yellow_concrete')[int(max(0, spin(x, y, z)[1])) // 2 % 5]], 'birch_planks')

    k.note(50, 1, 34, 'The Horse', 'It was in the window for one winter. Every child on the street has leaned on the glass in front of it. One can still see where.',
           'It rocks when nobody is on it. We have put a prop under it. It rocks anyway but only in the glass.', facing='south')
    street(k, lambda x, z: max(abs(x - 53.5) / 55, abs(z - 33.5) / 35), indoors=lambda x, z: 6 < x < 101 and 6 < z < 44)
    k.finish(ground=KERB)


# the gramophone

def gramophone(c):
    k = Giant(c.build('pane_gramophone', (98, 100, 90), 'the gramophone from the window of the music shop with its horn as large as a church door. The glass was taken without the sound, so the record goes round for nobody. One gets into the box by its grille, up through the works to the record, along the groove to the arm and up the arm into the horn'))
    seed(k, 'record')
    WOOD, DARK = {'spruce_planks': 5, 'stripped_spruce_wood': 1}, 'dark_oak_planks'
    X0, X1, Z0, Z1, H = 18, 74, 20, 72, 24
    # the box, with a plinth, mouldings and a corner post at every corner
    for y in range(0, H + 1):
        out = {0: 2, 1: 2, 2: 2, 3: 1, H - 3: 0, H - 2: 1, H - 1: 2, H: 2}.get(y, 0)
        for x in range(X0 - out, X1 + out + 1):
            for z in range(Z0 - out, Z1 + out + 1):
                side = x < X0 + 2 or x > X1 - 2 or z < Z0 + 2 or z > Z1 - 2
                if y in (0, H):
                    k.set(x, y, z, DARK if y == H and (x < X0 + 2 or x > X1 - 2 or z < Z0 + 2 or z > Z1 - 2) else WOOD)
                elif side:
                    corner = (x < X0 + 4 or x > X1 - 4) and (z < Z0 + 4 or z > Z1 - 4)
                    k.set(x, y, z, DARK if out or corner else WOOD)
                else:
                    k.set(x, y, z, 'air')
    for x, z in ((X0, Z0), (X1, Z0), (X0, Z1), (X1, Z1)):
        for y in range(3, H - 2):
            k.disc(x, y, z, 2.4 + 0.5 * math.sin(y * 1.1), DARK)
    # the record on its plate, with the groove cut in so that one can walk along it
    RX, RZ, RR = 46, 46, 22
    for x in range(RX - 24, RX + 25):
        for z in range(RZ - 24, RZ + 25):
            d, a = math.hypot(x - RX, z - RZ), math.atan2(z - RZ, x - RX)
            if d <= RR + 1.4:
                k.set(x, H + 1, z, 'gold_block' if d > RR + 0.4 else BLACK)
            if d <= RR:
                turn = ((a / TAU) % 1.0 - d / 4.0) % 1.0
                shine = abs((a * 2 - 0.9 + math.pi) % TAU - math.pi) < 0.22
                k.set(x, H + 2, z, 'red_concrete' if d < 7.4 and not 5.6 < d < 6.4 else 'gold_block' if d < 7.4 else 'gray_concrete' if turn < 0.3 or shine else BLACK)
    for u, v in pixels('B')[0]:
        k.set(RX - 1 + u, H + 2, RZ + 2 + v - (1 if v > 2 else 0), WHITE)
    k.fill(RX, H + 3, RZ, RX, H + 5, RZ, 'iron_block')

    # the horn: a flower of brass on a bent neck
    neck = smooth([(46, H + 1, 10), (46, H + 8, 8), (46, H + 17, 8), (46, H + 25, 13), (46, H + 31, 22)], 20)
    base = neck[-1]
    AX = (0.0, 0.5, 0.866)
    L = 38.0

    def horn(x, y, z):
        """Along the horn, out from its middle, and round it."""
        d = (x - base[0], y - base[1], z - base[2])
        t = sum(a * b for a, b in zip(d, AX))
        e = [d[i] - t * AX[i] for i in range(3)]
        up = e[1] / 0.866
        return t, math.sqrt(sum(v * v for v in e)), math.atan2(up, e[0])

    def flare(t, a):
        r = lerp([(-2, 3.6), (6, 4.6), (14, 6.6), (22, 10), (29, 15), (34, 21), (38, 27)], t)
        return r * (1 + 0.055 * max(0, t - 8) / 30 * math.cos(a * 9))
    for p in cells((14, 40, 14, 78, 99, 76), lambda x, y, z: True):
        t, r, a = horn(*p)
        if not -2 <= t <= L + 1.2 * math.cos(a * 9):
            continue
        edge = flare(t, a)
        deep = lerp([(-2, 1.4), (18, 1.6), (28, 2.4), (38, 3.4)], t)
        if edge - deep < r <= edge:
            rib = math.cos(a * 9) < -0.86
            k.set(*p, 'gold_block' if rib or t > L - 1.6 else 'orange_terracotta' if r < edge - deep * 0.5 else 'yellow_terracotta')
        elif r <= edge - deep:
            k.set(*p, 'air')
    for q in neck:
        k.lump((round(q[0]) - 5, round(q[1]) - 5, max(0, round(q[2]) - 5), round(q[0]) + 5, round(q[1]) + 5, round(q[2]) + 5), lambda x, y, z: math.dist((x, y, z), q) - 4.3, lambda x, y, z: 'raw_gold_block' if k.empty(x, y, z) else None)
    for q in neck:
        k.hollow((round(q[0]) - 4, round(q[1]) - 4, max(0, round(q[2]) - 4), round(q[0]) + 4, round(q[1]) + 4, round(q[2]) + 4), lambda x, y, z: math.dist((x, y, z), q) - 2.9)
    for p in cells((36, 46, 18, 56, 70, 36), lambda x, y, z: horn(x, y, z)[0] > -1):
        t, r, a = horn(*p)
        if r <= flare(t, a) - 1.5:
            k.set(*p, 'air')
    # The way up in it: rungs in the neck, steps in the bend and then the throat.
    k.fill(46, H + 8, 7, 46, 44, 7, 'raw_gold_block').air(46, H + 8, 8, 46, 47, 8).ladder(46, 8, H + 8, 43, 'south', 'raw_gold_block')
    last = 0
    for z in range(9, 25):
        y = round(43.2 + (z - 10) * 0.78)
        for x in (45, 46, 47):
            k.air(x, y + 1, z, x, y + 3, z).set(x, y, z, 'sandstone_stairs[facing=south]' if y > last and z > 9 else 'raw_gold_block')
        last = y

    def lowest(x, z):
        """The first free place over the bottom of the horn."""
        for y in range(48, 80):
            t, r, b = horn(x, y, z)
            if t > 0 and r <= flare(t, b) - lerp([(-2, 1.4), (18, 1.6), (28, 2.4), (38, 3.4)], t):
                return y
        return 60

    # the arm and the box at the end of it that listens to the groove
    SX, SY, SZ = 58, H + 11, 33
    arm = smooth([(46, H + 10, 9), (52, H + 13, 14), (57, H + 13, 22), (SX, SY + 1, SZ - 3)], 18)
    for q in arm:
        k.lump((round(q[0]) - 4, round(q[1]) - 4, max(0, round(q[2]) - 4), round(q[0]) + 4, round(q[1]) + 4, round(q[2]) + 4), lambda x, y, z: math.dist((x, y, z), q) - 3.3, lambda x, y, z: 'iron_block' if k.empty(x, y, z) and math.dist((x, y, z), neck[0]) > 1 else None)
    for x in range(SX - 7, SX + 8):
        for y in range(SY - 7, SY + 8):
            for z in range(SZ - 3, SZ + 4):
                d = math.hypot(x - SX, y - SY)
                if d <= 6.6:
                    skin_ = d > 5.4 or abs(z - SZ) == 3
                    k.set(x, y, z, ('gold_block' if d > 5.4 or d < 1.2 else 'light_gray_concrete' if 2.6 < d < 3.6 else 'iron_block') if skin_ else 'air')
    for q in arm:
        for (x, y, z) in cells((round(q[0]) - 2, round(q[1]) - 2, max(0, round(q[2]) - 2), round(q[0]) + 2, round(q[1]) + 2, round(q[2]) + 2), lambda x, y, z: math.dist((x, y, z), q) <= 2.0):
            if z < SZ - 2 or math.hypot(x - SX, y - SY) < 5:
                k.set(x, y, z, 'air')
    low = {}
    for q in arm:
        for w in (-1, 0, 1):
            low[(round(q[0]) + (w if q[2] > 16 else 0), round(q[2]) + (0 if q[2] > 16 else w))] = round(q[1]) - 2
    for (x, z), y in low.items():
        if z < SZ - 2:
            k.air(x, y + 1, z, x, y + 3, z).set(x, y, z, 'polished_andesite')
    for x in range(SX - 4, SX + 5):
        for z in (SZ - 2, SZ - 1, SZ, SZ + 1, SZ + 2):
            if math.hypot(x - SX, SY - 3 - SY) < 5.4 and k.empty(x, SY - 3, z):
                k.set(x, SY - 3, z, 'polished_andesite')
    k.fill(SX - 1, SY - 2, SZ - 2, SX + 1, SY - 2, SZ - 2, 'polished_andesite')
    k.fill(46, H + 8, 7, 46, 44, 7, 'raw_gold_block').air(46, H + 9, 8, 46, 47, 8).ladder(46, 8, H + 9, 43, 'south', 'raw_gold_block')
    k.fill(SX, H + 3, SZ, SX, SY - 4, SZ, 'iron_block').fill(SX, SY - 3, SZ, SX, SY - 2, SZ, 'iron_block').air(SX + 1, H + 3, SZ, SX + 1, SY, SZ).ladder(SX + 1, SZ, H + 3, SY - 3, 'east', 'iron_block')

    # the front of the box with its fretwork and the hole in the cloth
    for x in range(X0 + 8, X1 - 7):
        for y in range(5, H - 4):
            u, v = x - 46, y - 12
            fret = abs(math.hypot(u % 12 - 6, v) - 4.6) < 0.8 or abs(v) == 7 or abs(u % 12 - 6) < 0.6 and abs(v) > 4 or abs(u) > 19
            k.set(x, y, Z1, DARK if fret else 'air').set(x, y, Z1 - 1, 'red_wool' if (x + y) % 2 else VELVET)
    k.air(43, 1, Z1 - 2, 49, 5, Z1 + 3).fill(42, 1, Z1, 42, 6, Z1 + 1, DARK).fill(50, 1, Z1, 50, 6, Z1 + 1, DARK).fill(42, 6, Z1, 50, 6, Z1 + 1, DARK)
    k.fill(X0 + 2, 0, Z0 + 2, X1 - 2, 0, Z1 + 2, 'spruce_planks')

    # the works: a barrel with the spring in it, the wheels, and three weights that keep it from running away
    for x in range(24, 41):
        for y in range(1, 20):
            for z in range(26, 44):
                d = math.hypot(y - 10, z - 35)
                if d <= 8.2:
                    turn = (math.atan2(y - 10, z - 35) / TAU + d / 2.6) % 1.0
                    k.set(x, y, z, ('gold_block' if d > 7 else 'polished_andesite' if turn < 0.42 else 'light_gray_concrete') if x in (24, 40) else 'raw_gold_block' if d > 7 else 'polished_andesite')
    k.fill(5, 10, 35, 24, 10, 35, 'iron_block').fill(41, 10, 35, 43, 10, 35, 'iron_block').fill(43, 1, 35, 43, 10, 35, 'polished_andesite')
    k.wheel(46, 10, 35, 7, 'x', 'gold_block', 'raw_gold_block', 'iron_block', teeth=16, tooth='gold_block').wheel(46, 8, 49, 5, 'x', 'waxed_copper_block', 'gold_block', 'iron_block', teeth=12, tooth='waxed_copper_block').fill(47, 10, 35, 49, 10, 35, 'iron_block').fill(49, 1, 35, 49, 10, 35, 'polished_andesite').fill(47, 8, 49, 49, 8, 49, 'iron_block').fill(49, 1, 49, 49, 8, 49, 'polished_andesite')
    k.fill(46, 11, 46, 46, H, 46, 'iron_block').fill(58, 1, 34, 58, 20, 34, 'iron_block')
    for i in range(3):
        b = TAU * i / 3 + 0.5
        k.ball(58 + 4.4 * math.cos(b), 11, 34 + 4.4 * math.sin(b), 1.7, 'gold_block').line((58, 16, 34), (round(58 + 4.4 * math.cos(b)), 12, round(34 + 4.4 * math.sin(b))), 'iron_block').line((58, 6, 34), (round(58 + 4.4 * math.cos(b)), 10, round(34 + 4.4 * math.sin(b))), 'iron_block')
    # The crank outside.
    k.fill(5, 10, 34, 7, 20, 36, 'iron_block').fill(1, 19, 34, 7, 21, 36, DARK).fill(X0 - 2, 9, 34, X0 - 2, 11, 36, 'gold_block')
    k.lamps(20, (30, 50), (30, 60), (52, 60), (64, 44), (66, 28), (36, 24), (52, 24))
    k.bed(26, 1, 62, 'west', 'red').bed(26, 1, 65, 'west', 'white').set(25, 1, 64, 'barrel[facing=up]').set(25, 2, 64, LAMP).set(22, 1, 52, 'smoker[facing=east]').set(22, 1, 53, 'crafting_table').table(33, 1, 60, 3, 2, 'spruce', ('cake', '', 'candle[candles=3,lit=true]')).chair(32, 1, 60, 'east').chair(36, 1, 61, 'west').set(56, 1, 66, 'jukebox').set(57, 1, 66, 'note_block').set(58, 1, 66, 'barrel[facing=north]')
    UX, UZ = 66, 63
    twine(k, lambda y: (UX, UZ), 0.9, 3.4, 1, H + 0.5, 5.0, 2.6, 'dark_oak_slab')
    k.fill(UX, 1, UZ, UX, H + 1, UZ, 'stripped_dark_oak_log[axis=y]').set(UX, H + 2, UZ, LAMP)

    # more records in their sleeves, leaning on the box
    for i, (paper, spot) in enumerate((('light_blue_concrete', WHITE), ('orange_terracotta', 'yellow_concrete'), ('smooth_quartz', 'red_concrete'))):
        lean = turned((87 + i * 2.6, 1, 38 + i * 9), 90, 0, -24 + i * 2)
        for p in cells((70, 1, 18, 97, 34, 78), lambda x, y, z: abs(lean(x, y, z)[0]) <= 14 and 0 <= lean(x, y, z)[1] <= 28 and abs(lean(x, y, z)[2]) <= 1.05):
            u, v, w = lean(*p)
            d = math.hypot(u, v - 14)
            if k.empty(*p):
                k.set(*p, 'red_concrete' if d < 2.6 else BLACK if d < 5.4 else spot if abs(d - 9) < 0.8 or v > 26.4 or v < 1.4 else paper)
    k.set(80, 1, 44, 'campfire[lit=true]').set(80, 1, 52, 'barrel[facing=up]').set(80, 2, 52, LAMP).bed(80, 1, 56, 'south', 'light_blue')

    # what is kept and what is written
    k.loot(43, lowest(43, 36), 36, 'east').set(49, lowest(49, 38), 38, LAMP)
    k.loot(SX - 3, SY - 2, SZ + 1, 'east', kind='barrel')
    k.note(52, 1, Z1 + 5, 'Side B', 'It was wound on a Friday. The glass was taken on the Saturday, with the light in it and without the sound.',
           'It is still playing. One can feel it with a hand on the box. Nobody has got to the end of the groove.', facing='south')
    k.note(49, lowest(49, 34), 34, 'In the throat', 'I put my ear to it. It is the street. Feet, a bell over a door and somebody saying excuse me.',
           'Then the same somebody saying it again, one step behind.', facing='west')
    street(k, lambda x, z: max(abs(x - 48.5) / 50, abs(z - 44.5) / 46), indoors=lambda x, z: 6 < x < 92 and 8 < z < 78)
    k.finish(ground=KERB)
