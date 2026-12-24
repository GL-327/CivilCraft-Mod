"""The places of Low Tide, copy A3. The sea went out at a quarter past four and kept going, and what lies about on the sand is as large as a day at the seaside was when you were small.

  lowtide_boatyard      a ship in a bottle, up on its slip with its masts half raised. The sea it stands in is painted
  lowtide_pier_end      the end of the pier, and on it a telescope as high as a church that looks at where the sea is
  lowtide_pool_garden   the council's rock pools and the shell of a hermit crab that has moved to something larger. It is to let
  lowtide_last_wave     the one wave that stayed, held up by nothing, with a boat in it
  lowtide_sea_hollow    the hole the sea went down, with the plug beside it
  lowtide_post          the Division's camp in a bucket, among the castles somebody turned out of it
  lowtide_slack_mark    the keeper's dock, drained, with an anchor standing at its head and the way down behind the gates
  lowtide_deck_chair    a deck chair, a flask and a book put down on its face. Whoever sat there got up to see how far the sea had gone
  lowtide_ice_cream     an ice cream that somebody dropped, point up, and the stick with a joke on it. The answer is on the other side
"""

import math

from craft import BACK, DIRS, LEFT, RIGHT
from places_giant import TAU, Giant, brick, cells, festoon, grain, helix, inside, layers, lerp, letters, outof, pipe, pixels, rod, rounded, seed, smooth, spun, turned, twine, winding  # noqa: F401

SAND, ROCK, WRACK, POOL = 'cc:wet_sand', 'cc:barnacle_rock', 'cc:wrack_mat', 'cc:pool_stone'
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
SHORE = {SAND: 9, POOL: 1}
STONE = {ROCK: 5, POOL: 2, 'andesite': 1}
OAK = ['oak_planks', 'stripped_oak_wood[axis=x]', 'oak_planks']


def draw(c):
    for place in (boatyard, pier_end, pool_garden, last_wave, sea_hollow, post, slack_mark, deck_chair, ice_cream):
        place(c)


def shore(k, reach, edge=6, y=0):
    """Wet sand with the ripples the water left, a little weed and what the gulls dropped."""
    k.ground(SHORE, reach, edge, y)
    for x in range(k.size[0]):
        for z in range(k.size[2]):
            if k.name(x, y, z) == 'wet_sand' and k.b.grid.get((x, y + 1, z)) is None:
                r = k.rng.random()
                if math.sin(x * 0.5 + math.sin(z * 0.21) * 2.2) > 0.86 and r < 0.5:
                    k.set(x, y, z, 'sandstone')
                elif r < 0.012:
                    k.set(x, y, z, WRACK).set(x, y + 1, z, 'moss_carpet')
                elif r < 0.018:
                    k.set(x, y + 1, z, ['dead_brain_coral_fan[waterlogged=false]', 'dead_horn_coral_fan[waterlogged=false]', 'dead_tube_coral_fan[waterlogged=false]'][int(r * 5e4) % 3])
    return k


def hull(k, o, yaw, long, beam, deep, skin, roll=0.0, pitch=0.0, deck='spruce_planks', fill='air', deck_at=None, sheer=0.12):
    """A wooden ship: long from stem to stern, beam wide and deep from keel to rail. It points along the way yaw turns it to, 0 is +x. Returns its cells and the way into its frame."""
    into = turned(o, yaw=yaw, pitch=pitch, roll=roll)
    half = long / 2

    def rule(x, y, z):
        u, v, w = into(x, y, z)
        rise = sheer * deep * (abs(u) / half) ** 2 * 2.2
        if not 0 <= v <= deep + rise:
            return 1
        t = max(0.0, min(1.0, v / deep))
        bow, stern = half * (0.72 + 0.28 * t), half * (0.86 + 0.14 * t)
        end = u / bow if u > 0 else -u / stern
        if end >= 1:
            return 1
        wide = beam / 2 * (1 - end ** (2.4 if u > 0 else 4.0)) * (1 - (1 - t) ** 2.3) ** 0.5
        return abs(w) - max(0.5, wide)
    r = max(half, beam) + deep + 2
    box = (int(o[0] - r), max(0, int(o[1] - beam)), int(o[2] - r), int(o[0] + r), int(o[1] + deep * 2 + beam), int(o[2] + r))
    body = k.solid(box, rule, [skin], fill)
    at = deep * 0.72 if deck_at is None else deck_at
    for p in sorted(body):
        u, v, w = into(*p)
        if v > at + 0.5 and rule(p[0], p[1], p[2]) < -0.95 or v > at + 0.5 and k.empty(*p):
            k.set(*p, 'air')
        elif at - 0.5 < v <= at + 0.5 and k.empty(*p):
            k.set(*p, deck)
    return body, into


# the ship in the bottle

def boatyard(c):
    k = Giant(c.build('lowtide_boatyard', (106, 48, 50), 'the yard that built the boats: the slip was lengthened as the water went until there was a great deal of slip, and at the end of it stands the last order, a ship in a bottle with its masts half up'))
    cz, cy = 25, 22

    def bottle(x, y, z, r=0.0):
        """Below 0 inside the glass, whose body lies to the right and whose neck looks left."""
        d = math.hypot(y - cy, z - cz)
        t = lerp([(14, 5.6), (30, 5.2), (34, 5.6), (46, 16.6), (50, 17.4), (92, 17.4), (97, 16.4), (100, 12.0)], x)
        return max(d - t + r, 14 - x, x - 100 + r)
    glass = 'light_blue_stained_glass'
    for p in sorted(cells((13, 3, 6, 101, 41, 44), lambda x, y, z: bottle(x, y, z) <= 0)):
        x, y, z = p
        if bottle(x, y, z, 1.25) > 0 and x > 13:
            a = math.atan2(y - cy, z - cz) % TAU
            shine = 40 < x < 93 and (0.72 < a < 0.95 or 2.15 < a < 2.26 and x > 52) or 17 < x < 32 and 0.8 < a < 1.2
            k.set(*p, 'white_stained_glass' if x in (14, 15, 16) or shine else glass if x > 96 or x in (32, 33, 34) or a > 3.6 and a < 5.8 and x > 44 else 'glass')
        else:
            k.set(*p, 'air')
    # The sea in it is putty, painted, with a crest here and there.
    for x in range(40, 100):
        for z in range(8, 43):
            top = 12 + 1.3 * math.sin(x * 0.42) * math.cos(z * 0.3) + 0.8 * math.sin(x * 0.17 + z * 0.5)
            for y in range(5, 16):
                if bottle(x, y, z, 1.3) <= 0 and y <= top:
                    k.set(x, y, z, 'white_wool' if y == math.floor(top) and top - math.floor(top) > 0.1 and top > 13.3 else 'blue_concrete' if (x + z * 2 + y) % 6 else 'cyan_concrete')
    # The ship, keel in the putty.
    body, into = hull(k, (70, 10, cz), 0, 46, 13, 12, lambda x, y, z: 'white_terracotta' if y in (18, 19) else 'black_terracotta' if y > 14 and y < 17 and (x // 3) % 2 else 'brown_terracotta' if y < 14 else 'stripped_oak_wood[axis=x]', deck_at=9, sheer=0.16)
    k.line((90, 21, cz), (96, 25, cz), 'stripped_spruce_wood[axis=x]')
    F = 19
    for x in range(48, 90):
        rail = [p for p in body if p[0] == x and p[1] == 21]
        if rail:
            for z in (min(p[2] for p in rail), max(p[2] for p in rail)):
                k.set(x, 21, z, 'dark_oak_planks').set(x, 22, z, 'dark_oak_fence' if x % 2 else 'dark_oak_slab[type=bottom]')
    # Masts, folded back as they came through the neck. Two are half way up and one is still lying on the deck.
    for x, far, lean, sail in ((81, 16, 1.32, True), (69, 18, 1.22, True), (58, 15, 0.62, False)):
        up = [x - far * math.cos(lean) * 1.0, F + 1 + far * math.sin(lean), cz]
        k.line((x, F + 1, cz), up, 'stripped_spruce_wood[axis=y]').line((x + 0.4, F + 1, cz), (up[0] + 0.4, up[1], cz), 'stripped_spruce_wood[axis=y]')
        for t in (0.52, 0.9):
            m = [round(x + (up[0] - x) * t), round(F + 1 + (up[1] - F - 1) * t)]
            w = 7 if t < 0.7 else 5
            k.fill(m[0], m[1], cz - w, m[0], m[1], cz + w, 'stripped_spruce_log[axis=z]')
            if sail:
                for j in range(1, 8 if t < 0.7 else 6):
                    q = [m[0] + 1 + j * math.cos(lean) + 0.9 * math.sin(j * 0.45), m[1] - j * math.sin(lean)]
                    k.fill(round(q[0]), round(q[1]), cz - w + 1, round(q[0]), round(q[1]), cz + w - 1, 'white_wool' if (j + (t > 0.7)) % 4 else 'red_wool')
            else:
                k.fill(m[0], m[1] + 1, cz - w + 1, m[0], m[1] + 1, cz + w - 1, 'white_wool')
        # The thread that raises it goes out by the neck.
        for s in (0, 1):
            k.line((up[0], up[1], cz), (30, cy + 1, cz - 1 + s), 'white_wool' if s else 'red_wool') if x == 81 or s else None
    for x in range(8, 31):
        k.set(x, cy + 1 - (0 if x > 14 else (14 - x) * 1.1), cz, 'white_wool').set(x, cy + 1 - (0 if x > 14 else (14 - x) * 1.1), cz - 1, 'red_wool' if x > 10 else 'white_wool')
    # On board: the wheel, the hatch and the cabin of whoever tied the knots.
    k.fill(47, F + 1, cz - 4, 53, F + 4, cz + 4, 'stripped_oak_wood[axis=x]').air(48, F + 1, cz - 3, 52, F + 4, cz + 3).fill(47, F + 5, cz - 5, 54, F + 5, cz + 5, 'dark_oak_planks').fill(48, F, cz - 3, 53, F, cz + 3, 'spruce_planks').air(53, F + 1, cz, 53, F + 2, cz + 1).fill(47, F + 2, cz - 3, 47, F + 3, cz + 3, 'glass_pane')
    k.bed(49, F + 1, cz - 3, 'east', 'blue').set(48, F + 1, cz - 3, 'barrel[facing=up]').set(48, F + 2, cz - 3, LAMP).table(49, F + 1, cz + 2, 2, 1, 'spruce', ('candle[candles=2,lit=true]',)).set(52, F + 1, cz + 3, 'cartography_table').set(52, F + 1, cz - 3, 'loom[facing=west]').lamps(F + 4, (50, cz))
    k.wheel(56, F + 3, cz, 2, 'x', 'dark_oak_planks', 'dark_oak_fence', 'gold_block').set(56, F + 1, cz, 'dark_oak_fence')
    k.fill(62, F, cz - 2, 66, F, cz + 2, 'air').ladder(66, cz, 13, F, 'west').fill(67, 13, cz, 67, F, cz, 'dark_oak_planks').fill(61, F + 1, cz - 3, 61, F + 1, cz + 3, 'dark_oak_fence').fill(62, F + 1, cz - 3, 66, F + 1, cz - 3, 'dark_oak_fence').fill(62, F + 1, cz + 3, 66, F + 1, cz + 3, 'dark_oak_fence')
    for p in sorted(body):
        if p[1] in (11, 12) and k.empty(*p):
            k.set(*p, 'spruce_planks')
    for x in (54, 60, 74, 80):
        for z in range(cz - 6, cz + 7):
            for y in range(13, F):
                if (x, y, z) in body and k.empty(x, y, z) and abs(z - cz) > 3:
                    k.set(x, y, z, 'dark_oak_planks')
    k.crates(56, 13, cz - 4, 4, ('barrel[facing=up]', 'spruce_planks')).crates(70, 13, cz + 2, 5, ('barrel[facing=up]', 'hay_block[axis=x]', 'barrel[facing=east]')).bed(76, 13, cz - 3, 'east', 'white').bed(76, 13, cz + 3, 'east', 'red').set(79, 13, cz, 'smoker[facing=west,lit=true]').lamps(16, (58, cz), (72, cz), (78, cz)).set(83, 13, cz, 'white_wool')
    for i, x in enumerate((52, 64, 76, 86)):
        k.lamps(30, (x, cz + (3 if i % 2 else -3)), chain='iron_chain[axis=y]', most=12)

    # The cradle it lies in, and the slip that was lengthened, lengthened, lengthened.
    for x in (40, 54, 68, 82, 96):
        for z in range(5, 46):
            for y in range(0, 14):
                if x == 40 and abs(z - cz) > 12:
                    continue
                if bottle(x, y, z) > 0.2 and (math.hypot(y - cy, z - cz) < 20 or y < 4) and y < 12 - (3 if x == 40 else 0):
                    k.fill(x, y, z, x + 2, y, z, 'stripped_spruce_wood[axis=z]' if y % 4 else 'spruce_planks')
    for z in (12, 38):
        k.fill(36, 0, z - 1, 105, 1, z + 1, 'spruce_planks')
    k.fill(0, 0, 20, 40, 0, 30, OAK)
    for x in range(0, 40, 4):
        k.fill(x, 0, 19, x, 0, 31, 'dark_oak_planks')
    for z in (21, 29):
        k.fill(0, 1, z, 38, 1, z, 'stripped_spruce_log[axis=x]')
    # Up to the mouth by the trestle, in by the neck.
    k.fill(6, 17, 21, 13, 17, 29, OAK)
    for x in (6, 13):
        for z in (21, 29):
            k.fill(x, 1, z, x, 16, z, 'stripped_spruce_log[axis=y]')
    for y in (5, 11):
        k.line((6, y, 21), (13, y + 5, 21), 'stripped_spruce_log[axis=x]').line((6, y, 29), (13, y + 5, 29), 'stripped_spruce_log[axis=x]')
    k.fill(6, 18, 21, 13, 18, 21, 'oak_fence').fill(6, 18, 29, 9, 18, 29, 'oak_fence').fill(6, 18, 21, 6, 18, 29, 'oak_fence')
    k.fill(14, 17, cz - 3, 45, 17, cz + 3, 'spruce_planks')
    for x in range(14, 47):
        for z in range(cz - 5, cz + 6):
            if k.get(x, 17, z) == 'spruce_planks' and bottle(x, 17, z, 1.2) > 0:
                k.set(x, 17, z, 'white_stained_glass' if x < 17 else 'glass')
    k.air(12, 18, cz - 2, 16, 20, cz + 2)
    for i in range(6):
        k.fill(42 + i, 17 - i, cz - 1, 42 + i, 17 - i, cz + 1, 'spruce_stairs[facing=west]').air(42 + i, 18 - i, cz - 1, 42 + i, 21 - i, cz + 1)
    # A plank from the painted water to the side of the ship.
    k.fill(47, 12, cz - 1, 50, 12, cz + 1, 'spruce_planks').air(47, 13, cz - 1, 53, 15, cz + 1).fill(50, 13, cz - 2, 50, 16, cz - 2, 'dark_oak_planks').fill(50, 13, cz + 2, 50, 16, cz + 2, 'dark_oak_planks').fill(50, 16, cz - 2, 50, 16, cz + 2, 'dark_oak_planks')
    k.spiral(10, 32, 1, 17, 'oak_slab', 'stripped_spruce_log[axis=y]', r=2, turn=0.5).air(9, 18, 29, 11, 20, 29)
    k.set(8, 18, 23, 'barrel[facing=up]').set(8, 19, 23, LAMP)
    # The winch for the threads, the cork that nobody means to put back and the shed inside it.
    k.wheel(5, 5, 24, 4, 'z', 'dark_oak_planks', 'spruce_fence', 'iron_block', thick=1).wheel(5, 5, 26, 4, 'z', 'dark_oak_planks', 'spruce_fence', 'iron_block', thick=1).fill(4, 1, 23, 6, 4, 23, 'spruce_planks').fill(4, 1, 27, 6, 4, 27, 'spruce_planks').fill(4, 4, 25, 6, 6, 25, 'white_wool')
    k.solid((14, 0, 36, 32, 16, 49), lambda x, y, z: max(math.hypot(x - 23, z - 42.5) - 5.6 - y * 0.06, y - 13), [{'stripped_oak_wood[axis=y]': 3, 'oak_planks': 2, 'brown_mushroom_block': 2}, 'oak_planks'], 'air')
    k.air(22, 1, 36, 23, 3, 38).set(23, 1, 36, 'air').fill(20, 0, 40, 26, 0, 45, 'spruce_planks').set(19, 1, 41, 'barrel[facing=up]').set(19, 1, 42, 'barrel[facing=east]').set(19, 2, 41, LAMP).set(27, 1, 41, 'crafting_table').set(27, 1, 42, 'smithing_table').set(27, 1, 43, 'stonecutter[facing=west]').set(20, 1, 45, 'white_wool').set(21, 1, 46, 'red_wool')
    for x in range(17, 30):
        for z in range(37, 49):
            if math.hypot(x - 23, z - 42.5) < 4.4:
                k.set(x, 7, z, 'spruce_planks')
    k.ladder(25, 46, 1, 7, 'north', 'oak_planks').bed(21, 8, 42, 'west', 'cyan').set(20, 8, 43, 'barrel[facing=up]').set(20, 9, 43, LAMP).set(25, 8, 41, 'white_wool').lamps(5, (23, 42)).lamps(11, (23, 42))
    # Boats that went down the slip very well.
    hull(k, (30, 0, 9), 24, 17, 6, 5, 'stripped_oak_wood[axis=x]', roll=0, pitch=16, deck_at=1.2)
    hull(k, (12, 0, 10), -35, 11, 4.4, 4, {'light_blue_concrete': 3, 'white_concrete': 1}, pitch=-14, deck_at=1)
    for x, z in ((44, 47), (100, 8), (70, 46), (4, 40), (36, 34), (2, 14)):
        k.lamp(x, 1, z, 5, 'spruce_fence', foot='cobblestone_wall')
    shore(k, lambda x, z: max(abs(x - 53) / 54, abs(z - 25) / 26))
    k.stand(33, 1, 18, yaw=90, look='keelback')
    k.loot(48, F + 1, cz + 3, 'east').loot(26, 1, 40, 'west', kind='barrel').loot(82, 13, cz + 1, 'west', kind='barrel')
    k.note(17, 1, 33, 'Yard Book', 'Slip lengthened by six yards today. The boats go down it very well and then there is a great deal of sand.',
           'Foreman says the water is only out. We have been saying only out since the spring.', facing='south')
    k.note(52, F + 1, cz - 1, 'Last Order', 'One ship, in a bottle, so that it has some sea of its own. Masts to be raised by the customer.\nI have pulled the red thread twice. They stop half way, as if there was no wind to come.', facing='west')
    k.finish(ground=SAND)


# the end of the pier

TEAL, BRASS, IRON = 'oxidized_cut_copper', 'waxed_cut_copper', 'dark_prismarine'


def pier_end(c):
    k = Giant(c.build('lowtide_pier_end', (45, 68, 110), 'the pleasure pier, which was 120 yards long when the telescope was put on the end of it and is now rather more. It takes one coin and it still points at the place where the sea is'))
    cx, D, tz = 22, 12, 34
    # Its legs, with everything on them that used to live under water.
    piles = [(x, z) for z in range(53, 98, 11) for x in (15, 28)] + [(round(cx - 0.5 + 15 * math.cos(a)), round(tz + 15 * math.sin(a))) for a in [TAU * (i + 0.5) / 8 for i in range(8)]] + [(15, 28), (28, 28), (15, 40), (28, 40)]
    for x, z in piles:
        for y in range(0, D):
            low = y < 4 + 2 * grain(x * 3, y, z * 3)
            k.fill(x, y, z, x + 1, y, z + 1, ROCK if low else TEAL)
            if y < 3:
                for dx, dz in ((-1, 0), (-1, 1), (2, 0), (2, 1), (0, -1), (1, -1), (0, 2), (1, 2)):
                    if k.rng.random() < 0.8 - y * 0.3:
                        k.set(x + dx, y, z + dz, ROCK)
    for i, z in enumerate(range(53, 87, 11)):
        for x in (15, 29):
            k.line((x, 3, z + 1), (x, D - 1, z + 10), 'oxidized_copper').line((x, D - 1, z + 2), (x, 3, z + 11), 'oxidized_copper')
        k.line((16, 4, z), (28, D - 1, z), 'oxidized_copper').line((16, D - 1, z), (28, 4, z), 'oxidized_copper')
    # The boards.
    for z in range(50, 99):
        k.fill(14, D, z, 30, D, z, 'spruce_planks' if z % 5 else 'oak_planks').set(14, D, z, TEAL).set(30, D, z, TEAL)
    k.disc(cx, D, tz, 18.4, 'spruce_planks').disc(cx, D, tz, 18.4, TEAL, inner=17.3).disc(cx, D - 1, tz, 17.4, TEAL, inner=15.6)
    for z in range(int(tz - 17), tz + 18):
        for x in range(4, 41):
            if k.name(x, D, z) == 'spruce_planks' and (z % 5 == 0):
                k.set(x, D, z, 'oak_planks')

    def rail(x, z, post):
        if post:
            k.set(x, D + 1, z, TEAL).set(x, D + 2, z, 'oxidized_cut_copper_slab[type=bottom]')
        else:
            k.set(x, D + 1, z, 'iron_bars')

    def globe(x, z, h=5):
        k.set(x, D + 1, z, IRON).fill(x, D + 2, z, x, D + h, z, 'prismarine_wall').set(x, D + h + 1, z, 'sea_lantern').set(x, D + h + 2, z, 'oxidized_cut_copper_slab[type=bottom]')
    for z in range(53, 98):
        for x in (14, 30):
            rail(x, z, z % 6 == 0)
    for z in (56, 74, 92):
        globe(15, z)
        globe(29, z)
    for i in range(48):
        a = TAU * i / 48
        x, z = round(cx + 17.8 * math.cos(a)), round(tz + 17.8 * math.sin(a))
        if abs(x - cx) > 3 and not (z > tz + 12 and abs(x - cx) < 9):
            rail(x, z, i % 4 == 0)
    for a in (0.42, 1.05, 2.1, 2.73, 3.6, 5.8):
        globe(round(cx + 16 * math.cos(a)), round(tz + 16 * math.sin(a)))
    for z in (60, 84):
        k.bench(16, D + 1, z, 'east', 4).bench(28, D + 1, z + 3, 'west', 4)
    # Small ones for small coins, all along the rail, and every one of them turned the way the sea is.
    for x, z in ((15, 69), (29, 71), (15, 80), (29, 58), (6, 28), (38, 28), (5, 38), (39, 38)):
        k.set(x, D + 1, z, 'polished_blackstone_wall').set(x, D + 2, z, 'observer[facing=south]')
    # Boards are missing in two places. One is a jump or a beam, the other has a ladder in it.
    k.air(15, D, 64, 29, D, 67).fill(19, D, 64, 19, D, 67, 'dark_oak_planks').set(16, D, 64, 'spruce_slab[type=bottom]').set(24, D, 67, 'spruce_slab[type=bottom]').set(27, D, 64, 'oak_slab[type=bottom]')
    for x, z in ((17, 65), (22, 66), (25, 64), (26, 67)):
        k.set(x, 1, z, 'spruce_slab[type=bottom]')
    # Under the boards somebody hung a floor from chains, with a line down to where the fish were.
    k.fill(18, 6, 76, 26, 6, 86, 'oak_planks').fill(18, 7, 76, 26, 7, 76, 'oak_fence').fill(18, 7, 76, 18, 7, 86, 'oak_fence').fill(26, 7, 76, 26, 7, 82, 'oak_fence')
    for x in (18, 26):
        for z in (76, 86):
            k.fill(x, 7, z, x, D - 1, z, CHAIN)
    k.air(23, D, 81, 25, D, 83).fill(23, 6, 84, 25, D, 84, 'dark_oak_planks').ladder(24, 83, 7, D, 'north').fill(22, D + 1, 80, 22, D + 1, 84, 'oak_fence').fill(23, D + 1, 84, 26, D + 1, 84, 'oak_fence').fill(26, D + 1, 80, 26, D + 1, 83, 'oak_fence')
    k.bed(19, 7, 84, 'north', 'light_blue').set(19, 7, 86, 'barrel[facing=up]').set(19, 8, 86, LAMP).set(20, 7, 86, 'smoker[facing=north,lit=true]').lamps(9, (22, 79), (24, 85))
    k.ladder(27, 87, 1, 6, 'north', 'dark_oak_planks').fill(25, 6, 85, 27, 6, 86, 'oak_planks').set(27, 6, 86, 'air').ladder(27, 86, 1, 6, 'north', 'dark_oak_planks').fill(27, 1, 87, 27, 6, 87, 'dark_oak_planks')
    for x, z, y in ((20, 75, 2), (24, 75, 1), (17, 80, 3)):
        k.set(x, 6, z, 'spruce_fence').fill(x, y, z, x, 5, z, CHAIN)
    k.set(24, 1, 75, 'cauldron')
    # Up from the sand, under the name of what one had come to see.
    k.flight(17, 1, 109, 'north', 12, 11, 'spruce_stairs', under='spruce_planks')
    for x in (4, 39):
        for y in range(0, 28):
            k.fill(x, y, 100, x + 1, y, 101, ROCK if y < 3 else TEAL)
        k.set(x, 28, 100, 'sea_lantern').set(x + 1, 28, 100, 'sea_lantern').set(x, 28, 101, 'sea_lantern').set(x + 1, 28, 101, 'sea_lantern').fill(x, 29, 100, x + 1, 29, 101, 'oxidized_cut_copper_slab[type=bottom]')
    k.fill(6, 19, 100, 38, 27, 100, 'white_concrete').fill(6, 19, 100, 38, 19, 101, 'red_concrete').fill(6, 27, 100, 38, 27, 101, 'red_concrete')
    for x in range(7, 38, 3):
        k.set(x, 19, 101, 'shroomlight').set(x, 27, 101, 'shroomlight')
    k.print_('THE SEA', cx, 21, 101, 'south', 'blue_concrete')
    # The ticket window, which is shut, and the turnstile, which is not.
    k.fill(24, D + 1, 94, 28, D + 4, 97, 'white_concrete').air(25, D + 1, 95, 27, D + 3, 96).fill(23, D + 5, 93, 29, D + 5, 98, 'red_concrete').fill(24, D + 6, 94, 28, D + 6, 97, 'white_concrete').fill(25, D + 7, 95, 27, D + 7, 96, 'red_concrete').fill(24, D + 2, 95, 24, D + 3, 96, 'iron_bars').door(26, D + 1, 94, 'north', 'spruce_door').set(25, D + 1, 96, 'barrel[facing=up]').set(27, D + 1, 96, 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_2_occupied=true,slot_4_occupied=true]').set(25, D + 2, 96, LAMP)
    for x in (15, 20):
        k.fill(x, D + 1, 95, x, D + 2, 95, TEAL)
    k.set(16, D + 2, 95, 'iron_bars').set(19, D + 2, 95, 'iron_bars')

    # The telescope. Its tube leans up a little and looks north.
    def ay(z):
        return 47 + (tz - z) * 0.25
    fat = [(1, 9.2), (5, 9.2), (5.6, 8.3), (22, 8.1), (22.6, 6.6), (43, 6.3), (43.6, 5.2), (56, 5.0), (57, 5.6), (62, 6.2)]

    def tube(x, y, z):
        return math.hypot(x - cx, (y - ay(z)) * 0.97) - lerp(fat, z)

    def floor(z):
        return 43 + (0.25 * (32 - z) if z < 32 else 0.25 * (36 - z) if z > 36 else 0)

    def brass(x, y, z):
        if z in (4, 5, 21, 22, 23, 42, 43, 44, 56, 57, 62):
            return 'gold_block' if z in (5, 22, 43, 57) else 'raw_gold_block'
        g = grain(x, y, z, 0.7)
        return 'weathered_cut_copper' if y < ay(z) - 3 and g > 0.25 else 'exposed_cut_copper' if g > 0.6 else BRASS
    # Its foot: the box the coin goes in, a collar, a column and the fork it swings in.
    k.fill(13, D + 1, 25, 31, D + 10, 43, {'dark_prismarine': 6, 'prismarine_bricks': 1}).air(15, D + 1, 27, 29, D + 9, 41)
    for x, z in ((13, 25), (31, 25), (13, 43), (31, 43)):
        k.air(x, D + 1, z, x, D + 10, z)
    k.fill(13, D + 1, 26, 31, D + 1, 42, 'polished_blackstone_bricks').fill(14, D + 1, 25, 30, D + 1, 43, 'polished_blackstone_bricks').fill(15, D + 1, 27, 29, D + 1, 41, 'air')
    for y, r in ((D + 10, 0), (D + 11, 1), (D + 12, 2), (D + 13, 3), (D + 14, 4)):
        k.fill(13 + r, y, 26 + r, 31 - r, y, 42 - r, 'oxidized_cut_copper' if r % 2 else IRON).fill(14 + r, y, 25 + r, 30 - r, y, 43 - r, 'oxidized_cut_copper' if r % 2 else IRON)
    k.solid((14, D + 10, 26, 30, 41, 42), lambda x, y, z: math.hypot(x - cx, z - tz) - 4.8 - (1.0 if y in (30, 36) else 0), [lambda x, y, z: 'gold_block' if y in (30, 36) else IRON], 'air')
    k.solid((10, 34, 30, 34, 54, 38), lambda x, y, z: max(abs(math.hypot(x - cx, min(0, y - 47)) - 8.6) - 1.7, y - 52, abs(z - tz) - 2.6), [IRON], IRON)
    for x in (11, 33):
        k.solid((x - 1, 42, 29, x + 1, 52, 39), lambda px, y, z: math.hypot(y - 47, z - tz) - 3.8, ['gold_block'], 'gold_block')
    for p in sorted(cells((12, 30, 1, 32, 66, 63), lambda x, y, z: tube(x, y, z) <= 0)):
        x, y, z = p
        if tube(x, y, z) > -1.55:
            k.set(*p, brass(*p))
        elif z in (6, 60):
            k.set(*p, 'light_blue_stained_glass' if tube(x, y, z) > -2.6 or math.hypot(x - cx + 2.6, y - ay(z) - 2.6) < 1.6 and z == 6 else 'glass')
        elif z > 1:
            k.set(*p, 'air')
        f = floor(z)
        if tube(x, y, z) <= -1.0 and y <= f and 6 < z < 60:
            k.set(*p, 'dark_oak_planks')
        if tube(x, y, z) <= -1.55 and y == math.floor(f) + 1 and f - math.floor(f) >= 0.5 and 6 < z < 60:
            k.set(*p, 'dark_oak_slab[type=bottom]')
    # A wall between two draws of it, with a round hole to walk through.
    for z in (22, 43):
        for x in range(12, 33):
            for y in range(34, 62):
                if tube(x, y, z) <= -1.5 and y > floor(z) and math.hypot(x - cx, y - floor(z) - 2.4) > 2.9 - (1.2 if y < floor(z) + 1 else 0):
                    k.set(x, y, z, BRASS)
    # Up the column, through the fork and in.
    k.spiral(cx, tz, D + 1, 43, 'dark_oak_slab', 'stripped_dark_oak_log[axis=y]', r=2, turn=0.5)
    k.lamps(D + 8, (17, 29), (27, 29), (17, 39), (27, 39))
    for y in (20, 28, 36):
        k.set(cx + 3, y, tz, 'light[level=12]')
    # Coin in the slot, half in. The flap where it comes back is the door.
    k.solid((22, 14, 39, 22, 26, 49), lambda x, y, z: math.hypot(y - (D + 7.5), z - 44) - 3.6, [lambda x, y, z: 'raw_gold_block' if 1.1 < math.hypot(y - (D + 7.5), z - 44) < 2.2 else 'gold_block'], 'gold_block')
    k.fill(20, D + 3, 43, 21, D + 10, 43, 'polished_blackstone').fill(23, D + 3, 43, 24, D + 10, 43, 'polished_blackstone').fill(20, D + 11, 43, 24, D + 11, 43, 'gold_block')
    k.air(21, D + 1, 43, 23, D + 3, 43).air(21, D + 1, 41, 23, D + 9, 42).fill(20, D + 4, 43, 24, D + 4, 43, 'gold_block')
    k.fill(22, D + 5, 41, 22, D + 9, 42, 'gold_block')
    k.air(21, D + 1, 25, 23, D + 3, 25).fill(20, D + 1, 25, 20, D + 4, 25, 'gold_block').fill(24, D + 1, 25, 24, D + 4, 25, 'gold_block').fill(21, D + 4, 25, 23, D + 4, 25, 'gold_block')
    # What was in the box: coins, and what people left behind when they had to run after the water.
    for x, z, r, h in ((26, 30, 2.3, 3), (18, 31, 2.0, 1), (27, 37, 1.7, 2)):
        for i in range(h):
            k.disc(x + (i % 2) * 0.6, D + 1 + i, z, r, 'gold_block').disc(x + (i % 2) * 0.6, D + 1 + i, z, r - 1.2, 'raw_gold_block')
    k.shelves(16, D + 1, 41, 'north', 3, 3).set(15, D + 1, 36, 'barrel[facing=east]').set(15, D + 1, 37, 'barrel[facing=up]').set(15, D + 2, 37, 'red_wool')
    # Eyepiece end: the seat of the one who goes on looking.
    def at(z):
        f = floor(z)
        return math.floor(f) + (2 if f - math.floor(f) >= 0.5 else 1)
    k.chair(22, at(57), 57, 'south', 'dark_oak_stairs').set(20, at(57), 57, 'barrel[facing=up]').set(20, at(57) + 1, 57, LAMP).bed(24, at(52), 52, 'north', 'red')
    k.lamps(round(ay(48)) + 2, (cx, 48)).lamps(round(ay(54)) + 2, (cx, 54))
    # The works: what counts the two minutes, wound by hand since.
    k.wheel(17, 49, 38, 3, 'x', 'gold_block', 'raw_gold_block', 'iron_block', teeth=0).wheel(27, 50, 27, 3, 'x', 'raw_gold_block', 'gold_block', 'iron_block').wheel(17, 51, 27, 2, 'x', 'gold_block', 'gold_block', 'iron_block')
    k.set(18, at(39), 39, 'barrel[facing=up]').set(26, at(39), 39, 'loom[facing=west]').lamps(round(ay(27)) + 3, (cx, 27)).lamps(round(ay(40)) + 3, (cx, 40))
    # Behind the large glass, the best seat there is. The ladder goes out on top of the tube to the little one that helps you find things.
    k.lamps(round(ay(18)) + 4, (18, 18), (26, 18)).lamps(round(ay(10)) + 4, (17, 10), (27, 10))
    k.fill(20, at(8) - 1, 7, 24, at(8) - 1, 8, 'gold_block').bench(17, at(12), 12, 'north', 3, 'dark_oak_stairs').bench(25, at(12), 12, 'north', 3, 'dark_oak_stairs')

    def small(x, y, z):
        return math.hypot(x - cx, (y - ay(z) - 9.6) * 0.97) - (3.7 if z < 31 or z > 51 else 3.2)
    for p in sorted(cells((18, 46, 27, 26, 64, 54), lambda x, y, z: small(x, y, z) <= 0)):
        x, y, z = p
        if small(x, y, z) > -1.35:
            k.set(*p, 'gold_block' if z in (27, 54) else 'raw_gold_block' if z in (31, 51) else brass(x, y, 30))
        elif z == 28:
            k.set(*p, 'glass')
        else:
            k.set(*p, 'air')
        if small(x, y, z) <= -1.0 and y <= ay(z) + 7.6 and 28 < z < 54:
            k.set(*p, 'dark_oak_planks')
    for z in (33, 34, 48, 49):
        for y in range(48, 58):
            for x in range(20, 25):
                if tube(x, y, z) > -0.4 and small(x, y, z) > -0.4 and y < ay(z) + 9:
                    k.set(x, y, z, 'raw_gold_block')
    y0 = at(39)
    top = math.floor(ay(39) + 7.6)
    k.air(22, y0, 39, 22, top, 39).fill(22, y0, 40, 22, top, 40, 'dark_oak_planks').ladder(22, 39, y0, top, 'north', 'dark_oak_planks')
    k.set(21, math.floor(ay(31) + 7.6) + 1, 30, 'barrel[facing=up]').set(23, math.floor(ay(31) + 7.6) + 1, 30, LAMP)
    # Down on the far side to the steps where the boats came in, and the one boat that did not notice.
    k.flight(25, 1, 4, 'south', 12, 7, 'spruce_stairs', under='spruce_planks')
    hull(k, (36, 0, 9), 70, 15, 5.6, 4, {'white_concrete': 3, 'light_blue_concrete': 1}, pitch=5, roll=12, deck_at=1)
    shore(k, lambda x, z: max(abs(x - 22) / 23, abs(z - 54.5) / 55.5))
    k.loot(22, at(8), 8, 'south').loot(25, 7, 77, 'south', kind='barrel').loot(28, D + 1, 40, 'west', kind='barrel')
    k.note(26, D + 1, 92, 'Notice to Visitors', 'The pier is 340 yards. It was 120. We will not be adding to this notice.',
           'The benches face the way the sea is. Please do not sit with your back to it.', facing='north')
    k.note(20, at(51), 51, 'Out of Sea', 'I put a coin in when it was a small way off and I could still see it. One coin is two minutes.',
           'I have used all of mine and all of theirs. It is there. It is only the glass that is too small. I am having a larger one made.', facing='north')
    k.finish(ground=SAND)


# the hole the sea went down

CHROME = {'iron_block': 5, 'smooth_quartz': 1}


def sea_hollow(c):
    k = Giant(c.build('lowtide_sea_hollow', (103, 52, 103), 'the thin point: the sea, or the hole it left, since the next copy on the line was made out of the sea that went. It has a grate, a plug on a chain and a tap, and nobody will say who pulled it'))
    C = 51

    def high(x, z):
        """The top of the sand: a dam of it all round and inside a funnel that turns."""
        d, a = math.hypot(x - C, z - C), math.atan2(z - C, x - C)
        if d <= 12.4:
            return 0
        if d < 35:
            t = (d - 12.4) / 22.6
            return 1 + 11 * t ** 0.9 + 0.75 * math.sin(3 * a + d * 0.42) * math.sin(math.pi * t)
        if d <= 40:
            return 12
        return 12 * max(0.0, 1 - (d - 40) / 11) + 0.6 * grain(x, 3, z)
    for x in range(103):
        for z in range(103):
            d, a = math.hypot(x - C, z - C), math.atan2(z - C, x - C)
            if d > 51.2 + 1.2 * grain(x, 9, z):
                continue
            h = max(0, round(high(x, z)))
            swirl = (3 * a + d * 0.42) % TAU
            top = 'calcite' if 13 < d < 35 and swirl < 0.75 else 'sandstone' if 13 < d < 35 and swirl < 1.5 else POOL if 13 < d < 35 and 3.6 < swirl < 4.7 else SAND
            k.fill(x, 0, z, x, h, z, SAND).set(x, h, z, top)
            if d <= 10.4:
                k.set(x, 0, z, 'iron_block' if min(abs(x - C), abs(z - C)) < 1 or 4.6 < d < 5.6 or d > 9.4 else 'black_concrete')
            elif d <= 12.4:
                k.set(x, 0, z, 'iron_block').set(x, 1, z, 'smooth_quartz' if (a * 4) % TAU < 1 else 'iron_block')
    # Ways up the outside and a rail, as was decided at the meeting.
    k.flight(0, 1, 49, 'east', 12, 5, 'sandstone_stairs', under='sandstone').flight(49, 1, 102, 'north', 12, 5, 'sandstone_stairs', under='sandstone')
    for i in range(132):
        a = TAU * i / 132
        if 2.15 < a < 2.6 or abs(a - TAU * 0.75) < 0.34:
            continue
        x, z = round(C + 34.6 * math.cos(a)), round(C + 34.6 * math.sin(a))
        y = max(q for q in range(16) if not k.empty(x, q, z)) + 1
        if y > 14:
            continue
        k.set(x, y, z, 'spruce_fence' if i % 6 else 'stripped_spruce_log[axis=y]')
        if i % 12 == 0:
            k.set(x, y + 1, z, LAMP)

    # the tap
    tz, top, R = 13, 34, 10

    def spout(x, y, z):
        """How far outside the middle of the pipe: a column, a bend and an end that looks down."""
        if y <= top:
            here = math.hypot(x - C, z - tz) if z < tz + R else math.hypot(x - C, z - tz - 2 * R)
            return here if z < tz + R or y >= 31 else 99
        return math.hypot(math.hypot(z - tz - R, y - top) - R, x - C)

    def chrome(x, y, z, mid=C):
        return 'smooth_quartz' if x < mid - 1 and grain(x, y * 0.4, z) > -0.2 else 'light_gray_concrete' if x > mid + 2 else 'iron_block'
    k.solid((41, 8, 3, 61, 16, 24), lambda x, y, z: math.hypot(x - C, z - tz) - lerp([(8, 9), (13, 9), (14, 8), (16, 5.4)], y), [chrome], 'iron_block')
    body = cells((45, 12, 7, 57, 50, 39), lambda x, y, z: spout(x, y, z) <= 5.2)
    for p in body:
        k.set(*p, 'air' if spout(*p) < 3.7 else chrome(*p))
    for y in (18, 31):
        for p in cells((44, y, 6, 58, y + 1, 40), lambda x, yy, z: 3.7 <= spout(x, yy, z) <= 6):
            if y == 18 or p[2] > 24:
                k.set(*p, 'smooth_quartz')
    for p in sorted(body):
        x, y, z = p
        if spout(*p) < 3.7 and z > tz + 1 and y <= (40 if 20 <= z <= 26 else 39) and y > top + 2:
            k.set(*p, 'smooth_quartz' if y == (40 if 20 <= z <= 26 else 39) else 'iron_block')
    k.fill(C - 3, 12, tz - 3, C + 3, 12, tz + 3, 'smooth_quartz').air(C - 9, 13, tz - 1, C - 3, 15, tz + 1).air(C + 3, 13, tz - 1, C + 9, 15, tz + 1)
    k.spiral(C, tz, 13, 39, 'polished_diorite_slab', 'quartz_pillar[axis=y]', r=2, turn=0.5)
    for y in (17, 24, 31):
        k.set(C, y, tz, 'sea_lantern')
    k.lamps(45, (C - 1, 18), (C + 1, 23), (C - 1, 28))
    # Round windows, that a drop would have made.
    for z in (18, 23, 28):
        for x in range(C - 6, C + 7):
            for y in range(39, 49):
                if 3.7 <= spout(x, y, z) <= 5.2 and abs(x - C) > 3 and math.hypot(y - (43 if z != 23 else 44), 0) < 1.6:
                    k.set(x, y, z, 'light_blue_stained_glass')
    # The two handles, one blue and one red. Neither of them turns.
    for x, colour in ((C - 17, 'red_concrete'), (C + 17, 'light_blue_concrete')):
        z = 17
        k.solid((x - 6, 8, z - 6, x + 6, 26, z + 6), lambda px, y, pz: math.hypot(px - x, pz - z) - lerp([(8, 5.4), (12, 5), (14, 3.2), (21, 2.6), (22, 3.4), (26, 3.4)], y), [lambda px, y, pz, x=x: chrome(px, y, pz, x)], 'iron_block')
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k.lump((x - 9, 20, z - 9, x + 9, 28, z + 9), lambda px, y, pz: min(rod((px, y, pz), (x, 24, z), (x + dx * 7, 24, z + dz * 7), 1.5), math.dist((px, y, pz), (x + dx * 7, 24, z + dz * 7)) - 2.2), lambda px, y, pz, x=x: chrome(px, y, pz, x))
        k.disc(x, 27, z, 2.6, colour).disc(x, 28, z, 1.6, colour)
    # The last drop. It has hung there since a quarter past four, with a floor in it.
    drop = [(20.4, 1.2), (21, 2.6), (22, 3.7), (24, 4.5), (26, 4.2), (28, 3.6), (31, 3.6)]
    dz = tz + 2 * R
    for p in cells((C - 5, 20, dz - 5, C + 5, 31, dz + 5), lambda x, y, z: math.hypot(x - C, z - dz) <= lerp(drop, y)):
        r = math.hypot(p[0] - C, p[2] - dz)
        k.set(*p, 'light_blue_stained_glass' if p[1] < 22 or r > lerp(drop, p[1]) - 1.15 else 'air')
    k.disc(C, 22, dz, 2.8, 'light_blue_concrete').disc(C, 22, dz, 1.2, 'sea_lantern')
    k.fill(C, 23, dz, C, 39, dz, 'light_blue_stained_glass').air(C, 32, dz - 1, C, 41, dz - 1).ladder(C, dz - 1, 23, 39, 'north').set(C, 40, dz, 'light_blue_stained_glass').set(C, 41, dz, 'sea_lantern')
    k.set(C - 2, 26, dz, 'light[level=12]').set(C + 1, 33, dz + 1, 'light[level=12]')

    # the plug, stood on the edge of the dam by somebody who means to put it back
    pa = 0.72
    o = (C + 38 * math.cos(pa), 21.4, C + 38 * math.sin(pa))
    A = (math.cos(pa) * 0.966, 0.259, math.sin(pa) * 0.966)

    def plug(x, y, z):
        q = (x - o[0], y - o[1], z - o[2])
        t = sum(q[i] * A[i] for i in range(3))
        return t, math.sqrt(max(0.0, sum(v * v for v in q) - t * t))

    def rubber(x, y, z):
        t, r = plug(x, y, z)
        return max(r - lerp([(-3.6, 9.3), (-2.4, 9.8), (-1.6, 9.0), (3.8, 8.2)], t), abs(t) - 3.7)
    inside_ = k.solid((62, 10, 60, 96, 33, 92), rubber, [lambda x, y, z: 'gray_concrete' if -2.9 < plug(x, y, z)[0] < -1.6 or plug(x, y, z)[0] < -2.4 and 5.4 < plug(x, y, z)[1] < 6.5 or plug(x, y, z)[0] > 2.4 and 4 < plug(x, y, z)[1] < 5 else 'black_concrete'], 'air')
    for p in sorted(inside_):
        if k.empty(*p) and (p[1] in (12, 19)):
            k.set(*p, 'dark_oak_planks')
        elif k.empty(*p) and p[1] < 12:
            k.set(*p, 'black_concrete')
    mid = [o[i] - A[i] * 4.4 for i in range(3)]
    k.lump((66, 14, 62, 82, 30, 80), lambda x, y, z: math.hypot(math.hypot(plug(x, y, z)[1], 0) - 2.6, plug(x, y, z)[0] + 5) - 0.95, 'iron_block')
    # In by the edge, up by a ladder. It is dry in there. It is meant to be.
    for p in sorted(cells((60, 13, 58, 84, 16, 84), lambda x, y, z: -5 < plug(x, y, z)[0] < 0)):
        q = (p[0] - o[0]) * -math.sin(pa) + (p[2] - o[2]) * math.cos(pa)
        if abs(q) < 1.6 and p[1] < 16:
            k.set(*p, 'air')
    k.set(80, 13, 80, 'air')
    along = [(-math.sin(pa) * v + o[0], math.cos(pa) * v + o[2]) for v in range(-6, 7)]
    lx, lz = round(along[1][0]), round(along[1][1])
    k.fill(lx, 13, lz - 1, lx, 19, lz - 1, 'dark_oak_planks').air(lx, 13, lz, lx, 20, lz).ladder(lx, lz, 13, 19, 'south')
    bx, bz = round(along[9][0]), round(along[9][1])
    k.bed(bx, 13, bz, 'north', 'black').set(bx + 1, 13, bz + 1, 'barrel[facing=up]')
    hx, hz = round(along[7][0]), round(along[7][1])
    k.set(hx, 20, hz, 'cartography_table').set(hx - 1, 20, hz + 1, LAMP)
    k.lamps(17, (round(o[0]), round(o[2]))).lamps(26, (round(along[4][0]), round(along[4][1])), (round(along[8][0]), round(along[8][1])))
    # Its chain of beads goes round by the rim to the foot of the tap.
    beads = [mid, (mid[0] - 3, 17, mid[2] - 6)] + [(C + 38.6 * math.cos(a), 13.4, C + 38.6 * math.sin(a)) for a in [0.36 - i * 0.12 for i in range(14)]] + [(C + 9, 14, tz + 1)]
    path = smooth(beads, 14)
    gone, last = 0.0, path[0]
    for q in path[1:]:
        gone += math.dist(q, last)
        last = q
        k.soft(round(q[0]), round(q[1]), round(q[2]), 'light_gray_concrete')
        if gone > 4.2:
            gone = 0.0
            k.ball(q[0], q[1], q[2], 1.35, 'iron_block')

    # what went round and round and did not go down
    for a, r, long, beam, skin, turn, roll in ((2.38, 27, 25, 8, {'red_terracotta': 4, 'red_concrete': 1}, 1.0, 14), (1.4, 26, 13, 5, {'light_blue_concrete': 3, 'white_concrete': 1}, 1.2, -18), (0.55, 24, 15, 5.6, 'stripped_oak_wood[axis=x]', 0.9, 24), (5.45, 28, 10, 4.4, {'white_concrete': 3, 'yellow_concrete': 1}, 1.3, 9)):
        x, z = C + r * math.cos(a), C + r * math.sin(a)
        y = high(x, z) - 1
        yaw = math.degrees(a) + 90 * turn
        hull(k, (x, y, z), yaw, long, beam, beam * 0.62, skin, roll=roll, pitch=-9, deck_at=beam * 0.3)
    a = 2.38
    x, z = round(C + 28 * math.cos(a)), round(C + 28 * math.sin(a))
    k.fill(x - 3, 9, z - 3, x + 3, 9, z + 3, 'spruce_planks')
    k.fill(x - 3, 10, z - 3, x + 3, 13, z + 3, 'white_concrete').air(x - 2, 10, z - 2, x + 2, 12, z + 2).fill(x - 3, 14, z - 3, x + 3, 14, z + 3, 'red_concrete').air(x + 3, 10, z - 1, x + 3, 11, z).fill(x - 1, 12, z - 3, x + 1, 12, z - 3, 'glass_pane').fill(x - 1, 12, z + 3, x + 1, 12, z + 3, 'glass_pane').fill(x + 3, 12, z - 2, x + 3, 12, z + 2, 'glass_pane')
    k.fill(x + 4, 9, z - 1, x + 5, 9, z, 'spruce_planks').set(x - 2, 10, z - 2, 'barrel[facing=up]').set(x - 2, 11, z - 2, LAMP).bed(x - 2, 10, z + 1, 'south', 'red')
    # A fish that was longer than the hole was wide.
    for i in range(22):
        t = i / 21
        a = 3.45 + t * 0.62
        r = 30 - t * 7
        x, z = C + r * math.cos(a), C + r * math.sin(a)
        y = high(x, z) + 1
        k.set(round(x), round(y), round(z), 'bone_block[axis=x]').set(round(x), round(y + 1), round(z), 'bone_block[axis=x]')
        w = 4.2 * math.sin(math.pi * min(1, t * 1.15 + 0.12)) if t < 0.86 else (t - 0.8) * 26
        if i % 2 == 0 or t > 0.86:
            for u in (-1, 1):
                for v in range(1, int(max(0, w)) + 1):
                    px, pz = round(x + u * v * math.cos(a)), round(z + u * v * math.sin(a))
                    k.set(px, round(high(px, pz) + 1 + (1.6 if 1 < v < w - 0.5 and t < 0.86 else 0)), pz, 'bone_block[axis=z]')
    for a in (1.2, 1.9, 3.0, 5.2):
        x, z = round(C + 37 * math.cos(a)), round(C + 37 * math.sin(a))
        way = 'west' if math.cos(a) > 0.7 else 'east' if math.cos(a) < -0.7 else 'north' if math.sin(a) > 0 else 'south'
        k.chair(x, 13, z, way).lamp(x + 1, 13, z + 1, 4, 'spruce_fence', foot='spruce_fence')
    seed(k, 'shells')
    for i in range(260):
        x, z = k.rng.randrange(103), k.rng.randrange(103)
        d = math.hypot(x - C, z - C)
        if 14 < d < 50:
            y = round(high(x, z))
            if k.name(x, y, z) == 'wet_sand' and k.empty(x, y + 1, z) and k.get(x, y + 1, z) != 'air':
                k.set(x, y + 1, z, ['dead_brain_coral_fan[waterlogged=false]', 'dead_horn_coral_fan[waterlogged=false]', 'moss_carpet'][i % 3])
    k.zone('thin', C - 9, 1, C - 9, C + 9, 7, C + 9)
    k.loot(C, 23, dz + 2, 'north').loot(hx, 20, hz - 2, 'west', kind='barrel')
    k.note(C + 4, 13, C + 36, 'Survey of the Sea', 'We measured the sea at last. It is exactly the size of this hole. It was never anywhere else.',
           'Whatever took it took the water, the ships on the bottom and the sound. It left the shape. We have put up a rail.', facing='north')
    k.note(C - 2, 40, 17, 'About the Tap', 'It is off. We have looked at it from both ends and it is as far off as it goes.',
           'One drop is still to come. We go and see it on Fridays. It is the largest piece of the sea that there is.', facing='south')
    k.finish(ground=SAND)


# the wave that stayed

def last_wave(c):
    k = Giant(c.build('lowtide_last_wave', (96, 60, 88), 'Subject: one tide, going out. The wave that stayed behind when the rest of the water went, held at the height of a wave by nothing at all. It still has in it what it had in it at a quarter past four'))
    SKY, DEEP, CLEAR, FOAM = 'light_blue_concrete', 'lapis_block', 'light_blue_stained_glass', {'snow_block': 3, 'white_concrete': 2}

    def at(x):
        """The wave where it is cut at x: the middle of its curl, how wide that is, how large it all is and how far over it has come."""
        s = x / 95
        e = lerp([(0, 0.26), (0.06, 0.48), (0.2, 0.84), (0.4, 1), (0.7, 1.06), (0.88, 1.02), (1, 0.7)], s)
        R = 15.6 * e
        return 46 + 3 * math.sin(s * 5.6), R + 1.5, R, e, lerp([(0, 70), (0.12, 38), (0.3, 8), (0.55, -8), (0.85, -4), (1, 46)], s)

    def back(z, zb, t):
        u = (z - 3) / (zb - 3)
        return t * u ** 1.06 if u > 0 else -1

    def wave(x, y, z):
        """Whether there is water, and where on the curl: its angle, how far out and how thick it is there."""
        zb, yb, R, e, tip = at(x)
        r = math.hypot(z - zb, y - yb)
        a = math.degrees(math.atan2(y - yb, z - zb))
        a = a + 360 if a < -90 else a
        thick = max(0.9, lerp([(tip, 0.9), (tip + 30, 3.2 * e), (max(90, tip + 40), 6.4 * e), (181, 12 * e)], a)) if a > tip else 0
        ripple = 0.5 * math.sin(x * 0.9 + a * 0.05)
        full = r >= R and (tip <= a <= 181 and r <= R + thick + ripple or z < zb and y <= back(z, zb, yb + R + 6 * e) + ripple * 0.6)
        return full, a, r - R, thick, tip

    def paint(x, y, z, a, out, thick, tip):
        if a < tip + 9 + 7 * math.sin(x * 1.25) or out > thick - 1.3 and 52 < a < 118 and grain(x, 0, z, 1.4) > -0.25:
            return FOAM
        b = (x + 6 * math.sin(math.radians(a) * 1.4) + 1.5 * math.sin(a * 0.06)) % 9
        if out < 2.4 and 4.2 <= b < 5.6 and a < 235:
            return CLEAR if out < 1.2 else 'sea_lantern' if (y + x // 9) % 3 == 0 else 'blue_ice'
        return DEEP if b < 3.2 else 'cyan_concrete' if b < 4.2 else CLEAR if b < 5.6 and a < 150 else SKY if b < 8 else 'blue_ice' if out < 1.2 and a < 190 else 'light_blue_wool'
    wet = set()
    for x in range(96):
        for z in range(2, 74):
            for y in range(1, 57):
                full, a, out, thick, tip = wave(x, y, z)
                if full:
                    wet.add((x, y, z))
                    k.set(x, y, z, paint(x, y, z, a, out, thick, tip))
    # The lip ends in fingers, and where the first of it has come down there is a heap of foam that has not got any smaller.
    seed(k, 'foam')
    for x in range(8, 92, 4):
        zb, yb, R, e, tip = at(x)
        a = math.radians(tip)
        q = [zb + (R + 1) * math.cos(a), yb + (R + 1) * math.sin(a)]
        for i in range(4):
            k.ball(x + math.sin(i + x) * 0.8, q[1], q[0], 1.75 - i * 0.3, 'snow_block' if i % 2 else 'white_concrete')
            q = [q[0] - 0.3 + 0.8 * math.sin(x), q[1] - 1.4]
    for i in range(64):
        x = 31 * k.rng.random() ** 1.5
        zb, yb, R, e, tip = at(x)
        w = k.rng.uniform(1.4, 3.6) * (1 - x / 48)
        k.ball(x, k.rng.uniform(0, 5) * (1 - x / 34), zb + k.rng.uniform(-8, 10) + x * 0.45, w, 'snow_block' if i % 2 else 'white_concrete')

    # what is in it: a stretch of beach on a good day, dry
    def inner(y, x):
        zb, yb, R, e, tip = at(x)
        return zb - math.sqrt(max(0, R * R - (y - yb) ** 2))

    def outer(y, x):
        zb, yb, R, e, tip = at(x)
        return 3 + (zb - 3) * (y / (yb + R + 6 * e)) ** (1 / 1.06)
    hall = set()
    for x in range(20, 55):
        for y in range(3, 18):
            for z in range(4, 46):
                if outer(y, x) + 2.6 < z < inner(y, x) - 2.2 and (x - 37) ** 2 / 17.5 ** 2 + ((y - 3) / 15) ** 2 < 1:
                    k.set(x, y, z, 'air')
                    hall.add((x, y, z))
    for x, y, z in sorted(hall):
        if y == 3:
            k.set(x, 2, z, 'smooth_sandstone' if (x + z) % 7 else 'cut_sandstone')
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)):
            q = (x + d[0], y + d[1], z + d[2])
            if q not in hall and q in wet:
                k.set(*q, 'sea_lantern' if (q[0] * 7 + q[1] * 13 + q[2] * 5) % 53 == 0 else CLEAR if y > 6 else SKY)
    for x in range(21, 54):
        for y in range(3, 14):
            z = math.floor(inner(y, x))
            if (x // 5) % 2:
                for q in range(z - 3, z + 2):
                    if (x, y, q) in wet and (x, y, q) not in hall and any((x, y, w) in hall for w in range(q - 4, q)):
                        k.set(x, y, q, 'glass')

    def shade(x, y, z, a, b):
        k.fill(x, y, z, x, y + 3, z, 'birch_fence')
        for i in range(-2, 3):
            for j in range(-2, 3):
                if abs(i) + abs(j) < 4:
                    k.soft(x + i, y + 4, z + j, a if (i + 6) % 2 else b)
        k.fill(x - 1, y + 5, z, x + 1, y + 5, z, a).fill(x, y + 5, z - 1, x, y + 5, z + 1, a)
    shade(30, 3, 21, 'red_wool', 'white_wool')
    shade(44, 3, 26, 'yellow_wool', 'white_wool')
    for x, z, colour in ((28, 23, 'red'), (32, 23, 'white'), (42, 23, 'yellow'), (46, 23, 'cyan'), (36, 17, 'lime')):
        k.fill(x, 3, z, x, 3, z + 2, colour + '_carpet')
    k.chair(34, 3, 26, 'south', 'birch_stairs').chair(39, 3, 29, 'south', 'birch_stairs').set(35, 3, 26, 'barrel[facing=up]').ball(48, 4, 18, 1.3, 'red_concrete').set(48, 5, 18, 'white_concrete').set(38, 3, 20, 'cake').set(37, 3, 20, 'lime_carpet')
    # The castle somebody had nearly finished. What it was built round is still in it.
    for x, z in ((22, 22), (27, 22), (22, 27), (27, 27)):
        k.fill(x, 3, z, x, 6, z, 'sandstone_wall').set(x, 6, z, 'chiseled_sandstone').set(x, 7, z, 'sandstone_slab[type=bottom]')
    k.fill(23, 3, 22, 26, 4, 22, 'sandstone').fill(23, 3, 27, 26, 4, 27, 'sandstone').fill(22, 3, 23, 22, 4, 26, 'sandstone').fill(27, 3, 23, 27, 4, 23, 'sandstone').fill(27, 3, 26, 27, 4, 26, 'sandstone')

    # the boat that was on its way out, still on its way out
    o = (68, 1.5, 38)
    into = turned(o, yaw=184, pitch=7, roll=-10)
    hull(k, o, 184, 26, 9, 7.5, lambda x, y, z: 'white_concrete' if into(x, y, z)[1] > 5.6 else 'red_concrete' if into(x, y, z)[1] > 2 else 'gray_concrete', roll=-10, pitch=7, deck_at=4.6)
    k.fill(64, 6, 35, 71, 6, 40, 'spruce_planks').fill(64, 7, 35, 71, 10, 40, 'white_concrete').air(65, 7, 36, 70, 9, 39).fill(63, 11, 34, 72, 11, 41, 'red_concrete').fill(66, 9, 40, 69, 9, 40, 'glass_pane').fill(64, 9, 37, 64, 9, 39, 'glass_pane').air(71, 7, 37, 71, 8, 38)
    k.bed(65, 7, 36, 'south', 'light_blue').set(65, 7, 39, 'barrel[facing=up]').set(65, 8, 39, LAMP).set(70, 7, 39, 'cartography_table')
    k.fill(68, 12, 37, 68, 26, 37, 'stripped_spruce_log[axis=y]').fill(68, 24, 33, 68, 24, 41, 'stripped_spruce_log[axis=z]').set(68, 27, 37, LAMP)
    for y in range(14, 24):
        k.fill(69, y, 34 + (y % 5 == 0), 69, y, 40 - (y > 20), 'white_wool' if y % 4 else 'red_wool')
    k.fill(72, 6, 36, 74, 6, 39, 'spruce_planks').air(72, 7, 36, 74, 9, 39).fill(72, 1, 40, 73, 5, 41, 'spruce_planks').fill(72, 6, 40, 73, 6, 41, 'spruce_planks').ladder(72, 42, 1, 6, 'south', 'spruce_planks').air(72, 7, 40, 73, 9, 42)
    k.lamps(9, (68, 38)).set(63, 12, 37, LAMP).set(72, 12, 37, LAMP).set(66, 12, 41, LAMP).set(70, 12, 41, LAMP)
    # From the wheelhouse a hole goes on into the wave, down to the beach and by a stair up to the outside of it.
    k.air(67, 7, 28, 68, 9, 35).fill(67, 6, 27, 68, 6, 35, 'prismarine_bricks')
    k.air(61, 7, 26, 68, 9, 28).fill(61, 6, 26, 68, 6, 28, 'prismarine_bricks')
    for i in range(5):
        k.air(60 - i, 6 - i, 26, 60 - i, 9 - i, 28).fill(60 - i, 5 - i, 26, 60 - i, 5 - i, 28, 'prismarine_brick_stairs[facing=east]').fill(60 - i, 4 - i if i < 4 else 1, 26, 60 - i, 4 - i if i < 4 else 1, 28, 'prismarine_bricks')
    k.air(51, 3, 26, 56, 5, 28).fill(51, 2, 26, 56, 2, 28, 'smooth_sandstone')
    for x, y, z in ((67, 8, 31), (62, 8, 28), (57, 5, 25), (57, 5, 29), (66, 8, 25)):
        k.set(x, y, z, 'sea_lantern')
    y1 = max(y for y in range(56) if (65, y, 23) in wet)
    k.spiral(62, 23, 7, y1, 'prismarine_brick_slab', 'dark_prismarine', r=2, turn=((y1 - 6) / 4) % 1).air(62, 7, 25, 64, 9, 26).fill(62, 6, 24, 64, 6, 26, 'prismarine_bricks')
    k.set(62, 12, 23, 'sea_lantern').set(62, y1 - 1, 23, 'sea_lantern')

    # up its back, along the top, into what it had pulled off its chain
    def crown(x, z):
        return max((y for y in range(58) if not k.empty(x, y, z)), default=0)
    for x in (75, 76, 77):
        last = 0
        for z in range(2, 47):
            y = crown(x, z)
            for q in range(last + 1, y + 1):
                k.set(x, q, z, 'prismarine_brick_stairs[facing=south]' if q == y else 'prismarine_bricks')
            last = y
    x, y, z = 36, crown(36, 45) + 3, 45
    by = y
    k.solid((x - 6, y - 6, z - 6, x + 6, y + 6, z + 6), lambda px, py, pz: math.dist((px, py, pz), (x, y, z)) - 4.9, [lambda px, py, pz: 'red_concrete' if py < y + 1 else 'white_concrete' if py < y + 3 else 'red_concrete'], 'air')
    k.fill(x - 3, y - 2, z - 3, x + 3, y - 2, z + 3, 'air')
    for p in cells((x - 4, y - 3, z - 4, x + 4, y - 2, z + 4), lambda px, py, pz: math.dist((px, py, pz), (x, y, z)) < 4.3):
        k.set(*p, 'spruce_planks')
    for i, (dx, dz) in enumerate(((-2, -2), (2, -2), (-2, 2), (2, 2))):
        k.line((x + dx, y + 4, z + dz), (x + dx / 2, y + 11, z + dz / 2), 'red_concrete')
    k.disc(x, y + 11, z, 1.6, 'red_concrete').set(x, y + 10, z, 'bell[attachment=ceiling]').set(x, y + 12, z, 'sea_lantern')
    k.air(x + 3, y - 1, z - 1, x + 6, y, z).fill(x + 5, y - 2, z - 1, x + 6, y - 2, z, 'spruce_planks')
    k.bed(x - 2, y - 1, z + 1, 'west', 'red').set(x - 1, y - 1, z - 2, 'crafting_table').lamps(y + 2, (x, z))
    # Fish that were in the front of it and one that was in the back.
    for o, yaw, pitch, colour in (((25, 15, 33), 10, 12, 'orange_concrete'), ((86, 13, 33), 175, 20, 'orange_concrete'), ((50, 27, 35), 0, 34, 'yellow_concrete'), ((20, 27, 29), 200, 42, 'orange_concrete')):
        into = turned(o, yaw=yaw, pitch=pitch)

        def fish(x, y, z, into=into):
            u, v, w = into(x, y, z)
            tail = max(abs(u + 6.6) - 1.8, abs(v) - max(0.6, (-u - 4.6) * 1.1), abs(w) - 0.7)
            fin = max(abs(u - 0.5) - 2, abs(v - 3) - 1.2, abs(w) - 0.6)
            return min(1.5 * (math.sqrt((u / 5.4) ** 2 + (v / 2.9) ** 2 + (w / 1.9) ** 2) - 1), tail, fin)

        def scales(x, y, z, into=into, colour=colour):
            u, v, w = into(x, y, z)
            return 'black_concrete' if 3 < u < 4.2 and 0.3 < v < 1.5 and abs(w) > 0.9 else 'white_concrete' if 1.2 < u < 2.4 or -2.6 < u < -1.6 else colour
        k.lump((o[0] - 10, o[1] - 9, o[2] - 9, o[0] + 10, o[1] + 9, o[2] + 9), fish, scales)

    # the hut of the one who wrote it down, with a view of all of it
    k.fill(76, 6, 73, 88, 6, 85, 'birch_planks')
    for x in (77, 87):
        for z in (74, 84):
            k.fill(x, 0, z, x + (1 if x < 80 else -1), 5, z + (1 if z < 80 else -1), 'stripped_birch_log[axis=y]')
    k.fill(79, 7, 77, 87, 10, 85, 'white_concrete').air(80, 7, 78, 86, 10, 84).fill(76, 7, 73, 88, 7, 73, 'birch_fence').fill(88, 7, 73, 88, 7, 85, 'birch_fence').fill(76, 7, 76, 76, 7, 85, 'birch_fence')
    for y in (8, 10):
        k.fill(79, y, 77, 87, y, 77, 'red_concrete').fill(79, y, 85, 87, y, 85, 'red_concrete').fill(79, y, 77, 79, y, 85, 'red_concrete').fill(87, y, 77, 87, y, 85, 'red_concrete')
    k.hip(79, 77, 87, 85, 11, 'red_nether_brick_stairs', over=1)
    k.fill(82, 8, 77, 86, 9, 77, 'glass_pane').fill(79, 8, 80, 79, 9, 82, 'glass_pane').air(80, 7, 77, 80, 8, 77).fill(76, 6, 74, 76, 6, 75, 'birch_planks')
    k.air(76, 7, 74, 76, 9, 75).fill(76, 1, 74, 76, 6, 75, 'birch_planks').ladder(75, 74, 1, 6, 'west').ladder(75, 75, 1, 6, 'west')
    k.fill(77, 7, 74, 77, 16, 74, 'birch_fence').fill(78, 13, 74, 82, 14, 74, 'red_wool').fill(78, 15, 74, 82, 16, 74, 'yellow_wool')
    k.bed(86, 7, 83, 'south', 'red').desk(84, 7, 78, 'south', 3, 'birch').set(80, 7, 84, 'barrel[facing=up]').set(80, 8, 84, LAMP).lamps(10, (83, 81)).chair(79, 7, 75, 'north', 'birch_stairs')
    for x in range(8, 73, 4):
        if x not in (44, 48):
            k.fill(x, 1, 71, x, 2, 71, 'oak_fence')
            if x < 72 and x not in (40,):
                k.fill(x + 1, 2, 71, x + 3, 2, 71, 'iron_chain[axis=x]')
    shore(k, lambda x, z: max(abs(x - 47.5) / 48.5, abs(z - 44) / 44.5))
    for x in range(96):
        for z in range(30, 66):
            zb, yb, R, e, tip = at(x)
            if zb - R * 0.9 < z < zb + R * 0.75 + 3 * math.sin(x * 0.4) and k.name(x, 0, z) in ('wet_sand', 'sandstone', 'wrack_mat') and 6 < x < 92:
                g = math.sin(x * 0.55 + 2.5 * math.sin(z * 0.3))
                k.set(x, 0, z, 'white_concrete' if g > 0.86 else 'light_blue_concrete' if g > -0.5 else 'cyan_concrete')
                if k.name(x, 1, z).startswith(('dead', 'moss')):
                    k.set(x, 1, z, 'air')
    k.zone('subject', 34, 1, 40, 62, 16, 58)
    k.stand(30, 1, 66, yaw=180, look='keelback')
    k.loot(24, 3, 24, 'east').loot(84, 7, 84, 'north').loot(38, by - 1, 47, 'west', kind='barrel')
    k.note(81, 7, 83, 'Lifeguard Log, Last Entry', 'High water 16:14. Tide going out 16:15. Tide still going out. I write the time in the margin now so I know how long it has been.',
           'Everyone has gone to see how far it went. One wave stayed. It is the right height for a wave and it is not doing anything. I have put a rope round it.',
           'It is the only part of the sea still here. If you take the gauge from the hut, it will tell you the tide. It will always tell you the same one.', facing='north')
    k.note(46, 1, 73, 'Tide Table', 'Low water: now. High water: see low water. Next tide: one more walk.', facing='south')
    k.finish(ground=SAND)


# the shell that is to let

def pool_garden(c):
    k = Giant(c.build('lowtide_pool_garden', (98, 56, 92), 'the council rock pools and the shell of a hermit crab that wanted something with more light. It has moved into a beach hut and the shell is to let, all six rooms of it, each smaller than the last'))
    cx, cz, N = 36, 36, 4.15
    start = math.radians(128)

    def whorl(t):
        """The tube t turns up from the mouth: how far it is from the pillar, how thick, how high its middle lies."""
        q = 0.62 ** t
        return 15.6 * q, 12.6 * q, 12.6 + 12.3 * (1 - q) / 0.38
    wall, room = {}, {}
    for x in range(98):
        for z in range(92):
            flat = math.hypot(x - cx, z - cz)
            if flat > 30:
                continue
            phi = (math.atan2(z - cz, x - cx) - start) / TAU % 1.0
            turns = [(phi + n,) + whorl(phi + n) for n in range(5) if phi + n <= N]
            for y in range(0, 55):
                d, t, r, h, far = min((math.hypot(flat - far, y - h) / r, t, r, h, far) for t, far, r, h in turns)
                b = math.atan2(y - h, flat - far)
                rib = 1 + (0.09 if 0.5 < b < 1.25 and (t * TAU * 2.4) % 1.5 < 0.5 else 0.12 if t < 0.03 else 0)
                if d <= rib:
                    (room if (1 - d) * r > 1.45 and y > 0 else wall)[(x, y, z)] = (t, b, r, (1 - d) * r)
    cuts = [0.36, 0.86, 1.38, 1.95, 2.55, 3.15]
    papers = ['pink_terracotta', 'light_blue_terracotta', 'yellow_terracotta', 'lime_terracotta', 'pink_concrete', 'light_blue_wool', 'white_wool']

    def nth(t):
        return sum(t > v for v in cuts)
    for p, (t, b, r, deep) in wall.items():
        flame = math.sin(t * TAU * 3.1 + 1.3 * math.sin(b * 2.0)) + 0.35 * grain(p[0], p[1], p[2], 0.8)
        k.set(*p, 'pink_concrete' if t < 0.03 and deep > 0 else 'smooth_quartz' if t < 0.05 else (papers[nth(t)] if nth(t) else 'smooth_quartz') if deep > 0.72 else 'white_terracotta' if b > 1.25 or b < -2.6
              else 'smooth_quartz' if 0.4 < b < 1.25 and (t * TAU * 2.4) % 1.5 < 0.5 else 'orange_terracotta' if flame > 0.62 else 'brown_terracotta' if flame > 0.42 else 'smooth_sandstone' if b > -0.6 else 'white_terracotta')
    for p in room:
        k.set(*p, 'air')

    # A floor that winds up in half steps, and walls with a round hole between one room and the next.
    def level(t):
        far, r, h = whorl(t)
        return h - 0.56 * r
    WOOD = ('birch', 'spruce', 'oak', 'birch', 'spruce', 'oak', 'oak')
    for p, (t, b, r, deep) in sorted(room.items()):
        x, y, z = p
        f, n = level(t), nth(t)
        if y <= f:
            k.set(*p, WOOD[n] + '_planks')
        elif y <= f + 0.5:
            k.set(*p, WOOD[n] + '_slab[type=bottom]')
        far = whorl(t)[0]
        flat = math.hypot(x - cx, z - cz) - far
        for v in cuts:
            if abs(t - v) < 0.9 / (TAU * far):
                hole = max(1.3, min(2.6, r * 0.42))
                if y > f + 0.5 and math.hypot(flat, y - f - hole * 0.95) > hole:
                    k.set(*p, 'smooth_quartz' if math.hypot(flat, y - f - hole * 0.95) < hole + 1.1 else papers[n])

    def spot(t, off=0.0, up=1):
        """A place in the shell: t turns in, off from -1 at the pillar to 1 at the outer wall, up over the floor."""
        far, r, h = whorl(t)
        a = start + t * TAU
        f = level(t)
        x, z = round(cx + (far + off * r) * math.cos(a)), round(cz + (far + off * r) * math.sin(a))
        y = math.floor(f) + up
        while not k.empty(x, y, z) and y < 54:
            y += 1
        return x, y, z
    # A round window in every room.
    for v in (0.6, 0.75, 1.1, 1.25, 1.6, 1.8, 2.2, 2.4, 2.8, 3.0):
        far, r, h = whorl(v)
        for p, (t, b, rr, deep) in wall.items():
            if abs(t - v) * TAU * (far + r) < 6 and abs(b) < 0.8 and math.hypot((t - v) * TAU * (far + r * 0.8), b * r) < min(2.4, r * 0.33):
                k.set(*p, 'glass')
    for t, off in ((0.12, 0), (0.28, 0), (0.48, 0.1), (0.7, 0), (0.98, 0), (1.22, 0), (1.5, 0), (1.78, 0), (2.1, 0), (2.4, 0), (2.8, 0)):
        x, y, z = spot(t, off)
        r = whorl(t)[1]
        k.lamps(min(y + 5, round(whorl(t)[2] + r - 3.6)), (x, z))

    def put(t, off, *things):
        x, y, z = spot(t, off)
        if k.empty(x, y - 1, z):
            k.set(x, y - 1, z, 'oak_planks')
        for i, thing in enumerate(things):
            k.set(x, y + i, z, thing)
        return x, y, z
    # The porch, the front room, the kitchen, the bedroom, the nursery, the room it had when it was new.
    put(0.2, 0.62, 'barrel[facing=up]', 'potted_fern')
    put(0.3, 0.6, 'spruce_fence', 'spruce_fence', 'red_wool')
    put(0.14, -0.6, 'cauldron')
    for t in (0.5, 0.53, 0.56):
        put(t, 0.62, 'cyan_wool', 'cyan_carpet')
    put(0.44, 0.62, 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_3_occupied=true]', 'bookshelf', 'bookshelf')
    put(0.68, 0.62, 'jukebox')
    put(0.8, 0.6, 'barrel[facing=up]', LAMP)
    x, y, z = put(0.6, 0.1, 'spruce_fence', 'spruce_pressure_plate')
    put(0.95, 0.6, 'smoker[facing=north,lit=true]', 'brick_wall', 'brick_wall')
    put(1.0, 0.6, 'cauldron')
    put(1.05, 0.6, 'barrel[facing=up]', 'cake')
    put(1.16, 0.05, 'oak_fence', 'oak_pressure_plate')
    put(1.3, 0.58, 'barrel[facing=up]', 'barrel[facing=up]')
    x, y, z = spot(1.62, 0.3)
    k.bed(x, y, z, 'north', 'pink')
    put(1.74, 0.5, 'barrel[facing=up]', 'candle[candles=3,lit=true]')
    put(1.86, 0.5, 'loom[facing=south]')
    put(2.08, 0.45, 'white_wool', 'white_carpet')
    put(2.2, 0.45, 'barrel[facing=up]', LAMP)
    put(2.36, 0.42, 'yellow_wool', 'red_carpet')
    put(2.72, 0.4, 'light_blue_carpet')
    put(2.96, 0.4, 'bookshelf')

    # Steps up to the mouth, for viewings.
    m = whorl(0)
    ma = start
    mx, mz = cx + m[0] * math.cos(ma), cz + m[0] * math.sin(ma)
    out = (math.sin(ma), -math.cos(ma))
    side = (math.cos(ma), math.sin(ma))
    for x in range(98):
        for z in range(92):
            u, v = (x - mx) * out[0] + (z - mz) * out[1], (x - mx) * side[0] + (z - mz) * side[1]
            if -1.5 < u < 11 and abs(v) < 5:
                f = 5.6 - max(0, u) * 0.52
                for y in range(0, math.floor(f) + 1):
                    k.set(x, y, z, 'birch_planks' if y == math.floor(f) else 'stripped_birch_wood[axis=y]')
                if f - math.floor(f) >= 0.5:
                    k.set(x, math.floor(f) + 1, z, 'birch_slab[type=bottom]')
                if abs(v) > 4 and u > 1:
                    k.set(x, math.floor(f) + 1, z, 'birch_planks').set(x, math.floor(f) + 2, z, 'birch_fence')
    # It would roll away if it were not for the sand and the stones under it. What was the middle of it is solid.
    for x in range(0, 74):
        for z in range(0, 74):
            low = min((y for y in range(0, 26) if not k.empty(x, y, z)), default=99)
            d = math.hypot(x - cx - 6, (z - cz + 3) * 1.1)
            h = 11.5 - d * 0.46 + 2.2 * grain(x, 1, z, 1.5) + max(0, 3.4 - math.hypot(x - 58, z - 40) * 0.6) + max(0, 5 - math.hypot(x - 46, z - 14) * 0.8)
            for y in range(0, min(low - 1, round(h)) + 1):
                k.set(x, y, z, ROCK if grain(x, y, z, 1.7) > 0.32 else POOL if grain(x, y, z, 1.7) > 0.2 else SAND)
            flat = math.hypot(x - cx, z - cz)
            if flat < 5:
                top = max((y for y in range(56) if (x, y, z) in wall), default=0)
                for y in range(0, top):
                    if (x, y, z) not in wall and (x, y, z) not in room:
                        k.set(x, y, z, 'white_terracotta')

    # the pools
    def pool(px, pz, r, water=2):
        for x in range(int(px - r - 5), int(px + r + 6)):
            for z in range(int(pz - r - 5), int(pz + r + 6)):
                if not (0 <= x < 98 and 0 <= z < 92):
                    continue
                d = math.hypot(x - px, z - pz) + 1.3 * grain(x, 2, z, 1.2) + 0.6 * math.sin(math.atan2(z - pz, x - px) * 5 + r)
                h = 0 if d < r - 1 else 3 if d < r + 0.8 else 2 if d < r + 2 else 1 if d < r + 3.2 else -1
                if h < 0 or not k.empty(x, max(1, h), z):
                    continue
                if d < r - 1:
                    k.set(x, 0, z, POOL if (x + z) % 5 else 'cc:barnacle_rock').fill(x, 1, z, x, water, z, 'water')
                else:
                    k.fill(x, 0, z, x, h, z, ROCK if grain(x, h, z) > -0.4 else WRACK if h > 1 else POOL)

    def stones(a, b, n):
        for i in range(n):
            t = (i + 0.5) / n
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            k.lump((x - 2, 0, z - 2, x + 2, 2, z + 2), lambda px, y, pz: math.hypot(px - x, pz - z) - 1.35, POOL)

    def star(px, pz, y, r, skin, dots, turn=0.0):
        """A starfish that has its arms over the edge."""
        for i in range(5):
            a = turn + TAU * i / 5
            for j in range(int(r * 2)):
                d = j / 2
                w = 1.9 * (1 - d / (r + 1.5)) + 0.5
                x, z = px + d * math.cos(a + 0.12 * math.sin(d)), pz + d * math.sin(a + 0.12 * math.sin(d))
                h = max(y, max((q for q in range(7) if k.name(x, q, z) in ('barnacle_rock', 'pool_stone', 'wrack_mat')), default=0) + 1)
                k.lump((x - 3, h - 1, z - 3, x + 3, h + 1, z + 3), lambda qx, qy, qz: math.dist((qx, (qy - h) * 1.3 + h, qz), (x, h, z)) - w, skin)
                if j % 3 == 1:
                    k.set(x, h + round(w / 1.3), z, dots)
    pool(62, 80, 8)
    pool(84, 78, 8.5)
    pool(90, 56, 5.5)
    pool(70, 60, 6.5)
    pool(12, 80, 7.5)
    pool(36, 82, 6)
    stones((54, 80), (70, 81), 5)
    stones((77, 72), (91, 84), 5)
    stones((5, 78), (19, 82), 4)
    star(63, 76, 3, 7.5, {'orange_concrete': 4, 'orange_terracotta': 1}, 'yellow_terracotta', 0.4)
    star(13, 84, 3, 5.5, {'purple_concrete': 3, 'magenta_terracotta': 1}, 'pink_concrete', 1.1)
    # An anemone, open, and one that has shut itself.
    seed(k, 'anemone')
    for px, pz, r, n, tall in ((85, 78, 2.6, 15, 6.5), (70, 60, 1.8, 11, 4.5)):
        k.solid((px - 4, 0, pz - 4, px + 4, 4, pz + 4), lambda x, y, z: math.hypot(x - px, z - pz) - r - 0.4 * math.cos(y * 1.6), ['red_concrete' if r > 2 else 'magenta_concrete'], 'red_concrete')
        for i in range(n):
            a = TAU * i / n
            w = r + 2.4 + (i % 3) * 0.9
            path = smooth([(px + r * 0.6 * math.cos(a), 4, pz + r * 0.6 * math.sin(a)), (px + (r + 1) * math.cos(a), 4 + tall * 0.6, pz + (r + 1) * math.sin(a)), (px + w * math.cos(a), 4 + tall * (0.8 + 0.1 * (i % 3)), pz + w * math.sin(a)), (px + (w + 1.4) * math.cos(a), 3.4 + tall * 0.62, pz + (w + 1.4) * math.sin(a))], 7)
            for j, q in enumerate(path):
                k.soft(round(q[0]), round(q[1]), round(q[2]), 'pink_wool' if j < len(path) - 3 else 'white_wool')
        k.ball(px, 4.5, pz, r * 0.7, 'pink_concrete').set(px, 5 + round(r * 0.7), pz, 'shroomlight')
    # A sea urchin, limpets, mussels and a boat that a child was called away from.
    k.ball(90, 2, 56, 2.2, 'black_concrete')
    for i in range(26):
        a, b = i * 2.4, math.asin(min(1, i / 26))
        for d in (3, 4):
            k.soft(round(90 + d * math.cos(a) * math.cos(b)), round(2 + d * math.sin(b)), round(56 + d * math.sin(a) * math.cos(b)), 'polished_blackstone' if d == 3 else 'purple_terracotta')
    for x, z, r in ((76, 68, 2.6), (80, 65, 1.9), (53, 71, 2.2), (24, 72, 2.4), (28, 76, 1.8)):
        k.solid((x - 4, 0, z - 4, x + 4, 5, z + 4), lambda px, y, pz: math.hypot(px - x, pz - z) - r * (1 - (y - 0.4) / (r * 1.5)), [lambda px, y, pz: 'calcite' if int(math.atan2(pz - z, px - x) * 3 + 20) % 2 else 'andesite'], 'andesite')
    for i, (x, z) in enumerate(((41, 74), (43, 76), (46, 74), (45, 78), (42, 79))):
        into = turned((x, 1, z), yaw=i * 47, pitch=62)
        k.lump((x - 5, 0, z - 5, x + 5, 7, z + 5), lambda px, y, pz: 1.5 * (math.sqrt(sum((v / w) ** 2 for v, w in zip(into(px, y, pz), (4.2, 2.0, 1.4)))) - 1), {'blue_terracotta': 2, 'black_concrete': 2})
    hull(k, (36, 2, 82), 25, 9, 3.6, 2.6, 'red_concrete', roll=6, deck_at=1)
    k.fill(36, 4, 82, 36, 10, 82, 'stripped_birch_log[axis=y]')
    for i in range(5):
        k.fill(37, 5 + i, 82, 37 + 4 - i, 5 + i, 82, 'white_wool')

    # the crab, in what it has now
    bx, bz = 80, 26
    CRAB = {'red_concrete': 5, 'orange_concrete': 1}
    k.lump((68, 1, 14, 92, 14, 40), lambda x, y, z: 4 * (math.sqrt(((x - bx) / 9) ** 2 + ((y - 6) / 4.2) ** 2 + ((z - bz - 2) / 8) ** 2) - 1), lambda x, y, z: 'white_terracotta' if y < 4 else 'red_concrete' if grain(x, y, z) < 0.5 else 'orange_concrete')
    for s in (-1, 1):
        for i, dz in enumerate((-7, -1, 5)):
            hip, knee, foot = (bx + s * 6, 5.5, bz + dz * 0.6), (bx + s * (12 - i * 0.6), 9.5, bz + dz * 1.2), (bx + s * (15.4 - i * 0.8), 0.6, bz + dz * 1.6)
            k.lump((bx - 18, 0, bz - 16, bx + 18, 13, bz + 14), lambda x, y, z: min(rod((x, y, z), hip, knee, 1.6), rod((x, y, z), knee, foot, 1.5, 0.7)), lambda x, y, z: 'orange_concrete' if math.dist((x, y, z), knee) < 1.7 or y < 2 else 'red_concrete')
        # Claws, one large and one that will be.
        w = 1.0 if s < 0 else 0.68
        elbow, hand = (bx + s * 9, 6, bz + 12), (bx + s * 6.5, 6 + 2 * w, bz + 19)
        k.lump((bx - 22, 0, bz, bx + 22, 16, bz + 32), lambda x, y, z: min(rod((x, y, z), (bx + s * 6, 6, bz + 5), elbow, 1.9 * w + 0.3), rod((x, y, z), elbow, hand, 1.7 * w)), CRAB)

        def claw(x, y, z):
            u, v, q = (x - hand[0]) / w, (y - hand[1]) / w, (z - hand[2]) / w
            whole = 4 * (math.sqrt((u / 4.4) ** 2 + (v / 5.0) ** 2 + ((q - 4) / 7.5) ** 2) - 1)
            return max(whole, 0.9 - abs(v - 0.6 - (q - 3) * 0.12) if q > 2.5 else -1)
        k.lump((int(hand[0] - 7), 0, int(hand[2] - 5), int(hand[0] + 7), 16, int(hand[2] + 14)), claw, lambda x, y, z: 'white_concrete' if z > hand[2] + 9.4 * w else 'red_concrete' if grain(x, y, z) < 0.4 else 'orange_concrete')
        eye = (bx + s * 2.6, 13.6, bz + 11)
        k.lump((bx - 6, 6, bz + 4, bx + 6, 17, bz + 14), lambda x, y, z: rod((x, y, z), (bx + s * 2, 8, bz + 8), eye, 0.75), 'orange_concrete').ball(eye[0], eye[1], eye[2], 1.6, 'black_concrete').set(eye[0] + 0.4, eye[1] + 1, eye[2] + 1.4, 'white_concrete')
    # A beach hut with a door, a window, curtains and, at last, some light.
    x0, x1, z0, z1, F = bx - 6, bx + 6, 12, 26, 11
    k.fill(x0, F - 2, z0, x1, F, z1, 'birch_planks')
    for x in range(x0, x1 + 1):
        band = 'white_concrete' if (x - x0) % 4 < 2 else 'light_blue_concrete'
        top = F + 8 + (6 - abs(x - bx))
        k.fill(x, F + 1, z0, x, top, z0, band).fill(x, F + 1, z1, x, top, z1, band)
    for z in range(z0, z1 + 1):
        band = 'white_concrete' if (z - z0) % 4 < 2 else 'light_blue_concrete'
        k.fill(x0, F + 1, z, x0, F + 8, z, band).fill(x1, F + 1, z, x1, F + 8, z, band)
    k.air(x0 + 1, F + 1, z0 + 1, x1 - 1, F + 8, z1 - 1)
    for i in range(8):
        for z in range(z0 - 1, z1 + 2):
            k.set(bx - i, F + 15 - i, z, 'red_nether_brick_stairs[facing=east]' if i else 'red_nether_bricks').set(bx + i, F + 15 - i, z, 'red_nether_brick_stairs[facing=west]' if i else 'red_nether_bricks')
            if 0 < i < 7 and z0 < z < z1:
                k.air(bx - i + 1, F + 9, z, bx + i - 1, F + 14 - i, z)
    k.door(bx, F + 1, z1, 'south', 'birch_door').fill(bx - 1, F + 3, z1, bx + 1, F + 3, z1, 'birch_planks').fill(x0, F + 3, 17, x0, F + 5, 21, 'glass_pane').fill(x1, F + 3, 17, x1, F + 5, 21, 'glass_pane').fill(bx - 1, F + 9, z1, bx + 1, F + 11, z1, 'glass_pane').fill(bx - 1, F + 9, z0, bx + 1, F + 11, z0, 'glass_pane')
    k.fill(bx - 3, F, z1 + 1, bx + 3, F, z1 + 3, 'birch_planks').fill(bx - 3, F + 1, z1 + 3, bx + 3, F + 1, z1 + 3, 'birch_fence').set(bx - 3, F + 1, z1 + 1, 'birch_fence').set(bx - 3, F + 1, z1 + 2, 'birch_fence')
    k.fill(x1 + 1, F - 1, z1 + 1, x1 + 1, F - 1, z1 + 1, 'birch_planks')
    k.fill(x0 + 1, F + 7, z0 + 1, x1 - 1, F + 7, z0 + 6, 'birch_planks').fill(x0 + 1, F + 8, z0 + 6, x1 - 2, F + 8, z0 + 6, 'birch_fence').ladder(x1 - 1, z0 + 7, F + 1, F + 7, 'south', 'birch_planks').fill(x1 - 1, F + 1, z0 + 6, x1 - 1, F + 7, z0 + 6, 'birch_planks')
    k.bed(x0 + 2, F + 8, z0 + 2, 'west', 'red').bed(bx, F + 8, z0 + 2, 'north', 'light_blue').set(x0 + 1, F + 8, z0 + 4, 'barrel[facing=up]')
    k.set(x0 + 1, F + 1, z0 + 1, 'smoker[facing=south,lit=true]').set(x0 + 2, F + 1, z0 + 1, 'barrel[facing=up]').set(x0 + 3, F + 1, z0 + 1, 'crafting_table').table(bx - 2, F + 1, 20, 2, 1, 'birch', ('cake',)).chair(bx - 3, F + 1, 20, 'east', 'birch_stairs').set(x1 - 1, F + 1, z1 - 1, 'potted_dandelion').lamps(F + 6, (bx, 22), (bx - 3, 15)).lamps(F + 12, (bx, 16), (bx, 22))
    k.fill(bx - 1, 1, z0, bx + 1, F - 2, z0, 'birch_planks').ladder(bx, z0 - 1, 1, F, 'north').air(bx, F + 1, z0, bx, F + 2, z0).set(bx, F + 3, z0, 'birch_planks')

    # boards
    k.fill(58, 0, 66, 59, 21, 66, 'stripped_spruce_log[axis=y]').fill(46, 13, 67, 72, 21, 67, 'red_concrete').fill(47, 14, 67, 71, 20, 67, 'white_concrete').print_('TO LET', 59, 15, 68, 'south', 'red_concrete')
    for x in (3, 31):
        k.fill(x, 0, 89, x, 7, 89, 'dark_oak_log[axis=y]')
    k.fill(2, 5, 90, 32, 18, 90, 'dark_oak_planks').fill(3, 6, 90, 31, 17, 90, 'green_concrete').print_('NO', 17, 12, 91, 'south', 'white_concrete').print_('FISHING', 17, 6, 91, 'south', 'white_concrete')
    for x, z, way in ((48, 84, 'north'), (74, 88, 'north'), (54, 62, 'west'), (92, 66, 'west')):
        k.bench(x, 1, z, way, 3).lamp(x + 4 if way == 'north' else x + 1, 1, z + (0 if way == 'north' else -2), 4, 'dark_oak_fence', foot='cobblestone_wall')
    shore(k, lambda x, z: max(abs(x - 48.5) / 49.5, abs(z - 45.5) / 46.5))
    x, y, z = spot(3.36, 0.0)
    k.loot(x, y, z, 'south')
    x, y, z = spot(1.36 - 0.12, -0.5)
    k.loot(x, y, z, 'south', kind='barrel').loot(x0 + 1, F + 1, z1 - 2, 'east', kind='barrel')
    k.note(46, 1, 74, 'No Fishing', 'No fishing in the pools. The pools are full enough.',
           'If you find something in a pool that you did not put there it is probably yours.', facing='south')
    x, y, z = spot(0.1, 0.45)
    k.note(x, y, z, 'To Let', 'Six rooms and a porch, all on one stair. Quiet. Sea views until lately. The last tenant left because of the size.',
           'Each room is smaller than the one before. The agent has seen four of them. There is a sixth and something is still in it.', facing='south')
    k.finish(ground=SAND)


# the camp in the bucket

def post(c):
    k = Giant(c.build('lowtide_post', (58, 32, 48), 'the camp MFLUX left: a bed, a store and a bench, set out as the sheet says, in a bucket that somebody meant to come back for. The castles were turned out of it'))
    seed(k, 'bucket')
    RED = 'red_concrete'
    a, b = (8.0, 7.6, 21.0), (31.0, 9.6, 21.0)
    d = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    d = [v / n for v in d]

    def along(x, y, z):
        q = (x - a[0], y - a[1], z - a[2])
        t = sum(q[i] * d[i] for i in range(3))
        return t, math.sqrt(max(0.0, sum(v * v for v in q) - t * t))

    def pail(x, y, z):
        t, r = along(x, y, z)
        return max(r - lerp([(0, 7.2), (n - 2.4, 9.4), (n - 2.3, 10.4), (n, 10.6)], t), -t, t - n)
    body = k.solid((4, 0, 8, 34, 22, 34), pail, [lambda x, y, z: 'yellow_concrete' if 10.4 < along(x, y, z)[0] < 12 else RED], 'air')
    k.hollow((30, 1, 9, 35, 21, 33), lambda x, y, z: along(x, y, z)[1] - 8.4)
    for p in sorted(body):
        if k.empty(*p) and p[1] <= 2:
            k.set(*p, SAND if p[1] < 2 else 'birch_planks' if p[0] < 24 else SAND)
    # A star was pressed into the side of it, and its handle lies where it fell.
    for p in body:
        t, r = along(*p)
        u, v = t - 17.5, math.atan2(p[2] - 21, p[1] - 9) * 9
        if p[1] > 8 and abs(v) < 5 and k.name(*p) in ('red_concrete', 'yellow_concrete'):
            ang = math.atan2(v, u)
            if math.hypot(u, v) < 2.0 + 1.9 * abs(math.cos(ang * 2.5)) ** 2:
                k.set(*p, 'yellow_concrete')
    for q in smooth([(29, 9, 10.2), (35, 6, 8), (42, 2, 11), (45, 1, 21), (42, 2, 31), (35, 6, 34), (29, 9, 31.8)], 16):
        k.lump((round(q[0]) - 2, max(0, round(q[1]) - 2), round(q[2]) - 2, round(q[0]) + 2, round(q[1]) + 2, round(q[2]) + 2), lambda x, y, z: math.dist((x, y, z), q) - 1.2, 'yellow_concrete')
    k.air(40, 1, 19, 47, 4, 23)
    for x, z in ((29, 10), (29, 32)):
        k.ball(x, 9, z, 1.6, 'white_concrete')
    # In it: two beds, a bin, the bench and a lamp hung where the handle went through.
    k.bed(12, 3, 17, 'west', 'light_blue').bed(12, 3, 24, 'west', 'yellow').set(10, 3, 20, 'barrel[facing=up]').set(10, 3, 21, 'barrel[facing=east]').set(10, 4, 20, LAMP).set(10, 3, 22, 'barrel[facing=up]')
    k.fill(14, 3, 16, 17, 3, 16, 'barrel[facing=south]').set(15, 4, 16, 'barrel[facing=south]').set(17, 4, 16, 'potted_dead_bush').set(19, 3, 16, 'cartography_table')
    k.set(14, 3, 26, 'smithing_table').set(15, 3, 26, 'crafting_table').set(17, 3, 26, 'stonecutter[facing=north]').set(18, 3, 26, 'barrel[facing=up]').set(18, 4, 26, LAMP).rug(13, 20, 20, 22, 3, 'light_blue', 'white')
    k.lamps(9, (13, 21), (21, 21), (28, 21))
    k.chair(27, 3, 17, 'east', 'birch_stairs').chair(27, 3, 25, 'east', 'birch_stairs')
    k.set(37, 1, 21, 'campfire[lit=true]').bench(37, 1, 26, 'north', 3).bench(39, 1, 16, 'south', 3)
    k.fill(33, 1, 17, 33, 1, 25, 'birch_stairs[facing=west]').fill(32, 1, 16, 32, 2, 26, SAND).fill(32, 2, 17, 32, 2, 25, 'birch_stairs[facing=west]')

    # What was turned out of it: castles with the bottom of the bucket on their heads.
    def castle(x, z, r, h, broken=False):
        for p in cells((int(x - r - 1), 1, int(z - r - 1), int(x + r + 1), h + 2, int(z + r + 1)), lambda px, y, pz: math.hypot(px - x, pz - z) <= r - (y - 1) * r * 0.24 / h):
            px, y, pz = p
            w, ang = math.hypot(px - x, pz - z), math.atan2(pz - z, px - x)
            if broken and y > h * 0.45 + 2.2 * grain(px * 2, 1, pz * 2) + (px - x) * 0.8:
                continue
            if y > h and (w < r * 0.76 - 1.6 or (ang * 4 / math.pi + 8) % 1.0 < 0.5):
                continue
            k.set(*p, 'sandstone' if y >= h else 'smooth_sandstone' if (y in (2, 3) or y == h - 2) and (ang * 6 / math.pi + 12) % 1.0 < 0.5 else SAND)
    castle(45, 38, 6.4, 10)
    castle(52, 9, 4.6, 7)
    castle(53, 23, 4.6, 7, True)
    castle(31, 42, 4.6, 7)
    k.fill(33, 1, 40, 42, 4, 41, SAND).fill(33, 5, 40, 42, 5, 40, 'sandstone_wall').fill(51, 1, 26, 52, 4, 34, SAND).fill(47, 1, 33, 52, 4, 34, SAND)
    k.air(38, 1, 40, 38, 2, 41).set(38, 3, 41, 'sandstone')
    # The large one has a door, for whoever fits.
    k.hollow((41, 1, 34, 49, 8, 42), lambda x, y, z: math.hypot(x - 45, z - 38) - 3.7)
    k.air(44, 1, 31, 45, 3, 35).fill(43, 1, 31, 43, 3, 32, 'sandstone').fill(46, 1, 31, 46, 3, 32, 'sandstone').fill(43, 4, 31, 46, 4, 32, 'chiseled_sandstone')
    k.fill(45, 1, 42, 45, 10, 42, 'sandstone').ladder(45, 41, 1, 10, 'north').air(45, 11, 40, 45, 12, 41).set(45, 9, 41, 'ladder[facing=north]').set(45, 10, 41, 'ladder[facing=north]')
    k.set(42, 1, 39, 'barrel[facing=east]').set(42, 2, 39, LAMP).set(48, 1, 37, 'white_wool').set(48, 1, 38, 'red_wool').lamps(7, (45, 37))
    k.fill(44, 11, 38, 44, 21, 38, 'bamboo_block[axis=y]')
    for i in range(7):
        k.fill(45 + i, 21 - (i + 1) // 2, 38, 45 + i, 16 + i // 2, 38, 'white_wool' if i % 3 else 'light_blue_wool')
    # The spade, stuck in as deep as it would go.
    k.solid((6, 0, 36, 20, 13, 44), lambda x, y, z: max(abs(z - 40 - ((x - 13) / 4.4) ** 2 * 1.0) - 0.8, abs(x - 13) - (4.6 if y < 11 else 4.6 - (y - 10.4) * 1.5), y - 13), ['light_blue_concrete'], 'light_blue_concrete')
    k.fill(12, 12, 39, 13, 25, 40, 'stripped_oak_wood[axis=y]').fill(11, 11, 39, 14, 13, 41, 'light_blue_concrete')
    k.fill(9, 25, 39, 16, 26, 40, 'light_blue_concrete').fill(9, 27, 39, 10, 29, 40, 'light_blue_concrete').fill(15, 27, 39, 16, 29, 40, 'light_blue_concrete').fill(9, 30, 39, 16, 31, 40, 'light_blue_concrete')
    for x, z, h in ((8, 38, 1), (18, 38, 1), (10, 43, 1), (16, 43, 2)):
        k.ball(x, 0.5, z, 1.8 + h * 0.3, SAND)
    shore(k, lambda x, z: max(abs(x - 28.5) / 29.5, abs(z - 23.5) / 24.5))
    for x, z in ((36, 10), (24, 36), (50, 16), (4, 34)):
        k.lamp(x, 1, z, 4, 'birch_fence', foot='birch_fence')
    k.zone('post', 13, 3, 15, 31, 9, 27)
    k.note(24, 3, 19, 'Post Log', 'Camp set up. Bed, store and bench as per the sheet. The bench here makes the good gear. It does not work at home.',
           'Nobody has asked why the bench only works here. It is better for everyone if nobody does.', facing='east')
    k.finish(ground=SAND)


# the keeper's dock

def slack_mark(c):
    k = Giant(c.build('lowtide_slack_mark', (106, 68, 108), 'the drained dock where the tide stopped, a ring of terraces round a flat floor with an anchor standing at its head and the lock at its foot with both gates ajar. The way down is behind them'))
    k.sunk = G = 4
    C, CZ = 52, 52
    WALL = {'polished_andesite': 3, 'andesite': 2, ROCK: 2}
    # The floor, four courses of terrace and the quay, level with the sand outside.
    for x in range(106):
        for z in range(108):
            dx, dz = x - C, z - CZ
            d, a = math.hypot(dx, dz), math.atan2(dz, dx)
            if d < 27:
                ray = (a * 12 / TAU + 0.02) % 1.0 * d * TAU / 12
                k.set(x, 0, z, 'calcite' if 12.4 < d < 13.4 or d > 25.8 else 'iron_block' if d < 1.6 else 'dark_prismarine' if ray < 1.1 and d > 3 else ROCK if grain(x, 0, z, 1.4) > 0.75 else 'polished_andesite' if (int(dx) // 3 + int(dz) // 3) % 2 else POOL)
            elif d < 39.5:
                h = min(G, 1 + int((d - 27) / 2.4))
                k.fill(x, 0, z, x, h, z, WALL).set(x, h, z, 'smooth_stone' if (d - 27) / 2.4 % 1.0 < 0.42 or h == G and d < 36 else 'polished_andesite' if h < G else ROCK if grain(x, 4, z, 1.3) > 0.6 else 'stone_bricks')
    # Stairs down from the quay, each as wide as a cart.
    for way, x, z, n in (('east', 17, 49, 0), ('west', 87, 55, 0), ('south', 55, 17, 0)):
        for i in range(5):
            for w in range(7):
                px, pz = (17 + i * 2 + 1, 49 + w) if way == 'east' else (87 - i * 2 - 1, 49 + w) if way == 'west' else (49 + w, 17 + i * 2 + 1)
                for q in (0, 1):
                    qx, qz = (px + q, pz) if way == 'east' else (px - q, pz) if way == 'west' else (px, pz + q)
                    if math.hypot(qx - C, qz - CZ) > 26.6:
                        k.fill(qx, 0, qz, qx, G - i, qz, 'stone_bricks').air(qx, G - i + 1, qz, qx, G + 3, qz)
                        if q == 0 and i:
                            k.set(qx, G - i + 1, qz, 'stone_brick_stairs[facing=%s]' % {'east': 'west', 'west': 'east', 'south': 'north'}[way])

    # the anchor, on its crown, with its ring in the air
    ax, az = C, 11
    HULL = {'polished_deepslate': 6, 'deepslate_bricks': 1}

    def iron(x, y, z):
        g = grain(x, y, z, 0.9)
        return ROCK if y < 16 and g > 0.25 + (y - 5) * 0.05 else 'brown_terracotta' if g > 0.72 else 'waxed_exposed_cut_copper' if g < -0.8 else 'polished_deepslate' if (x + y * 2 + z) % 7 else 'deepslate_bricks'
    R0, top = 25, 47

    def arms(x, y, z):
        """The two arms, thick at the crown and thin where they end."""
        u, v = x - ax, y - (G + R0 + 3)
        a = math.atan2(v, u)
        off = abs(a + math.pi / 2)
        if off > 1.25:
            return 9
        return math.hypot(math.hypot(u, v) - R0, z - az) - (5.0 - 1.9 * off)
    k.solid((ax - 32, 0, az - 7, ax + 32, 34, az + 7), arms, [iron], 'polished_deepslate')
    for s in (-1, 1):
        # The palms, with their points up and a barb on either side.
        end = -math.pi / 2 + s * 1.2
        tip, up = (ax + R0 * math.cos(end), G + R0 + 3 + R0 * math.sin(end)), (-math.sin(end) * s, math.cos(end) * s)

        def palm(x, y, z):
            u, v = (x - tip[0]) * up[0] + (y - tip[1]) * up[1], abs((x - tip[0]) * -up[1] + (y - tip[1]) * up[0])
            return max(v - lerp([(-6, 7.6), (-3.4, 8.4), (0, 6.6), (12, 0.2)], u), -u - 6 + (0 if v > 4.6 else (4.6 - v) * 0.9), u - 12, abs(z - az) - lerp([(-6, 2.2), (0, 3.2), (12, 0.8)], u))
        k.lump((ax - 42, 10, az - 5, ax + 42, 42, az + 5), palm, iron)
    k.solid((ax - 6, 5, az - 6, ax + 6, 60, az + 6), lambda x, y, z: max(max(abs(x - ax), abs(z - az)) - 3.6 + (0.7 if max(abs(x - ax), abs(z - az)) > min(abs(x - ax), abs(z - az)) + 9 else 0), (abs(x - ax) + abs(z - az)) - 6.3, y - 57), [iron], 'air')
    # The bar across it is a passage with a room in the knob at either end.
    bar = cells((ax - 32, top - 6, az - 6, ax + 32, top + 10, az + 6), lambda x, y, z: min(rod((x, y, z), (ax - 24, top + 2, az), (ax + 24, top + 2, az), 3.7), math.dist((x, y, z), (ax - 26, top + 2, az)) - 5.6, math.dist((x, y, z), (ax + 26, top + 2, az)) - 5.6) <= 0)

    def hollowed(x, y, z):
        return min(rod((x, y, z), (ax - 24, top + 2, az), (ax + 24, top + 2, az), 2.5), math.dist((x, y, z), (ax - 26, top + 2, az)) - 4.4, math.dist((x, y, z), (ax + 26, top + 2, az)) - 4.4) <= 0
    for p in bar:
        k.set(*p, 'air' if hollowed(*p) and p[1] > top else 'spruce_planks' if hollowed(*p) and p[1] == top else iron(*p))
    for x in list(range(ax - 20, ax - 5, 5)) + list(range(ax + 6, ax + 21, 5)):
        for z in (az - 4, az - 3, az + 3, az + 4):
            k.fill(x, top + 2, z, x + 1, top + 3, z, 'glass') if any((x, top + 2, z) == q for q in bar) else None
    for s in (-1, 1):
        for y in (top + 2, top + 3):
            for z in (az - 1, az, az + 1):
                for x in range(ax + s * 29, ax + s * 33, s):
                    if (x, y, z) in bar:
                        k.set(x, y, z, 'glass')
        for x in (ax + s * 8, ax + s * 18):
            k.set(x, top + 5, az, 'sea_lantern')
    k.lamps(top + 5, (ax - 26, az), (ax + 26, az))
    k.air(ax - 2, top + 1, az - 2, ax + 2, top + 6, az + 2)
    # Up inside it: a stair to the bar, then rungs to the top of all.
    k.air(ax - 1, G + 1, az, ax + 1, G + 3, az + 9).fill(ax - 2, G + 1, az - 2, ax + 2, top - 1, az + 2, 'air').fill(ax - 2, G, az - 2, ax + 2, G, az + 7, 'polished_andesite')
    k.spiral(ax, az, G + 1, top, 'polished_andesite_slab', 'iron_block', r=2, turn=((top - G) / 4) % 1)
    for y in range(12, top - 2, 7):
        k.set(ax, y, az, 'sea_lantern')
        for q in ((ax - 4, az), (ax + 4, az), (ax, az + 4), (ax, az - 4)):
            if y > 14 and not k.empty(q[0], y, q[1]):
                k.set(q[0], y, q[1], 'glass').set(q[0], y + 1, q[1], 'glass')
    k.fill(ax - 2, top + 7, az - 2, ax + 2, top + 10, az + 2, 'polished_deepslate').fill(ax + 2, top + 1, az - 2, ax + 2, top + 6, az - 2, 'polished_deepslate')
    k.air(ax + 1, top + 1, az - 2, ax + 1, top + 10, az - 2).ladder(ax + 1, az - 2, top + 1, top + 10, 'west', None)
    for y in range(top + 1, top + 11):
        k.set(ax + 2, y, az - 2, 'polished_deepslate')
    ry = top + 15
    k.lump((ax - 9, ry - 9, az - 3, ax + 9, ry + 9, az + 3), lambda x, y, z: math.hypot(math.hypot(x - ax, y - ry) - 5.6, z - az) - 1.75, iron)
    k.air(ax - 2, top + 11, az - 2, ax + 2, top + 13, az + 2)

    # its chain, from the ring down to the quay and half way round
    def links(path, long=8.0, wide=5.0, thick=1.05):
        gone, marks, last = 0.0, [], path[0]
        for q in path[1:]:
            step = math.dist(q, last)
            while len(marks) * (long - 2 * thick - 0.6) < gone + step:
                t = (len(marks) * (long - 2 * thick - 0.6) - gone) / step
                marks.append(([last[i] + (q[i] - last[i]) * t for i in range(3)], [(q[i] - last[i]) / step for i in range(3)]))
            gone, last = gone + step, q
        for i, (m, d) in enumerate(marks):
            side = (-d[2], 0.0, d[0])
            w = math.hypot(*side) or 1.0
            side = [v / w for v in side]
            if i % 2:
                side = [d[1] * side[2] - d[2] * side[1], d[2] * side[0] - d[0] * side[2], d[0] * side[1] - d[1] * side[0]]

            def link(x, y, z, m=m, d=d, side=side):
                q = (x - m[0], y - m[1], z - m[2])
                u, v = sum(q[j] * d[j] for j in range(3)), sum(q[j] * side[j] for j in range(3))
                n = math.sqrt(max(0.0, sum(j * j for j in q) - u * u - v * v))
                du = max(0.0, abs(u) - (long - wide) / 2)
                return min(math.hypot(math.hypot(du, v) - wide / 2 + thick, n) - thick, max(math.hypot(u, n) - thick * 0.8, abs(v) - wide / 2 + thick))
            r = 6
            k.lump((round(m[0]) - r, max(G + 1, round(m[1]) - r), round(m[2]) - r, round(m[0]) + r, round(m[1]) + r, round(m[2]) + r), link, iron)
    round_ = [(C + 37.4 * math.cos(a), G + 2.2, CZ + 37.4 * math.sin(a)) for a in [-0.62 + i * 0.12 for i in range(4)]] + [(C + 37.4 * math.cos(a), G + 2.2, CZ + 37.4 * math.sin(a)) for a in [0.26 + i * 0.12 for i in range(5)]]
    links(smooth([(ax + 5, ry - 1, az), (ax + 15, ry - 20, az + 2), (ax + 24, 20, az + 9), (C + 35, 9, CZ - 27)] + round_[:4], 14))
    links(round_[4:])

    # what ships were tied to. One of them has a door.
    for a, kind in ((0.88, 0), (2.36, 1), (3.95, 0)):
        x, z = round(C + 38 * math.cos(a)), round(CZ + 38 * math.sin(a))
        k.solid((x - 7, G, z - 7, x + 7, G + 12, z + 7), lambda px, y, pz: math.hypot(px - x, pz - z) - lerp([(G, 4.6), (G + 1, 4.6), (G + 1.5, 3.8), (G + 7, 3.6), (G + 7.6, 5), (G + 9, 5.2), (G + 10.4, 3.6), (G + 11, 2)], y), [iron], 'air' if kind else 'polished_deepslate')
        k.fill(x - 2, G, z - 2, x + 2, G, z + 2, 'spruce_planks')
        if kind:
            k.air(x + 3, G + 1, z - 1, x + 6, G + 2, z - 1).bed(x - 1, G + 1, z + 1, 'west', 'cyan').set(x - 2, G + 1, z - 1, 'barrel[facing=up]').set(x - 2, G + 2, z - 1, LAMP).lamps(G + 6, (x, z))
            k.loot(x, G + 1, z - 2, 'south', kind='barrel')

    # the lock: two piers, two gates that were left ajar and a chamber with the way down in it
    W0, W1, back_ = 42, 62, 103
    for z in range(77, 90):
        for x in range(W0 + 1, W1):
            k.air(x, 1, z, x, 30, z).set(x, 0, z, 'polished_andesite' if (x + z) % 4 else POOL)
    H = 24
    for x0, x1 in ((34, 42), (62, 70)):
        k.fill(x0, 0, 86, x1, H, back_, {'stone_bricks': 5, 'mossy_stone_bricks': 1, 'polished_andesite': 2})
        for y in (G, 12, H):
            k.fill(x0 - (y == H), y, 86 - (y == H), x1 + (y == H), y, back_ + (y == H), 'smooth_stone')
        for x in range(x0, x1 + 1):
            for z in range(86, back_ + 1):
                for y in range(0, 13):
                    if (x in (x0, x1) or z in (86, back_)) and grain(x, y, z, 1.2) > 0.1 + y * 0.06:
                        k.set(x, y, z, ROCK if grain(x, y, z, 2.2) > 0 else 'mossy_stone_bricks')
        for z in range(85, back_ + 2):
            for x in (x0 - 1, x1 + 1):
                k.set(x, H + 1, z, 'stone_brick_wall')
        for x in range(x0 - 1, x1 + 2):
            k.set(x, H + 1, 85, 'stone_brick_wall').set(x, H + 1, back_ + 1, 'stone_brick_wall')
    k.fill(W0 + 1, 0, 90, W1 - 1, 0, back_, 'polished_andesite').air(W0 + 1, 1, 90, W1 - 1, H + 6, back_ - 3)
    k.fill(W0 + 1, 1, back_ - 2, W1 - 1, 17, back_, {'stone_bricks': 4, 'mossy_stone_bricks': 1}).fill(W0 + 1, 18, back_ - 2, W1 - 1, 18, back_, 'smooth_stone').fill(W0 + 1, 19, back_ - 2, W1 - 1, 19, back_ - 2, 'stone_brick_wall').fill(W0 + 1, 19, back_, W1 - 1, 19, back_, 'stone_brick_wall')
    k.print_('LOW', C, 11, back_ - 3, 'north', 'white_concrete')
    for x in range(W0 + 1, W1):
        for y in range(1, 10):
            if grain(x, y, 4, 1.3) > 0.1 and k.name(x, y, back_ - 2) in ('stone_bricks', 'mossy_stone_bricks'):
                k.set(x, y, back_ - 2, 'dark_prismarine' if y < 6 else ROCK)
    # How deep it was, painted on the piers by the foot.
    for i, t in enumerate('2468'):
        for x in (38, 66):
            k.print_(t, x, 1 + G + i * 5, 85, 'north', 'white_concrete')
    for s, hx in ((1, W0 + 1), (-1, W1 - 1)):
        turn = math.radians(62)
        d = (s * math.cos(turn), -math.sin(turn))
        for x in range(W0 - 1, W1 + 2):
            for z in range(72, 90):
                u, v = (x - hx) * d[0] + (z - 87) * d[1], (x - hx) * -d[1] * s + (z - 87) * d[0] * s
                if -0.5 <= u <= 10.4 and abs(v) <= 1.1:
                    for y in range(1, H + 1):
                        k.set(x, y, z, 'iron_block' if y in (3, 4, 12, 13, 21, 22) else 'dark_oak_log[axis=y]' if u < 1 or u > 9.4 else ROCK if y < 9 and grain(x, y, z) > 0.15 else 'spruce_planks' if y % 4 else 'dark_oak_planks')
                if -1.5 <= u <= 10.8 and abs(v) <= 2.2:
                    k.set(x, H + 1, z, 'spruce_planks' if abs(v) < 1.4 else 'spruce_fence')
                    if abs(v) >= 1.4:
                        k.set(x, H, z, 'spruce_planks').set(x, H + 1, z, 'spruce_fence')
                    else:
                        k.set(x, H, z, 'spruce_planks').set(x, H + 1, z, 'air')
    # The pier on the left is hollow: the pump, the store, and rungs to the wheel that works the gates.
    k.air(36, G + 1, 88, 40, 11, 101).air(36, 13, 88, 40, H - 1, 101).fill(36, G, 88, 40, G, 101, 'spruce_planks').fill(36, 12, 88, 40, 12, 101, 'spruce_planks')
    k.air(33, G + 1, 98, 35, G + 3, 99).fill(33, G + 1, 97, 33, G + 4, 97, 'smooth_stone').fill(33, G + 1, 100, 33, G + 4, 100, 'smooth_stone').fill(33, G + 4, 98, 33, G + 4, 99, 'smooth_stone')
    k.ladder(40, 101, G + 1, H, 'north').set(40, H, 101, 'ladder[facing=north]').air(40, H + 1, 101, 40, H + 2, 101)
    k.fill(36, G + 1, 88, 36, G + 1, 92, 'iron_block').fill(36, G + 2, 89, 36, G + 4, 89, 'cut_copper').fill(36, G + 2, 91, 36, G + 4, 91, 'cut_copper').fill(36, G + 5, 88, 36, G + 5, 92, 'cut_copper').wheel(37, G + 3, 95, 2, 'x', 'red_concrete', 'iron_bars', 'iron_block').set(40, G + 1, 88, 'barrel[facing=up]').set(40, G + 1, 89, 'barrel[facing=west]').set(40, G + 2, 88, LAMP)
    k.crates(37, 13, 89, 5, ('barrel[facing=up]', 'spruce_planks', 'hay_block[axis=x]')).set(36, 13, 100, 'white_wool').set(36, 14, 100, 'white_wool').set(37, 13, 100, 'red_wool').bed(36, 13, 96, 'south', 'cyan')
    for y in (G + 4, 16):
        for z in (90, 95):
            k.fill(34, y, z, 35, y + 2, z, 'glass_pane').fill(41, y, z, 42, y + 2, z, 'glass_pane')
    k.lamps(11, (38, 92), (38, 98)).lamps(H - 1, (38, 91), (38, 97))
    for x, far in ((33, 34), (71, 70)):
        for z in range(88, back_ + 1, 5):
            if not (x == 33 and z == 98):
                k.fill(x, 0, z, x, H - 2, z, 'polished_andesite').set(x, H - 1, z, 'stone_brick_stairs[half=top,facing=%s]' % ('east' if x < C else 'west'))
    k.wheel(38, H + 6, 92, 4, 'z', 'dark_oak_planks', 'spruce_planks', 'iron_block').fill(36, H + 1, 90, 40, H + 1, 94, 'stone_bricks').fill(37, H + 2, 91, 37, H + 6, 91, 'spruce_planks').fill(39, H + 2, 91, 39, H + 6, 91, 'spruce_planks').fill(37, H + 2, 93, 37, H + 6, 93, 'spruce_planks').fill(39, H + 2, 93, 39, H + 6, 93, 'spruce_planks')
    # Steps on the quay side to the pier on the right, and on it the house of whoever opened them.
    k.flight(72, G + 1, 104, 'north', H - G, 3, 'stone_brick_stairs', under='stone_bricks').fill(71, H, 83, 74, H, 84, 'stone_bricks').air(71, H + 1, 83, 74, H + 3, 86).fill(63, H, 83, 70, H, 84, 'stone_bricks').fill(63, H + 1, 83, 74, H + 1, 83, 'stone_brick_wall').fill(75, H + 1, 83, 75, H + 1, 85, 'stone_brick_wall').fill(75, H, 83, 75, H, 85, 'stone_bricks').set(71, H + 1, 87, 'stone_brick_wall')
    k.fill(63, H + 1, 84, 71, H + 3, 86, 'air')
    for z in range(86, 105):
        k.fill(71, 0, z, 71, min(H - 2, H + 85 - z), z, 'stone_bricks')
    k.fill(62, H + 1, 91, 70, H + 5, 102, 'white_concrete').air(63, H + 1, 92, 69, H + 5, 101)
    for x, z in ((62, 91), (70, 91), (62, 102), (70, 102), (62, 97), (70, 97)):
        k.fill(x, H + 1, z, x, H + 5, z, 'dark_prismarine')
    k.gable(62, 91, 70, 102, H + 6, 'dark_prismarine_stairs', 'white_concrete', axis='z', over=1, ridge='dark_prismarine')
    k.door(66, H + 1, 91, 'north', 'spruce_door').fill(64, H + 2, 91, 64, H + 3, 91, 'glass_pane').fill(68, H + 2, 91, 68, H + 3, 91, 'glass_pane').fill(62, H + 2, 93, 62, H + 3, 95, 'glass_pane').fill(62, H + 2, 99, 62, H + 3, 100, 'glass_pane').fill(70, H + 2, 93, 70, H + 3, 95, 'glass_pane')
    k.bed(68, H + 1, 100, 'south', 'cyan').desk(65, H + 1, 101, 'north', 3, 'spruce').set(69, H + 1, 97, 'smoker[facing=west,lit=true]').set(69, H + 1, 98, 'barrel[facing=up]').set(63, H + 1, 96, 'cartography_table').lamps(H + 6, (66, 94), (66, 99))
    k.fill(66, H + 12, 96, 66, H + 13, 96, 'iron_block').set(66, H + 14, 96, 'sea_lantern').set(66, H + 15, 96, 'lightning_rod')
    for x in (W0 + 1, W1 - 1):
        for z in (92, 96, 100 - 1):
            k.set(x + (-1 if x < C else 1), 6, z, 'sea_lantern')
    # Lamps on the quay, and the sand it was all dug out of.
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        x, z = round(C + 38.4 * math.cos(a)), round(CZ + 38.4 * math.sin(a))
        if k.name(x, G, z) and k.empty(x, G + 1, z) and not (z > 80 and abs(x - C) < 22):
            k.lamp(x, G + 1, z, 5, 'dark_oak_fence', foot='stone_brick_wall')

    def reach(x, z):
        d = math.hypot(x - C, z - CZ)
        return 9 if d < 39.6 or W0 < x < W1 and 76 < z <= back_ else max(d / 52.5, abs(z - 55) / 53.5) if z < 90 else max(abs(x - C) / 40, abs(z - 55) / 53.5)
    shore(k, reach, y=G)
    k.lair((C, 1, CZ), (C, 1, 94))
    k.stand(30, 1, 58, yaw=270, look='keelback')
    k.loot(ax, top + 11, az, 'south').loot(63, H + 1, 101, 'east')
    k.note(47, 1, 78, 'Last Entry', 'The tide goes out and stays out. There is one short moment in the middle when it is neither. That moment is still here.',
           'Do not ask it for the time. It will tell you.', facing='north')
    k.note(63, H + 1, 93, 'Lock Book', 'Both gates opened at a quarter past four to let the water in. It went the other way.',
           'I have left them as they were. If it comes back it will want to find them open.', facing='east')
    k.finish(ground=None)


# the deck chair

def deck_chair(c):
    k = Giant(c.build('lowtide_deck_chair', (108, 84, 104), 'a deck chair as high as a church, a flask and a book lying on its face. Whoever sat there got up at a quarter past four to see how far the sea had gone. The rails of the chair are the stairs, in the pocket at the back of it is what they left and there is a room in the cup of the flask'))
    seed(k, 'deck chair')
    X0, X1, BACK_, FRONT = 14, 58, 14, 88
    WOOD = {'stripped_oak_wood': 5, 'oak_planks': 2}
    MID = (X0 + X1) // 2
    # the frame that leans back. Its rails go up at half a right angle and are cut into steps
    for z in range(BACK_, FRONT + 1):
        top = 1 + FRONT - z
        for x0 in (X0, X1 - 4):
            for x in range(x0, x0 + 5):
                k.fill(x, max(1, top - 5), z, x, max(1, top - 1), z, WOOD)
                k.set(x, top, z, 'oak_stairs[facing=north]' if x0 < x < x0 + 4 else 'stripped_oak_wood')
    # The one that crosses it.
    for i in range(0, 121):
        z, y = 18 + i / 2, 1 + i * 0.3
        for x0 in (X0 + 5, X1 - 8):
            k.fill(x0, max(1, round(y) - 3), round(z), x0 + 3, max(1, round(y)), round(z), WOOD)
    top = FRONT + 1 - BACK_

    def round_bar(z, y, r, x0=X0, x1=X1):
        k.lump((x0, max(1, round(y - r) - 1), round(z - r) - 1, x1, round(y + r) + 1, round(z + r) + 1), lambda x, q, w: math.hypot(q - y, w - z) - r, WOOD)
    round_bar(BACK_ + 1, top - 2.5, 2.6, X0 + 5, X1 - 5)
    round_bar(78, 37, 2.6)
    round_bar(FRONT - 4, 3, 1.8)
    round_bar(20, 3, 1.8, X0 + 5, X1 - 5)
    k.fill(X0, top, BACK_ - 4, X1, top, BACK_ - 1, 'oak_planks')
    for x in range(X0, X1 + 1, 4):
        k.set(x, top + 1, BACK_ - 4, 'oak_fence')
    # the canvas, which still has the shape of somebody in it
    sling = smooth([(0, 38, 78), (0, 32, 71), (0, 27.6, 63), (0, 26, 55), (0, 28, 47), (0, 34, 40), (0, 43, 33), (0, 54, 26.5), (0, 65, 20.6), (0, top + 0.5, BACK_ + 1)], 26)
    back = {}
    for x in range(X0 + 9, X1 - 8):
        stripe = (x - MID + 200) % 9
        colour = 'red_wool' if stripe in (0, 1, 2, 7, 8) else 'white_wool' if stripe != 4 and stripe != 5 else 'yellow_wool'
        for q in sling:
            dent = 1.6 * max(0, 1 - ((x - MID) / 12) ** 2) * math.exp(-((q[2] - 54) / 14) ** 2)
            y, z = round(q[1] - dent), round(q[2])
            k.set(x, y, z, colour)
            back[y] = min(back.get(y, 99), z)
    # on the seat, a pair of sunglasses. One can see through them and everything is evening
    for s in (-1, 1):
        cx = MID + s * 6.2
        for x in range(MID - 14, MID + 15):
            for y in range(24, 39):
                d = math.hypot((x - cx) / 1.15, (y - 31) / 0.92 * (1.0 if y > 31 else 1.05))
                if d < 5.6:
                    k.set(x, y, 58 + round((31 - y) * 0.2), 'black_concrete' if d > 4.4 else 'brown_stained_glass')
        bar_ = smooth([(MID + s * 12, 34, 57), (MID + s * 12.4, 34, 48), (MID + s * 12.2, 33, 41)], 14)
        for q in bar_:
            k.set(q[0], q[1], q[2], 'black_concrete').set(q[0], q[1] - 1, q[2], 'black_concrete')
    k.fill(MID - 1, 32, 58, MID + 1, 33, 58, 'black_concrete')

    # the pocket at the back, where one keeps what one needs
    Y0, Y1 = 47, 64
    for y in range(Y0, Y1 + 1):
        z1 = min(back.get(y + j, 99) for j in (-1, 0, 1))
        for x in range(X0 + 10, X1 - 9):
            for z in range(12, z1):
                if y == Y0 or z == 12 or x in (X0 + 10, X1 - 10):
                    k.set(x, y, z, 'yellow_wool' if y in (Y1, Y1 - 1) else 'orange_wool' if (x + y) % 2 and y != Y0 else 'yellow_wool')
                else:
                    k.set(x, y, z, 'air')
    k.fill(MID, Y0, 12, MID, top, 12, 'stripped_oak_log[axis=y]').air(MID, Y0 + 1, 13, MID, top + 3, 13).ladder(MID, 13, Y0 + 1, top, 'south', 'stripped_oak_log[axis=y]')
    k.loot(X0 + 13, Y0 + 1, 15, 'east').set(X0 + 13, Y0 + 1, 18, LAMP).bed(X1 - 13, Y0 + 1, 15, 'east', 'yellow').set(X1 - 12, Y0 + 1, 17, 'barrel[facing=up]').set(X1 - 12, Y0 + 2, 17, LAMP).set(MID + 5, Y0 + 1, 14, 'crafting_table')
    k.fill(MID + 8, Y0 + 1, 21, MID + 10, Y0 + 9, 22, 'white_concrete').fill(MID + 8, Y0 + 10, 21, MID + 10, Y0 + 11, 22, 'light_blue_concrete').fill(MID - 9, Y0 + 1, 22, MID - 4, Y0 + 5, 22, 'red_concrete')
    for x in range(MID - 9, MID - 3):
        k.set(x, Y0 + 6, 22, 'red_concrete' if x % 2 else 'air').set(x, Y0 + 7, 22, 'red_concrete' if x % 2 else 'air')
    k.note(MID - 3, Y0 + 1, 17, 'In the pocket', 'Sun cream, a comb and the return half of a ticket. The ticket is for today. It has been for today for a long time.',
           'We looked in it for a name. There is only sand.', facing='north')

    # the flask. There is a stair in it, and the cup on top of it is a room
    FX, FZ = 86, 24
    side = [(1, 9.6), (3, 10), (34, 10), (38, 8.6), (41, 6.2), (43, 6.2)]

    def tartan(x, y, z):
        a = round((math.atan2(z - FZ, x - FX) + math.pi) * 10)
        if y in (1, 2, 34, 35):
            return 'light_gray_concrete'
        if a % 12 == 3 or y % 9 == 5:
            return 'yellow_wool' if a % 12 == 3 and y % 9 == 5 else 'white_wool'
        return 'green_wool' if a % 12 in (8, 9, 10) or y % 9 in (0, 1, 2) else 'red_wool'
    k.solid((FX - 11, 1, FZ - 11, FX + 11, 43, FZ + 11), lambda x, y, z: spun((x - FX, y, z - FZ), side), [tartan], 'air')
    k.disc(FX, 0, FZ, 9.6, 'light_gray_concrete')
    for y in range(41, 56):
        r = lerp([(41, 8.8), (55, 7.4)], y)
        for x in range(FX - 9, FX + 10):
            for z in range(FZ - 9, FZ + 10):
                d = math.hypot(x - FX, z - FZ)
                if d <= r:
                    k.set(x, y, z, 'smooth_quartz' if d > r - 1.1 or y == 55 or y == 41 and d > 6 else 'air')
    pipe(k, smooth([(FX + 7, 52, FZ), (FX + 12, 51, FZ), (FX + 13, 47, FZ), (FX + 8, 44, FZ)], 10), 0.9, 'smooth_quartz')
    twine(k, lambda y: (FX, FZ), 2.6, 5.4, 1, 41.5, 8.5, 2.3, 'quartz_slab')
    k.fill(FX, 1, FZ, FX, 42, FZ, 'iron_block')
    for x in range(FX - 7, FX + 8):
        for z in range(FZ - 7, FZ + 8):
            d = math.hypot(x - FX, z - FZ)
            if d < 7.6 and k.empty(x, 41, z) and (d > 5.6 or d < 2.4):
                k.set(x, 41, z, 'smooth_quartz')
    for a in (0.6, 2.2, 3.9, 5.4):
        for w in (-0.12, 0.0, 0.12):
            x, z = round(FX + 7.7 * math.cos(a + w)), round(FZ + 7.7 * math.sin(a + w))
            for y in (45, 46, 47):
                for i in range(2):
                    q = (round(FX + (8.3 - i) * math.cos(a + w)), y, round(FZ + (8.3 - i) * math.sin(a + w)))
                    if not k.empty(*q):
                        k.set(*q, 'white_stained_glass')
    for r in range(6, 13):
        for w in (-1, 0, 1):
            x, z = round(FX - r * 0.62 - w * 0.78), round(FZ + r * 0.78 - w * 0.62)
            k.air(x, 1, z, x, 3, z)
    k.loot(FX - 5, 42, FZ - 4, 'south', kind='barrel').set(FX - 4, 42, FZ - 5, LAMP).bed(FX + 4, 42, FZ - 4, 'north', 'red').set(FX + 5, 42, FZ + 3, 'barrel[facing=up]')

    # the book, face down so as not to lose the page
    BX, BZ0, BZ1 = 84, 54, 92
    for z in range(BZ0, BZ1 + 1):
        for x in range(BX - 21, BX + 22):
            u = abs(x - BX)
            y = 17 - u * 0.78 - 0.018 * u * u + (0.8 if u < 2 else 0)
            if y < 0.6:
                continue
            pages = BZ0 < z < BZ1 and u < 19.5
            for q in range(1, round(y) + 1):
                deep = y - q
                if deep < 1.0:
                    letters_ = 6 < u < 14 and z % 6 in (2, 3, 4) and BZ0 + 6 < z < BZ1 - 6
                    k.set(x, q, z, 'yellow_concrete' if z in (BZ0 + 3, BZ1 - 3) or letters_ and x < BX else 'blue_concrete')
                elif deep < 3.6 and pages:
                    k.set(x, q, z, 'smooth_quartz' if (round(deep) + u) % 3 else 'white_wool')
                elif deep >= 3.6:
                    k.set(x, q, z, 'air')
    k.fill(BX - 13, 0, BZ0 + 2, BX + 13, 0, BZ1 - 2, 'smooth_quartz')
    for z in range(BZ0 + 6, BZ1 - 5, 3):
        for x in range(BX - 11, BX + 12):
            if (x * 7 + z * 3) % 11 > 2 and x != BX:
                k.set(x, 0, z, 'gray_concrete')
    k.lamps(9, (BX, BZ0 + 8), (BX, BZ0 + 19), (BX, BZ0 + 30))
    k.bed(BX - 8, 1, BZ0 + 10, 'west', 'blue').bed(BX - 8, 1, BZ0 + 13, 'west', 'white').set(BX - 9, 1, BZ0 + 11, 'barrel[facing=up]').set(BX - 9, 2, BZ0 + 11, LAMP).table(BX + 4, 1, BZ0 + 16, 3, 2, 'oak', ('cake', '', 'candle[candles=2,lit=true]')).chair(BX + 3, 1, BZ0 + 16, 'east', 'oak_stairs').set(BX + 9, 1, BZ0 + 24, 'barrel[facing=west]').set(BX + 9, 1, BZ0 + 25, 'barrel[facing=up]').set(BX + 9, 1, BZ0 + 26, 'smoker[facing=west]').set(BX + 9, 1, BZ0 + 27, 'crafting_table')
    k.note(BX, 1, BZ1 - 6, 'Occupied', 'There was somebody in it. The sea went out at a quarter past four and they got up to see how far.',
           'Their book is on its face so as not to lose the page. It is page forty one. We have read it from underneath. The sea is in it.', facing='south')

    # and where they went. One foot is wetter than the other
    shore(k, lambda x, z: max(abs(x - 53.5) / 55, abs(z - 51.5) / 53))
    for i, (x, z) in enumerate(((30, 95), (43, 98))):
        for p in cells((x - 6, 0, z - 8, x + 6, 0, min(103, z + 8)), lambda a, y, b: min(math.hypot((a - x) / 3.0, (b - z + 3.4) / 3.4), math.hypot((a - x) / 2.7, (b - z - 3.2) / 3.4), abs(a - x - (0.8 if i else -0.8)) / 1.9 if abs(b - z) < 4 else 9) < 1 or min(math.hypot(a - x - (j - 2) * 1.5, b - z - 7.4 + abs(j - 2) * 0.5) for j in range(5)) < 0.8):
            k.set(*p, POOL if i else 'packed_mud')
            if k.name(p[0], 1, p[2]):
                k.set(p[0], 1, p[2], 'air')
    k.set(30, 1, 52, 'campfire[lit=true]').bench(28, 1, 48, 'south', 3, 'oak_stairs').set(40, 1, 50, 'barrel[facing=up]').set(40, 2, 50, LAMP)
    k.finish(ground=SAND)


# the ice cream

def ice_cream(c):
    k = Giant(c.build('lowtide_ice_cream', (106, 98, 106), 'an ice cream somebody dropped when they saw the sea go, with the point of its cone as high as a church. Two scoops have run out under it and the third rolled off. The stick of chocolate that was in it is the way in, a stair goes round the chocolate that ran down inside, and the best of a cone is where it always is, at the very end'))
    seed(k, 'cornet')
    CX, CZ, V0, LONG, R = 56, 56, 13, 82, 23
    WAFER, RIDGE, BAKED = 'stripped_oak_wood', 'jungle_planks', 'stripped_jungle_wood'
    VANILLA, BERRY, COCOA = {'smooth_quartz': 6, 'bone_block': 1}, {'pink_concrete': 7, 'pink_wool': 2, 'red_wool': 1}, {'brown_concrete': 5, 'brown_terracotta': 3, 'brown_wool': 1}
    LEAN = dict(pitch=-5, roll=9)
    into, out = turned((CX, V0, CZ), **LEAN), outof((CX, V0, CZ), **LEAN)

    def axis(y):
        """The middle of the cone at a height."""
        x, _, z = out(0, (y - V0) * 1.0165, 0)
        return x, z

    def wide(v):
        return R * (1 - v / LONG) + 1.2

    def pick(stuff):
        return k.rng.choices(list(stuff), list(stuff.values()))[0]

    # what has run out of it
    def pool(x, z):
        a, d = math.atan2(z - CZ, x - CX), math.hypot(x - CX, z - CZ)
        return d - (34 + 4 * math.sin(a * 3 + 1) + 3 * math.sin(a * 5 - 0.6) + 1.5 * math.sin(a * 11))
    for x in range(106):
        for z in range(15, 106):
            if pool(x, z) < 0:
                g = grain(x, 0, z, 3.4)
                k.set(x, 1, z, pick(BERRY if g > 0.12 else VANILLA))
    k.lump((CX - 32, 1, CZ - 32, CX + 32, 24, CZ + 32), lambda x, y, z: math.sqrt(((x - CX) / 29) ** 2 + ((y - 4) / 13) ** 2 + ((z - CZ) / 28) ** 2) - 1 + 0.05 * grain(x, y, z, 2.6), lambda x, y, z: pick(BERRY))
    k.lump((CX - 30, 8, CZ - 30, CX + 30, 26, CZ + 30), lambda x, y, z: math.sqrt(((x - CX - 1) / 26.5) ** 2 + ((y - 15) / 6.6) ** 2 + ((z - CZ) / 26) ** 2) - 1 + 0.05 * grain(x + 40, y, z, 2.4), lambda x, y, z: pick(VANILLA))

    # the cone, mouth down, with half its paper still on
    for x in range(CX - 28, CX + 42):
        for y in range(8, 98):
            for z in range(CZ - 36, CZ + 28):
                u, v, w = into(x, y, z)
                if not -3 <= v <= LONG:
                    continue
                d, a = math.hypot(u, w) - wide(v), math.atan2(w, u)
                if d > 2.2:
                    continue
                turn_ = a / TAU * 12
                net = (turn_ + v / 13) % 1 < 0.17 or (turn_ - v / 13) % 1 < 0.17
                paper = -2 < v < 19 + 2.2 * math.sin(a * 7) + 1.4 * math.sin(a * 13 + 1) and not 0.2 < a < 1.3
                if d > 1.0:
                    if paper:
                        k.set(x, y, z, 'light_blue_concrete' if (a / TAU * 26) % 1 < 0.5 else 'white_concrete')
                elif d > 0:
                    if paper or net and v < LONG - 5:
                        k.set(x, y, z, 'white_concrete' if paper else RIDGE)
                elif d > (-2.2 if v < 63 else -1.1):
                    k.set(x, y, z, BAKED if grain(x, y, z, 3) > 0.5 else WAFER)
                elif v > 63:
                    k.set(x, y, z, pick(COCOA))
                elif v > 13 + 1.6 * grain(x, 0, z, 3):
                    k.set(x, y, z, 'air')

    # the third scoop rolled a little way
    BX, BZ = 17, 64
    for x in range(1, 38):
        for z in range(44, 86):
            a, d = math.atan2(z - BZ, x - BX), math.hypot(x - BX, z - BZ)
            if d < 14.5 + 1.6 * math.sin(a * 4) + 1.2 * math.sin(a * 7 + 2) and k.empty(x, 1, z):
                k.set(x, 1, z, pick(COCOA))
    k.lump((BX - 16, 1, BZ - 16, BX + 16, 24, BZ + 16), lambda x, y, z: math.sqrt(((x - BX) / 13.0) ** 2 + ((y - 8.5) / 11.5) ** 2 + ((z - BZ) / 13.0) ** 2) - 1 + 0.05 * grain(x, y, z + 9, 2.2), lambda x, y, z: pick(COCOA))

    # the stick of chocolate that was in it
    F0, F1 = (20, 5, 99), (CX - 8, 6, CZ + 15)
    far = [F1[i] - F0[i] for i in range(3)]
    long_ = math.sqrt(sum(v * v for v in far))
    ax = [v / long_ for v in far]
    flat = math.hypot(ax[0], ax[2])
    for x in range(8, CX + 4):
        for z in range(CZ + 4, 106):
            for y in range(1, 15):
                p = (x - F0[0], y - F0[1], z - F0[2])
                t = sum(p[i] * ax[i] for i in range(3))
                q = (p[2] * ax[0] - p[0] * ax[2]) / flat
                h = p[1] - t * ax[1]
                a = math.atan2(h, q)
                if not -2.4 * grain(q * 3, h * 3, 0, 2) - 1 <= t <= long_:
                    continue
                r = 6.0 + 0.8 * math.sin(a * 9 + t * 0.13) + 0.45 * math.sin(a * 17 - t * 0.3)
                d = math.hypot(q, h)
                if d <= r:
                    fold = math.sin(a * 9 + t * 0.13) + 0.5 * grain(x, y, z, 1.5)
                    k.set(x, y, z, 'brown_wool' if fold > 0.8 else 'brown_concrete' if fold > -0.2 else 'brown_terracotta')
    # The way through it, half a block up at a time, into the cold under the cone.
    for x in range(8, CX + 4):
        for z in range(CZ + 4, 106):
            px, pz = x - F0[0], z - F0[2]
            t, q = (px * far[0] + pz * far[2]) / math.hypot(far[0], far[2]), (pz * far[0] - px * far[2]) / math.hypot(far[0], far[2])
            if -7 < t < 46 and abs(q) <= 1.6:
                k.air(x, 3, z, x, 6 if abs(q) > 1 else 7, z)
                if k.empty(x, 2, z) and t > -2:
                    k.set(x, 2, z, 'brown_concrete')
    for x, y, z in cells((CX - 20, 3, CZ - 20, CX + 20, 18, CZ + 20), lambda x, y, z: math.sqrt(((x - CX) / 18.5) ** 2 + ((y - 6) / 10) ** 2 + ((z - CZ) / 18.5) ** 2) + 0.04 * grain(x, y, z, 2) <= 1):
        k.set(x, y, z, ('packed_ice' if grain(x, 0, z, 2.2) > 0.35 else 'snow_block') if y == 3 else 'air')

    # floors of wafer in the cone and a stair round what ran down inside it
    for y in (28, 43, 59, 77):
        for x in range(CX - 24, CX + 36):
            for z in range(CZ - 30, CZ + 24):
                u, v, w = into(x, y, z)
                if math.hypot(u, w) - wide(v) <= -2.0:
                    k.set(x, y, z, pick(COCOA) if y == 77 else 'smooth_sandstone' if (x + z) % 5 == 0 or (x - z) % 5 == 0 else 'birch_planks')
    for y in range(4, 82):
        x, z = axis(y)
        k.disc(round(x), y, round(z), 1.0, pick(COCOA))
    turn_ = twine(k, axis, 1.3, 4.3, 4, 59.5, 9, 0.4, 'birch_slab')
    k.hollow((CX, 78, CZ - 14, CX + 20, 82, CZ + 4), lambda x, y, z: math.hypot(into(x, y, z)[0], into(x, y, z)[2]) - (3.4 if y < 81 else 2.4))
    twine(k, axis, 1.3, 3.1, 60, 77.5, 8, turn_(59.5) + 1.1, 'birch_slab')
    # It cracked when it fell. A piece of it hangs out and holds.
    for x in range(CX - 14, CX + 24):
        for y in range(46, 76):
            for z in range(CZ - 36, CZ):
                u, v, w = into(x, y, z)
                a, r = math.atan2(w, u), math.hypot(u, w)
                gap = (a + math.pi / 2 - 0.10 * math.sin(v * 0.9) - 0.05 * math.sin(v * 2.3)) * r
                if 34 < v < 61 and -3.4 < r - wide(v) < 2.4 and abs(gap) < 0.5 + 1.5 * math.sin(math.pi * (v - 34) / 27) and y != 59:
                    k.set(x, y, z, 'air')
    x, z = axis(59)
    EX, EZ = round(x), round(z)
    for i in range(-2, 3):
        for j in range(9, 16 - abs(i)):
            k.set(EX + i, 59, EZ - j, WAFER).air(EX + i, 60, EZ - j, EX + i, 62, EZ - j)

    # the stick, with the first half of what it has to say on it. The other half is where it always is
    ask, broad = pixels('WHAT DID THE SEA SAY')
    for x in range(9, 101):
        y = 1 + round((x - 9) * 5.4 / 91)
        round_ = 4.6 - max(0, 13 - x) * 0.9 - max(0, x - 96) * 0.9
        for z in range(2, 13):
            if abs(z - 7) <= round_:
                k.set(x, y, z, 'brown_terracotta' if (x - 55 + broad // 2, z - 5) in ask else ('stripped_birch_wood[axis=x]' if (z * 7 + x // 9) % 5 else 'birch_planks'))
                if y > 1:
                    k.set(x, y - 1, z, 'birch_planks')
    k.lump((90, 1, 0, 105, 7, 16), lambda x, y, z: math.sqrt(((x - 97) / 6.0) ** 2 + ((y - 1) / 4.4) ** 2 + ((z - 8) / 5.6) ** 2) - 1, {ROCK: 3, POOL: 1}, soft=True)

    # what was left of the money
    for (ox, oy, oz), pitch, yaw, face, rim, said in (((91, 1, 90), 0, 20, 'waxed_cut_copper', 'waxed_copper_block', '2'), ((90, 6, 62), 48, -30, 'iron_block', 'light_gray_concrete', '10')):
        flat_ = turned((ox, oy, oz), yaw=yaw, pitch=pitch)
        lit, broad = pixels(said)
        for x, y, z in cells((ox - 10, 1, oz - 10, ox + 10, 16, oz + 10), lambda x, y, z: abs(flat_(x, y, z)[1]) <= 0.8 and math.hypot(flat_(x, y, z)[0], flat_(x, y, z)[2]) <= 9):
            u, v, w = flat_(x, y, z)
            dot = (math.floor(u / 2 + broad / 2), math.floor(w / 2 + 2.5)) in lit
            k.set(x, y, z, rim if math.hypot(u, w) > 7.6 or dot else face)

    # wasps. There are always wasps
    def wasp(o, yaw, pitch=0.0, roll=0.0):
        f = turned(o, yaw, pitch, roll)
        for x, y, z in cells(tuple(math.floor(v - 9) if i < 3 else math.ceil(v + 9) for i, v in enumerate(o + o)), lambda x, y, z: True):
            if not (0 <= x < 106 and 1 <= y < 98 and 0 <= z < 106):
                continue
            u, v, w = f(x, y, z)
            tail = math.sqrt((u / 2.2) ** 2 + ((v - 2.6 + (w + 4) * -0.12) / 2.1) ** 2 + ((w + 4.4) / 4.4) ** 2)
            if tail <= 1:
                k.set(x, y, z, 'yellow_concrete' if math.floor(w + 40) % 3 else 'black_concrete')
            elif math.dist((u, v, w), (0, 3, 1.6)) <= 2.2:
                k.set(x, y, z, 'black_concrete' if v > 3.4 else 'yellow_concrete')
            elif math.dist((u, v, w), (0, 2.8, 4.8)) <= 1.5:
                k.set(x, y, z, 'black_concrete' if abs(u) < 0.8 or v > 3.6 else 'yellow_concrete')
            elif abs(v - 4.6 - abs(u) * 0.25) < 0.6 and 1 < abs(u) < 5.6 and abs(w + 2.6 + abs(u) * 0.5) < 2.2 and k.empty(x, y, z):
                k.set(x, y, z, 'light_gray_stained_glass')
            elif abs(abs(u) - 2.6) < 0.6 and 0 <= v < 2 and round(w) in (-1, 1, 3) and k.empty(x, y, z):
                k.set(x, y, z, 'black_concrete')
    wasp((78, 2, 80), 140)
    wasp((BX - 1, 20, BZ - 2), 60)
    wasp((62, 45, 69), 180, pitch=90)
    # Hundreds and thousands.
    CREAM = ('pink_concrete', 'pink_wool', 'red_wool', 'smooth_quartz', 'bone_block')
    for _ in range(150):
        a, r = k.rng.uniform(0, TAU), k.rng.uniform(20, 38)
        x, z = round(CX + r * math.cos(a)), round(CZ + r * math.sin(a))
        y = next((y for y in range(24, 0, -1) if not k.empty(x, y, z)), 0)
        if y and k.name(x, y, z) in CREAM and k.name(x + 1, y, z) in CREAM + ('', 'air'):
            dx, dz = k.rng.choice(((2, 0), (0, 2), (2, 1), (1, 2), (2, -1)))
            k.line((x - dx, y + 1, z - dz), (x + dx, y + 1, z + dz), k.rng.choice(('light_blue_concrete', 'lime_concrete', 'yellow_concrete', 'orange_concrete', 'red_concrete', 'purple_concrete')))

    # who keeps cool in there
    def at(y, r, a):
        x, z = axis(y)
        return round(x + r * math.cos(a)), round(z + r * math.sin(a))
    for i, a in enumerate((0.35, 1.0, 2.0, 2.9, 3.8, 4.7, 5.6)):
        x, z = at(4, 14.5, a)
        k.fill(x, 4, z, x, 4 + i % 2, z, 'barrel[facing=up]').set(x, 5 + i % 2, z, LAMP)
    for a, n, stuff in ((0.7, 3, 'packed_ice'), (2.45, 4, 'blue_ice'), (4.25, 3, 'packed_ice')):
        x, z = at(4, 13, a)
        k.fill(x - 1, 4, z - 1, x + n - 2, 3 + n - 1, z + n - 2, stuff)
    for a, way, colour in ((6.0, 'east', 'light_blue'), (3.3, 'west', 'white'), (5.1, 'north', 'pink')):
        x, z = at(4, 12.5, a)
        k.bed(x, 4, z, way, colour)
    x, z = at(4, 9, 1.55)
    k.note(x, 4, z, 'Flavours', 'Strawberry at the bottom and vanilla on top of it. The chocolate went its own way.\\nIt has not got any smaller since a quarter past four. We have stopped hurrying.', facing='south')
    for a in (0.2, 1.45, 2.7, 3.95, 5.2):
        x, z = at(29, 11.5, a)
        k.table(x - 1, 29, z - 1, 3, 2, 'birch', (LAMP, 'cake', 'flower_pot'), 'birch_stairs')
    x, z = at(44, 0, 0)
    for dx, dz, way, colour in ((8, -3, 'east', 'pink'), (8, 0, 'east', 'white'), (8, 3, 'east', 'brown'), (-8, -3, 'west', 'pink'), (-8, 0, 'west', 'white'), (-8, 3, 'west', 'brown'), (-2, 8, 'south', 'light_blue'), (2, 8, 'south', 'light_blue'), (-2, -8, 'north', 'light_blue'), (2, -8, 'north', 'light_blue')):
        k.bed(x + dx, 44, z + dz, way, colour)
    for dx, dz in ((9, -5), (9, 5), (-9, -5), (-9, 5), (0, 10), (0, -10)):
        k.set(x + dx, 44, z + dz, 'barrel[facing=up]').set(x + dx, 45, z + dz, LAMP)
    # Where it cracked one can look out, and what one sees is the first half of a joke.
    x, z = at(60, 0, 0)
    k.bench(x - 2, 60, z - 6, 'north', 3, 'birch_stairs').set(x + 5, 60, z - 5, 'barrel[facing=up]').set(x + 5, 61, z - 5, LAMP).set(x - 6, 60, z + 4, 'barrel[facing=up]').set(x - 6, 61, z + 4, LAMP)
    k.loot(x + 6, 60, z + 3, 'west', kind='barrel')
    k.note(x + 3, 60, z - 7, 'From the Crack', 'From up here one can read what is on the stick. The answer is on the other side of it. It always is.\\nI have been up here since a quarter past four with the first half of a joke.', facing='south')
    # The best of it.
    k.loot(64, 78, 48, 'south').set(66, 78, 48, 'brown_concrete').set(66, 79, 48, LAMP)
    k.note(62, 78, 51, 'The Last Bite', 'Everybody knows there is chocolate at the end. That is why we are leaving it till last.\\nWe have been leaving it till last for some time now.', facing='east')

    # Under the stick, in the scoop that got away and behind the money.
    k.note(88, 1, 7, 'The Other Side of the Stick', 'Nothing. It waved.\\nI have asked along the beach. That is what everybody saw.', facing='west')
    k.bed(82, 1, 9, 'east', 'white').set(85, 1, 10, 'barrel[facing=up]').set(85, 2, 10, LAMP).loot(88, 1, 5, 'west', kind='barrel')
    k.hollow((BX - 10, 3, BZ - 10, BX + 10, 13, BZ + 10), lambda x, y, z: math.sqrt(((x - BX) / 8.4) ** 2 + ((y - 5) / 7) ** 2 + ((z - BZ) / 8.4) ** 2) - 1)
    k.air(BX - 1, 3, BZ + 6, BX + 1, 5, BZ + 17).fill(BX - 1, 2, BZ + 6, BX + 1, 2, BZ + 13, 'brown_concrete')
    k.bed(BX - 5, 3, BZ - 2, 'west', 'brown').bed(BX + 5, 3, BZ - 2, 'east', 'orange').set(BX - 5, 3, BZ + 1, 'crafting_table').set(BX + 6, 3, BZ + 1, 'barrel[facing=up]').set(BX + 6, 4, BZ + 1, LAMP).loot(BX, 3, BZ - 6, 'south', kind='barrel')
    k.fill(87, 1, 60, 96, 1, 65, 'smooth_quartz').bed(90, 2, 63, 'west', 'yellow').bed(90, 2, 61, 'west', 'light_gray').set(93, 2, 63, 'barrel[facing=up]').set(93, 3, 63, LAMP).set(94, 2, 62, 'crafting_table')
    shore(k, lambda x, z: max(abs(x - 52.5) / 54, abs(z - 52.5) / 54), edge=6)
    k.finish(ground=SHORE)
