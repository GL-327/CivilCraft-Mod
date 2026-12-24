"""Copy E8, Test Card: the test card between bands of D8. Seven bands of colour that run to the horizon, a grid and a ring drawn in glass on the sky and one long tone."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e8')
c.world(sky=0xC8D0E0, fog=0xD4D8E0, clouds=0xF6F6FA, cloud_height=330, fog_end=420, sun_at=12, daylight=1.0, stars=0.0, sunlight=0xF4F4FA, light=0x30343C,
        music='minecraft:music.game', particle='white_ash', chance=0.002)
c.biome('white_country', grass=0xF0F0F0, water=0x9CC8E0, sky=0xE8ECF4, fog=0xF2F2F4, particle='snowflake', chance=0.004, temp=0.5)
c.biome('yellow_country', grass=0xE8D858, water=0xC8C070, sky=0xECE4B4, fog=0xEAD890, particle='white_ash', chance=0.006, temp=0.9)
c.biome('blue_country', grass=0x78C8E8, water=0x3C8CD8, sky=0xB4D8EC, fog=0xBCDCEC, particle='dripping_water', chance=0.004, rain=True, temp=0.6)
c.biome('green_country', grass=0x60C858, water=0x48A8A0, sky=0xC0E4C4, fog=0xC4E4C0, particle='spore_blossom_air', chance=0.004, temp=0.7)
c.biome('purple_country', grass=0xA860D0, water=0x7050B8, sky=0xD0BCE4, fog=0xCCB8E0, particle='electric_spark', chance=0.003, temp=0.4)
c.biome('red_country', grass=0xD04848, water=0xA84038, sky=0xE4C0B8, fog=0xE0B4A8, particle='ash', chance=0.006, temp=1.0)
c.biome('night_country', grass=0x3048B0, water=0x20308C, sky=0x1C2458, fog=0x242C68, fog_end=300, particle='end_rod', chance=0.003, temp=0.3)

c.ground('testcard_bar_stone', 'strata', 0x7C7C84, accent=0xB060A0, second=0x505058)
c.ground('testcard_step_block', 'plate', 0x909098, accent=0x606068, second=0xC0C0C8)
c.ground('testcard_grid_block', 'grid', 0x303038, accent=0xA0A8B0, second=0x505058)
c.ground('testcard_set_floor', 'tile', 0xE0E4E0, accent=0x9098A0, second=0xB8C0C8)
c.ore('testcard_magentine', 0xE060C8, 'clump', 'lump', 'ingot', host='testcard_bar_stone')
c.ore('testcard_greyscale_iron', 0xB8BCC4, 'vein', 'shards', 'plate', host='testcard_step_block')
c.ore('testcard_toneglass', 0x80E8F0, 'bead', 'beads', 'gem', host='testcard_grid_block')
c.ore('testcard_gridsilver', 0xD8E0F0, 'wire', 'flakes', 'coil', host='testcard_bar_stone')
c.icon('testcard_cue_card', 0xF2F0E4, ['', '.44444444444', '.411111111113', '.411111111113', '.411k1111k1113', '.411k1111k1113', '.4111111111113', '.411k111111k113', '.4111kkkkkk1113', '.4111111111113',
                                       '.4yyrrcccgg5', '.4yyrrcccgg5', '.4ppnnbbbww5', '..55555555555'],
       k=0x20242C, y=0xE8D030, r=0xD83838, c=0x58C8E8, g=0x58C848, p=0xA050C8, n=0x2840B0, b=0x2840B0, w=0xF2F0E4)
c.food('testcard_set_supper', 'bowl', 0xC8844A, a=0xE8B070, b=0x8A5A32, c=0x5A3A22)
c.food('testcard_interval_tea', 'kettle', 0xB8C8D8, a=0xE8F0F8, b=0x7890A8, c=0x4A5C70)

WHITE = c.mat('ce08_white', 'enamel', 0xF2F0EA)
YELLOW = c.mat('ce08_yellow', 'enamel', 0xE8D030)
CYAN = c.mat('ce08_cyan', 'enamel', 0x58C8E8)
GREEN = c.mat('ce08_green', 'enamel', 0x58C848)
PURPLE = c.mat('ce08_purple', 'enamel', 0xA050C8)
RED = c.mat('ce08_red', 'enamel', 0xD83838)
NAVY = c.mat('ce08_navy', 'enamel', 0x2840B0)
BARS = [WHITE, YELLOW, CYAN, GREEN, PURPLE, RED, NAVY]
G1 = c.mat('ce08_g1', 'enamel', 0xE4E4E4)
G2 = c.mat('ce08_g2', 'enamel', 0xB0B0B2)
G3 = c.mat('ce08_g3', 'enamel', 0x707074)
G4 = c.mat('ce08_g4', 'enamel', 0x3A3A3E)
RAMP = [G1, G2, G3, G4]
BLACK = c.mat('ce08_black', 'satin', 0x14161C)
TIN = c.mat('ce08_tin', 'metal', 0xB8C0C8)
GLASS = c.mat('ce08_glass', 'crystal', 0xBCE8F0)
LAMP = c.mat('ce08_lamp', 'energy', 0xDFF0FF)


@model('testcard_pattern_blade', grip=(8, 1))
def pattern_blade(m):
    """A broad blade of seven stripes of colour cut to the heights of a level meter, a grey ramp for a ridge and a guard that is the seven bars again."""
    haft(m, -6, 4, 1.8, BLACK, G3, [(-5, -2)], cap=TIN)
    for i in range(7):
        m.box(4.5 + i, 4, 6.6, 5.5 + i, 6.2, 9.4, BARS[i])
    heights = [17, 20, 23, 25.6, 23, 20, 17]
    for i in range(7):
        x0 = 4.6 + i * 0.97
        m.box(x0, 6.2, 7.5, x0 + 0.97, 6.2 + heights[i], 8.5, BARS[i])
    for j in range(8):
        m.box(7.55, 6.4 + j * 3.1, 7.2, 8.45, 9.5 + j * 3.1, 8.8, RAMP[j // 2])


@model('testcard_still_frame', grip=(8, 1), motion='dagger')
def still_frame(m):
    """A picture frame for a guard with a pale blue picture in it and a thin blade run straight through the middle."""
    haft(m, -5, 3, 1.6, BLACK, G3, [(-4, -1)], cap=TIN)
    m.box(4, 3, 6.8, 12, 4.3, 9.2, TIN)
    m.box(4, 10.1, 6.8, 12, 11.4, 9.2, TIN)
    m.box(4, 3, 6.8, 5.3, 11.4, 9.2, TIN)
    m.box(10.7, 3, 6.8, 12, 11.4, 9.2, TIN)
    m.box(5.3, 4.3, 7.7, 10.7, 10.1, 8.3, CYAN)
    m.box(5.3, 4.3, 7.6, 10.7, 5.5, 8.4, GREEN)
    m.blade(11.4, 29, 2.4, 0.3, 1.2, 'steel', steps=5)
    m.box(7.7, 11.4, 7.2, 8.3, 24, 8.8, WHITE)


@model('testcard_boom_pole', grip=(8, 6), motion='polearm')
def boom_pole(m):
    """A microphone boom: a long pole banded in the seven colours, two grips and a furry windshield in a frame at the far end."""
    m.rod(8, -12, 22, 1.2, 'steel')
    for i in range(7):
        m.rod(8, -6 + i * 2.6, -4.6 + i * 2.6, 1.8, BARS[i])
    m.rod(8, -12.8, -9, 2.0, BLACK)
    m.rod(8, 12, 15.5, 2.0, BLACK)
    m.cone(8, 20, 24, 1.4, 2.8, 'cloth_grey', steps=3, facets=8)
    m.cone(8, 24, 29, 2.8, 2.8, 'cloth_grey', steps=3, facets=8)
    m.cone(8, 29, 31.4, 2.8, 1.4, 'cloth_grey', steps=3, facets=8)
    m.box(5, 23.4, 5, 11, 24.4, 11, TIN)
    m.box(5, 28.2, 5, 11, 29.2, 11, TIN)


@model('testcard_clapperboard', grip=(8, 0), motion='axe')
def clapperboard(m):
    """A clapperboard on a haft: a black slate with chalk lines and a striped clapper lifted a little at one end."""
    haft(m, -8, 16, 1.8, 'wood_dark_oak', BLACK, [(-7, -3)], cap=TIN)
    m.box(1.6, 14, 6.8, 14.4, 27, 9.2, BLACK)
    for y in (17, 20, 23):
        m.box(2.6, y, 6.5, 13.4, y + 0.6, 9.5, WHITE)
    m.box(7.6, 14.6, 6.5, 8.4, 17, 9.5, WHITE)
    for i in range(6):
        m.box(1.6 + i * 2.1, 27 + i * 0.4, 6.6, 3.7 + i * 2.1, 29.6 + i * 0.4, 9.4, WHITE if i % 2 == 0 else BLACK)
    m.box(1.2, 26.6, 6.4, 2.4, 27.8, 9.6, TIN)


@model('testcard_tuning_staff', grip=(8, 0), motion='staff')
def tuning_staff(m):
    """A staff with a dial on it and a ring at the top that holds a bar of light, like the circle of a test card on a pole."""
    haft(m, -14, 18, 1.6, 'wood_dark_oak', BLACK, [(-12, -7), (0, 3)], cap=TIN)
    m.box(5.6, 14, 6.4, 10.4, 19, 9.6, BLACK)
    for i in range(5):
        m.box(6.1 + i * 0.9, 18, 6.2, 6.5 + i * 0.9, 18.6, 6.4, WHITE)
    m.bar(8, 15, 9.6, 18, 0.5, 0.4, RED, zc=6.2)
    m.ring(8, 25, 6.2, 1.1, 1.1, TIN, segs=16)
    m.ring(8, 25, 4.4, 0.7, 0.7, GLASS, segs=14)
    m.box(7.5, 18.6, 7.5, 8.5, 31, 8.5, LAMP, glow=True)
    m.box(1.8, 24.6, 7.5, 14.2, 25.4, 8.5, LAMP, glow=True)


pickaxe('testcard_bar_pick', 'steel', 'wood_birch', RED, accent=YELLOW, length=22, style='straight')
toolaxe('testcard_gantry_axe', 'steel', 'wood_dark_oak', NAVY, accent=CYAN, length=21, style='felling')
shovel('testcard_rostrum_spade', TIN, 'wood_birch', GREEN, length=24, style='square')
hoe('testcard_line_hoe', 'steel', 'wood_dark_oak', PURPLE, length=24, style='sickle')
fishing_rod('testcard_tone_rod', 'wood_bamboo', WHITE, BLACK, accent=CYAN, length=36, style='plain')


@model('testcard_tone_fork', kind='block')
def tone_fork(m):
    m.box(7.3, 1, 7.3, 8.7, 6, 8.7, TIN)
    m.box(5.6, 5.2, 7.2, 10.4, 6.8, 8.8, TIN)
    m.box(5.6, 6.8, 7.2, 7.0, 15, 8.8, TIN)
    m.box(9.0, 6.8, 7.2, 10.4, 15, 8.8, TIN)
    m.box(5.9, 12, 7.0, 6.7, 14.6, 9.0, LAMP, glow=True)
    m.box(9.3, 12, 7.0, 10.1, 14.6, 9.0, LAMP, glow=True)


@model('testcard_folding_chair', kind='block')
def folding_chair(m):
    for x, z in ((3, 3), (12, 3), (3, 12), (12, 12)):
        m.box(x, 1, z, x + 1, 8, z + 1, 'wood_birch')
    m.box(2.6, 8, 2.6, 13.4, 9.2, 13.4, RED)
    m.box(2.6, 9.2, 12.4, 13.4, 15, 13.4, RED)
    m.box(3, 5, 3, 13, 5.8, 4, TIN)


@model('testcard_cut_back', kind='block')
def cut_back(m):
    m.box(2.5, 1.5, 4.5, 13.5, 4.5, 11.5, BLACK)
    m.box(4, 4.5, 6, 12, 5.5, 10, TIN)
    m.rbox(8, 9.5, 8, 1.4, 8, 1.4, TIN, axis='z', angle=24)
    m.box(9.4, 12.6, 7.4, 11.4, 14.4, 8.6, RED)
    for i in range(7):
        m.box(3 + i * 1.4, 1.8, 11.4, 4.2 + i * 1.4, 3.6, 11.8, BARS[i])


@model('testcard_helmet', kind='worn', gui=ICON_VIEW)
def helmet(m):
    """A monitor for a head: a box with a dark glass face, a white circle on the glass and two rabbit ears on top."""
    m.box(0.6, 2.6, 0.6, 15.4, 14.8, 15.4, WHITE)
    m.box(1.8, 5, 0.2, 14.2, 13, 1.0, BLACK)
    m.ring(8, 9, 3.6, 0.8, 0.4, WHITE, segs=14, zc=0.4)
    m.box(2.4, 8.7, 0.2, 13.6, 9.3, 0.5, G3)
    m.box(7.7, 5, 0.2, 8.3, 13, 0.5, G3)
    for i in range(7):
        m.box(0.6 + i * 2.1, 2.6, 0.2, 2.7 + i * 2.1, 4.4, 0.8, BARS[i])
    m.box(3, 14.8, 6, 13, 16, 12, G2)
    m.rbox(5, 20, 8, 0.8, 8, 0.8, TIN, axis='z', angle=26)
    m.rbox(11, 20, 8, 0.8, 8, 0.8, TIN, axis='z', angle=-26)
    m.box(7, 14.8, 7.6, 9, 17, 8.4, TIN)


@model('testcard_chestplate', kind='worn', gui=ICON_VIEW)
def chestplate(m):
    """Seven bars of colour down the chest, a pauldron of a different colour on each shoulder and a grey step ramp at the collar."""
    for i in range(7):
        m.box(4 + i * 8 / 7, 3, 5.2, 4 + (i + 1) * 8 / 7, 12.6, 10.6, BARS[i])
    for j in range(8):
        m.box(4 + j, 12.6, 5.0, 5 + j, 14.2, 10.8, RAMP[j // 2])
    m.box(0.4, 9.4, 4.8, 4.2, 14, 11.2, YELLOW)
    m.box(11.8, 9.4, 4.8, 15.6, 14, 11.2, CYAN)
    m.box(0.2, 8.8, 4.6, 4.4, 9.8, 11.4, BLACK)
    m.box(11.6, 8.8, 4.6, 15.8, 9.8, 11.4, BLACK)
    m.box(5.6, 4, 4.9, 10.4, 5, 5.4, BLACK)


icons('testcard', pieces=('leggings',), main=RED, trim=NAVY, dark=BLACK, accent=YELLOW, legs='full')
icons('testcard', pieces=('boots',), main=G2, trim=G4, dark=BLACK, accent=WHITE, boots='tall')

BARCH = [('W', 'w', 'V'), ('Y', 'y', 'Z'), ('C', 'c', 'K'), ('G', 'g', 'J'), None, None, ('P', 'p', 'Q'), ('R', 'r', 'E'), ('N', 'n', 'U'), ('N', 'n', 'U')]
STEPS = 'abdefhij'


@armor('testcard')
def testcard(s):
    """A box for a head with a circle on its face, seven bars of colour down the front, a pair of arms of three bars each and a cape cut like a level meter with a grey ramp for a spine.
    Every part is the colour it was told to be and no two of them agree."""
    for name, tones, chars in (('white', ['FFFFFF', 'F0F0EC', 'C8C8C4'], 'WwV'), ('yellow', ['FFF080', 'E8D030', 'A89010'], 'YyZ'), ('cyan', ['A8F0FF', '58C8E8', '2888B0'], 'CcK'),
                               ('green', ['A0F090', '58C848', '288828'], 'GgJ'), ('purple', ['D8A0F0', 'A050C8', '682890'], 'PpQ'), ('red', ['FF8888', 'D83838', '901818'], 'RrE'),
                               ('navy', ['6888E8', '2840B0', '142068'], 'NnU')):
        s.ramp(name, tones, chars)
    s.ramp('grey', ['F2F2F2', 'D4D4D6', 'B4B4B8', '94949A', '74747C', '54545C', '34343C', '18181E'], STEPS)
    s.dot('k', 0x14161C)
    s.dot('L', 0xDFF6FF)
    cols = ['W', 'Y', 'C', 'G', 'P', 'R', 'N', 'N']
    base = {'W': 'w', 'Y': 'y', 'C': 'c', 'G': 'g', 'P': 'p', 'R': 'r', 'N': 'n'}
    dark = {'W': 'V', 'Y': 'Z', 'C': 'K', 'G': 'J', 'P': 'Q', 'R': 'E', 'N': 'U'}

    def bar_rows(count, rows_light, rows_dark, spine=False, width=8):
        out = []
        for r in range(count):
            row = ''
            for x in range(width):
                ch = cols[x] if width == 8 else cols[x % 8]
                if spine and x in (3, 4):
                    row += STEPS[min(7, r * 8 // count)]
                elif r < rows_light:
                    row += ch
                elif r >= count - rows_dark:
                    row += dark[ch]
                else:
                    row += base[ch]
            out.append(row)
        return out

    h = s.head
    h.shade('grey')
    h.map('f', ['WYCGPRNN', 'kkkkkkkk', 'kkWWWWkk', 'kWkaakWk', 'kWaaaaWk', 'kWkaakWk', 'kkWWWWkk', STEPS])
    h.map('r', ['kkkkkkkk'] + ['WWYYCCGG'] * 6 + ['jjjjjjjj'])
    h.map('l', ['kkkkkkkk'] + ['PPRRNNaa'] * 6 + ['jjjjjjjj'])
    h.map('b', ['kkkkkkkk'] + [STEPS] * 6 + ['kkkkkkkk'])
    ring = []
    for y in range(8):
        ring.append(''.join('adfi'[min(x, y, 7 - x, 7 - y) if min(x, y, 7 - x, 7 - y) < 3 else 3] for x in range(8)))
    h.map('t', ring)
    s.hat.map('t', ['........', '........', '..k..k..', '........', '........', '..k..k..', '........', '........'])
    s.hat.map('f', ['........', '........', '........', '........', '........', '........', '........', '.kkkkkk.'])

    b = s.body
    b.shade('grey')
    b.map('f', [STEPS, 'kkkkkkkk'] + bar_rows(8, 2, 2) + ['kkkkkkkk', STEPS[::-1]])
    b.map('b', [STEPS, 'kkkkkkkk'] + bar_rows(8, 0, 2, spine=True) + ['kkkkkkkk', STEPS[::-1]])
    b.map('r', ['jjjj', 'kkkk'] + ['YYYY', 'yyyy', 'yyyy', 'yyyy', 'yyyy', 'yyyy', 'yyyy', 'ZZZZ'] + ['kkkk', 'jjjj'])
    b.map('l', ['jjjj', 'kkkk'] + ['RRRR', 'rrrr', 'rrrr', 'rrrr', 'rrrr', 'rrrr', 'rrrr', 'EEEE'] + ['kkkk', 'jjjj'])
    b.map('t', ['kkkkkkkk', 'aaaaaaaa', 'aaaaaaaa', 'kkkkkkkk'])

    a = s.arm
    a.shade('grey')
    for face in 'frbl':
        a.map(face, ['jjjj', 'YYYY', 'yyyy', 'ZZZZ', 'kkkk', 'CCCC', 'cccc', 'KKKK', 'kkkk', 'GGGG', 'gggg', 'JJJJ'])
    a.map('t', ['kkkk', 'kkkk', 'kkkk', 'kkkk'])

    w = s.waist
    w.shade('grey')
    for face in 'fb':
        w.map(face, ['kkkkkkkk', 'PPPPRRRR', 'pppprrrr', 'pppprrrr', 'QQQQEEEE', 'jjjjjjjj'], y=6)
    for face, ch in (('r', 'P'), ('l', 'R')):
        w.map(face, ['kkkk', ch * 4, ch.lower() * 4, ch.lower() * 4, dark[ch] * 4, 'jjjj'], y=6)

    g = s.leg
    g.shade('grey')
    for face in 'frbl':
        g.map(face, ['RRRR', 'rrrr', 'rrrr', 'rrrr', 'EEEE', 'kkkk', 'NNNN', 'nnnn', 'nnnn', 'nnnn', 'UUUU', 'jjjj'])

    f = s.foot
    f.shade('grey')
    for face in 'frbl':
        f.map(face, ['kkkk', 'aabb', 'bbdd', 'ddee', 'eeff', 'hhii'], y=6)
    f.map('u', ['jjjj', 'jjjj', 'jjjj', 'jjjj'])

    lens = [20, 17, 20, 14, 20, 20, 12, 20, 16, 20]
    copykit.armor_tool.WING_SHAPES['bars'] = [''.join('#' if (y < 3 or y < lens[x]) else '.' for x in range(10)) for y in range(20)]
    wings(s, 'navy', 'bars', lining='navy', edge='navy')
    k = s.wing
    for x in range(10):
        for y in range(lens[x]):
            if BARCH[x] is None:
                k.put('b', x, y, STEPS[min(7, y * 8 // 20)])
            else:
                light, mid, deep = BARCH[x]
                k.put('b', x, y, light if y < 2 else deep if y >= lens[x] - 2 else mid)
    for x in range(10):
        for y in range(lens[x]):
            k.put('f', 9 - x, y, STEPS[min(7, 3 + y * 5 // 20)] if x not in (4, 5) else 'k')


# Who is still out there.

@humanoid('testcard_fringe')
def fringe(s):
    """The picture not quite lined up: a grey body with a magenta copy of itself a pixel to the left and a cyan one a pixel to the right, and two pairs of eyes that disagree."""
    s.ramp('mag', ['F8B0E8', 'E060C8', 'A02888', '601060'], 'MmQq')
    s.ramp('cy', ['B8F4FF', '58D0F0', '2890B8', '105878'], 'CcDd')
    s.ramp('grey', ['E8E8E8', 'B8B8B8', '808080'], 'GgH')
    s.cover('grey')
    s.body.rect('f', 0, 0, 4, 12, 'm').rect('f', 4, 0, 8, 12, 'c').vline('f', 3, 0, 12, 'M').vline('f', 4, 0, 12, 'C')
    s.body.rect('b', 0, 0, 4, 12, 'c').rect('b', 4, 0, 8, 12, 'm')
    s.arm.shade('mag', tone=1)
    for face in 'frbl':
        s.arm.vline(face, 0 if face in 'fr' else 3, 0, 12, 'C')
    s.leg.shade('cy', tone=1)
    s.leg.rect('f', 0, 8, 2, 12, 'm')
    s.head.shade('grey')
    s.head.rect('f', 1, 3, 3, 4, 'm').rect('f', 5, 3, 7, 4, 'm').rect('f', 2, 4, 4, 5, 'c').rect('f', 6, 4, 8, 5, 'c').hline('f', 6, 2, 6, 'H')
    k = s.kit
    k.at(-0.8, 5.8, 0, 9, 0.7, 6, '58D0F0')
    k.at(0.8, 6.6, 0, 9, 0.7, 6, 'E060C8')
    k.at(0, -5.4, 0, 9, 0.8, 5.6, 'B8B8B8')


@humanoid('testcard_sitter')
def sitter(s):
    """Somebody who dressed for the occasion and has waited a long time: a dark jacket, a white shirt, a red tie, a parting in the hair and a programme rolled up in one hand."""
    s.ramp('jacket', ['4A5878', '34405C', '222C44', '141C30'], 'JjIi')
    s.ramp('shirt', ['F4F4EC', 'D0D0C8', 'A0A098'], 'SsT')
    s.ramp('skin', ['D8D0C8', 'B4ACA4', '908880'], 'HhX')
    s.ramp('hair', ['706860', '504840', '30281C'], 'LlM')
    s.dot('R', 0xC83030)
    s.cover('jacket')
    s.body.rect('f', 2, 0, 6, 8, 'S').vline('f', 3, 0, 8, 'R').vline('f', 4, 0, 8, 'R')
    s.arm.shade('jacket', tone=1)
    s.leg.shade('jacket', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 2, 'l').vline('f', 3, 0, 2, 'M')
    s.head.rect('f', 1, 3, 3, 4, 'M').rect('f', 5, 3, 7, 4, 'M').hline('f', 6, 2, 6, 'X')
    s.head.rect('r', 0, 0, 8, 2, 'l').rect('l', 0, 0, 8, 2, 'l').rect('b', 0, 0, 8, 3, 'l')
    k = s.kit
    k.at(0, 5, 0, 8.4, 1.6, 8.4, '504840')
    k.at(-5.2, -4, 3, 1.4, 6, 1.4, 'F4F4EC', rot=('x', -20))


@humanoid('testcard_letterbox')
def letterbox(s):
    """The picture cut to a wide screen: a black bar across the forehead and another across the chin, a thin pale slice of face between them and a bar across the chest."""
    s.ramp('skin', ['E8E4E0', 'C4C0BC', '9C9894'], 'HhX')
    s.ramp('cloth', ['4C5058', '34383E', '22262A'], 'CcD')
    s.dot('k', 0x0C0C10)
    s.dot('B', 0x3A58D8)
    s.cover('cloth')
    s.body.rect('f', 0, 3, 8, 6, 'k').rect('b', 0, 3, 8, 6, 'k').hline('f', 6, 0, 8, 'B')
    s.arm.shade('cloth', tone=1)
    s.arm.rect('f', 0, 4, 4, 7, 'k').rect('r', 0, 4, 4, 7, 'k')
    s.leg.shade('cloth', tone=2)
    s.leg.rect('f', 0, 6, 4, 8, 'k')
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 3, 'k').rect('f', 0, 6, 8, 8, 'k').rect('f', 1, 3, 3, 4, 'k').rect('f', 5, 3, 7, 4, 'k')
    for face in 'rlb':
        s.head.rect(face, 0, 0, 8, 3, 'k').rect(face, 0, 6, 8, 8, 'k')
    k = s.kit
    k.at(0, 4.6, 0, 9.6, 1.0, 9.6, '0C0C10')
    k.at(0, -4.6, 0, 9.6, 1.0, 9.6, '0C0C10')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_testcard  # noqa: E402

places_testcard.draw(c)
