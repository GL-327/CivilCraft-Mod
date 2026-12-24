"""Copy A12, The Launch: a pass for the viewing stand on launch day. Marsh and scrub by the sea in the last minutes before sunrise, pad concrete white, tower steel red and
the pass's blue on every road. The foods and the boss's part are drawn by hand here (rows below)."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a12')
c.world(sky=0xF4B58C, fog=0xF7D6BE, clouds=0xFFE6D4, cloud_height=260, fog_start=170, fog_end=780, sun_at=89, daylight=0.85, stars=0.2, sunlight=0xFFC48A, light=0x2E2A3A,
        music='minecraft:music.game', particle='white_ash', chance=0.002)
c.biome('salt_marsh', grass=0x9DAF6E, foliage=0x7E9A58, water=0x6E8FB0, sky=0xF2B48E, fog=0xF6D8C4, particle='white_ash', chance=0.003, temp=0.7)
c.biome('scrub_flats', grass=0xA9B26A, foliage=0x8C9C54, water=0x6E8FB0, sky=0xF4B890, fog=0xF8DCC6, particle='white_ash', chance=0.003, temp=0.75)
c.biome('lagoon_shore', grass=0x8DAA70, foliage=0x6E9460, water=0x5C86A8, sky=0xEEB4A0, fog=0xF2D6CC, particle='dripping_water', chance=0.003, temp=0.7)
c.biome('sand_cape', grass=0xB8B476, foliage=0x9CA460, water=0x6A94B8, sky=0xF6BC94, fog=0xFADCC4, fog_end=360, particle='spore_blossom_air', chance=0.002, temp=0.75)

c.ground('launch_pad', 'plate', 0xD8DADC, accent=0x8A8E94, second=0xF4F4F4)
c.ground('launch_marl', 'speckle', 0x77746A, accent=0x9C9886, second=0x56544C)
c.ground('launch_shellrock', 'strata', 0xCFC9B4, accent=0xF0ECDC, second=0x9A937E)
c.ground('launch_dune', 'sand', 0xE2D4AC, accent=0xF4EAC8, second=0xC4B488)
c.ore('launch_gantrite', 0xC24A38, 'bar', 'lump', 'ingot', host='launch_shellrock')
c.ore('launch_tankfrost', 0xBDEBFF, 'shard', 'shards', 'gem', host='launch_shellrock')
c.ore('launch_marshgold', 0xE8C040, 'drop', 'crust', 'drop', host='launch_marl')
c.ore('launch_crawlerstone', 0xF2F0E6, 'eye', 'beads', 'disc', host='launch_dune')


def _clock():
    """A round clock face: dark rim, pale dial and a lit one in seven segments."""
    g = [['.'] * 16 for _ in range(16)]
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d <= 7.6:
                g[y][x] = '1' if d > 6.2 else ('w' if d < 5.4 else '3')
    for y in range(4, 12):
        g[y][9] = 'k'
        g[y][10] = 'k'
    g[4][8] = 'k'
    g[5][7] = 'k'
    for x in (3, 4, 5):
        g[8][x] = 'k'
    return [''.join(r) for r in g]


c.icon('launch_clock_face', 0x3A3E48, _clock(), k=0xC83A2A, w=0xF4EFE0)
c.icon('launch_coffee', 0xF2F0E8, [
    '................',
    '....bbbbbbbb....',
    '...bbbbbbbbbb...',
    '...kkkkkkkkkk...',
    '....1111111112..',
    '....1aaaaaaa12..',
    '....1a11111a123.',
    '....1a1bbb1a1.3.',
    '....1a11111a12.3',
    '....1a11111a12.3',
    '.....1a111a12.3.',
    '.....1aaaaa123..',
    '.....1111111223.',
    '......2222223...',
    '................',
    '................'], a=0xC8A070, b=0x6A4A34, k=0x3A2A22)
c.icon('launch_frost_pop', 0x9FD8F2, [
    '................',
    '.....22222......',
    '....2111112.....',
    '...211a1a112....',
    '...21111111 2...'.replace(' ', '1'),
    '...2111a1112....',
    '...2111111123...',
    '...2a1111a123...',
    '...2111111123...',
    '...2111111123...',
    '....22222233....',
    '......bb........',
    '......bb........',
    '......bb........',
    '......bb........',
    '................'], a=0xEAFBFF, b=0xC9A06C)

steel = c.mat('ca12_steel', 'metal', 0xB8BEC6)
whitem = c.mat('ca12_white', 'enamel', 0xF4F2EC)
redm = c.mat('ca12_red', 'enamel', 0xC24A38)
bluem = c.mat('ca12_blue', 'enamel', 0x2F5FA8)
orangem = c.mat('ca12_orange', 'enamel', 0xF08A30)
goldm = c.mat('ca12_gold', 'metal', 0xE8C060)
blackm = c.mat('ca12_black', 'rock', 0x2A2C32)
frostm = c.mat('ca12_frost', 'crystal', 0xCFEFFF)
rope = c.mat('ca12_rope', 'wrap', 0xB8A27A)
glowm = c.mat('ca12_glow', 'energy', 0xFFE0A0)
cane = c.mat('ca12_cane', 'satin', 0xC8B070)


@model('launch_swing_arm', grip=(8, 1))
def swing_arm(m):
    """A swing arm drawn as a sword: a long red truss walkway with a handrail along each edge, braced across, and a white clamp at the tip."""
    haft(m, -7, 5, 1.8, 'wood_oak', rope, [(-5.5, -2)], cap=steel)
    m.box(6.2, 5, 7, 9.8, 7, 9, steel)
    m.box(6.8, 7, 7.2, 9.2, 28, 8.8, redm)
    for k in range(6):
        y = 9 + k * 3.2
        m.box(6.2, y, 7.0, 9.8, y + 0.8, 9.0, whitem)
        m.beam((6.6, y, 8), (9.4, y + 3.2, 8), 0.5, 0.8, steel)
    m.box(6.4, 28, 7.0, 9.6, 31, 9.0, whitem)
    m.box(7.4, 12, 7.6, 8.2, 22, 8.4, glowm, glow=True)


@model('launch_lightning_rod', grip=(8, 6), motion='polearm')
def lightning_rod(m):
    """A tall steel mast on a base plate, with a ring of three fine points at the top and a short red band."""
    m.rod(8, -10, 22, 1.4, steel)
    m.rod(8, -2, 0, 2.6, redm)
    m.box(5.6, -10.5, 6, 10.4, -9.5, 10, blackm)
    m.rod(8, 22, 24, 2.4, goldm)
    m.spike(8, 24, 8, 31, 1.6, steel, depth=1.4, steps=5)
    for x in (5.6, 10.4):
        m.spike(x, 22, x, 27, 0.8, steel, depth=0.8, steps=3)
    m.box(7.4, 26, 7.6, 8.6, 29, 8.4, glowm, glow=True)


@model('launch_loudspeaker', grip=(8, 0), motion='staff')
def loudspeaker(m):
    """A horn on a pole: a black cone opening to the front with a white ring round its mouth and a grille inside."""
    haft(m, -9, 17, 1.6, 'wood_oak', rope, [(-8, -3), (8, 12)], cap=steel)
    m.box(6.4, 15, 6.4, 9.6, 19, 9.6, blackm)
    m.cone(8, 18, 26, 2.0, 5.2, blackm, steps=5, facets=12)
    m.ring(8, 26.5, 4.8, 0.9, 1.4, whitem, segs=14)
    m.box(7.2, 22, 7.2, 8.8, 25, 8.8, glowm, glow=True)


bow('launch_flare_gun', orangem, steel, whitem, accent=blackm, length=30, style='recurve', string='white_wool')
battleaxe('launch_hold_down_clamp', steel, 'wood_oak', redm, accent=blackm, length=28, style='hammer')
pickaxe('launch_rivet_pick', steel, 'wood_oak', rope, accent=redm, length=22, style='mattock')
toolaxe('launch_fire_axe', redm, 'wood_oak', rope, accent=steel, length=21, style='felling')
shovel('launch_trench_spade', steel, 'wood_oak', rope, length=24, style='square')
hoe('launch_reed_hook', steel, 'wood_birch', rope, accent=cane, length=24, style='sickle')
fishing_rod('launch_cane_pole', 'wood_bamboo', rope, whitem, accent=redm, length=36, style='reel')


@model('launch_lanyard', kind='block')
def lanyard(m):
    """A loop of blue strap with a steel clip, and a white pass hanging from it with a blue stripe."""
    m.arc(8, 11, 4.5, 20, 340, 0.9, 0.9, bluem)
    m.box(7, 10, 7.2, 9, 12, 8.8, steel)
    m.box(5.4, 1.4, 7.4, 10.6, 8.6, 8.6, whitem)
    m.box(5.4, 5.4, 7.2, 10.6, 6.6, 8.8, bluem)
    m.box(7.6, 7.6, 7.0, 8.4, 9.6, 8.4, bluem)


@model('launch_ear_defenders', kind='block')
def ear_defenders(m):
    """An orange pair of ear muffs on a steel band over the top."""
    m.arc(8, 6, 5.6, 0, 180, 0.9, 0.9, steel)
    for x in (2.2, 13.8):
        m.box(x - 2, 3, 5.6, x + 2, 9, 10.4, orangem)
        m.box(x - 1, 4, 5.2, x + 1, 8, 5.6, blackm)


@model('launch_checklist', kind='block')
def checklist(m):
    """A clipboard with a steel clip at the top and a long list of ticked lines."""
    m.box(3.5, 0.5, 7.4, 12.5, 15.5, 8.6, cane)
    m.box(4.5, 1.5, 8.6, 11.5, 13.5, 9.0, whitem)
    m.box(6, 13.5, 8.4, 10, 15.5, 9.4, steel)
    for k in range(5):
        y = 3 + k * 2
        m.box(5, y, 9.0, 9.5, y + 0.6, 9.3, bluem)
        m.box(10, y, 9.0, 10.8, y + 0.6, 9.3, redm if k == 4 else blackm)


@model('launch_flight_helmet', kind='worn', gui=ICON_VIEW)
def bowl_helmet(m):
    """A round white bowl helmet: a dome of stepped boxes, a gold film visor across the front, a steel neck ring and a short hose stub at the side."""
    m.box(1.6, 2.4, 1.6, 14.4, 4.4, 14.4, steel)
    m.box(0.6, 4.4, 0.6, 15.4, 12.4, 15.4, whitem)
    m.box(1.8, 12.4, 1.8, 14.2, 14.4, 14.2, whitem)
    m.box(3.6, 14.4, 3.6, 12.4, 15.6, 12.4, whitem)
    m.box(2.2, 5.2, 0.2, 13.8, 11.6, 1.0, goldm)
    m.box(3.2, 6.2, -0.2, 7.0, 7.4, 0.2, glowm, glow=True)
    m.box(0.2, 5.6, 6, 0.8, 8.6, 10, bluem)
    m.box(-1.6, 4.4, 7, 0.6, 6.0, 9, steel)


@model('launch_flight_chestplate', kind='worn', gui=ICON_VIEW)
def suit_chest(m):
    """A white torso with ribs across the chest, a hose looped out of the middle and back round to a pack on the back, blue stripes down both arms and a pass on a strap over the heart."""
    m.box(3.6, 2.6, 5.2, 12.4, 12.6, 10.8, whitem)
    for y in (4.2, 6.2, 8.2, 10.2):
        m.box(3.4, y, 4.9, 12.6, y + 0.8, 11.1, steel)
    for x0, x1 in ((0.2, 4.2), (11.8, 15.8)):
        m.box(x0, 4, 5, x1, 12.4, 11, whitem)
        m.box(x0 + 1.4, 4, 4.8, x1 - 1.4, 12.4, 11.2, bluem)
    m.box(3.2, 4, 10.8, 12.8, 13, 14.6, steel)
    m.box(4, 5, 14.6, 12, 12, 15.6, whitem)
    m.arc(8, 5.6, 2.6, 180, 360, 0.9, 0.9, blackm, plane='xy')
    m.box(5.6, 8.4, 4.2, 7.0, 11.6, 4.8, bluem)
    m.box(5.9, 9.2, 4.0, 6.7, 10.4, 4.4, whitem)


icons('launch_flight', pieces=('leggings', 'boots'), main=whitem, trim=bluem, dark=steel, accent=orangem, lit=glowm, legs='full', boots='boots')


@armor('launch_flight')
def flight(s):
    """A white ribbed suit with blue stripes down the arms, a round helmet whose visor is gold film, a hose looped from the chest to a pack on the back and a pass on a strap."""
    s.ramp('white', ['FFFFFF', 'E6E8EC', 'BFC4CC', '8E95A0'], 'WwXx')
    s.ramp('blue', ['6C9AE0', '2F5FA8', '1E4380', '12285A'], 'BbNn')
    s.ramp('gold', ['FFE9A8', 'E8C060', 'B08A30', '70561C'], 'GgHh')
    s.ramp('steel', ['C8CED6', '9AA2AC', '6C7480', '444A54'], 'SsDd')
    s.dot('K', 0x2A2C32)
    s.dot('L', 0xFFF0C0)
    h = s.head
    h.shade('white')
    h.map('f', ['WWwWWwWx', 'WwWWwWwx', 'GgGGGGgH', 'GgLgGGgH', 'GgGGgGgH', 'WwSSSSwx', 'wWSDDSWx', 'xXxXXxXX'])
    h.map('r', ['WWwWWwWx', 'WwWWwWwx', 'WwWWwWwx', 'WwWWBBwx', 'SSWWwWwx', 'SDWWwWwx', 'wWwWWwWx', 'xXxXXxXX'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['WWwWWwWx', 'WwWWwWwx', 'WwWWwWwx', 'WwWWwWwx', 'WwWWwWwx', 'WwSSSSwx', 'wWwWWwWx', 'xXxXXxXX'])
    h.map('t', ['WwWWWwWW', 'WWwWWWwx', 'WwWWwWwx', 'WwWWWWwx', 'WwWWwWwx', 'WwWWWWwx', 'WwWWwWwx', 'xXxXXxXX'])
    s.hat.map('f', ['........', '........', '........', '........', '........', '........', '........', '........'])
    b = s.body
    b.shade('white')
    b.map('f', ['SsSSSSsD', 'WwWWwWwx', 'XxXXxXXx', 'WwWWwWwx', 'XxXLKWwx', 'WwWBbWwx', 'XxXXxXXx', 'WwWWwWwx', 'XxXXxXXx', 'WwWWwWwx', 'WwWWwWwx', 'xXxXXxXX'])
    b.map('b', ['SsSSSSsD', 'WwWWwWwx', 'SsSSSSsD', 'SDDSSDDS', 'SDDSSDDS', 'SDDSSDDS', 'SsSSSSsD', 'WwWWwWwx', 'WwWWwWwx', 'WwWWwWwx', 'WwWWwWwx', 'xXxXXxXX'])
    for face in 'rl':
        b.map(face, ['WwWx', 'WwWx', 'WwWx', 'WwWx', 'WwWx', 'WwWx', 'WwWx', 'WwWx', 'WwWx', 'WwWx', 'WwWx', 'xXXx'])
    b.map('t', ['SsSSSSsD', 'WwWWwWwx', 'WwWWwWwx', 'xXxXXxXX'])
    a = s.arm
    a.shade('white')
    for face in 'frbl':
        a.map(face, ['WwWx', 'WwWx', 'BbNn', 'BbNn', 'BbNn', 'BbNn', 'BbNn', 'BbNn', 'WwWx', 'SsDd', 'WwWx', 'xXXx'])
    a.map('t', ['WwWx', 'BbNn', 'WwWx', 'xXXx'])
    w = s.waist
    w.shade('white')
    for face in 'fb':
        w.map(face, ['xXxXXxXX', 'SsSSSSsD', 'WwWWwWwx', 'WwWWwWwx', 'WwWWwWwx', 'xXxXXxXX'], y=6)
    for face in 'rl':
        w.map(face, ['xXXx', 'SsDd', 'WwWx', 'WwWx', 'WwWx', 'xXXx'], y=6)
    g = s.leg
    g.shade('white')
    for face in 'frbl':
        g.map(face, ['WwWx', 'WwWx', 'XxXx', 'WwWx', 'WwWx', 'XxXx', 'WwWx', 'WwWx', 'BbNn', 'WwWx', 'xXXx', 'xXXx'])
    f = s.foot
    f.shade('white')
    for face in 'frbl':
        f.map(face, ['WwWx', 'WwWx', 'SsDd', 'SsDd', 'xXXx', 'xXXx'], y=6)
    f.map('u', ['xXXx', 'XxxX', 'XxxX', 'xXXx'])


@humanoid('launch_spectator')
def spectator_look(s):
    """One of the people from the stand: a wide sun hat, a cardigan, a camera on a strap and a pair of binoculars hung at the chest."""
    s.ramp('cardi', ['E8C46C', 'C49A3C', '946C24', '5E4214'], 'CcQq')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('trou', ['8C8C86', '666660', '42423E'], 'TtU')
    s.cover('cardi')
    s.body.vline('f', 3, 0, 12, 'Q').vline('f', 4, 0, 12, 'Q').rect('f', 1, 6, 3, 8, 'T').rect('f', 5, 6, 7, 8, 'T')
    s.arm.shade('cardi', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('trou')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'U').rect('f', 5, 3, 7, 4, 'U').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 5.0, 0, 13.0, 0.8, 13.0, 'E8D8A0')
    k.at(0, 5.8, 0, 8.6, 1.6, 8.6, 'E8D8A0')
    k.at(0, -3.4, 4.4, 5.0, 2.8, 2.4, '2A2C32')
    k.at(0, -3.0, 5.8, 3.0, 1.4, 0.8, 'C8CED6')


@humanoid('launch_technician')
def technician_look(s):
    """A technician: an orange vest over a white shirt, a white hard hat, headset and a clipboard in the hand."""
    s.ramp('vest', ['FFB04C', 'F08A30', 'C06418', '843C0C'], 'VvUu')
    s.ramp('shirt', ['FFFFFF', 'DADCE0', 'A8ACB4'], 'WwX')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('jeans', ['5C7CA8', '44608C', '2C4066'], 'TtN')
    s.cover('shirt')
    s.body.rect('f', 1, 0, 7, 12, 'V').rect('f', 3, 0, 5, 12, 'W').rect('f', 0, 4, 8, 5, 'X')
    s.arm.shade('shirt', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('jeans')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.6, 0, 9.4, 2.4, 9.4, 'F4F2EC')
    k.at(0, 4.2, 0, 10.0, 0.6, 10.0, 'F4F2EC')
    k.at(4.8, 5.6, 1.0, 0.8, 2.4, 2.0, '2A2C32')
    k.at(5.6, -5.0, 3.0, 0.6, 4.4, 3.4, 'C8B070')


@humanoid('launch_range_officer')
def officer_look(s):
    """The range officer: a pressed white uniform with a blue sash, a peaked cap, dark glasses and a red flag on a short pole in the hand."""
    s.ramp('white', ['FFFFFF', 'E6E8EC', 'BFC4CC', '8E95A0'], 'WwXx')
    s.ramp('blue', ['6C9AE0', '2F5FA8', '1E4380', '12285A'], 'BbNn')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.cover('white')
    s.body.rect('f', 0, 2, 8, 4, 'B').vline('f', 4, 0, 12, 'N')
    s.arm.shade('white', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('white')
    s.head.shade('skin')
    s.head.rect('f', 0, 3, 8, 4, 'N').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.4, 0, 9.4, 1.4, 9.4, '2F5FA8')
    k.at(0, 4.4, 4.4, 9.4, 0.6, 2.4, '12285A')
    k.at(5.6, -5.4, 2.4, 0.6, 7.0, 0.6, '8E95A0')
    k.at(5.6, 0.4, 4.2, 0.6, 3.4, 4.4, 'C83A2A')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_launch  # noqa: E402

places_launch.draw(c)
