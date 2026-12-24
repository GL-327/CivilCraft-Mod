"""Copy F7, Fallen Off: one part fallen from a machine, trying to be the machine. Hills of nuts, plains of swarf, yards of girders that stand up and fall down."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f7')
c.world(sky=0xA8A296, fog=0x8E8678, clouds=0x6E675C, cloud_height=190, fog_end=270, sun_at=38, daylight=0.9, stars=0.0, sunlight=0xF0D8A8, light=0x2A2620,
        music='minecraft:music.game', particle='ash', chance=0.003)
c.biome('nut_hills', grass=0x8A8070, water=0x4A4034, sky=0xA09A8E, fog=0x938B7C, particle='white_ash', chance=0.004, temp=0.8)
c.biome('swarf_plains', grass=0x9A9A9E, water=0x606468, sky=0xB4B8BC, fog=0xA8ACAE, particle='electric_spark', chance=0.0015, temp=0.5)
c.biome('girder_yards', grass=0xA66A3A, water=0x5A4A30, sky=0xB0A088, fog=0x9C8868, particle='ash', chance=0.004, temp=0.9)
c.biome('oil_sumps', grass=0x2E2A24, water=0x1C1812, sky=0x8E8A80, fog=0x6E675C, fog_end=190, particle='smoke', chance=0.003, temp=0.7)

c.ground('fallenoff_scrap_plate', 'plate', 0x7A7E84, accent=0xA0A4A8, second=0x56595E)
c.ground('fallenoff_swarf', 'swirl', 0xB8BCC4, accent=0x7C8088, second=0xE0E4EA)
c.ground('fallenoff_nut_heap', 'dots', 0x8C7A5A, accent=0x5C4C34, second=0xB09C72)
c.ground('fallenoff_sump_grease', 'speckle', 0x2A2622, accent=0x5A5248, second=0x16120E)
c.ore('fallenoff_washerite', 0xC4C8D0, 'ring', 'beads', 'disc', host='fallenoff_scrap_plate')
c.ore('fallenoff_swarfstone', 0xD8DCE4, 'shard', 'curl', 'coil', host='fallenoff_swarf')
c.ore('fallenoff_cottertin', 0xD0A866, 'hook', 'twins', 'rod', host='fallenoff_nut_heap')
c.ore('fallenoff_stripgold', 0xF2C230, 'eye', 'flakes', 'ingot', host='fallenoff_sump_grease')
c.icon('fallenoff_spare_part', 0x9A9EA6, ['....22222222', '...2111111123', '..211111111123', '.21111kkkk1123', '.2111kkkkkk123', '.2111kkkkkk123', '.2111kkkkkk123', '.21111kkkk1123',
                                          '..233333333334', '...3444444445', '....55555555'], k=0x1C1A16)
c.food('fallenoff_cob_loaf', 'loaf', 0xC8A262, a=0xE8CE8C, b=0x8A6A32, c=0x5A4220)
c.food('fallenoff_foremans_tea', 'flask', 0xD8DCE0, a=0x9A5A24, b=0xC88A48, c=0x5A3410)

iron = c.mat('cf07_iron', 'metal', 0x8E939A)
brass = c.mat('cf07_brass', 'metal', 0xC9A24A)
tin = c.mat('cf07_tin', 'metal', 0xC4C8CC)
rust = c.mat('cf07_rust', 'clay', 0xB0592C)
grease = c.mat('cf07_grease', 'satin', 0x2A2622)
paint = c.mat('cf07_paint', 'enamel', 0xE0B820)
rope = c.mat('cf07_rope', 'cloth', 0xB89C6C)
glow = c.mat('cf07_glow', 'energy', 0xFFC858)


@model('fallenoff_tightener', grip=(8, 1))
def tightener(m):
    """An adjustable spanner as long as a sword: a greased handle with a hole in the end, a fixed jaw, a sliding jaw and a thumbwheel between them."""
    haft(m, -7, 9, 1.8, iron, grease, [(-5, -1)], cap=brass)
    m.ring(8, -8.6, 1.8, 0.7, 1.4, brass, segs=10)
    m.box(5.6, 9, 6.4, 10.4, 16, 9.6, iron)
    m.box(4.8, 16, 6.6, 7.2, 29, 9.4, iron)
    m.box(9.4, 18, 6.6, 11.2, 27, 9.4, iron)
    m.box(7.2, 16, 7, 9.4, 18, 9, brass)
    m.rbox(8, 12.5, 9.8, 3.4, 3.4, 0.9, brass, 'z', 45)
    m.box(7.2, 13, 6.2, 8.8, 14.4, 6.5, grease)
    m.teeth(7.2, 18, 7.2, 26, 4, 1.2, tin, side=1, depth=1.6)
    m.box(4.8, 28, 6.6, 7.2, 29.6, 9.4, tin)


@model('fallenoff_cotter_pin', grip=(8, 1), motion='dagger')
def cotter_pin(m):
    """A cotter pin as a dagger: an eye for a handle, a collar and two legs spread apart, one longer and bent out at the tip."""
    m.ring(8, -1.8, 3.0, 1.0, 1.8, tin, segs=12)
    m.box(5.8, 1, 6.8, 10.2, 2.6, 9.2, brass)
    m.box(6.4, 2.6, 7.2, 7.8, 17, 8.8, tin)
    m.box(8.2, 2.6, 7.2, 9.6, 14, 8.8, tin)
    m.beam((9.0, 14, 8), (11.6, 20, 8), 1.4, 1.6, tin)
    m.beam((7.1, 17, 8), (6.0, 24, 8), 1.4, 1.6, tin)
    m.box(7.8, 2.6, 7.4, 8.2, 12, 8.6, grease)


@model('fallenoff_plumb_line', grip=(8, 6), motion='polearm')
def plumb_line(m):
    """A plumb line on a pole: a long shaft with a string and a brass bob at the top, point up, and a loop of string below it."""
    m.rod(8, -8, 20, 1.6, 'wood_dark_oak')
    for y in (-4, 4, 12):
        m.rod(8, y, y + 1, 2.4, rope)
    m.cone(8, 20, 24, 2.2, 3.4, brass, steps=3, facets=10)
    m.cone(8, 24, 31.2, 3.4, 0.3, brass, steps=5, facets=10)
    m.box(7.6, 23, 7.6, 8.4, 28, 8.4, glow, glow=True)
    m.arc(8, 15, 3.4, 200, 340, 0.5, 0.6, rope, plane='xy')
    m.box(4.4, -8.4, 7, 11.6, -7, 9, iron)


@model('fallenoff_flywheel_axe', grip=(8, 0), motion='axe')
def flywheel_axe(m):
    """An axe whose head is a spoked flywheel with two bits on the rim, set on a long handle through the hub."""
    haft(m, -8, 14, 1.8, 'wood_dark_oak', grease, [(-7, -3), (4, 8)], cap=iron)
    m.ring(8, 20, 7.0, 1.4, 2.2, iron, segs=16)
    m.rbox(8, 20, 8, 3.6, 3.6, 3.0, brass, 'z', 0)
    for k in range(4):
        a = math.radians(k * 90 + 20)
        m.beam((8, 20, 8), (8 + 6.2 * math.cos(a), 20 + 6.2 * math.sin(a), 8), 1.0, 1.4, iron)
    m.spike(8, 26.6, 8, 31, 2.4, tin, depth=1.4, steps=3)
    m.spike(8, 13.4, 8, 9.4, 2.4, tin, depth=1.4, steps=3)
    m.box(7.2, 19.2, 6.4, 8.8, 20.8, 9.6, glow, glow=True)


@model('fallenoff_jack', grip=(8, 0), motion='staff')
def jack(m):
    """A bottle jack on a stick: a stubby painted cylinder with a threaded ram, a saddle on top and a pump handle slotted in its side."""
    haft(m, -10, 12, 1.5, 'wood_dark_oak', grease, [(-9, -5)], cap=iron)
    m.cone(8, 12, 22, 3.8, 3.0, paint, steps=4, facets=8)
    m.rod(8, 22, 27, 1.6, brass)
    for y in (22.6, 24, 25.4):
        m.rod(8, y, y + 0.5, 2.2, tin)
    m.box(5.4, 27, 6.4, 10.6, 28.4, 9.6, iron)
    m.beam((10, 15, 8), (15.6, 8, 8), 1.2, 1.2, iron)
    m.box(14.6, 6.6, 7.2, 16, 9, 8.8, rust)
    m.box(7.2, 12.8, 6.6, 8.8, 13.8, 9.4, glow, glow=True)


pickaxe('fallenoff_pry_pick', iron, 'wood_dark_oak', grease, accent=brass, length=22, style='mattock')
toolaxe('fallenoff_wedge_axe', iron, 'wood_dark_oak', rope, accent=tin, length=21, style='broad')
shovel('fallenoff_dustpan', tin, 'wood_dark_oak', grease, length=24, style='scoop')
hoe('fallenoff_swarf_rake', iron, 'wood_dark_oak', rust, accent=tin, length=24, style='scythe')
fishing_rod('fallenoff_magnet_rod', 'wood_bamboo', rope, iron, accent=paint, length=36, style='reel')


@model('fallenoff_spare_nut', kind='block')
def spare_nut(m):
    m.cone(8, 2, 11, 5.2, 5.2, iron, steps=3, facets=8)
    m.box(6.2, 2, 6.2, 9.8, 11.2, 9.8, grease)
    m.rod(8, 11, 11.6, 5.6, brass)


@model('fallenoff_odd_washer', kind='block')
def odd_washer(m):
    m.ring(8, 8, 5.4, 2.0, 1.4, tin, segs=14, plane='xy')
    m.box(5.4, 4, 7.2, 10.6, 5, 8.8, grease)


@model('fallenoff_spanner', kind='block')
def spanner(m):
    m.box(7.2, 0, 7.2, 8.8, 10, 8.8, iron)
    m.ring(8, 12, 3.4, 1.6, 1.6, iron, segs=10)
    m.box(7, 14.2, 7.2, 9, 15.4, 8.8, grease)
    m.ring(8, -1, 2.6, 1.4, 1.6, iron, segs=10)


@model('fallenoff_ledger', kind='block')
def ledger(m):
    m.box(3.5, 2, 6.5, 12.5, 14, 9.5, rope)
    m.box(4.2, 2.6, 6.4, 12.5, 13.4, 6.7, tin)
    for y in (4.4, 6.2, 8, 9.8, 11.6):
        m.box(5.4, y, 6.2, 11.2, y + 0.3, 6.45, grease)
    m.box(5.4, 3, 6.2, 11.2, 3.3, 6.45, glow, glow=True)


@model('fallenoff_mismatch_helmet', kind='worn', gui=ICON_VIEW)
def mismatch_helmet(m):
    """A hubcap for a helmet: a dished disc with a hex nut on top, a slot to see through and a bolt that goes in one ear and out the other."""
    m.cone(8, 2.6, 12, 7.8, 5.4, iron, steps=5, facets=12)
    m.box(1.6, 2.6, 0.2, 14.4, 3.8, 1.2, brass)
    m.box(2.8, 6.4, 0.3, 13.2, 8.2, 1.0, grease)
    m.cone(8, 12, 15.5, 3.2, 3.2, brass, steps=2, facets=8)
    m.box(7, 15.5, 7, 9, 16, 9, grease)
    m.box(-1.5, 6, 7, 17.5, 7.4, 8.6, tin)
    m.box(-2.4, 5.4, 6.6, -1.2, 8, 9, brass)
    m.box(16.2, 5.6, 6.8, 17.4, 7.8, 8.8, brass)


@model('fallenoff_mismatch_chestplate', kind='worn', gui=ICON_VIEW)
def mismatch_chestplate(m):
    """Washers on wire for mail, one brass gear for one shoulder and nothing for the other, and a crank handle standing out of the back."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, tin)
    for y in (4, 6.4, 8.8, 11.2):
        m.box(4, y, 5.2, 12, y + 0.7, 5.5, grease)
    m.cone(8, 12.6, 14, 6.8, 6.8, iron, steps=1, facets=12)
    m.ring(12.2, 12.4, 3.0, 1.4, 1.6, brass, segs=10)
    for k in range(8):
        a = math.radians(k * 45)
        m.box(12.2 + 3.6 * math.cos(a) - 0.5, 12.4 + 3.6 * math.sin(a) - 0.5, 5.4, 12.2 + 3.6 * math.cos(a) + 0.5, 12.4 + 3.6 * math.sin(a) + 0.5, 10.4, brass)
    m.box(0.4, 10.6, 4.8, 4.4, 12, 11.2, rust)
    m.box(7.2, 4, 10.6, 8.8, 9, 11.6, tin)
    m.box(7.2, 8.4, 11.6, 8.8, 9.8, 16, tin)
    m.box(7.2, 8.4, 15.4, 8.8, 13, 16.8, tin)
    m.box(6.8, 12.6, 15, 9.2, 13.6, 17.2, rust)


icons('fallenoff_mismatch', pieces=('leggings', 'boots'), main=tin, trim=brass, dark=grease, accent=rust, lit=glow, legs='wraps', boots='boots')


@armor('fallenoff_mismatch')
def mismatch(s):
    """A hubcap with a hex nut on its crown, washer mail on wire with a gear on the left shoulder only, bolts through every edge with half the nuts gone,
    and a crank handle standing out of the back."""
    s.ramp('iron', ['D6DADF', 'A4A9B0', '72777E', '454A50'], 'IiyY')
    s.ramp('brass', ['F0D68C', 'C9A24A', '97762E', '5E4A1C'], 'BbqQ')
    s.ramp('rust', ['D88A52', 'B0592C', '7C3A1C', '4A220F'], 'RrtT')
    s.ramp('oil', ['5C564E', '3A352F', '24201C'], 'OoK')
    s.dot('E', 0x14120F)
    s.dot('W', 0xFFF4C0)

    def mail(width, height, skew=2):
        return [''.join('I' if (x + y * skew) % 4 == 0 else 'y' if (x + y * skew) % 4 == 2 else 'i' for x in range(width)) for y in range(height)]

    h = s.head
    h.shade('iron')
    h.map('f', ['IiIiiIiy', 'IiiiiiiY', 'yiBiiBiy', 'iEEEEEEy', 'iEEEEEEy', 'IiiiiiiY', 'yiBiiBiy', 'YyYyyYyY'])
    h.map('r', ['IiIiiIiy', 'IiiiiiiY', 'yiiBBiiy', 'iiiBqiiy', 'iiiBBiiy', 'Iiiiiiiy', 'yiiiiiiY', 'YyYyyYyY'])
    h.map('l', ['BbBbbBbq', 'BbbbbbbQ', 'qbbbbbbq', 'bbbEEbbq', 'bbbEEbbq', 'Bbbbbbbq', 'qbbbbbbQ', 'QqQqqQqQ'])
    h.map('b', ['IiIiiIiy', 'IiiiiiiY', 'yiBiiBiy', 'iiiiiiiy', 'iiiiiiiy', 'IiiiiiiY', 'yiBiiBiy', 'YyYyyYyY'])
    h.map('t', ['IiiiiiiY', 'IiBBBBiY', 'iBbqqbBy', 'iBqEEqBy', 'iBqEEqBy', 'iBbqqbBy', 'IiBBBBiY', 'YyyyyyyY'])
    s.hat.map('f', ['..BbbB..', '.BbqqbB.', '.QqqqqQ.', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['..Bbb...', '.BbqQ...', '..Qq....', '...BBBB.', '........', '........', '........', '........'])
    s.hat.map('l', ['..bbB...', '.QqbB...', '..qQ....', '........', '........', '........', '........', '........'])
    s.hat.map('b', ['..BbbB..', '.BbqqbB.', '.QqqqqQ.', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['..BbbB..', '.BbEEbB.', 'BbEEEEbB', 'BbEEEEqB', '.BbEEqB.', '..BqqB..', '........', '........'])

    b = s.body
    b.shade('iron')
    b.map('f', mail(8, 12))
    b.map('f', ['.B.B.', 'BqbqB', '.bEb.', 'BqbqB', '.B.B.'], x=0, y=1)
    b.map('f', ['oOoOoOoO'], x=0, y=9)
    b.map('f', ['RrtRrtRr', 'tTrtTrtT'], x=0, y=10)
    b.map('b', mail(8, 12, 3))
    b.dots('b', 'E', (2, 3), (5, 6), (3, 8), (6, 2))
    b.map('b', ['..BB..', '..BB..', '..bb..'], x=1, y=3)
    for face in 'rl':
        b.map(face, [row[:4] for row in mail(4, 12)])
    b.map('t', ['IiiiiiiY', 'IiBBBBiY', 'iBbqqbBy', 'YyyyyyyY'])
    a = s.arm
    a.shade('iron')
    for face in 'frbl':
        a.map(face, mail(4, 12))
    a.dots('f', 'E', (1, 4), (2, 9))
    a.map('f', ['RrtR', 'tTrt'], x=0, y=10)
    a.map('t', ['IiiY', 'IBBY', 'IBBY', 'YyyY'])
    w = s.waist
    w.shade('iron')
    for face in 'fb':
        w.map(face, mail(8, 6), y=6)
    for face in 'rl':
        w.map(face, mail(4, 6), y=6)
    g = s.leg
    g.shade('iron')
    for face in 'frbl':
        g.map(face, mail(4, 12, 3))
    g.dots('f', 'B', (0, 3), (3, 3), (0, 8), (3, 8))
    g.dots('f', 'E', (3, 5))
    f = s.foot
    f.shade('rust')
    for face in 'frbl':
        f.map(face, ['RrtR', 'rrtT', 'rTtT', 'tTtT', 'TtTT', 'OoOK'], y=6)
    f.map('f', ['RrtR', 'rBBr', 'rTtT', 'tTtT', 'TtTT', 'OoOK'], y=6)
    f.map('u', ['KOOK', 'OKKO', 'OKKO', 'KOOK'])

    rows = ['##########'] * 2 + ['##......##'] * 6 + ['##........'] * 12
    copykit.armor_tool.WING_SHAPES['crank'] = rows
    wings(s, 'iron', 'crank', lining='oil', edge='oil')
    k = s.wing
    for y in range(2, 8):
        k.put('b', 8, y, 'R')
        k.put('b', 9, y, 'r')
    for y in (4, 9, 14, 18):
        k.put('b', 0, y, 'B')
        k.put('b', 1, y, 'b')
    k.put('b', 5, 0, 'B')
    k.put('b', 5, 1, 'b')


# Who is still out there.

@humanoid('fallenoff_nut')
def nut(s):
    """A hex nut a man's height with a thread worn down its middle: bright steel all over, brass threads for feet and a nut as big as a head set on the top."""
    s.ramp('steel', ['D6DADF', 'A4A9B0', '72777E', '454A50'], 'AaBb')
    s.ramp('thread', ['F0D68C', 'C9A24A', '97762E', '5E4A1C'], 'TtUu')
    s.cover('steel')
    s.body.rect('f', 0, 3, 8, 4, 'b').rect('f', 0, 8, 8, 9, 'b').vline('f', 4, 0, 12, 'B')
    s.arm.shade('steel', tone=1)
    s.leg.shade('steel', tone=2)
    s.leg.rect('f', 0, 9, 4, 12, 'T').rect('b', 0, 9, 4, 12, 'T')
    s.head.shade('thread')
    s.head.rect('f', 1, 3, 3, 4, 'B').rect('f', 5, 3, 7, 4, 'B').hline('f', 6, 2, 6, 'u')
    k = s.kit
    k.at(0, 5.0, 0, 10, 2.6, 10, '8C9096')
    k.at(0, 7.4, 0, 8.4, 2.4, 8.4, 'A4A9B0')
    k.at(0, 8.7, 0, 3.2, 1.0, 3.2, '24201C')


@humanoid('fallenoff_curl')
def curl(s):
    """A curl of swarf off a lathe that was left running: bright silver ribbon wound into a person, with a loose coil standing up out of the head."""
    s.ramp('ribbon', ['F4F6FA', 'C8CCD4', '8E94A0', '5E6470'], 'CcDd')
    s.cover('ribbon')
    s.body.rect('f', 0, 2, 8, 3, 'd').rect('f', 0, 6, 8, 7, 'd').rect('f', 0, 10, 8, 11, 'd')
    s.arm.shade('ribbon', tone=1)
    s.leg.shade('ribbon', tone=2)
    s.head.shade('ribbon')
    s.head.rect('f', 1, 3, 3, 4, 'd').rect('f', 5, 3, 7, 4, 'd').hline('f', 6, 3, 5, 'D')
    k = s.kit
    k.at(0, 5.2, 0, 8, 0.7, 8, 'C8CCD4')
    k.at(0, 6.0, 0, 6, 0.7, 6, '8E94A0')
    k.at(0, 6.8, 0, 4, 0.7, 4, 'C8CCD4')
    k.at(0, 7.6, 0, 2, 0.7, 2, '8E94A0')
    k.at(-4.2, 3.0, 0, 3.4, 0.6, 2.4, 'C8CCD4', rot=('z', 25))
    k.at(4.2, 3.0, 0, 3.4, 0.6, 2.4, 'C8CCD4', rot=('z', -25))


@humanoid('fallenoff_wrecker')
def wrecker(s):
    """The one who came to strip the machine and stayed to strip the rest: an orange coverall black to the elbows, a yellow hard hat and a sledge on the back."""
    s.ramp('suit', ['F0A050', 'D87A28', 'A85A18', '6C3A0C'], 'OoPp')
    s.ramp('skin', ['D8C0A8', 'B89C84', '8C7660'], 'HhJ')
    s.cover('suit')
    s.body.rect('f', 1, 2, 7, 11, 'o').rect('f', 2, 3, 6, 5, 'P').rect('f', 0, 9, 8, 12, 'p')
    s.arm.shade('suit', tone=1)
    s.arm.rect('f', 0, 7, 4, 12, 'p')
    s.leg.shade('suit', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 5.2, 0, 10.6, 0.8, 10.6, 'E8C020')
    k.at(0, 6.2, 0, 8.6, 2.2, 8.6, 'E8C020')
    k.at(-4.2, -1.4, -5.6, 0.8, 13, 0.8, '6C3A0C', rot=('z', -14))
    k.at(-5.8, 5.6, -5.6, 4.2, 2.4, 2.4, '8C9096', rot=('z', -14))


# Where they were. A floor is at y 0 and people stand at y 1.

COMMON = dict(plate='cc:fallenoff_scrap_plate', swarf='cc:fallenoff_swarf', nuts='cc:fallenoff_nut_heap', grease='cc:fallenoff_sump_grease', iron='iron_block', dark='black_concrete',
              grey='light_gray_concrete', gray='gray_concrete', rust='orange_terracotta', rust2='red_terracotta', basalt='polished_basalt[axis=y]', basx='polished_basalt[axis=x]',
              basz='polished_basalt[axis=z]', chainy='iron_chain[axis=y]', chainx='iron_chain[axis=x]', chainz='iron_chain[axis=z]', bars='iron_bars', cop='copper_block',
              cut='cut_copper', oxid='oxidized_copper', weather='weathered_copper', gold='gold_block', lamp='lantern', hang='lantern[hanging=true]', glass='glass',
              pane='glass_pane', water='water', barrel='barrel[facing=up]', anvil='anvil[facing=east]', grind='grindstone[face=floor,facing=east]', piston='piston[facing=up]',
              furnace='furnace[facing=south]', blast='blast_furnace[facing=south]', smith='smithing_table', carpet='gray_carpet', yellow='yellow_concrete', orange='orange_concrete',
              end='end_rod[facing=up]', lever='lever[face=floor,facing=north]', button='stone_button[face=floor,facing=north]')


def wheel(b, cx, cy, z0, r, thick, role, inner=0):
    """A disc standing in the flat of the wall, thick blocks deep."""
    for x in range(int(cx - r) - 1, int(cx + r) + 2):
        for y in range(int(cy - r) - 1, int(cy + r) + 2):
            d = math.hypot(x - cx, y - cy)
            if d <= r + 0.3 and (not inner or d > inner - 0.5):
                for z in range(z0, z0 + thick):
                    b.set(x, y, z, role)


def bolts(b, x0, y0, z0, x1, y1, z1, role='cop', every=3):
    """Rivet heads along a wall."""
    for x in range(x0, x1 + 1, every):
        for y in range(y0, y1 + 1, every):
            b.set(x, y, z0, role)


yard = c.build('fallenoff_spares_yard', (33, 20, 25), 'the spares yard: the kit the first party brought to mend a machine, worked into a fence and a wheel by something that had never seen a fence or a wheel', **COMMON)
yard.fill(0, 0, 0, 32, 0, 24, ['plate', 'plate', 'plate', 'nuts', 'swarf'])
for x in range(0, 33, 4):
    yard.fill(x, 1, 0, x, 6, 0, 'basalt')
yard.fill(0, 3, 0, 32, 3, 0, 'basx').fill(0, 6, 0, 32, 6, 0, 'basx')
for x in range(2, 31, 4):
    yard.line((x, 1, 0), (x + 2, 5, 0), 'dark').set(x + 2, 5, 0, 'grey').set(x + 1, 3, 0, 'rust')
    yard.fill(x + 1, 4, 0, x + 3, 4, 0, 'bars') if x % 8 == 2 else None
yard.fill(0, 1, 24, 32, 2, 24, ['plate', 'nuts', 'plate'])
wheel(yard, 20, 10, 11, 8, 3, 'iron', inner=6.4)
wheel(yard, 20, 10, 12, 8, 1, 'iron', inner=7)
for ang in range(0, 360, 45):
    yard.line((20, 10, 12), (20 + 7.5 * math.cos(math.radians(ang)), 10 + 7.5 * math.sin(math.radians(ang)), 12), 'oxid', thick=0)
yard.fill(19, 9, 11, 21, 11, 13, 'furnace').set(20, 10, 11, 'furnace').fill(19, 9, 13, 21, 11, 13, 'cop').set(20, 10, 13, 'lamp')
yard.fill(12, 1, 11, 12, 3, 13, 'basalt').fill(28, 1, 11, 28, 3, 13, 'basalt').fill(12, 2, 12, 12, 2, 12, 'chainy')
yard.walls(2, 1, 8, 10, 6, 18, ['plate', 'plate', 'grey', 'nuts']).fill(2, 7, 8, 10, 7, 18, ['plate', 'basz'])
yard.fill(3, 1, 9, 9, 6, 17, 'air').fill(5, 1, 8, 7, 3, 8, 'air')
yard.fill(4, 1, 9, 4, 3, 9, 'barrel').fill(4, 1, 11, 4, 2, 11, 'barrel').fill(9, 1, 10, 9, 1, 16, 'grind').fill(8, 1, 14, 8, 1, 16, 'smith')
yard.set(5, 1, 17, 'anvil').set(9, 6, 9, 'hang').set(3, 1, 16, 'lamp').fill(3, 2, 17, 8, 2, 17, 'plate')
yard.fill(6, 1, 12, 7, 1, 13, 'carpet')
yard.ball(26, 1, 18, 3.4, ['nuts', 'nuts', 'plate'], squash=0.7).ball(29, 1, 21, 2.2, 'nuts', squash=0.6).ball(14, 1, 20, 2.6, 'swarf', squash=0.5)
yard.litter(1, 1, 31, 23, 'nuts', 0.05).litter(1, 1, 31, 23, 'carpet', 0.03, seed=2).decay(0.04, roles=['bars', 'basx'], keep=3)
yard.loot(5, 1, 10, 'east', kind='barrel').loot(24, 1, 2, 'south')
yard.note(8, 1, 12, 'Yard Book', 'Spares received: one of each. We were told one of each was enough.',
          'Day six. The rifles from the locker are in the fence. The stove is in the wheel. Both are doing what they were told.', facing='west')

crane = c.build('fallenoff_half_crane', (29, 34, 29), 'a crane that got as far as its jib: four legs, a mast, a cab and an arm that stops in the middle of the air where the parts ran out', **COMMON)
crane.fill(0, 0, 0, 28, 0, 28, ['plate', 'plate', 'nuts', 'swarf'])
for lx, lz in ((8, 8), (20, 8), (8, 20), (20, 20)):
    crane.fill(lx, 1, lz, lx, 8, lz, 'basalt')
crane.fill(8, 8, 8, 20, 8, 8, 'basx').fill(8, 8, 20, 20, 8, 20, 'basx').fill(8, 8, 8, 8, 8, 20, 'basz').fill(20, 8, 8, 20, 8, 20, 'basz')
crane.fill(13, 9, 13, 15, 29, 15, 'iron').fill(14, 9, 14, 14, 29, 14, 'air')
for y in range(9, 30, 4):
    crane.fill(13, y, 13, 15, y, 15, 'basalt')
for i in range(0, 18):
    a = math.radians(i * 30)
    crane.set(14 + 4.6 * math.cos(a), 1 + i, 14 + 4.6 * math.sin(a), ['plate', 'grey'][i % 2])
crane.room(11, 18, 11, 17, 23, 17, ['plate', 'grey', 'plate'], inside='air')
crane.fill(11, 19, 11, 17, 21, 11, 'pane').fill(12, 19, 17, 16, 21, 17, 'pane').fill(14, 18, 14, 14, 18, 14, 'iron')
crane.fill(13, 19, 12, 15, 19, 12, 'carpet').set(14, 19, 13, 'smith').set(12, 19, 15, 'lever').set(16, 19, 15, 'button').set(14, 22, 14, 'hang')
crane.fill(11, 19, 16, 11, 20, 16, 'air')
crane.fill(10, 24, 13, 22, 24, 15, 'basx').fill(10, 24, 14, 22, 24, 14, 'iron')
crane.line((14, 25, 14), (14, 30, 14), 'chainy')
crane.fill(14, 28, 14, 14, 30, 14, 'chainy').fill(12, 29, 12, 16, 30, 16, 'plate')
crane.line((15, 28, 14), (26, 27, 14), 'iron', thick=0).line((15, 31, 14), (26, 27, 14), 'chainx')
crane.fill(14, 30, 14, 20, 30, 14, 'basx').fill(20, 29, 14, 27, 29, 14, 'basx')
crane.line((27, 29, 14), (27, 24, 14), 'chainy')
crane.fill(4, 25, 13, 8, 28, 15, ['dark', 'iron', 'dark']).set(6, 29, 14, 'lamp')
crane.ball(4, 1, 24, 3, ['nuts', 'plate'], squash=0.7).ball(24, 1, 5, 3.4, ['nuts', 'nuts', 'swarf'], squash=0.6)
crane.litter(1, 1, 27, 27, 'nuts', 0.05).decay(0.03, roles=['pane', 'chainy', 'chainx'], keep=8)
crane.loot(13, 19, 15, 'north').loot(20, 1, 12, 'west', kind='barrel')
crane.note(15, 19, 12, 'Cab Log', 'Fitted: legs, mast, cab. Jib in progress. The next part is on its way to us.',
           'Day nine. The jib has stopped at the same place every day. We moved the tape to see. The tape was right.', facing='south')

boss = c.build('fallenoff_assembly_floor', (55, 24, 55), 'the floor of the machine shop where all the parts are brought: the one machine every part is trying to be, never finished and always nearly there', **COMMON)
boss.fill(0, 0, 0, 54, 0, 54, ['plate', 'plate', 'plate', 'grey'])
for ring in range(26, 0, -1):
    role = ['plate', 'grey', 'plate', 'iron'][(ring // 4) % 4]
    boss.disc(27, 0, 27, ring, role)
for ring in (8, 14, 20, 25):
    boss.disc(27, 0, 27, ring, 'grease', inner=ring - 0.9)
for ang in range(0, 360, 30):
    boss.line((27 + 9 * math.cos(math.radians(ang)), 0, 27 + 9 * math.sin(math.radians(ang))), (27 + 25 * math.cos(math.radians(ang)), 0, 27 + 25 * math.sin(math.radians(ang))), 'grease')
boss.disc(27, 0, 27, 6, 'iron').disc(27, 0, 27, 3, 'dark')
for y in range(1, 6):
    boss.disc(27, y, 27, 26.5, ['nuts', 'plate', 'nuts', 'swarf'], inner=24.5 - y * 0.2)
for ang in range(0, 360, 12):
    if 70 < ang < 110:
        continue
    a = math.radians(ang)
    boss.ball(27 + 26 * math.cos(a), 5, 27 + 26 * math.sin(a), 1.6, 'nuts', squash=0.7)
for k, ang in enumerate(range(10, 360, 40)):
    a = math.radians(ang)
    px, pz = 27 + 21 * math.cos(a), 27 + 21 * math.sin(a)
    h = 9 + (k * 5) % 7
    boss.fill(round(px), 1, round(pz), round(px), h, round(pz), 'basalt')
    qx, qz = 27 + 21 * math.cos(a + 0.35), 27 + 21 * math.sin(a + 0.35)
    boss.fill(round(qx), 1, round(qz), round(qx), h - 2, round(qz), 'basalt')
    boss.line((px, h, pz), (qx, h - 2, qz), 'basx')
    if k % 3 == 0:
        boss.line((px, h, pz), (px + 3 * math.cos(a + 1.2), h + 3, pz + 3 * math.sin(a + 1.2)), 'iron')
    if k % 2 == 0:
        boss.set(round(px), h + 1, round(pz), 'hang')
for ang in range(15, 360, 45):
    a = math.radians(ang)
    boss.set(27 + 24 * math.cos(a), 6, 27 + 24 * math.sin(a), 'lamp')
boss.fill(25, 1, 52, 29, 4, 54, 'air').fill(24, 1, 49, 30, 5, 49, 'plate').fill(24, 1, 50, 24, 5, 54, 'plate').fill(30, 1, 50, 30, 5, 54, 'plate').fill(24, 6, 49, 30, 6, 54, 'plate')
boss.fill(25, 1, 49, 29, 4, 51, 'air')
# The way down stands in the south gate. The others are for whoever comes to fight.
boss.ways(27, 27, (0, 180, 270), 23, 27, 'iron')
boss.set(26, 2, 53, 'lamp').set(28, 2, 53, 'lamp')
boss.litter(3, 3, 51, 51, 'nuts', 0.03).litter(3, 3, 51, 51, 'carpet', 0.015, seed=3)
boss.loot(27, 1, 14, 'south').loot(40, 1, 28, 'west')
boss.note(27, 1, 41, 'Shop Floor Log', 'Everything that falls off anything in the works is brought here. It is sorted by size and then it is built.',
          'It has been a crane, a press, a lift and a loom. It has never been finished. It is always one part short and it is always the part you are holding.', facing='north')
boss.lair((27, 1, 27), (27, 1, 52))

import places_fallenoff  # noqa: E402

places_fallenoff.draw(c)

hole = c.build('fallenoff_ring_hole', (41, 32, 41), 'the hole the size of the doorway: a ring cut clean out of the ground, the one shape every heap, frame and wheel around it has built toward and then not made', **COMMON)
hole.fill(0, 0, 14, 40, 14, 40, ['plate', 'plate', 'nuts', 'swarf', 'grey'])
for y in range(1, 15):
    hole.disc(20, y, 27, 12, 'air', inner=8.5)
hole.disc(20, 0, 27, 12, 'dark', inner=8.5)
for ang in range(0, 360, 30):
    hole.set(20 + 10.3 * math.cos(math.radians(ang)), 1, 27 + 10.3 * math.sin(math.radians(ang)), 'end')
for z in range(0, 14):
    hole.fill(18, 1, z, 22, z + 1, z, ['plate', 'grey'])
hole.fill(17, 1, 4, 17, 3, 4, 'basalt').fill(23, 1, 4, 23, 3, 4, 'basalt').set(17, 4, 4, 'lamp').set(23, 4, 4, 'lamp')
# First try: a square frame, and the diagonal that would have made it a ring is lying beside it.
hole.fill(2, 15, 17, 2, 25, 17, 'basalt').fill(9, 15, 17, 9, 25, 17, 'basalt').fill(2, 25, 17, 9, 25, 17, 'basx').fill(3, 15, 17, 8, 15, 17, 'iron')
hole.line((2, 15, 17), (8, 24, 17), 'chainy')
hole.fill(12, 15, 17, 18, 15, 17, 'basx').set(11, 15, 18, 'anvil')
# Second try: a triangle with a side missing.
hole.fill(31, 15, 17, 38, 15, 17, 'basx').line((31, 15, 17), (35, 26, 17), 'basalt').line((38, 15, 17), (36, 24, 17), 'basalt').set(35, 27, 17, 'hang')
# Third try: a spiral of chain that goes up and round and stops where it began to come back.
for i in range(0, 22):
    a = math.radians(i * 20)
    hole.set(7 + 4 * math.cos(a), 15 + i * 0.6, 35 + 4 * math.sin(a), 'chainy' if i % 2 else 'chainz')
# Fourth try: an arch that nearly meets itself.
hole.line((32, 15, 35), (34, 25, 35), 'iron', thick=0).line((38, 15, 35), (36, 25, 35), 'iron', thick=0).set(35, 25, 35, 'iron')
hole.ball(36, 15, 28, 2.6, ['nuts', 'plate'], squash=0.6).ball(4, 15, 26, 3.0, ['nuts', 'nuts', 'swarf'], squash=0.6).ball(20, 15, 15, 2.4, ['swarf', 'nuts'], squash=0.5)
hole.set(3, 15, 38, 'lamp').set(37, 15, 15, 'lamp').set(20, 15, 38, 'lamp')
hole.litter(1, 15, 39, 39, 'nuts', 0.04, y=15).decay(0.03, roles=['basx', 'chainy'], keep=17)
hole.loot(15, 15, 20, 'east', kind='barrel')
hole.note(20, 15, 17, 'Thin Point', 'The part is gone. The hole is the shape of the door and nothing else.',
          'Every heap and frame here has been built toward a ring. They stop one piece short or one bolt short. We tried to finish one. The piece went into the hole.', facing='south')

def ring_x(b, x, cy, cz, r, role):
    """A ring standing across the x axis."""
    for ang in range(0, 360, 6):
        b.set(x, cy + r * math.sin(math.radians(ang)), cz + r * math.cos(math.radians(ang)), role)


post = c.build('fallenoff_post', (23, 12, 19), 'the camp MFLUX left inside a boiler drum on its side: a bed, a store and a bench, and a notice asking people not to leave anything lying about', **COMMON)
post.use(bed='gray_bed[facing=north,part=foot]', bed2='gray_bed[facing=north,part=head]', bench='smithing_table', bench2='grindstone[face=floor,facing=north]', stool='stone_brick_stairs[facing=west]')
post.fill(0, 0, 0, 22, 0, 18, ['plate', 'plate', 'nuts', 'swarf'])
for x in range(3, 20):
    ring_x(post, x, 4, 9, 5.4, 'basx' if x % 4 == 3 else ['iron', 'plate', 'weather'][x % 3])
    ring_x(post, x, 4, 9, 4.6, ['iron', 'plate', 'weather'][x % 3])
for x in (3, 19):
    for ang in range(0, 360, 45):
        post.set(x, 4 + 5 * math.sin(math.radians(ang)), 9 + 5 * math.cos(math.radians(ang)), 'cop')
for y in range(0, 9):
    for z in range(3, 16):
        if math.hypot(y - 4, z - 9) < 5.4:
            post.set(20, y, z, ['plate', 'iron'][(y + z) % 2])
post.fill(1, 1, 9, 3, 3, 9, 'air').fill(2, 1, 7, 2, 3, 7, 'basalt').fill(2, 1, 11, 2, 3, 11, 'basalt').fill(2, 4, 7, 2, 4, 11, 'basz')
for x in range(4, 19):
    for z in range(5, 14):
        if math.hypot(z - 9, 0) < 4.4:
            post.set(x, 1, z, ['plate', 'grey'][(x + z) % 2]) if post.empty(x, 1, z) and (x + z) % 5 == 0 else None
post.set(6, 9, 9, 'hang').set(11, 9, 9, 'hang').set(16, 9, 9, 'hang')
post.set(7, 1, 12, 'lamp').set(16, 1, 6, 'lamp')
post.fill(12, 1, 8, 14, 1, 10, 'carpet')
post.fill(5, 1, 6, 6, 1, 6, 'barrel').fill(5, 1, 8, 6, 1, 8, 'barrel').fill(5, 2, 6, 5, 2, 6, 'barrel')
post.set(17, 1, 11, 'bed').set(17, 1, 12, 'bed2')
post.set(8, 1, 6, 'bench').set(9, 1, 6, 'bench2').set(8, 1, 7, 'stool')
post.set(10, 1, 12, 'anvil')
post.loot(6, 1, 11, 'east').loot(11, 1, 5, 'south', kind='barrel')
post.note(13, 1, 7, 'Field Post, F7', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
          'Do not leave parts lying about. Do not leave anything lying about. We keep a list and it has a blank line at the bottom and you will not like what goes on it.', facing='south')
