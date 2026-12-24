"""Copy B11, The Colosseum: a postage stamp of the arena, engraved in two inks. Cream paper and carmine ink, with the gold of the sand and the blue of the sky laid in.
The two foods are drawn by hand here and nowhere else, so they share a shape with nothing in tools/foodforms.py."""

import math

import copykit
import places_colosseum
from copykit import *  # noqa: F401,F403

c = Copy('b11')
c.world(sky=0x6FA6DE, fog=0xF4E6C6, clouds=0xB9BAC2, cloud_height=312, fog_start=200, fog_end=980, sun_at=28, daylight=1.0, stars=0.0, sunlight=0xFFDFA0, light=0x3A3022,
        music='minecraft:music.game', particle='white_ash', chance=0.0015)
c.biome('seven_hills', grass=0xC8C27A, foliage=0x7C9A52, water=0x6FA8D8, sky=0x70A8E0, fog=0xF6E8C8, particle='white_ash', chance=0.002, temp=0.75)
c.biome('forum_plain', grass=0xD4C884, foliage=0x8AA45A, water=0x78B0DC, sky=0x76ACE2, fog=0xF8EACC, particle='white_ash', chance=0.002, temp=0.8)
c.biome('ink_terraces', grass=0xC4885A, foliage=0xA06A48, water=0x6AA2D2, sky=0x6CA4DC, fog=0xF2DFC0, particle='cherry_leaves', chance=0.0015, temp=0.78)
c.biome('paper_margin', grass=0xEFE6CC, foliage=0xD8D0B0, water=0x84B4DE, sky=0x82B2E4, fog=0xFBF2DA, fog_end=560, particle='white_ash', chance=0.004, temp=0.7)

c.ground('colosseum_hatch', 'lines', 0xE6D6AE, accent=0x8C7A56, second=0xF6EBCC)
c.ground('colosseum_carmine', 'print', 0xB63A30, accent=0x6E1E1C, second=0xD8685A)
c.ground('colosseum_gilt', 'sand', 0xE0B24E, accent=0xA87A28, second=0xF4D880)
c.ground('colosseum_paper', 'plate', 0xF4EBD4, accent=0xC8503E, second=0xB8AE90)
c.ore('colosseum_perforite', 0x9A2E3C, 'ring', 'lump', 'disc', host='colosseum_hatch')
c.ore('colosseum_frankiron', 0x6C7480, 'bar', 'block', 'ingot', host='colosseum_carmine')
c.ore('colosseum_gum_amber', 0xE8A530, 'drop', 'beads', 'drop', host='colosseum_paper')
c.ore('colosseum_hinge_copper', 0xC87848, 'hook', 'curl', 'rod', host='colosseum_gilt')


def _bill():
    """The boss's part: a bill rolled up and tied with red tape, one end curling open to show the lines of print, a wax seal on the tape."""
    return [
        '................',
        '..2222222222....',
        '.211111111112...',
        '.21aabaabaab12..',
        '.2111111111112..',
        '.21aabaabaab12..',
        '.2111111111112..',
        '..21aabaab1123..',
        '..221111111123..',
        '...2222222233...',
        '...3rrrrrrrr3...',
        '...3rssrrrrr3...',
        '...3rssrrrrr3...',
        '...3rrrrrrrr3...',
        '....33333333....',
        '................']


c.icon('colosseum_bill', 0xF0E6CC, _bill(), a=0x4A3C30, b=0x8C7A66, r=0xB8352E, s=0xE8C36A)


def _cone():
    """A paper cone of roast chestnuts: a twist of striped paper, brown nuts heaped at the mouth with one split open."""
    g = [['.'] * 16 for _ in range(16)]
    for y in range(1, 5):
        for x in range(3, 13):
            if (x - 3 - (y - 1) * 0.3) ** 2 + ((y - 2.2) * 2.2) ** 2 < 24:
                g[y][x] = 'n' if (x + y) % 3 else 'm'
    for k, (x, y) in enumerate(((5, 3), (8, 2), (10, 3), (6, 2), (9, 4))):
        g[y][x] = 'd'
        g[y - 1][x] = 'n'
    g[3][8] = 'y'
    g[3][9] = 'y'
    for y in range(5, 15):
        half = 6 - (y - 5) * 0.55
        for x in range(16):
            if abs(x - 7.5) <= half:
                tone = '1' if x < 7 else '2' if x < 10 else '3'
                g[y][x] = 'r' if (y // 2 + (x > 7)) % 2 == 0 else tone
    g[14][7] = '4'
    g[14][8] = '4'
    return [''.join(r) for r in g]


c.icon('colosseum_chestnut_cone', 0xF0E6CC, _cone(), n=0x8A5A32, m=0x6A4022, d=0x3E2616, y=0xF0D890, r=0xC8503E)


def _cup():
    """A clay cup of posca: a red band under the rim, a handle on one side and a half moon of sour red wine showing at the top."""
    g = [['.'] * 16 for _ in range(16)]
    for y in range(2, 14):
        half = 5.2 - abs(y - 5) * 0.12 if y > 5 else 5.4
        for x in range(16):
            if abs(x - 7.5) <= half:
                g[y][x] = '1' if x < 6 else '2' if x < 9 else '3' if x < 11 else '4'
    for x in range(3, 13):
        g[2][x] = 'w' if x % 4 else 'v'
        g[3][x] = 'w' if 4 <= x <= 11 else '4'
    for y in range(6, 8):
        for x in range(3, 13):
            g[y][x] = 'r'
    for x in range(4, 12):
        g[10][x] = 'k' if x % 2 else 'r'
    for y in range(5, 11):
        g[y][13] = 'h'
    g[5][14] = 'h'
    g[10][14] = 'h'
    for y in (6, 7, 8, 9):
        g[y][14] = 'h'
    for x in range(5, 11):
        g[13][x] = '5'
    g[14][6] = '5'
    g[14][7] = '5'
    g[14][8] = '5'
    g[14][9] = '5'
    return [''.join(r) for r in g]


c.icon('colosseum_posca_cup', 0xD8905C, _cup(), w=0x9C1E34, v=0x6E1226, r=0xB8352E, k=0xF4E8CC, h=0xB8703C)

# The prize that only the arena pays: a laurel crown of gilt leaves.
c.icon('colosseum_laurel', 0x6C9A44, [
    '................',
    '...1........1...',
    '..121......121..',
    '.12g21....12g21.',
    '.1223g1..1g3221.',
    '.123g21..12g321.',
    '.12g221..122g21.',
    '.1223321.1233221',
    '..12g321..123g2.',
    '..1223g1..1g322.',
    '...123g1..1g32..',
    '...12g32..23g2..',
    '....1233..3321..',
    '.....1r1111r1...',
    '......rrrrrr....',
    '................'], g=0xE8C050, r=0xB8352E)

sailm = c.mat('cb11_sail', 'cloth', 0xF0E6CA)
redm = c.mat('cb11_red', 'enamel', 0xB8352E)
creamm = c.mat('cb11_cream', 'enamel', 0xF2E8CC)
steel = c.mat('cb11_steel', 'metal', 0xB4BCC6)
darksteel = c.mat('cb11_darksteel', 'metal', 0x58606C)
gilt = c.mat('cb11_gilt', 'metal', 0xDDAE4A)
tin = c.mat('cb11_tin', 'metal', 0xA8AEB8)
rope = c.mat('cb11_rope', 'wrap', 0xB89A68)
inkm = c.mat('cb11_ink', 'enamel', 0x3A2A22)
sandm = c.mat('cb11_sand', 'rock', 0xE2C57A)
travertine = c.mat('cb11_travertine', 'rock', 0xE0D2AC)
ivory = c.mat('cb11_ivory', 'satin', 0xEADFC4)
bronze = c.mat('cb11_bronze', 'metal', 0xA86A3C)
laurelm = c.mat('cb11_laurel', 'cloth', 0x5E8E3A)
redclay = c.mat('cb11_redclay', 'clay', 0xB8503A)
wine = c.mat('cb11_wine', 'enamel', 0x7E1E30)


@model('colosseum_franking_blade', grip=(8, 1))
def franking_blade(m):
    """A long straight blade with a row of square perforations down the middle and a wavy cancelling line cut along the flat, a cream frame for a guard and a stamp roller for a pommel."""
    haft(m, -7, 5, 1.8, 'wood_oak', redm, [(-5.5, -1.5)], cap=gilt)
    m.rod(8, -9.4, -7.6, 3.4, gilt)
    m.box(4.2, 5, 6.4, 11.8, 6.4, 9.6, creamm)
    m.box(3.6, 5.2, 6.8, 4.6, 8.6, 9.2, redm)
    m.box(11.4, 5.2, 6.8, 12.4, 8.6, 9.2, redm)
    m.blade(6.4, 29.5, 3.8, 1.8, 1.0, steel, steps=7, edge=creamm)
    m.box(7.4, 29, 7.5, 8.6, 31.4, 8.5, steel)
    for k in range(7):
        y = 8.2 + k * 2.9
        m.box(7.3, y, 7.4, 8.7, y + 1.3, 8.6, inkm)
    for k in range(6):
        x = 6.3 + (k % 2) * 1.1
        m.box(x, 9.6 + k * 3.2, 8.3, x + 1.2, 10.6 + k * 3.2, 8.7, redm)


@model('colosseum_rouletting_wheel', grip=(8, 1), motion='dagger')
def rouletting_wheel(m):
    """A short handle with a toothed wheel spinning on a fork at the end, the kind that perforates a sheet of stamps in one pass."""
    haft(m, -6, 6, 1.8, 'wood_oak', redm, [(-4.5, -1)], cap=tin)
    m.box(5.4, 6, 6.8, 6.4, 11, 9.2, tin)
    m.box(9.6, 6, 6.8, 10.6, 11, 9.2, tin)
    m.ring(8, 12, 4.2, 1.4, 1.2, steel, segs=16)
    for a in range(0, 360, 22):
        x, y = 8 + 5.0 * math.cos(math.radians(a)), 12 + 5.0 * math.sin(math.radians(a))
        m.box(x - 0.6, y - 0.6, 7.2, x + 0.6, y + 0.6, 8.8, steel)
    m.box(7.3, 11.3, 6.6, 8.7, 12.7, 9.4, gilt)
    m.box(7.6, 14.4, 7.4, 8.4, 20, 8.6, steel)


@model('colosseum_mast_pike', grip=(8, 6), motion='polearm')
def mast_pike(m):
    """A short mast of the awning with a striped pennant of sailcloth streaming from the top and a gilt ball over the point."""
    m.rod(8, -10, 24, 1.6, 'wood_oak')
    for k, y in enumerate(range(-9, 17, 4)):
        m.rod(8, y, y + 1.2, 2.2, rope)
    m.rod(8, 24, 25.6, 2.6, gilt)
    m.cone(8, 25.6, 29.6, 2.0, 0.5, gilt, steps=4, facets=6)
    for k in range(6):
        m.box(8.6 + k * 1.2, 20.0 - k * 0.5, 7.8, 9.8 + k * 1.2, 24.0 - k * 0.2, 8.2, redm if k % 2 == 0 else sailm)
    m.box(15.8, 20.8, 7.8, 16.4, 23.4, 8.2, redm)


@model('colosseum_winch_maul', grip=(8, 1), motion='hammer')
def winch_maul(m):
    """The drum of a lift winch on a haft: a barrel of planks bound with iron, a crank bar through it and a hook on a short chain."""
    haft(m, -8, 14, 1.8, 'wood_oak', rope, [(-7, -2), (7, 12)], cap=darksteel)
    m.box(3.4, 14, 4.6, 12.6, 22.6, 11.4, 'wood_oak')
    for y in (14.6, 18, 21.6):
        m.box(3.0, y, 4.2, 13.0, y + 1.0, 11.8, darksteel)
    m.box(1.6, 17.6, 7.4, 14.4, 19.0, 8.6, bronze)
    m.box(0.8, 16.6, 7.0, 2.4, 20.0, 9.0, bronze)
    m.box(13.6, 16.6, 7.0, 15.2, 20.0, 9.0, bronze)
    m.chain([(8, 14), (8.4, 11), (9, 9.4)], steel, link=2.0, thick=0.6)
    m.box(8.4, 7.4, 7.4, 9.6, 9.4, 8.6, steel)
    m.box(9.4, 7, 7.4, 10.8, 8.2, 8.6, steel)


@model('colosseum_criers_horn', grip=(8, 0), motion='staff')
def criers_horn(m):
    """A tin megaphone as tall as a man's arm on a pole, banded in red and cream rings, with a rope loop to hang it from and the mouth held open toward the front."""
    haft(m, -9, 14, 1.6, 'wood_oak', rope, [(-8, -3), (6, 8)], cap=tin)
    m.cone(8, 12, 17, 1.2, 2.2, tin, steps=3, facets=10)
    for k in range(5):
        m.cone(8, 17 + k * 2.4, 19.4 + k * 2.4, 2.2 + k * 0.9, 3.1 + k * 0.9, redm if k % 2 == 0 else creamm, steps=1, facets=12)
    m.ring(8, 29.0, 6.6, 0.9, 1.3, tin, segs=16, plane='xz')
    m.box(7, 12, 7, 9, 13.6, 9, gilt)
    m.ring(8, 3, 3.4, 0.7, 0.8, rope, segs=10)


@model('colosseum_victors_gladius', grip=(8, 1))
def victors_gladius(m):
    """The prize: a short broad leaf bladed sword in bright steel, a gilt guard worked as a laurel and a red grip with a gold pommel."""
    haft(m, -6, 4, 1.9, 'wood_oak', redm, [(-5, -1), (0.5, 3.5)], cap=gilt)
    m.box(3.6, 4, 6.2, 12.4, 5.6, 9.8, gilt)
    for x in (4.2, 6.2, 8.2, 10.2):
        m.box(x, 5.6, 6.8, x + 1.2, 6.8, 9.2, laurelm)
    m.blade(5.6, 14.4, 3.6, 5.6, 1.0, steel, steps=3, edge=creamm)
    m.blade(14.4, 26.5, 5.6, 1.2, 1.0, steel, steps=5, edge=creamm, fuller=(darksteel, False))


pickaxe('colosseum_quarry_pick', travertine, 'wood_oak', rope, accent=steel, length=22, style='straight')
toolaxe('colosseum_awning_axe', steel, 'wood_oak', redm, accent=creamm, length=21, style='broad')
shovel('colosseum_sand_rake', sandm, 'wood_oak', rope, length=26, style='scoop')
hoe('colosseum_vine_hook', steel, 'wood_birch', redm, accent=gilt, length=24, style='sickle')
fishing_rod('colosseum_net_line', 'wood_bamboo', rope, creamm, accent=redm, length=36, style='reel')


@model('colosseum_seat_token', kind='block')
def seat_token(m):
    """A flat ivory tab with a hole through the top and a seat number cut and filled with red, the sort handed out at a gate to be given back at the end."""
    m.box(4, 2, 7.2, 12, 14, 8.8, ivory)
    m.box(4, 2, 7.0, 12, 2.8, 9.0, creamm)
    m.box(7, 11.4, 6.8, 9, 13.2, 9.2, inkm)
    m.box(6.2, 5.4, 6.8, 9.8, 6.6, 9.2, redm)
    m.box(8.6, 5.4, 6.8, 9.8, 9.8, 9.2, redm)
    m.box(6.2, 8.6, 6.8, 9.8, 9.8, 9.2, redm)
    m.box(6.2, 7.4, 6.8, 7.4, 8.6, 9.2, redm)
    m.box(6.2, 3.6, 6.8, 9.8, 4.6, 9.2, redm)


@model('colosseum_ticket_stub', kind='block')
def ticket_stub(m):
    """A torn ticket stub lying flat: cream card with a red band across it, a row of perforation holes down the torn end and a wavy line of the cancelling stamp."""
    m.box(2, 1, 3, 14, 2, 13, creamm)
    m.box(2, 2, 6.4, 14, 2.4, 9.6, redm)
    for z in (3.6, 5.6, 7.6, 9.6, 11.6):
        m.box(2.2, 1.9, z, 3.4, 2.5, z + 1.0, inkm)
    for k in range(6):
        m.box(5 + k * 1.4, 2.0, 10.6 + (k % 2) * 0.8, 6.2 + k * 1.4, 2.5, 11.4 + (k % 2) * 0.8, inkm)
    m.box(9, 2.4, 3.8, 12.6, 2.9, 5.4, inkm)


@model('colosseum_rain_check', kind='block')
def rain_check(m):
    """A ticket folded once along its dotted line with a red stamp across the fold and a thin gold thread tying it shut."""
    m.box(2.4, 1, 4, 13.6, 2.6, 8, creamm)
    m.box(2.4, 2.6, 7.6, 13.6, 4.2, 12, sailm)
    m.box(2.4, 2.4, 7.4, 13.6, 2.8, 8.4, inkm)
    m.box(4, 4.2, 8.4, 12, 4.8, 11.6, redm)
    m.box(5, 4.8, 9.4, 11, 5.2, 10.6, creamm)
    m.box(7.2, 1, 3.6, 8.8, 4.4, 12.4, gilt)


@model('colosseum_perforate_helmet', kind='worn', gui=ICON_VIEW)
def fan_helmet(m):
    """A carmine helm with its edge cut in a row of holes, cheek plates of small numbered tags and a tall fan of striped sailcloth held up on two little masts."""
    m.box(0.8, 2.6, 0.8, 15.2, 14.6, 15.2, redm)
    m.box(2.2, 14.6, 2.2, 13.8, 15.9, 13.8, redm)
    m.box(2.8, 2.6, 0.6, 13.2, 10.2, 1, inkm)
    m.box(0.5, 10.4, 0.5, 15.5, 11.8, 15.5, creamm)
    for k in range(7):
        m.box(1.0 + k * 2.0, 10.6, 0.3, 1.9 + k * 2.0, 11.6, 0.8, inkm)
    for x0, x1 in ((0.2, 2.4), (13.6, 15.8)):
        m.box(x0, 4, 1.0, x1, 10.4, 5.2, creamm)
        m.box(x0 + 0.5, 5.4, 0.8, x1 - 0.5, 6.6, 1.2, inkm)
        m.box(x0 + 0.5, 7.8, 0.8, x1 - 0.5, 8.8, 1.2, redm)
    for x in (3.4, 12.6):
        m.rod(x, 15.5, 23, 0.9, 'wood_oak')
        m.rod(x, 22.6, 23.8, 1.4, gilt)
    for k in range(9):
        x = 2.4 + k * 1.4
        top = 23 + 3.6 * math.sin(math.pi * (k + 0.5) / 9)
        m.box(x, 18, 7.6, x + 1.4, top, 8.4, redm if k % 2 == 0 else sailm)


@model('colosseum_perforate_chestplate', kind='worn', gui=ICON_VIEW)
def arch_chestplate(m):
    """A carmine plate torn along a line of holes at every edge, and round the neck a collar in the shape of the arena itself, a ring of tiny cream arches."""
    m.box(3.6, 2.6, 5.2, 12.4, 12.6, 10.8, redm)
    m.box(3.4, 2.4, 4.8, 12.6, 3.4, 11.2, creamm)
    for k in range(9):
        m.box(3.8 + k * 0.95, 2.6, 4.6, 4.5 + k * 0.95, 3.4, 5.0, inkm)
    m.box(3.4, 11.4, 4.8, 12.6, 12.6, 11.2, creamm)
    m.box(6.6, 5, 4.6, 9.4, 9.4, 5.0, creamm)
    m.box(7.2, 6, 4.4, 8.8, 7.4, 4.8, inkm)
    for x0, x1 in ((0.2, 4.2), (11.8, 15.8)):
        m.box(x0, 10, 4.6, x1, 12.4, 11.4, redm)
        m.box(x0, 9.6, 4.4, x1, 10.4, 11.6, creamm)
    m.ring(8, 13.2, 4.3, 0.9, 5.6, creamm, plane='xz', segs=20)
    for k in range(10):
        a = math.tau * k / 10
        x, z = 8 + 4.9 * math.cos(a), 8 + 4.9 * math.sin(a)
        m.box(x - 0.7, 12.8, z - 0.7, x + 0.7, 14.8, z + 0.7, creamm)
        m.box(x - 0.3, 12.8, z - 0.3, x + 0.3, 14.0, z + 0.3, inkm)


icons('colosseum_perforate', pieces=('leggings', 'boots'), main=redm, trim=creamm, dark=inkm, accent=gilt, lit=gilt, legs='kilt', boots='sandals')


@armor('colosseum_perforate')
def perforate(s):
    """Carmine plate edged all round with a row of holes like a sheet torn off a roll. The helm has a fan of striped sailcloth on two little masts and cheek plates of small numbered tags. The neck sits in a collar of tiny cream arches shaped like the arena."""
    s.ramp('car', ['EC7468', 'C0392B', '8E2A22', '5E1A16'], 'RrQq')
    s.ramp('cream', ['FBF4E0', 'DDD0AE', 'AA9E82', '7C725C'], 'ZzXx')
    s.ramp('gold', ['F4DA70', 'DDAE4A', 'A67C2E'], 'GgO')
    s.dot('K', 0x3A2A22)

    perf = lambda edge, fill: ''.join(edge if i % 2 == 0 else fill for i in range(8))  # noqa: E731

    h = s.head
    h.shade('car')
    h.map('f', ['KrKrKrKr', 'RRRRRRRR', 'rrrrrrrr', 'ZZ....ZZ', 'ZK....KZ', 'ZZ....ZZ', 'zz....zz', 'xX....Xx'])
    h.map('r', ['KrKrKrKr', 'RRRRRRRR', 'rrrrrrrr', 'ZZZ.....', 'ZKZ.....', 'ZZZ.....', 'zzz.....', 'xXX.....'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['KrKrKrKr', 'RRRRRRRR', 'rrrrrrrr', 'rrQQrrQQ', 'QQrrQQrr', 'rrQQrrQQ', 'ZzZzZzZz', 'xXxXxXxX'])
    h.map('t', ['RRRRRRRR', 'RZRZRZRZ', 'RZRZRZRZ', 'RRRRRRRR', 'RZRZRZRZ', 'RZRZRZRZ', 'RRRRRRRR', 'rrrrrrrr'])
    s.hat.map('f', ['ZzZzZzZz', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['ZzZz....', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['ZzZzZzZz', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '.GG..GG.', '.gg..gg.', '........', '........', '........', '........', '........'])

    b = s.body
    b.shade('car')
    arches = 'ZXZXZXZX'
    b.map('f', ['ZzZzZzZz', 'ZKZKZKZK', 'zzXXXXzz', 'KrRRRRrK', 'rRrrrrRr', 'KRrZZrRK', 'rRrZKrRr', 'KRrZZrRK', 'rRrrrrRr', 'KrQQQQrK', 'rQrQrQrQ', 'KqKqKqKq'])
    b.map('b', ['ZzZzZzZz', 'ZKZKZKZK', 'zzXXXXzz', 'KrRRRRrK', 'rRrrrrRr', 'KRrQQrRK', 'rRrQQrRr', 'KRrQQrRK', 'rRrrrrRr', 'KrQQQQrK', 'rQrQrQrQ', 'KqKqKqKq'])
    for face in 'rl':
        b.map(face, ['ZzZz', 'ZKZK', 'zzXX', 'KrRr', 'rRrr', 'KRrr', 'rRrr', 'KRrr', 'rRrr', 'KrQr', 'rQrQ', 'KqKq'])
    b.map('t', ['ZzZzZzZz', 'ZKZKZKZK', 'ZzZzZzZz', 'XxXxXxXx'])
    a = s.arm
    a.shade('car')
    for face in 'frbl':
        a.map(face, ['ZzZz', 'ZKZK', 'zzXX', 'KrRr', 'rRrr', 'KRrr', 'rRrr', 'KrQr', 'rQrQ', 'KqKq', 'rrQr', 'qKqK'])
    a.map('t', ['ZzZz', 'ZKZK', 'rRrr', 'qqqq'])
    w = s.waist
    w.shade('car')
    for face in 'fb':
        w.map(face, ['KqKqKqKq', 'rQrZZrQr', 'QrQZKQrQ', 'rQrZZrQr', 'QqQqQqQq', 'KqKqKqKq'], y=6)
    for face in 'rl':
        w.map(face, ['KqKq', 'rQrQ', 'QrQr', 'rQrQ', 'QqQq', 'KqKq'], y=6)
    g = s.leg
    g.shade('car')
    for face in 'frbl':
        g.map(face, ['KrKr', 'rRrr', 'RrRr', 'rrrr', 'KrKr', 'rQrQ', 'QrQr', 'rQrQ', 'KrKr', 'rQrQ', 'QqQq', 'KqKq'])
    f = s.foot
    f.shade('car')
    for face in 'frbl':
        f.map(face, ['rRrr', 'ZzZz', 'rQrQ', 'KrKr', 'QqQq', 'KqKq'], y=6)
    f.map('u', ['qQqQ', 'QqQq', 'qQqQ', 'QqQq'])


# Who is still in the seats.

@humanoid('colosseum_usher')
def usher(s):
    """A gate usher in a long carmine coat piped in cream with a peaked cap and white gloves, and a pole with a lantern over his shoulder to show the way to a seat."""
    s.ramp('coat', ['E26A5C', 'C0392B', '8E2A22', '5E1A16'], 'RrQq')
    s.ramp('cream', ['FBF4E0', 'DDD0AE', 'AA9E82'], 'ZzX')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('slack', ['6A5E52', '4E443A', '362E26'], 'TtU')
    s.cover('coat')
    s.body.rect('f', 0, 0, 8, 12, 'r').vline('f', 0, 0, 12, 'Z').vline('f', 7, 0, 12, 'Z').rect('f', 0, 5, 8, 6, 'Q').vline('f', 3, 0, 12, 'z').vline('f', 4, 0, 12, 'z')
    s.body.rect('b', 0, 0, 8, 12, 'r').vline('b', 3, 0, 12, 'Q')
    s.arm.shade('coat', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'Z').rect('r', 0, 9, 4, 12, 'Z').rect('l', 0, 9, 4, 12, 'Z').rect('b', 0, 9, 4, 12, 'Z')
    s.leg.shade('slack')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'U').rect('f', 5, 3, 7, 4, 'U').hline('f', 6, 2, 6, 'J')
    s.head.rect('f', 0, 0, 8, 2, 'r').rect('f', 0, 2, 8, 3, 'Q')
    k = s.kit
    k.at(0, 4.6, 0, 9.2, 1.8, 9.2, 'C0392B')
    k.at(0, 4.4, 4.9, 9.2, 0.7, 3.2, '5E1A16')
    k.at(5.8, 2.0, 1.0, 0.9, 16, 0.9, '9C7A4C')
    k.at(5.8, 11.2, 1.0, 2.6, 3.2, 2.6, 'F2C860', glow=True)
    k.at(5.8, 13.2, 1.0, 3.4, 0.8, 3.4, '3A2A22')


@humanoid('colosseum_poster')
def poster(s):
    """A bill poster in a coat plastered with paper, every inch of it a notice announcing the same games, with a paste brush in one hand and a bucket on his back."""
    s.ramp('paper', ['FBF4E0', 'E6DAB8', 'C4B894', '948868'], 'ZzXx')
    s.ramp('ink', ['B8352E', '8E2A22', '5E1A16'], 'RrQ')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('slack', ['7A7466', '5A5548', '3A372E'], 'TtU')
    s.dot('K', 0x3A2A22)
    s.cover('paper')
    for face in 'fb':
        s.body.rect(face, 0, 0, 8, 12, 'z')
        for y in (0, 4, 8):
            s.body.rect(face, 1, y, 4, y + 3, 'Z').hline(face, y + 1, 1, 4, 'K').hline(face, y + 2, 1, 3, 'R')
            s.body.rect(face, 4, y + 1, 7, y + 4, 'Z').hline(face, y + 2, 4, 7, 'K').hline(face, y + 3, 4, 6, 'R')
    s.arm.shade('paper', tone=1)
    s.arm.rect('f', 0, 0, 4, 9, 'Z').hline('f', 2, 0, 3, 'K').hline('f', 5, 0, 3, 'R')
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('slack')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'K').rect('f', 5, 3, 7, 4, 'K').hline('f', 6, 2, 6, 'J')
    s.head.rect('f', 0, 0, 8, 2, 'x').rect('f', 0, 2, 8, 3, 'X')
    k = s.kit
    k.at(0, 4.6, 0, 9.6, 1.4, 9.6, 'C4B894')
    k.at(0, -8.0, -4.6, 6.6, 7.6, 4.4, '948868')
    k.at(0, -4.0, -4.6, 6.8, 0.8, 4.6, '5A5548')
    k.at(5.8, -5.6, 2.2, 1.4, 7.0, 1.4, 'C8A06A')
    k.at(5.8, -9.8, 2.2, 3.4, 1.6, 2.0, 'F2F2EA')


@humanoid('colosseum_retiarius')
def retiarius(s):
    """A net fighter of the sand: bare chested with one great carmine shoulder guard standing up beside the head, a short cream kilt, a trident in one hand and a coil of net hanging from the other."""
    s.ramp('skin', ['E8C8A4', 'C8A280', '9A7658'], 'HhJ')
    s.ramp('guard', ['E26A5C', 'C0392B', '8E2A22', '5E1A16'], 'RrQq')
    s.ramp('cream', ['FBF4E0', 'DDD0AE', 'AA9E82'], 'ZzX')
    s.ramp('rope', ['D8BC82', 'B89A68', '8A7048'], 'NnM')
    s.dot('K', 0x3A2A22)
    s.cover('skin')
    s.body.shade('skin', tone=1)
    s.body.hline('f', 3, 1, 7, 'J').vline('f', 4, 3, 8, 'J')
    s.arm.shade('skin', tone=1)
    s.arm.rect('f', 0, 0, 4, 4, 'r').rect('r', 0, 0, 4, 4, 'r').rect('b', 0, 0, 4, 4, 'r').rect('l', 0, 0, 4, 4, 'r')
    s.arm.rect('f', 0, 7, 4, 9, 'n')
    s.leg.shade('skin', tone=1)
    for face in 'frbl':
        s.leg.rect(face, 0, 0, 4, 5, 'Z')
        s.leg.hline(face, 4, 0, 4, 'z')
    s.leg.rect('f', 0, 10, 4, 12, 'N')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'K').rect('f', 5, 3, 7, 4, 'K').hline('f', 6, 2, 6, 'J').rect('f', 0, 0, 8, 2, 'Q')
    k = s.kit
    k.at(-5.8, 5.4, 0, 3.6, 2.8, 5.6, 'C0392B')
    k.at(-6.4, 7.6, 0, 3.0, 2.4, 5.0, '8E2A22')
    k.at(5.8, -4.0, 2.4, 0.9, 20, 0.9, '8A6A44')
    for dx in (-1.6, 0, 1.6):
        k.at(5.8 + dx, 7.0, 2.4, 0.7, 4.0, 0.7, 'B4BCC6')
    k.at(5.8, 5.2, 2.4, 3.8, 0.7, 0.7, 'B4BCC6')
    k.at(-5.8, -1.6, 2.2, 3.4, 3.4, 3.4, 'B89A68')


places_colosseum.draw(c)
