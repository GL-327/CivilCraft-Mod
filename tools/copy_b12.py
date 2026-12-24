"""Copy B12, The Maiden Voyage: the brochure's liner on a calm night sea. Navy and cream with a red waterline, brass on every rail and the lit portholes
down her side. Every picture of an item, every icon and the look of each creature is drawn by hand here; the four ores take their drawings from tools/oreforms.py."""

import math

import copykit
import places_voyage
from copykit import *  # noqa: F401,F403

c = Copy('b12')
c.world(sky=0x070B22, fog=0x0F1838, clouds=0x222E50, cloud_height=300, fog_start=150, fog_end=720, sun_at=180, daylight=0.34, stars=1.0, sunlight=0x7F98D8, light=0x1B2342,
        music='minecraft:music.game', particle='end_rod', chance=0.0004)
c.biome('night_sea', grass=0x6F9060, foliage=0x4F7248, water=0x17315A, sky=0x070B22, fog=0x0F1838, particle='end_rod', chance=0.0006, temp=0.75)
c.biome('painted_shoals', grass=0x7FA06A, foliage=0x5C8450, water=0x2C7080, sky=0x0A1230, fog=0x16315C, particle='glow', chance=0.0012, temp=0.78)
c.biome('quay_isles', grass=0x9DBA6A, foliage=0x6E9A50, water=0x1D3C60, sky=0x0B1030, fog=0x202C54, particle='white_ash', chance=0.002, temp=0.8)
c.biome('cigar_reach', grass=0x8A9A66, foliage=0x65804A, water=0x1A2A44, sky=0x14142A, fog=0x2B2B3C, fog_end=330, particle='campfire_cosy_smoke', chance=0.004, temp=0.8)

c.ground('voyage_ballast', 'speckle', 0x626A74, accent=0x8E969E, second=0x3C424A)
c.ground('voyage_teak', 'planks', 0xB8844C, accent=0x2A1E14, second=0xD8A468)
c.ground('voyage_shoal', 'sand', 0xD8D2BA, accent=0xF0ECDA, second=0xB4AE98)
c.ore('voyage_rivetite', 0xC08040, 'bar', 'lump', 'rod', host='voyage_ballast')
c.ore('voyage_portglass', 0x4FD0A0, 'ring', 'shards', 'disc', host='voyage_ballast')
c.ore('voyage_saloon_silver', 0xE8EEF4, 'drop', 'crust', 'plate', host='voyage_ballast')
c.ore('voyage_keelstone', 0x1C1E28, 'hook', 'beads', 'gem', host='voyage_ballast')


def _ring():
    """The boss's part: one great brass ring with three keys hung from it, an iron one, a brass one and a long one with a paper fob."""
    g = [['.'] * 16 for _ in range(16)]
    for y in range(0, 10):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 4.6)
            if 3.3 <= d <= 5.6:
                a = math.atan2(y - 4.6, x - 7.5)
                g[y][x] = '1' if -2.7 < a < -1.0 else '2' if a < 0.2 and a > -3.1 else '3'
    for x, ch, length in ((3, 'a', 5), (7, 'b', 6), (12, 'c', 5)):
        top = 9 if x != 7 else 10
        for y in range(top, top + length):
            g[y][x] = ch
        for dx in (-1, 0, 1):
            g[top][x + dx] = ch
        g[top + 1][x - 1] = ch
        g[top + 1][x + 1] = ch
        g[top + length - 1][x + 1] = ch
        g[top + length - 2][x + 1] = ch
        if length == 6:
            g[top + length - 3][x - 1] = ch
    g[12][13] = 'w'
    g[13][13] = 'w'
    g[14][13] = 'w'
    g[14][14] = 'w'
    return [''.join(r) for r in g]


c.icon('voyage_key_ring', 0xD9A441, _ring(), a=0x9CA4AE, b=0xE8C060, c=0xB88838, y=0x4A3C20, w=0xF4EEDC)


def _key():
    """A brass cabin key: a round bow, a long shank, two teeth and a white fob on a loop of string."""
    return [
        '................',
        '..2222..........',
        '.211112.........',
        '.21..12.........',
        '.21..12.........',
        '.211112.........',
        '..22222.........',
        '.....1222.......',
        '......1222......',
        '.......1222.....',
        '........1223....',
        '.....ww..1.23...',
        '.....ww...1.2...',
        '.....ww.........',
        '......s.........',
        '................']


c.icon('voyage_cabin_key', 0xE0B04A, _key(), w=0xF4EEDC, s=0x8C7A5A)


def _eel():
    """A black eel in an S, a pale belly along it, a small eye and a thin fin on the back."""
    g = [['.'] * 16 for _ in range(16)]
    for x in range(1, 15):
        y = 8.0 + 2.2 * math.sin((x - 1) * 0.97)
        for k in range(-1, 2):
            g[round(y) + k][x] = '1' if k == -1 else '2' if k == 0 else '4'
        if x % 2 == 0 and 3 < x < 13:
            g[round(y) - 2][x] = '3'
    g[round(8.0 + 2.6 * math.sin(0))][1] = 'e'
    g[round(8.0 + 2.6 * math.sin(0))][2] = '1'
    return [''.join(r) for r in g]


def _bream():
    return [
        '................',
        '................',
        '.......333......',
        '.....3322233....',
        '...2211111112...',
        '..211a1b1a1b12.3',
        '.21e1b1a1b1a1233',
        '.211a1b1a1b1a123',
        '.2111b1a1b1a12.3',
        '..221a1b1a1b2...',
        '....22111112....',
        '......22222.....',
        '................',
        '................',
        '................',
        '................']


def _herring():
    return [
        '................',
        '................',
        '................',
        '.......22.......',
        '....2221112.....',
        '..221111111122.3',
        '.21e11111111123.',
        '.2111aaaaa11.233',
        '..2211111111.23.',
        '....222111122...',
        '.......222......',
        '................',
        '................',
        '................',
        '................',
        '................']


def _cod():
    return [
        '................',
        '................',
        '.....22222......',
        '...221111122....',
        '..2111111111223.',
        '.211e1111mmm1123',
        '.2111111mm111123',
        '.211111111m1123.',
        '.2211111111123..',
        '..22211111123...',
        '....222222223...',
        '................',
        '................',
        '................',
        '................',
        '................']


c.icon('voyage_bilge_eel', 0x3C4A44, _eel(), e=0xE8E8D0, a=0x6C7C70)
c.icon('voyage_saloon_bream', 0xC4CCD6, _bream(), e=0x20242C, a=0x6C84B8, b=0xF4F6FA)
c.icon('voyage_gilt_herring', 0xE0B848, _herring(), e=0x2A2418, a=0xFFE9A0)
c.icon('voyage_moon_cod', 0xDCD8C8, _cod(), e=0x20242C, m=0xF8F4E0)


def _soup():
    """A cup of clear broth on a saucer: a gold line round the rim, a curved handle on the right and steam going up in two curls."""
    return [
        '................',
        '....s....s......',
        '.....s....s.....',
        '....s....s......',
        '....s...........',
        '..bbbbbbbbbb....',
        '..1111111111.cc.',
        '..11111111113.c3',
        '..21111111113.c3',
        '...2111111123cc.',
        '....22222223....',
        '..333333333333..',
        '.22222222222222.',
        '..333333333333..',
        '................',
        '................']


c.icon('voyage_consomme', 0xF4F0E4, _soup(), s=0xDDE6F0, b=0xC8883C, c=0xD8CFB8)


def _biscuit():
    """A square ship's biscuit with its holes in rows and one corner browned."""
    return [
        '................',
        '................',
        '..2222222222....',
        '.211111111112...',
        '.21a11a11a112...',
        '.2111111111112..',
        '.21a11a11a1112..',
        '.2111111111b12..',
        '.21a11a11a1bb2..',
        '.2111111111bb3..',
        '..2111111bbb33..',
        '..2233333333....',
        '................',
        '................',
        '................',
        '................']


c.icon('voyage_ships_biscuit', 0xD4B684, _biscuit(), a=0x6C5030, b=0xA87848)


brass = c.mat('cb12_brass', 'metal', 0xD9A441)
steel = c.mat('cb12_steel', 'metal', 0xA8B0BA)
navym = c.mat('cb12_navy', 'enamel', 0x1F3556)
creamm = c.mat('cb12_cream', 'enamel', 0xF0E8D0)
redm = c.mat('cb12_red', 'enamel', 0xB83A32)
blackm = c.mat('cb12_black', 'rock', 0x1E2028)
rope = c.mat('cb12_rope', 'wrap', 0xB8A27A)
glowm = c.mat('cb12_glow', 'energy', 0xFFE4A0)
smokem = c.mat('cb12_smoke', 'cloth', 0xDADCE0)
tealm = c.mat('cb12_teal', 'enamel', 0x2C7080)


@model('voyage_master_key', grip=(8, 1))
def master_key(m):
    """A key as long as an arm held point up: a round brass bow for a pommel, a wrapped grip, a collar and a long steel shank with the bit cut into one side."""
    m.ring(8, -7.2, 3.4, 1.3, 1.6, brass, segs=14)
    haft(m, -4, 5.4, 1.8, 'wood_oak', rope, [(-3, 3.5)], cap=brass)
    m.box(5.4, 5.4, 6.8, 10.6, 7.0, 9.2, brass)
    m.box(6.9, 7.0, 7.2, 9.1, 27, 8.8, steel)
    for k, y in enumerate((16, 20, 24)):
        m.box(9.1, y, 7.2, 9.1 + (3.2 if k != 1 else 2.0), y + 2.4, 8.8, steel)
    m.box(9.1, 26.5, 7.2, 11.4, 27.5, 8.8, steel)
    m.box(7.4, 8, 7.0, 8.6, 15, 9.0, brass)
    m.box(7.5, 27, 7.4, 8.5, 29, 8.6, brass)


@model('voyage_dinner_gong', grip=(8, 0), motion='hammer')
def dinner_gong(m):
    """A brass gong disc on a short turned handle, a thick gilt rim, a boss in the middle and a padded mallet head against it."""
    haft(m, -9, 14, 1.7, 'wood_oak', rope, [(-7, -1)], cap=brass)
    m.rod(8, 12, 15, 2.6, brass)
    m.box(3.0, 16.4, 7.0, 13.0, 25.6, 9.0, brass)
    m.box(5.0, 14.8, 7.0, 11.0, 27.2, 9.0, brass)
    m.box(4.0, 15.6, 7.4, 12.0, 26.4, 8.6, creamm)
    m.box(6.0, 18.4, 8.8, 10.0, 23.6, 9.6, brass)
    m.box(7.0, 19.6, 9.4, 9.0, 22.4, 10.0, glowm, glow=True)
    m.box(12.6, 18.0, 7.2, 15.8, 22.4, 8.8, redm)
    m.rod(14.2, 13, 18, 0.9, 'wood_oak')


@model('voyage_boat_hook', grip=(8, 6), motion='polearm')
def boat_hook(m):
    """A long varnished pole with rope binding, a brass cap and a brass boat hook: a spike with a curved hook turned out from its foot."""
    haft(m, -10, 20, 1.5, 'wood_oak', rope, [(-6, 2), (8, 12)], cap=brass, bands=(15,), band=brass)
    m.rod(8, 20, 22, 2.2, brass)
    m.spike(8, 22, 8, 30, 1.4, brass, depth=1.4, steps=5)
    m.arc(11.0, 23.4, 3.0, 270, 90, 1.0, 1.2, brass)
    m.box(7.4, 17, 7.2, 8.6, 19, 8.8, redm)


@model('voyage_signal_lamp', grip=(8, 0), motion='staff')
def signal_lamp(m):
    """A signal lamp on a pole: a steel barrel lying across the top with a round lit lens at each end, shutter slats over the front, a brass hood and a lantern handle."""
    haft(m, -9, 14, 1.6, 'wood_oak', rope, [(-8, -3), (6, 12)], cap=steel)
    m.box(7.0, 11, 7.0, 9.0, 15, 9.0, brass)
    m.box(4.6, 15, 1.6, 11.4, 22.4, 13.4, steel)
    m.box(4.0, 14.4, 1.2, 12.0, 15.4, 13.8, brass)
    m.box(4.0, 22.0, 1.2, 12.0, 23.0, 13.8, brass)
    m.box(5.4, 16.2, 0.6, 10.6, 21.4, 1.6, glowm, glow=True)
    m.box(5.4, 16.2, 13.4, 10.6, 21.4, 14.4, glowm, glow=True)
    for y in (17.0, 18.6, 20.2):
        m.box(5.0, y, 0.2, 11.0, y + 0.5, 0.9, blackm)
    m.arc(8, 25, 2.2, 0, 180, 0.8, 0.8, brass)
    m.box(6.8, 22.4, 6.4, 9.2, 23.4, 9.6, brass)


bow('voyage_line_thrower', navym, steel, brass, accent=redm, length=30, style='recurve', string='white_wool')
pickaxe('voyage_chipping_pick', steel, 'wood_oak', rope, accent=brass, length=22, style='mattock')
toolaxe('voyage_deck_axe', redm, 'wood_oak', rope, accent=steel, length=21, style='felling')
shovel('voyage_coal_shovel', blackm, 'wood_oak', rope, length=24, style='scoop')
hoe('voyage_planter_hoe', steel, 'wood_birch', rope, accent=brass, length=24, style='hoe')
fishing_rod('voyage_rail_rod', 'wood_bamboo', rope, creamm, accent=brass, length=36, style='reel')


@model('voyage_deck_plan', kind='block')
def deck_plan(m):
    """A deck plan folded in three like a concertina: cream panels at slight angles, a navy ship's outline and rows of small cabin squares across each, and a red tick on the middle one."""
    for k, (x0, z0) in enumerate(((1.6, 6.2), (5.9, 7.0), (10.2, 6.2))):
        m.box(x0, 1.5, z0, x0 + 4.4, 14.5, z0 + 0.7, creamm)
        m.box(x0 + 0.3, 11.4, z0 + 0.7, x0 + 4.1, 12.0, z0 + 0.95, navym)
        m.box(x0 + 0.3, 3.0, z0 + 0.7, x0 + 4.1, 3.6, z0 + 0.95, navym)
        for y in (5.0, 7.0, 9.0):
            for x in (0.6, 2.2):
                m.box(x0 + x, y, z0 + 0.7, x0 + x + 1.0, y + 1.0, z0 + 0.9, tealm)
    m.box(7.2, 7.2, 7.8, 8.8, 8.8, 8.0, redm)


@model('voyage_ticket', kind='block')
def ticket(m):
    """A cream card ticket with a perforated end, a red number block, a navy stripe and a punched hole."""
    m.box(3.5, 1.5, 7.4, 12.5, 14.5, 8.6, creamm)
    m.box(3.5, 10, 8.6, 12.5, 12, 9.0, navym)
    m.box(5, 4.5, 8.6, 11, 8.5, 9.0, redm)
    for k in range(4):
        m.box(3.5, 1.5 + k * 3.4, 7.0, 4.3, 2.5 + k * 3.4, 7.4, creamm)
    m.box(10, 12.6, 8.6, 11.4, 13.8, 9.2, blackm)


@model('voyage_whistle_cord', kind='block')
def whistle_cord(m):
    """A loop of braided cord with a brass whistle hung from it: a short tube with a mouthpiece, a slot and a ring."""
    m.arc(8, 12, 5.2, 20, 340, 0.9, 0.9, rope)
    m.box(5.0, 3.4, 6.8, 11.0, 6.4, 9.2, brass)
    m.box(10.4, 3.9, 7.2, 13.6, 5.9, 8.8, brass)
    m.box(6.5, 6.4, 7.4, 9.0, 7.0, 8.6, blackm)
    m.ring(8, 8.6, 1.2, 0.5, 0.5, brass, segs=8)


@model('voyage_liner_helmet', kind='worn', gui=ICON_VIEW)
def funnel_cap(m):
    """A funnel for a helmet: a navy band, a tall red funnel that narrows to a black mouth with a white stripe round it, and a plume of painted smoke standing off the back in round lobes."""
    m.box(1.6, 2.4, 1.6, 14.4, 4.6, 14.4, navym)
    m.box(2.6, 4.6, 2.6, 13.4, 8.4, 13.4, navym)
    m.box(3.0, 8.4, 3.4, 13.0, 14.0, 12.6, redm)
    m.box(3.6, 14.0, 4.0, 12.4, 17.0, 12.0, redm)
    m.box(3.4, 11.6, 3.2, 12.6, 12.8, 12.8, creamm)
    m.box(3.2, 17.0, 3.8, 12.8, 18.4, 12.2, blackm)
    m.box(4.2, 18.4, 4.8, 11.8, 19.0, 11.2, blackm)
    m.box(2.6, 4.9, 1.2, 13.4, 8.0, 2.4, blackm)
    m.box(4.0, 5.4, 0.8, 12.0, 7.4, 1.4, glowm, glow=True)
    for k, (y, z, s) in enumerate(((19.4, 8.0, 3.0), (21.4, 10.4, 3.8), (22.6, 13.6, 4.2), (22.0, 17.0, 3.6), (20.4, 19.8, 2.8))):
        m.box(8 - s, y, z - s * 0.5, 8 + s, y + s, z + s * 0.5 + 1.2, smokem if k % 2 == 0 else creamm)


@model('voyage_liner_chestplate', kind='worn', gui=ICON_VIEW)
def porthole_plate(m):
    """A navy torso with three lit portholes in brass rings down the middle of the chest, a cream rail standing round the shoulders on little posts, red at the waist and a brass-trimmed cuff on each arm."""
    m.box(3.6, 2.6, 5.2, 12.4, 12.6, 10.8, navym)
    m.box(3.4, 2.6, 4.9, 12.6, 3.8, 11.1, redm)
    for y in (4.6, 7.0, 9.4):
        m.box(6.6, y, 4.5, 9.4, y + 2.0, 5.3, brass)
        m.box(7.0, y + 0.4, 4.2, 9.0, y + 1.6, 4.7, glowm, glow=True)
    for x0, x1 in ((0.2, 4.2), (11.8, 15.8)):
        m.box(x0, 4, 5, x1, 12.4, 11, navym)
        m.box(x0 - 0.2, 4, 4.8, x1 + 0.2, 5.4, 11.2, creamm)
    m.box(1.4, 12.6, 4.2, 14.6, 13.4, 4.8, creamm)
    m.box(1.4, 12.6, 11.2, 14.6, 13.4, 11.8, creamm)
    m.box(1.4, 12.6, 4.2, 2.0, 13.4, 11.8, creamm)
    m.box(14.0, 12.6, 4.2, 14.6, 13.4, 11.8, creamm)
    for x, z in ((1.4, 4.2), (14.0, 4.2), (1.4, 11.2), (14.0, 11.2), (7.7, 4.2)):
        m.box(x, 11.0, z, x + 0.6, 12.6, z + 0.6, brass)
    m.box(3.2, 4, 10.8, 12.8, 12.4, 12.4, navym)
    m.box(5.8, 6, 12.4, 10.2, 11, 12.8, creamm)


icons('voyage_liner', pieces=('leggings', 'boots'), main=navym, trim=creamm, dark=blackm, accent=redm, lit=glowm, legs='full', boots='boots')


@armor('voyage_liner')
def liner(s):
    """Navy plate with cream at the shoulders and a red waterline round the waist and knees. Three lit portholes in brass run down the chest. The helmet is a red and black funnel with a cream stripe."""
    s.ramp('navy', ['3C5C8C', '1F3556', '152540', '0C1830'], 'NnMm')
    s.ramp('cream', ['FFF8E4', 'F0E8D0', 'CFC4A4', '9C9276'], 'CcEe')
    s.ramp('red', ['E0584A', 'B83A32', '8C2822', '5C1814'], 'RrQq')
    s.ramp('brass', ['FFE08A', 'D9A441', 'A06E20', '603E10'], 'GgHh')
    s.ramp('black', ['5A5E6A', '2E3038', '1E2028', '101218'], 'KkJj')
    s.dot('L', 0xFFEFB0)
    h = s.head
    h.shade('red')
    h.map('f', ['KkKKKKkK', 'RrRRRRrR', 'CcCCCCcC', 'RrRRRRrR', 'NnNNNNnN', 'NnNNNNnN', '........', '........'])
    h.map('r', ['KkKKKKkK', 'RrRRRRrR', 'CcCCCCcC', 'RrRRRRrR', 'NnNNNNnN', 'NnNNNNnN', '........', '........'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['KkKKKKkK', 'RrRRRRrR', 'CcCCCCcC', 'RrRRRRrR', 'NnNNNNnN', 'NnNNNNnN', 'NnNNNNnN', 'NnNNNNnN'])
    h.map('t', ['RrRRRRrR', 'RKKKKKKR', 'RKJJJJKR', 'RKJJJJKR', 'RKJJJJKR', 'RKJJJJKR', 'RKKKKKKR', 'RqRRRRqR'])
    s.hat.map('f', ['........'] * 8)
    b = s.body
    b.shade('navy')
    b.map('f', ['CcCCCCcE', 'NnNNNNnM', 'NnGLLGnM', 'NnGLLGnM', 'NnNNNNnM', 'NnNNNNnM', 'NnGLLGnM', 'NnGLLGnM', 'NnNNNNnM', 'NnGLLGnM', 'NnGLLGnM', 'RrRRRRrQ'])
    b.map('b', ['CcCCCCcE', 'NnNNNNnM', 'NnNNNNnM', 'NnNKKNnM', 'NnNKKNnM', 'NnNKKNnM', 'NnNKKNnM', 'NnNKKNnM', 'NnNNNNnM', 'NnNNNNnM', 'NnNNNNnM', 'RrRRRRrQ'])
    for face in 'rl':
        b.map(face, ['CcCe', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'RrRq'])
    b.map('t', ['CcCCCCcE', 'CcCCCCcE', 'CcCCCCcE', 'EeEEEEeE'])
    a = s.arm
    a.shade('navy')
    for face in 'frbl':
        a.map(face, ['CcCe', 'CcCe', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'GgGh', 'CcCe', 'GgGh', 'KkJj'])
    a.map('t', ['CcCe', 'CcCe', 'CcCe', 'EeEe'])
    w = s.waist
    w.shade('navy')
    for face in 'fb':
        w.map(face, ['RrRRRRrQ', 'GgGGGGgH', 'NnNNNNnM', 'NnNNNNnM', 'NnNNNNnM', 'KkKKKKkJ'], y=6)
    for face in 'rl':
        w.map(face, ['RrRq', 'GgGh', 'NnNm', 'NnNm', 'NnNm', 'KkJj'], y=6)
    g = s.leg
    g.shade('navy')
    for face in 'frbl':
        g.map(face, ['NnNm', 'NnNm', 'NnNm', 'NnNm', 'NnNm', 'RrRq', 'RrRq', 'NnNm', 'NnNm', 'NnNm', 'KkJj', 'KkJj'])
    f = s.foot
    f.shade('navy')
    for face in 'frbl':
        f.map(face, ['NnNm', 'NnNm', 'CcCe', 'KkJj', 'KkJj', 'JjJj'], y=6)
    f.map('u', ['JjjJ', 'JjjJ', 'JjjJ', 'JjjJ'])


@humanoid('voyage_steward')
def steward_look(s):
    """A steward: a white mess jacket buttoned in brass, black trousers and a bow tie, a silver cloche over a tray held up on one hand and a folded napkin on the other arm."""
    s.ramp('white', ['FFFFFF', 'E8EAEE', 'BEC2CC', '8E94A2'], 'WwXx')
    s.ramp('black', ['5A5E6A', '2E3038', '1E2028', '101218'], 'KkJj')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhU')
    s.cover('white')
    s.body.vline('f', 3, 0, 12, 'K').vline('f', 4, 0, 12, 'K').rect('f', 2, 2, 6, 3, 'K')
    s.body.rect('f', 3, 4, 4, 4, 'H').rect('f', 3, 7, 4, 7, 'H')
    s.arm.shade('white', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('black')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'K').rect('f', 5, 3, 7, 4, 'K').hline('f', 6, 2, 6, 'U')
    k = s.kit
    k.at(0, 4.2, 0, 8.4, 1.2, 8.4, 'F4F2EC')
    k.at(5.8, -1.0, 4.4, 8.0, 0.6, 8.0, 'C8CED6')
    k.at(5.8, 0.4, 4.4, 5.6, 2.6, 5.6, 'DDE3EA')
    k.at(5.8, 2.0, 4.4, 1.0, 0.8, 1.0, 'F0C060')
    k.at(-5.6, -1.0, 2.0, 1.4, 6.0, 4.0, 'FFFFFF')


@humanoid('voyage_stoker')
def stoker_look(s):
    """A stoker: bare arms black with coal, a vest the colour of old flannel with a red kerchief, a flat cap and a long shovel carried over one shoulder."""
    s.ramp('vest', ['C8B890', 'A89870', '786C4A', '4A402A'], 'VvOo')
    s.ramp('coal', ['5A5A5E', '36363A', '222226', '121216'], 'KkJj')
    s.ramp('skin', ['9A7E68', '7A604C', '584030'], 'HhU')
    s.ramp('trou', ['5C5448', '443E34', '2C2822'], 'TtP')
    s.cover('vest')
    s.body.rect('f', 0, 0, 8, 12, 'V').rect('f', 2, 0, 5, 2, 'K').rect('f', 1, 6, 3, 8, 'K').rect('f', 5, 9, 7, 11, 'K')
    s.arm.shade('coal', tone=1)
    s.arm.rect('f', 0, 0, 4, 3, 'V').rect('f', 0, 9, 4, 12, 'K')
    s.leg.shade('trou')
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 8, 'K').rect('f', 2, 3, 3, 4, 'V').rect('f', 5, 3, 6, 4, 'V').hline('f', 6, 2, 6, 'H')
    k = s.kit
    k.at(0, 4.4, 0, 9.6, 1.6, 9.6, '3A3C44')
    k.at(0, 4.4, 4.0, 9.6, 0.6, 3.0, '2A2C32')
    k.at(5.2, -4.0, -1.6, 0.7, 14.0, 0.7, '8A6A40')
    k.at(5.2, 4.0, -1.6, 4.4, 5.6, 0.7, '2C2E34')
    k.at(0, 3.0, 4.0, 8.4, 1.4, 0.6, 'C23A30')


@humanoid('voyage_bandsman')
def bandsman_look(s):
    """A bandsman: a navy tunic frogged across with gold braid, a tall shako with a white plume and a gold cord, and a big brass horn wound round the body with its bell before the face."""
    s.ramp('navy', ['3C5C8C', '1F3556', '152540', '0C1830'], 'NnMm')
    s.ramp('gold', ['FFE08A', 'D9A441', 'A06E20', '603E10'], 'GgQq')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhU')
    s.ramp('trou', ['EDEDF2', 'C8CAD4', '9094A4'], 'TtP')
    s.cover('navy')
    s.body.rect('f', 0, 2, 8, 3, 'G').rect('f', 0, 5, 8, 6, 'G').rect('f', 0, 8, 8, 9, 'G').vline('f', 3, 0, 12, 'Q').vline('f', 4, 0, 12, 'Q')
    s.arm.shade('navy', tone=1)
    s.arm.rect('f', 0, 0, 4, 2, 'G').rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('trou')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N').hline('f', 6, 2, 6, 'U')
    k = s.kit
    k.at(0, 6.2, 0, 8.4, 5.6, 8.4, '1F3556')
    k.at(0, 9.4, 0, 9.0, 0.8, 9.0, 'D9A441')
    k.at(0, 4.2, 0, 9.6, 1.0, 9.6, 'D9A441')
    k.at(0, 11.4, -0.4, 1.6, 4.6, 1.6, 'F4F4F0')
    k.at(0, 5.0, 3.0, 9.0, 0.5, 9.0, '151D32')
    k.at(0, -4.0, 5.4, 7.0, 6.0, 1.2, 'D9A441')
    k.at(0, -4.0, 6.2, 5.0, 4.0, 1.0, 'FFE08A')
    k.at(4.4, -2.0, 2.0, 2.0, 5.0, 8.0, 'B88838')


@humanoid('voyage_master_at_arms')
def officer_look(s):
    """The master at arms: a double breasted navy coat in two rows of brass buttons, a white topped peaked cap with a gold badge, a silver whistle on a chain and a lantern in the hand."""
    s.ramp('navy', ['3C5C8C', '1F3556', '152540', '0C1830'], 'NnMm')
    s.ramp('gold', ['FFE08A', 'D9A441', 'A06E20', '603E10'], 'GgQq')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhU')
    s.cover('navy')
    s.body.vline('f', 2, 1, 10, 'G').vline('f', 5, 1, 10, 'G').rect('f', 3, 0, 4, 4, 'N').hline('f', 2, 3, 4, 'Q')
    s.arm.shade('navy', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H').rect('f', 0, 6, 4, 7, 'G')
    s.leg.shade('navy')
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 2, 'N').rect('f', 1, 3, 3, 4, 'Q').rect('f', 5, 3, 7, 4, 'Q').hline('f', 6, 2, 6, 'U')
    k = s.kit
    k.at(0, 4.4, 0, 9.4, 1.4, 9.4, '1F3556')
    k.at(0, 5.6, 0, 9.4, 1.0, 9.4, 'F4F4F0')
    k.at(0, 4.4, 4.8, 9.4, 0.6, 3.0, '0C1830')
    k.at(0, 4.8, 4.2, 2.0, 1.4, 0.6, 'D9A441')
    k.at(5.6, -4.4, 2.4, 2.6, 3.4, 2.6, '3C3C44')
    k.at(5.6, -2.2, 2.4, 1.6, 1.4, 1.6, 'FFE4A0', glow=True)
    k.at(5.6, -6.4, 2.4, 3.2, 0.8, 3.2, 'D9A441')


places_voyage.draw(c)
