"""Copy E1, Under the Bed: the dark under the bed in the Nursery, at toy size. Slats and a sagging mattress for a sky, drifts of dust, lost things the size of buildings and
one strip of yellow light from a door left open a crack."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e1')
c.world(sky=0x1E150E, fog=0x2A1D12, fog_start=8, fog_end=250, sun_at=80, daylight=0.5, stars=0.0, sunlight=0xFFC878, light=0x120C08, block_light=0xFFB868,
        music='minecraft:music.game', particle='white_ash', chance=0.006)
c.biome('dust_drifts', grass=0xB8A58A, water=0x6A6A60, sky=0x241A12, fog=0x3A2C20, particle='white_ash', chance=0.01, temp=0.6)
c.biome('marble_flats', grass=0x8A6A44, water=0x5A6A70, sky=0x1E150E, fog=0x30241A, particle='glow', chance=0.0015, temp=0.5)
c.biome('the_rows', grass=0x9A8460, water=0x5A5A58, sky=0x241A12, fog=0x2E2218, fog_end=170, particle='white_ash', chance=0.006, temp=0.5)
c.biome('spring_fields', grass=0x7A7466, water=0x585E64, sky=0x1A120C, fog=0x2A1E14, particle='ash', chance=0.004, temp=0.4)

c.ground('underbed_dust', 'speckle', 0xA89880, accent=0x7A6C58, second=0xC8BCA6)
c.ground('underbed_plank', 'planks', 0x7A5232, accent=0x4A2E1C, second=0x93683E)
c.ground('underbed_quilt', 'lines', 0xB0A890, accent=0x6A7C98)
c.ground('underbed_light', 'planks', 0xFFD070, accent=0xE8A840, second=0xFFF0B8)
c.ground('underbed_shelf', 'tile', 0x8E6A44, accent=0x3E2A1A, second=0xE8DCC0)
c.ore('underbed_dustlode', 0xC8B890, 'flake', 'flakes', 'bead', host='underbed_dust')
c.ore('underbed_slatiron', 0x8A94A0, 'vein', 'shards', 'ingot', host='underbed_plank')
c.ore('underbed_bedspring', 0xB8C0C8, 'wire', 'curl', 'coil', host='underbed_plank')
c.ore('underbed_lostling', 0xE8C060, 'eye', 'lump', 'gem', host='underbed_dust')
c.icon('underbed_lens', 0xC8D8E0, ['', '', '.....33333', '...3322222233', '..32211111223', '.3211kkkkk1123', '.3211kwwwk1123', '.321kkwkkk1123', '.321kkkkkk1123', '.3211kkkkk1123', '..32211111223',
                                  '...3322222233', '....4433333', '.....4k4k4'], k=0x3A4A58, w=0xFFFFFF)
c.food('underbed_crust', 'loaf', 0xC89858, a=0xE8C888, b=0x8A5A28, c=0x6A4020)
c.food('underbed_cold_tea', 'flask', 0x9A6A3A, a=0xB88848, b=0xE8D8B0, c=0x4A3220)


def disc_rows(r, cx=7.5, cy=8.5, holes=(), swirl=False, rim=False, mark=False):
    """A round thing lit from the top left, as 16 rows. k is a dark mark and w a glint."""
    rows = []
    for y in range(16):
        row = ''
        for x in range(16):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if d > r:
                row += '.'
                continue
            t = (dx + dy) / (2 * r) * 0.8 + 0.5 * (d / r) ** 2
            ch = str(min(5, max(1, int(1 + t * 3.2 + 0.4))))
            if rim and d > r - 1.1:
                ch = '4'
            if swirl and abs(dy - 2.2 * math.sin(dx * 0.9)) < 1.0 and d < r - 1.2:
                ch = 'k'
            if mark and abs(dx) < 1.6 and abs(dy) < 2.6 and d < r - 2.4 and (x + y) % 2 == 0:
                ch = 'k'
            if (x, y) in holes:
                ch = 'k'
            if (x, y) == (round(cx - r * 0.38), round(cy - r * 0.38)):
                ch = 'w'
            row += ch
        rows.append(row)
    return rows


c.icon('underbed_marble', 0x5CA8E0, disc_rows(5.6, swirl=True), k=0xE8F4FF, w=0xFFFFFF)
c.icon('underbed_button', 0xE8D8B0, disc_rows(5.2, holes=((6, 7), (9, 7), (6, 10), (9, 10)), rim=True), k=0x3A2A1A, w=0xFFFFFF)
c.icon('underbed_coin', 0xC8A058, disc_rows(5.4, rim=True, mark=True), k=0x6A4A20, w=0xFFF4C0)
c.icon('underbed_lost_sock', 0x5A7E82, ['', '', '.....22222', '.....21113', '.....2aaa3', '.....21113', '.....2aaa3', '.....21113', '.....21113', '.....2aaa3', '....2111133', '...211111333', '..21111111113', '..2aaaaaaaa13',
                                       '..2111111113', '...222222333'], a=0xF2EAD0)

# Everything is made out of what lies about under a bed.
clothm = c.mat('ce01_sock', 'cloth', 0x5A7E82)
cream = c.mat('ce01_cream', 'cloth', 0xE8DEC4)
quiltm = c.mat('ce01_quilt', 'cloth', 0xB6A98E)
dustm = c.mat('ce01_dust', 'cloth', 0xA89880)
ironm = c.mat('ce01_iron', 'metal', 0xB0B8C0)
darkiron = c.mat('ce01_dark', 'metal', 0x4A5058)
brass = c.mat('ce01_brass', 'metal', 0xC8A058)
slat = c.mat('ce01_slat', 'wood', 0x7E5832)
paintm = c.mat('ce01_paint', 'enamel', 0xF0ECE0)
glassm = c.mat('ce01_glass', 'crystal', 0x7CC0E8)
bulb = c.mat('ce01_bulb', 'crystal', 0xFFE8A0)
lampm = c.mat('ce01_lamp', 'energy', 0xFFC070)


@model('underbed_bed_slat', grip=(8, 1), motion='greatsword')
def bed_slat(m):
    """A bed slat: a long flat board with the screw holes still in it, a metal bracket at the hand end and a grey edge of dust along one side."""
    haft(m, -6, 5, 1.8, slat, cream, [(-5, -1), (1.5, 4.5)], cap=brass)
    m.box(6.2, 5, 7.3, 9.8, 6.4, 8.7, ironm)
    m.box(5.6, 6.4, 7.0, 10.4, 30, 9.0, slat)
    m.box(9.4, 8, 6.8, 10.4, 28, 9.2, dustm)
    for y in (10, 17, 24):
        m.box(7.0, y, 6.8, 8.8, y + 1.6, 9.2, darkiron)
    m.box(5.6, 30, 7.4, 10.4, 31.6, 8.6, ironm)


@model('underbed_hairpin', grip=(8, 1), motion='dagger')
def hairpin(m):
    """A hairpin: two long wires from a bent top, one of them a little crimped, and a glass bead where it was meant to be pretty."""
    m.box(6.6, 1, 7.4, 7.4, 17, 8.6, ironm)
    m.box(8.6, 1, 7.4, 9.4, 17, 8.6, ironm)
    for i in range(5):
        m.box(6.4 + (0.1 if i % 2 else 0), 1.5 + i * 1.4, 7.4, 9.6, 2.5 + i * 1.4, 8.6, ironm)
    m.box(6.6, -4, 7.4, 9.4, 1, 8.6, ironm)
    m.cone(8, -7, -3.6, 1.8, 1.6, glassm, steps=2, facets=8)
    m.box(7.4, 17, 7.4, 8.6, 19, 8.6, ironm)


@model('underbed_broomstick', grip=(8, 6), motion='polearm')
def broomstick(m):
    """A broom handle with a ring of string for a hook and a tuft of bristles worn down to a point at the working end."""
    m.rod(8, -8, 24, 1.8, slat)
    m.rod(8, -7, -3, 2.4, cream)
    m.ring(8, 20, 1.8, 0.5, 0.6, brass, plane='xy')
    m.cone(8, 24, 31, 2.6, 0.4, dustm, steps=5)
    m.box(7.4, 20, 7.4, 8.6, 24, 8.6, brass)
    m.box(7.6, 25, 7.6, 8.4, 30, 8.4, lampm, glow=True)


@model('underbed_marble_sock', grip=(8, 0), motion='hammer')
def marble_sock(m):
    """A long sock hung from the fist with a single marble in the toe: the soft part is the handle and the hard part is what the sock is for."""
    haft(m, -8, 14, 1.9, clothm, cream, [(-6, -3), (-1, 2), (6, 9)], cap=cream)
    m.cone(8, 14, 20, 2.4, 3.6, clothm, steps=3, facets=10)
    m.cone(8, 17, 27, 4.8, 4.8, glassm, steps=4, facets=14)
    m.cone(8, 19, 25, 2.6, 2.6, bulb, steps=2, facets=10)
    m.rod(8, 14, 16, 3.4, cream)


@model('underbed_dead_torch', grip=(8, -13.3), motion='staff')
def dead_torch(m):
    """A torch with no batteries in it: a ribbed grip, a long barrel and a reflector cup round a bulb that is not lit and has been for a very long time."""
    haft(m, -10, 8, 1.7, darkiron, ironm, [(-9, -5)], bands=(-2, 2, 6), band=brass, cap=darkiron)
    m.cone(8, 8, 12, 2.0, 2.2, ironm, steps=2, facets=10)
    m.cone(8, 12, 20, 2.2, 4.8, ironm, steps=4, facets=12)
    m.cone(8, 13, 20.4, 1.8, 4.2, paintm, steps=4, facets=12)
    m.cone(8, 17, 21, 1.5, 1.5, bulb, steps=1, facets=8, glow=True)
    m.box(7.6, 21, 7.6, 8.4, 30, 8.4, lampm, glow=True)
    m.crystal(8, 24, 31, 1.2, lampm, tip=0.2, facets=6)


pickaxe('underbed_spoon_pick', 'steel', 'wood_dark_oak', brass, accent=cream, length=22, style='curved')
toolaxe('underbed_skirting_axe', 'steel', 'wood_dark_oak', paintm, accent=dustm, length=21, style='broad')
shovel('underbed_dustpan', ironm, 'wood_dark_oak', darkiron, length=24, style='scoop')
hoe('underbed_lint_rake', 'steel', 'wood_dark_oak', dustm, length=24, style='hoe')
fishing_rod('underbed_thread_rod', 'wood_bamboo', cream, brass, accent=clothm, length=36, style='plain')

charm('underbed_dust_mote', dustm, ironm, accent=cream, style='disc')
charm('underbed_blown_bulb', bulb, ironm, accent=brass, style='tag')
charm('underbed_marble_charm', glassm, brass, accent=paintm, style='disc')
charm('underbed_pair_charm', clothm, cream, accent=brass, style='knot')
charm('underbed_button_charm', cream, brass, accent=darkiron, style='tag')
charm('underbed_coin_charm', brass, darkiron, accent=cream, style='disc')


@model('underbed_plug', kind='block')
def plug(m):
    m.box(4, 3, 7, 12, 11, 9, paintm)
    m.box(5, 11, 7.2, 11, 13, 8.8, paintm)
    m.box(6, 13, 7.4, 7, 16, 8.6, brass)
    m.box(9, 13, 7.4, 10, 16, 8.6, brass)
    m.box(7.4, 0, 7.4, 8.6, 3, 8.6, darkiron)
    m.box(6, 5, 6.8, 10, 9, 7.2, lampm, glow=True)


@model('underbed_sock_helmet', kind='worn', gui=ICON_VIEW)
def sock_helmet(m):
    """A sock pulled down over the whole head, its foot flopped over to one side and its toe hanging, with two button eyes sewn on and a stitched mouth."""
    m.box(3.6, 2.6, 3.6, 12.4, 11, 12.4, clothm)
    for y in (4.6, 7.6, 10):
        m.box(3.4, y, 3.4, 12.6, y + 1.1, 12.6, cream)
    m.box(4.4, 10.6, 4.4, 11.6, 13.2, 11.6, clothm)
    m.box(9.6, 12.4, 5.4, 15.2, 14.4, 10.6, clothm)
    m.box(13.4, 6, 5.8, 16.0, 14.4, 10.2, clothm)
    m.box(13.2, 8.4, 5.6, 16.2, 9.6, 10.4, cream)
    m.box(13.0, 3.6, 5.6, 16.4, 6.2, 10.4, cream)
    for x in (5.2, 9.2):
        m.box(x, 6.6, 3.0, x + 2.0, 8.6, 3.6, brass)
        m.box(x + 0.6, 7.2, 2.8, x + 1.4, 7.9, 3.7, darkiron)
    m.box(5.4, 4.2, 3.2, 10.6, 4.7, 3.6, darkiron)


@model('underbed_sock_chestplate', kind='worn', gui=ICON_VIEW)
def sock_chestplate(m):
    """A coat of quilted dust with stitched squares and a hem that has come apart into rags, and a bedspring wound round each forearm."""
    m.box(4, 2.6, 5.2, 12, 13, 10.8, quiltm)
    for y in (5.4, 8.2, 11):
        m.box(3.8, y, 5.0, 12.2, y + 0.45, 11.0, darkiron)
    for x in (6.6, 9.4):
        m.box(x, 2.6, 5.0, x + 0.45, 13, 11.0, darkiron)
    for i, x in enumerate((4.2, 6.0, 7.6, 9.2, 10.8)):
        m.box(x, 0.6 + (i % 2) * 0.6, 5.4, x + 1.2, 2.6, 10.6, dustm)
    m.box(4, 12.6, 5.0, 12, 14.0, 11.0, quiltm)
    for x0 in (0.4, 12.2):
        m.box(x0, 5.4, 5.6, x0 + 3.4, 12.6, 10.4, quiltm)
        for i in range(5):
            m.cone(x0 + 1.7, 2.8 + i * 1.7, 3.6 + i * 1.7, 2.6, 2.6, ironm, steps=1, facets=10)
        m.cone(x0 + 1.7, 2.4, 11.4, 1.0, 1.0, darkiron, steps=2, facets=6)


icons('underbed_sock', pieces=('leggings', 'boots'), main=quiltm, trim=dustm, dark=darkiron, accent=cream, lit=lampm, legs='wraps', boots='boots')


def quilted(part, face, y0=0):
    """Stitched squares of padded cloth, a row of stitches every fourth line and a puff in the middle of each square."""
    w, h = part.size(face)
    for y in range(y0, h):
        for x in range(w):
            ch = 'q'
            if x % 4 == 3 or (y - y0) % 4 == 3:
                ch = 'R'
            elif x % 4 == 1 and (y - y0) % 4 == 1:
                ch = 'Q'
            elif (x * 3 + y) % 7 == 0:
                ch = 'r'
            part.put(face, x, y, ch)


def rag(part, face, bottom, seed):
    """The hem comes apart: some of the last two rows are not there."""
    w, h = part.size(face)
    for x in range(w):
        n = (x * 5 + seed) % 7
        if n < 3:
            part.put(face, x, bottom, None)
        if n == 0 and bottom > 0:
            part.put(face, x, bottom - 1, None)


@armor('underbed_sock')
def underbed_sock(s):
    """A sock pulled over the head with a droop to one side and two button eyes, a coat of quilted dust that comes apart at the hem, and a bedspring coiled round each forearm,
    over trousers of the same quilt and boots of skirting board painted white along the top."""
    s.ramp('sock', ['C6D8D2', '8AAAA8', '5A7E82', '34545A'], 'KkLl')
    s.ramp('cream', ['FAF4E2', 'DCD0B4', 'AC9E80'], 'MmN')
    s.ramp('quilt', ['DCD0B8', 'B6A98E', '8A7E68', '5E5646'], 'QqRr')
    s.ramp('iron', ['EEF2F4', 'B0B8C0', '7C848E', '4A5058'], 'IiJj')
    s.ramp('wood', ['A87A4C', '7E5832', '58391E'], 'WwX')
    s.dot('Y', 0xE8C060)
    s.dot('B', 0x1C1410)

    h = s.head
    h.shade('sock')
    for face in 'frlb':
        for y in (2, 5):
            h.hline(face, y, 0, 8, 'm')
    h.dots('f', 'Y', (1, 3), (2, 3), (1, 4), (2, 4), (5, 3), (6, 3), (5, 4), (6, 4))
    h.dots('f', 'B', (1, 3), (6, 4), (2, 6), (3, 7), (4, 7), (5, 6))
    h.map('t', ['KkKkKkKk', 'kKkKkKkK', 'KkMMMMkK', 'kKMmmMKk', 'KkMmmMkK', 'kKMMMMKk', 'KkKkKkKk', 'kKkKkKkK'])
    s.hat.map('r', ['..LkkL..', '..KkkK..', '..mmmm..', '..KkkK..', '..LkkL..', '..MmmM..', '...MM...', '........'])
    s.hat.map('t', ['........', '....LkKk', '...kKLkK', '...KkkLk', '...LkKkk', '....kKLk', '........', '........'])
    s.hat.map('b', ['......Lk', '......Kk', '......mm', '......Kk', '......Ll', '........', '........', '........'])

    b = s.body
    for face in 'fb':
        quilted(b, face)
        rag(b, face, 11, 1 if face == 'f' else 4)
    for face in 'rl':
        quilted(b, face)
        rag(b, face, 11, 2)
    b.rect('t', 0, 0, 8, 4, 'q')
    b.dots('f', 'Y', (3, 1), (4, 1))
    a = s.arm
    for face in 'frbl':
        quilted(a, face)
        for y in range(4, 12):
            for x in range(4):
                a.put(face, x, y, 'IiJj'[(x + y) % 4])
        a.put(face, 0 if face in 'fl' else 3, 8, 'i')
    a.rect('t', 0, 0, 4, 4, 'q')
    w = s.waist
    for face in 'fb':
        quilted(w, face)
        rag(w, face, 11, 3)
    for face in 'rl':
        quilted(w, face)
        rag(w, face, 11, 5)
    g = s.leg
    for face in 'frbl':
        quilted(g, face)
        rag(g, face, 11, 6)
    f = s.foot
    for face in 'frbl':
        for y in range(12):
            for x in range(4):
                f.put(face, x, y, 'M' if y == 6 else 'm' if y == 7 else 'wWwX'[(x + y // 2) % 4])
        f.put(face, 1, 9, 'X')
    f.map('u', ['XXXX', 'XwwX', 'XwwX', 'XXXX'])


# Who is still out there.

@humanoid('underbed_bunny')
def bunny(s):
    """A dust bunny: a grey lump of fluff with no front and two black specks that look as if they ought to be eyes."""
    s.ramp('fluff', ['ECE8DE', 'C8C2B4', '9E988A', '6E695E'], 'FfgG')
    s.cover('fluff')
    for part in (s.body, s.arm, s.leg):
        part.shade('fluff')
    s.body.rect('f', 2, 3, 6, 7, 'F').rect('f', 1, 8, 4, 10, 'g')
    s.head.shade('fluff')
    s.head.rect('f', 1, 3, 3, 5, 'G').rect('f', 5, 3, 7, 5, 'G')
    k = s.kit
    k.at(0, 1.5, 0, 11, 8, 10, 'C8C2B4')
    k.at(-4.6, 4.8, 1, 4.2, 3.4, 4.2, 'ECE8DE')
    k.at(4.6, 5.2, -1, 3.6, 3.0, 3.6, '9E988A')
    k.at(1, 7.2, 0, 3.0, 2.4, 3.0, 'ECE8DE')


@humanoid('underbed_stray')
def stray(s):
    """An odd sock that has gone off to find the other one: teal with cream stripes, a button for an eye and a toe flopping over the side of its head."""
    s.ramp('sock', ['C6D8D2', '8AAAA8', '5A7E82', '34545A'], 'KkLl')
    s.ramp('cream', ['FAF4E2', 'DCD0B4', 'AC9E80'], 'MmN')
    s.cover('sock')
    for y in (2, 6, 10):
        s.body.rect('f', 0, y, 8, y + 1, 'M')
        s.body.rect('b', 0, y, 8, y + 1, 'M')
    s.arm.shade('sock', tone=1)
    s.leg.shade('sock', tone=2)
    s.leg.rect('f', 0, 9, 4, 12, 'M').rect('b', 0, 9, 4, 12, 'M')
    s.head.shade('sock')
    s.head.rect('f', 1, 3, 3, 5, 'M').rect('f', 5, 3, 7, 4, 'L').hline('f', 6, 2, 6, 'l')
    k = s.kit
    k.at(4.2, 5.4, 0, 3.6, 5.0, 3.6, '5A7E82', rot=('z', -20))
    k.at(6.0, 2.2, 0, 3.8, 1.6, 3.8, 'E8DEC4', rot=('z', -20))
    k.at(-1.6, 0.6, 4.1, 1.8, 1.8, 0.6, 'C8A058')


@humanoid('underbed_tidier')
def tidier(s):
    """The one who stayed to put things away: a grey boiler suit, a shoebox pulled down over the head with a paper label on the front and a roll of tape on the belt."""
    s.ramp('suit', ['B4B8BC', '8C9094', '666A70', '444850'], 'SsTt')
    s.ramp('paper', ['FAF6EA', 'D8D2BE', 'A89E86'], 'PpO')
    s.cover('suit')
    s.body.rect('f', 3, 8, 5, 10, 'P').rect('f', 1, 9, 7, 10, 'T')
    s.arm.shade('suit', tone=1)
    s.leg.shade('suit', tone=2)
    s.head.shade('suit')
    k = s.kit
    k.at(0, 0.4, 0, 9.8, 9.4, 9.8, 'B08A5A')
    k.at(0, 4.8, 0, 10.4, 0.8, 10.4, '8E6A40')
    k.at(0, -0.6, 5.0, 5.4, 3.2, 0.5, 'F4F0E0')
    k.at(0, 0.8, 5.0, 3.6, 0.5, 0.5, '2A2218')
    k.at(0, 1.2, 4.9, 6.6, 0.6, 0.4, '1A1410')


# The places are drawn in places_underbed.py.

import places_underbed  # noqa: E402

places_underbed.draw(c)
