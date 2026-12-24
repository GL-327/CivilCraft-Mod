"""Draws the optional look pack: the game's own things, solid in the hand. Everything is painted here, nothing is taken from the game's
files and no picture of the game is replaced.

    python tools/look.py                 writes look/ (pack.mcmeta and assets/minecraft)
    python tools/look.py --only NAME     only the groups whose name contains NAME: tools, gear, items
    python tools/look.py --sheet DIR     also draws contact sheets to look at, ours beside the game's

look_kit.py is the shared half, look_tools.py the melee weapons and tools, look_gear.py bows, rods and buckets and look_items.py what
people carry and eat.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import look_kit as kit  # noqa: E402

GROUPS = ('tools', 'gear', 'items')


def meta():
    """The pack's own file, for the resource format of the game version in the jar."""
    version = json.loads(kit.jar().read('version.json'))['pack_version']
    major, minor = version['resource_major'], version['resource_minor']
    form = [major, minor] if minor else major
    os.makedirs(kit.PACK, exist_ok=True)
    with open(os.path.join(kit.PACK, 'pack.mcmeta'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'pack': {'description': "CivilCraft look: the game's own things, solid in the hand", 'min_format': form, 'max_format': form}}, f, indent=2)
        f.write('\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--only')
    parser.add_argument('--part', help='within a group, only the kinds whose name contains this')
    parser.add_argument('--sheet', metavar='DIR')
    args = parser.parse_args()
    meta()
    if args.sheet:
        os.makedirs(args.sheet, exist_ok=True)
    for group in GROUPS:
        if args.only and args.only not in group:
            continue
        try:
            module = __import__('look_' + group)
        except ModuleNotFoundError as e:
            if e.name != 'look_' + group:
                raise
            continue
        built = module.build(args.part)
        if args.sheet:
            sheets = getattr(module, 'sheets', None)
            if sheets:
                sheets(built, args.sheet)
            else:
                for kind, pairs in built.items():
                    hold = {'spear': kit.VANILLA_SPEAR}.get(kind)
                    flats = [f + '_in_hand' if kind == 'spear' else f for _, f in pairs]
                    kit.model_sheet([m for m, _ in pairs], flats, os.path.join(args.sheet, kind + '.png'), vanilla_hold=hold,
                                    wide=52 if kind == 'spear' else 34)
        print('%s: %s' % (group, ', '.join('%s %d' % (k, len(v)) for k, v in built.items())))
    if not args.only and not args.part:
        stale = 0
        for folder, _, names in os.walk(kit.MC):
            for name in names:
                path = os.path.normpath(os.path.join(folder, name))
                if path not in kit.WRITTEN:
                    os.remove(path)
                    stale += 1
        print('%d files, %d old ones removed' % (len(kit.WRITTEN), stale))


if __name__ == '__main__':
    main()
