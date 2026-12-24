"""Draws a part of a Capitol piece up close: python tools/capitol_look.py piece out.png x0 x1 y0 y1 z0 z1 [scale] [turns], the box in the city's frame.
With the name city it draws every piece of the site together."""

import json
import os
import re
import sys

from capitol_plan import OUT, ROOT, SPAWN
from craft import _turned, grid_of, view


def pieces(name):
    if name != 'city':
        return [name]
    with open(os.path.join(ROOT, 'src/main/java/com/civilcraft/world/capitol/CapitolSite.java'), encoding='utf-8') as f:
        return re.findall(r'"(capitol_[a-z_]+)"', f.read().split('PIECES = List.of(')[1].split(');')[0])


def cells(names, box):
    """Everything the pieces lay inside a box, later ones over earlier ones."""
    x0, x1, y0, y1, z0, z1 = box
    grid = {}
    for name in names:
        path = os.path.join(OUT, name + '.json')
        if not os.path.exists(path):
            print('not there yet:', name)
            continue
        with open(path, encoding='utf-8') as f:
            spec = json.load(f)
        dx, dz, _ = spec['site']['place'][0]
        dx, dz, sink = dx + SPAWN[0], dz + SPAWN[1], spec['site'].get('sink', 0)
        for (x, y, z), b in grid_of(spec).items():
            if x0 <= x + dx <= x1 and y0 <= y - sink <= y1 and z0 <= z + dz <= z1:
                at = (x + dx - x0, y - sink - y0, z + dz - z0)
                if b.split('[')[0] in ('air', 'minecraft:air'):
                    grid.pop(at, None)
                else:
                    grid[at] = b if ':' in b else 'minecraft:' + b
    return grid


def main():
    name, out, box = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3:9]]
    scale, turns = int(sys.argv[9]) if len(sys.argv) > 9 else 12, int(sys.argv[10]) if len(sys.argv) > 10 else 0
    grid = cells(pieces(name), box)
    x0, x1, y0, y1, z0, z1 = box
    sx, sz = x1 - x0 + 1, z1 - z0 + 1
    if name == 'city' and y0 <= 0:
        for x in range(sx):
            for z in range(sz):
                if (x + x0) ** 2 + (z + z0 - SPAWN[1]) ** 2 < 150 ** 2:
                    grid.setdefault((x, -y0, z), 'minecraft:grass_block')
    for _ in range(turns % 4):
        grid, sx, sz = _turned(grid, sx, sz)
    im = view(grid, (sx, y1 - y0 + 1, sz), scale)
    im.crop(im.convert('L').point(lambda v: 255 if v != 173 else 0).getbbox() or (0, 0, im.width, im.height)).save(out)


if __name__ == '__main__':
    main()
