"""Copy 35, Paper Dunes: an archive moved out here so nobody would read it. Manila and shred cream under a flat office light, with ink black for every bar, stamp red for every verdict and carbon blue for the copies."""

import math
import random

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('35')
c.world(sky=0xD6D1BC, fog=0xE8E2CC, clouds=0xFBF7EA, cloud_height=300, fog_end=280, sun_at=22, daylight=0.92, stars=0.0, sunlight=0xF2F6E2, light=0x3A3A34,
        music='minecraft:music.game', particle='white_ash', chance=0.003)
c.biome('shred_dunes', grass=0xE8E0C6, water=0x1A1A24, sky=0xDDD8C2, fog=0xEEE9D4, particle='white_ash', chance=0.009, temp=0.9)
c.biome('shelf_canyons', grass=0xBCAB82, water=0x2A2A34, sky=0xB9B198, fog=0xCEC5A8, fog_end=160, particle='ash', chance=0.004, temp=0.7)
c.biome('redaction_flats', grass=0xD9D1B8, water=0x08080E, sky=0xD0CBB7, fog=0xE3DDC7, particle='smoke', chance=0.002, temp=0.8)
c.biome('carbon_copies', grass=0x7C90C8, water=0x2C3C86, sky=0xB9C5DD, fog=0xCDD7E9, fog_end=200, particle='snowflake', chance=0.004, temp=0.4)

c.ground('shred_drift', 'lines', 0xEAE2CC, accent=0xB9AF92, second=0xFAF5E6)
c.ground('file_stack', 'strata', 0xC8B488, accent=0x8A7048, second=0xE6D8B0)
c.ground('black_bar', 'plain', 0x17171D, accent=0x2D2D38)
c.ground('carbon_sheet', 'lines', 0x2E40A0, accent=0x4C62C0, second=0x1E2C78)
c.ore('pulpstone', 0xBBA98A, 'clump', 'lump', 'cube', host='shred_drift')
c.ore('staple_iron', 0xB4BCCC, 'bar', 'twins', 'ingot', host='file_stack')
c.ore('redact', 0x24242C, 'eye', 'crust', 'disc', host='file_stack')
c.ore('carbon_blue', 0x3C54C8, 'wire', 'curl', 'plate', host='black_bar')
c.icon('misfiled_tab', 0xD4C08C, ['', '', '..11111', '..1222211111111', '..12222222222233', '..12kkkkkk222233', '..12222222222233', '..12kkkk222r2233', '..12222222rr2233',
                                  '..12kkkkkkk22233', '..12222222222233', '..1333333333333', '..4444444444444'], k=0x1A1A22, r=0xB8322E)
c.food('canteen_bun', 'loaf', 0xD8B070, a=0xF0D8A0, b=0xA8783C, c=0x6A4A28)
c.food('forgotten_tea', 'kettle', 0x9C6A38, a=0xC89050, b=0x5A3A1C, c=0xE8E0D0)

paper = c.mat('c35_paper', 'cloth', 0xEADFC0)
ink = c.mat('c35_ink', 'satin', 0x1C1C26)
manila = c.mat('c35_manila', 'clay', 0xC8B488)
steelm = c.mat('c35_staple', 'metal', 0xB4BCCC)
carb = c.mat('c35_carbon', 'satin', 0x2E40A0)
stampm = c.mat('c35_stamp', 'enamel', 0xB8322E)
glow = c.mat('c35_glint', 'energy', 0x8CA4FF)


@model('paper_knife', grip=(8, 1), motion='dagger')
def paper_knife(m):
    """A letter opener: a long flat blade that stops in a rounded point, a ring pommel and a wax seal on the guard."""
    haft(m, -6, 6, 1.6, 'wood_dark_oak', ink, [(-5, -3), (1, 3)])
    m.ring(8, -8.4, 2.2, 0.7, 1.2, steelm)
    m.box(5.0, 6, 7, 11.0, 7.4, 9, steelm)
    m.box(7.2, 6.4, 6.6, 8.8, 7.4, 7, stampm)
    for i in range(13):
        w = 2.3 - i * 0.14
        m.box(8 - w, 7.4 + i * 1.8, 7.5, 8 + w, 9.2 + i * 1.8, 8.5, steelm)
    m.box(7.5, 30.8, 7.5, 8.5, 31.6, 8.5, steelm)
    m.box(7.7, 9, 8.5, 8.3, 26, 8.7, paper)
    m.box(6.8, 12, 8.4, 9.2, 13.2, 8.7, ink)


@model('hole_punch', grip=(8, 6), motion='polearm')
def hole_punch(m):
    """A long shaft with a punch's jaw at the end: two arms, a pin between them and three round chads dropping out below."""
    m.box(7.2, -12, 7.2, 8.8, 22, 8.8, 'wood_dark_oak')
    for y in (-8, 0, 8):
        m.box(6.8, y, 6.8, 9.2, y + 1.2, 9.2, ink)
    m.box(5, 22, 6.6, 11, 23.6, 9.4, steelm)
    m.box(5, 23.6, 7, 6.6, 29.6, 9, steelm)
    m.box(9.4, 23.6, 7, 11, 29.6, 9, steelm)
    m.box(5, 29.6, 6.6, 11, 31, 9.4, steelm)
    m.box(7.2, 23.6, 7.2, 8.8, 28.4, 8.8, 'dark_iron')
    m.box(7.4, 28.4, 7.4, 8.6, 29.6, 8.6, stampm)
    for x, y in ((10.6, 16.5), (4.6, 12.5), (11.2, 6.5)):
        m.box(x, y, 7.4, x + 1.4, y + 0.5, 8.6, paper)


bow('fanfold_bow', paper, 'wood_dark_oak', steelm, accent=ink, length=36, style='recurve', string='white_wool')


@model('shredder_maul', grip=(8, 0), motion='hammer')
def shredder_maul(m):
    """The cutting drum of a shredder: a steel housing across the top of the haft with a comb of teeth top and bottom and strips of paper hanging out of it."""
    haft(m, -8, 14, 1.8, 'wood_dark_oak', steelm, [(-7, -5), (8, 10)], cap=steelm)
    m.box(2, 14, 4.8, 14, 24, 11.2, 'dark_iron')
    m.box(1.4, 16, 5.6, 14.6, 22, 10.4, steelm)
    for i in range(7):
        m.box(2.2 + i * 1.7, 24, 5.2, 3.2 + i * 1.7, 25.8, 10.8, steelm)
        m.box(2.2 + i * 1.7, 12.2, 5.2, 3.2 + i * 1.7, 14, 10.8, steelm)
    m.box(2, 18.4, 4.5, 14, 19.6, 4.9, ink)
    m.box(2, 18.4, 11.1, 14, 19.6, 11.5, ink)
    for i in range(5):
        m.box(3 + i * 2.2, 5.5 + (i % 3) * 1.4, 5.6 + (i % 2), 3.8 + i * 2.2, 12.2, 6.1 + (i % 2), paper)
    m.box(12.6, 15.6, 3.8, 14.2, 17.2, 4.8, stampm)


@model('black_marker', grip=(8, 2), motion='staff')
def black_marker(m):
    """A marker as long as a staff: ink body, a paper cap band with a red label, a felt tip and a drip that has not fallen yet."""
    m.box(6.2, -8, 6.2, 9.8, 18, 9.8, ink)
    m.box(5.8, 3, 5.8, 10.2, 8.6, 10.2, paper)
    m.box(5.9, 5, 5.9, 10.1, 6.6, 10.1, stampm)
    m.box(5.6, 18, 5.6, 10.4, 19.4, 10.4, steelm)
    m.cone(8, 19.4, 26, 1.9, 0.7, ink, steps=4, facets=8)
    m.box(7.5, 26, 7.5, 8.5, 27.6, 8.5, carb, glow=True)
    m.box(8.8, 21, 7.7, 9.4, 24.4, 8.3, ink)
    m.box(8.9, 19.6, 7.8, 9.3, 21, 8.2, ink)


pickaxe('index_pick', steelm, 'wood_dark_oak', ink, accent=stampm, length=22, style='mattock')
toolaxe('trimmer_axe', steelm, 'wood_dark_oak', ink, accent=stampm, length=21, style='broad')
shovel('shred_scoop', manila, 'wood_dark_oak', steelm, length=24, style='scoop')
hoe('ruled_hoe', steelm, 'wood_dark_oak', ink, length=24, style='sickle')
fishing_rod('ribbon_rod', 'wood_bamboo', ink, steelm, accent=stampm, length=36, style='reel')


@model('binder_clip', kind='block')
def binder_clip(m):
    m.box(3.4, 1, 6, 12.6, 5.4, 10, ink)
    m.box(4.6, 5.4, 6.4, 11.4, 6.6, 9.6, ink)
    m.box(2.6, 5.4, 7.5, 3.4, 12, 8.5, steelm)
    m.box(12.6, 5.4, 7.5, 13.4, 12, 8.5, steelm)
    m.box(2.6, 12, 7.5, 6, 12.8, 8.5, steelm)
    m.box(10, 12, 7.5, 13.4, 12.8, 8.5, steelm)
    m.box(5, 1.2, 5.8, 11, 2, 6, paper)


@model('carbon_slip', kind='block')
def carbon_slip(m):
    m.box(2, 1, 3, 13, 1.6, 13, carb)
    m.box(3.6, 1.6, 4.6, 14.6, 2.2, 14.6, paper)
    for z, w in ((6.2, 9), (7.8, 6), (9.4, 8), (11.0, 4)):
        m.box(5, 2.2, z, 5 + w, 2.6, z + 0.7, ink)
    m.box(7, 2.6, 7.6, 11, 2.9, 8.7, ink)
    m.box(11, 2.2, 12, 14, 2.6, 14, stampm)
    m.box(2, 1.6, 3, 5, 2, 6, carb, glow=True)


@model('rubber_stamp', kind='block')
def rubber_stamp(m):
    m.box(2.4, 1, 2.4, 13.6, 2, 13.6, 'dark_iron')
    m.box(3.4, 2, 3.4, 12.6, 3.2, 12.6, stampm)
    m.box(5, 3.2, 5, 11, 4, 11, 'dark_iron')
    m.cone(8, 4, 9.2, 2.0, 1.2, 'wood_dark_oak', steps=3)
    m.box(4.6, 9.2, 4.6, 11.4, 11.6, 11.4, 'wood_dark_oak')
    m.box(5.4, 11.6, 5.4, 10.6, 12.2, 10.6, 'wood_dark_oak')


@model('unread_helmet', kind='worn', gui=ICON_VIEW)
def unread_helmet(m):
    """A paper hood with two black bars bolted across the face and a bundle of pages standing out of the crown under a binder clip."""
    m.box(0.8, 2.6, 0.8, 15.2, 12.4, 15.2, paper)
    m.box(0.5, 7.2, 0.3, 15.5, 9.8, 1.0, ink)
    m.box(0.3, 7.2, 0.5, 1.0, 9.8, 15.5, ink)
    m.box(15.0, 7.2, 0.5, 15.7, 9.8, 15.5, ink)
    m.box(4, 3.4, 0.3, 12, 5.2, 1.0, ink)
    for x in (1.6, 14.4):
        m.box(x - 0.6, 7.8, 0.1, x + 0.6, 9.2, 0.4, steelm)
    for i, (x, lean, top) in enumerate(((3.2, -4, 22), (6, -1.5, 25), (8.4, 0, 27), (10.8, 2, 25), (13, 5, 21))):
        m.rbox(x, 17, 8, 4.0, top - 12, 0.5, paper if i % 2 else manila, axis='z', angle=lean * 3)
        m.box(x - 1.4 + lean * 0.5, 15 + i, 8.3, x + 1.4 + lean * 0.5, 16 + i, 8.7, ink)
    m.box(4.4, 11.6, 6, 11.6, 14.4, 10, ink)
    m.box(3.6, 13.6, 7.4, 4.4, 17, 8.6, steelm)
    m.box(11.6, 13.6, 7.4, 12.4, 17, 8.6, steelm)


@model('unread_chestplate', kind='worn', gui=ICON_VIEW)
def unread_chestplate(m):
    """Tiers of page pinned over the chest, each shorter than the last, a stamp in a red frame and a pair of folded pages on the shoulders."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, manila)
    for i, y in enumerate((11.0, 8.6, 6.2, 3.8)):
        m.box(3.4 + i * 0.3, y, 4.8, 12.6 - i * 0.3, y + 2.2, 5.4, paper if i % 2 == 0 else manila)
        m.box(4.2, y + 0.9, 4.6, 11.8 - i * 0.2, y + 1.5, 4.9, ink)
    m.box(6.2, 5.6, 4.4, 9.8, 8.6, 4.8, stampm)
    m.box(6.8, 6.2, 4.2, 9.2, 8.0, 4.6, paper)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, manila)
        m.box(x0 - 0.2, 12.6, 4.6, x1 + 0.2, 13.6, 11.4, ink)
        m.rbox((x0 + x1) / 2, 15, 8, 3.2, 4, 0.5, paper, axis='z', angle=-12 if x0 < 5 else 12)
    m.box(3.8, 12.2, 5.2, 12.2, 13, 10.8, ink)
    m.box(7.2, 12.0, 4.6, 8.8, 13.4, 5.0, steelm)


icons('unread', pieces=('leggings', 'boots'), main=paper, trim=ink, dark=manila, accent=stampm, lit=glow, legs='full', boots='tall')


@armor('unread')
def unread(s):
    """A cloak of pages and a mask of black bars. Cream and ink with a red stamp, the cloak shredded to strips of every length at the hem and lined in carbon blue."""
    s.ramp('page', ['FBF6E4', 'E8DDBE', 'C7B88F', '8E7F5C'], 'PpqQ')
    s.ramp('ink', ['52525E', '2E2E3A', '181820', '0A0A0E'], 'KkjJ')
    s.ramp('red', ['E8645A', 'B8322E', '7C1E22'], 'RrX')
    s.ramp('blue', ['8AA0F0', '4E66BE', '2C3C86'], 'UuD')
    s.ramp('steel', ['EEF2F8', 'B4BCCC', '727C94'], 'SsZ')

    h = s.head
    h.shade('page')
    h.map('f', ['PPpPPPpQ', 'PpPPPpPQ', 'KKKKKKKJ', 'SkKKKKkS', 'PpPpPPpQ', 'PpKKKKpQ', 'PpPPPpPQ', 'qQqqQqqQ'])
    h.map('r', ['PPpPPPpQ', 'PpPPPpPQ', 'KKKKKKKJ', 'KKKKKKkJ', 'PpPpPPpQ', 'PpPPPpPQ', 'PpPPPpPQ', 'qQqqQqqQ'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['PPpPPPpQ', 'PpPPPpPQ', 'PpPPPpPQ', 'KKKKKKKJ', 'PpPRRPpQ', 'PpPRrPpQ', 'PpPPPpPQ', 'qQqqQqqQ'])
    h.map('t', ['PPPPPPPQ'] + ['PpPPPpPQ'] * 6 + ['qqqqqqqQ'])
    s.hat.map('f', ['.PPPPPP.', 'PPpPPpPQ', '........', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['PPPPPPPQ', 'PpPPPpPQ', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['.PPPPPP.', 'PPpPPpPQ', 'qqQqqQqq', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['PPPPPPqQ', 'PpPPPPpQ', 'PPPPpPPQ', 'PPPPPPpQ', 'PPppPPPQ', 'PPPPPPpQ', 'PqqqqqqQ', 'qQQQQQQQ'])

    b = s.body
    b.shade('page')
    b.map('f', ['SKKKKKKS', 'PPPPPPPq', 'PkkpkkkQ', 'PPPPPPPq', 'PkkkpkkQ', 'qqqqqqqQ', 'PRRRRRRq', 'PRpPPrRq', 'PRRRRRRq', 'PPPPPPPq', 'PkkpkkkQ', 'qqqqqqqQ'])
    b.map('b', ['SKKKKKKS', 'PPPPPPPq', 'PkkpkkkQ', 'PPKKKKKq', 'PkkpkkkQ', 'qqqqqqqQ', 'PPPPPPPq', 'PKKKKKpQ', 'PkkpkkkQ', 'PPPPPPPq', 'PKKKKKKQ', 'qqqqqqqQ'])
    for face in 'rl':
        b.map(face, ['KKKK', 'PPPq', 'PkkQ', 'PPPq', 'PKKQ', 'qqqQ', 'PPPq', 'PkKQ', 'PPPq', 'PkkQ', 'PPPq', 'qqqQ'])
    b.map('t', ['SKKKKKKS', 'PPPPPPPq', 'PPPPPPPq', 'qqqqqqqQ'])
    b.notch('f', 'b', [0, 1, 0, 0, 2, 0, 1, 0])
    b.notch('b', 'b', [1, 0, 0, 2, 0, 1, 0, 0])
    a = s.arm
    a.shade('page')
    for face in 'frbl':
        a.map(face, ['SKKS', 'PPPq', 'PkkQ', 'PPPq', 'qqqQ', 'PPPq', 'PkKQ', 'PPPq', 'qqqQ', 'KKKK', 'KkKJ', 'jjjJ'])
    a.map('t', ['SKKS', 'KkkK', 'KkkK', 'JJJJ'])
    w = s.waist
    w.shade('page')
    for face in 'fb':
        w.map(face, ['KKKKKKKJ', 'PPPSSPPq', 'PkkpkkpQ', 'PPPPPPPq', 'PkkpkkpQ', 'qqqqqqqQ'], y=6)
    w.map('r', ['KKKJ', 'PPPq', 'PkkQ', 'PPPq', 'PkkQ', 'qqqQ'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('page')
    for face, cut in zip('frbl', ([0, 2, 1, 3], [1, 0, 3, 1], [2, 0, 1, 2], [0, 3, 0, 2])):
        g.map(face, ['KKKJ'] + ['PQPq' if i % 2 else 'PqPQ' for i in range(10)] + ['qQqQ'])
        g.notch(face, 'b', cut)
    f = s.foot
    f.shade('ink')
    for face in 'frbl':
        f.map(face, ['PPPq', 'PpPQ', 'KkKj', 'KKKJ', 'kKKJ', 'jjjJ'], y=6)
    f.map('f', ['PPPq', 'PpPQ', 'KSSK', 'KKKJ', 'kKKJ', 'jjjJ'], y=6)
    f.map('u', ['JJJJ', 'JkkJ', 'JkkJ', 'JJJJ'])

    # The cloak hangs from a black binding strip. Its hem is shredded: every strip is its own length.
    lens = [20, 15, 19, 12, 18, 14, 20, 11, 17, 13]
    copykit.armor_tool.WING_SHAPES['pages'] = [''.join('#' if y < lens[x] else '.' for x in range(10)) for y in range(20)]
    wings(s, 'page', 'pages', lining='blue', edge='ink')
    k = s.wing
    for x in range(10):
        for y in range(lens[x]):
            if y == 0:
                ch = 'S' if x in (0, 5, 9) else 'K'
            elif y == lens[x] - 1:
                ch = 'Q'
            elif y % 5 == 0:
                ch = 'q'
            elif y % 5 == 2 and x % 5 in (1, 2, 3) and y < 12:
                ch = 'k'
            elif y % 5 == 3 and 1 <= x <= 5 and y < 12 and (x + y) % 2 == 0:
                ch = 'K'
            else:
                ch = 'P' if x % 2 == 0 else 'p'
            k.put('b', x, y, ch)
            k.put('f', 9 - x, y, 'S' if y % 4 == 2 and x % 3 != 0 and y < 12 else 'U' if x % 2 == 0 else 'u')
    for dx in range(4):
        for dy in range(4):
            k.put('b', 5 + dx, 4 + dy, 'R' if dx in (0, 3) or dy in (0, 3) else 'p')
    k.put('b', 6, 5, 'r')
    k.put('b', 7, 6, 'r')


# Who is still out there.

@humanoid('paper_dunes_clerk')
def clerk(s):
    """A clerk of the old office in a grey suit with a tie gone to string, and on its head a tower of files held by nothing."""
    s.ramp('suit', ['9A9A92', '74746E', '4E4E4A', '2E2E2C'], 'CcdD')
    s.ramp('shirt', ['F4F0E4', 'D8D0BC', 'AAA28C'], 'SsZ')
    s.ramp('skin', ['D8CCB8', 'B0A48E', '847A68'], 'Hhj')
    s.cover('suit')
    s.body.rect('f', 2, 0, 6, 4, 'S').vline('f', 3, 0, 9, 'D').vline('f', 4, 0, 9, 'D')
    s.arm.shade('suit', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['____', '____', '____', '____', '____', '____', '____', '____', '____', 'SSSS', 'HHHH', 'hhhh'])
    s.leg.shade('suit', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    k = s.kit
    for i in range(6):
        k.at((i % 2) * 0.5 - 0.25, 4.8 + i * 1.3, 0, 9.6 - (i % 3) * 0.9, 1.1, 8.6, 'E8DDBE' if i % 2 else 'C7B88F')
    k.at(4.9, 6.2, 0, 0.6, 1.4, 3, 'B8322E')
    k.at(0, 4.2, 0, 9.8, 0.4, 8.8, '2E2E2C')


@humanoid('paper_dunes_redactor')
def redactor(s):
    """A hooded figure in a cream coat with the lines of a form on it. Black bars lie across its face and its chest where the words were."""
    s.ramp('page', ['FBF6E4', 'E8DDBE', 'C7B88F', '8E7F5C'], 'PpqQ')
    s.ramp('ink', ['52525E', '2E2E3A', '181820', '0A0A0E'], 'KkjJ')
    s.cover('page')
    s.body.rect('f', 0, 2, 8, 3, 'K').rect('f', 0, 5, 5, 6, 'K').rect('f', 2, 8, 8, 9, 'K').rect('f', 0, 11, 6, 12, 'k')
    s.arm.shade('page', tone=1)
    s.arm.rect('f', 0, 3, 4, 4, 'K')
    s.arm.rect('r', 0, 7, 4, 8, 'K')
    s.leg.shade('page', tone=2)
    s.head.shade('page')
    s.head.rect('f', 0, 2, 8, 4, 'K').rect('f', 2, 5, 6, 6, 'K')
    k = s.kit
    k.at(0, 0.3, 4.3, 9, 2.4, 0.6, '16161C')
    k.at(0, -1.8, 4.3, 5, 1.3, 0.6, '16161C')
    k.at(0, 4.3, 0, 9.4, 1.2, 9.4, 'C7B88F')
    k.at(5.2, 0, 0, 0.8, 2.4, 4, 'B4BCCC')
    k.at(-5.2, 0, 0, 0.8, 2.4, 4, 'B4BCCC')


@humanoid('paper_dunes_archivist')
def archivist(s):
    """The one who stayed at the desk. A long dark coat with a ring of keys, and for a head a filing drawer pulled out with the cards standing up in it."""
    s.ramp('coat', ['7E7E88', '5C5C66', '3C3C46', '22222A'], 'CcdD')
    s.ramp('brass', ['E8D090', 'B89A58', '7A6234'], 'BbN')
    s.ramp('skin', ['C8C0B4', '9E968A', '76706A'], 'Hhj')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').rect('f', 0, 8, 2, 12, 'B')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 8, 'd')
    k = s.kit
    k.at(0, 0, 0, 10.4, 9.4, 10.4, '8A8A96')
    k.at(0, -0.4, 5.3, 9, 5.4, 0.5, '6A6A76')
    k.at(0, 1.2, 5.6, 4.4, 1.2, 0.4, '16161C')
    k.at(0, -1.6, 5.6, 3.4, 0.8, 0.6, 'B89A58')
    for i in range(8):
        k.at(-4.2 + i * 1.2, 5.6 + (i % 3) * 0.7, 0, 0.6, 3.4 + (i % 3), 6.8, 'F4F0E4' if i % 2 else 'E8DDBE')
    k.at(-3.6, 8.6, 0, 1.4, 0.8, 5, 'B8322E')


# Places. Everything here was put away by somebody who hoped that nobody would read it.
import places_paperdunes  # noqa: E402

places_paperdunes.draw(c)
