"""Copy A8, Outlook Fine: made from a forecast that said fine. A sun that does not move in a sky that is too blue. Navy and cream stripes, coral and brass."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a8')
c.world(sky=0x2FA4FF, fog=0xC4E8FF, clouds=0xFFFFFF, cloud_height=300, fog_end=380, sun_at=0, daylight=1.0, stars=0.0, sunlight=0xFFFFF0, light=0x39464F,
        music='minecraft:music.game', particle='end_rod', chance=0.001)
c.biome('promenade_sands', grass=0xBFE06A, water=0x3FD0E8, sky=0x2AA0FF, fog=0xCDEBFF, particle='end_rod', chance=0.002, temp=0.9)
c.biome('chalk_downs', grass=0x9ADB4C, foliage=0x7FCB3C, water=0x3AB8E8, sky=0x2C9CFF, fog=0xD4EEFF, particle='cherry_leaves', chance=0.002, temp=0.8)
c.biome('bright_shallows', grass=0xBFE06A, water=0x40E0F0, sky=0x28A8FF, fog=0xD8F2FF, particle='cloud', chance=0.001, temp=0.9)
c.biome('isobar_heights', grass=0xB0D8A0, water=0x4AB0E8, sky=0x2C98F0, fog=0xE0F0FF, particle='white_ash', chance=0.003, temp=0.5)

c.ground('bright_sand', 'sand', 0xF2E2A4, accent=0xFFF3C4)
c.ground('fair_chalk', 'strata', 0xF1EFE4, accent=0xD9D6C8, second=0xFFFFFF)
c.ground('contour_stone', 'lines', 0xC9DCE6, accent=0x4C8FBF)
c.ground('deck_plank', 'planks', 0xC99A62, accent=0x8E6A3E)
c.ore('sunbleach', 0xF2D56B, 'clump', 'lump', 'ingot', host='fair_chalk')
c.ore('cloudless', 0x56B6F5, 'ring', 'beads', 'gem', host='contour_stone')
c.ore('sunspot', 0xFF9A3C, 'star', 'curl', 'disc', host='bright_sand')
c.ore('stormglass', 0x7C8796, 'eye', 'crust', 'shard', host='contour_stone')


def sun_rows():
    rows = []
    for y in range(16):
        row = ''
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            ch = '.'
            if d <= 4.3:
                ch = str(max(1, min(4, 1 + int((dx + dy) / 6 + 1.2))))
                if (x, y) in ((6, 6), (9, 6)) or (y == 9 and 6 <= x <= 9) or (y == 8 and x in (5, 10)):
                    ch = 'k'
            elif 5.4 <= d <= 7.4:
                for k in range(8):
                    diff = abs((ang - k * math.pi / 4 + math.pi) % (2 * math.pi) - math.pi)
                    if diff < (0.2 if k % 2 == 0 else 0.13):
                        ch = '3'
            row += ch
        rows.append(row)
    return rows


c.icon('sun_sticker', 0xFFD23C, sun_rows(), k=0x7A3A10)
c.food('seaside_rock', 'skewer', 0xF06A8C, a=0xFFFFFF, b=0xC03A5C, c=0x7A2A3A)
c.food('warm_lemonade', 'flask', 0xF4E26A, a=0xFFF59A, b=0xFFFFFF, c=0xB8A030)

navy = c.mat('ca08_navy', 'cloth', 0x2E5FB8)
cream = c.mat('ca08_cream', 'cloth', 0xF4EBD2)
coral = c.mat('ca08_coral', 'cloth', 0xE8604C)
brass = c.mat('ca08_brass', 'metal', 0xD8B050)
sunm = c.mat('ca08_sun', 'energy', 0xFFD84A)
skym = c.mat('ca08_sky', 'enamel', 0x56B8F8)
sandm = c.mat('ca08_sand', 'clay', 0xE8D49A)
tin = c.mat('ca08_tin', 'metal', 0xC8D2D8)
straw = c.mat('ca08_straw', 'wrap', 0xE8CC7A)


@model('furled_brolly', grip=(8, 1), motion='dagger')
def furled_brolly(m):
    """A furled umbrella: a crook handle, a brass collar and a canopy rolled tight into stripes with a strap round it and a brass tip."""
    haft(m, -6, 6, 1.6, 'wood_dark_oak', brass, [(-5, -2)])
    m.arc(5.8, -6.0, 2.2, 180, 360, 1.5, 1.5, 'wood_dark_oak')
    m.box(6.9, 6, 6.9, 9.1, 7.8, 9.1, brass)
    marks = [(7.8, 11, 1.5, 2.6), (11, 14.2, 2.6, 3.1), (14.2, 17.4, 3.1, 2.9), (17.4, 20.6, 2.9, 2.4), (20.6, 23.8, 2.4, 1.8), (23.8, 27, 1.8, 1.1), (27, 29.5, 1.1, 0.5)]
    for i, (y0, y1, r0, r1) in enumerate(marks):
        m.cone(8, y0, y1, r0, r1, navy if i % 2 == 0 else cream, steps=1, facets=8)
    m.box(4.6, 13.2, 4.6, 11.4, 14.2, 11.4, coral)
    m.box(7.3, 13.4, 3.9, 8.7, 14.0, 4.6, brass)
    m.cone(8, 29.5, 31.8, 0.6, 0.15, brass, steps=2)


@model('windsock_lance', grip=(8, 6), motion='polearm')
def windsock_lance(m):
    """A pole with brass bands, a spear point and a windsock held out straight on a frame, striped and filling."""
    m.box(7.2, -12, 7.2, 8.8, 24, 8.8, 'wood_birch')
    for y in (-8, 0, 8, 16):
        m.box(6.8, y, 6.8, 9.2, y + 1, 9.2, brass)
    m.cone(8, 24, 31, 1.0, 0.1, tin, steps=3)
    m.box(7.4, 17.4, 7.4, 8.6, 18.4, 8.6, brass)
    m.box(8, 20.2, 4.8, 9.2, 21, 11.2, brass)
    m.box(8, 27.6, 4.8, 9.2, 28.4, 11.2, brass)
    m.box(8, 20.2, 4.8, 9.2, 28.4, 5.6, brass)
    m.box(8, 20.2, 10.4, 9.2, 28.4, 11.2, brass)
    for i in range(6):
        r = 3.6 - i * 0.5
        m.box(9.2 + i * 3, 24 - r, 8 - r, 12.2 + i * 3, 24 + r, 8 + r, coral if i % 2 == 0 else cream)
    m.box(7.4, -14, 7.4, 8.6, -12, 8.6, tin)


bow('kite_bow', skym, 'wood_bamboo', brass, accent=coral, glow=None, length=36, style='recurve', string='white_wool')


@model('bucket_mace', grip=(8, 0), motion='hammer')
def bucket_mace(m):
    """A spade for a handle and an upturned bucket for a head, wide mouth down with the sand still in it and a loop of wire across the base."""
    haft(m, -8, 14, 1.7, 'wood_birch', coral, [(-7, -4)], cap=skym)
    m.box(6.2, -13, 7.2, 9.8, -8, 8.8, skym)
    m.cone(8, 14, 26, 5.6, 3.6, coral, steps=4, facets=10)
    m.cone(8, 14, 15.4, 6.0, 6.0, cream, steps=1, facets=10)
    m.cone(8, 19, 20.6, 5.0, 4.8, navy, steps=1, facets=10)
    m.arc(8, 26, 3.2, 0, 180, 0.8, 0.8, brass)
    for x, z in ((4.6, 7), (9.8, 5.4), (7, 10.6), (11.4, 9.6)):
        m.box(x, 12.4, z, x + 1.2, 14, z + 1.2, sandm)


@model('weather_pointer', grip=(8, -4), motion='staff')
def weather_pointer(m):
    """A telescopic pointer: three sections, brass at each join, and a felt sun and a felt cloud stuck to the end."""
    m.rod(8, -14, 6, 1.5, tin)
    m.rod(8, 6, 17, 1.1, tin)
    m.rod(8, 17, 26, 0.8, tin)
    for y in (6, 17):
        m.box(7.0, y - 0.4, 7.0, 9.0, y + 0.8, 9.0, brass)
    m.box(7.2, -14, 7.2, 8.8, -9, 8.8, coral)
    m.box(6.6, 26, 7.2, 9.4, 28.8, 8.8, sunm, glow=True)
    for box in ((7.6, 29, 7.4, 8.4, 31.2, 8.6), (7.6, 23.8, 7.4, 8.4, 26, 8.6), (4.2, 26.8, 7.4, 6.6, 28, 8.6), (9.4, 26.8, 7.4, 11.8, 28, 8.6),
                (5.2, 29, 7.4, 6.4, 30.2, 8.6), (9.6, 29, 7.4, 10.8, 30.2, 8.6), (5.2, 24.4, 7.4, 6.4, 25.6, 8.6), (9.6, 24.4, 7.4, 10.8, 25.6, 8.6)):
        m.box(*box, sunm, glow=True)
    m.box(10, 19, 7.3, 14.4, 20.6, 8.7, cream)
    m.box(11, 20.6, 7.3, 13.4, 22, 8.7, cream)


pickaxe('barometer_pick', 'steel', 'wood_birch', brass, accent=cream, length=22, style='straight')
toolaxe('pier_axe', 'steel', 'wood_dark_oak', navy, accent=cream, length=21, style='felling')
shovel('castle_spade', skym, 'wood_birch', coral, length=22, style='square')
hoe('beach_rake', 'steel', 'wood_birch', coral, length=24, style='hoe')
fishing_rod('pier_rod', 'wood_bamboo', cream, brass, accent=coral, length=36, style='reel')


@model('cream_tin', kind='block')
def cream_tin(m):
    m.cone(8, 1, 7, 5.4, 5.4, tin, steps=1, facets=12)
    m.cone(8, 7, 8.6, 5.8, 5.8, skym, steps=1, facets=12)
    m.box(6.4, 8.6, 6.4, 9.6, 8.9, 9.6, sunm, glow=True)
    m.box(4.6, 3, 4.6, 11.4, 4.4, 11.4, navy)


@model('pocket_glass', kind='block')
def pocket_glass(m):
    m.cone(8, 1, 3.6, 5.2, 5.2, brass, steps=1, facets=14)
    m.cone(8, 3.6, 4.2, 4.4, 4.4, cream, steps=1, facets=14)
    m.box(7.7, 4.2, 5.2, 8.3, 4.6, 8.3, coral)
    for x, z in ((8, 4), (8, 12), (4, 8), (12, 8)):
        m.box(x - 0.3, 4.2, z - 0.3, x + 0.3, 4.5, z + 0.3, navy)
    m.box(7.3, 3, 12.4, 8.7, 4.4, 14, brass)


@model('folding_deckchair', kind='block')
def folding_deckchair(m):
    for x in (3.4, 11.6):
        m.box(x, 1, 11, x + 1, 7, 12, 'wood_dark_oak')
        m.box(x, 1, 3, x + 1, 3, 4, 'wood_dark_oak')
        m.box(x, 7, 5, x + 1, 7.8, 12, 'wood_dark_oak')
        m.box(x, 3, 3, x + 1, 13, 4, 'wood_dark_oak')
    m.box(4.4, 5, 4, 11.6, 5.6, 11, navy)
    for i in range(4):
        m.box(4.4, 5.6 + i * 1.9, 3.4, 11.6, 7.5 + i * 1.9, 4.2, navy if i % 2 == 0 else cream)


@model('deckchair_helmet', kind='worn', gui=ICON_VIEW)
def deckchair_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 12.4, 15.2, straw)
    m.box(2.0, 12.2, 2.0, 14.0, 18, 14.0, straw)
    m.box(1.8, 12.2, 1.8, 14.2, 14.0, 14.2, navy)
    m.box(-4, 11, -4, 20, 12.2, 20, straw)
    m.box(-4, 10.2, -4, 20, 11, -2.8, straw)
    m.box(3, 7.2, 0.5, 13, 9.4, 0.9, 'black_concrete')
    m.box(4, 7.6, 0.3, 5.6, 8.8, 0.7, skym, glow=True)
    m.box(10.4, 7.6, 0.3, 12, 8.8, 0.7, skym, glow=True)
    m.box(10.5, 13.4, 1.4, 13.2, 15.2, 2.4, coral)


@model('deckchair_chestplate', kind='worn', gui=ICON_VIEW)
def deckchair_chestplate(m):
    for i in range(5):
        y = 2.6 + i * 2.08
        m.box(4, y, 5.4, 12, y + 2.08, 10.6, navy if i % 2 == 0 else cream)
    m.box(3.8, 2.4, 5.2, 12.2, 3.2, 10.8, coral)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0 + 0.2, 8.6, 5.4, x1 - 0.2, 13.4, 10.6, navy)
        m.box(x0, 8.6, 5.2, x1, 9.8, 10.8, cream)
    m.box(5.4, 12.6, 5.2, 7.2, 14, 10.8, cream)
    m.box(8.8, 12.6, 5.2, 10.6, 14, 10.8, cream)
    m.bar(4.4, 11.8, 11.6, 4.2, 1.8, 0.6, coral, zc=5.0)
    m.box(8.6, 4.6, 5.0, 11, 7.2, 5.4, navy)
    m.box(9.4, 7.2, 5.1, 10.2, 9.4, 5.4, coral)
    for j in range(6):
        m.box(5 + j, 3, 10.6, 6 + j, 13, 11.6, navy if j % 2 == 0 else cream)


icons('deckchair', pieces=('leggings', 'boots'), main=cream, trim=coral, dark=navy, accent=navy, legs='wraps', boots='sandals')


@armor('deckchair')
def deckchair(s):
    """Striped canvas worn as a tunic with short sleeves, rolled trousers and sandals under a wide straw hat with dark glasses. Behind
    the shoulders a windbreak hangs straight down, striped the same, with a bunting hem."""
    s.ramp('navy', ['6D9AF0', '3F6FD0', '2B4FA6', '1C3578'], 'NnuU')
    s.ramp('cream', ['FFF8E4', 'F0E4C0', 'D4C294'], 'CcK')
    s.ramp('coral', ['FF8A70', 'E4604A', 'B03E32'], 'RrQ')
    s.ramp('straw', ['F6DC8E', 'D8B860', 'A88A3C'], 'SsT')
    s.ramp('wood', ['9A7248', '745230', '4A3220'], 'WwO')
    s.dot('D', 0x20242C)
    s.dot('Y', 0x9EDCFF)

    def canvas(x, y, width=8):
        return ('N' if y % 4 else 'n') if (x // 2) % 2 == 0 else ('C' if y % 4 else 'c')

    h = s.head
    h.shade('straw')
    for face in 'frlb':
        h.rect(face, 0, 3, 8, 8, None)
    h.rect('f', 0, 4, 3, 5, 'D')
    h.rect('f', 5, 4, 8, 5, 'D')
    h.rect('f', 3, 4, 5, 5, 'u')
    h.put('f', 1, 4, 'Y')
    h.put('f', 6, 4, 'Y')
    for face in 'frlb':
        h.rect(face, 0, 2, 8, 3, 'n')
    for face in 'frlb':
        s.hat.rect(face, 0, 1, 8, 3, 'S')
        s.hat.hline(face, 3, 0, 7, 's')
    s.hat.rect('t', 0, 0, 8, 8, 'S')
    s.hat.put('f', 6, 2, 'R')

    b = s.body
    b.shade('cream')
    for face in 'fb':
        b.map(face, [''.join(canvas(x, y) for x in range(8)) for y in range(12)])
    for face in 'rl':
        b.map(face, [''.join('N' if y % 2 else 'n' for x in range(4)) for y in range(12)])
    b.rect('f', 0, 11, 8, 12, 'R')
    b.rect('f', 5, 6, 7, 9, 'W')
    b.put('f', 5, 6, 'O')
    b.rect('t', 0, 0, 8, 4, 'C')
    a = s.arm
    a.shade('navy')
    for face in 'frbl':
        a.map(face, [''.join('N' if (x // 2 + y // 2) % 2 == 0 else 'C' for x in range(4)) for y in range(6)] + ['RRRR'] + ['.' * 4] * 5)
    a.rect('t', 0, 0, 4, 4, 'C')
    w = s.waist
    w.shade('cream')
    for face in 'fb':
        w.map(face, ['RrRrRrRr', 'CccCCccC', 'CccCCccC', 'CcccccCC', 'RRRRRRRR', 'NnNnNnNn'], y=6)
    for face in 'rl':
        w.map(face, ['RrRr', 'CccC', 'CccC', 'CccC', 'RRRR', 'NnNn'], y=6)
    g = s.leg
    g.shade('cream')
    for face in 'frbl':
        g.map(face, ['CccC'] * 5 + ['RRRR', 'rrrr'] + ['.' * 4] * 5)
    f = s.foot
    f.shade('wood')
    for face in 'frbl':
        f.map(face, ['.' * 4] * 3 + ['RRRR', '....', 'RRRR', 'WwwO', 'bbbb'][:3], y=6) if False else None
        f.map(face, ['....', 'RRRR', '....', 'RRRR', 'WwwO', 'OOOO'], y=6)
    f.map('f', ['....', 'RRRR', '.RR.', 'RRRR', 'WwwO', 'OOOO'], y=6)
    f.map('u', ['OOOO', 'OwwO', 'OwwO', 'OOOO'])

    wings(s, 'navy', 'cape', lining='cream', edge='cream')
    k = s.wing
    for x in range(10):
        for y in range(20):
            if k.solid('b', x, y):
                k.put('b', x, y, ('N' if y % 5 else 'n') if (x // 2) % 2 == 0 else ('C' if y % 5 else 'c'))
            if k.solid('f', 9 - x, y):
                k.put('f', 9 - x, y, 'C' if (x // 2) % 2 == 0 else 'c')
    for x in range(10):
        k.put('b', x, 0, 'W')
        k.put('f', 9 - x, 0, 'W')
        if x % 2 == 1:
            k.put('b', x, 19, None)
            k.put('f', 9 - x, 19, None)
    for y in range(20):
        k.put('b', 0, y, 'O')


# Who is out there.

@humanoid('outlook_deckchair')
def deckchair_creature(s):
    """A deckchair that got up: striped canvas for a body, wooden frame for arms and legs, a sun hat and the backrest still standing behind it."""
    s.ramp('navy', ['6D9AF0', '3F6FD0', '2B4FA6', '1C3578'], 'NnuU')
    s.ramp('cream', ['FFF8E4', 'F0E4C0', 'D4C294'], 'CcK')
    s.ramp('wood', ['9A7248', '745230', '4A3220'], 'WwO')
    s.cover('cream')
    s.body.map('f', [''.join('N' if (x // 2) % 2 == 0 else 'C' for x in range(8)) for y in range(12)])
    s.body.map('b', [''.join('N' if (x // 2) % 2 == 0 else 'C' for x in range(8)) for y in range(12)])
    s.arm.shade('wood')
    s.leg.shade('wood', tone=1)
    s.head.shade('cream')
    s.head.map('f', ['NCNCNCNC', 'NCNCNCNC', 'NCNCNCNC', 'N..NN..N'.replace('.', 'O'), 'NCNCNCNC', 'NCOOOOCN', 'NCNCNCNC', 'NCNCNCNC'])
    k = s.kit
    k.at(0, 4.6, 0, 13, 0.6, 13, 'E8CC7A')
    k.at(0, 5.6, 0, 7, 1.8, 7, 'E8CC7A')
    k.at(0, 5.0, 0, 7.4, 0.6, 7.4, '2B4FA6')
    k.at(0, -1, -4.8, 10, 13, 0.8, '3F6FD0')
    k.at(0, -1, -5.2, 2.4, 13, 0.4, 'F0E4C0')


@humanoid('outlook_lifeguard')
def lifeguard(s):
    """A lifeguard: red cap with a visor, zinc on the nose, a white top with a red cross, red trunks and a whistle on a cord."""
    s.ramp('red', ['F06050', 'D83A30', 'A02820'], 'RrQ')
    s.ramp('white', ['FFFFFF', 'E4E8EC', 'B8C0C8'], 'WwZ')
    s.ramp('skin', ['E8C4A0', 'C8A07C', 'A08060'], 'Hhj')
    s.cover('white')
    s.body.rect('f', 3, 3, 5, 8, 'R').rect('f', 2, 5, 6, 6, 'R')
    s.arm.shade('white', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['WwWw'] * 4 + ['HHHH', 'hhhh', 'HHHH', 'hhhh', 'HHHH', 'hhhh', 'HHHH', 'hhhh'])
    s.leg.shade('red', tone=1)
    for face in 'frbl':
        s.leg.map(face, ['_' * 4] * 5 + ['HHHH', 'hhhh', 'HHHH', 'hhhh', 'HHHH', 'hhhh', 'jjjj'])
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'Q').rect('f', 5, 3, 7, 4, 'Q').rect('f', 3, 4, 5, 6, 'W').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, 4.4, 0, 8.6, 1.6, 8.6, 'D83A30')
    k.at(0, 4.0, 4.8, 6, 0.5, 3, 'A02820')
    k.at(0, -3.4, 4.2, 1.6, 1.2, 0.8, 'E8E8E8')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_outlook  # noqa: E402

places_outlook.draw(c)
