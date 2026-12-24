"""The places of the Surface (D3), one puddle under a great deal of water. Everything here stands on a sheet of glass with its feet wet and hangs from the other side of it as
well, and what hangs there is never quite what stands here.

The Waving Post is a signalman as high as a church. He has one flag up and one flag out, and the one under him has them the other way about.
The Counting House is a tally: four strokes and one across. Under the glass there is a stroke more.
The Root Orchard is one tree in winter with the same tree in summer under it.
The Far Pane is the ground where the crew stood in rows and waved, and a ring of the hands they waved with.
The Boots were in the puddle when it was read. Nobody is in them up here.
"""

import math

import numpy as np

import sculpt as s
from places_forms import gear, winding
from places_kilnworld import Potter
from places_local import helix

TAU = math.tau
BRICK = {'cc:hung_brick': 9, 'deepslate_bricks': 1, 'cyan_terracotta': 1}
SLATE = {'cc:still_slate': 8, 'polished_tuff': 1, 'cc:hung_brick': 1}
PALE = {'pale_oak_planks': 7, 'stripped_pale_oak_wood': 1}
SKIN = {'smooth_quartz': 6, 'pale_oak_planks': 2}
WHITE = {'smooth_quartz': 6, 'quartz_block': 2, 'calcite': 1}
LAMP, HANG, CHAIN = 'lantern', 'lantern[hanging=true]', 'iron_chain[axis=y]'
LIT = 'cc:window_lit'
SWAP = {'half=top': 'half=bottom', 'half=bottom': 'half=top', 'type=top': 'type=bottom', 'type=bottom': 'type=top', 'facing=up': 'facing=down', 'facing=down': 'facing=up'}


def flip(block):
    """A block as its reflection has it."""
    name, _, props = block.replace('minecraft:', '').replace('civilcraft:', 'cc:').partition('[')
    short, props = name.split(':')[-1], [p for p in props.rstrip(']').split(',') if p]
    if short.endswith('_stairs') and not any(p.startswith('half=') for p in props):
        props.append('half=bottom')
    if short.endswith('_slab') and not any(p.startswith('type=') for p in props):
        props.append('type=bottom')
    if short.endswith('lantern') and short != 'sea_lantern':
        props = [p for p in props if not p.startswith('hanging=')] + ([] if 'hanging=true' in props else ['hanging=true'])
    elif short.endswith(('_stairs', '_slab', '_trapdoor', '_rod')):
        props = [SWAP.get(p, p) for p in props]
    return name + ('[%s]' % ','.join(props) if props else '')


class Under:
    """What a build looks like from the other side of the water: a block set at y lies as far under the glass as y is over it."""

    class Grid:
        def __init__(self, grid, top):
            self.own, self.top = grid, top

        def get(self, p, other=None):
            return self.own.get((p[0], self.top - p[1], p[2]), other)

        def pop(self, p, other=None):
            return self.own.pop((p[0], self.top - p[1], p[2]), other)

    def __init__(self, k, level):
        self.k, self.top, self.b = k, 2 * level, k.b
        self.name, self.size, self.palette, self.use = k.b.name, k.b.size, k.b.palette, k.b.use
        self.grid, self.roles = Under.Grid(k.b.grid, self.top), {}

    def set(self, x, y, z, role):
        if role not in self.roles:
            self.roles[role] = role if role == 'air' else self.k.r(flip(self.palette[role]))
        self.b.set(x, self.top - y, z, self.roles[role])
        return self


class Easel(Potter):
    """A Potter that also takes paint(x, y, z) where a block is asked for."""

    def set(self, x, y, z, block):
        if callable(block):
            block = block(round(x), round(y), round(z))
        return super().set(x, y, z, block) if block else self

    def fill(self, x0, y0, z0, x1, y1, z1, block):
        if not callable(block):
            return super().fill(x0, y0, z0, x1, y1, z1, block)
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.set(x, y, z, block)
        return self


class Pool(Easel):
    """A drawing with the glass at a height of its own: level is the glass, level + 1 the water or a dry floor, and what hangs under level is what one sees through it."""

    def __init__(self, build, level, grain=(3.0, 2.2)):
        super().__init__(build, grain)
        self.level, self.floor = level, level + 1

    def twin(self):
        """The same bench on the other side: what is drawn on it hangs under the glass, upside down."""
        t = Easel(self.b, (self.wide, self.high))
        t.b, t.level, t.floor = Under(self, self.level), self.level, self.floor
        t.size = self.size
        return t

    def pad(self, cx, cz, r, wave=0.8, paint=None):
        """A dry stone on the water with a ragged edge."""
        for x in range(int(cx - r) - 2, int(cx + r) + 3):
            for z in range(int(cz - r) - 2, int(cz + r) + 3):
                a = math.atan2(z - cz, x - cx)
                if math.hypot(x - cx, z - cz) <= r + wave * math.sin(a * 5 + cx) * 0.6 + wave * math.sin(a * 3 + cz) * 0.6 and 0 <= x < self.size[0] and 0 <= z < self.size[2]:
                    self.soft(x, self.floor, z, paint or tiles())
                    self.soft(x, self.level, z, BRICK)
        return self

    def settle(self, clear=3, light=10, base=None):
        """The end of a drawing. The glass and the water go back wherever something hangs under them, the country round what hangs is cleared away and bits that hold on to nothing
        are taken off. base(x, z) is how deep a column is cleared, to the bottom of the drawing when it is not given."""
        grid, top = self.b.grid, self.level
        # crumbs
        seen = {p for p, r in grid.items() if r != 'air' and top - 1 <= p[1] <= top + 2}
        todo = list(seen)
        while todo:
            x, y, z = todo.pop()
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for d in (-1, 0, 1):
                        q = (x + a, y + b, z + d)
                        if q not in seen and grid.get(q, 'air') != 'air':
                            seen.add(q)
                            todo.append(q)
        for p in [p for p, r in grid.items() if r != 'air' and p not in seen]:
            grid[p] = 'air'
        hung = {(x, z) for (x, y, z), r in grid.items() if r != 'air' and y < top - 1}
        near = {(x + a, z + b) for x, z in hung for a in range(-clear, clear + 1) for b in range(-clear, clear + 1) if a * a + b * b <= clear * clear + 1}
        dark = self.r('light[level=%d]' % light)
        for x, z in near:
            y = base(x, z) if base else 0
            if 0 <= x < self.size[0] and 0 <= z < self.size[2] and all(grid.get((x, v, z), 'air') == 'air' for v in range(y + 1)):
                grid[x, y, z] = dark
        glass, water = self.r('glass'), self.r('water')
        for x, z in {(x, z) for (x, y, z), r in grid.items() if r != 'air' and y <= top}:
            if grid.get((x, top, z)) is None:
                grid[x, top, z] = glass
            if grid.get((x, top + 1, z)) is None:
                grid[x, top + 1, z] = water
        low = {}
        for (x, y, z), r in grid.items():
            if r != 'air':
                low[x, z] = min(y, low.get((x, z), 999))
        for p in [p for p, r in grid.items() if r == 'air' and p[1] > low.get((p[0], p[2]), 999)]:
            del grid[p]
        return self.done()


def polar(x, z, turn, r):
    return round(x + r * math.cos(turn * TAU)), round(z + r * math.sin(turn * TAU))


def tiles(one='cc:silver_floor', two='cc:hung_brick', n=1):
    return lambda x, y, z: one if (x // n + z // n) % 2 else two


# the Waving Post

COAT = {'cc:hung_brick': 12, 'cyan_terracotta': 1, 'deepslate_bricks': 1}


def signalman(k, X, Z, up, out_, late=False):
    """A man in a long coat with a flag in each hand, u over the water. up is the side whose arm he holds up, out_ the one he holds out. Late is the one under the glass: he is
    better dressed."""
    f, size = k.floor, k.size
    top = f + 52

    def at(x, u, z):
        return X + x, f + u, Z + z
    P = s.space(0, k.level + 1, 0, size[0] - 1, top, size[2] - 1)
    u, a = P[1] - f, np.arctan2(P[2] - Z, P[0] - X)
    r = np.interp(u, [0, 1, 6, 15, 16, 18, 26, 30, 32, 33], [9.2, 8.4, 7.9, 7.1, 6.8, 7.1, 7.7, 6.4, 4.4, 3.4])
    off = np.sqrt((P[0] - X) ** 2 + (P[2] - Z) ** 2)
    coat = s.both(off - r, -u, u - 33)

    def cloth(x, y, z):
        v, w = y - f, math.atan2(z - Z, x - X)
        front = abs(w - math.pi / 2)
        if v in (15, 16):
            return 'gold_block' if front < 0.3 and v == 15 or front < 0.45 and late else 'black_concrete' if v == 15 else 'polished_blackstone'
        if v == 1 or v == 31:
            return 'gold_block' if late else 'cc:still_slate'
        if front < 0.10 and v < 15:
            return 'polished_blackstone_bricks'
        if v >= 31:
            return 'white_wool'
        if late and 0.9 < front < 1.05 and 17 < v < 31:
            return 'gold_block'
        return COAT
    s.put(k, P, coat, cloth)
    # Buttons in two rows, pockets, and on the other one medals.
    for v in (4, 8, 12, 19, 22, 25, 28):
        for side in (-1, 1):
            w = math.pi / 2 + side * 0.30
            rr = float(np.interp(v, [0, 1, 6, 15, 16, 18, 26, 30], [9.2, 8.4, 7.9, 7.1, 6.8, 7.1, 7.7, 6.4])) + 0.6
            k.set(X + rr * math.cos(w), f + v, Z + rr * math.sin(w), 'gold_block')
    # Boots, toes out.
    for side in (-1, 1):
        b = s.both(s.egg(P, at(side * 4.2, 0.4, 9.2), (3.4, 3.2, 5.0)), 0.5 - u)
        s.put(k, P, b, lambda x, y, z: 'black_concrete' if (x + z) % 5 else 'polished_blackstone', soft=True)
    # The head: a chin, a nose, a moustache as wide as his face, and a cap with a peak.
    head = s.melt(s.egg(P, at(0, 37.4, 0), (5.2, 5.8, 5.2)), s.drum(P, at(0, 32, 0), at(0, 35, 0), 3.6), 1.5)
    s.put(k, P, head, SKIN)
    nose = s.egg(P, at(0, 37.2, 5.9), (1.2, 1.4, 1.6))
    s.put(k, P, nose, {'pink_terracotta': 1, 'white_terracotta': 2})
    for side in (-1, 1):
        tash = s.bent(P, [at(0, 35.6, 5.6), at(side * 2.4, 35.3, 5.2), at(side * 4.6, 36.6, 3.8)], 1.05, 0.6)
        s.put(k, P, tash, 'dark_oak_wood' if not late else 'spruce_wood')
        k.set(*at(side * 5.4, 37, 0), 'pink_terracotta').set(*at(side * 5.4, 38, 0), 'white_terracotta')
        for v in (38, 39):
            for x in (1, 2, 3):
                p = [q for q in range(8, 2, -1) if k.get(X + side * x, f + v, Z + q)]
                if p:
                    k.set(X + side * x, f + v, Z + p[0], (LIT if late else 'light_blue_stained_glass') if x != 3 else 'white_concrete')
                    k.set(X + side * x, f + v, Z + p[0] - 1, 'air')
    cap = s.lathe(P, at(0, 40.4, 0), at(0, 45.6, 0), [(0, 5.4), (0.35, 5.5), (0.45, 6.6), (0.75, 6.4), (1, 4.6)])
    s.put(k, P, cap, lambda x, y, z: ('gold_block' if late else 'red_concrete') if y - f == 41 else COAT)
    peak = s.both(s.drum(P, at(0, 40.0, 1.6), at(0, 41.0, 1.6), 6.6), 2.2 - (P[2] - Z))
    s.put(k, P, peak, 'polished_blackstone', soft=True)
    for x, v in ((0, 43), (-1, 43), (1, 43), (0, 44), (0, 42)):
        k.set(*at(x, v, 6), 'gold_block')
    # The arms: a sleeve, a white cuff, a glove, the staff and the flag.
    arm(k, P, X, Z, f, up, 'up', late)
    arm(k, P, X, Z, f, out_, 'out', late)
    # Hollow, with a floor for every eight.
    for v in range(1, 32):
        rr = float(np.interp(v, [0, 1, 6, 15, 16, 18, 26, 30, 32], [9.2, 8.4, 7.9, 7.1, 6.8, 7.1, 7.7, 6.4, 5.4])) - 1.6
        for x in range(-9, 10):
            for z in range(-9, 10):
                if math.hypot(x, z) <= rr:
                    k.set(X + x, f + v, Z + z, tiles()(X + x, 0, Z + z) if v in (8, 16) else PALE if v == 24 else 'air')
    for v in range(32, 41):
        for x in range(-5, 6):
            for z in range(-5, 6):
                if math.hypot(x, z) <= (2.4 if v < 33 else 3.9 - max(0, v - 38) * 0.4):
                    k.set(X + x, f + v, Z + z, tiles()(X + x, 0, Z + z) if v == 33 else 'air')
    return P


def arm(k, P, X, Z, f, side, pose, late):
    def at(x, u, z=0.0):
        return X + side * x, f + u, Z + z
    a = at(5.8, 27.6)
    b, h = (at(15.0, 40.6), at(16.6, 42.6)) if pose == 'up' else (at(19.0, 27.6), at(22.0, 27.6))
    s.put(k, P, s.limb(P, a, b, 3.3, 2.9), COAT)
    ux, uy = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
    c = (b[0] + ux * 1.4, b[1] + uy * 1.4, b[2])
    s.put(k, P, s.drum(P, b, c, 3.3), 'gold_block' if late else 'white_concrete')
    s.put(k, P, s.egg(P, h, (2.6, 2.6, 2.6)), {'white_wool': 3, 'white_concrete': 2})
    # Fingers round the staff.
    x, y = round(h[0]), round(h[1])
    if pose == 'up':
        k.fill(x, y - 2, Z + 1, x, y + 9, Z + 1, 'dark_oak_wood').set(x, y + 10, Z + 1, 'gold_block')
        x0, y0 = x + side, y + 1
    else:
        k.fill(x, y, Z + 1, x + side * 9, y, Z + 1, 'dark_oak_wood').set(x + side * 10, y, Z + 1, 'gold_block')
        x0, y0 = x + side * 2, y - 9
    for i in range(9):
        for j in range(9):
            wave = round(1.1 * math.sin(i * 0.95 + (0 if pose == 'up' else j * 0.5)))
            red = i + 8 - j < 8 if pose == 'out' else i + j < 8
            px, py = x0 + side * i, y0 + j
            k.set(px, py, Z + 1 + (wave if pose == 'up' else round(0.9 * math.sin((8 - j) * 0.9))), 'red_wool' if red else 'yellow_wool')


def waving(c):
    S = 54
    k = Pool(c.build('surface_waving_post', (69, S + 55, 31), 'the signal post, a man with two flags as high as a church, and the one who hangs under him and answers a moment late'), S)
    X, Z, f = 34, 13, S + 1
    signalman(k, X, Z, -1, 1)
    signalman(k.twin(), X, Z, 1, -1, late=True)
    waving_inside(k, X, Z, S, f)
    k.settle()


def waving_inside(k, X, Z, S, f):
    # The stone he stands on, the door between his boots, and the stones that lead to it.
    k.pad(X, Z + 3, 12.5)
    for x, z, r in ((X - 1, Z + 17, 1.6), (X + 1, 30, 0.8), (X - 15, Z + 9, 2.4)):
        k.pad(x, z, r, 0.3)
    k.lamp(X - 15, f + 1, Z + 9, h=4, post='pale_oak_fence', foot='cc:hung_brick').set(X - 14, f + 1, Z + 10, 'red_wool').set(X - 13, f + 1, Z + 9, 'barrel[facing=up]')
    # What it was all made from, on a piece of the pavement it lay on.
    x, z = X + 17, Z + 8
    k.pad(x, z, 5.2, 0.4, {'andesite': 2, 'stone_bricks': 5, 'cracked_stone_bricks': 1})
    k.set(x, f, z, 'water').set(x + 1, f, z, 'water').set(x, f, z + 1, 'water')
    for i, (a, b) in enumerate(((-3, -3), (0, -3), (3, -3), (3, 0), (3, 3), (0, 3), (-3, 3), (-3, 0))):
        if (a, b) == (-3, 0):
            continue
        k.set(x + a, f + 1, z + b, 'pale_oak_fence')
        if i % 2 == 0:
            k.set(x + a, f + 2, z + b, LAMP)
    for i in (-2, -1, 1, 2):
        k.set(x + i, f + 1, z - 3, 'iron_chain[axis=x]').set(x + i, f + 1, z + 3, 'iron_chain[axis=x]').set(x + 3, f + 1, z + i, 'iron_chain[axis=z]')
    k.note(x + 2, f + 1, z - 1, 'What It Was', 'One puddle. It was read on a Tuesday, just after the rain, with the sky in it.',
           'The system was asked for a copy. It could not tell which half was the puddle.', facing='west')
    k.zone('subject', x - 1, f + 1, z, x - 1, f + 1, z)
    k.air(X - 1, f + 1, Z + 5, X + 1, f + 4, Z + 11)
    for x in (X - 2, X + 2):
        k.fill(x, f + 1, Z + 8, x, f + 4, Z + 8, 'stripped_pale_oak_log[axis=y]').set(x, f + 5, Z + 9, 'cc:hung_brick').set(x, f + 4, Z + 9, HANG)
    k.fill(X - 2, f + 5, Z + 8, X + 2, f + 5, Z + 8, 'stripped_pale_oak_log[axis=x]')
    for x in (X - 1, X + 1):
        k.set(x, f + 4, Z + 8, 'pale_oak_stairs[facing=%s,half=top]' % ('west' if x < X else 'east'))
    k.disc(X, f, Z, 6.6, tiles())
    k.fill(X - 1, f, Z + 6, X + 1, f, Z + 10, 'cc:silver_floor')
    # Up round the inside of the coat, and down through the middle of the floor to the other one.
    helix(k, X, Z, 4.4, 5.6, f + 1, f + 25, 'pale_oak_slab', turn=-0.30, per=16)
    k.disc(X, S - 1, Z, 6.6, tiles())
    winding(k, X, Z, S - 8, f, 'pale_oak', 'stripped_pale_oak_log[axis=y]', turn=1)
    helix(k, X, Z, 4.0, 5.2, S - 24, S - 8, 'pale_oak_slab', turn=0.0, per=16)
    for x, z in ((-2, -2), (-1, -2), (0, -2), (1, -2), (2, -2), (-2, -1), (-2, 0), (-2, 1), (-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2)):
        k.set(X + x, f + 1, Z + z, 'pale_oak_fence')
    k.set(X - 2, f + 2, Z - 2, LAMP).set(X + 2, f + 2, Z + 2, LAMP).set(X, f + 2, Z, LAMP)
    # The hall: coats, a stove, somewhere to take one's boots off.
    k.fill(X - 6, f + 1, Z - 1, X - 6, f + 1, Z + 1, 'pale_oak_stairs[facing=west]')
    k.set(X + 6, f + 1, Z - 1, 'smoker[facing=west,lit=true]').fill(X + 6, f + 2, Z - 1, X + 6, f + 7, Z - 1, 'polished_deepslate').set(X + 6, f + 1, Z, 'barrel[facing=up]').set(X + 6, f + 2, Z, 'flower_pot')
    k.stand(X + 3, f + 1, Z - 4, yaw=45, look='mirrorplate')
    k.set(X - 4, f + 1, Z - 4, 'barrel[facing=up]').set(X - 4, f + 2, Z - 4, LAMP).set(X, f + 7, Z, HANG)
    # Bunks.
    v = f + 9
    k.bed(X - 1, v, Z, 'west', 'light_blue').bed(X + 1, v, Z, 'east', 'light_blue').bed(X, v, Z - 1, 'north', 'white')
    k.set(X, v, Z, 'barrel[facing=up]').set(X, v + 1, Z, 'candle[candles=3,lit=true]').set(X + 1, v, Z - 2, 'barrel[facing=up]').set(X - 1, v, Z - 2, 'chiseled_bookshelf[facing=south]')
    k.set(X, f + 15, Z, HANG)
    # The flag locker: every flag he has a word for.
    v = f + 17
    for x, z, one, two in ((-2, -2, 'red_wool', 'yellow_wool'), (-1, -3, 'white_wool', 'blue_wool'), (0, -3, 'yellow_wool', 'blue_wool'), (1, -3, 'blue_wool', 'white_wool'), (2, -2, 'red_wool', 'white_wool')):
        k.set(X + x, v, Z + z, one).set(X + x, v + 1, Z + z, two)
    k.table(X - 1, v, Z, 3, 2, wood='pale_oak', things=('red_carpet', 'yellow_carpet', 'candle[candles=2,lit=true]'))
    k.set(X + 3, v, Z + 1, 'loom[facing=west]').set(X - 3, v, Z + 1, 'barrel[facing=up]').set(X, f + 23, Z, HANG)
    # The shoulders. One arm is a passage, the other has a wheel to lift it by.
    k.disc(X, f + 24, Z, 3.6, PALE)
    v = f + 25
    k.air(X + 5, v + 1, Z - 1, X + 21, v + 3, Z + 1).fill(X + 5, v, Z - 1, X + 21, v, Z + 1, PALE)
    k.fill(X + 4, v, Z - 1, X + 4, v, Z + 1, 'pale_oak_stairs[facing=east]').air(X + 4, v + 1, Z - 1, X + 4, v + 3, Z + 1)
    for x in range(X + 9, X + 18, 4):
        for z in (Z - 3, Z + 3):
            k.air(x, v + 2, min(z, Z), x + 1, v + 2, max(z, Z)).fill(x, v + 2, z, x + 1, v + 2, z, 'glass_pane')
        k.set(x + 2, v + 3, Z, HANG)
    k.loot(X + 21, v + 1, Z, 'west')
    k.fill(X + 17, v + 1, Z - 1, X + 17, v + 8, Z - 1, 'ladder[facing=south]').set(X + 17, v + 6, Z - 2, 'pale_oak_planks').set(X + 17, v + 7, Z - 2, 'pale_oak_planks')
    top = f + 31
    k.fill(X + 9, top - 1, Z - 1, X + 21, top - 1, Z + 1, PALE).air(X + 9, top, Z - 1, X + 21, top + 3, Z + 1).air(X + 17, top - 1, Z - 1, X + 17, top - 1, Z - 1)
    k.fill(X + 17, v + 1, Z - 1, X + 17, top - 1, Z - 1, 'ladder[facing=south]').fill(X + 17, v + 1, Z - 2, X + 17, top - 1, Z - 2, 'stripped_pale_oak_wood')
    for x in range(X + 9, X + 22):
        for z in (Z - 2, Z + 2):
            k.set(x, top - 1, z, 'stripped_pale_oak_wood').set(x, top, z, 'pale_oak_fence')
    for z in range(Z - 1, Z + 2):
        k.set(X + 22, top, z, 'pale_oak_fence')
    k.set(X + 22, top - 1, Z, 'white_wool').set(X + 20, top, Z + 1, 'barrel[facing=up]').set(X + 20, top + 1, Z + 1, LAMP).chair(X + 19, top, Z, 'east')
    gear(k, X - 4, v + 3, Z, 2, 'x', 'waxed_copper_block', 'waxed_cut_copper')
    k.set(X - 4, v, Z, 'polished_deepslate').set(X - 3, v + 3, Z, 'lever[face=wall,facing=east,powered=true]').set(X - 3, v, Z - 2, 'barrel[facing=up]').set(X - 3, v + 1, Z - 2, LAMP)
    # The head: two eyes to look out of, the bell and the log.
    k.fill(X, v, Z - 3, X, f + 34, Z - 3, 'stripped_pale_oak_wood').air(X, f + 33, Z - 2, X, f + 36, Z - 2).fill(X, v, Z - 2, X, f + 34, Z - 2, 'ladder[facing=south]')
    v = f + 34
    k.set(X - 3, v, Z - 1, 'stripped_pale_oak_wood').set(X - 3, v + 1, Z - 1, 'bell[attachment=floor,facing=south]').set(X + 3, v, Z - 1, 'barrel[facing=up]').set(X + 3, v + 1, Z - 1, LAMP)
    for x in (-2, 2):
        k.set(X + x, v + 2, Z + 3, 'pale_oak_slab[type=top]')
        k.set(X + x, v, Z + 2, 'pale_oak_stairs[facing=north]')
    k.set(X, f + 40, Z, HANG)
    k.note(X, v, Z + 2, 'Signal Log, Post 2', 'Day 1. There are people in the water. They stand where our reflections should be. They wave. Hendry waved back to be polite.',
           'Day 6. Eleven of them now. They are better dressed than we are and always one wave behind. Hendry says that is manners.',
           'Day 9. We sent HELLO. They sent HELLO as well. They were done before we got to the O.', facing='north')
    under_rooms(k, X, Z, S, f)
    return k


def under_rooms(k, X, Z, S, f):
    """The same rooms on the other side, with our furniture on their ceilings and one table on the floor, laid for us."""
    t = k.twin()
    # The hall: what stands up there stands on its head down here.
    t.fill(X - 6, f + 1, Z - 1, X - 6, f + 1, Z + 1, 'pale_oak_stairs[facing=west]').set(X + 6, f + 1, Z, 'barrel[facing=up]').set(X - 4, f + 1, Z - 4, 'barrel[facing=up]')
    v = S - 8
    k.fill(X - 1, v, Z + 3, X + 1, v, Z + 3, 'pale_oak_slab[type=top]').set(X - 1, v + 1, Z + 3, 'flower_pot').set(X, v + 1, Z + 3, 'cake').set(X + 1, v + 1, Z + 3, 'flower_pot')
    k.set(X, v, Z + 4, 'pale_oak_stairs[facing=south]').set(X - 2, v, Z + 3, 'pale_oak_stairs[facing=west]').set(X + 2, v, Z + 3, 'pale_oak_stairs[facing=east]').set(X - 1, v, Z + 4, 'candle[candles=4,lit=true]')
    k.note(X + 1, v, Z - 3, 'Place Card', 'This table was laid on the second day. Nobody up there laid it.',
           'The cake is fresh every morning. Hendry says one of us ought to go down and sit, to be polite. He took his good shoes.', facing='south')
    for a in (0.1, 0.4, 0.62, 0.9):
        x, z = polar(X, Z, a, 5.6)
        k.soft(x, S - 2, z, HANG)
    # Their flag locker hangs over our heads and their arm is held out the other way.
    v = f + 9
    for x, z, one, two in ((-2, -2, 'red_wool', 'yellow_wool'), (-1, -3, 'white_wool', 'blue_wool'), (1, -3, 'blue_wool', 'white_wool'), (2, -2, 'red_wool', 'white_wool')):
        t.soft(X + x, v, Z + z, one).soft(X + x, v + 1, Z + z, two)
    k.set(X, S - 10, Z, HANG).set(X, S - 18, Z, HANG)
    k.set(X + 1, S - 16, Z, 'loom[facing=west]').set(X - 1, S - 16, Z, 'barrel[facing=up]').set(X - 1, S - 15, Z, LAMP).set(X, S - 16, Z - 1, 'red_wool').set(X, S - 16, Z, 'yellow_wool')
    k.bench(X - 1, S - 24, Z + 1, 'south', 2, 'pale_oak_stairs').set(X + 1, S - 24, Z + 1, 'barrel[facing=up]').set(X + 1, S - 23, Z + 1, 'candle[candles=2,lit=true]')
    # Under the shoulders, and into his cap.
    k.disc(X, S - 33, Z, 4.4, PALE)
    k.air(X - 1, S - 41, Z - 3, X + 1, S - 34, Z - 2)
    k.fill(X, S - 41, Z - 3, X, S - 24, Z - 3, 'stripped_pale_oak_wood').air(X, S - 25, Z - 2, X, S - 22, Z - 2).fill(X, S - 41, Z - 2, X, S - 24, Z - 2, 'ladder[facing=south]')
    y = S - 30
    k.air(X - 21, y, Z - 1, X - 5, y + 2, Z + 1).fill(X - 21, y - 1, Z - 1, X - 5, y - 1, Z + 1, PALE)
    k.air(X - 5, y - 2, Z - 1, X - 3, y + 2, Z + 1).fill(X - 5, y - 2, Z - 1, X - 5, y - 2, Z + 1, 'pale_oak_planks').fill(X - 5, y - 1, Z - 1, X - 5, y - 1, Z + 1, 'pale_oak_stairs[facing=west]').fill(X - 4, y - 2, Z - 1, X - 4, y - 2, Z + 1, 'pale_oak_stairs[facing=west]')
    for x in range(X - 17, X - 8, 4):
        for z in (Z - 3, Z + 3):
            k.air(x, y + 1, min(z, Z), x + 1, y + 1, max(z, Z)).fill(x, y + 1, z, x + 1, y + 1, z, 'glass_pane')
        k.set(x + 2, y + 2, Z, HANG)
    k.loot(X - 21, y, Z, 'east', kind='barrel')
    k.set(X + 2, S - 41, Z + 1, 'barrel[facing=up]').set(X + 2, S - 40, Z + 1, LAMP).set(X - 2, S - 41, Z + 1, 'gold_block').set(X - 2, S - 40, Z + 1, 'candle[candles=3,lit=true]')
    k.loot(X, S - 41, Z + 2, 'north')
    return k


# the Counting House

CHALK = {'smooth_quartz': 6, 'calcite': 3, 'quartz_block': 1}
VERDI = {'waxed_oxidized_cut_copper': 8, 'waxed_weathered_cut_copper': 1, 'waxed_oxidized_copper': 1}
STROKES = ((17, 8, 40), (31, 15, 45), (45, 22, 39), (59, 29, 46))
FIFTH, COUNT_Z = 75, 13


def slant(x):
    """The middle of the stroke that goes across, over the water."""
    return 10.5 + (x - 17) * 0.5


def stroke(k, cx, h, top, ink=False):
    """One upright of the tally: a tower nine wide with a floor for every eight blocks, counted from where the stair goes through it."""
    Z, f = COUNT_Z, k.floor
    main, edge, lit = (BRICK, 'cc:still_slate', LIT) if ink else (CHALK, 'quartz_pillar[axis=y]', 'glass')
    levels = [u for u in range(h % 8, top - 5, 8) if u > 3]
    for u in range(0, top + 5):
        for a in range(-5, 6):
            for b in range(-5, 6):
                n, m = max(abs(a), abs(b)), min(abs(a), abs(b))
                roof = top + (a + 4) // 3
                if u > roof or n == 5 and (u > 2 or m > 4 or u == 2 and m > 3) or n == 4 and m == 4 and u > 2:
                    continue
                if n == 5:
                    k.set(cx + a, f + u, Z + b, 'cc:hung_brick' if u < 2 else 'cc:still_slate')
                elif n == 4:
                    face = main
                    if m == 3:
                        face = edge
                    if u + 1 in levels:
                        face = 'cc:still_slate' if not ink else 'waxed_exposed_cut_copper'
                    here = [u - v for v in levels + [1] if 0 <= u - v < 8]
                    v = min(here) if here else 9
                    if abs(b) == 4 and m <= 1 and 1 <= v <= 4 and u < top - 1 and not (v == 4 and m):
                        face = lit if ink or (cx * 3 + u * 5) % 7 else LIT
                    if abs(a) == 4 and b == 0 and 1 <= v <= 3 and u < top - 1:
                        face = lit
                    k.set(cx + a, f + u, Z + b, face)
                else:
                    k.set(cx + a, f + u, Z + b, CHALK if u >= roof - 1 and not ink else main if u >= roof - 1 else tiles()(cx + a, 0, Z + b) if u + 1 in levels or u == 0 else 'air')
    return levels


def across(k, end):
    """The stroke that crosses them, with the stair in it. It goes up through all four and what is under it goes down as far."""
    Z, f = COUNT_Z, k.floor
    for x in range(0, end + 1):
        mid = slant(x)
        for u in range(max(0, math.ceil(mid - 5.2)), math.floor(mid + 5.2) + 1):
            for b in range(-5, 6):
                off, rib = u - mid, x % 4 == 0
                if abs(b) == 5:
                    if abs(off) > 4.7 and not rib:
                        continue
                    face = 'waxed_oxidized_copper' if abs(off) > 3.8 else VERDI
                    if abs(off) <= 1.1 and not rib:
                        face = 'glass_pane' if (x // 4) % 3 else LIT
                    k.set(x, f + u, Z + b, face)
                    if rib and abs(off) < 4.4:
                        k.set(x, f + u, Z + (6 if b > 0 else -6), 'waxed_oxidized_cut_copper')
                else:
                    k.set(x, f + u, Z + b, VERDI)
    # Hollow it out: landings in the towers and seven steps from one to the next.
    for i in range(-1, 5):
        cx, h = 17 + 14 * i, 8 + 7 * i
        for a in range(-3, 11):
            x = cx + a
            if not 0 <= x <= end:
                continue
            low = h if a <= 3 else h + a - 3
            k.air(x, f + low, Z - 3, x, f + low + 4, Z + 3)
            for b in (-4, 4):
                if abs(a) > 4:
                    k.air(x, f + low + 1, Z + b, x, f + low + 3, Z + b)
            if a > 3:
                k.fill(x, f + low - 1, Z - 3, x, f + low - 1, Z + 3, 'smooth_quartz_stairs[facing=east]')
            else:
                k.fill(x, f + low - 1, Z - 3, x, f + low - 1, Z + 3, tiles())
    return k


def counting(c):
    S = 49
    k = Pool(c.build('surface_counting_house', (82, S + 53, 27), 'a tally as big as a street, four strokes and one across, over the same tally with a stroke more in it'), S, grain=(3.4, 2.6))
    f, Z = k.floor, COUNT_Z
    t = k.twin()
    levels = {}
    for i, (cx, h, top) in enumerate(STROKES):
        k.pad(cx, Z, 8.2, 0.7)
        levels[i] = stroke(k, cx, h, top)
        stroke(t, cx, h, top)
    stroke(t, FIFTH, 36, 47, ink=True)
    k.pad(2, Z, 7.6, 0.6)
    across(k, 69)
    across(t, 70)
    counting_inside(k, t, S, f, Z, levels)
    k.settle()


def cell(k, cx, y, kind):
    """One of the clerks' rooms, seven by seven with the stair in the corner behind on the left. y is where one stands."""
    Z = COUNT_Z

    def at(a, u, b, block):
        k.set(cx + a, y + u, Z + b, block)
        return at
    lamp = [(3, 3)]
    if kind == 'ledger':
        for a in (1, 2, 3):
            for u in (0, 1, 2):
                at(a, u, -3, 'chiseled_bookshelf[facing=south]' if (a + u) % 3 else 'bookshelf')
        at(1, 0, 2, 'dark_oak_slab[type=top]')(2, 0, 2, 'dark_oak_slab[type=top]')(3, 0, 2, 'dark_oak_slab[type=top]')(2, 1, 2, 'candle[candles=3,lit=true]')(3, 1, 2, 'flower_pot')(2, 0, 1, 'dark_oak_stairs[facing=north]')
        at(-3, 0, 2, 'lectern[facing=east]')(-3, 0, 3, 'barrel[facing=up]')(-3, 1, 3, 'chiseled_bookshelf[facing=east]')
    elif kind == 'bunks':
        k.bed(cx + 3, y, Z - 2, 'north', 'light_blue').bed(cx + 3, y, Z + 1, 'south', 'white').bed(cx - 2, y, Z + 3, 'west', 'cyan')
        at(2, 0, -3, 'barrel[facing=up]')(2, 1, -3, LAMP)(2, 0, 2, 'barrel[facing=up]')(0, 0, 3, 'pale_oak_slab[type=top]')(0, 1, 3, 'candle[candles=2,lit=true]')
        lamp = []
    elif kind == 'ink':
        for a, b in ((1, -3), (2, -3), (3, -3), (3, 0), (3, 1)):
            at(a, 0, b, 'cauldron')
        at(3, 0, -2, 'black_concrete_powder')(3, 0, -1, 'barrel[facing=up]')(3, 1, -1, 'black_stained_glass')(3, 0, 2, 'black_concrete_powder')(2, 0, 3, 'blue_concrete_powder')(-3, 0, 3, 'barrel[facing=up]')(-2, 0, 3, 'barrel[facing=east]')
        at(-3, 1, 3, 'blue_stained_glass')(1, 0, 3, 'black_carpet')(1, 0, 2, 'black_carpet')(0, 0, 2, 'black_carpet')(2, 0, 1, 'black_carpet')
    elif kind == 'beads':
        for u in range(0, 6):
            at(3, u, -3, 'dark_oak_log[axis=y]')(3, u, 3, 'dark_oak_log[axis=y]')
        for b in range(-2, 3):
            at(3, 5, b, 'dark_oak_log[axis=z]')
        for u, n, colour in ((1, 3, 'red_concrete'), (2, 1, 'yellow_concrete'), (3, 4, 'light_blue_concrete'), (4, 2, 'white_concrete')):
            for b in range(-2, 3):
                at(3, u, b, colour if b + 2 < n else 'iron_chain[axis=z]')
        at(1, 0, 3, 'pale_oak_stairs[facing=south]')(0, 0, 3, 'pale_oak_stairs[facing=south]')(-3, 0, 2, 'dark_oak_slab[type=top]')(-3, 0, 3, 'dark_oak_slab[type=top]')(-3, 1, 2, 'candle[candles=2,lit=true]')
        lamp = [(1, -3)]
    elif kind == 'tea':
        at(1, 0, -3, 'smoker[facing=south,lit=true]')(2, 0, -3, 'cauldron')(3, 0, -3, 'barrel[facing=up]')(3, 1, -3, 'decorated_pot')
        for u in range(1, 6):
            at(1, u, -3, 'polished_deepslate')
        k.table(cx + 1, y, Z + 1, 2, 2, wood='pale_oak', things=('cake', 'flower_pot', 'candle[candles=2,lit=true]'))
        at(1, 0, 3, 'pale_oak_stairs[facing=south]')(3, 0, 1, 'pale_oak_stairs[facing=east]')(-3, 0, 3, 'barrel[facing=up]')(-3, 1, 3, 'flower_pot')
        lamp = [(-3, 2)]
    elif kind == 'lost':
        for a in (1, 2, 3):
            at(a, 0, -3, 'barrel[facing=south]')(a, 1, -3, ('decorated_pot', 'white_wool', 'flower_pot')[a - 1])(a, 2, -3, 'pale_oak_slab[type=top]')(a, 3, -3, ('light_blue_wool', 'decorated_pot', 'yellow_wool')[a - 1])
        at(3, 0, 0, 'barrel[facing=west]')(3, 1, 0, 'red_wool')(3, 0, 1, 'decorated_pot')(3, 0, 3, 'scaffolding[bottom=false]')(-3, 0, 3, 'dark_oak_stairs[facing=west]')(2, 0, 3, 'pale_oak_slab[type=bottom]')
        lamp = [(-3, 2)]
    elif kind == 'stamp':
        at(3, 0, -2, 'smithing_table')(3, 0, -1, 'anvil[facing=north]')(3, 3, -1, 'iron_block')(3, 4, -1, CHAIN)(3, 5, -1, CHAIN)(3, 0, 0, 'cartography_table')
        at(1, 0, -3, 'white_wool')(1, 1, -3, 'white_carpet')(2, 0, -3, 'white_wool')(2, 1, -3, 'white_wool')(2, 0, 3, 'white_wool')(3, 0, 3, 'barrel[facing=up]')(3, 1, 3, 'white_carpet')(-3, 0, 2, 'lectern[facing=east]')
        lamp = [(-3, 3)]
    elif kind == 'office':
        k.rug(cx - 1, Z + 1, cx + 2, Z + 3, y, 'light_blue', 'white')
        at(1, 0, -3, 'chiseled_bookshelf[facing=south]')(1, 1, -3, 'chiseled_bookshelf[facing=south]')(3, 0, -3, 'chiseled_bookshelf[facing=south]')(3, 1, -3, 'chiseled_bookshelf[facing=south]')(2, 0, -3, 'barrel[facing=up]')(2, 1, -3, 'potted_white_tulip')
        for b in (0, 1, 2):
            at(3, 0, b, 'dark_oak_slab[type=top]')
        at(3, 1, 0, 'candle[candles=4,lit=true]')(3, 1, 2, 'flower_pot')(2, 0, 1, 'dark_oak_stairs[facing=west]')
        lamp = [(-3, 3)]
    for a, b in lamp:
        if k.empty(cx + a, y, Z + b):
            at(a, 0, b, 'barrel[facing=up]')
        if k.empty(cx + a, y + 1, Z + b):
            at(a, 1, b, LAMP)
    for u in range(3, 9):
        if not k.empty(cx + 1, y + u, Z + 1):
            k.set(cx + 1, y + u - 1, Z + 1, HANG)
            break
    return k


ROOMS = (('ink', None, 'ledger', 'bunks', 'lost'), ('tea', 'lost', None, 'beads', 'bunks', 'ledger'), ('ink', 'ledger', 'stamp', None, 'office'), ('lost', 'bunks', 'beads', 'ledger', None, 'office', None))


def counting_inside(k, t, S, f, Z, levels):
    # Each tower: a stair in the corner from its foot to its top, a room on every floor and a door to the water.
    for i, (cx, h, top) in enumerate(STROKES):
        stands = [1] + levels[i]
        roof = top - 1 if i == 3 else levels[i][-1]
        winding(k, cx - 2, Z - 2, f + 1, f + roof - 1, 'pale_oak', 'quartz_pillar[axis=y]', turn=(-2 * (h - 2)) % 8)
        for u, kind in zip(stands, ROOMS[i]):
            if kind and u < top - 4:
                cell(k, cx, f + u, kind)
        k.air(cx, f + 1, Z + 4, cx + 1, f + 3, Z + 5)
        for x in (cx - 1, cx + 2):
            k.fill(x, f + 1, Z + 5, x, f + 3, Z + 5, 'cc:still_slate').set(x, f + 4, Z + 5, LAMP)
        k.fill(cx - 1, f + 4, Z + 4, cx + 2, f + 4, Z + 4, 'cc:hung_brick')
        # The landing: a rail at the stair, a bench, and which of them this is.
        k.fill(cx + 2, f + h, Z + 3, cx + 3, f + h, Z + 3, 'pale_oak_stairs[facing=south]').set(cx - 3, f + h, Z + 3, 'barrel[facing=up]').set(cx - 3, f + h + 1, Z + 3, LAMP)
        for n in range(i + 1):
            k.fill(cx + 1 + n % 3, f + h + 1, Z - 3, cx + 1 + n % 3, f + h + 3, Z - 3, 'black_concrete') if n < 3 else None
        if i == 3:
            k.set(cx + 1, f + h + 2, Z - 3, 'waxed_cut_copper').set(cx + 2, f + h + 2, Z - 3, 'waxed_cut_copper').set(cx + 3, f + h + 2, Z - 3, 'waxed_cut_copper')
    # Over the last of them a place to count from.
    cx, h, top = STROKES[3]
    y = f + top - 1
    k.air(cx - 3, y, Z - 3, cx + 3, y + 6, Z + 3)
    k.fill(cx - 3, y - 1, Z, cx + 3, y - 1, Z + 3, tiles()).fill(cx, y - 1, Z - 3, cx + 3, y - 1, Z - 1, tiles())
    for a in range(-4, 5):
        for b in range(-4, 5):
            if max(abs(a), abs(b)) == 4:
                k.air(cx + a, y + 1, Z + b, cx + a, y + 8, Z + b).set(cx + a, y, Z + b, 'quartz_block').set(cx + a, y + 1, Z + b, 'pale_oak_fence' if (a + b) % 4 else 'cc:hung_brick')
    k.set(cx + 3, y, Z + 3, 'barrel[facing=up]').set(cx + 3, y + 1, Z + 3, LAMP).set(cx + 3, y, Z - 2, 'stripped_pale_oak_wood').set(cx + 3, y + 1, Z - 2, 'bell[attachment=floor,facing=west]').chair(cx, y, Z + 2, 'south')
    winding(k, cx - 2, Z - 2, f + 1, y - 1, 'pale_oak', 'quartz_pillar[axis=y]', turn=(-2 * (h - 2)) % 8)
    # The end of the stroke, a balcony that looks at an empty piece of water.
    k.air(70, f + 36, Z - 3, 74, f + 41, Z + 3).fill(70, f + 35, Z - 3, 74, f + 35, Z + 3, tiles()).fill(70, f + 34, Z - 2, 72, f + 34, Z + 2, VERDI).fill(70, f + 33, Z - 1, 70, f + 33, Z + 1, VERDI)
    k.air(68, f + 36, Z - 3, 70, f + 40, Z + 3)
    for x in range(70, 76):
        for z in (Z - 4, Z + 4):
            k.set(x, f + 35, z, 'waxed_oxidized_cut_copper').set(x, f + 36, z, 'pale_oak_fence')
    for z in range(Z - 4, Z + 5):
        k.set(75, f + 35, z, 'waxed_oxidized_cut_copper').set(75, f + 36, z, 'pale_oak_fence')
    for z in (Z - 4, Z + 4):
        k.set(75, f + 37, z, LAMP)
    k.loot(73, f + 36, Z - 2, 'west').chair(72, f + 36, Z + 1, 'west').set(73, f + 36, Z + 2, 'barrel[facing=up]').set(73, f + 37, Z + 2, 'candle[candles=3,lit=true]')
    k.note(72, f + 36, Z - 3, 'Office Rule 5', 'There are four of us and there are four uprights. Do not ask where the fifth goes.',
           'If you sit here at noon you can see somebody at a desk, right under where the fifth would be. She does not look up.', facing='south')
    # The foot of the stroke: the way in, the plaque, and the stair down through the glass.
    k.air(0, f + 1, Z - 3, 1, f + 5, Z + 3)
    for z in (Z - 2, Z + 2):
        k.fill(0, f + 1, z, 0, f + 5, z, 'quartz_pillar[axis=y]')
        k.set(1, f + 5, z, HANG)
    winding(k, 4, Z - 2, S - 6, f, 'pale_oak', 'quartz_pillar[axis=y]', turn=3)
    k.set(2, f + 1, Z - 1, 'pale_oak_fence').set(2, f + 1, Z - 2, 'pale_oak_fence').set(2, f + 1, Z - 3, 'pale_oak_fence').set(3, f + 1, Z, 'pale_oak_fence').set(2, f + 1, Z, 'pale_oak_fence').set(2, f + 2, Z, LAMP).set(5, f + 1, Z, 'pale_oak_fence')
    k.note(5, f + 1, Z + 3, 'Plaque', 'COUNTED HERE: every person who came to the post. Below is the count of the people who came to the water.',
           'The two lines were meant to be the same. They have not been the same since the second week. Below is always longer.', facing='north')
    k.stand(2, f + 1, Z + 3, yaw=180, look='mirrorplate')
    counted_below(k, t, S, f, Z, levels)
    return k


def counted_below(k, t, S, f, Z, levels):
    # Steps down through the other stroke. What was the ceiling of the stair up there is the floor down here.
    for i in range(-1, 5):
        cx, low = 17 + 14 * i, S - 5 - (8 + 7 * i)
        for a in range(-3, 11):
            x = cx + a
            if 0 <= x <= 70:
                if a <= 3:
                    k.fill(x, low - 1, Z - 3, x, low - 1, Z + 3, tiles())
                else:
                    k.fill(x, low - a + 3, Z - 3, x, low - a + 3, Z + 3, 'smooth_quartz_stairs[facing=west]').fill(x, low - a + 2, Z - 3, x, low - a + 2, Z + 3, 'cc:hung_brick')
    winding(k, 4, Z - 2, S - 6, f, 'pale_oak', 'quartz_pillar[axis=y]', turn=3)
    # Wells of light: over every landing the tower is empty up to the glass, and the walls keep the count.
    for i, (cx, h, top) in enumerate(STROKES):
        low = S - 5 - h
        k.air(cx - 3, low, Z - 3, cx + 3, S - 2, Z + 3)
        k.fill(cx - 3, S - 1, Z - 3, cx + 3, S - 1, Z + 3, 'cc:hung_brick').fill(cx - 2, S - 1, Z - 2, cx + 2, f, Z + 2, 'glass')
        # Under the landing it is solid, with a light in every window.
        for y in range(0, low - 1):
            for a in range(-4, 5):
                for b in range(-4, 5):
                    if max(abs(a), abs(b)) < 4 and k.empty(cx + a, y, Z + b) and any(not k.empty(cx + a, v, Z + b) for v in range(0, y)):
                        k.set(cx + a, y, Z + b, 'cc:hung_brick')
                    elif k.get(cx + a, y, Z + b) == 'glass':
                        k.set(cx + a, y, Z + b, LIT)
        for y in range(low + 5, S - 5, 5):
            for z, flat in ((Z - 4, 1), (Z + 4, 1)):
                for a in range(-3, 4):
                    for v in range(4):
                        mark = a in (-3, -1, 1, 3) and v < 4
                        k.set(cx + a, y + v, z, 'polished_blackstone' if mark else CHALK)
                    k.set(cx + a, y + 1 + (a + 3) // 3, z, 'waxed_cut_copper')
            k.fill(cx - 4, y - 1, Z - 3, cx - 4, y - 1, Z + 3, 'cc:still_slate').fill(cx + 4, y - 1, Z - 3, cx + 4, y - 1, Z + 3, 'cc:still_slate')
        for y in range(low + 8, S - 3, 9):
            k.set(cx - 3, y, Z, LAMP).set(cx - 3, y - 1, Z, 'pale_oak_slab[type=top]').set(cx + 3, y, Z, LAMP).set(cx + 3, y - 1, Z, 'pale_oak_slab[type=top]')
        k.set(cx + 3, low, Z + 3, 'barrel[facing=up]').set(cx + 3, low + 1, Z + 3, LAMP).set(cx - 3, low, Z - 3, 'barrel[facing=up]').set(cx - 3, low + 1, Z - 3, LAMP)
    # The fifth. Every lamp is lit, the tea is hot, and there is a room for each of the four of us under one that is nobody's.
    cx = FIFTH
    base = S - 6 - 35
    k.air(70, base, Z - 2, 72, base + 4, Z + 2).fill(70, base - 1, Z - 3, 71, base - 1, Z + 3, tiles())
    k.air(cx - 3, base, Z - 3, cx + 3, S - 2, Z + 3).fill(cx - 3, base - 1, Z - 3, cx + 3, base - 1, Z + 3, tiles())
    for y in range(1, base - 1):
        for a in range(-3, 4):
            for b in range(-3, 4):
                k.soft(cx + a, y, Z + b, 'cc:hung_brick')
    rooms = ('ledger', 'tea', 'ink', 'bunks')
    for i in range(1, 5):
        k.fill(cx - 3, base + 8 * i - 1, Z - 3, cx + 3, base + 8 * i - 1, Z + 3, tiles())
    winding(k, cx - 2, Z - 2, base, base + 31, 'pale_oak', 'stripped_dark_oak_log[axis=y]', turn=(-2 * 7) % 8)
    for i in range(4):
        cell(k, cx, base + 8 * i, rooms[i])
    y = base + 32
    k.fill(cx - 3, S - 1, Z - 3, cx + 3, S - 1, Z + 3, 'cc:hung_brick').fill(cx - 2, S - 1, Z - 2, cx + 2, S - 1, Z + 2, 'glass')
    k.fill(cx - 1, y, Z + 2, cx + 2, y, Z + 2, 'dark_oak_slab[type=top]').set(cx - 1, y + 1, Z + 2, 'candle[candles=4,lit=true]').set(cx + 2, y + 1, Z + 2, 'flower_pot').set(cx + 1, y, Z + 1, 'dark_oak_stairs[facing=north]')
    k.set(cx + 3, y, Z - 3, 'barrel[facing=up]').set(cx + 3, y + 1, Z - 3, LAMP).set(cx - 3, y, Z + 3, 'barrel[facing=up]').set(cx - 3, y + 1, Z + 3, LAMP)
    k.loot(cx + 3, y, Z, 'west').loot(cx + 3, base + 8, Z + 3, 'west', kind='barrel')
    k.stand(cx + 2, y, Z - 2, yaw=225, look='mirrorplate')
    k.note(cx, y, Z + 3, 'Ledger, last page', 'Mara. Odell. Fitch. Ruiz. The ink goes on and writes a fifth name by itself, in somebody else\'s hand.',
           'We have stopped reading it aloud.', facing='north')
    return k


# the Root Orchard

BARK = {'pale_oak_wood': 9, 'dark_oak_wood': 1}
GREEN = {'azalea_leaves[persistent=true]': 7, 'flowering_azalea_leaves[persistent=true]': 3}
SOIL = {'moss_block': 5, 'coarse_dirt': 2, 'podzol': 1}


def boughs(rng, X, Z, f, main=7, grown=1.0, house=None):
    """The bones of a tree: a list of (from, to, how thick at both ends) and the points of its twigs. grown is its size, 1 is a hill of a tree. house is the direction of a bough that
    goes out lower than the others and carries something."""
    bones, tips = [], []

    def at(p):
        return X + (p[0]) * grown, f + p[1] * grown, Z + p[2] * grown

    def bone(p, q, a, b):
        bones.append((at(p), at(q), max(0.55, a * grown), max(0.5, b * grown)))
    line = [(0, 0, 0), (0.3, 5, -0.2), (-0.2, 10, 0.2), (0, 15, 0)]
    for i, (p, q) in enumerate(zip(line, line[1:])):
        bone(p, q, 5.6 - 0.3 * i, 5.3 - 0.3 * i)
    # The leader goes straight up out of the fork, thick enough for a stair.
    lead = [(0, 13, 0, 3.9), (0, 22, 0, 3.6), (0, 30, 0, 3.2), (0.7, 37, 0.5, 1.7), (0, 44, 0, 0.7)]
    for i, (p, q) in enumerate(zip(lead, lead[1:])):
        bone(p[:3], q[:3], p[3], q[3])
        if i > 1:
            for w in range(4):
                d, m = w / 4 * TAU + i * 0.8, (0, 0.55)[i - 2]
                g = tuple(p[j] + (q[j] - p[j]) * m for j in range(3))
                o = (g[0] + 7 * math.cos(d), g[1] + 5.5, g[2] + 7 * math.sin(d))
                bone(g, o, 1.2, 0.6)
                tips.append(at(o))
    tips.append(at(lead[-1][:3]))
    for i in range(main):
        a = (i + 0.35 * rng.random()) / main * TAU + 0.3
        rise = 0.45 + 0.5 * rng.random()
        p, r = (1.5 * math.cos(a), 13 + rng.random() * 3, 1.5 * math.sin(a)), 2.6
        far = 12.0 + 2.5 * rng.random()
        if house is not None and i == 0:
            a, rise, far = house, 0.62, 15.5
            p = 1.5 * math.cos(a), 14.5, 1.5 * math.sin(a)
        q = (p[0] + far * math.cos(a), p[1] + far * rise * 0.8, p[2] + far * math.sin(a))
        mid = tuple((p[j] + q[j]) / 2 - (1.6 if j == 1 else 0) for j in range(3))
        bone(p, mid, r, r * 0.86)
        bone(mid, q, r * 0.86, r * 0.68)
        for n in (-1, 0, 1):
            b = a + n * (0.62 + 0.2 * rng.random())
            m = (8.5 + 3 * rng.random()) * (0.86 if n else 1)
            if house is not None and i == 0:
                b, m = a + n * 1.0, 8.0 if n else 9.5
            e = (q[0] + m * math.cos(b), q[1] + m * (0.45 + 0.5 * rng.random()), q[2] + m * math.sin(b))
            bone(q, e, r * 0.62, 0.95)
            tips.append(at(e))
            for w in (-1, 0, 1):
                d = b + w * (0.6 + 0.4 * rng.random())
                g = tuple((q[j] + e[j]) / 2 for j in range(3)) if w > 0 else e
                h = 3.6 + 2.6 * rng.random()
                o = (g[0] + h * math.cos(d), g[1] + h * (0.6 + 0.7 * rng.random()), g[2] + h * math.sin(d))
                bone(g, o, 0.95, 0.6)
                tips.append(at(o))
    return bones, tips


def grow(k, bones, paint):
    for a, b, ra, rb in bones:
        P = s.span([a, b], max(ra, rb) + 1, k.size)
        if min(P[0].shape):
            s.put(k, P, s.limb(P, a, b, ra, rb), paint, soft=True)
    return k


def crown(k, tips, rng, fruit, big=5.2, each=2):
    """Leaves round every twig, thin enough to see the boughs, with the fruit on the outside of them."""
    for i, (x, y, z) in enumerate(tips):
        r = min(big * (0.75 + 0.4 * rng.random()), max(1.6, min(x, z, k.size[0] - 1 - x, k.size[2] - 1 - z) - 0.4))
        P = s.span([(x, y, z)], r + 2, k.size)
        d = s.egg(P, (x, y, z), (r, r * 0.72, r)) + 0.9 * s.noise(P, 2.6, i)
        s.put(k, P, d, GREEN, soft=True)
        for n in range(each):
            a, v = rng.random() * TAU, rng.random() - 0.5
            p = x + (r + 0.4) * math.cos(a) * 0.9, y + r * 0.72 * v * 1.4, z + (r + 0.4) * math.sin(a) * 0.9
            if all(0 <= p[j] < k.size[j] - 1 for j in range(3)):
                k.set(*p, fruit[(i + n) % len(fruit)])


FRUIT = ('shroomlight', 'shroomlight', 'ochre_froglight[axis=y]')
HOUSE = -0.22


def orchard(c):
    S = 52
    k = Pool(c.build('surface_root_orchard', (69, S + 52, 69), 'the planting beds, one tree as big as a hill in winter, and under the glass the same tree in summer with all the fruit'), S, grain=(2.2, 3.0))
    X, Z, f = 34, 34, S + 1
    t = k.twin()
    bones, tips = boughs(np.random.default_rng(71), X, Z, f, house=HOUSE)
    rng = np.random.default_rng(7)
    k.pad(X, Z + 1, 14.5, 1.6, SOIL)
    for x in range(X - 18, X + 19):
        for z in range(Z - 18, Z + 20):
            if k.get(x, f, z) in ('moss_block', 'coarse_dirt', 'podzol') and any(k.empty(x + a, f, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                k.set(x, f, z, 'cc:hung_brick')
    for b in (k, t):
        grow(b, bones, BARK)
        # Roots, that go out over the stone and let go of it. The one where the door is was cut.
        for i in range(9):
            a = (i + 0.75) / 9 * TAU
            far = 9.8 + 2.0 * math.sin(i * 1.7)
            line = s.spline([(X + 4.0 * math.cos(a), f + 5.0, Z + 4.0 * math.sin(a)), (X + 6.8 * math.cos(a + 0.1), f + 1.9, Z + 6.8 * math.sin(a + 0.1)), (X + far * math.cos(a), f + 0.7, Z + far * math.sin(a))], 1.5)
            for n, (p, q) in enumerate(zip(line, line[1:])):
                w = 1.8 - 1.1 * n / len(line)
                P = s.span([p, q], w + 1, k.size)
                s.put(b, P, s.both(s.limb(P, p, q, w), f + 0.5 - P[1]), BARK, soft=True)
    hung = X + 17 * math.cos(HOUSE), f + 32, Z + 17 * math.sin(HOUSE)
    crown(t, [p for p in tips if math.dist(p, hung) > 13.5], rng, FRUIT)
    # Eight young ones in two rows. They were planted twice as well.
    for i in range(8):
        x, z = X + (-26, -26, -26, -9, 9, 26, 26, 26)[i], Z + (-14, 3, 19, -26, -26, -14, 3, 19)[i]
        k.pad(x, z, 2.7, 0.2, 'cc:hung_brick')
        k.disc(x, f, z, 1.4, SOIL)
        young, twigs = boughs(np.random.default_rng(100 + i), x, z, f, main=4, grown=0.25 + 0.02 * (i % 3))
        grow(k, young, BARK)
        grow(t, young, BARK)
        crown(t, twigs[::2], np.random.default_rng(200 + i), ('shroomlight',), big=2.4, each=1)
    # Twigs, as thin as they come.
    for x, y, z in tips:
        out = math.atan2(z - Z, x - X)
        for n in range(3):
            a, m = out + (n - 1) * 0.9 + 0.5 * rng.random(), 3 + 2.5 * rng.random()
            q = x + m * math.cos(a), y + m * (0.5 + 0.7 * rng.random()), z + m * math.sin(a)
            if all(1 <= q[j] < k.size[j] - 1 for j in range(3)):
                s.thread(k, [(x, y, z), q], 'dark_oak_fence')
    # Snow on everything that lies flat up here.
    for (x, y, z), role in sorted(k.b.grid.items()):
        if y > f + 3 and role != 'air' and k.get(x, y, z) in BARK and k.empty(x, y + 1, z) and (x * 7 + z * 13 + y) % 5:
            k.set(x, y + 1, z, 'snow[layers=%d]' % (1 + (x * 3 + z + y) % 3))
    orchard_inside(k, t, X, Z, S, f)
    k.settle()


def bore(k, X, Z, y0, y1, r, skin=1.5):
    """A room in a trunk: the wood round it is closed first and what is inside goes."""
    for y in range(y0, y1 + 1):
        for x in range(math.floor(X - r - skin), math.ceil(X + r + skin) + 1):
            for z in range(math.floor(Z - r - skin), math.ceil(Z + r + skin) + 1):
                d = math.hypot(x - X, z - Z)
                if d <= r:
                    k.set(x, y, z, 'air')
                elif d <= r + skin:
                    k.soft(x, y, z, BARK)
    return k


def orchard_inside(k, t, X, Z, S, f):
    up, low = f + 24, S - 31
    bore(k, X, Z, f + 1, f + 12, 3.9)
    bore(k, X, Z, S - 13, S - 1, 3.9)
    for y, b in ((f, tiles()), (S, tiles()), (f + 6, PALE), (S - 8, PALE), (S - 14, PALE), (f + 13, PALE)):
        k.disc(X, y, Z, 3.9, b)
    deck(k, X, Z, up)
    deck(k, X, Z, low)
    hut(k, X + 17, Z - 4, up)
    peach(k, X + 17, Z - 4, low - 1)
    s.bridge(k, (X + 6, up + 1, Z - 1), (X + 12, up + 1, Z - 3), 0.5, 2.4, 'pale_oak_slab', 'pale_oak_fence')
    s.bridge(k, (X + 6, low + 1, Z - 1), (X + 11, low, Z - 3), 0.3, 2.4, 'pale_oak_slab', 'pale_oak_fence')
    # The leaf watch, one over the branches and one among the leaves.
    for y, bottom in ((f + 36, up + 1), (S - 37, S - 36)):
        for x in range(X - 5, X + 6):
            for z in range(Z - 4, Z + 7):
                d = math.hypot(x - X, z - Z - 1)
                if d <= 4.6 and (math.hypot(x - X, z - Z) > 1.9 or k.empty(x, y, z)):
                    k.air(x, y + 1, z, x, y + 4, z)
                    if d <= 4.4:
                        k.set(x, y, z, PALE)
        s.fence_round(k, X, Z + 1, 4.3, y + 1, 'pale_oak_fence', LAMP, every=8)
        head = up + 13 if y > S else low
        k.fill(X, bottom, Z + 3, X, head, Z + 3, 'stripped_pale_oak_wood').fill(X, bottom, Z + 4, X, head, Z + 4, 'ladder[facing=south]').air(X, head + 1, Z + 4, X, head + 2, Z + 4)
        k.set(X - 3, y + 1, Z + 2, 'stripped_pale_oak_wood').set(X - 3, y + 2, Z + 2, 'bell[attachment=floor,facing=east]').chair(X + 3, y + 1, Z + 1, 'east').set(X + 3, y + 1, Z + 2, 'barrel[facing=up]').set(X + 3, y + 2, Z + 2, 'candle[candles=2,lit=true]')
    k.note(X - 3, f + 37, Z, 'Leaf Watch', 'Ring the bell at the first leaf.', 'The bell is as good as new.', facing='east')
    k.note(X - 3, S - 36, Z, 'Leaf Watch', 'Ring the bell when a leaf falls.', 'The bell is as good as new.', facing='east')
    winding(k, X, Z, low + 1, up, 'pale_oak', 'stripped_pale_oak_log[axis=y]', turn=1)
    # The door in the trunk, where a root was sawn off for it.
    k.air(X - 1, f + 1, Z + 3, X + 1, f + 4, Z + 9)
    for x in (X - 2, X + 2):
        k.fill(x, f + 1, Z + 6, x, f + 4, Z + 6, 'stripped_pale_oak_log[axis=y]').set(x, f + 4, Z + 7, HANG).set(x, f + 5, Z + 7, 'pale_oak_slab[type=bottom]')
        k.set(x, f + 5, Z + 6, 'stripped_pale_oak_wood')
    k.fill(X - 2, f + 5, Z + 6, X + 2, f + 5, Z + 6, 'stripped_pale_oak_log[axis=x]').fill(X - 1, f + 5, Z + 7, X + 1, f + 5, Z + 7, 'pale_oak_slab[type=bottom]')
    k.set(X - 1, f + 4, Z + 6, 'pale_oak_stairs[facing=west,half=top]').set(X + 1, f + 4, Z + 6, 'pale_oak_stairs[facing=east,half=top]')
    k.fill(X - 1, f, Z + 4, X + 1, f, Z + 14, {'cobbled_deepslate': 1, 'cc:still_slate': 3})
    orchard_rooms(k, t, X, Z, S, f)
    orchard_yard(k, t, X, Z, S, f)
    return k


def hut(k, x, z, y):
    """The pruners' hut in the crotch of the low bough. y is its floor."""
    red, trim = {'mangrove_planks': 9, 'stripped_mangrove_wood': 1}, 'stripped_pale_oak_log[axis=y]'
    k.fill(x - 5, y, z - 3, x + 3, y, z + 3, 'pale_oak_planks').fill(x - 3, y - 1, z - 3, x + 3, y - 1, z - 3, 'stripped_pale_oak_log[axis=x]').fill(x - 3, y - 1, z + 3, x + 3, y - 1, z + 3, 'stripped_pale_oak_log[axis=x]')
    k.air(x - 5, y + 1, z - 3, x + 3, y + 5, z + 3)
    for a in range(-3, 4):
        for b in range(-3, 4):
            if max(abs(a), abs(b)) == 3:
                for u in range(1, 5):
                    corner = abs(a) == 3 and abs(b) == 3
                    k.set(x + a, y + u, z + b, trim if corner else red)
    for b in (-3, 3):
        k.fill(x - 1, y + 2, z + b, x + 1, y + 3, z + b, 'glass_pane').set(x, y + 2, z + b, LIT if b < 0 else 'glass_pane')
    k.fill(x + 3, y + 2, z - 1, x + 3, y + 3, z + 1, 'glass_pane')
    k.gable(x - 3, z - 3, x + 3, z + 3, y + 5, 'smooth_quartz_stairs', red, axis='x', over=1, ridge='smooth_quartz_slab[type=bottom]')
    k.door(x - 3, y + 1, z, 'west', 'pale_oak_door')
    for b in (-3, 3):
        k.fill(x - 5, y + 1, z + b, x - 4, y + 1, z + b, 'pale_oak_fence')
    k.set(x - 5, y + 1, z + 2, 'pale_oak_fence').set(x - 5, y + 2, z + 2, LAMP).set(x - 5, y + 1, z - 2, 'pale_oak_fence').set(x - 4, y + 1, z + 2, 'composter')
    # Two bunks, a stove, the shears on the wheel, the book on the table.
    k.bed(x + 1, y + 1, z - 2, 'east', 'red').bed(x + 1, y + 1, z + 2, 'east', 'red')
    k.set(x - 2, y + 1, z - 2, 'smoker[facing=south,lit=true]')
    for u in range(2, 9):
        k.set(x - 2, y + u, z - 2, 'polished_deepslate' if u < 8 else 'cc:hung_brick')
    k.set(x - 1, y + 1, z - 2, 'barrel[facing=up]').set(x - 1, y + 2, z - 2, 'flower_pot').set(x - 2, y + 1, z + 2, 'grindstone[face=floor,facing=west]').set(x - 1, y + 1, z + 2, 'pale_oak_stairs[facing=south]')
    k.set(x, y + 5, z, HANG).loot(x + 2, y + 1, z, 'west')
    k.note(x, y + 1, z + 2, 'Harvest Book', 'Year one, none. Year two, none. Year three, none, and the long ladder is lost.',
           'Year four. We can hear them drop. They fall away from us and we hear every one.', facing='north')
    return k


def peach(k, x, z, y):
    """One fruit as big as the hut, that somebody bit a door into and has lived off since. y is the floor of its parlour."""
    c = (x + 0.0, y + 0.8, z + 0.0)
    P = s.space(x - 11, max(0, y - 9), z - 11, x + 11, y + 12, z + 11)
    skin = s.egg(P, c, (7.6, 7.3, 7.6))
    groove = s.hoop(P, c, (0, 0, 1), 7.6, 0.9, 0.9)
    for q in np.argwhere(skin < 2.6):
        p = tuple(int(q[i]) + int(P[i][0, 0, 0]) for i in range(3))
        if k.get(*p) not in (None, 'air') and 'leaves' in k.get(*p) or k.get(*p) in ('shroomlight', 'ochre_froglight[axis=y]'):
            k.set(*p, 'air')

    def paint(a, b, d):
        v = (a - x) * 0.7 + (b - y) * 0.45 + 1.6 * math.sin(a * 0.7 + d * 0.9)
        return ('honeycomb_block' if v < -2.6 else 'ochre_froglight[axis=y]' if v < -1.2 else 'shroomlight' if v < 3.6 else 'orange_concrete' if v < 6 else 'red_concrete') if (a * 5 + b * 3 + d * 7) % 11 else 'shroomlight'
    s.put(k, P, s.carve(skin, groove, 0.8), paint)
    s.put(k, P, skin + 1.2, {'honeycomb_block': 1, 'yellow_terracotta': 3})
    # The bite, with the marks of the teeth.
    bite = None
    for a, b, d, r in ((-8.4, 2.6, 0.2, 3.9), (-7.8, 3.2, 3.4, 2.4), (-7.8, 3.0, -3.0, 2.4), (-7.4, 5.6, 0.2, 2.4)):
        one = s.ball(P, (x + a, y + b, z + d), r)
        bite = one if bite is None else s.join(bite, one)
    s.put(k, P, s.both(bite, skin), 'air')
    # Eaten hollow: the parlour and the bedroom, with the stone left standing in the middle.
    s.put(k, P, s.both(s.egg(P, c, (6.0, 5.8, 6.0)), P[1] * -1.0 + y + 0.5), 'air')
    s.put(k, P, s.both(s.egg(P, c, (6.0, 5.8, 6.0)), P[1] - y + 0.5), 'air')
    stone = s.egg(P, (x + 1, y - 1.6, z), (2.3, 3.6, 2.3)) + 0.5 * s.noise(P, 1.6, 3)
    for a in range(-6, 7):
        for b in range(-6, 7):
            if math.hypot(a, b) <= 6.2 and k.get(x + a, y, z + b) in (None, 'air'):
                k.set(x + a, y, z + b, {'smooth_sandstone': 3, 'yellow_terracotta': 1})
    s.put(k, P, stone, {'dark_oak_wood': 4, 'brown_terracotta': 1, 'soul_soil': 1})
    k.fill(x - 7, y, z - 2, x - 5, y, z + 2, {'smooth_sandstone': 3, 'yellow_terracotta': 1})
    # The stem and its two leaves.
    s.put(k, P, s.bent(P, [(x, y + 7, z), (x + 0.4, y + 9.4, z + 0.3)], 1.0, 1.0), 'dark_oak_wood', soft=True)
    # The parlour: a chair by the stone, a lamp, plates. The hole in the floor has steps down to the bed.
    k.air(x - 1, y, z + 3, x + 2, y, z + 4)
    for i in range(4):
        k.fill(x + 2 - i, y - i, z + 3, x + 2 - i, y - i, z + 4, 'pale_oak_stairs[facing=east]').air(x + 2 - i, y - i + 1, z + 3, x + 2 - i, y - i + 3, z + 4)
        for v in range(y - 6, y - i):
            for b in (3, 4):
                k.soft(x + 2 - i, v, z + b, {'smooth_sandstone': 3, 'yellow_terracotta': 1})
    k.set(x + 1, y + 2, z, 'candle[candles=4,lit=true]') if k.get(x + 1, y + 1, z) not in (None, 'air') else None
    k.set(x - 1, y + 1, z - 3, 'pale_oak_stairs[facing=north]').set(x, y + 1, z - 4, 'barrel[facing=up]').set(x, y + 2, z - 4, LAMP).set(x + 4, y + 1, z - 2, 'composter').set(x + 4, y + 1, z + 1, 'barrel[facing=up]').set(x + 4, y + 2, z + 1, 'flower_pot')
    k.note(x + 3, y + 1, z - 3, 'On the wall of the parlour', 'I went down to pick one. One was enough.',
           'I ate the parlour first and then the stairs. I am on the bedroom now. It is very good. Tell Mara I am not late, I am having lunch.', facing='west')
    k.loot(x - 1, y - 4, z, 'west')
    k.bed(x - 1, y - 4, z - 2, 'east', 'orange')
    return k


def orchard_rooms(k, t, X, Z, S, f):
    # The potting room.
    k.set(X - 3, f + 1, Z - 1, 'composter').set(X - 3, f + 1, Z, 'composter[level=7]').set(X - 3, f + 1, Z + 1, 'barrel[facing=up]').set(X - 3, f + 2, Z + 1, 'potted_pale_oak_sapling')
    k.fill(X - 1, f + 1, Z - 3, X + 1, f + 1, Z - 3, 'pale_oak_slab[type=top]').set(X - 1, f + 2, Z - 3, 'potted_pale_oak_sapling').set(X, f + 2, Z - 3, 'candle[candles=3,lit=true]').set(X + 1, f + 2, Z - 3, 'potted_pale_oak_sapling')
    k.note(X + 2, f + 1, Z + 3, 'Planting Order', 'Plant each tree twice. Once as it should stand. Once as it grows below. Do not ask which way up is below.',
           'The trees below have fruit. Ours do not. We think it is a matter of time. It has been four years.', facing='north')
    k.set(X + 3, f + 1, Z - 2, 'barrel[facing=up]').set(X + 3, f + 2, Z - 2, LAMP).set(X - 2, f + 5, Z + 3, HANG)
    # The seed room over it.
    v = f + 7
    for a, b, way in ((-1, -3, 'south'), (0, -3, 'south'), (1, -3, 'south'), (3, -1, 'west'), (3, 0, 'west'), (3, 1, 'west')):
        k.set(X + a, v, Z + b, 'barrel[facing=%s]' % way).set(X + a, v + 1, Z + b, 'chiseled_bookshelf[facing=%s]' % way).set(X + a, v + 2, Z + b, 'barrel[facing=%s]' % way)
    k.set(X, v, Z + 3, 'pale_oak_slab[type=top]').set(X + 1, v, Z + 3, 'pale_oak_slab[type=top]').set(X, v + 1, Z + 3, 'candle[candles=2,lit=true]').set(X + 1, v + 1, Z + 3, 'potted_azalea_bush').set(X - 1, v, Z + 3, 'pale_oak_stairs[facing=west]').set(X + 2, v + 5, Z + 2, HANG).set(X - 2, v + 5, Z - 2, HANG)
    # Under the water: our pots on the ceiling, and on the floor the harvest that is weighed down here.
    t.set(X - 3, f + 1, Z, 'barrel[facing=up]').fill(X - 1, f + 1, Z - 3, X + 1, f + 1, Z - 3, 'pale_oak_slab[type=top]')
    v = S - 7
    for a, b, n in ((-3, -1, 2), (-3, 0, 3), (-3, 1, 1), (-1, 3, 2), (0, 3, 1), (3, 1, 1), (3, 0, 2)):
        k.set(X + a, v, Z + b, 'composter')
        for u in range(1, n):
            k.set(X + a, v + u, Z + b, FRUIT[(a + b + u) % 3])
    k.set(X + 3, v, Z - 1, 'stripped_pale_oak_wood').set(X + 3, v + 1, Z - 1, 'heavy_weighted_pressure_plate').set(X + 2, v, Z - 3, 'barrel[facing=up]').set(X + 2, v + 1, Z - 3, LAMP)
    for a, b in ((-2, -2), (2, 2), (-2, 2), (2, -2)):
        k.set(X + a, S - 1, Z + b, HANG).set(X + a, S - 9, Z + b, HANG) if (a + b) % 4 else k.set(X + a, S - 1, Z + b, HANG)
    # The jam kitchen.
    v = S - 13
    for a in (-1, 0, 1):
        for u in (0, 2):
            k.set(X + a, v + u, Z - 3, 'pale_oak_slab[type=top]' if u else 'barrel[facing=south]').set(X + a, v + u + 1, Z - 3, 'orange_stained_glass' if (a + u) % 3 else 'red_stained_glass')
    k.set(X + 3, v, Z - 1, 'smoker[facing=west,lit=true]').set(X + 3, v, Z, 'cauldron').set(X + 3, v, Z + 1, 'smoker[facing=west,lit=true]').set(X - 3, v, Z, 'pale_oak_slab[type=top]').set(X - 3, v + 1, Z, 'orange_stained_glass').set(X - 3, v, Z + 1, 'pale_oak_slab[type=top]').set(X - 3, v + 1, Z + 1, 'candle[candles=3,lit=true]')
    k.set(X - 2, v, Z - 2, 'barrel[facing=up]').set(X - 2, v + 1, Z - 2, LAMP)
    return k


def orchard_yard(k, t, X, Z, S, f):
    # Stones from the south, the crates that have stood ready for four years, and a row of seedlings with their fruit on the other side of the soil.
    for x, z, r in ((X + 1, Z + 19, 1.6), (X - 1, Z + 23, 1.3), (X, Z + 29, 2.6)):
        k.pad(x, z, r, 0.3)
    k.lamp(X + 2, f + 1, Z + 29, h=3, post='pale_oak_fence', foot='cc:hung_brick')
    for a, b, n in ((5, 11, 1), (6, 11, 2), (7, 10, 1), (5, 12, 1)):
        for u in range(n):
            k.set(X + a, f + 1 + u, Z + b, 'composter')
    k.stand(X - 6, f + 1, Z + 11, yaw=200, look='mirrorplate')
    for i in range(6):
        for x, z in ((X - 11, Z - 5 + 2 * i), (X + 11, Z - 5 + 2 * i)):
            if k.get(x, f, z) in SOIL and k.empty(x, f + 1, z):
                k.set(x, f, z, 'moss_block').set(x, f + 1, z, 'pale_oak_sapling')
                if k.get(x, S, z) not in (None, 'air') and k.empty(x, S - 1, z):
                    n = 1 + i % 3
                    for u in range(1, n + 1):
                        k.set(x, S - u, z, 'cave_vines[age=25,berries=true]' if u == n else 'cave_vines_plant[berries=true]')
    return k


def deck(k, X, Z, y):
    """The boards round the leader, where the stair in it comes out."""
    for x in range(X - 8, X + 9):
        for z in range(Z - 8, Z + 9):
            d = math.hypot(x - X, z - Z)
            if d <= 7.2:
                for v in range(1, 5):
                    if d > 3.7 and k.get(x, y + v, z) not in (None, 'air') and not (k.get(x, y + v, z) in BARK and d > 5.8):
                        k.set(x, y + v, z, 'air')
                if d <= 6.4:
                    k.set(x, y, z, PALE)
    s.fence_round(k, X, Z, 6.3, y + 1, 'pale_oak_fence', LAMP, every=9, gaps=(HOUSE / TAU % 1.0,), wide=0.05)
    k.air(X + 2, y + 1, Z - 1, X + 4, y + 3, Z + 1)
    return k


# the Far Pane

SILVER = {'cc:silver_floor': 5, 'smooth_quartz': 2, 'iron_block': 1}
COATS = (COAT, {'yellow_terracotta': 1, 'yellow_concrete': 5}, COAT, SLATE, {'red_terracotta': 3, 'mangrove_planks': 1}, COAT, {'yellow_terracotta': 1, 'yellow_concrete': 5}, SLATE, COAT, {'gray_wool': 3, 'gray_concrete': 1},
         {'yellow_terracotta': 1, 'yellow_concrete': 5}, COAT)
# Whose hands they are: what they are made of and what the creases in them are.
PINK, TAN, UMBER, WOOL, RUBBER = (('white_terracotta', 'light_gray_terracotta'), ('terracotta', 'brown_terracotta'), ('brown_terracotta', 'black_terracotta'),
                                  ({'white_wool': 4, 'white_concrete': 1}, 'light_gray_wool'), ({'yellow_wool': 2, 'yellow_concrete': 1}, 'yellow_terracotta'))
HANDS = (PINK, TAN, WOOL, UMBER, PINK, WOOL, TAN, PINK, WOOL, UMBER, PINK, TAN)


def sweep(k, cx, cz, a0, a1, reach, y0, y1, wide, slab, rail, under=None, clear=3, lamp=None):
    """A stair of half steps that goes round something from the angle a0 to a1 in turns, from standing at y0 to standing at y1. reach(t) is how far from the middle it runs."""
    way, long = (1 if a1 > a0 else -1), abs(a1 - a0)
    far = max(reach(i / 20) for i in range(21)) + wide
    rails = []
    for x in range(math.floor(cx - far), math.ceil(cx + far) + 1):
        for z in range(math.floor(cz - far), math.ceil(cz + far) + 1):
            t = (((math.atan2(z - cz, x - cx) / TAU - a0) * way) % 1.0) / long
            if t > 1:
                continue
            w = abs(math.hypot(x - cx, z - cz) - reach(t))
            if w > wide / 2 + 1.05:
                continue
            h = round((y0 + t * (y1 - y0)) * 2) / 2
            y = math.ceil(h) - 1
            if w <= wide / 2:
                for j in range(1, clear + 2):
                    if k.get(x, y + j, z) not in (None, 'air'):
                        k.set(x, y + j, z, 'air')
                k.set(x, y, z, '%s[type=%s]' % (slab, 'bottom' if h != int(h) else 'top'))
                if under:
                    k.soft(x, y - 1, z, under)
            else:
                rails.append((x, y, z, t))
    for x, y, z, t in rails:
        if all(k.get(x, y + j, z) in (None, 'air') for j in (0, 1)):
            k.set(x, y, z, under or slab + '[type=top]').set(x, y + 1, z, rail)
            if lamp and (x * 5 + z * 3) % 17 == 0:
                k.soft(x, y + 2, z, lamp)
    return k


def raised(b, cx, cz, X, Z, coat, hand, tip, left, late):
    """A hand held up out of the water, sleeve and all, with its palm to the middle. tip is how far it leans in its wave, left which hand it is."""
    f, side = b.floor, -1 if left else 1
    P = s.space(cx - 12, b.level + 1, cz - 12, cx + 12, f + 33, cz + 12)
    folds = 0.4 * np.sin((P[1] - f) * 1.4 + np.arctan2(P[2] - cz, P[0] - cx) * 2)
    sleeve = s.lathe(P, (cx, f, cz), (cx, f + 10, cz), [(0, 4.4), (0.5, 3.8), (0.8, 3.9), (1, 4.3)]) + folds
    s.put(b, P, s.both(sleeve, f - P[1]), coat)
    s.put(b, P, s.drum(P, (cx, f + 8.6, cz), (cx, f + 11.4, cz), 4.4), lambda x, y, z: 'gold_block' if late and y - f == 9 else 'white_wool' if not late else 'white_concrete')
    yaw = math.degrees(math.atan2(Z - cz, X - cx))
    axes, base = s.basis(yaw, 0, tip), (cx, f + 11, cz)
    Q = s.turned(P, base, yaw=yaw, roll=tip)
    d = s.melt(s.box(Q, (0, 6.0, 0), (1.9, 4.4, 5.0), 1.5), s.limb(Q, (0, -1.0, 0), (0, 3.5, 0), 2.9, 2.8), 1.5)
    for o, long, w in ((-4.45, 7.6, -14), (-1.5, 10.2, -5), (1.5, 9.6, 5), (4.45, 6.8, 16)):
        o, w = o * side, math.radians(w * side)
        d = s.join(d, s.limb(Q, (0, 9.4, o * 0.97), (0.5, 10.0 + long * math.cos(w), o + long * math.sin(w)), 1.12, 0.95))
    thumb = s.bent(Q, [(0.2, 3.0, -3.4 * side), (0.9, 5.8, -7.0 * side), (1.0, 9.2, -8.6 * side)], 1.7, 1.05)
    flesh, crease = hand

    def paint(x, y, z):
        a, u, r = (sum((v - c) * n for v, c, n in zip((x, y, z), base, axis)) for axis in axes)
        r *= side
        if a > 1.0 and u < 10.5:
            line = min(abs(u - 8.4 + 0.10 * (r - 2) ** 2 * (r < 2)), abs(u - 6.4 - 0.12 * r), abs(math.hypot(u - 2.6, r + 4.6) - 4.2) if r > -4 and u > 2 else 9)
            if line < 0.5 and abs(r) < 4.8:
                return crease
        if a > 0.3 and u > 11 and abs((u - 10.5) % 3.6) < 0.8 and u < 17:
            return crease
        return flesh
    s.put(b, P, s.both(s.melt(d, thumb, 0.9), f + 10.5 - P[1]), paint)
    for u in (6, 4):
        b.set(cx + 4.4 * math.cos(math.radians(yaw)), f + u, cz + 4.4 * math.sin(math.radians(yaw)), 'gold_block')
    return b


def ripple(d):
    """What a floor is made of so far from the middle: rings, the way water has them when something fell into it."""
    v = (d - 14.6) % 4.3
    return 'smooth_quartz' if v < 1 else 'cc:silver_floor' if v < 3.3 else 'cc:still_slate'


def bowl(b, X, Z, late=False):
    """The floor and the four rows round it, with the ring they came in by under the last of them."""
    f = b.floor
    for x in range(X - 41, X + 42):
        for z in range(Z - 41, Z + 42):
            a, c = x - X, z - Z
            d = math.hypot(a, c)
            if d <= 14.5 or d > 39.9:
                continue
            gap = min(abs(a) if c < 0 else 99, abs(c)) <= 2
            bay = abs(a) <= 10 and c > 0 and c <= 34
            b.set(x, f, z, ripple(d) if d <= 27.2 or bay or gap else tiles()(x, 0, z))
            if d <= 27.2 or bay:
                continue
            if gap:
                if 35.2 < d:
                    b.set(x, f + 5, z, 'cc:silver_floor').set(x, f + 4, z, 'air' if d < 37.4 else BRICK)
                    b.fill(x, f + 1, z, x, f + 3, z, 'air')
                continue
            row = min(5, int((d - 27.2) / 2) + 1)
            edge = (d - 27.2) % 2 < 1 and row < 5 or 35.2 < d < 36.1
            for u in range(1, row + 1):
                inside = 33.6 <= d <= 37.4 and u <= row - 1 and u <= 4
                b.set(x, f + u, z, 'air' if inside else ('smooth_quartz' if edge else 'cc:silver_floor') if u == row else 'smooth_quartz' if edge and u == row - 1 and False else BRICK)
            if d > 38.4:
                b.set(x, f + 6, z, BRICK)
                if (math.atan2(c, a) / TAU * 72) % 2 < 1:
                    b.set(x, f + 7, z, 'cc:still_slate')
    return b


def pane(c):
    S = 70
    k = Pool(c.build('surface_far_pane', (103, S + 35, 103), 'the plaza of the far pane, where the crew stood in rows with a hand up, twelve hands as high as houses, and the thirteenth that holds the mirror from below'), S, grain=(3.2, 2.4))
    X, Z, f = 51, 51, S + 1
    t = k.twin()
    for b in (k, t):
        bowl(b, X, Z)
        for i in range(12):
            a = math.radians(15 + 30 * i)
            tip = (13 if i % 2 else -11) * (1 if b is k else -1)
            raised(b, round(X + 44 * math.cos(a)), round(Z + 44 * math.sin(a)), X, Z, COATS[i], HANDS[i] if b is k else WOOL, tip, i % 3 == 0, b is t)
    for x in range(X - 40, X + 41):
        for z in range(Z - 40, Z + 41):
            if 14.5 < math.hypot(x - X, z - Z) <= 39.9:
                k.set(x, S, z, 'cc:hung_brick')
    # Dry stones in the pool, and the one in the middle.
    for r, n in ((9, 24), (12, 24)):
        for i in range(n):
            x, z = polar(X, Z, i / n, r)
            k.set(x, S, z, 'smooth_quartz').set(x, f, z, 'smooth_quartz')
    k.disc(X, S, Z, 1.6, 'smooth_quartz').disc(X, f, Z, 1.6, 'smooth_quartz')
    the_mirror(k, X, Z, S, f)
    the_hall(k, X, Z, S, f)
    the_rows(k, t, X, Z, S, f)
    k.lair((X, f + 1, Z), (X, f + 1, Z + 31))
    k.settle(base=lambda x, z: 0 if math.hypot(x - X, z - Z - 32) < 9.5 else S - 54)


def the_mirror(k, X, Z, S, f):
    """The way down. It stands where the glass of a hand mirror would be, and whoever holds the mirror is under the water."""
    up = f + 5.2
    for x in range(X - 10, X + 11):
        for z in range(Z + 27, Z + 35):
            k.set(x, f, z, ripple(math.hypot(x - X, z - Z))).air(x, f + 1, z, x, f + 20, z)
    P = s.space(X - 13, S - 22, Z + 25, X + 13, f + 20, Z + 39)
    s.put(k, P, s.both(s.ball(P, (X, up, Z + 32), 8.4), np.abs(P[2] - Z - 32) - 0.4, f + 0.6 - P[1]), {'black_concrete': 4, 'tinted_glass': 1})
    s.put(k, P, s.both(s.ball(P, (X, up, Z + 33), 9.2), np.abs(P[2] - Z - 33) - 0.6, S - 4.5 - P[1]), SILVER)
    s.put(k, P, s.hoop(P, (X, up, Z + 31.4), (0, 0, 1), 9.0, 1.75), lambda x, y, z: 'gold_block' if (math.atan2(y - up, x - X) / TAU * 24) % 2 < 0.4 and z <= Z + 30 else SILVER)
    # A shell on top of it.
    for i in range(-4, 5):
        w = i * 0.3
        s.put(k, P, s.limb(P, (X, up + 9.6, Z + 31), (X + 4.6 * math.sin(w), up + 9.6 + 3.4 * math.cos(w), Z + 30.6), 0.7, 0.8), 'gold_block' if i % 2 else 'smooth_quartz')
    k.air(X - 6, f + 1, Z + 27, X + 6, f + 9, Z + 31)
    # The handle, and the hand it is in.
    s.put(k, P, s.lathe(P, (X, S - 4, Z + 31), (X, S - 21, Z + 31), [(0, 3.2), (0.12, 1.7), (0.5, 1.4), (0.9, 1.9), (1, 2.5)]), SILVER)
    m = S - 12.5
    P = s.space(X - 9, 0, Z + 23, X + 9, S - 5, Z + 41)
    fist = s.melt(s.egg(P, (X, m, Z + 32.8), (3.9, 4.6, 2.6)), s.limb(P, (X, m - 4, Z + 32.4), (X, m - 7, Z + 32), 2.6, 2.6), 1.6)
    for i in range(4):
        y = m + 3.6 - 2.15 * i
        fist = s.join(fist, s.bent(P, [(X + 3.4, y - 0.2, Z + 32), (X + 2.9, y, Z + 29.2), (X, y + 0.1, Z + 28.2), (X - 2.4, y, Z + 29.0)], 1.15, 1.0))
    fist = s.join(fist, s.bent(P, [(X - 3.0, m - 1.5, Z + 32.0), (X - 3.4, m + 2.2, Z + 30.2), (X - 1.9, m + 5.4, Z + 29.2)], 1.35, 1.05))
    s.put(k, P, fist, SKIN, soft=True)
    folds = 0.5 * np.sin(P[1] * 0.9 + np.arctan2(P[2] - Z - 32, P[0] - X) * 2) + 0.3 * s.noise(P, 5, 2)
    s.put(k, P, s.drum(P, (X, m - 9.6, Z + 32), (X, m - 6.6, Z + 32), 4.4), lambda x, y, z: 'gold_block' if y == round(m - 9) else 'white_concrete')
    sleeve = s.lathe(P, (X, m - 9, Z + 32), (X, 0, Z + 32), [(0, 4.3), (0.35, 5.0), (0.8, 5.6), (1, 6.4)]) + folds
    s.put(k, P, sleeve, COAT)
    for y in range(4, round(m - 9), 5):
        k.set(X + 5, y, Z + 28.6, 'gold_block')
    # Nobody is in it. A stair is.
    s.put(k, P, s.both(s.drum(P, (X, 0, Z + 32), (X, m - 6.8, Z + 32), 3.4)), 'air')
    for y in range(6, S - 28, 8):
        k.set(X + 3, y, Z + 32, LAMP).set(X + 3, y - 1, Z + 32, 'pale_oak_slab[type=top]')
    k.set(X, m - 7, Z + 34, HANG)
    # The slit of the sleeve, three buttons undone, and two holes the moths made.
    k.air(X - 1, 1, Z + 35, X + 1, 4, Z + 39).air(X, 5, Z + 35, X, 6, Z + 39)
    k.air(X - 8, 14, Z + 31, X - 3, 16, Z + 33).air(X + 3, 29, Z + 32, X + 8, 31, Z + 33)
    k.fill(X - 1, 0, Z + 34, X + 1, 0, Z + 40, 'cc:still_slate')
    return k


def the_hall(k, X, Z, S, f):
    y = S - 24
    for x in range(X - 24, X + 25):
        for z in range(Z - 24, Z + 25):
            d = math.hypot(x - X, z - Z)
            if d <= 21.4:
                k.set(x, y, z, 'cc:silver_floor' if d < 3 else 'cc:hung_brick' if d < 14.6 and (d % 4.3) > 1.2 else ripple(d) if d >= 14.6 else 'cc:still_slate')
                if d <= 20.6:
                    k.set(x, y - 1, z, 'cc:hung_brick')
                if d <= 14:
                    k.set(x, y - 2, z, 'cc:hung_brick')
                if d <= 7:
                    k.set(x, y - 3, z, 'cc:still_slate')
    # Pillars that stand, pillars that hang, and a light where they meet.
    for i in range(12):
        x, z = polar(X, Z, (i + 0.5) / 12, 19.4)
        k.fill(x, y + 1, z, x, y + 10, z, 'quartz_pillar[axis=y]').set(x, y + 11, z, 'chiseled_quartz_block').set(x, y + 12, z, 'sea_lantern').set(x, y + 13, z, 'chiseled_quartz_block').fill(x, y + 14, z, x, S - 2, z, 'quartz_pillar[axis=y]')
    s.fence_round(k, X, Z, 21.2, y + 1, 'iron_bars', None, gaps=(0.25, 0.10, 0.40), wide=0.028)
    # The two stairs, one round each side, up through the ring behind the rows.
    for a0, a1 in ((0.10, -0.17), (0.40, 0.67)):
        sweep(k, X, Z, a0, a1, lambda t: 22.8 if t < 0.45 else 22.8 + 12.7 * min(1.0, (t - 0.45) / 0.42), y + 1, f + 1, 3.0, 'smooth_quartz_slab', 'iron_bars', under='cc:hung_brick', lamp=None)
    # Across to the sleeve.
    k.air(X - 1, y + 1, Z + 21, X + 1, y + 4, Z + 29)
    k.fill(X - 1, y, Z + 21, X + 1, y, Z + 29, 'cc:silver_floor').fill(X - 2, y, Z + 22, X - 2, y, Z + 27, 'cc:hung_brick').fill(X + 2, y, Z + 22, X + 2, y, Z + 27, 'cc:hung_brick').fill(X - 2, y + 1, Z + 22, X - 2, y + 1, Z + 27, 'iron_bars').fill(X + 2, y + 1, Z + 22, X + 2, y + 1, Z + 27, 'iron_bars')
    k.disc(X, y, Z + 32, 3.4, tiles())
    winding(k, X, Z + 32, 1, y, 'pale_oak', 'stripped_pale_oak_log[axis=y]', turn=(4 - (2 * y - 1)) % 8)
    k.air(X, y + 2, Z + 32, X, y + 3, Z + 32)
    # The ring behind their rows is shut between the two stairs.
    for x in range(X - 38, X + 39):
        for z in range(Z - 38, Z):
            if 33.6 <= math.hypot(x - X, z - Z) <= 37.4 and abs(math.atan2(x - X, Z - z)) < 0.48:
                for v in range(S - 5, S):
                    if k.empty(x, v, z):
                        k.set(x, v, z, 'cc:hung_brick')
    return k


def facing(x, z, X, Z):
    """The yaw of somebody at x, z who looks at X, Z."""
    return round(math.degrees(math.atan2(x - X, Z - z))) % 360


def brolly(k, x, y, z, colour, h=3):
    """An umbrella that somebody stood up and left."""
    k.fill(x, y, z, x, y + h - 1, z, 'dark_oak_fence')
    for a in range(-2, 3):
        for b in range(-2, 3):
            if abs(a) + abs(b) <= 2 and max(abs(a), abs(b)) < 2 or abs(a) + abs(b) == 2 and 0 in (a, b):
                k.soft(x + a, y + h - (max(abs(a), abs(b)) > 1), z + b, colour)
    k.set(x, y + h, z, colour).soft(x, y + h + 1, z, 'dark_oak_fence')
    return k


def the_rows(k, t, X, Z, S, f):
    # The ways in, one from every side but the mirror's.
    for a in (0.0, 0.5, 0.75):
        ux, uz = round(math.cos(a * TAU)), round(math.sin(a * TAU))
        for r, w in ((45, 2.4), (49, 1.5)):
            k.pad(X + ux * r + (r == 49) * uz, Z + uz * r + (r == 49) * ux, w, 0.3)
        for r in range(40, 43):
            for w in range(-2, 3):
                k.set(X + ux * r + uz * w, f, Z + uz * r + ux * w, 'cc:silver_floor').set(X + ux * r + uz * w, S, Z + uz * r + ux * w, 'cc:hung_brick')
        for w in (-3, 3):
            x, z = X + ux * 40 + uz * w, Z + uz * 40 + ux * w
            k.fill(x, S, z, x, f + 6, z, 'quartz_pillar[axis=y]').set(x, f + 7, z, 'chiseled_quartz_block').set(x, f + 8, z, LAMP)
        for w in range(-2, 3):
            k.set(X + ux * 40 + uz * w, f + 5, Z + uz * 40 + ux * w, 'smooth_quartz').set(X + ux * 40 + uz * w, f + 6, Z + uz * 40 + ux * w, 'smooth_quartz_slab[type=bottom]')
        for r in (30, 34):
            for w in (-2, 2):
                k.set(X + ux * r + uz * w, f + 1, Z + uz * r + ux * w, 'quartz_pillar[axis=y]').set(X + ux * r + uz * w, f + 2, Z + uz * r + ux * w, LAMP)
    # The ring behind the rows: lamps, windows to the water, pegs and benches.
    for i in range(48):
        a = (i + 0.5) / 48
        x, z = polar(X, Z, a, 35.6)
        south = abs(x - X) <= 11 and z > Z
        for u in (3, 4):
            if i % 3 == 1 and k.empty(x, f + 1, z) and k.empty(x, f + u, z) and not k.empty(x, f + u + 1, z):
                k.set(x, f + u, z, HANG)
        if i % 4 in (1, 2) and not south:
            for r in (37.7, 38.5, 39.3, 40):
                q = polar(X, Z, a, r)
                k.air(q[0], f + 2, q[1], q[0], f + 3, q[1])
            q = polar(X, Z, a, 38.7)
            k.fill(q[0], f + 2, q[1], q[0], f + 3, q[1], 'glass')
    k.note(*spot(k, X, Z, 0.735, 37.2, f + 1), 'Order of Waving', '1. Find your row. 2. Put down your umbrella. 3. Raise the hand you do not write with. 4. Wave once. 5. Wait. 6. Write down how long.',
           'Post 1: a moment. Post 2: a moment. Here: he was first.', facing='south')
    for a, b in ((0.70, 'barrel[facing=up]'), (0.705, 'white_wool'), (0.80, 'barrel[facing=up]'), (0.55, 'barrel[facing=up]'), (0.56, 'barrel[facing=up]'), (0.93, 'barrel[facing=up]')):
        x, y, z = spot(k, X, Z, a, 37.0, f + 1)
        k.set(x, y, z, b)
    x, y, z = spot(k, X, Z, 0.44, 37.0, f + 1)
    k.loot(x, y, z, 'east', kind='barrel')
    # What they put down before they waved.
    for a, r, row, colour in ((0.03, 30.2, 2, 'red_wool'), (0.12, 32.2, 3, 'yellow_wool'), (0.36, 30.2, 2, 'white_wool'), (0.41, 34.2, 4, 'blue_wool'), (0.58, 32.2, 3, 'red_wool'), (0.66, 30.2, 2, 'yellow_wool'), (0.79, 34.2, 4, 'white_wool'),
                              (0.86, 30.2, 2, 'blue_wool'), (0.96, 34.2, 4, 'yellow_wool')):
        x, z = polar(X, Z, a, r)
        brolly(k, x, f + row + 1, z, colour)
    for a, r, row in ((0.08, 28.6, 1), (0.33, 32.6, 3), (0.62, 28.6, 1), (0.70, 32.6, 3), (0.9, 30.6, 2)):
        x, z = polar(X, Z, a, r)
        k.stand(x, f + row + 1, z, yaw=facing(x, z, X, Z), look='mirrorplate')
    # Three of the hands have a gallery round the wrist, with a stair along the wall to it.
    for i, way in ((1, 1), (6, -1), (9, 1)):
        a = (15 + 30 * i) / 360
        hx, hz = round(X + 44 * math.cos(a * TAU)), round(Z + 44 * math.sin(a * TAU))
        for x in range(hx - 8, hx + 9):
            for z in range(hz - 8, hz + 9):
                d, m = math.hypot(x - hx, z - hz), math.hypot(x - X, z - Z)
                if 3.4 < d <= 7.2 and m > 37.5 and 0 <= x < k.size[0] and 0 <= z < k.size[2]:
                    k.set(x, f + 11, z, PALE)
                    for v in (12, 13, 14):
                        if k.get(x, f + v, z) in ('gold_block',):
                            k.set(x, f + v, z, 'air')
                    if d > 6.2 or m <= 38.5:
                        k.soft(x, f + 12, z, 'pale_oak_fence')
        sweep(k, X, Z, a - way * 0.085, a - way * 0.014, lambda t: 38.6, f + 6, f + 12, 2.0, 'pale_oak_slab', 'pale_oak_fence', under='pale_oak_planks')
        x, z = round(hx + 5 * math.cos(a * TAU + 1.9 * way)), round(hz + 5 * math.sin(a * TAU + 1.9 * way))
        k.set(x, f + 12, z, 'barrel[facing=up]').set(x, f + 13, z, LAMP)
    # Under the water: the desk, the last entry and those who still stand in their rows.
    y = S - 23
    k.fill(X - 2, y, Z - 15, X + 2, y, Z - 15, 'dark_oak_slab[type=top]').set(X - 2, y + 1, Z - 15, LAMP).set(X + 1, y + 1, Z - 15, 'candle[candles=3,lit=true]').set(X, y, Z - 16, 'dark_oak_stairs[facing=north]')
    k.set(X + 3, y, Z - 15, 'barrel[facing=up]').set(X - 3, y, Z - 15, 'chiseled_bookshelf[facing=south]')
    k.note(X + 2, y, Z - 17, 'Last Entry', 'The one in the water has stopped copying us. Now we copy it. It is much better at it.',
           'If you can read this, wave to the glass. It will wave a moment after you. Do not wait for it.', facing='south')
    k.loot(X - 2, y, Z - 17, 'south')
    for i in range(12):
        if i in (3, 8):
            continue
        x, z = polar(X, Z, i / 12 + (0.02 if i % 2 else 0), 16.4 if i % 2 else 13.2)
        if k.empty(x, y, z):
            k.stand(x, y, z, yaw=facing(x, z, X, Z), look='mirrorplate')
    return k


def spot(k, X, Z, a, r, y):
    """The nearest free cell with a floor to a place on the ring."""
    x, z = polar(X, Z, a, r)
    best = min(((x + i, z + j) for i in range(-3, 4) for j in range(-3, 4) if k.empty(x + i, y, z + j) and k.get(x + i, y - 1, z + j) not in (None, 'air')), key=lambda q: abs(math.hypot(q[0] - X, q[1] - Z) - r) + 0.4 * math.hypot(q[0] - x, q[1] - z))
    return best[0], y, best[1]


# the Boots

RED = {'red_concrete': 6, 'red_terracotta': 1}
OIL = {'yellow_concrete': 6, 'yellow_terracotta': 1}
BOOT_Z = 11


def boot(b, x, floor, hollow):
    """A rubber boot with its toe to the south. x is the middle of it."""
    f = b.floor
    P = s.space(x - 8, f, 0, x + 8, f + 19, 30)
    z = BOOT_Z
    leg = s.lathe(P, (x, f, z), (x, f + 16, z), [(0, 4.9), (0.3, 4.8), (0.45, 4.7), (0.8, 5.3), (1, 5.6)])
    foot = s.limb(P, (x, f + 2.6, z - 0.6), (x, f + 2.4, z + 11.2), 4.7, 4.9)
    shape = s.both(s.melt(leg, foot, 3.0), f - P[1] - 0.5)
    sole = s.both(shape - 0.75, P[1] - f - 1.4)

    def paint(px, py, pz):
        u, w = py - f, math.atan2(pz - z, px - x)
        if u >= 15 or u == 13:
            return 'red_terracotta'
        # a shine on the side the light comes from
        if 3 < u < 13 and abs(w + 0.55) < 0.17 or u in (5, 6) and pz > z + 8 and px < x - 1:
            return 'pink_concrete' if (u + pz) % 3 else 'white_concrete'
        return RED
    s.put(b, P, shape, paint)
    s.put(b, P, sole, lambda px, py, pz: 'black_concrete' if (px + pz) % 3 else 'polished_blackstone')
    s.put(b, P, s.both(sole, np.abs(P[2] - z - 4.8) - 1.1, P[1] - f - 0.4), 'air')
    s.put(b, P, s.both(leg - 0.7, f + 14.5 - P[1], P[1] - f - 16.4), 'red_terracotta')
    b.fill(x - 1, f + 14, z - 7, x + 1, f + 14, z - 7, 'red_terracotta').fill(x - 1, f + 17, z - 6, x + 1, f + 17, z - 6, 'red_terracotta')
    if hollow:
        s.put(b, P, s.both(s.melt(leg, foot, 3.0) + 1.5, f + 0.5 - P[1]), 'air')
        s.put(b, P, s.both(leg + 1.5, f + 0.5 - P[1]), 'air')
        s.put(b, P, s.both(s.join(leg, foot) + 0.9, np.abs(P[1] - f) - 0.4), tiles())
    return b


def child(t, X, f):
    """She bends over the puddle with her hands where she put them down, and looks at whoever looks in."""
    P = s.space(0, f, 0, t.size[0] - 1, f + 47, t.size[2] - 1)
    z0, top = 37, f + 33

    def at(x, u, z):
        return X + x, f + u, z
    # Striped tights, down into the boots.
    for m in (-1, 1):
        leg = s.bent(P, [at(m * 5, 27, 9), at(m * 6.8, 20.5, 17.5), at(m * 7, 13.5, BOOT_Z), at(m * 7, 9, BOOT_Z)], 4.0, 3.7, 1.0)
        s.put(t, P, leg, lambda x, y, z: 'white_wool' if (y - f) % 4 < 2 else 'light_blue_wool', soft=True)
    # The coat, the collar and the arms.
    coat = s.melt(s.egg(P, at(0, 30.5, 9), (10.0, 7.0, 8.5)), s.egg(P, at(0, 35, 19), (10.6, 7.6, 10.5)), 3.0)
    coat = s.melt(coat, s.lathe(P, at(0, 31, 8), at(0, 22.5, 11), [(0, 9.0), (1, 11.5)]), 2.0)
    coat = s.cut(coat, s.lathe(P, at(0, 28, 9), at(0, 21, 11.4), [(0, 7.4), (1, 10.4)]))
    left = s.bent(P, [at(-9, 37, 22), at(-14.5, 28, 16), at(-9.5, 21.5, 18.5)], 3.6, 3.0, 1.2)
    right = s.bent(P, [at(9, 37, 23), at(17, 24, 30), at(13.6, 11, 39)], 3.6, 3.0, 1.2)
    s.put(t, P, s.join(s.melt(coat, left, 1.2), right), lambda x, y, z: 'yellow_terracotta' if z < 5 and abs(x - X) < 1 or y - f == 23 else OIL)
    # The hand on the knee, and the finger on the water.
    s.put(t, P, s.join(s.egg(P, at(-8.0, 21.0, 20.4), (3.2, 1.9, 3.0)), *[s.limb(P, at(-10 + 1.9 * i, 20.6, 21.5), at(-10.4 + 1.9 * i, 18.6, 25), 0.95, 0.85) for i in range(4)]), 'white_terracotta')
    hand = s.join(s.egg(P, at(13.0, 7.4, 41.2), (3.1, 3.1, 2.9)), s.limb(P, at(12.0, 6.0, 42), at(11.0, -0.4, 43), 1.15, 1.0), s.bent(P, [at(15, 6.5, 41.6), at(15.6, 3.8, 42.6), at(14.4, 3.4, 41.0)], 1.05, 0.95),
                  s.bent(P, [at(13.6, 5.8, 43.6), at(14.0, 3.0, 43.9), at(13.2, 3.4, 42.0)], 1.05, 0.95), s.limb(P, at(10.6, 7.6, 39.8), at(9.6, 4.8, 40.6), 1.15, 0.95))
    s.put(t, P, hand, 'white_terracotta', soft=True)
    # The hat: a brim one can walk on, and the crown under it.
    s.put(t, P, s.both(s.drum(P, at(0, 34, z0), at(0, 35.4, z0), 14.2), s.egg(P, at(0, 34.5, z0), (14.6, 3, 13.6))), OIL)
    s.put(t, P, s.both(s.egg(P, at(0, 35, z0), (10.2, 10.2, 10.6)), f + 34 - P[1]), lambda x, y, z: 'yellow_terracotta' if (round(math.atan2(z - z0, x - X) / TAU * 16) % 4 == 0 and y > f + 36) or y == f + 37 else OIL)
    # The face.
    face = s.egg(P, (X, top, z0), (8.7, 8.2, 9.1))

    def skin(x, y, z):
        p, q = x - X, z - z0
        for m in (-1, 1):
            e = math.hypot((p - m * 3.5) / 1.0, (q - 1.2) / 1.15)
            if e < 1.3:
                return 'sea_lantern' if abs(p - m * 3.5 + 0.5) < 0.1 and q == 2 else 'black_concrete' if e < 0.8 else 'blue_concrete'
            if e < 2.35:
                return 'white_concrete'
            if abs(q - 4.6 + 0.12 * (p - m * 3.5) ** 2) < 0.5 and abs(p - m * 3.5) < 2.4:
                return 'orange_terracotta'
            if math.hypot(p - m * 6.0, q + 2.4) < 1.5:
                return 'pink_terracotta' if (x + z) % 2 else 'white_terracotta'
        if abs(p) < 3.2 and -5.8 < q + 0.16 * p * p * -1 < -3.4:
            v = q - 0.16 * p * p
            return 'white_concrete' if v > -4.4 and p != 1 else 'red_terracotta' if v < -5.0 else 'black_concrete'
        if abs(p) in (2, 4) and -2.2 < q < -0.8 and (x + z) % 2:
            return 'terracotta'
        if q > 5.6 + 0.8 * math.sin(p * 1.9):
            return 'orange_terracotta' if (x * 3 + z) % 5 else 'orange_wool'
        return 'white_terracotta'
    s.put(t, P, s.both(face, P[1] - f - 34.4), skin)
    s.put(t, P, s.egg(P, (X, top - 8.4, z0 - 1.2), (1.5, 1.4, 1.4)), {'white_terracotta': 2, 'pink_terracotta': 1})
    # Plaits.
    for m in (-1, 1):
        for i in range(6):
            s.put(t, P, s.ball(P, at(m * (8.6 + 0.5 * i), 33.4 - 1.7 * i, z0 - 4.6 - 0.7 * i), 1.5 if i < 5 else 1.1), 'orange_terracotta' if i % 2 else 'orange_wool', soft=True)
        s.put(t, P, s.ball(P, at(m * 11.4, 24.6, z0 - 8.2), 1.0), 'red_wool')
    return t


def boots(c):
    S = 48
    k = Pool(c.build('surface_boots', (47, S + 28, 54), 'the lodging, two rubber boots as big as houses with nobody in them, and the child who stands in them on the other side'), S, grain=(3.0, 3.0))
    X, f = 23, S + 1
    t = k.twin()
    for m in (-1, 1):
        boot(t, X + 7 * m, f, False)
    child(t, X, f)
    for m in (-1, 1):
        boot(k, X + 7 * m, f, True)
    # Under the arch of a sole the water comes in.
    for p in [p for p, role in k.b.grid.items() if role == 'air' and p[1] == f]:
        del k.b.grid[p]
    boots_inside(k, X, S, f)
    k.settle()


def sock(k, x, y, z, way=1):
    """One of her socks on the line, five high."""
    for u in range(6):
        for a in ((0, 1) if u < 4 else (0, 1, 2) if u == 4 else (0, 1, 2)):
            k.set(x + a * way, y - u, z, 'white_wool' if u % 2 == 0 else 'light_blue_wool')
    return k


def boots_inside(k, X, S, f):
    one, two, z = X - 7, X + 7, BOOT_Z
    # The hole that a toe wore in the left one is the front door, and the two have side doors to each other.
    k.pad(one, z + 19, 3.4, 0.5)
    for a in range(-2, 3):
        for u in range(1, 5):
            if abs(a) < 2 and u < 4 or a == 0 or a == 2 and u == 2:
                k.air(one + a, f + u, z + 12, one + a, f + u, z + 17)
    k.fill(one - 1, f, z + 13, one + 1, f, z + 17, tiles())
    for x in range(one + 3, two - 2):
        for v in range(z + 4, z + 9):
            k.soft(x, f, v, 'pale_oak_planks').soft(x, S, v, BRICK)
    for v in (z + 5, z + 6):
        k.air(one + 3, f + 1, v, two - 3, f + 3, v)
    k.set(X, f + 1, z + 8, 'pale_oak_fence').set(X, f + 2, z + 8, LAMP).set(X, f + 1, z + 4, 'barrel[facing=up]')
    for x, way in ((one, 'east'), (two, 'west')):
        for y in (f + 5, f + 10):
            k.disc(x, y, z, 3.9, PALE)
        k.disc(x, f + 15, z, 4.9, PALE)
        for a in range(-5, 6):
            for b in range(-5, 6):
                if math.hypot(a, b) <= 4.6:
                    k.air(x + a, f + 16, z + b, x + a, f + 18, z + b)
        winding(k, x, z, f + 1, f + 15, 'pale_oak', 'stripped_pale_oak_log[axis=y]', turn=3 if x == one else 7)
    k.air(one + 4, f + 16, z - 1, two - 4, f + 18, z + 1).fill(one + 4, f + 15, z - 1, two - 4, f + 15, z + 1, PALE).fill(one + 6, f + 15, z - 2, two - 6, f + 15, z + 2, PALE)
    k.set(X - 1, f + 16, z - 2, 'pale_oak_fence').set(X, f + 16, z - 2, 'pale_oak_fence').set(X + 1, f + 16, z - 2, 'pale_oak_fence').set(X - 1, f + 16, z + 2, 'pale_oak_fence').set(X, f + 16, z + 2, 'pale_oak_fence').set(X + 1, f + 16, z + 2, 'pale_oak_fence')
    # A line with her socks on it.
    for x in (one - 4, two + 4):
        k.fill(x, f + 16, z, x, f + 24, z, 'stripped_pale_oak_log[axis=y]').set(x, f + 25, z, LAMP)
    k.fill(one - 3, f + 24, z, two + 3, f + 24, z, 'iron_chain[axis=x]')
    sock(k, one, f + 23, z).set(one, f + 23, z, 'white_wool')
    sock(k, X - 1, f + 23, z)
    sock(k, two - 1, f + 23, z)
    # Patches, each with a window in it.
    for x, face in ((two, 1), (one, -1)):
        for u in range(6, 11):
            for b in range(-3, 4):
                for a in range(7, 2, -1):
                    if k.get(x + a * face, f + u, z + b) not in (None, 'air'):
                        edge = u in (6, 10) or abs(b) == 3
                        k.set(x + a * face, f + u, z + b, ('black_concrete' if (u + b) % 2 == 0 else 'yellow_concrete') if edge else LIT if abs(b) < 2 and u in (7, 8, 9) else 'yellow_concrete')
                        break
    # The left one: the kitchen in the foot, the stores over the heel, the desk over that.
    g = f + 1
    k.set(one - 3, g, z + 6, 'smoker[facing=east,lit=true]').set(one - 3, g, z + 7, 'cauldron').set(one - 3, g, z + 8, 'barrel[facing=up]').set(one - 3, g + 1, z + 8, 'decorated_pot')
    k.fill(one + 2, g, z + 8, one + 2, g, z + 10, 'pale_oak_slab[type=top]').set(one + 2, g + 1, z + 8, 'cake').set(one + 2, g + 1, z + 10, 'candle[candles=3,lit=true]').set(one + 3, g, z + 9, 'pale_oak_stairs[facing=east]').set(one + 2, g, z + 11, 'pale_oak_stairs[facing=south]')
    k.set(one - 3, g, z + 10, 'barrel[facing=up]').set(one - 3, g + 1, z + 10, LAMP)
    k.note(one - 2, g, z + 11, 'House Rules', '1. No boots in the boots. 2. Wipe your feet. 3. Do not wave at her after lights out. She waves back and the whole house goes with it.', facing='east')
    k.set(one - 3, f + 6, z + 1, 'barrel[facing=up]').set(one - 3, f + 6, z, 'barrel[facing=east]').set(one - 3, f + 7, z, 'barrel[facing=east]').set(one, f + 6, z + 3, 'barrel[facing=up]').set(one + 1, f + 6, z + 3, 'decorated_pot').set(one, f + 7, z + 3, LAMP)
    k.fill(one - 1, f + 11, z - 3, one + 1, f + 11, z - 3, 'pale_oak_slab[type=top]').set(one - 1, f + 12, z - 3, 'candle[candles=3,lit=true]').set(one + 1, f + 12, z - 3, 'flower_pot').set(one + 3, f + 11, z, 'chiseled_bookshelf[facing=west]').set(one + 3, f + 12, z, 'chiseled_bookshelf[facing=west]').set(one, f + 11, z + 3, 'barrel[facing=up]').set(one, f + 12, z + 3, LAMP)
    # The right one: patches are cut in the foot, and everybody sleeps in the leg.
    k.set(two + 3, g, z + 6, 'smithing_table').set(two + 3, g, z + 7, 'grindstone[face=floor,facing=west]').set(two + 3, g, z + 8, 'red_wool').set(two + 3, g, z + 9, 'red_wool').set(two + 3, g + 1, z + 8, 'yellow_wool').set(two - 3, g, z + 9, 'barrel[facing=up]').set(two - 3, g + 1, z + 9, LAMP)
    k.set(two - 2, g, z + 11, 'cauldron').set(two + 1, g, z + 12, 'slime_block').set(two, g, z + 12, 'barrel[facing=up]').set(two - 3, g, z + 8, 'loom[facing=east]')
    for y in (f + 6, f + 11):
        k.bed(two - 1, y, z - 3, 'east', 'red' if y < f + 8 else 'yellow').bed(two + 3, y, z, 'south', 'white')
        k.set(two - 3, y, z + 1, 'barrel[facing=up]').set(two - 3, y + 1, z + 1, LAMP)
    k.loot(two, f + 11, z + 3, 'north')
    # On the rims: a chair each, so that one can sit and look down at her.
    k.chair(one, f + 16, z + 4, 'north', 'pale_oak_stairs').chair(two, f + 16, z + 4, 'north', 'pale_oak_stairs').set(two + 1, f + 16, z + 4, 'barrel[facing=up]').set(two + 1, f + 17, z + 4, 'candle[candles=2,lit=true]')
    # The place where her finger is, with its rings.
    a, b = X + 11, 43
    for r, gap in ((2.6, 9), (5.2, 5), (8.0, 4)):
        for i, (x, v) in enumerate(s.circle(a, b, r)):
            if 0 <= x < k.size[0] and 0 <= v < k.size[2] and i % gap:
                k.set(x, S, v, 'white_stained_glass')
    k.pad(X - 4, z + 23, 1.5, 0.2).pad(X, z + 27, 1.3, 0.2).pad(X + 3, z + 32, 2.8, 0.3)
    x, v = X + 3, z + 32
    k.chair(x, f + 1, v, 'west', 'pale_oak_stairs').set(x - 1, f + 1, v + 1, 'barrel[facing=up]').set(x - 1, f + 2, v + 1, LAMP)
    k.note(x + 1, f + 1, v - 2, 'She Points', 'She put one finger on the water on the second day. It went out in rings and they have not stopped.',
           'Odell put his own on it from this side. He says it is cold, and that she was looking at him and not at his finger.', facing='south')
    # Down to her: a stair on chains from a dry stone to the brim of the hat.
    a, b, y = 5, 37, 2 * S - (f + 34)
    k.pad(a, b, 3.4, 0.2)
    k.disc(a, y, b, 3.5, PALE).disc(a, y - 1, b, 2.4, 'stripped_pale_oak_wood').fill(a + 3, y, b - 1, a + 5, y, b + 1, PALE)
    for i in (-2, 2):
        for j in (-2, 2):
            k.fill(a + i, y + 1, b + j, a + i, S - 1, b + j, CHAIN)
    winding(k, a, b, y + 1, f, 'pale_oak', 'stripped_pale_oak_log[axis=y]', turn=0)
    s.fence_round(k, a, b, 3.4, y + 1, 'pale_oak_fence', LAMP, every=5, gaps=(0.0,), wide=0.09)
    i = 2 * (f - y - 1) + 1
    for q, (p, r) in enumerate(((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))):
        if (q - i) % 8 not in (0, 1, 7):
            k.soft(a + 2 * p, f + 1, b + 2 * r, 'pale_oak_fence')
    k.lamp(a - 3, f + 1, b, h=2, post='pale_oak_fence', foot='cc:hung_brick')
    # Somebody has come to draw her.
    v, w = y + 1, 37
    k.fill(X + 11, v, w - 1, X + 11, v + 2, w - 1, 'pale_oak_fence').fill(X + 11, v, w + 1, X + 11, v + 2, w + 1, 'pale_oak_fence')
    for q in (-1, 0, 1):
        k.set(X + 11, v + 1, w + q, 'white_wool').set(X + 11, v + 2, w + q, 'white_wool')
    k.set(X + 11, v + 2, w, 'white_terracotta').set(X + 12, v, w + 3, 'pale_oak_stairs[facing=east]').set(X + 11, v, w + 5, 'barrel[facing=up]').set(X + 11, v + 1, w + 5, 'yellow_carpet').set(X + 10, v, w + 6, 'cauldron')
    k.loot(X + 12, v, w - 4, 'west', kind='barrel')
    k.note(X + 11, v, w - 6, 'Portrait, sitting 9', 'She holds very still. She is better at it than Fitch.', 'She blinked on Thursday. I have to do the eyes again.', facing='west')
    k.stand(X + 10, v, w + 2, yaw=90, look='mirrorplate')
    for q in (0.12, 0.38, 0.62, 0.88):
        x, b = polar(X, 37, q, 13.0)
        if k.empty(x, v, b):
            k.set(x, v, b, 'pale_oak_fence').set(x, v + 1, b, LAMP)
    return k


def draw(c):
    waving(c)
    counting(c)
    orchard(c)
    pane(c)
    boots(c)
