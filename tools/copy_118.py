"""Copy 118, Almost Nothing: hardly any world. Dark blue night with small warm lamps in it, wax white and lamp yellow, and a great deal of nothing around every one."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('118')
c.world(sky=0x07091A, fog=0x0C0F22, clouds=None, fog_start=24, fog_end=210, sun_at=118, daylight=0.34, stars=0.9, sunlight=0x8890C0, light=0x14182C, block_light=0xFFD890,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='end_rod', chance=0.0006)
c.biome('kept_lawn', grass=0x8E9C6C, foliage=0x7E8C5C, water=0x4A5870, sky=0x0A0E24, fog=0x121830, particle='end_rod', chance=0.0012, temp=0.6)
c.biome('spare_room', grass=0x9A8A68, foliage=0x8A7A58, water=0x5A5870, sky=0x120E1C, fog=0x1C1626, particle='end_rod', chance=0.0008, temp=0.7)
c.biome('the_dim', grass=0x5A5A5E, foliage=0x4A4A52, water=0x2A2C3C, sky=0x040408, fog=0x08080E, fog_end=90, particle='ash', chance=0.01, temp=0.3)
c.biome('first_light', grass=0xB8C890, foliage=0xA8C080, water=0x78A0C8, sky=0x2A3260, fog=0x3A4474, fog_end=320, particle='end_rod', chance=0.004, temp=0.9)

c.ground('leftover_turf', 'moss', 0x8C9A6C, accent=0x5E6C48, second=0xC4CE9C)
c.ground('backing_stone', 'paper', 0x8E8A84, accent=0x6E6A66, second=0xB4B0A8)
c.ground('dust_floor', 'sand', 0x6C6862, accent=0x4A4640, second=0x8A867E)
c.ground('light_step', 'dots', 0xFFEEB0, accent=0xFFFFFF, second=0xFFD878)
c.ore('lastlight', 0xFFE070, 'star', 'shards', 'drop', host='backing_stone')
c.ore('remnant', 0xC8C4D8, 'flake', 'crust', 'plate', host='dust_floor')
c.ore('hollowgold', 0xE8B848, 'ring', 'curl', 'coil', host='backing_stone')
c.icon('stray_button', 0xD8D0BC, ['', '', '', '......22222', '....221111122', '...21111111123', '...21111111233', '...2111d1d1233', '...2111d1d1233', '...21111111233', '...22111112334', '....221112334', '......23334'],
       d=0x3A3630)
c.food('kitchen_toast', 'tablet', 0xD8A858, a=0xF0D090, b=0x8A5A28, c=0x5C3A18)
c.food('lamp_fruit', 'fruit', 0xF0D060, a=0xFFF4B0, b=0x6E8A3A, c=0xB88820)

wax = c.mat('c118_wax', 'satin', 0xF0E8D0)
brass = c.mat('c118_brass', 'metal', 0xB8A070)
lead = c.mat('c118_lead', 'metal', 0x5A586C)
ink = c.mat('c118_ink', 'satin', 0x24223A)
glass = c.mat('c118_glass', 'crystal', 0xDCE8F4)
ash = c.mat('c118_ash', 'rock', 0x8A8680)
cord = c.mat('c118_cord', 'leather', 0x7A6A50)
glow = c.mat('c118_glow', 'energy', 0xFFE8A0)


@model('last_candle', grip=(8, 0))
def last_candle(m):
    """A sword made as a candle: a wax blade with a drip tray for a guard, three runs of wax down it and a small flame for the point."""
    haft(m, -6, 3, 1.5, cord, brass, [(-5, -3)], cap=brass)
    m.cone(8, 3, 4.2, 3.8, 3.8, brass, steps=1, facets=14)
    m.cone(8, 4.2, 5.4, 2.8, 2.8, brass, steps=1, facets=14)
    m.box(6.4, 5.4, 6.4, 9.6, 25, 9.6, wax)
    m.box(6.0, 19, 6.0, 10.0, 22, 10.0, wax)
    for x, z, y0, y1 in ((5.7, 7.6, 14, 23), (10.3, 8.6, 10, 19), (7.4, 10.3, 16, 23), (8.9, 5.7, 12, 20)):
        m.box(x - 0.4, y0, z - 0.4, x + 0.4, y1, z + 0.4, wax)
    m.box(7.8, 25, 7.8, 8.2, 27, 8.2, ink)
    m.crystal(8, 26.6, 30.6, 1.4, glow, tip=0.6, glow=True)
    m.box(7.7, 6, 5.9, 8.3, 20, 6.4, glass)


@model('wick_trimmer', grip=(8, 2), motion='dagger')
def wick_trimmer(m):
    """Small scissors: two finger rings, two blades crossed at a pivot and a lit nick on each edge."""
    m.ring(6.0, 2.4, 2.3, 0.7, 0.9, brass, segs=14, plane='xy')
    m.ring(10.0, 2.4, 2.3, 0.7, 0.9, brass, segs=14, plane='xy')
    m.bar(6.4, 4.4, 9.6, 14, 1.4, 0.9, brass)
    m.bar(9.6, 4.4, 6.4, 14, 1.4, 1.2, brass)
    m.bar(9.4, 13.6, 8.1, 25, 1.5, 0.9, glass)
    m.bar(6.6, 13.6, 7.9, 25, 1.5, 1.2, glass)
    m.box(7.2, 12.6, 6.6, 8.8, 14, 9.4, lead)
    m.box(7.7, 18, 7.0, 8.3, 24, 7.3, glow, glow=True)


signal = bow('signal_bow', brass, cord, ink, accent=glass, glow=glow, length=38, style='long', string='white_wool')


@model('lamplighters_pole', grip=(8, 3), motion='staff')
def lamplighters_pole(m):
    """A long pole with a hook at the top and a small lantern hung in the hook. The pole is dark and the lantern is the only part that shines."""
    haft(m, -12, 22, 1.3, ink, brass, [(-11, -8), (3, 5)], cap=brass)
    m.arc(11, 22, 3.0, 20, 200, 0.9, 1.0, brass, segs=10, plane='xy')
    m.box(13.3, 19.2, 7.4, 14.3, 20.3, 8.6, brass)
    m.box(12.6, 15.0, 7.0, 15.0, 15.8, 9.0, brass)
    m.box(12.6, 19.2, 7.0, 15.0, 19.8, 9.0, brass)
    for x in (12.6, 14.4):
        m.box(x, 15.8, 7.0, x + 0.6, 19.2, 7.6, brass)
        m.box(x, 15.8, 8.4, x + 0.6, 19.2, 9.0, brass)
    m.box(13.0, 16.0, 7.6, 14.6, 19.0, 8.4, glow, glow=True)


battleaxe('tether_axe', ash, cord, brass, accent=glass, glow=glow, length=30, style='crescent', size=1.2)

pickaxe('glim_pick', ash, 'wood_dark_oak', brass, accent=glass, glow=glow, length=22, style='straight')
toolaxe('trim_hatchet', lead, 'wood_birch', brass, accent=wax, length=21, style='hatchet')
shovel('floorboard_spade', brass, 'wood_dark_oak', lead, length=24, style='spade')
hoe('sill_hoe', lead, 'wood_birch', brass, length=24, style='hoe')
fishing_rod('lantern_line_rod', 'wood_bamboo', ink, brass, accent=glass, glow=glow, length=36, style='reel')

charm('spare_wick', wax, cord, accent=ink, style='knot')
charm('last_match', ink, brass, accent=wax, glow=glow, style='tag')


@model('pocket_lamp', kind='block')
def pocket_lamp(m):
    m.box(5.5, 1, 5.5, 10.5, 2.2, 10.5, brass)
    m.box(6, 2.2, 6, 10, 9.4, 10, glass)
    m.box(6.9, 3.2, 6.9, 9.1, 7.4, 9.1, glow, glow=True)
    m.box(5.5, 9.4, 5.5, 10.5, 10.6, 10.5, brass)
    m.ring(8, 12.6, 1.7, 0.5, 0.6, brass, segs=10, plane='xy')
    m.box(7.3, 10.6, 7.3, 8.7, 11.4, 8.7, brass)


@model('gleamhold_helmet', kind='worn', gui=ICON_VIEW)
def gleamhold_helmet(m):
    """No helmet at all: a flat brow band in three pieces that stands off the face, three shards behind the head and a ring of light over everything, with a bead of light at each join."""
    m.rbox(8, 9.6, 0.9, 6.0, 1.4, 0.9, wax, axis='y', angle=0)
    m.rbox(3.6, 9.6, 2.6, 4.4, 1.4, 0.9, wax, axis='y', angle=-48)
    m.rbox(12.4, 9.6, 2.6, 4.4, 1.4, 0.9, wax, axis='y', angle=48)
    m.rbox(8, 12.8, 13.6, 1.2, 5.6, 0.9, wax, axis='z', angle=12)
    m.rbox(4.6, 11.4, 12.6, 1.0, 4.2, 0.9, wax, axis='z', angle=-20)
    m.rbox(11.4, 11.4, 12.6, 1.0, 4.2, 0.9, wax, axis='z', angle=24)
    for x, y, z in ((5.2, 9.6, 1.2), (10.8, 9.6, 1.2), (2.0, 9.6, 4.6), (14.0, 9.6, 4.6)):
        m.box(x - 0.5, y - 0.5, z - 0.5, x + 0.5, y + 0.5, z + 0.5, glow, glow=True)
    m.ring(8, 15.6, 7.2, 0.4, 0.4, glow, segs=24, plane='xz', glow=True)


@model('gleamhold_chestplate', kind='worn', gui=ICON_VIEW)
def gleamhold_chestplate(m):
    """A breast plate, a spine plate and two shoulder plates, none of them touching the body or each other, with a thread of light over each shoulder to hold them."""
    m.box(4.2, 5.4, 3.6, 11.8, 12.6, 4.6, wax)
    m.box(5.0, 3.8, 3.8, 11.0, 5.4, 4.4, wax)
    m.box(6.0, 3.0, 11.8, 10.0, 12.6, 12.6, wax)
    for x0, x1 in ((0.4, 3.6), (12.4, 15.6)):
        m.box(x0, 12.6, 4.8, x1, 14.0, 11.2, wax)
        m.box(x0 + 0.4, 14.0, 5.6, x1 - 0.4, 14.8, 10.4, lead)
    for x in (5.2, 10.4):
        m.box(x, 12.8, 4.7, x + 0.5, 13.6, 11.6, glow, glow=True)
    m.box(7.5, 5.0, 4.0, 8.5, 12.0, 4.5, glow, glow=True)


icons('gleamhold', pieces=('leggings', 'boots'), main=wax, trim=brass, dark=ink, accent=glass, lit=glow, legs='wraps', boots='shoes')


@armor('gleamhold')
def gleamhold(s):
    """Almost no armour. A thin band across the brow, one floating plate on the chest and one on the spine, a shoulder shard to each side, a shin plate to each leg and a sole under each foot,
    all of them wax white over a body that is only shade, with a hanging cape of loose threads of lamp light behind. Everything between the pieces is the wearer."""
    s.ramp('wax', ['FFFDF2', 'F0E8CE', 'CDBF9C', '8E8468'], 'WwVv')
    s.ramp('lamp', ['FFF6C0', 'F6D468', 'C49A30'], 'LlK')
    s.ramp('ink', ['3C3A56', '24223C', '14122A', '0A0818'], 'IiXx')

    def over(part, face, rows, y=0):
        part.map(face, [row.replace('.', '_') for row in rows], y=y)

    h = s.head
    for face in 'rflb':
        h.rect(face, 0, 3, 8, 4, 'W')
        h.rect(face, 0, 4, 8, 5, 'w')
    h.put('f', 3, 3, 'L')
    h.put('f', 4, 3, 'L')
    h.put('f', 3, 4, 'l')
    h.put('f', 4, 4, 'l')
    k = s.hat
    for x, y in ((1, 1), (6, 1), (3, 0)):
        k.put('t', x, y, 'W')
        k.put('t', x, y + 1, 'w')
    k.put('b', 3, 1, 'W')
    k.put('b', 3, 2, 'W')
    k.put('b', 3, 3, 'w')
    k.put('b', 4, 1, 'L')

    b = s.body
    b.shade('ink', tone=2)
    over(b, 'f', ['........', '.WWWWWW.', '.WwwwwV.', '.WwwwwV.', '..VvvV..', '...VV...', '........', '...LL...', '...LL...', '...L....', '...L....', '........'])
    over(b, 'b', ['........', '........', '...WW...', '...WV...', '...Wv...', '...Wv...', '...WV...', '...Wv...', '...Wv...', '...vv...', '........', '........'])
    a = s.arm
    a.shade('ink', tone=2)
    for face in 'frbl':
        over(a, face, ['WWWW', 'wwww', 'VVvv'] + ['....'] * 9)
    a.put('f', 0, 3, 'L')
    a.put('f', 3, 3, 'L')
    a.map('t', ['WWWW', 'WwwV', 'WwwV', 'VvvV'])
    w = s.waist
    w.shade('ink', tone=3)
    for face in 'frbl':
        fw = 8 if face in 'fb' else 4
        w.hline(face, 0, 0, fw - 1, 'L')
        w.hline(face, 1, 0, fw - 1, 'K')
    g = s.leg
    g.shade('ink', tone=2)
    over(g, 'f', ['....', '....', '....', '....', '.LL.', '.WW.', '.Ww.', '.Ww.', '.Wv.', '.vv.', '....', '....'])
    over(g, 'r', ['....', '....', '....', '....', '....', '....', '.WW.', '.Wv.', '.Wv.', '....', '....', '....'])
    f = s.foot
    f.shade('ink', tone=3)
    for face in 'frbl':
        over(f, face, ['....', '....', '....', '....', '....', 'wwww'], y=6)
    f.map('u', ['WwwV', 'WwwV', 'WwwV', 'VvvV'])

    # Behind the shoulders: a cape that is only some threads, long and short, each ending in a point of light.
    lengths = {0: 20, 2: 15, 4: 19, 6: 12, 8: 17, 9: 20}
    rows = []
    for y in range(20):
        rows.append(''.join('#' if y < 2 or (x in lengths and y < lengths[x]) else '.' for x in range(10)))
    copykit.armor_tool.WING_SHAPES['threads'] = rows
    wings(s, 'wax', 'threads', lining='lamp', edge='wax')
    q = s.wing
    for x, y in ((0, 19), (2, 14), (4, 18), (6, 11), (8, 16), (9, 19)):
        q.put('b', x, y, 'L')
        q.put('f', 9 - x, y, 'L')


# Who is still out there.

@humanoid('almost_dimmer')
def dimmer(s):
    """A long coat of folded grey cloth and a tall cone for a head that is a snuffer. It goes about with it down over the flame."""
    s.ramp('coat', ['A8A8B0', '808088', '5A5A64', '34343E'], 'CcdD')
    s.ramp('cloth', ['D8D4C8', 'A8A498', '787468'], 'PpQ')
    s.cover('coat')
    for y in (2, 5, 8):
        s.body.hline('f', y, 1, 6, 'D')
    s.body.vline('f', 3, 0, 12, 'Q').vline('f', 4, 0, 12, 'Q')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CcCc', 'dddd', '____', '____', '____', '____', 'dddd', '____', '____', '____', 'PPPP', 'pppp'])
    s.leg.shade('coat', tone=2)
    s.head.shade('cloth')
    s.head.rect('f', 1, 4, 3, 5, 'Q').rect('f', 5, 4, 7, 5, 'Q')
    k = s.kit
    k.at(0, 8.0, 0, 9.4, 1.4, 9.4, '787468')
    k.at(0, 9.2, 0, 7.2, 1.6, 7.2, '8A867A')
    k.at(0, 10.8, 0, 5.0, 1.6, 5.0, '9A968A')
    k.at(0, 12.4, 0, 2.8, 1.6, 2.8, 'A8A498')
    k.at(0, 13.8, 0, 1.0, 1.6, 1.0, 'D8D4C8')
    k.at(0, 8.0, 5.0, 1.0, 1.0, 0.4, 'FFE8A0', glow=True)


@humanoid('almost_glimmer')
def glimmer(s):
    """Thin and lit from the inside, the colour of a candle flame, with a small hanging lantern for a head and nothing in the lantern but light."""
    s.ramp('lit', ['FFF4C0', 'F0D880', 'C8A850', '8A7030'], 'LlmM')
    s.ramp('bone', ['E8E0C8', 'B8B098', '888068'], 'BbN')
    s.cover('lit')
    s.body.rect('f', 2, 1, 5, 9, 'B')
    s.body.vline('f', 3, 0, 12, 'L').vline('f', 4, 0, 12, 'L')
    s.arm.shade('bone', tone=1)
    s.leg.shade('lit', tone=1)
    s.head.shade('bone')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N')
    k = s.kit
    k.at(0, 8.0, 0, 8.6, 0.8, 8.6, '8A7030')
    for x, z in ((-3.8, -3.8), (3.8, -3.8), (-3.8, 3.8), (3.8, 3.8)):
        k.at(x, 11.2, z, 0.8, 6.0, 0.8, '8A7030')
    k.at(0, 11.2, 0, 5.8, 5.2, 5.8, 'FFF0A8', glow=True)
    k.at(0, 14.4, 0, 8.6, 0.9, 8.6, '8A7030')


@humanoid('almost_gap')
def gap(s):
    """A tall dark figure with a doorway of light let into its chest: a bright frame, a paler door in it and a handle. Over its head stands an empty door frame."""
    s.ramp('coat', ['4A4860', '34324C', '22203A', '12102A'], 'CcdD')
    s.ramp('lamp', ['FFF6C0', 'F6D468', 'C49A30'], 'LlK')
    s.ramp('skin', ['9A98A8', '706E80', '4A485A'], 'HhJ')
    s.cover('coat')
    s.body.rect('f', 1, 1, 7, 12, 'L')
    s.body.rect('f', 2, 2, 6, 12, 'K')
    s.body.rect('f', 2, 2, 6, 11, 'l')
    s.body.put('f', 5, 7, 'D')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CcCc', 'dddd', '____', '____', '____', '____', '____', '____', '____', '____', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'L').rect('f', 5, 3, 7, 4, 'L')
    k = s.kit
    k.at(-4.6, 10.2, 0, 1.4, 5.8, 1.4, '34324C')
    k.at(4.6, 10.2, 0, 1.4, 5.8, 1.4, '34324C')
    k.at(0, 13.3, 0, 10.6, 1.2, 1.4, '34324C')
    k.at(0, 10.2, 0, 7.4, 5.0, 0.4, 'FFF0B0', glow=True)


# The places are drawn in places_almost.py. Whoever lived here kept a lamp lit and a diary.
import places_almost  # noqa: E402

places_almost.draw(c)
