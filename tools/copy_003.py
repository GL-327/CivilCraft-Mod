"""Copy 3, Left Hand: surveyor's teal, chart paper and brass, with everything on the wrong side."""

from copykit import *  # noqa: F401,F403

c = Copy('3')
c.world(sky=0x9AC4D8, fog=0xC8DEE4, clouds=0xE8F4F8, cloud_height=230, sunlight=0xE8FBFF)

c.ground('counter_slate', 'strata', 0x7C8C94, accent=0x55646E, second=0x9FB0B6)
c.ground('chart_stone', 'grid', 0xE6E0C8, accent=0x8FBFC8)
c.ore('sinistrite', 0x4FB3BE, 'hook', 'shards', 'shard')
c.ore('mirrorlead', 0x9AA6B4, 'cube', 'block', 'plate')
c.ore('widdershin', 0xD08848, 'ring', 'curl', 'coil')
c.ore('backglass', 0xBFEFF6, 'star', 'flakes', 'gem')
c.icon('backwards_compass', 0xC8923C, ['', '.....222222', '...2211111223', '..21ppppppp223', '..1ppppppppp23', '.21pppprpppp33', '.21ppprpppppp3', '.21pprrrpppp34', '.22ppppkppppp4', '.22pppppkppp34', '..2pppppppp34', '..33pppppp344', '...333333444', '.....44444'], p=0xF2ECD6, r=0xC83C34, k=0x2A4C58)
c.food('pudding_first', 'cake', 0xF0DCB0, a=0xC83C5A, b=0x8A5A34)
c.food('yesterday_soup', 'bowl', 0x5FA8B4, a=0xE08A3C, b=0xF2C060, c=0x6A9A3A)

teal = c.mat('c3_sinistrite', 'crystal', 0x4FB3BE)
lead = c.mat('c3_mirrorlead', 'metal', 0xA4B0BE)
cop = c.mat('c3_widdershin', 'metal', 0xD08848)
glass = c.mat('c3_backglass', 'ice', 0xBFEFF6)
coat = c.mat('c3_coat', 'cloth', 0x356270)
chart = c.mat('c3_chart', 'satin', 0xE6E0C8)


@model('the_other_sabre', grip=(8, 1), motion='greatsword')
def sabre(m):
    haft(m, -4, 4, 2, coat, cop, [(-2, -1), (1, 2)])
    m.arc(5.4, 2, 3.6, 90, 270, 0.9, 1, cop)
    m.box(3, 4.6, 6.8, 11, 5.8, 9.2, cop)
    m.ribbon([(8, 5.5), (7.4, 12), (8.4, 19), (11.4, 25), (15.2, 29)], 3.2, 1.0, 0.9, lead, edge=teal, edge_width=0.8)
    m.box(7.3, 2, 6.7, 8.7, 3.4, 9.3, glass, glow=True)


@model('widdershins_axe', grip=(8, 0), motion='axe')
def widdershins(m):
    haft(m, -8, 22, 1.7, 'wood_birch', coat, [(-7, -5), (0, 1), (14, 15)], cap=cop)
    m.ribbon([(8, 22), (3, 25), (-2, 22), (-3.4, 16), (0, 12)], 4.4, 1.2, 1.4, lead, edge=teal, edge_width=0.9)
    m.ribbon([(8, 19), (12, 20.4), (14, 18), (13, 15)], 2.4, 0.8, 1.2, cop)
    m.box(6.6, 17.6, 6.4, 9.4, 23.4, 9.6, cop)


@model('backsight', grip=(8, 6), motion='polearm')
def backsight(m):
    m.box(7.3, -12, 7.3, 8.7, 28, 8.7, chart)
    for y in range(-11, 27, 4):
        m.box(7.1, y, 7.1, 8.9, y + 1, 8.9, 'cloth_red' if y % 8 else coat)
    m.crystal(8, 26.4, 31, 1.6, teal, tip=0.5)
    m.crystal(8, -15, -10.6, 1.6, teal, tip=0.5)
    m.ring(8, 20, 2.6, 0.7, 0.8, cop)
    m.box(7.5, 19.5, 7.2, 8.5, 20.5, 8.8, glass, glow=True)


bow('return_bow', 'wood_birch', coat, cop, accent=teal, glow=glass, length=34, style='recurve', string='light_blue_wool')


@model('looking_glass_rod', grip=(8, 2), motion='staff')
def looking_glass(m):
    haft(m, -8, 15, 1.5, 'wood_dark_oak', cop, [(-7, -6), (2, 3), (12, 13)])
    m.ring(8, 22, 5.4, 1.4, 1.6, cop, segs=14)
    m.box(4.4, 18.4, 7.5, 11.6, 25.6, 8.5, glass, glow=True)
    m.spike(8, 27.6, 8, 31, 1.6, cop)
    m.spike(2.4, 22, -0.4, 22, 1.4, cop)


pickaxe('left_pick', lead, 'wood_birch', cop, accent=teal, length=23, style='curved')
toolaxe('wrong_felling_axe', lead, 'wood_birch', coat, accent=cop, length=22, style='broad')
shovel('backfill_spade', cop, 'wood_birch', lead, length=25, style='scoop')
hoe('reverse_drill', teal, 'wood_birch', cop, length=25, style='scythe')
fishing_rod('upstream_rod', 'wood_birch', coat, cop, glow=glass, length=36, style='plain')


@model('plumb_twist', kind='block')
def plumb_twist(m):
    m.cone(8, 1, 6.5, 2.6, 0.3, cop, steps=5)
    m.box(7.7, 6, 7.7, 8.3, 13.6, 8.3, chart)
    m.ring(8, 14, 1.2, 0.5, 0.6, lead)


@model('second_north', kind='block')
def second_north(m):
    m.box(2.4, 2, 2.4, 13.6, 3.4, 13.6, cop)
    m.box(3.6, 3.4, 3.6, 12.4, 4, 12.4, chart)
    m.box(7.5, 4, 4, 8.5, 4.6, 8, 'cloth_red')
    m.box(7.5, 4, 8, 8.5, 4.6, 12, coat)
    m.box(4, 4, 7.5, 8, 4.5, 8.5, 'cloth_red')
    m.box(7.2, 4, 7.2, 8.8, 5.4, 8.8, glass, glow=True)


@model('undo', kind='block')
def undo(m):
    m.box(3, 1, 4.4, 13, 3, 11.6, lead)
    m.box(4, 3, 5.4, 12, 3.8, 10.6, coat)
    m.bar(8, 3.8, 5.2, 9.6, 1.4, 1.4, cop)
    m.box(3.9, 8.8, 6.9, 6.4, 11.2, 9.1, glass, glow=True)


icons('contrary', main=coat, trim=chart, dark='coal', accent=cop, lit=glass, helm='hood', face='open', top='lamp', arms='straps', front='buttons', legs='wraps', boots='tall')


@armor('contrary')
def contrary(s):
    """A surveyor's coat cut back to front: buttoned down the wrong side, one great brass-edged plate over a single shoulder and a
    folded chart pinned across the back. The hood has a sighting glass over one eye only."""
    s.ramp('coat', ['5E98A8', '3A6C7C', '244854', '142C36'], 'CcdD')
    s.ramp('paper', ['FBF6E2', 'E6DFC4', 'BFB592'], 'Ppq')
    s.ramp('brass', ['FFD488', 'D08848', '8A5224'], 'GgO')
    s.dot('R', 0xC83C34)
    s.dot('Y', 0xD8FBFF)
    h = s.head
    h.shade('coat')
    h.map('f', ['CCccccdd', 'CcdddddD', 'cGGGd..d', 'gGYGg..D', 'gGYYg..D', 'cgGg...D', 'cd.....D', 'cdd...dD'])
    h.map('r', ['CCcccccd', 'Cccccccd', 'cccccddd', 'ccccddD.', 'cccddD..', 'cccddD..', 'ccdddD..', 'cddddDD.'])
    h.map('l', ['dccccccC', 'dGGGGccC', 'GgggggcC', 'gOOOOgdc', '..OOgddc', '...ddddc', '..Ddddcc', '.DDddddc'])
    h.map('t', ['CCCcccdd', 'CCcccddd', 'CcccGddd', 'ccccGddd', 'cccGdddd', 'ccGddddD', 'ccddddDD', 'cddddDDD'])
    s.hat.map('f', ['........', '.GGG....', 'G...G...', 'G...G...', 'G...G...', '.GGG....', '........', '........'])
    b = s.body
    b.shade('coat')
    # The big plate sits on one shoulder and runs across the chest; the buttons are on the side nobody puts them.
    b.map('f', ['dccPPGGG', 'dcPPGGgg', 'dcPcGggO', 'cGcdgggO', 'ccddcgOd', 'cGcddccd', 'ccddddcd', 'OOOOOORO', 'cGccdddd', 'cccccddd', 'cGccdddD', 'dccdddDD'])
    b.map('b', ['GGGcccdd', 'gGgcPPPd', 'OggPpRpq', 'dOcPRppq', 'dccPppRq', 'dccPpRpq', 'ddcPqqqq', 'OOOOOOOO', 'ddccccdd', 'ddcccddd', 'dccccddD', 'dDddddDD'])
    b.notch('f', 'b', [0, 0, 1, 2, 2, 1, 0, 0])
    b.notch('b', 'b', [0, 1, 1, 0, 0, 1, 1, 0])
    a = s.arm
    for face in 'frb':
        a.map(face, ['GGGG', 'gggg', 'OOOO', 'cccd', 'ccdd', 'cddd', 'PPPP', 'pqpq', 'ccdd', 'cddD', 'GggO', 'dDDD'])
    a.map('l', ['gggg', 'OOOO', 'dddd', 'cddd', 'cddd', 'dddD', 'pppp', 'qqqq', 'dddD', 'ddDD', 'gOOO', 'DDDD'])
    a.map('t', ['GGGG', 'GggG', 'gggO', 'gOOO'])
    w = s.waist
    w.shade('coat', rows=(6, 12), faces='rflb')
    w.map('f', ['OOOOOOGO', 'ccccdddd', 'ccPPdddd', 'ccPpdddD', 'cccddddD', 'ccdddDDD'], y=6)
    g = s.leg
    for face in 'frbl':
        g.map(face, ['cccd', 'ccdd', 'ccdd', 'GccO', 'ccdd', 'cddd', 'PPPP', 'cddd', 'pppp', 'cddd', 'PqPq', 'dddD'])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['GGGG', 'DdCD', 'DddD', 'DddD', 'GddO', 'DDDD'], y=6)
    f.shade('coat', faces='u')


@humanoid('left_hander')
def left_hander(s):
    """A map crew hand whose face has been put on the side of the head, so it looks at you when it is looking away."""
    s.ramp('vest', ['F0B45A', 'C88430', '8A561A', '54320E'], 'VvxX')
    s.ramp('shirt', ['8FBFC8', '5F909A', '3C626C', '203A42'], 'SstT')
    s.ramp('skin', ['D8C0A8', 'B89A80', '866A54'], 'Hhk')
    s.cover('shirt')
    s.body.shade('vest', rows=(0, 9))
    s.body.rect('f', 1, 2, 7, 4, 'V').rect('b', 1, 2, 7, 4, 'V').vline('f', 2, 0, 9, 'X')
    s.leg.shade('shirt', tone=2)
    s.head.shade('skin')
    for x in (1, 5):
        s.head.rect('r', x, 3, x + 2, 5, 'T')
    s.head.rect('r', 2, 6, 6, 7, 'k')
    k = s.kit
    k.at(0, 8.8, 0, 9.4, 2, 9.4, 'E8C060')
    k.at(5.2, 8.1, 0, 3, 0.7, 8, 'C88430')
    k.at(5, 9, 0, 1, 2, 2.4, 'F4FBFF', glow=True)


@humanoid('left_backwalker')
def left_backwalker(s):
    """It wears its coat, pack and hood the wrong way round, so from in front all you see is its back."""
    s.ramp('coat', ['7FA0A8', '557680', '365058', '1C3036'], 'CcdD')
    s.ramp('pack', ['C8B080', '9A8050', '665230'], 'Ppq')
    s.cover('coat')
    s.body.rect('f', 1, 1, 7, 9, 'p').rect('f', 1, 1, 7, 2, 'P').rect('f', 2, 5, 6, 8, 'q').vline('f', 0, 0, 10, 'q').vline('f', 7, 0, 10, 'q')
    s.head.shade('coat')
    k = s.kit
    k.at(0, 4, 0.4, 9.4, 9.2, 9.4, '557680')
    k.at(0, 8.8, 1.4, 7.6, 1.6, 7, '365058')
    k.at(0, 3, 5.6, 7, 7.4, 1.2, '7FA0A8')
    k.at(0, 4.4, -4.6, 5, 4.6, 0.8, '0E1A1E')
    for x in (-1.3, 1.3):
        k.at(x, 4.8, -5.1, 0.9, 0.9, 0.4, 'D8FBFF', glow=True)


# Where they keep it.

import places_left  # noqa: E402

places_left.draw(c)
