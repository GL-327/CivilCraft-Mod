"""Copy A9, Patchwork: a quilt that grew a land. Cream, rust red, teal and mustard in squares, with a thread you can follow."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a9')
c.world(sky=0xF2E4C6, fog=0xF4EAD2, clouds=0xFFF8E8, cloud_height=300, fog_end=300, sun_at=38, daylight=0.95, stars=0.0, sunlight=0xFFE7BC, light=0x3E352A,
        music='minecraft:music.game', particle='white_ash', chance=0.002)
c.biome('square_fields', grass=0xB9C97E, water=0x6FA8C8, sky=0xF2E4C6, fog=0xF4EAD2, particle='white_ash', chance=0.003, temp=0.7)
c.biome('folded_hills', grass=0xC9B88A, water=0x6A94B8, sky=0xEEDDC0, fog=0xF0E2C8, particle='white_ash', chance=0.002, temp=0.6)
c.biome('button_moor', grass=0xA8B890, water=0x5E9AA8, sky=0xE8E4D0, fog=0xEDEAD8, particle='cherry_leaves', chance=0.002, temp=0.6)
c.biome('bobbin_wood', grass=0x9CB080, water=0x5C8AA0, sky=0xE6DCC0, fog=0xE8DEC6, fog_end=170, particle='white_ash', chance=0.004, temp=0.5)

c.ground('flannel_patch', 'weave', 0xC4584A, accent=0x8A3A30, second=0xE8A090)
c.ground('denim_patch', 'weave', 0x3E5F8A, accent=0x28405E, second=0x6F8FB8)
c.ground('wadding', 'moss', 0xEDE6D6, accent=0xCFC6B0, second=0xFFFAF0)
c.ground('hem_thread', 'lines', 0xD9C9A0, accent=0x8A6A3A, second=0xEFE2BE)
c.ore('thimble_tin', 0xC8D0D8, 'clump', 'lump', 'ingot', host='wadding')
c.ore('selvage', 0xC9694B, 'vein', 'twins', 'rod', host='flannel_patch')
c.ore('buttonstone', 0x5FB0A8, 'eye', 'beads', 'disc', host='denim_patch')
c.ore('goldwork', 0xF0C040, 'wire', 'curl', 'coil', host='wadding')


def square():
    rows = []
    for y in range(14):
        row = ''
        for x in range(14):
            if x in (1, 12) or y in (1, 12):
                row += '4'
            elif x in (2, 11) or y in (2, 11):
                row += 'k' if (x + y) % 2 == 0 else '2'
            elif x + y in (13, 12, 14) and 3 <= x <= 10 and 3 <= y <= 10:
                row += '3'
            elif x < 7 and y < 7:
                row += '1'
            else:
                row += '2'
        rows.append(row)
    return ['', ''] + rows


c.icon('last_square', 0xE8DCC0, square(), k=0x7A3A2A)
c.food('tea_cake', 'cake', 0xE8C888, a=0xFFF4DC, b=0x8A5A3A, c=0xC9694B)
c.food('quilters_jam', 'jar', 0x8A2A5A, a=0xC04A80, b=0xE8A0C0, c=0xD8C898)

red = c.mat('ca09_red', 'cloth', 0xB8483A)
cream = c.mat('ca09_cream', 'cloth', 0xEADBB8)
teal = c.mat('ca09_teal', 'cloth', 0x3C8A86)
mustard = c.mat('ca09_mustard', 'cloth', 0xD8A83A)
steel = c.mat('ca09_steel', 'metal', 0xC4C8CE)
brass = c.mat('ca09_brass', 'metal', 0xC8A058)
silver = c.mat('ca09_silver', 'metal', 0xE4E8EC)
thread = c.mat('ca09_thread', 'satin', 0xA83A44)
dark = c.mat('ca09_dark', 'satin', 0x3A2A2A)
glow = c.mat('ca09_glow', 'energy', 0xFFE9A0)


@model('cutting_shears', grip=(8, 6), motion='rapier')
def cutting_shears(m):
    """Tailor's shears held open: two long blades crossing at a brass pivot and two red bows to hold. They cut the same way every time."""
    m.beam((8, 10, 8), (4.8, 31, 8), 2.6, 0.9, steel)
    m.beam((8, 10, 8), (11.2, 31, 8), 2.6, 1.5, silver)
    m.beam((8, 10, 8), (6.0, 4, 8), 1.4, 1.0, steel)
    m.beam((8, 10, 8), (10.0, 4, 8), 1.4, 1.0, silver)
    m.ring(5.2, 1.2, 2.8, 1.3, 1.3, red, segs=12)
    m.ring(10.8, 1.2, 2.8, 1.3, 1.3, red, segs=12)
    m.box(7.1, 9.2, 6.8, 8.9, 11, 9.2, brass)
    m.box(7.6, 11, 7.6, 8.4, 11.6, 8.4, glow, glow=True)


@model('darning_spear', grip=(8, 4), motion='polearm')
def darning_spear(m):
    """A darning needle the length of a spear, threaded, with the thread wound round the haft and left to trail."""
    haft(m, -12, 18, 1.6, 'wood_birch', thread, [(-10, -3), (6, 9)], cap=brass)
    m.rod(8, 18, 27, 1.0, steel)
    m.crystal(8, 27, 31.5, 0.8, steel, tip=0.1)
    m.ring(8, 22, 1.3, 0.5, 0.7, dark, segs=10)
    m.beam((8, 22, 8), (12.5, 18, 8), 0.6, 0.6, thread)
    m.beam((12.5, 18, 8), (10.5, 11, 8), 0.6, 0.6, thread)
    m.beam((10.5, 11, 8), (13.5, 3, 8), 0.6, 0.6, thread)


bow('pin_bow', steel, 'wood_birch', red, accent=cream, length=36, style='recurve', string='red_wool')


@model('thimble_maul', grip=(8, 0), motion='hammer')
def thimble_maul(m):
    """A silver thimble the size of a bucket on a short birch handle, dimpled all round and stopped with a red bobble."""
    haft(m, -8, 12, 1.8, 'wood_birch', thread, [(-7, -1)], cap=brass)
    m.cone(8, 11, 12.4, 6.6, 6.6, brass, steps=1, facets=10)
    m.cone(8, 12.4, 24, 6.0, 5.0, silver, steps=5, facets=10)
    m.cone(8, 24, 28, 5.0, 1.8, silver, steps=3, facets=10)
    for ring in range(3):
        y = 14.5 + ring * 3.4
        for k in range(8):
            a = math.radians(k * 45 + ring * 22)
            x, z = 8 + math.cos(a) * 5.6, 8 + math.sin(a) * 5.6
            m.box(x - 0.5, y, z - 0.5, x + 0.5, y + 1, z + 0.5, dark)
    m.cone(8, 28, 31, 1.6, 2.4, red, steps=2, facets=8)


@model('bobbin_staff', grip=(8, 2), motion='staff')
def bobbin_staff(m):
    """A bobbin on a staff: a spool of thread between two wooden flanges, the loose end running off down the shaft."""
    haft(m, -10, 14, 1.4, 'wood_birch', thread, [(-9, -5)], cap=brass)
    m.cone(8, 14, 15.2, 5.2, 5.2, 'wood_birch', steps=1, facets=10)
    m.cone(8, 15.2, 24, 3.4, 3.4, cream, steps=6, facets=10)
    m.cone(8, 18, 19, 3.7, 3.7, thread, steps=1, facets=10)
    m.cone(8, 22, 23, 3.7, 3.7, thread, steps=1, facets=10)
    m.cone(8, 24, 25.2, 5.2, 5.2, 'wood_birch', steps=1, facets=10)
    m.crystal(8, 25.2, 30, 1.0, brass, tip=0.2)
    m.box(7.6, 29, 7.6, 8.4, 30, 8.4, glow, glow=True)
    m.beam((11, 20, 8), (13, 8, 8), 0.5, 0.5, thread)


pickaxe('pinning_pick', steel, 'wood_birch', red, accent=brass, length=22, style='curved')
toolaxe('pinking_axe', silver, 'wood_birch', red, accent=cream, length=21, style='felling')
shovel('batting_scoop', cream, 'wood_birch', thread, length=24, style='square')
hoe('stitch_hoe', steel, 'wood_birch', red, length=24, style='sickle')
fishing_rod('sewing_rod', 'wood_birch', thread, brass, accent=glow, length=36, style='plain')


@model('silver_thimble', kind='block')
def silver_thimble(m):
    m.cone(8, 1, 2, 4.8, 4.8, brass, steps=1, facets=10)
    m.cone(8, 2, 8, 4.4, 3.8, silver, steps=3, facets=10)
    m.cone(8, 8, 11, 3.8, 1.4, silver, steps=3, facets=10)
    for k in range(6):
        a = math.radians(k * 60)
        x, z = 8 + math.cos(a) * 3.9, 8 + math.sin(a) * 3.9
        m.box(x - 0.4, 4, z - 0.4, x + 0.4, 5, z + 0.4, dark)


@model('safety_pin', kind='block')
def safety_pin(m):
    m.box(3, 3, 7.6, 13, 4, 8.4, steel)
    m.box(3, 8, 7.6, 12, 9, 8.4, steel)
    m.ring(3.2, 5.5, 2.8, 0.8, 0.8, steel, segs=10)
    m.box(12, 2.4, 7, 14, 9.6, 9, brass)
    m.box(12.4, 8, 7.2, 13.6, 9, 8.8, red)


@model('heirloom_square', kind='block')
def heirloom_square(m):
    m.box(2, 1, 2, 14, 2.4, 14, cream)
    m.box(3, 2.4, 3, 8, 3.2, 8, red)
    m.box(8, 2.4, 3, 13, 3.2, 8, teal)
    m.box(3, 2.4, 8, 8, 3.2, 13, mustard)
    m.box(8, 2.4, 8, 13, 3.2, 13, red)
    m.box(7.2, 3.2, 7.2, 8.8, 3.8, 8.8, glow, glow=True)


@model('tape_measure', kind='block')
def tape_measure(m):
    m.cone(8, 1, 6, 5.2, 5.2, mustard, steps=1, facets=12)
    m.cone(8, 6, 7, 3.6, 3.6, dark, steps=1, facets=12)
    m.box(7, 2, 9.6, 9, 4, 18, cream)
    m.box(7, 2.4, 14, 9, 3.6, 14.4, dark)
    m.box(7, 2.4, 11, 9, 3.6, 11.4, dark)
    m.box(6.6, 2, 18, 9.4, 4.4, 19, brass)


# The armour. The quilt cells are painted by a small function so every part has squares that carry on from the one next to it.

CELLS = [('R', 'r', 'Q'), ('C', 'c', 'K'), ('T', 't', 'U'), ('D', 'd', 'Y')]


def quilt(w, h, cell=4, ox=0, oy=0, order=(0, 1, 2, 3)):
    rows = []
    for y in range(h):
        row = ''
        for x in range(w):
            cx, cy = (x + ox) // cell, (y + oy) // cell
            lx, ly = (x + ox) % cell, (y + oy) % cell
            hi, base, lo = CELLS[order[(cx + 2 * cy + cy // 2) % 4]]
            if lx == cell - 1 or ly == cell - 1:
                row += 'S' if (lx + ly) % 2 == 0 else lo
            elif lx == 0 and ly == 0:
                row += hi
            else:
                row += base
        rows.append(row)
    return rows


@model('eiderdown_helmet', kind='worn', gui=ICON_VIEW)
def eiderdown_helmet(m):
    m.box(0.6, 9.6, 0.6, 15.4, 12, 15.4, red)
    for i in range(5):
        x = 1.0 + i * 2.8
        m.box(x, 8.6, 0.3, x + 2.4, 9.8, 1.2, teal if i % 2 else mustard)
        m.box(x, 8.6, 14.8, x + 2.4, 9.8, 15.7, teal if i % 2 else mustard)
    m.cone(8, 12, 17, 7.8, 6.2, cream, steps=3, facets=12)
    m.cone(8, 17, 22, 6.2, 2.4, teal, steps=4, facets=12)
    m.cone(8, 22, 23.4, 2.6, 3.3, mustard, steps=1, facets=10)
    m.cone(8, 23.4, 25, 3.3, 1.2, mustard, steps=2, facets=10)
    for side in (0.1, 14.5):
        m.box(side, 3.4, 3.4, side + 1.4, 10, 12.6, red)
        m.box(side, 1.8, 6, side + 1.4, 3.4, 10, cream)


@model('eiderdown_chestplate', kind='worn', gui=ICON_VIEW)
def eiderdown_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, cream)
    tints = [red, teal, mustard, red]
    for i in range(3):
        for j in range(4):
            m.box(4.3 + i * 2.5, 2.9 + j * 2.5, 4.9, 6.5 + i * 2.5, 5 + j * 2.5, 5.5, tints[(i + j * 2) % 4])
    for i in range(8):
        m.box(3.4 + i * 1.2, 12.2 - i * 1.2, 4.1, 6 + i * 1.2, 14.4 - i * 1.2, 5.2, thread if i % 2 else cream)
    m.box(2.8, 11.6, 4, 4.4, 14.4, 5.4, cream)
    m.box(11.8, 2.6, 4, 13.4, 5.2, 5.4, cream)
    for x0, x1 in ((0.2, 4.4), (11.6, 15.8)):
        m.box(x0, 9, 3.8, x1, 14.6, 12.2, teal)
        m.box(x0 - 0.2, 14, 3.6, x1 + 0.2, 15, 12.4, mustard)
        m.box(x0 + 1, 10, 3.4, x1 - 1, 13.6, 3.8, red)
    m.box(4, 6.2, 10.2, 12, 7.4, 11.2, thread)


icons('eiderdown', pieces=('leggings', 'boots'), main=red, trim=mustard, dark=teal, accent=cream, lit=glow, legs='full', boots='shoes')


@armor('eiderdown')
def eiderdown(s):
    """A quilted set: a tea cosy with a bobble for a helm, a coat of padded squares with a bedroll slung across it, bolster legs tied at the
    knee, slippers, and a quilt for a cape with a scalloped hem."""
    s.ramp('red', ['E4806A', 'B8483A', '8A3228', '5A1E18'], 'RrQq')
    s.ramp('cream', ['FFF4DC', 'EADBB8', 'C8B48E', '9A8660'], 'CcKk')
    s.ramp('teal', ['6FC4BC', '3C8A86', '27605E', '173E3E'], 'TtUu')
    s.ramp('gold', ['FFE08A', 'D8A83A', 'A67A22', '6A4A12'], 'DdYy')
    s.dot('S', 0x4A2A22)
    s.dot('L', 0xFFF0B0)

    h = s.head
    h.shade('red')
    h.map('f', quilt(8, 8, 4, 0, 0))
    h.map('r', quilt(8, 8, 4, 0, 0))
    h.map('l', quilt(8, 8, 4, 4, 0))
    h.map('b', quilt(8, 8, 4, 2, 2))
    h.map('t', quilt(8, 8, 4, 0, 4))
    # The bobble on top and the flaps that hang by the ears.
    s.hat.map('f', ['........'] * 8)
    s.hat.map('t', ['..DdDd..', '.DDddddY', 'DDddddYY', 'DdddddYY', 'DdddddYY', 'DdddddYY', '.DdddYY.', '..YYYY..'])
    for face in 'rl':
        s.hat.map(face, ['........', '........', '........', '..RRRR..', '..RrrQ..', '..RrrQ..', '..CccK..', '...KK...'])

    b = s.body
    b.shade('cream')
    roll = quilt(8, 12, 4, 0, 0)
    for y in range(12):
        row = list(roll[y])
        for x in range(8):
            if abs(y - (1.0 + x * 1.25)) <= 1.6:
                row[x] = ('C' if (x + y) % 3 == 0 else 'c') if abs(y - (1.0 + x * 1.25)) < 1.1 else 'K'
            if x == 0 and y in (0, 1, 2):
                row[x] = 'S' if y == 1 else 'K'
        roll[y] = ''.join(row)
    b.map('f', roll)
    b.map('b', quilt(8, 12, 4, 2, 0))
    for face in 'rl':
        b.map(face, quilt(4, 12, 4, 0, 0 if face == 'r' else 2))
    b.map('t', ['KcccccCK', 'cRrrrrRc', 'cRrrrrRc', 'KKKKKKKK'])
    a = s.arm
    a.shade('teal')
    for face in 'frbl':
        a.map(face, ['DdDY', 'DddY', 'RrrQ', 'RrrQ', 'TttU', 'TttU', 'DddY', 'DddY', 'CccK', 'CccK', 'SKSK', 'cccc'] if face in 'fb' else quilt(4, 12, 4, 0, 4))
    a.map('t', ['DDDD', 'DddY', 'DddY', 'YYYY'])
    w = s.waist
    w.shade('red')
    for face in 'fb':
        w.map(face, quilt(8, 6, 4, 0, 2), y=6)
    for face in 'rl':
        w.map(face, quilt(4, 6, 4, 0, 2), y=6)
    g = s.leg
    g.shade('cream')
    for face in 'frbl':
        g.map(face, quilt(4, 12, 4, 0, 0 if face in 'fr' else 4))
    for face in 'frbl':
        g.rect(face, 0, 5, 3, 5, 'S')
        g.rect(face, 0, 6, 3, 6, 'd')
    f = s.foot
    f.shade('red')
    for face in 'frbl':
        f.map(face, ['DdDd', 'RrrQ', 'RrrQ', 'CCcK', 'cKcK', 'KKKK'], y=6)
    f.map('f', ['DddY', 'RrrQ', 'CcCc', 'CCcK', 'cKcK', 'KKKK'], y=6)
    f.map('u', ['KKKK', 'KcKc', 'KcKc', 'KKKK'])

    # The quilt itself, hung from the shoulders: squares of every colour in the set and a hem that scallops.
    heights = [19, 20, 20, 20, 19, 19, 20, 20, 20, 19]
    copykit.armor_tool.WING_SHAPES['quilt'] = [''.join('#' if y < heights[x] else '.' for x in range(10)) for y in range(20)]
    wings(s, 'red', 'quilt', lining='cream', edge='gold')
    k = s.wing
    pattern = quilt(10, 20, 5, 0, 0, order=(2, 0, 3, 1))
    for y, row in enumerate(pattern):
        for x, ch in enumerate(row):
            if copykit.armor_tool.WING_SHAPES['quilt'][y][x] == '#':
                k.put('b', x, y, ch)
    for y in range(20):
        for x in range(10):
            if copykit.armor_tool.WING_SHAPES['quilt'][y][x] == '#' and (y % 5 == 4 and x % 2 == 0):
                k.put('f', 9 - x, y, 'K')


# Who is still out there.

@humanoid('patchwork_patchling')
def patchling(s):
    """A stuffed toy made of whatever was in the scrap bag: mismatched squares, button eyes, a stitched mouth and two long ears that flop."""
    s.ramp('cloth', ['FFF4DC', 'EADBB8', 'C8B48E', '9A8660'], 'CcKk')
    s.ramp('red', ['E4806A', 'B8483A', '8A3228', '5A1E18'], 'RrQq')
    s.ramp('teal', ['6FC4BC', '3C8A86', '27605E', '173E3E'], 'TtUu')
    s.ramp('gold', ['FFE08A', 'D8A83A', 'A67A22', '6A4A12'], 'DdYy')
    s.dot('S', 0x3A2A22)
    s.cover('cloth')
    s.body.rect('f', 0, 0, 3, 5, 'r').rect('f', 4, 3, 7, 8, 't').rect('f', 0, 9, 3, 11, 'd').vline('f', 3, 0, 11, 'S').hline('f', 5, 0, 7, 'S')
    s.arm.shade('cloth', tone=1)
    for face in 'frbl':
        s.arm.rect(face, 0, 3, 3, 7, 'r' if face in 'fb' else 't')
        s.arm.hline(face, 5, 0, 3, 'S')
    s.leg.shade('cloth', tone=2)
    s.leg.rect('f', 0, 5, 3, 11, 'd')
    s.head.shade('cloth')
    s.head.rect('f', 1, 3, 2, 4, 'S').rect('f', 5, 3, 6, 4, 'S').hline('f', 6, 2, 5, 'S').rect('f', 2, 7, 5, 7, 'S')
    s.head.rect('f', 0, 0, 3, 1, 'r')
    k = s.kit
    for x, tilt in ((-2.2, 14), (2.2, -14)):
        k.at(x, 8.2, -0.4, 1.8, 7.5, 0.9, 'EADBB8', rot=('z', tilt))
        k.at(x * 1.05, 8.4, 0.2, 0.8, 5.5, 0.4, 'B8483A', rot=('z', tilt))
    k.at(4.6, -0.6, 2.6, 1.4, 1.4, 0.5, 'D8A83A')


@humanoid('patchwork_pincushion')
def pincushion(s):
    """A wrist cushion that got up and walked: a fat red body stuck all over with pins, a worn tape for a belt and a face that has seen things."""
    s.ramp('red', ['E4806A', 'B8483A', '8A3228', '5A1E18'], 'RrQq')
    s.ramp('cloth', ['FFF4DC', 'EADBB8', 'C8B48E', '9A8660'], 'CcKk')
    s.dot('S', 0x3A2A22)
    s.cover('red')
    s.body.rect('f', 0, 5, 8, 6, 'c').hline('f', 5, 0, 7, 'K')
    for x in range(0, 8, 2):
        s.body.rect('f', x, 5, x, 5, 'S')
    s.arm.shade('red', tone=1)
    s.leg.shade('red', tone=2)
    s.head.shade('red')
    s.head.rect('f', 1, 3, 2, 4, 'S').rect('f', 5, 3, 6, 4, 'S').hline('f', 6, 2, 5, 'S')
    k = s.kit
    k.at(0, -5.0, 0, 11, 8, 7, 'B8483A')
    k.at(0, -5.0, 0, 9, 6, 8.2, 'E4806A')
    for i, (x, y, tilt) in enumerate(((-3.5, -0.2, -16), (-1.2, 0.2, -5), (1.2, 0.2, 5), (3.5, -0.2, 16), (-2.4, 4.4, -22), (2.4, 4.4, 22))):
        k.at(x, y + 2.4, 0.3, 0.4, 5, 0.4, 'C4C8CE', rot=('z', tilt))
        k.at(x + tilt * 0.05, y + 5.0, 0.3, 1.1, 1.1, 1.1, ('D8A83A', 'EADBB8', '3C8A86')[i % 3], rot=('z', tilt))
    k.at(5.6, -3.0, 2.0, 0.4, 6, 0.4, 'C4C8CE', rot=('x', 40))


@humanoid('patchwork_ripper')
def ripper(s):
    """The thing that undoes. A long grey coat with every seam showing and for a head a seam ripper stood on end, red handle and forked point."""
    s.ramp('coat', ['9AA2AC', '727A86', '4E5662', '2C323C'], 'CcdD')
    s.ramp('red', ['E4806A', 'B8483A', '8A3228', '5A1E18'], 'RrQq')
    s.ramp('skin', ['D8D4CC', 'B0AAA0', '847E76'], 'Hhj')
    s.dot('S', 0xE8DCC0)
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'S').vline('f', 4, 0, 12, 'S').hline('f', 6, 0, 7, 'D')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.vline(face, 0, 0, 11, 'S')
    s.leg.shade('coat', tone=2)
    s.leg.vline('f', 1, 0, 11, 'S')
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 8, 'd')
    s.head.rect('f', 2, 3, 5, 4, 'S')
    k = s.kit
    k.at(0, 4.4, 0, 3.2, 5, 3.2, 'B8483A')
    k.at(0, 7.2, 0, 2.4, 1.4, 2.4, 'C4C8CE')
    k.at(-0.9, 10.2, 0, 0.6, 5, 0.6, 'C4C8CE', rot=('z', 6))
    k.at(0.9, 10.2, 0, 0.6, 5, 0.6, 'C4C8CE', rot=('z', -6))
    k.at(0, 9.6, 0, 1.3, 1.3, 1.3, 'B8483A')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_patchwork  # noqa: E402

places_patchwork.draw(c)
