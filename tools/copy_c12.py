"""Copy C12, The Day Before: one painted tile from the bath on the lowest deck of B-12. A town on a bay at noon with a mountain behind it, held on a tile. The
ground is glazed, a white grout line a block wide runs across all of it and the light is the hard white of the south. Red, ochre and black from the walls, white
from the grout and the sea's blue for the waves on every border."""

import copykit
from copykit import *  # noqa: F401,F403

import c12_town

c = Copy('c12')
c.world(sky=0x6CB4EE, fog=0xD4E8F4, clouds=0xFFFFFF, cloud_height=250, fog_start=170, fog_end=800, sun_at=3, daylight=1.0, stars=0.0, sunlight=0xFFF6E0, light=0x3C4A62,
        music='minecraft:music.game', particle='white_ash', chance=0.0006, height=512)
c.biome('town_plain', grass=0xB8B25A, foliage=0x7C9840, water=0x2E92D4, sky=0x6EB6EE, fog=0xD6E9F4, particle='white_ash', chance=0.0008, temp=0.8)
c.biome('vineyard_slopes', grass=0xA9B04E, foliage=0x7A9A36, water=0x2E92D4, sky=0x6CB4EE, fog=0xD4E8F2, particle='spore_blossom_air', chance=0.0008, temp=0.8)
c.biome('cypress_hills', grass=0x9AA046, foliage=0x55802E, water=0x2A88C8, sky=0x6AB0EA, fog=0xD0E4F0, particle='white_ash', chance=0.0012, temp=0.75)
c.biome('tile_shore', grass=0xC0B866, foliage=0x84A044, water=0x2C9CDC, sky=0x72B8F0, fog=0xD8EBF6, particle='dripping_water', chance=0.0008, temp=0.85)

c.ground('dayb_glaze', 'tile', 0xC2985A, accent=0xE6D6A2, second=0x8E6C3C)
c.ground('dayb_clay', 'speckle', 0xA86A40, accent=0xC48A5A, second=0x7A4A2C)
c.ground('dayb_tuff', 'strata', 0x8A8478, accent=0xB4AE9E, second=0x5E5A50)
c.ground('dayb_marble', 'strata', 0xE8E4DA, accent=0xFFFFFF, second=0xB4B0A6)
c.ground('dayb_grout', 'plate', 0xF2EEE2, accent=0xCFCABA, second=0xFFFFFF)
c.ground('dayb_paving', 'round', 0x5E5E66, accent=0x82828A, second=0x40404A)
c.ground('dayb_loose_tile', 'tile', 0xB8582E, accent=0xEBDCB0, second=0x6A2E1A)
c.ore('dayb_tesserite', 0xD0503A, 'cube', 'block', 'plate', host='dayb_clay')
c.ore('dayb_grout_silver', 0xE6EBF0, 'vein', 'flakes', 'coil', host='dayb_tuff')
c.ore('dayb_glazeline_copper', 0x3E9FB0, 'drop', 'beads', 'disc', host='dayb_tuff')
c.ore('dayb_noon_gold', 0xF2C230, 'star', 'crust', 'drop', host='dayb_marble')

c.icon('dayb_noon_tile', 0xE8D8A8, [
    '................',
    '.11111111111111.',
    '.1bbbbbbbbbbbb2.',
    '.1b2222222222b2.',
    '.1b2rrr22kkk2b2.',
    '.1b2rrr22kkk2b2.',
    '.1b2222222222b2.',
    '.1b22oo2oo22b2b2',
    '.1b2222222222b2.',
    '.1b2kkk22rrr2b2.',
    '.1b2kkk22rrr2b2.',
    '.1b2222222222b2.',
    '.1bbbbbbbbbbbb2.',
    '.13333333333332.',
    '..444444444444..',
    '................'], b=0x2A7FB8, r=0xB8402E, k=0x24232A, o=0xD8A040)
c.icon('dayb_loaf', 0xD29A52, [
    '................',
    '................',
    '.....111111.....',
    '...1122222211...',
    '..112c22c22c211.',
    '.1122222222222a.',
    '.12c22c22c22c2a.',
    '.12222222222223.',
    '.12c22c22c22c23.',
    '.1222222222222a.',
    '..13222222223a..',
    '...133333333a...',
    '....44444444....',
    '................',
    '................',
    '................'], c=0x8A5A28, a=0x6A4018)
c.icon('dayb_figs', 0x7A4A8A, [
    '................',
    '......g.........',
    '.....gg.........',
    '....1111..1111..',
    '...122221.12221.',
    '..12222221122221',
    '..12233221222331',
    '..12222221122221',
    '..13222231132223',
    '...133331..13331',
    '....1111....111.',
    '................',
    '................',
    '................',
    '................',
    '................'], g=0x5E8A34)

steel = c.mat('cc12_steel', 'metal', 0xB4B8BE)
bronze = c.mat('cc12_bronze', 'metal', 0xB07A3C)
gold = c.mat('cc12_gold', 'metal', 0xE8C060)
redm = c.mat('cc12_red', 'enamel', 0xB8402E)
ochrem = c.mat('cc12_ochre', 'enamel', 0xD8A040)
blackm = c.mat('cc12_black', 'enamel', 0x26252B)
whitem = c.mat('cc12_white', 'enamel', 0xF2EEE2)
bluem = c.mat('cc12_blue', 'enamel', 0x2A7FB8)
stonem = c.mat('cc12_stone', 'rock', 0xD8D2C0)
cord = c.mat('cc12_cord', 'wrap', 0xB8A27A)
glowm = c.mat('cc12_glow', 'energy', 0xFFE0A0)
clayc = c.mat('cc12_clay', 'rock', 0xA86A40)


@model('dayb_gladius', grip=(8, 1))
def gladius(m):
    """A short broad leaf shaped blade, a plain bronze guard, a bone grip with rings and a round pommel. Along the middle of the blade runs a line of tiny red, ochre and black tiles with white between."""
    m.box(7.2, -4, 7.2, 8.8, 1.4, 8.8, stonem)
    for y in (-3, -1, 1):
        m.box(7.0, y, 7.0, 9.0, y + 0.6, 9.0, bronze)
    m.box(6.8, -5.6, 6.8, 9.2, -4, 9.2, bronze)
    m.box(5, 1.4, 7, 11, 2.8, 9, bronze)
    m.blade(2.8, 8, 2.4, 3.4, 1.2, steel, steps=3)
    m.blade(8, 17, 3.4, 3.4, 1.2, steel, steps=3)
    m.blade(17, 23, 3.4, 0.5, 1.2, steel, steps=4)
    for i, tone in enumerate((redm, ochrem, blackm, redm, ochrem, blackm, redm, ochrem)):
        m.box(7.4, 3.6 + i * 2.2, 8.5, 8.6, 5 + i * 2.2, 9.3, tone)


@model('dayb_pilum', grip=(8, 6), motion='polearm')
def pilum(m):
    """A long ash shaft with a heavy square block at the top and a long thin iron neck above it ending in a small barbed point. A strip of red cloth is tied under the block."""
    m.rod(8, -12, 12, 1.5, 'wood_oak')
    m.box(5.8, 12, 7.0, 10.2, 17, 9.0, steel)
    m.rod(8, 17, 27, 0.9, steel)
    m.spike(8, 27, 8, 30, 1.6, steel, depth=1.4, steps=4)
    m.box(7.0, 10.4, 7.0, 9.0, 11.6, 9.0, redm)
    m.box(9.0, 4.4, 7.4, 10.4, 11, 8.6, redm)
    m.box(7.0, -2, 6.6, 9.0, 0, 9.4, cord)


@model('dayb_fuller_mallet', grip=(8, 2))
def mallet(m):
    """A big wooden mallet for beating cloth: a barrel of a head with iron bands, a long ash haft and a lump of wet cloth still stuck to one face."""
    m.rod(8, -10, 18, 1.7, 'wood_oak')
    m.box(3.4, 18, 5.2, 12.6, 27, 10.8, 'wood_oak')
    m.box(3.0, 19.2, 4.9, 13.0, 20.2, 11.1, steel)
    m.box(3.0, 24.8, 4.9, 13.0, 25.8, 11.1, steel)
    m.box(12.6, 19.6, 6, 14.4, 25, 10, whitem)
    m.box(7, -11, 7, 9, -9.6, 9, cord)
    m.box(7, 6, 7, 9, 7.6, 9, cord)


@model('dayb_stylus', grip=(8, 1))
def stylus(m):
    """A thin iron point with a flat spatula at the other end, held in a short boxwood grip. The point is long and the spatula is a small leaf."""
    m.box(7.2, -4, 7.2, 8.8, 7, 8.8, 'wood_birch')
    m.box(6.6, 7, 6.6, 9.4, 8.2, 9.4, bronze)
    m.blade(8.2, 20, 1.4, 1.0, 1.0, steel, steps=3)
    m.blade(20, 25, 1.0, 0.2, 1.0, steel, steps=3)
    m.box(6.6, -8, 7.2, 9.4, -4, 8.8, steel)
    m.box(6.2, -10, 7.4, 9.8, -8, 8.6, steel)


@model('dayb_standard', grip=(8, 0), motion='staff')
def standard(m):
    """A cohort standard: a tall pole with a crossbar, a square painted cloth hanging from it with a border of waves, a bronze hand on the top and round discs strung down the pole."""
    m.rod(8, -14, 22, 1.4, 'wood_oak')
    m.box(2, 15, 7.2, 14, 16.2, 8.8, bronze)
    m.box(3, 4, 7.4, 13, 15, 8.6, redm)
    m.box(3, 4, 7.2, 13, 5, 8.8, bluem)
    m.box(3, 14, 7.2, 13, 15, 8.8, bluem)
    m.box(5.6, 6.4, 8.4, 10.4, 12.6, 9.2, ochrem)
    for y in (-2, 2, 19):
        m.box(6.2, y, 6.4, 9.8, y + 1.4, 9.6, bronze)
    m.cone(8, 22, 27, 1.8, 0.6, bronze, steps=3, facets=8)
    m.box(7.2, 27, 7.2, 8.8, 29, 8.8, gold)


pickaxe('dayb_quarry_pick', steel, 'wood_oak', cord, accent=redm, length=22, style='straight')
toolaxe('dayb_cypress_axe', steel, 'wood_oak', cord, accent=bronze, length=21, style='broad')
shovel('dayb_garden_spade', bronze, 'wood_oak', cord, length=24, style='spade')
hoe('dayb_vine_hook', steel, 'wood_birch', cord, accent=bronze, length=24, style='sickle')
fishing_rod('dayb_harbour_rod', 'wood_bamboo', cord, whitem, accent=bluem, length=36, style='plain')


@model('dayb_bulla', kind='block')
def bulla(m):
    """A round gold locket on a loop of cord, its face stamped with a small sun and a rim of dots."""
    m.arc(8, 11, 4.2, 20, 340, 0.8, 0.8, cord)
    m.ring(8, 5, 4.2, 1.0, 1.6, gold, segs=14)
    m.box(4.6, 1.6, 7.4, 11.4, 8.4, 8.6, gold)
    m.box(6.6, 3.6, 8.6, 9.4, 6.4, 9.0, ochrem)
    m.box(7.4, 2.4, 8.6, 8.6, 7.6, 9.0, ochrem)
    m.box(5.4, 4.4, 8.6, 10.6, 5.6, 9.0, ochrem)


@model('dayb_signet', kind='block')
def signet(m):
    """A thick gold ring with a flat red stone cut with a tiny dog, seen on its edge with the stone facing up."""
    m.ring(8, 6, 5.2, 1.6, 2.0, gold, segs=14, plane='xy')
    m.box(5.8, 10.4, 6.4, 10.2, 13.2, 9.6, redm)
    m.box(6.8, 11.0, 6.2, 9.2, 12.6, 6.5, blackm)
    m.box(5.4, 9.4, 6.0, 10.6, 10.6, 10.0, gold)


@model('dayb_oil_lamp', kind='block')
def oil_lamp(m):
    """A small clay oil lamp: a flat round bowl with a spout, a ring handle behind and a flame on the spout."""
    m.box(3.6, 2.6, 4.4, 11.0, 5.6, 11.6, clayc)
    m.box(2.2, 3.6, 6.4, 3.8, 5.6, 9.6, clayc)
    m.box(5.0, 5.6, 5.8, 9.4, 6.6, 10.2, clayc)
    m.box(11.0, 3.2, 6.8, 14.6, 4.6, 9.2, clayc)
    m.ring(13.4, 4.6, 1.8, 0.7, 1.0, clayc, segs=8, plane='xy')
    m.box(1.8, 5.6, 7.4, 3.4, 8.8, 8.6, glowm, glow=True)
    m.box(5.6, 3.4, 5.2, 9.0, 4.4, 10.8, ochrem)


@model('dayb_mosaic_helmet', kind='worn', gui=ICON_VIEW)
def mosaic_helmet(m):
    """A glazed red helmet: a round bowl, a deep neck guard behind, hinged cheek pieces with wave borders, a brow band of blue waves and a tall flat crest running front to back with painted ochre and black stripes in the style of a house wall."""
    m.box(1.6, 3.2, 1.6, 14.4, 5.6, 14.4, redm)
    m.box(0.8, 5.6, 0.8, 15.2, 11.6, 15.2, redm)
    m.box(1.8, 11.6, 1.8, 14.2, 13.4, 14.2, redm)
    m.box(3.6, 13.4, 3.6, 12.4, 14.4, 12.4, redm)
    m.box(1.2, 5.8, 0.2, 14.8, 7.0, 1.0, bluem)
    m.box(2.0, 7.0, 0.4, 14.0, 7.6, 1.0, whitem)
    m.box(2.0, 1.0, 14.4, 14.0, 5.6, 17.0, redm)
    m.box(2.0, 1.4, 16.8, 14.0, 2.4, 17.4, ochrem)
    m.box(0.4, 1.0, 3.0, 1.4, 6.0, 8.6, redm)
    m.box(14.6, 1.0, 3.0, 15.6, 6.0, 8.6, redm)
    m.box(0.2, 1.0, 3.0, 0.6, 2.0, 8.6, bluem)
    m.box(15.4, 1.0, 3.0, 15.8, 2.0, 8.6, bluem)
    m.box(7.4, 14.4, 1.0, 8.6, 20.4, 15.0, redm)
    for i in range(6):
        m.box(7.2, 14.4 + i * 1.0, 1.0 + i * 0.6, 8.8, 15.2 + i * 1.0, 1.6 + i * 2.2, ochrem if i % 2 == 0 else blackm)
    m.box(7.2, 15.4, 12.6, 8.8, 20.8, 14.4, ochrem)
    m.box(7.2, 20.4, 3.0, 8.8, 21.2, 12.0, blackm)


@model('dayb_mosaic_chestplate', kind='worn', gui=ICON_VIEW)
def mosaic_chest(m):
    """A breastplate of small square tiles laid with white grout between, red, ochre and black. The left shoulder carries a great curved plate with a wave border and the right shoulder is bare. The hem hangs as tile tabs of unequal length, long on the left and short on the right."""
    m.box(3.6, 2.6, 5.4, 12.4, 13, 10.6, whitem)
    tones = (redm, ochrem, blackm, redm, redm, ochrem)
    for iy in range(6):
        for ix in range(4):
            m.box(3.8 + ix * 2.1, 3 + iy * 1.65, 4.9, 5.6 + ix * 2.1, 4.4 + iy * 1.65, 5.5, tones[(ix * 2 + iy * 3) % 6])
    m.box(2.0, 11.2, 4.6, 8.4, 14.2, 11.4, redm)
    m.box(0.2, 8.4, 4.8, 4.4, 14.6, 11.2, redm)
    m.box(0.0, 8.2, 4.6, 4.6, 9.0, 11.4, bluem)
    m.box(0.0, 13.8, 4.6, 4.6, 14.6, 11.4, bluem)
    m.box(1.0, 10.0, 4.4, 3.6, 12.8, 5.0, ochrem)
    m.box(11.8, 4, 5.0, 15.8, 12.6, 11.0, whitem)
    m.box(12.2, 11.4, 4.8, 15.4, 12.6, 11.2, blackm)
    for x0, y0, tone in ((3.6, -1.0, redm), (5.6, 0.4, ochrem), (7.6, 0.0, blackm), (9.6, 1.4, redm), (11.6, 1.8, ochrem)):
        m.box(x0, y0, 5.0, x0 + 1.9, 2.8, 10.8, tone)
    m.box(3.2, 2.2, 10.8, 12.8, 13.4, 11.8, redm)
    m.box(4.0, 6, 11.8, 12.0, 7, 12.2, bluem)
    m.box(5.6, 8.4, 11.8, 10.4, 12.2, 12.2, ochrem)


icons('dayb_mosaic', pieces=('leggings', 'boots'), main=redm, trim=whitem, dark=blackm, accent=ochrem, lit=bluem, legs='kilt', boots='sandals')


def tiles(w, h, shift=0, rows=None):
    """A field of 2 by 2 tiles in red, ochre and black laid with a line of white grout between them."""
    pal = 'RROKRRBO'
    out = []
    for y in range(h):
        row = ''
        for x in range(w):
            if y % 3 == 2 or (x + (y // 3) * 2 + shift) % 3 == 2:
                row += 'W' if (x + y) % 5 else 'w'
            else:
                row += pal[((x + (y // 3) * 2 + shift) // 3 + (y // 3) * 3) % len(pal)]
        out.append(row)
    return rows(out) if rows else out


@armor('dayb_mosaic')
def mosaic(s):
    """Small square tiles in red, ochre and black laid in a wall pattern with white grout between every piece, a glazed red helmet with a crest painted in stripes, a great curved plate on the left shoulder only and a hem of tile tabs, long on one side and short on the other. Wave borders in blue run round every edge."""
    s.ramp('red', ['E0705A', 'B8402E', '8A2A20', '5A1814'], 'RrQq')
    s.ramp('ochre', ['F2CE70', 'D8A040', 'A8742C', '70481A'], 'OoDd')
    s.ramp('black', ['5A5A66', '3A3A44', '26252B', '16161A'], 'KkNn')
    s.ramp('white', ['FFFFFF', 'F2EEE2', 'CFCABA', 'A8A294'], 'WwXx')
    s.ramp('blue', ['6CB4E8', '2A7FB8', '1C5A8A', '103A5C'], 'BbUu')
    s.dot('L', 0xFFF0C0)
    h = s.head
    h.shade('red')
    h.map('f', ['BwBwBwBw', 'bBbBbBbB', 'RrRrRrRr', 'RrKkKkRr', 'rQKLLKQr', 'QqKkkKqQ', 'ROQrrQOR', 'QqQqQqQq'])
    h.map('r', ['BwBwBwBw', 'bBbBbBbB', 'RrRrRrRr', 'OoRrRrRr', 'RrRqRrRr', 'QqQrQqQr', 'ORrROrRO', 'QqQqQqQq'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['BwBwBwBw', 'bBbBbBbB', 'RrRrRrRr', 'RrRrRrRr', 'OoOoOoOo', 'RrRrRrRr', 'rQrQrQrQ', 'QqQqQqQq'])
    h.map('t', ['RRrRRrRR', 'rRKOKOKr', 'RrKOKOKR', 'RrKOKOKr', 'rRKOKOKR', 'RrKOKOKr', 'rRKOKOKR', 'QqQqQqQq'])
    s.hat.map('f', ['........', '........', '........', '........', '........', '........', '........', '........'])
    b = s.body
    b.shade('red')
    f = tiles(8, 12, 0)
    f[0] = 'BwBwBwBw'
    f[1] = 'bBbBbBbB'
    f[4] = 'WwWwWwWw'
    f[5] = 'RKBBKOKR'
    f[6] = 'ROWBBWOR'
    f[11] = 'wWwWwWwW'
    b.map('f', f)
    k = tiles(8, 12, 1)
    k[0] = 'BwBwBwBw'
    k[1] = 'bBbBbBbB'
    k[6] = 'KOKORKRK'
    k[7] = 'KOKORKRK'
    k[11] = 'wWwWwWwW'
    b.map('b', k)
    for face in 'rl':
        b.map(face, tiles(4, 12, 2 if face == 'r' else 0))
    b.map('t', ['BwBwBwBw', 'RRORRKRR', 'RRORRKRR', 'wWwWwWwW'])
    a = s.arm
    a.shade('red')
    a.map('f', ['BwBw', 'bBbB', 'RRWO', 'RRWO', 'WWWW', 'KKWO', 'KKWO', 'WWWW', 'RRWK', 'RRWK', 'WWWW', 'wWwW'])
    a.map('b', ['BwBw', 'bBbB', 'ORWK', 'ORWK', 'WWWW', 'KOWR', 'KOWR', 'WWWW', 'ORWK', 'ORWK', 'WWWW', 'wWwW'])
    a.map('r', ['BwBw', 'bBbB', 'RRWO', 'RRWO', 'WWWW', 'KKWO', 'KKWO', 'WWWW', 'RRWK', 'RRWK', 'WWWW', 'wWwW'])
    a.map('l', ['BwBw', 'bBbB', 'ORWK', 'ORWK', 'WWWW', 'KOWR', 'KOWR', 'WWWW', 'ORWK', 'ORWK', 'WWWW', 'wWwW'])
    a.map('t', ['BwBw', 'RROK', 'RROK', 'wWwW'])
    w = s.waist
    w.shade('red')
    for face in 'fb':
        w.map(face, ['BwBwBwBw', 'WWWWWWWW', 'RRWKOWRK', 'RRWKOWRK', 'WWWWWWWW', 'wWwWwWwW'], y=6)
    for face in 'rl':
        w.map(face, ['BwBw', 'WWWW', 'RKWO', 'RKWO', 'WWWW', 'wWwW'], y=6)
    g = s.leg
    g.shade('red')
    g.map('f', ['RRWO', 'RRWO', 'WWWW', 'KKWR', 'KKWR', 'WWWW', 'OOWK', 'OOWK', 'WWWW', 'BwBw', 'bBbB', 'wWwW'])
    g.map('b', ['ORWK', 'ORWK', 'WWWW', 'KOWR', 'KOWR', 'WWWW', 'RKWO', 'RKWO', 'WWWW', 'BwBw', 'bBbB', 'wWwW'])
    g.map('r', ['RRWO', 'RRWO', 'WWWW', 'KKWR', 'KKWR', 'WWWW', 'OOWK', 'OOWK', 'WWWW', 'BwBw', 'bBbB', 'wWwW'])
    g.map('l', ['ORWK', 'ORWK', 'WWWW', 'KOWR', 'KOWR', 'WWWW', 'RKWO', 'RKWO', 'WWWW', 'BwBw', 'bBbB', 'wWwW'])
    ft = s.foot
    ft.shade('black')
    for face in 'frbl':
        ft.map(face, ['WwWw', 'RrRr', 'KkKk', 'KkKk', 'NnNn', 'NnNn'], y=6)
    ft.map('u', ['NnnN', 'nNNn', 'nNNn', 'NnnN'])


@humanoid('dayb_bearer')
def bearer_look(s):
    """A tall water bearer in a long ochre tunic with a blue border at the hem, a cloth pad on the head and a great brown amphora balanced on it, held steady with one raised hand."""
    s.ramp('tunic', ['F2CE70', 'D8A040', 'A8742C', '70481A'], 'OoDd')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('blue', ['6CB4E8', '2A7FB8', '1C5A8A'], 'BbU')
    s.ramp('clay', ['D88A58', 'B0683C', '804424'], 'CcM')
    s.cover('tunic')
    s.body.rect('f', 0, 10, 8, 12, 'B').vline('f', 4, 0, 10, 'D')
    s.arm.shade('tunic', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('tunic')
    s.leg.rect('f', 0, 9, 4, 12, 'B')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.2, 0, 9.4, 1.2, 9.4, 'F2EEE2')
    k.at(0, 8.0, 0, 7.6, 7.0, 7.6, 'B0683C')
    k.at(0, 12.0, 0, 5.0, 2.0, 5.0, 'B0683C')
    k.at(0, 13.9, 0, 3.0, 1.4, 3.0, '804424')
    k.at(0, 8.0, 0, 8.0, 0.8, 8.0, '2A7FB8')
    k.at(-4.4, 9.0, 0, 1.2, 3.0, 1.2, 'B0683C')
    k.at(4.4, 9.0, 0, 1.2, 3.0, 1.2, 'B0683C')


@humanoid('dayb_fresco')
def fresco_look(s):
    """A thin flat figure peeled off a painted wall: a white plaster skin with a red panel border down the chest, a garland, a painted bird on one shoulder, black outline eyes and a plaster slab for a cloak that hangs behind it."""
    s.ramp('plaster', ['FFFFFF', 'F2EEE2', 'CFCABA', 'A8A294'], 'WwXx')
    s.ramp('red', ['E0705A', 'B8402E', '8A2A20'], 'RrQ')
    s.ramp('green', ['8CC46A', '5E9A44', '3A6C2C'], 'GgY')
    s.ramp('black', ['5A5A66', '26252B', '16161A'], 'KkN')
    s.cover('plaster')
    s.body.rect('f', 0, 0, 1, 12, 'R').rect('f', 7, 0, 8, 12, 'R').hline('f', 2, 1, 7, 'G').hline('f', 3, 2, 6, 'g').hline('f', 4, 1, 7, 'G').rect('f', 3, 6, 5, 8, 'K')
    s.arm.shade('plaster', tone=1)
    s.arm.rect('f', 0, 0, 4, 1, 'R').rect('f', 0, 11, 4, 12, 'R')
    s.leg.shade('plaster')
    s.leg.rect('f', 0, 0, 4, 1, 'R')
    s.head.shade('plaster')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N').hline('f', 6, 2, 6, 'K').hline('f', 1, 0, 8, 'R')
    k = s.kit
    k.at(0, -1.0, -4.6, 9.6, 12.0, 0.9, 'F2EEE2')
    k.at(0, -1.0, -5.1, 7.0, 10.0, 0.5, 'B8402E')
    k.at(5.8, -3.0, 0.2, 2.0, 2.2, 3.4, '5E9A44')
    k.at(5.8, -1.4, 1.6, 1.6, 1.6, 1.6, '8CC46A')
    k.at(5.8, -1.6, 2.8, 0.6, 0.6, 1.0, 'E8B04A')
    k.at(5.8, -3.4, -2.4, 1.2, 0.6, 2.2, '3A6C2C')
    k.at(0, 4.4, 0, 9.6, 1.0, 9.6, 'B8402E')


@cat('dayb_mosaic_cat')
def cat_look(s):
    """A street cat laid in little square tiles: black with a pale line of grout round every one, a white bib and paws, rings of ochre up the
    tail, a red collar with one gold tile on it and round amber eyes."""
    s.ramp('black', ['4A4852', '34333C', '25242B', '18171C'], 'KkNn')
    s.ramp('white', ['FFFDF4', 'EFE9DA', 'CFC7B4'], 'WwX')
    s.ramp('ochre', ['F2CE70', 'D8A040', 'A8742C'], 'OoD')
    s.ramp('red', ['D0523C', 'A83224', '701C14'], 'RrQ')
    s.cover('black')
    s.mosaic('8C8474', 'BDB6A6')
    # A blaze down the face, the bib on the chest and the belly.
    s.head.rect('f', 2, 0, 3, 4, 'W').rect('u', 1, 0, 4, 5, 'w')
    s.nose.rect('f', 0, 0, 3, 2, 'W').rect('t', 0, 0, 3, 2, 'W').rect('u', 0, 0, 3, 2, 'w').rect('r', 0, 0, 2, 2, 'w').rect('l', 0, 0, 2, 2, 'w')
    s.body.rect('t', 0, 0, 4, 6, 'W').rect('f', 0, 0, 4, 5, 'W').rect('f', 1, 5, 3, 13, 'w')
    for face in 'rlfb':
        s.body.hline(face, 0, 0, s.body.size(face)[0], 'r')
        s.fore.rect(face, 0, 8, 2, 10, 'W')
        s.hind.rect(face, 0, 4, 2, 6, 'W')
        for part, rows in ((s.tail, (2, 6)), (s.tip, (0, 4))):
            for y in rows:
                part.rect(face, 0, y, 1, y + 2, 'o')
        s.tip.rect(face, 0, 6, 1, 8, 'W')
    s.fore.rect('u', 0, 0, 2, 2, 'w')
    s.hind.rect('u', 0, 0, 2, 2, 'w')
    # Three ochre bars over the back, as a tabby has.
    for y in (4, 8, 12):
        s.body.rect('b', 0, y, 4, y + 1, 'D')
        for face in 'rl':
            s.body.rect(face, 1, y, 5, y + 1, 'D')
    eye = {'a': 'F0B030', 'y': 'FFE27A', 'k': '100E12'}
    s.mark(s.head, 'f', ['aka', 'yka', 'aka'], eye, 0, 2).mark(s.head, 'f', ['aka', 'yka', 'aka'], eye, 7, 2)
    s.mark(s.nose, 'f', ['..pp..', '..kk..'], {'p': 'D88A80', 'k': '4A3A38'}, 0, 0)
    s.mark(s.body, 'f', ['gg', 'gg'], {'g': 'F2CE70'}, 3, 0)


@humanoid('dayb_vigil')
def vigil_look(s):
    """A night watchman on the day shift: a red cloak, a conical felt cap, a leather jerkin with white straps crossed on the chest and a staff topped with a lit hand lantern in one fist."""
    s.ramp('cloak', ['E0705A', 'B8402E', '8A2A20', '5A1814'], 'RrQq')
    s.ramp('leather', ['C8A070', 'A07C4C', '785A34'], 'LlE')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('white', ['FFFFFF', 'F2EEE2', 'CFCABA'], 'WwX')
    s.cover('leather')
    s.body.hline('f', 3, 0, 8, 'W').vline('f', 2, 0, 12, 'W').vline('f', 5, 0, 12, 'W')
    s.arm.shade('leather', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('leather')
    # The cloak is cloth on the back, over the shoulders and down to the knee, so it stays put when the head turns.
    s.body.rect('b', 0, 0, 8, 12, 'r').vline('b', 1, 1, 12, 'Q').vline('b', 4, 2, 12, 'Q').vline('b', 6, 1, 12, 'R').rect('t', 0, 0, 8, 4, 'R')
    s.body.rect('f', 0, 0, 2, 2, 'R').rect('f', 6, 0, 8, 2, 'R').rect('f', 3, 0, 5, 1, 'W')
    s.arm.rect('b', 0, 0, 4, 8, 'r').vline('b', 2, 0, 8, 'Q').rect('t', 0, 0, 4, 4, 'R')
    s.waist.rect('b', 0, 0, 8, 12, 'r')
    s.leg.rect('b', 0, 0, 4, 7, 'r').vline('b', 1, 0, 7, 'Q').hline('b', 6, 0, 4, 'q')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.4, 0, 9.4, 1.2, 9.4, 'A07C4C')
    k.at(0, 5.6, 0, 6.8, 2.6, 6.8, 'A07C4C')
    k.at(0, 8.2, 0, 3.4, 2.4, 3.4, 'A07C4C')
    k.at(5.6, -4.8, 2.0, 0.7, 9.0, 0.7, '785A34')
    k.at(5.6, 4.6, 2.0, 2.4, 2.6, 2.4, 'FFE0A0', glow=True)


c12_town.build(c)
