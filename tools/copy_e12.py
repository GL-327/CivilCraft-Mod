"""E12, The Crossing. An inn sign with an elephant on it hung in a lane that was on fire, and the void made the road he is on: a wall of rock and
snow with a column of him going up it. The rock is cold and blue, the snow has five kinds of white in it and everything the painter touched is
warmer than anything that grew there: brick red, gold leaf, brown board and a grey with a good deal of pink in it."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e12')
c.world(sky=0x3E7FCB, fog=0xCFE1F0, clouds=0xFFFFFF, cloud_height=138, fog_start=170, fog_end=800, light=0x12161E, particle='snowflake', chance=0.0008)
c.biome('frozen_lake', grass=0x8FA48C, foliage=0x5F7F62, water=0x2C4E78, sky=0x4486D0, fog=0xD4E4F1, particle='white_ash', chance=0.001, temp=-0.5)
c.biome('the_wall', grass=0x8FA48C, foliage=0x5F7F62, water=0x2C4E78, sky=0x3A7AC8, fog=0xCBDFF0, particle='snowflake', chance=0.0016, temp=-0.6)
c.biome('high_snows', grass=0x9AAA98, foliage=0x6A8668, water=0x2C4E78, sky=0x2C68BC, fog=0xD8E8F5, particle='white_ash', chance=0.003, temp=-0.7)
c.biome('valley_ice', grass=0x8FA48C, foliage=0x5F7F62, water=0x2A5C96, sky=0x4083CE, fog=0xC4DCF0, particle='white_ash', chance=0.0016, temp=-0.7)
c.biome('snow_woods', grass=0x86A07E, foliage=0x4F7352, water=0x2C4E78, sky=0x4486D0, fog=0xD4E4F1, particle='white_ash', chance=0.0012, temp=-0.3)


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


GRANITE = (0x525864, 0x656C78, 0x767D89, 0x868D98, 0x989EA8, 0xAEB3BB)
SLATE = (0x2F3440, 0x3B4250, 0x475061, 0x535D6F, 0x616C7E)
GNEISS = (0x63574F, 0x7A6B60, 0x8F7E71, 0xA39184, 0xB5A497, 0xC4B2A8)
SNOW = (0xC4D6EA, 0xD5E3F1, 0xE3EDF7, 0xEFF5FB, 0xFAFDFF)
TROD = (0xA9B4C0, 0xBCC7D2, 0xCDD6E0, 0xDCE4EC, 0xEAF0F5)
BLUE = (0x1E4470, 0x28568C, 0x3268A2, 0x3F7AB4)
BARE = (0x5A3B20, 0x734D2A, 0x8C6135, 0xA37642)


def granite(x, y, n):
    # Crystals the size of a finger nail: white feldspar, grey quartz and black flakes that glint.
    speck = (x * 7 + y * 13 + (x * y) % 5) % 23
    if speck in (3, 14) and n > 0.42:
        return of(GRANITE, 0.92)
    if speck == 9 or speck == 17 and n < 0.6:
        return of(GRANITE, 0.05)
    crack = abs((x * 0.5 - y + 9 + 1.6 * math.sin(y / 16 * math.tau)) % 16 - 8)
    return of(GRANITE, 0.28 + n * 0.5 - (0.22 if crack < 0.5 else 0) + (0.10 if 0.5 <= crack < 1.2 else 0))


def slate(x, y, n):
    # It splits along one slant and no other.
    leaf = (x + y * 2 + int(n * 2)) % 6
    return of(SLATE, 0.30 + n * 0.42 - (0.24 if leaf == 0 else 0) + (0.16 if leaf == 1 else 0))


def gneiss(x, y, n):
    # Bands that were level once and have been folded since.
    bend = y + 2.2 * math.sin((x + 2) / 16 * math.tau) + 0.8 * math.sin(x / 8 * math.tau)
    band = (0.30, 0.62, 0.78, 0.48, 0.20, 0.55, 0.70, 0.40)[int(bend // 2) % 8]
    return of(GNEISS, band * 0.75 + n * 0.34)


def rime(x, y, n):
    # Feathers of frost, all of them growing into the wind.
    feather = (x * 2 - y + 3 * math.sin(y / 16 * math.tau * 2)) % 8
    if n * 1.2 + (0.35 if feather < 3 else -0.15) > 0.52:
        return of(SNOW, 0.35 + n * 0.5 + (0.2 if feather < 1 else 0))
    return granite(x, y, n)


def firn(x, y, n):
    # Last year's snow and the year before's, with a line where each summer was.
    year = (y + int(1.3 * math.sin((x + 5) / 16 * math.tau))) % 8
    return of(SNOW, 0.36 + n * 0.5 - (0.30 if year == 0 else 0) + (0.12 if year == 1 else 0))


def trod(x, y, n):
    # Walked on by a great many people and by something else.
    print_ = math.hypot((x - 5) / 2.6, (y - 5) / 3.6) < 1 or math.hypot((x - 12) / 2.2, (y - 12) / 3.0) < 1
    grit = (x * 5 + y * 11) % 31 == 4
    return rgb(0x8C8072) if grit else of(TROD, 0.44 + n * 0.46 - (0.24 if print_ else 0))


def board(x, y, n):
    # What an inn sign is painted on: sky blue over white ground over wood, and the heat has been at all three.
    lift = n + 0.22 * math.sin((x * 1.7 + y) * 0.9)
    plank = y % 8
    if lift > 0.80:
        return of(BARE, 0.3 + n * 0.5)
    if lift > 0.72:
        return rgb(0xEFE6D2)
    return of(BLUE, 0.2 + n * 0.8 - (0.4 if plank == 7 else 0) + (0.12 if plank == 0 else 0))


face('crossing_granite', granite)
face('crossing_slate', slate)
face('crossing_gneiss', gneiss)
face('crossing_rime', rime)
face('crossing_firn', firn)
face('crossing_trod', trod)
face('crossing_board', board)

# what is dug up, eaten and left behind

c.ore('crossing_blister_tin', 0xC9CDD6, 'eye', 'beads', 'plate', host='crossing_granite')
c.ore('crossing_cliffcopper', 0xE0763A, 'vein', 'flakes', 'rod', host='crossing_slate')
c.ore('crossing_highpass_silver', 0x79B8EC, 'star', 'crust', 'ingot', host='crossing_granite')
c.ore('crossing_tuskstone', 0xF3E3BE, 'hook', 'shards', 'shard', host='crossing_rime')

c.icon('crossing_bell_tongue', 0xB9803C, [
    '................',
    '..........kkk...',
    '.........k1w2k..',
    '.........k2.3k..',
    '.........kk3k...',
    '........k12k....',
    '.......k12k.....',
    '......k12k......',
    '.....k12k.......',
    '....k12k........',
    '...k122kk.......',
    '..k1w2233k......',
    '..k122233k......',
    '..k222334k......',
    '...k3344k.......',
    '....kkkk........'], k=0x4E2E10, w=0xFFF0C4)
c.icon('crossing_howdah_pie', 0xD79A4E, [
    '................',
    '................',
    '................',
    '................',
    '................',
    '....kkkkkkkk....',
    '..kk11w11w11kk..',
    '.k11211r1211112k',
    '.k1121rRr12122k.',
    'k122122r1221223k',
    'k22222222222333k',
    '.kk3333333333kk.',
    '..kp4p4p4p4pk...',
    '...k4p4p4p4k....',
    '....kkkkkkk.....',
    '................'], k=0x5E3416, w=0xFBE3AE, r=0x8E2C24, R=0xD25A3C, p=0xA8703A)
c.icon('crossing_hot_tankard', 0xB98A5A, [
    '................',
    '................',
    '....fF..........',
    '...fFFfFf.......',
    '...fFFfFFf......',
    '..fFFFFFFFf.....',
    '..kfFfFffFk.....',
    '..k1i2i2i3kkkk..',
    '..kiiiiiiik33k..',
    '..k1i2i2i3k.k3k.',
    '..k1i2i2i3k.k3k.',
    '..k1i2i2i3k.k3k.',
    '..kiiiiiiik33k..',
    '..k1i2i2i3kkk...',
    '..k1i2i2i4k.....',
    '...kkkkkkk......'], k=0x4A2E18, i=0x8C97A6, f=0xF0DDA8, F=0xFFF6DC)

ivory = c.mat('ce12_ivory', 'clay', 0xF1E6CC)
old = c.mat('ce12_old', 'clay', 0xD3BC90)
hide = c.mat('ce12_hide', 'leather', 0x978892)
dark = c.mat('ce12_dark', 'leather', 0x5E525C)
pink = c.mat('ce12_pink', 'enamel', 0xD9A3A0)
gold = c.mat('ce12_gold', 'metal', 0xE8B84C)
bronze = c.mat('ce12_bronze', 'metal', 0xC48A44)
bright = c.mat('ce12_bright', 'metal', 0xF6DC9C)
iron = c.mat('ce12_iron', 'metal', 0x7E8A9A)
steel = c.mat('ce12_steel', 'metal', 0xC6D2DE)
wood = c.mat('ce12_wood', 'wood', 0x9A6C3E)
beam = c.mat('ce12_beam', 'wood', 0x5C3E26)
cord = c.mat('ce12_cord', 'wrap', 0x8A5E3C)
red = c.mat('ce12_red', 'cloth', 0xB8322A)
blue = c.mat('ce12_blue', 'enamel', 0x2F66A4)
grey = c.mat('ce12_grey', 'enamel', 0x9A8A92)
white = c.mat('ce12_white', 'enamel', 0xEFE6D2)
tower = c.mat('ce12_tower', 'rock', 0xBDB4A6)
snow = c.mat('ce12_snow', 'clay', 0xF2F7FC)
straw = c.mat('ce12_straw', 'cloth', 0xE2C25E)
black = c.mat('ce12_black', 'enamel', 0x26242C)


@model('crossing_tower_bell', grip=(8, 0), motion='hammer')
def tower_bell(m):
    """A bronze bell as big as a head that hangs from the crook of an iron bound pole, like a lantern. A bright band goes round its rim and its tongue
    hangs a little lower than that."""
    haft(m, -10, 20, 1.9, beam, cord, [(-7, 1.4)], cap=iron)
    m.rod(8, 7, 8.2, 2.7, iron).rod(8, 18.4, 20.4, 2.8, iron)
    m.path([(8, 19.6), (7.6, 24.6), (8.8, 28.8), (12, 31), (15.2, 30.2), (16.8, 27.4)], 2.0, 2.2, iron, taper=0.8)
    m.path([(8.2, 21), (10.4, 23.6), (11.6, 27.4)], 1.0, 1.0, bronze, taper=0.8)
    m.ring(16.8, 25.8, 1.2, 0.7, 1.0, iron, segs=6)
    m.rod(16.8, 23.6, 25.2, 2.6, bronze)
    m.cone(16.8, 21.4, 23.8, 3.4, 1.8, bronze, steps=2)
    m.cone(16.8, 15.4, 21.4, 4.1, 3.4, bronze, steps=3)
    m.rod(16.8, 19.8, 20.6, 7.7, bright)
    m.cone(16.8, 12.8, 15.4, 5.6, 4.1, bronze, steps=3)
    m.rod(16.8, 11.7, 12.9, 11.8, bright)
    m.rod(16.8, 9.2, 12.4, 1.0, iron)
    m.rod(16.8, 8.4, 10.4, 2.4, iron)


@model('crossing_long_tusk', grip=(8, -3), motion='greatsword')
def long_tusk(m):
    """One long tusk, thick as an arm where it was and thin as a finger at its end, and it turns up. The grip is bound in grey hide, and two bands
    of gold hold a crack together."""
    m.rod(8, -11, -9.6, 3.4, gold)
    m.rod(8, -9.6, 1.6, 2.2, dark)
    for y in (-8.6, -6.4, -4.2, -2.0):
        m.rod(8, y, y + 1.1, 2.8, hide)
    m.box(4.6, 1.2, 5.6, 11.6, 3.0, 10.4, gold)
    m.box(3.4, 1.6, 6.8, 4.8, 4.2, 9.2, red)
    m.path([(8, 2.6), (7.6, 8), (7.7, 13), (8.5, 18), (10.2, 22.6), (12.6, 26.6), (15.6, 30)], 4.2, 3.4, ivory, taper=0.26)
    m.path([(9.4, 3.4), (9.0, 8), (9.1, 12.6), (9.9, 17.4)], 1.3, 3.0, old, taper=0.5)
    m.rbox(7.7, 6.4, 8, 5.0, 1.4, 4.4, gold, 'z', 3)
    m.rbox(7.8, 12.4, 8, 4.5, 1.2, 4.0, gold, 'z', -4)
    m.box(6.8, 5.8, 9.9, 8.4, 7.1, 10.5, red)


@model('crossing_goad', grip=(8, 2), motion='polearm')
def goad(m):
    """A pole with a point on it for going on and a hook beside it for coming back, both of steel, under a collar of brass with two small bells and a
    red tassel."""
    m.rod(8, -14, 18, 1.7, wood)
    m.rod(8, -15.4, -13.6, 2.6, bronze)
    for y in (-3, -1.2, 0.6, 2.4, 4.2):
        m.rod(8, y, y + 1.3, 2.4, cord)
    for y in (-9.4, 11.6):
        m.rod(8, y, y + 0.9, 2.4, red)
    m.rod(8, 16.6, 19, 3.2, gold).rod(8, 19, 20, 2.4, bronze)
    m.spike(8, 20, 8, 31.6, 2.6, steel, depth=1.5, steps=5)
    m.path([(8.4, 19.4), (11.6, 21.4), (13.6, 24.6), (13.0, 28.0), (10.8, 28.6)], 1.7, 1.3, steel, taper=0.35)
    m.box(4.6, 14.4, 7.4, 5.4, 17.6, 8.6, cord)
    m.cone(5, 11.8, 14.6, 1.6, 0.7, gold, steps=3)
    m.box(10.7, 13.2, 7.4, 11.3, 17.6, 8.6, cord)
    m.cone(11, 10.6, 13.4, 1.5, 0.7, gold, steps=3)
    m.box(6.8, 12.6, 9.2, 9.2, 17, 10.4, red).box(7.2, 9.8, 9.4, 8.8, 12.6, 10.2, red)


bow('crossing_howdah_bow', ivory, dark, gold, accent=red, length=40, style='recurve', string=cord)


@model('crossing_switchback_staff', grip=(8, -2), motion='staff')
def switchback_staff(m):
    """A walking stick that turns back on itself four times on its way up, with a brass badge at every turn. At the very top there is a small tower
    with snow on it and a flag."""
    points = [(8, 1.4), (8, 3), (4.4, 7.4), (11.4, 12), (4.8, 16.6), (10.6, 21), (8, 24)]
    m.rod(8, -15, 2.4, 2.1, beam)
    m.path(points, 2.0, 2.0, beam, taper=0.85)
    m.rod(8, -16, -14.4, 2.8, iron)
    for y in (-8, -6.2, -4.4, -2.6, -0.8):
        m.rod(8, y, y + 1.3, 2.6, cord)
    for x, y in points[2:6]:
        m.box(x - 1.5, y - 1.5, 6.3, x + 1.5, y + 1.5, 9.7, gold)
        m.box(x - 0.7, y - 0.7, 6.0, x + 0.7, y + 0.7, 10, red)
    m.box(5.8, 23.6, 5.8, 10.2, 28, 10.2, tower)
    for x, z in ((5.8, 5.8), (8.9, 5.8), (5.8, 8.9), (8.9, 8.9)):
        m.box(x - 0.2, 28, z - 0.2, x + 1.5, 29.4, z + 1.5, tower)
    m.box(6.8, 28, 6.8, 9.2, 28.6, 9.2, snow)
    m.box(7.4, 25, 5.5, 8.6, 26.8, 6, black)
    m.box(7.75, 28, 7.75, 8.25, 32, 8.25, beam)
    m.box(8.2, 29.8, 7.85, 12, 31.8, 8.15, red)


@model('crossing_ledge_pick', grip=(8, 0))
def ledge_pick(m):
    """An ice axe: a long thin pick that droops and has teeth under it, a small adze behind, and a handle with notches cut all the way up one side."""
    haft(m, -8, 24, 1.9, wood, cord, [(-6.4, 1)], cap=iron)
    for i in range(11):
        m.box(8.7, 3 + i * 1.7, 7.4, 9.3, 3.7 + i * 1.7, 8.6, beam)
    m.box(6.2, 22.4, 6.4, 9.8, 25.6, 9.6, iron)
    m.path([(6.6, 24.4), (3, 24.8), (-0.6, 23.4), (-3.8, 20.2)], 2.3, 1.5, steel, taper=0.3)
    for x, y in ((3.4, 22.8), (1.2, 22.2), (-0.8, 20.9)):
        m.box(x, y, 7.6, x + 0.9, y + 1.0, 8.4, steel)
    m.bar(9.4, 24.4, 13.4, 23, 1.8, 2.4, steel)
    m.box(12.8, 20.6, 5.2, 14.4, 24.2, 10.8, steel)
    m.box(12.6, 19.8, 5.0, 13.6, 20.8, 11, iron)


@model('crossing_stake_axe', grip=(8, 0))
def stake_axe(m):
    """An axe with a broad bearded blade on one side and a flat hammer on the other, and a red band round the handle at the height a stake has to stand
    out of the snow."""
    haft(m, -8, 25, 2.0, wood, cord, [(-6.4, 0.6)], cap=beam)
    m.rod(8, 12, 14.4, 2.6, red)
    m.box(6.0, 18.6, 6.0, 10, 24.2, 10, iron)
    m.slab(1.6, 19.4, 6.2, 24, 1.8, iron)
    m.slab(-1.4, 15.4, 2.2, 25.6, 1.3, steel)
    m.slab(-2.8, 14.2, -1.2, 26.4, 0.7, bright)
    m.box(10, 19.4, 6.4, 12.4, 23.6, 9.6, iron)
    m.box(12.2, 18.4, 5.4, 14.6, 24.6, 10.6, iron)
    m.box(14.4, 18.8, 5.8, 15.2, 24.2, 10.2, steel)


@model('crossing_slide_shovel', grip=(8, 1))
def slide_shovel(m):
    """A snow shovel: a very long handle with a cross grip and a wide board of a blade with an iron lip. A loop of red cord is tied to it, to be found by."""
    haft(m, -8, 15, 1.8, wood, cord, [(-1.4, 5.4)])
    m.box(4.8, -10, 7, 11.2, -7.8, 9, wood)
    m.box(6.4, 13, 6.6, 9.6, 18, 9.4, beam)
    m.box(1.4, 16.4, 7.3, 14.6, 28.4, 8.5, wood)
    m.box(0.8, 15.8, 6.6, 2.4, 28, 9.4, beam).box(13.6, 15.8, 6.6, 15.2, 28, 9.4, beam)
    m.box(4.6, 17, 8.4, 5.5, 27.6, 9.3, beam).box(10.5, 17, 8.4, 11.4, 27.6, 9.3, beam)
    m.box(1.0, 28, 7.1, 15, 30.8, 8.7, steel)
    m.ring(10.2, 8.6, 1.9, 0.7, 0.8, red, segs=8)
    m.rod(8, 9.6, 10.8, 2.6, red)


@model('crossing_bale_hook', grip=(8, 0))
def bale_hook(m):
    """Two iron hooks as long as a forearm on the end of a pole, bent round like fingers, with some straw left in them."""
    haft(m, -8, 21, 1.9, wood, cord, [(-6.4, 0.8)], cap=beam)
    m.box(5.4, 20, 6.0, 10.6, 23, 10, iron)
    for z in (6.4, 9.6):
        m.path([(8, 22.4), (5.4, 25.6), (0.8, 25.8), (-2.6, 22.2), (-2.6, 17.4), (-0.2, 14.6)], 1.5, 1.1, iron, zc=z, taper=0.45)
    m.box(-2.2, 20.8, 6.6, 3.6, 22.2, 9.4, straw).box(-1.2, 22.2, 7.2, 2.4, 23.2, 8.8, straw).box(0.2, 18.6, 7.6, 1.2, 21, 8.4, straw)


@model('crossing_ice_line', grip=(8, -1), scale=0.75)
def ice_line(m):
    """A short stiff rod with a wooden reel as big as a plate, a line down to a bright hook, and a small red flag that goes up when something down
    there pulls."""
    m.path([(8, -7), (8, 6), (8.3, 16), (9.4, 24)], 2.0, 2.0, wood, taper=0.55)
    m.rod(8, -5.4, 2, 2.7, cord).rod(8, -8.2, -7, 2.9, bronze)
    m.ring(8, 7.4, 3.6, 1.2, 1.8, beam, segs=10, zc=10)
    m.box(4.8, 6.7, 9.2, 11.2, 8.1, 10.8, wood).box(7.3, 4.2, 9.2, 8.7, 10.6, 10.8, wood)
    m.rod(8, 6.6, 8.2, 1.6, gold, zc=11.4)
    m.box(7.4, 15.4, 9, 8, 21.6, 9.6, iron)
    m.box(3.6, 19, 9.1, 7.5, 21.8, 9.5, red)
    m.path([(9.4, 24), (12.4, 21), (13.6, 14), (13.8, 5.4)], 0.5, 0.5, white)
    m.path([(13.8, 5.4), (13.8, 2.6), (12.4, 1.4), (11.2, 2.6)], 0.7, 0.7, steel)


@model('crossing_harness_bell', kind='block')
def harness_bell(m):
    """A small round bell of gold on a strap of red harness, with a slit in it and a pea of iron that shows in the slit."""
    m.box(5.6, 11.6, 6.6, 10.4, 16, 9.4, red)
    m.box(5.2, 12.6, 6.2, 10.8, 14.2, 9.8, gold)
    m.ring(8, 11, 1.5, 0.8, 1.2, bronze, segs=7)
    m.cone(8, 9.0, 10.4, 3.6, 2.0, gold, steps=2)
    m.cone(8, 7.0, 9.0, 4.9, 3.6, gold, steps=2)
    m.rod(8, 4.6, 7.0, 10.4, gold)
    m.rod(8, 5.4, 6.2, 11.0, bright)
    m.cone(8, 2.6, 4.6, 3.8, 5.0, gold, steps=2)
    m.cone(8, 1.0, 2.6, 2.2, 3.8, gold, steps=2)
    m.box(4.4, 2.6, 7.4, 11.6, 3.8, 8.6, black).box(7.4, 2.6, 4.4, 8.6, 3.8, 11.6, black)
    m.box(7, 2.2, 7, 9, 4.0, 9, iron)


@model('crossing_blister', kind='block')
def blister(m):
    """A flake of old paint as big as a hand, curled up at both ends: grey on top with two blisters in it that shine pink, and white and wood under it."""
    m.rbox(8, 3.4, 8, 9, 0.7, 11, white)
    m.rbox(8, 4.1, 8, 9.2, 0.8, 11.4, grey)
    m.beam((3.8, 4.1, 8), (0.6, 7.2, 8), 0.8, 11, grey, plane='xy')
    m.beam((3.8, 3.4, 8), (0.4, 6.6, 8), 0.7, 10.6, white, plane='xy')
    m.beam((12.2, 4.1, 8), (15.0, 8.2, 8), 0.8, 10.4, grey, plane='xy')
    m.beam((12.2, 3.4, 8), (15.3, 7.6, 8), 0.7, 10, white, plane='xy')
    m.cone(6.6, 4.4, 6.6, 2.6, 0.9, pink, zc=6.4, steps=3)
    m.cone(10.2, 4.4, 5.8, 1.7, 0.6, pink, zc=10.6, steps=2)
    m.box(4.2, 4.3, 10.4, 7, 4.9, 12.2, dark).box(9.6, 4.3, 3.4, 11.8, 4.9, 4.6, dark)


@model('crossing_sample_board', kind='block')
def sample_board(m):
    """The painter's small board, stood up on its edge in a frame: blue ground, a grey elephant with a red cloth and a tower on his back, and one blister."""
    m.box(0.6, 0.6, 7, 15.4, 2.2, 9, beam).box(0.6, 13.4, 7, 15.4, 15, 9, beam)
    m.box(0.6, 0.6, 7, 2.2, 15, 9, beam).box(13.8, 0.6, 7, 15.4, 15, 9, beam)
    m.box(2.2, 2.2, 7.4, 13.8, 13.4, 8.6, blue)
    m.box(4.0, 5.4, 6.9, 10.4, 8.8, 9.1, grey)
    m.box(4.2, 2.8, 6.95, 5.8, 5.4, 9.05, grey).box(8.4, 2.8, 6.95, 10, 5.4, 9.05, grey)
    m.box(9.6, 6.2, 6.8, 12.2, 9.4, 9.2, grey)
    m.box(12.0, 3.4, 6.95, 13.0, 7.2, 9.05, grey)
    m.box(9.4, 6.6, 6.65, 10.8, 8.8, 9.35, pink)
    m.box(12.0, 5.8, 6.7, 13.6, 6.5, 9.3, ivory)
    m.box(5.2, 7.0, 6.75, 8.8, 9.0, 9.25, red)
    m.box(4.6, 8.8, 6.9, 9.2, 10.4, 9.1, tower)
    m.box(4.6, 10.4, 6.9, 5.8, 12, 9.1, tower).box(8, 10.4, 6.9, 9.2, 12.6, 9.1, tower)
    m.box(3.0, 11, 6.95, 4, 12.2, 9.05, white)
    m.ring(4.6, 15.6, 0.9, 0.6, 0.8, iron, segs=6).ring(11.4, 15.6, 0.9, 0.6, 0.8, iron, segs=6)


# the painted hide

@armor('crossing_hide')
def hide_suit(s):
    """An elephant somebody walks about in: a grey hide with its wrinkles painted on and pink where the ears would be, a red cloth with gold on it over
    the chest and the hips, gold pins at the joints, toe nails on the boots, blisters in the paint everywhere and on the head a small tower with
    a flag."""
    s.ramp('hide', ['C4B6BE', 'A3959E', '7F727C', '5A4F5A'], 'WwXx')
    s.ramp('pink', ['F2CFC8', 'D9A3A0', 'A87478'], 'PpQ')
    s.ramp('cloth', ['E25A48', 'B8322A', '80201E'], 'RrS')
    s.ramp('gold', ['FFE9A0', 'E8B84C', 'A87A22'], 'GgH')
    s.ramp('stone', ['DDD5C6', 'BDB4A6', '968C80', '6A6058'], 'LlMm')
    s.ramp('line', ['3E3640', '2A242E'], 'Kk')
    s.ramp('wood', ['B48A54', '7A5630'], 'Dd')
    # The tower: a ring of stone with a wider ring of teeth on it, the pole and the flag.
    s.crest = [('stone', 1.4, 14.6, 1.4, 14.6, 20.2, 14.6), ('stone', 0.6, 20.2, 0.6, 15.4, 22.0, 15.4)]
    for x in (0.6, 6.4, 12.2):
        s.crest += [('stone', x, 22.0, 0.6, x + 3.2, 24.4, 3.8), ('stone', x, 22.0, 12.2, x + 3.2, 24.4, 15.4)]
    s.crest += [('stone', 0.6, 22.0, 6.4, 3.8, 24.4, 9.6), ('stone', 12.2, 22.0, 6.4, 15.4, 24.4, 9.6),
                ('wood', 7.5, 22.0, 7.5, 8.5, 31.6, 8.5), ('cloth', 8.4, 27.4, 7.7, 14.8, 31.2, 8.3), ('cloth', 14.8, 28.6, 7.7, 16.8, 30.4, 8.3)]
    skin = ['wWwwXwww', 'WwwXwwwW', 'wwXwwWww', 'XXwwwXXw', 'wwwWwwwX', 'wWwwwXww', 'wwwXwwwW', 'XwwwXXww']

    def wrinkled(part, face, y0, y1, wide, shift=0):
        for y in range(y0, y1):
            for x in range(wide):
                part.put(face, x, y, skin[(y + shift) % 8][(x + shift * 3) % 8])

    h = s.head
    h.shade('stone')
    h.map('f', ['LlMlLlMl', 'MMMMMMMM', 'lLlMlLlM', 'Ll....Ll', 'M......M', 'l......l', 'Ml....lM', 'LlM..lLl'])
    for face in 'rl':
        h.map(face, ['LlMlLlMl', 'MMMMMMMM', 'lLKKlLlM', 'LlKklMLl', 'MMKkMMMM', 'lLlMlLlM', 'LlMlLlM.', 'lLlMl...'])
    h.map('b', ['LlMlLlMl', 'MMMMMMMM', 'lLGgRrlM', 'LlKkKkLl', 'MMKkKkMM', 'lLlMlLlM', 'LlMlLlMl', 'lLlMlLlM'])
    h.map('t', ['LlMlLlMl'] * 8)
    b = s.body
    for face, wide in (('f', 8), ('b', 8), ('r', 4), ('l', 4)):
        wrinkled(b, face, 0, 12, wide)
    # The cloth hangs over the chest with its lattice of gold, and there is a fringe under it.
    def lattice(face, x0, x1, y0, y1):
        for y in range(y0, y1):
            for x in range(x0, x1):
                line = (x + y) % 4 == 0 or (x - y) % 4 == 0
                b.put(face, x, y, 'G' if line and (x + y) % 8 == 0 else 'g' if line else 'R' if (x + y) % 4 == 1 else 'r')
    lattice('f', 1, 7, 2, 7)
    b.map('f', ['_GgGgGg_'], y=1)
    b.map('f', ['_gGgGgG_', '_H_H_H__'], y=7)
    lattice('b', 0, 8, 2, 8)
    b.map('b', ['gGgGgGgG', 'H_H_H_H_'], y=8)
    for face in 'rl':
        b.map(face, ['RrGr', 'rGrG', 'GrRr', 'gGgG', 'H_H_'], y=3)
    b.dots('f', 'P', (0, 9), (6, 10))
    b.dots('f', 'p', (1, 9), (0, 10), (7, 10), (6, 11))
    b.dots('b', 'P', (5, 10))
    b.dots('b', 'D', (2, 10), (3, 11))
    a = s.arm
    for i, face in enumerate('frbl'):
        wrinkled(a, face, 0, 12, 4, i)
        a.map(face, ['_gg_', 'gGHg', '_gg_'], y=0)
        a.hline(face, 6, 0, 4, 'x')
        a.map(face, ['XxXx', 'PwPw'], y=10)
    a.map('t', ['wWww', 'WpPw', 'wPpW', 'wwWw'])
    a.dots('f', 'P', (1, 4), (2, 4))
    a.dots('f', 'Q', (1, 5))
    a.dots('b', 'D', (2, 8))
    w = s.waist
    w.shade('hide')
    for face in 'fb':
        w.map(face, ['gGggGggG', 'RrRGrRrR', 'rRGrGRrR', 'RGrRrGrR', 'gGggGggG', 'H_H_H_H_'], y=6)
    for face in 'rl':
        w.map(face, ['gGgG', 'RrGr', 'rGrR', 'GrRr', 'gGgG', 'H_H_'], y=6)
    g = s.leg
    for i, face in enumerate('frbl'):
        wrinkled(g, face, 0, 12, 4, i + 2)
        g.map(face, ['_gg_', 'gHGg', '_gg_'], y=4)
        g.hline(face, 8, 0, 4, 'x')
    g.dots('f', 'P', (2, 2))
    g.dots('f', 'p', (1, 2), (2, 3))
    f = s.foot
    f.shade('hide')
    for face in 'frbl':
        f.map(face, ['XxXx', 'wWwX', 'WwXw', 'wwWw', 'XxXX'], y=6)
        f.map(face, ['PxPx'], y=11)
    f.map('u', ['DdDd', 'dDdD', 'DdDd', 'dDdD'])
    cape(s, skin)


def cape(s, skin):
    """The hide itself, down the back: two halves with folds in them, a ragged hem, the veins of a big pink ear along the outer edge and a tail in the middle."""
    wing = s.wing
    for face in 'bf':
        for v in range(20):
            for u in range(10):
                x = (9 - u) if face == 'f' else u
                hem = 19 - (0, 1, 0, 2, 1, 0, 2, 1, 3, 4)[u]
                if v > hem:
                    wing.put(face, x, v, None)
                    continue
                tone = skin[(v + u // 4) % 8][(u + v // 5 * 3) % 8]
                fold = (u * 2 + v // 4) % 7
                if fold == 0:
                    tone = 'x'
                elif fold == 1:
                    tone = 'W'
                # Out towards the edge it is an ear: thin, pink and with veins in it.
                if u > 5 and 3 < v < 15:
                    tone = 'Q' if (u + v) % 5 == 0 else 'P' if (u * 3 + v) % 7 < 2 else 'p'
                if v == hem:
                    tone = 'k'
                if v < 2:
                    tone = 'g' if v else 'G'
                if u == 0 and v > 4:
                    tone = 'k' if v > 15 else 'x'
                wing.put(face, x, v, tone)
    for x, y in ((2, 8), (3, 8), (2, 9), (4, 14)):
        wing.put('b', x, y, 'P')
    for face in 'rltu':
        wide, high = wing.size(face)
        wing.clear(face, 0, 0, wide, high)


@model('crossing_hide_helmet', kind='worn', gui=ICON_VIEW)
def little_keep(m):
    """A small round-cornered tower to wear: a gap for a face, a ring of teeth, one window with washing in it and a red flag on a pole."""
    m.box(1.4, 1.0, 1.4, 14.6, 10.4, 14.6, tower)
    m.box(3.6, 0.8, 0.8, 12.4, 6.0, 2.6, black)
    m.box(1.0, 8.2, 1.0, 15, 9.2, 15, white)
    m.box(0.4, 10.4, 0.4, 15.6, 12.4, 15.6, tower)
    for x in (0.4, 6.2, 12):
        m.box(x, 12.4, 0.4, x + 3.6, 15, 4, tower).box(x, 12.4, 12, x + 3.6, 15, 15.6, tower)
    m.box(0.4, 12.4, 6.2, 4, 15, 9.8, tower).box(12, 12.4, 6.2, 15.6, 15, 9.8, tower)
    m.box(7.4, 12.4, 7.4, 8.6, 23.4, 8.6, beam)
    m.box(8.5, 18.6, 7.7, 14.6, 22.8, 8.3, red).box(14.6, 19.6, 7.7, 16.8, 21.8, 8.3, red)
    m.box(14.4, 4, 6, 15, 7.4, 10, black)


@model('crossing_hide_chestplate', kind='worn', gui=ICON_VIEW)
def painted_hide(m):
    """A grey hide with a red and gold cloth over the chest and two short white tusks that stand straight out in front of the shoulders."""
    m.box(3.0, 1, 4.6, 13.0, 13.4, 11.2, hide)
    m.box(3.6, 3.4, 4.0, 12.4, 11.8, 5.0, red)
    m.box(3.4, 10.8, 3.8, 12.6, 12, 5.2, gold).box(3.4, 3.0, 3.8, 12.6, 4, 5.2, gold)
    for i in range(3):
        m.box(4.6 + i * 2.8, 5.6 + (i % 2) * 2, 3.6, 5.8 + i * 2.8, 6.8 + (i % 2) * 2, 4.4, gold)
    for x0, x1 in ((0.0, 3.4), (12.6, 16)):
        m.box(x0, 5.4, 5.2, x1, 13.8, 10.8, hide)
        m.box(x0 - 0.2, 8.4, 5.0, x1 + 0.2, 9.4, 11, dark)
        m.box(x0 + 0.7, 10.6, 4.6, x1 - 0.7, 12.8, 5.4, gold)
    for x in (2.6, 13.4):
        m.beam((x, 12.4, 6.4), (x, 11.6, 1.6), 2.0, 2.0, ivory, plane='zy')
        m.beam((x, 11.6, 1.8), (x, 13.6, -1.6), 1.4, 1.4, ivory, plane='zy')
        m.box(x - 1.3, 11.2, 5.2, x + 1.3, 13.6, 6.6, gold)
    m.box(4.0, 0.6, 11.0, 12.0, 13.6, 12.4, dark)
    m.box(9.4, 1.4, 4.2, 11, 2.4, 4.9, pink)


@model('crossing_hide_leggings', kind='worn', gui=ICON_VIEW)
def harness_breeches(m):
    """Wide grey breeches with folds in them, a belt of harness with small bells on it and a gold pin at each knee."""
    m.box(3.2, 11.6, 4.8, 12.8, 14.6, 11.2, red)
    m.box(3.0, 13.6, 4.6, 13.0, 14.8, 11.4, gold)
    for x in (4.2, 7.3, 10.4):
        m.box(x, 9.6, 4.0, x + 1.5, 11.8, 5.2, gold)
    for x0, x1 in ((3.0, 7.5), (8.5, 13)):
        m.box(x0, 0.8, 5.4, x1, 11.8, 10.8, hide)
        for y in (2.2, 8.6):
            m.box(x0 - 0.3, y, 5.1, x1 + 0.3, y + 0.8, 11.1, dark)
        m.box((x0 + x1) / 2 - 1.1, 4.8, 4.7, (x0 + x1) / 2 + 1.1, 7, 5.6, gold)
        m.box(x0 - 0.3, 0.4, 5.1, x1 + 0.3, 1.4, 11.1, dark)


@model('crossing_hide_boots', kind='worn', gui=ICON_VIEW)
def board_boots(m):
    """Two round grey feet with pink nails, each on a sole of board as thin as a finger."""
    for x0, x1 in ((1.2, 7.4), (8.6, 14.8)):
        m.box(x0, 0, 2.6, x1, 1.2, 13.6, wood)
        m.box(x0 + 0.3, 1.2, 3.2, x1 - 0.3, 5.0, 13.2, hide)
        for i in range(3):
            m.box(x0 + 0.6 + i * 1.8, 1.2, 2.3, x0 + 1.9 + i * 1.8, 2.8, 3.6, pink)
        m.box(x0 + 0.7, 5.0, 4.8, x1 - 0.7, 11, 12.6, hide)
        m.box(x0 + 0.4, 7.0, 4.5, x1 - 0.4, 7.9, 12.9, dark)
        m.box(x0 + 0.3, 10, 4.4, x1 - 0.3, 11.6, 13, gold)


# who walks about there

@humanoid('crossing_stable_hand')
def stable_hand_look(s):
    """A stable hand as a sign painter does them: round red cheeks, straw coloured hair, a dirty shirt with the sleeves rolled up, a leather apron to the
    knees, straw on the shoulders and in the boots and a hay fork with four prongs across the back."""
    s.ramp('skin', ['F2C8A2', 'D9A078', 'B07854'], 'CcD')
    s.ramp('shirt', ['EDE6D2', 'D2C8AE', 'A89C80'], 'LlM')
    s.ramp('apron', ['9A6A42', '7A4E2C', '55341C'], 'AaB')
    s.ramp('straw', ['F6DE8C', 'DDBB50', 'A8852A'], 'SsT')
    s.ramp('trews', ['6E7484', '505666', '363B48'], 'NnO')
    s.ramp('ink', ['5A4038', '2E2220'], 'Kk')
    s.ramp('red', ['E89078', 'CF6250'], 'Rr')
    s.cover('skin')
    for face in 'frbl':
        wide = s.body.size(face)[0]
        for y in range(12):
            for x in range(wide):
                s.body.put(face, x, y, 'M' if (x + y // 3) % 5 == 0 else 'L' if (x * 3 + y) % 7 < 3 else 'l')
        s.arm.rect(face, 0, 0, 4, 5, 'l').hline(face, 5, 0, 4, 'M').hline(face, 0, 0, 4, 'L')
        s.leg.rect(face, 0, 0, 4, 8, 'n').hline(face, 3, 0, 4, 'N').rect(face, 0, 8, 4, 12, 'a').hline(face, 8, 0, 4, 'S').hline(face, 11, 0, 4, 'B')
    s.body.map('f', ['_aa__aa_', '_Aa__aA_', '_aAaaAa_', '_AaaaaA_', '_aAKKaa_', 'aaAaaAaa', 'BBBBBBBB', 'AaaAaaAa', 'aAaaAaaA', 'aaAaaAaa', 'AaaAaaAa', 'BaaBaaBa'])
    s.body.map('b', ['_a____a_', '__a__a__', '___aa___', '__a__a__', '_a____a_', 'a______a', 'BBBBBBBB'])
    s.leg.map('f', ['AaaA', 'aAaa', 'aaAa', 'AaaA', 'aBBa'])
    for face in 'rl':
        s.leg.rect(face, 0, 0, 2, 4, 'a')
    s.ramp('eye', ['FFFFFF', '3A5A86'], 'Ee')
    s.head.map('f', ['SsSssSsS', 'sSTssTSs', 'TCCcCCCT', 'CKKCCKKC', 'CEeCCeEC', 'RRCDDCRR', 'RCKKKKCR', 'cCCccCCc'])
    for face in 'rl':
        s.head.map(face, ['SsSssSsS', 'sSssSssS', 'TsSsTsST', 'STsDCTsC', 'TsTCcCCC', 'CTCCCCRR', 'CCcCCCCR', 'cCCCcCCc'])
    s.head.map('b', ['SsSssSsS', 'sSssSssS', 'SsTsSsTs', 'sSsSsTsS', 'TsSsSsST', 'sTsTsTsT', 'CTCTCCTC', 'cCCccCCc'])
    s.head.map('t', ['sSsSsSsS', 'SsTsSsTs'] * 4)
    k = s.kit
    # A flat cap pushed back, and straws that stand out from under it.
    k.at(0, 4.9, 1.2, 9.6, 1.8, 8.6, '7A4E2C')
    k.at(0, 4.4, -3.6, 8.8, 1.0, 3.4, '55341C')
    for sx in (-1, 1):
        k.at(sx * 5.2, 2.2, 0.6, 1.2, 4.4, 1.0, 'DDBB50', rot=('z', sx * 26))
        k.at(sx * 4.8, 1.4, 2.8, 1.0, 3.6, 1.0, 'F6DE8C', rot=('z', sx * 40))
    # The fork: its handle goes down behind him and the prongs stand up over the cap.
    k.at(5.2, -1.4, 6.2, 1.3, 15, 1.3, '9A6A42', rot=('z', -14))
    k.at(7.2, 6.4, 6.2, 7.6, 1.4, 1.4, '8C97A6', rot=('z', -14))
    for i in range(4):
        k.at(4.8 + i * 2.2, 9.8 - i * 0.55, 6.2, 0.9, 6.4, 0.9, 'C6D2DE', rot=('z', -14))


@humanoid('crossing_ostler')
def ostler_look(s):
    """The ostler of the inn: a very broad man in a long brown coat with three capes on it, white with old snow on the shoulders, a hat with a brim like a
    tray, a red scarf up to the eyes and under the hat only two lights. Tallies in chalk run down the front of the coat, a noose of rope hangs from
    his shoulder and a stable lantern at his belt."""
    s.ramp('coat', ['8A6444', '6A4A30', '4A3220', '2E1E12'], 'CcDd')
    s.ramp('snow', ['FFFFFF', 'DDE8F2', 'B4C4D6'], 'WwX')
    s.ramp('red', ['D9543E', 'A8301F', '701C12'], 'RrS')
    s.ramp('rope', ['E4CA98', 'BB9660', '8A6638'], 'PpQ')
    s.ramp('gold', ['FFE9A0', 'E8B84C', 'A87A22'], 'GgH')
    s.ramp('dark', ['2A2024', '120C10'], 'Kk')
    s.ramp('chalk', ['F6F0E0'], 'L')
    s.cover('coat')
    for face in 'frbl':
        wide = s.body.size(face)[0]
        s.body.rect(face, 0, 0, wide, 12, 'c')
        for y, tone in ((0, 'W'), (1, 'w'), (2, 'C'), (3, 'd'), (4, 'C'), (5, 'c'), (6, 'd'), (7, 'C')):
            s.body.hline(face, y, 0, wide, tone)
        for x in range(0, wide, 3):
            s.body.put(face, x, 1, 'W')
            s.body.put(face, (x + 1) % wide, 2, 'X')
        s.arm.rect(face, 0, 0, 4, 12, 'c').hline(face, 0, 0, 4, 'W').hline(face, 1, 0, 4, 'w').hline(face, 3, 0, 4, 'd').hline(face, 4, 0, 4, 'C').hline(face, 7, 0, 4, 'd').rect(face, 0, 9, 4, 12, 'K').hline(face, 9, 0, 4, 'C')
        s.leg.rect(face, 0, 0, 4, 8, 'c').hline(face, 7, 0, 4, 'w').hline(face, 6, 1, 3, 'D').rect(face, 0, 8, 4, 12, 'K').hline(face, 11, 0, 4, 'w')
    s.body.vline('f', 4, 3, 12, 'd')
    for x in (0, 1, 2, 5, 6, 7):
        s.body.vline('f', x, 8, 10, 'L')
    s.body.line('f', 0, 10, 3, 8, 'L')
    s.body.dots('f', 'G', (3, 5), (3, 8), (3, 10))
    s.leg.vline('f', 3, 0, 7, 'd')
    s.head.shade('dark')
    s.head.map('f', ['DDDDDDDD', 'KKKKKKKK', 'KkKKKKkK', 'KgGkkGgK', 'KkHkkHkK', 'RrRrRrRr', 'rRrSrRrS', 'RrRrSrRr'])
    for face in 'rlb':
        s.head.map(face, ['DDDDDDDD', 'KKKKKKKK', 'KKKKKKKK', 'KkKKkKKK', 'KKkKKKkK', 'RrRrRrRr', 'rRrSrRrS', 'RrRrSrRr'])
    k = s.kit
    k.at(0, 4.6, 0, 17, 1.4, 17, '4A3220')
    k.at(0, 5.5, 0, 14.6, 0.8, 14.6, 'EEF4FA')
    k.at(0, 7.4, 0, 9.4, 4.4, 9.4, '6A4A30')
    k.at(0, 6.4, 0, 9.9, 1.3, 9.9, 'A8301F')
    k.at(0, 9.8, 0, 8.6, 1.0, 8.6, 'FFFFFF')
    # The noose, in turns over one shoulder, and its running knot.
    k.ring(-5.4, 4.6, 1.4, 1.4, 'BB9660', cx=-7.2, cz=0.4)
    k.ring(-6.9, 4.9, 1.4, 1.4, 'E4CA98', cx=-7.6, cz=0.4)
    k.at(-10.4, -9.2, -4.4, 1.3, 4.4, 1.3, 'E4CA98')
    k.at(5.4, -4.8, -3.6, 4.4, 1.6, 4.0, 'A8301F', rot=('z', -20))


@wolf('crossing_barrel_dog')
def barrel_dog(s):
    """A big mountain dog, white below and red brown above, with a black mask, a white stripe up the forehead, hanging lips and snow on its back. The
    barrel is a thing of its own."""
    s.ramp('white', ['FFFFFF', 'EFE9DE', 'CFC6B8', 'A49A8C'], 'WwXx')
    s.ramp('brown', ['C27A44', 'A05A2C', '7A401E', '542A12'], 'BbCc')
    s.ramp('mask', ['4A3428', '2A1C16'], 'Kk')
    s.ramp('eye', ['1A1210', 'D9A050'], 'Ee')
    s.ramp('red', ['C84A38', '8E2A1E'], 'Rr')
    s.cover('white', 1)
    b = s.body
    for face in 'rl':
        for y in range(9):
            for x in range(6):
                b.put(face, x, y, 'b' if x < 3 + (y * 5 % 3) - 1 else 'w')
    for y in range(9):
        for x in range(6):
            b.put('b', x, y, 'C' if (x * 3 + y * 5) % 11 < 3 else 'b')
            b.put('f', x, y, 'w' if (x + y) % 4 else 'X')
    b.dots('b', 'W', (1, 1), (4, 2), (2, 4), (3, 7), (5, 6))
    s.mane.shade('white', 1)
    for x in range(8):
        for y in range(6):
            s.mane.put('b', x, y, 'b' if (x + y * 2) % 5 else 'B')
    for face in 'rl':
        s.mane.rect(face, 0, 0, 3, 6, 'b')
    s.mane.hline('f', 1, 0, 8, 'R').hline('f', 2, 0, 8, 'r')
    s.head.rect('t', 0, 0, 6, 4, 'b').rect('t', 2, 0, 4, 4, 'W')
    s.head.map('f', ['bbWWbb', 'bbWWbb', 'KEWWEK', 'KeWWeK', 'kKWWKk', 'KwWWwK'])
    for face in 'rl':
        s.head.rect(face, 0, 0, 4, 6, 'b').rect(face, 0, 2, 4, 5, 'K')
    s.head.rect('b', 0, 0, 6, 6, 'b')
    s.nose.map('f', ['KkK', 'WkW', 'XWX'])
    for face in 'rl':
        s.nose.map(face, ['WWWW', 'WWwX', 'XwXx'])
    s.nose.rect('t', 0, 0, 3, 4, 'W')
    s.ear.shade('mask')
    for face in 'rflb':
        s.leg.rect(face, 0, 0, 2, 3, 'w').hline(face, 7, 0, 2, 'X')
        s.tail.rect(face, 0, 0, 2, 5, 'b').rect(face, 0, 5, 2, 8, 'W')


@shell('crossing_barrel', 'wolf')
def barrel(k):
    """The barrel: brown staves, three iron hoops and a tap, on a red collar under the chin."""
    k.at(0, 6.4, 7.6, 7.4, 4.2, 4.2, '8A5A32')
    k.at(0, 6.4, 7.6, 6.0, 4.8, 4.8, '9E6A3C')
    for x in (-3.0, 0, 3.0):
        k.at(x, 6.4, 7.6, 0.9, 5.2, 5.2, '6E7A8A')
    k.at(0, 6.2, 10.4, 1.4, 1.4, 1.6, 'E8B84C')
    k.at(0, 9.4, 6.2, 6.6, 1.2, 2.6, 'B8322A')
    k.at(0, 14.6, -1.6, 5.4, 1.0, 7, 'F6FAFE')


@shell('crossing_snowdrift', 'spider')
def snowdrift(k):
    """A heap of old snow that has got up: a long low mound blue in its hollows, a road stake with a red head stuck slanting in its back, a boot that
    nobody is asking about and two small dark holes in front with something wet in them."""
    k.at(0, 7.0, -3, 20, 8, 24, 'E4EDF6')
    k.at(0, 3.0, -3, 24, 4.4, 28, 'CBDAEA')
    k.at(0, 11.6, -4, 15, 4, 18, 'F4F8FC')
    k.at(0.8, 14.2, -5.4, 9.4, 2.6, 11, 'FFFFFF')
    k.at(-6.4, 9.6, 4.4, 7, 5, 8, 'EEF4FA')
    k.at(6.2, 8.6, 3.0, 7.6, 5.4, 10, 'DCE7F2')
    k.at(0, 8.2, 10, 11, 7, 6, 'F4F8FC')
    k.at(0, 11.6, 9.0, 8, 2, 5, 'FFFFFF')
    for sx in (-1, 1):
        k.at(sx * 2.7, 9.2, 13.0, 2.2, 2.4, 0.8, '1A2436')
        k.at(sx * 2.4, 9.8, 13.5, 0.8, 0.8, 0.5, '9AD0FF', glow=True)
        k.at(sx * 9.6, 2.6, 8.6, 5, 4.6, 5, 'D6E3F0')
        k.at(sx * 11.0, 2.4, -9.6, 5, 4.4, 6, 'D6E3F0')
    k.at(0, 5.4, 13.2, 6.4, 1.2, 0.8, '7E9CBC')
    k.at(4.4, 19, -7, 1.4, 13, 1.4, '8A6038', rot=('z', -24))
    k.at(7.4, 25.4, -7, 2.6, 3.4, 2.6, 'A8281E', rot=('z', -24))
    k.at(-8.2, 12.8, -7.4, 3, 4.6, 3, '3E2A20', rot=('x', 24))
    k.at(-8.2, 10.8, -5.4, 3, 1.6, 5.4, '2A1C16', rot=('x', 24))


import places_crossing  # noqa: E402

places_crossing.draw(c)
