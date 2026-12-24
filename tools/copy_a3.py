"""Copy A3, Low Tide: a quarter past four, forever. Wet sand to the horizon under a low gold sun, grey weathered boats, white barnacle and tarred black."""

import math

import copykit
from copykit import *  # noqa: F401,F403

c = Copy('a3')
c.world(sky=0xB8CCD2, fog=0xD8DED8, clouds=0xF2EEE6, cloud_height=240, fog_end=360, sun_at=62, daylight=0.9, stars=0.0, sunlight=0xFFE4B8, light=0x2A3034,
        music='minecraft:music.game', particle='dripping_water', chance=0.002)
c.biome('wet_flats', grass=0xA8B09A, water=0x6AA8B4, sky=0xB8CCD2, fog=0xD8DED8, particle='dripping_water', chance=0.003, temp=0.6)
c.biome('barnacle_stacks', grass=0x9AA896, water=0x5C98A8, sky=0xB0C4CC, fog=0xCCD6D4, fog_end=220, particle='white_ash', chance=0.003, temp=0.5)
c.biome('wrack_banks', grass=0x5E7A4A, water=0x4E7C70, sky=0xB4C6C4, fog=0xD0D8CC, particle='spore_blossom_air', chance=0.002, temp=0.7)
c.biome('pool_shelf', grass=0x8AAA9A, water=0x58B4C4, sky=0xBCD2D8, fog=0xDCE6E4, particle='dripping_water', chance=0.005, temp=0.6)

c.ground('wet_sand', 'sand', 0x9C9078, accent=0xBCB094)
c.ground('barnacle_rock', 'dots', 0x6C706E, accent=0xE4E4DC)
c.ground('wrack_mat', 'weave', 0x3E5236, accent=0x6C7A3A)
c.ground('pool_stone', 'swirl', 0x7A8E92, accent=0xA6C0C0)
c.ore('shellite', 0xDCD6C8, 'ring', 'lump', 'ingot', host='barnacle_rock')
c.ore('kelpglass', 0x5C9A6A, 'leaf', 'crust', 'gem', host='wrack_mat')
c.ore('ambergris', 0xD8A850, 'eye', 'beads', 'drop', host='wet_sand')
c.ore('lowlight', 0x7CE0D0, 'star', 'twins', 'star', host='pool_stone')
c.icon('slack_clapper', 0xB89048, ['', '', '......3333', '.....311123', '....3111123', '....3111123', '...31111123', '...31112223', '..311112223', '..333333333', '', '.....kkkk', '.....kkkk', '......kk'], k=0x3A2E1E)
c.food('periwinkle_skewer', 'skewer', 0x7A6A58, a=0x4A3C30, b=0xA89478, c=0xD8C8A8)
c.food('pool_pickle', 'jar', 0x6A9A5A, a=0x8CBC70, b=0xC8E0A0, c=0x4A6A3A)

tar = c.mat('ca03_tar', 'satin', 0x2A2420)
plank = c.mat('ca03_plank', 'leather', 0x7A6244)
rust = c.mat('ca03_rust', 'metal', 0x9A5434)
brass = c.mat('ca03_brass', 'metal', 0xB89048)
rope = c.mat('ca03_rope', 'leather', 0x9A8660)
shell = c.mat('ca03_shell', 'enamel', 0xE8E0D0)
kelp = c.mat('ca03_kelp', 'leather', 0x4A6A3A)
lamp = c.mat('ca03_lamp', 'energy', 0xFFD870)
sea = c.mat('ca03_sea', 'crystal', 0x7ABCC8)


@model('winkle_pick', grip=(8, 0.3), motion='dagger')
def winkle_pick(m):
    """A pin for getting small things out of small shells: a whelk shell for a handle, twine round the neck and a bent needle."""
    m.cone(8, -3, 4, 2.8, 1.0, shell, steps=5, lean=1.0)
    m.box(7.2, -1, 7.2, 8.8, 0.4, 8.8, rope)
    m.box(6.2, 4, 7.2, 9.8, 4.9, 8.8, rust)
    m.box(7.6, 4.9, 7.6, 8.4, 16, 8.4, 'steel')
    m.box(8.2, 16, 7.6, 9.2, 17.2, 8.4, 'steel')
    m.box(9.0, 17.2, 7.6, 10.4, 18.2, 8.4, 'steel')


@model('boathook', grip=(8, 6), motion='polearm')
def boathook(m):
    """A boat hook: a long ash pole bound in rope, a brass ferrule, a short spike and a hook turned out from the side."""
    haft(m, -12, 20, 1.6, 'wood_dark_oak', rope, [(-8, -3), (4, 7)], cap=brass)
    m.rod(8, 20, 23, 2.4, brass)
    m.cone(8, 23, 30, 1.0, 0.2, 'steel', steps=3)
    m.arc(11.2, 22.5, 3.2, 100, 330, 1.1, 1.3, 'steel')
    m.box(9.4, 25.6, 7.4, 10.6, 26.6, 8.6, rust)


@model('ebb_anchor', grip=(8, 0), motion='hammer')
def ebb_anchor(m):
    """An anchor held by its ring: the shank wrapped in rope, a wooden stock across it and both flukes turned up as spikes."""
    haft(m, -8, 22, 1.8, 'steel', rope, [(-7, 0)], cap=rust)
    m.ring(8, -9.5, 2.2, 0.9, 1.2, rope)
    m.box(2, 8.6, 7.2, 14, 10.4, 8.8, 'wood_dark_oak')
    m.arc(8, 16, 8, 20, 160, 2.2, 2.4, 'steel')
    m.cone(15.5, 18, 25, 1.6, 0.2, 'steel', steps=3)
    m.cone(0.5, 18, 25, 1.6, 0.2, 'steel', steps=3)
    m.box(7, 22, 7, 9, 24, 9, rust)


bow('driftbow', 'wood_dark_oak', rope, tar, accent=rust, glow=lamp, length=36, style='curved', string='white_wool')


@model('tide_ladle', grip=(8, 2), motion='staff')
def tide_ladle(m):
    """A long ladle with a brass bowl. The bowl is full to the brim and has been the whole time."""
    haft(m, -10, 18, 1.4, 'wood_dark_oak', brass, [(-9, -6)], cap=brass)
    m.ring(8, -11, 1.5, 0.6, 0.8, brass)
    m.cone(8, 18, 22, 1.2, 5.2, brass, steps=4, facets=10)
    m.cone(8, 21, 22, 4.6, 4.6, sea, steps=1, facets=10)
    m.crystal(8, 22, 27, 1.2, sea, tip=0.3)
    m.box(7.6, 22, 7.6, 8.4, 25, 8.4, lamp, glow=True)


pickaxe('limpet_pick', 'steel', 'wood_dark_oak', rope, accent=shell, length=22, style='straight')
toolaxe('driftwood_axe', 'steel', 'wood_birch', rope, accent=rust, length=21, style='hatchet')
shovel('sand_spade', rust, 'wood_dark_oak', rope, length=24, style='scoop')
hoe('wrack_rake', 'steel', 'wood_birch', rope, length=24, style='hoe')
fishing_rod('tide_line', 'wood_bamboo', rope, brass, accent=lamp, length=36, style='reel')


@model('limpet_ring', kind='block')
def limpet_ring(m):
    m.cone(8, 1, 6, 4.6, 2.2, shell, steps=4)
    m.ring(8, 4, 3.6, 1.0, 1.4, brass, plane='xz')
    m.box(7.4, 6, 7.4, 8.6, 7, 8.6, kelp)


@model('ear_shell', kind='block')
def ear_shell(m):
    m.cone(8, 1, 5, 5.2, 4.0, shell, steps=3)
    m.cone(8, 5, 9, 4.0, 1.2, shell, steps=4, lean=2.0)
    m.box(7.6, 2, 3.4, 8.4, 4, 4.2, tar)


@model('tide_gauge', kind='block')
def tide_gauge(m):
    m.cone(8, 1, 3, 5, 5, brass, steps=1, facets=14)
    m.cone(8, 3, 4.4, 4.4, 4.4, shell, steps=1, facets=14)
    m.box(7.7, 3.4, 4.4, 8.3, 4.6, 8, rust)
    m.box(7.2, 4.4, 7.2, 8.8, 9, 8.8, brass)
    m.box(7.6, 3.6, 7.6, 8.4, 4.2, 8.4, lamp, glow=True)


@model('hermit_shell', kind='block')
def hermit_shell(m):
    m.cone(8, 1, 4, 5.6, 5.2, shell, steps=2)
    m.cone(8, 4, 8, 5.2, 3.0, shell, steps=3, lean=1.2)
    m.cone(8, 8, 11, 3.0, 0.8, rust, steps=3, lean=2.0)
    m.box(5.4, 1.4, 2.4, 10.6, 3.4, 3.4, tar)


@model('keelback_helmet', kind='worn', gui=ICON_VIEW)
def keelback_helmet(m):
    m.box(0.8, 2.6, 0.8, 15.2, 12.4, 15.2, plank)
    m.box(0.5, 2.2, 0.5, 15.5, 4.4, 15.5, tar)
    m.box(0.5, 8.8, 0.5, 15.5, 9.8, 15.5, rust)
    m.box(6.6, 12.4, 0.6, 9.4, 15.6, 15.4, plank)
    m.box(7.0, 15.6, 0.4, 9.0, 16.6, 15.6, rust)
    m.box(7.0, 6, -1.6, 9.0, 18, 0.8, plank)
    m.box(6.6, 3.6, -2.4, 9.4, 6.4, 0.6, lamp, glow=True)
    m.box(2.6, 6.6, 0.6, 13.4, 8.2, 1.0, tar)


@model('keelback_chestplate', kind='worn', gui=ICON_VIEW)
def keelback_chestplate(m):
    m.box(4, 2.6, 5.4, 12, 13, 10.6, plank)
    for i, y in enumerate((3.2, 5.4, 7.6, 9.8, 12.0)):
        m.box(3.6, y, 5.0, 12.4, y + 1.3, 11.0, tar if i % 2 else rust)
    for x0, x1 in ((1, 4.2), (11.8, 15)):
        m.box(x0, 9.6, 4.8, x1, 14, 11.2, plank)
        m.box(x0 - 0.2, 12.6, 4.6, x1 + 0.2, 14.4, 11.4, rope)
    m.box(6.6, 6, 4.6, 9.4, 9, 5.2, lamp, glow=True)
    m.box(7.2, 2.6, 10.6, 8.8, 13, 11.8, rust)


icons('keelback', pieces=('leggings', 'boots'), main=plank, trim=rust, dark=tar, accent=rope, lit=lamp, legs='wraps', boots='tall')


@armor('keelback')
def keelback(s):
    """A small boat worn upside down: clinker planks on a tarred frame, a prow stood up over the helm with a lamp in it and the whole
    hull of a dinghy lashed on the back where wings would be. Weathered wood and rust red, the opposite of anything pale."""
    s.ramp('plank', ['9A7C58', '7A6244', '58442C', '382818'], 'PpqQ')
    s.ramp('tar', ['4A4440', '2E2A28', '1A1816'], 'TtU')
    s.ramp('rust', ['D0784C', 'A05632', '6E3820'], 'RrZ')
    s.dot('L', 0xFFE488)
    s.dot('l', 0xD8A038)
    lines = ['PpPppPpq', 'pqQpqQpq', 'TTTTTTTT']
    h = s.head
    h.shade('plank')
    h.map('f', ['PpPppPpq', 'pqQpqQpq', 'RrRrrRrZ', 'TTTTTTTT', 'TLTTTTLT', 'TTTTTTTT', 'PpPppPpq', 'pqQpqQpq'])
    h.map('r', ['PpPppPpq', 'pqQpqQpq', 'RrRrrRrZ', 'PqPqPqPq', 'pQpQpQpQ', 'PqPqPqPq', 'PpPppPpq', 'pqQpqQpq'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['PpPppPpq', 'pqQpqQpq', 'RrRrrRrZ', 'PpPppPpq', 'pqQpqQpq', 'PpPppPpq', 'PpPppPpq', 'pqQpqQpq'])
    h.map('t', ['RrrrrrrZ'] + ['PpqPpqPq'] * 6 + ['ZrrrrrrZ'])
    s.hat.map('f', ['...Pq...', '...Pq...', '..RPqR..', '..RPqR..', '...Pq...', '........', '........', '........'])
    s.hat.map('r', ['.PPPPPPq', '.PpppppQ', '........', '........', '........', '........', '........', '........'])
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['...Pq...', '...Pq...', '..RPqR..', '........', '........', '........', '........', '........'])
    s.hat.map('t', ['...RR...'] + ['...Pq...'] * 6 + ['...RR...'])
    b = s.body
    b.shade('plank')
    b.map('f', ['RrRrrRrZ', 'PpPLlPpq', 'pqQpqQpq', 'TTTTTTTT', 'PpPppPpq', 'pqQpqQpq', 'TTTTTTTT', 'PpPppPpq', 'pqQpqQpq', 'TTTTTTTT', 'PpPppPpq', 'RrRrrRrZ'])
    b.map('b', ['RrRrrRrZ'] + ['PpTPpTPq', 'pqTpqTqp', 'TTTTTTTT'] * 3 + ['PpTPpTPq', 'RrRrrRrZ'][:2])
    for face in 'rl':
        b.map(face, ['RrrZ'] + ['PppQ', 'pqQp', 'TTTT'] * 3 + ['PppQ', 'RrrZ'])
    b.map('t', ['RrrrrrrZ', 'PpPppPpq', 'PpPppPpq', 'TTTTTTTT'])
    a = s.arm
    a.shade('plank')
    for face in 'frbl':
        a.map(face, ['RrrZ', 'PppQ', 'pqQp', 'TTTT', 'PppQ', 'pqQp', 'TTTT', 'PppQ', 'pqQp', 'TTTT', 'RrrZ', 'TTTT'])
    a.map('t', ['RrrZ', 'PppQ', 'PppQ', 'TTTT'])
    w = s.waist
    w.shade('plank')
    for face in 'fb':
        w.map(face, ['RrRrrRrZ', 'PpPppPpq', 'pqQpqQpq', 'TTTTTTTT', 'PpPppPpq', 'TTTTTTTT'], y=6)
    w.map('r', ['RrrZ', 'PppQ', 'pqQp', 'TTTT', 'PppQ', 'TTTT'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    g.shade('plank')
    for face in 'frbl':
        g.map(face, ['RrrZ', 'PppQ', 'pqQp', 'TTTT', 'PppQ', 'pqQp', 'TTTT', 'PppQ', 'pqQp', 'TTTT', 'PppQ', 'TTTT'])
    f = s.foot
    f.shade('plank')
    for face in 'frbl':
        f.map(face, ['RrrZ', 'PppQ', 'pqQp', 'TTTT', 'TtTt', 'UUUU'], y=6)
    f.map('u', ['UUUU', 'UttU', 'UttU', 'UUUU'])
    widths = [10, 10, 10, 9, 9, 9, 8, 8, 8, 7, 7, 6, 6, 5, 5, 4, 3, 3, 2, 1]
    copykit.armor_tool.WING_SHAPES['hull'] = ['#' * n + '.' * (10 - n) for n in widths]
    wings(s, 'plank', 'hull', lining='tar', edge='tar')
    k = s.wing
    for y, n in enumerate(widths):
        for x in range(n):
            if y < 2:
                ch = 'R' if y == 0 else 'r'
            elif y in (12, 13):
                ch = 'R' if y == 12 else 'Z'
            elif y % 3 == 2:
                ch = 'T'
            elif x == n - 1:
                ch = 'Q'
            elif y % 3 == 0 and (x + 3 * y) % 7 == 0:
                ch = 'l'
            else:
                ch = 'P' if (x // 3 + y // 3) % 2 == 0 else 'p'
            k.put('b', x, y, ch)


@humanoid('lowtide_beachcomber')
def beachcomber(s):
    """Somebody in yellow oilskins bent double over the sand with a bucket. The hat brim hides everything above the chin."""
    s.ramp('oil', ['F2CC48', 'D0A62C', 'A07C1C', '6A5010'], 'YyzZ')
    s.ramp('boot', ['4C5A44', '34402E', '202A1E'], 'KkJ')
    s.ramp('skin', ['D8C4A8', 'B09C84', '847460'], 'Hhj')
    s.cover('oil')
    s.body.vline('f', 3, 0, 11, 'Z').vline('f', 4, 0, 11, 'Z').rect('f', 0, 7, 8, 8, 'z')
    s.arm.shade('oil', tone=1)
    for face in 'frbl':
        s.arm.map(face, ['YyYy', 'yzyz', '____', '____', '____', '____', '____', '____', '____', '____', 'HHHH', 'hhhh'])
    s.leg.shade('boot', tone=1)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 3, 'z')
    s.head.rect('f', 1, 4, 3, 4, 'J').rect('f', 5, 4, 7, 4, 'J')
    k = s.kit
    k.at(0, 4.4, 0, 11, 0.8, 11, 'D0A62C')
    k.at(0, 5.8, 0, 8.6, 2.0, 8.6, 'F2CC48')
    k.at(0, 1.6, 4.8, 9, 4.2, 0.8, 'D0A62C')


@humanoid('lowtide_sidler')
def sidler(s):
    """A crab the size of a child that has learned to stand: a barnacled shell on the back, one huge claw and eyes on stalks."""
    s.ramp('shell', ['E8A078', 'C47450', '945030', '60301C'], 'SsXx')
    s.ramp('bone', ['F4EEDC', 'D4CCB4', 'A89C84'], 'BbN')
    s.cover('shell')
    for part in (s.body, s.arm, s.leg):
        part.shade('shell')
    s.body.rect('f', 0, 3, 8, 3, 'x').rect('f', 1, 6, 7, 6, 'x').rect('f', 2, 9, 6, 9, 'x')
    s.leg.shade('shell', tone=2)
    s.head.shade('shell')
    s.head.rect('f', 1, 4, 7, 5, 'x').rect('f', 3, 6, 5, 7, 'B')
    k = s.kit
    for x in (-2.0, 2.0):
        k.at(x, 5.4, 1.0, 0.9, 2.6, 0.9, 'C47450')
        k.at(x, 7.0, 1.0, 1.6, 1.6, 1.6, 'F4EEDC')
        k.at(x, 7.0, 1.7, 0.6, 0.6, 0.4, '1A1816')
    k.at(0, -5.0, -3.4, 10, 3.0, 3.0, '945030')
    k.at(-7.4, -2.0, 2.4, 5.0, 4.4, 5.0, 'C47450')
    k.at(-7.4, 0.4, 2.4, 5.4, 0.8, 5.4, 'E8A078')
    k.at(0, -5.0, -3.4, 2.0, 1.4, 2.0, 'F4EEDC')
    k.at(5.6, -3.0, 2.0, 2.2, 2.2, 2.2, 'D4CCB4')


@humanoid('lowtide_wader')
def wader(s):
    """The one who stayed to see how far it went: green waders to the chest, a coil of rope over one shoulder and a lamp held up on a pole."""
    s.ramp('wade', ['6E8A58', '4E6A40', '344C2C', '1E3018'], 'GgvV')
    s.ramp('rope', ['B8A47C', '8A7850', '5E5034'], 'EeF')
    s.ramp('skin', ['C8C0B4', '9E968A', '76706A'], 'Hhj')
    s.cover('wade')
    s.body.rect('f', 0, 8, 8, 9, 'F').rect('f', 0, 0, 2, 4, 'E').rect('f', 5, 0, 8, 2, 'e')
    s.arm.shade('wade', tone=1)
    s.leg.shade('wade', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 0, 0, 8, 2, 'V')
    s.head.rect('f', 1, 3, 3, 4, 'j').rect('f', 5, 3, 7, 4, 'j')
    s.face('skin', ink='skin:2', mouth='frown')
    s.head.dots('f', 'skin:1', (1, 5), (1, 6), (6, 5), (6, 6)).hline('f', 7, 2, 6, 'skin:1')
    s.body.vline('f', 1, 0, 8, 'F').vline('f', 6, 0, 8, 'F').dots('f', 'e', (1, 8), (6, 8)).rect('f', 4, 5, 7, 7, 'v').dots('f', 'F', (4, 5), (6, 7))
    for face in 'frbl':
        s.leg.hline(face, 5, 0, 4, 'v').hline(face, 8, 0, 4, 'V').hline(face, 10, 0, 4, 'v')
    s.arm.hline('f', 4, 0, 4, 'v').hline('f', 9, 0, 4, 'V')
    k = s.kit
    k.at(0, 4.2, 0, 10.4, 0.8, 10.4, '344C2C')
    k.at(0, 5.4, 0, 8.4, 1.8, 8.4, '4E6A40')
    k.at(-7.0, 3.0, 2.0, 0.6, 14, 0.6, '5E5034')
    k.at(-7.0, 10.8, 2.0, 2.4, 2.8, 2.4, 'FFD870', glow=True)
    k.at(-7.0, 12.6, 2.0, 3.0, 0.6, 3.0, '344C2C')


# Where they were. A floor is at y 0 and people stand at y 1.

import places_lowtide  # noqa: E402

places_lowtide.draw(c)
