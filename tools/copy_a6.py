"""Copy A6, Windowsill: one pot plant. Terracotta pots the size of hills, saucers for lakes, a sill of flaking white paint and a low sun that is always at the window."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a6')
c.world(sky=0xCBE4F2, fog=0xEFE8D8, clouds=0xFFFFFF, cloud_height=300, fog_end=330, sun_at=55, daylight=1.0, stars=0.0, sunlight=0xFFE9B8, light=0x3A342C,
        music='minecraft:music.game', particle='white_ash', chance=0.003)
c.biome('sill_boards', grass=0xE8E2D0, water=0x7EC8E8, sky=0xCBE4F2, fog=0xEFE8D8, particle='white_ash', chance=0.004, temp=0.8)
c.biome('pot_hills', grass=0xC4883C, water=0x6AB8D8, sky=0xC4DCEC, fog=0xEBDCC4, particle='white_ash', chance=0.003, temp=0.9)
c.biome('saucer_lakes', grass=0xB8C8A0, water=0x5CB8E8, sky=0xCDE8F6, fog=0xE4EEEE, particle='dripping_water', chance=0.003, temp=0.6)
c.biome('loam_beds', grass=0x5E7A3A, water=0x4A8A8A, sky=0xBCD4DC, fog=0xD8D8C4, fog_end=200, particle='spore_blossom_air', chance=0.004, temp=0.7)

c.ground('pot_clay', 'speckle', 0xC4693C, accent=0x9C4A2A, second=0xE08A5A)
c.ground('sill_paint', 'planks', 0xEDE8DC, accent=0xD0C8B4, second=0xF8F4EC)
c.ground('potting_soil', 'speckle', 0x3A2A20, accent=0x6A5A48, second=0x201610)
c.ground('perlite', 'bubbles', 0xEFEDE6, accent=0xC8C4B8)
c.ore('potsherd', 0xE2A070, 'shard', 'shards', 'plate', host='pot_clay')
c.ore('greenglaze', 0x3E9A82, 'vein', 'curl', 'leaf', host='pot_clay')
c.ore('feedstone', 0x9CE05A, 'bead', 'beads', 'star', host='potting_soil')
c.ore('limescale', 0xF4F0E4, 'flake', 'crust', 'drop', host='perlite')
c.icon('can_rose', 0xB8C0C4, ['', '', '', '.....3333', '...33111133', '..3111111113', '.311k11k11k13', '.31k11k11k113', '.311k11k11k13', '.3111111111133', '..32222222233', '...3333333', '....3k3k3', '.....k.k'],
       k=0x3A4448)
c.food('cress_wrap', 'wrap', 0xD8C89C, a=0x7CBF48, b=0xB8E070, c=0x4A8030)
c.food('rooting_water', 'jar', 0xCFE8F4, a=0xA8D8F0, b=0xF4FFFF, c=0x5CA0C8)

clay = c.mat('ca06_clay', 'clay', 0xC4693C)
tin = c.mat('ca06_tin', 'metal', 0xB8C0C4)
leaf = c.mat('ca06_leaf', 'cloth', 0x4E8B3A)
lime = c.mat('ca06_lime', 'enamel', 0xF0ECE0)
glaze = c.mat('ca06_glaze', 'enamel', 0x3E9A82)
soilm = c.mat('ca06_soil', 'satin', 0x3A2A20)
glass = c.mat('ca06_glass', 'crystal', 0xCFE8F4)
mist = c.mat('ca06_mist', 'energy', 0x9ED8F4)


@model('trowel', grip=(8, 1))
def trowel(m):
    """A gardener's trowel: a wooden handle, a cranked neck and a pointed scoop with a green glaze down the middle and soil on the tip."""
    haft(m, -6, 4, 1.8, 'wood_birch', clay, [(-5, -2)], cap=clay)
    m.box(7.3, 4, 7.3, 8.7, 8, 8.7, tin)
    m.box(7.3, 7, 6.4, 8.7, 9, 8.2, tin)
    for i in range(16):
        w = max(0.4, 4.2 * (1 - (i / 16) ** 1.6))
        m.box(8 - w, 8 + i * 1.4, 6.4, 8 + w, 9.6 + i * 1.4, 7.6, tin)
    m.box(7.5, 9, 7.6, 8.5, 27, 7.9, glaze)
    m.box(7.2, 27.6, 6.4, 8.8, 30.4, 7.6, soilm)


@model('secateurs', grip=(8, 1), motion='dagger')
def secateurs(m):
    """Two crossed blades with a ring for each finger and a bolt at the crossing."""
    for sign, tex in ((-1, tin), (1, glaze)):
        for i in range(6):
            x = 8 + sign * (0.3 + i * 0.5) * -1
            m.box(x - 0.7, 6 + i * 3, 7.0 if sign < 0 else 8.0, x + 0.7, 9 + i * 3, 8.0 if sign < 0 else 9.0, tex)
        for i in range(4):
            x = 8 + sign * (0.6 + i * 0.9)
            m.box(x - 0.6, 5 - i * 2.5, 7.0 if sign < 0 else 8.0, x + 0.6, 7.5 - i * 2.5, 8.0 if sign < 0 else 9.0, clay)
        m.arc(8 + sign * 4.2, -4, 2.6, 0, 360, 1.0, 1.4, clay)
    m.box(7.4, 7, 6.8, 8.6, 8.4, 9.2, 'steel')


@model('seed_dibber', grip=(8, 6), motion='polearm')
def seed_dibber(m):
    """A dibber: a pointed stick with a crossbar for a handle and a ring cut in it for every hand's width of depth."""
    m.box(4, -8, 7, 12, -6.4, 9, 'wood_dark_oak')
    m.box(3.4, -8.4, 6.8, 4.6, -5.8, 9.2, clay)
    m.box(11.4, -8.4, 6.8, 12.6, -5.8, 9.2, clay)
    m.rod(8, -6.4, 22, 1.8, 'wood_birch')
    for y in (2, 7, 12, 17):
        m.rod(8, y, y + 0.8, 2.5, lime)
    m.cone(8, 22, 31, 1.6, 0.2, tin, steps=5)
    m.box(7.7, 23, 7.7, 8.3, 29, 8.3, mist, glow=True)


@model('billhook', grip=(8, 0), motion='axe')
def billhook(m):
    """A billhook: a long ash haft and a hooked blade with a beak at the back, the kind that takes a hedge down in one season."""
    haft(m, -8, 16, 1.8, 'wood_birch', clay, [(-7, -3), (6, 9)], cap=clay)
    m.box(6.4, 15, 6.8, 9.6, 18, 9.2, tin)
    m.arc(9, 23, 6.2, 30, 290, 2.2, 1.4, tin)
    m.arc(9, 23, 7.2, 40, 280, 0.8, 1.2, glaze)
    m.box(4, 20, 7.2, 7, 22, 8.8, tin)
    m.box(3, 21, 7.4, 4.4, 23.4, 8.6, tin)


@model('mister', grip=(8, -14), motion='staff')
def mister(m):
    """A plant mister on a stick: a glass bottle half full of lit water, a pump head and a nozzle that points the way it is aimed."""
    haft(m, -10, 8, 1.5, 'wood_birch', clay, [(-9, -6)], cap=clay)
    m.box(4.8, 8, 6.2, 11.2, 20, 9.8, glass)
    m.box(5.2, 8.4, 6.6, 10.8, 15, 9.4, mist, glow=True)
    m.box(6.4, 20, 7, 9.6, 22, 9, lime)
    m.box(6, 22, 6.6, 12.5, 25, 9.4, lime)
    m.box(12.5, 23, 7.4, 15, 24.4, 8.6, tin)
    m.box(4.2, 18, 7.2, 6, 21, 8.8, clay)
    m.crystal(8, 25, 30, 1.2, leaf, tip=0.3, lean=1.2, facets=6)


pickaxe('pot_pick', 'steel', 'wood_birch', clay, accent=lime, length=22, style='straight')
toolaxe('lopper', 'steel', 'wood_birch', glaze, accent=tin, length=21, style='felling')
shovel('bulb_spade', tin, 'wood_birch', clay, length=24, style='square')
hoe('sill_rake', 'steel', 'wood_dark_oak', clay, length=24, style='sickle')
fishing_rod('string_rod', 'wood_bamboo', lime, clay, accent=glaze, length=36, style='plain')


@model('seed_packet', kind='block')
def seed_packet(m):
    m.box(3.5, 1, 7, 12.5, 14, 9, lime)
    m.box(3.5, 12.6, 6.8, 12.5, 14, 9.2, clay)
    m.box(5, 4, 6.8, 11, 10, 7.1, leaf)
    m.box(6.8, 5, 6.7, 9.2, 9, 6.9, glaze)


@model('spare_saucer', kind='block')
def spare_saucer(m):
    m.cone(8, 1, 3.4, 4.2, 6.6, clay, steps=3, facets=14)
    m.cone(8, 3.4, 4.4, 5.4, 5.4, glass, steps=1, facets=14)
    m.box(7.2, 4.4, 7.2, 8.8, 5.6, 8.8, mist, glow=True)


@model('care_label', kind='block')
def care_label(m):
    m.box(7.5, 0, 7.5, 8.5, 9, 8.5, 'wood_birch')
    m.box(3.5, 8, 7.2, 12.5, 15, 8.8, lime)
    m.box(4.5, 9.4, 6.9, 11.5, 9.8, 7.3, soilm)
    m.box(4.5, 11, 6.9, 10, 11.4, 7.3, soilm)
    m.box(4.5, 12.6, 6.9, 8, 13, 7.3, soilm)
    m.box(10.4, 12, 6.9, 11.6, 14, 7.3, mist, glow=True)


@model('repotter_helmet', kind='worn', gui=ICON_VIEW)
def repotter_helmet(m):
    """A clay pot worn upside down: a rim of limescale round the face, a dark slit to see through and a sprig out of the drainage hole."""
    m.box(0.4, 2.6, 0.4, 15.6, 5.2, 15.6, lime)
    m.cone(8, 5.2, 13, 7.5, 5.2, clay, steps=4, facets=12)
    m.box(1.6, 5.2, 0.2, 14.4, 6.4, 1.0, clay)
    m.box(2.8, 7.2, 0.4, 13.2, 9.2, 1.0, soilm)
    m.box(7, 13, 7, 9, 13.6, 9, soilm)
    m.box(7.5, 13.6, 7.5, 8.5, 18, 8.5, leaf)
    m.crystal(8, 17, 24, 1.6, leaf, tip=0.2, lean=3.2, facets=6)
    m.crystal(8, 16, 22, 1.4, leaf, tip=0.2, lean=-3.0, facets=6)
    m.crystal(8, 18, 26, 1.2, glaze, tip=0.3, facets=6)


@model('repotter_chestplate', kind='worn', gui=ICON_VIEW)
def repotter_chestplate(m):
    """A leaf apron under a clay saucer worn as a collar. A plant label stands in the pocket and a saucer sits on each shoulder."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, leaf)
    m.cone(8, 12.6, 14.2, 7.6, 7.6, clay, steps=1, facets=14)
    m.cone(8, 14.2, 14.8, 7.9, 7.9, lime, steps=1, facets=14)
    for x0, x1 in ((0.4, 4.4), (11.6, 15.6)):
        m.box(x0, 10.6, 4.8, x1, 12, 11.2, clay)
        m.box(x0 - 0.2, 12, 4.6, x1 + 0.2, 12.6, 11.4, lime)
    m.box(5.6, 4.6, 4.8, 10.4, 8, 5.4, soilm)
    m.box(7.6, 7, 4.7, 8.4, 14, 5.2, 'wood_birch')
    m.box(6.4, 12, 4.6, 9.6, 14.4, 5.0, lime)
    m.box(4, 2.6, 5.2, 12, 4, 10.8, clay)


icons('repotter', pieces=('leggings', 'boots'), main=leaf, trim=clay, dark=soilm, accent=lime, lit=mist, legs='wraps', boots='boots')


@armor('repotter')
def repotter(s):
    """A pot for a helmet with a sprig out of it, a saucer collar and saucer shoulders over a leaf apron, and behind it a curtain of vines that hangs to the knee in
    strands of different lengths."""
    s.ramp('clay', ['E69A6C', 'C4693C', '8E4624', '5A2A14'], 'CcdD')
    s.ramp('leaf', ['B4E070', '74B048', '48802E', '265018'], 'FfhH')
    s.ramp('soil', ['6A4E3A', '4A3626', '2E2018'], 'SsY')
    s.ramp('lime', ['FFFFF4', 'E8E4D4', 'BCB8A4'], 'ZzX')
    s.dot('L', 0x9FE0FF)

    h = s.head
    h.shade('clay')
    h.map('f', ['ZzZzzZzX', 'CcCccCcd', 'ccccccdd', 'cYYYYYYd', 'cYLYYLYd', 'CcccccCd', 'ZzZzzZzX', 'dDdDDdDD'])
    h.map('r', ['ZzZzzZzX', 'CcCccCcd', 'CcccccCd', 'ccCccccd', 'CcccccCd', 'CcCccCcd', 'ZzZzzZzX', 'dDdDDdDD'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['ZzZzzZzX', 'CcCccCcd', 'CcccccCd', 'ccCccccd', 'CcccccCd', 'CcCccCcd', 'ZzZzzZzX', 'dDdDDdDD'])
    h.map('t', ['ZzzzzzzX', 'ZccCCccX', 'ZcCDDCcX', 'ZcDYYDcX', 'ZcDYYDcX', 'ZcCDDCcX', 'ZccCCccX', 'XzzzzzzX'])
    s.hat.map('f', ['...Ff...', '..FfFh..', '.FfFhFh.', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['..Ff....', '.FfFh...', '..FhH...', '...Hh...', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['...Ff...', '..FfFh..', '.FfFhFh.', '...Hh...', '........', '........', '........', '........'])
    s.hat.map('t', ['..FfF...', '.FfFhF..', 'FfFHhFh.', '.FhHhFf.', '..hHFf..', '...hF...', '........', '........'])

    b = s.body
    b.shade('leaf')
    b.map('f', ['ZzZzzZzX', 'CcCCccCd', 'dFfFFfFd', 'FfhFFhfF', 'FfFYYFfF', 'FfFsSFfh', 'FhFSsFhF', 'hFfFFfFh', 'FfhFFhFf', 'ZXZXZXZX', 'CcCCccCd', 'dDdDDdDD'])
    b.map('b', ['ZzZzzZzX', 'CcCCccCd', 'FfhFfFhF', 'fFhFFhFf', 'FhFfFhFf', 'hFfhFfFh', 'FfhFfFhF', 'fFhFFhFf', 'FhFfFhFf', 'ZXZXZXZX', 'CcCCccCd', 'dDdDDdDD'])
    for face in 'rl':
        b.map(face, ['ZzzX', 'CccD', 'FfhH', 'FfhH', 'hFfh', 'FfhH', 'hFfh', 'FfhH', 'FhfH', 'ZXZX', 'CccD', 'dDDD'])
    b.map('t', ['ZzzzzzzX', 'ZccCCccX', 'ZccccccX', 'XzzzzzzX'])
    a = s.arm
    a.shade('leaf')
    for face in 'frbl':
        a.map(face, ['ZzzX', 'CccD', 'CccD', 'dDDd', 'FfhH', 'hFfh', 'FfhH', 'hFfh', 'FfhH', 'ZXZX', 'CccD', 'dDDD'])
    a.map('t', ['ZzzX', 'ZccX', 'ZccX', 'XzzX'])
    w = s.waist
    w.shade('leaf')
    for face in 'fb':
        w.map(face, ['ZXZXZXZX', 'FfhFFhfF', 'hFfhhfFh', 'FhFfFhFf', 'CcCCccCd', 'dDdDDdDD'], y=6)
    for face in 'rl':
        w.map(face, ['ZXZX', 'FfhH', 'hFfh', 'FhfH', 'CccD', 'dDDD'], y=6)
    g = s.leg
    g.shade('leaf')
    for face in 'frbl':
        g.map(face, ['hFfH', 'FfhH', 'hFfh', 'FfhH', 'CccD', 'CccD', 'FfhH', 'hFfh', 'FfhH', 'hFfh', 'ZXZX', 'CccD'])
    f = s.foot
    f.shade('clay')
    for face in 'frbl':
        f.map(face, ['ZzzX', 'CccD', 'CccD', 'CcCD', 'cdcD', 'dDDD'], y=6)
    f.map('f', ['ZzzX', 'CccD', 'CLLD', 'CccD', 'cdcD', 'dDDD'], y=6)
    f.map('u', ['dDDd', 'DddD', 'DddD', 'dDDd'])

    lens = [20, 17, 0, 13, 19, 0, 10, 18, 15, 0]
    copykit.armor_tool.WING_SHAPES['vines'] = [''.join('#' if (y < 3 or y < lens[x]) else '.' for x in range(10)) for y in range(20)]
    wings(s, 'leaf', 'vines', lining='soil', edge='soil')
    k = s.wing
    for x in range(10):
        for y in range(3, lens[x]):
            if (x * 3 + y) % 5 == 0 and lens[x] > 0:
                k.put('b', x, y, 'F')
            elif (x + y * 2) % 7 == 0 and lens[x] > 0:
                k.put('b', x, y, 'h')


# Who is still out there.

@humanoid('windowsill_cutting')
def cutting(s):
    """A stem cutting that stood up in its jar of water and left: pale green all over, white roots for feet and two leaves for ears."""
    s.ramp('stem', ['C8EC98', '98CC68', '6AA444', '3E7428'], 'AaBb')
    s.ramp('root', ['FFFFF0', 'E0DCC8', 'B4B09C'], 'RrQ')
    s.cover('stem')
    s.body.rect('f', 0, 4, 8, 5, 'b').rect('f', 0, 9, 8, 10, 'b').vline('f', 4, 0, 12, 'B')
    s.arm.shade('stem', tone=1)
    s.leg.shade('stem', tone=2)
    s.leg.rect('f', 0, 9, 4, 12, 'R').rect('b', 0, 9, 4, 12, 'R')
    s.head.shade('stem')
    s.head.rect('f', 1, 3, 3, 4, 'b').rect('f', 5, 3, 7, 4, 'b').hline('f', 6, 3, 5, 'B')
    k = s.kit
    k.at(-3.6, 5.6, 0, 3.4, 0.6, 2.4, '6AA444', rot=('z', 25))
    k.at(3.6, 5.6, 0, 3.4, 0.6, 2.4, '6AA444', rot=('z', -25))
    k.at(0, -6.2, 0, 9.4, 0.8, 5.4, 'CFE8F4')


@humanoid('windowsill_drip')
def drip(s):
    """One drop that learned to walk: clear blue with a bright edge, a dark pair of eyes and a point on the top of its head."""
    s.ramp('wet', ['F4FFFF', 'B8E4F8', '7CC0E8', '4A90C0'], 'WwvV')
    s.cover('wet')
    for part in (s.body, s.arm, s.leg):
        part.shade('wet')
    s.body.rect('f', 1, 2, 3, 5, 'W').vline('f', 6, 2, 9, 'V')
    s.head.shade('wet')
    s.head.rect('f', 1, 3, 3, 5, 'V').rect('f', 5, 3, 7, 5, 'V').rect('f', 3, 6, 5, 7, 'v')
    k = s.kit
    k.at(0, 4.6, 0, 4, 1.2, 4, 'B8E4F8')
    k.at(0, 5.6, 0, 2.4, 1.0, 2.4, 'B8E4F8')
    k.at(0, 6.4, 0, 1.0, 1.0, 1.0, 'F4FFFF')


@humanoid('windowsill_pruner')
def pruner(s):
    """The one who stayed to tend it. A straw hat as wide as a table, a green apron and a pair of shears held open at the ready."""
    s.ramp('apron', ['78B048', '58903A', '3C6A28', '244A18'], 'AaPp')
    s.ramp('skin', ['D8C0A8', 'B89C84', '8C7660'], 'HhJ')
    s.ramp('cloth', ['C8C0A8', '9E967E', '74705C'], 'CcX')
    s.cover('cloth')
    s.body.rect('f', 1, 2, 7, 11, 'A').rect('f', 2, 4, 6, 6, 'a').rect('f', 3, 5, 5, 6, 'p')
    s.arm.shade('cloth', tone=1)
    s.leg.shade('cloth', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'X').rect('f', 5, 3, 7, 4, 'X').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 5.2, 0, 14, 0.8, 14, 'D8C47E')
    k.at(0, 6.4, 0, 6.4, 1.8, 6.4, 'D8C47E')
    k.at(0, 5.6, 0, 6.6, 0.6, 6.6, '58903A')
    k.at(-6.4, 0, 3.4, 0.8, 7, 0.6, 'B8C0C4', rot=('z', 14))
    k.at(-4.6, 0, 3.4, 0.8, 7, 0.6, 'B8C0C4', rot=('z', -14))


# Where they were. A floor is at y 0 and people stand at y 1.

import places_windowsill  # noqa: E402

places_windowsill.draw(c)
