"""Copy 31, True North: black iron sand, lodestone islands and a field that every compass in the Division obeyed. Dusk blue, needle red and pale, with iron grey under all of it."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('31')
c.world(sky=0x4A5878, fog=0x7C86A4, clouds=0xC0C8DC, cloud_height=300, fog_end=330, sun_at=84, daylight=0.55, stars=0.7, sunlight=0xF4D8C8, light=0x2A2E3C,
        music='minecraft:music.game', particle='electric_spark', chance=0.001)
c.biome('blacksand_spikes', grass=0x3A3E4A, water=0x5A6A8C, sky=0x46547A, fog=0x6A7494, particle='electric_spark', chance=0.003, temp=0.5)
c.biome('lode_reach', grass=0x5A6478, water=0x6A7EA8, sky=0x7684B0, fog=0x9AA6C8, particle='end_rod', chance=0.002, temp=0.6)
c.biome('pole_domains', grass=0x7A4A4C, water=0x5878B8, sky=0x6A5A7C, fog=0x8A7088, fog_end=240, particle='wax_off', chance=0.004, temp=0.7)
c.biome('the_null', grass=0xD8D6D0, water=0xC8CCD8, sky=0xB8BCC8, fog=0xD4D6DE, fog_end=120, particle='white_ash', chance=0.004, temp=0.4)

c.ground('lode_sand', 'sand', 0x2A2C33, accent=0x7A7E8C)
c.ground('lode_rock', 'ribs', 0x474A52, accent=0x8A8E9C)
c.ground('pole_slate', 'strata', 0x7A7F8C, accent=0xC24A3A, second=0x4A78C4)
c.ground('null_chalk', 'speckle', 0xE4E2DA, accent=0xB8B6AE, second=0xFFFFFF)
c.ore('lodestar', 0xE0B060, 'star', 'block', 'star', host='lode_rock')
c.ore('blacksand_iron', 0x8E96A8, 'flake', 'flakes', 'ingot', host='lode_sand')
c.ore('polarite', 0xD85A48, 'bar', 'twins', 'gem', host='pole_slate')
c.ore('driftsteel', 0xB8D4F4, 'ring', 'beads', 'disc', host='lode_rock')


def needle_rows():
    """The part: a needle lying on the diagonal, pale in its lower half and red in its upper, with a pin through the middle."""
    grid = [['.'] * 16 for _ in range(16)]
    for t in range(1, 16):
        half = 0.4 + 1.7 * min(t, 16 - t) / 8
        for d in range(-3, 4):
            if abs(d) <= half:
                x, y = t + d, 15 - t + d
                if 0 <= x < 16 and 0 <= y < 16:
                    edge = abs(d) > half - 0.9
                    grid[y][x] = ('s' if edge else 'r') if t >= 8 else ('4' if edge else '1' if d <= 0 else '2')
    for x, y in ((7, 8), (8, 7), (8, 8), (7, 7)):
        grid[y][x] = 'k'
    return [''.join(row) for row in grid]


c.icon('true_needle', 0xE8E2D4, needle_rows(), r=0xD8503C, s=0x8A2A1E, k=0x2A2A30)
c.food('ferrous_porridge', 'bowl', 0x8A8E96, a=0x9EA2AA, b=0xC4C8D0, c=0x4A4C54)
c.food('marching_loaf', 'loaf', 0xB89870, a=0xE8D0A0, b=0x7A5A38, c=0x4A4C54)

iron = c.mat('c31_iron', 'metal', 0x6B6F7A)
steel = c.mat('c31_steel', 'metal', 0xB5BCC8)
copper = c.mat('c31_copper', 'metal', 0xC07C48)
red = c.mat('c31_red', 'enamel', 0xC2402E)
pale = c.mat('c31_pale', 'enamel', 0xE8E2D4)
lode = c.mat('c31_lode', 'rock', 0x454850)
sandm = c.mat('c31_sand', 'rock', 0x24262C)
leather = c.mat('c31_leather', 'leather', 0x4A3A30)
field = c.mat('c31_field', 'energy', 0x7FB0FF)


@model('bearing_blade', grip=(8, 0), motion='greatsword')
def bearing_blade(m):
    """A compass needle grown into a sword: a long lozenge with the pale half below and the red half above, a pin through its widest
    point and a compass ring for a guard."""
    haft(m, -8, 5, 1.7, leather, steel, [(-6, -2)], cap=iron)
    m.ring(8, 7.2, 3.4, 0.8, 1.8, steel, segs=12)
    m.box(6.2, 5.2, 7.2, 9.8, 6.4, 8.8, iron)
    m.blade(8.0, 17.0, 1.2, 5.2, 1.1, pale, steps=5, edge=steel)
    m.blade(17.0, 31.0, 5.2, 0.5, 1.1, red, steps=7, edge=steel)
    m.cone(8, 16.2, 18.0, 1.0, 1.0, iron, steps=1, facets=8)
    m.box(7.7, 9, 7.55, 8.3, 16, 8.45, field, glow=True)
    m.box(7.7, 18, 7.55, 8.3, 26, 8.45, field, glow=True)


@model('gauss_pike', grip=(8, 6), motion='polearm')
def gauss_pike(m):
    """A bare iron shaft with three copper rings hung on nothing, each a hand's width off the metal, and a steel point at the top."""
    m.box(7.2, -12, 7.2, 8.8, 25, 8.8, iron)
    for y in (2, 11, 20):
        m.ring(8, y, 3.4, 1.0, 1.0, copper, segs=12, plane='xz')
        m.ring(8, y + 1.6, 3.0, 0.5, 0.5, steel, segs=12, plane='xz')
    m.box(6.6, -14, 6.6, 9.4, -11, 9.4, lode)
    m.box(7.5, -8, 7.5, 8.5, -2, 8.5, leather)
    m.crystal(8, 25, 30.6, 1.5, steel, tip=0.15, facets=4)
    m.box(7.7, 4, 7.7, 8.3, 9, 8.3, field, glow=True)
    m.box(7.7, 13, 7.7, 8.3, 18, 8.3, field, glow=True)


bow('polar_bow', red, iron, steel, accent=pale, glow=field, length=36, style='recurve', string='white_wool')


@model('horseshoe_maul', grip=(8, 0), motion='hammer')
def horseshoe_maul(m):
    """A horseshoe magnet the size of a wheel, mouth up, on a long handle. One tip is painted red and the other is bare."""
    haft(m, -8, 13, 1.9, 'wood_dark_oak', leather, [(-6, -2), (7, 11)], cap=iron)
    m.arc(8, 19.5, 6.2, 180, 360, 3.2, 3.6, iron, segs=14)
    m.box(1.8, 19.4, 6.2, 5.0, 26.8, 9.8, iron)
    m.box(11.0, 19.4, 6.2, 14.2, 26.8, 9.8, iron)
    m.box(1.6, 26.8, 6.0, 5.2, 30.6, 10.0, red)
    m.box(10.8, 26.8, 6.0, 14.4, 30.6, 10.0, pale)
    for y in (21.2, 23.0, 24.8):
        m.box(1.4, y, 5.8, 5.4, y + 0.8, 10.2, copper)
        m.box(10.6, y, 5.8, 14.6, y + 0.8, 10.2, copper)
    m.box(7.2, 13.2, 7.2, 8.8, 15.4, 8.8, steel)


@model('dowsing_fork', grip=(8, 2), motion='staff')
def dowsing_fork(m):
    """A forked stick with a stone held in the air between the prongs. It touches neither. Its needle points down."""
    haft(m, -10, 13, 1.5, 'wood_dark_oak', leather, [(-9, -5), (3, 5)], cap=iron)
    m.bar(8, 12, 3.8, 27, 1.3, 1.3, 'wood_dark_oak', over=0.4)
    m.bar(8, 12, 12.2, 27, 1.3, 1.3, 'wood_dark_oak', over=0.4)
    m.box(3.0, 26.4, 7.2, 4.6, 28.0, 8.8, copper)
    m.box(11.4, 26.4, 7.2, 13.0, 28.0, 8.8, copper)
    m.rbox(8, 22.4, 8, 3.4, 3.4, 3.4, lode, axis='z', angle=24)
    m.rbox(8, 22.4, 8, 3.8, 0.8, 0.8, red, axis='z', angle=24)
    m.gem(8, 17.6, 1.4, 1.0, field, glow=True)
    m.gem(8, 27.2, 1.2, 1.0, field, glow=True)


pickaxe('survey_pick', iron, 'wood_dark_oak', copper, accent=red, length=22, style='mattock')
toolaxe('bar_axe', iron, 'wood_birch', steel, accent=pale, length=21, style='broad')
shovel('filing_spade', sandm, 'wood_dark_oak', steel, length=24, style='square')
hoe('field_rake', steel, 'wood_birch', iron, length=24, style='sickle')
fishing_rod('lode_rod', 'wood_bamboo', leather, iron, accent=lode, glow=field, length=36, style='plain')


@model('pocket_compass', kind='block')
def pocket_compass(m):
    m.cone(8, 1, 3, 5.4, 5.4, steel, steps=1, facets=12)
    m.cone(8, 3, 3.9, 4.6, 4.6, pale, steps=1, facets=12)
    m.rbox(9.6, 4.3, 8.5, 3.6, 0.5, 1.1, red, axis='y', angle=24)
    m.rbox(6.4, 4.3, 7.5, 3.6, 0.5, 1.1, iron, axis='y', angle=24)
    m.box(7.5, 3.9, 7.5, 8.5, 4.9, 8.5, steel)
    m.box(7.2, 3, 12.6, 8.8, 6, 14.4, steel)
    m.box(7.7, 2, 2.2, 8.3, 3.2, 3.0, field, glow=True)


@model('dip_needle', kind='block')
def dip_needle(m):
    m.cone(8, 1, 2.6, 4.2, 3.0, iron, steps=2)
    m.box(7.6, 2.6, 7.6, 8.4, 8.4, 8.4, steel)
    m.rbox(10.5, 6.2, 8, 5.8, 0.9, 1.3, red, axis='z', angle=-28)
    m.rbox(5.5, 8.7, 8, 5.8, 0.9, 1.3, pale, axis='z', angle=-28)
    m.box(7.2, 8.4, 7.2, 8.8, 9.4, 8.8, copper)
    m.box(7.7, 3, 7.7, 8.3, 3.8, 8.3, field, glow=True)


@model('loose_needle', kind='block')
def loose_needle(m):
    """A stand, and a needle standing in the air above it. It turns to face whoever looks."""
    m.cone(8, 1, 2.6, 4.6, 3.2, iron, steps=2)
    m.box(7.2, 2.6, 7.2, 8.8, 3.2, 8.8, lode)
    m.cone(8, 5.2, 10, 0.4, 1.5, pale, steps=3, facets=4)
    m.cone(8, 10, 14.8, 1.5, 0.4, red, steps=3, facets=4)
    m.box(7.7, 3.8, 7.7, 8.3, 4.4, 8.3, field, glow=True)


# Plates that never touch whoever wears them. Every piece is a skin of dark cloth and the plates stand a hand off it.

def plates_round(m, centre, radius, count, height, width, tex, start=0, skip=()):
    for i in range(count):
        a = start + 360.0 * i / count
        if any(abs((a - s + 180) % 360 - 180) < 30 for s in skip):
            continue
        ra = math.radians(a)
        cx, cz = centre[0] + radius * math.cos(ra), centre[1] + radius * math.sin(ra)
        m.rbox(cx, 8.6 + (i % 2) * 1.2, cz, width, height - (i % 2) * 1.8, 0.9, tex, axis='y', angle=-math.degrees(math.atan2(math.cos(ra), -math.sin(ra))))


@model('driftplate_helmet', kind='worn', gui=ICON_VIEW)
def driftplate_helmet(m):
    plates_round(m, (8, 8), 10.4, 9, 9.2, 5.4, steel, start=0, skip=(270,))
    m.box(3.4, 5.0, -2.2, 12.6, 9.4, -1.4, steel)
    m.box(4.2, 6.4, -2.6, 11.8, 7.6, -2.3, field, glow=True)
    m.ring(8, 19.2, 6.4, 1.3, 1.3, steel, segs=14, plane='xz')
    m.ring(8, 21.4, 4.2, 0.8, 0.8, copper, segs=12, plane='xz')
    m.gem(8, 17.6, 1.8, 1.8, field, glow=True)


@model('driftplate_chestplate', kind='worn', gui=ICON_VIEW)
def driftplate_chestplate(m):
    m.box(4.6, 9.4, 2.2, 11.4, 13.4, 3.2, steel)
    m.box(5.0, 5.0, 2.2, 11.0, 8.8, 3.2, steel)
    m.box(5.6, 1.8, 2.2, 10.4, 4.2, 3.2, steel)
    for y in (8.9, 4.5):
        m.box(5.2, y, 2.6, 10.8, y + 0.3, 2.8, field, glow=True)
    m.box(7.2, 6.2, 1.6, 8.8, 7.8, 2.0, copper)
    m.box(4.2, 7.0, 12.8, 11.8, 13.6, 13.8, steel)
    m.box(5.0, 2.0, 12.8, 11.0, 6.4, 13.8, steel)
    m.ring(8, 8, 7.6, 0.9, 0.9, copper, segs=18, zc=16.4)
    m.ring(8, 15.8, 6.4, 1.0, 1.0, steel, segs=14, plane='xz')
    for x0, x1 in ((0.2, 4.6), (11.4, 15.8)):
        m.box(x0, 16.4, 4.4, x1, 17.4, 11.6, steel)
        m.box(x0 + 0.8, 18.2, 5.2, x1 - 0.8, 19.0, 10.8, iron)
        m.gem((x0 + x1) / 2, 14.9, 1.2, 1.0, field, glow=True)


@model('driftplate_leggings', kind='worn', gui=ICON_VIEW)
def driftplate_leggings(m):
    for x0, x1 in ((3.4, 7.3), (8.7, 12.6)):
        m.box(x0 + 0.2, 6.4, 2.8, x1 - 0.2, 11.2, 3.8, steel)
        m.box(x0 + 0.4, 1.0, 2.6, x1 - 0.4, 5.2, 3.6, steel)
        m.box(x0 + 0.5, 1.8, 11.8, x1 - 0.5, 5.8, 12.8, steel)
        side = x0 - 2.4 if x0 < 8 else x1 + 1.4
        m.box(side, 3.2, 6.0, side + 1.0, 10.4, 10.0, iron)
        m.gem((x0 + x1) / 2, 5.8, 1.6, 1.2, field, zc=3.2, glow=True)
    m.ring(8, 12.8, 6.8, 1.0, 1.0, copper, segs=14, plane='xz')


@model('driftplate_boots', kind='worn', gui=ICON_VIEW)
def driftplate_boots(m):
    for x0, x1 in ((2.2, 7.0), (9.0, 13.8)):
        m.box(x0 - 0.4, -2.0, 2.0, x1 + 0.4, -1.2, 12.6, steel)
        m.box(x0 + 0.8, -3.2, 3.4, x1 - 0.8, -2.6, 11.2, field, glow=True)
        m.box(x0 + 0.4, 7.0, 1.4, x1 - 0.4, 12.0, 2.4, steel)
        m.ring((x0 + x1) / 2, 5.4, 3.5, 0.9, 0.9, copper, segs=10, zc=7.4, plane='xz')


@armor('driftplate')
def driftplate(s):
    """What the plates float off: a close suit of dark grey cloth with copper coil lines wound round every limb and a small blue lamp
    at each joint. All the metal is in the models, a hand off the cloth."""
    s.ramp('suit', ['5E6678', '474E5E', '2F3542', '1B1F28'], 'SsuU')
    s.ramp('coil', ['F0C890', 'C07C48', '7A4A2C'], 'CcK')
    s.ramp('steel', ['F0F4FA', 'B5BCC8', '7A8494', '4A5262'], 'MmnN')
    s.dot('L', 0x8CBCFF)

    h = s.head
    h.shade('suit')
    h.map('f', ['SSSSSSSS', 'SssssssS', 'ssssssss', 'uULssLUu', 'uuuuuuuu', 'ssssssss', 'sCCCCCCs', 'sKKKKKKs'])
    h.map('r', ['SSSSSSSS', 'SssssssS', 'sssssCss', 'sssssCss', 'uuuuuCuu', 'ssssscss', 'sCCCCCCs', 'sKKKKKKs'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['SSSSSSSS', 'SssssssS', 'ssssCCss', 'ssssCKss', 'uuuuCKuu', 'sssscKss', 'sCCCCCCs', 'sKKKKKKs'])
    h.map('t', ['sCCCCCCs', 'CsssssCK', 'CsSSSsCK', 'CsSLSsCK', 'CsSSSsCK', 'CsssssCK', 'sKKKKKKs', 'ssssssss'])
    s.hat.map('f', ['........', '........', '........', '........', '........', '........', '........', '........'])

    b = s.body
    b.shade('suit')
    b.map('f', ['CCCCCCCC', 'sssLLsss', 'sssssSss', 'CCCCCCCC', 'ssssssss', 'sssLLsss', 'ssssssss', 'CCCCCCCC', 'ssssssss', 'sssLLsss', 'ssssssss', 'KKKKKKKK'])
    b.map('b', ['CCCCCCCC', 'ssssssss', 'sssCCsss', 'CCCCCCCC', 'ssssssss', 'sssCCsss', 'ssssssss', 'CCCCCCCC', 'ssssssss', 'sssCCsss', 'ssssssss', 'KKKKKKKK'])
    for face in 'rl':
        b.map(face, ['CCCC', 'ssss', 'ssLs', 'CCCC', 'ssss', 'ssss', 'ssss', 'CCCC', 'ssss', 'ssss', 'ssss', 'KKKK'])
    a = s.arm
    a.shade('suit')
    for face in 'frbl':
        a.map(face, ['CCCC', 'ssss', 'ssLs', 'ssss', 'CCCC', 'ssss', 'ssss', 'CCCC', 'ssss', 'ssss', 'CCCC', 'KKKK'])
    a.map('t', ['CCCC', 'CssC', 'CssC', 'KKKK'])
    w = s.waist
    w.shade('suit')
    for face in 'fb':
        w.map(face, ['CCCCCCCC', 'sssLLsss', 'ssssssss', 'CCCCCCCC', 'ssssssss', 'KKKKKKKK'], y=6)
    w.map('r', ['CCCC', 'ssLs', 'ssss', 'CCCC', 'ssss', 'KKKK'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('suit')
    for face in 'frbl':
        g.map(face, ['CCCC', 'ssss', 'ssLs', 'ssss', 'CCCC', 'ssss', 'ssss', 'CCCC', 'ssss', 'ssLs', 'ssss', 'CCCC'])
    f = s.foot
    f.shade('suit')
    for face in 'frbl':
        f.map(face, ['CCCC', 'ssss', 'ssLs', 'ssss', 'CCCC', 'KKKK'], y=6)
    f.map('u', ['NNNN', 'NMMN', 'NMMN', 'NNNN'])

    # Behind the shoulders: four plates of driftsteel with nothing between them, each smaller than the last.
    rows = []
    for top, bottom, a, b in ((0, 5, 0, 10), (7, 11, 1, 9), (13, 16, 2, 8), (18, 19, 3, 7)):
        rows += [''] * (top - len(rows))
        rows += [''.join('#' if a <= x < b else '.' for x in range(10))] * (bottom - top + 1)
    rows += [''.join('.' for _ in range(10))] * (20 - len(rows))
    for y in range(20):
        if not rows[y]:
            rows[y] = '.' * 10
    copykit.armor_tool.WING_SHAPES['plates'] = rows
    wings(s, 'steel', 'plates', lining='suit', edge='steel')
    for y in (1, 8, 14):
        s.wing.put('b', 4, y, 'L')


# Who is still out there.

@humanoid('truenorth_filing')
def filing(s):
    """A man pulled out of the sand by the iron in him: black grains stood on end along the lines, a mane of needles all leaning forward."""
    s.ramp('grain', ['767A88', '4E525E', '30323A', '181A20'], 'GgnN')
    s.ramp('glint', ['F4F6FF', 'B8C4DC', '7C8AA8'], 'LlM')
    s.cover('grain')
    for part in (s.body, s.arm, s.leg, s.head):
        part.shade('grain')
    s.body.vline('f', 1, 0, 11, 'l').vline('f', 3, 1, 9, 'L').vline('f', 5, 0, 10, 'l').vline('f', 7, 2, 11, 'l')
    s.arm.vline('f', 1, 0, 11, 'l').vline('f', 3, 2, 9, 'l')
    s.leg.vline('f', 1, 0, 11, 'l').vline('f', 3, 3, 10, 'l')
    s.head.rect('f', 1, 3, 3, 4, 'L').rect('f', 5, 3, 7, 4, 'L')
    k = s.kit
    for i, (x, z) in enumerate(((-3, -3), (0, -3), (3, -3), (-3, 0), (0, 0), (3, 0), (-3, 3), (0, 3), (3, 3), (-1.5, -1.5), (1.5, 1.5))):
        k.spike(x, 4.0 + (i % 3) * 0.2, z, 9 + (i * 5) % 3, 1.8, '30323A' if i % 2 else '767A88', axis='z', sign=1, steps=3)
    k.spike(-4.6, 0, 0, 7, 1.6, 'B8C4DC', axis='z', sign=1, steps=3)
    k.spike(4.6, 0, 0, 7, 1.6, 'B8C4DC', axis='z', sign=1, steps=3)


@humanoid('truenorth_horseshoe')
def horseshoe(s):
    """A man cut down the middle: red on his left and bare iron on his right, the way the two ends of a magnet are. A horseshoe stands
    on his head with its mouth up."""
    s.ramp('red', ['E8705A', 'C2402E', '8A2A1E', '5A1A12'], 'RrdD')
    s.ramp('iron', ['B8BCC8', '8A8E9C', '5A5E6C', '363842'], 'IiaA')
    s.ramp('skin', ['D8C8B8', 'B0A090', '847868'], 'Hhj')
    s.cover('iron')
    s.body.shade('iron')
    s.body.rect('f', 0, 0, 3, 11, 'r').rect('f', 0, 0, 3, 1, 'R').rect('f', 4, 0, 7, 11, 'i').rect('f', 4, 0, 7, 1, 'I')
    s.body.rect('b', 0, 0, 3, 11, 'i').rect('b', 4, 0, 7, 11, 'r')
    s.arm.shade('iron', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['IiIi', 'iaia', 'iaia', 'iaia', 'iaia', 'iaia', 'iaia', 'iaia', 'iaia', 'iaia', 'HHHH', 'hhhh'])
    s.leg.shade('iron', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 3, 7, 'r').rect('f', 4, 0, 7, 7, 'i')
    s.head.rect('f', 1, 3, 2, 4, 'D').rect('f', 5, 3, 6, 4, 'A')
    k = s.kit
    k.at(0, 4.6, 0, 9, 1.6, 2.4, '5A5E6C')
    k.at(-3.6, 8.6, 0, 2.0, 7.4, 2.4, '8A8E9C')
    k.at(3.6, 8.6, 0, 2.0, 7.4, 2.4, '8A8E9C')
    k.at(-3.6, 12.8, 0, 2.4, 2.4, 2.8, 'C2402E')
    k.at(3.6, 12.8, 0, 2.4, 2.4, 2.8, 'D8D8E0')
    for y in (7.0, 9.0):
        k.at(-3.6, y, 0, 2.5, 0.7, 2.9, 'C07C48')
        k.at(3.6, y, 0, 2.5, 0.7, 2.9, 'C07C48')


@humanoid('truenorth_needleback')
def needleback(s):
    """A surveyor in a long grey coat with a compass dial where his face was. The needle on it has gone red from pointing at you."""
    s.ramp('coat', ['8E929C', '6A6E78', '484B54', '2A2C32'], 'CcdD')
    s.ramp('trim', ['E8E2D4', 'B8B0A0', '7A7468'], 'TtX')
    s.ramp('skin', ['C8C0B4', '9E968A', '76706A'], 'Hhj')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').rect('f', 0, 7, 8, 8, 'T').rect('f', 0, 2, 2, 5, 'T')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CcCc', 'dddd', 'dddd', 'dddd', 'dddd', 'dddd', 'dddd', 'dddd', 'dddd', 'TTTT', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 8, 'd')
    k = s.kit
    k.at(0, 0, 4.4, 7.4, 7.4, 1.0, 'E8E2D4')
    k.at(0, 0, 4.4, 7.4, 7.4, 1.0, 'E8E2D4', rot=('z', 45))
    k.at(0, 0, 4.0, 8.6, 8.6, 0.8, '484B54', rot=('z', 22))
    for i in range(8):
        a = math.radians(i * 45)
        k.at(math.sin(a) * 3.0, math.cos(a) * 3.0, 5.0, 0.5, 0.5, 0.3, '2A2C32')
    k.at(0.9, 1.3, 5.2, 1.1, 4.4, 0.4, 'D8503C', rot=('z', -22))
    k.at(-0.9, -1.3, 5.2, 1.1, 4.4, 0.4, '484B54', rot=('z', -22))
    k.at(0, 0, 5.4, 0.9, 0.9, 0.4, 'C07C48')
    k.spike(0, 4.0, -3.0, 9, 1.4, 'D8503C', axis='y', sign=1, steps=4)


import places_truenorth  # noqa: E402

places_truenorth.draw(c)
