"""Copy 63, Stopped Storm: a storm held still the second before it hit the camp. Bruise slate and cloud white with the yellow of a bolt, rain pale as a window."""

import math
import random

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('63')
c.world(sky=0x3C4560, fog=0x5A6680, clouds=0x9AA6C0, cloud_height=300, fog_start=30, fog_end=260, sun_at=78, daylight=0.62, stars=0.0, sunlight=0xE4ECFF, light=0x232C44,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='electric_spark', chance=0.0015)
c.biome('glass_grove', grass=0x66708A, water=0x4A5E8A, sky=0x3A4262, fog=0x59627E, particle='electric_spark', chance=0.004, temp=0.5)
c.biome('bead_moor', grass=0x6C8A86, foliage=0x7C9C94, water=0x5C88B0, sky=0x46587A, fog=0x667C94, particle='end_rod', chance=0.003, temp=0.6)
c.biome('thunderheads', grass=0xA8B0C8, water=0x7C8CB8, sky=0x56648A, fog=0x8090AC, fog_end=200, particle='cloud', chance=0.004, temp=0.4)
c.biome('windwrack', grass=0x8C8470, water=0x5A6A80, sky=0x4A4A58, fog=0x6A6A74, particle='ash', chance=0.004, temp=0.5)

c.ground('storm_slate', 'strata', 0x3C4560, accent=0x58648A, second=0x262C44)
c.ground('cloud_bank', 'swirl', 0xE6EBF6, accent=0xC4CEE4, second=0xFFFFFF)
c.ground('bolt_glass', 'shards', 0xF6EEA0, accent=0xFFFFFF, second=0xC8A830)
c.ground('held_water', 'bubbles', 0x6EA6DA, accent=0xBFE2FF, second=0x3E72B0)
c.ore('stillwater', 0x8CCCF8, 'ring', 'beads', 'drop', host='storm_slate')
c.ore('fulgurite', 0xFFE45C, 'wire', 'crust', 'shard', host='storm_slate')
c.ore('thunderhead', 0xF2F4FF, 'clump', 'lump', 'cube', host='cloud_bank')
c.ore('pausestone', 0xB48CFF, 'eye', 'block', 'disc', host='storm_slate')
c.icon('unlanded_bolt', 0xFFEE88, ['', '.....22222', '....2111123', '...2111123', '..2111123', '..221112223', '....221123', '.....2111233', '....211123', '...211123', '..2111233', '.2111233', '..22123', '...2113', '....213', '.....23'])
c.food('held_tea', 'kettle', 0xD89C54, a=0xE8B070, b=0xB87838, c=0x8A5628)
c.food('soft_hail', 'egg', 0xE4F0FC, a=0xFFFFFF, b=0xBCD4EC, c=0x8CB0D8)

cloudm = c.mat('c63_cloud', 'enamel', 0xEEF2FA)
slatem = c.mat('c63_slate', 'satin', 0x3A4258)
rainm = c.mat('c63_rain', 'crystal', 0xBFE4FF)
voltm = c.mat('c63_volt', 'energy', 0xFFF0A0)
brass = c.mat('c63_brass', 'metal', 0xB8946A)
oilskin = c.mat('c63_oilskin', 'leather', 0xC8A040)
tin = c.mat('c63_tin', 'metal', 0xA8B0BC)
team = c.mat('c63_tea', 'crystal', 0xC47C34)
hailm = c.mat('c63_hail', 'crystal', 0xE0F0FF)


@model('lull_blade', grip=(8, 1), motion='greatsword')
def lull_blade(m):
    """A long grey blade with a single drop hung past the point, a short bolt-shaped guard and a grip wrapped in oilskin."""
    haft(m, -6, 4, 1.7, oilskin, slatem, [(-5, -3), (0, 2)])
    m.beam((5.0, 4.4, 8), (8.0, 5.6, 8), 1.4, 1.8, brass)
    m.beam((8.0, 5.6, 8), (11.0, 4.4, 8), 1.4, 1.8, brass)
    m.blade(5.4, 26.6, 3.8, 1.6, 1.4, cloudm, steps=7, edge=rainm, fuller=(voltm, True))
    m.box(7.7, 8, 7.7, 8.3, 24, 8.3, voltm, glow=True)
    m.crystal(8, 28.2, 31, 0.8, hailm, tip=0.5, facets=6)
    m.box(7.85, 26.8, 7.85, 8.15, 28.2, 8.15, rainm)


@model('thread_lance', grip=(8, 6), motion='polearm')
def thread_lance(m):
    """A dark shaft with a needle of glass for a head and a line along it that goes on a long way past the point, with three beads strung."""
    m.box(7.2, -12, 7.2, 8.8, 19, 8.8, slatem)
    for y in (-8, 2, 12):
        m.box(6.8, y, 6.8, 9.2, y + 1, 9.2, brass)
    m.box(6.8, 3, 6.8, 9.2, 9, 9.2, oilskin)
    m.crystal(8, 19, 26, 1.4, rainm, tip=0.15, facets=6)
    m.box(7.95, 26, 7.95, 8.05, 31.6, 8.05, rainm)
    for y in (27.2, 29.6):
        m.box(7.3, y, 7.3, 8.7, y + 1.4, 8.7, hailm)
    m.box(9.4, -4, 7.7, 9.7, 19, 8.3, rainm)
    for y in (0, 8, 15):
        m.box(9.1, y, 7.4, 10, y + 1.2, 8.6, hailm)


bow('hung_bow', rainm, slatem, brass, accent=cloudm, glow=voltm, length=36, style='recurve', string='white_wool')


@model('hail_maul', grip=(8, 0), motion='hammer')
def hail_maul(m):
    """A cluster of hail on a long handle: one big stone with smaller ones frozen on it, a collar of brass and a lit seam through the middle."""
    haft(m, -8, 14, 1.8, slatem, oilskin, [(-7, -5)], cap=brass, bands=(10,), band=brass)
    m.box(4.5, 14, 4.5, 11.5, 15.4, 11.5, brass)
    m.box(3.4, 15.4, 3.4, 12.6, 25, 12.6, hailm)
    m.box(4.4, 25, 4.4, 11.6, 27, 11.6, hailm)
    for x, y, z in ((2.2, 18, 7), (12.2, 20, 6.4), (7, 22, 12.2), (6.6, 16.4, 2.4), (11.6, 24.2, 11.2), (3.6, 25.4, 3.8)):
        m.box(x, y, z, x + 2.6, y + 2.6, z + 2.6, rainm)
    m.box(3.2, 19.8, 3.2, 12.8, 20.8, 12.8, cloudm)
    m.box(7.4, 15.4, 3.2, 8.6, 25.4, 3.4, voltm, glow=True)


@model('forecast_rod', grip=(8, 2), motion='staff')
def forecast_rod(m):
    """A weather vane on a pole: a ring where the arrow would be with a bolt held still inside it, and the tail of the vane behind."""
    haft(m, -10, 14, 1.5, slatem, oilskin, [(-9, -6), (4, 6)], cap=brass, bands=(10,), band=brass)
    m.ring(8, 22, 6.2, 1.2, 1.6, brass, segs=16)
    m.beam((9.0, 27.0, 8), (6.4, 22.4, 8), 1.2, 1.2, voltm, glow=True)
    m.beam((6.4, 22.4, 8), (9.4, 22.4, 8), 1.2, 1.2, voltm, glow=True)
    m.beam((9.4, 22.4, 8), (7.0, 17.4, 8), 1.2, 1.2, voltm, glow=True)
    m.box(1.2, 21.4, 7.4, 4, 22.6, 8.6, cloudm)
    m.box(12, 21.4, 7.4, 17, 23.6, 8.6, cloudm)
    m.crystal(8, 28.2, 31, 0.8, hailm, tip=0.4, facets=6)
    m.cone(8, 12, 15.5, 2.4, 1.4, brass, steps=2)


pickaxe('waiting_pick', rainm, 'wood_dark_oak', brass, accent=cloudm, glow=voltm, length=22, style='straight')
toolaxe('hail_axe', hailm, 'wood_dark_oak', brass, accent=cloudm, length=21, style='hatchet')
shovel('drip_spade', rainm, 'wood_birch', brass, length=24, style='scoop')
hoe('dry_hoe', 'steel', 'wood_dark_oak', brass, length=24, style='hoe')
fishing_rod('tether_rod', 'wood_bamboo', rainm, brass, accent=voltm, length=36, style='reel')


@model('held_cup', kind='block')
def held_cup(m):
    m.cone(8, 1, 8, 3.6, 4.4, tin, steps=4)
    m.box(11.6, 3, 7.2, 13.2, 6, 8.8, tin)
    m.box(12.4, 3, 6.8, 13.6, 4.2, 9.2, tin)
    m.crystal(8, 8, 9.5, 2.0, team, tip=0.3)
    m.box(7.2, 9.5, 7.2, 8.8, 12, 8.8, team)
    m.box(7.4, 12.6, 7.4, 8.6, 14, 8.6, team)
    m.box(7.5, 14.8, 7.5, 8.5, 15.6, 8.5, team)


@model('spare_second', kind='block')
def spare_second(m):
    m.cone(8, 2, 3.6, 5.6, 5.6, brass, steps=1, facets=14)
    m.cone(8, 3.6, 4.8, 4.8, 4.8, cloudm, steps=1, facets=14)
    m.box(7.6, 4.8, 7.6, 8.4, 9.4, 8.4, slatem)
    m.box(7.6, 4.8, 7.6, 11.4, 5.6, 8.4, slatem)
    m.box(7.6, 9.2, 7.6, 8.4, 10, 8.4, voltm, glow=True)
    m.box(6.8, 6, 7.4, 9.2, 7.4, 8.6, hailm)


@model('held_gust', kind='block')
def held_gust(m):
    m.cone(8, 1, 4, 4.2, 5.2, rainm, steps=3)
    m.cone(8, 4, 9, 5.2, 3.2, rainm, steps=4)
    m.box(6.6, 9, 6.6, 9.4, 11, 9.4, brass)
    m.box(7.2, 11, 7.2, 8.8, 12, 8.8, oilskin)
    m.arc(8, 5.6, 3.0, 20, 340, 0.9, 0.9, cloudm, segs=10)
    m.box(7.4, 5, 7.4, 8.6, 6.2, 8.6, voltm, glow=True)


@model('stormhold_helmet', kind='worn', gui=ICON_VIEW)
def stormhold_helmet(m):
    """A hood of dark slate under a flat anvil of cloud, with a few strands of rain hanging from the rim and two lit eyes in the shade."""
    m.box(0.8, 2.6, 0.8, 15.2, 11.2, 15.2, slatem)
    m.box(3.0, 4.6, 0.5, 13.0, 10.0, 1.0, 'steel')
    m.box(4.0, 6.6, 0.3, 6.2, 8.2, 0.7, voltm, glow=True)
    m.box(9.8, 6.6, 0.3, 12.0, 8.2, 0.7, voltm, glow=True)
    m.box(-1.8, 11.2, -1.8, 17.8, 12.8, 17.8, cloudm)
    m.box(0.4, 12.8, 0.4, 15.6, 15.6, 15.6, cloudm)
    m.box(3.0, 15.6, 3.0, 13.0, 17.2, 13.0, cloudm)
    for x in (-1.2, 2.6, 6.4, 9.8, 13.6, 17.0):
        m.box(x, 7.4 - (x % 3), -1.4, x + 0.6, 11.2, -0.8, rainm)
    m.box(7.6, 12.8, -1.9, 8.4, 14.4, -1.6, voltm, glow=True)


@model('stormhold_chestplate', kind='worn', gui=ICON_VIEW)
def stormhold_chestplate(m):
    """Dark slate with a bolt across the breast, a great puff of cloud on each shoulder and the cape of rain hanging stiff behind."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, slatem)
    m.box(3.8, 2.4, 5.2, 12.2, 3.9, 10.8, brass)
    for x0, x1 in ((0.2, 4.6), (11.4, 15.8)):
        m.box(x0, 9.4, 4.4, x1, 14.2, 11.6, cloudm)
        m.box(x0 - 0.6, 10.2, 5.0, x1 + 0.6, 13.4, 11.0, cloudm)
        m.box(x0 + 0.5, 14.2, 5.2, x1 - 0.5, 16.2, 10.8, cloudm)
    m.beam((6.2, 12.2, 4.9), (9.4, 9.4, 4.9), 1.1, 0.5, voltm, glow=True)
    m.beam((9.4, 9.4, 4.9), (6.6, 7.4, 4.9), 1.1, 0.5, voltm, glow=True)
    m.beam((6.6, 7.4, 4.9), (9.2, 4.4, 4.9), 1.1, 0.5, voltm, glow=True)
    for i, x in enumerate((4.4, 6.0, 7.6, 9.2, 10.8)):
        m.box(x, 0.4 + (i % 2) * 1.6, 10.8, x + 0.8, 13, 11.5, rainm)


icons('stormhold', pieces=('leggings', 'boots'), main=slatem, trim=cloudm, dark=oilskin, accent=rainm, lit=voltm, legs='full', boots='tall')


@armor('stormhold')
def stormhold(s):
    """A hood of dark slate under a flat anvil of cloud, a bolt in yellow across the breast, white puffs of cloud on both shoulders and
    behind a cape of rain that stopped: strands of different lengths with a bead on each, frozen stiff and pale as a window."""
    s.ramp('slate', ['6A7494', '4A5478', '313A5A', '1A2038'], 'KkdD')
    s.ramp('cloud', ['FFFFFF', 'E6ECF8', 'BCC8E0', '8E9CC0'], 'CcnN')
    s.ramp('volt', ['FFFCD0', 'FFE860', 'D2A818', '86660C'], 'YyjJ')
    s.ramp('rain', ['F2FCFF', 'C0E6F8', '86B8DE', '4E86B6'], 'RrqQ')
    s.ramp('oil', ['D8B050', 'B08C34', '7C6020'], 'OoX')

    h = s.head
    h.shade('slate')
    h.map('f', ['kkkkkkkk', 'kddddddk', 'kdDDDDdk', 'kDYDDYDk', 'kDDDDDDk', 'kdDDDDdk', 'kkddddkk', 'kKkddkKk'])
    h.map('r', ['kkkkkkkk', 'kdddddkk', 'kdddddkk', 'kddddddk', 'kdddddkk', 'kdddddkk', 'kkddddkk', 'kKkkkkKk'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['kkkkkkkk', 'kddddddk', 'kddYYddk', 'kdYYddqk'.replace('q', 'd'), 'kddYYddk', 'kdddddyk'.replace('y', 'd'), 'kkddddkk', 'kKkkkkKk'])
    h.map('t', ['CcCcCcCc'] * 8)
    # The anvil: a flat sheet of cloud over the brow, sagging at the front and the sides, with rain hanging from its rim.
    s.hat.map('f', ['CCCCCCCC', 'CcCnCcCn', 'nNnRnNnR', 'R.r.R.q.', '........', '........', '........', '........'])
    s.hat.map('r', ['CCCCCCCC', 'CcCnCcCn', 'nNnNnNnN', '.r..R...', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['CCCCCCCC', 'CcCnCcCn', 'nNnNnNnN', 'r..R..r.', '........', '........', '........', '........'])
    s.hat.map('t', ['CCCCCCCC', 'CcCCCcCC', 'CCCnCCCC', 'CCCCCCnC', 'CnCCCCCC', 'CCCCcCCC', 'CCcCCCnC', 'CCCCCCCC'])

    b = s.body
    b.shade('slate')
    b.map('f', ['CcCnCnCc', 'KkkkkkkK', 'kddddYYk', 'kdddYYdk', 'kddYYddk', 'kdYYYYdk', 'kdddYYdk', 'kddYYddk', 'kdddddYk', 'kddddddk', 'jJjJjJjJ', 'kdddddDk'])
    b.map('b', ['CcCnCnCc', 'KkkkkkkK', 'RrRrRrRr', 'RqRqRqRq', 'kddddddk', 'kddddddk', 'kddddddk', 'kddddddk', 'kddddddk', 'kddddddk', 'jJjJjJjJ', 'kdddddDk'])
    for face in 'rl':
        b.map(face, ['CcCn', 'Kkkd', 'kddd', 'kddd', 'kddd', 'kddd', 'kddd', 'kddd', 'kddd', 'kddd', 'jJjJ', 'kddD'])
    b.map('t', ['CcCnCnCc', 'CcCCCCnC', 'CnCCcCCC', 'nNnNnNnN'])
    a = s.arm
    a.shade('slate')
    for face in 'frbl':
        a.map(face, ['CcCn', 'CCcn', 'CcnN', 'nnNN', 'NNNN', 'kddd', 'kdDd', 'kddd', 'kkdd', 'KkkD', 'jJjJ', 'kddD'])
    a.map('t', ['CcCn', 'CCcn', 'CcnN', 'nnNN'])
    a.map('u', ['kddd', 'kDDd', 'kDDd', 'kddd'])
    w = s.waist
    w.shade('slate')
    for face in 'fb':
        w.map(face, ['jJjJjJjJ', 'kddYYddk', 'kdYddYdk', 'kddddddk', 'kkddddkk', 'KKkkkkKK'], y=6)
    w.map('r', ['jJjJ', 'kddd', 'kddd', 'kddd', 'kkdd', 'KKkk'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('slate')
    for face in 'frbl':
        g.map(face, ['jJjJ', 'kddd', 'kddd', 'kRdd', 'kddd', 'kddR', 'kddd', 'kRdd', 'kddd', 'kddd', 'CcCn', 'CnNN'])
    f = s.foot
    f.shade('cloud')
    for face in 'frbl':
        f.map(face, ['CcCn', 'CCcn', 'CcnN', 'nnNN', 'KkkK', 'DDDD'], y=6)
    f.map('f', ['CcCn', 'CCcn', 'RcnR', 'nnNN', 'KkkK', 'DDDD'], y=6)
    f.map('u', ['DDDD', 'DkkD', 'DkkD', 'DDDD'])

    # The cape: strands of every length hanging from one yoke, a bead of white on each and a drop at the foot, the inside lined dark.
    lens = [20, 15, 19, 12, 17, 13, 20, 14, 18, 16]
    copykit.armor_tool.WING_SHAPES['rain'] = [''.join('#' if y < lens[x] else '.' for x in range(10)) for y in range(20)]
    wings(s, 'rain', 'rain', lining='slate', edge='rain')
    k = s.wing
    for x, ln in enumerate(lens):
        for y in range(ln):
            if y < 4:
                ch = 'R' if y == 0 else 'r' if x % 2 else 'q'
            elif y == ln - 1:
                ch = 'R'
            elif y % 5 == 2:
                ch = 'R'
            else:
                ch = 'r' if x % 2 == 0 else 'q'
            k.put('b', x, y, ch)
            k.put('f', 9 - x, y, 'k' if y % 4 else 'K')


# Who is still out there.

@humanoid('stoppedstorm_camper')
def camper(s):
    """A camper caught mid-step in a yellow oilskin coat gone stiff with the wet, the hood up and a tin cup held out with the tea standing above it."""
    s.ramp('coat', ['D4B04C', 'B08C34', '86681E', '5A4412'], 'CcdD')
    s.ramp('rain', ['F2FCFF', 'C0E6F8', '86B8DE', '4E86B6'], 'RrqQ')
    s.ramp('skin', ['D8D0C4', 'B0A89C', '847E74'], 'Hhj')
    s.cover('coat')
    s.body.rect('f', 0, 0, 8, 1, 'R').vline('f', 3, 2, 12, 'D').vline('f', 4, 2, 12, 'D').rect('f', 1, 8, 2, 9, 'R')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['RrRr', 'CCCC', '____', '____', '____', '____', '____', '____', '____', 'RrRr', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 2, 'C').rect('f', 0, 0, 1, 7, 'C').rect('f', 7, 0, 8, 7, 'C')
    s.head.rect('f', 2, 4, 3, 5, 'D').rect('f', 5, 4, 6, 5, 'D').hline('f', 6, 3, 5, 'j')
    k = s.kit
    k.at(0, 4.4, 0, 9.6, 1.4, 9.6, 'D4B04C')
    k.at(-6.4, -1.2, 3.0, 2.6, 2.2, 2.6, 'A8B0BC')
    for dx, dy in ((0, 1.2), (0.2, 3.0), (0.6, 4.8), (0.2, 6.6)):
        k.at(-6.4 + dx, dy, 3.0, 1.0, 1.2, 1.0, 'C47C34')
    k.at(-6.2, 9.0, 3.0, 3.2, 2.8, 3.2, 'C47C34')


@humanoid('stoppedstorm_dripper')
def dripper(s):
    """A figure in a long grey slicker with a great drop of water for a head, held round the skull and drawn up to a point at the top, still falling."""
    s.ramp('coat', ['9CA6B8', '78849C', '4E5A74', '2E3850'], 'CcdD')
    s.ramp('rain', ['F2FCFF', 'C0E6F8', '86B8DE', '4E86B6'], 'RrqQ')
    s.ramp('skin', ['C8D4E0', '9CAABC', '748294'], 'Hhj')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').rect('f', 0, 9, 8, 10, 'R')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 2, 3, 3, 4, 'D').rect('f', 5, 3, 6, 4, 'D').hline('f', 6, 3, 5, 'j')
    k = s.kit
    k.at(0, 0, 0, 10.8, 10.8, 10.8, '86B8DE')
    k.at(0, 0, 0, 9.4, 9.4, 9.4, 'C0E6F8')
    k.at(0, 6.2, 0, 6.0, 2.8, 6.0, '86B8DE')
    k.at(0, 8.2, 0, 3.2, 2.2, 3.2, '86B8DE')
    k.at(0, 9.9, 0, 1.2, 2.2, 1.2, 'C0E6F8')
    k.at(3.4, 3.0, 5.6, 1.4, 1.4, 1.4, 'F2FCFF')


@humanoid('stoppedstorm_forecaster')
def forecaster(s):
    """The one who stayed at the board: a black coat buttoned to the chin, a flat cap and an umbrella held open above the head at no height at all, with a bolt in the other hand."""
    s.ramp('coat', ['4C546C', '363E56', '222840', '12162A'], 'CcdD')
    s.ramp('shirt', ['F4F4F8', 'D0D4E0', '9CA4B8'], 'SsZ')
    s.ramp('skin', ['D8D0C8', 'B0A8A0', '847E78'], 'Hhj')
    s.cover('coat')
    s.body.rect('f', 3, 0, 5, 3, 'S').vline('f', 4, 3, 12, 'D').rect('f', 0, 10, 8, 11, 'Z')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CCcc', '____', '____', '____', '____', '____', '____', '____', '____', '____', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 1, 'D').rect('f', 2, 3, 3, 4, 'D').rect('f', 5, 3, 6, 4, 'D').hline('f', 6, 3, 5, 'j')
    k = s.kit
    k.at(0, 4.2, 0, 9.4, 0.8, 9.4, '222840')
    k.at(0, 5.0, 0, 8.2, 0.8, 8.2, '363E56')
    k.at(0, 7.4, 0, 0.5, 4.4, 0.5, '4C546C')
    for i, r in enumerate((13.0, 10.6, 7.4, 4.0)):
        k.at(0, 9.0 + i * 0.8, 0, r, 0.8, r, 'C8D0E4' if i % 2 else 'E8ECF8')
    k.at(0, 12.4, 0, 0.8, 1.4, 0.8, 'FFE860')
    k.at(6.4, -1.0, 1.4, 1.0, 4.8, 1.0, 'FFE860', rot=('z', 24))
    k.at(7.6, 2.4, 1.4, 1.0, 3.2, 1.0, 'FFE860', rot=('z', -22))


import places_stoppedstorm  # noqa: E402

places_stoppedstorm.draw(c)
