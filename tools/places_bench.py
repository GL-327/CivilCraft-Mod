"""What the places of Inside the Bone, Idle, Test Card, Final Order and Lamplit share: round bars, ways of half steps along a line, burrows, things wound round
other things and the furniture a crew leaves behind."""

import math

import craft
from craft import BACK, DIRS, LEFT, RIGHT  # noqa: F401
from places_giant import (SIX, TAU, Giant, brick, cells, dish, festoon, grain, helix, hung, inside, lerp, letters, outof, pipe, pixels, ribbon, rod, rounded, seed, sheet, smooth, spill, spun,  # noqa: F401
                          turned, twine, winding)

craft.FULL.update({'smooth_quartz': 'smooth_quartz', 'cut_copper': 'cut_copper', 'waxed_cut_copper': 'waxed_cut_copper', 'waxed_exposed_cut_copper': 'waxed_exposed_cut_copper',
                   'waxed_weathered_cut_copper': 'waxed_weathered_cut_copper', 'smooth_stone': 'smooth_stone', 'cut_sandstone': 'cut_sandstone'})
HANG, LAMP, CHAIN = 'lantern[hanging=true]', 'lantern', 'iron_chain[axis=y]'


def slabs(kind, half):
    return '%s_slab[type=%s]' % (kind, half)


def bar(k, a, b, r, block, r2=None, soft=False):
    """A straight round bar. block may be a rule of the place."""
    big = max(r, r2 or 0)
    lo = [math.floor(min(a[i], b[i]) - big) for i in range(3)]
    hi = [math.ceil(max(a[i], b[i]) + big) for i in range(3)]
    for p in sorted(cells((lo[0], max(0, lo[1]), lo[2], hi[0], hi[1], hi[2]), lambda x, y, z: rod((x, y, z), a, b, r, r2) <= 0)):
        what = block(*p) if callable(block) else block
        if what:
            (k.soft if soft else k.set)(*p, what)
    return k


def wire(k, points, r, block, soft=False):
    """A bent round bar through marks."""
    for a, b in zip(points, points[1:]):
        bar(k, a, b, r, block, soft=soft)
    return k


def torus(p, big, r, axis=1):
    """A ring round the middle. axis is the one it turns about."""
    flat = math.hypot(*(p[i] for i in range(3) if i != axis))
    return math.hypot(flat - big, p[axis]) - r


def words(text, u, v, size=1):
    """Whether a dot of a line of letters lies at u, v. The line stands on 0 and its middle is at 0."""
    lit, wide = pixels(text)
    return (math.floor(u / size + wide / 2), 4 - math.floor(v / size)) in lit


def around(points):
    """A closed outline of (x, z) marks as a road: gives for a place how far round it lies, 0 to 1, and how far outside of it."""
    marks = list(points) + [points[0]]
    legs, gone = [], 0.0
    for a, b in zip(marks, marks[1:]):
        n = math.dist(a, b)
        legs.append((a, b, n, gone))
        gone += n

    def at(x, z):
        best = None
        for a, b, n, start in legs:
            t = max(0.0, min(n, ((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / (n or 1e-9)))
            d = math.hypot(x - a[0] - (b[0] - a[0]) * t / (n or 1e-9), z - a[1] - (b[1] - a[1]) * t / (n or 1e-9))
            if best is None or d < best[0]:
                best = d, (start + t) / gone
        return best[1], -best[0] if inside(points, x + 1e-4, z + 1e-4) else best[0]
    at.long = gone
    return at


def soft_box(cx, cz, a, b, r, n=6):
    """The outline of a flat box with round corners, half sizes a and b."""
    out = []
    for sx, sz, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            t = math.radians(start + 90 * i / n)
            out.append((cx + sx * (a - r) + r * math.cos(t), cz + sz * (b - r) + r * math.sin(t)))
    return out


def lay(k, tops, slab, head=4, under=None, deep=1):
    """Half steps at given heights: tops is {(x, z): [height, ...]}, a height being where the feet go, so 1.0 is the top of the ground course. Clears the headroom of all of them first."""
    todo = []
    for (x, z), highs in tops.items():
        for s in highs:
            n = round(s * 2)
            if n >= 1:
                todo.append((x, math.ceil(n / 2) - 1, z, n % 2))
    for x, y, z, half in todo:
        for j in range(1, head + 1):
            if k.b.grid.get((x, y + j, z)) is not None:
                k.set(x, y + j, z, 'air')
    for x, y, z, half in sorted(todo, key=lambda q: q[1]):
        k.set(x, y, z, slabs(slab, 'bottom' if half else 'top') if isinstance(slab, str) else slab(x, y, z, half))
        if under:
            for d in range(1, deep + 1):
                k.soft(x, y - d, z, under)
    return k


def climb(k, points, wide, slab, under=None, head=4, deep=1, rail=None):
    """A way of half steps along a line of marks (x, height of the feet, z), wide blocks across. No leg may rise faster than one in one."""
    found = {}
    for a, b in zip(points, points[1:]):
        n = math.hypot(b[0] - a[0], b[2] - a[2]) or 1e-9
        for x in range(math.floor(min(a[0], b[0]) - wide / 2 - 1), math.ceil(max(a[0], b[0]) + wide / 2 + 1) + 1):
            for z in range(math.floor(min(a[2], b[2]) - wide / 2 - 1), math.ceil(max(a[2], b[2]) + wide / 2 + 1) + 1):
                t = max(0.0, min(1.0, ((x - a[0]) * (b[0] - a[0]) + (z - a[2]) * (b[2] - a[2])) / n / n))
                d = math.hypot(x - a[0] - (b[0] - a[0]) * t, z - a[2] - (b[2] - a[2]) * t)
                if d <= wide / 2 + 0.05:
                    found.setdefault((x, z), []).append((a[1] + (b[1] - a[1]) * t, d))
    tops, rims = {}, []
    for at, all_ in found.items():
        all_.sort()
        groups = [[all_[0]]]
        for each in all_[1:]:
            if each[0] - groups[-1][-1][0] < 2.4:
                groups[-1].append(each)
            else:
                groups.append([each])
        picks = [min(g, key=lambda e: e[1]) for g in groups]
        tops[at] = [p[0] for p in picks]
        rims += [(at, p[0]) for p in picks if p[1] > wide / 2 - 0.9]
    lay(k, tops, slab, head, under, deep)
    if rail:
        for (x, z), s in rims:
            y = math.ceil(round(s * 2) / 2)
            if (x + z) % 2 == 0 or not rail.endswith('!'):
                k.soft(x, y, z, rail.rstrip('!'))
    return tops


def burrow(k, points, r, slab, high=4, skin=None, keep=None):
    """A round way through something solid. points are (x, height of the feet, z). skin lines it where it is not open already."""
    rooms = {}
    for a, b in zip(points, points[1:]):
        n = math.dist(a, b)
        for i in range(int(n * 2) + 1):
            p = [a[q] + (b[q] - a[q]) * i / (n * 2 or 1) for q in range(3)]
            for x in range(math.floor(p[0] - r - 1), math.ceil(p[0] + r + 1) + 1):
                for z in range(math.floor(p[2] - r - 1), math.ceil(p[2] + r + 1) + 1):
                    d = math.hypot(x - p[0], z - p[2])
                    if d > r + 1.05:
                        continue
                    y0 = math.ceil(round(p[1] * 2) / 2)
                    up = high * math.sqrt(max(0.0, 1 - (d / (r + 0.6)) ** 2)) if d <= r + 0.05 else -1
                    for y in range(y0 - 1, y0 + high + 2):
                        what = 1 if y0 <= y < y0 + max(up, 2.6 if d <= r - 0.4 else 0) else 0
                        rooms[(x, y, z)] = max(rooms.get((x, y, z), 0), what)
    for (x, y, z), open_ in rooms.items():
        if keep and not keep(x, y, z):
            continue
        if open_:
            k.set(x, y, z, 'air')
        elif skin and not k.empty(x, y, z):
            k.set(x, y, z, skin(x, y, z) if callable(skin) else skin)
    climb(k, points, 2 * r - 0.6, slab, head=0) if slab else None
    return rooms


def stool(k, x, y, z, wood='spruce'):
    return k.set(x, y, z, slabs(wood, 'bottom'))


def bunk(k, x, y, z, way, low='white', high='white', wood='spruce'):
    """Two beds over each other with posts at the foot and at the head. The foot is at x, z."""
    dx, dz = DIRS[way]
    k.bed(x, y, z, way, low)
    for i in (-1, 2):
        k.fill(x + dx * i, y, z + dz * i, x + dx * i, y + 2, z + dz * i, wood + '_fence')
    k.set(x, y + 2, z, slabs(wood, 'bottom')).set(x + dx, y + 2, z + dz, slabs(wood, 'bottom'))
    k.set(x, y + 3, z, high + '_carpet').set(x + dx, y + 3, z + dz, 'white_carpet')
    return k


def ground(k, block, reach, edge=5):
    """The world's own stuff round a place, with a rim that is no line."""
    return k.ground(block, reach, edge)


class Big(Giant):
    """The giant's workbench, and it knows that nothing can be fixed to water and that a hole in a tree is a hole."""
    leafy = False

    def block(self, x, y, z):
        name = self.name(x, y, z)
        return self.leafy and name.endswith('_leaves') or name not in ('water', 'lava') and super().block(x, y, z)

    def pockets(self, most=8):
        self.leafy = True
        super().pockets(most)
        self.leafy = False
        return self


def bent(k, x, z0, z1, foot0, foot1, top0, top1, log='stripped_spruce_wood', brace='spruce_planks', every=14, r=0.95):
    """A trestle that stands across x: two legs from (foot0) and (foot1) on the ground up to (top0, z0) and (top1, z1), with ties and crosses between them."""
    def at(side, y):
        f, t, h = (foot0, z0, top0) if side == 0 else (foot1, z1, top1)
        return f + (t - f) * min(1.0, y / h)
    for side in (0, 1):
        bar(k, (x, 0, foot0 if side == 0 else foot1), (x, top0 if side == 0 else top1, z0 if side == 0 else z1), r, log, soft=True)
    low = min(top0, top1)
    marks = [y for y in range(every, int(low) - 3, every)]
    for y in marks + [int(low)]:
        a, b = round(at(0, y)), round(at(1, y))
        for z in range(min(a, b), max(a, b) + 1):
            k.soft(x, y, z, 'stripped_spruce_log[axis=z]')
    levels = [1] + marks + [int(low)]
    for y0, y1 in zip(levels, levels[1:]):
        for s in (0, 1):
            a, b = (x, y0, at(s, y0)), (x, y1, at(1 - s, y1))
            n = int(max(abs(a[1] - b[1]), abs(a[2] - b[2])) * 2)
            for i in range(n + 1):
                k.soft(x, a[1] + (b[1] - a[1]) * i / n, a[2] + (b[2] - a[2]) * i / n, brace)
    return at


def tie(k, a, b, block):
    """A straight thin timber from a to b that leaves alone what is there already."""
    n = max(1, int(max(abs(b[i] - a[i]) for i in range(3)) * 2))
    for i in range(n + 1):
        k.soft(*(a[q] + (b[q] - a[q]) * i / n for q in range(3)), block)
    return k


_OTHER = {'east': 'west', 'west': 'east', 'north': 'north', 'south': 'south'}


def flip(k):
    """Turns a place into its mirror image, left for right, with everything in it. Before any letters are put on it."""
    import re
    b, sx = k.b, k.size[0]

    def spin(block):
        name, _, says = block.partition('[')
        if not says:
            return block
        says = re.sub(r'facing=(east|west)', lambda m: 'facing=' + _OTHER[m.group(1)], says)
        says = re.sub(r'hinge=(left|right)', lambda m: 'hinge=' + ('right' if m.group(1) == 'left' else 'left'), says)
        if 'east=' in says or 'west=' in says:
            says = says.replace('east=', 'EAST=').replace('west=', 'east=').replace('EAST=', 'west=')
        return name + '[' + says
    roles = {}
    for role, block in list(b.palette.items()):
        new = spin(block)
        roles[role] = role if new == block else k.r(new.replace('minecraft:', '').replace('civilcraft:', 'cc:'))
    b.grid = {(sx - 1 - x, y, z): roles[role] for (x, y, z), role in b.grid.items()}
    for each in b.loots + b.notes + b.stands:
        x, y, z = each['pos']
        each['pos'] = [sx - 1 - x, y, z]
        if each.get('facing'):
            each['facing'] = _OTHER[each['facing']]
        if 'yaw' in each:
            each['yaw'] = (360 - each['yaw']) % 360
    for zone in b.zones.values():
        x0, y0, z0, x1, y1, z1 = zone['box']
        zone['box'] = [sx - 1 - x1, y0, z0, sx - 1 - x0, y1, z1]
    return k


def table(marks, t):
    """The value at t of a list of (t, value) marks, in straight lines between them."""
    if t <= marks[0][0]:
        return marks[0][1]
    for (a, u), (b, v) in zip(marks, marks[1:]):
        if t <= b:
            return u + (v - u) * (t - a) / ((b - a) or 1e-9)
    return marks[-1][1]


def cubes(k, spots, block, y=1):
    """Loose dice, each turned its own way: (x, z, half its size)."""
    for x, z, s in spots:
        into = turned((x, y + s * 1.05, z), k.rng.uniform(0, 90), k.rng.uniform(-20, 20), k.rng.uniform(-20, 20))
        k.lump((x - 6, y, z - 6, x + 6, y + 10, z + 6), lambda a, b, c: brick(into(a, b, c), s, s, s, 0.3), block, soft=True)
    return k


def over(k, x, z, y=1, most=80):
    """The first free height over whatever stands at x, z, looking down from y + most."""
    for j in range(min(k.size[1] - 1, y + most), y - 1, -1):
        if k.block(round(x), j, round(z)):
            return j + 1
    return y


def put(k, x, z, block, y=1, most=80):
    """Puts something down on whatever is there."""
    return k.set(x, over(k, x, z, y, most), z, block)


def yard(k, block, deep, edge=4, y=0, stains=()):
    """The world's own stuff round a place. deep(x, z) is how many blocks a spot lies inside of it, and the rim wanders and never follows the edge of the drawing. stains are (block, size, from
    which grain on)."""
    sx, _, sz = k.size
    waves = [(k.rng.uniform(0.12, 0.42), k.rng.uniform(0, 6.3), k.rng.uniform(0, 6.3)) for _ in range(5)]
    for x in range(sx):
        for z in range(sz):
            if k.b.grid.get((x, y, z)) is not None:
                continue
            ex, ez = min(x, sx - 1 - x), min(z, sz - 1 - z)
            box = min(ex, ez) if max(ex, ez) > 14 else 14 - math.hypot(14 - ex, 14 - ez)
            d = min(deep(x, z), box + edge * 0.4) + sum(math.sin(x * f + p) * math.cos(z * f + q) for f, p, q in waves) * edge * 0.24 - edge * 0.5 + (k.rng.random() - 0.5) * 1.7
            if d > 0:
                k.set(x, y, z, next((b for i, (b, size, over_) in enumerate(stains) if grain(x, i * 7, z, size) > over_), block))
    return k


def chock(k, box, block, most=4, keep=None):
    """Fills the low gaps between something and what lies close over it, where nobody could ever get in. keep(x, z) true leaves a column alone."""
    x0, y0, z0, x1, y1, z1 = box
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if keep and keep(x, z):
                continue
            foot = None
            for y in range(y0, y1 + 1):
                if k.empty(x, y, z):
                    foot = y if foot is None and y > y0 else foot
                else:
                    if foot is not None and 0 < y - foot <= most:
                        k.fill(x, foot, z, x, y - 1, z, block)
                    foot = None
    return k


def ink(k, x, y, z, way, dots, block, deep=70, size=1):
    """Draws on whatever faces way, however it is curved: dots are rows of text, the top one first, and every sign that is not a blank or a dot is a block. block is one block or a dict of signs. x, z
    is the middle of the picture somewhere outside and y its foot."""
    dx, dz = DIRS[way]
    rx, rz = DIRS[RIGHT[BACK[way]]]
    high, wide = len(dots), max(len(r) for r in dots)
    for j, row in enumerate(dots):
        for i, sign in enumerate(row):
            if sign in ' .':
                continue
            for a in range(size):
                for b in range(size):
                    u = i * size + a - (wide * size) // 2
                    px, pz, py = x + rx * u, z + rz * u, y + (high - 1 - j) * size + b
                    for d in range(deep):
                        q = (round(px - dx * d), py, round(pz - dz * d))
                        if not k.empty(*q):
                            k.set(*q, block[sign] if isinstance(block, dict) else block)
                            break
    return k


def lines(text):
    """A line of text as rows of dots for ink."""
    lit, wide = pixels(text)
    return [''.join('#' if (i, j) in lit else '.' for i in range(wide)) for j in range(5)]


HEART = ('.##.##.', '#######', '#######', '.#####.', '..###..', '...#...')
FACE = ('.#####.', '#.....#', '#.#.#.#', '#.....#', '#.#.#.#', '#..#..#', '.#####.')
SMILE = ('.#####.', '#.....#', '#.#.#.#', '#.....#', '#.#.#.#', '#.###.#', '.#####.')
FLOWER = ('.#.#.', '#.@.#', '.#.#.', '..|..', '.||..', '..|..')


def coil(k, cx, cz, big, r, y0, turns, pitch, block, slab=None, start=0.0, wide=1.2, head=4):
    """A spring. Its wire is r thick and winds at big round a middle, and with a slab its top is a way up. Returns the angle at which the way begins and the one where it ends, in turns."""
    tops = {}
    for x in range(math.floor(cx - big - r) - 1, math.ceil(cx + big + r) + 2):
        for z in range(math.floor(cz - big - r) - 1, math.ceil(cz + big + r) + 2):
            d = math.hypot(x - cx, z - cz) - big
            if abs(d) > r + 0.6:
                continue
            a = (math.atan2(z - cz, x - cx) / TAU - start) % 1.0
            for n in range(-1, math.ceil(turns) + 1):
                t = n + a
                if not -0.02 <= t <= turns:
                    continue
                mid = y0 + t * pitch
                for y in range(math.floor(mid - r) - 1, math.ceil(mid + r) + 2):
                    if d * d + (y - mid) ** 2 <= r * r:
                        k.set(x, y, z, block(x, y, z) if callable(block) else block)
                if slab and abs(d) <= wide:
                    tops.setdefault((x, z), []).append(mid + r + 0.4)
    if slab:
        lay(k, tops, slab, head=head)
    return start % 1.0, (start + turns) % 1.0
