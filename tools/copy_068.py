"""Copy 68, The Surface: ankle deep water to the horizon over a thin clear skin. Silver, steel blue and the warm yellow of a window that is lit
for nobody. Everything that matters hangs under the water."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('68')
c.world(sky=0xCAD9E6, fog=0xDCE7F0, clouds=0xF4F8FC, cloud_height=300, fog_end=380, sun_at=76, daylight=0.9, stars=0.0, sunlight=0xFFF3DC, light=0x2A3444,
        music='minecraft:music.game', mood='minecraft:ambient.underwater.loop', particle='end_rod', chance=0.0015)
c.biome('mirror_city', grass=0xB8C8D8, water=0xA8C8DC, sky=0xC6D8E8, fog=0xDAE6F0, particle='end_rod', chance=0.002, temp=0.5)
c.biome('hanging_wood', grass=0xB4CCC0, foliage=0xC8DAD0, water=0x9CC4D0, sky=0xC8DAE4, fog=0xD6E6EA, particle='white_ash', chance=0.003, temp=0.5)
c.biome('under_hills', grass=0xC8D4DC, water=0xB0CCE0, sky=0xCCDAEA, fog=0xDDE8F2, fog_end=300, particle='snowflake', chance=0.004, temp=0.2)
c.biome('colonnade', grass=0xD0D8E0, water=0xB8D0E4, sky=0xD0DEEA, fog=0xE2ECF4, particle='end_rod', chance=0.003, temp=0.5)

c.ground('hung_brick', 'brick', 0x56627A, accent=0x2E3646, second=0x9AA6BC)
c.ground('still_slate', 'strata', 0x6E7C90, accent=0x93A4B8, second=0x4A5568)
c.ground('window_lit', 'grid', 0xF0D488, accent=0x6A5A3A, second=0xFFF2C0)
c.ground('silver_floor', 'tile', 0xD6E0EA, accent=0xA4B4C6, second=0xF4F8FC)
c.ore('reflectite', 0xC8DCF0, 'flake', 'flakes', 'plate', host='still_slate')
c.ore('meniscus', 0x8ED4F0, 'ring', 'curl', 'disc', host='hung_brick')
c.ore('stillsilver', 0xEEF2F8, 'cube', 'block', 'ingot', host='still_slate')
c.ore('underlight', 0xFFE79A, 'eye', 'beads', 'gem')
def _hand():
    """A raised open hand, palm out, the way you wave to somebody a long way off."""
    g = [['.'] * 16 for _ in range(15)]
    for x, top in ((3, 2), (5, 0), (7, 0), (9, 1)):
        for y in range(top, 8):
            g[y][x], g[y][x + 1] = '1', '2'
    for y in range(7, 13):
        for x in range(2, 12):
            g[y][x] = '1' if x < 5 else '2' if x < 8 else '3'
    for y in range(11, 15):
        for x in range(4, 10):
            g[y][x] = '3' if x > 6 else '2'
    for i in range(4):
        g[8 - i // 1][1 - i // 3] = '2'
        g[8 - i][2 - (i > 1)] = '1'
        g[7 - i // 2][0] = '2' if i > 1 else '.'
    return [''.join(r) for r in g]


c.icon('still_hand', 0xCCDCEC, _hand())
c.food('wading_bread', 'loaf', 0xC8A474, a=0xE4C898, b=0x8E6A44, c=0x5A4028)
c.food('meniscus_cordial', 'flask', 0x8ED4F0, a=0xCDEBFA, b=0x4E94B8, c=0xE8F4FA)

mirror = c.mat('c68_mirror', 'metal', 0xDCE6F0)
silver = c.mat('c68_silver', 'metal', 0xA2B2C6)
dusk = c.mat('c68_dusk', 'satin', 0x2C3856)
gold = c.mat('c68_gold', 'metal', 0xE2C472)
glass = c.mat('c68_glass', 'crystal', 0xB8DCF0)
glow = c.mat('c68_light', 'energy', 0xFFEBB0)


@model('waterline', grip=(8, 1), motion='greatsword')
def waterline(m):
    """One blade that is its own reflection: bright below the line and dark above it, with a lit gold seam where they meet."""
    haft(m, -6, 4, 1.8, dusk, silver, [(-5, -3), (0, 2)], cap=gold)
    m.box(4.6, 4, 7, 11.4, 5.4, 9, silver)
    m.box(6.6, 5.4, 7.2, 9.4, 17, 8.8, mirror)
    m.box(6.2, 17, 7.0, 9.8, 18.2, 9.0, gold, glow=True)
    m.box(6.6, 18.2, 7.2, 9.4, 28, 8.8, dusk)
    m.cone(8, 28, 31, 1.5, 0.2, dusk, steps=3)
    m.box(5.4, 4.6, 7.2, 6.6, 8.6, 8.8, mirror)
    m.box(9.4, 4.6, 7.2, 10.6, 8.6, 8.8, dusk)


@model('true_drop', grip=(8, 6), motion='polearm')
def true_drop(m):
    """A long shaft with a plumb bob hung off the heel and a point at the other end that is the bob upside down."""
    m.box(7.2, -10, 7.2, 8.8, 24, 8.8, dusk)
    for y in (-6, 2, 10, 18):
        m.box(6.8, y, 6.8, 9.2, y + 1, 9.2, silver)
    m.cone(8, -15, -10, 0.3, 2.2, mirror, steps=4)
    m.box(7.7, -12, 7.7, 8.3, -9, 8.3, gold)
    m.cone(8, 24, 25.4, 2.4, 2.4, silver, steps=1)
    m.crystal(8, 25.4, 31, 2.0, mirror, tip=0.4)
    m.box(7.6, 6, 7.6, 8.4, 22, 8.4, glow, glow=True)


bow('skipstone_bow', mirror, dusk, silver, accent=gold, glow=glow, length=36, style='recurve', string='white_wool')


@model('looking_glass', grip=(8, 2), motion='staff')
def looking_glass(m):
    """A staff that holds a round mirror up in a ring, set a little off the vertical so it always shows something else."""
    haft(m, -10, 14, 1.4, dusk, silver, [(-9, -7), (2, 4)], cap=silver)
    m.box(5.2, 14, 7, 10.8, 15.4, 9, silver)
    m.box(4.2, 16, 7.5, 11.8, 27, 8.5, mirror)
    m.box(3.2, 17.2, 7.5, 12.8, 25.8, 8.5, mirror)
    m.ring(8, 21.5, 5.8, 1.0, 1.4, silver, segs=14)
    m.box(7.2, 27, 7.2, 8.8, 29, 8.8, gold)
    m.box(7.5, 19.5, 7.8, 8.5, 23.5, 8.2, glow, glow=True)


@model('meniscus_maul', grip=(8, 0), motion='hammer')
def meniscus_maul(m):
    """A head cut like the curve water makes against glass: a lens, wide in the middle and drawn out to both ends."""
    haft(m, -8, 14, 1.8, dusk, silver, [(-7, -5), (8, 10)], cap=silver)
    m.cone(8, 14, 19.5, 1.6, 7.0, mirror, steps=8, facets=16)
    m.cone(8, 19.5, 25, 7.0, 1.6, mirror, steps=8, facets=16)
    m.cone(8, 19, 20, 7.5, 7.5, gold, steps=1, facets=16)
    m.box(7.2, 25, 7.2, 8.8, 27.6, 8.8, silver)
    m.box(7.5, 15, 7.5, 8.5, 24, 8.5, glow, glow=True)


pickaxe('dowsing_pick', mirror, 'wood_dark_oak', silver, accent=gold, glow=glow, length=22, style='mattock')
toolaxe('hanging_axe', mirror, 'wood_dark_oak', silver, accent=gold, length=22, style='felling')
shovel('skimming_spade', mirror, 'wood_dark_oak', silver, length=25, style='square')
hoe('still_hoe', silver, 'wood_dark_oak', gold, length=24, style='sickle')
fishing_rod('plumb_rod', 'wood_dark_oak', silver, gold, accent=glow, length=36, style='plain')


@model('pocket_puddle', kind='block')
def pocket_puddle(m):
    m.cone(8, 1, 3, 3.4, 4.6, glass, steps=2, facets=12)
    m.cone(8, 3, 9, 4.6, 3.2, glass, steps=3, facets=12)
    m.box(5, 3.4, 5, 11, 7, 11, glass)
    m.cone(8, 3.4, 6, 3.6, 3.6, mirror, steps=1, facets=12)
    m.box(6.8, 9, 6.8, 9.2, 10.4, 9.2, silver)
    m.box(7.4, 4, 7.4, 8.6, 5, 8.6, glow, glow=True)


@model('second_penny', kind='block')
def second_penny(m):
    m.cone(8, 1, 1.8, 4.6, 4.6, silver, steps=1, facets=14)
    m.cone(8, 1.8, 2.6, 4.2, 4.2, mirror, steps=1, facets=14)
    m.cone(8, 6, 6.8, 4.6, 4.6, dusk, steps=1, facets=14)
    m.cone(8, 6.8, 7.6, 4.2, 4.2, gold, steps=1, facets=14)
    m.box(7.6, 2.6, 7.6, 8.4, 6, 8.4, glow, glow=True)


@model('hand_mirror', kind='block')
def hand_mirror(m):
    m.box(7.2, 1, 7.2, 8.8, 7, 8.8, gold)
    m.box(7, 6.6, 7, 9, 7.8, 9, silver)
    m.box(3.4, 7.8, 7.4, 12.6, 15, 8.6, silver)
    m.box(4.2, 8.4, 7.6, 11.8, 14.4, 8.8, mirror)
    m.box(2.6, 9.2, 7.4, 13.4, 13.6, 8.6, silver)
    m.box(7.4, 10.4, 8.7, 8.6, 12, 9.0, glow, glow=True)


@model('mirrorplate_helmet', kind='worn', gui=ICON_VIEW)
def mirrorplate_helmet(m):
    """No face at all: a smooth oval of mirror with one fine gold line across it where the water would be."""
    m.box(2.0, 2.6, 2.0, 14.0, 13.6, 14.0, mirror)
    m.box(3.2, 13.6, 3.2, 12.8, 14.8, 12.8, mirror)
    m.box(1.6, 7.8, 1.6, 14.4, 8.8, 14.4, gold)
    m.box(1.8, 2.2, 1.8, 14.2, 3.6, 14.2, dusk)
    m.box(4.4, 3.6, 1.4, 11.6, 7.4, 1.8, dusk)
    m.box(6.4, 14.8, 6.4, 9.6, 15.6, 9.6, silver)


@model('mirrorplate_chestplate', kind='worn', gui=ICON_VIEW)
def mirrorplate_chestplate(m):
    """Overlapping plates above a gold line and the same plates upside down and dark below it, with a pauldron over and under on each side."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, dusk)
    for i in range(3):
        m.box(3.6 - i * 0.0, 8.8 + i * 1.4, 5.0, 12.4, 10.0 + i * 1.4, 11.0, mirror)
    m.box(3.4, 8.0, 4.8, 12.6, 8.8, 11.2, gold)
    for i in range(3):
        m.box(3.8, 6.8 - i * 1.4, 5.0, 12.2, 8.0 - i * 1.4, 11.0, silver)
    for x0, x1 in ((0.6, 4.2), (11.8, 15.4)):
        m.box(x0, 9.6, 4.6, x1, 14.2, 11.4, mirror)
        m.box(x0, 4.8, 4.6, x1, 9.0, 11.4, dusk)
        m.box(x0 - 0.2, 8.6, 4.4, x1 + 0.2, 9.8, 11.6, gold)


icons('mirrorplate', pieces=('leggings', 'boots'), main=mirror, trim=silver, dark=dusk, accent=gold, lit=glow, legs='full', boots='tall')

# The cape: a long pane that narrows to a point, a reflection of a hill. Paint on the same 10 by 20 as the other wings.
copykit.armor_tool.WING_SHAPES['pane'] = [('#' * max(2, 10 - (y * 8) // 19)).ljust(10, '.') for y in range(20)]

UP = str.maketrans('MmnNL', 'DdeEL')


def reflected(up, width, line, height):
    """Rows for a face: the pattern above a gold line and the same pattern flipped over and darkened below it."""
    rows = []
    for y in range(height):
        if y == line:
            rows.append('L' * width)
        elif y < line:
            rows.append(up[y % len(up)])
        else:
            src = line - (y - line)
            rows.append(up[src].translate(UP) if src >= 0 else 'E' * width)
    return rows


@armor('mirrorplate')
def mirrorplate(s):
    """A smooth face with nothing on it, plates that overlap like scales above a gold line and the same plates upside down and dark below it,
    and a long pane of a cape behind that narrows to a point."""
    s.ramp('mir', ['FFFFFF', 'DCE8F2', '9EB6CC', '5E7894'], 'MmnN')
    s.ramp('dusk', ['4A5C80', '34425F', '222C46', '121A2E'], 'DdeE')
    s.ramp('gold', ['FFF0B8', 'E4C474', 'A8843C'], 'LlK')
    s.dot('X', 0xFFF2C8)

    h = s.head
    h.shade('mir')
    head_up = ['mMMMMMMm', 'MMMMMMMM', 'MMmMMmMM', 'MMMMMMMM', 'MmMMMMmM']
    for face in 'rlb':
        h.map(face, reflected(head_up, 8, 5, 8))
    h.map('t', ['mMMMMMMm'] + ['MMMMMMMM'] * 6 + ['mMMMMMMm'])
    h.map('f', reflected(head_up, 8, 5, 8))

    b = s.body
    b.shade('mir')
    plates = ['MMMMMMMM', 'MmmMMmmM', 'mnmmnmmn', 'MMMMMMMM', 'MmmMMmmM', 'mnnmmnnm']
    b.map('f', reflected(plates, 8, 6, 12))
    b.map('b', reflected(['MMMMMMMM', 'MmMMMMmM', 'MMMmmMMM', 'MmMMMMmM', 'MMMMMMMM', 'mMMMMMMm'], 8, 6, 12))
    for face in 'rl':
        b.map(face, reflected(['MMMM', 'MmmM', 'mnnm', 'MMMM', 'MmmM', 'mnnm'], 4, 6, 12))
    b.map('t', ['KlllllllK'[:8]] + ['MMMMMMMM'] * 3)
    a = s.arm
    a.shade('mir')
    for face in 'frbl':
        a.map(face, reflected(['MMMM', 'MmmM', 'mnnm', 'MMMM', 'MmmM'], 4, 5, 12))
    a.map('t', ['LlLl', 'MMMM', 'MMMM', 'DDDD'])
    w = s.waist
    w.shade('dusk')
    for face in 'fb':
        w.map(face, ['LLLLLLLL', 'dDDddDDd', 'DdXXdDdD', 'dDDddDDd', 'DDDDDDDD', 'EEEEEEEE'], y=6)
    for face in 'rl':
        w.map(face, ['LLLL', 'dDDd', 'DddD', 'dDDd', 'DDDD', 'EEEE'], y=6)
    g = s.leg
    g.shade('mir')
    for face in 'frbl':
        g.map(face, reflected(['MMMM', 'MmmM', 'mnnm', 'MmmM', 'mnnm'], 4, 5, 12))
    f = s.foot
    f.shade('dusk')
    for face in 'frbl':
        f.map(face, ['LLLL', 'dDDd', 'DddD', 'dDDd', 'DDDD', 'EEEE'], y=6)
    f.map('f', ['LLLL', 'dXXd', 'DddD', 'dDDd', 'DDDD', 'EEEE'], y=6)
    f.map('u', ['EEEE', 'EddE', 'EddE', 'EEEE'])

    wings(s, 'mir', 'pane', lining='dusk', edge='gold')
    k = s.wing
    for y in range(20):
        width = max(2, 10 - (y * 8) // 19)
        for x in range(width):
            if y < 9:
                ch = 'M' if (x + y) % 3 else 'm'
            elif y == 9:
                ch = 'L'
            else:
                ch = 'D' if (x + y) % 3 else 'd'
            k.put('b', x, y, ch)
            k.put('f', 9 - x, y, 'D' if y < 9 else 'M' if y > 9 else 'L')


# Who is in the water.

@humanoid('surface_wader')
def wader(s):
    """Somebody in a wet grey coat, standing still in water that does not move, one arm up in a wave that never comes down. The face is a smooth mirror."""
    s.ramp('coat', ['8A9AB0', '66768E', '465670', '2A3650'], 'CcdD')
    s.ramp('mir', ['FFFFFF', 'DCE8F2', '9EB6CC', '5E7894'], 'MmnN')
    s.ramp('skin', ['DCE4EC', 'B4C0CC', '8896A8'], 'Hhj')
    s.cover('coat')
    s.body.rect('f', 0, 8, 8, 11, 'N').hline('f', 8, 0, 7, 'M')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['____', '____', '____', '____', '____', '____', '____', '____', 'NNNN', 'nnnn', 'HHHH', 'hhhh'])
    s.leg.shade('coat', tone=2)
    s.head.shade('mir')
    s.head.rect('f', 0, 4, 7, 4, 'N')
    k = s.kit
    k.at(-5.9, 0.6, 0, 2.2, 9.4, 2.2, '8896A8', rot=('z', 5))
    k.at(-6.3, 6.6, 0, 3.2, 3.6, 1.6, 'DCE4EC', rot=('z', 5))
    k.at(0, -1.0, 0, 9, 0.5, 9, 'CDE0EC')


@humanoid('surface_glint')
def glint(s):
    """A long thin figure that stands on its own reflection, with a round mirror held out in front of it to catch the sun and put it in your eyes."""
    s.ramp('suit', ['C6D2E0', '9EAEC2', '6E7E96', '3C4A62'], 'SsuU')
    s.ramp('mir', ['FFFFFF', 'DCE8F2', '9EB6CC', '5E7894'], 'MmnN')
    s.ramp('gold', ['FFF0B8', 'E4C474', 'A8843C'], 'LlK')
    s.cover('suit')
    s.body.vline('f', 3, 0, 11, 'U').vline('f', 4, 0, 11, 'U').rect('f', 0, 5, 8, 5, 'L')
    s.arm.shade('suit', tone=1)
    s.leg.shade('suit', tone=2)
    s.head.shade('mir')
    s.head.rect('f', 0, 3, 7, 3, 'L')
    k = s.kit
    k.at(7.4, -3.2, 2.4, 6.0, 6.0, 0.7, 'DCE8F2', rot=('z', 12))
    k.at(7.4, -3.2, 2.0, 7.2, 7.2, 0.5, 'A8843C', rot=('z', 12))
    k.at(0, 6.0, 0, 11, 0.7, 11, '9EAEC2')
    k.at(0, 7.2, 0, 3, 1.6, 3, 'DCE8F2')


@humanoid('surface_underhand')
def underhand(s):
    """What stands behind a reflection: a dark upside-down coat with the colours reversed, and a hand too large for it raised over one shoulder."""
    s.ramp('coat', ['34425F', '222C46', '161E34', '0C1222'], 'CcdD')
    s.ramp('mir', ['FFFFFF', 'DCE8F2', '9EB6CC', '5E7894'], 'MmnN')
    s.ramp('gold', ['FFF0B8', 'E4C474', 'A8843C'], 'LlK')
    s.cover('coat')
    s.body.rect('f', 0, 0, 8, 1, 'M').hline('f', 2, 0, 7, 'L').rect('f', 0, 9, 8, 11, 'D')
    s.arm.shade('coat', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['MMMM', 'MmmM', 'LLLL', '____', '____', '____', '____', '____', '____', '____', 'MMMM', 'mmmm'])
    s.leg.shade('coat', tone=2)
    s.head.shade('mir')
    s.head.rect('f', 0, 4, 7, 4, 'L')
    k = s.kit
    k.at(-5.4, 1.0, 0, 2.4, 8.0, 2.4, '5E7894', rot=('z', 4))
    k.at(-5.6, 7.2, 0, 4.4, 4.6, 2.8, 'DCE8F2', rot=('z', 4))
    for i in range(4):
        k.at(-7.0 + i * 1.5, 11.2, 0, 0.9, 3.4, 1.2, 'DCE8F2')


# Where they stood. places_surface.py draws them.

import places_surface  # noqa: E402

places_surface.draw(c)
