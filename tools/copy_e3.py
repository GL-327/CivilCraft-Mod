"""Copy E3, Seafront: the town The Surface reflected, the right way up. Wet through, a promenade, a shingle beach, a shallow sea with a boardwalk across it and chalk cliffs, under the underside of a sheet of shallow water."""


import copykit
from copykit import *  # noqa: F401,F403

c = Copy('e3')
c.world(sky=0xA9D4DE, fog=0xCFE6EA, clouds=0xEAF6F8, cloud_height=300, fog_end=300, sun_at=28, daylight=0.95, stars=0.0, sunlight=0xE4F6FF, light=0x2E3C44,
        music='minecraft:music.game', particle='bubble_column_up', chance=0.002)
c.biome('promenade', grass=0x9CB8A4, water=0x6FB6C8, sky=0xA9D4DE, fog=0xCFE6EA, particle='bubble_column_up', chance=0.003, temp=0.5)
c.biome('shingle', grass=0x9AAEA6, water=0x5CA8C0, sky=0xA0CCD8, fog=0xC4DCE2, particle='bubble_column_up', chance=0.003, temp=0.4)
c.biome('shallows', grass=0x8CB4B4, water=0x58B4D0, sky=0xB2DCE8, fog=0xD6ECF0, fog_end=240, particle='bubble_column_up', chance=0.005, temp=0.6)
c.biome('chalk_cliffs', grass=0xA8C09C, foliage=0x8CB08C, water=0x64B0C4, sky=0xAAD0DC, fog=0xCEE4E8, particle='white_ash', chance=0.003, temp=0.3)

c.ground('seafront_wet_pave', 'tile', 0x6E7C86, accent=0x4A5660, second=0x96A4AE)
c.ground('seafront_shingle', 'speckle', 0x8C9096, accent=0x5C6068, second=0xB4B8BA)
c.ground('seafront_sill_stone', 'plate', 0xDAD6C6, accent=0xB4AE98, second=0xF2EFE2)
c.ground('seafront_chalk', 'strata', 0xE4E2D8, accent=0xB8B4A4, second=0xF6F4EC)
c.ore('seafront_dripiron', 0x7E94A8, 'drop', 'lump', 'ingot', host='seafront_shingle')
c.ore('seafront_soakstone', 0x7CB8B0, 'clump', 'block', 'cube', host='seafront_chalk')
c.ore('seafront_pierbrass', 0xD0A850, 'bar', 'twins', 'rod', host='seafront_wet_pave')
c.ore('seafront_rippleglass', 0xA8E8F0, 'ring', 'curl', 'disc', host='seafront_sill_stone')
c.icon('seafront_whistle', 0xC8A050, ['', '', '', '.......kkk', '......k...k', '......k...k', '..222223kkk3', '.21111113333', '2111kk111133', '.2111111133', '..222222333', '...3333333'], k=0x3A4448)
c.food('seafront_chips', 'bowl', 0xE8C860, a=0xF8E8A0, b=0xB88A30, c=0xD8D0B8)
c.food('seafront_flask_tea', 'flask', 0x3E9A8E, a=0xBFE9E0, b=0xE8C060, c=0x7A5A38)

iron = c.mat('ce03_iron', 'metal', 0x7E94A8)
brass = c.mat('ce03_brass', 'metal', 0xC8A050)
oil = c.mat('ce03_oil', 'satin', 0xE6C03A)
canvas = c.mat('ce03_canvas', 'cloth', 0x2E9C98)
cream = c.mat('ce03_cream', 'cloth', 0xF0E8D0)
rope = c.mat('ce03_rope', 'wrap', 0xC8B488)
glass = c.mat('ce03_glass', 'crystal', 0xA8E8F0)
wet = c.mat('ce03_wet', 'energy', 0x8AD4F0)
red = c.mat('ce03_red', 'enamel', 0xD8402C)
navy = c.mat('ce03_navy', 'enamel', 0x24406A)
chalkm = c.mat('ce03_chalk', 'rock', 0xE6E2D6)


@model('seafront_railing', grip=(8, 1))
def railing(m):
    """A length of promenade railing: a post for a grip with a rope round it, a scroll either side for a guard and two rails with rungs between them for a blade."""
    haft(m, -8, 6, 1.8, 'wood_dark_oak', rope, [(-7, -3)], cap=brass)
    m.box(4.2, 6, 7.2, 11.8, 7.6, 8.8, iron)
    m.arc(4.4, 8, 2.0, 90, 330, 0.9, 1.4, iron)
    m.arc(11.6, 8, 2.0, 210, 450, 0.9, 1.4, iron)
    m.box(6.5, 7.6, 7.2, 7.5, 27, 8.8, iron)
    m.box(8.5, 7.6, 7.2, 9.5, 27, 8.8, iron)
    for y in (10, 14, 18, 22):
        m.box(7.5, y, 7.5, 8.5, y + 1.2, 8.5, chalkm)
    m.box(7.7, 11, 7.7, 8.3, 25, 8.3, wet, glow=True)
    m.cone(8, 27.4, 31.6, 1.8, 0.2, brass, steps=4)
    m.box(6.2, 26.4, 7.0, 9.8, 27.4, 9.0, brass)


@model('seafront_whelk_pin', grip=(8, 1), motion='dagger')
def whelk_pin(m):
    """A whelk pin: a plain wooden grip, a spiral shell for a guard and a long thin steel pin that comes to nothing."""
    haft(m, -6, 3, 1.6, 'wood_dark_oak', rope, [(-5, -2)], cap=brass)
    m.cone(8, 3, 6.4, 4.8, 3.4, cream, steps=3, facets=10)
    m.cone(8, 6.4, 8.8, 3.4, 2.2, red, steps=2, facets=10)
    m.cone(8, 8.8, 10.4, 2.2, 1.2, cream, steps=1, facets=10)
    m.cone(8, 10.4, 30, 0.9, 0.15, iron, steps=7, facets=6)
    m.box(7.7, 12, 7.7, 8.3, 20, 8.3, wet, glow=True)


@model('seafront_boat_hook', grip=(8, 6), motion='polearm')
def boat_hook(m):
    """A boat hook: a long ash pole with a brass ferrule, a short iron point and a brass hook curling off the side."""
    m.rod(8, -8, 24, 1.8, 'wood_birch')
    for y in (-2, 6, 14):
        m.rod(8, y, y + 1.4, 2.5, rope)
    m.cone(8, 24, 26, 1.7, 1.2, brass, steps=2)
    m.cone(8, 26, 31.6, 1.2, 0.1, iron, steps=5)
    m.arc(11.2, 25.4, 3.2, 200, 450, 1.1, 1.4, brass)
    m.box(13.8, 25, 7.4, 15.4, 26.4, 8.6, brass)


@model('seafront_anchor', grip=(8, 0), motion='axe')
def small_anchor(m):
    """A small anchor on a wooden helve: a ring at the top, a stock across the shank and two curved arms that end in flukes."""
    m.rod(8, -8, 12, 1.8, 'wood_dark_oak')
    m.rod(8, 3, 4.4, 2.6, rope)
    m.rod(8, 11, 27, 1.6, iron)
    m.box(4, 22.6, 7.2, 12, 24, 8.8, 'wood_dark_oak')
    m.arc(8, 17, 6.0, 190, 350, 1.8, 1.6, iron)
    m.box(1.2, 15.4, 7.0, 3.4, 19.6, 9.0, iron)
    m.box(12.6, 15.4, 7.0, 14.8, 19.6, 9.0, iron)
    m.ring(8, 28.6, 1.6, 0.8, 1.0, iron)
    m.box(7.6, 13, 7.6, 8.4, 22, 8.4, wet, glow=True)


@model('seafront_telescope', grip=(8, 0), motion='staff')
def telescope(m):
    """A brass telescope on a wooden pole: three tubes one inside the next, iron bands between them and a lens at the end that shows the sea."""
    haft(m, -10, 6, 1.6, 'wood_dark_oak', rope, [(-9, -6)], cap=brass)
    m.rod(8, 6, 16, 3.0, brass)
    m.rod(8, 15.6, 16.8, 3.6, iron)
    m.rod(8, 16.8, 24, 2.4, brass)
    m.rod(8, 23.6, 24.8, 3.0, iron)
    m.rod(8, 24.8, 30, 1.8, brass)
    m.rod(8, 30, 30.8, 2.4, glass)
    m.box(7.2, 30.8, 7.2, 8.8, 31.6, 8.8, wet, glow=True)
    m.arc(8, 12, 5.0, 100, 260, 0.5, 0.6, rope)


pickaxe('seafront_winkle_pick', 'steel', 'wood_dark_oak', brass, accent=cream, length=22, style='curved')
toolaxe('seafront_driftwood_axe', 'steel', 'wood_birch', rope, accent=chalkm, length=21, style='hatchet')
shovel('seafront_sand_spade', red, 'wood_birch', cream, length=24, style='spade')
hoe('seafront_pool_rake', iron, 'wood_dark_oak', brass, length=24, style='hoe')
fishing_rod('seafront_pier_rod', 'wood_bamboo', brass, rope, accent=canvas, length=36, style='reel')


@model('seafront_ticket_stub', kind='block')
def ticket_stub(m):
    m.box(3.5, 2, 7.2, 12.5, 13, 8.8, cream)
    m.box(3.5, 11.4, 7.0, 12.5, 13, 9.0, red)
    for x in (4.4, 6.4, 8.4, 10.4):
        m.box(x, 11.4, 6.9, x + 0.7, 13.2, 7.1, cream)
    m.box(5, 4, 6.9, 11, 5, 7.1, navy)
    m.box(5, 6.2, 6.9, 9, 7.2, 7.1, navy)
    m.box(5, 8.4, 6.9, 10, 9.4, 7.1, navy)


@model('seafront_wet_towel', kind='block')
def wet_towel(m):
    for i, tex in enumerate((canvas, cream, canvas, cream, canvas)):
        m.box(2.5, 1 + i * 2.2, 5.5, 13.5, 3.2 + i * 2.2, 10.5, tex)
    m.box(2.2, 12, 5.2, 13.8, 12.8, 10.8, cream)
    m.box(5, 0, 6, 6, 1.2, 7, wet, glow=True)
    m.box(10, 0, 8, 11, 1.2, 9, wet, glow=True)


@model('seafront_hand_mirror', kind='block')
def hand_mirror(m):
    m.rod(8, 0, 6.4, 1.6, brass)
    m.cone(8, 6.4, 7.8, 4.8, 4.8, brass, steps=1, facets=14)
    m.cone(8, 7.8, 8.6, 3.9, 3.9, glass, steps=1, facets=14)
    m.box(6.6, 8.6, 7.6, 9.4, 9.2, 8.4, wet, glow=True)


@model('seafront_deckchair_helmet', kind='worn', gui=ICON_VIEW)
def helmet(m):
    """A yellow sou'wester with a brim all round, a long tail down the back and two cream ties. Drops come up off the crown and keep going."""
    m.box(0.4, 2.6, 0.4, 15.6, 4.2, 15.6, oil)
    m.cone(8, 4.2, 11.4, 6.4, 5.0, oil, steps=2, facets=14)
    m.cone(8, 11.4, 13, 5.0, 3.0, oil, steps=1, facets=14)
    m.box(1.6, 3.0, 0.2, 14.4, 4.4, 1.2, oil)
    m.box(2, -1, 12.6, 14, 4, 15.8, oil)
    m.box(1.4, 0, 2.6, 2.2, 4, 9, cream)
    m.box(13.8, 0, 2.6, 14.6, 4, 9, cream)
    m.box(7.6, 13, 7.6, 8.4, 15, 8.4, wet, glow=True)
    m.crystal(8, 15, 21, 1.2, glass, tip=0.2, facets=6)
    m.crystal(5.4, 12, 18, 0.9, glass, tip=0.2, facets=6)
    m.crystal(10.8, 12, 22, 0.8, glass, tip=0.2, facets=6)
    m.box(7.7, 23.4, 7.7, 8.3, 24, 8.3, wet, glow=True)


@model('seafront_deckchair_chestplate', kind='worn', gui=ICON_VIEW)
def chestplate(m):
    """A yellow oilskin coat with a pale band of tape across it and a deckchair folded flat on the back: two long wooden legs, a top rail and striped canvas between."""
    m.box(4, 2.6, 5.4, 12, 13, 10.6, oil)
    m.box(3.9, 7, 5.3, 12.1, 8.4, 10.7, cream)
    m.box(7.5, 2.6, 5.2, 8.5, 12.6, 5.5, navy)
    for y in (4, 6, 9, 11):
        m.box(6.6, y, 5.1, 7.2, y + 0.7, 5.5, navy)
        m.box(8.8, y, 5.1, 9.4, y + 0.7, 5.5, navy)
    for x0, x1 in ((0.4, 4.4), (11.6, 15.6)):
        m.box(x0, 10.6, 4.8, x1, 12, 11.2, oil)
        m.box(x0, 12, 4.6, x1, 12.8, 11.4, cream)
    m.box(3.4, 0, 10.8, 4.6, 17, 12, 'wood_dark_oak')
    m.box(11.4, 0, 10.8, 12.6, 17, 12, 'wood_dark_oak')
    m.box(3.4, 15.4, 10.8, 12.6, 17, 12, 'wood_dark_oak')
    for i in range(6):
        m.box(4.6 + i * 1.3, 3, 11, 5.9 + i * 1.3, 15.4, 11.6, canvas if i % 2 == 0 else cream)
    m.box(4, 2.6, 5.2, 12, 4, 10.8, oil)


icons('seafront_deckchair', pieces=('leggings', 'boots'), main=oil, trim=cream, dark=navy, accent=canvas, lit=wet, legs='full', boots='tall')

copykit.armor_tool.WING_SHAPES['chair'] = ['##########'] * 14 + ['##......##'] * 4 + ['##......##', '#........#']


@armor('seafront_deckchair')
def deckchair(s):
    """A sou'wester with a brim all round and a long tail, a yellow oilskin coat with a band of tape, waders and boards for boots, and on the back a deckchair folded
    flat: two long wooden legs, a top rail and teal and cream canvas."""
    s.ramp('oil', ['FFEE88', 'EBC524', 'B8920F', '7A5A06'], 'OoQq')
    s.ramp('can', ['A8EEE4', '3EB0A8', '207E7C', '0F4E50'], 'KkLl')
    s.ramp('cr', ['FFFEF2', 'EEE6CE', 'BEB598'], 'ZzX')
    s.ramp('wd', ['C8A070', '9A7448', '6A4A28'], 'WwV')
    s.ramp('sea', ['E8FCFF', 'A8E8F0', '5AA8D0'], 'IiJ')
    s.dot('E', 0x20303A)
    s.dot('R', 0xD8402C)

    h = s.head
    h.shade('oil')
    h.map('f', ['OOoOOoOO', 'oQQQQQQo', 'Qo....oQ', 'Qz....zQ', 'qz....zq', '.z....z.', '........', '........'])
    h.map('r', ['OOoOOoOO', 'oQQQQQQo', 'OoOoOoQq', 'OoOoOqQq', 'oQoQqQqq', '.....zz.', '........', '........'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['OOoOOoOO', 'oQQQQQQo', 'OoOOoOOo', 'OoOoOoQq', 'oOoQoQqq', 'QoQqQqqq', 'QqQqQqqq', 'qQqqQqqq'])
    h.map('t', ['OOOOOOOO', 'OooooooO', 'OooIIooO', 'OooIiooO', 'OooIiooO', 'OooooooO', 'OoooooqO', 'QQQQQQQQ'])
    s.hat.map('f', ['........', '........', '........', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['........', '........', '...II...', '..IiiI..', '...II...', '........', '........', '........'])

    b = s.body
    b.shade('oil')
    b.map('f', ['QQooooQQ', 'OoOQqOoO', 'OoOEqOoO', 'ZzZQqZzZ', 'XzXQqXzX', 'OoOEqOoO', 'oOoQqoOo', 'OoOQqOoO', 'oQoEqoQo', 'QqQQqQqQ', 'QqQqqQqQ', 'qQqqqqQq'])
    b.map('b', ['QQooooQQ', 'OoOoOoOo', 'oOoOOoOo', 'ZzZzzZzZ', 'XzXzzXzX', 'OoOoOoOo', 'oOoOOoOo', 'OoOoOoQo', 'oQoQoQoQ', 'QqQqqQqQ', 'qQqqQqqq', 'qqQqqqqq'])
    for face in 'rl':
        b.map(face, ['QQoo', 'OoOo', 'OoOo', 'ZzZz', 'XzXz', 'OoOo', 'OoOo', 'OoOq', 'oQoQ', 'QqQq', 'qQqq', 'qqqq'])
    b.map('t', ['QQooooQQ', 'QooooooQ', 'QooooooQ', 'qQQQQQQq'])
    a = s.arm
    a.shade('oil')
    for face in 'frbl':
        a.map(face, ['QQoo', 'OoOo', 'OoOo', 'OoOq', 'ZzZz', 'XzXz', 'OoOo', 'oOoQ', 'QoQq', 'QqQq', 'XzXz', 'zZzZ'])
    a.map('t', ['QQoo', 'QooQ', 'QooQ', 'qQQq'])
    w = s.waist
    w.shade('oil')
    for face in 'fb':
        w.map(face, ['OoOoOoOo', 'oOoOOoOo', 'OoOoQoQo', 'oQoQoQoQ', 'QqQqqQqQ', 'qQqqQqqq'], y=6)
    for face in 'rl':
        w.map(face, ['OoOo', 'oOoq', 'OoQq', 'oQqQ', 'QqQq', 'qQqq'], y=6)
    g = s.leg
    g.shade('can')
    for face in 'frbl':
        g.map(face, ['KkKk', 'kKkL', 'kKkL', 'KkLl', 'kKkL', 'KkKk', 'kLkl', 'kKkL', 'KkLl', 'kLkl', 'LlLl', 'lLll'])
    g.map('f', ['KkKk', 'kKkL', 'kKkL', 'KRRk', 'kKkL', 'KkKk', 'kLkl', 'kKkL', 'KkLl', 'kLkl', 'LlLl', 'lLll'])
    f = s.foot
    f.shade('can')
    for face in 'frbl':
        f.map(face, ['ZzzX', 'KkKk', 'kKkL', 'KkLl', 'WwWw', 'VVVV'], y=6)
    f.map('f', ['ZzzX', 'KkKk', 'kKkL', 'KkLl', 'WwWw', 'VVVV'], y=6)
    f.map('u', ['VwwV', 'VwwV', 'VwwV', 'VwwV'])

    wings(s, 'can', 'chair', lining='cr', edge='wd')
    k = s.wing
    for y in range(20):
        for x in range(10):
            if y >= 14 and x not in (0, 1, 8, 9):
                continue
            if y == 19 and x not in (0, 9):
                continue
            if x in (0, 1, 8, 9) or y < 2:
                k.put('b', x, y, 'W' if x in (0, 8) or y == 0 else 'w' if x in (1, 9) else 'V')
            elif y < 14:
                stripe = (x // 2) % 2 == 0
                k.put('b', x, y, ('K' if y % 4 else 'k') if stripe else ('Z' if y % 4 else 'z'))


# Who is still out there.

@humanoid('seafront_bather')
def bather(s):
    """A bather in a striped towel and a red rubber cap, grey with the cold and wet from the hair down. A rubber ring sits round the neck like a collar."""
    s.ramp('skin', ['C8D4D8', 'A0B2B8', '748C94'], 'HhJ')
    s.ramp('tow', ['A8EEE4', '3EB0A8', '207E7C'], 'AaB')
    s.ramp('cr', ['FFFEF2', 'EEE6CE', 'BEB598'], 'CcX')
    s.ramp('cap', ['F26A52', 'D8402C', '962818'], 'PpQ')
    s.cover('skin')
    for y in range(2, 10):
        s.body.rect('f', 0, y, 8, y + 1, 'A' if y % 2 == 0 else 'C')
        s.body.rect('b', 0, y, 8, y + 1, 'A' if y % 2 == 0 else 'C')
    s.arm.shade('skin', tone=1)
    s.leg.shade('skin', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 3, 'P').rect('f', 1, 3, 3, 4, 'B').rect('f', 5, 3, 7, 4, 'B').hline('f', 6, 2, 6, 'J')
    k = s.kit
    k.at(0, 4.4, 0, 8.6, 1.2, 8.6, 'D8402C')
    k.at(0, -5.2, 0, 10.4, 1.6, 8.4, 'D8402C')
    k.at(0, -5.2, 0, 8.4, 1.8, 6.4, 'F0E8D0')


@humanoid('seafront_sitter')
def sitter(s):
    """A deckchair that stood up with somebody in it: a striped canvas back behind a pale figure in a sun hat, the wooden frame showing over the shoulders."""
    s.ramp('skin', ['E4D6C4', 'C4B09C', '98846E'], 'HhJ')
    s.ramp('can', ['A8EEE4', '3EB0A8', '207E7C'], 'AaB')
    s.ramp('cr', ['FFFEF2', 'EEE6CE', 'BEB598'], 'CcX')
    s.cover('can')
    for x in range(0, 8, 2):
        s.body.rect('f', x, 0, x + 1, 12, 'C')
        s.body.rect('b', x, 0, x + 1, 12, 'C')
    s.arm.shade('skin', tone=1)
    s.leg.shade('can', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'B').rect('f', 5, 3, 7, 4, 'B').hline('f', 6, 3, 5, 'J')
    k = s.kit
    k.at(0, 5.0, 0, 12, 0.8, 12, 'F0E8D0')
    k.at(0, 6.2, 0, 6.4, 1.6, 6.4, 'F0E8D0')
    k.at(0, -4, -5.2, 10, 18, 0.8, '2E9C98')
    k.at(-5.2, -4, -5.6, 0.9, 20, 0.9, '9A7448', rot=('x', 8))
    k.at(5.2, -4, -5.6, 0.9, 20, 0.9, '9A7448', rot=('x', 8))
    k.at(0, 5.4, -5.6, 11, 1.0, 0.9, '9A7448')


@humanoid('seafront_warden')
def warden(s):
    """The beach warden in a navy peaked cap and an oilskin coat, with a whistle on a chain and an oar over his back."""
    s.ramp('oil', ['FFEE88', 'EBC524', 'B8920F', '7A5A06'], 'OoQq')
    s.ramp('skin', ['E0C8B0', 'BCA28A', '8E7660'], 'HhJ')
    s.ramp('nav', ['5878A8', '34548A', '1C3260'], 'NnM')
    s.cover('oil')
    s.body.rect('f', 3, 1, 5, 12, 'q').rect('f', 0, 5, 8, 6, 'o')
    s.arm.shade('oil', tone=1)
    s.leg.shade('nav', tone=1)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'M').rect('f', 5, 3, 7, 4, 'M').hline('f', 6, 2, 6, 'J').rect('f', 0, 0, 8, 2, 'N')
    k = s.kit
    k.at(0, 4.8, 0, 9.4, 1.4, 9.4, '24406A')
    k.at(0, 4.2, 4.8, 8, 0.6, 3.2, '24406A')
    k.at(0, 5.6, 0, 5.4, 0.8, 5.4, '1C3260')
    k.at(5.2, -1, -4.8, 1.6, 22, 0.8, '9A7448', rot=('z', 8))
    k.at(5.4, -10.4, -4.8, 3.4, 4.2, 0.8, '9A7448', rot=('z', 8))
    k.at(0, -1.5, 2.2, 0.6, 3, 0.4, 'C8A050')


# The places are drawn in places_seafront.py.

import places_seafront  # noqa: E402

places_seafront.draw(c)
