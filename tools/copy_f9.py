"""Copy F9, The Undersigned: the signature at the foot of the order. One line of wet ink that is river and road at once, crossing itself for miles over bare paper."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f9')
c.world(sky=0xE6DFC8, fog=0xEFE9D6, clouds=0xB9B6AE, cloud_height=280, fog_end=300, sun_at=62, daylight=0.95, stars=0.0, sunlight=0xFFF3D8, light=0x2A2824,
        music='minecraft:music.game', particle='white_ash', chance=0.004)
c.biome('bare_paper', grass=0xEEE6D0, water=0x0E1438, sky=0xE6DFC8, fog=0xEFE9D6, particle='white_ash', chance=0.004, temp=0.6)
c.biome('shoulder_hills', grass=0xD8D0B8, water=0x0C1232, sky=0xDCD6C2, fog=0xE6E0CC, particle='white_ash', chance=0.003, temp=0.6)
c.biome('ink_pool', grass=0xB8B4A8, water=0x060A22, sky=0xCDCBC4, fog=0xD6D6D0, fog_end=220, particle='squid_ink', chance=0.002, temp=0.5)
c.biome('paper_hands', grass=0xE2D8BC, water=0x101640, sky=0xE8E0CA, fog=0xF0EAD6, particle='ash', chance=0.003, temp=0.6)

c.ground('undersigned_paper', 'paper', 0xEDE6D2, accent=0xD4CBAE, second=0xFAF6EA)
c.ground('undersigned_pulp', 'speckle', 0xB8AD8E, accent=0x8E8468, second=0xD6CCAE)
c.ground('undersigned_inkcrust', 'swirl', 0x141A3E, accent=0x2A3470, second=0x080C22)
c.ground('undersigned_fibre', 'weave', 0xD8D0B6, accent=0xB4AA8A, second=0xF0E8D0)
c.ore('undersigned_inkrun', 0x3A4AB0, 'vein', 'curl', 'rod', host='undersigned_pulp')
c.ore('undersigned_fibrestone', 0xE8E0C4, 'wire', 'crust', 'plate', host='undersigned_fibre')
c.ore('undersigned_loopgold', 0xE0B848, 'hook', 'twins', 'coil', host='undersigned_pulp')
c.ore('undersigned_endmark', 0x10102A, 'bar', 'block', 'cube', host='undersigned_paper')
c.icon('undersigned_dot', 0x161C48, ['', '', '', '.....33333', '...3322222233', '..322111112223', '..321111122233', '.32111111122334', '.32111112222334', '.32211122222344',
                                    '.32222222233344', '..3222223334445', '..3333334444455', '...44444445555', '.....555555'])
c.food('undersigned_biscuit', 'tablet', 0xE4D6A8, a=0x2A3A8A, b=0xF4EACB, c=0xB09A64)
c.food('undersigned_tea', 'kettle', 0x6A5030, a=0xA88A5A, b=0xE8D8B0, c=0x2A2018)

paper = c.mat('cf09_paper', 'satin', 0xEFE9D4)
card = c.mat('cf09_card', 'cloth', 0xD6CBA6)
ink = c.mat('cf09_ink', 'enamel', 0x1C2468)
wet = c.mat('cf09_wet', 'crystal', 0x3A4AB0)
nibgold = c.mat('cf09_nib', 'metal', 0xE0B848)
wax = c.mat('cf09_wax', 'enamel', 0x8A2A2A)
blotted = c.mat('cf09_blotted', 'cloth', 0x6A6EA0)
glow = c.mat('cf09_glow', 'energy', 0x5A6AE0)


@model('undersigned_flourish', grip=(8, 1))
def flourish(m):
    """A calligrapher's sword: a thin blade drawn in one S-shaped stroke with a loop where the guard should be, the way a capital letter starts."""
    haft(m, -7, 3, 1.7, 'wood_dark_oak', card, [(-6, -3), (0, 2.4)], cap=nibgold)
    m.ring(8, 5.2, 3.4, 0.9, 1.5, nibgold, segs=14)
    m.box(4.2, 3.4, 7.2, 11.8, 4.4, 8.8, nibgold)
    for y0, y1, cx, w0, w1 in ((7.6, 12, 8.0, 3.0, 2.8), (12, 17, 9.0, 2.8, 2.4), (17, 22, 7.4, 2.4, 2.0), (22, 27, 8.8, 2.0, 1.4), (27, 31, 8.0, 1.4, 0.5)):
        m.blade(y0, y1, w0, w1, 0.9, paper, steps=3, cx=cx, edge=ink)
    m.box(7.6, 8, 7.6, 8.4, 29, 8.4, glow, glow=True)


@model('undersigned_letter_knife', grip=(8, 1), motion='dagger')
def letter_knife(m):
    """A letter knife: a blunt bone-white blade that has opened a great deal of post, an ink stain on the edge and a wax seal on the handle."""
    haft(m, -6, 3.4, 1.6, 'wood_birch', ink, [(-5, -2)], cap=nibgold)
    m.box(5, 3.4, 6.6, 11, 4.8, 9.4, nibgold)
    m.blade(4.8, 17, 3.4, 2.6, 0.7, paper, steps=3, edge=card)
    m.blade(17, 22, 2.6, 0.6, 0.7, paper, steps=3)
    m.box(8.6, 6, 7.6, 9.4, 14, 8.4, ink)
    m.box(6.6, -4, 6.6, 9.4, -1.4, 9.4, wax)


@model('undersigned_nib', grip=(8, 6), motion='polearm')
def nib(m):
    """A dip pen grown to the size of a spear: a black barrel with a gold band, a steel feather end and a nib with a slit and a breather hole."""
    m.rod(8, -9, 21, 1.9, ink)
    for y in (-3, 6, 15):
        m.rod(8, y, y + 1.2, 2.7, nibgold)
    m.rod(8, -9, -4, 2.3, wet, glow=True)
    m.cone(8, 21, 31, 3.4, 0.3, nibgold, steps=5)
    m.box(7.8, 22, 6.7, 8.2, 29, 9.3, ink)
    m.gem(8, 26.2, 1.0, 2.6, ink)
    m.box(6.2, 20, 6.2, 9.8, 22, 9.8, card)


@model('undersigned_stamp', grip=(8, 1), motion='hammer')
def stamp(m):
    """A rubber stamp: a turned wooden knob, a short neck and a broad flat block with an inked face. It says what it says on everything it touches."""
    m.rod(8, -8, 12, 1.8, 'wood_dark_oak')
    m.box(5.6, -9, 5.6, 10.4, -6, 10.4, 'wood_dark_oak')
    m.rod(8, 2, 3.4, 2.6, nibgold)
    m.box(2.4, 12, 4.6, 13.6, 15, 11.4, 'wood_dark_oak')
    m.box(2.0, 15, 4.2, 14, 18.4, 11.8, wax)
    for x in (3.8, 6.4, 9.0, 11.6):
        m.box(x, 15.6, 3.9, x + 1.4, 18, 4.3, card)
    m.box(3.4, 18.4, 5, 12.6, 19.2, 11, ink)


@model('undersigned_blotter', grip=(8, 0), motion='staff')
def blotter(m):
    """A rocker blotter on a long handle: a curved wooden cradle with a pad of blotting paper that has taken up every blue it has been rolled over."""
    haft(m, -10, 10, 1.5, 'wood_birch', ink, [(-9, -5)], cap=nibgold)
    m.box(7, 10, 6.8, 9, 15, 9.2, 'wood_dark_oak')
    m.arc(8, 19, 7.6, 205, 335, 3.2, 5.6, 'wood_dark_oak')
    m.arc(8, 18.4, 6.4, 210, 330, 2.6, 5.0, blotted)
    m.box(3.4, 14.4, 6.6, 6.2, 16.4, 9.4, ink)
    m.box(9.4, 13.8, 6.4, 12.4, 15.6, 9.6, wet, glow=True)
    m.box(7, 12.6, 6.4, 8.6, 14, 9.6, ink)


pickaxe('undersigned_hole_punch', 'steel', 'wood_dark_oak', card, accent=ink, length=22, style='straight')
toolaxe('undersigned_trimmer', 'steel', 'wood_dark_oak', ink, accent=paper, length=21, style='broad')
shovel('undersigned_blotter_scoop', paper, 'wood_birch', ink, length=24, style='scoop')
hoe('undersigned_ruled_edge', 'steel', 'wood_dark_oak', nibgold, accent=card, length=24, style='scythe')
fishing_rod('undersigned_quill_rod', 'wood_bamboo', ink, card, accent=nibgold, length=36, style='plain')


@model('undersigned_wax_seal', kind='block')
def wax_seal(m):
    m.cone(8, 1, 3.2, 6.2, 6.8, wax, steps=3, facets=14)
    m.cone(8, 3.2, 4.6, 4.6, 4.6, wax, steps=1, facets=14)
    m.box(7.2, 4.6, 7.2, 8.8, 5.2, 8.8, nibgold)
    m.box(4.4, 0.6, 7.2, 5.4, 1.4, 8.8, wax)
    m.box(10.6, 0.8, 7, 11.8, 1.6, 8.6, wax)


@model('undersigned_witness_mark', kind='block')
def witness_mark(m):
    m.box(3.5, 1, 7, 12.5, 14, 9, paper)
    m.box(3.5, 12.6, 6.8, 12.5, 14, 9.2, card)
    m.box(5, 9.4, 6.7, 11, 9.8, 6.9, ink)
    m.box(5, 7.6, 6.7, 9.6, 8, 6.9, ink)
    m.box(5, 5.8, 6.7, 10.6, 6.2, 6.9, ink)
    m.box(6.4, 2.4, 6.7, 11.2, 3.2, 6.9, wet, glow=True)


@model('undersigned_pen_name', kind='block')
def pen_name(m):
    m.box(2.5, 5, 7, 13.5, 12, 9, paper)
    m.box(2.5, 5, 6.8, 13.5, 6.2, 9.2, card)
    m.box(3.6, 8.4, 6.7, 12.4, 9, 6.9, ink)
    m.box(3.6, 10.2, 6.7, 8.4, 10.8, 6.9, ink)
    m.rod(11, 0, 9, 1.2, ink)
    m.cone(11, 0, -1.8, 1.2, 0.2, nibgold, steps=2)


@model('undersigned_signed_helmet', kind='worn', gui=ICON_VIEW)
def signed_helmet(m):
    """A box of folded paper for a helmet, a slot to see through, a seal on the brow and a gold nib standing up out of the top."""
    m.box(2.4, 2.6, 2.4, 13.6, 12.6, 13.6, paper)
    m.box(1.6, 2.6, 1.6, 14.4, 4, 14.4, card)
    m.box(3.4, 7.2, 1.8, 12.6, 9.2, 2.6, ink)
    m.box(7, 10.2, 1.6, 9, 11.8, 2.2, wax)
    m.box(1.8, 5, 1.8, 3.2, 12.8, 3.2, card)
    m.box(12.8, 5, 1.8, 14.2, 12.8, 3.2, card)
    m.cone(8, 12.6, 22, 3.6, 0.4, nibgold, steps=5)
    m.box(7.8, 13.4, 6.7, 8.2, 19, 9.3, ink)


@model('undersigned_signed_chestplate', kind='worn', gui=ICON_VIEW)
def signed_chestplate(m):
    """Folded paper plates over a paper body, each a little wetter than the one above. A seal is pressed into the chest and a single dark line crosses it."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, paper)
    m.box(4, 2.6, 5.2, 12, 5.6, 10.8, ink)
    m.box(4.2, 5.6, 5.0, 11.8, 8.4, 11.0, blotted)
    m.box(4.4, 8.4, 4.8, 11.6, 10.6, 11.2, card)
    m.box(4.6, 10.6, 4.6, 11.4, 12.6, 11.4, paper)
    m.box(6.6, 6.6, 4.5, 9.4, 9.4, 4.9, wax)
    m.box(7.2, 7.2, 4.4, 8.8, 8.8, 4.7, nibgold)
    for x0, x1 in ((0.4, 4.4), (11.6, 15.6)):
        m.box(x0, 10.6, 4.8, x1, 12, 11.2, paper)
        m.box(x0 - 0.2, 12, 4.6, x1 + 0.2, 12.6, 11.4, card)
        m.box(x0, 8.4, 5, x1, 10.6, 11, ink)
    m.box(4.4, 6.2, 4.3, 11.6, 6.6, 4.7, ink)
    m.box(4.4, 3.4, 4.3, 7.6, 3.8, 4.7, ink)


icons('undersigned_signed', pieces=('leggings', 'boots'), main=paper, trim=card, dark=ink, accent=wet, lit=glow, legs='wraps', boots='shoes')


def soak(w, h, start, seed, line=()):
    """Rows of a limb: paper at the top and ink soaking up from the foot, with threads that reach further than the rest."""
    grid = []
    for y in range(h):
        row = []
        for x in range(w):
            r = (x * 7 + y * 3 + seed * 5) % 11
            reach = start - (4 if r in (0, 5) else 2 if r == 3 else 0)
            d = y - reach
            if d < 0:
                row.append('P' if (x * 3 + y * 5 + seed) % 7 else 'p')
            elif d == 0:
                row.append('I')
            elif d < 3:
                row.append('i')
            else:
                row.append('j' if (x + y) % 5 else 'J')
        grid.append(row)
    for x, y in line:
        if 0 <= y < h and 0 <= x < w:
            grid[y][x] = 'J' if y >= start else 'j'
    return [''.join(r) for r in grid]


@armor('undersigned_signed')
def signed(s):
    """Paper plates that soak up ink from the feet, pale at the helmet and black at the boot. One unbroken line of a signature runs over the whole suit
    and down a ribbon behind it, and a gold nib stands up from the head."""
    s.ramp('paper', ['FFFFF4', 'F0EAD6', 'D6CDB0', 'B0A488'], 'PpqQ')
    s.ramp('ink', ['5A6AC0', '2C3A8A', '161E56', '080C2C'], 'IijJ')
    s.ramp('nib', ['FFF0A0', 'E0B848', 'A07820'], 'NnM')
    s.dot('W', 0x9A2E2E)
    s.dot('E', 0x080C2C)

    h = s.head
    h.shade('paper')
    h.map('f', ['PpPPpPPq', 'PpPpPPpq', 'ppPPPpPq', 'qJJJJJJq', 'qjEjjEjq', 'PqPPPPqq', 'IiPpPiIq', 'jJiIiIjJ'])
    h.map('r', ['PpPPpPPq', 'PpPpPPpq', 'ppPPPpPq', 'PpqPPPpq', 'ppPPpPPq', 'PqPPPPqq', 'IiPpPiIq', 'jJiIiIjJ'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['PpPPpPPq', 'PpPpPPpq', 'ppPPPpPq', 'PpqPPPpq', 'ppPPpPPq', 'PqPPPPqq', 'IiPpPiIq', 'jJiIiIjJ'])
    h.map('t', ['PpPPPPpq', 'PqPPPPqq', 'PqPNNPqq', 'PpPNnPpq', 'PpPNnPpq', 'PqPNnPqq', 'PqPPPPqq', 'qqpppqqq'])
    s.hat.map('f', ['...NN...', '..NNnN..', '..NnNn..', '...Nn...', '........', '........', '........', '........'])
    s.hat.map('r', ['...NN...', '..NNnn..', '...Nn...', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['...NN...', '..NNnN..', '..NnNn..', '...Nn...', '........', '........', '........', '........'])
    s.hat.map('t', ['...NN...', '..NMMn..', '..NMMn..', '...NN...', '........', '........', '........', '........'])

    b = s.body
    b.shade('paper')
    front = soak(8, 12, 7, 1, line=[(0, 3), (1, 2), (2, 3), (3, 4), (4, 3), (5, 2), (6, 3), (7, 4)])
    front[5] = 'PpPWWPpq'
    front[6] = 'pPpWWpPq'
    b.map('f', front)
    b.map('b', soak(8, 12, 6, 2, line=[(0, 4), (1, 3), (2, 4), (3, 5), (4, 4), (5, 3), (6, 4), (7, 5)]))
    b.map('r', soak(4, 12, 7, 3))
    b.map('l', soak(4, 12, 7, 4))
    b.map('t', ['PpPPPPpq', 'PqPPPPqq', 'PqPPPPqq', 'qqpppqqq'])
    a = s.arm
    a.shade('paper')
    for n, face in enumerate('frbl'):
        a.map(face, soak(4, 12, 6, 5 + n, line=[(0, 2), (1, 3), (2, 2), (3, 3)] if face == 'f' else ()))
    a.map('t', ['PppP', 'PppP', 'PppP', 'qqqq'])
    w = s.waist
    w.shade('paper')
    for n, face in enumerate('fb'):
        w.map(face, soak(8, 6, 3, 9 + n, line=[(0, 1), (1, 0), (2, 1), (3, 2), (4, 1), (5, 0), (6, 1), (7, 2)]), y=6)
    for n, face in enumerate('rl'):
        w.map(face, soak(4, 6, 3, 11 + n), y=6)
    g = s.leg
    g.shade('ink', tone=1)
    for n, face in enumerate('frbl'):
        g.map(face, soak(4, 12, 3, 13 + n, line=[(0, 5), (1, 6), (2, 5), (3, 6)] if face == 'f' else ()))
    f = s.foot
    f.shade('ink')
    for n, face in enumerate('frbl'):
        f.map(face, soak(4, 6, 0, 17 + n), y=6)
    f.map('u', ['jJJj', 'JjjJ', 'JjjJ', 'jJJj'])

    shape = []
    for y in range(20):
        if y < 3:
            shape.append('#' * 10)
        else:
            cx = 4.6 + 3.6 * math.sin((y - 3) * 0.62)
            wd = 1.6 + 0.5 * math.sin(y * 0.9)
            shape.append(''.join('#' if abs(x - cx) < wd else '.' for x in range(10)))
    copykit.armor_tool.WING_SHAPES['signature'] = shape
    wings(s, 'ink', 'signature', lining='ink', edge='ink')
    k = s.wing
    for y in range(3):
        for x in range(10):
            k.put('b', x, y, 'P' if (x + y) % 3 else 'p')
            k.put('f', 9 - x, y, 'p')
    for y in range(3, 20):
        for x in range(10):
            if shape[y][x] == '#' and (x * 5 + y * 3) % 7 == 0:
                k.put('b', x, y, 'I')


# Who is still out there.

@humanoid('undersigned_hand')
def hand(s):
    """A hand of paper that stood up out of the page: white to the wrist, a stain of ink at the cuff and five fingers fanned out of the top of its head."""
    s.ramp('paper', ['FFFFF4', 'F0EAD6', 'D6CDB0', 'B0A488'], 'PpqQ')
    s.ramp('ink', ['5A6AC0', '2C3A8A', '161E56', '080C2C'], 'IijJ')
    s.cover('paper')
    s.body.rect('f', 0, 8, 8, 12, 'i').hline('f', 8, 0, 8, 'I').vline('f', 4, 0, 8, 'q')
    s.arm.shade('paper', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'j')
    s.leg.shade('ink', tone=2)
    s.head.shade('paper')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'q')
    k = s.kit
    for x, lean in ((-3.0, 28), (-1.5, 12), (0, 0), (1.5, -12), (3.0, -28)):
        k.at(x, 5.8, 0, 1.1, 5.4, 0.9, 'F0EAD6', rot=('z', lean))
    k.at(0, 4.6, 0, 6.4, 1.0, 4.8, 'D6CDB0')


@humanoid('undersigned_blot')
def blot(s):
    """A blot that learned to walk: dark blue with a wet bright edge, two white pinpricks for eyes and a spill of itself round its feet."""
    s.ramp('ink', ['5A6AC0', '2C3A8A', '161E56', '080C2C'], 'IijJ')
    s.ramp('paper', ['FFFFF4', 'F0EAD6', 'D6CDB0'], 'PpQ')
    s.cover('ink')
    for part in (s.body, s.arm, s.leg):
        part.shade('ink')
    s.body.rect('f', 1, 2, 3, 4, 'I').vline('f', 6, 3, 10, 'I')
    s.head.shade('ink')
    s.head.rect('f', 1, 3, 3, 5, 'P').rect('f', 5, 3, 7, 5, 'P').rect('f', 2, 3, 3, 4, 'J').rect('f', 6, 3, 7, 4, 'J')
    k = s.kit
    k.at(0, -6.2, 0, 11, 0.6, 11, '0C1230')
    k.at(3.4, -5.8, 2.4, 3, 0.8, 3, '161E56')
    k.at(0, 4.8, 0, 4.4, 1.4, 4.4, '2C3A8A')
    k.at(0, 5.8, 0, 2.2, 1.0, 2.2, '5A6AC0')


@humanoid('undersigned_namesake')
def namesake(s):
    """Somebody who has read your name and come to see. A clerk's grey coat, a blank face with a strip of writing across it and a long feather pen held ready."""
    s.ramp('coat', ['9C9A92', '78766E', '58564E', '3A3832'], 'AaBb')
    s.ramp('paper', ['FFFFF4', 'F0EAD6', 'D6CDB0', 'B0A488'], 'PpqQ')
    s.ramp('ink', ['5A6AC0', '2C3A8A', '161E56', '080C2C'], 'IijJ')
    s.cover('coat')
    s.body.rect('f', 3, 1, 5, 11, 'P').hline('f', 6, 0, 8, 'q')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('paper')
    s.head.rect('f', 0, 3, 8, 5, 'q').hline('f', 3, 1, 7, 'J').hline('f', 4, 1, 5, 'j').hline('f', 4, 6, 7, 'J')
    k = s.kit
    k.at(0, 5.4, 0, 8.6, 1.0, 8.6, '3A3832')
    k.at(0, 6.2, 0, 5.4, 1.2, 5.4, '3A3832')
    k.at(-5.6, 1.0, 3.4, 0.5, 9, 0.5, 'F0EAD6', rot=('z', 14))
    k.at(-5.1, 5.6, 3.4, 0.9, 1.6, 0.4, '161E56', rot=('z', 14))
    k.at(3.6, 0.0, 3.2, 3.6, 5, 0.9, 'F0EAD6')


# Where they were. A floor is at y 0 and people stand at y 1.

COMMON = dict(paper='cc:undersigned_paper', pulp='cc:undersigned_pulp', ink='cc:undersigned_inkcrust', fibre='cc:undersigned_fibre', white='white_concrete', cream='white_terracotta',
              wool='white_wool', grey='light_gray_wool', blackw='black_wool', blue='blue_concrete', black='black_concrete', gold='gold_block', red='red_concrete', wood='dark_oak_planks',
              beam='stripped_dark_oak_log[axis=x]', beamz='stripped_dark_oak_log[axis=z]', post='stripped_dark_oak_log[axis=y]', stair='dark_oak_stairs[facing=east]',
              slab='dark_oak_slab[type=bottom]', glass='glass', pane='glass_pane', tint='black_stained_glass', water='water', lamp='lantern', hang='lantern[hanging=true]',
              chain='iron_chain', shelf='bookshelf', barrel='barrel[facing=up]', carpet='white_carpet', carpet2='black_carpet', iron='iron_block', end='end_rod[facing=up]',
              quartz='quartz_block', smooth='smooth_quartz', bone='bone_block', calcite='calcite')


def ribbon(b, pts, role, thick=0.0):
    """One continuous stroke through a list of points."""
    for a, z in zip(pts, pts[1:]):
        b.line(a, z, role, thick=thick)


dip = c.build('undersigned_dip_stand', (31, 36, 31), 'the dip stand at the foot of the order: an inkwell as wide as a cottage and a pen resting in it that has been dipped so often it is a part of the ink', **COMMON)
dip.fill(0, 0, 0, 30, 0, 30, ['paper', 'paper', 'wool', 'pulp'])
dip.disc(15, 0, 15, 14.5, ['wood', 'beam'])
dip.tower(15, 1, 13, 15, 10.5, ['glass', 'glass', 'tint'], inside='air')
dip.disc(15, 1, 15, 9.5, 'ink')
for y in range(2, 10):
    dip.disc(15, y, 15, 9.5, 'water')
dip.tower(15, 14, 17, 15, 6.5, ['glass', 'tint'], inside='air')
dip.disc(15, 18, 15, 7.5, 'gold', inner=6)
dip.disc(15, 13, 15, 10.5, 'iron', inner=9.5)
ribbon(dip, [(24, 1, 24), (22, 9, 21), (18, 22, 18), (14, 33, 12)], 'black', thick=1.2)
ribbon(dip, [(12, 33, 11), (10, 35, 9)], 'gold', thick=0.8)
dip.line((18, 22, 18), (20, 16, 20), 'gold', thick=0.5)
for ang in range(0, 360, 45):
    dip.set(15 + 14 * math.cos(math.radians(ang)), 1, 15 + 14 * math.sin(math.radians(ang)), 'lamp')
dip.fill(14, 1, 0, 16, 5, 3, 'air').fill(13, 5, 0, 17, 5, 3, 'wood')
dip.fill(3, 1, 3, 4, 3, 4, 'wool').fill(26, 1, 26, 27, 2, 27, 'wool')
dip.litter(2, 2, 28, 28, 'carpet', 0.05).litter(2, 2, 28, 28, 'carpet2', 0.03, seed=3).decay(0.05, roles=['glass', 'wood'], keep=2)
dip.loot(5, 1, 25, 'east').loot(25, 1, 5, 'west', kind='barrel')
dip.note(8, 1, 3, 'Dip Stand', 'Ink: blue-black. Do not shake the pen. The nib has been in the well for as long as the well has been here.',
         'We tried to lift it out to see what it was signing with. It came out dry and the well was fuller than before.', facing='south')

fold = c.build('undersigned_fold_hall', (41, 17, 27), 'the fold hall: forty desks laid for forty clerks, each with a sheet folded once for the file, twice for the drawer and three times for the pocket', **COMMON)
fold.fill(0, 0, 0, 40, 0, 26, ['paper', 'paper', 'cream', 'pulp'])
fold.walls(0, 1, 0, 40, 9, 26, ['cream', 'paper', 'paper', 'white'])
for x in range(0, 41, 5):
    fold.fill(x, 1, 0, x, 9, 0, 'post').fill(x, 1, 26, x, 9, 26, 'post')
fold.fill(0, 10, 0, 40, 10, 26, ['wood', 'beam'])
fold.gable(0, 11, 0, 40, 26, 'dark_oak_stairs', ridge='beam', end='cream', axis='x')
fold.fill(18, 1, 0, 22, 4, 0, 'air')
for x in range(3, 38, 6):
    for z in range(5, 22, 5):
        fold.fill(x, 1, z, x + 3, 1, z, 'slab')
        fold.fill(x, 2, z, x + 2, 2, z, 'carpet')
        fold.set(x + 1, 1, z + 1, 'stair')
for x in range(2, 39, 3):
    fold.fill(x, 1, 25, x, 4, 25, 'shelf')
for x in range(4, 38, 8):
    fold.set(x, 9, 13, 'hang')
for x in range(6, 36, 7):
    fold.fill(x, 4, 1, x, 8, 1, 'wool').fill(x + 1, 5, 1, x + 1, 8, 1, 'grey')
fold.litter(2, 2, 38, 24, 'carpet', 0.07).litter(2, 2, 38, 24, 'carpet2', 0.02, seed=4).decay(0.06, roles=['cream', 'paper'], keep=2)
fold.loot(2, 1, 23, 'east').loot(38, 1, 3, 'west', kind='barrel')
fold.note(20, 1, 23, 'Fold Hall', 'Folded once for the file. Folded twice for the drawer. Folded three times for the pocket. Nobody here has seen one unfolded.',
          'We opened one on the last desk. It was one line of writing long and it was a name. We folded it back along the same creases.', facing='north')

press = c.build('undersigned_stamp_house', (25, 22, 25), 'the stamp house: a hut built round one rubber stamp the size of a cart that comes down on its pad by itself and has not been asked to', **COMMON)
press.fill(0, 0, 0, 24, 0, 24, ['paper', 'paper', 'wool', 'pulp'])
press.fill(4, 0, 4, 20, 0, 20, ['wood', 'beam'])
press.walls(4, 1, 4, 20, 8, 20, ['cream', 'cream', 'paper', 'wood'])
for x, z in ((4, 4), (20, 4), (4, 20), (20, 20)):
    press.fill(x, 1, z, x, 9, z, 'post')
press.fill(4, 9, 4, 20, 9, 20, ['wood', 'beam'])
press.gable(4, 10, 4, 20, 20, 'dark_oak_stairs', ridge='beam', end='cream', axis='z')
press.fill(11, 1, 4, 13, 3, 4, 'air')
press.fill(8, 1, 8, 16, 2, 16, 'red')
press.fill(9, 5, 9, 15, 7, 15, 'wood')
press.fill(8, 8, 8, 16, 9, 16, 'beam')
press.fill(11, 10, 11, 13, 17, 13, 'post')
press.fill(10, 18, 10, 14, 19, 14, 'wood')
press.fill(12, 3, 12, 12, 4, 12, 'air')
for z in (9, 11, 13, 15):
    press.fill(9, 5, z, 15, 5, z, 'white') if z in (9, 13) else None
press.set(12, 20, 12, 'gold')
press.set(7, 4, 7, 'hang').set(17, 4, 17, 'hang').set(6, 1, 18, 'lamp').set(18, 1, 6, 'lamp')
press.litter(5, 5, 19, 19, 'carpet', 0.05).decay(0.05, roles=['cream', 'wood'], keep=2)
press.loot(6, 1, 6, 'east').loot(18, 1, 18, 'west', kind='barrel')
press.note(12, 1, 6, 'Stamp House', 'Approved. Approved. Approved. The stamp does not need a hand. It is fond of the pad.',
           'We moved the pad to see what it would do. It came down in the same place and it was a little sorry.', facing='south')

boss = c.build('undersigned_last_page', (55, 15, 55), 'the last page, where the line ends: it has crossed itself nine times getting here and it finishes with one round black full stop that does not want to be moved', **COMMON)
boss.fill(0, 0, 0, 54, 0, 54, ['paper', 'paper', 'cream', 'pulp'])
boss.disc(27, 0, 27, 26, 'paper')
for ring in range(26, 0, -1):
    if ring % 6 == 0:
        boss.disc(27, 0, 27, ring, 'pulp', inner=ring - 0.6)
ribbon(boss, [(2, 0, 49), (9, 0, 38), (15, 0, 46), (21, 0, 34), (27, 0, 27)], 'ink', thick=1.8)
ribbon(boss, [(52, 0, 6), (46, 0, 17), (40, 0, 9), (34, 0, 20), (27, 0, 27)], 'ink', thick=1.8)
boss.disc(27, 0, 27, 6.5, 'black')
boss.disc(27, 0, 27, 5, 'ink')
boss.disc(27, 1, 27, 0.5, 'air')
for y in range(1, 4):
    boss.disc(27, y, 27, 26.4, ['paper', 'cream', 'wool'], inner=24.4)
boss.disc(27, 4, 27, 26.8, 'cream', inner=23.6)
for ang in range(0, 360, 30):
    boss.set(27 + 25 * math.cos(math.radians(ang)), 5, 27 + 25 * math.sin(math.radians(ang)), 'lamp')
for ang in range(15, 360, 90):
    boss.ball(27 + 16 * math.cos(math.radians(ang)), 2, 27 + 16 * math.sin(math.radians(ang)), 3.2, 'water', squash=0.5)
boss.fill(25, 1, 52, 29, 4, 54, 'air').fill(24, 1, 49, 30, 5, 49, 'wood').fill(24, 1, 50, 24, 5, 54, 'wood').fill(30, 1, 50, 30, 5, 54, 'wood').fill(24, 6, 49, 30, 6, 54, 'wood')
boss.fill(25, 1, 49, 29, 4, 51, 'air')
# The way down stands in the south gate. The others are for whoever comes to fight.
boss.ways(27, 27, (0, 180, 270), 24, 27, 'wood')
boss.set(26, 2, 53, 'lamp').set(28, 2, 53, 'lamp')
boss.litter(3, 3, 51, 51, 'carpet', 0.02).litter(3, 3, 51, 51, 'carpet2', 0.02, seed=6)
boss.loot(27, 1, 12, 'south').loot(42, 1, 28, 'west')
boss.note(27, 1, 42, 'Last Page', 'The line ends here. We walked it from the first loop. It took nine days and it did not get shorter.',
          'Do not stand on the dot. It has been asked to move before. It does not move. It rolls.', facing='north')
boss.lair((27, 1, 27), (27, 1, 52))

name = c.build('undersigned_the_name', (49, 32, 29), 'the signature at the foot of the order: a wall of paper as tall as a house with one name written across it in a hand that is nobody in particular', **COMMON)
name.fill(0, 0, 0, 48, 0, 28, ['paper', 'paper', 'cream', 'pulp'])
name.fill(3, 1, 20, 45, 27, 21, ['paper', 'paper', 'cream'])
name.fill(2, 1, 19, 2, 28, 22, 'wood').fill(46, 1, 19, 46, 28, 22, 'wood').fill(2, 28, 19, 46, 29, 22, 'wood')
name.fill(2, 1, 19, 46, 1, 22, 'wood')
ribbon(name, [(8, 7, 19), (10, 14, 19), (14, 21, 19), (18, 24, 19), (21, 19, 19), (20, 12, 19), (15, 9, 19), (13, 14, 19), (17, 18, 19), (24, 17, 19), (28, 13, 19)], 'black', thick=1.3)
ribbon(name, [(28, 13, 19), (32, 20, 19), (35, 25, 19), (38, 20, 19), (36, 13, 19), (31, 11, 19), (30, 16, 19), (35, 18, 19), (41, 14, 19), (43, 9, 19)], 'black', thick=1.3)
ribbon(name, [(6, 5, 19), (16, 4, 19), (28, 5, 19), (40, 4, 19), (45, 3, 19)], 'black', thick=0.8)
name.ball(44, 3, 19, 1.8, 'black')
for x in (6, 14, 22, 30, 38):
    name.fill(x, 1, 8, x + 2, 1, 8, 'slab').fill(x, 2, 8, x + 1, 2, 8, 'carpet').set(x + 1, 1, 10, 'stair')
name.set(10, 8, 17, 'hang').set(38, 8, 17, 'hang').set(24, 12, 17, 'hang')
for x in range(4, 45, 8):
    name.set(x, 1, 3, 'lamp')
name.fill(3, 1, 25, 45, 4, 25, 'shelf')
name.litter(2, 2, 46, 18, 'carpet', 0.05).litter(2, 2, 46, 18, 'carpet2', 0.03, seed=5).decay(0.05, roles=['paper', 'wood'], keep=2)
name.loot(5, 1, 14, 'east').loot(43, 1, 14, 'west', kind='barrel')
name.note(24, 1, 14, 'Subject Record', 'Copy F-9. Subject: the signature at the foot of the order, E-9. Name illegible.',
          'We were sent to read it. It is a signature and it is meant for somebody who already knows the name.',
          'Every one of us reads it differently. We have agreed to write all the readings down and to be kind about the ones that are nobody.', facing='south')
name.zone('subject', 8, 1, 6, 40, 4, 17)

thin = c.build('undersigned_ring_gap', (37, 14, 37), 'the ring gap: ink has crept over everything in the copy and stops short of one clean ring the size of a doorway, as if the shape were still not allowed', **COMMON)
thin.fill(0, 0, 0, 36, 0, 36, ['ink', 'ink', 'pulp'])
thin.disc(18, 0, 18, 17, ['ink', 'ink', 'black'])
for y in range(1, 3):
    thin.disc(18, y, 18, 16, 'water')
thin.disc(18, 0, 18, 8.4, 'pulp')
thin.disc(18, 1, 18, 8.4, 'air')
thin.disc(18, 2, 18, 8.4, 'air')
thin.disc(18, 1, 18, 8.9, 'paper', inner=8.4)
thin.disc(18, 2, 18, 8.9, 'paper', inner=8.4)
thin.disc(18, 1, 18, 4.6, 'paper')
thin.disc(18, 2, 18, 4.6, 'paper')
thin.disc(18, 0, 18, 4.6, 'pulp')
thin.disc(18, 3, 18, 4.6, 'paper', inner=4.0)
thin.disc(18, 1, 18, 3.9, 'water')
thin.disc(18, 0, 18, 3.9, 'ink')
for ang in range(0, 360, 30):
    thin.set(18 + 8.7 * math.cos(math.radians(ang)), 3, 18 + 8.7 * math.sin(math.radians(ang)), 'lamp')
thin.fill(17, 0, 28, 19, 2, 36, 'pulp').fill(17, 1, 28, 19, 2, 36, 'air')
thin.fill(16, 0, 26, 20, 0, 28, 'pulp')
for x, z in ((4, 5), (31, 6), (5, 30), (31, 29)):
    thin.fill(x, 1, z, x, 6, z, 'black').set(x, 7, z, 'gold')
thin.loot(7, 1, 18, 'east', kind='barrel')
thin.note(18, 1, 25, 'Ring Gap', 'The ink goes everywhere in the copy. It stops here at a ring and will not go in. The edge is clean enough to read by.',
          'Somebody has dropped a pen in the ring. It lies there and stays dry. Nobody has gone in to get it.', facing='north')
thin.zone('thin', 8, 0, 8, 28, 3, 28)

post = c.build('undersigned_post', (23, 12, 19), 'the camp MFLUX left inside a large envelope: a bed, a store and a bench, and a book on the shelf holding every reading anyone has made of the name', **COMMON)
post.use(bed='gray_bed[facing=north,part=foot]', bed2='gray_bed[facing=north,part=head]', bench='smithing_table', bench2='grindstone[face=floor,facing=north]')
post.fill(0, 0, 0, 22, 0, 18, ['paper', 'paper', 'cream', 'pulp'])
post.fill(2, 0, 2, 20, 0, 16, ['wood', 'beam'])
post.walls(2, 1, 2, 20, 4, 16, ['cream', 'paper', 'white'])
post.gable(2, 5, 2, 20, 16, 'quartz_stairs', ridge='quartz', end='cream', axis='x')
post.fill(10, 1, 2, 12, 3, 2, 'air')
post.set(7, 3, 2, 'pane').set(15, 3, 2, 'pane').set(4, 3, 9, 'pane').set(18, 3, 9, 'pane')
post.set(11, 4, 2, 'red')
post.set(5, 1, 14, 'lamp').set(17, 1, 14, 'lamp').set(11, 4, 9, 'hang')
post.fill(5, 1, 5, 6, 1, 5, 'barrel').fill(5, 2, 5, 5, 2, 5, 'barrel').fill(5, 1, 6, 5, 1, 6, 'barrel')
post.set(17, 1, 14, 'bed').set(17, 1, 15, 'bed2')
post.set(15, 1, 5, 'bench').set(16, 1, 5, 'bench2').set(15, 1, 6, 'stair')
post.fill(8, 1, 15, 14, 3, 15, 'shelf')
post.fill(9, 1, 9, 13, 1, 9, 'carpet')
post.litter(3, 3, 19, 15, 'carpet', 0.04)
post.loot(5, 1, 10, 'east').loot(18, 1, 7, 'west', kind='barrel')
post.note(11, 1, 14, 'Field Post, F9', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
          'The book on the shelf is the readings. One page for each of us and every page has a different name on it. Add yours. Do not turn to the last page.',
          'We turned to the last page. The last reading is in the hand of whoever has the book open.', facing='south')
post.zone('post', 3, 1, 3, 19, 4, 15)
post.zone('bed', 17, 1, 14, 17, 1, 15)
post.zone('storage', 5, 1, 5, 6, 2, 6)
post.zone('bench', 15, 1, 5, 16, 1, 5)
