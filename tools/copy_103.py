"""Copy 103, Static: a channel that will not tune in. Grey snow and a faint green phosphor, with the three colours of a bad picture showing at the edges."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('103')
c.world(sky=0x9AA6AA, fog=0xB8C2C4, clouds=0xDDE2E2, cloud_height=300, fog_end=270, sun_at=72, daylight=0.9, stars=0.8, sunlight=0xE8F0F0, light=0x30383A,
        music='minecraft:music.game', particle='white_ash', chance=0.003)
c.biome('snow_field', grass=0xE2E8E8, water=0x9AB4B4, sky=0xB0BABC, fog=0xCDD5D6, particle='white_ash', chance=0.01, temp=0.2)
c.biome('test_card', grass=0xCFE0D0, water=0x8CB0C0, sky=0xA8B8C8, fog=0xC4D0DA, particle='end_rod', chance=0.002, temp=0.5)
c.biome('ghost_hills', grass=0xC8D0D8, water=0x8AA0B4, sky=0x9CA4B0, fog=0xB4BCC8, fog_end=190, particle='white_ash', chance=0.006, temp=0.4)
c.biome('hum_bars', grass=0xB0B8B4, water=0x7C9094, sky=0x8C9496, fog=0xA4ACAC, fog_end=170, particle='ash', chance=0.005, temp=0.6)

c.ground('static_snow', 'static', 0xDCE0E0, accent=0x8C9498, second=0xFFFFFF)
c.ground('raster_rock', 'strata', 0x4A5258, accent=0x6C767C, second=0x363C40)
c.ground('scan_block', 'lines', 0x20282C, accent=0x6CF0F0, second=0x9AB0A8)
c.ore('noisestone', 0xC4CCD0, 'flake', 'flakes', 'bead', host='raster_rock')
c.ore('bandwidth', 0xE05AC0, 'bar', 'twins', 'rod', host='static_snow')
c.ore('phosphor', 0x6CFF8E, 'star', 'shards', 'gem', host='raster_rock')
c.ore('snowglass', 0xD4F0FF, 'shard', 'crust', 'disc', host='scan_block')


def coin():
    """A round plate with a wave running across it that never repeats exactly."""
    rows = []
    for y in range(16):
        row = ''
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d > 6.9:
                row += '.'
            elif d > 5.9:
                row += '2' if y < 8 else '5'
            elif abs(y - (7.5 + 3.4 * math.sin(x / 1.9 + 0.7) * (1 - abs(x - 7.5) / 12))) < 0.85:
                row += 'a'
            else:
                row += '1' if (x + y) % 5 == 0 else '3' if y < 8 else '4'
        rows.append(row)
    return rows


c.icon('carrier_tone', 0xA8B4B8, coin(), a=0x6CF0F0)
c.food('valve_soup', 'bowl', 0xC8A070, a=0xE8C890, b=0xA07848, c=0x7CFFA0)
c.food('snow_jar', 'jar', 0xE8F0F0, a=0xFFFFFF, b=0xC4E8F0, c=0x8AA4AC)

steel = c.mat('c103_steel', 'metal', 0xB4BEC2)
plastic = c.mat('c103_plastic', 'enamel', 0x6E7A7C)
cable = c.mat('c103_cable', 'satin', 0x1C2124)
paper = c.mat('c103_white', 'enamel', 0xF2F4F4)
glassm = c.mat('c103_glass', 'crystal', 0xB8F0F0)
phos = c.mat('c103_phos', 'energy', 0x7CFFA0)
cyang = c.mat('c103_cyan', 'energy', 0x6CF0F0)
magg = c.mat('c103_mag', 'energy', 0xF05AC8)
BAR = [c.mat('c103_bar%d' % i, 'enamel', col) for i, col in enumerate((0xF2F4F4, 0xF0E060, 0x6CF0F0, 0x7CFF8E, 0xF05AC8, 0xF05A5A, 0x5A7CF0))]


@model('vertical_hold', grip=(8, 1), motion='greatsword')
def vertical_hold(m):
    """A blade cut into scan lines that are each a little out of true, with one missing where the picture rolled off, a guard like the top of a set and a knob for a pommel."""
    haft(m, -6, 4, 1.8, cable, plastic, [(-5, -3), (0, 2)])
    m.cone(8, -9.4, -5.8, 2.7, 2.3, plastic, steps=2, facets=10)
    m.box(7.6, -8.6, 5.2, 8.4, -6.6, 6.2, phos, glow=True)
    m.box(4, 4, 6.4, 12, 5.8, 9.6, plastic)
    m.box(2.8, 3.6, 7, 4.4, 6.2, 9, steel)
    m.box(11.6, 3.6, 7, 13.2, 6.2, 9, steel)
    m.box(7.3, 5.8, 8.2, 8.7, 30, 9.0, steel)
    shifts = [0, 0.7, -0.4, 0.8, 0, -0.7, 0.5, 0, -0.5]
    for i in range(9):
        if i == 5:
            continue
        y = 6.2 + i * 2.6
        w = 6.2 - i * 0.34
        m.box(8 - w / 2 + shifts[i], y, 7.2, 8 + w / 2 + shifts[i], y + 1.9, 8.8, paper if i % 2 == 0 else steel)
        m.box(8 - w / 2 + shifts[i], y + 0.9, 7.0, 8 + w / 2 + shifts[i], y + 1.15, 7.2, cyang if i % 2 == 0 else magg, glow=True)
    m.crystal(8, 29.2, 31.8, 1.6, glassm, tip=0.5)


@model('dead_pixel', grip=(8, 1), motion='dagger')
def dead_pixel(m):
    """A short blade whose edge is a staircase of square pixels, and on the very tip the one that stays lit."""
    haft(m, -5, 4, 1.7, cable, plastic, [(-4, -2)], cap=plastic)
    m.box(5.2, 4, 6.8, 10.8, 5.4, 9.2, plastic)
    for i in range(5):
        m.box(6.6 + i * 0.45, 5.4 + i * 2.2, 7.2, 9.6 + i * 0.45, 7.7 + i * 2.2, 8.8, steel)
    m.box(8.3, 16.3, 7.3, 11.1, 18.8, 8.7, phos, glow=True)
    m.box(6.9, 5.4, 7.0, 7.3, 15, 7.2, cyang, glow=True)


bow('ghost_aerial', steel, cable, plastic, accent=glassm, glow=cyang, length=38, style='long', string='white_wool')


@model('burn_in_maul', grip=(8, 0), motion='hammer')
def burn_in_maul(m):
    """The tube of a set on a handle: casing, a screen with a bright cross burned into it that will not clear, and the neck of the tube behind."""
    haft(m, -8, 14, 1.8, 'wood_dark_oak', cable, [(-7, -5), (8, 10)], cap=plastic)
    m.box(2, 14, 4.2, 14, 25, 11.8, plastic)
    m.box(3, 15, 3.8, 13, 24, 4.2, cable)
    m.box(7.2, 16, 3.5, 8.8, 23, 3.9, phos, glow=True)
    m.box(4, 19, 3.5, 12, 20.4, 3.9, phos, glow=True)
    m.box(1.6, 14, 4, 2.4, 25, 12, steel)
    m.box(13.6, 14, 4, 14.4, 25, 12, steel)
    m.cone(8, 25, 29.6, 4.8, 1.8, plastic, steps=3)
    m.box(7.2, 29.6, 7.2, 8.8, 31, 8.8, steel)


@model('rotary_dial', grip=(8, 2), motion='staff')
def rotary_dial(m):
    """A staff with the dial of a telephone on top: a ring with nine finger holes, the stop for the thumb and the cord hanging down the shaft."""
    haft(m, -10, 14, 1.5, 'wood_dark_oak', cable, [(-9, -7), (3, 4)], cap=steel)
    m.box(8.7, -4, 7.5, 9.3, 14, 8.1, cable)
    m.ring(8, 22, 6.6, 1.5, 1.8, plastic, segs=14)
    for i in range(9):
        a = math.radians(40 + i * 30)
        x, y = 8 + math.cos(a) * 4.2, 22 + math.sin(a) * 4.2
        m.box(x - 0.8, y - 0.8, 7.1, x + 0.8, y + 0.8, 8.9, glassm)
    m.box(6.8, 20.8, 7.2, 9.2, 23.2, 8.8, steel)
    m.box(11.6, 16.2, 7.1, 13.6, 18, 8.9, steel)
    m.box(7, 14, 7, 9, 16.4, 9, plastic)
    m.box(7.6, 28.4, 7.6, 8.4, 30.4, 8.4, phos, glow=True)


pickaxe('aerial_pick', steel, 'wood_dark_oak', plastic, accent=glassm, length=22, style='straight')
toolaxe('cable_axe', steel, 'wood_dark_oak', cable, accent=plastic, length=21, style='hatchet')
shovel('tube_spade', plastic, 'wood_dark_oak', steel, length=24, style='square')
hoe('scan_hoe', steel, 'wood_dark_oak', plastic, length=24, style='hoe')
fishing_rod('coax_rod', steel, cable, plastic, accent=glassm, glow=phos, length=36, style='reel')


@model('hold_knob', kind='block')
def hold_knob(m):
    m.cone(8, 1, 3, 5.4, 5.0, plastic, steps=1, facets=12)
    m.cone(8, 3, 8.6, 3.4, 2.9, steel, steps=3, facets=12)
    m.box(7.5, 7.6, 3.6, 8.5, 8.8, 8, phos, glow=True)
    for a in range(0, 360, 45):
        m.box(8 + math.cos(math.radians(a)) * 5.9 - 0.4, 3.0, 8 + math.sin(math.radians(a)) * 5.9 - 0.4, 8 + math.cos(math.radians(a)) * 5.9 + 0.4, 3.8, 8 + math.sin(math.radians(a)) * 5.9 + 0.4, cable)


@model('colour_bar_card', kind='block')
def colour_bar_card(m):
    m.box(2, 1, 7.3, 14, 15, 8.7, paper)
    for i in range(7):
        m.box(2.6 + i * 1.6, 5, 7.1, 4.0 + i * 1.6, 14.4, 7.3, BAR[i])
    m.box(2.6, 2, 7.1, 13.4, 4.4, 7.3, cable)
    m.box(10, 2.6, 7.0, 12.8, 3.6, 7.1, phos, glow=True)


@model('lost_remote', kind='block')
def lost_remote(m):
    m.box(5, 1, 6.4, 11, 15, 9.6, plastic)
    m.box(5.4, 11.2, 6.2, 10.6, 13.8, 6.4, cable)
    for r in range(4):
        for k in range(2):
            m.box(5.9 + k * 2.4, 2.2 + r * 2, 6.1, 7.7 + k * 2.4, 3.6 + r * 2, 6.4, steel)
    m.box(9.3, 10.2, 6.0, 10.5, 11, 6.4, magg, glow=True)
    m.box(9.3, 2.2, 6.0, 10.5, 3.6, 6.4, phos, glow=True)
    m.box(7.2, 14.8, 7.2, 8.8, 15.8, 8.8, cable)


@model('scanline_helmet', kind='worn', gui=ICON_VIEW)
def scanline_helmet(m):
    """A television for a helm, with a corner knocked out of the casing, a face of snow on the screen, a strip of colour bars along the bottom and two aerials."""
    m.box(5.4, 2.6, 0.8, 15.2, 13.4, 15.2, plastic)
    m.box(0.6, 6.4, 0.8, 5.4, 13.4, 15.2, plastic)
    m.box(1.6, 7.4, 0.4, 14.4, 12.6, 1, cable)
    m.box(5.8, 3.6, 0.4, 14.4, 7.4, 1, cable)
    for i, y in enumerate((8.4, 10.0, 11.6)):
        m.box(1.6, y, 0.2, 14.4, y + 0.5, 0.5, phos if i % 2 == 0 else glassm, glow=i % 2 == 0)
    for i in range(7):
        m.box(5.8 + i * 1.2, 4.0, 0.2, 6.9 + i * 1.2, 5.6, 0.5, BAR[i])
    m.box(0.8, 13.4, 3, 15.2, 14.8, 13, steel)
    for sx, tip in ((4.4, 1.2), (11.6, 14.8)):
        m.beam((8, 14.8, 8), (tip, 25.5, 8), 0.9, 0.9, steel)
        m.box(tip - 0.7, 25.2, 7.3, tip + 0.7, 26.6, 8.7, phos, glow=True)


@model('scanline_chestplate', kind='worn', gui=ICON_VIEW)
def scanline_chestplate(m):
    """A chest of grey plate with a strip of colour bars across it, a pauldron on one side only, rows that have slipped and three bars of the signal standing up behind."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, plastic)
    m.box(3.8, 2.4, 5.2, 12.2, 3.9, 10.8, steel)
    for i in range(8):
        m.box(4.2 + i * 0.95, 8.0, 5.0, 5.15 + i * 0.95, 10.4, 5.4, BAR[i % 7] if i < 7 else cable)
    for y in (5, 6.6, 11):
        m.box(4, y, 5.0, 12, y + 0.5, 5.4, cable)
    m.box(5.6, 6.0, 5.0, 12, 6.5, 5.4, steel)
    m.box(1, 9.6, 4.8, 4.2, 14, 11.2, plastic)
    m.box(0.8, 9.2, 4.6, 4.4, 10.4, 11.4, steel)
    m.box(11.8, 11.4, 4.8, 15, 14, 11.2, plastic)
    for i, top in enumerate((17, 12.5, 8)):
        m.box(5 + i * 2.2, 3, 10.6, 6.4 + i * 2.2, top, 11.8, BAR[i * 2 + 1] if i != 1 else cyang)
    m.box(10.4, 3, 10.6, 11.8, 5.5, 11.8, magg, glow=True)


icons('scanline', pieces=('leggings', 'boots'), main=plastic, trim=steel, dark=cable, accent=paper, lit=phos, legs='full', boots='shoes')


@armor('scanline')
def scanline(s):
    """Grey plate with the scan lines still running: a television for a helm, a chest of colour bars in a strip with two rows that have slipped, one arm short and a curtain of signal bars hung behind with gaps in it. A corner is gone from the helm and a band from the legs."""
    s.ramp('tube', ['E8ECEC', 'B8C2C4', '7E8A8E', '465156'], 'TtuU')
    s.ramp('ink', ['3C464A', '242C30', '12171A'], 'KkQ')
    for ch, col in (('w', 'F8FFFF'), ('y', 'F0E060'), ('c', '6CF0F0'), ('g', '7CFFA0'), ('m', 'F05AC8'), ('r', 'F05A5A'), ('b', '5A7CF0')):
        s.dot(ch, col)

    def lines(part, faces, ys, ref='k'):
        for face in faces:
            w = part.size(face)[0]
            for y in ys:
                part.hline(face, y, 0, w - 1, ref)

    h = s.head
    h.shade('tube')
    h.map('f', ['TTTTTTTT', 'TkwkKkwT', 'TKkwkkKT', 'TkkKwkkT', 'TwkkKwkT', 'TycgmrbT', 'ttuuuutt', '..uUuUUU'])
    for face in 'rl':
        h.shade('tube', faces=face)
        lines(h, face, (1, 3, 5))
    h.shade('tube', faces='b')
    lines(h, 'b', (1, 3, 5, 7))
    h.clear('b', 4, 5, 7, 7)
    h.map('t', ['TTTTTTTT', 'TttttttT', 'TtKttKtT', 'TttttttT', 'TttttttT', 'Tttttttt', 'TttttttT', 'UuuuuuuU'])
    s.hat.map('t', ['........', '..K..K..', '...K.K..', '....KK..', '........', '........', '........', '........'])
    s.hat.map('f', ['..K..K..', '........', '........', '........', '........', '........', '........', '........'])

    b = s.body
    b.shade('tube')
    lines(b, 'frbl', range(1, 12, 2))
    for x, ch in enumerate('wycgmrbK'):
        b.put('f', x, 3, ch)
        b.put('f', x, 4, ch)
    b.hline('f', 5, 0, 7, 'Q')
    b.map('f', ['uuuTTTtt', 'ttuuuTTT'], y=7)
    b.clear('f', 5, 9, 7, 11)
    b.put('f', 0, 0, None)
    b.put('f', 7, 0, None)
    b.map('b', ['TTTTTTTT'], y=0)
    for x in (1, 3, 5, 6):
        b.put('b', x, 9, 'K')

    a = s.arm
    a.shade('tube')
    lines(a, 'frbl', range(1, 12, 2))
    for face in 'frbl':
        a.clear(face, 0, 7, 3, 7)
    for face in 'fb':
        for x, ch in enumerate('wycg'):
            a.put(face, x, 0, ch)

    w = s.waist
    w.shade('tube')
    lines(w, 'fbrl', range(7, 12, 2))
    w.hline('f', 6, 0, 7, 'Q')
    w.hline('b', 6, 0, 7, 'Q')
    w.clear('f', 0, 11, 2, 11)

    g = s.leg
    g.shade('tube')
    lines(g, 'frbl', range(1, 12, 2))
    for face in 'frbl':
        g.clear(face, 0, 5, 3, 5)
    for x, ch in enumerate('ybmr'):
        g.put('f', x, 0, ch)

    f = s.foot
    f.shade('tube')
    for face in 'frbl':
        lines(f, face, (7, 9), 'k')
        f.hline(face, 11, 0, 3, 'Q')
    f.map('f', ['KkkK', 'kwwk'], y=8)
    f.map('u', ['QQQQ', 'QkkQ', 'QkkQ', 'QQQQ'])

    # The curtain behind: ten columns of signal, three of them gone and the rest cut to different lengths, each column one colour with the lines running through it.
    lens = [20, 20, 13, 13, 0, 17, 17, 9, 9, 0]
    copykit.armor_tool.WING_SHAPES['scan_bars'] = [''.join('#' if y < lens[x] else '.' for x in range(10)) for y in range(20)]
    wings(s, 'tube', 'scan_bars', lining='ink', edge='ink')
    k = s.wing
    hues = ['w', 'w', 'y', 'y', None, 'c', 'c', 'm', 'm', None]
    for x in range(10):
        if not hues[x]:
            continue
        for y in range(lens[x]):
            k.put('b', x, y, 'K' if y % 3 == 2 else hues[x])
            k.put('f', 9 - x, y, 'Q' if y % 2 else 'k')


# Who is still on the channel.

@humanoid('static_viewer')
def viewer(s):
    """Somebody who sat down to watch and went on watching: a grey dressing gown, a blanket round the shoulders and a television where the head was."""
    s.ramp('gown', ['9AA4A6', '78848A', '55626A', '343E44'], 'GgnN')
    s.ramp('blanket', ['C8B49C', 'A08C78', '786858'], 'BbX')
    s.ramp('skin', ['D0CCC4', 'A8A49C', '807C76'], 'Hhj')
    s.cover('gown')
    s.body.rect('f', 0, 0, 8, 2, 'B').rect('f', 0, 3, 8, 3, 'X').rect('f', 3, 5, 5, 11, 'N')
    s.arm.shade('gown', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['BbBb', 'XXXX', '____', '____', '____', '____', '____', '____', '____', '____', 'HHHH', 'hhhh'])
    s.leg.shade('gown', tone=2)
    s.head.shade('gown')
    k = s.kit
    k.at(0, 0.4, 0, 10.6, 9.8, 10.6, '56626A')
    k.at(0, 0.4, 5.4, 8.4, 7, 0.6, '161C1E')
    k.at(0, 0.4, 5.8, 7, 0.5, 0.2, '7CFFA0', glow=True)
    k.at(0, 2.2, 5.8, 7, 0.5, 0.2, '9AB0A8')
    k.at(-2, -1.2, 5.8, 1.2, 1.2, 0.2, 'F8FFFF')
    k.at(1.6, -0.2, 5.8, 1.2, 1.2, 0.2, 'F8FFFF')
    k.at(0, -3.6, 5.8, 6, 0.8, 0.2, 'F0E060')
    k.at(-2.6, 7.2, 0, 0.6, 5.6, 0.6, 'C8D0D2', rot=('z', 24))
    k.at(2.6, 7.2, 0, 0.6, 5.6, 0.6, 'C8D0D2', rot=('z', -24))
    k.at(0, 4.8, 0, 10.6, 0.8, 10.6, '7E8A8E')


@humanoid('static_ghost')
def ghost(s):
    """What the picture left behind: a thin grey figure with its own outline doubled, one edge in cyan and the other in magenta, and two aerials for ears."""
    s.ramp('snow', ['F4F6F6', 'C8D0D2', '8C969A', '5A6468'], 'SsZz')
    s.ramp('skin', ['D8DCDC', 'AEB4B4', '868C8C'], 'Hhj')
    s.cover('snow')
    for part in (s.body, s.arm, s.leg):
        part.shade('snow')
    for y in range(0, 12, 2):
        s.body.hline('f', y, 0, 7, 's')
        s.leg.hline('f', y, 0, 3, 'Z')
    s.leg.shade('snow', tone=1)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'z').rect('f', 5, 3, 7, 4, 'z').hline('f', 6, 2, 6, 'j')
    s.dot('C', '6CF0F0')
    s.dot('M', 'F05AC8')
    s.face('skin', ink='z', mouth=None)
    s.head.hline('f', 2, 0, 8, 'h').hline('f', 4, 0, 8, 'h').hline('f', 6, 0, 8, 'h').dots('f', 'z', (2, 6), (3, 7), (4, 6), (5, 7))
    s.head.vline('f', 0, 2, 8, 'C').vline('f', 7, 2, 8, 'M')
    s.body.rect('f', 1, 2, 7, 3, 'S').rect('f', 4, 5, 8, 6, 'Z').vline('f', 0, 0, 12, 'C').vline('f', 7, 0, 12, 'M')
    s.arm.vline('f', 0, 0, 12, 'C').vline('f', 3, 0, 12, 'M')
    s.leg.vline('f', 0, 0, 12, 'C').vline('f', 3, 0, 12, 'M')
    k = s.kit
    k.at(-5.3, 0.4, 0, 0.8, 9, 8, '6CF0F0')
    k.at(5.3, 0.4, 0, 0.8, 9, 8, 'F05AC8')
    k.at(-2.8, 7.6, 0, 0.6, 7, 0.6, 'C8D0D2', rot=('z', 20))
    k.at(2.8, 7.6, 0, 0.6, 7, 0.6, 'C8D0D2', rot=('z', -20))
    k.at(-4.4, 11.4, 0, 1.6, 0.6, 0.6, '7CFFA0', glow=True, rot=('z', 20))
    k.at(4.4, 11.4, 0, 1.6, 0.6, 0.6, '7CFFA0', glow=True, rot=('z', -20))


@humanoid('static_cutter')
def cutter(s):
    """The one who edits. A long black smock, a mask of white snow with the eyes set off to one side as if they had been cut in later, and strips of film over both shoulders."""
    s.ramp('smock', ['5A6468', '3A4448', '242C30', '12171A'], 'MmoO')
    s.ramp('snow', ['F4F6F6', 'C8D0D2', '8C969A'], 'SsZ')
    s.ramp('skin', ['D0D4D4', 'A8ACAC', '808484'], 'Hhj')
    s.cover('smock')
    s.body.vline('f', 3, 0, 12, 'm').vline('f', 4, 0, 12, 'm').rect('f', 0, 6, 8, 6, 'O')
    s.arm.shade('smock', tone=1)
    s.leg.shade('smock', tone=2)
    s.head.shade('snow')
    s.head.rect('f', 0, 0, 8, 0, 'Z').rect('f', 2, 3, 3, 4, 'O').rect('f', 5, 4, 6, 5, 'O').hline('f', 6, 2, 5, 'j')
    k = s.kit
    for sign in (-1, 1):
        k.at(sign * 4.6, -4.5, 0.6, 1.8, 14, 4.8, '12171A')
        for i in range(5):
            k.at(sign * 4.6, -9.2 + i * 2.7, 3.1, 1.2, 1.4, 0.3, 'F0E060' if i % 2 else '6CF0F0')
    k.at(-2.4, 0.6, 4.4, 1.4, 1.2, 0.4, 'F05AC8', glow=True)
    k.at(2.2, -0.4, 4.4, 1.4, 1.2, 0.4, '6CF0F0', glow=True)


# The ones that are drawn anew. places_static.py has them.

import places_static  # noqa: E402

places_static.draw(c)
