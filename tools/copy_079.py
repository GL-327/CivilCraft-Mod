"""Copy 79, Rust Sea: a dusk that never ends over iron flakes. Rust red and oxblood, the grey of bare steel and one red lamp that is still on."""

import math
import random

from copykit import *  # noqa: F401,F403

c = Copy('79')
c.world(sky=0x5A2E22, fog=0x7A4430, clouds=0x9A5A3C, cloud_height=300, fog_end=260, sun_at=84, daylight=0.72, stars=0.0, sunlight=0xFFB27A, light=0x2A1610,
        music='minecraft:music.game', particle='ash', chance=0.003)
c.biome('flake_dunes', grass=0x9A5030, water=0x6A3A2A, sky=0x6A3626, fog=0x8A5036, particle='ash', chance=0.006, temp=1.2)
c.biome('hull_fields', grass=0x7A4A38, water=0x5A3428, sky=0x56302A, fog=0x744434, particle='crimson_spore', chance=0.006, temp=1.0)
c.biome('plate_mesas', grass=0x8A5A3C, water=0x6A4A34, sky=0x683C2A, fog=0x88543A, particle='ash', chance=0.004, temp=1.1)
c.biome('the_drain', grass=0x6A3A2C, water=0x4A2A22, sky=0x4A2820, fog=0x683A2C, fog_end=140, particle='smoke', chance=0.004, temp=0.9)

c.ground('flake_sand', 'sand', 0x8A4A2C, accent=0xC4743C)
c.ground('rust_scale', 'scales', 0x7A3A24, accent=0xB46230)
c.ground('hull_plate', 'plate', 0x6A4A46, accent=0xA2594A, second=0x34262A)
c.ground('thin_plate', 'crackle', 0xA8643A, accent=0x3E2216)
c.ore('walkersteel', 0x9DB0BA, 'bar', 'block', 'ingot', host='rust_scale')
c.ore('oxblood', 0x8C1C20, 'vein', 'crust', 'gem', host='hull_plate')
c.ore('boltcore', 0xF0A838, 'cube', 'beads', 'disc', host='hull_plate')
c.ore('flake', 0xF4C8A8, 'flake', 'flakes', 'shard', host='flake_sand')
c.icon('walker_lamp', 0xE0402C, ['', '', '.....kkkkkk', '....k112233k', '...k11122334k', '...k11222334k', '...k12223344k', '...k22233444k', '...k22334444k', '....k334444k',
                                  '....kkkkkkkk', '...ksksksksk', '....kkmmmkk', '......kmk'], k=0x30343A, s=0x8A949C, m=0x555B62)
c.food('tinned_ration', 'jar', 0xB8A47C, a=0xC9442E, b=0xE8D8A0, c=0x6A6A70)
c.food('boiler_tea', 'kettle', 0x7C7C84, a=0x9A5A34, b=0xC09060, c=0x4A2A1A)

steel = c.mat('c79_steel', 'metal', 0x8C9AA2, pits=3)
rustm = c.mat('c79_rust', 'metal', 0x8A4A2C, pits=8)
hullm = c.mat('c79_hull', 'metal', 0x6E4A44, rivets=True)
darkm = c.mat('c79_dark', 'metal', 0x2A2A30)
brass = c.mat('c79_brass', 'metal', 0xB8883C)
oxm = c.mat('c79_ox', 'enamel', 0x7A1C1C)
leather = c.mat('c79_leather', 'leather', 0x4A3224)
lampg = c.mat('c79_lamp', 'energy', 0xFF3A2A)


@model('walker_cleaver', grip=(8, 1), motion='greatsword')
def walker_cleaver(m):
    """A slab cut off a thigh plate: square at the end, one edge ground and the rest left as it came, with the rivet holes still in it."""
    haft(m, -6, 4, 1.9, leather, brass, [(-5, -3), (0, 2)], cap=hullm)
    m.box(4.4, 4, 6.5, 11.6, 5.6, 9.5, darkm)
    m.slab(5.2, 5.6, 11.0, 27, 1.6, hullm)
    m.slab(11.0, 8, 12.1, 26, 1.0, steel)
    m.slab(4.6, 5.6, 5.3, 25, 1.2, rustm)
    m.slab(5.2, 27, 9.4, 29.4, 1.4, hullm)
    m.slab(4.8, 25, 5.6, 28.4, 1.0, rustm)
    for y in (8, 13, 18, 23):
        m.box(7.2, y, 7.1, 8.4, y + 1.1, 8.9, darkm)
        m.box(7.5, y + 0.2, 6.9, 8.1, y + 0.8, 9.1, steel)
    m.box(9.2, 6, 7.3, 9.9, 24, 8.7, lampg, glow=True)


@model('spotting_lance', grip=(8, 6), motion='polearm')
def spotting_lance(m):
    """A rod with a bracket at the top and a lens in it, for telling the big guns where to look, and a cap at the heel."""
    m.box(7.2, -12, 7.2, 8.8, 25, 8.8, 'wood_dark_oak')
    for y in (-8, 0, 8, 16):
        m.box(6.8, y, 6.8, 9.2, y + 1, 9.2, steel)
    m.box(6.6, -13.4, 6.6, 9.4, -11.6, 9.4, hullm)
    m.box(5.4, 25, 6.4, 10.6, 26.4, 9.6, darkm)
    m.box(5.4, 26.4, 6.4, 6.4, 31, 9.6, steel)
    m.box(9.6, 26.4, 6.4, 10.6, 31, 9.6, steel)
    m.box(5.4, 31, 6.4, 10.6, 32, 9.6, steel)
    m.box(6.6, 26.6, 6.6, 9.4, 30.4, 9.4, oxm)
    m.box(7.2, 27.4, 5.8, 8.8, 29.6, 6.6, lampg, glow=True)
    m.box(7.6, 8, 6.7, 8.4, 22, 7.2, lampg, glow=True)


bow('rivet_bow', hullm, 'wood_dark_oak', darkm, accent=steel, glow=lampg, length=34, style='recurve', string='white_wool')


@model('piston_maul', grip=(8, 0), motion='hammer')
def piston_maul(m):
    """A piston with its rod out: the cylinder is the head and the bright rod is what swings, with a flange where it was bolted."""
    haft(m, -8, 13, 1.8, 'wood_dark_oak', steel, [(-7, -5), (8, 10)], cap=hullm)
    m.box(4.2, 13, 5, 11.8, 14.6, 11, darkm)
    m.cone(8, 14.6, 25, 4.2, 4.2, hullm, steps=4, facets=8)
    for y in (16, 20, 24):
        m.cone(8, y, y + 1.2, 4.9, 4.9, steel, steps=1, facets=8)
    m.box(7, 25, 7, 9, 29, 9, steel)
    m.box(3.6, 29, 4.6, 12.4, 31.4, 11.4, rustm)
    m.box(5, 26, 4.2, 11, 28, 4.8, darkm)
    m.box(7.5, 15, 3.8, 8.5, 24, 4.4, lampg, glow=True)
    m.box(12.2, 16, 6.8, 13.6, 24, 9.2, steel)


@model('oxidiser', grip=(8, 2), motion='staff')
def oxidiser(m):
    """A staff with a cage at the top holding a lump of oxblood, flakes drifting off it and a gauge on the haft."""
    haft(m, -10, 14, 1.5, 'wood_dark_oak', steel, [(-9, -7), (4, 5)])
    m.box(5.2, 14, 5.2, 10.8, 15.2, 10.8, darkm)
    for x, z in ((5.2, 5.2), (9.8, 5.2), (5.2, 9.8), (9.8, 9.8)):
        m.box(x, 15.2, z, x + 1, 27, z + 1, steel)
    m.box(5.2, 27, 5.2, 10.8, 28.2, 10.8, darkm)
    m.crystal(8, 15.5, 26.5, 2.6, oxm, tip=0.25, facets=6)
    m.box(7.4, 18, 7.4, 8.6, 24, 8.6, lampg, glow=True)
    for x, y, z in ((3.4, 22, 7), (12.2, 24, 8), (2.4, 29, 9), (12.6, 19, 6.4)):
        m.box(x, y, z, x + 1.1, y + 0.5, z + 1.1, rustm)
    m.cone(8, 4, 8.4, 1.8, 1.8, brass, steps=1, facets=8)
    m.box(7.5, 5.2, 9.3, 8.5, 7, 10, lampg, glow=True)


pickaxe('prybar_pick', hullm, 'wood_dark_oak', steel, accent=rustm, length=22, style='mattock')
toolaxe('torch_axe', steel, 'wood_dark_oak', darkm, accent=rustm, glow=lampg, length=21, style='felling')
shovel('flake_scoop', rustm, 'wood_dark_oak', steel, length=24, style='square')
hoe('sift_rake', steel, 'wood_dark_oak', darkm, length=24, style='sickle')
fishing_rod('cable_rod', 'wood_dark_oak', darkm, steel, accent=lampg, length=36, style='plain')


@model('cockpit_tag', kind='block')
def cockpit_tag(m):
    m.box(4.4, 2, 7.4, 11.6, 3.2, 8.6, hullm)
    m.box(5.2, 3.2, 7.4, 10.8, 7.4, 8.6, hullm)
    m.box(6.8, 4.8, 7.2, 9.2, 6.6, 8.8, 'steel')
    m.ring(8, 10.2, 2.2, 0.7, 0.8, darkm, segs=10)
    m.box(7.4, 7.4, 7.6, 8.6, 8.2, 8.4, darkm)
    m.box(5.8, 3.4, 8.6, 7.4, 3.9, 9, rustm)


@model('spare_lamp', kind='block')
def spare_lamp(m):
    m.box(5.4, 1, 5.4, 10.6, 2.4, 10.6, darkm)
    m.box(6.4, 2.4, 6.4, 9.6, 4.4, 9.6, steel)
    m.cone(8, 4.4, 10.4, 2.8, 2.2, oxm, steps=3, facets=8)
    m.cone(8, 10.4, 12, 2.2, 0.6, oxm, steps=2, facets=8)
    m.box(7.2, 5, 7.2, 8.8, 10, 8.8, lampg, glow=True)
    m.box(7.6, 0.2, 3.4, 8.4, 1.6, 5.4, steel)


@model('stuck_valve', kind='block')
def stuck_valve(m):
    m.box(2, 3, 6.4, 14, 6, 9.6, hullm)
    m.box(1, 2.4, 6, 3, 6.6, 10, darkm)
    m.box(13, 2.4, 6, 15, 6.6, 10, darkm)
    m.box(6.6, 6, 6.6, 9.4, 9.6, 9.4, steel)
    m.ring(8, 10.4, 4.6, 0.8, 0.8, rustm, segs=12, zc=8, plane='xz')
    m.box(3.4, 10, 7.6, 12.6, 10.8, 8.4, rustm)
    m.box(7.6, 10, 3.4, 8.4, 10.8, 12.6, rustm)
    m.box(7.2, 9.6, 7.2, 8.8, 11.6, 8.8, lampg, glow=True)


@model('walker_frame_helmet', kind='worn', gui=ICON_VIEW)
def walker_frame_helmet(m):
    """A cockpit hood: a deep brow over one wide lamp, a dome behind it and two short exhaust stacks standing up either side."""
    m.box(0.6, 2.4, 0.6, 15.4, 12.2, 15.4, hullm)
    m.box(0.2, 9.6, 0.2, 15.8, 12.8, 15.8, rustm)
    m.cone(8, 12.4, 16.4, 7.2, 4.6, hullm, steps=3, facets=8)
    m.box(1.4, 6.0, -0.9, 14.6, 10.0, 0.7, darkm)
    m.box(3.0, 6.6, -1.3, 13.0, 9.4, -0.4, lampg, glow=True)
    m.box(0.6, 1.8, -0.3, 15.4, 4.4, 1.2, steel)
    for x in (2.2, 11.4):
        m.box(x, 12, 9, x + 2.4, 20.4, 11.4, steel)
        m.box(x - 0.3, 20.4, 8.7, x + 2.7, 21.4, 11.7, darkm)
    m.box(0.2, 4.2, 3, 1.4, 9.4, 12.4, rustm)
    m.box(14.6, 4.2, 3, 15.8, 9.4, 12.4, rustm)


@model('walker_frame_chestplate', kind='worn', gui=ICON_VIEW)
def walker_frame_chestplate(m):
    """A cage over the chest with the engine on the back, a hip joint at each shoulder as thick as the arm and a stack that clears the head."""
    m.box(3.6, 2.4, 5.0, 12.4, 13.4, 5.8, steel)
    for x in (4.6, 7.0, 9.4, 11.0):
        m.box(x, 2.4, 3.6, x + 0.9, 13.4, 5.4, hullm)
    for y in (3.6, 8.0, 12.2):
        m.box(3.4, y, 3.4, 12.6, y + 1.2, 5.6, rustm)
    m.box(4, 2.6, 10.4, 12, 13.2, 15.6, darkm)
    m.box(4.4, 3, 11, 11.6, 12.6, 15.2, hullm)
    m.box(5, 4.4, 15.2, 11, 7.2, 16.4, steel)
    for x in (5.2, 10.8):
        m.box(x - 0.9, 13.2, 11.4, x + 0.9, 21.6, 13.2, steel)
        m.box(x - 1.3, 21.6, 11, x + 1.3, 22.8, 13.6, darkm)
    for x0, x1, s in ((-1.6, 4.4, 1), (11.6, 17.6, 1)):
        m.box(x0, 9.0, 3.8, x1, 15.2, 11.6, hullm)
        m.box(x0 - 0.4, 14.2, 3.4, x1 + 0.4, 15.8, 12, rustm)
        m.box((x0 + x1) / 2 - 1.2, 3.6, 5.4, (x0 + x1) / 2 + 1.2, 9.4, 8.6, steel)
        m.box((x0 + x1) / 2 - 0.6, 10.4, 3.4, (x0 + x1) / 2 + 0.6, 11.8, 4, darkm)


@model('walker_frame_leggings', kind='worn', gui=ICON_VIEW)
def walker_frame_leggings(m):
    """Hip plates, then a strut down each outside edge with a knee joint that sticks out in front, and a skirt of plate between."""
    m.box(3.0, 9.6, 3.0, 13.0, 12.6, 13.0, hullm)
    m.box(2.6, 12.2, 2.6, 13.4, 13.4, 13.4, rustm)
    for x0, x1, side in ((3.0, 7.4, 1.0), (8.6, 13.0, 14.0)):
        m.box(x0 + 0.2, 4.4, 3.0, x1 - 0.2, 9.8, 4.0, hullm)
        m.box((x0 + x1) / 2 - 1.4, 5.6, 1.2, (x0 + x1) / 2 + 1.4, 8.4, 3.0, steel)
        m.box(side - 0.2, 1.0, 5.4, side + 1.4, 11, 7.8, darkm)
        m.box(side + 0.1, 1.4, 5.8, side + 1.1, 10.6, 7.4, steel)
        m.box(x0, 0.6, 3.2, x1, 4.2, 4.4, rustm)
        m.box(x0 + 0.4, 1.0, 11.6, x1 - 0.4, 6.4, 12.8, hullm)
    m.box(5.6, 9.8, 1.8, 10.4, 11.8, 3.0, darkm)


@model('walker_frame_boots', kind='worn', gui=ICON_VIEW)
def walker_frame_boots(m):
    """Foot plates a hand longer than the foot, toes up, with a pad at the heel to take the weight."""
    for x0, x1 in ((2.0, 7.0), (9.0, 14.0)):
        m.box(x0 - 0.8, -2.4, -0.6, x1 + 0.8, -1.0, 13.6, hullm)
        m.box(x0 - 0.4, -1.0, -1.4, x1 + 0.4, 0.8, 1.4, rustm)
        m.box(x0, -3.4, 2.4, x1, -2.4, 11.6, darkm)
        m.box(x0 + 0.6, 0.8, 1.6, x1 - 0.6, 7.6, 3.0, steel)
        m.box(x0 + 0.4, -1.0, 10.6, x1 - 0.4, 6.6, 12.6, hullm)
        m.box((x0 + x1) / 2 - 0.6, 7.6, 2.0, (x0 + x1) / 2 + 0.6, 10.4, 2.8, rustm)


@armor('walker_frame')
def walker_frame(s):
    """Hull plate gone red and brown with steel showing through at the joints. A hood with one wide lamp, a cage over the chest with slots
    for the engine to breathe, thick pauldrons that read as hip joints and pistons down every limb."""
    s.ramp('hull', ['C06C46', '8E4E30', '5E3220', '341A12'], 'HhrR')
    s.ramp('steel', ['B4C0C8', '8490A0', '5C6672', '363C46'], 'SsmM')
    s.ramp('dark', ['3C3C44', '24242A', '121216'], 'Kkj')
    s.dot('L', 0xFF4634)
    s.dot('E', 0xFF9C80)
    s.dot('l', 0xB02A20)

    h = s.head
    h.shade('hull')
    h.map('f', ['HhHHHHhH', 'HhhhhhhR', 'KKKKKKKK', 'KlLLLLlK', 'KlELLLlK', 'KKKKKKKK', 'sSsSsSsS', 'RrRrRrRr'])
    h.map('r', ['HhHHHHhH', 'HhhhhhhR', 'HhhhhhhR', 'KkhhhhhR', 'KkkhhhhR', 'HhhhhhhR', 'sSsSsSsS', 'RrRrRrRr'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['HhHHHHhH', 'HhhhhhhR', 'HhSSSShR', 'HhSKKShR', 'HhSKKShR', 'HhSSSShR', 'sSsSsSsS', 'RrRrRrRr'])
    h.map('t', ['SSSSSSSS', 'SHHHHHHs', 'SHhhhhHs', 'SHhssHhs', 'SHhssHhs', 'SHhhhhHs', 'SsHHHHss', 'ssssssss'])

    b = s.body
    b.shade('hull')
    b.map('f', ['SsSsSsSs', 'HhhhhhhR', 'HKHhhHKR', 'HKHhhHKR', 'SsSsSsSs', 'HhhhhhhR', 'HKHhhHKR', 'HKHhhHKR', 'SsSsSsSs', 'HhhhhhhR', 'RrRrRrRr', 'KKKKKKKK'])
    b.map('b', ['SsSsSsSs', 'HhhhhhhR', 'HhSSSShR', 'HhSkkShR', 'HhSkkShR', 'HhSSSShR', 'HhhhhhhR', 'HsHsHsHR', 'HhhhhhhR', 'HhhhhhhR', 'HhhhhhhR', 'RrRrRrRr'])
    for face in 'rl':
        b.map(face, ['SsSs', 'HhhR', 'HKhR', 'HhhR', 'SsSs', 'HhhR', 'HKhR', 'HhhR', 'SsSs', 'HhhR', 'HhhR', 'RrRr'])
    b.map('t', ['SsSsSsSs', 'HhhhhhhR', 'HhhhhhhR', 'RrRrRrRr'])
    a = s.arm
    a.shade('hull')
    for face in 'frbl':
        a.map(face, ['SsSs', 'HhhR', 'HshR', 'HhhR', 'RrRr', 'smsm', 'MmMm', 'smsm', 'MmMm', 'kkkk', 'SsSs', 'KKKK'])
    a.map('t', ['SsSs', 'SHHs', 'SHHs', 'sKKs'])
    w = s.waist
    w.shade('hull')
    for face in 'fb':
        w.map(face, ['SsSsSsSs', 'HhhhhhhR', 'HsHhhHsR', 'RrRrRrRr', 'KkKkKkKk', 'sSsSsSsS'], y=6)
    w.map('r', ['SsSs', 'HhhR', 'HshR', 'RrRr', 'KkKk', 'sSsS'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('hull')
    for face in 'frbl':
        g.map(face, ['SsSs', 'HhhR', 'HhhR', 'smsm', 'MmMm', 'smsm', 'MmMm', 'HhhR', 'HshR', 'RrRr', 'smsm', 'sSsS'])
    f = s.foot
    f.shade('hull')
    for face in 'frbl':
        f.map(face, ['HhhR', 'HhhR', 'HshR', 'RrRr', 'KKKK', 'sSsS'], y=6)
    f.map('u', ['KKKK', 'KkkK', 'KkkK', 'KKKK'])


# Who is still out there.

@humanoid('rustsea_pilot')
def pilot(s):
    """A man who sat down in his frame and never got up: plate gone red on him, a hood on his head with one small lamp and the rest of him
    the grey of something left out."""
    s.ramp('hull', ['C06C46', '8E4E30', '5E3220', '341A12'], 'HhrR')
    s.ramp('steel', ['B4C0C8', '8490A0', '5C6672', '363C46'], 'SsmM')
    s.ramp('skin', ['B8A898', '908070', '6A5C50'], 'Dej')
    s.ramp('dark', ['3C3C44', '24242A', '121216'], 'Kkq')
    s.cover('hull')
    s.body.rect('f', 0, 0, 8, 1, 'S').rect('f', 0, 5, 8, 5, 'S').rect('f', 3, 6, 4, 11, 'K').rect('f', 0, 9, 8, 9, 'S')
    s.arm.shade('hull', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['SsSs', 'HhhR', 'HhhR', 'RrRr', 'smsm', 'MmMm', 'smsm', 'MmMm', 'HhhR', 'RrRr', 'DDDD', 'eeee'])
    s.leg.shade('hull', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'j').rect('f', 5, 3, 7, 4, 'j').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, 1.2, -0.4, 9.6, 6.6, 9.4, '5E3220')
    k.at(0, 4.8, 0, 10.2, 0.9, 10.2, '8E4E30')
    k.at(0, 2.6, 4.6, 9.6, 2.2, 0.8, '24242A')
    k.at(0, 2.6, 5.1, 3.6, 1.2, 0.4, 'FF4634', glow=True)
    k.at(-3.4, 5.6, -2.4, 1.2, 3.4, 1.2, '8490A0')


@humanoid('rustsea_spotter')
def spotter(s):
    """A watcher with the long tube of a sighting scope where his eyes were, two lenses and a strap over the skull, in a coat gone orange."""
    s.ramp('coat', ['A8683C', '844C2C', '5C3420', '36200F'], 'CcdD')
    s.ramp('bone', ['D8D0C0', 'B0A898', '847E72'], 'Hhj')
    s.ramp('steel', ['B4C0C8', '8490A0', '5C6672', '363C46'], 'SsmM')
    s.cover('coat')
    s.body.rect('f', 0, 0, 8, 1, 'S').vline('f', 3, 1, 11, 'D').vline('f', 4, 1, 11, 'D').rect('f', 1, 7, 2, 8, 'S')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('bone')
    s.head.rect('f', 0, 0, 8, 2, 'm')
    k = s.kit
    k.at(0, 0.6, 0, 8.4, 2.8, 8.4, '363C46')
    for x in (-1.9, 1.9):
        k.at(x, 0.6, 5.4, 2.6, 2.6, 3.6, '5C6672')
        k.at(x, 0.6, 7.4, 3.2, 3.2, 0.8, '8490A0')
        k.at(x, 0.6, 7.9, 1.8, 1.8, 0.4, 'FF4634', glow=True)
    k.at(0, 4.4, 0, 9, 0.8, 9, '8E4E30')


@humanoid('rustsea_strider')
def strider(s):
    """The man welded into a leg frame that knows one step. Plate over every limb, a cage over his face with the bars bent out and a stack
    on his back that does not seem to be doing anything."""
    s.ramp('hull', ['C06C46', '8E4E30', '5E3220', '341A12'], 'HhrR')
    s.ramp('steel', ['B4C0C8', '8490A0', '5C6672', '363C46'], 'SsmM')
    s.ramp('skin', ['C8B8A8', '9E8E7E', '766858'], 'Dej')
    s.ramp('dark', ['3C3C44', '24242A', '121216'], 'Kkq')
    s.cover('hull')
    s.body.rect('f', 0, 0, 8, 11, 'h').rect('f', 0, 0, 8, 1, 'S').rect('f', 0, 5, 8, 5, 'S').rect('f', 0, 10, 8, 10, 'S').vline('f', 2, 1, 9, 'K').vline('f', 5, 1, 9, 'K')
    s.arm.shade('hull', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['SsSs', 'HhhR', 'HshR', 'smsm', 'MmMm', 'smsm', 'MmMm', 'smsm', 'HhhR', 'RrRr', 'SsSs', 'KKKK'])
    s.leg.shade('hull', tone=1)
    for face in 'frbl':
        s.leg.map(face, ['SsSs', 'HhhR', 'HhhR', 'smsm', 'MmMm', 'smsm', 'MmMm', 'HhhR', 'HshR', 'RrRr', 'smsm', 'sSsS'])
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'j').rect('f', 5, 3, 7, 4, 'j')
    s.face('skin', ink='K', brow=True, mouth='frown')
    s.head.dots('f', 'FFB040', (1, 3), (6, 3))
    s.body.line('f', 1, 1, 1, 9, 'R').line('f', 6, 2, 6, 10, 'R').dots('f', 'S', (0, 3), (7, 3), (0, 8), (7, 8)).hline('f', 11, 0, 8, 'K')
    s.arm.dots('f', 'q', (1, 2), (2, 4)).vline('f', 3, 3, 9, 'R')
    s.leg.vline('f', 1, 1, 9, 'R').dots('f', 'S', (0, 6), (3, 6), (0, 11), (3, 11))
    k = s.kit
    for x in (-3.0, -1.0, 1.0, 3.0):
        k.at(x, 0, 4.4, 0.7, 8.4, 0.7, '5C6672')
    k.at(0, -3.6, 4.4, 8.4, 0.8, 0.8, '8490A0')
    k.at(0, 3.4, 4.4, 8.4, 0.8, 0.8, '8490A0')
    k.at(0, 4.8, 0, 9.4, 1.4, 9.4, '5E3220')
    k.at(2.4, 7.8, -2.6, 1.6, 6.6, 1.6, '5C6672')


# The ones that are drawn anew. places_rustsea.py has them.

import places_rustsea  # noqa: E402

places_rustsea.draw(c)
