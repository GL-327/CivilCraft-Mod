"""Copy 4, Overgrowth: bark brown, sap gold and every green there is, under a light that has come through two crowns."""

from copykit import *  # noqa: F401,F403

c = Copy('4')
c.world(sky=0x9CCB84, fog=0x6E9E58, clouds=0xE4F4D4, cloud_height=262, sunlight=0xE8FFD0, light=0x0C160A, particle='spore_blossom_air', chance=0.002)
c.biome('overgrowth_canopy', grass=0x3E8A2A, foliage=0x2C7420, water=0x3A6A3A, fog=0x3E6A30, fog_end=110, particle='spore_blossom_air', chance=0.012)
c.biome('overgrowth_rootland', grass=0x6A8A34, foliage=0x56782A, water=0x4A6A4A, fog=0x86966A)
c.biome('overgrowth_tangle', grass=0x7CC83A, foliage=0x5EB82E, water=0x3F86C4, sky=0xA8DCF0, fog=0xC0E8B0)

c.ground('twicebark', 'bark', 0x5E4128, accent=0x2E2014, second=0x7A5634)
c.ground('seedloam', 'speckle', 0x5A4030, accent=0xE0C870, second=0x9A7A3A)
c.ground('ringwood', 'swirl', 0xC08A4A, accent=0x8A5226)
c.ore('sapstone', 0xD8A030, 'drop', 'lump', 'drop')
c.ore('rootiron', 0x8A7462, 'vein', 'crust', 'ingot')
c.ore('amberjack', 0xE88A20, 'eye', 'beads', 'gem')
c.ore('thornlight', 0xB8F060, 'shard', 'shards', 'rod')
c.icon('double_acorn', 0xB07A3A, ['', '.......k', '......kk', '...cccccccccc', '..cdcdcdcdcdcc', '..cccccccccccc', '...2111..2111', '..211112211112', '..211112211112',
                                  '..221123221123', '..222233222233', '...2233..2233', '....33....33', '.....4....4'], k=0x4A3018, c=0x8A6A3A, d=0x6A4E28)
c.food('windfall_pie', 'loaf', 0xD8A060, a=0xC83C2A, b=0x8A5A30)
c.food('sap_tea', 'flask', 0xD8A030, a=0xE8B848, b=0x9A6A20)

bark = c.mat('c4_bark', 'wood', 0x6A4A2C)
heart = c.mat('c4_heartwood', 'wood', 0xC8904A)
sap = c.mat('c4_sapstone', 'crystal', 0xD8A030)
rootiron = c.mat('c4_rootiron', 'metal', 0x8A7462)
amber = c.mat('c4_amberjack', 'crystal', 0xE88A20)
thorn = c.mat('c4_thornlight', 'energy', 0xB8F060)
leaf = c.mat('c4_leaf', 'scales', 0x4E9A34)
moss = c.mat('c4_moss', 'cloth', 0x5A7A30)
sack = c.mat('c4_sack', 'cloth', 0xB09A64)


# Gear. Cut from the trees that would not stay cut, and still growing.

@model('clearing_axe', grip=(8, 0), motion='axe')
def clearing_axe(m):
    haft(m, -8, 22, 1.9, bark, moss, [(-7, -5), (5, 6)], cap=rootiron)
    m.box(6.2, 14, 6.4, 10.2, 24, 9.6, heart)
    m.box(10.2, 15, 7.2, 13, 23, 8.8, rootiron)
    m.box(13, 13.4, 7.3, 16, 24.6, 8.7, rootiron)
    m.box(16, 11.6, 7.4, 18.6, 26.4, 8.6, rootiron)
    m.ribbon([(18.4, 10.6), (20.2, 14.6), (20.8, 19), (20.2, 23.4), (18.4, 27.4)], 1.7, 1.7, 1.1, 'steel')
    m.box(12.6, 18.2, 6.9, 14.6, 19.8, 9.1, heart)
    # A second, smaller bit has grown out of the back of the first.
    m.box(2.6, 17, 7.4, 6.2, 22, 8.6, rootiron)
    m.spike(2.8, 19.5, -1.4, 19.5, 5.4, rootiron, depth=1.0)
    m.spike(9.6, 6, 14, 9.5, 1.6, leaf)
    m.spike(6.4, 0, 2.4, 2.6, 1.4, leaf)
    m.spike(9.6, -4, 12.6, -2, 1.1, leaf)
    m.box(7.2, 18.4, 9.5, 8.8, 20, 10, thorn, glow=True)


@model('grafting_knife', grip=(8, 1), motion='dagger')
def grafting_knife(m):
    haft(m, -4, 5, 2.1, heart, bark, [(-3, -2), (2, 3)])
    m.box(6.2, 5, 6.8, 9.8, 6.4, 9.2, rootiron)
    # A hooked blade for taking cuttings, with a bud come out on its back.
    m.ribbon([(8, 6), (8.6, 11), (8.2, 15), (6.4, 18.6), (3.6, 19.8)], 3.0, 1.4, 1.1, rootiron, edge=sap, edge_width=0.7)
    m.spike(9.4, 10, 12.6, 12.6, 1.3, leaf)
    m.box(7.4, -4.8, 7.4, 8.6, -3.4, 8.6, thorn, glow=True)


@model('sprout_spear', grip=(8, 6), motion='polearm')
def sprout_spear(m):
    m.box(7.2, -12, 7.2, 8.8, 24, 8.8, bark)
    for i, y in enumerate((-8, -1, 6, 13)):
        side = 1 if i % 2 else -1
        m.spike(8 + side * 0.8, y, 8 + side * 4.6, y + 3.4, 1.3, leaf)
    m.ring(8, 22.4, 1.6, 0.9, 0.9, rootiron)
    m.spike(8, 23.4, 8, 31.6, 4.6, rootiron)
    m.spike(8, 25, 4.6, 27.6, 1.6, leaf)
    m.spike(8, 25, 11.4, 27.6, 1.6, leaf)
    m.box(7.6, 24.4, 7.0, 8.4, 29.4, 9.0, sap)
    # The point forked as it grew: a second, smaller point off one side.
    m.spike(8.6, 19, 13.4, 26.6, 2.0, rootiron)
    m.box(7.3, 17.6, 7.3, 8.7, 19, 8.7, thorn, glow=True)
    m.spike(8, -12, 8, -15.6, 1.8, heart)


bow('bramble_bow', bark, moss, rootiron, accent=leaf, glow=thorn, length=34, style='recurve', string='lime_wool')


@model('rootstaff', grip=(8, 2), motion='staff')
def rootstaff(m):
    haft(m, -8, 18, 1.7, bark, moss, [(-7, -6), (6, 7)])
    # Two roots twist up the shaft and close round an amber with a seed in it.
    m.ribbon([(8, 4), (5.6, 9), (6.2, 14), (5.0, 20), (6.4, 25), (8.4, 27)], 1.3, 0.9, 1.2, heart)
    m.ribbon([(8, 6), (10.4, 11), (9.8, 16), (11.0, 21), (9.6, 25.6), (8.0, 27.4)], 1.3, 0.9, 1.2, bark)
    m.crystal(8, 18.6, 25.6, 2.8, amber)
    m.box(7.3, 21.2, 7.3, 8.7, 22.8, 8.7, thorn, glow=True)
    m.spike(8, 27, 5.0, 31.4, 1.8, leaf)
    m.spike(8.4, 27, 11.6, 30.6, 1.6, leaf)
    m.spike(8, -8, 5.4, -12.6, 1.3, bark)
    m.spike(8, -8, 10.6, -11.8, 1.1, bark)


pickaxe('root_pick', rootiron, 'wood_dark_oak', bark, accent=amber, length=22, style='mattock')
toolaxe('sap_hatchet', rootiron, bark, moss, accent=sap, length=20, style='hatchet')
shovel('seed_trowel', rootiron, bark, heart, length=24, style='spade')
hoe('doubling_hoe', rootiron, bark, leaf, length=25, style='hoe')
fishing_rod('vine_rod', bark, leaf, rootiron, glow=thorn, length=36, style='reel')


@model('twin_leaf', kind='block')
def twin_leaf(m):
    m.box(7.6, 1, 3, 8.4, 1.8, 13, bark)
    m.rbox(5.2, 1.8, 7, 4.6, 0.6, 7.4, leaf, axis='y', angle=28)
    m.rbox(10.8, 1.8, 7, 4.6, 0.6, 7.4, leaf, axis='y', angle=-28)
    m.box(7.4, 1.8, 2.4, 8.6, 2.6, 3.6, thorn, glow=True)


@model('spilling_pouch', kind='block')
def spilling_pouch(m):
    m.cone(8, 1, 8, 5, 3, sack, steps=4)
    m.box(5.6, 8, 5.6, 10.4, 9, 10.4, bark)
    m.cone(8, 9, 11, 2.6, 3.4, sack, steps=2)
    m.spike(8, 11, 6, 14.4, 1.2, leaf)
    m.spike(8, 11, 10.6, 13.8, 1.0, leaf)
    for x, z in ((3, 12), (12.6, 4), (13, 12)):
        m.box(x, 1, z, x + 1.2, 1.8, z + 1.2, sap)
    m.box(7.4, 4, 2.9, 8.6, 5.4, 3.4, amber, glow=True)


@model('second_sapling', kind='block')
def second_sapling(m):
    m.box(3, 1, 3, 13, 3, 13, heart)
    m.box(4, 3, 4, 12, 3.6, 12, 'dirt')
    m.box(7.4, 3.6, 7.4, 8.6, 10, 8.6, bark)
    m.box(4.6, 8, 5, 8, 11.2, 9.6, leaf)
    m.box(8, 9.4, 6.4, 11.4, 12.6, 11, leaf)
    m.box(7, 12, 7, 9, 13.4, 9, thorn, glow=True)


icons('second_growth', main=bark, trim=rootiron, dark='coal', accent=leaf, lit=thorn, helm='helm', face='carved', top='horns', arms='pads', front='plate', legs='kilt', boots='boots')


@armor('second_growth')
def second_growth(s):
    """Bark plates over a body that is turning into a tree: a burl on the breast with sap shining in it, a ring of roots for a belt, a
    wreath of living twigs round the helm and a ragged mantle of leaves down the back."""
    s.ramp('bark', ['8A6440', '6A4A2C', '4A321C', '2E1E10'], 'BbnN')
    s.ramp('heart', ['E8B878', 'C8904A', '9A6430'], 'HhO')
    s.ramp('leaf', ['9ED86A', '5EA83A', '3E7A26', '24501A'], 'LlgG')
    s.dot('T', 0xE0FF80)
    s.dot('A', 0xFFB040)
    h = s.head
    h.shade('bark')
    h.map('f', ['BbBbbBbN', 'bnbHHbnN', 'nnnnnnnN', 'bnTnnTnN', 'bnnnnnnN', 'bn....nN', 'bbn..nbN', 'NnNnnNnN'])
    h.map('r', ['BbBbbBbn', 'bbnbbnbN', 'bnbbnbnN', 'bbnbHhnN', 'bnbbhOnN', 'bbnbbnbN', 'bnbbnbnN', 'NnNNnNNN'])
    h.copy('r', 'l', flip=True)
    h.map('b', ['BbBbbBbN', 'bnbbnbnN', 'bbnbbnbN', 'bnbHHbnN', 'bbnhObnN', 'bnbbnbnN', 'bbnbbnbN', 'NnNNNNnN'])
    h.map('t', ['BbbbbbbN', 'bHhhhhOn', 'bhBbbnOn', 'bhbHhnOn', 'bhbhOnOn', 'bhnnnnOn', 'bOOOOOOn', 'NnnnnnnN'])
    # The wreath: twigs and leaves round the brow, thick at the temples.
    s.hat.map('f', ['L.l..l.L', 'LlgLLglL', 'g.G..G.g'] + ['........'] * 5)
    s.hat.map('r', ['LlL.lL.l', 'lgLlgLlL', 'GgGgg.Gg', '.G...G..'] + ['........'] * 4)
    s.hat.copy('r', 'l', flip=True)
    s.hat.map('b', ['lL.LlL.L', 'gLlgLlgL', 'GgG.gGgG'] + ['........'] * 5)
    s.hat.map('t', ['LlLlLlLl', 'l......L', 'L......l', 'g......L', 'L......g', 'l......L', 'L......l', 'lLgLlLgL'])
    b = s.body
    b.shade('bark')
    b.map('f', ['LlbbbbLl', 'gBbnbbBg', 'bBnHHnBn', 'bbHhOhbn', 'bbHATObn', 'bnhOOhnN', 'bBnnnnBn', 'OOhOOhOO', 'bBnbbnBn', 'bbnbBnbn', 'bBnbbnbN', 'nNbnnbNN'])
    b.map('b', ['LlLllLlL', 'gLlgLlgL', 'bgbbnGbn', 'bBnbbnBn', 'bBnbbnBn', 'bbnHhnbn', 'bBnhOnBn', 'OOhOOhOO', 'bBnbbnBn', 'bBnbbnBn', 'bbnbbnbN', 'NnNnnNnN'])
    b.notch('f', 'b', [0, 1, 0, 2, 1, 0, 1, 0])
    b.notch('b', 'b', [1, 0, 2, 0, 0, 2, 0, 1])
    b.outline('bark', faces='fb', borders='b')
    a = s.arm
    for face in 'frb':
        a.map(face, ['LlLg', 'lgLG', 'gGgG', 'BbbN', 'bbnN', 'bnnN', 'bbnN', 'HhhO', 'bbnN', 'bnbN', 'bbnN', 'NNNN'])
    a.map('l', ['lLgl', 'gGgG', 'bnnN', 'bnnN', 'nnnN', 'nnnN', 'nnnN', 'hhhO', 'nnnN', 'nnnN', 'nnnN', 'NNNN'])
    a.map('t', ['LlLl', 'lLgL', 'gLlG', 'GgGg'])
    w = s.waist
    w.shade('bark', rows=(6, 12), faces='rflb')
    for face in 'fb':
        w.map(face, ['OOhOOhOO', 'bBnbbBnb', 'bBnbbBnb', 'bBnbbBnb', 'bbnbbnbb', 'nNnNnNnN'], y=6)
        w.notch(face, 'b', [0, 2, 0, 1, 2, 0, 1, 0])
    w.map('r', ['OhhO', 'bBnb', 'bBnb', 'bbnb', 'bnnb', 'nNnN'], y=6)
    w.copy('r', 'l', flip=True)
    g = s.leg
    for face in 'frbl':
        g.map(face, ['bbnN', 'HbnN', 'bHnN', 'bnHN', 'bnnH', 'bbnN', 'HbnN', 'bHnN', 'bnHN', 'bnnH', 'bbnN', 'NNNN'])
    f = s.foot
    for face in 'frbl':
        f.map(face, ['BbbN', 'HhhO', 'bBnN', 'bHhN', 'bnnN', 'NNNN'], y=6)
    f.shade('bark', faces='u')
    # The mantle: a ragged fall of leaves from the shoulders, the bark showing on the inside.
    wings(s, 'leaf', 'bat', lining='bark', edge='bark')
    mask = WING_SHAPES['bat']
    tile = ['LlgL', 'lgLG', 'gLlg', 'GgLl']
    s.wing.map('b', [''.join(tile[(y + x // 4) % 4][x % 4] if mask[y][x] == '#' else '_' for x in range(10)) for y in range(20)])


# Who is still out there.

@humanoid('overgrowth_seedcarrier')
def seedcarrier(s):
    """A store hand in a sacking apron with moss up to the shoulders and seedlings coming out of the top of the head."""
    s.ramp('sack', ['D8C08A', 'B09A64', '806C40', '54462A'], 'SsdD')
    s.ramp('moss', ['9ACC5A', '6A9A3A', '44702A'], 'Mmn')
    s.ramp('skin', ['B8A888', '8A7A60', '5E523E'], 'Hhk')
    s.cover('sack')
    s.body.rect('f', 0, 0, 8, 3, 'm').rect('b', 0, 0, 8, 5, 'm').rect('f', 1, 3, 7, 11, 'S').vline('f', 4, 3, 11, 'd')
    s.arm.shade('moss', rows=(0, 5))
    s.leg.shade('sack', tone=2)
    s.head.shade('skin')
    s.head.rect('f', 1, 3, 3, 4, 'k').rect('f', 5, 3, 7, 4, 'k').rect('f', 0, 0, 8, 2, 'm').rect('f', 2, 6, 6, 7, 'n')
    k = s.kit
    k.spike(-1.4, 8, 0, 6, 1.4, '6A9A3A')
    k.spike(1.8, 8, 0.6, 4.6, 1.2, '6A9A3A')
    k.at(-3.2, 13, 0, 3.4, 0.6, 1.8, '9ACC5A', rot=('z', 28))
    k.at(0.4, 13.4, 0, 3.0, 0.6, 1.6, '9ACC5A', rot=('z', -24))
    k.at(3.6, 11.8, 0.6, 2.6, 0.6, 1.4, '6A9A3A', rot=('z', -30))
    k.at(0, 8.6, 0, 9.2, 1.2, 9.2, '6A9A3A')


@humanoid('overgrowth_twicegrown')
def twicegrown(s):
    """Two saplings grown into one body. The second has a head of its own, smaller, beside the first."""
    s.ramp('wood', ['A88A5A', '7A5E38', '54401E', '342410'], 'WwdD')
    s.ramp('leaf', ['8ED05A', '5EA83A', '3E7A26'], 'Llg')
    s.cover('wood')
    s.body.shade('wood')
    s.body.map('f', ['LlgLLglL', 'WwdWDwgD', 'WwdwDWwd', 'wWdwDwWd', 'WwdwDwWd', 'wwdWDwwd', 'WwdwDWwd', 'wWdwDwWd', 'WwdWDwwd', 'wwdwDWwd', 'WwdwDwWd', 'DdDdDdDd'])
    s.body.copy('f', 'b')
    s.arm.map('f', ['LlgL', 'WwdD', 'wWdD', 'WwdD', 'wwdD', 'WwdD', 'wWdD', 'WwdD', 'wwdD', 'WwdD', 'wWdD', 'DdDd'])
    s.arm.copy('f', 'r').copy('f', 'b').copy('f', 'l')
    s.head.shade('wood')
    s.head.rect('f', 1, 3, 3, 5, 'g').rect('f', 5, 3, 7, 5, 'g').rect('f', 2, 6, 6, 7, 'D')
    k = s.kit
    k.at(5.8, 6.4, 0, 4.6, 4.6, 4.6, '7A5E38')
    k.at(5.8, 6.6, 2.35, 1.0, 1.0, 0.2, '3E7A26', glow=True)
    k.at(7.2, 6.6, 2.35, 0.8, 0.8, 0.2, '3E7A26', glow=True)
    k.at(5.8, 9.4, 0, 5.6, 1.6, 5.6, '5EA83A')
    k.at(0, 9, 0, 9.6, 2.2, 9.6, '5EA83A')
    k.at(-1.4, 10.6, 0.6, 5, 1.6, 5, '8ED05A')


@humanoid('overgrowth_pruner')
def pruner(s):
    """The Pruner: a gardener in an oilskin with a clipped hedge for a hat and a face like a knot in wood."""
    s.ramp('coat', ['6A7A5A', '4A5A3E', '2E3A26', '1A2216'], 'CcdD')
    s.ramp('wood', ['B8905A', '8A6438', '5A3E20'], 'Wwk')
    s.dot('S', 0xC8D0D4)
    s.cover('coat')
    s.body.rect('f', 3, 0, 5, 12, 'd').dots('f', 'S', (2, 3), (2, 6), (5, 3), (5, 6))
    s.body.rect('f', 0, 8, 8, 9, 'k')
    s.leg.shade('coat', tone=2)
    s.head.shade('wood')
    s.head.rect('f', 1, 3, 3, 4, 'k').rect('f', 5, 3, 7, 4, 'k').rect('f', 3, 4, 5, 6, 'w').rect('f', 2, 6, 6, 7, 'k')
    k = s.kit
    k.at(0, 8.6, 0, 10.6, 1.0, 10.6, '2E3A26')
    k.at(0, 11.0, 0, 9.6, 4.4, 9.6, '3E7A26')
    k.at(0, 13.5, 0, 7.6, 0.8, 7.6, '5EA83A')
    k.at(0, 14.3, 0, 0.8, 0.8, 0.8, '5A3E20')


# What people built there, and what came up through it.
import places_overgrowth  # noqa: E402

places_overgrowth.draw(c)
