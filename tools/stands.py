"""Mends what would fall off in a drawing.

    python tools/stands.py <log or list> [--write] [structure ...]

StandsTest looks at every structure in the game and prints each block that hangs on nothing or stands on the wrong thing, one to a line:
`[stands] <structure> <x> <y> <z> <block> <block below>`. This reads those lines out of the log and mends the drawings: a lantern gets its
chain, bracket, beam or post, a flower gets soil under it, a candle stops floating over a half slab. Without --write it only says what it would do.
Run the test again afterwards. What it cannot mend is listed at the end for somebody to look at."""

import collections
import glob
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import craft  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIDES = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}
DRY = {'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'cactus'}
CROPS = {'wheat', 'carrots', 'potatoes', 'beetroots', 'melon_stem', 'pumpkin_stem', 'torchflower_crop'}
GREEN = {'short_grass', 'fern', 'azalea', 'flowering_azalea', 'poppy', 'dandelion', 'cornflower', 'allium', 'blue_orchid', 'azure_bluet', 'red_tulip', 'white_tulip',
         'orange_tulip', 'pink_tulip', 'big_dripleaf', 'big_dripleaf_stem', 'small_dripleaf', 'oxeye_daisy', 'lily_of_the_valley', 'sweet_berry_bush', 'pink_petals', 'wildflowers', 'bush', 'firefly_bush', 'leaf_litter', 'torchflower'}
TALL = {'tall_grass', 'large_fern', 'rose_bush', 'sunflower', 'peony', 'lilac', 'pitcher_plant'}
#: Our own ground that the game counts as soil (data/minecraft/tags/block/supports_*.json). A plant on it needs no mending.
SOILS = {}


def soils():
    if not SOILS:
        for tag in ('supports_vegetation', 'supports_dry_vegetation'):
            path = os.path.join(ROOT, 'src', 'main', 'resources', 'data', 'minecraft', 'tags', 'block', tag + '.json')
            SOILS[tag] = set(json.load(open(path, encoding='utf-8'))['values']) if os.path.exists(path) else set()
    return SOILS


_names = set()


def exists(name):
    """Whether the game has a block with this name."""
    if not _names:
        for path in glob.glob(os.path.join(os.path.expanduser('~'), '.gradle', 'caches', 'fabric-loom', '26.4*', '*.jar')) + glob.glob(
                os.path.join(os.path.expanduser('~'), '.gradle', 'caches', 'fabric-loom', 'minecraftMaven', 'net', 'minecraft', '*', '26.4*', '*.jar')):
            with zipfile.ZipFile(path) as z:
                _names.update(m[1] for m in (re.match(r'assets/minecraft/blockstates/(.+)\.json$', n) for n in z.namelist()) if m)
    return name in _names


class Drawing:
    def __init__(self, spec):
        self.spec = spec
        self.size = spec['size']
        self.was = craft.grid_of(spec)
        self.grid = dict(self.was)
        self.fixed = {tuple(l['pos']) for l in spec.get('loot', [])} | {tuple(n['pos']) for n in spec.get('notes', [])}
        self.done = collections.Counter()
        self.left = []

    # looking
    def at(self, x, y, z):
        """The block without its namespace, or '' for air."""
        block = self.grid.get((x, y, z), '')
        return block[10:] if block.startswith('minecraft:') else block

    def name(self, x, y, z):
        return self.at(x, y, z).partition('[')[0]

    def free(self, x, y, z):
        return (x, y, z) not in self.grid and self.inside(x, y, z)

    def inside(self, x, y, z):
        return 0 <= x < self.size[0] and 0 <= y < self.size[1] and 0 <= z < self.size[2]

    def full(self, x, y, z):
        """A whole cube that is no leaf."""
        name = self.name(x, y, z)
        return bool(name) and not name.endswith('_leaves') and name not in ('light', 'cobweb', 'barrier', 'farmland', 'dirt_path', 'soul_lantern', 'chest', 'trapped_chest') and craft.whole(name)

    def carries(self, x, y, z):
        """Whether a lantern can stand on it."""
        block = self.at(x, y, z)
        name = block.partition('[')[0]
        return y < 0 or self.full(x, y, z) or name.endswith('_slab') and 'type=bottom' not in block and 'type=' in block or name.endswith('_stairs') and 'half=top' in block \
            or name.endswith(('_fence', '_wall', '_bars', '_pane')) and not name.endswith('_fence_gate') or name.endswith('iron_chain') and 'axis=y' in block

    def holds(self, x, y, z):
        """Whether a lantern can hang under it."""
        block = self.at(x, y, z)
        name = block.partition('[')[0]
        return self.full(x, y, z) or name.endswith('_slab') and 'type=top' not in block or name.endswith('_stairs') and 'half=top' not in block \
            or name.endswith(('_fence', '_wall', '_bars', '_pane')) and not name.endswith('_fence_gate') or name.endswith('iron_chain') and 'axis=y' in block

    def up(self, x, y, z, most=14):
        return next((d for d in range(1, most + 1) if (x, y + d, z) in self.grid), None)

    def down(self, x, y, z):
        """How far below the next thing is. The ground counts."""
        d = 1
        while y - d >= 0 and (x, y - d, z) not in self.grid:
            d += 1
        return d

    # changing
    def put(self, x, y, z, block, why):
        if not self.inside(x, y, z) or (x, y, z) in self.fixed:
            return False
        if block:
            self.grid[(x, y, z)] = block if ':' in block else 'minecraft:' + block
        else:
            self.grid.pop((x, y, z), None)
        if why:
            self.done[why] += 1
        return True

    def common(self, *endings):
        """The block with one of these endings the drawing uses most."""
        many = collections.Counter(b[10:].partition('[')[0] for b in self.was.values() if b.startswith('minecraft:'))
        return next((n for n, _ in many.most_common() if n.endswith(endings)), None)

    def rail(self):
        """What this place makes its posts and brackets of."""
        fence = self.common('_fence')
        if fence:
            return fence
        wood = self.common('_planks')
        if wood and exists(wood.replace('_planks', '_fence')):
            return wood.replace('_planks', '_fence')
        log = self.common('_log')
        if log and exists(log.replace('stripped_', '').replace('_log', '_fence')):
            return log.replace('stripped_', '').replace('_log', '_fence')
        return self.common('_bars') or 'iron_bars'

    def beam(self, axis):
        log = next((n for n in (self.common('_log'), ) if n and n.startswith('stripped_')), None) or self.common('_log')
        return '%s[axis=%s]' % (log, axis) if log else None

    # mending
    def lantern(self, x, y, z):
        block = self.at(x, y, z)
        name, hangs = block.partition('[')[0], 'hanging=true' in block
        lit = lambda hanging: name + ('[hanging=true]' if hanging else '[hanging=false]')
        above, below = self.at(x, y + 1, z), self.at(x, y - 1, z)
        put = self.put
        if hangs and above:
            kind = above.partition('[')[0]
            if kind.endswith('_slab') and 'type=top' in above:
                return put(x, y + 1, z, above.replace('type=top', 'type=double'), 'slab over a lantern made whole')
            if self.free(x, y - 1, z) and self.down(x, y, z) >= 4:
                if kind.endswith('_leaves') or kind.endswith('_stairs'):
                    return put(x, y - 1, z, lit(True), None) and put(x, y, z, 'iron_chain[axis=y]', 'chain between a lantern and what is over it')
            base = next((b for b in (kind.replace('_stairs', e) for e in ('', 's', '_planks', '_block')) if exists(b)), None) if kind.endswith('_stairs') else None
            if base:
                return put(x, y + 1, z, base, 'step over a lantern made whole')
            if self.carries(x, y - 1, z):
                return put(x, y, z, lit(False), 'lantern set down')
            return False
        if not hangs and self.carries(x, y - 1, z):
            return True
        if not hangs and self.holds(x, y + 1, z):
            return put(x, y, z, lit(True), 'lantern hung')
        if hangs and self.carries(x, y - 1, z):
            return put(x, y, z, lit(False), 'lantern set down')
        if not hangs and below:
            kind = below.partition('[')[0]
            if kind.endswith('_carpet') and self.carries(x, y - 2, z):
                return put(x, y, z, None, None) and put(x, y - 1, z, lit(False), 'lantern set down')
            if kind.endswith('_slab') and 'type=double' not in below:
                return self.raised(x, y - 1, z)
            if kind in GREEN or kind in TALL:
                return put(x, y, z, None, None) and put(x, y - 1, z, lit(False), 'lantern set down')
            if kind.endswith('_stairs') and 'half=top' not in below:
                return self.upended(x, y - 1, z)
            if kind == 'cobweb':
                return put(x, y - 1, z, self.rail(), 'post under the lantern')
            return False
        flat = [(x + a, y, z + b) for a, b in SIDES.values()]
        if hangs and all(self.full(*q) for q in flat):
            # It was drawn into the ceiling and left a hole in the floor over it.
            same = collections.Counter(self.grid[q] for q in flat).most_common(1)[0][0]
            put(x, y, z, same, 'hole in a ceiling closed')
            if self.free(x, y - 1, z):
                put(x, y - 1, z, lit(True), None)
            return True
        roof, floor = self.up(x, y, z), self.down(x, y, z)
        ceiling = roof is not None and self.holds(x, y + roof, z)
        if roof is not None and not ceiling and '_slab[' in self.at(x, y + roof, z) + '[' and 'type=top' in self.at(x, y + roof, z):
            put(x, y + roof, z, self.at(x, y + roof, z).replace('type=top', 'type=double'), 'slab over a lantern made whole')
            ceiling = True
        if ceiling and roof == 2 and floor <= 3:
            return put(x, y, z, None, None) and put(x, y + 1, z, lit(True), 'lantern raised to the ceiling')
        if not hangs and floor <= 3 and not self.wall(x, y + 1, z) and (y - floor < 0 or self.carries(x, y - floor, z)):
            return self.post(x, y, z, floor, lit)
        if ceiling and (hangs or roof <= 5):
            for d in range(1, roof):
                put(x, y + d, z, 'iron_chain[axis=y]', None)
            return put(x, y, z, lit(True), 'chain up to the ceiling')
        if self.free(x, y + 1, z) and self.wall(x, y + 1, z):
            return put(x, y + 1, z, self.rail(), None) and put(x, y, z, lit(True), 'bracket on the wall')
        if self.wall(x, y, z) and self.free(x, y - 1, z) and floor >= 4:
            return put(x, y, z, self.rail(), None) and put(x, y - 1, z, lit(True), 'bracket on the wall')
        across = self.across(x, y + 1, z)
        if across:
            axis, cells = across
            wood = self.beam(axis) or self.rail()
            for q in cells:
                put(*q, wood, None)
            return put(x, y, z, lit(True), 'beam over the lantern')
        if floor <= 7 and (y - floor < 0 or self.carries(x, y - floor, z)):
            return self.post(x, y, z, floor, lit)
        for d in (1, 2):
            for a, b in SIDES.values():
                q = (x + a * d, y, z + b * d)
                if self.free(*q) and (self.holds(q[0], y + 1, q[2]) or self.carries(q[0], y - 1, q[2]) and y > 0):
                    return put(x, y, z, None, None) and put(*q, lit(self.holds(q[0], y + 1, q[2])), 'lantern moved to what holds it')
        ground = self.name(x, y - floor, z)
        if ground.endswith('_carpet') and self.carries(x, y - floor - 1, z):
            return put(x, y, z, None, None) and put(x, y - floor, z, lit(False), 'lantern set down')
        return False

    def post(self, x, y, z, floor, lit):
        for d in range(1, floor):
            self.put(x, y - d, z, self.rail(), None)
        return self.put(x, y, z, lit(False), 'post under the lantern')

    def wall(self, x, y, z):
        return any(self.full(x + a, y, z + b) for a, b in SIDES.values())

    def across(self, x, y, z, reach=7):
        """The free cells between two walls that face each other over this spot, the shorter way."""
        if not self.free(x, y, z):
            return None
        found = []
        for axis, (a, b) in (('x', (1, 0)), ('z', (0, 1))):
            cells, ends = [(x, y, z)], 0
            for way in (1, -1):
                for d in range(1, reach + 1):
                    q = (x + a * d * way, y, z + b * d * way)
                    if self.full(*q):
                        ends += 1
                        break
                    if not self.free(*q):
                        break
                    cells.append(q)
            if ends == 2:
                found.append((len(cells), axis, cells))
        return min(found)[1:] if found else None

    def raised(self, x, y, z):
        """A table top of half slabs goes up half a block, so what stands on it stands."""
        kind = self.name(x, y, z)
        todo, seen = [(x, y, z)], {(x, y, z)}
        while todo and len(seen) <= 24:
            p = todo.pop()
            for a, b in SIDES.values():
                q = (p[0] + a, y, p[2] + b)
                if q not in seen and self.name(*q) == kind and 'type=top' not in self.at(*q) and 'type=double' not in self.at(*q):
                    seen.add(q)
                    todo.append(q)
        if len(seen) > 8:
            # A whole roof or floor stays where it is, only the spot under the light is filled.
            block = self.at(x, y, z)
            return self.put(x, y, z, block.replace('type=bottom', 'type=double') if 'type=' in block else kind + '[type=double]', 'slab under a light made whole')
        for q in seen:
            block = self.at(*q)
            self.put(*q, block.replace('type=bottom', 'type=top') if 'type=' in block else kind + '[type=top]', None)
        self.done['half slabs raised under a light'] += 1
        return True

    def upended(self, x, y, z):
        """A step turned over is a bracket with a flat top."""
        block = self.at(x, y, z)
        return self.put(x, y, z, block.replace('half=bottom', 'half=top') if 'half=' in block else (block.rstrip(']') + ',' if '[' in block else block + '[') + 'half=top]', 'step turned over under a light')

    def soil(self, plant):
        used = {b[10:].partition('[')[0] for b in self.was.values() if b.startswith('minecraft:')}
        if plant in DRY:
            return 'sand' if used & {'sand', 'sandstone', 'smooth_sandstone', 'cut_sandstone'} else 'coarse_dirt'
        return 'moss_block' if used & {'moss_block', 'moss_carpet'} else 'coarse_dirt'

    def plant(self, x, y, z):
        name, below = self.name(x, y, z), self.grid.get((x, y - 1, z), '')
        if 'half=upper' in self.at(x, y, z) and self.name(x, y - 1, z) == name:
            return True
        ours = soils()
        if below in ours['supports_vegetation'] or name in DRY and below in ours['supports_dry_vegetation']:
            return True
        if self.full(x, y - 1, z) and self.name(x, y - 1, z) not in ('barrel', 'chest', 'composter') and (x, y - 1, z) not in self.fixed:
            return self.put(x, y - 1, z, self.soil(name), 'soil under a plant')
        self.put(x, y, z, None, 'plant taken away that stood on nothing')
        if self.name(x, y + 1, z) == name:
            self.put(x, y + 1, z, None, None)
        return True

    def vines(self, x, y, z):
        """Puts a strand of glow berries in order from its root to its tip."""
        kinds = ('cave_vines', 'cave_vines_plant')
        while self.name(x, y + 1, z) in kinds:
            y += 1
        strand = []
        while self.name(x, y - len(strand), z) in kinds:
            strand.append(y - len(strand))
        for i, at in enumerate(strand):
            berries = 'true' if 'berries=true' in self.at(x, at, z) else 'false'
            self.put(x, at, z, 'cave_vines[age=25,berries=%s]' % berries if i == len(strand) - 1 else 'cave_vines_plant[berries=%s]' % berries, None)
        root = self.at(x, y + 1, z)
        if not self.full(x, y + 1, z):
            if root.partition('[')[0].endswith('_slab') and 'type=top' in root:
                self.put(x, y + 1, z, root.replace('type=top', 'type=double'), None)
            elif root.partition('[')[0].endswith('_leaves') or not root and self.inside(x, y + 1, z) and any((x + a, y + 1, z + b) in self.grid for a, b in SIDES.values()):
                self.put(x, y + 1, z, 'moss_block', None)
            elif not root or root.partition('[')[0].endswith(('_fence', '_stairs', '_wall', '_trapdoor', '_bars')):
                for at in strand:
                    self.put(x, at, z, None, None)
                self.done['strand taken away that hung from nothing'] += 1
                return True
        self.done['strand of glow berries put in order'] += 1
        return True

    def thin(self, x, y, z):
        name = self.name(x, y, z)
        return self.free(x, y, z) or name.endswith(('_bars', '_fence', '_wall', '_pane', '_leaves', '_slab', '_stairs')) and (x, y, z) not in self.fixed

    def ladder(self, x, y, z):
        for facing, (a, b) in SIDES.items():
            if self.full(x - a, y, z - b):
                return self.put(x, y, z, 'ladder[facing=%s]' % facing, 'ladder turned to its wall')
        a, b = SIDES[re.search('facing=([a-z]+)', self.at(x, y, z))[1]]
        if self.name(x, y + 1, z) != 'ladder' and self.name(x, y - 1, z) == 'ladder' and self.full(x - a, y - 1, z - b) and (x - a, y - 1, z - b) in self.was:
            return self.put(x, y, z, None, 'rung taken away over a floor')
        back = (x - a, y, z - b)
        if not self.inside(*back) or not self.thin(*back):
            return False
        near = [self.grid[(back[0], y + d * way, back[2])] for d in range(1, 24) for way in (-1, 1) if self.full(back[0], y + d * way, back[2]) and self.name(x, y + d * way, z) == 'ladder']
        return self.put(*back, near[0] if near else self.beam('y') or self.most_whole(), 'something put behind a ladder')

    def most_whole(self):
        many = collections.Counter(b for b in self.was.values() if craft.whole(b.partition('[')[0].partition(':')[2]) and not b.partition('[')[0].endswith('_leaves'))
        return many.most_common(1)[0][0]

    def carpet(self, x, y, z):
        if self.free(x, y - 1, z):
            if self.down(x, y, z) == 2 and self.full(x, y - 2, z):
                return self.put(x, y - 1, z, self.at(x, y, z), None) and self.put(x, y, z, None, 'carpet laid on the floor')
            # A carpet stays over anything that is not air. A light that gives none cannot be seen or felt.
            return self.put(x, y - 1, z, 'light[level=0]', 'carpet in the air given something to lie on')
        return False

    def roots(self, x, y, z):
        if self.free(x, y + 1, z) and self.full(x, y + 2, z):
            return self.put(x, y + 1, z, self.at(x, y, z), None) and self.put(x, y, z, None, 'roots moved up to the ceiling')
        above = self.at(x, y + 1, z)
        if above.partition('[')[0].endswith('_slab') and 'type=top' in above:
            return self.put(x, y + 1, z, above.replace('type=top', 'type=double'), 'slab over roots made whole')
        return self.put(x, y, z, None, 'roots taken away that hung from nothing')

    def candle(self, x, y, z):
        below = self.at(x, y - 1, z)
        if self.carries(x, y - 1, z):
            return True
        if below.partition('[')[0].endswith('_slab'):
            return self.raised(x, y - 1, z)
        if below.partition('[')[0].endswith('_stairs'):
            return self.upended(x, y - 1, z)
        if below.partition('[')[0].endswith('_carpet') and self.carries(x, y - 2, z):
            return self.put(x, y - 1, z, self.at(x, y, z), None) and self.put(x, y, z, None, 'candle set down')
        if not below and self.down(x, y, z) == 2 and self.carries(x, y - 2, z):
            return self.put(x, y - 1, z, self.at(x, y, z), None) and self.put(x, y, z, None, 'candle set down')
        return False

    def door(self, x, y, z):
        """Both halves drawn as the lower one."""
        if self.name(x, y - 1, z) == self.name(x, y, z) and 'half=upper' not in self.at(x, y, z):
            block = self.at(x, y, z)
            return self.put(x, y, z, block.replace('half=lower', 'half=upper') if 'half=' in block else block.rstrip(']') + (',' if '[' in block else '[') + 'half=upper]', 'upper half of a door')
        return False

    def mend(self, x, y, z, was=''):
        name = self.name(x, y, z)
        if not name:
            return True  # Mended along with something else.
        if name.endswith('lantern'):
            return self.lantern(x, y, z)
        if name in CROPS:
            return self.put(x, y - 1, z, 'farmland[moisture=7]', 'field under a crop')
        if name in GREEN or name in TALL or name in DRY:
            return self.plant(x, y, z)
        if name in ('cave_vines', 'cave_vines_plant'):
            return self.vines(x, y, z)
        if name == 'ladder':
            return self.ladder(x, y, z)
        if name.endswith('carpet'):
            return self.carpet(x, y, z)
        if name == 'hanging_roots':
            return self.roots(x, y, z)
        if name.endswith('candle'):
            return self.candle(x, y, z)
        if name == 'snow':
            return self.put(x, y, z, None, 'snow taken off a step')
        if name.endswith('_door'):
            return self.door(x, y, z)
        return False

    # writing
    def changes(self):
        return {p: self.grid.get(p, 'air') for p in sorted(set(self.was) | set(self.grid), key=lambda p: (p[1], p[0], p[2])) if self.was.get(p) != self.grid.get(p)}

    def written(self):
        """The drawing with what changed added at its end."""
        spec = self.spec
        roles = {block: role for role, block in spec['palette'].items()}
        for p, block in self.changes().items():
            if block == 'air':
                role = 'air' if 'air' in spec['palette'] else next((r for b, r in roles.items() if b in ('air', 'minecraft:air')), None)
                block = 'minecraft:air'
            else:
                role = roles.get(block)
            if role is None:
                role = re.sub(r'[^a-z0-9]+', '_', block.replace('minecraft:', '')).strip('_')
                while role in spec['palette'] and spec['palette'][role] != block:
                    role += '_2'
                spec['palette'][role] = block
                roles[block] = role
            spec['ops'].append({'op': 'set', 'pos': list(p), 'block': role})
        return spec


def rows(path):
    found = collections.defaultdict(list)
    for line in open(path, encoding='utf-8', errors='replace'):
        m = re.search(r'(?:\[stands\] |^)([a-z0-9_]+) (\d+) (\d+) (\d+) (\S+) (\S+)\s*$', line)
        if m:
            found[m[1]].append((int(m[2]), int(m[3]), int(m[4]), m[5], m[6]))
    return found


def main():
    words = [a for a in sys.argv[1:] if not a.startswith('--')]
    write, only = '--write' in sys.argv, set(words[1:])
    many, left, changed = collections.Counter(), [], 0
    for name, loose in sorted(rows(words[0]).items()):
        path = os.path.join(ROOT, 'structures', name + '.json')
        if only and name not in only or not os.path.exists(path):
            continue
        text = open(path, encoding='utf-8').read()
        drawing = Drawing(json.loads(text))
        for x, y, z, block, below in sorted(loose, key=lambda r: (r[1], r[0], r[2])):
            if block != 'dirt_path' and not drawing.mend(x, y, z):
                left.append('%s %d %d %d %s over %s, under %s' % (name, x, y, z, drawing.at(x, y, z), drawing.at(x, y - 1, z) or 'air', drawing.at(x, y + 1, z) or 'air'))
        many.update(drawing.done)
        if drawing.changes():
            changed += 1
            if write:
                with open(path, 'w', encoding='utf-8', newline='\n') as out:
                    if text.startswith('{\n'):
                        json.dump(drawing.written(), out, indent=1)
                    else:
                        json.dump(drawing.written(), out, separators=(',', ':'))
                    out.write('\n')
    for why, count in many.most_common():
        print('%5d %s' % (count, why))
    print('%d drawings %s' % (changed, 'mended' if write else 'would change'))
    print('%d left to look at:' % len(left))
    for line in left:
        print('  ' + line)


if __name__ == '__main__':
    main()
