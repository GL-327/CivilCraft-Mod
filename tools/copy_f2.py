"""Copy F2, Looking In: the eye at the other side of the spyhole. A sky that is an iris with a black pupil in it, white wet ground, red rivers and a lid that comes down now and then."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f2')
c.world(sky=0x8A8A48, fog=0xD8C8C0, clouds=0xE8D8D0, cloud_height=260, fog_end=300, stars=0.0, light=0x3A3232,
        music='minecraft:music.game', particle='white_ash', chance=0.002)
c.biome('sclera', grass=0xE8E0DC, water=0xA82430, sky=0x8A8A48, fog=0xD8CCC4, particle='white_ash', chance=0.003, temp=0.6)
c.biome('vein_fields', grass=0xD08888, water=0xB02030, sky=0x8C7444, fog=0xD0B0A8, particle='crimson_spore', chance=0.004, temp=0.7)
c.biome('lash_wood', grass=0x504048, foliage=0x403038, water=0x8C1C28, sky=0x6C6838, fog=0xA89890, fog_end=190, particle='ash', chance=0.004, temp=0.5)
c.biome('tear_flats', grass=0xE8EEF0, water=0xC8E4F0, sky=0x9C9A58, fog=0xE4E8E4, particle='dripping_water', chance=0.004, temp=0.5)

c.ground('lookingin_sclera', 'speckle', 0xEFE8E4, accent=0xC0586A, second=0xFFFFFF)
c.ground('lookingin_conjunctiva', 'swirl', 0xC8707A, accent=0x8A3A48, second=0xE8A0A8)
c.ground('lookingin_salt_crust', 'crackle', 0xE8F0F2, accent=0xB8D0DC, second=0xFFFFFF)
c.ground('lookingin_lash', 'ribs', 0x2A2428, accent=0x4A4048, second=0x141012)
c.ore('lookingin_iriscopper', 0xC08A3E, 'ring', 'lump', 'ingot', host='lookingin_conjunctiva')
c.ore('lookingin_tearsalt', 0xDCEEF6, 'drop', 'flakes', 'cube', host='lookingin_sclera')
c.ore('lookingin_lashcoal', 0x4A4448, 'hook', 'curl', 'rod', host='lookingin_conjunctiva')
c.ore('lookingin_pupilblack', 0x1C181C, 'eye', 'twins', 'disc', host='lookingin_conjunctiva')
c.icon('lookingin_lid_edge', 0xD89C88, ['', '', '', 'k.k.k.k.k.k', '.k.k.k.k.k.k', '..1111111111', '.122222222223', '12333333333344', '23344444444444', '.2344444444444', '..22333333333', '....2222222'],
       k=0x2A2428)
c.food('lookingin_salt_tablet', 'tablet', 0xE8F0F2, a=0xFFFFFF, b=0xB8D0DC, c=0x8AA8B8)
c.food('lookingin_eye_drops', 'flask', 0xBFE4F2, a=0xE8F8FF, b=0x7EBCD8, c=0x4A6A7A)

lid = c.mat('cf02_lid', 'satin', 0xD89C88)
lash = c.mat('cf02_lash', 'chitin', 0x2A2428)
iris = c.mat('cf02_iris', 'crystal', 0x98AA44)
salt = c.mat('cf02_salt', 'enamel', 0xE8F0F2)
tear = c.mat('cf02_tear', 'crystal', 0xA8D8EC)
copper = c.mat('cf02_copper', 'metal', 0xC08A3E)
dark = c.mat('cf02_dark', 'satin', 0x141214)
spark = c.mat('cf02_spark', 'energy', 0xE8E0A0)


@model('lookingin_shutter_blade', grip=(8, 1))
def shutter_blade(m):
    """Two lid plates side by side with a slit of green light between them and a lash along each edge. It clicks shut on whatever it meets."""
    haft(m, -6, 4, 1.8, 'wood_dark_oak', lash, [(-5, -2.5)], cap=copper)
    m.box(4.8, 4, 6.6, 11.2, 6, 9.4, copper)
    m.box(8.5, 6, 7.2, 11.2, 26, 8.8, lid)
    m.box(4.8, 6, 7.2, 7.5, 26, 8.8, lid)
    m.box(7.5, 6, 7.4, 8.5, 28, 8.6, iris, glow=True)
    m.spike(8.5, 26, 8, 31, 2.6, lid)
    m.spike(7.5, 26, 8, 31, 2.6, lid)
    for y in range(8, 25, 4):
        m.spike(11.2, y, 13.4, y + 2.6, 0.9, lash)
        m.spike(4.8, y, 2.6, y + 2.6, 0.9, lash)


@model('lookingin_lash_pick', grip=(8, 1), motion='dagger')
def lash_pick(m):
    """Five lashes bound in a fan at the top of a short handle, each one a different length and all of them curving the same way."""
    haft(m, -5, 3, 1.6, 'wood_dark_oak', lash, [(-4, -2)], cap=dark)
    m.box(6.4, 3, 7.0, 9.6, 4.6, 9.0, copper)
    m.box(7.5, 5, 7.5, 8.5, 6.4, 8.5, iris, glow=True)
    for i, tip in enumerate((4.6, 6.4, 8.0, 9.6, 11.6)):
        m.spike(8 + (i - 2) * 0.5, 4.6, tip, 14 + (2 - abs(i - 2)) * 2.4, 1.1, lash)


@model('lookingin_sightline', grip=(8, 6), motion='polearm')
def sightline(m):
    """A long pale shaft with a brass ring at the top and a point run through the ring. Whatever is in the ring is the target."""
    m.rod(8, -8, 22, 1.5, 'wood_birch')
    for y in (-6, 2, 10, 18):
        m.rod(8, y, y + 0.8, 2.3, copper)
    m.ring(8, 24, 4.4, 1.2, 1.6, copper, plane='xy')
    m.gem(8, 24, 3.2, 0.5, iris, glow=True)
    m.spike(8, 19, 8, 31, 1.6, copper)
    m.box(7.7, 20, 7.7, 8.3, 21.4, 8.3, spark, glow=True)


@model('lookingin_heavy_lid', grip=(8, 0), motion='hammer')
def heavy_lid(m):
    """A lid made into a hammer head: a pink dome with a fringe of lashes hanging round the rim and a slit in the front that glows."""
    haft(m, -10, 10, 1.8, 'wood_dark_oak', lash, [(-9, -6), (6, 9)], cap=copper)
    m.cone(8, 10, 13, 7.5, 6.5, lid, steps=3, facets=12)
    m.cone(8, 13, 17.5, 6.5, 2.0, lid, steps=4, facets=12)
    m.box(7.2, 11.5, 0.4, 8.8, 15.5, 1.4, iris, glow=True)
    for i in range(10):
        a = math.tau * i / 10
        x, z = 8 + 7.6 * math.cos(a), 8 + 7.6 * math.sin(a)
        m.box(x - 0.5, 6.5, z - 0.5, x + 0.5, 10.5, z + 0.5, lash)


bow('lookingin_lashbow', lash, 'wood_dark_oak', copper, accent=lid, length=34, style='recurve')

pickaxe('lookingin_lens_pick', copper, 'wood_dark_oak', lash, accent=iris, length=22, style='mattock')
toolaxe('lookingin_lash_cutter', 'steel', 'wood_dark_oak', lash, accent=lid, length=21, style='broad', flip=False)
shovel('lookingin_tear_scoop', tear, 'wood_birch', copper, length=24, style='scoop')
hoe('lookingin_stye_hook', lash, 'wood_birch', lid, accent=copper, length=24, style='sickle')
fishing_rod('lookingin_optic_line', 'wood_bamboo', lid, lash, accent=iris, length=36, style='reel')


@model('lookingin_dark_glasses', kind='block')
def dark_glasses(m):
    m.ring(4.4, 7.5, 2.8, 1.0, 1.2, dark, plane='xy')
    m.ring(11.6, 7.5, 2.8, 1.0, 1.2, dark, plane='xy')
    m.gem(4.4, 7.5, 3.6, 0.6, dark)
    m.gem(11.6, 7.5, 3.6, 0.6, dark)
    m.box(6.6, 8.2, 7.4, 9.4, 9, 8.6, copper)
    m.box(0.6, 7.6, 7.4, 2, 8.8, 8.6, copper)
    m.box(14, 7.6, 7.4, 15.4, 8.8, 8.6, copper)


@model('lookingin_salt_cellar', kind='block')
def salt_cellar(m):
    m.cone(8, 1, 8, 4.4, 3.4, tear, steps=4, facets=10)
    m.cone(8, 8, 11, 3.4, 2.6, salt, steps=2, facets=10)
    m.box(6.8, 11, 6.8, 9.2, 12.4, 9.2, copper)
    for x, z in ((7.4, 7.4), (8.6, 8.6), (7.4, 8.6), (8.6, 7.4)):
        m.box(x - 0.2, 12.4, z - 0.2, x + 0.2, 12.8, z + 0.2, dark)
    m.box(5.6, 2, 5.6, 10.4, 6.5, 10.4, salt)


@model('lookingin_wink', kind='block')
def wink(m):
    """One eye with the lid half down. It has been caught in the middle of the thing it does."""
    m.cone(8, 3, 10, 6.6, 6.0, salt, steps=3, facets=14)
    m.box(4.2, 6.4, 5.2, 11.8, 11.6, 10.8, lid)
    m.gem(8, 6.4, 4.6, 1.6, iris)
    m.gem(8, 6.4, 2.2, 1.8, dark)
    m.box(3.4, 9.2, 4.6, 12.6, 10.6, 11.4, lid)
    for i in range(6):
        m.spike(4 + i * 1.6, 10.4, 3.4 + i * 1.8, 14.8, 0.9, lash)


@model('lookingin_lidwatch_helmet', kind='worn', gui=ICON_VIEW)
def lidwatch_helmet(m):
    """Two heavy lids closed over the face with a slit of green showing at the seam, a lash along each lid and a crest of long lashes standing over the top."""
    m.box(1.2, 2.6, 1.2, 14.8, 8.0, 14.8, lid)
    m.box(0.8, 8.0, 0.8, 15.2, 13.2, 15.2, lid)
    m.box(2.4, 7.2, 0.2, 13.6, 8.8, 1.0, dark)
    m.box(4.2, 7.5, 0.1, 11.8, 8.5, 0.5, iris, glow=True)
    for i in range(7):
        x = 2.4 + i * 1.9
        m.spike(x, 8.8, x + (i - 3) * 0.3, 12.2 + (i % 2) * 1.4, 1.0, lash, zc=0.7)
        m.spike(x, 7.2, x, 3.6, 1.0, lash, zc=0.7)
    for i in range(5):
        m.spike(3.2 + i * 2.4, 13.2, 3.2 + i * 2.4 + (i - 2) * 1.4, 21 + (i % 2) * 2.4, 1.6, lash)


@model('lookingin_lidwatch_chestplate', kind='worn', gui=ICON_VIEW)
def lidwatch_chestplate(m):
    """A breastplate of two lid plates with an eye painted on it and lashes standing out along both shoulders."""
    m.box(3.6, 2.6, 5.2, 12.4, 13, 10.8, lid)
    m.box(4.6, 5.0, 4.8, 11.4, 10.8, 5.4, salt)
    m.box(6, 6.2, 4.6, 10, 9.6, 5.0, iris)
    m.box(7.2, 7, 4.5, 8.8, 8.8, 4.8, dark)
    for x0, x1 in ((0.4, 4.2), (11.8, 15.6)):
        m.box(x0, 10.4, 4.8, x1, 12.6, 11.2, lid)
        for i in range(3):
            xx = x0 + 0.6 + i * 1.2
            m.spike(xx, 12.6, xx + (-0.8 if x0 < 5 else 0.8), 16.6, 1.0, lash)


icons('lookingin_lidwatch', pieces=('leggings', 'boots'), main=lid, trim=lash, dark=dark, accent=iris, lit=spark, legs='wraps', boots='boots')


@armor('lookingin_lidwatch')
def lidwatch(s):
    """Heavy lids shut over the face with a slit of green at the seam and lashes along both edges, an eye painted on the chest and a lash fringe at the hem of every plate."""
    s.ramp('lid', ['F2C4B0', 'D89C88', 'AE6E62', '7A4440'], 'PpqQ')
    s.ramp('lash', ['5A5256', '2E2A2E', '141214'], 'KkJ')
    s.ramp('iris', ['D8D070', '98AA44', '627830', '3A4A1C'], 'GgiI')
    s.ramp('white', ['FFFFFF', 'EEE6E2', 'CCC0BC'], 'WwV')
    s.dot('R', 0xC02838)

    h = s.head
    h.shade('lid')
    h.map('f', ['PpPppPpq', 'PpppPppq', 'ppPpppPq', 'KkKkKkKk', 'JGgJJgGJ', 'KkKkKkKk', 'pPpppPpq', 'qpPppPpq'])
    h.map('r', ['PpPppPpq', 'PpppPppq', 'ppPpppPq', 'pppPppKk', 'qpPppKkJ', 'ppppPpKk', 'pPpppPpq', 'qpPppPpq'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['PpPppPpq', 'PpppPppq', 'ppPpppPq', 'pPpppPpq', 'ppPpppPq', 'pPpppPpq', 'pppPppPq', 'qQqQQqQq'])
    h.map('t', ['PpppppqQ', 'PpPPppqQ', 'ppPppqqQ', 'ppppqqQQ', 'ppppqqQQ', 'ppPqqqQQ', 'ppqqqQQQ', 'qqQQQQQQ'])
    s.hat.map('f', ['K.KK.K.K', '.K.KK.K.', '........', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['.K.K....', '..KK.K..', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['K.K.KK.K', '.KK.K.K.', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['..K.K...', '.K.KK.K.', 'K..K..K.', '.KK.K.K.', '..K.K.K.', '.K..K.K.', '........', '........'])

    b = s.body
    b.shade('lid')
    b.map('f', ['PpPppPpq', 'pPpPPpPq', 'ppKKKKpq', 'pKWWWWKq', 'KWRWWRWK', 'KWwGGwWK', 'KWGJJGWK', 'KWGJJGWK', 'KWwGGwWK', 'pKWRWWKq', 'ppKKKKpq', 'qQqQQqQq'])
    b.map('b', ['PpPppPpq', 'pPpPPpPq', 'ppPpppPq', 'pPpppPpq', 'ppPpppPq', 'pPpppPpq', 'ppPpppqq', 'pqpppqpq', 'qpqqpqqQ', 'qqQqqQqQ', 'KkKkKkKk', 'JKJKJKJK'])
    for face in 'rl':
        b.map(face, ['PppQ', 'pPpq', 'ppPq', 'pppq', 'pppq', 'pppq', 'pppq', 'pqpq', 'qqqQ', 'qqQQ', 'KkKk', 'JKJK'])
    b.map('t', ['PpppppqQ', 'PppppppQ', 'ppppppqQ', 'qqqqqqQQ'])
    a = s.arm
    a.shade('lid')
    for face in 'frbl':
        a.map(face, ['PppQ', 'pPpq', 'ppPq', 'KkKk', 'PppQ', 'pPpq', 'ppPq', 'pppq', 'pqpq', 'qqqQ', 'KkKk', 'JKJK'])
    a.map('t', ['PppQ', 'pppQ', 'pppQ', 'qqQQ'])
    w = s.waist
    w.shade('lid')
    for face in 'fb':
        w.map(face, ['KkKkKkKk', 'PpPppPpq', 'pPpppPpq', 'ppPpppPq', 'qpqppqpq', 'KkKkKkKk'], y=6)
    for face in 'rl':
        w.map(face, ['KkKk', 'PppQ', 'pPpq', 'ppPq', 'qpqq', 'KkKk'], y=6)
    g = s.leg
    g.shade('lid')
    for face in 'frbl':
        g.map(face, ['PppQ', 'pPpq', 'ppPq', 'pppq', 'pppq', 'KkKk', 'PppQ', 'pPpq', 'ppPq', 'pppq', 'KkKk', 'JKJK'])
    f = s.foot
    f.shade('lid')
    for face in 'frbl':
        f.map(face, ['KkKk', 'PppQ', 'pppq', 'pqpq', 'qqqQ', 'JKJK'], y=6)
    f.map('u', ['JKJK', 'KJKJ', 'JKJK', 'KJKJ'])


# Who is still out there.

@humanoid('lookingin_floater')
def floater(s):
    """A speck that drifts in the corner of an eye: a long pale squiggle with a dark head, drawn thin and a little see-through."""
    s.ramp('wisp', ['F0FAFC', 'C4E0EA', '90B8C8', '5E8498'], 'WwvV')
    s.ramp('dot', ['5A5A60', '2E2E34'], 'Dd')
    s.cover('wisp')
    for part in (s.body, s.arm, s.leg):
        part.shade('wisp')
    s.body.rect('f', 1, 2, 3, 4, 'v').rect('f', 5, 6, 7, 8, 'v').rect('f', 2, 9, 5, 10, 'V')
    s.head.shade('wisp')
    s.head.rect('f', 1, 3, 3, 5, 'D').rect('f', 5, 3, 7, 5, 'D').hline('f', 6, 2, 6, 'd')
    k = s.kit
    k.at(0, 4.6, 0, 3.2, 2.4, 3.2, 'C4E0EA')
    k.at(1.4, 6.4, 0, 1.6, 2.0, 1.6, '90B8C8')
    k.at(-1.2, 7.8, 0, 1.2, 1.6, 1.2, '90B8C8')


@humanoid('lookingin_stye')
def stye(s):
    """A swelling that learned to walk: red and tight with a white head on the front of it that is about to go."""
    s.ramp('sore', ['F0A0A0', 'D86068', 'A83040', '701A28'], 'SsrR')
    s.ramp('head', ['FFFFE8', 'F0E8C0', 'C8B890'], 'YyZ')
    s.cover('sore')
    for part in (s.arm, s.leg, s.head):
        part.shade('sore')
    s.body.shade('sore')
    s.body.rect('f', 2, 2, 6, 8, 'S').rect('f', 3, 4, 5, 6, 'Y').rect('f', 3, 3, 5, 4, 'y')
    s.head.rect('f', 1, 3, 3, 4, 'R').rect('f', 5, 3, 7, 4, 'R').hline('f', 6, 2, 6, 'r')
    k = s.kit
    k.at(0, 5.0, 0, 9, 3.2, 8.4, 'D86068')
    k.at(0, 7.0, 3.6, 3.2, 3.2, 2.0, 'F0E8C0')


@humanoid('lookingin_lashling')
def lashling(s):
    """A bundle of black lashes standing up on two legs: a dark fringe where a face would be and hairs sticking out of both shoulders."""
    s.ramp('hair', ['6A6064', '3E383C', '1E1A1E', '0E0C0E'], 'HhgG')
    s.ramp('skin', ['F0C4B0', 'D09484', 'A06A60'], 'PpQ')
    s.cover('hair')
    for part in (s.body, s.arm, s.leg):
        part.shade('hair')
    s.body.vline('f', 2, 0, 12, 'g').vline('f', 5, 0, 12, 'g').rect('f', 0, 10, 8, 11, 'P')
    s.head.shade('skin')
    s.head.rect('f', 0, 2, 8, 4, 'G').rect('f', 1, 4, 7, 5, 'p').hline('f', 6, 2, 6, 'Q')
    k = s.kit
    for i in range(7):
        k.at(-3 + i, 5.8 + (i % 3), 0, 0.6, 3 + (i % 2) * 1.6, 0.6, '2A2428')
    k.at(-4.6, 1.5, 0, 0.6, 5, 0.6, '2A2428', rot=('z', 28))
    k.at(4.6, 1.5, 0, 0.6, 5, 0.6, '2A2428', rot=('z', -28))


@humanoid('lookingin_lookout')
def lookout(s):
    """Whoever is looking back. A tall figure in a pale coat with its head tipped a little and a single huge green eye where the face goes."""
    s.ramp('coat', ['E0D8D0', 'B8AEA8', '8C827E', '5C5456'], 'CcdD')
    s.ramp('eye', ['FFFFFF', 'E8E0DC'], 'Ww')
    s.ramp('iris', ['D8D070', '98AA44', '3A4A1C'], 'GgI')
    s.dot('K', 0x141214)
    s.cover('coat')
    for part in (s.body, s.arm, s.leg):
        part.shade('coat')
    s.body.vline('f', 4, 0, 12, 'D').rect('f', 1, 1, 3, 3, 'C')
    s.head.shade('coat')
    s.head.rect('f', 1, 1, 7, 7, 'W').rect('f', 2, 2, 6, 6, 'G').rect('f', 3, 3, 5, 6, 'K').vline('f', 0, 2, 7, 'D').vline('f', 7, 2, 7, 'D')
    k = s.kit
    k.at(0, 4.6, 0, 8.4, 0.8, 8.4, '5C5456')
    k.at(0, -0.4, -4.2, 6, 0.6, 0.8, '2A2428')


# Where they were: on the white of an eye, among what looks back.

import places_lookingin  # noqa: E402

places_lookingin.draw(c)
