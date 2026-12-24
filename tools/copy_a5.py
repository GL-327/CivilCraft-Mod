"""Copy A5, Pane: a reflection in a shop window. Cold shop-glass blue and silver, bottle green paint, gilt lettering and one red striped awning.
Every outline has a pale second edge. Indoor things stand outdoors. Somebody walks beside you, one step behind.

Needs copykit to take the id 'a5' (and --only to find copy_a05.py). The Java side passes "A5"."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a5')
c.world(sky=0xCFE4EE, fog=0xE4EEF2, clouds=0xFFFFFF, cloud_height=300, fog_end=320, sun_at=40, daylight=0.95, stars=0.0, sunlight=0xFFF6E6, light=0x2C3438,
        music='minecraft:music.game', particle='end_rod', chance=0.0015)
c.biome('pavement', grass=0xBFC8C8, water=0x78B8D0, sky=0xCADDE8, fog=0xE2EAEE, particle='white_ash', chance=0.003, temp=0.7)
c.biome('parlour', grass=0xC8B8A0, water=0x7AA8C0, sky=0xDCD8D0, fog=0xEEE6DA, particle='ash', chance=0.003, temp=0.8)
c.biome('silvering', grass=0xD8E6EC, water=0x8CC8E0, sky=0xD4E8F4, fog=0xEAF4F8, particle='end_rod', chance=0.004, temp=0.5)
c.biome('display', grass=0xC8A0A8, water=0x80A8C4, sky=0xE0D0D4, fog=0xF0E4E6, fog_end=200, particle='end_rod', chance=0.002, temp=0.9)

c.ground('kerb_slab', 'tile', 0xB8BCBE, accent=0x8E9496)
c.ground('parquet', 'planks', 0x9A6E44, accent=0x6E4A2A)
c.ground('silvering', 'plate', 0xC8D4DA, accent=0xF4FAFC, second=0x8EA0AA)
c.ground('window_velvet', 'weave', 0x7A2E3A, accent=0xC4A058)
c.ground('plate_glass', 'ice', 0xDDF0F6, accent=0xFFFFFF)
c.ore('gleam', 0xF4FBFF, 'star', 'flakes', 'star', host='kerb_slab')
c.ore('tain', 0xA8B6C0, 'vein', 'crust', 'plate', host='silvering')
c.ore('bevelite', 0x9CE0F0, 'ring', 'twins', 'gem', host='parquet')
c.ore('ghosting', 0xE8E0F8, 'eye', 'curl', 'disc', host='silvering')
c.icon('second_edge', 0xB8D8E4, ['', '', '.....3', '....31', '....312', '...3112', '...3112', '..31123', '..3112', '.31123', '.3112', '.312', '.33'])
c.food('iced_bun', 'loaf', 0xE8C8A0, a=0xFFFFFF, b=0xF4E8D0, c=0xB88A58)
c.food('tea_on_the_sill', 'flask', 0xB87848, a=0xE8C898, b=0xFFFFFF, c=0x8A5A32)

glassm = c.mat('ca5_glass', 'crystal', 0xC4E6F0)
frame = c.mat('ca5_frame', 'enamel', 0x3E6B58)
gilt = c.mat('ca5_gilt', 'metal', 0xC8A058)
awn = c.mat('ca5_awning', 'cloth', 0xB83C34)
cream = c.mat('ca5_cream', 'clay', 0xE8E2D4)
dark = c.mat('ca5_dark', 'satin', 0x22262A)
glow = c.mat('ca5_glow', 'energy', 0xB4FAFF)


@model('casement_blade', grip=(8, 1), motion='greatsword')
def casement_blade(m):
    """A window casement for a blade: a green frame with the glass left in and a latch at the heel."""
    haft(m, -6, 4, 1.8, dark, gilt, [(-5, -3), (0, 2)])
    m.box(4.5, 4, 7, 11.5, 5.4, 9, gilt)
    m.box(6.0, 5.4, 7.0, 10.0, 29, 9.0, frame)
    m.box(6.8, 7, 7.3, 9.2, 27, 8.7, glassm)
    m.box(7.6, 7, 7.0, 8.4, 27, 9.0, frame)
    m.box(5.6, 29, 7.0, 10.4, 30.4, 9.0, gilt)
    m.box(9.6, 12, 6.6, 11.2, 14, 9.4, gilt)
    m.box(7.7, 9, 7.7, 8.3, 26, 8.3, glow, glow=True)
    m.mirror_x()


@model('glass_cutter', grip=(8, 1), motion='dagger')
def glass_cutter(m):
    """A short handle with a little wheel of hard steel on a fork, and a pale copy of the wheel a hair behind it."""
    haft(m, -4, 7, 1.7, dark, gilt, [(-3, -2), (3, 4)])
    m.box(5.6, 7, 7, 10.4, 8.2, 9, gilt)
    m.box(7, 8.2, 7.2, 9, 14, 8.8, 'steel')
    m.cone(8, 14, 15.2, 2.4, 2.4, 'steel', steps=1, facets=12)
    m.box(7.7, 14.4, 6.2, 8.3, 17.6, 6.6, glassm)
    m.box(7.7, 15, 9.4, 8.3, 17.6, 9.8, glassm)
    m.box(7.5, 9, 7.5, 8.5, 13, 8.5, glow, glow=True)


bow('peephole_bow', glassm, frame, dark, accent=gilt, glow=glow, length=36, style='recurve', string='white_wool')


@model('roller_maul', grip=(8, 0), motion='hammer')
def roller_maul(m):
    """A rolled shop shutter for a head: a tight drum of slats on a pole with a guide rail down one side."""
    haft(m, -8, 16, 1.8, frame, gilt, [(-7, -5), (6, 8)], cap=gilt)
    m.box(3, 16, 5.4, 13, 17.4, 10.6, gilt)
    for i in range(6):
        y = 17.4 + i * 1.7
        m.box(3.4, y, 5.8, 12.6, y + 1.3, 10.2, 'steel' if i % 2 else dark)
    m.box(3, 27.6, 5.4, 13, 29, 10.6, gilt)
    m.box(12.6, 16, 6.6, 14.2, 29, 9.4, frame)
    m.box(7.5, 18, 5.2, 8.5, 28, 5.6, glow, glow=True)


@model('vanity_mirror', grip=(8, -10.4), motion='staff')
def vanity_mirror(m):
    """A hand mirror held up like a wand: a long gilt handle, an oval of glass in a green frame and a second oval behind it."""
    haft(m, -10, 12, 1.5, frame, gilt, [(-9, -7), (4, 5)])
    m.ring(8, 20, 7.0, 1.6, 2.2, frame, segs=16)
    m.cone(8, 12, 12.8, 2.2, 2.2, gilt, steps=1, facets=10)
    m.box(3.6, 14.2, 7.4, 12.4, 25.8, 8.6, glassm)
    m.box(2.2, 16.2, 9.2, 10.4, 27.6, 9.6, glassm)
    m.box(7.5, 15, 7.2, 8.5, 25, 7.5, glow, glow=True)


pickaxe('glazier_pick', glassm, 'wood_dark_oak', gilt, accent=frame, length=22, style='straight')
toolaxe('blind_axe', 'steel', 'wood_birch', awn, accent=cream, length=21, style='broad')
shovel('putty_spade', cream, 'wood_dark_oak', gilt, length=24, style='square')
hoe('squeegee_hoe', 'steel', 'wood_birch', dark, length=24, style='hoe')
fishing_rod('curtain_rod', 'wood_bamboo', cream, gilt, accent=awn, length=36, style='plain')


@model('door_chime', kind='block')
def door_chime(m):
    m.box(4, 10, 7.4, 12, 11, 8.6, gilt)
    for i, x in enumerate((5.5, 7.2, 8.9, 10.6)):
        m.box(x - 0.5, 3 + i % 2, 7.5, x + 0.5, 10, 8.5, glassm)
    m.box(7.5, 1.5, 7.5, 8.5, 3, 8.5, glow, glow=True)


@model('closing_sticker', kind='block')
def closing_sticker(m):
    m.box(3, 2, 7.6, 13, 12, 8.4, cream)
    m.box(3.6, 2.6, 8.4, 12.4, 4.4, 8.7, awn)
    m.box(3.6, 9.6, 8.4, 12.4, 11.4, 8.7, awn)
    m.box(5, 5.6, 8.4, 11, 8, 8.7, dark)


@model('fitting_curtain', kind='block')
def fitting_curtain(m):
    m.box(2, 12, 7.2, 14, 13.2, 8.8, gilt)
    for i in range(6):
        x = 2.6 + i * 2
        m.box(x, 2.2 + (i % 2) * 0.8, 7.4, x + 1.6, 12, 8.6, awn if i % 2 else cream)
    m.box(7.5, 12, 7, 8.5, 14, 9, gilt)


@model('shopfront_helmet', kind='worn', gui=ICON_VIEW)
def shopfront_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 12.2, 15.2, frame)
    m.box(2.6, 6.4, 0.6, 13.4, 10.2, 1, glassm)
    m.box(3.6, 7.2, 0.4, 5.4, 8.8, 0.8, glow, glow=True)
    m.box(10.6, 7.2, 0.4, 12.4, 8.8, 0.8, glow, glow=True)
    for i in range(7):
        m.box(0.2 + i * 2.2, 12, -3.4, 2.4 + i * 2.2, 12.8, 0.8, awn if i % 2 == 0 else cream)
    m.box(0.2, 11.4, -3.6, 15.6, 12.2, -2.4, gilt)
    m.box(1.2, 12.4, 3, 14.8, 13.4, 13, gilt)


@model('shopfront_chestplate', kind='worn', gui=ICON_VIEW)
def shopfront_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, frame)
    m.box(4.8, 3.8, 5.0, 11.2, 12, 5.4, glassm)
    m.box(3.8, 2.4, 5.0, 12.2, 3.6, 10.8, gilt)
    m.box(3.8, 12, 5.0, 12.2, 13.2, 10.8, gilt)
    m.box(7.7, 3.8, 4.8, 8.3, 12, 5.0, frame)
    for x0, x1 in ((0.6, 4.2), (11.8, 15.4)):
        m.box(x0, 10, 4.6, x1, 14, 11.4, frame)
        m.box(x0 - 0.2, 14, 4.4, x1 + 0.2, 15, 11.6, gilt)
        m.box(x0, 15, 4.6, x1, 16.6, 11.4, awn)
    m.box(5, 0.4, 10.6, 11, 12.6, 12.2, awn)
    m.box(5, 0.2, 10.6, 11, 0.8, 12.4, gilt)


icons('shopfront', pieces=('leggings', 'boots'), main=frame, trim=gilt, dark=dark, accent=awn, lit=glow, legs='full', boots='tall')


@armor('shopfront')
def shopfront(s):
    """Painted shop-front: a green wooden frame with a glass panel across the breast, a gilt sill, a striped awning brim over the helm
    and a roller blind hung down the back as a cape."""
    s.ramp('frame', ['4E8A70', '3E6B58', '2C4C3E', '18291F'], 'FfgG')
    s.ramp('glass', ['F4FFFF', 'C4E6F0', '86B8CC', '4A8098'], 'SsvV')
    s.ramp('gilt', ['F2DC98', 'C4A058', '80622C'], 'YyN')
    s.ramp('awn', ['E86A5C', 'B83C34', '7C2420'], 'RrQ')
    s.ramp('cream', ['FFFFFF', 'E4E0D6', 'B8B2A4'], 'WwZ')
    s.dot('L', 0xB4FAFF)

    h = s.head
    h.shade('frame')
    h.map('f', ['YyYyyYyN', 'FfFffFfg', 'FgSSSSgF', 'FLSSSSLF', 'FgSssSgF', 'FfFffFfg', 'YyYyyYyN', 'GgGgGgGg'])
    h.map('r', ['YyYyyYyN', 'FfFfFfFg', 'FfFfFfFg', 'FfFfFfFg', 'FgFgFgFg', 'FfFfFfFg', 'YyYyyYyN', 'GgGgGgGg'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['YyYyyYyN', 'FfFffFfg', 'FfFffFfg', 'FfFffFfg', 'FfFffFfg', 'FfFffFfg', 'YyYyyYyN', 'GgGgGgGg'])
    h.map('t', ['YyyyyyyN'] + ['FfFfFfFg'] * 6 + ['NyyyyyyN'])
    # The awning: a striped brim that sticks out over the face.
    s.hat.map('f', ['RWRWRWRW', 'RWRWRWRW', 'rZrZrZrZ', 'YyYyyYyN', '........', '........', '........', '........'])
    s.hat.map('r', ['RWRWRWRW', 'RWRWRWRW', 'rZrZrZrZ', 'YyYyyYyN', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['RWRWRWRW', 'RWRWRWRW', 'rZrZrZrZ', 'YyYyyYyN', '........', '........', '........', '........'])
    s.hat.map('t', ['RWRWRWRW'] * 8)

    b = s.body
    b.shade('frame')
    b.map('f', ['YyYyyYyN', 'FSSSSSSF', 'FSsssvSF', 'FSsLsvSF', 'FSsssvSF', 'FSsssvSF', 'FSsssvSF', 'FSsssvSF', 'FSssvvSF', 'FSvvvvSF', 'FFFFFFFF', 'YyYyyYyN'])
    b.vline('f', 3, 1, 9, 'Y').vline('f', 4, 1, 9, 'y')
    b.map('b', ['YyYyyYyN'] + ['FfFffFfg'] * 10 + ['YyYyyYyN'])
    for face in 'rl':
        b.map(face, ['YyyN'] + ['FffG'] * 10 + ['YyyN'])
    b.map('t', ['YyyyyyyN', 'FfffffFg', 'FfffffFg', 'NNNNNNNN'])
    a = s.arm
    a.shade('frame')
    for face in 'frbl':
        a.map(face, ['RWRW', 'RWRW', 'rZrZ', 'YyyN', 'FffG', 'FffG', 'FffG', 'YyyN', 'FffG', 'FffG', 'yNyN', 'GGGG'])
    a.map('t', ['RWRW', 'WRWR', 'RWRW', 'WRWR'])
    w = s.waist
    w.shade('frame')
    for face in 'fb':
        w.map(face, ['YyyyyyyN', 'FfffffFg', 'FYffffYg', 'FfffffFg', 'FfffffFg', 'NNNNNNNN'], y=6)
    w.map('r', ['YyyN', 'FffG', 'FYfG', 'FffG', 'FffG', 'NNNN'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('frame')
    for face in 'frbl':
        g.map(face, ['YyyN'] + ['FffG'] * 10 + ['yNyN'])
    for face in 'fb':
        g.rect(face, 1, 2, 2, 8, 'S')
    f = s.foot
    f.shade('frame')
    for face in 'frbl':
        f.map(face, ['YyyN', 'FffG', 'FYfG', 'FffG', 'yNyN', 'NNNN'], y=6)
    f.map('f', ['YyyN', 'FLLG', 'FYYG', 'FffG', 'yNyN', 'NNNN'], y=6)
    f.map('u', ['NNNN', 'NffN', 'NffN', 'NNNN'])

    # The blind: a cape of cream slats on the outside, green on the side against the body, a gilt bar at the foot and a pull cord.
    wings(s, 'cream', 'cape', lining='frame', edge='gilt')
    k = s.wing
    for y in range(20):
        if y % 3 == 2:
            for x in range(10):
                k.put('b', x, y, 'Z')
        elif y % 3 == 0:
            for x in range(10):
                k.put('b', x, y, 'W' if x % 2 == 0 else 'w')
    for x in range(10):
        k.put('b', x, 19, 'Y' if x % 2 == 0 else 'y')
        k.put('b', x, 0, 'N')
    for y in range(13, 20):
        k.put('b', 5, y, 'R')


# Who is out there. Nobody means harm.

@humanoid('pane_shopper')
def shopper_look(s):
    """Somebody out for the afternoon: a long grey coat, a scarf and a shopping bag, all of it faintly doubled at the edges."""
    s.ramp('coat', ['B8BCC0', '8C9298', '626870', '3A3E44'], 'CcdD')
    s.ramp('scarf', ['E86A5C', 'B83C34', '7C2420'], 'RrQ')
    s.ramp('skin', ['E0D4C8', 'BCAE9E', '948676'], 'Hhj')
    s.ramp('ghost', ['F4FFFF', 'C4E6F0', '86B8CC'], 'SsV')
    s.cover('coat')
    s.body.rect('f', 0, 0, 8, 2, 'R').rect('f', 5, 2, 7, 9, 'r')
    s.arm.shade('coat', tone=1)
    s.leg.shade('coat', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'D').rect('f', 5, 3, 7, 4, 'D').hline('f', 6, 2, 6, 'j')
    k = s.kit
    k.at(0, 4.6, 0, 8.4, 1.2, 8.4, 'B83C34')
    k.at(5.8, -3.2, 2.4, 2.4, 3.6, 3.0, 'E4E0D6')
    k.at(-5.2, 2.0, -0.4, 0.8, 11, 3.6, 'C4E6F0')


@humanoid('pane_lamp')
def lamp_look(s):
    """A standard lamp that got up: a thin brass body with a pleated cream shade for a head, lit from inside."""
    s.ramp('brass', ['F2DC98', 'C4A058', '80622C', '4A3818'], 'BbNn')
    s.ramp('shade', ['FFFFFF', 'F4EAD0', 'D8C8A0'], 'SsZ')
    s.cover('brass')
    s.body.rect('f', 3, 0, 5, 12, 'N')
    s.arm.shade('brass', tone=2)
    s.leg.shade('brass', tone=1)
    s.head.shade('shade')
    s.head.rect('f', 0, 0, 8, 8, 'S')
    for x in range(1, 8, 2):
        s.head.vline('f', x, 0, 8, 's')
    k = s.kit
    k.at(0, 4.2, 0, 11, 6.5, 11, 'F4EAD0')
    k.at(0, 4.6, 0, 7, 6.0, 7, 'FFF6C8')
    k.at(0, -0.8, 0, 9, 1.2, 9, '4A3818')


@humanoid('pane_behind')
def behind_look(s):
    """The one who walks one step behind: a person cut out of grey glass, with a second paler outline hung a hand's width off to the side."""
    s.ramp('glass', ['F4FFFF', 'C4E6F0', '86B8CC', '4A8098'], 'GgvV')
    s.ramp('line', ['FFFFFF', 'D8E8F0', 'A0B8C8'], 'LlZ')
    s.cover('glass')
    for part in (s.body, s.arm, s.leg, s.head):
        part.shade('glass')
    s.body.rect('f', 3, 2, 5, 9, 'v').vline('f', 4, 0, 11, 'V')
    s.leg.shade('glass', tone=1)
    s.head.rect('f', 1, 3, 3, 4, 'V').rect('f', 5, 3, 7, 4, 'V')
    k = s.kit
    k.at(2.6, 1.0, -1.6, 9.0, 20, 0.5, 'D8E8F0')
    k.at(2.6, 12.0, -1.6, 6.0, 5.0, 0.5, 'D8E8F0')


# Where things happened. A floor is at y 0 and people stand at y 1.

import places_pane  # noqa: E402

places_pane.draw(c)
