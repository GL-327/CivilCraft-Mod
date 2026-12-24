"""Copy E9, Final Order: the order on the desk, carried out to the letter. Everything sealed, wrapped, boarded, sandbagged and taped, with a stamp on the tape and the tape on the inside."""

import math

import copykit
from copykit import *  # noqa: F401,F403
from PIL import Image

c = Copy('e9')
c.world(sky=0xD6D2C4, fog=0xE4E0D2, clouds=0xF4F2EA, cloud_height=280, fog_end=300, sun_at=62, daylight=0.9, stars=0.0, sunlight=0xFFF0CC, light=0x38342C,
        music='minecraft:music.game', particle='white_ash', chance=0.003)
c.biome('wrapped_wood', grass=0xB8C4A8, water=0x8EB8D0, sky=0xD0D4CC, fog=0xDADED4, fog_end=240, particle='white_ash', chance=0.004, temp=0.6)
c.biome('boarded_river', grass=0xA89C84, water=0x5A8CA8, sky=0xD4D0C2, fog=0xE0DCCC, particle='cloud', chance=0.002, temp=0.5)
c.biome('sandbag_hills', grass=0xC8B88C, water=0x7AA0B0, sky=0xDAD2BC, fog=0xE6DCC4, particle='ash', chance=0.003, temp=0.7)
c.biome('crease_fields', grass=0xEDE8D6, water=0x9AB4C4, sky=0xE0DDD0, fog=0xEEEADC, fog_end=340, particle='white_ash', chance=0.005, temp=0.5)

c.ground('finalorder_order_paper', 'paper', 0xE8E2CC, accent=0xC8C0A4, second=0xF8F4E4)
c.ground('finalorder_sandbag', 'weave', 0xB8A47C, accent=0x8C7A56, second=0xD4C49C)
c.ground('finalorder_taped_board', 'planks', 0xA8865A, accent=0x7C5E3A, second=0xC8A674)
c.ground('finalorder_shrinkwrap', 'ice', 0xCCDCE0, accent=0x98B0B8, second=0xEEF6F8)


def seal_face():
    """Hazard tape in diagonal bands with a red stamp pressed in the middle. The stamp has three lines of writing."""
    im = Image.new('RGBA', (16, 16))
    px = im.load()
    for y in range(16):
        for x in range(16):
            band = ((x + y) // 3) % 2 == 0
            px[x, y] = (240, 192, 32, 255) if band else (34, 34, 38, 255)
            if x in (0, 15) or y in (0, 15):
                px[x, y] = (28, 26, 22, 255)
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d <= 5.7:
                px[x, y] = (122, 22, 18, 255) if d > 4.5 else (176, 38, 30, 255)
    for y, x0, x1 in ((5, 5, 10), (7, 4, 11), (9, 5, 10)):
        for x in range(x0, x1 + 1):
            px[x, y] = (226, 96, 72, 255)
    return im


c.faces['finalorder_stamped_seal'] = seal_face()
c.icons['finalorder_stamped_seal'] = copykit._cube_icon(c.faces['finalorder_stamped_seal'])

c.ore('finalorder_stampite', 0xC83828, 'ring', 'lump', 'plate', host='finalorder_order_paper')
c.ore('finalorder_tapegold', 0xF0C020, 'vein', 'curl', 'coil', host='finalorder_taped_board')
c.ore('finalorder_sandbag_clay', 0xC4764A, 'clump', 'block', 'cube', host='finalorder_sandbag')
c.ore('finalorder_wrapglass', 0xA8E4F0, 'shard', 'shards', 'gem', host='finalorder_shrinkwrap')


def flourish_rows():
    """The loop at the end of a signature: one stroke that crosses itself, with a drop of wet ink at the end."""
    grid = [['.'] * 16 for _ in range(16)]
    pts = []
    for i in range(60):
        t = i / 59.0
        a = t * math.pi * 2.0 * 1.25 + math.pi * 0.2
        r = 2.2 + 3.6 * t
        pts.append((8 + r * math.cos(a) * 1.15 - 1.5 * (1 - t), 7.5 + r * math.sin(a) * 0.9))
    for x, y in pts:
        xi, yi = int(round(x)), int(round(y))
        if 0 <= xi < 16 and 0 <= yi < 15:
            grid[yi][xi] = '2'
    for yi in range(15):
        for xi in range(16):
            if grid[yi][xi] == '2':
                if xi > 0 and grid[yi][xi - 1] == '.' and yi > 0 and grid[yi - 1][xi] == '.':
                    grid[yi][xi] = '1'
                elif xi < 15 and grid[yi][xi + 1] == '.' and yi < 14 and grid[yi + 1][xi] == '.':
                    grid[yi][xi] = '4'
    grid[13][12] = 'k'
    grid[14][12] = 'k'
    grid[14][11] = 'k'
    grid[14][13] = 'k'
    return [''.join(row) for row in grid]


c.icon('finalorder_flourish', 0x2A2A44, flourish_rows(), k=0x1C1C2C)
c.food('finalorder_ration', 'loaf', 0xB8A878, a=0xD8CCA0, b=0x8C7C54, c=0xC83828)
c.food('finalorder_sealed_flask', 'flask', 0xB8D0E0, a=0xD8E8F0, b=0x7C98AC, c=0xC83828)

ce_tape = c.mat('ce09_tape', 'enamel', 0xF0C020)
ce_ink = c.mat('ce09_ink', 'satin', 0x1E1E2C)
ce_wax = c.mat('ce09_wax', 'enamel', 0xC83828)
ce_paper = c.mat('ce09_paper', 'cloth', 0xF2EEDC)
ce_steel = c.mat('ce09_steel', 'metal', 0xB4BCC4)
ce_gold = c.mat('ce09_gold', 'metal', 0xE0B030)
ce_film = c.mat('ce09_film', 'crystal', 0xD8E8F0)
ce_glow = c.mat('ce09_glow', 'energy', 0xFFE070)


@model('finalorder_seal_cutter', grip=(8, 1))
def seal_cutter(m):
    """A craft knife grown to a sword: a yellow case for a handle with black bands, a thumb slide in red and a long blade scored in segments that narrow to a snapped tip."""
    m.box(6.4, -4, 6.8, 9.6, 6, 9.2, ce_tape)
    for y in (-2.6, 0.2, 3.0):
        m.box(6.2, y, 6.6, 9.8, y + 1.0, 9.4, ce_ink)
    m.box(9.4, 1, 7.3, 10.8, 4.4, 8.7, ce_wax)
    m.box(5.6, 6, 6.4, 10.4, 7.4, 9.6, ce_steel)
    for i in range(6):
        w = 1.1 - i * 0.08
        y = 7.4 + i * 3.7
        m.box(8 - w, y, 7.5, 8 + w, y + 3.2, 8.5, ce_steel)
        m.box(8 - w - 0.2, y + 3.2, 7.4, 8 + w + 0.2, y + 3.6, 8.6, ce_ink)
    m.cone(8, 29.6, 31.8, 0.7, 0.05, ce_steel, steps=3)
    m.box(7.7, 8, 7.8, 8.3, 28, 8.2, ce_paper, glow=True)


@model('finalorder_box_cutter', grip=(8, -3.6), motion='dagger')
def box_cutter(m):
    """A box cutter: a stubby yellow case with a ring for a lanyard, a red slide and a blade with one notch out."""
    m.box(6.2, -2, 6.6, 9.8, 8, 9.4, ce_tape)
    m.box(6.0, 0.4, 6.4, 10.0, 1.4, 9.6, ce_ink)
    m.box(6.0, 3.4, 6.4, 10.0, 4.4, 9.6, ce_ink)
    m.box(9.8, 5, 7.2, 11, 7.6, 8.8, ce_wax)
    m.arc(8, -3.6, 1.8, 0, 360, 0.7, 1.0, ce_ink)
    m.box(7.1, 8, 7.6, 8.9, 12, 8.4, ce_steel)
    m.box(7.3, 12, 7.6, 8.7, 13.4, 8.4, ce_steel)
    m.box(7.6, 13.4, 7.6, 8.4, 15, 8.4, ce_steel)
    m.box(7.1, 10.2, 7.5, 7.7, 10.8, 8.5, ce_ink)
    m.mirror_x()


@model('finalorder_rubber_stamp', grip=(8, 1), motion='hammer')
def rubber_stamp(m):
    """A rubber stamp: a turned wooden handle with a knob on one end and a wide black block for a head with a red pad face."""
    m.box(6.4, -9, 6.4, 9.6, -7, 9.6, ce_ink)
    m.rod(8, -7, 14, 1.9, 'wood_dark_oak')
    m.rod(8, 2, 3.2, 2.9, ce_tape)
    m.cone(8, 14, 19, 2.0, 4.2, 'wood_dark_oak', steps=3)
    m.box(3.4, 19, 4.4, 12.6, 22.4, 11.6, ce_ink)
    m.box(3.8, 22.4, 4.8, 12.2, 23.6, 11.2, ce_wax)
    m.box(5.2, 23.6, 6.0, 10.8, 23.9, 6.5, ce_paper, glow=True)
    m.box(5.2, 23.6, 7.4, 9.4, 23.9, 7.9, ce_paper, glow=True)
    m.box(5.2, 23.6, 8.8, 10.8, 23.9, 9.3, ce_paper, glow=True)


@model('finalorder_tape_gun', grip=(8, 0), motion='staff')
def tape_gun(m):
    """A tape dispenser on a long handle: a black body with a roll of yellow tape standing on it, a steel serrated edge and a red trigger."""
    m.rod(8, -9, 12, 1.5, 'wood_dark_oak')
    m.box(6.4, -9.8, 6.4, 9.6, -8.4, 9.6, ce_ink)
    m.box(4.6, 12, 6.2, 11.4, 17, 9.8, ce_ink)
    m.ring(8, 22, 5.2, 2.4, 2.6, ce_tape, segs=14)
    m.ring(8, 22, 2.6, 1.0, 3.0, ce_steel, segs=10)
    m.box(11.4, 14, 6.8, 15.4, 15.2, 9.2, ce_steel)
    for i in range(4):
        m.box(11.8 + i, 15.2, 7.2, 12.4 + i, 16.2, 8.8, ce_steel)
    m.box(4.6, 8.6, 7, 6, 12.4, 9, ce_wax)
    m.box(7.7, 17, 7.7, 8.3, 28, 8.3, ce_glow, glow=True)


@model('finalorder_fountain_nib', grip=(8, 6), motion='polearm')
def fountain_nib(m):
    """A fountain pen as long as a spear: a black lacquer barrel with gold bands, a clip down the side and a gold nib with the slit cut and a drop of ink on the tip."""
    m.rod(8, -8, 21, 1.7, ce_ink)
    for y in (-6, 4, 12):
        m.rod(8, y, y + 0.9, 2.5, ce_gold)
    m.box(8.8, 6, 6.6, 9.4, 21, 7.2, ce_gold)
    m.cone(8, 21, 23, 1.6, 2.1, ce_gold, steps=2)
    m.cone(8, 23, 30.4, 2.0, 0.2, ce_gold, steps=5)
    m.box(7.85, 24.5, 7.8, 8.15, 29.6, 8.2, ce_ink)
    m.box(7.6, 30.4, 7.6, 8.4, 31.6, 8.4, ce_wax, glow=True)


pickaxe('finalorder_prybar', 'steel', 'wood_dark_oak', ce_tape, accent=ce_ink, length=22, style='straight')
toolaxe('finalorder_fire_axe', 'steel', 'wood_dark_oak', ce_wax, accent=ce_tape, length=21, style='broad')
shovel('finalorder_bag_spade', ce_steel, 'wood_birch', ce_tape, length=24, style='square')
hoe('finalorder_staple_puller', 'steel', 'wood_birch', ce_ink, accent=ce_steel, length=24, style='hoe')
fishing_rod('finalorder_hose_reel', 'wood_dark_oak', ce_tape, ce_ink, accent=ce_wax, length=36, style='reel')


@model('finalorder_receipt', kind='block')
def receipt(m):
    m.box(5, 0, 7.4, 11, 15, 8.6, ce_paper)
    for y in (3, 5.4, 7.8, 10.2):
        m.box(5.8, y, 7.2, 10.2, y + 0.5, 7.5, ce_ink)
    m.box(7, 11.4, 7.1, 10.4, 14.2, 7.4, ce_wax)


@model('finalorder_spare_roll', kind='block')
def spare_roll(m):
    m.cone(8, 1, 8.4, 5.2, 5.2, ce_tape, steps=2, facets=14)
    m.cone(8, 0.8, 8.6, 2.4, 2.4, ce_ink, steps=1, facets=10)
    m.box(10, 8.2, 6.4, 14.5, 8.8, 9.6, ce_tape)


@model('finalorder_spare_stamp', kind='block')
def spare_stamp(m):
    m.cone(8, 7, 14, 1.4, 2.4, 'wood_dark_oak', steps=3)
    m.box(7, 14, 7, 9, 15, 9, 'wood_dark_oak')
    m.box(3.4, 3, 4.4, 12.6, 7, 11.6, ce_ink)
    m.box(3.8, 0.8, 4.8, 12.2, 3, 11.2, ce_wax)


@model('finalorder_sealplate_helmet', kind='worn', gui=ICON_VIEW)
def sealplate_helmet(m):
    """A box for a helmet: a squared steel case wound round with hazard tape, one long dark slot to see through and a red seal pressed into the lid."""
    m.box(1.0, 2.0, 1.0, 15.0, 14.0, 15.0, ce_steel)
    m.box(0.6, 4.6, 0.6, 15.4, 6.2, 15.4, ce_tape)
    m.box(0.6, 6.2, 0.6, 15.4, 7.0, 15.4, ce_ink)
    m.box(2.4, 8.4, 0.5, 13.6, 10.4, 1.2, ce_ink)
    m.box(0.6, 11.0, 0.6, 15.4, 12.2, 15.4, ce_tape)
    m.box(5, 14, 5, 11, 14.8, 11, ce_wax)
    m.box(6.4, 14.8, 6.4, 9.6, 15.2, 9.6, ce_paper)
    for x, z in ((1.2, 1.2), (14.2, 1.2), (1.2, 14.2), (14.2, 14.2)):
        m.box(x, 13.6, z, x + 0.7, 14.4, z + 0.7, ce_ink)


@model('finalorder_sealplate_chestplate', kind='worn', gui=ICON_VIEW)
def sealplate_chestplate(m):
    """A slab of steel with two strips of hazard tape crossed over it and a red stamp at the crossing. Each shoulder is a plate bound with tape."""
    m.box(4, 2.6, 5.2, 12, 13, 10.8, ce_steel)
    for i in range(6):
        m.box(4.2 + i * 1.3, 11.4 - i * 1.7, 4.8, 5.8 + i * 1.3, 13 - i * 1.7, 5.3, ce_tape if i % 2 == 0 else ce_ink)
        m.box(10.2 - i * 1.3, 11.4 - i * 1.7, 4.8, 11.8 - i * 1.3, 13 - i * 1.7, 5.3, ce_ink if i % 2 == 0 else ce_tape)
    m.box(6.2, 6.0, 4.6, 9.8, 9.6, 5.2, ce_wax)
    m.box(6.9, 7.2, 4.4, 9.1, 8.4, 4.8, ce_paper)
    for x0, x1 in ((0.4, 4.4), (11.6, 15.6)):
        m.box(x0, 10.6, 4.6, x1, 12.2, 11.4, ce_steel)
        m.box(x0 - 0.2, 10.8, 4.4, x1 + 0.2, 11.6, 11.6, ce_tape)
    m.box(4, 2.6, 5.0, 12, 3.8, 11.0, ce_tape)


icons('finalorder_sealplate', pieces=('leggings', 'boots'), main=ce_steel, trim=ce_tape, dark=ce_ink, accent=ce_wax, lit=ce_glow, legs='wraps', boots='boots')


def haz(x, y):
    return 'T' if ((x + y) // 2) % 2 == 0 else 'K'


def plate(x, w, y=0):
    return 'P' if x == 0 else 'q' if x == w - 1 else 'p'


def make(w, h, fn):
    return [''.join(fn(x, y) for x in range(w)) for y in range(h)]


@armor('finalorder_sealplate')
def sealplate(s):
    """A box for a helmet with one long slot to see through, a red seal pressed into the chest where two strips of hazard tape cross, tape wound round every limb in a spiral and a plate on every part. Nothing hangs off it and no part of it is loose."""
    s.ramp('plate', ['D4D8DA', 'A8AEB2', '7C8286', '50565A'], 'PpqQ')
    s.ramp('tape', ['FFE450', 'E8B820', 'B08810', '6A5008'], 'TtuU')
    s.ramp('ink', ['44444A', '2A2A30', '16161A'], 'KkM')
    s.ramp('wax', ['F06050', 'C83828', '8E2018', '561008'], 'RrsS')
    s.ramp('paper', ['FFFFF4', 'E8E4D4', 'BCB8A4'], 'ZzX')

    h = s.head
    h.shade('plate')

    def hf(x, y):
        if y in (0, 7):
            return haz(x, y)
        if y == 3 and 1 <= x <= 6:
            return 'K'
        if y == 4 and 1 <= x <= 6:
            return 'M'
        if y == 2 or y == 5:
            return 'Q' if 1 <= x <= 6 else 'q'
        return plate(x, 8)

    h.map('f', make(8, 8, hf))
    for face in 'rlb':
        h.map(face, make(8, 8, lambda x, y: haz(x, y) if y in (0, 7) else 'K' if y == 1 else 'p' if y != 4 or x not in (3, 4) else 'Q'))
    h.map('t', make(8, 8, lambda x, y: 'R' if 2 <= x <= 5 and 2 <= y <= 5 and not (3 <= x <= 4 and 3 <= y <= 4) else 'Z' if 3 <= x <= 4 and 3 <= y <= 4 else haz(x, y) if x in (0, 7) or y in (0, 7) else 'p'))
    s.hat.map('f', ['.TKTKTK.', '.KTKTKT.', '........', '........', '........', '........', '........', '........'])
    s.hat.map('r', ['TKTKTKTK', 'KTKTKTKT', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['.KTKTKT.', '.TKTKTK.', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '........', '..RRRR..', '..RssR..', '..RssR..', '..RRRR..', '........', '........'])

    b = s.body
    b.shade('plate')

    def bf(x, y):
        if y in (0, 11):
            return haz(x, y)
        d = math.hypot(x - 3.5, y - 5.5)
        if d <= 2.4:
            return 'S' if d > 1.7 else 'Z' if (x, y) in ((3, 5), (4, 5)) else 'r' if x + y < 9 else 'R'
        left = (y - 1) * 7 / 9.0
        if abs(x - left) < 1.0 or abs(x - (7 - left)) < 1.0:
            return 'T' if (x + y) % 2 == 0 else 'K'
        return 'P' if y % 3 == 1 and x < 4 else plate(x, 8)

    b.map('f', make(8, 12, bf))
    b.map('b', make(8, 12, lambda x, y: haz(x, y) if y in (0, 11) or y % 4 == 2 else plate(x, 8)))
    for face in 'rl':
        b.map(face, make(4, 12, lambda x, y: haz(x, y) if y in (0, 11) or y % 4 == 2 else plate(x, 4)))
    b.map('t', make(8, 4, lambda x, y: haz(x, y)))
    a = s.arm
    a.shade('plate')
    for face in 'frbl':
        a.map(face, make(4, 12, lambda x, y: haz(x, y) if y % 4 in (0, 1) and y < 8 else 'Q' if y == 8 else 'R' if y == 9 and x in (1, 2) else plate(x, 4)))
    a.map('t', make(4, 4, lambda x, y: haz(x, y)))
    w = s.waist
    w.shade('plate')
    for face in 'fb':
        w.map(face, make(8, 6, lambda x, y: haz(x, y) if y in (0, 1) else 'K' if y == 2 else plate(x, 8)), y=6)
    for face in 'rl':
        w.map(face, make(4, 6, lambda x, y: haz(x, y) if y in (0, 1) else 'K' if y == 2 else plate(x, 4)), y=6)
    g = s.leg
    g.shade('plate')
    for face in 'frbl':
        g.map(face, make(4, 12, lambda x, y: haz(x + y, y) if (x + y) % 5 == 0 else 'R' if y == 5 and x in (1, 2) and face == 'f' else plate(x, 4)))
    f = s.foot
    f.shade('plate')
    for face in 'frbl':
        f.map(face, make(4, 6, lambda x, y: haz(x, y) if y in (0, 1) else 'K' if y == 5 else plate(x, 4)), y=6)
    f.map('u', ['KkkK', 'kKKk', 'kKKk', 'KkkK'])


@humanoid('finalorder_wrapped')
def wrapped_mob(s):
    """Somebody wrapped in plastic from the neck down and taped, bands of yellow at the chest and knees, with a strip of tape over the eyes."""
    s.ramp('film', ['F4F8FA', 'D0DAE0', 'A0AEB8', '6C7A86'], 'WwvV')
    s.ramp('tape', ['FFE450', 'E8B820', 'B08810'], 'TtU')
    s.cover('film')
    s.body.rect('f', 0, 3, 8, 5, 'T').rect('f', 0, 8, 8, 10, 'T').rect('b', 0, 3, 8, 5, 'T')
    s.arm.shade('film', tone=1)
    s.arm.rect('f', 0, 4, 4, 6, 't').rect('b', 0, 4, 4, 6, 't')
    s.leg.shade('film', tone=2)
    s.leg.rect('f', 0, 5, 4, 7, 'T').rect('b', 0, 5, 4, 7, 'T')
    s.head.shade('film')
    s.head.rect('f', 0, 3, 8, 5, 'T')
    k = s.kit
    k.at(0, 4.4, 0, 9.4, 0.8, 9.4, 'D0DAE0')
    k.at(0, 6.2, 0, 3.4, 1.6, 3.4, 'A0AEB8')


@humanoid('finalorder_clerk')
def clerk_mob(s):
    """The one who stamps. A grey office suit gone shiny, a white shirt, a green eyeshade and a rubber stamp held in the hand with ink to the wrist."""
    s.ramp('suit', ['7C828C', '5C626C', '40454E', '2A2E34'], 'AaBb')
    s.ramp('skin', ['D8C0A8', 'B89C84', '8C7660'], 'HhJ')
    s.ramp('shirt', ['F4F2E8', 'D8D4C4', 'A8A494'], 'SsX')
    s.cover('suit')
    s.body.rect('f', 2, 0, 6, 8, 'S').rect('f', 3, 8, 5, 12, 'a').vline('f', 4, 1, 8, 'X')
    s.arm.shade('suit', tone=1)
    s.arm.rect('f', 0, 10, 4, 12, 'h')
    s.leg.shade('suit', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'X').rect('f', 5, 3, 7, 4, 'X').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.6, -0.2, 10.4, 0.8, 10.4, '3A7A58')
    k.at(0, 4.2, 5.4, 8, 0.6, 3, '3A7A58')
    k.at(-6.2, 0, 3.4, 1.4, 6, 1.4, '7A5A3A')
    k.at(-6.2, -3.4, 3.4, 4.4, 1.4, 3.4, '1A1A1E')
    k.at(-6.2, -4.3, 3.4, 4.0, 0.5, 3.0, 'C83828')


@humanoid('finalorder_sealer')
def sealer_mob(s):
    """The one the copy sends when a seal is cut. Yellow overalls with black cuffs, a hard hat, tape across the mouth and a roll of it on the belt."""
    s.ramp('suit', ['FFE450', 'E8B820', 'B08810', '6A5008'], 'TtuU')
    s.ramp('ink', ['44444A', '2A2A30', '16161A'], 'KkM')
    s.ramp('skin', ['D8C0A8', 'B89C84', '8C7660'], 'HhJ')
    s.cover('suit')
    s.body.rect('f', 0, 5, 8, 7, 'K').rect('b', 0, 5, 8, 7, 'K')
    s.arm.shade('suit', tone=1)
    s.arm.rect('f', 0, 9, 4, 12, 'k').rect('b', 0, 9, 4, 12, 'k')
    s.leg.shade('suit', tone=2)
    s.leg.rect('f', 0, 9, 4, 12, 'k').rect('b', 0, 9, 4, 12, 'k')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'M').rect('f', 5, 3, 7, 4, 'M').rect('f', 1, 5, 7, 7, 'T')
    k = s.kit
    k.at(0, 4.8, 0, 9.8, 1.4, 9.8, 'F0C020')
    k.at(0, 6.0, 0, 6.2, 1.2, 6.2, 'F0C020')
    k.at(0, 5.2, 4.8, 9.8, 0.8, 2.6, 'B08810')
    k.at(6.2, 0, 3.4, 4, 2.6, 4, 'F0C020')
    k.at(6.2, 0, 3.4, 1.6, 2.8, 1.6, '1A1A1E')


# Where they were. A floor is at y 0 and people stand at y 1.

COMMON = dict(board='cc:finalorder_taped_board', paper='cc:finalorder_order_paper', bag='cc:finalorder_sandbag', wrap='cc:finalorder_shrinkwrap', seal='cc:finalorder_stamped_seal',
              plank='spruce_planks', plank2='birch_planks', log='stripped_birch_log[axis=y]', beamx='stripped_birch_log[axis=x]', beamz='stripped_birch_log[axis=z]',
              wall='white_terracotta', white='white_concrete', yellow='yellow_concrete', black='black_concrete', red='red_concrete', grey='light_gray_concrete',
              dgrey='gray_concrete', glass='white_stained_glass', pane='white_stained_glass_pane', bars='iron_bars', lamp='lantern', hang='lantern[hanging=true]',
              barrel='barrel[facing=up]', crate='barrel[facing=north]', shelf='bookshelf', fence='birch_fence', carpet='white_carpet', carpet2='light_gray_carpet',
              water='water', mud='packed_mud', slab='smooth_stone_slab[type=bottom]', slabt='smooth_stone_slab[type=top]', stair='spruce_stairs[facing=south]',
              stairn='spruce_stairs[facing=north]', iron='iron_block', end='end_rod[facing=up]', desk='smithing_table', moss='moss_block')


def hazard(b, x0, y0, z0, x1, y1, z1):
    """Hazard tape over a box: yellow and black in diagonal bands."""
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                b.set(x, y, z, 'yellow' if ((x + y + z) // 2) % 2 == 0 else 'black')
    return b


def crossed(b, x0, y0, x1, y1, z):
    """Two strips of tape crossed over a doorway or a window, on the plane z."""
    for i in range(0, 16):
        t = i / 15.0
        b.set(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, 'yellow' if i % 2 == 0 else 'black')
        b.set(x1 - (x1 - x0) * t, y0 + (y1 - y0) * t, z, 'black' if i % 2 == 0 else 'yellow')
    return b


store = c.build('finalorder_sealed_store', (41, 25, 27), 'the stores shed, sealed to the letter: six cells along the back each shut with a stamped seal, and the tape across the front doors is on the inside', **COMMON)
store.fill(0, 0, 0, 40, 0, 26, ['board', 'board', 'paper', 'plank'])
store.walls(0, 1, 0, 40, 9, 26, ['wall', 'wall', 'wrap', 'white'])
for x in (0, 40):
    for z in (0, 26):
        store.fill(x, 1, z, x, 10, z, 'log')
for x in range(6, 40, 6):
    store.fill(x, 1, 0, x, 9, 0, 'beamx').fill(x, 1, 26, x, 9, 26, 'beamx')
store.fill(0, 10, 0, 40, 10, 26, ['plank', 'board'])
store.gable(0, 11, 0, 40, 26, 'spruce_stairs', ridge='plank', end='wall', axis='x')
store.fill(17, 1, 0, 23, 5, 0, 'air').fill(18, 6, 0, 22, 6, 0, 'beamx')
store.fill(17, 1, 1, 23, 5, 1, 'seal')
for x in range(3, 38, 5):
    if not 15 <= x <= 23:
        store.fill(x, 4, 0, x + 2, 6, 0, 'pane').fill(x, 4, 26, x + 2, 6, 26, 'pane')
hazard(store, 3, 0, 8, 37, 0, 9)
hazard(store, 16, 7, 0, 24, 7, 0)
store.set(26, 3, 0, 'red').set(26, 4, 0, 'red').set(25, 3, 0, 'red').set(27, 3, 0, 'red').set(26, 2, 0, 'red')
for i, x in enumerate(range(2, 38, 6)):
    store.fill(x, 1, 18, x, 8, 25, 'board').fill(x + 6, 1, 18, x + 6, 8, 25, 'board')
    store.fill(x, 1, 18, x + 6, 8, 18, ['wall', 'white']).fill(x + 2, 1, 18, x + 4, 3, 18, 'seal')
    store.fill(x + 1, 1, 19, x + 5, 7, 25, 'air')
    store.fill(x + 1, 1, 25, x + 5, 1, 25, 'crate').fill(x + 1, 2, 25, x + 5, 2, 25, 'shelf' if i % 2 else 'crate').fill(x + 1, 4, 25, x + 5, 4, 25, 'shelf')
    store.fill(x + 1, 1, 22, x + 2, 1, 23, 'barrel').set(x + 4, 1, 22, 'barrel').set(x + 4, 2, 22, 'barrel')
    store.set(x + 3, 6, 21, 'hang')
for x in range(8, 36, 7):
    store.fill(x, 1, 11, x + 2, 2, 13, ['crate', 'crate', 'barrel']).fill(x, 3, 11, x + 2, 3, 13, 'slab')
    store.set(x + 1, 9, 12, 'hang')
for x in (4, 36):
    store.fill(x, 1, 4, x, 4, 5, 'crate').set(x, 5, 4, 'lamp')
store.litter(2, 2, 38, 24, 'carpet', 0.05).litter(2, 2, 38, 24, 'carpet2', 0.03, seed=2).decay(0.04, roles=['wall', 'wrap', 'plank'], keep=4)
store.loot(37, 1, 12, 'west').loot(3, 1, 12, 'east', kind='barrel')
store.note(21, 1, 4, 'Stores Sheet', 'Cells one to six. All sealed. Contents as listed. The listing is on the inside of the seal.',
           'Seal number is stamped on the tape. The stamp has been checked against the order. The order has been checked against the stamp.', facing='south')

weir = c.build('finalorder_boarded_weir', (33, 16, 25), 'the weir, boarded over from bank to bank: the river runs on under a deck of taped planks with three hatches, and the gates at both ends are sealed shut', **COMMON)
weir.fill(0, 0, 0, 32, 0, 24, ['mud', 'mud', 'board'])
weir.fill(0, 1, 0, 32, 4, 6, 'mud').fill(0, 1, 18, 32, 4, 24, 'mud')
weir.fill(0, 5, 0, 32, 5, 6, ['paper', 'mud', 'paper']).fill(0, 5, 18, 32, 5, 24, ['paper', 'mud', 'paper'])
weir.fill(0, 1, 7, 32, 3, 17, 'water')
weir.fill(0, 5, 7, 32, 5, 17, 'board')
for x in range(2, 33, 6):
    weir.fill(x, 1, 8, x, 4, 8, 'beamz').fill(x, 1, 16, x, 4, 16, 'beamz')
    weir.fill(x, 4, 8, x, 4, 16, 'beamz')
for k in range(0, 3):
    hazard(weir, 3 + k * 10, 5, 7, 6 + k * 10, 5, 17)
for x0 in (6, 16, 26):
    weir.fill(x0 - 1, 5, 11, x0 + 1, 5, 13, 'seal')
weir.fill(0, 6, 7, 32, 6, 7, 'fence').fill(0, 6, 17, 32, 6, 17, 'fence')
for x in (0, 32):
    weir.fill(x, 1, 7, x, 4, 17, 'board')
    weir.fill(x, 2, 10, x, 4, 14, 'seal')
    weir.fill(x, 5, 7, x, 8, 7, 'log').fill(x, 5, 17, x, 8, 17, 'log')
for x in (4, 12, 20, 28):
    weir.fill(x, 6, 7, x, 8, 7, 'log').set(x, 9, 7, 'lamp').fill(x, 6, 17, x, 8, 17, 'log').set(x, 9, 17, 'lamp')
    weir.set(x + 2, 4, 12, 'hang')
weir.fill(2, 6, 2, 6, 7, 5, ['crate', 'barrel']).fill(26, 6, 20, 30, 7, 22, ['crate', 'crate', 'barrel'])
weir.litter(1, 8, 31, 16, 'carpet', 0.03, y=6).decay(0.03, roles=['board', 'paper'], keep=4)
weir.loot(14, 6, 5, 'south').loot(18, 6, 19, 'north', kind='barrel')
weir.note(10, 6, 6, 'Weir Order', 'River to be boarded over from bank to bank. Planks laid flat and taped end to end. Hatches left at three places for inspection.',
          'Inspected. The river was still there. We have sealed the hatches so that it cannot be seen to be.', facing='south')

line = c.build('finalorder_sandbag_line', (35, 14, 27), 'the sandbag line, stacked to the letter in the order every bag was counted in: a zigzag parapet, a bunker whose door is sealed from within and a count chalked on the wall', **COMMON)
line.fill(0, 0, 0, 34, 0, 26, ['bag', 'bag', 'mud', 'board'])
for i in range(0, 35, 7):
    z0 = 3 if (i // 7) % 2 == 0 else 6
    line.fill(i, 1, z0, i + 7, 4, z0 + 1, 'bag')
    line.fill(i, 5, z0, i + 7, 5, z0 + 1, 'grey')
    line.fill(i + 3, 3, z0, i + 4, 3, z0 + 1, 'air')
line.ball(17, 1, 18, 9.4, ['bag', 'bag', 'grey'], hollow=1.8, squash=0.62)
line.fill(16, 1, 8, 18, 3, 12, 'air')
line.fill(15, 1, 12, 19, 3, 12, 'seal')
hazard(line, 15, 4, 9, 19, 4, 9)
line.fill(12, 0, 13, 22, 0, 24, 'board')
line.fill(13, 2, 24, 21, 2, 24, 'shelf').fill(13, 1, 24, 21, 1, 24, 'crate')
line.set(17, 4, 19, 'hang').set(13, 1, 14, 'lamp').set(21, 1, 14, 'lamp').fill(12, 1, 16, 12, 1, 20, 'barrel').fill(22, 1, 16, 22, 1, 20, 'barrel')
line.fill(4, 1, 20, 8, 1, 22, 'crate').fill(26, 1, 20, 30, 2, 22, ['crate', 'barrel'])
for x in (2, 32):
    line.fill(x, 1, 14, x, 5, 14, 'fence').set(x, 6, 14, 'lamp')
line.litter(1, 12, 33, 25, 'carpet', 0.04).decay(0.04, roles=['bag', 'grey'], keep=3)
line.loot(20, 1, 22, 'west').loot(14, 1, 22, 'east', kind='barrel')
line.note(17, 1, 21, 'Tally Wall', 'Bags counted at the start of the shift: 14,000. Bags counted at the end of the shift: 14,000. Bags counted in between: not recorded.',
          'The count is chalked on the wall, one stroke a bag. The wall is the same height all the way round. We have not found where the chalk started.', facing='south')

room = c.build('finalorder_signing_room', (53, 24, 53), 'the room where the order was signed, and signed again: a ring of taped pillars, a signature as long as the floor and a desk where nothing can be put down', **COMMON)
room.fill(0, 0, 0, 52, 0, 52, ['paper', 'paper', 'board'])
for ring in range(26, 0, -1):
    room.disc(26, 0, 26, ring, ['paper', 'paper', 'wall'] if ring % 5 else 'grey')
for y in range(1, 9):
    room.disc(26, y, 26, 25.6, ['wall', 'wall', 'white', 'wrap'], inner=24.4)
room.disc(26, 9, 26, 26, 'plank', inner=24)
for ang in range(0, 360, 30):
    px, pz = 26 + 21 * math.cos(math.radians(ang)), 26 + 21 * math.sin(math.radians(ang))
    for y in range(1, 9):
        room.disc(round(px), y, round(pz), 1.3, ['yellow', 'black'][(y // 2) % 2])
    room.set(px, 9, pz, 'lamp')
for ang in range(15, 360, 60):
    px, pz = 26 + 25 * math.cos(math.radians(ang)), 26 + 25 * math.sin(math.radians(ang))
    room.fill(round(px), 3, round(pz), round(px), 5, round(pz), 'pane')
# The signature: one line of ink across the floor, with its loops.
sig = []
for i in range(0, 220):
    t = i / 219.0
    sig.append((6 + 40 * t + 6 * math.sin(2 * math.pi * 4 * t), 26 + 9 * math.cos(2 * math.pi * 4 * t) - 5 * t))
for x0, z0 in sig:
    room.fill(round(x0) - 1, 0, round(z0), round(x0) + 1, 0, round(z0), 'black')
room.line((8, 0, 36), (44, 0, 34), 'black', thick=0.6)
# The desk at the north end, with a stack of sheets on it that nobody can pick up.
room.fill(18, 1, 2, 34, 1, 5, 'plank').fill(18, 2, 2, 34, 2, 2, 'plank').fill(18, 3, 2, 34, 3, 2, 'grey')
for x in range(19, 34, 3):
    room.fill(x, 2, 3, x + 1, 2, 4, ['white', 'white', 'carpet']).set(x, 3, 3, 'white')
room.set(26, 2, 5, 'red').set(25, 2, 5, 'red').set(27, 2, 5, 'red')
room.fill(18, 0, 1, 18, 3, 1, 'log').fill(34, 0, 1, 34, 3, 1, 'log')
# The way down, to the south: an alcove cut in the wall with a floor of boards.
room.fill(23, 1, 45, 29, 6, 52, 'air').fill(22, 0, 45, 30, 0, 52, 'board')
room.fill(22, 1, 45, 22, 6, 52, 'beamz').fill(30, 1, 45, 30, 6, 52, 'beamz').fill(22, 7, 45, 30, 7, 52, 'beamx')
hazard(room, 22, 7, 45, 30, 7, 45)
room.set(23, 3, 46, 'lamp').set(29, 3, 46, 'lamp')
room.fill(5, 1, 25, 7, 3, 27, ['crate', 'barrel']).fill(45, 1, 25, 47, 3, 27, ['crate', 'barrel'])
room.litter(3, 3, 49, 49, 'carpet', 0.03).litter(3, 3, 49, 49, 'carpet2', 0.03, seed=3).decay(0.03, roles=['wall', 'wrap', 'white'], keep=2)
room.loot(8, 1, 40, 'east').loot(44, 1, 40, 'west')
room.note(26, 1, 7, 'Signing Sheet', 'Signed. Signed again below. Signed again below that. The pen has not left the page since the ink first went on.',
          'There is room for one more name at the bottom. It is being kept clear.', facing='south')
room.lair((26, 1, 26), (26, 1, 49))

order = c.build('finalorder_the_order', (45, 32, 45), 'the order on the desk, exactly where the crew left it in the closing room, folded once and sealed and not read by anybody: the desk is wider than a house', **COMMON)
order.fill(0, 0, 0, 44, 0, 44, ['paper', 'paper', 'board', 'plank'])
order.fill(12, 9, 8, 38, 10, 36, 'plank').fill(12, 11, 8, 38, 11, 36, ['plank', 'plank', 'board'])
order.fill(12, 11, 8, 38, 11, 8, 'beamx').fill(12, 11, 36, 38, 11, 36, 'beamx').fill(12, 11, 8, 12, 11, 36, 'beamz').fill(38, 11, 8, 38, 11, 36, 'beamz')
for x, z in ((13, 9), (37, 9), (13, 35), (37, 35)):
    order.fill(x - 1, 1, z - 1, x + 1, 8, z + 1, 'log')
# The order: a lead plate with hazard bands, folded once along the middle so that it stands up in a ridge, and the wax seal on it.
order.fill(18, 12, 14, 32, 12, 30, 'dgrey')
for x in range(18, 33):
    top = 12 + max(3 - abs(x - 25) * 3 // 8, 0)
    order.fill(x, 12, 14, x, top, 30, 'dgrey')
    order.set(x, top, 22, 'grey')
hazard(order, 18, 12, 15, 32, 12, 17)
hazard(order, 18, 12, 27, 32, 12, 29)
order.disc(25, 14, 22, 3.6, 'red').disc(25, 15, 22, 2.4, 'red')
order.set(25, 15, 22, 'white')
# Steps up to the desk on the west side, a giant chair on the south side and lamps.
for i in range(11):
    order.fill(1 + i, 1 + i, 20, 1 + i, 1 + i, 24, 'plank').fill(1 + i, 1, 20, 1 + i, i, 24, 'board')
order.fill(19, 1, 38, 31, 1, 42, 'plank').fill(19, 2, 42, 31, 9, 42, 'plank').fill(19, 2, 38, 19, 4, 42, 'plank').fill(31, 2, 38, 31, 4, 42, 'plank')
order.set(13, 12, 9, 'lamp').set(37, 12, 9, 'lamp').set(13, 12, 35, 'lamp').set(37, 12, 35, 'lamp')
order.litter(2, 2, 42, 7, 'carpet', 0.05).litter(2, 38, 42, 43, 'carpet2', 0.05).decay(0.03, roles=['paper', 'board'], keep=1)
order.loot(4, 1, 30, 'east').loot(40, 1, 14, 'west', kind='barrel')
order.zone('subject', 17, 11, 13, 33, 18, 31)
order.note(4, 1, 17, 'Subject Record', 'Copy E-9. Subject: the order on the desk at the post in D-9, unread. It was the nearest thing to the mouth when the void came through.',
           'Filed as stable. It has been signed, sealed and countersigned. Nobody has been recorded as reading it. The wax is not wet.', 'The desk has been left as found. We have not moved the order. We have not looked under it.', facing='east')

thin = c.build('finalorder_signature_hole', (35, 12, 35), 'the place the void took the name from: a signature as long as the plateau cut straight down through the paper, loops and all, and the floor under it is ink', **COMMON)
thin.fill(0, 0, 0, 34, 0, 34, ['paper', 'board'])
thin.fill(0, 1, 0, 34, 6, 34, ['paper', 'paper', 'paper', 'wall', 'white'])
thin.fill(0, 7, 0, 34, 7, 34, 'grey')
for i in range(0, 300):
    t = i / 299.0
    sx, sz = 3 + 29 * t + 5 * math.sin(2 * math.pi * 3 * t) - 2 * math.sin(2 * math.pi * 6 * t), 17 + 8 * math.cos(2 * math.pi * 3 * t) + 2.5 * math.sin(2 * math.pi * 5 * t)
    thin.fill(round(sx) - 1, 1, round(sz) - 1, round(sx) + 1, 7, round(sz) + 1, 'air')
    thin.fill(round(sx) - 1, 0, round(sz) - 1, round(sx) + 1, 0, round(sz) + 1, 'black')
for x in (0, 34):
    for z in (0, 34):
        thin.fill(x, 8, z, x, 10, z, 'log').set(x, 11, z, 'lamp')
for i in range(2, 33, 4):
    thin.set(i, 8, 0, 'fence').set(i, 8, 34, 'fence').set(0, 8, i, 'fence').set(34, 8, i, 'fence')
hazard(thin, 0, 7, 0, 34, 7, 0)
hazard(thin, 0, 7, 34, 34, 7, 34)
thin.fill(2, 8, 30, 5, 9, 32, ['crate', 'barrel'])
thin.litter(2, 2, 32, 32, 'carpet', 0.04, y=8)
thin.loot(31, 8, 4, 'south', kind='barrel')
thin.zone('thin', 3, 0, 8, 31, 8, 26)
thin.note(5, 8, 5, 'Mark Of Hand', 'The name was written once, in one stroke, without lifting the pen. Whatever was under the nib went with it.',
          'The hole is the shape of the line and nothing else. We have walked all of it. It does not get any wider and it does not stop.', facing='south')

post = c.build('finalorder_post', (23, 17, 19), 'the camp MFLUX left: a shelter taped shut from the inside, so that anybody who wants to come in has to cut their way past the people who sealed it', **COMMON)
post.use(bed='gray_bed[facing=north,part=foot]', bed2='gray_bed[facing=north,part=head]', bench='smithing_table', bench2='grindstone[face=floor,facing=north]', stool='spruce_stairs[facing=west]')
post.fill(0, 0, 0, 22, 0, 18, ['paper', 'board', 'board'])
post.walls(2, 1, 2, 20, 6, 16, ['board', 'board', 'wrap', 'plank'])
post.fill(2, 7, 2, 20, 7, 16, ['plank', 'board'])
post.fill(3, 1, 3, 19, 6, 15, 'air')
for x in (2, 11, 20):
    post.fill(x, 1, 2, x, 6, 2, 'log').fill(x, 1, 16, x, 6, 16, 'log')
post.fill(10, 1, 2, 12, 3, 2, 'air').fill(10, 4, 2, 12, 4, 2, 'beamx')
post.fill(10, 1, 3, 12, 3, 3, 'seal')
crossed(post, 10, 1, 12, 3, 4)
post.fill(6, 3, 2, 8, 4, 2, 'pane').fill(14, 3, 2, 16, 4, 2, 'pane')
post.fill(6, 3, 3, 8, 4, 3, 'seal').fill(14, 3, 3, 16, 4, 3, 'seal')
post.gable(2, 8, 2, 20, 16, 'spruce_stairs', ridge='plank', end='board', axis='x')
post.set(13, 6, 9, 'hang').set(5, 1, 14, 'lamp').set(18, 1, 5, 'lamp')
post.fill(4, 1, 14, 6, 1, 14, 'crate').fill(4, 2, 14, 5, 2, 14, 'barrel').fill(4, 1, 12, 4, 1, 13, 'barrel')
post.set(17, 1, 15, 'bed').set(17, 1, 14, 'bed2')
post.set(14, 1, 14, 'bench').set(15, 1, 14, 'bench2').set(14, 1, 13, 'stool')
post.fill(9, 1, 8, 13, 1, 10, 'carpet')
post.litter(3, 3, 19, 15, 'carpet2', 0.04).decay(0.04, roles=['board', 'wrap'], keep=2)
post.loot(18, 1, 8, 'west').loot(4, 1, 8, 'east', kind='barrel')
post.note(11, 1, 6, 'Post Rules', 'Mend what you can reach. A bed, a store and a bench are the three that matter. Everything else here has been taped down.',
          'We sealed the door from inside as the order said. We have not been able to find the way out we left ourselves. We have been told it is a matter of cutting.', facing='south')
post.zone('post', 3, 1, 3, 19, 6, 15)
post.zone('bed', 17, 1, 14, 17, 1, 15)
post.zone('storage', 4, 1, 12, 6, 2, 14)
post.zone('bench', 14, 1, 13, 15, 1, 14)
