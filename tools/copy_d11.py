"""Copy D11, The Library: one catalogue scroll from the bench in C-11. A white harbour town in the sun with a hall 2,000 long, papyrus cream and honey on every wall,
ink blue on every label and the sea at every window. The two wall blocks, the foods and the boss's part are drawn by hand here (rows below)."""

from PIL import Image

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('d11')
c.world(sky=0x9CC8EC, fog=0xF2E6C8, clouds=0xFFFAEA, cloud_height=300, fog_start=170, fog_end=800, sun_at=18, daylight=1.0, stars=0.0, sunlight=0xFFE8B0, light=0x4A4636,
        music='minecraft:music.game', particle='white_ash', chance=0.002)
c.biome('white_harbour', grass=0xA8B66A, foliage=0x7E9C54, water=0x4FA6C8, sky=0x9EC9EC, fog=0xF2E8CC, particle='white_ash', chance=0.003, temp=0.75)
c.biome('physic_garden', grass=0x6FB04E, foliage=0x4E9A44, water=0x4FA6C8, sky=0x9EC9EC, fog=0xEEE8CC, particle='spore_blossom_air', chance=0.003, temp=0.7)
c.biome('papyrus_delta', grass=0x86B25A, foliage=0x62A04A, water=0x3F9AB8, sky=0xA2CAEA, fog=0xF0E8CC, particle='dripping_water', chance=0.003, temp=0.8)
c.biome('salt_shore', grass=0xBCB874, foliage=0x9CA460, water=0x4FB0D0, sky=0x9ACDEE, fog=0xF6ECD0, fog_end=700, particle='white_ash', chance=0.002, temp=0.8)

c.ground('library_ashlar', 'brick', 0xEDE6D0, accent=0xCFC6AA, second=0xF8F4E4)
c.ground('library_papyrus', 'weave', 0xD8C48A, accent=0xB89E5C, second=0xEAD9A6)


def _face(rows, colours):
    img = Image.new('RGBA', (16, 16))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            img.putpixel((x, y), colours[ch] + (255,))
    return img


def _rgb(v):
    return (v >> 16 & 255, v >> 8 & 255, v & 255)


# Honey wood in a lattice: a border, a grain and a darker inner edge, the frame of one pigeonhole.
PIGEON = ['h' * 16] + ['hl' + ('g' if (y * 5) % 7 == 0 else 'm') * 12 + ('d' if y % 2 else 'm') + 'h' for y in range(1, 15)] + ['h' * 16]
PIGEON = [r[:16] for r in PIGEON]
HONEY = {'h': _rgb(0x7A5424), 'l': _rgb(0xD8A650), 'm': _rgb(0xC8923C), 'g': _rgb(0xA87628), 'd': _rgb(0x8A5E26)}
c.faces['library_pigeonhole'] = _face(PIGEON, HONEY)
c.icons['library_pigeonhole'] = copykit._cube_icon(c.faces['library_pigeonhole'])

# The ends of rolled scrolls seen from the front, in a dark hole, with a label cord and a coloured tag.
SCROLLS = ['dddddddddddddddd', 'dccccdddccccddtd', 'cwwwwcddcwwwwcdd', 'cwkkwcddcwkkwcdd', 'cwkkwcddcwkkwcdd', 'cwwwwcddcwwwwcdd', 'dccccdddcccctddd', 'dddddddddddddddd',
           'dddccccdddddccdd', 'ddcwwwwcddddcwwc', 'ddcwkkwcddddcwkc', 'ddcwkkwcddddcwkc', 'ddcwwwwcddddcwwc', 'dddccccdddddccdd', 'dtddddddddddtddd', 'dddddddddddddddd']
INKS = {'d': _rgb(0x3A2A1A), 'c': _rgb(0xB89458), 'w': _rgb(0xF0E2B6), 'k': _rgb(0x8C6A38), 't': _rgb(0x2F5FA8)}
c.faces['library_scrolls'] = _face(SCROLLS, INKS)
c.icons['library_scrolls'] = copykit._cube_icon(c.faces['library_scrolls'])

c.ore('library_papyrite', 0xD8B860, 'leaf', 'twins', 'rod', host='library_ashlar')
c.ore('library_shelfiron', 0x9AA2AC, 'bar', 'block', 'plate', host='library_ashlar')
c.ore('library_tagsilver', 0xDCE4EC, 'drop', 'beads', 'disc', host='library_papyrus')
c.ore('library_ashless_gold', 0xF2D060, 'eye', 'lump', 'ingot', host='library_papyrus')

c.icon('library_index_card', 0xF0E6C4, [
    '................',
    '................',
    '..111111111111..',
    '..122222222223..',
    '..1b2222222223..',
    '..122222222223..',
    '..1bbbbbbb2223..',
    '..122222222223..',
    '..1bbbbbbbbb23..',
    '..122222222223..',
    '..1bbbbb222r23..',
    '..122222222223..',
    '..133333333333..',
    '...4444444444...',
    '................',
    '................'], b=0x2F5FA8, r=0xC24A38)
c.food('library_fig_roll', 'loaf', 0xB8864A, a=0xD8B070, b=0x5A2A3A, c=0xF0E2B6)
c.icon('library_papyrus_tea', 0xD8E8B0, [
    '................',
    '................',
    '....11111111....',
    '...1222222223...',
    '...1ccccccc3.55.',
    '...1ccccccc3.5.5',
    '...1ccccccc3.5.5',
    '...1ccccccc3.55.',
    '....1222223.5...',
    '....1222223.....',
    '.....13333......',
    '......444.......',
    '..666666666666..',
    '..677777777776..',
    '...6666666666...',
    '................'], c=0x9EBE62, **{'5': 0xE8E0C8, '6': 0xC8A870, '7': 0xE8D8A0})

paper = c.mat('cd11_paper', 'cloth', 0xF0E2B6)
honey = c.mat('cd11_honey', 'wood', 0xC8923C)
brass = c.mat('cd11_brass', 'metal', 0xD8B050)
steel = c.mat('cd11_steel', 'metal', 0xBCC4CC)
ink = c.mat('cd11_ink', 'enamel', 0x2F4A7C)
red = c.mat('cd11_red', 'enamel', 0xB8452E)
green = c.mat('cd11_green', 'enamel', 0x2F7A4C)
cord = c.mat('cd11_cord', 'wrap', 0xB8905A)
stone = c.mat('cd11_stone', 'rock', 0xEDE6D0)
glow = c.mat('cd11_glow', 'energy', 0xFFE8A0)
dark = c.mat('cd11_dark', 'rock', 0x3A2A1A)


@model('library_paper_knife', grip=(8, 1), motion='greatsword')
def paper_knife(m):
    """A long thin paper knife: a grip bound in cord, a brass guard shaped like a closed scroll, a narrow pale blade that is rolled into a curl at the tip."""
    haft(m, -7, 5, 1.8, honey, cord, [(-5.5, -2.5), (0, 2.5)], cap=brass)
    m.box(5.6, 5, 7, 10.4, 6.4, 9, brass)
    m.ring(8, 6, 1.8, 0.8, 1.4, brass, segs=10, plane='xz')
    m.ribbon([(8, 6.4), (8, 14), (8.4, 22), (9.4, 28.5)], 2.6, 0.8, 1.0, steel, edge=paper, edge_width=0.5)
    m.arc(10.8, 28.5, 1.8, 180, 420, 0.7, 1.0, steel, plane='xy')
    m.box(7.4, 8, 7.4, 8.6, 20, 8.6, glow, glow=True)


@model('library_date_stamp', grip=(8, 1), motion='hammer')
def date_stamp(m):
    """A rubber stamp on a short haft: a turned wooden knob, a brass collar, a thick block of rubber with a date wheel set in its side and a red pad of ink under it."""
    haft(m, -9, 14, 1.7, honey, cord, [(-7, -2.5), (3, 7)], cap=brass)
    m.box(5, 14, 5, 11, 16, 11, brass)
    m.box(4.2, 16, 4.2, 11.8, 24, 11.8, honey)
    m.box(3.6, 22, 3.6, 12.4, 24.6, 12.4, brass)
    m.ring(8, 20, 3.4, 0.8, 1.4, brass, segs=10, plane='yz')
    m.box(3.4, 24.6, 3.4, 12.6, 27, 12.6, red)
    m.box(4, 27, 4, 12, 28, 12, dark)
    m.box(11.8, 18, 6.8, 13, 22, 9.2, paper)


@model('library_shelf_hook', grip=(8, 6), motion='polearm')
def shelf_hook(m):
    """A long pole with a brass hook on the end and a short ladder-rung crosspiece partway up, wrapped at the grip with cord."""
    m.rod(8, -12, 25, 1.5, honey)
    m.rod(8, -3, 2, 2.2, cord)
    m.box(4.5, 12, 7.2, 11.5, 13.2, 8.8, honey)
    m.box(4.5, 17, 7.2, 11.5, 18.2, 8.8, honey)
    m.rod(8, 25, 26.4, 2.2, brass)
    m.arc(11, 28, 3.2, 90, 330, 0.9, 1.4, brass, plane='xy')
    m.spike(14, 26.5, 14.6, 24, 1.2, brass, depth=1.2, steps=3)


@model('library_reading_lamp', grip=(8, 0), motion='staff')
def reading_lamp(m):
    """A brass lamp on a pole: a round weighted foot, a thin stem, a bent neck and a green shade like a half bowl with a lit bulb under it."""
    haft(m, -9, 14, 1.6, honey, cord, [(-8, -3), (6, 10)], cap=brass)
    m.rod(8, 14, 24, 1.0, brass)
    m.arc(10, 24, 2.8, 0, 160, 0.8, 1.0, brass, plane='xy')
    m.cone(12.8, 22.5, 28, 4.8, 1.6, green, steps=4, facets=10)
    m.box(11.6, 21, 7, 14, 23, 9, glow, glow=True)
    m.box(4.6, 12.6, 4.6, 11.4, 14, 11.4, brass)


bow('library_pneumatic_tube', brass, honey, ink, accent=red, length=34, style='recurve', string='white_wool')
pickaxe('library_awl_pick', steel, honey, cord, accent=brass, length=22, style='mattock')
toolaxe('library_trimmer_axe', steel, honey, cord, accent=red, length=21, style='hatchet')
shovel('library_dust_scoop', brass, honey, cord, length=24, style='spade')
hoe('library_paste_hoe', steel, honey, cord, accent=paper, length=24, style='hoe')
fishing_rod('library_card_rod', 'wood_bamboo', cord, paper, accent=ink, length=36, style='reel')


@model('library_spectacles', kind='block')
def spectacles(m):
    """Round spectacles on a loop of wire: two thin brass rings with a pale lens in each, a bridge between and two arms folded back."""
    m.ring(4.8, 8, 3.2, 0.8, 1.2, brass, segs=12, plane='xy')
    m.ring(11.2, 8, 3.2, 0.8, 1.2, brass, segs=12, plane='xy')
    m.box(4.2, 7, 7.7, 5.8, 9, 8.3, glow, glow=True)
    m.box(10.6, 7, 7.7, 12.2, 9, 8.3, glow, glow=True)
    m.box(7.8, 8.4, 7.4, 8.2, 9.4, 8.6, brass)
    m.box(1, 8, 7.4, 1.8, 8.6, 11.6, brass)
    m.box(14.2, 8, 7.4, 15, 8.6, 11.6, brass)


@model('library_bookmark', kind='block')
def bookmark(m):
    """A long silk ribbon with a notched end and a gold tassel, a small brass clip at the top holding a pressed leaf."""
    m.box(6.4, 3, 7.4, 9.6, 14, 8.6, ink)
    m.box(6.4, 1.5, 7.4, 8, 3, 8.6, ink)
    m.box(8, 1.5, 7.4, 9.6, 3, 8.6, ink)
    m.box(7, 14, 7, 9, 15.4, 9, brass)
    m.box(7.4, 0, 7.4, 8.6, 1.6, 8.6, brass)
    m.box(6.8, 9, 7.2, 9.2, 11.6, 8.8, green)


@model('library_lending_card', kind='block')
def lending_card(m):
    """A stiff card with a pocket on its back, a red date stamped in a column on its face and a brass staple through one corner."""
    m.box(3.5, 1, 7.4, 12.5, 14.5, 8.6, paper)
    for y in (3, 5, 7, 9, 11):
        m.box(4.5, y, 8.6, 11.5, y + 0.5, 8.9, ink)
    m.box(4.5, 12.4, 8.6, 8, 13.4, 8.9, red)
    m.box(10, 12.6, 7.2, 11.6, 14, 9, brass)


@model('library_reader_helmet', kind='worn', gui=ICON_VIEW)
def scroll_helmet(m):
    """A scroll case worn as a helm: a tall brass-capped cylinder of cream parchment with ribbed bands, an open front for the face, a long label hanging off the top on a cord like a plume."""
    m.box(1.2, 2.4, 1.2, 14.8, 4, 14.8, brass)
    m.box(0.8, 4, 0.8, 15.2, 12.4, 15.2, paper)
    m.box(1.6, 12.4, 1.6, 14.4, 14.4, 14.4, paper)
    m.box(0.6, 6.2, 0.6, 15.4, 7, 15.4, honey)
    m.box(0.6, 9.4, 0.6, 15.4, 10.2, 15.4, honey)
    m.box(3.4, 14.4, 3.4, 12.6, 15.6, 12.6, brass)
    m.rod(8, 15.6, 18, 1.0, cord)
    m.box(6, 17, 7.4, 10, 25, 8.6, paper)
    m.box(6.6, 18, 8.6, 9.4, 24, 8.9, ink)
    m.box(7, 25, 7.4, 9, 26, 8.6, red)
    m.box(4, 4, -0.4, 12, 9, 0.8, dark)


@model('library_reader_chestplate', kind='worn', gui=ICON_VIEW)
def pigeonhole_chest(m):
    """A breastplate made of pigeonholes: a lattice of honey frames four across and four down, a rolled scroll end showing in each hole with a tag on a cord, shoulder rolls of rolled paper and, behind, a long cream robe like a cape."""
    m.box(3.8, 2.6, 5.6, 12.2, 13, 10.4, dark)
    for i in range(5):
        m.box(3.4, 2.6 + i * 2.1, 5.2, 12.6, 3.2 + i * 2.1, 5.8, honey)
    for i in range(5):
        m.box(3.4 + i * 2.2, 2.6, 5.2, 4 + i * 2.2, 13, 5.8, honey)
    for r in range(4):
        for k in range(4):
            m.box(4.2 + k * 2.2, 3.4 + r * 2.1, 4.4, 5.6 + k * 2.2, 4.8 + r * 2.1, 5.4, paper if (r + k) % 3 else ink)
    for x0, x1 in ((0.2, 4), (12, 15.8)):
        m.box(x0, 11, 4.8, x1, 14, 11.2, honey)
        m.rbox((x0 + x1) / 2, 14.4, 8, 3.6, 3.6, 5.8, paper, axis='z')
    m.box(3.2, 2.2, 10.8, 12.8, 13.4, 11.6, honey)
    m.box(3.6, 0, 11.6, 12.4, 12.8, 12.2, paper)
    m.box(4.6, 6, 12.2, 11.4, 6.8, 12.6, ink)
    m.box(7, 12.4, 4.4, 9, 13.8, 5.2, brass)


icons('library_reader', pieces=('leggings', 'boots'), main=paper, trim=honey, dark=dark, accent=ink, lit=glow, legs='wraps', boots='tall')


@armor('library_reader')
def reader(s):
    """A breastplate of honey pigeonholes with scroll ends in them, a long cream reading robe behind like a cape, a scroll case for a helmet with a label hanging off the top, felt slippers."""
    s.ramp('paper', ['FFF4D6', 'F0E2B6', 'D2BE88', 'A8946A'], 'PpQq')
    s.ramp('honey', ['E4B462', 'C8923C', '9A6C24', '6A4616'], 'HhJj')
    s.ramp('ink', ['5C82C0', '2F5FA8', '1E4380', '12285A'], 'BbNn')
    s.ramp('dark', ['5A4630', '3A2A1A', '2A1C10', '180F08'], 'DdKk')
    s.dot('R', 0xC24A38)
    s.ramp('gold', ['FFE9A8', 'E8C060', 'B08A30', '70561C'], 'GgYy')
    h = s.head
    h.shade('paper')
    h.map('f', ['GgGGGGgG', 'HhHhHhHh', 'PpPpPpPp', 'DdDddDdD', 'DKkdkdKD', 'PpPppPpP', 'HhHhHhHh', 'PqPqPqPq'])
    h.map('r', ['GgGGGGgG', 'HhHhHhHh', 'PpPpPpPp', 'PpBbPpPp', 'PpBbPpPp', 'PpPppPpP', 'HhHhHhHh', 'PqPqPqPq'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['GgGGGGgG', 'HhHhHhHh', 'PpPpPpPp', 'PpPpPpPp', 'PpPpPpPp', 'PpPppPpP', 'HhHhHhHh', 'PqPqPqPq'])
    h.map('t', ['GgGgGgGg', 'gGgGgGgG', 'GgGRRgGg', 'gGRRRRGg', 'GgGRRgGg', 'gGgGgGgG', 'GgGgGgGg', 'gGgGgGgG'])
    s.hat.map('f', ['........', '........', '........', '........', '........', '........', '........', '........'])
    b = s.body
    b.shade('paper')
    row = ['HhHhHhHh', 'HBbPHPpH', 'HhHhHhHh', 'HPpBHBbH', 'HhHhHhHh', 'HBbPHPpH', 'HhHhHhHh', 'HPpBHBbH', 'HhHhHhHh', 'HBbPHPpH', 'HhHhHhHh', 'jJjJjJjJ']
    b.map('f', row)
    b.map('b', ['jJjJjJjJ', 'PpPPpPpQ', 'PpPppPpQ', 'PpPBBPpQ', 'PpPBBPpQ', 'PpPppPpQ', 'PpPPpPpQ', 'PpPppPpQ', 'PpPppPpQ', 'PpPPpPpQ', 'PpPppPpQ', 'qQqQqQqQ'])
    for face in 'rl':
        b.map(face, ['HhHh', 'PpPq', 'HhHh', 'PpPq', 'HhHh', 'PpPq', 'HhHh', 'PpPq', 'HhHh', 'PpPq', 'HhHh', 'jJjJ'])
    b.map('t', ['HhHhHhHh', 'PpPPpPpQ', 'PpPPpPpQ', 'jJjJjJjJ'])
    a = s.arm
    a.shade('paper')
    for face in 'frbl':
        a.map(face, ['PpPq', 'PpPq', 'HhHh', 'PpPq', 'PpPq', 'PpPq', 'PpPq', 'HhHh', 'PpPq', 'PpPq', 'PpPq', 'qQqQ'])
    a.map('t', ['PpPq', 'HhHh', 'PpPq', 'qQqQ'])
    w = s.waist
    w.shade('paper')
    for face in 'fb':
        w.map(face, ['jJjJjJjJ', 'BbNnBbNn', 'PpPppPpP', 'PpPppPpP', 'PpPppPpP', 'qQqQqQqQ'], y=6)
    for face in 'rl':
        w.map(face, ['jJjJ', 'BbNn', 'PpPp', 'PpPp', 'PpPp', 'qQqQ'], y=6)
    g = s.leg
    g.shade('paper')
    for face in 'frbl':
        g.map(face, ['PpPq', 'PpPq', 'PpPq', 'PpPq', 'PpPq', 'PpPq', 'PpPq', 'HhHh', 'PpPq', 'PpPq', 'qQqQ', 'qQqQ'])
    f = s.foot
    f.shade('dark')
    for face in 'frbl':
        f.map(face, ['DdDd', 'dDdD', 'PpPp', 'PpPq', 'qQqQ', 'qQqQ'], y=6)
    f.map('u', ['dDDd', 'DddD', 'DddD', 'dDDd'])
    wings(s, 'paper', shape='cape', lining='honey', edge='honey')
    fw = s.wing
    for y in range(20):
        for x in range(10):
            fw.put('b', x, y, 'B' if x in (0, 9) else 'H' if y in (0, 19) else 'P' if (x + y) % 7 else 'p')
    for y in range(3, 17, 4):
        for x in range(2, 8):
            fw.put('b', x, y, 'b')
    fw.put('b', 4, 8, 'R')
    fw.put('b', 5, 9, 'R')
    for y in range(20):
        for x in range(10):
            fw.put('f', x, y, 'q' if x % 4 == 0 else 'Q')


@humanoid('library_copyist')
def copyist_look(s):
    """A hunched copyist in an ink-black apron over a cream shirt with a green eyeshade, blue stained hands, a quill behind the ear and a roll of paper under the arm."""
    s.ramp('shirt', ['FFF4D6', 'E8D8A8', 'C4B07C', '8E7C50'], 'WwXx')
    s.ramp('apron', ['4A5A7C', '2F3E5C', '1E2A44', '12182A'], 'AaNn')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.cover('shirt')
    s.body.rect('f', 1, 3, 7, 12, 'a').rect('f', 2, 5, 6, 7, 'A').vline('f', 1, 3, 12, 'N').vline('f', 6, 3, 12, 'N')
    s.arm.shade('shirt', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'N')
    s.leg.shade('apron')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.6, 0, 9.4, 1.0, 9.4, '2F7A4C')
    k.at(0, 4.4, 4.4, 9.4, 0.6, 2.8, '2F7A4C')
    k.at(4.6, 4.0, 1.0, 0.6, 5.0, 0.6, 'F0E2B6')
    k.at(-5.6, -3.6, 0.6, 1.6, 7.0, 6.0, 'F0E2B6')


@humanoid('library_runner')
def runner_look(s):
    """A small page runner in a yellow tunic and blue cap, a great stack of scrolls tied on the back taller than the head, a satchel at the hip and a scroll in each hand."""
    s.ramp('tunic', ['FFD870', 'E8B04A', 'B88426', '80581A'], 'YyOo')
    s.ramp('blue', ['6C9AE0', '2F5FA8', '1E4380', '12285A'], 'BbNn')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.cover('tunic')
    s.body.rect('f', 0, 5, 8, 6, 'b').vline('f', 4, 0, 12, 'o')
    s.arm.shade('tunic', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('blue')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.4, 0, 9.6, 1.8, 9.6, '2F5FA8')
    k.at(0, -5.0, -5.6, 9.0, 12.0, 3.6, 'F0E2B6')
    k.at(0, -2.0, -5.6, 9.4, 0.8, 3.8, 'B8905A')
    k.at(0, 3.0, -5.6, 9.4, 0.8, 3.8, 'B8905A')
    k.at(-5.4, -4.0, 1.4, 1.2, 1.2, 4.6, 'F0E2B6')
    k.at(5.4, -4.0, 1.4, 1.2, 1.2, 4.6, 'F0E2B6')


@humanoid('library_warden')
def warden_look(s):
    """The stack warden: tall and lean in a long brown coat with brass buttons, a flat cap, a ring of keys at the belt and a short ladder carried on the back with its feet above the head."""
    s.ramp('coat', ['9A7A52', '7A5C3A', '5A4226', '3A2A16'], 'CcOo')
    s.ramp('skin', ['E4C4A4', 'C4A084', '987860'], 'HhJ')
    s.ramp('brass', ['F0D878', 'C8A24A', '8A6A28'], 'BbQ')
    s.cover('coat')
    s.body.rect('f', 3, 0, 5, 12, 'o').rect('f', 3, 1, 4, 2, 'B').rect('f', 3, 5, 4, 6, 'B').rect('f', 3, 9, 4, 10, 'B')
    s.arm.shade('coat', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'H')
    s.leg.shade('coat')
    s.head.shade('skin')
    s.head.rect('f', 0, 3, 8, 4, 'O').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.4, 0, 9.4, 1.6, 9.4, '3A2A16')
    k.at(0, 4.4, 4.4, 9.4, 0.6, 2.4, '2A1C10')
    k.at(-3.2, 1.0, -5.2, 0.8, 22.0, 0.8, 'D8B070')
    k.at(3.2, 1.0, -5.2, 0.8, 22.0, 0.8, 'D8B070')
    for y in (-6, -2, 2, 6, 10):
        k.at(0, y, -5.2, 6.4, 0.7, 0.7, 'D8B070')
    k.at(-4.6, -4.0, 2.6, 1.4, 1.4, 0.8, 'C8A24A')


# Out on the shore and the dunes lie the things somebody left there while reading.
import places_library_land  # noqa: E402

places_library_land.draw(c)

# The reading rooms, the garden courts and the lighthouse stand at set spots round the great hall.
import places_library_rooms  # noqa: E402

places_library_rooms.draw(c)

# The harbour town, the quay and the ships.
import places_library_town  # noqa: E402

places_library_town.draw(c)
