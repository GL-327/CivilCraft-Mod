"""Copy A10, Please Hold: a phone left on hold. Cream plastic, floor-tape yellow and the black of a coiled cord, under a stopped pale sky."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a10')
c.world(sky=0xD9D3B8, fog=0xE6E0C8, clouds=0xF4F0DE, cloud_height=300, fog_end=300, sun_at=35, daylight=0.9, stars=0.0, sunlight=0xFFF4D6, light=0x3E3A32,
        music='minecraft:music.creative', particle='white_ash', chance=0.002)
c.biome('eight_bars', grass=0xCFC8B0, water=0x9AA8A0, sky=0xDCD6BC, fog=0xE8E2CC, particle='white_ash', chance=0.003, temp=0.8)
c.biome('the_queue', grass=0xBDB8A8, water=0x9AA0A0, sky=0xD0CCB8, fog=0xDCD8C4, particle='white_ash', chance=0.004, temp=0.7)
c.biome('hold_music', grass=0xC4C8B0, water=0xA0B0A8, sky=0xD8D8C0, fog=0xE4E4CC, fog_end=200, particle='note', chance=0.006, temp=0.8)
c.biome('curly_cord', grass=0xA8A090, water=0x8C8C88, sky=0xCFC6B0, fog=0xD8D0BC, particle='ash', chance=0.004, temp=0.6)

c.ground('waiting_tile', 'tile', 0xCBC5B2, accent=0xB4AE9C)
c.ground('hold_felt', 'weave', 0x8E98A0, accent=0x7A848C, second=0xA6B0B6)
c.ground('handset_plastic', 'plate', 0xE9E0C8, accent=0xD2C8AC)
c.ground('queue_line', 'lines', 0x6E6C66, accent=0xE0C640)
c.ore('carbon_grain', 0x4A4E52, 'flake', 'beads', 'bead', host='hold_felt')
c.ore('pair_copper', 0xD08A4C, 'wire', 'curl', 'coil', host='waiting_tile')
c.ore('bakelite', 0x8A4A28, 'clump', 'block', 'plate', host='handset_plastic')
c.ore('dial_tone', 0x9CF0C8, 'ring', 'shards', 'disc', host='queue_line')


def _spiral():
    """A coil of cord seen end on: one strand winding out from the middle, lit from the top left."""
    rows = []
    for y in range(16):
        row = ''
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy)
            turn = (r - math.atan2(dy, dx) / (2 * math.pi) * 2.6) % 2.6
            if 0.9 < r < 7.7 and turn < 1.5:
                row += str(max(1, min(4, 2 + int((dx + dy) / 6))))
            else:
                row += '.'
        rows.append(row)
    return rows


c.icon('coiled_cord', 0x3C3834, _spiral())
c.food('machine_biscuit', 'sweet', 0xC8A064, a=0xE8D0A0, b=0x8A6034, c=0x5A4028)
c.food('paper_cup_tea', 'jar', 0xB88848, a=0xF0E8D8, b=0x8A5A28, c=0x3A2A1A)

cream = c.mat('ca10_cream', 'enamel', 0xE8DFC4)
bake = c.mat('ca10_bakelite', 'satin', 0x5A3018)
cord = c.mat('ca10_cord', 'satin', 0x26221E)
brassm = c.mat('ca10_brass', 'metal', 0xC8A058)
tapem = c.mat('ca10_tape', 'enamel', 0xE0C640)
grey = c.mat('ca10_grey', 'enamel', 0x8E98A0)
glow = c.mat('ca10_dial', 'energy', 0x9CF0C8)


@model('dial_blade', grip=(8, 1), motion='greatsword')
def dial_blade(m):
    """A rotary dial for a guard, ten holes round the rim and the finger stop hooked on one side, and the blade standing out of the hub."""
    haft(m, -7, 6, 1.7, bake, brassm, [(-5.5, -4), (0, 1.8)], cap=brassm)
    m.ring(8, 11.5, 5.4, 1.5, 2.2, cream, segs=16)
    m.ring(8, 11.5, 3.2, 0.9, 1.8, brassm, segs=12)
    for i in range(10):
        a = math.radians(45 + i * 29)
        x, y = 8 + math.cos(a) * 4.3, 11.5 + math.sin(a) * 4.3
        m.box(x - 0.55, y - 0.55, 6.9, x + 0.55, y + 0.55, 9.1, cord)
    m.box(7, 10.5, 7, 9, 12.5, 9, brassm)
    m.beam((12.9, 6.6, 8), (14.1, 10.8, 8), 1.0, 1.3, brassm)
    m.blade(17.2, 31, 3.6, 0.8, 0.8, 'steel', steps=7)
    m.box(7.5, 18.4, 7.5, 8.5, 28.6, 8.5, glow, glow=True)


@model('patch_lance', grip=(8, 5), motion='polearm')
def patch_lance(m):
    """A patch cable stood on end: a long wooden shaft with the lead looped round it and a jack plug for the point, collars and all."""
    haft(m, -14, 22, 1.6, 'wood_dark_oak', cord, [(-12, -9.5), (-2, 0.5)], cap=brassm)
    m.ring(11.0, -5, 2.6, 0.8, 0.8, cord, segs=10)
    m.ring(11.0, 5, 2.6, 0.8, 0.8, cord, segs=10)
    m.cone(8, 22, 26.5, 1.9, 1.9, 'steel', steps=1, facets=8)
    m.cone(8, 26.5, 27.7, 1.9, 1.9, cream, steps=1, facets=8)
    m.cone(8, 27.7, 29.0, 1.5, 1.5, brassm, steps=1, facets=8)
    m.cone(8, 29.0, 30.0, 1.9, 1.9, cream, steps=1, facets=8)
    m.cone(8, 30.0, 31.6, 1.4, 0.4, 'steel', steps=3, facets=8)
    m.box(6.4, 18, 7, 9.6, 21, 9, brassm)
    m.box(7.6, 18.6, 6.8, 8.4, 20.4, 7.1, glow, glow=True)


@model('handset_club', grip=(8, 0), motion='hammer')
def handset_club(m):
    """The handset itself, the right way up for hitting with: a bakelite bar with the earpiece cup for a head and the mouthpiece for a heel."""
    haft(m, -8, 15, 2.0, bake, brassm, [(-6, -4.6), (2, 3.2)])
    m.cone(8, 15, 17, 3.0, 5.2, bake, steps=2, facets=10)
    m.cone(8, 17, 22, 5.2, 5.6, bake, steps=3, facets=10)
    m.cone(8, 22, 23, 5.6, 5.0, cream, steps=1, facets=10)
    m.cone(8, 23, 23.8, 4.4, 4.4, cord, steps=1, facets=10)
    for i in range(6):
        a = math.radians(i * 60)
        m.box(8 + math.cos(a) * 2.6 - 0.4, 23.8, 8 + math.sin(a) * 2.6 - 0.4, 8 + math.cos(a) * 2.6 + 0.4, 24.3, 8 + math.sin(a) * 2.6 + 0.4, cream)
    m.box(7.5, 23.8, 7.5, 8.5, 24.4, 8.5, glow, glow=True)
    m.cone(8, -12, -8, 3.0, 4.6, bake, steps=2, facets=10)
    m.cone(8, -13, -12, 3.4, 3.4, cream, steps=1, facets=10)
    m.chain([(10.2, 8), (13, 6), (14.6, 2), (13, -2), (14.6, -6), (13, -10)], cord)


@model('operator_staff', grip=(8, 2), motion='staff')
def operator_staff(m):
    """A switchboard operator's staff: a headset worn by a pole, ear cups and a boom microphone and a lamp on the crown that lights when somebody is on."""
    haft(m, -10, 20, 1.5, 'wood_dark_oak', cord, [(-9, -7), (4, 6)], cap=brassm)
    m.arc(8, 21, 5.4, 0, 180, 1.2, 2.0, grey, segs=12)
    for x in (2.6, 13.4):
        m.box(x - 1.5, 15.8, 6.4, x + 1.5, 21.6, 9.6, brassm)
        m.box(x - 1.8 if x < 8 else x + 0.5, 16.6, 6.8, x - 0.5 if x < 8 else x + 1.8, 20.8, 9.2, cream)
    m.beam((13.4, 16.2, 8), (10.4, 12.4, 8), 0.8, 0.8, cord)
    m.box(8.8, 11, 7.2, 11.2, 13.4, 8.8, cord)
    m.box(7.2, 25.4, 7.2, 8.8, 27.8, 8.8, glow, glow=True)


bow('antenna_bow', 'steel', cream, brassm, accent=cord, glow=glow, length=36, style='recurve', string='white_wool')

pickaxe('payphone_pick', 'steel', bake, brassm, accent=cream, length=22, style='mattock')
toolaxe('cord_axe', 'steel', 'wood_dark_oak', cord, accent=tapem, length=21, style='felling')
shovel('coin_scoop', cream, 'wood_birch', brassm, length=24, style='square')
hoe('cable_reaper', 'steel', 'wood_birch', cord, length=24, style='sickle')
fishing_rod('holdline_rod', 'wood_bamboo', cord, brassm, accent=glow, length=36, style='plain')

charm('hold_wristband', cord, brassm, accent=cream, style='knot')
charm('priority_ticket', cream, tapem, accent=cord, glow=glow, style='tag')


@model('take_a_number', kind='block')
def take_a_number(m):
    """A ticket dispenser the size of a fist, red and tired, with its tongue of tickets out."""
    m.box(4.5, 1, 5.5, 11.5, 9, 10.5, 'enamel_red')
    m.box(4.2, 9, 5.2, 11.8, 10.2, 10.8, cream)
    m.box(5.6, 5.4, 10.4, 10.4, 7.6, 10.6, cord)
    m.box(7.4, 3, 10.5, 8.6, 4, 10.7, glow, glow=True)
    m.box(6, 1, 10.5, 10, 1.5, 14, cream)
    m.box(6.8, 1.5, 12, 9.2, 1.6, 13.4, tapem)


@model('holdline_helmet', kind='worn', gui=ICON_VIEW)
def holdline_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 12.4, 15.2, cream)
    m.box(6.4, 12.4, 0.8, 9.6, 13.6, 15.2, cord)
    m.box(7.2, 13.6, 4, 8.8, 15.4, 12, brassm)
    m.box(2.8, 7.4, 0.5, 13.2, 9.2, 1.0, cord)
    m.box(3.6, 7.8, 0.3, 5.6, 8.8, 0.7, glow, glow=True)
    m.box(10.4, 7.8, 0.3, 12.4, 8.8, 0.7, glow, glow=True)
    for x0, x1 in ((-1.2, 1.4), (14.6, 17.2)):
        m.box(x0, 4.2, 3.2, x1, 11, 12.8, brassm)
        m.box(x0 - 0.2 if x0 < 0 else x0 + 0.1, 5, 4, x1 if x0 < 0 else x1 + 0.2, 10, 12, cream)
    m.beam((0.4, 5.2, 1.2), (5.2, 3.4, 0.2), 0.8, 0.8, cord)
    m.box(4.6, 2.8, 0.1, 6.8, 4.6, 1.5, cord)


@model('holdline_chestplate', kind='worn', gui=ICON_VIEW)
def holdline_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, cream)
    m.box(3.8, 2.4, 5.2, 12.2, 3.9, 10.8, brassm)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, cream)
        m.box(x0 - 0.2, 9.2, 4.6, x1 + 0.2, 10.4, 11.4, brassm)
        m.cone((x0 + x1) / 2, 14, 17, 1.7, 1.0, bake, steps=2, facets=8)
    m.beam((4.2, 12.6, 4.8), (11.8, 4.2, 4.8), 1.3, 0.9, cord)
    m.beam((4.2, 10.6, 4.7), (10.2, 4.0, 4.7), 1.0, 0.9, cord)
    m.ring(8, 7.6, 2.6, 0.8, 0.8, brassm, zc=4.6, segs=12)
    m.box(7.3, 6.9, 4.4, 8.7, 8.3, 4.8, glow, glow=True)


icons('holdline', pieces=('leggings', 'boots'), main=cream, trim=brassm, dark=cord, accent=bake, lit=glow, legs='full', boots='tall')


@armor('holdline')
def holdline(s):
    """Cream plastic and brass: a headset on a helm with a boom across the mouth, a dial worn on the breast, a coiled cord wound once across the
    chest and then let out behind as a long black cape that is lined with the same cream."""
    s.ramp('cream', ['FBF4DC', 'E6DCC0', 'BDB190', '8A805E'], 'CcdD')
    s.ramp('cord', ['6A655E', '46423C', '2A2722', '13110F'], 'KkjJ')
    s.ramp('brass', ['F2DC98', 'C4A058', '80622C'], 'BbN')
    s.dot('L', 0x9CF0C8)

    h = s.head
    h.shade('cream')
    h.map('f', ['KkKkkKkJ', 'CCcCCcCd', 'CcCccCcd', 'KJLJJLJK', 'CcccccCd', 'CcKkkKcd', 'cdcKjcdD', 'dDdDdDdD'])
    h.map('r', ['KkKkkKkJ', 'CCcCCcCd', 'CcBBBBcd', 'CcBbbNcd', 'CcBbbNcd', 'CcNNNNcd', 'cdcccdDD', 'dDdDdDdD'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['KkKkkKkJ', 'CCcCCcCd', 'CcCccCcd', 'CcCKkCcd', 'CcCkJCcd', 'CcCCCCcd', 'cdcccdDD', 'dDdDdDdD'])
    h.map('t', ['KkkkkkkJ'] + ['CcKkjKcd'] * 6 + ['dDDDDDDd'])
    s.hat.map('r', ['........', '........', '..BBBB..', '..BbbN..', '..BbbN..', '..NNNN..', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('t', ['........'] + ['..KKKK..'] * 6 + ['........'])

    b = s.body
    b.shade('cream')
    b.map('f', ['BbbbbbbN'] + ['CcccccdD'] * 10 + ['BbBbbBbN'])
    b.line('f', 0, 1, 6, 9, 'k')
    b.line('f', 1, 1, 7, 9, 'K')
    b.rect('f', 2, 4, 5, 7, 'b')
    b.dots('f', 'c', (2, 4), (5, 4), (2, 7), (5, 7))
    b.dots('f', 'j', (3, 5), (4, 6))
    b.dots('f', 'L', (4, 5), (3, 6))
    b.map('b', ['BbbbbbbN', 'CcccccdD', 'CcKkkkcD', 'CcKJJkcD', 'CcKkkkcD', 'CcccccdD', 'CcccccdD', 'CcccccdD', 'CcccccdD', 'CcccccdD', 'CcccccdD', 'BbBbbBbN'])
    for face in 'rl':
        b.map(face, ['BbbN', 'CcdD', 'CcdD', 'CKkD', 'CcdD', 'CcdD', 'CcdD', 'CKkD', 'CcdD', 'CcdD', 'CcdD', 'BbbN'])
    b.map('t', ['BbbbbbbN', 'CcccccdD', 'CcccccdD', 'NNNNNNNN'])
    a = s.arm
    a.shade('cream')
    for face in 'frbl':
        a.map(face, ['BbbN', 'CcdD', 'CcdD', 'KkkJ', 'CcdD', 'CcdD', 'CcdD', 'CcdD', 'KkkJ', 'CcdD', 'bNbN', 'NNNN'])
    a.map('t', ['BbbB', 'CKKD', 'CKKD', 'BddB'])
    w = s.waist
    w.shade('cream')
    for face in 'fb':
        w.map(face, ['BbbbbbbN', 'CcccccdD', 'CBcLLcBD', 'CcccccdD', 'CcccccdD', 'NNNNNNNN'], y=6)
    w.map('r', ['BbbN', 'CcdD', 'CBdD', 'CcdD', 'CcdD', 'NNNN'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('cream')
    for face in 'frbl':
        g.map(face, ['BbbN', 'CcdD', 'CcdD', 'KkkJ', 'CcdD', 'CcdD', 'CcdD', 'KkkJ', 'CcdD', 'CcdD', 'bNbN', 'NNNN'])
    f = s.foot
    f.shade('cream')
    for face in 'frbl':
        f.map(face, ['BbbN', 'CcdD', 'CBdD', 'CcdD', 'bNbN', 'NNNN'], y=6)
    f.map('f', ['BbbN', 'CLLD', 'CBBD', 'CcdD', 'bNbN', 'NNNN'], y=6)
    f.map('u', ['NNNN', 'NddN', 'NddN', 'NNNN'])

    wings(s, 'cord', 'cape', lining='cream', edge='brass')
    k = s.wing
    for y in range(20):
        for x in range(10):
            v = (x * 2 + y * 3) % 10
            k.put('b', x, y, 'K' if v < 2 else 'k' if v < 6 else 'j')
            k.put('f', 9 - x, y, 'C' if y % 4 == 0 else 'c')
    for x in range(10):
        k.put('b', x, 0, 'B' if x % 2 == 0 else 'b')


# Who is out there.

@humanoid('holdline_figure')
def figure(s):
    """Somebody marked out in floor tape: grey ground with the outline of a person laid round it in yellow, and a ticket stuck in the hair."""
    s.ramp('floor', ['9A9890', '76746E', '4E4C48', '2E2C2A'], 'FfgG')
    s.ramp('tape', ['F4E27A', 'E0C640', 'B09A28', '7A6A18'], 'TtuU')
    s.cover('floor')
    for part in (s.body, s.arm, s.leg, s.head):
        part.shade('floor', tone=1)
    s.body.hline('f', 0, 0, 7, 'T').hline('f', 11, 0, 7, 'u').vline('f', 0, 0, 11, 'T').vline('f', 7, 0, 11, 'u')
    s.body.rect('f', 3, 3, 4, 8, 't')
    for face in 'frbl':
        s.arm.vline(face, 0, 0, 11, 'T')
        s.arm.vline(face, 3, 0, 11, 'u')
        s.leg.vline(face, 0, 0, 11, 'T')
        s.leg.vline(face, 3, 0, 11, 'u')
    s.head.hline('f', 0, 0, 7, 'T').hline('f', 7, 0, 7, 'u').vline('f', 0, 0, 7, 'T').vline('f', 7, 0, 7, 'u')
    s.head.rect('f', 2, 3, 3, 4, 'G').rect('f', 5, 3, 6, 4, 'G')
    k = s.kit
    k.at(1.2, 4.6, 1.8, 2.6, 3.0, 0.5, 'F4E27A', rot=('z', 14))
    k.at(1.2, 4.9, 2.1, 1.6, 0.4, 0.2, '4E4C48', rot=('z', 14))


@humanoid('holdline_ringer')
def ringer(s):
    """A desk phone that got up: a cream body with a dial on its front, a handset for a hat and two brass bells with a striker between them."""
    s.ramp('cream', ['FBF4DC', 'E6DCC0', 'BDB190', '8A805E'], 'CcdD')
    s.ramp('brass', ['F2DC98', 'C4A058', '80622C'], 'BbN')
    s.ramp('cord', ['6A655E', '46423C', '2A2722', '13110F'], 'KkjJ')
    s.cover('cream')
    for part in (s.body, s.arm, s.leg, s.head):
        part.shade('cream')
    s.body.rect('f', 2, 2, 5, 5, 'b').dots('f', 'K', (3, 3), (4, 4), (3, 4), (4, 3))
    s.body.hline('f', 7, 0, 7, 'K').hline('f', 8, 0, 7, 'k')
    s.arm.hline('f', 5, 0, 3, 'K')
    s.leg.hline('f', 6, 0, 3, 'K')
    s.head.rect('f', 1, 3, 2, 4, 'K').rect('f', 5, 3, 6, 4, 'K').rect('f', 2, 6, 5, 6, 'b')
    k = s.kit
    k.at(-2.4, 5.8, 0, 3.4, 1.8, 3.4, 'C4A058')
    k.at(2.4, 5.8, 0, 3.4, 1.8, 3.4, 'C4A058')
    k.at(0, 6.9, 0, 0.6, 2.0, 0.6, '2A2722')
    k.at(0, 7.9, 0, 1.6, 0.6, 0.6, '2A2722', rot=('z', 30))
    k.at(-4.9, 1.2, 0, 1.0, 3.6, 3.6, '2A2722')


@humanoid('holdline_supervisor')
def supervisor(s):
    """The one who is always about to put you through to somebody: a grey suit with a name badge, a headset, a lamp on the crown that is red when it is about to ask."""
    s.ramp('suit', ['8C9096', '666A70', '444850', '24272C'], 'CcdD')
    s.ramp('shirt', ['F4F0E6', 'D4CEBC', 'A8A28E'], 'SsZ')
    s.ramp('skin', ['E0C8B0', 'BEA48C', '947C68'], 'Hhj')
    s.ramp('red', ['F08070', 'D8584A', '9A3028'], 'RrQ')
    s.cover('suit')
    s.body.shade('suit')
    s.body.rect('f', 3, 0, 4, 11, 'S')
    s.body.vline('f', 3, 3, 9, 'R').dots('f', 'Z', (5, 3), (5, 4))
    s.arm.shade('suit', tone=1)
    s.leg.shade('suit', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 2, 4, 'D').rect('f', 5, 3, 6, 4, 'D').hline('f', 6, 2, 5, 'j')
    s.head.rect('f', 0, 0, 7, 1, 'C')
    k = s.kit
    k.at(0, 4.6, 0, 9.4, 0.8, 1.2, '24272C')
    for x in (-4.9, 4.9):
        k.at(x, 0.8, 0, 1.6, 3.0, 3.0, '24272C')
    k.at(-4.2, -1.4, 3.4, 0.6, 0.6, 3.6, '24272C', rot=('x', -24))
    k.at(-4.2, -2.0, 5.2, 1.4, 1.0, 1.0, '444850')
    k.at(0, 6.0, 0, 1.4, 1.4, 1.4, 'D8584A', glow=True)


# Where they were. A floor is at y 0 and people stand at y 1.

import places_holdline  # noqa: E402

places_holdline.draw(c)
