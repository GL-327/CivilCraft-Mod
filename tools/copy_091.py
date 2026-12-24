"""Copy 91, Orrery: round worlds hanging in the dark. Night blue and moon grey, with brass on every ring and arm, and a planet's colour on each small thing."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('91')
c.world(sky=0x070A18, fog=0x10162C, clouds=None, fog_start=40, fog_end=360, sun_at=104, daylight=0.62, stars=1.0, sunlight=0xB4C0F0, light=0x1C2240,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='end_rod', chance=0.0012)
c.biome('dust_worlds', grass=0xB8B4A8, water=0x6A7A90, sky=0x0C1022, fog=0x1A2038, particle='ash', chance=0.004, temp=0.5)
c.biome('storm_worlds', grass=0x4A8A7C, foliage=0x3A9A8C, water=0x2A5A78, sky=0x081826, fog=0x143040, particle='falling_water', chance=0.004, rain=True, temp=0.7)
c.biome('rime_worlds', grass=0xDCEBF0, foliage=0xBCD8E8, water=0x8EC8E8, sky=0x101C3A, fog=0x2A4060, particle='snowflake', chance=0.006, rain=True, temp=-0.3)
c.biome('ember_worlds', grass=0x8A5A38, foliage=0x9A4A30, water=0xA05030, sky=0x1C0E14, fog=0x3A1C20, particle='small_flame', chance=0.004, temp=1.6)

c.ground('moon_rind', 'crackle', 0xB6B6B0, accent=0x8A8A88, second=0xD8D8D2)
c.ground('core_rock', 'strata', 0x5E6478, accent=0x8890A8, second=0x3C4054)
c.ground('storm_loam', 'moss', 0x2E4A48, accent=0x5A8A7A, second=0x1C2E30)
c.ground('rime_crust', 'ice', 0xCFE4EE, accent=0xFFFFFF, second=0x9CC0D8)
c.ore('moonsilt', 0xD8D4C0, 'bead', 'flakes', 'bead', host='core_rock')
c.ore('orbitine', 0x5C9CF0, 'ring', 'lump', 'disc', host='core_rock')
c.ore('perigee', 0xF0C040, 'star', 'twins', 'star', host='core_rock')
c.icon('leftover_pebble', 0xC8C8C0, ['', '', '.....2222', '...2211112', '..211111223', '.2111dd1123', '.211d..d123', '.2111dd1233', '.2111111e233', '..22111e1233', '...2222233', '.....33444'],
       d=0x686868, e=0x8E8E88)
c.food('crater_cake', 'cake', 0xC8C4B4, a=0xF0ECDC, b=0x8E8A7C, c=0x5C5A50)
c.food('orbit_tonic', 'flask', 0x78A8F0, a=0xA8D0FF, b=0xE8F4FF, c=0x3C64B0)

brass = c.mat('c91_brass', 'metal', 0xD8A850)
gold = c.mat('c91_gold', 'metal', 0xF4C848)
steel = c.mat('c91_steel', 'metal', 0xC8D0E0)
moon = c.mat('c91_moon', 'rock', 0xB8B8B0)
night = c.mat('c91_night', 'satin', 0x1C2038)
blue = c.mat('c91_blue', 'crystal', 0x5C9CF0)
red = c.mat('c91_red', 'enamel', 0xC8503C)
leather = c.mat('c91_leather', 'leather', 0x5A4030)
glow = c.mat('c91_glow', 'energy', 0xFFE8A0)


@model('meridian_blade', grip=(8, 1))
def meridian_blade(m):
    """A sword with an armillary guard: two brass rings crossed at the root of the blade and a small world on each. The blade is steel with a lit seam."""
    haft(m, -5, 4, 1.6, leather, brass, [(-4, -2), (0, 2)], cap=brass)
    m.ring(8, 6.0, 4.8, 0.8, 1.2, brass, segs=18, plane='xy')
    m.ring(8, 6.0, 4.8, 0.8, 1.2, gold, segs=18, plane='yz')
    m.ring(8, 6.0, 3.0, 0.6, 0.9, gold, segs=14, plane='xy')
    m.box(6.8, 5.2, 6.8, 9.2, 6.8, 9.2, gold)
    for x, y, tex in ((12.8, 6.0, blue), (3.2, 6.0, red), (8, 10.8, moon)):
        m.box(x - 1.0, y - 1.0, 7.0, x + 1.0, y + 1.0, 9.0, tex)
    m.box(7.0, 10.5, 7.4, 9.0, 24, 8.6, steel)
    m.box(7.3, 24, 7.5, 8.7, 29, 8.5, steel)
    m.box(7.7, 29, 7.7, 8.3, 32, 8.3, steel)
    m.box(7.8, 11, 7.2, 8.2, 28, 8.8, glow, glow=True)


@model('second_hand', grip=(8, 6), motion='polearm')
def second_hand(m):
    """The long thin hand of a clock, with a ring at the tail for the weight and a steel point at the far end. A pivot sits a third of the way up."""
    m.rod(8, -9, 24, 1.3, night)
    m.ring(8, -11, 3.0, 0.9, 1.0, brass, segs=14, plane='xy')
    m.box(7.2, -11.8, 7.2, 8.8, -10.2, 8.8, gold)
    for y in (-3, 6, 15):
        m.box(6.8, y, 6.8, 9.2, y + 1.0, 9.2, brass)
    m.cone(8, 4.5, 8.5, 1.8, 1.8, gold, steps=1, facets=10)
    m.crystal(8, 24, 31.6, 1.5, steel, tip=0.5)
    m.box(7.6, -8, 7.6, 8.4, 23, 8.4, glow, glow=True)


bow('apogee_bow', brass, night, gold, accent=blue, glow=glow, length=36, style='recurve', string='white_wool')


@model('pendulum_bob', grip=(8, 0), motion='hammer')
def pendulum_bob(m):
    """The weight at the end of a clock pendulum: a long thin rod ending in a round brass lens, banded and with a lit eye in the middle."""
    haft(m, -8, 14, 1.4, night, brass, [(-7, -5), (5, 7)], cap=brass)
    m.cone(8, 14, 21, 1.4, 6.4, brass, steps=8, facets=14)
    m.cone(8, 21, 28, 6.4, 1.4, brass, steps=8, facets=14)
    m.cone(8, 20.4, 21.6, 6.9, 6.9, gold, steps=1, facets=14)
    m.box(6.2, 19.2, 5.8, 9.8, 22.8, 6.4, glow, glow=True)
    m.box(6.2, 19.2, 9.6, 9.8, 22.8, 10.2, glow, glow=True)
    m.box(7.2, 28, 7.2, 8.8, 31, 8.8, gold)


@model('saros_staff', grip=(8, 2), motion='staff')
def saros_staff(m):
    """A pole with a brass disc on top: two rings, a dark moon in the middle and a small world riding the rim."""
    haft(m, -10, 18, 1.4, night, brass, [(-9, -7), (4, 5)])
    m.ring(8, 24, 7.0, 1.0, 1.2, brass, segs=22, plane='xy')
    m.ring(8, 24, 4.4, 0.7, 1.0, gold, segs=16, plane='xy')
    m.gem(8, 24, 4.2, 2.0, night)
    m.gem(8, 24, 2.2, 1.4, glow, glow=True)
    for a, tex in ((40, blue), (160, red), (270, moon)):
        x, y = 8 + 7.0 * math.cos(math.radians(a)), 24 + 7.0 * math.sin(math.radians(a))
        m.box(x - 0.9, y - 0.9, 7.1, x + 0.9, y + 0.9, 8.9, tex)
    m.box(6.9, 16, 6.9, 9.1, 18, 9.1, brass)


pickaxe('lunar_pick', moon, 'wood_dark_oak', brass, accent=blue, length=22, style='straight')
toolaxe('cog_axe', steel, 'wood_birch', brass, accent=gold, length=21, style='felling')
shovel('regolith_spade', moon, 'wood_dark_oak', brass, length=24, style='square')
hoe('dust_rake', steel, 'wood_birch', brass, length=24, style='sickle')
fishing_rod('guy_line_rod', 'wood_bamboo', night, brass, accent=glow, length=36, style='reel')


@model('loose_cog', kind='block')
def loose_cog(m):
    m.cone(8, 1, 3.2, 4.4, 4.4, brass, steps=1, facets=14)
    for i in range(10):
        a = math.radians(i * 36)
        m.rbox(8 + math.cos(a) * 5.2, 2.1, 8 + math.sin(a) * 5.2, 1.8, 2.2, 1.4, brass, axis='y', angle=-i * 36)
    m.cone(8, 3.2, 4.4, 1.6, 1.6, gold, steps=1, facets=8)
    m.box(7.5, 3.0, 7.5, 8.5, 4.6, 8.5, glow, glow=True)


@model('pocket_planet', kind='block')
def pocket_planet(m):
    m.cone(8, 1.6, 6.4, 1.6, 4.6, blue, steps=4, facets=12)
    m.cone(8, 6.4, 11.2, 4.6, 1.6, blue, steps=4, facets=12)
    m.ring(8, 6.4, 6.6, 0.8, 0.8, gold, segs=18, plane='xz')
    m.box(12.6, 5.6, 7.2, 14.2, 7.2, 8.8, red)
    m.box(7.2, 9.0, 3.0, 8.8, 10.4, 4.6, moon)


@model('tally_stick', kind='block')
def tally_stick(m):
    m.box(1.5, 1.0, 6.4, 14.5, 3.0, 9.6, 'wood_oak')
    for i, x in enumerate((3.0, 5.0, 7.0, 9.0, 11.0, 13.0)):
        m.box(x, 3.0, 6.2, x + 0.5, 3.5, 9.8, night)
        if i % 5 == 4:
            m.box(x - 8, 3.0, 8.4, x + 0.5, 3.4, 8.8, night)
    m.box(0.8, 1.0, 6.0, 1.8, 3.4, 10.0, brass)
    m.box(14.2, 1.0, 6.0, 15.2, 3.4, 10.0, brass)


@model('armillary_helmet', kind='worn', gui=ICON_VIEW)
def armillary_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 12.4, 15.2, night)
    m.box(0.5, 10.4, 0.5, 15.5, 12.0, 15.5, brass)
    m.box(2.8, 7.2, 0.6, 13.2, 10.0, 1, night)
    m.box(3.6, 7.6, 0.4, 5.6, 9.2, 0.8, glow, glow=True)
    m.box(10.4, 7.6, 0.4, 12.4, 9.2, 0.8, glow, glow=True)
    m.ring(8, 15.2, 11.0, 0.7, 0.9, gold, segs=28, plane='xz')
    m.ring(8, 8.0, 11.6, 0.7, 0.9, brass, segs=28, plane='yz')
    for a, r, tex, big in ((20, 11.0, blue, 1.5), (110, 11.0, red, 1.1), (200, 11.0, moon, 1.3), (290, 11.0, gold, 1.0), (60, 11.0, steel, 0.8)):
        x, z = 8 + r * math.cos(math.radians(a)), 8 + r * math.sin(math.radians(a))
        m.box(x - big, 14.4 - big * 0.2, z - big, x + big, 14.4 + big * 1.8, z + big, tex)


@model('armillary_chestplate', kind='worn', gui=ICON_VIEW)
def armillary_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, night)
    m.box(3.8, 2.4, 5.2, 12.2, 3.9, 10.8, brass)
    m.ring(8, 8, 3.6, 0.5, 0.7, gold, segs=16, zc=5.0)
    m.ring(8, 8, 2.2, 0.4, 0.7, brass, segs=12, zc=5.0)
    m.box(7.5, 7.5, 4.6, 8.5, 8.5, 5.2, glow, glow=True)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, night)
        m.box(x0 - 0.2, 9.2, 4.6, x1 + 0.2, 10.4, 11.4, brass)
    for x, tex in ((2.6, blue), (13.4, red)):
        m.box(x - 1.0, 14, 7, x + 1.0, 16, 9, tex)
    m.ring(8, 8, 7.8, 0.8, 0.9, brass, segs=22, zc=12.4)
    m.ring(8, 8, 5.0, 0.7, 0.9, gold, segs=16, zc=12.4)
    m.box(3.0, 7.6, 12.0, 13.0, 8.4, 12.8, gold)


icons('armillary', pieces=('leggings', 'boots'), main=brass, trim=gold, dark=night, accent=blue, lit=glow, legs='full', boots='tall')


@armor('armillary')
def armillary(s):
    """Night blue plate with brass bands, and the rings of an armillary sphere worn as a harness: a ring round the brow with five worlds on it, a
    sphere of rings across the chest and the same sphere opened out behind, one ring to each side of the spine."""
    s.ramp('night', ['4A5078', '2E3358', '1C2038', '0C0E1C'], 'NnoO')
    s.ramp('brass', ['FBE6A0', 'D9B36A', 'A07A38', '5C4220'], 'BbyY')
    s.ramp('gold', ['FFF4C0', 'F4C848', 'B88A20'], 'GgK')
    s.dot('L', 0xFFE8A0)
    s.dot('P', 0x5C9CF0)
    s.dot('R', 0xC8503C)
    s.dot('M', 0xD8D0C0)
    s.dot('E', 0x9CD870)
    s.dot('A', 0xE8A050)

    def loop(part, face, cx, cy, rx, ry, ch, steps=90):
        for i in range(steps):
            a = math.tau * i / steps
            part.put(face, int(round(cx + rx * math.cos(a))), int(round(cy + ry * math.sin(a))), ch)

    h = s.head
    h.shade('night')
    h.map('f', ['BbBbbBby', 'nNnnnnNo', 'nnnnnnno', 'nYLLLLYn', 'nnnnnnno', 'nNnnnnNo', 'nnnnnnno', 'bnNnnNny'])
    h.map('r', ['BbBbbBby', 'nNnnnnNo', 'nnnnnnno', 'nnnnnnno', 'nnnnnnno', 'nNnnnnNo', 'nnnnnnno', 'bnNnnNny'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['BbBbbBby', 'nNnnnnNo', 'nnnnnnno', 'nnnYYnno', 'nnnnnnno', 'nNnnnnNo', 'nnnnnnno', 'bnNnnNny'])
    h.map('t', ['BbbbbbbY'] + ['nnnnnnno'] * 6 + ['yYYYYYYY'])
    # The ring of worlds, a half pixel out from the head so it stands clear: a gold line with a planet set in it every few pixels.
    k = s.hat
    for face, planets in (('f', {1: 'P', 5: 'R'}), ('r', {3: 'M'}), ('b', {2: 'E', 6: 'A'}), ('l', {4: 'P'})):
        for x in range(8):
            k.put(face, x, 2, planets.get(x, 'G' if x % 2 == 0 else 'g'))
        for x in planets:
            k.put(face, x, 1, planets[x])
            k.put(face, x + 1, 1, planets[x])
            k.put(face, x + 1, 2, planets[x])
    k.put('f', 3, 6, 'B')
    k.put('f', 4, 6, 'b')
    loop(k, 't', 3.5, 3.5, 3.4, 3.4, 'B', 60)
    loop(k, 't', 3.5, 3.5, 1.7, 1.7, 'G', 36)
    for x, y, ch in ((6, 3, 'P'), (1, 2, 'R'), (3, 6, 'M'), (4, 1, 'A'), (3, 3, 'L')):
        k.put('t', x, y, ch)

    b = s.body
    b.shade('night')
    b.map('f', ['BbbbbbbY'] + ['nnnnnnno'] * 10 + ['BbBbbBby'])
    loop(b, 'f', 3.5, 5.5, 3.4, 4.4, 'G')
    loop(b, 'f', 3.5, 5.5, 1.8, 2.6, 'b', 60)
    b.hline('f', 5, 0, 7, 'B')
    for x, y, ch in ((1, 3, 'P'), (6, 8, 'R'), (3, 1, 'M'), (5, 9, 'E'), (6, 2, 'A'), (3, 5, 'L'), (4, 5, 'L')):
        b.put('f', x, y, ch)
    b.map('b', ['BbbbbbbY'] + ['nnnnnnno'] * 10 + ['BbBbbBby'])
    for face in 'rl':
        b.map(face, ['BbbY'] + ['nnno'] * 10 + ['bBby'])
    b.map('t', ['BbbbbbbY', 'nnnnnnno', 'nnnnnnno', 'yYYYYYYY'])
    a = s.arm
    a.shade('night')
    for face in 'frbl':
        a.map(face, ['BbbY', 'nnno', 'nPno', 'nnno', 'BbbY', 'nnno', 'nnno', 'nnno', 'BbbY', 'nnno', 'bBby', 'oooo'])
    a.put('f', 1, 2, 'P')
    a.put('r', 2, 2, 'R')
    a.put('b', 1, 2, 'M')
    a.put('l', 2, 2, 'E')
    a.map('t', ['BGgB', 'GooK', 'GooK', 'ByyB'])
    w = s.waist
    w.shade('night')
    for face in 'fb':
        w.map(face, ['BbbbbbbY', 'nnnnnnno', 'nnLLnnno', 'nnnnnnno', 'nnnnnnno', 'YyyyyyyY'], y=6)
    w.map('r', ['BbbY', 'nnno', 'nLno', 'nnno', 'nnno', 'YyyY'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('night')
    for face in 'frbl':
        g.map(face, ['BbbY'] + ['nnno'] * 4 + ['BbbY'] + ['nnno'] * 4 + ['bBby', 'oooo'])
    g.put('f', 1, 3, 'M')
    g.put('r', 2, 8, 'P')
    f = s.foot
    f.shade('night')
    for face in 'frbl':
        f.map(face, ['BbbY', 'nnno', 'nPno', 'nnno', 'bBby', 'YYYY'], y=6)
    f.map('u', ['YYYY', 'YooY', 'YooY', 'YYYY'])

    # Behind the shoulders: the sphere opened out. Each wing carries half of two rings and a bar across the middle, so the pair makes a whole.
    rows = []
    for y in range(20):
        row = ''
        for x in range(10):
            outer = abs((x / 9.2) ** 2 + ((y - 9.5) / 9.6) ** 2 - 1) < 0.22
            inner = abs((x / 5.2) ** 2 + ((y - 9.5) / 5.6) ** 2 - 1) < 0.34
            bar = y in (9, 10) and x < 10
            row += '#' if outer or inner or bar else '.'
        rows.append(row)
    copykit.armor_tool.WING_SHAPES['rings'] = rows
    wings(s, 'brass', 'rings', lining='night', edge='gold')
    q = s.wing
    for x, y, ch in ((9, 9, 'P'), (9, 10, 'P'), (0, 0, 'L'), (5, 2, 'R'), (5, 17, 'M'), (7, 13, 'A'), (2, 11, 'E'), (0, 19, 'L')):
        q.put('b', x, y, ch)
        q.put('f', 9 - x, y, ch)


# Who is still out there.

@humanoid('orrery_counter')
def counter(s):
    """A census taker in a long grey coat gone shiny at the elbows, a board strapped to the chest crowded with tally marks and a flat green cap."""
    s.ramp('coat', ['8E968E', '6A726A', '474E48', '262B27'], 'CcdD')
    s.ramp('page', ['F2EEDC', 'D0CAB4', 'A8A28C'], 'PpQ')
    s.ramp('skin', ['D8D0C4', 'B0A89C', '847E74'], 'Hhj')
    s.cover('coat')
    s.body.rect('f', 1, 1, 6, 9, 'P')
    for x in (1, 3, 5):
        for y in (2, 5, 8):
            s.body.vline('f', x, y, y + 1, 'D')
    s.body.hline('f', 3, 1, 4, 'D').hline('f', 6, 3, 6, 'D')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CcCc', 'dddd', '____', '____', '____', '____', '____', '____', '____', '____', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, 8.4, 0, 8.6, 1.6, 8.6, '3A5A44')
    k.at(0, 7.2, 0, 9.8, 0.7, 9.8, '2A4234')
    k.at(4.4, 5.0, 0.4, 0.8, 3.4, 0.8, 'E0B060')
    k.at(0, 9.6, 0, 3.0, 0.8, 3.0, 'E0B060')


@humanoid('orrery_nudger')
def nudger(s):
    """A lamplighter who lit the last lamp and kept the pole: a long dark coat, a brass lantern worn over the whole head and a hand that is always already on your shoulder."""
    s.ramp('coat', ['58607C', '3E4660', '2A3048', '161A2C'], 'CcdD')
    s.ramp('brass', ['F2D890', 'D0A458', '8A6A30'], 'BbN')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').rect('f', 0, 8, 8, 8, 'B')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('brass')
    s.head.rect('f', 1, 2, 6, 6, 'D')
    k = s.kit
    k.at(0, 4.0, 0, 10.0, 9.6, 10.0, 'D0A458')
    k.at(0, 4.0, 0, 8.4, 8.0, 10.4, 'FFE8A0', glow=True)
    k.at(0, 10.2, 0, 11.0, 1.2, 11.0, '8A6A30')
    k.at(0, 11.8, 0, 4.0, 2.0, 4.0, 'D0A458')
    k.at(0, 13.2, 0, 1.4, 1.2, 1.4, '8A6A30')
    for x in (-4.9, 4.9):
        k.at(x, 4.0, 0, 0.5, 9.8, 0.5, '8A6A30')


@humanoid('orrery_remainder')
def remainder(s):
    """What is left over when everything has been counted out: a coat cut from ledger pages, one sleeve missing and a tilted brass ring about the head with one small blue world on it."""
    s.ramp('page', ['F0ECD8', 'D0C8AE', 'A49C86', '6A6454'], 'PpqQ')
    s.ramp('ink', ['4A4E60', '2E3244', '1A1C2A'], 'IiX')
    s.ramp('skin', ['CCC4B8', '9E968A', '76706A'], 'Hhj')
    s.cover('page')
    for y in range(1, 12, 3):
        s.body.hline('f', y, 1, 6, 'I')
    s.body.vline('f', 0, 0, 12, 'Q').vline('f', 7, 0, 12, 'Q')
    s.arm.shade('page', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['PpPp', 'IiIi', '____', '____', '____', '____', 'IiIi', '____', '____', '____', 'HHHH', 'hhhh'])
    s.leg.shade('page', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'X').rect('f', 5, 3, 7, 4, 'X').hline('f', 6, 3, 5, 'j')
    k = s.kit
    for i in range(14):
        a = math.tau * i / 14
        k.at(math.cos(a) * 6.8, 8.6 + math.sin(a) * 1.6, math.sin(a) * 6.8, 1.0, 0.8, 1.0, 'D9B36A' if i % 2 else 'F4C848', rot=('z', 16))
    k.at(6.8, 9.8, 0.4, 1.8, 1.8, 1.8, '5C9CF0')
    k.at(-5.8, 7.6, -3.2, 1.0, 1.0, 1.0, 'C8503C')

# The ones that are drawn anew. places_orrery.py has them.

import places_orrery  # noqa: E402

places_orrery.draw(c)
