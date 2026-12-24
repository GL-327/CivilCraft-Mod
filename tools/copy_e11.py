"""E11, The Terracotta Army. One small clay archer that held up the end of a shelf was copied until it filled the pits, each of him as
high as a house and painted as if the brush were still wet. The army takes four colours from him (red, green, purple and black) and the
country round it is one yellow, the yellow of the earth he was dug out of. He himself is drawn in archer.py."""

import math

import archer
import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e11')
c.world(sky=0xB2C4CC, fog=0xE4D8B0, clouds=0xF2EAD2, cloud_height=250, fog_start=170, fog_end=800, light=0x1A1610, particle='white_ash', chance=0.002)
c.biome('loess_plain', grass=0xB4A452, foliage=0xA09A48, water=0xA08C5C, sky=0xB2C4CC, fog=0xE6DAB2, temp=0.9)
c.biome('open_pits', grass=0xB4A452, foliage=0xA09A48, water=0x8E8468, sky=0xB6C4C6, fog=0xE8DAAE, particle='white_ash', chance=0.004, temp=0.9)
c.biome('spoil_gullies', grass=0xBEA658, foliage=0xA8984C, water=0xA08C5C, sky=0xBAC2BC, fog=0xE8D29A, temp=1.0)
c.biome('wet_clay', grass=0x8C9A4E, foliage=0x84924A, water=0x8A9088, sky=0xA8BCC8, fog=0xD6D6C0, temp=0.7)
c.biome('great_mound', grass=0x8EA04A, foliage=0x7C9040, water=0x8A9088, sky=0xB0C6CE, fog=0xDCDCB8, temp=0.7)

him = archer.archer()
c.shape(['ranks_archer', 'ranks_archer_head', 'ranks_bookend'], him.models(), {'ranks_archer': him.sheet})


def face(name, paint):
    """A block's face, painted a pixel at a time by paint(x, y, noise) with noise from 0 to 1 that runs on over the edge."""
    r = copykit.rng(name)
    soft, fine = copykit._field(r, 4), copykit._field(r, 8)
    im = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            im.putpixel((x, y), tuple(int(v) for v in paint(x, y, 0.55 * soft[y][x] + 0.3 * fine[y][x] + 0.15 * r.random())[:3]) + (255,))
    c.faces[name] = im
    c.icons[name] = copykit._cube_icon(im)


def of(colours, v):
    return rgb(colours[min(len(colours) - 1, max(0, int(v * len(colours))))])


LOESS = (0xAE8E54, 0xB8985C, 0xC1A265, 0xC9AB6E, 0xD1B47A)
RAMMED = (0x86663A, 0x937144, 0x9E7B4C, 0xA98656, 0xB39162)
SLIP = (0x767A78, 0x828684, 0x8D918E, 0x989C98, 0xA5A8A2)
FIRED = (0x6E655A, 0x7A7064, 0x867B6D, 0x928677, 0x9E9282)


def loess(x, y, n):
    # Wind laid it down, so it has no layers and no stones, only pinholes where roots were.
    return rgb(0xAC8C54) if (x * 7 + y * 11) % 83 == 5 else of(LOESS, 0.16 + n * 0.68)


def rammed(x, y, n):
    # Beaten down a hand at a time. Each course is dark at its foot, where the rammer stopped.
    course, row = divmod(y, 4)
    if row == 3:
        return of(RAMMED, n * 0.3)
    dent = ((x + course * 5) % 8 - 3.5) ** 2 / 12
    return of(RAMMED, 0.3 + n * 0.5 + (0.16 if row == 0 else 0) - (0.12 if dent < 0.3 and row == 1 else 0))


def slip(x, y, n):
    # Wet clay, smoothed over with the flat of a hand.
    sweep = math.sin((x + 2.4 * math.sin(y / 16 * math.tau)) / 16 * math.tau * 2)
    return of(SLIP, 0.42 + sweep * 0.2 + (n - 0.5) * 0.45)


def paving(x, y, n):
    # Bricks laid flat, two along and two across.
    bx, by = x // 8, y // 8
    along = (bx + by) % 2 == 0
    a, b = (x % 8, y % 8) if along else (y % 8, x % 8)
    if a == 7 or b % 4 == 3:
        return rgb(0x9C8960) if n > 0.45 else rgb(0x857353)
    which = (bx * 3 + by * 5 + b // 4) % 4
    return of(FIRED, 0.16 + 0.14 * which + n * 0.34 + (0.1 if b % 4 == 0 else 0))


def old_soil(x, y, n):
    # Somebody's field: crumbs, a root or two and a snail shell.
    if (x, y) in ((4, 5), (12, 11)):
        return rgb(0xD8C8A0)
    return rgb(0x5E3E28) if (x * 5 + y * 13) % 71 == 9 else of((0x7A4E30, 0x845636, 0x8E5F3C, 0x986844, 0xA2724C), 0.14 + n * 0.72)


def marl(x, y, n):
    seam = (y + int(1.6 * math.sin(x / 16 * math.tau))) % 8
    return of((0x9A8E74, 0xA59980, 0xAFA38A, 0xB9AD94, 0xC3B79E), 0.08 if seam == 5 else 0.3 + n * 0.5)


face('ranks_loess', loess)
face('ranks_old_soil', old_soil)
face('ranks_marl', marl)
face('ranks_rammed', rammed)
face('ranks_slip', slip)
face('ranks_paving', paving)

c.ore('ranks_loessite', 0xE8901E, 'eye', 'lump', 'disc', host='ranks_loess')
c.ore('ranks_rankstone', 0x4A5F86, 'bar', 'block', 'rod', host='ranks_marl')
c.ore('ranks_feltsilver', 0xE6EEF0, 'drop', 'twins', 'plate', host='ranks_marl')
c.ore('ranks_glazecopper', 0x2F9C78, 'shard', 'beads', 'ingot', host='ranks_marl')

c.icon('ranks_trigger', 0xCB8F3E, [
    '................',
    '.....11.........',
    '.....112........',
    '....1123..11....',
    '....1233..123...',
    '.11112332212311.',
    '.12222222222234.',
    '.12k2222k222k34.',
    '.12222222222234.',
    '..3k44444444k4..',
    '....k1234kk.....',
    '.....1234.......',
    '....1234........',
    '...1234.........',
    '...234..........',
    '................'], k=0x54340F)
c.icon('ranks_clay_chicken', 0xB98E64, [
    '................',
    '..........ww....',
    '.........wwwx...',
    '.....gg..wwx....',
    '...1Ggggxx......',
    '..11gGgghgh2....',
    '.1112Gggggh332..',
    '.12112ghggh2333.',
    '.122212ghh2k234.',
    '.1222212h22k334.',
    '.12k22212222334.',
    '.223k2222223344.',
    '..223322223344..',
    '...2233333444...',
    '.....344444.....',
    '................'], w=0xF6EEDC, x=0xC9B795, G=0xF2B45A, g=0xDC8E38, h=0xA85E24, k=0x6E4C30)
c.icon('ranks_millet_cake', 0xDDAE40, [
    '................',
    '................',
    '....1111111.....',
    '..1111a1111a2...',
    '.11a11111a11123.',
    '.1111a11111a123.',
    '.21a1111a111233.',
    '.32211a11122334.',
    '..333222233344..',
    '..kk33333344kk..',
    '..211kkkkkk1223.',
    '..2111a111a1233.',
    '..3221111122334.',
    '...33322223344..',
    '.....4444444....',
    '................'], a=0xFFF6C4, k=0x7A5418)

clay = c.mat('ce11_clay', 'clay', 0xC08A62)
plate = c.mat('ce11_plate', 'enamel', 0x3A3644)
red = c.mat('ce11_red', 'enamel', 0xC23A2E)
green = c.mat('ce11_green', 'enamel', 0x2B8A68)
purple = c.mat('ce11_purple', 'enamel', 0x7846A0)
hair = c.mat('ce11_hair', 'enamel', 0x232028)
bronze = c.mat('ce11_bronze', 'metal', 0xCB8F3E)
bright = c.mat('ce11_bright', 'metal', 0xF0CE84)
iron = c.mat('ce11_iron', 'metal', 0x8E939C)
lead = c.mat('ce11_lead', 'metal', 0x6C7484)
wood = c.mat('ce11_wood', 'wood', 0x8E6238)
cord = c.mat('ce11_cord', 'wrap', 0xC23A2E)
felt = c.mat('ce11_felt', 'cloth', 0x3F8A55)
nap = c.mat('ce11_nap', 'enamel', 0x459257)
pressed = c.mat('ce11_pressed', 'enamel', 0x2A6239)
underside = c.mat('ce11_underside', 'clay', 0xA4DCB0)
bristle = c.mat('ce11_bristle', 'cloth', 0xEFE4C6)
earth = c.mat('ce11_earth', 'rock', 0xC4A468)
stone = c.mat('ce11_stone', 'rock', 0x9A9282)
grain = c.mat('ce11_grain', 'wood', 0xE8BE4A)


@model('ranks_straight_sword', grip=(8, -1), motion='greatsword')
def straight_sword(m):
    """A bronze sword as straight as a ruler and marked like one down one edge, with a black grip bound in red cord, a small square guard, a round
    pommel and a red tassel."""
    haft(m, -7, 4.4, 1.9, hair, cord, [(-5.2, 3.0)])
    m.box(5.9, -8.6, 5.9, 10.1, -7, 10.1, bronze)
    m.box(6.7, -9.3, 6.7, 9.3, -8.6, 9.3, bright)
    m.rod(8, -14.6, -9.3, 1.3, cord)
    m.box(4.7, 4.4, 6.6, 11.3, 6, 9.4, bronze)
    m.box(5.9, 6, 6.9, 10.1, 7.2, 9.1, bright)
    m.slab(6.2, 7.2, 9.8, 28.4, 1.0, bronze)
    m.slab(7.5, 7.2, 8.5, 29.2, 1.6, bright)
    m.spike(8, 28.4, 8, 31.6, 3.4, bronze, depth=1.0, steps=4)
    for i in range(12):
        m.slab(6.1, 8.6 + i * 1.65, 7.4 if i % 4 == 0 else 6.9, 9.0 + i * 1.65, 1.3, hair)


@model('ranks_dagger_axe', grip=(8, 3), motion='polearm')
def dagger_axe(m):
    """A black pole bound in red cord with a bronze blade set across its end: a long beak on one side, a square tang with a hole in it on the other,
    a tongue down the pole tied on with cord and a spear point over it all."""
    m.rod(8, -13, 23.4, 1.6, hair)
    m.rod(8, -14, -12, 2.3, bronze)
    for y in (-3, 0, 3, 6):
        m.rod(8, y, y + 1.6, 2.1, cord)
    m.ribbon([(8.4, 20), (4, 20.3), (0, 19.6), (-4.4, 17.6)], 3.2, 0.9, 1.2, bronze, edge=bright, edge_width=0.6)
    m.slab(5.6, 12.2, 7.4, 19.4, 1.2, bronze)
    m.slab(5.2, 12.2, 5.7, 18, 1.0, bright)
    m.slab(8.8, 18.6, 13.2, 21.6, 1.2, bronze)
    m.box(11, 19.4, 7.2, 12, 20.8, 8.8, hair)
    for y in (13, 15.6, 18.2):
        m.box(6.8, y, 6.8, 9.2, y + 0.9, 9.2, cord)
    m.rod(8, 23.4, 25, 2.5, bronze)
    m.spike(8, 25, 8, 31.6, 2.6, bronze, depth=1.1, steps=5)
    m.cone(8, 8.6, 11.8, 2.1, 1.0, red, steps=3)


@model('ranks_rammer', grip=(8, 1), motion='hammer')
def rammer(m):
    """A post for beating earth into walls: a dowel through it for two people's hands, bronze bands, a squared stone foot and yellow earth caked on
    the end of it."""
    haft(m, -9, 14, 2.4, wood, cord, [(-6.6, 3.4)])
    m.box(1.2, 8, 7, 14.8, 9.9, 9, wood)
    for x in (0.4, 12.9):
        m.box(x, 7.6, 6.6, x + 2.7, 10.3, 9.4, cord)
    m.box(4.8, 13.6, 4.8, 11.2, 15.6, 11.2, bronze)
    m.box(3.4, 15.6, 3.4, 12.6, 23.4, 12.6, stone)
    m.box(3, 17, 3, 13, 18.4, 13, bronze)
    m.box(2.9, 22.2, 2.9, 13.1, 26.4, 13.1, earth)
    m.box(2.4, 23.6, 4.2, 3.2, 25.4, 8.4, earth)
    m.box(9, 20.6, 2.6, 12, 22.4, 3.5, earth)
    m.box(4.4, 26.4, 4.4, 11.4, 27.2, 11.4, earth)


@model('ranks_brush', grip=(8, 0), motion='staff')
def brush(m):
    """A painter's brush as tall as a person: a black pole with red rings, a bronze collar and pale bristles with red, green, purple and black in them,
    one behind the other up to the point."""
    m.rod(8, -14, 15, 1.6, hair)
    for y in (-12.4, -4.4, -2.6, 5, 6.8):
        m.rod(8, y, y + 0.9, 2.1, red)
    m.rod(8, -15.4, -14, 2.2, bronze)
    m.rod(8, 14.4, 18.4, 2.9, bronze)
    m.rod(8, 15.6, 16.6, 3.3, bright)
    m.cone(8, 18.4, 21, 1.7, 2.6, bristle, steps=3)
    m.cone(8, 21, 23.4, 2.6, 2.7, red, steps=2)
    m.cone(8, 23.4, 25.8, 2.7, 2.3, green, steps=2)
    m.cone(8, 25.8, 28.2, 2.3, 1.6, purple, steps=2)
    m.cone(8, 28.2, 31.9, 1.6, 0.3, hair, steps=4)
    m.box(9.2, 19.4, 7.2, 9.9, 22, 8, red)


bow('ranks_unheld_bow', hair, red, bronze, accent=green, length=38, style='recurve')
pickaxe('ranks_trench_pick', bronze, wood, cord, accent=bright, length=22, style='mattock')
hoe('ranks_millet_hoe', iron, wood, cord, accent=grain, length=24, style='hoe')


@model('ranks_beam_adze', grip=(8, 1))
def beam_adze(m):
    """A carpenter's adze: a bronze blade lashed across the end of a crooked handle with red cord and a row of notches cut into the wood."""
    haft(m, -5, 14.6, 1.8, wood, cord, [(-3.4, 1.8)])
    for i in range(5):
        m.box(6.8, 4 + i * 1.8, 6.9, 7.4, 4.6 + i * 1.8, 9.1, hair)
    m.box(4.4, 14, 6.4, 10.6, 17, 9.6, wood)
    m.box(1.4, 15.4, 4.4, 7.6, 17.2, 11.6, bronze)
    m.box(-0.8, 13.6, 4.0, 1.6, 16.6, 12, bronze)
    m.box(-1.6, 11, 3.8, -0.2, 14, 12.2, bright)
    for x in (4.8, 6.4):
        m.box(x, 13.6, 6, x + 0.9, 17.8, 10, cord)


@model('ranks_long_trowel', grip=(8, 1))
def long_trowel(m):
    """A bricklayer's pointing trowel on a spade's handle, a leaf of bronze with a bright edge on a cranked neck."""
    haft(m, -7, 13, 1.8, wood, cord, [(-5.4, 0)], cap=bronze)
    m.rod(8, 13, 14.6, 2.3, bronze)
    m.path([(8, 14.4), (8, 16), (8, 18.4)], 1.2, 1.2, bronze)
    m.slab(4.6, 17.4, 11.4, 19, 0.9, bronze)
    m.blade(19, 27.4, 7.4, 0.8, 0.9, bronze, steps=6, edge=bright)
    m.slab(7.6, 17.4, 8.4, 24, 1.3, bright)


@model('ranks_plumb_rod', grip=(8, -1), scale=0.75)
def plumb_rod(m):
    """A plain pole with a mason's line on it: the string runs straight down to a lead bob with a point, and a red knot marks how deep it is."""
    m.path([(8, -6), (8, 6), (8.5, 15), (9.8, 23), (11.8, 30)], 1.7, 1.7, wood, taper=0.5)
    m.rod(8, -4.6, 2, 2.2, cord).rod(8, -6.8, -5.6, 2.5, bronze)
    for y in (4, 11):
        m.rod(8.05, y, y + 0.9, 2.2, bronze)
    m.slab(11.7, 17.4, 12.0, 30, 0.3, 'white_wool')
    m.box(11.3, 22, 7.5, 12.4, 23, 8.5, red)
    m.rod(11.85, 16.2, 17.6, 1.5, bronze)
    m.cone(11.85, 11.6, 16.4, 0.3, 2.0, lead, steps=5)


@model('ranks_small_archer', kind='block')
def small_archer(m):
    """The kneeling archer the size of a thumb on his square of green felt: one knee up, his hands at his right side round a bow that is not there, his
    topknot over his right ear."""
    m.box(2.8, 0, 2.8, 13.2, 0.8, 13.2, felt)
    m.box(8.6, 0.8, 5, 11.8, 3, 12.2, purple)
    m.box(4.2, 0.8, 5.8, 7.4, 4.8, 9, purple)
    m.box(4.2, 0.8, 3.6, 7.2, 1.9, 6.4, hair)
    m.box(4.2, 3, 7, 11.8, 5.2, 12, red)
    m.box(4.6, 5, 7.2, 11.4, 9.9, 11.4, plate)
    for y in (5.6, 7.1, 8.6):
        for x in (5.4, 7, 8.6, 10.2):
            m.box(x, y, 6.95, x + 0.6, y + 0.6, 7.3, red)
    m.box(5.8, 9.5, 6.8, 10.2, 10.7, 11.2, purple)
    m.box(11.2, 6.2, 7.6, 13, 9.8, 10.2, green)
    m.box(11.2, 5.4, 4.6, 13, 7, 8.4, green)
    m.box(11.4, 5.6, 3.6, 12.8, 6.8, 4.8, clay)
    m.box(3, 6.4, 7.6, 4.8, 9.8, 10.2, green)
    m.box(3.2, 6.2, 4.8, 9.4, 7.8, 6.8, green)
    m.box(9.2, 6.3, 4.9, 10.6, 7.6, 6.6, clay)
    m.box(6, 10.4, 7, 10, 14.2, 10.8, clay)
    m.box(5.8, 13.4, 6.8, 10.2, 14.6, 11, hair)
    m.box(5.8, 10.8, 9.8, 10.2, 13.6, 11.1, hair)
    m.box(6.7, 12, 6.8, 7.4, 12.7, 7.1, hair)
    m.box(8.6, 12, 6.8, 9.3, 12.7, 7.1, hair)
    m.box(8.4, 14.2, 7.8, 10.6, 14.9, 10, red)
    m.box(8.5, 14.8, 7.9, 10.5, 16, 9.9, hair)


@model('ranks_red_cord', kind='block')
def red_cord(m):
    """A length of red cord tied in a bad knot: two loops that do not match, one tail with a bronze tip and one that has frayed."""
    m.ring(4.9, 10, 2.9, 1.5, 1.5, cord, segs=10)
    m.ring(11.2, 9.2, 2.4, 1.5, 1.5, cord, segs=10)
    m.box(6.3, 7.2, 6.4, 9.7, 10.4, 9.6, red)
    m.path([(7.2, 7.6), (5.8, 4.8), (4.6, 2)], 1.6, 1.6, cord)
    m.path([(8.8, 7.6), (9.8, 5.4), (11.6, 3)], 1.6, 1.6, cord)
    m.box(3.5, 0.2, 7, 5.5, 2.6, 9, bronze)
    m.box(10.8, 1.2, 7.1, 11.5, 3, 7.9, red)
    m.box(11.9, 1, 7.9, 12.6, 3, 8.7, red)
    m.box(12.6, 2, 7.2, 13.3, 3.4, 8, red)


@model('ranks_felt_square', kind='block')
def felt_square(m):
    """A square of green felt cut with pinking shears. It is pressed flat in the middle where one of them knelt on it, and a bottom corner has come
    unstuck and turned up, so the pale side shows."""
    m.box(2, 6, 7.5, 14, 14, 8.5, nap)
    m.box(6, 2, 7.5, 14, 6, 8.5, nap)
    m.box(3.2, 4.6, 7.5, 6, 6, 8.5, nap)
    m.box(4.6, 3.2, 7.5, 6, 4.6, 8.5, nap)
    for k in range(6):
        at = 2.5 + 2 * k
        m.box(at, 14, 7.6, at + 1, 14.7, 8.4, nap)
        m.box(14, at, 7.6, 14.7, at + 1, 8.4, nap)
        if k > 1:
            m.box(1.3, at, 7.6, 2, at + 1, 8.4, nap)
            m.box(at, 1.3, 7.6, at + 1, 2, 8.4, nap)
    for z in (7.3, 8.5):
        m.box(5, 7.6, z, 5.8, 12, z + 0.2, pressed)
        m.box(10.6, 7.6, z, 11.4, 12, z + 0.2, pressed)
        m.box(5, 12, z, 11.4, 12.8, z + 0.2, pressed)
        m.box(5, 6.8, z, 11.4, 7.6, z + 0.2, pressed)
    m.box(2.4, 4.8, 6.3, 6.2, 6.2, 7.5, underside)
    m.box(3.8, 3.4, 6, 6.2, 4.8, 7.5, underside)
    m.box(5.1, 2.2, 5.7, 6.2, 3.4, 7.5, underside)


@model('ranks_laced_helmet', kind='worn', gui=ICON_VIEW)
def topknot_cap(m):
    """The archer's own hair as a cap of clay: a red band with a bronze clasp round it, combed back in black and wound up into a knot over the right
    ear with a pin through it."""
    m.box(0.9, 7.6, 0.9, 15.1, 13.8, 15.1, hair)
    m.box(2.2, 13.8, 2.2, 13.8, 15.2, 13.8, hair)
    m.box(0.5, 6.4, 0.5, 15.5, 8.4, 15.5, red)
    m.box(6.4, 5.9, 0, 9.6, 8.9, 0.9, bronze)
    for x in (3.4, 6, 9, 11.6):
        m.box(x, 8.4, 0.6, x + 0.8, 14, 1.2, plate)
    m.box(8.8, 14.6, 5.4, 14.6, 16.2, 11.2, red)
    m.box(9.3, 16.2, 5.9, 14.1, 20.4, 10.7, hair)
    m.box(6.8, 17.6, 7.7, 16.6, 18.6, 8.9, bronze)
    m.box(4.6, 1.4, 14.6, 11.4, 6.6, 15.9, hair)
    m.box(1, 0.8, 5, 2, 6.4, 6.4, cord)
    m.box(14, 0.8, 5, 15, 6.4, 6.4, cord)


@model('ranks_laced_chestplate', kind='worn', gui=ICON_VIEW)
def laced_coat(m):
    """A coat of small black plates, each tied to the next with red cord, with green sleeves, a purple scarf and a flat slab of bare clay down the
    back."""
    m.box(3.6, 1.6, 5.4, 12.4, 13.4, 10.8, hair)
    for r in range(5):
        for k in range(4):
            x, y = 3.3 + k * 2.4, 1.6 + r * 2.35
            m.box(x, y, 4.4 + r * 0.12, x + 2.2, y + 2.15, 5.6, plate)
            m.box(x + 0.75, y + 1.1, 4.1 + r * 0.12, x + 1.45, y + 1.8, 4.6 + r * 0.12, red)
    for x0, x1 in ((0.2, 3.8), (12.2, 15.8)):
        m.box(x0 + 0.4, 5.4, 5.6, x1 - 0.4, 9.4, 10.6, green)
        m.box(x0 + 0.2, 8.4, 5, x1 - 0.2, 11, 11.2, plate)
        m.box(x0, 10.8, 4.8, x1, 13.8, 11.4, plate)
        for y in (9.2, 11.8):
            m.box((x0 + x1) / 2 - 0.4, y, 4.5, (x0 + x1) / 2 + 0.4, y + 0.8, 5.1, red)
    m.box(4.8, 12.8, 4.6, 11.2, 15, 11, purple)
    m.box(6.6, 10.6, 3.9, 9.4, 13.4, 4.7, purple)
    m.box(2.4, 0, 11, 13.6, 15.6, 12.8, clay)


@model('ranks_laced_leggings', kind='worn', gui=ICON_VIEW)
def laced_skirt(m):
    """A short skirt of plates over a red hem with purple trousers under it and a bronze hook at the belt."""
    m.box(2.8, 12.2, 4.8, 13.2, 14.2, 11.2, red)
    m.box(6.8, 11.8, 4.2, 9.2, 14.6, 5, bronze)
    m.box(2.4, 6.4, 4.4, 13.6, 7.9, 11.6, red)
    for r in range(2):
        for k in range(4):
            x, y = 2.6 + k * 2.75, 7.8 + r * 2.2
            m.box(x, y, 4.2, x + 2.5, y + 2.05, 11.8, plate)
            m.box(x + 0.9, y + 1, 3.95, x + 1.6, y + 1.6, 4.3, red)
    for x0, x1 in ((3.4, 7.4), (8.6, 12.6)):
        m.box(x0, 1, 5.8, x1, 6.4, 10.2, purple)
        m.box(x0 - 0.2, 1, 5.6, x1 + 0.2, 2.2, 10.4, green)


@model('ranks_laced_boots', kind='worn', gui=ICON_VIEW)
def felt_soles(m):
    """Square toed shoes tied with red ribbon, each on its own square of green felt."""
    for x0, x1 in ((1.8, 7), (9, 14.2)):
        m.box(x0 - 0.9, 0, 1.2, x1 + 0.9, 1.4, 13.4, felt)
        m.box(x0, 1.4, 2.2, x1, 5, 12.4, hair)
        m.box(x0, 5, 7, x1, 10.4, 12.4, purple)
        m.box(x0 - 0.3, 9.4, 6.7, x1 + 0.3, 11, 12.7, green)
        m.box(x0 - 0.2, 5, 4.4, x1 + 0.2, 6, 12.6, red)
        m.box((x0 + x1) / 2 - 1.3, 4.8, 3.2, (x0 + x1) / 2 + 1.3, 6.2, 4.6, red)


@armor('ranks_laced')
def laced(s):
    """Black plates tied with red cord, course over course, over green sleeves and purple trousers, a scarf at the neck, hair of clay combed back under
    a red band, bare clay down the back like the back of a bookend and green felt under the feet."""
    s.ramp('plate', ['6A6478', '484454', '302C38', '18161E'], 'PpQq')
    s.ramp('cord', ['F07A62', 'DA4638', 'B42A28', '7A1A1C'], 'RrSs')
    s.ramp('green', ['5ABB98', '32997A', '23795A', '17543E'], 'GgHh')
    s.ramp('purple', ['A878CA', '8650AC', '66368A', '46225E'], 'VvUu')
    s.ramp('clay', ['DCA882', 'C08A62', '9A6848', '6E4630'], 'CcDd')
    s.ramp('hair', ['46414F', '2E2A35', '1D1A22', '100E14'], 'KkJj')
    s.ramp('felt', ['6CC084', '48995E', '347446', '20502E'], 'FfEe')
    s.ramp('pin', ['FFE7A0', 'E8B84E', 'B07C28'], 'YyO')
    s.dot('B', 'E8B84E')
    # The knot, tied with cord over the right ear, and the pin through it.
    s.crest = [('cord', 9.2, 15.7, 5.0, 14.8, 17.5, 10.6), ('hair', 9.7, 17.5, 5.5, 14.3, 21.4, 10.1), ('hair', 10.5, 21.4, 6.3, 13.5, 22.8, 9.3),
               ('pin', 7.3, 18.6, 7.2, 16.9, 19.7, 8.4)]
    h = s.head
    h.map('f', ['KkJkKkJk', 'kJkKkJkK', 'SrRBBRrS', '........', '........', '........', '........', '........'])
    h.map('r', ['KkJkKkJk', 'kKkJkKkJ', 'sSrRrRrS', 'kJkJ....', 'KkJk....', 'kKkJ....', 'JkK.....', 'jJ......'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['KkJkKkJk', 'kKkJkKkJ', 'sSrRRrSs', 'kJkKkJkJ', 'KkJkKkJk', 'kKrRRrkJ', 'JkKkJkKJ', '.jJkKJj.'])
    h.map('t', ['KkJkKkJk', 'kKkJkKkJ', 'KkJkkKkJ', 'kKkJjkKk', 'KkJkJjkJ', 'kKkJkJjk', 'KkJkKkJj', 'jJjJjJjJ'])
    b = s.body
    b.shade('plate')
    courses = ['PpPpPpPp', 'pSpSpSpS', 'QqQqQqQq', 'pPpPpPpP', 'SpSpSpSp', 'qQqQqQqQ'] * 2
    b.map('f', ['UVvVvVvU', 'pUVvvVUS', 'QqUvvUqQ'] + courses[3:])
    b.map('b', courses)
    for face in 'rl':
        b.map(face, [row[:4] for row in courses])
    b.map('t', ['PpPpPpPp', 'VvUvvUvV', 'VvUvvUvV', 'PpPpPpPp'])
    a = s.arm
    a.shade('green')
    for face in 'frbl':
        a.map(face, ['PpPp', 'pSpS', 'QqQq', 'pPpP', 'SpSp', 'qQqQ', 'rRrR', 'GgHg', 'gGgH', 'GgHg', 'HgGg', 'rRrR'])
    a.map('t', ['PpPp', 'pSpS', 'pSpS', 'PpPp'])
    w = s.waist
    w.shade('plate')
    for face in 'fb':
        w.map(face, ['sSrBBrSs', 'PpPpPpPp', 'pSpSpSpS', 'QqQqQqQq', 'pPpPpPpP', 'SpSpSpSp'], y=6)
    for face in 'rl':
        w.map(face, ['sSrS', 'PpPp', 'pSpS', 'QqQq', 'pPpP', 'SpSp'], y=6)
    g = s.leg
    g.shade('purple')
    for face in 'frbl':
        g.map(face, ['PpPp', 'pSpS', 'QqQq', 'RrRr', 'sSsS', 'VvUv', 'vVvU', 'VvUv', 'UvVv', 'uUuU', 'uUuU', 'uUuU'])
    f = s.foot
    f.shade('hair')
    for face in 'frbl':
        f.map(face, ['GgHg', 'VvUv', 'RrRr', 'KkJk', 'jJjJ', 'FfFf'], y=6)
    f.map('u', ['FfFf', 'fEfE', 'EfEf', 'eEeE'])
    wings(s, 'clay', shape='cape', lining='clay', edge='clay')
    fw = s.wing
    for y in range(20):
        for x in range(10):
            fw.put('b', x, y, 'C' if x in (0, 9) or y in (0, 1) else 'D' if y == 19 else 'c' if (x * 3 + y * 5) % 11 else 'C')
    # The game hangs both halves of a cape by the shoulders and lets them swing apart. Cut along that lean the outer edges fall straight, and
    # the two together are one slab from the neck to the knees.
    for y in range(20):
        for x in range(round(y * 0.268)):
            fw.put('b', x, y, None)
            fw.put('f', 9 - x, y, None)
        if y > 1:
            for x in range(2):
                fw.put('l', x, y, None)
    fw.clear('u', 5, 0, 10, 2)
    # Somebody pressed a thumb in it before it was fired, and wrote a number.
    for x, y in ((6, 14), (7, 14), (6, 15), (7, 15)):
        fw.put('b', x, y, 'D')
    for x, y in ((6, 4), (6, 5), (6, 6), (7, 4), (8, 4)):
        fw.put('b', x, y, 'd')


@humanoid('ranks_unfired')
def unfired_look(s):
    """A man in wet grey clay who was never finished: the marks of the fingers that pushed him into shape run round him, his face is two thumb holes
    and a line, and his hands have run."""
    s.ramp('slip', ['C4C8C2', 'A2A8A2', '7E8580', '5A605C'], 'WwXx')
    s.ramp('wet', ['8E9A98', '6A7674', '4C5654', '343C3A'], 'AaNn')
    s.cover('slip')
    for face in 'frbl':
        for y in (2, 5, 8, 11):
            s.body.hline(face, y, 0, 8 if face in 'fb' else 4, 'X')
        for y in (3, 7):
            s.arm.hline(face, y, 0, 4, 'X')
        s.arm.rect(face, 0, 9, 4, 12, 'a')
        s.arm.hline(face, 11, 0, 4, 'N')
        for y in (4, 9):
            s.leg.hline(face, y, 0, 4, 'X')
        s.leg.rect(face, 0, 10, 4, 12, 'a')
    s.body.rect('f', 2, 3, 3, 5, 'x').rect('f', 5, 6, 7, 7, 'x')
    s.head.shade('slip')
    s.head.rect('f', 1, 3, 3, 5, 'x').rect('f', 5, 3, 7, 5, 'x').hline('f', 6, 3, 6, 'x')
    s.head.hline('f', 1, 0, 8, 'X').hline('f', 7, 1, 7, 'a')
    k = s.kit
    k.at(-2.2, 5.0, -0.6, 3.4, 2.2, 3.4, 'A2A8A2')
    k.at(-2.4, 6.6, -0.6, 2.4, 1.6, 2.4, 'C4C8C2')
    k.at(2.6, -4.6, 3.4, 1.4, 2.2, 1.2, '7E8580')
    k.at(4.3, 1.6, 0.4, 0.8, 2.4, 2.0, '7E8580')


@humanoid('ranks_risen')
def risen_look(s):
    """The kneeling archer on his feet: black plates tied with red cord, a red scarf, green sleeves and purple trousers, painted skin with a neat
    moustache and his hair wound up over his right ear."""
    s.ramp('plate', ['6A6478', '484454', '302C38', '18161E'], 'PpQq')
    s.ramp('red', ['EE6E56', 'D8443A', 'B9292A', '7E1A1C'], 'RrSs')
    s.ramp('green', ['5ABB98', '32997A', '23795A', '17543E'], 'GgHh')
    s.ramp('purple', ['A878CA', '8650AC', '66368A', '46225E'], 'VvUu')
    s.ramp('skin', ['F0C0A0', 'E0A680', 'B87A5C'], 'WwX')
    s.ramp('hair', ['3A3644', '26232C', '17151B'], 'KkJ')
    s.cover('plate')
    courses = ['PpPpPpPp', 'pSpSpSpS', 'QqQqQqQq', 'pPpPpPpP', 'SpSpSpSp', 'qQqQqQqQ']
    s.body.map('f', ['sRrRRrRs', 'SsRrrRsS', 'QqsRRsqQ'] + courses[3:] + courses[:4] + ['rRrRrRrR', 'GgGgGgGg'])
    s.body.map('b', courses + courses[:4] + ['rRrRrRrR', 'GgGgGgGg'])
    for face in 'rl':
        s.body.map(face, [row[:4] for row in courses + courses[:4]] + ['rRrR', 'GgGg'])
    for face in 'frbl':
        s.arm.map(face, ['PpPp', 'pSpS', 'QqQq', 'GgHg', 'gGgH', 'GgHg', 'gHgG', 'GgHg', 'rRrR', 'WwWw', 'wWwW', 'XwXw'])
        s.leg.map(face, ['GgGg', 'HgHg', 'rRrR', 'VvUv', 'vVvU', 'VvUv', 'UvVv', 'uUuU', 'rRrR', 'KkKk', 'kJkJ', 'JJJJ'])
    s.head.shade('skin')
    s.head.map('f', ['KkJkKkJk', 'kWwWwWwk', 'wWwWWwWw', 'WJJwwJJW', 'WwJwwJwW', 'wwwWWwww', 'wJJXXJJw', 'XwwJJwwX'])
    for face in 'rl':
        s.head.map(face, ['KkJkKkJk', 'kKkJkKkJ', 'KkJkKkJk', 'kKkwWwkK', 'KkwWwwKk', 'kKwwwwkJ', 'JkXwwXkJ', 'JXXXXXXJ'])
    s.head.map('b', ['KkJkKkJk', 'kKkJkKkJ', 'KkJkKkJk', 'kKrRRrkJ', 'KkJkKkJk', 'kKkJkKkJ', 'JkJkJkJk', 'XJXJXJXJ'])
    s.head.map('t', ['KkJkKkJk', 'kKkJkKkJ', 'KkJkKkJk', 'kKkJkKkJ', 'KkJkKkJk', 'kKkJkKkJ', 'KkJkKkJk', 'JJJJJJJJ'])
    k = s.kit
    k.at(-2.2, 4.8, -0.6, 4.0, 1.2, 4.0, 'D8443A')
    k.at(-2.2, 6.6, -0.6, 3.2, 3.0, 3.2, '26232C')
    k.at(-2.2, 6.4, -0.6, 6.0, 0.7, 0.7, 'D8A94C')


@humanoid('ranks_mender')
def mender_look(s):
    """A repairer who has been repaired: bare fired clay with gold run into every crack of him, a blue apron with its tools in a row, a pot of glue
    on a strap and a brush behind his ear."""
    s.ramp('clay', ['DCA882', 'C08A62', '9A6848', '6E4630'], 'CcDd')
    s.ramp('gold', ['FFF0B0', 'F6C84A', 'C8922A'], 'YyO')
    s.ramp('apron', ['5E7CA8', '3E5A86', '2A4064', '1A2A46'], 'AaNn')
    s.cover('clay')
    s.body.rect('f', 1, 2, 7, 12, 'a').hline('f', 2, 1, 7, 'A').vline('f', 1, 3, 12, 'N').vline('f', 6, 3, 12, 'N').hline('f', 7, 1, 7, 'n')
    for x, ref in ((2, 'Y'), (3, 'D'), (4, 'y'), (5, 'C')):
        s.body.vline('f', x, 6, 9, ref)
    s.body.hline('b', 3, 0, 8, 'N').hline('b', 9, 0, 8, 'N')
    for face, spots in (('b', ((1, 0), (1, 1), (2, 2), (3, 4), (3, 5), (4, 6), (5, 7), (5, 8), (6, 10), (7, 11))), ('f', ((0, 1), (0, 2), (7, 4), (7, 5)))):
        for x, y in spots:
            s.body.put(face, x, y, 'y')
    for face in 'frbl':
        for x, y in ((0, 2), (1, 3), (1, 4), (2, 5), (3, 6), (3, 7)):
            s.arm.put(face, x, y, 'y')
        for x, y in ((3, 3), (2, 4), (2, 5), (1, 6), (0, 7), (0, 8)):
            s.leg.put(face, x, y, 'y')
        s.leg.rect(face, 0, 0, 4, 2, 'A' if face == 'f' else 'c').rect(face, 0, 10, 4, 12, 'd')
        s.arm.hline(face, 9, 0, 4, 'O')
    s.head.shade('clay')
    s.head.rect('f', 1, 3, 3, 4, 'd').rect('f', 5, 3, 7, 4, 'd').put('f', 2, 3, 'Y').put('f', 5, 3, 'Y').hline('f', 6, 2, 6, 'd')
    for x, y in ((4, 0), (4, 1), (3, 2), (4, 3), (4, 4), (5, 5), (6, 6), (7, 7)):
        s.head.put('f', x, y, 'y')
    for face in 'rlbt':
        for x, y in ((1, 1), (2, 2), (3, 2), (4, 3), (5, 5), (6, 6)):
            s.head.put(face, x, y, 'y')
    k = s.kit
    k.at(-4.5, 1.6, 0.6, 0.7, 0.7, 7.0, '8E6238')
    k.at(-4.5, 1.6, 4.8, 1.0, 1.0, 2.0, 'EFE4C6')
    k.at(0, 4.4, 0, 8.8, 1.0, 8.8, '3E5A86')
    k.at(4.8, -4.8, 3.0, 2.6, 2.6, 2.6, '6E4630')
    k.at(4.8, -3.4, 3.0, 2.0, 0.4, 2.0, 'F6C84A', glow=True)


@wolf('ranks_kiln_dog')
def kiln_dog(s):
    """A dog of fired clay that still has the kiln in it: red clay with the light coming through its cracks, green glaze that ran down its back and
    set in drops, a black nose from the smoke."""
    s.ramp('clay', ['E8A070', 'C8744A', '9C5230', '6A341C'], 'PpQq')
    s.ramp('heat', ['FFF0A8', 'FFB43C', 'E8641C'], 'WFE')
    s.ramp('glaze', ['8EE0B8', '46AE86', '2A7C5E'], 'GgH')
    s.cover('clay')
    for y in (2, 5, 8):
        for face in 'rl':
            s.body.hline(face, y, 1, 5, 'E').put(face, 2 + y % 3, y, 'F')
    s.body.rect('b', 0, 0, 6, 9, 'g').vline('b', 1, 0, 9, 'G').vline('b', 4, 2, 7, 'H')
    for face in 'rl':
        s.body.vline(face, 0, 0, 9, 'g')
        for y in (1, 4, 7):
            s.body.put(face, 1, y, 'H')
    s.mane.shade('clay', 1)
    s.mane.rect('b', 0, 0, 8, 6, 'g').hline('b', 3, 1, 6, 'G')
    s.head.rect('f', 0, 0, 6, 1, 'g').rect('f', 2, 1, 4, 2, 'g')
    s.head.rect('f', 1, 2, 2, 3, 'F').rect('f', 4, 2, 5, 3, 'F').vline('f', 3, 3, 5, 'E')
    s.nose.shade('clay', 2)
    s.nose.rect('f', 0, 0, 3, 1, 'q')
    for face in 'rlfb':
        s.leg.put(face, 1, 3, 'E')
        s.leg.rect(face, 0, 6, 2, 8, 'q')
    s.tail.shade('clay', rows=(4, 8))
    s.ear.shade('glaze', 1)


import places_ranks  # noqa: E402

places_ranks.draw(c)
