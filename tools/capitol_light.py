"""Lights the Capitol: python tools/capitol_light.py. The old copper of the city hardly glows, so its rooms were black at noon and its streets at night.

It lays every piece, lets the light of each lamp and of the sky spread the way the game does it and then hangs invisible light blocks in the air
where a floor, a wall or a ceiling somebody can see is still too dark. They are kept in tools/capitol_lamps.json. Run capitol_concourse.py after it,
which hands them to the game with the rest of the site."""

import json
import os
import re
import sys
from collections import deque

import numpy as np

from capitol_look import pieces
from capitol_plan import OUT, SPAWN
from capitol_walk import lay
from walk import FULL, HALF, STEP, kind

LAMPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capitol_lamps.json')
X0, X1, Y0, Y1, Z0, Z1 = -156, 156, -2, 96, -144, 170
NX, NY, NZ = X1 - X0 + 1, Y1 - Y0 + 1, Z1 - Z0 + 1

CLEAR = re.compile(r'glass|leaves$|ice$|slime|honey|barrier|light$|grate$|spawner|beacon|chest$|piston|hopper|cauldron|composter|anvil|lectern|_bed$|_wool_slab_never$')
SOIL = re.compile(r'grass_block|dirt|podzol|moss_block|farmland|mud$|sand$|gravel|mycelium|leaves$|water|hay_block')
GLOW = [(r'soul_(lantern|torch|campfire|fire)', 10), (r'copper_lantern|^lantern$|sea_lantern|glowstone|shroomlight|froglight|beacon|jack_o_lantern|^lava$|conduit|end_gateway', 15),
        (r'end_rod|torch(?!flower)', 14), (r'crying_obsidian', 10), (r'glow_lichen|enchanting_table|ender_chest', 7), (r'amethyst_cluster', 5), (r'large_amethyst_bud', 4),
        (r'magma_block', 3), (r'medium_amethyst_bud', 2), (r'firefly_bush', 2), (r'sculk_catalyst', 6), (r'brewing_stand|brown_mushroom$', 1), (r'end_portal_frame', 1)]
BULB = {'oxidized': 4, 'weathered': 8, 'exposed': 12}

#: How bright a room should be. The first box a spot is in counts: x0 x1 y0 y1 z0 z1 level.
MOODS = [(-26, 26, -2, 70, -14, 38, 12),            # the hall
         (-105, -87, 14, 60, -82, -64, 6), (-105, -87, 0, 13, -82, -64, 9),   # the observatory needs its dark
         (-31, 31, 0, 5, -112, -76, 7),              # the crypt under the Assembly
         (104, 120, 0, 30, -56, -42, 9), (87, 102, 0, 30, -80, -67, 9), (63, 77, 0, 61, -7, 7, 9), (-36, -10, 0, 40, 90, 110, 10)]
ROOM = 11
STREET, FACE, HIGH = 8, 6, 4


def glow(state):
    name, _, props = state.partition('[')
    name = name.split(':')[-1]
    if 'copper_bulb' in name:
        return next((v for k, v in BULB.items() if k in name), 15) if 'lit=true' in props else 0
    if name.endswith('candle'):
        return 3 * int(re.search(r'candles=(\d)', props).group(1)) if 'lit=true' in props and 'candles=' in props else 3 if 'lit=true' in props else 0
    if name == 'redstone_lamp':
        return 15 if 'lit=true' in props else 0
    if name == 'campfire':
        return 0 if 'lit=false' in props else 15
    if name in ('furnace', 'blast_furnace', 'smoker'):
        return 13 if 'lit=true' in props else 0
    if name == 'sea_pickle':
        return 0
    return next((v for k, v in GLOW if re.search(k, name)), 0)


def shuts(state):
    """Whether no light goes through. Slabs and stairs count as shut, since a roof of them is."""
    name = state.split('[')[0].split(':')[-1]
    return kind(state) in (FULL, HALF, STEP) and not CLEAR.search(name)


def load():
    """What of the city stops light, what gives it, what is air and which floors are soil."""
    shut, lit, full, soil = (np.zeros((NY, NZ, NX), dtype=np.uint8) for _ in range(4))
    shut[:1 - Y0] = full[:1 - Y0] = soil[:1 - Y0] = 1
    for name in pieces('city'):
        with open(os.path.join(OUT, name + '.json'), encoding='utf-8') as f:
            spec = json.load(f)
        site = spec['site']
        dx, dz, _ = site['place'][0]
        dx, dz, dy = dx + SPAWN[0] - X0, dz + SPAWN[1] - Z0, -site.get('sink', 0) - Y0
        known = {}
        for op in spec['ops']:
            state = spec['palette'].get(op['block'], op['block'])
            if state not in known:
                bare = state.split('[')[0].split(':')[-1]
                known[state] = (shuts(state), glow(state), bare not in ('air', 'cave_air'), bool(SOIL.search(bare)))
            s, g, f, m = known[state]
            x0, y0, z0, x1, y1, z1 = op['pos'] * 2 if op['op'] == 'set' else op['box']
            y0, y1 = y0 + dy, y1 + dy
            if not f:
                y0 = max(y0, -Y0)
            if y1 < y0 or y1 < 0:
                continue
            box = slice(max(0, y0), y1 + 1), slice(z0 + dz, z1 + dz + 1), slice(x0 + dx, x1 + dx + 1)
            shut[box], lit[box], full[box], soil[box] = s, g, f, m
    return shut, lit, full, soil


SIDES = (1, -1, NX, -NX, NX * NZ, -NX * NZ)


def spread(light, shut, starts):
    """Lets light run on from the given spots, one weaker with each step."""
    todo = deque(starts)
    end = len(light)
    while todo:
        i = todo.popleft()
        v = light[i] - 1
        if v < 1:
            continue
        for d in SIDES:
            j = i + d
            if 0 <= j < end and not shut[j] and light[j] < v:
                light[j] = v
                todo.append(j)


def sky(shut):
    above = np.cumsum(shut[::-1], axis=0)[::-1] == 0
    light = np.where(above, 15, 0).astype(np.uint8)
    dark = ~above & (shut == 0)
    edge = np.zeros_like(above)
    for axis in (1, 2):
        for step in (1, -1):
            edge |= above & np.roll(dark, step, axis)
    flat = bytearray(light.tobytes())
    spread(flat, shut.tobytes(), np.flatnonzero(edge).tolist())
    return flat


def index(x, y, z):
    return ((y - Y0) * NZ + z - Z0) * NX + x - X0


def place(i):
    return i % NX + X0, i // (NX * NZ) + Y0, i // NX % NZ + Z0


def main():
    shut3, lit3, full3, soil3 = load()
    shut, full, soil = shut3.tobytes(), full3.tobytes(), soil3.tobytes()
    day = sky(shut3)
    light = bytearray(lit3.tobytes())
    spread(light, shut, np.flatnonzero(lit3).tolist())
    walk, _, _ = lay(pieces('city'))
    floor = [index(*walk.place(i)) for i in walk.reach([walk.index(SPAWN[0], 1, SPAWN[1])]) if walk.place(i)[1] < Y1 - 3]
    floor = sorted({i + NX * NZ if shut[i] else i for i in floor})                 # whoever stands on a slab stands in its cell
    floor = [i for i in floor if not shut[i]]
    # Everything the eye reaches from there through the air, a little past the wall and never the open sky.
    seen, todo = bytearray(len(light)), deque(i for i in floor if not shut[i])
    for i in todo:
        seen[i] = 1
    end = len(light)
    while todo:
        i = todo.popleft()
        x, y, z = place(i)
        if x in (X0, X1) or z in (Z0, Z1) or y >= Y1 or (x - SPAWN[0]) ** 2 + (z - SPAWN[1]) ** 2 > 150 ** 2:
            continue
        for d in SIDES:
            j = i + d
            if 0 <= j < end and not seen[j] and not shut[j]:
                seen[j] = 1
                todo.append(j)
    lamps = {}

    def mood(x, y, z):
        return next((m[6] for m in MOODS if m[0] <= x <= m[1] and m[2] <= y <= m[3] and m[4] <= z <= m[5]), ROOM)

    def hang(i, up, level=15):
        """A light over a spot, as high as asked where there is air."""
        for k in (*range(up, -1, -1), up + 1):
            j = i + k * NX * NZ
            if j < end and not full[j] and all(not shut[i + n * NX * NZ] for n in range(k)):
                break
        else:
            j = next((i + d for d in SIDES if 0 <= i + d < end and not full[i + d] and seen[i + d]), None)
            if j is None:
                return
        lamps[j] = max(lamps.get(j, 0), level)
        if light[j] < level:
            light[j] = level
            spread(light, shut, [j])

    count = {}
    for what in ('rooms', 'streets', 'walls inside', 'walls outside'):
        before = len(lamps)
        if what in ('rooms', 'streets'):
            spots = [i for i in floor if (day[i] < 10) == (what == 'rooms') and (what == 'rooms' or not soil[i - NX * NZ])]
        else:
            spots = [i for i in np.flatnonzero(np.frombuffer(bytes(seen), np.uint8)).tolist()
                     if (day[i] < 8) == (what == 'walls inside') and place(i)[1] > 0 and any(0 <= i + d < end and shut[i + d] for d in SIDES[:5])]
        among = set(spots)
        up, level = {'rooms': (1, 15), 'streets': (2, 15), 'walls inside': (0, 14), 'walls outside': (0, 13)}[what]
        # Along the rows, and each light a few steps ahead of the dark spot it is for: everything before it is lit already.
        ahead = [d + e * NX for d, e in ((3, 1), (2, 2), (1, 3), (3, 0), (0, 3), (2, 1), (1, 2), (2, 0), (0, 2), (1, 0), (0, 1))] if what in ('rooms', 'streets') else [
            d + e * NX + f * NX * NZ for d, e, f in ((3, 0, 3), (0, 3, 3), (4, 0, 0), (0, 4, 0), (0, 0, 4), (2, 0, 2), (0, 2, 2), (2, 0, 0), (0, 2, 0), (0, 0, 2))]
        for i in sorted(spots):
            x, y, z = place(i)
            want = mood(x, y, z) if what == 'rooms' else STREET if what == 'streets' else mood(x, y, z) - 3 if what == 'walls inside' else FACE if y < 24 else HIGH
            if light[i] >= want:
                continue
            hang(next((i + d for d in ahead if i + d in among and light[i + d] < want), i), up, level)
            if light[i] < want:
                hang(i, up, level)
        count[what] = '%d of %d spots' % (len(lamps) - before, len(spots))
    print(', '.join('%s %s' % c for c in count.items()), '=', len(lamps), 'lights')
    flat = []
    for i in sorted(lamps):
        x, y, z = place(i)
        flat += [x - SPAWN[0], y, z - SPAWN[1], lamps[i]]
    with open(LAMPS, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(flat, f, separators=(',', ':'))
        f.write('\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
