"""Copy A7, One Brick: a brick that held a door open. Brick red, mortar grey and soot black, under a low dusty sun."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a7')
c.world(sky=0xE2B89A, fog=0xD9A88C, clouds=0xE8C9B4, cloud_height=300, fog_end=280, sun_at=75, daylight=0.9, stars=0.0, sunlight=0xFFE2C0, light=0x3A2C28,
        music='minecraft:music.game', particle='ash', chance=0.002)
c.biome('brick_hills', grass=0xB5654A, water=0x8A6A58, sky=0xE2B89A, fog=0xD9A88C, particle='ash', chance=0.003, temp=0.8)
c.biome('chimney_fields', grass=0x9C8A78, water=0x6A5A50, sky=0xD8B8A0, fog=0xC8A890, particle='campfire_cosy_smoke', chance=0.003, temp=0.9)
c.biome('mortar_flats', grass=0xC8C0B0, water=0x9A9488, sky=0xE6C8B0, fog=0xDCC4AE, particle='white_ash', chance=0.003, temp=0.7)
c.biome('cloud_country', grass=0xA8503C, water=0x7A5A4A, sky=0xDCA890, fog=0xCC9880, fog_end=200, particle='ash', chance=0.004, temp=0.8)

c.ground('laid_brick', 'brick', 0xB5503A, accent=0xD8CDBA, second=0x8E3C2C)
c.ground('wet_mortar', 'swirl', 0xBDB5A5, accent=0xA39B8B, second=0xD2CABA)
c.ground('trodden_mortar', 'print', 0xB0A898, accent=0x7E7668, second=0xC4BCAC)
c.ground('soot_brick', 'brick', 0x3A3532, accent=0x6A625C, second=0x24201E)
c.ore('fireclay', 0xD07A44, 'clump', 'lump', 'ingot', host='laid_brick')
c.ore('slaked_lime', 0xF2EEDC, 'flake', 'flakes', 'bead', host='wet_mortar')
c.ore('clinker', 0x4A4E8C, 'shard', 'shards', 'gem', host='soot_brick')
c.ore('brick_bloom', 0xBFE0D0, 'wire', 'crust', 'plate', host='soot_brick')
c.icon('gaffers_plumb', 0xC8A058, ['.......kk', '.......k', '.......k', '.......k', '......kkk', '.....21112', '....2111123', '....2111223', '....2112233', '....2122334',
                                    '.....22334', '.....23344', '......3345', '.......45', '.......5'], k=0x3A2E1E)
c.food('builders_tea', 'flask', 0xB5651D, a=0xA8561A, b=0xD08A44, c=0x5A3A22)
c.food('doorstep_roll', 'loaf', 0xD9B27C, a=0xF1DDB0, b=0x8A5A32, c=0x5A3A22)

brickm = c.mat('ca7_brick', 'clay', 0xB5503A)
mort = c.mat('ca7_mortar', 'rock', 0xBDB5A5)
sootm = c.mat('ca7_soot', 'rock', 0x3A3532)
steel = c.mat('ca7_steel', 'metal', 0xA9ADB3)
hatm = c.mat('ca7_hat', 'enamel', 0xE8C040)
leather = c.mat('ca7_leather', 'leather', 0x6A4A32)
ember = c.mat('ca7_ember', 'energy', 0xFFB070)


@model('pointing_trowel', grip=(8, 1), motion='greatsword')
def pointing_trowel(m):
    """A flat pointed leaf of steel on a cranked neck, with a round wooden handle: the shape is the whole idea and it is held point up."""
    haft(m, -6, 5, 2.2, 'wood_birch', leather, [(-5, 0)], cap=steel)
    m.box(7.2, 5, 7.2, 8.8, 9, 8.8, steel)
    m.box(6.9, 9, 6.9, 9.1, 12, 9.1, steel)
    m.blade(12, 30, 5.4, 0.8, 0.9, steel, steps=6, edge=mort)
    m.box(7.6, 13, 7.5, 8.4, 24, 8.5, ember, glow=True)


@model('plumb_spear', grip=(8, 6), motion='polearm')
def plumb_spear(m):
    """A long ash pole with a cord off the point that carries a lead bob, so the spear is in effect hung from itself."""
    m.box(7.2, -12, 7.2, 8.8, 24, 8.8, 'wood_birch')
    for y in (-8, 0, 8, 16):
        m.box(6.8, y, 6.8, 9.2, y + 1, 9.2, steel)
    m.crystal(8, 24, 31.8, 1.5, steel, tip=0.5)
    m.box(7.85, 4, 6, 8.15, 24, 6.3, leather)
    m.box(6.8, -9, 5.4, 9.2, -4, 7.8, sootm)
    m.box(7.4, -4, 6, 8.6, 4, 6.3, leather)


bow('chalk_bow', brickm, mort, leather, accent=steel, glow=ember, length=36, style='recurve', string='white_wool')


@model('club_hammer', grip=(8, 0), motion='hammer')
def club_hammer(m):
    """A short stubby handle and a square steel head with two flat faces: a lump hammer, all weight and no edge."""
    haft(m, -8, 12, 2.0, 'wood_dark_oak', leather, [(-7, -2)], cap=steel)
    m.box(3.5, 12, 4.5, 12.5, 20, 11.5, steel)
    m.box(3.2, 12, 4.2, 12.8, 13, 11.8, mort)
    m.box(3.2, 19, 4.2, 12.8, 20, 11.8, mort)
    m.box(7.4, 14, 3.9, 8.6, 18, 4.5, ember, glow=True)


@model('mortar_hawk', grip=(8, 2), motion='staff')
def mortar_hawk(m):
    """A square board on a short post and on the board a heap of grey mortar with a trowel mark through it."""
    haft(m, -10, 14, 1.6, 'wood_dark_oak', leather, [(-9, -4)], cap=steel)
    m.box(2, 14, 2, 14, 15.2, 14, 'wood_birch')
    m.cone(8, 15.2, 22, 4.6, 1.2, mort, steps=4, lean=0.8)
    m.box(7, 21, 7.5, 9, 22.4, 8.5, mort)
    m.box(3, 14.6, 7, 13, 15.6, 9, steel)


pickaxe('bolster_pick', steel, 'wood_dark_oak', leather, accent=mort, length=22, style='straight')
toolaxe('scutch_axe', steel, 'wood_birch', leather, accent=mort, length=21, style='broad')
shovel('mortar_spade', steel, 'wood_dark_oak', leather, length=24, style='square')
hoe('drag_rake', steel, 'wood_birch', leather, length=24, style='hoe')
fishing_rod('course_line', 'wood_bamboo', leather, steel, accent=sootm, length=36, style='plain')


@model('half_brick', kind='block')
def half_brick(m):
    m.box(3, 1, 5, 13, 4.4, 11, brickm)
    m.box(3, 2.4, 5, 8, 3.2, 11, mort)
    m.box(9.4, 4.4, 7, 12, 5, 9, mort)


@model('tea_tin', kind='block')
def tea_tin(m):
    m.box(4, 1, 5, 12, 6, 11, steel)
    m.box(3.6, 6, 4.6, 12.4, 7, 11.4, brickm)
    m.box(5.6, 3, 4.6, 10.4, 4.4, 5, hatm)
    m.box(7.6, 7, 7.6, 8.4, 8, 8.4, ember, glow=True)


@model('propped_brick', kind='block')
def propped_brick(m):
    m.box(2, 1, 5, 14, 5.4, 11, brickm)
    m.box(2.4, 5.4, 6, 10, 6.2, 10, brickm)
    m.box(4, 2.6, 4.7, 12, 3.4, 5, mort)
    m.box(7, 1, 4.8, 9, 2, 5.2, ember, glow=True)


@model('bondwork_helmet', kind='worn', gui=ICON_VIEW)
def bondwork_helmet(m):
    """A chimney pot: a tall tapered cylinder of fired clay with the notched rim a pot has, worn over a plain soot band."""
    m.box(0.8, 2.6, 0.8, 15.2, 8.4, 15.2, sootm)
    m.box(1.6, 8.4, 1.6, 14.4, 11.4, 14.4, brickm)
    m.cone(8, 11.4, 22, 6.4, 5.0, brickm, steps=6, facets=10)
    m.cone(8, 21.4, 23, 5.4, 5.4, mort, steps=1, facets=10)
    for x in (3.4, 6.2, 9.0, 11.8):
        m.box(x, 23, 7, x + 1.6, 24.6, 9, brickm)
    m.box(3.6, 5.2, 0.4, 5.6, 6.8, 0.8, ember, glow=True)
    m.box(10.4, 5.2, 0.4, 12.4, 6.8, 0.8, ember, glow=True)


@model('bondwork_chestplate', kind='worn', gui=ICON_VIEW)
def bondwork_chestplate(m):
    """A wall worn as a coat: five courses of real brick stood proud of a soot backing, each course shifted half a brick from the last."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, sootm)
    for i in range(5):
        y = 2.8 + i * 2.1
        off = 0 if i % 2 == 0 else 1.6
        for j in range(3):
            x = 3.8 + off + j * 2.7
            if x + 2.5 <= 12.4:
                m.box(x, y, 4.9, x + 2.5, y + 1.8, 5.5, brickm)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, brickm)
        m.box(x0 - 0.2, 9.2, 4.6, x1 + 0.2, 10.4, 11.4, mort)
    m.box(7.8, 3, 4.5, 8.2, 12, 4.8, steel)
    m.box(7, 1.2, 4.4, 9, 3, 5, sootm)


icons('bondwork', pieces=('leggings', 'boots'), main=brickm, trim=mort, dark=sootm, accent=hatm, lit=ember, legs='kilt', boots='boots')


def courses(part, face, w, h, y0=0):
    """Bricks four wide and two high with a line of mortar under each course, every course shifted by two."""
    for y in range(h):
        course, inner = divmod(y, 3)
        for x in range(w):
            if inner == 2 or (x + (course % 2) * 2) % 4 == 3:
                ch = 'm'
            else:
                ch = 'd' if (x * 3 + y * 5) % 11 == 0 else 'R' if inner == 0 else 'r'
            part.put(face, x, y0 + y, ch)


@armor('bondwork')
def bondwork(s):
    """Brick laid in running bond over the whole body, a chimney pot for a hat, a belt of soot and for a cape a hod: the V shaped trough
    a labourer carries bricks in, loaded, slung across the back."""
    s.ramp('brick', ['D8765A', 'B5503A', '8E3C2C', '5E261C'], 'RrdD')
    s.ramp('mort', ['E8E0D0', 'BDB5A5', '8F8878'], 'MmN')
    s.ramp('soot', ['6A625C', '4A4440', '2A2624'], 'SsZ')
    s.dot('L', 0xFFC890)

    h = s.head
    h.shade('soot')
    h.map('f', ['SsSsSsSs', 'sSsSsSsS', 'ZZZZZZZZ', 'SSSSSSSS', 'SLLSSLLS', 'SSSSSSSS', 'sSsSsSsS', 'ZZZZZZZZ'])
    for face in 'rlb':
        h.map(face, ['SsSsSsSs', 'sSsSsSsS', 'ZZZZZZZZ', 'SSSSSSSS', 'SsSsSsSs', 'SSSSSSSS', 'sSsSsSsS', 'ZZZZZZZZ'])
    h.map('t', ['SSSSSSSS'] * 8)
    # The pot: a ring of brick at the crown with a dark mouth in the top, and a notched rim.
    for face in 'frbl':
        s.hat.map(face, ['RrRrRrRr', 'RRRRRRRR', 'dddddddd', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['RRRRRRRR', 'RrrrrrrR', 'RrSSSSrR', 'RrSZZSrR', 'RrSZZSrR', 'RrSSSSrR', 'RrrrrrrR', 'RRRRRRRR'])

    b = s.body
    b.shade('brick')
    courses(b, 'f', 8, 12)
    courses(b, 'b', 8, 12)
    for face in 'rl':
        courses(b, face, 4, 12)
    for x in range(8):
        b.put('f', x, 10, 'S' if x % 2 else 's')
        b.put('f', x, 11, 'Z')
    b.put('f', 3, 10, 'L')
    b.put('f', 4, 10, 'L')
    a = s.arm
    a.shade('brick')
    for face in 'frbl':
        courses(a, face, 4, 11)
        for x in range(4):
            a.put(face, x, 11, 'Z')
    w = s.waist
    w.shade('soot')
    for face in 'fb':
        w.map(face, ['SsSsSsSs', 'ZZZZZZZZ', 'SLssLsSs', 'ZZZZZZZZ', 'SsSsSsSs', 'ZZZZZZZZ'], y=6)
    for face in 'rl':
        w.map(face, ['SsSs', 'ZZZZ', 'SsSs', 'ZZZZ', 'SsSs', 'ZZZZ'], y=6)
    g = s.leg
    g.shade('brick')
    for face in 'frbl':
        courses(g, face, 4, 11)
        for x in range(4):
            g.put(face, x, 11, 'Z')
    f = s.foot
    f.shade('soot')
    for face in 'frbl':
        f.map(face, ['SsSs', 'ZZZZ', 'SsSs', 'SsSs', 'ZZZZ', 'ZZZZ'], y=6)
    f.map('u', ['ZZZZ', 'ZssZ', 'ZssZ', 'ZZZZ'])

    # The hod: a deep V with a load of bricks heaped in it and a rim of soot.
    copykit.armor_tool.WING_SHAPES['hod'] = ['##########'] * 6 + ['#########.'] * 3 + ['########..'] * 3 + ['#######...'] * 3 + ['######....'] * 3 + ['#####.....'] * 2
    wings(s, 'brick', 'hod', lining='mort', edge='soot')
    k = s.wing
    for y in range(20):
        for x in range(10):
            course, inner = divmod(y, 3)
            if inner == 2 or (x + (course % 2) * 2) % 4 == 3:
                k.put('b', x, y, 'm')
            else:
                k.put('b', x, y, 'R' if inner == 0 else 'r')
    for x in range(10):
        k.put('b', x, 0, 'S')
        k.put('b', x, 1, 'Z')


@humanoid('onebrick_hodman')
def hodman(s):
    """A labourer in a flat cap and a brick dust coat, bent under a hod that is empty and has been for a good while."""
    s.ramp('coat', ['A08A78', '7C6858', '584838', '362A20'], 'CcdD')
    s.ramp('brick', ['D8765A', 'B5503A', '8E3C2C'], 'RrX')
    s.ramp('skin', ['D8B8A0', 'B09478', '846C58'], 'Hhj')
    s.cover('coat')
    s.body.rect('f', 0, 4, 8, 5, 'D').rect('f', 2, 0, 6, 3, 'R')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, -0.4, 0, 9.4, 1.4, 9.4, '584838')
    k.at(0, -1.8, 3.2, 9.4, 0.8, 4.4, '362A20')
    k.at(0, 6.4, -5.8, 8.6, 1.2, 4.0, 'B5503A')
    k.at(0, 4.6, -6.6, 7.6, 5.2, 1.0, 'B5503A', rot=('x', 25))
    k.at(0, 4.2, -8.4, 5.6, 2.4, 3.2, 'D8765A')


@humanoid('onebrick_sweep')
def sweep(s):
    """A thin black figure with a tall hat of soot, a coil of rods over one shoulder and a brush for a hand."""
    s.ramp('coat', ['5A524E', '3E3834', '28221E', '120E0C'], 'CcdD')
    s.ramp('skin', ['D0C4B8', '9C9088', '70665E'], 'Hhj')
    s.cover('coat')
    s.body.rect('f', 3, 0, 5, 12, 'D')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 8, 'C').rect('f', 1, 3, 3, 4, 'H').rect('f', 5, 3, 7, 4, 'H')
    k = s.kit
    k.at(0, 4.6, 0, 9.6, 0.8, 9.6, '28221E')
    k.at(0, 8.6, 0, 6.4, 7.6, 6.4, '3E3834')
    k.at(0, 6.2, 0, 7.2, 0.8, 7.2, 'A08A78')
    for i in range(5):
        k.at(-5.4, 2.4 - i * 1.0, 0.4, 1.4, 0.8, 1.4 + i * 0.1, '584838')
    k.at(5.8, -3, 1.4, 1.2, 5.2, 1.2, '584838')
    k.at(5.8, -6.2, 1.4, 3.4, 1.4, 3.4, '120E0C')


@humanoid('onebrick_clerk')
def clerk(s):
    """The inspector: a long fawn overcoat, a hard hat with a clipboard held up like a shield, and a face that is only slightly there."""
    s.ramp('coat', ['C8B898', 'A89878', '7C6C50', '4A3E2C'], 'CcdD')
    s.ramp('hat', ['FFE070', 'E8C040', 'A8862A'], 'YyJ')
    s.ramp('skin', ['D8C8B0', 'B0A088', '847460'], 'Hhj')
    s.cover('coat')
    s.body.vline('f', 3, 0, 12, 'D').vline('f', 4, 0, 12, 'D').rect('f', 0, 7, 8, 8, 'd')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, 4.4, 0, 10.4, 1.2, 10.4, 'E8C040')
    k.at(0, 5.8, 0, 7.6, 2.2, 7.6, 'E8C040')
    k.at(0, 6.9, 0, 1.4, 0.8, 8.4, 'A8862A')
    k.at(-6.4, -1.2, 2.2, 0.6, 7.0, 5.2, 'A89878')
    k.at(-6.8, -1.2, 2.2, 0.4, 5.6, 4.0, 'E8E0D0')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_onebrick  # noqa: E402

places_onebrick.draw(c)
