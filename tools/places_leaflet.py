"""What stands in The Leaflet (1.5), the first copy anybody walks into. It is an orientation leaflet of the kind that opens up: everything on the page is cut
from printed card and folds out when the page is opened. From the front it is bright and simple and smiles. Nobody printed the back, so behind every picture there is
bare card with tabs, struts and pencil, and whoever put it together has left remarks there. copy_001h.py calls draw(c).

The front of every drawing is its south side, which looks to the middle of the page."""

import math

from PIL import Image

from craft import DIRS
from places_forms import pixels
from places_giant import TAU, Giant, inside, outof, seed, smooth, turned

WHITE, BARE, INK, RIM = 'white_concrete', 'mushroom_stem', 'cc:print_ink', 'smooth_quartz'
LAWN, PAPER, MARK = 'cc:lawn_print', 'cc:leaflet_paper', 'cc:marker_block'
RED, BLUE, YELLOW, SKY, LIME, ORANGE = 'red_concrete', 'blue_concrete', 'yellow_concrete', 'light_blue_concrete', 'lime_concrete', 'orange_concrete'
LAMP, STEP, FENCE, PLANK = 'lantern', 'smooth_quartz_stairs', 'glass_pane', 'birch_planks'
FLAT = 'smooth_quartz_slab[type=%s]'

#: The figures of the leaflet, five by seven.
DIGITS = {'1': '..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.', '2': '.###. #...# ....# ...#. ..#.. .#... #####', '3': '.###. #...# ....# ..##. ....# #...# .###.',
          '7': '##### ....# ...#. ..#.. .#... .#... .#...', '4': '...#. ..##. .#.#. #..#. ##### ...#. ...#.', '5': '##### #.... ####. ....# ....# #...# .###.', '6': '.###. #.... #.... ####. #...# #...# .###.'}

#: What a colour of a picture is printed in.
PRINTS = {'white_concrete': (212, 217, 218), 'light_gray_concrete': (125, 125, 115), 'gray_concrete': (54, 57, 61), 'red_concrete': (142, 32, 32), 'orange_concrete': (224, 97, 0),
          'yellow_concrete': (240, 175, 21), 'lime_concrete': (94, 168, 24), 'light_blue_concrete': (35, 137, 198), 'blue_concrete': (44, 46, 143), 'brown_concrete': (96, 59, 31),
          'smooth_quartz': (240, 235, 228), 'light_gray_wool': (150, 150, 142), 'yellow_wool': (250, 210, 60), 'yellow_terracotta': (186, 133, 35), 'orange_terracotta': (161, 83, 37),
          'birch_planks': (192, 175, 121), 'smooth_sandstone': (222, 210, 165), 'light_blue_terracotta': (113, 108, 137), 'pink_concrete': (213, 101, 142), 'packed_mud': (142, 106, 79)}


def draw(c):
    for place in (mine, bench, target, present, page, home, sheet, post, seventh, scissors, boat):
        place(c)


# printed card

def away(u, v, a, b):
    """How far a dot is from a line between two dots."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy or 1e-9
    t = max(0.0, min(1.0, ((u - a[0]) * dx + (v - a[1]) * dy) / n))
    return math.hypot(u - a[0] - dx * t, v - a[1] - dy * t)


def card(k, o, w, h, picture, yaw=0.0, pitch=0.0, roll=0.0, thick=2, line=INK, rear=BARE, low=0):
    """A sheet of card that stands on o, the middle of its foot, and looks south before it is turned. picture(u, v) is what is printed u to the right of the
    middle and v up, or None where it is cut away. line is drawn round everything that was cut. rear is the back, a block or a picture of its own."""
    into, out = turned(o, yaw, pitch, roll), outof(o, yaw, pitch, roll)
    ends = [out(u, v, d) for u in (-w / 2 - 1, w / 2 + 1) for v in (low - 1, h + 1) for d in (1, -thick)]
    lo, hi = [math.floor(min(e[i] for e in ends)) for i in range(3)], [math.ceil(max(e[i] for e in ends)) for i in range(3)]
    seen = {}

    def at(u, v):
        if (u, v) not in seen:
            seen[u, v] = picture(u, v) if abs(u) <= w / 2 and low <= v <= h else None
        return seen[u, v]
    for x in range(max(0, lo[0]), min(k.size[0] - 1, hi[0]) + 1):
        for y in range(max(0, lo[1]), min(k.size[1] - 1, hi[1]) + 1):
            for z in range(max(0, lo[2]), min(k.size[2] - 1, hi[2]) + 1):
                u, v, d = into(x, y, z)
                deep = math.floor(0.5 - d)
                if not 0 <= deep < thick:
                    continue
                u, v = math.floor(u + 0.5), math.floor(v + 0.5)
                what = at(u, v)
                if what is None:
                    continue
                if deep == 0:
                    k.set(x, y, z, line if line and any(at(u + a, v + b) is None for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if v + b >= low) else what)
                elif deep == thick - 1 and rear:
                    k.set(x, y, z, (rear(u, v) or BARE) if callable(rear) else rear)
                else:
                    k.set(x, y, z, RIM)
    return k


def icon(name, size=2, mirrored=False, kind='icon'):
    """One of the mod's own pictures as something to print, size blocks to a dot, with its lower left corner at the middle of the foot."""
    im = Image.open('src/main/resources/assets/civilcraft/textures/item/%s/%s.png' % (kind, name)).convert('RGBA')

    def picture(u, v):
        i, j = u // size, 15 - v // size
        if mirrored:
            i = 15 - i
        if not (0 <= i < 16 and 0 <= j < 16):
            return None
        r, g, b, a = im.getpixel((i, j))
        if a < 128:
            return None
        if r + g + b < 170:
            return INK
        return min(PRINTS, key=lambda n: sum((p - q) ** 2 for p, q in zip(PRINTS[n], (r, g, b))))
    return picture


def moved(picture, du, dv=0):
    return lambda u, v: picture(u - du, v - dv)


def face(u, v, r):
    """The one face there is, at 0, 0 with a head of that size. Eyes, a smile, and what is not one of the two is None."""
    if min(math.hypot((u - 0.36 * r) * 1.35, v - 0.22 * r), math.hypot((u + 0.36 * r) * 1.35, v - 0.22 * r)) <= max(0.6, 0.17 * r):
        return INK
    if abs(math.hypot(u, v - 0.08 * r) - 0.60 * r) <= max(0.5, 0.085 * r) and v < -0.10 * r:
        return INK
    return None


#: How the figures of the leaflet stand. Everything in blocks from between their feet: the head, the hips, the arms from the shoulder out and the legs from the hips down.
POSES = {
    'stand': {'arms': [[(-4, 9), (-5, 5)], [(4, 9), (5, 5)]], 'legs': [[(-2.4, 3), (-3, 0)], [(2.4, 3), (3, 0)]]},
    'wave': {'arms': [[(-4, 9), (-5, 5)], [(5, 13), (7.5, 18)]], 'legs': [[(-2.4, 3), (-3, 0)], [(2.4, 3), (3, 0)]]},
    'cheer': {'arms': [[(-5, 13), (-7.5, 18)], [(5, 13), (7.5, 18)]], 'legs': [[(-2.4, 3), (-3, 0)], [(2.4, 3), (3, 0)]]},
    'point': {'arms': [[(-4, 9), (-5, 5)], [(5, 12), (10, 13)]], 'legs': [[(-2.4, 3), (-3, 0)], [(2.4, 3), (3, 0)]]},
    'lead': {'arms': [[(-5, 12), (-10, 13)], [(4, 9), (5, 5)]], 'legs': [[(-2.4, 3), (-3, 0)], [(2.4, 3), (3, 0)]]},
    'run': {'head': (1.5, 16.5), 'hips': (-0.5, 7), 'arms': [[(-4, 10), (-6, 7)], [(4.5, 9), (7, 11.5)]], 'legs': [[(-4, 5), (-7.5, 5)], [(3.6, 5.4), (4.2, 0)]]},
    'read': {'arms': [[(-4.4, 8.4), (-1.6, 7.6)], [(4.4, 8.4), (1.6, 7.6)]], 'legs': [[(-2.4, 3), (-3, 0)], [(2.4, 3), (3, 0)]]},
}


def person(pose, at=(0, 0), skin=YELLOW, ink=INK, mirrored=False, size=1.0, extra=None):
    """A stick figure to be cut out, twenty two high. pose is one of POSES. extra(u, v) may put something in its hands or on its head."""
    how, r = POSES[pose], 4.7
    head, hips = how.get('head', (0, 17)), how.get('hips', (0, 6.6))
    neck = (head[0] * 0.8 + hips[0] * 0.2, head[1] - r)
    chest = (neck[0], neck[1] - 1.4)
    bones = [(neck, hips)]
    for limb, start in [(a, chest) for a in how['arms']] + [(b, hips) for b in how['legs']]:
        pts = [start] + list(limb)
        bones += zip(pts, pts[1:])

    def picture(u, v):
        u, v = (u - at[0]) / size, (v - at[1]) / size
        if mirrored:
            u = -u
        got = extra(u, v) if extra else None
        if got is not None:
            return got
        d = math.hypot(u - head[0], v - head[1])
        if d <= r + 0.3:
            return ink if d > r - 0.55 else face(u - head[0], v - head[1], r) or skin
        return ink if any(away(u, v, a, b) <= 0.95 for a, b in bones) else None
    return picture


def over(*pictures):
    """Pictures on one sheet, the first on top."""
    def picture(u, v):
        for each in pictures:
            got = each(u, v)
            if got is not None:
                return got
        return None
    return picture


def words(text, u0, v0, block, size=1):
    """Letters as a picture, the middle of the line at u0 and its foot at v0."""
    lit, wide = pixels(text)

    def picture(u, v):
        i, j = (u - u0 + wide * size / 2) // size, 4 - (v - v0) // size
        return block if (i, j) in lit else None
    return picture


def badge(k, x, z, digit, y=9, r=6, pole=True):
    """The number of a step on a red disc, on a stick."""
    rows = DIGITS[digit].split()

    def picture(u, v):
        d = math.hypot(u, v - r)
        if d > r + 0.3:
            return None
        if d > r - 1:
            return WHITE
        i, j = u + 2, 3 - (v - r)
        return WHITE if 0 <= i < 5 and 0 <= j < 7 and rows[int(j)][int(i)] == '#' else RED
    if pole:
        k.fill(x, 1, z - 1, x, y + 1, z - 1, 'stripped_birch_log[axis=y]')
    return card(k, (x, y, z), 2 * r + 2, 2 * r + 1, picture, line=None)


def plot(k, path=None, wide=3, lead=None):
    """The ground of a step: lawn as printed, with a line of dashes round it to cut along, and a strip of paper with arrows to walk up."""
    sx, _, sz = k.size
    for x in range(sx):
        for z in range(sz):
            e = min(x, z, sx - 1 - x, sz - 1 - z)
            cx, cz = max(4 - x, 0, x - sx + 5), max(4 - z, 0, z - sz + 5)
            if math.hypot(cx, cz) > 4.4:
                continue
            dash = e == 1 and ((x if z in (1, sz - 2) else z) % 5 < 3)
            k.soft(x, 0, z, PAPER if e == 0 else INK if dash else LAWN)
    for (x0, z0), (x1, z1) in zip(path or (), (path or ())[1:]):
        n = max(abs(x1 - x0), abs(z1 - z0))
        dx, dz = (x1 > x0) - (x1 < x0), (z1 > z0) - (z1 < z0)
        for i in range(n + 1):
            x, z = x0 + dx * i, z0 + dz * i
            for w in range(-(wide // 2), wide // 2 + 1):
                k.set(x + (w if dz else 0), 0, z + (w if dx else 0), INK if (i + 2 * abs(w)) % 7 == 3 or w == 0 and i % 7 in (4, 5) else PAPER)
    return k


def tabs(k, z, *xs, deep=2):
    """Where a sheet is stuck to the page: a flap bent forward with a slot beside it."""
    for x in xs:
        k.fill(x, 0, z + 1, x + 3, 0, z + deep, WHITE)
        k.set(x, 0, z + deep, INK).set(x + 3, 0, z + deep, INK)
    return k


def strut(k, x, z, high, deep, thick=1):
    """A brace of bare card behind a sheet whose back lies at z."""
    for i in range(1, deep + 1):
        top = round(high * (1 - i / (deep + 1)))
        for y in range(1, top + 1):
            hole = math.hypot(i - deep * 0.32, y - high * 0.30) < min(deep, high) * 0.20
            if not hole:
                k.fill(x, y, z - i, x + thick - 1, y, z - i, RIM if y == top else BARE)
    return k


def strip(k, x, z, y0, y1, wide=2, block=WHITE):
    """A thin strip that holds something up."""
    return k.fill(x, y0, z, x + wide - 1, y1, z, block)


def cloud(k, x, y, z, s=1.0, foot=1):
    """A cloud of card on a strip."""
    puffs = [(-7, 3, 4.2), (-1.5, 5.5, 5.6), (5, 4.4, 4.8), (9.5, 2.4, 3.2)]

    def picture(u, v):
        if v < 0 or not any(math.hypot(u - a * s, v - b * s) <= r * s for a, b, r in puffs) and not (abs(u - 1) < 9 * s and v <= 2 * s):
            return None
        return SKY if v <= 1 else WHITE
    strip(k, x, z - 1, foot, y + 1, 2)
    return card(k, (x, y, z), round(28 * s), round(12 * s), picture, rear=RIM)


def flower(k, x, z, h, colour, face_=False):
    """A flower to press out."""
    r = 3.4

    def picture(u, v):
        d, a = math.hypot(u, v - h), math.atan2(v - h, u)
        if d < 1.7:
            return YELLOW if colour != YELLOW else ORANGE
        if d < r * (0.86 + 0.24 * math.cos(6 * a)):
            return colour
        if u == 0 and v < h or v in (3, 4) and 0 < u <= v - 1 or v in (2, 3) and -v <= u < 0:
            return LIME
        return None
    return card(k, (x, 0, z), 9, h + 5, picture, thick=1, line=None, low=1)


def bush(k, x, z, r=4):
    """A shrub made of two halves pushed into each other."""
    for dx, dz in ((1, 0), (0, 1)):
        for i in range(-r, r + 1):
            for y in range(1, r + 2):
                d = math.hypot(i, (y - 1) * 0.9)
                if d <= r + 0.2:
                    k.soft(x + dx * i, y, z + dz * i, INK if d > r - 0.8 else LIME)
    return k


# 1: mine an ore

def peaks(*tops):
    """A row of mountains. Each top is (u, height, slope). Gives how high the ground is and which side of which mountain it is."""
    def ground(u):
        best = max(tops, key=lambda t: t[1] - t[2] * abs(u - t[0]))
        return best[1] - best[2] * abs(u - best[0]), best
    return ground


def mountain(ground, light, dark, snow, floor=0, holes=()):
    def picture(u, v):
        high, (top, peak, slope) = ground(u)
        if v > high or v < floor or any(hole(u, v) for hole in holes):
            return None
        fold = u - top + 1.6 * math.sin(v * 0.55) + (peak - v) * 0.10
        cap = peak - snow - 2.2 * abs((u * 0.55) % 2 - 1) * 2
        if snow and v > cap:
            return WHITE if fold < 0 else 'light_gray_wool'
        return light if fold < 0 else dark
    return picture


def sketch(*marks, text=None, at=(0, 0)):
    """The back of a sheet: bare card with what somebody drew on it in pencil before it was cut. A mark is a line of dots."""
    lines = [list(zip(m, m[1:])) for m in marks]
    said = words(text, at[0], at[1], 'light_gray_concrete') if text else None

    def picture(u, v):
        # Seen from behind, so left and right change places.
        u = -u
        if said and said(u, v):
            return 'light_gray_concrete'
        if any(away(u, v, a, b) < 0.55 for line in lines for a, b in line) and (u * 3 + v) % 5:
            return 'light_gray_concrete'
        return BARE if (u * 5 + v * 3) % 61 else 'white_terracotta'
    return picture


def rising(k, x, z, y, way, n, wide=2, under=BARE, rail=None, post=6):
    """A flight of card steps along a wall. x, z is the first step on the side of the wall, y the floor it starts from. rail is the side the railing is on, as a step in z or x."""
    dx, dz = DIRS[way]
    ax, az = (0, 1) if dx else (1, 0)
    side = rail or 1
    for i in range(n):
        px, pz = x + dx * i, z + dz * i
        for w in range(wide):
            qx, qz = px + ax * w * side, pz + az * w * side
            k.set(qx, y + 1 + i, qz, STEP + '[facing=%s]' % way).air(qx, y + 2 + i, qz, qx, y + 5 + i, qz)
            if i:
                k.set(qx, y + i, qz, under)
        ox, oz = px + ax * (wide - 1) * side, pz + az * (wide - 1) * side
        if i % post == post - 1:
            k.fill(ox, 1, oz, ox, y + i - 1, oz, 'stripped_birch_log[axis=y]')
        ox, oz = ox + ax * side, oz + az * side
        if rail:
            k.soft(ox, y + 1 + i, oz, RIM).soft(ox, y + 2 + i, oz, FENCE)
    return k


def deck(k, x0, z0, x1, z1, y, rails='', legs=True):
    """A floor of card on legs. rails names the sides with a railing."""
    k.fill(x0, y, z0, x1, y, z1, RIM)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            k.air(x, y + 1, z, x, y + 3, z)
            if ('n' in rails and z == z0 or 's' in rails and z == z1 or 'w' in rails and x == x0 or 'e' in rails and x == x1):
                k.set(x, y + 1, z, FENCE)
    if legs:
        for x in (x0, x1):
            for z in (z0, z1):
                k.fill(x, 1, z, x, y - 1, z, 'stripped_birch_log[axis=y]')
    return k


def mine(c):
    k = seed(Giant(c.build('leaflet_step_1', (50, 60, 48), 'the first step of the leaflet: a mountain that unfolds in three sheets with the sun up behind it, and a pick cut out as large as a house. The free one '
                           'is in the chest beside the way in and the rock is behind the first sheet. Nobody printed the back')), 'mine')
    M, A, B, C = 24, 37, 27, 15
    cave = 14
    slant = lambda u, steep: (24.4 - abs(u)) * steep
    # The first sheet: a green hill with a hole in it.
    hill = lambda u: min(12.5 + 3.6 * math.cos((u + 9) * 0.17), slant(u, 2.4))
    hole = lambda u, v: abs(u - (cave - M)) <= 3 and v <= 5 or math.hypot(u - (cave - M), v - 5) <= 3.4

    def green(u, v):
        if v > hill(u) or hole(u, v):
            return None
        tuft = (u * 7 + (v // 4) * 11) % 13
        return 'green_concrete' if v % 4 == 2 and tuft == 0 or v % 4 == 3 and tuft in (1, 12) else LIME if v > hill(u) - 5 - math.sin(u * 0.5) else 'lime_wool'
    card(k, (M, 0, A), 49, 18, green, rear=sketch([(-20, 4), (-9, 13), (4, 9), (16, 14), (21, 6)], text='BACK', at=(-8, 5)))
    # The second: grey rock with a timbered door in it, and a window high up.
    door = lambda u, v: abs(u + 8) <= 1 and v <= 4
    ledge = lambda u, v: abs(u - 12) <= 1 and 15 <= v <= 18
    edge = lambda steep: lambda u, v: v > slant(u, steep)
    rock = mountain(peaks((-9, 35, 1.5), (12, 27, 1.2)), 'light_gray_concrete', 'cyan_terracotta', 7, holes=(door, ledge, edge(2.6)))
    timber = lambda u, v: 'brown_concrete' if not door(u, v) and abs(u + 8) <= 2 and v <= 5 else None
    card(k, (M, 0, B), 49, 36, over(timber, rock), rear=sketch([(-22, 6), (-10, 31), (2, 14), (12, 24), (22, 4)], text='DRAFT 4', at=(5, 22)))
    # The third: far away and blue.
    pass_ = lambda u, v: abs(u - 12) <= 1 and 15 <= v <= 18
    blue = mountain(peaks((4, 52, 2.0), (-15, 36, 1.7), (20, 34, 1.9)), SKY, 'cyan_concrete', 10, holes=(pass_, edge(3.4)))
    card(k, (M, 0, C), 49, 53, blue, rear=sketch([(-22, 8), (-15, 32), (-6, 20), (4, 48), (15, 24), (20, 30), (23, 6)], [(-4, 36), (12, 36)], text='FRIENDLIER', at=(4, 9)))
    # The sun, on its strip, is pleased with all of it.
    sx, sy, r = 9, 45, 8.4

    def sun(u, v):
        d, a = math.hypot(u, v), math.atan2(v, u)
        if d <= r:
            return face(u, v, r) or (ORANGE if math.hypot(abs(u) - 5.2, v + 1.6) < 1.2 else YELLOW)
        if d <= 13.2 and abs((a * 12 / TAU) % 1 - 0.5) < 0.30 * (13.6 - d) / 5:
            return ORANGE
        return None
    strip(k, sx - 1, 7, 1, sy - 5, 3)
    card(k, (sx, sy, 8), 28, 14, sun, low=-14)
    cloud(k, 40, 41, 21, 0.8), cloud(k, 7, 27, 32, 0.62)
    # The pick, large enough for anyone who missed it. It is the one in the chest.
    card(k, (18, 1, 42), 64, 32, icon('paper_punch', 2), thick=2)
    k.fill(18, 1, 41, 22, 2, 41, WHITE)
    # One of them is very pleased with it.
    card(k, (39, 1, 45), 20, 23, person('cheer'), thick=1, line=None)
    badge(k, 6, 44, '1')
    plot(k, [(M, 47), (M, 44), (cave, 44), (cave, 32), (28, 32)])
    tabs(k, A, 4, 22, 34, 42), tabs(k, B, 6, 24, 40), tabs(k, C, 4, 20, 42)
    # The chest with the free one in it stands beside the way in, with an arrow over it.
    k.fill(8, 1, 40, 10, 1, 41, RIM).loot(9, 2, 41, 'south')
    card(k, (9, 5, 40), 7, 7, lambda u, v: RED if abs(u) <= (v if v < 4 else 1) else None, thick=1, line=None)
    k.note(11, 1, 41, 'Step 1', 'Mine an ore.\n\nThe dark rock behind the green hill has four kinds of ore in it. Break one.', 'The pick is in the chest. It is free.\n\nIt was free for the last person too.', facing='south')
    # Behind the hill lies the rock, with all four ores in it from the start.
    ores = ['cc:graphite_ore', 'cc:bent_staple_ore', 'cc:highlight_ore', 'cc:gloss_ore']
    n = 0
    for x in range(28, 42):
        for z in range(28, 36):
            for y in range(1, 7):
                d = math.sqrt(((x - 35) / 6.2) ** 2 + ((z - 31.5) / 3.6) ** 2 + ((y - 1) / 5.4) ** 2)
                if d <= 1 and k.empty(x, y, z):
                    n += 1
                    k.set(x, y, z, ores[(n // 5) % 4] if n % 5 == 2 else 'gray_concrete' if (x + y * 2 + z) % 3 else 'cyan_terracotta')
    # -- the back. In by the timbered door, up along the grey sheet, through a gap in both and up to the sun
    k.set(16, 4, B - 2, 'lantern[hanging=true]').set(16, 5, B - 2, RIM)
    rising(k, 20, B - 2, 0, 'east', 14, rail=-1)
    deck(k, 34, C + 1, 41, B - 2, 14, 'e')
    k.air(35, 15, C - 1, 37, 18, C + 1).air(35, 15, B - 1, 37, 18, B)
    k.fill(35, 14, C - 1, 37, 14, C, RIM).fill(35, 14, B - 1, 37, 14, B, RIM)
    deck(k, 34, C - 5, 41, C - 2, 14, 'en')
    rising(k, 33, C - 2, 14, 'west', 21, rail=-1)
    deck(k, 6, C - 5, 12, C - 2, 35, 'wn')
    k.fill(6, 36, C - 2, 7, 36, C - 2, FENCE)
    strut(k, 44, B - 1, 14, 8), strut(k, 10, B - 1, 20, 8), strut(k, 46, C - 1, 10, 9), strut(k, 44, A - 1, 7, 6), strut(k, 24, A - 1, 8, 6)
    k.loot(7, 36, C - 4, 'east', table='leaflet_high').set(12, 36, C - 5, LAMP)
    # Where it was put together: a table, glue, and what they said about it.
    k.table(20, 1, 6, 4, 2, 'birch', ('candle[candles=3,lit=true]', 'flower_pot', 'white_carpet')).chair(21, 1, 8, 'north', 'birch_stairs').set(25, 1, 6, 'cauldron').set(26, 1, 6, 'barrel[facing=up]').set(26, 2, 6, LAMP)
    k.set(28, 1, 5, 'white_wool').set(29, 1, 5, 'white_wool').set(28, 1, 4, 'white_carpet').set(18, 1, 7, 'cartography_table')
    k.note(30, 1, 7, 'On the Back of the Hill', 'DRAFT 1. A hole in the ground. People asked who had fallen in.', 'DRAFT 4. A mountain. People asked whether it was safe. The sun has been given a face.',
           'DRAFT 5. People asked what is behind the mountain. Nothing is behind the mountain. Please do not print this side.', facing='south')
    k.finish(ground=LAWN)


# 2: make a tool

def bench(c):
    k = seed(Giant(c.build('leaflet_step_2', (58, 52, 46), 'the second step of the leaflet: a workbench folded out of one sheet, as large as a barn, with three lumps and two sticks laid out on it the way they '
                           'have to lie. The plan of it hangs behind, for anyone who cannot see it. There is a workshop in the drawer side and a stair to the top')), 'bench')
    M, X0, X1, Z0, Z1, T = 29, 16, 41, 13, 36, 17
    # The plan on the wall: white lines on blue, with a figure that points at it.

    def plan(u, v):
        if v in (0, 40) or abs(u) == 26:
            return WHITE
        for a, b in (((-13, 6), (13, 6)), ((-13, 6), (-13, 20)), ((13, 6), (13, 20)), ((-13, 20), (13, 20)), ((-13, 20), (-8, 27)), ((13, 20), (18, 27)), ((-8, 27), (18, 27)), ((18, 27), (18, 13)), ((18, 13), (13, 6)),
                     ((-4.3, 20), (0.7, 27)), ((4.3, 20), (9.3, 27)), ((-11.4, 22.3), (14.7, 22.3)), ((-9.7, 24.6), (16.4, 24.6)), ((-17, 6), (-17, 20)), ((-13, 2.6), (13, 2.6))):
            if away(u, v, a, b) < 0.5:
                return WHITE
        if any(abs(u - a) + abs(v - b) <= 1 for a, b in ((-17, 6), (-17, 20), (-13, 2.6), (13, 2.6))):
            return WHITE
        return SKY if u % 6 == 0 or v % 6 == 3 else BLUE
    card(k, (M, 1, 7), 53, 41, over(words('BENCH', 5, 32, WHITE), words('2', -21, 32, WHITE), plan), line=WHITE, rear=sketch([(-20, 8), (20, 8), (20, 30), (-20, 30), (-20, 8)], text='LARGER', at=(0, 17)))
    strut(k, 10, 5, 26, 4), strut(k, 47, 5, 26, 4)
    card(k, (8, 1, 12), 24, 23, person('point'), thick=1, line=None)
    # The bench: four printed sides and a top with nine squares.

    def side(tool):
        def picture(u, v):
            if abs(u) >= 11 or v <= 2 or v >= 14:
                return 'brown_concrete' if abs(u) < 12 or v < 3 or v > 13 else 'orange_terracotta'
            got = tool(u, v)
            return got or ('yellow_terracotta' if v % 4 == 2 else 'orange_terracotta')
        return picture

    def saw(u, v):
        if away(u, v, (-8, 6), (3, 10.5)) < 1.7:
            return 'light_gray_concrete' if (u + v) % 3 or away(u, v, (-8, 6), (3, 10.5)) < 1 else INK
        return RED if away(u, v, (5, 10), (8, 12)) < 2.1 else None

    def hammer(u, v):
        return 'light_gray_concrete' if away(u, v, (-4, 11), (4, 11)) < 1.6 else RED if away(u, v, (0, 3), (0, 9)) < 1.1 else None
    way_in = lambda u, v: 3 <= u <= 5 and v <= 5
    drawer = lambda u, v: INK if -9 <= u <= -1 and 3 <= v <= 8 and (u in (-9, -1) or v in (3, 8)) else 'brown_concrete' if -9 <= u <= -1 and 3 <= v <= 8 else None
    front = side(lambda u, v: drawer(u, v) or (INK if 2 <= u <= 6 and v <= 6 else None))
    mid = (X0 + X1) / 2
    card(k, (round(mid), 1, Z1), 26, 15, lambda u, v: None if way_in(u, v) else front(u, v))
    card(k, (round(mid), 1, Z0), 26, 15, side(hammer), yaw=180)
    for x, yaw, tool in ((X0, 90, saw), (X1, -90, hammer)):
        card(k, (x, 1, (Z0 + Z1) / 2), 22, 15, side(tool), yaw=yaw)
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            u, w = x - X0 - 2, z - Z0 - 1
            rim = not (0 <= u <= 21 and 0 <= w <= 21)
            k.set(x, T, z, 'brown_concrete' if rim else INK if u % 7 == 0 or w % 7 == 0 else 'yellow_terracotta' if (u // 7 + w // 7) % 2 else 'orange_terracotta')
            k.set(x, 0, z, PLANK) if X0 < x < X1 and Z0 < z < Z1 else None
            if X0 < x < X1 and Z0 < z < Z1:
                k.air(x, 1, z, x, T - 1, z)
    # What lies on it: three lumps in the far row and two sticks down the middle.
    for x in (21, 28, 35):
        def lump(u, v):
            d = max(abs(u) * 1.1 + abs(v - 4) * 0.5, abs(v - 4) * 1.05)
            return None if d > 4.1 else WHITE if u < 0 and v > 5 and d < 2.8 else 'gray_concrete' if u + 4 > v else 'light_gray_concrete'
        card(k, (x, T + 1, 18), 9, 9, lump)
    for z in (25, 32):
        card(k, (28, T + 1, z), 5, 9, lambda u, v: 'orange_terracotta' if abs(u - (v - 4) * 0.25) < 1.6 else None)
    # And what comes of it, in a flash.
    prize = moved(icon('ruler', 1), -8, -8)

    def flash(u, v):
        got = prize(u, v)
        if got:
            return got
        a, d = math.atan2(v, u), math.hypot(u, v)
        return YELLOW if d < 11.4 + 3.4 * math.cos(a * 11) else None
    strip(k, 28, 11, T + 1, 24, 3)
    card(k, (29, 36, 12), 32, 15, flash, low=-15)
    # The drawer, pulled out, with everything in it that is not a tool.
    k.fill(20, 1, Z1 + 1, 28, 1, Z1 + 6, 'brown_concrete').fill(20, 2, Z1 + 1, 28, 5, Z1 + 6, 'orange_terracotta').air(21, 2, Z1 + 1, 27, 5, Z1 + 5).fill(23, 3, Z1 + 7, 25, 3, Z1 + 7, YELLOW)
    k.set(22, 2, Z1 + 2, 'white_wool').set(23, 2, Z1 + 4, 'barrel[facing=up]').set(26, 2, Z1 + 3, 'yellow_wool').set(27, 2, Z1 + 1, 'red_wool').set(25, 2, Z1 + 1, 'decorated_pot').set(22, 2, Z1 + 5, 'flower_pot')
    # In the bench: a workshop, and the stair to the top.
    f = 1
    k.shelves(33, f, Z0 + 2, 'south', 6, 3).set(24, f, Z0 + 2, 'smithing_table').set(25, f, Z0 + 2, 'crafting_table').set(26, f, Z0 + 2, 'furnace[facing=south]').set(27, f, Z0 + 2, 'furnace[facing=south]').set(28, f, Z0 + 2, 'stonecutter[facing=south]')
    k.set(29, f, Z0 + 2, 'grindstone[face=floor,facing=south]').set(30, f, Z0 + 2, 'barrel[facing=up]').set(30, f + 1, Z0 + 2, LAMP)
    k.table(27, f, 23, 5, 3, 'birch', ('candle[candles=3,lit=true]', 'flower_pot', 'white_carpet', 'white_carpet')).chair(29, f, 26, 'south', 'birch_stairs').chair(28, f, 22, 'north', 'birch_stairs').crates(37, f, 31, 7)
    k.lamps(9, (24, 20), (34, 20), (24, 31), (34, 31))
    rising(k, X0 + 2, Z0 + 5, 0, 'south', 17, rail=1)
    k.fill(X0 + 1, 1, Z0 + 5, X0 + 1, T - 1, Z1 - 1, BARE)
    for x in range(X0, X1 + 1):
        for z in (Z0, Z1):
            k.set(x, T + 1, z, FENCE)
    for z in range(Z0, Z1 + 1):
        for x in (X0, X1):
            k.set(x, T + 1, z, FENCE)
    # One of each stands outside as well, for whoever is in a hurry.
    k.set(42, 1, 40, 'crafting_table').set(43, 1, 40, 'furnace[facing=south]').set(44, 1, 40, 'barrel[facing=up]').set(44, 2, 40, LAMP)
    k.note(38, 1, 40, 'Step 2', 'Make a tool.\n\nTake what you broke to the bench. Refine it, then put it with a stick.', 'The picture on the wall is a bench. It is very clear.\n\nMake whichever one you like.', facing='south')
    k.note(25, T + 1, 29, 'On the Bench', 'Three of the hard thing at the top. Two sticks below.', 'We tried it with the sticks at the top. People wrote to us about it for years.', facing='south')
    k.loot(39, T + 1, 34, 'west', table='leaflet_high')
    badge(k, 7, 41, '2')
    plot(k, [(33, 45), (33, 37)])
    tabs(k, 7, 4, 20, 34, 49), tabs(k, Z1, 36, 16)
    k.finish(ground=LAWN)


# 3: hit the target

def target(c):
    k = seed(Giant(c.build('leaflet_step_3', (58, 50, 52), 'the third step of the leaflet: a target on an easel as high as a church with one arrow in it, dead in the middle. The way up is behind it, through the hole and '
                           'out along the arrow. The one to practise on stands in the ring below and people hold up numbers whatever happens')), 'target')
    M, CY, R, F = 29, 25, 19, 15
    hole = lambda u, v: abs(u) <= 1 and 0 <= v - CY + 3 <= 3

    def rings(u, v):
        d = math.hypot(u, v - CY)
        if d > R + 0.3 or hole(u, v):
            return None
        return YELLOW if d < 4 else WHITE if int((d - 4) // 5) % 2 else RED
    # The easel: two legs in front, one behind and a ledge for it to stand on.
    for s_ in (-1, 1):
        k.line((M + s_ * 5, 46, F - 3), (M + s_ * 21, 0, F - 3), 'stripped_birch_log[axis=y]', 1)
    k.line((M, 45, F - 4), (M, 1, 3), 'stripped_birch_log[axis=y]', 1)
    k.fill(M - 17, 5, F - 3, M + 17, 5, F + 2, 'stripped_birch_log[axis=x]')
    card(k, (M, 0, F), 2 * R + 2, CY + R + 1, rings, thick=3, low=5, rear=sketch([(-12, 25), (12, 25)], [(0, 13), (0, 37)], text='HERE', at=(0, 30)))
    # The arrow. It is thick enough to walk on.
    for z in range(F + 1, 41):
        k.fill(M - 1, CY - 3, z, M + 1, CY - 3, z, 'brown_concrete' if z % 6 else 'orange_terracotta').set(M, CY - 4, z, 'brown_concrete')
        k.set(M - 2, CY - 3, z, INK).set(M + 2, CY - 3, z, INK)
        if z < 38:
            k.set(M - 2, CY - 2, z, FENCE).set(M + 2, CY - 2, z, FENCE)
    k.air(M - 1, CY - 2, F - 2, M + 1, CY + 1, F)
    k.fill(M - 1, CY - 3, F - 2, M + 1, CY - 3, F, 'brown_concrete')
    for z in range(30, 41):
        for q in range(2, 7):
            if q - 2 <= (z - 29) * 0.9 and q - 1 <= (47 - z) * 0.7:
                what = INK if q == 6 or z == 40 else RED if z % 4 else WHITE
                k.set(M - q, CY - 3 + (q - 2) // 2, z, what).set(M + q, CY - 3 + (q - 2) // 2, z, what).set(M, CY - 3 - q, z, what)
    deck(k, M - 3, 38, M + 3, 44, CY - 3, 'we', legs=False)
    k.fill(M - 3, CY - 2, 44, M - 2, CY - 2, 44, FENCE).fill(M + 2, CY - 2, 44, M + 3, CY - 2, 44, FENCE)
    k.fill(M - 3, CY - 3, 44, M + 3, CY - 3, 44, WHITE).loot(M - 2, CY - 2, 42, 'east', table='leaflet_high').set(M + 2, CY - 2, 42, LAMP)
    # Whoever steps off the end lands on something soft.
    k.fill(M - 2, 0, 46, M + 2, 0, 50, 'slime_block')
    # The way up is behind it.
    k.fill(M - 3, 1, F - 3, M + 3, CY - 4, F - 3, BARE)
    deck(k, M - 2, F - 7, M + 3, F - 4, CY - 3, 'n')
    k.air(M - 1, CY - 2, F - 3, M + 1, CY + 1, F - 3).fill(M - 1, CY - 3, F - 3, M + 1, CY - 3, F - 3, 'brown_concrete')
    k.fill(M - 3, 1, F - 3, M - 3, CY - 2, F - 3, BARE).ladder(M - 3, F - 4, 1, CY - 2, 'north', None)
    k.fill(M + 3, CY - 2, F - 7, M + 3, CY - 2, F - 4, FENCE)
    # The ring, and the one it is all about in the middle of it.
    cx, cz = M, 31
    for x in range(M - 10, M + 11):
        for z in range(cz - 10, cz + 11):
            d = math.hypot(x - cx, z - cz)
            if d <= 9.4:
                k.set(x, 0, z, INK if d > 8.5 else YELLOW if d < 1.5 else WHITE if int(d // 2.4) % 2 else RED)
    k.zone('target', cx, 1, cz, cx, 1, cz)
    # The public. It is always the same score.
    for x, yaw, marks in ((5, -90, ('10', '10', '9')), (53, 90, ('10', '10', '10'))):
        for i, mark in enumerate(marks):
            z = 19 + i * 13
            lit, wide = pixels(mark)
            board = lambda u, v, lit=lit, wide=wide: (INK if (u + wide // 2, 27 - v) in lit else WHITE) if abs(u) <= 4 and 22 <= v <= 28 else RED if abs(u) == 4 and 18 <= v < 22 else None
            card(k, (x, 1, z), 18, 30, over(board, person('cheer')), yaw=yaw, line=None)
    k.note(M, 1, 43, 'Step 3', 'Hit the target.\n\nStand in front of it and hit it. It stays up.', 'It has been hit a great many times. It has never said a word.\n\nYou can leave when you are ready.', facing='south')
    k.note(M + 2, CY - 2, F - 6, 'Behind the Target', 'Somebody has to put the arrow in before the picture is taken. It goes in from this side.', 'It looks better like that. Everybody who sees it thinks they could have done it.', facing='north')
    badge(k, 7, 48, '3')
    plot(k, [(M - 7, 51), (M - 7, 40)])
    k.finish(ground=LAWN)


# 4: open a chest

def balloon(k, x, y, z, colour, foot=1, r=3.2):
    """A round of card on a string."""
    k.fill(x, foot, z, x, round(y - r) - 1, z, 'white_stained_glass_pane')
    return card(k, (x, y, z), 9, 5, lambda u, v: None if math.hypot(u, v) > r + 0.2 and not (u == 0 and v == -4) else WHITE if math.hypot(u + 1.3, v - 1.3) < 0.9 else colour, thick=1, line=None, low=-4)


def present(c):
    k = seed(Giant(c.build('leaflet_step_4', (50, 58, 48), 'the fourth step of the leaflet: a chest as large as a hall with its lid thrown open, and out of it on a spring jumps somebody who cannot believe their luck. '
                           'The keyhole is the door. The real chest stands inside on a cushion and is the only one there is')), 'present')
    X0, X1, Z0, Z1, T, M = 6, 43, 11, 34, 18, 24
    keyhole = lambda u, v: abs(u) <= 1 and v <= 4 or math.hypot(u, v - 6) <= 2.7

    def boards(wide):
        def picture(u, v):
            if abs(u) >= wide - 2 or v <= 1 or v >= T - 2:
                return 'brown_concrete'
            return 'orange_terracotta' if v % 5 else 'yellow_terracotta'
        return picture
    long_, short = boards(19), boards(12)
    card(k, (M, 1, Z1), 38, T, lambda u, v: None if keyhole(u, v) else 'light_gray_concrete' if math.hypot(u, v - 6) < 4.8 or abs(u) <= 3 and v <= 5 else long_(u, v))
    card(k, (M + 1, 1, Z0), 38, T, long_, yaw=180)
    card(k, (X0, 1, (Z0 + Z1) / 2), 24, T, short, yaw=90), card(k, (X1, 1, (Z0 + Z1) / 2), 24, T, short, yaw=-90)
    for x in range(X0 + 2, X1 - 1):
        for z in range(Z0 + 1, Z1 - 1):
            k.air(x, 1, z, x, T + 1, z)
            k.set(x, 0, z, 'red_wool' if abs(x - M) <= 2 else PLANK)
    k.air(M - 1, 1, Z1 - 1, M + 1, 5, Z1).fill(M - 1, 0, Z1 - 2, M + 1, 0, Z1 + 1, 'red_wool')
    # The lid stands straight up on the far edge and is hollow, with two floors in it.
    L0, L1, Y0, Y1 = Z0 - 8, Z0, T + 1, T + 25
    for x in range(X0, X1 + 1):
        for y in range(Y0, Y1 + 1):
            for z in range(L0, L1 + 1):
                e = min(x - X0, X1 - x, y - Y0, Y1 - y)
                if z == L0 or e == 0:
                    corner = sum((x in (X0, X1), y in (Y0, Y1), z in (L0, L1))) >= 2
                    k.set(x, y, z, INK if corner else 'brown_concrete' if min(x - X0, X1 - x) < 3 or min(y - Y0, Y1 - y) < 3 else 'orange_terracotta' if y % 5 else 'yellow_terracotta')
                elif z == L0 + 1:
                    k.set(x, y, z, 'red_wool' if (x + y) % 8 < 4 else 'pink_wool')
    for y in (T + 9, T + 17):
        k.fill(X0 + 1, y, L0 + 2, X1 - 1, y, L1 - 1, PLANK).fill(X0 + 1, y + 1, L1 - 1, X1 - 1, y + 1, L1 - 1, FENCE)
    # A flash of light, a spring and somebody on it.
    def burst(u, v):
        a, d = math.degrees(math.atan2(v, u)), math.hypot(u, v)
        return YELLOW if 7 < d < (29 if int(a // 9) % 4 == 1 else 23) and int((a - 4) // 9) % 2 == 0 and 8 < a < 172 else None
    card(k, (M, T, Z0 + 3), 60, 30, burst, thick=1, line=None)
    k.fill(M - 8, 1, Z0 + 3, M - 8, T + 4, Z0 + 3, WHITE).fill(M + 8, 1, Z0 + 3, M + 8, T + 4, Z0 + 3, WHITE)
    zig = [(-3, 0), (3, 3), (-3, 6), (3, 9), (-3, 12), (3, 15), (0, 17)]
    card(k, (M, 5, 20), 11, 18, lambda u, v: RED if any(away(u, v, a, b) < 1.0 for a, b in zip(zig, zig[1:])) else None, line=None)
    k.fill(M - 4, 1, 18, M + 4, 4, 21, WHITE).fill(M - 4, 4, 18, M + 4, 4, 21, RED)
    card(k, (M, T + 4, 20), 20, 24, person('cheer'), thick=2, line=None)
    # The party it is held for.
    k.fill(M - 2, 1, 27, M + 2, 1, 29, 'red_wool').fill(M - 1, 2, 27, M + 1, 2, 28, 'yellow_wool').loot(M, 3, 28, 'south')
    k.note(M - 3, 1, 31, 'Step 4', 'Open the chest.\n\nIt is the only one. It is not locked.', 'Whatever is in it is yours. This has been checked.', facing='south')
    for x, way in ((X0 + 9, 'east'), (X1 - 9, 'west')):
        k.table(x - 1, 1, 23, 3, 5, 'birch', ('cake', 'cake', 'candle[candles=3,lit=true]', 'flower_pot', 'candle[candles=2,lit=true]'))
        for z in (23, 25, 27):
            k.chair(x - 2, 1, z, 'east', 'birch_stairs').chair(x + 2, 1, z, 'west', 'birch_stairs')
    for x, y, z, colour in ((X0 + 5, 13, 18, RED), (X0 + 8, 15, 16, BLUE), (X1 - 5, 14, 17, YELLOW), (X1 - 8, 12, 31, RED), (X0 + 6, 12, 31, LIME), (X1 - 4, 13, 26, BLUE)):
        balloon(k, x, y, z, colour)
    k.crates(X1 - 5, 1, 31, 5).set(X0 + 4, 1, 28, 'barrel[facing=up]').set(X0 + 4, 2, 28, LAMP).set(X1 - 4, 1, 22, 'barrel[facing=up]').set(X1 - 4, 2, 22, LAMP)
    # Up the side to the rim, into the lid and on to its top shelf.
    rising(k, X0 + 3, Z1 - 3, 0, 'north', 18, rail=1)
    k.fill(X0 + 2, 1, Z1 - 21, X0 + 2, T, Z1 - 3, BARE)
    k.fill(X0 + 2, T, Z0 + 1, X0 + 6, T, Z0 + 2, PLANK).air(X0 + 2, T + 1, Z0 + 1, X0 + 6, T + 4, Z0 + 2)
    k.air(X0 + 2, T + 2, L1, X0 + 5, T + 5, L1).fill(X0 + 1, T + 1, L0 + 2, X1 - 1, T + 1, L1, PLANK).air(X0 + 2, T + 2, L0 + 2, X1 - 1, T + 5, L1)
    for x, y in ((X1 - 3, T + 2), (X0 + 4, T + 10)):
        k.fill(x, y, L0 + 1, x, y + 7, L0 + 1, 'brown_concrete').air(x, y, L0 + 2, x, y + 9, L0 + 2).ladder(x, L0 + 2, y, y + 7, 'south', None)
    k.fill(X0 + 6, T + 2, L1, X1 - 1, T + 2, L1, FENCE)
    k.loot(X1 - 4, T + 18, L0 + 3, 'west', table='leaflet_high').set(X1 - 4, T + 18, L0 + 5, LAMP)
    k.bed(X0 + 14, T + 10, L0 + 3, 'west', 'red').set(X0 + 16, T + 10, L0 + 2, 'barrel[facing=up]').set(X0 + 16, T + 11, L0 + 2, LAMP).set(X0 + 20, T + 10, L0 + 2, 'bookshelf').set(X0 + 21, T + 10, L0 + 2, 'bookshelf').set(X0 + 24, T + 2, L0 + 2, 'barrel[facing=south]').set(X0 + 25, T + 2, L0 + 2, 'barrel[facing=south]')
    k.note(X1 - 7, T + 18, L0 + 3, 'In the Lid', 'He has been up there with his arms in the air since the page was opened.', 'We asked what it was that he found. He said it was the opening.', facing='south')
    # The key is on the lawn. It has never been needed.
    for x in range(30, 45):
        k.fill(x, 1, 40, x, 1, 41, YELLOW)
    for x in range(24, 32):
        for z in range(36, 46):
            d = math.hypot(x - 27.5, z - 40.5)
            if 2 < d < 4.3:
                k.set(x, 1, z, YELLOW)
    k.fill(41, 1, 42, 42, 1, 44, YELLOW).fill(44, 1, 42, 44, 1, 43, YELLOW)
    badge(k, 7, 42, '4')
    plot(k, [(M - 6, 47), (M - 6, 38), (M, 38), (M, 36)])
    k.finish(ground=LAWN)


# 5: read a page

def page(c):
    k = seed(Giant(c.build('leaflet_step_5', (58, 58, 48), 'the fifth step of the leaflet: one page that comes down off a roll as high as a tower and runs out across the lawn, and a reading glass over the line that '
                           'matters. One name on it was blacked out and there is a room behind the black')), 'page')
    X0, X1, BACK_, BEND, FRONT, TOP = 7, 40, 12, 9, 36, 48
    M = (X0 + X1) // 2
    rows, rnd = {}, __import__('random').Random('small print')
    for row in range(40):
        at, line = X0 + 3, set()
        while at < X1 - 4:
            n = rnd.randint(2, 6)
            line |= set(range(at, min(at + n, X1 - 3)))
            at += n + 1
        rows[row] = line if row % 7 != 6 else {q for q in line if q < X0 + 16}

    def said(x, v):
        """What is printed v blocks up from the front edge of the sheet."""
        if v % 3 == 1 and 3 < v < 26 and x in rows[v // 3]:
            return 'gray_concrete'
        return WHITE
    lines = over(words('PLEASE', 0, 41, INK), words('READ', 0, 34, RED))
    name = lambda x, y: 27 <= y <= 29 and M - 8 <= x <= M + 9
    for x in range(X0, X1 + 1):
        side = x in (X0, X1)
        # Along the lawn, round the bend and up to the roll.
        for z in range(BACK_ + BEND, FRONT + 1):
            k.set(x, 0, z, INK if side or z == FRONT else said(x, FRONT - z))
        for y in range(0, BEND + 1):
            for z in range(BACK_, BACK_ + BEND + 1):
                d = math.hypot(y - BEND, z - BACK_ - BEND)
                if BEND - 0.5 <= d < BEND + 0.5:
                    k.set(x, y, z, INK if side else WHITE)
                elif BEND + 0.5 <= d < BEND + 1.6 and z > BACK_ - 1:
                    k.set(x, y, z, BARE)
        for y in range(BEND, TOP + 1):
            what = lines(x - M, y) or ('gray_concrete' if y % 3 == 1 and 12 < y < 32 and x in rows[y // 3 + 12] else WHITE)
            k.set(x, y, BACK_, INK if side else 'black_stained_glass' if name(x, y) else what).set(x, y, BACK_ - 1, 'air' if name(x, y) else BARE if (x * 5 + y * 3) % 61 else 'white_terracotta')
        # The roll it comes off.
        for y in range(TOP - 4, TOP + 7):
            for z in range(BACK_ - 9, BACK_ + 2):
                d = math.hypot(y - TOP - 0.5, z - BACK_ + 4.5)
                if d <= 4.9:
                    k.set(x, y, z, (INK if d > 4 else BARE if int(d * 1.3) % 2 else WHITE) if side else WHITE if d > 3.9 else 'air' if d < 0 else BARE)
    # Two posts carry the roll.
    for x in (X0 - 2, X1 + 2):
        k.fill(x, 1, BACK_ - 5, x, TOP + 1, BACK_ - 4, 'stripped_birch_log[axis=y]').fill(min(x, x + (1 if x < M else -1)), TOP, BACK_ - 5, max(x, x + (1 if x < M else -1)), TOP + 1, BACK_ - 4, 'stripped_birch_log[axis=x]')
        k.fill(x - 1, 0, BACK_ - 8, x + 1, 0, BACK_ - 1, 'stripped_birch_log[axis=z]')
    # The glass, and what it says when one looks properly.
    gx, gy, gz, r = 43, 22, 27, 11
    big = words('ALL', 0, -5, INK, 2)

    def lens(u, v):
        d = math.hypot(u, v)
        if d > r + 1.4:
            return None
        if d > r - 0.6:
            return YELLOW if (math.atan2(v, u) + 0.4) % 1.5 > 0.25 else 'yellow_wool'
        return big(u, v) or (WHITE if 6.5 < math.hypot(u + 1, v - 1) < 8 and u < -2 and v > 3 else 'light_blue_stained_glass')
    card(k, (gx, gy, gz), 28, 14, lens, thick=2, line=None, low=-14, rear=lambda u, v: None if math.hypot(u, v) > r - 0.6 else 'light_blue_stained_glass')
    for x in range(gx - r - 1, gx + r + 2):
        for y in range(gy - r - 1, gy + r + 2):
            if math.hypot(x - gx, y - gy) <= r - 0.6:
                k.set(x, y, gz - 1, 'light_blue_stained_glass')
            elif math.hypot(x - gx, y - gy) <= r + 1.4:
                k.set(x, y, gz - 1, YELLOW)
    k.line((gx + 7, gy - 9, gz), (gx + 11, 1, gz), RED, 1)
    k.fill(gx + 10, 0, gz - 1, gx + 12, 1, gz + 1, 'gray_concrete')
    # A reader, and the page itself to read, on a desk in the middle of the sheet.
    leaf = lambda u, v: (INK if v in (8, 10) and abs(u) < 3 else WHITE) if abs(u) <= 3 and 6 <= v <= 12 else None
    card(k, (4, 1, 34), 14, 23, over(leaf, person('read')), thick=1, line=None)
    k.bench(M - 3, 1, 27, 'north', 3, 'birch_stairs').bench(M + 2, 1, 27, 'north', 3, 'birch_stairs').set(M + 6, 1, 27, 'barrel[facing=up]').set(M + 6, 2, 27, LAMP)
    k.note(M, 1, 23, 'Step 5', 'Read a page.\n\nThis is the page. It is short.', 'You are in a copy of the world. Copies are made of single things. This one was made of a leaflet like this one.\n\nThe tunnel home is in the middle. Do not wander off.',
           'There is more on the back. The back is blank.', facing='south')
    # -- the back is not quite blank: a stair up to the room behind the black bar, and on to the top of the roll
    f = 24
    B = BACK_ - 2
    k.fill(X0 + 3, f, 3, X1 - 3, f, B, PLANK)
    for x in range(X0 + 3, X1 - 2):
        for z in range(3, B + 1):
            edge = x in (X0 + 3, X1 - 3) or z == 3
            if edge:
                k.fill(x, f + 1, z, x, f + 6, z, BARE)
            else:
                k.air(x, f + 1, z, x, f + 6, z)
            k.set(x, f + 7, z, RIM)
    k.fill(X0 + 8, f + 3, 3, X0 + 10, f + 4, 3, 'glass').fill(X1 - 12, f + 3, 3, X1 - 10, f + 4, 3, 'glass')
    for x in (X0 + 4, X1 - 4):
        for z in (4, B):
            k.fill(x, 1, z, x, f - 1, z, 'stripped_birch_log[axis=y]')
    rising(k, X1 - 5, 8, 0, 'west', 24, rail=-1)
    k.air(X0 + 4, f, 7, X0 + 8, f, 8).fill(X0 + 4, f, 7, X0 + 6, f, 8, PLANK)
    for i in range(24):
        x = X1 - 5 - i
        k.air(x, i + 2, 7, x, min(i + 5, f + 6), 8)
    k.shelves(X0 + 12, f + 1, 4, 'south', 8, 3).desk(M + 3, f + 1, B - 1, 'north', 3, 'birch').set(X1 - 5, f + 1, B - 1, 'barrel[facing=up]').set(X1 - 5, f + 2, B - 1, LAMP).bed(X1 - 6, f + 1, 5, 'east', 'black').lamps(f + 5, (X0 + 12, 7), (M + 5, 7), (X1 - 7, 7))
    k.loot(M - 4, f + 1, B, 'north', table='leaflet_high')
    k.note(M, f + 1, B, 'Under the Black', 'A name stood here. The contractor asked us to take it out, for the reader\'s own comfort.', 'We took it out so well that nobody can say who asked.', facing='north')
    lx = X1 - 4
    k.fill(lx, f + 1, 3, lx, TOP + 4, 3, BARE).air(lx, f + 1, 4, lx, f + 7, 4).ladder(lx, 4, f + 1, TOP - 1, 'south', None)
    badge(k, 51, 43, '5')
    plot(k, [(M, 47), (M, 37)])
    k.finish(ground=LAWN)


# 6: go home

def home(c):
    k = seed(Giant(c.build('leaflet_step_6', (58, 46, 46), 'the sixth step of the leaflet: a front door as high as a house, ajar, with somebody running for it with a suitcase, all of it in front of the sign that '
                           'means just that. Behind the door is home as somebody remembers it, one room deep')), 'home')
    M, S, DX, F = 29, 7, 40, 25
    # The sign.

    def sign(u, v):
        if v in (0, 38) or abs(u) == 27 or v in (1, 37) or abs(u) == 26:
            return WHITE
        if 14 <= v <= 24 and -24 <= u <= -14:
            # An arrow for whoever is in doubt.
            if abs(v - 19) <= (-14 - u if u >= -19 else 1.2):
                return WHITE
        return BLUE
    card(k, (M, 1, S), 55, 39, over(words('EXIT', -8, 29, WHITE), sign), line=WHITE, rear=sketch([(-20, 6), (20, 32)], [(-20, 32), (20, 6)], text='WHICH WAY', at=(0, 18)))
    strut(k, 12, S - 2, 24, 5), strut(k, 46, S - 2, 24, 5)
    # Somebody who has read all of it.
    case = lambda u, v: (RED if abs(u - 8.5) < 3.6 and 5 <= v <= 9 else INK if abs(u - 8.5) < 1.6 and v == 10 else None)
    card(k, (13, 1, 33), 26, 23, over(case, person('run')), thick=1, line=None)
    for i, (x, y) in enumerate(((2, 9), (1, 13), (3, 17))):
        k.fill(x, y, 33, x + 4 - i, y, 33, WHITE)
    k.fill(6, 1, 32, 6, 17, 32, 'white_stained_glass_pane')
    # The frame, and the door in it, open far enough.
    x0, x1, top = DX - 9, DX + 9, 33
    for y in range(1, top + 1):
        for x in range(x0, x1 + 1):
            if x < x0 + 3 or x > x1 - 3 or y > top - 3:
                for z in (F - 1, F, F + 1):
                    line = x in (x0, x1, x0 + 2, x1 - 2) and y <= top - 2 or y == top or y == top - 2 and x0 + 2 <= x <= x1 - 2
                    k.set(x, y, z, INK if line and z == F + 1 else WHITE)

    def leaf(u, v):
        if u in (-6, 5) or v in (0, 28):
            return INK
        if 8 <= v <= 9 and -2 <= u <= 1:
            return 'gray_concrete'
        for a, b in ((3, 6), (11, 18), (20, 26)):
            if a <= v <= b and -4 <= u <= 3:
                return INK if v in (a, b) or u in (-4, 3) else 'red_wool'
        return YELLOW if u == 4 and 13 <= v <= 14 else RED
    hinge = x0 + 3
    turn = math.radians(58)
    card(k, (hinge + 6 * math.cos(turn), 1, F + 1 + 6 * math.sin(turn)), 12, 29, leaf, yaw=58, line=None, rear=RED)
    k.fill(x0 + 3, 0, F + 2, x1 - 3, 0, F + 7, 'brown_wool').fill(x0 + 4, 0, F + 3, x1 - 4, 0, F + 6, 'orange_wool')
    lit, wide = pixels('HOME')
    for i in range(-1, 2):
        k.set(DX + 2 + i, 0, F + 4, INK).set(DX + 2, 0, F + 5 - abs(i), INK)
    # Behind it: home, one room deep. The walls have paper on them on the inside only.
    r0, r1, rz = DX - 15, DX + 15, S + 2
    for x in range(r0, r1 + 1):
        for z in range(rz, F - 1):
            for y in range(1, 25):
                if x in (r0, r1):
                    k.set(x, y, z, BARE)
                elif y == 24 or y == 11 and not (x < r0 + 7 and z > rz + 1):
                    k.set(x, y, z, PLANK)
                elif z == rz or x in (r0 + 1, r1 - 1) or z == F - 2 and not (x0 + 3 <= x <= x1 - 3):
                    k.set(x, y, z, ('yellow_terracotta' if (x + z) % 4 else 'white_terracotta') if y > 3 else 'white_terracotta')
                else:
                    k.set(x, y, z, 'air')
            k.set(x, 0, z, PLANK) if r0 < x < r1 else None
        if not x0 <= x <= x1:
            k.fill(x, 1, F - 1, x, 24, F - 1, BARE)
    k.air(x0 + 3, 1, F - 2, x1 - 3, 10, F - 2)
    for x in range(x0 + 3, x1 - 2):
        for y in range(12, 24):
            k.set(x, y, F - 2, 'yellow_stained_glass' if (x - x0) % 5 and y % 5 else WHITE)
    mid = rz + 1
    k.hearth(DX + 6, 1, rz, 'south', 'bricks', w=5, h=5).set(DX + 6, 1, rz + 1, 'campfire[lit=true,facing=south]').set(DX + 6, 0, rz + 1, 'bricks')
    k.chair(DX + 3, 1, mid + 4, 'north').chair(DX + 9, 1, mid + 4, 'north').rug(DX + 2, mid + 5, DX + 10, F - 4, 1, 'red', 'orange')
    k.table(DX - 4, 1, mid + 4, 4, 2, 'birch', ('cake', 'candle[candles=3,lit=true]', 'flower_pot')).chair(DX - 3, 1, mid + 3, 'north', 'birch_stairs').chair(DX - 2, 1, mid + 6, 'south', 'birch_stairs')
    k.shelves(DX - 6, 1, mid, 'south', 6, 4).set(r1 - 3, 1, mid + 1, 'barrel[facing=up]').set(r1 - 3, 2, mid + 1, LAMP).set(DX + 1, 1, mid, 'jukebox')
    rising(k, r0 + 2, F - 4, 0, 'north', 11, rail=1)
    k.fill(r0 + 7, 12, rz + 3, r0 + 7, 12, F - 3, FENCE)
    k.bed(DX - 2, 12, mid + 1, 'north', 'red').set(DX, 12, mid, 'barrel[facing=up]').set(DX, 13, mid, LAMP).shelves(DX + 3, 12, mid, 'south', 5, 3).table(DX + 6, 12, mid + 6, 3, 2, 'birch', ('candle[candles=2,lit=true]', 'flower_pot')).chair(DX + 7, 12, mid + 8, 'south', 'birch_stairs')
    k.rug(DX - 4, mid + 4, DX + 2, mid + 7, 12, 'red', 'orange').loot(r1 - 3, 12, mid + 1, 'west', table='leaflet_high')
    k.note(DX + 11, 12, mid + 7, 'Home', 'This is what it said to draw: a room, with a fire and somebody expected back.', 'We all drew the same one. None of us had been there, but all of us knew where the bed was.', facing='west')
    # The roof, as everybody draws it, with smoke.

    def roof(u, v):
        if v <= 15.5 - abs(u) * 0.86:
            return INK if (v + 1) % 4 == 0 or (u + (v // 4) * 3) % 6 == 0 and v % 4 != 3 else RED
        if 8 <= u <= 11 and v <= 17:
            return 'orange_terracotta' if v < 16 else WHITE
        return None
    card(k, (DX, 25, F - 3), 37, 18, roof), cloud(k, DX + 11, 43 - 3, F - 5, 0.3, 25)
    k.lamps(9, (DX - 2, mid + 4), (DX + 9, mid + 6)).lamps(20, (DX - 2, mid + 4), (DX + 8, mid + 4))
    badge(k, 6, 42, '6')
    k.zone('tunnel', DX + 1, 1, F, DX + 1, 1, F)
    k.note(DX + 7, 1, F + 5, 'Step 6', 'Go home.\n\nWalk through the door. It is the shape of a door.', 'You can come back. The leaflet will still be here.\n\nIt has nowhere else to be.', facing='south')
    plot(k, [(DX + 2, 45), (DX + 2, F + 8)])
    k.finish(ground=LAWN)


# the leaflet itself, folded in three

def sheet(c):
    W, PANEL, H = 45, 14, 47
    k = seed(Giant(c.build('leaflet_the_leaflet', (W, 54, 21), 'the orientation leaflet the copy was made from, standing up the way it stands on a counter, as high as a church: folded in three, all of it in print, with '
                           'the ones who are pleased to see you on the front and whoever printed it blacked out at the foot. Behind it there is a ladder')), 'sheet')
    cx, cz = 22, 10
    six = [words(str(i + 1), -17 + 7 * i + (1 if i > 2 else 0), 2, WHITE) for i in range(6)]
    folk = [person('wave', at=(-14, 12), size=0.95), person('cheer', at=(0, 12), size=0.95), person('wave', at=(14, 12), size=0.95, mirrored=True)]
    hello = words('HELLO', 0, 36, WHITE, 2)

    def whole(u, v):
        """The three pages side by side, 42 across."""
        if v >= 35:
            return hello(u, v) or BLUE
        if v <= 9:
            for i in range(6):
                if math.hypot(u + 17 - 7 * i - (1 if i > 2 else 0), v - 4) <= 3.4:
                    return six[i](u, v) or RED
            return ('black_concrete' if 8 <= u <= 19 and v == 9 else WHITE)
        for one in folk:
            got = one(u, v)
            if got:
                return got
        if v <= 12 + 0.8 * math.sin(u * 0.3):
            return LIME
        if math.hypot(u + 7, v - 30) < 2.6 or math.hypot(u + 7, v - 30) < 4.4 and int((math.atan2(v - 30, u + 7) / TAU + 1) * 16) % 2:
            return YELLOW
        if min(math.hypot(u - 6, (v - 31) * 1.3), math.hypot(u - 9, (v - 31.6) * 1.2)) < 2.6:
            return WHITE
        return SKY
    pencil = sketch([(-18, 6), (-6, 6)], [(-18, 10), (-8, 10)], [(-18, 14), (-7, 14)], [(6, 40), (18, 40), (18, 30), (6, 30), (6, 40)], text='7', at=(12, 32))
    for i in range(3 * PANEL):
        page_, along = divmod(i, PANEL)
        x, z = cx - 21 + i, cz + 3 - (along // 2 if page_ % 2 == 0 else (PANEL - 1 - along) // 2)
        for v in range(H):
            edge_ = v in (0, H - 1) or i in (0, 3 * PANEL - 1)
            k.set(x, v + 1, z, WHITE if edge_ or along == 0 and page_ else whole(i - 21, v)).set(x, v + 1, z - 1, pencil(i - 21, v) if not edge_ else BARE)
            k.soft(x, v + 1, z - 2, BARE)
    # Behind it: a ladder in the middle fold, a landing under the edge and what one can see from there.
    k.fill(cx - 1, 1, cz - 5, cx + 1, H - 3, cz - 4, BARE).ladder(cx, cz - 6, 1, H - 3, 'north', None)
    top = H - 2
    k.fill(cx - 9, top, 1, cx + 9, top, cz - 3, RIM)
    for x in range(cx - 9, cx + 10):
        for z in range(1, cz - 2):
            k.air(x, top + 1, z, x, top + 4, z)
            if x in (cx - 9, cx + 9) or z == 1:
                k.set(x, top + 1, z, FENCE)
    k.air(cx, top, cz - 6, cx, top + 3, cz - 6).ladder(cx, cz - 6, H - 3, top, 'north', None)
    k.fill(cx - 1, top - 1, cz - 5, cx + 1, top, cz - 4, BARE)
    for x in (cx - 8, cx + 8):
        k.fill(x, 1, 2, x, top - 1, 2, 'stripped_birch_log[axis=y]')
    k.loot(cx + 6, top + 1, 3, 'west', table='leaflet_high').set(cx - 6, top + 1, 3, LAMP).set(cx + 7, top + 1, 5, LAMP)
    k.note(cx - 4, top + 1, 3, 'Over the Edge', 'From up here it is all on one page. You can see how it is meant to be read.', 'Whoever drew it drew the way out first and then everything on the way to it.', facing='south')
    # In front of it, where everybody comes past.
    k.fill(cx - 2, 1, 17, cx + 2, 1, 18, RIM).loot(cx + 1, 2, 17, 'south')
    k.note(cx - 1, 2, 17, 'The Back Page', 'ORIENTATION LEAFLET, DRAFT 7\n\nPlease read all of this leaflet.\n\nContractor not named.', 'A tunnel was opened beside the printer. The leaflet was the nearest thing to hand.\n\nSo the world was made of it, and filled in with the usual ores.',
           'Nobody read it the first time. That is why there is a second page.\n\nThe second page is blank.', facing='south')
    k.zone('subject', cx, 1, 19, cx, 1, 19)
    plot(k)
    k.finish(ground=LAWN)


# the post

def post(c):
    k = seed(Giant(c.build('leaflet_post', (40, 28, 36), 'MFLUX field post 1.5, which is the box the leaflets came in. It holds five thousand, less a few, in bundles with a paper band, and two of the bundles have been slept on')), 'post')
    CARTON, TAPE = 'packed_mud', 'smooth_sandstone'
    X0, X1, Z0, Z1, T = 8, 31, 6, 25, 15
    label, up = words('5000', 0, 9, 'brown_concrete'), lambda u, v: abs(abs(u) - 8) <= 0.5 and 3 <= v <= 11 or 9 <= v <= 11 and abs(abs(u) - 8) <= 11.5 - v
    way = lambda u, v: abs(u + 1) <= 2 and v <= 5

    def side(u, v):
        return label(u, v) if label(u, v) else 'brown_concrete' if v in (1, T - 1) and u % 2 == 0 else CARTON
    card(k, (20, 0, Z1), X1 - X0, T + 1, lambda u, v: None if way(u, v) else 'brown_concrete' if way(u - 1, v) or way(u + 1, v) or way(u, v - 1) else label(u, v) or CARTON, line=None, thick=1)
    card(k, (20, 0, Z0), X1 - X0, T + 1, lambda u, v: 'brown_concrete' if up(u, v) or abs(u) > 6 and abs(u) < 11 and v == 2 else CARTON, yaw=180, line=None, thick=1)
    for x, yaw in ((X0, 90), (X1, -90)):
        card(k, (x, 0, (Z0 + Z1) / 2), Z1 - Z0, T + 1, side, yaw=yaw, line=None, thick=1)
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            k.set(x, 0, z, CARTON)
            if X0 < x < X1 and Z0 < z < Z1:
                k.air(x, 1, z, x, T, z)
    for x, z in ((X0, Z0), (X0, Z1), (X1, Z0), (X1, Z1)):
        k.fill(x, 0, z, x, T, z, CARTON)
    # Four flaps, as they fell when it was opened.
    for i in range(7):
        k.fill(X0 - 1 - i, T + 1 - (i * i) // 7, Z0 + 1, X0 - 1 - i, T + 1 - (i * i) // 7, Z1 - 1, CARTON if i % 6 else TAPE)
        k.fill(X1 + 1 + i, T + 1 + i // 2, Z0 + 1, X1 + 1 + i, T + 1 + i // 2, Z1 - 1, CARTON if i % 6 else TAPE)
    for i in range(6):
        k.fill(X0 + 1, T + 1 - i // 2, Z1 + 1 + i, X1 - 1, T + 1 - i // 2, Z1 + 1 + i, CARTON if i < 5 else TAPE)
        k.fill(X0 + 1, T + 1 + i, Z0 - 1 - i // 3, X1 - 1, T + 1 + i, Z0 - 1 - i // 3, CARTON if i < 5 else TAPE)
    for z in (Z0 - 1, Z1 + 1):
        k.fill(X0 + 1, T, z - (1 if z < Z0 else -1) * -1, X1 - 1, T, z - (1 if z < Z0 else -1) * -1, CARTON)

    def bundle(x, y, z, w, d, h, band=BLUE):
        """Leaflets in a paper band."""
        for i in range(w):
            for j in range(d):
                for q in range(h):
                    k.set(x + i, y + q, z + j, band if w > d and i == w // 2 or w <= d and j == d // 2 else WHITE if q % 2 == 0 else RIM)
    # Two bundles to sleep on, more to lean against, and a stair of them up to the edge.
    bundle(X0 + 2, 1, Z0 + 2, 7, 5, 1), bundle(X0 + 2, 1, Z0 + 9, 7, 5, 2, RED)
    k.fill(X0 + 6, 1, Z0 + 3, X0 + 8, 1, Z0 + 5, WHITE)
    for i in range(7):
        z, h = Z1 - 3 - 2 * i, 2 * i + 1
        for q, high in ((1, h), (0, h + 1)):
            for y in range(1, high):
                k.fill(X1 - 6, y, z + q, X1 - 2, y, z + q, WHITE if y % 2 else RIM).set(X1 - 4, y, z + q, (BLUE, RED, YELLOW)[i % 3])
            k.fill(X1 - 6, high, z + q, X1 - 2, high, z + q, STEP + '[facing=north]')
            k.fill(X1 - 1, 1, z + q, X1 - 1, high, z + q, WHITE)
    bundle(X1 - 6, 1, Z0 + 1, 6, 3, 14, RED)
    bundle(X0 + 11, 1, Z0 + 1, 5, 4, 5), bundle(X0 + 12, 6, Z0 + 2, 5, 3, 3, RED)
    for x, z in ((X0 + 10, Z0 + 14), (X0 + 14, Z0 + 11), (X0 + 4, Z1 - 3), (X0 + 12, Z1 - 3)):
        k.soft(x, 1, z, 'white_carpet')
    # The tent, which nobody returned, with a bundle before it to step up on.
    bundle(X0 + 5, 1, Z0 + 14, 3, 2, 1, YELLOW)
    for i in range(4):
        k.fill(X0 + 3 + i, 3 + i, Z0 + 9, X0 + 3 + i, 3 + i, Z0 + 13, 'orange_wool').fill(X0 + 9 - i, 3 + i, Z0 + 9, X0 + 9 - i, 3 + i, Z0 + 13, 'orange_wool')
    k.air(X0 + 4, 3, Z0 + 9, X0 + 8, 3, Z0 + 13)
    k.bed(X0 + 5, 3, Z0 + 11, 'north', 'white').set(X0 + 7, 3, Z0 + 10, LAMP)
    k.zone('bed', X0 + 10, 1, Z0 + 7, X0 + 12, 1, Z0 + 8), k.zone('store', X0 + 14, 1, Z0 + 6, X0 + 15, 2, Z0 + 7), k.zone('bench', X0 + 11, 1, Z0 + 11, X0 + 11, 1, Z0 + 11)
    k.set(X0 + 2, 1, Z1 - 2, 'barrel[facing=up]').set(X0 + 2, 2, Z1 - 2, LAMP).set(X0 + 8, 2, Z0 + 3, LAMP)
    k.note(X0 + 8, 1, Z1 - 3, 'Field Post', 'MFLUX FIELD POST, ISSUE 3\n\nSleep. Store. Make things.\n\nPlease return the tent.', 'Nobody has returned the tent.', facing='south')
    plot(k, [(19, 35), (19, Z1 + 1)])
    k.finish(ground=LAWN)


# what else lies on the page

def seventh(c):
    k = seed(Giant(c.build('leaflet_step_7', (54, 52, 44), 'a step that is not in the leaflet: a plan in pencil that stops at the doorstep, and the pencil still standing on the last line of it with nobody at the other '
                           'end. There are steps cut into it')), 'seventh')
    PENCIL, GREY = 'light_gray_concrete', 'gray_concrete'
    # The pencil. It leans one up for one along, so that its upper edge is a stair.
    tx, tz, n = 5, 22, 38

    def pencil(x, y, z):
        # Along its middle and across it.
        a = (x - tx + y - 1) / math.sqrt(2)
        b, w = (y - 1 - x + tx) / math.sqrt(2), z - tz
        r = max(abs(w) * 1.0, abs(w) * 0.5 + abs(b) * 0.87)
        if a < -0.5 or a > n * math.sqrt(2):
            return None
        wide = min(4.6, 0.5 + a * 0.36)
        if r > wide:
            return None
        if a < 4.5:
            return GREY
        if a < 11.4 + 1.2 * math.cos(math.atan2(b, w) * 3):
            return 'birch_planks'
        if a > 48:
            return 'pink_concrete'
        if a > 43:
            return 'iron_block' if int(a) % 2 else 'light_gray_concrete'
        return 'yellow_wool' if abs(w) > 3.4 else YELLOW
    for x in range(0, 54):
        for y in range(1, 52):
            for z in range(tz - 6, tz + 7):
                what = pencil(x, y, z)
                if what:
                    k.set(x, y, z, what)
    # Steps in its upper edge. A ruler leans on it for whoever wants to go up.
    ridge = {}
    for x in range(tx + 7, tx + 36):
        ridge[x] = max(y for y in range(1, 52) if not k.empty(x, y, tz))
        for z in (tz - 1, tz, tz + 1):
            k.air(x, ridge[x], z, x, ridge[x] + 4, z).set(x, ridge[x], z, 'bamboo_stairs[facing=east]')
    end = max(ridge)
    k.fill(end + 1, ridge[end], tz - 1, end + 1, ridge[end], tz + 1, 'pink_concrete')
    k.loot(end + 1, ridge[end] + 1, tz, 'west', table='leaflet_high').set(end + 1, ridge[end] + 1, tz - 1, LAMP)
    rx, high = tx + 8, ridge[tx + 8]
    for y in range(1, high + 2):
        k.fill(rx - 1, y, tz + 3, rx + 1, y, tz + 3, PLANK).set(rx - 1, y, tz + 3, INK if y % 2 else PLANK)
        k.air(rx - 1, y, tz + 4, rx + 1, y, tz + 4)
    k.ladder(rx, tz + 4, 1, high + 1, 'south', None).air(rx - 1, high + 2, tz + 1, rx + 1, high + 5, tz + 4).fill(rx, high, tz + 2, rx, high, tz + 2, YELLOW).air(rx, high + 1, tz + 2, rx, high + 4, tz + 2)
    # The plan: what is drawn, and what was rubbed out again.
    plot(k)
    lines = [((5, 22), (5, 36)), ((5, 36), (22, 36)), ((22, 36), (22, 30)), ((30, 36), (44, 36)), ((44, 36), (44, 30)), ((22, 33), (30, 33))]
    for (ax, az), (bx, bz) in lines:
        m = max(abs(bx - ax), abs(bz - az))
        for q in range(m + 1):
            if q % 7 != 5:
                k.set(round(ax + (bx - ax) * q / m), 0, round(az + (bz - az) * q / m), PENCIL)
    for x in range(32, 50):
        for z in range(8, 26):
            if math.hypot((x - 41) / 1.2, z - 16) < 6 + math.sin(x) and (x * 3 + z * 5) % 7:
                k.set(x, 0, z, PAPER if (x + z) % 3 else 'white_concrete')
    # The rubber it was done with.
    for x in range(36, 47):
        for y in range(1, 6):
            for z in range(12, 19):
                k.set(x, y, z, BLUE if x > 42 else 'pink_concrete' if (x + y) % 9 else 'white_terracotta')
    k.fill(36, 5, 12, 36, 5, 18, 'air').fill(36, 1, 12, 36, 1, 12, 'air')
    for x, z in ((33, 20), (35, 22), (31, 14), (38, 21), (34, 10), (45, 21)):
        k.soft(x, 1, z, 'pink_carpet')
    # Its number, which never got its colour.
    rows = DIGITS['7'].split()

    def blank(u, v):
        d = math.hypot(u, v - 6)
        if d > 6.3:
            return None
        i, j = u + 2, 3 - (v - 6)
        return PENCIL if d > 5 and (u + v) % 4 or 0 <= i < 5 and 0 <= j < 7 and rows[int(j)][int(i)] == '#' else WHITE
    k.fill(48, 1, 38, 48, 10, 38, 'stripped_birch_log[axis=y]')
    card(k, (48, 9, 39), 11, 13, blank, line=None)
    k.note(26, 1, 35, 'Step 7', 'There is no step 7.', 'There was going to be one. It is drawn as far as the doorstep.', 'Then somebody stopped to listen, and left the pencil where it was.', facing='south')
    k.finish(ground=LAWN)


def scissors(c):
    k = seed(Giant(c.build('leaflet_scissors', (44, 12, 74), 'a pair of scissors lying where they were put down, halfway along the dotted line. They had begun to cut the page in three. Somebody has set up house in one '
                           'of the finger holes')), 'scissors')
    px, pz, STEEL = 21.5, 38, 'iron_block'
    for s_ in (-1, 1):
        tip, ring = (px - s_ * 7.5, 72), (px + s_ * 10.5, 14)
        # The blade: a long wedge, straight inside and a little round outside.
        for z in range(24, 74):
            t = (z - pz) / (72 - pz)
            mid = px - s_ * 7.5 * t if z >= pz else px + s_ * 10.5 * (pz - z) / (pz - 14)
            wide = 3.4 * max(0.0, 1 - t) ** 0.7 + 0.4 if z >= pz else 2.6
            for x in range(math.floor(mid - wide), math.ceil(mid + wide) + 1):
                if abs(x - mid) <= wide:
                    low = 1 if s_ < 0 else 2
                    edge_ = (x - mid) * s_ > wide - 1.3
                    k.fill(x, 1, z, x, low + 1, z, 'light_gray_concrete' if edge_ and z >= pz else STEEL)
        # The handle: a red ring to put a finger through.
        cx, cz = ring
        for x in range(math.floor(cx - 11), math.ceil(cx + 11) + 1):
            for z in range(1, 28):
                d = math.hypot((x - cx) * 1.05, (z - cz) * 0.86)
                if 6.2 <= d <= 10.2:
                    k.fill(x, 1, z, x, 5 if 7 < d < 9.4 else 4, z, RED if d < 9.6 else 'red_wool')
    k.disc(px, 4, pz, 3.6, 'gray_concrete').disc(px, 5, pz, 2.4, STEEL).fill(20, 5, pz, 23, 5, pz, 'gray_concrete')
    # A step up on to the steel, and a way under the ring into the hole.
    k.fill(32, 1, 40, 33, 1, 42, RIM).fill(20, 1, 1, 22, 1, 2, RIM)
    hx, hz = 32, 14
    k.air(38, 1, 13, 43, 3, 15).fill(38, 4, 13, 43, 5, 15, RED)
    k.bed(hx - 3, 1, hz - 2, 'north', 'red').set(hx - 1, 1, hz - 4, 'barrel[facing=up]').set(hx - 1, 2, hz - 4, LAMP).set(hx + 2, 1, hz - 3, 'crafting_table').set(hx - 3, 1, hz + 3, 'campfire[lit=true,facing=north]').set(hx, 1, hz + 5, 'white_wool')
    k.loot(hx + 3, 1, hz + 3, 'west', table='leaflet_high')
    k.note(hx + 1, 1, hz + 1, 'Cut Here', 'It says to cut here, so somebody began to.', 'They got as far as the first fold and then they saw that there were people on it.', facing='north')
    for x in range(44):
        for z in range(74):
            e = max(abs(x - 21.5) / 22, abs(z - 37) / 37)
            if e < 1:
                k.soft(x, 0, z, INK if x in (21, 22) and z > 40 and z % 6 < 3 else LAWN)
    # Behind the crossing the page is cut through.
    for z in range(0, 39):
        for x in (21, 22):
            k.b.grid.pop((x, 0, z), None)
    k.finish(ground=None)


def boat(c):
    k = seed(Giant(c.build('leaflet_paper_boat', (48, 32, 30), 'one of the leaflets, read to the end by somebody and then folded into a boat. It lies on the beach with its bow to the water and there is a cabin under the '
                           'middle fold')), 'boat')
    M, Z = 24, 15
    lines = {}

    def print_(x, y):
        if y >= 11:
            return BLUE
        if y % 3 == 1 and (x * 7 + (y // 3) * 13) % 9 > 1 and abs(x - M) < 17:
            return 'gray_concrete'
        return WHITE

    def wide(x, y):
        u = abs(x - M) / 22.5
        return -1 if u >= 1 else 9.5 * (1 - u ** 1.7) * (0.42 + 0.58 * min(1, y / 11))

    def rim(x):
        return 10.5 + 6.5 * (abs(x - M) / 22.5) ** 2.2
    for x in range(1, 48):
        for y in range(1, 19):
            if y > rim(x) or y < 1 + 5.5 * (abs(x - M) / 22.5) ** 3:
                continue
            for z in range(3, 28):
                w = abs(z - Z)
                if w <= wide(x, y):
                    inner = w <= wide(x, y) - 1.5 and y > 2 and abs(x - M) < 19
                    k.set(x, y, z, 'air' if inner else BARE if y <= 2 and w <= wide(x, y) - 1.5 else print_(x, y))
    # The fold in the middle stands up like a tent.
    for y in range(3, 31):
        half, thick_ = 11.5 * (1 - (y - 3) / 28), 6.4 * (1 - (y - 3) / 29)
        for x in range(M - 12, M + 13):
            for z in range(Z - 7, Z + 8):
                a, w = abs(x - M), abs(z - Z)
                if a <= half and w <= thick_ * (1 - 0.25 * a / max(1, half)):
                    skin = w > thick_ * (1 - 0.25 * a / max(1, half)) - 1.2 or a > half - 1.0
                    k.set(x, y, z, ('red_concrete' if 20 <= y <= 21 else 'gray_concrete' if y % 3 == 0 and 6 < y < 19 and (x * 5 + y) % 7 > 1 and a < half - 2 else WHITE) if skin else 'air')
    for s_ in (-1, 1):
        k.air(M + s_ * 9, 3, Z - 1, M + s_ * 13, 6, Z + 1)
    k.bed(M - 5, 3, Z - 2, 'west', 'blue').set(M + 3, 3, Z - 3, 'barrel[facing=up]').set(M + 3, 4, Z - 3, LAMP).set(M + 5, 3, Z + 3, 'cartography_table').loot(M - 1, 3, Z + 4, 'north', table='leaflet_high').bench(M - 16, 3, Z - 2, 'east', 1, 'birch_stairs')
    k.note(M + 1, 3, Z + 3, 'A Boat', 'Somebody read all of it. We know, because the folds go through every line.', 'Then they made a boat of it. It is the best use anybody has found.', facing='north')
    # Up over the side: an oar of a pencil leans on it.
    for i in range(12):
        k.fill(M + 12, 1, 29 - i, M + 14, i, 29 - i, WHITE) if i else None
        k.fill(M + 12, i + 1, 29 - i, M + 14, i + 1, 29 - i, STEP + '[facing=north]').air(M + 12, i + 2, 29 - i, M + 14, i + 5, 29 - i) if i < 11 else None
    for x in range(48):
        for z in range(30):
            if math.hypot((x - 23.5) / 24.5, (z - 14.5) / 15.5) < 1.0 - 0.05 * math.sin(x * 0.9 + z * 0.7):
                k.soft(x, 0, z, PAPER)
    k.finish(ground=PAPER)
