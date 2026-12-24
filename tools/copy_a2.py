"""Copy A2, Welcome To: grown from a village's welcome sign. Tarmac grey, verge green and sign white, with hazard yellow on everything that warns."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a2')
c.world(sky=0xA8C8E6, fog=0xDCE6EC, clouds=0xFFFFFF, cloud_height=300, fog_end=360, sun_at=62, daylight=0.96, stars=0.0, sunlight=0xFFE6BC, light=0x383C42,
        music='minecraft:music.game', particle='cloud', chance=0.002)
c.biome('verge_lands', grass=0x6FA848, foliage=0x4E8A38, water=0x6AA8C8, sky=0xA8C8E6, fog=0xDCE6EC, particle='cloud', chance=0.003, temp=0.7)
c.biome('viaducts', grass=0x86A860, foliage=0x6A8C48, water=0x5E8CA8, sky=0xB4C8D8, fog=0xD4DCE0, fog_end=300, particle='white_ash', chance=0.003, temp=0.6)
c.biome('halts', grass=0x9AA878, foliage=0x7C8C5C, water=0x6C8C9C, sky=0xBCC8D0, fog=0xD8DCDC, particle='ash', chance=0.002, temp=0.8)
c.biome('switchbacks', grass=0x7CB058, foliage=0x5C9640, water=0x68A0C4, sky=0x98BCE0, fog=0xD0E0EC, fog_end=420, particle='end_rod', chance=0.001, temp=0.5)

c.ground('tarmac', 'speckle', 0x3A3C40, accent=0x8C8E92, second=0x24262A)
c.ground('verge', 'moss', 0x5E8E3E, accent=0x8DB85A, second=0x3E6A2A)
c.ground('hardcore', 'brick', 0x8C6E5C, accent=0x5E4A3E, second=0xA8A298)
c.ground('welcome_board', 'print', 0x2E7A56, accent=0xF4F4EC, second=0x1E5A3E)
c.ore('roadstud', 0xF2F2E8, 'eye', 'beads', 'disc', host='hardcore')
c.ore('fare_brass', 0xC8A048, 'bar', 'lump', 'ingot', host='hardcore')
c.ore('lamp_amber', 0xFFA828, 'drop', 'crust', 'gem', host='tarmac')
c.ore('green_man', 0x38E070, 'ring', 'curl', 'star', host='verge')

# The plate off a milepost, enamel white with a black two on it and the rim chipped where something once leant.
plate = [list('................') for _ in range(16)]
for y in range(2, 14):
    for x in range(2, 14):
        edge = x in (2, 13) or y in (2, 13)
        plate[y][x] = '3' if edge else '1' if y < 7 else '2'
for x in range(2, 14):
    plate[2][x] = '2' if x < 4 or x > 11 else '1'
glyph = {(6, 5): 1, (7, 5): 1, (8, 5): 1, (9, 5): 1, (9, 6): 1, (9, 7): 1, (8, 7): 1, (7, 7): 1, (6, 7): 1, (6, 8): 1, (6, 9): 1, (6, 10): 1, (7, 10): 1, (8, 10): 1, (9, 10): 1}
for (x, y) in glyph:
    plate[y][x] = 'k'
for x in (4, 11):
    for y in (4, 11):
        plate[y][x] = 'b'
c.icon('two_miles_plate', 0xF2F2EA, [''.join(r) for r in plate[1:]], k=0x1E2024, b=0x8A8C90)
c.food('station_pasty', 'loaf', 0xC89A58, a=0xE8C07C, b=0x9A6E38, c=0x5E3E1E)
c.food('lay_by_tea', 'flask', 0x2E8A58, a=0x4EAA78, b=0xE8E4D8, c=0x8A5A30)

white = c.mat('ca02_white', 'enamel', 0xF2F2EA)
black = c.mat('ca02_black', 'satin', 0x26282C)
green = c.mat('ca02_green', 'enamel', 0x2E8A58)
red = c.mat('ca02_red', 'enamel', 0xCC3030)
yellow = c.mat('ca02_yellow', 'enamel', 0xF0C020)
post = c.mat('ca02_post', 'wood', 0x9A8460)
conc = c.mat('ca02_concrete', 'rock', 0x8A8A84)
amber = c.mat('ca02_amber', 'crystal', 0xFFA828)
glow = c.mat('ca02_glow', 'energy', 0xFFC040)
lime = c.mat('ca02_lime', 'energy', 0x58F088)
pink = c.mat('ca02_stop', 'energy', 0xFF5040)


@model('fingerboard', grip=(8, 1), motion='greatsword')
def fingerboard(m):
    """One arm of a fingerpost with the point kept sharp: a plank blade lettered in dashes, bolted through a steel collar to what is left of the post."""
    haft(m, -7, 5, 1.9, post, 'steel', [(-5, -3), (1, 3)], cap=red)
    m.box(5.0, 5, 7, 11, 6.4, 9, 'steel')
    m.box(6.6, 6.4, 7.2, 9.4, 24, 8.8, white)
    m.spike(8, 24, 8, 31.5, 2.8, white, depth=1.6)
    for y in (9, 12.8, 16.6, 20.4):
        m.box(7.0, y, 6.9, 9.0, y + 1.2, 7.2, black)
        m.box(7.0, y, 8.8, 9.0, y + 1.2, 9.1, black)
    m.box(6.6, 7.0, 7.1, 9.4, 8.0, 7.2, red)
    m.box(7.5, 22.2, 6.8, 8.5, 23.2, 7.2, glow, glow=True)


@model('lollipop', grip=(8, 6), motion='polearm')
def lollipop(m):
    """A crossing patrol's pole banded black and white, with a stop sign on the end that is red on one face and green on the other."""
    m.box(7.2, -14, 7.2, 8.8, 20, 8.8, white)
    for y in (-12, -6, 0, 6, 12):
        m.box(6.9, y, 6.9, 9.1, y + 2.5, 9.1, black)
    m.box(6.2, -15, 6.2, 9.8, -13.6, 9.8, 'steel')
    m.rbox(8, 26, 8, 9.6, 9.6, 1.0, white, axis='z', angle=0)
    m.rbox(8, 26, 8, 9.6, 9.6, 1.0, white, axis='z', angle=45)
    m.rbox(8, 26, 7.3, 8.4, 8.4, 0.5, red, axis='z', angle=0)
    m.rbox(8, 26, 7.3, 8.4, 8.4, 0.5, red, axis='z', angle=45)
    m.rbox(8, 26, 8.7, 8.4, 8.4, 0.5, green, axis='z', angle=0)
    m.rbox(8, 26, 8.7, 8.4, 8.4, 0.5, green, axis='z', angle=45)
    m.box(4.4, 25.4, 6.9, 11.6, 26.6, 7.1, white)
    m.box(4.4, 25.4, 8.9, 11.6, 26.6, 9.1, white)
    m.box(7.5, 30.8, 7.5, 8.5, 31.8, 8.5, glow, glow=True)


bow('catseye_bow', white, black, 'steel', accent=amber, glow=glow, length=34, style='recurve', string='white_wool')


@model('sleeping_policeman', grip=(8, 0), motion='hammer')
def sleeping_policeman(m):
    """A speed hump on a handle: a low rounded bank in hazard stripes, which looks asleep and has not been."""
    haft(m, -8, 12, 1.8, post, 'steel', [(-7, -5), (6, 8)], cap='steel')
    for tier, (y0, y1, x0, x1) in enumerate(((12, 14.2, 2.6, 13.4), (14.2, 16.2, 3.6, 12.4), (16.2, 17.6, 5.0, 11.0))):
        for i in range(5):
            xa = x0 + (x1 - x0) * i / 5
            xb = x0 + (x1 - x0) * (i + 1) / 5
            m.box(xa, y0, 5.2 + tier * 0.4, xb, y1, 10.8 - tier * 0.4, yellow if (i + tier) % 2 == 0 else black)
    m.box(3.2, 12, 4.8, 12.8, 12.5, 11.2, 'steel')
    m.box(7.5, 17.6, 7.5, 8.5, 18.4, 8.5, glow, glow=True)


@model('signal_staff', grip=(8, 2), motion='staff')
def signal_staff(m):
    """A traffic signal on a pole: a black housing with a hood over each of three lamps, all three left on."""
    haft(m, -12, 16, 1.5, 'steel', black, [(-10, -8), (6, 8)])
    m.box(5.2, 16, 6.2, 10.8, 31, 9.8, black)
    m.box(4.8, 15.6, 6.0, 11.2, 16.4, 10.0, 'steel')
    for y, lamp in ((27.2, pink), (22.4, glow), (17.6, lime)):
        m.box(6.4, y, 5.8, 9.6, y + 2.8, 6.3, lamp, glow=True)
        m.box(6.0, y + 2.8, 5.4, 10.0, y + 3.4, 6.5, black)
    m.box(5.6, 30.4, 6.4, 10.4, 31.4, 9.6, white)


pickaxe('kerb_pick', conc, post, yellow, accent=black, length=22, style='mattock')
toolaxe('hedge_axe', 'steel', 'wood_oak', green, accent=white, length=21, style='felling')
shovel('grit_spade', yellow, 'wood_birch', black, length=24, style='square')
hoe('verge_scythe', 'steel', 'wood_birch', white, length=24, style='scythe')
fishing_rod('drain_rod', 'wood_bamboo', black, 'steel', accent=red, glow=glow, length=36, style='plain')


@model('bus_pass', kind='block')
def bus_pass(m):
    m.box(2.6, 3, 7.2, 13.4, 10.6, 8.8, white)
    m.box(2.6, 8.4, 7.1, 13.4, 9.8, 8.9, green)
    m.box(4.0, 4.2, 7.0, 9.0, 5.0, 7.2, black)
    m.box(4.0, 5.8, 7.0, 7.0, 6.4, 7.2, black)
    m.box(10.4, 4.0, 7.0, 12.2, 6.8, 7.2, yellow)
    m.box(3.2, 9.4, 6.9, 4.2, 10.0, 7.1, glow, glow=True)


@model('queue_ticket', kind='block')
def queue_ticket(m):
    m.box(5, 2, 7.2, 11, 9.4, 8.8, 'leather_tan')
    m.box(5.4, 8.4, 7.1, 10.6, 9.0, 8.9, 'steel')
    m.box(7.2, 9.4, 7.5, 8.8, 10.4, 8.5, 'steel')
    m.box(7.6, 10.4, 7.7, 8.4, 14.6, 8.3, black)
    m.box(6.4, 4, 7.0, 9.8, 4.8, 7.2, black)
    m.box(6.4, 5.8, 7.0, 8.6, 6.4, 7.2, black)
    m.box(6.4, 7.0, 7.0, 9.2, 7.6, 7.2, black)


@model('ticket_stub', kind='block')
def ticket_stub(m):
    m.box(3, 4, 7.4, 13, 11, 8.6, 'cloth_white')
    m.box(3, 4, 7.3, 13, 5.2, 8.7, green)
    m.box(7.2, 4, 7.3, 8.4, 11, 8.7, black)
    m.box(4.2, 7.0, 7.2, 6.2, 7.8, 7.4, black)
    m.box(4.2, 8.6, 7.2, 6.8, 9.2, 7.4, black)
    m.box(9.4, 6.6, 7.2, 12, 9.8, 7.4, red)
    m.box(2.4, 6.6, 7.4, 3.2, 8.4, 8.6, conc)


@model('fingerpost_helmet', kind='worn', gui=ICON_VIEW)
def fingerpost_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 12.4, 15.2, white)
    m.box(0.5, 6.4, 0.5, 15.5, 8.0, 15.5, black)
    m.box(3.0, 7.0, 0.3, 5.4, 7.8, 0.7, glow, glow=True)
    m.box(10.6, 7.0, 0.3, 13.0, 7.8, 0.7, glow, glow=True)
    m.box(1.2, 12.4, 6.8, 14.8, 20.4, 9.2, green)
    m.box(0.8, 12.4, 6.6, 15.2, 13.4, 9.4, white)
    m.box(0.8, 19.6, 6.6, 15.2, 20.6, 9.4, white)
    m.box(0.8, 12.4, 6.6, 1.8, 20.6, 9.4, white)
    m.box(14.2, 12.4, 6.6, 15.2, 20.6, 9.4, white)
    for x in (3.4, 6.6, 9.8):
        m.box(x, 15.4, 6.5, x + 2.2, 16.6, 6.8, white)
        m.box(x, 15.4, 9.2, x + 2.2, 16.6, 9.5, white)
    m.box(1.4, 17.4, 6.5, 13.8, 18.0, 6.8, white)


@model('fingerpost_chestplate', kind='worn', gui=ICON_VIEW)
def fingerpost_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, post)
    m.box(3.8, 2.4, 5.2, 12.2, 3.6, 10.8, black)
    m.box(3.8, 11.8, 5.2, 12.2, 13.0, 10.8, yellow)
    for y, left in ((9.6, 1), (6.2, -1), (3.6, 1)):
        a, b = (2.0, 15.0) if left > 0 else (1.0, 14.0)
        m.box(a, y, 4.6, b, y + 2.2, 5.4, white)
        m.box(a + 1, y + 0.9, 4.5, b - 3, y + 1.3, 4.7, black)
        m.box(b if left > 0 else a - 1.2, y + 0.4, 4.6, b + 1.2 if left > 0 else a, y + 1.8, 5.4, white)
    for x0, x1 in ((0.8, 4.0), (12.0, 15.2)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, white)
        m.box(x0, 11.0, 4.7, x1, 12.2, 11.3, black)
        m.box(x0 + 0.6, 14, 7, x1 - 0.6, 14.8, 9, red)


icons('fingerpost', pieces=('leggings', 'boots'), main=white, trim=black, dark=conc, accent=yellow, lit=glow, legs='full', boots='tall')


@armor('fingerpost')
def fingerpost(s):
    """A signpost worn: a roadname board crowned over a white helm, a weathered post down the breast with three fingerboards pointing the same way, bollard legs
    banded in black, concrete footings and a second set of boards folded out behind like the arms of the post."""
    s.ramp('white', ['FCFCF4', 'E2E2D8', 'B6B6AC', '82827C'], 'WwxX')
    s.ramp('ink', ['5C5E64', '3C3E44', '282A2E', '16171A'], 'kKnN')
    s.ramp('green', ['5CBA7C', '3E9C5E', '2A7648', '1A5234'], 'GgHh')
    s.ramp('post', ['B49C74', '8E7852', '6A5638', '463822'], 'PpqQ')
    s.ramp('conc', ['C0C0BA', '9A9A94', '72726E', '4C4C48'], 'CcdD')
    s.dot('Y', 0xFFD040)
    s.dot('y', 0xB08818)
    s.dot('R', 0xD83030)
    s.dot('L', 0xFFB030)

    def board(part, face, y, h, tip, text=True):
        w = part.size(face)[0]
        mid = (h - 1) / 2
        for r in range(h):
            cut = int(abs(r - mid) + 0.5) if h > 2 else 0
            for x in range(w):
                px = x if tip > 0 else w - 1 - x
                part.put(face, x, y + r, 'q' if px >= w - cut else 'W' if r == 0 else 'x' if r == h - 1 else 'w')
        if text and h >= 3:
            for k in range(1, w - 3, 2):
                part.put(face, k if tip > 0 else w - 1 - k, y + h // 2, 'k')

    h = s.head
    h.shade('white')
    h.map('f', ['WWWWWWWW', 'WwwwwwwW', 'wWWWWWWw', 'kkkkkkkk', 'kLLkkLLk', 'kkkkkkkk', 'wwwWWwww', 'xxxxxxxx'])
    h.map('r', ['WWWWWWWW', 'WwwwwwwW', 'wWWWWWWw', 'kkkkkkkk', 'xWWWWWWx', 'xWwwwWWx', 'xxxxxxxx', 'XXXXXXXX'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['WWWWWWWW', 'WwwwwwwW', 'wWWWWWWw', 'kkkkkkkk', 'WwwwwwwW', 'WwwWWwwW', 'xxxxxxxx', 'XXXXXXXX'])
    h.map('t', ['XxxxxxxX'] + ['xWWWWWWx'] * 6 + ['XxxxxxxX'])
    # The board over the helm: a green roadname with a white edge and the name in dashes.
    s.hat.map('f', ['WWWWWWWW', 'WGWGWWGW', 'WGGGGGGW', 'WWWWWWWW'] + ['........'] * 4)
    s.hat.map('b', ['WWWWWWWW', 'xwwxwwwx', 'xwwwwwwx', 'XxxxxxxX'] + ['........'] * 4)
    s.hat.map('r', ['WWWWWWWW', 'wwwwwwww', 'wwwwwwww', 'XxxxxxxX'] + ['........'] * 4)
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('t', ['WWWWWWWW', 'WGGGGGGW', 'WGGGGGGW', 'WGGGGGGW', 'WGGGGGGW', 'WGGGGGGW', 'WGGGGGGW', 'WWWWWWWW'])

    b = s.body
    b.shade('post')
    board(b, 'f', 1, 3, 1)
    board(b, 'f', 5, 3, -1)
    board(b, 'f', 9, 2, 1, text=False)
    b.map('f', ['kYkYkYkY'], y=0)
    b.map('f', ['kYkYkYkY'], y=11)
    board(b, 'b', 1, 3, -1, text=False)
    board(b, 'b', 5, 3, 1, text=False)
    board(b, 'b', 9, 2, -1, text=False)
    b.map('b', ['kYkYkYkY'], y=0)
    b.map('b', ['kYkYkYkY'], y=11)
    for face in 'rl':
        b.map(face, ['kYkY', 'xwwx', 'xwwx', 'xwwx', 'PppQ', 'xwwx', 'xwwx', 'xwwx', 'PppQ', 'xwwx', 'xwwx', 'kYkY'])
    b.map('t', ['kYkYkYkY', 'PppppppQ', 'PppppppQ', 'kYkYkYkY'])
    a = s.arm
    a.shade('white')
    for face in 'frbl':
        a.rect(face, 0, 0, 4, 1, 'R')
        a.rect(face, 0, 4, 4, 6, 'k')
        a.rect(face, 0, 6, 4, 7, 'Y')
        a.rect(face, 0, 10, 4, 12, 'd')
    a.map('t', ['RRRR', 'RkkR', 'RkkR', 'RRRR'])
    w = s.waist
    w.shade('white')
    for face in 'frbl':
        w.rect(face, 0, 0, w.size(face)[0], 2, 'k')
        w.rect(face, 0, 6, w.size(face)[0], 8, 'k')
    w.map('f', ['kYkYkYkY', 'nnnnnnnn'], y=0)
    w.map('b', ['kYkYkYkY', 'nnnnnnnn'], y=0)
    g = s.leg
    g.shade('white')
    for face in 'frbl':
        g.rect(face, 0, 3, 4, 5, 'k')
        g.rect(face, 0, 9, 4, 10, 'Y')
        g.rect(face, 0, 10, 4, 12, 'd')
    f = s.foot
    f.shade('conc')
    for face in 'frbl':
        f.map(face, ['CccD', 'CccD', 'ccdD', 'CYcD', 'cddD', 'DDDD'], y=6)
    f.map('u', ['DDDD', 'DddD', 'DddD', 'DDDD'])
    # The boards behind: three fingerboards on one spine, each a little shorter than the last, all pointing the same way.
    shape = []
    for y in range(20):
        row = '##' + '.' * 8
        for y0, ln in ((1, 10), (7, 8), (13, 6)):
            if y0 <= y < y0 + 4:
                cut = 1 if y in (y0, y0 + 3) else 0
                row = '#' * (ln - cut) + '.' * (10 - ln + cut)
        shape.append(row)
    copykit.armor_tool.WING_SHAPES['boards'] = shape
    wings(s, 'white', 'boards', lining='post', edge='ink')
    k = s.wing
    for y0, ln in ((1, 10), (7, 8), (13, 6)):
        for x in range(2, ln - 3, 2):
            if k.solid('b', x, y0 + 1):
                k.put('b', x, y0 + 1, 'k')
            if k.solid('b', x, y0 + 2):
                k.put('b', x, y0 + 2, 'k')


# Who is out there. Nothing here wants anything but the way.

@humanoid('welcome_hitchhiker')
def hitchhiker(s):
    """A walker under a rucksack the size of a second walker, holding up a cardboard sign on a stick. The sign always says the same."""
    s.ramp('coat', ['8C9C6C', '6E7E52', '4E5C3A', '323C26'], 'CcdD')
    s.ramp('skin', ['E0B890', 'BE9468', '94704C'], 'Hhj')
    s.ramp('pack', ['D08A3C', 'A86A28', '784A18'], 'PpQ')
    s.cover('coat')
    s.body.vline('f', 1, 0, 9, 'p').vline('f', 6, 0, 9, 'p').rect('f', 0, 9, 8, 10, 'Q')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    s.head.rect('f', 0, 0, 8, 2, 'p')
    k = s.kit
    k.at(0, 4.8, 0, 8.8, 1.6, 8.8, 'A86A28')
    k.at(0, 6.0, 0, 6.0, 1.2, 6.0, 'A86A28')
    k.at(0, 9.4, 0, 0.8, 4.6, 0.8, '784A18')
    k.at(0, 11.6, 0, 9.0, 4.4, 0.6, 'D8C09A')
    k.at(0, 12.4, 0.4, 6.4, 0.8, 0.3, '323C26')
    k.at(0, 12.4, -0.4, 6.4, 0.8, 0.3, '323C26')
    k.at(0, 10.8, 0.4, 4.0, 0.8, 0.3, '323C26')
    k.at(0, 10.8, -0.4, 4.0, 0.8, 0.3, '323C26')


@humanoid('welcome_cone')
def cone(s):
    """A traffic cone that has taken up walking, in a hi-vis tabard with the stripes of a cone running up the whole of it."""
    s.ramp('hi', ['FF9A3C', 'E87A1C', 'B85A10', '803C08'], 'OoqQ')
    s.ramp('band', ['FCFCF4', 'D8D8CC', 'A0A096'], 'WwZ')
    s.ramp('base', ['4C4C50', '38383C', '26262A'], 'BbN')
    s.cover('hi')
    for part in (s.body, s.arm, s.leg):
        part.rect('f', 0, 4, part.size('f')[0], 6, 'W')
    s.body.rect('f', 0, 9, 8, 10, 'W').rect('f', 0, 11, 8, 12, 'B')
    s.arm.shade('hi', tone=1)
    for face in 'frbl':
        s.arm.rect(face, 0, 4, 4, 6, 'W')
    s.leg.shade('hi', tone=2)
    s.head.shade('hi')
    s.head.rect('f', 1, 3, 3, 4, 'N').rect('f', 5, 3, 7, 4, 'N').hline('f', 6, 2, 6, 'N')
    s.head.rect('f', 0, 1, 8, 2, 'W')
    k = s.kit
    for i, (r, tone) in enumerate(((9.4, 'FF9A3C'), (8.0, 'FCFCF4'), (6.6, 'FF9A3C'), (5.2, 'FCFCF4'), (3.8, 'FF9A3C'), (2.4, 'FCFCF4'), (1.2, 'FF9A3C'))):
        k.at(0, 4.6 + i * 1.2, 0, r, 1.2, r, tone)
    k.at(0, 4.2, 0, 10.6, 0.8, 10.6, '38383C')


@humanoid('welcome_marshal')
def marshal(s):
    """A crossing marshal in a long hi-vis coat with silver bands, and above the head a red stop sign where a halo would go."""
    s.ramp('coat', ['F4E040', 'D8BC20', 'A08A10', '605208'], 'CcdD')
    s.ramp('band', ['F4F4F0', 'C4C4C0', '8C8C8A'], 'SsZ')
    s.ramp('skin', ['D8C0A8', 'B09478', '84705C'], 'Hhj')
    s.cover('coat')
    s.body.rect('f', 0, 3, 8, 4, 'S').rect('f', 0, 7, 8, 8, 'S').vline('f', 3, 0, 12, 'c').vline('f', 4, 0, 12, 'c')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['CccC', 'CccC', 'SSSS', 'CccC', 'CccC', 'CccC', 'CccC', 'CccC', 'CccC', 'CccC', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    s.head.rect('f', 0, 0, 8, 2, 'C')
    k = s.kit
    k.at(0, 5.0, 0, 9.0, 0.8, 9.0, '605208')
    k.at(0, 6.6, 0, 0.8, 3.0, 0.8, '8C8C8A')
    k.at(0, 9.6, 0, 7.0, 7.0, 0.8, 'C02028')
    k.at(0, 9.6, 0, 7.0, 7.0, 0.8, 'C02028', rot=('z', 45))
    k.at(0, 9.6, 0.5, 5.0, 1.2, 0.3, 'F4F4F0')
    k.at(0, 9.6, -0.5, 5.0, 1.2, 0.3, 'F4F4F0')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_welcome  # noqa: E402

places_welcome.draw(c)
