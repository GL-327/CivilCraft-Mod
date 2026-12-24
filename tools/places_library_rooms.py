"""The reading rooms behind the doors of the great hall of The Library (D11), the garden courts between them and the lighthouse, which is the thirtieth room.

They are one family from outside: white piers on a sandstone plinth, roofs of sea green tile and a label as big as a door hung over the way in, because everything here is
shelved and everything that is shelved has a label. Behind that no two are alike.

A room is 64 wide and 40 deep. Its side at z 39 leans on the hall, whose doorway is x 29 to 35 and nine high, and its side at z 0 looks at the sea.
"""

import math

from craft import BACK, DIRS, LEFT, RIGHT, Craft, kin

TAU = math.tau
ASH, HOLE, ROLL, BALE = 'cc:library_ashlar', 'cc:library_pigeonhole', 'cc:library_scrolls', 'cc:library_papyrus'
WHITE, PIER, CARVED = 'smooth_quartz', 'quartz_pillar[axis=y]', 'chiseled_quartz_block'
SAND, CUT, FIGURED = 'smooth_sandstone', 'cut_sandstone', 'chiseled_sandstone'
TILE = 'waxed_oxidized_cut_copper'
SHADE = 'waxed_oxidized_copper_trapdoor[facing=north,half=bottom,open=false]'
OPEN, SHUT = 'white_carpet', 'white_candle[candles=%d,lit=false]'
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def half(v):
    return math.floor(v * 2 + 0.5) / 2


class Room(Craft):
    """The mason's kit with what these rooms have in common."""

    # plans of any shape

    def plan(self, inside):
        return {(x, z) for x in range(self.size[0]) for z in range(self.size[2]) if inside(x, z)}

    def rim(self, plan):
        """The cells of a plan its wall stands on."""
        return {(x, z) for x, z in plan if any((x + a, z + b) not in plan for a, b in N8)}

    def skirt(self, plan):
        """The cells right outside a plan."""
        return {(x + a, z + b) for x, z in plan for a, b in N8} - plan

    def looks(self, plan, x, z):
        """The way the wall next to a cell outside the plan looks."""
        dx = sum(-a for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if (x + a, z + b) in plan)
        dz = sum(-b for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if (x + a, z + b) in plan)
        return ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else 'south' if dz > 0 else 'north'

    def band(self, plan, y, block, keep=None):
        """A course round a plan, one block out. {in} and {out} in the block are the ways in and out of the wall behind it."""
        for x, z in self.skirt(plan):
            if keep is None or keep(x, z):
                out = self.looks(plan, x, z)
                self.set(x, y(x, z) if callable(y) else y, z, block.replace('{in}', BACK[out]).replace('{out}', out))
        return self

    def dress(self, plan, h, piers, gap=None, wall=ASH, joined=(), slim=None):
        """What makes a building one of the family: the wall of a plan h high, a plinth, a cornice and a white pier at every cell of piers, which lie one out. h may be a
        function of x and z. gap(x, z) keeps the plinth out of a doorway, joined is a plan it grows out of and slim(x, z) says which piers have no white shoulders."""
        tall = h if callable(h) else lambda x, z: h
        both = plan | set(joined)
        rim, skirt = self.rim(both) & plan, self.skirt(both)
        near = lambda x, z: any((x + a, z + b) in plan for a, b in N8)  # noqa: E731
        for x, z in rim:
            self.fill(x, 1, z, x, tall(x, z), z, wall).set(x, 1, z, FIGURED).set(x, tall(x, z), z, CUT)
        clear = lambda x, z: near(x, z) and not (gap and gap(x, z))  # noqa: E731
        self.band(both, 1, CUT, clear).band(both, 2, 'smooth_sandstone_stairs[facing={in},half=bottom]', clear)
        self.band(both, h, 'smooth_quartz_stairs[facing={in},half=top]', near)
        for x, z in piers:
            h = tall(x, z)
            if (x, z) not in skirt or gap and gap(x, z):
                continue
            self.set(x, 1, z, CARVED).set(x, 2, z, CARVED).fill(x, 3, z, x, h - 1, z, PIER).set(x, h - 1, z, CARVED).set(x, h, z, WHITE)
            for a, b in N4 if slim and slim(x, z) else N8:
                if (x + a, z + b) in rim:
                    self.fill(x + a, 2, z + b, x + a, h - 1, z + b, WHITE)
        return self

    def pier_ring(self, plan, cx, cz, every, start):
        """Cells for piers about every so many blocks round any plan its middle can see all of. start is where the first two stand, as a spot between them."""
        edge = [(x, z) for x, z in self.skirt(plan) if any((x + a, z + b) in plan for a, b in N4)]
        turn0 = math.atan2(start[1] - cz, start[0] - cx)
        edge.sort(key=lambda p: (math.atan2(p[1] - cz, p[0] - cx) - turn0) % TAU)
        run, far = [0.0], 0.0
        for p, q in zip(edge, edge[1:] + edge[:1]):
            far += math.hypot(p[0] - q[0], p[1] - q[1])
            run.append(far)
        n = max(3, round(far / every))
        return [edge[min(range(len(edge)), key=lambda i: abs(run[i] - far * (j + 0.5) / n))] for j in range(n)]

    def layers(self, plan, n):
        """The plan peeled n times: a list of rings from the wall inwards, and what is left."""
        out = []
        for _ in range(n):
            ring = self.rim(plan)
            out.append(ring)
            plan = plan - ring
        return out, plan

    def round_piers(self, plan, cx, cz, r, n, turn=0.5):
        """n cells for piers round a round plan."""
        out = []
        for i in range(n):
            a = (i + turn) / n * TAU
            px, pz = cx + math.cos(a) * r, cz + math.sin(a) * r
            out.append(min(self.skirt(plan), key=lambda p: math.hypot(p[0] - px, p[1] - pz)))
        return out

    def chair_at(self, x, y, z, to, stairs='birch_stairs'):
        """A chair that looks at a spot (x, z)."""
        dx, dz = to[0] - x, to[1] - z
        way = ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else 'south' if dz > 0 else 'north'
        return self.chair(x, y, z, way, stairs)

    def bed_of(self, cells, plants, share=0.8, kerb=CUT, soil='grass_block', y=1):
        """A raised bed: soil in a kerb with things growing in it. cells is a plan and its rim is the kerb."""
        cells = set(cells)
        rim = {(x, z) for x, z in cells if any((x + a, z + b) not in cells for a, b in N4)}
        for x, z in cells:
            self.set(x, y, z, kerb if (x, z) in rim else soil)
            if (x, z) not in rim and self.rng.random() < share:
                self.grow(x, y + 1, z, plants if isinstance(plants, str) else self.rng.choice(plants))
        return self

    def grow(self, x, y, z, what):
        """A plant, with its upper half when it has one."""
        if what in ('large_fern', 'tall_grass', 'lilac', 'sunflower', 'rose_bush', 'peony', 'pitcher_plant'):
            return self.set(x, y, z, what + '[half=lower]').set(x, y + 1, z, what + '[half=upper]')
        return self.set(x, y, z, what)

    def plate(self, x, y, z, way='north', on='floor'):
        """A name plate that looks along way, on its own peg or on a wall."""
        return self.set(x, y, z, 'birch_wall_sign[facing=%s]' % way if on == 'wall' else 'birch_sign[rotation=%d]' % {'south': 0, 'west': 4, 'north': 8, 'east': 12}[way])

    def cover(self, top, tile=TILE, lining=None, riser=None, steep=1.6, drop=None, hide=False):
        """A roof laid over a height for every column. top(x, z) is how high its upper face lies in blocks, or None where there is none. Half blocks are slabs, a slope of
        about one in one is stairs and a steep place is closed down to its lower neighbour, with riser(x, y, z) where one is given. lining hangs under it. tile may be a
        function too, and where it says glass there is no lining. drop(x, z) is how far down the outer edge is closed. With hide the lining
        goes down as far as the roof next to it, so nobody inside sees the back of a tile. self.under holds the lowest free cell under every column."""
        pick = tile if callable(tile) else lambda x, y, z: tile
        inner = lining if callable(lining) else lambda x, y, z: lining
        at, feet, self.under = {}, {}, {}
        for x in range(self.size[0]):
            for z in range(self.size[2]):
                h = top(x, z)
                if h is not None:
                    at[(x, z)] = half(h)
        for (x, z), h in at.items():
            near = {d: at.get((x + a, z + b)) for d, (a, b) in DIRS.items()}
            low = min([v for v in near.values() if v is not None] or [h])
            if drop and None in near.values():
                low = min(low, drop(x, z))
            y = math.ceil(h) - 1
            kind = pick(x, y, z)
            up = [d for d in DIRS if near[d] is not None and near[BACK[d]] is not None and near[d] - h >= 0.75 and h - near[BACK[d]] >= 0.75]
            edge = [d for d in DIRS if near[BACK[d]] is None and near[d] is not None and near[d] - h >= 0.75]
            if kind == 'glass':
                self.set(x, y, z, kind)
            elif up or edge:
                self.set(x, y, z, '%s_stairs[facing=%s,half=bottom]' % (kind, (up or edge)[0]))
            else:
                self.set(x, y, z, kind if h == y + 1 else kind + '_slab[type=bottom]')
            foot = min(y, math.ceil(low) - 1, y - (h != y + 1))
            self.under[(x, z)] = foot - 1
            for j in range(foot, y):
                tall = riser and h - low >= steep
                self.set(x, j, z, riser(x, j, z) if tall and j > foot else inner(x, j, z) if lining and tall else pick(x, j, z))
            if lining and kind != 'glass' and None not in near.values():
                self.set(x, foot - 1, z, inner(x, foot - 1, z))
            feet[(x, z)] = (foot, kind)
        if hide:
            for (x, z), (foot, kind) in feet.items():
                low = min([foot - 1] + [feet[(x + a, z + b)][0] for a, b in N4 if (x + a, z + b) in feet])
                self.under[(x, z)] = low - 1
                for j in range(low, foot):
                    if self.empty(x, j, z):
                        self.set(x, j, z, kind if kind == 'glass' else inner(x, j, z))
        return at

    def state(self, x, y, z):
        """The block at a place with its states, without its minecraft: or empty."""
        role = self.b.grid.get((x, y, z))
        return '' if role in (None, 'air') else self.b.palette[role].split(':', 1)[-1]

    def lean(self, deep=1):
        """Closes the slit between the back of a room and the wall of the hall it leans on. deep is how many blocks before z 39 its back wall may stand. Walls go on in stone, roofs and
        windows as they are."""
        trim = ('smooth_sandstone_stairs', 'smooth_sandstone_slab', 'smooth_quartz_stairs') + (('cut_sandstone',) if deep > 1 else ())
        for x in range(self.size[0]):
            for y in range(1, self.size[1]):
                z = next((z for z in range(38, 38 - deep, -1) if self.state(x, y, z) and not (deep > 1 and self.state(x, y, z).startswith(trim))), None)
                if z is None or 29 <= x <= 35 and y <= 9:
                    continue
                b = self.state(x, y, z)
                roof = b.startswith(TILE) or 'glass' in b
                if not roof and any(w in b for w in ('sign', 'ladder', 'lantern', 'button', 'carpet', 'chain', 'candle', 'pot', 'rod', 'fern', 'trapdoor', 'fence')):
                    continue
                for j in range(z + 1, 40):
                    if self.empty(x, y, j) or self.state(x, y, j).startswith(trim):
                        self.set(x, y, j, b if roof else ASH)
        return self

    def settle(self):
        """Makes sure that what grows and hangs here is still there after the game has looked at it: canes only beside water, creepers from wood and not from leaves, mushrooms on podzol,
        no upper half of a flower without its lower half and nothing green on stone."""
        for x in range(self.size[0]):
            for z in range(self.size[2]):
                for y in range(1, self.size[1] - 1):
                    name = self.state(x, y, z)
                    if not name:
                        continue
                    low, high = self.state(x, y - 1, z) or 'air', self.state(x, y + 1, z) or 'air'
                    if name == 'sugar_cane' and not low.startswith('sugar_cane'):
                        if not any(self.state(x + i, y - 1, z + j).startswith(('water', 'seagrass')) for i, j in N4):
                            for j in range(y, y + 5):
                                if self.state(x, j, z).startswith('sugar_cane'):
                                    self.set(x, j, z, 'air')
                    elif name == 'lantern[hanging=true]' and high.endswith('_slab[type=top]'):
                        self.set(x, y + 1, z, high.replace('type=top', 'type=double'))
                    elif name.startswith('cave_vines') and 'leaves' in high:
                        self.set(x, y + 1, z, 'jungle_wood')
                    elif name in ('red_mushroom', 'brown_mushroom') and low in ('moss_block', 'grass_block'):
                        self.set(x, y - 1, z, 'podzol')
                    elif 'half=upper' in name and 'half=lower' not in low and not name.split('[')[0].endswith(('door', 'stairs', 'slab')):
                        self.set(x, y, z, 'air')
                    elif name.split('[')[0] in ('fern', 'large_fern', 'short_grass', 'azalea', 'flowering_azalea') and low.split('[')[0].endswith(('slab', 'log', 'sandstone', 'quartz')) and 'half=upper' not in name:
                        self.set(x, y, z, 'potted_fern' if 'fern' in name and not low.endswith('sandstone') else 'air')
        return self

    def hang(self, x, z, y=1, drop=7):
        """A lantern under whatever is over a spot on the floor, on a chain when that is high up. Where nobody could walk under it the light is let into the ceiling."""
        top = next((j for j in range(y + 2, self.size[1]) if not self.empty(x, j, z)), 0)
        if not top or not self.empty(x, y, z):
            return self
        if top - y < 3:
            return self.set(x, top, z, 'ochre_froglight') if 'planks' in self.get(x, top, z) or 'log' in self.get(x, top, z) else self
        low = min(top - 1, y + drop)
        for j in range(low + 1, top):
            self.set(x, j, z, 'iron_chain[axis=y]')
        return self.set(x, low, z, 'lantern[hanging=true]')

    # what stands in a library

    def roll(self, y=0):
        """What lies in a pigeonhole."""
        t = self.rng.random()
        return ROLL if t < 0.86 else BALE if t < 0.94 else HOLE

    def stack(self, cells, y0, y1, first=0, plants=0.03):
        """Pigeonholes over a run of cells: honey frames round holes two by two. Every so often something green has taken root in one."""
        for i, (x, z) in enumerate(cells):
            for y in range(y0, y1 + 1):
                frame = (i + first) % 3 == 0 or (y - y0) % 3 == 0 or y == y1
                self.set(x, y, z, HOLE if frame else self.roll())
        return self

    def deep(self, x, y, z, way, w, h, ferns=0.06, back=None):
        """Shelves two deep that run to the right: the frame stands in front and the scrolls lie a block behind it, so every hole has a shadow and room for a fern."""
        for i in range(w):
            for j in range(h):
                fx, fz = self.way(way, 0, i)
                bx, bz = self.way(way, -1, i)
                if i % 3 == 0 or j % 3 == 0 or j == h - 1 or i == w - 1:
                    self.set(x + fx, y + j, z + fz, HOLE)
                else:
                    self.set(x + fx, y + j, z + fz, 'air')
                self.set(x + bx, y + j, z + bz, back or self.roll())
                if j % 3 == 1 and i % 3 and i != w - 1 and self.rng.random() < ferns:
                    self.set(x + fx, y + j, z + fz, self.rng.choice(('potted_fern', 'potted_fern', 'decorated_pot', 'potted_azalea_bush')))
        return self

    def light(self, x, y, z):
        """A reading lamp with a green shade."""
        return self.set(x, y, z, 'end_rod[facing=up]').set(x, y + 1, z, SHADE)

    def chain(self, x, y, z, far=40):
        """A chain from a spot up to whatever is over it."""
        for j in range(y, min(y + far, self.size[1])):
            if not self.empty(x, j, z):
                break
            self.set(x, j, z, 'iron_chain[axis=y]')
        return self

    def work(self, x, y, z, share=0.75):
        """Something somebody left on a table: a scroll open, some rolled up, a jar of them, a pot."""
        t = self.rng.random()
        if t < share and self.empty(x, y, z):
            t = self.rng.random()
            self.set(x, y, z, OPEN if t < 0.5 else SHUT % self.rng.randint(1, 4) if t < 0.86 else 'decorated_pot' if t < 0.93 else 'potted_fern')
        return self

    def picture(self, x, y, z, way, rows, colours, depth=0):
        """Rows of letters drawn upright on a face that looks along way. x, y, z is the lower left corner for somebody looking at it. A dot leaves what is there."""
        for j, row in enumerate(reversed(rows)):
            for i, letter in enumerate(row):
                if letter in colours:
                    dx, dz = self.way(way, depth, -i)
                    self.set(x + dx, y + j, z + dz, colours[letter])
        return self

    def label(self, x, y, z, rows, cord=2, way='north'):
        """The label of the room, in coloured glass in the window over its door, hung on a cord as every label here is. x is its middle and y its foot. rows are five by five."""
        paint = {'w': 'white_stained_glass', 'b': 'blue_stained_glass', 'l': 'light_blue_stained_glass', 'c': 'cyan_stained_glass', 'y': 'yellow_stained_glass', 'o': 'orange_stained_glass',
                 'n': 'brown_stained_glass', 'g': 'green_stained_glass'}
        card = ['...n...'] * cord + ['..wnw..', '.wwwww.'] + ['w%sw' % r.replace('.', 'w') for r in rows] + ['wwwwwww']
        left = self.way(way, 0, 3)
        return self.picture(x + left[0], y, z + left[1], way, card, paint)


def spin(x, z, cx, cz):
    """How far round a spot is, in turns: 0 is east, a quarter south, half west and three quarters north."""
    return math.atan2(z - cz, x - cx) / TAU % 1.0


# 1. The table that goes on

WINDING = ['.bbb.', 'b...b', 'b.b.b', 'b.bb.', 'b....']


def round_room(c):
    """A round room with one table. It starts at the desk in the middle, goes once round the floor, climbs the wall for two turns and has no end yet. The roof goes on the same way."""
    k = Room(c.build('library_room_1', (64, 58, 40), 'a round reading room with one table, which starts at the desk in the middle, goes once round the floor and climbs the wall in two turns. '
                     'The crew went up to look for the end of it and found the carpenter\'s tools'))
    cx, cz, R, BAYS, H = 32, 20, 18.5, 16, 32
    START, PITCH, FOOT, TOP, SEEN = 0.302, 12.0, 2.5, 27, 0.62  # where the ramp starts, how much a turn climbs, its first step, the last floor and how far that goes round
    drum = k.plan(lambda x, z: math.hypot(x - cx, z - cz) <= R)
    west = k.plan(lambda x, z: 2 <= x <= 30 and 25 <= z <= 38) - drum
    east = k.plan(lambda x, z: 34 <= x <= 61 and 25 <= z <= 38) - drum
    turn = {(x, z): spin(x, z, cx, cz) for x in range(64) for z in range(40)}
    away = {(x, z): math.hypot(x - cx, z - cz) for x, z in turn}
    along = {p: (t - START) % 1.0 for p, t in turn.items()}
    sea = lambda p: abs(turn[p] - 0.75) < 2.5 / BAYS  # noqa: E731
    rise = lambda a, n: FOOT + PITCH * (a + n)  # noqa: E731
    inside = drum - k.rim(drum)

    # the ground: under the table a blue wave winds out from the middle
    for p in turn:
        r, (x, z) = away[p], p
        s = (r / 8.5 - along[p] + 0.25) % 1.0
        if p in drum:
            k.set(x, 0, z, 'gold_block' if r < 0.8 else 'light_blue_concrete' if s < 0.1 and r < 13 else 'cyan_concrete' if s < 0.17 and r < 13 else CUT if r > 17 else SAND if r > 13 else WHITE)
        elif p in west or p in east:
            k.set(x, 0, z, 'birch_planks' if (x // 2 + z // 2) % 2 else 'bamboo_planks')
        elif z == 39 and 2 <= x <= 61:
            k.set(x, 0, z, ASH)

    # the walls
    k.dress(west, 15, [(1, 25), (1, 31), (1, 37), (3, 24), (10, 24)], joined=drum)
    k.dress(east, 11, [(62, 25), (62, 31), (62, 37), (60, 24), (53, 24)], joined=drum)
    k.dress(drum, H, k.round_piers(drum, cx, cz, R + 1, BAYS), lambda x, z: 30 <= x <= 34 and z < 6, slim=lambda x, z: sea((x, z)))
    k.fill(2, 1, 39, 61, 10, 39, ASH)
    for wing, h in ((west, 15), (east, 11)):
        for x, z in wing:
            if (x, z) in k.rim(wing | drum):
                k.set(x, h, z, CUT)
            else:
                k.air(x, 1, z, x, h - 2, z).set(x, h - 1, z, 'birch_planks').set(x, h, z, CUT if (x + z) % 5 else FIGURED)
    for x, z in inside:
        k.air(x, 1, z, x, H + 1, z)

    # glass from the floor to the eaves where the sea is, and a ribbon that climbs with the table everywhere else
    for p in k.rim(drum):
        x, z = p
        off = (turn[p] * BAYS) % 1.0 - 0.5  # -0.5 and 0.5 are the piers, 0 is the middle of a bay
        if sea(p):
            if k.get(x, 5, z) != WHITE:
                for y in range(3, H):
                    k.set(x, y, z, 'glass')
        elif abs(off) < 0.3:
            mid = (math.floor(turn[p] * BAYS) + 0.5) / BAYS
            for n in (0, 1):
                y = math.floor(rise((mid - START) % 1.0, n)) + 7
                k.fill(x, y, z, x, min(y + 2, H - 1), z, 'glass')

    # the ramp with its shelves
    ring = sorted((p for p in inside if 16.5 <= away[p] < 17.9), key=lambda p: along[p])
    for i, p in enumerate(ring):
        x, z = p
        bay = math.floor(turn[p] * BAYS)
        mates = [q for q in ring if math.floor(turn[q] * BAYS) == bay]
        nth = mates.index(p)
        for n, floor in enumerate([half(rise(along[p], 0)), half(rise(along[p], 1))] + ([TOP] if along[p] < SEEN else [])):
            y = math.ceil(floor) - 1
            k.set(x, y, z, 'birch_planks').set(x, y - 1, z, WHITE)
            if sea(p):
                continue
            base = math.ceil(max(half(rise(along[q], n)) for q in mates)) if n < 2 else TOP
            k.fill(x, y + 1, z, x, base, z, HOLE)
            for j in range(1, 7 if n < 2 else 4):
                edge = nth % 3 == 0 or nth == len(mates) - 1 or j % 3 == 0
                k.set(x, base + j, z, HOLE if edge else k.roll())
            if n < 2 and k.rng.random() < 0.22:
                k.set(x, base + 7, z, ['potted_fern', 'decorated_pot', 'potted_azalea_bush'])
        if 0.62 < along[p] < 0.9 and not 0.03 < turn[p] < 0.1:
            for j in range(1, 7):
                k.set(x, j, z, HOLE if nth % 3 == 0 or nth == len(mates) - 1 or j % 3 == 0 else k.roll())
    for p in sorted(inside):
        (x, z), r, a = p, away[p], along[p]
        if not 10.6 <= r < 16.5:
            continue
        for n, floor in enumerate([half(rise(a, 0)), half(rise(a, 1))] + ([TOP] if a < SEEN else [])):
            y, whole = math.ceil(floor) - 1, floor == int(floor)
            if r >= 12.6:
                k.set(x, y, z, 'birch_planks' if whole else 'birch_slab[type=bottom]').set(x, y - 1, z, WHITE)
            elif r >= 11.6:
                k.set(x, y, z, 'birch_planks').set(x, y - 1, z, WHITE).set(x, y + 1, z, 'jungle_slab[type=%s]' % ('top' if whole else 'bottom'))
            else:
                k.fill(x, y - 1, z, x, y, z, WHITE).set(x, y + 1, z, 'jungle_slab[type=top]' if whole else 'jungle_slab[type=bottom]')
                if not whole:
                    k.set(x, y, z, WHITE)
            if n == 0 and a < 0.17:
                k.fill(x, 1, z, x, y - 1, z, WHITE if r < 11.6 else HOLE if y < 4 and r > 15.5 else ASH)

    # the same table on the floor, from the desk in the middle out to the foot of the ramp. A flap lets people through on the way from the hall to the quay
    bend = lambda p: 3.4 + 8.2 * along[p]  # noqa: E731
    floor_table = [p for p in inside if away[p] < 12.6 and abs(away[p] - bend(p)) < 1.0 and along[p] < 0.995]
    for x, z in floor_table:
        if 31 <= x <= 33:
            continue
        k.set(x, 1, z, 'jungle_planks' if (x * 3 + z * 5) % 11 == 0 else 'jungle_slab[type=top]')
        if x == 30:
            k.set(x, 2, z, 'jungle_trapdoor[facing=west,half=bottom,open=true]')
    for p in sorted(inside):
        x, z = p
        side = away[p] - bend(p)
        if away[p] < 13.4 and 1.4 < abs(side) < 2.3 and k.empty(x, 1, z) and abs(x - 32) > 3 and round(along[p] * bend(p) * TAU) % 5 == 0:
            b = turn[p] * TAU
            k.chair_at(x, 1, z, (cx + math.cos(b) * bend(p), cz + math.sin(b) * bend(p)), 'bamboo_stairs')

    # what lies on it, all the way up
    tops = sorted((p for p in inside if 11.0 <= away[p] < 12.2), key=lambda p: along[p])
    for n in (0, 1, 2):
        last = -1.0
        for p in tops:
            (x, z), a = p, along[p]
            if n == 2 and a > SEEN - 0.1:
                break
            floor = half(rise(a, n)) if n < 2 else TOP
            if floor != int(floor):
                continue
            if a - last > 0.085:
                k.light(x, int(floor) + 1, z)
                last = a
            elif k.rng.random() < 0.3:
                k.work(x, int(floor) + 1, z, 1)
    for p in sorted(floor_table):
        if abs(p[0] - 32) > 1:
            if round(along[p] * 60) % 7 == 3 and abs(away[p] - bend(p)) < 0.5:
                k.light(p[0], 2, p[1])
            elif k.rng.random() < 0.3 and k.empty(p[0], 2, p[1]):
                k.work(p[0], 2, p[1], 1)
    for p in sorted(p for p in inside if 12.6 <= away[p] < 13.6):
        (x, z), a = p, along[p]
        for n in (0, 1, 2):
            floor = half(rise(a, n)) if n < 2 else TOP
            if n == 2 and a > SEEN - 0.12 or floor != int(floor) or round(a * TAU * 13) % 5:
                continue
            k.chair_at(x, int(floor), z, (cx, cz), 'bamboo_stairs')

    # up here the table is not finished
    for p in sorted(inside):
        (x, z), r, a = p, away[p], along[p]
        if 10.6 <= r < 12.6 and SEEN - 0.07 < a < SEEN:
            k.set(x, TOP, z, 'birch_fence' if (x + z) % 3 == 0 else 'air')
            if (x + z) % 3 == 0:
                k.set(x, TOP + 1, z, 'jungle_trapdoor[facing=north,half=bottom,open=false]')
        elif 12.6 <= r < 16.5 and SEEN - 0.013 < a < SEEN:
            k.set(x, TOP, z, 'birch_fence')
    hung = []
    for i in range(5):
        a = (START + SEEN + 0.03 + i * 0.045) * TAU
        x, z, y = round(cx + math.cos(a) * 11.6), round(cz + math.sin(a) * 11.6), TOP + 1 + i // 2
        k.fill(x, y, z, x + 1, y, z, 'jungle_slab[type=%s]' % ('top' if i % 2 else 'bottom')).set(x, y + 1, z, 'iron_chain[axis=y]')
        hung.append((x, y + 1, z))

    # the roof goes on where the table stops: a road of green tile that winds in to an eye of glass
    EAVE, WIDE, STEP, SLOPE = H + 1.5, 5.2, 4.6, 1.6
    def top(x, z):
        r = away[(x, z)]
        if r > 20.3 or r < 4.3:
            return None
        a = along[(x, z)]
        u = (20.3 - r) / WIDE - a
        n = math.floor(u)
        return EAVE + SLOPE * (20.3 - r) / WIDE if n < 0 else EAVE + STEP * (n + a) + SLOPE * (u - n)
    k.cover(top, lining=lambda x, y, z: WHITE if away[(x, z)] < 17.4 else ASH, riser=lambda x, y, z: WHITE if round(turn[(x, z)] * 48) % 6 == 0 else 'glass', steep=1.8)
    k.drum(cx, H + 9, H + 15, cz, 4, WHITE, inside=None)
    for y in range(H + 11, H + 15):
        for x, z in turn:
            if 3.6 < away[(x, z)] <= 4.4 and abs(x - cx) != 3:
                k.set(x, y, z, 'glass')
    k.disc(cx, H + 16, cz, 4.6, TILE).disc(cx, H + 17, cz, 3, TILE).disc(cx, H + 18, cz, 1.4, TILE).set(cx, H + 19, cz, 'gold_block').set(cx, H + 20, cz, 'lightning_rod[facing=up]')
    k.fill(cx, 27, cz, cx, H + 15, cz, 'iron_chain[axis=y]')
    k.disc(cx, 26, cz, 4, HOLE, inner=4).fill(cx - 3, 26, cz, cx + 3, 26, cz, 'birch_fence').fill(cx, 26, cz - 3, cx, 26, cz + 3, 'birch_fence').set(cx, 26, cz, 'gold_block')
    for i in range(8):
        k.set(cx + math.cos(i * TAU / 8) * 4, 25, cz + math.sin(i * TAU / 8) * 4, 'lantern[hanging=true]')

    # the ways in
    k.air(29, 1, 36, 35, 9, 39).fill(29, 0, 36, 35, 0, 39, CUT).fill(28, 1, 38, 28, 10, 39, WHITE).fill(36, 1, 38, 36, 10, 39, WHITE).fill(28, 10, 38, 36, 10, 39, CARVED)
    k.fill(29, 1, 2, 35, 7, 2, WHITE).air(30, 1, 1, 34, 6, 3).fill(30, 0, 1, 34, 0, 3, CUT).fill(29, 7, 2, 35, 7, 2, CARVED)
    k.label(cx, 10, 2, WINDING, cord=8)
    for x, y, z in hung:
        k.chain(x, y + 1, z)

    # the desk everything starts from
    k.fill(31, 1, 23, 33, 1, 23, 'jungle_slab[type=top]').set(30, 1, 22, 'jungle_planks').set(34, 1, 23, 'jungle_planks').set(34, 1, 22, 'jungle_slab[type=top]')
    k.chair(32, 1, 21, 'south', 'dark_oak_stairs').light(34, 2, 23).set(31, 2, 23, OPEN).set(33, 2, 23, SHUT % 3).set(30, 2, 22, 'bell[attachment=floor,facing=north]')
    k.set(35, 1, 20, 'barrel[facing=up]').set(35, 1, 19, 'barrel[facing=west]').set(35, 2, 19, BALE).rug(30, 18, 34, 20, 1, 'light_blue', 'white')
    k.note(29, 1, 35, 'The Round Table', 'This is one table. It starts at the desk in the middle of the room. Please do not ask at the desk where it ends.',
           'Seats are counted from the desk. If your number is high, bring something to eat.', facing='south')
    k.zone('desk', 31, 1, 22, 33, 2, 24)

    # its far end, with the carpenter's things
    a = (START + SEEN - 0.1) * TAU
    x, z = round(cx + math.cos(a) * 15), round(cz + math.sin(a) * 15)
    k.note(x, TOP, z, 'Order for Timber', 'Twelve boards of jungle wood, planed on one side. The wall is nearly used up. After that I am told the table goes on by itself.',
           'I have left my saw here so that I can find the place again.', facing=RIGHT[RIGHT['east']])
    a = (START + SEEN - 0.045) * TAU
    k.loot(round(cx + math.cos(a) * 15.6), TOP, round(cz + math.sin(a) * 15.6), 'west')
    for i, thing in enumerate(('stonecutter[facing=north]', 'crafting_table', 'jungle_planks')):
        a = (START + SEEN - 0.02 - i * 0.012) * TAU
        k.set(round(cx + math.cos(a) * 16.2), TOP, round(cz + math.sin(a) * 16.2), thing)

    # east wing: talking is allowed in here
    k.air(45, 1, 29, 50, 3, 30).fill(45, 0, 29, 50, 0, 30, CUT)
    k.rug(51, 28, 59, 35, 1, 'light_blue', 'cyan')
    k.chair(53, 1, 32, 'east', 'jungle_stairs').chair(57, 1, 32, 'west', 'jungle_stairs').set(55, 1, 32, 'jungle_fence').set(55, 2, 32, 'birch_pressure_plate')
    k.set(53, 1, 31, 'jungle_trapdoor[facing=north,half=bottom,open=true]').set(57, 1, 31, 'jungle_trapdoor[facing=north,half=bottom,open=true]')
    k.stack([(x, 38) for x in range(61, 45, -1)], 1, 7).fill(52, 1, 38, 58, 4, 38, ASH).fill(52, 5, 38, 58, 7, 38, HOLE)
    for x in range(52, 59):
        k.set(x, 1, 37, 'birch_stairs[facing=south]')
        if x % 2 == 0:
            k.set(x, 4, 37, 'birch_trapdoor[facing=north,half=top,open=false]').set(x, 5, 37, ['decorated_pot', 'potted_fern', 'decorated_pot'])
    k.chandelier(55, 9, 32, 3, 1, arm='birch_fence')
    k.note(48, 1, 32, 'The Talking Room', 'Talking is allowed in this room. The room holds two. If it is full please wait on the bench and think about what you wanted to say.',
           'Most people find that it keeps.', facing='west')
    for z in (28, 34):
        k.fill(61, 3, z, 61, 7, z + 1, 'glass')
    for x in (55, 57):
        k.fill(x, 3, 25, x, 7, 25, 'glass')

    # west wing: where the table is made
    k.air(6, 1, 24, 7, 3, 25).fill(6, 0, 24, 7, 0, 25, CUT).door(6, 1, 25, 'north', 'birch_door', double=True)
    for x, z, n in ((4, 36, 3), (4, 34, 2), (9, 37, 4)):
        for j in range(n):
            k.fill(x, 1 + j, z, x + 3, 1 + j, z, 'jungle_slab[type=%s]' % ('bottom' if j == n - 1 else 'double'))
    k.fill(3, 1, 28, 3, 1, 31, 'jungle_slab[type=top]').set(3, 2, 29, 'lantern[hanging=false]').set(3, 2, 31, SHUT % 2).set(5, 1, 30, 'stonecutter[facing=west]')
    k.set(9, 1, 27, 'smithing_table').set(10, 1, 27, 'crafting_table').loot(11, 1, 28, 'west', kind='barrel')
    k.ladder(3, 26, 1, 15, 'east', ASH).air(3, 16, 26, 3, 17, 26)
    k.chandelier(7, 13, 31, 4, 1, arm='birch_fence')
    for z in (28, 34):
        k.fill(2, 3, z, 2, 10, z, 'glass')

    k.stack([(3 + i, 38) for i in range(13)], 1, 7).set(12, 2, 27, 'lantern[hanging=false]').set(12, 1, 27, BALE)

    # the fronts of the wings, with a bed of ferns bent round the room on either side
    for x0, x1, top_ in ((4, 9, 11), (54, 59, 8)):
        for x in (x0, x0 + 1, x1 - 1, x1):
            k.fill(x, 5 if x0 == 4 else 3, 25, x, top_, 25, 'glass')
    for x, z in ((57, 25), (58, 25), (55, 25), (56, 25)):
        k.set(x, 3, z, 'glass')
    for side, plants in ((-1, ('fern', 'large_fern', 'fern', 'azure_bluet')), (1, ('cornflower', 'fern', 'lilac', 'short_grass'))):
        k.bed_of({p for p in turn if 22.2 <= away[p] < 27.2 and 7 <= p[1] <= 20 and (p[0] - cx) * side > 14 and 1 <= p[0] <= 62}, plants)
    for x, z, way in ((12, 9, 'north'), (8, 20, 'south'), (52, 9, 'north'), (57, 20, 'south')):
        if not k.empty(x, 1, z):
            k.plate(x, 2, z, way)
    k.tree(7, 2, 12, 7, 'jungle_log', 'azalea_leaves', 2.6).tree(57, 2, 13, 8, 'oak_log', 'flowering_azalea_leaves', 2.8)
    k.bench(16, 1, 14, 'west', 1).set(49, 1, 12, 'birch_stairs[facing=west]')

    # under the ramp the way round is lit too
    for i in range(16):
        a = (i + 0.5) / 16
        x, z = round(cx + math.cos(a * TAU) * 14.5), round(cz + math.sin(a * TAU) * 14.5)
        for y in range(4, 16):
            if not k.empty(x, y, z):
                if k.empty(x, y - 1, z):
                    k.set(x, y - 1, z, 'lantern[hanging=true]')
                break

    # both roofs are terraces that the table passes
    for wing, h in ((west, 15), (east, 11)):
        for x, z in k.rim(wing | drum) & wing:
            k.set(x, h + 1, z, 'sandstone_wall')
    k.air(12, 16, 27, 17, 18, 28).air(46, 12, 27, 52, 14, 28)
    k.bed_of([(x, z) for x in range(4, 8) for z in range(33, 38)], ['fern', 'large_fern', 'azure_bluet'], y=16)
    k.bench(4, 16, 27, 'north', 1).chair(8, 16, 26, 'north', 'bamboo_stairs').chair(9, 16, 26, 'north', 'bamboo_stairs').light(10, 16, 26)
    k.bed_of([(x, z) for x in range(56, 61) for z in range(33, 38)], ['cornflower', 'fern', 'azure_bluet'], y=12)
    k.chair(56, 12, 26, 'north', 'bamboo_stairs').chair(57, 12, 26, 'north', 'bamboo_stairs').set(58, 12, 26, 'decorated_pot')
    for x, z in ((12, 34), (15, 28), (5, 36)):
        if k.empty(x, 8, z):
            k.fill(x, 9, z, x, 13, z, 'iron_chain[axis=y]').set(x, 8, z, 'lantern[hanging=true]')
    for x in (18, 23, 41, 46):
        k.hang(x, 36)
    return k.lean().settle()


# 2. The chart under the ship

STAR = ['..b..', '.lbl.', 'bbybb', '.lbl.', '..b..']


def chart_room(c):
    """The chart room. Its roof is a ship turned over, sheathed in copper, and its floor is the chart that ship sailed by, with land to climb on. A pen as long as a man hangs from a
    rolling bridge, where the coast stops, because that is as far as anybody has come."""
    k = Room(c.build('library_room_2', (64, 45, 40), 'the chart room, under a ship turned upside down. The chart is the floor and one reads it walking. It shows where every plant on the list came '
                     'from, and it stops at the pen because nobody has come back from any further yet'))
    CZ, KEEL, F = 20, 38, 11

    def beam(x):
        return 18.4 * max(0.0, 1 - ((27 - x) / 26.6) ** 2) ** 0.58 if x < 27 else 18.4 - 5.6 * (max(0, x - 43) / 18) ** 1.7

    def sheer(x, z=0):
        return round(17 - (6.5 * (max(0, 22 - x) / 22) ** 2 + 3.5 * (max(0, x - 44) / 17) ** 2))
    hull = k.plan(lambda x, z: 1 <= x <= 60 and abs(z - CZ) <= beam(x))
    (wall, walk1, walk2, border, r4), _ = k.layers(hull, 5)
    chart = hull - wall - walk1 - walk2 - border
    inside = hull - wall
    door = lambda x, z: 30 <= x <= 34 and z < 6  # noqa: E731

    # the floor: a chart in a frame of black and white, with a deck to walk on round it
    def wave(x, z):
        return 0.16 * math.sin(x * 0.7 + z * 0.33) + 0.13 * math.sin(z * 0.8 - x * 0.24 + 2) + 0.08 * math.sin(x * 1.3 + z * 1.1)
    lands = {'stones': (13, 21, 6.6, 6.4), 'arena': (23.5, 12.5, 5.6, 4.8), 'reef': (22.5, 28.5, 4.4, 3.4), 'gardens': (41, 12.5, 5.6, 6.2), 'hall': (41, 27.5, 5.4, 5)}

    def land(x, z):
        """How far inside the coast of the nearest island a spot is, and which one."""
        return max((1 - math.hypot((x - a) / rx, (z - b) / rz) + wave(x, z) * 0.6, n) for n, (a, b, rx, rz) in lands.items())
    for x, z in hull:
        k.set(x, 0, z, 'stripped_birch_log[axis=x]' if (x, z) in walk1 or (x, z) in walk2 else 'birch_planks')
    for x, z in border:
        k.set(x, 0, z, 'black_concrete' if ((x // 3) if abs(z - CZ) > beam(x) - 5.5 else (z // 3)) % 2 else 'white_concrete')
    done = lambda x, z: x - 49.5 + (z - 21) * 0.12 + wave(z, x) * 5 > 0  # noqa: E731
    for x, z in inside:
        k.air(x, 1, z, x, 40, z)
    for x, z in chart:
        e, which = land(x, z)
        if done(x, z):
            k.set(x, 0, z, WHITE)
            continue
        k.set(x, 0, z, 'white_concrete' if e > -0.12 else 'light_blue_concrete_powder' if e > -0.42 or x % 9 == 5 or z % 9 == 2 else 'light_blue_concrete')
        if e > 0.0 and not 29 <= x <= 35:
            k.set(x, 0, z, SAND).set(x, 1, z, 'smooth_sandstone_slab[type=bottom]' if e < 0.16 else 'moss_block' if which in ('reef', 'gardens') else 'grass_block')
    for ax, az, bx, bz in ((36, 24, 30, 20), (30, 20, 19, 20), (30, 20, 28, 15), (30, 20, 26, 25), (31, 19, 36, 15)):
        n = max(abs(bx - ax), abs(bz - az))
        for i in range(n + 1):
            x, z = round(ax + (bx - ax) * i / n), round(az + (bz - az) * i / n)
            if i % 3 != 2 and land(x, z)[0] < -0.12:
                k.set(x, 0, z, 'yellow_concrete')
    coast = [(48, 29), (49, 28), (50, 28), (51, 27), (52, 26), (52, 25), (51, 24), (50, 23), (50, 22), (50, 21)]
    for x, z in coast:
        k.set(x, 0, z, 'black_concrete')
    k.zone('chart', 8, 0, 6, 48, 3, 34)

    # the walls, and glass wherever the sea or a garden is behind them
    piers = k.pier_ring(hull, 32, CZ, 6.8, (32, 0))
    k.dress(hull, sheer, piers, door, slim=lambda x, z: z < CZ + 6)
    for x, z in wall:
        if (z < CZ + 6 or x < 14) and k.get(x, 5, z) != WHITE and x < 60:
            k.fill(x, 3, z, x, sheer(x) - 2, z, 'glass')
            for y in (9,) + ((14,) if sheer(x) > 15 else ()):
                k.set(x, y, z, 'birch_planks')
    k.fill(17, 1, 39, 47, 12, 39, ASH)

    # the ship
    def crown(x):
        base = sheer(x) + 1
        return base + (KEEL - base) * (math.sqrt(max(0, 1 - ((14 - x) / 14.6) ** 2)) if x < 14 else 1)

    def shell(x, z):
        b = beam(x) + 1.35
        d = abs(z - CZ) / b
        if not 0 <= x <= 61 or d > 1:
            return None
        base = sheer(x) + 1
        return base + (crown(x) - base) * (1 - d ** 2.5) ** 0.62

    def sheath(x, y, z):
        if math.hypot((x - 21.5) * 0.9, (y - 31.5) * 1.1) + wave(x, y) * 3.5 < 4.6 and z < CZ:
            return 'glass'
        return 'waxed_weathered_cut_copper' if y in (22, 28, 34) or (x + y * 3) % 17 == 0 else TILE
    k.cover(shell, sheath, lining=lambda x, y, z: 'birch_planks' if y % 2 else 'stripped_birch_log[axis=x]', drop=lambda x, z: sheer(x) + 1 if x < 61 else 50, hide=True)
    for x in sorted({x for x, z in piers if z < CZ and 4 < x < 60}):
        for side in (-1, 1):
            low = sheer(x) + 1
            for n in range(19, -1, -1):
                p = (x, CZ + side * n)
                if p in inside and p in k.under:
                    k.fill(p[0], min(low, k.under[p]), p[1], p[0], k.under[p], p[1], 'stripped_jungle_log[axis=y]')
                    low = k.under[p]
    for x in range(7, 60):
        y = k.under[(x, CZ)]
        k.fill(x, y, CZ - 1, x, y, CZ + 1, 'stripped_jungle_log[axis=x]').set(x, y - 1, CZ, 'stripped_jungle_log[axis=x]')
    for x in range(9, 60, 5):
        k.set(x, k.under[(x, CZ)] - 2, CZ, 'lantern[hanging=true]')
    k.fill(13, KEEL, CZ, 61, KEEL, CZ, 'jungle_planks')
    for x in range(0, 13):
        k.fill(x, math.floor(shell(max(1, x), CZ) or 12), CZ, x, math.ceil(shell(x + 1, CZ)), CZ, 'jungle_planks')

    # the stern is one great window with the rudder hung in front of it, the wrong way up like everything else
    bars = (CZ - 9, CZ - 4, CZ + 4, CZ + 9)
    for z in range(CZ - 13, CZ + 14):
        top = k.under.get((60, z), 0)
        for y in range(12, top + 2):
            if (60, z) in hull and (abs(z - CZ) < 11 or y > sheer(60)):
                k.set(60, y, z, 'jungle_planks' if y in (19, 26) or z in bars or abs(z - CZ) > 11 or y > top - 1 else 'glass')
    k.fill(62, 21, CZ, 63, KEEL - 1, CZ, 'jungle_planks').fill(61, 18, CZ, 62, 27, CZ, 'jungle_planks')
    for y in (20, 27, 34):
        k.fill(61, y, CZ, 62, y, CZ, 'gold_block' if y == 27 else 'waxed_cut_copper')

    # the gallery along the hall's side, and the captain's deck in the stern
    for x, z in inside:
        if x >= 55:
            k.set(x, F - 1, z, 'birch_planks' if (x + z) % 7 else 'stripped_birch_log[axis=z]')
            if z % 5 == 0:
                k.set(x, F - 2, z, 'stripped_jungle_log[axis=x]')
        elif z > CZ + 2 and x > 8 and (x, z) not in chart - r4:
            k.set(x, F - 1, z, 'birch_planks')
            if (x, z) in r4:
                k.set(x, F, z, 'birch_fence').set(x, F - 2, z, 'birch_slab[type=top]')
    for x, z in sorted(p for p in walk1 if p[1] > CZ + 4 and 9 < p[0] < 55):
        for y in range(1, 9):
            k.set(x, y, z, HOLE if x % 3 == 0 or y % 3 == 0 or y == 8 else k.roll())
        for y in range(F, F + 5):
            k.set(x, y, z, HOLE if x % 3 == 0 or (y - F) % 3 == 2 or y == F + 4 else k.roll())
    for x in (12, 18, 24, 40, 46, 52):
        z = max(q for p, q in border if p == x)
        k.fill(x, 1, z, x, F - 2, z, 'stripped_jungle_log[axis=y]').set(x, 1, z, 'waxed_cut_copper')
    for z in range(CZ - 17, CZ + 18):
        if (55, z) in inside:
            k.set(55, F, z, 'stripped_jungle_log[axis=y]' if z % 5 == 0 else 'iron_chain[axis=z]')
    k.flight(45, 1, 30, 'east', 10, 2, 'birch_stairs')
    k.air(55, F, 30, 55, F + 2, 31)
    foot = min((q, p) for p, q in walk2 if p == 9 and q > CZ)[0]
    k.fill(9, 1, foot, 9, F - 2, foot, HOLE).ladder(8, foot, 1, F - 1, 'west').air(8, F, foot, 9, F + 2, foot)
    # the rolling bridge with the pen
    for z in range(6, 34):
        k.set(46, F - 1, z, 'stripped_jungle_log[axis=z]').set(49, F - 1, z, 'stripped_jungle_log[axis=z]').fill(47, F - 1, z, 48, F - 1, z, 'birch_planks' if z % 4 else 'jungle_planks')
        k.set(46, F, z, 'jungle_fence' if z % 4 == 0 else 'iron_chain[axis=z]').set(49, F, z, 'jungle_fence' if z % 4 == 0 else 'iron_chain[axis=z]')
        if z % 4 == 0:
            k.fill(47, F - 2, z, 48, F - 2, z, 'stripped_jungle_log[axis=x]')
    k.air(47, F, 31, 48, F, 34).fill(46, F, 5, 49, F, 5, 'jungle_fence').fill(46, F - 1, 5, 49, F - 1, 5, 'stripped_jungle_log[axis=x]')
    for x in range(37, 55):
        k.set(x, 1, 5, 'rail[shape=east_west]')
    for x in (46, 49):
        k.fill(x, 2, 5, x, F - 2, 5, 'stripped_jungle_log[axis=y]').set(x, 1, 5, 'grindstone[face=floor,facing=east]')
    k.fill(47, 5, 5, 48, 5, 5, 'stripped_jungle_log[axis=x]')
    k.set(50, F - 1, 21, 'stripped_jungle_log[axis=x]').set(50, F, 21, 'lantern')
    k.set(50, 1, 21, 'lightning_rod[facing=down]').set(50, 2, 21, 'waxed_cut_copper').fill(50, 3, 21, 50, 7, 21, 'bone_block[axis=y]').fill(50, 8, 21, 50, F - 2, 21, 'iron_chain[axis=y]')
    for y, a, b in ((4, 0, 1), (5, 1, 1), (6, 1, 2), (7, 1, 2)):
        for n in range(1, a + 1):
            k.set(50, y, 21 - n, 'white_wool')
        for n in range(1, b + 1):
            k.set(50, y, 21 + n, 'white_wool' if n < b else 'light_blue_wool')
    k.set(50, 8, 23, 'white_carpet').set(50, 8, 20, 'white_carpet').set(50, 8, 22, 'white_wool')
    k.set(47, F, 18, 'cauldron').set(47, F, 17, 'black_candle[candles=3,lit=false]').set(48, F, 25, 'light_blue_carpet').set(48, F, 26, 'light_blue_carpet').set(48, F, 27, 'white_wool')
    k.loot(47, F, 28, 'east', kind='barrel')

    # what stands on the islands: every copy the clerks have heard of, small
    for i in range(8):
        a = i / 8 * TAU + 0.2
        x, z = round(13 + 3.6 * math.cos(a)), round(21 + 3.6 * math.sin(a))
        k.fill(x, 2, z, x, 3, z, 'andesite_wall')
        if i % 2 == 0:
            b = (i + 1) / 8 * TAU + 0.2
            k.line((x, 4, z), (round(13 + 3.6 * math.cos(b)), 4, round(21 + 3.6 * math.sin(b))), 'andesite_slab[type=bottom]')
    k.set(13, 1, 21, 'ochre_froglight[axis=y]').set(13, 2, 21, 'white_carpet').plate(13, 2, 18, 'north')
    for x in range(19, 29):
        for z in range(9, 17):
            r = math.hypot((x - 23.5) / 4.3, (z - 12.5) / 3.4)
            if 0.72 < r <= 1.08:
                h = 3 if x < 25 else 2
                k.fill(x, 2, z, x, h, z, CUT)
                if (x + z) % 2 and h == 3:
                    k.set(x, 2, z, 'sandstone_wall')
            elif r <= 0.72:
                k.set(x, 1, z, 'ochre_froglight[axis=y]' if r < 0.2 else 'smooth_sandstone')
                if r > 0.45:
                    k.set(x, 2, z, 'smooth_sandstone_slab[type=bottom]')
    k.plate(22, 2, 12, 'east')
    for n, (a, b) in enumerate(((4, 4), (3, 3), (2, 2), (1, 1))):
        for x in range(41 - a, 42 + a):
            for z in range(12 - b, 13 + b):
                rim = x in (41 - a, 41 + a) or z in (12 - b, 12 + b)
                k.set(x, 2 + n, z, CUT if (n + x + z) % 3 else FIGURED)
                if rim and n < 3:
                    k.set(x, 3 + n, z, ['azalea_leaves[persistent=true]', 'flowering_azalea_leaves[persistent=true]', 'fern', 'moss_carpet', 'fern', 'pink_tulip'])
                    if k.get(x, 3 + n, z).startswith(('fern', 'pink')):
                        k.set(x, 2 + n, z, 'moss_block')
    k.set(41, 6, 12, 'jungle_log[axis=y]').ball(41, 8, 12, 1.4, 'azalea_leaves[persistent=true]')
    k.fill(38, 2, 24, 44, 2, 30, 'smooth_sandstone_slab[type=bottom]').fill(38, 2, 26, 44, 2, 28, CUT).fill(38, 3, 26, 44, 4, 28, 'ochre_froglight[axis=y]')
    for x in range(38, 45):
        for z, way in ((26, 'south'), (28, 'north')):
            k.fill(x, 3, z, x, 4, z, PIER if x % 2 == 0 else HOLE).set(x, 5, z, 'waxed_oxidized_cut_copper_stairs[facing=%s]' % way)
        k.set(x, 5, 27, WHITE).set(x, 6, 27, 'waxed_oxidized_cut_copper_slab')
        if x in (39, 41, 43):
            k.set(x, 2, 25, 'smooth_quartz').set(x, 3, 25, 'waxed_oxidized_cut_copper_slab').set(x, 2, 29, 'smooth_quartz').set(x, 3, 29, 'waxed_oxidized_cut_copper_slab')
    for x in (38, 44):
        k.fill(x, 3, 27, x, 4, 27, WHITE)
    k.set(41, 7, 27, 'lightning_rod[facing=up]').set(37, 2, 25, 'quartz_block').set(37, 3, 25, 'end_rod[facing=up]')
    k.set(22, 2, 28, 'jungle_log[axis=y]').set(22, 3, 28, 'jungle_log[axis=y]').ball(22, 5, 28, 1.6, 'jungle_leaves[persistent=true]')
    for x, z, what in ((20, 28, 'large_fern'), (24, 29, 'flowering_azalea'), (23, 27, 'blue_orchid'), (21, 30, 'fern'), (24, 28, 'blue_orchid')):
        if k.get(x, 1, z) == 'moss_block':
            k.grow(x, 2, z, what)
    k.plate(23, 2, 29, 'north')

    # the ship when it still sailed, on the line it sailed by
    k.fill(23, 1, 21, 27, 1, 21, 'jungle_planks').set(28, 1, 21, 'jungle_stairs[facing=west,half=top]').set(22, 1, 21, 'jungle_stairs[facing=east,half=top]')
    k.fill(23, 1, 20, 26, 1, 20, 'jungle_stairs[facing=south,half=top]').fill(23, 1, 22, 26, 1, 22, 'jungle_stairs[facing=north,half=top]')
    k.fill(22, 2, 21, 23, 2, 21, 'jungle_slab').fill(25, 2, 21, 25, 6, 21, 'jungle_fence').fill(26, 3, 20, 26, 5, 22, 'white_wool').set(26, 4, 21, 'light_blue_wool').set(25, 7, 21, 'light_blue_carpet')

    # light: the crossings of the chart, lamps as big as cupboards from the keel
    for x, z in chart:
        if x % 9 == 5 and z % 9 == 2 and k.get(x, 0, z).startswith('light_blue'):
            k.set(x, 0, z, 'sea_lantern')
    for x, y in ((13, 18), (30, 21), (46, 20)):
        k.fill(x - 1, y, CZ - 1, x + 1, y + 4, CZ + 1, 'white_stained_glass')
        for a in (-1, 1):
            for b in (-1, 1):
                k.fill(x + a, y, CZ + b, x + a, y + 4, CZ + b, 'stripped_jungle_log[axis=y]')
        k.fill(x - 1, y, CZ - 1, x + 1, y, CZ + 1, 'waxed_cut_copper').fill(x, y + 1, CZ, x, y + 3, CZ, 'ochre_froglight[axis=y]').fill(x - 1, y + 4, CZ - 1, x + 1, y + 4, CZ + 1, 'waxed_cut_copper')
        for a, b, way in ((-2, 0, 'east'), (2, 0, 'west'), (0, -2, 'south'), (0, 2, 'north')):
            for n in (-1, 0, 1):
                k.set(x + a + (n if b else 0), y + 4, CZ + b + (n if a else 0), 'waxed_cut_copper_stairs[facing=%s]' % way)
        k.set(x, y + 5, CZ, 'waxed_cut_copper').fill(x - 1, y + 5, CZ, x + 1, y + 5, CZ, 'waxed_cut_copper_slab').fill(x, y + 5, CZ - 1, x, y + 5, CZ + 1, 'waxed_cut_copper_slab').set(x, y + 5, CZ, 'waxed_cut_copper')
        k.set(x, y - 1, CZ, 'waxed_cut_copper_slab[type=top]').chain(x, y + 6, CZ)
    for x in range(12, 54, 6):
        z = max(q for p, q in walk2 if p == x)
        if not 28 < x < 36:
            k.set(x, F - 2, z, 'lantern[hanging=true]')

    for x in sorted({x for x, z in piers if z < CZ and 4 < x < 60}):
        for side in (-1, 1):
            n = max(n for n in range(20) if (x, CZ + side * n) in inside) - 1
            y = sheer(x) + 1
            if side < 0 or y - F > 3:
                k.set(x, y, CZ + side * n, 'stripped_jungle_log[axis=z]').set(x, y - 1, CZ + side * n, 'lantern[hanging=true]')
    for x in (14, 20, 38, 49):
        z = max(q for p, q in walk2 if p == x)
        k.fill(x, 1, z, x + 2, 1, z, 'stripped_birch_log[axis=x]').set(x, 2, z, 'light_blue_carpet').set(x + 1, 2, z, 'white_carpet').light(x + 2, 2, z)
    for x in (18, 25, 38):
        z = min(q for p, q in walk1 if p == x)
        for i in range(4):
            if k.empty(x + i, 1, z) and not k.empty(x + i, 1, z - 1):
                k.set(x + i, 1, z, 'birch_stairs[facing=north]')
    for x in (16, 23, 39, 44):
        z = max(q for p, q in r4 if p == x)
        k.set(x, F + 1, z, 'lantern')

    # the captain's desk, which is the post's
    k.fill(57, F, 15, 57, F, 22, 'jungle_slab[type=top]').set(57, F, 15, 'jungle_planks').set(57, F, 22, 'jungle_planks').set(57, F, 19, 'jungle_planks')
    for z, t in ((15, SHUT % 3), (17, OPEN), (18, OPEN), (20, 'black_candle[candles=1,lit=false]'), (21, OPEN)):
        k.set(57, F + 1, z, t)
    k.light(57, F + 1, 19).chair(58, F, 18, 'west', 'jungle_stairs')
    k.set(59, F, 12, 'potted_flowering_azalea_bush').set(59, F, 27, 'decorated_pot').loot(59, F, 25, 'west')
    for z in range(9, 32):
        if (59, z) in inside and (59, z) in walk1:
            for y in range(1, 9):
                k.set(59, y, z, HOLE if z % 3 == 0 or y % 3 == 0 or y == 8 else k.roll())
    for z in (12, 20, 28):
        k.set(56, F - 2, z, 'lantern[hanging=true]')

    # outside: the anchor still holds it, and what was left over from the turning
    k.fill(5, 1, 4, 5, 8, 4, 'waxed_cut_copper').fill(3, 7, 4, 7, 7, 4, 'stripped_jungle_log[axis=x]').set(5, 7, 4, 'waxed_copper_block').set(5, 9, 4, 'waxed_copper_block')
    for side, way in ((-1, 'west'), (1, 'east')):
        k.set(5 + side, 1, 4, 'waxed_cut_copper').set(5 + side * 2, 2, 4, 'waxed_cut_copper').set(5 + side * 2, 1, 4, 'waxed_cut_copper_stairs[facing=%s,half=top]' % BACK[way]).set(5 + side * 3, 3, 4, 'waxed_cut_copper')
        k.set(5 + side * 3, 2, 4, 'waxed_cut_copper_stairs[facing=%s,half=top]' % BACK[way]).set(5 + side * 3, 4, 4, 'waxed_cut_copper_stairs[facing=%s,half=bottom]' % way)
    for z in range(5, 12):
        if k.empty(5, 9, z):
            k.set(5, 9, z, 'iron_chain[axis=z]')
    for x, z in k.plan(lambda x, z: 1 <= x <= 11 and (1 <= z <= 12 or 33 <= z <= 38)) - hull - k.skirt(hull):
        k.set(x, 0, z, 'grass_block')
        if z < 13 and k.empty(x, 1, z) and k.rng.random() < 0.55:
            k.grow(x, 1, z, k.rng.choice(('fern', 'short_grass', 'azure_bluet', 'cornflower', 'short_grass')))
    k.plate(3, 1, 2, 'north')
    k.fill(1, 1, 36, 6, 1, 38, 'stripped_jungle_log[axis=x]').fill(1, 2, 37, 6, 2, 38, 'stripped_jungle_log[axis=x]').fill(2, 3, 38, 5, 3, 38, 'stripped_jungle_log[axis=x]')
    k.set(1, 2, 36, 'potted_fern').plate(3, 2, 36, 'north')
    for x, z in wall:
        if x == 60 and k.get(x, 5, z) != WHITE:
            for y in range(3, 9):
                k.set(x, y, z, CARVED if y == 8 else k.roll() if y % 3 and z % 5 not in (0, 4) else HOLE)

    # words
    k.note(28, 1, 34, 'The Floor', 'This is the chart. It is read by walking on it. Please do.', 'Every plant on the list is marked where somebody found it. Line 212 says there is water here. There is. A clerk was sent to look and he took '
           'a towel.', facing='east')
    k.note(47, F, 23, 'The Pen', 'The pen draws whatever the ship has seen. The ship has been up there since the last trip, so the coast stops at the pen.', 'The white part is shelved under Later.', facing='east')
    k.note(59, F, 20, 'The Roof', 'The ship was turned over to dry. The room was needed before the ship was dry, so it was shelved here as a roof.', 'It has never leaked. It leaked all the time when it was a ship.',
           facing='west')

    # the ways in
    k.air(29, 1, 34, 35, 9, 39).fill(29, 0, 37, 35, 0, 39, CUT).fill(28, 1, 38, 28, 10, 39, WHITE).fill(36, 1, 38, 36, 10, 39, WHITE).fill(28, 10, 38, 36, 10, 39, CARVED)
    k.fill(29, 1, 2, 35, 6, 2, WHITE).air(30, 1, 1, 34, 5, 3).fill(30, 0, 1, 34, 0, 3, CUT).fill(29, 6, 2, 35, 6, 2, CARVED)
    k.label(32, 7, 2, STAR, cord=1)
    for x, z in ((23, 25), (20, 23), (45, 29), (43, 26)):
        k.hang(x, z)
    return k.lean().settle()


# 3. The long scroll

SCROLL = ['n...n', 'nyyyn', 'nbbyn', 'nybbn', 'n...n']


def scroll_room(c):
    """The room of the long scroll. The building is a scroll laid in a cradle of white piers, and inside one sheet of paper runs from a roll as high as a house at one end over the tables
    and over the heads of the people in the door to a roll at the other end. The windows are cut like lines of writing."""
    k = Room(c.build('library_room_3', (64, 36, 40), 'the room of the long scroll, which is one sheet and one sentence. The building is a scroll in a cradle, the windows are lines of writing '
                     'and a red ribbon marks the place'))
    CY, CZ, R = 14, 20, 16.5
    PAPER, INK = 'smooth_sandstone', 'polished_blackstone_button[face=floor,facing=%s]'
    away = lambda y, z: math.hypot(y - CY, z - CZ)  # noqa: E731

    # the ground and the solid back against the hall
    for x in range(2, 62):
        for z in range(1, 40):
            in_ = abs(z - CZ) <= 10
            k.set(x, 0, z, CUT if not in_ else 'birch_planks' if (x // 2 + z // 2) % 2 else 'bamboo_planks')
    k.fill(3, 1, 31, 60, CY, 39, ASH)

    # the roll itself: paper below, green tile above, and writing cut out of it for windows
    lines = {}
    for n, x0 in enumerate((7, 16, 41, 50)):
        for row in range(1, 13):
            x, end = x0, x0 + (7 if row != 7 else 3)
            while x <= end:
                word = min(k.rng.randint(1, 3), end - x + 1)
                lines.setdefault(row, set()).update(range(x, x + word))
                x += word + 1

    def writing(x, y, z):
        s = math.atan2(max(0.0, y + 0.5 - CY), CZ - z) * R
        return 'glass' if s % 3.4 < 1.9 and x in lines.get(int(s // 3.4), ()) else TILE
    for x in range(3, 61):
        for z in range(3, 38):
            for y in range(1, CY):
                d = away(y, z)
                if d <= R - 1.1:
                    k.set(x, y, z, 'air')
                elif d <= R + 0.4:
                    ends = [e for e in (14, 23, 48, 57) if e - 8 < x <= e]
                    line = y in (4, 6, 8, 10, 12) and z < CZ and ends
                    k.set(x, y, z, 'ochre_froglight[axis=y]' if line and x == ends[0] - y % 5 else 'jungle_planks' if line and x < ends[0] - y % 5 and (x * 5 + y * 3) % 7 > 1 else PAPER)
            for y in range(CY, CY + 17):
                if away(y, z) <= R - 1:
                    k.set(x, y, z, 'air')
    k.cover(lambda x, z: CY + math.sqrt(R * R - (z - CZ) ** 2) if 3 <= x <= 60 and abs(z - CZ) < R - 0.2 else None, writing, lining=PAPER, drop=lambda x, z: CY if 3 < x < 60 else 99, hide=True)

    # the ends: the sheet wound round a stick with a gold knob
    for x0, step, way in ((3, -1, 'east'), (60, 1, 'west')):
        for z in range(2, 39):
            for y in range(1, CY + 18):
                d, a = away(y, z), math.atan2(y - CY, z - CZ) / TAU
                if d <= R + 0.9:
                    wound = (d / 3.1 - a) % 1.0
                    k.set(x0, y, z, TILE if d > R - 0.3 else 'jungle_planks' if wound < 0.3 else PAPER)
                if d <= 2.6:
                    k.set(x0 + step, y, z, 'stripped_jungle_log[axis=x]')
                if d <= 1.2:
                    k.set(x0 + 2 * step, y, z, 'gold_block')

    # the cradle
    for x in (4, 10, 16, 22, 28, 36, 42, 48, 54, 60):
        k.set(x, 1, 2, CARVED).fill(x, 2, 2, x, CY - 2, 2, PIER).set(x, CY - 1, 2, CARVED)
        k.set(x, CY - 1, 3, 'smooth_quartz_stairs[facing=north,half=top]')
    k.fill(3, CY, 1, 60, CY, 3, WHITE)
    for x in range(3, 61):
        k.set(x, CY, 0, 'smooth_quartz_stairs[facing=south,half=top]').set(x, CY + 1, 1, 'smooth_quartz_stairs[facing=south,half=bottom]').set(x, CY + 1, 2, WHITE)
        if not 28 <= x <= 36 and x not in (4, 10, 16, 22, 42, 48, 54, 60):
            k.set(x, 1, 2, 'smooth_sandstone_slab[type=bottom]')
        if not 28 <= x <= 36:
            k.set(x, 1, 1, 'smooth_sandstone_stairs[facing=south]').set(x, 0, 1, CUT)

    # the loose edge of the sheet, which has come off the roll and hangs over the door
    for x in range(25, 40):
        for z in range(0, 10):
            y = math.floor(26.4 - (9 - z) * 0.92)
            word = z % 2 == 1 and 26 <= x <= 38 and (x * 7 + z * 5) % 11 > 2 and z < 9
            k.set(x, y, z, '%s_stairs[facing=south]' % ('jungle' if word else PAPER))
            k.set(x, y - 1, z, PAPER)
        k.set(x, 19, 0, PAPER + '_slab[type=bottom]').set(x, 18, 0, PAPER)
    for x in (26, 38):
        k.fill(x, CY + 2, 2, x, 18, 2, 'iron_chain[axis=y]')

    # the stacks on the hall's side with a gallery on top
    F = 12
    for x in range(4, 60):
        k.fill(x, 1, 30, x, F - 2, 35, ASH).set(x, F - 1, 30, 'birch_slab[type=top]').fill(x, F - 1, 31, x, F - 1, 35, 'birch_planks')
        k.set(x, F, 30, 'birch_fence')
        for y in range(1, F - 1):
            k.set(x, y, 30, HOLE if x % 3 == 2 or y % 3 == 1 else k.roll())
        for y in range(F, F + 5):
            k.set(x, y, 35, HOLE if x % 4 == 0 or (y - F) % 2 else k.roll())
            k.soft(x, y, 36, ASH)
    for x in (26, 38):
        k.fill(x, 1, 30, x, F - 2, 30, HOLE).set(x, F - 1, 30, 'birch_planks').ladder(x, 29, 1, F - 1, 'north').air(x, F, 29, x, F + 2, 30)
    for x in range(6, 58, 7):
        if abs(x - 32) > 4:
            k.set(x, F + 1, 30, 'lantern')
    for x in (12, 45):
        k.fill(x, F, 33, x + 3, F, 33, 'birch_slab[type=top]').light(x, F + 1, 33).set(x + 1, F + 1, 33, OPEN).set(x + 3, F + 1, 33, SHUT % 3).chair(x + 1, F, 32, 'south').chair(x + 2, F, 32, 'south')

    # one sheet: a roll, a table, over the door, a table, a roll and back under the roof
    W0, W1 = 18, 22

    def sheet(points):
        '''Paper laid along a line of (x, y) spots, as thick as one block, closed where it is steep.'''
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            n = max(1, round(max(abs(x1 - x0), abs(y1 - y0)) * 3))
            for i in range(n + 1):
                k.fill(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), W0, round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), W1, PAPER)
    ease = lambda t: t * t * (3 - 2 * t)  # noqa: E731
    sheet([(12, 1), (22, 1)] + [(22 + i / 2, 1 + 7 * ease(i / 12)) for i in range(13)] + [(36 + i / 2, 8 - 7 * ease(i / 12)) for i in range(13)] + [(52, 1)])
    for x0, x1 in ((16, 27), (27, 37), (37, 48)):
        sheet([(x0 + (x1 - x0) * i / 24, 25 - 5.5 * (1 - (i / 12 - 1) ** 2)) for i in range(25)])
    sheet([(11, 12), (13, 14), (14, 18), (15, 23), (16, 25)])
    sheet([(53, 12), (51, 14), (50, 18), (49, 23), (48, 25)])
    for x in (16, 27, 37, 48):
        k.fill(x, 24, W0 - 1, x, 24, W1 + 1, 'stripped_jungle_log[axis=z]')
        for z in (W0 - 1, W1 + 1):
            k.chain(x, 25, z).set(x, 23, z, 'lantern[hanging=true]')
    for cx in (11, 53):
        for z in range(W0 - 1, W1 + 2):
            flat = z in (W0 - 1, W1 + 1)
            for x in range(cx - 5, cx + 6):
                for y in range(2, 13):
                    d = math.hypot(x - cx, y - 7)
                    if d <= 5.3:
                        wound = (d / 2.0 - math.atan2(y - 7, x - cx) / TAU) % 1.0
                        turn = int((math.atan2(y - 7, x - cx) / TAU % 1.0) * 14)
                        k.set(x, y, z, 'jungle_planks' if (wound < 0.36 if flat else d > 4.4 and turn % 2 and (turn * 3 + z) % 5) else PAPER)
        for z in (W0 - 3, W0 - 2, W1 + 2, W1 + 3):
            k.set(cx, 7, z, 'stripped_jungle_log[axis=z]')
            if z in (W0 - 2, W1 + 2):
                k.fill(cx, 1, z, cx, 6, z, 'stripped_jungle_log[axis=y]').set(cx - 1, 1, z, 'jungle_stairs[facing=east]').set(cx + 1, 1, z, 'jungle_stairs[facing=west]')
        k.fill(cx, 5, W1 + 3, cx, 9, W1 + 3, 'waxed_cut_copper').fill(cx - 2, 7, W1 + 3, cx + 2, 7, W1 + 3, 'waxed_cut_copper').set(cx, 7, W1 + 3, 'gold_block')
    for x in (27, 37):
        k.fill(x, 7, W0 - 1, x, 7, W1 + 1, 'stripped_jungle_log[axis=z]')
        for z in (W0 - 1, W1 + 1):
            k.fill(x, 1, z, x, 6, z, 'stripped_jungle_log[axis=y]').set(x, 8, z, 'lantern')

    # what is written on it
    for z in (W0, W1):
        for x in list(range(16, 23)):
            if k.rng.random() < 0.82:
                k.set(x, 2, z, INK % k.rng.choice(('north', 'east', 'east')))
        for x in range(29, 36):
            if k.rng.random() < 0.8:
                k.set(x, 7, z, 'polished_blackstone_button[face=ceiling,facing=%s]' % k.rng.choice(('north', 'east')))
    for x in (17, 45):
        k.fill(x, 1, 19, x + 4, 1, 21, 'white_stained_glass').fill(x, 0, 19, x + 4, 0, 21, 'sea_lantern')
    leaf = {'l': 'lime_carpet', 'g': 'green_carpet', 'b': 'light_blue_carpet'}
    for j, row in enumerate(('l.g.b', '.lglb', 'gggll', '.lglb', 'l.g.b')):
        for i, letter in enumerate(row):
            k.set(43 + i, 2, W0 + j, leaf.get(letter, 'air'))

    # the ribbon that keeps the place
    k.set(35, 8, 20, 'ochre_froglight[axis=y]').set(29, 8, 20, 'ochre_froglight[axis=y]')
    k.fill(21, 2, 20, 21, 19, 20, 'red_wool').set(20, 2, 20, 'red_carpet').set(22, 2, 20, 'red_carpet').set(21, 2, 21, 'red_carpet')
    for y in range(19, 26):
        if k.get(21, y, 20) == PAPER:
            break
        k.set(21, y, 20, 'red_wool')

    # seats, lamps, the desk of the post
    for x in (17, 19, 23, 42, 44, 46):
        k.chair(x, 1, W0 - 1, 'south').chair(x, 1, W1 + 1, 'north')
    for x in (18, 40, 47):
        k.light(x, 2, W0).light(x, 2, W1)
    k.fill(19, 1, 26, 23, 1, 26, 'birch_slab[type=top]').set(19, 1, 26, 'birch_planks').set(23, 1, 26, 'birch_planks').light(19, 2, 26).set(21, 2, 26, OPEN).set(22, 2, 26, 'black_candle[candles=2,lit=false]').set(23, 2, 26, 'potted_fern')
    k.chair(21, 1, 27, 'north', 'jungle_stairs')
    for x in list(range(5, 28)) + list(range(37, 59)):
        z = next(z for z in range(4, 20) if k.empty(x, 1, z) and k.empty(x, 2, z) and k.get(x, 1, z - 1) == PAPER)
        k.set(x, 1, z, HOLE if x % 3 == 0 else k.roll())
        if x % 3 == 0:
            k.set(x, 2, z, ['potted_fern', 'decorated_pot', 'lantern', 'potted_azalea_bush'])

    # the ways in
    k.fill(28, 1, 29, 36, 10, 39, WHITE).air(29, 1, 29, 35, 9, 39).fill(29, 0, 29, 35, 0, 39, CUT).fill(28, 1, 29, 28, 10, 29, PIER).fill(36, 1, 29, 36, 10, 29, PIER).set(28, 10, 29, CARVED).set(36, 10, 29, CARVED)
    k.set(32, 9, 34, 'lantern[hanging=true]')
    k.fill(29, 1, 5, 35, 6, 11, WHITE).air(30, 1, 4, 34, 5, 12).fill(30, 0, 0, 34, 0, 12, CUT)
    for x in list(range(5, 28)) + list(range(37, 59)):
        z = next(z for z in range(11, 3, -1) if k.empty(x, 1, z) and k.empty(x, 2, z))
        if x % 7 not in (0, 3):
            k.set(x, 0, z, 'grass_block').grow(x, 1, z, k.rng.choice(('fern', 'fern', 'large_fern', 'short_grass', 'blue_orchid', 'azure_bluet')))
        elif x % 7 == 3:
            k.plate(x, 1, z, 'north')
    k.loot(4, 1, 20, 'east').loot(57, F, 33, 'west', kind='barrel')
    k.note(27, 1, 29, 'The Long Scroll', 'This scroll is one sheet and one sentence. The verb is expected in the spring.', 'Please do not lose the place. It took eleven years to find.', facing='north')
    k.note(23, 1, 24, 'The Place', 'We are here.', 'A clerk once read all the way to the end. He glued the end to the beginning and went home early.', facing='north')
    k.note(56, F, 33, 'Spare Commas', 'Commas are kept up here. Take one only if you are going to stop.', facing='north')
    k.label(32, 5, 2, SCROLL, cord=1)
    for x, y, z in ((30, 9, 36), (34, 9, 36), (31, 5, 5), (33, 5, 5), (31, 7, 20), (33, 7, 20)):
        k.set(x, y, z, 'lantern[hanging=true]')
    for x, z in ((32, 9), (32, 14), (32, 27)):
        if k.empty(x, 14, z) and k.empty(x, 15, z):
            k.chain(x, 15, z).set(x, 14, z, 'lantern[hanging=true]')
    return k.settle()


# 4. The echo

RIPPLE = ['.bbb.', 'b...b', 'b.y.b', 'b...b', '.bbb.']


def echo_room(c):
    """The echo. Two round halls that have grown into each other, with an ear as high as a house at each far end and a chair in front of each ear. What is whispered in one chair is heard
    in the other. The floor shows the rings it makes on the way."""
    k = Room(c.build('library_room_4', (64, 38, 40), 'the echo, two round halls with an ear as high as a house at either end and a chair before each. What is said in one chair is heard in the '
                     'other. Somebody asked a question in one of them for years until he was answered, and it was him'))
    CZ, R, H, F = 20, 16.5, 12, 12
    WEST, EAST = 18, 46
    near = lambda x, z: min(math.hypot(x - WEST, z - CZ), math.hypot(x - EAST, z - CZ))  # noqa: E731
    halls = k.plan(lambda x, z: near(x, z) <= R)
    house = k.plan(lambda x, z: 25 <= x <= 39 and 28 <= z <= 38) - halls
    inside = halls - k.rim(halls | house)
    door = lambda x, z: 29 <= x <= 35 and z < 12  # noqa: E731

    # the floor: the rings of two whispers that run through each other
    for x, z in halls | house:
        a, b = math.hypot(x - 12, z - CZ), math.hypot(x - 52, z - CZ)
        s = math.cos(a * TAU / 4) + math.cos(b * TAU / 4)
        k.set(x, 0, z, WHITE if s > 0.75 else 'light_blue_concrete_powder' if s > 0 else 'light_blue_concrete' if s > -0.9 else 'cyan_concrete')
    for x in range(21, 44):
        if x % 4 == 0:
            k.set(x, 0, CZ, 'sea_lantern')
    for x, z in house:
        k.set(x, 0, z, CUT)

    # walls, piers and two domes full of small holes
    k.dress(house, 17, [(24, 37), (40, 37), (24, 31), (40, 31)], joined=halls)
    piers = [p for cx in (WEST, EAST) for p in k.round_piers(halls, cx, CZ, R + 1, 16) if abs(p[0] - 32) > 6 and not (p[1] > 30 and 22 < p[0] < 42)]
    k.dress(halls, H, piers + [(28, 8), (36, 8)], door)
    for x, z in inside:
        k.air(x, 1, z, x, 36, z)
    for x, z in k.rim(halls | house) & halls:
        if z < 17 and k.get(x, 5, z) != WHITE and not 26 < x < 38:
            k.fill(x, 3, z, x, H - 3, z, 'glass')
    holes = [(2.35 * math.sqrt(i) * math.cos(i * 2.39996), 2.35 * math.sqrt(i) * math.sin(i * 2.39996)) for i in range(1, 58)]

    def star(x, y, z):
        cx = WEST if math.hypot(x - WEST, z - CZ) <= math.hypot(x - EAST, z - CZ) else EAST
        turned = (x - cx) * (1 if cx == WEST else -1)
        return 'glass' if any(math.hypot(turned - a, z - CZ - b) < 1.05 for a, b in holes) else TILE

    def domes(x, z):
        d = near(x, z)
        return H + 0.5 + 1.04 * math.sqrt((R + 1.2) ** 2 - d * d) if d < R + 0.8 else None
    k.cover(domes, star, lining=WHITE, drop=lambda x, z: H + 1, hide=True)
    for cx in (WEST, EAST):
        k.disc(cx, 31, CZ, 1.6, 'waxed_cut_copper').set(cx, 32, CZ, 'waxed_copper_block').set(cx, 33, CZ, 'gold_block').set(cx, 34, CZ, 'lightning_rod[facing=up]')

    # the ears, and the chairs in front of them on the first of the rings
    for face, cx, step in ((3, 12, 1), (61, 52, -1)):
        for z in range(CZ - 9, CZ + 10):
            for y in range(1, 18):
                r = math.hypot(z - CZ, y - 7)
                if r > 9.4:
                    continue
                deep = face + step * round(4.5 * (r / 9) ** 2)
                turn = math.atan2(y - 7, z - CZ) / TAU * 12 % 1.0
                rib = r * math.sin(min(turn, 1 - turn) / 12 * TAU) < 0.6 and r > 3.4
                skin = 'pearlescent_froglight[axis=x]' if r < 1.3 else 'gold_block' if r < 2.3 else 'waxed_cut_copper' if r > 8.5 or rib else WHITE
                back = min((x for x in range(64) if (x, z) in inside), key=lambda x: abs(x - face)) if any((x, z) in inside for x in range(64)) else face
                for x in range(min(back, deep), max(back, deep) + 1):
                    if (x, z) in inside:
                        k.set(x, y, z, skin if x == deep else ASH)
        for x in range(cx - 7, cx + 8):
            for z in range(CZ - 7, CZ + 8):
                d = math.hypot(x - cx, z - CZ)
                h = half(3.2 - max(0, d - 1.2) * 0.58)
                if d <= 6.6 and h > 0 and (x, z) in inside and k.empty(x, 1, z):
                    kind = 'smooth_quartz' if round(d) % 2 else 'prismarine_brick'
                    for y in range(1, math.ceil(h) + 1):
                        k.set(x, y, z, (kind + '_slab[type=bottom]') if y == math.ceil(h) and h % 1 else kind if kind == 'smooth_quartz' else 'prismarine_bricks')
        k.chair(cx, 4, CZ, 'east' if step > 0 else 'west', 'birch_stairs')
        for z, way in ((CZ - 1, 'north'), (CZ + 1, 'south')):
            k.set(cx, 4, z, 'birch_trapdoor[facing=%s,half=bottom,open=true]' % way) if k.get(cx, 3, z) else None

    # a gallery all the way round, from ear to ear
    (r0, r1, r2, r3), _ = k.layers(halls, 4)
    ear = lambda x, z: (x < 11 or x > 53) and abs(z - CZ) < 10.5  # noqa: E731
    walk = {p for p in (r0 | r1 | r2 | r3) & inside if not ear(*p)}
    for x, z in walk:
        k.set(x, F - 1, z, WHITE if (x, z) in r3 else 'birch_planks')
        if (x, z) in r3:
            k.set(x, F, z, 'waxed_oxidized_copper_bars').set(x, F - 2, z, 'smooth_quartz_slab[type=top]')
    for x, z in walk:
        if any(ear(x + a, z + b) for a, b in N4) and (x, z) not in r3:
            k.set(x, F, z, 'waxed_oxidized_copper_bars')
    for px, pz in piers:
        x, z = min(r3, key=lambda p: math.hypot(p[0] - px, p[1] - pz))
        if (x, z) in walk and not 27 <= x <= 37:
            k.fill(x, 1, z, x, F - 2, z, PIER).set(x, 1, z, CARVED).set(x, F - 2, z, CARVED).set(x, F, z, 'smooth_quartz').set(x, F + 1, z, 'lantern')
            if z < CZ:
                k.set(x, F - 3, z + 1, 'lantern[hanging=true]') if not k.empty(x, F - 2, z + 1) else None
    south = [p for p in r1 if p[1] > CZ and not 24 < p[0] < 40 and not ear(*p)]
    for cx in (WEST, EAST):
        side = sorted((p for p in south if (p[0] < 32) == (cx == WEST)), key=lambda p: math.atan2(p[1] - CZ, p[0] - cx))
        k.stack(side, 1, F - 3)
        for n in (4, len(side) - 6):
            x, z = side[n]
            k.set(x, F, z, 'potted_fern')

    # over the hall's door the desk of whoever says hush, over the quay door a balcony with a stair to either side
    for x, z in house - k.rim(halls | house):
        k.air(x, 1, z, x, 15, z)
        if near(x, z) > R + 0.8:
            k.set(x, 16, z, 'birch_planks')
    deck = {(x, z) for x, z in (inside | house) - k.rim(halls | house) if z >= 27 and 22 <= x <= 42} | {p for p in walk if p[1] > 27 and 22 <= p[0] <= 42}
    for x, z in deck:
        k.air(x, F, z, x, 15, z)
        edge = z == 27 or x in (22, 42) and (x, z) not in r1 | r2 and z < 33
        k.set(x, F - 1, z, WHITE if edge else 'birch_planks').set(x, F, z, 'waxed_oxidized_copper_bars' if edge else 'air')
        if edge:
            k.set(x, F - 2, z, 'smooth_quartz_slab[type=top]')
        elif (k.get(x, F - 2, z) or '').startswith('smooth_quartz_slab'):
            k.set(x, F - 2, z, 'air')
    for x in (22, 27, 37, 42):
        k.fill(x, 1, 27, x, F - 2, 27, PIER).set(x, 1, 27, CARVED).set(x, F - 2, 27, CARVED).set(x, F, 27, 'smooth_quartz').set(x, F + 1, 27, 'lantern')
    for x in range(30, 35):
        for z in range(12, 18):
            if (x, z) in inside:
                k.set(x, F - 1, z, WHITE if z == 17 else 'birch_planks').set(x, F, z, 'waxed_oxidized_copper_bars' if z == 17 else 'air').set(x, F - 2, z, 'smooth_quartz_slab[type=top]' if z == 17 else 'air')
    for z in range(17, 28):
        up = (0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0)[z - 17]
        for x in range(30, 35):
            k.set(x, F - 1, z, WHITE).set(x, F, z, 'air').set(x, F - 2, z, 'air')
            if up:
                k.set(x, F, z, WHITE if up == 2 else 'smooth_quartz_slab[type=bottom]')
        for x in (30, 34):
            k.set(x, F, z, WHITE if up else 'air').set(x, F + (up > 0), z, 'waxed_oxidized_copper_bars')
    for x, way in ((20, 'east'), (44, 'west')):
        k.flight(x, 1, 15 if way == 'east' else 16, way, 10, 2, 'smooth_quartz_stairs', head=5)
        step = 1 if way == 'east' else -1
        for i in range(10):
            for z in (14, 17):
                if k.empty(x + step * i, i + 1, z):
                    k.set(x + step * i, i + 1, z, WHITE).set(x + step * i, i + 2, z, 'waxed_oxidized_copper_bars')
        k.fill(x + step * 9, 1, 14, x + step * 9, 9, 14, PIER).fill(x + step * 9, 1, 17, x + step * 9, 9, 17, PIER)
    k.cover(lambda x, z: 18 + min(x - 23.5, 40.5 - x) * 0.55 if 24 <= x <= 40 and 27 <= z <= 39 and near(x, z) > R + 0.8 else None, lining=WHITE, drop=lambda x, z: 17)
    for x in (26, 27, 28, 36, 37, 38):
        k.stack([(x, 37)], 1, 8, first=x % 3)
        k.fill(x, F, 37, x, F + 3, 37, HOLE)
    k.fill(30, F, 29, 34, F, 29, 'birch_slab[type=top]').set(30, F, 29, 'birch_planks').set(34, F, 29, 'birch_planks').light(30, F + 1, 29).set(32, F + 1, 29, 'bell[attachment=floor,facing=north]').set(33, F + 1, 29, OPEN)
    k.chair(32, F, 30, 'north', 'birch_stairs').set(29, F, 36, 'potted_azalea_bush').set(35, F, 36, 'decorated_pot').set(32, 15, 32, 'lantern[hanging=true]').loot(32, F, 37, 'north')

    # the ways in, and the label between the two halls
    k.fill(28, 1, 38, 36, 10, 39, WHITE).air(29, 1, 36, 35, 9, 39).fill(29, 0, 28, 35, 0, 39, CUT).set(32, F - 2, 33, 'lantern[hanging=true]')
    for x, z in k.plan(lambda x, z: 27 <= x <= 37 and 8 <= z <= 13):
        if near(x, z) > R - 1.6:
            k.fill(x, 1, z, x, F - 2 if (x, z) in inside else H, z, WHITE).set(x, 0, z, CUT)
    k.air(30, 1, 6, 34, 6, 13).fill(30, 0, 0, 34, 0, 12, CUT).fill(29, 7, 8, 35, 7, 8, CARVED)
    k.fill(28, 13, 7, 36, 13, 7, WHITE).fill(28, 14, 7, 36, 14, 7, 'quartz_slab').label(32, 5, 7, RIPPLE, cord=0)

    # lamps on long chains, window seats, words
    for cx, turn in ((WEST, 1), (EAST, -1)):
        for i in range(9):
            a = i * 2.39996
            x, z, y = cx + turn * round((3 + i * 0.85) * math.cos(a)), CZ + round((3 + i * 0.85) * math.sin(a)), 24 - i
            if k.empty(x, y, z) and k.empty(x, y - 1, z):
                k.set(x, y, z, 'lantern[hanging=true]').chain(x, y + 1, z)
    for x, z in r1:
        if z < 13 and not 25 < x < 39 and k.empty(x, 1, z) and k.get(x, 5, z) != WHITE:
            k.set(x, 1, z, 'birch_slab[type=bottom]')
            if k.rng.random() < 0.3:
                k.set(x, 1, z, 'birch_planks').set(x, 2, z, k.rng.choice((OPEN, SHUT % 2, 'potted_fern', 'light_blue_carpet')))
    for x in (11, 53):
        k.set(x, 4, 22, 'air')
    k.set(14, 1, 26, 'air')
    k.note(20, 1, 24, 'The West Chair', 'Sit down and say something. It comes out at the other chair, so keep it short.', 'Please do not say anything about the post.', facing='east')
    k.note(44, 1, 24, 'The East Chair', 'A reader asked a question in the other chair every day for nine years. Last week somebody answered. It was him.', 'They get on well. He runs.', facing='west')
    k.note(31, F, 31, 'Hush', 'Please be quiet. The room says everything again and it has no manners.', facing='south')

    # outside: two basins that make rings of their own, and green in the corners by the hall
    outside = k.plan(lambda x, z: True) - halls - house - k.skirt(halls | house)
    for x, z in outside:
        if z < 7 and 21 <= x <= 43 and not 29 <= x <= 35:
            rim = any((x + a, z + b) not in outside for a, b in N8) or x in (28, 36) or z == 0
            k.set(x, 0, z, CUT if rim else 'water')
            if rim:
                k.set(x, 1, z, 'smooth_sandstone_slab[type=bottom]') if z > 0 else None
            elif (x + z) % 3 == 0:
                k.set(x, 1, z, 'lily_pad')
        elif z > 31 and k.empty(x, 1, z):
            k.set(x, 0, z, 'grass_block')
            if k.rng.random() < 0.6:
                k.grow(x, 1, z, k.rng.choice(('fern', 'fern', 'large_fern', 'short_grass', 'azure_bluet', 'flowering_azalea')))
    return k.lean().settle()


# 5. The copyists

QUILL = ['....b', '..bb.', '.bb..', '.n...', 'n....']
HERON = (['..bb...', '.ybb...', '...b...', '...bbb.', '...lbbb', '....n..', '...nn..'],
         ['..bb...', '.ybb..b', '...b.bb', '...bbbb', '...lbb.', '...n.n.', '..nn.nn'],
         ['.bb...b', 'ybb..bb', '..b..b.', '..bbbbb', '..lbbb.', '..n.n..', '.n.n...'],
         ['.bb.y..', '..b.y.b', '..b.y.b', '..bbbbb', '...nnn.', '..n.n..', 'ccccccc'],
         ['...y...', '...yy..', 'b..yyy.', 'bb.y..b', '.bnnnbb', '..nnnn.', 'ccccccc'])


def copy_room(c):
    """Forty desks. Everybody copies from the desk in front of him, the first from a heron that has left. The pages hang in the light of a roof like a saw, and from left to right the
    heron turns into a ship."""
    k = Room(c.build('library_room_5', (64, 33, 40), 'the copyists. Forty desks stand in a row that goes down one side of the room and up the other, and everybody copies from the desk in '
                     'front. The first page is a heron. The last is a ship, and it was shelved with the ships'))
    H, TOOTH, F = 19, 12, 11
    hall = k.plan(lambda x, z: 2 <= x <= 61 and 3 <= z <= 38)
    inside = hall - k.rim(hall)

    def level(x):
        """Where somebody stands at x: the room is a valley with the way through at the bottom."""
        return 7 if x < 8 or x > 56 else 6 - (x - 8) // 4 if x < 28 else 2 + (x - 37) // 4 if x > 36 else 1

    # floor, walls and a roof like a saw, with glass on every steep side
    for x, z in hall:
        k.set(x, 0, z, 'birch_planks' if (x + z) % 2 else 'stripped_birch_log[axis=x]')
    piers = [(x, 2) for x in (2, 14, 26, 38, 50, 61)] + [(x, z) for x in (1, 62) for z in (3, 11, 19, 27, 35)]
    k.dress(hall, H, piers, lambda x, z: 29 <= x <= 35 and z < 4)
    for x, z in inside:
        k.air(x, 1, z, x, 32, z)
    slope = lambda x: 29.5 - ((x - 2) % TOOTH) * 0.8 if x < 62 else None  # noqa: E731
    k.cover(lambda x, z: slope(x) if 2 <= x <= 61 and 2 <= z <= 39 else None, lining='birch_planks', riser=lambda x, y, z: WHITE if z % 6 == 2 or y == 24 else 'glass')
    for x in range(2, 62):
        for y in range(H + 1, math.ceil(slope(x)) - 1):
            edge = y >= math.ceil(slope(x)) - 2 or (x - 2) % TOOTH in (0, 11)
            k.set(x, y, 3, WHITE if edge or (x - 2) % 4 == 0 else 'glass').set(x, y, 38, ASH)
            if x == 2:
                for z in range(3, 39):
                    k.set(x, y, z, WHITE if z % 6 == 2 or y == 24 else 'glass')
    for y in range(H + 1, 21):
        k.fill(61, y, 3, 61, y, 38, ASH)
    for x in range(3, 61):
        if k.get(x, 5, 3) != WHITE:
            for y in range(3, H):
                k.set(x, y, 3, WHITE if (x - 2) % 4 == 0 or y == 11 else 'glass')
    for x0 in (2, 61):
        for z in range(13, 26):
            if k.get(x0, 9, z) != WHITE:
                for y in range(9, H):
                    k.set(x0, y, z, WHITE if z % 4 == 3 or y == 14 else 'glass')
    # the valley: five steps up on either side with a wide stair in the middle, and room for things to go wrong underneath
    for x in range(3, 61):
        n = level(x)
        up = 'west' if x < 32 else 'east'
        first = n > 1 and level(x + (1 if x < 32 else -1)) < n
        for z in range(4, 34):
            if n == 1:
                continue
            aisle = 17 <= z <= 20
            k.set(x, n - 1, z, 'light_blue_wool' if z in (18, 19) and x in range(3, 61) else 'smooth_quartz' if aisle else 'birch_planks' if first else 'bamboo_planks' if (x + z) % 2 else 'birch_planks')
            k.fill(x, 1, z, x, n - 2, z, 'birch_planks' if n > 2 and (first or z in (4, 33)) else 'air') if n > 2 else None
        if first:
            for z in range(17, 21):
                k.set(x + (1 if x < 32 else -1), n - 1, z, 'smooth_quartz_stairs[facing=%s]' % up)
        for z in (33,):
            for y in range(1, n):
                k.set(x, y, z, HOLE if x % 2 or y == n - 1 else k.roll())
    for x in range(29, 36):
        for z in range(4, 39):
            k.set(x, 0, z, CUT if x in (29, 35) else SAND)

    # forty desks, and everybody looks at the back of the one before him
    for i in range(10):
        x = 8 + 4 * i if i < 5 else 37 + 4 * (i - 5)
        y = level(x)
        for j, z in enumerate((5, 11, 22, 28)):
            k.fill(x, y, z, x, y, z + 3, 'birch_slab[type=top]').set(x, y, z, 'birch_planks').set(x, y, z + 3, 'birch_planks')
            k.light(x, y + 1, z).set(x, y + 1, z + 1, OPEN).set(x, y + 1, z + 2, OPEN if k.rng.random() < 0.55 else 'black_candle[candles=%d,lit=false]' % k.rng.randint(1, 3))
            if k.rng.random() < 0.5:
                k.set(x, y + 1, z + 3, k.rng.choice((SHUT % 3, SHUT % 4, 'potted_fern', 'decorated_pot')))
            k.chair(x + 1, y, z + 1, 'west').set(x + 1, y, z + 2, 'birch_stairs[facing=east]')
    x, y = 45, level(45)
    k.set(x, y, 24, 'jungle_log[axis=y]').set(x, y + 1, 24, 'flowering_azalea').set(x, y + 1, 23, 'azalea').plate(x, y + 1, 22, 'west')
    k.chair(21, level(21), 12, 'north').chair(21, level(21), 13, 'north')
    for n in range(4):
        k.set(13, level(13) + n // 2, 29, WHITE if n % 2 else WHITE)
    k.set(13, level(13) + 2, 29, 'quartz_slab')

    # the first place: an empty perch, and the desk of the post that looks at it
    y = 7
    k.fill(3, y, 17, 5, y, 20, 'smooth_quartz_slab[type=bottom]').fill(3, y, 18, 4, y, 19, WHITE).set(3, y + 1, 18, 'smooth_quartz_slab[type=bottom]').set(3, y + 1, 19, 'smooth_quartz_slab[type=bottom]').set(4, y + 1, 18, 'white_carpet')
    k.plate(5, y, 21, 'east').fill(6, y, 9, 6, y, 13, 'jungle_slab[type=top]').set(6, y, 9, 'jungle_planks').set(6, y, 13, 'jungle_planks').light(6, y + 1, 9).set(6, y + 1, 11, OPEN).set(6, y + 1, 12, 'black_candle[candles=2,lit=false]')
    k.chair(7, y, 11, 'west', 'jungle_stairs').set(3, y, 5, 'potted_flowering_azalea_bush').set(3, y, 31, 'decorated_pot')
    # the last place: a tray for what is finished
    for z in (18, 19):
        k.set(59, y, z, HOLE).set(60, y, z, HOLE).set(60, y + 1, z, BALE).set(59, y + 1, z, OPEN)
    k.loot(60, y, 24, 'west').plate(60, y, 21, 'west')

    # the pages, hung up to dry in the light. Each was copied from the one before
    paint = {'b': 'blue_stained_glass', 'l': 'light_blue_stained_glass', 'c': 'cyan_stained_glass', 'y': 'yellow_stained_glass', 'n': 'brown_stained_glass'}
    for n, rows in enumerate(HERON):
        cx = 8 + TOOTH * n
        k.fill(cx - 4, 11, 21, cx + 4, 19, 21, 'white_stained_glass').picture(cx - 3, 12, 21, 'south', rows, paint)
        k.fill(cx - 4, 20, 21, cx + 4, 20, 21, 'stripped_jungle_log[axis=x]')
        k.fill(cx - 2, 20, 21, cx + 2, 20, 21, 'ochre_froglight[axis=x]')
        for dx in (-3, 3):
            k.chain(cx + dx, 21, 21)

    # the gallery along the hall's side, over the shelves
    for x in range(3, 61):
        k.fill(x, F - 1, 34, x, F - 1, 37, 'birch_planks').set(x, F, 34, 'birch_fence').set(x, F - 2, 34, 'birch_slab[type=top]')
        for y in range(1, F - 2):
            k.set(x, y, 37, HOLE if x % 3 == 0 or y % 3 == 0 else k.roll())
        for y in range(F, F + 7):
            k.set(x, y, 37, HOLE if x % 4 == 0 or (y - F) % 3 == 2 else k.roll())
        if x % 8 == 4 and not 28 <= x <= 36:
            k.fill(x, 1, 34, x, F - 2, 34, PIER).set(x, 1, 34, CARVED).set(x, F, 34, 'birch_planks').set(x, F + 1, 34, 'lantern').set(x, F - 2, 35, 'lantern[hanging=true]')
    for x in (4, 58):
        k.flight(x, 7, 30, 'south', 4, 2, 'birch_stairs')
        k.air(x, F, 34, x + 1, F + 2, 34)
    for x in (22, 42):
        k.fill(x, F, 37, x, F + 6, 37, HOLE).ladder(x, 36, F, F + 6, 'north')

    # under the steps: the mistakes on one side, the ink on the other
    for x0, x1 in ((5, 6), (57, 58)):
        k.air(x0, 1, 33, x1, 3, 33)
    for x in range(3, 20):
        n = level(x)
        for z in range(5, 33):
            k.air(x, 1, z, x, n - 2, z)
    for x in range(45, 61):
        n = level(x)
        for z in range(5, 33):
            k.air(x, 1, z, x, n - 2, z)
    for x in (12, 8, 52, 56):
        for z in (12, 24):
            k.fill(x, 1, z, x, level(x) - 2, z, 'stripped_birch_log[axis=y]')
    for z in range(6, 32):
        for y in range(1, 6):
            k.set(3, y, z, HOLE if z % 3 == 0 or y % 3 == 0 else k.roll())
    # a study that was copied upside down
    k.set(6, 5, 9, 'birch_fence').set(6, 4, 9, 'birch_planks').set(6, 5, 8, 'birch_stairs[facing=north,half=top]').set(6, 5, 10, 'birch_stairs[facing=south,half=top]').set(5, 4, 9, 'birch_slab[type=bottom]').set(7, 4, 9, 'birch_slab[type=bottom]')
    k.set(6, 1, 9, 'lantern').set(8, 1, 18, 'birch_door[facing=east,half=lower,hinge=left,open=false]').set(8, 2, 18, 'birch_door[facing=east,half=upper,hinge=left,open=false]')
    k.fill(5, 1, 14, 5, 1, 16, 'birch_slab[type=top]').set(5, 2, 14, OPEN).set(5, 2, 15, 'potted_cactus').plate(5, 2, 16, 'east').set(4, 5, 22, 'lantern[hanging=true]').set(10, 4, 28, 'lantern[hanging=true]').set(14, 3, 18, 'lantern[hanging=true]')
    k.loot(17, 1, 8, 'west', kind='barrel')
    # the ink well
    for x in range(52, 59):
        for z in range(15, 22):
            r = math.hypot(x - 55, z - 18)
            if r < 1.6:
                k.set(x, 0, z, 'black_concrete').set(x, 1, z, 'black_stained_glass')
            elif r < 2.7:
                k.set(x, 1, z, 'smooth_quartz')
    k.set(53, 2, 17, 'lantern').set(57, 2, 19, 'lantern').set(50, 3, 22, 'lantern[hanging=true]').set(47, 2, 14, 'lantern[hanging=true]')
    k.set(53, 1, 26, 'barrel[facing=up]').set(54, 1, 26, 'barrel[facing=up]').set(53, 2, 26, 'black_candle[candles=4,lit=false]').set(59, 1, 10, 'barrel[facing=up]').set(59, 1, 11, 'cauldron').set(58, 5, 18, 'lantern[hanging=true]').set(52, 3, 9, 'lantern[hanging=true]').set(57, 5, 28, 'lantern[hanging=true]')

    # the ways in and the words
    k.fill(28, 1, 38, 36, 10, 39, WHITE).air(29, 1, 37, 35, 9, 39).fill(29, 0, 37, 35, 0, 39, CUT)
    k.fill(29, 1, 3, 35, 6, 3, WHITE).air(30, 1, 2, 34, 5, 3).fill(30, 0, 1, 34, 0, 3, CUT).fill(29, 6, 3, 35, 6, 3, CARVED)
    k.fill(27, 7, 3, 37, 18, 3, 'glass')
    k.label(32, 8, 3, QUILL, cord=2)
    k.note(28, 1, 35, 'Forty Desks', 'Everybody here copies from the desk in front of him. Desk one copies from a heron.', 'Please do not wake desk seventeen. He is the only one who is not behind.', facing='north')
    k.note(5, 7, 22, 'The Original', 'The heron left on the first day. Desk one has been working from memory.', facing='east')
    k.note(59, 7, 22, 'Desk Forty', 'Handed in as a heron. Shelved as a ship.', 'It floats, so nobody has complained.', facing='west')
    k.note(7, 1, 31, 'Mistakes', 'Every mistake is kept. They are asked for more often than the originals.', facing='south')
    for x, z in ((16, 6), (17, 11), (17, 26), (17, 31), (47, 29), (30, 15), (31, 18)):
        k.hang(x, z)
    return k.lean().settle()


# 6. The wet room

DROP = ['..b..', '..b..', '.bbb.', 'blbbb', '.bbb.']


def wet_room(c):
    """The wet room. What was fished out of the harbour was wet when it came, so it is kept wet. The shelves stand in two tanks as high as the room, the pillars are glass and full of
    water and the roof is a pond with lilies, whose glass bottom is the ceiling."""
    k = Room(c.build('library_room_6', (64, 27, 40), 'the wet room. The scrolls in here were fished out of the harbour and are kept the way they were found. The shelves stand in tanks, the '
                     'ceiling is the bottom of a pond, and there are towels'))
    CZ, H, ROOF = 20, 17, 19
    shape = k.plan(lambda x, z: 2 <= x <= 61 and 3 <= z <= 37 and abs(x - 31.5) + abs(z - 20) <= 41)
    inside = shape - k.rim(shape)
    tank = {side: {(x, z) for x, z in inside if 8 <= z <= 31 and (x <= 11 if side == 'west' else x >= 52)} for side in ('west', 'east')}
    pond = k.plan(lambda x, z: 15 <= x <= 48 and 9 <= z <= 30)
    dive = k.plan(lambda x, z: 53 <= x <= 58 and 13 <= z <= 22)
    door = lambda x, z: 29 <= x <= 35 and z < 4  # noqa: E731

    # a floor of waves, the walls, and the curtain of water before the glass
    for x, z in shape:
        w = math.sin(z * 0.55 + math.sin(x * 0.4) * 1.6)
        k.set(x, 0, z, 'dark_prismarine' if w > 0.55 else 'prismarine_bricks' if w > -0.5 else 'prismarine')
    for x in range(29, 36):
        for z in range(3, 40):
            k.set(x, 0, z, WHITE if x in (29, 35) or z % 7 == 3 else SAND)
    k.dress(shape, H, [(x, 2) for x in (8, 14, 21, 28, 36, 43, 50, 56)] + [(x, z) for x in (1, 62) for z in (10, 16, 24, 30)], door, slim=lambda x, z: True)
    for x, z in inside:
        k.air(x, 1, z, x, H - 1, z).set(x, H, z, 'glass' if (x, z) in pond else WHITE).set(x, H + 1, z, SAND if (x + z) % 5 else CUT)
    for x, z in k.rim(shape):
        if k.get(x, 5, z) != WHITE and (z == 3 or x in (2, 61) and 9 < z < 30):
            for y in range(3, H - 1):
                k.set(x, y, z, 'glass' if y != 10 else WHITE)
    for a, b in ((14, 27), (37, 50)):
        k.fill(a, H + 1, 0, b, H + 1, 2, WHITE).fill(a, H, 0, b, H, 0, WHITE).fill(a, H, 2, b, H, 2, WHITE).fill(a - 1, H, 0, a - 1, H + 1, 2, WHITE).fill(b + 1, H, 0, b + 1, H + 1, 2, WHITE)
        k.fill(a, H + 1, 1, b, H + 1, 1, 'water').fill(a, 1, 1, b, H, 1, 'water[level=8]').fill(a, 0, 1, b, 0, 1, 'water').fill(a, 0, 0, b, 0, 0, CUT).fill(a, 0, 2, b, 0, 2, CUT)
        k.fill(a - 1, H + 2, 0, b + 1, H + 2, 2, 'smooth_quartz_slab[type=bottom]')
        for x in (a - 1, b + 1):
            k.fill(x, 1, 0, x, H - 1, 0, PIER).set(x, 1, 0, CARVED).set(x, H - 1, 0, CARVED).set(x, 0, 0, CUT).set(x, 0, 1, CUT)
    # two tanks as high as the room
    def weed(x, z, h):
        k.fill(x, 2, z, x, 1 + h, z, 'kelp_plant').set(x, 2 + h, z, 'kelp[age=25]')
    for side, cells in tank.items():
        face = 12 if side == 'west' else 51
        for x, z in cells:
            k.set(x, 1, z, k.rng.choice((SAND, SAND, 'prismarine', 'dark_prismarine'))).fill(x, 2, z, x, 15, z, 'water').set(x, 16, z, WHITE)
        for z in range(7, 33):
            for y in range(1, 17):
                k.set(face, y, z, 'dark_prismarine' if y == 1 else WHITE if y == 16 or z in (7, 32) or z % 6 == 1 else 'glass')
        for x in range(2, 13) if side == 'west' else range(51, 62):
            for z in (7, 32):
                if (x, z) in shape:
                    k.fill(x, 1, z, x, 16, z, WHITE)
        back, front = (4, 8) if side == 'west' else (59, 55)
        for x, z0, z1, h in ((back, 9, 14, 13), (back, 25, 30, 11), (front, 10, 12, 6), (front, 27, 29, 8)):
            k.stack([(x, z) for z in range(z0, z1 + 1)], 2, 1 + h)
        for x, z in sorted(cells):
            if k.get(x, 2, z) == 'minecraft:water' or (k.get(x, 2, z) or '').endswith('water'):
                t = k.rng.random()
                if t < 0.09:
                    weed(x, z, k.rng.randint(3, 11))
                elif t < 0.3:
                    k.set(x, 2, z, 'seagrass')
                elif t < 0.37:
                    k.set(x, 2, z, 'sea_pickle[pickles=%d,waterlogged=true]' % k.rng.randint(2, 4))
                elif t < 0.43:
                    k.set(x, 1, z, 'sea_lantern')

    # a bell in the west tank with a dry desk in it, which is the post's
    for x in range(3, 13):
        for y in range(1, 9):
            for z in range(15, 26):
                d = math.hypot(x - 7.5, y - 4, z - 20)
                if d <= 3.9 and x < 12:
                    frame = abs(z - 20) < 0.6 or y in (1, 4) or d > 3.4 and y > 6
                    k.set(x, y, z, 'air' if d < 2.9 and y > 1 else 'waxed_cut_copper' if frame else 'glass')
    for x in (10, 11, 12):
        k.fill(x, 1, 19, x, 5, 21, 'waxed_cut_copper' if x == 12 else 'glass').fill(x, 1, 19, x, 1, 21, 'waxed_cut_copper').air(x, 2, 20, x, 4, 20)
    k.set(13, 1, 20, 'smooth_quartz_stairs[facing=west]').fill(6, 2, 19, 6, 2, 21, 'birch_slab[type=top]').set(6, 3, 21, OPEN).set(6, 3, 20, 'black_candle[candles=1,lit=false]').light(6, 3, 19).chair(7, 2, 20, 'west', 'birch_stairs')

    # the boat it all came out of, in the east tank, and the pool over it
    for x, z in dive:
        k.fill(x, 16, z, x, 18, z, 'water')
    for z in range(16, 27):
        w = 2 if 18 <= z <= 24 else 1 if z in (17, 25) else 0
        for x in range(56 - w, 57 + w):
            k.set(x, 2, z, 'jungle_planks')
            if abs(x - 56) == w and w:
                k.set(x, 3, z, 'jungle_planks' if z != 21 else 'water')
            elif not w:
                k.fill(x, 3, z, x, 5, z, 'jungle_log[axis=y]')
    k.fill(56, 3, 20, 56, 9, 20, 'stripped_jungle_log[axis=y]').set(56, 3, 23, BALE).set(55, 3, 23, ROLL).set(56, 3, 22, ROLL)
    k.fill(58, 6, 14, 58, 18, 14, 'iron_chain[axis=y,waterlogged=true]')
    # The deck cut through one strand of weed, which goes on from the planks.
    k.set(54, 3, 21, 'kelp_plant')

    # pillars of water and the beams they carry
    for x in (19, 26, 38, 45):
        k.fill(x, H - 1, 4, x, H - 1, 36, WHITE)
        for z in (12, 27):
            for a, b in N4:
                k.fill(x + a, 2, z + b, x + a, H - 3, z + b, 'glass').set(x + a, 1, z + b, 'waxed_cut_copper').set(x + a, H - 2, z + b, 'waxed_cut_copper')
            k.set(x, 1, z, 'sea_lantern').fill(x, 2, z, x, H - 3, z, 'water').set(x, H - 2, z, 'sea_lantern')
            n = k.rng.randint(4, 6)
            k.fill(x, 2, z, x, n - 1, z, 'kelp_plant').set(x, n, z, 'kelp[age=25]').set(x, n + 3, z, ROLL).set(x, n + 6, z, ROLL)
    for z in (12, 27):
        k.fill(13, H - 1, z, 50, H - 1, z, WHITE)

    # the pond on the roof, and the rim one looks over
    for x, z in pond:
        k.set(x, H + 1, z, 'water')
        if k.rng.random() < 0.16:
            k.set(x, H + 2, z, 'lily_pad')
    kerb = k.skirt(pond)
    for x, z in kerb:
        k.set(x, H + 1, z, SAND).set(x, H + 2, z, 'smooth_sandstone_slab[type=bottom]')
    for x, z in k.skirt(dive):
        k.set(x, H + 1, z, CUT)
    for x in (14, 49):
        for z in (9, 10, 11, 17, 18, 27, 28, 29):
            k.set(x, H + 1, z, 'sand').fill(x, H + 2, z, x, H + 2 + k.rng.randint(0, 2), z, 'sugar_cane')
        k.plate(x, H + 2, 14, 'east' if x > 30 else 'west')
    k.band(shape, H + 1, TILE + '_stairs[facing={in},half=bottom]', lambda x, z: k.empty(x, H + 1, z))
    for x, z in k.rim(shape):
        k.fill(x, H + 1, z, x, H + 2, z, TILE).set(x, H + 3, z, TILE + '_slab[type=bottom]')
    k.fill(56, H + 2, 12, 56, H + 2, 12, 'birch_planks').fill(56, H + 3, 12, 56, H + 3, 15, 'birch_slab[type=bottom]').set(55, H + 2, 12, 'birch_stairs[facing=east]')
    for x in (20, 30, 41):
        k.bench(x, ROOF, 6, 'south', 3, 'birch_stairs')

    # the stair up to it, with a little roof over its head
    k.flight(37, 1, 34, 'east', 18, 2, 'smooth_quartz_stairs', head=5)
    for x, z in ((47, 33), (47, 36), (55, 33), (55, 36)):
        k.fill(x, ROOF, z, x, ROOF + 3, z, PIER)
    for x in range(46, 57):
        for z, block in ((32, '_stairs[facing=south]'), (33, None), (34, '_stairs[facing=south]'), (35, '_stairs[facing=north]'), (36, None), (37, '_stairs[facing=north]')):
            if block:
                k.set(x, ROOF + 4 + (z in (34, 35)), z, TILE + block)
            else:
                k.set(x, ROOF + 4, z, TILE)
        k.set(x, ROOF + 4, 34, 'birch_planks').set(x, ROOF + 4, 35, 'birch_planks')
    k.rail([(48, 33), (54, 33)], ROOF, 'waxed_oxidized_copper_bars')

    # the pump that keeps it wet, towels, shelves for what has dried by mistake
    k.disc(9, 1, 34, 1.6, 'waxed_cut_copper').drum(9, 2, 9, 34, 1.6, 'waxed_copper_block', inside='waxed_copper_block').disc(9, 10, 34, 1.6, 'waxed_cut_copper')
    k.fill(9, 11, 34, 9, H - 1, 34, 'waxed_cut_copper').fill(11, 4, 34, 15, 4, 34, 'waxed_cut_copper').fill(15, 1, 34, 15, 4, 34, 'waxed_cut_copper').set(9, 6, 32, 'glass').set(13, 5, 34, 'gold_block')
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k.set(13 + a, 5, 34 + b, 'waxed_copper_trapdoor[facing=north,half=bottom,open=false]')
    k.stack([(x, 36) for x in range(17, 28)], 1, 10).fill(22, 1, 36, 22, 10, 36, HOLE).ladder(22, 35, 1, 9, 'north')
    for x in (25, 26, 27):
        k.set(x, 1, 34, 'birch_slab[type=top]').set(x, 2, 34, ('white_carpet', 'light_blue_carpet', 'white_carpet')[x - 25])
    k.set(24, 1, 34, 'cauldron').set(28, 1, 34, 'birch_fence')
    k.stack([(x, 36) for x in range(40, 56)], 1, 5)
    for x in (19, 26, 38, 45):
        k.set(x, H - 2, 33, 'lantern[hanging=true]').set(x, H - 2, 6, 'lantern[hanging=true]')
    k.set(12, 1, 34, 'lantern').set(55, 1, 34, 'lantern').set(5, 1, 33, 'decorated_pot')

    # tables, one of them full of water because the page likes it
    for x0, z0 in ((19, 17), (20, 21)):
        k.table(x0, 1, z0, 4, 2, 'birch').light(x0, 2, z0).set(x0 + 1, 2, z0 + 1, OPEN).set(x0 + 2, 2, z0, SHUT % 3)
        k.chair(x0 + 1, 1, z0 + (2 if z0 > 18 else -1), 'north' if z0 > 18 else 'south').chair(x0 + 2, 1, z0 + (2 if z0 > 18 else -1), 'north' if z0 > 18 else 'south')
    k.fill(39, 1, 16, 46, 1, 23, 'smooth_quartz').fill(40, 1, 17, 45, 1, 22, 'water').fill(40, 0, 17, 45, 0, 22, 'white_concrete')
    for x in range(41, 45):
        for z in (18, 20, 21):
            if k.rng.random() < 0.8:
                k.set(x, 0, z, 'blue_concrete')
    k.set(40, 1, 17, 'sea_pickle[pickles=4,waterlogged=true]').set(45, 1, 22, 'sea_pickle[pickles=4,waterlogged=true]').set(43, 2, 19, 'lily_pad')
    for x in (41, 44):
        k.chair(x, 1, 15, 'south').chair(x, 1, 24, 'north')
    k.light(39, 2, 16).light(46, 2, 23)
    k.set(16, 1, 5, 'potted_fern').set(47, 1, 5, 'potted_azalea_bush')

    # the ways in and the words
    k.fill(28, 1, 37, 36, 10, 39, WHITE).air(29, 1, 36, 35, 9, 39).fill(28, 11, 38, 36, 11, 39, WHITE)
    k.fill(29, 1, 3, 35, 6, 3, WHITE).air(30, 1, 2, 34, 5, 3).fill(30, 0, 0, 34, 0, 3, CUT).fill(29, 6, 3, 35, 6, 3, CARVED).fill(29, 7, 3, 35, 15, 3, 'glass')
    k.label(32, 7, 3, DROP, cord=1)
    k.loot(8, 2, 22, 'north', kind='barrel').loot(16, ROOF, 7, 'south')
    k.note(28, 1, 33, 'The Wet Room', 'The scrolls in here were fished out of the harbour. They were wet when they came, so they are kept wet.', 'Towels are on the shelf behind you.', facing='north')
    k.note(8, 2, 18, 'The Bell', 'Somebody has to sit in here at all times. If the bell leaks he is to write that down.', facing='south')
    k.note(52, ROOF, 24, 'No Diving', 'Please do not dive into the catalogue. The board is for looking.', 'Line 212 can be found on the boat.', facing='west')
    return k.lean(2).settle()


# 7. The sun room

SUN = ['y.y.y', '.yyy.', 'yyoyy', '.yyy.', 'y.y.y']


def sun_room(c):
    """The sun room, which is a sundial. Twelve bays stand round a half circle under the open sky, as high as the sun is at that hour, and the hand of the dial is a white stair in the
    air. The shadow would not hold still, so somebody painted one, and all the chairs are in the bay it points at."""
    k = Room(c.build('library_room_7', (64, 46, 40), 'the sun room, a sundial with a bay of shelves for each of the twelve hours. The shadow kept moving, so a clerk painted one on the floor. It '
                     'has been the ninth hour ever since, which is why all the chairs are in bay nine'))
    CX, CZ, R, GATE = 32, 37, 29.5, 8.4
    WIDE = (90 - GATE) / 6  # how many degrees a bay has
    far = lambda x, z: math.hypot(x - CX, z - CZ)  # noqa: E731
    turn = lambda x, z: math.degrees(math.atan2(CZ - z, CX - x))  # noqa: E731  0 is west, 90 north, 180 east

    def bay(x, z):
        """Which hour a spot belongs to, 1 to 12, or 0 for the gate in the middle."""
        a = turn(x, z)
        return 0 if abs(a - 90) < GATE else min(6, int(a // WIDE) + 1) if a < 90 else max(7, 12 - int((180 - a) // WIDE))
    middle = lambda n: (n - 0.5) * WIDE if n < 7 else 180 - (12.5 - n) * WIDE  # noqa: E731
    tall = lambda n: round(9 + 12 * math.sin(math.radians(middle(n)))) if n else 23  # noqa: E731
    fan = k.plan(lambda x, z: z <= CZ and far(x, z) <= R or 28 <= x <= 36 and 6 <= z <= 20)
    court = {p for p in fan if far(*p) < 19.5 or 29 <= p[0] <= 35}
    ring = fan - court
    sides = sorted({round(i * WIDE, 3) for i in range(0, 7)} | {round(180 - i * WIDE, 3) for i in range(0, 7)})
    blade = lambda x, z: min(far(x, z) * abs(math.sin(math.radians(turn(x, z) - a))) for a in sides)  # noqa: E731  how far from the wall between two bays

    # the dial: hour lines of copper, as many gold studs as the hour has, and the shadow
    for x, z in fan:
        r, n = far(x, z), bay(x, z)
        k.set(x, 0, z, SAND if r < 19.5 else CUT)
        if r < 19.5:
            if blade(x, z) < 0.5 and r > 9.5:
                k.set(x, 0, z, 'waxed_cut_copper')
            elif 8.6 < r < 9.6 or r < 3 or r > 18.6:
                k.set(x, 0, z, WHITE)
    for n in range(1, 13):
        a = math.radians(middle(n))
        for i in range(n):
            r = 17.6 - i % 6 * 1.5 if n < 13 else 0
            off = (0 if n <= 6 else -0.8 if i < 6 else 0.8)
            k.set(round(CX - math.cos(a) * r + math.sin(a) * off), 0, round(CZ - math.sin(a) * r - math.cos(a) * off), 'gold_block')
    for x, z in court:
        r, a = far(x, z), math.radians(turn(x, z) - middle(9))
        if z < CZ and 2 < r < 19.5 and abs(r * math.sin(a)) < 0.5 + r * 0.09 and math.cos(a) > 0:
            k.set(x, 0, z, 'gray_concrete')
    for x in range(29, 36):
        for z in range(6, 21):
            k.set(x, 0, z, CUT if x in (29, 35) else SAND)

    # the bays, each as high as the sun stands at that hour
    for x, z in ring:
        k.air(x, 1, z, x, 40, z)
    piers = [min(k.skirt(fan), key=lambda p: math.hypot(p[0] - CX + math.cos(math.radians(a)) * (R + 1), p[1] - CZ + math.sin(math.radians(a)) * (R + 1))) for a in sides]
    k.dress(fan, lambda x, z: tall(bay(x, z)) if far(x, z) > 18 else 1, piers, lambda x, z: 27 <= x <= 37 and z < 8, slim=lambda x, z: False, joined={(x, z) for x in range(2, 63) for z in (38, 39)})
    for x, z in court:
        k.air(x, 1, z, x, 44, z)
    for x, z in ring:
        n = bay(x, z)
        if not n:
            continue
        h, r = tall(n), far(x, z)
        if blade(x, z) < 0.62 and r > 20.5:
            k.fill(x, 1, z, x, h + (2 if r < 24 else 1), z, WHITE)
        elif r > 21 and r <= R - 0.9:
            k.set(x, 1, z, 'birch_planks' if (x + z) % 2 else 'bamboo_planks')
        else:
            k.set(x, 1, z, 'smooth_sandstone_slab[type=bottom]') if r <= 21 else None

    def roofs(x, z):
        n, r = bay(x, z), far(x, z)
        return tall(n) + 1.4 + (R + 1 - r) * 0.42 if n and 20.6 < r < R + 1.2 and z <= CZ else None
    k.cover(roofs, lining='birch_planks', riser=lambda x, y, z: WHITE)
    # the gate at noon, with the label in it
    for x, z in ring | court:
        if not bay(x, z) and far(x, z) > 20 and not 29 <= x <= 35:
            k.fill(x, 1, z, x, 23, z, WHITE)
            if z in (9, 13, 17):
                k.fill(x, 2, z, x, 20, z, PIER)
    k.fill(29, 20, 6, 35, 23, 7, WHITE).fill(29, 7, 6, 35, 19, 6, 'glass').fill(28, 24, 5, 36, 24, 8, 'smooth_quartz_slab').label(32, 8, 6, SUN, cord=2)
    k.fill(29, 7, 7, 35, 7, 7, CARVED).fill(29, 7, 6, 35, 7, 6, CARVED)

    # shelves, windows and a table in every bay
    (r0, r1, r2), _ = k.layers(fan, 3)
    centre = lambda n, r: (round(CX - math.cos(math.radians(middle(n))) * r), round(CZ - math.sin(math.radians(middle(n))) * r))  # noqa: E731
    green = {1: 'potted_fern', 2: 'large_fern', 3: 'flowering_azalea', 4: 'lilac', 5: 'azalea', 6: 'rose_bush', 7: 'fern', 8: 'potted_azalea_bush', 10: 'peony', 11: 'flowering_azalea', 12: 'large_fern'}
    for n in range(1, 13):
        h, m = tall(n), math.radians(middle(n))
        aside = lambda x, z: abs(math.sin(math.radians(turn(x, z)) - m)) * far(x, z)  # noqa: E731, B023
        mine = [(x, z) for x, z in ring if bay(x, z) == n and z <= CZ]
        for x, z in mine:
            if (x, z) in r0 and far(x, z) > R - 2 and aside(x, z) < 1.4 and k.get(x, 5, z) != WHITE:
                k.fill(x, 4, z, x, h - 3, z, 'glass')
        wall = sorted((p for p in mine if p in r1 and far(*p) > R - 3.6 and blade(*p) >= 0.62), key=lambda p: turn(*p))
        case = [p for p in wall if aside(*p) >= 1.4]
        k.stack([p for p in case if turn(*p) < middle(n)], 2, h - 3).stack([p for p in case if turn(*p) > middle(n)], 2, h - 3)
        for x, z in wall:
            if aside(x, z) < 1.4:
                k.set(x, 2, z, HOLE).set(x, 3, z, k.rng.choice(('decorated_pot', 'potted_fern', OPEN, SHUT % 3)))
        out = min(DIRS, key=lambda d: -(DIRS[d][0] * -math.cos(m) + DIRS[d][1] * -math.sin(m)))
        for x, z in sorted(mine, key=lambda p: (aside(*p) < 2, abs(far(*p) - R + 3))):
            bx, bz = x + DIRS[out][0], z + DIRS[out][1]
            if (bx, bz) in case and k.empty(x, 2, z) and k.empty(x, h - 4, z):
                k.fill(bx, 2, bz, bx, h - 3, bz, HOLE).ladder(x, z, 2, h - 3, BACK[out])
                break
        x, z = centre(n, 25)
        k.table(x - 1, 2, z, 3, 2, 'birch').light(x - 1, 3, z)
        if n != 9:
            if green[n].startswith('potted'):
                k.set(x + 1, 3, z + 1, green[n])
            else:
                k.set(x + 1, 2, z + 1, 'moss_block').grow(x + 1, 3, z + 1, green[n])
            k.set(x, 3, z, 'moss_carpet').plate(x, 3, z + 1, 'south')
        k.set(*(centre(n, 23)[0], h + 2, centre(n, 23)[1]), 'lantern[hanging=true]') if k.empty(centre(n, 23)[0], h + 2, centre(n, 23)[1]) else None

    k.fill(13, 2, 19, 13, 3, 19, WHITE)

    # bay nine, where everybody is
    x, z = centre(9, 25)
    k.set(x, 3, z, OPEN).set(x, 3, z + 1, OPEN).set(x + 1, 3, z, SHUT % 4).set(x + 1, 3, z + 1, 'black_candle[candles=2,lit=false]')
    seats = [(x - 1, z - 1), (x, z - 1), (x + 1, z - 1), (x - 1, z + 2), (x, z + 2), (x + 1, z + 2), (x - 2, z), (x + 2, z + 1), (x - 3, z + 2), (x - 2, z + 3), (x + 3, z - 1), (x - 1, z + 4)]
    for i, (a, b) in enumerate(seats):
        if k.empty(a, 2, b) and k.get(a, 1, b) and bay(a, b) in (8, 9, 10):
            k.chair_at(a, 2, b, (x, z), ('birch_stairs', 'jungle_stairs')[i % 2])
    k.set(x + 3, 2, z + 1, BALE).set(x + 3, 3, z + 1, 'decorated_pot')

    # tubs of sunflowers before every wall, and fields of them in the corners outside
    for a in sides[1:-1]:
        if abs(a - 90) > GATE + 1:
            x, z = round(CX - math.cos(math.radians(a)) * 20), round(CZ - math.sin(math.radians(a)) * 20)
            k.set(x, 1, z, 'grass_block').grow(x, 2, z, 'sunflower')
    for x in range(2, 63):
        for z in range(1, 17):
            if (x, z) not in fan | k.skirt(fan) and far(x, z) > R + 3 and not 24 < x < 40:
                edge = far(x, z) < R + 4 or x in (2, 62) or z == 1 or x in (24, 40)
                k.set(x, 0, z, CUT if edge else 'grass_block' if x % 3 else 'coarse_dirt')
                if not edge and x % 3:
                    if k.rng.random() < 0.55:
                        k.grow(x, 1, z, 'sunflower')
                    elif k.rng.random() < 0.5:
                        k.set(x, 1, z, 'short_grass')
    k.plate(22, 1, 2, 'north').plate(42, 1, 2, 'north')
    for x in list(range(13, 24)) + list(range(41, 52)):
        k.set(x, 0, 38, CUT).set(x, 0, 39, 'grass_block').set(x, 1, 38, 'smooth_sandstone_stairs[facing=south]').grow(x, 1, 39, k.rng.choice(('rose_bush', 'large_fern', 'lilac', 'fern', 'peony')))

    # the hand of the dial: a white stair in the air on four pairs of legs
    top = lambda z: 13 + max(0, math.ceil((36 - z) * 0.75)) if z >= 4 else 37  # noqa: E731
    k.spiral(26, 36, 1, 13, 'smooth_quartz_slab', PIER, r=2, turn=0.0)
    k.fill(29, 13, 35, 35, 13, 39, WHITE).fill(28, 13, 38, 28, 13, 39, WHITE).fill(36, 13, 35, 36, 13, 39, WHITE)
    for z in range(1, 36):
        y = top(z)
        deep = 4 if z > 14 else 3
        for x in (31, 32, 33):
            k.fill(x, y - deep + 1, z, x, y, z, WHITE)
        if z >= 4:
            k.set(32, y, z, 'smooth_quartz_stairs[facing=north]' if top(z + 1) < y else WHITE)
            for x in (31, 33):
                k.set(x, y + 1, z, 'waxed_oxidized_copper_bars')
                if top(z + 1) < y:
                    k.set(x, y, z, 'gold_block' if (36 - z) % 8 == 3 else WHITE)
    for z in (25, 18, 11):
        h = top(z) - 4
        for y in range(1, h + 1):
            off = max(1.0, 4.9 * math.sqrt(max(0.0, 1 - (y / (h + 1)) ** 2.4)))
            low = max(1.0, 4.9 * math.sqrt(max(0.0, 1 - ((y + 1) / (h + 1)) ** 2.4)))
            for side in (-1, 1):
                a, b = sorted((round(CX + side * off), round(CX + side * low)))
                k.fill(a, y, z, b, y, z + 1, WHITE if y > 2 else CARVED)
    k.fill(30, 37, 0, 34, 37, 4, WHITE).fill(30, 36, 0, 34, 36, 3, 'smooth_quartz_slab[type=top]').fill(31, 35, 0, 33, 36, 3, WHITE)
    for x in range(30, 35):
        for z in range(0, 5):
            if x in (30, 34) or z == 0:
                k.set(x, 38, z, 'waxed_oxidized_copper_bars')
    k.fill(31, 38, 4, 31, 38, 4, 'air').fill(33, 38, 4, 33, 38, 4, 'air').set(32, 38, 0, 'gold_block').set(32, 39, 0, 'gold_block').set(32, 40, 0, 'lightning_rod[facing=up]')
    k.set(31, 38, 1, 'birch_slab[type=top]').set(32, 38, 1, 'birch_slab[type=top]').set(33, 38, 1, 'birch_planks').set(31, 39, 1, 'bell[attachment=floor,facing=north]').set(33, 39, 1, 'lantern').set(32, 39, 1, OPEN).chair(32, 38, 2, 'north', 'birch_stairs')
    for x in (29, 35):
        k.set(x, 14, 35, 'waxed_oxidized_copper_bars').set(x, 14, 36, 'waxed_oxidized_copper_bars')
    k.fill(34, 14, 35, 35, 14, 35, 'waxed_oxidized_copper_bars').fill(29, 14, 35, 30, 14, 35, 'waxed_oxidized_copper_bars').set(36, 14, 37, 'potted_fern')

    # sails between the hand and the roofs, for whoever has had enough sun
    for n, z0, z1 in ((2, 31, 27), (5, 20, 15), (8, 21, 16), (11, 30, 26)):
        side = -1 if n < 7 else 1
        a0, a1 = middle(n) - WIDE * 0.42, middle(n) + WIDE * 0.42
        if n > 6:
            a0, a1 = a1, a0
        for i in range(61):
            u = i / 60
            a = math.radians(a0 + (a1 - a0) * u)
            p = (CX + side * 2, top(z0 + (z1 - z0) * u) - 1, z0 + (z1 - z0) * u)
            q = (CX - math.cos(a) * 21.6, tall(n) + 4, CZ - math.sin(a) * 21.6)
            for j in range(81):
                v = j / 80
                x, y, z = (p[t] + (q[t] - p[t]) * v for t in range(3))
                x, y, z = round(x), round(y - 2.4 * math.sin(math.pi * v)), round(z)
                if k.empty(x, y, z):
                    k.set(x, y, z, 'light_blue_wool' if 0.3 < u < 0.7 else 'white_wool')

    # the way in from the hall, and the words
    k.fill(28, 1, 38, 28, 12, 39, WHITE).fill(36, 1, 36, 36, 12, 39, WHITE).fill(29, 10, 38, 35, 12, 39, WHITE).fill(29, 0, 36, 35, 0, 39, CUT).air(29, 1, 38, 35, 9, 39).fill(28, 1, 38, 28, 9, 38, PIER).fill(36, 1, 36, 36, 9, 36, PIER)
    k.set(32, 12, 36, 'lantern[hanging=true]')
    k.loot(*(centre(4, 27)[0], 2, centre(4, 27)[1]), 'south')
    x, z = centre(9, 21)
    k.note(27, 1, 32, 'The Sun Room', 'There are twelve bays, one for each hour. Readers move one bay to the left when the shadow does.', 'The shadow would not hold still, so a clerk painted one. It is the ninth hour.', facing='north')
    k.note(x - 1, 2, z - 1, 'Bay Nine', 'All the chairs are here because it is always the ninth hour. The other eleven bays are quiet and have nowhere to sit.', facing='west')
    k.note(33, 38, 3, 'The Hour', 'Whoever sits here looks at the sun and then at the floor. If they do not agree he asks the sun to wait.', facing='south')
    return k.settle()


# 8. The catalogue of the catalogue

BOX = ['bbbbb', 'b...b', 'b.y.b', 'b...b', 'bbbbb']


def list_room(c):
    """The catalogue of the catalogue. In the room stands the same room at half the size, in that one the same again and so on down to one a person can look into over the roof.
    Each holds what the list says: a table, a chair, a lamp, a stair of drawers and the next room. The floor of every one is a card with a hole in it."""
    k = Room(c.build('library_room_8', (64, 31, 40), 'the catalogue of the catalogue, a room in a room in a room in a room. Each is half the size of the one around it and holds the same '
                     'table, chair, lamp and stair of drawers. The crew looked in at the window of the fourth and saw a fifth'))
    CX, CZ = 32, 20
    big, mid, low, wee = (k.plan(lambda x, z, a=a, b=b: abs(x - CX) <= a and abs(z - CZ) <= b) for a, b in ((30, 18), (15, 9), (7, 4), (3, 2)))
    FRONT, LINE = 'birch_planks', 'light_blue_concrete'

    def hood(a, b, h, n, pitch):
        """The same roof at any size: n courses of tile and on top a flat window in frames, one in the other, which people can walk on to look at the roof below. a and b are half the
        width and depth of the house, h is the first course and pitch how far the frames are apart."""
        away = lambda x, z: min(a + 1 - abs(x - CX), b + 1 - abs(z - CZ))  # noqa: E731
        frame = lambda x, z: (away(x, z) - n) % pitch == 0  # noqa: E731
        k.cover(lambda x, z: h + 0.9 + min(away(x, z), n) if away(x, z) >= 0 else None, lambda x, y, z: TILE if away(x, z) < n else WHITE if frame(x, z) else 'glass',
                lining=(lambda x, y, z: 'birch_planks' if away(x, z) < n else WHITE) if pitch > 2 else None, hide=pitch > 2)

    def card(plan, step, red, hole, r):
        """The floor of a room is a card: ruled in blue under one red line, with the hole the rod goes through."""
        for x, z in plan:
            k.set(x, 0, z, 'black_concrete' if math.hypot(x - CX, z - hole) <= r else 'red_terracotta' if z == red else LINE if z > red and (z - red) % step == 0 else WHITE)

    def globe(x, y, z, r):
        """A lamp: a white ball on a brown cord."""
        k.ball(x, y, z, r, 'white_stained_glass').ball(x, y, z, r - 1.3, 'ochre_froglight')
        for j in range(math.floor(y + r) + 1, k.size[1]):
            if not k.empty(x, j, z):
                break
            k.set(x, j, z, 'stripped_jungle_log[axis=y]' if r > 2 else 'jungle_fence')

    def knob(x, y, z, way):
        k.set(x, y, z, 'polished_blackstone_button[face=wall,facing=%s]' % way)

    # the first: as big as the room
    card(big, 4, 5, 32, 2.3)
    k.dress(big, 20, [(CX + d, 1) for d in (-30, -22, -13, -5, 5, 13, 22, 30)] + [(x, CZ + d) for x in (1, 63) for d in (-17, -9, 0, 9, 17)], lambda x, z: abs(x - CX) < 4)
    k.fill(2, 1, 39, 62, 20, 39, ASH)
    for x, z in big - k.rim(big):
        k.air(x, 1, z, x, 28, z)
    for x, z in k.rim(big):
        solid = k.get(x, 5, z) == WHITE
        if z == 2 and not solid and abs(x - CX) > 4 or x in (2, 62) and not solid and z < 36:
            for y in range(3, 19):
                k.set(x, y, z, 'glass' if y != 10 else WHITE)
    hood(30, 18, 21, 8, 4)
    k.fill(28, 1, 2, 36, 10, 2, WHITE).air(29, 1, 1, 35, 9, 3).fill(29, 0, 0, 35, 0, 2, WHITE).fill(28, 10, 2, 36, 10, 2, CARVED).fill(28, 11, 2, 36, 18, 2, 'glass').label(CX, 11, 2, BOX, cord=0)
    k.fill(28, 1, 38, 36, 10, 39, WHITE).air(29, 1, 37, 35, 9, 39).fill(29, 0, 37, 35, 0, 39, WHITE)

    # the wall towards the hall is one chest of drawers three storeys high, each drawer as long as a man
    for x in range(3, 62):
        for y in range(1, 20):
            if abs(x - CX) < 4 and y < 10:
                continue
            frame = x % 4 == 0 or (y - 1) % 3 == 0 or x in (3, 61)
            k.set(x, y, 37, HOLE if frame else FRONT)
            if x % 4 == 2 and not frame:
                k.set(x, y, 36, 'birch_wall_sign[facing=north]') if (y - 1) % 3 == 2 else knob(x, y, 36, 'north')
    for x in range(3, 62):
        for z in (34, 35, 36):
            k.set(x, 10, z, 'stripped_birch_log[axis=x]' if z == 34 else FRONT)
        if x % 8 == 4 and x < 58:
            k.fill(x, 1, 34, x, 9, 34, PIER).set(x, 1, 34, CARVED).set(x, 9, 34, CARVED)
    # the stair: nine drawers, the lower ones pulled out further than the upper ones
    for n in range(1, 10):
        front = 32 - 2 * (9 - n)
        for z in range(front, 37):
            for x in (58, 59, 60, 61):
                k.set(x, n, z, ('bamboo_planks' if n % 2 else FRONT) if x == 58 or z == front else 'smooth_quartz')
        knob(59, n, front - 1, 'north')
        knob(60, n, front - 1, 'north')
    for x in range(6, 58, 4):
        k.fill(x, 8, 35, x, 9, 35, 'iron_chain[axis=y]').set(x, 7, 35, 'lantern[hanging=true]')
    k.fill(42, 10, 31, 46, 10, 33, FRONT).rail([(3, 34), (42, 34), (42, 31)], 11, 'birch_fence').rail([(46, 31), (46, 34), (57, 34)], 11, 'birch_fence')
    for x, y in ((8, 11), (24, 11), (52, 11), (16, 1), (48, 1)):
        k.ladder(x, 36, y, y + 8 if y == 1 else 18, 'north')
    # a few drawers have been left open and something has moved in
    for x, y in ((13, 5), (41, 2), (25, 8)):
        k.fill(x, y, 35, x + 2, y + 1, 36, FRONT).set(x + 1, y + 1, 36, 'moss_block').set(x + 1, y, 34, 'polished_blackstone_button[face=wall,facing=north]').grow(x + 1, y + 2, 36, 'fern')
    for x in (21, 37, 53):
        k.fill(x, 11, 36, x + 2, 11, 36, FRONT).fill(x, 11, 37, x + 2, 11, 37, 'moss_block').air(x, 12, 36, x + 2, 12, 37)
        knob(x + 1, 11, 35, 'north')
        for i, what in enumerate(('fern', 'azalea', 'fern')):
            k.grow(x + i, 12, 37, what)

    # the table, the chair and the lamp
    k.fill(5, 4, 14, 11, 4, 26, FRONT)
    for x, z in ((5, 14), (11, 14), (5, 26), (11, 26)):
        k.fill(x, 1, z, x, 3, z, 'stripped_birch_log[axis=y]')
    for z in (14, 26):
        k.fill(6, 3, z, 10, 3, z, 'birch_slab[type=top]')
    for x in (5, 11):
        k.fill(x, 3, 15, x, 3, 25, 'birch_slab[type=top]')
    k.fill(6, 2, 9, 10, 2, 13, FRONT).fill(7, 3, 10, 9, 3, 13, 'light_blue_wool')
    for x in (6, 10):
        k.fill(x, 1, 9, x, 9, 9, 'stripped_birch_log[axis=y]').set(x, 1, 13, 'stripped_birch_log[axis=y]')
    for y in (4, 5, 7, 8):
        k.fill(7, y, 9, 9, y, 9, 'birch_slab[type=top]' if y in (4, 7) else FRONT)
    globe(8, 14, 20, 3.4)
    k.fill(12, 1, 9, 14, 1, 12, 'white_wool').fill(12, 1, 13, 14, 1, 13, 'blue_wool').fill(11, 2, 9, 14, 2, 13, 'blue_carpet').fill(11, 1, 9, 11, 1, 12, 'white_wool').set(11, 1, 13, 'blue_wool')
    k.fill(6, 5, 16, 10, 5, 24, OPEN)
    for z, n in ((17, 3), (19, 4), (21, 2), (23, 4)):
        k.fill(6 + (n == 3), 5, z, 5 + n + (n == 3), 5, z, 'gray_carpet')
    k.fill(5, 5, 25, 6, 6, 26, 'blue_stained_glass').fill(5, 7, 25, 6, 7, 26, 'birch_slab[type=bottom]').set(10, 5, 26, 'birch_stairs[facing=south,half=bottom]').set(10, 5, 25, 'birch_slab[type=top]').set(11, 5, 25, 'birch_slab[type=top]')
    k.light(11, 6, 25).set(10, 6, 25, OPEN)
    k.note(8, 5, 15, 'The list', 'Table, one. Chair, one. Lamp, one. Stair of drawers, one. Plants, four, of which two are out on loan.',
           'Room, one. It stands in the middle and holds a list of its own. See inside.', facing='north')
    k.loot(8, 1, 24, 'south')
    # the small drawers, for everything else
    for z0 in (5, 19):
        for z in range(z0, z0 + 10):
            for y in (1, 2):
                k.set(51, y, z, 'chiseled_bookshelf[facing=west]').set(52, y, z, 'chiseled_bookshelf[facing=east]')
            for x in (51, 52):
                k.set(x, 3, z, 'birch_slab[type=bottom]')
        for z in (z0 + 2, z0 + 7):
            k.light(51, 3, z)
    for x, n in ((18, 4), (42, 4)):
        k.bench(x, 1, 5, 'north', n, 'birch_stairs')
    for x in (26, 38):
        k.fill(x - 1, 1, 0, x + 1, 1, 0, 'rooted_dirt').fill(x, 2, 0, x, 3, 0, 'jungle_log[axis=y]').fill(x - 1, 4, 0, x + 1, 13, 0, 'flowering_azalea_leaves[persistent=true]').fill(x, 14, 0, x, 15, 0,
                                                                                                                                                                          'flowering_azalea_leaves[persistent=true]')
        for a in (-1, 0, 1):
            k.set(x + a, 1, 0, CUT)
        k.set(x, 1, 0, 'rooted_dirt')

    # the second: the same at half the size
    card(mid, 3, 12, 26, 0.5)
    k.dress(mid, 10, [], lambda x, z: abs(x - CX) < 2)
    for x, z in mid - k.rim(mid):
        k.air(x, 1, z, x, 14, z)
    for x, z in [(CX + d, z) for d in (-15, -11, -6, -2, 2, 6, 11, 15) for z in (CZ - 10, CZ + 10)] + [(x, CZ + d) for x in (CX - 16, CX + 16) for d in (-8, -4, 0, 4, 8)]:
        k.set(x, 1, z, CARVED).fill(x, 2, z, x, 8, z, PIER).set(x, 9, z, CARVED)
    for x, z in k.rim(mid):
        if z in (CZ - 9, CZ + 9) and abs(x - CX) not in (15, 11, 6, 2, 1, 0) or x in (CX - 15, CX + 15) and (z - CZ) % 4 and abs(z - CZ) < 9:
            for y in range(2, 10):
                k.set(x, y, z, 'glass' if y != 5 else WHITE)
    hood(15, 9, 11, 4, 3)
    for z in (CZ - 9, CZ + 9):
        k.fill(30, 1, z, 34, 9, z, WHITE).air(31, 1, z - 1, 33, 4, z + 1).fill(30, 5, z, 34, 9, z, 'white_stained_glass').fill(31, 6, z, 33, 8, z, 'blue_stained_glass').set(32, 7, z, 'yellow_stained_glass').set(32, 9, z, 'brown_stained_glass')

    for x in range(18, 47):
        for y in range(1, 10):
            if abs(x - CX) > 2:
                edge = (abs(x - CX) - 2) % 4 == 0 or y in (1, 9)
                k.set(x, y, 28, HOLE if edge else FRONT)
                if not edge and k.empty(x, y, 27):
                    knob(x, y, 27, 'north')
    k.fill(41, 5, 25, 46, 5, 27, FRONT).fill(41, 1, 27, 41, 4, 27, PIER)
    for n in range(1, 5):
        for z in range(20 + n, 28):
            for x in (44, 45, 46):
                k.set(x, n, z, ('bamboo_planks' if n % 2 else FRONT) if x == 44 or z == 20 + n else 'smooth_quartz')
        knob(45, n, 19 + n, 'north')
    k.rail([(42, 24), (43, 24)], 6, 'birch_fence').fill(42, 5, 24, 43, 5, 24, FRONT)
    k.fill(19, 2, 17, 21, 2, 23, FRONT)
    for x in (19, 21):
        for z in (17, 23):
            k.set(x, 1, z, 'birch_fence')
        k.fill(x, 1, 14, x, 4, 14, 'stripped_birch_log[axis=y]')
    k.fill(19, 1, 15, 21, 1, 16, FRONT).fill(19, 2, 15, 21, 2, 16, 'light_blue_carpet').set(20, 2, 14, 'birch_slab[type=top]').set(20, 4, 14, 'birch_slab[type=bottom]').set(20, 1, 14, FRONT)
    globe(20, 8, 20, 1.45)
    k.fill(19, 3, 18, 21, 3, 22, OPEN).set(20, 3, 19, 'gray_carpet').set(19, 3, 19, 'gray_carpet').set(20, 3, 21, 'gray_carpet').set(19, 3, 21, 'gray_carpet').set(21, 3, 23, 'potted_fern')
    k.note(22, 1, 20, 'The list of the list', 'As outside, at half the size. The plants are all here.',
           'We were asked why a list needs a list. A list is a thing like any other and has to be shelved somewhere.', facing='east')
    for z in (CZ - 12, CZ + 12):
        for x in (CX - 6, CX + 6):
            k.set(x, 1, z, 'rooted_dirt').fill(x, 2, z, x, 3, z, 'jungle_fence').ball(x, 5, z, 1.7, 'flowering_azalea_leaves[persistent=true]')
            for way, (a, b) in DIRS.items():
                k.set(x + a, 1, z + b, 'birch_trapdoor[facing=%s,half=bottom,open=true]' % way)

    # the third: the same again
    card(low, 3, 17, 23, 0.4)
    for x, z in low:
        if (x, z) in k.rim(low):
            k.fill(x, 1, z, x, 5, z, ASH).set(x, 1, z, CUT)
        else:
            k.air(x, 1, z, x, 7, z)
    for x, z in k.skirt(low):
        side = (abs(x - CX) % 2 == 0) if z in (CZ - 5, CZ + 5) else (z - CZ) % 2 == 0
        k.set(x, 5, z, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[k.looks(low, x, z)])
        if abs(x - CX) > 1:
            k.fill(x, 1, z, x, 4, z, PIER) if side else k.set(x, 1, z, 'smooth_sandstone_slab[type=bottom]')
    for x, z in k.rim(low):
        if z in (CZ - 4, CZ + 4) and abs(x - CX) in (3, 5) or x in (CX - 7, CX + 7) and (z - CZ) % 2:
            k.fill(x, 2, z, x, 4, z, 'glass')
    hood(7, 4, 6, 2, 3)
    for z in (CZ - 4, CZ + 4):
        k.fill(31, 1, z, 33, 5, z, WHITE).air(32, 1, z - 1, 32, 2, z + 1).fill(31, 3, z, 33, 5, z, 'blue_stained_glass').set(32, 4, z, 'yellow_stained_glass')

    for z in range(17, 24):
        for y in range(1, 5):
            k.set(38, y, z, 'chiseled_bookshelf[facing=west]')
    for n in (1, 2, 3):
        for z in range(19 + n, 24):
            k.set(37, n, z, FRONT if n % 2 else 'bamboo_planks').set(38, n, z, 'smooth_quartz' if z > 19 + n else FRONT)
        knob(37, n, 18 + n, 'north')
    k.set(27, 1, 19, 'birch_stairs[facing=north,half=top]').set(27, 1, 20, 'birch_slab[type=top]').set(27, 1, 21, 'birch_stairs[facing=south,half=top]').set(27, 2, 20, OPEN).set(27, 2, 21, SHUT % 2).set(27, 1, 18, 'birch_stairs[facing=north,half=bottom]').set(27, 4, 20, 'ochre_froglight').set(27, 5, 20, 'jungle_fence')
    k.note(26, 1, 22, 'The list of the list of the list', 'As outside, at half the size. This is the one where the chair fits, so the post sits here.',
           'Nobody has been in the fourth. The best way to see that it is in order is from the drawers.', facing='east')
    k.loot(26, 1, 17, 'south', kind='barrel')
    for z in (CZ - 6, CZ + 6):
        k.set(CX - 2, 1, z, 'potted_azalea_bush').set(CX + 2, 1, z, 'potted_azalea_bush')

    # the fourth: nobody has been in it
    for x, z in wee:
        k.set(x, 0, z, 'ochre_froglight' if (x, z) not in k.rim(wee) else WHITE)
        if (x, z) in k.rim(wee):
            corner = abs(x - CX) == 3 and abs(z - CZ) == 2
            k.set(x, 1, z, PIER if corner else SAND).set(x, 2, z, PIER if corner else 'glass')
    for z, way in ((CZ - 2, 'north'), (CZ + 2, 'south')):
        k.set(CX, 1, z, 'birch_trapdoor[facing=%s,half=bottom,open=true]' % way).set(CX, 2, z, 'blue_stained_glass')
    hood(3, 2, 3, 1, 2)
    k.set(CX, 1, CZ, WHITE).set(CX, 2, CZ, TILE + '_slab[type=bottom]').set(30, 1, CZ, 'birch_pressure_plate').set(30, 1, CZ - 1, 'birch_button[face=floor,facing=north]')
    for z in (CZ - 1, CZ + 1):
        k.set(CX - 1, 1, z, 'green_candle[candles=1,lit=false]').set(CX + 1, 1, z, 'green_candle[candles=1,lit=false]')
    return k.lean().settle()


# 9. The lighthouse

LAMP = ['.ggg.', 'ggggg', '..y..', '..b..', '.bbb.']
SEE = ['bbbbbbb', 'bbwwwbb', 'bwbbbbb', 'bbwwwbb', 'bbbbbwb', 'bbwwwbb', 'bbbbbbo']
PLATE = ['lllllllllllllllll', 'lllllllggggglllll', 'lllllggggggggglll', 'llllgggggggggggll', 'lllwwwllyyylllwll', 'lllwwwllyyyllllll', 'lllwwwlllllllllll', 'lllwwwlllllllllll', 'lllwwwlllllllllll',
         'llwwwwwllllllllll', 'llwwwwwlwwwlwwwll', 'cssssscwwwwbwwwwc', 'ccccccccccccccccc']


def lamp_house(c):
    """The lighthouse of a library is a reading lamp. It has a green shade and leans over an open book, which is the mole. The thirtieth reading room is the bulb: a round glass room under
    the shade with a glass floor, and the page lies seventy blocks below it. A stair winds up to it between shelves, past a palm somebody grew from a date stone."""
    k = Room(c.build('library_lighthouse', (64, 106, 64), 'the thirtieth reading room is the bulb of the lighthouse, which is a reading lamp with a green shade and leans over an open book as big '
                     'as a mole. The crew found the note at its door that sends you to the twenty ninth'))
    TX, TZ, BX, BZ, SZ, RIM = 32, 17, 32, 36, 29, 80  # the tower, the bulb, the middle of the shade and its rim
    square = k.plan(lambda x, z: max(abs(x - TX), abs(z - TZ)) <= 11)
    eight = k.plan(lambda x, z: max(abs(x - TX), abs(z - TZ)) <= 8 and abs(x - TX) + abs(z - TZ) <= 11)
    tall = k.plan(lambda x, z: math.hypot(x - TX, z - TZ) <= 6.4)
    turn = {(x, z): spin(x, z, TX, TZ) for x in range(64) for z in range(64)}
    STONE = ('stone', 'andesite', 'tuff', 'calcite', 'calcite', 'diorite')

    # the mole: rocks, the foot of the lamp and the book
    def page(d):
        return 2.0 if d <= 1 else 2 + 4.8 * (1 - math.exp(-(d - 1) / 2.0)) - (0.0062 * (d - 6) ** 2 if d > 6 else 0)

    book = k.plan(lambda x, z: 5 <= x <= 59 and 34 <= z <= 59)
    board = k.plan(lambda x, z: 4 <= x <= 60 and 33 <= z <= 60)
    foot = {p: 3 if r <= 14.5 else 2 if r <= 15.5 else 1 for p in turn for r in [math.hypot(p[0] - TX, p[1] - TZ)] if r <= 16.5}
    blobs = ((9, 15, 10, 6.5), (4, 27, 6, 3.5), (16, 4, 7, 3.5), (55, 12, 9, 8.5), (60, 25, 6, 4), (47, 3, 6, 3), (32, 0, 5, 1.6), (1, 41, 4, 2.4), (62, 47, 3.5, 2.6), (2, 58, 5, 2.2), (62, 61, 4, 2.4),
             (46, 62, 4, 1.4))
    for (x, z) in turn:
        h = max(a * max(0.0, 1 - ((x - cx) ** 2 + (z - cz) ** 2) / r / r) ** 0.6 for cx, cz, r, a in blobs)
        h += 0.7 * math.sin(x * 1.9 + z * 0.7) * math.sin(z * 1.3 - x * 0.4) if h > 0.3 else 0
        if (x, z) not in board and (x, z) not in foot and h > 0.35 and not (z > 60 and 13 < x < 42):
            for y in range(max(1, math.ceil(h))):
                vein = math.sin(x * 0.45 + y * 0.9) + math.sin(z * 0.5 - y * 0.7 + x * 0.2) + k.rng.random() * 0.7
                k.set(x, y, z, 'mossy_cobblestone' if y == 0 and k.rng.random() < 0.5 else STONE[int((vein + 2) / 4.71 * 5.99)])
            if h > 2 and k.rng.random() < 0.3 and (x, z) not in square:
                k.set(x, math.ceil(h) - 1, z, 'moss_block')
                if k.rng.random() < 0.6:
                    k.set(x, math.ceil(h), z, k.rng.choice(('fern', 'short_grass', 'moss_carpet', 'azalea', 'pink_tulip')))
    for x, z in board:
        k.set(x, 0, z, 'brown_terracotta')
    for x, z in ((4, 33), (60, 33), (4, 60), (60, 60)):
        k.set(x, 0, z, 'gold_block')
    k.cover(lambda x, z: max(foot[(x, z)], 2 if abs(x - TX) <= 2 and z > TZ and (x, z) not in book else 0) if (x, z) in foot and (x, z) not in book else None, SAND, drop=lambda x, z: 0)
    for x, z in set(foot) - book:
        for y in range(next((y for y in range(4) if not k.empty(x, y, z)), 0)):
            k.set(x, y, z, SAND)

    ink, flat = {}, set()
    paint = {'l': 'light_blue_concrete', 'g': 'green_concrete', 'w': 'white_concrete', 'y': 'yellow_concrete', 'c': 'cyan_concrete', 's': 'stone', 'b': 'blue_concrete', 'o': 'gold_block'}
    # It is read from the lamp, so the top is in the south and the lines begin in the east.
    for rows, x1, z1 in ((SEE, 57, 57), (PLATE, 27, 57)):
        for j, row in enumerate(rows):
            for i, letter in enumerate(row):
                ink[(x1 - i, z1 - j)] = paint[letter]
                flat.add((x1 - i, z1 - j))
    for x0, x1, z0, z1 in ((36, 57, 36, 57), (9, 28, 36, 42)):
        for z in range(z1, z0 - 1, -3):
            x = x1
            while x >= x0:
                n = k.rng.choice((2, 3, 3, 4, 5, 6))
                for i in range(x, max(x0 - 1, x - n), -1):
                    if (i, z) not in flat and (i + 1, z) not in flat:
                        ink[(i, z)] = 'polished_blackstone'
                x -= n + 1
    k.cover(lambda x, z: (round(page(abs(x - 32))) if (x, z) in flat else page(abs(x - 32))) if (x, z) in book else None, lambda x, y, z: ink.get((x, z), WHITE), drop=lambda x, z: 1)
    for x, z in book:
        side = 'x' if z in (34, 59) else 'z' if x in (5, 59) else None
        top = (round(page(abs(x - 32))) if (x, z) in flat else math.ceil(half(page(abs(x - 32))))) - 1
        for y in range(1, top):
            k.set(x, y, z, 'quartz_pillar[axis=%s]' % side if side else WHITE)
    for z in range(34, 60):
        k.fill(31, 1, z, 33, 1, z, 'light_blue_wool')

    # the shell of the tower
    def shell(plan, y0, y1, piers):
        rim = k.rim(plan)
        for x, z in rim:
            k.fill(x, y0, z, x, y1, z, ASH).set(x, y1, z, CUT)
        k.band(plan, y1, 'smooth_quartz_stairs[facing={in},half=top]')
        for x, z in piers:
            k.fill(x, y0, z, x, y1 - 1, z, PIER).set(x, y0, z, CARVED).set(x, y1 - 1, z, CARVED).set(x, y1, z, WHITE)
        for x, z in rim:
            a, b = abs(x - TX), abs(z - TZ)
            if min(a, b) <= 1:
                k.fill(x, y0 + 2, z, x, y1 - 3, z, 'glass')
    shell(square, 3, 36, [(TX + s * a, TZ + t * b) for s in (-1, 1) for t in (-1, 1) for a, b in ((3, 12), (7, 12), (12, 3), (12, 7))])
    k.band(square, 3, CUT, lambda x, z: abs(x - TX) > 2 or z < TZ).band(square, 4, 'smooth_sandstone_stairs[facing={in},half=bottom]', lambda x, z: abs(x - TX) > 2 or z < TZ)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = TX + 11 * sx, TZ + 11 * sz
            k.fill(x - 1, 0, z - 1, x + 1, 38, z + 1, WHITE)
            for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                k.fill(x + a, 4, z + b, x + a, 37, z + b, PIER)
            k.fill(x - 1, 39, z - 1, x + 1, 39, z + 1, TILE).set(x, 40, z, TILE)
    shell(eight, 37, 58, [(TX + s * a, TZ + t * b) for s in (-1, 1) for t in (-1, 1) for a, b in ((3, 9), (9, 3))])
    ribs = k.round_piers(tall, TX, TZ, 7.4, 8)
    shell(tall, 59, 79, ribs)
    for x, z in ribs:
        k.air(x, 74, z, x, 78, z)

    for x, z in k.rim(square):
        d = min(abs(x - TX), abs(z - TZ))
        for y0 in (8, 17, 26):
            if d in (4, 5, 6, 8, 9):
                k.fill(x, y0, z, x, y0 + (6 if d in (5, 8, 9) else 5), z, HOLE)
    for x, z in k.rim(eight):
        if min(abs(x - TX), abs(z - TZ)) > 3:
            k.fill(x, 41, z, x, 46, z, HOLE).fill(x, 49, z, x, 54, z, HOLE)

    # the shade, the bulb and the label on its cord
    top = {}
    for x, z in turn:
        u, v = abs(x - 32) / 25.5, abs(z - SZ) / 20.4
        far = u ** 2.6 + v ** 2.6
        if far < 1:
            top[(x, z)] = (RIM + math.floor(16 * (1 - far) ** 0.5), math.atan2((z - SZ) / 20.4, (x - 32) / 25.5), math.hypot(x - 32, z - SZ))
    for (x, z), (y1, angle, r) in top.items():
        near = [top[(x + a, z + b)][0] if (x + a, z + b) in top else RIM - 1 for a, b in N4]
        t = (angle / TAU * 24 + 0.5) % 1.0
        rib = abs(t - 0.5) * r * TAU / 24 < 0.62
        for y in range(min(y1, min(near) + 1), y1 + 1):
            edge = y in (RIM, RIM + 6, RIM + 12) or r < 3.5
            k.set(x, y, z, TILE if rib or edge else 'cyan_stained_glass' if y < RIM + 6 else 'lime_stained_glass' if y == RIM + 7 or y > RIM + 12 else 'green_stained_glass')
    for x in range(BX - 8, BX + 9):
        for y in range(69, 88):
            for z in range(BZ - 8, BZ + 9):
                r = math.sqrt((x - BX) ** 2 + (y - 78) ** 2 + (z - BZ) ** 2)
                if 6.7 < r <= 7.7:
                    k.set(x, y, z, 'glass' if y < 74 else 'white_stained_glass')
    k.drum(BX, 84, 94, BZ, 2.3, 'waxed_cut_copper', inside='waxed_cut_copper')
    k.fill(50, 68, 45, 50, 81, 45, 'brown_wool')
    paint = {'w': 'white_wool', 'g': 'green_wool', 'y': 'yellow_wool', 'b': 'blue_wool', 'n': 'brown_wool'}
    card = ['..wnw..', '.wwwww.'] + ['w%sw' % r.replace('.', 'w') for r in LAMP] + ['wwwwwww']
    for j, row in enumerate(reversed(card)):
        for i, letter in enumerate(row):
            if letter in paint:
                k.fill(43 + 2 * i, 52 + 2 * j, 45, 44 + 2 * i, 53 + 2 * j, 45, paint[letter])

    # inside: a stair between shelves, from the palm at the bottom to the lamp at the top
    def climb(plan, y0, y1, turns, start, bays, low):
        """A winding stair inside a storey of the tower: the second and third ring from the wall are the steps and the fourth is the rail. The first ring inside the wall is shelves that
        climb with it. low is where the shelves begin. Returns the well and the cells of the last part, where people come up through the floor."""
        (_, shelf, a, b, rail), well = k.layers(plan, 5)
        pitch = (y1 - y0) / turns
        along = {p: (turn[p] - start) % 1.0 for p in shelf | a | b | rail}
        slot = {p for p in shelf if min(abs(p[0] - TX), abs(p[1] - TZ)) <= 1}
        level = lambda p, n: y0 + 1 + (along[p] + n) * pitch  # noqa: E731
        hole = set()
        order, steps = ({p: i for i, p in enumerate(sorted(ring, key=lambda p: turn[p]))} for ring in (rail, b))
        for p in a | b | rail | slot:
            x, z = p
            for n in range(math.ceil(turns)):
                if along[p] + n > turns:
                    continue
                h = half(level(p, n))
                y = math.ceil(h) - 1
                if h > y1 - 3.6:
                    hole.add(p) if h < y1 + 0.5 else None
                if y <= y0:
                    continue
                if p in rail:
                    k.set(x, y, z, WHITE).set(x, y + 1, z, 'birch_fence')
                    if (order[p] + n * 3) % 7 == 3:
                        k.set(x, y + 2, z, 'lantern')
                else:
                    k.set(x, y, z, 'birch_planks' if h == y + 1 else 'birch_slab[type=bottom]')
                if y - 1 > y0:
                    k.set(x, y - 1, z, WHITE)
                    if p in b and (steps[p] + n * 5) % 9 == 4 and y - 5 > y0:
                        k.set(x, y - 2, z, 'lantern[hanging=true]')
        for p in shelf - slot:
            x, z = p
            bay = math.floor(turn[p] * bays)
            mates = sorted((q for q in shelf - slot if math.floor(turn[q] * bays) == bay), key=lambda q: turn[q])
            for n in range(math.ceil(turns)):
                if min(along[q] for q in mates) + n > turns or level(p, n) < low:
                    continue
                base = math.ceil(max(level(q, n) for q in mates)) - 1
                post = p == mates[0]
                for y in range(math.floor(level(p, n)) - 1, base + 1):
                    k.set(x, y, z, HOLE)
                for j in range(1, 7):
                    if base + j <= plan_top(plan):
                        k.set(x, base + j, z, PIER if post else HOLE if j in (3, 6) else k.roll())
        return well, hole

    def plan_top(plan):
        return 35 if plan is square else 57 if plan is eight else 79

    def deck(cells, y, open_, block='birch_planks'):
        """A floor with a rail round its holes."""
        for x, z in cells - open_:
            k.set(x, y, z, block)
            if any((x + i, z + j) in open_ and k.empty(x + i, y, z + j) and k.empty(x + i, y - 1, z + j) for i, j in N4) and k.empty(x, y + 1, z):
                k.set(x, y + 1, z, 'birch_fence')

    for plan, y0, y1 in ((square, 3, 35), (eight, 31, 57), (tall, 55, 79)):
        ring = k.rim(plan)
        for x, z in plan - ring:
            for y in range(y0, y1 + 1):
                if y > {3: 0, 31: 35, 55: 57}[y0]:
                    k.set(x, y, z, ASH if (x, z) in k.rim(plan - ring) and min(abs(x - TX), abs(z - TZ)) > 1 else 'air')
    one = square - k.rim(square)
    two = eight - k.rim(eight)
    three = tall - k.rim(tall)
    inner = lambda plan: plan - k.rim(plan)  # noqa: E731
    for x, z in one - eight:
        k.set(x, 36, z, CUT)
    for x, z in two - tall:
        k.set(x, 58, z, CUT)
    _, h1 = climb(square, 2, 30, 2.5, 0.30, 16, 3)
    w2, h2 = climb(eight, 30, 54, 2.0, 0.0, 8, 37)
    w3, h3 = climb(tall, 54, 74, 2.0, 0.35, 8, 59)
    deck(inner(one), 30, w2 | h1)
    deck(inner(two), 54, w3 | h2)
    deck(inner(three), 74, w3 | h3)
    for x, z in inner(one):
        k.set(x, 2, z, WHITE if (x + z) % 2 else SAND)

    # the doors: in from the book, out to the terraces in the west and the north, and out to the lamp
    k.fill(30, 3, 28, 34, 8, 28, WHITE).fill(30, 8, 28, 34, 8, 28, CARVED).air(31, 3, 27, 33, 7, 29).fill(31, 2, 27, 33, 2, 29, CUT)
    k.air(23, 37, 16, 25, 40, 18).fill(23, 36, 16, 25, 36, 18, CUT).fill(23, 41, 16, 25, 41, 18, WHITE)
    k.air(31, 59, 10, 33, 62, 12).fill(31, 58, 10, 33, 58, 12, CUT).fill(31, 63, 10, 33, 63, 12, WHITE)
    k.air(31, 75, 22, 33, 78, 24).fill(31, 74, 22, 33, 74, 24, 'birch_planks').fill(31, 79, 22, 33, 79, 24, WHITE)
    # the terraces
    for (x, z) in turn:
        a, b, r = abs(x - TX), abs(z - TZ), math.hypot(x - TX, z - TZ)
        if (x, z) not in eight and max(a, b) <= 12 and k.empty(x, 37, z):
            k.set(x, 36, z, CUT)
            if max(a, b) == 12:
                k.set(x, 37, z, WHITE if (x + z) % 3 else CARVED)
        if (x, z) not in tall and (x, z) in eight | k.skirt(eight):
            k.set(x, 58, z, CUT)
            if (x, z) not in eight:
                k.set(x, 59, z, WHITE if (x + z) % 3 else CARVED)
        if 6.4 < r <= 9.2 and (x, z) not in tall:
            k.set(x, 74, z, 'birch_planks' if r <= 8.4 else WHITE).set(x, 73, z, 'smooth_quartz_slab[type=top]')
            if r > 8.4 and not (abs(x - TX) <= 1 and z > TZ):
                k.set(x, 75, z, 'birch_fence')

    # the neck through the shade, a ladder in it and a lookout on top of the lamp
    neck = k.plan(lambda x, z: math.hypot(x - TX, z - TZ) <= 4.4)
    for x, z in tall:
        k.set(x, 80, z, WHITE)
    for x, z in neck:
        edge = (x, z) in k.rim(neck)
        for y in range(80, 99):
            k.set(x, y, z, 'waxed_cut_copper' if edge and y in (81, 97) else ASH if edge else 'air')
    for (x, z) in turn:
        r = math.hypot(x - TX, z - TZ)
        if r <= 6.6:
            k.set(x, 98, z, 'glass' if r < 1.9 else WHITE)
            if r > 4.4:
                k.set(x, 97, z, 'smooth_quartz_slab[type=top]')
    for x, z in k.rim(k.plan(lambda x, z: math.hypot(x - TX, z - TZ) <= 6.6)):
        k.set(x, 99, z, 'birch_fence')
    for x in (30, 31, 32, 33, 34):
        k.set(x, 99, 20, 'birch_stairs[facing=north,half=bottom]')
    k.drum(32, 95, 97, SZ, 1.6, 'waxed_cut_copper', inside='waxed_cut_copper').set(32, 98, SZ, 'waxed_cut_copper').set(32, 99, SZ, 'gold_block')
    k.fill(TX, 75, TZ - 4, TX, 79, TZ - 4, HOLE).ladder(TX, TZ - 3, 75, 98, 'south')
    k.fill(31, 75, 24, 33, 78, 24, 'air')

    # the bridge to the bulb, and the bulb
    for z in range(25, 31):
        k.fill(31, 74, z, 33, 74, z, 'birch_planks').fill(31, 73, z, 33, 73, z, 'smooth_quartz_slab[type=top]')
        if z < 29:
            k.set(30, 74, z, WHITE).set(34, 74, z, WHITE).set(30, 75, z, 'birch_fence').set(34, 75, z, 'birch_fence')
    k.air(31, 75, 27, 33, 77, 31)
    for x in range(BX - 7, BX + 8):
        for z in range(BZ - 7, BZ + 8):
            r = math.hypot(x - BX, z - BZ)
            if r <= 6.4 and not (z < 31 and abs(x - BX) <= 1) and (r >= 4.5 or z >= 39 and abs(x - BX) <= 2):
                k.set(x, 74, z, WHITE)
    k.fill(31, 73, 25, 33, 73, 28, 'smooth_quartz_slab[type=top]')
    for i in range(12):
        a = i / 12 * TAU
        for y in range(83 + i % 2, 85):
            k.set(BX + math.cos(a) * 3, y, BZ + math.sin(a) * 3, 'ochre_froglight')
    for x, z, way in ((28, 32, 'north'), (27, 33, 'west'), (36, 32, 'north'), (37, 33, 'east'), (27, 39, 'west'), (28, 40, 'south'), (37, 39, 'east'), (36, 40, 'south')):
        k.set(x, 75, z, 'birch_stairs[facing=%s,half=bottom]' % way)
    for x in (26, 38):
        for z in (35, 36, 37):
            k.set(x, 75, z, HOLE).set(x, 76, z, ROLL if z != 36 else HOLE).set(x, 77, z, HOLE)
        k.set(x, 78, 36, 'potted_fern')
    for i in range(8):
        a = (i + 0.5) / 8 * TAU
        k.set(BX + math.cos(a) * 5.9, 80, BZ + math.sin(a) * 5.9, 'light[level=15]').set(BX + math.cos(a) * 3.6, 73, BZ + math.sin(a) * 3.6, 'light[level=15]')
    k.set(31, 75, 40, 'birch_stairs[facing=west,half=top]').set(32, 75, 40, 'birch_slab[type=top]').set(33, 75, 40, 'birch_stairs[facing=east,half=top]').set(32, 75, 41, 'birch_stairs[facing=south,half=bottom]')
    k.light(31, 76, 40).set(32, 76, 40, OPEN).set(33, 76, 40, SHUT % 2)
    k.note(34, 75, 40, 'Please read downwards', 'This lamp has a shade, so it lights the book and nothing else. Ships have written to complain. Their letters are shelved under L, for late.',
           'The cord outside is the switch. The label on it asks you to leave the cord alone.', facing='north')
    k.loot(30, 75, 41, 'north')

    # the palm in the well and the lamps over it
    for x, z in inner(one):
        r = math.hypot(x - TX, z - TZ)
        if r <= 2.4:
            k.set(x, 3, z, CUT if r > 1.5 else 'grass_block').set(x, 4, z, 'fern' if r <= 1.5 and r > 0 else 'air')
    for y in range(4, 21):
        k.set(TX + (y > 12), y, TZ, 'jungle_log[axis=y]')
    for i in range(9):
        a = i / 9 * TAU + 0.2
        for t, dy in ((1, 1), (2, 2), (3, 2), (4, 1), (5, 0), (5.6, -1), (5.9, -2)):
            x, z = TX + 1 + math.cos(a) * t, TZ + math.sin(a) * t
            if math.hypot(x - TX, z - TZ) < 6.3:
                k.set(x, 20 + dy, z, 'jungle_leaves[persistent=true]')
    k.set(TX - 2, 4, TZ, 'lantern').set(TX + 2, 4, TZ, 'lantern').set(TX, 4, TZ - 2, 'lantern').ball(TX + 1, 21, TZ, 1.4, 'jungle_leaves[persistent=true]').set(TX + 1, 20, TZ, 'jungle_log[axis=y]').plate(TX, 4, TZ + 2, 'south')
    for y in range(26, 98):
        if k.empty(TX, y, TZ):
            k.set(TX, y, TZ, 'lantern[hanging=true]' if y % 8 == 2 else 'iron_chain[axis=y]')

    # the two floors on the way: columns under the wall above and something to sit at
    for a, b in ((8, 3), (3, 8)):
        for sx in (-1, 1):
            for sz in (-1, 1):
                k.fill(TX + sx * a, 31, TZ + sz * b, TX + sx * a, 36, TZ + sz * b, PIER)
    for x, z in k.rim(eight):
        k.set(x, 36, z, WHITE)
    for x, z in k.rim(tall):
        k.set(x, 58, z, WHITE)
        if abs(abs(x - TX) - abs(z - TZ)) <= 0:
            k.fill(x, 55, z, x, 57, z, PIER)
    for x, z in k.rim(inner(square)):
        if min(abs(x - TX), abs(z - TZ)) > 1:
            for y in range(31, 36):
                if k.get(x, y, z) == ASH:
                    k.set(x, y, z, HOLE if y in (31, 34) or (x + z) % 4 == 0 else k.roll())
    for sx, sz in ((1, -1), (1, 1), (-1, 1)):
        x, z = TX + 8 * sx, TZ + 8 * sz
        k.set(x, 31, z, 'birch_slab[type=top]').light(x, 32, z).set(x - sx, 31, z, 'birch_slab[type=top]').set(x - sx, 32, z, OPEN)
        k.set(x - 2 * sx, 31, z, 'birch_stairs[facing=%s,half=bottom]' % ('west' if sx > 0 else 'east')).set(x, 31, z - sz, 'birch_stairs[facing=%s,half=bottom]' % ('north' if sz > 0 else 'south'))
    for sx in (-1, 1):
        for d in (-6, 6):
            k.set(TX + 11 * sx, 37, TZ + d, 'grass_block').grow(TX + 11 * sx, 38, TZ + d, 'azalea' if d > 0 else 'large_fern').plate(TX + 10 * sx, 37, TZ + d, 'west' if sx > 0 else 'east')
            k.set(TX + d, 37, TZ + 11 * sx, 'grass_block').grow(TX + d, 38, TZ + 11 * sx, 'large_fern' if d > 0 else 'flowering_azalea').plate(TX + d, 37, TZ + 10 * sx, 'north' if sx > 0 else 'south')
    for x in (31, 32, 33):
        k.set(x, 37, 27, 'birch_stairs[facing=north,half=bottom]').set(x, 37, 7, 'birch_stairs[facing=south,half=bottom]')
    k.set(36, 55, 20, 'birch_slab[type=top]').light(36, 56, 20).set(35, 55, 21, 'birch_stairs[facing=south,half=bottom]')
    # the desk of the post, by the door
    k.fill(37, 3, 23, 39, 3, 23, 'birch_slab[type=top]').set(37, 3, 24, 'birch_stairs[facing=west,half=top]').set(37, 3, 25, 'birch_slab[type=top]')
    k.chair(38, 3, 24, 'north', 'birch_stairs').light(39, 4, 23).set(38, 4, 23, OPEN).set(37, 4, 23, SHUT % 3).set(37, 4, 25, 'potted_azalea_bush')
    k.note(29, 3, 30, 'Thirtieth reading room', 'See the twenty ninth.',
           'The palm on the stairs grew from a date stone somebody dropped. Nothing may be eaten on the stairs. The dates are very good.', facing='south')

    for cx, cz, what in ((8, 17, 'flowering_azalea'), (56, 13, 'azalea'), (14, 6, 'large_fern')):
        y = next(y for y in range(12, -1, -1) if not k.empty(cx, y, cz) and k.get(cx, y, cz) not in ('fern', 'short_grass', 'moss_carpet', 'azalea', 'pink_tulip'))
        k.set(cx, y, cz, 'grass_block').grow(cx, y + 1, cz, what)
        y2 = next(y for y in range(12, -1, -1) if not k.empty(cx, y, cz + 1) and k.get(cx, y, cz + 1) not in ('fern', 'short_grass', 'moss_carpet', 'azalea', 'pink_tulip'))
        k.plate(cx, y2 + 1, cz + 1, 'south')

    # the landing, the ribbon in the book and the boat on its hooks
    k.fill(27, 0, 61, 37, 0, 62, CUT).fill(27, 0, 63, 37, 0, 63, 'smooth_sandstone_slab[type=bottom]')
    k.fill(31, 1, 60, 33, 1, 60, 'light_blue_wool').fill(31, 1, 61, 33, 1, 61, 'smooth_sandstone_stairs[facing=north,half=bottom]')
    for x in (28, 36):
        k.fill(x, 1, 61, x, 3, 61, 'stripped_jungle_log[axis=y]').set(x, 4, 61, 'lantern')
    for x in (15, 21):
        k.fill(x, 1, 60, x, 7, 60, 'stripped_jungle_log[axis=y]').fill(x, 7, 61, x, 7, 62, 'stripped_jungle_log[axis=z]').fill(x, 5, 62, x, 6, 62, 'iron_chain[axis=y]')
    k.fill(14, 3, 62, 22, 3, 62, 'birch_planks')
    for x in range(14, 23):
        k.set(x, 3, 61, 'birch_stairs[facing=south,half=top]').set(x, 3, 63, 'birch_stairs[facing=north,half=top]').set(x, 4, 61, 'smooth_quartz_slab[type=bottom]').set(x, 4, 63, 'smooth_quartz_slab[type=bottom]')
    for x, way in ((13, 'east'), (23, 'west')):
        k.set(x, 3, 62, 'birch_stairs[facing=%s,half=top]' % way).set(x, 4, 62, 'smooth_quartz_slab[type=top]')
    for x in (15, 18, 21):
        k.set(x, 4, 62, 'birch_slab[type=bottom]')

    # the hole a worm has eaten into the book, from the edge to a room under the page and out through a line
    walk = [(42, 59 - i) for i in range(8)] + [(43, 51), (44, 50), (45, 49), (46, 48), (47, 47)]
    for px, pz in walk:
        for x in range(px - 2, px + 3):
            for z in range(pz - 1, min(60, pz + 2)):
                for y in range(1, 5):
                    if (x - px) ** 2 + (y - 1.8) ** 2 <= 2.6:
                        k.set(x, y, z, 'air')
    for x in range(43, 52):
        for z in range(39, 49):
            for y in range(1, 5):
                if math.hypot(x - 47, z - 44) + max(0, y - 3) * 0.9 <= 3.6:
                    k.set(x, y, z, 'air')
    k.air(47, 5, 43, 48, 8, 44)
    for x in range(38, 54):
        for z in range(37, 60):
            for y in range(1, 6):
                if k.get(x, y, z) == WHITE and any(k.empty(x + a, y, z + b) for a, b in N4) and y < page(abs(x - 32)) - 1:
                    k.set(x, y, z, 'quartz_pillar[axis=%s]' % ('z' if k.empty(x + 1, y, z) or k.empty(x - 1, y, z) else 'x'))
    k.ladder(47, 42, 1, 6, 'south', WHITE).set(47, 6, 41, WHITE)
    for x, z in ((44, 44), (46, 45), (48, 42), (47, 47), (43, 52), (42, 55)):
        if k.empty(x, 1, z):
            k.set(x, 1, z, OPEN)
    k.set(45, 1, 42, 'white_wool').set(44, 1, 43, OPEN).set(45, 1, 43, OPEN).set(46, 1, 41, 'fern').set(46, 0, 41, 'moss_block').set(50, 1, 44, 'lantern')
    k.note(49, 1, 46, 'To the worm', 'You have eaten from the first page to the fortieth and then up. A bill was sent.', 'You have eaten the bill.', facing='west')
    k.loot(45, 1, 46, 'east')

    # light that falls on the page and up into the glass
    for x, z in book:
        r = math.hypot(x - BX, (z - BZ - 6) * 1.2)
        if (x + 2) % 6 == 0 and (z + 1) % 6 == 0:
            y = next(y for y in range(12, 0, -1) if not k.empty(x, y, z)) + 1
            k.set(x, y, z, 'light[level=%d]' % max(6, round(15 - r * 0.28)))
    for i in range(12):
        a = i / 12 * TAU
        x, z = round(32 + math.cos(a) * 18), round(SZ + math.sin(a) * 14)
        y = top[(x, z)][0] - 1
        while not k.empty(x, y, z):
            y -= 1
        k.set(x, y, z, 'light[level=15]')
    return k.settle()


# 10. The garden courts

def yard(c, name, high, why, field):
    """The ground of a garden court: a walk from room to room along the quay, where nothing may stand, and behind it field(x, z)."""
    k = Room(c.build(name, (60, high, 40), why))
    for x in range(60):
        for z in range(40):
            walk_ = 2 <= z <= 6
            k.set(x, 0, z, (WHITE if (x - 2) % 8 else LINE) if walk_ else CUT if z in (0, 1, 7) else field(x, z))
    return k


LINE = 'light_blue_concrete'


def fig_court(c):
    """The court of the fig. It came up under the long table, and when it was grown it had taken half of the table along, with the floor under it, the chairs and the lamp. People still read there."""
    TX, TZ, UP = 30, 22, 11
    away = lambda x, z: math.hypot(x - TX, z - TZ)  # noqa: E731
    k = yard(c, 'library_court_1', 36, 'a fig came up under the round reading table and took half of it along, floor, chairs and lamp. The other half still stands on the ground and both are in use',
             lambda x, z: CUT if round(away(x, z)) in (12, 13) else (SAND if (x + z) % 2 else WHITE) if away(x, z) < 12 else SAND if (x // 2 + z // 2) % 2 else FIGURED if (x % 4, z % 4) == (1, 1) else CUT)
    BARK, LEAF = 'acacia_wood', ['jungle_leaves[persistent=true]', 'jungle_leaves[persistent=true]', 'oak_leaves[persistent=true]', 'mangrove_leaves[persistent=true]']

    def limb(points, r0, r1):
        """A limb through some points that gets thinner on the way."""
        n = len(points) - 1
        for i in range(n):
            p, q = points[i], points[i + 1]
            m = max(2, int(max(abs(q[j] - p[j]) for j in range(3)) * 2))
            for s in range(m + 1):
                t = s / m
                k.ball(*(p[j] + (q[j] - p[j]) * t for j in range(3)), r0 + (r1 - r0) * (i + t) / n, BARK)

    # the half of the table that stayed, and the place where the other half was
    up = set()
    for x in range(TX - 14, TX + 15):
        for z in range(TZ - 14, TZ + 15):
            r = away(x, z)
            east = x > TX + 0.45 * math.sin(z * 1.7)
            if r <= 11.6 and east:
                k.set(x, 0, z, 'rooted_dirt' if k.rng.random() < 0.3 else 'coarse_dirt' if r < 7 else 'grass_block')
                if r > 6 and k.rng.random() < 0.34:
                    k.grow(x, 1, z, k.rng.choice(('fern', 'short_grass', 'large_fern', 'oxeye_daisy', 'azure_bluet')))
                if r <= 11 + 0.8 * math.sin(x * 2.1 + z):
                    up.add((x, z))
                    k.set(x, UP, z, CUT if r > 10.4 else SAND if (x + z) % 2 else WHITE).set(x, UP - 1, z, 'rooted_dirt')
                    if r < 9 or k.rng.random() < 0.45:
                        k.set(x, UP - 2, z, ['rooted_dirt', 'coarse_dirt'])
                        if k.rng.random() < 0.3:
                            k.set(x, UP - 3, z, 'hanging_roots')
            y = UP + 1 if east else 1
            if 6 < r <= 8.4:
                k.set(x, y, z, 'birch_slab[type=top]')
    for side, y in ((1, UP + 1), (-1, 1)):
        for i in range(9):
            a = (i + 0.5) / 9 * math.pi - math.pi / 2
            for r, turned in ((9.4, 1), (5.0, -1)):
                if turned < 0 and (i % 2 or side < 0 and i < 3):
                    continue
                x, z = round(TX + side * math.cos(a) * r), round(TZ + math.sin(a) * r)
                if (side > 0) == ((x, z) in up) and k.empty(x, y, z):
                    k.chair_at(x, y, z, (TX, TZ) if turned > 0 else (TX + (x - TX) * 3, TZ + (z - TZ) * 3))
            x, z = round(TX + side * math.cos(a) * 7.3), round(TZ + math.sin(a) * 7.3)
            if (side > 0) == ((x, z) in up):
                k.light(x, y + 1, z) if i % 3 == 1 else k.work(x, y + 1, z, 0.9)
    edge = {p for p in up if any((p[0] + i, p[1] + j) not in up for i, j in N4)}
    for x, z in edge:
        if away(x, z) > 9.6 and k.empty(x, UP + 1, z):
            k.set(x, UP + 1, z, 'birch_fence')
    # the tree
    for i in range(7):
        a = i / 7 * TAU
        far = (7.5, 6, 8, 6.5, 7, 9, 6)[i]
        limb([(TX + math.cos(a) * 1.4, 3.4, TZ + math.sin(a) * 1.4), (TX + math.cos(a) * 3.2, 1.2, TZ + math.sin(a) * 3.2), (TX + math.cos(a + 0.3) * far, 0.4, TZ + math.sin(a + 0.3) * far)], 1.0, 0.5)
    for i in range(5):
        a = i / 5 * TAU
        limb([(TX + math.cos(a) * 1.5, 0, TZ + math.sin(a) * 1.5), (TX + math.cos(a + 0.6) * 1.2, 6, TZ + math.sin(a + 0.6) * 1.2), (TX + math.cos(a + 1.3) * 1.3, 13, TZ + math.sin(a + 1.3) * 1.3)], 1.5, 1.1)
    crown = []
    for a, r, y in ((0.0, 9, 21), (0.8, 11, 19), (1.7, 9, 22), (2.5, 12, 18), (3.3, 10, 21), (4.1, 12, 19), (4.9, 9, 22), (5.6, 12, 18), (2.0, 3, 26), (5.0, 4, 27)):
        end = (TX + math.cos(a) * r, y, TZ + math.sin(a) * r * 0.9)
        limb([(TX + math.cos(a) * 0.9, 12, TZ + math.sin(a) * 0.9), (TX + math.cos(a) * r * 0.45, 12 + (y - 12) * 0.62, TZ + math.sin(a) * r * 0.42), end], 1.15, 0.6)
        crown.append(end)
    for a in (-1.0, -0.3, 0.4, 1.1):
        limb([(TX + math.cos(a), 4, TZ + math.sin(a)), (TX + math.cos(a) * 5, 7, TZ + math.sin(a) * 5), (TX + math.cos(a) * 9.5, UP - 2, TZ + math.sin(a) * 9.5)], 1.1, 0.6)
    for x0, y0, z0 in crown:
        for dx, dy, dz, r in ((0, 1, 0, 4.2), (2.5, 0, 1.5, 3.0), (-2, 0.5, -2.5, 3.0), (1, 1.5, -2.5, 2.8)):
            for x in range(int(x0 + dx - r - 1), int(x0 + dx + r + 2)):
                for y in range(int(y0 + dy - r), int(y0 + dy + r + 1)):
                    for z in range(max(8, int(z0 + dz - r - 1)), min(39, int(z0 + dz + r + 2))):
                        d = math.sqrt((x - x0 - dx) ** 2 + ((y - y0 - dy) / 0.62) ** 2 + (z - z0 - dz) ** 2)
                        if d < r and (d < r - 1 or k.rng.random() < 0.72) and 0 <= x < 60 and y > 15:
                            k.soft(x, y, z, LEAF)

    # the stair the post has put round the trunk, and a ladder on to the crown
    STEP = 0.77
    for x in range(TX - 7, TX + 8):
        for z in range(TZ - 7, TZ + 8):
            r, t = away(x, z), (spin(x, z, TX, TZ) - 0.02) % 1.0
            if 3.3 < r <= 6.2 and t <= STEP:
                h = half(1 + t / STEP * (UP - 0.0))
                y = math.ceil(h) - 1
                if y < 1:
                    continue
                if r <= 5.4:
                    k.air(x, y, z, x, y + 3, z).set(x, y, z, 'birch_planks' if h == y + 1 else 'birch_slab[type=bottom]')
                    if (x + z) % 3 == 0 and y > 3 and r < 4.4:
                        k.soft(x, y - 1, z, 'birch_stairs[facing=%s,half=top]' % ('east' if abs(x - TX) > abs(z - TZ) and x < TX else 'west' if abs(x - TX) > abs(z - TZ) else 'south' if z < TZ else 'north'))
                elif y > 1:
                    k.air(x, y, z, x, y + 2, z).set(x, y, z, 'birch_planks').set(x, y + 1, z, 'birch_fence')
    for x, z in ((TX, TZ - 5), (TX, TZ - 4), (TX + 1, TZ - 5), (TX + 1, TZ - 4)):
        k.set(x, UP, z, 'birch_planks').air(x, UP + 1, z, x, UP + 3, z)

    # a loggia at the back, and beds for everything that was planted on purpose
    for x in range(3, 57):
        k.set(x, 1, 38, HOLE if (x - 3) % 6 else PIER)
        for z in range(33, 40):
            y = 7 + (z - 33) // 2
            k.set(x, y, z, TILE + '_stairs[facing=south,half=bottom]' if (z - 33) % 2 == 0 else TILE).soft(x, y - 1, z, 'birch_planks') if z < 39 else None
        for z in (33, 34):
            k.set(x, 6, z, WHITE)
        if (x - 3) % 6 == 0 or x == 56:
            k.fill(x, 1, 33, x, 5, 33, PIER).set(x, 1, 33, CARVED).set(x, 5, 33, CARVED).fill(x, 1, 38, x, 6, 38, PIER)
        elif (x - 3) % 6 in (2, 3, 4):
            k.set(x, 1, 37, 'birch_stairs[facing=south,half=bottom]')
            k.set(x, 2, 38, k.roll()).set(x, 3, 38, HOLE)
        else:
            k.set(x, 2, 38, 'potted_fern' if (x - 3) % 12 < 6 else 'potted_azalea_bush')
        if (x - 3) % 12 == 6:
            k.set(x, 6, 35, 'lantern[hanging=true]')
    plants = (('lilac', 'peony', 'lilac', 'grass'), ('rose_bush', 'poppy', 'red_tulip', 'poppy'), ('blue_orchid', 'cornflower', 'allium'), ('large_fern', 'fern', 'fern'), ('oxeye_daisy', 'azure_bluet', 'white_tulip'),
              ('sunflower', 'dandelion', 'orange_tulip', 'dandelion'))
    for i, what in enumerate(plants):
        x0, z0 = (3, 46)[i % 2], 9 + i // 2 * 8
        k.bed_of([(x, z) for x in range(x0, x0 + 11) for z in range(z0, z0 + 6)], [w for w in what if w != 'grass'], share=0.8)
        k.plate(x0 + (11 if i % 2 == 0 else -1), 1, z0 + 3, 'east' if i % 2 == 0 else 'west')
        tx = x0 + (2 if i % 2 == 0 else 8)
        for y in (2, 3):
            k.air(tx, y, z0 + 2, tx, y, z0 + 2)
        if i < 2 or i > 3:
            k.tree(tx, 2, z0 + 3, h=6, log='birch_log', leaves=('cherry_leaves', 'flowering_azalea_leaves')[i % 2] if i < 2 else 'azalea_leaves', r=2.6)
    for x0 in (0, 58):
        k.fill(x0, 1, 9, x0 + 1, 2, 32, 'azalea_leaves[persistent=true]')
        for z in (9, 20, 32):
            k.fill(x0, 1, z, x0 + 1, 3, z, WHITE)
    for x in range(4, 56, 8):
        k.fill(x, 1, 0, x + 4, 1, 0, 'flowering_azalea_leaves[persistent=true]').set(x - 1, 1, 0, CARVED).set(x + 5, 1, 0, CARVED)
    for x, z in ((24, 12), (19, 26), (38, 30), (42, 17), (26, 32), (35, 13)):
        y = next((y for y in range(30, 8, -1) if (k.get(x, y, z) or '').endswith('_wood') or 'leaves' in (k.get(x, y, z) or '') and k.empty(x, y - 1, z)), 0)
        if y:
            low = y
            while not k.empty(x, low - 1, z):
                low -= 1
            k.fill(x, low - 3, z, x, low - 1, z, 'iron_chain[axis=y]').set(x, low - 4, z, 'lantern[hanging=true]')
    k.note(TX - 4, 1, TZ - 12, 'Fig', 'Not on the list. It came up under the long table in spring and has taken half of it along. Readers were asked to stay in their seats.',
           'The stair was added in autumn, for those who had finished.', facing='north')
    k.note(TX + 3, UP + 1, TZ - 5, 'Upper half', 'The lamp on this half still works.',
           'One scroll lay across the middle. Both halves of it are being read and neither reader will say how it goes on.', facing='west')
    k.loot(TX + 3, UP + 1, TZ + 5, 'north')
    return k.settle()


# The heron of the water clock as somebody on the hall's side sees it: white, grey wing, dark feathers, yellow beak, leg and black crest.
WADER = ['......kkkk............', '.....wwwwkkkk.........', 'yyyywwewwwwkkkk.......', '..yyywwwwww...........', '.......wwww...........', '........www...........', '.......www............',
         '......www.............', '.....www..............', '.....www..............', '.....wwww.............', '......wwwwwwww........', '......wwwwggggggg.....', '.....wwwgggggggggg....',
         '.....wwggggggggggggg..', '......wwgggggggggdddd.', '......wwwwggggggdddddd', '........wwwwwwwdd..ddd', '..........wwlww.......', '............ll........', '............l.l.......',
         '............l..l......', '............l.ll......', '............l.........', '............l.........', '............l.........', '...........lll........']


def clock_court(c):
    """The court of the water clock. Water comes out of a jar, falls from bowl to bowl and fills a round tank. In the tank a heron stands on a float and rises, and its beak shows on a
    striped column how late a scroll is. It went past the last stripe long ago. A stair on arches climbs beside the bowls to the jar."""
    HX, HZ, R, LEG = 28, 20, 10, 31
    k = yard(c, 'library_court_2', 37, 'a water clock that shows how late a scroll is. The heron on the float rises with the water and has passed the last mark on the column years ago',
             lambda x, z: CUT if z > 34 or round(math.hypot(x - HX, z - HZ)) in (15, 16) else 'prismarine_bricks' if (x % 6, z % 6) == (2, 2) else SAND if (x // 2 + z // 2) % 2 else CUT)
    wet = lambda x, z: math.hypot(x - HX, z - HZ) <= R  # noqa: E731

    # the tank with its steps
    for x in range(60):
        for z in range(40):
            r = math.hypot(x - HX, z - HZ)
            dx, dz = HX - x, HZ - z
            way = ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else 'south' if dz > 0 else 'north'
            if r <= R:
                k.set(x, 0, z, 'sea_lantern' if (x % 5, z % 5) == (4, 0) and r > 4 else 'prismarine').fill(x, 1, z, x, 2, z, 'water')
            elif r <= R + 1.2:
                k.fill(x, 1, z, x, 2, z, WHITE)
            elif r <= R + 2.3:
                k.set(x, 1, z, WHITE).set(x, 2, z, 'smooth_quartz_stairs[facing=%s,half=bottom]' % way)
            elif r <= R + 3.5:
                k.set(x, 1, z, 'smooth_quartz_stairs[facing=%s,half=bottom]' % way)

    # the column with its stripes, and the heron on its float
    X0 = LEG - 12
    CX = X0 - 3
    k.drum(CX, 0, 31, HZ, 1.7, WHITE, inside=WHITE).drum(CX, 0, 3, HZ, 2.6, CUT, inside=CUT).drum(CX, 4, 4, HZ, 2.3, CARVED, inside=CARVED)
    for y, colour in ((7, 'lime'), (8, 'lime'), (13, 'yellow'), (14, 'yellow'), (18, 'orange'), (19, 'orange'), (23, 'red'), (24, 'red')):
        k.drum(CX, y, y, HZ, 1.7, colour + '_concrete', inside=colour + '_concrete')
    k.disc(CX, 31, HZ, 2.5, CARVED).disc(CX, 32, HZ, 2.6, TILE).disc(CX, 33, HZ, 1.6, TILE).set(CX, 34, HZ, TILE)
    k.disc(LEG, 2, HZ, 2.7, 'birch_planks').disc(LEG, 3, HZ, 2.7, 'birch_slab[type=bottom]').set(LEG, 3, HZ, 'birch_planks')
    ink = {'w': WHITE, 'g': 'light_gray_concrete', 'd': 'gray_concrete', 'k': 'black_concrete', 'y': 'yellow_terracotta', 'l': 'stripped_bamboo_block[axis=y]', 'e': WHITE}
    n = len(WADER)
    solid = {(i, j) for j, row in enumerate(WADER) for i, letter in enumerate(row) if letter in 'wgde'}
    for j, row in enumerate(WADER):
        for i, letter in enumerate(row):
            if letter not in ink:
                continue
            deep = 0
            while letter in 'wgde' and deep < 3 and all((i + a * (deep + 1), j + b * (deep + 1)) in solid for a, b in N4):
                deep += 1
            for t in range(-deep, deep + 1):
                k.set(X0 + i, 3 + n - j, HZ + t, ink[letter] if letter != 'g' or abs(t) >= max(1, deep) else WHITE)
            if letter == 'e':
                for t in (-1, 1):
                    k.set(X0 + i, 3 + n - j, HZ + t, 'black_concrete')
    # lilies and papyrus
    for x in range(HX - R, HX + R + 1):
        for z in range(HZ - R, HZ + R + 1):
            r = math.hypot(x - HX, z - HZ)
            if not wet(x, z) or not (k.get(x, 2, z) or '').endswith('water') or math.hypot(x - 33, z - 28) < 2.5:
                continue
            clump = math.sin(x * 0.9 + 1) + math.sin(z * 0.8 + x * 0.3)
            if r > R - 1.7 and clump > 0.6 and z > 13:
                k.set(x, 1, z, 'mud').set(x, 2, z, 'sand')
                for y in range(3, 4 + k.rng.randint(2, 4)):
                    k.set(x, y, z, 'sugar_cane')
            elif r < R - 1 and k.rng.random() < 0.2:
                k.set(x, 3, z, 'lily_pad')
            elif k.rng.random() < 0.15:
                k.set(x, 1, z, 'seagrass')

    # the stair on its arches along the wall of the hall
    START, TOP = 7, 22
    rise = lambda x: min(TOP + 1, 1 + (x - START + 1) * 0.5)  # noqa: E731
    for x in range(START, 60):
        h = rise(x)
        y = math.ceil(h) - 1
        for z in range(35, 40):
            if y >= 1:
                k.set(x, y, z, CUT if h == y + 1 else 'cut_sandstone_slab[type=bottom]')
            pier, bay = (x - START) % 7 in (0, 1), abs((x - START) % 7 - 4)
            for j in range(1, y):
                arch = y - (3 if bay < 1.5 else 4 if bay < 2.5 else 5)
                k.set(x, j, z, 'air' if not pier and j <= arch and z < 39 else PIER if pier and z == 35 and j < y - 1 else ASH)
        if h > 2.5:
            k.set(x, y, 35, WHITE).set(x, y + 1, 35, 'birch_fence')
        # under the arches it is cool and damp
        if (x - START) % 7 in (3, 4, 5) and y > 8:
            k.set(x, 1, 38, HOLE).set(x, 2, 38, k.rng.choice(('potted_fern', 'fern', 'potted_fern')) if (x - START) % 7 != 4 else HOLE).set(x, 1, 37, 'birch_stairs[facing=south,half=bottom]')
            if k.get(x, 2, 38) == 'fern':
                k.set(x, 1, 38, 'moss_block')
    for x in range(START + 4, 60, 7):
        y = math.ceil(rise(x)) - 1
        if y > 8:
            k.set(x, y - 3, 37, 'lantern[hanging=true]').set(x, y - 2, 37, 'iron_chain[axis=y]') if k.empty(x, y - 3, 37) else None

    # the jar and the bowls
    for bx, bz, top in ((54, 28, 23), (46, 28, 17), (38, 28, 11)):
        for x in range(bx - 5, bx + 6):
            for z in range(bz - 5, bz + 6):
                for y in range(top - 5, top + 1):
                    r = math.sqrt((x - bx) ** 2 + (z - bz) ** 2 + ((y - top) * 1.05) ** 2)
                    if r <= 3.35 and x < 60:
                        k.set(x, y, z, 'water')
                    elif r <= 4.45 and x < 60:
                        k.set(x, y, z, TILE if y == top else WHITE)
        k.drum(bx, 1, top - 4, bz, 1.2, PIER, inside=PIER).drum(bx, 1, 1, bz, 2.3, CARVED, inside=CARVED).drum(bx, top - 5, top - 5, bz, 2.3, CARVED, inside=CARVED)
        k.set(bx - 4, top, bz, 'water').set(bx - 5, top, bz, 'water[level=1]')
        for y in range(top - 1, 0, -1):
            if (k.get(bx - 5, y, bz) or '') in ('water', 'minecraft:water'):
                break
            k.set(bx - 5, y, bz, 'water[level=8]')
        for a, b in ((2, 2), (-1, 3), (1, -3)):
            k.set(bx + a, top + 1, bz + b, 'lily_pad') if (k.get(bx + a, top, bz + b) or '').endswith('water') else None
    JX, JY = 54, 26
    for t, r in enumerate((1.9, 1.5, 2.0, 2.7, 3.0, 3.0, 2.5, 1.6)):
        z = 32 + t
        for x in range(JX - 4, JX + 5):
            for y in range(JY - 3, JY + 4):
                d = math.hypot(x - JX, y - JY)
                if d <= r + 0.3:
                    inner = d <= r - 0.7 and t < 6
                    k.set(x, y, z, ('water' if y < JY else 'air') if inner else 'black_terracotta' if t in (3, 5) else 'white_terracotta' if t == 4 and (x + y) % 2 else 'terracotta')
    k.set(JX, JY - 1, 32, 'water').set(JX, JY - 1, 31, 'water[level=1]').set(JX, JY - 2, 31, 'water[level=8]')

    # what likes wet feet, in beds round the tank, and two willows
    def bed(inside, plants, plates):
        cells = [(x, z) for x in range(1, 59) for z in range(9, 34) if inside(x, z) and math.hypot(x - HX, z - HZ) > R + 4.6 and math.hypot(x - CX, z - HZ) > 4]
        cells = [p for p in cells if sum((p[0] + a, p[1] + b) in cells for a, b in N4) > 1]
        k.bed_of(cells, plants, share=0.75)
        for x, z, way in plates:
            k.plate(x, 1, z, way)
    bed(lambda x, z: x <= 11 and z <= 32 and (x - 1) + (z - 9) > 3, ('blue_orchid', 'blue_orchid', 'fern', 'large_fern', 'white_tulip', 'lily_of_the_valley'), ((12, 11, 'east'), (12, 28, 'east')))
    bed(lambda x, z: x >= 42 and z <= 21 and (58 - x) + (z - 9) > 3, ('large_fern', 'fern', 'allium', 'pink_tulip', 'lily_of_the_valley'), ((44, 23, 'south'), (55, 23, 'south')))
    for x, z, r in ((6, 22, 3.4), (51, 14, 3.8)):
        for y in (2, 3):
            k.air(x, y, z, x, y, z)
        k.tree(x, 2, z, h=9, log='birch_log', leaves='azalea_leaves', r=r, kind='willow')
    for bx in (54, 46, 38):
        for a, b, what in ((3, 0, 'fern'), (0, 3, 'azalea'), (-3, 2, 'fern'), (2, -3, 'azalea'), (3, 2, 'fern')):
            if k.empty(bx + a, 1, 28 + b) and not wet(bx + a, 28 + b) and math.hypot(bx + a - HX, 28 + b - HZ) > R + 3.6:
                k.set(bx + a, 0, 28 + b, 'moss_block').set(bx + a, 1, 28 + b, what)
    for x in range(2, 58, 9):
        k.fill(x, 1, 0, x + 4, 1, 0, 'azalea_leaves[persistent=true]').set(x - 1, 1, 0, CARVED).set(x + 5, 1, 0, CARVED)
    k.note(39, 1, 9, 'Water clock', 'It starts when a scroll is lent, and the heron rises with the water. Green is on time. Yellow is late. Red is very late.',
           'The column ends soon after red. The heron went past red some years ago and nobody has asked for the scroll.', facing='north')
    k.note(49, 23, 38, 'The jar', 'The jar is filled every morning by the person whose turn it is.', 'It is your turn.', facing='west')
    k.loot(58, 23, 38, 'west')
    return k.settle()


def fern_court(c):
    """The court of the ferns. They are all shelved under F, in a cave: pigeonholes in the rock, a fern in every one and a plate on every fern. The sun comes in through a hole over a pond, and
    on the island in it stands the desk of whoever wrote the plates. A path climbs over the rock to the hole."""
    CX, CZ, HOLEZ = 30, 25, 21
    k = yard(c, 'library_court_3', 38, 'all the ferns are shelved under F, in a cave with a pigeonhole for every one of them. Every fern has a plate and every plate says fern',
             lambda x, z: 'moss_block' if math.sin(x * 0.7) + math.sin(z * 0.9 + x * 0.3) > 1.1 else SAND if (x // 2 + z // 2) % 2 else CUT)
    ROCK = ('stone', 'andesite', 'tuff', 'stone', 'mossy_cobblestone', 'andesite')
    inside = lambda x, z, g=0.0: ((x - CX) / (18.0 + g)) ** 2 + ((z - CZ) / (11.0 + g)) ** 2 < 1  # noqa: E731
    wave = lambda x, z: 1.1 * math.sin(x * 0.55 + z * 0.3) + 0.9 * math.sin(z * 0.8 - x * 0.25) + 0.6 * math.sin(x * 1.3 + z * 1.1)  # noqa: E731

    # the rock and the path over it
    high = {}
    for x in range(60):
        for z in range(9, 40):
            u, v = (x - 29.5) / 29.0, max(0.0, 31 - z) / 21.5
            d = (abs(u) ** 2.4 + v ** 2.4)
            if d < 1:
                high[(x, z)] = max(0.0, 23.5 * (1 - d) ** 0.5 + wave(x, z) * min(1, (1 - d) * 3))
    steps = {}
    way = [(50.5, 8.0, 1.0), (55, 14, 4.0), (56.2, 21, 7.5), (55, 28, 11.0), (50, 33.5, 15.0), (43, 35, 18.5), (37, 33, 21.0), (33, 30, 22.5), (27, 30, 22.5), (23, 27, 22.5)]
    for (x0, z0, y0), (x1, z1, y1) in zip(way, way[1:]):
        n = int(math.hypot(x1 - x0, z1 - z0) * 4)
        for i in range(n + 1):
            t = i / n
            px, pz, py = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, y0 + (y1 - y0) * t
            for x in range(int(px) - 2, int(px) + 4):
                for z in range(int(pz) - 2, int(pz) + 4):
                    d = math.hypot(x - px, z - pz)
                    if d <= 1.5 and 0 <= x < 60 and 8 <= z < 39 and (p := steps.get((x, z), (9, 0)))[0] > d:
                        steps[(x, z)] = (d, half(py))
    for (x, z), h in high.items():
        near = [steps[(x + a, z + b)][1] for a in (-1, 0, 1) for b in (-1, 0, 1) if (x + a, z + b) in steps]
        if near and (x, z) not in steps:
            high[(x, z)] = max(h, min(near)) if h < min(near) else min(h, max(near) + 2 + k.rng.random())
    for x, z in list(high) + [p for p in steps if p not in high]:
        h = high.get((x, z), 0)
        top = steps[(x, z)][1] if (x, z) in steps else h + 1
        y1 = math.ceil(top) - 1
        for y in range(1, y1 + 1):
            vein = math.sin(x * 0.4 + y * 0.8) + math.sin(z * 0.45 - y * 0.6 + x * 0.2) + k.rng.random() * 0.6
            k.set(x, y, z, ROCK[int((vein + 2) / 4.61 * 5.99)])
        if (x, z) in steps:
            k.set(x, y1, z, 'cut_sandstone_slab[type=bottom]' if top != y1 + 1 and y1 > 0 else CUT)
        elif y1 >= 1:
            slope = max(abs(high.get((x + a, z + b), 0) - h) for a, b in N4)
            k.set(x, y1, z, 'grass_block' if slope < 1.3 and y1 > 3 else 'moss_block' if slope < 2.4 or k.rng.random() < 0.3 else ROCK[k.rng.randint(0, 5)])

    # the cave: straight walls, a vault and a mouth to the north
    def hollow(x, y, z):
        if inside(x, z) and y <= 11 + 5.2 * math.sqrt(max(0.0, 1 - ((x - CX) / 18) ** 2 - ((z - CZ) / 11) ** 2)):
            return True
        return z <= CZ and ((x - CX) / 11.5) ** 2 + ((y - 1) / 11.5) ** 2 < 1 + 0.16 * math.sin(z * 1.4 + y)
    for x in range(60):
        for z in range(8, 40):
            for y in range(1, 19):
                if hollow(x, y, z) and not k.empty(x, y, z):
                    k.set(x, y, z, 'air')
    for x in range(CX - 6, CX + 7):
        for z in range(HOLEZ - 6, HOLEZ + 7):
            if math.hypot(x - CX, z - HOLEZ) < 5 + 0.5 * math.sin(x + z * 2):
                k.air(x, 12, z, x, 30, z)

    # the shelves for the ferns, all along the back
    turn = {(x, z): math.atan2((z - CZ) / 11.0, (x - CX) / 18.0) for x in range(60) for z in range(40)}
    front = [p for p in turn if inside(*p, -0.2) and not inside(*p, -1.3) and p[1] >= CZ - 3]
    order = sorted(front, key=lambda p: turn[p])
    pots = ('potted_fern', 'potted_fern', 'potted_fern', 'potted_azalea_bush')
    for i, (x, z) in enumerate(order):
        back = [(x + a, z + b) for a, b in N8 if (x + a, z + b) not in order and not inside(x + a, z + b, -1.3)]
        for y in range(1, 13):
            row = (y - 1) % 3
            for bx, bz in back:
                if z < 39 and bz < 40 and y < 13:
                    lamp = row == 2 and i % 3 == 1 and (i // 3 * 2 + y // 3) % 5 == 1
                    k.set(bx, y, bz, 'verdant_froglight' if lamp else 'moss_block' if (i // 3 + y // 3) % 4 == 0 else BALE if (i // 3 + y // 3) % 7 == 3 else HOLE)
            if i % 3 == 0 or row == 0 or y == 12:
                k.set(x, y, z, 'moss_block' if row == 0 and i % 3 and y < 12 and (i // 3 * 5 + y) % 3 else HOLE)
            else:
                k.set(x, y, z, 'air')
    for i, (x, z) in enumerate(order):
        for y in (2, 5, 8, 11):
            if not k.empty(x, y, z) or y == 11:
                continue
            under = k.get(x, y - 1, z)
            t = k.rng.random()
            if under == 'moss_block':
                k.grow(x, y, z, 'large_fern' if t < 0.45 else 'fern' if t < 0.9 else 'azalea')
            elif t < 0.75:
                k.set(x, y, z, k.rng.choice(pots))
            elif t < 0.85:
                k.set(x, y + 1, z, 'hanging_roots')
    steps_in = [order[i] for i in range(0, len(order), 3)]
    for n, (x, z) in enumerate(steps_in):
        dx, dz = (CX - x) / 18, (CZ - z) / 11
        out = ('east' if dx > 0 else 'west') if abs(dx) > abs(dz) else 'north'
        a, b = DIRS[out]
        if n % 5 == 2:
            for y in range(1, 12):
                if k.empty(x + a, y, z + b):
                    k.set(x + a, y, z + b, 'ladder[facing=%s]' % out)
        elif n % 5 in (0, 4):
            for y in (4, 7):
                if k.empty(x + a, y, z + b):
                    k.plate(x + a, y, z + b, out, on='wall')

    # the pond under the hole, stones to step on and a desk on the island
    pond = lambda x, z, g=0.0: ((x - CX) / (11.5 + g)) ** 2 + ((z - HOLEZ + 1) / (6.5 + g)) ** 2 < 1 + 0.12 * math.sin(math.atan2(z - HOLEZ, x - CX) * 5)  # noqa: E731
    isle = lambda x, z: math.hypot(x - CX, z - HOLEZ) < 2.9  # noqa: E731
    for x in range(60):
        for z in range(8, 40):
            if inside(x, z, -1.3) or z < CZ and hollow(x, 2, z) and k.empty(x, 1, z):
                if isle(x, z):
                    k.set(x, 0, z, 'stone').set(x, 1, z, 'moss_block')
                elif pond(x, z):
                    k.set(x, 0, z, 'sea_lantern' if (x % 6, z % 5) == (2, 1) else ('gravel', 'clay', 'gravel')[(x * 7 + z * 3) % 3]).set(x, 1, z, 'water')
                    t = k.rng.random()
                    if t < 0.13:
                        k.set(x, 2, z, 'lily_pad')
                elif inside(x, z, -1.3) or pond(x, z, 1.6):
                    k.set(x, 1, z, ['moss_block', 'mossy_cobblestone', 'andesite', 'stone', 'moss_block'])
    for x, z in ((26, 21), (24, 21), (24, 22), (22, 22), (20, 23), (18, 23), (34, 20), (36, 20), (36, 19), (38, 19), (40, 20), (42, 21), (30, 17), (30, 15), (31, 14), (30, 13)):
        if (k.get(x, 1, z) or '') == 'water':
            k.set(x, 1, z, 'andesite' if (x + z) % 2 else 'stone').air(x, 2, z, x, 2, z)
    for i in range(4, len(order) - 3, 7):
        x, z = order[i]
        x, z = round(x + (CX - x) * 0.17), round(z + (CZ - z) * 0.24)
        if k.empty(x, 2, z) and not k.empty(x, 1, z):
            k.set(x, 2, z, 'lantern[hanging=false]')
    for x in range(28, 33):
        z = next(z for z in range(8, 20) if not k.empty(x, 1, z))
        k.set(x, 1, z - 1, 'andesite_stairs[facing=south,half=bottom]')
    k.set(29, 2, 21, 'birch_stairs[facing=west,half=top]').set(30, 2, 21, 'birch_slab[type=top]').set(31, 2, 21, 'birch_stairs[facing=east,half=top]').set(30, 2, 22, 'birch_stairs[facing=south,half=bottom]')
    k.light(31, 3, 21).set(30, 3, 21, OPEN).set(29, 3, 21, 'potted_fern').set(28, 2, 22, 'large_fern[half=lower]').set(28, 3, 22, 'large_fern[half=upper]')
    k.note(31, 2, 19, 'Ferns', 'All ferns are shelved under F. Every fern has a plate.', 'The plates were checked last week. They all say fern and none of them is wrong.', facing='north')

    # what hangs from the vault and gives light, and a thread of water from the edge of the hole
    for x in range(10, 51):
        for z in range(12, 37):
            top = next((y for y in range(3, 20) if not k.empty(x, y, z)), 0)
            if top < 9 or not hollow(x, top - 1, z) or (x, z) in order:
                continue
            t = k.rng.random()
            if t < 0.085:
                n = k.rng.randint(1, min(5, top - 7))
                for j in range(n):
                    k.set(x, top - 1 - j, z, 'cave_vines[berries=true]' if j == n - 1 else 'cave_vines_plant[berries=%s]' % ('true' if j % 2 else 'false'))
            elif t < 0.11 and k.get(x, top, z) in ('moss_block', 'stone', 'tuff', 'andesite'):
                k.set(x, top, z, 'moss_block').set(x, top - 1, z, 'spore_blossom')
            elif t < 0.16:
                k.set(x, top - 1, z, 'hanging_roots')
    for x in range(28, 33):
        for z in (26, 27, 28):
            k.set(x, 0, z, 'gravel').set(x, 1, z, 'water' if x in (29, 30, 31) and z < 28 else 'mossy_cobblestone')
    k.set(30, 20, 28, 'water').set(30, 20, 27, 'water[level=1]').set(30, 19, 28, 'stone')
    for x, y, z in ((29, 20, 28), (31, 20, 28), (30, 20, 29)):
        k.set(x, y, z, 'mossy_cobblestone')
    for y in range(19, 1, -1):
        k.set(30, y, 27, 'water[level=8]')

    # on top: a rail round the hole, a bench, firs and a chest
    ground = lambda x, z: next((y for y in range(30, -1, -1) if not k.empty(x, y, z)), 0)  # noqa: E731
    lip = {(x, z) for x in range(22, 39) for z in range(13, 31) if k.empty(x, 14, z) and k.empty(x, 18, z) and k.empty(x, 22, z) and math.hypot(x - CX, z - HOLEZ) < 7}
    for x in range(22, 39):
        for z in range(26, 32):
            if (x, z) not in lip and (z > 28 or k.empty(x, 23, z) is False):
                k.air(x, 23, z, x, 34, z)
                for y in range(18, 23):
                    k.soft(x, y, z, 'tuff')
                if (x, z) not in steps:
                    k.set(x, 22, z, 'moss_block')
    for x in range(20, 41):
        for z in range(24, 32):
            if (x, z) not in lip and any((x + a, z + b) in lip for a, b in N4) and (x, z) not in steps and ground(x, z) > 18:
                k.set(x, ground(x, z) + 1, z, 'birch_fence')
    for x in (25, 26, 27):
        y = max(ground(x, 32), 22)
        k.set(x, 22, 32, 'stone').air(x, 23, 32, x, 25, 32).set(x, 23, 32, 'birch_stairs[facing=south,half=bottom]')
    for x, z, h in ((13, 27, 9), (46, 27, 8), (18, 34, 7)):
        y = ground(x, z)
        k.set(x, y, z, 'podzol').tree(x, y + 1, z, h=h, log='spruce_log', leaves='spruce_leaves', r=2.8, kind='tall')
    for (x, z), h in high.items():
        y = ground(x, z)
        if (x, z) not in steps and y > 3 and k.get(x, y, z) in ('grass_block', 'moss_block') and k.empty(x, y + 1, z) and k.empty(x, y + 2, z):
            t = k.rng.random()
            if t < 0.2:
                k.grow(x, y + 1, z, 'large_fern' if t < 0.05 else 'fern' if t < 0.14 else 'short_grass' if t < 0.18 else 'flowering_azalea')
    y = ground(22, 28)
    k.set(21, y, 27, 'stone').loot(21, y + 1, 27, 'south', kind='barrel')

    # before the mouth: those that would not fit into a hole
    for cells, plates in (([(x, z) for x in range(1, 14) for z in range(9, 17) if (x - 1) * 0.55 + (z - 9) < 8.5 and k.empty(x, 1, z)], ((14, 10, 'east'), (10, 17, 'south'))),
                          ([(x, z) for x in range(43, 49) for z in range(8, 13) if k.empty(x, 1, z)], ((42, 9, 'west'),))):
        k.bed_of(cells, ('large_fern', 'large_fern', 'fern', 'azalea', 'flowering_azalea'), share=0.7, kerb='mossy_cobblestone', soil='moss_block')
        for x, z, look in plates:
            if k.empty(x, 1, z):
                k.plate(x, 1, z, look)
    for x in range(2, 58, 9):
        k.fill(x, 1, 0, x + 4, 1, 0, 'moss_block').set(x - 1, 1, 0, CARVED).set(x + 5, 1, 0, CARVED)
        for i in range(5):
            k.set(x + i, 2, 0, 'fern')
    k.note(34, 1, 9, 'A late fern', 'One fern was lent in spring and came back in autumn. It had grown. The reader was charged for the part that was late.', facing='north')
    return k.settle()


def shelf_court(c):
    """The court with the garden on a shelf. Somebody has put the whole garden away between the books: a bookcase as high as a house with an orchard, a shade bed, a pond and a meadow in it. The
    tall trees lie where tall things always end up, on top. A rolling ladder leads up and one pot has come down by itself."""
    k = yard(c, 'library_court_4', 40, 'the garden has been shelved. It stands between the books in a bookcase as high as a house and the tall trees are on top. One pot has come down by itself',
             lambda x, z: SAND if (x + z) % 4 else CUT)
    WOOD, EDGE = 'birch_planks', 'stripped_jungle_log[axis=%s]'
    BAYS, ROWS, Z0, Z1 = ((6, 20), (23, 36), (39, 53)), (1, 10, 19, 28), 26, 38

    # the bookcase
    k.fill(3, 0, Z0 - 1, 56, 0, 39, CUT).fill(4, 1, Z0, 55, 1, 39, CUT)
    for y in range(2, 29):
        for z in range(Z0, 40):
            for x in (4, 5, 21, 22, 37, 38, 54, 55):
                k.set(x, y, z, EDGE % 'y' if z in (Z0, 39) else HOLE)
        for x in range(6, 54):
            k.set(x, y, 39, HOLE if y % 3 == 1 else WOOD)
    for y in ROWS:
        for x in range(4, 56):
            for z in range(Z0, 40):
                k.set(x, y, z, (EDGE % 'x' if z == Z0 else WOOD) if y > 1 else CUT)
        for x0, x1 in BAYS:
            k.fill(x0, y + 1, Z0, x1, y + 1, Z0, EDGE % 'x').fill(x0, y + 1, Z0 + 1, x1, y + 1, Z1, 'grass_block')
            if y < 28:
                k.air(x0, y + 2, Z0, x1, y + 8, Z1)
                k.set((x0 + x1) // 2, y, Z0 - 1, 'birch_wall_sign[facing=north]')
    k.fill(3, 28, Z0 - 1, 56, 28, 39, WOOD).fill(4, 29, Z0, 55, 29, Z0, EDGE % 'x').fill(4, 29, Z0 + 1, 55, 29, 39, 'grass_block')
    for x in range(3, 57):
        k.set(x, 27, Z0 - 1, 'jungle_stairs[facing=south,half=top]').set(x, 28, Z0 - 1, 'stripped_jungle_log[axis=x]')
    for y in (1, 10, 19):
        for x in (21, 22, 37, 38):
            k.air(x, y + 2, 28, x, y + 4, 29).fill(x, y + 1, 28, x, y + 1, 29, WOOD)
        for x0, x1 in BAYS:
            for x in (x0 + 3, x1 - 3):
                k.set(x, y + 8, 32, 'lantern[hanging=true]')

    def volume(x, y, z, w, h, d, cover, band='yellow_terracotta'):
        """A book as high as two people with its back to the front."""
        k.fill(x, y, z, x + w - 1, y + h - 1, z + d - 1, cover)
        if w > 2:
            k.fill(x + 1, y + h - 1, z + 1, x + w - 2, y + h - 1, z + d - 1, WHITE).fill(x + 1, y, z + d - 1, x + w - 2, y + h - 1, z + d - 1, WHITE)
        k.fill(x, y + 1, z, x + w - 1, y + 1, z, band).fill(x, y + h - 2, z, x + w - 1, y + h - 2, z, band)
        k.set(x + w // 2, y + h // 2, z - 1, 'birch_wall_sign[facing=north]') if k.empty(x + w // 2, y + h // 2, z - 1) else None

    # the ladder on its wheels
    for i in range(18):
        for x in range(44, 49):
            edge = x in (44, 48)
            k.set(x, 1 + i, 8 + i, 'stripped_birch_log[axis=z]' if edge else 'birch_stairs[facing=south,half=bottom]')
            if edge:
                k.set(x, 2 + i, 8 + i, 'stripped_birch_log[axis=z]')
            elif i % 3 == 1:
                k.set(x, i, 8 + i, 'stripped_birch_log[axis=x]')
    for x in (43, 49):
        for a in range(-2, 3):
            for b in range(-2, 3):
                r = math.hypot(a, b)
                if r <= 2.4:
                    k.set(x, 3 + a, 10 + b, 'waxed_copper_block' if r < 1 or r > 1.9 else 'stripped_jungle_wood')
    k.air(45, 20, Z0, 47, 22, Z0 + 1).fill(45, 19, Z0, 47, 19, Z0, WOOD).fill(45, 20, Z0 + 1, 47, 20, Z0 + 1, WOOD).air(45, 20, Z0, 47, 20, Z0)

    # lamps in the boards, and what grows on every shelf
    for y in ROWS[1:]:
        for x0, x1 in BAYS:
            for x in range(x0 + 1, x1, 4):
                k.set(x, y, 29, 'ochre_froglight').set(x + 2 if x + 2 <= x1 else x, y, 35, 'ochre_froglight')

    def sow(x0, x1, y, what, share, z0=Z0 + 1, z1=Z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if k.empty(x, y, z) and k.empty(x, y + 1, z) and k.get(x, y - 1, z) in ('grass_block', 'moss_block', 'podzol') and k.rng.random() < share:
                    k.grow(x, y, z, k.rng.choice(what))

    def shrub(x, y, z, h, log, leaf, r):
        """A small tree kept short enough for its shelf."""
        k.fill(x, y, z, x, y + h - 1, z, log + '[axis=y]')
        for i in range(int(x - r - 1), int(x + r + 2)):
            for j in range(y + h - 2, y + h + 2):
                for m in range(int(z - r - 1), int(z + r + 2)):
                    if math.hypot(i - x, m - z) + abs(j - y - h) * 0.7 <= r and k.rng.random() < 0.93:
                        k.soft(i, j, m, leaf + '[persistent=true]')

    # the lowest: shade and wet feet
    volume(6, 2, 28, 3, 7, 9, 'blue_terracotta')
    volume(9, 2, 28, 4, 6, 9, 'red_terracotta')
    for x, z, h, cap in ((16, 33, 5, 'red_mushroom_block'), (19, 30, 3, 'brown_mushroom_block'), (14, 36, 4, 'brown_mushroom_block')):
        k.fill(x, 3, z, x, 2 + h, z, 'mushroom_stem')
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                k.set(x + i, 3 + h, z + j, cap)
        for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            if cap.startswith('red') and 6 <= x + i <= 20:
                k.set(x + i, 2 + h, z + j, cap)
    for x in range(13, 21):
        for z in range(27, 39):
            k.set(x, 2, z, 'podzol' if (x * 3 + z) % 5 == 0 else 'moss_block')
    sow(13, 20, 3, ('large_fern', 'fern', 'fern', 'brown_mushroom', 'red_mushroom'), 0.4)
    for x in range(25, 35):
        for z in range(28, 37):
            r = ((x - 29.5) / 5.2) ** 2 + ((z - 32.5) / 4.6) ** 2
            if r < 0.72:
                k.set(x, 2, z, 'water').set(x, 1, z, 'sea_lantern' if (x + z) % 5 == 0 else 'clay')
                if k.rng.random() < 0.3:
                    k.set(x, 3, z, 'lily_pad')
            elif r < 1.15 and k.rng.random() < 0.5 and z > 29:
                k.set(x, 2, z, 'sand')
                for j in range(k.rng.randint(1, 3)):
                    k.set(x, 3 + j, z, 'sugar_cane')
    sow(23, 36, 3, ('blue_orchid', 'fern', 'short_grass', 'lily_of_the_valley'), 0.35)
    k.fill(28, 1, 24, 31, 1, 24, 'smooth_sandstone_stairs[facing=south,half=bottom]').fill(28, 1, 25, 31, 1, 25, CUT).fill(28, 2, 25, 31, 2, 25, 'smooth_sandstone_stairs[facing=south,half=bottom]')
    k.fill(40, 3, 33, 46, 4, 37, 'green_terracotta').fill(41, 3, 34, 46, 4, 37, WHITE).fill(41, 4, 34, 46, 4, 37, 'green_terracotta').set(43, 5, 35, 'lantern').set(42, 5, 36, 'potted_fern')
    for x, z in ((49, 34), (52, 30)):
        shrub(x, 3, z, 3, 'jungle_log', 'flowering_azalea_leaves' if x == 49 else 'jungle_leaves', 2.5)
    sow(39, 53, 3, ('azalea', 'large_fern', 'flowering_azalea', 'fern'), 0.42)

    # the middle: an orchard, a corner to read in and canes
    for x, z, leaf in ((8, 31, 'cherry_leaves'), (13, 35, 'azalea_leaves'), (17, 30, 'cherry_leaves')):
        shrub(x, 12, z, 4, 'birch_log', leaf, 2.7)
    sow(6, 20, 12, ('short_grass', 'white_tulip', 'pink_tulip', 'dandelion', 'short_grass'), 0.4)
    k.set(11, 12, 29, 'birch_stairs[facing=south,half=bottom]').set(10, 12, 29, 'birch_stairs[facing=south,half=bottom]')
    volume(23, 11, 30, 3, 8, 8, 'cyan_terracotta')
    volume(33, 11, 30, 4, 7, 8, 'red_terracotta')
    for i in range(7):
        k.fill(27 + i // 2, 11 + i, 31, 28 + i // 2, 11 + i, 37, 'blue_terracotta').fill(28 + i // 2, 11 + i, 32, 28 + i // 2, 11 + i, 37, WHITE)
    k.fill(29, 11, 28, 32, 11, 37, WOOD).fill(30, 12, 33, 32, 12, 36, 'light_blue_carpet').air(31, 12, 28, 32, 15, 37).fill(31, 12, 34, 32, 12, 36, 'light_blue_carpet')
    k.set(32, 12, 37, 'birch_stairs[facing=south,half=bottom]').set(31, 12, 37, HOLE).set(31, 13, 37, 'lantern').set(32, 12, 32, 'potted_azalea_bush')
    sow(23, 36, 12, ('fern', 'azure_bluet', 'short_grass'), 0.4)
    for x in range(39, 54):
        for z in range(28, 39):
            t = math.sin(x * 0.8) + math.sin(z * 0.9 + x * 0.4)
            if t > 0.35 and not (x < 42 and z > 33) and z > 29:
                for j in range(k.rng.randint(3, 6)):
                    k.set(x, 12 + j, z, 'bamboo[age=1]' if j < 2 else 'bamboo[age=1,leaves=small]')
    sow(39, 53, 12, ('fern', 'short_grass'), 0.4)

    # the upper one: a creeper that has grown down over the edge, a meadow with bees, and the bench of the gardener where the ladder arrives
    for x in range(6, 21):
        n = round(3.5 + 3 * math.sin(x * 0.9) + 2.2 * math.sin(x * 0.37 + 2))
        for j in range(max(1, n)):
            k.set(x, 20 - j, Z0 - 1, ['flowering_azalea_leaves[persistent=true]', 'azalea_leaves[persistent=true]', 'azalea_leaves[persistent=true]'])
        for z in (27, 28):
            if k.rng.random() < 0.75:
                k.set(x, 21, z, 'azalea_leaves[persistent=true]')
    for x, z in ((9, 33), (15, 35)):
        shrub(x, 21, z, 4, 'jungle_log', 'flowering_azalea_leaves', 2.9)
    sow(6, 20, 21, ('large_fern', 'allium', 'fern'), 0.4)
    sow(23, 36, 21, ('sunflower', 'tall_grass', 'oxeye_daisy', 'poppy', 'cornflower', 'tall_grass'), 0.66, z0=28)
    k.fill(35, 21, 36, 35, 23, 36, 'birch_fence').set(35, 24, 36, 'bee_nest[facing=north,honey_level=5]')
    for x in range(41, 54):
        for z in range(27, 39):
            k.set(x, 20, z, WOOD if (x + z) % 3 else 'birch_planks')
    for x, what in ((49, 'composter'), (50, 'barrel[facing=up]'), (51, 'birch_slab[type=top]'), (52, 'birch_slab[type=top]'), (53, 'birch_slab[type=top]')):
        k.set(x, 21, 37, what)
    k.set(51, 22, 37, 'potted_azalea_bush').set(52, 22, 37, 'flower_pot').set(53, 22, 37, 'decorated_pot').set(50, 22, 37, 'potted_fern').set(52, 21, 36, 'birch_stairs[facing=north,half=bottom]')
    volume(51, 20, 27, 3, 7, 7, 'green_terracotta')
    volume(48, 20, 27, 3, 6, 7, 'cyan_terracotta')
    k.fill(43, 21, 38, 47, 22, 38, HOLE).fill(43, 23, 38, 47, 23, 38, 'birch_slab[type=bottom]').light(47, 21, 28)

    # on top, where tall things end up
    for x, z, h in ((8, 35, 7), (15, 32, 6), (20, 36, 7), (52, 33, 7)):
        k.tree(x, 30, z, h=h, log='spruce_log', leaves='spruce_leaves', r=2.7, kind='tall')
    for x in (27, 31, 35):
        for j in range(8):
            k.disc(x, 31 + j, 34, 1.3 if j < 5 else 0.6, 'mangrove_leaves[persistent=true]')
        k.fill(x, 30, 34, x, 34, 34, 'birch_log[axis=y]')
    shrub(43, 30, 34, 5, 'acacia_log', 'azalea_leaves', 3.4)
    sow(5, 54, 30, ('short_grass', 'fern', 'short_grass', 'oxeye_daisy'), 0.25)
    for x in range(24, 44):
        k.set(x, 29, 28, CUT if x % 5 else FIGURED)
    k.bench(36, 30, 30, 'south', 3, 'birch_stairs')

    # ladders from shelf to shelf, at the back
    for x, y in ((20, 1), (39, 10), (23, 19)):
        side = -1 if x == 20 else 1
        k.air(x, y + 9, 36, x, y + 10, 36).air(x, y + 2, 35, x, y + 5, 37).air(x + side, y + 2, 35, x + side, y + 5, 37).air(x, y + 11, 35, x, y + 13, 37).air(x + side, y + 11, 35, x + side, y + 13, 37)
        k.fill(x, y + 1, 36, x + side, y + 1, 36, WOOD).set(x + side, y + 10, 36, WOOD).set(x, y + 10, 35, WOOD)
        k.ladder(x, 36, y + 2, y + 10, 'west' if side < 0 else 'east')

    # the pot that came down, and beds along the foot of the case
    for x in range(8, 17):
        r0 = 2.3 + (x - 8) * 0.17 + (0.9 if x > 14 else 0)
        for y in range(1, 9):
            for z in range(9, 21):
                r = math.hypot(y - 4, z - 14)
                if r <= r0 + 0.3 and not (y > 5 and 10 < x < 14 and abs(z - 14 + (x - 12)) < 2):
                    k.set(x, y, z, 'terracotta' if r > r0 - 0.8 or x == 8 else 'rooted_dirt' if y < 4 + (x % 3) * 0.5 else 'air')
    for x in range(15, 25):
        for z in range(9, 20):
            h = 3.4 * (1 - (math.hypot((x - 16.5) * 0.62, z - 14) / 5.2) ** 1.4) + 0.5 * math.sin(x * 1.7 + z)
            for y in range(1, 1 + max(0, round(h))):
                if k.empty(x, y, z):
                    k.set(x, y, z, ['coarse_dirt', 'rooted_dirt', 'grass_block'] if y < round(h) else 'grass_block')
            y = 1 + max(0, round(h))
            if k.get(x, y - 1, z) == 'grass_block' and k.empty(x, y, z):
                t = k.rng.random()
                if t < 0.55:
                    k.grow(x, y, z, 'poppy' if t < 0.25 else 'rose_bush' if t < 0.37 else 'flowering_azalea' if t < 0.45 else 'oxeye_daisy')
    for x, z in ((12, 9), (18, 20), (6, 17), (24, 11)):
        k.set(x, 1, z, 'terracotta')
    for x0, x1, what in ((3, 13, ('lilac', 'peony', 'allium', 'pink_tulip')), (15, 26, ('cornflower', 'blue_orchid', 'azure_bluet')), (33, 42, ('sunflower', 'dandelion', 'orange_tulip'))):
        k.bed_of([(x, z) for x in range(x0, x1 + 1) for z in range(21, 25)], what, share=0.8)
        k.plate((x0 + x1) // 2, 1, 20, 'north')
    for x0 in (0, 58):
        k.fill(x0, 1, 9, x0 + 1, 2, 24, 'azalea_leaves[persistent=true]')
        for z in (9, 24):
            k.fill(x0, 1, z, x0 + 1, 3, z, WHITE)
    for x in range(4, 56, 8):
        k.fill(x, 1, 0, x + 4, 1, 0, 'flowering_azalea_leaves[persistent=true]').set(x - 1, 1, 0, CARVED).set(x + 5, 1, 0, CARVED)
    k.bench(28, 1, 14, 'south', 5, 'birch_stairs').bench(35, 1, 14, 'south', 4, 'birch_stairs')
    k.note(25, 1, 9, 'Returned', 'This pot came down by itself on a windy night. It was not due until spring.', facing='north')
    k.note(48, 21, 36, 'Where to put a garden', 'Shade goes on the lowest shelf, fruit in the middle and flowers above. Tall things are on top, as in every house.',
           'Please put the garden back where you found it.', facing='north')
    k.loot(53, 21, 35, 'west')
    return k.settle()


def bell_court(c):
    """The court of the glass bells. What does not agree with the weather here stands under glass as gardeners do it, only the bells are as big as houses: a desert, a winter and a jungle, a
    small dark one where it is always night and one that is kept free for the plant nobody has found. Each has its label on a cord round the knob."""
    BELLS = {'jungle': (30, 26, 10, 13), 'heat': (10, 24, 7.6, 7), 'snow': (50, 24, 7.6, 7), 'night': (19.0, 13, 3.6, 3), 'none': (41.0, 13, 3.6, 3)}
    near = lambda x, z: min(math.hypot(x - a, z - b) - r for a, b, r, _ in BELLS.values())  # noqa: E731
    k = yard(c, 'library_court_5', 37, 'plants that do not agree with the weather stand under glass bells as big as houses. One bell is empty and is watered every day for the plant nobody has found',
             lambda x, z: CUT if 1.5 < near(x, z) <= 2.6 else SAND if (x // 2 + z // 2) % 2 else 'smooth_sandstone' if (x + z) % 5 else FIGURED)

    def bell(cx, cz, r, h, glass, knob=TILE):
        """A bell of glass on a stone ring, its ground a step up. h is where the dome begins. Leaves the inside empty and returns its cells."""
        room = set()
        for x in range(int(cx - r - 3), int(cx + r + 4)):
            for z in range(int(cz - r - 3), int(cz + r + 4)):
                d = math.hypot(x - cx, z - cz)
                if d <= r + 1.4:
                    k.set(x, 1, z, CUT if d > r - 0.5 else 'coarse_dirt')
                if d <= r - 0.5:
                    room.add((x, z))
                for y in range(2, int(h + r + 3)):
                    s = d if y <= h else math.sqrt(d * d + (y - h) ** 2)
                    if r - 0.5 < s <= r + 0.5:
                        k.set(x, y, z, WHITE if y == 2 else glass(x, y, z) if callable(glass) else glass)
        top = int(h + r + 0.5)
        k.disc(cx, top + 1, cz, 1.5 if r > 5 else 1.0, WHITE).set(cx, top + 2, cz, WHITE).ball(cx, top + 3 + (r > 5), cz, 1.8 if r > 5 else 1.0, knob)
        return room

    def way_in(cx, cz, r, w=2):
        """A door in the north side with a white frame and a step."""
        z = round(cz - r)
        x0 = round(cx) - 1
        k.fill(x0 - 1, 2, z - 1, x0 + 2, 5, z + 1, WHITE).air(x0, 2, z - 1, x0 + 1, 4, z + 1).fill(x0, 1, z - 1, x0 + 1, 1, z + 1, CUT)
        k.fill(x0, 1, z - 2, x0 + 1, 1, z - 2, 'smooth_sandstone_stairs[facing=south,half=bottom]')
        k.door(x0, 2, z, 'south', 'birch_door', double=True)
        k.plate(x0 + 3, 1 if k.empty(x0 + 3, 1, z - 2) else 2, z - 2, 'north')

    def card(x, y, z, rows, paper='white_wool'):
        """The label of a bell: three by three on a card, hanging from the cord."""
        paint = {'w': paper, 'n': 'brown_wool', 'y': 'yellow_wool', 'o': 'orange_wool', 'l': 'light_blue_wool', 'b': 'blue_wool', 'g': 'green_wool', 'i': 'lime_wool'}
        return k.picture(x + 2, y, z, 'north', ['..n..', '.wnw.'] + ['w%sw' % r.replace('.', 'w') for r in rows] + ['wwwww'], paint)

    rooms = {}
    for name, (cx, cz, r, h) in BELLS.items():
        rooms[name] = bell(cx, cz, r, h, {'night': 'tinted_glass'}.get(name, 'glass'), WHITE if name == 'none' else TILE)
        way_in(cx, cz, r)
    for name, rows, paper in (('jungle', ('.gi', 'gig', 'ig.'), 'white_wool'), ('heat', ('yoy', 'ooo', 'yoy'), 'white_wool'), ('snow', ('lbl', 'bbb', 'lbl'), 'white_wool')):
        cx, cz, r, h = BELLS[name]
        x, z1, y0 = cx + 4, round(cz - r) - 1, h - 1
        card(x, y0, z1, rows, paper)
        # the cord runs from the card up over the glass to the knob
        px, py, pz = x, y0 + 5, z1
        while py < h + r + 2:
            py += 1
            while pz < cz and math.sqrt((px - cx) ** 2 + (pz + 1 - cz) ** 2 + max(0, py - h) ** 2) > r + 0.6:
                pz += 1
                k.set(px, py, pz, 'brown_wool')
            if px > cx and (py - h) > r * 0.55:
                px -= 1
            if k.empty(px, py, pz):
                k.set(px, py, pz, 'brown_wool')

    def ground(cells, height, block, y=1):
        """Uneven ground in a bell. height(x, z) is how many blocks lie on the floor."""
        out = {}
        for x, z in cells:
            n = max(0, round(height(x, z)))
            for j in range(n + 1):
                k.set(x, y + j, z, block)
            out[(x, z)] = y + n
        return out

    def leafy(x, y, z, r, leaf, flat=0.7):
        for i in range(int(x - r - 1), int(x + r + 2)):
            for j in range(int(y - r), int(y + r + 1)):
                for m in range(int(z - r - 1), int(z + r + 2)):
                    if math.sqrt((i - x) ** 2 + ((j - y) / flat) ** 2 + (m - z) ** 2) < r - k.rng.random() * 0.7:
                        k.soft(i, j, m, leaf + '[persistent=true]')

    # the jungle, with a stair round the tall tree and a deck in its crown
    cx, cz, r, h = BELLS['jungle']
    tx, tz = 31, 27
    pool = lambda x, z: math.hypot(x - 36, z - 22) < 2.5  # noqa: E731
    at = ground(rooms['jungle'], lambda x, z: 0 if abs(x - 29.5) < 2 and z < 24 or math.hypot(x - tx, z - tz) < 4 or math.hypot(x - 36, z - 22) < 3.7 else (z - 17) * 0.13 + 0.8 * math.sin(x * 0.6) * math.sin(z * 0.5 + 1),
                ['grass_block', 'moss_block', 'podzol', 'grass_block'])
    for x, z in rooms['jungle']:
        d, t = math.hypot(x - tx, z - tz), (spin(x, z, tx, tz) - 0.3) % 1.0
        if pool(x, z):
            k.set(x, 1, z, 'water')
            if k.rng.random() < 0.3:
                k.set(x, 2, z, 'lily_pad')
        if d <= 1.45:
            k.fill(x, 1, z, x, 17, z, 'jungle_wood')
        elif d <= 3.4:
            for n in (0, 1):
                h = half(2 + (t + n) * 6)
                if h <= 12:
                    k.set(x, math.ceil(h) - 1, z, 'jungle_planks' if h == math.ceil(h) else 'jungle_slab[type=bottom]')
        if 1.45 < d <= 6.6 and (0.66 < t or t < 0.2):
            k.set(x, 11, z, 'jungle_planks')
            if d > 5.7:
                k.set(x, 12, z, 'jungle_fence')
    leafy(tx, 18, tz, 6.6, 'jungle_leaves', 0.5)
    leafy(tx - 5, 15.6, tz + 2, 3.2, 'jungle_leaves')
    leafy(tx + 5, 15.2, tz + 1, 3.0, 'jungle_leaves')
    leafy(tx, 16, tz + 6, 3.0, 'jungle_leaves')
    k.line((tx, 13, tz), (tx - 5, 15, tz + 2), 'jungle_log[axis=x]').line((tx, 13, tz), (tx + 5, 15, tz + 1), 'jungle_log[axis=x]')
    for x, z in rooms['jungle']:
        low = next((y for y in range(9, 21) if 'leaves' in (k.get(x, y, z) or '')), 0)
        if low and k.rng.random() < 0.22 and math.hypot(x - tx, z - tz) > 3.5:
            for j in range(1, k.rng.randint(2, 6)):
                if k.empty(x, low - j, z):
                    k.set(x, low - j, z, 'cave_vines_plant[berries=%s]' % ('true' if j % 3 == 2 else 'false'))
    for x, z, n in ((22, 25, 7), (23, 23, 8), (24, 22, 6), (38, 26, 7), (38, 28, 8), (24, 31, 9), (23, 30, 7), (37, 30, 8)):
        y = at.get((x, z))
        if y:
            k.set(x, y, z, 'grass_block')
            for j in range(n):
                k.set(x, y + 1 + j, z, 'bamboo[age=1]' if j < 2 else 'bamboo[age=1,leaves=%s]' % ('small' if j < n - 2 else 'large'))
    for (x, z), y in at.items():
        if k.empty(x, y + 1, z) and k.empty(x, y + 2, z) and not (abs(x - 29.5) < 2 and z < 25) and k.get(x, y, z) in ('grass_block', 'moss_block', 'podzol') and math.hypot(x - tx, z - tz) > 3.6:
            t = k.rng.random()
            if t < 0.6:
                k.grow(x, y + 1, z, 'large_fern' if t < 0.2 else 'fern' if t < 0.33 else 'tall_grass' if t < 0.4 else 'azalea' if t < 0.48 else 'blue_orchid' if t < 0.54 else 'pink_tulip')

    # the desert, with a parasol
    cx, cz, r, h = BELLS['heat']
    at = ground(rooms['heat'], lambda x, z: 0 if abs(x - 9.5) < 1.5 and z < 20 else max(0, (z - 18.5) * 0.3 + 0.8 * math.sin(x * 0.7 + z * 0.35)), ['sand', 'sand', 'red_sand'])
    for x, z, n in ((5, 26, 4), (13, 20, 3), (15, 26, 4), (8, 29, 3), (5, 21, 2)):
        if (x, z) in at:
            y = at[(x, z)]
            k.set(x, y, z, 'sand').fill(x, y + 1, z, x, y + n, z, 'cactus')
            for a, b in N4:
                if (x + a, z + b) in at:
                    k.air(x + a, y + 1, z + b, x + a, y + n, z + b)
                    at[(x + a, z + b)] = min(at[(x + a, z + b)], y)
    px, pz = 11, 25
    y = at[(px, pz)]
    k.fill(px, y + 1, pz, px, y + 3, pz, 'birch_fence')
    for x in range(px - 2, px + 3):
        for z in range(pz - 2, pz + 3):
            if math.hypot(x - px, z - pz) < 2.6:
                k.set(x, y + 4 if (x, z) != (px, pz) else y + 5, z, 'white_wool' if (x + z) % 2 else 'orange_wool')
    k.set(px, y + 4, pz, 'white_wool')
    for x, z in ((px - 1, pz), (px - 1, pz - 1), (px, pz - 1)):
        for j in range(2, y + 1):
            k.set(x, j, z, 'sand')
        k.air(x, y + 1, z, x, y + 3, z)
    k.set(px - 1, y + 1, pz, 'birch_stairs[facing=south,half=bottom]').set(px, y + 1, pz - 1, 'birch_slab[type=bottom]')
    for (x, z), yy in at.items():
        if k.empty(x, yy + 1, z) and k.rng.random() < 0.12 and not (abs(x - 9.5) < 1.5 and z < 21) and (k.get(x, yy, z) or '').endswith('sand'):
            k.set(x, yy + 1, z, 'dead_bush')

    # the winter, with a frozen pond and a coat hook
    cx, cz, r, h = BELLS['snow']
    at = ground(rooms['snow'], lambda x, z: 0 if abs(x - 49.5) < 1.5 and z < 20 or math.hypot(x - 52.5, z - 23) < 3.6 else max(0, (z - 18.5) * 0.25 + 0.7 * math.sin(x * 0.8 + 2)), 'snow_block')
    for x, z in rooms['snow']:
        if math.hypot(x - 52.5, z - 23) < 2.6:
            k.set(x, 1, z, 'ice' if (x + z) % 3 else 'packed_ice')
    for x, z, n in ((46, 27, 7), (50, 29, 8), (54, 27, 6), (45, 22, 5)):
        if (x, z) in at:
            y = at[(x, z)]
            for j in range(2, n + 2):
                t = (j - 2) / n
                k.disc(x, y + j, z, max(0.4, 2.5 * (1 - t) * (0.72 if j % 2 else 1.0)), 'spruce_leaves[persistent=true]')
            k.fill(x, y + 1, z, x, y + n - 1, z, 'spruce_log[axis=y]')
            for i in range(-3, 4):
                for m in range(-3, 4):
                    t = next((yy for yy in range(y + n + 3, y + 1, -1) if 'leaves' in (k.get(x + i, yy, z + m) or '')), 0)
                    if t and k.empty(x + i, t + 1, z + m) and k.rng.random() < 0.8:
                        k.set(x + i, t + 1, z + m, 'snow[layers=%d]' % k.rng.randint(2, 5))
    for (x, z), yy in at.items():
        if k.empty(x, yy + 1, z) and k.get(x, yy, z) == 'snow_block' and not (abs(x - 49.5) < 1.5 and z < 21) and k.rng.random() < 0.7:
            k.set(x, yy + 1, z, 'snow[layers=%d]' % k.rng.randint(1, 4))
    k.set(48, 2, 20, 'birch_fence').set(48, 3, 20, 'birch_fence').set(48, 4, 20, 'lantern').air(51, 2, 20, 52, 3, 20).fill(51, 1, 20, 52, 1, 20, 'snow_block').fill(51, 2, 20, 52, 2, 20, 'birch_stairs[facing=north,half=bottom]')

    # the night, and the one that is kept free
    cx, cz, r, h = BELLS['night']
    for x, z in rooms['night']:
        k.set(x, 1, z, 'mycelium')
    for x, z, n in ((17, 14, 2), (21, 15, 3), (18, 15, 1)):
        k.fill(x, 2, z, x, 1 + n, z, 'mushroom_stem').set(x, 2 + n, z, 'shroomlight' if n > 1 else 'brown_mushroom')
    k.set(19, 6, 13, 'pearlescent_froglight').set(20, 2, 13, 'brown_mushroom').set(17, 2, 12, 'red_mushroom').set(21, 2, 13, 'birch_stairs[facing=east,half=bottom]').set(20, 2, 11, 'red_mushroom')
    cx, cz, r, h = BELLS['none']
    for x, z in rooms['none']:
        k.set(x, 1, z, 'mud' if math.hypot(x - cx, z - cz) < 2.2 else 'coarse_dirt')
    k.plate(41, 2, 14, 'north').set(43, 2, 14, 'decorated_pot').set(39, 2, 14, 'birch_stairs[facing=west,half=bottom]')

    # the young ones on their tables, beds, a bench and the notes
    kinds = ('azure_bluet', 'red_tulip', 'blue_orchid', 'fern', 'poppy', 'cornflower', 'allium', 'dandelion')
    for n, x in enumerate((2, 6, 10, 14, 43, 47, 51, 55)):
        k.fill(x, 1, 35, x + 2, 1, 37, CUT).set(x + 1, 1, 36, 'grass_block').set(x + 1, 2, 36, kinds[n])
        for a, b in N8:
            k.set(x + 1 + a, 2, 36 + b, 'glass').set(x + 1 + a, 3, 36 + b, 'glass') if a == 0 or b == 0 else None
        for a, b in N8:
            if a and b:
                k.set(x + 1 + a, 2, 36 + b, 'glass')
        k.set(x + 1, 4, 36, 'glass').set(x + 1, 3, 36, 'air').set(x + 1, 5, 36, TILE + '_slab[type=bottom]').plate(x + 1, 1, 34, 'north')
    k.fill(1, 1, 38, 18, 2, 38, HOLE).fill(42, 1, 38, 58, 2, 38, HOLE)
    for x in list(range(2, 18, 3)) + list(range(43, 58, 3)):
        k.set(x, 3, 38, k.rng.choice(('potted_fern', 'decorated_pot', 'flower_pot', 'potted_azalea_bush')))
    for x0, x1, what in ((1, 6, ('orange_tulip', 'dandelion', 'sunflower')), (53, 58, ('white_tulip', 'lily_of_the_valley', 'azure_bluet'))):
        k.bed_of([(x, z) for x in range(x0, x1 + 1) for z in range(9, 15)], what, share=0.8)
        k.plate((x0 + x1) // 2, 1, 8, 'north')
    k.bed_of([(x, z) for x in range(25, 29) for z in range(9, 14)], ('large_fern', 'pink_tulip', 'fern'), share=0.8).bed_of([(x, z) for x in range(32, 36) for z in range(9, 14)], ('large_fern', 'pink_tulip', 'fern'), share=0.8)
    for x in range(4, 56, 8):
        k.fill(x, 1, 0, x + 4, 1, 0, 'azalea_leaves[persistent=true]').set(x - 1, 1, 0, CARVED).set(x + 5, 1, 0, CARVED)
    k.note(36, 1, 9, 'Glass bells', 'Plants that do not agree with the weather stand under glass.', 'Please shut the doors. The winter gets out and the desert has complained about it.', facing='north')
    k.note(42, 2, 12, 'Reserved', 'This bell is kept free for the plant nobody has found. It is watered every day.', facing='north')
    k.note(20, 2, 14, 'Night', 'It is always the same night in here, so nothing can be late.', facing='north')
    k.loot(34, 12, 26, 'south')
    return k.settle()


def draw(c):
    for room in (round_room, chart_room, scroll_room, echo_room, copy_room, wet_room, sun_room, list_room, lamp_house, fig_court, clock_court, fern_court, shelf_court, bell_court):
        room(c).done()
