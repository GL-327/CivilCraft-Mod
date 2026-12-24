"""The parts the inventory pictures of held things are put together from, drawn by hand on Minecraft's own 16x16 grid.

A shape is a line of rows. "2: 6H5 5H6 6H5+12S2" starts at row 2 and has five H from column 6, then six from column 5, then five from
column 6 with two S from column 12. The letters say what a pixel is made of and icons.py gives each its tones:

    H head or blade    G guard, collar and fittings    S shaft or grip    J the jewel, light or other accent
    L string or line, always one pixel and never outlined

Outlines belong to the shape, as in vanilla: whatever touches the outside becomes one. MIRROR shapes give one half and are folded over
the line from bottom left to top right. Things on the slant can also be told by how far they reach along (u) and across (v) it.
"""

import re

N = 16


def rows(text, mirror=False):
    """{(x, y): letter} for a shape."""
    start, body = text.split(':')
    out = {}
    for y, row in enumerate(body.split(), int(start)):
        if row == '-':
            continue
        for part in row.split('+'):
            x = int(re.match(r'\d+', part).group())
            for letter, count in re.findall(r'([A-Z])(\d*)', part):
                for _ in range(int(count or 1)):
                    if 0 <= x < N and 0 <= y < N:
                        out[x, y] = letter
                    x += 1
    if mirror:
        out.update({(15 - y, 15 - x): letter for (x, y), letter in list(out.items()) if (15 - y, 15 - x) not in out})
    return out


def along(letter, spans, shift=0):
    """Pixels by their place on the slant: spans is [(least |v|, most |v|, least u, most u)], u from 0 at bottom left to 30."""
    out = {}
    for y in range(N):
        for x in range(N):
            u, v = x + 15 - y, x - (15 - y) - shift
            if any(a <= abs(v) <= b and lo <= u <= hi for a, b, lo, hi in spans):
                out[x, y] = letter
    return out


def over(*parts):
    out = {}
    for part in parts:
        out.update(part)
    return out


def shaft(top, foot=13, letter='S', cap=True):
    """The stick of a vanilla tool: three wide, up to row `top`."""
    out = {(x, y): letter for y in range(top, foot + 1) for x in range(15 - y, 18 - y) if x < N}
    if cap:
        out.update({(2, 14): letter, (3, 14): letter})
    return out


POLE = along('S', [(0, 1, 1, 22)])          # a spear's shaft, corner to corner
GRIP = along('S', [(0, 1, 4, 10)])

BLADES = {
    'straight': rows('0: 13H3 12H4 11H5 10H5 9H5 8H5 7H5 6H5 5H5 4H5 4H4'),
    'broad': rows('0: 13H3 11H5 10H6 9H7 8H7 7H7 6H7 5H7 4H7 4H5 4H4'),
    'thin': rows('0: 14H2 13H3 12H3 11H3 10H3 9H3 8H3 7H3 6H3 5H3 4H3'),
    'sabre': rows('0: 11H3 12H3 12H4 12H4 11H5 10H5 9H5 7H6 6H6 5H5 4H4'),
    'cleaver': rows('0: 10H3 9H5 8H7 7H9 6H9 5H9 5H8 5H7 5H6 5H4 4H3'),
    'jagged': rows('0: 13H3 11H5 10H6 10H5 8H7 7H7 7H5 5H7 4H7 4H5 4H4'),
    'shard': rows('0: 12H2 11H4 9H7 8H8 7H8 7H7 6H7 6H6 5H6 5H4 4H3'),
    'leaf': rows('0: 13H3 11H5 10H6 9H6 8H7 8H6 7H6 7H4 6H4 5H4 4H4'),
    'fork': rows('0: 12H3 11H3 10H3+14H2 9H3+13H3 8H3+12H3 7H7 7H6 6H6 5H5 5H4 4H3'),
    'hook': rows('0: 9H4 10H5 12H4 12H4 11H4 10H4 9H4 8H4 6H5 5H4 4H3'),
    'wave': rows('0: 13H3 12H4 12H3 10H5 9H5 9H4 7H5 6H5 6H4 4H5 4H4'),
    'saw': rows('0: 13H3 12H4 11H5 10H6 9H5 8H6 7H5 6H6 5H5 4H5 4H4'),
    'inlaid': rows('0: 13H3 12H4 11H2JH2 10H2JH2 9H2JH2 8H2JH2 7H2JH2 6H2JH2 5H5 4H5 4H4'),
}
SHORT = {
    'straight': rows('3: 11H3 10H4 9H4 8H4 7H4 6H4 5H4'),
    'wide': rows('2: 12H2 10H4 9H5 8H6 7H6 6H6 5H5 5H4'),
    'curved': rows('2: 9H3 10H3 10H4 9H5 8H5 7H5 5H5 5H4'),
    'fang': rows('1: 13H2 12H3 10H4 9H4 8H5 7H5 6H5 5H5'),
    'twin': rows('2: 11H2 10H3 9H2+13H2 8H3+11H3 7H6 6H5 6H4 5H4'),
    'jagged': rows('2: 12H2 10H4 10H4 8H5 8H4 6H5 6H4 5H4'),
    'needle': rows('0: 14H2 13H3 12H3 11H3 10H3 9H3 8H3 7H3 6H3 5H3'),
}
HILTS = {
    'cross': over(GRIP, along('G', [(0, 7, 10, 12)]), rows('13: 0G3 0G3 0G3')),
    'swept': over(GRIP, along('G', [(0, 2, 10, 12), (3, 4, 11, 13), (5, 6, 12, 14), (7, 8, 14, 16)]), rows('13: 0G2 0G3 1G2')),
    'horned': over(GRIP, along('G', [(0, 2, 10, 12), (3, 4, 9, 11), (5, 6, 8, 10), (7, 8, 6, 8)]), rows('13: 0G2 0G3 1G2')),
    'disc': over(GRIP, along('G', [(0, 2, 9, 13), (3, 4, 10, 12)]), rows('13: 0G3 0G3 0G3')),
    'jewel': over(GRIP, along('G', [(0, 6, 10, 12)]), rows('13: 0G3 0G3 0G3'), rows('8: 5J2 4J4 4J4 5J2')),
    'basket': over(GRIP, along('G', [(0, 4, 10, 12)]), rows('11: 8G2 8G2 7G3 0G3+5G4 0G7')),
    'plain': over(along('S', [(0, 1, 2, 9)]), along('G', [(0, 2, 10, 11)]), rows('14: 0S2 0S2')),
    'long': over(along('S', [(0, 1, 2, 13)]), along('G', [(0, 5, 13, 15)]), rows('13: 0G3 0G3 0G3')),
}
KNIFE = {
    'cross': over(along('S', [(0, 1, 3, 9)]), along('G', [(0, 5, 10, 12)]), rows('13: 0G2 0G3 1G2')),
    'ring': over(along('S', [(0, 1, 5, 10)]), along('G', [(0, 2, 10, 11)]), rows('11: 1G3 0G2+3G2 0G+4G 0G2+3G2 1G3')),
    'plain': over(along('S', [(0, 1, 2, 10)]), along('G', [(0, 2, 10, 11)]), rows('14: 0S2 0S2')),
}
PICKS = {
    'classic': rows('2: 6H5 5H8 6H7 10H4', True),
    'crescent': rows('1: 6H4 4H8 3H10 3H3+9H4 3H+10H4', True),
    'spiked': rows('1: 3H3 4H7 5H8 9H4 10H3', True),
    'heavy': rows('1: 4H6 3H9 3H10 4H9 10H4', True),
    'mattock': rows('1: 3H3 3H9 3H10 3H3+9H4 10H4', True),
    'forked': rows('1: 2H4 4H7 2H11 4H3+9H4 10H4', True),
    'hammer': over(rows('1: 6H4 5H6 5H8 6H7 9H4 10H3+13H2 12H3 12H3 12H3 13H1')),
}
AXES = {
    'classic': rows('1: 9H2 8H4 7H5 6H7 6H8 7H7 9H5 11H2'),
    'bearded': rows('0: 8H3 7H5 6H6 5H7 4H8 3H8 3H4+9H3 3H4 4H2'),
    'broad': rows('0: 7H3 6H5 5H7 4H8 3H9 3H8 3H5+9H2 4H3'),
    'straight': rows('0: 8H2 7H4 6H6 5H7 4H8 3H8 4H4+9H3 5H2'),
    'hatchet': rows('2: 8H3 7H4 6H6 6H6 7H5'),
    'double': rows('0: 7H3 6H4 5H6 4H8 3H9 3H5 3H4 4H2', True),
    'twin': rows('1: 7H3 6H5 5H7 5H7 6H5 7H2', True),
    'halberd': over(rows('0: 14H2 13H3 12H3'), rows('2: 8H3 6H6 5H8 4H8 4H5+9H4 4H4+11H3 5H2')),
    'saw': rows('0: 8H2 6H2H5 6H8 4H10 5H10 4H10 5H9 5H8+13H 6H7 7H2+10H2'),
    'crystal': rows('0: 9H2 7H5 5H8 4H9 5H8 4H7 4H5+9H3 5H3 5H2'),
}
SHOVELS = {
    'round': rows('2: 11H3 10H5 9H6 8H7 8H6 9H4'),
    'pointed': rows('1: 13H2 11H4 10H5 9H6 8H6 8H5 9H3'),
    'square': along('H', [(0, 3, 17, 26)], 1),
    'narrow': along('H', [(0, 2, 16, 26)], 1),
    'fork': rows('0: 12H2 11H3+14H2 10H3+13H3 9H3+12H3 8H3+11H3 8H7 8H5 9H3'),
    'ladle': rows('1: 11H3 9H6 8H8 8H8 8H7 8H6 9H4'),
}
HOES = {
    'classic': rows('2: 6H3 6H5 7H7 9H5 10H4'),
    'wide': rows('1: 5H3 4H6 4H9 5H9 9H5 10H4'),
    'scythe': rows('1: 6H6 4H9 3H11 2H5+10H4 2H3+11H3 1H3 1H2'),
    'sickle': rows('0: 7H4 5H7 4H4+10H3 4H3+11H3 4H3+11H3 5H3 5H2'),
    'rake': rows('1: 4H2 4H3+8H2 4H9 5H9 9H5 8H2+11H3 7H2'),
    'angled': rows('1: 5H4 5H4 5H9 6H8 10H4'),
}
SPEARS = {
    'leaf': rows('0: 13H3 11H5 10H6 9H7 9H6 9H5 9H4 8H4'),
    'broad': rows('0: 13H3 10H6 8H8 8H8 9H6 9H6 9H5 9H3+13H'),
    'trident': rows('0: 10H2 9H3+13H3 9H3+12H4 8H3+11H4 8H3+10H4 8H8 8H7 8H5+14H 8H3'),
    'barbed': rows('0: 13H3 12H4 10H6 11H4 9H5 8H5 9H4 8H3'),
    'pike': rows('0: 14H2 13H3 12H3 11H3 10H3 9H3 7H5 7H4 8H2'),
    'glaive': rows('0: 11H3 11H4 12H4 12H4 11H4 10H4 8H5 8H4'),
    'lance': over(along('H', [(0, 1, 23, 30), (0, 2, 16, 24), (0, 3, 10, 16)]), along('G', [(0, 5, 8, 10)])),
}
MACES = {
    'flanged': rows('1: 9H2 8H4+13H2 7H8 6H9 6H8 7H8 8H8 8H7 8H3+12H2'),
    'ball': rows('1: 9H5 8H7 7H8 7H8 7H8 7H8 8H6 9H4'),
    'spiked': rows('0: 11H1 7H2+10H3+14H 7H8 8H7 6H10 8H7 7H8 7H2+10H3+14H 11H1'),
    'hammer': rows('0: 7H3 6H5 5H7 6H8 7H8 8H8 9H7 10H5 11H3'),
    'maul': rows('0: 8H3 6H7 5H9 5H10 6H10 7H9 7H9 8H7 10H4'),
    'block': rows('1: 8H4 7H7 6H9 6H9 6H9 7H8 8H7 9H5'),
    'gavel': rows('1: 6H3 5H5 5H7 6H8 7H8 8H8 9H7 10H5 12H3'),
}
BOWS = {
    'plain': rows('1: 11S4 8S8 6S6+13S3 5S4 4S4 3S4 3S3 2S3 2S3 1S3 1S3 1S3 1S3 1S2'),
    'recurve': rows('0: 13S2 9S7 7S5+12S3 6S4 5S3 4S3 3S4 3S3 2S4 2S3 2S3 1S3 1S3 0S3 0S2'),
    'horned': rows('0: 14S2 9S3+13S3 7S8 6S4+10S3 5S4 3S5 4S3 3S3 2S3 1S4 2S3 1S3 1S3 0S3 0S2'),
    'grown': rows('0: 10S2+13S2 8S8 7S4+12S3 4S2+7S3 5S5 4S4 3S4 3S3 2S3 1S4 1S3 1S3 1S3 0S4 0S2'),
    'winged': rows('0: 8S3+13S3 7S9 5S6+13S2 4S5 3S5 3S4 2S5 2S3 1S4 1S3 0S4 1S3 1S3 1S3 1S2'),
}
WHEELS = rows('0: 13G3 13GJG 13G3 - - - - - - - - - 0G3 0GJG 0G3')
STAFFS = {
    'orb': over(rows('0: 9G2+14G2 8G2+13G2 8G3+12G3 8G7 8G6 9G4'), rows('0: 10J4 9J6 9J6 9J6 10J4')),
    'crystal': over(rows('5: 8G5 8G4 8G2'), rows('0: 12J3 11J5 10J5 9J6 9J5 10J3')),
    'crescent': over(rows('0: 9H4 8H4 7H4 7H3 7H3 7H4+13H3 8H8 9H6'), rows('2: 11J2 10J4 10J4 11J2')),
    'star': rows('0: 11J1 11J1 10J3 7J9 8J7 9J5 8J3+12J3 8J2+13J2'),
    'ring': rows('0: 10H4 9H6 8H3+13H3 8H2+14H2 8H2+14H2 8H3+13H3 8H7 9H4'),
    'lantern': over(rows('0: 10G3 9G5 9G5 9G5 9G5 9G5 9G5 8G5'), rows('2: 10J3 10J3 10J3 10J3')),
    'flame': rows('0: 12J1 11J2 11J3 9J1J5 9J6 9J6 9J5 9J4'),
    'claw': over(rows('0: 7H2+12H2 7H2+13H2 7H3+12H4 8H3+12H3 8H6 9H4'), rows('1: 10J2 10J2 10J3')),
    'eye': over(rows('1: 9H5 7H9 7H9 7H9 8H7 9H4'), rows('2: 10J3 9J5 10J3')),
    'sprig': over(rows('4: 10S3 9S3 8S3'), rows('0: 12J3 9J2+12J4 8J4+12J3 8J4+12J3 9J2+13J3 12J3')),
    'block': rows('0: 9H4 8H6 8H7 8H7 8H7 9H5 9H4'),
    'cane': rows('0: 9S5 8S7 8S3+12S3 8S2+13S3 12S3 11S3 10S3'),
    'fan': rows('0: 8H2+11H2+14H2 7H3+10H3+13H3 7H8 8H7 9H6 9H5 9H4'),
    'plain': rows('2: 11H3 10H5 9H5 9H4'),
}
RODS = {
    'plain': along('S', [(0, 1, 2, 27)]),
    'whip': rows('0: 11S4 10S5 9S3 8S3 7S3 6S3 5S3 5S3 4S3 3S3 3S3 2S3 1S3 0S4 0S3 0S2'),
    'heavy': over(along('S', [(0, 1, 14, 27), (0, 2, 2, 14)])),
}
REELS = {
    'none': {},
    'small': rows('10: 6G3 6G3 6G3'),
    'round': rows('9: 7G3 6G5 6GGJGG 6G5 7G3'),
    'side': rows('10: 7G2 6G4 6G4 7G2'),
}
LURES = {
    'hook': rows('10: 14G 14G 12G+14G 12G3'),
    'ball': rows('10: 13J3 13J3 13J3'),
    'fish': rows('10: 13J3 12J4 13J3 12J1+14J1'),
    'drop': rows('10: 14J1 13J3 13J3 14J1'),
}
HELMETS = {
    'dome': rows('3: 5H6 4H8 3H10 3H10 3H3+10H3 3H2+11H2 3H2+11H2 3H2+11H2 4H1+11H1'),
    'closed': rows('2: 5H6 4H8 3H10 3H10 3H1J8H1 3H4J2H4 3H4J2H4 3H10 4H8 4H8 5H6'),
    'horned': rows('1: 1G2+13G2 1G2+13G2 1G3+5H6+12G3 2G2H8G2 3H10 3H10 3H3+10H3 3H2+11H2 3H2+11H2 3H2+11H2 4H1+11H1'),
    'crested': rows('0: 7J3 6J5 6J5 5H1J4H1 4H8 3H10 3H10 3H3+10H3 3H2+11H2 3H2+11H2 3H2+11H2 4H1+11H1'),
    'crown': rows('3: 3H2+7H2+11H2 3H2+7H2+11H2 3H3+6H4+10H3 3H10 3HHJHHHHJHH 3H10 4H8'),
    'hood': rows('2: 6H4 4H8 3H10 2H12 2H4+10H4 2H3+11H3 2H3+11H3 2H3+11H3 2H4+10H4 3H4+9H4 3H3+10H3'),
    'visor': rows('3: 5H6 4H8 3H10 3H10 2J12 2J12 3H3+10H3 3H2+11H2 4H1+11H1'),
    'mask': rows('2: 5H6 4H8 3H10 3H10 3H2J2H2J2H2 3H2J2H2J2H2 3H10 4H8 4H1G6H1 5H6 6H4'),
    'hat': rows('3: 5H6 5H6 4H8 4H8 4G8 1H14 0H16 2H12'),
    'bell': rows('1: 6G4 5G6 4H8 3H10 2H3J6H3 2H3J6H3 2H3J6H3 2H3J6H3 3H10 2G12 2G12 3G10'),
}


# Trinkets: each its own small drawing. The model in the hand is cut from the same drawing (relief), so the two always agree.
_FEATHER = '0: 12H2 10H5 9H6 8H3JH3 7H3JH3 6H3JH3 5H3JH3 5H2JH3 4H2JH3 4HJH3 3JH3 2J2H 1J2 1J'
TRINKETS = {name: rows(text) for name, text in {
    'bastion_seal': '1: 5H6 4H8 3H10 3H3J4H3 3H3J4H3 3H3J4H3 3H10 4H8 5H6 4G3+9G3 4G2+10G2 3G3+10G3 3G+12G',
    'carabiner': '1: 5H6 4H8 3H10 3H3+10H3 3H3+10H3 3H3+10J3 3H3+10J3 3H3+10J3 3H3+10H3 3H3+10H3 3H10 4H8 5H6',
    'copper_band': '4: 5H6 3H10 2H4+10H4 2H3+11H3 2H4+10H4 3H3J4H3 3H3J4H3 5H6',
    'ember_locket': '0: 6L4 5L+10L 4L+11L 4L+11L 5L+10L 6G4 5H6 4H8 3H10 3H3J4H3 3H3J4H3 3H3J4H3 4H8 5H6 7H2',
    'gilded_signet': '2: 5H6 4HJ6H 4HJ6H 5H6 4H8 3H3+10H3 3H3+10H3 3H3+10H3 3H3+10H3 4H8 5H6',
    'gravewax_seal': '2: 6H4 4H8 3H10 2H11 2H4J4H4 2H3JH4JH3 2H3JH4JH3 2H4J4H3 2H11 3H10 4H7 7H3',
    'held_button': '3: 5H6 4H8 3H10 3H3GH2GH3 3H10 3H10 3H3GH2GH3 3H10 4H8 5H6',
    'held_rim': '3: 5H6 3H10 2H4+10H4 2H3+11J3 2H3+11J3 2H3+11H3 2H4+10H4 3H10 5H6',
    'kept_locket': '0: 6L4 5L+10L 4L+11L 5L+10L 6L+9L 4H3+9H3 3H10 3H10 3H3J4H3 3H3J4H3 4H8 5H6 6H4 7H2',
    'knuckle_ring': '3: 4J2+7J2+10J2 3H10 2H12 2H3+11H3 2H3+11H3 3H3+10H3 4H8 5H6',
    'plug_seal': '3: 4G8 3G10 3GH8G 3GH2J4H2G 3GH2J4H2G 3GH2J4H2G 3GH8G 3G10 4G8',
    'primal_crest_charm': '1: 3J2+11J2 3J3+10J3 4H8 3H10 3H10 3H3J4H3 3H4J2H4 4H3J2H3 4H8 5H6 6H4 7H2',
    'red_tape_spool': '2: 3G10 2G12 3G10 4H8 4H8 4H8 4H9 4H10 3G10H 2G12 3G10',
    'river_stone': '5: 6H6 4H9 3H4J2H5 2H5J3H4 2H12 2H11 3H9 5H5',
    'sapwood_locket': '0: 6L4 5L+10L 4L+11L 5L+10L 6L+9L 5G6 4G8 4H8 4H8 4H3J2H3 4H3J2H3 5H6 6H4 7H2',
    'second_shadow_charm': '1: 6H4 5H6 5H6 5HJH2JH 5H6 4H8 3H10 3H10 4H8 4H8 4H8 4H2+7H2+10H2 4H+7H2+11H',
    'tidal_locket': '0: 6L4 5L+10L 5L+10L 6L+9L 6G4 5H6 4H8 3H2JHJ2HJH2 2H3JHJ2HJH3 2H3JHJ2HJH3 2H12 3H10 5H2+9H2',
    'two_headed_coin': '2: 5H6 3H10 3H10 2H3J2H2J2H3 2H3J6H3 2H4J4H4 2H4J4H4 2H3J6H3 2H3J2H2J2H3 3H10 3H10 5H6',
    'underbed_coin_charm': '3: 5H6 4H8 3H10 3H4J2H4 3H4J2H4 3H4J2H4 3H3J4H3 3H10 4H8 5H6',
    'underbed_dust_mote': '3: 6H2+10H2 4H9 3H11 4H10 2H5J2H4 3H4J2H5 3H10 4H10 3H8 5H2+9H2',
    'underbed_marble_charm': '3: 3H4 2H6+9J4 2H6+8J6 2H6+8J6 3H4+8J6 9J4 5G4 4G6 4G6 4G6 5G4',
    'bone_toggle': '2: 11H3 10H4 9H5 8H5 7H2G2H2 6H2G2H2 5H2G2H 4H5 3H5 2H4 2H3',
    'cocoon_pin': '1: 11J2 10J2 5H5 4H8 3H9 3H2G5H2 3H9 3H2G5H2 4H8 4H7 5H5 6H3',
    'coolant_coil': '2: 3H10 2H12 2J2+12H2 3H10 2H12 2H2+12H2 3H10 2H12 2H2+12J2 3H10 4H8',
    'hold_wristband': '3: 5G6 3G10 2G3+11G3 2G3+11G3 2G3J6G3 3G2J6G2 4GJ6G 5G6',
    'hunters_band': '4: 5H6 3H10 2H4+10H4 2H3+11H3 2H4+10H4 3HJHJH2JHJH 3H10 5H6',
    'iron_knuckle': '4: 2H12 1H14 1H2+4H2+7H2+10H2+13H2 1H2+4H2+7H2+10H2+13H2 1H14 2H12 3G10 4G8',
    'notary_ring': '1: 5J6 5J6 6G4 5H6 4H8 3H3+10H3 3H3+10H3 3H3+10H3 3H3+10H3 4H8 5H6',
    'spare_rope': '2: 5H6 3H2JH2JH2JH 2H2JH2JH2JH3 2H4+10H4 2HJH+11HJH 2H3+11H3 2HJH2+10HJH2 2H3JH2JH2JH2 3HJH2JH2JH2 5H6+11H2 10H4',
    'spare_wick': '1: 7J2 7J2 7H2 6H4 5H6 4H8 4H8 4G8 4G8 4H8 5H6 5H2+9H2 4H2+10H2',
    'stirrup_charm': '1: 6G4 6G4 5H6 4H8 3H4+9H4 3H3+10H3 2H3+11H3 2H3+11H3 2H3+11H3 1H14 1J14 1H14',
    'survey_chain': '1: 10H4 9H6 9H2+13H2 8G2H5 7G3H3 6G4 5G5 4H3G2 2H5G 1H2+5H2 1H6 2H4',
    'tether_line': '1: 10G4 9G2+13G2 9G2+13G2 10G4 9H3 8H3 7H3 6H3 5H3 4H3 3H3+8H2 3H2+8H2 3H3+7H2 4H5',
    'underbed_pair_charm': '2: 3H4+9J4 3G4+9G4 3H4+9J4 3H4+9J4 3H4+9J4 3H5+9J5 3H6+9J6 4H5+10J5',
    'wayfarer_charm': '1: 7H2 7H2 6H4 5H6 4H8 1H5J4H5 1H5J4H5 4H8 5H6 6H4 7H2 7H2',
    'weight_of_two': '1: 6G4 5G6 5G2+9G2 5G2+9G2 5H6 4H8 3H10 2H12 2H3J2H2J2H3 2H3J2H2J2H3 2H12 3H10',
    'whittled_charm': '3: 4H4 3H6 2J2HGH3 3H6+11H2 4H10 4H10 4H10 5H8 6H6 7J+10J 7J+10J',
    'wrack_line': '1: 8H3 7H4+12H2 8H3+11H3 6H2+9H4 5H3+9H3 6H6 7H4+12H2 5H2+8H6 4H3+8H3 5H6 7H4 7H3 8H2',
    'wyrmscale_amulet': '0: 6L4 5L+10L 6L+9L 6G4 5H6 4H8 3H3JH2JH3 3H10 3H2JH4JH2 4H8 4H3J2H3 5H6 6H4 7H2',
    'bobber_charm': '1: 7G2 7G2 7G2 6H4 5H6 4H8 4H8 4J8 4J8 5J6 6J4 7G2 7G2',
    'coin_clip': '1: 5G6 4H8 3H10 4H8 3H10 4H8 3H10 4H8 3H10 4H8 5G6',
    'gauge_glass': '1: 5G6 4G8 5H6 5H6 5H6 5H6 5J6 5J6 5J6 5J6 4G8 5G6',
    'harbour_rope': '1: 11J+13J 11H4 10H4 9HJH2 8H2JH 7HJH2 6H2JH 5HJH2 4H2JH 3HJH2 2H4 1H3 1J+3J',
    'lost_property_tag': '0: 8L2 7L+10L 7L+10L 6H4 5H6 4H3G2H3 4H8 4HJ6H 4H8 4HJ5H2 4H8 4HJ6H 4H8 4H8',
    'plot_marker': '1: 4H3 4H3J6 4H3J7 4H3J8 4H3J7 4H3J6 4H3 4H3 4H3 4H3 4H3 4H3 5H',
    'plumb_line': '0: 8L 8L 8L 8L 7G3 5H7 5H7 5H7 6H5 6H5 7H3 7H3 8H 8H',
    'rib_splint': '1: 11H3 10H4 9H5 8H5 7G5 6G5 6H5 5H5 4G5 3G5 3H4 2H4 2H3',
    'site_badge': '1: 6G4 6G4 3H10 3H10 3HJ4H5 3HJ4HG3H 3HJ4H5 3HJ4HG3H 3H10 3HG8H 3H10 3H10',
    'underbed_blown_bulb': '1: 6H4 5H6 4H8 4H8 4H3J2H3 4H3J2H3 5HJ4H 6H4 6G4 6G4 6G4 7G2',
    'underbed_button_charm': '3: 4J3+8J2+11J 3J10 2G12 2H12 2H12 2H3J2H2J2H3 2H12 2H12 3H10',
    'whetstone_charm': '4: 6H8 4H10 2H12 2G12 2H12 2H11 2H10 2H8',
    'ash_veil': '2: 3G10 2H12 2H12 2H12 3H10 3H10 3H10 3H4H6 4H8 4H3+8H4 4H2+9H2',
    'crew_tag': '1: 7L2 6L+9L 6L+9L 4H8 3H10 3HG8H 3H10 3HJ3H6 3HJ3HG4H 3HJ3H6 3H10 4H8',
    'ember_heart_charm': '3: 3H4+9H4 2H6+8H6 2H12 2H3J6H3 2H4J4H4 3H4J2H4 4H8 5H6 6H4 7H2',
    'heat_ward': '1: 4H8 3H10 3H4J2H4 3H4J2H4 3H3J3H4 3H3J4H3 3H3J4H3 3H4J2H4 3H10 4H8 5H6 7H2',
    'kind_note': '3: 2H12 2H12 2H3J2H2J2H3 2H3J6H3 2H4J4H4 2H5J2H5 2H12 2H12 2H12',
    'last_match': '1: 11J3 10J4 10J4 9HJ2 8H3 7H3 6H3 5H3 4H3 3H3 2H3 2H2',
    'patient_band': '4: 4H8 2H12 1H4+11H4 1H3+12H3 1H4+11H4 2H3J6H3 3H2J6H2 5H6',
    'priority_ticket': '4: 1H14 1H3GH10 2H2GHJ6H 2H2GH9 1H3GHJ4H5 1H3GH10 1H14',
    'strata_stylus': '1: 12H2 11H3 10H4 9H4 8J4 7J4 6H4 5H4 4G4 3G3 2G3 1G2 1G',
    'tide_table': '2: 3H10 2H12 2HG10H 2H12 2H2J2H4J2H2 2HJH2JH2JH2JH 2H5J2H5 2H12 2HG10H 2H12 3H10',
    'apex_tooth_charm': '0: 5L+10L 5L+10L 6L+9L 4G8 4G8 4H8 4H8 5H7 5H6 6H5 6H4 7H3 8H2 9H',
    'dropped_primary': _FEATHER,
    'feral_tooth': '2: 3G6 3H7 3H8 4H8 5H7 6H7 8H5 9H4 10H3 11H2 12H',
    'grudge_fang': '2: 2G12 2G12 2H5+9H5 2H5+9H5 3H4+9H4 3H4+9H4 4H2+10H2 4H2+10H2 4H+11H',
    'gull_feather': _FEATHER,
    'knucklebone': '3: 3H4+9H4 2H5+9H5 2H12 3H10 4H8 4H8 3H10 2H12 2H5+9H5 3H4+9H4',
    'plumb_nail': '1: 9H5 9H5 10H4 9H3 8H3 7H3 6H3 5H3 4H3 3H3 2H3 2H2',
    'razor_tusk': '1: 11H2 11H3 10H4 9H5 8H5 7H6 5H7 3H8 2H8 1H7 1G5 1G4',
}.items()}


def relief(m, shape, stuff):
    """Cuts a trinket out of the round: each drawn pixel is a unit, the middle stands further out than the rim and the jewel furthest.
    m is an empty model of models.py, stuff gives each letter its (material, whether it shines)."""
    def deep(x, y):
        letter = shape.get((x, y))
        if letter is None:
            return None
        rim = any((x + dx, y + dy) not in shape for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        return letter, {'L': 0.9, 'S': 1.2, 'G': 2.4, 'H': 2.4, 'J': 3.0}[letter] - (0.9 if rim and letter != 'L' else 0)
    left = {place: deep(*place) for place in shape}
    for y in range(N):
        for x in range(N):
            if (x, y) not in left:
                continue
            kind, x1, y1 = left[x, y], x, y
            while left.get((x1 + 1, y)) == kind:
                x1 += 1
            while all(left.get((i, y1 + 1)) == kind for i in range(x, x1 + 1)):
                y1 += 1
            for i in range(x, x1 + 1):
                for j in range(y, y1 + 1):
                    del left[i, j]
            stuffed, shines = stuff[kind[0]]
            # The front looks north, where the first column is on the right hand side.
            m.box(15 - x1, 15 - y1, 8 - kind[1] / 2, 16 - x, 16 - y, 8 + kind[1] / 2, stuffed, glow=shines)


def tool(head, top=3, foot=13):
    """A head over a vanilla stick."""
    return over(shaft(top, foot), head)


def shapes():
    """{kind: {name: pixels}}: every shape a kind can take, whole."""
    out = {}
    out['SWORD'] = {b + '_' + h: over(BLADES[b], HILTS[h]) for b in BLADES for h in HILTS}
    out['DAGGER'] = {b + '_' + h: over(SHORT[b], KNIFE[h]) for b in SHORT for h in KNIFE}
    out['PICKAXE'] = {n: tool(h) for n, h in PICKS.items()}
    out['TOOL_AXE'] = {n: tool(h) for n, h in AXES.items()}
    out['AXE'] = out['TOOL_AXE']
    out['SHOVEL'] = {n: tool(h, 7) for n, h in SHOVELS.items()}
    out['HOE'] = {n: tool(h, 4) for n, h in HOES.items()}
    out['SPEAR'] = {n: over(POLE, h) for n, h in SPEARS.items()}
    out['MACE'] = {n: over(along('S', [(0, 1, 1, 18)]), h) for n, h in MACES.items()}
    out['STAFF'] = {n: over(along('S', [(0, 1, 2, 19)]), h) for n, h in STAFFS.items()}
    string = {(x, y): 'L' for y in range(3, 14) for x in range(16) if x + y == 16}
    out['BOW'] = {n: over(string, h) for n, h in BOWS.items()}
    out['BOW'].update({n + '_wheels': over(string, h, WHEELS) for n, h in BOWS.items() if n in ('plain', 'recurve')})
    line = {(14, y): 'L' for y in range(2, 11)}
    out['FISHING_ROD'] = {'_'.join((r, e, l)): over(line, RODS[r], REELS[e], LURES[l]) for r in RODS for e in REELS for l in LURES}
    out['HELMET'] = dict(HELMETS)
    return out
