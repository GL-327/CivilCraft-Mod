"""Copy F8, Closedown: the dot left when the set was switched off. Black glass lit by one white dot in the sky, with what was on burnt faintly into the land."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f8')
c.world(sky=0x020306, fog=0x05070C, fog_start=16, fog_end=260, sun_at=24, daylight=0.34, stars=0.0, sunlight=0xE8F4FF, light=0x0C1016, block_light=0xD8F0FF,
        music='minecraft:music.game', mood='minecraft:ambient.cave', particle='white_ash', chance=0.003)
c.biome('blank_field', grass=0x182028, water=0x0A1218, sky=0x020306, fog=0x05070C, particle='white_ash', chance=0.004, temp=0.3)
c.biome('burnt_bands', grass=0x2A3040, water=0x0A1218, sky=0x04050A, fog=0x080A12, particle='electric_spark', chance=0.0015, temp=0.4)
c.biome('torn_picture', grass=0x303840, water=0x0A1218, sky=0x030408, fog=0x06080C, fog_end=200, particle='white_ash', chance=0.008, temp=0.2)
c.biome('chair_rows', grass=0x241C20, water=0x0A1218, sky=0x040306, fog=0x08060A, particle='ash', chance=0.003, temp=0.35)

c.ground('closedown_dark_glass', 'speckle', 0x0E1218, accent=0x1E2A38, second=0x06080C)
c.ground('closedown_afterglow', 'dots', 0x5E9A8C, accent=0xD8FFF0, second=0x3A6A60)
c.ground('closedown_burn_warm', 'strata', 0x8A4A24, accent=0xE8B848, second=0xB83A30)
c.ground('closedown_burn_cool', 'strata', 0x28407A, accent=0x48A0DC, second=0x7A3A9C)
c.ore('closedown_dotsilver', 0xE8F0F8, 'bead', 'beads', 'bead', host='closedown_dark_glass')
c.ore('closedown_burnstone', 0xD8643A, 'flake', 'crust', 'cube', host='closedown_burn_cool')
c.ore('closedown_humcopper', 0xD8884A, 'wire', 'curl', 'coil', host='closedown_dark_glass')
c.ore('closedown_tubeglass', 0x7AE0D8, 'ring', 'shards', 'gem', host='closedown_afterglow')
c.icon('closedown_standby_light', 0xC8CCD0, ['', '', '', '', '.....3333', '....311113', '...31122113', '..3112rr2113', '..3112RR2113', '..3112rr2113', '...31122113', '....311113', '.....3333', '....3k33k3', '....k....k'],
       r=0xFF3A2A, R=0xFF9A80, k=0x20242A)
c.food('closedown_late_supper', 'bowl', 0xD8C8A8, a=0xC8884A, b=0xE8D8A0, c=0x8A5A30)
c.food('closedown_cold_cocoa', 'flask', 0x7A5A44, a=0x5A3A2A, b=0xA8886A, c=0x3A2418)

black = c.mat('cf08_black', 'enamel', 0x14161C)
grey = c.mat('cf08_grey', 'enamel', 0x9AA0A8)
plastic = c.mat('cf08_plastic', 'enamel', 0xC8C0A8)
silver = c.mat('cf08_silver', 'metal', 0xC8D0D8)
red = c.mat('cf08_red', 'enamel', 0xD83A30)
cable = c.mat('cf08_cable', 'satin', 0x22262C)
copper = c.mat('cf08_copper', 'metal', 0xD8884A)
glass = c.mat('cf08_glass', 'crystal', 0x7AE0D8)
dot = c.mat('cf08_dot', 'energy', 0xE8F4FF)
BARS = [c.mat('cf08_bar%d' % i, 'enamel', col) for i, col in enumerate((0xD8D8D8, 0xD8C83C, 0x3CC8D8, 0x3CD850, 0xD83CD0, 0xD83C3C, 0x3C48D8))]


@model('closedown_off_switch', grip=(8, 1))
def off_switch(m):
    """A broad black plate with a grey rocker pressed into it and one red lamp at the tip. The guard is a switch plate and the grip is the beige of an old set."""
    haft(m, -6, 5, 1.9, 'wood_dark_oak', plastic, [(-5, -2)], cap=plastic)
    m.box(4.6, 5, 6.4, 11.4, 7.4, 9.6, grey)
    m.box(4.0, 7.4, 7.2, 12.0, 30, 8.8, plastic)
    m.box(5.0, 9, 6.7, 11.0, 19, 7.2, black)
    m.box(5.0, 19.4, 8.8, 11.0, 28, 9.3, black)
    m.box(5.6, 30, 7.5, 10.4, 31.6, 8.5, plastic)
    for y in (11, 14, 17):
        m.box(5.6, y, 6.55, 10.4, y + 0.5, 6.75, grey)
    m.box(7.2, 28.4, 6.8, 8.8, 30, 7.3, red, glow=True)


@model('closedown_contrast_dial', grip=(8, 1), motion='dagger')
def contrast_dial(m):
    """A knurled wheel for a guard with a short blade where the numbers stop and a white tick on the rim."""
    haft(m, -5, 3, 1.6, 'wood_dark_oak', plastic, [(-4, -1)], cap=plastic)
    m.ring(8, 5, 3.6, 1.1, 2.4, grey, segs=14)
    for i in range(12):
        a = math.radians(i * 30)
        m.box(8 + math.cos(a) * 3.9 - 0.3, 5 + math.sin(a) * 3.9 - 0.3, 6.8, 8 + math.cos(a) * 3.9 + 0.3, 5 + math.sin(a) * 3.9 + 0.3, 9.2, black)
    m.box(7.7, 7.6, 6.7, 8.3, 9.2, 9.3, dot, glow=True)
    for i in range(10):
        w = 2.4 * (1 - (i / 10) ** 1.4) + 0.3
        m.box(8 - w, 8 + i * 2.2, 7.4, 8 + w, 10.4 + i * 2.2, 8.6, silver)
    m.box(7.7, 9, 8.6, 8.3, 28, 8.8, black)


@model('closedown_rabbit_ears', grip=(8, 6), motion='polearm')
def rabbit_ears(m):
    """Two thin telescopic rods in a V on a heavy black base, each ending in a small bright bead, with a bend in one where somebody tried to improve the picture."""
    m.box(3.4, -9, 6.6, 12.6, -7, 9.4, black)
    m.rod(8, -7, 19, 1.8, 'wood_dark_oak')
    for y in (-1, 5, 11):
        m.rod(8, y, y + 1.2, 2.6, plastic)
    m.box(6.2, 19, 6.8, 9.8, 22, 9.2, black)
    m.crystal(8, 22, 30, 0.8, silver, tip=0.0, lean=-5.5, facets=4)
    m.crystal(8, 22, 29, 0.7, silver, tip=0.0, lean=4.5, facets=4)
    m.box(1.7, 29.2, 7.5, 3.3, 30.8, 8.5, dot, glow=True)
    m.box(11.7, 28.2, 7.5, 13.3, 29.8, 8.5, dot, glow=True)


@model('closedown_mains_axe', grip=(8, 0), motion='axe')
def mains_axe(m):
    """A fire axe in red enamel with a pick on the back, and the mains cable wound round the haft down to a plug that has not been put back."""
    haft(m, -8, 16, 1.8, 'wood_dark_oak', plastic, [(-7, -3), (6, 9)], cap=black)
    m.box(6.2, 15, 6.6, 9.8, 18, 9.4, silver)
    m.box(8.6, 16, 7.2, 15.5, 27, 8.8, red)
    m.box(14.5, 17, 7.0, 16.5, 25, 9.0, silver)
    m.box(2.0, 19, 7.4, 6.2, 21, 8.6, silver)
    m.box(0.6, 18.4, 7.5, 2.4, 20.4, 8.5, silver)
    m.arc(8, 2, 3.2, 0, 300, 0.7, 0.8, cable)
    m.box(10.4, -11, 7, 13.6, -6, 9, black)
    m.box(11.0, -13, 7.3, 11.6, -11, 7.7, silver)
    m.box(12.4, -13, 7.3, 13.0, -11, 7.7, silver)
    m.mirror_x()


@model('closedown_remote', grip=(8, 0), motion='staff')
def remote(m):
    """A remote control grown to staff length: forty small buttons, a red one that works and a clear window at the tip that is always a little lit."""
    haft(m, -10, 0, 1.5, 'wood_dark_oak', plastic, [(-9, -4)], cap=plastic)
    m.box(5.0, 0, 6.8, 11.0, 28, 9.2, black)
    for r in range(6):
        for col in range(2):
            m.box(5.7 + col * 2.8, 2.4 + r * 3.0, 6.55, 7.5 + col * 2.8, 4.2 + r * 3.0, 6.85, grey if (r + col) % 2 else plastic)
    m.box(7.2, 21.8, 6.55, 8.8, 23.4, 6.85, red, glow=True)
    m.box(5.6, 25, 6.6, 10.4, 27, 6.9, BARS[2])
    m.box(6.2, 28, 7.5, 9.8, 29.4, 8.5, glass, glow=True)
    m.crystal(8, 29.4, 31.4, 0.8, dot, tip=0.2, facets=4)


pickaxe('closedown_tube_pick', glass, 'wood_dark_oak', black, accent=silver, glow=dot, length=22, style='mattock')
toolaxe('closedown_cable_chopper', 'steel', 'wood_dark_oak', cable, accent=red, length=21, style='broad')
shovel('closedown_ash_scoop', black, 'wood_dark_oak', grey, length=24, style='scoop')
hoe('closedown_raster_rake', silver, 'wood_dark_oak', black, accent=grey, length=24, style='scythe')
fishing_rod('closedown_aerial_rod', 'wood_dark_oak', cable, silver, accent=grey, length=36, style='reel')


@model('closedown_spare_fuse', kind='block')
def spare_fuse(m):
    m.box(2.6, 6, 7, 13.4, 10, 9, glass)
    m.box(1.4, 5.4, 6.6, 3.2, 10.6, 9.4, silver)
    m.box(12.8, 5.4, 6.6, 14.6, 10.6, 9.4, silver)
    m.box(3.4, 7.8, 7.6, 12.6, 8.2, 8.4, copper)
    m.box(7.2, 7.6, 7.4, 8.8, 8.4, 8.6, dot, glow=True)


@model('closedown_tuning_ring', kind='block')
def tuning_ring(m):
    m.cone(8, 1, 5.5, 5.4, 4.6, black, steps=3, facets=16)
    m.cone(8, 5.5, 6.4, 4.8, 4.8, grey, steps=1, facets=16)
    m.box(7.6, 6.4, 5, 8.4, 7, 8.6, dot, glow=True)
    for i in range(10):
        a = math.radians(i * 36)
        m.box(8 + math.cos(a) * 5.2 - 0.3, 2.4, 8 + math.sin(a) * 5.2 - 0.3, 8 + math.cos(a) * 5.2 + 0.3, 4.6, 8 + math.sin(a) * 5.2 + 0.3, grey)


@model('closedown_vertical_hold', kind='block')
def vertical_hold(m):
    m.cone(8, 1, 3, 6, 5.4, plastic, steps=2, facets=12)
    m.cone(8, 3, 9, 3.6, 3.0, black, steps=3, facets=12)
    m.box(4.4, 9, 7.2, 11.6, 11, 8.8, black)
    m.box(7.5, 9.2, 5.8, 8.5, 10.6, 8.2, red, glow=True)
    for i in range(7):
        m.box(3 + i * 1.7, 2.0, 2.4, 3.9 + i * 1.7, 2.4, 3.2, BARS[i])


@model('closedown_tube_helmet', kind='worn', gui=ICON_VIEW)
def tube_helmet(m):
    """A television for a head: a beige case, a curved dark screen over the face with a faint burnt in picture, a knob at each temple and a cord out of the back."""
    m.box(0.2, 2.4, 0.2, 15.8, 14.6, 15.8, plastic)
    m.box(1.4, 3.6, -0.2, 14.6, 13.4, 0.6, black)
    m.box(2.2, 4.4, -0.3, 13.8, 12.6, 0.2, glass)
    for i, mat in enumerate(BARS):
        m.box(2.6 + i * 1.5, 8.0, -0.4, 4.0 + i * 1.5, 11.6, -0.1, mat)
    m.box(7.2, 5.0, -0.5, 8.8, 5.6, -0.2, dot, glow=True)
    m.box(14.8, 6, 3, 16.4, 8.4, 5.2, grey)
    m.box(-0.4, 6, 3, 1.2, 8.4, 5.2, grey)
    m.box(4, 14.6, 5, 12, 16.2, 11, plastic)
    m.crystal(8, 16, 24, 0.7, silver, tip=0.0, lean=-4, facets=4)
    m.crystal(8, 16, 23, 0.7, silver, tip=0.0, lean=4, facets=4)
    m.box(7.2, 6, 15.8, 8.8, 9, 17.4, cable)


@model('closedown_tube_chestplate', kind='worn', gui=ICON_VIEW)
def tube_chestplate(m):
    """A screen worn across the chest in a beige bezel with the burnt in bars faint on it, a speaker grille on each shoulder and a cord down the back."""
    m.box(3.4, 2.6, 4.0, 12.6, 13.4, 5.4, plastic)
    m.box(4.2, 3.6, 3.7, 11.8, 12.4, 4.3, black)
    for i, mat in enumerate(BARS):
        m.box(4.4 + i * 1.05, 6.0, 3.6, 5.5 + i * 1.05, 11.2, 3.9, mat)
    m.box(6.6, 4.0, 3.6, 9.4, 5.0, 3.9, dot, glow=True)
    m.box(4.2, 2.6, 5.4, 11.8, 12.6, 10.6, black)
    for x0, x1 in ((0.2, 4.4), (11.6, 15.8)):
        m.box(x0, 10.6, 4.8, x1, 12.8, 11.2, plastic)
        for k in range(4):
            m.box(x0 + 0.5, 10.9 + k * 0.5, 4.6, x1 - 0.5, 11.1 + k * 0.5, 4.8, black)
    m.box(7.4, 1, 10.6, 8.6, 13, 11.4, cable)
    m.box(6.4, -1, 10.4, 9.6, 1, 11.6, black)


icons('closedown_tube', pieces=('leggings', 'boots'), main=black, trim=plastic, dark=cable, accent=silver, lit=dot, legs='wraps', boots='boots')


@armor('closedown_tube')
def tube(s):
    """A set for a head with a dark screen and a faint picture on it, a bezelled screen across the chest, wrapped cable on the limbs and a long cord from the back that
    ends in a plug that drags."""
    s.ramp('glass', ['34505E', '1E3240', '101C28', '080E16'], 'GgkK')
    s.ramp('bezel', ['E4DCC4', 'C8C0A8', '9C9480', '6C6858'], 'BbXx')
    s.ramp('cord', ['4A4E58', '2E323A', '181A20'], 'CcD')
    s.dot('1', 0x6A6A6A)
    s.dot('2', 0x6A6420)
    s.dot('3', 0x20606A)
    s.dot('4', 0x206A30)
    s.dot('5', 0x6A2068)
    s.dot('6', 0x6A2020)
    s.dot('7', 0x20286A)
    s.dot('L', 0xE8F4FF)

    h = s.head
    h.shade('bezel')
    h.map('f', ['BbBBbBbX', 'bGGGGGGX', 'bG1234GX', 'bG1234GX', 'bG5677GX', 'bGkGGkGX', 'bGGLGGGX', 'XbXbbXbX'])
    h.map('r', ['BbBBbBbX', 'bBBBBBbX', 'BbBLBbBX', 'bBBBBBbX', 'BbBBBbBX', 'bBBBBBbX', 'BbBBbBbX', 'XbXbbXbX'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['BbBBbBbX', 'bCcCcCcX', 'bcDcDcDX', 'bCcCcCcX', 'bcDcDcDX', 'bCcCcCcX', 'BbBBbBbX', 'XbXbbXbX'])
    h.map('t', ['BbBBbBbX', 'bBBBBBbX', 'bBbbbbBX', 'bBbXXbBX', 'bBbXXbBX', 'bBbbbbBX', 'bBBBBBbX', 'XbXbbXbX'])

    b = s.body
    b.shade('bezel')
    b.map('f', ['BbBBbBbX', 'bGGGGGGX', 'bG1234GX', 'bG1234GX', 'bG5677GX', 'bGGGGGGX', 'bGkGGkGX', 'BbBBbBbX', 'bBLBbBBX', 'CcCCccCD', 'DcDCCcDc', 'DDcDDcDD'])
    b.map('b', ['BbBBbBbX', 'bCcCcCcX', 'bcDcDcDX', 'bCcCDcCX', 'bcDcCcDX', 'bCcCcCcX', 'bcDcDcDX', 'bCcCcCcX', 'BbBBbBbX', 'CcCCccCD', 'DcDCCcDc', 'DDcDDcDD'])
    for face in 'rl':
        b.map(face, ['BbbX', 'bGGX', 'bGGX', 'bGGX', 'BbbX', 'bbBX', 'BbbX', 'bbBX', 'BbbX', 'CccD', 'cDcD', 'DDDD'])
    b.map('t', ['BbBBbBbX', 'bBBBBBbX', 'bBBBBBbX', 'XbXbbXbX'])
    a = s.arm
    a.shade('bezel')
    for face in 'frbl':
        a.map(face, ['BbbX', 'bGGX', 'bGGX', 'BbbX', 'bBBX', 'CccD', 'cDcD', 'CccD', 'cDcD', 'CccD', 'cDcD', 'DDDD'])
    a.map('t', ['BbbX', 'bBBX', 'bBBX', 'XbbX'])
    w = s.waist
    w.shade('cord')
    for face in 'fb':
        w.map(face, ['CcCCccCD', 'DcDCCcDc', 'CcCCccCD', 'BbBBbBbX', 'bBLBbBBX', 'XbXbbXbX'], y=6)
    for face in 'rl':
        w.map(face, ['CccD', 'cDcD', 'CccD', 'BbbX', 'bBBX', 'XbbX'], y=6)
    g = s.leg
    g.shade('cord')
    for face in 'frbl':
        g.map(face, ['CccD', 'cDcD', 'CccD', 'cDcD', 'CccD', 'cDcD', 'CccD', 'cDcD', 'CccD', 'BbbX', 'bBBX', 'XbbX'])
    f = s.foot
    f.shade('bezel')
    for face in 'frbl':
        f.map(face, ['BbbX', 'bBBX', 'CccD', 'cDcD', 'CccD', 'DDDD'], y=6)
    f.map('f', ['BbbX', 'bBBX', 'CLLD', 'cDcD', 'CccD', 'DDDD'], y=6)
    f.map('u', ['DDDD', 'DccD', 'DccD', 'DDDD'])

    # The cord: one thin line down the back with a loop every few rows and a plug at the end that trails behind.
    rows = []
    for y in range(20):
        row = ''
        for x in range(10):
            on = x in (4, 5) or y < 2 or (y % 5 == 2 and 3 <= x <= 6) or (y >= 16 and 3 <= x <= 6)
            row += '#' if on else '.'
        rows.append(row)
    copykit.armor_tool.WING_SHAPES['closedown_cord'] = rows
    wings(s, 'cord', 'closedown_cord', lining='cord', edge='cord')
    k = s.wing
    for y in range(16, 20):
        k.put('b', 4, y, 'B')
        k.put('b', 5, y, 'b')
    k.put('b', 3, 18, 'X')
    k.put('b', 6, 18, 'X')


# Who is still out there.

@humanoid('closedown_afterimage')
def afterimage(s):
    """A person burnt into the glass: too bright, with the dark scan lines still across it and nothing where the face should be."""
    s.ramp('lit', ['FFFFFF', 'D8F0FF', 'A0C8E8', '5C7890'], 'WwvV')
    s.ramp('line', ['283848', '182430', '0C1420'], 'LlQ')
    s.cover('lit')
    for part in (s.body, s.arm, s.leg):
        part.shade('lit')
        for y in (1, 3, 5, 7, 9, 11):
            part.hline('f', y, 0, 7 if part is s.body else 3, 'l')
    s.head.shade('lit')
    s.head.rect('f', 1, 3, 7, 5, 'L')
    s.head.hline('f', 6, 2, 6, 'Q')
    k = s.kit
    k.at(0, 0, 4.4, 10, 10, 0.5, '2A4A5C')


@humanoid('closedown_watcher')
def watcher(s):
    """One of the ones who sat and watched: a grey suit, a television for a head with two bars where the eyes were and rabbit ears that have been bent."""
    s.ramp('suit', ['8C8C94', '6A6A72', '484850', '2C2C34'], 'SsUu')
    s.ramp('case', ['D8D0B8', 'B4AC94', '8A8470'], 'CcX')
    s.cover('suit')
    s.body.shade('suit')
    s.body.rect('f', 3, 0, 5, 11, 'u')
    s.arm.shade('suit', tone=1)
    s.leg.shade('suit', tone=2)
    s.head.shade('case')
    s.head.rect('f', 1, 1, 7, 7, 'u')
    s.head.rect('f', 2, 3, 3, 5, 'C')
    s.head.rect('f', 5, 3, 6, 5, 'C')
    k = s.kit
    k.at(0, 0, 0, 9.4, 9.4, 9.4, 'B4AC94')
    k.at(-2.4, 6.5, 0, 0.5, 6, 0.5, 'C8D0D8', rot=('z', 24))
    k.at(2.4, 6.5, 0, 0.5, 6, 0.5, 'C8D0D8', rot=('z', -10))


@humanoid('closedown_dimmer')
def dimmer(s):
    """The one who turns the light down: a long dark coat and a blank round plate for a face with a single white pointer and a tick for every setting."""
    s.ramp('coat', ['3A3E48', '262A32', '161820', '0A0C10'], 'AaBb')
    s.ramp('plate', ['E4E0D0', 'B8B4A4', '8A8678'], 'PpQ')
    s.cover('coat')
    s.body.shade('coat')
    s.body.rect('f', 3, 1, 5, 11, 'b')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('plate')
    s.head.rect('f', 3, 1, 5, 4, 'Q')
    s.head.hline('f', 5, 1, 7, 'p')
    k = s.kit
    k.at(0, 0, 4.6, 7.4, 7.4, 0.8, 'D8D4C4')
    k.at(0, 1.4, 5.1, 0.8, 3.2, 0.5, '14161C')
    k.at(0, 6.2, 0, 11, 1.2, 11, '262A32')


# Where they were. A floor is at y 0 and people stand at y 1.

COMMON = dict(glass='cc:closedown_dark_glass', glow='cc:closedown_afterglow', warm='cc:closedown_burn_warm', cool='cc:closedown_burn_cool', black='black_concrete',
              dgrey='gray_concrete', lgrey='light_gray_concrete', white='white_concrete', cream='smooth_sandstone', tint='tinted_glass', pane='black_stained_glass',
              blue='light_blue_stained_glass', lamp='sea_lantern', rod='lightning_rod', bars='iron_bars', copper='copper_block', cut='cut_copper', chain='iron_chain',
              wood='dark_oak_planks', wslab='dark_oak_slab[type=bottom]', seatw='dark_oak_stairs[facing=west]', seate='dark_oak_stairs[facing=east]', red='red_wool',
              redc='red_carpet', brown='brown_wool', gcarpet='gray_carpet', blackc='black_carpet', ladder='ladder[facing=east]', end='end_rod[facing=up]',
              b1='white_concrete', b2='yellow_concrete', b3='cyan_concrete', b4='lime_concrete', b5='magenta_concrete', b6='red_concrete', b7='blue_concrete',
              iron='iron_block', dark='black_stained_glass', shelf='chiseled_bookshelf[facing=west]', hang='lantern[hanging=true]', lantern='lantern')
BAR_ROLES = ['b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b7']


def armchair(b, x, y, z, facing='east'):
    """An armchair of red wool with its back to one side: it faces the way the dot is."""
    back = -1 if facing == 'east' else 1
    b.fill(x, y, z - 1, x - back, y, z + 1, 'red')
    b.fill(x + back, y, z - 1, x + back, y + 2, z + 1, 'red')
    b.fill(x, y + 1, z - 1, x, y + 1, z - 1, 'brown').fill(x, y + 1, z + 1, x, y + 1, z + 1, 'brown')


sofas = c.build('closedown_sofa_row', (33, 13, 21), 'a viewing room with the sofas still in a row facing the dead set: there is a dent in every cushion and the set has been off for longer than the dents have been there',
                **COMMON)
sofas.fill(0, 0, 0, 32, 0, 20, ['glass', 'glass', 'gcarpet'])
sofas.walls(0, 1, 0, 32, 9, 20, ['black', 'dgrey', 'black'])
sofas.fill(1, 10, 1, 31, 10, 19, ['dgrey', 'black'])
sofas.fill(14, 10, 6, 18, 10, 14, 'air')
sofas.fill(14, 1, 0, 18, 4, 0, 'air').fill(0, 1, 8, 0, 4, 12, 'air')
sofas.fill(32, 1, 3, 32, 8, 17, 'black')
sofas.fill(32, 2, 5, 32, 7, 15, 'pane')
sofas.fill(31, 2, 5, 31, 7, 15, 'dark')
for z in (6, 8, 10, 12, 14):
    sofas.set(32, 4, z, 'glow') if z == 10 else None
sofas.set(32, 5, 10, 'lamp')
for row, x in enumerate((6, 12, 18)):
    for z0 in (4, 12):
        sofas.fill(x, 1, z0, x + 1, 1, z0 + 4, 'red')
        sofas.fill(x - 1, 1, z0, x - 1, 3, z0 + 4, 'red')
        sofas.fill(x, 2, z0, x, 2, z0 + 4, 'redc') if row == 0 else None
        sofas.set(x, 1, z0 + 2, 'brown')
sofas.fill(23, 1, 9, 25, 1, 11, 'wood').fill(23, 2, 9, 25, 2, 11, 'wslab')
sofas.set(24, 3, 10, 'lantern')
sofas.fill(2, 1, 2, 3, 1, 3, 'cream')
sofas.set(2, 2, 2, 'lantern').set(30, 2, 18, 'lantern')
sofas.line((4, 10, 4), (4, 12, 4), 'rod')
sofas.line((28, 10, 16), (28, 12, 16), 'rod')
sofas.decay(0.05, roles=['black', 'dgrey'], keep=3)
sofas.litter(2, 2, 30, 18, 'blackc', 0.04)
sofas.loot(26, 1, 3, 'west').loot(4, 1, 17, 'east', kind='barrel')
sofas.note(24, 3, 10, 'Viewing Log', 'Seven in. Sat in the usual seats. The set was already off. We watched it anyway.',
           'Somebody always sits in the end seat and nobody has been seen to arrive in it. The cushion keeps its dent for about a minute after you look away.', facing='west')

aerial = c.build('closedown_aerial', (23, 58, 23), 'the aerial on the roof of something that is gone: it is still pointing at a channel and has been for a very long time',
                 **COMMON)
aerial.fill(0, 0, 0, 22, 0, 22, ['glass', 'glass', 'dgrey'])
aerial.disc(11, 0, 11, 9.5, ['dgrey', 'black'])
aerial.tower(11, 1, 40, 11, 5.5, ['lgrey', 'dgrey', 'black'], inside='air')
for y in range(3, 40, 6):
    aerial.disc(11, y, 11, 5.5, 'bars', inner=4.4)
    aerial.set(5, y + 1, 11, 'air').set(17, y + 1, 11, 'air')
for y in range(1, 41):
    aerial.set(7, y, 11, 'ladder')
aerial.fill(11, 1, 5, 11, 4, 5, 'air').fill(10, 1, 5, 12, 3, 5, 'air')
aerial.disc(11, 40, 11, 8.5, ['dgrey', 'black'])
aerial.disc(11, 41, 11, 8.5, 'bars', inner=7.5)
aerial.fill(7, 40, 11, 7, 40, 11, 'air').set(7, 41, 11, 'air')
aerial.line((11, 41, 11), (11, 56, 11), 'rod')
for dy, span in ((46, 8), (50, 6), (53, 4)):
    aerial.line((11 - span, dy, 11), (11 + span, dy, 11), 'iron')
    aerial.line((11, dy, 11 - span), (11, dy, 11 + span), 'iron') if dy == 46 else None
aerial.set(11, 57, 11, 'end')
for corner in ((1, 1), (21, 1), (1, 21), (21, 21)):
    aerial.line((11, 40, 11), (corner[0], 1, corner[1]), 'chain')
aerial.arc(11, 44, 11, 7, 20, 160, 'copper', axis='x', thick=0)
aerial.set(10, 41, 10, 'lantern').set(12, 41, 12, 'lantern').set(8, 41, 14, 'lantern')
aerial.decay(0.05, roles=['bars', 'dgrey'], keep=2)
aerial.loot(14, 41, 8, 'west')
aerial.note(9, 41, 11, 'Mast Log', 'Tuned. Tuned again. We turned it a quarter and the picture did not change. We turned it back and the picture did not change.',
            'There is a signal. It is the same signal at every angle. It says to wait.', facing='east')

shop = c.build('closedown_shopfront', (37, 14, 27), 'a shop that sold sets, with every one of them in the window and every one showing the same dim bars: nobody has bought one, and the sign says closing down',
               **COMMON)
shop.fill(0, 0, 0, 36, 0, 26, ['glass', 'gcarpet', 'glass'])
shop.walls(0, 1, 0, 36, 10, 26, ['dgrey', 'black', 'dgrey'])
shop.fill(1, 11, 1, 35, 11, 25, ['black', 'dgrey'])
shop.fill(1, 1, 0, 35, 8, 0, 'tint')
shop.fill(16, 1, 0, 20, 4, 0, 'air')
for i, x in enumerate(range(3, 34, 6)):
    shop.fill(x, 1, 2, x + 3, 1, 5, 'wood')
    shop.fill(x, 2, 2, x + 3, 5, 5, 'cream')
    shop.fill(x + 1, 3, 2, x + 2, 4, 2, 'dark')
    shop.set(x + 1, 3, 2, BAR_ROLES[i % 7]).set(x + 2, 4, 2, BAR_ROLES[(i + 3) % 7])
for x in range(3, 34, 6):
    shop.fill(x, 1, 10, x + 3, 3, 12, 'wood')
    shop.fill(x, 4, 10, x + 3, 4, 12, 'cream')
    shop.fill(x + 1, 5, 10, x + 2, 6, 10, 'dark')
shop.fill(24, 1, 20, 34, 2, 22, 'wood')
shop.fill(24, 3, 20, 34, 3, 22, 'wslab')
shop.set(26, 4, 21, 'lantern').set(32, 4, 21, 'lantern')
shop.fill(2, 8, 24, 12, 9, 24, 'white')
shop.set(3, 9, 24, 'red').set(5, 9, 24, 'red')
shop.set(3, 1, 24, 'lantern').set(33, 1, 3, 'lantern').set(18, 9, 12, 'hang')
shop.fill(1, 1, 18, 3, 1, 25, 'glow')
shop.litter(2, 2, 34, 24, 'blackc', 0.03)
shop.decay(0.04, roles=['tint', 'dgrey'], keep=3)
shop.loot(33, 1, 24, 'west').loot(2, 1, 20, 'east', kind='barrel')
shop.note(30, 3, 21, 'Shop Book', 'Closing down. Everything must go. Everything has gone except the sets and the sets are not for sale.',
          'A man came in and asked for one that was off. We showed him all of them. He said they were all showing something.', facing='west')

room = c.build('closedown_front_room', (57, 24, 57), 'the room the Last Viewer sits in: seven bars of colour burnt across the floor and the one armchair left, facing the dot, with the way down behind it',
               **COMMON)
room.fill(0, 0, 0, 56, 0, 56, ['glass', 'glass', 'glow'])
room.disc(28, 0, 28, 27, 'dgrey')
for i in range(7):
    x0 = 6 + i * 6
    room.fill(x0, 0, 4, x0 + 4, 0, 52, 'warm' if i % 2 == 0 else 'cool')
room.disc(28, 0, 28, 27, 'glass', inner=21)
room.disc(28, 0, 28, 20.5, 'cool', inner=17)
room.disc(28, 0, 28, 4.5, 'glow')
room.tower(28, 1, 12, 28, 27, ['black', 'dgrey', 'black'], inside=None)
room.tower(28, 13, 14, 28, 27, 'tint', inside=None)
for ang in range(0, 360, 30):
    px, pz = round(28 + 27 * math.cos(math.radians(ang))), round(28 + 27 * math.sin(math.radians(ang)))
    room.fill(px, 1, pz, px, 12, pz, 'iron')
for ang in range(15, 360, 30):
    room.set(28 + 26 * math.cos(math.radians(ang)), 4, 28 + 26 * math.sin(math.radians(ang)), 'lamp')
room.fill(4, 1, 25, 6, 5, 31, 'air')
room.fill(1, 1, 24, 3, 5, 32, 'air')
room.fill(0, 1, 26, 1, 4, 30, 'air')
room.fill(52, 1, 24, 56, 5, 32, 'air')
room.fill(8, 0, 22, 14, 0, 34, 'dgrey')
room.fill(9, 1, 25, 13, 1, 31, 'wood')
room.fill(10, 2, 26, 12, 2, 30, 'cream')
armchair(room, 12, 3, 28)
room.set(8, 1, 22, 'lamp').set(8, 1, 34, 'lamp')
for z in (12, 44):
    room.fill(40, 1, z, 42, 3, z + 2, 'wood')
    room.fill(40, 4, z, 42, 4, z + 2, 'cream')
    room.fill(41, 5, z, 41, 6, z, 'dark')
room.litter(4, 4, 52, 52, 'blackc', 0.015)
room.loot(40, 5, 12, 'west').loot(40, 5, 44, 'west')
room.note(18, 1, 28, 'Front Room', 'Everyone who came in sat down. Then they stood up again, one at a time, and went and looked at the floor.',
          'The bars are not paint. They are what the set was showing when it was switched off. They are still showing it. We walked on them and felt very slightly watched.', facing='east')
room.lair((12, 4, 28), (3, 1, 28))

dead = c.build('closedown_dead_set', (47, 46, 47), 'the set itself, switched off: a case the size of a house with its dark screen facing the dot and one white point still sitting in the middle of the glass that the glass cannot get rid of',
               **COMMON)
dead.fill(0, 0, 0, 46, 0, 46, ['glass', 'glass', 'glow'])
dead.disc(23, 0, 23, 22, 'dgrey')
dead.fill(5, 1, 6, 41, 2, 38, 'black')
dead.room(7, 3, 8, 39, 31, 36, 'cream', inside='air')
dead.fill(9, 3, 10, 37, 3, 34, 'gcarpet')
dead.fill(11, 7, 8, 35, 27, 8, 'pane')
for x in range(13, 34, 4):
    dead.fill(x, 7, 9, x, 27, 9, 'dark')
dead.fill(22, 16, 8, 24, 18, 8, 'glow')
dead.set(23, 17, 8, 'lamp')
for i in range(7):
    dead.fill(11 + i * 3, 4, 7, 12 + i * 3, 5, 7, BAR_ROLES[i])
dead.fill(7, 31, 8, 39, 32, 36, 'cream')
dead.tower(23, 4, 30, 23, 5, 'iron', inside='air')
dead.ball(23, 14, 23, 5, ['copper', 'cut'], hollow=1.2, squash=0.7)
for ang in range(0, 360, 60):
    dead.line((23, 14, 23), (23 + 12 * math.cos(math.radians(ang)), 28, 23 + 12 * math.sin(math.radians(ang))), 'chain')
dead.fill(21, 4, 36, 25, 9, 36, 'air')
dead.fill(21, 1, 37, 25, 3, 40, 'air')
dead.fill(20, 1, 37, 26, 1, 46, 'dgrey')
dead.set(12, 4, 12, 'lantern').set(34, 4, 12, 'lantern').set(12, 4, 32, 'lantern').set(34, 4, 32, 'lantern')
dead.fill(21, 4, 30, 25, 4, 33, 'wood')
dead.loot(14, 4, 30, 'north').loot(32, 4, 30, 'north', kind='barrel')
dead.note(23, 4, 14, 'Subject Record', 'Copy F-8. Subject: the dot left when the set in E-8 was switched off.',
          'This is where the light went. It does not warm anything and it will not go out. It is smaller every day we are here.',
          'We have asked the dot what it is the dot of. It says nothing. We have stopped asking.', facing='south')
dead.line((23, 32, 23), (12, 44, 23), 'iron')
dead.line((23, 32, 23), (35, 43, 23), 'iron')
dead.fill(23, 32, 23, 23, 33, 23, 'black')
for i in range(5):
    dead.fill(9 + i * 3, 33, 12, 10 + i * 3, 33, 12, 'black')
dead.zone('subject', 22, 4, 12, 24, 6, 16)

ring = c.build('closedown_ring_hole', (43, 14, 43), 'the place the next void took its subject from: a ring-shaped hole the size of a doorway where the dot does not reach, with a fine line of burnt colour pointing at it from every side',
               **COMMON)
ring.fill(0, 0, 0, 42, 0, 42, ['glass', 'glass', 'glow'])
ring.disc(21, 0, 21, 19, 'dgrey')
ring.disc(21, 1, 21, 16.5, 'black')
ring.disc(21, 2, 21, 16.5, 'black')
ring.disc(21, 3, 21, 16.5, 'black')
ring.disc(21, 4, 21, 15, 'dgrey')
for y in range(0, 5):
    ring.disc(21, y, 21, 9.4, 'air', inner=4.6)
ring.disc(21, 0, 21, 9.4, 'pane', inner=4.6)
ring.disc(21, 4, 21, 3.5, 'dgrey')
ring.disc(21, 3, 21, 3.5, 'dgrey')
for ang in range(0, 360, 45):
    px, pz = 21 + 15 * math.cos(math.radians(ang)), 21 + 15 * math.sin(math.radians(ang))
    ring.set(px, 5, pz, 'lantern')
for ang in range(0, 360, 90):
    dx, dz = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for j in range(17, 21):
        ring.set(21 + j * dx, 0, 21 + j * dz, 'warm' if ang % 180 == 0 else 'cool')
        ring.set(21 + j * dx + dz, 0, 21 + j * dz + dx, 'warm' if ang % 180 == 0 else 'cool')
for ang in range(20, 360, 40):
    ring.set(21 + 7 * math.cos(math.radians(ang)), 5, 21 + 7 * math.sin(math.radians(ang)), 'bars')
ring.fill(18, 1, 38, 24, 4, 38, 'dgrey').fill(18, 1, 39, 24, 3, 39, 'dgrey').fill(18, 1, 40, 24, 2, 40, 'dgrey').fill(18, 1, 41, 24, 1, 41, 'dgrey')
ring.loot(27, 5, 13, 'west', kind='barrel')
ring.note(21, 5, 24, 'Thin Point', 'Here. The dot does not light this. It is the size of the doorway and the shape of the doorway.',
          'Five hands down there was nothing near the mouth any more except the mouth. So the last copy took that. We did not like what that meant. We sat and watched the dot instead.', facing='south')
ring.zone('thin', 20, 0, 13, 22, 4, 15)

post = c.build('closedown_watch_post', (29, 13, 29), 'the post MFLUX left among the chairs: a ring of seats all tipped back to face the sky, a bed, a store and a bench, and a notice to say how big the dot was when they started',
               **COMMON)
post.use(bed='gray_bed[facing=north,part=foot]', bed2='gray_bed[facing=north,part=head]', bench='smithing_table', bench2='grindstone[face=floor,facing=north]')
post.fill(0, 0, 0, 28, 0, 28, ['glass', 'glass', 'glow'])
post.disc(14, 0, 14, 13, 'dgrey')
post.disc(14, 0, 14, 9.6, 'warm', inner=8.2)
post.disc(14, 0, 14, 4.2, 'cool')
for ang in range(0, 360, 36):
    x, z = 14 + 8.8 * math.cos(math.radians(ang)), 14 + 8.8 * math.sin(math.radians(ang))
    post.set(x, 1, z, 'red')
    post.set(14 + 9.8 * math.cos(math.radians(ang)), 1, 14 + 9.8 * math.sin(math.radians(ang)), 'red')
    post.set(14 + 9.8 * math.cos(math.radians(ang)), 2, 14 + 9.8 * math.sin(math.radians(ang)), 'brown')
post.set(14, 1, 14, 'lantern')
post.fill(2, 0, 20, 10, 0, 27, 'wood')
post.walls(2, 1, 20, 10, 4, 27, 'black')
post.fill(2, 5, 20, 10, 5, 27, 'dgrey')
post.fill(5, 1, 20, 7, 3, 20, 'air')
post.fill(3, 1, 21, 9, 4, 26, 'air')
post.set(9, 1, 25, 'bed').set(9, 1, 24, 'bed2')
post.set(4, 1, 22, 'bench').set(5, 1, 22, 'bench2')
post.set(8, 3, 21, 'lantern').set(4, 3, 25, 'lantern')
post.loot(3, 1, 25, 'east').loot(9, 1, 22, 'west', kind='barrel')
post.note(6, 1, 21, 'Field Post, F8', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
          'Sit in the chairs if you must. Face up. Do not count the dot. Somebody has put a tick on the glass for every day and the ticks are all a little smaller than the one before.', facing='south')
post.zone('post', 5, 1, 21, 7, 3, 23)
