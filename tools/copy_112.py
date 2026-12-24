"""Copy 112, The Doors: a golden hour that never ends over fields of doors. Door green and worn red, iron hinges, verdigris knobs and the pale gold of light under a door."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('112')
c.world(sky=0xF1C98E, fog=0xF2D9AE, clouds=0xFFF1DC, cloud_height=300, fog_end=330, sun_at=74, daylight=0.9, stars=0.0, sunlight=0xFFD9A0, light=0x40342C,
        music='minecraft:music.game', particle='white_ash', chance=0.002)
c.biome('door_orchard', grass=0x9BC259, foliage=0x7FAE3E, water=0x5FA8B0, sky=0xF2D09A, fog=0xF6E4C0, particle='cherry_leaves', chance=0.004, temp=0.8)
c.biome('stacked_hills', grass=0xC8B24E, foliage=0xB09A3C, water=0x7A8E8A, sky=0xF0BE86, fog=0xF2D2A6, particle='white_ash', chance=0.004, temp=0.9)
c.biome('hatch_flats', grass=0x6FA89A, foliage=0x5C9484, water=0x58988E, sky=0xE8C8A0, fog=0xEED8B8, particle='smoke', chance=0.003, temp=0.7)
c.biome('frame_country', grass=0xA79ACB, foliage=0x9488B8, water=0x6A86B0, sky=0xE6B88E, fog=0xEBCBA8, fog_end=240, particle='end_rod', chance=0.003, temp=0.6)

c.ground('doormat_turf', 'weave', 0x6E9A44, accent=0x8FB85C, second=0x4C6E2E)
c.ground('jamb_timber', 'planks', 0x8C6B4A, accent=0x4A3622, second=0xB08C62)
c.ground('sill_stone', 'tile', 0xC9C0AE, accent=0x8E8574, second=0xE4DCCB)
c.ground('hatch_plate', 'plate', 0x5E6B66, accent=0x2F3835, second=0x8A9A92)
c.ore('hingeiron', 0x8A97A8, 'hook', 'twins', 'ingot', host='sill_stone')
c.ore('knobbrass', 0x5FAE8E, 'bead', 'beads', 'cube', host='hatch_plate')
c.ore('thresholdstone', 0xE6DCC2, 'vein', 'crust', 'plate', host='sill_stone')
c.ore('keylight', 0xFFE6A8, 'eye', 'shards', 'rod', host='hatch_plate')
c.icon('doorman_latch', 0x8A97A8, ['', '', '.....2222', '....211123', '....211123', '.....2223', '......2k', '..2222222222', '.21111111123', '.23333333344', '..444444444', '.2k........2k',
                                   '2k3k.......2k', '.2k3.......2113', '..33........33'], k=0x2A2622)
c.food('porch_tea', 'kettle', 0xD8C4A0, a=0xE8D8B8, b=0x9A7A52, c=0x5A4632)
c.food('pantry_cake', 'cake', 0xE8D4A0, a=0xFFF4DC, b=0xC0603A, c=0x7A4A2A)

paint = c.mat('c112_paint', 'enamel', 0x3F8A78)
panel = c.mat('c112_panel', 'enamel', 0x2C6B5C)
red = c.mat('c112_red', 'enamel', 0xA84A3A)
iron = c.mat('c112_iron', 'metal', 0x6A7682)
cream = c.mat('c112_cream', 'enamel', 0xE8DFC8)
verdi = c.mat('c112_verdi', 'metal', 0x5FAE8E)
rubber = c.mat('c112_rubber', 'satin', 0x2E2A28)
light = c.mat('c112_light', 'energy', 0xFFE6A8)
glassm = c.mat('c112_glass', 'crystal', 0xF4E2B0)


@model('skeleton_key', grip=(8, 1), motion='greatsword')
def skeleton_key(m):
    """A key as long as an arm. The bow is a trefoil, the shaft is plain and the bit at the tip has three teeth with the gaps cut clean."""
    m.ring(8, 5.2, 2.2, 1.0, 1.6, iron, segs=10)
    m.ring(5.4, 2.0, 2.0, 1.0, 1.6, iron, segs=10)
    m.ring(10.6, 2.0, 2.0, 1.0, 1.6, iron, segs=10)
    m.box(6.4, 5.6, 6.8, 9.6, 7.6, 9.2, iron)
    m.box(7.1, 7.6, 7.1, 8.9, 22, 8.9, 'steel')
    m.box(6.3, 9.4, 6.9, 9.7, 10.6, 9.1, verdi)
    m.box(6.3, 14.4, 6.9, 9.7, 15.6, 9.1, verdi)
    for y0, y1 in ((16, 18), (19.6, 21.6), (23.2, 25.2)):
        m.box(8.9, y0, 7.1, 12.6, y1, 8.9, 'steel')
    m.box(7.1, 22, 7.1, 9.0, 25.2, 8.9, 'steel')
    m.cone(8, 25.2, 30, 1.0, 0.25, 'steel', steps=3)
    m.box(7.7, 10.6, 6.6, 8.3, 14, 7.0, light, glow=True)


@model('peephole_lance', grip=(8, 6), motion='polearm')
def peephole_lance(m):
    """A long pole with a door viewer for a head: a barrel with a round lens in the front of it and a steel point past that."""
    m.box(7, -14, 7, 9, 18, 9, 'wood_dark_oak')
    for y in (-10, 0, 10, 16):
        m.box(6.6, y, 6.6, 9.4, y + 1, 9.4, iron)
    m.box(6.8, -4, 6.8, 9.2, 3, 9.2, rubber)
    m.cone(8, 18, 23.6, 2.8, 2.8, verdi, steps=1, facets=12)
    m.cone(8, 18.6, 23, 2.2, 2.2, iron, steps=1, facets=12)
    m.box(6.2, 19.2, 5.2, 9.8, 22.4, 6.0, light, glow=True)
    m.box(6.8, 19.8, 4.8, 9.2, 21.8, 5.3, glassm)
    m.cone(8, 23.6, 31.4, 1.4, 0.2, 'steel', steps=4)
    m.box(4.4, 18.6, 7.2, 6, 22.4, 8.8, iron)
    m.box(10, 18.6, 7.2, 11.6, 22.4, 8.8, iron)


bow('letterbox_bow', verdi, paint, iron, accent=cream, glow=light, length=36, style='recurve', string='white_wool')


@model('door_ram', grip=(8, 0), motion='hammer')
def door_ram(m):
    """A ram head on a short haft: an oak log with an iron cap and two rope loops, laid across the top like a hammer."""
    haft(m, -8, 14, 1.8, 'wood_dark_oak', rubber, [(-7, -5), (8, 10)], cap=iron)
    m.box(1.0, 14.2, 5.8, 13.4, 19.8, 10.2, 'wood_spruce')
    m.box(1.4, 18.2, 6.2, 13.0, 19.2, 9.8, 'wood_oak')
    for x in (3.6, 9.8):
        m.box(x, 13.8, 5.4, x + 1.2, 20.2, 10.6, cream)
    m.box(12.8, 13.6, 5.2, 15.6, 20.4, 10.8, iron)
    m.box(15.6, 15.2, 6.4, 17.6, 18.8, 9.6, iron)
    m.box(16.6, 16.2, 7.2, 18, 17.8, 8.8, verdi)
    m.box(0.2, 14.8, 6.6, 1.4, 19.2, 9.4, iron)
    m.box(7.6, 20.2, 7.4, 8.8, 22.4, 8.6, iron)


@model('fanlight_staff', grip=(8, 2), motion='staff')
def fanlight_staff(m):
    """A pole with a fanlight on top: a half circle of glass in a frame, every spoke picked out in iron and a bar of light across the base."""
    haft(m, -10, 20, 1.5, 'wood_dark_oak', rubber, [(-9, -7), (4, 5)])
    m.box(-0.2, 19.8, 7.2, 16.2, 21.2, 8.8, iron)
    m.arc(8, 21, 8.0, 8, 172, 1.0, 1.4, iron)
    m.arc(8, 21, 5.4, 12, 168, 2.8, 0.8, glassm)
    m.arc(8, 21, 2.7, 16, 164, 2.4, 0.8, glassm)
    for ang in (30, 60, 90, 120, 150):
        m.bar(8, 21, 8 + math.cos(math.radians(ang)) * 7.6, 21 + math.sin(math.radians(ang)) * 7.6, 0.6, 0.9, iron)
    m.box(7.2, 21.2, 7.4, 8.8, 23.4, 8.6, light, glow=True)
    m.box(2, 21.2, 7.6, 3.2, 21.8, 8.4, light, glow=True)
    m.box(12.8, 21.2, 7.6, 14, 21.8, 8.4, light, glow=True)


pickaxe('jemmy_pick', iron, 'wood_dark_oak', verdi, accent=cream, length=22, style='curved')
toolaxe('panel_axe', iron, 'wood_spruce', verdi, accent=cream, length=21, style='broad')
shovel('threshold_spade', cream, 'wood_dark_oak', iron, length=24, style='square')
hoe('mat_rake', iron, 'wood_birch', verdi, length=24, style='hoe')
fishing_rod('bell_pull_rod', 'wood_bamboo', cream, verdi, accent=light, length=36, style='reel')


@model('safety_chain', kind='block')
def safety_chain(m):
    """A door chain: a strip of door edge with a track on it, a strip of frame with a stud, and the chain hanging slack between them."""
    m.box(12.6, 1, 4.6, 15.2, 15, 9.4, 'wood_dark_oak')
    m.box(0.8, 1, 4.6, 3.4, 15, 9.4, 'wood_spruce')
    m.box(7.6, 11.2, 4.0, 12.6, 12.8, 8.6, iron)
    m.box(8.2, 11.7, 3.6, 12, 12.3, 4.2, 'steel')
    m.box(10.6, 11.2, 3.6, 11.8, 12.8, 9, verdi)
    m.box(3.4, 11.2, 5.6, 5.4, 12.8, 7.4, verdi)
    m.cone(4.4, 12.8, 14.6, 1.2, 0.5, verdi, steps=2, facets=8)
    for i in range(9):
        t = i / 8
        x = 4.6 + t * 6.2
        y = 10.6 - 6.4 * math.sin(math.pi * t)
        if i % 2:
            m.box(x - 0.7, y - 1.3, 5.4, x + 0.7, y + 1.3, 7.6, iron)
        else:
            m.box(x - 1.3, y - 0.7, 4.8, x + 1.3, y + 0.7, 8.2, 'steel')
    m.box(7.0, 2.4, 5.0, 9.6, 3.6, 8.0, light, glow=True)


@model('rubber_wedge', kind='block')
def rubber_wedge(m):
    """A door wedge: black rubber in a long taper with ridges across its back and a pale worn edge where it takes the weight."""
    for i in range(7):
        m.box(2, 1 + i * 1.3, 4.6, 14 - i * 1.8, 2.3 + i * 1.3, 11.4, rubber)
    for i in range(1, 6):
        m.box(2 + i * 1.5, 1.2 + i * 0.1, 4.2, 2.4 + i * 1.5, 2.6 + (6 - i) * 0.3 + i * 0.1, 4.8, cream)
    m.box(2, 0.6, 4.4, 14.4, 1.2, 11.6, cream)


@model('home_key', kind='block')
def home_key(m):
    """The front door key: a round bow with a hole, a short shaft and two teeth, and a loop of tape round the bow with a light in it."""
    m.ring(8, 11.4, 3.3, 1.5, 1.8, 'steel', segs=14)
    m.box(7, 1.8, 7.1, 9, 8.2, 8.9, 'steel')
    m.box(9, 2.2, 7.1, 11.8, 3.8, 8.9, 'steel')
    m.box(9, 4.8, 7.1, 11, 6.2, 8.9, 'steel')
    m.box(6.4, 7.8, 6.8, 9.6, 8.8, 9.2, verdi)
    m.box(7.5, 10.6, 6.9, 8.5, 12.4, 7.2, light, glow=True)
    m.box(6.6, 7.2, 5.9, 9.4, 8.0, 6.4, cream)


@model('doorframe_helmet', kind='worn', gui=ICON_VIEW)
def doorframe_helmet(m):
    """The head is a painted door. A door viewer for the eye, a letterbox for a mouth and over the crown a fanlight, stood up in its frame."""
    m.box(0.8, 2.6, 0.8, 15.2, 12.4, 15.2, paint)
    m.box(0.5, 10.8, 0.5, 15.5, 12.0, 15.5, 'wood_dark_oak')
    m.box(2.2, 3.6, 0.4, 7.2, 9.4, 0.9, panel)
    m.box(8.8, 3.6, 0.4, 13.8, 9.4, 0.9, panel)
    m.box(6.4, 6.0, 0.1, 9.6, 9.2, 0.6, iron)
    m.box(7.1, 6.7, -0.1, 8.9, 8.5, 0.3, light, glow=True)
    m.box(4.0, 4.0, 0.2, 12.0, 5.4, 0.8, iron)
    m.box(4.5, 4.4, 0.0, 11.5, 4.9, 0.4, rubber)
    m.box(0.4, 5.2, 4.6, 0.9, 7.8, 7.4, verdi)
    m.box(15.1, 5.2, 4.6, 15.6, 7.8, 7.4, verdi)
    m.box(1.0, 12.0, 6.4, 15.0, 13.2, 9.6, 'wood_dark_oak')
    m.arc(8, 13.2, 6.8, 6, 174, 0.9, 1.6, iron)
    m.arc(8, 13.2, 4.6, 10, 170, 2.2, 1.0, light, glow=True)
    m.arc(8, 13.2, 2.4, 14, 166, 2.0, 1.0, light, glow=True)
    for ang in (35, 65, 90, 115, 145):
        m.bar(8, 13.2, 8 + math.cos(math.radians(ang)) * 6.4, 13.2 + math.sin(math.radians(ang)) * 6.4, 0.5, 1.2, iron)
    m.box(7.2, 13.2, 7.2, 8.8, 14.6, 8.8, light, glow=True)


@model('doorframe_chestplate', kind='worn', gui=ICON_VIEW)
def doorframe_chestplate(m):
    """A door leaf on the left arm like a shield, hinged down its outer edge and with a knob. The chest is a four panel door with the keyhole lit.
    A door frame stands behind the shoulders and a verdigris knob caps the right one."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, paint)
    m.box(3.8, 2.4, 5.2, 12.2, 3.9, 10.8, 'wood_dark_oak')
    for x0, x1 in ((4.6, 7.6), (8.4, 11.4)):
        m.box(x0, 4.4, 5.0, x1, 7.4, 5.5, panel)
        m.box(x0, 8.4, 5.0, x1, 11.8, 5.5, panel)
    m.box(7.3, 7.0, 4.7, 8.7, 8.4, 5.2, rubber)
    m.box(7.6, 7.2, 4.5, 8.4, 8.0, 4.9, light, glow=True)
    m.box(11.8, 9.6, 4.8, 15, 14, 11.2, paint)
    m.box(11.6, 9.2, 4.6, 15.2, 10.4, 11.4, 'wood_dark_oak')
    m.cone(13.4, 14, 17.4, 1.5, 1.0, verdi, steps=3)
    m.box(1, 12.6, 4.8, 4.2, 14, 11.2, 'wood_dark_oak')
    m.box(-5.0, -2.0, 2.6, 3.0, 17.0, 4.2, paint)
    m.box(-4.4, -1.4, 2.2, 2.4, 3.0, 2.8, panel)
    m.box(-4.4, 4.0, 2.2, 2.4, 9.4, 2.8, panel)
    m.box(-4.4, 10.4, 2.2, 2.4, 16.4, 2.8, panel)
    m.box(-5.6, 1.0, 2.8, -4.6, 3.6, 4.4, iron)
    m.box(-5.6, 12.0, 2.8, -4.6, 14.6, 4.4, iron)
    m.cone(1.6, 7.2, 8.4, 0.8, 0.5, verdi, steps=1, facets=4)
    m.box(1.0, 6.4, 1.2, 2.2, 8.6, 2.6, verdi)
    m.box(-5.0, -2.0, 4.2, 3.0, -1.2, 5.0, 'wood_dark_oak')
    m.box(5, 9, 10.6, 11, 10.4, 12, iron)
    m.box(5, 4, 10.6, 11, 5.4, 12, iron)
    m.box(4.2, 2.8, 12, 5.4, 15, 13.4, 'wood_dark_oak')
    m.box(10.6, 2.8, 12, 11.8, 15, 13.4, 'wood_dark_oak')
    m.box(4.2, 15, 12, 11.8, 16.4, 13.4, 'wood_dark_oak')


icons('doorframe', pieces=('leggings', 'boots'), main=paint, trim=iron, dark=rubber, accent=cream, lit=light, legs='full', boots='tall')


@armor('doorframe')
def doorframe(s):
    """A painted door worn whole: a fanlight over a door helm, a four panel front with the keyhole lit, slatted legs with a kick plate and a mat
    for each boot. The left arm carries the door leaf and a frame stands up behind the shoulders, two posts and a lintel."""
    s.ramp('paint', ['9ADBC4', '5FB59C', '3F8A78', '235A4C'], 'PpqQ')
    s.ramp('wood', ['D8C09A', 'A98A60', '7A5E3C', '4A3622'], 'WwoO')
    s.ramp('iron', ['B6C0CA', '84909C', '566470', '2A343C'], 'IiyY')
    s.ramp('verdi', ['BFEFD8', '7FCBAA', '4F9C80', '2C6454'], 'VvuU')
    s.dot('L', 0xFFE9B0)
    s.dot('K', 0x14110F)
    s.dot('C', 0xE8DFC8)

    h = s.head
    h.shade('paint')
    h.map('f', ['WwwwwwwO', 'PpPPPPpq', 'PpIiiIpq', 'PpiLLiPq', 'PpIiiIpq', 'PpPPPPpq', 'IyKKKKyI', 'qQQQQQQQ'])
    h.map('r', ['WwwwwwwO', 'PpPPPPpq', 'PpqqPqpq', 'PVuPPqpq', 'PpqqPqpq', 'PpPPPPpq', 'PqqqqqqQ', 'qQQQQQQQ'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['WwwwwwwO', 'PpPPPPpq', 'PqqPPqqp', 'PqpPPpqp', 'PqqPPqqp', 'PpPPPPpq', 'PqqqqqqQ', 'qQQQQQQQ'])
    h.map('t', ['WwwwwwwO'] + ['PpqPPqpq'] * 6 + ['OoooooOO'])
    s.hat.map('f', ['WLwLLwLO', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['WwwwwwwO', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['WwwwwwwO', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['WwwwwwwO', 'WwwwwwwO', 'WwwwwwwO', 'WwwwwwwO', 'WwwwwwwO', 'WwwwwwwO', 'WwwwwwwO', 'WwwwwwwO'])

    b = s.body
    b.shade('paint')
    panels = ['PQQPPQQP', 'PqpPPpqP', 'PqpPPpqP', 'PQQPPQQP']
    b.map('f', ['WwwwwwwO'] + panels + ['WwwKKwwO', 'WwwLKwwO'] + panels + ['WwwwwwwO'])
    b.map('b', ['WwwwwwwO', 'PqpPPqpP', 'IIiiyyYY', 'IIiiyyYY', 'PqpPPqpP', 'PqpPPqpP', 'PqpPPqpP', 'PqpPPqpP', 'IIiiyyYY', 'IIiiyyYY', 'PqpPPqpP', 'WwwwwwwO'])
    for face in 'rl':
        b.map(face, ['WwwO', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'WwwO'])
    b.map('t', ['WwwwwwwO', 'PpqPPqpP', 'PpqPPqpP', 'OoooooOO'])
    a = s.arm
    a.shade('paint')
    for face in 'frbl':
        a.map(face, ['WwwO', 'PqpP', 'IiyY', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'IiyY', 'PqpP', 'OooO'])
    a.map('f', ['WwwO', 'PQQP', 'IiyY', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'PqpP', 'IiyY', 'PQQP', 'OooO'])
    a.map('t', ['WwwO', 'VvuU', 'VvuU', 'OooO'])
    w = s.waist
    w.shade('paint')
    for face in 'fb':
        w.map(face, ['WwwwwwwO', 'IiyyiyiY', 'IiyLLyiY', 'PqpPPqpP', 'PqpPPqpP', 'WwwwwwwO'], y=6)
    w.map('r', ['WwwO', 'IiyY', 'IiyY', 'PqpP', 'PqpP', 'WwwO'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('paint')
    for face in 'frbl':
        g.map(face, ['WwwO'] + ['PqpP'] * 8 + ['IiyY', 'IiyY', 'YyyY'])
    g.map('f', ['WwwO', 'PQQP'] + ['PqpP'] * 6 + ['PQQP', 'IiyY', 'IiyY', 'YyyY'])
    f = s.foot
    f.shade('wood')
    for face in 'frbl':
        f.map(face, ['WwwO', 'wowo', 'owow', 'wowo', 'OooO', 'OOOO'], y=6)
    f.map('f', ['WwwO', 'wowo', 'owow', 'VvuU', 'OooO', 'OOOO'], y=6)
    f.map('u', ['OOOO', 'OwwO', 'OwwO', 'OOOO'])

    # The frame behind: two posts and a lintel, each wing a frame of its own so the two together are the frame of a double door.
    copykit.armor_tool.WING_SHAPES['frame'] = ['##########'] * 3 + ['##......##'] * 17
    wings(s, 'wood', 'frame', lining='wood', edge='iron')
    k = s.wing
    for y in (4, 5, 14, 15):
        for x in (0, 1):
            k.put('b', x, y, 'I' if y % 2 else 'i')
    for y in range(3, 20):
        k.put('b', 8, y, 'o')
    for x in range(0, 10):
        k.put('b', x, 2, 'o')
    for x in (3, 4, 5, 6):
        k.put('b', x, 0, 'L' if x % 2 else 'C')


# Who is still in here.

@humanoid('doors_lodger')
def lodger(s):
    """A tenant who never left: a dressing gown gone grey, a flat cap and a door leaf held against one side like a shield."""
    s.ramp('gown', ['9A8478', '74605A', '4E3E3A', '2C2222'], 'GgmM')
    s.ramp('skin', ['D0C8B8', 'A8A090', '807868'], 'Hhj')
    s.ramp('paint', ['7DCDB4', '4F9E86', '2F6E5E', '1C4438'], 'PpqQ')
    s.cover('gown')
    s.body.vline('f', 3, 0, 12, 'M').vline('f', 4, 0, 12, 'M').rect('f', 0, 5, 8, 6, 'm')
    s.arm.shade('gown', tone=1)
    s.leg.shade('gown', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'M').rect('f', 5, 3, 7, 4, 'M').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, 4.4, 0, 9.0, 1.4, 9.0, '4E3E3A')
    k.at(0, 4.4, 2.6, 9.0, 0.8, 5.0, '2C2222')
    k.at(-8.4, -5.6, 1.2, 1.4, 15, 8.4, '2F6E5E')
    k.at(-8.9, -5.6, 1.2, 0.5, 12.4, 6.4, '1C4438')
    k.at(-8.4, -9.6, 1.0, 1.8, 1.6, 1.6, '5FAE8E')
    k.at(-9.2, -3.0, 4.6, 1.2, 1.4, 1.2, '84909C')
    k.at(-9.2, -12.0, 4.6, 1.2, 1.4, 1.2, '84909C')


@humanoid('doors_caller')
def caller(s):
    """Somebody who calls at doors: a thin coat, a bowler and a door knocker hung round the neck on a chain, as big as the head."""
    s.ramp('coat', ['A89E96', '7C726C', '564E4A', '322C2A'], 'CcdD')
    s.ramp('bone', ['F0EBDF', 'D2CCBC', 'A8A290'], 'BbN')
    s.ramp('verdi', ['BFEFD8', '7FCBAA', '4F9C80', '2C6454'], 'VvuU')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').rect('f', 0, 8, 8, 9, 'd')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('bone')
    s.head.rect('f', 1, 3, 3, 5, 'D').rect('f', 5, 3, 7, 5, 'D').rect('f', 3, 6, 5, 7, 'N')
    k = s.kit
    k.at(0, 4.2, 0, 8.8, 3.4, 8.8, '322C2A')
    k.at(0, 2.7, 0, 11.4, 0.8, 11.4, '322C2A')
    k.at(0, -5.6, 3.4, 1.0, 5.0, 0.6, '84909C')
    k.at(0, -9.4, 3.6, 5.6, 5.6, 0.8, '5FAE8E')
    k.at(0, -9.4, 4.1, 3.0, 3.0, 0.6, '2C6454')
    k.at(0, -13.0, 3.8, 3.4, 1.6, 1.4, '7FCBAA')
    k.at(0, -9.4, 4.5, 0.9, 0.9, 0.5, 'FFE9B0', glow=True)


@humanoid('doors_steward')
def steward(s):
    """The one who stayed on the step: a long black tailcoat, white gloves and a door for a head, panelled and shut, with a letterbox where the mouth was."""
    s.ramp('coat', ['6E6A72', '4A464E', '2E2A32', '1A171C'], 'CcdD')
    s.ramp('shirt', ['FFFFFF', 'E4E0D8', 'B8B2A6'], 'SsZ')
    s.ramp('paint', ['9ADBC4', '5FB59C', '3F8A78', '235A4C'], 'PpqQ')
    s.cover('coat')
    s.body.rect('f', 2, 0, 6, 5, 'S').vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CcdC', 'CcdC', 'cdcd', 'cdcd', 'cdcd', 'cdcd', 'cdcd', 'cdcd', 'cdcd', 'cdcd', 'SSSS', 'ssss'])
    s.leg.shade('coat', tone=2)
    s.head.shade('paint')
    s.head.rect('f', 0, 0, 8, 8, 'p')
    k = s.kit
    k.at(0, 0.2, 3.6, 8.8, 11.0, 1.6, '4C9E86')
    for x in (-2.0, 2.0):
        k.at(x, 2.8, 4.9, 3.2, 3.8, 1.0, '2A6454')
        k.at(x, -2.6, 4.9, 3.2, 3.8, 1.0, '2A6454')
    k.at(0, 0.6, 5.3, 2.0, 2.0, 0.8, '84909C')
    k.at(0, 0.6, 5.8, 0.9, 0.9, 0.6, 'FFE9B0', glow=True)
    k.at(0, -5.0, 5.1, 5.0, 1.0, 1.2, '1A2024')
    k.at(3.4, -0.6, 5.3, 1.1, 1.1, 1.1, '5FAE8E')
    k.at(0, 6.4, 3.6, 10.4, 1.2, 2.4, '4A3622')
    for i, (w, y) in enumerate(((7.4, 7.5), (5.2, 8.4), (3.0, 9.2))):
        k.at(0, y, 3.6, w, 0.9, 1.6, 'FFE9B0', glow=True)


# The ones that are drawn anew. places_doors.py has them.

import places_doors  # noqa: E402

places_doors.draw(c)
