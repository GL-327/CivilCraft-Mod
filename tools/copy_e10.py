"""Copy E10, Lamplit: the one lamp on the last island in D10. Only what a lamp lights is there. Ground forms round whatever light is carried and goes back to dark behind it."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e10')
c.world(sky=0x030306, fog=0x040406, fog_start=0, fog_end=26, sun_at=180, daylight=0.0, stars=0.0, sunlight=0x000000, light=0x000000, block_light=0xFFC070,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='ash', chance=0.002)
c.biome('wick_fields', grass=0x6E7C44, water=0x2A3A48, sky=0x030306, fog=0x0A0803, fog_end=24, particle='ash', chance=0.004, temp=0.6)
c.biome('oil_marsh', grass=0x3A4030, water=0x14161C, sky=0x020204, fog=0x040505, fog_end=15, particle='smoke', chance=0.003, temp=0.7)
c.biome('glass_downs', grass=0x7C8C70, water=0x2A4058, sky=0x030410, fog=0x060812, fog_end=36, particle='end_rod', chance=0.002, temp=0.4)
c.biome('moth_heath', grass=0xB8B09A, water=0x30303C, sky=0x04030A, fog=0x0C0A0E, fog_end=19, particle='white_ash', chance=0.005, temp=0.5)

c.ground('lamplit_turf', 'moss', 0x5E7038, accent=0x3C4A28, second=0x84965A)
c.ground('lamplit_loam', 'speckle', 0x4A3A2C, accent=0x6B5844, second=0x2E241B)
c.ground('lamplit_cinder', 'crackle', 0x2C2B30, accent=0x6A4424, second=0x141418)
c.ground('lamplit_scalecrust', 'scales', 0xD9D2C0, accent=0xEFE9DA, second=0xB3AB96)
c.ore('lamplit_wickstone', 0xF0D890, 'wire', 'lump', 'rod', host='lamplit_loam')
c.ore('lamplit_oilsilver', 0xA8B4C8, 'flake', 'twins', 'coil', host='lamplit_cinder')
c.ore('lamplit_mantleglass', 0xFFE7A0, 'shard', 'shards', 'gem', host='tuff')
c.ore('lamplit_mothdust', 0xEDE4D4, 'bead', 'beads', 'disc', host='lamplit_scalecrust')
c.icon('lamplit_wing_scale', 0xEDE6D2, ['.......22', '......2112', '.....211112', '....2111k112', '...21111k1123', '...2111k11123', '..21111k111223', '..2111k1112233', '..2111k1112334',
                                          '...211k112334', '...2211k12334', '....22k12334', '.....2k234', '......k23', '.......k'], k=0x6A5C40)
c.food('lamplit_night_tea', 'kettle', 0xC9A04A, a=0xFFE7A0, b=0x6A5030, c=0x3A2A18)
c.food('lamplit_candle_cake', 'cake', 0xE8DCB8, a=0xFFC24A, b=0x7A5A38, c=0xFFFFFF)

brass = c.mat('le10_brass', 'metal', 0xC9A04A)
glass = c.mat('le10_glass', 'crystal', 0xF2D9A0)
flame = c.mat('le10_flame', 'energy', 0xFFC24A)
scale = c.mat('le10_scale', 'scales', 0xE8E0CC)
soot = c.mat('le10_soot', 'satin', 0x2A2622)
wickm = c.mat('le10_wick', 'cloth', 0xD8CDB0)
oil = c.mat('le10_oil', 'enamel', 0x1C1A22)
wing = c.mat('le10_wing', 'feather', 0xF3EEDD)


@model('lamplit_long_wick', grip=(8, 1))
def long_wick(m):
    """A braided wick as long as an arm, set in a brass burner collar with a lamp handle and burning at the tip."""
    haft(m, -6, 4, 1.8, 'wood_spruce', brass, [(-5, -3.4)], cap=brass)
    m.box(4.4, 4, 6.6, 11.6, 5.6, 9.4, brass)
    m.cone(8, 5.6, 9, 3.2, 1.8, brass, steps=2)
    for i in range(9):
        x = 8 + math.sin(i * 0.9) * 1.1
        y = 9 + i * 2.1
        m.box(x - 1.4, y, 7.0, x + 1.4, y + 2.3, 9.0, wickm)
        m.box(x - 0.5, y - 0.1, 6.7, x + 0.5, y + 2.4, 9.3, 'wood_birch')
    m.box(6.8, 27.6, 7, 9.2, 29.6, 9, flame, glow=True)
    m.box(7.3, 29.6, 7.3, 8.7, 31.6, 8.7, flame, glow=True)


@model('lamplit_wick_knife', grip=(8, 1), motion='dagger')
def wick_knife(m):
    """A trimming knife with a hooked blade and a snuffer cup for a guard, the kind kept on a lamplighter's belt."""
    haft(m, -5, 2, 1.5, 'wood_spruce', brass, [(-4, -2.6)], cap=brass)
    m.cone(8, 2, 6.4, 3.8, 1.2, brass, steps=3, facets=10)
    m.blade(6.4, 19, 2.4, 0.6, 1.0, 'steel', steps=6, lean=1.8, edge=brass)
    m.box(9.2, 18.4, 7.5, 11.6, 19.8, 8.5, 'steel')
    m.box(10.6, 16.6, 7.5, 11.6, 19, 8.5, 'steel')


@model('lamplit_hanging_hook', grip=(8, 0), motion='axe')
def hanging_hook(m):
    """A lamplighter's pole with a J of iron at the head and a small caged lamp swinging from the hook."""
    haft(m, -8, 20, 1.6, 'wood_spruce', brass, [(-7, -3), (6, 10)], cap=brass)
    m.arc(11, 22, 4.2, -90, 200, 1.5, 1.7, 'steel')
    m.box(12.8, 14.6, 7.2, 15.4, 19, 8.8, 'steel')
    m.box(12.4, 12, 7, 15.8, 14.6, 9, brass)
    m.box(13, 9.2, 7.2, 15.2, 12, 8.8, glass)
    m.box(13.5, 9.6, 7.5, 14.7, 11.4, 8.5, flame, glow=True)


@model('lamplit_mantle_staff', grip=(8, -13), motion='staff')
def mantle_staff(m):
    """A staff topped with a gas lamp: a brass burner, a glass globe with the white mantle glowing inside and a hood over it."""
    haft(m, -10, 10, 1.5, 'wood_spruce', brass, [(-9, -6)], cap=brass)
    m.cone(8, 10, 13.4, 2.6, 3.8, brass, steps=2)
    m.box(4.6, 13.4, 4.6, 11.4, 22, 11.4, glass)
    m.box(6.2, 15, 6.2, 9.8, 20, 9.8, flame, glow=True)
    for x0, z0 in ((4.2, 4.2), (10.4, 4.2), (4.2, 10.4), (10.4, 10.4)):
        m.box(x0, 13.4, z0, x0 + 1.4, 22, z0 + 1.4, brass)
    m.cone(8, 22, 26, 4.4, 1.2, brass, steps=3)
    m.rod(8, 26, 30, 2.0, brass)


bow('lamplit_bullseye_bow', brass, 'wood_spruce', soot, accent=wickm, glow=flame, length=38, style='recurve')

pickaxe('lamplit_snuff_pick', 'steel', 'wood_spruce', brass, accent=soot, length=24, style='mattock')
toolaxe('lamplit_trimmer', 'steel', 'wood_spruce', brass, accent=wickm, length=22, style='broad')
shovel('lamplit_oil_spade', brass, 'wood_spruce', soot, length=26, style='scoop')
hoe('lamplit_tinder_hoe', 'steel', 'wood_spruce', brass, accent=wickm, length=26, style='scythe')
fishing_rod('lamplit_dipper_rod', 'wood_bamboo', brass, soot, accent=flame, length=34, style='reel')


@model('lamplit_hand_lamp', kind='block')
def hand_lamp(m):
    m.box(5, 1, 5, 11, 2, 11, brass)
    m.box(5.4, 2, 5.4, 10.6, 10, 10.6, glass)
    m.box(6.8, 3, 6.8, 9.2, 8, 9.2, flame, glow=True)
    for x0, z0 in ((4.8, 4.8), (10, 4.8), (4.8, 10), (10, 10)):
        m.box(x0, 1.6, z0, x0 + 1.2, 10.4, z0 + 1.2, brass)
    m.cone(8, 10.4, 13, 5.6, 1.6, brass, steps=2)
    m.rod(8, 13, 14.4, 1.4, brass)
    m.arc(8, 15.6, 2.8, 0, 360, 0.8, 0.8, brass)


@model('lamplit_spare_wick', kind='block')
def spare_wick(m):
    for i in range(5):
        m.rod(8, 1 + i * 1.6, 2.7 + i * 1.6, 10 - i * 1.5, wickm if i % 2 else 'wood_birch')
    m.box(10.5, 1, 4, 14, 3, 5.2, brass)
    m.rod(8, 9, 12, 1.4, wickm)


@model('lamplit_matchbook', kind='block')
def matchbook(m):
    m.box(3.5, 1, 6, 12.5, 3, 10, soot)
    m.box(3.5, 3, 6, 12.5, 4.4, 10, brass)
    for i in range(6):
        m.box(4.2 + i * 1.4, 4.4, 7.4, 5.2 + i * 1.4, 8.4, 8.6, 'wood_birch')
        m.box(4.2 + i * 1.4, 8.4, 7.2, 5.2 + i * 1.4, 9.6, 8.8, flame, glow=True)


@model('lamplit_lamplighter_helmet', kind='worn', gui=ICON_VIEW)
def lamplighter_helmet(m):
    """A glass lantern worn whole over the head: a brass collar, four corner posts, a flame standing where the face would be and a ring to carry it by."""
    m.box(1.4, 2.6, 1.4, 14.6, 4.6, 14.6, brass)
    m.box(2.2, 4.6, 2.2, 13.8, 12.6, 13.8, glass)
    m.box(5.8, 5.2, 5.8, 10.2, 10, 10.2, flame, glow=True)
    m.box(6.8, 10, 6.8, 9.2, 12, 9.2, flame, glow=True)
    for x0, z0 in ((1.6, 1.6), (13, 1.6), (1.6, 13), (13, 13)):
        m.box(x0, 4.6, z0, x0 + 1.4, 12.8, z0 + 1.4, brass)
    m.cone(8, 12.8, 16.6, 7.6, 2.8, brass, steps=3)
    m.rod(8, 16.6, 19, 2.2, brass)
    m.arc(8, 21.4, 2.8, 0, 360, 0.9, 0.9, brass)


@model('lamplit_lamplighter_chestplate', kind='worn', gui=ICON_VIEW)
def lamplighter_chestplate(m):
    """A long coat of overlapping pale wing scales, buttoned in brass and worn with a lamp's chain across the chest."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, soot)
    for row in range(5):
        for col in range(4):
            x = 4.2 + col * 1.9 + (row % 2) * 0.95
            y = 2.8 + row * 2.1
            m.box(x, y, 4.9, min(x + 1.9, 12.2), y + 2.0, 5.6, scale)
    m.box(3.6, 11.4, 4.8, 12.4, 13.6, 11.2, scale)
    for x0, x1 in ((0.2, 4.4), (11.6, 15.8)):
        m.box(x0, 10.2, 4.6, x1, 12.4, 11.4, scale)
        m.box(x0 + 0.4, 12.4, 4.8, x1 - 0.4, 13.2, 11.2, wing)
    m.box(7.6, 3.4, 4.6, 8.4, 11.4, 5.0, brass)
    m.box(4.8, 9, 4.5, 11.4, 9.6, 5.0, brass)
    m.box(9.4, 4.4, 4.2, 11.2, 6.6, 5.0, glass)
    m.box(9.8, 4.8, 4.4, 10.8, 6.0, 4.9, flame, glow=True)


@model('lamplit_lamplighter_leggings', kind='worn', gui=ICON_VIEW)
def lamplighter_leggings(m):
    """A belt with a brass hook at the left hip for hanging a lamp from, and a small lamp hanging from it."""
    m.box(3.2, 11, 5.4, 12.8, 14, 10.6, soot)
    m.box(3.2, 11.2, 5.2, 12.8, 12.2, 10.8, brass)
    for x0, x1 in ((3.4, 7.3), (8.7, 12.6)):
        m.box(x0, 1, 5.8, x1, 11, 10.2, scale)
        for y in (3, 6.2, 9):
            m.box(x0 - 0.2, y, 5.5, x1 + 0.2, y + 0.8, 10.5, soot)
    m.box(12.8, 9.4, 7.4, 14.2, 11, 8.6, brass)
    m.box(13.4, 7.6, 7.4, 14.2, 9.6, 8.6, brass)
    m.box(12.8, 5.2, 7, 15, 7.6, 9, brass)
    m.box(13, 2.4, 7.2, 14.8, 5.2, 8.8, glass)
    m.box(13.3, 2.8, 7.5, 14.5, 4.4, 8.5, flame, glow=True)


icons('lamplit_lamplighter', pieces=('boots',), main=scale, trim=brass, dark=soot, accent=glass, lit=flame, boots='shoes')


@armor('lamplit_lamplighter')
def lamplighter(s):
    """A glass lantern for a head with a flame standing in it, a long coat of pale scales with a ragged moth's wing behind it and a hook at the hip."""
    s.ramp('scale', ['FFFDF2', 'E9E1CB', 'C9BFA4', '9C927A'], 'AaBb')
    s.ramp('brass', ['F0D07A', 'C9A04A', '8A6A28', '54401A'], 'CcdD')
    s.ramp('glass', ['FFF1B8', 'F5D26C', 'C99A38'], 'GgH')
    s.ramp('soot', ['4A443C', '2E2A26', '1A1714'], 'SsY')
    s.dot('L', 0xFFE070)
    s.dot('M', 0xFFFFE8)

    def scales(w, h, phase=0):
        rows = []
        for y in range(h):
            row = ''
            for x in range(w):
                cell = (x + ((y // 2 + phase) % 2)) % 2
                top = y % 2 == 0
                row += ('A' if top else 'a') if cell == 0 else ('a' if top else 'B')
            rows.append(row)
        return rows

    h = s.head
    h.shade('glass')
    for face in 'frbl':
        h.rect(face, 0, 0, 8, 1, 'C').rect(face, 0, 7, 8, 8, 'd').vline(face, 0, 0, 8, 'c').vline(face, 7, 0, 8, 'c')
    for face in 'frl':
        h.rect(face, 3, 2, 5, 6, 'L').rect(face, 3, 3, 4, 5, 'M')
    h.rect('b', 3, 2, 5, 6, 'g')
    h.rect('t', 0, 0, 8, 8, 'c').rect('t', 2, 2, 6, 6, 'C').rect('t', 3, 3, 5, 5, 'd')
    b = s.body
    b.shade('scale')
    b.map('f', scales(8, 9) + ['CCCCCCCC', 'SsSSsSSs', 'SYSSYSSY'])
    b.map('b', scales(8, 9, 1) + ['CCCCCCCC', 'SsSSsSSs', 'SYSSYSSY'])
    for face in 'rl':
        b.map(face, scales(4, 9, 1) + ['CccD', 'SsSS', 'SYSY'])
    b.rect('f', 4, 3, 5, 9, 'C').rect('f', 5, 4, 7, 6, 'G').rect('f', 5, 5, 6, 6, 'M')
    b.rect('t', 0, 0, 8, 4, 'A')
    a = s.arm
    a.shade('scale')
    for face in 'frbl':
        a.map(face, scales(4, 9) + ['CccD', 'SsSS', 'SYSY'])
    a.map('t', ['AaaB', 'AaaB', 'AaaB', 'BbbB'])
    w = s.waist
    w.shade('scale')
    for face in 'fb':
        w.map(face, scales(8, 6, 1), y=6)
    for face in 'rl':
        w.map(face, scales(4, 6, 1), y=6)
    w.hline('f', 0, 0, 8, 'c').hline('f', 1, 0, 8, 'C').rect('f', 7, 1, 8, 3, 'c')
    g = s.leg
    g.shade('scale')
    for face in 'frbl':
        g.map(face, scales(4, 9, 1) + ['SsSS', 'CccD', 'SYSY'])
    f = s.foot
    f.shade('soot')
    for face in 'frbl':
        f.map(face, ['SssS', 'SsYS', 'SssS', 'CccD', 'SssS', 'YYYY'], y=6)
    f.map('f', ['SssS', 'SsYS', 'SssS', 'CccD', 'SssS', 'YYYY'], y=6)
    f.map('u', ['YSSY', 'SYYS', 'SYYS', 'YSSY'])

    lens = [19, 20, 19, 17, 15, 17, 18, 16, 13, 9]
    copykit.armor_tool.WING_SHAPES['moth'] = [''.join('#' if (y < 3 or y < lens[x]) else '.' for x in range(10)) for y in range(20)]
    wings(s, 'scale', 'moth', lining='soot', edge='brass')
    k = s.wing
    for ring in ((5, 8), (6, 8), (7, 8), (4, 9), (8, 9), (4, 10), (8, 10), (5, 11), (6, 11), (7, 11)):
        k.put('b', ring[0], ring[1], 'c')
    k.put('b', 5, 9, 'g').put('b', 6, 9, 'L').put('b', 7, 9, 'g').put('b', 5, 10, 'g').put('b', 6, 10, 'M').put('b', 7, 10, 'g')
    for x in range(10):
        for y in range(3, lens[x]):
            if (x * 3 + y * 2) % 7 == 0:
                k.put('b', x, y, 'B')


# Who is still out there.

@humanoid('lamplit_snuffer')
def snuffer(s):
    """A tall figure in a black coat with a brass snuffer cup in place of a head, holding a long pole with a bell on the end."""
    s.ramp('coat', ['4A443C', '2E2A26', '1A1714', '0C0A08'], 'KkJj')
    s.ramp('cup', ['F0D07A', 'C9A04A', '8A6A28'], 'PpQ')
    s.cover('coat')
    s.body.rect('f', 3, 2, 5, 10, 'P').rect('f', 1, 9, 7, 10, 'p')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('cup')
    s.head.rect('f', 2, 3, 6, 6, 'Q')
    k = s.kit
    k.at(0, 5.6, 0, 8.6, 3.4, 8.6, 'C9A04A')
    k.at(0, 8.6, 0, 3.2, 3.0, 3.2, 'C9A04A')
    k.at(0, 11, 0, 1.2, 2.0, 1.2, '8A6A28')
    k.at(5.4, -2, 3.4, 0.8, 16, 0.8, '5A3A1C')
    k.at(5.4, 6.8, 3.4, 2.6, 2.6, 2.6, 'C9A04A')


@humanoid('lamplit_oil_moth')
def oil_moth(s):
    """A small pale moth walking upright, soft and dusty, with feathered feelers, a wide pair of wings and eyes that catch the light."""
    s.ramp('fur', ['F6F0E0', 'DCD2BA', 'B4A98C', '867C64'], 'WwvV')
    s.ramp('eye', ['FFF4C0', 'F0C040'], 'Ee')
    s.cover('fur')
    s.body.rect('f', 0, 3, 8, 4, 'v').rect('f', 0, 7, 8, 8, 'v').vline('f', 4, 0, 12, 'V')
    s.arm.shade('fur', tone=1)
    s.leg.shade('fur', tone=2)
    s.head.shade('fur')
    s.head.rect('f', 1, 3, 3, 5, 'E').rect('f', 5, 3, 7, 5, 'E').rect('f', 2, 4, 3, 5, 'e').rect('f', 5, 4, 6, 5, 'e')
    k = s.kit
    k.at(-1.6, -5.4, 0, 0.8, 5, 0.8, 'B4A98C', rot=('z', 24))
    k.at(1.6, -5.4, 0, 0.8, 5, 0.8, 'B4A98C', rot=('z', -24))
    k.at(-6.2, 4.4, 2.6, 7.4, 8.4, 0.6, 'DCD2BA', rot=('z', 14))
    k.at(6.2, 4.4, 2.6, 7.4, 8.4, 0.6, 'DCD2BA', rot=('z', -14))


@humanoid('lamplit_outsider')
def outsider(s):
    """A person standing just outside the light: flat grey and a little too tall, with no face and the outline a lamp would give it from behind."""
    s.ramp('grey', ['5A5A62', '40404A', '2A2A32', '14141A'], 'OoPq')
    s.cover('grey')
    s.body.rect('f', 0, 0, 8, 12, 'o')
    s.arm.shade('grey', tone=1)
    s.leg.shade('grey', tone=2)
    s.head.shade('grey')
    k = s.kit
    k.at(0, -6.4, 0, 6.4, 1.2, 6.4, '2A2A32')
    k.at(0, 4.4, 0, 5.4, 1.0, 5.4, '14141A')


# Where they were. A floor is at y 0 and people stand at y 1.

COMMON = dict(turf='cc:lamplit_turf', loam='cc:lamplit_loam', cinder='cc:lamplit_cinder', crust='cc:lamplit_scalecrust', stone='stone_bricks', cracked='cracked_stone_bricks',
              mossy='mossy_stone_bricks', wall='stone_brick_wall', slab='stone_brick_slab[type=bottom]', slabt='stone_brick_slab[type=top]', deep='deepslate_bricks',
              dark='black_concrete', ash='gray_concrete', pale='white_concrete', plank='spruce_planks', beam='stripped_spruce_log[axis=x]', beamz='stripped_spruce_log[axis=z]',
              post='stripped_spruce_log[axis=y]', fence='spruce_fence', lamp='lantern', hang='lantern[hanging=true]', soul='soul_lantern', on='candle[candles=3,lit=true]',
              off='candle[candles=3,lit=false]', c1='candle[candles=1,lit=false]', chain='iron_chain[axis=y]', bars='iron_bars', clear='glass', pane='glass_pane',
              amber='orange_stained_glass', ambp='orange_stained_glass_pane', gold='yellow_stained_glass', sea='sea_lantern', barrel='barrel[facing=up]', cauldron='cauldron',
              wool='white_wool', gwool='light_gray_wool', web='cobweb', copper='copper_block', ccopper='cut_copper', carpet='light_gray_carpet', bone='bone_block',
              quartz='smooth_quartz', rod='end_rod[facing=up]', hay='hay_block', books='bookshelf', stair='stone_brick_stairs[facing=east,half=bottom]',
              stairw='stone_brick_stairs[facing=west,half=bottom]', chair='spruce_stairs[facing=west,half=bottom]', table='spruce_slab[type=bottom]')


def lamppost(b, x, y, z, height=3, lit=True):
    """A stone post with a lantern on it, or the stub of a candle when the lamp is out."""
    b.fill(x, y, z, x, y + height - 1, z, 'wall')
    b.set(x, y + height, z, 'lamp' if lit else 'off')


def person(b, ox, oz, y, role='air'):
    """The outline of somebody standing, seen from above: a head, wide shoulders, a body and two feet."""
    b.disc(ox, y, oz - 5, 1.7, role)
    b.fill(ox - 3, y, oz - 3, ox + 3, y, oz - 2, role)
    b.fill(ox - 1, y, oz - 1, ox + 1, y, oz + 3, role)
    b.fill(ox - 2, y, oz + 4, ox - 1, y, oz + 6, role).fill(ox + 1, y, oz + 4, ox + 2, y, oz + 6, role)
    b.fill(ox - 4, y, oz - 2, ox - 4, y, oz + 2, role).fill(ox + 4, y, oz - 2, ox + 4, y, oz + 2, role)


store = c.build('lamplit_oil_store', (31, 24, 21), 'the oil store: a long shed of barrels and hooks where every lamp for the path was filled, with a ledger that ends the day the oil did', **COMMON)
store.fill(0, 0, 0, 30, 0, 20, ['stone', 'stone', 'cracked', 'loam'])
store.walls(1, 1, 1, 29, 9, 19, ['stone', 'mossy', 'stone', 'cracked'])
store.fill(2, 1, 2, 28, 1, 18, 'plank')
for x in range(1, 30, 4):
    store.fill(x, 1, 1, x, 9, 1, 'post').fill(x, 1, 19, x, 9, 19, 'post')
store.fill(1, 10, 1, 29, 10, 19, ['plank', 'beam'])
store.gable(1, 11, 1, 29, 19, 'spruce_stairs', ridge='beam', end='plank', axis='x')
store.fill(14, 1, 1, 16, 4, 1, 'air').fill(14, 1, 19, 16, 4, 19, 'air')
for z in (6, 10, 14):
    for x in (1, 29):
        store.fill(x, 3, z, x, 5, z + 1, 'pane')
for x in range(3, 28, 6):
    store.fill(x, 1, 3, x + 2, 2, 5, 'barrel').fill(x, 3, 3, x + 1, 3, 4, 'barrel')
    store.fill(x, 1, 15, x + 2, 2, 17, 'barrel')
store.fill(3, 1, 9, 27, 1, 11, 'dark').fill(3, 1, 9, 27, 1, 9, 'slab').fill(3, 1, 11, 27, 1, 11, 'slab')
store.fill(4, 1, 10, 26, 1, 10, 'cinder')
for x in range(4, 27, 3):
    store.set(x, 9, 6, 'chain').set(x, 8, 6, 'hang').set(x, 9, 14, 'chain').set(x, 8, 14, 'hang')
for x in range(3, 28, 4):
    store.fill(x, 6, 2, x, 8, 2, 'chain')
    store.set(x, 5, 2, 'hang')
store.set(1, 1, 4, 'cauldron').set(1, 1, 16, 'cauldron')
store.decay(0.04, roles=['stone', 'mossy', 'cracked'], keep=2)
store.litter(2, 2, 28, 18, 'carpet', 0.04)
store.loot(28, 2, 3, 'west').loot(2, 4, 3, 'east', kind='barrel').loot(15, 2, 17, 'north', kind='barrel')
store.note(15, 1, 3, 'Oil Ledger', 'Barrels out: nine hundred and four. Lamps filled: four hundred and one. Lamps lit: four hundred and one. The path takes what it takes.',
           'The last entry is for a barrel that was only half full. The entry says the path will have to make do. It does not say whether it did.', facing='south')

line = c.build('lamplit_lamp_line', (11, 11, 71), 'the path of lamps the people sent lit as they went, a post every six blocks, burning, then guttering, then the last one out and nothing after it', **COMMON)
line.fill(0, 0, 0, 10, 0, 56, ['stone', 'stone', 'cracked', 'slab'])
line.fill(3, 0, 0, 7, 0, 56, ['slab', 'stone', 'cracked'])
for n, z in enumerate(range(3, 57, 6)):
    fade = n / 9.0
    for x in (1, 9):
        line.fill(x, 1, z, x, 3, z, 'wall')
        line.set(x, 4, z, 'lamp' if fade < 0.45 else 'on' if fade < 0.7 else 'off' if fade < 0.9 else 'c1')
    if fade < 0.45:
        line.set(5, 1, z + 3, 'on')
line.disc(5, 0, 63, 3.2, ['stone', 'cracked', 'loam'])
line.disc(5, 0, 68, 1.6, ['cracked', 'loam'])
line.set(5, 1, 62, 'cauldron').set(3, 1, 64, 'barrel').set(8, 1, 61, 'c1').set(7, 1, 64, 'off')
line.fill(4, 1, 61, 6, 1, 61, 'carpet')
line.decay(0.05, roles=['stone', 'slab'], keep=0, seed=3)
line.litter(1, 1, 9, 56, 'carpet', 0.02)
line.loot(3, 1, 64, 'east', kind='barrel')
line.note(5, 1, 59, 'Path Log', 'One lamp each six paces. We counted the paces. We counted them again at the tenth post and the number was the same.',
          'The oil ran out at the fiftieth. We left the lamp lit anyway. Past it the path went on and was not lit.', facing='north')

roost = c.build('lamplit_moth_roost', (21, 39, 21), 'a tall hollow tower nests in pale dust: a lamp tower the moths took, every window out but one at the top, the one they are all still flying at', **COMMON)
roost.disc(10, 0, 10, 10, ['crust', 'stone', 'cracked'])
roost.tower(10, 1, 33, 10, 7, ['stone', 'mossy', 'cracked', 'crust'], inside='air')
roost.tower(10, 34, 36, 10, 5, ['stone', 'cracked'], inside='air')
roost.disc(10, 37, 10, 6, 'slab')
roost.disc(10, 33, 10, 6, ['stone', 'cracked'], inner=0)
roost.fill(9, 1, 2, 11, 4, 3, 'air')
for k in range(0, 90):
    a = math.radians(k * 8)
    roost.set(10 + 5.4 * math.cos(a), 1 + k // 3, 10 + 5.4 * math.sin(a), 'slab')
    roost.set(10 + 4.4 * math.cos(a), 1 + k // 3, 10 + 4.4 * math.sin(a), 'slab')
for y in (7, 14, 21, 28):
    for ang in range(0, 360, 60):
        roost.set(10 + 6 * math.cos(math.radians(ang + y * 7)), y, 10 + 6 * math.sin(math.radians(ang + y * 7)), 'pane')
for y in (6, 13, 20, 27):
    for ang in range(0, 360, 90):
        px, pz = 10 + 5.6 * math.cos(math.radians(ang + y * 11)), 10 + 5.6 * math.sin(math.radians(ang + y * 11))
        roost.ball(px, y + 1, pz, 2.1, ['wool', 'gwool', 'wool'], squash=0.6)
for y in range(5, 32, 3):
    for ang in range(20, 360, 120):
        roost.set(10 + 6.3 * math.cos(math.radians(ang + y * 5)), y, 10 + 6.3 * math.sin(math.radians(ang + y * 5)), 'web')
for ang in range(0, 360, 90):
    for y in range(34, 36):
        roost.set(10 + 4.6 * math.cos(math.radians(ang + 45)), y, 10 + 4.6 * math.sin(math.radians(ang + 45)), 'air')
roost.fill(8, 34, 8, 12, 34, 12, 'air').fill(8, 33, 8, 12, 33, 12, 'slab')
roost.set(10, 34, 10, 'lamp')
roost.litter(3, 3, 17, 17, 'wool', 0.1)
roost.decay(0.03, roles=['stone', 'mossy', 'cracked'], keep=4, seed=7)
roost.loot(13, 1, 6, 'west', kind='barrel').loot(10, 34, 6, 'south')
roost.note(10, 1, 14, 'Roost Note', 'They came for the lamps. Every lamp in the tower is out except the top one and they are all in the top room, beating at the glass.',
           'Do not go up with a lit lamp. Go up with the light covered and put it on the sill when you are over them.', facing='north')

boss = c.build('lamplit_the_brightest', (55, 46, 55), 'the brightest light in the copy, a lamp tower with a lens the size of a room, where the Moth comes to beat out whatever shines most', **COMMON)
boss.fill(0, 0, 0, 54, 0, 54, 'dark')
for ring in range(26, 0, -1):
    boss.disc(27, 0, 27, ring, ['stone', 'cracked', 'crust', 'stone'][(ring // 3) % 4])
boss.disc(27, 0, 27, 20, 'ash', inner=19)
boss.disc(27, 0, 27, 10, 'stone', inner=9)
boss.disc(27, 0, 27, 4, 'crust')
for y in range(1, 3):
    boss.disc(27, y, 27, 26.5, ['stone', 'mossy', 'cracked'], inner=25)
for ang in range(0, 360, 20):
    if ang % 90:
        boss.set(27 + 26 * math.cos(math.radians(ang)), 3, 27 + 26 * math.sin(math.radians(ang)), 'slab')
boss.fill(25, 1, 52, 29, 4, 54, 'air').fill(24, 1, 49, 30, 5, 49, 'stone').fill(24, 1, 50, 24, 5, 54, 'stone').fill(30, 1, 50, 30, 5, 54, 'stone').fill(24, 6, 49, 30, 6, 54, 'stone')
boss.fill(25, 1, 49, 29, 4, 51, 'air')
# The way down stands in the south gate. The others are for whoever comes to fight.
boss.ways(27, 27, (22, 158, 202, 338), 25, 27, 'copper', 'lamp')
boss.set(25, 2, 53, 'lamp').set(29, 2, 53, 'lamp')
boss.tower(27, 1, 34, 7, 4, ['stone', 'cracked', 'stone', 'mossy'], inside='air')
boss.fill(26, 1, 10, 28, 3, 11, 'air')
for y in (36, 37, 38, 39):
    boss.tower(27, y, y, 7, 5 if y in (36, 39) else 4.4, ['gold', 'clear', 'amber'], inside='air')
boss.ball(27, 37.5, 7, 3.4, 'sea')
boss.disc(27, 40, 7, 6, 'copper')
boss.disc(27, 41, 7, 4, ['ccopper', 'copper'])
boss.fill(27, 42, 7, 27, 44, 7, 'rod')
boss.fill(27, 35, 7, 27, 35, 7, 'stone')
for ang in range(0, 360, 45):
    px, pz = 27 + 21 * math.cos(math.radians(ang)), 27 + 21 * math.sin(math.radians(ang))
    lamppost(boss, round(px), 1, round(pz), height=4, lit=(ang // 45) % 2 == 0)
for ang in range(22, 360, 90):
    px, pz = 27 + 12 * math.cos(math.radians(ang)), 27 + 12 * math.sin(math.radians(ang))
    boss.ball(px, 2, pz, 2.2, 'cinder', squash=0.6)
    boss.set(px, 3, pz, 'off')
boss.decay(0.03, roles=['stone', 'mossy', 'cracked'], keep=2, seed=11)
boss.litter(3, 3, 51, 51, 'carpet', 0.02)
boss.loot(27, 1, 15, 'south').loot(40, 1, 28, 'west')
boss.note(27, 1, 41, 'Lens Log', 'The moth came at dusk. It did not circle the lamp. It stood in front of it and beat its wings until the lamp was out and the ground under it was gone.',
          'It does not go for the dark. It goes for whatever is brightest. Carry a light or do not. Both are a choice.', facing='north')
boss.lair((27, 1, 27), (27, 1, 52))

lamp = c.build('lamplit_the_lamp', (31, 16, 31), 'the one lamp on the last island, a floor the size of a room with a chair and a table and a lamp that is lit, in a dark that goes all the way round', **COMMON)
lamp.disc(15, 0, 15, 11, ['stone', 'turf', 'cracked', 'turf'])
lamp.disc(15, 0, 15, 8, ['stone', 'cracked', 'slab'], inner=7)
lamp.disc(15, 0, 15, 2.5, 'crust')
for y in range(1, 5):
    lamp.set(15, y, 15, 'wall')
lamp.set(15, 5, 15, 'sea')
lamp.fill(14, 5, 15, 14, 5, 15, 'wall').fill(16, 5, 15, 16, 5, 15, 'wall')
lamp.set(14, 6, 15, 'amber').set(16, 6, 15, 'amber').set(15, 6, 14, 'amber').set(15, 6, 16, 'amber').set(15, 6, 15, 'sea').set(15, 7, 15, 'slab')
lamp.set(13, 5, 15, 'amber').set(17, 5, 15, 'amber').set(15, 5, 13, 'amber').set(15, 5, 17, 'amber')
lamp.set(11, 1, 12, 'chair').set(12, 1, 12, 'table').set(13, 1, 12, 'table')
lamp.set(18, 1, 17, 'c1').set(19, 1, 17, 'off').set(9, 1, 16, 'cauldron')
lamp.decay(0.06, roles=['stone', 'cracked', 'turf'], keep=0, seed=4)
lamp.litter(5, 5, 25, 25, 'carpet', 0.03)
lamp.loot(17, 1, 12, 'west')
lamp.note(13, 2, 12, 'Subject Record', 'Copy E-10. Subject: the one lamp on the last island in D-10. Lit.',
          'The island was the size of a room. It had a chair and a lamp and a table with nothing on it. The lamp was lit when the tunnel was poured and it has not been out since.',
          'We took the chair. The lamp would not come with it. The dark is only ever as far as the light is not.', facing='south')
lamp.zone('subject', 12, 1, 12, 18, 7, 18)

thin = c.build('lamplit_outside', (37, 14, 37), 'the edge of the light, and a patch just past it where a lamp shows nothing, in the shape of somebody who was standing there to be lit', **COMMON)
thin.disc(12, 0, 18, 11, ['stone', 'turf', 'cracked'])
thin.disc(12, 0, 18, 8, 'slab', inner=7)
lamppost(thin, 12, 1, 18, height=4)
thin.fill(23, 0, 8, 36, 0, 28, 'dark')
thin.fill(23, 0, 8, 36, 0, 28, ['dark', 'dark', 'ash'])
person(thin, 29, 17, 0, 'air')
thin.fill(22, 0, 17, 23, 0, 19, 'cracked')
thin.set(22, 1, 16, 'off').set(22, 1, 20, 'c1').set(6, 1, 22, 'cauldron')
thin.decay(0.05, roles=['stone', 'cracked'], keep=0, seed=6)
thin.loot(9, 1, 22, 'east', kind='barrel')
thin.note(16, 1, 20, 'Edge Note', 'We walked out as far as the lamp went. At the edge there was somebody standing just out of the light. We held the lamp up and the light went through them and lit nothing.',
          'The place where they stood is bare floor in the shape of them. We tried filling it. It will not take.', facing='east')
thin.zone('thin', 24, 0, 9, 34, 0, 25)

post = c.build('lamplit_post', (23, 12, 19), 'the camp MFLUX left in the lee of a lamp post: a bed, a store, a bench and a rule pinned up about oil', **COMMON)
post.use(bed='gray_bed[facing=north,part=foot]', bed2='gray_bed[facing=north,part=head]', bench='smithing_table', bench2='grindstone[face=floor,facing=north]')
post.fill(0, 0, 0, 22, 0, 18, ['stone', 'stone', 'cracked', 'plank'])
post.walls(2, 1, 2, 20, 4, 16, ['plank', 'plank', 'stone', 'mossy'])
post.fill(2, 5, 2, 20, 5, 16, ['plank', 'beam'])
post.fill(10, 1, 2, 12, 3, 2, 'air').fill(10, 1, 16, 12, 3, 16, 'air')
post.fill(3, 2, 2, 4, 3, 2, 'ambp').fill(17, 2, 2, 18, 3, 2, 'ambp')
post.set(5, 4, 5, 'hang').set(17, 4, 12, 'hang').set(11, 4, 9, 'hang')
post.fill(3, 1, 6, 4, 1, 6, 'barrel').fill(3, 1, 8, 4, 1, 8, 'barrel').fill(3, 2, 6, 3, 2, 6, 'barrel')
post.set(18, 1, 13, 'bed').set(18, 1, 14, 'bed2').fill(16, 1, 14, 17, 1, 14, 'carpet')
post.set(15, 1, 4, 'bench').set(16, 1, 4, 'bench2').set(14, 1, 4, 'chair')
post.fill(8, 1, 12, 9, 1, 12, 'table').set(7, 1, 12, 'chair')
lamppost(post, 21, 1, 9, height=4)
post.litter(3, 3, 19, 15, 'carpet', 0.04)
post.loot(6, 1, 12, 'east').loot(5, 1, 7, 'east', kind='barrel')
post.note(11, 1, 3, 'Field Post, E10', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
          'Rule one: hang a lamp before you go. Rule two: hang another. Ground that is lit long enough stays. Ground that is not, does not.', facing='south')
post.zone('post', 3, 1, 3, 19, 4, 15)
post.zone('bed', 18, 1, 13, 18, 1, 14)
post.zone('storage', 3, 1, 6, 4, 2, 8)
post.zone('bench', 15, 1, 4, 16, 1, 4)
