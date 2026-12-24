"""Copy 52, Cold Fire: the stove crew's camp, where the fire is blue and gives off cold and the ice is warm to hold. Cast iron black, flame blue, and the amber of ice that burns."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('52')
c.world(sky=0x7A8FB0, fog=0x9FB2CC, clouds=0xC8D4E4, cloud_height=300, fog_end=290, sun_at=80, daylight=0.78, stars=0.0, sunlight=0xDCE8FF, light=0x2A3448,
        music='minecraft:music.game', particle='white_ash', chance=0.003)
c.biome('blue_burn', grass=0x3A4A66, water=0x2A4A7A, sky=0x586C94, fog=0x6A82AA, particle='soul_fire_flame', chance=0.006, temp=0.1)
c.biome('snowchar_wood', grass=0xDDE4EE, water=0x7A98B8, sky=0x8EA0BC, fog=0xB4C2D6, particle='snowflake', chance=0.01, temp=0.0)
c.biome('glass_flames', grass=0xE8C080, water=0xC8884A, sky=0xA09AB0, fog=0xC0B0B8, particle='end_rod', chance=0.003, temp=0.3)
c.biome('steam_glacier', grass=0xCFE6F0, water=0x9CC8DC, sky=0xA8BCD0, fog=0xD0DCE8, fog_end=170, particle='cloud', chance=0.012, temp=0.2)

c.ground('cinder_snow', 'speckle', 0xD8DEE8, accent=0x30343E)
c.ground('blue_cinder', 'crackle', 0x15284A, accent=0x5CC8FF, second=0xC8F4FF)
c.ground('scald_ice', 'ice', 0xC4E6F4, accent=0xFFA860, second=0xFFE8CC)
c.ground('flame_glass', 'shards', 0xFFA23C, accent=0xFFEAA0, second=0xD8561C)
c.ore('frostcoal', 0x6AB0E0, 'cube', 'lump', 'ingot', host='cinder_snow')
c.ore('ashice', 0x6C7480, 'ring', 'flakes', 'bead', host='scald_ice')
c.ore('pilot_blue', 0x3CB4FF, 'drop', 'curl', 'gem', host='flame_glass')
c.ore('emberlack', 0xE04A2A, 'leaf', 'crust', 'plate', host='cinder_snow')
c.icon('grate_door', 0x5C6578, ['', '....11111111', '...1222222223', '...12bbbbbb23', '...12bkbkbb23', '...12bbbbbb23', '...1222222223', '...1233333323', '...12k2222k23',
                                '...1222222223', '...1222222h23', '...1233333323', '...12k2222k23', '...1222222223', '...4444444444'], b=0x7CD0FF, k=0x20242E, h=0xFFC070)
c.food('cold_toast', 'loaf', 0xB8C4D0, a=0xE8F0F8, b=0x7C8AA0, c=0x3A4458)
c.food('scald_lolly', 'skewer', 0xDCEAF4, a=0xFFB070, b=0xFFE8D0, c=0x8A6A4A)

iron = c.mat('c52_iron', 'metal', 0x5B6474)
soot = c.mat('c52_soot', 'satin', 0x1E222C)
rust = c.mat('c52_rust', 'metal', 0xB8643A)
iced = c.mat('c52_ice', 'ice', 0xD6EEF8)
amber = c.mat('c52_amber', 'crystal', 0xFFA040)
flame = c.mat('c52_flame', 'energy', 0x58B8FF)
coat = c.mat('c52_coat', 'cloth', 0x6A6A74)
charred = 'wood_charred'


@model('pilot_blade', grip=(8, 1), motion='greatsword')
def pilot_blade(m):
    """A strip of stove iron with a slot cut down it and the pilot burning in the slot. The guard is a pair of door hinges."""
    haft(m, -6, 4, 1.8, charred, rust, [(-5, -3), (0, 2)])
    m.box(4.2, 4, 7, 11.8, 5.4, 9, rust)
    m.box(3.4, 4.4, 7.3, 4.6, 6.4, 8.7, soot)
    m.box(11.4, 4.4, 7.3, 12.6, 6.4, 8.7, soot)
    m.box(6.4, 5.4, 7.2, 9.6, 30, 8.8, iron)
    m.box(9.6, 6, 7.5, 10.4, 28, 8.5, soot)
    m.box(5.8, 8, 7.4, 6.4, 27, 8.6, soot)
    m.box(7.4, 8, 6.9, 8.6, 27, 9.1, flame, glow=True)
    m.box(6.8, 30, 7.3, 9.2, 31, 8.7, iron)
    m.box(7.4, 31, 7.5, 8.6, 32, 8.5, iron)
    for y in (7, 28.5):
        m.box(6.6, y, 6.9, 7.2, y + 0.7, 9.1, rust)


@model('frost_poker', grip=(8, 0), motion='dagger')
def frost_poker(m):
    """A fire poker: a long iron rod with a hook bent on the end, rime on the shaft and a ring on the handle."""
    m.ring(8, -9, 2.4, 0.9, 0.9, rust, segs=10)
    haft(m, -6, 3, 1.4, charred, soot, [(-5, -3.6), (-1, 0.4)])
    m.box(7.3, 3, 7.3, 8.7, 22, 8.7, iron)
    m.box(7.1, 10, 7.1, 8.9, 14, 8.9, iced)
    m.box(7.0, 16, 7.0, 9.0, 18, 9.0, iced)
    m.beam((8, 21, 8), (11, 24.5, 8), 1.2, 1.2, iron)
    m.beam((11, 24.5, 8), (12.6, 21.5, 8), 1.1, 1.1, iron)
    m.box(12.0, 20.4, 7.6, 13.2, 21.8, 8.4, flame, glow=True)
    m.box(6.6, 3, 6.6, 9.4, 4, 9.4, rust)


bow('grate_bow', iron, soot, rust, accent=rust, glow=flame, length=36, style='recurve', string='white_wool')
battleaxe('damper_axe', iron, charred, rust, accent=soot, glow=flame, length=28, size=1.2, style='crescent')


@model('draught_staff', grip=(8, 2), motion='staff')
def draught_staff(m):
    """A length of stovepipe, banded and elbowed over at the top, with the damper sticking out of the side and a blue flame in the mouth."""
    m.box(7.1, -12, 7.1, 8.9, 20, 8.9, iron)
    for y in (-6, 2, 10, 17):
        m.box(6.6, y, 6.6, 9.4, y + 1.2, 9.4, rust)
    m.box(7.1, 20, 7.1, 8.9, 24, 8.9, iron)
    m.box(8.9, 22.4, 7.1, 13, 24, 8.9, iron)
    m.box(12.6, 20.8, 6.6, 14, 25.6, 9.4, soot)
    m.box(12.9, 21.6, 7.4, 13.5, 24.6, 8.6, flame, glow=True)
    m.box(5, 12.6, 7.7, 7.1, 13.4, 8.3, soot)
    m.box(4.4, 12.2, 7.4, 5.2, 13.8, 8.6, rust)
    m.box(6.8, 25.6, 6.8, 9.2, 28, 9.2, iced)
    m.box(7.4, 28, 7.4, 8.6, 29.6, 8.6, iced)


pickaxe('flue_pick', iron, charred, rust, accent=iced, length=22, style='mattock')
toolaxe('log_splitter', iron, charred, rust, accent=soot, length=21, style='felling')
shovel('cinder_shovel', iron, charred, rust, length=24, style='spade')
hoe('snow_rake', iron, charred, rust, length=24, style='sickle')
fishing_rod('drip_rod', charred, soot, rust, accent=flame, length=36, style='plain')


@model('ember_button', kind='block')
def ember_button(m):
    m.cone(8, 1, 2.6, 4.6, 4.6, iron, steps=1, facets=12)
    m.cone(8, 2.6, 3.6, 3.4, 3.4, soot, steps=1, facets=12)
    for dx, dz in ((-1.1, -1.1), (1.1, 1.1), (-1.1, 1.1), (1.1, -1.1)):
        m.box(8 + dx - 0.4, 3.6, 8 + dz - 0.4, 8 + dx + 0.4, 4.1, 8 + dz + 0.4, rust)
    m.box(7.4, 3.6, 7.4, 8.6, 4.2, 8.6, flame, glow=True)


@model('dead_matchbook', kind='block')
def dead_matchbook(m):
    m.box(3, 1, 5, 13, 2.6, 11, rust)
    m.box(3, 2.6, 5, 13, 3.2, 8, soot)
    for i in range(7):
        m.box(3.6 + i * 1.3, 2.6, 8.2, 4.6 + i * 1.3, 3.6, 10.6, 'wood_birch')
        m.box(3.6 + i * 1.3, 3.6, 8.2, 4.6 + i * 1.3, 4.4, 10.6, soot)
    m.box(6.4, 3.2, 6, 9.6, 3.6, 7.4, iced)


@model('hand_warmer', kind='block')
def hand_warmer(m):
    m.box(3, 1, 4, 13, 5, 12, iron)
    m.box(2.6, 5, 3.6, 13.4, 6.2, 12.4, rust)
    m.box(4.4, 6.2, 5.2, 11.6, 7.4, 10.8, iced)
    m.box(7, 6.4, 7, 9, 8.4, 9, flame, glow=True)
    m.box(12.4, 2, 7, 14, 4, 9, soot)


@model('stoveplate_helmet', kind='worn', gui=ICON_VIEW)
def stoveplate_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 12.4, 15.2, iron)
    m.box(0.5, 10.6, 0.5, 15.5, 12.2, 15.5, soot)
    m.box(3.4, 5.2, 0.3, 12.6, 9.6, 1, soot)
    for x in (4.2, 6.2, 8.2, 10.2, 12.0):
        m.box(x, 5.6, 0.2, x + 0.8, 9.2, 0.7, 'steel')
    m.box(4, 5.8, 0.6, 12, 9, 0.9, flame, glow=True)
    m.box(0.4, 4, 4, 0.9, 8, 6, rust)
    m.box(5.6, 12.2, 5.6, 10.4, 21, 10.4, iron)
    m.box(5.2, 14.6, 5.2, 10.8, 15.8, 10.8, rust)
    m.box(4.4, 21, 4.4, 11.6, 22.4, 11.6, soot)
    m.box(6.2, 22.4, 6.2, 9.8, 23.4, 9.8, rust)
    m.box(6.8, 24, 6.8, 9.2, 26, 9.2, iced)


@model('stoveplate_chestplate', kind='worn', gui=ICON_VIEW)
def stoveplate_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, iron)
    m.box(3.8, 12.4, 5.2, 12.2, 13.8, 10.8, soot)
    m.box(3.8, 2.4, 5.2, 12.2, 3.6, 10.8, rust)
    m.box(5.2, 4.4, 4.9, 10.8, 11, 5.4, soot)
    m.box(5.8, 5, 4.6, 10.2, 9.6, 5.1, flame, glow=True)
    for x in (6.6, 8, 9.4):
        m.box(x, 5, 4.4, x + 0.6, 9.6, 4.8, 'steel')
    m.box(4.6, 5, 4.6, 5.4, 6.4, 5.4, rust)
    m.box(4.6, 9, 4.6, 5.4, 10.4, 5.4, rust)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, iron)
        m.box(x0 - 0.2, 9.2, 4.6, x1 + 0.2, 10.4, 11.4, rust)
        m.box((x0 + x1) / 2 - 0.9, 14, 6.6, (x0 + x1) / 2 + 0.9, 19, 8.4, iron)
        m.box((x0 + x1) / 2 - 1.2, 19, 6.3, (x0 + x1) / 2 + 1.2, 20, 8.7, soot)


icons('stoveplate', pieces=('leggings', 'boots'), main=iron, trim=rust, dark=soot, accent=iced, lit=flame, legs='full', boots='tall')


@armor('stoveplate')
def stoveplate(s):
    """A cast iron stove worn as a coat: the grate door in the breast with blue flame behind the bars, rust hinges, a collar like a pipe
    mouth and a pair of oven doors folded out behind that are lit blue on the inside."""
    s.ramp('iron', ['A8B2C2', '6E788A', '434B5C', '232834'], 'IiaA')
    s.ramp('blue', ['EAFFFF', '9CE4FF', '3CA8F8', '1C5CB8'], 'FfbB')
    s.ramp('rust', ['F0A868', 'C06A38', '7A3A1E'], 'RrQ')
    s.dot('L', 0xC8F8FF)

    h = s.head
    h.shade('iron')
    h.map('f', ['IiiiiiiA', 'IiiiiiaA', 'IaFfFfFa', 'IaBLBLBa', 'IaFfFfFa', 'IiaaaaaA', 'iRrrrrQa', 'iaAAAAaA'])
    for x in (2, 4, 6):
        h.vline('f', x, 2, 4, 'A')
    h.map('r', ['IiiiiiiA', 'IiiiiiaA', 'IiRriiaA', 'IiRQiiaA', 'IiaaaaaA', 'IaaaaaaA', 'iRrrrrQa', 'iaAAAAaA'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['IiiiiiiA', 'IaaaaaaA', 'IAAAAAAA', 'IaaaaaaA', 'IAAAAAAA', 'IaaaaaaA', 'iRrrrrQa', 'iaAAAAaA'])
    h.map('t', ['RrrrrrrQ', 'RiiiiiiQ', 'RiaaaaiQ', 'RiaaaaiQ', 'RiaaaaiQ', 'RiaaaaiQ', 'RiiiiiiQ', 'RrrrrrrQ'])
    for face in 'frbl':
        s.hat.map(face, ['RrRrrRrQ', 'IiiiiiaA', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['RRRRRRRR', 'RIiiiiAR', 'RIaAAaAR', 'RIaLLaAR', 'RIaLLaAR', 'RIaAAaAR', 'RIiiiiAR', 'QQQQQQQQ'])

    b = s.body
    b.shade('iron')
    b.map('f', ['RrrrrrrQ', 'IiiiiiiA', 'IAAAAAAA', 'IAFfLfFA', 'IAbFfFbA', 'IAbBFBbA', 'IAAAAAAA', 'IiaaaaaA', 'IiRraaRA', 'iaaaaaaA', 'IiaaaaaA', 'RrrrrrrQ'])
    for x in (2, 4):
        b.vline('f', x, 3, 5, 'A')
    b.map('b', ['RrrrrrrQ', 'IiiiiiiA', 'IaaaaaaA', 'IiRriiaA', 'IaaaaaaA', 'IiaaaaaA', 'IaaaaaaA', 'IiRriiaA', 'IaaaaaaA', 'IiaaaaaA', 'IaaaaaaA', 'RrrrrrrQ'])
    for face in 'rl':
        b.map(face, ['RrrQ', 'IiaA', 'IaaA', 'IRaA', 'IaaA', 'IiaA', 'IaaA', 'IRaA', 'IaaA', 'IiaA', 'IaaA', 'RrrQ'])
    b.map('t', ['RrrrrrrQ', 'IaaaaaaA', 'IaaaaaaA', 'QQQQQQQQ'])
    a = s.arm
    a.shade('iron')
    for face in 'frbl':
        a.map(face, ['RrrQ', 'IiaA', 'IiaA', 'IiaA', 'RrrQ', 'iiaA', 'iiaA', 'iiaA', 'IiaA', 'RrrQ', 'aaAA', 'AAAA'])
    a.map('t', ['RrrQ', 'IaaA', 'IaaA', 'QQQQ'])
    w = s.waist
    w.shade('iron')
    for face in 'fb':
        w.map(face, ['RrrrrrrQ', 'IiiiiiaA', 'IaRraRaA', 'IiaaaaaA', 'IaaaaaaA', 'QQQQQQQQ'], y=6)
    w.map('r', ['RrrQ', 'IiaA', 'IRaA', 'IiaA', 'IaaA', 'QQQQ'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('iron')
    for face in 'frbl':
        g.map(face, ['RrrQ', 'IiaA', 'IiaA', 'IiaA', 'IiaA', 'RrrQ', 'iiaA', 'iiaA', 'IiaA', 'RrrQ', 'aaAA', 'AAAA'])
    f = s.foot
    f.shade('iron')
    for face in 'frbl':
        f.map(face, ['RrrQ', 'IiaA', 'IaRA', 'IiaA', 'aaAA', 'QQQQ'], y=6)
    f.map('f', ['RrrQ', 'IFFA', 'IBBA', 'IiaA', 'aaAA', 'QQQQ'], y=6)
    f.map('u', ['AAAA', 'AaaA', 'AaaA', 'AAAA'])

    # The doors behind: two oven doors folded back, arched on the outer edge, lit blue on the inside where the fire is.
    copykit.armor_tool.WING_SHAPES['doors'] = ['########..', '#########.'] + ['##########'] * 16 + ['#########.', '########..']
    wings(s, 'iron', 'doors', lining='blue', edge='rust')
    k = s.wing
    k.map('b', ['_RrrrrrrQ_', '_Rr____QQ_', '_Rr_ii_iQ_', '_Rr_iA_AQ_', '_Rr____iQ_', '_Rr____QQ_', '__________', '__RR_____R', '_Rr_RR__QQ', '_Rr_ia__QQ',
                '_Rr_ia__QQ', '__________', '__RR_____R', '_Rr_RR__QQ', '_Rr_______', '_Rr_ia__QQ', '__________', '__RR_____R', '_RrrrrrrQ_', '__________'])
    k.map('f', ['__________', '__________', '__FfFf____', '_FfLLfF___', '_FfLLfF___', '__FfFf____', '__________', '__________', '__________', '__________',
                '__________', '__________', '__________', '__________', '__________', '__________', '__________', '__________', '__________', '__________'])


# Who is still out there.

@humanoid('coldfire_stoker')
def stoker(s):
    """A crewman in the coat the fire gave him: skin the grey of old frost, a long coat of blue flame that never moves and a stovepipe hat with a puff of it coming out of the top."""
    s.ramp('flame', ['E8FFFF', '9CE4FF', '3CA8F8', '1C5CB8'], 'FfbB')
    s.ramp('skin', ['C4CCD8', '98A2B2', '6E788A'], 'Hhj')
    s.ramp('soot', ['4A5060', '2E3240', '1A1C26'], 'SsX')
    s.cover('flame')
    s.body.rect('f', 3, 0, 5, 12, 'S').rect('f', 0, 4, 8, 5, 'F').rect('f', 1, 8, 3, 10, 'F').rect('f', 5, 8, 7, 10, 'F')
    s.arm.shade('flame', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['FfbB', 'fbbB', '____', '____', '____', '____', '____', '____', '____', 'bBBB', 'HHHH', 'hhhh'])
    s.leg.shade('flame', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'X').rect('f', 5, 3, 7, 4, 'X').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, 4.8, 0, 9.6, 0.8, 9.6, '2E3240')
    k.at(0, 7.6, 0, 5.2, 5.6, 5.2, '3C4254')
    k.at(0, 10.6, 0, 6.0, 0.7, 6.0, 'B8643A')
    k.at(0, 12.1, 0, 2.4, 2.4, 2.4, '58B8FF')
    k.at(0, 0.4, 0, 9.4, 1.6, 6.4, '9CE4FF')


@humanoid('coldfire_coatless')
def coatless(s):
    """The one who hung his coat up and it was gone when he came back: dark grey bone, an iron grate where the ribs were with blue showing through, and an amber scarf of ice."""
    s.ramp('bone', ['C8D0DC', '9AA4B6', '6C7890', '404A60'], 'BoNn')
    s.ramp('blue', ['E8FFFF', '9CE4FF', '3CA8F8', '1C5CB8'], 'FfGg')
    s.cover('bone')
    s.body.rect('f', 1, 1, 7, 9, 'n').rect('f', 2, 2, 6, 8, 'G').hline('f', 2, 2, 6, 'f').hline('f', 7, 2, 6, 'g').vline('f', 3, 2, 8, 'n').vline('f', 5, 2, 8, 'n').hline('f', 5, 1, 7, 'n')
    s.arm.shade('bone', tone=1)
    s.leg.shade('bone', tone=2)
    s.head.shade('bone')
    s.head.rect('f', 1, 3, 3, 4, 'n').rect('f', 5, 3, 7, 4, 'n').rect('f', 1, 3, 2, 4, 'F').rect('f', 5, 3, 6, 4, 'F').hline('f', 6, 2, 6, 'n')
    k = s.kit
    k.at(0, -4.6, 0, 10.4, 2.6, 7.2, 'FFA040')
    k.at(3.4, -8.2, 3.4, 2.6, 4.4, 1.2, 'FFA040')
    k.at(3.4, -11.0, 3.4, 1.8, 2.0, 0.8, 'B8581C')
    for i, x in enumerate((-3.2, -1.1, 1.1, 3.2)):
        k.at(x, 5.4 + (i % 2) * 0.8, 0, 1.4, 2.6 + (i % 2), 1.4, 'FFE8B0' if i % 2 else 'FFA040')


@humanoid('coldfire_sweep')
def sweep(s):
    """The flue sweep: black to the eyes with soot that is cold to the touch, a top hat and a round brush held up like a small sun."""
    s.ramp('coat', ['4A5060', '2E3240', '1A1C26', '0E0F14'], 'CcdD')
    s.ramp('skin', ['B8C0CC', '8E98A8', '646E80'], 'Hhj')
    s.ramp('brush', ['D8DCE4', '9AA2B0', '6A7282'], 'UuV')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').rect('f', 0, 7, 8, 8, 'U').rect('f', 0, 10, 8, 11, 'u')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 3, 'd')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D')
    k = s.kit
    k.at(0, 4.8, 0, 11, 0.8, 11, '1A1C26')
    k.at(0, 8.4, 0, 6.4, 6.4, 6.4, '2E3240')
    k.at(0, 11.8, 0, 6.8, 0.6, 6.8, 'B8643A')
    for i, r in enumerate((7.6, 6.4, 5.2, 4.0)):
        k.at(6.4, 1.6 + i * 0.5, 2.4, 0.5, r, r, 'D8DCE4' if i % 2 else '9AA2B0', rot=('z', 8))
    k.at(5.0, -2.0, 2.4, 0.8, 8, 0.8, '4A3222', rot=('z', 8))


# What the crew built to keep warm in a place where only the ice is.
import places_coldfire  # noqa: E402

places_coldfire.draw(c)
