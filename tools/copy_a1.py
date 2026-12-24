"""Copy A1, The Morning: a neighbourhood at ten past eight. Warm gold light, bread crust, wet paving and the cream and black of a kitchen floor."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a1')
c.world(sky=0xBFD9EC, fog=0xF3EBDD, clouds=0xFFFFFF, cloud_height=300, fog_end=320, sun_at=62, daylight=1.0, stars=0.0, sunlight=0xFFEFD0, light=0x3A3630,
        music='minecraft:music.game', particle='dripping_water', chance=0.002)
c.biome('mown_lawns', grass=0x86BE58, water=0x6FB8D8, sky=0xBFD9EC, fog=0xF3EBDD, particle='dripping_water', chance=0.004, temp=0.7)
c.biome('roof_ridges', grass=0xA8B070, water=0x6FB0CC, sky=0xC8D8E8, fog=0xF0E4D4, particle='campfire_cosy_smoke', chance=0.003, temp=0.8)
c.biome('tile_floors', grass=0xC8C8A8, water=0x8CC8D8, sky=0xD0E0EC, fog=0xF6F0E6, fog_end=200, particle='cloud', chance=0.004, temp=0.9)
c.biome('bean_rows', grass=0x6AA84A, water=0x5AA0C0, sky=0xB8D4E4, fog=0xEEE8D8, particle='falling_water', chance=0.003, temp=0.6)

c.ground('striped_turf', 'lines', 0x7DB35A, accent=0x6AA148)
c.ground('roof_tile', 'scales', 0xB5543A, accent=0x8E3C2C)
c.ground('hearth_tile', 'tile', 0xE8E2D4, accent=0x2E2E34)
c.ground('wet_flag', 'grid', 0x9A9C9E, accent=0x5E7C8C)
c.ore('kettle_tin', 0xB8BCC4, 'bar', 'lump', 'ingot', host='hearth_tile')
c.ore('steamglass', 0xE4F4F8, 'shard', 'shards', 'shard', host='roof_tile')
c.ore('marmalade_amber', 0xE8A030, 'drop', 'flakes', 'gem', host='wet_flag')
c.ore('dewsilver', 0xD8E8F0, 'bead', 'twins', 'drop', host='striped_turf')
c.icon('stopped_minute_hand', 0x2E2E34, ['', '', '..........33', '.........3113', '........31123', '.......31123', '......31123', '.....31123', '....31123', '...31123', '..3k123', '..kkk23', '..kkk3', '...k'],
       k=0xC8483C)
c.food('fresh_loaf', 'loaf', 0xD89A4A, a=0xF2C878, b=0x8A5A28, c=0x6A4020)
c.food('pot_of_tea', 'kettle', 0xB8362C, a=0xE04A3C, b=0xF4F0E4, c=0x6A4A32)

knit = c.mat('ca01_knit', 'cloth', 0xE0B04A)
rose = c.mat('ca01_rose', 'cloth', 0xC98C98)
towel = c.mat('ca01_towel', 'cloth', 0xF2E8D0)
check = c.mat('ca01_check', 'cloth', 0x5E8CC0)
redenamel = c.mat('ca01_red', 'enamel', 0xB8362C)
creamenamel = c.mat('ca01_cream', 'enamel', 0xF2E8D0)
tin = c.mat('ca01_tin', 'metal', 0xB8BCC4)
brass = c.mat('ca01_brass', 'metal', 0xC8A058)
hose = c.mat('ca01_hose', 'satin', 0x4C9A48)
flour = c.mat('ca01_flour', 'clay', 0xF4F0E8)
sugar = c.mat('ca01_sugar', 'enamel', 0xF8F4EC)
warm = c.mat('ca01_warm', 'energy', 0xFFE9A0)


@model('bread_knife', grip=(8, 1), motion='greatsword')
def bread_knife(m):
    """A long serrated blade with the teeth along one edge, a round-ended tip and a handle riveted in three places."""
    haft(m, -6, 4, 1.8, 'wood_dark_oak', brass, [(-5, -3), (0, 2)])
    m.box(6.2, 4, 7.2, 9.8, 5.2, 8.8, brass)
    m.box(6.9, 5.2, 7.5, 9.2, 26, 8.5, 'steel')
    m.box(8.8, 5.2, 7.2, 9.6, 26, 8.8, 'steel')
    for i in range(10):
        m.box(5.8, 6.5 + i * 2, 7.6, 6.9, 7.5 + i * 2, 8.4, 'steel')
    m.spike(8.0, 26, 8.6, 31.5, 2.6, 'steel')
    for y in (-4, -1, 2):
        m.box(7.6, y, 6.9, 8.4, y + 0.7, 9.1, brass)
    m.box(7.7, 8, 7.4, 8.3, 22, 8.6, warm, glow=True)


@model('clothes_prop', grip=(8, 6), motion='polearm')
def clothes_prop(m):
    """A long pole with a forked head to lift a line, a peg clipped on halfway up and a sheet pinned to it that has not dried."""
    m.box(7.2, -14, 7.2, 8.8, 24, 8.8, 'wood_birch')
    m.beam((8, 22, 8), (4.6, 31, 8), 1.5, 1.5, 'wood_birch')
    m.beam((8, 22, 8), (11.4, 31, 8), 1.5, 1.5, 'wood_birch')
    m.box(6.6, 21, 6.6, 9.4, 23, 9.4, brass)
    for y, tex in ((10, redenamel), (15, creamenamel)):
        m.box(6.6, y, 7.4, 9.4, y + 1.6, 8.6, tex)
    m.box(9, 8, 7.5, 13.5, 18, 8.5, towel)
    m.box(9, 8, 7.5, 13.5, 9, 8.5, check)
    m.box(4.4, 29, 7.6, 5.8, 31, 8.4, hose)


bow('peg_bow', 'wood_birch', check, brass, accent=redenamel, length=34, style='recurve', string='white_wool')


@model('rolling_pin', grip=(8, 0), motion='hammer')
def rolling_pin(m):
    """A fat wooden barrel with a turned handle at each end. It is floured in a band round the middle and the left handle is worn pale."""
    m.cone(8, -10, -2, 1.3, 1.3, 'wood_birch', steps=1, facets=10)
    m.cone(8, -2, 0, 2.2, 3.0, brass, steps=2, facets=10)
    m.cone(8, 0, 22, 3.6, 3.6, 'wood_oak', steps=1, facets=12)
    m.cone(8, 8, 13, 3.8, 3.8, flour, steps=1, facets=12)
    m.cone(8, 22, 24, 3.0, 2.2, brass, steps=2, facets=10)
    m.cone(8, 24, 31, 1.3, 1.3, 'wood_birch', steps=1, facets=10)
    m.box(7.7, 14, 4.2, 8.3, 20, 4.5, warm, glow=True)


@model('watering_can', grip=(8, 2), motion='staff')
def watering_can(m):
    """A tin can on a short pole, a long spout running up and out to a brass rose and a handle looped over the back."""
    haft(m, -10, 10, 1.5, 'wood_dark_oak', tin, [(-9, -7), (4, 5)])
    m.cone(8, 10, 22, 5.0, 5.4, tin, steps=1, facets=12)
    m.cone(8, 22, 22.8, 5.6, 5.6, brass, steps=1, facets=12)
    m.cone(8, 21.8, 22.2, 3.4, 3.4, 'wood_dark_oak', steps=1, facets=12)
    m.beam((11.5, 14, 8), (14.5, 27, 8), 2.0, 2.0, tin)
    m.box(12.6, 26.6, 6.4, 16.4, 28.6, 9.6, brass)
    m.arc(5, 17, 6.5, 100, 260, 1.4, 1.6, brass)
    m.box(7.6, 12, 7.6, 8.4, 20, 8.4, warm, glow=True)


pickaxe('poker_pick', tin, 'wood_dark_oak', brass, accent=redenamel, length=22, style='mattock')
toolaxe('chopping_axe', tin, 'wood_birch', brass, accent=towel, length=20, style='hatchet')
shovel('scuttle_shovel', tin, 'wood_dark_oak', brass, length=24, style='square')
hoe('weeding_hook', tin, 'wood_birch', brass, length=24, style='sickle')
fishing_rod('hose_rod', 'wood_bamboo', hose, brass, accent=warm, length=36, style='reel')


@model('back_door_key', kind='block')
def back_door_key(m):
    m.ring(8, 10.5, 3.2, 1.3, 1.4, brass)
    m.box(7.3, 1.5, 7.3, 8.7, 7.5, 8.7, brass)
    m.box(8.7, 1.5, 7.0, 10.6, 2.9, 9.0, brass)
    m.box(8.7, 4.0, 7.0, 10.0, 5.2, 9.0, brass)
    m.box(7.6, 8, 7.6, 8.4, 9, 8.4, warm, glow=True)


@model('sugar_lump', kind='block')
def sugar_lump(m):
    m.box(4, 1, 4, 12, 8.4, 12, sugar)
    m.box(3.2, 1, 6, 4.2, 3.4, 9, sugar)
    m.box(11.8, 5, 5, 12.8, 7, 8, sugar)
    m.box(5, 8.4, 5.4, 8, 9.2, 8.6, flour)
    m.box(7.4, 3, 12, 8.6, 4.2, 12.4, warm, glow=True)


@model('stopped_watch', kind='block')
def stopped_watch(m):
    m.ring(8, 8, 5.4, 1.3, 2.4, brass)
    m.box(3.2, 3.2, 7.2, 12.8, 12.8, 8.8, creamenamel)
    m.box(7.6, 8, 8.8, 8.4, 11.6, 9.2, 'steel')
    m.box(5.4, 7.7, 8.8, 8, 8.4, 9.2, 'steel')
    m.box(7, 13.4, 7.2, 9, 15, 8.8, brass)
    m.ring(8, 16.4, 1.6, 0.6, 0.8, brass)
    m.box(7.7, 4.6, 8.8, 8.3, 5.6, 9.1, warm, glow=True)


icons('housecoat', pieces=('helmet', 'chestplate', 'leggings', 'boots'), main=rose, trim=towel, dark=check, accent=knit, helm='cap', top='tuft', arms='sleeves', front='sash',
      legs='full', boots='shoes')


@armor('housecoat')
def housecoat(s):
    """A knitted tea cosy with a bobble, a rose dressing gown with a rope belt and two deep pockets, striped pyjama trousers, fluffy
    slippers and a gingham tea towel hung down the back like a cape."""
    s.ramp('knit', ['F5D77A', 'E0B04A', 'B88628', '7C5A18'], 'YyZz')
    s.ramp('rose', ['E8B8B8', 'C98C98', 'A0606E', '6C3A48'], 'RrPp')
    s.ramp('blue', ['D8E8F8', '9CC4E8', '5E8CC0', '34588A'], 'KkIi')
    s.ramp('cream', ['FFF8EC', 'EADFC8', 'C4B598'], 'CcD')
    s.ramp('red', ['D8584A', 'A8362C', '6C1E1A'], 'EeF')

    h = s.head
    h.shade('knit')
    h.map('f', ['YyYyYyYy', 'ZzZzZzZz', 'EeEeEeEe', 'Yy....yY', 'Yy....yY', 'Yy....yY', 'EeEeEeEe', 'YyYyYyYy'])
    h.map('r', ['YyYyYyYy', 'ZzZzZzZz', 'EeEeEeEe', 'YyYyYyYy', 'ZzZzZzZz', 'YyYyYyYy', 'EeEeEeEe', 'YyYyYyYy'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['YyYyYyYy', 'ZzZzZzZz', 'EeEeEeEe', 'YyYyYyYy', 'ZzZzZzZz', 'YyYyYyYy', 'EeEeEeEe', 'YyYyYyYy'])
    h.map('t', ['EEEEEEEE', 'EYYYYYYE', 'EYZZZZYE', 'EYZFFZYE', 'EYZFFZYE', 'EYZZZZYE', 'EYYYYYYE', 'EEEEEEEE'])
    s.hat.map('t', ['........', '........', '..EeEe..', '..eFFe..', '..eFFe..', '..EeEe..', '........', '........'])

    b = s.body
    b.shade('rose')
    b.map('f', ['CcRrrRcC', 'RCcRRcCR', 'RrCcCcrR', 'RrrCCrrR', 'RrrrrrrR', 'EeEeEeEe', 'RrrFFrrR', 'RPPrrPPR', 'RPrrrrPR', 'RPPrrPPR', 'RrrrrrrR', 'CcCcCcCc'])
    b.map('b', ['CcCcCcCc', 'RrrPPrrR', 'RrrPPrrR', 'RrrPPrrR', 'RrrPPrrR', 'EeEeEeEe', 'RrrPPrrR', 'RrrPPrrR', 'RrrPPrrR', 'RrrPPrrR', 'RrrPPrrR', 'CcCcCcCc'])
    for face in 'rl':
        b.map(face, ['CcCc', 'RrrR', 'RrrR', 'RrrR', 'RrrR', 'EeEe', 'RrrR', 'RPPR', 'RrrR', 'RrrR', 'RrrR', 'CcCc'])
    b.map('t', ['CcCcCcCc'] * 4)
    a = s.arm
    a.shade('rose')
    for face in 'frbl':
        a.map(face, ['CcCc', 'RrrR', 'RrrR', 'RrrR', 'RrrR', 'RrrR', 'RrrR', 'RPPR', 'RrrR', 'RrrR', 'CcCc', 'CCcc'])
    a.map('t', ['RrrR'] * 4)
    w = s.waist
    w.shade('blue')
    for face in 'fb':
        w.map(face, ['EeEeEeEe', 'KkCcKkCc', 'KkCcKkCc', 'KkCcKkCc', 'KkCcKkCc', 'KkCcKkCc'], y=6)
    for face in 'rl':
        w.map(face, ['EeEe', 'KkCc', 'KkCc', 'KkCc', 'KkCc', 'KkCc'], y=6)
    g = s.leg
    g.shade('blue')
    for face in 'frbl':
        g.map(face, ['EeEe'] + ['KkCc'] * 10 + ['IiIi'])
    f = s.foot
    f.shade('rose')
    for face in 'frbl':
        f.map(face, ['RrrR', 'RCCR', 'CRRC', 'PRRP', 'pPPp', 'pppp'], y=6)
    f.map('u', ['pppp', 'pPPp', 'pPPp', 'pppp'])

    wings(s, 'blue', 'cape', lining='rose', edge='blue')
    for y in range(20):
        for x in range(10):
            both = (x // 2) % 2 == 0 and (y // 2) % 2 == 0
            either = (x // 2) % 2 == 0 or (y // 2) % 2 == 0
            s.wing.put('b', x, y, 'I' if both else 'k' if either else 'K')


# Who is about.

@humanoid('morning_leaver')
def leaver(s):
    """Somebody in a dressing gown and one slipper, caught half turned away, with a mug held out at the side."""
    s.ramp('gown', ['D8B0B8', 'B88890', '8E606C', '5E3C48'], 'GgdD')
    s.ramp('cream', ['FFF8EC', 'EADFC8', 'C4B598'], 'CcZ')
    s.ramp('skin', ['E8C8A8', 'C8A482', '9E7C5C'], 'HhJ')
    s.cover('gown')
    s.body.rect('f', 0, 0, 8, 1, 'C').rect('f', 0, 5, 8, 6, 'Z').vline('f', 4, 1, 4, 'C')
    s.arm.shade('gown', tone=1)
    s.leg.shade('gown', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').rect('f', 0, 0, 8, 2, 'd')
    k = s.kit
    k.at(0, 4.4, 0, 9.0, 1.4, 9.0, '8E606C')
    k.at(4.6, -1.2, 2.2, 2.2, 2.6, 2.2, 'EADFC8')
    k.at(4.6, -0.2, 2.2, 1.2, 0.5, 1.2, '8E606C')


@humanoid('morning_paperboy')
def paperboy(s):
    """A cap, a canvas bag across the chest packed with rolled papers and a bicycle clip on each trouser leg."""
    s.ramp('coat', ['8EA8C0', '688CA8', '466680', '2C4258'], 'CcdD')
    s.ramp('paper', ['F4F0E4', 'D8D0BC', 'AAA290'], 'PpQ')
    s.ramp('skin', ['E8C8A8', 'C8A482', '9E7C5C'], 'HhJ')
    s.cover('coat')
    s.body.rect('f', 0, 3, 8, 8, 'P').rect('f', 1, 4, 7, 5, 'Q')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.leg.rect('f', 0, 9, 4, 9, 'Q')
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 2, 'd')
    k = s.kit
    k.at(0, 4.6, 0, 9.4, 1.0, 9.4, '466680')
    k.at(0, 4.2, 4.6, 9.4, 0.6, 3.0, '2C4258')
    for i in range(4):
        k.at(-3 + i * 2, 1.0, 4.6, 1.4, 1.4, 5.0, 'F4F0E4', rot=('z', 8))


@humanoid('morning_gnome')
def gnome(s):
    """A red pointed cap, a blue coat, a long white beard that reaches the belt and a face with the paint worn off the cheeks."""
    s.ramp('coat', ['6C94D0', '4A72B0', '345090', '203468'], 'CcdD')
    s.ramp('beard', ['FFFFFF', 'E4E4E4', 'BCBCBC'], 'BbN')
    s.ramp('skin', ['F0B8A0', 'D09680', 'A87060'], 'HhJ')
    s.cover('coat')
    s.body.rect('f', 1, 0, 7, 7, 'B').rect('f', 2, 7, 6, 8, 'b').vline('f', 4, 2, 6, 'b')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 5, 8, 8, 'B').rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D')
    k = s.kit
    k.at(0, 5.6, 0, 9.4, 1.2, 9.4, 'D03828')
    k.at(0, 8.0, 0, 7.0, 3.2, 7.0, 'D03828')
    k.at(0, 11.0, 0, 4.0, 3.0, 4.0, 'D03828')
    k.at(0, 13.4, 0, 1.6, 2.4, 1.6, 'D03828', rot=('z', 14))


@humanoid('morning_caller')
def caller(s):
    """Tall, in a good grey coat, with a folded umbrella over one arm and the other hand lifted to knock."""
    s.ramp('coat', ['A8A8AC', '84848A', '5C5C64', '38383E'], 'CcdD')
    s.ramp('shirt', ['FFFFFF', 'DCDCE4', 'B0B0BC'], 'SsZ')
    s.ramp('skin', ['E8C8A8', 'C8A482', '9E7C5C'], 'HhJ')
    s.cover('coat')
    s.body.rect('f', 3, 0, 5, 7, 'S').vline('f', 4, 1, 7, 'Z')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 2, 'd').rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D')
    s.face('skin', ink='skin:2', mouth='frown')
    s.head.hline('f', 5, 2, 6, 'skin:2').dots('f', 'skin:1', (1, 6), (6, 6), (2, 7), (5, 7))
    s.body.line('f', 3, 0, 1, 4, 'C').line('f', 4, 0, 6, 4, 'c').line('f', 1, 6, 3, 11, 'd').line('f', 6, 6, 4, 11, 'D')
    s.body.dots('f', 'D', (2, 5), (5, 5)).hline('f', 11, 0, 8, 'd')
    s.arm.rect('b', 1, 3, 3, 5, 'd').hline('f', 10, 0, 4, 'S').dots('f', 'c', (0, 5), (3, 6))
    s.leg.line('f', 0, 5, 3, 6, 'd').hline('f', 11, 0, 4, 'D')
    k = s.kit
    k.at(0, 5.0, 0, 10.0, 0.8, 10.0, '38383E')
    k.at(0, 8.8, 0, 6.2, 7.6, 6.2, '38383E')
    k.at(0, 6.0, 0, 6.6, 1.2, 6.6, 'F0B848')
    k.at(0, 12.8, 0, 7.0, 0.8, 7.0, '4A4A54')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_morning  # noqa: E402

places_morning.draw(c)
