"""Walks the whole Capitol without the game: python tools/capitol_walk.py. Starts where players land and says which stations, doors and marks
nobody can reach, which rooms have no way in and where somebody could get stuck. With a piece's name it only speaks about that piece."""

import json
import os
import re
import sys

from capitol_look import pieces
from capitol_plan import OUT, SPAWN, STOPS, at
from walk import FULL, Walk

Y1 = 96


def lay(names):
    """The city laid in the game's order, the box of each piece and where its stations and marks are."""
    walk, boxes, marks = Walk(-156, 156, -14, Y1, -144, 170), {}, {}
    for i in range(walk.index(-156, 1, -144)):
        walk.grid[i] = FULL
    for name in names:
        path = os.path.join(OUT, name + '.json')
        if not os.path.exists(path):
            print('not there yet:', name)
            continue
        with open(path, encoding='utf-8') as f:
            spec = json.load(f)
        site = spec['site']
        dx, dz, _ = site['place'][0]
        dx, dz, dy = dx + SPAWN[0], dz + SPAWN[1], -site.get('sink', 0)
        walk.lay(spec, dx, dy, dz)
        sx, sy, sz = spec['size']
        boxes[name] = (dx, dy, dz, dx + sx - 1, dy + sy - 1, dz + sz - 1)
        for what in ('stations', 'markers'):
            for id, v in site.get(what, {}).items():
                marks[id] = (name, v[0] + dx, v[1] + dy, v[2] + dz)
    return walk, boxes, marks


def main():
    only = 'capitol_' + sys.argv[1].replace('capitol_', '') if len(sys.argv) > 1 else None
    walk, boxes, marks = lay(pieces('city'))
    start = walk.index(SPAWN[0], 1, SPAWN[1])
    if not walk.stands(start):
        print('nobody can stand where players land')
        return 1
    reach = walk.reach([start])
    print('%d spots can be reached' % len(reach))
    out = []

    def owner(part):
        """The building a spot belongs to: the smallest whose box it is in."""
        x, y, z = walk.place(part[len(part) // 2])
        inside = [((b[3] - b[0]) * (b[5] - b[2]), n) for n, b in boxes.items() if b[0] <= x <= b[3] and b[1] <= y <= b[4] and b[2] <= z <= b[5]]
        return min(inside)[1] if inside else 'the open'

    for id, (name, x, y, z) in sorted(marks.items()):
        if only in (None, name) and not re.search(r'ring_|aperture|coolant|cable', id) and not walk.near(reach, x, y, z):
            out.append('no way to %s in %s at %d %d %d' % (id, name, x, y, z))
    if only is None:
        for name, s in STOPS:
            x, y, z, _ = at(s)
            if not any(walk.index(round(x) + a, round(y) + b, round(z) + c) in reach for a in range(-6, 7) for c in range(-6, 7) for b in range(-3, 4)):
                out.append('no way to the platform of %s at %d %d %d' % (name, x, y, z))
    for part in walk.clumps(walk.stuck([start])):
        if only in (None, owner(part)):
            out.append('no way back from %d spots, %s, %s' % (len(part), walk.box(part), owner(part)))
    seen = set()
    for name, (x0, y0, z0, x1, y1, z1) in boxes.items():
        if 'ground' in name or only not in (None, name):
            continue
        for part in walk.lost(reach, (x0, max(y0, 0) + 1, z0, x1, min(y1, Y1 - 6), z1)):
            if only in (None, owner(part)) and not seen & set(part):
                seen.update(part)
                out.append('a room with no way in: %d spots, %s, %s' % (len(part), walk.box(part), owner(part)))
    for line in out:
        print(line)
    print('nothing is wrong' if not out else '%d things to look at' % len(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
