"""Copy F10, Unlit: the dark at the edge of the light in E10. No light works there. The ground is only ever drawn by what it hears: footsteps, bells, shouts and the hum of ore."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f10')
c.world(sky=0x000000, fog=0x000000, fog_start=2, fog_end=80, sun_at=90, daylight=0.0, stars=0.0, sunlight=0x000000, light=0x000000, block_light=0x000000,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='ash', chance=0.002)
c.biome('hush_flats', grass=0x20242C, water=0x0A0C12, sky=0x000000, fog=0x000000, particle='ash', chance=0.003, temp=0.3)
c.biome('echo_valleys', grass=0x1C2430, water=0x0A0C12, sky=0x000000, fog=0x000000, particle='white_ash', chance=0.002, temp=0.2)
c.biome('wire_fields', grass=0x2A2C34, water=0x0A0C12, sky=0x000000, fog=0x000000, particle='electric_spark', chance=0.0008, temp=0.4)
c.biome('answering_pits', grass=0x26222C, water=0x0A0C12, sky=0x000000, fog=0x000000, particle='end_rod', chance=0.0004, temp=0.3)

c.ground('unlit_hush_stone', 'speckle', 0x1E232C, accent=0x363E4C, second=0x10131A)
c.ground('unlit_dead_felt', 'weave', 0x2A2630, accent=0x3E3844, second=0x1A1720)
c.ground('unlit_coil_slate', 'strata', 0x232B38, accent=0x3A4658, second=0x141A24)
c.ground('unlit_static_grit', 'static', 0x2C2E34, accent=0x5A5E6C, second=0x16171C)
c.ore('unlit_murmurite', 0x7A8AE0, 'vein', 'flakes', 'gem', host='unlit_coil_slate')
c.ore('unlit_ringback', 0xC8A050, 'bead', 'beads', 'coil', host='unlit_hush_stone')
c.ore('unlit_hearsilver', 0xD8E0F0, 'flake', 'shards', 'disc', host='unlit_dead_felt')
c.ore('unlit_hushgold', 0x9A7C3C, 'clump', 'lump', 'ingot', host='unlit_static_grit')
c.icon('unlit_receiver', 0xB8C0D0, ['', '', '..222222222222..', '.21111111111113.', '.22222222222233.', '.21113....21113.', '.2k113....2k113.', '.21113....21113.', '.22333....22333.', '..3333....3333..'],
       k=0x20242C)
c.food('unlit_cough_sweet', 'sweet', 0xC8B0E0, a=0xE8D8F8, b=0x8870A8, c=0x5A4878)
c.food('unlit_cold_tea', 'kettle', 0xA8A0B8, a=0xD8D4E4, b=0x686080, c=0x403A54)

shell = c.mat('cf10_shell', 'enamel', 0x8892A8)
brass = c.mat('cf10_brass', 'metal', 0xC8A050)
felt = c.mat('cf10_felt', 'cloth', 0x3E3A48)
wax = c.mat('cf10_wax', 'enamel', 0xE8E0C8)
cord = c.mat('cf10_cord', 'wrap', 0x2A2C34)
ring = c.mat('cf10_ring', 'energy', 0xB8C8F0)
slate = c.mat('cf10_slate', 'rock', 0x3A4658)


@model('unlit_tuning_fork', grip=(8, 1))
def tuning_fork(m):
    """A tuning fork as long as a sword: two flat tines, a stem with a wax grip and a ring of light between the tines where the note is."""
    haft(m, -6, 6, 1.6, 'wood_dark_oak', wax, [(-5, -1)], cap=brass)
    m.box(7.2, 6, 7.2, 8.8, 9, 8.8, brass)
    m.box(5.6, 8, 7.2, 7.4, 31, 8.8, 'steel')
    m.box(8.6, 8, 7.2, 10.4, 31, 8.8, 'steel')
    m.box(5.2, 28, 7.0, 7.4, 31.4, 9.0, shell)
    m.box(8.6, 28, 7.0, 10.8, 31.4, 9.0, shell)
    m.box(7.4, 12, 7.6, 8.6, 26, 8.4, ring, glow=True)
    m.box(7.2, 20, 7.4, 8.8, 21, 8.6, brass)


@model('unlit_hush_pin', grip=(8, 1), motion='dagger')
def hush_pin(m):
    """A long hat pin dressed in felt: a pearl of wax for a head, a bound grip and a point that is wrapped to the last finger's width so it makes no sound going in."""
    m.rod(8, -6, 4, 1.8, felt)
    m.rod(8, -3, -1, 2.4, cord)
    m.rod(8, 4, 6, 3.0, brass)
    m.cone(8, 6, 8.8, 1.6, 1.0, wax, steps=3, facets=10)
    m.rod(8, 6, 24, 1.0, 'steel')
    m.cone(8, 24, 31, 1.0, 0.1, 'steel', steps=4)
    m.rod(8, 6, 16, 1.7, felt)


@model('unlit_antenna', grip=(8, 6), motion='polearm')
def antenna(m):
    """A telescopic aerial: five joints each thinner than the last, a ball at the tip and a short cord looped round the grip."""
    m.rod(8, -8, 4, 1.8, felt)
    m.rod(8, -5, -2, 2.4, cord)
    for i, (y0, y1, w) in enumerate(((4, 11, 1.7), (11, 17, 1.4), (17, 22, 1.1), (22, 26, 0.8), (26, 29, 0.55))):
        m.rod(8, y0, y1, w, 'steel')
        m.rod(8, y1 - 0.5, y1 + 0.2, w + 0.7, brass)
    m.cone(8, 29, 31.5, 0.9, 0.9, brass, steps=2, facets=8)
    m.box(7.5, 31, 7.5, 8.5, 32, 8.5, ring, glow=True)
    m.box(4, 8, 7.6, 12, 8.8, 8.4, brass)


@model('unlit_cable_axe', grip=(8, 0), motion='axe')
def cable_axe(m):
    """A lineman's hatchet with a wire cutter notch in the back of the head and a loop of black cable wound round the haft."""
    haft(m, -8, 17, 1.8, 'wood_dark_oak', cord, [(-7, -2), (3, 8)], cap=brass)
    m.box(6.2, 15, 6.6, 9.8, 19, 9.4, 'steel')
    for i in range(9):
        m.box(9 + i * 0.3, 14 + i * 0.9, 7.2, 10.4 + i * 0.5, 15.4 + i * 0.9, 8.8, 'steel')
    m.box(10.8, 12, 7.0, 13.2, 22.5, 9.0, 'steel')
    m.box(3.2, 16, 7.2, 6.2, 18.6, 8.8, 'steel')
    m.box(4.0, 17, 7.0, 5.2, 18, 9.0, slate)
    m.arc(8, 6, 2.6, 0, 360, 0.7, 1.2, cord)
    m.mirror_x()


@model('unlit_megaphone', grip=(8, 0), motion='staff')
def megaphone(m):
    """A megaphone on a pole: a cone of dull tin that opens wider than it has any need to, a trigger grip and a ring of light round the mouth."""
    haft(m, -10, 10, 1.5, 'wood_dark_oak', cord, [(-9, -5)], cap=brass)
    m.box(6, 10, 6.6, 10, 13, 9.4, shell)
    m.cone(8, 13, 22, 1.6, 6.2, shell, steps=6, facets=14)
    m.cone(8, 22, 23.2, 6.6, 6.6, brass, steps=1, facets=14)
    m.box(4.4, 22.6, 7.4, 11.6, 23.4, 8.6, ring, glow=True)
    m.box(6.8, 6, 5.6, 9.2, 10, 6.8, slate)


pickaxe('unlit_sounding_pick', 'steel', 'wood_dark_oak', cord, accent=brass, length=22, style='straight')
toolaxe('unlit_line_axe', 'steel', 'wood_dark_oak', felt, accent=brass, length=21, style='hatchet')
shovel('unlit_muffled_spade', slate, 'wood_dark_oak', felt, length=24, style='spade')
hoe('unlit_cord_hook', 'steel', 'wood_dark_oak', cord, length=24, style='scythe')
fishing_rod('unlit_cord_rod', 'wood_bamboo', cord, brass, accent=shell, length=36, style='reel')


@model('unlit_wax_plug', kind='block')
def wax_plug(m):
    m.cone(5.6, 1, 9, 2.4, 1.7, wax, steps=3, facets=10)
    m.cone(10.4, 1, 9, 2.4, 1.7, wax, steps=3, facets=10)
    m.box(5.4, 8.4, 7.7, 10.6, 9, 8.3, cord)
    m.box(5.0, 3, 7.8, 6.2, 5, 8.2, felt)


@model('unlit_dial_tone', kind='block')
def dial_tone(m):
    m.cone(8, 1, 3, 6, 6, brass, steps=1, facets=16)
    m.cone(8, 3, 4, 5.2, 5.2, felt, steps=1, facets=16)
    for a in range(0, 300, 36):
        x, z = 8 + 3.4 * math.cos(math.radians(a)), 8 + 3.4 * math.sin(math.radians(a))
        m.box(x - 0.6, 4, z - 0.6, x + 0.6, 4.6, z + 0.6, brass)
    m.box(7.4, 4, 7.4, 8.6, 5, 8.6, ring, glow=True)


@model('unlit_hand_bell', kind='block')
def hand_bell(m):
    m.cone(8, 3, 11, 5.6, 2.2, brass, steps=5, facets=14)
    m.cone(8, 1, 3, 6.2, 5.6, brass, steps=1, facets=14)
    m.rod(8, 11, 15, 1.8, 'wood_dark_oak')
    m.box(7.4, 1.6, 7.4, 8.6, 4, 8.6, slate)
    m.box(7.7, 15, 7.7, 8.3, 16, 8.3, cord)


@model('unlit_hearer_helmet', kind='worn', gui=ICON_VIEW)
def hearer_helmet(m):
    """A closed cowl of dull felt with no opening for the eyes at all. A shell cup is bolted over each ear and a brass bell hangs from the crown."""
    m.box(2.2, 2.6, 2.2, 13.8, 13.6, 13.8, felt)
    m.box(2.6, 12.8, 2.6, 13.4, 14.2, 13.4, shell)
    for x0, x1 in ((0, 2.4), (13.6, 16)):
        m.box(x0, 4.2, 3.2, x1, 11.8, 12.8, shell)
        m.box(x0 - 0.2, 6, 5, x1 + 0.2, 10, 11, brass)
    m.cone(8, 14.2, 19, 2.6, 0.8, brass, steps=4, facets=10)
    m.box(7.2, 14, 7.2, 8.8, 15, 8.8, slate)
    m.box(4, 5, 2.0, 12, 6.2, 2.6, cord)


@model('unlit_hearer_chestplate', kind='worn', gui=ICON_VIEW)
def hearer_chestplate(m):
    """A long felt coat over a shell collar, three rows of brass buttons down the front and a fringe of bells round the hem."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, felt)
    m.box(3.2, 11.6, 4.8, 12.8, 14, 11.2, shell)
    m.box(0.4, 10.4, 4.8, 4.4, 12.6, 11.2, shell)
    m.box(11.6, 10.4, 4.8, 15.6, 12.6, 11.2, shell)
    for y in (5, 8, 11):
        m.box(7.3, y, 5.0, 8.7, y + 1.2, 5.4, brass)
    for i in range(6):
        x = 4.6 + i * 1.4
        m.cone(x, 0.6, 3, 0.9, 0.5, brass, steps=2, facets=8)
    m.box(4, 3, 5.2, 12, 4, 10.8, cord)


icons('unlit_hearer', pieces=('leggings', 'boots'), main=felt, trim=brass, dark=cord, accent=shell, lit=ring, legs='wraps', boots='tall')


@armor('unlit_hearer')
def hearer(s):
    """A cowl with no opening for the eyes and a shell cup over each ear, a coat of felt with a collar of shell plate and a fringe of bells that hangs behind to the knee."""
    s.ramp('shell', ['A8B4CC', '7C88A4', '56627E', '343E58'], 'QqWw')
    s.ramp('brass', ['F0D890', 'C8A050', '8E6C2C', '4E3A14'], 'BbVv')
    s.ramp('felt', ['5A5666', '403C4C', '2C2A38', '1C1A24'], 'FfUu')
    s.ramp('dark', ['2C2E36', '1A1C22', '0E0F14'], 'DdX')

    h = s.head
    h.shade('felt')
    h.map('f', ['QqQqQqQq', 'FfFFFFfF', 'FfFFFFfF', 'FfFFFFfF', 'FfFFFFfF', 'FfFFFFfF', 'UuUuuUuU', 'WwWwWwWw'])
    h.map('r', ['FfFFFFfF', 'WQQQQQqW', 'WQBBBBqW', 'WQBVVBqW', 'WQBVVBqW', 'WQBBBBqW', 'WQQQQQqW', 'UuUuUuUu'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['QqQqQqQq', 'FfFFFFfF', 'FfFfFfFF', 'FfFFFFfF', 'FfFFFfFF', 'FfFFFFfF', 'UuUuuUuU', 'WwWwWwWw'])
    h.map('t', ['QqqqqqqW', 'QFfFFfFW', 'QfFFFFfW', 'QFFbbFFW', 'QFFbbFFW', 'QfFFFFfW', 'QFfFFfFW', 'WwwwwwwW'])
    s.hat.map('r', ['........', '.QQQQ...', '.QBBB...', '.QBV....', '.QBV....', '.QBBB...', '.QQQQ...', '........'])
    s.hat.copy('r', 'l', flip=True)

    b = s.body
    b.shade('felt')
    b.map('f', ['QqQqQqQq', 'FfFFFFfF', 'FfBbFFBf', 'FfFFFFfF', 'FfBbFFBf', 'FfFFFFfF', 'FfBbFFBf', 'FfFFFFfF', 'UuUuUuUu', 'BVBVBVBV', 'bvbvbvbv', 'DdDdDdDd'])
    b.map('b', ['QqQqQqQq', 'FfFFFFfF', 'FfFfFfFF', 'FfFFFFfF', 'FfFFFfFF', 'FfFFFFfF', 'FfFfFfFF', 'FfFFFFfF', 'UuUuUuUu', 'BVBVBVBV', 'bvbvbvbv', 'DdDdDdDd'])
    for face in 'rl':
        b.map(face, ['QqqW', 'FfFu', 'FfFu', 'FfFu', 'FfFu', 'FfFu', 'FfFu', 'FfFu', 'UuUu', 'BVBV', 'bvbv', 'DdDd'])
    b.map('t', ['QqqqqqqW', 'QFfFFfFW', 'QFfFFfFW', 'WwwwwwwW'])
    a = s.arm
    a.shade('felt')
    for face in 'frbl':
        a.map(face, ['QqqW', 'QWWw', 'FfFu', 'FfFu', 'FfFu', 'FfFu', 'FfFu', 'FfFu', 'UuUu', 'BVBV', 'bvbv', 'DdDd'])
    a.map('t', ['QqqW', 'QFFW', 'QFFW', 'WwwW'])
    w = s.waist
    w.shade('felt')
    for face in 'fb':
        w.map(face, ['FfFFFFfF', 'FfFfFfFF', 'FfFFFFfF', 'UuUuUuUu', 'BVBVBVBV', 'bvbvbvbv'], y=6)
    for face in 'rl':
        w.map(face, ['FfFu', 'FfFu', 'FfFu', 'UuUu', 'BVBV', 'bvbv'], y=6)
    g = s.leg
    g.shade('felt')
    for face in 'frbl':
        g.map(face, ['FfFu', 'FfFu', 'FfFu', 'FfFu', 'UuUu', 'FfFu', 'FfFu', 'FfFu', 'UuUu', 'BVBV', 'bvbv', 'DdDd'])
    f = s.foot
    f.shade('felt')
    for face in 'frbl':
        f.map(face, ['FfFu', 'UuUu', 'UuUu', 'UuUu', 'DdDd', 'XXXX'], y=6)
    f.map('u', ['XXXX', 'XddX', 'XddX', 'XXXX'])

    lens = [14, 18, 11, 17, 13, 18, 10, 16, 12, 17]
    copykit.armor_tool.WING_SHAPES['bells'] = [''.join('#' if (y < 3 or y < lens[x]) else '.' for x in range(10)) for y in range(20)]
    wings(s, 'brass', 'bells', lining='felt', edge='felt')
    k = s.wing
    for x in range(10):
        for y in range(3, lens[x]):
            if y >= lens[x] - 2:
                k.put('b', x, y, 'B' if y == lens[x] - 2 else 'V')
            elif (x + y * 2) % 6 == 0:
                k.put('b', x, y, 'v')


# Who is still out there. Nothing here is lit, so each of them shows in the dark only by what it does.

@humanoid('unlit_listener')
def listener(s):
    """A tall grey figure with no face and an ear on either side of its head the size of a dinner plate. It stands very still."""
    s.ramp('skin', ['B8BCC8', '8E94A4', '646A7C', '3E4254'], 'AaBb')
    s.ramp('dark', ['2A2C36', '16171E'], 'Dd')
    s.cover('skin')
    s.body.shade('skin', tone=1)
    s.body.rect('f', 3, 2, 5, 10, 'd')
    s.arm.shade('skin', tone=1)
    s.leg.shade('skin', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 2, 5, 6, 6, 'b')
    k = s.kit
    k.at(-4.9, 3.4, 0, 0.8, 5.4, 4.2, '8E94A4')
    k.at(4.9, 3.4, 0, 0.8, 5.4, 4.2, '8E94A4')
    k.at(-5.2, 4.2, 0, 0.4, 3.4, 2.4, '3E4254')
    k.at(5.2, 4.2, 0, 0.4, 3.4, 2.4, '3E4254')


@humanoid('unlit_echo')
def echo(s):
    """What is left of a call: a pale outline of a person in three thin shells, one inside the next, with a flared mouth where a face would be."""
    s.ramp('air', ['E8F0FF', 'B8C8E8', '8098C0', '506088'], 'WwvV')
    s.cover('air')
    for part in (s.body, s.arm, s.leg):
        part.shade('air')
    s.body.rect('f', 1, 2, 7, 11, 'w').rect('f', 2, 3, 6, 10, 'v')
    s.head.shade('air')
    s.head.rect('f', 2, 4, 6, 7, 'V')
    k = s.kit
    k.at(0, 3.0, 4.6, 4.4, 4.4, 1.4, 'B8C8E8')
    k.at(0, 3.0, 5.6, 6.4, 6.4, 0.8, 'E8F0FF')
    k.at(0, 4.4, 0, 9.2, 9.2, 9.2, '8098C0')


@humanoid('unlit_caller')
def caller(s):
    """The one who rings. A long dark coat, a handset held to the side of the head where an ear should be and a cord that runs from it back into the coat."""
    s.ramp('coat', ['4A4E60', '363A4A', '24273A', '14161F'], 'CcdD')
    s.ramp('skin', ['C0C4D0', '9096A6', '666C7E'], 'HhJ')
    s.ramp('brass', ['E8C878', 'B8903C', '7A5A20'], 'ZzX')
    s.cover('coat')
    s.body.rect('f', 3, 1, 5, 11, 'D').vline('f', 2, 1, 11, 'z').vline('f', 5, 1, 11, 'z')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 5, 'J').rect('f', 5, 3, 7, 5, 'J')
    k = s.kit
    k.at(-5.2, 3.6, 0, 1.6, 4.8, 2.2, '24273A')
    k.at(-5.2, 6.0, 0, 2.2, 1.6, 2.6, 'B8903C')
    k.at(-5.2, 1.0, 0, 2.2, 1.6, 2.6, 'B8903C')
    k.at(-4.2, -3.0, 2.6, 0.5, 5.2, 0.5, '14161F', rot=('z', 20))


# Where they were. A floor is at y 0 and people stand at y 1.

COMMON = dict(hush='cc:unlit_hush_stone', felt='cc:unlit_dead_felt', slate='cc:unlit_coil_slate', grit='cc:unlit_static_grit', dark='black_concrete', gray='gray_concrete',
              lgray='light_gray_concrete', wool='gray_wool', bwool='black_wool', pole='stripped_dark_oak_log[axis=y]', polex='stripped_dark_oak_log[axis=x]',
              polez='stripped_dark_oak_log[axis=z]', plank='dark_oak_planks', bars='iron_bars', lamp='redstone_lamp[lit=false]', lampon='redstone_lamp[lit=true]',
              copper='copper_block', cut='cut_copper', iron='iron_block', bell='bell', note='note_block', box='jukebox', ear='sculk_sensor', skul='sculk', tile='deepslate_tiles',
              pol='polished_deepslate', chain='iron_chain', trap='iron_trapdoor[half=top,open=false]', glass='gray_stained_glass', pane='gray_stained_glass_pane',
              barrel='barrel[facing=up]', carpet='black_carpet', carpet2='gray_carpet', stair='dark_oak_stairs[facing=east]', slab='dark_oak_slab[type=bottom]', rod='lightning_rod[facing=up]',
              door='iron_door', shelf='chiseled_bookshelf[facing=south]', books='bookshelf', plate='heavy_weighted_pressure_plate', white='white_concrete')


def cable(b, a, z, role='bars'):
    """A slack line between two poles."""
    n = 6
    for i in range(n + 1):
        t = i / n
        b.set(a[0] + (z[0] - a[0]) * t, a[1] - 2 * math.sin(math.pi * t), a[2] + (z[2] - a[2]) * t, role)


def pole(b, x, z, high=9, role='pole'):
    b.fill(x, 1, z, x, high, z, role)
    b.fill(x - 2, high, z, x + 2, high, z, 'polex')
    b.set(x - 2, high + 1, z, 'iron').set(x + 2, high + 1, z, 'iron')


box = c.build('unlit_call_box', (33, 16, 25), 'a row of call boxes by the road that was a wire: each has a handset off its hook and a coin in the slot, and every one of them was dialled from the inside', **COMMON)
box.fill(0, 0, 0, 32, 0, 24, ['hush', 'hush', 'grit', 'felt'])
box.fill(0, 0, 11, 32, 0, 13, ['felt', 'slate'])
for x in range(3, 30, 6):
    box.room(x, 0, 3, x + 3, 7, 7, 'dark', 'air')
    box.fill(x + 1, 1, 3, x + 2, 3, 3, 'air').fill(x + 1, 4, 3, x + 2, 5, 3, 'glass')
    box.fill(x, 3, 5, x, 5, 5, 'glass').fill(x + 3, 3, 5, x + 3, 5, 5, 'glass')
    box.fill(x, 8, 3, x + 3, 8, 7, 'copper').fill(x + 1, 9, 4, x + 2, 9, 6, 'cut')
    box.set(x + 1, 1, 6, 'iron').set(x + 1, 2, 6, 'note').set(x + 2, 6, 5, 'chain').set(x + 2, 5, 5, 'bell')
    box.set(x + 1, 5, 6, 'lamp').set(x + 2, 5, 6, 'lamp')
pole(box, 4, 20, 11)
pole(box, 28, 20, 11)
cable(box, (4, 12, 20), (28, 12, 20))
cable(box, (4, 11, 20), (28, 11, 20))
box.fill(14, 1, 17, 18, 3, 19, 'plank').fill(15, 4, 18, 17, 4, 18, 'plank').set(16, 5, 18, 'bell').set(16, 4, 17, 'chain')
box.decay(0.04, roles=['glass', 'plank'], keep=3)
box.litter(1, 14, 31, 22, 'carpet2', 0.05)
box.loot(31, 1, 3, 'west').loot(2, 1, 22, 'east', kind='barrel')
box.note(16, 1, 20, 'Call Box Log', 'Eleven boxes and every handset is off its hook. We put them back. They were off again by morning.',
         'Coin in every slot. Nobody on our side has a coin like it. It has a number on it and the number goes up.', facing='north')

tape = c.build('unlit_tape_hut', (27, 14, 27), 'a hut of tape: every wall is a stack of reels, each one labelled with a day, and the label on the last reel is tomorrow', **COMMON)
tape.fill(0, 0, 0, 26, 0, 26, ['felt', 'felt', 'hush', 'plank'])
tape.walls(0, 1, 0, 26, 8, 26, 'books')
tape.walls(1, 1, 1, 25, 8, 25, 'shelf')
tape.fill(0, 1, 11, 0, 4, 15, 'air').fill(1, 1, 11, 1, 4, 15, 'air')
tape.fill(0, 9, 0, 26, 9, 26, ['plank', 'tile'])
tape.fill(2, 10, 2, 24, 10, 24, ['tile', 'pol'])
tape.fill(5, 11, 5, 21, 11, 21, 'pol')
for x in (6, 13, 20):
    for z in (6, 13, 20):
        tape.fill(x, 1, z, x, 6, z, 'pole')
        tape.set(x, 7, z, 'bell')
tape.litter(2, 2, 24, 24, 'carpet', 0.1)
tape.fill(11, 1, 10, 15, 1, 16, 'plank').fill(12, 2, 11, 14, 2, 15, 'box').fill(12, 3, 12, 14, 3, 14, 'note')
tape.set(13, 4, 13, 'bell')
for z in range(3, 24, 4):
    tape.fill(3, 1, z, 4, 3, z + 1, 'barrel')
    tape.fill(22, 1, z, 23, 3, z + 1, 'barrel')
tape.decay(0.05, roles=['books', 'shelf'], keep=4)
tape.loot(4, 4, 4, 'east').loot(22, 4, 22, 'west', kind='barrel')
tape.note(13, 1, 8, 'Reel Index', 'Day 1, calls in. Day 2, calls in. Day 3, calls in and one out.',
          'The last reel is marked with the date after the one on the calendar. It is not blank. We have not played it.', facing='south')

edge = c.build('unlit_the_edge', (43, 16, 43), 'the last lamp of the light that was carried here from E10: the circle it threw is still on the ground and the dark begins at its rim exactly', **COMMON)
edge.fill(0, 0, 0, 42, 0, 42, ['dark', 'dark', 'slate', 'grit'])
edge.disc(21, 0, 21, 12, ['lgray', 'lgray', 'hush', 'lgray'])
edge.disc(21, 0, 21, 4.5, ['hush', 'lgray'])
edge.disc(21, 0, 21, 14, 'felt', inner=12.6)
for ang in range(0, 360, 30):
    x, z = 21 + 11 * math.cos(math.radians(ang)), 21 + 11 * math.sin(math.radians(ang))
    edge.set(x, 1, z, 'lampon').set(x, 2, z, 'bars')
edge.fill(21, 1, 21, 21, 10, 21, 'pole')
edge.fill(19, 11, 21, 23, 11, 21, 'polex')
edge.set(19, 10, 21, 'lampon').set(23, 10, 21, 'lampon').set(21, 11, 20, 'lampon').set(21, 12, 21, 'rod')
edge.fill(30, 1, 17, 38, 12, 25, 'dark')
edge.fill(30, 1, 20, 32, 4, 22, 'air').fill(30, 4, 19, 32, 7, 23, 'air').ball(31, 8.5, 21, 1.6, 'air')
edge.decay(0.03, roles=['lgray'], keep=3)
edge.litter(1, 1, 41, 41, 'carpet', 0.02)
edge.loot(14, 1, 24, 'east').loot(26, 1, 15, 'west', kind='barrel')
edge.note(18, 1, 19, 'Subject Record', 'Copy F-10. Subject: the dark at the edge of the light in E-10. Contents not recorded.',
          'We measured the lamp pool and found it was twelve blocks across. We measured the dark and could not find where it ended. It did not seem to want us to.',
          'The lamp here is lit. We have stood in its light for an hour and nobody has been able to say what colour their hands are.', facing='east')
edge.zone('subject', 14, 1, 14, 28, 6, 28)

ringhole = c.build('unlit_silent_ring', (37, 14, 37), 'the doorway the last hand left: a ring cut clean through the ground, the width of a door, with felt laid round the lip so that nothing falling in makes a sound', **COMMON)
ringhole.fill(0, 0, 0, 36, 0, 36, ['felt', 'felt', 'felt', 'hush'])
ringhole.disc(18, 0, 18, 16, 'felt')
ringhole.disc(18, 0, 18, 6.5, 'dark', inner=4.5)
ringhole.disc(18, 1, 18, 7.6, 'felt', inner=6.4)
ringhole.disc(18, 2, 18, 7.4, 'bwool', inner=6.6)
for ang in range(0, 360, 45):
    x, z = 18 + 12 * math.cos(math.radians(ang)), 18 + 12 * math.sin(math.radians(ang))
    x, z = round(x), round(z)
    ringhole.fill(x, 1, z, x, 4, z, 'wool').set(x, 5, z, 'bwool')
for y in range(1, 5):
    ringhole.disc(18, y, 18, 15.4, 'wool', inner=14.6) if y % 2 else ringhole.disc(18, y, 18, 15.4, 'bwool', inner=14.6)
ringhole.fill(17, 1, 33, 19, 3, 36, 'air')
ringhole.set(18, 4, 32, 'bwool')
ringhole.decay(0.02, roles=['wool'], keep=4)
ringhole.loot(8, 1, 18, 'east')
ringhole.note(18, 1, 28, 'Quiet Ring', 'Nothing we dropped into it made a sound. We stopped dropping things after the pencil.',
              'The felt was already here. We did not put it down. It is cut to the hole.', facing='north')
ringhole.zone('thin', 13, 0, 13, 23, 4, 23)

post = c.build('unlit_post', (25, 12, 21), 'the camp MFLUX left: a bed, a store and a bench round a tape machine that has been set to record and has not once been stopped', **COMMON)
post.use(bed='gray_bed[facing=north,part=foot]', bed2='gray_bed[facing=north,part=head]', bench='smithing_table', bench2='grindstone[face=floor,facing=north]', stool='dark_oak_stairs[facing=west]')
post.fill(0, 0, 0, 24, 0, 20, ['felt', 'felt', 'hush', 'plank'])
post.walls(2, 1, 2, 22, 5, 18, 'bwool')
post.fill(2, 6, 2, 22, 6, 18, ['plank', 'tile'])
post.fill(10, 1, 2, 14, 4, 2, 'air')
post.fill(10, 1, 18, 14, 3, 18, 'air')
post.fill(3, 1, 3, 21, 1, 17, ['carpet', 'carpet2'])
post.set(4, 1, 4, 'lamp').set(20, 1, 16, 'lamp').set(12, 5, 10, 'chain').set(12, 4, 10, 'bell')
post.set(18, 1, 5, 'bed').set(18, 1, 6, 'bed2')
post.set(8, 1, 14, 'bench').set(9, 1, 14, 'bench2').set(8, 1, 13, 'stool')
post.fill(15, 1, 13, 16, 1, 15, 'barrel').fill(15, 2, 13, 15, 2, 14, 'barrel')
post.fill(11, 1, 9, 13, 1, 11, 'plank').set(12, 2, 10, 'box').set(12, 3, 10, 'note')
post.set(5, 4, 3, 'pane').set(19, 4, 3, 'pane')
post.zone('post', 3, 1, 3, 21, 5, 17).zone('bed', 17, 1, 5, 19, 1, 6).zone('storage', 14, 1, 12, 17, 2, 16).zone('bench', 7, 1, 12, 10, 1, 15)
post.loot(16, 2, 16, 'west').loot(4, 1, 8, 'east', kind='barrel')
post.note(12, 1, 6, 'Field Post, F10', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else. The machine on the table is recording.',
          'Do not run. Do not call out. Whatever answers is not the one you called. The bells on the door are for finding the door.', facing='south')

door = c.build('unlit_doorway', (53, 22, 53), 'the doorway where it picks up: a bare frame stood on the floor with a desk beside it, a handset off its rest and a cord that runs from the handset through the frame and on', **COMMON)
door.fill(0, 0, 0, 52, 0, 52, ['hush', 'hush', 'grit', 'felt'])
for ring_r in range(25, 0, -1):
    role = ['hush', 'felt', 'slate', 'hush'][(ring_r // 3) % 4]
    door.disc(26, 0, 26, ring_r, role)
door.disc(26, 0, 26, 22, 'dark', inner=21)
door.disc(26, 0, 26, 9, 'felt')
for y in range(1, 4):
    door.disc(26, y, 26, 25.4, ['slate', 'tile'], inner=24) if y < 3 else door.disc(26, y, 26, 25.4, 'tile', inner=23.6)
door.fill(24, 1, 0, 28, 3, 3, 'air').fill(24, 1, 49, 28, 3, 52, 'air').fill(0, 1, 24, 3, 3, 28, 'air').fill(49, 1, 24, 52, 3, 28, 'air')
for ang in range(0, 360, 30):
    x, z = 26 + 20 * math.cos(math.radians(ang)), 26 + 20 * math.sin(math.radians(ang))
    x, z = round(x), round(z)
    door.fill(x, 1, z, x, 12, z, 'pole').fill(x - 1, 12, z, x + 1, 12, z, 'polex')
for ang in range(15, 360, 30):
    x, z = 26 + 18 * math.cos(math.radians(ang)), 26 + 18 * math.sin(math.radians(ang))
    door.set(x, 1, z, 'ear')
door.fill(23, 1, 25, 23, 8, 25, 'cut').fill(29, 1, 25, 29, 8, 25, 'cut').fill(23, 9, 25, 29, 9, 25, 'copper').fill(24, 8, 25, 28, 8, 25, 'iron')
door.fill(24, 1, 25, 28, 7, 25, 'air').fill(24, 1, 24, 28, 7, 24, 'air')
door.fill(22, 1, 24, 22, 2, 26, 'iron').fill(30, 1, 24, 30, 2, 26, 'iron')
door.fill(24, 1, 30, 28, 2, 32, 'plank').fill(25, 3, 31, 27, 3, 31, 'plank')
door.set(26, 4, 31, 'note').set(25, 4, 31, 'bell').set(27, 4, 31, 'bell')
for z in range(26, 30):
    door.set(26, 1, z, 'carpet')
door.set(26, 1, 25, 'carpet')
door.fill(25, 1, 38, 27, 4, 40, 'air').fill(24, 1, 36, 28, 5, 36, 'tile').fill(24, 1, 37, 24, 5, 41, 'tile').fill(28, 1, 37, 28, 5, 41, 'tile').fill(24, 6, 36, 28, 6, 41, 'tile')
door.fill(25, 1, 37, 27, 4, 38, 'air')
door.set(25, 2, 40, 'lamp').set(27, 2, 40, 'lamp')
door.litter(3, 3, 49, 49, 'carpet', 0.02)
door.loot(26, 1, 15, 'south').loot(38, 1, 26, 'west')
door.note(26, 1, 20, 'Last Call', 'We reached the doorway after nineteen days. The phone was already ringing. We counted the rings and stopped counting at sixty.',
          'Do not pick up if it is not ringing for you. It rings for each of us in turn. We think it was ringing for the last of us when we left.', facing='south')
door.lair((26, 1, 26), (26, 1, 41))
