"""The harbour town of The Library (D11), the quay before it and the two ships that lie there.

Everything in this town belongs to the library, and whoever built it had a very large desk: every block of the town is something that lies on one. A label on its string, a book left
standing, a bottle that fell over, a pot of glue, a candle nobody dares to light. Round each stand the white houses of the people who work in it, with blue shutters, awnings and flat
roofs to walk over.

A block is 48 by 48 with a street of eight on every side and may be turned any way, so it has four fronts and no back.
"""

import math

from craft import BACK, DIRS, LEFT, RIGHT
from places_library_rooms import ASH, BALE, CARVED, CUT, FIGURED, HOLE, N4, N8, OPEN, PIER, ROLL, SAND, SHUT, TAU, TILE, WHITE, Room, half, spin

SIDE = {'n': 'north', 'e': 'east', 's': 'south', 'w': 'west'}
SKY, SEA, INK = 'light_blue_wool', 'cyan_wool', 'blue_wool'


class Street(Room):
    """The mason's kit with what a street of this town is made of."""

    # a house

    def house(self, x0, z0, x1, z1, floors=2, y=0, high=5, wall=WHITE, base=ASH, sides='nesw', kinds=('work', 'home'), shut='warped', cloth=(SKY, 'white_wool'), plan=None, roof=True,
              floor='birch_planks', way_up=True):
        """A white house with a flat roof: a ground floor of ashlar on a plinth, plaster over it, a course at every floor, a cornice and a low wall round the roof. sides are the sides that look
        at something (n, e, s, w). They get doors, shops, windows with shutters and balconies, either by chance or as plan says, {'n': 'win door shop', 'n1': 'win balcony'}, from left to
        right for somebody who looks at them, with a number for the floor. kinds is what the floors are used for from the ground up. A stair inside leads from floor to floor and out on the roof."""
        plan, top = plan or {}, y + floors * high
        inner = (x0 + 1, z0 + 1, x1 - 1, z1 - 1)
        self.fill(x0, y, z0, x1, y, z1, floor if y else SAND)
        for s in range(floors):
            f = y + s * high
            self.air(x0, f + 1, z0, x1, f + high - 1, z1).ring(x0, f + 1, z0, x1, f + high, z1, base if s == 0 and y == 0 else wall)
            self.fill(x0 + 1, f, z0 + 1, x1 - 1, f, z1 - 1, (SAND, CUT)[s % 2] if s == 0 and y == 0 else floor)
        self.fill(x0, top, z0, x1, top, z1, SAND).fill(x0 + 1, top, z0 + 1, x1 - 1, top, z1 - 1, [CUT, SAND, SAND])
        for x in (x0, x1):
            for z in (z0, z1):
                self.fill(x, y + 1, z, x, top - 1, z, PIER if wall == WHITE else WHITE)
        # the courses
        for letter in sides:
            out = SIDE[letter]
            for x, z in self.along(x0, z0, x1, z1, out, 1, 1):
                if y == 0:
                    self.soft(x, 1, z, 'smooth_sandstone_slab[type=bottom]')
                for s in range(1, floors):
                    self.soft(x, y + s * high, z, 'smooth_quartz_slab[type=top]')
                self.soft(x, top, z, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[out])
        # the stair: along one long wall on even floors and back along the other on odd ones
        long_ = 'x' if x1 - x0 >= z1 - z0 else 'z'
        keep, flights = set(), []
        run = (x1 - x0 if long_ == 'x' else z1 - z0) - 1
        if way_up and (floors > 1 or roof):
            for s in range(floors if roof else floors - 1):
                if run >= high + 2 and min(x1 - x0, z1 - z0) >= 6:
                    if long_ == 'x':
                        flights.append((s, (x0 + 1, z0 + 1, 'east') if s % 2 == 0 else (x1 - 1, z1 - 1, 'west')))
                    else:
                        flights.append((s, (x1 - 1, z0 + 1, 'south') if s % 2 == 0 else (x0 + 1, z1 - 1, 'north')))
                else:
                    flights.append((s, None))
        for s, at in flights:
            f = y + s * high
            if at:
                for i in range(-1, high + 2):
                    dx, dz = self.way(at[2], i)
                    keep.add((at[0] + dx, f + 1, at[1] + dz))
                    keep.add((at[0] + dx, f + 1 + high, at[1] + dz))
            else:
                keep.add((x0 + 1, f + 1, z0 + 1))
                keep.add((x0 + 1, f + 1 + high, z0 + 1))
        # what the fronts show
        for letter in sides:
            out = SIDE[letter]
            line = self.along(x0, z0, x1, z1, out, 0, 0)
            n = max(1, round((len(line) - 2) / 4.6))
            at = [round((len(line) - 1) * (i + 0.5) / n) for i in range(n)]
            for s in range(floors):
                f = y + s * high
                said = plan.get(letter + str(s), plan.get(letter, '') if s == 0 else plan.get(letter + '+', '')).split()
                last = ''
                for i, j in enumerate(at):
                    x, z = line[j]
                    what = said[i % len(said)] if said else self.guess(s == 0 and y == 0, i, n, last, letter)
                    inside = self.way(out, -1)
                    if what in ('door', 'arch', 'shop', 'balcony', 'loggia') and (x + inside[0], f + 1, z + inside[1]) in keep:
                        what = 'win'
                    self.bay(x, f, z, out, what, high, shut, cloth, keep)
                    last = what
        for s, at in flights:
            f = y + s * high
            if at:
                self.flight(at[0], f + 1, at[1], at[2], high, 1, 'birch_stairs', head=3)
            else:
                self.ladder(x0 + 1, z0 + 1, f + 1, f + high, 'east')
        for s in range(floors):
            self.furnish(*inner, y + s * high + 1, kinds[min(s, len(kinds) - 1)], high - 1, keep)
        for s, at in flights:
            if at:  # nobody has to climb over a shelf to get to the first step
                dx, dz = {'east': (0, 1), 'west': (0, -1), 'south': (-1, 0), 'north': (1, 0)}[at[2]]
                x, f, z = at[0] + dx, y + s * high + 1, at[1] + dz
                if (self.get(x, f, z) or '').endswith('_bed'):
                    for i, j in DIRS.values():
                        if (self.get(x + i, f, z + j) or '').endswith('_bed'):
                            self.air(x + i, f, z + j, x + i, f, z + j)
                self.air(x, f, z, x, f + 2, z)
        if roof:
            self.ring(x0, top + 1, z0, x1, top + 1, z1, WHITE)
            for x in (x0, x1):
                for z in (z0, z1):
                    self.set(x, top + 1, z, CARVED)
        return self

    def along(self, x0, z0, x1, z1, out, off=0, over=0):
        """The cells of one side of a house from left to right for somebody who looks at it, off blocks before the wall and over blocks longer at both ends."""
        if out == 'north':
            return [(x, z0 - off) for x in range(x1 + over, x0 - over - 1, -1)]
        if out == 'south':
            return [(x, z1 + off) for x in range(x0 - over, x1 + over + 1)]
        if out == 'east':
            return [(x1 + off, z) for z in range(z1 + over, z0 - over - 1, -1)]
        return [(x0 - off, z) for z in range(z0 - over, z1 + over + 1)]

    def guess(self, ground, i, n, last, letter):
        t = self.rng.random()
        if ground:
            if i == (len(letter) + ord(letter)) % n:
                return 'door'
            return 'shop' if t < 0.3 and last != 'shop' else 'bench' if t < 0.5 else 'green' if t < 0.62 else 'cat' if t < 0.72 else 'win'
        return 'balcony' if t < 0.25 and last != 'balcony' else 'slit' if t < 0.4 else 'box' if t < 0.65 else 'win'

    def bay(self, x, f, z, out, what, high=5, shut='warped', cloth=(SKY, 'white_wool'), keep=None):
        """One thing in a front. x, z is the cell of the wall in its middle and f the floor behind it."""
        keep = keep if keep is not None else set()
        into, ground = BACK[out], f == 0

        def at(a, b):
            dx, dz = self.way(out, a, b)
            return x + dx, z + dz

        def put(a, b, y, block):
            px, pz = at(a, b)
            self.set(px, y, pz, block)

        def shutter(b, y0, y1):
            for y in range(y0, y1 + 1):
                put(1, b, y, '%s_trapdoor[facing=%s,half=bottom,open=true]' % (shut, out))

        if what in ('win', 'box', 'bench', 'green', 'cat'):
            for b in (0, 1):
                for y in (f + 2, f + 3):
                    put(0, b, y, 'glass')
                put(1, b, f + 1, 'smooth_quartz_slab[type=top]' if what != 'box' else 'grass_block')
                if what == 'box':
                    px, pz = at(1, b)
                    self.set(px, f + 2, pz, self.rng.choice(('red_tulip', 'pink_tulip', 'fern', 'azure_bluet', 'cornflower')))
                    put(2, b, f + 1, '%s_trapdoor[facing=%s,half=top,open=true]' % (shut, out))
            shutter(-1, f + 2, f + 3)
            shutter(2, f + 2, f + 3)
            if what == 'bench':
                for b in (-1, 0, 1, 2):
                    put(1, b, 1, 'birch_stairs[facing=%s,half=bottom]' % into)
            elif what == 'green':
                for b in (-1, 2):
                    put(1, b, 0, 'grass_block')
                    put(1, b, 1, 'grass_block')
                    for y in range(2, self.rng.randint(4, 8)):
                        put(1, b, y, 'azalea_leaves[persistent=true]')
                for b in (0, 1):
                    put(1, b, 1, 'grass_block')
                    px, pz = at(1, b)
                    self.grow(px, 2, pz, self.rng.choice(('azalea', 'fern', 'flowering_azalea')))
            elif what == 'cat':
                put(0, -1 if self.rng.random() < 0.5 else 2, 1, '%s_trapdoor[facing=%s,half=top,open=true]' % (shut, out))
                put(1, 0, 1, 'smooth_quartz_slab[type=top]')
                put(1, 1, 1, 'smooth_quartz_slab[type=top]')
        elif what == 'slit':
            for y in range(f + 1, f + high - 1):
                put(0, 0, y, 'glass')
            shutter(-1, f + 1, f + high - 2)
            shutter(1, f + 1, f + high - 2)
        elif what == 'door':
            px, pz = at(0, 0)
            self.door(px, f + 1, pz, out, shut + '_door')
            put(0, 0, f + 3, 'glass')
            put(1, 0, f + 1, 'air')
            for b in (-1, 0, 1):
                put(1, b, f + 4, TILE + '_stairs[facing=%s,half=bottom]' % into)
            put(1, 1, f + 2, 'birch_wall_sign[facing=%s]' % out)
            px, pz = at(1, -1)
            if ground:
                self.set(px, 1, pz, 'grass_block').grow(px, 2, pz, self.rng.choice(('azalea', 'large_fern', 'flowering_azalea')))
            for a in (-1, -2):
                keep.add((at(a, 0)[0], f + 1, at(a, 0)[1]))
        elif what in ('arch', 'shop'):
            for b in (-1, 0, 1):
                for y in range(f + 1, f + 4):
                    put(0, b, y, 'air')
                for a in (-1, -2) if what == 'arch' or b == 1 else (-1,):
                    keep.add((at(a, b)[0], f + 1, at(a, b)[1]))
                put(1, b, f + 1, 'air')
            for b in (-1, 1):
                put(0, b, f + 3, 'smooth_quartz_stairs[facing=%s,half=top]' % (RIGHT[out] if b > 0 else LEFT[out]))
            if what == 'shop':
                for b in (-1, 0):
                    put(0, b, f + 1, HOLE)
                    px, pz = at(0, b)
                    self.set(px, f + 2, pz, self.rng.choice((OPEN, SHUT % 3, 'decorated_pot', 'potted_fern', 'potted_azalea_bush', OPEN)))
                self.awning(x, f + 4, z, out, 5, cloth)
        elif what in ('balcony', 'loggia'):
            wide = (-1, 0, 1)
            for b in wide if what == 'loggia' else (0,):
                for y in range(f + 1, f + 4):
                    put(0, b, y, 'air')
                keep.add((at(-1, b)[0], f + 1, at(-1, b)[1]))
            if what == 'balcony':
                shutter(-1, f + 1, f + 3)
                shutter(1, f + 1, f + 3)
            for b in (-2, -1, 0, 1, 2):
                for a in (1, 2):
                    put(a, b, f, 'smooth_quartz' if a == 1 else 'smooth_quartz_slab[type=top]')
                put(2, b, f + 1, shut + '_fence')
            for b in (-2, 2):
                put(1, b, f + 1, shut + '_fence')
            px, pz = at(1, -1 if what == 'loggia' else 2)
            if what == 'loggia':
                self.set(px, f + 1, pz, 'birch_stairs[facing=%s,half=bottom]' % LEFT[out])
        elif what == 'round':
            for a, b in ((0, 1), (0, 2), (0, 3), (-1, 2), (1, 2), (-1, 1), (1, 1), (-1, 3), (1, 3)):
                put(0, a, f + b, 'glass')
            for a, b in ((-1, 1), (1, 1), (-1, 3), (1, 3)):
                put(0, a, f + b, WHITE)
        elif what == 'plate':
            put(1, 0, f + 2, 'birch_wall_sign[facing=%s]' % out)
        return self

    def awning(self, x, y, z, out, w, cloth=(SKY, 'white_wool'), deep=2):
        """Striped cloth over a shop. x, z is the wall behind its middle."""
        for i in range(w):
            for d in range(1, deep + 1):
                dx, dz = self.way(out, d, i - w // 2)
                self.set(x + dx, y - (d > 1), z + dz, cloth[i % len(cloth)])
        return self

    # inside

    def furnish(self, x0, z0, x1, z1, y, kind, high=4, keep=()):
        """Puts into a room what belongs there: things along the walls where there is a wall, something in the middle when there is space, and a lantern under the ceiling."""
        free = lambda x, z: self.empty(x, y, z) and (x, y, z) not in keep  # noqa: E731
        line = [(x, z0, 'south') for x in range(x0, x1 + 1)] + [(x1, z, 'west') for z in range(z0 + 1, z1 + 1)] + [(x, z1, 'north') for x in range(x1 - 1, x0 - 1, -1)] + [
            (x0, z, 'east') for z in range(z1 - 1, z0, -1)]
        n = 0
        while n < len(line):
            x, z, way = line[n]
            n += 1
            bx, bz = x + self.way(way, -1)[0], z + self.way(way, -1)[1]
            if not free(x, z) or self.empty(bx, y, bz):
                continue
            blind = not self.empty(bx, y + 1, bz) and 'glass' not in (self.get(bx, y + 1, bz) or '')
            t = self.rng.random()
            if kind == 'store':
                for j in range(self.rng.choice((2, 3, 3)) if blind else 1):
                    self.set(x, y + j, z, HOLE if n % 3 == 0 else self.roll())
            elif kind == 'read':
                if blind and t < 0.7:
                    self.fill(x, y, z, x, y + min(2, high - 2), z, HOLE).set(x, y + 1, z, self.roll())
                elif t < 0.8:
                    self.set(x, y, z, 'birch_slab[type=top]').set(x, y + 1, z, self.rng.choice((OPEN, SHUT % 2, 'potted_fern')))
            elif kind == 'home':
                if n < len(line) and t < 0.22 and line[n][2] == way and free(line[n][0], line[n][1]):
                    turn = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(line[n][0] - x, line[n][1] - z)]
                    self.bed(x, y, z, turn, self.rng.choice(('white', 'light_blue', 'cyan')))
                    n += 1
                elif t < 0.45:
                    self.set(x, y, z, 'barrel[facing=up]').set(x, y + 1, z, self.rng.choice(('potted_fern', 'flower_pot', SHUT % 1)))
                elif t < 0.6 and blind:
                    self.set(x, y, z, HOLE).set(x, y + 1, z, 'decorated_pot')
                elif t < 0.7:
                    self.chair(x, y, z, way, 'birch_stairs')
            elif kind == 'work':
                if t < 0.45:
                    self.set(x, y, z, 'birch_slab[type=top]').set(x, y + 1, z, self.rng.choice((OPEN, OPEN, SHUT % 3, 'decorated_pot', 'potted_fern')))
                elif t < 0.6 and blind:
                    self.set(x, y, z, HOLE).set(x, y + 1, z, self.roll())
                elif t < 0.7:
                    self.set(x, y, z, self.rng.choice(('loom[facing=%s]' % way, 'cartography_table', 'barrel[facing=up]', 'crafting_table', 'composter')))
            elif kind == 'food':
                self.set(x, y, z, self.rng.choice(('barrel[facing=up]', 'birch_planks', 'birch_planks', 'composter', 'water_cauldron[level=3]')))
                if self.get(x, y, z) == 'birch_planks':
                    self.set(x, y + 1, z, self.rng.choice(('decorated_pot', 'flower_pot', 'potted_red_mushroom', SHUT % 2)))
        w, d = x1 - x0 + 1, z1 - z0 + 1
        if kind != 'bare' and w >= 6 and d >= 6:
            tx, tz = x0 + w // 2 - 1, z0 + d // 2 - 1
            cells = [(tx + i, tz + j) for i in range(2) for j in range(2 if d > 7 and w > 7 else 1)]
            if all(free(a, b) and free(a, b - 1) and free(a, b + 1) for a, b in cells):
                for a, b in cells:
                    self.set(a, y, b, 'birch_slab[type=top]' if kind != 'store' else BALE)
                    self.work(a, y + 1, b, 0.6)
                if kind != 'store':
                    self.chair(tx, y, tz - 1, 'south', 'birch_stairs').chair(tx + 1, y, cells[-1][1] + 1, 'north', 'birch_stairs')
        for cx in ([x0 + w // 2] if w < 11 else [x0 + w // 4, x1 - w // 4]):
            for cz in ([z0 + d // 2] if d < 11 else [z0 + d // 4, z1 - d // 4]):
                if self.empty(cx, y + high - 1, cz) and not self.empty(cx, y + high, cz) and (cx, y + high, cz) not in keep:
                    self.set(cx, y + high - 1, cz, 'lantern[hanging=true]')
        return self

    def chest(self, x, y, z, facing='south', kind='chest'):
        """A chest somebody can get to: what stood before it is moved away."""
        for i in (1, 2):
            dx, dz = self.way(facing, i)
            if not self.empty(x + dx, y - 1, z + dz):
                self.air(x + dx, y, z + dz, x + dx, y + 1, z + dz)
        return self.air(x, y, z, x, y + 1, z).loot(x, y, z, facing, kind=kind)

    # on the roofs and in the streets

    def terrace(self, x0, z0, x1, z1, y, things='pots bench line'):
        """What people keep on a flat roof. y is where they stand and the box is the free floor."""
        for what in things.split():
            for _ in range(12):
                x, z = self.rng.randint(x0, x1), self.rng.randint(z0, z1)
                if what == 'pots':
                    edge = [(a, b) for a in range(x0, x1 + 1) for b in range(z0, z1 + 1) if a in (x0, x1) or b in (z0, z1)]
                    for a, b in edge:
                        if self.empty(a, y, b) and not self.empty(a, y - 1, b) and self.rng.random() < 0.2:
                            self.set(a, y, b, self.rng.choice(('potted_fern', 'potted_azalea_bush', 'decorated_pot', 'potted_flowering_azalea_bush')))
                    break
                if what == 'bench' and all(self.empty(x + i, y, z) and not self.empty(x + i, y - 1, z) for i in range(3)) and x + 2 <= x1:
                    self.bench(x, y, z, 'south', 3, 'birch_stairs') if z == z0 else self.bench(x + 2, y, z, 'north', 3, 'birch_stairs')
                    break
                if what == 'shade' and x + 2 <= x1 and z + 2 <= z1 and all(self.empty(x + i, y, z + j) and not self.empty(x + i, y - 1, z + j) for i in range(3) for j in range(3)):
                    for i in (0, 2):
                        for j in (0, 2):
                            self.fill(x + i, y, z + j, x + i, y + 2, z + j, 'birch_fence')
                    for i in range(-1, 4):
                        for j in range(-1, 4):
                            self.soft(x + i, y + 3, z + j, 'white_wool' if (i + j) % 2 else SKY)
                    self.set(x + 1, y, z + 1, 'birch_slab[type=top]').set(x + 1, y + 1, z + 1, OPEN).set(x + 1, y, z, 'birch_stairs[facing=north,half=bottom]')
                    break
                if what == 'line' and x1 - x0 > 4:
                    self.washing((x0, z), (x1, z), y)
                    break
        return self

    def washing(self, a, b, y, posts=True):
        """A line with washing on it between two spots (x, z), as high as a hand reaches over y."""
        (x0, z0), (x1, z1) = a, b
        n = max(abs(x1 - x0), abs(z1 - z0))
        axis = 'x' if abs(x1 - x0) > abs(z1 - z0) else 'z'
        for i in range(n + 1):
            x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n)
            if posts and i in (0, n):
                self.fill(x, y, z, x, y + 3, z, 'birch_fence')
                continue
            self.soft(x, y + 3, z, 'iron_chain[axis=%s]' % axis)
            if i % 3 != 1 and self.rng.random() < 0.8 and self.empty(x, y + 2, z):
                cloth = ('white_wool', SKY, 'white_wool', SEA, 'white_wool')[(i // 3) % 5]
                self.set(x, y + 2, z, cloth)
                if i % 6 < 3 and self.empty(x, y + 1, z):
                    self.set(x, y + 1, z, cloth)
        return self

    def well(self, x, z):
        """A well with a roof of tiles and a bucket."""
        for a, b in N8:
            self.set(x + a, 0, z + b, CUT).set(x + a, 1, z + b, CUT if a and b else 'smooth_sandstone_slab[type=double]')
        self.set(x, 0, z, 'water').set(x, 1, z, 'water')
        for a in (-1, 1):
            self.fill(x + a, 2, z, x + a, 3, z, 'birch_fence')
        self.fill(x - 1, 4, z, x + 1, 4, z, TILE).fill(x - 1, 4, z - 1, x + 1, 4, z - 1, TILE + '_stairs[facing=south,half=bottom]').fill(x - 1, 4, z + 1, x + 1, 4, z + 1, TILE + '_stairs[facing=north,half=bottom]')
        return self.set(x, 3, z, 'iron_chain[axis=y]')

    def tub(self, x, y, z, what='tree', leaf='azalea_leaves', h=3, r=1.8):
        """A small tree in a wooden tub, or a plant."""
        self.set(x, y, z, 'grass_block')
        for way, (a, b) in DIRS.items():
            self.soft(x + a, y, z + b, 'warped_trapdoor[facing=%s,half=bottom,open=true]' % way)
        if what != 'tree':
            return self.grow(x, y + 1, z, what)
        self.fill(x, y + 1, z, x, y + h, z, 'jungle_fence')
        for i in range(-3, 4):
            for j in range(-2, 3):
                for m in range(-3, 4):
                    if math.sqrt(i * i + (j * 1.2) ** 2 + m * m) <= r:
                        self.soft(x + i, y + h + 1 + j, z + m, leaf + '[persistent=true]')
        return self

    def lamp_at(self, x, y, z, out):
        """A lantern on an arm. x, z is the wall it is on."""
        dx, dz = DIRS[out]
        return self.set(x + dx, y, z + dz, 'jungle_fence').set(x + dx, y - 1, z + dz, 'lantern[hanging=true]')

    def edge(self, every=6):
        """What stands about in the four streets: lamps, benches, plants and barrels along the kerb, wherever there is a wall behind them and no door."""
        for out, spot in (('north', lambda i: (i, 1)), ('south', lambda i: (47 - i, 46)), ('west', lambda i: (1, 47 - i)), ('east', lambda i: (46, i))):
            i, n = self.rng.randint(3, 6), 0
            while i < 45:
                x, z = spot(i)
                dx, dz = DIRS[BACK[out]]
                wall = next((d for d in range(1, 7) if not self.empty(x + dx * d, 2, z + dz * d)), 0)
                rx, rz = DIRS[RIGHT[out]]
                clear = all(self.empty(x + rx * j, y, z + rz * j) for j in (-1, 0, 1) for y in (1, 2, 3, 4))
                shut_ = wall and not any(self.empty(x + dx * d + rx * j, 1, z + dz * d + rz * j) and self.empty(x + dx * d + rx * j, 2, z + dz * d + rz * j) or '_door' in self.state(
                    x + dx * d + rx * j, 1, z + dz * d + rz * j).replace('trap', '') for j in (-1, 0, 1) for d in (max(2, wall),))
                if clear and shut_:
                    what = ('lamp', 'bench', 'plant', 'barrel')[n % 4] if n else 'lamp'
                    n += 1
                    if what == 'lamp':
                        self.fill(x, 1, z, x, 3, z, 'jungle_fence').set(x, 1, z, CUT).set(x, 4, z, 'lantern')
                    elif what == 'bench':
                        for j in (-1, 0, 1):
                            self.set(x + rx * j, 1, z + rz * j, 'birch_stairs[facing=%s,half=bottom]' % BACK[out])
                    elif what == 'plant':
                        self.tub(x, 1, z, self.rng.choice(('azalea', 'flowering_azalea', 'large_fern')))
                    else:
                        self.set(x, 1, z, 'barrel[facing=up]').set(x, 2, z, self.rng.choice(('potted_fern', 'decorated_pot', 'potted_azalea_bush'))).set(x + rx, 1, z + rz, 'barrel[facing=%s]' % out)
                i += self.rng.randint(every - 1, every + 2)
        return self

    def settle(self):
        """Puts everything where it holds, takes away half beds and the empty air over the highest thing."""
        for x, y, z in [at for at in self.b.grid if '_bed[' in self.state(*at)]:
            bed = self.state(x, y, z)
            dx, dz = self.way(bed.split('facing=')[1].split(',')[0].rstrip(']'), 1 if 'part=foot' in bed else -1)
            if self.state(x + dx, y, z + dz).split('[')[0] != bed.split('[')[0]:
                self.set(x, y, z, 'air')
        super().settle()
        grid, (wide, _, deep) = self.b.grid, self.b.size
        top = max(y for (_, y, _), role in grid.items() if role != 'air')
        for at in [at for at in grid if at[1] > top]:
            del grid[at]
        self.b.size = self.size = (wide, top + 1, deep)
        return self

    def pave(self, field=None):
        """The ground of the whole block: a kerb round it and a way of slabs along its four fronts."""
        for x in range(48):
            for z in range(48):
                d = min(x, z, 47 - x, 47 - z)
                self.set(x, 0, z, CUT if d == 0 else field(x, z) if field and d > 2 else SAND if (x + z) % 3 else CUT)
        return self

    def limb(self, points, r0, r1, block):
        """Something long and round through some points that gets thinner or thicker on the way."""
        n = len(points) - 1
        for i in range(n):
            p, q = points[i], points[i + 1]
            m = max(2, int(max(abs(q[j] - p[j]) for j in range(3)) * 2))
            for s in range(m + 1):
                t = s / m
                r, at = r0 + (r1 - r0) * (i + t) / n, [p[j] + (q[j] - p[j]) * t for j in range(3)]
                self.ball(*at, r, block) if r > 0.6 else self.set(*at, block)
        return self

    def sag(self, a, b, drop, n=12):
        """Points on a rope that hangs between two."""
        return [tuple(a[j] + (b[j] - a[j]) * i / n - (drop * 4 * (i / n) * (1 - i / n) if j == 1 else 0) for j in range(3)) for i in range(n + 1)]


# 1. The label makers

def label_house(c):
    """The label makers live in a label. It stands on its edge as high as a tower, ruled in blue, and the string through its hole goes down to a spool on one roof and is tied round the dove
    tower on another, so you can walk up the string."""
    k = Street(c.build('library_town_01', (48, 36, 48), 'the label makers live and work in a label on a string. It is the largest one they ever made and it has no scroll yet')).pave()
    X0, X1, Z0, Z1, HX, HY = 6, 41, 20, 27, 23.5, 28
    k.house(X0, Z0, X1, Z1, 4, high=6, kinds=('work', 'work', 'store', 'read'), roof=False,
            plan={'n0': 'arch shop win arch win shop arch', 's0': 'arch win shop arch shop win arch', 'n1': 'win box win - box win win', 'n2': 'slit win - - - win slit', 'n3': 'win box - - - win box',
                  's1': 'box win box - win box win', 's2': 'win slit - - - slit win', 's3': 'box win - - - box win', 'e+': 'balcony', 'w+': 'balcony'})
    # ruled lines, and the top with its corners cut off and a hole in it
    for z in (Z0, Z1):
        out = -1 if z == Z0 else 1
        for y in (6, 12, 18, 24):
            k.fill(X0 + 1, y, z + out, X1 - 1, y, z + out, 'air').fill(X0 + 1, y, z, X1 - 1, y, z, 'light_blue_concrete')
    k.fill(X0 - 1, 24, Z0 - 1, X1 + 1, 25, Z1 + 1, 'air').fill(X0, 24, Z0, X1, 24, Z1, 'birch_planks')
    for y in range(24, 34):
        cut = max(0, y - 25)
        for x in range(X0 + cut, X1 - cut + 1):
            d = math.hypot(x - HX, y - HY)
            for z in range(Z0, Z1 + 1):
                if d <= 3.1:
                    k.set(x, y, z, 'air')
                elif d <= 4.4:
                    k.set(x, y, z, 'blue_concrete' if z in (Z0, Z1) else WHITE)
                elif z in (Z0, Z1) or y == 33:
                    k.set(x, y, z, WHITE)
                elif x in (X0 + cut, X1 - cut) or x in (X0 + cut + 1, X1 - cut - 1) and y > 25:
                    k.set(x, y, z, 'smooth_quartz_stairs[facing=%s,half=bottom]' % ('east' if x < HX else 'west') if x in (X0 + cut, X1 - cut) and y > 25 else WHITE)
                elif y > 24:
                    k.set(x, y, z, 'air' if y < 32 or abs(x - HX) > 5 else WHITE)
    # two rooms under the slopes, with a way out into the hole
    k.flight(X0 + 9, 19, Z1 - 1, 'west', 6, 1, 'birch_stairs', head=3)
    for side, way in ((-1, 'east'), (1, 'west')):
        a = lambda n: round(HX + side * n + (0.5 if side < 0 else -0.5))  # noqa: E731
        k.fill(a(6), 25, 23, a(6), 25, 24, 'birch_stairs[facing=%s]' % way).fill(a(5), 25, 23, a(4), 26, 24, WHITE).fill(a(5), 26, 23, a(5), 26, 24, 'birch_stairs[facing=%s]' % way)
        k.air(a(6), 26, 23, a(6), 29, 24).air(a(5), 27, 23, a(3), 29, 24)
        for z in (Z0, Z1):
            for x in (a(9), a(13)):
                k.fill(x, 27, z, x, 29, z, 'glass')
        k.furnish(min(a(15), a(7)), Z0 + 1, max(a(15), a(7)), Z1 - 1, 25, 'store' if side < 0 else 'read', 4)
    # on the label is a label
    card = ['....b....', '...bbb...', '..bb.bb..', '.bbb.bbb.', '.bbbbbbb.', '.bbbbbbb.', '.b.....b.', '.bbbbbbb.', '.b...bbb.', '.bbbbbbb.']
    for z, way in ((Z0, 'north'), (Z1, 'south')):
        k.picture(HX + (4 if way == 'north' else -4) + 0.5, 12, z, way, card, {'b': 'blue_concrete'})

    # the houses round it
    k.house(29, 3, 44, 13, 2, kinds=('work', 'store'), cloth=(INK, 'white_wool'))
    k.house(3, 3, 16, 13, 3, kinds=('food', 'home', 'home'))
    k.house(3, 34, 17, 44, 2, kinds=('work', 'home'), wall='smooth_sandstone')
    k.house(31, 34, 44, 44, 3, kinds=('store', 'home', 'work'), cloth=(SEA, 'white_wool'))
    # the spool on the first roof
    CX, CY, CZ = 36.5, 17, 8
    for x in range(30, 44):
        for y in range(11, 25):
            for z in range(3, 14):
                r = math.hypot(x - CX, y - CY)
                if z in (3, 4, 10, 11) and r <= 6.2:
                    k.set(x, y, z, 'stripped_jungle_wood' if r > 5 or r < 2.2 else 'jungle_planks')
                elif 4 < z < 10 and 2.6 < r <= 4.6:
                    k.set(x, y, z, 'brown_wool' if (y + z) % 3 else 'brown_terracotta')
                elif 4 < z < 10 and r <= 2.6:
                    k.set(x, y, z, 'air')
    k.air(36, 15, 10, 37, 17, 11).fill(35, 14, 5, 38, 14, 11, 'jungle_planks').set(38, 15, 5, 'barrel[facing=up]').set(38, 16, 5, 'lantern').ladder(36, 12, 11, 14, 'south')
    k.fill(36, 15, 7, 36, 21, 7, 'stripped_jungle_log[axis=y]').air(36, 15, 6, 36, 23, 6).ladder(36, 6, 15, 21, 'north')
    k.terrace(30, 4, 43, 12, 11, 'pots').terrace(4, 4, 15, 12, 16, 'pots line shade').terrace(32, 35, 43, 43, 16, 'pots line shade').terrace(11, 35, 16, 43, 11, 'pots bench')
    # the dove tower on the third
    k.house(4, 37, 9, 42, 1, y=10, high=8, kinds=('bare',), way_up=False, plan={'n': 'round', 'e': 'round', 's': 'round', 'w': 'round'})
    k.air(9, 11, 39, 10, 13, 39).ladder(5, 38, 11, 18, 'east')
    # the string
    rope = ['brown_wool', 'brown_wool', 'brown_terracotta']
    k.limb([(HX, HY - 2, 23.5), (HX, HY - 2, 19)] + k.sag((HX, HY - 2, 18), (36.5, 21.4, 8.5), 2.5)[1:], 1.2, 1.2, rope)
    k.limb([(HX, HY - 2, 23.5), (HX, HY - 2, 28)] + k.sag((HX, HY - 2, 29), (10.5, 15.5, 38.5), 2.5)[1:], 1.2, 1.2, rope)
    for y in (13, 14, 15):
        k.ring(3, y, 36, 10, y, 43, rope)
    k.limb([(3, 13, 36), (2.4, 9, 34.5), (2, 5, 33)], 0.8, 0.8, rope).fill(1, 2, 32, 2, 4, 33, 'white_wool')
    k.air(9, 11, 39, 10, 12, 39)
    # the two courts
    k.well(23, 9).tub(19, 1, 16).tub(28, 1, 16).tub(20, 1, 40).tub(29, 1, 31).bench(21, 1, 31, 'south', 5, 'birch_stairs')
    k.washing((18, 40), (30, 40), 6, posts=False).washing((17, 9), (28, 9), 6, posts=False)
    for x, y, z, out in ((16, 4, 8, 'east'), (29, 4, 10, 'west'), (17, 4, 38, 'east'), (31, 4, 41, 'west'), (13, 4, 19, 'north'), (34, 4, 28, 'south')):
        k.lamp_at(x, y, z, out)
    k.note(26, 1, 16, 'Label makers', 'This is the largest label we ever made. It is ruled, cut and strung and we live in it until its scroll is found.',
           'The scroll must be about two hundred blocks long. If you have seen it, please knock.', facing='north')
    k.loot(32, 25, 25, 'north').loot(33, 1, 5, 'south')
    return k.edge().settle()


# 2. The binders

def book_house(c):
    """The binders' house is bound. It is a book left standing half open: two covers of brown leather on two streets, the pages between them are floors full of workshops, a few stand by
    themselves in the court and the ribbon that marks the place is the stair to the top."""
    k = Street(c.build('library_town_02', (48, 36, 48), 'the binders live in a book that was left standing half open. Its covers are two sides of the block and the ribbon is the stair')).pave()
    LEATHER, TOOL, TOP = ['stripped_jungle_wood', 'stripped_jungle_wood', 'stripped_jungle_log[axis=y]'], 'jungle_planks', 29
    k.house(4, 15, 13, 42, 5, kinds=('store', 'work', 'work', 'read', 'home'), sides='wes', cloth=(SEA, 'white_wool'),
            plan={'w0': 'shop door win arch win door', 'w+': 'win slit win balcony win slit', 'e0': 'arch win shop door win shop', 'e+': 'win balcony win box win win'})
    k.house(15, 4, 42, 13, 5, kinds=('work', 'store', 'work', 'home', 'read'), sides='nse', cloth=(INK, 'white_wool'),
            plan={'n0': 'door win arch shop win door', 'n+': 'slit win balcony win slit win', 's0': 'shop win door arch win shop', 's+': 'win win box win balcony win'})
    # the covers: the outer walls in leather, and wider and higher than the pages
    def cover(cells, out, bare):
        for n, (x, z) in enumerate(cells):
            ox, oz = DIRS[out]
            for y in range(1, TOP + 1):
                b = k.state(x, y, z)
                if y % 5 == 0 and 'fence' not in k.state(x + ox, y + 1, z + oz) and 'slab' in k.state(x + ox, y, z + oz) or 'smooth_quartz_stairs' in k.state(x + ox, y, z + oz):
                    k.set(x + ox, y, z + oz, 'air')
                edge = n in (2, len(cells) - 3) and 3 < y < TOP - 1 or y in (3, TOP - 2) and 2 <= n <= len(cells) - 3
                if not b or b.startswith(('smooth_quartz', 'library_ashlar', 'quartz_pillar', 'smooth_sandstone')) and 'stairs' not in b and 'slab' not in b:
                    if b or y > 25 or bare(x, z):
                        k.set(x, y, z, 'waxed_cut_copper' if min(n, len(cells) - 1 - n) + min(y - 1, TOP - y) < 5 else TOOL if edge else LEATHER)
    cover([(4, z) for z in range(6, 46)], 'west', lambda x, z: z < 15 or z > 42)
    cover([(x, 4) for x in range(6, 46)], 'north', lambda x, z: x < 15 or x > 42)
    # the ends of the pages are ruled by their edges
    for y in range(1, 26):
        for i in range(5, 14):
            for x, z in ((i, 42), (42, i)):
                if k.state(x, y, z) in ('smooth_quartz', 'library_ashlar', 'smooth_sandstone'):
                    k.set(x, y, z, PIER)
    # the back of the book, round, with raised bands and a card on it, and a winding stair inside
    for y in range(0, TOP + 1):
        for x in range(2, 15):
            for z in range(2, 15):
                r = math.hypot(x - 9, z - 9)
                if x + z < 19 and 5.6 < r <= 6.8:
                    k.set(x, y, z, TOOL if y % 6 in (4, 5) else LEATHER)
                elif x + z < 19 and r > 6.8 and y % 6 in (4, 5) and r <= 7.7 and y > 3:
                    k.set(x, y, z, TOOL)
                elif r <= 5.6 or x + z >= 19 and x < 15 and z < 15:
                    k.set(x, y, z, 'birch_planks' if y in (5, 10, 15, 20, 25) else SAND if y == 0 else 'air')
    k.air(3, 1, 8, 5, 3, 9).air(13, 1, 9, 15, 3, 10).air(9, 1, 13, 10, 3, 15)
    for y in (5, 10, 15, 20, 25):
        k.air(13, y + 1, 10, 15, y + 3, 10).air(10, y + 1, 13, 10, y + 3, 15).fill(13, y, 10, 15, y, 10, 'birch_planks').fill(10, y, 13, 10, y, 15, 'birch_planks')
    k.spiral(9, 9, 1, 25, 'birch_slab', PIER, r=3)
    for y in (5, 10, 15, 20, 25):
        k.set(11, y - 1, 12, 'lantern[hanging=true]')
    # a card on the back, turned to the corner of the streets: a needle with its thread
    card = ['.........', '......bb.', '.....b.b.', '.....bb..', '....b....', '...b.nnn.', '..b.n...n', '.b..n..n.', '.....nn..', '.........']
    for x in range(2, 10):
        for z in range(2, 10):
            r, a = math.hypot(x - 9, z - 9), (spin(x, z, 9, 9) - 0.625) * TAU * 6.2
            if 5.6 < r <= 6.8 and abs(a) < 5.2 and x + z < 19:
                for j in range(10):
                    i = round(a) + 4
                    letter = card[9 - j][8 - i] if 0 <= i < 9 else '.'
                    if (13 + j) % 6 in (4, 5):
                        k.set(x - (x < 5), 13 + j, z, k.state(x, 13 + j, z) or LEATHER) if False else None
                    k.set(x, 13 + j, z, {'b': 'blue_concrete', 'n': 'brown_concrete'}.get(letter, WHITE))
    for y in (16, 17, 22, 23):
        for x in range(1, 9):
            for z in range(1, 9):
                if 6.8 < math.hypot(x - 9, z - 9) <= 7.7 and 12 < y < 23 and abs((spin(x, z, 9, 9) - 0.625) * TAU * 6.2) < 5.4:
                    k.set(x, y, z, 'air')
    # pages that stand by themselves, and the ribbon
    for n, (a0, long_) in enumerate(((0.44, 22), (1.13, 22))):
        for i in range(long_ * 3):
            t = i / 3
            a = a0 + (0.10 if n else -0.10) * math.sin(t / long_ * 5)
            for back in (0, 0.4):
                x, z = round(15 + math.cos(a) * (t + back)), round(15 + math.sin(a) * (t + back) + (back if n == 0 else 0))
                for y in range(0 if t < 1 else 1, 25):
                    door = y < 5 and (8 < t < 11 or 16 < t < 19)
                    line = y % 3 == 1 and y > 6 and 2 < t < long_ - 2 and (int(t) + y * 2) % 7 and (y > 7 or t < 12)
                    if not door:
                        k.set(x, y, z, 'gray_concrete' if line else WHITE)
    for i in range(26):
        x = z = 37 - round(i * 0.86)
        for w in (-1, 0, 1):
            for x2, z2 in ((x + w, z - w), (x + w + (w < 1), z - w)):
                k.air(x2, i + 2, z2, x2, i + 4, z2).set(x2, i + 1, z2, 'warped_planks').set(x2, i, z2, 'warped_planks') if i else k.set(x2, 1, z2, 'warped_planks')

    # the workshops in the open side, and the press
    k.house(17, 37, 29, 44, 2, kinds=('work', 'home')).terrace(18, 38, 28, 43, 11, 'pots line')
    k.house(37, 17, 44, 29, 2, kinds=('store', 'work'), wall='smooth_sandstone', cloth=('orange_wool', 'white_wool')).terrace(38, 18, 43, 28, 11, 'pots shade')
    k.fill(40, 0, 40, 45, 0, 45, CUT).fill(40, 1, 41, 45, 1, 44, 'stripped_jungle_wood').fill(41, 2, 42, 44, 3, 43, WHITE).fill(41, 4, 42, 44, 4, 43, 'cyan_terracotta').fill(40, 5, 41, 45, 5, 44, 'jungle_planks')
    for x in (40, 45):
        k.fill(x, 2, 42, x, 9, 43, 'stripped_jungle_wood')
    k.fill(40, 9, 42, 45, 9, 43, 'stripped_jungle_wood').fill(42, 6, 42, 43, 11, 43, 'waxed_cut_copper').fill(39, 11, 42, 46, 11, 43, 'jungle_fence')
    k.terrace(5, 16, 12, 41, 26, 'pots shade line bench').terrace(16, 5, 41, 12, 26, 'pots bench line shade')
    k.tub(33, 1, 44).tub(44, 1, 33).bench(31, 1, 44, 'north', 3, 'birch_stairs').well(20, 20)
    for x, y, z, out in ((15, 4, 21, 'east'), (15, 4, 37, 'east'), (22, 4, 13, 'south'), (38, 4, 13, 'south'), (4, 4, 20, 'west'), (4, 4, 36, 'west'), (20, 4, 4, 'north'), (36, 4, 4, 'north'), (29, 4, 40, 'east'), (40, 4, 29, 'south')):
        k.lamp_at(x if x != 15 else 13, y, z, out)
    k.note(33, 1, 36, 'Binders', 'This book was left standing so that the glue could dry. It has been drying since the town was built.', facing='south')
    k.note(12, 26, 14, 'Please do not close the book', 'People live on the pages from 12 to 90.', facing='south')
    k.loot(40, 26, 5, 'south').loot(5, 21, 41, 'east')
    return k.edge().settle()


# 3. The school for shelving

TOYS = {'fish': ['.......', '..bbb.b', '.bwbbbb', '.bbbbbb', '..bbb.b', '.......', '.......'], 'star': ['...y...', '...y...', 'yyyyyyy', '.yyyyy.', '..yyy..', '.yy.yy.', '.y...y.'],
        'moon': ['..yyy..', '.yyy...', 'yyy....', 'yyy....', 'yyy....', '.yyy...', '..yyy..'], 'boat': ['...l...', '..ll...', '.lllb..', 'llll...', '...b...', 'nnnnnnn', '.nnnnn.'],
        'tree': ['..ggg..', '.ggggg.', 'ggggggg', '.ggggg.', '...n...', '...n...', '..nnn..'], 'sun': ['y..y..y', '.yyyyy.', '.yyyyy.', 'yyyyyyy', '.yyyyy.', '.yyyyy.', 'y..y..y'],
        'cat': ['n.....n', 'nn...nn', 'nnnnnnn', 'nynnnyn', 'nnnlnnn', 'nnnnnnn', '.nnnnn.'], 'key': ['.yyy...', '.y.y...', '.yyy...', '..y....', '..yy...', '..y....', '..yyy..'],
        'reed': ['.g...g.', '.g.g.g.', '.g.g.g.', '..ggg..', '...g...', '...g...', '..ggg..'], 'eye': ['.......', '..bbb..', '.bwwwb.', 'bwwlwwb', '.bwwwb.', '..bbb..', '.......']}


def toy_house(c):
    """The school for shelving is built of blocks as a child builds: cubes with a picture on every side, one on two others, an arch, a round one, a roof shaped one on top and a slide."""
    k = Street(c.build('library_town_03', (48, 42, 48), 'the school for shelving is a heap of toy blocks. The first thing taught there is how to put one on two others')).pave(
        lambda x, z: 'sand' if math.hypot(x - 24, z - 25) < 5.5 else CUT if math.hypot(x - 24, z - 25) < 6.6 else SAND if (x // 2 + z // 2) % 2 else CUT)
    INKS = {'b': 'blue_concrete', 'y': 'yellow_terracotta', 'l': 'light_blue_concrete', 'g': 'green_concrete', 'n': 'brown_concrete', 'w': 'white_concrete'}
    N = 11

    def cube(x, y, z, frame, pictures, face=WHITE, kinds=('work', 'read'), doors='', holes=()):
        """A cube with a coloured edge. pictures are for north, east, south and west, doors says where the ground floor opens."""
        k.fill(x, y, z, x + N - 1, y + N - 1, z + N - 1, face).air(x + 1, y + 1, z + 1, x + N - 2, y + N - 2, z + N - 2)
        k.fill(x + 1, y, z + 1, x + N - 2, y, z + N - 2, 'birch_planks' if y else SAND).fill(x + 1, y + 5, z + 1, x + N - 2, y + 5, z + N - 2, 'birch_planks')
        for i in range(N):
            for a, b in ((0, 0), (0, N - 1), (N - 1, 0), (N - 1, N - 1)):
                k.set(x + i, y + a, z + b, frame).set(x + a, y + i, z + b, frame).set(x + a, y + b, z + i, frame)
        for way, cx, cz, picture in (('north', x + 5, z, pictures[0]), ('east', x + N - 1, z + 5, pictures[1]), ('south', x + 5, z + N - 1, pictures[2]), ('west', x, z + 5, pictures[3])):
            if not picture:
                continue
            left = k.way(way, 0, 3)
            k.picture(cx + left[0], y + 2 + (y == 0), cz + left[1], way, TOYS[picture], INKS)
            # the gaps in a picture are windows
            for j, row in enumerate(reversed(TOYS[picture])):
                for i, letter in enumerate(row):
                    if letter == '.' and 0 < j < 6 and (i + j) % 2 == 0 and 0 < i < 6:
                        a = k.way(way, 0, 3 - i)
                        k.set(cx + a[0], y + 2 + (y == 0) + j, cz + a[1], 'glass')
        keep = set()
        for way in doors.split():
            cx, cz = {'north': (x + 5, z), 'east': (x + N - 1, z + 5), 'south': (x + 5, z + N - 1), 'west': (x, z + 5)}[way]
            for b in (-1, 0, 1):
                dx, dz = k.way(way, 0, b)
                k.air(cx + dx, y + 1, cz + dz, cx + dx, y + 2, cz + dz)
                for a in (-1, -2):
                    ex, ez = k.way(way, a, b)
                    keep.add((cx + ex, y + 1, cz + ez))
        for hx, hz in holes:
            keep |= {(hx + a, y + 1, hz + b) for a in (-1, 0, 1) for b in (-1, 0, 1)} | {(hx + a, y + 6, hz + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
        keep |= {(x + 1, y + 1, z + 1), (x + 2, y + 1, z + 1), (x + 1, y + 6, z + 1), (x + 2, y + 6, z + 1), (x + 1, y + 6, z + 2)}
        k.ladder(x + 1, z + 1, y + 1, y + 5, 'south')
        for s, kind in enumerate(kinds):
            k.furnish(x + 1, z + 1, x + N - 2, z + N - 2, y + 1 + 5 * s, kind, 4, keep)

    TEAL, HONEY, BLUE, PALE, REED = 'warped_planks', 'stripped_jungle_wood', 'blue_concrete', 'light_blue_concrete', 'birch_planks'
    cube(3, 0, 4, TEAL, ('fish', 'moon', 'cat', 'tree'), doors='north south', holes=((11, 9),))
    cube(18, 0, 3, HONEY, ('star', 'key', 'boat', 'eye'), face='smooth_sandstone', doors='north south', holes=((26, 8),))
    cube(33, 0, 5, BLUE, ('tree', 'boat', 'moon', 'fish'), doors='east west', holes=((38, 14),))
    cube(34, 0, 20, PALE, ('sun', 'cat', 'reed', 'star'), face='smooth_sandstone', doors='east west', holes=((38, 22),))
    cube(4, 0, 33, BLUE, ('reed', 'sun', 'fish', 'moon'), doors='west north', holes=((12, 38),))
    cube(19, 0, 34, TEAL, ('eye', 'tree', 'cat', 'key'), face='smooth_sandstone', doors='south north', holes=((20, 38),))
    cube(9, 11, 5, PALE, ('boat', 'fish', 'sun', 'key'), face='smooth_sandstone', kinds=('read', 'store'), doors='west', holes=((11, 9), (17, 10)))
    cube(24, 11, 4, TEAL, ('cat', 'reed', 'fish', 'sun'), kinds=('work', 'read'), doors='east south', holes=((26, 8), (25, 10)))
    cube(35, 11, 13, HONEY, ('moon', 'star', 'tree', 'eye'), kinds=('home', 'home'), doors='south north', holes=((38, 14), (38, 22)))
    cube(11, 11, 34, HONEY, ('key', 'boat', 'star', 'cat'), kinds=('read', 'work'), doors='west east', holes=((12, 38), (20, 38)))
    cube(16, 22, 5, BLUE, ('sun', 'fish', 'eye', 'reed'), kinds=('read', 'store'), doors='west east', holes=((17, 10), (25, 10)))
    # from block to block, up a pole in the middle of the room
    for x, z, y, side in ((11, 9, 0, 1), (26, 8, 0, -1), (38, 14, 0, 1), (38, 22, 0, 1), (12, 38, 0, -1), (20, 38, 0, 1), (17, 10, 11, -1), (25, 10, 11, 1)):
        k.air(x, y + 6, z, x, y + 13, z).fill(x + side, y + 6, z, x + side, y + 11, z, 'stripped_birch_log[axis=y]').ladder(x, z, y + 6, y + 11, 'west' if side > 0 else 'east')
        k.air(x - side, y + 12, z, x - side, y + 13, z)
    # the roofs one can get out on have a fence
    for x0, z0, y in ((3, 4, 11), (33, 5, 11), (34, 20, 11), (4, 33, 11), (19, 34, 11), (9, 5, 22), (24, 4, 22)):
        for i in range(N):
            for a, b in ((x0 + i, z0), (x0 + i, z0 + N - 1), (x0, z0 + i), (x0 + N - 1, z0 + i)):
                k.soft(a, y, b, 'birch_fence')
    # a round one with a roof shaped one on it, and a plank across
    k.drum(39, 0, 12, 38, 5.2, 'stripped_jungle_wood', inside='air').disc(39, 0, 38, 4.2, SAND).disc(39, 6, 38, 4.2, 'birch_planks').disc(39, 12, 38, 5.2, 'birch_planks')
    for y in (3, 4, 9, 10):
        for x, z in ((39, 33), (44, 38), (39, 43), (34, 38)):
            k.set(x, y, z, 'glass')
    k.fill(38, 1, 32, 40, 1, 33, 'air').fill(38, 1, 33, 40, 2, 34, 'air').spiral(39, 38, 1, 12, 'birch_slab', PIER, r=2)
    for x, z in {(x, z) for x in range(33, 46) for z in range(32, 45) if 4.6 < math.hypot(x - 39, z - 38) <= 5.55}:
        k.soft(x, 13, z, 'birch_fence')
    k.fill(37, 12, 29, 39, 12, 34, 'yellow_terracotta').air(37, 13, 29, 39, 15, 34).air(37, 11, 30, 39, 11, 30).fill(37, 11, 30, 39, 11, 30, 'yellow_terracotta')
    for z in (35, 42):
        k.furnish(36, 35, 42, 41, 1, 'store', 4, {(x, 1, z) for x in (38, 39, 40) for z in (33, 34, 35, 36)})
        break
    # the roof shaped one lies in the west and is the place to hide
    for z in range(18, 30):
        for i in range(6):
            for x in (3 + i, 13 - i):
                k.set(x, i, z, 'warped_planks' if z in (18, 29) or i in (0, 5) else 'waxed_oxidized_cut_copper_stairs[facing=%s,half=bottom]' % ('east' if x < 8 else 'west') if i else SAND)
            if 18 < z < 29:
                k.fill(4 + i, i, z, 12 - i, i, z, 'air' if i else SAND) if i < 4 else None
            else:
                k.fill(4 + i, i, z, 12 - i, i, z, WHITE if i else SAND) if i < 5 else None
        k.set(8, 5, z, 'warped_planks')
    k.air(7, 1, 18, 9, 2, 18).air(7, 1, 29, 9, 2, 29).set(8, 4, 22, 'lantern[hanging=true]').set(8, 4, 26, 'lantern[hanging=true]').fill(6, 1, 20, 6, 1, 27, HOLE).fill(10, 1, 20, 10, 1, 27, HOLE)
    for z in range(20, 28, 2):
        k.set(6, 2, z, k.rng.choice((OPEN, 'potted_fern', SHUT % 2))).set(10, 2, z + 1, k.rng.choice((OPEN, 'decorated_pot', SHUT % 1)))

    # the slide, the sand and the rest of the yard
    for i in range(21):
        z, y = 15 + i, 21 - i
        k.fill(30, y, z, 32, y, z, 'smooth_quartz_stairs[facing=north,half=bottom]').air(30, y + 1, z, 32, y + 3, z).fill(30, y - 1, z, 32, y - 1, z, 'smooth_quartz_stairs[facing=south,half=top]') if y else None
        for x in (29, 33):
            if y and k.empty(x, y, z):
                k.set(x, y, z, 'light_blue_concrete').set(x, y + 1, z, 'light_blue_concrete')
        if i in (6, 13):
            k.fill(31, 1, z, 31, y - 2, z, 'stripped_birch_log[axis=y]')
    k.air(30, 22, 14, 32, 24, 14)
    for x, z, h in ((22, 23, 2), (26, 24, 1), (23, 28, 1)):
        k.fill(x, 1, z, x + 1, h, z + 1, 'sandstone').set(x, h + 1, z, 'sandstone_wall')
    k.bench(18, 1, 20, 'east', 4, 'birch_stairs').tub(17, 1, 17).tub(17, 1, 31).well(27, 17)
    for x, z in ((15, 20), (30, 38), (31, 4), (2, 31)):
        k.fill(x, 1, z, x, 3, z, 'birch_fence').set(x, 4, z, 'lantern')
    k.washing((15, 28), (15, 34), 5, posts=False)
    k.note(20, 1, 17, 'School for shelving', 'First year: put one block on two others. Second year: take them down again without the third noticing.', 'Nobody has passed the second year.', facing='south')
    k.note(24, 23, 13, 'Report', 'Can reach the second shelf. Should reach the third by autumn. Is late.', facing='north')
    k.loot(18, 28, 14, 'north').loot(12, 17, 14, 'north')
    # what was left lying in the four streets
    for x, z, out, cloth in ((8, 4, 'north', 'yellow_wool'), (23, 3, 'north', SKY), (43, 10, 'east', SEA), (44, 25, 'east', 'yellow_wool'), (4, 38, 'west', SKY), (24, 44, 'south', INK)):
        k.awning(x, 4, z, out, 5, (cloth, 'white_wool'))
    for z in range(5, 30):  # a crocodile on wheels, to be pulled along
        part = (z - 5) % 6
        tail = max(0, z - 25)
        if part == 5 and z < 26:
            k.set(1, 2, z, 'jungle_fence')
            continue
        for x in range(0 if tail < 2 else 1, 3 if tail < 2 else 2):
            k.set(x, 2, z, TEAL if tail < 4 else HONEY)
        if z % 2 and tail < 4:
            k.set(1, 3, z, 'warped_slab[type=bottom]')
        if part in (1, 3) and z < 26:
            for x in (0, 2):
                k.set(x, 1, z, HONEY)
        elif z < 26:
            k.set(1, 1, z, HONEY)
    k.fill(0, 3, 5, 2, 3, 8, TEAL).fill(0, 1, 5, 2, 1, 6, 'white_concrete').fill(0, 2, 5, 2, 2, 6, 'air').fill(0, 1, 7, 2, 2, 9, TEAL).set(0, 4, 8, 'yellow_terracotta').set(2, 4, 8, 'yellow_terracotta')
    for x in (0, 2):
        k.set(x, 1, 8, HONEY)
    k.fill(1, 1, 2, 1, 1, 4, 'jungle_fence').set(1, 1, 1, 'red_concrete')
    for x, colour, core in ((31, 'light_blue_stained_glass', BLUE), (35, 'orange_stained_glass', 'white_concrete'), (33, 'green_stained_glass', 'yellow_terracotta')):  # marbles
        z = 46 if x != 33 else 45
        if all(k.empty(x + i, y, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1) for y in (1, 2, 3)):
            k.ball(x, 2, z, 1.3, colour).set(x, 2, z, core)
    for y, r, block in ((1, 0, HONEY), (2, 1, HONEY), (3, 1.5, BLUE), (4, 1.5, 'white_concrete'), (5, 1, PALE), (6, 0, HONEY), (7, 0, HONEY)):  # a top that stands still
        k.disc(46, y, 18, r, block)
    for i, x in enumerate(range(27, 40)):  # squares to hop along
        for z in ((1,) if i % 3 != 2 else (0, 2)):
            k.set(x, 0, z, 'light_blue_concrete' if i % 2 else 'white_concrete')
    for x, z in ((16, 1), (46, 2), (46, 46), (2, 46), (46, 32)):
        k.tub(x, 1, z, 'tree', h=3, r=1.6)
    k.note(28, 1, 3, 'Squares', 'Hop to the end without treading on a line. The line is anywhere you tread.', facing='north')
    return k.edge().settle()


# 4. The reed yard

UMBEL = ['..g.g.g..', 'g..ggg..g', '.g.ggg.g.', '..ggggg..', '...ggg...', '....g....', '....g....', '....g....', '....g....', '....g....', '...ggg...']


def reed_yard(c):
    """The reed yard hangs its sheets up to dry on masts, and the sheets are as big as sails, so the whole block looks as if it were about to leave. A stair winds round the middle mast to the
    crow's nest and gangways lead from yard to yard."""
    k = Street(c.build('library_town_04', (48, 40, 48), 'the reed yard dries its papyrus on masts. Three captains have asked where it is sailing to')).pave(
        lambda x, z: 'coarse_dirt' if (x * 5 + z * 3) % 11 == 0 and 15 < z < 34 else SAND if (x + z) % 5 else CUT)
    MAST, YARD = 'stripped_jungle_wood', 'stripped_jungle_log[axis=%s]'
    DRY, WET = ('stripped_birch_wood[axis=y]', 'stripped_birch_wood[axis=%s]'), ('quartz_pillar[axis=y]', 'quartz_pillar[axis=%s]')

    def sail(a0, a1, y0, y1, at, axis, belly, stuff, mark=None):
        """A sheet between two yards. It hangs along an axis at a line across it and belly is how far the wind has filled it."""
        w, h = a1 - a0, y1 - y0
        for a in range(a0, a1 + 1):
            t, last = (a - a0) / w, None
            for y in range(y0 + round(2.2 * math.sin(math.pi * t)), y1 + 1):
                u = (y - y0) / h
                if min(t, 1 - t) * w < 1.6 * (1 - u) - 0.4:
                    continue
                b = at + round(belly * max(0, math.sin(math.pi * t)) ** 0.7 * max(0, math.sin(math.pi * (0.12 + 0.88 * u))) ** 0.6)
                strip = stuff[(a // 2 + y // 2) % 2].replace('%s', axis)
                i, j = a - (a0 + a1) // 2 + 4, (y1 - 4) - y
                if mark and 0 <= j < 11 and 0 <= i < 9 and mark[j][i] != '.':
                    strip = 'green_concrete'
                for q in range(min(b, last if last is not None else b), max(b, last if last is not None else b) + 1):
                    k.set(a if axis == 'x' else q, y, q if axis == 'x' else a, strip)
                last = b
        for y in (y1 + 1,) + ((y0 - 1,) if y0 > 6 else ()):
            for a in range(a0 - 2, a1 + 3):
                k.set(a if axis == 'x' else at, y, at if axis == 'x' else a, YARD % axis)
        for a in (a0, a1):
            for y in range(y0 if y0 > 6 else 1, y1):
                k.soft(a if axis == 'x' else at, y, at if axis == 'x' else a, 'iron_chain[axis=y]')

    # the three masts with the great sheets
    CX = CZ = 24
    sail(11, 37, 9, 29, 21, 'x', -5, WET, UMBEL)
    sail(12, 34, 6, 21, 8, 'z', -5, DRY)
    sail(14, 36, 6, 21, 40, 'z', 5, DRY)
    k.fill(9, 1, 23, 9, 27, 23, MAST).fill(39, 1, 25, 39, 27, 25, MAST).fill(24, 30, 22, 24, 30, 26, MAST)
    # a stair round the middle mast up to a nest, and gangways out to the yards of the other two
    k.spiral(CX, CZ + 2, 1, 23, 'birch_slab', MAST, r=2)
    k.spiral(CX, CZ + 2, 24, 31, 'birch_slab', MAST, r=2)
    k.fill(CX, 32, CZ + 2, CX, 33, CZ + 2, MAST)
    for x in range(10, 39):
        for z in (CZ + 2, CZ + 3):
            if math.hypot(x - CX, z - CZ - 2) > 2.4:
                k.set(x, 23, z, 'birch_planks')
    for x in range(10, 39):
        for z in (CZ + 1, CZ + 4):
            if abs(x - CX) > 4:
                k.set(x, 23, z, 'birch_slab[type=top]').set(x, 24, z, 'birch_fence')
    for y in (23, 31):
        for x in range(CX - 5, CX + 6):
            for z in range(CZ - 3, CZ + 8):
                r = math.hypot(x - CX, z - CZ - 2)
                if 2.4 < r <= 3.7:
                    k.set(x, y, z, 'birch_planks')
                elif 3.7 < r <= 4.65:
                    k.soft(x, y, z, 'birch_slab[type=top]')
                    if y == 31 or z not in (CZ + 2, CZ + 3):
                        k.soft(x, y + 1, z, 'birch_fence')
    k.fill(9, 23, 24, 9, 23, 28, 'birch_planks').fill(39, 23, 24, 39, 23, 28, 'birch_planks')
    for i in range(1, 7):
        k.set(CX, 33 - i // 5, CZ + 2 + i, SKY if i % 2 else 'white_wool')

    # the houses at two corners, a pond at the third and the vats
    k.house(3, 3, 15, 10, 2, kinds=('work', 'store')).terrace(4, 4, 14, 9, 11, 'pots line')
    k.house(33, 38, 44, 45, 3, kinds=('store', 'work', 'home'), cloth=(SEA, 'white_wool')).terrace(34, 39, 43, 44, 16, 'pots shade')
    k.house(3, 38, 13, 45, 1, kinds=('work',), wall='smooth_sandstone', base='smooth_sandstone').terrace(4, 39, 12, 44, 6, 'pots bench')
    pond = lambda x, z: ((x - 36) / 9.0) ** 2 + ((z - 7) / 5.2) ** 2  # noqa: E731
    for x in range(26, 47):
        for z in range(1, 14):
            r = pond(x, z)
            if r < 0.62:
                k.set(x, 0, z, 'clay').set(x, 1, z, 'water')
                if k.rng.random() < 0.14:
                    k.set(x, 2, z, 'lily_pad')
            elif r < 0.8 and (x * 3 + z) % 4:
                k.set(x, 0, z, 'mud').set(x, 1, z, 'grass_block')
                for j in range(k.rng.randint(2, 4)):
                    k.set(x, 2 + j, z, 'sugar_cane')
            elif r < 1.05:
                k.set(x, 1, z, CUT)
    for x, z in ((19, 8), (24, 11), (18, 14)):
        k.drum(x, 1, 2, z, 2.2, 'jungle_planks', inside='water').disc(x, 0, z, 1.5, 'clay').set(x + 1, 3, z, 'lily_pad')
    # reeds in bundles, a table to cut on and stones to press with
    for x, z, n in ((16, 34, 3), (20, 38, 2), (27, 37, 3), (30, 33, 2)):
        for i in range(n):
            for j in range(n - i):
                k.fill(x, 1 + i, z + j, x + 4, 1 + i, z + j, 'bamboo_block[axis=x]')
    for x, z in ((17, 43), (24, 42)):
        k.table(x, 1, z, 5, 2, 'birch').set(x + 1, 2, z, 'light_weighted_pressure_plate').set(x + 2, 2, z + 1, OPEN).set(x + 3, 2, z, OPEN)
    k.fill(29, 1, 18, 32, 1, 21, 'smooth_stone_slab[type=double]').fill(29, 2, 18, 32, 2, 21, SAND).fill(30, 3, 19, 31, 4, 20, 'smooth_stone')
    # lines with small sheets from house to mast
    for (x0, z0), (x1, z1), y in (((15, 12), (24, 18), 9), ((15, 40), (32, 40), 8), ((40, 15), (30, 15), 9)):
        n = max(abs(x1 - x0), abs(z1 - z0))
        for i in range(n + 1):
            x, z = round(x0 + (x1 - x0) * i / n), round(z0 + (z1 - z0) * i / n)
            k.soft(x, y, z, 'iron_chain[axis=x]')
            if i % 4 and k.empty(x, y - 1, z):
                k.fill(x, y - 3, z, x, y - 1, z, [SAND, WHITE])
    for x, z in ((24, 18), (30, 15), (15, 12), (40, 15), (15, 40), (32, 40)):
        k.fill(x, 1, z, x, 9, z, 'stripped_birch_log[axis=y]') if k.empty(x, 1, z) else None
    k.note(26, 1, 30, 'Reed yard', 'Sheets hang here until they are dry. The large one has been wet since spring.', 'Three captains have asked us where we are sailing to.', facing='south')
    k.chest(24, 32, 29, 'north').chest(13, 6, 9, 'north')
    return k.edge().settle()


# 5. The court for lateness

def late_court(c):
    """The court for lateness was built with a tower for a clock. The clock is late. So the tower has a round hole one can see the sky through from every street, and the dial hangs in its
    chains half way up, right over the accused."""
    k = Street(c.build('library_town_05', (48, 46, 48), 'the court for lateness. Its clock was ordered for the opening and is still on its way up')).pave(
        lambda x, z: CUT if (x + z) % 4 == 0 or (x - z) % 4 == 0 else SAND)
    X0, Z0, CX, CZ, HUB = 16, 3, 23, 10, 34
    BLUE, HONEY, WOOD = 'blue_concrete', 'honeycomb_block', 'stripped_jungle_wood'

    # the tower with the hole
    sides = {'n': lambda a, o: (X0 + a, Z0 + o), 's': lambda a, o: (X0 + a, Z0 + 14 - o), 'w': lambda a, o: (X0 + o, Z0 + a), 'e': lambda a, o: (X0 + 14 - o, Z0 + a)}
    k.air(X0 + 2, 1, Z0 + 2, X0 + 12, 39, Z0 + 12)
    for at in sides.values():
        for o in (0, 1):
            for a in range(o, 15 - o):
                x, z = at(a, o)
                for y in range(1, 42):
                    r = math.hypot(a - 7, y - HUB)
                    if y >= 28:
                        block = 'air' if r <= 5.45 else BLUE if r <= 6.5 and o == 0 else WHITE
                    elif o == 0 and 3 <= a <= 11 and y not in (6, 14, 22):
                        continue
                    else:
                        block = 'glass' if o and a in (4, 7, 10) and y in (8, 9, 10, 11, 16, 17, 18, 19, 24, 25, 26) else ASH if y < 6 else WHITE
                    k.set(x, y, z, PIER if a in (0, 14) and block == WHITE else block)
                if o and a in (4, 7, 10):
                    k.set(x, 12, z, HONEY).set(x, 20, z, HONEY)
        for i in range(12):
            a, y = 7 + 6 * math.sin(i * math.pi / 6), HUB + 6 * math.cos(i * math.pi / 6)
            x, z = at(round(a), 0)
            k.set(x, round(y), z, HONEY)
        for a in range(3, 12):
            if math.hypot(a - 7, 29 - HUB) <= 5.45:
                x, z = at(a, 0)
                k.set(x, 29, z, 'birch_fence')
    for x in range(X0 - 1, X0 + 16):
        for z in range(Z0 - 1, Z0 + 16):
            o = min(x - X0, X0 + 14 - x, z - Z0, Z0 + 14 - z)
            if o < 0:
                out = 'west' if x < X0 else 'east' if x > X0 + 14 else 'north' if z < Z0 else 'south'
                for y in (6, 14, 22, 28):
                    k.set(x, y, z, 'smooth_quartz_slab[type=top]')
                k.set(x, 41, z, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[out]).set(x, 42, z, 'smooth_quartz_slab[type=bottom]')
            else:
                k.set(x, 40, z, 'birch_planks' if o > 1 else WHITE).set(x, 41, z, WHITE)
                k.fill(x, 42, z, x, 42 + o // 2, z, TILE).set(x, 42 + o // 2, z, TILE + ('_slab[type=bottom]' if o % 2 == 0 else ''))
    for f in (6, 14, 22, 28):
        k.fill(X0 + 2, f, Z0 + 2, X0 + 12, f, Z0 + 12, 'birch_planks')
    k.spiral(CX, CZ, 1, 28, 'birch_slab', WOOD, r=2)
    k.fill(CX, 29, CZ, CX, 30, CZ, WOOD).fill(CX, 33, CZ, CX, 39, CZ, 'iron_chain[axis=y]').set(CX, 32, CZ, HONEY)
    for x, z in ((X0 + 3, Z0 + 3), (X0 + 11, Z0 + 11), (X0 + 11, Z0 + 3)):
        k.wheel(x, 29, z, 1, 'y', HONEY, WOOD, hub=WOOD)
    k.bench(X0 + 2, 29, Z0 + 12, 'north', 3, 'birch_stairs')
    k.note(X0 + 5, 29, Z0 + 4, 'Room for a clock', 'The clock was ordered for the opening. It is late.', 'Its case will be heard as soon as we can say when.', facing='south')
    k.bay(CX, 0, Z0 + 1, 'north', 'arch').bay(CX, 0, Z0 + 13, 'south', 'arch')
    k.awning(CX, 5, Z0, 'north', 9)
    k.air(CX - 1, 7, Z0 + 13, CX + 1, 9, Z0 + 14).air(X0, 7, CZ, X0 + 1, 8, CZ).air(X0 + 13, 7, CZ, X0 + 14, 8, CZ)
    # what waits to be heard: every floor is fuller than the one below
    clear = {(x, 7, z) for x in range(CX - 1, CX + 2) for z in range(Z0 + 11, Z0 + 13)} | {(x, 7, CZ) for x in (X0 + 2, X0 + 3, X0 + 11, X0 + 12)}
    k.furnish(X0 + 2, Z0 + 2, X0 + 12, Z0 + 12, 1, 'read', 5, {(x, 1, z) for x in range(CX - 1, CX + 2) for z in range(Z0 + 2, Z0 + 13)})
    k.furnish(X0 + 2, Z0 + 2, X0 + 12, Z0 + 12, 7, 'work', 5, clear)
    for f, high in ((14, 5), (22, 4)):
        for a in range(1, 12):
            for x, z in ((X0 + 1 + a, Z0 + 2), (X0 + 1 + a, Z0 + 12), (X0 + 2, Z0 + 1 + a), (X0 + 12, Z0 + 1 + a)):
                if a in (3, 6, 9):
                    k.set(x, f + 1, z, 'birch_slab[type=top]').set(x, f + 2, z, OPEN if a == 6 else SHUT % 2)
                else:
                    for y in range(f + 1, f + 1 + high):
                        k.soft(x, y, z, HOLE if (a + y) % 3 else k.roll())
        for x, z in ((X0 + 4, Z0 + 5), (X0 + 10, Z0 + 9)):
            k.fill(x, f + 1, z, x, f + (2 if f == 14 else 3), z, BALE)
    for f in (6, 14, 22, 28, 40):
        for x, z in ((X0 + 4, Z0 + 10), (X0 + 10, Z0 + 4)):
            k.soft(x, f - 1, z, 'lantern[hanging=true]')

    # the clock on its way up
    DX, DY, DZ = CX, 22, 26
    for x in range(DX - 7, DX + 8):
        for y in range(DY - 7, DY + 8):
            r = math.hypot(x - DX, y - DY)
            if r <= 6.5:
                k.set(x, y, DZ, WHITE)
                if r > 5.45:
                    k.set(x, y, DZ + 1, BLUE).set(x, y, DZ - 1, WOOD)
    for i in range(12):
        k.set(round(DX + 4.5 * math.sin(i * math.pi / 6)), round(DY + 4.5 * math.cos(i * math.pi / 6)), DZ, HONEY if i % 3 else 'gold_block')
    k.line((DX, DY, DZ + 1), (DX + 4, DY + 2, DZ + 1), BLUE).line((DX, DY, DZ + 1), (DX - 3, DY, DZ + 1), BLUE).set(DX, DY, DZ + 1, 'gold_block')
    k.wheel(DX - 2, DY + 1, DZ - 1, 2, 'z', HONEY, WOOD, hub='gold_block').wheel(DX + 2, DY - 2, DZ - 1, 2, 'z', WOOD, HONEY, hub='gold_block')
    for x in (DX - 3, DX + 3):
        k.fill(x, 41, Z0 + 14, x, 41, DZ + 2, 'stripped_jungle_log[axis=z]').fill(x, 42, Z0 + 14, x, 42, DZ - 3, 'stripped_jungle_log[axis=z]')
        y = 40
        while k.empty(x, y, DZ):
            k.set(x, y, DZ, 'jungle_fence')
            y -= 1
    k.fill(DX - 4, 42, DZ, DX + 4, 42, DZ, 'stripped_birch_log[axis=x]').fill(DX - 2, 41, DZ - 4, DX + 2, 42, DZ - 4, 'stripped_birch_log[axis=x]').set(DX + 4, 41, DZ, 'stripped_birch_log[axis=y]')

    # the houses beside the tower and the bridges to them
    k.house(3, 3, 13, 14, 2, high=6, kinds=('work', 'home'), plan={'n': 'win door', 'w': 'bench win door', 'n1': 'balcony win', 'w1': 'box win box', 's': 'win', 's1': 'win', 'e': 'cat', 'e1': '- win'})
    k.house(33, 3, 44, 14, 3, high=6, kinds=('store', 'work', 'home'), cloth=(SEA, 'white_wool'), plan={'n': 'shop door', 'e': 'green door win', 's2': 'box balcony', 's1': 'win', 's': 'win', 'w': 'cat', 'w1': 'win -', 'w2': 'balcony box'})
    k.terrace(4, 4, 12, 13, 13, 'pots bench').terrace(34, 4, 43, 13, 19, 'pots shade line')
    for x0, x1, a, b in ((14, 15, 13, 12), (31, 32, 33, 34)):
        k.fill(x0, 6, CZ - 1, x1, 6, CZ + 1, SAND).air(a, 7, CZ, a, 8, CZ).air(b, 7, CZ, b, 9, CZ)
        for z in (CZ - 2, CZ + 2):
            k.fill(x0, 6, z, x1, 6, z, WHITE).fill(x0, 7, z, x1, 7, z, 'warped_fence')
        for x, way in ((x0, 'west'), (x1, 'east')):
            for z in range(CZ - 2, CZ + 3):
                k.set(x, 5, z, 'smooth_quartz_stairs[facing=%s,half=top]' % way)

    # the hall where one waits, open to the streets and to the yard
    long_ = [(x, z) for x in range(2, 46) for z in range(15, 46) if x < 9 or x > 38 or z > 38]
    roof = set(long_)
    posts = [(2, z) for z in range(17, 46, 4)] + [(45, z) for z in range(17, 46, 4)] + [(x, 45) for x in (5, 9, 13, 17, 21, 25, 29, 33, 37, 41)] + [
        (8, z) for z in range(17, 38, 4)] + [(39, z) for z in range(17, 38, 4)] + [(x, 39) for x in (8, 13, 17, 21, 25, 29, 33, 39)]
    for x, z in long_:
        k.set(x, 6, z, CUT if (x + z) % 3 else SAND)
        near = [w for w, (dx, dz) in DIRS.items() if (x + dx, z + dz) not in roof and not (z == 15 and w == 'north')]
        for w in near:
            dx, dz = DIRS[w]
            k.set(x, 6, z, WHITE).soft(x + dx, 6, z + dz, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[w])
            k.set(x, 7, z, WHITE if (x, z) in posts else 'warped_fence')
    for x, z in posts:
        k.set(x, 1, z, CARVED).fill(x, 2, z, x, 5, z, PIER)
        for w, (dx, dz) in DIRS.items():
            if (x + dx, z + dz) in roof and any((x + dx + a, z + dz + b) not in roof for a, b in DIRS.values()):
                k.soft(x + dx, 5, z + dz, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[w])
    middle = [(5, z) for z in range(15, 43)] + [(x, 42) for x in range(6, 42)] + [(42, z) for z in range(42, 14, -1)]
    gates = {(5, 30), (5, 31), (5, 32), (42, 30), (42, 31), (42, 32), (22, 42), (23, 42), (24, 42), (5, 16), (42, 16), (12, 42), (34, 42)}
    for n, (x, z) in enumerate(middle):
        if (x, z) in gates:
            k.set(x, 5, z, WHITE).set(x, 4, z, WHITE if (x, z) in ((5, 16), (42, 16), (12, 42), (34, 42)) else 'air')
            continue
        k.fill(x, 1, z, x, 2, z, ASH).set(x, 3, z, SKY).fill(x, 4, z, x, 5, z, WHITE)
        if n % 7 == 3:
            k.fill(x, 2, z, x, 4, z, [HOLE, ROLL])
        for dx, dz in ((-1, 0), (1, 0)) if x in (5, 42) else ((0, -1), (0, 1)):
            a, b = x + dx, z + dz
            way = next(w for w, d in DIRS.items() if d == (-dx, -dz))
            if (a, b) in middle or not k.empty(a, 1, b) or any((a + i, b + j) in gates for i in (-1, 0, 1) for j in (-1, 0, 1)):
                continue
            if n % 9 == 5:  # they have been here for a while
                k.set(a, 0, b, 'grass_block').set(a, 1, b, 'grass_block').grow(a, 2, b, k.rng.choice(('azalea', 'large_fern', 'flowering_azalea')))
            elif n % 9 == 0:
                k.set(a, 1, b, 'barrel[facing=up]').set(a, 2, b, k.rng.choice((OPEN, 'decorated_pot', 'potted_fern', SHUT % 2)))
            else:
                k.set(a, 1, b, 'birch_stairs[facing=%s,half=bottom]' % way)
    for x, z in ((7, 22), (3, 26), (7, 35), (40, 20), (44, 27), (40, 36), (16, 40), (30, 44), (36, 40), (12, 44)):
        k.soft(x, 5, z, 'lantern[hanging=true]')
    k.fill(20, 7, 44, 26, 7, 45, WHITE).fill(21, 8, 44, 25, 8, 45, WHITE).fill(22, 7, 45, 24, 7, 45, HONEY)  # the gate to the street
    for x in (20, 26):
        k.fill(x, 8, 44, x, 8, 45, TILE + '_slab[type=bottom]')
    k.fill(21, 9, 44, 25, 9, 45, TILE + '_slab[type=bottom]').fill(23, 9, 44, 23, 9, 45, TILE)

    # the bench of the judges, far too high, and the yard before it
    k.fill(18, 1, 18, 28, 5, 21, HOLE).fill(18, 6, 18, 28, 6, 21, 'jungle_planks').air(22, 1, 18, 24, 4, 21)
    for x in (18, 21, 25, 28):
        k.fill(x, 1, 21, x, 6, 21, PIER).fill(x, 1, 22, x, 1, 22, CUT)
    for x in range(18, 29):
        k.set(x, 7, 21, 'jungle_slab[type=top]').set(x, 7, 22, 'jungle_trapdoor[facing=south,half=top,open=true]').set(x, 6, 22, 'smooth_quartz_slab[type=top]')
        k.set(x, 8, 21, (OPEN, None, SHUT % 3, 'decorated_pot', None, OPEN)[x % 6] or 'air')
    for x in (18, 28):
        k.fill(x, 7, 18, x, 7, 20, 'jungle_fence')
    for x in (19, 26):
        k.picture(x, 1, 21, 'south', ['bb', 'hh', 'hh', 'bb'], {'b': BLUE, 'h': HONEY})
    for x in (20, 26):
        k.chair(x, 7, 19, 'south', 'birch_stairs')
    k.set(23, 7, 19, BALE).set(23, 8, 19, 'birch_stairs[facing=north,half=bottom]').fill(23, 7, 18, 23, 11, 18, 'jungle_planks').set(23, 12, 18, 'gold_block')
    AX, AZ = 23, 26
    k.fill(AX - 1, 1, AZ - 1, AX + 1, 1, AZ + 1, CUT).fill(AX - 1, 2, AZ + 1, AX + 1, 2, AZ + 1, 'jungle_fence').fill(AX - 1, 2, AZ, AX - 1, 2, AZ, 'jungle_fence').fill(AX + 1, 2, AZ, AX + 1, 2, AZ, 'jungle_fence')
    k.set(AX, 1, AZ - 2, 'smooth_sandstone_stairs[facing=south,half=bottom]')
    k.note(AX, 2, AZ, 'Case 4: a scroll on tides', 'It came back ninety years late. It says somebody was still reading it.', 'The clock hangs over the accused. This has helped.', facing='north')
    for x in range(9, 39):
        for z in range(27, 39):
            r = math.hypot(x - AX, z - AZ)
            if abs(x - AX) < 2 or r > 12.5 or z > 37:
                continue
            up = 0 if r < 8.2 else 1 if r < 10.7 else 2
            if up:
                k.fill(x, 1, z, x, up, z, CUT)
            if abs(r - 7) < 0.55 or abs(r - 9.5) < 0.55 or abs(r - 12) < 0.55:
                k.chair_at(x, up + 1, z, (AX, AZ))
    for x, z in ((11, 20), (36, 20)):
        k.tub(x, 1, z, 'tree')
    # the spare hand of the clock lies on the roof of the hall
    k.fill(6, 8, 19, 6, 8, 33, BLUE).fill(5, 8, 20, 7, 8, 21, BLUE).set(6, 8, 18, BLUE)
    for z in (22, 31):
        k.fill(5, 7, z, 7, 7, z, 'jungle_planks')
    k.note(5, 7, 26, 'Spare hand', 'For busy days.', facing='west')
    k.terrace(40, 17, 44, 36, 7, 'pots shade bench line').terrace(28, 40, 37, 44, 7, 'pots shade')
    k.air(6, 7, 14, 6, 8, 14).air(39, 7, 13, 39, 8, 14)
    k.chest(X0 + 12, 29, Z0 + 5, 'west').chest(8, 7, 5, 'south')
    return k.edge().settle()


# 6. The ink works

SQUID = ['...bbb...', '..bbbbb..', '..bbbbb..', '..bwbwb..', '..bbbbb..', '..bbbbb..', '.b.b.b.b.', '.b.b.b.b.', 'b..b.b..b']


def ink_works(c):
    """An ink bottle as big as a ship fell over and came to lie across the roofs of the ink works, and nobody has lifted it since. Ink runs out of its neck over three basins into the street.
    A jetty leads out over the ink inside, with a boat, and there is a seat on top of the bottle. The cork stands in the street and sells pens."""
    k = Street(c.build('library_town_06', (48, 34, 48), 'the ink works. The bottle fell over before anybody came and has been running out ever since')).pave(
        lambda x, z: CUT if (x // 2 + z // 2) % 3 == 0 else SAND)
    INKY, WET, CLEAR_, SHINE = 'blue_concrete', 'blue_stained_glass', 'light_blue_stained_glass', 'white_stained_glass'
    WOOD, CORK, LEVEL = 'stripped_jungle_wood', 'brown_mushroom_block', 14

    # the houses it fell on
    k.house(3, 3, 13, 13, 3, kinds=('store', 'work', 'home'), plan={'n': 'shop door', 'w': 'win bench', 'n1': 'balcony win', 'w1': 'box win', 'n2': 'win box', 'w2': 'balcony win', 'e': 'cat', 'e1': '-', 'e2': 'win', 's': '-', 's1': '-', 's2': '-'})
    k.house(3, 14, 13, 35, 2, kinds=('work', 'store'), sides='wes', cloth=(INK, 'white_wool'), plan={'w': 'green door shop win', 'w1': 'win balcony box win', 'e': 'arch win win arch', 'e1': 'win', 's': '-', 's1': '-'})
    k.house(16, 3, 28, 11, 1, kinds=('work',), cloth=(SEA, 'white_wool'), way_up=False, plan={'n': 'shop win door', 's': 'arch win win'})
    k.house(31, 3, 44, 12, 2, kinds=('home', 'read'), plan={'n': 'win shop door', 'e': 'win bench', 'n1': 'loggia box win', 'e1': 'win balcony', 's': 'door win', 's1': 'balcony win', 'w': 'cat', 'w1': '-'})
    k.house(3, 37, 24, 45, 1, kinds=('work',), way_up=False, cloth=(INK, 'white_wool'), plan={'s': 'door shop win green', 'w': 'bench win', 'n': 'win', 'e': 'arch'})

    # the bottle
    AX, AY, AZ, SX, SY = 5.5, 19.0, 24, 27 / math.hypot(27, 4), -4 / math.hypot(27, 4)

    def reach(t):
        if t < 1:
            return 8.7
        if t <= 25:
            return 9.5
        if t <= 31:
            return 4.4 + 5.1 * (0.5 + 0.5 * math.cos(math.pi * (t - 25) / 6))
        return 4.4 if t < 36.5 else 5.4

    body = set()
    for x in range(2, 47):
        for y in range(5, 32):
            for z in range(14, 35):
                t = (x - AX) * SX + (y - AY) * SY
                r = math.hypot((x - AX) * SY - (y - AY) * SX, z - AZ)
                if -0.3 <= t <= 38.6 and r <= reach(t):
                    body.add((x, y, z))
    shell = {p for p in body if any((p[0] + a, p[1] + b, p[2] + d) not in body for a, b, d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))}
    mouth = {p for p in shell if (p[0] - AX) * SX + (p[1] - AY) * SY > 37 and math.hypot((p[0] - AX) * SY - (p[1] - AY) * SX, p[2] - AZ) < 3.6}
    # the stone it lies in: three ribs with an arch, between them the big workshop
    floor_ = {}
    for x, y, z in body:
        floor_[(x, z)] = min(y, floor_.get((x, z), 99))
    for x0 in (16, 23, 30):
        for x in (x0, x0 + 1):
            for z in range(14, 35):
                top = floor_.get((x, z), 0)
                d = abs(z - AZ)
                for y in range(1, max(top, 0)):
                    if d <= 2 and y <= 5 - (d == 2) or 5 <= d <= 7 and y <= 4 - (d != 6):
                        continue
                    k.set(x, y, z, PIER if d in (3, 4, 8, 9) and y < 5 else WHITE)
    for p in body:
        t, up = (p[0] - AX) * SX + (p[1] - AY) * SY, p[1]
        if p in mouth or p not in shell:
            k.set(*p, 'air' if up > LEVEL else 'water' if up == LEVEL and t < 28 else WET if up == LEVEL else INKY)
        else:
            k.set(*p, WET if up <= LEVEL else SHINE if 2 < t < 23 and abs(abs(p[2] - AZ) - 5) < 1.1 else CLEAR_)
    for side in (-1, 1):  # its label, with the one who made the ink
        for i in range(13):
            for j in range(13):
                x = 12 + i
                y = round(AY + (x - AX) * SY / SX) + 6 - j
                cell = SQUID[j - 2][i - 2] if 2 <= i < 11 and 2 <= j < 11 else 'e' if i in (0, 12) or j in (0, 12) else '.'
                for z in range(AZ + side * 5, AZ + side * 11, side):
                    if (x, y, z) in shell:
                        k.set(x, y, z, {'b': INKY, 'w': 'white_concrete', '.': 'white_concrete', 'e': 'honeycomb_block'}[cell])
    for y in (11, 12, 13):  # wedges, so that it does not roll on
        for x in (8, 9, 10):
            for side in (-1, 1):
                n = 0
                for d in range(3, 13):
                    if (x, y, AZ + side * d) not in body and n < 14 - y:
                        k.set(x, y, AZ + side * d, WOOD)
                        n += 1

    # in at the bottom, out over the ink and up through the glass
    for y in range(11, 18):
        for z in range(21, 32):
            for x in (4, 5):
                if (x, y, z) not in body:
                    k.set(x, y, z, 'birch_planks' if y == 14 and 21 < z < 27 else 'birch_fence' if z == 22 and y < 16 or z == 26 and y < 14 and x == 5 else 'air')
    k.flight(4, 11, 30, 'north', 4, 1, 'birch_stairs')
    k.air(4, 15, 23, 8, 17, 25).fill(4, 14, 22, 4, 14, 26, 'birch_planks')
    for x in range(6, 23):
        for z in (23, 24, 25):
            if (x, LEVEL, z) in body:
                k.set(x, LEVEL, z, 'birch_planks')
        if x % 4 == 1 and x > 8:
            for z in (23, 25):
                k.set(x, LEVEL + 1, z, 'birch_fence').set(x, LEVEL + 2, z, 'lantern' if z == 23 else 'birch_slab[type=bottom]')
    k.fill(20, LEVEL, 21, 23, LEVEL, 27, 'birch_planks').fill(22, 15, 24, 22, 27, 24, WOOD).ladder(21, 24, 15, 27, 'west')
    k.table(20, 15, 21, 3, 1, 'birch').set(20, 16, 21, OPEN).set(22, 16, 21, 'decorated_pot').chair(21, 15, 22, 'north', 'birch_stairs')
    k.fill(13, LEVEL, 28, 17, LEVEL, 30, 'birch_planks').fill(12, LEVEL, 29, 18, LEVEL, 29, 'birch_planks')  # the boat
    for x, z, way in ((12, 29, 'west'), (18, 29, 'east')):
        k.set(x, 15, z, 'birch_stairs[facing=%s,half=bottom]' % way)
    for x in range(13, 18):
        for z, way in ((28, 'north'), (30, 'south')):
            k.set(x, 15, z, 'birch_trapdoor[facing=%s,half=bottom,open=true]' % BACK[way])
    k.set(15, 15, 29, 'birch_slab[type=bottom]').set(16, 15, 29, 'decorated_pot')
    k.note(10, 15, 25, 'The bottle', 'It fell over before we came. We have not lifted it.', 'The ink inside is deep enough to row on. Nobody has found the other end of the stain.', facing='north')
    for x in range(14, 24):
        for z in range(21, 28):
            top = max((y for y in range(20, 30) if (x, y, z) in body), default=20)
            if x < 23:
                k.fill(x, top + 1, z, x, 27, z, 'birch_planks' if top > 25 else 'birch_fence').set(x, 27, z, 'birch_planks')
                if x == 14 or z in (21, 27) or x == 22:
                    k.set(x, 28, z, 'birch_fence')
    k.air(21, 24, 24, 21, 28, 24).ladder(21, 24, 24, 27, 'west').fill(22, 24, 24, 22, 28, 24, WOOD)
    k.bench(15, 28, 26, 'north', 4, 'birch_stairs').table(16, 28, 24, 2, 1, 'birch').set(16, 29, 24, OPEN).set(17, 29, 24, 'potted_fern')
    for x, z in ((14, 21), (19, 21), (14, 27), (19, 27)):
        k.fill(x, 28, z, x, 31, z, 'birch_fence')
    for x in range(13, 21):
        for z in range(20, 29):
            k.set(x, 32, z, (INK, 'white_wool')[(x // 2) % 2])

    # how it runs out: three basins down the street
    for y in range(6, 14):
        x0 = 43 if y > 11 else 44
        k.fill(x0, y, 22, 44, y, 26, INKY).fill(45, y, 23, 45, y, 25, WET)
    for z0, z1, rim in ((18, 30, 6), (31, 36, 4), (37, 43, 2)):
        for x in range(38, 47):
            for z in range(z0, z1 + 1):
                edge = x in (38, 46) or z == z1 or z == z0 == 18
                if edge:
                    k.fill(x, 1, z, x, rim - 1, z, ASH).set(x, rim, z, WHITE)
                else:
                    k.fill(x, 1, z, x, rim - 2, z, ASH if x == 45 else INKY).set(x, rim - 1, z, 'water')
        if z1 < 43:
            k.fill(41, rim - 1, z1, 43, rim, z1, INKY).set(42, rim, z1, WET).fill(41, rim - 2, z1 + 1, 43, rim - 1, z1 + 1, WET).fill(41, 1, z1 + 1, 43, rim - 2, z1 + 1, INKY)
    k.fill(38, 0, 18, 45, 0, 43, INKY)
    for z in (19, 23, 27):  # where the town gets its ink
        k.air(46, 1, z, 46, 4, z + 2).set(46, 4, z, 'smooth_quartz_stairs[facing=north,half=top]').set(46, 4, z + 2, 'smooth_quartz_stairs[facing=south,half=top]').set(46, 4, z + 1, INKY)
        k.fill(46, 2, z + 1, 46, 3, z + 1, 'blue_stained_glass_pane').set(46, 1, z + 1, 'water_cauldron[level=3]').set(46, 1, z, 'decorated_pot').set(46, 1, z + 2, 'barrel[facing=up]')
    for z in (18, 22, 26, 30, 36):
        k.fill(46, 1, z, 46, 5 if z < 31 else 3, z, PIER)
    k.air(46, 1, 31, 46, 2, 35)
    k.bench(46, 1, 32, 'east', 3, 'birch_stairs')
    k.fill(40, 0, 44, 43, 0, 46, INKY).set(44, 0, 45, INKY).set(39, 0, 45, INKY).set(41, 0, 47, INKY).set(42, 0, 47, INKY)
    for i, (x, z) in enumerate(((37, 20), (37, 23), (37, 26), (37, 33), (37, 38), (37, 41))):
        k.set(x, 1, z, ('barrel[facing=up]', 'water_cauldron[level=3]', 'decorated_pot')[i % 3])
    k.flight(37, 1, 34, 'north', 5, 1, 'smooth_sandstone_stairs')
    k.set(37, 5, 29, CUT)

    # the workshop under the bottle
    for x, z in ((19, 18), (27, 30), (27, 17), (20, 30)):
        k.drum(x, 1, 2, z, 1.6, 'jungle_planks', inside='water').disc(x, 1, z, 1, INKY).disc(x, 2, z, 0.6, 'water')
    for x, z in ((19, 23), (26, 25)):
        k.table(x, 1, z, 3, 2, 'birch').set(x, 2, z, 'decorated_pot').set(x + 1, 2, z + 1, OPEN).set(x + 2, 2, z, 'potted_fern').set(x + 1, 2, z, 'light_weighted_pressure_plate')
    for x, z in ((33, 16), (33, 32), (34, 20), (34, 28)):
        k.crates(x, 1, z, 5, ('barrel[facing=up]', 'barrel[facing=west]', 'decorated_pot', 'jungle_planks'), 1)
    for x in (19, 27):
        for z in (21, 27):
            k.chain(x, floor_[(x, z)] - 3, z).set(x, floor_[(x, z)] - 4, z, 'lantern[hanging=true]')
    k.chest(34, 1, 24, 'west')

    # the cork, which sells pens
    for y in range(1, 9):
        r = 3.7 + 0.16 * y
        k.disc(31, y, 40, r, CORK, inner=0 if y in (7, 8) else r - 1)
        if y < 7:
            k.disc(31, y, 40, r - 1.2, 'air')
    for x0, x1, z0, z1 in ((30, 32, 35, 37), (30, 32, 43, 45), (26, 28, 39, 41)):
        k.air(x0, 1, z0, x1, 4, z1)
    k.fill(30, 1, 44, 32, 1, 44, 'jungle_planks').set(30, 2, 44, OPEN).set(32, 2, 44, 'decorated_pot').set(31, 2, 44, SHUT % 3).awning(31, 5, 44, 'south', 5, (INK, 'white_wool'))
    k.fill(34, 1, 39, 34, 3, 41, HOLE).set(34, 2, 40, ROLL).ladder(33, 42, 1, 8, 'north', CORK).air(33, 9, 42, 33, 10, 42)
    for a in range(24):
        x, z = round(31 + 4.5 * math.sin(a * TAU / 24)), round(40 + 4.5 * math.cos(a * TAU / 24))
        if k.empty(x, 9, z) and not k.empty(x, 8, z) and (x, z) not in ((33, 42), (33, 43), (34, 42)):
            k.set(x, 9, z, 'jungle_fence')
    k.chair(30, 9, 40, 'east', 'birch_stairs').chair(32, 9, 39, 'west', 'birch_stairs').set(31, 6, 40, 'lantern[hanging=true]')
    k.note(29, 1, 38, 'This cork', 'It has been standing here for years.', 'If you know the bottle it belongs to, please tell the desk.', facing='south')

    # from roof to roof, and washing that will never be white again
    k.air(9, 11, 13, 9, 12, 14).air(6, 6, 35, 6, 7, 35).fill(5, 5, 36, 7, 5, 36, SAND).fill(5, 6, 37, 7, 6, 37, 'air')
    k.air(12, 6, 7, 13, 7, 7).fill(14, 5, 6, 15, 5, 8, SAND).air(16, 6, 6, 16, 6, 8).air(28, 6, 6, 28, 6, 8).fill(29, 5, 6, 30, 5, 8, SAND).air(31, 6, 7, 32, 7, 7)
    for z in (5, 9):
        k.fill(14, 5, z, 15, 5, z, WHITE).fill(14, 6, z, 15, 6, z, 'warped_fence').fill(29, 5, z, 30, 5, z, WHITE).fill(29, 6, z, 30, 6, z, 'warped_fence')
    for x in (4, 8):
        k.set(x, 6, 36, 'warped_fence').set(x, 5, 36, WHITE)
    k.terrace(17, 4, 27, 10, 6, 'pots bench').terrace(32, 4, 43, 11, 11, 'pots bench').terrace(4, 4, 12, 12, 16, 'pots line').terrace(12, 38, 23, 44, 6, 'pots bench')
    for (x, z0, z1, y) in ((26, 11, 14, 5),):
        k.fill(x, y, z0 + 1, x, y, z1 - 1, 'iron_chain[axis=z]')
    for i, x in enumerate(range(15, 26)):  # blue, all of it
        k.soft(x, 9, 41, 'iron_chain[axis=x]')
        if i % 3:
            k.soft(x, 8, 41, 'blue_wool' if i % 2 else INKY).soft(x, 7, 41, 'light_blue_wool' if i % 2 else INKY)
    k.fill(14, 6, 41, 14, 9, 41, 'birch_fence').fill(26, 1, 41, 26, 9, 41, 'birch_fence')
    k.chest(12, 6, 32, 'west')
    return k.edge().settle()


# 7. The glue kitchen

def glue_kitchen(c):
    """A blue glazed pot as big as a house, full of glue that has boiled over. No fire keeps it warm: four mirrors on the roofs round it turn the sun on it. The glue runs down to the street,
    where a bench is stuck in it, and one can slide down along it. Under the glue lies the room where they test it, with the furniture on the ceiling."""
    k = Street(c.build('library_town_07', (48, 35, 48), 'the glue kitchen. Four mirrors keep the pot warm and it has boiled over')).pave(
        lambda x, z: SAND if (x * x // 7 + z * z // 7) % 3 else CUT)
    CX = CZ = 24
    GLUE, GLAZE, DEEP, WOOD = 'honey_block', 'light_blue_concrete', 'blue_concrete', 'stripped_jungle_wood'
    FORM = {8: 6.2, 9: 7.5, 10: 8.6, 11: 9.5, 12: 10.1, 13: 10.5, 14: 10.7, 15: 10.7, 16: 10.5, 17: 10.1, 18: 9.5, 19: 8.9, 20: 8.3, 21: 7.9, 22: 7.8, 23: 8.2, 24: 9.0, 25: 9.5}
    polar = lambda x, z: (math.hypot(x - CX, z - CZ), math.atan2(x - CX, CZ - z) % TAU)  # noqa: E731
    around = lambda r, a: (round(CX + r * math.sin(a)), round(CZ - r * math.cos(a)))  # noqa: E731

    # the kitchen under it: two rings of arches
    for x in range(12, 37):
        for z in range(12, 37):
            r, a = polar(x, z)
            if r <= 11.4:
                k.set(x, 7, z, WHITE).set(x, 0, z, CUT if int(r) % 2 else SAND)
                if r > 10.4:
                    k.set(x, 6, z, WHITE)
            elif r <= 12.4:
                out = 'north' if abs(z - CZ) >= abs(x - CX) and z < CZ else 'south' if abs(z - CZ) >= abs(x - CX) else 'west' if x < CX else 'east'
                k.set(x, 7, z, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[out])
    for n, r0 in ((12, 10.6), (8, 5.6)):
        for i in range(n):
            x, z = around(r0, (i + 0.5) * TAU / n)
            k.set(x, 1, z, CARVED).fill(x, 2, z, x, 6, z, PIER)
            for dx, dz in DIRS.values():
                if polar(x + dx, z + dz)[0] < 11.4 and abs(polar(x + dx, z + dz)[0] - r0) < 0.9:
                    k.soft(x + dx, 6 if r0 < 9 else 5, z + dz, 'smooth_quartz_stairs[facing=%s,half=top]' % next(w for w, d in DIRS.items() if d == (-dx, -dz)))
    for i, (r0, a0) in enumerate(((8.4, 0.5), (8.4, 1.6), (8.4, 2.5), (8.4, 3.7), (8.4, 4.6), (8.4, 5.7))):
        x, z = around(r0, a0)
        if i % 2:
            k.fill(x, 1, z, x + 1, 1, z, 'birch_slab[type=top]').set(x, 2, z, 'decorated_pot').set(x + 1, 2, z, k.rng.choice((OPEN, 'potted_fern', SHUT % 2)))
        else:
            k.fill(x, 1, z, x + 1, 1, z, BALE).set(x, 2, z, BALE)
        k.set(*around(7.6, a0 + 0.4)[:1], 6, around(7.6, a0 + 0.4)[1], 'lantern[hanging=true]')
    for a0 in (0.2, 2.1, 4.1):
        x, z = around(3.9, a0)
        k.set(x, 1, z, 'cauldron').set(x, 2, z, 'jungle_trapdoor[facing=north,half=bottom,open=false]') if a0 > 3 else k.set(x, 1, z, 'water_cauldron[level=3]')

    # the pot, with the room for tests in it and the glue on top
    for y, big in FORM.items():
        for x in range(12, 37):
            for z in range(12, 37):
                r, a = polar(x, z)
                if r > big:
                    continue
                if y == 25:
                    if r > 6.9:
                        k.set(x, y, z, WHITE if r > 8.4 else GLAZE)
                    elif r > 5.9:
                        k.set(x, y, z, 'birch_slab[type=bottom]')
                elif y == 8 or r > big - 1.3:
                    petal = abs(((a * 8 / TAU) % 1) - 0.5) * 2
                    k.set(x, y, z, WHITE if y in (8, 20) else DEEP if y in (18, 21) else DEEP if 9 <= y <= 16 and petal < (16.4 - y) / 8.5 else 'white_concrete' if 9 <= y <= 17 and petal < (16.4 - y) / 8.5 + 0.24 else GLAZE)
                elif y > 19:
                    k.set(x, y, z, 'ochre_froglight' if y == 20 and (x % 5 == 2 and z % 5 == 1) else GLUE)
                else:
                    k.air(x, y, z, x, y, z)
    for side in (-1, 1):  # two ears
        for x in range(8, 17):
            for y in range(13, 24):
                r = math.hypot(x - 12.4, (y - 18.6) * 0.92)
                if 2.6 <= r <= 4.3:
                    px = x if side < 0 else 2 * CX - x
                    k.fill(px, y, 23, px, y, 25, GLAZE if r < 3.6 else DEEP)
    # the test room under the glue: whatever held is still up there
    k.spiral(CX, CZ, 1, 8, 'birch_slab', WOOD, r=2)
    for x in range(14, 35):
        for z in range(14, 35):
            r, a = polar(x, z)
            if r < FORM[9] - 1.3 and k.empty(x, 8, z) is False and r > 2.6:
                k.set(x, 8, z, 'birch_planks')
    for x, z in ((19, 21), (27, 27), (26, 19)):
        k.fill(x, 19, z, x + 1, 19, z, 'birch_fence').fill(x, 18, z, x + 1, 18, z, 'birch_slab[type=bottom]').set(x - 1, 19, z, 'birch_stairs[facing=west,half=top]').set(x + 2, 19, z, 'birch_stairs[facing=east,half=top]')
    for x, z, block in ((21, 27, 'barrel[facing=down]'), (22, 27, 'barrel[facing=down]'), (24, 18, 'bookshelf'), (29, 23, 'loom[facing=south]'), (19, 25, 'crafting_table'), (22, 20, 'jungle_planks')):
        k.set(x, 19, z, block)
    for i in range(10):
        a = i * TAU / 10 + 0.2
        for y in (11, 13, 15):
            x, z = around(FORM[y] - 1.9, a + y)
            if k.empty(x, y, z) and i % 2:
                k.set(x, y, z, 'birch_stairs[facing=%s,half=%s]' % (('north', 'east', 'south', 'west')[i % 4], 'top' if y == 13 else 'bottom') if y != 15 else HOLE)
    for a in (0.8, 1.9, 2.9, 3.9, 5.0):
        x, z = around(5.4, a)
        k.set(x, 9, z, 'birch_fence').set(x, 10, z, 'lantern')
    k.bench(22, 9, 29, 'north', 3, 'birch_stairs')
    k.note(26, 9, 28, 'Test room', 'Everything on the ceiling has passed.', 'The chair on the wall is a visitor. We have asked him not to move.', facing='north')
    k.chest(24, 9, 19, 'south')

    # what runs over
    for a0, n, wide in ((0.5, 4, 1), (1.35, 6, 1), (2.05, 5, 0), (2.75, 9, 1), (3.5, 26, 1), (4.1, 13, 1), (4.75, 6, 0), (5.35, 9, 1), (5.9, 5, 0)):
        for j in range(n):
            y = 26 - j
            if y < 1:
                break
            r = max(FORM.get(max(8, min(25, y)), 0), 10.7 if y < 15 else 0) + 0.9
            if y == 26:
                r = 8.6
            thin = wide and j > n * 0.55 and n < 26
            for s in range(-2 if n > 20 else -1, 3 if n > 20 else 2):
                if (not wide or thin) and s:
                    continue
                for q in (r, r - 0.8) if y > 14 else (r,):
                    x, z = around(q, a0 + s * 0.095)
                    if k.empty(x, y, z) or y == 26:
                        k.set(x, y, z, GLUE)
    PX, PZ = around(12.5, 3.5)
    for x in range(PX - 9, PX + 10):
        for z in range(PZ - 5, 48):
            d = math.hypot((x - PX) * 0.8, (z - PZ - 4) * 0.95) + 0.9 * math.sin(x * 1.3 + z * 0.8)
            if d < 5.2 and k.get(x, 0, z):
                k.set(x, 0, z, GLUE)
            if d < 2.6 and z < PZ + 4 and k.empty(x, 1, z):
                k.set(x, 1, z, GLUE)
    k.bench(PX - 4, 1, PZ + 6, 'south', 3, 'birch_stairs').set(PX + 3, 1, PZ + 7, 'jungle_slab[type=bottom]').set(PX + 5, 1, PZ + 6, 'jungle_slab[type=bottom]')
    k.note(PX + 7, 1, PZ + 6, 'Fresh glue', 'If you are reading this from the glue, help comes at four.', 'Please leave the sandals. They are holding something.', facing='south')

    # the brush, and the gallery one stirs from
    k.limb([(27, 21, 21), (17.4, 31.6, 30.6)], 1.5, 1.3, WOOD).limb([(19, 29.8, 29), (18.4, 30.6, 29.6)], 2.0, 2.0, DEEP)
    for x in range(8, 41):
        for z in range(8, 41):
            r, a = polar(x, z)
            if (a > 5.25 or a < 2.5) and 11.0 < r <= 13.2 and k.empty(x, 15, z):
                k.set(x, 15, z, 'birch_planks')
                if r > 12.3:
                    k.set(x, 16, z, 'birch_fence')
    for i in range(9):
        a = 5.4 + i * 0.42
        x, z = around(12.6, a)
        for y in range(14, 0, -1):
            if not k.empty(x, y, z):
                break
            k.set(x, y, z, 'jungle_fence' if y > 1 else CUT)
    k.fill(13, 15, 11, 18, 15, 13, 'birch_planks').air(13, 16, 11, 18, 18, 12).fill(14, 16, 10, 17, 16, 10, 'birch_fence').fill(14, 15, 10, 17, 15, 10, 'birch_slab[type=top]')
    k.air(19, 16, 11, 31, 20, 12)
    k.flight(19, 16, 11, 'east', 10, 2, 'birch_stairs')
    for x in range(20, 29):
        for z in (11, 12):
            if x % 3 == 0:
                for y in range(x - 19 + 14, 15, -1):
                    k.soft(x, y, z, 'birch_fence')
    k.fill(29, 25, 11, 31, 25, 17, 'birch_planks')
    for z in range(11, 17):
        k.set(31, 26, z, 'birch_fence')
    k.fill(29, 26, 11, 31, 26, 10, 'air').fill(29, 25, 10, 31, 25, 10, 'birch_slab[type=top]').fill(29, 26, 10, 31, 26, 10, 'birch_fence').fill(31, 16, 11, 31, 24, 11, 'birch_fence')
    for x in range(12, 37):
        for z in range(12, 37):
            r, a = polar(x, z)
            if 8.7 < r <= 9.5 and k.empty(x, 26, z) and not (28 < x < 32 and z < 20):
                k.set(x, 26, z, 'birch_fence')
    k.fill(22, 25, 24, 24, 25, 26, 'birch_planks').set(22, 26, 25, 'birch_stairs[facing=west,half=bottom]').set(24, 26, 26, 'decorated_pot')

    # the houses, each with a mirror
    k.house(3, 3, 13, 13, 3, kinds=('store', 'work', 'home'), plan={'n': 'win door', 'w': 'shop win', 'n1': 'win balcony', 'w1': 'box win', 'n2': 'loggia win', 'w2': 'win balcony', 'e': 'cat', 'e1': 'win', 'e2': 'box', 's1': 'win', 's2': 'win box', 's': '-'})
    k.house(34, 3, 44, 13, 2, kinds=('work', 'home'), cloth=(SEA, 'white_wool'), plan={'n': 'door shop', 'e': 'win bench', 'n1': 'box win', 'e1': 'balcony win', 'w': 'cat', 'w1': 'win', 's': '-', 's1': 'win box'})
    k.house(3, 34, 13, 44, 2, kinds=('food', 'home'), cloth=('yellow_wool', 'white_wool'), plan={'s': 'shop door', 'w': 'green win', 's1': 'win loggia', 'w1': 'win box', 'e': 'win', 'e1': 'balcony', 'n': '-', 'n1': 'win'})
    k.house(34, 34, 44, 44, 3, kinds=('work', 'store', 'home'), plan={'s': 'door win', 'e': 'win shop', 's1': 'balcony win', 'e1': 'win box', 's2': 'win box', 'e2': 'loggia win', 'w': 'win', 'w1': 'box', 'w2': 'balcony', 'n': '-', 'n1': 'win', 'n2': 'win'})
    k.house(15, 3, 32, 8, 1, kinds=('work',), way_up=False, cloth=('yellow_wool', 'white_wool'), plan={'n': 'win shop door shop', 's': 'arch win win arch', 'e': 'cat', 'w': '-'})
    k.house(3, 15, 8, 32, 1, kinds=('store',), way_up=False, plan={'w': 'arch bench green arch', 'e': 'arch win win arch', 'n': '-', 's': '-'})
    k.house(39, 15, 44, 32, 1, kinds=('food',), way_up=False, cloth=(SEA, 'white_wool'), plan={'e': 'shop arch shop door', 'w': 'arch win win arch', 'n': '-', 's': '-'})
    k.terrace(16, 4, 31, 7, 6, 'pots bench shade').terrace(4, 16, 7, 31, 6, 'pots line').terrace(40, 16, 43, 31, 6, 'pots bench')
    for x, y, z in ((14, 5, 5), (33, 5, 5), (5, 5, 14), (39, 5, 14), (42, 5, 33)):  # from roof to roof
        a, b = (0, 1) if x in (14, 33) else (1, 0)
        k.fill(x - a, y, z - b, x + a, y, z + b, SAND).air(x - 2 * b, 6, z - 2 * a, x + 2 * b, 7, z + 2 * a)

    def mirror(mx, my, mz, roof):
        d = math.hypot(CX - mx, CZ - mz)
        n = ((CX - mx) / d * 0.92, 0.39, (CZ - mz) / d * 0.92)
        k.fill(mx, roof + 1, mz, mx, my, mz, WOOD).fill(mx - 1, roof + 1, mz - 1, mx + 1, roof + 1, mz + 1, 'jungle_slab[type=bottom]').set(mx, roof + 1, mz, WOOD)
        for x in range(mx - 6, mx + 7):
            for y in range(my - 6, my + 7):
                for z in range(mz - 6, mz + 7):
                    p = (x - mx, y - my, z - mz)
                    u = sum(i * j for i, j in zip(p, n))
                    r = math.sqrt(max(0, sum(i * i for i in p) - u * u))
                    if abs(u - 0.6) <= 0.62 and r <= 4.4:
                        k.set(x, y, z, 'gold_block' if r > 3.5 else 'white_concrete' if 0.8 < p[1] + r < 2.6 and r > 1.4 else 'iron_block')

    mirror(8, 21, 8, 15)
    mirror(39, 16, 8, 10)
    mirror(8, 16, 39, 10)
    mirror(39, 21, 39, 15)
    k.air(34, 16, 33, 35, 17, 34).fill(33, 15, 32, 35, 15, 33, 'birch_planks')
    k.chest(4, 16, 12, 'east')

    return k.edge().settle()


# 8. The baths

def reading_baths(c):
    """The baths, where nobody may read. A page as big as a house has been folded into a paper boat and floats in the pool. Whoever goes in by the little door finds out why: the boat is full of
    readers. Blue domes stand along the pool, striped cabins on its sides and a tower to dive from."""
    k = Street(c.build('library_town_08', (48, 32, 48), 'the baths. Nobody may read in them, so somebody has folded the page into a boat')).pave(
        lambda x, z: CUT if x % 4 == 0 or z % 4 == 0 else SAND)
    PAPER, LINE, BLUE, HONEY, WOOD = 'white_concrete', 'light_blue_concrete', 'blue_concrete', 'honeycomb_block', 'stripped_jungle_wood'
    ZC = 26

    # what the deck stands on: rooms to the four streets
    k.house(3, 3, 44, 15, 1, roof=False, sides='new', kinds=('store',), plan={'n': 'win shop bench door green shop win arch cat', 'e': 'win door', 'w': 'bench win'})
    k.house(3, 16, 8, 35, 1, roof=False, sides='w', kinds=('home',), plan={'w': 'arch win shop green'}, cloth=(SEA, 'white_wool'))
    k.house(39, 16, 44, 35, 1, roof=False, sides='e', kinds=('work',), plan={'e': 'shop win arch bench'}, cloth=('yellow_wool', 'white_wool'))
    k.house(3, 36, 18, 44, 1, roof=False, sides='sw', kinds=('home',), plan={'s': 'win shop door', 'w': 'win cat'})
    k.house(29, 36, 44, 44, 1, roof=False, sides='se', kinds=('work',), plan={'s': 'door win green', 'e': 'win bench'})
    k.fill(19, 1, 36, 28, 5, 41, SAND)
    k.flight(20, 1, 46, 'north', 5, 8, 'smooth_quartz_stairs', under=SAND)
    for x in (19, 28):
        k.fill(x, 1, 42, x, 5, 45, WHITE).set(x, 6, 45, CARVED).set(x, 7, 45, 'decorated_pot')
    for x in range(3, 45):
        for z in range(3, 45):
            if not k.empty(x, 5, z) and not (18 < x < 29 and z > 41):
                k.set(x, 5, z, 'cut_sandstone' if (x + z) % 2 else SAND)
                if x in (3, 44) or z in (3, 44):
                    k.set(x, 5, z, WHITE).set(x, 6, z, CARVED if (x - 3) % 5 == 0 and z in (3, 44) or (z - 4) % 5 == 0 and x in (3, 44) else 'warped_fence')

    # the pool
    for x in range(9, 39):
        for z in range(16, 36):
            d = min(x - 9, 38 - x, z - 16, 35 - z)
            k.set(x, 0, z, BLUE if d == 0 or d == 2 else LINE if (x // 2 + z // 2) % 2 else PAPER).fill(x, 1, z, x, 5, z, 'water')
    k.fill(32, 2, 36, 36, 3, 36, 'glass').fill(14, 2, 36, 17, 3, 36, 'glass')
    for z in (20, 21, 22, 29, 30, 31):
        k.fill(8, 2, z, 8, 3, z, 'glass').fill(39, 2, z, 39, 3, z, 'glass')
    for i in range(3):  # steps to walk in by
        k.fill(10, 1, 35 - i, 16, 4 - i, 35 - i, 'smooth_quartz').fill(10, 5 - i, 35 - i, 16, 5 - i, 35 - i, 'smooth_quartz_stairs[facing=south,half=bottom,waterlogged=true]')

    # the paper boat
    def words(x, y):
        """The page was written on before it was folded: lines with gaps between the words."""
        return LINE if y % 4 == 0 and (x + y * 2) % 11 else PAPER

    def kite(u, w, a, b):
        return a > 0.3 and b > 0.2 and abs(u) / a + abs(w) / b <= 1

    for x in range(4, 45):
        for z in range(18, 35):
            u, w = x - 24, z - ZC
            for y in range(3, 30):
                t = (y - 3) / 7
                a, b = 10.6 + 6.4 * min(1, t) + 3.6 * max(0, t - 1), 2.6 + 4.4 * min(1, t)
                q = (24.6 - y) / 18.6
                if 6 <= y and kite(u, w, 14.2 * q, 4.2 * q + 0.55):
                    room = kite(u, w, 14.2 * q - 2.4, 4.2 * q - 0.5)
                    k.set(x, y, z, ('birch_planks' if y == 13 else 'air') if room else words(x, y))
                elif y <= 9.6 + 5.4 * (abs(u) / 19) ** 2 and kite(u, w, a, b):
                    room = y > 5 and kite(u, w, a - 2.4, b - 1.15)
                    k.set(x, y, z, 'air' if room else 'birch_planks' if y == 5 and kite(u, w, a - 2.4, b - 1.15) else words(x, y))
    k.fill(24, 5, 16, 24, 5, 20, 'birch_planks').air(24, 6, 19, 24, 7, 23).set(23, 6, 16, 'birch_fence').set(25, 6, 16, 'birch_fence').set(23, 7, 16, 'lantern')
    k.fill(25, 6, ZC, 25, 13, ZC, WOOD).ladder(26, ZC, 6, 13, 'east')
    for u in (-9, -8, 8, 9):
        for w in (-1, 0, 1):
            for y in (6, 7, 8):
                if k.get(24 + u, y, ZC + w) in (None, 'air', 'minecraft:air'):
                    k.set(24 + u, y, ZC + w, HOLE if y == 8 or abs(u) == 8 and w else k.roll())
    k.air(16, 6, ZC, 16, 7, ZC)
    k.table(21, 6, ZC, 2, 1, 'birch').set(21, 7, ZC, OPEN).set(22, 7, ZC, SHUT % 3).chair(22, 6, ZC + 1, 'north', 'birch_stairs').chair(21, 6, ZC - 1, 'south', 'birch_stairs')
    k.set(28, 6, ZC, 'white_wool').set(28, 7, ZC, 'potted_fern').set(23, 6, ZC + 2, 'light_blue_carpet').set(24, 6, ZC + 2, 'light_blue_carpet')
    k.set(23, 12, ZC, 'lantern[hanging=true]').set(27, 12, ZC, 'lantern[hanging=true]')
    k.set(19, 14, ZC, HOLE).set(19, 15, ZC, k.roll()).set(21, 14, ZC, 'birch_slab[type=top]').set(21, 15, ZC, OPEN).chair(21, 14, ZC + 1, 'north', 'birch_stairs').set(29, 14, ZC, 'potted_fern')
    for z in range(20, 33):
        for x in (24, 27):
            if k.state(x, 15, z).endswith('concrete'):
                k.set(x, 15, z, 'glass')
    k.note(22, 6, ZC + 2, 'Towels', 'There are no scrolls in here. Please do not look.', 'Nobody may read in the baths. So somebody folded the page.', facing='north')
    k.chest(27, 6, ZC + 1, 'west')

    # three domes and what lies between them
    for n, cx in enumerate((9, 24, 38)):
        cz, r = 8, 4.6
        k.drum(cx, 6, 10, cz, r, WHITE).disc(cx, 5, cz, 3.6, (LINE, PAPER)[n % 2])
        k.disc(cx, 10, cz, r + 0.9, 'smooth_quartz_slab[type=top]', inner=r)
        for x in range(cx - 5, cx + 6):
            for z in range(cz - 5, cz + 6):
                for y in range(10, 17):
                    d = math.hypot(x - cx, z - cz, (y - 10) * 0.98)
                    if d <= 4.9 and d > 3.75:
                        glass = (x * 7 + y * 5 + z * 3) % 9 == 0 and 11 < y < 15
                        k.set(x, y, z, 'white_stained_glass' if glass else BLUE if y == 10 else LINE)
                    elif d <= 3.75:
                        k.set(x, y, z, 'air')
        k.set(cx, 15, cz, HONEY).set(cx, 16, cz, 'lightning_rod[facing=up]')
        k.air(cx, 6, cz + 3, cx, 8, cz + 6).set(cx, 9, cz + 5, TILE + '_stairs[facing=north,half=bottom]')
        for s in (-1, 1):
            k.set(cx + s, 9, cz + 5, TILE + '_stairs[facing=north,half=bottom]')
        for x in range(cx - 4, cx + 5):
            for z in range(cz - 4, cz + 5):
                d = math.hypot(x - cx, z - cz)
                if d <= 2.4:
                    k.set(x, 5, z, 'water').set(x, 4, z, BLUE)
                elif d <= 3.7 and z < cz + 2 and (x + z) % 2 and k.empty(x, 6, z):
                    k.set(x, 6, z, 'smooth_quartz_slab[type=bottom]')
        for a in (-1, 0, 1):
            k.fill(cx + a, 7, cz - 4, cx + a, 8 + (a == 0), cz - 4, 'glass')
            if cx in (9, 38):
                x = cx + (-4 if cx == 9 else 4)
                k.fill(x, 7, cz + a, x, 8 + (a == 0), cz + a, 'glass')
        k.set(cx, 13, cz, 'iron_chain[axis=y]').set(cx, 14, cz, 'iron_chain[axis=y]').set(cx, 12, cz, 'lantern[hanging=true]')
    for x in (20, 21, 27, 28, 34, 35):
        for z in (4, 5):
            if k.empty(x, 6, z):
                k.set(x, 5, z, 'grass_block').fill(x, 6, z, x, 7 + (x + z) % 2, z, 'azalea_leaves[persistent=true]')
    k.fill(39, 5, 7, 39, 5, 9, 'packed_ice').set(37, 5, 8, 'packed_ice').set(38, 5, 9, 'blue_ice')
    k.note(9, 6, 5, 'Hot bath', 'Warmed by the sun. When a cloud passes it is a warm bath.', facing='south')
    k.note(38, 6, 5, 'Cold bath', 'Nobody has ever complained. Nobody has stayed long enough.', facing='south')
    for x0, x1 in ((14, 19), (29, 33)):
        k.house(x0, 4, x1, 11, 1, y=5, sides='ns', kinds=('home',), way_up=False, plan={'n0': 'box' if x0 < 20 else 'win', 's0': 'door'})
        k.terrace(x0 + 1, 5, x1 - 1, 10, 11, 'pots bench')
    k.air(12, 6, 13, 18, 14, 13)
    k.flight(13, 6, 12, 'east', 5, 1, 'birch_stairs')
    k.air(18, 11, 10, 18, 12, 12).fill(18, 10, 12, 19, 10, 12, 'birch_planks').set(19, 11, 12, 'warped_fence')

    # striped cabins, a tower to dive from and the gate with its sign
    def cabin(x, z, way, colour):
        for i in range(3):
            for j in range(3):
                edge = i != 1 or j != 1
                for y in (6, 7, 8):
                    k.set(x + i, y, z + j, (colour if (i + j) % 2 else 'white_wool') if edge else 'air')
                k.set(x + i, 9, z + j, 'birch_stairs[facing=%s,half=bottom]' % ('south' if j == 0 else 'north') if j != 1 else 'birch_planks').set(x + i, 10, z + 1, 'birch_slab[type=bottom]')
        dx = 2 if way == 'east' else 0
        k.air(x + dx, 6, z + 1, x + dx, 7, z + 1).set(x + 2 - dx, 7, z + 1, 'glass').set(x + 1, 6, z + 1, 'air').set(x + 1, 8, z + 1, 'lantern[hanging=true]')

    for i, z in enumerate((17, 21, 25, 29, 33)):
        cabin(4, z, 'east', (SKY, 'yellow_wool', INK, SEA, 'yellow_wool')[i])
        if i < 3:
            cabin(41, z, 'west', ('yellow_wool', INK, SKY)[i])
    for x, z in ((39, 32), (43, 32), (39, 36), (43, 36)):
        k.fill(x, 6, z, x, 14, z, WOOD)
    for y in (10, 15):
        k.fill(39, y, 32, 43, y, 36, 'birch_planks')
        for x in range(39, 44):
            for z in range(32, 37):
                if (x in (39, 43) or z in (32, 36)) and not (z == 34 and x == 39):
                    k.set(x, y + 1, z, 'birch_fence')
    k.ladder(42, 33, 6, 15, 'north', WOOD).fill(42, 6, 34, 42, 15, 34, WOOD)
    k.fill(33, 15, 34, 38, 15, 34, 'birch_planks').fill(35, 10, 34, 38, 10, 34, 'birch_planks')
    for x in (19, 28):  # the gate is as wide as the boat is long, for somebody who stands in the street
        k.fill(x, 6, 42, x, 13, 42, PIER).set(x, 6, 42, CARVED).set(x, 13, 42, CARVED)
    k.fill(18, 14, 42, 29, 14, 42, WHITE).fill(18, 15, 42, 29, 15, 42, TILE + '_slab[type=bottom]').fill(22, 15, 42, 25, 15, 42, WHITE)
    for i in range(-4, 6):  # no books
        for j in range(-4, 6):
            u, v = i - 0.5, j - 0.5
            r = math.hypot(u, v)
            if r <= 4.6:
                book = abs(u) <= 2.6 and -1.6 <= v <= 1.6 and not (abs(u) < 1 and v > 1)
                k.set(23 + i, 19 + j, 42, HONEY if r > 3.6 or abs(u + v) < 0.9 else BLUE if book else PAPER)
    k.note(27, 6, 40, 'Rules of the baths', 'No reading. Wet scrolls do not come back.', 'Whoever is caught with a book has to say how it ends.', facing='south')

    # the sun deck
    for x0, x1 in ((4, 17), (30, 42)):
        for x in range(x0, x1 + 1, 4):
            for z in (38, 43):
                k.fill(x, 6, z, x, 9, z, 'birch_fence')
            k.fill(x, 10, 37, x, 10, 44, 'stripped_birch_log[axis=z]')
        for x in range(x0 - 0, x1 + 1):
            for z in (38, 40, 42):
                k.soft(x, 11, z, 'birch_slab[type=bottom]')
                if (x * 3 + z) % 5 == 0:
                    k.soft(x, 11, z + 1, 'azalea_leaves[persistent=true]')
        for x in range(x0 + 1, x1 - 1, 3):
            k.set(x, 6, 40, 'birch_stairs[facing=south,half=bottom]').set(x, 6, 39, 'birch_slab[type=bottom]')
            if x % 2:
                k.set(x + 1, 6, 40, 'birch_slab[type=top]').set(x + 1, 7, 40, 'decorated_pot' if x % 4 == 1 else 'potted_fern')
    k.washing((11, 14), (21, 14), 9, posts=True)
    for x, z in ((20, 14), (28, 14), (7, 14), (41, 13), (21, 37), (27, 37)):
        if k.empty(x, 6, z):
            k.tub(x, 6, z, 'azalea')
    return k.edge().settle()


# 9. The lost property office

GLOVE = ['...w.w...', '.w.w.w.w.', '.w.w.w.w.', '.w.w.w.w.', '.w.w.w.w.', '.wwwwwww.', '.wwwwwwww', '.wwwwwwww', '.wwwwwww.', '..wwwww..', '..bbbbb..', '..lllll..']


def lost_house(c):
    """The office for lost property. Its roof is a straw hat somebody handed in on a windy day and the brim shades all four streets. It stands on lost walking sticks. With the spectacles
    that hang on its front it looks like somebody, and he has not been asked for yet."""
    k = Street(c.build('library_town_09', (48, 34, 48), 'the lost property office. The hat was handed in on a windy day and nobody has asked for it')).pave(
        lambda x, z: WHITE if int(math.hypot(x - 23.5, z - 23.5)) % 4 == 0 else SAND if (x + z) % 3 else CUT)
    C, BLUE, GOLD, WOOD = 23.5, 'blue_wool', 'honeycomb_block', 'stripped_jungle_wood'
    STRAW = ('bamboo_mosaic', 'bamboo_planks', 'stripped_bamboo_block[axis=%s]')
    polar = lambda x, z: (math.hypot(x - C, z - C), math.atan2(x - C, C - z) % TAU)  # noqa: E731
    near = lambda a, b: abs((a - b + math.pi) % TAU - math.pi)  # noqa: E731
    at = lambda r, a: (round(C + r * math.sin(a)), round(C - r * math.cos(a)))  # noqa: E731
    cells = [(x, z) + polar(x, z) for x in range(48) for z in range(48)]

    # the round house, which is the head
    for x, z, r, a in cells:
        if r > 12.6:
            continue
        pier = any(near(a, (i + 0.5) * TAU / 12) * r < 1.0 for i in range(12))
        if r <= 11.6:
            k.set(x, 0, z, 'birch_planks' if r < 10.5 else SAND).set(x, 6, z, 'birch_planks' if r < 10.5 else WHITE)
        for y in range(1, 12):
            if 10.5 < r <= 11.6:
                block = PIER if pier else ASH if y < 6 else WHITE
                if y < 5 and any(near(a, i * TAU / 4) * r < 1.6 for i in range(4)):
                    block = 'air' if y < 4 or near(a, round(a / (TAU / 4)) * TAU / 4) * r < 0.9 else WHITE
                elif y in (2, 3) and any(near(a, (i + 0.5) * TAU / 4 + s) * r < 1.0 for i in range(4) for s in (-0.26, 0.26)):
                    block = 'glass'
                elif 8 <= y <= 10 and any(near(a, i * TAU / 12) * r < 1.0 for i in range(2, 11)):
                    block = 'glass'
                elif z < C and any(math.hypot(x - q, y - 8) < 2.3 for q in (18, 29)):
                    block = 'glass'
                k.set(x, y, z, block)
            elif r <= 10.5 and y != 6:
                k.set(x, y, z, 'air')
        if r > 11.6 and (pier and r < 12.3):
            k.fill(x, 1, z, x, 11, z, PIER)
        elif r > 11.6:
            k.set(x, 6, z, 'smooth_quartz_slab[type=top]').set(x, 1, z, 'smooth_sandstone_slab[type=bottom]' if all(near(a, i * TAU / 4) * r > 2 for i in range(4)) else 'air')
            if any(near(a, i * TAU / 12) * r < 1.2 for i in range(2, 11)):
                k.set(x, 7, z, 'grass_block' if (x + z) % 2 else 'warped_trapdoor[facing=north,half=bottom,open=false]')
                if (x + z) % 2:
                    k.set(x, 8, z, k.rng.choice(('cornflower', 'pink_tulip', 'fern', 'azure_bluet')))

    # the hat
    def brim(r, a):
        return 11.6 + 2.3 * math.cos(2 * a) * max(0, (r - 11.5) / 11) ** 1.5 + (0.9 if r > 21.7 else 0)

    def straw(r, a, y=0):
        n = int(r + y) % 3
        return STRAW[n].replace('%s', 'x' if abs(math.sin(a)) < 0.7 else 'z')

    top = {(x, z): round(brim(r, a)) for x, z, r, a in cells if 10.6 < r <= 22.7}
    for x, z, r, a in cells:
        if (x, z) in top:
            low = min([top.get((x + dx, z + dz), 99) for dx, dz in DIRS.values()] + [top[(x, z)]])
            k.fill(x, min(low + 1, top[(x, z)]), z, x, top[(x, z)], z, BLUE if r > 21.7 else straw(r, a))
        big = lambda y: 11.4 - 0.1 * (y - 12) if y < 24 else 9.4  # noqa: E731
        for y in range(12, 25):
            if r <= big(y):
                if y in (12, 24):
                    k.set(x, y, z, 'birch_planks' if y == 12 and r < 10 else straw(r, a))
                elif r > big(y) - 1.15:
                    n = int(a / TAU * 60)
                    k.set(x, y, z, 'glass' if y in (18, 20, 22) and (n + y // 2) % 3 == 0 else straw(y, a))
                else:
                    k.set(x, y, z, 'air')
            elif 13 <= y <= 16 and r <= big(y) + 0.75:
                k.set(x, y, z, 'light_blue_wool' if y in (14, 15) else BLUE)
    for x0, end in ((17, 3), (22, 6)):  # the ends of its ribbon
        for x in range(x0, x0 + 3):
            for z in range(34, 47):
                if (x, z) in top:
                    k.set(x, top[(x, z)] + (1 if polar(x, z)[0] < 21.7 else 0), z, 'light_blue_wool' if x == x0 + 1 else BLUE)
            edge = max(z for z in range(40, 48) if (x, z) in top)
            for y in range(top[(x, edge)], end + (x != x0 + 1), -1):
                k.set(x, y, edge + 1 if edge < 47 else 47, 'light_blue_wool' if x == x0 + 1 else BLUE)
    for side in (1, 3):  # out on the brim, and up on the crown
        for r in (9.6, 10.4, 11.2, 12.0):
            x, z = at(r, side * TAU / 4)
            for q in (z, 47 - z):
                k.air(x, 13, q, x, 14, q)
    k.spiral(23, 23, 1, 24, 'birch_slab', WOOD, r=2)
    for x, z, r, a in cells:
        if 8.4 < r <= 9.4:
            k.set(x, 25, z, 'bamboo_fence')
    for x, z in ((18, 19), (28, 27)):
        k.table(x, 25, z, 2, 1, 'birch').set(x, 26, z, OPEN).set(x + 1, 26, z, 'potted_fern').chair(x, 25, z - 1, 'south', 'birch_stairs').chair(x + 1, 25, z + 1, 'north', 'birch_stairs')

    # the sticks it stands on
    for i in range(8):
        a = math.radians((i // 2 * 40 + 41) * (1 if i % 2 else -1))
        x, z = at(19.4, a)
        dx, dz = ((1 if x < C else -1), 0) if abs(z - C) > abs(x - C) else (0, (1 if z < C else -1))
        hat = min(top.get((x + dx * j, z + dz * j), 99) for j in range(4)) - 1
        wood = ('stripped_jungle_wood', 'stripped_spruce_wood', 'stripped_birch_wood', 'stripped_dark_oak_wood')[i % 4]
        k.fill(x, 2, z, x, hat - 1, z, wood).set(x, 1, z, 'gold_block' if i % 2 else WHITE).fill(x + dx, hat, z + dz, x + 2 * dx, hat, z + 2 * dz, wood).set(x, hat, z, wood)
        k.fill(x + 3 * dx, hat - 3, z + 3 * dz, x + 3 * dx, hat, z + 3 * dz, wood)
        for j in range(4):
            y = hat + 1
            while k.empty(x + dx * j, y, z + dz * j) and y < 16:
                k.set(x + dx * j, y, z + dz * j, wood)
                y += 1

    # the face on the side of the north
    for q in (18, 29):
        for x in range(q - 4, q + 5):
            for y in range(4, 12):
                if 2.5 < math.hypot(x - q, y - 8) <= 3.5:
                    k.set(x, y, 10, GOLD)
    k.fill(22, 8, 10, 25, 8, 10, GOLD).fill(23, 5, 10, 24, 7, 11, WHITE).set(23, 5, 9, 'smooth_quartz_stairs[facing=south,half=top]').set(24, 5, 9, 'smooth_quartz_stairs[facing=south,half=top]')
    k.fill(23, 5, 12, 24, 7, 12, WHITE)
    for x, s in ((13, -1), (34, 1)):  # its arms go back along the house
        for z in range(10, 25):
            wide = max((r for q, w, r, a in cells if w == z and (q - C) * s > 0 and r <= 12.3), default=0)
            reach_ = max([abs(q - C) for q, w, r, a in cells if w == z and r <= 12.4 and (q - C) * s > 0] + [abs(x - C)])
            k.set(round(C + s * (reach_ + 0.6)), 8, z, GOLD)
        k.set(round(C + s * 13), 7, 24, GOLD).set(round(C + s * 13), 6, 24, GOLD)
    for x in range(16, 32):
        d = abs(x - C)
        for y in ((4,) if d < 2 or d > 7 else (3, 4) if d < 5 else (3,)):
            k.fill(x, y, 10, x, y, 11, WOOD)
    k.air(22, 1, 9, 25, 3, 13)

    # what else was handed in: a glove, a key, an umbrella, some trunks and one sandal
    k.fill(5, 1, 5, 5, 6, 5, WOOD).set(5, 1, 5, 'gold_block')
    k.picture(9, 6, 4, 'north', GLOVE, {'w': 'white_wool', 'b': BLUE, 'l': 'light_blue_wool'}).picture(9, 6, 5, 'north', GLOVE, {'w': 'white_wool', 'b': BLUE, 'l': 'light_blue_wool'})
    KX, KZ, COPPER = 43, 4, 'waxed_cut_copper'
    for x in range(KX - 4, KX + 5):
        for y in range(8, 18):
            if 2.0 < math.hypot(x - KX, y - 13) <= 3.4:
                k.set(x, y, KZ, COPPER)
    k.fill(KX, 1, KZ, KX, 10, KZ, COPPER).fill(KX - 3, 2, KZ, KX - 1, 2, KZ, COPPER).fill(KX - 2, 4, KZ, KX - 1, 4, KZ, COPPER).set(KX - 3, 3, KZ, COPPER).set(KX, 15, KZ, 'iron_chain[axis=y]').set(KX, 14, KZ, 'iron_chain[axis=y]').set(KX, 13, KZ, 'lantern[hanging=true]')
    UX, UZ = 4, 43
    for x in range(UX - 5, UX + 6):
        for z in range(UZ - 5, UZ + 6):
            r, a = math.hypot(x - UX, z - UZ), math.atan2(x - UX, z - UZ) % TAU
            if r <= 4.4 and 0 <= x and z < 48:
                k.set(x, 12 - round(r * r / 7.5), z, SKY if int(a / TAU * 8) % 2 else 'white_wool')
                if r > 3.4:
                    k.soft(x, 12 - round(r * r / 7.5) + 1, z, SKY if int(a / TAU * 8) % 2 else 'white_wool')
    k.fill(UX, 1, UZ, UX, 12, UZ, WOOD).set(UX, 13, UZ, 'gold_block')
    k.chair(UX - 2, 1, UZ, 'east', 'birch_stairs').chair(UX + 2, 1, UZ - 1, 'west', 'birch_stairs').set(UX + 1, 1, UZ, 'birch_slab[type=top]').set(UX + 1, 2, UZ, OPEN)
    for (x0, y0, z0, x1, y1, z1), skin, strap in (((37, 1, 37, 45, 3, 45), 'jungle_planks', 'stripped_birch_wood'), ((38, 4, 39, 45, 7, 45), BLUE, GOLD), ((40, 8, 40, 45, 10, 44), 'stripped_birch_wood', WOOD)):
        k.fill(x0, y0, z0, x1, y1, z1, skin)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    edge = (x in (x0, x1)) + (y in (y0, y1)) + (z in (z0, z1))
                    if edge >= 2 or edge and x in (x0 + 2, x1 - 2):
                        k.set(x, y, z, strap)
    k.ladder(39, 36, 1, 3, 'north').ladder(41, 38, 4, 7, 'north').ladder(42, 39, 8, 10, 'north')
    k.set(44, 11, 43, 'decorated_pot').bench(41, 11, 44, 'north', 3, 'birch_stairs')
    for x in range(38, 47):  # the sandal
        for z in range(15, 33):
            wide = 2.9 if z > 26 else 2.2 + 1.1 * (26 - z) / 9 if z > 17 else 3.2 - 0.7 * (17 - z)
            d = abs(x - 42.5 - (0.6 if z < 21 else 0))
            if d <= wide:
                k.set(x, 1, z, WOOD if d > wide - 1 or z in (15, 32) else 'grass_block' if z > 21 else 'stripped_birch_wood')
                if 21 < z < 32 and d <= wide - 1:
                    k.grow(x, 2, z, k.rng.choice(('azalea', 'fern', 'flowering_azalea', 'short_grass', 'cornflower', 'oxeye_daisy')))
            if z in (20, 21) and 1.5 < math.hypot(x - 43, (y0 := 0)) <= 3.4:
                k.fill(x, 2, z, x, 3 if abs(x - 43) > 2.4 else 4, z, BLUE)
    k.fill(41, 4, 20, 45, 4, 21, BLUE).fill(43, 2, 16, 43, 2, 16, BLUE).fill(43, 3, 17, 43, 3, 17, BLUE).fill(43, 4, 18, 43, 4, 19, BLUE).air(42, 2, 20, 44, 3, 21)

    # in the house: a counter, shelves up to the hat and what hangs in it
    ring = [(x, z, a) for x, z, r, a in cells if 9.4 < r <= 10.5]
    for x, z, a in ring:
        if all(near(a, i * TAU / 4) * 10 > 2.6 for i in range(4)):
            high = 1 if k.get(x, 2, z) == 'air' and any('glass' in (k.get(x + dx, 2, z + dz) or '') for dx, dz in DIRS.values()) else 4
            for y in range(1, 1 + high):
                k.set(x, y, z, HOLE if (int(a * 10) + y) % 3 == 0 or high == 1 else k.roll())
            if high == 1 and k.rng.random() < 0.6:
                k.set(x, 2, z, k.rng.choice(('decorated_pot', 'potted_fern', OPEN, SHUT % 2)))
        if near(a, 0) > 0.3 and int(a * 10) % 4 and not any('glass' in (k.get(x + dx, 9, z + dz) or '') for dx, dz in DIRS.values()):
            for y in range(7, 11):
                k.set(x, y, z, HOLE if (int(a * 10) + y) % 3 else k.roll())
    for x, z, r, a in cells:
        if 6.4 < r <= 7.3 and all(near(a, i * TAU / 4) * r > 2 for i in range(4)):
            k.set(x, 1, z, 'jungle_planks').set(x, 2, z, (None, None, OPEN, 'decorated_pot', SHUT % 2, None, 'potted_azalea_bush')[int(a * 9) % 7] or 'air')
        if 9.0 < r <= 10.2 and near(a, TAU / 4) * r > 1.6 and near(a, 3 * TAU / 4) * r > 1.6:
            high = 21 if int(a / TAU * 12) % 2 else 16
            for y in range(13, high + 1):
                if k.empty(x, y, z):
                    k.set(x, y, z, HOLE if (int(a * 9) + y) % 3 == 0 or y == high else k.roll())
    for a0 in (0.55, 2.4, 3.9, 5.5):
        x, z = at(8.4, a0)
        dx, dz = (0, 1 if z < C else -1) if abs(z - C) > abs(x - C) else (1 if x < C else -1, 0)
        way = next(w for w, d in DIRS.items() if d == (dx, dz))
        y = 13
        while y < 20 and not k.empty(x - dx, y, z - dz):
            k.set(x, y, z, 'ladder[facing=%s]' % way)
            y += 1
    for i, (r0, a0, y) in enumerate(((5.6, 0.3, 20), (6.0, 1.5, 18), (5.4, 2.6, 21), (6.2, 3.7, 19), (5.6, 4.9, 20))):  # umbrellas
        x, z = at(r0, a0)
        cloth = (SKY, 'yellow_wool', 'white_wool', SEA, INK)[i]
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                k.set(x + dx, y - (abs(dx) + abs(dz) == 2), z + dz, cloth if (dx + dz) % 2 == 0 else 'white_wool' if cloth != 'white_wool' else SKY)
        k.fill(x, y + 1, z, x, 23, z, 'iron_chain[axis=y]').set(x, y - 1, z, 'lantern[hanging=true]')
    for y in (5, 11):
        for a0 in (0.8, 2.3, 3.9, 5.5):
            x, z = at(5, a0)
            k.set(x, y, z, 'lantern[hanging=true]')
    for i in range(12):  # tables under the brim
        a0 = (i + 0.5) * TAU / 12 + 0.12
        x, z = at(16, a0)
        if all(k.empty(x + j, y, z) for j in (-1, 0, 1) for y in (1, 2)) and not (20 < x < 27) and x < 38:
            for j in (-1, 0, 1):
                k.set(x + j, 1, z, HOLE if j else 'birch_slab[type=top]').set(x + j, 2, z, k.rng.choice(('decorated_pot', OPEN, SHUT % 3, 'potted_fern', 'bell', 'lantern', 'flower_pot')))
        for r0 in (15,):
            x, z = at(r0, a0 + 0.2)
            if (x, z) in top:
                y = top[(x, z)]
                while not k.empty(x, y, z):
                    y -= 1
                k.set(x, y, z, 'lantern[hanging=true]')
    k.note(20, 1, 21, 'Lost property', 'The hat came on a windy day. If nobody asks for it within a year we keep it.', 'People say the house looks like somebody. He has not been asked for either.', facing='north')
    for x, z in ((17, 21), (28, 18)):  # upstairs they sort it, and whoever is lost himself may sleep there
        k.table(x, 7, z, 3, 2, 'birch')
        for j in range(3):
            k.work(x + j, 8, z + j % 2, 0.9)
        k.chair(x + 1, 7, z - 1, 'south', 'birch_stairs').chair(x + 1, 7, z + 2, 'north', 'birch_stairs')
    for x, z, dye in ((29, 26, 'light_blue'), (29, 28, 'white'), (17, 27, 'cyan')):
        k.bed(x, 7, z, 'east' if x > 23 else 'west', dye)
    for x, z in ((20, 30), (21, 30), (20, 31), (27, 30)):
        k.set(x, 7, z, 'barrel[facing=up]').set(x, 8, z, k.rng.choice(('decorated_pot', 'potted_fern', 'air')))
    k.note(27, 13, 20, 'Shelf 9', 'One sandal, left. One glove, right. We think they know each other.', facing='south')
    k.chest(27, 7, 28, 'north').chest(19, 13, 28, 'east')
    k.bench(28, 1, 43, 'south', 4, 'birch_stairs').bench(3, 1, 22, 'west', 4, 'birch_stairs')
    for z in (15, 19, 28, 32):  # shelves for what is too large for the house
        for x in range(4, 9):
            for y in (1, 2, 3):
                k.soft(x, y, z, HOLE if x % 2 == 0 or y == 3 else k.roll())
            k.soft(x, 4, z, k.rng.choice(('decorated_pot', 'air', 'potted_fern', 'air', OPEN, 'lantern', SHUT % 3)))
    k.well(8, 24)
    return k.edge().settle()


# 10. The lamp store

NO_FLAME = ['....h....', '...hh....', '...hhh...', '..hhhh...', '..hhhhh..', '.hhhwhh..', '.hhwwhh..', '..hwwh...', '...hh....']


def lamp_store(c):
    """The lamp store is a candle as high as a tower in a blue candlestick with a ring to carry it by. Nobody may ever light it. The stair winds round the wick past shelves of lamps, one floor is
    kept dark so that they can compare, and on top one sits in the hollow where the wax would have melted. The matches lie in chains across the street."""
    k = Street(c.build('library_town_10', (48, 47, 48), 'the lamp store. The candle was a present. They said thank you and hid the matches')).pave(
        lambda x, z: SAND if (x + 2 * z) % 5 else CUT)
    CX, CZ, WAX, RUN, HONEY, BLUE, PLATE, WICK = 21, 24, 'smooth_sandstone', 'white_concrete', 'honeycomb_block', 'blue_concrete', 'light_blue_concrete', 'white_wool'
    polar = lambda x, z: (math.hypot(x - CX, z - CZ), math.atan2(x - CX, CZ - z) % TAU)  # noqa: E731
    near = lambda a, b: abs((a - b + math.pi) % TAU - math.pi)  # noqa: E731
    at = lambda r, a: (round(CX + r * math.sin(a)), round(CZ - r * math.cos(a)))  # noqa: E731
    cells = [(x, z) + polar(x, z) for x in range(48) for z in range(48)]

    # shops under the plate
    for x, z, r, a in cells:
        if r > 18.4:
            continue
        i = round(a / TAU * 16 - 0.5) + 0.5
        pier = near(a, i * TAU / 16) * r < 1.0
        if r < 15.9:
            k.set(x, 0, z, WHITE if 13.4 < r < 14.4 else CUT if int(r) % 2 else SAND)
        if 14.4 < r <= 15.7:
            k.fill(x, 5 if near(a, i * TAU / 16) * r < 2.1 else 6, z, x, 6, z, WHITE)
            if pier:
                k.fill(x, 1, z, x, 6, z, PIER)
        elif 8.6 < r <= 14.4 and near(a, (round(a / TAU * 8 - 0.5) + 0.5) * TAU / 8) * r < 0.62:
            k.fill(x, 1, z, x, 6, z, ASH if r < 13.4 else PIER)
        elif 7.6 < r <= 8.6:
            k.fill(x, 1, z, x, 6, z, ASH)
        elif r <= 7.6:
            k.set(x, 0, z, 'birch_planks')
        # the plate itself, with its rim
        if r <= 16.2:
            k.set(x, 7, z, PLATE if r > 15 else 'birch_planks' if r <= 7 else 'white_concrete' if not 11.5 < r < 12.6 else PLATE)
        if 15.6 < r <= 17.4:
            k.set(x, 8, z, PLATE)
        if 16.9 < r <= 18.3:
            k.set(x, 9, z, BLUE)
    for i in range(4):
        x, z = at(8.1, i * TAU / 4)
        for w in (-1, 0, 1):
            dx, dz = (w, 0) if i % 2 == 0 else (0, w)
            k.air(x + dx, 1, z + dz, x + dx, 3 + (w == 0), z + dz)
    for i in range(8):
        a = i * TAU / 8
        for r0, da in ((10.4, -0.14), (12.6, 0.16), (12.2, -0.12), (10.6, 0.2)):
            x, z = at(r0, a + da)
            k.soft(x, 6, z, 'lantern[hanging=true]')
        for w in (-2, -1, 1, 2):
            x, z = at(9.4, a + w * 0.13)
            if i % 2 and k.empty(x, 1, z):
                k.fill(x, 1, z, x, 3, z, HOLE).set(x, 2, z, k.roll()).set(x, 4, z, k.rng.choice(('lantern', 'decorated_pot', 'potted_fern')))
            x, z = at(13.2, a + w * 0.09)
            if abs(w) == 2 and k.empty(x, 1, z):
                k.set(x, 1, z, 'birch_slab[type=top]').set(x, 2, z, k.rng.choice(('lantern', 'white_candle[candles=3,lit=false]', 'light_blue_candle[candles=2,lit=false]', OPEN)))
        if i % 2 == 0:  # the ways in are lined with lamps too
            for j, r0 in enumerate((10, 11, 12, 13)):
                for side in (-1, 1):
                    x, z = at(r0, a + side * (0.27 + 0.006 * r0))
                    if k.empty(x, 1, z) and near(polar(x, z)[1], a) * r0 > 2.2:
                        k.set(x, 1, z, ('birch_slab[type=top]', HOLE, 'barrel[facing=up]')[(j + i) % 3]).set(x, 2, z, ('lantern', 'decorated_pot', 'lantern', OPEN, 'potted_fern')[(j * 2 + i + side) % 5])
    for n, a in enumerate((0.6, 2.2, 3.7, 5.3)):
        x, z = at(6, a)
        k.set(x, 1, z, 'barrel[facing=up]').set(x, 2, z, 'decorated_pot')

    # the candle, twisted, with the wax that never ran
    def ridge(a, y):
        return math.cos(2 * (a - TAU * y / 24))

    for x, z, r, a in cells:
        if r > 9.5:
            continue
        for y in range(8, 45):
            if y <= 13:  # the socket
                big = 7.5 + 0.14 * (y - 8) ** 1.3
                if r <= big:
                    k.set(x, y, z, 'air' if r <= 5.4 else BLUE if y == 13 else PLATE if y > 8 else BLUE)
                continue
            t = ridge(a, y)
            big = 7.3 if t > 0.1 else 6.35
            lip = 42.6 + 1.3 * math.cos(a - 1.2)
            if y > lip or y == 41 and r <= 5.4 or y > 41 and r <= 5.4:
                continue
            if r > big:
                continue
            if r <= 5.4:
                k.set(x, y, z, 'birch_planks' if y in (14, 21, 28, 35) else WAX if y == 40 else 'air')
            else:
                dark = 28 < y < 35
                k.set(x, y, z, WAX if t > 0.1 else 'orange_stained_glass' if t < -0.55 and y % 7 in (2, 3, 4) and not dark else HONEY)
    for a0, n, wide in ((0.45, 11, 1), (1.35, 19, 1), (2.2, 7, 0), (2.95, 25, 1), (3.8, 13, 1), (4.65, 34, 1), (5.55, 9, 0)):
        for j in range(n):
            y = 43 - j
            for s in range(-3, 4):
                bulb = 1.5 if n - 4 < j < n - 1 else 1.0 if wide else 0.5
                if abs(s) * 0.9 > bulb:
                    continue
                for r0 in (7.0, 7.9):
                    x, z = at(r0 if y > 13 else r0 + 1.2, a0 + s * 0.12)
                    if y > 7 and k.empty(x, y, z):
                        k.set(x, y, z, RUN)
    for a0, r0, r1 in ((4.65, 10, 3.0), (2.95, 10.5, 2.3), (1.0, 11, 1.8)):  # where it would have gone
        x, z = at(r0, a0)
        k.disc(x, 8, z, r1, RUN)
        if r1 > 2.5:
            k.disc(x, 9, z, r1 - 1.6, RUN)
    for i in range(4):  # in from the plate
        x, z = at(7.2, i * TAU / 4)
        way = ('north', 'east', 'south', 'west')[i]
        for d in range(-3, 4):
            for w in ((0,) if i != 2 else (-1, 0, 1)):
                dx, dz = k.way(way, d, w)
                k.air(x + dx, 8, z + dz, x + dx, 10 if w == 0 else 9, z + dz)
    k.spiral(CX, CZ, 1, 40, 'birch_slab', WICK, r=2)
    k.fill(CX, 41, CZ, CX, 45, CZ, WICK).set(CX + 1, 45, CZ, WICK)
    for i in range(16):
        a = i * TAU / 16
        x, z = at(4.7, a)
        if i % 4:
            k.chair_at(x, 41, z, (CX, CZ), 'birch_stairs')
    # what stands on the floors
    for f, what in ((8, 'desk'), (14, 'shelf'), (21, 'hung'), (28, 'dark'), (35, 'work')):
        for x, z, r, a in cells:
            if r > 5.4 or r <= 2.9:
                continue
            i = int(a / TAU * 16)
            if what == 'dark':
                k.set(x, 28, z, 'black_concrete').set(x, 35, z, 'black_concrete' if r > 2.9 else 'birch_planks')
                if r > 4.5:
                    k.fill(x, 29, z, x, 34, z, 'black_concrete')
            elif r > 4.5 and what in ('shelf', 'work') and k.empty(x, f + 1, z):
                if i % 4 == 0:
                    continue
                k.set(x, f + 1, z, HOLE if what == 'shelf' or i % 2 else 'crafting_table').set(x, f + 2, z, 'lantern' if what == 'shelf' or i % 3 == 0 else k.rng.choice((OPEN, 'decorated_pot', 'air')))
                if what == 'shelf':
                    k.set(x, f + 3, z, 'birch_slab[type=top]').set(x, f + 4, z, 'lantern' if i % 2 else k.rng.choice(('lantern', 'decorated_pot', 'air')))
            elif what == 'hung' and (x * 2 + z) % 5 == 0:
                n = (x + z) % 3
                for y in range(27, 27 - n, -1):
                    k.soft(x, y, z, 'iron_chain[axis=y]')
                k.soft(x, 27 - n, z, 'lantern[hanging=true]')
    k.note(CX - 4, 29, CZ + 1, 'The dark', 'We keep some here for comparison.', 'Please close the hatch. It gets out.', facing='east')
    k.note(CX - 3, 8, CZ - 4, 'The candle', 'It was a present. We said thank you and hid the matches.', 'It has never been lit. Nothing here ever has.', facing='south')
    k.chest(CX + 4, 36, CZ - 1, 'west')
    k.set(CX - 4, 36, CZ, 'birch_slab[type=top]').set(CX - 4, 37, CZ, OPEN)

    # the ring to carry it by, with a swing in it
    RX, RY = 41.4, 12.5
    for x in range(35, 48):
        for y in range(6, 20):
            r = math.hypot(x - RX, y - RY)
            if 3.7 < r <= 5.4:
                k.fill(x, y, CZ - 1, x, y, CZ + 1, HONEY if 4.5 < r else BLUE)
    k.fill(38, 18, CZ - 1, 45, 18, CZ + 1, BLUE).fill(40, 11, CZ, 40, 16, CZ, 'iron_chain[axis=y]').fill(43, 11, CZ, 43, 16, CZ, 'iron_chain[axis=y]').fill(40, 10, CZ, 43, 10, CZ, 'birch_slab[type=top]')
    for x in (41, 42):
        k.fill(x, 1, CZ, x, 7, CZ, 'jungle_fence' if x == 41 else 'air')

    # up to the plate from the street and from a roof
    k.flight(19, 1, 47, 'north', 8, 5, 'smooth_quartz_stairs', under=WHITE)
    for x in range(19, 24):
        for z in range(37, 41):
            if k.get(x, 8, z) or polar(x, z)[0] > 15.6:
                k.set(x, 8, z, 'smooth_quartz' if z > 38 else 'smooth_quartz_stairs[facing=south,half=bottom]').air(x, 9, z, x, 11, z)
    for x in (18, 24):
        for z in range(40, 48):
            k.fill(x, 1, z, x, 48 - z, z, WHITE)
        k.set(x, 2, 47, 'lantern')
    k.house(3, 3, 12, 11, 1, kinds=('work',), way_up=True, plan={'n': 'shop door', 'w': 'win shop', 's': 'win', 'e': 'win'})
    k.fill(8, 9, 4, 14, 9, 8, 'birch_planks')
    for x, z in ((8, 4), (8, 8), (12, 4)):
        k.fill(x, 6, z, x, 8, z, 'birch_fence')
    for x in range(8, 15):
        for z in range(4, 9):
            if (z == 4 or x == 8 and z > 6) and k.empty(x, 10, z):
                k.set(x, 10, z, 'birch_fence')
            if polar(x, z)[0] < 17:
                k.air(x, 10, z, x, 11, z)
    k.air(4, 6, 5, 8, 11, 6)
    k.flight(4, 6, 5, 'east', 4, 1, 'birch_stairs')
    for x, z in ((12, 16), (30, 15), (31, 33), (9, 27)):
        if k.empty(x, 8, z):
            k.tub(x, 8, z, 'tree', h=3, r=1.9)
    for x, z in ((15, 12), (26, 12), (32, 22), (12, 33), (28, 36)):
        if all(k.empty(x + i, y, z + j) for i in (0, 1) for j in (-1, 0, 1) for y in (8, 9)):
            k.set(x, 8, z, 'birch_slab[type=top]').set(x, 9, z, 'lantern').set(x + 1, 8, z, 'birch_slab[type=top]').set(x + 1, 9, z, OPEN).chair(x, 8, z - 1, 'south', 'birch_stairs').chair(x + 1, 8, z + 1, 'north', 'birch_stairs')

    # the matches, in chains
    k.fill(37, 1, 3, 46, 5, 10, BLUE).fill(37, 2, 4, 46, 4, 9, 'birch_planks').fill(38, 1, 3, 45, 5, 10, PLATE).fill(37, 5, 3, 46, 5, 10, BLUE).fill(37, 1, 3, 46, 1, 10, BLUE)
    k.fill(33, 1, 4, 37, 1, 9, 'birch_planks').fill(33, 2, 4, 33, 3, 9, 'birch_planks').fill(34, 2, 4, 37, 3, 4, 'birch_planks').fill(34, 2, 9, 37, 3, 9, 'birch_planks')
    for z in range(5, 9):
        k.fill(35, 2, z, 37, 2, z, 'stripped_birch_log[axis=x]').set(34, 2, z, INK)
        if z % 2:
            k.fill(36, 3, z, 37, 3, z, 'stripped_birch_log[axis=x]').set(35, 3, z, INK)
    k.picture(45, 1, 2, 'north', ['bbbbbbb', 'bw.h.wb', 'bwhh.wb', 'bwhhhwb', 'bbbbbbb'], {'b': BLUE, 'w': 'white_concrete', 'h': HONEY, '.': 'white_concrete'})
    for x in (39, 44):
        k.fill(x, 6, 3, x, 6, 10, 'iron_chain[axis=z]').fill(x, 1, 11, x, 6, 11, 'iron_chain[axis=y]')
    k.fill(37, 6, 6, 46, 6, 6, 'iron_chain[axis=x]').fill(47, 1, 6, 47, 6, 6, 'iron_chain[axis=y]').set(39, 6, 6, 'gold_block').set(44, 6, 6, 'gold_block').set(41, 6, 8, 'birch_stairs[facing=south,half=bottom]').set(42, 6, 9, 'lantern')
    k.ladder(41, 11, 1, 5, 'south')
    k.note(42, 6, 8, 'Matches', 'There are no matches in here.', 'If you are the one who keeps asking, the answer is the same.', facing='north')

    # the snuffer, for the worst, and a house
    for y in range(1, 13):
        r = 5.0 * (1 - (y - 1) / 13) + 0.5
        k.disc(7, y, 40, r, 'waxed_cut_copper', inner=max(0, r - 1.05) if y < 10 else 0)
        if y < 10:
            k.disc(7, y, 40, r - 1.05, 'air')
    k.air(6, 1, 43, 8, 3, 46).air(10, 1, 39, 13, 3, 41).fill(7, 13, 40, 7, 14, 40, 'waxed_cut_copper')
    for x in range(4, 11):
        for y in range(13, 20):
            if 1.3 < math.hypot(x - 7, y - 16.2) <= 2.6:
                k.set(x, y, 40, HONEY)
    k.set(6, 1, 38, 'birch_slab[type=top]').set(6, 2, 38, OPEN).set(7, 1, 37, 'birch_stairs[facing=north,half=bottom]').set(5, 1, 39, 'birch_stairs[facing=west,half=bottom]').set(7, 9, 40, 'lantern[hanging=true]')
    k.note(9, 1, 43, 'In case of flame', 'Lift the bell and put it over the candle. We have practised twice. It takes nine days.', facing='south')
    k.house(35, 37, 45, 45, 2, kinds=('work', 'home'), cloth=('yellow_wool', 'white_wool'), plan={'s': 'shop door', 'e': 'win bench', 's1': 'win balcony', 'e1': 'box win', 'n': 'win arch', 'n1': 'balcony win', 'w': 'cat', 'w1': 'win'})
    k.terrace(36, 38, 44, 44, 11, 'pots shade bench')
    k.washing((26, 44), (35, 44), 6, posts=True)
    for x, z in ((43, 16), (43, 32), (2, 15), (2, 31)):
        k.tub(x, 1, z, 'tree', h=4)
    k.bench(45, 1, 26, 'east', 3, 'birch_stairs').bench(2, 1, 21, 'west', 3, 'birch_stairs').well(43, 21)
    return k.edge().settle()


# 11. The ladder maker

def ladder_house(c):
    """The ladder makers live between the legs of a step ladder as high as a tower. Every tread is a terrace with a door on it, white floors step back behind them and there is a ladder from
    everywhere to everywhere. On top stands one more, for a shelf that has not been built yet."""
    k = Street(c.build('library_town_11', (48, 40, 48), 'the ladder makers live in a step ladder. The master lives next door, on the ground floor')).pave(
        lambda x, z: CUT if z % 3 == 0 and x % 6 != z % 6 else SAND)
    RAIL, PLANK, EDGE, BRASS = 'stripped_jungle_wood', 'jungle_planks', 'stripped_jungle_log[axis=x]', 'waxed_cut_copper'
    front, back = (lambda y: 44 - 16 * y / 27), (lambda y: 4 + 16 * y / 27)

    # the white floors between the legs
    levels = [(0, 9, 38), (5, 12, 37), (10, 15, 34), (15, 18, 31), (20, 21, 28)]
    plans = [{'n': 'shop door win shop', 's': 'arch shop shop arch', 'w': 'win shop door bench win', 'e': 'bench arch win shop win'},
             {'n': 'win door win win', 's': 'door shop win win', 'w': 'win win box win', 'e': 'win balcony win win'},
             {'n': 'box win door win', 's': 'win door win shop', 'w': 'win balcony win', 'e': 'box win win'},
             {'n': 'win win win door', 's': 'shop win door win', 'w': 'win box', 'e': 'win loggia'},
             {'n': 'win door win win', 's': 'win win door win', 'w': 'win', 'e': 'box'}]
    kinds = ('work', 'store', 'work', 'home', 'read')
    for i, (y, z0, z1) in enumerate(levels):
        said = plans[i] if i == 0 else {q + '0': words for q, words in plans[i].items()}
        k.house(14, z0, 33, z1, 1, y=y, roof=False, way_up=False, kinds=(kinds[i],), plan=said, cloth=((SKY, 'white_wool'), ('yellow_wool', 'white_wool'), (SEA, 'white_wool'))[i % 3])
    for i, (y, z0, z1) in enumerate(levels[1:], 1):  # the roofs on the side of the north
        for x in range(14, 34):
            for z in range(levels[i - 1][1], z0):
                k.set(x, y, z, CUT if (x + z) % 2 else SAND)
            k.set(x, y + 1, levels[i - 1][1], 'warped_fence')
        for x in (14, 33):
            k.fill(x, y + 1, levels[i - 1][1], x, y + 1, z0 - 1, 'warped_fence')
    k.spiral(24, 25, 1, 26, 'birch_slab', RAIL, r=2)

    for y, zs in ((0, (14, 18, 31, 34)), (5, (17, 21, 30, 33)), (10, (20, 30)), (15, (22,))):  # rows to work at and to store on
        for z in zs:
            for x0 in (17, 28):
                if y == 5:
                    for x in range(x0, x0 + 5):
                        for j in range(1, 4):
                            k.soft(x, y + j, z, HOLE if (x - x0) % 2 == 0 or j == 3 else k.roll())
                    k.soft(x0 + 1, y + 4, z, 'decorated_pot').soft(x0 + 3, y + 4, z, 'potted_fern')
                    continue
                k.table(x0, y + 1, z, 4, 1, 'birch').soft(x0, y + 2, z, 'lantern').soft(x0 + 3, y + 2, z, OPEN).soft(x0 + 2, y + 2, z, k.rng.choice((SHUT % 2, 'decorated_pot', 'potted_fern')))
                k.chair(x0 + 1, y + 1, z + 1, 'north', 'birch_stairs')
                if y == 0:  # a ladder on its trestles, half done
                    for x in range(x0, x0 + 4):
                        k.soft(x, 1, z - 2, 'birch_trapdoor[facing=north,half=top,open=false]')
    # the ladder: four legs, the treads, the bars behind and the cap
    for y in range(0, 26):
        for x0 in (10, 35):
            for z in (round(front(y)), round(back(y))):
                k.fill(x0, y, z - 1, x0 + 2, y, z + 1, RAIL)
    for x0 in (10, 35):
        for z in (44, 4):
            k.fill(x0 - 1, 1, z - 2, x0 + 3, 1, z + 2, 'smooth_quartz_slab[type=bottom]').fill(x0, 0, z - 1, x0 + 2, 2, z + 1, WHITE)
    for i, (y, z0, z1) in enumerate(levels[1:], 1):
        end = round(front(y)) + 2
        k.fill(13, y, z1 + 1, 34, y, end, PLANK).fill(13, y - 1, end, 34, y, end, EDGE)
        for x in range(13, 35):
            if x % 4:
                k.set(x, y + 1, end, 'birch_fence')
            else:
                k.set(x, y + 1, end, 'grass_block').set(x, y + 2, end, k.rng.choice(('azalea', 'fern', 'pink_tulip', 'flowering_azalea', 'cornflower')))
        z = round(back(y))
        k.fill(10, y - 1, z, 37, y, z, EDGE)
        for x in range(13, 35):  # what has been washed hangs on the bars
            if i in (1, 3) and x % 5 not in (0, 3) and k.empty(x, y - 2, z):
                k.fill(x, y - 3 - (x % 5 == 1), z, x, y - 2, z, (SKY, 'white_wool', 'yellow_wool', 'white_wool')[x // 5 % 4])
    k.fill(9, 25, 17, 38, 26, 30, PLANK).ring(9, 25, 17, 38, 26, 30, RAIL)
    for x in (8, 39):  # the hinges
        for y in range(22, 27):
            for z in range(20, 28):
                r = math.hypot(y - 24, z - 23.5)
                if r <= 2.7:
                    k.set(x, y, z, 'gold_block' if r < 1 else BRASS)
    for x in (11, 36):  # the bar that keeps the legs from running apart
        for z in range(round(back(15)) + 2, round(front(15)) - 1):
            k.set(x, 15 + (abs(z - 24) < 2), z, BRASS)
        k.set(x, 15, 24, 'gold_block').set(x, 17, 24, 'gold_block')
    k.spiral(24, 25, 24, 26, 'birch_slab', RAIL, r=2, turn=8 * TAU / 4)
    for x in range(9, 39):
        for z in (17, 30):
            k.set(x, 27, z, 'birch_fence')
    for z in range(18, 30):
        k.set(9, 27, z, 'birch_fence').set(38, 27, z, 'birch_fence')
    k.terrace(11, 19, 20, 29, 27, 'shade pots bench').terrace(28, 19, 36, 29, 27, 'pots shade')

    # a ladder from everywhere to everywhere
    for i, (y, z0, z1) in enumerate(levels[1:], 1):
        x = 14 if i % 2 else 33
        up = 5 if i < 4 else 6
        k.air(x, y + 1, z1 + 1, x, y + up, z1 + 1).ladder(x, z1 + 1, y + 1, y + up, 'south')
        x = 33 - (i % 2) * 19
        k.fill(x, y + 1, z0 - 1, x, y + 4, z0 - 1, 'air')
        if i < 4:
            k.ladder(x, z0 - 1, y + 1, y + 5, 'north')
            k.air(x, y + 6, z0 - 1, x, y + 7, z0 - 1)
    k.ladder(33, 8, 1, 5, 'north').air(33, 6, 9, 33, 7, 9)

    def leaning(x0, y0, x1, y1, z, w=3):
        """A wooden ladder that leans on a wall, steep as a stair."""
        n = y1 - y0
        s = 1 if x1 > x0 else -1
        for i in range(n + 1):
            for d in (-1, w):
                k.set(x0 + s * i, y0 + i, z + d, 'stripped_birch_wood').set(x0 + s * i, y0 + i + 1, z + d, 'stripped_birch_wood')
            k.fill(x0 + s * i, y0 + i, z, x0 + s * i, y0 + i, z + w - 1, 'birch_stairs[facing=%s,half=bottom]' % ('east' if s > 0 else 'west')).air(x0 + s * i, y0 + i + 1, z, x0 + s * i, y0 + i + 3, z + w - 1)

    leaning(2, 1, 11, 10, 23)
    k.fill(12, 10, 23, 13, 10, 25, 'smooth_quartz').air(12, 11, 23, 14, 13, 25)
    leaning(40, 1, 36, 5, 25)
    k.fill(34, 5, 25, 35, 5, 27, 'smooth_quartz').air(33, 6, 25, 35, 8, 27)
    k.flight(14, 1, 45, 'east', 5, 2, 'jungle_stairs')
    k.fill(19, 5, 44, 22, 5, 46, PLANK).air(19, 6, 43, 21, 8, 43).fill(19, 4, 46, 22, 5, 46, EDGE).fill(19, 6, 46, 22, 6, 46, 'birch_fence').fill(22, 6, 44, 22, 6, 46, 'birch_fence').fill(22, 1, 46, 22, 3, 46, 'birch_fence')
    k.fill(24, 27, 19, 24, 33, 19, RAIL).ladder(24, 20, 27, 33, 'south').fill(23, 33, 19, 25, 33, 19, PLANK)
    for y in range(27, 34):
        k.set(23, y, 20, 'birch_fence').set(25, y, 20, 'birch_fence')
    k.note(26, 27, 22, 'Order 12', 'For the top shelf. The shelf has not been built yet.', 'It is ready to be collected.', facing='south')

    # what lies about: wood, trestles and finished work
    for i in range(4):
        for j in range(4 - i):
            k.fill(3 + j + (i + 1) // 2, 1 + i, 6, 3 + j + (i + 1) // 2, 1 + i, 14, 'stripped_birch_log[axis=z]' if (i + j) % 3 else 'stripped_jungle_log[axis=z]')
    for z in (32, 38):
        k.fill(3, 1, z, 7, 1, z, 'birch_fence')
    for z in range(30, 41):
        k.set(4, 2, z, 'birch_slab[type=bottom]').set(6, 2, z, 'birch_slab[type=bottom]')
        if z % 2:
            k.set(5, 2, z, 'birch_slab[type=bottom]')
    for x in (18, 24, 29):  # leaning in the shade of the first tread
        k.fill(x, 1, 41, x, 4, 41, 'birch_planks').ladder(x, 42, 1, 4, 'south').ladder(x, 40, 1, 4, 'north')
    k.house(40, 3, 45, 13, 1, kinds=('home',), way_up=False, plan={'n': 'door', 'e': 'green win', 'w': 'win cat', 's': 'win'})
    k.terrace(41, 4, 44, 12, 6, 'pots')
    k.note(39, 1, 15, 'The master', 'The ladder maker lives here, on the ground floor.', 'He does not like heights. Nobody has asked how he knows.', facing='south')
    k.tub(43, 1, 18, 'tree', h=4).tub(43, 1, 40, 'tree', h=4).tub(4, 1, 44, 'tree', h=3).well(43, 34)
    k.bench(41, 1, 21, 'east', 3, 'birch_stairs')
    k.chest(30, 21, 22, 'south').chest(16, 1, 12, 'south')
    return k.edge().settle()


# 12. The inn

MOON = ['..hh...', '.hh....', 'hh...w.', 'hh.....', 'hh..w..', '.hh...h', '..hhhh.']


def reading_inn(c):
    """The inn for readers who stay is a bed. Its headboard is a house front, the rooms lie in the mattress and the blanket has slipped off to one side as a stair of patches. A book lies face
    down on it as a tent and a cat sleeps at the foot, which is room nine. Under the bed they serve breakfast between balls of dust."""
    k = Street(c.build('library_town_12', (48, 40, 48), 'the inn for readers who stay for one more chapter. The cat came with the bed')).pave(
        lambda x, z: CUT if (x // 3 + z // 3) % 2 else SAND)
    WOOD, PLANK, HONEY = 'stripped_jungle_wood', 'jungle_planks', 'honeycomb_block'
    CLOTH = ('white_wool', SKY, 'white_wool', SEA, 'yellow_wool', INK, SKY, 'white_wool', 'yellow_wool', SEA)

    def patch(u, v):
        """The colour of the blanket: patches five wide, some of them chequered."""
        a, b = u // 5, v // 5
        n = (a * 7 + b * 3 + a * b) % 10
        return CLOTH[(n + 3) % 10] if n % 4 == 1 and (u + v) % 2 else CLOTH[n]

    # the headboard, which is a front with five floors
    k.house(2, 10, 6, 37, 5, wall=PLANK, base=ASH, sides='wn', kinds=('home', 'read', 'home', 'home', 'read'), plan={
        'w': 'win door bench win door green', 'w1': 'box win balcony balcony win box', 'w2': 'win balcony win win balcony win', 'w3': 'box win balcony balcony win box', 'w4': 'win loggia win win loggia win', 'n': 'win', 'n+': 'win'})
    for z in (8, 39):
        k.fill(3, 1, z - 1, 5, 28, z + 1, WOOD).fill(3, 1, z - 1, 5, 1, z + 1, WHITE).ball(4, 30.5, z, 2.7, HONEY)
        k.fill(43, 1, z - 1, 45, 18, z + 1, WOOD).fill(43, 1, z - 1, 45, 1, z + 1, WHITE).ball(44, 20.4, z, 2.4, HONEY)
    for z in range(12, 36):
        for y in range(26, 37):
            d = math.hypot((z - 23.5) * 0.76, y - 25)
            if d <= 8.6:
                hole = math.hypot(z - 23.5, y - 29) < 3.3
                k.set(6, y, z, WOOD if d > 7.4 else 'air' if hole else PLANK)
                if 3.3 <= math.hypot(z - 23.5, y - 29) < 4.2:
                    k.set(6, y, z, WHITE)
    k.terrace(3, 12, 5, 35, 26, 'pots')

    # under the bed
    for x in range(7, 44):
        for z in range(10, 38):
            k.set(x, 9, z, PLANK)
            if z in (10, 37):
                k.fill(x, 7, z, x, 9, z, WOOD)
    for x in (12, 18, 24, 30, 36):
        for z in (10, 37):
            k.fill(x, 1, z, x + 1, 6, z, PIER).set(x, 1, z, CARVED).set(x + 1, 1, z, CARVED)
            for dx, way in ((-1, 'east'), (2, 'west')):
                k.set(x + dx, 6, z, 'smooth_quartz_stairs[facing=%s,half=top]' % way)
        for z in (17, 30):
            k.fill(x, 1, z, x, 8, z, WOOD).set(x, 1, z, WHITE)
    for x, z in ((14, 13), (21, 13), (28, 14), (34, 13), (15, 33), (22, 33), (34, 26), (28, 34)):
        k.table(x, 1, z, 2, 1, 'birch').set(x, 2, z, k.rng.choice((OPEN, 'decorated_pot', 'cake'))).set(x + 1, 2, z, k.rng.choice(('potted_fern', SHUT % 2, 'flower_pot')))
        k.chair(x, 1, z - 1, 'south', 'birch_stairs').chair(x + 1, 1, z + 1, 'north', 'birch_stairs')
    k.fill(26, 1, 20, 32, 1, 20, PLANK).fill(26, 1, 21, 26, 1, 25, PLANK).fill(32, 1, 21, 32, 1, 24, PLANK).fill(27, 1, 26, 32, 3, 26, HOLE)
    for i, x in enumerate(range(26, 33)):
        k.set(x, 2, 20, (OPEN, 'air', 'decorated_pot', 'cake', 'air', SHUT % 3, 'potted_fern')[i])
        if x > 26:
            k.set(x, 4, 26, ('decorated_pot', 'flower_pot', 'lantern')[i % 3]).set(x, 2, 26, k.roll())
    k.set(28, 1, 25, 'water_cauldron[level=3]').set(30, 1, 25, 'barrel[facing=up]').set(31, 1, 25, 'smoker[facing=north,lit=false]')
    for x, z, r in ((20, 26, 1.6), (38, 16, 1.9), (39, 32, 1.4)):  # dust, and it has ears
        k.ball(x, r, z, r, 'light_gray_wool')
        for s in (-1, 1):
            k.fill(x + s, round(2 * r), z, x + s, round(2 * r) + 2, z, 'light_gray_wool')
    for x in range(10, 42, 6):
        for z in (14, 23, 32):
            k.soft(x, 8, z, 'lantern[hanging=true]')
    k.note(25, 1, 28, 'Under the bed', 'Breakfast until noon. Readers may have it at any time.', 'Please do not feed the dust.', facing='south')

    # the mattress with its rooms
    k.house(7, 11, 43, 36, 1, y=9, high=6, wall='white_concrete', roof=False, way_up=False, sides='ns', kinds=('bare',), plan={'n0': 'win win box win win win box win', 's0': 'win box win - - - win win'})
    for x in range(7, 44):
        for z in (11, 36):
            for y in range(10, 15):
                if k.get(x, y, z) and 'white_concrete' in k.get(x, y, z) and x % 4 == 0:
                    k.set(x, y, z, 'light_blue_concrete')
    for x in range(7, 44):
        for z in range(11, 37):
            if x > 15:
                k.set(x, 15, z, patch(x, z))
            else:
                k.set(x, 15, z, 'white_wool')
    for z in (21, 26):  # a passage and rooms on both sides of it
        k.fill(8, 10, z, 42, 14, z, 'birch_planks')
    for n, x in enumerate((8, 15, 22, 29, 36)):
        if n:
            k.fill(x - 1, 10, 12, x - 1, 14, 20, 'birch_planks').fill(x - 1, 10, 27, x - 1, 14, 35, 'birch_planks')
        for z0, z1, dz, out in ((12, 20, 21, 'south'), (27, 35, 26, 'north')):
            door = x + 3
            k.door(door, 10, dz, out, 'birch_door')
            keep = {(door, 10, dz + (-1 if dz == 21 else 1)), (door, 10, dz + (-2 if dz == 21 else 2))}
            k.furnish(x, z0, x + 5, z1, 10, ('home', 'home', 'read')[(n + z0) % 3], 5, keep)
            k.bed(x + 1, 10, z0 if dz == 21 else z1, 'east', ('light_blue', 'white', 'cyan', 'yellow', 'blue')[n]) if k.empty(x + 1, 10, z0 if dz == 21 else z1) and k.empty(x + 2, 10, z0 if dz == 21 else z1) else None
    k.air(8, 10, 22, 42, 14, 25)
    k.flight(9, 1, 23, 'east', 9, 2, 'birch_stairs')
    for x in range(20, 42, 7):
        k.set(x, 14, 22, 'lantern[hanging=true]')

    # the blanket: over the edges, and down to the street on one side
    for x in range(16, 44):
        for z, out in ((10, -1), (37, 1)):
            low = 13 + (x // 5) % 2
            k.set(x, 15, z, patch(x, z)).fill(x, low, z + out, x, 14 + (out < 0), z + out, patch(x, z + out)) if z == 10 or x < 27 else None
            if z == 37:
                k.set(x, 15, z, patch(x, z))
    for i in range(15):
        for z in range(38, 43):
            x, y = 42 - i, 1 + i
            k.fill(x, 1, z, x, y, z, patch(x, z + 15 - y))
            if z == 42:
                for q in range(1, y + 1):
                    k.set(x, q, z, patch(x, 42 + 15 - q))
    k.flight(42, 1, 41, 'west', 15, 2, 'smooth_quartz_stairs')
    k.air(28, 16, 38, 30, 18, 41).fill(24, 15, 38, 27, 15, 42, INK).fill(24, 11, 42, 27, 14, 42, INK).fill(24, 16, 42, 27, 16, 42, 'birch_fence').fill(24, 16, 38, 24, 16, 42, 'birch_fence')

    # the pillow
    for x in range(6, 16):
        for z in range(11, 37):
            u, v = abs(x - 10.6) / 5.0, abs(z - 23.5) / 13.0
            if u >= 1 or v >= 1:
                continue
            h = 5.6 * (1 - u ** 3) ** 0.5 * (1 - v ** 4) ** 0.5 - (1.1 if abs(z - 23.5) < 4 and u < 0.6 else 0)
            top = 15 + round(h)
            for y in range(16, top + 1):
                k.set(x, y, z, 'white_wool' if y >= top - (1 if u > 0.55 or v > 0.75 else 0) or u > 0.82 or v > 0.88 else 'air')
    k.air(13, 16, 23, 16, 17, 24).fill(6, 21, 23, 6, 22, 24, 'air').fill(6, 16, 23, 6, 17, 24, 'air')
    for z, way in ((14, 'west'), (17, 'west'), (29, 'west'), (32, 'west')):
        if k.empty(10, 16, z) and k.empty(9, 16, z):
            k.bed(10, 16, z, way, 'white')
    k.set(9, 16, 20, 'birch_slab[type=top]').set(9, 17, 20, OPEN).set(9, 16, 27, 'lantern').set(9, 16, 12, 'lantern') if k.empty(9, 16, 20) else None
    k.chair(9, 20, 23, 'east', 'birch_stairs') if k.empty(9, 20, 23) else None

    # a book left face down
    for z in range(13, 35):
        for i in range(10):
            for s in (-1, 1):
                x, y = 24 + (0 if s < 0 else 1) + s * (9 - i), 16 + i
                edge = z in (13, 34)
                k.set(x, y, z, INK if not edge else HONEY)
                if i < 9:
                    k.set(x, y + 1, z, INK if not edge else HONEY)
                for q in (1, 2):  # its pages
                    if y - q > 15 and 13 < z < 34:
                        k.set(x, y - q, z, 'white_concrete' if (q + z) % 2 else WHITE)
                for q in range(16, y - 2 if 13 < z < 34 else y):
                    k.set(x, q, z, 'air')
    k.fill(24, 26, 13, 25, 26, 34, HONEY)
    for s in (-1, 1):  # what it is called: nobody can read it from here
        for j, z0 in enumerate((17, 20, 23, 26, 29)):
            for w in range(2 if j != 2 else 3):
                i = 5 + (j % 2)
                x = 24 + (0 if s < 0 else 1) + s * (9 - i)
                k.set(x, 17 + i, z0 + w, HONEY).set(x, 16 + i, z0 + w, HONEY) if w < 2 else None
    for x, z in ((21, 17), (27, 30), (21, 28)):
        k.set(x, 16, z, 'birch_slab[type=top]').set(x, 17, z, OPEN if z != 28 else 'lantern').chair(x, 16, z + 1, 'north', 'birch_stairs')
    k.set(27, 16, 18, HOLE).set(27, 17, 18, 'lantern').set(22, 16, 23, 'potted_fern')
    k.note(27, 16, 26, 'Chapter eleven', 'Whoever put this down wanted to keep the place.', 'We have not turned it over. We are waiting too.', facing='west')

    # the cat, which is room nine
    FUR, GINGER = 'white_wool', 'orange_wool'

    def fur(x, y, z):
        return GINGER if (x > 38 and z < 24 and y > 17) or (math.hypot(x - 35.5, z - 19) < 2.6) or (z > 29 and x > 37 and y > 18) else FUR

    for x in range(31, 44):
        for y in range(16, 27):
            for z in range(12, 37):
                body = ((x - 37.5) / 5.4) ** 2 + ((y - 15.5) / 6.4) ** 2 + ((z - 22.5) / 8.2) ** 2
                room = ((x - 37.5) / 4.3) ** 2 + ((y - 15.5) / 5.3) ** 2 + ((z - 22.5) / 7.0) ** 2
                head = math.sqrt((x - 36.5) ** 2 + ((y - 18.4) * 1.12) ** 2 + (z - 31.4) ** 2)
                if body <= 1:
                    k.set(x, y, z, 'air' if room <= 1 else fur(x, y, z))
                elif head <= 3.75:
                    k.set(x, y, z, fur(x, y, z))
    for x, s in ((33, 1), (39, -1)):  # ears
        k.fill(x, 21, 31, x + s, 21, 32, fur(x, 21, 31)).fill(x, 22, 31, x + s, 22, 31, fur(x, 22, 31)).set(x, 23, 31, fur(x, 23, 31)).set(x + s, 22, 32, 'pink_wool').set(x, 21, 33, fur(x, 21, 33))
    face = max(z for z in range(28, 38) if not k.empty(36, 18, z))
    for x in (34, 35, 38, 39):  # it is asleep
        z = max(z for z in range(28, 38) if not k.empty(x, 19, z))
        k.set(x, 19, z, 'brown_wool')
    k.set(36, 18, face, 'pink_wool').set(37, 18, face, 'pink_wool')
    k.limb([(39, 16.6, 15), (35, 16.6, 13.6), (32.2, 16.6, 17), (31.8, 16.6, 22)], 1.3, 1.0, GINGER)
    k.air(31, 16, 25, 34, 17, 25)
    k.set(34, 17, 26, 'air')
    for z, dye in ((19, 'light_blue'), (27, 'white')):
        k.bed(36, 16, z, 'east', dye) if k.empty(36, 16, z) and k.empty(37, 16, z) else None
    k.set(40, 16, 21, 'birch_slab[type=top]').set(40, 17, 21, 'lantern')
    k.note(35, 16, 22, 'Room nine', 'It is warm and it purrs. It cannot be booked. It decides.', facing='east')
    k.chest(39, 16, 20, 'west')
    for x in (24, 38):  # up into the book and up into the cat
        k.fill(x, 10, 24, x, 14, 24, WOOD).air(x, 15, 25, x, 17, 25).ladder(x, 25, 10, 15, 'south')
    k.air(4, 11, 11, 5, 12, 12)

    # the foot of the bed, the table beside it and a pair of slippers
    for z in range(10, 38):
        k.fill(44, 7, z, 44, 9, z, WOOD).fill(44, 15, z, 44, 17, z, WOOD)
        if z % 3 == 0:
            k.fill(44, 10, z, 44, 14, z, WOOD)
        k.set(44, 18, z, 'jungle_slab[type=bottom]')
    for z in (16, 23, 24, 31):
        k.fill(44, 1, z, 44, 6, z, PIER)
        for dz, way in ((-1, 'south'), (1, 'north')):
            k.soft(44, 6, z + dz, 'smooth_quartz_stairs[facing=%s,half=top]' % way)
    k.house(9, 1, 18, 8, 3, kinds=('store', 'home', 'read'), sides='new', plan={'n': 'bench win', 'n1': 'loggia loggia', 'n2': 'balcony balcony', 'e': 'door', 'w': 'win', 'e+': 'win', 'w+': 'box'})
    k.drum(12, 16, 22, 4.6, 2.5, 'glass', inside='water').disc(12, 21, 4.6, 2.5, 'air').disc(12, 22, 4.6, 2.5, 'air')
    for y in (21, 22):
        for x in range(9, 16):
            for z in range(1, 9):
                if 1.6 < math.hypot(x - 12, z - 4.6) <= 2.7:
                    k.set(x, y, z, 'glass')
    k.fill(15, 16, 5, 17, 16, 7, INK).fill(15, 17, 5, 17, 17, 6, 'white_wool')
    for x0 in (8, 15):  # slippers
        for x in range(x0, x0 + 6):
            for z in range(38, 48):
                u = abs(x - x0 - 2.5)
                if z == 47 and u > 1.6 or z == 38 and u > 2:
                    continue
                k.set(x, 1, z, 'white_wool' if 0.6 < u < 2 and z < 46 else WOOD)
                if z > 41:
                    h = 5 - round(u * u * 0.45) - (z > 45)
                    for y in range(2, h + 1):
                        k.set(x, y, z, SEA if y == h or u > 1.9 or z == 47 else 'air')
        k.ball(x0 + 2.5, 6, 45, 1.2, 'white_wool')
        k.set(x0 + 2, 2, 44, 'white_wool').set(x0 + 3, 2, 45, 'potted_fern')
    k.note(14, 1, 40, 'Slippers', 'Please leave them. Somebody will want to get up one day.', facing='south')
    for x, z in ((23, 4), (31, 4), (39, 4)):
        k.tub(x, 1, z, 'tree', h=4)
    k.bench(26, 1, 3, 'south', 3, 'birch_stairs').bench(34, 1, 3, 'south', 3, 'birch_stairs')
    k.washing((21, 6), (41, 6), 7, posts=True)
    return k.edge().settle()


# 13. The paper market

def paper_square(c):
    """The square where paper is sold lies under one single sheet of it, laid over four houses and held down by four weights: a ball of glass, a brass weight, three books and a shell. Somebody
    has cut a square out of the middle and folded it into a bird, which stands on the fountain in the light of the hole."""
    k = Street(c.build('library_town_13', (48, 36, 48), 'the paper market. It was ordered as one sheet and nobody had said how large')).pave(
        lambda x, z: WHITE if max(abs(x - 23.5), abs(z - 23.5)) in (6.5, 7.5) else CUT if (x + z) % 2 else SAND)
    PAPER, LINE, BLUE, HONEY, WOOD, BRASS = 'white_concrete', 'light_blue_concrete', 'blue_concrete', 'honeycomb_block', 'stripped_jungle_wood', 'waxed_cut_copper'

    # four houses at the corners
    k.house(3, 3, 14, 14, 2, roof=True, kinds=('store', 'home'), plan={'n': 'shop door', 'w': 'win bench', 's': 'win shop', 'e': 'shop win', 'n1': 'balcony win', 'w1': 'box win', 's1': 'win -', 'e1': 'win balcony'})
    k.house(33, 3, 44, 14, 2, roof=True, kinds=('work', 'read'), cloth=(SEA, 'white_wool'), plan={'n': 'win shop', 'e': 'door bench', 's': 'shop win', 'w': 'win arch', 'n1': 'win loggia', 'e1': 'balcony box', 's1': 'win -', 'w1': 'win box'})
    k.house(3, 33, 14, 44, 2, roof=True, kinds=('food', 'home'), cloth=('yellow_wool', 'white_wool'), plan={'s': 'door shop', 'w': 'shop green', 'n': 'win arch', 'e': 'win shop', 's1': 'box balcony', 'w1': 'win balcony', 'n1': '- win', 'e1': 'box win'})
    k.house(33, 33, 44, 44, 2, roof=True, kinds=('store', 'work'), cloth=(INK, 'white_wool'), plan={'s': 'win door', 'e': 'arch win', 'n': 'win shop', 'w': 'shop win', 's1': 'win box', 'e1': 'win balcony', 'n1': '- win', 'w1': 'balcony win'})

    # the sheet
    def sheet(x, z):
        far = min(max(x0 - x, x - x1, z0 - z, z - z1, 0) for x0, z0, x1, z1 in ((2, 2, 15, 15), (32, 2, 45, 15), (2, 32, 15, 45), (32, 32, 45, 45)))
        y = 12 - 2.7 * (1 - math.exp(-far / 3.0)) * (1 + 0.35 * math.sin(x * 0.42 + z * 0.23))
        tip = min(x, 47 - x) + min(z, 47 - z)
        y += 6.5 * max(0, (8 - tip) / 7) ** 1.6
        rim = min(x, 47 - x, z, 47 - z)
        return y + (0.9 * (3 - rim) if rim < 3 and far > 3 else 0)

    hole = lambda x, z: 15 < x < 32 and 15 < z < 32  # noqa: E731
    top = {(x, z): round(sheet(x, z)) for x in range(1, 47) for z in range(1, 47) if not hole(x, z) and min(x, 47 - x) + min(z, 47 - z) > 2}
    for (x, z), y in top.items():
        low = min([top.get((x + dx, z + dz), 99) for dx, dz in DIRS.values()] + [y])
        words = z % 4 == 1 and 7 < x < 43 and 4 < z < 43 and (x * 3 + z * 7) % 11 not in (0, 1)
        for q in range(min(low + 1, y), y + 1):
            k.set(x, q, z, HONEY if x == 6 else LINE if words else SAND)
        for q in range(y + 1, 14):
            if not k.empty(x, q, z):
                k.set(x, q, z, 'air')
    for x, z in ((15, 15), (32, 15), (15, 32), (32, 32), (24, 2), (24, 45), (2, 24), (45, 24)):  # poles under it
        y = 1
        while y < 16 and (x, z) in top and y < top[(x, z)] and k.empty(x, y, z):
            k.set(x, y, z, 'stripped_birch_log[axis=y]')
            y += 1

    # the bird on the fountain, folded out of what was missing
    basin = k.plan(lambda x, z: math.hypot(x - 23.5, z - 23.5) <= 6.7)
    for x, z in basin:
        k.set(x, 0, z, LINE).set(x, 1, z, 'water')
    for x, z in k.rim(basin):
        k.set(x, 1, z, CUT).set(x, 2, z, 'smooth_quartz_slab[type=bottom]')
    k.fill(23, 1, 23, 24, 11, 24, WHITE)
    for y, r in ((4, 2.2), (5, 3.1)):
        k.disc(23.5, y, 23.5, r, CUT)
    k.disc(23.5, 5, 23.5, 1.5, 'water').fill(23, 5, 23, 24, 5, 24, WHITE)
    for x, z in ((20, 23), (27, 24), (24, 20), (23, 27)):
        k.set(x, 5, z, BLUE).fill(x, 2, z, x, 4, z, 'light_blue_stained_glass_pane').set(x, 1, z, 'light_blue_stained_glass_pane[waterlogged=true]')

    def fold(x, y, z, u=1):
        k.set(x, y, z, LINE if round(u) % 4 == 0 else PAPER)

    CX, CY, CZ = 23.5, 15.5, 23.5
    for x in range(18, 30):
        for y in range(10, 22):
            for z in range(16, 32):
                if abs(x - CX) / 3.6 + abs(y - CY) / 5.0 + abs(z - CZ) / 7.0 <= 1:
                    fold(x, y, z)
    for s in (-1, 1):  # the wings, tilted so that the street sees them
        for i in range(40):
            t = i / 39
            half = 6.2 * (1 - t) + 0.5
            for j in range(-14, 15):
                w = j / 14 * half
                x, y, z = CX + s * (1 + 13.5 * t), CY + 2.4 + 9.5 * t ** 1.2 - 0.72 * w, CZ - 0.5 + 0.72 * w
                fold(x, y, z, w / 0.8 + 2)
    k.limb([(CX, CY + 1, CZ + 3), (CX, CY + 11, CZ + 10.5)], 1.8, 0.8, PAPER).limb([(CX, CY + 11, CZ + 10.5), (CX, CY + 8.4, CZ + 15)], 0.8, 0.3, PAPER)
    k.limb([(CX, CY + 1, CZ - 3), (CX, CY + 13, CZ - 13)], 1.8, 0.35, PAPER)
    k.note(21, 1, 31, 'The bird', 'Somebody cut it out of the middle of the sheet.', 'We were angry until it was finished. It has turned white in the sun since.', facing='south')

    # the four weights, each with a room
    GX, GZ = 9, 8
    k.disc(GX, 13, GZ, 4.6, BRASS).disc(GX, 14, GZ, 5.1, BRASS)
    k.ball(GX, 18.5, GZ, 5.6, 'glass', hollow=1.1)
    for x in range(3, 16):
        for z in range(2, 15):
            r = math.hypot(x - GX, z - GZ)
            if r <= 4.4:
                k.set(x, 14, z, 'grass_block')
                if 1.7 < r < 4 and (x * 5 + z * 3) % 4 == 0 and abs(x - GX) > 1:
                    k.grow(x, 15, z, k.rng.choice(('cornflower', 'pink_tulip', 'azure_bluet', 'fern', 'allium')))
    k.fill(GX, 15, GZ - 1, GX, 18, GZ - 1, 'stripped_birch_log[axis=y]').ball(GX, 20, GZ - 1, 2.3, 'flowering_azalea_leaves[persistent=true]').bench(GX + 1, 15, GZ - 3, 'south', 3, 'birch_stairs')
    k.set(GX + 6, 13, GZ, 'birch_stairs[facing=west,half=bottom]').set(GX + 5, 14, GZ, 'birch_stairs[facing=west,half=bottom]').air(GX + 4, 15, GZ, GX + 5, 17, GZ).air(GX + 6, 14, GZ, GX + 6, 16, GZ)
    k.note(GX + 2, 15, GZ + 2, 'Glass', 'If you turn the ball over it snows. We have not found anybody strong enough.', facing='west')

    BX, BZ = 39, 8
    k.drum(BX, 13, 19, BZ, 4.7, BRASS, inside='air').disc(BX, 13, BZ, 4.7, 'gold_block').disc(BX, 19, BZ, 4.7, 'gold_block').disc(BX, 20, BZ, 3.6, BRASS)
    k.fill(BX, 21, BZ, BX, 22, BZ, BRASS).ball(BX, 24.6, BZ, 2.5, 'gold_block')
    for a, b in ((0, -4), (4, 0), (0, 4)):
        for w in (-1, 0, 1):
            x, z = BX + a + (w if b else 0), BZ + b + (w if a else 0)
            k.fill(x, 15, z, x, 16, z, 'glass')
    k.disc(BX, 13, BZ, 3.6, 'birch_planks').air(BX - 5, 14, BZ, BX - 4, 16, BZ).set(BX - 5, 13, BZ, 'birch_stairs[facing=east,half=bottom]')
    k.furnish(BX - 3, BZ - 3, BX + 3, BZ + 2, 14, 'work', 4, {(x, 14, BZ) for x in range(BX - 4, BX + 2)} | {(BX - 1, 14, BZ - 1)})
    k.set(BX, 14, BZ + 2, 'birch_slab[type=top]').set(BX, 15, BZ + 2, OPEN).set(BX + 2, 14, BZ, HOLE).set(BX + 2, 15, BZ, 'decorated_pot').set(BX, 18, BZ, 'lantern[hanging=true]')
    k.note(BX - 1, 14, BZ - 2, 'Brass', 'This weight is exactly as heavy as it is.', 'All other weights in town are measured against it.', facing='south')

    for (x0, z0, x1, z1), y0, y1, skin, open_ in (((3, 33, 13, 41), 13, 17, BLUE, 'n'), ((4, 33, 13, 42), 18, 21, HONEY, 'e'), ((3, 34, 12, 41), 22, 24, 'cyan_concrete', 'n')):
        k.fill(x0, y0, z0, x1, y1, z1, skin)
        for x in range(x0, x1 + 1):  # its pages show on three sides
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or z in (z0, z1)) and not {'n': z == z0, 'e': x == x1}[open_]:
                    k.fill(x, y0 + 1, z, x, y1 - 1, z, PAPER if (x + z) % 2 else WHITE)
    k.air(5, 14, 35, 11, 16, 39).air(6, 19, 35, 11, 20, 39).air(8, 14, 40, 8, 15, 41).set(8, 13, 42, 'birch_stairs[facing=north,half=bottom]')
    k.ladder(6, 35, 14, 24, 'south').air(6, 25, 35, 6, 26, 35)
    k.furnish(5, 35, 11, 39, 14, 'read', 3, {(8, 14, 39), (8, 14, 38), (6, 14, 36), (6, 14, 35)}).bed(10, 19, 36, 'east', 'light_blue')
    k.set(8, 19, 39, 'birch_slab[type=top]').set(8, 20, 39, OPEN).set(7, 19, 39, 'lantern').set(9, 16, 37, 'lantern[hanging=true]')
    k.set(4, 25, 35, 'birch_fence').terrace(4, 36, 11, 40, 25, 'bench pots')

    SX, SZ = 39, 37
    for y in range(13, 30):
        for x in range(31, 48):
            for z in range(29, 46):
                r, a = math.hypot(x - SX, z - SZ), math.atan2(z - SZ, x - SX)
                wave = 0.5 + 0.5 * math.cos(a - (y - 13) * TAU / 4.6)
                big = 5.0 * (1 - (y - 13) / 16.5) ** 0.8 + 0.75 * wave * (1 - (y - 13) / 20)
                if r <= big:
                    k.set(x, y, z, 'air' if r <= big - 1.75 and 13 < y < 22 else HONEY if wave < 0.07 else WHITE)
    k.disc(SX, 13, SZ, 3.2, 'birch_planks').air(SX - 7, 14, SZ, SX - 3, 16, SZ).set(SX - 6, 13, SZ, 'birch_stairs[facing=east,half=bottom]')
    k.chair(SX - 1, 14, SZ + 2, 'north', 'birch_stairs').chair(SX + 2, 14, SZ - 1, 'west', 'birch_stairs').set(SX, 14, SZ - 2, 'birch_slab[type=top]').set(SX, 15, SZ - 2, 'lantern')
    k.note(SX + 2, 14, SZ + 1, 'Shell', 'Sit down and be quiet. You can hear the sea.', 'It is over there, behind the customs shed.', facing='west')

    # up through the sheet, from the houses and by a strip that hangs into the street
    for x0, z0 in ((3, 3), (33, 3), (3, 33), (33, 33)):
        k.flight(x0 + 10, 6, z0 + 10, 'west', 7, 1, 'birch_stairs')
        k.air(x0 + 2, 13, z0 + 10, x0 + 4, 15, z0 + 10)
        for x in range(x0 + 5, x0 + 9):
            k.set(x, 13, z0 + 11, 'birch_fence')
    k.flight(16, 1, 47, 'north', 10, 4, 'smooth_sandstone_stairs')

    # what is for sale
    def stall(x, z, way, cloth, goods, more):
        for i in range(-2, 3):
            a, b = k.way(way, 0, i)
            p, q = k.way(way, -2, i)
            k.set(x + a, 1, z + b, 'birch_planks' if i % 2 else HOLE)
            k.set(x + a, 2, z + b, k.rng.choice(goods))
            for y in (1, 2, 3):
                k.set(x + p, y, z + q, HOLE if (i + y) % 3 == 0 else k.rng.choice(more))
            for d in (1, 0, -1, -2):
                c, e = k.way(way, d, i)
                k.set(x + c, 5 if d < 0 else 4, z + e, cloth if i % 2 else 'white_wool')
        for i in (-2, 2):
            a, b = k.way(way, 1, i)
            k.fill(x + a, 1, z + b, x + a, 3, z + b, 'birch_fence')

    ROLLS, SHEETS = ('white_candle[candles=3,lit=false]', 'decorated_pot', 'air', OPEN), (OPEN, OPEN, 'smooth_quartz_slab[type=bottom]', 'air', 'light_blue_carpet', 'yellow_carpet')
    for x, z, way, cloth, goods, more in ((20, 5, 'north', SKY, SHEETS, (BALE, 'white_wool')), (28, 5, 'north', 'yellow_wool', ROLLS, (ROLL, BALE)), (20, 11, 'south', SEA, ('white_carpet', 'cyan_carpet', 'yellow_carpet', 'light_blue_carpet'), ('white_wool', SKY, 'yellow_wool', SEA, INK)),
                                          (28, 11, 'south', INK, ('potted_fern', 'decorated_pot', OPEN), (ROLL, 'birch_planks')), (5, 20, 'west', 'yellow_wool', SHEETS, (BALE, ROLL)), (5, 28, 'west', SKY, ROLLS, ('white_wool', BALE)),
                                          (42, 20, 'east', INK, ROLLS, (ROLL, BALE)), (42, 28, 'east', SEA, SHEETS, ('white_wool', SKY, BALE)), (28, 42, 'south', SKY, ('white_carpet', 'yellow_carpet', 'cake', 'potted_azalea_bush'), ('white_wool', 'yellow_wool')),
                                          (28, 36, 'north', 'yellow_wool', SHEETS, (ROLL, BALE))):
        stall(x, z, way, cloth, goods, more)
    for x, z in ((18, 8), (29, 8), (8, 18), (8, 29), (39, 18), (39, 29), (24, 38), (30, 39), (24, 9), (13, 24), (36, 24)):
        y = top[(x, z)] - 1
        while not k.empty(x, y, z):
            y -= 1
        k.set(x, y, z, 'lantern[hanging=true]') if (x + z) % 2 else k.fill(x, y - 1, z, x, y, z, 'iron_chain[axis=y]').set(x, y - 2, z, 'smooth_quartz_slab[type=top]').set(
            x - 1, y - 2, z, 'smooth_quartz_stairs[facing=west,half=bottom]').set(x + 1, y - 2, z, 'smooth_quartz_stairs[facing=east,half=bottom]')
    k.note(33, 1, 16, 'Paper', 'We ordered one sheet and forgot to say how large.', 'It was delivered on time. It took a week to put it down.', facing='west')
    k.chest(12, 1, 5, 'south').chest(BX + 2, 14, BZ - 2, 'south')
    return k.edge().settle()


# 14. The observatory of the date stamp

TODAY = ['bbbbb..bbb..bbbb...bbb..b...b', '..b...b...b.b...b.b...b.b...b', '..b...b...b.b...b.b...b..b.b.', '..b...b...b.b...b.bbbbb...b..', '..b...b...b.b...b.b...b...b..', '..b...b...b.b...b.b...b...b..', '..b....bbb..bbbb..b...b...b..']


def stamp_tower(c):
    """The stars are to be watched from here, to find out which date belongs on the stamp. The building is that stamp: a foot of wood on four houses, a turned neck and a knob painted like the sky at
    night, with a telescope in it. It says TODAY, so nobody has ever had to change it, and the first print of it lies in the street."""
    k = Street(c.build('library_town_14', (48, 38, 48), 'the observatory of the date stamp. It says TODAY and has not had to be changed since')).pave(
        lambda x, z: SAND if (x + z) % 2 or z > 35 else CUT)
    WOOD, PLANK, EDGE, HONEY, BLUE, RUBBER, GOLD, BRASS = 'stripped_jungle_wood', 'jungle_planks', 'stripped_jungle_log[axis=%s]', 'honeycomb_block', 'blue_concrete', 'light_blue_concrete', 'gold_block', 'waxed_cut_copper'
    X0, Z0, X1, Z1, CX, CZ = 7, 6, 40, 33, 23.5, 19.5

    def print_(z0, y, block):
        for j, row in enumerate(TODAY):
            for i, letter in enumerate(row):
                if letter != '.':
                    k.set(37 - i, y, z0 + 6 - j, block)

    # four houses for legs
    k.house(7, 6, 15, 14, 1, high=7, roof=False, way_up=False, kinds=('work',), plan={'n': 'door win', 'w': 'win bench', 's': 'arch', 'e': 'win shop'})
    k.house(32, 6, 40, 14, 1, high=7, roof=False, way_up=False, kinds=('read',), cloth=(SEA, 'white_wool'), plan={'n': 'shop door', 'e': 'win green', 's': 'arch', 'w': 'win'})
    k.house(7, 25, 15, 33, 1, high=7, roof=False, way_up=False, kinds=('store',), cloth=('yellow_wool', 'white_wool'), plan={'s': 'win shop', 'w': 'bench win', 'n': 'arch', 'e': 'door win'})
    k.house(32, 25, 40, 33, 1, high=7, roof=False, way_up=False, kinds=('home',), plan={'s': 'win door', 'e': 'shop win', 'n': 'arch', 'w': 'win'})
    for x0, z0 in ((7, 6), (32, 6), (7, 25), (32, 25)):
        for a in (2, 6):
            for x, z in ((x0 + a, z0), (x0 + a, z0 + 8), (x0, z0 + a), (x0 + 8, z0 + a)):
                k.set(x, 5, z, 'light_blue_stained_glass')

    # the foot of the stamp: rubber below, wood above, rooms inside
    for x in range(X0 - 1, X1 + 2):
        for z in range(Z0 - 1, Z1 + 2):
            o = min(x - X0, X1 - x, z - Z0, Z1 - z)
            corner = min(x - X0, X1 - x) + min(z - Z0, Z1 - z) < 0
            if o >= 0:
                k.set(x, 7, z, RUBBER if o else BLUE).set(x, 8, z, PLANK).set(x, 13, z, PLANK if o else WOOD)
            for y in range(8, 14):
                if o == 0:
                    k.set(x, y, z, WOOD if y in (8, 12, 13) or (x - X0) % 6 in (0, 5) and z in (Z0, Z1) or (z - Z0) % 6 in (0, 5) and x in (X0, X1) else 'glass' if y in (10, 11) and ((x + z) % 6 in (1, 2, 3)) else PLANK)
                elif o == -1 and y in (8, 12) and not corner:
                    out = 'west' if x < X0 else 'east' if x > X1 else 'north' if z < Z0 else 'south'
                    k.set(x, y, z, 'jungle_stairs[facing=%s,half=%s]' % (BACK[out], 'top' if y == 12 else 'bottom'))
                elif o > 0 and 8 < y < 13:
                    k.set(x, y, z, 'air')
    print_(16, 6, BLUE)
    print_(38, 0, BLUE)
    for x, z in ((39, 41), (40, 43), (7, 39), (8, 45), (41, 40), (24, 46), (5, 42)):  # it dripped a little
        k.set(x, 0, z, BLUE if (x + z) % 2 else RUBBER)
    for z in (11, 19, 28):  # the wheels one would set the date with
        for x, s in ((X0 - 1, -1), (X1 + 1, 1)):
            for y in range(6, 15):
                for w in range(z - 4, z + 5):
                    r = math.hypot(y - 10.4, w - z)
                    if r <= 3.3:
                        k.set(x + s, y, w, GOLD if r < 0.7 else WOOD if r < 1.9 else BRASS if r <= 2.7 or int((math.atan2(y - 10.4, w - z) + math.pi) / TAU * 16) % 2 else 'air')
            k.set(x, 10, z, WOOD)
    # stairs up in two of the legs
    k.flight(8, 1, 7, 'east', 8, 1, 'birch_stairs')
    k.flight(39, 1, 32, 'west', 8, 1, 'birch_stairs')
    for x in range(9, 16):
        k.set(x, 9, 8, 'birch_fence')
    for x in range(32, 39):
        k.set(x, 9, 31, 'birch_fence')

    # in the foot: rollers with days on them, and what one needs to find one
    for x in (13, 34):
        for z in range(13, 27):
            for a in range(-2, 3):
                for b in range(-2, 3):
                    if math.hypot(a, b) <= 2.3 and 9 <= 10 + b < 13:
                        k.set(x + a, 10 + b, z, ('white_concrete' if (a + b + z) % 3 else BLUE) if z % 4 else BRASS)
    keep = {(x, 9, z) for x in range(19, 29) for z in range(15, 25)} | {(x, 9, z) for x in range(8, 18) for z in (7, 8)} | {(x, 9, z) for x in range(30, 40) for z in (31, 32)}
    k.furnish(X0 + 1, Z0 + 1, X1 - 1, Z1 - 1, 9, 'read', 4, keep)
    for x, z in ((19, 10), (26, 10), (19, 28), (25, 28)):
        k.table(x, 9, z, 3, 2, 'birch')
        for j in range(3):
            k.work(x + j, 10, z + j % 2, 0.9)
        k.chair(x + 1, 9, z - 1, 'south', 'birch_stairs').chair(x + 1, 9, z + 2, 'north', 'birch_stairs')
    for x in (10, 18, 29, 37):
        for z in (10, 20, 30):
            k.soft(x, 12, z, 'lantern[hanging=true]')

    # the turned neck and the knob
    NECK = {14: 8.6, 15: 7.7, 16: 6.2, 17: 5.4, 18: 5.0, 19: 5.0, 20: 5.6}
    KY, KR = 26.1, 7.6
    for x in range(12, 36):
        for z in range(8, 32):
            r = math.hypot(x - CX, z - CZ)
            for y in range(14, 36):
                if y in NECK:
                    if r <= NECK[y]:
                        k.set(x, y, z, 'air' if r <= 3.9 else HONEY if y == 15 else WHITE if y in (17, 20) else WOOD)
                    continue
                d = math.hypot(r, y - KY)
                if d <= KR + 0.25:
                    star = (x * 7 + y * 13 + z * 5) % 23 == 0
                    k.set(x, y, z, 'birch_planks' if y == 21 else 'air' if d <= KR - 0.95 and y > 21 else GOLD if star else 'white_concrete' if (x * 3 + y * 5 + z * 11) % 31 == 0 else BLUE)
    for y in range(21, 36):  # the slit
        for z in range(18, 32):
            for x in (22, 23, 24, 25):
                if y > 23 and z >= CZ - 1 and k.get(x, y, z) and math.hypot(x - CX, y - KY, z - CZ) > KR - 1:
                    k.set(x, y, z, 'air')
    k.limb([(CX, 24.5, 19), (CX, 31.4, 27.6)], 1.35, 1.35, 'white_concrete')
    for t in (0.3, 0.72):
        k.ball(CX, 24.5 + 6.9 * t, 19 + 8.6 * t, 1.5, GOLD)
    k.ball(CX, 31.9, 28.3, 1.4, 'light_blue_stained_glass')
    k.fill(23, 22, 19, 24, 23, 20, WOOD).set(23, 22, 17, 'birch_stairs[facing=north,half=bottom]').set(24, 22, 17, 'birch_stairs[facing=north,half=bottom]')
    k.air(23, 22, 18, 24, 23, 18)
    k.spiral(24, 20, 9, 21, 'birch_slab', WOOD, r=2, turn=0.5)
    k.fill(24, 22, 20, 24, 23, 20, WOOD)
    for a, b in ((0, -1), (0, 1)):  # out on the foot
        for d in range(3, 10):
            for w in (0, 1):
                k.air(23 + w, 14, 19 + b * d + (b > 0), 23 + w, 16, 19 + b * d + (b > 0))
    for i in range(14):  # a map of the sky round the wall and a bench below it
        a = i * TAU / 14 + 0.2
        x, z = round(CX + 5.6 * math.sin(a)), round(CZ - 5.6 * math.cos(a))
        if k.empty(x, 22, z) and abs(a - math.pi) > 0.6:
            k.set(x, 22, z, HOLE if i % 3 else 'birch_slab[type=top]').set(x, 23, z, k.roll() if i % 3 == 1 else 'lantern' if i % 3 == 0 else OPEN)
    k.note(21, 22, 23, 'The stamp', 'At night we will read from the stars which day it is.', 'It has not been night yet. It has been today the whole time.', facing='north')

    # on the foot: a terrace, an armillary and a sundial
    for x in range(X0, X1 + 1):
        for z in (Z0, Z1):
            k.set(x, 14, z, WOOD if (x - X0) % 6 == 0 else 'birch_fence')
    for z in range(Z0 + 1, Z1):
        for x in (X0, X1):
            k.set(x, 14, z, WOOD if (z - Z0) % 6 == 0 else 'birch_fence')
    AX, AY, AZ = 35, 18, 28
    k.fill(AX, 14, AZ, AX, 15, AZ, WHITE)
    for x in range(AX - 3, AX + 4):
        for y in range(AY - 3, AY + 4):
            for z in range(AZ - 3, AZ + 4):
                p, q, s = x - AX, y - AY, z - AZ
                if any(abs(n) < 0.5 and 2.5 < math.hypot(u, v) <= 3.4 for n, u, v in ((p, q, s), (q, p, s))) or abs(p - s) < 0.8 and 2.6 < math.sqrt(p * p + q * q + s * s) <= 3.4:
                    k.set(x, y, z, GOLD if abs(q) > 0.5 or p else BRASS)
    k.set(AX, AY, AZ, BLUE).fill(AX, 16, AZ, AX, 17, AZ, 'iron_chain[axis=y]') if k.empty(AX, 16, AZ) else k.set(AX, AY, AZ, BLUE)
    k.disc(12, 14, 28, 2.4, 'smooth_quartz_slab[type=bottom]').set(12, 14, 28, HONEY).set(12, 15, 28, HONEY).set(12, 14, 26, 'polished_blackstone_slab[type=bottom]')
    k.terrace(9, 8, 15, 14, 14, 'shade pots bench').terrace(31, 8, 38, 13, 14, 'pots shade bench')
    k.note(14, 14, 31, 'Sundial', 'It agrees with the stamp.', facing='north')

    # under it: the pad, and three offices
    k.fill(17, 1, 13, 30, 1, 25, BRASS).fill(18, 1, 14, 29, 1, 24, INK)
    k.fill(17, 1, 12, 30, 5, 12, BRASS).fill(18, 2, 12, 29, 4, 12, BLUE)
    k.picture(27, 2, 11, 'north', ['w..ww..w', '..ww....', 'w..ww..w'], {'w': 'white_concrete'})
    for x, z in ((17, 7), (30, 7), (17, 31), (30, 31)):
        k.fill(x, 1, z, x, 6, z, PIER).set(x, 1, z, CARVED)
    for x, z in ((20, 9), (27, 9), (20, 28), (27, 28), (11, 19), (36, 19)):
        k.soft(x, 6, z, 'lantern[hanging=true]')
    k.note(16, 1, 9, 'Office for yesterday', 'You are late.', facing='east').note(31, 1, 9, 'Office for today', 'Open.', facing='west').note(16, 1, 29, 'Office for tomorrow', 'Opens tomorrow.', facing='east')
    k.bench(20, 1, 34, 'south', 3, 'birch_stairs').bench(28, 1, 34, 'south', 3, 'birch_stairs').well(43, 19)
    for x, z in ((4, 37), (43, 37), (4, 19)):
        k.tub(x, 1, z, 'tree', h=4)
    k.chest(9, 9, 29, 'east').chest(38, 1, 8, 'south')
    return k.edge().settle()


# On the quay: the crane

def quay_crane(c):
    """The crane on the quay is a crane. It stands on two orange legs at the water's edge and holds a bale of scrolls in its beak. The two wheels at its sides, where the wings would be, are what
    one walks in to lift it. A ladder leads up its neck to a seat on its head."""
    k = Street(c.build('library_quay_crane', (24, 34, 22), 'the crane on the quay. The drawing office was asked for a crane and this came back'))
    WOOD, HONEY, BLUE, FEATHER, LEG = 'stripped_jungle_wood', 'honeycomb_block', 'blue_concrete', 'white_concrete', 'orange_concrete'
    for x in range(24):
        for z in range(22):
            k.set(x, 0, z, WHITE if z == 0 else CUT if (x + z) % 4 == 0 or (x - z) % 4 == 0 else SAND)
    CX, CY, CZ = 12, 11, 13.5

    # body, with the winch in it
    def body(x, y, z, t=0.0):
        lift = 0.18 * max(0, z - 14)  # the tail is carried higher than the breast
        return ((x - CX) / (4.6 - t)) ** 2 + ((y - CY - lift) / (6.2 - t)) ** 2 + ((z - CZ) / (7.9 - t)) ** 2 <= 1

    for x in range(24):
        for y in range(6, 19):
            for z in range(22):
                if body(x, y, z):
                    if y == 6:
                        k.set(x, y, z, WOOD)
                    elif y == 7:
                        k.set(x, y, z, 'birch_planks')
                    else:
                        k.set(x, y, z, 'air' if body(x, y, z, 1.15) else SKY if (y + z // 2) % 4 == 0 and z > 11 and y < 15 else WHITE if (x + y + z) % 5 == 0 else FEATHER)
    for i, (dx, length, drop) in enumerate(((0, 8, 1.5), (-1, 8, 1.7), (1, 8, 1.7), (-2, 7, 1.9), (2, 7, 1.9), (-3, 5, 2.1), (3, 5, 2.1))):  # the tail hangs over a bench
        for j in range(length * 2):
            t = j / (length * 2 - 1)
            y = 14.5 - dx * dx * 0.25 + 1.2 * math.sin(t * 2.2) - drop * 3.4 * t * t
            k.set(CX + dx, y, 17.5 + 4 * t, (BLUE, INK, SKY)[i % 3] if t > 0.3 else FEATHER)

    # legs and feet
    for x in (9, 15):
        k.fill(x, 1, 14, x, 6, 14, LEG).set(x, 3, 14, HONEY)
        for a, b in ((0, -1), (0, -2), (0, -3), (0, -4), (-1, -2), (-2, -3), (1, -2), (2, -3), (0, 1), (0, 2)):
            k.set(x + a, 1, 14 + b, LEG if (a, b) != (0, -1) else HONEY)
    k.ladder(15, 15, 1, 7, 'south').air(15, 8, 15, 15, 9, 15)

    # neck, head and what it holds
    k.limb([(CX, 12.5, 8), (CX, 16.5, 6), (CX, 22, 5.6), (CX, 28, 5.4)], 2.3, 1.25, FEATHER)
    k.fill(CX, 16, 7, CX, 29, 7, FEATHER)
    for y in (24, 25, 26):
        for x in range(CX - 2, CX + 3):
            for z in range(3, 8):
                if not k.empty(x, y, z):
                    k.set(x, y, z, BLUE if y != 25 else HONEY)
    k.ball(CX, 30.3, 5, 2.3, FEATHER)
    for x in range(CX - 2, CX + 3):
        for z in range(2, 8):
            if not k.empty(x, 32, z):
                k.set(x, 32, z, 'red_concrete')
    for s in (-1, 1):
        k.set(CX + 2 * s, 31, 4, 'black_concrete').set(CX + 2 * s, 31, 5, FEATHER)
    k.fill(CX, 30, 0, CX, 30, 2, HONEY).fill(CX - 1, 30, 2, CX + 1, 30, 2, HONEY).fill(CX, 29, 0, CX, 29, 2, HONEY).fill(CX, 31, 2, CX, 31, 2, HONEY).set(CX, 28, 0, HONEY)
    for y in range(17, 28):
        k.set(CX, y, 1, 'jungle_fence')
    k.fill(CX, 28, 1, CX, 28, 1, 'jungle_fence')
    k.fill(CX - 2, 12, 0, CX + 2, 16, 3, BALE)
    for a in (CX - 1, CX + 1):
        k.fill(a, 12, 0, a, 16, 0, WOOD).fill(a, 12, 3, a, 16, 3, WOOD).fill(a, 16, 0, a, 16, 3, WOOD).fill(a, 12, 0, a, 12, 3, WOOD)
    k.fill(CX - 2, 14, 0, CX + 2, 14, 0, WOOD).fill(CX - 2, 14, 3, CX + 2, 14, 3, WOOD)
    k.set(CX + 3, 14, 1, 'jungle_fence').fill(CX + 3, 9, 1, CX + 3, 13, 1, FEATHER).fill(CX + 3, 9, 2, CX + 3, 12, 2, FEATHER).set(CX + 3, 11, 1, INK).set(CX + 3, 11, 2, INK)
    k.fill(CX, 17, 1, CX, 17, 2, WOOD)

    # the wheels: one for each wing
    WY = 12.4
    for x0, s in ((4, 1), (20, -1)):
        for i in range(3):
            x = x0 + s * i
            for y in range(4, 22):
                for z in range(4, 22):
                    r, a = math.hypot(y - WY, z - 14), math.atan2(y - WY, z - 14)
                    if 5.0 < r <= 6.5:
                        k.set(x, y, z, WOOD if r <= 5.9 else (SKY, 'white_wool')[int((a + math.pi) / TAU * 18) % 2] if i != 1 else WOOD)
                    elif r <= 5.0:
                        spoke = i == 0 and (abs(math.sin(a * 4)) * r < 1.4 or r < 1.2)
                        k.set(x, y, z, 'stripped_birch_wood' if spoke else 'air')
        k.fill(x0 - 2 * s, 1, 14, x0 - 2 * s, 13, 14, WOOD).fill(x0 - 2 * s, 1, 12, x0 - 2 * s, 5, 12, WOOD).fill(x0 - 2 * s, 1, 16, x0 - 2 * s, 5, 16, WOOD).fill(x0 - 2 * s, 5, 13, x0 - 2 * s, 9, 13, WOOD).fill(x0 - 2 * s, 5, 15, x0 - 2 * s, 9, 15, WOOD)
    k.fill(2, 12, 14, 22, 12, 14, 'stripped_birch_log[axis=x]')
    for x in (7, 8, 16, 17):
        k.air(x, 8, 13, x, 10, 15).fill(x, 7, 13, x, 7, 15, 'birch_planks')
    # the winch room: a drum with cord, a desk and a way up on the back
    k.fill(10, 11, 13, 14, 13, 15, 'white_wool').fill(10, 12, 14, 14, 12, 14, 'stripped_birch_log[axis=x]')
    back = {}
    for z in range(8, 18):
        back[z] = max(y for y in range(8, 20) if not k.empty(12, y, z))
    for z in range(8, 18):  # a path along its back, from the hatch to the neck
        for x in (11, 12, 13):
            k.set(x, back[z], z, WHITE).air(x, back[z] + 1, z, x, back[z] + 3, z)
    k.fill(12, 8, 18, 12, back[17], 18, WOOD).air(12, 8, 17, 12, back[17] + 2, 17).ladder(12, 17, 8, back[17], 'north')
    k.fill(CX, back[8], 7, CX, 29, 7, FEATHER).ladder(CX, 8, back[8] + 1, 31, 'south').air(CX, 32, 6, CX, 34, 8)
    k.set(CX - 1, 32, 6, 'air').set(CX + 1, 32, 6, 'air').set(CX - 1, 32, 7, 'air').set(CX + 1, 32, 7, 'air')
    k.set(10, 8, 10, 'birch_slab[type=top]').set(10, 9, 10, OPEN).chair(11, 8, 10, 'west', 'birch_stairs').set(14, 8, 10, 'barrel[facing=up]').set(14, 9, 10, 'lantern').set(12, 15, 12, 'lantern[hanging=true]')
    k.chest(10, 8, 17, 'north')

    # what stands under it
    for x0, z0, n in ((2, 2, 2), (18, 3, 2), (19, 6, 1), (6, 6, 1)):
        for i in range(n):
            k.fill(x0 + i, 1 + 2 * i, z0, x0 + 2, 2 + 2 * i, z0 + 2, BALE).fill(x0 + 1, 1 + 2 * i, z0, x0 + 1, 2 + 2 * i, z0 + 2, WOOD)
    k.bench(13, 1, 19, 'south', 3, 'birch_stairs').set(8, 1, 19, 'barrel[facing=up]').set(8, 2, 19, 'potted_fern')
    k.note(11, 1, 6, 'The crane', 'We asked the drawing office for a crane. This is what came back.', 'It lifts nine hundred pages at a time. Please do not stand under page nine hundred.', facing='north')
    return k.settle()


# On the quay: the customs shed for words

def quay_shed(c):
    """The customs shed where words are weighed before they may come ashore. The balance is as wide as the roof it stands on. One pan is heaped with bales of scrolls, and the other one, with the
    word NO in it, has gone down."""
    k = Street(c.build('library_quay_shed', (40, 32, 20), 'the customs shed for words. The word NO weighs more than forty bales'))
    WOOD, BLUE, BRASS, GOLD = 'stripped_jungle_wood', 'blue_concrete', 'waxed_cut_copper', 'gold_block'
    for x in range(40):
        for z in range(20):
            k.set(x, 0, z, WHITE if z == 0 else CUT if z % 4 == 0 or x % 4 == 0 else SAND)

    # two wings and a high hall between them
    k.house(3, 5, 12, 17, 2, kinds=('store', 'work'), plan={'n': 'shop win', 'w': 'win door win', 's': 'win shop', 'n1': 'win box', 'w1': 'box win balcony', 's1': 'balcony win', 'e': '-', 'e1': '-'}, roof=True)
    k.house(27, 5, 36, 17, 2, kinds=('bare', 'read'), cloth=(SEA, 'white_wool'), plan={'n': 'win bench', 'e': 'win slit win', 's': 'bench win', 'n1': 'box win', 'e1': 'win balcony box', 's1': 'win balcony', 'w': '-', 'w1': '-'}, roof=True)
    k.air(13, 1, 5, 26, 9, 17).fill(12, 0, 5, 27, 0, 17, CUT).fill(12, 10, 5, 27, 10, 17, SAND).fill(4, 11, 6, 35, 11, 16, 'air')
    for z, out in ((5, 'north'), (17, 'south')):
        for x in range(12, 28):
            a = (x - 13) % 5
            pier = a == 4 or x in (12, 27)
            for y in range(1, 11):
                gap = not pier and (y < 8 or y == 8 and a in (1, 2))
                k.set(x, y, z, 'air' if gap else PIER if pier and y < 9 else WHITE)
            dz = -1 if out == 'north' else 1
            k.set(x, 10, z + dz, 'smooth_quartz_stairs[facing=%s,half=top]' % BACK[out]).set(x, 11, z, WHITE)
            if not pier and a in (0, 3):
                k.set(x, 7, z, 'smooth_quartz_stairs[facing=%s,half=top]' % ('west' if a == 0 else 'east'))
            if pier:
                k.set(x, 1, z, CARVED)
    for z in range(6, 17):
        for x in (12, 27):
            k.set(x, 11, z, 'air').set(x, 10, z, CUT)
    k.fill(12, 1, 9, 12, 3, 13, 'air').fill(27, 1, 9, 27, 3, 10, 'air')
    # a bridge from wing to wing, and the doors to it
    k.fill(13, 5, 14, 26, 5, 16, 'birch_planks').fill(13, 6, 14, 26, 6, 14, 'jungle_fence').air(12, 6, 15, 12, 7, 15).air(27, 6, 15, 27, 7, 15).air(11, 6, 15, 11, 7, 15).air(28, 6, 15, 28, 7, 15)
    for x in (16, 23):
        k.fill(x, 1, 14, x, 4, 14, WOOD)
    for x in (15, 20, 24):
        for z in (8, 12):
            k.set(x, 9, z, 'iron_chain[axis=y]').set(x, 8, z, 'lantern[hanging=true]')

    # the counter, the line before it and the words that were held back
    k.fill(14, 1, 11, 25, 1, 11, 'jungle_planks').air(20, 1, 11, 20, 1, 11)
    for x, thing in ((14, 'decorated_pot'), (15, OPEN), (16, 'bell[attachment=floor,facing=north]'), (18, SHUT % 3), (19, OPEN), (21, OPEN), (22, 'potted_fern'), (24, SHUT % 2), (25, 'lantern')):
        k.set(x, 2, 11, thing)
    for x in (15, 18, 22, 24):
        k.chair(x, 1, 12, 'north', 'birch_stairs')
    for z in (7, 9):
        for x in range(14, 26, 2):
            k.set(x, 1, z, 'jungle_fence')
    k.fill(14, 1, 16, 25, 1, 16, HOLE)
    for x in range(14, 26):
        k.set(x, 2, 16, HOLE if x % 3 == 0 else k.roll()).set(x, 3, 16, HOLE)
    for z in (7, 11, 15):  # cells
        if z < 15:
            k.fill(28, 1, z + 1, 35, 4, z + 1, 'iron_bars') if z == 11 else None
    k.fill(31, 1, 6, 31, 4, 16, 'iron_bars').fill(31, 1, 8, 31, 2, 8, 'air').fill(31, 1, 14, 31, 2, 14, 'air').fill(32, 1, 11, 35, 4, 11, 'iron_bars').fill(28, 1, 12, 30, 4, 12, 'air')
    for x, z in ((34, 7), (35, 7), (34, 9), (33, 13), (35, 13), (34, 15), (35, 15)):
        k.set(x, 1, z, 'decorated_pot' if (x + z) % 2 else 'barrel[facing=up]')
        if (x + z) % 2 == 0:
            k.set(x, 2, z, k.rng.choice((SHUT % 4, 'potted_fern', OPEN)))
    k.set(30, 4, 8, 'lantern[hanging=true]').set(30, 4, 14, 'lantern[hanging=true]')
    k.note(29, 1, 14, 'Held back', 'Forthwith. Heretofore. Notwithstanding.', 'They came without papers and cannot say what they mean.', facing='west')
    k.note(17, 1, 8, 'Anything to declare?', 'Please open every scroll before we ask you to.', 'Long words are opened by hand. Short ones are weighed.', facing='north')

    # the balance on the roof
    CX, CZ = 19, 11
    k.fill(CX - 1, 11, CZ - 2, CX + 2, 11, CZ + 2, WHITE).fill(CX, 12, CZ - 1, CX + 1, 12, CZ + 1, WHITE)
    for y in range(12, 27):
        k.fill(CX, y, CZ, CX + 1, y, CZ, PIER if y < 22 else BRASS)
    k.disc(CX + 0.5, 22, CZ, 1.6, GOLD).fill(CX, 27, CZ, CX + 1, 27, CZ, GOLD)
    beam = lambda x: 24.4 - 3.1 * (x - 19.5) / 15.0  # noqa: E731
    for x in range(4, 36):
        y = round(beam(x))
        k.set(x, y, CZ, BRASS).set(x, y - 1, CZ, BRASS if abs(x - 19.5) < 11 else k.get(x, y - 1, CZ) or 'air')
        if abs(x - 19.5) < 6:
            k.set(x, y + 1, CZ, BRASS)
    for i in range(8):  # a pointer
        k.set(CX + round(i * 0.45), 26 + i // 2 if i < 0 else 25 - i, CZ - 1, GOLD) if i < 5 else None
    for px, pan, r in ((5, 17, 4.1), (34, 12, 4.4)):
        hook = round(beam(px)) - 1
        k.set(px, hook, CZ, GOLD).disc(px, pan, CZ, r, BRASS).disc(px, pan + 1, CZ, r + 0.3, BRASS, inner=r - 0.4)
        for a, b in ((-4, 0), (4, 0), (0, -3), (0, 3)):  # a rope is one line, so every step of it overlaps the next
            if pan < 14 and b > 0:
                continue
            n, last = hook - pan - 1, None
            for i in range(n + 1):
                at = px + round(a * (1 - i / n)), CZ + round(b * (1 - i / n))
                k.soft(at[0], pan + 1 + i, at[1], 'jungle_fence')
                if last and last != at:
                    k.soft(last[0], pan + 1 + i, last[1], 'jungle_fence')
                last = at
        if pan < 14:
            k.air(px - 5, pan + 1, CZ - 1, px - 3, pan + 2, CZ + 1).disc(px, pan - 1, CZ, 2.6, WOOD)
    k.set(29, 11, CZ, 'birch_stairs[facing=east,half=bottom]').set(29, 11, CZ - 1, 'birch_stairs[facing=east,half=bottom]').set(29, 11, CZ + 1, 'birch_stairs[facing=east,half=bottom]')
    for x, y, z in ((3, 18, 10), (5, 18, 10), (7, 18, 10), (4, 18, 12), (6, 18, 12), (4, 20, 11), (6, 20, 11), (3, 18, 12), (7, 18, 12)):
        k.fill(x, y, z, x + (x < 7), y + 1, z + (z < 12), BALE)
    for x, y, z in ((4, 19, 10), (6, 19, 12), (5, 21, 11), (7, 19, 11), (3, 18, 13), (6, 18, 9)):
        k.set(x, y, z, k.rng.choice((ROLL, ROLL, 'decorated_pot')))
    k.fill(30, 13, CZ + 1, 37, 13, CZ + 1, 'jungle_planks')
    k.picture(30, 14, CZ + 1, 'south', ['b..b.bbb', 'bb.b.b.b', 'b.bb.b.b', 'b..b.b.b', 'b..b.bbb'], {'b': BLUE})
    k.note(24, 11, 8, 'The balance', 'Left: forty bales of scrolls. Right: one word.', 'The short ones are always the heavy ones.', facing='north')
    k.terrace(14, 6, 26, 9, 11, 'pots bench').terrace(13, 13, 26, 16, 11, 'pots shade')

    # on the edge of the quay
    for x in (4, 13, 26, 35):
        k.fill(x, 1, 1, x, 2, 1, WOOD).set(x, 3, 1, 'jungle_slab[type=bottom]')
    k.fill(7, 1, 1, 9, 2, 2, BALE).fill(8, 1, 1, 8, 2, 2, WOOD).fill(29, 1, 1, 31, 1, 3, BALE).set(30, 2, 2, BALE).fill(30, 1, 1, 30, 1, 3, WOOD).set(16, 1, 2, 'barrel[facing=up]').set(16, 2, 2, 'decorated_pot').set(22, 1, 2, 'barrel[facing=up]').set(23, 1, 2, 'barrel[facing=north]')
    k.chest(5, 6, 8, 'east').chest(33, 1, 9, 'west')
    return k.settle()


# On the quay: the steps to the water

def quay_stairs(c):
    """Steps down to the water, made of books laid one on another with their covers up, and a small boat at the bottom of them. Two reed pens as high as masts stand in the water with their nibs
    down and hold a line with a lantern over the way in. The boat is steered with one more."""
    k = Street(c.build('library_quay_stairs', (24, 24, 22), 'steps to the water. They are the five largest books nobody has asked for'))
    WOOD, BLUE, HONEY, REED = 'stripped_jungle_wood', 'blue_concrete', 'honeycomb_block', 'stripped_bamboo_block[axis=y]'
    X0, X1 = 4, 19
    for x in range(24):
        for z in range(22):
            basin = X0 <= x <= X1 and z < 13
            k.set(x, 0, z, SAND if not basin else 'prismarine_bricks' if (x + z) % 3 else 'dark_prismarine')
            for y in range(1, 5):
                if basin:
                    k.set(x, y, z, 'water' if y < 3 else 'air')
                else:
                    edge = x in (X0 - 1, X1 + 1) and z < 13 or z == 0
                    k.set(x, y, z, WHITE if y == 4 and edge else ASH if y < 4 else CUT if (x + z) % 4 == 0 else SAND)

    # five books
    for i, (skin, a, b) in enumerate(((BLUE, 0, 0), (HONEY, 1, 0), ('cyan_concrete', 0, 1), (WHITE, 1, 1), (BLUE, 0, 0))):
        y, z1 = 4 - i, 14 - 2 * i
        for x in range(X0 + a, X1 + 1 - b):
            for z in range(z1 - 1, 15):
                front, side = z == z1 - 1, x in (X0 + a, X1 - b)
                k.set(x, y, z, skin)
                if y > 0 and front and not side:  # a step one can walk down by, with the pages showing below it
                    k.set(x, y, z, 'smooth_quartz_stairs[facing=south,half=bottom%s]' % (',waterlogged=true' if y < 3 else ''))
        for x in range(X0 + a, X1 + 1 - b):
            k.set(x, y, z1, skin if (x - X0) % 6 not in (2, 3) or skin == WHITE else ('gold_block' if skin == BLUE else BLUE))
    for x in (7, 16):  # ribbons one has left in them
        for i in range(3):
            k.set(x, 4 - i, 13 - 2 * i, 'red_concrete' if x == 7 else SKY).set(x, 4 - i, 14 - 2 * i, 'red_concrete' if x == 7 else SKY)

    # two pens in the water, with a line between them
    for px, s in ((X0 + 1, 1), (X1 - 1, -1)):
        k.set(px, 0, 2, BLUE).set(px, 1, 2, BLUE).set(px, 2, 2, HONEY).set(px, 3, 2, HONEY)
        for y in range(4, 19):
            r = 1 if y > 4 else 0
            for a in range(-r, r + 1):
                for b in range(-r, r + 1):
                    if abs(a) + abs(b) <= r:
                        k.set(px + a, y, 2 + b, HONEY if y in (9, 14) else REED if y > 5 else HONEY)
        k.set(px, 19, 2, REED).set(px, 20, 2, 'stripped_bamboo_block[axis=y]')
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            k.set(px + a, 18, 2 + b, 'bamboo_slab[type=bottom]')
    for i in range(X0 + 3, X1 - 2):
        t = (i - X0 - 2) / (X1 - X0 - 4)
        y = round(17 - 4 * 3.2 * t * (1 - t))
        k.set(i, y, 2, 'jungle_fence')
        nxt = round(17 - 4 * 3.2 * (t + 1 / (X1 - X0 - 4)) * (1 - t - 1 / (X1 - X0 - 4)))
        for q in range(min(y, nxt), max(y, nxt) + 1):
            k.soft(i, q, 2, 'jungle_fence')
    mid = min(y for y in range(5, 19) if not k.empty(11, y, 2))
    for x in (11, 12):
        low = min(y for y in range(5, 19) if not k.empty(x, y, 2))
        k.set(x, low - 1, 2, 'lantern[hanging=true]')
    for x, dye in ((8, SKY), (9, 'white_wool'), (14, 'yellow_wool'), (15, SKY)):
        low = min(y for y in range(5, 19) if not k.empty(x, y, 2))
        k.fill(x, low - 2, 2, x, low - 1, 2, dye)

    # the boat
    for x in range(6, 18):
        for z in range(3, 8):
            u, d = abs(x - 11.5) / 6.0, abs(z - 5)
            half = 2.45 * (1 - u ** 2.4) + 0.3
            if d > half:
                continue
            rim = d > half - 1 or u > 0.88
            k.set(x, 1, z, WOOD if u < 0.7 and d < 2 else 'water').set(x, 2, z, WOOD if rim else 'birch_planks').set(x, 3, z, WHITE if rim else 'air')
            if u > 0.7 and rim:
                k.set(x, 4, z, SKY if u < 0.88 else WOOD)
            elif not rim:
                k.air(x, 4, z, x, 5, z)
    k.set(17, 5, 5, WOOD).set(6, 5, 5, WOOD).set(6, 6, 5, HONEY)
    k.fill(11, 3, 5, 11, 13, 5, 'stripped_birch_log[axis=y]').set(11, 14, 5, 'gold_block')
    k.fill(7, 12, 5, 16, 12, 5, 'stripped_birch_log[axis=x]')
    for x in range(8, 16):  # a sail one can see from the top of the steps
        for y in range(6, 12):
            belly = 1 if 8 < x < 15 and y < 11 else 0
            for z in range(5 - belly, 6 if not belly or x == 9 or x == 14 or y == 10 else 5):
                if x != 11 or z != 5:
                    k.set(x, y, z, SKY if (x // 2) % 2 else 'white_wool')
    k.set(8, 3, 5, 'birch_stairs[facing=west,half=bottom]').set(14, 3, 6, BALE).set(15, 3, 5, 'decorated_pot').set(9, 3, 4, 'lantern').set(13, 3, 5, 'birch_slab[type=bottom]')
    k.set(6, 2, 7, REED).set(5, 1, 8, REED).set(7, 3, 7, REED).set(7, 4, 6, REED)

    # on the quay beside it
    for x in (2, 21):
        k.fill(x, 5, 2, x, 6, 2, WOOD).set(x, 7, 2, 'jungle_slab[type=bottom]')
    for x, z in ((1, 9), (22, 9)):
        k.tub(x, 5, z, 'tree', h=4)
    k.bench(9, 5, 17, 'north', 3, 'birch_stairs').bench(14, 5, 17, 'north', 3, 'birch_stairs')
    k.fill(2, 5, 17, 2, 7, 17, 'birch_fence').fill(5, 5, 17, 5, 7, 17, 'birch_fence').fill(2, 5, 20, 2, 7, 20, 'birch_fence').fill(5, 5, 20, 5, 7, 20, 'birch_fence')
    for x in range(1, 7):
        for z in range(16, 22):
            k.set(x, 8, z, 'yellow_wool' if x % 2 else 'white_wool')
    k.fill(3, 5, 18, 4, 5, 18, 'jungle_planks').set(3, 6, 18, OPEN).set(4, 6, 18, 'decorated_pot').chair(3, 5, 20, 'north', 'birch_stairs').set(4, 7, 19, 'air')
    k.note(8, 5, 19, 'Boat to the ships', 'Leaves when it is full. It has been nearly full since this morning.', 'The steps may be read, but only from the top.', facing='north')
    k.set(19, 5, 18, 'barrel[facing=up]').set(19, 6, 18, 'potted_fern').set(20, 5, 18, 'barrel[facing=up]').set(20, 5, 19, BALE)
    k.chest(21, 5, 16, 'west')
    return k.settle()


# On the quay: the market

def quay_market(c):
    """The market on the quay, where every stall looks like what it sells: a fig cut open, a pot with a fern as tall as a house, a teapot that pours into the street and a scroll that has rolled
    itself out into an awning. Between them labels and yesterday's news are sold under striped cloth."""
    k = Street(c.build('library_quay_market', (40, 20, 18), 'the market on the quay. Every stall looks like what it sells, so nobody has to ask'))
    WOOD, BLUE, HONEY, GLAZE, FIG, FLESH, POT = 'stripped_jungle_wood', 'blue_concrete', 'honeycomb_block', 'light_blue_concrete', 'purple_terracotta', 'pink_terracotta', 'terracotta'
    for x in range(40):
        for z in range(18):
            k.set(x, 0, z, WHITE if z == 0 else CUT if (x // 2 + z // 2) % 2 else SAND)

    # a fig, cut open towards the walk
    FX, FY, FZ = 4.5, 4.6, 10.5
    for x in range(0, 10):
        for y in range(1, 14):
            for z in range(5, 17):
                w = 4.4 if y < 5 else 4.4 * (1 - ((y - 4.6) / 7.2) ** 1.7) if y < 11.5 else 0
                r = math.hypot(x - FX, z - FZ)
                low = 4.4 * math.sqrt(max(0, 1 - ((4.6 - y) / 5.2) ** 2)) if y < 5 else w
                if r <= low + 0.1:
                    inner = r <= low - 1.7 and y < 8
                    cut = z > 12
                    if cut:
                        continue
                    k.set(x, y, z, 'air' if inner else (HONEY if (x * 3 + y * 5) % 7 == 0 else FLESH) if r <= low - 0.9 or z == 12 and r <= low - 0.8 else FIG if (x + y * 2 + z) % 9 else 'magenta_terracotta')
    k.limb([(4.5, 11.5, 10.5), (4.8, 13, 10), (5.8, 14, 9.6)], 0.7, 0.5, 'green_terracotta')
    for a, n in ((-0.9, 4), (-0.3, 5), (0.4, 5), (1.0, 4)):  # its leaf is the awning
        for i in range(n * 2):
            t = i / 2.0
            for s in (-0.5, 0.5):
                k.soft(5 + round(t * math.sin(a) * 1.1 + s), 12 - round(t * t * 0.09), 11 + round(t * math.cos(a)), 'green_concrete' if i % 4 else 'lime_concrete')
    k.air(2, 1, 5, 6, 3, 8)
    k.fill(2, 1, 13, 7, 1, 13, 'birch_planks').air(4, 1, 13, 4, 1, 13)
    for x, thing in ((2, 'decorated_pot'), (3, 'cake'), (5, OPEN), (6, 'flower_pot'), (7, 'potted_fern')):
        k.set(x, 2, 13, thing)
    k.set(3, 1, 9, 'barrel[facing=up]').set(6, 1, 9, 'barrel[facing=up]').set(6, 2, 9, 'decorated_pot').set(4, 7, 10, 'lantern[hanging=true]')

    # a pot with a fern in it
    PX, PZ = 13, 10
    for y in range(1, 9):
        r = 2.9 + 0.2 * y if y < 7 else 4.7
        k.disc(PX, y, PZ, r, POT, inner=0 if y in (7,) else r - 1.05)
        if y < 7:
            k.disc(PX, y, PZ, r - 1.05, 'air')
    k.disc(PX, 8, PZ, 3.7, 'grass_block').disc(PX, 7, PZ, 3.5, POT)
    for y in (3, 5):
        for x in range(8, 19):
            for z in range(5, 16):
                if k.get(x, y, z) and 'terracotta' in k.get(x, y, z) and (x + z) % 2 == (y > 3):
                    k.set(x, y, z, 'white_terracotta')
    for z0, z1 in ((13, 15), (5, 7)):
        k.air(PX - 1, 1, z0, PX + 1, 4, z1)
    k.fill(PX - 3, 1, 14, PX + 3, 1, 14, 'birch_planks').air(PX, 1, 14, PX, 1, 14)
    for x in (PX - 3, PX - 2, PX - 1, PX + 1, PX + 2, PX + 3):
        k.set(x, 2, 14, ('potted_fern', 'potted_azalea_bush', 'flower_pot', 'potted_fern', 'potted_flowering_azalea_bush', 'decorated_pot')[x % 6])
    for i in range(8):  # the fronds rise and hang over like water from a fountain
        a, long_ = i * TAU / 8 + 0.2, 8.4 if i % 2 else 6.6
        for j in range(34):
            t = j / 33
            r, y = 0.5 + long_ * t ** 1.15, 9 + (8.6 if i % 2 else 6.4) * math.sin(t * 2.95) ** 0.85 + 0.6 * t
            x, z = PX + r * math.sin(a), PZ - r * math.cos(a)
            if not (0 <= x < 24 and 0.5 <= z < 17.4):
                continue
            k.set(x, y, z, 'moss_block')
            if t > 0.3 and j % 3 == 0:
                for s in (-1, 1):
                    k.soft(round(x + s * math.cos(a)), round(y), round(z + s * math.sin(a)), 'azalea_leaves[persistent=true]')
    k.set(PX, 6, PZ, 'lantern[hanging=true]').set(PX - 1, 1, PZ, 'composter').set(PX + 1, 1, PZ - 1, 'barrel[facing=up]')

    # a teapot
    TX, TY, TZ = 24, 5, 10
    for x in range(17, 32):
        for y in range(1, 11):
            for z in range(4, 17):
                d = math.sqrt(((x - TX) / 4.9) ** 2 + ((y - TY) / 4.5) ** 2 + ((z - TZ) / 4.9) ** 2)
                if d <= 1.02:
                    if d <= 0.8 and y < 8:
                        k.set(x, y, z, 'air')
                    else:
                        k.set(x, y, z, BLUE if y in (4, 8) else GLAZE if y == 6 and (x + z) % 3 else WHITE if y < 9 else GLAZE)
    k.disc(TX, 1, TZ, 3.9, BLUE, inner=3).disc(TX, 1, TZ, 3, 'air').disc(TX, 10, TZ, 1.6, BLUE).set(TX, 11, TZ, HONEY).disc(TX, 0, TZ, 3.4, 'birch_planks')
    k.limb([(20, 4, 10), (18, 5, 10), (17.4, 7, 10), (16.6, 9, 10)], 1.2, 0.8, WHITE).set(16, 10, 10, BLUE).set(17, 10, 10, BLUE)
    for x in range(27, 33):
        for y in range(2, 10):
            r = math.hypot((x - 28.6) * 1.05, y - 5.6)
            if 2.2 < r <= 3.3 and x > 28:
                k.fill(x, y, 9, x, y, 10, BLUE if r > 2.8 else WHITE)
    for z0, z1 in ((13, 15), (5, 7)):
        k.air(TX - 1, 1, z0, TX + 1, 3, z1)
    k.fill(TX - 3, 1, 15, TX + 3, 1, 15, 'birch_planks').air(TX, 1, 15, TX, 1, 15)
    for x in (TX - 3, TX - 2, TX - 1, TX + 1, TX + 2, TX + 3):
        k.set(x, 2, 15, ('flower_pot', 'cake', 'decorated_pot', 'flower_pot', OPEN, 'flower_pot')[x % 6])
    k.set(TX, 7, TZ, 'lantern[hanging=true]').set(TX - 2, 1, TZ + 1, 'water_cauldron[level=3]').set(TX + 2, 1, TZ, 'barrel[facing=up]').set(TX + 2, 2, TZ, 'decorated_pot')
    k.set(16, 1, 10, 'cauldron') if k.empty(16, 1, 10) else None

    # a scroll that has rolled itself out
    for px in (32, 39):
        for y in range(1, 12):
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if abs(a) + abs(b) < 2 and px + a < 40:
                        k.set(px + a, y, 13 + b, WOOD if y in (1, 11) else 'birch_planks' if a == b == 0 else SAND)
        k.set(px, 12, 13, HONEY)
    path = [(13, y) for y in range(2, 10)] + [(12, 10), (11, 10), (10, 10), (9, 10), (8, 9), (7, 9), (6, 8), (5, 8), (4, 7)]
    for i, (z, y) in enumerate(path):
        for x in range(33, 39):
            k.set(x, y, z, BLUE if i % 3 == 1 and (x * 2 + i) % 7 and x not in (33, 38) else SAND)
            if i > 7 and i < len(path) - 1 and path[i + 1][1] < y:
                k.soft(x, y - 1, z, SAND)
    k.fill(33, 6, 3, 38, 7, 3, SAND).fill(33, 6, 2, 38, 6, 2, SAND).fill(33, 7, 2, 38, 7, 2, SAND).set(32, 6, 2, WOOD).set(39, 6, 2, WOOD).set(32, 6, 3, WOOD).set(39, 6, 3, WOOD)
    for x in (33, 38):
        k.fill(x, 1, 5, x, 7, 5, 'birch_fence')
    k.fill(34, 1, 9, 37, 1, 9, 'birch_planks').set(34, 2, 9, OPEN).set(35, 2, 9, SHUT % 3).set(37, 2, 9, 'decorated_pot').fill(33, 1, 12, 38, 3, 12, HOLE)
    for x in range(33, 39):
        k.set(x, 2, 12, k.roll() if x % 3 else HOLE)
    k.set(36, 9, 11, 'lantern[hanging=true]')
    k.note(36, 1, 6, 'Late scrolls', 'Half price if you do not ask how late.', facing='north')

    # labels and news under cloth, and the edge of the quay
    for x0, cloth in ((8, SKY), (19, 'yellow_wool')):
        for x in range(x0, x0 + 5):
            k.set(x, 1, 3, 'birch_planks' if x % 2 else HOLE).set(x, 4, 2, cloth if x % 2 else 'white_wool').set(x, 5, 3, cloth if x % 2 else 'white_wool').set(x, 5, 4, cloth if x % 2 else 'white_wool')
            k.set(x, 2, 3, k.rng.choice((OPEN, 'light_blue_carpet', 'yellow_carpet', OPEN, 'decorated_pot')))
        for x in (x0, x0 + 4):
            k.fill(x, 1, 2, x, 3, 2, 'birch_fence').fill(x, 1, 4, x, 4, 4, 'birch_fence')
    for x in range(9, 12):  # labels hang from a line
        k.set(x, 4, 4, 'iron_chain[axis=x]').set(x, 3, 4, ('white_wool', SKY, 'yellow_wool')[x % 3])
    k.note(14, 1, 3, 'Labels', 'Labels for everything. Labels for labels are on the left.', facing='north')
    for x in (3, 16, 27):
        k.fill(x, 1, 1, x, 2, 1, WOOD).set(x, 3, 1, 'jungle_slab[type=bottom]')
    k.bench(28, 1, 3, 'south', 3, 'birch_stairs')
    k.chest(5, 1, 8, 'south')
    return k.settle()


# The round ship

def ship_nutshell(c):
    """The round merchant ship is half a walnut shell with a mast in it. It carries summaries, so everything it brings comes in a nutshell. Its captain, who sits in the bow, hid it for the winter
    and has forgotten where. Nothing stands in the two lowest courses, so the sea stays open under it."""
    k = Street(c.build('library_ship_1', (60, 50, 28), 'the round ship. It carries summaries and everything on board comes in a nutshell'))
    CX, CZ, LX, LZ, TOP, DECK = 28.5, 11, 27.2, 10.0, 13.2, 12
    WOOD, PALE, DARK, BLUE = 'stripped_jungle_wood', 'stripped_birch_wood', 'brown_terracotta', 'blue_concrete'

    def level(y):
        return max(0.0, 1 - max(0.0, (TOP - y) / 11.9) ** 2.3) ** (1 / 2.3)

    def nut(x, y, z, less=0.0):
        n = level(y)
        a, b = LX * n - less, LZ * n - less
        return a > 0.5 and b > 0.5 and (abs(x - CX) / a) ** 2.15 + (abs(z - CZ) / b) ** 2.15 <= 1

    # the shell, wrinkled outside and smooth inside
    for x in range(60):
        for z in range(23):
            for y in range(2, 14):
                side = math.atan2(TOP - y + 0.01, abs(z - CZ) + 0.01)
                fold = math.sin(side * 11 + 1.6 * math.sin(x * 0.33 + (2 if z > CZ else 0)) + 0.35 * x * (0.5 - abs(side - 0.8)))
                if not nut(x, y, z, -0.62 if fold > 0.1 else 0.25):
                    continue
                if nut(x, y, z, 1.75) and y > 3:
                    k.set(x, y, z, 'birch_planks' if y in (4, 8, DECK) else 'air')
                elif nut(x, y, z, 0.9):
                    k.set(x, y, z, PALE)
                else:
                    k.set(x, y, z, WOOD if fold > 0.1 else DARK if fold < -0.5 else 'packed_mud')
    for x in range(60):  # where it was cracked open
        for z in range(23):
            if nut(x, 13, z, -0.7) and not nut(x, 13, z, 1.3):
                k.set(x, 13, z, PALE if not nut(x, 13, z, 0.2) else WOOD)
    for i in range(5):  # the point every walnut has
        k.fill(55 + i, 11 + i // 2, CZ - (i < 3), min(59, 56 + i), 13 + i // 2, CZ + (i < 3), WOOD if i % 2 else PALE)
        k.fill(1 - min(1, i // 2), 11, CZ - 1, 2, 13, CZ + 1, WOOD)
    # the walls a walnut has inside, with ways through them
    for x in (18, 37):
        for y in range(5, 12):
            for z in range(23):
                if y != 8 and nut(x, y, z, 1.75) and not (abs(z - CZ) < 2 and y in (5, 6, 7, 9, 10, 11)):
                    k.set(x, y, z, 'birch_planks' if (z + y) % 4 else PALE)

    # mast and sail. The sail hangs along the ship to dry, so that the quay sees its stripes
    MX = 30
    for y in range(4, 47):
        k.set(MX, y, CZ, WOOD)
        if y < 34:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if y > DECK or k.empty(MX + a, y, CZ + b):
                    k.set(MX + a, y, CZ + b, WOOD)
    k.fill(13, 38, CZ + 1, 47, 38, CZ + 1, 'stripped_birch_log[axis=x]').fill(16, 39, CZ + 1, 44, 39, CZ + 1, 'stripped_birch_log[axis=x]').fill(MX - 1, 37, CZ, MX + 1, 40, CZ + 2, WOOD)
    for x in range(14, 47):
        t = (x - 14) / 32
        low = 18 + round(2.4 * math.sin(math.pi * t) + 0.5)
        last = None
        for y in range(37, low - 1, -1):
            u = (37 - y) / (37 - low + 0.01)
            z = round(CZ + 2 + 4.6 * math.sin(math.pi * t) ** 0.7 * math.sin(math.pi * min(1, 0.12 + 0.8 * u)))
            for q in range(min(z, last if last is not None else z), max(z, last if last is not None else z) + 1):
                k.set(x, y, q, (BLUE, 'white_wool', 'white_wool', SKY, 'white_wool', 'white_wool')[((x - 14) // 3 + 3) % 6] if (x - 14) // 3 % 3 else (SKY if (x - 14) // 9 % 2 else INK))
            last = z
    k.fill(13, 18, CZ + 3, 47, 18, CZ + 3, 'stripped_birch_log[axis=x]')
    for x in (14, 46):
        k.fill(x, 14, CZ + 3, x, 17, CZ + 3, 'jungle_fence')
    k.disc(MX, 42, CZ, 2.7, 'birch_planks').disc(MX, 43, CZ, 2.9, WOOD, inner=2).set(MX, 47, CZ, 'gold_block')
    for i in range(1, 8):
        k.fill(MX - i, 45 - i // 4, CZ, MX - i, 46 - i // 4, CZ, INK if i % 2 else 'white_wool')

    def rope(a, b):
        n = max(abs(b[j] - a[j]) for j in range(3))
        last = None
        for i in range(n + 1):
            p = tuple(round(a[j] + (b[j] - a[j]) * i / n) for j in range(3))
            if last:
                k.soft(p[0], last[1], last[2], 'jungle_fence').soft(p[0], p[1], last[2], 'jungle_fence')
            k.soft(*p, 'jungle_fence')
            last = p

    rope((MX + 1, 41, CZ), (53, 14, CZ))
    rope((MX - 1, 41, CZ), (12, 20, CZ))
    k.fill(MX, 34, CZ - 1, MX, 42, CZ - 1, WOOD).ladder(MX, CZ - 2, 13, 42, 'north')
    k.air(MX, 43, CZ - 2, MX, 44, CZ - 2)

    # the house in the stern, with the helm on its roof
    k.house(6, 5, 16, 17, 1, y=DECK, high=5, kinds=('home',), way_up=False, plan={'e0': 'win door win', 'n0': 'win box', 's0': 'box win', 'w0': 'door win'}, cloth=(INK, 'white_wool'))
    k.air(17, 13, 6, 17, 18, 8)
    k.flight(21, 13, 6, 'west', 5, 1, 'birch_stairs')
    k.air(16, 18, 6, 16, 19, 6)
    k.wheel(9, 20, CZ, 2, 'x', WOOD, PALE, hub='gold_block').fill(8, 18, CZ, 8, 20, CZ, WOOD)
    k.terrace(8, 7, 15, 9, 18, 'pots bench').terrace(8, 13, 15, 16, 18, 'shade')
    for z, s in ((2, -1), (20, 1)):  # the oars it is steered with
        for i in range(17):
            k.set(9 - i * 0.42, 18 - i, z + s * (1 if i > 6 else 0), WOOD)
        for i in range(6):
            k.fill(round(9 - (11 + i) * 0.42) - 1, 7 - i, z + s, round(9 - (11 + i) * 0.42) + 1, 7 - i, z + s, WOOD) if 7 - i > 1 else None
    k.note(12, 13, 14, 'Log', 'Day 1: left. Day 40: arrived.', 'This is a summary. The long version is on the other ship.', facing='north')

    # the deck: hatches with stairs, cargo and a table
    k.air(38, 9, 8, 43, 12, 9)
    k.flight(43, 9, 8, 'west', 4, 2, 'birch_stairs')
    for x in range(39, 45):
        k.soft(x, 13, 7, 'birch_fence').soft(x, 13, 10, 'birch_fence')
    k.set(44, 13, 8, 'birch_fence').set(44, 13, 9, 'birch_fence')
    k.air(21, 5, 13, 26, 8, 14)
    k.flight(26, 5, 13, 'west', 4, 2, 'birch_stairs')
    for x in range(22, 28):
        k.soft(x, 9, 12, 'birch_fence').soft(x, 9, 15, 'birch_fence')
    k.set(27, 9, 13, 'birch_fence').set(27, 9, 14, 'birch_fence')
    for x, z, h in ((34, 4, 2), (37, 4, 1), (22, 4, 1), (35, 17, 2), (47, 14, 1), (20, 16, 1)):
        k.fill(x, 13, z, x + 2, 12 + h, z + 1, BALE).fill(x + 1, 13, z, x + 1, 12 + h, z + 1, WOOD).fill(x, 13 + h, z, x + 1, 13 + h, z, 'smooth_quartz_slab[type=bottom]')
    k.table(23, 13, 9, 3, 2, 'birch').set(23, 14, 9, OPEN).set(24, 14, 10, 'decorated_pot').set(25, 14, 9, 'potted_fern').chair(24, 13, 8, 'south', 'birch_stairs').chair(24, 13, 11, 'north', 'birch_stairs')
    k.tub(33, 13, 13, 'tree', h=3, r=1.8)
    for x, z, thing in ((19, 12, 'barrel[facing=up]'), (19, 13, 'barrel[facing=east]'), (20, 12, 'decorated_pot'), (45, 9, 'barrel[facing=up]'), (31, 4, 'barrel[facing=up]'), (31, 5, 'decorated_pot'), (41, 15, 'composter')):
        k.soft(x, 13, z, thing)
    k.bench(35, 13, 14, 'south', 3, 'birch_stairs')

    # the captain
    FUR, BELLY, SX = 'orange_terracotta', WHITE, 49
    for x in range(42, 58):
        for y in range(13, 30):
            for z in range(4, 19):
                trunk = ((x - SX) / 2.9) ** 2 + ((y - 16.2) / 4.0) ** 2 + ((z - CZ) / 2.8) ** 2 <= 1
                front = ((x - SX - 1.6) / 2.0) ** 2 + ((y - 16.2) / 3.2) ** 2 + ((z - CZ) / 1.9) ** 2 <= 1
                head = ((x - SX - 1) / 2.7) ** 2 + ((y - 21.4) / 2.3) ** 2 + ((z - CZ) / 2.4) ** 2 <= 1
                if trunk or head:
                    k.set(x, y, z, BELLY if front and x > SX + 1 else FUR)
    k.limb([(SX - 2.5, 14.4, CZ), (SX - 4.6, 17, CZ), (SX - 5, 21, CZ), (SX - 3.8, 24.5, CZ), (SX - 5.6, 26.4, CZ)], 1.9, 1.6, FUR)
    k.limb([(SX - 4.9, 17, CZ), (SX - 5.4, 21, CZ), (SX - 4.6, 24.4, CZ)], 1.4, 1.2, WOOD)
    for s in (-1, 1):
        k.fill(SX, 23, CZ + 2 * s, SX, 25, CZ + 2 * s, FUR).set(SX + 1, 23, CZ + 2 * s, FUR).set(SX + 3, 22, CZ + s, 'black_concrete').set(SX + 3, 17, CZ + 2 * s, FUR).set(SX + 4, 17, CZ + s, FUR).set(SX + 2, 18, CZ + 2 * s, FUR)
        k.fill(SX + 1, 13, CZ + 2 * s, SX + 4, 13, CZ + 2 * s, FUR)
    k.set(SX + 4, 21, CZ, 'black_concrete').ball(SX + 5, 17.4, CZ, 1.2, WOOD)
    k.note(45, 13, 6, 'The captain', 'He hid this ship for the winter and forgot where he had put it.', 'Please do not tell him. He is enjoying the sea.', facing='west')

    # under the deck: short books above, cargo below
    for x0, x1, kind in ((8, 17, 'home'), (19, 36, 'read'), (38, 49, 'food')):
        cells = [(x, z) for x in range(x0, x1 + 1) for z in range(23) if nut(x, 9, z, 1.75) and k.empty(x, 9, z)]
        for x, z in cells:
            wall = [w for w, (dx, dz) in DIRS.items() if not k.empty(x + dx, 9, z + dz)]
            if not wall or abs(z - CZ) < 3 or not k.empty(x, 10, z) or 37 < x < 45 and 6 < z < 11:
                continue
            if kind == 'read':
                k.set(x, 9, z, HOLE).set(x, 10, z, k.roll()).set(x, 11, z, HOLE if x % 3 == 0 else k.roll())
            elif kind == 'food':
                k.set(x, 9, z, ('barrel[facing=up]', 'birch_planks', 'composter', 'birch_planks')[(x + z) % 4])
                if (x + z) % 4 % 2:
                    k.set(x, 10, z, k.rng.choice(('decorated_pot', 'cake', 'flower_pot')))
    for z, dye in ((6, 'light_blue'), (8, 'white'), (14, 'cyan'), (16, 'white')):
        if k.empty(12, 9, z) and k.empty(13, 9, z):
            k.bed(12, 9, z, 'east', dye)
    k.table(29, 9, 6, 4, 1, 'birch').set(29, 10, 6, 'lantern').set(31, 10, 6, OPEN).chair(30, 9, 7, 'north', 'birch_stairs').chair(32, 9, 7, 'north', 'birch_stairs')
    for x in (12, 22, 33, 42, 47):
        for y in (7, 11):
            if not k.empty(x, y + 1, CZ) and k.empty(x, y, CZ):
                k.set(x, y, CZ, 'lantern[hanging=true]')
    for x in range(12, 46):
        for z in range(4, 19):
            if k.empty(x, 5, z) and nut(x, 5, z, 1.8) and abs(z - CZ) > 2 and not (19 < x < 29 and z > 11) and not k.empty(x, 4, z):
                t = (x // 2 * 7 + z // 2 * 5) % 9
                if t < 4:
                    k.fill(x, 5, z, x, 5 + t % 2, z, BALE)
                elif t == 5:
                    k.set(x, 5, z, 'barrel[facing=up]' if (x + z) % 2 else 'decorated_pot')
    k.note(27, 9, 8, 'Summaries', 'The war: it was long. The voyage: it was longer.', 'Tides: up, then down. The rest is on the other ship.', facing='south')
    k.chest(15, 13, 7, 'west').chest(39, 5, 8, 'south')

    # the plank
    for x in (26, 27):
        k.air(x, 13, 19, x, 15, 22).set(x, 12, 21, 'birch_planks').set(x, 12, 22, 'birch_planks').set(x, 12, 20, 'birch_planks')
        for i in range(4):
            k.set(x, 12 - i, 23 + i, 'birch_stairs[facing=north,half=bottom]').set(x, 11 - i, 23 + i, 'birch_stairs[facing=south,half=top]' if i < 3 else 'birch_planks')
        k.set(x, 8, 27, 'birch_planks').set(x, 8, 26, 'birch_planks')
    k.fill(30, 4, 21, 30, 12, 21, WOOD).ladder(30, 22, 4, 13, 'south')  # for whoever missed the plank
    for x in (25, 28):
        k.set(x, 14, 21, 'lantern') if not k.empty(x, 13, 21) else None
    for (x, y, z) in [p for p in k.b.grid if p[1] < 2]:
        del k.b.grid[(x, y, z)]
    return k.settle()


# The long ship

LETTER_A = ['..hhh..', '.hh.hh.', '.hh.hh.', 'hh...hh', 'hhhhhhh', 'hh...hh', 'hh...hh', 'hh...hh']


def ship_long(c):
    """The long ship carries the long versions. It is rowed with quills, and their feathers cross over the deck like the ribs of a vault. Its deck is a written sheet that rolls up in the stern
    round the cabin, its ram is a nib and its hold is one shelf from end to end, which begins with A and has not got any further."""
    k = Street(c.build('library_ship_2', (60, 46, 28), 'the long ship with the long versions. It is rowed with quills and its hold is one shelf'))
    CX, CZ, DECK = 29.5, 11, 10
    WOOD, BLUE, SKIN, LINE, GOLD, SHAFT = 'stripped_jungle_wood', 'blue_concrete', 'smooth_sandstone', 'light_blue_concrete', 'gold_block', 'stripped_birch_wood'

    # the hull
    DEEP = {2: 0.36, 3: 0.58, 4: 0.72, 5: 0.82, 6: 0.89, 7: 0.94, 8: 0.97, 9: 1.0, 10: 1.0, 11: 1.0}

    def hull(x, y, z, less=0.0):
        far = 26.5 * (0.8 + 0.2 * (y - 2) / 9) - less
        s = abs(x - CX) / far
        half = 5.9 * DEEP[y] * (1 - max(0.0, (s - 0.45) / 0.55) ** 2.3) - less * (1 + 0.8 * s) if s < 1 else -1
        return half > 0.2 and abs(z - CZ) <= half

    for x in range(60):
        for z in range(23):
            for y in range(2, 12):
                if not hull(x, y, z):
                    continue
                room = hull(x, y, z, 1.1)
                if y == DECK:
                    written = z in (7, 9, 11, 13, 15) and (x * 2 + z * 3) % 13 > 1 and x > 13
                    k.set(x, y, z, SKIN if room and not written else LINE if room else WOOD)
                elif room and y > 4:
                    k.set(x, y, z, 'air')
                elif room and y == 4:
                    k.set(x, y, z, 'birch_planks')
                elif y == 11:
                    k.set(x, y, z, WOOD if x % 4 == 0 else WHITE)
                else:
                    k.set(x, y, z, BLUE if y < 6 else WOOD if y == 6 else 'white_concrete' if y in (7, 9) else LINE)
    for s in (-1, 1):  # an eye on either side of the bow, so that it finds the way
        for j, row in enumerate(('.www.', 'wwbbw', 'wwbbw', '.www.')):
            for i, letter in enumerate(row):
                x, y = 47 + i, 10 - j
                z = max((abs(q - CZ) for q in range(23) if (q - CZ) * s > 0 and hull(x, y, q)), default=0)
                if letter != '.' and z:
                    k.set(x, y, CZ + s * z, BLUE if letter == 'b' else WHITE)
    for i in range(7):  # a nib for a ram
        w = max(0, 2 - (i + 1) // 3)
        k.fill(53 + i, 6, CZ - w, 53 + i, 7 + (i < 4), CZ + w, GOLD)
        if i > 1:
            k.set(53 + i, 7 + (i < 4), CZ, 'black_concrete')
    for x, y in ((55, 9), (55, 10), (55, 11), (56, 11), (56, 12), (57, 13), (57, 14), (57, 15), (57, 16), (56, 17), (55, 18), (54, 18), (53, 17), (53, 16), (54, 15)):  # the bow curls inward
        k.fill(x, y, CZ - 1, x, y + (y < 12), CZ + 1, SKIN)
        k.set(x, y, CZ, LINE if (x + y) % 2 else SKIN)
    k.fill(53, 11, CZ - 1, 54, 11, CZ + 1, SKIN)

    # the quills
    for side, first in ((1, 9), (-1, 11)):
        for n, x in enumerate(range(first, 47, 4)):
            if side == 1 and 27 < x < 33:
                continue
            for j in range(41):
                t = j / 40
                y, z = 3.6 + 19.6 * t, CZ + side * (10.9 - 12.6 * t)
                q, w = round(y), round(z)
                tint = 'white_wool' if t < 0.72 else (SKY, INK)[n % 2] if t > 0.86 else (INK, SKY)[n % 2] if t > 0.8 else 'white_wool'
                k.set(x, q, w, BLUE if t < 0.1 else SHAFT)
                if t > 0.5:
                    for s in (-1, 1):
                        if t < 0.96 and not (t > 0.9 and s == 1):
                            k.soft(x + s, q, w, tint)
    for x in range(9, 46, 4):  # benches between them, one to a quill
        for z, way in ((8, 'west'), (14, 'west')):
            if not (27 < x < 33 and z == 14) and k.empty(x + 1, 11, z) and not 30 < x + 1 < 34:
                k.set(x + 1, 11, z, 'birch_stairs[facing=%s,half=bottom]' % 'east').set(x + 1, 11, z + (1 if z > 11 else -1), 'birch_stairs[facing=east,half=bottom]')

    # the mast with one page on it
    MX = 32
    k.fill(MX, 4, CZ, MX, 43, CZ, WOOD).set(MX, 44, CZ, GOLD)
    k.fill(21, 41, CZ, 43, 41, CZ, 'stripped_birch_log[axis=x]').fill(22, 26, CZ + 1, 42, 26, CZ + 1, 'stripped_birch_log[axis=x]')
    for x in range(22, 43):
        for y in range(26, 41):
            t, u = (x - 22) / 20, (40 - y) / 14
            z = CZ + 1 + round(2.3 * math.sin(math.pi * t) ** 0.7 * math.sin(math.pi * min(1, 0.1 + 0.9 * u)))
            text = y % 2 == 0 and 24 < x < 41 and 27 < y < 40 and not (x < 33 and y > 30) and (x * 3 + y * 5) % 8 > 1
            z_ = z if y > 26 else CZ + 1
            k.set(x, y, z_, LINE if text else 'honeycomb_block' if x == 23 else SKIN)
            up = k.get(x, y + 1, z_ - 1)
            if y < 40 and k.empty(x, y + 1, z_) and up:
                k.set(x, y + 1, z_, SKIN)
    for j, row in enumerate(LETTER_A):
        for i, letter in enumerate(row):
            if letter == 'h':
                for z in range(CZ + 5, CZ, -1):
                    if not k.empty(25 + i, 39 - j, z):
                        k.set(25 + i, 39 - j, z, BLUE)
                        break
    for i in range(1, 7):
        k.set(MX - i, 43 - i // 3, CZ, INK if i % 2 else 'white_wool')
    k.fill(MX, 12, CZ + 1, MX, 24, CZ + 1, 'air').disc(MX, 24, CZ, 2.3, 'birch_planks').set(MX, 24, CZ, WOOD).ladder(MX, CZ + 1, 11, 24, 'south').air(MX, 25, CZ + 1, MX, 25, CZ + 1)

    # the stern: the sheet rolls up round the cabin
    RX, RY = 8.5, 16.2
    for i in range(330):
        a = i / 330 * 1.12 * TAU
        r = 5.4 - 1.0 * i / 330
        x, y = RX - r * math.sin(a), RY - r * math.cos(a)
        for z in range(CZ - 4, CZ + 5):
            k.set(x, y, z, WOOD if z in (CZ - 4, CZ + 4) else LINE if (round(x) + round(y)) % 3 == 0 and (z + round(x)) % 5 else SKIN)
    for x in range(3, 15):
        for y in range(11, 22):
            r = math.hypot(x - RX, y - RY)
            if r < 4.1:
                for z in range(CZ - 3, CZ + 4):
                    k.set(x, y, z, 'birch_planks' if y == 12 else 'air' if y > 12 else SKIN)
                for z in (CZ - 4, CZ + 4):
                    k.set(x, y, z, 'glass' if r < 1.6 else 'birch_planks' if y > 12 or r > 0 else SKIN)
    k.fill(10, 12, CZ - 1, 13, 12, CZ + 1, 'birch_planks').air(10, 13, CZ, 15, 15, CZ).air(14, 11, CZ, 16, 14, CZ)
    k.set(14, 11, CZ, WOOD).set(14, 12, CZ, 'birch_stairs[facing=west,half=bottom]').set(15, 11, CZ, 'birch_stairs[facing=west,half=bottom]')
    k.bed(7, 13, CZ - 3, 'west', 'light_blue').set(9, 13, CZ - 3, HOLE).set(9, 14, CZ - 3, 'decorated_pot').set(7, 13, CZ + 3, 'birch_slab[type=top]').set(7, 14, CZ + 3, OPEN).set(8, 13, CZ + 3, 'birch_slab[type=top]').set(8, 14, CZ + 3, 'lantern').chair(7, 13, CZ + 2, 'south', 'birch_stairs')
    k.note(10, 13, CZ - 2, 'Log, volume 41', 'Day 1, morning. We are still describing the harbour.', facing='south')

    # the hold, which is one shelf
    k.air(18, 5, 10, 22, 10, 11)
    k.flight(18, 5, 10, 'east', 6, 2, 'birch_stairs')
    for x in range(18, 24):
        k.set(x, 11, 9, 'birch_fence').set(x, 11, 12, 'birch_fence')
    k.set(17, 11, 10, 'birch_fence').set(17, 11, 11, 'birch_fence')
    for x in range(8, 53):
        inside = [z for z in range(23) if hull(x, 5, z, 1.1)]
        if len(inside) < 5:
            continue
        for y in range(5, 10):
            for z in range(inside[0] - 1, inside[0] + 1):
                if hull(x, y, z, 1.1):
                    k.set(x, y, z, HOLE if y in (5, 9) or x % 4 == 0 else k.roll())
        if not 25 < x < 34 and k.empty(x, 5, inside[-1]):
            k.set(x, 5, inside[-1], 'birch_stairs[facing=south,half=bottom]' if x % 6 else 'barrel[facing=up]')
        if x in (12, 20, 28, 36, 44):  # ladders that lean on it
            k.ladder(x, inside[0] + 1, 5, 8, 'south')
        if x % 8 == 2:
            k.soft(x, 9, CZ + 1, 'lantern[hanging=true]')
    k.note(28, 5, CZ + 2, 'The shelf', 'It begins at the bow with A.', 'At the stern it is still A. We are looking forward to B.', facing='north')
    k.chest(10, 5, CZ, 'east').chest(11, 13, CZ + 3, 'west')
    for x, z in ((36, 10), (41, 12), (45, 10)):
        k.set(x, 11, z, BALE).set(x + 1, 11, z, BALE).set(x, 12, z, k.rng.choice(('decorated_pot', 'potted_fern')))

    # the plank
    for x in (29, 30):
        for y in (11, 12, 13):
            for z in range(15, 23):
                if not k.empty(x, y, z):
                    k.set(x, y, z, 'air')
        for z, y, block in ((17, 10, 'birch_planks'), (18, 10, 'birch_planks'), (19, 10, 'birch_planks'), (20, 10, 'birch_slab[type=bottom]'), (21, 10, 'birch_slab[type=bottom]'), (22, 9, 'birch_planks'), (23, 9, 'birch_planks'), (
                24, 9, 'birch_slab[type=bottom]'), (25, 9, 'birch_slab[type=bottom]'), (26, 8, 'birch_planks'), (27, 8, 'birch_planks')):
            k.set(x, y, z, block)
            if z in (20, 21, 24, 25):
                k.set(x, y - 1, z, 'birch_slab[type=top]')
    k.fill(34, 3, 17, 34, 11, 17, WOOD).ladder(34, 18, 3, 11, 'south')  # for whoever missed the plank
    for at in [p for p in k.b.grid if p[1] < 2]:
        del k.b.grid[at]
    return k.settle()


def draw(c):
    for room in (label_house, book_house, toy_house, reed_yard, late_court, ink_works, glue_kitchen, reading_baths, lost_house, lamp_store, ladder_house, reading_inn, paper_square, stamp_tower, quay_crane, quay_shed, quay_stairs, quay_market, ship_nutshell, ship_long):
        room(c).done()
