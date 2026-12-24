"""Copy E2, Spyhole: a street seen through a fisheye. Gardens, gates, pavements and a postbox swell round the middle and squeeze to nothing at the rim, which is a ring of dark painted wood."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e2')
c.world(sky=0xAFC4D0, fog=0xC8D2D6, clouds=0xE4EAEC, cloud_height=300, fog_end=300, sun_at=48, daylight=0.85, stars=0.0, sunlight=0xE8EEF2, light=0x30363A,
        music='minecraft:music.game', particle='white_ash', chance=0.003)
c.biome('front_gardens', grass=0x6E9A4A, foliage=0x4E7E36, water=0x6AA0B8, sky=0xB2C8D4, fog=0xCCD8DA, particle='white_ash', chance=0.004, temp=0.6)
c.biome('pavement_run', grass=0x8A9A78, foliage=0x6C7E5C, water=0x7A98A8, sky=0xA8BCC8, fog=0xC4CED2, fog_end=260, particle='white_ash', chance=0.003, temp=0.5)
c.biome('gate_rows', grass=0x7C9C58, foliage=0x5E7E40, water=0x6E9CB0, sky=0xB6C8D0, fog=0xD0D8D6, particle='white_ash', chance=0.003, temp=0.6)
c.biome('painted_rim', grass=0x5A4838, foliage=0x4A3A2C, water=0x4A5A66, sky=0x7A8896, fog=0x3A3430, fog_end=140, particle='ash', chance=0.006, temp=0.4)

c.ground('spyhole_verge', 'speckle', 0x6C9848, accent=0x8EB862, second=0x4A6E32)
c.ground('spyhole_tarmac', 'crackle', 0x45474D, accent=0x2A2B2F, second=0x6A6C72)
c.ground('spyhole_kerb', 'tile', 0xBBB7AC, accent=0x8A867C, second=0xD6D2C6)
c.ground('spyhole_rim_wood', 'planks', 0x2E1E16, accent=0x180F0A, second=0x4A3426)
c.ore('spyhole_bulgestone', 0xC4AE84, 'clump', 'lump', 'cube', host='spyhole_kerb')
c.ore('spyhole_rimsilver', 0xDCE4EE, 'ring', 'flakes', 'ingot', host='spyhole_tarmac')
c.ore('spyhole_peepglass', 0x9FE4F2, 'eye', 'shards', 'gem', host='spyhole_kerb')
c.ore('spyhole_chainbrass', 0xD6A93C, 'wire', 'twins', 'coil', host='spyhole_tarmac')


def lens_rows():
    """The Visitor's lens: a brass rim round a dome of glass with a small figure standing in the middle of it."""
    rows = []
    for y in range(16):
        row = ''
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d > 7.3:
                row += '.'
            elif d > 5.7:
                row += 'j' if (x + y) > 15 else 'k'
            elif (x, y) in ((8, 5), (7, 6), (8, 6), (7, 7), (8, 7), (9, 7), (7, 8), (8, 8), (9, 8), (7, 9), (9, 9)):
                row += 'p'
            elif (x, y) in ((4, 4), (5, 3), (4, 5), (5, 4)):
                row += 'w'
            else:
                row += str(1 if (x + y) < 11 else 2 if (x + y) < 16 else 3)
        rows.append(row.rstrip('.'))
    return rows


c.icon('spyhole_visitors_lens', 0xBFE0EA, lens_rows(), k=0xC8A24A, j=0x7A5C1E, w=0xFFFFFF, p=0x22252C)
c.food('spyhole_doorstep_milk', 'flask', 0xF2F4F4, a=0xFAFAF6, b=0xDADEE0, c=0xC8A24A)
c.food('spyhole_biscuit_tin', 'tablet', 0xB8332A, a=0xE8C890, b=0xC8A24A, c=0x6A4A2A)

brass = c.mat('ce02_brass', 'metal', 0xC8A24A)
glass = c.mat('ce02_glass', 'crystal', 0xBFE0EA)
tarm = c.mat('ce02_tarmac', 'satin', 0x45474D)
kerbm = c.mat('ce02_kerb', 'rock', 0xBBB7AC)
paint = c.mat('ce02_paint', 'enamel', 0xDDD6C4)
red = c.mat('ce02_red', 'enamel', 0xB3322A)
green = c.mat('ce02_green', 'cloth', 0x6C9848)
lens = c.mat('ce02_lens', 'energy', 0xDFF4FA)
coat = c.mat('ce02_coat', 'cloth', 0x4E535E)


@model('spyhole_letter_opener', grip=(8, 1))
def letter_opener(m):
    """A letter opener as long as a forearm: a thin blade with a row of perforations down the back edge like the side of a stamp, a short brass guard and a cream handle with a stamp on it."""
    m.box(6.6, -7, 7.2, 9.4, -1.2, 8.8, paint)
    m.box(6.9, -5.4, 7.0, 9.1, -3.4, 7.1, red)
    m.box(5.4, -1.6, 6.6, 10.6, 0.6, 9.4, brass)
    m.blade(0.6, 28, 1.8, 0.25, 1.0, 'steel', steps=7)
    for i in range(11):
        m.box(9.5, 3 + i * 2.2, 7.7, 10.0, 3.8 + i * 2.2, 8.3, tarm)
    m.box(7.6, 4, 6.6, 8.4, 20, 7.0, glass, glow=False)
    m.cone(8, -9, -7, 1.6, 2.4, brass, steps=2)


@model('spyhole_door_knocker', grip=(8, 0), motion='hammer')
def door_knocker(m):
    """A door knocker on a handle: a brass ring as heavy as a wheel hung from a lion's head, with the strike plate it lands on set at its foot."""
    haft(m, -8, 12, 1.8, 'wood_dark_oak', tarm, [(-7, -4)], cap=brass)
    m.box(5.0, 12, 6.4, 11.0, 14.4, 9.6, kerbm)
    m.box(5.8, 14.4, 6.6, 10.2, 18.6, 9.4, brass)
    m.box(6.6, 18.6, 6.8, 9.4, 20.8, 9.2, brass)
    m.box(7.2, 15.6, 5.8, 8.8, 17.4, 6.6, paint)
    m.box(6.4, 17.2, 5.6, 9.6, 18.2, 6.4, brass)
    m.ring(8, 25, 5.6, 1.7, 2.2, brass, segs=16)
    m.ring(8, 25, 4.3, 0.7, 1.2, glass, segs=14)
    m.box(7.2, 28.6, 7.0, 8.8, 31.6, 9.0, brass)


@model('spyhole_picket_pike', grip=(8, 6), motion='polearm')
def picket_pike(m):
    """A garden gate for a head: three white pickets with painted points and two rails across, on a long pole."""
    m.box(7, -14, 7, 9, 18, 9, 'wood_birch')
    for y in (-8, 2, 12):
        m.box(6.6, y, 6.6, 9.4, y + 1, 9.4, brass)
    for x0 in (3.2, 7.0, 10.8):
        m.box(x0, 17, 7.1, x0 + 2.0, 26, 8.9, paint)
        m.cone(x0 + 1.0, 26, 30.4, 1.3, 0.1, paint, steps=3, facets=4)
    m.box(2.6, 19.6, 6.6, 13.4, 21.2, 9.4, 'wood_dark_oak')
    m.box(2.6, 23.4, 6.6, 13.4, 25.0, 9.4, 'wood_dark_oak')
    m.box(7.4, 21.0, 6.4, 8.6, 22.8, 6.8, brass)


@model('spyhole_magnifier', grip=(8, -14.2), motion='staff')
def magnifier(m):
    """A magnifying glass on a staff: a brass rim as wide as a hand span, a lens of three stepped rings of glass and a bright point in the middle of it."""
    haft(m, -12, 10, 1.6, 'wood_dark_oak', tarm, [(-11, -8), (3, 5)], cap=brass)
    m.box(6.8, 9.6, 6.6, 9.2, 13.6, 9.4, brass)
    m.ring(8, 21, 7.0, 1.4, 1.8, brass, segs=18)
    m.ring(8, 21, 5.3, 2.1, 0.8, glass, segs=16)
    m.ring(8, 21, 3.2, 2.1, 1.0, glass, segs=14)
    m.ring(8, 21, 1.3, 1.5, 1.2, glass, segs=10)
    m.box(7.2, 20.2, 7.4, 8.8, 21.8, 8.6, lens, glow=True)
    m.box(12.2, 25.4, 7.4, 13.6, 27.0, 8.6, lens, glow=True)


bow('spyhole_washing_line', paint, 'wood_birch', brass, accent=red, glow=None, length=36, style='long', string='white_wool')

pickaxe('spyhole_kerb_pick', 'steel', 'wood_birch', kerbm, accent=brass, length=22, style='mattock')
toolaxe('spyhole_hedge_axe', 'steel', 'wood_birch', green, accent=brass, length=21, style='hatchet')
shovel('spyhole_verge_spade', kerbm, 'wood_birch', brass, length=24, style='square')
hoe('spyhole_edging_iron', 'steel', 'wood_dark_oak', tarm, length=24, style='hoe')
fishing_rod('spyhole_drain_rod', 'wood_bamboo', brass, tarm, accent=lens, length=36, style='reel')


@model('spyhole_house_number', kind='block')
def house_number(m):
    m.box(3.5, 2, 7, 12.5, 14, 8.6, brass)
    m.box(4.2, 2.7, 6.8, 11.8, 13.3, 7.2, tarm)
    m.box(5.4, 10.4, 6.6, 10.6, 12.2, 7.0, brass)
    m.box(8.8, 8.4, 6.6, 10.6, 10.6, 7.0, brass)
    m.box(5.4, 8.0, 6.6, 10.6, 9.0, 7.0, brass)
    m.box(5.4, 5.0, 6.6, 7.2, 8.0, 7.0, brass)
    m.box(5.4, 4.0, 6.6, 10.6, 5.2, 7.0, brass)
    m.box(7.6, 12.6, 6.4, 8.4, 13.2, 6.8, lens, glow=True)


@model('spyhole_bell_push', kind='block')
def bell_push(m):
    m.box(5, 1, 6.6, 11, 15, 9.4, kerbm)
    m.box(5.6, 1.6, 6.2, 10.4, 14.4, 6.8, brass)
    m.cone(8, 8, 10.4, 2.6, 2.0, tarm, steps=1, facets=10, zc=6.2)
    m.box(7.0, 9.2, 5.6, 9.0, 10.8, 6.2, lens, glow=True)
    m.box(6.2, 3.0, 5.9, 9.8, 4.4, 6.3, paint)


@model('spyhole_door_viewer', kind='block')
def door_viewer(m):
    """A door viewer taken out of its door: a brass barrel with a rim at one end, a round lens set in the other and the thread still on it."""
    m.cone(8, 2, 13, 3.0, 2.4, brass, steps=4, facets=12)
    m.cone(8, 13, 14.6, 3.8, 3.8, brass, steps=1, facets=12)
    m.cone(8, 14.6, 15.8, 2.6, 2.0, glass, steps=2, facets=12)
    m.box(7.2, 15.4, 7.2, 8.8, 16.2, 8.8, lens, glow=True)
    for y in (3.6, 5.2, 6.8, 8.4):
        m.rod(8, y, y + 0.5, 6.4, tarm)


@model('spyhole_fisheye_helmet', kind='worn', gui=ICON_VIEW)
def fisheye_helmet(m):
    """A lens worn as a helmet: a brass collar, a dome of glass that bulges out in front in stepped rings and behind it a face swimming huge, two big eyes looking out."""
    m.box(0.4, 2.6, 0.4, 15.6, 4.4, 15.6, brass)
    m.cone(8, 4.4, 8.2, 8.0, 8.4, glass, steps=2, facets=14)
    m.cone(8, 8.2, 12.6, 8.4, 7.2, glass, steps=3, facets=14)
    m.cone(8, 12.6, 15.8, 7.2, 3.2, glass, steps=3, facets=14)
    m.box(2.0, 6.2, 1.0, 7.4, 11.0, 1.5, 'steel')
    m.box(8.6, 6.2, 1.0, 14.0, 11.0, 1.5, 'steel')
    m.box(4.0, 7.2, 0.7, 6.6, 9.8, 1.1, tarm)
    m.box(9.4, 7.2, 0.7, 12.0, 9.8, 1.1, tarm)
    m.ring(8, 8.4, 6.8, 1.2, 1.6, brass, segs=16, zc=-0.4)
    m.ring(8, 8.4, 5.0, 2.2, 0.9, glass, segs=14, zc=-1.0)
    m.ring(8, 8.4, 2.6, 2.2, 0.9, glass, segs=12, zc=-1.6)
    m.box(7.2, 7.8, -2.4, 8.8, 9.0, -1.8, lens, glow=True)


@model('spyhole_fisheye_chestplate', kind='worn', gui=ICON_VIEW)
def fisheye_chestplate(m):
    """A dark coat with a door chain slung from shoulder to shoulder in a long sag, a brass track plate on one shoulder and a round lens bulging at each."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, coat)
    m.box(3.8, 2.4, 5.2, 12.2, 3.8, 10.8, tarm)
    m.chain([(1.6, 13.4), (4.2, 8.6), (8, 6.4), (11.8, 8.6), (14.4, 13.4)], brass, link=2.4, thick=0.8, zc=4.5)
    m.box(12.2, 11.6, 4.0, 15.6, 14.2, 5.4, brass)
    m.box(13.2, 12.2, 3.6, 14.6, 13.6, 4.0, tarm)
    m.box(1.2, 9.0, 4.2, 3.6, 10.8, 5.2, brass)
    m.cone(2.4, 11, 15.4, 3.0, 2.2, glass, steps=3, facets=12)
    m.cone(13.6, 11, 15.4, 3.0, 2.2, glass, steps=3, facets=12)
    m.ring(8, 9, 1.8, 0.9, 0.8, brass, segs=10, zc=4.8)
    m.box(7.4, 8.4, 4.4, 8.6, 9.6, 4.8, lens, glow=True)
    m.box(4.6, 3.0, 5.0, 5.4, 6.0, 5.4, brass)
    m.box(10.6, 3.0, 5.0, 11.4, 6.0, 5.4, brass)


icons('spyhole_fisheye', pieces=('leggings', 'boots'), main=coat, trim=brass, dark=tarm, accent=glass, lit=lens, legs='full', boots='boots')


@armor('spyhole_fisheye')
def fisheye(s):
    """A round glass lens for a head with the face swimming huge behind it, a dark coat with a brass door chain sagging across the chest, a round lens at each shoulder and brass kick plates
    on the boots."""
    s.ramp('glass', ['EAFBFF', 'BFE0EA', '86B6C8', '4E7F96'], 'GgbB')
    s.ramp('coat', ['6E7480', '4E535E', '363A44', '22252C'], 'CcdD')
    s.ramp('brass', ['F1D98C', 'C8A24A', '94722A', '5E4414'], 'YyuU')
    s.ramp('skin', ['E8D2C0', 'C8A890', '9C7E6A'], 'SsZ')
    s.dot('E', 0xF4F4EE)
    s.dot('K', 0x14110F)
    s.dot('L', 0xDFF4FA)

    h = s.head
    h.shade('skin')
    h.map('f', ['GgGGGGgb', 'gSSSSSSb', 'gEEEEEEb', 'gEKKEKKb', 'gEEEEEEb', 'gSSsssSb', 'gSSSSSsb', 'YyYyYyYu'])
    h.map('r', ['GgGGGgbb', 'GgGLgGgb', 'gGGGGggb', 'gGGgggbb', 'gGgggbbB', 'gbggbbBB', 'YyYyYyYu', 'UuuUuuUU'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['GgGGGGgb', 'gSSSSSSb', 'gSSSSSSb', 'gSSSSSsb', 'gSSSSssb', 'gsSSSssb', 'YyYyYyYu', 'UuuUuuUU'])
    h.map('t', ['GLgGGgbB', 'GgGGGgbB', 'GGGLGgbB', 'GgGGgbbB', 'GgGgbbBB', 'ggGgbbBB', 'ggbbbBBB', 'bbBBBBBB'])
    s.hat.map('f', ['GLgGGgbB', 'Gg....bB', 'G......b', 'G......b', 'G......b', 'Gb....bB', 'GgGgbgbB', 'YyYyYyYu'])
    s.hat.map('r', ['GgGGGgbB', 'GgGLgGgb', 'gGGGGggb', 'gGGgggbb', 'gGgggbbB', 'gbggbbBB', 'YyYyYyYu', 'UuuUuuUU'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['GgGGGGgb', 'gGGGGGgb', 'gGGGGGgb', 'gGGGGgbb', 'gGGGgbbB', 'gbggbbBB', 'YyYyYyYu', 'UuuUuuUU'])
    s.hat.map('t', ['GLgGGgbB', 'GgGGGgbB', 'GGGLGgbB', 'GgGGgbbB', 'GgGgbbBB', 'ggGgbbBB', 'ggbbbBBB', 'bbBBBBBB'])

    b = s.body
    b.shade('coat')
    b.map('f', ['YCCCCCCY', 'CYCCCCYC', 'CCYCCYCC', 'CCCYYCCC', 'CCcCCcCC', 'CcCGGCcC', 'CcCGLCcC', 'CcCCCCcd', 'CcCCCCcd', 'dDdDDdDD', 'YyYyYyYu', 'UuuUuuUU'])
    b.map('b', ['CcCCCCcd', 'CcCCCCcd', 'dCcCCcdd', 'dCcCCcdd', 'dCcCCcdd', 'dCcCCcdd', 'dCcCCcdd', 'dCcCCcdd', 'dCcCCcdd', 'dDdDDdDD', 'YyYyYyYu', 'UuuUuuUU'])
    for face in 'rl':
        b.map(face, ['YCCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'dDDD', 'YyyU', 'UuuU'])
    b.map('t', ['CcCCCCcd', 'CcCCCCcd', 'CcCCCCcd', 'dDdDDdDD'])
    a = s.arm
    a.shade('coat')
    for face in 'frbl':
        a.map(face, ['GgGb', 'GLgb', 'gGgb', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'dDDd', 'YyyU', 'YyyU', 'UuuU'])
    a.map('t', ['GLgb', 'GgGb', 'gGbb', 'bbBB'])
    w = s.waist
    w.shade('coat')
    for face in 'fb':
        w.map(face, ['dDdDDdDD', 'CcCCCcCd', 'CcCYyCCd', 'CcCCCcCd', 'CcCCCcCd', 'dDdDDdDD'], y=6)
    for face in 'rl':
        w.map(face, ['dDDD', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'dDDD'], y=6)
    g = s.leg
    g.shade('coat')
    for face in 'frbl':
        g.map(face, ['dDDd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'CcCd', 'dDDd', 'YyyU', 'UuuU'])
    f = s.foot
    f.shade('coat')
    for face in 'frbl':
        f.map(face, ['CccD', 'CccD', 'YyyU', 'YyyU', 'YuuU', 'UUUU'], y=6)
    f.map('f', ['CccD', 'CccD', 'YyyU', 'YLyU', 'YuuU', 'UUUU'], y=6)
    f.map('u', ['UUUU', 'UuuU', 'UuuU', 'UUUU'])


# Who is still out here.

@humanoid('spyhole_squinter')
def squinter(s):
    """One of the people sent to look: a dressing gown gone grey, one eye shut tight and the other opened wide, with a hand held up to it."""
    s.ramp('gown', ['8A93A8', '646E86', '45506A', '2A3248'], 'AaBb')
    s.ramp('skin', ['E4D0BC', 'C4AA94', '98806C'], 'HhJ')
    s.ramp('eye', ['FFFFFF', 'E4E4DC', 'B8B8B0'], 'Eef')
    s.dot('K', 0x14110F)
    s.cover('gown')
    s.body.vline('f', 3, 0, 12, 'B').vline('f', 4, 0, 12, 'B').rect('f', 0, 7, 8, 8, 'b')
    s.arm.shade('gown', tone=1)
    s.leg.shade('gown', tone=2)
    s.head.shade('skin')
    s.head.hline('f', 3, 1, 3, 'J')
    s.head.rect('f', 4, 2, 7, 5, 'E').rect('f', 5, 3, 7, 5, 'K').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(2.6, 0.4, 4.4, 2.6, 3.0, 1.2, 'C4AA94')
    k.at(1.2, 0.6, 4.4, 0.8, 2.4, 1.0, 'C4AA94')


@humanoid('spyhole_bystander')
def bystander(s):
    """A neighbour come out to see: a cardigan buttoned wrong, pink curlers in the hair and eyes as round and white as an egg."""
    s.ramp('wool', ['A8C48A', '7EA062', '58783E', '3A5426'], 'WwxX')
    s.ramp('skin', ['E8D4C0', 'C8AE98', '9C826E'], 'HhJ')
    s.ramp('eye', ['FFFFFF', 'E8E8E0', 'B8B8B0'], 'Eef')
    s.dot('K', 0x14110F)
    s.dot('P', 0xE8A0B8)
    s.cover('wool')
    s.body.vline('f', 3, 0, 12, 'X').rect('f', 5, 2, 6, 3, 'E').rect('f', 2, 5, 3, 6, 'E').rect('f', 5, 8, 6, 9, 'E')
    s.arm.shade('wool', tone=1)
    s.leg.shade('wool', tone=3)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 4, 6, 'E').rect('f', 4, 3, 7, 6, 'E').rect('f', 2, 4, 3, 5, 'K').rect('f', 5, 4, 6, 5, 'K').hline('f', 7, 3, 5, 'J')
    k = s.kit
    for x in (-3.2, 0, 3.2):
        k.at(x, 4.2, 1.6, 2.2, 2.2, 2.2, 'E8A0B8')
    k.at(0, 4.0, 0, 8.8, 1.4, 8.8, '9A8A7A')


@humanoid('spyhole_caller')
def caller(s):
    """Whoever is at the door: a long dark coat and a hat pulled down, a clipboard held flat to the chest and a face that is never quite where it was."""
    s.ramp('coat', ['5A5F6C', '3E424E', '2A2D36', '16181E'], 'CcdD')
    s.ramp('skin', ['D8C8B8', 'B4A290', '8A7A68'], 'HhJ')
    s.ramp('brass', ['F1D98C', 'C8A24A', '94722A'], 'YyU')
    s.dot('K', 0x14110F)
    s.dot('P', 0xE8E4D8)
    s.cover('coat')
    s.body.vline('f', 4, 0, 12, 'D').rect('f', 1, 3, 7, 7, 'c').hline('f', 1, 1, 7, 'Y')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'K').rect('f', 5, 3, 7, 4, 'K').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.6, 0, 11.0, 0.8, 11.0, '16181E')
    k.at(0, 5.8, 0, 7.0, 2.0, 7.0, '16181E')
    k.at(0, 5.2, 0, 7.2, 0.6, 7.2, 'C8A24A')
    k.at(0, -8.0, 4.6, 5.6, 7.0, 0.8, 'E8E4D8')
    k.at(0, -4.6, 4.6, 2.4, 0.8, 0.9, 'C8A24A')


# The places are drawn in places_spyhole.py.

import places_spyhole  # noqa: E402

places_spyhole.draw(c)
