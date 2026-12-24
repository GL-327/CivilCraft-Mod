"""Copy 104, The Seam: a warm country right way up under a cold one hanging the other way. Clay red below, rime blue above, a thread of jade where they touch."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('104')
c.world(sky=0xD6DCE6, fog=0xE8D8C2, clouds=0xF8F0E6, cloud_height=340, fog_start=30, fog_end=300, ambient=0.28, sun_at=62, daylight=0.85, stars=0.1, sunlight=0xFFE2BC,
        light=0x4A4038, music='minecraft:music.game', mood='minecraft:ambient.cave', particle='ash', chance=0.002)
c.biome('pressed_plain', grass=0xC8B060, foliage=0xD8A038, water=0x8CB8C8, sky=0xDADDE4, fog=0xEBD8BC, particle='ash', chance=0.004, temp=0.8)
c.biome('grind_ridge', grass=0xB89868, foliage=0xC08838, water=0x7FA8BC, sky=0xCDD3DD, fog=0xDDCAB0, particle='white_ash', chance=0.004, temp=0.7)
c.biome('pillar_wood', grass=0xC8A44C, foliage=0xE0A030, water=0x88B0B8, sky=0xD4D9E2, fog=0xE2CEB2, fog_end=220, particle='white_ash', chance=0.005, temp=0.8)
c.biome('fault_basin', grass=0xA89068, foliage=0xB07830, water=0x6C98B8, sky=0xC6CEDB, fog=0xD6C4AC, fog_end=240, particle='snowflake', chance=0.004, temp=0.5)

c.ground('lower_loam', 'speckle', 0xC0663A, accent=0x8E3E24, second=0xE49A62)
c.ground('upper_rime', 'ice', 0xBCD8EC, accent=0xF2FBFF, second=0x7CA4C8)
c.ground('seam_gneiss', 'strata', 0x8E8A88, accent=0xC9A27C, second=0xA9BCC8)
c.ground('pressed_shale', 'lines', 0x5C5E66, accent=0x8A8E98, second=0x3E4048)
c.ore('seamstone', 0xE8DCC8, 'vein', 'crust', 'plate', host='seam_gneiss')
c.ore('lowerite', 0xE0703A, 'cube', 'block', 'ingot', host='pressed_shale')
c.ore('upperite', 0x8CD0F0, 'shard', 'shards', 'gem', host='upper_rime')
c.ore('pressure_jade', 0x48D898, 'star', 'twins', 'disc', host='seam_gneiss')

# The clasp: two links hooked through each other, the warm one over the cold at the top and the cold over the warm below.
rows = []
for y in range(15):
    row = ''
    for x in range(16):
        d1 = math.hypot(x - 5.6, y - 5.6)
        d2 = math.hypot(x - 9.8, y - 8.8)
        in1 = 2.1 <= d1 <= 4.3
        in2 = 2.1 <= d2 <= 4.3
        if in1 and in2:
            row += 'a' if y < 7.4 else 'b'
        elif in1:
            row += 'a' if d1 < 3.2 else 'A'
        elif in2:
            row += 'b' if d2 < 3.2 else 'B'
        else:
            row += '.'
    rows.append(row)
c.icon('gap_clasp', 0xB8C0C8, rows, a=0xF0A060, A=0xB8662E, b=0xB8E0F4, B=0x6C9CC0)
c.food('lower_flatbread', 'loaf', 0xD08A4A, a=0xF0C890, b=0x9A5A2C, c=0x5A3418)
c.food('rime_curd', 'bowl', 0xDCEAF4, a=0xFFFFFF, b=0x9CC4E0, c=0x5C86A8)

clay = c.mat('c104_clay', 'clay', 0xC8683C)
rimem = c.mat('c104_rime', 'ice', 0xBFDDF0)
iron = c.mat('c104_iron', 'metal', 0x7C8088)
shalem = c.mat('c104_shale', 'rock', 0x5C5E66)
jadem = c.mat('c104_jade', 'crystal', 0x48D898)
glow = c.mat('c104_glow', 'energy', 0xA8F0D0)
brass = c.mat('c104_brass', 'metal', 0xC8A060)
hide = c.mat('c104_hide', 'leather', 0x6A4A38)
linen = c.mat('c104_linen', 'cloth', 0xD8D0C4)


@model('shear_blade', grip=(8, 1), motion='greatsword')
def shear_blade(m):
    """Two blades on one hilt, a warm one and a cold one, with the cold one slid a hand's width past the other and a thread of jade between."""
    haft(m, -6, 4, 1.8, hide, brass, [(-5, -3), (0, 3)], cap=brass)
    m.box(3.6, 4, 7.0, 12.4, 5.4, 9.0, iron)
    m.box(6.6, 5.4, 6.8, 9.4, 6.6, 9.2, brass)
    m.spike(6.3, 5.6, 6.0, 25, 3.2, clay, depth=1.1, steps=6, zc=7.2)
    m.spike(9.7, 5.6, 10.0, 30, 3.2, rimem, depth=1.1, steps=6, zc=8.8)
    m.box(7.7, 7, 7.6, 8.3, 24, 8.4, glow, glow=True)
    for y in (10, 15, 20):
        m.box(5.0, y, 6.8, 6.2, y + 0.8, 7.7, shalem)
        m.box(9.8, y + 2, 8.3, 11.0, y + 2.8, 9.2, shalem)


@model('vise_maul', grip=(8, 0), motion='hammer')
def vise_maul(m):
    """A head in two jaws on a threaded screw: a clay block below and a rime block above, a bar through the top to turn it by and jade between."""
    haft(m, -8, 12, 1.8, hide, brass, [(-7, -5), (6, 8)], cap=iron)
    m.box(4.4, 12, 4.4, 11.6, 16.4, 11.6, clay)
    m.box(4.0, 12, 4.0, 12.0, 13.2, 12.0, iron)
    m.box(4.4, 19.4, 4.4, 11.6, 23.8, 11.6, rimem)
    m.box(4.0, 22.6, 4.0, 12.0, 23.8, 12.0, iron)
    m.rod(8, 16.4, 28, 1.6, iron)
    for y in (17.2, 20.0, 25.0):
        m.box(7.0, y, 7.0, 9.0, y + 0.8, 9.0, brass)
    m.box(6.0, 16.4, 6.0, 10.0, 19.4, 10.0, glow, glow=True)
    m.box(3.0, 27.2, 7.2, 13.0, 28.4, 8.8, iron)
    m.box(2.4, 26.8, 6.8, 3.8, 28.8, 9.2, brass)
    m.box(12.2, 26.8, 6.8, 13.6, 28.8, 9.2, brass)


bow('counterbow', rimem, iron, hide, accent=clay, glow=glow, length=36, style='long', string='white_wool')


@model('slip_staff', grip=(8, 2), motion='staff')
def slip_staff(m):
    """A staff cut along its length and slid: the warm half stops short and the cold half goes on, each carrying a crystal the other's height."""
    m.rod(7.2, -10, 17, 1.7, clay)
    m.rod(8.8, -2, 24, 1.7, rimem)
    for y in (-6, 6):
        m.box(5.8, y, 6.4, 10.2, y + 1.2, 9.6, iron)
    m.box(5.6, 12.4, 6.4, 10.4, 13.6, 9.6, brass)
    m.box(5.6, 22.0, 6.4, 10.4, 23.2, 9.6, brass)
    m.crystal(6.0, 17, 26, 1.8, clay, tip=0.3, lean=3)
    m.crystal(10.4, 24, 31, 1.5, rimem, tip=0.3, lean=-3)
    m.box(7.2, 17.5, 7.2, 8.8, 20, 8.8, glow, glow=True)


@model('rivet_pin', grip=(8, 1), motion='dagger')
def rivet_pin(m):
    """A rivet turned into a blade: a flat round head for the pommel, a short wrapped grip, a collar and a square pin that ends in a point."""
    m.cone(8, -4, -1.2, 3.4, 3.4, iron, steps=2, facets=8)
    m.cone(8, -1.2, 0.2, 2.2, 2.2, brass, steps=1, facets=8)
    haft(m, 0.2, 6, 1.6, hide, brass, [(0.8, 5.4)])
    m.box(5.0, 6, 7.0, 11.0, 7.4, 9.0, iron)
    m.spike(8, 7.4, 8, 24, 2.6, rimem, depth=2.0, steps=6)
    m.box(7.6, 9, 7.6, 8.4, 17, 8.4, glow, glow=True)
    m.box(6.6, 13, 6.8, 9.4, 13.8, 9.2, clay)


pickaxe('faultfinder_pick', iron, 'wood_dark_oak', brass, accent=jadem, glow=glow, length=22, style='mattock')
toolaxe('wedge_axe', shalem, 'wood_spruce', brass, accent=rimem, length=21, style='felling')
shovel('plate_spade', shalem, 'wood_spruce', iron, length=24, style='square')
hoe('drag_hoe', iron, 'wood_spruce', clay, length=24, style='hoe')
fishing_rod('slack_line', 'wood_bamboo', hide, iron, accent=jadem, glow=glow, length=36, style='reel')

charm('weight_of_two', iron, hide, accent=clay, style='knot')
charm('gauge_glass', rimem, brass, accent=jadem, style='tag')


@model('overhead_hook', kind='block')
def overhead_hook(m):
    """A hook for the ceiling on a short chain: a flat eye, a shank and a point turned up instead of down."""
    m.ring(8, 12.4, 2.2, 0.9, 1.2, iron, segs=10)
    m.box(7.4, 3.4, 7.2, 8.6, 10.2, 8.8, iron)
    m.box(11.6, 3.4, 7.2, 12.8, 7.6, 8.8, iron)
    m.cone(12.2, 7.6, 10.2, 0.7, 0.2, iron, steps=2, facets=4)
    m.box(7.4, 1.4, 7.4, 8.6, 3.4, 8.6, brass)
    m.box(7.8, 4, 7.8, 8.2, 9, 8.2, glow, glow=True)


@model('parted_helmet', kind='worn', gui=ICON_VIEW)
def parted_helmet(m):
    """One head under two helmets. The cold half takes an icicle that hangs below the jaw and the warm half a crag that stands up from the crown, with a jade thread down the join."""
    m.box(0.8, 2.6, 0.8, 8.0, 12.4, 15.2, rimem)
    m.box(8.0, 2.6, 0.8, 15.2, 12.4, 15.2, clay)
    m.box(0.5, 10.6, 0.5, 8.0, 12.0, 15.5, iron)
    m.box(8.0, 10.6, 0.5, 15.5, 12.0, 15.5, brass)
    m.box(2.8, 7.2, 0.6, 13.2, 10.0, 1.0, shalem)
    m.box(7.6, 2.6, 0.3, 8.4, 12.4, 0.9, glow, glow=True)
    m.box(3.6, 7.6, 0.4, 5.6, 9.2, 0.8, glow, glow=True)
    m.box(10.4, 7.6, 0.4, 12.4, 9.2, 0.8, glow, glow=True)
    m.crystal(11.4, 12.4, 25, 2.2, clay, tip=0.3, lean=-5)
    m.crystal(13.6, 12.4, 19, 1.3, clay, tip=0.3, lean=8)
    m.crystal(3.8, -6, 3.6, 1.8, rimem, tip=0.35)
    m.crystal(1.6, -2, 3.6, 1.0, rimem, tip=0.35)
    m.box(0.4, 3.6, 5, 1.2, 9, 12, shalem)
    m.box(14.8, 3.6, 5, 15.6, 9, 12, shalem)


@model('parted_chestplate', kind='worn', gui=ICON_VIEW)
def parted_chestplate(m):
    """A coat cut down the middle. The cold shoulder drops a point down the arm, the warm shoulder throws one up, and behind hang two capes of different length."""
    m.box(4, 2.6, 5.4, 8, 13, 10.6, rimem)
    m.box(8, 2.6, 5.4, 12, 13, 10.6, clay)
    m.box(3.8, 2.4, 5.2, 12.2, 3.9, 10.8, iron)
    m.box(7.6, 3.6, 4.9, 8.4, 12.8, 5.3, glow, glow=True)
    for y in (5.6, 8.0, 10.4):
        m.box(4.4, y, 4.9, 7.2, y + 0.7, 5.5, shalem)
        m.box(8.8, y, 4.9, 11.6, y + 0.7, 5.5, brass)
    m.box(0.6, 9.2, 4.8, 4.2, 14, 11.2, rimem)
    m.box(0.4, 13.4, 4.6, 4.4, 14.4, 11.4, iron)
    m.crystal(2.4, 2.0, 10.4, 1.5, rimem, tip=0.35)
    m.box(11.8, 9.2, 4.8, 15.4, 14, 11.2, clay)
    m.box(11.6, 13.4, 4.6, 15.6, 14.4, 11.4, brass)
    m.crystal(13.6, 14, 23, 1.7, clay, tip=0.3)
    m.crystal(11.4, 14, 19, 1.0, clay, tip=0.3, lean=-6)
    m.box(4, -7, 10.6, 8, 13, 11.3, rimem)
    m.box(4, -8, 10.8, 5.2, -6, 11.3, iron)
    m.box(6.4, -9, 10.8, 7.6, -6, 11.3, iron)
    m.box(8, 4, 10.6, 12, 13, 11.3, clay)
    m.box(8, 3, 10.8, 9.2, 5, 11.3, brass)
    m.box(10.4, 2, 10.8, 11.6, 5, 11.3, brass)


@model('parted_leggings', kind='worn', gui=ICON_VIEW)
def parted_leggings(m):
    """The left leg is rime and the right is clay, with the knee of one drawn out into a spike that points the wrong way."""
    m.box(3.2, 11, 5.4, 12.8, 14, 10.6, iron)
    m.box(7.4, 11.6, 5.0, 8.6, 13.6, 5.5, glow, glow=True)
    m.box(3.4, 1, 5.6, 7.8, 11, 10.4, rimem)
    m.box(8.2, 1, 5.6, 12.6, 11, 10.4, clay)
    m.box(3.0, 5.6, 5.2, 8.0, 6.7, 10.8, iron)
    m.box(8.0, 5.6, 5.2, 13.0, 6.7, 10.8, brass)
    m.crystal(5.6, -3, 5, 1.4, rimem, zc=5.0, tip=0.35)
    m.crystal(10.4, 6.4, 13, 1.4, clay, zc=5.0, tip=0.3)
    m.box(5.2, 3, 5.0, 6.0, 10, 5.6, glow, glow=True)
    m.box(10.0, 3, 5.0, 10.8, 10, 5.6, glow, glow=True)


@model('parted_boots', kind='worn', gui=ICON_VIEW)
def parted_boots(m):
    """One boot rime with an icicle off the heel and one clay with a crag over the toe."""
    m.box(2.0, 0.6, 2.2, 7.2, 1.8, 12.3, iron)
    m.box(8.8, 0.6, 2.2, 14.0, 1.8, 12.3, iron)
    m.box(2.2, 1.8, 3.0, 7.0, 9.0, 11.0, rimem)
    m.box(9.0, 1.8, 3.0, 13.8, 9.0, 11.0, clay)
    m.crystal(4.6, -5, 3, 1.2, rimem, zc=11.6, tip=0.35)
    m.crystal(11.4, 1.8, 8, 1.3, clay, zc=3.6, tip=0.3)
    m.box(2.0, 8.4, 2.8, 7.2, 9.4, 11.4, brass)
    m.box(8.8, 8.4, 2.8, 14.0, 9.4, 11.4, shalem)
    m.box(4.2, 2, 2.8, 5.0, 3, 3.2, glow, glow=True)
    m.box(11.0, 2, 2.8, 11.8, 3, 3.2, glow, glow=True)


@armor('parted')
def parted(s):
    """A suit cut down the middle and sewn to its other half. The wearer's right is cold rime blue with an icicle that hangs and the left is clay red with a crag that stands, and a thread of jade runs down the join. A cape behind it is long on one side and short on the other."""
    s.ramp('rime', ['F4FCFF', 'CFE6F4', '98BCD8', '5E86A6'], 'AaBb')
    s.ramp('clay', ['F4B88A', 'D88650', 'A8562E', '6C301A'], 'CcDd')
    s.ramp('jade', ['B8FCDC', '48D898', '1E8E5C'], 'JjK')
    s.ramp('iron', ['B0B4C0', '747884', '444852'], 'IiO')
    s.dot('L', 0xE8FFF4)

    def halves(left, right):
        return [a + b for a, b in zip(left, right)]

    def seam(rows, col=3):
        out = []
        for r in rows:
            out.append(r[:col] + 'j' + r[col + 1:] if len(r) == 8 else r)
        return out

    h = s.head
    h.shade('rime')
    left = ['AAaA', 'AaaA', 'ABBa', 'AJBa', 'AaBb', 'IaBb', 'IiBb', 'bBbb']
    right = ['CCcC', 'CccC', 'cDDC', 'cDJC', 'cCDd', 'cCDI', 'dDDI', 'dDdd']
    h.map('f', seam(halves(left, right)))
    h.map('r', ['AAaAaAAa', 'AaaAaaAa', 'ABBaBBaA', 'AaBbBaBb', 'AaBBBBBb', 'IaBBBBbb', 'IiBBbBbb', 'bBbbbbbb'])
    h.map('l', ['CCcCcCCc', 'CccCccCc', 'cDDcDDcC', 'cCDdDcDd', 'cCDDDDDd', 'IcDDDDdd', 'IiDDdDdd', 'dDddddd'.ljust(8, 'd')])
    h.map('b', seam(halves(['CCcC', 'CccC', 'cDDC', 'cCDd', 'cCDd', 'cCDD', 'dDDd', 'dDdd'], ['AAaA', 'AaaA', 'ABBa', 'AaBb', 'AaBb', 'AaBB', 'bBBb', 'bBbb'])))
    h.map('t', halves(['AAaA'] * 8, ['CCcC'] * 8))
    # The crag over the warm half and a hanging fringe under the cold one.
    for face in 'frbl':
        s.hat.map(face, ['..CC.CC.', '.CcC.CcC', '........', '........', '........', '........', '........', 'AAaA....'] if face == 'f' else ['........'] * 8)
    s.hat.map('t', ['........', '....CCC.', '....CCC.', '........', '........', '........', '........', '........'])

    b = s.body
    b.shade('rime')
    left = ['IiAA', 'AAaA', 'AaaB', 'AaBB', 'aaBB', 'AaBb', 'AaBb', 'aBBb', 'IiBB', 'AAaB', 'IiBb', 'bBbb']
    right = ['CcII', 'CCcC', 'CcCD', 'cCDD', 'cCDD', 'CcDd', 'CcDd', 'cDDd', 'CCDI', 'CcDD', 'DdDd', 'dDdd']
    front = seam(halves(left, right))
    front = ['IiIiIiIi'] + front[1:-1] + ['IiIiIiIi']
    b.map('f', front)
    for y in (3, 6, 9):
        b.hline('f', y, 0, 2, 'O')
        b.hline('f', y, 5, 7, 'D')
    b.put('f', 3, 8, 'L')
    b.put('f', 4, 8, 'L')
    b.map('b', halves(['CcCC', 'CCcC', 'cCDD', 'CcDD', 'cDDd', 'CcDd', 'cDDd', 'DdDD', 'cDDd', 'DdDd', 'dDdd', 'dDdd'], ['AaAA', 'AAaA', 'aAAB', 'AaBB', 'aBBb', 'AaBb', 'aBBb', 'BbBB', 'aBBb', 'BbBb', 'bBbb', 'bBbb']))
    b.map('r', ['IiAA'] + ['AAaA', 'AaaB', 'AaBB', 'aaBB', 'AaBb', 'AaBb', 'aBBb', 'IiBB', 'AAaB'] + ['IiBb', 'bBbb'])
    b.map('l', ['IiCC'] + ['CCcC', 'CcCD', 'cCDD', 'cCDD', 'CcDd', 'CcDd', 'cDDd', 'IiDD', 'CcDD'] + ['IiDd', 'dDdd'])
    b.map('t', ['IiIiIiIi', 'AAaACCcC', 'AaaACccC', 'bBbbdDdd'])
    a = s.arm
    a.shade('rime')
    for face in 'frbl':
        a.map(face, ['IiII', 'AAaA', 'AaaB', 'AaBB', 'IiIi', 'CcCC', 'CccD', 'cCDD', 'cDDd', 'IiIi', 'DdDd', 'dDdd'])
    a.map('t', ['IiII', 'AAaA', 'AaaB', 'bBbb'])
    w = s.waist
    w.shade('rime')
    for face in 'fb':
        w.map(face, seam(halves(['IiIi', 'AaAA', 'AAaB', 'aaBB', 'AaBb', 'bBbb'], ['IiIi', 'CcCC', 'CCcD', 'ccDD', 'CcDd', 'dDdd']), 3), y=6)
    w.map('r', ['IiIi', 'AaAA', 'AAaB', 'aaBB', 'AaBb', 'bBbb'], y=6)
    w.map('l', ['IiIi', 'CcCC', 'CCcD', 'ccDD', 'CcDd', 'dDdd'], y=6)
    g = s.leg
    g.shade('rime')
    for face in 'frbl':
        g.map(face, ['AAaC', 'AaaC', 'IiII', 'AaBD', 'AaBD', 'AaBD', 'IiII', 'aBBD', 'aBBd', 'IiII', 'bBdD', 'bbdd'])
    f = s.foot
    f.shade('rime')
    for face in 'frbl':
        f.map(face, ['IiII', 'AaCc', 'AaCc', 'IiII', 'bBdD', 'bbdd'], y=6)
    f.map('f', ['IiII', 'AaCc', 'JJJJ', 'IiII', 'bBdD', 'bbdd'], y=6)
    f.map('u', ['OOOO', 'OBDO', 'OBDO', 'OOOO'])


# Who is still out there.

@humanoid('seamline_squeezed')
def squeezed(s):
    """A crewman pressed flat: a smock of grey plates laid in courses, a head with a slab on each side and one on top, and a wide mouth drawn in a line."""
    s.ramp('plate', ['B8B4B0', '8C8884', '62605E', '3C3A3A'], 'PpqQ')
    s.ramp('skin', ['E0B8A0', 'BC9078', '8C6450'], 'HhK')
    s.ramp('rust', ['C8683C', '94441E', '5C2810'], 'RrX')
    s.cover('plate')
    for y in range(1, 11, 2):
        s.body.hline('f', y, 0, 7, 'p').hline('f', y + 1, 0, 7, 'q')
    s.body.rect('f', 3, 0, 4, 11, 'X')
    s.arm.shade('plate', tone=1)
    s.leg.shade('plate', tone=2)
    s.leg.rect('f', 0, 5, 3, 6, 'Q')
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 2, 4, 'K').rect('f', 5, 3, 6, 4, 'K').hline('f', 6, 1, 6, 'K')
    k = s.kit
    k.at(0, 4.6, 0, 10.6, 1.2, 9.6, '8C8884')
    k.at(-5.4, 0, 0, 1.0, 8.8, 9.6, '62605E')
    k.at(5.4, 0, 0, 1.0, 8.8, 9.6, '62605E')
    k.at(0, 5.6, 0, 6.0, 0.8, 5.0, 'C8683C')
    k.at(-4.2, -2.4, 4.8, 2.0, 1.6, 0.8, 'C8683C')


@humanoid('seamline_underhang')
def underhang(s):
    """Something that hangs from the roof side: pale and cold, with a long beard of icicles that points down and a collar of short ones."""
    s.ramp('rime', ['F6FCFF', 'D2E8F4', '9CC0DA', '5E88A8'], 'AaBb')
    s.ramp('skin', ['DCE8F0', 'AEC4D4', '7C98AE'], 'HhK')
    s.ramp('dark', ['3C4658', '262E3E', '161C28'], 'DdX')
    s.cover('rime')
    s.body.rect('f', 0, 0, 7, 2, 'D')
    for x in (1, 3, 5):
        s.body.vline('f', x, 3, 10, 'B')
    s.arm.shade('rime', tone=1)
    s.leg.shade('dark', tone=1)
    s.head.shade('skin')
    s.head.rect('f', 1, 2, 2, 3, 'X').rect('f', 5, 2, 6, 3, 'X').hline('f', 6, 2, 5, 'K')
    k = s.kit
    k.at(0, -5.4, -3.4, 4.0, 6.0, 1.6, 'D2E8F4')
    k.at(0, -9.6, -3.4, 2.0, 3.2, 1.2, 'F6FCFF')
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
        k.at(x, -5.0, 3.4, 1.4, 2.4 + (i % 2) * 1.6, 1.4, '9CC0DA')
    k.at(0, 4.4, 0, 9.4, 1.8, 9.4, '9CC0DA')


@humanoid('seamline_shear')
def shear(s):
    """The one that cuts the ground: a red coat, a face split white and black down the middle and two long blades worn upright at the shoulders like a pair of open shears."""
    s.ramp('coat', ['E88858', 'C05C34', '8C3820', '5A200E'], 'CcdD')
    s.ramp('white', ['FFFFFF', 'E4E0DC', 'B4AEAA'], 'SsZ')
    s.ramp('dark', ['3A3A44', '22222A', '12121A'], 'NnX')
    s.cover('coat')
    s.body.vline('f', 3, 0, 11, 'S').vline('f', 4, 0, 11, 'N')
    s.body.rect('f', 0, 5, 7, 5, 'D')
    s.arm.shade('coat', tone=1)
    s.leg.shade('dark', tone=1)
    s.head.shade('white')
    s.head.rect('f', 4, 0, 7, 7, 'N').rect('f', 1, 3, 2, 4, 'X').rect('f', 5, 3, 6, 4, 'S').hline('f', 6, 1, 6, 'D')
    k = s.kit
    for sign, tone in ((-1, 'E4E0DC'), (1, '3A3A44')):
        k.at(sign * 5.4, 3.0, 1.0, 1.4, 11.0, 2.2, tone, rot=('z', sign * -12))
    k.at(0, 4.6, 0, 9.0, 1.2, 9.0, '8C3820')


# The places are drawn in places_seamline.py. Everything there was built twice, once on the floor and once on the ceiling.
import places_seamline  # noqa: E402

places_seamline.draw(c)
