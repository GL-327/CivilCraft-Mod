"""Copy E6, Inside the Bone: the spongy middle of one bone at the size of a country. Struts and arches of pale lattice, terraces of hard shell, lakes of red marrow and
fields of knit bone where an old break set. The ground has a pulse and anything dug out of it is laid again the next day."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e6')
c.world(sky=0xF2E6DC, fog=0xE9CFC4, clouds=None, fog_start=40, fog_end=260, sun_at=35, daylight=0.8, stars=0.0, sunlight=0xFFD0C0, light=0x4A3030,
        music='minecraft:music.game', particle='white_ash', chance=0.004)
c.biome('strut_country', grass=0xE8DCC0, water=0xA83040, sky=0xF2E6DC, fog=0xE6D2C0, particle='white_ash', chance=0.004, temp=0.9)
c.biome('marrow_lakes', grass=0xC09088, water=0xA81830, sky=0xF0D8D4, fog=0xE0B8B4, fog_end=200, particle='dripping_water', chance=0.004, temp=0.95)
c.biome('cortex_shelves', grass=0xF4F0E4, water=0xA83040, sky=0xF8F2EA, fog=0xF0EAE0, particle='white_ash', chance=0.002, temp=0.8)
c.biome('knit_fields', grass=0xF0E4C8, water=0xA83040, sky=0xF2E4D4, fog=0xEBDCC8, particle='spore_blossom_air', chance=0.003, temp=0.85)

c.ground('insidebone_lattice', 'bubbles', 0xDCCDB4, accent=0xB8A688, second=0xF0E6D2)
c.ground('insidebone_cortex', 'strata', 0xF0EADC, accent=0xD0C4AC, second=0xFFFFFF)
c.ground('insidebone_marrow', 'swirl', 0xA82030, accent=0x701018, second=0xD04050)
c.ground('insidebone_callus', 'tile', 0xF2E8D2, accent=0xD6C8AA, second=0xFFFAF0)
c.ground('insidebone_tally', 'lines', 0xE0D0B0, accent=0x403020, second=0xB02030)
c.ore('insidebone_trabecite', 0xD8C8A0, 'flake', 'flakes', 'rod', host='insidebone_lattice')
c.ore('insidebone_haemgold', 0xE8A830, 'vein', 'lump', 'ingot', host='insidebone_lattice')
c.ore('insidebone_splintstone', 0xB8B0A0, 'shard', 'shards', 'shard', host='insidebone_cortex')
c.ore('insidebone_knitglass', 0x9CE0E8, 'bead', 'beads', 'gem', host='insidebone_cortex')
c.icon('insidebone_callus_knot', 0xEADFC8, ['', '', '....22222', '..221111122', '.2111111222', '.211k1111123', '2111111k1123', '2111k1111233', '211111111233', '.21111k12334', '.2211123344',
                                            '..22233444', '....44555'], k=0xB02030)
c.food('insidebone_marrow_toast', 'tablet', 0xD8B070, a=0xB02030, b=0xE8C890, c=0x701018)
c.food('insidebone_bone_broth', 'bowl', 0xE8D8B8, a=0xD8B070, b=0xF4EAD0, c=0x8E7A58)

bone = c.mat('ce06_bone', 'enamel', 0xE8DCC8)
shell = c.mat('ce06_shell', 'rock', 0xF0EADC)
marrow = c.mat('ce06_marrow', 'satin', 0xB02030)
steelm = c.mat('ce06_steel', 'metal', 0xB8C0C4)
wrapm = c.mat('ce06_wrap', 'cloth', 0xF2EEE4)
darkm = c.mat('ce06_dark', 'satin', 0x2A1A18)
glow = c.mat('ce06_glow', 'energy', 0xF4A890)


@model('insidebone_osteotome', grip=(8, 1))
def osteotome(m):
    """A surgeon's chisel the length of an arm: a plain bone grip, a steel collar and a flat bar of a blade with one bevelled face and a row of marrow showing through."""
    haft(m, -7, 5, 1.9, bone, wrapm, [(-6, -3), (0, 3)], cap=steelm)
    m.box(6.0, 5, 6.2, 10.0, 7.2, 9.8, steelm)
    m.box(6.0, 7.2, 7.0, 10.0, 25, 9.0, steelm)
    m.box(6.0, 7.2, 9.0, 10.0, 25, 9.4, shell)
    for i in range(5):
        w = 1.2 * (1 - i / 5)
        m.box(8 - w, 25 + i * 1.1, 7.2, 8 + w + 0.4, 26.1 + i * 1.1, 9.2, steelm)
    for i in range(4):
        m.box(7.6, 11 + i * 4.2, 6.8, 8.4, 12.4 + i * 4.2, 7.0, glow, glow=True)


@model('insidebone_bone_saw', grip=(8, 1), motion='dagger')
def bone_saw(m):
    """A short bone saw: a bar for a handle, a narrow blade with a marrow back and a long row of teeth down one edge."""
    haft(m, -6, 4, 1.7, bone, wrapm, [(-5, -2)], cap=shell)
    m.box(5, 4, 6.8, 11, 5.4, 9.2, steelm)
    m.box(7.2, 5.4, 7.2, 8.8, 19, 8.8, steelm)
    m.box(6.2, 5.4, 7.0, 7.2, 20, 9.0, marrow)
    m.teeth(8.8, 6, 8.8, 18.5, 8, 1.4, steelm, side=1)
    m.box(7.2, 19, 7.4, 8.8, 21, 8.6, steelm)


@model('insidebone_reflex_hammer', grip=(8, 1), motion='hammer')
def reflex_hammer(m):
    """A reflex hammer: a long steel handle with a bone knob and a bar of red rubber across the top that is the whole head, ferrules on both ends."""
    haft(m, -8, 14, 1.7, steelm, wrapm, [(-7, -2)], cap=bone)
    m.box(2.4, 14, 6.4, 13.6, 18.4, 9.6, marrow)
    m.box(1.6, 14.6, 6.0, 2.4, 17.8, 10.0, steelm)
    m.box(13.6, 14.6, 6.0, 14.4, 17.8, 10.0, steelm)
    m.box(7.2, 18.4, 7.2, 8.8, 21.5, 8.8, steelm)


@model('insidebone_traction_splint', grip=(8, 0), motion='staff')
def traction_splint(m):
    """Two planks side by side with a strap tied round them at three heights, a bone crossbar at the head with a glowing knuckle and a ring at the foot."""
    m.box(5.4, -9, 7.2, 7.2, 26, 8.8, 'wood_birch')
    m.box(8.8, -9, 7.2, 10.6, 26, 8.8, 'wood_birch')
    for y in (-2, 8, 18):
        m.box(4.8, y, 6.6, 11.2, y + 2.6, 9.4, wrapm)
    m.box(3.4, 26, 7, 12.6, 28.2, 9, bone)
    m.gem(8, 30, 2.6, 1.6, glow, glow=True)
    m.ring(8, -10.5, 2.6, 1.2, 1.6, steelm, segs=10, plane='xy')


bow('insidebone_rib_bow', bone, steelm, wrapm, accent=shell, glow=glow, length=36, style='curved', string='white_wool')
pickaxe('insidebone_trepan_pick', steelm, bone, wrapm, accent=shell, length=22, style='straight')
toolaxe('insidebone_cutter_axe', steelm, bone, wrapm, accent=marrow, length=21, style='broad')
shovel('insidebone_curette', steelm, bone, wrapm, length=24, style='scoop')
hoe('insidebone_gouge', steelm, bone, marrow, length=24, style='hoe')
fishing_rod('insidebone_sinew_rod', 'wood_bamboo', wrapm, bone, accent=marrow, length=36, style='reel')


@model('insidebone_hospital_band', kind='block')
def hospital_band(m):
    m.ring(8, 2, 3.6, 1.2, 2.4, wrapm, segs=12, plane='xz')
    m.box(6, 3.4, 6.4, 10, 4.2, 9.6, shell)
    m.box(6.8, 4.2, 7.2, 9.2, 4.4, 7.6, darkm)
    m.box(6.8, 4.2, 8.4, 8.4, 4.4, 8.8, marrow)


@model('insidebone_loose_tooth', kind='block')
def loose_tooth(m):
    m.cone(8, 6, 11, 3.6, 3.0, shell, steps=3, facets=8)
    m.cone(6.2, 1, 6, 0.4, 1.5, shell, steps=3, facets=6)
    m.cone(9.8, 1, 6, 0.4, 1.5, shell, steps=3, facets=6)
    m.box(7.2, 9, 5.8, 8.8, 10, 6.2, marrow)


@model('insidebone_plaster_cast', kind='block')
def plaster_cast(m):
    m.box(3, 1, 4.5, 13, 5, 11.5, shell)
    m.box(4.4, 5, 5.6, 11.6, 7.4, 10.4, shell)
    m.box(5.4, 1, 6, 10.6, 4, 10, darkm)
    m.box(3.4, 3.4, 4.2, 9, 3.8, 4.5, darkm)
    m.box(3.4, 2.2, 4.2, 6.4, 2.6, 4.5, marrow)


@model('insidebone_trellis_helmet', kind='worn', gui=ICON_VIEW)
def trellis_helmet(m):
    """A crown of bone struts over the head: a band round the brow and two crossing sets of arches, marrow glowing in the gaps and three spurs on top."""
    m.box(0.6, 2.6, 0.6, 15.4, 4.4, 15.4, bone)
    m.box(1.6, 4.4, 0.4, 14.4, 5.2, 1.2, shell)
    m.box(3.2, 6.4, 0.3, 12.8, 9.6, 0.9, darkm)
    m.box(3.8, 7.2, 0.2, 5.6, 8.6, 0.6, glow, glow=True)
    m.box(10.4, 7.2, 0.2, 12.2, 8.6, 0.6, glow, glow=True)
    for zc, r in ((3.0, 5.6), (8.0, 7.4), (13.0, 5.6)):
        m.arc(8, 4.6, r, 0, 180, 1.3, 1.3, bone, plane='xy', zc=zc)
    for xc, r in ((3.0, 5.6), (8.0, 7.4), (13.0, 5.6)):
        m.arc(xc, 4.6, r, -90, 90, 1.3, 1.3, bone, plane='yz', zc=8.0)
    m.box(6.8, 10, 6.8, 9.2, 12, 9.2, glow, glow=True)
    m.spike(8, 12, 8, 21, 2.6, shell, steps=5)
    m.spike(4.6, 10.5, 2.6, 17.5, 2.0, shell, steps=4)
    m.spike(11.4, 10.5, 13.2, 17.5, 2.0, shell, steps=4)


@model('insidebone_trellis_chestplate', kind='worn', gui=ICON_VIEW)
def trellis_chestplate(m):
    """A rib cage worn on the outside with red marrow glowing behind it. The left arm is grown over in lattice. The right arm is bound in a splint of two planks and a bandage."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, marrow)
    m.box(5, 3, 4.8, 11, 12.6, 5.4, glow, glow=True)
    for i in range(5):
        y = 3.4 + i * 2.0
        m.box(3.4, y, 4.7, 12.6, y + 1.0, 5.5, bone)
        m.box(3.4, y, 5.2, 4.2, y + 1.0, 10.8, bone)
        m.box(11.8, y, 5.2, 12.6, y + 1.0, 10.8, bone)
    m.box(7.2, 2.6, 4.5, 8.8, 13, 5.1, shell)
    m.box(7.2, 2.6, 10.4, 8.8, 13, 11.4, bone)
    for i in range(5):
        m.box(6.4, 3.2 + i * 2.0, 10.9, 9.6, 3.8 + i * 2.0, 11.6, shell)
    m.box(2.4, 12.6, 4.8, 13.6, 14, 11.2, bone)
    m.spike(4, 14, 3, 18.6, 2.4, shell, steps=4)
    m.spike(12, 14, 13, 18.6, 2.4, shell, steps=4)
    m.box(0.4, 2.6, 4.8, 4.4, 12.6, 11.2, bone)
    for y in (4.5, 7.5, 10.5):
        m.box(0.2, y, 4.6, 4.6, y + 1.0, 11.4, shell)
    m.box(1.6, 3.2, 5.6, 3.2, 12, 10.4, marrow)
    m.box(11.6, 3.6, 4.4, 12.8, 12.6, 6.0, 'wood_birch')
    m.box(14.4, 3.6, 4.4, 15.6, 12.6, 6.0, 'wood_birch')
    m.box(11.6, 2.6, 6.0, 15.6, 12.4, 11.2, bone)
    for y in (3.4, 7, 10.6):
        m.box(11.2, y, 4.2, 16.0, y + 1.8, 11.6, wrapm)


icons('insidebone_trellis', pieces=('leggings', 'boots'), main=bone, trim=shell, dark=marrow, accent=wrapm, lit=glow, legs='wraps', boots='boots')


def lat(w, h, off=0):
    """Rows of lattice: a strut across every fourth row, uprights between and red marrow in each cell."""
    rows = []
    for y in range(h):
        row = ''
        for x in range(w):
            if y % 4 == 0:
                row += 'Bb'[(x + y) % 2]
            elif (x + off) % 4 == 0:
                row += 'bB'[y % 2]
            else:
                row += 'mMN'[y % 4 - 1]
        rows.append(row)
    return rows


@armor('insidebone_trellis')
def trellis(s):
    """A crown of struts for a helmet, a rib cage in front of red marrow for a chest, a cloak-less back with the spine showing, and one arm bound in a splint."""
    s.ramp('bone', ['FFF8EA', 'E8DCC8', 'C0B08E', '8A7A5E'], 'BbDd')
    s.ramp('mar', ['E8506A', 'B02030', '701018'], 'MmN')
    s.ramp('wrap', ['FFFFF4', 'E8E4D4', 'BCB8A4'], 'ZzX')
    h = s.head
    h.shade('bone')
    h.map('f', lat(8, 8, 1)[:7] + ['dDdDDdDD'])
    h.map('r', lat(8, 8, 2)[:7] + ['dDdDDdDD'])
    h.copy('r', 'l', flip=True)
    h.map('b', lat(8, 8, 0)[:7] + ['dDdDDdDD'])
    h.map('t', ['BbBbBbBb', 'bMMMMMMb', 'BMNNNNMB', 'bMNddNMb', 'bMNddNMb', 'BMNNNNMB', 'bMMMMMMb', 'BbBbBbBb'])
    s.hat.map('f', ['.B....B.', '.b....b.', '........', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['..B.....', '..b.....', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['.B....B.', '.b....b.', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........'] * 8)

    b = s.body
    b.shade('bone')
    b.map('f', lat(8, 12, 0))
    b.map('b', ['BbBbbBbd', 'bbbDDbbd', 'BbBBBBbd', 'bbbDDbbd', 'BbBBBBbd', 'bbbDDbbd', 'BbBBBBbd', 'bbbDDbbd', 'BbBBBBbd', 'bbbDDbbd', 'BDBDDBDB', 'dDdDDdDD'])
    for face in 'rl':
        b.map(face, ['BbbD', 'bmMd', 'BbbD', 'bbbd', 'BbbD', 'bmMd', 'BbbD', 'bbbd', 'BbbD', 'bmMd', 'BDBD', 'dDDD'])
    b.map('t', ['BbBbBbBb', 'bBBBBBBb', 'bBBBBBBb', 'dDdDDdDD'])
    a = s.arm
    a.shade('bone')
    for face in 'frbl':
        a.map(face, ['BbbD', 'bbbd', 'BmMD', 'bmNd', 'BbbD', 'bbbd', 'BmMD', 'bmNd', 'BbbD', 'bbbd', 'BDBD', 'dDDD'])
    a.map('t', ['BbbD', 'bbbd', 'bbbd', 'dDDd'])
    w = s.waist
    w.shade('bone')
    for face in 'fb':
        w.map(face, ['BbBbbBbd', 'bmMbbmMd', 'BmNbBmNd', 'bbbBBbbd', 'BDBDDBDB', 'dDdDDdDD'], y=6)
    for face in 'rl':
        w.map(face, ['BbbD', 'bmMd', 'BmNd', 'bbbd', 'BDBD', 'dDDD'], y=6)
    g = s.leg
    g.shade('bone')
    for face in 'frbl':
        g.map(face, ['BbbD', 'bmMd', 'BmNd', 'bbbd', 'BbbD', 'bmMd', 'BmNd', 'bbbd', 'BbbD', 'bbbd', 'ZXZX', 'zzzz'])
    f = s.foot
    f.shade('bone')
    for face in 'frbl':
        f.map(face, ['ZzzX', 'BbbD', 'BbbD', 'BbBD', 'bdbD', 'dDDd'], y=6)
    f.map('u', ['dDDd', 'DddD', 'DddD', 'dDDd'])


# Who is still out there.

@humanoid('insidebone_marrowling')
def marrowling(s):
    """A man-shaped lump of red marrow that stood up: wet and dark red all over, no face but two pale hollows where one would be and a drip off the chin."""
    s.ramp('mar', ['E8506A', 'B02030', '701018', '400810'], 'AaBb')
    s.cover('mar')
    s.body.shade('mar')
    s.body.rect('f', 1, 2, 3, 5, 'A').rect('f', 5, 6, 7, 9, 'A').vline('f', 4, 0, 12, 'b')
    s.arm.shade('mar', tone=1)
    s.leg.shade('mar', tone=2)
    s.head.shade('mar')
    s.head.rect('f', 1, 3, 3, 5, 'B').rect('f', 5, 3, 7, 5, 'B')
    k = s.kit
    k.at(0, 7.2, 0, 2.4, 3.0, 2.4, 'B02030')
    k.at(-4.2, 6.4, 1.2, 1.6, 2.0, 1.6, 'E8506A')
    k.at(0, -0.4, 4.4, 1.0, 3.2, 1.0, 'E8506A')


@humanoid('insidebone_splinter')
def splinter(s):
    """A pale thin figure with bone showing through the skin and a row of long shards standing out of its back like the teeth of a comb."""
    s.ramp('bone', ['FFF8EA', 'E8DCC8', 'C0B08E', '8A7A5E'], 'BbDd')
    s.cover('bone')
    s.body.rect('f', 1, 2, 7, 3, 'D').rect('f', 1, 5, 7, 6, 'D').rect('f', 1, 8, 7, 9, 'D')
    s.arm.shade('bone', tone=1)
    s.leg.shade('bone', tone=2)
    s.head.shade('bone')
    s.head.rect('f', 1, 3, 3, 4, 'd').rect('f', 5, 3, 7, 4, 'd').hline('f', 6, 2, 6, 'D')
    k = s.kit
    for i, lean in enumerate((-22, -8, 8, 22)):
        k.at(-3.6 + i * 2.4, 2.4 + (i % 2) * 1.2, -3.6, 0.9, 10.0, 0.9, 'E8DCC8', rot=('z', lean))
    k.at(5.6, -2.4, 0.6, 0.8, 9.0, 0.8, 'E8DCC8', rot=('z', 12))


@humanoid('insidebone_setter')
def setter(s):
    """The one who stayed to put things back: wrapped in white bandage to the chin, a plaster cast on one forearm and a plank splint held up in the other hand."""
    s.ramp('wrap', ['FFFFF4', 'E8E4D4', 'BCB8A4', '8E8A78'], 'ZzXx')
    s.ramp('skin', ['D8C0A8', 'B89C84', '8C7660'], 'HhJ')
    s.cover('wrap')
    s.body.rect('f', 0, 2, 8, 3, 'x').rect('f', 0, 6, 8, 7, 'x').rect('f', 0, 10, 8, 11, 'x')
    s.arm.shade('wrap', tone=1)
    s.arm.rect('f', 0, 5, 4, 9, 'X')
    s.leg.shade('wrap', tone=2)
    s.head.shade('wrap')
    s.head.rect('f', 1, 3, 7, 5, 'H').rect('f', 2, 4, 3, 5, 'J').rect('f', 5, 4, 6, 5, 'J')
    k = s.kit
    k.at(-6.0, 0.4, 0, 2.6, 7.0, 2.6, 'F0EADC')
    k.at(6.4, -1.0, 2.4, 1.2, 14.0, 2.4, '9C7448', rot=('z', -8))
    k.at(6.4, -1.0, 2.4, 3.0, 1.2, 2.8, 'E8E4D4')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_insidebone  # noqa: E402

places_insidebone.draw(c)
