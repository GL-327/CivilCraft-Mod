"""Copy F1, Nightlight: always night under one low orange glow. Dark floors, quilted hills, coats on hooks and chairs under their clothes, and one night-light plugged into a wall that is the only light there is."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f1')
c.world(sky=0x07070F, fog=0x1E1008, clouds=None, fog_start=6, fog_end=190, sun_at=88, daylight=0.12, stars=0.35, sunlight=0xE8802E, light=0x0E0C14, block_light=0xFFA050,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='ash', chance=0.002)
c.biome('blanket_folds', grass=0x5A5478, water=0x2A2C48, sky=0x08080F, fog=0x24140A, fog_end=210, particle='ash', chance=0.003, temp=0.5)
c.biome('hook_rows', grass=0x3A3E54, water=0x242840, sky=0x07070E, fog=0x1C1008, fog_end=170, particle='white_ash', chance=0.002, temp=0.4)
c.biome('chair_heaps', grass=0x4A3E3C, water=0x2C2830, sky=0x090810, fog=0x2A160A, fog_end=150, particle='ash', chance=0.004, temp=0.5)
c.biome('wardrobe_dark', grass=0x2E2622, water=0x1C1A24, sky=0x05050B, fog=0x160C06, fog_end=130, particle='dripping_obsidian_tear', chance=0.0015, temp=0.3)

c.ground('nightlight_floor', 'weave', 0x2C2E40, accent=0x1A1C2A, second=0x40445C)
c.ground('nightlight_quilt', 'grid', 0x4A4468, accent=0x2A2644, second=0x6A6490)
c.ground('nightlight_wardrobe', 'planks', 0x2E1C14, accent=0x140A06, second=0x4A2E20)
c.ore('nightlight_nightglass', 0x7C9CF0, 'shard', 'shards', 'gem', host='nightlight_floor')
c.ore('nightlight_shapestone', 0x9A98A8, 'clump', 'lump', 'cube', host='nightlight_wardrobe')
c.ore('nightlight_hookbrass', 0xD0A848, 'hook', 'curl', 'rod', host='nightlight_quilt')
c.ore('nightlight_plugsilver', 0xDCE0EC, 'bar', 'twins', 'ingot', host='nightlight_floor')
c.icon('nightlight_hat', 0x2A2C40, ['', '', '', '', '.....2222222', '....211111123', '....211111123', '....2kkkkkk23', '...2111111123', '..222222222223', '.21111111111223', '.33333333333344', '..4444444444'],
       k=0xE8802E)
c.food('nightlight_candle_end', 'jar', 0xF2E4C4, a=0xE8802E, b=0xFFD890, c=0x8A6A4A)
c.food('nightlight_warm_milk', 'flask', 0xF4EEE4, a=0xFFF8EA, b=0xE8D8BC, c=0x8A7A64)
c.food('nightlight_biscuit', 'tablet', 0xC89A5A, a=0xE6BE80, b=0x8A6430, c=0x5A4020)

wire = c.mat('cf01_wire', 'metal', 0xA8B0C0)
coatm = c.mat('cf01_coat', 'cloth', 0x4A5372)
brassm = c.mat('cf01_brass', 'metal', 0xC8A444)
woodm = c.mat('cf01_wood', 'wood', 0x4A3226)
quiltm = c.mat('cf01_quilt', 'cloth', 0x6A5C90)
glowm = c.mat('cf01_glow', 'energy', 0xE8802E)
glassm = c.mat('cf01_glass', 'crystal', 0x9AB4F0)
cardm = c.mat('cf01_card', 'leather', 0xB89868)
rubber = c.mat('cf01_rubber', 'satin', 0x2C2C34)
redm = c.mat('cf01_red', 'enamel', 0xC03030)
voidm = c.mat('cf01_void', 'satin', 0x0C0C18)
creamm = c.mat('cf01_cream', 'enamel', 0xEDE4D0)


@model('nightlight_hanger', grip=(8, 1))
def hanger(m):
    """A wire coat hanger straightened into a blade: a card tube for a grip, shoulders bent down either side and the hook left on the point."""
    haft(m, -6, 6, 2.2, cardm, wire, [(-5, -2)], cap=cardm)
    m.beam((8, 12, 8), (1.2, 9, 8), 1.0, 1.0, wire)
    m.beam((8, 12, 8), (14.8, 9, 8), 1.0, 1.0, wire)
    m.rod(8, 6, 24, 1.2, wire)
    m.rod(8, 12, 20, 0.7, glowm, glow=True)
    m.arc(8, 26.4, 2.6, -40, 220, 1.0, 1.0, wire)
    m.box(7.2, 23.6, 7.4, 8.8, 24.8, 8.6, brassm)


@model('nightlight_ripper', grip=(8, 1), motion='dagger')
def ripper(m):
    """A seam ripper: a rubber handle, a long steel neck, a forked point and a red ball on the shorter prong."""
    haft(m, -4, 9, 2.4, rubber, redm, [(-3, 0)], cap=rubber)
    m.cone(8, 9, 17, 1.2, 0.8, wire, steps=3)
    m.box(6.2, 17, 7.4, 7.6, 29, 8.6, wire)
    m.box(8.4, 17, 7.4, 9.8, 24, 8.6, wire)
    m.crystal(9.1, 24, 27.6, 1.5, redm, tip=0.5, facets=6)
    m.box(6.4, 28, 7.6, 7.4, 31, 8.4, wire)


@model('nightlight_curtain_pole', grip=(8, 6), motion='polearm')
def curtain_pole(m):
    """A curtain pole with the curtain still on it: a wooden rod, brass rings and a heavy fold of cloth that hangs from them."""
    m.rod(8, -10, 24, 1.6, woodm)
    for y in (4, 8, 12, 16, 20):
        m.rod(8, y, y + 1.2, 2.8, brassm)
    for i, x in enumerate((5.0, 6.0, 7.0, 8.0, 9.0, 10.0)):
        m.box(x, 6, 6.6 + (i % 2) * 1.2, x + 1.0, 21 - (i % 3) * 2, 8.2 + (i % 2) * 1.2, quiltm)
    m.cone(8, 24, 28.5, 2.4, 0.8, brassm, steps=4)
    m.crystal(8, 28, 31, 1.3, brassm, tip=0.3, facets=6)


@model('nightlight_standard_lamp', grip=(8, 0), motion='staff')
def standard_lamp(m):
    """A standard lamp with the shade skewed: a round brass foot, a thin pole and a pleated shade with a low orange light in it."""
    m.cone(8, -11, -8, 4.2, 3.0, brassm, steps=2, facets=10)
    m.rod(8, -8, 16, 1.3, brassm)
    m.cone(8, 14, 26, 7.2, 3.6, quiltm, steps=5, facets=10)
    m.box(6.4, 16, 6.4, 9.6, 22, 9.6, glowm, glow=True)
    m.rod(8, 25, 28, 1.0, brassm)
    m.box(7.4, 28, 7.4, 8.6, 29.6, 8.6, brassm)


@model('nightlight_doorstop', grip=(8, 1), motion='hammer')
def doorstop(m):
    """A doorstop on a long handle: a rubber wedge on a wooden shaft with a stripe of brass where the door scuffed it."""
    haft(m, -6, 14, 2.0, woodm, cardm, [(-5, -1)], cap=brassm)
    for i in range(8):
        m.box(4.4 - i * 0.1, 14 + i * 1.4, 4.6 + i * 0.5, 11.6 + i * 0.1, 15.6 + i * 1.4, 11.4, rubber)
    m.box(4.2, 14, 4.4, 11.8, 15, 5.2, brassm)
    m.rod(8, 14, 25.5, 1.2, wire)


pickaxe('nightlight_slat_pick', 'steel', woodm, brassm, accent=wire, length=22, style='straight')
toolaxe('nightlight_wardrobe_axe', 'steel', woodm, rubber, accent=brassm, length=21, style='broad')
shovel('nightlight_dustpan', wire, woodm, rubber, length=24, style='scoop')
hoe('nightlight_peg_rake', woodm, woodm, brassm, length=24, style='hoe')
fishing_rod('nightlight_reel_rod', 'wood_bamboo', cardm, redm, accent=wire, length=36, style='reel')


@model('nightlight_spare_bulb', kind='block')
def spare_bulb(m):
    m.cone(8, 1, 3.4, 3.0, 3.0, brassm, steps=3, facets=10)
    m.cone(8, 3.4, 8, 3.0, 4.6, glassm, steps=3, facets=12)
    m.cone(8, 8, 13, 4.6, 0.8, glassm, steps=4, facets=12)
    m.box(7.2, 5, 7.2, 8.8, 9, 8.8, glowm, glow=True)
    m.box(6.8, 4, 7.6, 9.2, 4.4, 8.4, wire)


@model('nightlight_draught_snake', kind='block')
def draught_snake(m):
    m.box(1, 1, 5, 15, 5, 11, coatm)
    for x in (4, 8, 12):
        m.box(x - 0.4, 1, 4.8, x + 0.4, 5, 11.2, redm)
    m.box(14.4, 2, 6, 15.6, 4.6, 7, creamm)
    m.box(14.4, 2, 9, 15.6, 4.6, 10, creamm)


@model('nightlight_flat_key', kind='block')
def flat_key(m):
    m.box(2, 12, 7, 12, 14, 9, wire)
    m.box(2, 2, 7, 4, 14, 9, wire)
    m.box(1.4, 1, 6.6, 4.6, 3, 9.4, rubber)
    m.box(10, 12, 6.6, 12.4, 14.4, 9.4, brassm)


@model('nightlight_longcoat_helmet', kind='worn', gui=ICON_VIEW)
def longcoat_helmet(m):
    """A hat brim over nothing: a wide dark brim, a low crown with a brass band, and where the face would be only the black inside of it."""
    m.cone(8, 4.4, 5.8, 9.8, 9.0, coatm, steps=1, facets=16)
    m.cone(8, 5.8, 12, 6.2, 4.8, coatm, steps=4, facets=14)
    m.cone(8, 6.0, 7.6, 6.5, 6.5, brassm, steps=1, facets=14)
    m.box(3.2, 0.8, 1.4, 12.8, 4.4, 2.4, voidm)
    m.box(3.0, 0.4, 3.2, 13.0, 4.4, 13, voidm)
    m.rod(8, 12, 15.6, 0.9, brassm)
    m.arc(8.0, 17.4, 1.9, -30, 215, 0.9, 0.9, brassm)


@model('nightlight_longcoat_chestplate', kind='worn', gui=ICON_VIEW)
def longcoat_chestplate(m):
    """A long coat with the collar up, brass buttons down the middle and sleeves that hang straight. The hook of a hanger stands out over the shoulders."""
    m.box(4, 1.0, 5.2, 12, 13, 10.8, coatm)
    m.box(3.4, 12, 4.8, 12.6, 14.6, 11.2, coatm)
    m.box(4.6, 13.6, 4.4, 11.4, 16.4, 11.6, voidm)
    m.box(4.2, 14, 4.2, 5.4, 17, 11.8, coatm)
    m.box(10.6, 14, 4.2, 11.8, 17, 11.8, coatm)
    for x0, x1 in ((0.2, 4.0), (12, 15.8)):
        m.box(x0, 2.4, 4.8, x1, 13, 11.2, coatm)
        m.box(x0 - 0.1, 2.2, 4.7, x1 + 0.1, 3.4, 11.3, glowm)
    for y in (4, 6.6, 9.2):
        m.box(7.4, y, 4.6, 8.6, y + 1.0, 5.2, brassm)
    m.box(7.7, 1, 4.9, 8.3, 12, 5.2, voidm)
    m.rod(8, 16, 20, 0.9, brassm)
    m.arc(8.0, 21.6, 1.8, -30, 215, 0.9, 0.9, brassm)


icons('nightlight_longcoat', pieces=('leggings', 'boots'), main=coatm, trim=brassm, dark=voidm, accent=glowm, lit=glowm, legs='kilt', boots='shoes')


@armor('nightlight_longcoat')
def longcoat(s):
    """A long coat with the collar up and a hat brim over nothing. The coat tails hang to the knee in two halves with a vent between them, and the lining shows orange at the cuffs."""
    s.ramp('coat', ['7C86AA', '58628A', '3C4468', '262C48'], 'CcdD')
    s.ramp('lin', ['F2B068', 'D88A38', 'A45E20'], 'OoQ')
    s.ramp('void', ['1C1C2C', '10101C', '06060C'], 'VvW')
    s.ramp('brass', ['F2D878', 'C8A444', '8C6C2C'], 'ZzX')
    s.dot('L', 0xFFC060)

    h = s.head
    h.shade('coat')
    h.map('f', ['CcCCcCcd', 'cCcCcCdd', 'dddddddd', 'DDDDDDDD', 'VvVvVvVv', 'vVvvvVvV', 'VvvVvLVv', 'vWVvVvWv'])
    h.map('r', ['CcCCcCcd', 'cCcCcCdd', 'dddddddd', 'DDDDDDDD', 'VvvVvvVv', 'vVvvvVvV', 'VvvVvvVv', 'vWVvVvWv'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['CcCCcCcd', 'cCcCcCdd', 'dddddddd', 'DDDDDDDD', 'VvvVvvVv', 'vVvvvVvV', 'VvvVvvVv', 'vWVvVvWv'])
    h.map('t', ['CcccccCd', 'cCcCCcCd', 'ccCddCcd', 'cCdddDCd', 'cCdddDCd', 'ccCddCcd', 'cCcCCcCd', 'dddddddd'])
    s.hat.map('f', ['........', '........', 'dDDDDDDd', 'DdddddDD', '........', '........', '........', '........'])
    s.hat.map('r', ['........', '........', 'DDDDDDDD', 'DdddddDD', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['........', '........', 'dDDDDDDd', 'DdddddDD', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '..ZzZ...', '.Z....X.', '.z....X.', '.Z....X.', '..XzX...', '........', '........'])

    b = s.body
    b.shade('coat')
    b.map('f', ['CCZCCcCC', 'CCcOocCC', 'cdcOocdc', 'cdcoOcdc', 'cdZoOZdc', 'cdcWWcdc', 'cdcWWcdc', 'cdZWWZdc', 'DdDWWDdD', 'dDDWWDDd', 'dDdWWdDd', 'DddWWddD'])
    b.map('b', ['CCcCCcCC', 'CcCCcCcC', 'cCcdcCdc', 'cdcdcdcd', 'dcdcdcdc', 'cdcdcdcd', 'dcdWWdcd', 'cdcWWcdc', 'dDdWWdDd', 'dDDWWDDd', 'dDdWWdDd', 'DddWWddD'])
    for face in 'rl':
        b.map(face, ['CCcC', 'CcCc', 'cdcd', 'dcdc', 'cdcd', 'dcdc', 'cdcd', 'dcdc', 'DdDd', 'dDDd', 'dDdD', 'DddD'])
    b.map('t', ['CCcCCcCC', 'CcdddcCC', 'CcdddcCC', 'DDDDDDDD'])
    a = s.arm
    a.shade('coat')
    for face in 'frbl':
        a.map(face, ['CCcC', 'CcCc', 'cdcd', 'dcdc', 'cdcd', 'dcdc', 'cdcd', 'dcdc', 'DdDd', 'oOoO', 'OoOo', 'DDDD'])
    a.map('t', ['CCcC', 'CccC', 'CccC', 'DDDD'])
    w = s.waist
    w.shade('coat')
    for face in 'fb':
        w.map(face, ['cdcWWcdc', 'dcdWWdcd', 'DdDWWDdD', 'dDDWWDDd', 'dDdWWdDd', 'DddWWddD'], y=6)
    for face in 'rl':
        w.map(face, ['cdcd', 'dcdc', 'DdDd', 'dDDd', 'dDdD', 'DddD'], y=6)
    g = s.leg
    g.shade('coat')
    for face in 'frbl':
        g.map(face, ['cdcd', 'dcdc', 'cdcd', 'dcdc', 'cdcd', 'dcdc', 'DdDd', 'dDDd', 'DdDd', 'dDDd', 'oOoO', 'DDDD'])
    f = s.foot
    f.shade('void')
    for face in 'frbl':
        f.map(face, ['VvvV', 'vVVv', 'VvvV', 'OooO', 'oOOo', 'WWWW'], y=6)
    f.map('f', ['VvvV', 'vVVv', 'VLLV', 'OooO', 'oOOo', 'WWWW'], y=6)
    f.map('u', ['WWWW', 'WvvW', 'WvvW', 'WWWW'])

    lens = [20, 20, 19, 18, 11, 11, 18, 19, 20, 20]
    copykit.armor_tool.WING_SHAPES['coattails'] = [''.join('#' if (y < 3 or y < lens[x]) else '.' for x in range(10)) for y in range(20)]
    wings(s, 'coat', 'coattails', lining='lin', edge='void')
    k = s.wing
    for x in range(10):
        for y in range(3, lens[x]):
            if x in (4, 5) and y >= 8:
                k.put('b', x, y, 'W')
            elif (x * 2 + y) % 6 == 0:
                k.put('b', x, y, 'd')
            elif y == lens[x] - 1:
                k.put('b', x, y, 'D')


# Who is still out there.

@humanoid('nightlight_coatshape')
def coatshape(s):
    """A coat on a hook that is a little too tall: grey and blue wool to the floor, a collar turned up round nothing and the brass hook standing out of the top."""
    s.ramp('wool', ['7C86AA', '58628A', '3C4468', '262C48'], 'AaBb')
    s.ramp('void', ['1C1C2C', '10101C', '06060C'], 'VvW')
    s.cover('wool')
    s.body.vline('f', 4, 0, 12, 'b').vline('f', 3, 0, 12, 'b')
    s.body.rect('f', 1, 4, 2, 5, 'a').rect('f', 6, 4, 7, 5, 'a').rect('f', 1, 7, 2, 8, 'a').rect('f', 6, 7, 7, 8, 'a')
    s.arm.shade('wool', tone=1)
    s.leg.shade('wool', tone=2)
    s.head.shade('void')
    s.head.rect('f', 0, 0, 8, 8, 'V').rect('f', 2, 4, 3, 5, 'v').rect('f', 5, 4, 6, 5, 'v')
    k = s.kit
    k.at(0, 1.4, 0, 9.4, 3.4, 9.4, '58628A')
    k.at(0, 8.8, 0, 0.9, 3.2, 0.9, 'C8A444')
    k.at(1.2, 10.6, 0, 2.8, 0.9, 0.9, 'C8A444')
    k.at(0, 5.0, 0, 11, 0.6, 11, '1C2038')


@humanoid('nightlight_chairshape')
def chairshape(s):
    """A chair that is crouching under the clothes thrown over it: pale shirt for a body, a dark jumper for arms, a wooden back standing up behind and the legs of the chair for legs."""
    s.ramp('wood', ['8A6244', '664630', '4A3022', '2E1C14'], 'WwXx')
    s.ramp('shirt', ['E8E2D8', 'C4BEB4', '9A948C'], 'SsT')
    s.ramp('jumper', ['6A5C90', '4A4068', '2E2848'], 'JjK')
    s.cover('shirt')
    s.body.rect('f', 0, 3, 8, 7, 'J').rect('f', 0, 7, 8, 9, 'j')
    s.arm.shade('jumper', tone=1)
    s.leg.shade('wood', tone=1)
    s.head.shade('shirt')
    s.head.rect('f', 1, 3, 3, 5, 'K').rect('f', 5, 3, 7, 5, 'K')
    k = s.kit
    k.at(0, 3.0, -4.6, 9.4, 13, 0.9, '664630')
    k.at(0, 11.0, -4.6, 9.4, 1.0, 1.2, '8A6244')
    k.at(-3.6, -9, -4.6, 1.0, 7, 1.0, '4A3022')
    k.at(3.6, -9, -4.6, 1.0, 7, 1.0, '4A3022')
    k.at(0, 5.6, 0.4, 8.6, 0.8, 8.6, 'C4BEB4')


@humanoid('nightlight_heap')
def heap(s):
    """A heap of washing that has the back of a dog: grey and white cloth in lumps, a pair of folded-sock ears and a sleeve trailing from one side."""
    s.ramp('cloth', ['E0DCE8', 'B8B4C4', '8C889C', '5C586C'], 'AaBb')
    s.ramp('sock', ['F4F0E8', 'D4D0C8', 'A4A09C'], 'RrQ')
    s.cover('cloth')
    s.body.rect('f', 0, 2, 4, 6, 'R').rect('f', 4, 5, 8, 10, 'b').rect('f', 1, 8, 5, 11, 'r')
    s.arm.shade('cloth', tone=1)
    s.leg.shade('cloth', tone=2)
    s.head.shade('sock')
    s.head.rect('f', 1, 3, 3, 4, 'B').rect('f', 5, 3, 7, 4, 'B').hline('f', 6, 3, 5, 'b')
    k = s.kit
    k.at(-3.4, 8.0, 0, 2.2, 3.4, 1.6, 'D4D0C8', rot=('z', 14))
    k.at(3.4, 8.0, 0, 2.2, 3.4, 1.6, 'D4D0C8', rot=('z', -14))
    k.at(0, 0.5, 3.4, 9.0, 7.0, 4.8, 'B8B4C4')
    k.at(2.6, -2.5, -2.8, 4.2, 4.0, 4.0, '8C889C')


# Where they were: a bedroom at night, seen from the floor.

import places_nightlight  # noqa: E402

places_nightlight.draw(c)
