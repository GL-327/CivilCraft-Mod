"""Copy E7, Idle: one walking machine from D-7, engine running, cab empty. The works of one great digging machine laid out as the land. Belts for rivers, spoil for hills,
pits with bucket chains climbing out of them and rows of engines with every lamp on. Safety yellow, deck plate grey, belt black and one warm vinyl seat."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e7')
c.world(sky=0xC9B98E, fog=0xD6C69C, clouds=0xB8AA86, cloud_height=230, fog_end=320, sun_at=35, daylight=0.9, stars=0.0, sunlight=0xFFE2A0, light=0x403828,
        music='minecraft:music.game', particle='ash', chance=0.003)
c.biome('belt_yard', grass=0x8A7A52, water=0x6A7A7A, sky=0xCDBE92, fog=0xD8C8A0, particle='ash', chance=0.003, temp=0.8)
c.biome('spoil_hills', grass=0x7E6A44, water=0x6A6A5A, sky=0xC4B488, fog=0xD0BE94, particle='white_ash', chance=0.003, temp=0.7)
c.biome('dig_pits', grass=0x6E5C3A, water=0x5A5A52, sky=0xBCAC80, fog=0xC8B88C, fog_end=230, particle='smoke', chance=0.004, temp=0.9)
c.biome('engine_rows', grass=0x8E8458, water=0x687070, sky=0xCFC094, fog=0xDACAA2, particle='ash', chance=0.004, temp=0.8)

c.ground('idle_spoil', 'speckle', 0x8A6A3E, accent=0x5E4528, second=0xA88A58)
c.ground('idle_plate', 'plate', 0x7A7E80, accent=0x4C5052, second=0x9CA0A2)
c.ground('idle_belt', 'ribs', 0x2C2C30, accent=0x56565C, second=0x18181A)
c.ground('idle_seat', 'crackle', 0x8A3A2A, accent=0x5A2218, second=0xB0553C)
c.ore('idle_steel', 0xB4C0C8, 'bar', 'block', 'ingot', host='idle_plate')
c.ore('idle_grease', 0x24201A, 'clump', 'lump', 'cube', host='idle_plate')
c.ore('idle_bucket', 0xD6DEE2, 'hook', 'curl', 'plate', host='idle_spoil')
c.ore('idle_brass', 0xE2B444, 'ring', 'beads', 'coil', host='idle_belt')
c.icon('idle_handle', 0xC9A227, ['.........hkk', '........hkkkk', '.........kkk', '........12', '.......12', '......12', '.....12', '....12', '...12', '..2222222222', '.211111111113', '.233333333334'],
       k=0xB02020, h=0xE8604C)
c.food('idle_shift_sandwich', 'loaf', 0xD8B878, a=0xE8D8A0, b=0x8A5A3A, c=0x5C8A3C)
c.food('idle_flask_tea', 'kettle', 0x9AA4AA, a=0xE8E8E8, b=0x6A7278, c=0xC9A227)

steel = c.mat('ce07_steel', 'metal', 0xA9B4BC)
yellow = c.mat('ce07_yellow', 'enamel', 0xC9A227)
dark = c.mat('ce07_dark', 'satin', 0x2C2C30)
rust = c.mat('ce07_rust', 'metal', 0x9A5A32)
vinyl = c.mat('ce07_vinyl', 'leather', 0x7A3328)
brass = c.mat('ce07_brass', 'metal', 0xD6A838)
lamp = c.mat('ce07_lamp', 'energy', 0xFFC060)
vest = c.mat('ce07_vest', 'cloth', 0xE8A020)


@model('idle_dipper_tooth', grip=(8, 1))
def dipper_tooth(m):
    """One tooth off a digging bucket: a short wrapped grip, a yellow socket collar bolted on and a thick wedge of steel that is widest at the shoulders and has worn to a point."""
    haft(m, -6, 5, 1.8, 'wood_dark_oak', vest, [(-5.5, -0.5)], cap=steel)
    m.box(4.6, 5, 6.2, 11.4, 8.4, 9.8, yellow)
    m.box(3.4, 8.4, 6.4, 12.6, 10.6, 9.6, steel)
    m.blade(10.6, 31, 4.6, 0.3, 2.8, steel, steps=9)
    m.box(7.2, 12, 5.8, 8.8, 20, 6.2, dark)
    for y in (6.2, 9.6):
        for x in (5.4, 10.6):
            m.box(x - 0.5, y - 0.5, 5.9, x + 0.5, y + 0.5, 6.3, dark)
    m.box(6.2, 21, 6.5, 7.2, 23, 9.5, rust)


@model('idle_feeler_gauge', grip=(8, 1), motion='dagger')
def feeler_gauge(m):
    """A fan of thin steel leaves on one rivet, each a different length, with a ring to hang it on."""
    m.rod(8, -4, 4, 1.6, yellow)
    m.box(6.8, 3.4, 6.4, 9.2, 5.4, 9.6, brass)
    for i, (length, angle) in enumerate(((13, -34), (16, -20), (19, -7), (17, 7), (14, 21), (11, 35))):
        m.rbox(8 + math.sin(math.radians(angle)) * length / 2, 5 + math.cos(math.radians(angle)) * length / 2, 8, 1.1, length, 0.5 + 0.1 * (i % 2), steel, axis='z', angle=-angle)
    m.ring(8, -6.6, 1.9, 0.8, 1.2, brass, segs=10)


@model('idle_boom_pole', grip=(8, 6), motion='polearm')
def boom_pole(m):
    """The arm of a machine: two long rails with ties between them, a block for a counterweight at the butt and a hook where the bucket hung."""
    m.box(6.2, -9, 6.2, 9.8, -4.6, 9.8, rust)
    m.box(6.8, -4.6, 6.2, 7.6, 25, 7.0, yellow)
    m.box(8.4, -4.6, 9.0, 9.2, 25, 9.8, yellow)
    for y in range(-3, 25, 5):
        m.box(6.8, y, 6.8, 9.2, y + 0.9, 9.4, steel)
    m.box(7.2, 1, 7.2, 8.8, 5, 8.8, dark)
    m.rod(8, 25, 29.5, 1.8, steel)
    m.arc(11, 27.6, 3.6, 120, 330, 1.0, 1.5, steel, plane='xy')
    m.box(6.4, 24.2, 6.6, 9.6, 25.2, 9.4, brass)


@model('idle_slewing_spanner', grip=(8, 0), motion='axe')
def slewing_spanner(m):
    """The big open-ended spanner for the ring a cab turns on: a long yellow handle with a hole to hang it by and a fat head with the jaws open on the cutting side."""
    haft(m, -8, 16, 2.0, yellow, steel, [(-7, -3)], bands=(8, 12), band=dark, cap=steel)
    m.ring(8, -6.6, 1.2, 0.8, 1.6, dark, segs=8)
    m.box(5.6, 15, 6.6, 10.4, 19, 9.4, steel)
    m.arc(5, 23, 5.2, 40, 320, 2.6, 2.4, steel, plane='xy')
    m.box(2.2, 20, 6.8, 4.6, 21.4, 9.2, dark)
    m.box(9.4, 21, 6.8, 11.4, 25, 9.2, steel)
    m.box(9.4, 17, 6.8, 11.4, 19, 9.2, steel)


@model('idle_tannoy', grip=(8, 0), motion='staff')
def tannoy(m):
    """A pole with a horn speaker bolted on at the top: a cone that opens the way it is aimed, a grille across the mouth, a tin ear on top and a short aerial."""
    haft(m, -10, 18, 1.6, yellow, vest, [(-9, -5)], bands=(10, 14), band=dark, cap=steel)
    m.box(5.8, 18, 6, 10.2, 21, 10, dark)
    m.cone(8, 21, 31, 1.6, 5.4, steel, steps=6, facets=8)
    m.cone(8, 28.6, 31.2, 5.0, 5.2, dark, steps=1, facets=8)
    m.box(7.2, 29.2, 7.6, 8.8, 30.8, 8.4, lamp, glow=True)
    m.rod(11.4, 21, 31, 0.6, brass)
    m.box(10.8, 30, 7.7, 12, 31, 8.3, brass)


pickaxe('idle_face_pick', 'steel', 'wood_dark_oak', yellow, accent=dark, length=22, style='straight')
toolaxe('idle_clearing_axe', 'steel', 'wood_dark_oak', yellow, accent=dark, length=21, style='broad')
shovel('idle_spoil_spade', steel, 'wood_dark_oak', yellow, length=24, style='scoop')
hoe('idle_grading_hoe', 'steel', 'wood_dark_oak', yellow, length=24, style='hoe')
fishing_rod('idle_cable_rod', 'wood_bamboo', dark, yellow, accent=brass, length=36, style='reel')


@model('idle_time_sheet', kind='block')
def time_sheet(m):
    m.box(3, 1, 7.4, 13, 14, 8.6, 'quartz_block_side')
    m.box(4.2, 11, 7.2, 11.8, 12.4, 7.5, dark)
    for y in (9, 7, 5, 3):
        m.box(4.2, y, 7.2, 10.4 + (y % 3) * 0.5, y + 0.5, 7.5, dark)
    m.box(5.6, 13.4, 7.0, 10.4, 15.4, 8.4, steel)
    m.box(8, 1.6, 7.2, 11.6, 3, 7.6, vinyl)


@model('idle_hivis_vest', kind='block')
def hivis_vest(m):
    m.box(3.6, 2, 6.4, 12.4, 13.6, 9.6, vest)
    m.box(6.6, 2, 6.2, 9.4, 13.6, 9.8, dark)
    m.box(3.6, 5, 6.2, 12.4, 6.6, 9.8, steel)
    m.box(3.6, 9, 6.2, 12.4, 10.6, 9.8, steel)
    m.box(3.6, 13.6, 6.4, 6.2, 15.4, 9.6, vest)
    m.box(9.8, 13.6, 6.4, 12.4, 15.4, 9.6, vest)


@model('idle_shift_card', kind='block')
def shift_card(m):
    m.box(3.5, 1, 7.4, 12.5, 14, 8.6, 'white_concrete')
    m.box(3.5, 10.6, 7.2, 12.5, 14, 8.8, yellow)
    m.box(5, 5, 7.1, 11, 6.2, 7.4, dark)
    m.box(5, 7.4, 7.1, 9, 8.6, 7.4, dark)
    m.box(5, 2.4, 7.1, 8, 3.4, 7.4, dark)
    m.box(9.6, 2.2, 7.0, 11.6, 4.2, 7.3, vinyl)


@model('idle_cab_helmet', kind='worn', gui=ICON_VIEW)
def cab_helmet(m):
    """A cab roof worn as a helmet: a yellow roof with a lamp bar on it, a deep windscreen band for the visor and a rubber seal round the rim."""
    m.box(0.6, 2.6, 0.6, 15.4, 4.4, 15.4, dark)
    m.box(1.0, 4.4, 1.0, 15.0, 12.6, 15.0, yellow)
    m.box(0.8, 5.4, 0.2, 15.2, 9.6, 1.2, 'glass')
    m.box(2.4, 12.6, 2.4, 13.6, 13.8, 13.6, yellow)
    m.box(4, 13.8, 5, 12, 15.4, 11, lamp, glow=True)
    m.box(3.6, 13.8, 4.6, 4.4, 15.8, 11.4, dark)
    m.box(11.6, 13.8, 4.6, 12.4, 15.8, 11.4, dark)
    m.box(1.0, 10.6, 0.4, 15.0, 11.4, 1.0, 'yellow_concrete')


@model('idle_cab_chestplate', kind='worn', gui=ICON_VIEW)
def cab_chestplate(m):
    """The front of a cab round the chest: a windscreen with a wiper across it, a dash with two lamps under it and a lever standing out of each shoulder."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, yellow)
    m.box(4.6, 6.6, 4.9, 11.4, 12.2, 5.5, 'glass')
    m.box(5, 7, 4.7, 11, 7.5, 5.0, dark)
    m.box(4, 3.2, 4.8, 12, 6.2, 5.6, dark)
    m.box(5, 4, 4.6, 7, 5.2, 5.0, lamp, glow=True)
    m.box(9, 4, 4.6, 11, 5.2, 5.0, 'red_concrete')
    for x0, x1 in ((0.4, 4.4), (11.6, 15.6)):
        m.box(x0, 10.6, 4.8, x1, 12.2, 11.2, steel)
    for x in (2.2, 13.8):
        m.rod(x, 12, 17, 0.8, steel)
        m.box(x - 1.0, 17, 7, x + 1.0, 18.6, 9, 'red_concrete')
    m.box(4, 2.6, 5.2, 12, 3.4, 10.8, 'yellow_concrete')


icons('idle_cab', pieces=('leggings', 'boots'), main=yellow, trim=steel, dark=dark, accent=vest, lit=lamp, legs='full', boots='tall')


def grid(w, h, base='Y', edge=True):
    g = [[base] * w for _ in range(h)]
    if edge:
        for y in range(h):
            g[y][0], g[y][w - 1] = 'W', 'w'
        for x in range(w):
            g[0][x] = 'W'
            g[h - 1][x] = 'U' if x else 'w'
    return g


def paint(g, x0, y0, x1, y1, ch):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g[y][x] = ch
    return g


def rows(g):
    return [''.join(r) for r in g]


def stripes(g, y, w=None):
    for x in range(len(g[0])):
        g[y][x] = 'K' if x % 2 == 0 else 'Y'
    return g


@armor('idle_cab')
def idle_cab(s):
    """A driver's cab built round the body. A cab roof with a lamp bar for a helmet and a windscreen for a visor, the front of the cab for a chest, a lever out of each shoulder
    and a tall quilted seat back standing up behind the head."""
    s.ramp('yel', ['F4D878', 'C9A227', '8E7218', '5A4610'], 'WYwU')
    s.ramp('steel', ['C8D0D6', '8E989E', '5E686E', '363E44'], 'SsTt')
    s.ramp('vinyl', ['B8553E', '8A3A2A', '5A2218', '3A1610'], 'VvXx')
    s.ramp('glass', ['A8D4E4', '6A98AC', '3E6478'], 'GgH')
    s.ramp('dark', ['3A3A40', '24242A', '141418'], 'KkJ')
    s.dot('L', 0xFFD060)
    s.dot('R', 0xC02A20)

    h = s.head
    h.shade('yel')
    f = grid(8, 8)
    paint(f, 0, 3, 7, 5, 'G')
    paint(f, 0, 3, 0, 5, 'K')
    paint(f, 7, 3, 7, 5, 'K')
    f[4][2], f[4][5], f[5][3], f[5][4] = 'g', 'g', 'H', 'H'
    f[6][3], f[6][4] = 'K', 'K'
    h.map('f', rows(f))
    r = grid(8, 8)
    paint(r, 2, 3, 5, 3, 'S')
    r[3][3], r[3][4] = 'T', 'T'
    h.map('r', rows(r))
    h.copy('r', 'l', flip=True)
    b = grid(8, 8)
    for y in (2, 4):
        paint(b, 1, y, 6, y, 'K')
    h.map('b', rows(b))
    t = grid(8, 8)
    paint(t, 3, 3, 4, 4, 'S')
    h.map('t', rows(t))
    s.hat.map('t', ['........', '........', '..LLLL..', '.LLRRLL.', '.LLRRLL.', '..LLLL..', '........', '........'])
    s.hat.map('f', ['........', '..KKKK..', '..LLLL..', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['........', '..KKKK..', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['........', '..KKKK..', '........', '........', '........', '........', '........', '........'])

    body = s.body
    body.shade('yel')
    f = grid(8, 12)
    paint(f, 1, 1, 6, 4, 'G')
    paint(f, 1, 1, 6, 1, 'K')
    f[2][2], f[3][3], f[4][4] = 'g', 'g', 'g'
    for x in range(1, 7):
        f[2][x] = 'S' if x in (1, 6) else f[2][x]
    paint(f, 1, 5, 6, 5, 'K')
    f[6][2], f[6][5] = 'L', 'R'
    paint(f, 1, 6, 6, 6, 'K')
    f[6][2], f[6][3], f[6][5] = 'L', 'S', 'R'
    stripes(f, 9)
    body.map('f', rows(f))
    b = grid(8, 12)
    for y in (2, 5):
        paint(b, 1, y, 6, y, 'w')
    b[3][1], b[3][6], b[6][1], b[6][6] = 'S', 'S', 'S', 'S'
    stripes(b, 9)
    body.map('b', rows(b))
    for face in 'rl':
        r = grid(4, 12)
        r[3][1], r[7][2] = 'S', 'S'
        stripes(r, 9)
        body.map(face, rows(r))
    body.map('t', rows(grid(8, 4)))
    a = s.arm
    a.shade('yel')
    for face in 'frbl':
        r = grid(4, 12)
        paint(r, 0, 0, 3, 2, 'S')
        r[2] = list('TtTt')
        stripes(r, 5)
        r[8][1] = 'S'
        paint(r, 0, 10, 3, 10, 'K')
        a.map(face, rows(r))
    a.map('t', ['SssT', 'SRRT', 'SRRT', 'TtTt'])
    w = s.waist
    w.shade('yel')
    f = grid(8, 6)
    stripes(f, 0)
    f[2][2], f[2][5] = 'S', 'S'
    for face in 'fb':
        w.map(face, rows(f), y=6)
    for face in 'rl':
        r = grid(4, 6)
        stripes(r, 0)
        w.map(face, rows(r), y=6)
    g = s.leg
    g.shade('yel')
    for face in 'frbl':
        r = grid(4, 12)
        r[2][1] = 'S'
        stripes(r, 6)
        paint(r, 0, 10, 3, 11, 'S')
        r[11] = list('TtTt')
        g.map(face, rows(r))
    ft = s.foot
    ft.shade('steel')
    for face in 'frbl':
        r = grid(4, 6, base='K', edge=False)
        paint(r, 0, 0, 3, 1, 'Y')
        paint(r, 0, 5, 3, 5, 'T')
        ft.map(face, rows(r), y=6)
    ft.map('u', ['KkkK', 'kKKk', 'kKKk', 'KkkK'])

    seat = [''.join('#' if (y >= 5 or 2 <= x <= 7) else '.' for x in range(10)) for y in range(20)]
    copykit.armor_tool.WING_SHAPES['seat'] = seat
    wings(s, 'vinyl', 'seat', lining='yel', edge='dark')
    k = s.wing
    for x in range(10):
        for y in range(20):
            if seat[y][x] == '#' and y >= 3 and (x % 3 == 1 or y % 4 == 1) and 0 < x < 9:
                k.put('b', x, y, 'v' if (x + y) % 2 else 'X')
    for y in (0, 1):
        for x in range(2, 8):
            if seat[y][x] == '#':
                k.put('b', x, y, 'V')


# Who is still out there.

@humanoid('idle_jacket')
def jacket(s):
    """A hi-vis jacket with nobody in it: orange with two silver bands round the body, the sleeves hanging empty, dark work trousers under it and a hard hat on a blank dark face."""
    s.ramp('hi', ['FFB040', 'F08A20', 'B8561A', '7A3410'], 'AaBb')
    s.ramp('refl', ['F4F4F4', 'C8CCD0', '90949A'], 'RrQ')
    s.ramp('void', ['2A2A30', '1A1A20', '0C0C10'], 'DdE')
    s.ramp('denim', ['4A5668', '38424F', '262E38'], 'NnM')
    s.cover('hi')
    s.body.rect('f', 0, 5, 8, 6, 'R').rect('b', 0, 5, 8, 6, 'R').rect('f', 0, 9, 8, 10, 'R').rect('b', 0, 9, 8, 10, 'R')
    s.body.rect('f', 4, 0, 5, 12, 'b')
    s.arm.shade('hi', tone=1)
    s.arm.rect('f', 0, 5, 4, 6, 'R').rect('b', 0, 5, 4, 6, 'R')
    s.arm.rect('f', 0, 10, 4, 12, 'D')
    s.leg.shade('denim', tone=1)
    s.head.shade('void')
    k = s.kit
    k.at(0, 4.9, 0, 8.8, 2.2, 8.8, 'E0B020')
    k.at(0, 4.2, 0, 10.4, 0.7, 10.4, 'E0B020')
    k.at(0, 6.2, 0, 1.6, 0.8, 5, 'C09818')


@humanoid('idle_bucket')
def bucket(s):
    """A loose digging bucket that got up on its own legs: a body of rust plate, a bucket for a head with a rim of teeth along the mouth and a chain trailing off the back."""
    s.ramp('rust', ['C8743C', '9A5A32', '6A3C20', '3E2212'], 'RrQq')
    s.ramp('steel', ['D8DEE2', '9CA6AC', '6A747A'], 'SsT')
    s.ramp('dark', ['3A3A40', '24242A', '141418'], 'KkJ')
    s.cover('rust')
    s.body.rect('f', 1, 2, 7, 3, 'q').rect('f', 1, 8, 7, 9, 'q').vline('f', 4, 0, 12, 'q')
    s.arm.shade('rust', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'S')
    s.leg.shade('rust', tone=2)
    s.leg.rect('f', 0, 10, 4, 12, 'K')
    s.head.shade('rust')
    s.head.rect('f', 1, 3, 7, 6, 'K').rect('f', 2, 4, 3, 5, 'S').rect('f', 5, 4, 6, 5, 'S')
    k = s.kit
    k.at(0, 4.8, 0, 10, 1.2, 10, '9A5A32')
    for x in (-4, -2, 0, 2, 4):
        k.at(x, 6.3, 3.6, 1.4, 2.6, 1.0, 'D8DEE2')
    k.at(0, 0, -5.2, 1.0, 1.0, 6.0, '6A747A')
    k.at(0, -2.6, -8, 1.4, 1.4, 1.4, '9CA6AC')


@humanoid('idle_foreman')
def foreman(s):
    """The one who counts heads: a white hard hat, a yellow vest over a grey work shirt, a pale blank face and a clipboard held out in front."""
    s.ramp('vest', ['F4D040', 'D8B020', '9A7C10', '6A5008'], 'VvXx')
    s.ramp('skin', ['D8C4B0', 'B8A48E', '8C7C68'], 'HhJ')
    s.ramp('shirt', ['A8ACAE', '7E8284', '5A5E60'], 'CcZ')
    s.ramp('refl', ['F4F4F4', 'C8CCD0', '90949A'], 'RrQ')
    s.cover('shirt')
    s.body.rect('f', 1, 1, 7, 12, 'V').rect('f', 3, 1, 5, 12, 'c').rect('f', 1, 6, 7, 7, 'R')
    s.arm.shade('shirt', tone=1)
    s.leg.shade('shirt', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 5.0, 0, 9.4, 2.4, 9.4, 'F2F2EC')
    k.at(0, 4.2, 0, 12, 0.7, 12, 'F2F2EC')
    k.at(-5.8, 0, 3.6, 0.6, 5.4, 4.2, 'B89868')
    k.at(-5.4, 0.2, 3.6, 0.3, 4.4, 3.4, 'F4F4F0')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_idle  # noqa: E402

places_idle.draw(c)
