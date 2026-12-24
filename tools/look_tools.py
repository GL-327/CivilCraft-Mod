"""Swords, pickaxes, axes, shovels, hoes and spears of the look pack, in all seven materials.

One idea per material: wood is carved and lashed, stone is knapped and bound, copper is cast and riveted with a little verdigris,
iron is plain and well forged, gold is ornate with a set stone, diamond is grown in facets and netherite is thick and heavy. The
digits of a drawing are the metal from light to dark, a to h the handle and A to H the binding. See look_kit.relief.
"""

from look_kit import HANDHELD, SPEAR, Model, grain, item_definition, legend, lines, wound, RAMPS

MATERIALS = ('wooden', 'stone', 'copper', 'iron', 'golden', 'diamond', 'netherite')
# metal, handle, binding
SET = {
    'wooden': ('wooden', 'stick', 'cord'), 'stone': ('stone', 'stick', 'leather'), 'copper': ('copper', 'stick', 'leather'),
    'iron': ('iron', 'stick', 'leather'), 'golden': ('golden', 'stick', 'red'), 'diamond': ('diamond', 'stick', 'dark'),
    'netherite': ('netherite', 'char', 'dark'),
}
KEYS = {m: legend(*SET[m], R='f0553f', S='a91f22') for m in MATERIALS}


def bycol(art, columns, over=None):
    """A thickness drawing where every column has one thickness. over: characters that get their own."""
    over = over or {}
    return [''.join('.' if c == '.' else over.get(c, columns[i]) for i, c in enumerate(r)) for r in lines(art)]


def bevel(art, levels, solid='b'):
    """A thickness drawing that rises from the outline inwards. solid: the sides ('t', 'b') where the shape goes on."""
    rows = lines(art)
    w = max(len(r) for r in rows)
    rows = [r.ljust(w, '.') for r in rows]
    h = len(rows)
    far = {(x, y): 0 if rows[y][x] == '.' else 99 for y in range(h) for x in range(w)}

    def at(x, y):
        if y < 0:
            return 99 if 't' in solid and rows[0][min(w - 1, max(0, x))] != '.' and 0 <= x < w else 0
        if y >= h:
            return 99 if 'b' in solid and 0 <= x < w and rows[h - 1][x] != '.' else 0
        return far.get((x, y), 0)
    for _ in range(max(w, h)):
        for y in range(h):
            for x in range(w):
                if far[x, y]:
                    far[x, y] = 1 + min(at(x - 1, y), at(x + 1, y), at(x, y - 1), at(x, y + 1))
    return [''.join('.' if rows[y][x] == '.' else levels[min(len(levels), far[x, y]) - 1] for x in range(w)) for y in range(h)]


HAFT = ('bd', 'bd', 'ce', 'bd', 'cd', 'be', 'ce', 'bd', 'bd', 'ce', 'cf', 'bd', 'be', 'cd', 'bd', 'ce')
WRAP = ('AC', 'BD', 'CE')


def haft(m, key, top, low, wraps=(), thick='5'):
    """The handle: wood with a grain, two wide and two deep. wraps: pairs of (from, to) heights that are bound."""
    art = []
    for i in range(int(top - low)):
        y = top - i - 0.5
        art.append(WRAP[i % 3] if any(a <= y <= b for a, b in wraps) else HAFT[i % len(HAFT)])
    m.relief(art, thick, key, top=top)
    return m


# swords

BLADES = {
    'wooden': ('''
.23.
1234
1335
2134
1235
2245
1235
1336
2135
2235
1246
2135
2236
2346''', '3443'),
    'stone': ('''
..13..
.1235.
.1246.
.1346.
.12356
.12466
.1236.
21246.
21356.
.1246.
.12467
.2356.
.23567
.3467.''', None),
    'copper': ('''
..35..
.3015.
.3125.
320156
320256
320156
321256
320156
321256
.3026.
.3126.
.4126.
.42x6.
.4y36.''', '123321'),
    'iron': ('''
.35.
3015
3025
3015
3125
3025
3015
3125
3115
3025
3125
4126
4236
4236''', '1331'),
    'golden': ('''
..35..
.3015.
.3105.
.3015.
.3105.
.3015.
.3105.
.3015.
.3105.
.3015.
.3105.
.3215.
320156
431256''', '123321'),
    'diamond': ('''
..13..
.1035.
.0035.
.0145.
.0245.
100245
110345
.0135.
.0035.
.0245.
.0145.
100345
110246
.2346.''', '124421'),
    'netherite': ('''
...3..
..125.
.1235.
312456
312356
212456
312456
312356
212456
312356
312456
.1235.
323456
334567''', '135531'),
}
GUARDS = {    # drawing, thickness, the height of its top
    'wooden': ('''
...BACD...
bccDBECeef
...CADE...''', '''
...6666...
5556776555
...6666...''', 6),
    'stone': ('''
...BACD...
233DBEC556
.34CADE66.''', '''
...6666...
5566776655
.55666655.''', 6),
    'copper': ('''
...1234...
1223344556
12......56''', '''
...6666...
5566776655
55......55''', 5),
    'iron': ('''
12.1234.46
2344345567''', '''
66.7777.66
6655775566''', 5),
    'golden': ('''
12........35
023......457
.1234RS4567.
..23456566..''', '''
55........55
555......555
.5566886655.
..55666655..''', 7),
    'diamond': ('''
0..........4
.02......35.
..01233456..
...234456...''', '''
4..........4
.55......55.
..56777765..
...666666...''', 7),
    'netherite': ('''
.1223344556.
112334455667
23..3456..67''', '''
.6677777766.
667788887766
66..7777..66''', 5),
}
GRIPS = {
    'wooden': ('bd', 'AC', 'BD', 'cd'), 'stone': ('AC', 'BD', 'CE', 'AC', 'BD'), 'copper': ('BD', 'CE', '24', 'BD', 'CE'),
    'iron': ('AC', 'BD', 'CE', 'AC'), 'golden': ('13', 'DF', '24', 'DF'), 'diamond': ('AC', 'BD', 'CE', 'AC'),
    'netherite': ('bd', 'ce', 'BD', 'ce', 'bd'),
}
POMMELS = {
    'wooden': (('1235', '2346'), '6666'), 'stone': (('.23.', '1246'), '6666'), 'copper': (('1235', '.24.'), '5775'), 'iron': (('1235', '2347'), '5665'),
    'golden': (('0135', '2RS6', '.35.'), '5665'), 'diamond': (('.24.',), '5555'), 'netherite': (('123456', '.3456.'), '677776'),
}


def sword(material):
    m, key = Model(material + '_sword'), KEYS[material]
    art, columns = BLADES[material]
    m.relief(art, bycol(art, columns) if columns else bevel(art, '245'), key, top=19)
    guard, thick, top = GUARDS[material]
    m.relief(guard, thick, key, top=top)
    low = top - len(lines(guard))
    m.relief(GRIPS[material], '5', key, top=low)
    low -= len(GRIPS[material])
    art, columns = POMMELS[material]
    m.relief(art, bycol(art, columns, {'R': '7', 'S': '7'}), key, top=low)
    if material == 'copper':
        for x in (6.9, 9.1):
            m.stud(x, 4.5, 3.0, 'golden', 0.8, 1)
        m.stud(8, 6.3, 1.7, 'golden', 0.8, 1)
    elif material == 'diamond':
        m.gem(8, low - 1.9, 2.2, 2.6, 'diamond', tone=1)
        m.gem(8, 4.4, 1.7, 3.5, 'diamond', tone=0)
    elif material == 'netherite':
        for x in (3.5, 12.5):
            m.stud(x, 3.5, 3.0, 'golden', 0.9, 3)
    m.display = HANDHELD
    return m


# pickaxes

PICKS = {
    'wooden': ('''
..1122334455..
.112233445566.
1223.BACD.5667
23...DBEC...67
.....CADE.....''', '44455666655444'),
    'stone': ('''
...2..BC..4...
.20123DB34556.
21234ACDB56677
3.35..BE..57.7
4.....CD.....6''', '23455677655432'),
    'copper': ('''
....012334....
..0122334455..
.012.2345.566.
012..2x46..567
12...3y56...67
2....3456....7''', '23344777744332'),
    'iron': ('''
...01122334...
.012233445566.
0123.2345.5667
12...2346...67
2....3456....7
3............7''', '23344777744332'),
    'golden': ('''
......13......
...01123445...
.012233445566.
012.12RS56.567
1....2RS5....7
12...3456...67
.1..........6.''', '23334777743332'),
    'diamond': ('''
......02......
..0.012345.5..
.011223344556.
0122.1235.4566
13...2346...57
2....3457....6''', '23345777754332'),
    'netherite': ('''
..1122334455..
.112233445566.
1122.2345.5567
123..2346..567
23...3457...67
3....4567....7''', '34556888865543'),
}
BUTTS = {'wooden': '', 'stone': '', 'copper': '24', 'iron': '35', 'golden': '13', 'diamond': '13', 'netherite': '24'}


def handle(m, material, top, low=-1.0, wraps=((1, 4),)):
    """Haft, grip and a metal cap at the end where the material has one."""
    haft(m, KEYS[material], top, low, wraps)
    if BUTTS[material]:
        m.box(6.7, low - 0.4, 6.7, 9.3, low + 0.9, 9.3, SET[material][0], tone=3)


def pickaxe(material):
    m, key = Model(material + '_pickaxe'), KEYS[material]
    art, columns = PICKS[material]
    top = 16 if material != 'golden' else 17
    handle(m, material, 14.6)
    m.relief(art, bycol(art, columns, {'R': '8', 'S': '8'}), key, top=top)
    if material in ('iron', 'copper'):
        m.rod(top, top + 0.5, 1.4, grain(RAMPS['stick'], 1, material))      # the end of the haft, wedged in the eye
    if material in ('copper', 'netherite'):
        m.stud(8, 13.5 if material == 'copper' else 14.5, 3.2 if material == 'copper' else 3.8, 'golden', 1.0, 1 if material == 'copper' else 3)
    if material == 'diamond':
        m.gem(8, 13.6, 1.7, 3.4, 'diamond', tone=0)
    m.display = HANDHELD
    return m


# axes. The bit is on the left, the haft under columns 7 and 8.

AXES = {
    'wooden': ('''
..12........
.1223.BACD..
12233334455.
122334445556
.2234.BACD..
..24..DBEC..''', '345566666665'),
    'stone': ('''
...2........
..203.BACD..
.2012344DB5.
3112345CADE6
.2123446BC66
.3234.5DCE6.
...35.BACD..''', '234556777765'),
    'copper': ('''
01..........
012...1234..
.0122233456.
.01222334x56
.0123334y566
012...3456..
13..........''', '123445777765'),
    'iron': ('''
.02.........
01233423455.
011223334566
012233445567
0123..3456..
0124........
.135........
..4.........''', '123445777776'),
    'golden': ('''
.01.........
0012...13...
0123.2234.5.
0122334RS566
0123.34RS67.
012...3456..
0123........
.124........''', '122344777754'),
    'diamond': ('''
...1........
..023.0124..
.0012.1235..
00112223456.
011223345567
.0123.2346..
..135.3457..
...4........''', '234455777765'),
    'netherite': ('''
.112........
11223.3445..
112233334556
112233444566
122334445567
12233.4567..
2334........
.345........''', '134556888888'),
}


def axe(material):
    m, key = Model(material + '_axe'), KEYS[material]
    art, columns = AXES[material]
    handle(m, material, 15.6 if material in ('stone', 'wooden') else 14.6)
    m.relief(art, bycol(art, columns, {'R': '8', 'S': '8'}), key, x0=0, top=16)
    if material == 'iron':
        m.rod(15, 15.6, 1.4, grain(RAMPS['stick'], 1, 'axe'))
    if material == 'copper':
        for x in (6.6, 9.4):
            m.stud(x, 12.5, 3.3, 'golden', 0.9, 1)
    if material == 'netherite':
        m.stud(8, 12.5, 3.9, 'golden', 1.0, 3)
    m.display = HANDHELD
    return m


# shovels

SHOVELS = {
    'wooden': ('''
.1234.
112345
122335
121345
122345
112346
.2345.''', '233332', ('BACD', 'DBEC')),
    'stone': ('''
.2.3..
.1234.
201345
112356
212456
.22456
.3356.''', '244442', ('BACD', 'DBEC', 'CADE')),
    'copper': ('''
..12..
.0123.
011235
012335
012345
112346
.2345.''', '322223', ('1235', '2x46', '3y56')),
    'iron': ('''
..02..
.0123.
011235
012235
012335
112345
122346
223456''', '422224', ('1235', '2346')),
    'golden': ('''
..02..
.0123.
010235
001335
010235
001335
010245
.2345.''', '422224', ('0135', '1RS6', '2346')),
    'diamond': ('''
..02..
..03..
.0134.
.0135.
001345
012356
112456
.2346.''', '234432', ('1235', '2346')),
    'netherite': ('''
122345
112345
121346
112345
121346
112346
223456
.3456.''', '533335', ('1235', '2346', '3457')),
}


def shovel(material):
    m, key = Model(material + '_shovel'), KEYS[material]
    art, columns, socket = SHOVELS[material]
    low = 17 - len(lines(art))
    handle(m, material, low + 0.6)
    m.relief(art, bycol(art, columns), key, top=17)
    m.relief(socket, bycol('\n'.join(socket), '6666' if material != 'netherite' else '7777', {'R': '8', 'S': '8'}), key, top=low + 1)
    if material in ('iron', 'netherite'):
        m.box(5.0, low, 7.1, 6.6, low + 0.7, 8.9, SET[material][0], tone=1)       # where the foot goes
        m.box(9.4, low, 7.1, 11.0, low + 0.7, 8.9, SET[material][0], tone=3)
    if material == 'copper':
        m.stud(8, low + 1.7, 1.5, 'golden', 0.9, 1)
    if material == 'netherite':
        m.stud(8, low - 0.5, 3.3, 'golden', 1.0, 3)
    m.display = HANDHELD
    return m


# hoes: an arm to the left and a blade that is broad across it

HOES = {    # arm (from x 1, the haft under columns 6 and 7), its thickness, the blade seen from the front
    'wooden': ('''
.12233BACD
12334.DBEC
......CADE''', '4444466666', '''
12345
12235
21345
12346''', '3'),
    'stone': ('''
.2.233BACD
21233.DBEC
3.....CADE''', '4444466666', '''
.2345
12346
21356
.2246
..35.''', '3'),
    'copper': ('''
.012233456
0123.2x46.
.....3y56.''', '3334477776', '''
11234
01235
01235
01234
.012.''', '2'),
    'iron': ('''
.012234556
0123.3456.
.....3457.''', '3334477776', '''
12345
01235
01235
01235
00124''', '2'),
    'golden': ('''
......13..
.0123RS456
012.2RS56.
1....346..''', '3334477776', '''
.123.
01234
00125
01235
00125
.012.''', '2'),
    'diamond': ('''
......02..
.012212456
0113.1235.
.....2346.''', '3334477776', '''
12345
01245
00135
.0124
..02.''', '2'),
    'netherite': ('''
.112233456
112234456.
.....3457.''', '5555588886', '''
12345
11235
11235
12346
11235
22346''', '3'),
}


def hoe(material):
    m, key = Model(material + '_hoe'), KEYS[material]
    arm, columns, blade, thick = HOES[material]
    handle(m, material, 14.6)
    m.relief(arm, bycol(arm, columns, {'R': '8', 'S': '8'}), key, x0=1, top=17 if material in ('golden', 'diamond') else 16)
    m.relief(blade, thick, key, top=14.6, zc=1.7, plane='zy')
    if material == 'iron':
        m.rod(16, 16.5, 1.4, grain(RAMPS['stick'], 1, 'hoe'))
    if material == 'copper':
        m.stud(8, 14.5, 3.2, 'golden', 0.9, 1)
    if material == 'netherite':
        m.stud(8, 14.5, 3.9, 'golden', 1.0, 3)
    m.display = HANDHELD
    return m


# spears

POINTS = {
    'wooden': ('''
..13..
..24..
.1235.
.1246.
.2135.
112346
122356
.2346.
..35..''', '234432'),
    'stone': ('''
..2...
..14..
.2136.
.1246.
20246.
.21356
312466
213567
.3457.''', None),
    'copper': ('''
..25..
..04..
.3015.
.3025.
320156
320256
321256
.3126.
.4x36.
..y6..''', '123321'),
    'iron': ('''
...25...
...04...
..3015..
..3025..
.320156.
.320256.
32001567
32101567
43.24.67
...36...''', '11233211'),
    'golden': ('''
...24...
...03...
..3015..
..3105..
.320156.
.321056.
32001567
3.2RS5.7
.3.24.7.
...46...''', '11233211'),
    'diamond': ('''
...13...
...03...
..1024..
..0135..
.100245.
.110345.
..0135..
10024456
11023456
..2346..''', '12344321'),
    'netherite': ('''
...13...
..1235..
..1245..
.112356.
.212456.
11223456
12223456
22334567
.334567.
...46...''', '12355321'),
}


def spear(material):
    m, key = Model(material + '_spear'), KEYS[material]
    art, columns = POINTS[material]
    m.relief(art, bycol(art, columns, {'R': '6', 'S': '6'}) if columns else bevel(art, '245'), key, top=30.6)
    low = 30.6 - len(lines(art))
    haft(m, key, low + 0.6, -13.4, ((3.0, 11.5),))
    collar = ('BD', 'CE', 'AC') if material in ('wooden', 'stone') else ('13', '35')
    for i, row in enumerate(collar):
        m.rod(low - 0.2 - i, low + 0.7 - i, 2.7, SET[material][2] if material in ('wooden', 'stone') else SET[material][0], tone=1 + i)
    if material == 'netherite':
        m.box(3.6, low + 0.2, 7.1, 12.4, low + 1.2, 8.9, 'netherite', tone=2)      # lugs under the head
    for y in (2.4, 11.3):
        m.rod(y, y + 0.8, 2.6, SET[material][0] if material not in ('wooden', 'stone') else 'cord', tone=3)
    m.rod(-14.6, -12.8, 2.6, SET[material][0], tone=3)
    m.display = SPEAR
    return m


KINDS = {'sword': sword, 'pickaxe': pickaxe, 'axe': axe, 'shovel': shovel, 'hoe': hoe, 'spear': spear}


def build(only=None):
    """Every tool, written with its definition: {kind: [(model, name of the vanilla sprite)]} for the sheets."""
    out = {}
    for kind, make in KINDS.items():
        if only and only not in kind:
            continue
        for material in MATERIALS:
            m = make(material).write()
            item_definition(m.name, m.name)
            out.setdefault(kind, []).append((m, m.name))
    return out
