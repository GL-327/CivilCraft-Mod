"""Copy A11, The Longest Day: a postcard of standing stones at sunrise. Chalk white, sarsen grey and turf green under a low gold sun that never moves. The two foods are
drawn by hand here and nowhere else (rows below), so they share a shape with nothing in tools/foodforms.py."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a11')
c.world(sky=0xA9CBEA, fog=0xF3E6C4, clouds=0xFFF6E0, cloud_height=280, fog_start=150, fog_end=720, sun_at=84, daylight=1.0, stars=0.0, sunlight=0xFFD27A, light=0x3A3426,
        music='minecraft:music.game', particle='white_ash', chance=0.002)
c.biome('chalk_downs', grass=0xA2BA6C, foliage=0x8CA85A, water=0x6FA8D0, sky=0xAECDEA, fog=0xF4E8CC, particle='white_ash', chance=0.003, temp=0.7)
c.biome('barrow_ridge', grass=0x92AC62, foliage=0x80985A, water=0x6AA0C8, sky=0xA6C6E4, fog=0xF0E2C4, particle='white_ash', chance=0.003, temp=0.65)
c.biome('dewpond_combe', grass=0x7EA862, foliage=0x6A9654, water=0x7CBADC, sky=0xB4D2EA, fog=0xE8EAD6, particle='dripping_water', chance=0.003, temp=0.6)
c.biome('gorse_heath', grass=0xB0B062, foliage=0x9C9C4C, water=0x68A0C0, sky=0xB0CCE4, fog=0xF2E6C0, fog_end=300, particle='spore_blossom_air', chance=0.003, temp=0.75)

c.ground('longestday_chalk', 'speckle', 0xE9E7DB, accent=0x8A8C96, second=0xFFFFF6)
c.ground('longestday_turf', 'moss', 0x7FA050, accent=0xA8C468, second=0x5C7A3C)
c.ground('longestday_sarsen', 'speckle', 0x8E8E88, accent=0xD2CC82, second=0x9CBC86)
c.ground('longestday_card', 'lines', 0xF6F3EA, accent=0x86AEDA)
c.ore('longestday_sarsenite', 0x8F8F9A, 'clump', 'block', 'cube', host='longestday_chalk')
c.ore('longestday_meadowsilver', 0xB6E2CC, 'flake', 'flakes', 'bead', host='longestday_turf')
c.ore('longestday_lintel_iron', 0x6A4A42, 'bar', 'twins', 'rod', host='longestday_sarsen')
c.ore('longestday_solstice_gold', 0xF2C240, 'star', 'shards', 'disc', host='longestday_chalk')

# The boss's part: the pin of a sundial, a brass triangle standing on its dial. Drawn by a small function so the dial is a true ellipse with twelve marks.
def _gnomon():
    g = [['.'] * 16 for _ in range(16)]
    for y in range(9, 15):
        for x in range(16):
            d = ((x - 7.5) / 7.3) ** 2 + ((y - 11.5) / 3.0) ** 2
            if d <= 1.0:
                g[y][x] = 'w' if d < 0.72 else ('2' if (x + y) < 20 else '4')
    for a in range(0, 360, 30):
        x, y = round(7.5 + 5.2 * math.cos(math.radians(a))), round(11.5 + 2.1 * math.sin(math.radians(a)))
        if g[y][x] == 'w':
            g[y][x] = 'k'
    for y in range(0, 11):
        width = 1 + y // 2
        for i in range(width):
            g[y][7 + i] = '1' if i == 0 else '2' if i < width - 1 else '3' if y < 8 else '4'
    return [''.join(r) for r in g]


c.icon('longestday_gnomon', 0xE0AE48, _gnomon(), k=0x3A3426, w=0xF2EEDC)


def _flask():
    """A tall tartan flask: red with cream stripes both ways, a steel cup for a lid and a steel foot."""
    g = [['.'] * 16 for _ in range(16)]
    for y in range(0, 3):
        for x in range(3, 13):
            g[y][x] = 'b' if (x + y) < 12 else 'c'
    for y in range(3, 14):
        for x in range(4, 12):
            tone = '1' if x == 4 else '3' if x >= 10 else '2'
            stripe_x, stripe_y = x in (6, 9), y in (6, 10)
            g[y][x] = 'd' if stripe_x and stripe_y else 'a' if stripe_x or stripe_y else tone
    for x in range(3, 13):
        g[14][x] = 'c' if x > 8 else 'b'
        g[15][x] = 'd'
    return [''.join(r) for r in g]


# The two foods are drawn here for this copy alone. a cream, b steel, c dark steel, d dark brown, e cress green, f egg yolk, g crust.
c.icon('longestday_tea_flask', 0xB8362C, _flask(), a=0xF4EBD0, b=0xDDE2E6, c=0x8E98A0, d=0x3A2A22)
c.icon('longestday_sandwich', 0xE6C888, [
    '................',
    '.......gggg.....',
    '......g1111g....',
    '.....g11111g3...',
    '....g1111113g...',
    '...ge1f1e1133g..',
    '..gee1ff1ee33g..',
    '.geeeeeeeeee3gg.',
    '.g1111111111133.',
    '.g1211111111233.',
    '.gg2222222222gg.',
    '..gggggggggggg..',
    '...ge.ee.ee.g...',
    '....g.e..e..g...',
    '.....gggggggg...',
    '................'], e=0x6FAE48, f=0xF2C440, g=0xB98A4E)

sarsenm = c.mat('ca11_sarsen', 'rock', 0x8E8E86)
chalkm = c.mat('ca11_chalk', 'rock', 0xEDEBDD)
brass = c.mat('ca11_brass', 'metal', 0xD8A94A)
flintm = c.mat('ca11_flint', 'crystal', 0x2E3238)
lichm = c.mat('ca11_lichen', 'cloth', 0xB8BC6C)
rope = c.mat('ca11_rope', 'wrap', 0xB89A68)
bluem = c.mat('ca11_harebell', 'cloth', 0x7C94E0)
pinkm = c.mat('ca11_thyme', 'cloth', 0xC87CC0)
leafm = c.mat('ca11_leaf', 'cloth', 0x5C9A3C)
dewm = c.mat('ca11_dew', 'crystal', 0xBFE6F2)
sunm = c.mat('ca11_sun', 'energy', 0xFFD060)
redm = c.mat('ca11_red', 'enamel', 0xC0392B)
whitem = c.mat('ca11_white', 'enamel', 0xF4F0E4)
antler = c.mat('ca11_antler', 'satin', 0xD8C8A8)


@model('longestday_gnomon_blade', grip=(8, 1))
def gnomon_blade(m):
    """The pin of a sundial grown into a blade: a right angled triangle of brass with its straight edge to the front, standing in a ring of twelve hour marks."""
    haft(m, -7, 5, 1.8, 'wood_oak', rope, [(-5.5, -2)], cap=brass)
    m.ring(8, 8.6, 5.4, 1.1, 2.0, brass, segs=16)
    for a in range(0, 360, 30):
        x, y = 8 + 5.4 * math.cos(math.radians(a)), 8.6 + 5.4 * math.sin(math.radians(a))
        m.box(x - 0.5, y - 0.5, 6.4, x + 0.5, y + 0.5, 9.6, flintm)
    for i in range(14):
        w = 3.6 * (1 - i / 15) + 0.5
        m.box(7.0, 11 + i * 1.3, 7.2, 7.0 + w, 12.5 + i * 1.3, 8.8, brass)
    m.box(6.6, 11, 7.0, 7.3, 30, 9.0, brass)
    m.box(7.5, 13, 7.6, 8.1, 24, 8.4, sunm, glow=True)
    m.mirror_x()


@model('longestday_flint_knife', grip=(8, 1), motion='dagger')
def flint_knife(m):
    """A leaf shaped flint blade struck off in long flakes, set in an antler handle bound with cord."""
    m.rod(8, -6, 3.2, 2.2, antler)
    for y in (-4.5, -2, 0.5):
        m.rod(8, y, y + 1, 2.9, rope)
    m.box(6, 3, 7, 10, 4.2, 9, brass)
    m.spike(8, 4, 8, 26, 5.4, flintm, depth=1.7, steps=7)
    m.box(7.4, 7, 7.7, 8.2, 19, 8.3, dewm)
    m.box(5.4, 9, 7.4, 6.2, 10.6, 8.6, flintm)
    m.box(9.8, 13, 7.4, 10.6, 14.6, 8.6, flintm)


@model('longestday_avenue_pole', grip=(8, 6), motion='polearm')
def avenue_pole(m):
    """A surveyor's ranging pole: red and white bands the whole way up, a small flag and a flint point on the end."""
    m.rod(8, -10, 22, 1.5, 'wood_oak')
    for k, y in enumerate(range(-8, 20, 3)):
        m.rod(8, y, y + 3, 2.0, redm if k % 2 == 0 else whitem)
    m.box(8.6, 14, 7.8, 13.4, 18.4, 8.2, redm)
    m.box(13.4, 15, 7.8, 14.2, 17.4, 8.2, whitem)
    m.rod(8, 22, 23.2, 2.8, brass)
    m.spike(8, 23, 8, 31, 2.8, flintm, depth=1.4, steps=5)


@model('longestday_sarsen_maul', grip=(8, 1), motion='hammer')
def sarsen_maul(m):
    """A round grey stone with a groove cut round it, lashed into a split haft with withies. Lichen has got onto the sunward side."""
    haft(m, -8, 14, 1.8, 'wood_oak', rope, [(-7, -2), (7, 12)], cap=brass)
    m.box(3.6, 14, 4.6, 12.4, 23, 11.4, sarsenm)
    m.box(4.6, 23, 5.4, 11.4, 25, 10.6, sarsenm)
    m.box(4.6, 12.6, 5.4, 11.4, 14, 10.6, sarsenm)
    m.box(3.2, 17.3, 4.2, 12.8, 18.5, 11.8, rope)
    m.box(3.2, 20.5, 4.2, 12.8, 21.5, 11.8, rope)
    m.box(3.4, 15, 5.6, 3.9, 19.4, 8.4, lichm)
    m.box(3.4, 21.8, 7, 3.9, 23.4, 9.6, lichm)
    m.box(7, 24.4, 4.8, 9.6, 25.4, 7.2, lichm)


@model('longestday_dew_lens', grip=(8, 0), motion='staff')
def dew_lens(m):
    """A hazel wand with a brass hoop at the top and one bead of dew held in it, with the sun caught in the middle."""
    haft(m, -9, 22, 1.6, 'wood_oak', rope, [(-8, -3), (10, 13)], cap=rope)
    m.box(7.2, 21.5, 7.2, 8.8, 23.5, 8.8, brass)
    m.ring(8, 26.5, 4.4, 0.9, 1.4, brass, segs=14)
    m.cone(8, 24, 26.6, 0.8, 2.9, dewm, steps=3, facets=12)
    m.cone(8, 26.6, 29, 2.9, 0.8, dewm, steps=3, facets=12)
    m.box(7, 25.6, 7.4, 9, 27.6, 8.6, sunm, glow=True)


pickaxe('longestday_antler_pick', antler, 'wood_oak', rope, accent=flintm, length=22, style='curved')
toolaxe('longestday_flint_axe', flintm, 'wood_oak', rope, accent=chalkm, length=21, style='hatchet')
shovel('longestday_blade_shovel', antler, 'wood_oak', rope, length=24, style='spade')
hoe('longestday_flint_sickle', flintm, 'wood_birch', rope, accent=antler, length=24, style='sickle')
fishing_rod('longestday_pond_line', 'wood_bamboo', rope, whitem, accent=dewm, length=36, style='plain')


@model('longestday_harebell', kind='block')
def harebell(m):
    """One stem that bends over at the top with three blue bells hanging from it, mouths down."""
    m.rod(8, 0, 9, 0.8, leafm)
    m.arc(10.2, 9, 2.2, 0, 160, 0.8, 0.8, leafm)
    m.box(8.4, 2, 7.6, 11.4, 3.2, 8.4, leafm)
    for x, y in ((12.4, 6.6), (9.8, 6.2), (7.2, 7.6)):
        m.cone(x, y, y + 3, 2.0, 0.5, bluem, steps=3, facets=8)
        m.box(x - 0.5, y - 0.4, 7.5, x + 0.5, y, 8.5, whitem)


@model('longestday_shade_coin', kind='block')
def shade_coin(m):
    """A brass coin lying flat with its face split down the middle: one half a cold grey blue and the other a warm gold."""
    m.cone(8, 1, 2.6, 6, 6, brass, steps=1, facets=14)
    m.box(2.6, 2.6, 2.6, 8, 3.1, 13.4, dewm)
    m.box(8, 2.6, 2.6, 13.4, 3.1, 13.4, sunm, glow=True)
    m.box(7.7, 2.6, 2.2, 8.3, 3.2, 13.8, flintm)


@model('longestday_folding_chair', kind='block')
def folding_chair(m):
    """A canvas folding chair with a blue and white striped seat, crossed brass legs and a red back."""
    for k in range(5):
        m.box(3 + k * 2, 6, 3, 5 + k * 2, 6.8, 11, bluem if k % 2 == 0 else whitem)
    m.box(3, 0, 3, 4, 6, 4, brass)
    m.box(12, 0, 3, 13, 6, 4, brass)
    m.box(3, 0, 10, 4, 6, 11, brass)
    m.box(12, 0, 10, 13, 6, 11, brass)
    m.box(3, 6.8, 10.4, 13, 13.4, 11.4, redm)
    m.box(2.6, 12.4, 10, 13.4, 13.8, 11.8, brass)


@model('longestday_midsummer_helmet', kind='worn', gui=ICON_VIEW)
def midsummer_helmet(m):
    """A small trilithon worn on the head: an upright at each cheek, a lintel over the brow and the face looking out through the arch between them."""
    m.box(0.4, 2.6, 1.6, 4.6, 12, 14.4, sarsenm)
    m.box(11.4, 2.6, 1.6, 15.6, 12, 14.4, sarsenm)
    m.box(4.6, 2.6, 12.4, 11.4, 12, 14.4, sarsenm)
    m.box(-0.4, 12, 0.8, 16.4, 16.4, 15.2, sarsenm)
    m.box(4.6, 11.2, 1.0, 11.4, 12, 1.8, flintm)
    m.box(1.2, 4.4, 1.3, 2.2, 5.8, 1.7, lichm)
    m.box(3, 13.6, 0.6, 4.6, 14.4, 1.0, lichm)
    for x in (3.6, 12.4):
        m.cone(x, 16.4, 18.2, 1.7, 1.3, sarsenm, steps=2, facets=8)


@model('longestday_midsummer_chestplate', kind='worn', gui=ICON_VIEW)
def midsummer_chestplate(m):
    """A slab of grey stone with mortise joints cut in it, and across the shoulders a garland of harebell and thyme that has not wilted."""
    m.box(3.6, 2.6, 5.2, 12.4, 12.6, 10.8, sarsenm)
    m.box(3.4, 7.4, 4.8, 12.6, 8.4, 11.2, flintm)
    m.box(7.5, 2.6, 4.7, 8.5, 12.6, 5.2, flintm)
    m.box(4.6, 4, 4.8, 6.4, 6.4, 5.4, lichm)
    for x0, x1 in ((0.2, 4.2), (11.8, 15.8)):
        m.box(x0, 10, 4.6, x1, 12.4, 11.4, sarsenm)
    m.box(0.4, 12.2, 4.4, 15.6, 13.0, 11.6, leafm)
    for i in range(8):
        m.box(0.8 + i * 1.8, 12.8, 4.2, 2.4 + i * 1.8, 14.6, 11.8, bluem if i % 2 == 0 else pinkm)
    m.box(7.6, 13, 3.8, 8.4, 15.2, 4.4, whitem)


icons('longestday_midsummer', pieces=('leggings', 'boots'), main=sarsenm, trim=chalkm, dark=flintm, accent=lichm, lit=sunm, legs='full', boots='boots')


@armor('longestday_midsummer')
def midsummer(s):
    """Grey sarsen plate with lichen on it, mortised at every joint, in the shape of a trilithon: an upright at each cheek and a lintel over the brow so the face looks
    out through an arch. A garland of harebell and thyme lies across the shoulders and over the arms in bright colours against all the grey."""
    s.ramp('stone', ['C4C4BA', '9A9A92', '727270', '4A4A52'], 'SsdD')
    s.ramp('lich', ['E8E8A0', 'C4C870', '948E4C'], 'YyX')
    s.ramp('moss', ['C4E0A0', '98BC80', '688E5C'], 'GgH')
    s.ramp('blue', ['C8D4FA', '8CA4E8', '5C70B8'], 'BbN')
    s.ramp('pink', ['F8C8E8', 'D890C8', 'A05C98'], 'PpO')
    s.ramp('leaf', ['A4D468', '70A844', '446E2C'], 'FfE')
    s.dot('K', 0x2E2E36)
    s.dot('L', 0xFFE9A0)

    h = s.head
    h.shade('stone')
    h.map('f', ['SSsSSsSd', 'SsSSsSsd', 'dDdDDdDD', 'Ss....sd', 'Gs....sH', 'Ss....sd', 'sS....Sd', 'dD....Dd'])
    h.map('r', ['SSsSSsSd', 'SsSSsSsd', 'dDdDDdDD', 'SsSd....', 'SYyd....', 'SsSd....', 'sSsd....', 'dDDd....'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['SSsSSsSd', 'SsSSsSsd', 'dDdDDdDD', 'SsKSSKsd', 'SsSSsSsd', 'SGgSSsSd', 'sSsSSsSd', 'dDdDDdDD'])
    h.map('t', ['SsSSSsSS', 'SYySSsSd', 'SsSSGgSd', 'SsSSSsSd', 'SsSYySSd', 'SsSSSsSd', 'SsSSSsSd', 'dDdDDdDD'])
    s.hat.map('f', ['..Yy..G.', '........', '........', 'H.......', '........', '........', '.......y', '........'])
    s.hat.map('r', ['.Yy.....', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['...Gg...', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '.dD..dD.', '.DK..KD.', '........', '........', '........', '........', '........'])

    b = s.body
    b.shade('stone')
    b.map('f', ['FBFPFBFP', 'bFpFbFpF', 'SSsSSsSd', 'SsKSSKSd', 'SsKYyKsd', 'SsKSSKsd', 'SsKSSKsd', 'SsKSGKgd', 'dDdKKdDD', 'SSsSSsSd', 'SsSSsSsd', 'dDdDDdDD'])
    b.map('b', ['FPFBFPFB', 'pFbFpFbF', 'SSsSSsSd', 'SsKSSKSd', 'SsKSSKsd', 'SYyKSKsd', 'SsKSSKsd', 'SsKSSKsd', 'dDdKKdDD', 'SSsSSsSd', 'SsSSsSsd', 'dDdDDdDD'])
    for face in 'rl':
        b.map(face, ['FBFP', 'bFpF', 'SsSd', 'SsKd', 'SsSd', 'SsKd', 'SYyd', 'SsSd', 'dDDd', 'SsSd', 'SsSd', 'dDDd'])
    b.map('t', ['FBFPFBFP', 'SsSSsSsd', 'SsSSsSsd', 'dDdDDdDD'])
    a = s.arm
    a.shade('stone')
    for face in 'frbl':
        a.map(face, ['FPFB', 'bFpF', 'SssS', 'SsKd', 'SsSd', 'SKSd', 'SYyd', 'SsSd', 'SsKd', 'dDDd', 'SsSd', 'dDDd'])
    a.map('t', ['FPFB', 'bFpF', 'SssS', 'dDDd'])
    w = s.waist
    w.shade('stone')
    for face in 'fb':
        w.map(face, ['dDdDDdDD', 'SsKSSKsd', 'SsSSsSsd', 'SYySSsSd', 'SsSSsSsd', 'dDdDDdDD'], y=6)
    for face in 'rl':
        w.map(face, ['dDDd', 'SsKd', 'SsSd', 'SsSd', 'SsSd', 'dDDd'], y=6)
    g = s.leg
    g.shade('stone')
    for face in 'frbl':
        g.map(face, ['SssS', 'SsSd', 'SKSd', 'SsSd', 'SsSd', 'dDDd', 'SsSd', 'SsKd', 'SGgd', 'SsSd', 'dDDd', 'dDDd'])
    f = s.foot
    f.shade('stone')
    for face in 'frbl':
        f.map(face, ['SsSd', 'SYyd', 'SsSd', 'sSSd', 'dDDd', 'dDDd'], y=6)
    f.map('u', ['dDDd', 'DddD', 'DddD', 'dDDd'])


# Who is still out there.

@humanoid('longestday_sitter')
def sitter(s):
    """One of the people who sat up on the bank: a red knitted hat with a white bobble, a tartan blanket round the shoulders and a flask in one hand."""
    s.ramp('wool', ['E8685A', 'C0392B', '8E2A22', '5E1A16'], 'RrQq')
    s.ramp('cream', ['FAF2DE', 'DACEAE', 'A89C80'], 'ZzX')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('trou', ['7C7A6C', '5E5C52', '3E3C36'], 'TtU')
    s.cover('wool')
    s.body.rect('f', 0, 0, 8, 12, 'r').rect('f', 0, 3, 8, 4, 'Z').rect('f', 0, 8, 8, 9, 'Z').vline('f', 2, 0, 12, 'Z').vline('f', 5, 0, 12, 'Z').vline('f', 3, 0, 12, 'Q')
    s.body.rect('b', 0, 0, 8, 12, 'r').rect('b', 0, 4, 8, 5, 'Z').vline('b', 3, 0, 12, 'Z')
    s.arm.shade('wool', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('trou')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'X').rect('f', 5, 3, 7, 4, 'X').hline('f', 6, 2, 6, 'J')
    s.head.rect('f', 0, 0, 8, 2, 'R').rect('f', 0, 2, 8, 3, 'Z')
    k = s.kit
    k.at(0, 4.6, 0, 8.6, 2.2, 8.6, 'C0392B')
    k.at(0, 5.8, 0, 8.6, 0.7, 8.6, 'FAF2DE')
    k.at(0, 7.0, 0, 2.6, 2.6, 2.6, 'FAF2DE')
    k.at(5.6, -5.2, 2.2, 1.9, 4.6, 1.9, 'DDE2E6')
    k.at(5.6, -2.8, 2.2, 2.3, 0.8, 2.3, '8E98A0')


@humanoid('longestday_shade')
def shade(s):
    """The short shadow of a tall thing, standing up: flat blue black all over with a paler edge, two white eyes and a long dark train that lies along the ground behind it."""
    s.ramp('dusk', ['7C8EAE', '56688C', '36466A', '202C4A'], 'DdQq')
    s.cover('dusk')
    for part in (s.body, s.arm, s.leg):
        part.shade('dusk', tone=2)
    s.body.rect('f', 0, 0, 8, 1, 'D').vline('f', 0, 0, 12, 'd').vline('f', 7, 0, 12, 'Q')
    s.head.shade('dusk', tone=2)
    s.head.rect('f', 1, 3, 3, 5, 'D').rect('f', 5, 3, 7, 5, 'D')
    s.head.dots('f', 'D', (2, 3), (6, 3))
    k = s.kit
    k.at(0, -5.9, -8, 7.4, 0.4, 12, '1E2644')
    k.at(0, -5.8, -12.4, 5.0, 0.3, 4, '30406A')
    k.at(0, 6.0, 0, 1.2, 4.0, 1.2, '56688C')


@humanoid('longestday_steward')
def steward(s):
    """A steward from the day itself: a yellow jacket with a white armband, a flat cap, a lanyard and a lantern in the hand. The lantern is held out in front."""
    s.ramp('jacket', ['F8EA7A', 'E0C440', 'B09020', '78600C'], 'JjUu')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhK')
    s.ramp('slack', ['6C7480', '4E5560', '343A44'], 'TtV')
    s.ramp('band', ['FFFFFF', 'DADAD0', 'A8A8A0'], 'WwX')
    s.cover('jacket')
    s.body.rect('f', 0, 0, 8, 2, 'J').vline('f', 3, 0, 12, 'U').vline('f', 4, 0, 12, 'u').rect('f', 5, 3, 7, 6, 'u')
    s.arm.shade('jacket', tone=1)
    s.arm.rect('f', 0, 3, 4, 5, 'W').rect('r', 0, 3, 4, 5, 'W').rect('l', 0, 3, 4, 5, 'W').rect('b', 0, 3, 4, 5, 'W')
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('slack')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'K').rect('f', 5, 3, 7, 4, 'K').hline('f', 6, 2, 6, 'K')
    k = s.kit
    k.at(0, 4.4, 0, 9.0, 1.6, 9.0, '4E5560')
    k.at(0, 4.6, 4.2, 9.0, 0.6, 3.4, '343A44')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_longestday  # noqa: E402

places_longestday.draw(c)
