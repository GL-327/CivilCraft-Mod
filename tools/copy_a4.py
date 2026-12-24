"""Copy A4, Margin: a doodle from the edge of a report. Pencil grey ground under ruled blue lines, a red margin line and stationery for armour and arms."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a4')

c.world(sky=0xE4E6EA, fog=0xD6D9DF, clouds=0xF6F6F8, cloud_height=300, fog_end=280, sun_at=42, daylight=0.9, stars=0.0, sunlight=0xFFF0D2, light=0x30343C,
        music='minecraft:music.game', particle='ash', chance=0.0015)
c.biome('ruled_plain', grass=0xB6BAC4, water=0x4A66C8, sky=0xE6E8EC, fog=0xDADCE2, particle='ash', chance=0.002, temp=0.6)
c.biome('pencil_hills', grass=0x8E929C, water=0x4A5E9C, sky=0xD8DADE, fog=0xC6C9D0, fog_end=200, particle='ash', chance=0.004, temp=0.4)
c.biome('ink_fen', grass=0x4E5A8C, water=0x1C2A78, sky=0xCDD1E2, fog=0xB6BCDA, fog_end=190, particle='ash', chance=0.003, temp=0.5)
c.biome('rubbed_waste', grass=0xE6D0D0, water=0x8A9AC8, sky=0xF0ECEA, fog=0xEAE2E0, particle='white_ash', chance=0.005, temp=0.7)

c.ground('ruled_page', 'lines', 0xDADCE0, accent=0x6A8AD0)
c.ground('pencil_shade', 'speckle', 0x7C808A, accent=0x3C4048)
c.ground('ink_crust', 'swirl', 0x26306C, accent=0x5470D0, second=0x141A44)
c.ground('eraser_crumb', 'sand', 0xE8B4B8, accent=0xF8DCDC)
c.ore('pencil_lead', 0x6C7080, 'bar', 'lump', 'rod', host='pencil_shade')
c.ore('staple_steel', 0xC4CCD8, 'hook', 'curl', 'coil', host='ruled_page')
c.ore('biro_ink', 0x3860E0, 'drop', 'flakes', 'bead', host='ink_crust')
c.ore('eraser_gum', 0xF4A4B4, 'cube', 'block', 'plate', host='eraser_crumb')
c.icon('red_pen_nib', 0xC83C3C, ['', '', '.......33', '......3113', '.....31123', '....31123', '...31123', '..31123', '..3112', '.k312', '.kk1', 'kk'], k=0x2A2A2E)
c.food('meeting_biscuit', 'tablet', 0xD8B070, a=0xF0D498, b=0xA87C40, c=0x6A4A28)
c.food('desk_tea', 'bowl', 0x8A5A3A, a=0xF4F0E8, b=0xB07848, c=0x5A3A22)

paper = c.mat('ca4_paper', 'enamel', 0xEFEADB)
lead = c.mat('ca4_lead', 'metal', 0x5A5E68)
blue = c.mat('ca4_blue', 'enamel', 0x4A78D0)
red = c.mat('ca4_red', 'enamel', 0xC83C3C)
yellow = c.mat('ca4_yellow', 'enamel', 0xE8C040)
pink = c.mat('ca4_pink', 'clay', 0xE8A0A8)
chrome = c.mat('ca4_chrome', 'metal', 0xC4CCD8)
glow = c.mat('ca4_glow', 'energy', 0x8CB4FF)


@model('steel_rule', grip=(8, 2), motion='greatsword')
def steel_rule(m):
    """A engineer's rule with the grip at the zero end. The edge is notched with a tick every two units and the one at the ten is long."""
    haft(m, -6, 4, 1.8, 'wood_birch', chrome, [(-5, -3), (1, 3)], cap=chrome)
    m.box(4.6, 4, 7, 11.4, 5.4, 9, chrome)
    m.box(6.2, 5.4, 7.3, 9.8, 27, 8.7, 'steel')
    m.box(6.4, 27, 7.4, 9.6, 28.4, 8.6, 'steel')
    m.box(7, 28.4, 7.6, 9, 29.6, 8.4, 'steel')
    for i in range(0, 22, 2):
        long = i % 10 == 0
        m.box(5.4 if long else 5.8, 6.6 + i, 7.2, 6.3, 7 + i, 8.8, lead)
    m.box(7.4, 23, 7.2, 8.6, 25, 8.8, lead)
    m.box(7.6, 8, 7.6, 8.4, 21, 8.4, glow, glow=True)


@model('sharpened_pencil', grip=(8, 6), motion='polearm')
def sharpened_pencil(m):
    """A full length pencil gone to a spear: yellow barrel with a blue band every six units, a shaved wooden cone, a lead point and the rubber still on the heel."""
    m.box(6.8, -10, 6.8, 9.2, 18, 9.2, yellow)
    for y in (-4, 2, 8, 13):
        m.box(6.5, y, 6.5, 9.5, y + 0.8, 9.5, blue)
    m.box(6.4, -10, 6.4, 9.6, -8, 9.6, chrome)
    m.box(6.7, -14, 6.7, 9.3, -10, 9.3, pink)
    m.cone(8, 18, 25, 1.6, 0.5, 'wood_birch', steps=3)
    m.cone(8, 25, 31, 0.9, 0.15, lead, steps=2)
    m.box(7.6, 4, 6.5, 8.4, 6, 7, lead)


bow('rubber_band_bow', yellow, lead, chrome, accent=red, length=34, style='recurve', string='red_wool')


@model('three_hole_punch', grip=(8, 0), motion='hammer')
def three_hole_punch(m):
    """A heavy three hole punch on a stub of handle: a steel bed, three pins standing under the arm and the tray of little white circles at the back."""
    haft(m, -8, 12, 1.8, 'wood_dark_oak', chrome, [(-7, -5), (6, 8)], cap=chrome)
    m.box(2.5, 12, 4.5, 13.5, 14.5, 11.5, lead)
    for x in (4.2, 8, 11.8):
        m.box(x - 0.7, 14.5, 6.6, x + 0.7, 17, 8.4, 'steel')
    m.box(2.5, 17, 4.5, 13.5, 19.6, 11.5, red)
    m.box(1.8, 19.6, 5.5, 14.2, 21, 10.5, chrome)
    m.box(3.2, 12, 11.5, 12.8, 14, 14, chrome)
    for x in (4.6, 8, 11.4):
        m.box(x - 0.6, 14, 11.7, x + 0.6, 14.5, 12.9, paper)


@model('stapler', grip=(8, 2), motion='staff')
def stapler(m):
    """A desk stapler turned into a staff: the base plate, a long arm with the hinge at the back and the strip of staples showing at the mouth."""
    haft(m, -10, 12, 1.5, 'wood_dark_oak', chrome, [(-9, -7), (4, 5)])
    m.box(5.8, 12, 5.2, 10.2, 14, 10.8, lead)
    m.box(5.4, 14, 5.2, 10.6, 17, 10.8, blue)
    m.box(5.8, 17, 5.6, 10.2, 28, 10.4, blue)
    m.box(6.2, 28, 6, 9.8, 30, 10, lead)
    m.box(7, 14, 4.6, 9, 14.8, 5.2, chrome)
    for y in (18, 22, 25):
        m.box(5.4, y, 5.4, 10.6, y + 0.7, 10.6, chrome)
    m.box(7.2, 19, 5.1, 8.8, 27, 5.7, glow, glow=True)


pickaxe('drafting_pick', lead, 'wood_birch', chrome, accent=red, length=22, style='straight')
toolaxe('paper_cutter', chrome, 'wood_dark_oak', lead, accent=red, length=21, style='broad', flip=False)
shovel('dustpan', blue, 'wood_birch', chrome, length=24, style='scoop')
hoe('spiral_rake', chrome, 'wood_birch', lead, length=24, style='hoe')
fishing_rod('bobbin_rod', 'wood_bamboo', red, chrome, accent=glow, length=36, style='reel')


@model('paperclip', kind='block')
def paperclip(m):
    m.box(4.4, 2, 7.6, 11.6, 3, 8.4, chrome)
    m.box(4.4, 2, 7.6, 5.4, 12, 8.4, chrome)
    m.box(4.4, 11, 7.6, 11.6, 12, 8.4, chrome)
    m.box(10.6, 4.4, 7.6, 11.6, 12, 8.4, chrome)
    m.box(6.4, 4.4, 7.6, 11.6, 5.4, 8.4, chrome)
    m.box(6.4, 4.4, 7.6, 7.4, 9.6, 8.4, chrome)
    m.box(7.4, 8.6, 7.6, 9, 9.6, 8.4, chrome)
    m.box(8.2, 5.4, 7.4, 8.8, 5.8, 8.6, glow, glow=True)


@model('eraser_stub', kind='block')
def eraser_stub(m):
    m.box(3, 1, 5, 13, 6, 11, pink)
    m.box(3, 1, 5, 7.4, 6, 11, paper)
    m.box(3, 1, 5, 7.4, 1.6, 11, blue)
    m.box(7.4, 6, 6, 12, 6.5, 10, lead)
    m.box(9, 2, 4.8, 11.5, 3, 5, lead)


@model('biro_stub', kind='block')
def biro_stub(m):
    m.box(7, 1, 7, 9, 12, 9, blue)
    m.box(6.6, 1, 6.6, 9.4, 3, 9.4, chrome)
    m.box(7.2, 12, 7.2, 8.8, 13, 8.8, chrome)
    m.cone(8, 12, 15, 0.8, 0.2, chrome, steps=2)
    m.box(9, 6, 8.4, 9.8, 12, 9, chrome)
    m.box(7.6, 4, 7.6, 8.4, 9, 8.4, glow, glow=True)


@model('foolscap_helmet', kind='worn', gui=ICON_VIEW)
def foolscap_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 8, 15.2, paper)
    m.box(0.5, 4.4, 0.4, 15.5, 4.9, 0.8, blue)
    m.box(0.5, 6.2, 0.4, 15.5, 6.7, 0.8, blue)
    m.box(-2, 8, 2, 18, 10, 14, paper)
    m.box(-2.4, 9.6, 2, 18.4, 10.4, 14, red)
    m.box(-2, 10, 3.2, 2, 15, 12.8, paper)
    m.box(14, 10, 3.2, 18, 15, 12.8, paper)
    m.box(-2, 15, 5, 0.6, 17.5, 11, paper)
    m.box(15.4, 15, 5, 18, 17.5, 11, paper)
    m.box(3, 5.4, 0.3, 13, 6, 0.7, red)


@model('foolscap_chestplate', kind='worn', gui=ICON_VIEW)
def foolscap_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, lead)
    m.box(3.4, 3, 4.2, 12.6, 13.2, 5.2, 'wood_birch')
    m.box(4, 3.6, 3.9, 12, 12, 4.2, paper)
    for y in (5, 7, 9, 11):
        m.box(4.4, y, 3.6, 11.8, y + 0.35, 3.9, blue)
    m.box(5.4, 3.6, 3.5, 5.8, 12, 3.9, red)
    m.box(6, 12.4, 3.4, 10, 14.6, 5.4, chrome)
    m.box(7.2, 12.8, 3.2, 8.8, 13.6, 3.6, lead)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, lead)
        for k in range(4):
            y = 10 + k * 1
            m.box(x0 - 0.3, y, 7.4, x1 + 0.3, y + 0.4, 8.6, chrome)
    m.box(11.4, 9, 3.3, 12.4, 19, 4.3, yellow)
    m.cone(12, 19, 21, 0.6, 0.15, 'wood_birch', steps=1)
    m.box(11.3, 8.4, 3.2, 12.5, 9, 4.4, pink)


icons('foolscap', pieces=('leggings', 'boots'), main=lead, trim=chrome, dark=blue, accent=paper, lit=red, legs='full', boots='tall')


@armor('foolscap')
def foolscap(s):
    """A set of loose paper and a clipboard: a folded paper hat with two points, a report board strapped on the chest with the pencil still tucked in
    it, spiral bound arms and legs, boots of rubber and a swept wing of paper behind that folds out like a dart."""
    s.ramp('paper', ['FBF8EE', 'E6E0CC', 'C4BCA4', '8C8470'], 'PpqQ')
    s.ramp('blue', ['A8C4F4', '6E94E0', '3C62B8', '203C80'], 'LlmM')
    s.ramp('red', ['F08C8C', 'D04848', 'A02828', '601818'], 'RrsS')
    s.ramp('lead', ['8C909A', '60646E', '3E424C', '22262E'], 'GgjJ')
    s.ramp('metal', ['F4F8FF', 'C4CCD8', '8890A0'], 'CcK')
    s.ramp('wood', ['9A7A52', '7A5C3A', '583E24', '342414'], 'WwoO')
    s.ramp('pink', ['F8C4CC', 'E8949E', 'B86470'], 'EeD')
    s.ramp('yellow', ['F8E070', 'D8B838', 'A08820'], 'YyZ')

    h = s.head
    h.shade('paper')
    for face in 'frbl':
        for y in (3, 5):
            h.hline(face, y, 0, 7, 'm')
    h.hline('f', 6, 1, 6, 'r')
    h.vline('f', 0, 0, 7, 'q')
    h.vline('f', 7, 0, 7, 'q')
    h.rect('t', 0, 0, 7, 0, 'r')
    # The hat: a hull that flares out past the head, two points rising at the ends and a red edge.
    s.hat.map('f', ['pP....Pp', 'pPP..PPp', 'PpPPPPpP', 'RrRRRRrR', '........', '........', '........', '........'])
    s.hat.map('b', ['pP....Pp', 'pPP..PPp', 'PpPPPPpP', 'RrRRRRrR', '........', '........', '........', '........'])
    s.hat.map('r', ['PPPPPPPP', 'PpPPPPpq', 'PpppppqQ', 'RrRRRRrs', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('t', ['RRRRRRRR', 'RpPPPPpR', 'RPPpPPPR', 'RPPPPpPR', 'RPpPPPPR', 'RPPPPPpR', 'RpPPPPpR', 'RRRRRRRR'])

    b = s.body
    b.shade('lead')
    rows = ['WwcCCcwW']
    for y in range(1, 10):
        row = list('WPrPPPPW')
        if y % 2 == 0:
            row[3:7] = 'mmmm'
        rows.append(''.join(row))
    rows += ['WwwwwwwO', 'GgGGGgGj']
    b.map('f', rows)
    b.map('b', ['GgGGGgGj', 'GgGgGGgj', 'GgGGGgGj', 'GgGgGGgj', 'GgGGGgGj', 'GgGgGGgj', 'GgGGGgGj', 'GgGgGGgj', 'GgGGGgGj', 'GgGgGGgj', 'GgGGGgGj', 'JjJjJjJj'])
    for face in 'rl':
        b.map(face, ['GggJ', 'GggJ', 'GggJ', 'CcgJ', 'GggJ', 'GggJ', 'GggJ', 'CcgJ', 'GggJ', 'GggJ', 'GggJ', 'JjjJ'])
    b.map('t', ['GgGGGgGj', 'GgGGGgGj', 'GgGGGgGj', 'JjJjJjJj'])
    b.put('f', 7, 2, 'Y')
    b.put('f', 7, 3, 'y')
    b.put('f', 7, 4, 'y')
    b.put('f', 7, 5, 'y')
    b.put('f', 7, 6, 'y')
    a = s.arm
    a.shade('lead')
    for face in 'frbl':
        a.map(face, ['GggJ', 'CcCK', 'GggJ', 'GggJ', 'CcCK', 'GggJ', 'GggJ', 'CcCK', 'GggJ', 'GggJ', 'CcCK', 'JjjJ'])
    a.map('t', ['CcCK', 'CGGK', 'CGGK', 'KKKK'])
    w = s.waist
    w.shade('lead')
    for face in 'fb':
        w.map(face, ['CcCcCcCc', 'GgGGGgGj', 'GPrPPPPg', 'GgGGGgGj', 'GgGGGgGj', 'JjJjJjJj'], y=6)
    w.map('r', ['CcCc', 'GggG', 'GPPg', 'GggG', 'GggG', 'JjJj'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('lead')
    for face in 'frbl':
        g.map(face, ['CccK', 'GggJ', 'GggJ', 'CccK', 'GggJ', 'GggJ', 'CccK', 'GggJ', 'GggJ', 'CccK', 'GggJ', 'JjjJ'])
    f = s.foot
    f.shade('pink')
    for face in 'frbl':
        f.map(face, ['EeeD', 'EeeD', 'EeeD', 'EEee', 'CcCc', 'DDDD'], y=6)
    f.map('f', ['EeeD', 'EeeD', 'ELLE', 'EEee', 'CcCc', 'DDDD'], y=6)
    f.map('u', ['DDDD', 'DeeD', 'DeeD', 'DDDD'])

    # The wing: a dart. One long edge on the hinge and a point at the far corner, a red margin and blue ruling on it.
    lens = [20, 19, 18, 16, 14, 12, 9, 7, 4, 2]
    copykit.armor_tool.WING_SHAPES['dart'] = [''.join('#' if y < lens[x] else '.' for x in range(10)) for y in range(20)]
    wings(s, 'paper', 'dart', lining='paper', edge='blue')
    k = s.wing
    for x in range(10):
        for y in range(lens[x]):
            if x == 1:
                ch = 'r'
            elif y % 4 == 2 and x > 1:
                ch = 'l'
            else:
                continue
            k.put('b', x, y, ch)
    for x in range(10):
        for y in range(lens[x]):
            if y % 5 == 3 and x < 8:
                k.put('f', 9 - x, y, 'q')


# Who is out there.

@humanoid('margin_scribble')
def scribble(s):
    """A knot of pencil scribble that got up. It is mostly loops, with two eyes where the loops thin out and a halo of rings that keeps going round."""
    s.ramp('lead', ['6A6E78', '46494F', '2A2C32', '121316'], 'LlmM')
    s.ramp('paper', ['F4F0E6', 'D8D2C0', 'A8A090'], 'PpQ')
    s.cover('lead')
    for part in (s.body, s.arm, s.leg):
        part.shade('lead', tone=1)
    s.body.rect('f', 0, 1, 8, 1, 'M').rect('f', 1, 3, 7, 3, 'M').rect('f', 0, 5, 8, 5, 'M').rect('f', 1, 7, 7, 7, 'M').rect('f', 0, 9, 8, 9, 'M')
    s.arm.rect('f', 0, 2, 3, 2, 'M').rect('f', 0, 6, 3, 6, 'M').rect('f', 0, 10, 3, 10, 'M')
    s.head.shade('lead', tone=1)
    s.head.rect('f', 1, 3, 3, 4, 'P').rect('f', 5, 3, 7, 4, 'P').rect('f', 2, 3, 2, 3, 'M').rect('f', 6, 3, 6, 3, 'M').hline('f', 6, 2, 6, 'M')
    k = s.kit
    for i in range(5):
        k.at(0, 4.2 + i * 0.5, 0, 9.4 - i * 0.2, 0.4, 9.4 - i * 0.2, '2A2C32' if i % 2 else '46494F')
    k.at(0, 0.5, 4.2, 6, 0.4, 0.4, '121316')


@humanoid('margin_stickfig')
def stickfig(s):
    """The one in the corner of the page: a body made of single lines, a head that is a hollow ring with a smile and no hands worth the name."""
    s.ramp('paper', ['F8F4EA', 'E0DAC8', 'B0A890', '70685A'], 'PpqQ')
    s.ramp('ink', ['5A78D0', '3C54A8', '243474', '121C48'], 'IiuU')
    s.cover('paper')
    s.body.shade('paper', tone=2)
    s.body.vline('f', 3, 0, 11, 'U').vline('f', 4, 0, 11, 'U')
    s.arm.shade('paper', tone=2)
    for face in 'frbl':
        s.arm.vline(face, 1, 0, 11, 'U')
    s.leg.shade('paper', tone=2)
    for face in 'frbl':
        s.leg.vline(face, 1, 0, 11, 'U')
    s.head.shade('paper')
    s.head.rect('f', 2, 2, 2, 3, 'U').rect('f', 5, 2, 5, 3, 'U').hline('f', 5, 2, 5, 'U').put('f', 1, 4, 'U')
    s.head.put('f', 6, 4, 'U')
    k = s.kit
    k.at(0, 6.4, 0, 9.4, 1.0, 1.0, '3C54A8')
    k.at(0, 6.4, 0, 1.0, 1.0, 9.4, '3C54A8')
    k.at(0, 2.4, 0, 12, 1.0, 1.0, '3C54A8')


@humanoid('margin_circler')
def circler(s):
    """The one that goes round marking what it does not like: a grey coat, a red pen held like a dagger and a red ring floating in the air round its middle."""
    s.ramp('coat', ['8E909A', '6A6C76', '484A54', '2A2C34'], 'CcdD')
    s.ramp('red', ['F08C8C', 'D04848', 'A02828', '601818'], 'RrsS')
    s.ramp('skin', ['D8D2C4', 'B0AA9C', '847E70'], 'Hhj')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').rect('f', 0, 9, 8, 9, 'r')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    s.head.rect('f', 0, 0, 8, 1, 'R')
    k = s.kit
    k.at(-4.6, 0.5, 1.6, 0.9, 5.4, 0.9, 'A02828', rot=('z', 24))
    k.at(-5.3, 3.4, 1.6, 1.2, 1.4, 1.2, '2A2C34')
    for x, z, sx, sz in ((0, 6.4, 13, 1), (0, -6.4, 13, 1), (6.4, 0, 1, 13), (-6.4, 0, 1, 13)):
        k.at(x, 4.4, z, sx, 0.9, sz, 'D04848')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_margin  # noqa: E402

places_margin.draw(c)
