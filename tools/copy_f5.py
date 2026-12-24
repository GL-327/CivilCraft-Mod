"""Copy F5, The Clicker: one hand tally counter, E-5. The ground is laid on four drums of numbers side by side, each hollow and ringed with flat faces, and a thumb the size of a cloud clicks the count up once a minute."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('f5')
c.world(sky=0x2A2A32, fog=0x48443A, clouds=0x6A6658, cloud_height=260, fog_end=300, sun_at=76, daylight=0.55, stars=0.4, sunlight=0xE8D8A8, light=0x2A2824,
        music='minecraft:music.game', particle='ash', chance=0.004)
c.biome('ones_wheel', grass=0x56525C, water=0x6A7080, sky=0x2A2A32, fog=0x48443A, particle='ash', chance=0.004, temp=0.5)
c.biome('tens_wheel', grass=0x6C6A60, water=0x6A7080, sky=0x30303A, fog=0x504C42, particle='white_ash', chance=0.004, temp=0.5)
c.biome('hundreds_wheel', grass=0x7A7050, water=0x6A7080, sky=0x34322E, fog=0x56503A, particle='end_rod', chance=0.002, temp=0.5)
c.biome('thousands_wheel', grass=0x70403A, water=0x6A7080, sky=0x2E2628, fog=0x4C3C38, particle='electric_spark', chance=0.003, temp=0.5)

c.ground('clicker_drum_face', 'speckle', 0x2C2A30, accent=0x56525C, second=0x14121A)
c.ground('clicker_numeral', 'print', 0xF0ECDC, accent=0xC8C2AC, second=0xFFFFF4)
c.ground('clicker_wheel_shell', 'plate', 0x7A7468, accent=0x5A564C, second=0x9A9484)
c.ground('clicker_ratchet_grit', 'sand', 0xB0A078, accent=0x8A7C58, second=0xD0C4A0)
c.ore('clicker_ninesilver', 0xD8DCE0, 'bar', 'lump', 'ingot', host='clicker_wheel_shell')
c.ore('clicker_clickbrass', 0xC9A04A, 'ring', 'shards', 'coil', host='clicker_drum_face')
c.ore('clicker_zeroth', 0xE8E4D8, 'eye', 'twins', 'disc', host='clicker_wheel_shell')
c.ore('clicker_carry_stone', 0xD07838, 'hook', 'curl', 'gem', host='clicker_ratchet_grit')

# The carry wheel: a small gear with its hole and one tooth short.
gear = []
for y in range(14):
    row = ''
    for x in range(14):
        dx, dy = x - 6.5, y - 6.5
        r, a = math.hypot(dx, dy), math.atan2(dy, dx)
        tooth = 5.0 < r < 6.8 and math.cos(a * 6) > 0.3 and not (abs(a - 0.4) < 0.5)
        if r < 1.9:
            row += '.'
        elif r < 5.0 or tooth:
            row += '1' if r < 3.2 else '2' if r < 4.4 else '3'
        else:
            row += '.'
    gear.append(row)
c.icon('clicker_carry_wheel', 0xC9A04A, [''] + gear)
c.food('clicker_ninth_loaf', 'loaf', 0xC8A068, a=0xE8CC90, b=0x8A6638, c=0x5A4020)
c.food('clicker_oil_tea', 'flask', 0xC89030, a=0xE8B850, b=0xFFF0C0, c=0x6A4A18)

brass = c.mat('cf05_brass', 'metal', 0xC9A04A)
steel = c.mat('cf05_steel', 'metal', 0x8A8A96)
ink = c.mat('cf05_ink', 'enamel', 0x26262C)
white = c.mat('cf05_white', 'enamel', 0xEFEBDD)
red = c.mat('cf05_red', 'enamel', 0xC8382E)
skin = c.mat('cf05_skin', 'satin', 0xD8A890)
glow = c.mat('cf05_glow', 'energy', 0xF0E0A0)


@model('clicker_rollover', grip=(8, 1))
def rollover(m):
    """A long spine with four counter wheels set into its flat, a casing for a guard and a point that has been turned to nine."""
    haft(m, -6, 4, 1.8, 'wood_dark_oak', ink, [(-5, -2)], cap=brass)
    m.box(5.2, 4, 6.4, 10.8, 6, 9.6, brass)
    m.box(6.2, 6, 6.8, 9.8, 25, 9.2, steel)
    for i in range(4):
        y = 7 + i * 4.6
        m.box(5.8, y, 6.4, 10.2, y + 3.4, 9.6, white)
        m.box(7.2, y + 0.8, 9.6, 8.8, y + 2.6, 9.8, ink)
    m.cone(8, 25, 31, 3.4, 0.2, steel, steps=4)
    m.box(7.4, 26, 7.4, 8.6, 29, 8.6, glow, glow=True)


@model('clicker_punch', grip=(8, 1), motion='dagger')
def punch(m):
    """A hand punch: two jaws on a hinge, a finger ring on each handle, a pin in one jaw and a die in the other."""
    for sign, tex in ((-1, red), (1, ink)):
        m.beam((8 + sign * 1.0, -5, 8), (8 + sign * 3.4, 5, 8), 1.6, 1.6, tex)
        m.ring(8 + sign * 4.2, -7, 2.2, 0.9, 1.4, brass)
    m.box(6.2, 5, 6.8, 9.8, 7, 9.2, steel)
    m.box(5.4, 7, 7.0, 7.6, 15, 9.0, steel)
    m.box(8.4, 7, 7.0, 10.6, 15, 9.0, steel)
    m.box(5.4, 15, 7.2, 7.6, 17.4, 8.8, brass)
    m.box(8.4, 12, 7.2, 10.6, 13.6, 8.8, ink)
    m.box(7.7, 3, 7.7, 8.3, 5, 8.3, white)


@model('clicker_pointer', grip=(8, 6), motion='polearm')
def pointer(m):
    """An index finger on a shaft: three joints with a pale band at each knuckle, a nail at the end and a cap to hold it by."""
    m.box(4, -8, 7, 12, -6.4, 9, ink)
    m.rod(8, -6.4, 8, 2.0, 'wood_dark_oak')
    m.rod(8, 8, 17, 2.2, skin)
    m.rod(8, 17, 26, 1.9, skin)
    for y in (8, 17):
        m.rod(8, y - 0.8, y + 0.8, 2.9, white)
    m.cone(8, 26, 31, 1.9, 0.9, skin, steps=3)
    m.box(7.0, 26.6, 6.6, 9.0, 30.4, 7.0, white)


@model('clicker_zeroer', grip=(8, 0), motion='axe')
def zeroer(m):
    """A cleaver whose head is a zero: a steel ring with a white inlay inside the edge and a single tooth on the outside."""
    haft(m, -8, 16, 1.8, 'wood_dark_oak', ink, [(-7, -3), (6, 9)], cap=brass)
    m.box(6.4, 15, 6.8, 9.6, 18, 9.2, brass)
    m.ring(8, 22, 7.0, 2.4, 1.6, steel, segs=16)
    m.ring(8, 22, 4.8, 0.9, 1.0, white, segs=12)
    m.box(14.4, 20, 7.2, 16.8, 24, 8.8, steel)


@model('clicker_tally_rod', grip=(8, 0), motion='staff')
def tally_rod(m):
    """A tally counter on a pole: a steel casing with four digit windows down the front, a red button on top and a ring to carry it by."""
    haft(m, -10, 14, 1.5, 'wood_dark_oak', ink, [(-9, -6)], cap=brass)
    m.box(4.6, 14, 6.2, 11.4, 24, 9.8, steel)
    for i in range(4):
        m.box(5.2, 15.4 + i * 2.2, 9.8, 10.8, 16.8 + i * 2.2, 10.0, white)
        m.box(7.2, 15.8 + i * 2.2, 10.0, 8.8, 16.4 + i * 2.2, 10.2, ink)
    m.box(6.8, 24, 7, 9.2, 27, 9, red)
    m.ring(8, 29.5, 2.2, 0.8, 1.2, brass)
    m.box(4.0, 17, 7.6, 4.6, 21, 8.4, brass)


pickaxe('clicker_pick', 'steel', 'wood_dark_oak', ink, accent=brass, length=22, style='mattock')
toolaxe('clicker_hatchet', 'steel', 'wood_dark_oak', brass, accent=white, length=21, style='broad')
shovel('clicker_scoop', steel, 'wood_dark_oak', ink, length=24, style='scoop')
hoe('clicker_scythe', 'steel', 'wood_dark_oak', ink, length=24, style='scythe')
fishing_rod('clicker_reel', 'wood_dark_oak', brass, ink, accent=white, length=36, style='reel')


@model('clicker_spare_nine', kind='block')
def spare_nine(m):
    m.cone(8, 1, 4.2, 5.6, 5.6, brass, steps=1, facets=16)
    m.cone(8, 4.2, 4.8, 4.6, 4.6, white, steps=1, facets=16)
    m.box(6.2, 4.8, 6.2, 9.8, 5.3, 6.7, ink)
    m.box(6.2, 4.8, 8.0, 9.8, 5.3, 8.5, ink)
    m.box(9.3, 4.8, 6.2, 9.8, 5.3, 9.8, ink)


@model('clicker_stuck_key', kind='block')
def stuck_key(m):
    m.rod(8, 0, 11, 1.4, steel)
    m.ring(8, 13, 2.8, 1.2, 1.6, brass, segs=10)
    m.box(8.7, 1, 7.2, 11.2, 2.6, 8.8, steel)
    m.box(8.7, 4, 7.2, 10.6, 5.6, 8.8, steel)
    m.box(7.0, 6.5, 7.0, 9.0, 8.5, 9.0, red)


@model('clicker_reset_knob', kind='block')
def reset_knob(m):
    m.cone(8, 0, 3, 5.4, 5.4, steel, steps=1, facets=14)
    m.cone(8, 3, 7, 4.4, 3.2, red, steps=2, facets=14)
    m.box(5.0, 0.6, 2.4, 11.0, 2.2, 3.0, white)
    m.box(7.4, 1.0, 2.2, 8.6, 1.8, 2.5, ink)


@model('clicker_counter_helmet', kind='worn', gui=ICON_VIEW)
def counter_helmet(m):
    """The casing of a tally counter worn whole: one dark window with two lit pips behind it, a row of white digit wheels over it and the button on top."""
    m.box(0.4, 2.6, 0.4, 15.6, 14.6, 15.6, steel)
    m.box(0.2, 12.6, 0.2, 15.8, 14.8, 15.8, brass)
    m.box(2.6, 6.6, 0.0, 13.4, 9.8, 0.8, ink)
    m.box(4.0, 7.4, 0.0, 6.0, 8.6, 0.3, glow, glow=True)
    m.box(10.0, 7.4, 0.0, 12.0, 8.6, 0.3, glow, glow=True)
    for i in range(4):
        m.box(2.4 + i * 3.0, 10.4, -0.1, 4.6 + i * 3.0, 12.2, 0.5, white)
    m.cone(8, 14.8, 17.6, 2.6, 2.2, red, steps=1, facets=10)
    m.box(15.6, 8, 5, 17.4, 11, 11, brass)


@model('clicker_counter_chestplate', kind='worn', gui=ICON_VIEW)
def counter_chestplate(m):
    """Three white counter wheels round the body with a digit on each, brass shoulder wheels, a ring on each arm and a red reset button at the collar."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, steel)
    for i in range(3):
        y = 3.4 + i * 3.2
        m.box(3.6, y, 5.0, 12.4, y + 2.4, 11.0, white)
        m.box(5.0 + i * 1.4, y + 0.6, 4.8, 6.4 + i * 1.4, y + 1.8, 5.0, ink)
        m.box(8.6 - i * 0.8, y + 0.6, 4.8, 10.0 - i * 0.8, y + 1.8, 5.0, ink)
    for x0, x1 in ((0.4, 4.4), (11.6, 15.6)):
        m.box(x0, 9.4, 4.8, x1, 12.4, 11.2, brass)
        m.box(x0 - 0.2, 5.0, 4.6, x1 + 0.2, 6.8, 11.4, white)
    m.box(6.2, 12.6, 4.6, 9.8, 14.4, 5.2, red)


icons('clicker_counter', pieces=('leggings', 'boots'), main=steel, trim=brass, dark=ink, accent=white, lit=glow, legs='wraps', boots='boots')


@armor('clicker_counter')
def counter(s):
    """A counter's casing for a helmet with one dark window, white wheels ringed round the body, the arms and the legs and brass boots with a red toe."""
    s.ramp('case', ['B4B4BE', '8A8A96', '5C5C6A', '34343E'], 'KkjJ')
    s.ramp('brass', ['F2DC8E', 'C9A04A', '8C6A2A', '5A4018'], 'BbnN')
    s.ramp('num', ['FFFFF4', 'E6E2D0', 'B8B49E'], 'ZzX')
    s.dot('R', 0xC83C32)
    s.dot('D', 0x14141A)
    h = s.head
    h.shade('case')
    h.map('f', ['JKKKKKKJ', 'KkkkkkkK', 'KbBBBBbK', 'KnDDDDnK', 'KnDRRDnK', 'KbBBBBbK', 'kKkkkkKk', 'jJjjjjJj'])
    for face in 'rl':
        h.map(face, ['JKKKKKKJ', 'KkkkkkkK', 'KBbBBbBK', 'KZzXZzXK', 'KzXZzXZK', 'KBbBBbBK', 'kKkkkkKk', 'jJjjjjJj'])
    h.map('b', ['JKKKKKKJ', 'KkkkkkkK', 'KBbBBbBK', 'KZzXZzXK', 'KzXZzXZK', 'KBbBBbBK', 'kKkkkkKk', 'jJjjjjJj'])
    h.map('t', ['JKKKKKKJ', 'KkkkkkkK', 'KkkRRkkK', 'KkkRRkkK', 'KkkkkkkK', 'KkkkkkkK', 'KkkkkkkK', 'JJJJJJJJ'])

    b = s.body
    b.shade('case')
    b.map('f', ['JKkkkkKJ', 'KBbBBbBK', 'KZzXZzXK', 'KzXZXzZK', 'KBbBBbBK', 'KZXzZXzK', 'KXzRRzXK', 'KBbBBbBK', 'KzZXzZXK', 'KZzXZzXK', 'KBbBBbBK', 'JKkkkkKJ'])
    b.map('b', ['JKkkkkKJ', 'KBbBBbBK', 'KzXZzXZK', 'KZzXZzXK', 'KBbBBbBK', 'KXzZXzZK', 'KZXzZXzK', 'KBbBBbBK', 'KZzXZzXK', 'KzZXzZXK', 'KBbBBbBK', 'JKkkkkKJ'])
    for face in 'rl':
        b.map(face, ['JKKJ', 'KBbK', 'KZzK', 'KzXK', 'KBbK', 'KXzK', 'KzZK', 'KBbK', 'KZXK', 'KzZK', 'KBbK', 'JKKJ'])
    b.map('t', ['JKKKKKKJ', 'KkkkkkkK', 'KkkkkkkK', 'JJJJJJJJ'])
    a = s.arm
    a.shade('case')
    for face in 'frbl':
        a.map(face, ['JKKJ', 'KBbK', 'KZzK', 'KzXK', 'KBbK', 'KXzK', 'KzZK', 'KBbK', 'KZXK', 'KzZK', 'KBbK', 'JKKJ'])
    a.map('t', ['JKKJ', 'KkkK', 'KkkK', 'JJJJ'])
    w = s.waist
    w.shade('case')
    for face in 'fb':
        w.map(face, ['KBbBBbBK', 'KZzXZzXK', 'KzXZzXZK', 'KBbBBbBK', 'KkkkkkkK', 'JJJJJJJJ'], y=6)
    for face in 'rl':
        w.map(face, ['KBbK', 'KZzK', 'KzXK', 'KBbK', 'KkkK', 'JJJJ'], y=6)
    g = s.leg
    g.shade('case')
    for face in 'frbl':
        g.map(face, ['KkkK', 'KBbK', 'KZzK', 'KzXK', 'KBbK', 'KXzK', 'KzZK', 'KBbK', 'KZXK', 'KBbK', 'KkkK', 'JJJJ'])
    f = s.foot
    f.shade('brass')
    for face in 'rbl':
        f.map(face, ['BbbN', 'BbbN', 'BbbN', 'BbbN', 'bnnN', 'NNNN'], y=6)
    f.map('f', ['BbbN', 'BbbN', 'BRRN', 'BbbN', 'bnnN', 'NNNN'], y=6)
    f.map('u', ['nNNn', 'NnnN', 'NnnN', 'nNNn'])


# Who is still out there.

@humanoid('clicker_digit')
def digit_suit(s):
    """A numeral that stood up: a black body with a white seven bar eight cut into it, a head with two bars for eyes and a slash of tally on top."""
    s.ramp('ink', ['58585E', '3A3A42', '26262C', '14141A'], 'IiYy')
    s.ramp('bone', ['FFFFF4', 'E6E2D0', 'B8B49E'], 'WwV')
    s.cover('ink')
    s.body.rect('f', 2, 2, 6, 3, 'W').rect('f', 2, 6, 6, 7, 'W').rect('f', 2, 10, 6, 11, 'W').vline('f', 2, 2, 10, 'W').vline('f', 5, 2, 10, 'W')
    s.arm.shade('ink', tone=1)
    s.leg.shade('ink', tone=2)
    s.head.shade('ink')
    s.head.rect('f', 1, 3, 3, 4, 'W').rect('f', 5, 3, 7, 4, 'W').hline('f', 6, 2, 6, 'w')
    k = s.kit
    k.at(0, 5.4, 0, 5.4, 0.8, 1.0, 'E6E2D0', rot=('z', 24))
    k.at(0, 5.4, 0, 5.4, 0.8, 1.0, 'E6E2D0', rot=('z', -24))
    k.at(0, 5.4, 0, 0.8, 2.6, 1.0, 'E6E2D0')


@humanoid('clicker_ratchet')
def ratchet_suit(s):
    """One tooth of a ratchet grown a body: brass all over, a toothed wheel on its back and a long curved tooth on its head that only leans one way."""
    s.ramp('brass', ['F2DC8E', 'C9A04A', '8C6A2A', '5A4018'], 'AaBb')
    s.ramp('dark', ['4A4A52', '30303A', '1C1C22'], 'HhJ')
    s.cover('brass')
    s.body.rect('f', 1, 2, 7, 4, 'h').rect('f', 1, 8, 7, 10, 'h').vline('f', 4, 2, 10, 'B')
    s.arm.shade('brass', tone=1)
    s.leg.shade('brass', tone=2)
    s.head.shade('brass')
    s.head.rect('f', 1, 3, 3, 4, 'J').rect('f', 5, 3, 7, 4, 'J').hline('f', 6, 2, 6, 'b')
    k = s.kit
    k.at(0, 5.0, 0, 3.0, 4.0, 0.9, 'C9A04A', rot=('z', -32))
    k.at(1.2, 6.8, 0, 1.2, 2.4, 0.9, 'C9A04A', rot=('z', -50))
    for i in range(6):
        a = i * 60
        k.at(math.cos(math.radians(a)) * 3.6, 2.4 + math.sin(math.radians(a)) * 3.6, 3.2, 1.4, 1.4, 0.8, '8C6A2A', rot=('z', a))
    k.at(0, 2.4, 3.0, 5.0, 5.0, 0.8, 'C9A04A')


@humanoid('clicker_reset')
def reset_suit(s):
    """The clerk who puts things back: a grey coat buttoned to the neck, a green eyeshade, a red button pinned over the heart and a pencil behind the ear."""
    s.ramp('coat', ['9A9AA4', '747480', '52525E', '34343E'], 'CcPp')
    s.ramp('skin', ['D8C0A8', 'B89C84', '8C7660'], 'HhJ')
    s.dot('R', 0xC83C32)
    s.cover('coat')
    s.body.rect('f', 4, 2, 5, 11, 'p').rect('f', 5, 4, 7, 6, 'R')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'P').rect('f', 5, 3, 7, 4, 'P').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.4, 1.6, 8.6, 0.8, 5.0, '4E8A58')
    k.at(0, 5.4, 0, 8.4, 0.8, 8.4, '4E8A58')
    k.at(3.6, 4.0, 0, 0.6, 3.6, 0.6, 'D8C47E', rot=('z', 12))


# Where they were. A floor is at y 0 and people stand at y 1.

COMMON = dict(shell='cc:clicker_wheel_shell', face='cc:clicker_drum_face', numeral='cc:clicker_numeral', grit='cc:clicker_ratchet_grit', iron='iron_block',
              brass='copper_block', cut='cut_copper', dark='black_concrete', gray='gray_concrete', lgray='light_gray_concrete', white='white_concrete', red='red_concrete',
              yellow='yellow_concrete', plank='spruce_planks', beam='stripped_spruce_log[axis=x]', beamz='stripped_spruce_log[axis=z]', bars='iron_bars', glass='glass',
              pane='glass_pane', lamp='lantern', hang='lantern[hanging=true]', glow='shroomlight', rod='end_rod[facing=up]', barrel='barrel[facing=up]',
              carpet='light_gray_carpet', carpet2='gray_carpet', smooth='smooth_stone', bricks='stone_bricks', slab='smooth_stone_slab[type=bottom]',
              stair='stone_brick_stairs[facing=east]')

SEGMENTS = ['abcdef', 'bc', 'abdeg', 'abcdg', 'bcfg', 'acdfg', 'acdefg', 'abc', 'abcdefg', 'abcdfg']


def seven(b, x, y, z, d, role, wide=4, high=7):
    """A seven bar digit drawn on a wall that faces south, its corner at x y z, one block thick."""
    on = SEGMENTS[d]
    mid = high // 2
    for ch, (x0, y0, x1, y1) in {'a': (x + 1, y + high - 1, x + wide - 2, y + high - 1), 'g': (x + 1, y + mid, x + wide - 2, y + mid), 'd': (x + 1, y, x + wide - 2, y),
                                 'f': (x, y + mid + 1, x, y + high - 2), 'b': (x + wide - 1, y + mid + 1, x + wide - 1, y + high - 2),
                                 'e': (x, y + 1, x, y + mid - 1), 'c': (x + wide - 1, y + 1, x + wide - 1, y + mid - 1)}.items():
        if ch in on:
            b.fill(x0, y0, z, x1, y1, z, role)


def zero(b, cx, cy, z, outer, inner, role, plane='xy'):
    """A ring in the wall that faces south, cut or drawn by role."""
    for x in range(int(cx - outer) - 1, int(cx + outer) + 2):
        for y in range(int(cy - outer) - 1, int(cy + outer) + 2):
            d = math.hypot(x - cx, y - cy)
            if inner - 0.4 <= d <= outer + 0.3:
                b.set(x, y, z, role)


thin = c.build('clicker_ring_hole', (37, 36, 31), 'the thin point in the face of the last drum: a ring-shaped hole the size of a doorway where a number should be, and the cleaned edge round it where something was cut out whole', **COMMON)
thin.fill(0, 0, 0, 36, 0, 30, ['shell', 'face', 'smooth'])
thin.fill(0, 1, 14, 36, 33, 16, ['face', 'face', 'shell'])
thin.fill(0, 1, 13, 36, 2, 13, 'numeral')
for ring_y, r0, r1 in ((19, 9.5, 11.5),):
    for x in range(0, 37):
        for y in range(1, 34):
            d = math.hypot(x - 18, y - ring_y)
            if 5.5 <= d <= 9:
                for z in range(14, 17):
                    thin.set(x, y, z, 'air')
            elif 9 < d <= 10.4 or 4.2 <= d < 5.5:
                for z in range(14, 17):
                    thin.set(x, y, z, 'brass')
zero(thin, 18, 19, 13, 3.6, 0.5, 'numeral')
thin.set(18, 19, 13, 'white')
thin.fill(15, 1, 14, 21, 1, 15, 'air')
thin.fill(14, 1, 17, 22, 1, 20, 'smooth')
thin.set(4, 1, 6, 'lamp').set(32, 1, 6, 'lamp').set(10, 1, 24, 'lamp').set(26, 1, 24, 'lamp')
for x in (6, 30):
    thin.fill(x, 1, 8, x, 10, 8, 'iron').set(x, 11, 8, 'hang')
thin.litter(1, 1, 35, 29, 'carpet2', 0.04)
thin.loot(3, 1, 22, 'east', kind='barrel')
thin.note(16, 1, 9, 'Drum Four', 'The number that was here was cut out whole and the edge is clean. It was a nine. We do not know who took it or where it is being kept.',
          'Whatever the next place is made from, it is the shape of this hole. Walk in if you want to see the size of it.', facing='south')
thin.zone('thin', 12, 7, 14, 24, 30, 16)

post = c.build('clicker_post', (25, 14, 21), 'the camp MFLUX left on the slowest drum: a calendar of ticks that ends at 9999, a bed, a store and a bench, and a sign asking people not to count the days', **COMMON)
post.use(bed='gray_bed[facing=south,part=foot]', bed2='gray_bed[facing=south,part=head]', bench='smithing_table', bench2='grindstone[face=floor,facing=north]', stool='stone_brick_stairs[facing=west]')
post.fill(0, 0, 0, 24, 0, 20, ['shell', 'face', 'smooth'])
post.walls(1, 1, 1, 23, 7, 19, ['bricks', 'smooth', 'gray'])
post.fill(1, 8, 1, 23, 8, 19, ['plank', 'beam'])
post.gable(1, 9, 1, 23, 19, 'stone_brick_stairs', ridge='beam', end='bricks', axis='x')
post.fill(11, 1, 1, 13, 3, 1, 'air')
post.fill(2, 2, 19, 22, 6, 19, 'white')
for row in range(4):
    for col in range(25):
        if (col * 7 + row * 3) % 5 != 0:
            post.set(2 + col * 0.8, 3 + row, 18, 'dark')
post.fill(2, 2, 18, 22, 2, 18, 'lgray')
post.set(21, 6, 18, 'red').set(20, 6, 18, 'red')
post.set(5, 4, 1, 'pane').set(19, 4, 1, 'pane')
post.set(5, 1, 3, 'lamp').set(19, 1, 3, 'lamp').set(12, 7, 10, 'hang')
post.fill(4, 1, 12, 5, 1, 12, 'barrel').fill(4, 1, 14, 5, 1, 14, 'barrel').fill(4, 2, 12, 4, 2, 12, 'barrel')
post.set(20, 1, 14, 'bed').set(20, 1, 15, 'bed2')
post.set(18, 1, 6, 'bench').set(19, 1, 6, 'bench2').set(18, 1, 7, 'stool')
post.fill(15, 1, 10, 17, 1, 11, 'carpet')
post.litter(2, 2, 22, 18, 'carpet2', 0.03)
post.loot(6, 1, 15, 'east').loot(3, 1, 10, 'east', kind='barrel')
post.note(11, 1, 3, 'Field Post, F5', 'MFLUX field post. A bed, a store and a bench. Everything here works here and nowhere else.',
          'The calendar on the back wall stops at 9999. Please do not add a day. We tried that once and it was a Tuesday.', facing='south')
post.zone('post', 3, 1, 3, 21, 4, 17)
post.zone('bed', 20, 1, 14, 20, 1, 15)
post.zone('storage', 4, 1, 12, 5, 2, 14)
post.zone('bench', 18, 1, 6, 19, 1, 7)

import places_clicker  # noqa: E402

places_clicker.draw(c)
