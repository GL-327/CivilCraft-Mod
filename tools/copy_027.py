"""Copy 27, Hanging Sea: the ocean is the sky. Deep blue from above, the amber of a lure on a stalk, bone for teeth and tarred timber for the boats that went up."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('27')
c.world(sky=0x1B4C84, fog=0x1D5A92, fog_start=10, fog_end=240, sun_at=8, daylight=0.78, stars=0.0, sunlight=0x78C4FF, block_light=0xFFD08A, light=0x16283E,
        music='minecraft:music.game', mood='minecraft:ambient.underwater.loop.additions.rare', particle='underwater', chance=0.006)
c.biome('silt_shelf', grass=0x7C8CA0, water=0x2A6CA8, sky=0x1B4C84, fog=0x1D5A92, particle='underwater', chance=0.008, temp=0.5)
c.biome('lure_garden', grass=0x2E9CA8, foliage=0x2E9CA8, water=0x2FA0B8, sky=0x1A5C8E, fog=0x1C6A9A, fog_end=170, particle='glow', chance=0.006, temp=0.7)
c.biome('wrack_spurs', grass=0x5A6C88, water=0x1E4C88, sky=0x163F70, fog=0x184C80, fog_end=300, particle='underwater', chance=0.004, temp=0.3)
c.biome('trawl_flats', grass=0x8A8470, water=0x3A6A98, sky=0x1F5588, fog=0x226294, particle='white_ash', chance=0.003, temp=0.4)

c.ground('tide_silt', 'sand', 0x8C98A6, accent=0xB8C2CC)
c.ground('wrack_stone', 'strata', 0x3E4C62, accent=0x2A3648, second=0x5C6E88)
c.ground('glim_coral', 'bubbles', 0x2E8C9C, accent=0xFFC060, second=0x1C5C70)
c.ground('hull_timber', 'planks', 0x5A4632, accent=0x3A2C1E, second=0x7A6248)
c.ore('skybrine', 0x4FC8DC, 'flake', 'flakes', 'drop', host='wrack_stone')
c.ore('lurelight', 0xFFC060, 'bead', 'beads', 'star', host='tide_silt')
c.ore('drownstone', 0x5A6C8C, 'clump', 'block', 'cube', host='wrack_stone')
c.ore('upfall', 0xF4FAFF, 'vein', 'curl', 'disc', host='tide_silt')
c.icon('angler_lure', 0xFFC060, ['.......kk.......', '......k..k......', '.......k.k......', '........kk......', '........k.......', '.......111......', '.....1122211....',
                                 '....112333211...', '...11233444321..', '...12334555431..', '...12334555431..', '...11233444321..', '....112333211...', '.....1122211....',
                                 '......11111.....', '.......kkk......'], k=0x2A3448)
c.food('kipper', 'skewer', 0xC88A48, a=0xE8B070, b=0x8A5A30, c=0x6A4A30)
c.food('lure_jelly', 'jar', 0xFFC060, a=0xFFE8A0, b=0xE08A28, c=0x5A3A20)

scalem = c.mat('c27_scale', 'satin', 0x24407A)
deepm = c.mat('c27_deep', 'enamel', 0x0E2048)
finm = c.mat('c27_fin', 'crystal', 0x52B4C8)
bonem = c.mat('c27_bone', 'clay', 0xE8E2CC)
ropem = c.mat('c27_rope', 'wrapped', 0xB59A6A)
ironm = c.mat('c27_iron', 'metal', 0x4A5566)
brassm = c.mat('c27_brass', 'metal', 0xC8A058)
leadm = c.mat('c27_lead', 'metal', 0x6A7080)
redm = c.mat('c27_red', 'enamel', 0xC03A30)
corkm = c.mat('c27_cork', 'clay', 0xB08850)
lurem = c.mat('c27_lure', 'energy', 0xFFC040)
glowm = c.mat('c27_lit', 'energy', 0x8FE8F4)


@model('gaff_cutlass', grip=(8, 1), motion='greatsword')
def gaff_cutlass(m):
    """A short heavy cutlass whose point has been turned back into a gaff hook, with a basket guard and a lamp bead in the pommel."""
    haft(m, -6, 4, 1.8, ropem, brassm, [(-5, -3), (0, 2)])
    m.box(7, -8.4, 7, 9, -6.4, 9, lurem, glow=True)
    m.arc(8, 4.5, 3.6, 180, 360, 1.0, 1.6, brassm)
    m.box(4.6, 4.4, 7, 11.4, 5.6, 9, brassm)
    m.blade(5.6, 25, 3.4, 2.0, 1.4, 'steel', steps=7, lean=1.8, edge=bonem)
    m.arc(11.6, 26.4, 3.4, 150, -70, 1.3, 1.5, 'steel')
    m.box(9.2, 27.4, 7.4, 10.2, 28.4, 8.6, lurem, glow=True)


@model('tether_harpoon', grip=(8, 5), motion='polearm')
def tether_harpoon(m):
    """A long shaft with a barbed head, rope coiled round the middle and the end of the line trailing from the butt."""
    m.box(7.2, -8, 7.2, 8.8, 21, 8.8, 'wood_spruce')
    for y in (0, 1.6, 3.2, 4.8, 6.4, 8.0):
        m.box(6.6, y, 6.6, 9.4, y + 1.1, 9.4, ropem)
    m.box(6.8, 19.4, 6.8, 9.2, 21.6, 9.2, ironm)
    m.spike(8, 21.6, 8, 31, 2.4, ironm, depth=1.4, steps=6)
    m.spike(6.6, 27, 4.4, 24, 1.8, ironm, depth=1.2, steps=3)
    m.spike(9.4, 27, 11.6, 24, 1.8, ironm, depth=1.2, steps=3)
    m.box(7.5, 17.6, 7.5, 8.5, 18.8, 8.5, lurem, glow=True)
    m.path([(8, -8), (10.5, -10), (9.6, -12.6), (12, -15)], 0.8, 0.8, ropem)


@model('plumb_mace', grip=(8, 0), motion='hammer')
def plumb_mace(m):
    """A haft with a lead plumb bob set point down: wide and flat on top, narrowing to the point, with a brass eye for the line."""
    haft(m, -8, 14, 1.8, 'wood_dark_oak', brassm, [(-7, -5), (8, 10)], cap=brassm)
    m.cone(8, 14, 16, 1.0, 2.6, leadm, steps=2)
    m.cone(8, 16, 26, 2.6, 5.6, leadm, steps=6, facets=10)
    m.box(2.6, 26, 2.6, 13.4, 27.4, 13.4, leadm)
    m.ring(8, 29.2, 1.8, 0.7, 1.2, brassm)
    m.box(7.5, 27.4, 7.5, 8.5, 28.6, 8.5, brassm)
    m.box(7.5, 20, 2.1, 8.5, 22, 3, lurem, glow=True)


@model('chum_lantern', grip=(8, 2), motion='staff')
def chum_lantern(m):
    """A boat hook with a ship's lantern hung from the curl, the cage open at the bottom so the bait can get out."""
    haft(m, -10, 22, 1.5, 'wood_dark_oak', ironm, [(-9, -7), (6, 7)])
    m.arc(11, 24, 3.4, 180, 40, 1.2, 1.4, ironm)
    m.box(12.6, 17.2, 7.2, 13.4, 22.4, 8.8, ironm)
    m.box(10.4, 11, 6.4, 15.6, 17, 9.6, ironm)
    m.box(11, 11.8, 7, 15, 16.2, 9, glowm, glow=True)
    m.box(11.8, 12.6, 7.8, 14.2, 15.2, 8.2, lurem, glow=True)
    m.box(10.2, 10.4, 6.2, 15.8, 11.2, 9.8, ironm)
    m.box(12.4, 6.6, 7.4, 13.6, 10.4, 8.6, finm)


bow('lure_bow', scalem, ironm, ropem, accent=bonem, glow=lurem, length=36, style='recurve', string='white_wool')

pickaxe('float_pick', ironm, 'wood_dark_oak', corkm, accent=bonem, length=22, style='mattock')
toolaxe('fillet_axe', 'steel', 'wood_spruce', ropem, accent=bonem, length=21, style='broad')
shovel('silt_spade', scalem, 'wood_dark_oak', ironm, length=24, style='square')
hoe('weed_hook', ironm, 'wood_spruce', ropem, length=24, style='sickle')
fishing_rod('long_line', 'wood_bamboo', ropem, brassm, glow=lurem, length=36, style='reel')


@model('cork_float', kind='block')
def cork_float(m):
    m.cone(8, 1, 4.5, 3.2, 4.8, redm, steps=3)
    m.cone(8, 4.5, 8, 4.8, 3.0, 'enamel_white', steps=3)
    m.cone(8, 8, 10.6, 3.0, 1.2, redm, steps=2)
    m.box(7.2, 10.6, 7.2, 8.8, 12, 8.8, brassm)
    m.path([(8, 12), (10, 13.4), (9, 15)], 0.5, 0.5, ropem)


@model('lead_weight', kind='block')
def lead_weight(m):
    m.cone(8, 1, 3, 4.6, 4.6, leadm, steps=1)
    m.cone(8, 3, 9, 4.6, 2.4, leadm, steps=4)
    m.box(7.2, 9, 7.2, 8.8, 11, 8.8, brassm)
    m.ring(8, 12.4, 1.6, 0.5, 0.8, ropem)
    m.box(5.6, 4, 4.2, 7.2, 5.2, 4.6, 'steel')


@model('swim_bladder', kind='block')
def swim_bladder(m):
    m.cone(8, 2, 6, 3.4, 5.6, 'enamel_light_blue', steps=3, facets=10)
    m.cone(8, 6, 11, 5.6, 2.6, 'enamel_light_blue', steps=4, facets=10)
    m.cone(8, 11, 13, 2.6, 1.0, ropem, steps=2)
    m.box(7.6, 4, 3.6, 8.4, 9, 4.2, finm)
    m.box(7.5, 13, 7.5, 8.5, 14, 8.5, brassm)


@model('lanternfish_helmet', kind='worn', gui=ICON_VIEW)
def lanternfish_helmet(m):
    """A fish skull over the head: scaled dome, big amber eyes, a jaw shoved out in front with teeth up and down and, off the brow, a
    stalk that goes up, over and down in front of the face with a lamp hanging on the end."""
    m.box(0.8, 3.2, 0.8, 15.2, 12.4, 15.2, scalem)
    m.box(2.0, 12.4, 3.0, 14.0, 13.6, 14.0, deepm)
    m.box(4.0, 13.6, 5.0, 12.0, 14.4, 13.0, scalem)
    m.box(0.4, 7.0, 0.8, 2.8, 10.6, 4.4, lurem, glow=True)
    m.box(13.2, 7.0, 0.8, 15.6, 10.6, 4.4, lurem, glow=True)
    m.box(0.6, 7.8, 0.4, 1.8, 9.8, 1.2, deepm)
    m.box(14.2, 7.8, 0.4, 15.4, 9.8, 1.2, deepm)
    m.box(1.0, 2.2, -2.6, 15.0, 4.6, 2.4, deepm)
    m.box(1.4, 4.6, -2.2, 14.6, 5.4, 0.6, bonem)
    for x in (2.6, 5.2, 8.0, 10.8, 13.4):
        m.box(x - 0.5, 4.4, -2.4, x + 0.5, 6.6, -1.6, bonem)
    for x in (3.8, 6.6, 9.4, 12.2):
        m.box(x - 0.45, 1.0, -2.4, x + 0.45, 3.0, -1.7, bonem)
    m.box(-1.6, 5.2, 7.0, 0.8, 9.4, 12.0, finm)
    m.box(15.2, 5.2, 7.0, 17.6, 9.4, 12.0, finm)
    m.beam((8, 13.6, 10.5), (8, 21.5, 9.5), 1.5, 1.5, deepm, plane='yz')
    m.beam((8, 21.5, 9.5), (8, 26.5, 4.5), 1.2, 1.2, deepm, plane='yz')
    m.beam((8, 26.5, 4.5), (8, 26.0, -2.5), 1.0, 1.0, deepm, plane='yz')
    m.beam((8, 26.0, -2.5), (8, 22.5, -7.0), 0.8, 0.8, deepm, plane='yz')
    m.box(7.5, 18.8, -7.4, 8.5, 22.2, -6.6, ropem)
    m.box(6.2, 15.4, -9.0, 9.8, 18.8, -5.4, lurem, glow=True)
    m.box(6.9, 16.1, -8.3, 9.1, 18.1, -6.1, 'sea_lantern', glow=True)


@model('lanternfish_chestplate', kind='worn', gui=ICON_VIEW)
def lanternfish_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, scalem)
    m.box(5.6, 2.8, 5.0, 10.4, 12.6, 5.6, bonem)
    for y in (4.4, 6.6, 8.8, 11.0):
        m.box(5.6, y, 4.8, 10.4, y + 0.5, 5.3, deepm)
    for x, y in ((4.4, 5), (11.0, 5), (4.4, 9.4), (11.0, 9.4)):
        m.box(x, y, 4.6, x + 0.6, y + 1.2, 5.4, lurem, glow=True)
    for x0, x1 in ((0.6, 4.2), (11.8, 15.4)):
        m.box(x0, 9.4, 4.6, x1, 13.6, 11.4, scalem)
        m.box(x0 - 0.4, 9.0, 4.4, x1 + 0.4, 10.0, 11.6, finm)
    m.crystal(8, 12.8, 20, 0.9, finm, zc=10.4, tip=0.2, lean=0, facets=4)
    m.crystal(5.6, 12.8, 17, 0.7, finm, zc=10.2, tip=0.2, lean=-0.4, facets=4)
    m.crystal(10.4, 12.8, 17, 0.7, finm, zc=10.2, tip=0.2, lean=0.4, facets=4)


icons('lanternfish', pieces=('leggings', 'boots'), main=scalem, trim=finm, dark=deepm, accent=bonem, lit=lurem, legs='full', boots='tall')


@armor('lanternfish')
def lanternfish(s):
    """Navy scales with a pale belly plate and gill slits, a fish skull with the jaw out front and a lit lure on a stalk over the brow, and
    for the back a pair of long trailing fins that run out into streamers of different lengths, each tipped with a light."""
    s.ramp('scale', ['5C86C4', '3C64A4', '24407A', '10244E'], 'SsdD')
    s.ramp('belly', ['F6F2DC', 'D2CDB2', '9E9C84'], 'PpQ')
    s.ramp('fin', ['A6EEF4', '5CC0D4', '2E88A6', '1A5270'], 'FfgG')
    s.ramp('lure', ['FFF4B4', 'FFC448', 'E07818'], 'LlM')
    s.dot('W', 0xF4F0E0)
    s.dot('K', 0x08101E)

    h = s.head
    h.shade('scale')
    h.map('f', ['SSsSSsSS', 'SsSSSsSS', 'SLKSSLKS', 'sLLsSLLs', 'SsSsSsSs', 'KKKKKKKK', 'WKWKKWKW', 'sdDsSdDs'])
    h.map('r', ['SSsSSsSS', 'SsSSSsSS', 'SsLLSsSs', 'sSLKsSsS', 'SsSsSsSs', 'KKKssSsS', 'WKWsSsDs', 'sdDsSdDs'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['SSsSSsSS', 'SsSSSsSS', 'sSsSSsSs', 'SsSsSsSS', 'sSsSsSsS', 'SsSsSsSs', 'sdsdsdsd', 'DdDdDdDd'])
    h.map('t', ['DdDdDdDd', 'DSsSsSsD', 'DsSLLSsD', 'DSsLLsSD', 'DsSsSsSD', 'DSsSsSsD', 'DsSsSsSD', 'DdDdDdDd'])
    s.hat.map('f', ['........', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['..F.....', '.Ff.....', 'FfgG....', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['..FF.FF.', '.FfgFfgF', 'FfgGGfgG', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '...LL...', '...LL...', '...Ff...', '...Ff...', '...Ff...', '...FF...', '........'])

    b = s.body
    b.shade('scale')
    b.map('f', ['dDdDDdDd'] + ['SsPpPpSs', 'SKPPppKs', 'sSPpQpSS', 'SKPPppKs', 'sLPpQpLs', 'SsPpQpSs', 'sSPpQpSS', 'SsPpppSs', 'sLPpQpLs', 'SsPpQpSs'] + ['DdDDdDdD'])
    b.map('b', ['dDdDDdDd', 'FfSsSsSf', 'FgSsSsSf', 'FfsSSsSf', 'FgSsSsSf', 'FfSsSsSf', 'FgsSSsSf', 'FfSsSsSf', 'FgSsSsSf', 'sSsSSsSs', 'SsSsSsSs', 'dDdDDdDd'])
    for face in 'rl':
        b.map(face, ['dDdD', 'SsSs', 'KSsS', 'KSsS', 'KSsS', 'SsSs', 'SsSs', 'sSsS', 'SsSs', 'SsSs', 'SsSs', 'dDdD'])
    b.map('t', ['dDdDDdDd', 'DSsFfSsD', 'DSsFfSsD', 'dDdDDdDd'])
    a = s.arm
    a.shade('scale')
    for face in 'frbl':
        a.map(face, ['dDDd', 'SsSs', 'SsSs', 'SFfs', 'SgFs', 'SFfs', 'SgFs', 'SFfs', 'SgFs', 'sSsS', 'dDdD', 'DDDD'])
    a.map('t', ['FfgF', 'FDDg', 'FDDg', 'FggF'])
    w = s.waist
    w.shade('scale')
    for face in 'fb':
        w.map(face, ['dDdDDdDd', 'SsSsSsSs', 'SLsSSsLS', 'SsSsSsSs', 'sSsSSsSs', 'DdDdDdDd'], y=6)
    w.map('r', ['dDdD', 'SsSs', 'SLsS', 'SsSs', 'sSsS', 'DdDd'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('scale')
    for face in 'frbl':
        g.map(face, ['dDDd'] + ['SsSs', 'SFfs', 'SgFs', 'SFfs', 'SgFs', 'SFfs', 'sgFs', 'sFfs', 'SgFs', 'sSsS'] + ['FfgF'])
    g.map('f', ['dDDd'] + ['SsSs', 'SsPs', 'SsPs', 'SsPs', 'SsPs', 'SsPs', 'sSPs', 'SsPs', 'SsPs', 'sSsS'] + ['FfgF'])
    f = s.foot
    f.shade('scale')
    for face in 'frbl':
        f.map(face, ['dDDd', 'SsSs', 'SgFs', 'SFfs', 'FfgF', 'GGGG'], y=6)
    f.map('f', ['dDDd', 'SLLs', 'SsSs', 'SssS', 'FfgF', 'GGGG'], y=6)
    f.map('u', ['GGGG', 'GffG', 'GffG', 'GGGG'])

    # The trailing fins: ten rays of different lengths, thin and wavering, each ending in a small lamp.
    lens = [11, 15, 19, 16, 12, 14, 18, 20, 17, 13]
    copykit.armor_tool.WING_SHAPES['trailing'] = [''.join('#' if y < lens[x] else '.' for x in range(10)) for y in range(20)]
    wings(s, 'fin', 'trailing', lining='scale', edge='fin')
    k = s.wing
    for x, ln in enumerate(lens):
        for y in range(ln):
            if y < 2:
                ch = 'G'
            elif y == ln - 1:
                ch = 'L'
            elif y == ln - 2:
                ch = 'l'
            elif x % 2 == 0:
                ch = 'F' if y < ln // 2 else 'f'
            else:
                ch = 'g' if y < ln // 2 else 'G'
            k.put('b', x, y, ch)
            k.put('f', 9 - x, y, 'S' if y < 3 else 's' if x % 2 == 0 else 'd')


# Who is still out there.

@humanoid('hangingsea_drifter')
def drifter(s):
    """A sailor who was tied to a cork float and let go of the ground with it: a yellow oilskin gone green, ropes at the wrists and a float on a line over his head."""
    s.ramp('coat', ['B8A850', '8C8238', '645E28', '3C3818'], 'CcdD')
    s.ramp('skin', ['9CB0B8', '7690A0', '506878'], 'Hhj')
    s.ramp('rope', ['D2B880', 'B59A6A', '8A724A'], 'RrX')
    s.cover('coat')
    s.body.rect('f', 0, 0, 8, 1, 'R').rect('f', 3, 2, 4, 11, 'd').rect('f', 0, 6, 8, 6, 'R')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CcCc', 'cCcC', 'CcCc', 'cCcC', 'CcCc', 'cCcC', 'CcCc', 'RrRr', 'RrRr', 'HHHH', 'HhHh', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    s.head.rect('f', 0, 0, 8, 1, 'd')
    k = s.kit
    k.at(0, 8.4, 0, 0.5, 8.0, 0.5, 'B59A6A')
    k.at(0, 13.2, 0, 3.6, 2.8, 3.6, 'C03A30')
    k.at(0, 13.2, 0, 3.8, 0.8, 3.8, 'F0F0F0')
    k.at(-5.1, -5.8, 0, 0.4, 5.0, 0.4, 'B59A6A')
    k.at(5.1, -5.8, 0, 0.4, 5.0, 0.4, 'B59A6A')
    k.at(0, 3.6, -3.6, 8.6, 1.2, 1.6, '645E28')


@humanoid('hangingsea_glimmer')
def glimmer(s):
    """A thin pale thing in the shape of a person with a lamp on a stalk growing out of its forehead and a wet fin along each arm."""
    s.ramp('skin', ['C8DCE8', '9CBCCC', '6C92A8', '42667C'], 'HhjJ')
    s.ramp('fin', ['A6EEF4', '5CC0D4', '2E88A6'], 'Fgf')
    s.cover('skin')
    for part in (s.body, s.arm, s.leg):
        part.shade('skin')
    s.body.vline('f', 4, 2, 10, 'J').rect('f', 1, 3, 2, 3, 'j').rect('f', 5, 3, 6, 3, 'j').rect('f', 1, 5, 2, 5, 'j').rect('f', 5, 5, 6, 5, 'j')
    for face in 'frbl':
        s.arm.map(face, ['HhjJ', 'FHhj', 'FHhj', 'FgHj', 'FHhj', 'FgHj', 'FHhj', 'FgHj', 'FHhj', 'HhjJ', 'HhjJ', 'jjJJ'])
    s.leg.shade('skin', tone=1)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 6.0, 0.4, 0.6, 4.4, 0.6, '6C92A8')
    k.at(0, 8.4, 2.8, 0.6, 0.6, 5.6, '6C92A8')
    k.at(0, 7.0, 5.4, 0.4, 2.0, 0.4, '6C92A8')
    k.at(0, 4.6, 5.4, 3.2, 3.2, 3.2, 'FFC448')
    k.at(0, 4.6, 5.4, 1.8, 1.8, 1.8, 'FFF4B4')


@humanoid('hangingsea_hookjaw')
def hookjaw(s):
    """A big man in black oilskin whose lower jaw has come forward like a pike's, full of teeth, with an iron hook where the right hand was."""
    s.ramp('coat', ['4A5870', '34425A', '222E44', '121A2C'], 'CcdD')
    s.ramp('skin', ['A8B4B8', '7E8E98', '566672'], 'Hhj')
    s.ramp('iron', ['A8B2C0', '6C7684', '3E4654'], 'IiN')
    s.cover('coat')
    s.body.vline('f', 3, 0, 11, 'D').vline('f', 4, 0, 11, 'D').rect('f', 0, 7, 8, 7, 'N').rect('f', 1, 2, 2, 4, 'I')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CcCc', 'cCcC', 'CcCc', 'cCcC', 'CcCc', 'cCcC', 'CcCc', 'cCcC', 'CcCc', 'iIiI', 'NNNN', 'NNNN'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N')
    s.head.rect('f', 0, 0, 8, 1, 'd')
    k = s.kit
    k.at(0, -2.4, 3.6, 7.4, 2.0, 4.4, '566672')
    for x in (-2.8, -1.0, 1.0, 2.8):
        k.at(x, -0.9, 5.6, 0.8, 1.6, 0.7, 'F4F0E0')
    for x in (-1.9, 0.0, 1.9):
        k.at(x, -3.6, 5.6, 0.7, 1.2, 0.7, 'F4F0E0')
    k.at(-3.4, -4.6, 4.6, 0.6, 3.6, 0.6, 'A8B2C0')
    k.at(-2.4, -6.2, 4.6, 2.0, 0.6, 0.6, 'A8B2C0')
    k.at(-1.5, -5.4, 4.6, 0.6, 1.6, 0.6, 'A8B2C0')


import places_hangingsea  # noqa: E402

places_hangingsea.draw(c)
