"""103.5, the world nobody counted: lilac, petal pink, gold thread and the green of new grass. Its biomes are tools/heaven.py's."""

from copykit import *  # noqa: F401,F403

c = Copy('103.5')
c.world(sky=0xB8B0FF, fog=0xFFDCEC, clouds=0xFFF0E0, ambient=0.06, light=0x1A1020, sunlight=0xFFF2E0, music='minecraft:music.overworld.cherry_grove', particle='cherry_leaves', chance=0.0025)

c.ground('lilac_stone', 'swirl', 0xB9A4E0, accent=0x9A84C8, second=0xDCCBF8)
c.ground('dew_glass', 'bubbles', 0xA8ECE8, accent=0xE8FFFF, second=0xFFFFFF)
c.ore('lilacite', 0xC07CF0, 'leaf', 'shards', 'shard', host='lilac_stone')
c.ore('blossomgold', 0xF6C64A, 'star', 'curl', 'leaf', host='lilac_stone')
c.ore('dewstone', 0x5CE0D8, 'drop', 'beads', 'drop', host='lilac_stone')
c.ore('morninglass', 0xFFE2A8, 'ring', 'flakes', 'star', host='lilac_stone')
c.food('honey_toast', 'loaf', 0xE8B868, a=0xFFE08A, b=0xC8803A)
c.food('petal_tea', 'kettle', 0xF4D8EC, a=0xF29CC8)

lilac = c.mat('c103h_lilacite', 'crystal', 0xC07CF0)
gold = c.mat('c103h_blossomgold', 'metal', 0xF6C64A)
dew = c.mat('c103h_dewstone', 'ice', 0x7CE8E0)
morning = c.mat('c103h_morninglass', 'crystal', 0xFFE2A8)
petal = c.mat('c103h_petal', 'satin', 0xF6B4D8)
stem = c.mat('c103h_stem', 'wood', 0x7CC48C)
glow = c.mat('c103h_glow', 'energy', 0xFFE8C0)


def blossom(m, cx, cy, cz, r, tex, heart):
    """Five petals round a lit heart, facing the viewer."""
    for i in range(5):
        a = math.radians(90 + i * 72)
        m.rbox(cx + math.cos(a) * r, cy + math.sin(a) * r, cz, r * 1.25, r * 1.5, 0.9, tex, axis='z', angle=i * 72)
    m.box(cx - r * 0.5, cy - r * 0.5, cz - 0.8, cx + r * 0.5, cy + r * 0.5, cz + 0.8, heart, glow=True)


@model('kind_edge', grip=(8, 1), motion='greatsword')
def kind_edge(m):
    haft(m, -5, 4, 2, petal, gold, [(-3, -2), (1, 2)])
    blossom(m, 8, 5.4, 8, 2.4, petal, glow)
    # One long petal for a blade, veined with gold.
    m.ribbon([(8, 8), (7.4, 14), (8, 21), (9.6, 28)], 4.6, 1.4, 0.9, morning, edge=petal, edge_width=0.9)
    m.ribbon([(8, 8), (7.6, 14), (8.2, 21), (9.4, 26)], 0.9, 0.5, 1.3, gold)
    m.box(7.2, -6.4, 7.2, 8.8, -4.8, 8.8, glow, glow=True)


@model('long_stem', grip=(8, 6), motion='polearm')
def long_stem(m):
    m.ribbon([(8, -13), (8.6, -4), (7.4, 6), (8, 18), (8, 23)], 1.5, 1.2, 1.4, stem)
    for y, s in ((-6, 1), (1, -1), (11, 1), (16, -1)):
        m.fin(8 + s * 0.6, y, 8 + s * 4.6, y + 2.6, 2.4, stem, sweep=0.6, side=s)
    for i in range(5):
        a = math.radians(50 + i * 20)
        m.ribbon([(8, 22), (8 + math.cos(a) * 3.4, 25), (8 + math.cos(a) * 2.6, 29.6)], 2.2, 0.6, 1.0, petal if i % 2 else lilac)
    m.spike(8, 23, 8, 31, 1.6, gold)
    m.box(7.2, 22.4, 6.9, 8.8, 24, 9.1, glow, glow=True)


@model('petalfall', kind='bow', grip=(3.2, 8))
def petalfall(m):
    for s in (1, -1):
        m.ribbon([(3.2, 8 + s * 2), (5.6, 8 + s * 9), (9.4, 8 + s * 15), (13.4, 8 + s * 17.4)], 2.2, 0.8, 1.2, stem, edge=gold, edge_width=0.5)
        blossom(m, 12.6, 8 + s * 16.4, 8, 1.5, petal, glow)
        m.rbox(7, 8 + s * 10.4, 8, 2.4, 1.6, 0.8, petal, axis='z', angle=40 * s)
    m.box(2, 4.6, 7, 4.4, 11.4, 9, petal)
    m.box(1.8, 7, 6.8, 4.6, 9, 9.2, gold)
    m.box(13.3, -8.6, 7.8, 13.7, 24.6, 8.2, 'white_wool')


@model('first_light', grip=(8, 2), motion='staff')
def first_light(m):
    haft(m, -10, 15, 1.4, stem, gold, [(-9, -8), (3, 4), (13, 14)])
    m.arc(8, 21, 6, -200, 20, 1.3, 1.4, gold)
    for i in range(7):
        a = math.radians(180 - i * 30)
        m.spike(8 + math.cos(a) * 6.4, 21 + math.sin(a) * 6.4, 8 + math.cos(a) * 9.4, 21 + math.sin(a) * 9.4, 1.2, morning)
    m.box(5.2, 18.2, 6, 10.8, 23.8, 10, glow, glow=True)
    m.rbox(8, 21, 8, 5.6, 5.6, 3.6, morning, axis='z', angle=45)


@model('dewfall', grip=(8, 0), motion='hammer')
def dewfall(m):
    haft(m, -9, 14, 1.8, stem, petal, [(-8, -6), (2, 3)], cap=gold)
    m.cone(8, 13, 18, 2.4, 5.4, dew, steps=4)
    m.cone(8, 18, 22, 5.4, 5.0, dew, steps=2)
    m.cone(8, 22, 30, 5.0, 0.6, dew, steps=6)
    m.ring(8, 14.4, 3.2, 0.9, 1.0, gold)
    m.box(6.6, 18.6, 6.6, 9.4, 22.6, 9.4, glow, glow=True)


pickaxe('gentle_pick', morning, stem, gold, accent=petal, glow=glow, length=24, style='curved')
toolaxe('pruning_axe', gold, stem, petal, accent=lilac, length=21, style='felling')
shovel('planting_spade', dew, stem, gold, accent=petal, length=25, style='spade')
hoe('row_maker', lilac, stem, gold, accent=petal, length=25, style='hoe')
fishing_rod('lazy_rod', stem, petal, gold, glow=glow, length=37, style='plain')


@model('four_leaf_sky', kind='block')
def four_leaf_sky(m):
    for x, z in ((5, 5), (11, 5), (5, 11), (11, 11)):
        m.box(x - 2.4, 5, z - 2.4, x + 2.4, 6.4, z + 2.4, lilac if x == z else dew)
        m.box(x - 1.2, 6.4, z - 1.2, x + 1.2, 6.8, z + 1.2, 'feather_white')
    m.box(7, 4.6, 7, 9, 7.2, 9, glow, glow=True)
    m.bar(8, 1, 9.4, 5, 0.8, 0.8, stem)


@model('pocket_morning', kind='block')
def pocket_morning(m):
    m.box(3, 2, 3, 13, 4.4, 13, gold)
    m.box(4, 4.4, 4, 12, 5, 12, morning, glow=True)
    m.rbox(8, 9, 13, 10, 8.6, 1.6, gold, axis='x', angle=-14)
    m.rbox(8, 9, 12, 7.6, 6.4, 0.6, petal, axis='x', angle=-14)
    m.box(6.4, 5, 6.4, 9.6, 8, 9.6, glow, glow=True)


@model('good_afternoon', kind='block')
def good_afternoon(m):
    m.box(3, 2, 4, 13, 3.4, 12, petal)
    m.box(3.6, 3.4, 4.6, 12.4, 4.6, 11.4, 'cloth_white')
    m.box(4.2, 4.6, 5.2, 11.8, 5.6, 10.8, petal)
    m.box(7.2, 1.8, 3.8, 8.8, 5.9, 12.2, gold)
    blossom(m, 8, 8.4, 8, 1.7, petal, glow)


icons('petalwake', main=petal, trim=gold, dark=stem, accent=lilac, lit=glow, helm='cap', face='open', top='tuft', arms='short', front='sash', back='pack', legs='kilt', boots='sandals')


@armor('petalwake')
def petalwake(s):
    """No plate and hardly any cloth: a ring of open flowers worn as a halo, a mantle laid in petals over bare arms, a skirt in three
    tiers hemmed with gold and two long petals down the back for a cape."""
    s.ramp('petal', ['FFF0F8', 'F8C4E0', 'E08CBC', 'A85C92'], 'PpqQ')
    s.ramp('gold', ['FFF0B0', 'F4C548', 'B07C20'], 'GgO')
    s.ramp('lilac', ['E6D4FF', 'BC98EC', '8460BC'], 'LlV')
    s.ramp('leaf', ['B8F0C0', '70C088', '3C8060'], 'MmN')
    s.dot('Y', 0xFFFBE0)
    h = s.head
    h.map('t', ['pPgPpgPp', 'P......P', 'g......g', 'P......p', 'p......P', 'g......g', 'P......P', 'pPgpPgPp'])
    for face in 'frbl':
        h.map(face, ['mPYPmLYL', 'M.P..ML.'] + ['........'] * 6)
    hat = s.hat
    hat.map('f', ['PYP..LYL', '.P.PP.L.', '...YY...'] + ['........'] * 5)
    hat.map('b', ['LYL..PYP', '.L.PP.P.', '...YY...'] + ['........'] * 5)
    hat.map('r', ['.PYP.LYL', '..P...L.'] + ['........'] * 6)
    hat.copy('r', 'l', flip=True)
    hat.map('t', ['PYPggLYL', 'Y......Y', 'P......L', 'g......g', 'g......g', 'L......P', 'Y......Y', 'LYLggPYP'])
    b = s.body
    b.map('f', ['pPPggPPp', 'PpPPPPpP', 'qPpPPpPq', 'PqpYYpqP', '.PqppqP.', '..LPPL..', '.gGggGg.', 'pPpPPpPp', 'PqPppPqP', 'qPqPPqPq', '.qPqqPq.', '..q..q..'])
    b.map('b', ['pPPggPPp', 'PpPPPPpP', 'qPpPPpPq', 'PqpPPpqP', 'qPqppqPq', '.PqPPqP.', '.gGggGg.', 'pPpPPpPp', 'PqPppPqP', 'qPqPPqPq', '.qPqqPq.', '..q..q..'])
    b.map('r', ['pPPp', 'PpPq', 'qPpP', '.qPq', '....', '....', 'gGgO', 'pPpP', 'PqPq', 'qPqP', '.q.q', '....'])
    b.copy('r', 'l', flip=True)
    b.map('t', ['ppggggpp', 'pPPPPPPp', 'pPPPPPPp', 'ppggggpp'])
    a = s.arm
    for face in 'frbl':
        a.map(face, ['pPPp', 'PpqP', 'qPPq', '.qp.', '....', '....', '....', '....', 'gGgO', 'mMmN', '.m..', '....'])
    a.map('t', ['PPPP', 'PppP', 'PppP', 'pqqp'])
    w = s.waist
    w.map('f', ['gGGGGGGg', 'PpPPPPpP', 'qPqPPqPq', 'gGgGGgGg', 'lLlLLlLl'], y=7)
    w.map('b', ['gGGGGGGg', 'PpPPPPpP', 'qPqPPqPq', 'gGgGGgGg', 'lLlLLlLl'], y=7)
    w.map('r', ['gGGg', 'PpPp', 'qPqP', 'gGgG', 'lLlL'], y=7)
    w.copy('r', 'l', flip=True)
    g = s.leg
    for face in 'frbl':
        g.map(face, ['PpPp', 'pqpq', 'GgGg', 'LlLl', 'lVlV', 'GgGg', 'pPpP', '.q.q', '....', '....', '....', '....'])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['.M..', 'mMmN', 'NmNm'], y=9)
    f.map('f', ['.PP.', 'mYYN', 'NmNm'], y=9)
    f.map('u', ['mmmm', 'mNNm', 'mNNm', 'mmmm'])
    wings(s, 'petal', shape='wing', lining='lilac', edge='gold')


# Where they keep it.

import places_between  # noqa: E402

places_between.draw(c)
