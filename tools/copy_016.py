"""Copy 16, Saltglass: a listening post under a low white sun. Salt white, glass blue and the brown of old tape, with brass on every pipe."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('16')
c.world(sky=0xCFE8EE, fog=0xE6F1F3, clouds=0xFFFFFF, cloud_height=320, fog_end=300, sun_at=68, daylight=0.95, stars=0.0, sunlight=0xFFF1DA, light=0x2E383C,
        music='minecraft:music.game', particle='white_ash', chance=0.002)
c.biome('salt_flat', grass=0xEDEFEA, water=0x6FD0D8, sky=0xD2E8F0, fog=0xEAF2F4, particle='white_ash', chance=0.004, temp=0.9)
c.biome('glass_dunes', grass=0xBFE0DC, water=0x58B8C8, sky=0xBCE0EE, fog=0xDDEEF0, particle='end_rod', chance=0.002, temp=1.1)
c.biome('singing_spires', grass=0xA8D8DC, water=0x58B0C4, sky=0xA8D4E4, fog=0xC4E0E8, fog_end=150, particle='note', chance=0.004, temp=0.6)
c.biome('tape_drifts', grass=0xCDBFA8, water=0x6A5A48, sky=0xD8D0C4, fog=0xE6DED0, particle='ash', chance=0.004, temp=0.8)

c.ground('salt_crust', 'crackle', 0xEFEFEA, accent=0xCFD8D8)
c.ground('rock_salt', 'strata', 0xE0D2CC, accent=0xC9A59C, second=0xF2ECEA)
c.ground('dune_glass', 'sand', 0xCFE4E0, accent=0xF4FFFF)
c.ground('spire_glass', 'shards', 0x9ADCE4, accent=0xE8FFFF, second=0x5CA8BC)
c.ore('saltglass', 0xBFEFF2, 'shard', 'shards', 'plate', host='rock_salt')
c.ore('chime_quartz', 0xF0E8FF, 'bar', 'twins', 'rod', host='rock_salt')
c.ore('fulgur', 0xFFE066, 'hook', 'curl', 'coil', host='dune_glass')
c.ore('whitelye', 0xFFFFFF, 'drop', 'flakes', 'bead', host='salt_crust')
c.icon('low_note_reed', 0xC4A058, ['', '', '.......33', '......3113', '.....31123', '.....3112', '....31123', '....3112', '...31123', '...3112k', '..31123k', '..3112k', '.31123', '.3112', '.312', '.33'],
       k=0x3A2E1E)
c.food('salt_tablet', 'tablet', 0xEFF2F0, a=0xFFFFFF, b=0xC4D8DC, c=0x8AA4AC)
c.food('brine_tonic', 'flask', 0xBFEFF2, a=0xA8E4EC, b=0xE8FFFF, c=0x5CA0B0)

glassm = c.mat('c16_glass', 'crystal', 0xBFEFF2)
brass = c.mat('c16_brass', 'metal', 0xC8A058)
tape = c.mat('c16_tape', 'satin', 0x3A2A20)
salt = c.mat('c16_salt', 'enamel', 0xF2F4F2)
leather = c.mat('c16_leather', 'leather', 0x6A4A32)
wax = c.mat('c16_wax', 'clay', 0xE8D8A0)
glow = c.mat('c16_hum', 'energy', 0x9CF0FF)


@model('tuning_blade', grip=(8, 1), motion='greatsword')
def tuning_blade(m):
    """A tuning fork with a guard and a grip. The prongs are glass and the gap between them is lit, since it is the part that rings."""
    haft(m, -6, 4, 1.8, leather, brass, [(-5, -3), (0, 2)])
    m.box(5.2, 4, 7, 10.8, 5.2, 9, brass)
    m.box(7.2, 5.2, 7.2, 8.8, 11.5, 8.8, 'steel')
    m.arc(8, 12.4, 1.9, 180, 360, 1.3, 1.7, 'steel')
    m.box(5.2, 12.4, 7.1, 6.8, 30, 8.9, glassm)
    m.box(9.2, 12.4, 7.1, 10.8, 30, 8.9, glassm)
    m.box(5.0, 30, 7, 7.0, 31.2, 9, brass)
    m.box(9.0, 30, 7, 11.0, 31.2, 9, brass)
    m.box(7.7, 15, 7.7, 8.3, 28, 8.3, glow, glow=True)


@model('pipe_lance', grip=(8, 6), motion='polearm')
def pipe_lance(m):
    """One long pipe with a mouth cut in its side, a short bank of pipes at the heel and a glass point at the far end."""
    m.box(7, -12, 7, 9, 24, 9, glassm)
    for y in (-8, 0, 8, 16):
        m.box(6.6, y, 6.6, 9.4, y + 1, 9.4, brass)
    m.box(7.3, 3, 6.7, 8.7, 6, 7, tape)
    m.box(7.1, 6, 6.6, 8.9, 6.6, 7.1, brass)
    m.box(5, -14, 7.3, 6.4, -6, 8.7, glassm)
    m.box(9.6, -14, 7.3, 11, -9, 8.7, glassm)
    m.box(6.8, 23.6, 6.8, 9.2, 24.2, 9.2, tape)
    m.crystal(8, 24.2, 31, 1.5, glassm, tip=0.6)
    m.box(7.6, 8, 7.6, 8.4, 22, 8.4, glow, glow=True)


bow('aeolian_bow', glassm, brass, tape, accent=brass, glow=glow, length=36, style='long', string='white_wool')


@model('bellows_maul', grip=(8, 0), motion='hammer')
def bellows_maul(m):
    """A bellows on a handle: two boards and pleated leather between them, with the nozzle left on the end."""
    haft(m, -8, 14, 1.8, 'wood_dark_oak', brass, [(-7, -5), (8, 10)], cap=brass)
    m.box(3, 14, 5, 13, 15.4, 11, 'wood_dark_oak')
    for i in range(5):
        y = 15.4 + i * 1.8
        m.box(4.2, y, 5.6, 11.8, y + 1.4, 10.4, leather if i % 2 else tape)
        m.box(3.6, y + 1.4, 5.2, 12.4, y + 1.8, 10.8, 'wood_dark_oak') if i % 2 else None
    m.box(3, 24.4, 5, 13, 25.8, 11, 'wood_dark_oak')
    m.cone(8, 25.8, 31.5, 2.2, 0.8, brass, steps=3)
    m.box(7.5, 28, 7.5, 8.5, 31, 8.5, glow, glow=True)
    m.box(12.6, 12, 7.2, 14, 14.6, 8.8, brass)


@model('ear_trumpet', grip=(8, 2), motion='staff')
def ear_trumpet(m):
    """A horn on a staff with the bell turned up, a glass point inside it and a ring of brass round the throat."""
    haft(m, -10, 12, 1.5, 'wood_dark_oak', brass, [(-9, -7), (4, 5)])
    m.cone(8, 12, 28, 1.2, 6.4, brass, steps=7, facets=10)
    m.cone(8, 27.4, 28.2, 5.6, 5.6, tape, steps=1, facets=10)
    m.cone(8, 19, 19.9, 3.4, 3.4, glassm, steps=1, facets=10)
    m.crystal(8, 22, 27.8, 1.5, glassm, tip=0.3)
    m.box(7.6, 22, 7.6, 8.4, 26, 8.4, glow, glow=True)


pickaxe('sounding_pick', glassm, 'wood_dark_oak', brass, accent=brass, length=22, style='straight')
toolaxe('reed_axe', glassm, 'wood_birch', brass, accent=salt, length=21, style='hatchet')
shovel('brine_spade', salt, 'wood_dark_oak', brass, length=24, style='scoop')
hoe('salt_rake', 'steel', 'wood_birch', brass, length=24, style='hoe')
fishing_rod('tape_rod', 'wood_bamboo', tape, brass, accent=glow, length=36, style='reel')


@model('wax_plug', kind='block')
def wax_plug(m):
    m.cone(8, 1, 8, 3.6, 1.4, wax, steps=4)
    m.box(6.8, 8, 6.8, 9.2, 8.8, 9.2, wax)
    m.box(7.7, 8.8, 7.7, 8.3, 12.6, 8.3, tape)
    m.box(7.6, 3, 7.6, 8.4, 3.8, 8.4, glow, glow=True)


@model('spare_reel', kind='block')
def spare_reel(m):
    m.box(2.4, 1, 2.4, 13.6, 2.2, 13.6, 'steel')
    m.cone(8, 2.2, 3.4, 5.4, 5.4, 'steel', steps=1, facets=12)
    m.cone(8, 3.4, 4.6, 4.4, 4.4, tape, steps=1, facets=12)
    m.cone(8, 4.6, 5.8, 5.4, 5.4, 'steel', steps=1, facets=12)
    m.box(7.4, 5.8, 7.4, 8.6, 6.4, 8.6, brass)
    m.box(12, 2.2, 7, 14, 3, 9, glow, glow=True)


@model('wind_whistle', kind='block')
def wind_whistle(m):
    m.cone(8, 1, 3, 4.6, 5.4, salt, steps=2)
    m.cone(8, 3, 8.6, 5.4, 3.0, salt, steps=4, lean=1.4)
    m.cone(8, 8.6, 10, 3.0, 1.4, brass, steps=2, lean=2.2)
    m.box(7.2, 3.6, 3.6, 8.8, 5, 4.4, tape)
    m.box(7.6, 4, 3.4, 8.4, 4.6, 3.8, glow, glow=True)


@model('pipeglass_helmet', kind='worn', gui=ICON_VIEW)
def pipeglass_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 12.4, 15.2, glassm)
    m.box(0.5, 10.4, 0.5, 15.5, 12.0, 15.5, brass)
    m.box(2.8, 7.2, 0.6, 13.2, 10.0, 1, tape)
    m.box(3.6, 7.6, 0.4, 5.6, 9.2, 0.8, glow, glow=True)
    m.box(10.4, 7.6, 0.4, 12.4, 9.2, 0.8, glow, glow=True)
    for i, x in enumerate((3.0, 5.5, 8.0, 10.5, 13.0)):
        top = 20 + (2 - abs(i - 2)) * 3
        m.crystal(x, 12, top, 1.1, glassm, tip=0.25, lean=(i - 2) * 1.4, facets=6)
        m.box(x - 0.9, 12, 7, x + 0.9, 13, 9, brass)


@model('pipeglass_chestplate', kind='worn', gui=ICON_VIEW)
def pipeglass_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, 'wood_dark_oak')
    m.box(3.8, 2.4, 5.2, 12.2, 3.9, 10.8, brass)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, 'wood_dark_oak')
        m.box(x0 - 0.2, 9.2, 4.6, x1 + 0.2, 10.4, 11.4, brass)
        m.crystal((x0 + x1) / 2, 14, 19, 0.9, glassm, tip=0.3, facets=6)
    for i, x in enumerate((4.6, 6.2, 7.8, 9.4, 11.0)):
        top = 11 + (2 - abs(i - 2)) * 1.5 + 1
        m.crystal(x, 4, top, 0.8, glassm, zc=4.9, tip=0.2, lean=(i - 2) * 0.6, facets=6)
    m.box(6.8, 7, 4.6, 9.2, 8.4, 5, tape)


icons('pipeglass', pieces=('leggings', 'boots'), main=glassm, trim=brass, dark=tape, accent=salt, lit=glow, legs='full', boots='tall')


@armor('pipeglass')
def pipeglass(s):
    """A windchest of dark wood and brass with the pipes standing up out of it: one fan across the breast, a single tall pipe on each
    shoulder, a crest of five over a glass helm and a second fan of pipes folded out behind like a pair of wings."""
    s.ramp('glass', ['F4FFFF', 'C4EEF2', '86C8D4', '4A94A8'], 'GgvV')
    s.ramp('wood', ['7A6650', '564632', '3A2E1E', '1E160C'], 'WwoO')
    s.ramp('brass', ['F2DC98', 'C4A058', '80622C'], 'BbN')
    s.dot('L', 0xB4FAFF)

    def pipe(part, face, x, w, top, bottom, mouth=True):
        for y in range(top, bottom + 1):
            for dx in range(w):
                if y == top:
                    ch = 'B'
                elif y == bottom:
                    ch = 'V'
                elif mouth and y == bottom - 3 and w >= 2:
                    ch = 'O'
                elif mouth and y == bottom - 4 and w >= 2:
                    ch = 'N'
                else:
                    ch = 'G' if dx == 0 else 'v' if dx == w - 1 else 'g'
                part.put(face, x + dx, y, ch)

    h = s.head
    h.shade('glass')
    h.map('f', ['BbBbbBbN', 'GgGggGgv', 'GgvggvgV', 'OLOOOOLO', 'OOOOOOOO', 'GgvggvgV', 'bNbNbNbN', 'OgOgOgOg'])
    h.map('r', ['BbBbbBbN', 'GgGGgGgv', 'GgGGgvgV', 'GgvgVvgV', 'GgGGgvgV', 'GgvgVvgV', 'bNbNbNbN', 'OgOgOgOg'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['BbBbbBbN', 'GgGggGgv', 'GgGggGgv', 'GgGggGgv', 'GgGggGgv', 'GgGggGgv', 'bNbNbNbN', 'OgOgOgOg'])
    h.map('t', ['BbbbbbbN'] + ['GgvBbGgv'] * 6 + ['NbbbbbbN'])
    # The crest: five pipes stood up round the crown in a fan, tallest in the middle.
    s.hat.map('f', ['..G.G.G.', '.GgGgGgv', 'GgvgvgvV', 'BbBbbBbN', '........', '........', '........', '........'])
    s.hat.map('r', ['..G.G.G.', '.GgGgGgv', 'GgvgvgvV', 'BbBbbBbN', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['..G.G.G.', '.GgGgGgv', 'GgvgvgvV', 'BbBbbBbN', '........', '........', '........', '........'])
    s.hat.map('t', ['.BBBBBB.', 'BGgvgGgB', 'BGgvgGgB', 'BGgvgGgB', 'BGgvgGgB', 'BGgvgGgB', 'BGgvgGgB', '.BBBBBB.'])

    b = s.body
    b.shade('wood')
    b.map('f', ['BbbbbbbN'] + ['WwwwwwwO'] * 10 + ['BbBbbBbN'])
    pipe(b, 'f', 0, 2, 1, 10)
    pipe(b, 'f', 2, 2, 3, 10)
    pipe(b, 'f', 4, 2, 3, 10)
    pipe(b, 'f', 6, 2, 1, 10)
    b.map('b', ['BbbbbbbN', 'WwwwwwwO', 'WBwwwBwO', 'WwwwwwwO', 'WbwwwbwO', 'WwwwwwwO', 'WBwwwBwO', 'WwwwwwwO', 'WbwwwbwO', 'WwwwwwwO', 'WwwwwwwO', 'BbBbbBbN'])
    for face in 'rl':
        b.map(face, ['BbbN', 'WwwO', 'WwwO', 'WBwO', 'WwwO', 'WwwO', 'WwwO', 'WBwO', 'WwwO', 'WwwO', 'WwwO', 'BbbN'])
    b.map('t', ['BbbbbbbN', 'WwwwwwwO', 'WwwwwwwO', 'NNNNNNNN'])
    a = s.arm
    a.shade('wood')
    for face in 'frbl':
        a.map(face, ['BbbN', 'WwwO', 'WwwO', 'WwwO', 'BbbN', 'WwwO', 'WwwO', 'WBwO', 'WwwO', 'WwwO', 'bNbN', 'OOOO'])
    pipe(a, 'f', 1, 2, 0, 7)
    pipe(a, 'r', 1, 2, 0, 7)
    a.map('t', ['BGgB', 'GOOv', 'GOOv', 'BvvB'])
    w = s.waist
    w.shade('wood')
    for face in 'fb':
        w.map(face, ['BbbbbbbN', 'WwwwwwwO', 'WBwLLwBO', 'WwwwwwwO', 'WwwwwwwO', 'NNNNNNNN'], y=6)
    w.map('r', ['BbbN', 'WwwO', 'WBwO', 'WwwO', 'WwwO', 'NNNN'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('wood')
    for face in 'frbl':
        g.map(face, ['BbbN'] + ['WwwO'] * 10 + ['bNbN'])
    for face in 'fb':
        pipe(g, face, 0, 2, 2, 9)
        pipe(g, face, 2, 2, 4, 9)
    f = s.foot
    f.shade('wood')
    for face in 'frbl':
        f.map(face, ['BbbN', 'WwwO', 'WBwO', 'WwwO', 'bNbN', 'NNNN'], y=6)
    f.map('f', ['BbbN', 'WLLO', 'WBBO', 'WwwO', 'bNbN', 'NNNN'], y=6)
    f.map('u', ['NNNN', 'NwwN', 'NwwN', 'NNNN'])

    # The fan behind: five pipes, two wide, running from the hinge in lengths that fall away like a hand of cards.
    lens = [20, 17, 14, 11, 8]
    copykit.armor_tool.WING_SHAPES['pipes'] = [''.join('#' if y < lens[x // 2] else '.' for x in range(10)) for y in range(20)]
    wings(s, 'glass', 'pipes', lining='wood', edge='brass')
    k = s.wing
    for p, ln in enumerate(lens):
        for dx in range(2):
            for y in range(ln):
                x = p * 2 + dx
                if y < 2:
                    ch = 'B' if dx == 0 else 'b'
                elif y == ln - 1:
                    ch = 'V'
                elif y in (ln - 5, ln - 4) and ln > 9:
                    ch = 'O' if y == ln - 4 else 'N'
                else:
                    ch = ('G' if dx == 0 else 'v') if p % 2 == 0 else ('g' if dx == 0 else 'V')
                k.put('b', x, y, ch)
                k.put('f', 9 - x, y, 'W' if dx == 0 else 'w')


# Who is still out there.

@humanoid('saltglass_listener')
def listener(s):
    """An operator who sat down to listen and is still at it: a grey coat gone white with salt at the seams, headphones and one hand cupped to an ear."""
    s.ramp('coat', ['9AA6AC', '727E86', '4E5A62', '2C363C'], 'CcdD')
    s.ramp('salt', ['FFFFFF', 'DDE8EA', 'AEC2C8'], 'SsZ')
    s.ramp('skin', ['D8D4CC', 'B0AAA0', '847E76'], 'Hhj')
    s.cover('coat')
    s.body.rect('f', 0, 0, 8, 2, 's').rect('f', 0, 6, 3, 8, 'S').rect('f', 5, 9, 8, 11, 'S')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['SsSs', 'ZSsZ', '____', '____', '____', '____', '____', '____', '____', '____', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    s.head.rect('f', 0, 0, 8, 1, 'S')
    k = s.kit
    k.at(0, 4.6, 0, 9.4, 0.8, 1.2, '2C363C')
    for x in (-4.9, 4.9):
        k.at(x, 0.4, 0, 1.6, 3.4, 3.4, '4E5A62')
        k.at(x * 1.06, 0.4, 0, 0.5, 2.4, 2.4, 'DDE8EA')
    k.at(-6.8, -0.6, 1.2, 3.8, 3.8, 0.8, 'AEC2C8', rot=('z', 18))
    k.at(0, 3.2, 4.1, 0.5, 4, 0.4, '2C363C', rot=('x', -20))


@humanoid('saltglass_chimer')
def chimer(s):
    """A body of clear glass with the pale of salt in it, and a wind chime for a crown: tubes of every length hung round the head."""
    s.ramp('glass', ['F4FFFF', 'C4EEF2', '86C8D4', '4A94A8'], 'GgvV')
    s.ramp('brass', ['F2DC98', 'C4A058', '80622C'], 'BbN')
    s.cover('glass')
    for part in (s.body, s.arm, s.leg):
        part.shade('glass')
    s.body.rect('f', 3, 2, 5, 9, 'v').rect('f', 0, 5, 8, 6, 'b').vline('f', 4, 2, 9, 'V')
    s.leg.shade('glass', tone=1)
    s.head.shade('glass')
    s.head.rect('f', 1, 3, 3, 4, 'V').rect('f', 5, 3, 7, 4, 'V').rect('f', 2, 6, 6, 6, 'v')
    k = s.kit
    k.at(0, 5.2, 0, 10, 0.8, 10, 'C4A058')
    k.at(0, 6.4, 0, 1, 1.6, 1, 'C4A058')
    for i, ang in enumerate(range(0, 360, 30)):
        x, z = math.cos(math.radians(ang)) * 5.6, math.sin(math.radians(ang)) * 5.6
        ln = 3.5 + (i * 5) % 7
        k.at(x, 5.0 - ln / 2, z, 1.2, ln, 1.2, 'F4FFFF' if i % 3 == 0 else 'C4A058' if i % 3 == 1 else '86C8D4')


@humanoid('saltglass_dishhead')
def dishhead(s):
    """The one who stayed at the dish. A long coat, one arm held up and for a head a receiving dish, tilted at the sky."""
    s.ramp('coat', ['8E8A82', '6A665E', '48443E', '2A2824'], 'CcdD')
    s.ramp('tape', ['6A4A32', '4A3222', '2A1C12'], 'TtX')
    s.ramp('skin', ['C8C0B4', '9E968A', '76706A'], 'Hhj')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').rect('f', 0, 7, 8, 8, 'T').rect('f', 0, 2, 2, 5, 'T')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 8, 'd')
    s.head.rect('f', 3, 3, 5, 5, 'X')
    k = s.kit
    for i, r in enumerate((11.0, 9.4, 7.8, 6.2, 4.6, 3.0)):
        k.at(0, 1 + i * 0.7, 3.4 + i * 0.4, r, 0.7, r, 'C8D0D2' if i % 2 else 'E8F0F0')
    k.at(0, 6.4, 6.6, 0.6, 0.6, 5.4, '4A3222', rot=('x', 10))
    k.at(0, 6.6, 9.6, 1.6, 1.6, 1.0, 'C4A058')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_saltglass  # noqa: E402

places_saltglass.draw(c)
