"""Copy 13, Blank: a page that is drawing itself. White paper, black ink, grey pencil and one red pencil under a lamp that never goes off."""

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('13')
c.world(sky=0xF6F4EE, fog=0xFFFFFF, clouds=0x2A2A30, cloud_height=262, sun_at=12, daylight=1.0, stars=0.0, sunlight=0xFFFFFF, light=0x1A1A1A,
        music='minecraft:music.game', particle='white_ash', chance=0.002)
c.biome('margin', grass=0xE8E8E4, water=0x101014, sky=0xF6F4EE, fog=0xFFFFFF, particle='white_ash', chance=0.002)
c.biome('half_drawn', grass=0xDCDEE4, water=0x101014, sky=0xE2E6EE, fog=0xEEF2F8, particle='ash', chance=0.004, temp=0.3)
c.biome('rubbed_out', grass=0xE4DCDA, water=0x101014, sky=0xEDE4E2, fog=0xF6ECEA, particle='white_ash', chance=0.014)
c.biome('scribble_wood', grass=0x9A9AA0, water=0x0A0A0C, sky=0xBEBEC4, fog=0xCACACE, fog_end=96, particle='ash', chance=0.024)
c.biome('dog_ears', grass=0xEEE4D8, water=0x141012, sky=0xF4EADE, fog=0xFAF0E4, particle='crimson_spore', chance=0.002, temp=0.9)

c.ground('blank_paper', 'paper', 0xF2F0EA, accent=0xDCD8CE)
c.ground('drawn_ink', 'plain', 0x1C1C22, accent=0x2E2E36)
c.ground('pencil_mark', 'paper', 0xEEEDE8)
c.ground('cross_hatch', 'paper', 0xEAE8E2)
# Pencil: two soft grey strokes, not quite straight. Hatching: lines one way and then the other, the second pass lighter.
pencil, hatch = c.faces['pencil_mark'], c.faces['cross_hatch']
for i in range(16):
    for y, tone in ((4 + (i * 3 // 16), (124, 124, 132)), (11 - (i // 7), (150, 150, 158))):
        if (i + y) % 9 != 4:
            pencil.putpixel((i, y), tone + (255,))
    for j in range(16):
        if (i + j) % 4 == 0:
            hatch.putpixel((i, j), (40, 40, 46, 255))
        elif (i - j) % 4 == 2 and (i + j) % 4 != 0:
            hatch.putpixel((i, j), (96, 96, 104, 255))
c.icons['pencil_mark'] = copykit._cube_icon(pencil)
c.icons['cross_hatch'] = copykit._cube_icon(hatch)
c.ore('inkstone', 0x26262E, 'drop', 'lump', 'bead', host='blank_paper')
c.ore('graphene_shale', 0x5C606C, 'bar', 'crust', 'plate', host='blank_paper')
c.ore('chalkheart', 0xFFFDF2, 'clump', 'block', 'gem', host='cross_hatch')
c.ore('erasure', 0xC84848, 'flake', 'flakes', 'disc', host='cross_hatch')
c.icon('draft_corner', 0xF2F0EA, ['', '1111111111111k', '111111111111k', '11k1111111k1', '1k1k11111k3', '11k1111kk33', '111k11k1133', '11kkk11133', '111k111k3',
                                   '11k1k1k33', '1k111k33', '1111rr3', '111r33', '11333', '133', '3'],
       k=0x1C1C22, r=0xC8282C)
c.food('rice_paper_roll', 'wrap', 0xF0ECE0, a=0xF8F4EA, b=0xC8282C, c=0x2A2A30)
c.food('ink_noodles', 'bowl', 0x1C1C22, a=0x2E2E36, b=0xF0EEE8, c=0xC8282C)

paper = c.mat('c13_paper', 'enamel', 0xF2F0EA)
ink = c.mat('c13_ink', 'enamel', 0x1C1C22)
lead = c.mat('c13_graphite', 'metal', 0x5C606C)
red = c.mat('c13_red', 'enamel', 0xC8282C)
chalk = c.mat('c13_chalk', 'clay', 0xFFFDF2)
glow = c.mat('c13_erasure', 'energy', 0xE85A5A)


@model('ruling_edge', grip=(8, 2))
def ruling_edge(m):
    """A steel rule with an edge ground on one side and every millimetre marked. The guard is a small set square."""
    haft(m, -6, 5, 1.8, ink, red, [(-5, -3), (1, 3)])
    m.box(6.2, 5, 7.3, 9.8, 31, 8.7, 'steel')
    m.box(9.8, 6, 7.6, 10.8, 30.5, 8.4, lead)
    m.box(7.6, 29, 7.2, 8.4, 29.8, 8.8, ink)
    for i in range(23):
        y = 6.6 + i
        long = 1.8 if i % 5 == 0 else 0.9
        m.box(6.2, y, 7.1, 6.2 + long, y + 0.36, 7.3, ink)
        m.box(6.2, y, 8.7, 6.2 + long, y + 0.36, 8.9, ink)
    m.box(3, 4, 7.2, 13, 5, 8.8, paper)
    m.bar(3, 5, 8, 9.6, 0.7, 1.6, paper)
    m.box(3, 4.2, 7.1, 13, 4.6, 8.9, ink)
    m.box(7.4, -7, 7.4, 8.6, -6, 8.6, red, glow=True)


@model('scratching_knife', grip=(8, 2), motion='dagger')
def scratching_knife(m):
    """A craft knife with a slanted blade and an eraser for a pommel. The handle is ruled down one side in red."""
    m.box(7, -3, 7, 9, 8, 9, lead)
    m.box(8.8, -2, 7.4, 9.2, 7, 8.6, red)
    m.box(6.8, -6, 6.8, 9.2, -3, 9.2, chalk)
    m.box(6.7, -3.4, 6.7, 9.3, -2.8, 9.3, 'steel')
    m.box(6.6, 8, 6.6, 9.4, 10, 9.4, 'steel')
    m.ribbon([(8, 10), (8.4, 14), (9.2, 18), (10.2, 21)], 2.6, 0.5, 0.5, 'steel', edge=paper)
    m.box(7.6, 10.4, 7.5, 8.4, 11.2, 8.5, glow, glow=True)


@model('inkwell', grip=(8, 0), motion='hammer')
def inkwell(m):
    """A cut glass inkwell on a black handle, full of ink, with a pen still standing in it."""
    haft(m, -8, 12, 1.8, 'wood_charred', red, [(-7, -5), (3, 4)])
    m.box(2.6, 12, 2.6, 13.4, 13, 13.4, 'brass')
    m.box(3, 13, 3, 13, 21, 13, 'glass')
    m.box(4.2, 13.4, 4.2, 11.8, 19.6, 11.8, ink)
    for x, z in ((3, 3), (12.4, 3), (3, 12.4), (12.4, 12.4)):
        m.box(x, 13, z, x + 0.6, 21, z + 0.6, paper)
    m.cone(8, 21, 23.4, 4.4, 2.2, 'glass', steps=2)
    m.box(6.6, 23.4, 6.6, 9.4, 24.6, 9.4, 'brass')
    m.bar(8, 22, 10.6, 29, 0.5, 0.5, ink)
    m.ribbon([(10.2, 25), (12.2, 27.2), (12, 29.4), (10.8, 30.4)], 1.8, 0.4, 0.3, paper)
    m.box(7.6, 15, 7.6, 8.4, 17, 8.4, glow, glow=True)


@model('red_pencil', grip=(8, 2), motion='staff')
def red_pencil(m):
    """A red pencil as tall as you, sharpened to a long point, with the eraser worn down to the metal at the other end."""
    m.cone(8, -12, 22, 2.1, 2.1, red, steps=1, facets=6)
    for y in (-2, 6, 14):
        m.cone(8, y, y + 0.4, 2.2, 2.2, ink, steps=1, facets=6)
    m.cone(8, 22, 28.6, 2.1, 0.7, 'wood_birch', steps=3, facets=6)
    m.cone(8, 28.6, 31, 0.7, 0.1, lead, steps=2, facets=6)
    m.cone(8, -14, -12, 2.3, 2.3, 'steel', steps=1)
    m.cone(8, -15, -14, 2.0, 2.0, chalk, steps=1)
    m.box(7.5, 30, 7.5, 8.5, 31, 8.5, glow, glow=True)
    m.box(9.8, 0, 7.6, 10.4, 10, 8.4, 'gold')


bow('tracing_bow', paper, ink, lead, accent=red, glow=glow, length=34, style='recurve', string='black_wool')
pickaxe('graphite_pick', lead, 'wood_birch', red, accent=ink, length=22, style='straight')
toolaxe('guillotine_axe', 'steel', ink, red, accent=paper, length=21, style='broad')
shovel('blotting_spade', paper, ink, lead, length=24, style='square')
hoe('margin_hoe', 'steel', 'wood_birch', red, length=24, style='hoe')
fishing_rod('line_rod', 'wood_birch', ink, lead, accent=red, length=34, style='plain')


@model('rubber_crumb', kind='block')
def rubber_crumb(m):
    m.box(4, 1, 5, 11, 4, 10, chalk)
    m.box(4, 3.2, 5, 6, 4, 10, lead)
    m.box(11.4, 1, 6, 12.6, 2, 7, chalk)
    m.box(12.8, 1, 9, 13.6, 1.8, 9.8, chalk)
    m.box(7, 4, 7, 9, 4.4, 8, glow, glow=True)


@model('margin_note', kind='block')
def margin_note(m):
    m.box(3, 1, 3, 13, 1.6, 13, paper)
    m.box(5, 1.6, 3, 5.6, 1.8, 13, red)
    for z in (5, 7, 9, 11):
        m.box(6.4, 1.6, z, 12, 1.75, z + 0.4, ink)
    m.box(9, 1.6, 3, 13, 4.6, 3.6, paper)
    m.box(11, 1.8, 6, 12, 2.2, 7, glow, glow=True)


@model('last_eraser', kind='block')
def last_eraser(m):
    m.box(3, 1, 5, 12, 5, 11, chalk)
    m.box(6, 0.8, 4.8, 12.2, 5.2, 11.2, ink)
    m.box(6, 3, 4.6, 12.2, 3.6, 11.4, red)
    m.box(3, 1, 5, 4, 2, 11, lead)
    m.box(4, 5, 7, 5, 5.4, 9, glow, glow=True)


icons('linework', main=paper, trim=ink, dark='coal', accent=red, lit=glow, helm='helm', face='none', top='stem', arms='pads', front='plate', legs='full', boots='tall')


@armor('linework')
def linework(s):
    """White plates with every edge inked, a smooth blank helm with a face drawn on it, a red pencil behind the ear and on the back
    a pair of folded paper wings, creased where somebody made them into a plane."""
    s.ramp('paper', ['FFFFFF', 'F0EEE8', 'D8D6D0', 'B4B2AC'], 'WwvV')
    s.ramp('ink', ['3A3A42', '1C1C22', '08080C'], 'KkN')
    s.ramp('red', ['F06060', 'C8282C', '7A1418'], 'RrX')
    s.ramp('lead', ['A0A0AA', '6E6E78'], 'Gg')
    h = s.head
    h.map('f', ['kkkkkkkk', 'kWWWWWRk', 'kWkWWkRk', 'kWWWWWwk', 'kWWWkWwk', 'kWkkkWwk', 'kwwwwwvk', 'kkkkkkkk'])
    h.map('r', ['kkkkkkkk', 'kWWWWWwk', 'kWkWkWwk', 'kWWWWWwk', 'kWWkWWwk', 'kWWWWWwk', 'kwwwwwvk', 'kkkkkkkk'])
    h.map('l', ['kkkkkkkk', 'kWWWWWwk', 'kWwkWkWk', 'kWWWWWwk', 'kWWkWWwk', 'kWWWWWwk', 'kwwwwwvk', 'kkkkkkkk'])
    h.map('b', ['kkkkkkkk', 'kWkWkWkk', 'kkWkWkWk', 'kWkWkWkk', 'kkWkWkWk', 'kWkWkWkk', 'kkwkwkwk', 'kkkkkkkk'])
    h.map('t', ['kkkkkkkk', 'kWWWWWwk', 'kWWWWWwk', 'kWWGGWwk', 'kWWGGWwk', 'kWWWWWwk', 'kwwwwwvk', 'kkkkkkkk'])
    # The red pencil tucked behind the right ear and the tip of it showing on the left.
    s.hat.map('r', ['........', '........', 'XRRRRRGN', 'rrrrrrGg', '........', '........', '........', '........'])
    s.hat.map('l', ['........', '........', 'N.......', 'g.......', '........', '........', '........', '........'])
    b = s.body
    b.map('f', ['kkkkkkkk', 'kWWwkWWk', 'kWWwkWwk', 'kwwvkwvk', 'kkkkkkkk', 'kWWWWWwk', 'kWRRRWwk', 'kRWWWRwk', 'kWRRRwvk', 'kkkkkkkk', 'kWwkkWwk', 'kkkkkkkk'])
    b.map('b', ['kkkkkkkk', 'kWkWkWkk', 'kkWkWkWk', 'kWkWkWkk', 'kkkkkkkk', 'kWWWWWwk', 'kWWWWWwk', 'kwwwwwvk', 'kkkkkkkk', 'kWkWkWkk', 'kkWkWkWk', 'kkkkkkkk'])
    for face in 'rl':
        b.map(face, ['kkkk', 'kWwk', 'kWwk', 'kwvk', 'kkkk', 'kWwk', 'kWwk', 'kwvk', 'kkkk', 'kWwk', 'kwvk', 'kkkk'])
    b.map('t', ['kkkkkkkk', 'kWWWWWwk', 'kwwwwwvk', 'kkkkkkkk'])
    a = s.arm
    a.map('f', ['kkkk', 'kWWk', 'kWwk', 'kkkk', 'kWwk', 'kwvk', 'kkkk', 'kWwk', 'kWwk', 'kkkk', 'kGgk', 'kkkk'])
    a.map('r', ['kkkk', 'kWRk', 'kRWk', 'kkkk', 'kWwk', 'kwvk', 'kkkk', 'kWwk', 'kWwk', 'kkkk', 'kGgk', 'kkkk'])
    a.copy('f', 'b')
    a.copy('f', 'l')
    a.map('t', ['kkkk', 'kWwk', 'kwvk', 'kkkk'])
    w = s.waist
    for face, rows in (('f', ['kkkkkkkk', 'kWWwwWWk', 'kwwvvwwk', 'kkkkkkkk', 'kWwkkWwk', 'kkkkkkkk']), ('b', ['kkkkkkkk', 'kWkWkWkk', 'kkWkWkWk', 'kkkkkkkk', 'kWwkkWwk', 'kkkkkkkk'])):
        w.map(face, rows, y=6)
    w.map('r', ['kkkk', 'kWwk', 'kwvk', 'kkkk', 'kWwk', 'kkkk'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    for face in 'frbl':
        g.map(face, ['kkkk', 'kWwk', 'kWwk', 'kwvk', 'kkkk', 'kRrk', 'kkkk', 'kWwk', 'kWwk', 'kwvk', 'kkkk', '.kk.'])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['kkkk', 'kWwk', 'kRrk', 'kWwk', 'kkkk', 'NNNN'], y=6)
    f.map('u', ['NNNN', 'NkkN', 'NkkN', 'NNNN'])
    wings(s, 'paper', 'wing', lining='paper', edge='ink')
    k = s.wing
    shape = copykit.armor_tool.WING_SHAPES['wing']
    for face in 'bf':
        sheet = []
        for y in range(20):
            row = []
            for x in range(10):
                sx = x if face == 'b' else 9 - x
                if shape[y][sx] != '#':
                    row.append('_')
                elif y == 0 or sx == 0 or sx + 1 < 10 and shape[y][sx + 1] != '#' or sx == 9:
                    row.append('k')
                elif sx == min(8, y // 2 + 1) or y > 5 and sx == min(8, (y - 6) // 3 + 5):
                    row.append('N' if face == 'b' else 'v')
                else:
                    row.append('W' if (sx + y) % 6 else 'w')
            sheet.append(''.join(row))
        k.map(face, sheet)
    k.map('b', ['_RRRr_____'], y=3)


@humanoid('blank_scribbler')
def blank_scribbler(s):
    """Somebody drawn by going round and round until they looked done. Black scribble on white, with no face to speak of."""
    s.ramp('paper', ['FFFFFF', 'E8E6E0', 'C8C6C0'], 'WwV')
    s.ramp('ink', ['2A2A32', '0E0E12'], 'Kk')
    s.cover('paper')
    for part, wide in ((s.body, 8), (s.leg, 4), (s.arm, 4), (s.foot, 4), (s.waist, 8)):
        for face in 'frbl':
            w = wide if face in 'fb' else 4
            for y in range(6 if part is s.foot else 0, 12):
                for x in range(w):
                    if (x * 3 + y * 2) % 7 in (0, 1) or (x * 5 - y) % 9 == 0:
                        part.put(face, x, y, 'k' if (x + y) % 3 else 'K')
    s.head.shade('paper')
    for face in 'frbl':
        s.head.map(face, ['KkKkkKkK', 'kWWkkWWk', 'KkWWWWkK', 'WkkWWkkW', 'kKkkkkKk', 'WWkKKkWW', 'kkKWWKkk', 'KkkkkkkK'])
    s.head.rect('f', 2, 3, 3, 4, 'W').rect('f', 5, 3, 6, 4, 'W')
    k = s.kit
    for i, (x, y, a) in enumerate(((-2, 9, 20), (1.5, 9.4, -35), (0, 10.2, 70), (-1, 8.6, -10), (2.6, 8.8, 45))):
        k.at(x, y - 4, 0, 7, 0.6, 0.6, '16161C', rot=('z', a))
        k.at(0, y - 3.7, x * 0.6, 0.6, 0.6, 6.4, '2A2A32', rot=('x', a))
    k.at(0, -1.4, 4.3, 3, 0.5, 0.4, '0E0E12')


@humanoid('blank_outline')
def blank_outline(s):
    """A person who was only ever outlined. White inside every line, the lines in ink and a head that is just its edges."""
    s.ramp('paper', ['FFFFFF', 'F0EEE8', 'D8D6D0'], 'WwV')
    s.ramp('ink', ['1C1C22', '08080C'], 'Kk')
    s.cover('paper')
    for part, wide in ((s.body, 8), (s.arm, 4), (s.leg, 4), (s.foot, 4), (s.waist, 8)):
        for face in 'frbl':
            w = wide if face in 'fb' else 4
            for y in range(6 if part is s.foot else 0, 12):
                for x in range(w):
                    part.put(face, x, y, 'K' if x in (0, w - 1) or y in (0, 11) else 'W' if (x + y) % 5 else 'w')
    s.body.vline('f', 4, 2, 12, 'K').dots('f', 'K', (2, 4), (6, 4))
    s.head.shade('paper')
    for face in 'frbl':
        s.head.map(face, ['KKKKKKKK', 'K......K', 'K......K', 'K......K', 'K......K', 'K......K', 'K......K', 'KKKKKKKK'])
    s.head.map('t', ['KKKKKKKK'] + ['K......K'] * 6 + ['KKKKKKKK'])
    k = s.kit
    t, r = 0.5, 4.3
    for x in (-r, r):
        for z in (-r, r):
            k.at(x, 0, z, t, 8.6, t, '0C0C10')
    for y in (-4.3, 4.3):
        for x in (-r, r):
            k.at(x, y, 0, t, t, 8.6, '0C0C10')
        for z in (-r, r):
            k.at(0, y, z, 8.6, t, t, '0C0C10')
    k.at(0, 0, 0, 8.2, 8.2, 8.2, 'F4F2EC')
    k.at(-1.6, 1, r, 0.8, 0.8, 0.3, '0C0C10').at(1.6, 1, r, 0.8, 0.8, 0.3, '0C0C10').at(0, -1.6, r, 2.4, 0.4, 0.3, '0C0C10')


@humanoid('blank_corrector')
def blank_corrector(s):
    """The one who goes round with the red pencil. Grey coat, red sleeve guards, a red eyeshade and a pencil behind each ear."""
    s.ramp('coat', ['8A8A92', '60606A', '3E3E46', '24242A'], 'CcdD')
    s.ramp('red', ['F06060', 'C8282C', '7A1418'], 'RrX')
    s.ramp('skin', ['E8E2DA', 'C8C0B6', '9A9088'], 'Hhj')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').dots('f', 'R', (2, 2), (5, 2))
    s.body.rect('f', 1, 6, 2, 8, 'r')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['____', '____', '____', '____', 'RRRR', 'rrrr', 'rrrr', 'XXXX', '____', '____', 'HHHH', 'hhhh'])
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 2, 'D').rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    s.leg.shade('coat', tone=2)
    k = s.kit
    k.at(0, 4.2, 5.6, 9, 0.5, 3.6, 'C8282C', rot=('x', -12))
    k.at(0, 4.4, 0, 9, 0.8, 9, 'C8282C')
    for x in (-4.4, 4.4):
        k.at(x, 1, 0, 0.6, 0.6, 7, 'C8282C')
        k.at(x, 1, 3.8, 0.6, 0.6, 0.8, '3A3A42')


# Places. All of them are on paper, one way or another.
import places_blank  # noqa: E402

places_blank.draw(c)
