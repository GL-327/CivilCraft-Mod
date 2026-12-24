"""Shared drawing for the town of C12: the palette, a view that lays one lot on a street side, painted walls, mosaic floors and pictures."""

import random

COMMON = dict(
    red='red_terracotta', ochre='yellow_terracotta', orange='orange_terracotta', plaster='white_terracotta', white='white_concrete', black='black_concrete',
    green='green_terracotta', sea='light_blue_concrete', teal='cyan_terracotta', brick='bricks', tuff='tuff_bricks', travertine='smooth_sandstone',
    cutsand='cut_sandstone', marble='calcite', quartz='smooth_quartz', pillar='quartz_pillar[axis=y]', capital='chiseled_quartz_block', plinth='polished_andesite',
    floor='terracotta', flag='smooth_stone', mw='white_concrete', mk='black_concrete', mr='red_concrete', my='yellow_concrete', mb='light_blue_concrete',
    post='stripped_dark_oak_log[axis=y]', beam_x='stripped_dark_oak_log[axis=x]', beam_z='stripped_dark_oak_log[axis=z]', plank='spruce_planks', dark='dark_oak_planks',
    oak='oak_planks', slab='spruce_slab[type=bottom]', slab_top='spruce_slab[type=top]', stone_slab='smooth_stone_slab[type=bottom]', stone_top='smooth_stone_slab[type=top]',
    sand_slab='smooth_sandstone_slab[type=bottom]', brick_slab='brick_slab[type=bottom]', brick_top='brick_slab[type=top]', tuff_slab='tuff_brick_slab[type=bottom]',
    quartz_slab='quartz_slab[type=bottom]', quartz_top='quartz_slab[type=top]',
    stair_n='smooth_sandstone_stairs[facing=north]', stair_s='smooth_sandstone_stairs[facing=south]', stair_e='smooth_sandstone_stairs[facing=east]',
    stair_w='smooth_sandstone_stairs[facing=west]', wood_n='spruce_stairs[facing=north]', wood_s='spruce_stairs[facing=south]', wood_e='spruce_stairs[facing=east]',
    wood_w='spruce_stairs[facing=west]', marb_n='quartz_stairs[facing=north]', marb_s='quartz_stairs[facing=south]', marb_e='quartz_stairs[facing=east]',
    marb_w='quartz_stairs[facing=west]', mud_n='mud_brick_stairs[facing=north]', mud_s='mud_brick_stairs[facing=south]',
    fence='spruce_fence', fence_d='dark_oak_fence', bars='iron_bars', pane='glass_pane', glass='glass', lantern='lantern', hang='lantern[hanging=true]',
    candle='candle[candles=3,lit=true]', lamp='sea_lantern', water='water', cauldron='cauldron', furn_n='furnace[facing=north,lit=true]',
    furn_s='furnace[facing=south,lit=true]', furn_e='furnace[facing=east,lit=true]', furn_w='furnace[facing=west,lit=true]', smoker_n='smoker[facing=north,lit=true]',
    smoker_s='smoker[facing=south,lit=true]', blast_n='blast_furnace[facing=north,lit=true]', blast_s='blast_furnace[facing=south,lit=true]',
    barrel='barrel[facing=up]', pot='flower_pot', anvil='anvil[facing=north]', grind='grindstone[face=floor,facing=north]', loom='loom[facing=north]',
    table='smithing_table', craft='crafting_table', cart='cartography_table', fletch='fletching_table', lectern='lectern[facing=south]', shelf='bookshelf', hay='hay_block[axis=x]',
    hay_up='hay_block[axis=y]', ladder_n='ladder[facing=north]', ladder_s='ladder[facing=south]', ladder_e='ladder[facing=east]', ladder_w='ladder[facing=west]',
    grass='grass_block', dirt='coarse_dirt', path='dirt_path', gravel='gravel', sand='sand', podzol='podzol', farm='rooted_dirt', tuft='short_grass', fern='fern',
    leaves='oak_leaves[persistent=true]', cypl='spruce_leaves[persistent=true]', vine='jungle_leaves[persistent=true]', olive='azalea_leaves[persistent=true]',
    bloom='flowering_azalea_leaves[persistent=true]', log='oak_log[axis=y]', cyplog='spruce_log[axis=y]', poppy='poppy', bluet='azure_bluet', lily='lily_of_the_valley',
    wheat='wheat[age=7]', carrot='carrots[age=7]', potato='potatoes[age=7]', melon='melon', pumpkin='pumpkin', bush='sweet_berry_bush[age=3]', rose='rose_bush[half=lower]',
    rose_top='rose_bush[half=upper]', lilac='lilac[half=lower]', lilac_top='lilac[half=upper]', moss='moss_block', mosscarpet='moss_carpet', carpet_r='red_carpet',
    carpet_white='white_carpet', carpet_y='yellow_carpet', carpet_b='blue_carpet', wool_white='white_wool', wool_r='red_wool', wool_y='yellow_wool', clay='clay',
    terra='brown_terracotta', terra_r='red_terracotta', pavingb='cc:dayb_paving', grout='cc:dayb_grout', loose='cc:dayb_loose_tile', glaze='cc:dayb_glaze',
    ibars='iron_bars', chain='iron_chain[axis=y]', brazier='lantern', sign='oak_wall_sign[facing=north]', trap_n='spruce_trapdoor[facing=north,half=top,open=true]',
    trap_s='spruce_trapdoor[facing=south,half=top,open=true]', gate_n='spruce_fence_gate[facing=north,open=true]', gate_s='spruce_fence_gate[facing=south,open=true]',
    door_n='spruce_door[facing=north,half=lower,open=true,hinge=left]', door_n2='spruce_door[facing=north,half=upper,open=true,hinge=left]',
    door_s='spruce_door[facing=south,half=lower,open=true,hinge=left]', door_s2='spruce_door[facing=south,half=upper,open=true,hinge=left]',
    packed='packed_mud', mudbrick='mud_bricks', basalt='smooth_basalt', stonebrick='stone_bricks', cobble='cobblestone', andesite='andesite', diorite='polished_diorite',
    wall_c='cobblestone_wall', wall_t='tuff_brick_wall', wall_b='brick_wall', amber='honey_block', ice='blue_ice', lime='lime_concrete', pink='pink_terracotta',
)

SWAP = {'_n': '_s', '_s': '_n', '_e': '_w', '_w': '_e', '_n2': '_s2', '_s2': '_n2'}


class V:
    """One lot of an insula: x runs along the street and z in from it. A lot on the far street is turned half a circle, and a role ending in _n, _s, _e or _w turns with it."""

    def __init__(self, b, x0, z0, w, d, flip=False):
        self.b, self.x0, self.z0, self.w, self.d, self.flip = b, x0, z0, w, d, flip
        self.rng = random.Random('%s%d%d' % (b.name, x0, z0))

    def p(self, x, z):
        return (self.x0 + (self.w - 1 - x if self.flip else x), self.z0 + (self.d - 1 - z if self.flip else z))

    def r(self, role):
        if isinstance(role, list):
            return [self.r(i) for i in role]
        if self.flip:
            for tail in ('_n2', '_s2', '_n', '_s', '_e', '_w'):
                if role.endswith(tail):
                    return role[:-len(tail)] + SWAP[tail]
        return role

    def set(self, x, y, z, role):
        X, Z = self.p(x, z)
        self.b.set(X, y, Z, self.r(role))
        return self

    def fill(self, x0, y0, z0, x1, y1, z1, role):
        X0, Z0 = self.p(x0, z0)
        X1, Z1 = self.p(x1, z1)
        self.b.fill(X0, y0, Z0, X1, y1, Z1, self.r(role))
        return self

    def walls(self, x0, y0, z0, x1, y1, z1, role):
        self.fill(x0, y0, z0, x1, y1, z0, role).fill(x0, y0, z1, x1, y1, z1, role)
        return self.fill(x0, y0, z0, x0, y1, z1, role).fill(x1, y0, z0, x1, y1, z1, role)

    def room(self, x0, y0, z0, x1, y1, z1, role, inside='air'):
        self.fill(x0, y0, z0, x1, y1, z1, role)
        return self.fill(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y1 - 1, z1 - 1, inside)

    def _way(self, facing):
        return {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}[facing] if self.flip else facing

    def loot(self, x, y, z, facing='south', table='dayb_loft'):
        """A chest. The town is laid column by column, so a mark lies where it goes and RomanTown puts it there when somebody comes near."""
        X, Z = self.p(x, z)
        self.b.loot(X, y, Z, self._way(facing), table)
        self.b.set(X, y, Z, 'mark')
        return self

    def note(self, x, y, z, title, *pages, facing='south'):
        """A stand with something written on it, put up the same way."""
        X, Z = self.p(x, z)
        self.b.note(X, y, Z, title, *pages, facing=self._way(facing))
        self.b.set(X, y, Z, 'mark')
        return self

    WALLS = ('red', 'ochre', 'orange', 'plaster', 'white', 'green', 'teal', 'brick', 'tuff', 'travertine', 'cutsand', 'marble', 'quartz', 'mudbrick', 'packed', 'pink')

    def wall_under(self, cells, y):
        """What the wall under a gable is mostly made of, going by the rows below the ceiling."""
        seen = {}
        for x, z in cells:
            X, Z = self.p(x, z)
            for h in range(max(1, y - 7), y - 1):
                role = self.b.grid.get((X, h, Z))
                if role in self.WALLS:
                    seen[role] = seen.get(role, 0) + 1
        return max(sorted(seen), key=seen.get) if seen else 'plaster'

    def gable(self, x0, y, z0, x1, z1, tag, ridge=None, over=1, axis='x', end=None):
        """A pitched roof of stairs called tag_n, tag_s, tag_e and tag_w. The ridge runs along x or z. The two ends are walled up to the
        ridge with end, or with what the wall under each is made of, and a wide one has a small window under the ridge."""
        if axis == 'x':
            near, far = ([(x, z) for z in range(z0, z1 + 1)] for x in (x0, x1))
        else:
            near, far = ([(x, z) for x in range(x0, x1 + 1)] for z in (z0, z1))
        near, far = end or self.wall_under(near, y), end or self.wall_under(far, y)
        step = 0
        while True:
            if axis == 'x':
                a, b = z0 - over + step, z1 + over - step
            else:
                a, b = x0 - over + step, x1 + over - step
            if a > b:
                break
            span = range(x0 - over, x1 + over + 1) if axis == 'x' else range(z0 - over, z1 + over + 1)
            for j in span:
                lo, hi = (tag + '_s', tag + '_n') if axis == 'x' else (tag + '_e', tag + '_w')
                if axis == 'x':
                    if a == b:
                        self.set(j, y + step, a, ridge or lo)
                    else:
                        self.set(j, y + step, a, lo).set(j, y + step, b, hi)
                else:
                    if a == b:
                        self.set(a, y + step, j, ridge or lo)
                    else:
                        self.set(a, y + step, j, lo).set(b, y + step, j, hi)
            for i in range(a + 1, b):
                light = b - a >= 6 and step == 2 and abs(2 * i - a - b) <= 1
                if axis == 'x':
                    self.set(x0, y + step, i, 'pane' if light else near).set(x1, y + step, i, 'pane' if light else far)
                else:
                    self.set(i, y + step, z0, 'pane' if light else near).set(i, y + step, z1, 'pane' if light else far)
            step += 1
        return self

    def hip(self, x0, y, z0, x1, z1, tag, top):
        """A four sided roof with a flat cap, for a small building or a tower."""
        step = 0
        while x0 - 1 + step <= x1 + 1 - step and z0 - 1 + step <= z1 + 1 - step:
            ax0, ax1, az0, az1 = x0 - 1 + step, x1 + 1 - step, z0 - 1 + step, z1 + 1 - step
            for x in range(ax0, ax1 + 1):
                for z in range(az0, az1 + 1):
                    if x in (ax0, ax1) or z in (az0, az1):
                        if az0 == az1 or ax0 == ax1:
                            self.set(x, y + step, z, top)
                        elif z == az0:
                            self.set(x, y + step, z, tag + '_s')
                        elif z == az1:
                            self.set(x, y + step, z, tag + '_n')
                        elif x == ax0:
                            self.set(x, y + step, z, tag + '_e')
                        else:
                            self.set(x, y + step, z, tag + '_w')
                    else:
                        self.set(x, y + step, z, top)
            step += 1
        return self


PICS = {
    'bird': ['.ww..', 'wwwwk', '.wwyy', '..y.y'],
    'fish': ['.bbb.w', 'bkbbbw', '.bbb.w'],
    'fruit': ['.g..', 'rrro', 'rrro', '.oo.'],
    'garland': ['g.g.g.g', '.rgygr.', '..y.y..'],
    'mask': ['wwwww', 'wkwkw', 'wwkww', '.wkw.'],
    'vase': ['.rr.', '..r.', '.rrr', 'rrrr', '.rr.'],
    'ship': ['..w...', '.www..', 'wwwww.', 'kkkkkk', '.kkkk.'],
    'lamp': ['..y..', '.yyy.', '..k..', '.kkk.'],
    'cup': ['y...y', 'yyyyy', '.yyy.', '..y..', '.yyy.'],
    'mount': ['....ww....', '...www....', '....k.....', '...kkk....', '..kkkkk...', '.kkkkkkk..', 'kkkkkkkkk.'],
}
KEY = dict(w='white', k='black', r='red', y='ochre', g='green', b='sea', o='orange')


def picture(v, axis, a, y, fixed, name, flipy=False):
    """A small picture on a wall: axis x lays it along x at z = fixed, axis z along z at x = fixed. a is its first column and y its bottom row."""
    rows = PICS[name]
    for i, row in enumerate(rows):
        for j, ch in enumerate(row):
            if ch == '.':
                continue
            yy = y + (len(rows) - 1 - i)
            if axis == 'x':
                v.set(a + j, yy, fixed, KEY[ch])
            else:
                v.set(fixed, yy, a + j, KEY[ch])


def panelled(v, axis, a0, a1, y0, y1, fixed, scheme=0, pics=True, spacing=8):
    """A painted wall: a dark dado, a field of red or ochre in panels divided by thin black or white pilasters, a border at the top and a small picture in the middle of a panel."""
    schemes = (('red', 'black', 'ochre', 'white'), ('ochre', 'red', 'black', 'plaster'), ('black', 'ochre', 'red', 'white'), ('green', 'black', 'ochre', 'white'),
               ('red', 'white', 'black', 'ochre'), ('plaster', 'red', 'ochre', 'black'))
    field, dado, trim, pil = schemes[scheme % len(schemes)]
    kinds = ('bird', 'fruit', 'mask', 'vase', 'garland', 'ship', 'fish', 'lamp', 'cup')
    for a in range(a0, a1 + 1):
        n = a - a0
        for y in range(y0, y1 + 1):
            if y == y0:
                role = dado
            elif y == y1:
                role = trim
            elif y == y1 - 1 and n % spacing not in (0,):
                role = 'plaster' if scheme % 2 else 'white'
            elif n % spacing == 0:
                role = pil
            elif n % (spacing * 2) >= spacing and y in (y0 + 1,):
                role = trim
            else:
                role = field if (n // spacing) % 2 == 0 else (trim if scheme % 3 == 1 else field)
            if axis == 'x':
                v.set(a, y, fixed, role)
            else:
                v.set(fixed, y, a, role)
    if pics:
        panels = (a1 - a0) // spacing
        for k in range(panels):
            name = kinds[(k * 3 + a0 + fixed + scheme) % len(kinds)]
            width = len(PICS[name][0])
            start = a0 + k * spacing + 1 + (spacing - 1 - width) // 2
            if y1 - y0 >= len(PICS[name]) + 2:
                picture(v, axis, start, y0 + 2, fixed, name)


def mosaic(v, x0, z0, x1, z1, y, kind=0, floor='floor'):
    """A mosaic floor with a meander border, a field of diamonds, a chequer or a ring of waves."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = min(x - x0, x1 - x, z - z0, z1 - z)
            if edge == 0:
                role = 'mk'
            elif edge == 1:
                role = 'mw' if (x + z) % 2 else 'mr'
            elif kind == 0:
                role = 'mr' if abs(x - (x0 + x1) // 2) + abs(z - (z0 + z1) // 2) in (2, 3) else 'mw'
            elif kind == 1:
                role = 'mk' if (x // 2 + z // 2) % 2 else 'mw'
            elif kind == 2:
                role = 'mb' if (x + z * 2) % 5 in (0, 1) else 'mw'
            else:
                role = 'my' if (x + z) % 4 == 0 else 'mw' if (x - z) % 4 == 0 else floor
            v.set(x, 0, z, role) if y == 0 else v.set(x, y, z, role)


def column_at(v, x, z, y0, y1):
    v.fill(x, y0, z, x, y1, z, 'pillar')
    v.set(x, y1 + 1, z, 'capital')
    v.set(x, y0 - 1 if y0 > 0 else y0, z, 'plinth') if y0 > 0 else None


def colonnade_x(v, x0, x1, z, y0, y1, step=3):
    for x in range(x0, x1 + 1, step):
        v.fill(x, y0, z, x, y1, z, 'pillar').set(x, y1 + 1, z, 'capital')


def colonnade_z(v, z0, z1, x, y0, y1, step=3):
    for z in range(z0, z1 + 1, step):
        v.fill(x, y0, z, x, y1, z, 'pillar').set(x, y1 + 1, z, 'capital')


def lamps(v, points, y):
    for x, z in points:
        v.set(x, y, z, 'hang')
