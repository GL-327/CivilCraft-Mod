"""Copy C11, The Hanging Gardens: one piece of scenery from the undercroft of B-11, a tree on a lift, painted on one side. A damp bright plain of orchards and
reeds under a low white cloud, with a mountain of twelve terraces on it. Green on every face, canvas cream on every back, copper gone green on every fitting."""

import math

import copykit
import places_gardens
from copykit import *  # noqa: F401,F403

c = Copy('c11')
c.world(sky=0x9CCBEA, fog=0xDDEFF0, clouds=0xFFFFFF, cloud_height=200, fog_start=190, fog_end=880, sun_at=24, daylight=1.0, stars=0.0, sunlight=0xFFF1C8, light=0x344238,
        music='minecraft:music.game', particle='spore_blossom_air', chance=0.002)
c.biome('river_plain', grass=0x62B846, foliage=0x4E9A3A, water=0x3FB1C6, sky=0x9FCDEA, fog=0xDDEFF0, particle='dripping_water', chance=0.002, temp=0.7)
c.biome('orchard_hills', grass=0x7FC254, foliage=0x62AA46, water=0x3FA9C0, sky=0xA2CFEA, fog=0xE2F0EE, particle='spore_blossom_air', chance=0.003, temp=0.7)
c.biome('mist_wood', grass=0x4E9E4C, foliage=0x358A44, water=0x36A0B8, sky=0xB4D4E2, fog=0xE8F2F2, fog_end=300, particle='white_ash', chance=0.004, temp=0.65)
c.biome('reed_banks', grass=0x78B658, foliage=0x5CA040, water=0x44B8C8, sky=0xA0CDE6, fog=0xE0F0EE, particle='dripping_water', chance=0.003, temp=0.7)

c.ground('gardens_slate', 'strata', 0x7C8678, accent=0xA6B49A, second=0x565E54)
c.ground('gardens_loam', 'speckle', 0x4A3626, accent=0x6A4E36, second=0x30221A)
c.ground('gardens_trellis', 'weave', 0xB98E4C, accent=0x5E9A44, second=0x8A6430)
c.ore('gardens_trellisite', 0x6FBF6A, 'leaf', 'twins', 'rod', host='gardens_slate')
c.ore('gardens_mistsilver', 0xC4DCE6, 'drop', 'beads', 'disc', host='gardens_slate')
c.ore('gardens_flatstone', 0xEBDDB0, 'bar', 'block', 'plate', host='gardens_slate')
c.ore('gardens_cascade_copper', 0x4FB59A, 'vein', 'flakes', 'coil', host='gardens_loam')

c.icon('gardens_cue_sheet', 0xEFE7D2, [
    '................',
    '..111111111111..',
    '..122222222223..',
    '..1r2b2222b2r3..',
    '..122222222223..',
    '..1222bbbb2223..',
    '..122222222223..',
    '..1r2b222b22r3..',
    '..122222222223..',
    '..1222bbb22223..',
    '..122222222223..',
    '..1r2222b2b2r3..',
    '..122222222223..',
    '..133333333333..',
    '...4444444444...',
    '................'], r=0xC24A38, b=0x4A6FA8)
c.food('gardens_cascade_plum', 'fruit', 0x6A3A7A, a=0x9A68B0, b=0x3E1E4A, c=0x4E8A3A)
c.icon('gardens_mist_pear', 0xC8E08A, [
    '................',
    '........k.......',
    '.......k.ll.....',
    '......1kllll....',
    '.....1112.......',
    '.....1112.......',
    '....111122......',
    '....111122......',
    '...11111223.....',
    '..1111112233....',
    '..1111122233....',
    '..1111122333....',
    '..1112222334....',
    '...12222334.....',
    '....2233344.....',
    '.....44444......'], k=0x5A4A2A, l=0x6FBF4A)

leafm = c.mat('cc11_leaf', 'satin', 0x5FA84A)
lathm = c.mat('cc11_lath', 'wood', 0xC8A468)
trellism = c.mat('cc11_trellis', 'wood', 0x7FB05A)
canvasm = c.mat('cc11_canvas', 'cloth', 0xEFE7D2)
tinm = c.mat('cc11_tin', 'enamel', 0x3F9A58)
wetm = c.mat('cc11_wet', 'crystal', 0xA8DCF2)
brassm = c.mat('cc11_brass', 'metal', 0xC8A24A)
rosem = c.mat('cc11_rose', 'enamel', 0xD65E80)
soilm = c.mat('cc11_soil', 'rock', 0x4A3524)
steelm = c.mat('cc11_steel', 'metal', 0xB4BEC2)
patinam = c.mat('cc11_patina', 'metal', 0x4FB59A)
cordm = c.mat('cc11_cord', 'wrap', 0xB8A27A)
blackm = c.mat('cc11_black', 'rock', 0x25272C)
sandm = c.mat('cc11_sand', 'rock', 0xD2BE86)
wickerm = c.mat('cc11_wicker', 'wrap', 0xBE9650)


@model('gardens_pruning_sabre', grip=(8, 1), motion='greatsword')
def pruning_sabre(m):
    """A curved pruning sabre: a bound wooden grip, a brass guard with a leaf curl, a long blade that bends to one side with a hook notch cut into its back."""
    haft(m, -7, 5, 1.8, lathm, cordm, [(-5.5, -2.5), (0, 2.5)], cap=brassm)
    m.box(5.4, 5, 7, 10.6, 6.6, 9, brassm)
    m.arc(8, 6, 2.6, 200, 340, 0.9, 1.4, brassm, plane='xy')
    m.box(6.8, 6.6, 7.2, 9.2, 8, 8.8, steelm)
    m.ribbon([(8, 7), (8.4, 13), (9.6, 19), (11.6, 25), (14.4, 29.5)], 2.8, 0.9, 1.3, steelm, edge=patinam, edge_width=0.6)
    m.teeth(7.0, 12, 11.0, 26, 4, 1.3, steelm, side=-1)
    m.box(9, 6, 7.4, 11.2, 7.6, 8.6, leafm)
    m.box(10.2, 7.6, 7.6, 12, 9, 8.4, leafm)


@model('gardens_sandbag', grip=(8, 1), motion='hammer')
def sandbag(m):
    """A sandbag on a short haft: a fat canvas sack tied at the neck with cord, a line of sand spilling from a seam and a brass ring where it hangs."""
    haft(m, -9, 14, 1.7, lathm, cordm, [(-7, -2.5), (3, 7)], cap=brassm)
    m.rod(8, 13, 17, 1.2, cordm)
    m.box(5.8, 17, 5.8, 10.2, 19.6, 10.2, canvasm)
    m.box(4.2, 19.6, 4.2, 11.8, 27, 11.8, canvasm)
    m.box(5, 27, 5, 11, 29.2, 11, canvasm)
    m.ring(8, 20, 3.6, 0.7, 1.2, cordm, segs=10, plane='xz')
    m.box(5.8, 29.2, 5.8, 10.2, 30.4, 10.2, cordm)
    m.box(3.8, 22, 7.2, 4.4, 24.6, 8.8, sandm)
    m.box(11.6, 22.6, 7, 12.2, 25, 9, sandm)
    m.box(6.4, 18.4, 3.8, 9.6, 19.4, 4.4, sandm)


@model('gardens_batten_pole', grip=(8, 6), motion='polearm')
def batten_pole(m):
    """A batten pole with a small painted flat nailed to it: a pale board with a green hill, a tree and a red flower on its face, a brace behind and a steel spike on the end."""
    m.rod(8, -12, 25, 1.5, lathm)
    m.rod(8, -3, 1, 2.2, cordm)
    m.box(4, 9, 7.2, 12, 21, 8.2, canvasm)
    m.box(4, 9, 7.2, 12, 12.4, 8.5, leafm)
    m.box(5.6, 12.4, 7.2, 7.6, 14.4, 8.5, leafm)
    m.box(9.4, 12.4, 7.2, 10.6, 16.6, 8.6, soilm)
    m.box(8.4, 16.6, 7.2, 11.6, 19.4, 8.7, trellism)
    m.box(5, 17, 7.2, 6.4, 18.4, 8.6, rosem)
    m.box(4, 8.2, 7.2, 12, 9, 8.2, lathm)
    m.box(4, 21, 7.2, 12, 21.8, 8.2, lathm)
    m.beam((8, 8.6, 6.4), (8, 21, 7), 0.8, 0.8, lathm)
    m.rod(8, 25, 26.4, 2.2, brassm)
    m.spike(8, 26.4, 8, 31.5, 1.8, steelm, depth=1.4, steps=5)


@model('gardens_watering_can', grip=(8, 0), motion='staff')
def watering_can(m):
    """A watering can on a pole: a green tin drum with a handle arching over it, a long spout rising to a brass rose with drops falling from it."""
    haft(m, -9, 14, 1.6, lathm, cordm, [(-8, -3), (6, 10)], cap=brassm)
    m.box(4.2, 14, 4.2, 11.8, 24, 11.8, tinm)
    m.box(3.8, 14, 3.8, 12.2, 15.2, 12.2, brassm)
    m.box(3.8, 22.8, 3.8, 12.2, 24, 12.2, brassm)
    m.box(5.6, 24, 5.6, 10.4, 25.2, 10.4, brassm)
    m.arc(8, 25, 3.8, 0, 180, 0.9, 1.0, brassm, plane='yz')
    m.beam((11.2, 16, 8), (16.4, 25, 8), 1.4, 1.4, tinm)
    m.box(15.2, 24.6, 6.4, 18.4, 27.2, 9.6, brassm)
    for i, (x, y) in enumerate(((16.2, 22.6), (17.4, 21.2), (15.6, 20.2), (17.8, 19.2))):
        m.box(x, y, 7.6, x + 0.6, y + 1.2, 8.4, wetm, glow=(i % 2 == 0))
    m.box(4.8, 18.6, 3.6, 11.2, 20.6, 4.2, leafm)
    m.box(5.6, 16.4, 11.8, 10.4, 18.4, 12.4, leafm)


bow('gardens_trellis_bow', trellism, lathm, leafm, accent=rosem, length=34, style='recurve', string='white_wool')
pickaxe('gardens_dibber_pick', steelm, lathm, cordm, accent=leafm, length=22, style='mattock')
toolaxe('gardens_billhook', steelm, lathm, cordm, accent=patinam, length=21, style='hatchet')
shovel('gardens_trowel', steelm, lathm, cordm, accent=brassm, length=24, style='spade')
hoe('gardens_hand_fork', steelm, lathm, cordm, accent=leafm, length=24, style='hoe')
fishing_rod('gardens_fly_rod', 'wood_bamboo', cordm, canvasm, accent=patinam, length=36, style='reel')


@model('gardens_sandbag_charm', kind='block')
def sandbag_charm(m):
    """A small canvas sack tied with cord to a loop, a spill of sand at its seam and a brass tag."""
    m.arc(8, 12, 3.8, 20, 340, 0.8, 0.8, cordm, plane='xy')
    m.box(7, 8.6, 7.2, 9, 10.6, 8.8, cordm)
    m.box(4.6, 1.6, 5.8, 11.4, 8.8, 10.2, canvasm)
    m.box(5.4, 8.8, 6.4, 10.6, 9.8, 9.6, canvasm)
    m.box(4.2, 5.4, 5.4, 11.8, 6.4, 10.6, cordm)
    m.box(5.6, 0.4, 7, 8, 1.6, 9, sandm)
    m.box(9.6, 2.6, 4.8, 11.2, 5, 5.8, brassm)


@model('gardens_plant_label', kind='block')
def plant_label(m):
    """A wooden label on a wire stake with a name plate, a green sprout at its foot and a drop of water on the plate."""
    m.box(7.4, 0.4, 7.4, 8.6, 9, 8.6, lathm)
    m.box(3.4, 9, 7, 12.6, 14.6, 9, lathm)
    m.box(4.2, 9.8, 6.8, 11.8, 13.8, 9.2, canvasm)
    for y in (11, 12.4):
        m.box(5, y, 6.6, 10.4, y + 0.6, 9.4, soilm)
    m.box(9.6, 12, 6.4, 10.8, 13.2, 9.6, wetm, glow=True)
    m.box(4.2, 0.4, 6.2, 7.2, 2, 9.8, leafm)
    m.box(8.8, 0.4, 6.4, 12, 2.8, 9.6, leafm)
    m.box(6.4, 2, 7, 9.6, 4, 9, leafm)


@model('gardens_pulley', kind='block')
def pulley(m):
    """A wooden pulley block: two cheeks of lath, a brass wheel between them with rope over it, an iron hook below and a loop of rope above."""
    m.box(4.4, 3.6, 6, 6, 12.4, 10, lathm)
    m.box(10, 3.6, 6, 11.6, 12.4, 10, lathm)
    m.ring(8, 8, 3.2, 1.4, 1.6, brassm, segs=12, plane='yz')
    m.box(7.2, 7.2, 7.2, 8.8, 8.8, 8.8, brassm)
    m.box(7, 12.4, 6.8, 9, 14, 9.2, steelm)
    m.arc(8, 14, 2.6, 0, 180, 0.8, 0.8, cordm, plane='xy')
    m.box(7.4, 1.6, 7.4, 8.6, 3.6, 8.6, steelm)
    m.arc(8, 1.8, 1.6, 180, 380, 0.7, 0.7, steelm, plane='xy')
    m.box(6.2, 8, 5.6, 9.8, 9.2, 6.4, cordm)


@model('gardens_espalier_helmet', kind='worn', gui=ICON_VIEW)
def basket_helmet(m):
    """A hanging basket worn upside down: a wicker bowl with a brass rim, ferns pouring over the brim all round, a coil of chain on top and a pink bloom at the front."""
    m.box(1.2, 4, 1.2, 14.8, 5.4, 14.8, brassm)
    m.box(0.8, 5.4, 0.8, 15.2, 11.4, 15.2, wickerm)
    m.box(1.8, 11.4, 1.8, 14.2, 13.4, 14.2, wickerm)
    m.box(3.4, 13.4, 3.4, 12.6, 14.6, 12.6, wickerm)
    for y in (6.6, 9.2):
        m.box(0.6, y, 0.6, 15.4, y + 0.7, 15.4, cordm)
    m.box(-0.8, 2.6, -0.8, 16.8, 4.2, 16.8, leafm)
    m.box(-1.6, 0.4, 2, 0, 4, 14, leafm)
    m.box(16, 0.6, 3, 17.6, 4, 13, leafm)
    m.box(2, 0.8, 16, 14, 4, 17.4, leafm)
    m.box(3, 1.2, -1.8, 12, 3.6, 0, leafm)
    m.box(-2, -1, 5, -0.4, 2, 9, leafm)
    m.box(16.4, -1.4, 7, 18, 1.6, 11, leafm)
    m.box(5.4, 14.6, 5.4, 10.6, 15.8, 10.6, brassm)
    m.arc(8, 15.8, 2.8, 0, 180, 0.8, 0.8, brassm, plane='xy')
    m.box(6.2, 4.4, -1.4, 9.8, 6.8, 0.2, rosem)
    m.box(7.2, 5.2, -1.8, 8.8, 6, -1.2, brassm)


@model('gardens_espalier_chestplate', kind='worn', gui=ICON_VIEW)
def trellis_chest(m):
    """Green trellis ribs crossed over the chest in a diamond, a vine with pink flowers running through it, shoulder arbours of lath and, behind, a painted flat: a sky, a hill, a tree and a stage weight hanging off one corner."""
    m.box(3.8, 2.6, 5.6, 12.2, 13, 10.4, soilm)
    for i in range(4):
        y = 3.2 + i * 2.4
        m.beam((3.6, y, 5.2), (12.4, y + 2.4, 5.2), 0.8, 0.8, trellism)
        m.beam((3.6, y + 2.4, 5.2), (12.4, y, 5.2), 0.8, 0.8, trellism)
    m.box(3.4, 2.4, 5, 4.4, 13.4, 5.6, lathm)
    m.box(11.6, 2.4, 5, 12.6, 13.4, 5.6, lathm)
    m.box(3.4, 12.4, 5, 12.6, 13.4, 5.6, lathm)
    m.box(3.4, 2.4, 5, 12.6, 3.2, 5.6, lathm)
    m.arc(8, 8, 3.8, 20, 300, 0.8, 0.9, leafm, plane='xy')
    for x, y in ((4.6, 11), (11.2, 4.4), (6.8, 5.4), (9.6, 9.8), (11.4, 11.6)):
        m.box(x, y, 4.6, x + 1.2, y + 1.2, 5.2, rosem)
    for x0, x1 in ((0.2, 4), (12, 15.8)):
        m.box(x0, 11, 4.8, x1, 14, 11.2, lathm)
        m.box(x0 + 0.6, 7, 5.4, x1 - 0.6, 11, 10.6, trellism)
        m.box(x0 - 0.2, 13.6, 4.6, x1 + 0.2, 14.8, 11.4, leafm)
    m.box(3.2, 2.2, 10.8, 12.8, 13.4, 11.6, lathm)
    m.box(3.6, 3, 11.6, 12.4, 12.8, 12.2, canvasm)
    m.box(3.6, 9.6, 12.2, 12.4, 12.8, 12.6, wetm)
    m.box(3.6, 3, 12.2, 12.4, 6.2, 12.6, leafm)
    m.box(4.6, 6.2, 12.2, 8, 8.6, 12.6, leafm)
    m.box(9.4, 6.2, 12.2, 10.4, 8.8, 12.6, soilm)
    m.box(8.6, 8.8, 12.2, 11.2, 10.6, 12.7, trellism)
    m.box(5.2, 4.2, 12.6, 6.4, 5.4, 13, rosem)
    m.box(4.4, 2, 11.4, 5.2, 2.8, 12.4, lathm)
    m.chain([(12.2, 3), (12.8, 0.4)], steelm, link=1.6, thick=0.5)
    m.box(11.6, -2.6, 11, 14, -0.2, 13, steelm)


icons('gardens_espalier', pieces=('leggings', 'boots'), main=trellism, trim=lathm, dark=soilm, accent=rosem, lit=wetm, legs='wraps', boots='tall')


@armor('gardens_espalier')
def espalier(s):
    """Green trellis ribs over the body with vines through them in flower, a hanging basket for a helmet with ferns over its brim and a painted flat for a cape: a garden on its face and bare battens behind."""
    s.ramp('leaf', ['A6E07A', '62B046', '3E8030', '255420'], 'LlgG')
    s.ramp('lath', ['E6CB8C', 'C0A064', '8E7242', '5A4426'], 'WwdD')
    s.ramp('wick', ['E0B866', 'B8903E', '8A6A2A', '5A4218'], 'YyOo')
    s.ramp('soil', ['6A5038', '4A3626', '30221A', '1E140E'], 'SsNn')
    s.ramp('sky', ['CFE9F7', 'A4D2EC', '7EB8DC', '5A98C4'], 'VvXx')
    s.ramp('can', ['FFF6E0', 'EFE7D2', 'CFC6AA', 'A89E80'], 'CcKk')
    s.dot('R', 0xD65E80)
    s.dot('P', 0xF29AB4)
    s.dot('B', 0x8A5AA0)
    s.dot('Z', 0xE8C040)
    h = s.head
    h.shade('wick')
    h.map('f', ['YyYYyYyO', 'LlLYyLlL', 'GlLyYLgG', 'oOoOoOoO', 'NsSnSnNs', 'sNSnnSnN', 'nsNSnSNn', 'nNnNnNnN'])
    h.map('r', ['YyYYyYyO', 'LlLYyLlL', 'GlLyYLgG', 'oOoOoOoO', 'SnNsNnSs', 'sNSnnSNn', 'nSNnsNSn', 'nNnNnNnN'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['YyYYyYyO', 'LlLYyLlL', 'GlLyYLgG', 'oOoOoOoO', 'SnNsNnSs', 'sNSnnSNn', 'nSNnsNSn', 'nNnNnNnN'])
    h.map('t', ['YyYYYyYO', 'yYoOOoYy', 'YoDDDDoY', 'yODdDdOy', 'YoDDDDoY', 'yODdDdOy', 'YoDDDDoY', 'oYyYYyYo'])
    s.hat.map('f', ['LlgLlgLl', 'GlLgGlLg', 'lgGlLgGl', 'lLP.lgR.', 'g.l..lg.', '........', '........', '........'])
    s.hat.map('r', ['LlgLlgLl', 'GlLgGlLg', 'lgGlLgGl', 'gLl..Plg', '.l....l.', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['LlgLlgLl', 'GlLgGlLg', 'lgGlLgGl', 'lLgGlLgG', 'g.l.Rlg.', 'l..g.l..', '........', '........'])
    s.hat.map('t', ['LlgLlgLl', 'lgGlLgGl', 'GlLgGlLg', 'lgGlLgGl', 'GlLgGlLg', 'lgGlLgGl', 'GlLgGlLg', 'LlgLlgLl'])
    b = s.body
    b.shade('soil')
    b.map('f', ['WdWWdWWd', 'LWdLWdLW', 'dLWdLWdL', 'WdLWdLWd', 'LWdLWdLW', 'dLWRLWdL', 'WdLWdPWd', 'LWdLWdLW', 'dLWdLWdL', 'WdLWdLWd', 'LWdLWdLW', 'dDdDdDdD'])
    b.map('b', ['dDdDdDdD', 'CcCCcCcK', 'VvVVvvVv', 'VvGLVvVv', 'VvLgLvVv', 'lLgLLlGl', 'LlLGlLlL', 'gGgLRgGg', 'GlLglLGl', 'lLGlLgGl', 'LgGlLgGl', 'dDdDdDdD'])
    for face in 'rl':
        b.map(face, ['WdWd', 'LWdL', 'dLWd', 'WdLW', 'LWdL', 'dLWd', 'WdLW', 'LWdL', 'dLWd', 'WdLW', 'LWdL', 'dDdD'])
    b.map('t', ['WdWWdWWd', 'LWdLWdLW', 'dLWdLWdL', 'dDdDdDdD'])
    a = s.arm
    a.shade('lath')
    for face in 'frbl':
        a.map(face, ['LlgL', 'lLgl', 'WdLW', 'dWdL', 'LdWd', 'WLdW', 'dWLd', 'LdWL', 'WdLW', 'GlLg', 'lgGl', 'dDdD'])
    a.map('t', ['LlgL', 'lLgl', 'WdLW', 'dDdD'])
    w = s.waist
    w.shade('soil')
    for face in 'fb':
        w.map(face, ['dDdDdDdD', 'WdLWdLWd', 'LWdLWdLW', 'dLWdLWdL', 'WdLWdLWd', 'dDdDdDdD'], y=6)
    for face in 'rl':
        w.map(face, ['dDdD', 'WdLW', 'LWdL', 'dLWd', 'WdLW', 'dDdD'], y=6)
    g = s.leg
    g.shade('leaf')
    for face in 'frbl':
        g.map(face, ['LlgL', 'lLgl', 'gLlG', 'lgGl', 'WdWd', 'dWdW', 'LlgL', 'lgGl', 'gLlG', 'WdWd', 'dDdD', 'dDdD'])
    f = s.foot
    f.shade('soil')
    for face in 'frbl':
        f.map(face, ['SsNs', 'sSnS', 'LlgL', 'WdWd', 'dDdD', 'dDdD'], y=6)
    f.map('u', ['dDDd', 'DddD', 'DddD', 'dDDd'])
    wings(s, 'can', shape='cape', lining='lath', edge='lath')
    # The flat: sky and a hill with a tree on its face, and on the lining bare battens, a brace and a weight.
    fw = s.wing
    for y in range(20):
        for x in range(10):
            fw.put('b', x, y, 'V' if y < 9 else 'X' if y < 11 else 'G' if (x + y) % 5 == 0 else 'g' if y < 15 else 'l')
    for y in range(7, 13):
        for x in range(3, 7):
            fw.put('b', x, y, 'l' if (x + y) % 2 else 'L')
    for y in range(10, 17):
        fw.put('b', 5, y, 'S')
    fw.put('b', 2, 14, 'R')
    fw.put('b', 7, 15, 'P')
    fw.put('b', 8, 13, 'Z')
    fw.put('b', 4, 17, 'R')
    for y in range(20):
        for x in range(10):
            fw.put('f', x, y, 'w' if x % 5 == 0 or y in (0, 19) or (x + y) % 9 == 0 else 'W')
    for y in (15, 16, 17):
        fw.put('f', 8, y, 'K')
    fw.put('f', 8, 18, 'K')
    fw.put('f', 7, 18, 'k')
    fw.put('f', 9, 18, 'k')


@humanoid('gardens_stagehand')
def stagehand_look(s):
    """A stagehand dressed in black from the neck down with a flat cap, a headset, a coil of rope over one shoulder and a roll of gaffer tape on the belt."""
    s.ramp('black', ['5A5C64', '3A3C44', '25272C', '16171A'], 'KkNn')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('rope', ['E0CC9C', 'B8A27A', '8A7650'], 'RrQ')
    s.cover('black')
    s.body.rect('f', 0, 5, 8, 6, 'r').rect('f', 5, 8, 7, 9, 'R')
    s.arm.shade('black', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('black')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.4, 0, 9.4, 1.6, 9.4, '25272C')
    k.at(0, 3.6, 4.6, 9.4, 0.8, 3.0, '16171A')
    k.at(4.8, 1.0, 1.6, 0.6, 3.0, 0.6, '16171A')
    k.at(-5.6, -5.6, 0.4, 3.6, 6.0, 9.0, 'E0CC9C')
    k.at(-5.6, -5.6, 0.4, 3.8, 1.2, 9.2, '8A7650')
    k.at(-5.6, -3.6, 0.4, 3.8, 1.2, 9.2, '8A7650')
    k.at(0, -9.0, 4.2, 2.0, 1.6, 1.4, 'E0CC9C')


@humanoid('gardens_gardener')
def gardener_look(s):
    """A gardener under a wide straw hat with a body of clipped hedge in a rounded barrel shape, leaves in the hair, a pair of shears in one hand and a flower in the other."""
    s.ramp('hedge', ['8CD060', '5AA83C', '3A7A2A', '22501A'], 'HhgG')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'AaJ')
    s.ramp('straw', ['F0D888', 'D4B462', 'A08038'], 'SsQ')
    s.cover('hedge')
    s.body.rect('f', 1, 2, 3, 4, 'g').rect('f', 5, 6, 7, 8, 'G').rect('f', 2, 8, 4, 10, 'g')
    s.arm.shade('hedge', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'A')
    s.leg.shade('hedge')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.8, 0, 17.0, 0.9, 17.0, 'D4B462')
    k.at(0, 6.0, 0, 9.6, 2.6, 9.6, 'F0D888')
    k.at(0, 5.4, 0, 9.8, 0.8, 9.8, 'D65E80')
    k.at(0, -5.0, 0, 13.0, 8.0, 7.4, '4F9A3A')
    k.at(0, -9.4, 0, 11.0, 2.8, 6.0, '5AA83C')
    k.at(0, -1.0, 0, 11.6, 3.0, 6.6, '3A7A2A')
    k.at(5.6, -4.0, 3.0, 0.5, 4.4, 1.8, 'B4BEC2')
    k.at(5.6, -2.4, 4.4, 0.5, 1.6, 4.4, 'B4BEC2')
    k.at(-5.6, -3.2, 2.4, 1.4, 1.4, 1.4, 'F29AB4')
    k.at(-5.6, -5.0, 2.4, 0.4, 3.6, 0.4, '3E8030')


@humanoid('gardens_marshal')
def marshal_look(s):
    """The gridiron marshal: a long dark green coat, a peaked cap with a brass badge, a brass whistle on a chain and a very long batten pole held upright at the side."""
    s.ramp('coat', ['6A8A62', '4A6A44', '324E2E', '1E321C'], 'CcOo')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('brass', ['F0D878', 'C8A24A', '8A6A28'], 'BbQ')
    s.cover('coat')
    s.body.rect('f', 3, 0, 5, 12, 'o').rect('f', 0, 4, 8, 5, 'B').rect('f', 1, 7, 2, 8, 'Q')
    s.arm.shade('coat', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('coat')
    s.head.shade('skin')
    s.head.rect('f', 0, 3, 8, 4, 'O').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.4, 0, 9.4, 1.6, 9.4, '324E2E')
    k.at(0, 4.4, 4.4, 9.4, 0.6, 2.4, '1E321C')
    k.at(0, 5.2, 4.8, 1.6, 1.4, 0.6, 'C8A24A')
    k.at(5.8, 2.0, 2.2, 0.9, 24.0, 0.9, 'C8A24A')
    k.at(5.8, 13.6, 2.2, 1.6, 1.4, 1.6, '8A6A28')
    k.at(7.6, 11.0, 2.2, 3.2, 2.4, 0.5, 'EFE7D2')


# Where they were. A floor is at y 0 and people stand at y 1.


places_gardens.draw(c)
