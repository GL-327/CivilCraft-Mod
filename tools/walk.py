"""Walks through a building without the game: python tools/walk.py structures/<name>.json ... It comes from outside, opens doors, climbs steps and
ladders and swims, then says which floors have no way in, where somebody could get stuck and which chests and notes nobody can reach. How deep a place of a copy is dug
in is read from the copy's class, or given with --ground N."""

import glob
import json
import os
import re
import sys
from collections import deque

FREE, FULL, HALF, STEP, FENCE, CLIMB, SWIM, FLAP = range(8)

OPEN = (FREE, CLIMB, SWIM, FLAP)

HEAVY = ('chest', 'trapped_chest', 'ender_chest', 'barrel', 'lectern', 'crafting_table', 'smithing_table', 'cartography_table', 'fletching_table', 'loom', 'anvil', 'cauldron', 'water_cauldron',
         'composter', 'decorated_pot', 'flower_pot', 'jukebox', 'furnace', 'blast_furnace', 'smoker', 'enchanting_table', 'brewing_stand', 'stonecutter', 'cake')

SOFT = re.compile(r'^(air|cave_air|light|structure_void|.*_carpet|moss_carpet|pale_moss_carpet|.*torch|.*_sign|.*_banner|.*button|lever|.*pressure_plate|.*rail|rail|tripwire.*|'
                  r'redstone_wire|repeater|comparator|.*_door|.*fence_gate|.*tulip|poppy|dandelion|azure_bluet|allium|cornflower|lily_of_the_valley|oxeye_daisy|blue_orchid|torchflower|'
                  r'wither_rose|sunflower|lilac|peony|rose_bush|pitcher_plant|short_grass|tall_grass|fern|large_fern|dead_bush|bush|firefly_bush|leaf_litter|wildflowers|pink_petals|'
                  r'.*_sapling|sugar_cane|wheat|carrots|potatoes|beetroots|sweet_berry_bush|kelp|kelp_plant|seagrass|tall_seagrass|.*_coral|.*_coral_fan|.*coral_wall_fan|brown_mushroom|'
                  r'red_mushroom|spore_blossom|hanging_roots|glow_lichen|sculk_vein|snow|string|short_dry_grass|tall_dry_grass|cactus_flower|eyeblossom|.*eyeblossom|nether_sprouts|'
                  r'crimson_roots|warped_roots|.*fungus|frogspawn|resin_clump|fire|soul_fire|big_dripleaf_stem|small_dripleaf|pale_hanging_moss)$')
WALLED = re.compile(r'^(.*_fence|.*_wall|.*glass_pane|.*_bars|iron_bars|.*chain|.*_rod|lightning_rod|end_rod|.*candle|.*_head|.*_skull|flower_pot|potted_.*|.*lantern|bell|sea_pickle|'
                    r'amethyst_cluster|.*_amethyst_bud|pointed_dripstone|bamboo|.*_shelf|turtle_egg|conduit|decorated_pot|brewing_stand|scaffolding|cocoa|.*grindstone|cobweb)$')


def kind(state):
    name, _, props = state.partition('[')
    name = name.split(':')[-1]
    if name in ('iron_door', 'barrier'):
        return FULL
    if name in ('ladder', 'vine', 'cave_vines', 'cave_vines_plant', 'twisting_vines', 'twisting_vines_plant', 'weeping_vines', 'weeping_vines_plant', 'scaffolding'):
        return CLIMB
    if name in ('water', 'bubble_column') or name in ('kelp', 'kelp_plant', 'seagrass', 'tall_seagrass'):
        return SWIM
    if name.endswith('_wall_sign') or SOFT.match(name):
        return FREE
    if name.endswith('_trapdoor'):
        return FULL if name == 'iron_trapdoor' and 'open=true' not in props else FREE if 'open=true' in props else FLAP
    if name.endswith('_slab'):
        return HALF if 'type=bottom' in props or 'type=' not in props else FULL
    if name.endswith('_stairs'):
        return STEP if 'half=top' not in props else FULL
    if name.endswith('_bed') or name in ('stonecutter', 'daylight_detector', 'sculk_sensor', 'enchanting_table', 'cake', 'campfire', 'soul_campfire'):
        return HALF
    if WALLED.match(name) and name not in ('potted', ):
        return FENCE
    return FULL


class Walk:
    """A box of blocks, one byte each, that somebody can be led through."""

    def __init__(self, x0, x1, y0, y1, z0, z1):
        self.x0, self.y0, self.z0, self.nx, self.nz = x0, y0, z0, x1 - x0 + 1, z1 - z0 + 1
        self.up, self.sides = self.nx * self.nz, (1, -1, self.nx, -self.nx)
        self.grid = bytearray(self.up * (y1 - y0 + 1))

    def index(self, x, y, z):
        return ((y - self.y0) * self.nz + (z - self.z0)) * self.nx + (x - self.x0)

    def place(self, i):
        return i % self.nx + self.x0, i // self.up + self.y0, i // self.nx % self.nz + self.z0

    def lay(self, spec, dx=0, dy=0, dz=0, dug=0):
        """Puts a spec's blocks down in the game's order. Air under the ground course is never dug, and dug is how deep a place stands in the ground."""
        kinds = {key: (kind(state), state.split('[')[0].split(':')[-1] == 'air') for key, state in spec['palette'].items()}
        # A copy digs every column out from its lowest block up, so what a drawing leaves open under the ground is open.
        low = {}
        for op in spec['ops'] if dug else ():
            x0, y0, z0, x1, y1, z1 = op['pos'] * 2 if op['op'] == 'set' else op['box']
            for z in range(z0, z1 + 1):
                for x in range(x0, x1 + 1):
                    low[(x, z)] = min(y0, low.get((x, z), y0))
        for (x, z), y0 in low.items():
            for y in range(max(0, y0), dug + 1):
                self.grid[self.index(x + dx, y + dy, z + dz)] = FREE
        for op in spec['ops']:
            x0, y0, z0, x1, y1, z1 = op['pos'] * 2 if op['op'] == 'set' else op['box']
            k, air = kinds.get(op['block']) or (kind(op['block']), op['block'].endswith('air'))
            for y in range(y0 + dy, y1 + dy + 1):
                if air and y < 0:
                    continue
                for z in range(z0 + dz, z1 + dz + 1):
                    for x in range(x0 + dx, x1 + dx + 1):
                        self.grid[self.index(x, y, z)] = k
            if op['op'] == 'hollow':
                wall = op.get('wall', 1)
                for y in range(y0 + dy + wall, y1 + dy - wall + 1):
                    for z in range(z0 + dz + wall, z1 + dz - wall + 1):
                        for x in range(x0 + dx + wall, x1 + dx - wall + 1):
                            self.grid[self.index(x, y, z)] = FREE
        for l in spec.get('loot', []) + spec.get('notes', []):
            x, y, z = l['pos']
            self.grid[self.index(x + dx, y + dy, z + dz)] = FULL

    def stands(self, i):
        """Whether somebody can be here: feet in this cell, on a floor, on a low step, on a ladder or in the water."""
        grid, up = self.grid, self.up
        k = grid[i]
        if k in (HALF, STEP):
            return grid[i + up] in OPEN and grid[i + 2 * up] in OPEN + (FENCE,)
        if k not in OPEN or grid[i + up] not in OPEN:
            return False
        return k in (CLIMB, SWIM, FLAP) or grid[i - up] != FREE

    def steps(self, i, fall=4):
        """Where one step leads from here. A fall of more than four hurts, so nobody goes anywhere that way."""
        grid, up = self.grid, self.up
        k = grid[i]
        if k in (CLIMB, SWIM, FLAP) or grid[i - up] in (CLIMB, SWIM, FLAP):
            for j in (i + up, i - up):
                if self.stands(j) or grid[j] in (CLIMB, SWIM):
                    yield j
        high = grid[i + 2 * up] in OPEN and (k not in (HALF, STEP) or grid[i + 3 * up] in OPEN + (FENCE,))
        for side in self.sides:
            j = i + side
            # A fence is too high to get up on.
            if grid[j] != FENCE and self.stands(j + up) and (high or k in (HALF, STEP) and grid[i + 2 * up] in OPEN):
                yield j + up
            if self.stands(j):
                yield j
            elif grid[j] in OPEN and grid[j + up] in OPEN:
                for _ in range(fall):
                    j -= up
                    if self.stands(j):
                        yield j
                        break
                    if grid[j] not in OPEN:
                        break

    def reach(self, starts, fall=4):
        return flood(lambda i: self.steps(i, fall), starts)

    def stuck(self, starts, home=None):
        """Where somebody can get to, by a deep fall if need be, and never back from."""
        far, back = self.reach(starts, 60), {}
        for i in far:
            for j in self.steps(i, 60):
                back.setdefault(j, []).append(i)
        return far - flood(lambda i: back.get(i, ()), home or starts)

    def lost(self, reach, box, least=9):
        """Floors with a roof over them that nobody can walk to, room by room."""
        x0, y0, z0, x1, y1, z1 = box
        grid, up, out = self.grid, self.up, []
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                for x in range(x0, x1 + 1):
                    i = self.index(x, y, z)
                    if grid[i] == FREE and i not in reach and self.stands(i) and any(grid[i + n * up] == FULL for n in range(2, 12) if i + n * up < len(grid)):
                        out.append(i)
        rooms = []
        for part in self.clumps(out):
            ps = [self.place(i) for i in part]
            if len(part) >= least and max(p[0] for p in ps) - min(p[0] for p in ps) > 1 and max(p[2] for p in ps) - min(p[2] for p in ps) > 1:
                rooms.append(part)
        return rooms

    def clumps(self, cells):
        left, out = set(cells), []
        while left:
            part, todo = [], [left.pop()]
            while todo:
                i = todo.pop()
                part.append(i)
                for side in self.sides:
                    for j in (i + side, i + side + self.up, i + side - self.up):
                        if j in left:
                            left.discard(j)
                            todo.append(j)
            out.append(part)
        return sorted(out, key=len, reverse=True)

    def near(self, reach, x, y, z, far=2):
        return any(self.index(x + a, y + b, z + c) in reach for a in range(-far, far + 1) for c in range(-far, far + 1) for b in (-1, 0, 1))

    def box(self, part):
        ps = [self.place(i) for i in part]
        return ' '.join('%s %d..%d' % (n, min(p[a] for p in ps), max(p[a] for p in ps)) for a, n in enumerate('xyz'))


def flood(ways, starts):
    seen, todo = set(starts), deque(starts)
    while todo:
        for j in ways(todo.popleft()):
            if j not in seen:
                seen.add(j)
                todo.append(j)
    return seen


def grounds():
    """How many blocks deep each place of a copy is dug in, from the copies' classes: the ground lies on that course of it."""
    deep = {}
    for path in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'java', 'com', 'civilcraft', 'world', 'copies', 'kinds', '*.java')):
        with open(path, encoding='utf-8') as f:
            text = f.read()
        for name, sink in re.findall(r'sunk\("(\w+)",\s*"[^"]*",\s*[\d.]+,\s*(-?\d+)', text) + re.findall(r'tand\("(\w+)",[^,()]+,[^,()]+,[^,()]+,\s*(-?\d+)', text):
            deep[name] = int(sink)
        boss, sink = (re.search(what, text) for what in (r'String bossPlace\(\)\s*\{\s*return "(\w+)"', r'int bossSink\(\)\s*\{\s*return (-?\d+)'))
        if boss and sink:
            deep.setdefault(boss.group(1), int(sink.group(1)))
    return deep


def look(path, ground=0):
    with open(path, encoding='utf-8') as f:
        spec = json.load(f)
    sx, sy, sz = spec['size']
    walk = Walk(-4, sx + 3, -4, sy + max(6, ground + 6), -4, sz + 3)
    for y in range(-4, ground + 1):
        for i in range(walk.index(-4, y, -4), walk.index(sx + 3, y, sz + 3) + 1):
            walk.grid[i] = FULL
    walk.lay(spec, dug=ground)
    # Somebody walks round it once and goes in wherever there is a way.
    starts = [i for i in (walk.index(x, ground + 1, z) for x in range(-3, sx + 3) for z in range(-3, sz + 3) if not (0 <= x < sx and 0 <= z < sz)) if walk.stands(i)]
    out, reach = [], walk.reach(starts)
    for part in walk.clumps(walk.stuck(starts)):
        out.append('no way back from %d spots, %s' % (len(part), walk.box(part)))
    for part in walk.lost(reach, (0, 1, 0, sx - 1, sy - 1, sz - 1)):
        out.append('a room with no way in: %d spots, %s' % (len(part), walk.box(part)))
    if 'boss' in spec.get('zones', {}):
        at = spec['zones']['boss']['box'][:3]
        if not walk.stands(walk.index(*at)):
            out.append('the keeper wakes inside a block or over nothing at %s' % ' '.join(map(str, at)))
        elif walk.index(*at) not in reach:
            out.append('no way to the keeper at %s' % ' '.join(map(str, at)))
    for what in ('loot', 'notes'):
        for l in spec.get(what, []):
            if not walk.near(reach, *l['pos']):
                out.append('no way to the %s at %s' % ({'loot': 'chest', 'notes': 'note'}[what], ' '.join(map(str, l['pos']))))
    for name, (x, y, z) in furniture(spec):
        if y > 0 and all(walk.grid[walk.index(x + a, y + b, z + c)] == FREE for a, b, c in ((0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))):
            out.append('%s in the middle of the air at %d %d %d' % (name, x, y, z))
    return out


def furniture(spec):
    """Whatever has to stand on something and does not fall by itself when it does not."""
    out = {tuple(l['pos']): 'a chest' for l in spec.get('loot', [])}
    out.update({tuple(n['pos']): 'a note' for n in spec.get('notes', [])})
    heavy = {}
    for role, block in spec['palette'].items():
        name = block.split('[')[0].split(':')[-1]
        if name in HEAVY or name.startswith('potted_'):
            heavy[role] = name.replace('_', ' ')
    for op in spec['ops']:
        x0, y0, z0, x1, y1, z1 = op['box'] if 'box' in op else op['pos'] * 2
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    out.pop((x, y, z), None) if op['block'] not in heavy else out.__setitem__((x, y, z), 'a ' + heavy[op['block']])
    for what, name in (('loot', 'a chest'), ('notes', 'a note')):
        for l in spec.get(what, []):
            out[tuple(l['pos'])] = name
    return [(name, at) for at, name in sorted(out.items())]


if __name__ == '__main__':
    given, paths, deep = None, sys.argv[1:], grounds()
    if paths and paths[0] == '--ground':
        given, paths = int(paths[1]), paths[2:]
    for path in paths:
        found = look(path, given if given is not None else deep.get(os.path.basename(path)[:-5], 0))
        print(path.replace(chr(92), '/').split('/')[-1][:-5] + ':', 'nothing is wrong' if not found else '')
        for line in found:
            print('  ' + line)
