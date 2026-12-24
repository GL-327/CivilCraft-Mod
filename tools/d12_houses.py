"""The timber houses of D12, The Great Fire. Each is a 16 by 16 spec laid in the city's lanes. The ground floor stands one block in from
every edge and the floors above lean out to the edge, so two houses across a lane almost touch at the top. Floors are five blocks apart
and people stand at y 1, 6, 11 and so on. The stair is always in the south west corner and the chimney in the south east one, so a
visitor who has seen one house knows where the next one's way up is, and everything else is drawn plan by plan."""

import re
import zlib

SIZE = 16
STOREY = 5
FLAME = 'cc:jetty_flame'


class House:
    """One house being drawn. Blocks are written as full block states and each distinct one gets a short role of its own."""

    def __init__(self, c, name, storeys, why, mode='all', roof='gable_x', roof_block='dark_oak', plaster='white_terracotta', door_x=7, front=None,
                 glass='orange_stained_glass_pane'):
        self.name, self.n, self.mode, self.roof, self.roof_block = name, storeys, mode, roof, roof_block
        self.plaster, self.door_x, self.front, self.glass = plaster, door_x, front or {}, glass
        self.top = STOREY * storeys
        self.b = c.build(name, (SIZE, self.top + 14, SIZE), why)
        self.roles = {}
        self.seed = zlib.crc32(name.encode())
        self.windows = []

    # -- small helpers ----------------------------------------------------------------------------------------------

    def role(self, state):
        if state == 'air':
            return 'air'
        if state not in self.roles:
            name = 'r%d' % len(self.roles)
            self.roles[state] = name
            self.b.use(**{name: state})
        return self.roles[state]

    def put(self, x, y, z, state):
        self.b.set(x, y, z, self.role(state))
        return self

    def fill(self, x0, y0, z0, x1, y1, z1, state):
        if isinstance(state, (list, tuple)):
            state = [self.role(s) for s in state]
        else:
            state = self.role(state)
        self.b.fill(x0, y0, z0, x1, y1, z1, state)
        return self

    def rnd(self, *key):
        return (zlib.crc32(repr((self.seed,) + key).encode()) & 0xFFFF) / 65536.0

    def flame(self, x, y, z):
        return self.put(x, y, z, FLAME)

    def stair(self, x, y, z, facing, half='bottom', kind='spruce'):
        return self.put(x, y, z, '%s_stairs[facing=%s,half=%s]' % (kind, facing, half))

    def planks(self):
        return 'stone_bricks' if self.roof_block == 'stone_brick' else self.roof_block + '_planks'

    def foot(self, s):
        if s == 0 or self.mode == 'none':
            return (1, 14, 1, 14)
        return {'all': (0, 15, 0, 15), 'ns': (1, 14, 0, 15), 'ew': (0, 15, 1, 14)}[self.mode]

    @staticmethod
    def posts(a, b):
        return [a, round(a + (b - a) / 3), round(a + 2 * (b - a) / 3), b]

    # -- the frame --------------------------------------------------------------------------------------------------

    def frame(self):
        for s in range(self.n):
            self.floor(s)
            self.walls(s)
        self.floor(self.n)
        self.corbels()
        self.stairs()
        return self

    def floor(self, s):
        x0, x1, z0, z1 = self.foot(s)
        y = STOREY * s
        if s == 0:
            self.fill(1, 0, 1, 14, 0, 14, ['spruce_planks', 'spruce_planks', 'dark_oak_planks', 'stripped_spruce_log[axis=x]'])
            return
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if s < self.n and 2 <= x <= 5 and z in (11, 12):
                    continue
                if x in (13, 14) and z in (13, 14):
                    continue
                self.put(x, y, z, 'spruce_planks' if (x + z) % 5 else 'dark_oak_planks')
        for x in range(x0, x1 + 1):
            self.put(x, y, z0, 'dark_oak_log[axis=x]')
            self.put(x, y, z1, 'dark_oak_log[axis=x]')
        for z in range(z0, z1 + 1):
            self.put(x0, y, z, 'dark_oak_log[axis=z]')
            self.put(x1, y, z, 'dark_oak_log[axis=z]')
        for x in range(x0 + 5, x1, 5):
            if x not in range(2, 6):
                self.fill(x, y, z0 + 1, x, y, z1 - 1, 'dark_oak_log[axis=z]')

    def corbels(self):
        """Under each floor that leans out, the end of the beam is held by a stair set upside down."""
        for s in range(1, self.n + 1):
            f, below = self.foot(s), self.foot(s - 1)
            y = STOREY * s - 1
            for x in range(f[0], f[1] + 1):
                if f[2] < below[2]:
                    self.stair(x, y, f[2], 'south', 'top', 'dark_oak')
                if f[3] > below[3]:
                    self.stair(x, y, f[3], 'north', 'top', 'dark_oak')
            for z in range(f[2], f[3] + 1):
                if f[0] < below[0]:
                    self.stair(f[0], y, z, 'east', 'top', 'dark_oak')
                if f[1] > below[1]:
                    self.stair(f[1], y, z, 'west', 'top', 'dark_oak')

    # -- walls ------------------------------------------------------------------------------------------------------

    def walls(self, s):
        x0, x1, z0, z1 = self.foot(s)
        y = STOREY * s
        for side, plane, a, b in (('N', z0, x0, x1), ('S', z1, x0, x1), ('W', x0, z0, z1), ('E', x1, z0, z1)):
            ps = self.posts(a, b)
            for t in range(a, b + 1):
                x, z = (t, plane) if side in 'NS' else (plane, t)
                if t in ps:
                    self.fill(x, y + 1, z, x, y + 4, z, 'dark_oak_log[axis=y]')
                    continue
                bay = max(i for i, p in enumerate(ps) if p < t)
                self.bay(side, s, self.style(side, s, bay, ps), t, ps[bay] + 1, ps[bay + 1] - 1, x, z, y)

    def style(self, side, s, bay, ps):
        given = self.front.get((side, s))
        if given:
            return given[bay]
        if side == 'N' and s == 0:
            return 'door' if ps[bay] < self.door_x < ps[bay + 1] else 'win'
        roll = self.rnd(side, s, bay)
        if side in 'NS':
            return 'win' if roll < 0.55 else 'cross' if roll < 0.8 else 'brace'
        return 'win' if roll < 0.35 else 'cross' if roll < 0.6 else 'brace' if roll < 0.8 else 'plain'

    def bay(self, side, s, style, t, lo, hi, x, z, y):
        glass = self.glass + ('[east=true,west=true]' if side in 'NS' else '[north=true,south=true]')
        first = y + 2 if s == 0 else y + 1
        self.fill(x, first, z, x, y + 4, z, self.plaster)
        if s == 0:
            self.put(x, y + 1, z, 'stone_bricks' if self.rnd('plinth', side, t) > 0.25 else 'cobblestone')
        w = hi - lo + 1
        if style == 'win':
            start = lo + (w - 2) // 2
            if start <= t <= start + 1:
                self.put(x, y + 3, z, glass)
                self.put(x, y + 2, z, glass)
                self.put(x, y + 1, z, 'spruce_slab[type=top]' if s > 0 else 'stone_bricks')
                if t == start:
                    self.windows.append((side, s, x, z, y))
        elif style == 'shop':
            self.fill(x, y + 1, z, x, y + 3, z, glass)
            self.put(x, y + 1, z, 'dark_oak_planks')
            if t == lo:
                self.windows.append((side, s, x, z, y))
        elif style in ('cross', 'brace'):
            r0, r1 = first, y + 4
            k = round((t - lo) * (r1 - r0) / max(1, w - 1))
            self.put(x, r0 + k, z, 'dark_oak_planks')
            if style == 'cross':
                self.put(x, r1 - k, z, 'dark_oak_planks')
        elif style == 'door':
            if t == self.door_x:
                self.put(x, y + 1, z, 'dark_oak_door[facing=north,half=lower,hinge=left,open=true]')
                self.put(x, y + 2, z, 'dark_oak_door[facing=north,half=upper,hinge=left,open=true]')
                self.put(x, y + 3, z, 'dark_oak_planks')
            elif abs(t - self.door_x) == 1:
                self.put(x, y + 3, z, 'dark_oak_planks')
        elif style == 'arch':
            self.fill(x, y + 1, z, x, y + 3, z, 'air')
            self.put(x, y + 4, z, 'dark_oak_planks')

    # -- inside -----------------------------------------------------------------------------------------------------

    def stairs(self):
        """A straight flight in the south west corner on every floor. Each starts over the foot of the one below, on a landing that is reached from the side,
        and only the lowest is boxed in, because whoever climbs one has the next one over his head."""
        for s in range(self.n - 1):
            y = STOREY * s
            for i in range(5):
                for z in (11, 12):
                    self.stair(2 + i, y + 1 + i, z, 'east')
                    if i and s == 0:
                        self.fill(2 + i, y + 1, z, 2 + i, y + i, z, 'spruce_planks')
                    elif i:
                        self.stair(2 + i, y + i, z, 'west', 'top')
            up, more = y + STOREY + 1, s < self.n - 2
            if more:
                self.fill(2, up - 1, 11, 2, up - 1, 12, 'spruce_planks')
            self.fill(3 if more else 2, up, 10, 5, up, 10, 'dark_oak_fence')
            self.fill(2, up, 13, 5, up, 13, 'dark_oak_fence')
            self.fill(1, up, 11, 1, up, 13, 'dark_oak_fence')

    def state(self, x, y, z):
        role = self.b.get(x, y, z)
        return 'air' if role is None else self.b.palette[role].split(':')[-1]

    def loft(self):
        """What is under a pitched roof: a ladder up from the top floor, charred beams, what the house kept there and a hole the fire has come through."""
        if self.roof not in ('gable_x', 'gable_z'):
            return self
        x0, x1, z0, z1 = self.foot(self.n - 1)
        along = self.roof == 'gable_x'
        base, y = STOREY * (self.n - 1), self.top + 1
        a0, a1, k0, k1 = (x0, x1, z0, z1) if along else (z0, z1, x0, x1)
        deep, mid = k1 - k0, (k1 - k0) // 2

        def at(a, k):
            return (a, k0 + k) if along else (k0 + k, a)

        def put(a, h, k, state):
            x, z = at(a, k)
            if a0 < a < a1 and 0 <= h < min(k, deep - k) and self.b.empty(x, y + h, z):
                self.put(x, y + h, z, state)

        way = None
        for a, wall, step in ((a0 + 1, a0, 1), (a1 - 1, a1, -1)):
            for k in sorted(range(3, deep - 2), key=lambda k: abs(k - mid)):
                (x, z), (wx, wz), (fx, fz) = at(a, k), at(wall, k), at(a + step, k)
                free = all(self.b.empty(x, base + h, z) for h in range(1, 5)) and all(self.b.empty(fx, base + h, fz) for h in (1, 2, 3))
                held = all(not re.search('^air|glass|jetty|door|slab|stairs|bars', self.state(wx, base + h, wz)) for h in range(1, 6))
                stairs = 1 <= x <= 7 and 10 <= z <= 13
                if free and held and not stairs and self.state(x, self.top, z) != 'air':
                    way = (a, k, step)
                    break
            if way:
                break
        if not way:
            return self
        a, k, step = way
        x, z = at(a, k)
        facing = ('east' if step > 0 else 'west') if along else ('south' if step > 0 else 'north')
        self.fill(x, base + 1, z, x, self.top, z, 'ladder[facing=%s]' % facing)
        clear = {(a + i * step, k + j) for i in (0, 1, 2) for j in (-1, 0, 1)}
        for t in (a0 + 4, a0 + 8, a0 + 12):
            if t >= a1 or any((t, q) in clear for q in range(deep)):
                continue
            for q in (3, deep - 3):
                for h in range(3):
                    put(t, h, q, 'dark_oak_log[axis=y]' if h else 'smooth_basalt')
            for q in range(4, deep - 3):
                x, z = at(t, q)
                self.put(x, y + 3, z, ('smooth_basalt' if self.rnd('beam', t, q) < 0.3 else 'dark_oak_log[axis=%s]' % ('z' if along else 'x')))
            for h in range(4, mid):
                x, z = at(t, mid)
                self.put(x, y + h, z, 'dark_oak_log[axis=y]')
        # what they kept: along both eaves, with the walk down the middle left free
        goods = ['barrel[facing=up]', 'hay_block[axis=x]', 'spruce_planks', 'brown_wool', 'white_wool', 'composter[level=3]', 'barrel[facing=up]', 'smooth_basalt']
        for t in range(a0 + 1, a1):
            for q in (1, 2, deep - 2, deep - 1):
                if (t, q) in clear or self.rnd('goods', t, q) > 0.55:
                    continue
                put(t, 0, q, goods[int(self.rnd('kind', t, q) * len(goods))])
        end = a1 - 1 if step > 0 else a0 + 1
        turn = {('x', 1): 'west', ('x', -1): 'east', ('z', 1): 'north', ('z', -1): 'south'}[('x' if along else 'z', step)]
        put(end, 0, mid, 'chest[facing=%s]' % turn)
        put(end, 0, mid - 2, 'spruce_slab[type=top]')
        put(end - step, 0, mid - 2, 'spruce_slab[type=top]')
        put(end, 1, mid - 2, 'white_carpet')
        put(end - step, 1, mid - 2, 'brown_carpet')
        # where the fire came through the roof
        t, side = a0 + 3 + int(self.rnd('hole') * (a1 - a0 - 6)), self.rnd('side') < 0.5
        for i in range(-2, 3):
            for q in range(3, 7):
                if abs(i) + abs(q - 4.5) > 2.6 or not a0 < t + i < a1:
                    continue
                x, z = at(t + i, q if side else deep - q)
                self.put(x, y + q, z, 'air')
        for i in (-3, 3):
            x, z = at(t + i, 4 if side else deep - 4)
            if a0 < t + i < a1:
                self.put(x, y + 4, z, 'smooth_basalt')
        for t in range(a0 + 2, a1, 3):
            for q in (1, deep - 1):
                if (t, q) not in clear and self.rnd('fire', t, q) < 0.5:
                    x, z = at(t, q)
                    if self.b.empty(x, y, z):
                        self.flame(x, y, z)
        return self

    def chimney(self):
        """A brick stack in the south east corner from the ground to over the roof, with a fire at its foot on every floor."""
        top = self.top + 6
        self.fill(13, 1, 13, 14, top, 14, ['bricks', 'bricks', 'stone_bricks'])
        self.flame(13, top + 1, 13)
        self.flame(14, top + 1, 14)
        for s in range(self.n):
            y = STOREY * s
            self.fill(12, y, 13, 12, y, 14, 'bricks')
            self.flame(12, y + 1, 13)
            self.fill(12, y + 2, 13, 12, y + 2, 14, 'brick_stairs[facing=east,half=top]')
            self.put(12, y + 1, 14, 'bricks')
        return self

    def lamps(self, *spots):
        for s, x, z in spots:
            self.put(x, STOREY * s + 4, z, 'lantern[hanging=true]')

    def bed(self, x, y, z, facing='east', colour='red'):
        dx, dz = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}[facing]
        self.put(x, y + 1, z, '%s_bed[facing=%s,part=foot,occupied=false]' % (colour, facing))
        self.put(x + dx, y + 1, z + dz, '%s_bed[facing=%s,part=head,occupied=false]' % (colour, facing))

    def table(self, x0, z0, x1, z1, y, top='spruce_slab[type=bottom]'):
        self.fill(x0, y + 1, z0, x1, y + 1, z1, top)

    def seats(self, y, spots, kind='spruce'):
        for x, z, f in spots:
            self.stair(x, y + 1, z, f, 'bottom', kind)

    def shelves(self, x0, z0, x1, z1, y, high=2):
        """Shelves, never in front of the door: the way in is kept clear for two blocks."""
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if y < STOREY and z <= 3 and abs(x - self.door_x) <= 0:
                    continue
                self.fill(x, y + 1, z, x, y + high, z, 'bookshelf')

    def counter(self, x0, z0, x1, z1, y):
        self.fill(x0, y + 1, z0, x1, y + 1, z1, 'spruce_planks')
        self.fill(x0, y + 2, z0, x1, y + 2, z1, 'spruce_slab[type=bottom]')

    def barrels(self, y, spots, state='barrel[facing=up]'):
        for x, z in spots:
            self.put(x, y + 1, z, state)

    def rug(self, x0, z0, x1, z1, y, colour='red'):
        self.fill(x0, y + 1, z0, x1, y + 1, z1, colour + '_carpet')

    # -- the roof ---------------------------------------------------------------------------------------------------

    def roofed(self):
        x0, x1, z0, z1 = self.foot(self.n - 1)
        y = self.top + 1
        stairs = self.roof_block + '_stairs'
        ov = 1 if self.mode == 'none' else 0
        if self.roof in ('gable_x', 'gable_z'):
            axis = 'x' if self.roof == 'gable_x' else 'z'
            self.b.gable(x0, y, z0, x1, z1, stairs, overhang=ov, end=self.role(self.plaster), axis=axis)
            self.trim(x0 - ov, x1 + ov, z0 - ov, z1 + ov, axis, y)
        elif self.roof == 'hip':
            self.hip(x0 - ov, x1 + ov, z0 - ov, z1 + ov, y, stairs)
        else:
            self.fill(0, y, 0, 15, y, 15, 'stone_brick_slab[type=bottom]')
            for i in range(0, 16, 2):
                for k in (0, 15):
                    self.put(i, y + 1, k, 'stone_brick_wall')
                    self.put(k, y + 1, i, 'stone_brick_wall')
            for i in range(2, 14, 4):
                self.flame(i, y + 1, 7)
        return self

    def trim(self, x0, x1, z0, z1, axis, y):
        """Flames along the ridge and the eaves, where a fire would take a timber roof first."""
        lo, hi = (z0, z1) if axis == 'x' else (x0, x1)
        along = range(x0 + 1, x1, 3) if axis == 'x' else range(z0 + 1, z1, 3)
        ridge = y + (hi - lo + 1) // 2 - 1
        mid = lo + (hi - lo + 1) // 2 - 1
        for t in along:
            if self.rnd('ridge', t) < 0.85:
                if axis == 'x':
                    self.flame(t, ridge + 1, mid)
                else:
                    self.flame(mid, ridge + 1, t)
        for k in (0, 3):
            for t in range((x0 if axis == 'x' else z0) + 1 + k, (x1 if axis == 'x' else z1), 5):
                for side in (0, 1):
                    if self.rnd('eave', t, k, side) < 0.55:
                        edge = lo + k if side == 0 else hi - k
                        if axis == 'x':
                            self.flame(t, y + k + 1, edge)
                        else:
                            self.flame(edge, y + k + 1, t)

    def hip(self, x0, x1, z0, z1, y, stairs):
        k = 0
        while x0 + k < x1 - k and z0 + k < z1 - k:
            a, b, c, d = x0 + k, x1 - k, z0 + k, z1 - k
            for x in range(a, b + 1):
                self.put(x, y + k, c, stairs + '[facing=south]')
                self.put(x, y + k, d, stairs + '[facing=north]')
            for z in range(c, d + 1):
                self.put(a, y + k, z, stairs + '[facing=east]')
                self.put(b, y + k, z, stairs + '[facing=west]')
            k += 1
        self.fill(x0 + k, y + k - 1, z0 + k, x1 - k, y + k - 1, z1 - k, self.planks())
        self.flame((x0 + x1) // 2, y + k, (z0 + z1) // 2)
        for q in range(4):
            if self.rnd('hip', q) < 0.7:
                at = [(x0 + 2, y + 2, z0 + 3 + q), (x1 - 2, y + 2, z1 - 3 - q), (x0 + 3 + q, y + 2, z1 - 2), (x1 - 3 - q, y + 2, z0 + 2)][q]
                self.flame(*at)

    # -- windows that glow ------------------------------------------------------------------------------------------

    def glow(self):
        """Behind some of the windows a fire burns on the floor, so the glass is lit from inside."""
        for side, s, x, z, y in self.windows:
            if self.rnd('glow', side, s, x, z) < 0.3:
                dx, dz = {'N': (0, 1), 'S': (0, -1), 'W': (1, 0), 'E': (-1, 0)}[side]
                if self.b.empty(x + dx, y + 1, z + dz) and self.b.empty(x + dx, y + 2, z + dz):
                    self.flame(x + dx, y + 1, z + dz)

    def done(self):
        self.roofed()
        self.chimney()
        self.loft()
        self.glow()
        return self.b


# The plans. Each is a house of its own trade: the shop or the workroom on the ground floor, the family above it.

PLANS = []


def plan(fn):
    PLANS.append(fn)
    return fn


@plan
def baker(c):
    h = House(c, 'jetty_baker', 3, "a baker's house and shop: the shop at the front, the long oven behind it and the family above", mode='all', door_x=7)
    h.frame()
    h.counter(3, 4, 6, 4, 0)
    h.counter(8, 4, 12, 4, 0)
    h.shelves(3, 2, 12, 2, 0, 3)
    h.barrels(0, [(3, 8), (3, 9), (4, 9), (3, 10)])
    h.fill(9, 1, 8, 11, 3, 10, 'bricks')
    h.fill(9, 1, 9, 9, 2, 9, 'air')
    h.flame(9, 1, 9)
    h.put(8, 1, 9, 'iron_bars')
    h.rug(4, 6, 8, 7, 0, 'brown')
    h.table(6, 10, 8, 10, 0)
    h.put(5, 1, 6, 'composter')
    h.lamps((0, 5, 6), (0, 10, 6))
    h.table(6, 3, 10, 4, 5, 'dark_oak_slab[type=bottom]')
    h.seats(5, [(6, 5, 'north'), (8, 5, 'north'), (10, 5, 'north')])
    h.barrels(5, [(3, 3), (3, 4), (12, 3)])
    h.rug(3, 7, 10, 9, 5, 'orange')
    h.lamps((1, 8, 5))
    h.bed(3, 10, 3, 'east', 'red')
    h.bed(3, 10, 5, 'east', 'brown')
    h.bed(3, 10, 8, 'east', 'white')
    h.put(8, 11, 3, 'chest[facing=south]')
    h.put(10, 11, 3, 'chest[facing=south]')
    h.lamps((2, 8, 5))
    return h.done()


@plan
def weaver(c):
    h = House(c, 'jetty_weaver', 3, 'a weaver: three looms on the ground floor under a long window, wool in bales and the cloth hung to dry in the loft', mode='ns', roof='gable_z',
              door_x=3, front={('N', 0): ('door', 'shop', 'win'), ('N', 1): ('win', 'win', 'win')})
    h.frame()
    for x in (3, 6, 9):
        h.put(x, 1, 5, 'loom[facing=north]')
        h.put(x, 1, 6, 'dark_oak_trapdoor[facing=south,half=bottom,open=false]')
    h.fill(3, 1, 9, 5, 2, 10, 'white_wool')
    h.fill(8, 1, 9, 10, 1, 10, 'gray_wool')
    h.put(8, 2, 9, 'brown_wool')
    h.put(7, 1, 3, 'cartography_table')
    h.table(10, 3, 11, 3, 0)
    h.put(11, 1, 6, 'cauldron')
    h.lamps((0, 4, 3), (0, 9, 4))
    h.rug(2, 2, 12, 8, 5, 'white')
    h.table(3, 4, 6, 5, 5, 'spruce_slab[type=top]')
    h.seats(5, [(3, 6, 'north'), (5, 6, 'north')])
    h.fill(2, 13, 9, 12, 13, 9, 'dark_oak_fence')
    for x in range(3, 12, 3):
        h.fill(x, 11, 9, x, 12, 9, 'red_carpet' if x % 2 else 'white_carpet')
        h.put(x, 12, 9, 'blue_carpet')
    h.bed(3, 5, 9, 'east', 'blue')
    h.put(10, 6, 9, 'chest[facing=west]')
    h.lamps((1, 7, 5), (2, 7, 7))
    return h.done()


@plan
def cooper(c):
    h = House(c, 'jetty_cooper', 2, "a cooper's yard and house: barrels in every stage from staves to full, the loft over them for the family", mode='none', roof='hip', door_x=11)
    h.frame()
    h.fill(2, 1, 2, 9, 1, 3, 'barrel[facing=up]')
    h.fill(2, 2, 2, 7, 2, 2, 'barrel[facing=up]')
    h.fill(13, 1, 2, 13, 2, 5, 'barrel[facing=up]')
    h.fill(3, 1, 6, 4, 2, 7, 'barrel[facing=up]')
    h.put(7, 1, 7, 'dark_oak_fence')
    h.table(6, 8, 9, 8, 0, 'spruce_planks')
    h.put(9, 2, 8, 'grindstone[face=floor,facing=north]')
    h.put(11, 1, 8, 'cauldron')
    h.fill(2, 1, 10, 2, 3, 12, 'dark_oak_fence')
    h.fill(3, 1, 9, 5, 1, 9, 'spruce_slab[type=bottom]')
    h.lamps((0, 8, 5))
    h.bed(3, 5, 3, 'south', 'gray')
    h.bed(5, 5, 3, 'south', 'brown')
    h.table(8, 3, 11, 3, 5)
    h.seats(5, [(8, 4, 'north'), (10, 4, 'north')])
    h.put(11, 6, 8, 'chest[facing=west]')
    h.rug(7, 6, 11, 9, 5, 'brown')
    h.lamps((1, 9, 6))
    return h.done()


@plan
def apothecary(c):
    h = House(c, 'jetty_apothecary', 4, 'an apothecary: jars to the ceiling, a table of scales, a back room for what was not sold and three floors of sickbeds above', mode='all',
              door_x=3, glass='yellow_stained_glass_pane')
    h.frame()
    h.shelves(2, 2, 12, 2, 0, 3)
    h.fill(3, 4, 2, 11, 4, 2, 'flower_pot')
    h.counter(3, 5, 9, 5, 0)
    h.put(10, 1, 7, 'cauldron')
    h.put(11, 1, 7, 'cauldron')
    h.fill(8, 1, 9, 10, 2, 10, 'bookshelf')
    h.put(6, 1, 8, 'lectern[facing=south]')
    h.lamps((0, 5, 4), (0, 8, 7))
    for z in (3, 6, 9):
        h.bed(2, 5, z, 'east', 'white')
        h.put(2, 6, z + 1, 'flower_pot')
    h.table(8, 4, 10, 4, 5)
    h.rug(6, 3, 12, 8, 5, 'green')
    h.put(11, 6, 8, 'chest[facing=west]')
    h.lamps((1, 9, 6))
    h.shelves(2, 2, 12, 2, 10, 2)
    h.table(5, 6, 9, 7, 10, 'dark_oak_slab[type=bottom]')
    h.seats(10, [(5, 8, 'north'), (7, 8, 'north'), (9, 8, 'north')])
    h.lamps((2, 7, 5))
    h.bed(3, 15, 3, 'east', 'green')
    h.bed(3, 15, 6, 'east', 'green')
    h.put(11, 16, 3, 'chest[facing=south]')
    h.lamps((3, 7, 7))
    return h.done()


@plan
def scribe(c):
    h = House(c, 'jetty_scribe', 3, "a scrivener's: desks under the windows, a wall of ledgers and a locked press at the back", mode='ew', roof='gable_z', door_x=11,
              plaster='smooth_quartz', front={('N', 0): ('win', 'win', 'door')})
    h.frame()
    for x in (3, 6, 9):
        h.put(x, 1, 3, 'spruce_planks')
        h.put(x, 2, 3, 'lectern[facing=north]')
        h.seats(0, [(x, 4, 'north')])
    h.shelves(2, 7, 2, 10, 0, 3)
    h.shelves(11, 7, 11, 10, 0, 3)
    h.fill(5, 1, 9, 8, 1, 9, 'spruce_planks')
    h.fill(5, 2, 9, 8, 2, 9, 'bookshelf')
    h.rug(4, 6, 9, 7, 0, 'blue')
    h.lamps((0, 5, 5), (0, 8, 8))
    h.table(3, 3, 11, 3, 5, 'dark_oak_slab[type=bottom]')
    h.seats(5, [(4, 4, 'north'), (7, 4, 'north'), (10, 4, 'north')])
    h.shelves(2, 7, 2, 9, 5, 2)
    h.put(10, 6, 9, 'chest[facing=north]')
    h.put(11, 6, 9, 'chest[facing=north]')
    h.bed(3, 10, 4, 'east', 'blue')
    h.table(6, 4, 9, 5, 10)
    h.lamps((1, 7, 6), (2, 7, 6))
    return h.done()


@plan
def smith(c):
    h = House(c, 'jetty_smith', 2, "a smith's: the forge open to the lane, an anvil and a water butt, and a loft where the apprentices slept", mode='none', roof='gable_x', door_x=3,
              roof_block='stone_brick', plaster='light_gray_terracotta', front={('N', 0): ('door', 'arch', 'win')})
    h.frame()
    h.fill(8, 1, 3, 11, 3, 6, 'stone_bricks')
    h.fill(9, 1, 4, 10, 1, 5, 'air')
    h.flame(9, 1, 5)
    h.flame(10, 1, 4)
    h.put(9, 2, 5, 'iron_bars')
    h.put(7, 1, 6, 'anvil[facing=east]')
    h.put(4, 1, 5, 'grindstone[face=floor,facing=east]')
    h.put(3, 1, 7, 'cauldron')
    h.put(5, 1, 8, 'smithing_table')
    h.fill(2, 1, 10, 4, 2, 10, 'barrel[facing=north]')
    h.put(10, 1, 9, 'iron_block')
    h.put(11, 1, 9, 'iron_block')
    h.lamps((0, 4, 3))
    h.bed(3, 5, 3, 'east', 'gray')
    h.bed(3, 5, 5, 'east', 'gray')
    h.bed(3, 5, 7, 'east', 'gray')
    h.put(10, 6, 3, 'chest[facing=south]')
    h.put(11, 6, 8, 'barrel[facing=up]')
    h.lamps((1, 8, 6))
    return h.done()


@plan
def chandler(c):
    h = House(c, 'jetty_chandler', 4, "a chandler's: candles by the thousand in every stage, a vat of tallow and a stair lit like a church", mode='all', roof='hip', door_x=7,
              plaster='calcite')
    h.frame()
    for x in range(3, 12, 2):
        h.put(x, 1, 3, 'spruce_planks')
        h.put(x, 2, 3, 'candle[candles=%d,lit=true]' % (1 + x % 4))
    h.counter(3, 6, 10, 6, 0)
    h.put(10, 1, 9, 'cauldron')
    h.put(9, 1, 9, 'cauldron')
    h.fill(3, 1, 9, 5, 1, 9, 'white_wool')
    h.lamps((0, 7, 4), (0, 3, 8))
    for x in range(3, 11, 2):
        h.put(x, 6, 3, 'candle[candles=4,lit=true]')
        h.put(x, 6, 8, 'candle[candles=3,lit=true]')
    h.rug(3, 4, 11, 6, 5, 'yellow')
    h.put(11, 6, 3, 'chest[facing=south]')
    h.bed(3, 10, 3, 'east', 'yellow')
    h.bed(3, 10, 7, 'east', 'white')
    h.table(8, 3, 10, 3, 10)
    h.put(9, 12, 3, 'candle[candles=2,lit=true]')
    h.bed(3, 15, 4, 'south', 'red')
    h.put(10, 16, 4, 'chest[facing=west]')
    h.lamps((3, 8, 6))
    return h.done()


@plan
def tavern(c):
    h = House(c, 'jetty_tavern', 3, 'a tavern: a long room with the bar at the back, the barrels behind it and rooms over the lane for those who stayed', mode='all', roof='gable_x',
              door_x=7, front={('N', 0): ('win', 'door', 'win'), ('N', 1): ('win', 'win', 'win'), ('N', 2): ('win', 'win', 'win')})
    h.frame()
    h.counter(3, 9, 11, 9, 0)
    h.barrels(0, [(3, 11), (4, 11), (5, 11), (6, 11), (8, 11), (9, 11)])
    for x, z in ((3, 4), (6, 4), (10, 4), (4, 7), (10, 7)):
        h.put(x, 1, z, 'dark_oak_fence')
        h.put(x, 2, z, 'spruce_pressure_plate')
        h.seats(0, [(x - 1, z, 'east'), (x + 1, z, 'west'), (x, z - 1, 'south'), (x, z + 1, 'north')])
    h.lamps((0, 5, 6), (0, 9, 5), (0, 5, 2))
    for z in (3, 6, 9):
        h.bed(2 if z != 9 else 3, 5, z, 'east', 'brown')
    h.put(7, 6, 3, 'chest[facing=west]')
    h.rug(6, 3, 8, 8, 5, 'gray')
    h.lamps((1, 7, 5))
    h.bed(3, 10, 3, 'east', 'blue')
    h.bed(3, 10, 6, 'east', 'blue')
    h.table(8, 3, 10, 3, 10)
    h.lamps((2, 7, 7))
    return h.done()


@plan
def tannery(c):
    h = House(c, 'jetty_tannery', 2, 'a tannery: pits of dark water, hides on racks and the smell that kept everybody downwind', mode='none', roof='gable_z', door_x=3,
              plaster='terracotta', front={('N', 0): ('door', 'win', 'plain')})
    h.frame()
    for x in (3, 7, 10):
        for z in (4, 8):
            h.put(x, 1, z, 'cauldron')
            h.put(x + 1, 1, z, 'cauldron')
    for x in (3, 6, 9, 12):
        h.fill(x, 1, 11, x, 3, 11, 'dark_oak_fence')
        h.put(x, 3, 12, 'brown_carpet')
        h.put(x, 3, 10, 'brown_carpet')
    h.fill(3, 4, 11, 12, 4, 11, 'dark_oak_fence')
    h.lamps((0, 5, 6))
    h.fill(2, 6, 2, 12, 6, 2, 'dark_oak_fence')
    for x in range(3, 12, 2):
        h.fill(x, 7, 2, x, 9, 2, 'brown_carpet')
    h.bed(3, 5, 6, 'east', 'brown')
    h.bed(3, 5, 9, 'east', 'brown')
    h.put(11, 6, 9, 'chest[facing=west]')
    h.lamps((1, 8, 6))
    return h.done()


@plan
def glazier(c):
    h = House(c, 'jetty_glazier', 3, "a glazier's: a furnace room that never cooled, panes in racks along the wall, sand heaped by the door", mode='ns', roof='hip', door_x=11,
              glass='light_blue_stained_glass_pane', front={('N', 0): ('win', 'win', 'door'), ('N', 1): ('shop', 'win', 'win')})
    h.frame()
    h.fill(3, 1, 10, 6, 2, 12, 'sandstone')
    h.fill(4, 1, 11, 5, 1, 11, 'air')
    h.flame(4, 1, 11)
    h.flame(5, 1, 11)
    for x in range(8, 12):
        h.put(x, 1, 10, 'glass')
        h.put(x, 2, 10, 'glass')
    h.fill(2, 1, 3, 4, 2, 4, 'sand')
    h.table(6, 4, 8, 6, 0, 'spruce_planks')
    h.put(7, 2, 5, 'glass')
    h.lamps((0, 9, 7))
    h.fill(2, 7, 3, 12, 7, 3, 'glass')
    h.table(3, 8, 9, 9, 5, 'dark_oak_slab[type=bottom]')
    h.seats(5, [(4, 10, 'north'), (7, 10, 'north')])
    h.bed(3, 10, 6, 'east', 'light_blue')
    h.bed(3, 10, 8, 'east', 'light_blue')
    h.put(10, 11, 8, 'chest[facing=west]')
    h.lamps((1, 7, 6))
    return h.done()


@plan
def family(c):
    h = House(c, 'jetty_family', 4, 'a family house of four floors: a kitchen on the ground, a hall, bedrooms above and a room under the roof where the children kept their things',
              mode='all', roof='gable_x', door_x=3)
    h.frame()
    h.table(4, 5, 8, 6, 0, 'spruce_planks')
    h.seats(0, [(4, 4, 'south'), (6, 4, 'south'), (8, 4, 'south'), (4, 7, 'north'), (6, 7, 'north'), (8, 7, 'north')])
    h.shelves(9, 2, 12, 2, 0, 2)
    h.put(11, 1, 9, 'barrel[facing=up]')
    h.put(10, 1, 9, 'barrel[facing=up]')
    h.put(8, 1, 12, 'hay_block')
    h.rug(3, 8, 9, 10, 0, 'red')
    h.lamps((0, 6, 5))
    h.rug(3, 3, 11, 9, 5, 'blue')
    h.table(5, 6, 9, 6, 5, 'dark_oak_slab[type=bottom]')
    h.seats(5, [(5, 5, 'south'), (7, 5, 'south'), (9, 5, 'south'), (5, 7, 'north'), (9, 7, 'north')])
    h.shelves(10, 2, 12, 2, 5, 2)
    h.lamps((1, 7, 6))
    h.bed(2, 10, 3, 'east', 'red')
    h.bed(2, 10, 6, 'east', 'orange')
    h.put(10, 11, 3, 'chest[facing=south]')
    h.put(10, 11, 7, 'barrel[facing=up]')
    h.lamps((2, 7, 5))
    h.bed(3, 15, 3, 'south', 'yellow')
    h.bed(5, 15, 3, 'south', 'lime')
    h.bed(7, 15, 3, 'south', 'pink')
    h.put(10, 16, 6, 'chest[facing=west]')
    h.lamps((3, 7, 7))
    return h.done()


@plan
def merchant(c):
    h = House(c, 'jetty_merchant', 5, "a merchant's house, the tallest on its lane: a counting room, a strong room, a dining hall and three floors of what the money bought",
              mode='all', roof='gable_x', door_x=7, plaster='smooth_sandstone', glass='yellow_stained_glass_pane',
              front={('N', 0): ('win', 'door', 'win'), ('N', 1): ('win', 'win', 'win'), ('N', 2): ('win', 'win', 'win'), ('N', 3): ('win', 'win', 'win'),
                     ('N', 4): ('win', 'win', 'win')})
    h.frame()
    h.table(3, 4, 11, 4, 0, 'dark_oak_planks')
    h.seats(0, [(4, 3, 'south'), (7, 3, 'south'), (10, 3, 'south')])
    h.put(4, 2, 4, 'lectern[facing=south]')
    h.put(7, 2, 4, 'lectern[facing=south]')
    h.shelves(2, 7, 2, 10, 0, 3)
    h.fill(9, 1, 8, 11, 1, 10, 'iron_block')
    h.put(9, 2, 9, 'chest[facing=west]')
    h.put(11, 2, 9, 'chest[facing=east]')
    h.put(10, 2, 9, 'chest[facing=north]')
    h.lamps((0, 5, 6), (0, 8, 6))
    h.table(4, 5, 10, 7, 5, 'dark_oak_slab[type=bottom]')
    h.seats(5, [(x, 4, 'south') for x in (4, 6, 8, 10)] + [(x, 8, 'north') for x in (4, 6, 8, 10)])
    h.rug(3, 3, 12, 9, 5, 'red')
    h.lamps((1, 5, 6), (1, 9, 6))
    h.bed(2, 10, 3, 'east', 'purple')
    h.bed(2, 10, 7, 'east', 'purple')
    h.put(10, 11, 3, 'chest[facing=south]')
    h.shelves(10, 2, 12, 2, 15, 2)
    h.bed(3, 15, 6, 'east', 'magenta')
    h.table(7, 4, 9, 4, 15)
    h.bed(3, 20, 3, 'south', 'blue')
    h.put(10, 21, 6, 'chest[facing=west]')
    h.put(11, 21, 6, 'barrel[facing=up]')
    h.lamps((2, 7, 6), (3, 7, 6), (4, 7, 6))
    return h.done()


@plan
def cobbler(c):
    h = House(c, 'jetty_cobbler', 2, "a cobbler's: a bench at the window, lasts and leather, a boot in every size hung up on a line", mode='ew', roof='gable_x', door_x=11,
              plaster='terracotta', front={('N', 0): ('win', 'win', 'door')})
    h.frame()
    h.table(3, 3, 8, 3, 0, 'dark_oak_planks')
    h.seats(0, [(4, 4, 'north'), (7, 4, 'north')])
    h.fill(3, 4, 6, 12, 4, 6, 'dark_oak_fence')
    for x in range(3, 12, 2):
        h.put(x, 3, 6, 'brown_carpet')
        h.put(x, 3, 7, 'brown_carpet')
    h.fill(2, 1, 9, 5, 2, 10, 'barrel[facing=up]')
    h.put(9, 1, 8, 'smithing_table')
    h.lamps((0, 6, 4))
    h.bed(3, 5, 3, 'south', 'brown')
    h.bed(5, 5, 3, 'south', 'brown')
    h.table(8, 3, 10, 3, 5)
    h.put(11, 6, 8, 'chest[facing=west]')
    h.rug(3, 6, 10, 9, 5, 'brown')
    h.lamps((1, 7, 6))
    return h.done()


@plan
def dyer(c):
    h = House(c, 'jetty_dyer', 3, "a dyer's: vats of every colour in a row and the cloth hung from the rafters in stripes", mode='all', roof='gable_z', door_x=3,
              front={('N', 0): ('door', 'win', 'win')})
    h.frame()
    for i, col in enumerate(['red', 'blue', 'yellow', 'green']):
        h.put(3 + 3 * i, 1, 5, 'cauldron')
        h.put(3 + 3 * i, 1, 6, 'cauldron')
        h.put(3 + 3 * i, 2, 8, col + '_wool')
        h.put(3 + 3 * i, 1, 8, col + '_wool')
    h.fill(3, 4, 10, 12, 4, 10, 'dark_oak_fence')
    for i, col in enumerate(['red', 'blue', 'yellow', 'green', 'purple', 'orange', 'white', 'lime']):
        h.put(3 + i, 3, 10, col + '_carpet')
    h.lamps((0, 5, 3), (0, 9, 7))
    h.rug(3, 3, 11, 8, 5, 'light_blue')
    h.bed(3, 5, 9, 'east', 'cyan')
    h.put(10, 6, 3, 'chest[facing=south]')
    h.fill(3, 11, 3, 3, 13, 3, 'white_wool')
    h.bed(3, 10, 6, 'east', 'white')
    h.lamps((1, 7, 6), (2, 7, 6))
    return h.done()


@plan
def grocer(c):
    h = House(c, 'jetty_grocer', 3, "a grocer's: sacks, barrels and crates to the roof, hams in the chimney corner and a ladder to the stores", mode='ns', roof='gable_x', door_x=7,
              front={('N', 0): ('shop', 'door', 'shop')})
    h.frame()
    h.fill(2, 1, 6, 12, 1, 6, 'spruce_planks')
    h.fill(2, 2, 6, 12, 2, 6, 'spruce_slab[type=bottom]')
    h.barrels(0, [(3, 3), (4, 3), (3, 4), (10, 3), (11, 3), (11, 4)])
    h.fill(3, 1, 9, 5, 2, 10, 'hay_block')
    h.fill(8, 1, 9, 11, 2, 9, 'barrel[facing=north]')
    h.put(8, 1, 10, 'composter')
    h.fill(7, 4, 10, 11, 4, 10, 'dark_oak_fence')
    h.lamps((0, 5, 4), (0, 9, 4))
    h.fill(3, 6, 3, 5, 7, 4, 'hay_block')
    h.fill(8, 6, 3, 11, 6, 5, 'barrel[facing=up]')
    h.put(6, 6, 8, 'chest[facing=north]')
    h.bed(8, 5, 9, 'east', 'green')
    h.bed(3, 10, 3, 'east', 'brown')
    h.table(8, 3, 10, 3, 10)
    h.lamps((1, 6, 5), (2, 7, 5))
    return h.done()


@plan
def lodging(c):
    h = House(c, 'jetty_lodging', 4, 'a lodging house: a room to a bay, a bed and a hook in each, and the landlady’s parlour by the stair', mode='all', roof='gable_z', door_x=11,
              plaster='light_gray_terracotta', front={('N', 0): ('win', 'win', 'door')})
    h.frame()
    h.table(3, 4, 6, 5, 0, 'spruce_planks')
    h.seats(0, [(3, 3, 'south'), (5, 3, 'south'), (3, 6, 'north'), (6, 6, 'north')])
    h.shelves(9, 2, 12, 2, 0, 2)
    h.put(11, 1, 8, 'barrel[facing=up]')
    h.rug(3, 8, 9, 10, 0, 'gray')
    h.lamps((0, 6, 5))
    for s in (1, 2, 3):
        y = STOREY * s
        for z in (3, 6, 9):
            h.bed(8, y, z, 'east', ['red', 'blue', 'green'][(s + z) % 3])
        h.put(7, y + 1, 3, 'barrel[facing=up]')
        h.fill(6, y + 1, 4, 11, y + 2, 4, 'dark_oak_planks')
        h.fill(6, y + 1, 7, 11, y + 2, 7, 'dark_oak_planks')
        h.put(7, y + 1, 4, 'air')
        h.put(7, y + 2, 4, 'air')
        h.put(7, y + 1, 7, 'air')
        h.put(7, y + 2, 7, 'air')
        h.lamps((s + 1, 6, 6))
    return h.done()


@plan
def warehouse(c):
    h = House(c, 'jetty_warehouse', 3, 'a quayside warehouse: three floors of goods behind a loading door, and nobody who ever came back for the lot', mode='none', roof='gable_z',
              door_x=7, plaster='terracotta', front={('N', 0): ('arch', 'door', 'arch'), ('N', 1): ('win', 'win', 'win'), ('N', 2): ('arch', 'win', 'arch')})
    h.frame()
    for z in (3, 5, 8):
        h.fill(3, 1, z, 6, 2, z, 'barrel[facing=up]')
        h.fill(9, 1, z, 12, 2, z, 'hay_block' if z != 5 else 'barrel[facing=up]')
    h.put(8, 1, 10, 'chest[facing=north]')
    h.lamps((0, 8, 5))
    for z in (3, 6, 9):
        h.fill(3, 6, z, 6, 7, z, 'barrel[facing=up]')
        h.fill(9, 6, z, 12, 6, z, 'white_wool')
    h.put(8, 6, 4, 'chest[facing=north]')
    h.lamps((1, 8, 6))
    return h.done()


@plan
def customs(c):
    h = House(c, 'jetty_customs', 3, 'the customs house: scales on the long table, a book of duties and a stamp that came down on everything', mode='all', roof='hip', door_x=7,
              plaster='smooth_quartz', roof_block='stone_brick')
    h.frame()
    h.counter(3, 5, 6, 5, 0)
    h.counter(8, 5, 11, 5, 0)
    h.put(5, 3, 5, 'grindstone[face=floor,facing=north]')
    h.put(9, 3, 5, 'lectern[facing=south]')
    h.shelves(2, 2, 12, 2, 0, 3)
    h.barrels(0, [(3, 9), (4, 9), (3, 10), (10, 9), (11, 9)])
    h.rug(5, 8, 9, 10, 0, 'red')
    h.lamps((0, 7, 4), (0, 5, 8))
    h.table(4, 4, 10, 4, 5, 'dark_oak_slab[type=bottom]')
    h.seats(5, [(5, 3, 'south'), (8, 3, 'south')])
    h.shelves(10, 2, 12, 2, 5, 2)
    h.put(10, 6, 8, 'chest[facing=west]')
    h.bed(3, 10, 4, 'east', 'gray')
    h.lamps((1, 7, 6), (2, 7, 6))
    return h.done()


@plan
def chapel(c):
    h = House(c, 'jetty_chapel', 3, 'a guild chapel, one nave deep and open to the roof, with a bell that rings on the hour and a loft over the door', mode='all', roof='gable_z',
              door_x=7, plaster='calcite', roof_block='stone_brick', glass='red_stained_glass_pane', front={('N', 0): ('win', 'door', 'win')})
    h.frame()
    for z in (4, 6, 8, 10):
        h.put(4, 1, z, 'spruce_stairs[facing=east,half=bottom]')
        h.put(10, 1, z, 'spruce_stairs[facing=west,half=bottom]')
    h.rug(6, 3, 8, 11, 0, 'red')
    h.fill(5, 1, 12, 9, 1, 12, 'smooth_stone_slab[type=bottom]')
    h.put(7, 2, 12, 'lectern[facing=north]')
    h.lamps((0, 5, 5), (0, 9, 5), (0, 7, 10))
    h.table(5, 3, 9, 3, 5, 'spruce_slab[type=bottom]')
    h.put(7, 6, 10, 'bell[facing=north,attachment=floor]')
    h.lamps((1, 7, 6))
    return h.done()


def build_all(c):
    return [p(c) for p in PLANS]


def bridge_ok():
    """The plans of four storeys or fewer that are not the warehouse or the customs house, which the houses on the bridge are chosen from."""
    return [p.__name__ for p in PLANS if p.__name__ not in ('warehouse', 'customs', 'chapel', 'merchant')]
