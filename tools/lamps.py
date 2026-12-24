"""Puts soft light into the dark corners of a drawing.

    python tools/lamps.py <log> [--write] [structure ...]

InsidesTest puts every structure down in the game, looks where somebody under its roofs would not find their way and says where a lamp would
help: `[insides] <structure> lamp <x> <y> <z>`. This reads those lines out of the log and adds a light nobody can see at each of them. It is
dimmer than a lantern, so a dark place stays a dark place. Without --write it only says how many."""

import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stands  # noqa: E402

LAMP = 'minecraft:light[level=11]'


def main():
    log, write, only = sys.argv[1], '--write' in sys.argv, [a for a in sys.argv[2:] if a != '--write']
    lamps = collections.defaultdict(set)
    for line in open(log, encoding='utf-8', errors='replace'):
        m = re.search(r'\[insides\] (\S+) lamp (-?\d+) (-?\d+) (-?\d+)', line)
        if m and (not only or m[1] in only):
            lamps[m[1]].add(tuple(int(v) for v in m.groups()[1:]))
    for name, spots in sorted(lamps.items()):
        path = os.path.join(stands.ROOT, 'structures', name + '.json')
        text = open(path, encoding='utf-8').read()
        drawing = stands.Drawing(json.loads(text))
        put = sum(drawing.free(*spot) and drawing.put(*spot, LAMP, None) for spot in sorted(spots))
        print(f'{name}: {put} of {len(spots)}')
        if write and put:
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(drawing.written(), f, **({'indent': 1} if text.startswith('{\n') else {'separators': (',', ':')}))
                f.write('\n')


if __name__ == '__main__':
    main()
