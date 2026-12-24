"""Writes docs/places.md: every place that stands in a copy, with its size and its idea. All of it is read from the drawings in structures/ and from the
classes of the copies, so it only has to be run again when something was drawn.

    python tools/places_doc.py
"""
import glob
import json
import os
import re

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
KINDS = os.path.join(HERE, 'src', 'main', 'java', 'com', 'civilcraft', 'world', 'copies', 'kinds', '*.java')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def copies():
    """By label: the name of each copy, what its class calls its places, which of them is the keeper's and the class itself."""
    out = {}
    for path in glob.glob(KINDS):
        text = read(path)
        line = re.search(r'super\(Letter\.(\w+), (\d+), "([^"]+)"', text)
        slip = re.search(r'super\("([\w.]+)", Letter\.\w+, "([^"]+)"', text)
        if line:
            label, name = 'Bottom' if line[1] == 'BOTTOM' else line[1] + line[2], line[3]
        elif slip:
            label, name = slip.groups()
        else:
            continue
        boss = re.search(r'String bossPlace\(\)\s*\{\s*return "(\w+)"', text)
        out[label] = {'name': name, 'titles': dict(re.findall(r'(?:site|sunk|stand)\("(\w+)",\s*"([^"]+)"', text)), 'boss': boss and boss[1], 'text': text}
    return out


def whose(specs, known):
    """The label of the copy that names the most of these drawings. The older ones are still filed under the number their copy had."""
    named = {label: sum('"%s"' % spec['name'] in copy['text'] for spec in specs) for label, copy in known.items()}
    best = max(named, key=named.get)
    return best if named[best] else None


def order(label):
    line = re.fullmatch(r'([A-G])(\d+)', label)
    return (line[1], int(line[2])) if line else ('Z', len(label))


def called(spec, copy):
    name = copy['titles'].get(spec['name']) or spec['name'].split('_', 1)[-1].replace('_', ' ').capitalize()
    return name + (", the keeper's place" if spec['name'] == copy['boss'] else '')


def main():
    known, filed, places, rest = copies(), {}, {}, {}
    for path in sorted(glob.glob(os.path.join(HERE, 'structures', '*.json'))):
        spec = json.loads(read(path))
        filed.setdefault(str(spec.get('copy') or ''), []).append(spec)
    for number, specs in filed.items():
        label = whose(specs, known) if number else None
        if label:
            places.setdefault(label, []).extend(specs)
        else:
            rest[number or 'the server world'] = len(specs)
    total = sum(map(len, places.values()))
    lines = ['# What stands in the copies', '',
             'Every place somebody can come across in a copy, with how large it is in blocks and what it is. There are %d of them in %d copies. '
             'Written by `tools/places_doc.py` from the drawings, so change those and not this.' % (total, len(places)), '']
    for label in sorted(places, key=order):
        copy = known[label]
        lines += ['## %s %s' % (label, copy['name']), '', '| Place | Size | What it is |', '|---|---|---|']
        for spec in places[label]:
            why = re.sub(r'^LORE: ', '', spec.get('note', '')).replace('|', '/')
            wide, high, deep = spec['size']
            lines.append('| %s | %d by %d, %d high | %s |' % (called(spec, copy), wide, deep, high, why[:1].upper() + why[1:]))
        lines.append('')
    with open(os.path.join(HERE, 'docs', 'places.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines).rstrip('\n') + '\n')
    print(total, 'places in', len(places), 'copies, and elsewhere', rest)


if __name__ == '__main__':
    main()
