"""Copy D12, The Great Fire: one ember from a baker's oven, and a timber city grown round it that burns and never burns down. A black sky with an orange rim,
black beams on white plaster, gold flames and leather buckets. The art is drawn by hand here and the houses and structures in d12_houses.py and d12_places.py."""

import math

import copykit
from copykit import *  # noqa: F401,F403

import d12_houses
import d12_places

c = Copy('d12')
c.world(sky=0x140806, fog=0xE0641E, clouds=0x4A2216, cloud_height=300, fog_start=150, fog_end=750, sun_at=180, daylight=0.12, stars=0.0, sunlight=0x6A3216,
        light=0x4A2410, block_light=0xFFB070, height=448, music='minecraft:music.game', particle='ash', chance=0.01)
c.biome('burning_lanes', grass=0x7A6A3A, foliage=0x5A5230, water=0x1E2430, sky=0x1A0A06, fog=0xA84818, fog_end=480, particle='ash', chance=0.03, temp=1.1)
c.biome('black_river', grass=0x7A6A3A, foliage=0x5A5230, water=0x161C28, sky=0x140806, fog=0xD05A1C, particle='ash', chance=0.01, temp=0.9)
c.biome('scorched_commons', grass=0x9A8638, foliage=0x7A6A2C, water=0x1E2430, sky=0x160906, fog=0xE0641E, particle='ash', chance=0.008, temp=1.0)
c.biome('far_fields', grass=0x8A7A34, foliage=0x6A5C28, water=0x1E2430, sky=0x120705, fog=0xE86E24, particle='white_ash', chance=0.006, temp=0.9)

c.ground('jetty_hearthstone', 'strata', 0x5A4038, accent=0x9A5A32, second=0x2E2220)
c.ground('jetty_ash', 'speckle', 0x6E6460, accent=0x8E847E, second=0x403A38)
c.ground('jetty_clinker', 'brick', 0x8A4E34, accent=0xB0683E, second=0x4E2C20)
c.ore('jetty_ovenstone', 0xC8602C, 'clump', 'lump', 'ingot', host='jetty_hearthstone')
c.ore('jetty_sparkgold', 0xF4BE2C, 'flake', 'flakes', 'star', host='jetty_hearthstone')
c.ore('jetty_gablecopper', 0xCC7A44, 'hook', 'curl', 'rod', host='jetty_clinker')
c.ore('jetty_timberglass', 0xEAD8A4, 'vein', 'crust', 'leaf', host='jetty_ash')

c.icon('jetty_cleared_plot', 0x6E6460, [
    '................',
    '..4444444444444.',
    '..4...........4.',
    '..4.111111111.4.',
    '..4.122222223.4.',
    '..4.122222223.4.',
    '..4.12k2222k3.4.',
    '..4.122222223.4.',
    '..4.122222223.4.',
    '..4.12222k223.4.',
    '..4.122222223.4.',
    '..4.133333333.4.',
    '..4...........4.',
    '..4444444444444.',
    '..a..........a..',
    '................'], k=0x2A2422, a=0xC8602C)
c.icon('jetty_sill_loaf', 0xC8924C, [
    '................',
    '................',
    '.....33333......',
    '...3311111133...',
    '..311a11a1a113..',
    '.31a11a11a1a113.',
    '.3111a11a111a13.',
    '.31a1111a1a1113.',
    '.311a1a1111a113.',
    '..32111111122...',
    '..3222222222.3..',
    '...33333333333..',
    '..........f.....',
    '.........f.f....',
    '................',
    '................'], a=0xE4B868, f=0xF4A030)
c.icon('jetty_quenched_cider', 0xA8743C, [
    '................',
    '....cccccccc....',
    '...c11111111c...',
    '...cwwwwwwww3...',
    '...1.........1..',
    '...1.aaaaaaa.1d.',
    '...1.aaaaaaa.1.d',
    '...1.aaaaaaa.1.d',
    '...1.aaaaaaa.1d.',
    '...1.aaaaaaa.1..',
    '...2.aaaaaaa.2..',
    '....3333333333..',
    '....sssssssss...',
    '................',
    '................',
    '................'], c=0xC8CED6, w=0xF4E6B8, a=0xD8982C, s=0x6C7480, d=0x7C5228)

steel = c.mat('cd12_steel', 'metal', 0xA8AEB6)
ironm = c.mat('cd12_iron', 'metal', 0x4A4E58)
brass = c.mat('cd12_brass', 'metal', 0xC89A3C)
copperm = c.mat('cd12_copper', 'metal', 0xB86A3C)
leather = c.mat('cd12_leather', 'leather', 0x8A5A2C)
darkleather = c.mat('cd12_darkleather', 'leather', 0x4A301C)
timber = c.mat('cd12_timber', 'wood', 0x3A2A20)
plaster = c.mat('cd12_plaster', 'enamel', 0xEDE4CE)
soot = c.mat('cd12_soot', 'rock', 0x2A2422)
rope = c.mat('cd12_rope', 'wrap', 0xB8A27A)
glowm = c.mat('cd12_glow', 'energy', 0xFFB040)
glass = c.mat('cd12_glass', 'crystal', 0xE8D6A0)
embers = c.mat('cd12_ember', 'energy', 0xE8601C)


@model('jetty_joist', grip=(8, 1))
def joist(m):
    """A roof joist for a sword: a squared dark beam with a notch cut in each edge, a hoop of iron down the edge, nails along it and a cross beam for a guard."""
    haft(m, -7, 5, 1.8, 'wood_oak', rope, [(-5.5, -2)], cap=ironm)
    m.box(4.8, 5, 7.0, 11.2, 7, 9.0, timber)
    m.box(6.2, 7, 6.8, 9.8, 29, 9.2, timber)
    m.box(9.8, 8, 7.2, 10.6, 27, 8.8, ironm)
    m.box(5.6, 12, 7.2, 6.2, 14.5, 8.8, timber)
    m.box(5.6, 20, 7.2, 6.2, 22.5, 8.8, timber)
    for y in (10, 15, 20, 25):
        m.box(7.4, y, 6.5, 8.6, y + 1, 6.9, brass)
    m.box(7.2, 16, 6.6, 8.8, 18.5, 9.4, soot)
    m.box(6.6, 29, 7.2, 9.4, 31.5, 8.8, glowm, glow=True)


@model('jetty_hooked_pike', grip=(8, 6), motion='polearm')
def hooked_pike(m):
    """A long pole with a rope binding, an iron collar, a straight iron blade and a great curved hook turned out below it, a spark glowing in the hook's bend."""
    haft(m, -10, 20, 1.5, 'wood_oak', rope, [(-6, 2), (8, 12)], cap=ironm, bands=(15,), band=ironm)
    m.rod(8, 20, 22, 2.4, ironm)
    m.spike(8, 22, 8, 31, 1.5, steel, depth=1.2, steps=5)
    m.arc(11.2, 24.5, 3.4, 270, 80, 1.1, 1.4, ironm)
    m.box(12.6, 26.5, 7.2, 14.0, 28.0, 8.8, glowm, glow=True)
    m.box(7.2, 17, 7.0, 8.8, 19, 9.0, brass)


@model('jetty_hand_pump', grip=(8, 0), motion='staff')
def hand_pump(m):
    """A parish fire pump carried upright: a brass barrel on a staff, a plunger handle across its top, a leather hose looped from a spout and a long iron nozzle."""
    haft(m, -9, 14, 1.6, 'wood_oak', rope, [(-8, -3), (6, 12)], cap=ironm)
    m.rod(8, 14, 25, 4.4, brass)
    m.ring(8, 14.5, 3.2, 0.8, 1.4, ironm, segs=12)
    m.ring(8, 24.5, 3.2, 0.8, 1.4, ironm, segs=12)
    m.rod(8, 25, 28, 1.4, ironm)
    m.box(3.8, 28, 7.2, 12.2, 29.6, 8.8, timber)
    m.box(11.0, 18, 7.0, 15.0, 19.6, 9.0, steel)
    m.arc(11, 17, 3.2, 180, 330, 0.9, 0.9, darkleather)
    m.box(9.6, 20, 7.4, 10.4, 22, 8.6, glowm, glow=True)


battleaxe('jetty_pull_down_axe', ironm, 'wood_oak', rope, accent=brass, length=28, style='single')
bow('jetty_bellows_bow', leather, timber, brass, accent=darkleather, length=30, style='recurve', string='white_wool')
pickaxe('jetty_plasterer_pick', ironm, 'wood_oak', rope, accent=brass, length=22, style='mattock')
toolaxe('jetty_joiner_axe', steel, 'wood_oak', rope, accent=timber, length=21, style='felling')
shovel('jetty_ash_shovel', ironm, 'wood_oak', rope, length=24, style='square')
hoe('jetty_sill_hoe', steel, 'wood_birch', rope, accent=brass, length=24, style='sickle')
fishing_rod('jetty_bucket_rod', 'wood_bamboo', rope, leather, accent=brass, length=36, style='reel')


@model('jetty_bucket_rope', kind='block')
def bucket_rope(m):
    """A coil of rope with a small leather bucket hanging from it by its handle, a band of iron round the bucket and a drop of water on the rim."""
    m.arc(8, 11, 4.2, 10, 350, 0.9, 0.9, rope)
    m.box(7.2, 6.4, 7.2, 8.8, 7.6, 8.8, ironm)
    m.box(4.6, 1.6, 5.4, 11.4, 7.0, 10.6, leather)
    m.box(4.2, 3.4, 5.0, 11.8, 4.4, 11.0, ironm)
    m.box(5.4, 6.8, 6.2, 10.6, 7.4, 9.8, glass)
    m.box(7.4, 7.2, 7.4, 8.6, 8.4, 8.6, glowm, glow=True)


@model('jetty_ember_jar', kind='block')
def ember_jar(m):
    """A squat glass jar with a cork and a wire handle, one ember glowing at the bottom of it and a thread of smoke standing up inside the glass."""
    m.box(4.4, 1.4, 4.4, 11.6, 10.4, 11.6, glass)
    m.box(5.4, 10.4, 5.4, 10.6, 12.4, 10.6, timber)
    m.arc(8, 12.4, 3.6, 0, 180, 0.7, 0.7, ironm)
    m.box(6.2, 2.4, 6.2, 9.8, 5.0, 9.8, embers, glow=True)
    m.box(7.4, 5.0, 7.4, 8.6, 9.4, 8.6, soot)


@model('jetty_fire_hook', kind='block')
def fire_hook(m):
    """A fire hook as it hung on the wall of a parish: a long pole, an iron head with a curved hook and a spike, a chain run through the foot and a coil of rope."""
    m.rod(8, 0.5, 14, 1.4, 'wood_oak')
    m.box(6.6, 13, 6.8, 9.4, 15, 9.2, ironm)
    m.spike(8, 15, 8, 20, 1.3, steel, depth=1.1, steps=4)
    m.arc(11.4, 16.4, 3.0, 270, 70, 1.0, 1.2, ironm)
    m.box(6.8, 3, 6.6, 9.2, 4.4, 9.4, rope)
    m.box(6.8, 5.2, 6.6, 9.2, 6.6, 9.4, rope)
    m.arc(8, 2, 2.6, 180, 340, 0.6, 0.6, steel)


@model('jetty_jettied_helmet', kind='worn', gui=ICON_VIEW)
def bucket_helm(m):
    """A leather fire bucket turned upside down for a helmet: a wide base with two iron hoops, a dark opening for the face with two embers in it and a rope handle looped on top."""
    m.box(1.2, 2.4, 1.2, 14.8, 5.0, 14.8, darkleather)
    m.box(2.0, 5.0, 2.0, 14.0, 9.0, 14.0, leather)
    m.box(1.6, 9.0, 1.6, 14.4, 10.2, 14.4, ironm)
    m.box(2.6, 10.2, 2.6, 13.4, 13.2, 13.4, leather)
    m.box(3.4, 13.2, 3.4, 12.6, 14.6, 12.6, darkleather)
    m.box(1.6, 5.0, 1.6, 14.4, 6.0, 14.4, ironm)
    m.box(3.0, 3.0, 0.4, 13.0, 6.4, 1.6, soot)
    m.box(4.4, 4.0, 0.2, 6.4, 5.2, 0.6, glowm, glow=True)
    m.box(9.6, 4.0, 0.2, 11.6, 5.2, 0.6, glowm, glow=True)
    m.arc(8, 14.6, 3.6, 0, 180, 0.8, 0.8, rope)


@model('jetty_jettied_chestplate', kind='worn', gui=ICON_VIEW)
def jetty_plate(m):
    """A torso of black beams over white plaster, each storey jutting out over the one below, flames licking along the edge of each, and a long fire hook strapped down the back."""
    m.box(3.8, 1.6, 5.4, 12.2, 5.6, 10.6, plaster)
    m.box(3.2, 5.6, 4.8, 12.8, 9.6, 11.2, plaster)
    m.box(2.6, 9.6, 4.2, 13.4, 13.4, 11.8, plaster)
    for y0, y1, x0, x1, z0, z1 in ((1.6, 2.4, 3.6, 12.4, 5.2, 10.8), (5.6, 6.4, 3.0, 13.0, 4.6, 11.4), (9.6, 10.4, 2.4, 13.6, 4.0, 12.0)):
        m.box(x0, y0, z0, x1, y1, z1, timber)
    for x in (3.4, 7.4, 12.0):
        m.box(x, 2.4, 4.7, x + 0.9, 13.4, 5.4, timber)
    m.beam((3.4, 2.4, 4.6), (7.8, 5.6, 4.6), 0.6, 0.6, timber)
    m.beam((8.0, 6.4, 4.2), (12.4, 9.6, 4.2), 0.6, 0.6, timber)
    for x in (4.2, 6.6, 9.2, 11.4):
        m.box(x, 5.0, 4.4, x + 1.0, 6.4, 5.0, glowm, glow=True)
        m.box(x + 0.2, 9.0, 3.8, x + 1.2, 10.6, 4.4, glowm, glow=True)
    for x0, x1 in ((0.2, 3.4), (12.6, 15.8)):
        m.box(x0, 5, 5, x1, 12.4, 11, plaster)
        m.box(x0, 5, 4.8, x1, 6, 11.2, timber)
    m.rod(8.0, 1.4, 17, 1.2, 'wood_oak')
    m.spike(8.0, 15, 12.6, 19, 1.2, steel, depth=1.2, steps=3)
    m.arc(10.6, 16.4, 12.6, 270, 70, 0.9, 1.0, ironm)


icons('jetty_jettied', pieces=('leggings', 'boots'), main=plaster, trim=timber, dark=soot, accent=leather, lit=glowm, legs='full', boots='boots')


@armor('jetty_jettied')
def jettied(s):
    """Black beams over white plaster with flames along the edges, each storey of the chest jutting over the one below, and a leather bucket turned over for a helmet."""
    s.ramp('plaster', ['F8F2E2', 'E2D8C0', 'B8AC92', '837864'], 'WwXx')
    s.ramp('beam', ['5A4636', '3A2C22', '241A14', '120C08'], 'BbNn')
    s.ramp('flame', ['FFE890', 'FFB030', 'E06A10', '903008'], 'FfEe')
    s.ramp('leather', ['B8844C', '8A5A2C', '643C1C', '3C220E'], 'LlMm')
    s.ramp('iron', ['C8CED6', '9AA2AC', '6C7480', '444A54'], 'SsDd')
    s.dot('K', 0x1A1210)
    h = s.head
    h.shade('leather')
    h.map('f', ['LlLLLlLm', 'LlLLLlLm', 'SsSSSSsD', 'LlLLLlLm', 'NnNNNNnn', 'NFNNNNFn', 'MmNNNNmM', 'MmMMmMmm'])
    h.map('r', ['LlLLlLLm', 'LlLLlLLm', 'SsSSSSsD', 'LlLLlLLm', 'LlLMlMLm', 'MlLLlLmM', 'MmMMmMmm', 'nNnNNnNn'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['LlLLLlLm', 'LlLLLlLm', 'SsSSSSsD', 'LlLLLlLm', 'LlLLlLLm', 'MlLLlLmM', 'MmMMmMmm', 'nNnNNnNn'])
    h.map('t', ['LlLLLlLm', 'LlSSSSLm', 'LSsLLsSm', 'LSLmmLSm', 'LSLmmLSm', 'LSsLLsSm', 'LlSSSSLm', 'MmMMmMmm'])
    s.hat.map('f', ['........'] * 8)
    b = s.body
    b.shade('plaster')
    b.map('f', ['BbBBBBbB', 'BWwWWwWB', 'BWBWWBwB', 'BwWBBWwB', 'EFEFEFEF', 'BbBBBBbB', 'BWwWWwWB', 'BwBWWBwB', 'BWwBBwWB', 'EFEFEFEF', 'BbBBBBbB', 'xXxXXxXx'])
    b.map('b', ['BbBBBBbB', 'BWwWWwWB', 'BWBDDBWB', 'BwSDDSwB', 'EFEFEFEF', 'BbBBBBbB', 'BWwSsWwB', 'BwBDDBwB', 'BWwDdwWB', 'EFEFEFEF', 'BbBBBBbB', 'xXxXXxXx'])
    for face in 'rl':
        b.map(face, ['BbBb', 'BWwB', 'BwWB', 'BWwB', 'EFEF', 'BbBb', 'BWwB', 'BwWB', 'BWwB', 'EFEF', 'BbBb', 'xXXx'])
    b.map('t', ['BbBBBBbB', 'BWwWWwWB', 'BWwWWwWB', 'xXxXXxXx'])
    a = s.arm
    a.shade('plaster')
    for face in 'frbl':
        a.map(face, ['BbBb', 'WwWx', 'WwWx', 'BbBb', 'WwWx', 'WwWx', 'EFEF', 'BbBb', 'WwWx', 'LlLm', 'MlLm', 'xXXx'])
    a.map('t', ['BbBb', 'WwWx', 'BbBb', 'xXXx'])
    w = s.waist
    w.shade('plaster')
    for face in 'fb':
        w.map(face, ['BbBBBBbB', 'EFEFEFEF', 'WwWWwWwx', 'BWwWWwWB', 'BbBBBBbB', 'xXxXXxXx'], y=6)
    for face in 'rl':
        w.map(face, ['BbBb', 'EFEF', 'WwWx', 'BWwB', 'BbBb', 'xXXx'], y=6)
    g = s.leg
    g.shade('plaster')
    for face in 'frbl':
        g.map(face, ['BbBb', 'WwWx', 'WwWx', 'BWwB', 'EFEF', 'BbBb', 'WwWx', 'WwWx', 'BWwB', 'BbBb', 'LlLm', 'MmMm'])
    f = s.foot
    f.shade('leather')
    for face in 'frbl':
        f.map(face, ['LlLm', 'LlLm', 'SsDd', 'MlLm', 'MmMm', 'xXXx'], y=6)
    f.map('u', ['xXXx', 'XxxX', 'XxxX', 'xXXx'])


@humanoid('jetty_bucket_hand')
def bucket_hand(s):
    """A tall thin figure made of leather buckets: a soot black coat, long arms, a bucket pulled down over the head and another held out in each hand, both empty."""
    s.ramp('coat', ['5A4A40', '3E322A', '2A201A', '16100C'], 'CcQq')
    s.ramp('leather', ['B8844C', '8A5A2C', '643C1C', '3C220E'], 'LlMm')
    s.ramp('skin', ['C8A890', 'A88870', '806450'], 'HhJ')
    s.cover('coat')
    s.body.rect('f', 1, 6, 7, 7, 'L').rect('f', 2, 8, 6, 12, 'M').vline('f', 3, 0, 5, 'l').vline('f', 4, 0, 5, 'l')
    s.arm.shade('coat', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('coat')
    s.head.shade('leather')
    s.head.rect('f', 1, 3, 3, 4, 'Q').rect('f', 5, 3, 7, 4, 'Q').hline('f', 6, 2, 6, 'q')
    k = s.kit
    k.at(0, 3.4, 0, 11.0, 6.6, 11.0, '8A5A2C')
    k.at(0, 3.8, 0, 11.6, 1.0, 11.6, '6C7480')
    k.at(5.6, -2.8, 2.6, 4.8, 3.6, 4.8, '8A5A2C')
    k.at(-5.6, -2.8, 2.6, 4.8, 3.6, 4.8, '8A5A2C')
    k.at(5.6, -3.2, 2.6, 5.2, 0.8, 5.2, '6C7480')


@wolf('jetty_ember_hound')
def ember_hound(s):
    """A hound of cinders: an ash grey pelt split open over the coals inside it, so every rib glows, embers in the mane, a muzzle burnt black
    with fire along the jaw, gold eyes and a tail that ends in flame."""
    s.ramp('ash', ['8E8680', '665E5A', '463E3C', '2A2422'], 'PpQq')
    s.ramp('coal', ['FFF2B0', 'FFB43C', 'E4641C', '8E2C0E'], 'WFEe')
    s.cover('ash')
    # The body lies along its height: b is the back and the first rows are by the shoulders.
    for y in (1, 3, 5, 7):
        for face in 'rl':
            s.body.hline(face, y, 0, 6, 'q').hline(face, y, 1, 6, 'E').hline(face, y, 2, 5, 'F')
        s.body.hline('f', y, 0, 6, 'e').hline('f', y, 1, 5, 'E')
    s.body.vline('b', 2, 0, 9, 'q').vline('b', 3, 0, 9, 'q')
    for y in (0, 3, 4, 7):
        s.body.vline('b', 2 + y % 2, y, y + 1, 'E')
    s.mane.shade('ash', 2)
    s.mane.tile(['q_E_', '_pFq', 'E_q_', 'Fq_p'], 0, 6, 'rflb')
    s.mane.rect('b', 3, 0, 5, 6, 'q')
    for y in (1, 4):
        s.mane.hline('b', y, 3, 5, 'F')
    s.head.rect('f', 0, 0, 6, 1, 'P').rect('f', 2, 1, 4, 6, 'Q')
    s.head.rect('f', 0, 2, 2, 3, 'q').rect('f', 4, 2, 6, 3, 'q').rect('f', 1, 2, 2, 3, 'W').rect('f', 4, 2, 5, 3, 'W')
    s.head.hline('r', 3, 1, 4, 'E').hline('l', 3, 0, 3, 'E')
    for face in 'rlft':
        s.nose.rect(face, 0, 0, *s.nose.size(face), 'q')
    for face in 'rl':
        s.nose.hline(face, 2, 0, 4, 'E').hline(face, 2, 1, 3, 'F')
    s.nose.hline('f', 2, 0, 3, 'F').rect('f', 1, 0, 2, 1, 'Q')
    for face in 'rflb':
        s.leg.rect(face, 0, 5, 2, 8, 'q').hline(face, 4, 0, 2, 'E')
        s.tail.hline(face, 3, 0, 2, 'e').hline(face, 4, 0, 2, 'E').hline(face, 5, 0, 2, 'E').hline(face, 6, 0, 2, 'F').hline(face, 7, 0, 2, 'W')
    s.tail.rect('u', 0, 0, 2, 2, 'W')
    s.ear.shade('ash', 3)
    s.ear.hline('f', 1, 0, 2, 'E')


@humanoid('jetty_hook_warden')
def hook_warden(s):
    """The parish warden: a broad man built like a door in a black greatcoat with a white sash, a brimmed leather helmet pushed back, a soot streaked face and a long fire hook held in both hands."""
    s.ramp('coat', ['4A4440', '2E2A28', '1E1A18', '100E0C'], 'CcQq')
    s.ramp('white', ['F8F2E2', 'E2D8C0', 'B8AC92', '837864'], 'WwXx')
    s.ramp('skin', ['C8A890', 'A88870', '806450'], 'HhJ')
    s.cover('coat')
    s.body.rect('f', 0, 1, 2, 11, 'W').rect('f', 1, 4, 7, 5, 'w').vline('f', 4, 0, 12, 'q')
    s.arm.shade('coat', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('coat')
    s.head.shade('skin')
    s.head.rect('f', 0, 1, 8, 2, 'Q').rect('f', 1, 3, 3, 4, 'q').rect('f', 5, 3, 7, 4, 'q').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.6, 0, 11.0, 1.4, 11.0, '6A4222')
    k.at(0, 4.2, 0, 9.4, 2.4, 9.4, '8A5A2C')
    k.at(0, 4.4, -4.8, 9.4, 0.8, 2.6, '6A4222')
    k.at(7.4, -6.0, 0.6, 0.9, 16.0, 0.9, '6A4222')
    k.at(7.4, -8.0, 0.6, 0.9, 0.9, 0.9, '6C7480')


houses = d12_houses.build_all(c)
d12_places.build(c)
