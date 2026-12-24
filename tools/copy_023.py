"""Copy 23, Kiln: a world that went through a firing. Celadon downs crazed all over, blue and white stacks of bowls, dunes of clay
dust with sherds in them, a black firebox crust over ovens that are still lit. The light is the long amber of a kiln cooling."""

from copykit import *  # noqa: F401,F403

c = Copy('23')
c.world(sky=0xE8C8A0, fog=0xF0D4B0, clouds=0xF4E0C8, cloud_height=260, sun_at=62, daylight=0.9, sunlight=0xFFD8A0, light=0x1A1008, block_light=0xFFB070,
        music='minecraft:music.game', particle='white_ash', chance=0.003)
c.biome('glazed_downs', grass=0x9CC8A8, foliage=0xA8D8B8, water=0x5A9A8A, sky=0xCDE4D4, fog=0xE4F0E8, particle='white_ash', chance=0.002, temp=0.8)
c.biome('cobalt_steeps', grass=0x6A8AC8, foliage=0x5A7AC0, water=0x2A4CA8, sky=0xB0C4EC, fog=0xDCE4F6, particle='white_ash', chance=0.002, temp=0.5)
c.biome('bisque_dunes', grass=0xC8A880, foliage=0xB89870, water=0x8A7A6A, sky=0xEECAA6, fog=0xF6DCC0, particle='white_ash', chance=0.01, temp=1.6)
c.biome('firebox', grass=0x6A4A3A, foliage=0x5A3A2A, water=0x8A4A2A, sky=0xC86A38, fog=0xA8502A, fog_end=110, particle='ash', chance=0.03, temp=2.0)
c.biome('slip_flats', grass=0xA8A898, foliage=0x989888, water=0xC8C4B8, sky=0xD4D0C8, fog=0xE6E2DA, fog_end=130, particle='dripping_water', chance=0.004, temp=0.6)

c.ground('celadon_glaze', 'crackle', 0x8CC8B0, accent=0x3A6A5E, second=0xC0E6D4)
c.ground('cobalt_glaze', 'swirl', 0x2E54B0, accent=0xE8EEF8, second=0x6A8ADA)
c.ground('bisque', 'speckle', 0xE2C2A0, accent=0xB08A68, second=0xF2DCC4)
c.ground('oven_brick', 'brick', 0x7A3A26, accent=0xFF9A40, second=0x4A2418)
c.ore('celadon', 0x7FC8A4, 'drop', 'lump', 'gem', host='bisque')
c.ore('biscuit', 0xE8B888, 'cube', 'block', 'plate', host='white_terracotta')
c.ore('cobalt_slip', 0x3A64D8, 'vein', 'crust', 'drop', host='terracotta')
c.ore('crazing', 0xF4FFF8, 'wire', 'shards', 'disc', host='brown_terracotta')
c.icon('waster_sherd', 0x8CC8B0, ['', '......222', '....2211122', '...211111k22', '..21k11111kg', '..2111111kg3', '.2111kk11g33', '.211111kg333', '.21111g13334', '..211g133344', '..2gg3333bbb', '..bbbbbbbbb', '...bbbbbbb', '....bbbbb'],
       k=0x3A6A5E, g=0xF0C040, b=0xE2C2A0)
c.food('ember_potato', 'egg', 0xC8904A, a=0xF0C070, b=0x6A3A1A)
c.food('crackle_tea', 'kettle', 0x8CC8B0, a=0xC0E6D4, b=0x3A6A5E, c=0xE2C2A0)

cel = c.mat('c23_celadon', 'enamel', 0x8CC8B0)
cob = c.mat('c23_cobalt', 'enamel', 0x2E54B0)
bis = c.mat('c23_bisque', 'clay', 0xE2C2A0)
gold = c.mat('c23_gold', 'metal', 0xF0C040)
brick = c.mat('c23_brick', 'rock', 0x7A3A26)
porc = c.mat('c23_porcelain', 'enamel', 0xEEF2F6)
ember = c.mat('c23_ember', 'energy', 0xFF8A30)


@model('mended_sherd', grip=(8, 2))
def mended_sherd(m):
    """A curved sherd off the shoulder of a pot too big to have been made, ground to an edge. Glazed on the outside, bare clay
    at the break and a seam of gold zigzagging down it where it was mended once."""
    haft(m, -6, 5, 1.8, bis, 'wrap_brown', [(-5, -3), (0, 2)])
    m.cone(8, -9.5, -6, 2.4, 1.7, cob, steps=2)
    m.arc(8, 3.5, 5, 205, 335, 1.6, 2.8, cob, segs=7)
    m.arc(8, 3.5, 5.9, 215, 325, 0.6, 3.0, gold, segs=6)
    m.ribbon([(8.6, 5), (6.4, 12), (5.6, 19), (6.6, 25), (9.4, 31)], 5.6, 1.2, 1.4, cel, edge=bis, edge_width=0.7)
    m.ribbon([(8.8, 7), (6.0, 11), (7.6, 15), (5.0, 20), (7.0, 24), (7.2, 28)], 0.55, 0.45, 1.7, gold)
    for x, y in ((6.4, 9), (11.6, 16), (7.8, 21), (11.2, 23)):
        m.box(x - 0.25, y - 0.6, 7.1, x + 0.25, y + 0.6, 8.9, 'c23_bisque')
    m.box(7.6, 4.2, 6.9, 8.4, 5.0, 9.1, ember, glow=True)


@model('wheelhead', grip=(8, 0), motion='hammer')
def wheelhead(m):
    """The turning head of a potter's wheel on a handle, with a pot half thrown on it. The clay is still wet at the lip."""
    haft(m, -9, 13, 1.9, 'wood_dark_oak', 'wrap_black', [(-8, -5), (4, 6)], bands=(11.6,), band=gold)
    m.cone(8, 13, 15.6, 7.6, 7.6, brick, steps=1, facets=12)
    m.ring(8, 14.3, 7.6, 0.8, 0.8, gold, segs=16, plane='xz')
    m.cone(8, 15.6, 22, 4.6, 3.2, bis, steps=4, facets=10)
    m.cone(8, 22, 24, 3.2, 3.8, bis, steps=2, facets=10)
    for y in (17, 19, 21):
        m.ring(8, y, 4.3 - (y - 17) * 0.25, 0.35, 0.35, 'clay_brown', segs=12, plane='xz')
    m.box(5.2, 12.2, 5.2, 10.8, 13.0, 10.8, ember, glow=True)


@model('glaze_ladle', grip=(8, 2), motion='staff')
def glaze_ladle(m):
    """A long ladle with a deep blue bowl, still brimming with celadon glaze that runs down over the rim and down the handle."""
    haft(m, -10, 22, 1.6, 'wood_birch', cob, [(-9, -7), (4, 6)], bands=(12, 18), band=porc)
    m.cone(8, 21.6, 26, 2.6, 5.4, cob, steps=4, facets=10)
    m.ring(8, 26, 5.4, 0.7, 0.7, porc, segs=12, plane='xz')
    m.box(4.2, 24.6, 4.2, 11.8, 25.8, 11.8, cel, glow=True)
    m.ribbon([(12.8, 26), (13.2, 22), (12.6, 19), (13, 16)], 0.9, 0.5, 1.1, cel)
    m.ribbon([(3.2, 25.6), (3.4, 23), (5.4, 21.6), (7.0, 18), (6.9, 12)], 0.8, 0.45, 1.0, cel)
    m.box(7.1, 9, 6.9, 8.9, 10.2, 9.1, cel)


bow('updraught_bow', brick, 'wood_charred', gold, accent=cel, glow=ember, length=36, style='long', string='white_wool')
dagger('fettling_knife', 'steel', 'wood_birch', cel, accent=gold, length=12, style='leaf', guard='disc')

pickaxe('sherd_pick', cel, 'wood_oak', 'wrap_cord', accent=bis, length=22, style='mattock')
toolaxe('stoking_axe', 'dark_iron', 'wood_charred', brick, accent=ember, length=21, style='hatchet')
shovel('slip_spade', bis, 'wood_birch', cob, accent=porc, length=25, style='spade')
hoe('wedging_hoe', 'steel', 'wood_spruce', cel, accent=gold, length=24, style='hoe')
fishing_rod('slip_pit_rod', 'wood_bamboo', 'wrap_cord', cob, glow=cel, length=34, style='plain')


@model('firing_cone', kind='block')
def firing_cone(m):
    """Three firing cones in a pad of clay. The first stands, the second leans and the third has bent right over."""
    m.box(2, 1, 5, 14, 2.6, 11, bis)
    m.cone(4.5, 2.6, 10.5, 1.4, 0.3, porc, steps=3, facets=4)
    m.rbox(8, 6.2, 8, 2.2, 7.6, 2.2, porc, axis='z', angle=-22)
    m.rbox(11.8, 4.6, 8, 2.0, 5.6, 2.0, 'c23_celadon', axis='z', angle=-55)
    m.box(12.8, 2.6, 7.2, 14.6, 3.6, 8.8, 'c23_celadon')
    m.box(3.6, 2.6, 5.6, 5.4, 3.2, 6.2, ember, glow=True)


@model('sagger', kind='block')
def sagger(m):
    """A squat clay box for firing a pot in, with a lid and three holes for the heat."""
    m.cone(8, 1, 9, 6, 6, 'clay_orange', steps=1, facets=12)
    m.cone(8, 9, 10.4, 6.6, 6.6, bis, steps=1, facets=12)
    m.cone(8, 10.4, 11.8, 1.6, 1.4, bis, steps=1)
    for x in (4.4, 8, 11.6):
        m.box(x - 0.8, 4, 1.8, x + 0.8, 5.6, 2.4, ember, glow=True)
    m.ring(8, 3, 6.2, 0.6, 0.6, 'clay_brown', segs=12, plane='xz')


@model('cracked_lid', kind='block')
def cracked_lid(m):
    """A pot lid in two pieces with the knob still on one of them and the break mended in gold."""
    m.cone(6.6, 1, 3.4, 5.6, 4.0, cel, steps=2, facets=10)
    m.cone(6.6, 3.4, 5.6, 1.4, 1.8, cob, steps=2)
    m.rbox(12.6, 2.2, 9, 3.2, 1.8, 5.2, cel, axis='y', angle=30)
    m.bar(9.6, 2, 13.6, 6, 0.5, 0.6, gold, zc=8)
    m.box(6.2, 5.6, 6.2, 7.0, 6.2, 7.0, gold)


icons('goldmend', main=cel, trim=gold, dark=bis, accent=cob, lit=ember, helm='cap', face='slit', top='stem', arms='pads', front='core', legs='kilt', boots='boots')


@armor('goldmend')
def goldmend(s):
    """A suit thrown as one great vessel and fired: a jar lid for a helm with its knob on top and two holes for eyes, a round
    belly crazed all over and mended in gold where it broke, the foot ring flared into a skirt and glazed boots that ran in the
    firing. The back is the side that broke worst and has the most gold in it."""
    s.ramp('celadon', ['D4F0E2', '9CD2BA', '6AA890', '3E7464'], 'Cckq')
    s.ramp('gold', ['FFF0A0', 'F0C040', 'A87A18'], 'GgY')
    s.ramp('cobalt', ['6A8ADA', '2E54B0', '182C6A'], 'BbN')
    s.ramp('bisque', ['F6E0C8', 'E2C2A0', 'A8845E'], 'Ppm')
    s.dot('x', 0x2A4A44)
    s.dot('O', 0xFFB050)
    s.dot('Z', 0x1A1010)
    h = s.head
    h.shade('celadon')
    h.map('f', ['CCCCCCCC', 'qqqqqqqq', 'cCccccCc', 'cZOkkOZc', 'ccZccZcc', 'BbBbBbBb', 'cccGcccc', 'kkkGkkkk'])
    h.map('r', ['CCCCCCCC', 'qqqqqqqq', 'cCcccccc', 'ccccxccc', 'cccxcccc', 'bBbBbBbB', 'cccccGcc', 'kkkkkGkk'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['CCCCCCCC', 'qqqqqqqq', 'cGccccGc', 'ccGccGcc', 'cccGGccc', 'BbBGBbBb', 'cccGcccc', 'kkkYkkkk'])
    h.map('t', ['CCCCCCCC', 'CccccccC', 'CccGGccC', 'CcGggGcC', 'CcGggGcC', 'CccGGccC', 'CccccccC', 'CCCCCCCC'])
    # The lid sits proud of the jar all round, with the knob in gold on top.
    for face in 'frlb':
        s.hat.map(face, ['CcCcCcCc', 'kqkqkqkq'])
    s.hat.map('t', ['........', '........', '...GG...', '..GggG..', '..GggY..', '...YY...', '........', '........'])
    b = s.body
    b.shade('celadon')
    b.map('f', ['BbBbBbBb', 'NNNNNNNN', 'cCccccCc', 'Gcccccxc', 'cGccccxc', 'cGGcccck', 'cccGcccc', 'ccccGGcc', 'kccccxGc', 'BbBbBbBG', 'PpPpPpPp', 'mmmmmmmm'])
    b.map('b', ['BbBbBbBb', 'NNNNNNNN', 'cGccccGc', 'cGccccGc', 'ccGccGcc', 'cccGGccc', 'ccGccGcc', 'cGccccGc', 'Gccxcccg', 'BGBbBbGb', 'PpPpPpPp', 'mmmmmmmm'])
    b.map('r', ['bBbB', 'NNNN', 'cCcc', 'cccc', 'Gccc', 'cGcc', 'ccGc', 'cccc', 'kccc', 'BbBb', 'pPpP', 'mmmm'])
    b.copy('r', 'l', flip=True)
    b.notch('f', 'b', [0, 1, 0, 0, 0, 0, 1, 0])
    a = s.arm
    a.shade('celadon', rows=(0, 7))
    for face in 'frbl':
        a.map(face, ['GgGg', 'CcCc', 'cccc', 'cGGc', 'kccc', 'BbBb', 'NNNN'])
    a.map('t', ['GGGG', 'GccG', 'GccG', 'GGGG'])
    w = s.waist
    w.shade('bisque', rows=(6, 12))
    w.map('f', ['BbBbBbBb', 'PpPpPpPp', 'pPmPpGpP', 'PpPpmPgP', 'mPpPpPpm', 'mmmmmmmm'], y=6)
    w.map('b', ['BbBbBbBb', 'PGPpPpGP', 'pPgPpgPp', 'PpPGGpPp', 'mPpPpPpm', 'mmmmmmmm'], y=6)
    w.map('r', ['BbBb', 'PpPp', 'pPmP', 'PpPp', 'mPpm', 'mmmm'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('bisque')
    for face in 'frbl':
        g.map(face, ['PpPp', 'pPpP', 'PpGp', 'pPpP', 'BbBb', 'NNNN', 'PpPp', 'pPmP', 'PpPp', 'mPpm', 'PpPp', 'mmmm'])
    g.notch('f', 'b', [0, 1, 1, 0])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['CcCc', 'ckcC', 'kcck', 'cqkc', 'qkqk', 'qqqq'], y=6)
    f.map('f', ['CcCc', 'cGck', 'kcck', 'cqkc', 'qkqk', 'qqqq'], y=6)
    f.shade('celadon', faces='u')


@humanoid('kilnworld_greenware')
def kilnworld_greenware(s):
    """A figure of unfired clay, grey and wet, with thumbprints all over it and a face pressed in by somebody in a hurry."""
    s.ramp('wet', ['B4ACA0', '948A7E', '6E655A', '4A4239'], 'WwvV')
    s.ramp('slip', ['E8E2D8', 'C8C0B4'], 'Ss')
    s.cover('wet')
    for part in (s.body, s.leg):
        for face in 'frbl':
            part.dots(face, 'v', (1, 2), (2, 6), (1, 9), (3, 4))
    s.body.dots('f', 'S', (2, 3), (5, 5), (3, 8), (6, 10))
    s.head.shade('wet')
    s.head.rect('f', 1, 2, 3, 4, 'V').rect('f', 5, 2, 7, 4, 'V').hline('f', 6, 2, 6, 'V').dots('f', 'v', (4, 4), (4, 5))
    k = s.kit
    k.at(-3.6, 1, 4.2, 1.4, 4.6, 1.2, 'C8C0B4')
    k.at(2.4, -1.4, 4.2, 1.0, 3.4, 1.0, 'C8C0B4')
    k.at(0, 8.4, 0, 7.6, 1.0, 7.6, '6E655A')


@humanoid('kilnworld_stoker')
def kilnworld_stoker(s):
    """Black with soot from head to foot except the eyes. A bellows hangs on its back and its hands are red to the wrist."""
    s.ramp('soot', ['4A4440', '322E2C', '1E1C1A', '100E0E'], 'SsdD')
    s.ramp('hot', ['FFE080', 'FF8A30', 'C04A18'], 'HhR')
    s.ramp('hide', ['A07A50', '7A5634', '4E3420'], 'LlE')
    s.cover('soot')
    for face in 'frbl':
        s.arm.map(face, ['hhhh', 'HhHh', 'RhRh', 'RRRR'], y=8)
    s.head.shade('soot')
    s.head.rect('f', 1, 3, 3, 4, 'H').rect('f', 5, 3, 7, 4, 'H').hline('f', 6, 2, 6, 'D')
    s.body.rect('b', 1, 2, 7, 10, 'l').hline('b', 2, 1, 7, 'L').hline('b', 6, 1, 7, 'E').hline('b', 9, 1, 7, 'L')
    k = s.kit
    k.at(0, 2, -4.6, 5, 7, 1.4, '7A5634')
    k.at(0, -2.4, -5.6, 1.2, 3.4, 1.2, '322E2C')
    k.at(0, 8.4, 0, 8.4, 0.8, 8.4, '1E1C1A')


@humanoid('kilnworld_fireman')
def kilnworld_fireman(s):
    """He keeps the big kiln. A leather apron to the shins and gloves to the elbow. His hood has a round brick spyhole
    set in the face with the fire showing through it."""
    s.ramp('apron', ['A06A40', '7A4A28', '54301A', '341C0E'], 'AaeE')
    s.ramp('brick', ['B8644A', '8A4430', '5A2A1C'], 'BbK')
    s.ramp('fire', ['FFF0A0', 'FFB040', 'E06018'], 'FfX')
    s.cover('apron')
    s.body.vline('f', 1, 0, 12, 'E').vline('f', 6, 0, 12, 'E').hline('f', 4, 2, 6, 'a').hline('f', 8, 2, 6, 'e')
    s.head.shade('brick')
    s.head.map('f', ['BbBbBbBb', 'bKbbKbbK', 'BbKKKKbB', 'bKXffXKb', 'bKfFFfKb', 'BbKXXKbB', 'bKbbbbKb', 'KKKKKKKK'])
    s.leg.shade('apron', tone=2)
    k = s.kit
    k.at(0, 3.6, 4.6, 3.2, 3.2, 0.8, '5A2A1C')
    k.at(0, 3.6, 4.9, 1.8, 1.8, 0.4, 'FFB040', glow=True)
    k.at(0, 8.4, 0, 9, 1.2, 9, '8A4430')
    k.at(0, 9.6, 0, 4, 1.2, 4, '5A2A1C')


import places_kilnworld  # noqa: E402

places_kilnworld.draw(c)
