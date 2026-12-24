"""The three large ones of The First Flight (F12): an umbrella, a lifeboat and a sheet of paper, each something that has no business to be lifted by a wind and was.
places_flight.py calls umbrella(c), lifeboat(c) and paper(c). The wind comes from the south, which is the high end of z."""

import math

from craft import Craft
from places_flight import ASH, ASH_X, ASH_Z, BLACK, BOARD, COVERT, DUST, LONG_X, LONG_Z, PLANK, POST, ROPE, SAND, SHADE, SHELL, TIP, VANE, WET, bags, coil, slope, wing
from places_kilnworld import finish

S = math.sqrt(0.5)
RED = {'red_wool': 9, 'red_concrete_powder': 1}
SEAM = 'red_nether_bricks'
HEM = 'crimson_planks'
STEEL = 'polished_andesite'
CROOK = 'stripped_mangrove_wood'


def near_line(p, a, b):
    """How far a point is from a stretch between two."""
    ab = [b[i] - a[i] for i in range(3)]
    t = max(0.0, min(1.0, sum((p[i] - a[i]) * ab[i] for i in range(3)) / sum(v * v for v in ab)))
    return math.dist(p, [a[i] + ab[i] * t for i in range(3)])


def rod(k, a, b, block, r=0.6):
    """A straight round bar."""
    lo = [int(min(a[i], b[i]) - r - 1) for i in range(3)]
    hi = [int(max(a[i], b[i]) + r + 2) for i in range(3)]
    for x in range(lo[0], hi[0]):
        for y in range(max(0, lo[1]), hi[1]):
            for z in range(lo[2], hi[2]):
                if near_line((x, y, z), a, b) <= r:
                    k.set(x, y, z, block)
    return k


def taut(k, a, dx, dz, down=1, line=ROPE):
    """A rope from a place down at a slope of one to a peg in the ground. It passes behind whatever is in its way."""
    x, y, z = a
    while y > 0:
        k.soft(x, y, z, line % slope(-dx, -dz))
        x, y, z = x + dx, y - down, z + dz
    k.set(x, 0, z, ASH).set(x, 1, z, ASH).set(x + dx, 1, z + dz, 'spruce_slab[type=bottom]')
    return x, z


def lit(k, *spots, late=None):
    """Finishes a drawing and puts a light nobody can see, dimmer than a lamp, where somebody would not find their way. late draws what is meant to hang in the air."""
    done = finish(k)
    if late:
        late()
    for x, y, z in spots:
        if k.b.grid.get((x, y, z)) in (None, 'air'):
            k.set(x, y, z, 'light[level=11]')
    return done


def umbrella(c):
    """An open umbrella as wide as a street is long lies on the beach with its point to the wind. What is built in the lee of it holds on to its ribs: a plank shed under
    the stick, a bunk house and a sewing loft on posts, a gallery with a window cut in the cloth and, past the last step up the stick, a perch outside beside the point."""
    W, H, D = 93, 54, 92
    k = Craft(c.build('flight_shed', (W, H, D), 'where the people who were sent live. Their first shed blew away in the first night. In the morning an umbrella came up the beach with nobody under it, open and as big as a '
                                                'chapel, and they put as many ropes on it as on the machine and built the next shed in the lee of it.'))
    cx, ya, za = 46, 35, 48
    R, rim, deep = 44.1, 34.0, 16.0
    full = math.atan2(rim, R - deep)

    def place(u, v, dx=0.0):
        """Along the stick from the point of it, across it upwards and to the east."""
        return cx + dx, ya + (v - u) * S, za - (u + v) * S

    def cloth(psi, phi, off=0.0):
        """A spot on the cloth: how far out from the point and which way round, off blocks to the outside."""
        m = round(phi / 45) * 45
        d = math.radians(phi - m)
        out = (R + off) * math.sin(psi) * math.cos(math.radians(22.5)) / math.cos(d)
        return place(R - (R + off) * math.cos(psi), -out * math.cos(math.radians(phi)), out * math.sin(math.radians(phi)))

    def off(x, y, z):
        """How far outside the cloth a place is, how far out from the point, how far from the middle of its panel, and which panel."""
        dx, dy, dz = x - cx, y - ya, z - za
        u, v = (-dy - dz) * S, (dy - dz) * S
        phi = math.degrees(math.atan2(dx, -v))
        m = round(phi / 45) * 45
        out = math.hypot(v, dx) * math.cos(math.radians(phi - m)) / math.cos(math.radians(22.5))
        return math.hypot(out, u - R) - R, math.atan2(out, R - u), phi - m, m, u

    def under(x, y, z):
        """Whether a place is in the lee of the cloth."""
        dist, _, _, _, u = off(x, y, z)
        return dist < -1.3 or u > deep

    k.ground(DUST, edge=9)
    shell = {}
    for x in range(W):
        for y in range(1, H):
            for z in range(D):
                dist, psi, d, m, u = off(x, y, z)
                if abs(dist) <= 0.74 and -3 < u < deep + 3:
                    edge = full * (1 - 0.115 * (1 - (d / 22.5) ** 2))
                    if psi <= edge:
                        shell[x, y, z] = (psi, d, edge, m)
    for (x, y, z), (psi, d, edge, m) in shell.items():
        seam = (22.5 - abs(d)) / 57.3 * R * math.sin(psi) < 0.62
        block = SEAM if seam else HEM if (edge - psi) * R < 1.1 else RED
        # It has been mended with a piece of the spare wing.
        far, side = (psi - 0.55) * R, d / 57.3 * R * math.sin(psi)
        if m == -45 and abs(far) < 5.2 and abs(side) < 4.6:
            block = {VANE: 5, COVERT: 1} if abs(far) < 4.2 and abs(side) < 3.6 else 'brown_wool' if (x + y + z) % 2 else RED
        k.set(x, y, z, block)
    # The stick, its point, the collar that slides on it and the crook at the end.
    end = 43.3
    rod(k, place(0, 0), place(end, 0), 'stripped_dark_oak_wood', 1.6)
    rod(k, place(-1, 0), place(-5, 0), 'polished_deepslate', 1.0)
    rod(k, place(-5, 0), place(-8, 0), 'polished_deepslate', 0.5)
    q = 6.6
    hook = []
    ex, ey, ez = place(end, 0)
    for i in range(0, 206, 4):
        t = math.radians(i)
        a, b = math.sin(t), 1 - math.cos(t)
        hook.append((cx, ey + (-a + b) * S * q, ez - (a + b) * S * q))
    for a, b in zip(hook, hook[1:]):
        rod(k, a, b, CROOK, 1.75)
    rod(k, place(end - 1, 0), place(end + 1, 0), 'waxed_cut_copper', 2.1)
    # Eight ribs under the cloth and a stay to the middle of each from the collar.
    hub = place(22, 0)
    rod(k, place(20, 0), place(24, 0), 'waxed_cut_copper', 2.2)
    for i in range(8):
        phi = 22.5 + 45 * i
        for j in range(120):
            k.set(*[round(v) for v in cloth(full * j / 120, phi, -1.3)], STEEL)
        k.line(hub, cloth(full * 0.62, phi, -2.0), STEEL)
        k.set(*[round(v) for v in cloth(full * 1.02, phi, -0.6)], 'waxed_cut_copper')
    # The stick is their stair. It is got on to in the bend of the handle.
    low = {}
    for z in range(9, za - 4):
        ys = [y for y in range(1, 40) if not k.empty(cx, y, z) and k.get(cx, y, z) != 'air' and (z > 16 or y < 8)]
        low[z] = max(ys) if z < 19 else ya + z - za + 2
    foot = min(range(9, 16), key=lambda z: low[z])
    for z in range(foot, za - 4):
        for x in range(cx - 1, cx + 2):
            step = low[z] > low[z - 1] if z > foot else False
            if z <= foot + 1:
                k.set(x, low[z], z, CROOK)
            else:
                k.set(x, low[z], z, 'dark_oak_stairs[facing=south]' if step else 'dark_oak_slab[type=top]').air(x, low[z] + 1, z, x, low[z] + 3, z)
                if k.empty(x, low[z] - 1, z):
                    k.set(x, low[z] - 1, z, 'dark_oak_stairs[facing=north,half=top]')
    n = low[foot]
    for i in range(n):
        k.fill(cx - 2 - n + i, 1, foot, cx - 2 - n + i, i, foot + 1, 'spruce_planks') if i else None
        k.fill(cx - 2 - n + i, 1 + i, foot, cx - 2 - n + i, 1 + i, foot + 1, 'spruce_stairs[facing=east]')
    k.fill(cx - 2, 1, foot, cx - 2, n, foot + 1, 'spruce_planks').air(cx - 2, n + 1, foot, cx + 1, n + 3, foot + 1)

    # the ropes. Whoever sees them from the rail thinks of a tent.
    for side in (-1, 1):
        taut(k, (cx + side, 37, 51), side, 1)
        for phi in (67.5, 112.5):
            x, y, z = (round(v) for v in cloth(full * 1.03, side * phi, 0))
            taut(k, (x + side, y, z), 0, 1)
        x, y, z = (round(v) for v in cloth(full * 1.0, side * 157.5, 0))
        for h in range(2, y - 1):
            k.soft(x, h, z - 1, ROPE % 'y')
        k.set(x, y - 1, z - 1, STEEL).set(x, 0, z - 1, ASH).set(x, 1, z - 1, ASH)
    # Sand has banked up against the front of it, with a way in between.
    for x in range(14, 79):
        for z in range(56, 70):
            off_mid = abs(x - cx)
            high = 3.4 * (1 - abs(z - 60.5) / 8) * min(1, max(0, off_mid - 3.4) / 5) * min(1, max(0, 33 - off_mid) / 12) + 0.5 * math.sin(x * 0.9 + z * 0.4)
            for y in range(1, int(high) + 1):
                k.soft(x, y, z, DUST)
    for z in range(55, 72):
        for x in range(cx - 2, cx + 3):
            k.set(x, 0, z, PLANK if (x + z) % 7 else SAND)
        if z in (60, 64, 68):
            k.set(cx - 3, 1, z, 'spruce_fence').set(cx - 3, 2, z, 'lantern') if z != 64 else k.set(cx + 3, 1, z, 'spruce_fence').set(cx + 3, 2, z, 'lantern')
    for x, z in ((30, 60), (59, 61)):
        bags(k, x, 1, z, 5, 'x', 2)

    # the shed: boards on end, a low roof and the whole front swung up on two poles.
    x0, x1, z0, z1, wall = 37, 55, 31, 54, 6
    k.fill(x0, 0, z0 - 6, x1, 0, z1, PLANK)
    for z in range(z0 - 5, z1 + 1, 5):
        k.fill(x0 - 1, 0, z, x1 + 1, 0, z, LONG_X)
    for z in range(z0, z1 + 1):
        for x, out in ((x0, 'west'), (x1, 'east')):
            o = -1 if out == 'west' else 1
            k.fill(x, 1, z, x, wall, z, BOARD if (z * 5) % 7 else 'stripped_spruce_log[axis=y]')
            if (z - z0) % 5 == 0:
                k.fill(x + o, 1, z, x + o, wall, z, POST)
            else:
                k.set(x + o, 1, z, 'spruce_slab[type=bottom]')
    for x, o in ((x0, -1), (x1, 1)):
        for z in (z0 + 2, z0 + 12, z0 + 17):
            k.fill(x, 3, z, x, 4, z + 1, 'glass_pane').fill(x + o, 2, z, x + o, 2, z + 1, 'spruce_slab[type=top]').fill(x + o, 5, z, x + o, 5, z + 1, 'spruce_slab[type=bottom]')
    k.fill(x0, 1, z1, x1, wall, z1, BOARD)
    for x in range(x0 - 1, x1 + 2, 5):
        k.fill(x, 1, z1 + 1, x, wall, z1 + 1, POST) if abs(x - cx) > 2 else None
    k.air(cx - 1, 1, z1, cx, 2, z1).door(cx - 1, 1, z1, 'south', double=True).fill(cx - 2, 3, z1 + 1, cx + 1, 3, z1 + 1, 'spruce_slab[type=bottom]')
    half = (x1 - x0) / 2
    for z in range(z0 - 1, z1 + 2):
        for x in range(x0 - 2, x1 + 3):
            up = (half + 2 - abs(x - cx)) * 0.5
            y, top = wall + int(up), up % 1 >= 0.5
            if up >= 0:
                k.soft(x, y, z, 'dark_oak_slab[type=%s]' % ('top' if top else 'bottom'))
                if z in (z0, z1) and abs(x - cx) < half:
                    k.fill(x, wall + 1, z, x, y - 1, z, BOARD) if y > wall + 1 else None
    ridge = wall + int((half + 2) * 0.5)
    k.fill(x0, wall, z0, x1, wall, z0, LONG_X)
    for z in (z0 + 6, z0 + 12, z0 + 18):
        k.fill(x0, wall, z, x1, wall, z, LONG_X).fill(cx, wall + 1, z, cx, ridge - 1, z, POST)
    # The front, up on its poles.
    for z in range(z0 - 6, z0):
        k.fill(x0 + 1, wall + 1 if z > z0 - 4 else wall, z, x1 - 1, wall + 1 if z > z0 - 4 else wall, z, BOARD if z % 3 else LONG_X)
    for x in (x0 + 2, x1 - 2):
        k.fill(x, 1, z0 - 6, x, wall - 1, z0 - 6, 'spruce_fence')
    # The workshop in it. A rib of the spare wing is on the bench and the wing itself on its trestles, half in its cloth.
    k.fill(x0 + 1, 1, z0 + 1, x0 + 2, 1, z0 + 10, 'spruce_slab[type=top]')
    for z in (z0 + 1, z0 + 5, z0 + 10):
        k.set(x0 + 1, 1, z, 'spruce_planks')
    for i, z in enumerate(range(z0 + 2, z0 + 9)):
        k.set(x0 + 1, 2, z, 'birch_slab[type=bottom]' if i in (0, 1, 5, 6) else 'birch_trapdoor[facing=north,half=bottom,open=false]')
    k.set(x0 + 1, 2, z0 + 10, 'grindstone[face=floor,facing=east]').set(x0 + 1, 2, z0 + 1, 'lantern')
    for z in range(z0 + 1, z0 + 12):
        k.set(cx - 2, 2, z, ASH_Z).set(cx + 1, 2, z, ASH_Z)
        if z % 2 == 0:
            k.fill(cx - 1, 2, z, cx, 2, z, 'birch_slab[type=top]')
            if z < z0 + 6:
                k.fill(cx - 1, 3, z, cx, 3, z, 'white_carpet')
        elif z < z0 + 6:
            k.fill(cx - 1, 2, z, cx, 2, z, 'white_wool').fill(cx - 1, 3, z, cx, 3, z, 'white_carpet')
    for z in (z0 + 3, z0 + 9):
        for x in (cx - 2, cx + 1):
            k.set(x, 1, z, 'spruce_fence')
    for i in range(3):
        k.fill(x1 - 1, 1 + i, z0 + 2 + i, x1 - 1, 1 + i, z0 + 7 - i, 'white_wool' if i != 1 else 'red_wool')
    k.set(x1 - 1, 1, z0 + 9, 'fletching_table').set(x1 - 1, 1, z0 + 10, 'crafting_table').set(x1 - 1, 1, z0 + 1, 'barrel[facing=up]').set(x1 - 1, 2, z0 + 1, 'lantern')
    # Behind a wall with the sums on it, the room where they sit: a table for nine, a stove and the way out to the wind.
    zm = z0 + 13
    k.fill(x0 + 1, 1, zm, x1 - 1, wall, zm, BOARD).air(cx - 1, 1, zm, cx + 1, 3, zm)
    k.fill(x1 - 7, 2, zm - 1, x1 - 2, 4, zm - 1, 'black_concrete').fill(x1 - 7, 1, zm - 1, x1 - 2, 1, zm - 1, 'spruce_slab[type=top]')
    k.note(cx + 2, 1, zm - 1, 'Peg Log',
           'DAY 1. It is not on the ground. You can put a hand under it all the way along. Nobody likes that. We have sent for rope.',
           'DAY 2. Six ropes. It leaned on them a bit and stayed where it was, and that is a hand off the ground.',
           'DAY 5. Fourteen ropes. It has not moved. The sand under the pegs has. We walked round and measured and it is the beach that is being pulled.',
           'DAY 6. Lost a hat. It is over by the first dune, about head high.',
           'DAY 11. The feather is in the hollow by his right hand. It was dropped over a pass in E-12 and nobody knows how long it fell. The copying seems to think it still is.',
           'DAY 12. Suggestion from the cook: cut the ropes and see. Suggestion refused. DAY 13. Suggestion from everybody.', facing='north')
    k.table(cx - 5, 1, zm + 4, 9, 2, 'spruce', things=('candle[candles=3,lit=true]', 'flower_pot', 'candle[candles=2,lit=true]', 'cake'), chairs='spruce_stairs')
    k.set(x0 + 1, 1, zm + 1, 'barrel[facing=up]').set(x0 + 1, 1, zm + 2, 'barrel[facing=east]').set(x0 + 1, 2, zm + 1, 'lantern')
    k.shelves(x1 - 1, 1, zm + 3, 'west', 4, 4)
    for i in range(6):
        k.set(x0 + 1, 3, z1 - 1 - i, 'tripwire_hook[facing=east]') if k.get(x0, 3, z1 - 1 - i) not in (None, 'glass_pane') else None
    k.loot(x1 - 1, 1, z1 - 1, 'west')
    for x, z in ((cx - 5, z0 + 6), (cx + 5, z0 + 6), (cx - 5, z0 + 18), (cx + 5, z0 + 18)):
        k.set(x, wall - 1, z, 'lantern[hanging=true]')

    # the gallery, on the two stays that lie level: a floor from the stick to the cloth, with a window in it.
    ga = 19
    floor = [(x, z) for x in range(cx - 13, cx + 14) for z in range(30, 60) if under(x, ga, z) and under(x, ga + 1, z) and under(x, ga + 2, z)]
    for x, z in floor:
        if k.get(x, ga, z) != 'stripped_dark_oak_wood':
            k.set(x, ga, z, PLANK if z % 6 else LONG_X)
        for y in range(ga + 1, ga + 5):
            if k.get(x, y, z) == STEEL:
                k.set(x, y, z, 'air')
    for x in (cx - 13, cx + 13):
        for z in (30, 45):
            k.fill(x, 1, z, x, ga - 1, z, POST)
        k.fill(x, ga - 1, 30, x, ga - 1, 50, LONG_Z)
    for z in (30, 45):
        for x in (cx - 13, cx + 13):
            o = 1 if x < cx else -1
            for i in range(1, 4):
                k.soft(x + o * i, ga - 4 + i, z, 'spruce_stairs[facing=%s,half=top]' % ('west' if o > 0 else 'east'))
    k.rail([(cx - 13, 30), (cx - 2, 30)], ga + 1, 'spruce_fence').rail([(cx + 2, 30), (cx + 13, 30)], ga + 1, 'spruce_fence')
    # The window: a frame of boards let into the cloth, glass in it and two benches in front, like seats for a play.
    zw = 57
    for x in range(cx - 7, cx + 8):
        for y in range(ga + 1, ga + 7):
            frame = x in (cx - 7, cx + 7, cx) or y in (ga + 1, ga + 6)
            for z in range(zw + 1, zw + 5):
                if not frame and (x, y, z) in shell:
                    k.set(x, y, z, 'air')
            for z in range(zw - 5, zw):
                if (x, y, z) in shell or k.get(x, y, z) == STEEL:
                    k.set(x, y, z, 'air')
            k.set(x, y, zw, ('stripped_spruce_wood' if frame else 'glass_pane'))
    for z in range(zw - 6, zw + 1):
        k.fill(cx - 7, ga, z, cx + 7, ga, z, PLANK)
    for z in (zw - 3, zw - 5):
        for x in list(range(cx - 5, cx - 1)) + list(range(cx + 2, cx + 6)):
            k.set(x, ga + 1, z, 'spruce_stairs[facing=north]')
    k.set(cx - 6, ga + 1, zw - 2, 'barrel[facing=up]').set(cx - 6, ga + 2, zw - 2, 'lantern').set(cx + 6, ga + 1, zw - 2, 'barrel[facing=up]').set(cx + 6, ga + 2, zw - 2, 'flower_pot')
    k.note(cx - 8, ga + 1, zw - 6, 'The Umbrella', 'The shed went in the first night. In the morning this came up the beach, open, with nobody under it. We took it as a reply.', 'We have asked whose it is. We asked the sea, since that is where it came from.',
           'Nobody is to fold it. There are nine of us in it and a stove.', facing='east')
    k.table(cx + 6, ga + 1, 38, 3, 2, 'spruce', things=('candle[candles=2,lit=true]', 'flower_pot'), chairs='spruce_stairs')
    k.set(cx - 12, ga + 1, 38, 'barrel[facing=east]').set(cx - 12, ga + 1, 39, 'barrel[facing=up]').set(cx - 12, ga + 1, 40, 'cartography_table')
    coil(k, cx - 11, ga + 1, 34)
    coil(k, cx + 11, ga + 1, 47)

    # the bunk house to the west and the sewing loft to the east, on posts with a stair up from the sand and one on to the gallery.
    fl = 11
    for side in (-1, 1):
        a, b = sorted((cx + side * 14, cx + side * 27))
        for x in range(a, b + 1):
            for z in range(30, 45):
                k.set(x, fl, z, PLANK if (z - 30) % 7 else LONG_X)
        for x in (a + 1, b - 1):
            for z in (31, 43):
                k.fill(x, 1, z, x, fl - 1, z, POST)
                for dx, dz, way in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
                    if a <= x + dx <= b and 30 <= z + dz <= 44:
                        k.set(x + dx, fl - 1, z + dz, 'spruce_stairs[facing=%s,half=top]' % way)
        out = cx + side * 24
        k.flight(out if side < 0 else out - 1, 1, 19, 'south', fl, 2, 'spruce_stairs', head=4)
        x = cx + side * 21
        k.flight(x, fl + 1, 32 if side < 0 else 31, 'east' if side < 0 else 'west', 8, 2, 'spruce_stairs', head=4)
        for z in (31, 32):
            k.air(cx + side * 13, ga + 1, z, cx + side * 13, ga + 3, z)
        edge = cx + side * 27
        k.rail([(cx + side * 14, 30), (cx + side * 22, 30)], fl + 1, 'spruce_fence').rail([(cx + side * 26, 30), (edge, 30), (edge, 44), (cx + side * 14, 44)], fl + 1, 'spruce_fence')
        k.set(edge, fl + 2, 44, 'lantern')
        k.rail([(cx + side * 13, 33), (cx + side * 13, 44)], ga + 1, 'spruce_fence')
    # The bunk house: four beds with a curtain each and a roof of cloth.
    bx0, bx1, bz0, bz1 = cx - 26, cx - 15, 35, 43
    for x in range(bx0, bx1 + 1):
        for z in range(bz0, bz1 + 1):
            edge = x in (bx0, bx1) or z in (bz0, bz1)
            if edge:
                k.fill(x, fl + 1, z, x, fl + 4, z, POST if (x in (bx0, bx1) and z in (bz0, bz1)) else BOARD)
            k.set(x, fl + 5, z, LONG_X if z in (bz0, bz1) else {'white_wool': 3, 'light_gray_wool': 1})
    k.fill(bx0 - 1, fl + 5, bz0 - 1, bx1 + 1, fl + 5, bz0 - 1, 'spruce_slab[type=top]')
    k.air(cx - 21, fl + 1, bz0, cx - 20, fl + 3, bz0)
    for x in (bx0 + 2, bx1 - 3):
        k.fill(x, fl + 2, bz1, x + 1, fl + 3, bz1, 'glass_pane')
    for x, way in ((bx0 + 1, 'west'), (bx1 - 1, 'east')):
        for z in (bz0 + 2, bz0 + 5):
            head = x if way == 'west' else x
            k.bed(head + (1 if way == 'west' else -1), fl + 1, z, way, ('gray', 'brown', 'white', 'red')[(z + x) % 4])
        k.set(x, fl + 1, bz0 + 1, 'barrel[facing=up]').set(x, fl + 1, bz1 - 1, 'barrel[facing=up]').set(x, fl + 2, bz1 - 1, 'candle[candles=2,lit=true]')
    k.set(cx - 21, fl + 4, 39, 'lantern[hanging=true]') if not k.empty(cx - 21, fl + 5, 39) else None
    # The loft: one panel of the umbrella over a long table, a needle as long as a man and thread off a drum.
    k.fill(cx + 16, fl + 1, 38, cx + 25, fl + 1, 41, 'spruce_slab[type=top]')
    for x in (cx + 16, cx + 25):
        for z in (38, 41):
            k.set(x, fl + 1, z, 'spruce_planks')
    for x in range(cx + 17, cx + 25):
        for z in range(38, 42):
            if (x - cx - 16) * 0.5 >= abs(z - 39.5) - 0.2:
                k.set(x, fl + 2, z, 'red_carpet')
    k.set(cx + 24, fl + 1, 42, 'red_wool').set(cx + 23, fl + 1, 42, 'red_wool').set(cx + 24, fl + 1, 37, 'red_wool')
    for i in range(6):
        k.set(cx + 19 + i // 3, fl + 1 + i, 43, 'iron_bars' if i < 5 else 'iron_chain[axis=y]')
    k.fill(cx + 15, fl + 1, 43, cx + 16, fl + 2, 43, 'stripped_jungle_wood')
    k.set(cx + 15, fl + 1, 36, 'loom[facing=south]').set(cx + 16, fl + 1, 36, 'barrel[facing=up]').set(cx + 16, fl + 2, 36, 'lantern')
    k.loot(cx + 26, fl + 1, 43, 'north')
    k.note(cx + 22, fl + 1, 36, 'Mending', 'Eight panels, each as long as the shed. One was torn when it came. We put in a piece of the spare wing.', 'On the first night with the wing in it, it lifted that side by a hand. We have put a tenth rope there.', facing='north')

    # under the bunks the gear for the ropes, under the loft the kitchen with its pipe out through the cloth.
    px, pz = cx - 20, 37
    k.fill(px - 3, 0, pz - 3, px + 3, 0, pz + 3, PLANK)
    k.fill(px, 1, pz, px, 3, pz, 'stripped_oak_log[axis=y]').set(px, 4, pz, 'waxed_cut_copper_slab[type=bottom]').set(px, 1, pz, 'waxed_cut_copper')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.set(px + dx, 3, pz + dz, 'spruce_fence').set(px + dx * 2, 3, pz + dz * 2, 'spruce_fence').set(px + dx, 1, pz + dz, 'stripped_jungle_wood')
    for i in range(3):
        k.fill(cx - 27, 1 + i, 32 + i, cx - 27, 1 + i, 40 - i, ASH_Z)
    coil(k, cx - 25, 1, 42)
    coil(k, cx - 24, 1, 41)
    coil(k, cx - 16, 1, 42)
    k.set(cx - 16, 1, 33, 'barrel[facing=up]').set(cx - 16, 1, 34, 'barrel[facing=east]').set(cx - 16, 2, 33, 'lantern')
    kx = cx + 26
    k.fill(cx + 15, 0, 31, cx + 27, 0, 44, PLANK)
    k.fill(kx, 1, 33, kx, 1, 42, 'spruce_planks').set(kx, 1, 36, 'smoker[facing=west,lit=true]').set(kx, 1, 37, 'furnace[facing=west,lit=true]').set(kx, 1, 39, 'water_cauldron[level=3]').set(kx, 1, 41, 'barrel[facing=west]')
    k.set(kx, 2, 34, 'decorated_pot').set(kx, 2, 42, 'flower_pot').set(kx, 2, 33, 'lantern')
    y = 2
    while y < 50 and (y < 24 or (kx, y - 4, 36) not in shell):
        if (kx, y, 36) in shell:
            for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k.set(kx + dx, y, 36 + dz, 'waxed_cut_copper') if (kx + dx, y, 36 + dz) in shell else None
        k.set(kx, y, 36, 'polished_deepslate_wall')
        y += 1
    k.set(kx, y, 36, 'campfire[lit=true]')
    k.fill(kx, 4, 38, kx, 4, 42, 'spruce_slab[type=top]').fill(kx + 1, 2, 38, kx + 1, 4, 42, BOARD)
    for i, z in enumerate(range(38, 43)):
        k.set(kx, 5, z, ('flower_pot', 'decorated_pot', 'candle', 'flower_pot', 'decorated_pot')[i])
    k.table(cx + 18, 1, 36, 3, 5, 'spruce', things=('candle[candles=2,lit=true]', 'cake', 'flower_pot'), chairs='spruce_stairs')
    k.note(cx + 16, 1, 43, 'About the Egg', 'Somebody put six eggs on this shelf on the first morning and knocked one off with an elbow.', 'It is still on its way down. We have moved the chair so that nobody sits on it.', 'It has gone past the second plank. '
           'There is a small bet on Thursday.', facing='north')
    k.loot(cx + 15, 1, 33, 'east', kind='barrel')
    for x, z in ((cx - 20, 33), (cx - 20, 42), (cx + 21, 33), (cx + 21, 42)):
        k.set(x, fl - 1, z, 'lantern[hanging=true]')

    # outside at the point: out through a flap beside the stick to a perch of planks, with all of the machine in front.
    top = ya - 4
    for x in range(cx - 7, cx - 1):
        for z in range(za - 7, za + 7):
            dist, _, _, _, _ = off(x, top, z)
            if z <= za - 7 + 3 and x > cx - 4 or dist > -6 and z < za + 6:
                k.soft(x, top, z, PLANK)
            if k.get(x, top, z) in ('red_wool', 'red_concrete_powder', STEEL, SEAM):
                k.set(x, top, z, PLANK)
    for x in range(cx - 5, cx - 2):
        for y in range(top + 1, top + 4):
            for z in range(za - 5, za + 7):
                if k.get(x, y, z) in ('red_wool', 'red_concrete_powder', STEEL, SEAM, HEM):
                    k.set(x, y, z, 'air')
    k.rail([(cx - 7, za + 3), (cx - 7, za + 5), (cx - 2, za + 5), (cx - 2, za + 3)], top + 1, 'spruce_fence')
    k.set(cx - 7, top + 2, za + 5, 'lantern')
    k.loot(cx - 6, top + 1, za + 2, 'east').set(cx - 6, top + 1, za + 4, 'barrel[facing=up]')
    k.note(cx - 3, top + 1, za + 4, 'From the Point', 'You can see all of it from here. It looks as if it is just about to leave.', 'Go down, have your tea and come up again. It looks as if it is just about to leave.', facing='north')
    # Lamps on chains from the stays, some low and some high.
    for i, (x, z) in enumerate(((cx - 8, 24), (cx + 8, 24), (cx - 20, 27), (cx + 20, 27), (cx - 9, 40), (cx + 9, 40), (cx, 52))):
        y = 48
        while y > 22 and k.empty(x, y, z):
            y -= 1
        long = 5 + i * 3 % 9
        if y > 30:
            k.fill(x, y - long, z, x, y - 1, z, 'iron_chain[axis=y]').set(x, y - long - 1, z, 'lantern[hanging=true]')
    # Washing on a line between two of the posts.
    for x in range(cx - 12, cx + 13):
        if abs(x - cx) > 4:
            k.soft(x, 14, 30, ROPE % 'x')
            if x % 5 in (0, 1):
                k.fill(x, 12, 30, x, 13, 30, ('white_wool', 'light_gray_wool', 'red_wool', 'white_wool', 'gray_wool')[(x // 5) % 5])
    lamps = (*((x, 4, z) for x in (22, 28, 34, 40, 46, 52, 58, 64, 69) for z in (27, 34, 41, 49)), *((x, 14, z) for x in (23, 29, 38, 46, 54, 62, 69) for z in (34, 41, 49)), *((x, 22, z) for x in (35, 42, 50, 57) for z in (33, 40, 47, 53)))
    # And where it was still too dark to find a stair.
    lamps += ((48, 14, 44), (44, 14, 31), (42, 13, 43), (48, 14, 53), (47, 10, 30), (46, 22, 38), (61, 4, 39), (29, 27, 46), (63, 27, 46), (60, 4, 44), (28, 37, 36), (51, 13, 44), (44, 14, 33), (53, 12, 43), (47, 15, 38), (43, 14, 53),
              (40, 12, 44), (63, 4, 41), (47, 15, 35), (45, 23, 43), (51, 13, 31), (54, 11, 44), (45, 4, 27), (61, 4, 36), (42, 13, 32))
    k.zone('post', cx - 4, 1, z0 - 4, cx + 4, 1, z0 - 1)
    return lit(k, *lamps)


LETTERS = {'B': ('11110', '10001', '10001', '11110', '10001', '10001', '11110'), 'A': ('01110', '10001', '10001', '11111', '10001', '10001', '10001'), 'C': ('01110', '10001', '10000', '10000', '10000', '10001', '01110'),
           'K': ('10001', '10010', '10100', '11000', '10100', '10010', '10001'), 'S': ('01111', '10000', '10000', '01110', '00001', '00001', '11110'), 'O': ('01110', '10001', '10001', '10001', '10001', '10001', '01110'),
           'N': ('10001', '11001', '10101', '10011', '10001', '10001', '10001'), ' ': ('00',) * 7,
           'T': ('11111', '00100', '00100', '00100', '00100', '00100', '00100'), 'R': ('11110', '10001', '10001', '11110', '10100', '10010', '10001'), 'Y': ('10001', '10001', '01010', '00100', '00100', '00100', '00100'),
           '1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110')}


def ink(text):
    """The columns of a line of writing, each seven dots from the top, and how many there are."""
    col, dots = 0, {}
    for ch in text:
        for i in range(len(LETTERS[ch][0])):
            dots[col + i] = [LETTERS[ch][r][i] == '1' for r in range(7)]
        col += len(LETTERS[ch][0]) + 1
    return dots, col - 1


def lifeboat(c):
    """A lifeboat as long as a church, on its back. The wind that turned it over still has it by one side, and there it is held up on its own oars, which stand in front
    of it like the columns of a temple. Under it the crew have gone on with everything: a hall round the hearth, a boat room, a kitchen, bunks between the ribs and a
    look out on the keel."""
    W, H, D = 98, 44, 68
    k = Craft(c.build('flight_boat_house', (W, H, D), 'a station for lost ships. The bell went, the boat was run down the slip and at the end of it the wind got under one side and turned it over. It came down here with the '
                                                      'crew inside, dry, and nobody has thought of a reason to put it back.'))
    cx, z0, y0 = 48, 6, 3
    lean = math.radians(16)
    sin, cos = math.sin(lean), math.cos(lean)
    long, wide, tall = 42.0, 16.0, 17.0

    def local(x, y, z):
        """Along the boat, across it from the middle to the south, and up from the edge."""
        return x - cx, (z - z0) * cos + (y - y0) * sin - wide, -(z - z0) * sin + (y - y0) * cos

    def world(l, s, h):
        return cx + l, y0 + (s + wide) * sin + h * cos, z0 + (s + wide) * cos - h * sin

    def hull(l, s, h, thin=0.0):
        """How far round from the keel a place is, 0 to 1, when it is in the boat, else None. thin takes that much off every side."""
        t = abs(l) / (long - thin)
        if t >= 1:
            return None
        broad, deep = wide * (1 - t ** 2.5) ** 0.9 - thin, tall * (1 - 0.1 * t * t) * (1 if t < 0.88 else math.sqrt(max(0.0, 1 - ((t - 0.88) / 0.125) ** 2.4))) - thin
        droop = 5.2 * (abs(l) / long) ** 2.2
        if broad <= 0 or deep <= 0 or h > deep or h < -droop:
            return None
        q = max(0.0, 1 - h / deep)
        if h <= 0:
            return (1.0 + -h / 20) if abs(s) <= broad else None
        return q if abs(s) <= broad * math.sin(math.pi / 2 * q) ** 0.7 else None

    def room(x, y, z):
        """Whether there is air under the boat at a place."""
        return hull(*local(x, y, z), 1.6) is not None

    k.ground(DUST, edge=9)
    WHITE, LINE, TEAL, STRIPE = 'pale_oak_planks', 'stripped_pale_oak_wood', 'warped_planks', 'bamboo_planks'
    dots, col = ink('BACK SOON')
    shell = set()
    for x in range(W):
        for y in range(1, H):
            for z in range(D):
                l, s, h = local(x, y, z)
                q = hull(l, s, h)
                if q is None:
                    continue
                if hull(l, s, h, 1.45) is None:
                    shell.add((x, y, z))
                    row = q * 11
                    if q < 0.42:
                        block = TEAL if row % 1.4 > 0.35 else 'stripped_warped_hyphae'
                    elif q < 0.5:
                        block = STRIPE
                    else:
                        block = WHITE if row % 1.4 > 0.35 else LINE
                        r = math.floor(h - 0.9)
                        if 0 <= r < 7:
                            at = (col - 1) / 2 - l if s > 0 else (col - 1) / 2 + l
                            if dots.get(math.floor(at + 0.5), [False] * 7)[r]:
                                block = 'dark_oak_planks'
                    k.set(x, y, z, block)
    # The edge all round, the ribs inside, the keel and the posts at both ends.
    for x in range(W):
        for y in range(1, H):
            for z in range(D):
                l, s, h = local(x, y, z)
                t = abs(l) / long
                if (x, y, z) not in shell:
                    if t < 1.02 and hull(l * 0.985, s, h, -1.1) is not None and -5.2 * t ** 2.2 - 0.6 <= h < 1.4 - 5.2 * t ** 2.2 and hull(l, s, h) is None:
                        k.set(x, y, z, 'stripped_dark_oak_wood')
                    elif abs(s) < 0.8 and t < 0.97 and hull(l, 0, h) is None and hull(l, 0, h - 2.2) is not None and h > 8:
                        k.set(x, y, z, 'dark_oak_planks')
                    elif abs(s) < 0.8 and 0.93 < t < 1.045 and -5.6 < h < tall * 0.93 and hull(l, 0, h) is None and hull(l * 0.955, 0, h - (1.6 if h > 11 else 0)) is not None:
                        k.set(x, y, z, 'dark_oak_planks')
                    elif hull(l, s, h, 1.45) is not None and hull(l, s, h, 2.6) is None and round(l) % 7 == 0 and t < 0.94:
                        k.set(x, y, z, 'stripped_dark_oak_wood')
    # The rudder at the east end, standing on its head, and a rope in loops along both sides for whoever is in the water.
    for x in range(cx + 43, W):
        for y in range(1, H):
            for z in range(D):
                l, s, h = local(x, y, z)
                if abs(s) <= 0.72 and l < 53 and abs(h - 9) < 11.5 - max(0, l - 47) ** 1.5 * 0.7 and (l < 47 or h > 4) and k.empty(x, y, z):
                    k.set(x, y, z, TEAL if h > 10.5 else STRIPE if h > 9.5 else WHITE)
    for h in (2, 13):
        x, y, z = world(44, 0, h)
        k.fill(round(x) - 1, round(y), round(z) - 1, round(x) + 1, round(y), round(z) + 1, 'waxed_cut_copper')
    # the oars it is propped on, in front of it with their blades up, and the ropes that keep them there.
    edge = {}
    for x in range(W):
        for y in range(H - 1, 0, -1):
            zs = [z for z in range(z0 + 14, D) if k.get(x, y, z) == 'stripped_dark_oak_wood' and (x, y, z) not in shell]
            if zs:
                edge[x] = (y, max(zs))
    for i, x in enumerate((cx - 28, cx - 10, cx + 10, cx + 28)):
        y, z = edge[x]
        z += 3
        for h in range(0, 25):
            for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k.set(x + dx, h, z + dz, 'brown_wool' if 10 <= h <= 13 else 'stripped_spruce_log[axis=y]')
        for h in range(24, 38):
            half = 3 if 26 <= h <= 35 else 2 if h in (25, 36) else 1
            for dx in range(-half, half + 1):
                k.set(x + dx, h, z, 'stripped_spruce_log[axis=y]' if dx == 0 and h < 34 else 'orange_terracotta' if h > 32 else WHITE)
        for dz in range(1, 3):
            k.fill(x - 1, y, z - dz, x + 1, y, z - dz, 'stripped_jungle_wood')
        taut(k, (x, 23, z + 2), 0, 1)
        if i in (0, 3):
            side = -1 if i == 0 else 1
            # Between the leather and the side of the boat nobody should drop in and stay there.
            k.soft(x - side, 11, z - 1, 'brown_wool')
            taut(k, (x + side * 2, 16, z), side, 0)
    # the bell over the way in, and the ring from the wall of the station that is the gate now.
    by, bz = edge[cx]
    for h, r in ((0, 1.2), (1, 1.7), (2, 2.0), (3, 2.3), (4, 3.2)):
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                far = math.hypot(dx, dz)
                if far <= r and (far > r - 1.1 or h == 0):
                    k.set(cx + dx, by - 3 - h, bz - 5 + dz, 'waxed_copper_block' if h != 3 else 'waxed_cut_copper')
    k.fill(cx, by - 2, bz - 5, cx, by + 1, bz - 5, 'iron_chain[axis=y]').fill(cx, by - 7, bz - 5, cx, by - 5, bz - 5, 'iron_chain[axis=y]').set(cx, by - 8, bz - 5, 'polished_deepslate')
    gz, gy = 60, 6
    for x in range(cx - 9, cx + 10):
        for y in range(1, 16):
            for z in range(gz - 1, gz + 3):
                far = math.hypot(math.hypot(x - cx, y - gy) - 6.0, z - gz - 0.5)
                if far <= 1.9:
                    turn = (math.degrees(math.atan2(y - gy, x - cx)) + 22.5) % 90
                    k.set(x, y, z, 'red_wool' if turn < 28 else 'white_wool')
    for z in range(z0 + 12, D - 1):
        for x in range(cx - 3, cx + 4):
            if abs(x - cx) < 3 or (x * 3 + z) % 4 == 0:
                k.set(x, 0, z, PLANK if (x * 5 + z * 3) % 11 else SAND)
    # The slip: two runners and a cradle that lies where the boat left it.
    sx = cx - 28
    for z in range(46, 67):
        up = max(0, (62 - z) // 4)
        for x in (sx - 4, sx + 4):
            k.set(x, 1 + up, z, LONG_Z)
            if up and z % 4 == 2:
                k.fill(x, 1, z, x, up, z, POST)
        if z % 4 == 2:
            k.fill(sx - 5, max(1, up), z, sx + 5, max(1, up), z, LONG_X) if up else k.fill(sx - 5, 0, z, sx + 5, 0, z, LONG_X)

    # inside. A floor of boards on the sand.
    lid = {}
    for x, y, z in shell:
        lid[x, z] = min(y, lid.get((x, z), 99))
    for (x, z), y in lid.items():
        if y > 3 and k.empty(x, 1, z) and ((x * 7 + z * 5) % 13 or 9 < z < 30) and (abs(x - cx) < 36 or (x + z) % 3):
            k.set(x, 0, z, LONG_Z if (x - cx) % 7 == 0 else PLANK)
    # The gallery: a level floor through the whole length of it, open over the hall.
    ga = 10
    deck = [(x, z) for x in range(W) for z in range(D) if all(room(x, ga + i, z) for i in range(0, 4)) and (abs(x - cx) > 9 or z < z0 + 14)]
    on = set(deck)
    for x, z in deck:
        k.set(x, ga, z, PLANK if (x - cx) % 7 else LONG_Z)
        for y in range(ga + 1, ga + 4):
            if k.get(x, y, z) == 'stripped_dark_oak_wood' and (x, y, z) not in shell and room(x, y, z) and all(room(x, y, z + d) for d in (-1, 1)):
                k.set(x, y, z, 'air')
    for x, z in deck:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, z + dz) not in on and room(x + dx, ga + 1, z + dz):
                k.set(x, ga + 1, z, 'spruce_fence')
    for x in (cx - 10, cx + 10):
        for z in (z0 + 10, z0 + 20):
            if (x, z) in on:
                k.fill(x, 1, z, x, ga - 1, z, POST)
                for dx, way in ((1, 'west'), (-1, 'east')):
                    k.soft(x + dx, ga - 1, z, 'spruce_stairs[facing=%s,half=top]' % way)
    # Up to it from the hall on both sides of the hearth.
    for side in (-1, 1):
        x = cx + side * 12
        k.flight(x, 1, z0 + 12 if side > 0 else z0 + 13, 'east' if side > 0 else 'west', ga, 2, 'spruce_stairs', head=4)
        for i in range(ga):
            for z in (z0 + 12, z0 + 13):
                xx = x + side * i
                if i > ga - 5:
                    k.air(xx, ga, z, xx, ga + 3, z)
        end = x + side * ga
        for i in range(ga - 5, ga):
            for z in (z0 + 11, z0 + 14):
                if (x + side * i, z) in on:
                    k.set(x + side * i, ga + 1, z, 'spruce_fence')
        for z in (z0 + 11, z0 + 12, z0 + 13, z0 + 14):
            if (x + side * (ga - 5), z) in on:
                k.set(x + side * (ga - 5), ga + 1, z, 'spruce_fence')
        k.air(end, ga + 1, z0 + 12, end, ga + 3, z0 + 13)
    # The hearth against the low side, with its flue out through the planks.
    hx, hz = cx, z0 + 4
    k.fill(hx - 3, 0, hz - 1, hx + 3, 0, hz + 3, 'bricks').fill(hx - 3, 1, hz - 1, hx + 3, 4, hz, 'bricks').fill(hx - 3, 1, hz + 1, hx - 3, 4, hz + 1, 'bricks').fill(hx + 3, 1, hz + 1, hx + 3, 4, hz + 1, 'bricks')
    k.fill(hx - 3, 4, hz + 1, hx + 3, 4, hz + 1, 'dark_oak_planks').fill(hx - 2, 1, hz, hx + 2, 3, hz, 'air')
    for x in (hx - 1, hx, hx + 1):
        k.set(x, 1, hz, 'campfire[lit=true]')
    for y in range(5, 31):
        grow = max(0, 2 - (y - 5) // 2)
        k.fill(hx - 1 - grow, y, hz - 1, hx + 1 + grow, y, hz + (1 if y < 8 else 0), 'bricks')
    k.fill(hx - 2, 31, hz - 2, hx + 2, 31, hz + 1, 'brick_slab[type=bottom]').fill(hx - 1, 31, hz - 1, hx + 1, 31, hz, 'bricks').set(hx, 32, hz, 'campfire[lit=true]').set(hx - 1, 32, hz - 1, 'flower_pot').set(hx + 1, 32, hz - 1, 'flower_pot')
    k.table(cx - 5, 1, z0 + 14, 11, 3, 'spruce', things=('candle[candles=3,lit=true]', 'flower_pot', 'cake', 'candle[candles=2,lit=true]', 'flower_pot'), chairs='spruce_stairs')
    k.note(cx + 5, 1, hz + 2, 'Watch Book', 'WIND: south. It has been south since this book was begun and this is the ninth book.', 'SHIPS SEEN: one. It was over the second dune and going north, about as high as the chimney.',
           'Rang the bell. Ran the boat out. At the end of the slip the wind got under it and turned it over, and we were put down here in the dark with our oars in our hands.',
           'It is dry in here and it does not leak. That is more than anybody ever said of the station.', 'WAVES: none. We had thought that was the lucky part.', facing='south')
    # The boat room in the west: a cart with its shafts up, coats, a thrower for the line and a small boat that is still waiting to be asked.
    wx = cx - 30
    for i, z in enumerate(range(z0 + 12, z0 + 25)):
        t = abs(i - 6) / 6.5
        half = round(2.6 * (1 - t ** 2.2))
        for dx in range(-half, half + 1):
            k.set(wx + dx, 1, z, 'warped_planks')
            if abs(dx) == half:
                k.set(wx + dx, 2, z, WHITE).set(wx + dx, 3, z, 'dark_oak_slab[type=bottom]')
        if i in (3, 6, 9):
            k.fill(wx - half + 1, 2, z, wx + half - 1, 2, z, 'spruce_slab[type=top]')
    for i in range(6):
        z = z0 + 11 + i * 2
        k.fill(cx - 19, 1, z, cx - 19, 2, z, 'yellow_wool').set(cx - 19, 3, z, 'yellow_carpet') if i % 3 != 1 else k.set(cx - 19, 1, z, 'barrel[facing=up]').set(cx - 19, 2, z, 'lantern')
    k.set(cx - 22, 1, z0 + 24, 'dispenser[facing=south]').set(cx - 22, 1, z0 + 23, 'polished_blackstone_slab[type=bottom]').set(cx - 23, 1, z0 + 23, 'barrel[facing=up]')
    coil(k, cx - 25, 1, z0 + 9)
    coil(k, cx - 24, 1, z0 + 10)
    coil(k, cx - 34, 1, z0 + 20)
    k.loot(cx - 21, 1, z0 + 9, 'south')
    # Screens of boards on both sides of the hall, with a wide way through each.
    for side in (-1, 1):
        x = cx + side * 17
        for z in range(z0 + 5, z0 + 27):
            if not z0 + 15 <= z <= z0 + 18 and not z0 + 11 <= z <= z0 + 14 and lid.get((x, z), 0) > 5:
                k.fill(x, 1, z, x, min(ga - 1, 5, lid[x, z] - 1), z, BOARD if z % 5 else POST)
        k.fill(x, 5, z0 + 15, x, 5, z0 + 18, LONG_Z)
    # Oars for people of the usual size in a rack, rings on the wall, a chest for the lamp oil and the board where every drill is written up.
    for i in range(5):
        k.fill(cx - 16, 1, z0 + 20 + i, cx - 16, 4, z0 + 20 + i, ASH if i % 2 else 'spruce_fence')
    k.fill(cx + 16, 2, z0 + 20, cx + 16, 4, z0 + 24, 'black_concrete').fill(cx + 16, 1, z0 + 20, cx + 16, 1, z0 + 24, 'spruce_slab[type=top]')
    k.bench(cx - 8, 1, z0 + 21, 'north', 5).bench(cx + 4, 1, z0 + 21, 'north', 5)
    k.set(cx + 7, 1, z0 + 5, 'barrel[facing=up]').set(cx + 8, 1, z0 + 5, 'barrel[facing=south]').set(cx + 7, 2, z0 + 5, 'lantern').set(cx - 7, 1, z0 + 5, 'composter').set(cx - 8, 1, z0 + 5, 'hay_block')
    # The kitchen in the east.
    kx = cx + 19
    k.stove(kx + 3, 1, z0 + 8, 'south', pipe=0).set(kx + 4, 1, z0 + 8, 'smoker[facing=south,lit=true]').set(kx + 5, 1, z0 + 8, 'furnace[facing=south,lit=true]').set(kx + 2, 1, z0 + 8, 'water_cauldron[level=2]').set(kx + 6, 1, z0 + 8, 'barrel[facing=up]').set(kx + 6, 2, z0 + 8, 'lantern')
    k.table(kx + 3, 1, z0 + 14, 5, 2, 'spruce', things=('candle[candles=2,lit=true]', 'flower_pot', 'cake'), chairs='spruce_stairs')
    k.shelves(kx - 1, 1, z0 + 17, 'west', 4, 3)
    for i in range(3):
        k.set(kx + 12, 1 + i % 2, z0 + 15 + i, 'barrel[facing=west]').set(kx + 12, 1, z0 + 15 + i, 'barrel[facing=up]')
    k.loot(kx + 12, 1, z0 + 19, 'west', kind='barrel')
    # Bunks between the ribs, on both ends of the gallery, and pictures of ships that did get in.
    n = 0
    for side in (-1, 1):
        for i in range(4):
            x = cx + side * (14 + 5 * i) if side < 0 else cx + 14 + 5 * i
            for z in range(z0 + 24, z0 + 14, -1):
                if all((x + a, z + b) in on for a in (0, 1) for b in (0, -1, -2)) and (x, z + 1) not in on:
                    z -= 1
                    k.bed(x, ga + 1, z, 'south', ('gray', 'white', 'cyan', 'brown')[(i + n) % 4])
                    k.set(x + 1, ga + 1, z, 'barrel[facing=up]').set(x + 1, ga + 2, z, 'candle[candles=2,lit=true]' if i % 2 else 'flower_pot')
                    break
        n += 1
    # Lockers down the low side, where nobody can stand up straight anyway.
    lowest = {}
    for x, z in deck:
        lowest[x] = min(z, lowest.get(x, 99))
    for x, z in sorted(lowest.items()):
        if 11 < abs(x - cx) < 32 and k.empty(x, ga + 1, z) and (x - cx) % 7:
            k.set(x, ga + 1, z, ('barrel[facing=south]', 'barrel[facing=up]', 'spruce_planks', 'composter', 'barrel[facing=south]')[(x * 3) % 5])
            if (x * 3) % 5 == 2:
                k.set(x, ga + 2, z, ('flower_pot', 'candle[candles=2,lit=true]', 'decorated_pot')[x % 3])
    # The sails that were never needed, rolled up, in the west end and a corner for whoever has been fished out in the east one.
    for i in range(3):
        k.fill(cx - 32 + i % 2, ga + 1 + i // 2, z0 + 15 + i % 2 * 2, cx - 27, ga + 1 + i // 2, z0 + 15 + i % 2 * 2, 'white_wool' if i != 1 else 'light_gray_wool')
    for z in range(z0 + 12, z0 + 18):
        if (cx + 27, z) in on and z != z0 + 15:
            k.fill(cx + 27, ga + 1, z, cx + 27, ga + 3, z, 'white_wool')
    for z in (z0 + 13, z0 + 17):
        if (cx + 30, z) in on and (cx + 31, z) in on:
            k.bed(cx + 30, ga + 1, z, 'east', 'white')
    # The charts, on the way to the ladder. There is a ship on every one of them and no water.
    k.set(cx - 6, ga + 1, z0 + 9, 'cartography_table').set(cx - 5, ga + 1, z0 + 9, 'spruce_slab[type=top]').set(cx - 4, ga + 1, z0 + 9, 'spruce_slab[type=top]').set(cx - 4, ga + 2, z0 + 9, 'candle[candles=3,lit=true]')
    k.set(cx - 5, ga + 1, z0 + 10, 'spruce_stairs[facing=south]').set(cx + 6, ga + 1, z0 + 9, 'barrel[facing=up]').set(cx + 7, ga + 1, z0 + 9, 'barrel[facing=south]').set(cx + 6, ga + 2, z0 + 9, 'lantern')
    k.loot(cx + 26, ga + 1, z0 + 8, 'south')
    k.note(cx - 12, ga + 1, z0 + 8, 'Boat Drill', 'In at the order. Oars out at the order. Nobody lets go of an oar until the keel is on the sand.', 'The keel is over our heads. We have let go of the oars and they have come in very useful.', facing='south')
    # the look out on the keel, up a ladder from the middle of the gallery.
    x, y, z = (round(v) for v in world(0, 0, tall))
    lx, lz = cx + 3, z
    k.fill(lx, ga, lz - 1, lx, y + 1, lz - 1, 'stripped_dark_oak_log[axis=y]')
    k.air(lx, ga + 1, lz, lx, y + 5, lz).fill(lx, ga, lz, lx, ga, lz, PLANK).ladder(lx, lz, ga + 1, y + 2, 'south')
    top = y + 2
    k.fill(cx - 4, top, z - 3, cx + 5, top, z + 4, PLANK).set(lx, top, lz, 'ladder[facing=south]')
    for dx in (-3, 4):
        for h in range(1, 5):
            for dz in (-2, 3):
                k.soft(cx + dx, top - h, z + dz, POST)
    for x in range(cx - 4, cx + 6):
        for zz in (z - 3, z + 4):
            post = x in (cx - 4, cx + 5, cx, cx + 1)
            k.fill(x, top + 1, zz, x, top + 4, zz, POST if post else 'glass_pane').set(x, top + 1, zz, POST if post else BOARD)
    for zz in range(z - 2, z + 4):
        for x in (cx - 4, cx + 5):
            k.fill(x, top + 1, zz, x, top + 4, zz, 'glass_pane').set(x, top + 1, zz, BOARD)
    k.hip(cx - 4, z - 3, cx + 5, z + 4, top + 5, 'dark_oak_stairs', over=1, end='spruce_planks')
    k.set(cx, top + 5, z, 'spruce_planks').set(cx, top + 4, z, 'lantern[hanging=true]')
    k.loot(cx - 3, top + 1, z - 2, 'south').set(cx - 3, top + 1, z + 3, 'spruce_stairs[facing=south]').set(cx + 4, top + 1, z + 3, 'cartography_table').set(cx + 4, top + 1, z - 2, 'barrel[facing=up]').set(cx + 4, top + 2, z - 2, 'flower_pot')
    k.note(cx - 1, top + 1, z + 3, 'From the Keel', 'Best seat we have had. You can see the machine and the big dune and right down to the point.', 'If a ship comes over we are to wave.', facing='north')
    # Lamps under the ribs and a flag that has been put up the wrong way round, since that is how everything else here is.
    for x in range(cx - 35, cx + 36, 7):
        for z in (z0 + 9, z0 + 19):
            y = ga + 14
            while y > ga + 4 and not (k.empty(x, y, z) and room(x, y, z)):
                y -= 1
            if y > ga + 4 and not k.empty(x, y + 1, z):
                drop = 1 + (x // 7) % 3
                if y - drop > ga + 3:
                    k.fill(x, y - drop + 1, z, x, y, z, 'iron_chain[axis=y]').set(x, y - drop, z, 'lantern[hanging=true]')
    for x in (cx - 33, cx - 24, cx - 16, cx + 16, cx + 24, cx + 33):
        for z in (z0 + 10, z0 + 20):
            if (x, z) in on and k.empty(x, ga - 1, z):
                k.set(x, ga - 1, z, 'lantern[hanging=true]')
    bags(k, cx + 30, 1, 44, 5, 'x', 2)
    bags(k, cx - 16, 1, 50, 4, 'x', 2)
    k.zone('subject', cx - 1, 1, z0 + 20, cx + 1, 1, z0 + 22)
    lamps = (*((x, 4, z) for x in range(cx - 36, cx + 37, 8) for z in (z0 + 8, z0 + 15, z0 + 22)), *((x, ga + 3, z) for x in range(cx - 32, cx + 33, 8) for z in (z0 + 9, z0 + 17)), *((cx + side * far, ga + 3, z0 + 14) for side in (-1, 1) for far in (28, 33, 38)))
    return lit(k, *lamps)


def paper(c):
    """A sheet with the first drawing of the machine on it, folded into a dart as long as a street and thrown. It came down with its nose in the sand, one wing low, and that
    was the first try. Whoever comes in at the tail goes down the fold to a seat between the wings. They folded the next ones under the low wing and blew at small ones in
    a box under the high one."""
    W, H, D = 80, 46, 80
    k = Craft(c.build('flight_first_tries', (W, H, D), 'the first try. It was the drawing of the machine, folded, and it went further than anything that is drawn on it. The six that came after it were built and did not.'))
    nose = (33.0, -3.0, 7.0)
    long, span, gap, deep = 66.0, 26.0, 6.5, 16.0
    pitch, roll, lift = math.radians(18), math.radians(20), math.tan(math.radians(7))
    ax = (0.0, math.sin(pitch), math.cos(pitch))
    up0 = (0.0, math.cos(pitch), -math.sin(pitch))
    bx = tuple(math.cos(roll) * (1 if i == 0 else 0) + math.sin(roll) * up0[i] for i in range(3))
    cx = tuple(-math.sin(roll) * (1 if i == 0 else 0) + math.cos(roll) * up0[i] for i in range(3))

    def local(x, y, z):
        """Back from the nose, across to the east and up from the fold of the wings."""
        p = (x - nose[0], y - nose[1], z - nose[2])
        return tuple(sum(p[i] * v[i] for i in range(3)) for v in (ax, bx, cx))

    def world(a, b, h):
        return tuple(nose[i] + a * ax[i] + b * bx[i] + h * cx[i] for i in range(3))

    def body(a, b, h):
        """How far inside the fold a place is: more than nought is between its two sheets."""
        t = a / long
        if not 0 < t <= 1:
            return -9
        keel = deep * t ** 0.75
        return gap * t * (1 + min(h, 0) / keel) - abs(b) if h > -keel else -9

    BLUE, LINE = 'cc:flight_plan', 'cc:flight_line'
    dots, col = ink('TRY 1')
    k.ground(DUST, edge=8)

    def near(a, w, a0, w0, a1, w1):
        """How far a dot of the sheet is from a line drawn on it."""
        da, dw = a1 - a0, w1 - w0
        t = max(0.0, min(1.0, ((a - a0) * da + (w - w0) * dw) / (da * da + dw * dw)))
        return math.hypot(a - a0 - da * t, w - w0 - dw * t)

    def drawn(a, w, east):
        """What is drawn on a wing: on the low one the machine from in front with its sizes, on the high one the feather it all began with."""
        wide = span * a / long
        if a > 24 and abs(w - wide + 2.0) < 0.6 or abs(a - long + 2.6) < 0.6 and w < wide - 1.6:
            return True
        if east:
            dx, dy = 40, 11.5
            far = math.hypot(dx, dy)
            along, off = ((a - 22) * dx + (w - 4.0) * dy) / far, ((w - 4.0) * dx - (a - 22) * dy) / far
            if -4 < along < far and abs(off) < 0.6:
                return True
            half = 5.4 * math.sin(math.pi * min(1.0, max(0.0, along / far)) ** 0.75) ** 0.55 if 4 < along < far else 0
            return 0 < half and (abs(abs(off) - half) < 0.62 or abs(off) < half and (along - abs(off) * 1.0) % 7 < 1.1)
        if any(near(a, w, a0, w0, 61, w0) < 0.6 for a0, w0 in ((28, 5.5), (45, 14.5))):
            return True
        return any(near(a, w, s, 5.5, s, 14.5) < 0.6 for s in (47, 54, 61)) or near(a, w, 47, 5.5, 54, 14.5) < 0.5 or near(a, w, 54, 14.5, 61, 5.5) < 0.5

    for x in range(W):
        for y in range(0, H):
            for z in range(D):
                a, b, h = local(x, y, z)
                t = a / long
                if not 0 < t <= 1:
                    continue
                w = abs(b) - gap * t
                wide = span * t
                rise = h - max(0, w) * lift
                fold = w < wide * 0.46
                if 0 <= w <= wide and -0.58 <= rise <= (1.5 if fold and w > 0.6 else 0.58):
                    k.set(x, y, z, LINE if drawn(a, w, b > 0) else BLUE)
                    continue
                keel = deep * t ** 0.75
                if -keel - 0.6 < h < 0.4 and abs(abs(b) - gap * t * (1 + min(h, 0) / keel)) <= 0.62:
                    r = math.floor(-h - 1.6)
                    at = a - 33 if b < 0 else 33 + col - a
                    k.set(x, y, z, LINE if 0 <= r < 7 and dots.get(math.floor(at), [False] * 7)[r] else BLUE)

    def inside(x, y, z, m=0.75):
        return body(*local(x, y, z)) > m and local(x, y, z)[2] < 1.2
    # down the fold: three floors one under the other, with boards laid over the slot at the tail end.
    levels = ((8, 52, 66), (6, 38, 52), (5, 27, 38))
    fold = {}
    for y, a0, a1 in levels:
        for x in range(W):
            for z in range(D):
                a, b, h = local(x, y, z)
                if a0 <= a <= a1 and inside(x, y + 1, z, 0.2):
                    fold[x, z] = y
                    k.fill(x, y, z, x, y, z, PLANK if z % 6 else LONG_X)
                    for yy in range(y + 1, y + 6):
                        if inside(x, yy, z, 0.55) and not k.empty(x, yy, z):
                            k.set(x, yy, z, 'air')
    # Steps between them and a stair up to the tail from the sand.
    for y0, y1, at in ((6, 8, 52), (5, 6, 38)):
        z = round(world(at, 0, 0)[2]) - 1
        row = [x for x in range(W) if fold.get((x, z)) == y0]
        for i in range(y1 - y0):
            for x in row:
                if fold.get((x, z - i)) == y0:
                    k.set(x, y1 - i - (0 if y1 - y0 > 1 or True else 0), z - i, 'spruce_stairs[facing=south]' if i or True else 'air')
    tail = max(z for (x, z), y in fold.items() if y == 8)
    row = sorted(x for (x, z), y in fold.items() if z == tail and y == 8)
    mid = row[len(row) // 2]
    for i in range(8):
        for x in (mid - 1, mid, mid + 1):
            k.set(x, 8 - i, tail + 1 + i, 'spruce_stairs[facing=north]') if tail + 1 + i < D else None
            if i < 7 and tail + 1 + i < D:
                k.set(x, 7 - i, tail + 1 + i, 'spruce_stairs[facing=south,half=top]')
            k.air(x, 9 - i, tail + 1 + i, x, 12 - i, tail + 1 + i) if tail + 1 + i < D else None
    for (x, z), y in fold.items():
        a, b, h = local(x, y, z)
        if y == 8 and z < tail - 1:
            # The fold is shut over the slot here.
            for yy in range(12, 30):
                if body(*local(x, yy, z)) > -0.3 and -0.9 < local(x, yy, z)[2] < 0.3:
                    k.soft(x, yy, z, BLUE)
    xs = lambda z, y: sorted(x for (x, zz), yy in fold.items() if zz == z and yy == y)
    # First the paper store, with the sheet for every later try in a hole of its own, then the desk where they were counted.
    for i, z in enumerate(range(tail - 9, tail - 1)):
        row = xs(z, 8)
        k.set(row[0], 9, z, 'chiseled_bookshelf[facing=east,slot_0_occupied=true,slot_2_occupied=true,slot_3_occupied=true]' if i % 3 else 'barrel[facing=east]')
        if i % 2:
            k.soft(row[0], 10, z, 'chiseled_bookshelf[facing=east,slot_1_occupied=true,slot_4_occupied=true]')
    z = tail - 5
    row = xs(z, 8)
    k.set(row[-1], 9, z, 'spruce_slab[type=top]').set(row[-1], 9, z + 1, 'spruce_slab[type=top]').set(row[-1], 9, z - 1, 'spruce_slab[type=top]').set(row[-1], 10, z, 'candle[candles=2,lit=true]').set(row[-1] - 1, 9, z, 'spruce_stairs[facing=west]')
    k.note(xs(tail - 2, 8)[-1], 9, tail - 2, 'The First', 'One. We had no cloth yet and no wood, and we had the drawing. So we folded it and threw it.', 'It went the length of the beach, over the dune and round, and came down here three days later. That is better than anything that is drawn on it.',
           'We were asked whether that counts. We have put it down as One.', facing='west')
    for z in (tail - 3, tail - 7, tail - 11):
        row = xs(z, 8)
        x = row[len(row) // 2]
        y = 11
        while y < 30 and k.empty(x, y, z):
            y += 1
        k.set(x, y - 1, z, 'lantern[hanging=true]') if y < 30 else None
    # Then the wing room: small ones that were folded after it, hung on threads, and last the seat between the wings.
    z0 = min(z for (x, z), y in fold.items() if y == 6)
    z1 = max(z for (x, z), y in fold.items() if y == 6) - 2
    for i, z in enumerate(range(z0 + 2, z1 - 1, 3)):
        row = xs(z, 6)
        k.set(row[0], 7, z, 'barrel[facing=up]' if i % 2 else 'composter')
        k.soft(row[0], 8, z, 'lantern' if i % 2 else 'white_carpet')
    k.loot(xs(z0 + 1, 6)[-1], 7, z0 + 1, 'west')
    z2 = min(z for (x, z), y in fold.items() if y == 5)
    row = xs(z2 + 3, 5)
    seat = row[len(row) // 2]
    k.set(seat, 6, z2 + 3, 'spruce_stairs[facing=south]').set(seat, 6, z2 + 2, 'spruce_fence').set(seat, 7, z2 + 2, 'spruce_pressure_plate')
    k.note(xs(z2 + 5, 5)[-1], 6, z2 + 5, 'The Seat', 'Somebody has put a chair in. It is paper. It was never going to carry anybody.', 'It is a very good chair. You can see right along the nose, and when it blows you would swear it is moving.', facing='west')

    # under the low wing: long tables where the next ones were folded, and props where the sheet has begun to sag.
    def ceiling(x, z, y=1):
        while y < H and k.empty(x, y, z):
            y += 1
        return y if y < H else 0
    for x, z in ((8, 66), (8, 56), (13, 46), (16, 36), (20, 66), (21, 56), (50, 62), (58, 70), (58, 60)):
        y = ceiling(x, z)
        if y > 4:
            k.fill(x, 1, z, x, y - 1, z, POST)
    for tz in (50, 58, 66):
        k.fill(10, 1, tz, 18, 1, tz + 1, 'spruce_slab[type=top]')
        for x in (10, 18):
            k.fill(x, 1, tz, x, 1, tz + 1, 'spruce_planks')
        for i, x in enumerate(range(11, 18)):
            thing = ('blue_carpet', 'white_carpet', None, 'light_blue_carpet', 'white_carpet', 'candle[candles=2,lit=true]', 'white_carpet')[(i + tz) % 7]
            if thing:
                k.set(x, 2, tz + (i % 2 if 'candle' not in thing else 0), thing)
        for x in (12, 15):
            k.set(x, 1, tz + 2, 'spruce_stairs[facing=south]')
    k.fill(5, 1, 50, 5, 3, 54, 'white_wool').fill(5, 1, 60, 5, 2, 63, 'cc:flight_plan').set(6, 1, 52, 'barrel[facing=up]').set(6, 2, 52, 'lantern')
    k.fill(8, 0, 48, 21, 0, 69, PLANK)
    for x in range(8, 22):
        for z in range(48, 70):
            if (x * 5 + z * 3) % 7 == 0:
                k.set(x, 0, z, SAND)
    # Some of those that were folded there. They hang where they were let go.
    def dart(x, y, z, block='white_wool', big=1):
        for i in range(3 * big):
            for s in range(-(i // 2 + (1 if big > 1 and i > 1 else 0)), i // 2 + (1 if big > 1 and i > 1 else 0) + 1):
                k.soft(x + s, y + (i // 3), z + i, block)
        k.soft(x, y - 1, z + 3 * big - 1, block)
    def let_go():
        for i, (x, y, z) in enumerate(((13, 5, 60), (17, 6, 52), (11, 4, 70), (26, 3, 74), (68, 7, 44), (73, 10, 36), (66, 13, 30), (74, 16, 22), (60, 5, 76))):
            dart(x, y, z, ('white_wool', 'cc:flight_plan', 'white_wool', 'light_gray_wool')[i % 4], 2 if i > 3 else 1)

    # under the high wing the long box: glass down one side, a wheel of blades at one end, a small wing on a wire inside.
    ox, oz = 47, 28
    k.fill(ox - 1, 0, oz - 6, ox + 12, 0, oz + 38, PLANK)
    for z in range(oz, oz + 34):
        ring = z % 6 == oz % 6 + 2 if oz % 6 < 4 else z % 6 == oz % 6 - 4
        for x in range(ox, ox + 8):
            for y in range(1, 8):
                if x in (ox, ox + 7) or y in (1, 7):
                    glass = x == ox + 7 and 3 <= y <= 5 and not ring
                    k.set(x, y, z, POST if ring and x in (ox, ox + 7) else LONG_X if ring else 'glass' if glass else BOARD)
                else:
                    k.set(x, y, z, 'air')
    for z in range(oz + 2, oz + 34, 6):
        k.fill(ox - 1, 1, z, ox - 1, 8, z, POST).fill(ox + 8, 1, z, ox + 8, 8, z, POST).fill(ox - 1, 8, z, ox + 8, 8, z, LONG_X)
        if z + 6 < oz + 34:
            k.fill(ox + 1, 8, z + 1, ox + 6, 8, z + 5, 'spruce_slab[type=bottom]').fill(ox + 3, 8, z + 2, ox + 4, 8, z + 4, BOARD)
    for i in range(1, 7):
        for grow in (i, i - 1):
            a0, a1, top = ox - grow, ox + 7 + grow, 7 + grow
            for x in range(a0, a1 + 1):
                for y in range(1, top + 1):
                    if (x in (a0, a1) or y == top) and k.empty(x, y, oz - i):
                        k.set(x, y, oz - i, 'dark_oak_planks' if i == 6 else 'waxed_exposed_cut_copper' if (x + y) % 6 == 0 else BOARD)
    wz = oz + 34
    k.wheel(ox + 4, 4, wz, 3, 'z', 'dark_oak_planks', 'spruce_planks', 'polished_deepslate')
    k.fill(ox + 4, 4, wz + 1, ox + 4, 4, wz + 4, 'polished_deepslate').fill(ox + 2, 1, wz + 3, ox + 6, 5, wz + 4, 'iron_block').set(ox + 4, 6, wz + 3, 'waxed_copper_grate').set(ox + 5, 6, wz + 4, 'campfire[lit=true]')
    k.fill(ox + 1, 1, wz + 3, ox + 1, 3, wz + 3, 'waxed_cut_copper')
    for x in range(ox + 1, ox + 7):
        for y in range(2, 7):
            if (x + y) % 2:
                k.set(x, y, oz + 28, 'iron_bars')
    k.air(ox + 3, 2, oz, ox + 4, 4, oz).set(ox + 3, 1, oz - 1, 'spruce_stairs[facing=south]').set(ox + 4, 1, oz - 1, 'spruce_stairs[facing=south]')
    k.fill(ox + 4, 6, oz + 14, ox + 4, 6, oz + 14, 'iron_chain[axis=y]').set(ox + 4, 5, oz + 14, LONG_X).set(ox + 3, 5, oz + 14, VANE).set(ox + 5, 5, oz + 14, VANE).set(ox + 4, 5, oz + 15, COVERT).set(ox + 3, 5, oz + 15, VANE).set(ox + 5, 5, oz + 15, VANE)
    k.set(ox + 1, 6, oz + 8, 'lantern[hanging=true]').set(ox + 1, 6, oz + 20, 'lantern[hanging=true]')
    k.loot(ox + 1, 2, oz + 26, 'north').set(ox + 6, 2, oz + 26, 'barrel[facing=up]')
    k.note(ox + 6, 2, oz + 24, 'Two Hundred Wings', 'Everything in the tables is wrong. All of it. Somebody measured it a long time ago and everybody has copied it since.', 'So we built a box and blew at two hundred small wings, one after the other, and wrote down what they did.',
           'The best one is long and thin and a bit thicker in front, and it is a feather. We could have asked a bird.', facing='north')
    # Beside the glass a bench to watch from and a table with the small wings on it.
    k.fill(ox + 9, 1, oz + 10, ox + 10, 1, oz + 18, 'spruce_slab[type=top]')
    for z in range(oz + 10, oz + 19):
        k.set(ox + 9, 2, z, ('white_carpet', 'light_gray_carpet', 'birch_pressure_plate')[z % 3]).set(ox + 10, 2, z, ('birch_pressure_plate', 'white_carpet', 'gray_carpet')[z % 3])
    for z in range(oz + 12, oz + 18, 2):
        k.set(ox + 12, 1, z, 'spruce_stairs[facing=east]')
    k.loot(ox + 10, 1, oz + 21, 'west', kind='barrel')
    # The sixth stands by itself at the end of its own two lines in the sand.
    x, z = 70, 62
    wing(k, x, 3, z, 7, 4)
    wing(k, x, 6, z, 7, 4)
    for i in (-6, -2, 2, 6):
        k.fill(x + i, 4, z, x + i, 5, z, 'spruce_fence').fill(x + i, 4, z + 2, x + i, 5, z + 2, 'spruce_fence')
    for i in (-2, 2):
        k.fill(x + i, 1, z - 2, x + i, 1, z + 5, ASH_Z).set(x + i, 2, z, 'spruce_fence').set(x + i, 2, z + 2, 'spruce_fence')
    for zz in range(z + 6, D - 2):
        if zz % 6:
            k.set(x - 2, 0, zz, SHADE).set(x + 2, 0, zz, SHADE)
    k.note(x + 4, 1, z - 3, 'The Sixth', 'Six. It landed. We found it here in the morning with its runners in the sand and two lines behind it as straight as anything.', 'We had been in bed. It is no use to anybody if nobody was looking.', facing='north')
    # And the fifth is in the only tree there was. There was a tree.
    x, z = 68, 18
    for i in range(9):
        k.set(x + i // 5, 1 + i, z, 'pale_oak_log' if i < 7 else 'pale_oak_wood')
    for a, h, far in ((0.3, 6, 4), (2.2, 7, 5), (4.1, 5, 4), (5.4, 8, 3)):
        for i in range(1, far + 1):
            k.set(round(x + 1 + math.cos(a) * i), h + i // 2, round(z + math.sin(a) * i), 'pale_oak_wood')
    wing(k, x, 9, z - 2, 7, 4, tilt=0.45, gone=((-3, -1),))
    wing(k, x + 1, 5, z - 3, 6, 4, tilt=0.45, gone=((2, 4),))
    # Sand has been thrown up on both sides of the nose.
    for x in range(20, 48):
        for z in range(3, 34):
            a, b, h = local(x, 1, z)
            side = abs(x - nose[0] - 0.12 * (z - 7))
            high = 3.6 * math.exp(-((side - 4.5 - (z - 6) * 0.1) / 2.6) ** 2) * max(0, 1 - abs(z - 12) / 17)
            for y in range(1, int(high + 0.4) + 1):
                k.soft(x, y, z, DUST)
    lamps = (*((x, 3, z) for x in (8, 14, 20, 26, 31) for z in (30, 38, 46, 54, 62, 70)), *((x, 3, z) for x in (36, 41) for z in (24, 30, 38, 46, 54, 62)), *((x, 4, z) for x in (57, 61) for z in (32, 40, 48, 56)), *((x, 4, z) for x in (ox + 3,) for z in (oz + 4, oz + 12, oz + 20, oz + 25)), *((x, 4, z) for x in (40, 44) for z in (34, 42, 50, 58, 66)), (33, 4, 58))
    k.zone('subject', 70 - 1, 1, 59, 70 + 1, 1, 60)
    return lit(k, *lamps, late=let_go)
